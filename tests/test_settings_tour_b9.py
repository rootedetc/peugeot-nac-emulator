"""Offline tests for the Settings 0003->0006->0014 tour and the B9 name row (G7).

Three contracts are pinned here, all offline:

  * tour chain: the static manifest routes SETTINGS_0006SkinLogic.qml from
    SETTINGS_0003SkinLogic.qml and SETTINGS_0014SkinLogic.qml from
    SETTINGS_0006SkinLogic.qml, and the run plan carries a click edge with
    in-surface coordinates for each hop (0003 opens from the carousel tile,
    0006 and 0014 by click) - the chain a live tour must walk;
  * B9 identity: the profile-name fixture is written under the shipped
    Settings persistence identity (ovip-sys-hmi-settings) through the real
    PCL client, with the three ERG_OVIP_PROFILE_NAME_* rows declared in the
    staged RCT (tools/settings_b9_contract.py);
  * B9 visibility: the witness measures the name-row region in the captured
    WHD frame (app-local region shifted by the 320-px sidebar) and fails
    closed on a blank row, a stale provenance hash or a missing marker.

Run: python3 -m unittest tests.test_settings_tour_b9
"""
import json
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import settings_b9_contract as contract  # noqa: E402
import settings_b9_witness as witness  # noqa: E402

MANIFEST = REPO / 'tools/screen_tour_manifest.json'
PLAN = REPO / 'tools/screen_tour_plan.json'


def load(path):
    return json.loads(path.read_text())


def screen_row(manifest, name):
    for key, row in manifest['screens'].items():
        if key.endswith('/' + name):
            return row
    raise AssertionError(f'{name} not in the manifest')


class TourChain(unittest.TestCase):
    """0003 -> 0006 -> 0014 must be walkable in the static route data."""

    @classmethod
    def setUpClass(cls):
        cls.manifest = load(MANIFEST)
        cls.plan = load(PLAN)

    def test_manifest_chain_parents(self):
        row3 = screen_row(self.manifest, 'SETTINGS_0003SkinLogic.qml')
        row6 = screen_row(self.manifest, 'SETTINGS_0006SkinLogic.qml')
        row14 = screen_row(self.manifest, 'SETTINGS_0014SkinLogic.qml')
        self.assertTrue(row3['parent'].endswith(
            'Carousel/MenuPopup_GeneralMenuLogic.qml'))
        self.assertTrue(row6['parent'].endswith('SETTINGS_0003SkinLogic.qml'))
        self.assertTrue(row14['parent'].endswith('SETTINGS_0006SkinLogic.qml'))

    def test_manifest_chain_lanes_and_streams(self):
        for name in ('SETTINGS_0003SkinLogic.qml',
                     'SETTINGS_0006SkinLogic.qml',
                     'SETTINGS_0014SkinLogic.qml'):
            row = screen_row(self.manifest, name)
            self.assertEqual(row['lane'], 'settings', name)
            self.assertEqual(row['stream'], 'settings', name)
            self.assertEqual(row['scope'], 'tour', name)

    def test_plan_carries_the_three_hops(self):
        screens = {s['qml'].rsplit('/', 1)[-1]: s
                   for s in self.plan['apps']['settings']['screens']}
        for name in ('SETTINGS_0003SkinLogic.qml',
                     'SETTINGS_0006SkinLogic.qml',
                     'SETTINGS_0014SkinLogic.qml'):
            self.assertIn(name, screens)
            self.assertEqual(screens[name]['reach'], 'reachable', name)

    def test_plan_hop_edges_have_in_surface_coordinates(self):
        screens = {s['qml'].rsplit('/', 1)[-1]: s
                   for s in self.plan['apps']['settings']['screens']}
        edge3 = screens['SETTINGS_0003SkinLogic.qml']['edge']
        self.assertEqual(edge3['kind'], 'tile')
        self.assertIn('sltRequestShowSettingsPrimaryPanel', edge3['action'])
        for name in ('SETTINGS_0006SkinLogic.qml',
                     'SETTINGS_0014SkinLogic.qml'):
            edge = screens[name]['edge']
            self.assertEqual(edge['kind'], 'click', name)
            self.assertIn('requestShow', edge['action'], name)
            xy = edge.get('xy')
            self.assertIsInstance(xy, list, name)
            self.assertEqual(len(xy), 2, name)
            x, y = xy
            # App-local 1280x720 surface (the WHD frame minus the sidebars).
            self.assertTrue(0 <= x < 1280, (name, x))
            self.assertTrue(0 <= y < 720, (name, y))

    def test_hop_actions_are_distinct(self):
        screens = {s['qml'].rsplit('/', 1)[-1]: s
                   for s in self.plan['apps']['settings']['screens']}
        actions = {screens[n]['edge']['action']
                   for n in ('SETTINGS_0006SkinLogic.qml',
                             'SETTINGS_0014SkinLogic.qml')}
        self.assertEqual(len(actions), 2)


class B9Identity(unittest.TestCase):
    def test_settings_unit_is_the_shipped_identity(self):
        self.assertEqual(contract.SETTINGS_UNIT, 'ovip-sys-hmi-settings')
        self.assertNotEqual(contract.SETTINGS_UNIT,
                            contract.LEGACY_SETTINGS_UNIT)

    def test_three_name_keys_are_declared(self):
        self.assertEqual(len(contract.PROFILE_NAME_KEYS), 3)
        table = {k for k, _w in contract.PROFILE_KEY_TABLE}
        for key in contract.PROFILE_NAME_KEYS:
            self.assertIn(key, table)
            self.assertIn(key, contract.PROFILE_NAME_FIXTURE)

    def test_fixture_values_are_labelled_not_car_data(self):
        self.assertIn('EMULATOR FIXTURE', contract.FIXTURE_NOTICE)
        for key, value in contract.PROFILE_NAME_FIXTURE.items():
            self.assertTrue(value.isascii(), key)

    def test_declared_rows_match_the_fixture_payloads(self):
        rows = contract.declared_rows()
        for key, (payload, max_size) in rows.items():
            self.assertEqual(payload, contract.fixture_bytes(key))
            self.assertEqual(max_size, len(payload))

    def test_hook_carries_the_contract(self):
        self.assertEqual(contract.hook_carries_contract(), [])

    def test_marker_contract_names_the_shipped_unit(self):
        markers = contract.marker_contract()
        for name in ('init', 'done', 'rct', 'app_id'):
            self.assertIn(contract.SETTINGS_UNIT, markers[name], name)
        self.assertIn(contract.PROFILE_NAME_KEYS[0], markers['read1'])

    def test_cfg_blob_round_trip(self):
        blob = contract.cfg_blob(max_size=4)
        self.assertEqual(len(blob), contract.CFG_SIZE)
        cfg = contract.parse_cfg(blob)
        self.assertEqual(cfg['responsible'], contract.SETTINGS_UNIT)
        self.assertEqual(cfg['max_size'], 4)

    def test_declare_and_verify_an_rct_copy(self):
        import shutil
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            copy = Path(td) / 'rct.itz'
            shutil.copyfile(contract.BASE_RCT, copy)
            added = contract.declare_in_rct(copy)
            self.assertEqual(sorted(added),
                             sorted(contract.PROFILE_NAME_KEYS))
            ok, problems, marks = contract.verify_staged_rct(copy)
            self.assertTrue(ok, problems)
            self.assertEqual(sorted(marks), sorted(contract.PROFILE_NAME_KEYS))

    def test_verify_fails_closed_on_a_missing_row(self):
        import shutil
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            copy = Path(td) / 'rct.itz'
            shutil.copyfile(contract.BASE_RCT, copy)
            ok, problems, _marks = contract.verify_staged_rct(copy)
            self.assertFalse(ok)
            self.assertTrue(any('not declared' in p for p in problems))


class B9VisibilityRegion(unittest.TestCase):
    def test_name_region_sits_inside_the_app_surface(self):
        x0, y0, x1, y1 = witness.NAME_REGION_APP
        self.assertTrue(0 <= x0 < x1 <= witness.APP_W)
        self.assertTrue(0 <= y0 < y1 <= witness.APP_H)

    def test_whd_region_shifts_by_the_sidebar(self):
        x0, y0, x1, y1 = witness.NAME_REGION_APP
        self.assertEqual(witness.whd_region(),
                         (x0 + witness.SIDEBAR, y0,
                          x1 + witness.SIDEBAR, y1))
        self.assertEqual(witness.SIDEBAR, 320)

    def test_status_region_is_the_positive_control_above_the_name(self):
        sx0, sy0, sx1, sy1 = witness.STATUS_REGION_APP
        nx0, ny0, nx1, ny1 = witness.NAME_REGION_APP
        self.assertEqual((sx0, sx1), (nx0, nx1))
        self.assertLess(sy1, ny0 + 40)  # status row sits above the name row

    def test_blank_region_has_no_ink(self):
        # region_stats always validates a full WHD-sized frame; raw_app only
        # selects the app-local coordinate layout for labelled GL captures.
        rgb = bytes(witness.WHD_W * witness.WHD_H * 3)
        stats = witness.region_stats(rgb, witness.WHD_W, witness.WHD_H,
                                     witness.NAME_REGION_APP, raw_app=True)
        self.assertEqual(stats['ink'], 0)
        self.assertEqual(stats['text_px'], 0)
        self.assertFalse(witness.text_ok(stats))

    def test_ink_in_the_name_region_is_measured(self):
        rgb = bytearray(witness.WHD_W * witness.WHD_H * 3)
        x0, y0, x1, y1 = witness.NAME_REGION_APP
        for y in range(y0, y1):
            for x in range(x0, x1):
                i = (y * witness.WHD_W + x) * 3
                rgb[i:i + 3] = b'\x80\x80\x80'  # mid grey: ink AND text band
        stats = witness.region_stats(bytes(rgb), witness.WHD_W, witness.WHD_H,
                                     witness.NAME_REGION_APP, raw_app=True)
        self.assertGreaterEqual(stats['ink'], witness.NAME_MIN_INK)
        self.assertGreaterEqual(stats['text_px'], witness.NAME_MIN_TEXT_PX)
        self.assertTrue(witness.text_ok(stats))

    def test_wrong_frame_size_is_a_programming_error(self):
        rgb = bytes(100 * 100 * 3)
        with self.assertRaises(ValueError):
            witness.region_stats(rgb, 100, 100, witness.NAME_REGION_APP,
                                 raw_app=True)

    def test_fail_markers_name_the_pcl_failures(self):
        labels = [label for label, _re in witness.FAIL_MARKERS]
        self.assertIn('pcl not initialised (IPC)', labels)
        self.assertIn('unit mismatch', labels)


if __name__ == '__main__':
    unittest.main()
