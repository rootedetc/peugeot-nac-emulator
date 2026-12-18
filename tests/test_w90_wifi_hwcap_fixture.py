"""Offline tests for W90 NAC_RT_PCL_WIFI_HWCAP=1 opt-in WiFi HardwareCap fixture."""
from __future__ import annotations

import sqlite3
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class TestW90WifiHwcapFixture(unittest.TestCase):
    def test_rct_declares_variants_for_internet_app(self):
        rct = ROOT / 'emulator-rt/guest/assets/rct-factory-internet-wifi-hwcap.itz'
        self.assertTrue(rct.exists(), f'missing {rct}')
        conn = sqlite3.connect(f'file:{rct}?mode=ro', uri=True)
        try:
            row = conn.execute(
                "SELECT ResourceID, DataSize, Data FROM LocalDB WHERE ResourceID='ERG_OVIP_LOADING_SETUP_VARIANTS'"
            ).fetchone()
        finally:
            conn.close()
        self.assertIsNotNone(row)
        self.assertEqual(row[1], 212)  # DataSize must equal sizeof(PersistenceConfigurationKey_s)
        blob = row[2]
        self.assertEqual(len(blob), 212)
        self.assertEqual(blob[16], 10)  # len=10 bytes
        self.assertTrue(blob[20:].startswith(b'ovip-sys-conn-internet-app\x00'))

    def test_hmi_start_and_pcl_fixture_wired(self):
        hmi = (ROOT / 'emulator-rt/guest/hmi-start.sh').read_text()
        pcl = (ROOT / 'emulator-rt/guest/services.d/17-pcl-fixture.sh').read_text()
        self.assertIn('NAC_RT_PCL_WIFI_HWCAP:-0}', hmi)
        self.assertIn('rct-factory-internet-wifi-hwcap.itz', hmi)
        self.assertIn('NAC_RT_PCL_WIFI_HWCAP:-0}', pcl)
        self.assertIn('ERG_OVIP_LOADING_SETUP_VARIANTS', pcl)
        self.assertIn('00000100000000000000', pcl)

    def test_env_forwarding_audit_pins_knob(self):
        import sys
        sys.path.insert(0, str(ROOT / 'tools'))
        import env_forwarding_audit as efa
        got = efa.audit(['NAC_RT_PCL_WIFI_HWCAP'])
        self.assertEqual(got['NAC_RT_PCL_WIFI_HWCAP'], efa.FORWARDED_PREFIXED)


if __name__ == '__main__':
    unittest.main()
