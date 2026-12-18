"""Offline tests for the persist/VUC helpers (tools/stock_persist_vuc.py).

Everything here is byte-crafting and file plumbing; no QEMU run, no firmware
writes, nothing touches a vehicle. The tests pin three things:

* the persist lane contract: sparse backing image + ``snapshot=on`` drive
  args + a ``/dev/persist`` udev shim (never the shipped mount bytes),
* the ``vuc_sim`` / ``rtpreg:/dev/vuc_can`` encoder/validator from
  notes/re/vuc-sim-emmc-storage-2026-12-12.md,
* the honesty boundary: unverified SOF/FC constants must be passed
  explicitly and are never guessed.
"""
import contextlib
import gzip
import hashlib
import io
import os
import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import firmware_assets  # noqa: E402
import stock_persist_vuc as spv  # noqa: E402

MASK_LIST = REPO / 'emulator-rt/guest/stock-overlay/mask.list'
HOOK = REPO / 'tools/native_vuc_persist_hook.sh'
OVERLAY = REPO / 'emulator-rt/guest/stock-overlay/vuc-persist'
NTW_KO_REL = ('firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/modules/'
              '3.10.53.270d5480c20d4e6177e8a5b65b6e92b5d05fb7b5-rt56/'
              'kernel/oip/ntw.ko')
# The hook reads the guest ntw.ko under $assets (run-native-qemu.sh sets that
# to NAC_ASSETS); tests source the hook directly, so pass the same root and
# resolve the kernel module through the shared asset resolver instead of a
# checkout-local or macOS-only path.
ASSETS = firmware_assets.fw_root()
NTW_KO = firmware_assets.require(NTW_KO_REL)


def newc_members(compressed):
    """Read member names and data from a gzip-compressed newc cpio archive."""
    data = gzip.decompress(compressed)
    members = {}
    offset = 0
    while True:
        header = data[offset:offset + 110]
        if len(header) != 110 or header[:6] != b'070701':
            raise AssertionError('invalid newc header at offset %d' % offset)
        fields = [int(header[6 + index * 8:14 + index * 8], 16)
                  for index in range(13)]
        file_size = fields[6]
        name_size = fields[11]
        offset += 110
        name = data[offset:offset + name_size - 1].decode('utf-8')
        offset = (offset + name_size + 3) & ~3
        content = data[offset:offset + file_size]
        offset = (offset + file_size + 3) & ~3
        if name == 'TRAILER!!!':
            break
        members[name] = content
    return members


class PersistImageTests(unittest.TestCase):
    """The disposable backing image the persist lane is served from."""

    def test_sparse_image_has_the_requested_size(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / 'mnt-wt.img'
            spv.build_persist_image(image, size_mib=16)
            self.assertEqual(16 * 1024 * 1024, image.stat().st_size)
            self.assertFalse(image.is_symlink())

    def test_refuses_to_clobber_an_existing_image(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / 'mnt-wt.img'
            spv.build_persist_image(image, size_mib=1)
            with self.assertRaises(FileExistsError):
                spv.build_persist_image(image, size_mib=1)

    def test_ext4_formatter_is_called_on_the_image(self):
        import tempfile
        calls = []
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / 'mnt-wt.img'
            spv.build_persist_image(image, size_mib=1, fs='ext4',
                                    formatter=calls.append)
            self.assertEqual([str(image)], calls)

    def test_raw_default_never_formats(self):
        # A raw image must be usable without a formatter: the helper must not
        # require mkfs.ext4 (some CI hosts lack e2fsprogs).
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / 'mnt-wt.img'
            spv.build_persist_image(image, size_mib=1)
            self.assertEqual(1024 * 1024, image.stat().st_size)


class QemuDriveArgsTests(unittest.TestCase):
    """The lane must serve the persist medium with snapshot=on."""

    def test_drive_args_are_snapshot_on_by_default(self):
        args = spv.qemu_drive_args('emulator-rt/storage/mnt-wt.img')
        self.assertEqual(
            ['-drive', 'file=emulator-rt/storage/mnt-wt.img,if=none,'
                        'id=datamount,format=raw,snapshot=on'], args)

    def test_no_silent_off_snapshot(self):
        # snapshot=off is only reachable through the explicit parameter; the
        # string it prints must still be a full -drive value, never a bare id.
        args = spv.qemu_drive_args('x.img', snapshot=True)
        self.assertIn('snapshot=on', args[1])

    def test_usb_storage_uses_bus_other_than_tablet_bus(self):
        args = spv.qemu_usb_storage_args('persist.img')
        self.assertEqual(
            'usb-storage,drive=nacpersist,bus=usb-bus.1', args[3])
        self.assertNotIn('bus=usb-bus.3', args[3])

    def test_usb_storage_never_shares_the_usb_mp3_bus(self):
        # --usb-mp3 puts its FAT32 medium on usb-bus.0 and the stock guest
        # expects it as /dev/sda; the persist disk must not compete for that
        # controller (its own identity is the ext4 label, not the sdX letter).
        args = spv.qemu_usb_storage_args('persist.img')
        self.assertNotIn('bus=%s' % spv.PERSIST_MP3_USB_BUS, args[3])
        self.assertEqual('usb-bus.0', spv.PERSIST_MP3_USB_BUS)
        self.assertNotEqual(spv.PERSIST_MP3_USB_BUS, spv.PERSIST_USB_BUS)
        with self.assertRaises(ValueError):
            spv.qemu_usb_storage_args('persist.img', bus='usb-bus.3')


class UdevRuleTests(unittest.TestCase):
    """The guest overlay that maps the persist medium to /dev/persist."""

    def test_rule_creates_the_persist_symlink(self):
        rule = spv.udev_rule_text('mmcblk3')
        self.assertIn('KERNEL=="mmcblk3"', rule)
        self.assertIn('SYMLINK+="persist"', rule)
        self.assertIn('ENV{PROVIDES_PERSIST_LINK}="true"', rule)

    def test_rule_never_claims_the_stock_mmc_type(self):
        # The shipped eMMC-only rule matches ATTRS{type}=="MMC"; the emulator
        # lane must not fake that: the shim keys on the device name only.
        import re
        rule = spv.udev_rule_text('mmcblk3')
        self.assertNotIn('ATTRS{type}', rule)

    def test_unsafe_device_names_are_rejected(self):
        for bad in ('../etc/passwd', 'mmcblk3;rm', '', 'mmc blk3',
                    'mmcblk3\n', '/dev/sda', 'sda -o x'):
            with self.subTest(device=bad):
                with self.assertRaises(ValueError):
                    spv.udev_rule_text(bad)


def require_persist_assets(case):
    """The persist lane needs the guest ntw.ko from the unpacked rootfs."""
    if not NTW_KO.is_file():
        case.skipTest('guest ntw.ko not staged: set NAC_ASSETS to the '
                      'populated firmware checkout')


class StockOverlayTests(unittest.TestCase):
    """The appended RAM cpio and its separate snapshot-backed disk."""

    def stage(self, out, gal_shim=False):
        require_persist_assets(self)
        return spv.build_stock_overlay(out, MASK_LIST, NTW_KO,
                                       gal_shim=gal_shim)

    def test_stages_mount_and_vuc_files_without_touching_source_artifacts(self):
        require_persist_assets(self)
        import tempfile
        before = hashlib.sha256(NTW_KO.read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'stage'
            staged = self.stage(out)
            members = newc_members(Path(staged['cpio']).read_bytes())
            self.assertEqual(before, hashlib.sha256(NTW_KO.read_bytes()).hexdigest())
            self.assertTrue(set((
                'nac-full/mask.list',
                'nac-full/scripts/nac-vuc-persist.sh',
                'nac-full/scripts/nac-vuc-persist.rules',
                'nac-full/scripts/modules/ntw.ko',
                'nac-full/run/systemd/system/nac-vuc-persist.service',
                'nac-full/run/systemd/system/sysinit.target.wants/'
                'nac-vuc-persist.service',
            )).issubset(members))
            self.assertEqual(NTW_KO.read_bytes(),
                             members['nac-full/scripts/modules/ntw.ko'])
            self.assertEqual(before, hashlib.sha256(
                members['nac-full/scripts/modules/ntw.ko']).hexdigest())
            self.assertNotIn('Data-mnt\\x2dwt.mount',
                             members['nac-full/mask.list'].decode())
            self.assertNotIn('Data-mnt-wt.service',
                             members['nac-full/mask.list'].decode())
            self.assertIn('Data-mnt\\x2dwt-public-efs.mount',
                          members['nac-full/mask.list'].decode())
            self.assertIn('Data-mnt\\x2dwt.automount',
                          members['nac-full/mask.list'].decode().splitlines())
            self.assertIn('wayland.service',
                          members['nac-full/mask.list'].decode().splitlines())
            rule = members['nac-full/scripts/nac-vuc-persist.rules'].decode()
            # The emulator lane keys the alias on the medium (ext4 label), so
            # it works whatever sdX letter the guest assigns; a kernel-name
            # rule would alias the --usb-mp3 stick.
            self.assertIn('ENV{ID_FS_LABEL}=="persist"', rule)
            self.assertIn('SYMLINK+="persist"', rule)
            self.assertNotIn('KERNEL==', rule)
            self.assertNotIn('ATTRS{type}', rule)

            image = Path(staged['image'])
            self.assertEqual(8 * 1024 * 1024, image.stat().st_size)
            with image.open('rb') as handle:
                handle.seek(1024 + 56)
                self.assertEqual(b'\x53\xef', handle.read(2))

    def test_staged_module_helper_and_mount_order_are_explicit(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            staged = self.stage(Path(tmp) / 'stage')
            members = newc_members(Path(staged['cpio']).read_bytes())
        helper = members['nac-full/scripts/nac-vuc-persist.sh'].decode()
        unit = members[
            'nac-full/run/systemd/system/nac-vuc-persist.service'].decode()
        key_service = (REPO / 'emulator-rt/guest/stock-overlay/stage.sh'
                       ).read_text()
        stock_home = (REPO / 'emulator-rt/guest/stock-overlay/stock-home.sh'
                      ).read_text()
        source_unit = (OVERLAY / 'nac-vuc-persist.service').read_text()
        self.assertIn('/run/nac-full/modules/ntw.ko', helper)
        self.assertIn('/sys/module/ntw', helper)
        self.assertIn('/dev/vuc_key', helper)
        self.assertIn('/dev/vuc_can', helper)
        self.assertIn('Before=Data-mnt\\x2dwt.mount Data-mnt-wt.service', unit)
        self.assertIn('/run/data_mnt_wt_mounted', helper)
        self.assertIn('NAC_VUC_PERSIST_MOUNT', helper)
        self.assertIn('NAC_VUC_PERSIST_MARKER', helper)
        self.assertNotIn('local-fs-pre.target', unit)
        self.assertNotIn('nac-vuc-key.service', unit)
        self.assertIn('StandardOutput=journal+console', unit)
        self.assertIn('StandardError=journal+console', unit)
        self.assertIn('ExecStart=/bin/sh /run/nac-full/nac-vuc-persist.sh',
                      unit)
        self.assertIn('RULE_SRC=/run/nac-full/nac-vuc-persist.rules', helper)
        self.assertIn('/nac-full/scripts/. /run/nac-full/', key_service)
        self.assertIn('if [ -c /dev/vuc_key ] || [ -p /dev/vuc_key ]',
                      helper)
        self.assertLess(helper.index('NAC_VUC_PERSIST_READY'),
                        helper.index('if [ -c /dev/vuc_key ] || '
                                     '[ -p /dev/vuc_key ]'))
        self.assertLess(helper.index('ln -s "$DEVICE_PATH" /dev/persist'),
                        helper.index('if [ -c /dev/vuc_key ] || '
                                     '[ -p /dev/vuc_key ]'))
        self.assertIn('ConditionPathExists=!/dev/vuc_key', key_service)
        self.assertIn('ExecStartPre=/usr/bin/mkfifo -m 0600 /dev/vuc_key',
                      key_service)
        self.assertIn('exec 9<>/dev/vuc_key', key_service)
        self.assertIn('node=/dev/vuc_key', stock_home)
        self.assertNotIn('local-fs-pre.target', source_unit)
        self.assertNotIn('nac-vuc-key.service', source_unit)

    def test_gal_shim_unmasks_wayland_in_persist_archive_only_for_gal_mode(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            normal = self.stage(Path(tmp) / 'normal')
            gal = self.stage(Path(tmp) / 'gal', gal_shim=True)
            normal_mask = newc_members(
                Path(normal['cpio']).read_bytes())['nac-full/mask.list'].decode()
            gal_mask = newc_members(
                Path(gal['cpio']).read_bytes())['nac-full/mask.list'].decode()
        self.assertIn('wayland.service', normal_mask.splitlines())
        self.assertNotIn('wayland.service', gal_mask.splitlines())
        self.assertNotIn('Data-mnt\\x2dwt.mount', gal_mask)
        self.assertNotIn('Data-mnt-wt.service', gal_mask)

    def test_stage_refuses_to_overwrite_a_preexisting_persist_backing(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'stage'
            out.mkdir()
            backing = out / 'mnt-wt.img'
            backing.write_bytes(b'pre-existing persist data')
            before = hashlib.sha256(backing.read_bytes()).digest()
            with self.assertRaises(FileExistsError):
                self.stage(out)
            self.assertEqual(before, hashlib.sha256(backing.read_bytes()).digest())

    def test_cpio_is_readable_by_the_system_cpio_tool(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            staged = self.stage(Path(tmp) / 'stage')
            archive = gzip.decompress(Path(staged['cpio']).read_bytes())
            result = subprocess.run(
                ['cpio', '-it'], input=archive, capture_output=True,
                check=True)
            self.assertIn(b'nac-full/scripts/modules/ntw.ko', result.stdout)
            self.assertIn(b'nac-full/mask.list', result.stdout)

    def test_hook_default_is_noop_and_optin_is_snapshot_safe(self):
        require_persist_assets(self)
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            env = os.environ.copy()
            env.update({'NAC_STOCK_VUC_PERSIST': '0'})
            command = (
                'set -e; mode=stock; tmp="$2"; assets="$3"; '
                '. "$1"; printf "ARGS=%s\\nCPIO=%s\\nVARGS=%s\\nVCPIO=%s\\n" '
                '"$NAC_VUC_PERSIST_QEMU_ARGS" "$NAC_VUC_PERSIST_CPIO" '
                '"$vuc_qemu_args" "$vuc_cpio"')
            result = subprocess.run(
                ['sh', '-c', command, 'sh', str(HOOK), tmp, str(ASSETS)],
                env=env, text=True, capture_output=True, check=True)
            self.assertIn('ARGS=\nCPIO=\nVARGS=\nVCPIO=\n', result.stdout)
            self.assertEqual([], list(Path(tmp).iterdir()))

            env['NAC_STOCK_VUC_PERSIST'] = '1'
            result = subprocess.run(
                ['sh', '-c', command, 'sh', str(HOOK), tmp, str(ASSETS)],
                env=env, text=True, capture_output=True, check=True)
            self.assertIn('snapshot=on', result.stdout)
            self.assertIn('-device usb-storage,drive=nacvucpersist,bus=usb-bus.1',
                          result.stdout)
            lines = dict(line.split('=', 1) for line in result.stdout.splitlines()
                         if line.startswith(('ARGS=', 'CPIO=', 'VARGS=', 'VCPIO=')))
            # Compatibility glue: both namings must agree exactly.
            self.assertEqual(lines['ARGS'], lines['VARGS'])
            self.assertEqual(lines['CPIO'], lines['VCPIO'])
            self.assertTrue(Path(lines['CPIO']).is_file())
            image = Path(tmp) / 'vuc-persist/mnt-wt.img'
            with image.open('rb') as handle:
                handle.seek(1024 + 56)
                self.assertEqual(b'\x53\xef', handle.read(2))

    def test_hook_vuc_qemu_args_word_splits_to_expected_argv(self):
        # run-native-qemu.sh consumes vuc_qemu_args via intentional word
        # splitting (`set -- $vuc_qemu_args "$@"`): the multi-flag string must
        # split into exactly the -drive/-device argv, with no quoting needed.
        require_persist_assets(self)
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            command = (
                'set -e; mode=stock; tmp="$2"; assets="$3"; . "$1"; '
                'set -- $vuc_qemu_args; '
                'for a in "$@"; do printf "[%s]\\n" "$a"; done')
            result = subprocess.run(
                ['sh', '-c', command, 'sh', str(HOOK), tmp, str(ASSETS)],
                env=dict(os.environ, NAC_STOCK_VUC_PERSIST='1'),
                text=True, capture_output=True, check=True)
            tokens = [line[1:-1] for line in result.stdout.splitlines()
                      if line.startswith('[')]
            self.assertEqual(4, len(tokens), result.stdout)
            self.assertEqual('-drive', tokens[0])
            self.assertIn('mnt-wt.img', tokens[1])
            self.assertIn('snapshot=on', tokens[1])
            self.assertEqual('-device', tokens[2])
            self.assertEqual('usb-storage,drive=nacvucpersist,bus=usb-bus.1',
                             tokens[3])

    def test_hook_persist_dir_env_moves_image_out_of_launcher_tmp(self):
        # A P0 witness run re-inspects the observed QEMU argv after the
        # launcher exits and its $tmp trap has fired; the persist drive file
        # must still resolve then, or the witness correctly fails closed.
        # NAC_VUC_PERSIST_DIR opts the staging dir out of $tmp for exactly
        # that case; the default stays $tmp/vuc-persist.
        require_persist_assets(self)
        import tempfile
        with tempfile.TemporaryDirectory() as tmp, \
                tempfile.TemporaryDirectory() as persist_dir:
            command = (
                'set -e; mode=stock; tmp="$2"; assets="$3"; . "$1"; '
                'printf "ARGS=%s\\nCPIO=%s\\n" "$vuc_qemu_args" "$vuc_cpio"')
            env = dict(os.environ, NAC_STOCK_VUC_PERSIST='1',
                       NAC_VUC_PERSIST_DIR=persist_dir)
            result = subprocess.run(
                ['sh', '-c', command, 'sh', str(HOOK), tmp, str(ASSETS)],
                env=env, text=True, capture_output=True, check=True)
            lines = dict(line.split('=', 1) for line in result.stdout.splitlines()
                         if line.startswith(('ARGS=', 'CPIO=')))
            image = Path(persist_dir) / 'mnt-wt.img'
            self.assertTrue(image.is_file())
            self.assertIn('file=%s' % image, lines['ARGS'])
            self.assertIn('snapshot=on', lines['ARGS'])
            self.assertEqual(str(Path(persist_dir) / 'vuc-persist.cpio.gz'),
                             lines['CPIO'])
            # Nothing is staged inside the launcher's $tmp on this path.
            self.assertEqual([], list(Path(tmp).iterdir()))

    def test_hook_forwards_gal_shim_mask_mode(self):
        require_persist_assets(self)
        import tempfile
        command = (
            'set -e; mode=stock; tmp="$2"; assets="$3"; '
            '. "$1"; printf "CPIO=%s\\n" "$vuc_cpio"')
        for gal_shim, wayland_masked in (('0', True), ('1', False)):
            with self.subTest(gal_shim=gal_shim):
                with tempfile.TemporaryDirectory() as tmp:
                    env = dict(os.environ, NAC_STOCK_VUC_PERSIST='1',
                               NAC_STOCK_GAL_SHIM=gal_shim)
                    result = subprocess.run(
                        ['sh', '-c', command, 'sh', str(HOOK), tmp,
                         str(ASSETS)],
                        env=env, text=True, capture_output=True, check=True)
                    cpio_path = next(
                        line.partition('=')[2]
                        for line in result.stdout.splitlines()
                        if line.startswith('CPIO='))
                    mask = newc_members(Path(cpio_path).read_bytes())[
                        'nac-full/mask.list'].decode().splitlines()
                    self.assertEqual(wayland_masked,
                                     'wayland.service' in mask)

    def test_run_native_prepare_only_uses_real_hook_and_default_stays_inert(self):
        # End-to-end seam check (no boot): NAC_STOCK_VUC_PERSIST=1 must make
        # run-native-qemu.sh source the real hook and pick up its cpio/args.
        # Every stock boot now gets that lane automatically (the shipped
        # Data-mnt-wt.mount needs a /dev/persist medium), so the inert case is
        # the explicit opt-out NAC_STOCK_VUC_PERSIST=0.
        import shutil
        import tempfile
        if not shutil.which('dtc') or not shutil.which('cpio'):
            self.skipTest('requires dtc and cpio')
        if not ((ASSETS / 'emulator-rt/images/rt-stock-full.cpio.gz').is_file()
                and (ASSETS / 'firmware/w4-44.07.33.32/emulator/images/'
                     'board-rt.dtb').is_file()
                and (ASSETS / 'tools/zig/zig').is_file()
                and NTW_KO.is_file()):
            self.skipTest('requires local stock assets in this checkout')
        base_env = os.environ.copy()
        for key in ('NAC_STOCK_VUC_PERSIST', 'NAC_STOCK_VUC_HOOK',
                    'NAC_STOCK_GAL_SHIM', 'NAC_STOCK_GALCORE_STUB',
                    'NAC_STOCK_LVDS', 'NAC_STOCK_INPUT', 'NAC_STOCK_MT_TOUCH'):
            base_env.pop(key, None)
        base_env['NAC_ASSETS'] = str(ASSETS)
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(base_env, NAC_STOCK_VUC_PERSIST='1')
            res = subprocess.run(
                ['sh', 'run-native-qemu.sh', '--stock-os', '--prepare-only'],
                cwd=str(REPO), env=env, capture_output=True, text=True,
                timeout=300)
            self.assertEqual(0, res.returncode, res.stderr)
            self.assertIn('NAC_STOCK_VUC_PERSIST hook=', res.stdout)
            self.assertIn('vuc-persist.cpio.gz', res.stdout)
            self.assertNotIn('cpio=none', res.stdout)
            self.assertNotIn('args=none', res.stdout)
            self.assertIn('-drive file=', res.stdout)
            self.assertIn('snapshot=on', res.stdout)
            self.assertIn('-device usb-storage,drive=nacvucpersist,bus=usb-bus.1',
                          res.stdout)

            # Automatic default: the same lane, no flag asked for.
            auto_env = {k: v for k, v in base_env.items()
                        if k != 'NAC_STOCK_VUC_PERSIST'}
            res = subprocess.run(
                ['sh', 'run-native-qemu.sh', '--stock-os', '--prepare-only'],
                cwd=str(REPO), env=auto_env, capture_output=True, text=True,
                timeout=300)
            self.assertEqual(0, res.returncode, res.stderr)
            self.assertIn('NAC_STOCK_VUC_PERSIST hook=', res.stdout)
            self.assertIn('-device usb-storage,drive=nacvucpersist,bus=usb-bus.1',
                          res.stdout)

            # Explicit opt-out: no hook, no extra argv, no extra initrd member.
            out_env = dict(base_env, NAC_STOCK_VUC_PERSIST='0')
            res = subprocess.run(
                ['sh', 'run-native-qemu.sh', '--stock-os', '--prepare-only'],
                cwd=str(REPO), env=out_env, capture_output=True, text=True,
                timeout=300)
            self.assertEqual(0, res.returncode, res.stderr)
            self.assertNotIn('NAC_STOCK_VUC_PERSIST hook=', res.stdout)
            self.assertNotIn('nacvucpersist', res.stdout)

    def test_hook_rejects_invalid_flag_and_non_stock_mode(self):
        for flag, mode, expected in (('2', 'stock', 'must be 0 or 1'),
                                     ('1', 'diag', 'requires --stock-os')):
            with self.subTest(flag=flag, mode=mode):
                result = subprocess.run(
                    ['sh', '-c', 'set -e; mode=$2; tmp=$3; assets=$4; . "$1"',
                     'sh', str(HOOK), mode, '/tmp', str(ASSETS)],
                    env=dict(os.environ, NAC_STOCK_VUC_PERSIST=flag),
                    text=True, capture_output=True)
                self.assertNotEqual(0, result.returncode)
                self.assertIn(expected, result.stderr)

    def test_shell_syntax_for_hook_and_guest_helpers(self):
        scripts = [HOOK] + sorted(OVERLAY.glob('*.sh'))
        self.assertTrue(scripts)
        for script in scripts:
            with self.subTest(script=script.name):
                subprocess.run(['sh', '-n', str(script)], check=True)

    def test_udevadm_settle_timeout_does_not_abort_before_wait_loop(self):
        import tempfile
        helper = (OVERLAY / 'nac-vuc-persist.sh').read_text()
        self.assertIn('if ! /usr/bin/udevadm settle --timeout=10; then', helper)
        self.assertIn('NAC_VUC_PERSIST_SETTLE state=timeout', helper)
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            rule_src = t / 'nac-vuc-persist.rules'
            rule_src.write_text('KERNEL=="sda", SYMLINK+="persist"\n')
            udev_dst_dir = t / 'rules.d'
            fake_udevadm = t / 'udevadm'
            fake_udevadm.write_text(
                '#!/bin/sh\n'
                'if [ "$1" = settle ]; then exit 1; fi\n'
                'exit 0\n'
            )
            fake_udevadm.chmod(0o755)
            patched = (
                helper
                .replace('/run/nac-full/nac-vuc-persist.rules', str(rule_src))
                .replace('/run/udev/rules.d/60-nac-vuc-persist.rules',
                         str(udev_dst_dir / '60-nac-vuc-persist.rules'))
                .replace('/run/udev/rules.d', str(udev_dst_dir))
                .replace('/usr/bin/udevadm', str(fake_udevadm))
                .replace('/dev/sd? ', str(t / 'missing-sd?') + ' ')
                .replace('/dev/mmcblk?p?', str(t / 'missing-mmcblk?p?'))
                .replace('/dev/persist', str(t / 'missing-persist'))
            )
            res = subprocess.run(
                ['sh', '-c', patched],
                env=dict(os.environ, NAC_VUC_PERSIST_WAIT='1'),
                capture_output=True, text=True, timeout=10)
            self.assertEqual(1, res.returncode)
            self.assertIn('NAC_VUC_PERSIST_SETTLE state=timeout', res.stdout)
            self.assertIn('NAC_VUC_PERSIST_FAIL reason=block-device-absent',
                          res.stdout)


class FrameEncodingTests(unittest.TestCase):
    """The vuc_sim / RTP frame encoder and validator."""

    def test_roundtrip(self):
        frame = spv.encode_frame(b'\x01\x02\x03', sof=0x5A, fc=0xC0)
        payload, fields = spv.parse_frame(frame)
        self.assertEqual(b'\x01\x02\x03', payload)
        self.assertEqual(0x5A, fields['sof'])
        self.assertEqual(0xC0, fields['fc'])
        self.assertEqual(3, fields['length'])

    def test_constants_are_passed_explicitly_not_guessed(self):
        # No default SOF/FC: omitting them must be an error, not a guess.
        with self.assertRaises(TypeError):
            spv.encode_frame(b'x')
        with self.assertRaises(TypeError):
            spv.encode_frame(b'x', sof=0x5A)  # fc missing

    def test_length_field_width_and_byte_order(self):
        payload = b'\x00' * 252
        frame = spv.encode_frame(payload, sof=0x11, fc=0x22, length_bytes=1)
        # 1-byte length: [sof][fc][len][payload...]
        self.assertEqual(0x11, frame[0])
        self.assertEqual(0x22, frame[1])
        self.assertEqual(252, frame[2])
        two = spv.encode_frame(payload, sof=0x11, fc=0x22, length_bytes=2)
        self.assertEqual(b'\x00\xfc', two[2:4])
        # Both decode to the same payload through their own convention.
        got, _ = spv.parse_frame(frame)
        self.assertEqual(payload, got)
        got, _ = spv.parse_frame(two, length_bytes=2)
        self.assertEqual(payload, got)

    def test_oversized_payload_is_refused(self):
        # 256 bytes is the parser buffer ceiling; a payload that big cannot
        # fit next to its own header.
        with self.assertRaises(ValueError):
            spv.encode_frame(b'\x00' * 256, sof=0x5A, fc=0xC0)

    def test_validator_rejects_truncated_frames(self):
        with self.assertRaises(spv.FrameFormatError):
            spv.parse_frame(b'\x5a\xc0\x08\x01')  # declares 8, carries 1
        with self.assertRaises(spv.FrameFormatError):
            spv.parse_frame(b'')  # nothing at all

    def test_validator_pins_field_order(self):
        # The verified wire order is SOF, FC, length, payload; a frame whose
        # bytes are in another order must not decode as if it were first.
        frame = spv.encode_frame(b'\x01', sof=0x5A, fc=0xC0)
        self.assertEqual(b'\x5a\xc0', frame[:2])
        swapped = bytes(reversed(frame))
        with self.assertRaises(spv.FrameFormatError):
            spv.parse_frame(swapped)

    def test_stream_roundtrip_across_frames(self):
        first = spv.encode_frame(b'\x01\x02', sof=0x5A, fc=0xC0)
        second = spv.encode_frame(b'\x03', sof=0x5A, fc=0xC0)
        stream = first + second
        payloads = [payload for payload, _ in spv.iter_frames(stream)]
        self.assertEqual([b'\x01\x02', b'\x03'], payloads)


class FramingReportTests(unittest.TestCase):
    """The honesty boundary the report pins."""

    def test_report_lists_verified_and_unverified_facts(self):
        verified = [fact for status, fact in spv.frame_framing_report()
                    if status == 'verified']
        unverified = [fact for status, fact in spv.frame_framing_report()
                      if status == 'unverified']
        self.assertTrue(verified)
        self.assertTrue(unverified)
        # The verified set carries the parser-buffer and channel facts.
        self.assertTrue(any('/dev/vuc_can' in fact for fact in verified))
        self.assertTrue(any('256' in fact for fact in verified))
        # The unverified set is explicit about the never-guessed constants.
        joined = ' '.join(unverified)
        self.assertIn('SOF', joined)
        self.assertIn('FC', joined)
        self.assertIn('RTP_SYNC_FRAME_OVIP', joined)

    def test_unverified_constants_have_no_default_value_here(self):
        # The module must not carry a guessed SOF/FC constant that callers
        # could pick up silently.
        import ast
        tree = ast.parse((Path(__file__).resolve().parents[1] / 'tools'
                          / 'stock_persist_vuc.py').read_text())
        names = {node.id for node in ast.walk(tree)
                 if isinstance(node, ast.Name)}
        for forbidden in ('RTP_SYNC_FRAME_OVIP', 'RTP_ADMIN_LEN'):
            self.assertNotIn(forbidden, names)


class CliTests(unittest.TestCase):
    """The subcommands the lane scripts and humans use."""

    def test_report_subcommand_prints_facts(self):
        import io
        import contextlib
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            spv.main(['report'])
        self.assertIn('rtpreg:/dev/vuc_can', buffer.getvalue())

    def test_image_subcommand_builds_a_file(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'mnt-wt.img'
            with contextlib.redirect_stdout(io.StringIO()):
                spv.main(['image', '--out', str(out)])
            self.assertTrue(out.exists())

    def test_udev_rule_subcommand_prints_the_rule(self):
        import io
        import contextlib
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            spv.main(['udev-rule', '--device', 'mmcblk3'])
        self.assertIn('SYMLINK+="persist"', buffer.getvalue())


if __name__ == '__main__':
    unittest.main()
