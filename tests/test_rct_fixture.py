"""Tests for the RCT fixture builder presets (master/genkit/navkit/navapp).

Offline: SQLite fixture bytes only; no firmware, no QEMU.
"""
import sqlite3
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import make_rct_fixture as mrf  # noqa: E402


def rows_of(path):
    con = sqlite3.connect(path)
    try:
        return {rid: blob for rid, blob in
                con.execute('SELECT ResourceID, Data FROM LocalDB')}
    finally:
        con.close()


class Presets(unittest.TestCase):
    def test_genkit_preset_declares_nav_resources(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / 'g.itz'
            mrf.build(str(out), 'genkit', list(mrf.GENKIT_RESOURCES))
            rows = rows_of(out)
        for rid in ('ERG_OVIP_MAP_REGION_NAME',
                    'ERG_OVIP_SECURE_DATE_AND_TIME',
                    'ERG_OVIP_ADDRESS_INPUT_COUNTRY'):
            self.assertIn(rid, rows)
        self.assertNotIn('ERG_OVIP_HMI_LAST_APP_ID', rows)
        blob = rows['ERG_OVIP_MAP_REGION_NAME']
        self.assertEqual(len(blob), 212)
        self.assertEqual(blob[20:84].split(b'\x00')[0], b'genkit')

    def test_navkit_preset_declares_navkit_resources(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / 'n.itz'
            mrf.build(str(out), 'navkit', list(mrf.NAVKIT_RESOURCES))
            rows = rows_of(out)
        self.assertIn('ERG_OVIP_SSW_UIN', rows)
        self.assertNotIn('ERG_OVIP_HMI_LAST_APP_ID', rows)

    def test_master_default_unchanged(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / 'm.itz'
            mrf.build(str(out), 'ovip-sys-hmi-uifwkmasterprocess')
            rows = rows_of(out)
        self.assertEqual(sorted(rows), sorted(mrf.DEFAULT_RESOURCES))

    def test_committed_assets_match_presets(self):
        for asset, app, extra in (
            ('rct-nav-genkit.itz', 'genkit', mrf.GENKIT_RESOURCES),
            ('rct-nav-navkit.itz', 'navkit', mrf.NAVKIT_RESOURCES),
        ):
            path = REPO / 'emulator-rt' / 'guest' / 'assets' / asset
            if not path.exists():
                self.fail(f'{asset} missing')
            rows = rows_of(path)
            self.assertEqual(sorted(rows), sorted(set(extra)))
            blob = next(iter(rows.values()))
            self.assertEqual(blob[20:84].split(b'\x00')[0], app.encode())


if __name__ == '__main__':
    unittest.main()
