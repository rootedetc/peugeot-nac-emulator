#!/usr/bin/env python3
"""Offline tests for tools/home_bar_witness.py (no QEMU).

The witness itself needs a gated boot; its fail-closed verdict, argument
wiring, console-block parsing and evidence writing are pure and tested here.
"""
import json
from pathlib import Path
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import home_bar_witness as w  # noqa: E402

GOOD = dict(tile="media", boot=True, tile_ack=True, tile_frame=True,
            tile_focus=True, home_ack=True, home_focus_hmi=True,
            guest_home_show=True)


class VerdictTest(unittest.TestCase):
    def test_full_guest_proof_passes(self):
        result = w.verdict(**GOOD)
        self.assertTrue(result["pass"])
        self.assertEqual(result["missing"], [])
        self.assertEqual(result["home_proof"], "guest-hmi-carousel-show")

    def test_host_focus_alone_never_passes(self):
        kwargs = dict(GOOD, guest_home_show=False)
        result = w.verdict(**kwargs)
        self.assertFalse(result["pass"])
        self.assertEqual(result["missing"], ["guest_home_show"])
        self.assertEqual(result["home_proof"], "host-focus-only")

    def test_guest_show_without_ack_still_fails(self):
        result = w.verdict(**dict(GOOD, home_ack=False))
        self.assertFalse(result["pass"])
        self.assertIn("home_ack", result["missing"])
        self.assertEqual(result["home_proof"], "guest-hmi-carousel-show")

    def test_each_required_check_is_fail_closed(self):
        for name in ("boot", "tile_ack", "tile_frame", "tile_focus",
                     "home_ack", "home_reply_ok", "guest_home_show"):
            result = w.verdict(**dict(GOOD, **{name: False}))
            self.assertFalse(result["pass"], name)
            self.assertEqual(result["missing"], [name], name)

    def test_host_focus_is_recorded_but_not_required(self):
        # With the real 0x20 command the carousel is proved by the guest HMI's
        # own requestShow; where the viewer left its focus is not evidence and
        # must not fail (or pass) the run on its own.
        result = w.verdict(**dict(GOOD, home_focus_hmi=False))
        self.assertTrue(result["pass"])
        self.assertFalse(result["checks"]["home_focus_hmi"])

    def test_home_not_attempted_always_fails_closed(self):
        # No stock 0x20 input-command injector: HOME was never pressed, so even
        # a perfect tile must not pass and the proof may not be host focus.
        result = w.verdict(**dict(GOOD, home_attempted=False))
        self.assertFalse(result["pass"])
        self.assertIn("home_not_attempted", result["missing"])
        self.assertEqual(result["home_proof"], "none")
        self.assertFalse(result["home_attempted"])

    def test_home_attempted_defaults_true(self):
        self.assertTrue(w.verdict(**GOOD)["home_attempted"])

    def test_nothing_delivered_is_no_proof(self):
        result = w.verdict(tile="apps", boot=False, tile_ack=False,
                           tile_frame=False, tile_focus=False, home_ack=False,
                           home_focus_hmi=False, guest_home_show=False)
        self.assertFalse(result["pass"])
        self.assertEqual(result["home_proof"], "none")


class HomePlanTest(unittest.TestCase):
    def test_home_plan_reports_the_available_transport(self):
        plan = w.home_plan()
        self.assertEqual(plan["kind"], "guest")
        self.assertEqual(plan["action"], "home")
        self.assertEqual(plan["hmi_command"], 0x20)
        self.assertNotIn("x", plan)

    def test_home_plan_still_fails_closed_without_an_injector(self):
        import home_bar as hb
        original = hb.button_action

        def fake(button):
            return {"kind": "unavailable", "stream": None,
                    "reason": "no_input_command_injector",
                    "stock_path": "x", "why": "no injector"}

        hb.button_action = fake
        try:
            self.assertEqual(w.home_plan()["kind"], "unavailable")
        finally:
            hb.button_action = original


class ButtonVerdictTest(unittest.TestCase):
    """Each button is proved on its own stream; nothing passes by accident."""

    def test_full_proof_passes(self):
        result = w.button_verdict(button="MEDIA", ack=True, frame_new=True,
                                  focus=True, markers=["NAC_TILE_APP_LAUNCH tile=media"])
        self.assertTrue(result["pass"])
        self.assertEqual(result["missing"], [])

    def test_every_required_part_is_fail_closed(self):
        good = dict(button="MEDIA", ack=True, frame_new=True, focus=True,
                    markers=["NAC_TILE_APP_LAUNCH tile=media"])
        for param, value in (("ack", False), ("frame_new", False),
                             ("focus", False), ("markers", [])):
            result = w.button_verdict(**dict(good, **{param: value}))
            self.assertFalse(result["pass"], param)
            self.assertTrue(result["missing"], param)

    def test_ac_is_record_only_and_never_passes(self):
        result = w.button_verdict(button="AC", ack=True, frame_new=True,
                                  focus=True, markers=["x"], record_only=True)
        self.assertFalse(result["pass"])
        self.assertTrue(result["record_only"])
        self.assertEqual(result["no_claim"], "record_only_until_climate_service_owner")

    def test_a_stale_frame_is_not_a_press(self):
        # frame_new=False models "the stream still shows the picture from the
        # previous press" (sequence did not advance): not evidence.
        result = w.button_verdict(button="PHONE", ack=True, frame_new=False,
                                  focus=True, markers=["x"])
        self.assertFalse(result["pass"])
        self.assertIn("frame_new", result["missing"])

    def test_button_mode_is_parsed_and_validated(self):
        self.assertEqual(w.parse_buttons("home, media ,AC"),
                         ["HOME", "MEDIA", "AC"])
        self.assertEqual(w.parse_buttons(""), [])
        with self.assertRaises(ValueError):
            w.parse_buttons("MEDIA,BACK")


class ButtonModeTest(unittest.TestCase):
    """The button loop's decisions, against a viewer-contract fake (no QEMU)."""

    class Frame:
        def __init__(self, seq, black=False):
            self.sequence, self.black = seq, black

    def fake_server(self):
        test = self

        class Server:
            focus = "hmi"
            streams = ["hmi", "media", "nav"]
            latest_frame = None

            def __init__(self):
                self.stream_frames = {}
                test.presses = []

            def set_focus(self, name):
                self.focus = name
                return name

            def poll(self):
                # Each press makes that stream emit a NEW frame, exactly what
                # a real shipped app does when it is shown.
                for tile in test.presses:
                    prev = self.stream_frames.get(tile)
                    seq = (prev.sequence if prev else 0) + 1
                    self.stream_frames[tile] = test.Frame(seq)

        return Server()

    def make_witness(self, buttons):
        class Args:
            tile = "media"
            scale = 2
            dump_console = False
            step_timeout = 2.0
            run_dir = None
            out = None

        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        root = Path(holder.name)
        Args.out = root / "out"
        Args.out.mkdir(parents=True)
        Args.run_dir = root / "run"
        Args.run_dir.mkdir()
        (Args.run_dir / "console.log").write_text("")
        (Args.run_dir / "extra.cmd").write_text("")
        Args.buttons = buttons
        witness = w.Witness(Args)
        witness.start = time.monotonic()
        return witness, Args

    def test_tile_buttons_pass_only_with_their_own_new_frame(self):
        witness, args = self.make_witness(["MEDIA"])
        server = self.fake_server()
        tile = "media"

        def pump(predicate, timeout, label):
            for _ in range(200):
                witness.state.tick(time.monotonic(), console_lines=[])
                witness.state.guest.last_result = "MEDIA"
                for entry in witness.state.guest.history:
                    entry.ok = True
                server.stream_frames[tile] = self.Frame(7)
                server.focus = tile          # the viewer focuses the press
                if predicate():
                    return True
            return None

        def tick():
            witness.state.tick(time.monotonic(), console_lines=[])

        witness.console.write_text("NAC_TILE_APP_LAUNCH tile=media pid=1 port=1\n")
        witness.collect_markers = lambda prefix, limit=8: ["NAC_TILE_APP_LAUNCH tile=media"]
        code = witness.drive_buttons(server, tick, pump)
        self.assertEqual(code, 0, witness.summary)
        self.assertTrue(witness.summary["buttons"][0]["pass"])
        self.assertTrue(witness.summary["buttons"][0]["frame_new"])

    def test_ac_never_passes(self):
        witness, args = self.make_witness(["AC"])

        def pump(predicate, timeout, label):
            witness.state.guest.ac_state = "unavailable: no ClimateHMIService owner"
            return True

        def tick():
            witness.state.tick(time.monotonic(), console_lines=[])

        witness.collect_markers = lambda prefix, limit=8: []
        code = witness.drive_buttons(self.fake_server(), tick, pump)
        row = witness.summary["buttons"][0]
        self.assertEqual(code, 1)
        self.assertFalse(row["pass"])
        self.assertEqual(row["no_claim"],
                         "record_only_until_climate_service_owner")
        self.assertEqual(witness.summary["button_states"]["AC"], "hold")


class WiringTest(unittest.TestCase):
    def test_build_argv_matches_the_real_lane(self):
        class Args:
            scale = 2
        with tempfile.TemporaryDirectory() as td:
            class _W:
                run_dir = Path(td)
            argv = w.build_argv(_W(), Args())
        self.assertIn("--mode", argv)
        self.assertEqual(argv[argv.index("--mode") + 1], "combined")
        self.assertIn("--tile-router", argv)
        self.assertIn("--headless", argv)
        self.assertIn("--skip-build", argv)
        self.assertIn("--console-commands", argv)
        self.assertEqual(argv[argv.index("--ports") + 1], "5555-5561")
        names = argv[argv.index("--stream-names") + 1]
        for name in ("hmi", "media", "nav", "settings", "phone", "apps", "drive"):
            self.assertIn("=" + name, names + ",")

    def test_marker_constants_are_the_documented_stock_paths(self):
        self.assertEqual(w.BOOT_MARKER, "NAC_RT_COMBINED_CAROUSEL_READY")
        self.assertIn("MenuPopup_GeneralMenuLogic.qml", w.HOME_SHOW_MARKER)
        self.assertEqual(w.HMI_LOG, "/tmp/nac-combined-hmi.log")
        self.assertEqual(w.TILES, ("media", "apps"))

    def test_lane_env_proves_home_and_keeps_the_uart_quiet(self):
        env = w.lane_env("media")
        self.assertEqual(env["NAC_RT_TRACE_HMI"], "1")   # guest HOME proof
        self.assertEqual(env["NAC_RT_HMI_TAIL"], "0")    # no UART flood
        self.assertEqual(env["NAC_RT_DLT"], "0")
        self.assertEqual(env["NAC_RT_CAROUSEL_TEST"], "1")
        self.assertEqual(env["NAC_RT_CAROUSEL_KEEP_OPEN"], "1")
        self.assertEqual(env["NAC_RT_APPS"], "auto")
        self.assertEqual(env["NAC_RT_HOME_BAR"], "1")
        self.assertEqual(env["NAC_RT_SEED_RCT"], "1")
        self.assertNotIn("NAC_RT_APP_SERVICES", env)
        # HOME's chain evidence needs the master shim preloaded and the stock
        # HK enable; both are inert/labelled emulator shims.
        self.assertEqual(env["NAC_HOME_TRACE"], "1")
        self.assertEqual(env["NAC_HOME_HKS"], "1")

    def test_apps_tile_adds_the_luc_fixtures(self):
        env = w.lane_env("apps")
        self.assertEqual(env["NAC_RT_APP_SERVICES"], "1")
        self.assertEqual(env["NAC_W1_BROKER_HOOK"], "1")
        self.assertEqual(w.lane_env("media").get("NAC_W1_BROKER_HOOK"), None)

    def test_witness_never_injects_a_screen_click(self):
        # The old (120,150) sidebar click is a different control on 44.07; the
        # witness must only read the guest and record the HOME gap.
        source = (ROOT / "tools/home_bar_witness.py").read_text()
        for forbidden in ("queue_input", "last_click", "state.click",
                          "send_click", "(120, 150)", "120, 150"):
            self.assertNotIn(forbidden, source, forbidden)
        self.assertIn("sltForceInputNotification", source)
        self.assertIn("NameHasOwner", source)

    def test_witness_never_draws(self):
        source = (ROOT / "tools/home_bar_witness.py").read_text()
        for forbidden in ("QPainter", "draw_text", "fillRect", "putpixel"):
            self.assertNotIn(forbidden, source)


class HomeChainTest(unittest.TestCase):
    """The stock ladder the master's own trace shows (pure parsing)."""

    LADDER = "\n".join((
        "NAC_HOME_TRACE loaded=1 pid=42",
        "NAC_HOME_TRACE broker_entry self=0x1 cid=0x2 cmd=32 real=1",
        "NAC_HOME_TRACE force_input self=0x1 cmd=32 real=1",
        "NAC_HOME_TRACE hks_enable self=0x1 cm=0x9 real=1 after=1",
        "NAC_HOME_TRACE trigger_keyboard self=0x9 cmd=32 real=1",
        "NAC_HOME_TRACE trigger_command self=0x9 bytes=00000020 hks=1 real=1",
        "NAC_HOME_TRACE trigger_filters self=0x9 cmd=32 flag=0 real=1",
        "NAC_HOME_TRACE filter_ret cmd=32 flag=0 ret=1",
        "NAC_HOME_TRACE emit_words out=20000000 in=24000000",
    ))

    def test_complete_ladder_is_reported_stage_by_stage(self):
        chain = w.home_chain(self.LADDER)
        self.assertTrue(chain["complete"])
        self.assertEqual(set(chain["stages"]), {name for name, _ in w.CHAIN})
        self.assertTrue(all(v == 1 for v in chain["stages"].values()))
        self.assertEqual(chain["hks_after"], "1")
        self.assertFalse(chain["guard_drop"])

    def test_missing_stage_is_not_assumed(self):
        cut = self.LADDER.split("NAC_HOME_TRACE filter_ret")[0]
        chain = w.home_chain(cut)
        self.assertFalse(chain["complete"])
        self.assertEqual(chain["stages"]["filter_ret"], 0)

    def test_guard_drop_is_named_explicitly(self):
        chain = w.home_chain(self.LADDER +
                             "\nqWarning: HKs disabled because of event guard.\n")
        self.assertTrue(chain["guard_drop"])
        self.assertIn("HKs disabled because of event guard", w.GUARD_DROP)

    def test_empty_log_claims_nothing(self):
        chain = w.home_chain("")
        self.assertFalse(chain["complete"])
        self.assertIsNone(chain["hks_after"])
        self.assertFalse(chain["guard_drop"])

    def test_callouts_keep_the_masters_own_lines_only(self):
        text = ("some unrelated line\nNAC_HOME_TRACE trigger_command self=0x9 "
                "bytes=00000020 hks=0 real=1\ncopying files\n")
        self.assertEqual(w.callouts(text),
                         ["NAC_HOME_TRACE trigger_command self=0x9 "
                          "bytes=00000020 hks=0 real=1"])

    def test_the_witness_reads_the_master_log_not_the_hmi_log(self):
        source = (ROOT / "tools/home_bar_witness.py").read_text()
        self.assertEqual(w.MASTER_LOG, "/tmp/nac-hmi-master.log")
        self.assertIn("MASTER_LOG", source)
        self.assertIn("HBW_HKS_ENABLE=", source)
        self.assertIn("HBW_HMI_CAROUSEL=", source)

    def test_the_console_copy_carries_the_same_ladder(self):
        # The shim writes every line to stderr AND /dev/console, so a console
        # copy is a valid source when the lane dir is gone.
        console = "\n".join((self.LADDER,
                             "SIX apps open pixels=0",
                             "NAC_HOME_TRACE emit_words out=x in=y"))
        lines = w.trace_lines(console)
        self.assertTrue(lines)
        self.assertNotIn("SIX apps open", lines)
        self.assertTrue(w.home_chain("\n".join(lines))["complete"])
        self.assertEqual(w.trace_lines("no trace here"), [])


class EvidenceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = Path(self.tmp.name) / "ev"

        class Args:
            tile = "media"
            out = self.out
            run_dir = Path(self.tmp.name) / "lane"
            scale = 2

        self.args = Args()

    def tearDown(self):
        self.tmp.cleanup()

    def test_console_block_takes_the_newest_complete_block(self):
        wit = w.Witness(self.args)
        (wit.run_dir).mkdir(parents=True, exist_ok=True)
        (wit.run_dir / "console.log").write_text(
            "noise\nA_BEGIN\nold\nA_END\nmore\nA_BEGIN\nnew show\nA_END\ntail\n")
        self.assertIn("new show", wit.console_block("A_BEGIN", "A_END"))
        self.assertNotIn("old", wit.console_block("A_BEGIN", "A_END"))
        self.assertEqual(wit.console_block("MISSING", "A_END"), "")

    def test_incomplete_block_is_empty(self):
        wit = w.Witness(self.args)
        wit.run_dir.mkdir(parents=True, exist_ok=True)
        (wit.run_dir / "console.log").write_text("A_BEGIN\npartial\n")
        self.assertEqual(wit.console_block("A_BEGIN", "A_END"), "")

    def test_set_check_writes_summary_each_step(self):
        wit = w.Witness(self.args)
        wit.set_check("boot", True)
        summary = json.loads((self.out / "summary.json").read_text())
        self.assertEqual(summary["checks"], {"boot": True})
        self.assertFalse(summary["pass"])
        self.assertFalse(summary["ac_claim"])
        wit.set_check("tile_ack", False)
        summary = json.loads((self.out / "summary.json").read_text())
        self.assertEqual(summary["checks"]["tile_ack"], False)

    def test_witness_ack_token_is_hex(self):
        wit = w.Witness(self.args)
        self.assertRegex(wit.state.token, r"^[0-9a-f]{1,32}$")

    def test_send_diag_uses_a_non_window_token(self):
        wit = w.Witness(self.args)
        wit.run_dir.mkdir(parents=True, exist_ok=True)
        wit.send_diag("echo hello")
        command = (wit.run_dir / "extra.cmd").read_text()
        self.assertIn("echo hello", command)
        self.assertIn("HBW_ACK 1", command)
        self.assertNotIn("NAC_HOME_BAR_ACK", command)


if __name__ == "__main__":
    unittest.main()
