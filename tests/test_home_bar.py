#!/usr/bin/env python3
"""Offline tests for the physical quick-switch button bar (no QEMU, no guest).

Covers tools/home_bar.py (button plan, ack-paced guest queue, click queue,
viewer host, run-dir discovery, status text), the viewer hook contract and the
guest agent emulator-rt/guest/nac-home-bar.sh with a fake dbus-send.
"""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import home_bar as hb  # noqa: E402

GUEST_AGENT = ROOT / "emulator-rt/guest/nac-home-bar.sh"


def read(path):
    return Path(path).read_text()


class ButtonPlanTest(unittest.TestCase):
    def test_home_is_the_stock_input_command(self):
        action = hb.button_action("HOME")
        self.assertEqual(action["kind"], "guest")
        self.assertEqual(action["action"], "home")
        self.assertEqual(action["stream"], "hmi")   # viewer returns to the HMI
        command = hb.guest_command("HOME", 1, "abc123")
        self.assertIn("sh /tmp/nac/nac-home-bar.sh home", command)
        self.assertIn("NAC_HOME_BAR_ACK seq=1 token=abc123 button=HOME", command)
        # The stock command lives in the guest injector, which uses the shipped
        # ClientBroker surface (not a screen click).
        agent = read(GUEST_AGENT)
        self.assertIn("nac-home-cmd.sh", agent)
        injector = read(ROOT / "emulator-rt/guest/nac-home-cmd.sh")
        self.assertIn("sltForceInputNotification", injector)
        self.assertIn("V:s:$client", injector)
        self.assertIn("i:$cmd", injector)
        self.assertIn("NAC_HOME_CMD:-32", injector)

    def test_tiles_use_the_real_launcher_and_focus_their_stream(self):
        expected = {"NAV": "nav", "PHONE": "phone", "MEDIA": "media",
                    "SETTINGS": "settings", "DRIVE": "drive", "APPS": "apps"}
        for button, tile in expected.items():
            action = hb.button_action(button)
            self.assertEqual(action["kind"], "guest", button)
            self.assertEqual(action["stream"], tile, button)
            command = hb.guest_command(button, 7, "abc123")
            self.assertIn("sh /tmp/nac/nac-home-bar.sh tile " + tile, command)
            self.assertIn("/tmp/nac/nac-tile-apps.sh", read(GUEST_AGENT))
            self.assertIn("NAC_HOME_BAR_ACK seq=7 token=abc123", command)
            self.assertIn("button=" + button, command)

    def test_ac_uses_the_shipped_climate_show_path(self):
        action = hb.button_action("AC")
        self.assertEqual(action["kind"], "guest")
        self.assertIsNone(action["stream"])
        command = hb.guest_command("AC", 3, "beef01")
        self.assertIn("nac-home-bar.sh climate", command)
        self.assertIn("NAC_HOME_BAR_ACK seq=3 token=beef01 button=AC", command)
        script = read(GUEST_AGENT)
        self.assertIn("com.ovip.hmi.ClimateHMIService", script)
        self.assertIn("/OClimateHMIService", script)
        self.assertIn("sltShowClimateScreen", script)
        self.assertIn("NAC_HOME_BAR_AC_UNAVAILABLE", script)
        self.assertNotIn("host-drawn", script)

    def test_unknown_button_is_refused(self):
        with self.assertRaises(ValueError):
            hb.button_action("CLIMATE")
        with self.assertRaises(ValueError):
            hb.button_action("BACK")

    def test_map_point_identity_and_scaling(self):
        self.assertEqual(hb.map_point(120, 150, 1920, 720), (120, 150))
        self.assertEqual(hb.map_point(120, 150, 960, 360), (60, 75))
        self.assertEqual(hb.map_point(5000, 5000, 1920, 720), (1919, 719))

    def test_probe_command_is_read_only(self):
        command = hb.probe_command(11, "abc123")
        self.assertIn("climate-status", command)
        self.assertNotIn(" climate ", command)

    def test_mailbox_line_is_valid_sh_and_always_acks(self):
        command = hb.guest_command("NAV", 5, "abc123")
        syntax = subprocess.run(["sh", "-n", "-c", command],
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(syntax.returncode, 0, syntax.stderr)
        self.assertIn("[ -f /tmp/nac/nac-home-bar.sh ]", command)
        self.assertIn("NAC_HOME_BAR_AGENT_MISSING", command)
        result = subprocess.run(["sh", "-c", command],
                                env=dict(os.environ, PATH="/bin:/usr/bin:/sbin:/usr/sbin"),
                                capture_output=True, text=True, timeout=30)
        # The ack must be emitted even when the guest payload predates the
        # agent, otherwise the host queue would stall on a stale image.
        self.assertIn("NAC_HOME_BAR_ACK seq=5 token=abc123 button=NAV",
                      result.stdout)


class GuestQueueTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.run_dir = Path(self.tmp.name)
        self.q = hb.GuestQueue(self.run_dir, token="abc123", ack_timeout=10.0,
                               retries=2)
        self.mailbox = self.run_dir / "extra.cmd"

    def tearDown(self):
        self.tmp.cleanup()

    def ack(self, seq, token="abc123", button="MEDIA"):
        return "NAC_HOME_BAR_ACK seq=%d token=%s button=%s" % (seq, token, button)

    def test_one_command_in_flight_and_in_order(self):
        self.q.press("MEDIA", now=0)
        self.assertIn("tile media", read(self.mailbox))
        self.q.press("NAV", now=0)
        self.q.press("MEDIA", now=0)
        self.assertEqual(self.q.depth(), 3)          # 1 in flight + 2 queued
        self.assertNotIn("tile nav", read(self.mailbox))
        self.q.tick(0.1, [self.ack(1)])
        self.assertIn("tile nav", read(self.mailbox))
        self.assertEqual(self.q.last_result, "MEDIA")

    def test_duplicate_presses_are_not_collapsed(self):
        for _ in range(4):
            self.q.press("APPS", now=0)
        delivered = []
        now = 0.0
        while self.q.depth():
            command = read(self.mailbox)
            match = re.search(r"NAC_HOME_BAR_ACK seq=(\d+) token=abc123", command)
            self.assertIsNotNone(match, command)
            delivered.append(re.search(r"tile (\w+)", command).group(1))
            now += 1
            self.q.tick(now, [self.ack(int(match.group(1)), button="APPS")])
        self.assertEqual(delivered, ["apps"] * 4)

    def test_retry_uses_a_new_seq_and_accepts_the_old_ack(self):
        self.q.press("DRIVE", now=0)
        self.q.tick(10.5)                     # no ack -> retry
        self.assertEqual(self.q.current.attempts, 2)
        self.assertIn("seq=2 token=abc123", read(self.mailbox))
        self.q.tick(10.6, [self.ack(1, button="DRIVE")])   # first copy acked
        self.assertIsNone(self.q.current)
        self.assertEqual(self.q.last_result, "DRIVE")

    def test_gives_up_after_retries_and_moves_on(self):
        self.q.press("DRIVE", now=0)
        self.q.press("MEDIA", now=0)
        self.q.tick(10.5)
        self.q.tick(21.0)
        self.assertEqual(self.q.current.button, "DRIVE")
        self.q.tick(31.5)                     # attempts=3 > retries=2
        self.assertEqual(self.q.current.button, "MEDIA")
        self.assertIn("no_ack", [h.error for h in self.q.history])

    def test_stale_token_ack_is_ignored(self):
        self.q.press("MEDIA", now=0)
        self.q.tick(1, [self.ack(1, token="ffffff")])
        self.assertIsNotNone(self.q.current)
        self.q.tick(2, [self.ack(1)])
        self.assertIsNone(self.q.current)

    def test_unrelated_seq_is_ignored(self):
        self.q.press("MEDIA", now=0)
        self.q.tick(1, [self.ack(99)])
        self.assertIsNotNone(self.q.current)

    def test_queue_depth_is_bounded(self):
        q = hb.GuestQueue(self.run_dir, token="abc123", max_depth=2)
        self.assertTrue(q.press("MEDIA", now=0))
        self.assertTrue(q.press("NAV", now=0))
        self.assertFalse(q.press("APPS", now=0))
        self.assertEqual(q.rejected, 1)

    def test_probe_goes_through_the_same_queue(self):
        self.q.press("MEDIA", now=0)
        self.assertTrue(self.q.probe_ac(now=0))
        self.q.tick(1, [self.ack(1)])
        self.assertIn("climate-status", read(self.mailbox))
        match = re.search(r"NAC_HOME_BAR_ACK seq=(\d+)", read(self.mailbox))
        self.q.tick(2, [self.ack(int(match.group(1)), button="AC_PROBE")])
        self.assertIsNone(self.q.current)

    def test_ac_markers_become_status_text(self):
        self.q.tick(0, ["NAC_HOME_BAR_AC_STATUS owner=no bus=com.ovip.hmi.ClimateHMIService"])
        self.assertIn("unavailable", self.q.ac_state)
        self.q.tick(0, ["NAC_HOME_BAR_AC_SHOW_END"])
        self.assertIn("show call sent", self.q.ac_state)

    def test_write_failure_is_reported_not_raised(self):
        missing = self.run_dir / "gone"
        q = hb.GuestQueue(missing, token="abc123")
        q.press("MEDIA", now=0)
        self.assertIsNone(q.current)
        self.assertIn("mailbox_write", q.history[0].error)

    def test_home_uses_the_stock_command_mailbox(self):
        self.q.press("HOME", now=0)
        command = self.mailbox.read_text()
        self.assertIn("nac-home-bar.sh home", command)
        self.assertIn("NAC_HOME_BAR_ACK", command)
        self.assertNotIn("extra.cmd", command)
        # The status only claims delivery once the injector's real reply is in
        # the console.
        self.q.tick(0.1, ["NAC_TILE_HOME_CMD sent=1 command=32 "
                          "client=HMIInternalApplication reply=ok"])
        self.assertIn("delivered", self.q.home_state)
        self.q.tick(0.2, ["NAC_TILE_HOME_CMD sent=0 command=32 "
                          "client=HMIInternalApplication "
                          "REPLY error=org.freedesktop.DBus.Error.ServiceUnknown"])
        self.assertIn("FAILED", self.q.home_state)


class FakeServer:
    def __init__(self, fail_first=0):
        self.calls = []
        self.focus = "media"
        self.streams = ["hmi", "media", "nav"]
        self.generation = 1
        self.latest_frame = None
        self.fail_first = fail_first

    def queue_input(self, event, x, y, scale=1):
        if self.fail_first > 0:
            self.fail_first -= 1
            self.calls.append(("fail", event, x, y))
            return False
        self.calls.append(("ok", event, x, y))
        return True

    def set_focus(self, name):
        self.focus = name
        return name


class Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


class HomeBarHostTest(unittest.TestCase):
    def _click(self, now=0.0):
        # The click transport is no longer a button path (HOME is the stock
        # input command); it stays covered by injecting the same record the
        # viewer control channel accepts.
        self.state.click.send_click(self.state._next_seq(), "HOME", 120, 150, now)
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.run_dir = Path(self.tmp.name)
        self.state = hb.BarState(self.run_dir, token="abc123", click_timeout=2.0)
        self.clock = Clock()
        self.server = FakeServer()
        self.host = hb.HomeBarHost(self.run_dir, self.server, clock=self.clock,
                                   click_gap=0.06, retry_gap=0.01,
                                   retry_seconds=1.0, log=lambda *a: None)

    def tearDown(self):
        self.host.close()
        self.tmp.cleanup()

    def drain_acks(self, now=0.0):
        lines = (self.run_dir / "home-bar/ack.jsonl").read_text().splitlines()
        self.state.tick(now, console_lines=[], ack_lines=lines)
        return lines

    def test_click_transport_is_paced_press_then_release(self):
        self._click(now=0)
        self.host.on_tick()                    # press
        self.assertEqual(self.server.calls, [("ok", 1, 120, 150)])
        self.clock.now = 0.02
        self.host.on_tick()                    # still inside the click gap
        self.assertEqual(len(self.server.calls), 1)
        self.clock.now = 0.10
        self.host.on_tick()                    # release
        self.assertEqual(self.server.calls,
                         [("ok", 1, 120, 150), ("ok", 2, 120, 150)])
        self.assertTrue(self.drain_acks())
        self.assertEqual(self.state.click.last_click["button"], "HOME")
        self.assertTrue(self.state.click.last_click["queued"])

    def test_click_transport_scales_to_the_live_frame(self):
        class Frame:
            width, height = 960, 360
        self.server.latest_frame = Frame()
        self._click(now=0)
        self.host.on_tick()
        self.clock.now = 0.1
        self.host.on_tick()
        self.assertEqual([(x, y) for _k, _e, x, y in self.server.calls],
                         [(60, 75), (60, 75)])

    def test_rejected_press_is_retried(self):
        self.server.fail_first = 2
        self._click(now=0)
        self.host.on_tick()                    # rejected
        self.clock.now = 0.02
        self.host.on_tick()                    # rejected
        self.clock.now = 0.04
        self.host.on_tick()                    # accepted press
        self.assertEqual([c[0] for c in self.server.calls], ["fail", "fail", "ok"])

    def test_click_fails_when_the_stream_never_queues(self):
        self.server.fail_first = 10_000
        self._click(now=0)
        self.host.on_tick()
        self.clock.now = 2.0
        self.host.on_tick()                    # past retry_seconds
        self.assertIsNone(self.host._current)
        self.assertEqual(self.host.stats["clicks_failed"], 1)
        self.drain_acks(now=2.0)
        self.assertFalse(self.state.click.last_click["queued"])
        self.assertEqual(self.state.click.last_click["error"], "not_queued")

    def test_stream_reconnect_restarts_the_click(self):
        self._click(now=0)
        self.host.on_tick()                    # press on generation 1
        self.server.generation = 2             # guest reconnected
        self.clock.now = 0.10
        self.host.on_tick()                    # detect: schedule a fresh press
        self.clock.now = 0.12
        self.host.on_tick()                    # press again on generation 2
        self.assertEqual([c[1] for c in self.server.calls], [1, 1])
        self.clock.now = 0.20
        self.host.on_tick()                    # release pairs on generation 2
        self.assertEqual([c[1] for c in self.server.calls], [1, 1, 2])

    def test_tile_button_focuses_then_queues_the_real_launcher(self):
        self.state.press("NAV", now=0)
        self.host.on_tick()                    # focus op
        self.assertEqual(self.server.focus, "nav")
        self.assertIn("tile nav", read(self.run_dir / "extra.cmd"))
        self.drain_acks()
        self.assertEqual(self.server.focus, "nav")

    def test_heartbeat_reports_attachment(self):
        heartbeat = json.loads((self.run_dir / "home-bar/viewer.json").read_text())
        self.assertEqual(heartbeat["pid"], os.getpid())
        self.assertEqual(heartbeat["streams"], ["hmi", "media", "nav"])
        status, attached = self.state.viewer_status()
        self.assertTrue(attached)
        self.assertIn("attached", status)

    def test_viewer_status_without_heartbeat(self):
        empty = self.run_dir / "empty"
        empty.mkdir()
        state = hb.BarState(empty, token="abc123")
        status, attached = state.viewer_status()
        self.assertFalse(attached)
        self.assertIn("not attached", status)

    def test_no_ack_from_viewer_is_reported_and_retried(self):
        # No HomeBarHost ticking: the click times out, is re-sent (new seq) and
        # finally reported as not delivered instead of silently succeeding.
        self._click(now=0)
        for now in (2.5, 5.5):
            self.state.tick(now)
        controls = [json.loads(line) for line in
                    read(self.run_dir / "home-bar/control.jsonl").splitlines()]
        self.assertEqual(len(controls), 3)
        self.assertEqual({row["op"] for row in controls}, {"click"})
        seqs = [row["seq"] for row in controls]
        self.assertEqual(len(set(seqs)), 3)
        self.state.tick(8.5)
        self.assertEqual(self.state.click.last_click["error"], "viewer_did_not_ack")

    def test_unknown_control_op_is_ignored(self):
        with (self.run_dir / "home-bar/control.jsonl").open("a") as handle:
            handle.write('{"op": "explode"}\n')
            handle.write("not json\n")
        self.host.on_tick()
        self.assertIsNone(self.host._current)


class DiscoveryTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def lane(self, name, *, age_s=0.0, console=True, extra=True, sock=False):
        path = self.root / name
        path.mkdir()
        stamp = time.time() - age_s
        if console:
            (path / "console.log").write_text("console\n")
            os.utime(path / "console.log", (stamp, stamp))
        if extra:
            (path / "extra.cmd").write_text("")
        if sock:
            (path / "qmp.sock").write_text("")
        return path

    def test_picks_the_newest_live_lane(self):
        old = self.lane("nac-visible-old", age_s=1000)
        new = self.lane("nac-visible-new", age_s=1)
        self.lane("unrelated", age_s=0)
        self.assertEqual(hb.discover_run_dir(roots=[self.root]), new)
        self.assertNotEqual(hb.discover_run_dir(roots=[self.root]), old)

    def test_ignores_directories_without_lane_files(self):
        (self.root / "nac-visible-empty").mkdir()
        self.assertIsNone(hb.discover_run_dir(roots=[self.root]))

    def test_live_beats_newer_dead(self):
        live = self.lane("nac-visible-live", age_s=100)   # within stale window
        dead = self.lane("nac-logs-dead", age_s=5000)
        chosen = hb.discover_run_dir(roots=[self.root], stale_seconds=600)
        self.assertEqual(chosen, live)
        self.assertNotEqual(chosen, dead)
        # Without any live lane the newest dead one is still offered (and the
        # window shows the stale console instead of silently picking nothing).
        self.assertEqual(hb.discover_run_dir(roots=[self.root], stale_seconds=10), dead)

    def test_qmp_socket_marks_a_lane_live(self):
        path = self.lane("nac-visible-sock", age_s=5000, sock=True)
        self.assertTrue(hb.lane_is_live(path, stale_seconds=10))
        self.assertEqual(hb.discover_run_dir(roots=[self.root], stale_seconds=10), path)


class StatusTextTest(unittest.TestCase):
    def test_ac_status_names_the_missing_dependency(self):
        with tempfile.TemporaryDirectory() as td:
            state = hb.BarState(Path(td), token="abc123")
            self.assertIn("not probed", state.ac_status())
            state.tick(0, console_lines=[
                "NAC_HOME_BAR_AC_STATUS owner=no bus=com.ovip.hmi.ClimateHMIService"])
            self.assertIn("unavailable", state.ac_status())
            self.assertIn("ClimateHMIService", state.ac_status())
            # The module states the no-drawing contract in its docstring.
            self.assertIn("never draws into the emulated 1920x720 frame",
                          read(ROOT / "tools/home_bar.py"))

    def test_ac_probe_waits_for_the_lane_boot_marker(self):
        with tempfile.TemporaryDirectory() as td:
            run_dir = Path(td)
            state = hb.BarState(run_dir, token="abc123")
            state.tick(0, console_lines=["early boot"], ack_lines=[])
            self.assertFalse((run_dir / "extra.cmd").exists())
            state.tick(1, console_lines=[hb.BOOT_READY_MARKER], ack_lines=[])
            self.assertIn("climate-status", read(run_dir / "extra.cmd"))
            state.tick(2, console_lines=[hb.BOOT_READY_MARKER], ack_lines=[])
            self.assertEqual(state.guest.depth(), 1)   # still one probe in flight

    def test_status_lines_are_plain_text(self):
        with tempfile.TemporaryDirectory() as td:
            state = hb.BarState(Path(td), token="abc123")
            lines = state.status_lines()
            self.assertEqual(len(lines), 5)
            self.assertTrue(all(isinstance(line, str) for line in lines))
            self.assertTrue(any("lane:" in line for line in lines))

    def test_parse_args(self):
        args = hb.parse_args(["--run-dir", "/tmp/x", "--no-gui",
                              "--press", "HOME,AC", "--seconds", "1"])
        self.assertEqual(str(args.run_dir), "/tmp/x")
        self.assertTrue(args.no_gui)
        self.assertEqual(args.press, "HOME,AC")


class GuestAgentTest(unittest.TestCase):
    """Run the guest agent for real with a fake dbus-send on PATH."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.bin = self.base / "bin"
        self.bin.mkdir()
        self.dbus_log = self.base / "dbus.log"
        self.fake = self.bin / "dbus-send"
        self.fake.write_text(
            "#!/bin/sh\n"
            "echo \"$@\" >> \"$DBUS_LOG\"\n"
            "case \"$*\" in\n"
            "  *NameHasOwner*) echo \"boolean ${OWNED:-false}\" ;;\n"
            "  *) echo \"method return\\n   string reply\" ;;\n"
            "esac\n")
        self.fake.chmod(0o755)
        self.launcher = self.base / "nac-tile-apps.sh"
        self.launcher.write_text("#!/bin/sh\necho \"FAKE_LAUNCH $@\"\n")
        self.launcher.chmod(0o755)

    def tearDown(self):
        self.tmp.cleanup()

    def run_agent(self, *args, env_extra=None):
        env = dict(os.environ, PATH="%s:/bin:/usr/bin:/sbin:/usr/sbin" % self.bin,
                   DBUS_LOG=str(self.dbus_log),
                   NAC_HOME_BAR_TILE_APPS=str(self.launcher))
        env.update(env_extra or {})
        return subprocess.run(["sh", str(GUEST_AGENT), *args], env=env,
                              capture_output=True, text=True, timeout=30)

    def test_unknown_tile_is_refused(self):
        result = self.run_agent("tile", "climate")
        self.assertEqual(result.returncode, 2)
        self.assertIn("NAC_HOME_BAR_TILE_UNKNOWN tile=climate", result.stdout)

    def test_tile_delegates_to_the_real_launcher(self):
        result = self.run_agent("tile", "media")
        self.assertEqual(result.returncode, 0)
        self.assertIn("NAC_HOME_BAR_TILE tile=media", result.stdout)
        self.assertIn("FAKE_LAUNCH start media", result.stdout)

    def test_home_runs_the_stock_command_injector(self):
        injector = self.base / "nac-home-cmd.sh"
        injector.write_text("#!/bin/sh\necho 'NAC_TILE_HOME_CMD sent=1 "
                            "command=32 client=HMIInternalApplication reply=ok'\n")
        injector.chmod(0o755)
        result = self.run_agent("home", env_extra={"NAC_HOME_BAR_HOME_CMD": str(injector)})
        self.assertEqual(result.returncode, 0)
        self.assertIn("NAC_HOME_BAR_HOME exec=" + str(injector), result.stdout)
        self.assertIn("NAC_TILE_HOME_CMD sent=1", result.stdout)

    def test_home_reports_a_missing_injector(self):
        result = self.run_agent("home", env_extra={
            "NAC_HOME_BAR_HOME_CMD": str(self.base / "absent.sh")})
        self.assertEqual(result.returncode, 1)
        self.assertIn("NAC_HOME_BAR_HOME_MISSING", result.stdout)

    def test_ac_unavailable_without_a_service_owner(self):
        result = self.run_agent("climate", env_extra={"OWNED": "false"})
        self.assertEqual(result.returncode, 1)
        self.assertIn("NAC_HOME_BAR_AC_UNAVAILABLE", result.stdout)
        self.assertIn("com.ovip.hmi.ClimateHMIService", result.stdout)
        self.assertIn("reason=no_service_owner", result.stdout)
        self.assertNotIn("NAC_HOME_BAR_AC_SHOW_END", result.stdout)

    def test_ac_drives_the_exact_shipped_show_call(self):
        result = self.run_agent("climate", env_extra={"OWNED": "true"})
        self.assertEqual(result.returncode, 0)
        self.assertIn("NAC_HOME_BAR_AC_SHOW_BEGIN", result.stdout)
        self.assertIn("NAC_HOME_BAR_AC_SHOW_END", result.stdout)
        calls = self.dbus_log.read_text()
        self.assertIn("--dest=com.ovip.hmi.ClimateHMIService", calls)
        self.assertIn("/OClimateHMIService", calls)
        self.assertIn("com.ovip.hmi.ClimateHMIService.sltShowClimateScreen", calls)
        self.assertIn("int32:0", calls)

    def test_climate_status_probe_is_read_only(self):
        result = self.run_agent("climate-status", env_extra={"OWNED": "false"})
        self.assertEqual(result.returncode, 0)
        self.assertIn("NAC_HOME_BAR_AC_STATUS owner=no", result.stdout)
        self.assertNotIn("sltShowClimateScreen", result.stdout)
        self.assertNotIn("sltShowClimateScreen", self.dbus_log.read_text())

    def test_agent_is_posix_sh_and_packs_into_the_guest_payload(self):
        text = read(GUEST_AGENT)
        self.assertTrue(text.startswith("#!/bin/sh"))
        self.assertNotIn("local ", text)
        self.assertNotIn("[[", text)
        self.assertNotIn("function ", text)
        # prepare_rt.py packs every file under emulator-rt/guest/ into /nac,
        # and enter-guest-rt.sh exposes it at /tmp/nac inside the rootfs.
        self.assertTrue(GUEST_AGENT.is_file())
        self.assertEqual(GUEST_AGENT.parent.name, "guest")


class ViewerHookTest(unittest.TestCase):
    """The viewer loops must expose the on_tick hook the host needs."""

    def test_all_three_viewer_loops_accept_on_tick(self):
        import inspect
        import headless_witness
        import rt_viewer
        import rt_viewer_mac
        loops = (rt_viewer.run_viewer,
                 rt_viewer_mac.run_native_viewer,
                 headless_witness.run_headless_viewer)
        for loop in loops:
            params = inspect.signature(loop).parameters
            self.assertIn("on_tick", params, loop)
            self.assertIsNone(params["on_tick"].default, loop)

    def test_launcher_wires_the_host_and_closes_it(self):
        source = read(ROOT / "tools/run_visible_emu.py")
        self.assertIn("from home_bar import HomeBarHost", source)
        self.assertIn("on_tick", source)
        self.assertIn("host.close()", source)


if __name__ == "__main__":
    unittest.main()
