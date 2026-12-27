# SPDX-License-Identifier: GPL-3.0-or-later
import json
import socket
import tempfile
import threading
import unittest
from pathlib import Path
from nac_emu_backend import Backend


class BackendTest(unittest.TestCase):
    def test_qmp_screenshot_pointer_and_home(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'qmp'
            counter = Path(tmp) / 'home'
            counter.write_text('0\n')
            server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            server.bind(str(path))
            server.listen(3)
            requests = []
            def serve():
                for _ in range(3):
                    conn, _ = server.accept()
                    with conn, conn.makefile('rwb') as stream:
                        stream.write(b'{"QMP":{}}\n'); stream.flush()
                        for _ in range(2):
                            request = json.loads(stream.readline())
                            requests.append(request)
                            if request['execute'] == 'screendump':
                                Path(request['arguments']['filename']).write_bytes(b'P6\n1 1\n255\n\0\0\0')
                            stream.write(b'{"event":"ignored"}\n{"return":{}}\n'); stream.flush()
            thread = threading.Thread(target=serve, daemon=True)
            thread.start()
            backend = Backend(path, counter)
            self.assertTrue(backend.screenshot().startswith(b'P6'))
            backend.pointer(0, 0, 1)
            backend.pointer(1919, 719, 0)
            backend.home()
            thread.join(2)
            server.close()
            self.assertFalse(thread.is_alive())
            self.assertEqual(counter.read_text(), '1\n')
            events = [r['arguments']['events'] for r in requests if r['execute'] == 'input-send-event']
            self.assertEqual(events[0][2]['data']['down'], True)
            self.assertEqual(events[1][0]['data']['value'], 32767)
            self.assertEqual(events[1][2]['data']['down'], False)

    def test_queue_and_unsupported_device(self):
        with tempfile.TemporaryDirectory() as tmp:
            queue = Path(tmp) / 'queue'
            backend = Backend(queue=queue)
            backend.key('vuckey 0501240501')
            self.assertTrue(queue.read_text().strip())
            with self.assertRaises(ValueError):
                backend.key('vuckey2 00')

    def test_demo_requires_explicit_targets(self):
        backend = Backend()
        for action in (backend.home, backend.screenshot, lambda: backend.key('vuckey 01')):
            with self.assertRaises(RuntimeError):
                action()


if __name__ == '__main__':
    unittest.main()
