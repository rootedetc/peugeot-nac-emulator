"""Private host FIFO fixtures only. Linux inotify needs guest confirmation."""
import os
from pathlib import Path
import select
import subprocess
import sys
import tempfile
import time
import unittest

SRC = Path(__file__).resolve().parents[1] / 'emulator-rt/guest-src/nac_vuc_watch.c'


class VucWatch(unittest.TestCase):
    def test_inherited_fifo_is_not_drained(self):
        with tempfile.TemporaryDirectory() as tmp:
            fifo = Path(tmp) / 'key'
            watch = Path(tmp) / 'watch'
            subprocess.run(['cc', '-Wall', '-Wextra', '-Werror', str(SRC),
                            '-o', str(watch)], check=True)
            os.mkfifo(fifo)
            fd = os.open(fifo, os.O_RDWR | os.O_NONBLOCK)
            try:
                # Darwin reports zero for FIONREAD on O_RDWR named FIFOs.
                # Exercise its read endpoint, and the actual keeper mode on Linux.
                redirect = '9<' if sys.platform == 'darwin' else '9<>'
                cmd = ['sh', '-c', f'exec {redirect}"$1"; exec "$2" "$1"',
                       'sh', str(fifo), str(watch)]
                with subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=0) as proc:
                    def expect(token):
                        limit = time.monotonic() + 3
                        data = b''
                        while token not in data:
                            remaining = limit - time.monotonic()
                            self.assertGreater(remaining, 0, data)
                            self.assertTrue(select.select([proc.stdout], [], [], remaining)[0], data)
                            block = os.read(proc.stdout.fileno(), 4096)
                            self.assertTrue(block, data)
                            data += block

                    try:
                        expect(b'bytes=0 ')
                        os.write(fd, b'first')
                        expect(b'bytes=5 ')
                        os.write(fd, b'again')
                        expect(b'bytes=10 ')
                        self.assertEqual(os.read(fd, 10), b'firstagain')
                        expect(b'bytes=0 ')
                        fifo.unlink()
                        os.mkfifo(fifo)
                        expect(b'NAC_VUC_WATCH_ERROR=')
                        self.assertEqual(proc.wait(timeout=2), 1)
                    finally:
                        if proc.poll() is None:
                            proc.kill()
                fifo.unlink()
                fifo.write_bytes(b'wrong node')
                result = subprocess.run(cmd, capture_output=True, timeout=2)
                self.assertEqual(result.returncode, 1)
                self.assertIn(b'SKIP=identity', result.stdout)
                self.assertEqual(fifo.read_bytes(), b'wrong node')
            finally:
                os.close(fd)
