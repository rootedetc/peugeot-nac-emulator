"""Host-side behavioral checks for the guest compatibility shims."""
import ctypes
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'emulator-rt' / 'guest-src'


class CompatShims(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.libs = {}
        for name in ('vlow_stub', 'gyro_sleep', 'luc_compat'):
            source = SRC / f'nac_{name}.c'
            if name == 'gyro_sleep':
                harness = '''#include <time.h>\n#include <errno.h>\nlong sec, nsec; int calls;\nint fake_sleep(const struct timespec *a, struct timespec *b) { sec=a->tv_sec; nsec=a->tv_nsec; calls++; if (calls==1) { errno=EINTR; return -1; } return 0; }\n#define nanosleep fake_sleep\n#include "%s"\n''' % source
            elif name == 'luc_compat':
                harness = '''#include <string.h>\n#include <stddef.h>\nstatic int getsize(unsigned a,const char*b,unsigned c,unsigned d) { return 71; }\nstatic int readkey(unsigned a,const char*b,unsigned c,unsigned d,unsigned char*e,int f) { return 72; }\nstatic int path(unsigned a,const char*b,unsigned c,unsigned d,char**e,unsigned*f) { if (b && !strcmp(b,"success")) return 42; return -1; }\nstatic void *fake_dlsym(void *h,const char *s) { if (!strcmp(s,"pclKeyGetSize")) return (void *)getsize; if (!strcmp(s,"pclKeyReadData")) return (void *)readkey; return (void *)path; }\n#define dlsym fake_dlsym\n#include "%s"\n''' % source
            else:
                harness = f'#include "{source}"\n'
            cfile = Path(cls.tmp.name) / f'{name}.c'
            sofile = Path(cls.tmp.name) / f'{name}.so'
            cfile.write_text(harness)
            subprocess.run(['cc', '-shared', '-fPIC', '-o', str(sofile), str(cfile)], check=True)
            cls.libs[name] = ctypes.CDLL(str(sofile))

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_vlow_exports_and_codes(self):
        lib = self.libs['vlow_stub']
        groups = {
            0: 'init deinit sync',
            0xffbefff9: 'get_data get_size handle_open handle_get_data handle_get_size',
            0xffbefff7: 'handle_close handle_set_data set_data delete_data create_backup get_backup restore_backup get_status_notification_clbk get_keys_list_names get_keys_list_size',
        }
        for expected, names in groups.items():
            for name in names.split():
                self.assertEqual(getattr(lib, 'plugin_' + name)() & 0xffffffff, expected, name)

    def test_sleep(self):
        lib = self.libs['gyro_sleep']
        calls = ctypes.c_int.in_dll(lib, 'calls')
        self.assertEqual(lib.oslib_TaskMilliSleep(-1), 23)
        self.assertEqual(calls.value, 0)
        self.assertEqual(lib.oslib_TaskMilliSleep(0), 0)
        self.assertEqual(calls.value, 2)
        self.assertEqual(ctypes.c_long.in_dll(lib, 'nsec').value, 40000000)
        self.assertEqual(lib.oslib_TaskMilliSleep(1250), 0)
        self.assertEqual(ctypes.c_long.in_dll(lib, 'sec').value, 1)
        self.assertEqual(ctypes.c_long.in_dll(lib, 'nsec').value, 250000000)

    def test_luc_and_path(self):
        lib = self.libs['luc_compat']
        get = lib.pclKeyGetSize
        get.argtypes = [ctypes.c_uint, ctypes.c_char_p, ctypes.c_uint, ctypes.c_uint]
        read = lib.pclKeyReadData
        read.argtypes = get.argtypes + [ctypes.c_void_p, ctypes.c_int]
        create = lib.pclFileCreatePath
        create.argtypes = get.argtypes + [ctypes.POINTER(ctypes.c_void_p), ctypes.POINTER(ctypes.c_uint)]
        key = b'ERG_OVIP_HMI_LAST_APP_ID'
        old = os.environ.get('LUC_UNIT')
        try:
            os.environ.pop('LUC_UNIT', None)
            self.assertEqual(get(0, key, 0, 0), 71)
            os.environ['LUC_UNIT'] = 'Radio.service'
            self.assertEqual(get(0, key, 0, 0), 13)
            self.assertEqual(get(0, b'other', 0, 0), 71)
            buf = ctypes.create_string_buffer(4)
            self.assertEqual(read(0, key, 0, 0, buf, 4), 4)
            self.assertEqual(buf.raw, b'Radi')
            self.assertEqual(read(0, key, 0, 0, buf, -1), 0)
            self.assertEqual(read(0, b'other', 0, 0, buf, 4), 72)
            ptr, size = ctypes.c_void_p(), ctypes.c_uint()
            self.assertEqual(create(0, b'success', 0, 0, ctypes.byref(ptr), ctypes.byref(size)), 42)
            self.assertEqual(create(0, b'picture', 0, 0, ctypes.byref(ptr), ctypes.byref(size)), 0)
            self.assertEqual(ctypes.string_at(ptr), b'/tmp')
            self.assertEqual(size.value, 4)
            libc = ctypes.CDLL(None)
            libc.free.argtypes = [ctypes.c_void_p]
            libc.free(ptr)
        finally:
            if old is None:
                os.environ.pop('LUC_UNIT', None)
            else:
                os.environ['LUC_UNIT'] = old


if __name__ == '__main__':
    unittest.main()
