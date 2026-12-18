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
import struct
import sys
import tempfile
import types
import unittest
import unittest.mock as mock
import zlib
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import climate_witness as CW  # noqa: E402
import climate_g4_readout as R  # noqa: E402

EVIDENCE_SH = (REPO / 'emulator-rt' / 'guest' / 'nac-evidence.sh').read_text()
WITNESS = (REPO / 'tools' / 'climate_witness.py').read_text()


def _png_bytes(width, height, rgb):
    """A minimal PNG (8-bit RGB, filter 0) for the frame-evidence tests."""
    if len(rgb) < width * height * 3:
        rgb = rgb + b'\x00' * (width * height * 3 - len(rgb))
    rows = bytearray()
    for y in range(height):
        rows.append(0)
        rows += rgb[y * width * 3:(y + 1) * width * 3]

    def chunk(kind, payload):
        body = kind + payload
        return (struct.pack('>I', len(payload)) + body +
                struct.pack('>I', zlib.crc32(body) & 0xFFFFFFFF))
    return (b'\x89PNG\r\n\x1a\n'
            + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height,
                                         8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(bytes(rows), 6))
            + chunk(b'IEND', b''))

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

    def test_dlt_export_is_the_filtered_path_not_the_whole_file(self):
        # Slot 3 (2026-12-10): the whole-file DLT export was 2,875,392 bytes =
        # 7,488 console chunks and serial noise corrupted 13 of them, so the
        # frame never verified. The climate block must export the DLT only
        # through climate_dlt_export (filtered, bounded) and never as a
        # full-file app_log_group member.
        block = self.block()
        self.assertIn('climate_dlt_export', block)
        self.assertNotIn('app_log_group climate /tmp/nac-combined-app-1.log '
                         '/tmp/nac-dlt-receive.log', block)
        # The combined app log keeps its full-file export.
        self.assertIn('app_log_group climate /tmp/nac-combined-app-1.log',
                      block)

    def test_dlt_export_is_explicit_and_before_the_ack(self):
        # The script's climate_dlt_export: provenance line, SOURCE line, then
        # the filtered frame, all before SIX_CLIMATE_LOGS_DONE.
        src = EVIDENCE_SH
        start = src.index('climate_dlt_export() {')
        end = src.index('\n}\n', start) + 3
        fn = src[start:end]
        self.assertIn('SIX_CLIMATE_DLT_FILTER mode=filtered-tail', fn)
        self.assertIn('keep_bytes=$_max', fn)
        self.assertIn('pattern=$_pat', fn)
        self.assertIn('SIX_APP_LOG_SOURCE name=nac-dlt-receive.log path=$DLT',
                      fn)
        self.assertIn('guest_log_export nac-dlt-receive.log "$DLT" '
                      '"$_max" "$_pat"', fn)
        block = self.block()
        self.assertLess(block.index('climate_dlt_export'),
                        block.index('echo SIX_CLIMATE_LOGS_DONE'))

    def test_dlt_filter_default_keeps_the_readout_markers(self):
        # The default pattern must keep the lines R1/R2/R3 and the ST_CLIM
        # markers read: the CFG signal names, the app's Received-signal lines,
        # the dumpQmlTree property lines and the adaptor's ownership lines.
        src = EVIDENCE_SH
        self.assertIn("CLIMATE_DLT_FILTER_DEFAULT=", src)
        line = next(l for l in src.splitlines()
                    if l.startswith("CLIMATE_DLT_FILTER_DEFAULT="))
        for marker in ('ST_CLIM', 'Received signal', 'dumpQmlTree',
                       'frontLeftTemperature', 'frontRightTemperature',
                       'temperatureLevel', 'DBus service config OK',
                       'createAdaptor'):
            self.assertIn(marker, line)
        # And the bounded default: 256 KiB, not the 4 MiB app-log cap.
        self.assertIn('SIX_CLIMATE_DLT_MAX:-262144', src)

    def test_no_other_mode_exports_the_dlt_filtered(self):
        # The reduction is climate-only for the climate mode: finish/timeout/
        # home keep their plain bounded $DLT reads and every non-climate
        # guest_log_export call stays unfiltered (three arguments at most).
        # The one other filtered caller is the phone lane's parent-DLT export
        # (phone_lane_export, gated to the phone tile).
        src = EVIDENCE_SH
        for call in ('guest_log_export nac-phone-mock.log',
                     'guest_log_export nac-wifi-mock.log',
                     'guest_log_export nac-profile-mock.log'):
            line = next(l for l in src.splitlines() if call in l)
            self.assertNotIn('"$_pat"', line)
        # And the app_log_group path stays unfiltered (three arguments).
        self.assertIn('guest_log_export "$_name" "$_f" '
                      '"${SIX_APP_LOG_MAX:-4194304}"\n', src)
        # The only filtered calls are the climate DLT one, the phone
        # parent-DLT one and the apps/drive DLT one (dev 0afa5910 added the
        # apps/drive lane in the same filtered-tail shape, distinct export
        # name). The set is still exact-matched, so any new unexpected
        # filtered export fails here.
        self.assertEqual(
            [l for l in src.splitlines() if 'guest_log_export' in l
             and '$_pat' in l],
            ['    guest_log_export nac-dlt-receive.log "$DLT" '
             '"$_max" "$_pat"',
             '    guest_log_export nac-dlt-receive.log "$DLT" "$_max" "$_pat"',
             '    guest_log_export nac-dlt-apps-drive.log "$DLT" '
             '"$_max" "$_pat"'])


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


def _fake_server(frames):
    """A stand-in for the viewer server: only .stream_frames is read."""
    return types.SimpleNamespace(stream_frames=frames)


def _fake_frame(name, width=64, height=64, ink=b'\x40\x50\x60'):
    """A minimal streamed-frame stand-in (pixels/width/height only)."""
    size = width * height * 3
    pixels = bytes(ink * (size // 3))[:size]
    return types.SimpleNamespace(name=name, width=width, height=height,
                                 pixels=pixels)


class SaveStreamPngs(unittest.TestCase):
    """The G4 frame evidence the witness now saves: both raw stream frames as
    PNGs plus frame-rule-<tag>.json with the rule's own live answer, so
    climate_g4_readout.frame_evidence() can re-derive the verdict offline."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.out = Path(self.tmp.name)
        self.saved = []          # (frame_name, png_name) the fake recorded

        def fake_save_png(frame, path):
            path = Path(path)
            self.saved.append((frame.name, path.name))
            # A real PNG file (stdlib fallback encoder shape), so the saved
            # evidence stays decodable by frame_evidence().
            path.write_bytes(_png_bytes(frame.width, frame.height,
                                        frame.pixels))

        fake_rt_viewer = types.ModuleType('rt_viewer')
        fake_rt_viewer.save_png = fake_save_png
        patcher = mock.patch.dict(sys.modules, {'rt_viewer': fake_rt_viewer})
        patcher.start()
        self.addCleanup(patcher.stop)

    def run_save(self, frames, tag='t'):
        ok, why = CW.save_stream_pngs(self.out, _fake_server(frames), tag)
        return ok, why

    def test_both_frames_are_saved_as_pngs(self):
        ok, why = self.run_save({'climate': _fake_frame('climate'),
                                 'hmi': _fake_frame('hmi', ink=b'\x20\x20\x20')})
        self.assertTrue(ok, why)
        self.assertEqual(
            sorted(name for _, name in self.saved),
            ['climate-frame-t.png', 'hmi-frame-t.png'])
        for name in ('climate-frame-t.png', 'hmi-frame-t.png'):
            data = (self.out / name).read_bytes()
            self.assertEqual(data[:8], b'\x89PNG\r\n\x1a\n', name)

    def test_saved_pngs_rederive_with_frame_evidence(self):
        # The claim in the docstring: what the witness saves is what
        # frame_evidence() reads back. The climate frame is inked (>= the
        # rule's non-black floor), the HMI frame stays black - the same-poll
        # pair the rule judged.
        self.run_save({'climate': _fake_frame('climate'),
                       'hmi': _fake_frame('hmi', ink=b'\x00\x00\x00')},
                      tag='02-climate-final')
        self.assertTrue((self.out / 'climate-frame-02-climate-final.png')
                        .is_file())
        self.assertTrue((self.out / 'hmi-frame-02-climate-final.png')
                        .is_file())
        fe = R.frame_evidence(self.out)
        self.assertEqual(fe['state'], 'rederived-from-png')
        self.assertTrue(fe['ok'], fe['reason'])
        self.assertEqual(fe['climate_png'],
                         'climate-frame-02-climate-final.png')
        self.assertEqual(fe['hmi_png'], 'hmi-frame-02-climate-final.png')

    def test_frame_rule_json_carries_the_verdict_and_flags(self):
        climate = _fake_frame('climate')
        hmi = _fake_frame('hmi', ink=b'\x00\x00\x00')
        self.run_save({'climate': climate, 'hmi': hmi}, tag='02-climate-final')
        rec = json.loads((self.out / 'frame-rule-02-climate-final.json')
                         .read_text())
        self.assertTrue(rec['accepted'], rec['reason'])
        self.assertIn('non-black', rec['reason'])
        self.assertEqual(rec['tag'], '02-climate-final')
        self.assertEqual(rec['climate_png'], 'climate-frame-02-climate-final.png')
        self.assertEqual(rec['hmi_png'], 'hmi-frame-02-climate-final.png')
        self.assertFalse(rec['vehicle_tested'])
        self.assertFalse(rec['installable'])

    def test_missing_climate_frame_is_a_no_claim(self):
        ok, why = self.run_save({'hmi': _fake_frame('hmi')})
        self.assertFalse(ok, why)
        self.assertIn('no climate stream frame', why)
        rec = json.loads((self.out / 'frame-rule-t.json').read_text())
        self.assertIsNone(rec['climate_png'])
        self.assertEqual(rec['hmi_png'], 'hmi-frame-t.png')

    def test_missing_hmi_frame_is_a_no_claim(self):
        ok, why = self.run_save({'climate': _fake_frame('climate')})
        self.assertFalse(ok, why)
        self.assertIn('no HMI frame', why)
        rec = json.loads((self.out / 'frame-rule-t.json').read_text())
        self.assertIsNone(rec['hmi_png'])
        self.assertEqual(rec['climate_png'], 'climate-frame-t.png')

    def test_save_failure_is_caught_and_recorded_not_raised(self):
        def raising_save_png(frame, path):
            raise OSError('disk full while writing frame evidence')

        fake_rt_viewer = types.ModuleType('rt_viewer')
        fake_rt_viewer.save_png = raising_save_png
        with mock.patch.dict(sys.modules, {'rt_viewer': fake_rt_viewer}):
            ok, why = self.run_save({'climate': _fake_frame('climate'),
                                     'hmi': _fake_frame('hmi')})
        self.assertFalse(ok, why)
        rec = json.loads((self.out / 'frame-rule-t.json').read_text())
        self.assertFalse(rec['accepted'])
        self.assertIsNone(rec['climate_png'])
        self.assertIsNone(rec['hmi_png'])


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
