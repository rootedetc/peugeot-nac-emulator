"""Offline tests for the automatic native /dev/persist virtual block device.

No QEMU, no firmware bytes, no writes outside the test's temp dir: the lane is
pinned from the launcher argv, the sourced hook and the helper sources.

What is pinned here:

* every stock boot (``--stock-ui``/``--vcar``/``--stock-os``) enables the
  disposable persist medium without a flag, and ``NAC_STOCK_VUC_PERSIST=0``
  still opts out,
* the medium is served with ``snapshot=on`` from a throwaway image and never
  touches ``rootfs-sd.img`` (the shipped rootfs stays ``snapshot=on``),
* it does not conflict with ``--usb-mp3``: the mp3 stick keeps usb-bus.0
  (``/dev/sda`` in the guest) and the persist disk takes its own controller,
  identified by ext4 label instead of a kernel name,
* the guest helper resolves the medium by label and mounts it read-write.
"""
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import host_e2fsprogs as e2fs  # noqa: E402
import stock_persist_vuc as spv  # noqa: E402

LAUNCHER = REPO / 'run-native-qemu.sh'
HOOK = REPO / 'tools/native_vuc_persist_hook.sh'
HELPER = (REPO / 'emulator-rt/guest/stock-overlay/vuc-persist/'
          'nac-vuc-persist.sh')
VCAR_SEED = REPO / 'emulator-rt/guest/stock-overlay/scripts/vcar-seed.sh'
NTW_REL = ('firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/'
           'modules/3.10.53.270d5480c20d4e6177e8a5b65b6e92b5d05fb7b5-rt56/'
           'kernel/oip/ntw.ko')


def print_config(*args, env_extra=None):
    """One resolved lane line from the launcher (no gate, no asset scan)."""
    env = {k: v for k, v in os.environ.items()
           if not k.startswith('NAC_STOCK_') and k != 'NAC_QEMU_GATE_HELD'}
    if env_extra:
        env.update(env_extra)
    res = subprocess.run(['sh', str(LAUNCHER), *args, '--print-config'],
                         cwd=str(REPO), env=env, capture_output=True,
                         text=True, check=True)
    return res.stdout


def field(line, name):
    match = re.search(r'\b%s=(\S+)' % re.escape(name), line)
    return match.group(1) if match else None


class AutoPersistLaneTests(unittest.TestCase):
    """The stock boots must not need a flag to get a persist medium."""

    def test_stock_ui_and_vcar_enable_the_persist_medium_by_default(self):
        for args in (('--stock-ui',), ('--vcar',), ('--stock-os',)):
            with self.subTest(args=args):
                self.assertEqual('1', field(print_config(*args),
                                            'vuc_persist'))

    def test_explicit_zero_still_opts_out(self):
        line = print_config('--stock-ui', env_extra={'NAC_STOCK_VUC_PERSIST': '0'})
        self.assertEqual('0', field(line, 'vuc_persist'))

    def test_bare_default_is_a_stock_lane(self):
        # The bare command now boots the full native NAC, so it arms the
        # persist medium like every other stock lane (--stock-os included).
        self.assertEqual('1', field(print_config(), 'vuc_persist'))
        self.assertEqual('1', field(print_config(), 'vcar'))

    def test_usb_mp3_stock_lane_skips_the_second_usb_storage(self):
        # QEMU 11.1.4 builds the USB vmstate path from controller path + port;
        # two usb-storage devices on non-PCI i.MX controllers collide on port
        # 1 and abort at realize. The --usb-mp3 stock boot therefore keeps
        # /Data/mnt-wt on tmpfs automatically instead of attaching persist.
        line = print_config('--stock-ui', '--usb-mp3', 'song.mp3')
        self.assertEqual('0', field(line, 'vuc_persist'))
        script = LAUNCHER.read_text()
        self.assertIn('reason=usb-mp3-usb-storage-port-conflict', script)
        # An explicit conflicting request must fail closed before boot.
        res = subprocess.run(
            ['sh', str(LAUNCHER), '--stock-ui', '--headless',
             '--usb-mp3', 'song.mp3', '--print-config'],
            cwd=str(REPO), env=dict(os.environ, NAC_STOCK_VUC_PERSIST='1'),
            capture_output=True, text=True)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn('vmstate_register_with_alias_id', res.stderr)

    def test_launcher_treats_the_automatic_default_as_degradable(self):
        script = LAUNCHER.read_text()
        # The auto default is only taken when nothing was asked for, and its
        # staging failure warns instead of aborting the boot.
        self.assertIn('vuc_persist_auto=1', script)
        self.assertIn('if [ -z "${NAC_STOCK_VUC_PERSIST:-}" ]', script)
        self.assertIn('state=skipped', script)
        self.assertIn('NAC_STOCK_VUC_PERSIST=0 opts out', script)

    def test_shell_syntax(self):
        for script in (LAUNCHER, HOOK, HELPER, VCAR_SEED):
            with self.subTest(script=script.name):
                subprocess.run(['sh', '-n', str(script)], check=True)


class PersistDriveArgvTests(unittest.TestCase):
    """The QEMU argv the hook contributes for the persist medium."""

    def stage(self, tmp):
        """Source the hook against a throwaway asset tree (no firmware)."""
        if not (e2fs.find_e2fs_tool('mkfs.ext4') or e2fs.find_e2fs_tool('mke2fs')):
            self.skipTest('mkfs.ext4/mke2fs required to stage the image')
        assets = Path(tmp) / 'assets'
        ntw = assets / NTW_REL
        ntw.parent.mkdir(parents=True)
        ntw.write_bytes(b'\x7fELF')  # byte-identical copy is the helper's job
        command = ('set -e; mode=stock; tmp="$2"; assets="$3"; root="$4"; '
                   '. "$1"; printf "ARGS=%s\\nCPIO=%s\\n" '
                   '"$vuc_qemu_args" "$vuc_cpio"')
        result = subprocess.run(
            ['sh', '-c', command, 'sh', str(HOOK), str(tmp), str(assets),
             str(REPO)],
            env=dict(os.environ, NAC_STOCK_VUC_PERSIST='1'),
            text=True, capture_output=True, check=True)
        return dict(line.split('=', 1) for line in result.stdout.splitlines()
                    if line.startswith(('ARGS=', 'CPIO=')))

    def test_medium_is_snapshot_on_and_lives_in_the_throwaway_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            lines = self.stage(tmp)
            argv = lines['ARGS'].split()
            self.assertEqual('-drive', argv[0])
            drive = argv[1]
            self.assertIn('snapshot=on', drive)
            self.assertIn('format=raw', drive)
            image = drive.split('file=', 1)[1].split(',', 1)[0]
            self.assertTrue(image.startswith(tmp), image)
            self.assertNotIn('rootfs-sd', lines['ARGS'])
            self.assertNotIn('swl', lines['ARGS'].lower())
            self.assertTrue(Path(image).is_file())

    def test_persist_medium_never_competes_with_usb_mp3_for_sda(self):
        with tempfile.TemporaryDirectory() as tmp:
            argv = self.stage(tmp)['ARGS'].split()
            device = argv[3]
            self.assertEqual('-device', argv[2])
            self.assertTrue(device.startswith('usb-storage,drive=nacvucpersist,'))
            self.assertIn('bus=%s' % spv.PERSIST_USB_BUS, device)
            # usb-bus.0 carries the --usb-mp3 medium (the guest's /dev/sda);
            # usb-bus.3 is the USB tablet.
            self.assertNotIn('bus=usb-bus.0', device)
            self.assertNotIn('bus=usb-bus.3', device)
            self.assertNotEqual(spv.PERSIST_USB_BUS, spv.PERSIST_MP3_USB_BUS)
            # Distinct drive id from the mp3 drive (nacjukebox) so QEMU never
            # hands one block backend to both devices.
            self.assertIn('id=nacvucpersist', argv[1])
            self.assertNotIn('nacjukebox', argv[1])

    def test_launcher_keeps_usb_mp3_on_its_own_bus_and_drive_id(self):
        script = LAUNCHER.read_text()
        for token in ('id=nacjukebox,format=raw,snapshot=on',
                      'usb-storage,drive=nacjukebox,bus=usb-bus.0'):
            self.assertIn(token, script)


class RootfsSnapshotInvariantTests(unittest.TestCase):
    """Nothing in the persist lane may make the shipped rootfs writable."""

    def test_rootfs_drive_stays_snapshot_on(self):
        script = LAUNCHER.read_text()
        lines = [line for line in script.splitlines() if '-drive ' in line]
        self.assertEqual(1, len(lines), lines)
        self.assertIn('file=$img/rootfs-sd.img', lines[0])
        self.assertIn('snapshot=on', lines[0])
        self.assertIn('-device sd-card,drive=nacroot,bus=sd-bus', script)

    def test_persist_lane_never_serves_a_shipped_image(self):
        helper = HELPER.read_text()
        for forbidden in ('rootfs-sd.img', 'swl', 'emmcp'):
            self.assertNotIn(forbidden, helper)
        # The helper module and the hook may READ the shipped rootfs image --
        # a read-only debugfs dump is the ntw.ko fallback -- but no shipped
        # image may ever become a block backend, and debugfs is never asked to
        # open one for writing (-w).
        module = (REPO / 'tools/stock_persist_vuc.py').read_text()
        self.assertIn("'dump %s %s'", module)
        self.assertIsNone(re.search(r"""['"]-w['"]""", module))
        hook = HOOK.read_text()
        self.assertNotRegex(hook, r'rootfs-sd\.img[^\n]*-(drive|device)\b')
        for line in hook.splitlines():
            if '-drive ' in line or 'usb-storage' in line:
                self.assertNotIn('rootfs-sd.img', line)
        # The hook may read the stock ntw.ko out of the read-only rootfs, but
        # the only block backend it hands QEMU is its own staged image.
        self.assertIn('file=$persist_dir/mnt-wt.img', hook)
        self.assertEqual(1, hook.count('-drive '))
        self.assertIn('snapshot=on', hook.split('-drive ', 1)[1].split()[0])


class GuestHelperTests(unittest.TestCase):
    """The guest-side resolution of the persist medium."""

    def test_helper_resolves_the_medium_by_label_not_by_kernel_name(self):
        helper = HELPER.read_text()
        self.assertIn('LABEL=${NAC_VUC_PERSIST_LABEL:-persist}', helper)
        self.assertIn('ext4_label() {', helper)
        self.assertIn('resolve_device() {', helper)
        # The udev alias is preferred, the label probe is the fallback, and an
        # explicit kernel name is only the last resort.
        self.assertLess(helper.index('/dev/persist ]'), helper.index('/dev/sd?'))
        self.assertLess(helper.index('/dev/sd?'), helper.index('"/dev/$DEVICE"'))
        self.assertNotIn('NAC_VUC_PERSIST_DEVICE:-sda', helper)

    def test_helper_still_mounts_read_write_and_publishes_the_marker(self):
        helper = HELPER.read_text()
        for token in ('mount -t ext4 /dev/persist "$MOUNT_POINT"',
                      'NAC_VUC_PERSIST_READY',
                      'NAC_VUC_PERSIST_MARKER path=$MOUNT_MARKER state=present',
                      ': >"$MOUNT_MARKER"'):
            self.assertIn(token, helper)

    def test_vcar_seed_accepts_any_persist_node_name(self):
        seed = VCAR_SEED.read_text()
        self.assertIn('VCAR_CALIBRATION_SKIPPED_no_snapshot_mount', seed)
        # The udev alias, the kernel name, a /dev/disk/by-* symlink and LABEL= are
        # all names the mount table can carry for the same medium.
        self.assertIn(
            '^\\/dev\\/(persist|sd[a-z]+[0-9]*|mmcblk[0-9]+p[0-9]+|'
            'disk\\/by-[^\\/]+\\/[^\\/]+)$', seed)
        self.assertIn('$1 == "LABEL=persist"', seed)

    def test_vcar_seed_waits_for_the_mount_instead_of_skipping_at_once(self):
        seed = VCAR_SEED.read_text()
        self.assertIn('NAC_VCAR_MNT_WAIT_S', seed)
        self.assertIn('VCAR_MNT_WT_READY path=$MOUNT_POINT source=$mnt_src', seed)
        self.assertIn('VCAR_MNT_WT_ABSENT path=$MOUNT_POINT mounts=$MOUNTS', seed)
        # The bounded loop must poll; a bare single check is the bug this covers.
        self.assertIn('while [ -z "$mnt_src" ] && [ "$waited" -lt "$WAIT" ]; do',
                      seed)
        self.assertLess(seed.index('waited=0'), seed.index('VCAR_MNT_WT_ABSENT'))
        unit = (VCAR_SEED.parents[1] / 'run/systemd/system/'
                'vcar-calibration.service').read_text()
        self.assertIn('Wants=pas-daemon.service', unit)
        self.assertIn('After=pas-daemon.service nac-prepare.service '
                      'nac-datetimedisp.service nac-vuc-persist.service '
                      'Data-mnt-wt.service', unit)
        self.assertIn('Before=ovip-sys-veh-climate.service '
                      'ovip-sys-veh-drive-app.service', unit)
        self.assertIn('Environment=NAC_VCAR_MNT_WAIT_S=60', unit)

    def test_label_rule_is_what_the_hook_stages(self):
        if not (e2fs.find_e2fs_tool('mkfs.ext4') or e2fs.find_e2fs_tool('mke2fs')):
            self.skipTest('mkfs.ext4/mke2fs required to stage the image')
        with tempfile.TemporaryDirectory() as tmp:
            ntw = Path(tmp) / 'ntw.ko'
            ntw.write_bytes(b'\x7fELF')
            staged = spv.build_stock_overlay(
                Path(tmp) / 'stage',
                REPO / 'emulator-rt/guest/stock-overlay/mask.list', ntw)
            import gzip
            data = gzip.decompress(Path(staged['cpio']).read_bytes())
            self.assertEqual('fs-label', staged['rule'])
            self.assertIn(b'ENV{ID_FS_LABEL}=="persist"', data)
            self.assertIn(b'SYMLINK+="persist"', data)


if __name__ == '__main__':
    unittest.main()
