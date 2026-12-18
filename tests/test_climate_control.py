"""Offline tests for the climate witness's opt-in named-control click.

The witness could always OPEN the AC screen; the opt-in control step touches it
through the real NACI path. Queuing a burst is NOT a control, so the contract
these tests pin is fail-closed:

  * the point is never defaulted, never negative and never clamped - an
    out-of-frame point is refused instead of being handed to the viewer, which
    would clamp it onto whatever sits at the frame edge;
  * the hit probe is switched on only for a control run and never overrides a
    caller's explicit value;
  * the ONLY delivery attestation is the app's own log, exported sha256-verified
    by the finish dump (app-logs/climate.log). Console stderr is stale by
    construction: the guest report's ``applog`` tail is taken before the click;
  * a claim needs all three facts: queued burst + a named hit at the requested
    point (vis=1 en=1) in that attested export + a fresh frame after the click
    that differs from the pre-click frame;
  * the control STATE is never claimed from pixels: a repaint is a response
    observation, and the verdict always says ``state=no-claim``;
  * a failed verdict still keeps the raw facts and the screen/export evidence.

Run: python3 -m unittest tests.test_climate_control
"""
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import climate_witness  # noqa: E402

# The shipped ClimateApplication's A/C band, measured in slot 3
# (evidence/climate-g4-rct-2026-12-11-slot3): the app screen is placed at x=320
# in the 1920-wide stream and the LabelToggleButton row sits at the bottom, so
# the control's class is what a hit reports - the item itself is anonymous.
AC_CLASS = 'LabelToggleButton_QMLTYPE_13'
AC_POINT = (808, 671)


class Frame:
    """Minimal stand-in for the viewer's frame object (pixels/width/height)."""

    def __init__(self, pixels, width=8, height=4, sequence=0):
        self.pixels = pixels
        self.width = width
        self.height = height
        self.sequence = sequence


class ParseControlTests(unittest.TestCase):
    def test_absent_control_is_none(self):
        self.assertIsNone(climate_witness.parse_control(None))

    def test_named_point_at_runtime_coordinates(self):
        # The 2026-12-11 slot-3 dump places the app screen at x=320 and the
        # A/C toggle's app-local band at 224..752, so the stream point is 808.
        self.assertEqual(
            climate_witness.parse_control(AC_CLASS + '=808,671'),
            (AC_CLASS, 808, 671))

    def test_malformed_values_fail_before_a_boot(self):
        for bad in ('', '   ', 'AirConditioning', 'AirConditioning=808',
                    '=808,671', 'AirConditioning=808,', 'AirConditioning=x,671'):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    climate_witness.parse_control(bad)

    def test_negative_coordinates_are_refused(self):
        # A negative point is outside every frame; the viewer would clamp it.
        for bad in (AC_CLASS + '=-1,671', AC_CLASS + '=808,-1',
                    AC_CLASS + '=-1,-1'):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    climate_witness.parse_control(bad)

    def test_name_must_be_one_token(self):
        for bad in (AC_CLASS + ' two=808,671', '-=808,671'):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    climate_witness.parse_control(bad)


class HitProbeTests(unittest.TestCase):
    def test_no_control_leaves_the_environment_alone(self):
        self.assertIsNone(climate_witness.hit_probe_default(None, {}))
        self.assertIsNone(
            climate_witness.hit_probe_default(None, {'NAC_RT_HIT_PROBE': '1'}))

    def test_control_turns_the_probe_on_when_unset(self):
        self.assertEqual(
            climate_witness.hit_probe_default(('n', 1, 2), {}), '1')

    def test_a_caller_value_wins(self):
        # An explicit 0 stays 0: the witness never silently overrides a lane.
        self.assertIsNone(climate_witness.hit_probe_default(
            ('n', 1, 2), {'NAC_RT_HIT_PROBE': '0'}))
        self.assertIsNone(climate_witness.hit_probe_default(
            ('n', 1, 2), {'NAC_RT_HIT_PROBE': '1'}))


class PixelDiffTests(unittest.TestCase):
    def test_identical_frames(self):
        f = Frame(b'\x01\x02\x03' * 4)
        d = climate_witness.pixel_diff(f, f)
        self.assertEqual((d['changed'], d['frame_changed']), (0, 0))
        self.assertEqual((d['before_nb'], d['after_nb']), (4, 4))

    def test_one_changed_pixel(self):
        before = Frame(b'\x01\x02\x03' + b'\x00\x00\x00' * 3)
        after = Frame(b'\x01\x02\x03' + b'\x00\x00\x00' * 2 + b'\x09\x00\x00')
        d = climate_witness.pixel_diff(before, after)
        self.assertEqual(d['changed'], 1)
        self.assertEqual(d['frame_changed'], 1)
        self.assertEqual((d['before_nb'], d['after_nb']), (1, 2))

    def test_missing_frame_is_unknown_not_zero(self):
        f = Frame(b'\x01\x02\x03' * 4)
        for before, after in ((None, f), (f, None), (None, None)):
            with self.subTest():
                d = climate_witness.pixel_diff(before, after)
                self.assertIsNone(d['changed'])
                self.assertIsNone(d['frame_changed'])

    def test_size_change_is_unknown(self):
        d = climate_witness.pixel_diff(Frame(b'\x01' * 12),
                                       Frame(b'\x01' * 15))
        self.assertIsNone(d['changed'])
        self.assertIsNone(d['frame_changed'])


class _Server:
    def __init__(self, frames, accept=True):
        self.stream_frames = frames
        self.accept = accept
        self.calls = []
        self.polls = 0

    def poll(self):
        self.polls += 1

    def queue_click_burst_stream(self, name, x, y, gap_ms=35.0):
        self.calls.append((name, x, y))
        return self.accept


class ControlStepTests(unittest.TestCase):
    def setUp(self):
        self.td = Path(tempfile.mkdtemp(prefix='nac-climate-control-'))
        self.before = Frame(b'\x00\x00\x00' * 2 + b'\x01\x01\x01' * 2)
        self.after = Frame(b'\x00\x00\x00' * 3 + b'\x01\x01\x01', sequence=1)
        self.control = (AC_CLASS, 3, 1)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.td, ignore_errors=True)

    def _run(self, server, control=None, settle=0):
        return climate_witness.control_step(
            server, self.td, control or self.control,
            poll=server.poll, settle=settle, sleep=lambda _s: None,
            tag='02-climate')

    def _text(self):
        return (self.td / 'climate-control-02-climate.txt').read_text()

    def test_click_targets_the_climate_stream_and_records_raw_facts(self):
        server = _Server({'climate': self.before})
        step = self._run(server)
        self.assertEqual(server.calls, [('climate', 3, 1)])
        self.assertTrue(step['queued'])
        # frames never changed in this fake: a real click with no repaint is
        # recorded as no fresh frame and identical pixels, never as a pass.
        self.assertFalse(step['fresh_frame'])
        self.assertEqual(step['changed'], 0)
        text = self._text()
        self.assertIn('CLIMATE CONTROL name=%s stream=climate x=3 y=1 '
                      'queued=1' % AC_CLASS, text)
        self.assertIn('CLIMATE CONTROL_DIFF before_nb=2 after_nb=2 changed=0',
                      text)
        self.assertIn('fresh_frame=0', text)

    def test_after_frame_is_measured_when_the_click_repaints(self):
        frames = {'climate': self.before}
        after = self.after

        class Repaint(_Server):
            def poll(self):
                super().poll()
                # A frame only arrives once the burst was queued: the priming
                # poll before the click must not be mistaken for the response.
                if self.calls:
                    frames['climate'] = after

        server = Repaint(frames)
        step = self._run(server)
        self.assertTrue(step['queued'])
        self.assertTrue(step['fresh_frame'])
        self.assertEqual(step['changed'], 1)
        self.assertEqual(step['frame_changed'], 1)

    def test_refused_burst_is_recorded_with_its_reason(self):
        server = _Server({'climate': self.before}, accept=False)
        step = self._run(server)
        self.assertFalse(step['queued'])
        self.assertEqual(step['queued_reason'], 'naci_burst_rejected')
        text = self._text()
        self.assertIn('queued=0 reason=naci_burst_rejected', text)

    def test_out_of_frame_point_is_refused_not_clamped(self):
        # x == width is where map_input would clamp to width-1, i.e. onto the
        # control at the frame edge. It must never reach the viewer.
        for point in ((8, 1), (3, 4), (-1, 1), (3, -1)):
            with self.subTest(point=point):
                server = _Server({'climate': self.before})
                step = self._run(server, control=(AC_CLASS,) + point)
                self.assertFalse(step['queued'])
                self.assertEqual(step['queued_reason'], 'point_out_of_frame')
                self.assertEqual(server.calls, [])

    def test_frame_buffered_before_the_click_is_not_the_response(self):
        # The reader is primed before sampling "before": a frame that was
        # rendered (and buffered) before the burst must not read as a repaint.
        primed = Frame(b'\x00\x00\x00' + b'\x01\x01\x01' * 3)
        frames = {'climate': self.before}
        seen = {'n': 0}

        class Buffered(_Server):
            def poll(self):
                super().poll()
                if seen['n'] == 0:
                    seen['n'] = 1
                    frames['climate'] = primed

        step = self._run(Buffered(frames))
        self.assertEqual(step['before_nb'], 3)
        self.assertFalse(step['fresh_frame'])
        self.assertEqual(step['changed'], 0)

    def test_no_after_frame_stays_unknown(self):
        frames = {'climate': self.before}

        class Lost(_Server):
            def poll(self):
                super().poll()
                frames.pop('climate', None)

        step = self._run(Lost(frames))
        self.assertFalse(step['fresh_frame'])
        self.assertIsNone(step['changed'])
        self.assertIn('changed=None', self._text())

    def test_server_without_the_burst_api_is_not_queued(self):
        class Old:
            stream_frames = {'climate': self.before}

            def poll(self):
                pass

        step = climate_witness.control_step(
            Old(), self.td, (AC_CLASS, 3, 1),
            poll=lambda: None, settle=0, sleep=lambda _s: None)
        self.assertFalse(step['queued'])
        self.assertEqual(step['queued_reason'], 'no_burst_api')


RELEASE = ('NAC_RT_INJECT type=2 x=808 y=671 win=0x1 via=focus '
           'buttons=0 vis=1 exp=1')
HIT = ('NAC_RT_HIT x=808 y=671 depth=4 cls=%s name=- vis=1 en=1' % AC_CLASS)


def _log(*lines):
    return '\n'.join(lines) + '\n'


class AttestedHitTests(unittest.TestCase):
    """Delivery is proven only by the verified app-log export, never console."""

    def setUp(self):
        self.td = Path(tempfile.mkdtemp(prefix='nac-climate-attest-'))

    def tearDown(self):
        import shutil
        shutil.rmtree(self.td, ignore_errors=True)

    def _manifest(self, text=None, status='exported',
                  source='/tmp/nac-tile-apps/climate.log',
                  name=climate_witness.CLIMATE_APP_LOG):
        rec = {'status': status, 'source': source}
        if text is not None:
            path = self.td / 'app-logs' / 'climate.log'
            path.parent.mkdir(parents=True, exist_ok=True)
            data = text.encode('utf-8')
            path.write_bytes(data)
            rec['path'] = str(path)
            rec['file_bytes'] = len(data)
            rec['sha256'] = hashlib.sha256(data).hexdigest()
        return {'app_logs': {'files': {name: rec}}}

    def _attest(self, text):
        return climate_witness.attested_hit(
            self._manifest(text), (AC_CLASS,) + AC_POINT)

    def test_class_named_hit_after_a_release_is_verified(self):
        a = self._attest(_log('NAC_RT_STREAM_CONNECTED=10.0.2.2:5762',
                              RELEASE, HIT))
        self.assertEqual(a['status'], 'verified')
        self.assertIn('cls=%s' % AC_CLASS, a['hit'])
        self.assertIn('type=2 x=808 y=671', a['release'])

    def test_object_name_hit_is_verified(self):
        hit = ('NAC_RT_HIT x=808 y=671 depth=4 cls=Image_QMLTYPE_0 '
               'name=hmi_1364_Button_MediaPrimaryPanel vis=1 en=1')
        a = climate_witness.attested_hit(
            self._manifest(_log(RELEASE, hit)),
            ('hmi_1364_Button_MediaPrimaryPanel',) + AC_POINT)
        self.assertEqual(a['status'], 'verified')

    def test_missing_export_is_a_named_no_claim(self):
        a = climate_witness.attested_hit(
            self._manifest(None, status='no-data'), (AC_CLASS,) + AC_POINT)
        self.assertEqual(a['status'], 'export_no-data')
        a = climate_witness.attested_hit(
            self._manifest(None, status='truncated'), (AC_CLASS,) + AC_POINT)
        self.assertEqual(a['status'], 'export_truncated')
        # An 'exported' record without a path is malformed, not trusted.
        a = climate_witness.attested_hit(
            self._manifest(None), (AC_CLASS,) + AC_POINT)
        self.assertEqual(a['status'], 'export_no-path')
        self.assertEqual(
            climate_witness.attested_hit({}, (AC_CLASS,) + AC_POINT)['status'],
            'export_no-data')

    def test_changed_export_is_unverified(self):
        manifest = self._manifest(_log(RELEASE, HIT))
        record = manifest['app_logs']['files']['climate.log']
        record['sha256'] = '0' * 64
        result = climate_witness.attested_hit(manifest, (AC_CLASS,) + AC_POINT)
        self.assertEqual(result['status'], 'export_unverified')

    def test_wrong_source_is_refused(self):
        # The combined-app log is not the climate app's log.
        a = climate_witness.attested_hit(
            self._manifest(_log(RELEASE, HIT),
                           source='/tmp/nac-combined-app-1.log'),
            (AC_CLASS,) + AC_POINT)
        self.assertEqual(a['status'], 'export_wrong_source')

    def test_no_hit_is_not_a_delivery(self):
        a = self._attest(_log('NAC_RT_STREAM_CONNECTED=10.0.2.2:5762', RELEASE))
        self.assertEqual(a['status'], 'hit_not_observed')

    def test_hit_at_another_point_is_not_ours(self):
        a = self._attest(_log(RELEASE, HIT.replace('x=808 ', 'x=600 ')))
        self.assertEqual(a['status'], 'hit_elsewhere')

    def test_hit_without_a_release_is_unattributed(self):
        a = self._attest(_log(HIT))
        self.assertEqual(a['status'], 'hit_unattributed')

    def test_hit_naming_another_item_is_a_mismatch(self):
        hit = HIT.replace('cls=' + AC_CLASS, 'cls=QQuickRectangle')
        a = self._attest(_log(RELEASE, hit))
        self.assertEqual(a['status'], 'hit_mismatch')

    def test_invisible_or_disabled_hit_is_not_a_delivery(self):
        for flags in ('vis=0 en=1', 'vis=1 en=0', 'vis=-1 en=-1'):
            with self.subTest(flags=flags):
                hit = HIT.replace('vis=1 en=1', flags)
                a = self._attest(_log(RELEASE, hit))
                self.assertEqual(a['status'], 'hit_not_visible')

    def test_no_window_drops_are_counted(self):
        a = self._attest(_log('NAC_RT_INJECT_NO_WINDOW type=2'))
        self.assertEqual(a['no_window'], 1)
        self.assertEqual(a['status'], 'hit_not_observed')


GOOD_STEP = {'name': AC_CLASS, 'x': 808, 'y': 671, 'queued': True,
             'queued_reason': None, 'fresh_frame': True, 'changed': 17,
             'frame_changed': 1}
GOOD_ATTEST = {'status': 'verified', 'hit': HIT, 'release': RELEASE}


class ControlVerdictTests(unittest.TestCase):
    def test_all_three_facts_are_a_delivery_claim_but_never_a_state_claim(self):
        v = climate_witness.control_verdict(GOOD_STEP, GOOD_ATTEST)
        self.assertEqual(v['claim'], 'delivered')
        self.assertEqual(v['delivery'], 'verified')
        self.assertEqual(v['response'], 'repaint_observed')
        # Pixels never identify a control state.
        self.assertEqual(v['state'], 'no-claim')

    def test_missing_named_hit_fails_closed(self):
        v = climate_witness.control_verdict(
            GOOD_STEP, dict(GOOD_ATTEST, status='hit_not_observed'))
        self.assertEqual(v['claim'], 'no-claim')
        self.assertEqual(v['reason'], 'delivery_hit_not_observed')
        self.assertEqual(v['state'], 'no-claim')

    def test_missing_export_fails_closed(self):
        v = climate_witness.control_verdict(
            GOOD_STEP, {'status': 'export_no-data'})
        self.assertEqual(v['claim'], 'no-claim')
        self.assertEqual(v['reason'], 'delivery_export_no-data')

    def test_no_fresh_frame_fails_closed(self):
        v = climate_witness.control_verdict(
            dict(GOOD_STEP, fresh_frame=False, changed=0, frame_changed=0),
            GOOD_ATTEST)
        self.assertEqual(v['claim'], 'no-claim')
        self.assertEqual(v['reason'], 'no_fresh_frame')
        self.assertEqual(v['response'], 'no_fresh_frame')

    def test_same_pixels_fail_closed(self):
        v = climate_witness.control_verdict(
            dict(GOOD_STEP, changed=0, frame_changed=0), GOOD_ATTEST)
        self.assertEqual(v['claim'], 'no-claim')
        self.assertEqual(v['reason'], 'no_repaint')
        self.assertEqual(v['response'], 'frame_unchanged')

    def test_incomparable_frames_fail_closed(self):
        v = climate_witness.control_verdict(
            dict(GOOD_STEP, changed=None, frame_changed=None), GOOD_ATTEST)
        self.assertEqual(v['claim'], 'no-claim')
        self.assertEqual(v['reason'], 'frame_incomparable')

    def test_refused_burst_fails_closed_with_its_reason(self):
        v = climate_witness.control_verdict(
            dict(GOOD_STEP, queued=False, queued_reason='point_out_of_frame'),
            GOOD_ATTEST)
        self.assertEqual(v['claim'], 'no-claim')
        self.assertEqual(v['reason'], 'point_out_of_frame')


class FinishControlTests(unittest.TestCase):
    def test_verdict_is_appended_to_the_control_evidence_file(self):
        td = Path(tempfile.mkdtemp(prefix='nac-climate-finish-'))
        try:
            (td / 'climate-control-02-climate.txt').write_text(
                'CLIMATE CONTROL name=x stream=climate x=1 y=2 queued=1\n')
            verdict = climate_witness.finish_control(
                GOOD_STEP, GOOD_ATTEST, td, '02-climate')
            self.assertEqual(verdict['claim'], 'delivered')
            text = (td / 'climate-control-02-climate.txt').read_text()
            self.assertIn('CLIMATE CONTROL_EXPORT status=verified', text)
            self.assertIn('CLIMATE CONTROL_HIT ' + HIT, text)
            self.assertIn('state=no-claim', text)
            # The raw click facts stay in place: evidence is never replaced.
            self.assertIn('CLIMATE CONTROL name=x stream=climate', text)
        finally:
            import shutil
            shutil.rmtree(td, ignore_errors=True)


class WitnessWiringTests(unittest.TestCase):
    """The step stays opt-in: no --control means the old run, byte for byte."""

    SRC = (REPO / 'tools' / 'climate_witness.py').read_text()

    def test_control_is_off_by_default(self):
        self.assertIn("ap.add_argument('--control', default=None", self.SRC)

    def test_control_is_refused_in_the_single_app_lane(self):
        self.assertIn("if control is not None and a.mode == 'app':", self.SRC)

    def test_the_click_happens_after_the_accepted_frame(self):
        accepted = self.SRC.index(
            'if stock_show and not same and nb > 4000:')
        click = self.SRC.index('state[\'control\'] = control_step(')
        self.assertLess(accepted, click)

    def test_the_verdict_needs_the_attested_export_so_it_runs_after_it(self):
        # Queued is not a control: the claim is decided from the verified
        # export, which only exists after the finish dump.
        collect = self.SRC.index('manifest = collect_guest_evidence(')
        attest = self.SRC.index('attested_hit(manifest, control),')
        verdict = self.SRC.index('verdict = finish_control(')
        self.assertLess(collect, attest)
        self.assertLess(collect, verdict)

    def test_an_unproven_control_does_not_exit_zero(self):
        verdict = self.SRC.index('verdict = finish_control(')
        no_claim = self.SRC.index('CLIMATE CONTROL_%s name=%s claim=%s')
        self.assertLess(verdict, no_claim)
        self.assertIn("return 2", self.SRC[no_claim:no_claim + 700])

    def test_console_stderr_is_not_a_claim_source(self):
        # The console only carries the pre-click climate_report tail.
        self.assertNotIn('CONTROL_INJECT', self.SRC)
        self.assertNotIn("for line in [l for l in con.splitlines()", self.SRC)


class SettleTests(unittest.TestCase):
    def test_default_settle_keeps_stream_drained(self):
        now = [0.0]
        polls = []

        class Reader:
            def poll(self):
                polls.append(now[0])

        def advance(dt):
            now[0] += dt

        climate_witness.drain_settle(Reader(), 8, clock=lambda: now[0], sleep=advance)
        self.assertEqual(now[0], 8)
        self.assertEqual(polls[0], 0)
        self.assertLess(max(b - a for a, b in zip(polls, polls[1:] + now)), 0.051)


if __name__ == '__main__':
    unittest.main()
