"""Offline wiring tests: the per-app tour is reachable from the witnesses.

No QEMU, no guest. These pin the glue that the walker tests cannot:
the witness's plan loader, the token-paired ask helper (echo vs output), the
capture verifier, and the runner's summary finalisation.
"""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import screen_tour_run as RUN


class PlanLoaderTests(unittest.TestCase):
    def setUp(self):
        import six_tile_witness as SIX
        self.SIX = SIX
        import screen_tour_plan as PLAN
        self.plan_path = SIX.ROOT / PLAN.PLAN_JSON

    def test_every_app_has_a_root_and_matching_stream(self):
        import screen_tour_plan as PLAN
        plan = json.loads(self.plan_path.read_text())
        for app in PLAN.APP_ORDER:
            entry = plan['apps'][app]
            self.assertEqual(PLAN.APPS[app]['stream'], entry['stream'], app)
            self.assertEqual(1, len(entry['roots']), app)
            self.assertTrue(entry['roots'][0].endswith('SkinLogic.qml'), app)

    def test_prerequisites_are_present_and_name_their_contract(self):
        import screen_tour_plan as PLAN
        plan = json.loads(self.plan_path.read_text())
        for app in PLAN.APP_ORDER:
            items = plan['apps'][app]['prerequisites']
            self.assertTrue(items, app)
            for item in items:
                self.assertTrue(item['service'])
                self.assertTrue(item['env'] or 'no knob' in item['mock'])
                self.assertTrue(item['note'])

    def test_stream_mismatch_fails_closed(self):
        # build_app_tour compares the plan's stream to the booted tile.
        import screen_tour_witness as W
        args = SimpleNamespace(run_app='settings', evidence=None)
        with self.assertRaises(SystemExit):
            W.run_app(_Parser(), args)


class _Parser:
    def error(self, message):
        raise SystemExit(message)


class InheritedGateTests(unittest.TestCase):
    def test_outer_gate_is_reported(self):
        import screen_tour_witness as W
        self.assertIsNone(W.inherited_gate({}))
        self.assertIsNone(W.inherited_gate({'NAC_QEMU_GATE_HELD': '0'}))
        self.assertEqual('1', W.inherited_gate({'NAC_QEMU_GATE_HELD': '1'}))

    def test_boot_modes_refuse_an_inherited_gate(self):
        import screen_tour_witness as W
        for argv in (['--run', '--screen', 'SETTINGS_0014SkinLogic.qml'],
                     ['--run-app', 'settings']):
            with self.subTest(argv=argv), tempfile.TemporaryDirectory() as tmp:
                evidence = Path(tmp) / 'ev'
                err = io.StringIO()
                with mock.patch.dict(os.environ, {'NAC_QEMU_GATE_HELD': '1'}), \
                        mock.patch.object(sys, 'argv',
                                          ['screen_tour_witness.py'] + argv
                                          + ['--evidence', str(evidence)]), \
                        contextlib.redirect_stderr(err), \
                        self.assertRaises(SystemExit):
                    W.main()
                self.assertIn('qemu_gate', err.getvalue())
                self.assertFalse(evidence.exists(),
                                 'the guard must refuse before creating evidence')


class AskTests(unittest.TestCase):
    def setUp(self):
        import six_tile_witness as SIX
        self.SIX = SIX

    def test_echo_is_not_output(self):
        console = {'text': ''}
        sent = []
        ask = self.SIX.AppTourAsk(sent.append, lambda: console['text'])
        self.assertIsNone(ask('lines', '/tmp/app.log'))
        # The guest echoed the command line: no token block, no answer.
        console['text'] = 'echo TOURAPP_lines_1_1; wc -l < /tmp/app.log 2>/dev/null; echo TOURAPP_lines_1_1_END\n'
        self.assertIsNone(ask('lines', '/tmp/app.log'))
        self.assertEqual(1, len(sent), 'one outstanding command at a time')

    def test_complete_block_is_the_answer(self):
        console = {'text': ''}
        sent = []
        ask = self.SIX.AppTourAsk(sent.append, lambda: console['text'])
        self.assertIsNone(ask('lines', '/tmp/app.log'))
        token = sent[0].split('echo ', 1)[1].split(';', 1)[0]
        console['text'] = f'{token}\n42\n{token}_END\n'
        self.assertEqual('42', ask('lines', '/tmp/app.log').strip())

    def test_tail_command_uses_the_log_window(self):
        sent = []
        ask = self.SIX.AppTourAsk(sent.append, lambda: '')
        ask('tail', ('/tmp/nac-tile-apps/phone.log', 101))
        self.assertIn('tail -n +101 /tmp/nac-tile-apps/phone.log', sent[0])
        self.assertIn('NAC_HMI_TRACE requestShow', sent[0])
        self.assertIn('NAC_TOUR_GL_FRAME', sent[0])


class CaptureTests(unittest.TestCase):
    def _frame(self, seq=3, pixels=b'\x10\x20\x30' * (1920 * 720)):
        from rt_viewer import Frame
        return Frame(seq, 1920, 720, pixels)

    def test_capture_marks_png_only_when_bytes_reverify(self):
        import six_tile_witness as SIX
        frame = self._frame()
        with tempfile.TemporaryDirectory() as directory:
            step = RUN.Step(screen='a/SETTINGS_0002SkinLogic.qml', title='t',
                            parent='a/SETTINGS_0001SkinLogic.qml',
                            control_id='x', rect=[0, 0, 10, 10], action='requestShow(X)')
            record = SIX.app_tour_capture(directory, step, frame, 1)
            self.assertEqual(RUN.__dict__['FRAME_W'], frame.width)
            self.assertEqual(1920, frame.width)
            self.assertIsNotNone(record['png'], record.get('detail'))
            self.assertEqual(record['sha256'], record['ppm_sha256'])
            self.assertGreater(record['nonblack'], 0)
            self.assertTrue((Path(directory) / '01-SETTINGS_0002SkinLogic' / 'screen.png').is_file())

    def test_a_frame_that_does_not_hash_is_not_evidence(self):
        import six_tile_witness as SIX
        frame = self._frame()
        with tempfile.TemporaryDirectory() as directory:
            step = RUN.Step(screen='a/SETTINGS_0002SkinLogic.qml', title='t',
                            parent='a/SETTINGS_0001SkinLogic.qml',
                            control_id='x', rect=[0, 0, 10, 10], action='requestShow(X)')
            record = SIX.app_tour_capture(directory, step, frame, 1)
            self.assertIsNotNone(record['png'])
            # Corrupt the saved PPM behind the record: re-verification must
            # catch it (the walker hashes the file it saves).
            ppm = Path(directory) / '01-SETTINGS_0002SkinLogic' / 'screen.ppm'
            data = bytearray(ppm.read_bytes())
            data[-1] ^= 0xFF
            ppm.write_bytes(bytes(data))
            saved = RUN.ppm_sha256(ppm)
        self.assertNotEqual(record['sha256'], saved[2],
                            'a tampered PPM must not re-hash to the frame')


class SummaryFinalisationTests(unittest.TestCase):
    def test_incomplete_walk_never_passes(self):
        summary = RUN.summarise('settings', [], [], {'root': 'a/S.root.qml'})
        self.assertFalse(summary['pass'])
        summary = RUN.summarise('settings',
                                [{'screen': 'a/S_1.qml', 'verdict': 'open',
                                  'status': 'open'}],
                                [{'screen': 'a/S_2.qml', 'reason': 'x'}],
                                {'root': 'a/S.root.qml'})
        self.assertFalse(summary['pass'], 'a skipped screen is not an open one')
        self.assertEqual(1, summary['counts']['exception'])

    def test_honesty_flags_always_false(self):
        summary = RUN.summarise('nav', [], [], {})
        self.assertFalse(summary['vehicle_tested'])
        self.assertFalse(summary['installable'])
        self.assertFalse(summary['installability_verified'])


if __name__ == '__main__':
    unittest.main()
