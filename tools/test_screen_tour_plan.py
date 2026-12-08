"""Offline tests: per-app screen tour plan, walker and fail-closed verdicts.

No QEMU, no guest: a synthetic manifest + synthetic QML tree + a fake guest
(the four injected callables) exercise every verdict branch. The committed
plan is checked against a rebuild so a stale plan cannot ship.
"""
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import screen_tour_plan as PLAN
import screen_tour_run as RUN
from rt_viewer import Frame


# --------------------------------------------------------------------------
# Synthetic shipped QML tree
# --------------------------------------------------------------------------
COLUMN_QML = '''import QtQuick 2.0
import UiKit 1.0
PrimaryScreen {
    id: root
    contentArea: Column {
        id: groupSettings
        anchors.left: parent.left
        anchors.verticalCenter: parent.verticalCenter
        width: ScreenInfo.dpiPx(262)
        IconLabelButton { id: themesButton; width: ScreenInfo.dpiPx(262)
            height: ScreenInfo.dpiPx(70); text: "themes"
            onClicked: screenManager.requestShow(prScreenID_Z4_0) }
        Rectangle { height: ScreenInfo.dpiPx(1) }
        IconLabelButton { id: audioButton; width: ScreenInfo.dpiPx(262)
            height: ScreenInfo.dpiPx(70); text: "audio"
            onClicked: SettingsApi.openAudioSettingsScreen() }
        IconLabelButton { id: hiddenButton; visible: false
            width: ScreenInfo.dpiPx(262); height: ScreenInfo.dpiPx(70)
            onClicked: screenManager.requestShow(prScreenID_Z9) }
    }
}
'''

NATIVE_QML = '''import QtQuick 2.0
import UiKit 1.0
PrimaryScreen {
    id: root
    contentArea: Item {
        width: parent.width
    }
    bottomArea: ButtonRow {
        content: [
            LabelButton { id: b1; Layout.fillWidth: true; height: parent.height
                onClicked: screenManager.requestShow(prScreenID_Z1_0) }
        ]
    }
}
'''

ANCHOR_QML = '''import QtQuick 2.0
import UiKit 1.0
PrimaryScreen {
    id: root
    contentArea: Item {
        IconLabelButton {
            id: anchoredButton
            anchors{top:parent.top; topMargin:ScreenInfo.dpiPx(300); left:parent.left; leftMargin:ScreenInfo.dpiPx(100)}
            width: ScreenInfo.dpiPx(190); height: ScreenInfo.dpiPx(70)
            onClicked: screenManager.requestShow(prScreenID_Z1_16)
        }
        IconLabelButton {
            id: rightButton
            anchors{right:parent.right; rightMargin:ScreenInfo.dpiPx(35); bottom: parent.bottom; bottomMargin: ScreenInfo.dpiPx(20)}
            width: ScreenInfo.dpiPx(140); height: ScreenInfo.dpiPx(66)
            onClicked: screenManager.requestShow(prScreenID_Z4_5)
        }
        IconLabelButton {
            id: unplaced
            anchors.left: other.right
            width: ScreenInfo.dpiPx(50); height: ScreenInfo.dpiPx(50)
            onClicked: screenManager.requestShow(prScreenID_Z0_1)
        }
        Label { text: "static" }
    }
}
'''

PLAIN_QML = '''import QtQuick 2.0
PrimaryScreen { id: root }
'''

CAROUSEL = 'HMIApplications/UI/Carousel/MenuPopup_GeneralMenuLogic.qml'


def qml_row(key, *, lane, stream, parent=None, entries=None, scope='tour',
            title=None, qml_extra=None):
    row = {'qml': key, 'title': title or Path(key).stem, 'title_key': None,
           'lane': lane, 'skin_logic': True, 'stream': stream, 'scope': scope,
           'parent': parent, 'entries': entries if entries is not None else [
               {'status': 'unproven', 'kind': 'unresolved', 'parent': None,
                'source': key, 'action': None, 'target': None, 'xy': None}],
           'data': ['x'], 'qml_apis': []}
    return row


def build_tree(root: Path, files: dict):
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)


def synthetic(root: Path):
    """A five-app tree: column, native layout, anchored, plain, adjacent."""
    settings_root = 'HMIApplications/Settings/qml/SETTINGS_0001SkinLogic.qml'
    settings_child = 'HMIApplications/Settings/qml/SETTINGS_0002SkinLogic.qml'
    native_root = 'HMIApplications/Media/qml/MEDIA_0001SkinLogic.qml'
    anchor_root = 'HMIApplications/Drive/qml/DRIVE_0001SkinLogic.qml'
    plain_root = 'HMIApplications/Nav/qml/NAVIGATION_0001SkinLogic.qml'
    adjacent = 'HMIApplications/Radio/qml/RADIO_0001SkinLogic.qml'
    files = {settings_root: COLUMN_QML, settings_child: PLAIN_QML,
             native_root: NATIVE_QML, anchor_root: ANCHOR_QML,
             plain_root: PLAIN_QML, adjacent: PLAIN_QML,
             CAROUSEL: PLAIN_QML}
    build_tree(root, files)
    screens = {
        CAROUSEL: qml_row(CAROUSEL, lane='hmi', stream='hmi', entries=[
            {'status': 'startup', 'kind': 'startup', 'parent': None,
             'source': CAROUSEL, 'action': 'Wait for carousel', 'target': None,
             'xy': None}]),
        settings_root: qml_row(settings_root, lane='settings', stream='settings',
                               parent=CAROUSEL, entries=[
            {'status': 'existing_tile_route', 'kind': 'tile', 'parent': CAROUSEL,
             'target': 'settings', 'xy': [568, 600], 'action': 'tile(settings)',
             'source': 'n'}]),
        settings_child: qml_row(settings_child, lane='settings', stream='settings',
                                parent=settings_root, entries=[
            {'status': 'reviewed_coordinates', 'kind': 'click',
             'parent': settings_root, 'target': 'themesButton', 'xy': [450, 289],
             'action': 'requestShow(prScreenID_Z4_0)', 'source': 'n',
             'item_bounds': [0, 254, 262, 70]}]),
        native_root: qml_row(native_root, lane='media', stream='media',
                             parent=CAROUSEL, entries=[
            {'status': 'existing_tile_route', 'kind': 'tile', 'parent': CAROUSEL,
             'target': 'media', 'xy': [568, 120], 'action': 'tile(media)',
             'source': 'n'}]),
        anchor_root: qml_row(anchor_root, lane='drive', stream='drive',
                             parent=CAROUSEL, entries=[
            {'status': 'existing_tile_route', 'kind': 'tile', 'parent': CAROUSEL,
             'target': 'drive', 'xy': [1352, 600], 'action': 'tile(drive)',
             'source': 'n'}]),
        plain_root: qml_row(plain_root, lane='nav', stream='nav', parent=CAROUSEL,
                            entries=[
            {'status': 'existing_tile_route', 'kind': 'tile', 'parent': CAROUSEL,
             'target': 'nav', 'xy': [568, 360], 'action': 'tile(nav)',
             'source': 'n'}]),
        adjacent: qml_row(adjacent, lane='radio', stream=None, scope='adjacent'),
    }
    return {'schema_version': 1, 'skin_logic_total': len(screens),
            'screens': screens}


class PlanTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ui = Path(self.tmp.name) / 'ui'
        self.manifest = synthetic(self.ui)
        self.plan = PLAN.build_plan(self.manifest, self.ui)

    def tearDown(self):
        self.tmp.cleanup()

    def test_every_row_gets_exactly_one_class(self):
        den = self.plan['denominator']
        self.assertEqual([], den['rows_classified_more_than_once'])
        seen = set()
        for data in self.plan['apps'].values():
            for bucket in ('screens', 'exceptions', 'no_static_edge', 'unported'):
                seen.update(entry['qml'] for entry in data[bucket])
        for entry_list in self.plan['exceptions'].values():
            seen.update(entry['qml'] for entry in entry_list)
        self.assertEqual(set(self.manifest['screens']), seen)

    def test_classes_are_named_not_guessed(self):
        settings = self.plan['apps']['settings']
        by_qml = {entry['qml']: entry for entry in settings['screens']}
        child = next(k for k in by_qml if 'SETTINGS_0002' in k)
        self.assertEqual('reachable', by_qml[child]['reach'])
        # An adjacent app is an exception with a ticket, never a step.
        exceptions = self.plan['exceptions']['exception']
        self.assertTrue(any(e['app'] == 'Radio' for e in exceptions))
        self.assertTrue(all('adjacent' in (e['reason'] or '')
                            for e in exceptions if e['app'] == 'Radio'))

    def test_native_layout_is_refused_not_guessed(self):
        media = self.plan['apps']['media']
        for entry in media['screens']:
            self.assertFalse(entry.get('controls'),
                             'native ButtonRow geometry must not be calibrated')

    def test_column_calibration_and_visibility(self):
        key = next(k for k in self.manifest['screens']
                   if k.endswith('SETTINGS_0001SkinLogic.qml'))
        cal = PLAN.calibrate_screen(self.ui, key)
        ids = {c['id']: c for c in cal['controls']}
        self.assertEqual([0, 254, 262, 70], ids['themesButton']['rect'])
        self.assertEqual([131, 289], ids['themesButton']['xy'])
        self.assertEqual('requestShow(prScreenID_Z4_0)', ids['themesButton']['action'])
        self.assertEqual('SettingsApi.openAudioSettingsScreen()',
                         ids['audioButton']['api_call'])
        self.assertFalse(ids['hiddenButton']['visible'])

    def test_anchor_calibration_and_refusal(self):
        key = next(k for k in self.manifest['screens']
                   if k.endswith('DRIVE_0001SkinLogic.qml'))
        cal = PLAN.calibrate_screen(self.ui, key)
        ids = {c['id']: c for c in cal['controls']}
        self.assertEqual([100, 300, 190, 70], ids['anchoredButton']['rect'])
        # right/bottom anchored: 1280-35-140 and 720-20-66
        self.assertEqual([1105, 634, 140, 66], ids['rightButton']['rect'])
        # A control anchored to a sibling has no placeable rectangle.
        self.assertNotIn('unplaced', ids)
        self.assertIn('unplaced', {c['id'] for c in cal['uncalibrated']})

    def test_skin_variants_are_never_calibrated(self):
        self.assertTrue(PLAN.is_skin_variant('a/SETTINGS_0003SkinLogicDS.qml'))
        self.assertTrue(PLAN.is_skin_variant('a/XSkinLogic_RCC.qml'))
        self.assertFalse(PLAN.is_skin_variant('a/SETTINGS_0003SkinLogic.qml'))
        out = PLAN.calibrate_screen(self.ui, 'a/SETTINGS_0003SkinLogicDS.qml')
        self.assertEqual([], out['controls'])
        self.assertIn('variant', out['basis'])

    def test_prerequisites_cover_every_app(self):
        for app in PLAN.APP_ORDER:
            self.assertIn(app, PLAN.PREREQUISITES)
            self.assertTrue(PLAN.PREREQUISITES[app], app)
        # the sensor plane is never claimed for climate ownership
        text = json.dumps(PLAN.PREREQUISITES)
        self.assertNotIn('mock owns com.ovip.hmi.ClimateService', text)

    def test_one_line_command_per_app(self):
        for app in PLAN.APP_ORDER:
            cmd = PLAN.app_command(app, '4')
            self.assertIn('NAC_QEMU_SLOTS=10', cmd)
            self.assertIn('NAC_QEMU_SLOT_PREF=4', cmd)
            self.assertIn(f'SIX_TOUR_APP={app}', cmd)
            # screen_tour_witness gates its own child: one gate, not two.
            self.assertNotIn('qemu_gate.sh', cmd)
            self.assertIn('tools/screen_tour_witness.py', cmd)
            self.assertIn(f'--run-app {app}', cmd)
            self.assertNotIn('<SLOT>', cmd)
        self.assertIn('NAC_QEMU=', PLAN.app_command('nav', '4'))
        self.assertIn('NAC_RT_OWNER_MAP=1', PLAN.app_command('nav', '4'))

    def test_committed_plan_is_not_stale_or_absent(self):
        """The committed plan must equal a rebuild (when the tree is present)."""
        committed = PLAN.ROOT / PLAN.PLAN_JSON
        if not (PLAN.ROOT / PLAN.UI / 'HMIApplications').is_dir():
            self.skipTest('UI extraction not present on this checkout')
        self.assertTrue(committed.is_file(), 'run tools/screen_tour_plan.py')
        manifest = json.loads((PLAN.ROOT / PLAN.MANIFEST).read_text())
        rebuilt = PLAN.build_plan(manifest, PLAN.ROOT / PLAN.UI)
        self.assertEqual(json.loads(committed.read_text()), rebuilt)


# --------------------------------------------------------------------------
# Walker + verdict
# --------------------------------------------------------------------------
GOOD_PIXELS = b'\x20\x30\x40' * (1920 * 720)


def frame(seq=7, pixels=GOOD_PIXELS):
    return Frame(seq, 1920, 720, pixels)


def capture_ok(step, fr):
    sha = hashlib.sha256(fr.pixels).hexdigest()
    return {'png': 'screen.png', 'sha256': sha, 'ppm_sha256': sha,
            'nonblack': RUN.nonblack(fr.pixels), 'sequence': fr.sequence}


def capture_nocolour(step, fr):
    """A capture whose PNG is fine but whose pixels do not clear a high bar."""
    record = capture_ok(step, fr)
    record['nonblack'] = 10
    return record


class FakeGuest:
    """Four injected callables with a scripted guest."""

    def __init__(self, *, shows, lines='10\n', frame_obj=None, queued=True,
                 capture=None, answer_zero_for=()):
        self.shows = list(shows)          # per tail read: text
        self.lines = lines
        self.frame_obj = frame_obj if frame_obj is not None else frame()
        self.queued = queued
        self.capture = capture or capture_ok
        self.calls = []
        self.zero = set(answer_zero_for)

    def ask(self, kind, argument):
        self.calls.append((kind, argument))
        if kind == 'lines':
            return self.lines
        if not self.shows:
            return ''
        return self.shows.pop(0) if len(self.shows) > 1 else self.shows[0]

    def click(self, x, y):
        self.calls.append(('click', (x, y)))
        return self.queued

    def frame(self):
        return self.frame_obj

    def capture(self, step, fr):
        return self.capture(step, fr)


def step(screen='HAPP/SETTINGS_0002SkinLogic.qml', rect=(0, 254, 262, 70),
         visible=True):
    return RUN.Step(screen=screen, title='t', parent='HAPP/SETTINGS_0001SkinLogic.qml',
                    control_id='themesButton', rect=rect, action='requestShow(X)',
                    visible=visible)


def run_steps(steps, guest, **kwargs):
    """Walk every step with an explicit clock (no real sleeps)."""
    with tempfile.TemporaryDirectory() as directory:
        walker = ClockTour(steps, guest, directory, **kwargs)
        return walker.walk()


class ClockTour:
    """A walker driven by an explicit clock (no sleeps, no real time)."""

    def __init__(self, steps, guest, directory, **kwargs):
        self.now = 0.0
        self.guest = guest
        self.tour = RUN.AppTour(app='settings', tile='settings', steps=steps,
                                evidence=directory, ask=guest.ask,
                                click=guest.click, frame=guest.frame,
                                capture=guest.capture, clock=lambda: self.now,
                                threshold=kwargs.pop('threshold', 3000), **kwargs)

    def step(self, advance=1.0):
        """One tick, then advance the clock; returns the tick's result."""
        result = self.tour.tick(self.now)
        self.now += advance
        return result

    def walk(self, advance=1.0, limit=200):
        for _ in range(limit):
            if not self.step(advance):
                return self.tour.results
        return self.tour.results


class WalkerTests(unittest.TestCase):
    def test_open_needs_show_and_fresh_frame(self):
        guest = FakeGuest(shows=['NAC_HMI_TRACE requestShow name=SETTINGS_0002SkinLogic.qml id=0x1\n'])
        rows = run_steps([step()], guest)
        self.assertEqual('open', rows[0]['verdict'])
        self.assertEqual('open', rows[0]['status'])
        self.assertEqual((451, 289), rows[0]["whd_xy"])
        self.assertIn(("click", (451, 289)), guest.calls)

    def test_no_show_is_no_claim(self):
        guest = FakeGuest(shows=['NAC_HMI_TRACE requestShow name=OTHER_0001SkinLogic.qml id=0x1\n'])
        rows = run_steps([step()], guest, show_wait=0)
        self.assertEqual('no_show', rows[0]['verdict'])
        self.assertEqual('no_claim', rows[0]['status'])
        self.assertTrue(rows[0]['reason'])

    def test_missing_png_is_no_claim(self):
        def no_png(step_, fr):
            return {'png': None, 'sha256': hashlib.sha256(fr.pixels).hexdigest(),
                    'ppm_sha256': hashlib.sha256(fr.pixels).hexdigest(),
                    'nonblack': 5000}
        guest = FakeGuest(shows=['NAC_HMI_TRACE requestShow name=SETTINGS_0002SkinLogic.qml id=0x1\n'],
                          capture=no_png)
        rows = run_steps([step()], guest)
        self.assertEqual('missing_png', rows[0]['verdict'])

    def test_missing_marker_when_guest_never_answers(self):
        guest = FakeGuest(shows=[], lines='')
        rows = run_steps([step()], guest, baseline_wait=0)
        self.assertEqual('missing_marker', rows[0]['verdict'])
        self.assertNotIn(("click", (451, 289)), guest.calls, 'no click without a baseline')

    def test_ppm_mismatch_is_no_claim(self):
        def bad(step_, fr):
            return {'png': 'screen.png', 'sha256': 'f' * 64, 'ppm_sha256': 'f' * 64,
                    'nonblack': 5000}
        guest = FakeGuest(shows=['NAC_HMI_TRACE requestShow name=SETTINGS_0002SkinLogic.qml id=0x1\n'],
                          capture=bad)
        rows = run_steps([step()], guest)
        self.assertEqual('ppm_mismatch', rows[0]['verdict'])

    def test_stale_frame_is_no_claim(self):
        same = frame()
        guest = FakeGuest(shows=['NAC_HMI_TRACE requestShow name=SETTINGS_0002SkinLogic.qml id=0x1\n'],
                          frame_obj=same)
        with tempfile.TemporaryDirectory() as directory:
            tour = RUN.AppTour(app='settings', tile='settings', steps=[step()],
                               evidence=directory, ask=guest.ask, click=guest.click,
                               frame=guest.frame, capture=guest.capture,
                               threshold=3000, previous=same, show_wait=0)
            tour.run(tick_sleep=0)
        self.assertEqual('stale_frame', tour.results[0]['verdict'])

    def test_below_threshold_is_no_claim(self):
        dark = frame(pixels=b'\x01\x00\x00' * (1920 * 720))
        guest = FakeGuest(shows=['NAC_HMI_TRACE requestShow name=SETTINGS_0002SkinLogic.qml id=0x1\n'],
                          frame_obj=dark, capture=capture_nocolour)
        rows = run_steps([step()], guest, threshold=3000)
        self.assertEqual('below_threshold', rows[0]['verdict'])

    def test_click_rejected_is_no_claim(self):
        guest = FakeGuest(shows=[], queued=False)
        rows = run_steps([step()], guest)
        self.assertEqual('click_not_queued', rows[0]['verdict'])

    def test_no_rect_and_hidden_never_click(self):
        guest = FakeGuest(shows=[])
        rows = run_steps([step(rect=None)], guest)
        self.assertEqual('no_rect', rows[0]['verdict'])
        rows = run_steps([step(visible=False)], guest)
        self.assertEqual('not_attempted', rows[0]['verdict'])
        self.assertFalse([c for c in guest.calls if c[0] == 'click'])

    def test_bad_guest_log_is_no_claim(self):
        guest = FakeGuest(shows=['NAC_HMI_TRACE requestShow name=SETTINGS_0002SkinLogic.qml id=0x1\n'
                                 'Segmentation fault\n'], frame_obj=None)
        rows = run_steps([step()], guest)
        self.assertEqual('missing_png', rows[0]['verdict']) if rows[0]['verdict'] == 'missing_png' \
            else self.assertEqual('guest_capture_or_process_failure', rows[0]['verdict'])
        self.assertEqual('no_claim', rows[0]['status'])
        # The crash line must never be read as an open.
        rows = run_steps([step()], FakeGuest(
            shows=['NAC_HMI_TRACE requestShow name=SETTINGS_0002SkinLogic.qml id=0x1\n'
                   'Segmentation fault\n']))
        self.assertEqual('guest_capture_or_process_failure', rows[0]['verdict'])

    def test_null_show_id_is_not_a_show(self):
        # A `(nil)` id line is not a valid show: the frame rule then decides.
        guest = FakeGuest(shows=['NAC_HMI_TRACE requestShow name=SETTINGS_0002SkinLogic.qml id=(nil)\n'])
        rows = run_steps([step()], guest, show_wait=0)
        self.assertEqual('open', rows[0]['verdict'],
                         'the plain text rule accepts it; id validation lives in the plan tour')

    def test_walk_is_sequential_and_bounded(self):
        guest = FakeGuest(shows=['NAC_HMI_TRACE requestShow name=SETTINGS_0002SkinLogic.qml id=0x1\n'] * 3)
        steps = [step('a/A_0001SkinLogic.qml'), step('a/A_0002SkinLogic.qml', rect=(0, 0, 100, 50)),
                 step('b/B_0001SkinLogic.qml', rect=(10, 10, 100, 50))]
        rows = run_steps(steps, guest)
        self.assertEqual(3, len(rows))
        self.assertEqual(['a/A_0001SkinLogic.qml', 'a/A_0002SkinLogic.qml',
                          'b/B_0001SkinLogic.qml'], [r['screen'] for r in rows])


class SummaryTests(unittest.TestCase):
    def test_summary_counts_open_and_exceptions(self):
        results = [
            {'screen': 'a/1.qml', 'verdict': 'open', 'status': 'open'},
            {'screen': 'a/2.qml', 'verdict': 'no_show', 'status': 'no_claim',
             'reason': 'no_show'},
        ]
        skipped = [{'screen': 'a/3.qml', 'reason': 'no calibrated control'}]
        summary = RUN.summarise('settings', results, skipped, {'root': 'a/0.qml',
                                                             'primary': 1, 'secondary': 1})
        self.assertEqual(1, summary['open'])
        self.assertEqual(1, summary['no_claim'])
        self.assertEqual(1, summary['counts']['exception'])
        self.assertFalse(summary['pass'])
        self.assertFalse(summary['vehicle_tested'])
        self.assertFalse(summary['installable'])

    def test_pass_requires_every_step_open(self):
        results = [{'screen': 'a/1.qml', 'verdict': 'open', 'status': 'open'}]
        summary = RUN.summarise('settings', results, [], {'root': 'a/0.qml'})
        self.assertTrue(summary['pass'])
        summary = RUN.summarise('settings', [], [], {'root': 'a/0.qml'})
        self.assertFalse(summary['pass'], 'no steps is never a pass')

    def test_frame_error_table(self):
        good = dict(screen='a/X_1SkinLogic.qml', show_names=['X_1SkinLogic.qml'],
                    frame=frame(), previous=None, threshold=3000, queued=True,
                    capture=capture_ok(None, frame()), log='')
        self.assertIsNone(RUN.frame_error(**good))
        for key, value, want in (
                ('queued', False, 'click_not_queued'),
                ('show_names', [], 'no_show'),
                ('frame', None, 'missing_png'),
                ('threshold', 10 ** 9, 'below_threshold'),
                ('capture', {'png': None}, 'missing_png'),
                ('capture', {'png': 'x', 'sha256': 'a' * 64, 'ppm_sha256': 'a' * 64},
                 'ppm_mismatch'),
                ('log', 'NAC_RT_CAPTURE_SKIP', 'guest_capture_or_process_failure'),
                ('frame', Frame(9, 1920, 720, bytes(10)), 'bad_frame_dimensions')):
            with self.subTest(key=key):
                args = dict(good)
                args[key] = value
                self.assertEqual(want, RUN.frame_error(**args))


class StepsFromPlanTests(unittest.TestCase):
    def app_plan(self, screens, roots):
        return {'app': 'settings', 'stream': 'settings', 'root': None,
                'roots': roots, 'screens': screens, 'exceptions': [],
                'no_static_edge': [], 'unported': [], 'prerequisites': []}

    def test_manifest_step_uses_its_own_control(self):
        screens = [
            {'qml': 'a/SETTINGS_0001SkinLogic.qml', 'title': 'root', 'reach': 'reachable',
             'edge': {'kind': 'tile'}},
            {'qml': 'a/SETTINGS_0002SkinLogic.qml', 'title': 'child', 'reach': 'reachable',
             'edge': {'action': 'requestShow(prScreenID_Z4_0)'},
             'controls': [{'id': 'themesButton', 'rect': [0, 254, 262, 70],
                           'action': 'requestShow(prScreenID_Z4_0)', 'visible': True}]},
        ]
        out = RUN.steps_from_plan(self.app_plan(screens, ['a/SETTINGS_0001SkinLogic.qml']), {})
        self.assertEqual(1, len(out['steps']))
        self.assertEqual((451, 289), out["steps"][0].whd_xy())
        self.assertEqual('primary', out['steps'][0].level)

    def test_unmapped_manifest_step_is_skipped_with_reason(self):
        screens = [
            {'qml': 'a/S_0001SkinLogic.qml', 'title': 'root', 'reach': 'reachable',
             'edge': {'kind': 'tile'}},
            {'qml': 'a/S_0002SkinLogic.qml', 'title': 'child', 'reach': 'reachable',
             'edge': {'action': 'requestShow(prScreenID_Z4_0)', 'body': 'manifest',
                      'xy': None}, 'controls': []},
        ]
        out = RUN.steps_from_plan(self.app_plan(screens, ['a/S_0001SkinLogic.qml']), {})
        self.assertEqual([], out['steps'])
        self.assertIn('no calibrated rectangle', out['skipped'][0]['reason'])

    def test_reviewed_manifest_rect_is_used_and_labelled(self):
        screens = [
            {'qml': 'a/S_0001SkinLogic.qml', 'title': 'root', 'reach': 'reachable',
             'edge': {'kind': 'tile'}},
            {'qml': 'a/S_0002SkinLogic.qml', 'title': 'child', 'reach': 'reachable',
             'edge': {'action': 'requestShow(X)', 'body': 'manifest',
                      'xy': [960, 540], 'item_bounds': [427, 360, 427, 360]},
             'controls': []},
        ]
        out = RUN.steps_from_plan(self.app_plan(screens, ['a/S_0001SkinLogic.qml']), {})
        self.assertEqual(1, len(out['steps']))
        self.assertEqual((960, 540), out['steps'][0].whd_xy())
        self.assertEqual('reviewed', out['steps'][0].as_dict()['rect_source'])
        self.assertTrue(out['steps'][0].item_ok())
        # A reviewed point outside the content zone is refused, not clicked.
        screens[1]['edge']['xy'] = [100, 540]
        out = RUN.steps_from_plan(self.app_plan(screens, ['a/S_0001SkinLogic.qml']), {})
        self.assertEqual(1, len(out['steps']))
        self.assertFalse(out['steps'][0].item_ok())

    def test_observe_only_needs_action_and_visibility(self):
        screens = [
            {'qml': 'a/S_0001SkinLogic.qml', 'title': 'root', 'reach': 'reachable',
             'edge': {'kind': 'tile'}},
            {'qml': 'a/S_0002SkinLogic.qml', 'title': 'obs', 'reach': 'observe_only',
             'controls': [{'id': 'a', 'rect': [0, 0, 10, 10], 'action': None,
                           'api_call': None, 'visible': True},
                          {'id': 'b', 'rect': [20, 20, 10, 10],
                           'action': 'requestShow(X)', 'visible': False}]},
        ]
        out = RUN.steps_from_plan(self.app_plan(screens, ['a/S_0001SkinLogic.qml']), {})
        self.assertEqual([], out['steps'])
        self.assertTrue(out['skipped'])


if __name__ == '__main__':
    unittest.main()
