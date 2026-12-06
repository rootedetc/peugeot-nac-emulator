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
            # A same-frame baseline is only a failure for a LATER step: the
            # first step of a tile route starts from its own open frame.
            {'previous': self.frame, 'previous_step': True},
            {'log': self.log.replace('seq=12', 'seq=11')},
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
            self.assertFalse(witness.step(server, 2, ''))
            self.assertFalse(witness.step(server, 3, self.reply(witness, '100\n')))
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
                witness = tour.Tour([(self.row, entry)], Path('.'), 8000,
                                    lambda *args: calls.append(args), calls.append)
                witness.phase = 'baseline'
                self.assertTrue(witness.step(server, 0, ''))
                self.assertIn('click', witness.error)
                self.assertEqual([], calls)

    @staticmethod
    def reply(witness, log):
        token = f'TOUR_LOG_{witness.request}'
        return f'{token}\n{log}{token}_END\n'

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

    def test_tile_root_step_is_capture_only(self):
        """A tile route's root is delivered by six_tile's own tile click.

        The tour must not press the carousel coordinate a second time into the
        running app; its proof is the app's own open-stage show + frame, read
        from the app log's first line.
        """
        entry = {'status': tour.READY, 'kind': 'tile', 'xy': [568, 120],
                 'target': 'media', 'action': 'sltOpenMediaScreen()',
                 'placement': 'primary'}
        path = [(self.row, entry)]
        clicks, commands = [], []
        server = SimpleNamespace(focus='media', click_transform='subtract320',
                                 stream_frames={'media': self.frame})
        with tempfile.TemporaryDirectory() as directory:
            witness = tour.Tour(path, Path(directory), 8000,
                                lambda *a: clicks.append(a) or True,
                                commands.append)
            witness.tile_click(None, True)
            # Initial capture phase: no click is sent, the whole app log is the
            # window (the open-stage show is at its top).
            self.assertFalse(witness.step(server, 0, ''))
            self.assertTrue(witness.step(server, 1, self.reply(witness, self.log)))
            self.assertEqual([], clicks)
            self.assertEqual(1, len(witness.results))
            self.assertEqual('tile-entry', witness.results[0]['placement'])
            self.assertTrue(witness.results[0]['naci_queued'])
            self.assertIn('tail -n +1 ', commands[-1])
            step_log = (Path(directory) / '01-MEDIA_0001SkinLogic' / 'guest.log')
            self.assertTrue(step_log.read_text().startswith(tour.STEP_MARK))
            self.assertEqual(1, len(witness.step_tokens))

    def test_tile_root_step_without_the_tile_ack_fails_closed(self):
        entry = {'status': tour.READY, 'kind': 'tile', 'xy': [568, 120],
                 'target': 'media', 'action': 'sltOpenMediaScreen()'}
        server = SimpleNamespace(focus='media', click_transform='subtract320',
                                 stream_frames={'media': self.frame})
        with tempfile.TemporaryDirectory() as directory:
            witness = tour.Tour([(self.row, entry)], Path(directory), 8000,
                                lambda *a: True, lambda c: None)
            witness.tile_click(None, False)
            self.assertFalse(witness.step(server, 0, ''))
            self.assertEqual([], witness.results)


class ChildEnvTests(unittest.TestCase):
    """The tour must not pin the slot's ports before the gate assigns one."""

    PATH = [({'qml': 'Media/MEDIA_0001SkinLogic.qml', 'stream': 'media'}, {})]

    def test_slot_is_resolved_by_the_child_not_here(self):
        env = tour.child_env(self.PATH, Path('/tmp/ev'), base={'NAC_QEMU_SLOT_PREF': '2'})
        for key in ('SIX_PORTS', 'SIX_PORT_NAMES', 'NAC_TILE_PORT_BASE',
                    'NAC_RT_HMI_PORT', 'NAC_RT_APP_PORT_BASE'):
            self.assertNotIn(key, env)
        self.assertEqual('media', env['SIX_TILES'])
        self.assertEqual('/tmp/ev/route.json', env['SIX_SCREEN_TOUR'])
        # A tour step's click must be the declared one, never a retry re-click.
        self.assertEqual('0', env['SIX_TILE_RETRIES'])
        self.assertEqual('1', env['NAC_RT_TRACE_HMI'])

    def test_an_explicit_caller_override_is_forwarded(self):
        base = {'SIX_PORTS': '5655-5661', 'SIX_PORT_NAMES': '5655=hmi'}
        env = tour.child_env(self.PATH, Path('/tmp/ev'), base=base)
        self.assertEqual('5655-5661', env['SIX_PORTS'])
        self.assertEqual('5655=hmi', env['SIX_PORT_NAMES'])


class FinalEvidenceTests(unittest.TestCase):
    """A B8 retry's evidence directory is the one that decides the run."""

    def test_last_attempt_with_a_summary_wins(self):
        with tempfile.TemporaryDirectory() as root:
            ev = Path(root) / 'run1'
            ev.mkdir()
            (Path(root) / 'run1-attempt2').mkdir()
            (Path(root) / 'run1-attempt3').mkdir()
            (ev / 'summary.json').write_text('{"tag": "no-master"}')
            (Path(root) / 'run1-attempt2' / 'summary.json').write_text('{}')
            self.assertEqual(Path(root) / 'run1-attempt2', tour.final_evidence(ev))
            (Path(root) / 'run1-attempt3' / 'summary.json').write_text('{}')
            self.assertEqual(Path(root) / 'run1-attempt3', tour.final_evidence(ev))

    def test_no_attempt_falls_back_to_the_requested_dir(self):
        with tempfile.TemporaryDirectory() as root:
            ev = Path(root) / 'run1'
            ev.mkdir()
            self.assertEqual(ev, tour.final_evidence(ev))


class HomeAccessibilityTests(unittest.TestCase):
    """The run must carry its own HOME verdict, or name the exact blocker."""

    MEDIA = {'qml': 'HMIApplications/Media/qml/MediaHMILib/MEDIA_0001SkinLogic.qml',
             'stream': 'media'}
    SETTINGS = {'qml': 'HMIApplications/Settings/qml/SettingsHMILib/SETTINGS_0014SkinLogic.qml',
                'stream': 'settings'}
    BLOCKED = ('NAC_HOME_TRACE trigger_filters self=0x1 cmd=36 flag=0 real=1\n'
               'NAC_HOME_TRACE filter_ret cmd=36 flag=0 ret=0\n')
    STOPPED = "\n".join(line for _, line in tour.HOME_LADDER[:7])
    DISPATCHED = "\n".join(line for _, line in tour.HOME_LADDER)

    def check(self, tokens, count, console, path=None):
        return tour.home_accessibility(tokens, count,
                                       path=path or [(self.MEDIA, {})], console=console)

    def test_blocked_home_still_accepts_a_tile_entry(self):
        verdict = self.check([{'screen': self.MEDIA['qml']}], 1, self.BLOCKED)
        self.assertFalse(verdict['home_dispatch'])
        self.assertEqual('filter_ret', verdict['home_stop'])
        self.assertTrue(verdict['accepted'])
        self.assertIn('stops before the carousel command at filter_ret',
                      verdict['home_blocker'])

    def test_missing_capture_is_a_blocker(self):
        verdict = self.check([{'screen': self.MEDIA['qml']}], None, self.STOPPED)
        self.assertEqual('no carousel show count: HOME command was never counted',
                         verdict['home_blocker'])

    def test_in_app_route_needs_the_carousel_return(self):
        tokens = [{'screen': self.MEDIA['qml'], 'home_baseline_after': None},
                  {'screen': self.SETTINGS['qml'], 'home_baseline_after': None}]
        verdict = self.check(tokens, 1, self.DISPATCHED, path=[(self.MEDIA, {})])
        self.assertTrue(verdict['home_dispatch'])
        self.assertFalse(verdict['accepted'])
        self.assertIn('SETTINGS_0014SkinLogic.qml: captured before the carousel',
                      verdict['home_blocker'])

    def test_dispatch_shows_the_screen_after_the_return(self):
        tokens = [{'screen': self.MEDIA['qml'], 'home_baseline_after': 1},
                  {'screen': self.SETTINGS['qml'], 'home_baseline_after': 2}]
        verdict = self.check(tokens, 3, self.DISPATCHED, path=[(self.MEDIA, {})])
        self.assertTrue(verdict['home_dispatch'] and verdict['accepted'])
        self.assertIsNone(verdict['home_blocker'])
        # A carousel show that does NOT move off the step's own baseline is
        # still no proof for that step.
        verdict = self.check(tokens, 2, self.DISPATCHED, path=[(self.MEDIA, {})])
        self.assertFalse(verdict['accepted'])

    def test_stop_markers_are_named_verbatim(self):
        verdict = self.check([{'screen': self.MEDIA['qml']}], 0,
                             self.STOPPED + 'HKs disabled because of event guard\n')
        self.assertEqual('HOME blocked: HKs disabled because of event guard',
                         verdict['home_blocker'])
        self.assertFalse(verdict['home_dispatch'])

    def test_empty_ladder_claims_nothing(self):
        verdict = self.check([{'screen': self.MEDIA['qml']}], 0, '')
        self.assertFalse(verdict['home_dispatch'])
        self.assertIsNone(verdict['home_stop'])
        self.assertIn('stops before the carousel command at broker_entry',
                      verdict['home_blocker'])


if __name__ == '__main__':
    unittest.main()
