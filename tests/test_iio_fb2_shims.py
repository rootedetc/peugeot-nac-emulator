"""Offline checks for the DrumSlayers-derived guest preload shims."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'emulator-rt' / 'guest-src'


class ShimTests(unittest.TestCase):
    def test_build_scripts_and_arm_artifacts(self):
        assets = Path(os.environ.get('NAC_ASSETS', str(ROOT)))
        zig = assets / 'tools/zig/zig'
        libc = assets / 'firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/libc.so.6'
        libdl = libc.with_name('libdl.so.2')
        for name in ('iio', 'fb2'):
            subprocess.run(['sh', '-n', str(SRC / f'build_{name}_shim.sh')], check=True)
        if not (zig.is_file() and libc.is_file() and libdl.is_file()):
            self.skipTest('Zig and guest libraries are required for cross compilation')
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            target = repo / 'emulator-rt/guest-src'
            target.mkdir(parents=True)
            for name in ('iio', 'fb2'):
                for file in (f'build_{name}_shim.sh', f'nac_{name}_shim.c'):
                    shutil.copy(SRC / file, target / file)
                subprocess.run(['sh', str(target / f'build_{name}_shim.sh')],
                               check=True, env={**os.environ, 'NAC_ASSETS': str(assets)})
                elf = (repo / f'emulator-rt/guest/libNac{name}Shim.so').read_bytes()
                self.assertEqual(elf[:6], b'\x7fELF\x01\x01')
                self.assertEqual(int.from_bytes(elf[18:20], 'little'), 40)
                for symbol in (b'open\0', b'open64\0', b'ioctl\0'):
                    self.assertIn(symbol, elf)

    def test_host_interposition_and_ioctl(self):
        # Substitute OS calls so the ARM 32-bit pointer ABI can be checked on
        # 64-bit hosts, including hosts without Linux's /proc filesystem.
        harnesses = {
            'iio': r'''
#include <sys/types.h>
#include <sys/stat.h>
#include <string.h>
#include <stdint.h>
static char opened[1024];
static int fake_open(const char *p, int flags, ...) { (void)flags; strcpy(opened,p); return 42; }
static int fake_ioctl(int fd, unsigned long req, void *arg) { (void)fd; (void)req; (void)arg; return 73; }
static void *fake_dlsym(void *h, const char *s) { (void)h; return !strcmp(s,"ioctl") ? (void *)fake_ioctl : (void *)fake_open; }
static ssize_t fake_readlink(const char *p, char *out, size_t n) { const char *s="/tmp/iio_test"; (void)p; (void)n; memcpy(out,s,strlen(s)); return strlen(s); }
static int fake_fstat(int fd, struct stat *st) { (void)fd; st->st_size=12345; return 0; }
#define dlsym fake_dlsym
#define readlink fake_readlink
#define fstat fake_fstat
#define open shim_open
#define open64 shim_open64
#define ioctl shim_ioctl
#include "SOURCE"
int main(void) {
 unsigned size=0;
 setenv("IIO_DIR", "/tmp/images", 1);
 if (shim_open("/proc/oip/ssw/shm_access/iio_test", 0)!=42 || strcmp(opened,"/tmp/images/iio_test")) return 1;
 if (shim_open64("/ordinary", 0)!=42 || strcmp(opened,"/ordinary")) return 2;
 if (shim_ioctl(42, GET_SIZE, &size) || size!=12345) return 3;
 if (shim_ioctl(42, 123, &size)!=73) return 4;
 return 0;
}
''',
            'fb2': r'''
#include <sys/types.h>
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#include <stdio.h>
static char opened[1024]; static size_t written;
static int fake_open(const char *p, int flags, ...) { (void)flags; strcpy(opened,p); return 42; }
static int fake_ioctl(int fd, unsigned long req, void *arg) { (void)fd; (void)req; (void)arg; return 73; }
static void *fake_dlsym(void *h, const char *s) { (void)h; return !strcmp(s,"ioctl") ? (void *)fake_ioctl : (void *)fake_open; }
static void *fake_mmap(void *p, size_t n, int prot, int flags, int fd, off_t off) { (void)p; (void)n; (void)prot; (void)flags; (void)fd; (void)off; return (void *)(uintptr_t)0x12340000; }
static size_t fake_fwrite(const void *p, size_t s, size_t n, FILE *f) { (void)f; if ((uintptr_t)p!=0x12340000 || s!=1) return 0; written=n; return n; }
#define dlsym fake_dlsym
#define mmap fake_mmap
#define fwrite fake_fwrite
#define open shim_open
#define open64 shim_open64
#define ioctl shim_ioctl
#include "SOURCE"
int main(int argc, char **argv) {
 uint32_t w[5]={0}; (void)argc;
 if (shim_open64("/dev/fb2", 0)!=42 || strcmp(opened,"/dev/null")) return 1;
 if (shim_ioctl(42, CREATE, w) || w[1]!=BUFFER || w[2]!=0x12340000 || w[3]) return 2;
 setenv("NAC_FB2_DUMP_DIR", argv[1], 1); w[1]=0x12340000; w[4]=PICTURE+24;
 if (shim_ioctl(42, SEND, w) || written!=PICTURE+24) return 3;
 w[4]=BUFFER+1; if (shim_ioctl(42, SEND, w)!=-1 || errno!=EINVAL) return 4;
 if (shim_ioctl(41, SEND, w)!=73) return 5;
 return 0;
}
''',
        }
        with tempfile.TemporaryDirectory() as tmp:
            for name, harness in harnesses.items():
                c = Path(tmp) / (name + '.c')
                exe = Path(tmp) / name
                c.write_text(harness.replace('SOURCE', str(SRC / f'nac_{name}_shim.c')))
                subprocess.run(['cc', '-D_GNU_SOURCE=1', str(c), '-o', str(exe)], check=True)
                subprocess.run([str(exe), tmp], check=True)
            self.assertTrue((Path(tmp) / '000000').exists())


if __name__ == '__main__':
    unittest.main()
