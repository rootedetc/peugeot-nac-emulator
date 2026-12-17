#!/usr/bin/env python3
"""Offline tests for tools/internet_verdict.py — no QEMU, no evidence edits.

Pins the fail-closed mapping of a G6 run directory to the lane verdict file
that tools/acceptance_aggregate.py's g6 lane consumes
(notes/wifi-mock-run-2026-12-07.md §7 is the source of the rules):

  * every acceptance link present (mock owned, call+reply, shipped-client
    acceptance, all three aggregator markers in the cited console) -> PASS,
    and the aggregator's g6 lane accepts that file as PASS end-to-end;
  * a shipped-client rejection line ("Can't get wifi status ... is invalid")
    -> FAIL, and the aggregator maps that FAIL through unchanged;
  * a mock that owned the name and answered but was never accepted by the
    app (no sgnGetStatus line) -> NO_CLAIM, never PASS;
  * aggregator markers split across console + sidecar -> never PASS (the
    aggregator only reads the ONE cited console file);
  * an empty run dir -> NO_CLAIM with console='' (fail-closed, never crash);
  * --write emits the file, refuses to overwrite without --force, and the
    honesty invariants are always false in the written JSON.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import internet_verdict as iv  # noqa: E402

CONSOLE_PASS = """\
NAC_TILE_APP_LAUNCH tile=apps pid=42 port=5560 bin=/usr/bin/ovip/Conn/InternetApplication
NAC_WIFI_MOCK_NAME_OWNED name=com.contiautomotive.WIFI.MgrService members=33
NAC_WIFI_MOCK_CALL n=1 member=GetStatus sig= args=- nargs=0
NAC_WIFI_MOCK_REPLY n=1 member=GetStatus out=a{sv}
CWifiManagerService::sltGetStatusReplyReceived:emitting sgnGetStatus: status
InternetHMIMain start
com.ovip.hmi.internet.InternetDataService registered
"""


def write_run(run: Path, console_name='console.log', console_text=CONSOLE_PASS,
              sidecar=None):
    run.mkdir(parents=True, exist_ok=True)
    (run / console_name).write_text(console_text)
    if sidecar is not None:
        sub = run / 'guest-logs'
        sub.mkdir(exist_ok=True)
        (sub / 'nac-wifi-mock.log').write_text(sidecar)
    return run


class InternetVerdictTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='internet-verdict-test-'))

    def test_all_links_present_is_pass(self):
        run = write_run(self.tmp / 'internet-run1')
        v = iv.judge(run)
        self.assertEqual('PASS', v['verdict'])
        self.assertEqual('console.log', Path(v['console']).name)
        self.assertFalse(v['vehicle_tested'])
        self.assertFalse(v['installable'])
        self.assertFalse(v['installability_verified'])

    def test_verdict_file_is_accepted_by_the_aggregator(self):
        # End-to-end: the file this tool writes is the file the g6 lane reads.
        run = write_run(self.tmp / 'evidence' / 'internet-run1')
        out = run / 'internet-verdict.json'
        rc = subprocess.run(
            [sys.executable, str(ROOT / 'tools/internet_verdict.py'),
             str(run), '--write'],
            capture_output=True, text=True)
        self.assertEqual(0, rc.returncode, rc.stderr)
        data = json.loads(out.read_text())
        self.assertEqual('PASS', data['verdict'])
        sys.path.insert(0, str(ROOT / 'tools'))
        import acceptance_aggregate as A
        A._CURRENT_ROOTS = [self.tmp / 'evidence']
        try:
            row = A.g_lane_verdict(
                'g6', 'x',
                A._lane_globs([self.tmp / 'evidence'], {}, 'g6',
                              A.G6_FILES, A.LANE_HINTS['g6']),
                ('internet', ('verdict', 'evidence', 'console')),
                markers=('InternetHMIMain', 'NAC_TILE_APP_LAUNCH tile=apps',
                         'InternetDataService'),
                globs_hint='<root>/<dir matching internet>/verdict.json')
        finally:
            A._CURRENT_ROOTS = []
        self.assertEqual('PASS', row.verdict)

    def test_client_rejection_is_fail_even_with_everything_else(self):
        text = CONSOLE_PASS + \
            "CWifiManagerService::sltGetStatusReplyReceived Can't get wifi " \
            'status since dbus reply for GetStatus() is invalid\n'
        run = write_run(self.tmp / 'internet-run2', console_text=text)
        self.assertEqual('FAIL', iv.judge(run)['verdict'])

    def test_rejection_fail_maps_through_the_aggregator(self):
        text = CONSOLE_PASS + \
            "CWifiManagerService::sltGetStatusReplyReceived Can't get wifi " \
            'status since dbus reply for GetStatus() is invalid\n'
        run = write_run(self.tmp / 'evidence' / 'internet-run3',
                        console_text=text)
        rc = subprocess.run(
            [sys.executable, str(ROOT / 'tools/internet_verdict.py'),
             str(run), '--write'],
            capture_output=True, text=True)
        self.assertEqual(0, rc.returncode, rc.stderr)
        sys.path.insert(0, str(ROOT / 'tools'))
        import acceptance_aggregate as A
        A._CURRENT_ROOTS = [self.tmp / 'evidence']
        try:
            row = A.g_lane_verdict(
                'g6', 'x',
                A._lane_globs([self.tmp / 'evidence'], {}, 'g6',
                              A.G6_FILES, A.LANE_HINTS['g6']),
                ('internet', ('verdict', 'evidence', 'console')),
                markers=('InternetHMIMain', 'NAC_TILE_APP_LAUNCH tile=apps',
                         'InternetDataService'))
        finally:
            A._CURRENT_ROOTS = []
        self.assertEqual('FAIL', row.verdict)

    def test_mock_answered_but_app_never_accepted_is_no_claim(self):
        text = CONSOLE_PASS.replace(
            'CWifiManagerService::sltGetStatusReplyReceived:emitting '
            'sgnGetStatus: status\n', '')
        run = write_run(self.tmp / 'internet-run4', console_text=text)
        v = iv.judge(run)
        self.assertEqual('NO_CLAIM', v['verdict'])
        self.assertIn('client_accepted', v['reason'])

    def test_split_markers_never_pass(self):
        # The aggregator only reads the ONE cited console file; a marker that
        # only exists in the mock sidecar must not produce a PASS.
        run = write_run(self.tmp / 'internet-run5',
                        console_text=CONSOLE_PASS.replace(
                            'InternetHMIMain start\n', ''),
                        sidecar='InternetHMIMain start\n')
        v = iv.judge(run)
        self.assertEqual('NO_CLAIM', v['verdict'])
        self.assertFalse(v['checks']['aggregator_markers'])

    def test_empty_run_dir_is_fail_closed_no_claim(self):
        run = self.tmp / 'internet-empty'
        run.mkdir()
        v = iv.judge(run)
        self.assertEqual('NO_CLAIM', v['verdict'])
        self.assertEqual('', v['console'])

    def test_gzip_console_is_read_and_cited(self):
        import gzip
        run = self.tmp / 'internet-run6'
        run.mkdir()
        with gzip.open(run / 'console-final-end.log.gz', 'wt') as f:
            f.write(CONSOLE_PASS)
        v = iv.judge(run)
        self.assertEqual('PASS', v['verdict'])
        self.assertEqual('console-final-end.log.gz', Path(v['console']).name)

    def test_console_exit_dump_is_read_and_cited(self):
        # The 2026-12-10 slot4 shape: the guest exited before the final dump,
        # so the only console with content was console-exit.log.gz and the
        # 0-byte console-final-end.log.gz won the fallback. The exit dump is
        # now a candidate, so such a run is judged from its real console.
        import gzip
        run = self.tmp / 'internet-run9'
        run.mkdir()
        with gzip.open(run / 'console-exit.log.gz', 'wt') as f:
            f.write(CONSOLE_PASS)
        (run / 'console-final-end.log.gz').write_bytes(b'')  # the empty dump
        v = iv.judge(run)
        self.assertEqual('PASS', v['verdict'])
        self.assertEqual('console-exit.log.gz', Path(v['console']).name)

    def test_truncated_gz_console_is_fail_closed_never_crash(self):
        # A 0-byte .gz raises EOFError (not OSError): unreadable must mean
        # fail-closed NO_CLAIM, never an exception, with the sidecar still read
        # (the slot4 dir's exact console shape, minus its exit dump).
        run = self.tmp / 'internet-run10'
        run.mkdir()
        (run / 'console-final-end.log.gz').write_bytes(b'')
        sub = run / 'guest-logs'
        sub.mkdir()
        (sub / 'nac-wifi-mock.log').write_text(
            'NAC_WIFI_MOCK_NAME_OWNED name=com.contiautomotive.WIFI.MgrService\n')
        v = iv.judge(run)
        self.assertEqual('NO_CLAIM', v['verdict'])
        self.assertFalse(v['checks']['aggregator_markers'])
        self.assertTrue(v['checks']['mock_owned'])

    def test_explicit_console_name_is_cited(self):
        # The six_tile_witness finish hook judges the evidence dir with the
        # dump the run actually ended with (console-<tag>-end.log), which is
        # not always one of the canonical names.
        run = self.tmp / 'internet-run11'
        run.mkdir()
        (run / 'console-guest-exit-end.log').write_text(CONSOLE_PASS)
        v = iv.judge(run, console_name='console-guest-exit-end.log')
        self.assertEqual('PASS', v['verdict'])
        self.assertEqual('console-guest-exit-end.log',
                         Path(v['console']).name)

    def test_write_refuses_to_overwrite_without_force(self):
        run = write_run(self.tmp / 'internet-run7')
        out = run / 'internet-verdict.json'
        for _ in range(2):
            rc = subprocess.run(
                [sys.executable, str(ROOT / 'tools/internet_verdict.py'),
                 str(run), '--write'],
                capture_output=True, text=True)
        self.assertNotEqual(0, rc.returncode)
        self.assertIn('--force', rc.stderr)
        # --force overwrites.
        rc = subprocess.run(
            [sys.executable, str(ROOT / 'tools/internet_verdict.py'),
             str(run), '--write', '--force'],
            capture_output=True, text=True)
        self.assertEqual(0, rc.returncode, rc.stderr)
        self.assertEqual('PASS', json.loads(out.read_text())['verdict'])

    def test_check_exit_status_tracks_the_verdict(self):
        run = write_run(self.tmp / 'internet-run8')
        good = subprocess.run(
            [sys.executable, str(ROOT / 'tools/internet_verdict.py'),
             str(run), '--check'], capture_output=True, text=True)
        self.assertEqual(0, good.returncode)
        empty = self.tmp / 'internet-run8-empty'
        empty.mkdir()
        bad = subprocess.run(
            [sys.executable, str(ROOT / 'tools/internet_verdict.py'),
             str(empty), '--check'], capture_output=True, text=True)
        self.assertEqual(2, bad.returncode)


if __name__ == '__main__':
    unittest.main()
