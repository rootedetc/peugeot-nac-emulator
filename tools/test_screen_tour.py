import os
from unittest.mock import patch
import copy
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import screen_tour_witness as tour
from build_screen_tour import MANIFEST, UI, build
from rt_viewer import Frame


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(MANIFEST.read_text())
        self.rows = self.manifest['screens']

    def test_manifest_and_firmware_inventory(self):
        tour.validate_manifest(self.manifest)
        self.assertEqual(485, self.manifest['skin_logic_total'])
        if UI.is_dir():
            # Reviewed rows are carried over by build(); the committed file
            # must be exactly what a rebuild produces from itself.
            self.assertEqual(self.manifest, build(UI, reviewed=self.manifest))

    def test_screen_lookup_fails_closed(self):
        names = [key for key in self.rows if Path(key).name == 'MEDIA_0001SkinLogic.qml']
        self.assertEqual(1, len(names))
        self.assertEqual(names[0], tour.match_screen(self.rows, 'MEDIA_0001SkinLogic.qml'))
        with self.assertRaisesRegex(ValueError, 'no screen matches'):
            tour.match_screen(self.rows, 'ABSENT_0001SkinLogic.qml')
        with self.assertRaisesRegex(ValueError, '2 screens match'):
            tour.match_screen({'a/X_1.qml': {}, 'b/X_1.qml': {}}, 'X_1.qml')

    def test_settings_route_enters_subpages_from_the_primary_panel(self):
        target = tour.match_screen(self.rows, 'SETTINGS_0014SkinLogic.qml')
        path = tour.route(self.manifest, target)
        self.assertEqual(['SETTINGS_0003SkinLogic.qml', 'SETTINGS_0006SkinLogic.qml',
                          'SETTINGS_0014SkinLogic.qml'],
                         [Path(row['qml']).name for row, _entry in path])
        # Every non-root hop is a real in-app requestShow, never a tile repeat.
        for _row, entry in path[1:]:
            self.assertEqual('click', entry['kind'])
            self.assertRegex(entry['action'], r'^requestShow\(prScreenID_')
            self.assertNotIn('tile(', entry['action'])

    def test_duplicate_tile_click_is_rejected(self):
        bad = copy.deepcopy(self.manifest)
        rows = bad['screens']
        root = rows[next(k for k in rows if k.endswith('SETTINGS_0003SkinLogic.qml'))]
        carousel = root['entries'][0]['parent']
        row = rows[next(k for k in rows if k.endswith('SETTINGS_0006SkinLogic.qml'))]
        row['parent'] = carousel
        row['entries'][0].update({
            'parent': carousel, 'kind': 'click', 'status': tour.CALIBRATED,
            'target': 'settings_tile_cell', 'target_type': 'tile',
            'xy': [568, 600], 'item_bounds': [0, 360, 427, 360],
            'action': 'tile(settings)'})
        with self.assertRaisesRegex(ValueError, 'duplicate tile entry'):
            tour.validate_manifest(bad)

    @unittest.skipUnless(UI.is_dir(), 'UI extraction not present')
    def test_reviewed_hops_exist_in_the_shipped_qml(self):
        self.assertEqual([], tour.qml_edge_problems(self.manifest, UI))
        broken = copy.deepcopy(self.manifest)
        rows = broken['screens']
        row = rows[next(k for k in rows if k.endswith('SETTINGS_0006SkinLogic.qml'))]
        row['entries'][0]['action'] = 'requestShow(prScreenID_Z9_9)'
        self.assertTrue(tour.qml_edge_problems(broken, UI))

    def test_unresolved_and_unproven_are_not_runnable(self):
        for kind in ('unresolved', 'click', 'service'):
            names = [key for key, row in self.rows.items()
                     if any(e['kind'] == kind for e in row['entries'])]
            self.assertTrue(names, kind)
            with self.assertRaises(ValueError):
                tour.route(self.manifest, names[0])

    def test_missing_parent_and_unsafe_coordinates(self):
        row = next(r for r in self.rows.values() if r['entries'][0]['kind'] == 'tile')
        bad = copy.deepcopy(self.manifest)
        bad['screens'][row['qml']]['entries'][0]['parent'] = 'absent.qml'
        with self.assertRaises(ValueError):
            tour.validate_manifest(bad)
        row['entries'][0]['xy'] = [120, 360]
        with self.assertRaises(ValueError):
            tour.validate_manifest(self.manifest)


class CaptureTests(unittest.TestCase):
    def setUp(self):
        self.row = {'qml': 'Media/MEDIA_0001SkinLogic.qml', 'stream': 'media'}
        self.frame = Frame(12, 1920, 720, b'\x10\x20\x30' * (1920 * 720))
        self.log = ('NAC_HMI_TRACE requestShow name=MEDIA_0001SkinLogic.qml id=0xab\n'
                    'NAC_TOUR_GL_FRAME seq=12\n')

    def check_frame(self, **kwargs):
        args = dict(row=self.row, frame=self.frame, previous=None, stream='media',
                    log=self.log, threshold=8000, queued=True)
        return tour.frame_error(**dict(args, **kwargs))

    def test_frame_identity_and_freshness(self):
        self.assertIsNone(self.check_frame())
        for args in (
            {'queued': False}, {'stream': 'hmi'}, {'frame': None}, {'log': 'NAC_TOUR_GL_FRAME seq=12'},
            {'previous': self.frame}, {'log': self.log.replace('seq=12', 'seq=11')},
            {'log': '\n'.join(reversed(self.log.splitlines()))},
            {'log': self.log.replace('MEDIA_0001', 'MEDIA_0006')},
            {'log': self.log + 'NAC_HMI_TRACE requestShow name=other.qml id=0xff\n'},
            {'log': self.log + 'NAC_RT_CAPTURE_SKIP\n'},
            {'frame': Frame(12, 1920, 720, bytes(1920 * 720 * 3))},
        ):
            with self.subTest(keys=tuple(args)):
                self.assertIsNotNone(self.check_frame(**args))

    def test_traverse_parent_then_child(self):
        child = dict(self.row, qml='Media/MEDIA_0093SkinLogic.qml')
        path = [(self.row, {'xy': [750, 270]}), (child, {'xy': [600, 380], 'status': tour.CALIBRATED, 'item_bounds': [270, 370, 30, 30]})]
        commands, clicks = [], []
        server = SimpleNamespace(focus='media', click_transform='subtract320',
                                 stream_frames={'media': self.frame})

        def click(s, x, y):
            self.assertIs(s, server)
            clicks.append((x, y))
            return True

        with tempfile.TemporaryDirectory() as directory:
            witness = tour.Tour(path, Path(directory), 8000, click, commands.append)
            witness.tile_click(None, True)
            self.assertFalse(witness.step(server, 0, ''))
            self.assertFalse(witness.step(server, 1, self.reply(witness, self.log)))
            self.assertEqual(1, len(witness.results))
            record = json.loads(
                (Path(directory) / tour.RUN_RECORD).read_text())
            self.assertEqual('no_claim', record['status'])
            self.assertEqual('captured', record['steps'][0]['status'])
            self.assertEqual('not_attempted', record['steps'][1]['status'])
            self.assertIn('sha256', record['steps'][0])
            self.assertFalse(witness.step(server, 2, ''))
            # One line count per source (combined HMI, then the tile log).
            self.assertFalse(witness.step(server, 3, self.reply(witness, '5\n100\n')))
            self.assertEqual([(600, 380)], clicks)

            server.stream_frames['media'] = Frame(13, 1920, 720, b'\x01\x02\x03' * (1920 * 720))
            self.assertFalse(witness.step(server, 4, ''))
            self.assertIn('tail -n +101 ', commands[-1])
            wrong = self.log.replace('seq=12', 'seq=13')
            self.assertFalse(witness.step(server, 5, self.reply(witness, wrong)))
            self.assertEqual(1, len(witness.results))

            self.assertFalse(witness.step(server, 6, ''))
            right = wrong.replace('MEDIA_0001', 'MEDIA_0093')
            self.assertTrue(witness.step(server, 7, self.reply(witness, right)))
            self.assertEqual([self.row['qml'], child['qml']], [r['screen'] for r in witness.results])
            self.assertTrue((Path(directory) / '02-MEDIA_0093SkinLogic/screen.png').is_file())

    def test_child_click_rejected_before_sending(self):
        for status, xy, transform in (
            ('unproven', [600, 380], 'subtract320'),
            (tour.CALIBRATED, [620, 380], 'subtract320'),
            (tour.CALIBRATED, [600, 400], 'subtract320'),
            (tour.CALIBRATED, [600, 380], 'none'),
        ):
            with self.subTest(status=status, xy=xy, transform=transform):
                entry = {'status': status, 'xy': xy, 'item_bounds': [270, 370, 30, 30]}
                server = SimpleNamespace(focus='media', click_transform=transform,
                                         stream_frames={'media': self.frame})
                calls = []
                with tempfile.TemporaryDirectory() as directory:
                    witness = tour.Tour([(self.row, entry)], Path(directory), 8000,
                                        lambda *args: calls.append(args), calls.append)
                    witness.phase = 'baseline'
                    self.assertTrue(witness.step(server, 0, ''))
                    self.assertIn('click', witness.error)
                    self.assertEqual([], calls)
                    record = json.loads(
                        (Path(directory) / tour.RUN_RECORD).read_text())
                    self.assertEqual('no_claim', record['status'])
                    self.assertEqual('attempted', record['steps'][0]['status'])

    @staticmethod
    def reply(witness, log):
        token = f'TOUR_LOG_{witness.request}'
        return f'{token}\n{log}{token}_END\n'

    @patch.dict(os.environ, {'NAC_RT_SETTINGS_TOUR': '1'})
    def test_settings_selects_profile_once_before_repolling_primary(self):
        row = {'qml': 'Settings/SETTINGS_0003SkinLogic.qml', 'stream': 'settings'}
        server = SimpleNamespace(focus='settings', stream_frames={'settings': self.frame})
        clicks = []
        log = self.log.replace('MEDIA_0001', 'SETTINGS_0003')
        with tempfile.TemporaryDirectory() as directory:
            witness = tour.Tour([(row, {})], Path(directory), 8000,
                                lambda _, x, y: clicks.append((x, y)) or True, lambda _: None)
            witness.tile_click(None, True)
            self.assertFalse(witness.step(server, 0, ''))
            self.assertFalse(witness.step(server, 1, self.reply(witness, log)))
            self.assertFalse(witness.step(server, 2, ''))
            self.assertIsNone(witness.request)
            self.assertEqual([], witness.results)
            server.stream_frames['settings'] = Frame(13, 1920, 720, self.frame.pixels)
            self.assertFalse(witness.step(server, 3, ''))
            self.assertTrue(witness.step(server, 4, self.reply(witness, log.replace('12', '13'))))
            self.assertEqual([(720, 670)], clicks)
            proof = witness.results[0]['pixel_proof']
            self.assertEqual('settings-raw-left', proof['layout'])
            self.assertEqual(13, proof['sequence'])

    def test_ppm_tamper(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'screen.ppm'
            path.write_bytes(self.frame.ppm())
            digest = tour.frame_sha(self.frame)
            self.assertTrue(tour.ppm_matches(path, digest, 8000))
            path.write_bytes(Frame(12, 1920, 720, b'\x01\x02\x03' * (1920 * 720)).ppm())
            self.assertFalse(tour.ppm_matches(path, digest, 8000))

    def test_summary_requires_guest_observed_home(self):
        path = [(self.row, {'xy': [568, 120]})]

        def summary(**detail):
            return {'pass': True, 'drawn_page': False,
                    'screen_tour': {'captured': [{'screen': self.row['qml']}],
                                    'error': None},
                    'detail': {'media': dict({'home': True, 'home_queued': True,
                                              'home_proof': 'guest-hmi-carousel-show'},
                                             **detail)}}

        self.assertEqual((True, None), tour.summary_verdict(summary(), path))
        self.assertTrue(tour.summary_verdict(summary(home_proof='guest-marker'), path)[0])
        for bad in ({'home_proof': 'host-focus-only (rejected)'},
                    {'home_proof': 'none'}, {'home': False}, {'home_queued': False}):
            with self.subTest(**bad):
                self.assertFalse(tour.summary_verdict(summary(**bad), path)[0])
        for key, value in (('pass', False), ('drawn_page', True)):
            broken = summary()
            broken[key] = value
            self.assertFalse(tour.summary_verdict(broken, path)[0])
        broken = summary()
        broken['screen_tour']['captured'] = []
        self.assertFalse(tour.summary_verdict(broken, path)[0])
        broken = summary()
        broken['screen_tour']['error'] = 'timeout-tour'
        self.assertFalse(tour.summary_verdict(broken, path)[0])


class TourPollerTests(unittest.TestCase):
    """The TOUR_LOG round trip: sources, token lifetime, labelled timeouts.

    Locks the 2026-12-09 L5 (B22) defects: the poller read one log source and
    re-issued a fresh token every 2 s, so no emitted block ever matched, and
    the deadline reported a generic reason with no timeout fact.
    """

    def setUp(self):
        self.row = {'qml': 'Media/MEDIA_0001SkinLogic.qml', 'stream': 'media'}
        self.frame = Frame(12, 1920, 720, b'\x10\x20\x30' * (1920 * 720))
        self.server = SimpleNamespace(focus='media', click_transform='subtract320',
                                     stream_frames={'media': self.frame})
        self.commands = []

    def tour(self, entry=None, directory=None):
        path = [(self.row, entry or {'xy': [750, 270]})]
        return tour.Tour(path, Path(directory), 8000,
                         lambda *args: True, self.commands.append)

    def test_log_sources_read_combined_hmi_then_tile(self):
        self.assertEqual(['/tmp/nac-combined-hmi.log',
                          '/tmp/nac-tile-apps/settings.log'],
                         tour.tour_log_sources('settings'))
        # No tile stream: the combined HMI log is the one source, never empty.
        self.assertEqual(['/tmp/nac-combined-hmi.log'],
                         tour.tour_log_sources('hmi'))

    def test_log_window_keeps_one_baseline_per_source(self):
        command = tour.log_window(['/tmp/a.log', '/tmp/b.log'], [5, 101])
        self.assertIn('tail -n +5 /tmp/a.log', command)
        self.assertIn('tail -n +101 /tmp/b.log', command)
        self.assertIn('grep -aE', command)

    def test_token_is_not_reissued_while_outstanding(self):
        with tempfile.TemporaryDirectory() as directory:
            witness = self.tour(directory=directory)
            self.assertIsNone(witness.poll_log(0, '', 'wc -l < /tmp/a.log'))
            token = witness.request
            self.assertEqual(1, len(self.commands))
            for now in (1, 2, 7):  # inside the default 8 s timeout
                self.assertIsNone(witness.poll_log(now, '', 'wc -l < /tmp/a.log'))
                self.assertEqual(token, witness.request)
            self.assertEqual(1, len(self.commands))

    def test_timeout_is_recorded_then_reissued(self):
        with tempfile.TemporaryDirectory() as directory:
            witness = self.tour(directory=directory)
            witness.request_timeout = 2
            witness.poll_log(0, '', 'cmd')
            old = witness.request
            witness.poll_log(1, '', 'cmd')
            self.assertEqual(old, witness.request)
            self.assertEqual(1, len(self.commands))
            witness.poll_log(3, '', 'cmd')
            self.assertNotEqual(old, witness.request)
            self.assertEqual(2, len(self.commands))
            self.assertEqual(old, witness.log_timeouts[0]['token'])
            self.assertIn('tour log timeout', witness.log_error)

    def test_late_block_for_superseded_token_is_not_used(self):
        with tempfile.TemporaryDirectory() as directory:
            witness = self.tour(directory=directory)
            witness.request_timeout = 2
            witness.poll_log(0, '', 'cmd')
            first = witness.request
            witness.poll_log(3, '', 'cmd')   # recorded timeout, new token
            current = witness.request
            late = f'TOUR_LOG_{first}\nstale body\nTOUR_LOG_{first}_END\n'
            self.assertIsNone(witness.poll_log(4, late, 'cmd'))
            self.assertEqual(current, witness.request)

    def test_empty_block_is_a_named_no_claim_never_a_pass(self):
        # The recorded L5 shape: the polled window carries no markers, so the
        # block comes back empty. That must stay an attempted no-claim with the
        # exact reason, not advance the step.
        with tempfile.TemporaryDirectory() as directory:
            witness = self.tour(directory=directory)
            witness.tile_click(None, True)
            self.assertFalse(witness.step(self.server, 0, ''))
            self.assertFalse(witness.step(self.server, 1, self.reply(witness, '')))
            self.assertEqual('no current guest requestShow for exact QML filename',
                             witness.last_error)
            record = json.loads((Path(directory) / tour.RUN_RECORD).read_text())
            self.assertEqual('attempted', record['steps'][0]['status'])
            self.assertEqual([], witness.results)

    def test_deadline_reports_the_recorded_timeout(self):
        with tempfile.TemporaryDirectory() as directory:
            witness = self.tour(directory=directory)
            self.assertFalse(witness.step(self.server, 0, ''))
            self.assertFalse(witness.step(self.server, 9, ''))  # 8 s timeout
            self.assertTrue(witness.step(self.server, 26, ''))  # 25 s deadline
            self.assertIn('tour log timeout', witness.error)
            record = json.loads((Path(directory) / tour.RUN_RECORD).read_text())
            self.assertEqual('not_attempted', record['steps'][0]['status'])
            self.assertIn('not attempted: tour log timeout',
                          record['steps'][0]['reason'])
            self.assertEqual(1, len(record['steps'][0]['log_timeouts']))

    def test_baseline_requires_a_count_from_every_source(self):
        entry = {'status': tour.CALIBRATED, 'xy': [600, 380],
                 'item_bounds': [270, 370, 30, 30]}
        with tempfile.TemporaryDirectory() as directory:
            witness = self.tour(entry=entry, directory=directory)
            witness.phase = 'baseline'
            self.assertFalse(witness.step(self.server, 0, ''))
            # Two sources, one count: fail closed instead of sharing an offset.
            self.assertTrue(witness.step(
                self.server, 1, self.reply(witness, '100\n')))
            self.assertEqual('missing guest log baseline or parent frame',
                             witness.error)

    @staticmethod
    def reply(witness, log):
        token = f'TOUR_LOG_{witness.request}'
        return f'{token}\n{log}{token}_END\n'


class RunRecordTests(unittest.TestCase):
    """The machine-readable attempt record is explicit about every step."""

    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST.read_text())
        cls.qml = tour.match_screen(cls.manifest['screens'],
                                    'MEDIA_0001SkinLogic.qml')
        cls.path = tour.route(cls.manifest, cls.qml)

    def record(self, status='captured'):
        return {'schema_version': 1, 'kind': 'screen-tour-run',
                'route': [self.qml], 'target': self.qml,
                'steps': [{'qml': self.qml, 'status': status,
                           'reason': None if status == 'captured' else 'no frame'}],
                'reason': 'awaiting host verdict',
                'vehicle_tested': False, 'installable': False}

    def summary(self, **detail):
        return {'pass': True, 'drawn_page': False,
                'screen_tour': {'captured': [{'screen': self.qml}],
                                'error': None},
                'detail': {'media': dict({'home': True, 'home_queued': True,
                                          'home_proof': 'guest-hmi-carousel-show'},
                                         **detail)}}

    def final(self, *, summary=True, code=0, record='default'):
        value = self.record() if record == 'default' else record
        return tour.finalize_run_record(
            value, self.manifest, self.path, self.summary() if summary else None,
            code)

    def test_verified_requires_every_step_and_summary(self):
        good = self.final()
        self.assertEqual('verified', good['status'])
        self.assertIsNone(good['reason'])
        self.assertEqual(self.qml, good['target'])
        self.assertEqual([self.qml], good['route'])
        self.assertEqual(tour.manifest_fingerprint(self.manifest),
                         good['manifest_sha256'])

    def test_no_claim_cases_stay_explicit(self):
        for result in (self.final(code=1), self.final(summary=False),
                       self.final(record=self.record('attempted')),
                       tour.finalize_run_record(None, self.manifest, self.path,
                                                self.summary(), 0)):
            with self.subTest(status=result['status']):
                self.assertEqual('no_claim', result['status'])
                self.assertTrue(result['reason'])
                self.assertEqual([self.qml],
                                 [step['qml'] for step in result['steps']])

    def test_failed_summary_is_no_claim(self):
        bad = self.summary(home_proof='host-focus-only (rejected)')
        result = tour.finalize_run_record(
            self.record(), self.manifest, self.path, bad, 0)
        self.assertEqual('no_claim', result['status'])
        self.assertEqual({'ok': False, 'reason': 'media: HOME not observed by the guest'},
                         result['summary_verdict'])

    def test_missing_child_record_is_all_unattempted(self):
        result = tour.finalize_run_record(None, self.manifest, self.path,
                                          self.summary(), 1)
        self.assertEqual('no_claim', result['status'])
        self.assertEqual(['not_attempted'],
                         [step['status'] for step in result['steps']])
        self.assertIn('no step evidence', result['steps'][0]['reason'])

    def test_log_sources_are_carried_to_the_final_record(self):
        record = dict(self.record(), log_sources=['/tmp/nac-combined-hmi.log'])
        result = tour.finalize_run_record(record, self.manifest, self.path,
                                          self.summary(), 0)
        self.assertEqual(['/tmp/nac-combined-hmi.log'], result['log_sources'])
        # A record that named no sources never invents one.
        self.assertNotIn('log_sources', self.final())

    def test_final_evidence_follows_labelled_boot_retry(self):
        with tempfile.TemporaryDirectory() as directory:
            ev = Path(directory) / 'screen-tour'
            ev.mkdir()
            self.assertEqual(ev, tour.final_evidence_dir(ev))
            retry = Path(directory) / 'screen-tour-attempt2'
            retry.mkdir()
            self.assertEqual(ev, tour.final_evidence_dir(ev))  # empty retry
            (retry / 'summary.json').write_text('{}\n')
            self.assertEqual(retry, tour.final_evidence_dir(ev))


if __name__ == '__main__':
    unittest.main()
