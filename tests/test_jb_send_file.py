"""A save file from this PC straight into a PS5 slot (POST /api/jb-ps5/send-file/inspect, then /api/jb-ps5/send-file),
without opening it in the editor, against the mock PS5 of test_jb_ps5."""
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import http.client
import io
import json
import threading
import time
import unittest
import urllib.parse
import zipfile
from http.server import ThreadingHTTPServer
from tempfile import TemporaryDirectory
from unittest.mock import patch

from test_jb_ps5 import PS5_SAVE_PATH, MockPs5Payload, app, encsave, jbps5, make_ps5_bundle, X
from test_encrypted_saves import SMALL, asav_of, image
from test_platforms import money_jsav
from test_xboxsave import KEYS

FOLDER = PS5_SAVE_PATH.rsplit('/', 1)[0]
SLOT4 = FOLDER + '/sdimg_SAVEDATASARC0004'


def zipped(files):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as z:
        for name, data in files.items():
            z.writestr(name, data)
    return buf.getvalue()


class SendFileTests(unittest.TestCase):
    def setUp(self):
        raw3, bundle3 = make_ps5_bundle('sdimg_SAVEDATASARC0003', jsav=money_jsav(1000))
        self.raw4, self.bundle4 = make_ps5_bundle('sdimg_SAVEDATASARC0004', jsav=money_jsav(9999))
        self.ps5 = MockPs5Payload(raw3, bundle3, extra_slots={SLOT4: (self.raw4, self.bundle4)})
        self.ps5.start()
        self.addCleanup(self.ps5.stop)
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.data = pathlib.Path(tmp.name)
        for d in (app.CFG, app.STATE, app.LOCAL_PREVIOUS, app.JB_LAST_FILE_SEND):
            self.addCleanup(lambda d=d, was=dict(d): (d.clear(), d.update(was)))
        p = patch.multiple(app, DATA=self.data, xbox_keys=lambda: KEYS)
        p.start()
        self.addCleanup(p.stop)
        app.CFG.clear()
        app._clear_session_fields(app.STATE)
        app.STATE.update(localEdit=False, jbPs5=None, encrypted=None, platform=None)
        app.LOCAL_PREVIOUS.clear()
        app.JB_LAST_FILE_SEND.clear()
        srv = ThreadingHTTPServer(('127.0.0.1', 0), app.H)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(lambda: (srv.shutdown(), srv.server_close()))
        self.port = srv.server_address[1]

    def req(self, method, path, body=None):
        raw = b'' if body is None else body if isinstance(body, bytes) else json.dumps(body).encode()
        headers = {} if body is None else {'Content-Type': 'application/octet-stream' if isinstance(body, bytes) else 'application/json'}
        conn = http.client.HTTPConnection('127.0.0.1', self.port, timeout=20)
        conn.request(method, path, body=raw, headers=headers)
        r = conn.getresponse()
        out = json.loads(r.read())
        conn.close()
        return r.status, out

    def inspect(self, name, data):
        return self.req('POST', '/api/jb-ps5/send-file/inspect?' + urllib.parse.urlencode({'name': name}), data)

    def send(self, info, target=SLOT4, save=0, **more):
        return self.req('POST', '/api/jb-ps5/send-file', {'id': info['id'], 'save': save, 'fileName': info['fileName'],
                        'host': '127.0.0.1', 'port': self.ps5.port, 'targetPath': target, 'confirmOverwrite': True, **more})

    def done(self):
        for _ in range(200):
            _, st = self.req('GET', '/api/state')
            if st['job']['status'] != 'running':
                return st
            time.sleep(0.05)
        self.fail('job timed out')

    def sent(self, name, data, save=0):
        """Inspect, send to SLOT4, and the JSAV the PS5 was given there."""
        code, info = self.inspect(name, data)
        self.assertEqual(code, 200, info)
        code, out = self.send(info, save=save)
        self.assertEqual(code, 200, out)
        st = self.done()
        self.assertEqual(st['job']['status'], 'done', st['job'])
        push = self.ps5.pushes[-1]
        self.assertEqual((push['path'], push['aid']), (SLOT4, None))
        with zipfile.ZipFile(io.BytesIO(push['zip'])) as z, zipfile.ZipFile(io.BytesIO(self.bundle4)) as was:
            self.assertEqual(sorted(z.namelist()), sorted(was.namelist()))
            for part in ('sce_sys/keystone', 'sce_sys/param.sfo', 'PS5IMAGE'):      # the slot keeps its own
                self.assertEqual(z.read(part), was.read(part))
            return X.decode(z.read('SARC0004'), KEYS)[0], st

    def test_any_name_goes_in_byte_for_byte_and_the_old_save_is_backed_up(self):
        jsav = money_jsav(4321)
        got, st = self.sent('my edited save (2).dat', jsav)
        self.assertEqual(got, jsav)
        last = st['jbPs5Status']['lastFileSend']
        self.assertEqual((last['targetPath'], last['fileName']), (SLOT4, 'my edited save (2).dat'))
        with zipfile.ZipFile(last['pcBackup']) as z:
            self.assertEqual(z.read('raw/sdimg_SAVEDATASARC0004'), self.raw4)
        self.assertFalse(st['localEdit'])                       # never opened in the editor

    def test_container_zip_and_own_backup(self):
        jsav = money_jsav(777)
        asav = asav_of('sdimg_SAVEDATASARC0001', jsav)
        raw, bundle = make_ps5_bundle('sdimg_SAVEDATASARC0001', jsav=jsav)
        backup = jbps5.save_immutable_backup(self.data / 'b', 'ps5', '1', 'PPSA01547', 'sdimg_SAVEDATASARC0001', raw, bundle)
        for name, data in (('SARC0001', asav), ('PPSA01547_edited.zip', bundle), ('site.zip', zipped({'x/SARC0001': jsav})),
                           (backup.name, backup.read_bytes())):
            with self.subTest(name):
                self.assertEqual(self.sent(name, data)[0], jsav)

    def test_other_ps5_trailer_is_read(self):
        jsav = money_jsav(2500)
        asav = bytearray(asav_of('sdimg_SAVEDATASARC0000', jsav))
        asav[X.parse_header(bytes(asav)).end - 1] ^= 0xFF
        self.assertEqual(self.sent('SARC0000', bytes(asav))[0], jsav)

    def test_zip_of_several_sends_the_one_chosen(self):
        data = zipped({'SARC0001': money_jsav(11), 'SARC0002': money_jsav(22)})
        _, info = self.inspect('two.zip', data)
        pick = next(s['id'] for s in info['saves'] if s['name'] == 'SARC0002')
        self.assertEqual(self.sent('two.zip', data, save=pick)[0], money_jsav(22))

    def test_files_that_are_no_save_are_refused_before_the_ps5(self):
        good = money_jsav(5)
        for name, data, code in (
                ('notes.txt', b'hello, this is not a save', None), ('SARC0001', b'{"a": 1}', 'platform_json_only'),
                ('SARC0001', good[:len(good) // 2], 'file_partial'), ('x.zip', zipped({'a.txt': b'hi'}), None),
                ('bad.zip', b'PK\x03\x04garbage', None), ('sdimg_SAVEDATASARC0001', image(SMALL), 'file_ps5_image'),
                ('SARC0001', good.replace(b'"', b'!', 3), None)):
            with self.subTest(name=name, size=len(data)):
                status, out = self.inspect(name, data)
                self.assertEqual(status, 409, out)
                if code:
                    self.assertEqual(out['error'], code)
        self.assertEqual((self.ps5.pulls, self.ps5.pushes), ([], []))

    def test_guards(self):
        _, info = self.inspect('SARC0001', money_jsav(5))
        for more, code in (({'confirmOverwrite': False}, 'jb_overwrite_not_confirmed'), ({'confirmOverwrite': 1}, 'jb_overwrite_not_confirmed'),
                           ({'targetPath': '/user/home/1/../x'}, 'jb_bad_path'), ({'targetPath': ''}, 'jb_bad_path'),
                           ({'id': '../../etc'}, 'platform_no_upload'), ({'host': 'no such/host'}, None)):
            with self.subTest(more):
                status, out = self.send(info, **more)
                self.assertNotEqual(status, 200)
                if code:
                    self.assertEqual(out['error'], code)
        with patch.object(app, 'xbox_keys', lambda: None):
            self.assertEqual(self.send(info)[1]['error'], 'xbox_keys_missing')
        self.assertEqual((self.ps5.pulls, self.ps5.pushes), ([], []))

    def test_a_non_story_slot_is_refused_untouched(self):
        _, info = self.inspect('SARC0001', money_jsav(5))
        self.assertEqual(self.send(info, target=FOLDER + '/sdimg_OTHERGAME')[0], 200)
        self.assertEqual(self.done()['job']['error']['code'], 'jb_not_story')
        self.assertEqual((self.ps5.pulls, self.ps5.pushes), ([], []))

    def test_empty_filtered_saves_and_oversized_inner_zip_are_refused(self):
        fake = {'id': 'abc', 'supported': True, 'platform': 'ps5', 'saves': [{'id': 0, 'supported': False}]}
        with patch.object(app, 'platform_store', return_value=fake):
            status, out = self.inspect('empty.zip', b'anything')
            self.assertEqual(status, 409, out)
            self.assertEqual(out['error'], 'platform_no_saves')
        nested = zipped({'decrypted_bundle.zip': b'0' * 2048})
        with patch.object(app.platforms, 'MAX_UPLOAD', 1024):
            with self.assertRaises(app.Fail) as ctx:
                app.jb_file_inspect('backup.zip', nested)
            self.assertEqual(ctx.exception.code, 'platform_too_big')

    def test_invalid_send_body_and_save_index_are_refused(self):
        _, info = self.inspect('SARC0001', money_jsav(5))
        for bad_save in ('0', True, None, -0.5):
            with self.subTest(save=bad_save):
                status, out = self.send(info, save=bad_save)
                self.assertEqual(status, 409, out)
                self.assertEqual(out['error'], 'bad_request')
        status, out = self.req('POST', '/api/jb-ps5/send-file', ['not-a-dict'])
        self.assertEqual(status, 409, out)
        self.assertEqual(out['error'], 'bad_request')
        self.assertEqual((self.ps5.pulls, self.ps5.pushes), ([], []))


if __name__ == '__main__':
    unittest.main()
