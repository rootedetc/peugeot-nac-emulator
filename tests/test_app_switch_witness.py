"""Offline tests for tools/app_switch_witness.py (no QEMU, no guest).

The witness is a focused app-switch/relaunch acceptance run. Its pass rule is
deliberately narrow, and these tests pin every part of it:

* a transition is accepted only with a FRESH real stream frame, observed after
  the click/command that started it (new generation or a strictly newer
  sequence; a cached frame re-sent on reconnect is not enough for HOME);
* every app show needs the guest launcher's counted ``NAC_TILE_APP_SHOW_SENT``
  marker plus the in-process bridge/swap counters;
* every HOME needs a strictly larger guest-side carousel ``requestShow`` count.
  Host focus alone is labelled ``host-focus-only (rejected)`` and never passes;
* the witness changes no HOME HMI instrumentation: it calls the existing
  ``nac-home-cmd.sh`` and ``nac-evidence.sh`` scripts and does not use the SSW
  workaround or the vehicle-key shim;
* a run cannot pass without all planned legs, and the evidence summary always
  carries ``vehicle_tested=false`` / ``installable=false``.
"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import app_switch_witness as w  # noqa: E402

SHA = "a" * 64


def capture(stream="media", generation=1, sequence=10, first_seen_at=100.0,
            nonblack=9000, width=1920, height=720, sha=SHA):
    return {"stream": stream, "generation": generation, "sequence": sequence,
            "width": width, "height": height, "sha256": sha,
            "nonblack": nonblack, "first_seen_at": first_seen_at}


class SequenceTest(unittest.TestCase):
    def test_default_is_a_real_switch_and_relaunch(self):
        seq = w.parse_sequence("media,settings,media")
        self.assertEqual(seq, ["media", "settings", "media"])
        self.assertTrue(w.has_relaunch(seq))

    def test_case_and_spaces_are_normalized(self):
        self.assertEqual(w.parse_sequence(" Media , SETTINGS "),
                         ["media", "settings"])

    def test_unknown_tile_is_rejected(self):
        with self.assertRaises(ValueError):
            w.parse_sequence("media,solitaire")

    def test_one_tile_is_not_a_transition_sequence(self):
        with self.assertRaises(ValueError):
            w.parse_sequence("media")

    def test_plan_alternates_open_and_home(self):
        plan = w.transition_plan(["media", "settings"])
        self.assertEqual(plan, [("open", "media"), ("home", "media"),
                                ("open", "settings"), ("home", "settings")])

    def test_switch_only_has_no_relaunch(self):
        self.assertFalse(w.has_relaunch(["media", "settings"]))


class MarkerCountTest(unittest.TestCase):
    def test_counts_complete_output_lines_only(self):
        text = (
            "sh /tmp/nac/nac-tile-apps.sh start media 2>&1; "
            "echo NAC_TILE_ROUTER_QUEUED tile=media seq=1 # router\n"
            "NAC_TILE_ROUTER_QUEUED tile=media seq=1 # router\n"
            "  NAC_TILE_ROUTER_QUEUED tile=media seq=2\n"
            "NAC_TILE_ROUTER_QUEUED tile=settings seq=3\n"
        )
        self.assertEqual(w.count_prefix(text,
                                        "NAC_TILE_ROUTER_QUEUED tile=media"), 2)

    def test_echoed_command_never_counts(self):
        echo = ("sh /tmp/nac/nac-evidence.sh home media\n"
                "SIX_HMI_HOME_COUNT=7\n")
        self.assertEqual(w.count_prefix(echo, "NAC_TILE_APP_SHOW_SENT"), 0)
        self.assertEqual(w.count_substring(echo, "SIX_HMI_HOME_COUNT"), 1)

    def test_home_cmd_events_ignore_the_mailbox_echo(self):
        with tempfile.TemporaryDirectory() as td:
            wit = w.Witness(Path(td) / "ev", ["media", "settings"])
            text = (
                "sh /tmp/nac/nac-home-cmd.sh 32\n"
                "NAC_TILE_HOME_CMD sent=1 command=32 "
                "client=HMIInternalApplication reply=ok\n"
                "NAC_TILE_HOME_CMD sent=0 command=36 client=x "
                "reply=error=Timeout\n"
            )
            events = wit.home_cmd_events(text, 0)
        self.assertEqual(len(events), 2)
        self.assertTrue(events[0].startswith("NAC_TILE_HOME_CMD sent=1"))
        self.assertIn("reply=ok", events[0])


class FrameFreshnessTest(unittest.TestCase):
    def test_first_frame_needs_a_positive_sequence(self):
        self.assertTrue(w.frame_fresh(None, capture(sequence=1)))
        self.assertFalse(w.frame_fresh(None, capture(sequence=0)))

    def test_same_generation_needs_a_strictly_newer_sequence(self):
        before = capture(sequence=10)
        self.assertTrue(w.frame_fresh(before, capture(sequence=11)))
        self.assertFalse(w.frame_fresh(before, capture(sequence=10)))
        self.assertFalse(w.frame_fresh(before, capture(sequence=9)))

    def test_new_generation_is_fresh_only_when_allowed(self):
        before = capture(generation=1, sequence=99)
        after = capture(generation=2, sequence=1)
        self.assertTrue(w.frame_fresh(before, after))
        self.assertFalse(w.frame_fresh(before, after,
                                       allow_new_generation=False))

    def test_older_generation_is_never_fresh(self):
        self.assertFalse(w.frame_fresh(capture(generation=2, sequence=5),
                                       capture(generation=1, sequence=6)))

    def test_frame_ok_requires_real_dimensions_hash_and_pixels(self):
        good = capture()
        self.assertTrue(w.frame_ok(good, "media", 8000, not_before=50))
        for broken in (
                dict(good, stream="app0"),
                dict(good, width=1280),
                dict(good, height=480),
                dict(good, sha256=""),
                dict(good, nonblack=10),
                dict(good, first_seen_at=10)):
            self.assertFalse(w.frame_ok(broken, "media", 8000,
                                        not_before=50), broken)


class OpenVerdictTest(unittest.TestCase):
    def verdict(self, **overrides):
        kw = dict(
            tile="media", router_delta=1, launch_delta=1, already_delta=0,
            show_delta=1, baseline=capture(sequence=5, first_seen_at=10),
            frame=capture(sequence=11, first_seen_at=120),
            swaps=20, bridge=1, baseline_swaps=10, focus="media",
            not_before=50)
        kw.update(overrides)
        return w.open_verdict(**kw)

    def test_real_open_passes(self):
        result = self.verdict()
        self.assertTrue(result["pass"], result)
        self.assertEqual(result["missing"], [])
        self.assertEqual(result["proof"], "guest-app-show+frame")

    def test_every_required_fact_is_fail_closed(self):
        for key, value in (
                ("router_delta", 0), ("launch_delta", 0),
                ("show_delta", 0), ("focus", "hmi"),
                ("bridge", 0), ("swaps", 0)):
            result = self.verdict(**{key: value})
            self.assertFalse(result["pass"], key)
            self.assertTrue(result["missing"], key)

    def test_relaunch_can_use_the_already_running_marker(self):
        result = self.verdict(launch_delta=0, already_delta=1)
        self.assertTrue(result["pass"], result)

    def test_a_stale_frame_cannot_pass_even_with_markers(self):
        result = self.verdict(frame=capture(sequence=5, first_seen_at=10))
        self.assertFalse(result["pass"])
        self.assertIn("fresh_frame", result["missing"])

    def test_a_frame_seen_before_the_click_cannot_pass(self):
        result = self.verdict(frame=capture(sequence=11,
                                            first_seen_at=40))
        self.assertFalse(result["pass"])
        self.assertIn("fresh_frame", result["missing"])

    def test_same_process_needs_a_swap_delta(self):
        result = self.verdict(swaps=10, baseline_swaps=10)
        self.assertFalse(result["pass"])
        self.assertIn("swap_after_show", result["missing"])

    def test_new_process_with_a_reset_log_still_needs_a_swap(self):
        baseline = capture(generation=1, sequence=99)
        frame = capture(generation=2, sequence=1)
        ok = self.verdict(baseline=baseline, frame=frame, swaps=1,
                          baseline_swaps=99, bridge=1)
        self.assertTrue(ok["pass"], ok)
        stale = self.verdict(baseline=baseline, frame=frame, swaps=0,
                             baseline_swaps=99)
        self.assertFalse(stale["pass"])
        self.assertIn("swap_after_show", stale["missing"])

    def test_wrong_stream_or_dimensions_fail(self):
        self.assertFalse(self.verdict(frame=capture(stream="settings"))["pass"])
        self.assertFalse(self.verdict(frame=capture(width=1280))["pass"])


class HomeVerdictTest(unittest.TestCase):
    def verdict(self, **overrides):
        kw = dict(
            tile="media", cmd_acked=True, cmd_reply_ok=True,
            show_before=3, show_after=4,
            baseline=capture("hmi", sequence=10, first_seen_at=10),
            frame=capture("hmi", sequence=11, first_seen_at=120),
            focus="hmi", not_before=50)
        kw.update(overrides)
        return w.home_verdict(**kw)

    def test_counted_guest_show_passes(self):
        result = self.verdict()
        self.assertTrue(result["pass"], result)
        self.assertEqual(result["proof"], "guest-hmi-carousel-show")

    def test_host_focus_alone_is_rejected(self):
        result = self.verdict(show_after=3)
        self.assertFalse(result["pass"])
        self.assertEqual(result["proof"], "host-focus-only (rejected)")
        self.assertIn("counted_carousel_show", result["missing"])

    def test_missing_baseline_never_passes(self):
        result = self.verdict(show_before=None)
        self.assertFalse(result["pass"])
        self.assertIn("counted_carousel_show", result["missing"])

    def test_command_must_be_acked_with_reply_ok(self):
        self.assertFalse(self.verdict(cmd_acked=False)["pass"])
        self.assertFalse(self.verdict(cmd_reply_ok=False)["pass"])

    def test_home_needs_a_fresh_hmi_frame(self):
        stale = self.verdict(
            frame=capture("hmi", sequence=10, first_seen_at=10))
        self.assertFalse(stale["pass"])
        self.assertIn("fresh_hmi_frame", stale["missing"])
        early = self.verdict(
            frame=capture("hmi", sequence=11, first_seen_at=40))
        self.assertFalse(early["pass"])
        self.assertIn("fresh_hmi_frame", early["missing"])

    def test_an_hmi_relaunch_is_not_a_home_return(self):
        result = self.verdict(
            frame=capture("hmi", generation=2, sequence=1))
        self.assertFalse(result["pass"])
        self.assertIn("fresh_hmi_frame", result["missing"])

    def test_focus_must_return_to_the_hmi(self):
        result = self.verdict(focus="media")
        self.assertFalse(result["pass"])
        self.assertIn("focus_hmi", result["missing"])


class HomeChainTest(unittest.TestCase):
    LADDER = "\n".join((
        "NAC_HOME_TRACE broker_entry self=0x1 cid=0x2 cmd=32 real=1",
        "NAC_HOME_TRACE force_input self=0x1 cmd=32 real=1",
        "NAC_HOME_TRACE hks_enable self=0x1 cm=0x9 real=1 after=1",
        "NAC_HOME_TRACE trigger_keyboard self=0x9 cmd=32 real=1",
        "NAC_HOME_TRACE trigger_command self=0x9 bytes=00000020 hks=1 real=1",
        "NAC_HOME_TRACE trigger_filters self=0x9 cmd=32 flag=0 real=1",
        "NAC_HOME_TRACE filter_ret cmd=32 flag=0 ret=1",
        "NAC_HOME_TRACE emit_words out=20000000 in=24000000",
    ))

    def test_complete_ladder_is_recorded(self):
        chain = w.home_chain(self.LADDER)
        self.assertTrue(chain["complete"])
        self.assertTrue(all(chain["stages"].values()))

    def test_missing_stage_is_not_assumed(self):
        cut = self.LADDER.split("NAC_HOME_TRACE filter_ret")[0]
        chain = w.home_chain(cut)
        self.assertFalse(chain["complete"])
        self.assertEqual(chain["stages"]["filter_ret"], 0)

    def test_guard_drop_is_named(self):
        chain = w.home_chain(self.LADDER + "\n" + w.GUARD_DROP)
        self.assertTrue(chain["guard_drop"])


class EvidenceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.out = Path(self.tmp.name) / "ev"

    def make(self, sequence=("media", "settings", "media")):
        return w.Witness(self.out, list(sequence),
                         run_dir=Path(self.tmp.name) / "run")

    def test_summary_template_is_honest(self):
        summary = w.summary_template(["media", "settings"], self.out)
        self.assertFalse(summary["pass"])
        self.assertFalse(summary["vehicle_tested"])
        self.assertFalse(summary["installable"])
        self.assertFalse(summary["installability_verified"])

    def test_finish_without_all_legs_cannot_pass(self):
        wit = self.make()
        code = wit.finish("final", True)
        self.assertEqual(code, 1)
        summary = json.loads((self.out / "summary.json").read_text())
        self.assertFalse(summary["pass"])
        self.assertEqual(len(summary["plan"]), 6)
        self.assertFalse(summary["vehicle_tested"])

    def test_finish_labels_no_claim_and_writes_atomically(self):
        wit = self.make()
        wit.finish("no-master", False, no_claim=True, reason="gate")
        summary = json.loads((self.out / "summary.json").read_text())
        self.assertTrue(summary["no_claim"])
        self.assertEqual(summary["tag"], "no-master")
        self.assertEqual(summary["home_proof"], "none")
        self.assertFalse((self.out / "summary.json.new").exists())

    def test_a_failed_leg_blocks_the_run(self):
        wit = self.make()
        wit.record({"kind": "open", "tile": "media",
                    "missing": ["fresh_frame"]})
        code = wit.finish("open-not-proven", False)
        self.assertEqual(code, 1)
        summary = json.loads((self.out / "summary.json").read_text())
        self.assertFalse(summary["pass"])
        self.assertEqual(summary["legs"][0]["missing"], ["fresh_frame"])

    def test_private_frame_handles_never_reach_the_json(self):
        wit = self.make()

        class Handle:
            pass

        wit.record({"kind": "open", "tile": "media", "missing": [],
                    "_frame": Handle(),
                    "frame": {"sequence": 4, "_frame": Handle()}})
        summary = json.loads((self.out / "summary.json").read_text())
        self.assertNotIn("_frame", json.dumps(summary))
        self.assertEqual(summary["legs"][0]["frame"]["sequence"], 4)

    def test_nonce_keys_cannot_read_a_previous_leg(self):
        wit = self.make()
        self.assertEqual(wit.parse_int("ASW_SWAPS_0=5\nASW_SWAPS_1=9",
                                       "ASW_SWAPS_1"), 9)
        self.assertIsNone(wit.parse_int("ASW_SWAPS_0=5", "ASW_SWAPS_1"))

    def test_relaunch_is_required_by_default(self):
        wit = self.make()
        self.assertTrue(wit.require_relaunch)
        self.assertTrue(wit.summary["relaunch"])
        self.assertFalse(wit.summary["pass"])


class StateMachineTest(unittest.TestCase):
    """Drive one open -> HOME pair through the real state machine (no QEMU)."""

    class FakeServer:
        def __init__(self, pixels):
            from rt_viewer import Frame
            self._frame = Frame
            self._pixels = pixels
            self.stream_frames = {"hmi": Frame(1, 1920, 720, pixels)}
            self.focus = "hmi"
            self.generations = {"hmi": 1}

        def stream_generation(self, name):
            return self.generations.get(name, 0)

        def set_focus(self, name):
            self.focus = name
            return name

        def can_queue(self, x, y, scale=1):
            return True

        def queue_input(self, kind, x, y, scale=1):
            return True

    def make(self, td, *, home_cmds=("36", "32")):
        from unittest import mock
        root = Path(td)
        run = root / "run"
        run.mkdir()
        console = run / "console.log"
        console.write_text("")
        with mock.patch.dict(os.environ, {"ASW_ALLOW_NO_RELAUNCH": "1"}):
            wit = w.Witness(root / "ev", ["media"], run_dir=run,
                            home_cmds=home_cmds)
        pixels = b"\x10\x20\x30" * (1920 * 720)
        server = self.FakeServer(pixels)
        wit.server = server
        return root, console, wit, server

    @staticmethod
    def step(wit, console, now):
        return wit.step(now, console.read_text())

    def test_open_then_home_reaches_a_full_pass(self):
        with tempfile.TemporaryDirectory() as td:
            root, console, wit, server = self.make(td)
            step = lambda t: self.step(wit, console, t)

            console.write_text("NAC_RT_COMBINED_CAROUSEL_READY\n")
            self.assertIsNone(step(0))       # boot -> preflight
            self.assertIsNone(step(1))       # probe sent
            self.assertEqual(wit.stage, wit.S_PREFLIGHT)
            console.write_text(
                "NAC_RT_COMBINED_CAROUSEL_READY\n"
                "ASW_MASTER_STATE=OWNED\nASW_MASTER_DONE\n")
            self.assertIsNone(step(2))       # answer -> begin
            self.assertIsNone(step(3))       # open leg: begin
            self.assertIsNone(step(4))       # open leg: click (no app yet)
            server.stream_frames["media"] = server._frame(
                1, 1920, 720, server._pixels)
            console.write_text(console.read_text() +
                               "NAC_TILE_ROUTER_QUEUED tile=media seq=1\n"
                               "NAC_TILE_APP_LAUNCH tile=media pid=1\n"
                               "NAC_TILE_APP_SHOW_SENT tile=media\n")
            self.assertIsNone(step(5))       # fresh app frame -> evidence
            console.write_text(console.read_text() +
                               "ASW_SWAPS_0=5\nASW_BRIDGE_0=1\n")
            self.assertIsNone(step(6))       # open leg passes
            self.assertEqual(len(wit.results), 1)
            self.assertTrue(wit.results[0]["pass"], wit.results[0])
            self.assertEqual(wit.state, "media")

            self.assertIsNone(step(7))       # HOME baseline command
            console.write_text(console.read_text() + "ASW_HOME_BASE_1=3\n")
            self.assertIsNone(step(8))       # HOME command issued
            console.write_text(console.read_text() +
                               "NAC_TILE_HOME_CMD sent=1 command=36 "
                               "client=HMIInternalApplication reply=ok\n")
            server.stream_frames["hmi"] = server._frame(
                2, 1920, 720, server._pixels)
            self.assertIsNone(step(9.2))     # acked + fresh HMI -> evidence
            console.write_text(console.read_text() +
                               "SIX_HMI_HOME_COUNT=4\n")
            self.assertIsNone(step(10))      # home leg passes
            self.assertEqual(len(wit.results), 2)
            self.assertTrue(wit.results[1]["pass"], wit.results[1])
            self.assertEqual(wit.results[1]["proof"],
                             "guest-hmi-carousel-show")
            self.assertEqual(wit.state, "hmi")
            self.assertEqual(wit.index, 2)
            self.assertEqual(wit.finish("final", True), 0)
            summary = json.loads((root / "ev" / "summary.json").read_text())
            self.assertTrue(summary["pass"])
            self.assertFalse(summary["vehicle_tested"])

    def test_host_focus_alone_cannot_finish_the_run(self):
        with tempfile.TemporaryDirectory() as td:
            root, console, wit, server = self.make(td, home_cmds=("36",))
            step = lambda t: self.step(wit, console, t)

            console.write_text("NAC_RT_COMBINED_CAROUSEL_READY\n")
            step(0)                          # boot -> preflight
            step(1)                          # probe sent
            console.write_text(
                "NAC_RT_COMBINED_CAROUSEL_READY\n"
                "ASW_MASTER_STATE=OWNED\nASW_MASTER_DONE\n")
            step(2)                          # answer -> begin
            step(3)                          # open leg: begin
            step(4)                          # open leg: click
            server.stream_frames["media"] = server._frame(
                1, 1920, 720, server._pixels)
            console.write_text(console.read_text() +
                               "NAC_TILE_ROUTER_QUEUED tile=media seq=1\n"
                               "NAC_TILE_APP_LAUNCH tile=media pid=1\n"
                               "NAC_TILE_APP_SHOW_SENT tile=media\n")
            step(5)                          # fresh app frame -> evidence
            console.write_text(console.read_text() +
                               "ASW_SWAPS_0=5\nASW_BRIDGE_0=1\n")
            step(6)                          # open passes
            step(7)                          # HOME baseline command
            console.write_text(console.read_text() + "ASW_HOME_BASE_1=3\n")
            step(8)                          # HOME command issued
            console.write_text(console.read_text() +
                               "NAC_TILE_HOME_CMD sent=1 command=36 "
                               "client=HMIInternalApplication reply=ok\n")
            server.stream_frames["hmi"] = server._frame(
                2, 1920, 720, server._pixels)
            step(9.2)                        # acked + fresh HMI -> evidence
            console.write_text(console.read_text() +
                               "SIX_HMI_HOME_COUNT=3\n")   # unchanged
            step(10)
            self.assertEqual(len(wit.results), 2)
            self.assertFalse(wit.results[1]["pass"])
            self.assertEqual(wit.results[1]["proof"],
                             "host-focus-only (rejected)")


class LaneEnvTest(unittest.TestCase):
    def test_home_and_guest_evidence_knobs_are_existing_shims(self):
        env = w.lane_env(["media", "settings"])
        self.assertEqual(env["NAC_HOME_TRACE"], "1")
        self.assertEqual(env["NAC_HOME_HKS"], "1")
        self.assertEqual(env["NAC_RT_TRACE_HMI"], "1")
        self.assertEqual(env["NAC_RT_HMI_TAIL"], "0")
        self.assertEqual(env["NAC_RT_DBUS_WATCH"], "1")
        self.assertEqual(env["NAC_RT_SEED_RCT"], "1")
        self.assertEqual(env["NAC_RT_TILE_LUC_SET_APP"], "1")
        self.assertNotIn("NAC_HOME_SSW_AUTO", env)
        self.assertNotIn("NAC_HOME_VUC", env)

    def test_apps_tile_adds_the_existing_luc_fixtures(self):
        self.assertEqual(w.lane_env(["apps"])["NAC_RT_APP_SERVICES"], "1")
        self.assertEqual(w.lane_env(["apps"])["NAC_W1_BROKER_HOOK"], "1")
        self.assertNotIn("NAC_W1_BROKER_HOOK",
                         w.lane_env(["media", "settings"]))

    def test_build_argv_uses_the_slot_ports(self):
        with tempfile.TemporaryDirectory() as td:
            argv = w.build_argv(Path(td), ["media", "settings"], slot=2)
        self.assertIn("--mode", argv)
        self.assertEqual(argv[argv.index("--mode") + 1], "combined")
        self.assertIn("--tile-router", argv)
        self.assertIn("--console-commands", argv)
        self.assertEqual(argv[argv.index("--ports") + 1], "5655-5661")
        self.assertEqual(argv[argv.index("--run-dir") + 1], td)
        for name in ("hmi", "media", "settings", "apps"):
            self.assertIn("=" + name,
                          argv[argv.index("--stream-names") + 1] + ",")


class SourceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT / "tools/app_switch_witness.py").read_text()

    def test_only_existing_stock_inputs_are_used(self):
        self.assertIn("NAC_TILE_APP_SHOW_SENT", self.source)
        self.assertIn("NAC_TILE_APP_ALREADY", self.source)
        self.assertIn("NAC_TILE_ROUTER_QUEUED", self.source)
        self.assertIn("MenuPopup_GeneralMenuLogic.qml", self.source)
        self.assertIn("HOME_CMD = '/tmp/nac/nac-home-cmd.sh'", self.source)
        self.assertIn("EVIDENCE_CMD = '/tmp/nac/nac-evidence.sh'", self.source)
        self.assertIn("stream_generation", self.source)
        self.assertIn("frame_fresh", self.source)

    def test_no_home_instrumentation_or_workaround(self):
        for forbidden in ("NAC_HOME_SSW_AUTO", "NAC_HOME_VUC",
                          "/dev/vuc_key", "NAC_HOME_EMIT"):
            self.assertNotIn(forbidden, self.source, forbidden)

    def test_no_full_os_aggregation_or_qemu_spawn(self):
        self.assertNotIn("import full_os_witness", self.source)
        self.assertNotIn("from full_os_witness", self.source)
        self.assertNotIn("qemu-system", self.source)
        self.assertNotIn("prepare_rt", self.source)

    def test_no_host_drawn_ui(self):
        for forbidden in ("QPainter", "draw_text", "fillRect", "putpixel"):
            self.assertNotIn(forbidden, self.source, forbidden)

    def test_pass_marker_and_honesty_defaults(self):
        self.assertIn("DONE pass=", self.source)
        self.assertIn("'vehicle_tested': False", self.source)
        self.assertIn("'installable': False", self.source)


if __name__ == "__main__":
    unittest.main()
