#!/usr/bin/env python3
"""Offline tests for the climate witness's end-of-run guest evidence.

The climate lane used to read only the console `NAC_TILE_CLIMATE_REPORT`
channel, so the climate app log (and with it every `Received signal
<ST_CLIM_*_CFG>` line outside the report's tail) was lost at teardown, and the
G4 owner pid vs launcher pid delta (a3: 3187 vs 3179) was never read back.

Two things are tested here, no QEMU and no guest:

  * the guest side: nac-evidence.sh's `climate` mode exists, is read-only, and
    answers with the owner /proc block plus the B13/B19 framed export;
  * the host side: climate_witness parses the owner pid, builds the one short
    dump command, and hands the console to the established collector, which
    writes verified files only (a frame that does not verify writes nothing).

The witness wiring itself (a call on every exit path) is checked against the
source, like tests/test_climate_b8.py does for its env contract.
"""
import base64
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import climate_witness as CW  # noqa: E402

EVIDENCE_SH = (REPO / 'emulator-rt' / 'guest' / 'nac-evidence.sh').read_text()
WITNESS = (REPO / 'tools' / 'climate_witness.py').read_text()

SERVICE = 'com.ovip.hmi.ClimateService'
# Verbatim shapes from evidence/wave5-climate-b4-a3-2026-12-09/.
OWNER_LINE = ('NAC_TILE_CLIMATE_OWNER name=%s owned=1' % SERVICE)
OWNER_PID_LINE = ('NAC_TILE_CLIMATE_OWNER_PID name=%s    uint32 3187'
                  % SERVICE)
OWNER_BLOCK = (
    'SIX_CLIMATE_OWNER_BLOCK\n'
    'SIX_CLIMATE_OWNER_PID pid=3187\n'
    'SIX_CLIMATE_LAUNCH_PID pid=3179\n'
    'SIX_CLIMATE_PROC pid=3187\n'
    'cmdline=/usr/bin/ovip/Vehicle/ClimateApplication/ClimateApplication '
    '-platform minimalegl\n'
    'comm=ClimateApplicat\n'
    'status State:\tS (sleeping)\n'
    'status Pid:\t3187\n'
    'status PPid:\t3179\n'
    'SIX_CLIMATE_PROC_END pid=3187\n'
    'SIX_CLIMATE_PROC pid=3179\n'
    'cmdline=/bin/sh /tmp/nac/nac-tile-apps.sh start climate\n'
    'comm=sh\n'
    'status PPid:\t1201\n'
    'SIX_CLIMATE_PROC_END pid=3179\n'
    'SIX_CLIMATE_OWNER_BLOCK_END\n')


def app_frame(data: bytes, name: str = 'climate.log',
              source: str = '/tmp/nac-tile-apps/climate.log',
              chunk: int = 400) -> str:
    """One guest-format app-log frame + its SIX_APP_LOG_SOURCE line."""
    b64 = base64.b64encode(data).decode()
    parts = [b64[i:i + chunk] for i in range(0, len(b64), chunk)]
    lines = [f"SIX_APP_LOG_SOURCE name={name} path={source}",
             f"SIX_GUEST_LOG_BEGIN name={name} file_bytes={len(data)} "
             f"export_bytes={len(data)} truncated=0 "
             f"sha256={hashlib.sha256(data).hexdigest()}"]
    lines += [f"SIX_GUEST_LOG_DATA name={name} seq={i:04d} {p}"
              for i, p in enumerate(parts)]
    lines.append(f"SIX_GUEST_LOG_END name={name} status=ok")
    return '\n'.join(lines) + '\n'


class GuestClimateMode(unittest.TestCase):
    def block(self) -> str:
        start = EVIDENCE_SH.index('climate)\n')
        end = EVIDENCE_SH.index('\n    ;;\n', start) + len('\n    ;;\n')
        return EVIDENCE_SH[start:end]

    def test_mode_is_documented_and_has_the_owner_block(self):
        self.assertIn('climate <pid>', EVIDENCE_SH)
        self.assertIn('finish|timeout|home|climate|nav', EVIDENCE_SH)
        block = self.block()
        self.assertIn('echo SIX_CLIMATE_OWNER_BLOCK', block)
        self.assertIn('echo SIX_CLIMATE_OWNER_BLOCK_END', block)

    def test_reads_both_pids_from_proc_read_only(self):
        block = self.block()
        self.assertIn('$WORK/climate.pid', block)
        self.assertIn('/proc/$_cp/cmdline', block)
        self.assertIn("tr '\\000' ' '", block)
        self.assertIn('/proc/$_cp/comm', block)
        self.assertIn('/proc/$_cp/status', block)
        # A non-numeric argument must never reach a /proc path.
        self.assertIn("*[!0-9]*", block)
        # Read-only: no write/redirect target inside the block.
        for bad in ('>"/proc', 'rm -', 'kill ', 'tee '):
            self.assertNotIn(bad, block)

    def test_exports_the_app_and_mock_logs_before_the_ack(self):
        block = self.block()
        self.assertIn('app_logs_block "$TILE"', block)
        self.assertIn('guest_logs_block', block)
        self.assertLess(block.index('guest_logs_block'),
                        block.index('echo SIX_CLIMATE_LOGS_DONE'))


class OwnerParsing(unittest.TestCase):
    def test_reads_the_pid_from_the_owner_pid_line(self):
        self.assertEqual(CW.owner_pid(OWNER_LINE + '\n' + OWNER_PID_LINE), 3187)

    def test_newest_owner_pid_wins(self):
        text = ('NAC_TILE_CLIMATE_OWNER_PID name=%s uint32 3120\n%s'
                % (SERVICE, OWNER_PID_LINE))
        self.assertEqual(CW.owner_pid(text), 3187)

    def test_no_line_is_none_never_zero(self):
        self.assertIsNone(CW.owner_pid(''))
        self.assertIsNone(CW.owner_pid(OWNER_LINE))
        # The a2/a3 pre-fix shape: the ownership line itself, no uint32.
        self.assertIsNone(CW.owner_pid(
            'NAC_TILE_CLIMATE_OWNER_PID name=%s\n' % SERVICE))

    def test_complete_block_is_returned_verbatim(self):
        got = CW.owner_block('noise\n' + OWNER_BLOCK)
        self.assertEqual(got, OWNER_BLOCK.splitlines())

    def test_end_marker_is_not_mistaken_for_a_begin(self):
        # SIX_CLIMATE_OWNER_BLOCK_END starts with the BEGIN token: a plain
        # substring search would treat a lone END line as a truncated BEGIN.
        self.assertIsNone(CW.owner_block('SIX_CLIMATE_OWNER_BLOCK_END\n'))

    def test_truncated_block_is_none(self):
        cut = OWNER_BLOCK[:OWNER_BLOCK.index('SIX_CLIMATE_OWNER_BLOCK_END')]
        self.assertIsNone(CW.owner_block(cut))

    def test_command_is_short_and_carries_the_pid(self):
        cmd = CW.climate_evidence_command(3187)
        self.assertEqual(
            cmd, 'SIX_APP_LOG_TILES=climate sh /tmp/nac/nac-evidence.sh '
                 'climate 3187')
        self.assertLess(len(cmd), 80)   # mailbox line, not a dump
        self.assertEqual(CW.climate_evidence_command(None),
                         'SIX_APP_LOG_TILES=climate sh /tmp/nac/nac-evidence.sh '
                         'climate')


class Collect(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ev = Path(self.tmp.name)
        self.sent = []
        self.console_text = ''

    def tearDown(self):
        self.tmp.cleanup()

    def console(self):
        return self.console_text

    def send(self, text):
        self.sent.append(text)

    def run_collect(self, *, alive=True, wait=0.05, retry_wait=0.05, tag='t'):
        poll = (lambda: None) if alive else (lambda: 0)
        return CW.collect_guest_evidence(
            self.console, self.send, self.ev, poll, tag,
            wait=wait, retry_wait=retry_wait)

    def test_writes_owner_block_and_verified_app_log(self):
        data = b'Received signal ST_CLIM_AUTO_CFG with value: 3\n' * 4
        self.console_text = OWNER_LINE + '\n' + OWNER_PID_LINE + '\n'

        def send(text):
            self.sent.append(text)
            if len(self.sent) == 1:
                self.console_text += (OWNER_BLOCK + app_frame(data)
                                      + 'SIX_CLIMATE_LOGS_DONE\n')
        manifest = CW.collect_guest_evidence(
            self.console, send, self.ev, lambda: None, '02-climate-final',
            wait=0.5, retry_wait=0.1)
        self.assertEqual(self.sent, [CW.climate_evidence_command(3187)])
        owner = (self.ev / 'climate-owner-02-climate-final.txt').read_text()
        self.assertEqual(owner, OWNER_BLOCK)
        self.assertEqual((self.ev / 'app-logs' / 'climate.log').read_bytes(),
                         data)
        self.assertEqual(manifest['app_logs']['files']['climate.log']['status'],
                         'exported')
        self.assertTrue((self.ev / 'guest-artifacts.json').exists())

    def test_lost_ack_is_retried_once(self):
        self.console_text = OWNER_PID_LINE + '\n'

        def send(text):
            self.sent.append(text)
            if len(self.sent) == 2:
                self.console_text += OWNER_BLOCK + 'SIX_CLIMATE_LOGS_DONE\n'
        CW.collect_guest_evidence(self.console, send, self.ev, lambda: None,
                                  't', wait=0.2, retry_wait=0.2)
        self.assertEqual(len(self.sent), 2)
        self.assertTrue((self.ev / 'climate-owner-t.txt').exists())

    def test_dead_guest_is_never_sent_a_command(self):
        self.console_text = OWNER_PID_LINE + '\n' + OWNER_BLOCK
        manifest = self.run_collect(alive=False)
        self.assertEqual(self.sent, [])
        self.assertTrue((self.ev / 'climate-owner-t.txt').exists())
        self.assertEqual(manifest['guest_logs']['nac-phone-mock.log']['status'],
                         'no-data')

    def test_unverified_frame_writes_no_file(self):
        # Truncated frame (no END): the collector must not create the file.
        self.console_text = OWNER_PID_LINE + '\n'
        broken = app_frame(b'x' * 40).replace(
            'SIX_GUEST_LOG_END name=climate.log status=ok\n', '')
        self.console_text += broken + 'SIX_CLIMATE_LOGS_DONE\n'
        manifest = self.run_collect()
        self.assertEqual(manifest['app_logs']['files']['climate.log']['status'],
                         'truncated')
        self.assertFalse((self.ev / 'app-logs' / 'climate.log').exists())

    def test_missing_owner_line_sends_no_pid_and_records_no_data(self):
        self.console_text = OWNER_LINE + '\nSIX_LOGS_DONE\n'
        CW.collect_guest_evidence(self.console, self.send, self.ev,
                                  lambda: None, 't', wait=0.05, retry_wait=0.05)
        self.assertEqual(self.sent, [CW.climate_evidence_command(None)] * 2)
        self.assertFalse((self.ev / 'climate-owner-t.txt').exists())


class WitnessWiring(unittest.TestCase):
    def test_every_exit_path_collects_guest_evidence(self):
        calls = WITNESS.count('collect_guest_evidence(console, send_cmd, out')
        # app mode: success/timeout/child-exit; combined: master-stall/
        # success/timeout/child-exit.
        self.assertGreaterEqual(calls, 7)

    def test_success_path_collects_after_the_final_snapshot(self):
        idx = WITNESS.index("snapshot(server, frame, '02-climate-final')")
        self.assertIn('collect_guest_evidence',
                      WITNESS[idx:idx + 400])

    def test_collector_is_the_established_module(self):
        self.assertIn('import guest_artifact_export as GA', WITNESS)
        self.assertIn('GA.collect_finish_artifacts(text, out_dir)', WITNESS)


if __name__ == '__main__':
    unittest.main()
