"""Exercise the status-line preload against real, disposable Linux SysV SHM."""
import ctypes
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SOURCE = (Path(__file__).resolve().parents[1] / 'emulator-rt/guest-src'
          / 'nac_statusline_shm.c')

# Redirect keyfile lookup to this test's private directory, and confine any
# reintroduced /proc/sysvipc/shm scan to segments owned by this test.
FIXTURE = r'''
#include <stdio.h>
#include <stdlib.h>
#include <sys/ipc.h>
#include <unistd.h>
extern int __real_access(const char *, int);
extern key_t __real_ftok(const char *, int);
extern FILE *__real_fopen(const char *, const char *);
FILE *__wrap_fopen(const char *path, const char *mode) {
    return __real_fopen(getenv("TEST_IPC_LIST"), mode);
}
int __wrap_access(const char *path, int mode) {
    return __real_access(getenv("TEST_QT_KEYFILE"), mode);
}
key_t __wrap_ftok(const char *path, int id) {
    return __real_ftok(getenv("TEST_QT_KEYFILE"), id);
}
int main(void) { return 99; }
'''


@unittest.skipUnless(sys.platform.startswith('linux') and shutil.which('cc'),
                     'requires Linux SysV IPC and a C compiler')
class NativeStatuslineShm(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.work = Path(tmp.name)
        fixture = cls.work / 'fixture.c'
        fixture.write_text(FIXTURE)
        cls.exe = cls.work / 'statusline'
        subprocess.run(['cc', str(SOURCE), str(fixture), '-Wl,--wrap=access',
                        '-Wl,--wrap=ftok', '-Wl,--wrap=fopen', '-o', str(cls.exe)],
                       check=True, capture_output=True)
        cls.libc = ctypes.CDLL(None, use_errno=True)
        cls.libc.shmat.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_int]
        cls.libc.shmat.restype = ctypes.c_void_p
        cls.libc.shmdt.argtypes = [ctypes.c_void_p]

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=self.work)
        self.addCleanup(tmp.cleanup)
        self.keyfile = Path(tmp.name) / 'statusline-key'
        self.ipc_list = Path(tmp.name) / 'shm'
        self.ipc_list.touch()

    def allocate(self, size, *, keyed=False):
        key = 0  # IPC_PRIVATE: isolated from any existing host segments.
        if keyed:
            self.keyfile.touch()
            key = self.libc.ftok(os.fsencode(self.keyfile), ord('Q'))
            self.assertNotEqual(key, -1)
        sid = self.libc.shmget(key, ctypes.c_size_t(size), 0o3600)
        self.assertGreaterEqual(sid, 0, os.strerror(ctypes.get_errno()))
        self.addCleanup(self.libc.shmctl, sid, 0, None)  # IPC_RMID
        addr = self.libc.shmat(sid, None, 0)
        self.assertNotEqual(addr, ctypes.c_void_p(-1).value)
        self.addCleanup(self.libc.shmdt, addr)
        with self.ipc_list.open('a') as handle:
            handle.write(f'{key} {sid} 600 {size}\n')
        return addr

    def run_helper(self, mode='write-keyed'):
        return subprocess.run([str(self.exe)], env={**os.environ,
                              'TEST_QT_KEYFILE': str(self.keyfile),
                              'TEST_IPC_LIST': str(self.ipc_list),
                              'NAC_STATUSLINE_MODE': mode,
                              'NAC_STATUSLINE_TIME': 'qrc:/TestTime.qml',
                              'NAC_STATUSLINE_TEMP': ''}, check=False)

    def test_missing_key_cannot_write_watchdog_segment(self):
        watchdog = self.allocate(4104)
        result = self.run_helper('write')  # Compatibility with older brokers.
        self.assertEqual(ctypes.string_at(watchdog, 4104), bytes(4104))
        self.assertEqual(result.returncode, 1)

    def test_missing_key_cannot_write_same_size_decoy(self):
        decoy = self.allocate(3213)
        self.assertEqual(self.run_helper().returncode, 1)
        self.assertEqual(ctypes.string_at(decoy, 3213), bytes(3213))

    def test_right_key_cannot_write_wrong_size_segment(self):
        watchdog = self.allocate(4104, keyed=True)
        self.assertEqual(self.run_helper().returncode, 1)
        self.assertEqual(ctypes.string_at(watchdog, 4104), bytes(4104))

    def test_writes_only_to_keyed_statusline_segment(self):
        watchdog = self.allocate(4104)
        statusline = self.allocate(3213, keyed=True)
        self.assertEqual(self.run_helper().returncode, 0)
        self.assertEqual(ctypes.string_at(watchdog, 4104), bytes(4104))
        self.assertEqual(ctypes.string_at(statusline), b'qrc:/TestTime.qml')
