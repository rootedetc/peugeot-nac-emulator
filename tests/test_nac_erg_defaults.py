"""Exercise registry parsing without shipping or requiring firmware data."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'emulator-rt/guest-src/nac_erg_defaults.c'

class ErgDefaultsTest(unittest.TestCase):
    def test_synthetic_registry(self):
        cc = shutil.which('cc')
        if not cc:
            self.skipTest('no C compiler')
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / 'registry').write_text(
                '1;KEY_LONG;0x123;1;{"data":"ff"}\n'
                '1;KEY;0x123;2;{"data":"01aB"}\n'
                '1;BAD;0x123;1;{"data":"fZ"}\n'
                '1;ODD;0x123;1;{"data":"123"}\n')
            (tmp / 'test.c').write_text('''
#define NAC_ERG_DEFAULTS_NO_PRELOAD
#include "nac_erg_defaults.c"
int main(void) {
 unsigned char b[3] = {0,0,0};
 if (registry_default("KEY", b, 1) != 2 || b[0] != 1 || b[1] != 0) return 1;
 if (registry_default("KEY", b, 3) != 2 || b[1] != 0xab) return 2;
 if (registry_default("KEY", 0, 0) != 2) return 3;
 if (registry_default("BAD", b, 3) != -1) return 4;
 if (registry_default("ODD", b, 3) != -1) return 5;
 if (registry_default("MISSING", b, 3) != -1) return 6;
 return 0;
}''')
            subprocess.run([cc, '-std=c99', '-Wall', '-Wextra', '-I', str(SRC.parent),
                            str(tmp / 'test.c'), '-o', str(tmp / 'test')], check=True)
            env = dict(os.environ, NAC_ERG_REGISTRY=str(tmp / 'registry'))
            subprocess.run([str(tmp / 'test')], env=env, check=True)

    def test_pcl_precedence_and_fallback(self):
        cc = shutil.which('cc')
        if not cc:
            self.skipTest('no C compiler')
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / 'registry').write_text('1;KEY;0x123;2;{"data":"01ab"}\n')
            (tmp / 'test.c').write_text('''
#define dlsym fake_dlsym
#include "nac_erg_defaults.c"
static int rc = -5;
static int real_read(unsigned a, const char *b, unsigned c, unsigned d, void *e, unsigned f) {
 (void)a; (void)b; (void)c; (void)d; (void)f;
 if (rc >= 0) ((unsigned char *)e)[0] = 0xee;
 return rc;
}
static int real_size(unsigned a, const char *b, unsigned c, unsigned d) {
 (void)a; (void)b; (void)c; (void)d; return rc;
}
void *fake_dlsym(void *h, const char *name) {
 (void)h;
 return name[6] == 'R' ? (void *)real_read : (void *)real_size;
}
int main(void) {
 unsigned char b[2] = {0,0};
 if (pclKeyReadData(0, "KEY", 0, 0, b, 1) != 1 || b[0] != 1) return 1;
 if (pclKeyGetSize(0, "KEY", 0, 0) != 2) return 2;
 if (pclKeyGetSize(0, "MISSING", 0, 0) != -5) return 3;
 rc = 1;
 if (pclKeyReadData(0, "KEY", 0, 0, b, 2) != 1 || b[0] != 0xee) return 4;
 if (pclKeyGetSize(0, "KEY", 0, 0) != 1) return 5;
 return 0;
}''')
            subprocess.run([cc, '-std=c99', '-Wall', '-Wextra', '-I', str(SRC.parent),
                            str(tmp / 'test.c'), '-o', str(tmp / 'test')], check=True)
            subprocess.run([str(tmp / 'test')],
                           env=dict(os.environ, NAC_ERG_REGISTRY=str(tmp / 'registry')), check=True)

if __name__ == '__main__':
    unittest.main()
