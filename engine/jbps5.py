# Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Direct Jailbroken PS5 bridge (PC Save Garage <-> savegarage-jb-ps5.elf over LAN).

Talks to the dedicated savegarage-jb-ps5.elf payload running on the user's
jailbroken PS5 (default port 9024, optional ELF deploy via elfldr port 9021).
No PS5 Data Transfer, no GarlicSaves account, and no manual FTP zipping.

STRICT NON-OVERWRITE INVARIANTS:
- Scanning, raw backup, and pulling a save never modify any console save file.
- Every pull stores an immutable timestamped backup ZIP on the PC before opening.
- Pushing back to a PS5 slot requires explicit confirm_overwrite=True (both here
  and on the PS5 payload), creates a pre-overwrite backup on the PS5 itself, and
  verifies the rebuilt PFS image before replacing the target slot.
"""
import concurrent.futures
import hashlib
import io
import ipaddress
import json
import os
import re
import select
import socket
import struct
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import encsave
import xboxsave

DEFAULT_PORT = 9024
DEFAULT_ELFLDR_PORT = 9021
DEFAULT_PLDMGR_PORT = 8084
PAYLOAD_VERSION = '1.70.0'
CONNECT_TIMEOUT = 3
PULL_TIMEOUT = 120
PUSH_TIMEOUT = 240
MAX_BUNDLE = 128 * 1024 * 1024

HOST_LABEL = r'[A-Za-z0-9_](?:[A-Za-z0-9_-]{0,61}[A-Za-z0-9_])?'
HOST_RE = re.compile(r'(?=.{1,253}$)%s(?:\.%s)*' % (HOST_LABEL, HOST_LABEL))
PS5_PATH_RE = re.compile(r'^/user/home/[0-9a-fA-F]{1,16}/savedata_prospero/[A-Za-z0-9_-]{1,32}/sdimg_[A-Za-z0-9_.-]+$')
ACCOUNT_RE = re.compile(r'^[0-9a-fA-F]{16}$')
PAYLOAD_VER_RE = re.compile(r'^([0-9]+)\.([0-9]+)\.([0-9]+)(?:-jb-ps5\.([0-9]+))?$')


def parse_payload_version(version):
    if not isinstance(version, str):
        return None
    m = PAYLOAD_VER_RE.fullmatch(version.strip())
    if not m:
        return None
    return tuple(int(m.group(i) or 0) for i in (1, 2, 3, 4))


def payload_outdated(health_doc, expected=PAYLOAD_VERSION):
    """True when the connected PS5 payload reports a version older than expected."""
    if not isinstance(health_doc, dict):
        return False
    have = parse_payload_version(health_doc.get('version'))
    want = parse_payload_version(expected)
    if want is None:
        return False
    return have is None or have < want


class JbPs5Error(Exception):
    """Error surfaced cleanly to the UI and job log."""

    def __init__(self, code, detail=''):
        super().__init__('%s%s' % (code, ': ' + detail if detail else ''))
        self.code = code
        self.detail = detail


def parse_host_input(raw):
    """Extract (host, optional_port) from an IP, hostname, IP:port, or pasted URL."""
    text = str(raw or '').strip()
    if not text:
        return '', None
    if '://' in text:
        parsed = urllib.parse.urlsplit(text)
        host = (parsed.hostname or '').strip()
        try:
            port = parsed.port
        except ValueError:
            port = None
        return host, port
    if text.startswith('['):
        m = re.fullmatch(r'\[([^\]]+)\](?::([0-9]{1,5}))?(?:/.*)?', text)
        if m:
            p = int(m.group(2)) if m.group(2) else None
            return m.group(1).strip(), (p if p and 1 <= p <= 65535 else None)
    if '/' in text:
        text = text.split('/', 1)[0].strip()
    if text.count(':') == 1:
        h_part, p_part = text.rsplit(':', 1)
        if h_part and p_part.isdigit():
            p = int(p_part)
            return h_part.strip(), (p if 1 <= p <= 65535 else None)
    return text, None


def valid_host(host):
    if not isinstance(host, str) or not host.strip():
        return False
    h = host.strip()
    try:
        ipaddress.ip_address(h)
        return True
    except ValueError:
        return HOST_RE.fullmatch(h) is not None


def check_port(port, default=DEFAULT_PORT):
    p = default if port is None else port
    if isinstance(p, bool) or not isinstance(p, int) or not 1 <= p <= 65535:
        raise ValueError('port must be between 1 and 65535')
    return p


def is_loader_port(port, elfldr_port=DEFAULT_ELFLDR_PORT, pldmgr_port=DEFAULT_PLDMGR_PORT):
    """True when port points at elfldr (:9021) or Payload Manager (:8084) instead of SaveGarage (:9024)."""
    if isinstance(port, bool) or not isinstance(port, int):
        return False
    return port in (DEFAULT_ELFLDR_PORT, DEFAULT_PLDMGR_PORT, elfldr_port, pldmgr_port) and port != DEFAULT_PORT


def normalize_cfg(cfg):
    if not isinstance(cfg, dict):
        return {'host': '', 'port': DEFAULT_PORT, 'elfldrPort': DEFAULT_ELFLDR_PORT, 'pldmgrPort': DEFAULT_PLDMGR_PORT}
    host, host_port = parse_host_input(cfg.get('host'))
    if host and not valid_host(host):
        raise ValueError('invalid PS5 IP address or hostname')
    elfldr_port = check_port(cfg.get('elfldrPort'), DEFAULT_ELFLDR_PORT)
    pldmgr_port = check_port(cfg.get('pldmgrPort'), DEFAULT_PLDMGR_PORT)
    raw_port = cfg.get('port')
    port = check_port(host_port if raw_port is None and host_port is not None else raw_port, DEFAULT_PORT)
    if is_loader_port(port, elfldr_port, pldmgr_port):
        port = DEFAULT_PORT
    return {
        'host': host,
        'port': port,
        'elfldrPort': elfldr_port,
        'pldmgrPort': pldmgr_port,
    }


def valid_ps5_path(path):
    return isinstance(path, str) and '..' not in path and '//' not in path and PS5_PATH_RE.fullmatch(path) is not None


def _base_url(host, port):
    if not valid_host(host):
        raise JbPs5Error('jb_bad_host', 'Enter a valid PS5 IP address or hostname')
    h = host.strip()
    if ':' in h and not h.startswith('['):
        h = '[%s]' % h
    return 'http://%s:%d' % (h, check_port(port, DEFAULT_PORT))


def _request(method, url, body=None, headers=None, timeout=CONNECT_TIMEOUT):
    req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(req, timeout=timeout) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            doc = json.loads(raw.decode('utf-8', 'replace'))
            raise JbPs5Error(doc.get('error') or ('http_%d' % e.code), doc.get('detail') or raw.decode('utf-8', 'replace')[:240])
        except ValueError:
            raise JbPs5Error('http_%d' % e.code, raw.decode('utf-8', 'replace')[:240]) from None
    except urllib.error.URLError as e:
        raise JbPs5Error('jb_unreachable', str(e.reason)[:200]) from None
    except OSError as e:
        raise JbPs5Error('jb_unreachable', str(e)[:200]) from None


def health(host, port=DEFAULT_PORT, timeout=CONNECT_TIMEOUT):
    try:
        _, raw = _request('GET', _base_url(host, port) + '/api/jb/health', timeout=timeout)
    except JbPs5Error as e:
        if e.code == 'http_404':
            raise JbPs5Error('jb_wrong_service', 'Port %d is running another HTTP service, not savegarage-jb-ps5' % port) from None
        raise
    try:
        doc = json.loads(raw.decode('utf-8'))
    except ValueError:
        raise JbPs5Error('jb_wrong_service', 'Port %d did not answer as savegarage-jb-ps5 (maybe elfldr or another service)' % port) from None
    if not isinstance(doc, dict) or doc.get('service') != 'savegarage-jb-ps5':
        raise JbPs5Error('jb_wrong_service', 'Port %d did not answer as savegarage-jb-ps5' % port)
    return doc


def list_saves(host, port=DEFAULT_PORT):
    health(host, port)
    _, raw = _request('GET', _base_url(host, port) + '/api/jb/saves', timeout=15)
    try:
        doc = json.loads(raw.decode('utf-8'))
    except ValueError as e:
        raise JbPs5Error('jb_bad_response', str(e)) from None
    if not isinstance(doc, dict) or not doc.get('ok'):
        raise JbPs5Error(doc.get('error') or 'jb_scan_failed', doc.get('detail') or '')
    return doc.get('saves') or []


def download_raw(host, port, ps5_path):
    if not valid_ps5_path(ps5_path):
        raise JbPs5Error('jb_bad_path', str(ps5_path))
    q = urllib.parse.urlencode({'path': ps5_path})
    _, raw = _request('GET', _base_url(host, port) + '/api/jb/raw?' + q, timeout=PULL_TIMEOUT)
    if not encsave.is_image(raw):
        raise JbPs5Error('jb_bad_image', 'Downloaded console file is not a valid PS5 PFS image')
    return raw


def pull_bundle(host, port, ps5_path):
    if not valid_ps5_path(ps5_path):
        raise JbPs5Error('jb_bad_path', str(ps5_path))
    q = urllib.parse.urlencode({'path': ps5_path})
    _, raw = _request('POST', _base_url(host, port) + '/api/jb/pull?' + q, body=b'', timeout=PULL_TIMEOUT)
    if not raw.startswith(b'PK\x03\x04'):
        raise JbPs5Error('jb_bad_bundle', 'PS5 payload did not return a ZIP bundle')
    return raw


def push_bundle(host, port, target_path, zip_bytes, account_hex=None, confirm_overwrite=False):
    if confirm_overwrite is not True:
        raise JbPs5Error('jb_overwrite_not_confirmed', 'Refusing to modify console save without explicit user confirmation')
    if not valid_ps5_path(target_path):
        raise JbPs5Error('jb_bad_path', str(target_path))
    params = {'path': target_path, 'confirm_overwrite': '1'}
    if account_hex:
        if not ACCOUNT_RE.fullmatch(account_hex.strip()):
            raise JbPs5Error('enc_bad_account', 'Account ID must be 16 hex digits')
        params['aid'] = account_hex.strip().lower()
    q = urllib.parse.urlencode(params)
    _, raw = _request(
        'POST',
        _base_url(host, port) + '/api/jb/push?' + q,
        body=zip_bytes,
        headers={'Content-Type': 'application/zip', 'Content-Length': str(len(zip_bytes))},
        timeout=PUSH_TIMEOUT,
    )
    try:
        doc = json.loads(raw.decode('utf-8'))
    except ValueError as e:
        raise JbPs5Error('jb_bad_response', str(e)) from None
    if not isinstance(doc, dict) or not doc.get('ok'):
        raise JbPs5Error(doc.get('error') or 'jb_push_failed', doc.get('detail') or '')
    return doc


def _wait_port_closed(host, jb_port, timeout_s=3.5):
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        try:
            health(host.strip(), jb_port)
        except JbPs5Error:
            return True
        time.sleep(0.25)
    return False


def shutdown_payload(host, port=DEFAULT_PORT):
    """Ask a v1.69.3+ PS5 payload to flush, close :9024, and exit cleanly without rebooting."""
    try:
        _, raw = _request('POST', _base_url(host, port) + '/api/jb/shutdown', body=b'', timeout=CONNECT_TIMEOUT)
        return json.loads(raw.decode('utf-8', 'replace'))
    except (JbPs5Error, ValueError):
        return None


def _wait_for_health(host, jb_port, timeout_s=12.0, unreachable_msg=None, expected_version=None, prev_nonce=None, prev_pid=None, replace_wait_s=2.5):
    deadline = time.monotonic() + timeout_s
    last_err = None
    last_doc = None
    first_old_at = None
    while time.monotonic() < deadline:
        time.sleep(0.4)
        try:
            doc = health(host.strip(), jb_port)
        except JbPs5Error as e:
            last_err = e
            continue
        if expected_version is None and prev_nonce is None and prev_pid is None:
            return doc
        upgraded = expected_version is not None and not payload_outdated(doc, expected_version)
        new_nonce = bool(prev_nonce and doc.get('nonce') and doc.get('nonce') != prev_nonce)
        new_pid = bool(prev_pid and doc.get('pid') and doc.get('pid') != prev_pid)
        if upgraded or new_nonce or new_pid:
            return doc
        last_doc = doc
        now = time.monotonic()
        if first_old_at is None:
            first_old_at = now
        elif now - first_old_at >= replace_wait_s:
            return last_doc
    if last_doc is not None:
        return last_doc
    raise last_err or JbPs5Error('jb_unreachable', unreachable_msg or ('Port %d did not respond yet' % jb_port))


def send_elfldr(host, elf_path, elfldr_port=DEFAULT_ELFLDR_PORT, jb_port=DEFAULT_PORT, expected_version=None, prev_nonce=None, prev_pid=None):
    """Send savegarage-jb-ps5.elf directly to elfldr on TCP port 9021 and wait for health."""
    if not valid_host(host):
        raise JbPs5Error('jb_bad_host', 'Enter a valid PS5 IP address or hostname')
    p = Path(elf_path)
    if not p.is_file():
        raise JbPs5Error('jb_elf_missing', 'PS5 payload ELF not found: %s' % p)
    data = p.read_bytes()
    if len(data) < 64 or data[:4] != b'\x7fELF':
        raise JbPs5Error('jb_elf_invalid', 'Payload is not a valid ELF binary')
    port = check_port(elfldr_port, DEFAULT_ELFLDR_PORT)
    try:
        with socket.create_connection((host.strip(), port), timeout=2.5) as sock:
            sock.settimeout(30)
            sock.sendall(data)
    except OSError as e:
        raise JbPs5Error('jb_elfldr_unreachable', 'Cannot connect to elfldr on %s:%d (%s)' % (host.strip(), port, e)) from None
    return _wait_for_health(
        host, jb_port,
        unreachable_msg='Payload sent to :%d, but port %d did not respond yet' % (port, jb_port),
        expected_version=expected_version,
        prev_nonce=prev_nonce,
        prev_pid=prev_pid,
    )


def _pldmgr_slug(filename):
    """Mirror itsPLK/ps5-payload-manager src/slot.c slot_local_key() slugging."""
    base = filename.rsplit('/', 1)[-1]
    clean = re.sub(r'\.(?:elf|bin)$', '', base, flags=re.I)
    clean = re.sub(r'[_\-. ]v?\d.*$', '', clean, flags=re.I)
    clean = re.sub(r'[-_. ]ps[45]$', '', clean, flags=re.I)
    if not clean:
        clean = re.sub(r'\.[^.]+$', '', base)
    return re.sub(r'[^A-Za-z0-9._-]+', '_', clean).strip('._-') or 'payload'


def _find_pldmgr_slot(list_doc, filename):
    want = filename.lower()
    want_slug = _pldmgr_slug(filename).lower()
    items = (
        list_doc
        if isinstance(list_doc, list)
        else (
            list_doc.get('items')
            if isinstance(list_doc, dict) and isinstance(list_doc.get('items'), list)
            else (list_doc.get('payloads') if isinstance(list_doc, dict) else None)
        )
    )
    if isinstance(items, list):
        for item in items:
            if not isinstance(item, dict):
                continue
            fname = str(item.get('filename') or item.get('name') or '').lower()
            slot = item.get('slot') or item.get('slot_key') or item.get('path') or ''
            if fname == want and isinstance(slot, str) and slot:
                return slot
        for item in items:
            if not isinstance(item, dict):
                continue
            slot = item.get('slot') or item.get('slot_key') or ''
            if isinstance(slot, str) and (
                slot.lower() == 'local/' + want_slug
                or slot.lower().startswith('local/' + want_slug + '-')
                or slot.lower().endswith('/' + want[:-4])
            ):
                return slot
    return 'local/' + _pldmgr_slug(filename)


def _stop_old_pldmgr_process(base, filename, pid_hint=None):
    """Stop any already-running SaveGarage payload process via Payload Manager before launching the replacement."""
    stem = _pldmgr_slug(filename).lower()
    full_stem = re.sub(r'\.(?:elf|bin)$', '', filename, flags=re.I).lower()
    names = {filename.lower(), full_stem, stem, stem + '.elf', 'savegarage', 'savegarage.elf'}
    try:
        _, raw_procs = _request('GET', base + '/processes_list', timeout=4)
        doc = json.loads(raw_procs.decode('utf-8', 'replace'))
    except (JbPs5Error, ValueError):
        return False
    procs = doc.get('processes') if isinstance(doc, dict) else None
    if not isinstance(procs, list):
        return False
    killed = False
    for proc in procs:
        if not isinstance(proc, dict):
            continue
        pid = proc.get('pid')
        pname = str(proc.get('name') or '').strip().rsplit('/', 1)[-1].lower()
        match_name = pname in names or pname.startswith('savegarage')
        match_pid = isinstance(pid_hint, int) and pid_hint > 1 and pid == pid_hint
        if isinstance(pid, int) and pid > 0 and (match_name or match_pid):
            try:
                _request(
                    'POST',
                    base + '/process_kill?' + urllib.parse.urlencode({'pid': str(pid)}),
                    body=b'',
                    headers={'X-PLDMGR-Request': '1', 'Content-Length': '0'},
                    timeout=5,
                )
                killed = True
            except JbPs5Error:
                pass
    if killed:
        time.sleep(0.5)
    return killed


def stop_running_payload(host, jb_port=DEFAULT_PORT, pldmgr_port=DEFAULT_PLDMGR_PORT, fname='savegarage-jb-ps5.elf'):
    """Stop an active PS5 payload cleanly via HTTP shutdown (v1.69.3+) or Payload Manager before pushing a replacement."""
    try:
        prev = health(host.strip(), jb_port)
    except JbPs5Error:
        return {'was_running': False, 'prev_health': None, 'method': None}

    if shutdown_payload(host.strip(), jb_port):
        if _wait_port_closed(host.strip(), jb_port, timeout_s=3.5):
            return {'was_running': True, 'prev_health': prev, 'method': 'shutdown'}

    try:
        pm_base = _base_url(host, check_port(pldmgr_port, DEFAULT_PLDMGR_PORT))
        if _stop_old_pldmgr_process(pm_base, fname, pid_hint=prev.get('pid')):
            _wait_port_closed(host.strip(), jb_port, timeout_s=2.5)
            return {'was_running': True, 'prev_health': prev, 'method': 'pldmgr_kill'}
    except JbPs5Error:
        pass
    return {'was_running': True, 'prev_health': prev, 'method': None}


def send_pldmgr(host, elf_path, pldmgr_port=DEFAULT_PLDMGR_PORT, jb_port=DEFAULT_PORT, expected_version=None, prev_nonce=None, prev_pid=None, stop_existing=True):
    """Upload and launch savegarage-jb-ps5.elf via itsPLK PS5 Payload Manager HTTP API (:8084)."""
    if not valid_host(host):
        raise JbPs5Error('jb_bad_host', 'Enter a valid PS5 IP address or hostname')
    p = Path(elf_path)
    if not p.is_file():
        raise JbPs5Error('jb_elf_missing', 'PS5 payload ELF not found: %s' % p)
    data = p.read_bytes()
    if len(data) < 64 or data[:4] != b'\x7fELF':
        raise JbPs5Error('jb_elf_invalid', 'Payload is not a valid ELF binary')
    port = check_port(pldmgr_port, DEFAULT_PLDMGR_PORT)
    base = _base_url(host, port)
    try:
        _, raw_list = _request('GET', base + '/list_payloads', timeout=4)
    except JbPs5Error as e:
        raise JbPs5Error('jb_pldmgr_unreachable', 'Cannot reach Payload Manager on %s:%d (%s)' % (host.strip(), port, e.detail or e.code)) from None
    try:
        list_doc = json.loads(raw_list.decode('utf-8', 'replace'))
    except ValueError:
        raise JbPs5Error('jb_pldmgr_unreachable', 'Port %d did not answer as Payload Manager' % port) from None
    if not isinstance(list_doc, (list, dict)):
        raise JbPs5Error('jb_pldmgr_unreachable', 'Port %d did not answer as Payload Manager' % port)

    fname = p.name if p.name.endswith('.elf') else 'savegarage-jb-ps5.elf'
    up_url = base + '/manage:upload?' + urllib.parse.urlencode({'filename': fname, 'mode': 'replace'})
    _request(
        'POST',
        up_url,
        body=data,
        headers={
            'X-PLDMGR-Request': '1',
            'Content-Type': 'application/octet-stream',
            'Content-Length': str(len(data)),
        },
        timeout=30,
    )
    try:
        _, raw_after = _request('GET', base + '/list_payloads', timeout=5)
        list_doc = json.loads(raw_after.decode('utf-8', 'replace'))
    except (JbPs5Error, ValueError):
        pass
    if stop_existing:
        _stop_old_pldmgr_process(base, fname, pid_hint=prev_pid)
    slot = _find_pldmgr_slot(list_doc, fname)
    candidates = [slot]
    if fname not in candidates:
        candidates.append(fname)
    last_err = None
    for cand in candidates:
        launch_url = base + '/loadpayload:' + urllib.parse.quote(cand, safe='/')
        try:
            _request(
                'POST',
                launch_url,
                body=b'',
                headers={'X-PLDMGR-Request': '1', 'Content-Length': '0'},
                timeout=15,
            )
            last_err = None
            break
        except JbPs5Error as e:
            last_err = e
    if last_err is not None:
        raise last_err
    return _wait_for_health(
        host, jb_port,
        unreachable_msg='Launched via Payload Manager (:%d), but port %d did not respond yet' % (port, jb_port),
        expected_version=expected_version,
        prev_nonce=prev_nonce,
        prev_pid=prev_pid,
    )


def auto_deploy(host, elf_path, elfldr_port=DEFAULT_ELFLDR_PORT, pldmgr_port=DEFAULT_PLDMGR_PORT, jb_port=DEFAULT_PORT):
    """Automatically stop any older SaveGarage ELF and push + start the current ELF via elfldr (:9021) or Payload Manager (:8084)."""
    fname = Path(elf_path).name if str(elf_path).endswith('.elf') else 'savegarage-jb-ps5.elf'
    stop_info = stop_running_payload(host, jb_port=jb_port, pldmgr_port=pldmgr_port, fname=fname)
    prev = stop_info.get('prev_health') or {}
    prev_ver = prev.get('version') if isinstance(prev, dict) else None
    was_running = bool(stop_info.get('was_running'))
    want_ver = PAYLOAD_VERSION if was_running else None
    prev_nonce = prev.get('nonce') if was_running else None
    prev_pid = prev.get('pid') if was_running else None

    errors = []
    elfldr_doc = None
    try:
        doc = send_elfldr(
            host, elf_path,
            elfldr_port=elfldr_port, jb_port=jb_port,
            expected_version=want_ver, prev_nonce=prev_nonce, prev_pid=prev_pid,
        )
        if not was_running or not payload_outdated(doc, PAYLOAD_VERSION):
            upgraded_from = prev_ver if prev_ver and not payload_outdated(doc, PAYLOAD_VERSION) else None
            return {'health': doc, 'method': 'elfldr', 'port': check_port(elfldr_port, DEFAULT_ELFLDR_PORT), 'upgradedFrom': upgraded_from}
        elfldr_doc = doc
        errors.append('elfldr :%d still saw old v%s' % (check_port(elfldr_port, DEFAULT_ELFLDR_PORT), doc.get('version') or '?'))
    except JbPs5Error as e:
        if e.code in ('jb_bad_host', 'jb_elf_missing', 'jb_elf_invalid'):
            raise
        errors.append('elfldr :%d (%s)' % (check_port(elfldr_port, DEFAULT_ELFLDR_PORT), e.detail or e.code))
    try:
        doc = send_pldmgr(
            host, elf_path,
            pldmgr_port=pldmgr_port, jb_port=jb_port,
            expected_version=want_ver, prev_nonce=prev_nonce, prev_pid=prev_pid,
            stop_existing=(stop_info.get('method') != 'pldmgr_kill'),
        )
        upgraded_from = prev_ver if prev_ver and not payload_outdated(doc, PAYLOAD_VERSION) else None
        return {'health': doc, 'method': 'pldmgr', 'port': check_port(pldmgr_port, DEFAULT_PLDMGR_PORT), 'upgradedFrom': upgraded_from}
    except JbPs5Error as e:
        if e.code in ('jb_bad_host', 'jb_elf_missing', 'jb_elf_invalid'):
            raise
        errors.append('Payload Manager :%d (%s)' % (check_port(pldmgr_port, DEFAULT_PLDMGR_PORT), e.detail or e.code))
    if elfldr_doc is not None:
        return {'health': elfldr_doc, 'method': 'elfldr', 'port': check_port(elfldr_port, DEFAULT_ELFLDR_PORT), 'upgradedFrom': None}
    raise JbPs5Error('jb_auto_deploy_unavailable', 'Could not auto-start payload via ' + '; '.join(errors))


def _tcp_open(host, port, timeout=0.35):
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def _probe_pldmgr(host, port, timeout=0.8):
    base = 'http://%s:%d' % ('[%s]' % host if ':' in host else host, port)
    try:
        _, raw = _request('GET', base + '/processes_list', timeout=timeout)
        doc = json.loads(raw.decode('utf-8', 'replace'))
        if isinstance(doc, dict) and isinstance(doc.get('processes'), list):
            return True
    except (JbPs5Error, ValueError):
        pass
    try:
        _, raw = _request('GET', base + '/', timeout=timeout)
        text = raw.decode('utf-8', 'replace')
        return 'Payload Manager' in text or 'X-PLDMGR' in text or '/manage:upload' in text
    except JbPs5Error:
        return False


def probe_ps5_host(host, jb_port=DEFAULT_PORT, elfldr_port=DEFAULT_ELFLDR_PORT, pldmgr_port=DEFAULT_PLDMGR_PORT, timeout=0.35):
    """Inspect a candidate LAN IP for SaveGarage (:9024), Payload Manager (:8084), or elfldr (:9021)."""
    has_sg = False
    has_pldmgr = False
    has_elfldr = False
    sg_ver = None
    sg_outdated = False
    fg_user = None

    if _tcp_open(host, jb_port, timeout=timeout):
        try:
            doc = health(host, jb_port)
            has_sg = True
            sg_ver = doc.get('version')
            sg_outdated = payload_outdated(doc)
            fg_user = doc.get('foregroundUser')
        except JbPs5Error:
            pass

    if _tcp_open(host, pldmgr_port, timeout=timeout):
        has_pldmgr = _probe_pldmgr(host, pldmgr_port, timeout=max(0.8, timeout))

    # Connect-and-close only (0 bytes sent) so raw elfldr sockets are never triggered.
    if _tcp_open(host, elfldr_port, timeout=timeout):
        has_elfldr = True

    services = []
    if has_sg:
        services.append('savegarage')
    if has_pldmgr:
        services.append('pldmgr')
    if has_elfldr:
        services.append('elfldr')
    if not services:
        return None
    return {
        'host': host,
        'port': jb_port,
        'elfldrPort': elfldr_port,
        'pldmgrPort': pldmgr_port,
        'services': services,
        'savegarage': has_sg,
        'pldmgr': has_pldmgr,
        'elfldr': has_elfldr,
        'verified': bool(has_sg or has_pldmgr),
        'version': sg_ver,
        'outdated': bool(sg_outdated),
        'foregroundUser': fg_user,
    }


def _rfc1918_rank(ip):
    if ip.startswith('192.168.'):
        return 0
    try:
        addr = ipaddress.IPv4Address(ip)
    except ValueError:
        return 3
    if addr in ipaddress.IPv4Network('172.16.0.0/12'):
        return 1
    if addr in ipaddress.IPv4Network('10.0.0.0/8'):
        return 2
    return 3


VIRTUAL_IFACE_WORDS = (
    'vethernet', 'wsl', 'hyper-v', 'vmware', 'vmnet', 'virtualbox', 'vbox',
    'docker', 'virbr', 'br-', 'tailscale', 'zerotier', 'hamachi', 'tun',
    'tap', 'wg', 'bridge', 'npcap', 'bluetooth', 'pseudo',
)


def _is_virtual_iface(name):
    low = str(name or '').lower()
    return any(w in low for w in VIRTUAL_IFACE_WORDS)


def _scan_open_ports(targets, ports, timeout=0.35):
    """Non-blocking parallel TCP connect sweep (0 bytes sent) returning {host: set(open_ports)}."""
    open_map = {}
    ipv4_pairs = []
    other_pairs = []
    for host in targets:
        try:
            ipaddress.IPv4Address(host)
            for p in ports:
                ipv4_pairs.append((host, p))
        except ValueError:
            for p in ports:
                other_pairs.append((host, p))

    for host, p in other_pairs:
        if _tcp_open(host, p, timeout=timeout):
            open_map.setdefault(host, set()).add(p)

    # Batch <= 60 sockets per select() call to stay below Windows FD_SETSIZE (64).
    batch_size = 60
    batches = [ipv4_pairs[i:i + batch_size] for i in range(0, len(ipv4_pairs), batch_size)]

    def run_batch(pairs):
        hits = []
        pending = {}
        try:
            for host, p in pairs:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.setblocking(False)
                err = sock.connect_ex((host, p))
                if err == 0:
                    hits.append((host, p))
                    sock.close()
                elif err in (10035, 10036, 115, 36, 11):  # WSAEWOULDBLOCK / WSAEINPROGRESS / EINPROGRESS / EAGAIN
                    pending[sock] = (host, p)
                else:
                    sock.close()
            deadline = time.monotonic() + timeout
            while pending:
                left = deadline - time.monotonic()
                if left <= 0:
                    break
                socks = list(pending.keys())
                try:
                    _, writable, exceptional = select.select([], socks, socks, left)
                except OSError:
                    break
                done = set(writable) | set(exceptional)
                if not done:
                    break
                for sock in done:
                    host, p = pending.pop(sock)
                    try:
                        if sock in writable and sock.getsockopt(socket.SOL_SOCKET, socket.SO_ERROR) == 0:
                            hits.append((host, p))
                    except OSError:
                        pass
                    finally:
                        sock.close()
        finally:
            for sock in pending:
                try:
                    sock.close()
                except OSError:
                    pass
        return hits

    if batches:
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(6, len(batches))) as pool:
            for hits in pool.map(run_batch, batches):
                for host, p in hits:
                    open_map.setdefault(host, set()).add(p)
    return open_map


def local_lan_ips():
    """Return non-loopback local IPv4 addresses with default-route NIC first and virtual NICs last."""
    meta = {}  # ip -> is_virtual
    default_ip = None
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(('192.0.2.1', 80))
            cand = s.getsockname()[0]
            if cand and not cand.startswith(('127.', '169.254.', '0.')):
                default_ip = cand
                meta[cand] = False
    except OSError:
        pass

    use_netifs = os.environ.get('SAVEGARAGE_NETIFS') == '1' or sys.platform in ('android', 'ios')
    if use_netifs:
        try:
            import netifs
            for name, rows in netifs.addresses().items():
                virt = _is_virtual_iface(name)
                for addr in rows:
                    if addr.family == socket.AF_INET and addr.address:
                        meta[addr.address] = virt if addr.address not in meta else (meta[addr.address] and virt)
        except Exception:
            pass
    if len(meta) <= (1 if default_ip else 0):
        try:
            import psutil
            for name, rows in psutil.net_if_addrs().items():
                virt = _is_virtual_iface(name)
                for addr in rows:
                    if addr.family == socket.AF_INET and addr.address:
                        meta[addr.address] = virt if addr.address not in meta else (meta[addr.address] and virt)
        except Exception:
            pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if ip and ip not in meta:
                meta[ip] = False
    except OSError:
        pass
    clean = [ip for ip in meta if not ip.startswith(('127.', '169.254.', '0.'))]
    clean.sort(key=lambda ip: (ip != default_ip, bool(meta[ip]), _rfc1918_rank(ip), ip))
    return clean


def discover_lan(cfg=None, local_ips=None, extra_hosts=(), timeout=0.35, max_workers=96):
    """Sweep active local /24 subnets (plus any saved/extra hosts) for PS5 payload endpoints."""
    t0 = time.monotonic()
    norm = normalize_cfg(cfg or {})
    saved_host = norm['host']
    jb_port = norm['port']
    elfldr_port = norm['elfldrPort']
    pldmgr_port = norm['pldmgrPort']

    seen = set()
    targets = []

    def add_target(h):
        if h and h not in seen:
            seen.add(h)
            targets.append(h)

    if saved_host:
        add_target(saved_host)
    for h in extra_hosts:
        clean_h, _ = parse_host_input(h)
        if valid_host(clean_h):
            add_target(clean_h)

    ips = list(local_lan_ips() if local_ips is None else local_ips)
    subnets = []
    seen_subnets = set()
    local_set = set(ips)
    for ip in ips[:3]:
        parts = ip.split('.')
        if len(parts) != 4:
            continue
        prefix = '.'.join(parts[:3])
        if prefix in seen_subnets:
            continue
        seen_subnets.add(prefix)
        subnets.append(prefix + '.0/24')
        for n in range(1, 255):
            cand = '%s.%d' % (prefix, n)
            if cand not in local_set:
                add_target(cand)

    found = []
    if targets:
        open_map = _scan_open_ports(targets, (jb_port, pldmgr_port, elfldr_port), timeout=timeout)

        def inspect_host(h, open_ports):
            has_sg = False
            has_pldmgr = False
            has_elfldr = elfldr_port in open_ports
            sg_ver = None
            sg_outdated = False
            fg_user = None
            if jb_port in open_ports:
                try:
                    doc = health(h, jb_port)
                    has_sg = True
                    sg_ver = doc.get('version')
                    sg_outdated = payload_outdated(doc)
                    fg_user = doc.get('foregroundUser')
                except JbPs5Error:
                    pass
            if pldmgr_port in open_ports:
                has_pldmgr = _probe_pldmgr(h, pldmgr_port, timeout=max(0.8, timeout))
            services = []
            if has_sg:
                services.append('savegarage')
            if has_pldmgr:
                services.append('pldmgr')
            if has_elfldr:
                services.append('elfldr')
            if not services:
                return None
            return {
                'host': h,
                'port': jb_port,
                'elfldrPort': elfldr_port,
                'pldmgrPort': pldmgr_port,
                'services': services,
                'savegarage': has_sg,
                'pldmgr': has_pldmgr,
                'elfldr': has_elfldr,
                'verified': bool(has_sg or has_pldmgr),
                'version': sg_ver,
                'outdated': bool(sg_outdated),
                'foregroundUser': fg_user,
            }

        if open_map:
            workers = min(max_workers, len(open_map))
            with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
                futs = [pool.submit(inspect_host, h, ps) for h, ps in open_map.items()]
                for fut in concurrent.futures.as_completed(futs):
                    try:
                        res = fut.result()
                    except Exception:
                        res = None
                    if res is not None:
                        found.append(res)

    found.sort(key=lambda item: (
        not item['savegarage'],
        not item['pldmgr'],
        not item['verified'],
        not item['elfldr'],
        item['host'] != saved_host,
        item['host'],
    ))
    return {
        'ok': True,
        'consoles': found,
        'scannedSubnets': subnets,
        'checkedHosts': len(targets),
        'elapsedMs': int((time.monotonic() - t0) * 1000),
    }


def save_immutable_backup(backup_root, host, uid, title_id, save_name, raw_image_bytes, bundle_bytes):
    """Write a never-overwritten timestamped backup ZIP on the PC before opening/editing."""
    safe_host = re.sub(r'[^A-Za-z0-9._-]+', '_', str(host or 'ps5').strip())[:64]
    safe_uid = re.sub(r'[^A-Za-z0-9_-]+', '_', str(uid or 'user'))[:32]
    safe_title = re.sub(r'[^A-Za-z0-9_-]+', '_', str(title_id or 'title'))[:32]
    safe_name = encsave.canon_image(save_name) or re.sub(r'[^A-Za-z0-9._-]+', '_', str(save_name))[:64]
    dest_dir = Path(backup_root) / safe_host / safe_uid / safe_title
    dest_dir.mkdir(parents=True, exist_ok=True)
    ts = time.strftime('%Y%m%d-%H%M%S', time.gmtime())
    candidate = dest_dir / ('%s_%s.zip' % (safe_name, ts))
    seq = 1
    while candidate.exists():
        candidate = dest_dir / ('%s_%s_%d.zip' % (safe_name, ts, seq))
        seq += 1
    tmp = dest_dir / ('.tmp_%s_%d.zip' % (safe_name, os.getpid()))
    with zipfile.ZipFile(tmp, 'w', compression=zipfile.ZIP_STORED) as zf:
        zf.writestr('raw/' + safe_name, raw_image_bytes)
        zf.writestr('decrypted_bundle.zip', bundle_bytes)
        zf.writestr('backup_info.json', json.dumps({
            'host': host,
            'uid': uid,
            'titleId': title_id,
            'saveName': safe_name,
            'rawSha256': hashlib.sha256(raw_image_bytes).hexdigest(),
            'rawSize': len(raw_image_bytes),
            'createdUtc': ts,
        }, indent=2))
    os.replace(tmp, candidate)
    return candidate


def _bundle_entries(bundle_bytes):
    if len(bundle_bytes) > MAX_BUNDLE:
        raise JbPs5Error('jb_bad_bundle', 'Bundle too large')
    try:
        with zipfile.ZipFile(io.BytesIO(bundle_bytes), 'r') as zf:
            out = []
            for info in zf.infolist():
                if info.is_dir():
                    continue
                name = info.filename.replace('\\', '/').lstrip('/')
                out.append((name, zf.read(info)))
            return out
    except (zipfile.BadZipFile, OSError, ValueError) as e:
        raise JbPs5Error('jb_bad_bundle', str(e)) from None


def _find_entry(entries, target_rel):
    low = target_rel.lower()
    for name, data in entries:
        if name.lower() == low:
            return name, data
    return None, None


def extract_sfo_from_bundle(bundle_bytes):
    """Read sce_sys/param.sfo from a pulled bundle ZIP without decrypting save data."""
    entries = _bundle_entries(bundle_bytes)
    _, sfo_raw = _find_entry(entries, 'sce_sys/param.sfo')
    if not sfo_raw:
        raise JbPs5Error('enc_no_sfo', 'Bundle is missing sce_sys/param.sfo')
    return sfo_raw, encsave.account_of(sfo_raw)


def extract_save_from_bundle(bundle_bytes, save_name, keys):
    """Extract and ASAV-decode a PS5 story save from a pulled bundle ZIP."""
    entries = _bundle_entries(bundle_bytes)
    inner = encsave.canon_image(save_name)
    if not inner:
        raise JbPs5Error('jb_not_story', 'Only GTA VI story saves (Autosave or manual slots) are supported: %s' % save_name)
    inner_file = encsave.inner_name(inner)

    _, sfo_raw = _find_entry(entries, 'sce_sys/param.sfo')
    if not sfo_raw:
        raise JbPs5Error('enc_no_sfo', 'Bundle is missing sce_sys/param.sfo')
    _, keystone = _find_entry(entries, 'sce_sys/keystone')
    if not keystone or len(keystone) != encsave.KEYSTONE_SIZE:
        raise JbPs5Error('enc_no_keystone', 'Bundle is missing the 96-byte sce_sys/keystone')

    _, raw_save = _find_entry(entries, inner_file)
    if raw_save is None:
        raise JbPs5Error('jb_missing_save_file', 'Bundle does not contain %s' % inner_file)

    tag_ok = True
    if raw_save[:4] == b'JSAV':
        jsav = raw_save
        asav_template = None
    elif raw_save[:4] == b'ASAV':
        if keys is None:
            raise JbPs5Error('xbox_keys_missing', 'GTA VI save key file (keys.json) is required to unlock ASAV save data')
        try:
            jsav, _ = xboxsave.decode(raw_save, keys, check_tag=True)
        except xboxsave.XboxSaveError as e:
            if e.code != 'xbox_bad_tag':
                raise
            # Some retail PS5 builds (e.g. PPSA38500) pass header checksum, AES-CTR,
            # PKCS#7, LZ4, and full JSAV validation while using a different 32-byte trailer.
            jsav, _ = xboxsave.decode(raw_save, keys, check_tag=False)
            tag_ok = False
        asav_template = raw_save
    else:
        raise JbPs5Error('xbox_not_a_save', '%s is neither ASAV nor JSAV' % inner_file)

    account = encsave.account_of(sfo_raw)
    return {
        'inner': inner_file,
        'imageName': inner,
        'jsav': jsav,
        'asavTemplate': asav_template,
        'rawSave': raw_save,
        'sfoRaw': sfo_raw,
        'account': account,
        'tagOk': tag_ok,
    }


def build_push_zip(bundle_bytes, asav_template, inner_file, jsav, keys, account_hex=None, raw_old_save=None):
    """Build a PS5-ready upload ZIP containing the edited save without altering unrelated metadata."""
    entries = _bundle_entries(bundle_bytes)
    _, sfo_raw = _find_entry(entries, 'sce_sys/param.sfo')
    if not sfo_raw:
        raise JbPs5Error('enc_no_sfo', 'Missing sce_sys/param.sfo')
    orig_account = encsave.account_of(sfo_raw)
    target_account = encsave.checked_account(account_hex) if account_hex else orig_account
    account_changed = target_account != orig_account
    if account_changed:
        sfo_raw = encsave.with_account(sfo_raw, target_account)

    if asav_template is not None:
        if keys is None:
            raise JbPs5Error('xbox_keys_missing', 'GTA VI save key file (keys.json) is required to pack PS5 ASAV save data')
        updated_tpl, when = encsave.newer_header(asav_template)
        asav = xboxsave.encode(jsav, updated_tpl, keys, version=xboxsave.PS5)
        if inner_file == 'memory.dat':
            packed_save = xboxsave.to_ps5_autosave_file(asav, old=raw_old_save)
        else:
            packed_save = asav
    else:
        when = int(time.time())
        packed_save = jsav

    buf = io.BytesIO()
    replaced_inner = False
    replaced_sfo = False
    with zipfile.ZipFile(buf, 'w', compression=zipfile.ZIP_STORED) as zf:
        for name, data in entries:
            low = name.lower()
            if low == inner_file.lower():
                zf.writestr(inner_file, packed_save)
                replaced_inner = True
            elif low == 'sce_sys/param.sfo':
                zf.writestr('sce_sys/param.sfo', sfo_raw)
                replaced_sfo = True
            else:
                zf.writestr(name, data)
        if not replaced_inner:
            zf.writestr(inner_file, packed_save)
        if not replaced_sfo:
            zf.writestr('sce_sys/param.sfo', sfo_raw)

    return buf.getvalue(), {
        'account': target_account,
        'accountChanged': account_changed,
        'time': when,
        'jsavSha256': hashlib.sha256(jsav).hexdigest(),
        'inner': inner_file,
        'packedSize': len(packed_save),
    }
