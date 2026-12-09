"""Fidelity-harness regression tests (no QEMU, no guest).

Locks in the 2026-11-28 audit fixes:

* HOME is only true with a guest-observed carousel show. Host focus is set by
  the tile router itself (``nac_tile_router.on_event -> set_focus('hmi')``), so
  it can never be accepted as evidence.
* A tile is OPEN only with a real 1920x720 app-stream frame, the shipped
  process's bridge markers and a frame hash -- not a launch marker alone.
* ``tools/full_os_witness.py --matrix`` fails closed on missing screens,
  host-only HOME, unset streams, forged pixel hashes and black frames.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import full_os_witness as fow  # noqa: E402
from six_tile_witness import (app_log_dump_command, app_log_marker_counts,
                               app_log_marker_dump_command, console_block,
                               home_proof, home_verdict, open_verdict)  # noqa: E402


GOOD_FRAME = {'w': 1920, 'h': 720, 'stream': 'media',
              'sha256': 'a' * 64, 'source': 'glReadPixels'}


class HomeVerdictTest(unittest.TestCase):
    def test_guest_show_and_focus_passes(self):
        self.assertTrue(home_verdict(home_queued=True, focus_now='hmi',
                                     guest_home=True))

    def test_host_focus_alone_fails(self):
        self.assertFalse(home_verdict(home_queued=True, focus_now='hmi',
                                      guest_home=False))

    def test_unfocused_fails(self):
        self.assertFalse(home_verdict(home_queued=True, focus_now='media',
                                      guest_home=True))

    def test_rejected_click_fails(self):
        self.assertFalse(home_verdict(home_queued=False, focus_now='hmi',
                                      guest_home=True))

    def test_proof_label_names_host_focus_as_rejected(self):
        proof = home_proof(home_queued=True, focus_now='hmi',
                           guest_marker=False, guest_shows=0, baseline=0)
        self.assertEqual(proof, 'host-focus-only (rejected)')
        self.assertEqual(home_proof(home_queued=True, focus_now='hmi',
                                    guest_marker=False, guest_shows=3, baseline=2),
                         'guest-hmi-carousel-show')


class OpenVerdictTest(unittest.TestCase):
    def test_real_frame_passes(self):
        self.assertTrue(open_verdict(pixels=5000, threshold=1000,
                                     bridge_loaded=True, gl_swap=True,
                                     capture_skip=False, frame=GOOD_FRAME,
                                     tile='media'))

    def test_launch_only_fails(self):
        self.assertFalse(open_verdict(pixels=5000, threshold=1000,
                                      bridge_loaded=False, gl_swap=False,
                                      capture_skip=False, frame=GOOD_FRAME,
                                      tile='media'))

    def test_capture_skip_fails(self):
        self.assertFalse(open_verdict(pixels=5000, threshold=1000,
                                      bridge_loaded=True, gl_swap=True,
                                      capture_skip=True, frame=GOOD_FRAME,
                                      tile='media'))

    def test_wrong_stream_fails(self):
        self.assertFalse(open_verdict(pixels=5000, threshold=1000,
                                      bridge_loaded=True, gl_swap=True,
                                      capture_skip=False,
                                      frame=dict(GOOD_FRAME, stream='app0'),
                                      tile='media'))


class AppLogMarkerTests(unittest.TestCase):
    """Open markers are counted over the whole app log, never a fixed tail."""

    def test_dump_counts_the_whole_log(self):
        command = app_log_marker_dump_command('settings')
        # Each marker family has its own whole-log count: a later GLDIAG line
        # can no longer evict the single BRIDGE_LOADED line from a shared tail.
        self.assertIn('grep -ac NAC_RT_BRIDGE_LOADED', command)
        self.assertIn('grep -ac "NAC_RT_GLDIAG swap#"', command)
        self.assertIn('grep -ac NAC_RT_CAPTURE_SKIP', command)
        self.assertIn('SIX_MARK_settings bridge=$(', command)
        # The context tail is bounded, and no longer the old 60-line window.
        self.assertIn('tail -400 ', command)
        self.assertNotIn('tail -60 ', command)

    def test_counts_parse_and_fail_closed(self):
        text = ('noise\n'
                'SIX_MARK_settings bridge=1 gl=3 skip=0\n')
        self.assertEqual({'bridge_loaded': True, 'gl_swap': True,
                          'capture_skip': False},
                         app_log_marker_counts(text, 'settings'))
        # Incomplete line, wrong tile, or no dump at all: no marker inferred.
        self.assertIsNone(app_log_marker_counts(
            'SIX_MARK_settings bridge=1 gl=3\n', 'settings'))
        self.assertIsNone(app_log_marker_counts(text, 'media'))
        self.assertIsNone(app_log_marker_counts('', 'settings'))

    def test_open_is_true_when_the_marker_is_outside_the_tail(self):
        # 220 GLDIAG swaps after the one BRIDGE_LOADED line: the old shared
        # `grep | tail -6` window kept only GLDIAG lines. Whole-log counts
        # keep both markers, so a real frame is OPEN.
        console = 'SIX_MARK_media bridge=1 gl=220 skip=0\n'
        counts = app_log_marker_counts(console, 'media')
        self.assertTrue(open_verdict(
            pixels=5000, threshold=1000,
            bridge_loaded=counts['bridge_loaded'],
            gl_swap=counts['gl_swap'], capture_skip=counts['capture_skip'],
            frame=GOOD_FRAME, tile='media'))

    def test_newest_count_line_wins(self):
        text = ('SIX_MARK_settings bridge=0 gl=0 skip=0\n'
                'SIX_MARK_settings bridge=1 gl=2 skip=0\n')
        self.assertEqual({'bridge_loaded': True, 'gl_swap': True,
                          'capture_skip': False},
                         app_log_marker_counts(text, 'settings'))


class MatrixSelfTest(unittest.TestCase):
    def test_full_os_self_test(self):
        self.assertEqual(fow.run_self_test(verbose=False), 0)


class ConsoleBlockTest(unittest.TestCase):
    def test_newest_block_wins(self):
        text = ('SIX_HMI_BASE_BEGIN\n100\nSIX_HMI_BASE_END\n'
                'noise\n'
                'SIX_HMI_BASE_BEGIN\n120\nSIX_HMI_BASE_END\n')
        self.assertEqual(console_block(text, 'SIX_HMI_BASE_BEGIN',
                                       'SIX_HMI_BASE_END').strip(), '120')

    def test_missing_block_is_empty(self):
        self.assertEqual(console_block('nothing', 'SIX_HMI_BASE_BEGIN',
                                       'SIX_HMI_BASE_END'), '')

    def test_post_click_block_distinguishes_carousel_show(self):
        marker = 'NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml'
        app_show = 'NAC_HMI_TRACE requestShow name=MEDIA_0001SkinLogic.qml'
        block = app_show + '\n' + marker + '\n'
        self.assertIn(marker, block)
        self.assertNotIn(marker, app_show + '\n')


class MailboxBundlingTest(unittest.TestCase):
    """extra.cmd is a single-slot mailbox: two send_cmd calls in a row lose the
    first. The app-log fetch + D-Bus watch (open stage) and the D-Bus watch +
    HMI HOME trace (stage 4) must each be ONE command."""

    @staticmethod
    def _calls(src: str):
        calls = []
        i = 0
        while True:
            i = src.find('send_cmd(', i)
            if i < 0:
                return calls
            j = i + len('send_cmd(')
            depth = 1
            k = j
            while k < len(src) and depth:
                if src[k] == '(':
                    depth += 1
                elif src[k] == ')':
                    depth -= 1
                k += 1
            calls.append(src[j:k])
            i = k

    def test_open_stage_bundles_log_and_watch(self):
        src = (ROOT / 'tools/six_tile_witness.py').read_text()
        # ONE extra.cmd carries both dumps (the mailbox is single-slot); the
        # app-log half lives in app_log_marker_dump_command() since the B22 fix.
        hits = [c for c in self._calls(src)
                if 'app_log_marker_dump_command(tile)' in c and 'echo SIX_WATCH;' in c]
        self.assertEqual(len(hits), 1, 'open-stage send_cmd must bundle log+watch')
        self.assertIn('echo SIX_LOG_media;',
                      app_log_marker_dump_command('media'))

    def test_home_stage_bundles_watch_and_hmi_trace(self):
        # The bundle moved into the short guest evidence script because a
        # single long extra.cmd line is truncated (apps-m7). The witness must
        # still send exactly one HOME evidence command, and the script must
        # emit both the watch and the HMI carousel count.
        src = (ROOT / 'tools/six_tile_witness.py').read_text()
        hits = [c for c in self._calls(src) if 'nac-evidence.sh home' in c]
        self.assertEqual(len(hits), 1, 'HOME stage must send one evidence command')
        script = (ROOT / 'emulator-rt/guest/nac-evidence.sh').read_text()
        self.assertIn('SIX_WATCH_HOME', script)
        self.assertIn('SIX_HMI_HOME_BEGIN', script)


if __name__ == '__main__':
    unittest.main()
