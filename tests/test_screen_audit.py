"""Screen-audit pins: manifest shape, route/app/service/blocker, priority order.

Offline only -- no QEMU, no guest, no firmware writes. These tests pin the
static inventory produced by ``tools/screen_audit.py`` so the gap report
cannot drift silently from the manifest it describes.

They cover four contracts:

* the manifest shape stays what the tour depends on (485 SkinLogic, 505 rows,
  6 existing tile routes, validated by ``screen_tour_witness.validate_manifest``);
* every row maps to exactly one shipped app, one route class, one gap class
  and one service family, and the denominators agree with the rows;
* the committed audit JSON and the committed markdown report are regenerated
  byte-for-byte by the builder (``--check``);
* the priority order is total, deterministic and puts the reachable rows
  first.
"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import screen_audit as audit  # noqa: E402
import screen_tour_witness as tour  # noqa: E402


class ManifestShapeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = audit.load_manifest()
        cls.rows = cls.manifest['screens']

    def test_denominators(self):
        self.assertEqual(1, self.manifest['schema_version'])
        self.assertEqual(505, len(self.rows))
        self.assertEqual(485, self.manifest['skin_logic_total'])
        self.assertEqual(485, sum(r['skin_logic'] for r in self.rows.values()))

    def test_tour_manifest_still_validates(self):
        # The audit must never paper over a manifest the tour would reject.
        tour.validate_manifest(self.manifest)

    def test_exactly_six_tile_routes(self):
        tiles = [(k, e) for k, r in self.rows.items() for e in r['entries']
                 if e['kind'] == 'tile']
        self.assertEqual(6, len(tiles))
        self.assertEqual({'media', 'phone', 'settings', 'drive', 'nav', 'apps'},
                         {e['target'] for _, e in tiles})
        for key, entry in tiles:
            self.assertEqual(tour.READY, entry['status'])
            self.assertEqual(self.rows[key]['stream'], entry['target'])

    def test_every_row_has_a_title_and_service(self):
        for key, row in self.rows.items():
            with self.subTest(qml=key):
                self.assertTrue(row['title'].strip())
                self.assertTrue(row['data'])
                self.assertIn(row['lane'], audit.SERVICES)


class MappingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit = audit.build(audit.load_manifest())
        cls.screens = cls.audit['screens']

    def test_one_audit_row_per_manifest_row(self):
        self.assertEqual(set(self.audit['screens']),
                         set(audit.load_manifest()['screens']))
        self.assertEqual(audit.SCHEMA, self.audit['schema_version'])

    def test_every_app_maps(self):
        unknown = [k for k, r in self.screens.items() if r['app'].startswith('unknown')]
        self.assertEqual([], unknown)
        self.assertNotIn('unknown', self.audit['denominators']['app'])

    def test_route_and_gap_are_known_classes(self):
        for key, row in self.screens.items():
            with self.subTest(qml=key):
                self.assertIn(row['route'], audit.ROUTES)
                self.assertIn(row['gap'], audit.GAP_ORDER)
                self.assertIn(row['service'], audit.SERVICES.values())
                if row['blocker'] is not None:
                    self.assertTrue(row['blocker'].strip())

    def test_denominators_agree_with_rows(self):
        den = self.audit['denominators']
        self.assertEqual(len(self.screens), den['rows'])
        self.assertEqual(sum(r['skin_logic'] for r in self.screens.values()),
                         den['skin_logic'])
        for field in ('gap', 'route', 'runtime', 'scope'):
            counts = {}
            for row in self.screens.values():
                value = row['runtime']['status'] if field == 'runtime' else row[field]
                counts[value] = counts.get(value, 0) + 1
            self.assertEqual(counts, dict(den[field]), field)
        self.assertEqual(len(self.screens), sum(den['gap'].values()))
        self.assertEqual(len(self.screens), sum(den['route'].values()))

    def test_tile_roots(self):
        roots = {k: r for k, r in self.screens.items() if r['route'] == 'tile'}
        self.assertEqual(6, len(roots))
        self.assertEqual({'media', 'phone', 'settings', 'drive', 'nav', 'apps'},
                         {r['lane'] for r in roots.values()})
        for row in roots.values():
            if row['lane'] == 'nav':
                self.assertEqual('map_dataset', row['gap'])
            else:
                self.assertEqual('screen_data', row['gap'])
            # Five of six roots have a committed per-screen frame; Nav
            # aborts (evidence/nav-rct-9) and Drive never leaves the tile
            # lane (no sltShowDriveScreen(n) call), so both keep a blocker.
            if row['lane'] == 'drive':
                self.assertEqual('not_attempted', row['runtime']['status'])
                self.assertIsNotNone(row['blocker'])
            elif row['lane'] == 'nav':
                self.assertEqual('blocked', row['runtime']['status'])
                self.assertIn('nav-rct-9', row['runtime']['evidence'])
                self.assertIsNotNone(row['blocker'])
            else:
                self.assertEqual('open', row['runtime']['status'])
                self.assertIsNone(row['blocker'])

    def test_known_runtime_rows(self):
        status = {k: r['runtime']['status'] for k, r in self.screens.items()}
        self.assertEqual(5, sum(v == 'open' for v in status.values()))
        self.assertEqual(499, sum(v == 'not_attempted' for v in status.values()))
        open_rows = sorted(k for k, v in status.items() if v == 'open')
        for key in open_rows:
            self.assertTrue(Path(self.screens[key]['runtime']['evidence']).as_posix())
        self.assertEqual(
            'HMIApplications/Media/qml/MediaHMILib/MEDIA_0001SkinLogic.qml',
            next(k for k in open_rows if 'MEDIA_0001' in k))
        self.assertFalse(any('DRIVE_0001' in k for k in open_rows))
        carousel = next(k for k, r in self.screens.items()
                        if r['lane'] == 'hmi' and 'MenuPopup' in k)
        self.assertEqual('open', self.screens[carousel]['runtime']['status'])

    def test_nav_blocked_by_map_dataset(self):
        nav = [r for r in self.screens.values() if r['lane'] == 'nav']
        self.assertEqual(117, len(nav))
        self.assertEqual({'map_dataset'}, {r['gap'] for r in nav})
        self.assertTrue(all(r['blocker'] and 'MapMatchedPosition' in r['blocker']
                            for r in nav))

    def test_framebuffer_rows_are_streamless_apps(self):
        fb = [r for r in self.screens.values() if r['gap'] == 'framebuffer']
        self.assertEqual(109, len(fb))
        self.assertEqual({'RadioApp', 'AudioApp', 'ClimateApplication',
                          'CarPlayApplication', 'AAuto (Android Auto)',
                          'SwlUpdater', 'MirrorLinkApplication',
                          'SpeechApplication', 'SemApplication',
                          'WebBrowserApplication'},
                         {r['app'] for r in fb})
        self.assertTrue(all(r['app_stream'] is None for r in fb))

    def test_service_of_follows_lane(self):
        self.assertIn('NDS', next(r for r in self.screens.values()
                                  if r['lane'] == 'nav')['service'])
        self.assertIn('mms', next(r for r in self.screens.values()
                                  if r['lane'] == 'media')['service'])


class PriorityOrderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit = audit.build(audit.load_manifest())
        cls.rows = list(cls.audit['screens'].values())

    def test_order_is_total_and_stable(self):
        first = [r['qml'] for r in audit.priority_order(self.rows)]
        again = [r['qml'] for r in audit.priority_order(list(reversed(self.rows)))]
        self.assertEqual(first, again)
        self.assertEqual(len(self.rows), len(set(first)))
        self.assertEqual(sorted(r['qml'] for r in self.rows), sorted(first))

    def test_order_follows_gap_priority(self):
        rank = [audit.GAP_ORDER.index(r['gap'])
                for r in audit.priority_order(self.rows)]
        self.assertEqual(sorted(rank), rank)

    def test_show_first_rows_are_the_reachable_ones(self):
        order = audit.priority_order(self.rows)
        head = order[:len(audit.GAP_ORDER)]
        first_gap = audit.GAP_ORDER.index(head[0]['gap'])
        self.assertEqual(audit.GAP_ORDER[first_gap], 'framebuffer')
        # Reachable tile roots are the only rows with a committed frame and
        # come before every row that needs a new process or a map dataset.
        tail_gaps = {r['gap'] for r in order[ranks_tail(order, self.rows):]}
        self.assertNotIn('framebuffer', tail_gaps)

    def test_priority_classes_are_not_empty(self):
        seen = {r['gap'] for r in self.rows}
        # Every declared class except the reserved one must be represented,
        # otherwise the order is theoretical.
        self.assertEqual(set(audit.GAP_ORDER), seen)


def ranks_tail(order, rows):
    """Index of the first row whose gap is past the framebuffer block."""
    for i, row in enumerate(order):
        if audit.GAP_ORDER.index(row['gap']) > 0:
            return i
    return len(order)


class CommittedOutputTests(unittest.TestCase):
    def test_check_mode_is_clean(self):
        result = subprocess.run([sys.executable, str(ROOT / 'tools/screen_audit.py'),
                                 '--check'], capture_output=True, text=True)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn('audit in sync', result.stdout)

    def test_json_matches_builder(self):
        committed = json.loads(audit.AUDIT.read_text())
        built = audit.build(audit.load_manifest())
        self.assertEqual(built, committed)
        self.assertEqual(audit.dump_json(built), audit.AUDIT.read_text())

    def test_report_mentions_every_row(self):
        report = audit.REPORT.read_text()
        self.assertIn('0/485', report)
        self.assertIn('map_dataset', report)
        for name in ('MEDIA_0001SkinLogic.qml', 'NAVIGATION_0001SkinLogic.qml',
                     'SETTINGS_0003SkinLogic.qml', 'DRIVE_0001SkinLogic.qml',
                     'PHONE_0004SkinLogic.qml', 'INTERNET_0005SkinLogic.qml'):
            self.assertIn(name, report)

    def test_report_stamps_no_claims(self):
        report = audit.REPORT.read_text()
        self.assertIn('vehicle_tested=false', report)
        self.assertIn('No QEMU was started', report)

    def test_stale_output_fails_closed(self):
        import contextlib
        import io
        import tempfile

        def check(out, rep):
            with contextlib.redirect_stderr(io.StringIO()):
                return audit.main(['--out', str(out), '--report', str(rep), '--check'])

        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / 'audit.json'
            rep = Path(directory) / 'report.md'
            self.assertEqual(1, check(out, rep))        # missing
            self.assertEqual(0, audit.main(['--out', str(out), '--report', str(rep)]))
            self.assertEqual(0, check(out, rep))        # freshly written
            out.write_text('{}\n')
            self.assertEqual(1, check(out, rep))        # edited JSON
            self.assertEqual(0, audit.main(['--out', str(out), '--report', str(rep)]))
            rep.write_text(rep.read_text() + '\n')
            self.assertEqual(1, check(out, rep))        # edited report


if __name__ == '__main__':
    unittest.main()
