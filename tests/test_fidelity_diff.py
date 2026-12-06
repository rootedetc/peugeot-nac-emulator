#!/usr/bin/env python3
"""Inside-fidelity diff pins (offline, no QEMU, no guest).

The diff harness compares saved stock-lane frames against the owner's real-unit
photos. These tests pin the parts whose regression would let the tool claim more
than the evidence supports:

* the reference model is derived from the photos and is byte-reproducible
  (``--reference`` then ``--check``);
* a photo whose content box is contaminated projects **no** target, and that is
  recorded with its reason -- never silently measured with a bad rectangle;
* a capture with empty status bars is ``cannot-verify``, never ``match``: the
  content rectangle cannot be aligned without bar ink;
* a capture whose pixels come from an emulator-drawn page is ``refused``;
* the verdict combination rules never upgrade a mixed set to ``match``;
* the metric predicates / resampling behave on synthetic pixels.

None of it touches QEMU, the guest, firmware or the private photos' pixels
outside this repo.
"""
import json
import subprocess
import sys
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import fidelity_diff as fd  # noqa: E402

TOOL = ROOT / 'tools' / 'fidelity_diff.py'
REF = ROOT / 'tools' / 'fidelity_reference.json'
SET = ROOT / 'tools' / 'fidelity_screens.json'
REPORT = ROOT / 'notes' / 'fidelity-diff-2026-11-29.md'


def run_tool(*args):
    return subprocess.run([sys.executable, str(TOOL), *map(str, args)],
                          cwd=str(ROOT), capture_output=True, text=True,
                          env={**__import__('os').environ, 'PYTHONDONTWRITEBYTECODE': '1'})


class StructuralReferenceTest(unittest.TestCase):
    """The reference model must state what it measured and refuse the rest."""

    @classmethod
    def setUpClass(cls):
        cls.model = json.loads(REF.read_text())

    def test_schema_and_layout(self):
        m = self.model
        self.assertEqual(1, m['schema'])
        self.assertEqual((1920, 720), (m['surface']['w'], m['surface']['h']))
        self.assertEqual([320, 1600], m['surface']['content_x'])
        self.assertEqual({'left': [0, 320], 'content': [320, 1600], 'right': [1600, 1920]},
                         m['surface']['bands'])

    def test_flat_content_aspect(self):
        self.assertAlmostEqual(1.7778, self.model['projection']['frame_content_ratio'], 4)
        self.assertEqual('flat-content-aspect', self.model['projection']['key'])

    def test_thresholds_are_the_code_constants(self):
        self.assertEqual(fd.TOL, self.model['thresholds'])

    def test_clean_photos_are_close_to_the_flat_surface(self):
        # 03/04/05/06/07 give 1.70-1.83; a gap beyond flat_surface_frac is allowed
        # but every accepted photo must at least land within it of the frame.
        accepted = [r['reference']['content_ratio']
                    for r in self.model['screens'].values() if r.get('reference')]
        self.assertGreaterEqual(len(accepted), 4)
        for ratio in accepted:
            self.assertLessEqual(
                abs(ratio - fd.PROJECTION['frame_content_ratio'])
                / fd.PROJECTION['frame_content_ratio'],
                fd.TOL['flat_surface_frac'], f'{ratio} is not a usable target')

    def test_contaminated_photos_project_no_target(self):
        # 08 (wet-road reflection) and 01 (UI arrow mark) are outliers and must be
        # refused with a reason, not measured.
        for name in ('08-drive-tiles.jpeg', '01-drive-driving-functions.jpeg'):
            self.assertIsNone(self.model['photos'][name]['reference'], name)
            self.assertIn('content box is contaminated',
                          self.model['photos'][name]['structure']['reason'])
        for screen in ('drive', 'drive-list'):
            self.assertIsNone(self.model['screens'][screen]['reference'], screen)
            self.assertIn('no_reference_reason', self.model['screens'][screen])

    def test_statusline_has_no_photo_reference(self):
        self.assertIn('statusline', fd.ROLES)
        self.assertNotIn('statusline', self.model['screens'])

    def test_climate_cross_check_agrees(self):
        cc = self.model['cross_check']['climate']
        self.assertEqual('checked', cc['status'])
        self.assertLessEqual(cc['colour_delta']['content'], fd.TOL['colour_abs_agrees'])
        self.assertLessEqual(cc['ink_delta']['content'], fd.TOL['ink_agrees'])
        a, b = cc['content_ratio']
        self.assertLessEqual(abs(a - b) / a, fd.TOL['photo_cluster_frac'])

    def test_photos_are_hash_pinned(self):
        for name, entry in self.model['photos'].items():
            self.assertEqual(64, len(entry['sha256']), name)
            self.assertTrue((ROOT / entry['path']).exists(), name)


class ReferenceReproducibleTest(unittest.TestCase):
    """``--reference`` must reproduce the committed model byte for byte."""

    def test_reference_is_byte_reproducible(self):
        before = REF.read_bytes()
        r = run_tool('--reference')
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertEqual(before, REF.read_bytes())

    def test_check_passes(self):
        r = run_tool('--check')
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertIn('OK:', r.stdout)


class CaptureVerdictTest(unittest.TestCase):
    """The honest verdicts for captures, on synthetic frames."""

    @classmethod
    def setUpClass(cls):
        cls.model = json.loads(REF.read_text())

    def _surface(self, bars_ink=True, text=False):
        img = fd._synth(fd.SURFACE_W, fd.SURFACE_H)
        if bars_ink:
            for y in range(380, 700, 60):
                fd._fill(img, 40, y, 280, y + 20, (240, 240, 240))
                fd._fill(img, 1640, y, 1880, y + 20, (240, 240, 240))
        if text:
            fd._fill(img, 40, 40, 280, 200, (240, 240, 240))
            fd._fill(img, 1640, 40, 1880, 200, (240, 240, 240))
        return img

    def test_empty_bars_are_cannot_verify(self):
        res = fd.measure_capture_frame(self._surface(bars_ink=False), 'media', self.model)
        self.assertEqual('cannot-verify', res['verdict'])
        self.assertTrue(any('empty' in r for r in res['reasons']))

    def test_inked_bars_without_status_text_are_still_b3_gated(self):
        res = fd.measure_capture_frame(self._surface(bars_ink=True), 'media', self.model)
        self.assertEqual('cannot-verify', res['verdict'])
        self.assertFalse(res['metrics']['status_text']['present'])

    def test_inked_bars_reach_a_real_verdict(self):
        res = fd.measure_capture_frame(self._surface(bars_ink=True, text=True),
                                       'media', self.model)
        self.assertIn(res['verdict'], ('match', 'flat-surface'))
        self.assertIn('content_x', res['checks'])
        self.assertIn('content_ratio', res['checks'])

    def test_app_frame_is_not_a_composed_surface(self):
        res = fd.measure_capture_frame(fd._synth(1280, 720), 'media', self.model)
        self.assertEqual('cannot-verify', res['verdict'])
        self.assertTrue(any('1920x720' in r for r in res['reasons']))

    def test_unknown_screen_is_reported(self):
        res = fd.measure_capture_frame(self._surface(), 'nonsense', self.model)
        self.assertIn('unknown screen', res['reasons'][0])

    def test_statusline_is_known_but_has_no_photo_target(self):
        # The statusline row is the chrome itself, so it owes text, not a photo
        # match; an inked band reaches `match` at frame level and `present` at
        # sidecar level (no photo target exists).
        res = fd.measure_capture_frame(self._surface(text=True), 'statusline', self.model)
        self.assertEqual('match', res['verdict'])
        self.assertNotIn('content_ratio', res['checks'])
        self.assertFalse(res['metrics']['content_ratio']['applicable'])
        self.assertTrue(res['metrics']['status_text']['present'])

    def test_drawn_page_is_refused(self):
        prov = fd.read_provenance([])
        prov['markers'] = ['NAC_RT_WHDSHELL_REQUEST=1']
        verdict, problems = fd.provenance_verdict(prov)
        self.assertEqual('bridged', verdict)
        self.assertTrue(problems)

    def test_sidecar_never_sets_pass(self):
        sidecar = fd.build_sidecar('media', [], [], self.model, 'empty')
        self.assertFalse(sidecar['acceptance']['pass'])
        self.assertFalse(sidecar['acceptance']['vehicle_tested'])
        self.assertFalse(sidecar['acceptance']['installable'])
        self.assertEqual('cannot-verify', sidecar['verdict'])


class B3GateTest(unittest.TestCase):
    """The B3 gate: clock/temperature pixels plus the guest group trace.

    Both halves are needed; neither alone may flip the gate, and an undeclared
    capture can never reach a match even when its pixels measure clean.
    """

    @classmethod
    def setUpClass(cls):
        cls.model = json.loads(REF.read_text())

    def _surface(self, bars_ink=True, text=False):
        img = fd._synth(fd.SURFACE_W, fd.SURFACE_H)
        if bars_ink:
            for y in range(380, 700, 60):
                fd._fill(img, 40, y, 280, y + 20, (240, 240, 240))
                fd._fill(img, 1640, y, 1880, y + 20, (240, 240, 240))
        if text:
            # text-grade ink inside both band text zones (upper half)
            fd._fill(img, 40, 40, 280, 200, (240, 240, 240))
            fd._fill(img, 1640, 40, 1880, 200, (240, 240, 240))
        return img

    def test_statusline_empty_bars_are_a_real_difference(self):
        res = fd.measure_capture_frame(fd._synth(fd.SURFACE_W, fd.SURFACE_H),
                                       'statusline', self.model)
        self.assertEqual('cannot-verify', res['verdict'])
        self.assertEqual('differ', res['checks']['status_text'])
        self.assertFalse(res['metrics']['status_text']['present'])

    def test_statusline_text_flips_to_present_not_a_photo_match(self):
        img = self._surface(text=True)
        console = (
            'NAC_RT_BRIDGE_LOADED\n'
            'NAC_RT_GLDIAG swap#1 draw_fb=0 read_fb=0 exposed=1\n'
            'NAC_RT_GROUP side=LW depth=2 index=0 item_vis=1 opacity=1.00 '
            'size=150x85 item_pos=35,0 in_frame=1\n'
            'NAC_RT_GROUP side=RW depth=1 index=0 item_vis=1 opacity=1.00 '
            'size=320x85 item_pos=50,-5 in_frame=1\n')
        with unittest.mock.patch.object(fd, '_read_image', lambda p: img), \
                unittest.mock.patch.object(fd.Path, 'read_text',
                                           lambda *a, **k: console):
            sc = fd.build_sidecar('statusline', ['synthetic.png'],
                                  ['synthetic-console.log'], self.model,
                                  'synth-status')
        self.assertEqual('present', sc['verdict'])
        self.assertFalse(sc['b3_gated'])
        self.assertTrue(sc['b3_gate']['text_present'])
        self.assertTrue(sc['b3_gate']['groups_in_frame'])
        self.assertFalse(sc['acceptance']['pass'])

    def test_content_row_is_b3_gated_but_keeps_its_own_checks(self):
        img = self._surface(bars_ink=True, text=False)
        with unittest.mock.patch.object(fd, '_read_image', lambda p: img):
            sc = fd.build_sidecar('media', ['synthetic.png'], [],
                                  self.model, 'synth-media')
        self.assertTrue(sc['b3_gated'])
        self.assertFalse(sc['b3_gate']['text_present'])
        # geometry (bars, content_x, ratio) still measured; the verdict is held
        # at cannot-verify because the reference carries status text
        self.assertEqual('cannot-verify', sc['verdict'])

    def test_group_trace_reads_item_vis_and_in_frame(self):
        console = (
            'NAC_RT_GROUP side=LW depth=2 index=0 loader=0x1 group=0x2 item=0x3 '
            'item_vis=1 opacity=1.00 size=150x85 item_pos=35,0 in_frame=1\n'
            'NAC_RT_GROUP side=LW depth=2 index=1 loader=0x4 group=(nil) '
            'item=(nil) item_vis=-1 opacity=-1.00 size=-1x-1 in_frame=0\n'
            'NAC_RT_GROUP side=RW depth=1 index=0 loader=0x5 group=0x6 item=0x7 '
            'item_vis=1 opacity=1.00 size=320x85 item_pos=50,-5 in_frame=0\n')
        with unittest.mock.patch.object(fd.Path, 'read_text',
                                        lambda *a, **k: console):
            g = fd.read_status_groups(['console.log'])
        self.assertTrue(g['traced'])
        self.assertEqual(1, g['sides']['left']['item_vis'])
        self.assertEqual(1, g['sides']['left']['in_frame'])
        self.assertEqual(0, g['sides']['right']['in_frame'])
        self.assertFalse(g['in_frame_both'])

    def test_group_trace_both_in_frame_opens_the_group_half(self):
        console = (
            'NAC_RT_GROUP side=LW depth=2 index=0 item_vis=1 opacity=1.00 '
            'size=150x85 in_frame=1\n'
            'NAC_RT_GROUP side=RW depth=1 index=0 item_vis=1 opacity=1.00 '
            'size=320x85 in_frame=1\n')
        with unittest.mock.patch.object(fd.Path, 'read_text',
                                        lambda *a, **k: console):
            g = fd.read_status_groups(['console.log'])
        self.assertTrue(g['in_frame_both'])

    def test_no_group_trace_is_unknown_not_false(self):
        self.assertIsNone(fd.read_status_groups([])['in_frame_both'])

    def test_undeclared_provenance_never_matches(self):
        self.assertEqual('cannot-verify', fd.combine_verdict(
            [{'verdict': 'match'}], 'undeclared'))


class VerdictCombinationTest(unittest.TestCase):
    def test_mixed_never_matches(self):
        self.assertEqual('differ', fd.combine_verdict(
            [{'verdict': 'match'}, {'verdict': 'differ'}], 'declared'))
        self.assertEqual('cannot-verify', fd.combine_verdict(
            [{'verdict': 'match'}, {'verdict': 'cannot-verify'}], 'declared'))
        self.assertEqual('flat-surface', fd.combine_verdict(
            [{'verdict': 'match'}, {'verdict': 'flat-surface'}], 'declared'))

    def test_all_match_is_match(self):
        self.assertEqual('match', fd.combine_verdict(
            [{'verdict': 'match'}], 'declared'))

    def test_refused_wins(self):
        self.assertEqual('refused', fd.combine_verdict(
            [{'verdict': 'match'}], 'bridged'))

    def test_unprovenanced_is_never_a_match(self):
        # an undeclared capture is still reported, but its own verdict stays
        # cannot-verify; the sidecar provenance records why.
        prov = fd.read_provenance([])
        verdict, problems = fd.provenance_verdict(prov)
        self.assertEqual('undeclared', verdict)
        self.assertTrue(any('provenance undeclared' in p for p in problems))


class MetricTest(unittest.TestCase):
    def test_ink_predicate(self):
        self.assertTrue(fd.is_ink((250, 250, 250)))
        self.assertFalse(fd.is_ink((16, 32, 64)))
        self.assertTrue(fd.is_ink((200, 200, 40)))

    def test_screen_blue(self):
        self.assertTrue(fd.is_screen_blue((39, 52, 96)))
        self.assertFalse(fd.is_screen_blue((40, 140, 40)))
        self.assertFalse(fd.is_screen_blue((3, 5, 8)))

    def test_resample_area_for_upscale_and_downscale(self):
        img = fd._synth(4, 2, bg=(0, 0, 0))
        fd._fill(img, 0, 0, 2, 2, (255, 255, 255))
        up = img.resample(8, 4)
        self.assertEqual((8, 4), (up.w, up.h))
        self.assertEqual((255, 255, 255), up.rows[0][0])
        self.assertEqual((0, 0, 0), up.rows[0][7])
        down = img.resample(2, 1)
        self.assertEqual((2, 1), (down.w, down.h))

    def test_content_x_finds_bar_margins(self):
        img = fd._synth(fd.SURFACE_W, fd.SURFACE_H)
        for y in range(380, 700, 60):
            fd._fill(img, 40, y, 280, y + 20, (240, 240, 240))
            fd._fill(img, 1640, y, 1880, y + 20, (240, 240, 240))
        a, b, q = fd.content_x_from_capture(img)
        self.assertAlmostEqual(a, 40 / fd.SURFACE_W, places=3)
        self.assertAlmostEqual(b, 40 / fd.SURFACE_W, places=3)
        self.assertGreater(q, 0.0)

    def test_content_x_empty_bars(self):
        a, b, q = fd.content_x_from_capture(fd._synth(fd.SURFACE_W, fd.SURFACE_H))
        self.assertIsNone(a)
        self.assertEqual(0.0, q)

    def test_self_test_entrypoint(self):
        r = run_tool('--self-test')
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn('SELFTEST PASS', r.stdout)


class ReportReproducibleTest(unittest.TestCase):
    def test_report_is_current(self):
        # --write-report then --check must be a no-op; the committed report is
        # regenerated from the model and the capture set.
        before = REPORT.read_bytes()
        r = run_tool('--write-report')
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertEqual(before, REPORT.read_bytes())
        r2 = run_tool('--check')
        self.assertEqual(0, r2.returncode, r2.stderr)

    def test_capture_set_is_empty_or_valid(self):
        data = json.loads(SET.read_text())
        self.assertEqual(1, data['schema'])
        for e in data['captures']:
            self.assertIn('capture_id', e)
            self.assertIn('screen', e)
            self.assertIn('sidecar', e)


if __name__ == '__main__':
    unittest.main()
