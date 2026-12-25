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
import hashlib
import io
import ipaddress
import json
import os
import re
import socket
import struct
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
PAYLOAD_VERSION = '1.68.1'
CONNECT_TIMEOUT = 5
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


def normalize_cfg(cfg):
    if not isinstance(cfg, dict):
        return {'host': '', 'port': DEFAULT_PORT, 'elfldrPort': DEFAULT_ELFLDR_PORT}
    host = str(cfg.get('host') or '').strip()
    if host and not valid_host(host):
        raise ValueError('invalid PS5 IP address or hostname')
    return {
        'host': host,
        'port': check_port(cfg.get('port'), DEFAULT_PORT),
        'elfldrPort': check_port(cfg.get('elfldrPort'), DEFAULT_ELFLDR_PORT),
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


def health(host, port=DEFAULT_PORT):
    _, raw = _request('GET', _base_url(host, port) + '/api/jb/health', timeout=CONNECT_TIMEOUT)
    try:
        doc = json.loads(raw.decode('utf-8'))
    except ValueError as e:
        raise JbPs5Error('jb_bad_response', str(e)) from None
    if not isinstance(doc, dict) or doc.get('service') != 'savegarage-jb-ps5':
        raise JbPs5Error('jb_wrong_service', 'Port %d did not answer as savegarage-jb-ps5' % port)
    return doc


def list_saves(host, port=DEFAULT_PORT):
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


def send_elfldr(host, elf_path, elfldr_port=DEFAULT_ELFLDR_PORT, jb_port=DEFAULT_PORT):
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
        with socket.create_connection((host.strip(), port), timeout=10) as sock:
            sock.settimeout(30)
            sock.sendall(data)
    except OSError as e:
        raise JbPs5Error('jb_elfldr_unreachable', 'Cannot connect to elfldr on %s:%d (%s)' % (host.strip(), port, e)) from None

    deadline = time.monotonic() + 8.0
    last_err = None
    while time.monotonic() < deadline:
        time.sleep(0.6)
        try:
            return health(host.strip(), jb_port)
        except JbPs5Error as e:
            last_err = e
    raise last_err or JbPs5Error('jb_unreachable', 'Payload sent to :%d, but port %d did not respond yet' % (port, jb_port))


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
