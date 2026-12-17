"""Offline tests for the climate control setSignals write-delta observation.

The G4 interactive-control half "click -> real state delta through the real
service path" is observed through the mock sensor server's own marker
``NAC_MOCK_VEHICLE_SET call=<n> n=<written> total=<stored>`` (the helper
stores every client setSignals write, emulator-rt/guest-src/
nac_mock_vehicle.c store_signal_list). The contract these tests pin:

  * the observation is computed from the helper's markers only, never
    synthesised - no marker means UNOBSERVED, never "no writes";
  * the helper rate-limits the marker (first 5 calls, then every 50th,
    unless verbose), so a quiet window is `no_post_click_marker`, not a
    negative result;
  * `total` (the stored-write table size) is monotonic within one helper
    lifetime: a decrease means the helper restarted and the comparison is
    void (`table_reset`);
  * the observation never claims a control state and never changes the
    witness verdict (state stays no-claim);
  * the witness wires the observation into its opt-in control path: a
    pre-click console baseline is captured before the burst and the delta
    lines are appended to the same control evidence file.

Run: python3 -m unittest tests.test_climate_state_delta
"""
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import climate_state_delta as csd  # noqa: E402
import climate_witness  # noqa: E402


def console(*lines):
    return '\n'.join(lines) + ('\n' if lines else '')


SET = 'NAC_MOCK_VEHICLE_SET call=%d n=%d total=%d'


class MarkerParsing(unittest.TestCase):
    def test_no_markers_is_unobserved_not_zero(self):
        snap = csd.snapshot(console('NAC_MOCK_VEHICLE_STARTED pid=41',
                                    'some other line'))
        self.assertEqual(snap['markers'], 0)
        self.assertIsNone(snap['total'])
        self.assertIsNone(snap['call'])

    def test_markers_parse_in_order(self):
        text = console(SET % (1, 2, 2), 'noise', SET % (2, 1, 3),
                       SET % (50, 4, 7))
        self.assertEqual(csd.set_markers(text),
                         [(1, 2, 2), (2, 1, 3), (50, 4, 7)])
        snap = csd.snapshot(text)
        self.assertEqual(snap['markers'], 3)
        self.assertEqual(snap['call'], 50)
        self.assertEqual(snap['total'], 7)

    def test_malformed_lines_are_ignored(self):
        text = console('NAC_MOCK_VEHICLE_SET call=x n=1 total=2',
                       'NAC_MOCK_VEHICLE_SET call=1 n=1',
                       'NAC_MOCK_VEHICLE_SETT call=1 n=1 total=2',
                       SET % (3, 1, 4))
        self.assertEqual(csd.set_markers(text), [(3, 1, 4)])


class DeltaObservation(unittest.TestCase):
    def test_both_sides_quiet_is_unobserved(self):
        obs = csd.observe_delta(console('a'), console('a', 'b'))
        self.assertEqual(obs['status'], 'unobserved')
        self.assertIsNone(obs['stores_delta'])

    def test_only_pre_click_markers_is_no_post_click_marker(self):
        obs = csd.observe_delta(console(SET % (1, 1, 1)),
                                console(SET % (1, 1, 1), 'click happened'))
        self.assertEqual(obs['status'], 'no_post_click_marker')

    def test_only_post_click_markers_is_no_baseline(self):
        obs = csd.observe_delta(console('boot noise'),
                                console(SET % (2, 1, 2)))
        self.assertEqual(obs['status'], 'no_pre_click_baseline')

    def test_growing_total_is_an_observed_write_delta(self):
        before = console(SET % (1, 1, 1), SET % (2, 1, 2))
        after = console(SET % (1, 1, 1), SET % (2, 1, 2), SET % (3, 2, 4))
        obs = csd.observe_delta(before, after)
        self.assertEqual(obs['status'], 'write_delta_observed')
        self.assertEqual(obs['stores_delta'], 2)
        self.assertEqual(obs['calls_delta'], 1)
        self.assertEqual(obs['total_before'], 2)
        self.assertEqual(obs['total_after'], 4)

    def test_unchanged_total_is_no_new_stores(self):
        before = console(SET % (1, 1, 1))
        after = console(SET % (1, 1, 1), SET % (2, 0, 1))
        obs = csd.observe_delta(before, after)
        self.assertEqual(obs['status'], 'no_new_stores')
        self.assertEqual(obs['stores_delta'], 0)

    def test_decreasing_total_is_a_void_comparison(self):
        # Helper restarted mid-run: the console kept growing (the after list
        # extends the before list) but the new helper's table is smaller.
        before = console(SET % (5, 1, 9))
        after = console(SET % (5, 1, 9), SET % (1, 1, 2))
        obs = csd.observe_delta(before, after)
        self.assertEqual(obs['status'], 'table_reset')
        self.assertEqual(obs['stores_delta'], -7)

    def test_rotated_console_is_a_void_comparison(self):
        # The after-text marker list does not extend the before-text list
        # (the console was truncated between the two reads).
        before = console(SET % (1, 1, 1), SET % (2, 1, 2))
        after = console(SET % (9, 1, 9))
        obs = csd.observe_delta(before, after)
        self.assertEqual(obs['status'], 'console_rotated')
        self.assertIsNone(obs['stores_delta'])

    def test_rate_limited_gap_still_compares_totals(self):
        # call jumps 5 -> 50 because only every 50th call is logged; the
        # stored-table totals are still exact at each logged line.
        before = console(SET % (5, 1, 5))
        after = console(SET % (5, 1, 5), SET % (50, 3, 8))
        obs = csd.observe_delta(before, after)
        self.assertEqual(obs['status'], 'write_delta_observed')
        self.assertEqual(obs['stores_delta'], 3)
        self.assertEqual(obs['calls_delta'], 45)


class EvidenceLines(unittest.TestCase):
    def test_lines_carry_the_no_claim_contract(self):
        obs = csd.observe_delta(console(SET % (1, 1, 1)),
                                console(SET % (1, 1, 1), SET % (2, 1, 2)))
        lines = csd.format_lines(obs, '02-climate')
        self.assertEqual(len(lines), 2)
        self.assertIn('status=write_delta_observed', lines[0])
        self.assertIn('tag=02-climate', lines[0])
        self.assertIn('stores_delta=1', lines[0])
        self.assertIn('state=no-claim', lines[1])
        self.assertIn('claim=none', lines[1])

    def test_absent_values_render_as_dash(self):
        obs = csd.observe_delta('', '')
        line = csd.format_lines(obs, 't')[0]
        self.assertIn('status=unobserved', line)
        self.assertIn('total_before=-', line)
        self.assertIn('stores_delta=-', line)

    def test_cli_reads_two_logs(self):
        with tempfile.TemporaryDirectory() as td:
            b = Path(td) / 'before.log'
            a = Path(td) / 'after.log'
            b.write_text(console(SET % (1, 1, 1)))
            a.write_text(console(SET % (1, 1, 1), SET % (2, 1, 2)))
            rc = csd.main(['--before', str(b), '--after', str(a),
                           '--tag', 'x'])
            self.assertEqual(rc, 0)

    def test_cli_table_reset_exits_nonzero(self):
        with tempfile.TemporaryDirectory() as td:
            b = Path(td) / 'before.log'
            a = Path(td) / 'after.log'
            b.write_text(console(SET % (5, 1, 9)))
            a.write_text(console(SET % (5, 1, 9), SET % (1, 1, 2)))
            rc = csd.main(['--before', str(b), '--after', str(a)])
            self.assertEqual(rc, 1)


class WitnessWiring(unittest.TestCase):
    """The witness must actually capture the baseline and append the delta."""

    def setUp(self):
        self.src = (REPO / 'tools' / 'climate_witness.py').read_text()

    def test_witness_imports_the_helper(self):
        self.assertIn('import climate_state_delta', self.src)

    def test_baseline_is_captured_before_the_burst(self):
        # The pre-click console snapshot must be taken before control_step
        # queues the burst, inside the opt-in control branch.
        branch = self.src.index("if control is not None:")
        step = self.src.index('control_step(', branch)
        baseline = self.src.index("state['pre_click_console'] = console()",
                                  branch)
        self.assertLess(branch, baseline)
        self.assertLess(baseline, step)

    def test_delta_is_appended_after_the_verdict(self):
        finish = self.src.index('def finish_state_delta')
        body = self.src[finish:]
        self.assertIn('climate_state_delta.observe_delta', body)
        self.assertIn("climate-control-{tag}.txt", body)
        call = self.src.index('finish_state_delta(', self.src.index(
            'verdict = finish_control('))
        self.assertIn("state.get('pre_click_console')", self.src[call:call + 200])

    def test_verdict_semantics_are_unchanged(self):
        # The observation must not touch the claim logic: state stays
        # no-claim and the delivered rule keeps its three facts.
        self.assertIn("'state': 'no-claim'", self.src)
        self.assertIn('def control_verdict(', self.src)

    def test_finish_state_delta_appends_to_the_control_file(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            (out / 'climate-control-02-climate.txt').write_text('seed\n')
            obs = climate_witness.finish_state_delta(
                console(SET % (1, 1, 1)),
                console(SET % (1, 1, 1), SET % (2, 1, 2)),
                out, '02-climate')
            self.assertEqual(obs['status'], 'write_delta_observed')
            text = (out / 'climate-control-02-climate.txt').read_text()
            self.assertTrue(text.startswith('seed\n'))
            self.assertIn('CLIMATE CONTROL_STATE_DELTA', text)
            self.assertIn('status=write_delta_observed', text)


if __name__ == '__main__':
    unittest.main()
