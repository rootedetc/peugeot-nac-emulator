"""Check the real GDBus listener against a private, controlled peer."""
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class HomeBus(unittest.TestCase):
    def test_guest_loader_relocation_walk(self):
        # Exercise only the observer compile command, with the same libraries
        # and linker script as the launcher. No guest or boot assets executed.
        assets = Path(os.environ.get('NAC_ASSETS', ROOT))
        zig = assets / 'tools/zig/zig'
        lib = assets / 'firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib'
        if not zig.is_file() or not (lib / 'libgio-2.0.so.0').is_file():
            self.skipTest('set NAC_ASSETS to the guest libraries and Zig checkout')
        launcher = (ROOT / 'run-native-qemu.sh').read_text()
        build = launcher.split('if [ "$home_bus" = 1 ]; then', 1)[1].split('\n            fi\n', 1)[0]
        self.assertNotIn('qemu', build)
        self.assertIn('nac_home_bus.ld', build)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'gal/nac-home-bus'
            out.parent.mkdir()
            subprocess.run(['sh', '-ec', build], cwd=ROOT, check=True,
                           env=dict(os.environ, zig=str(zig), assets=str(assets), tmp=tmp))
            data = out.read_bytes()

        self.assertEqual(data[:6], b'\x7fELF\x01\x01')
        self.assertEqual(struct.unpack_from('<H', data, 18)[0], 40)  # EM_ARM
        phoff, = struct.unpack_from('<I', data, 28)
        entsize, count = struct.unpack_from('<HH', data, 42)
        headers = [struct.unpack_from('<8I', data, phoff + i * entsize)
                   for i in range(count)]
        loads = [h for h in headers if h[0] == 1]
        dynamic, = [h for h in headers if h[0] == 2]
        tags = dict(struct.iter_unpack('<II', data[dynamic[1]:dynamic[1]+dynamic[4]]))
        # DT_REL + DT_RELSZ must meet DT_JMPREL. The stock eager loader
        # advances by 8 through both tables, including any intervening gap.
        start, size, plt, plt_size = tags[17], tags[18], tags[23], tags[2]
        self.assertEqual(tags[20], 17)  # DT_PLTREL == DT_REL
        self.assertEqual(start + size, plt)
        self.assertGreater(plt_size, 0)
        end = plt + plt_size
        exidx, = [h for h in headers if h[0] == 0x70000001]
        self.assertGreaterEqual(exidx[2], end)
        segment, = [h for h in loads if h[2] <= start and end <= h[2]+h[4]]
        for addr in range(start, end, 8):
            target, info = struct.unpack_from('<II', data, segment[1]+addr-segment[2])
            self.assertIn(info & 255, (21, 22, 23))  # GLOB_DAT, JUMP_SLOT, RELATIVE
            self.assertTrue(any(h[6] & 2 and h[2] <= target and target+4 <= h[2]+h[5]
                                for h in loads), hex(target))

    def test_owner_deadline_and_overflow(self):
        if not shutil.which('pkg-config') or subprocess.call(
                ['pkg-config', '--exists', 'gio-2.0']):
            self.skipTest('Host GIO development files unavailable')
        flags = subprocess.check_output(
            ['pkg-config', '--cflags', '--libs', 'gio-2.0'], text=True).split()
        with tempfile.TemporaryDirectory(dir='/tmp') as tmp:
            server = Path(tmp) / 'server'
            watch = Path(tmp) / 'watch'
            for exe, src in ((server, 'tests/stock_home_bus_fixture.c'),
                             (watch, 'emulator-rt/guest-src/nac_home_bus.c')):
                subprocess.run(['cc', '-Wall', '-Wextra', '-Werror', '-DWATCH_MS=1200',
                                str(ROOT / src), '-o', str(exe), *flags], check=True)
            def run(name, **env):
                with subprocess.Popen([server, 'unix:path=' + tmp + '/' + name],
                                      stdout=subprocess.PIPE, text=True,
                                      env=dict(os.environ, **env)) as peer:
                    try:
                        address = peer.stdout.readline().strip()
                        self.assertTrue(address.startswith('unix:path='))
                        return subprocess.check_output(
                            [watch], env=dict(os.environ, DBUS_SYSTEM_BUS_ADDRESS=address),
                            timeout=5, text=True)
                    finally:
                        peer.terminate()

            out = run('ready')
            self.assertIn('owner=:1.7', out)
            self.assertIn('owner=:1.8', out)
            rows = [s for s in out.splitlines() if s.startswith('NAC_HOME_BUS_SIGNAL')]
            self.assertEqual(len(rows), 16)
            self.assertIn('sender=:1.7', rows[0])
            self.assertIn('(32, 0, 178)', rows[0])
            self.assertIn('sender=:1.8', rows[1])
            self.assertIn('(33, 0, 178)', rows[1])
            self.assertIn('closed=0 signals=22 ignored=2 changes=1 overflow=6', out)
            deadline = int(out.split('deadline_ms=')[1].split()[0])
            end = int(out.split('NAC_HOME_BUS_END t_ms=')[1].split()[0])
            self.assertTrue(deadline <= end < deadline + 500)

            out = run('late', FIXTURE_NO_OWNER='1')
            self.assertIn('owner=unverified', out)
            self.assertNotIn('sender=:1.7', out)
            self.assertIn('sender=:1.8', out)
            self.assertIn('signals=21 ignored=3 changes=1 overflow=5', out)
