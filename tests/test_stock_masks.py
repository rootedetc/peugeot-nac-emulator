"""Offline checks for the stock lane's build-time mask and environment knobs."""
import os
import tempfile
import unittest
from unittest import mock

from pathlib import Path

from tools import stock_full_boot as sfb

ROOT_DIR = Path(__file__).resolve().parents[1]


class MaskTextTest(unittest.TestCase):
    def test_default_mask_keeps_the_stock_clock_daemon(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop('NAC_RT_DATETIME_DAEMON', None)
            self.assertNotIn('date-and-time.service', sfb.mask_text().decode())

    def test_datetime_daemon_knob_adds_one_mask_line(self):
        with mock.patch.dict(os.environ, {'NAC_RT_DATETIME_DAEMON': '1'}):
            self.assertNotIn('date-and-time.service', sfb.mask_text().decode())
        with mock.patch.dict(os.environ, {'NAC_RT_DATETIME_DAEMON': '0'}):
            text = sfb.mask_text().decode()
            units = [l for l in text.splitlines()
                     if l.strip() and not l.startswith('#')]
            self.assertEqual(units.count('date-and-time.service'), 1)
            self.assertEqual(text.count('date-and-time.service'), 1)
            # The stock list itself must survive unchanged.
            base = [l for l in (sfb.OVERLAY / 'mask.list').read_text().splitlines()
                    if l.strip() and not l.startswith('#')]
            self.assertEqual(units[:len(base)], base)


class AssetPathTest(unittest.TestCase):
    """Worktree copy wins; missing out-of-band assets fall back to NAC_ASSETS."""

    def test_local_then_nac_assets_then_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'worktree'
            assets = Path(tmp) / 'assets'
            (root / 'local').mkdir(parents=True)
            (root / 'local' / 'file').write_text('local')
            (root / 'local' / 'both').write_text('local')
            (assets / 'local').mkdir(parents=True)
            (assets / 'local' / 'both').write_text('assets')
            (assets / 'local' / 'remote').write_text('assets')
            with mock.patch.object(sfb, 'ROOT', root), \
                    mock.patch.dict(os.environ, {'NAC_ASSETS': str(assets)}):
                self.assertEqual(
                    sfb.asset_path('local/file').read_text(), 'local')
                self.assertEqual(
                    sfb.asset_path('local/both').read_text(), 'local')
                self.assertEqual(
                    sfb.asset_path('local/remote').read_text(), 'assets')
                self.assertEqual(sfb.asset_path('local/none'),
                                 root / 'local' / 'none')


if __name__ == '__main__':
    unittest.main()


class CarInfoBusTest(unittest.TestCase):
    """CarInfo must be reachable on the same bus the HMI proxies."""

    def test_carinfo_dropin_points_the_session_bus_at_the_system_socket(self):
        conf = (ROOT_DIR / 'emulator-rt/guest/stock-overlay/run/systemd/system/'
                'ovip-core-ssw-carinfo.service.d/zz-nac-qemu.conf').read_text()
        self.assertIn(
            'Environment=DBUS_SESSION_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket',
            conf)
        self.assertIn('After=nac-prepare.service dbus.service', conf)


class HmiCarInfoGateTest(unittest.TestCase):
    """The HMI must start after CarInfo owns its bus name (status-line clock)."""

    def test_both_variants_gate_on_the_carinfo_name(self):
        for name in ('hmi-app-xvfb.conf', 'hmi-app-offscreen.conf'):
            text = (ROOT_DIR / 'emulator-rt/guest/stock-overlay/variants' / name).read_text()
            self.assertIn('After=', text)
            self.assertIn('ovip-core-ssw-carinfo.service', text)
            self.assertIn('NAC_HMI_CARINFO_READY', text)
            self.assertIn('NAC_HMI_CARINFO_WAIT_TIMEOUT', text)
            self.assertIn('NameHasOwner', text)
            # the wait is bounded and can never fail the unit
            self.assertIn('-lt 45', text)


class RootfsImageGuardTest(unittest.TestCase):
    """The SD image is a gitignored boot asset; pin it so a bad re-stage fails."""

    def test_guard_exists_and_pins_the_pristine_hash(self):
        src = (ROOT_DIR / "tools/check_rootfs_image.py").read_text()
        self.assertIn(
            "6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d",
            src)
        self.assertIn("ROOTFS_IMAGE_MISMATCH", src)
        self.assertIn("rootfs-sd.img", src)

    def test_host_checks_call_the_guard(self):
        chk = (ROOT_DIR / "tools/check_host.sh").read_text()
        self.assertIn("check_rootfs_image.py", chk)
