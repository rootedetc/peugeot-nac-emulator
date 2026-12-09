#!/usr/bin/env python3
"""NAC_RT_EXTRA_SD: the read-only second-medium transport, host side only.

The SWL update package cannot ride virtio-blk on the sabrelite machine (no
virtio bus), and a genuine second sd-card is not addressable because all four
usdhc controllers name their child bus "sd-bus" (QEMU resolves the first
match, which already carries the rootfs card).  The opt-in transport is one
more READ-ONLY USB mass-storage drive, the medium the real NAC update uses.

These tests drive qemu_rt3.qemu_argv() on the host (no QEMU is started) and
pin: default off and byte-identical argv, the exact drive/device pair, every
fail-closed refusal, and that the knob is host-only (never in the guest env).
"""
import ast
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import qemu_rt3 as q  # noqa: E402


def argv_with(env):
    """qemu_argv() with exactly the given extra env (no ambient leakage)."""
    clean = {k: v for k, v in os.environ.items()
             if not k.startswith('NAC_RT_EXTRA_SD')}
    clean.update(env)
    with mock.patch.dict(os.environ, clean, clear=True):
        return q.qemu_argv('Q', Path('/tmp/nac-extra-sd-run'),
                           q.RT / 'rt.cpio.gz', q.IMG / 'board-rt.dtb')


class ExtraSdAttach(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='nac-extra-sd-'))
        self.img = self.tmp / 'swl-pkg.ext4'
        self.img.write_bytes(b'\0' * 4096)

    def test_default_off_keeps_the_historical_argv(self):
        plain = q.qemu_argv('Q', Path('/tmp/nac-extra-sd-run'),
                            q.RT / 'rt.cpio.gz', q.IMG / 'board-rt.dtb')
        self.assertNotIn('nacextra', ' '.join(plain))
        got = argv_with({})
        self.assertEqual(got, plain)

    def test_attaches_one_readonly_usb_storage_drive(self):
        joined = ' '.join(argv_with({'NAC_RT_EXTRA_SD': str(self.img)}))
        self.assertIn(f'-drive file={self.img.resolve()},if=none,id=nacextra,format=raw,readonly=on',
                      joined)
        self.assertIn('-device usb-storage,drive=nacextra,bus=usb-bus.0', joined)
        # exactly one extra drive, and the rootfs card keeps its snapshot=on
        self.assertEqual(joined.count('id=nacextra'), 1)
        self.assertIn('id=nacroot,format=raw,snapshot=on', joined)

    def test_bus_is_overridable(self):
        joined = ' '.join(argv_with({'NAC_RT_EXTRA_SD': str(self.img),
                                     'NAC_RT_EXTRA_SD_BUS': 'usb-bus.2'}))
        self.assertIn('-device usb-storage,drive=nacextra,bus=usb-bus.2', joined)

    def test_missing_path_fails_closed(self):
        with self.assertRaises(SystemExit) as ctx:
            argv_with({'NAC_RT_EXTRA_SD': str(self.tmp / 'absent.img')})
        self.assertIn('does not exist', str(ctx.exception))

    def test_directory_fails_closed(self):
        with self.assertRaises(SystemExit):
            argv_with({'NAC_RT_EXTRA_SD': str(self.tmp)})

    def test_empty_file_fails_closed(self):
        empty = self.tmp / 'empty.img'
        empty.write_bytes(b'')
        with self.assertRaises(SystemExit) as ctx:
            argv_with({'NAC_RT_EXTRA_SD': str(empty)})
        self.assertIn('empty', str(ctx.exception))

    def test_firmware_image_is_refused(self):
        fw = (self.tmp / 'firmware').resolve()
        (fw / 'x').mkdir(parents=True)
        target = fw / 'x' / 'rootfs-sd.img'
        target.write_bytes(b'\1')
        with mock.patch.object(q, 'FW', fw):
            with self.assertRaises(SystemExit) as ctx:
                argv_with({'NAC_RT_EXTRA_SD': str(target)})
        self.assertIn('firmware', str(ctx.exception))

    def test_the_sd_rootfs_image_is_refused(self):
        with mock.patch.object(q, 'ROOTFS_SD', self.img):
            with self.assertRaises(SystemExit) as ctx:
                argv_with({'NAC_RT_EXTRA_SD': str(self.img)})
        self.assertIn('rootfs', str(ctx.exception))

    def test_bad_bus_name_fails_closed(self):
        with self.assertRaises(SystemExit):
            argv_with({'NAC_RT_EXTRA_SD': str(self.img),
                       'NAC_RT_EXTRA_SD_BUS': 'usb bus/0'})


class ExtraSdIsHostOnly(unittest.TestCase):
    def test_never_enters_the_guest_environment(self):
        """qemu_rt3 forwards only its two explicit name tuples; the knob must
        not be in either (it is consumed by qemu_argv, like disk_overlay)."""
        tree = ast.parse((ROOT / 'tools' / 'qemu_rt3.py').read_text())
        main = next(n for n in tree.body
                    if isinstance(n, ast.FunctionDef) and n.name == 'main')
        names = set()
        for node in ast.walk(main):
            if isinstance(node, ast.For) and isinstance(node.iter, ast.Tuple):
                names.update(e.value for e in node.iter.elts
                             if isinstance(e, ast.Constant) and isinstance(e.value, str))
        self.assertNotIn('NAC_RT_EXTRA_SD', names)
        self.assertNotIn('EXTRA_SD', names)
        self.assertNotIn('NAC_RT_EXTRA_SD_BUS', names)


if __name__ == '__main__':
    unittest.main()
