#!/usr/bin/env python3
"""Offline checks for the guest-side nac-gal2d window preload
(emulator-rt/guest-src/nac_gal2d_map.c).

The lane: the patched QEMU carries `nac-gal2d`, a 4 KiB MMIO page at guest
physical 0x0204c000 whose register 0 reads MAGIC 0x4e414732
(tools/patches/qemu-11.1.4-nac-gal2d.patch). The software libGAL shim
(`nac_gal_soft2d.c`) executes the compositor's 1920x720 rectangles on that
device instead of in TCG, but its ABI forbids device syscalls: it reads an
ALREADY MAPPED window from `NAC_GAL2D_MMIO=<hex vaddr>`
(tests/test_nac_gal_soft2d.py pins that with its forbidden-undefined set).

`libNacGal2dMap.so` is the "someone else" that owns the mapping. It is
preloaded into exactly one process — the stock compositor via
wayland.service.d/zz-gal-shim.conf — so its ELF constructor maps the page in
winston's own address space (no exec hop, which would discard the mapping)
and exports the address for libGAL's lazy probe.

The window is resolved through UIO first: wayland.service runs as User=graphic
(+SupplementaryGroups=video kmem) while /dev/mem is 0640 root:kmem, so the
original O_RDWR open there fails with EACCES and the offload never came up.
tools/native-lcdif.dtsi therefore declares

    nac_gal2d@0204c000 { compatible = "generic-uio"; reg = <0x0204c000 0x1000>; };

the root-only gal-bind.sh (Before=wayland.service) loads uio_of_genirq, finds
the uio whose name is "nac_gal2d", chowns it root:video 0660 and records it in
/run/nac-gal2d-uio. The preload reads that file, else scans /sys/class/uio,
and only falls back to /dev/mem when UIO is absent (unpatched QEMU / the DT
override not applied).

What this file pins (all offline; no QEMU, no device access, no firmware
bytes read or written):

1. Source contract: the constructor, the default device/offset/MAGIC, the
   `getenv("NAC_GAL2D_MMIO")` short-circuit for a runtime lane that already
   mapped the window, and no shell/exec shortcut.
2. Host behaviour, exercised for real: the source is compiled natively with
   `-DNAC_GAL2D_HOST_TEST` and loaded through ctypes in a subprocess, with
   `NAC_GAL2D_MAP_DEV` pointing at a temp file that stands in for the MMIO
   page. Covers the MAGIC hit (env exported, window readable), a
   zero-filled page (bad MAGIC -> silent fallback, no env), a missing device,
   a non-default offset, and a pre-existing NAC_GAL2D_MMIO (left untouched).
3. ARM build + ELF contract of the committed build product: ELF32/EM_ARM,
   soname libNacGal2dMap.so, DT_NEEDED exactly libc.so.6, and the expected
   device imports (open/mmap/close/munmap/setenv) present HERE — proving the
   split: mapping lives in this preload, never in libGAL.so.
4. Overlay wiring: tools/build_gal_shim_overlay.py packs
   nac-full/helpers/libNacGal2dMap.so (stage.sh copies helpers to /tmp/nac)
   and adds LD_PRELOAD=/tmp/nac/libNacGal2dMap.so to the wayland.service
   drop-in while keeping LD_LIBRARY_PATH=/tmp/nac/gal-shim; without the
   artifact the drop-in stays byte-identical (existing lane untouched).
5. Launcher wiring: run-native-qemu.sh builds the helper through
   tools/host_build_cache.py and passes --gal2d-map.

Honesty: vehicle_tested=false, installable=false. Runtime (QEMU) evidence is
the lane lead's step, not this test.
"""
import gzip
import mmap
import os
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import stock_full_boot  # noqa: E402  (Builder + cpio_parse)
import build_gal_shim_overlay  # noqa: E402

SRC = ROOT / 'emulator-rt' / 'guest-src' / 'nac_gal2d_map.c'
BUILD_SH = ROOT / 'emulator-rt' / 'guest-src' / 'build_gal2d_map.sh'
LAUNCHER = ROOT / 'run-native-qemu.sh'
MEMBER = 'nac-full/helpers/libNacGal2dMap.so'
PRELOAD = '/tmp/nac/libNacGal2dMap.so'
DROPIN = 'nac-full/run/systemd/system/wayland.service.d/zz-gal-shim.conf'
MAGIC = 0x4E414732
ROOTFS_REL = Path('firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root')
ASSETS = [Path(os.environ.get('NAC_ASSETS', ROOT)), ROOT,
          Path.home() / 'Documents' / 'peugeot']
ROOTFS = (Path(os.environ['NAC_GAL_ROOTFS'])
          if os.environ.get('NAC_GAL_ROOTFS') else
          next((path / ROOTFS_REL for path in ASSETS
                if (path / ROOTFS_REL / 'lib/libc.so.6').is_file()),
               ROOT / ROOTFS_REL))

# Runs in a fresh interpreter per case: dlopen runs the constructor, and the
# environment must not leak between cases (setenv happens inside the probe).
PROBE = r'''
import ctypes, json, sys
lib = ctypes.CDLL(sys.argv[1])
libc = ctypes.CDLL(None)
libc.getenv.restype = ctypes.c_char_p
lib.nac_gal2d_mapped_window.restype = ctypes.c_ulong
after_load = libc.getenv(b"NAC_GAL2D_MMIO")
rc = lib.nac_gal2d_map_init()
window = lib.nac_gal2d_mapped_window()
magic = None
if window:
    magic = ctypes.cast(window, ctypes.POINTER(ctypes.c_uint32))[0]
print(json.dumps({
    "rc": rc,
    "window": window,
    "magic": magic,
    "env_after_load": (after_load or b"").decode(),
    "env": (libc.getenv(b"NAC_GAL2D_MMIO") or b"").decode(),
}))
'''


def parse_elf32(data: bytes) -> dict:
    """Minimal ELF32 LSB reader: header, .dynsym/.dynstr/.dynamic summaries."""
    if data[:4] != b'\x7fELF' or data[4] != 1 or data[5] != 1:
        raise AssertionError('not a 32-bit little-endian ELF')
    e_type, e_machine = struct.unpack_from('<HH', data, 16)
    e_shoff, = struct.unpack_from('<I', data, 0x20)
    e_shentsize, e_shnum, e_shstrndx = struct.unpack_from('<HHH', data, 0x2e)
    sections = []
    for i in range(e_shnum):
        off = e_shoff + i * e_shentsize
        (sh_name, sh_type, _flags, _addr, sh_offset, sh_size,
         _link, _info, _align, _entsize) = struct.unpack_from('<10I', data, off)
        sections.append(dict(name=sh_name, type=sh_type, offset=sh_offset,
                             size=sh_size))
    shstr = sections[e_shstrndx]
    for section in sections:
        end = data.index(b'\0', shstr['offset'] + section['name'])
        section['sname'] = data[shstr['offset'] + section['name']:end].decode()
    by_name = {section['sname']: section for section in sections}
    defined, undefined = set(), set()
    dynsym, dynstr = by_name.get('.dynsym'), by_name.get('.dynstr')
    if dynsym and dynstr:
        strtab = data[dynstr['offset']:dynstr['offset'] + dynstr['size']]
        for i in range(dynsym['size'] // 16):
            off = dynsym['offset'] + i * 16
            st_name, _, _, _, _, st_shndx = struct.unpack_from('<IIIBBH', data, off)
            if not st_name:
                continue
            end = strtab.index(b'\0', st_name)
            name = strtab[st_name:end].decode()
            (defined if st_shndx else undefined).add(name)
    dynamic = {}
    if '.dynamic' in by_name:
        off = by_name['.dynamic']['offset']
        while True:
            tag, val = struct.unpack_from('<iI', data, off)
            if tag == 0:
                break
            dynamic.setdefault(tag, []).append(val)
            off += 8
    strtab = b''
    if dynsym and dynstr:
        strtab = data[dynstr['offset']:dynstr['offset'] + dynstr['size']]
    return dict(e_type=e_type, e_machine=e_machine, defined=defined,
                undefined=undefined, dynamic=dynamic, strtab=strtab)


def dynstr_of(elf: dict, index: int) -> str:
    """The string at DT_* entry `index` in .dynstr (NEEDED / SONAME helpers)."""
    strtab = elf['strtab']
    end = strtab.index(b'\0', index)
    return strtab[index:end].decode()


class SourceContract(unittest.TestCase):
    def setUp(self):
        self.src = SRC.read_text()

    def test_constructor_maps_before_libgal_uses_the_window(self):
        self.assertIn('__attribute__((constructor))', self.src)
        self.assertIn('nac_gal2d_map_init', self.src)
        self.assertIn('nac_gal2d_mapped_window', self.src)
        # One page, read-write, shared: the register window libGAL writes.
        self.assertIn('NAC_GAL2D_PAGE       4096ul', self.src)
        self.assertIn('NAC_MAP_SHARED', self.src)
        self.assertIn('NAC_PROT_READ | NAC_PROT_WRITE', self.src)

    def test_default_target_is_the_patched_qemu_page(self):
        self.assertIn('#define NAC_GAL2D_MAGIC      0x4e414732u', self.src)
        self.assertIn('#define NAC_GAL2D_PHYS       0x0204c000ul', self.src)
        self.assertIn('dev = "/dev/mem";', self.src)
        # ARM eglibc syscall values (no sysroot headers in the guest build).
        self.assertIn('#define NAC_O_SYNC      0x101000', self.src)
        self.assertIn('#define NAC_O_CLOEXEC   0x80000', self.src)

    def test_runtime_lane_export_wins_and_failure_is_silent(self):
        self.assertIn('env = getenv("NAC_GAL2D_MMIO");', self.src)
        self.assertIn('if (env && *env) return 1;', self.src)
        # Every bail-out is a bare return 0 / munmap+close: no exit, no abort,
        # no shell, no exec — the process keeps its software path.
        for bad in ('abort(', 'exit(', '_exit(', 'system(', 'execv(',
                    'execve(', 'execl(', 'popen(', 'fork('):
            self.assertNotIn(bad, self.src)
        self.assertGreaterEqual(self.src.count('return 0;'), 5)

    def test_uio_window_is_preferred_over_dev_mem(self):
        """User=graphic cannot open /dev/mem (0640 root:kmem) -> UIO first."""
        self.assertIn('#define NAC_GAL2D_UIO_PATH   "/run/nac-gal2d-uio"',
                      self.src)
        self.assertIn('#define NAC_GAL2D_UIO_CLASS  "/sys/class/uio"', self.src)
        self.assertIn('#define NAC_GAL2D_UIO_NAME   "nac_gal2d"', self.src)
        # discovery runs before the /dev/mem fallback, and a UIO window maps
        # offset 0 (page 0 of /dev/uioN IS the register page)
        i_uio = self.src.index('uio_device(uio, (int)sizeof(uio))')
        i_mem = self.src.index('        dev = "/dev/mem";')
        self.assertLess(i_uio, i_mem, 'UIO must be tried before /dev/mem')
        self.assertIn('offset = 0;', self.src)
        # the class scan is exactly the documented name match
        self.assertIn('if (!str_eq(line, NAC_GAL2D_UIO_NAME)) continue;',
                      self.src)

    def test_dtsi_declares_the_generic_uio_node(self):
        """The /dev/uioN node has to exist: uio_of_genirq binds generic-uio."""
        dtsi = (ROOT / 'tools/native-lcdif.dtsi').read_text()
        self.assertIn('compatible = "generic-uio";', dtsi)
        self.assertIn('nac_gal2d@0204c000', dtsi)
        self.assertIn('reg = <0x0204c000 0x1000>;', dtsi)
        # a root-level node: &{/} is the root of the composed board DTB
        self.assertIn('&{/} {', dtsi)

    def test_gal_bind_prepares_the_uio_node_before_wayland(self):
        """The node is 0600 root:root; gal-bind.sh (root) fixes that."""
        script = (ROOT / 'emulator-rt/guest/stock-overlay/gal-shim/'
                         'gal-bind.sh').read_text()
        self.assertIn('uio_of_genirq', script)
        self.assertIn('modprobe', script)
        self.assertIn('chown root:video', script)
        self.assertIn('chmod 0660', script)
        self.assertIn('/run/nac-gal2d-uio', script)
        unit = (ROOT / 'emulator-rt/guest/stock-overlay/gal-shim/'
                       'nac-gal-bind.service').read_text()
        self.assertIn('Before=wayland.service', unit)
        # ... and the unit is root: no User= override
        self.assertNotIn('User=', unit)

    def test_no_firmware_or_qemu_bytes_are_referenced(self):
        for forbidden in ('ubifs', 'firmware/', 'rootfs', 'NAND'):
            self.assertNotIn(forbidden, self.src)


class HostBehaviour(unittest.TestCase):
    """Real mapping behaviour against a stand-in MMIO page (no /dev/mem)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)
        cls.so = cls.dir / 'libNacGal2dMap.so'
        build = subprocess.run(
            ['cc', '-O2', '-DNAC_GAL2D_HOST_TEST', '-shared', '-fPIC',
             '-o', str(cls.so), str(SRC)],
            capture_output=True, text=True)
        if build.returncode != 0:
            raise unittest.SkipTest('host cc cannot build the preload: '
                                    + build.stderr.strip()[:200])

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def probe(self, env_extra):
        env = {k: v for k, v in os.environ.items()
               if k not in ('NAC_GAL2D_MMIO', 'NAC_GAL2D_MAP_DEV',
                            'NAC_GAL2D_MAP_OFFSET', 'NAC_GAL2D_MAP_TRACE',
                            'NAC_GAL2D_UIO_PATH', 'NAC_GAL2D_UIO_CLASS',
                            'NAC_GAL2D_UIO_DEV_DIR', 'NAC_GAL2D_UIO_INDEX')}
        env.update(env_extra)
        run = subprocess.run([sys.executable, '-c', PROBE, str(self.so)],
                             env=env, capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        import json
        return json.loads(run.stdout)

    def page(self, name, magic_at=0, size=4096):
        path = Path(self.dir) / name
        body = bytearray(size)
        if magic_at is not None:
            struct.pack_into('<I', body, magic_at, MAGIC)
        path.write_bytes(bytes(body))
        return path

    def test_magic_hit_exports_the_mapped_window(self):
        page = self.page('hit.img')
        out = self.probe({'NAC_GAL2D_MAP_DEV': str(page),
                          'NAC_GAL2D_MAP_OFFSET': '0'})
        self.assertEqual(out['rc'], 1)
        self.assertNotEqual(out['window'], 0)
        self.assertEqual(out['magic'], MAGIC)
        # The constructor already exported it, before any libGAL probe ran.
        # The guest is 32-bit: the exported value is the low 32 bits.
        expected = '0x%08x' % (out['window'] & 0xFFFFFFFF)
        self.assertEqual(out['env_after_load'], expected)
        self.assertEqual(out['env'], expected)

    def test_bad_magic_falls_back_silently(self):
        page = self.page('zero.img', magic_at=None)
        out = self.probe({'NAC_GAL2D_MAP_DEV': str(page),
                          'NAC_GAL2D_MAP_OFFSET': '0'})
        self.assertEqual(out['rc'], 0)
        self.assertEqual(out['window'], 0)
        self.assertEqual(out['env'], '')

    def test_wrong_magic_value_falls_back_silently(self):
        page = Path(self.dir) / 'other.img'
        body = bytearray(4096)
        struct.pack_into('<I', body, 0, 0xDEADBEEF)
        page.write_bytes(bytes(body))
        out = self.probe({'NAC_GAL2D_MAP_DEV': str(page),
                          'NAC_GAL2D_MAP_OFFSET': '0'})
        self.assertEqual(out['rc'], 0)
        self.assertEqual(out['env'], '')

    def test_missing_device_falls_back_silently(self):
        out = self.probe({'NAC_GAL2D_MAP_DEV': str(self.dir / 'no-such-device')})
        self.assertEqual(out['rc'], 0)
        self.assertEqual(out['window'], 0)
        self.assertEqual(out['env'], '')

    def test_nonzero_offset_is_honoured(self):
        # The offset is a host mmap offset, so it must be aligned to the HOST
        # page size (16 KiB on Apple Silicon), not the guest's 4 KiB.
        offset = max(8192, mmap.PAGESIZE)
        page = self.page('off.img', magic_at=offset, size=offset + 4096)
        out = self.probe({'NAC_GAL2D_MAP_DEV': str(page),
                          'NAC_GAL2D_MAP_OFFSET': hex(offset)})
        self.assertEqual(out['rc'], 1)
        self.assertEqual(out['magic'], MAGIC)
        self.assertEqual(out['env'], '0x%08x' % (out['window'] & 0xFFFFFFFF))
        # The same page without the offset override reads 0 -> no offload,
        # which is exactly the "unpatched QEMU" behaviour.
        out = self.probe({'NAC_GAL2D_MAP_DEV': str(page),
                          'NAC_GAL2D_MAP_OFFSET': '0'})
        self.assertEqual(out['rc'], 0)
        self.assertEqual(out['env'], '')

    def test_runtime_lane_export_is_never_overwritten(self):
        out = self.probe({'NAC_GAL2D_MMIO': '0x7f000000',
                          'NAC_GAL2D_MAP_DEV': str(self.page('unused.img'))})
        self.assertEqual(out['rc'], 1)
        self.assertEqual(out['window'], 0)
        self.assertEqual(out['env'], '0x7f000000')

    def test_uio_path_file_wins_over_dev_mem(self):
        """A /dev/uioN mapping is taken when the path file names it."""
        page = self.page('uio-ok.img')
        path_file = Path(self.dir) / 'uio-path'
        path_file.write_text(str(page) + '\n')
        out = self.probe({'NAC_GAL2D_UIO_PATH': str(path_file)})
        self.assertEqual(out['rc'], 1, out)
        self.assertEqual(out['magic'], MAGIC)
        self.assertEqual(out['env'], '0x%08x' % (out['window'] & 0xFFFFFFFF))

    def test_uio_class_scan_finds_the_nac_gal2d_name(self):
        class_dir = Path(self.dir) / 'class'
        (class_dir / 'uio0').mkdir(parents=True, exist_ok=True)
        (class_dir / 'uio0' / 'name').write_text('other-device\n')
        (class_dir / 'uio1').mkdir(exist_ok=True)
        (class_dir / 'uio1' / 'name').write_text('nac_gal2d\n')
        dev_dir = Path(self.dir) / 'dev'
        dev_dir.mkdir(exist_ok=True)
        (dev_dir / 'uio1').write_bytes(self.page('uio1.img').read_bytes())
        out = self.probe({'NAC_GAL2D_UIO_PATH': str(Path(self.dir) / 'none'),
                          'NAC_GAL2D_UIO_CLASS': str(class_dir),
                          'NAC_GAL2D_UIO_DEV_DIR': str(dev_dir) + '/',
                          'NAC_GAL2D_UIO_INDEX': '1'})
        self.assertEqual(out['rc'], 1, out)
        self.assertEqual(out['magic'], MAGIC)

    def test_no_uio_means_dev_mem_fallback_is_silent(self):
        """No path file, no nac_gal2d uio, no /dev/mem: stay silent."""
        class_dir = Path(self.dir) / 'class-empty'
        class_dir.mkdir(exist_ok=True)
        out = self.probe({'NAC_GAL2D_UIO_PATH': str(Path(self.dir) / 'none'),
                          'NAC_GAL2D_UIO_CLASS': str(class_dir),
                          'NAC_GAL2D_UIO_DEV_DIR': str(self.dir) + '/'})
        self.assertEqual(out['rc'], 0)
        self.assertEqual(out['window'], 0)
        self.assertEqual(out['env'], '')

    def test_bad_offset_value_disables_the_probe(self):
        out = self.probe({'NAC_GAL2D_MAP_DEV': str(self.page('bad-off.img')),
                          'NAC_GAL2D_MAP_OFFSET': 'zzz'})
        self.assertEqual(out['rc'], 0)
        self.assertEqual(out['env'], '')


class ArmBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        zig = os.environ.get('NAC_GAL_ZIG')
        if not zig:
            zig = next((str(path / 'tools/zig/zig') for path in ASSETS
                        if (path / 'tools/zig/zig').is_file()), None)
        if not zig:
            raise unittest.SkipTest('Zig toolchain not staged')
        if not (ROOTFS / 'lib/libc.so.6').is_file():
            raise unittest.SkipTest('guest rootfs (libc.so.6) not staged')
        cls.tmp = tempfile.TemporaryDirectory()
        out = Path(cls.tmp.name) / 'libNacGal2dMap.so'
        env = dict(os.environ, NAC_GAL_ZIG=zig, NAC_GAL_ROOTFS=str(ROOTFS),
                   NAC_GAL2D_MAP_OUT=str(out))
        cls.build = subprocess.run(['sh', str(BUILD_SH)], env=env,
                                   capture_output=True, text=True)
        cls.elf_path = out

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_build_reports_the_artifact(self):
        self.assertEqual(self.build.returncode, 0,
                         self.build.stdout + self.build.stderr)
        self.assertIn('NAC_GAL2D_MAP_BUILD', self.build.stdout)
        self.assertIn('sha256=', self.build.stdout)

    def test_elf_abi_is_the_guest_preload(self):
        elf = parse_elf32(self.elf_path.read_bytes())
        self.assertEqual(elf['e_type'], 3)       # ET_DYN
        self.assertEqual(elf['e_machine'], 40)   # EM_ARM
        self.assertEqual([dynstr_of(elf, i) for i in elf['dynamic'].get(1, [])],
                         ['libc.so.6'])
        self.assertEqual([dynstr_of(elf, i) for i in elf['dynamic'].get(14, [])],
                         ['libNacGal2dMap.so'])
        self.assertIn('nac_gal2d_map_init', elf['defined'])
        self.assertIn('nac_gal2d_mapped_window', elf['defined'])

    def test_the_device_syscalls_live_here_not_in_libgal(self):
        elf = parse_elf32(self.elf_path.read_bytes())
        for symbol in ('open', 'mmap', 'close', 'munmap', 'setenv'):
            self.assertIn(symbol, elf['undefined'])
        # ... and libGAL's own ABI (tests/test_nac_gal_soft2d.py) stays clean,
        # which is why the mapping has to be preloaded from a separate object.
        soft = (ROOT / 'emulator-rt/guest-src/nac_gal_soft2d.c').read_text()
        for syscall in ('mmap', 'open', 'ioctl', 'close'):
            self.assertNotIn(f'extern void *{syscall}', soft)
            self.assertNotIn(f'extern int {syscall}', soft)


class OverlayWiring(unittest.TestCase):
    def _base(self, tmp):
        builder = stock_full_boot.Builder()
        builder.add_file('nac-full/mask.list',
                         b'# comment\nwayland.service\nreport.service\n')
        path = Path(tmp) / 'base.cpio.gz'
        path.write_bytes(gzip.compress(builder.finish(), mtime=0))
        return path

    def _libgal(self, tmp):
        lib = Path(tmp) / 'libGAL.so'
        lib.write_bytes(b'\x7fELF-fake-shim-bytes-for-member-packing')
        return lib

    def _members(self, out):
        return {rec['name']: rec for rec in
                stock_full_boot.cpio_parse(gzip.decompress(out.read_bytes()))
                if rec['name'] != 'TRAILER!!!'}

    def test_shim_packs_the_preload_and_preloads_it_for_wayland(self):
        with tempfile.TemporaryDirectory() as tmp:
            helper = Path(tmp) / 'libNacGal2dMap.so'
            helper.write_bytes(b'\x7fELF-fake-preload-bytes')
            out = Path(tmp) / 'gal.cpio.gz'
            summary = build_gal_shim_overlay.build_overlay_cpio(
                'shim', self._base(tmp), self._libgal(tmp), out,
                gal2d_map=helper)
            members = self._members(out)
            self.assertEqual(members[MEMBER]['body'], helper.read_bytes())
            self.assertEqual(summary['gal2d_map_sha256'],
                             __import__('hashlib').sha256(
                                 helper.read_bytes()).hexdigest())
            body = members[DROPIN]['body'].decode()
            self.assertEqual(body, '[Service]\n'
                                   'Environment=LD_LIBRARY_PATH=/tmp/nac/gal-shim\n'
                                   f'Environment=LD_PRELOAD={PRELOAD}\n'
                                   'Environment=NAC_GAL2D_BATCH=1\n')
            from unittest.mock import patch
            with patch.dict('os.environ', NAC_GAL2D_BATCH='0'):
                build_gal_shim_overlay.build_overlay_cpio(
                    'shim', self._base(tmp), self._libgal(tmp), out, gal2d_map=helper)
                self.assertNotIn(b'NAC_GAL2D_BATCH', self._members(out)[DROPIN]['body'])
            # Nothing else new appears: the software libGAL bind is unchanged.
            self.assertIn('nac-full/helpers/libGAL.so', members)
            self.assertIn('nac-full/scripts/gal-bind.sh', members)
            # The helper rides /nac-full/helpers, which stage.sh copies to
            # /tmp/nac — the path the drop-in preloads.
            stage = members['nac-full/stage.sh']['body'].decode()
            self.assertIn('$BB cp -a /nac-full/helpers/. /tmp/nac/', stage)
            self.assertTrue(PRELOAD.startswith('/tmp/nac/'))

    def test_without_the_artifact_the_dropin_is_byte_identical(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'gal.cpio.gz'
            summary = build_gal_shim_overlay.build_overlay_cpio(
                'shim', self._base(tmp), self._libgal(tmp), out)
            members = self._members(out)
            self.assertNotIn(MEMBER, members)
            self.assertIsNone(summary['gal2d_map_sha256'])
            self.assertEqual(members[DROPIN]['body'],
                             b'[Service]\n'
                             b'Environment=LD_LIBRARY_PATH=/tmp/nac/gal-shim\n')

    def test_stub_mode_never_carries_the_preload(self):
        with tempfile.TemporaryDirectory() as tmp:
            helper = Path(tmp) / 'libNacGal2dMap.so'
            helper.write_bytes(b'\x7fELF-fake-preload-bytes')
            out = Path(tmp) / 'stub.cpio.gz'
            build_gal_shim_overlay.build_overlay_cpio(
                'stub', self._base(tmp), None, out, gal2d_map=helper)
            names = self._members(out)
            self.assertNotIn(MEMBER, names)
            self.assertNotIn(DROPIN, names)

    def test_missing_artifact_argument_fails_cleanly(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'gal.cpio.gz'
            with self.assertRaises(SystemExit) as caught:
                build_gal_shim_overlay.build_overlay_cpio(
                    'shim', self._base(tmp), self._libgal(tmp), out,
                    gal2d_map=Path(tmp) / 'absent.so')
            self.assertIn('--gal2d-map missing', str(caught.exception))


class LauncherWiring(unittest.TestCase):
    def setUp(self):
        self.launcher = LAUNCHER.read_text()

    def test_preload_is_built_through_the_host_cache(self):
        self.assertIn('--name gal2d-map', self.launcher)
        self.assertIn('sh emulator-rt/guest-src/build_gal2d_map.sh',
                      self.launcher)
        self.assertIn('--out-env NAC_GAL2D_MAP_OUT', self.launcher)
        self.assertIn('--tool "$zig"', self.launcher)

    def test_preload_is_passed_to_the_overlay_builder(self):
        self.assertIn('gal2d_map_arg="--gal2d-map $tmp/gal/libNacGal2dMap.so"',
                      self.launcher)
        self.assertIn('$gal2d_map_arg', self.launcher)
        # Shim lane only: the stub lane has no compositor to preload.
        shim = self.launcher.index('if [ "$gal_shim" = 1 ]; then')
        g2d = self.launcher.index('gal2d_map_arg=', shim)
        self.assertLess(shim, g2d)

    def test_no_qemu_or_firmware_write_is_added(self):
        for forbidden in ('NAC_GAL2D_MAP', 'gal2d'):
            for line in self.launcher.splitlines():
                if forbidden in line:
                    self.assertNotIn('dd ', line)
                    self.assertNotIn('mtd', line)


if __name__ == '__main__':
    unittest.main()
