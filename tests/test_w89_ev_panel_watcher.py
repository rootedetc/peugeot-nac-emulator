#!/usr/bin/env python3
"""Offline tests for the W89 EV hybrid-panel watcher fix (no QEMU).

W88 run B (evidence/w88-apps-drive-2026-12-18-slot7) found the
`NAC_TILE_EV_PANEL_*` watcher in `emulator-rt/guest/nac-tile-apps.sh` never
fired (`reason=no_marker_60s`) even though the fact was present in the run's
DLT capture. Two root causes, both fixed by delegating to the new
`ev_panel_watch()` function:

1. Wrong source file: the shipped DriveApplication writes its
   panel-registration lines through DLT, so they land in the DLT catcher log
   (/tmp/nac-dlt-receive.log), not in the app's stdout redirect
   ($work/drive.log) the old watcher grepped. The new watcher reads the DLT
   catcher log first and falls back to the stdout log.
2. Wrong wording + first-match exit: the shipped app logs
   "Hybrid0110PanelID NOT registered" (not "is not registered" — that wording
   appears for other panels), and W88 run B showed the state flip inside one
   run ("NOT registered" at t+0s, "is registered:" at t+60s). The old watcher
   exited on the first match, which would have claimed ABSENT while the app
   later registered the panel. The new watcher lets the latest marker line
   win, emits a marker on every transition, and prints a FINAL summary.

These tests run the real `ev_panel_watch` shell function on the host through
the launcher's NAC_TILE_LIB_ONLY hook, with a busybox shim and a sleep shim
that appends the next sample DLT line on every poll (simulating the app
logging over time).

Run: python3 -m unittest tests.test_w89_ev_panel_watcher -v
"""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "emulator-rt/guest/nac-tile-apps.sh"

# Shipped wording samples (verbatim from the W88 run B DLT capture).
LINE_ABSENT_NOT = ("2026/11/24 12:19:00.221978 21212760 037 ECU1 VFAP VFHM log info V 1 "
                   "[ void HMITransitionHandler::registerZ0Screens(const QString&)  "
                   "Hybrid0110PanelID NOT registered]")
LINE_ABSENT_ISNOT = ("2026/11/24 12:19:00.136022 21212020 035 ECU1 VFAP VFHM log info V 1 "
                     "[ void HMITransitionHandler::registerZ0Screens(const QString&)  "
                     "Hybrid0110PanelID is not registered]")
LINE_PRESENT = ("2026/11/24 12:20:00.444022 21385940 165 ECU1 VFAP VFHM log info V 1 "
                "[ void HMITransitionHandler::registerZ0Screens(const QString&)  "
                "Hybrid0110PanelID is registered:]")
LINE_OTHER_PANEL = ("2026/11/24 12:19:00.136022 21212020 035 ECU1 VFAP VFHM log info V 1 "
                    "[ void HMITransitionHandler::registerZ0Screens(const QString&)  "
                    "Drive0001PanelID is not registered]")


class EvPanelWatchTest(unittest.TestCase):
    """Run the real ev_panel_watch function against sample logs."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.work = self.d / "work"
        self.work.mkdir()
        self.dlt = self.d / "nac-dlt-receive.log"
        self.bin = self.d / "bin"
        self.bin.mkdir()
        # busybox shim: dispatch the applets the watcher uses to the host tools.
        bb = self.bin / "busybox"
        bb.write_text(
            "#!/bin/sh\n"
            "app=$1; shift\n"
            "case \"$app\" in\n"
            "  grep) exec grep \"$@\" ;;\n"
            "  tail) exec tail \"$@\" ;;\n"
            "  cat) exec cat \"$@\" ;;\n"
            "  *) exec \"$app\" \"$@\" ;;\n"
            "esac\n")
        bb.chmod(0o755)
        # sleep shim: each poll appends the next playlist line to the DLT log
        # (simulates the shipped app logging over time). Playlist file and
        # counter file come from the environment.
        sl = self.bin / "sleep"
        sl.write_text(
            "#!/bin/sh\n"
            "n=0\n"
            "[ -f \"$EPW_COUNTER\" ] && n=$(cat \"$EPW_COUNTER\")\n"
            "n=$((n+1))\n"
            "echo \"$n\" > \"$EPW_COUNTER\"\n"
            "line=$(sed -n \"${n}p\" \"$EPW_PLAYLIST\" 2>/dev/null)\n"
            "[ -n \"$line\" ] && echo \"$line\" >> \"$EPW_DLT\"\n"
            "exit 0\n")
        sl.chmod(0o755)
        self.playlist = self.d / "playlist"
        self.counter = self.d / "counter"
        # The app is "alive": use this test process's pid (kill -0 succeeds).
        (self.work / "drive.pid").write_text(str(os.getpid()))
        (self.work / "drive.log").write_text("NAC_RT_BRIDGE_LOADED\n")

    def tearDown(self):
        self.tmp.cleanup()

    def run_watch(self, dlt_lines, playlist_lines, window=4, app_alive=True,
                  dlt_present=True):
        if dlt_present:
            self.dlt.write_text("".join(l + "\n" for l in dlt_lines))
        elif self.dlt.exists():
            self.dlt.unlink()
        self.playlist.write_text("".join(l + "\n" for l in playlist_lines))
        if self.counter.exists():
            self.counter.unlink()
        if not app_alive:
            (self.work / "drive.pid").write_text("999999")
        env = dict(
            os.environ,
            PATH="%s:/usr/bin:/bin:/usr/sbin:/sbin" % self.bin,
            NAC_TILE_LIB_ONLY="1",
            NAC_TILE_NAC_DIR=str(self.d / "nac"),
            NAC_TILE_WORK=str(self.work),
            NAC_TILE_BUSYBOX=str(self.bin / "busybox"),
            EPW_COUNTER=str(self.counter),
            EPW_PLAYLIST=str(self.playlist),
            EPW_DLT=str(self.dlt),
        )
        for key in list(env):
            if key.startswith("NAC_TILE_") and key not in (
                    "NAC_TILE_LIB_ONLY", "NAC_TILE_NAC_DIR", "NAC_TILE_WORK",
                    "NAC_TILE_BUSYBOX"):
                env.pop(key, None)
        script = ('. "%s"\nev_panel_watch "%s" drive %d "%s"\n'
                  % (LAUNCHER, self.work, window, self.dlt))
        return subprocess.run(["sh", "-c", script, "sh"], env=env,
                              capture_output=True, text=True, timeout=60)

    def markers(self, r):
        return [l for l in r.stdout.splitlines() if l.startswith("NAC_TILE_EV_PANEL_")]

    # ---- W88 run B shape: NOT registered, then a mid-run flip to registered
    def test_w88_flip_emits_absent_then_present_then_final(self):
        r = self.run_watch(
            dlt_lines=[LINE_ABSENT_NOT],
            playlist_lines=[LINE_PRESENT, "", ""], window=4)
        self.assertEqual(r.returncode, 0, r.stderr)
        m = self.markers(r)
        self.assertEqual(m[0], "NAC_TILE_EV_PANEL_ABSENT tile=drive profile=ice")
        self.assertIn("NAC_TILE_EV_PANEL_PRESENT tile=drive profile=ice", m)
        self.assertEqual(m[-1],
                         "NAC_TILE_EV_PANEL_FINAL tile=drive profile=ice "
                         "state=present reason=window_4s")
        # each transition emitted exactly once
        self.assertEqual(m.count("NAC_TILE_EV_PANEL_ABSENT tile=drive profile=ice"), 1)
        self.assertEqual(m.count("NAC_TILE_EV_PANEL_PRESENT tile=drive profile=ice"), 1)

    # ---- stable ABSENT (the ICE expectation)
    def test_stable_absent_emits_once_then_final_absent(self):
        r = self.run_watch(dlt_lines=[LINE_ABSENT_NOT], playlist_lines=[], window=3)
        self.assertEqual(r.returncode, 0, r.stderr)
        m = self.markers(r)
        self.assertEqual(m, [
            "NAC_TILE_EV_PANEL_ABSENT tile=drive profile=ice",
            "NAC_TILE_EV_PANEL_FINAL tile=drive profile=ice state=absent reason=window_3s",
        ])

    # ---- the "is not registered" wording variant also reads as ABSENT
    def test_is_not_registered_wording_reads_absent(self):
        r = self.run_watch(dlt_lines=[LINE_ABSENT_ISNOT], playlist_lines=[], window=2)
        m = self.markers(r)
        self.assertEqual(m[0], "NAC_TILE_EV_PANEL_ABSENT tile=drive profile=ice")

    # ---- stable PRESENT
    def test_stable_present_emits_once_then_final_present(self):
        r = self.run_watch(dlt_lines=[LINE_PRESENT], playlist_lines=[], window=2)
        m = self.markers(r)
        self.assertEqual(m, [
            "NAC_TILE_EV_PANEL_PRESENT tile=drive profile=ice",
            "NAC_TILE_EV_PANEL_FINAL tile=drive profile=ice state=present reason=window_2s",
        ])

    # ---- no marker at all: honest UNKNOWN, not a fabricated negative
    def test_no_marker_is_unknown(self):
        r = self.run_watch(dlt_lines=["noise line"], playlist_lines=[], window=2)
        m = self.markers(r)
        self.assertEqual(m, ["NAC_TILE_EV_PANEL_UNKNOWN tile=drive reason=no_marker_2s"])

    # ---- selectivity: another panel's line must not match
    def test_other_panel_line_does_not_match(self):
        r = self.run_watch(dlt_lines=[LINE_OTHER_PANEL], playlist_lines=[], window=2)
        m = self.markers(r)
        self.assertEqual(m, ["NAC_TILE_EV_PANEL_UNKNOWN tile=drive reason=no_marker_2s"])

    # ---- stdout fallback when the DLT catcher log is absent
    def test_stdout_fallback_when_dlt_log_missing(self):
        (self.work / "drive.log").write_text(LINE_ABSENT_NOT + "\n")
        r = self.run_watch(dlt_lines=[], playlist_lines=[], window=2,
                           dlt_present=False)
        m = self.markers(r)
        self.assertEqual(m[0], "NAC_TILE_EV_PANEL_ABSENT tile=drive profile=ice")

    # ---- app exit with no marker seen
    def test_app_exited_without_marker_is_unknown(self):
        r = self.run_watch(dlt_lines=[], playlist_lines=[], window=5,
                           app_alive=False)
        m = self.markers(r)
        self.assertEqual(m, ["NAC_TILE_EV_PANEL_UNKNOWN tile=drive reason=app_exited"])

    # ---- app exit after a marker seen: FINAL with the last known state
    def test_app_exited_after_marker_emits_final_state(self):
        r = self.run_watch(dlt_lines=[LINE_ABSENT_NOT], playlist_lines=[],
                           window=5, app_alive=False)
        m = self.markers(r)
        self.assertEqual(m, [
            "NAC_TILE_EV_PANEL_ABSENT tile=drive profile=ice",
            "NAC_TILE_EV_PANEL_FINAL tile=drive profile=ice state=absent reason=app_exited",
        ])


class EvPanelWatchWiringTest(unittest.TestCase):
    """Structural pins on the launcher source (fail-closed on regressions)."""

    @classmethod
    def setUpClass(cls):
        cls.src = LAUNCHER.read_text()

    def test_start_one_delegates_to_ev_panel_watch(self):
        i = self.src.index("ev_panel_watch \"$work\"")
        window = self.src[max(0, i - 600):i]
        self.assertIn('NAC_RT_EV_ENABLED:-1}', window)
        self.assertIn("[ \"$t\" = drive ]", window)

    def test_watcher_reads_dlt_catcher_log_first(self):
        fn = self.src[self.src.index("ev_panel_watch() {"):]
        fn = fn[:fn.index("\n}\n")]
        self.assertIn("/tmp/nac-dlt-receive.log", fn)
        # DLT log is grepped before the stdout fallback
        self.assertLess(fn.index("$_epw_dlt"), fn.index("$_epw_work/$_epw_tile.log"))

    def test_pattern_covers_all_shipped_wordings(self):
        fn = self.src[self.src.index("ev_panel_watch() {"):]
        fn = fn[:fn.index("\n}\n")]
        self.assertIn("is registered|NOT registered|is not registered", fn)

    def test_latest_line_wins_and_transitions_emitted(self):
        fn = self.src[self.src.index("ev_panel_watch() {"):]
        fn = fn[:fn.index("\n}\n")]
        self.assertIn("tail -1", fn)          # latest marker line wins
        self.assertIn("_epw_last", fn)         # transition tracking
        self.assertIn("NAC_TILE_EV_PANEL_FINAL", fn)

    def test_old_first_match_inline_watcher_gone(self):
        # the old inline block grepped only the stdout log with the wrong wording
        self.assertNotIn("grep -q 'Hybrid0110PanelID is not registered'", self.src)
        i = self.src.index("ev_panel_watch \"$work\"")
        window = self.src[max(0, i - 800):i]
        self.assertNotIn("while [ \"$i\" -lt 60 ]", window)

    def test_window_default_and_override(self):
        fn = self.src[self.src.index("ev_panel_watch() {"):]
        fn = fn[:fn.index("\n}\n")]
        self.assertIn("_epw_max=${3:-120}", fn)
        i = self.src.index("ev_panel_watch \"$work\"")
        self.assertIn("NAC_TILE_EV_PANEL_WINDOW:-120", self.src[i:i + 200])


if __name__ == "__main__":
    unittest.main()
