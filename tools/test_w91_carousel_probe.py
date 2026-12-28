#!/usr/bin/env python3
"""Unit tests for tools/w91_carousel_probe.py helpers."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w91_carousel_probe as probe
import native_home_trace as home_trace


class TileModeTests(unittest.TestCase):
    def test_settings_seed_requires_actual_readback_in_shipped_namespace(self):
        app = "ovip-sys-hmi-settings"
        log = (
            f"NAC_PCL_SEED_INIT app={app} rc=0\r\n"
            "NAC_PCL_SEED_READ key=ERG_OVIP_PROFILE_NAME_1 len=4 hex=44656d6f\r\n"
            "NAC_PCL_SEED_READ key=ERG_OVIP_PROFILE_NAME_2 len=9 hex=50726f66696c652032\r\n"
            "NAC_PCL_SEED_READ key=ERG_OVIP_PROFILE_NAME_3 len=9 hex=50726f66696c652033\r\n"
            f"NAC_PCL_SEED_DONE app={app} ok=3 fail=0\r\n"
        )
        self.assertTrue(probe.settings_seed_readback(log))
        for bad in (log.replace(app, app + "-app"),
                    log.replace("44656d6f", "ffffffff"),
                    log.replace("len=4", "len=5"),
                    log.replace("rc=0", "rc=-1"),
                    log.replace("fail=0", "fail=1"),
                    log.replace("NAC_PCL_SEED_READ", "NAC_PCL_SEED_READ_FAIL")):
            self.assertFalse(probe.settings_seed_readback(bad))

    def test_combined_requires_both_app_frames_and_three_counted_homes(self):
        steps = [
            {"name": "after_tile_foreground", "tap_label": "settings_gear", "settle_kind": "app"},
            {"name": "tile_climate", "tap_label": "climate", "settle_kind": "app"},
        ]
        for seq, name in enumerate(
                ("after_home_1", "after_home_return", "home_after_climate"), 1):
            steps.append({"name": name, "seq": seq, "six_tiles_heuristic": True,
                          "trace": {"observed_home_sequences": [seq],
                                    "filter_accepted": True, "carousel_show_calls": 1,
                                    "carousel_return_paths": 1}})
        log = ("NAC_FULLOS_REPORT_DONE\n"
               "Exception: Occurred for PID 3 (/x/HMIInternalApplication-platformwayland)\n"
               "NAC_GAL2D_BLIT status=ok\n")
        crashes = probe.hmi_crash_accounting(log)
        verdict = probe.combined_witness(steps, log, crashes)
        self.assertTrue(verdict["round_trips_observed"])
        self.assertTrue(verdict["gal2d_blit_completed"])
        self.assertEqual(verdict["hmi_exception_count"], 1)
        self.assertFalse(verdict["settings_seed_readback"])
        steps[1]["settle_kind"] = "stable_ui"
        self.assertFalse(probe.combined_witness(steps, log, crashes)["round_trips_observed"])
        steps[1]["settle_kind"] = "app"
        steps[-1]["trace"]["observed_home_sequences"] = [2]
        self.assertFalse(probe.combined_witness(steps, log, crashes)["round_trips_observed"])

    def test_ac_label_diff_excludes_nearby_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            before, after = Path(tmp) / "before.png", Path(tmp) / "after.png"
            frame = Image.new("RGB", (1920, 720))
            frame.save(before)
            frame.putpixel((800, 630), (255, 255, 255))
            frame.save(after)
            self.assertEqual(probe.diff_pixels(before, after, probe.AC_LABEL_BOX), 0)
            frame.putpixel((800, 675), (0, 0, 1))
            frame.save(after)
            self.assertEqual(probe.diff_pixels(before, after, probe.AC_LABEL_BOX), 1)


    def test_combined_requires_apps_and_visible_controls(self):
        env = {"NAC_PROBE_COMBINED": "1"}
        self.assertEqual(probe.tile_mode(env, True, 0), "combined")
        self.assertEqual(probe.tile_mode(env, False, 0), "notification")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "regions.png"
            _make_loading(path)
            self.assertFalse(probe.climate_controls_visible(path))
            im = Image.new("L", (1920, 720))
            draw = ImageDraw.Draw(im)
            for x in (480, 800, 1320):
                draw.rectangle((x, 658, x+10, 680), fill=230)
            im.save(path)
            self.assertFalse(probe.climate_controls_visible(path))
            draw.rectangle((930, 290, 990, 308), fill=110)
            im.save(path)
            self.assertTrue(probe.climate_controls_visible(path))

    def test_settings_first_and_ac_guard(self):
        env = {"NAC_PROBE_COMBINED": "settings-first"}
        self.assertEqual(probe.tile_mode(env, True, 0), "settings-first")
        result = {"steps": []}
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(probe, "tap_point") as tap:
            path = Path(tmp) / "blank.png"
            _make_blank(path)
            probe.probe_ac(None, path, Path(tmp), result, 0)
            tap.assert_not_called()
            self.assertFalse(result["steps"][0]["controls_visible"])

    def test_isolated_targets_preserve_defaults(self):
        self.assertEqual(probe.tile_mode({}, False, 0), "notification")
        self.assertEqual(probe.tile_mode({}, False, 120), "climate")
        self.assertEqual(probe.tile_mode({}, True, 120), "full")
        self.assertEqual(probe.tile_mode({"NAC_PROBE_SETTINGS_ONLY": "1"}, True, 0), "settings")
        self.assertEqual(probe.tile_mode({"NAC_PROBE_CLIMATE_FIRST": "1"}, True, 120), "climate")


def _make_blank(path: Path) -> Path:
    im = Image.new("RGB", (1920, 720), (0, 0, 0))
    im.save(path)
    return path


def _make_loading(path: Path) -> Path:
    im = Image.new("RGB", (1920, 720), (0, 0, 0))
    draw = ImageDraw.Draw(im)
    draw.rectangle((465, 65, 1455, 655), outline=(20, 120, 210), width=3)
    draw.rectangle((630, 85, 860, 120), fill=(40, 140, 220))
    im.save(path)
    return path


def _make_carousel(path: Path) -> Path:
    im = Image.new("RGB", (1920, 720), (0, 0, 0))
    draw = ImageDraw.Draw(im)
    for x in (565, 1355):
        for y in (120, 360, 600):
            draw.rectangle((x - 60, y - 40, x + 60, y + 40), fill=(220, 220, 220))
    im.save(path)
    return path


def _make_foreground(path: Path, accent=(60, 140, 200)) -> Path:
    im = Image.new("RGB", (1920, 720), (10, 20, 30))
    draw = ImageDraw.Draw(im)
    # Paint a rich foreground panel in the center without matching carousel 6-tile white boxes
    draw.rectangle((500, 160, 1420, 560), fill=accent)
    im.save(path)
    return path


def _make_drive_list(path: Path) -> Path:
    """Bright full-width list rows that light all six carousel crops."""
    im = Image.new("RGB", (1920, 720), (0, 0, 0))
    draw = ImageDraw.Draw(im)
    for y in (80, 200, 320, 440, 560):
        draw.rectangle((400, y, 1500, y + 28), fill=(220, 220, 220))
        draw.line((400, y + 40, 1500, y + 40), fill=(40, 90, 180), width=2)
    im.save(path)
    return path


def _executable(path: Path) -> Path:
    """A stand-in QEMU binary at path (never executed by these tests)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"#!/bin/sh\n")
    path.chmod(0o755)
    return path


def _sparse(path: Path, size: int) -> Path:
    """A fixture asset with the reviewed size but no allocated blocks."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as handle:
        handle.truncate(size)
    return path


class _FakeQmp:
    def __init__(self, frames: list[Path]):
        self._frames = frames
        self._idx = 0

    def screendump(self, ppm: Path) -> dict:
        src = self._frames[min(self._idx, len(self._frames) - 1)]
        self._idx += 1
        with Image.open(src) as im:
            im.save(ppm)
        return {"return": {}}


class TestW91CarouselProbe(unittest.TestCase):
    def test_is_foreground_frame_distinguishes_states(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            loading = _make_loading(d / "loading.png")
            blank = _make_blank(d / "blank.png")
            carousel = _make_carousel(d / "carousel.png")
            fg = _make_foreground(d / "fg.png")

            self.assertTrue(probe.has_six_carousel_tiles(carousel))
            self.assertFalse(probe.has_six_carousel_tiles(fg))
            drive = _make_drive_list(d / "drive.png")
            self.assertFalse(probe.has_six_carousel_tiles(drive))

            ok_loading, _ = probe.is_foreground_frame(loading, loading, carousel)
            self.assertFalse(ok_loading)

            ok_blank, _ = probe.is_foreground_frame(blank, loading, carousel)
            self.assertFalse(ok_blank)

            ok_carousel, _ = probe.is_foreground_frame(carousel, loading, carousel)
            self.assertFalse(ok_carousel)

            ok_fg, m = probe.is_foreground_frame(fg, loading, carousel)
            self.assertTrue(ok_fg)
            self.assertGreater(m["diff_vs_before"], 25000)
            self.assertGreater(m["diff_vs_carousel"], 20000)
            self.assertGreater(m["center_bright"], 15000)
            self.assertGreaterEqual(m["center_body_bright"],
                                    probe.MIN_CENTER_BODY_BRIGHT)

    def test_drive_tab_bar_is_not_a_finished_foreground(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            loading = _make_loading(d / "loading.png")
            carousel = _make_carousel(d / "carousel.png")
            tabs = d / "tabs.png"
            im = Image.new("RGB", (1920, 720), (0, 0, 0))
            draw = ImageDraw.Draw(im)
            draw.rectangle((520, 620, 1400, 650), fill=(220, 220, 220))
            im.save(tabs)
            ok, metrics = probe.is_foreground_frame(tabs, loading, carousel)
            self.assertFalse(ok)
            self.assertGreater(metrics["center_bright"], 0)
            self.assertLess(metrics["center_body_bright"],
                            probe.MIN_CENTER_BODY_BRIGHT)

    def test_frame_state_counts_only_above_threshold_pixels(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            blank = _make_blank(d / "blank.png")
            carousel = _make_carousel(d / "carousel.png")
            fg = _make_foreground(d / "fg.png")
            dim = Image.new("RGB", (1920, 720), (10, 10, 10))
            dim.save(d / "dim.png")
            self.assertEqual(probe.frame_state(blank),
                             {"center_bright": 0, "six_tiles": False, "loading_panel": False})
            # Non-black pixels below the threshold still count as zero: the
            # metric is thresholded, not an all-black proof.
            self.assertEqual(probe.frame_state(d / "dim.png")["center_bright"], 0)
            self.assertTrue(probe.frame_state(carousel)["six_tiles"])
            self.assertGreater(probe.frame_state(fg)["center_bright"], 15000)

    def test_centre_threshold_state_describes_frames_only(self):
        self.assertEqual(probe.centre_threshold_state({"center_bright": 0}, {"center_bright": 0}),
                         "below-threshold-both")
        self.assertEqual(probe.centre_threshold_state({"center_bright": 33493}, {"center_bright": 0}),
                         "below-threshold-after")
        self.assertEqual(probe.centre_threshold_state({"center_bright": 0}, {"center_bright": 22826}),
                         "above-threshold-after")
        # Missing metrics are unknown, not a zero.
        self.assertEqual(probe.centre_threshold_state({}, {"center_bright": 0}), "unknown")
        self.assertEqual(probe.centre_threshold_state({"center_bright": 0}, {}), "unknown")
        self.assertEqual(probe.centre_threshold_state({"center_bright": None}, {"center_bright": 0}),
                         "unknown")

    def test_poll_for_carousel_succeeds(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            blank = _make_blank(d / "blank.png")
            carousel = _make_carousel(d / "carousel.png")
            qmp = _FakeQmp([blank, carousel])
            ok, _ = probe.poll_for_carousel(qmp, d / "out.png", timeout_s=2.0, interval_s=0.01)
            self.assertTrue(ok)

    def test_poll_for_foreground_waits_for_settled_frame(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            loading = _make_loading(d / "loading.png")
            carousel = _make_carousel(d / "carousel.png")
            fg = _make_foreground(d / "fg.png")
            qmp = _FakeQmp([loading, fg, fg])
            # diff_pixels/center_bright_pixels walk 1.38M pixels in Python, so
            # each fake poll costs ~1.5 s on a loaded host. The budget only
            # bounds a hung poll; it is not a timing assertion.
            info = probe.poll_for_foreground(
                qmp,
                d / "fg-out.png",
                loading,
                carousel,
                timeout_s=30.0,
                interval_s=0.01,
            )
            self.assertTrue(info["settled"])
            self.assertEqual(info["settle_kind"], "app")
            self.assertEqual(info["diff_vs_prev"], 0)
            self.assertTrue((d / "fg-out.png").exists())

    def test_poll_for_foreground_settles_on_stable_dim_ui(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            blank = _make_blank(d / "blank.png")
            carousel = _make_carousel(d / "carousel.png")
            # The stock module-loading panel is a real response but sits below
            # the strict foreground brightness/difference thresholds.
            dim = _make_loading(d / "dim.png")
            qmp = _FakeQmp([dim, dim])
            info = probe.poll_for_foreground(
                qmp,
                d / "dim-out.png",
                blank,
                carousel,
                timeout_s=30.0,
                interval_s=0.01,
            )
            self.assertTrue(info["settled"])
            self.assertEqual(info["settle_kind"], "stable_ui")
            self.assertEqual(info["diff_vs_prev"], 0)

    def test_black_center_is_not_settled_ui(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            loading = _make_loading(d / "loading.png")
            carousel = _make_carousel(d / "carousel.png")
            black = _make_blank(d / "black.png")
            with mock.patch.object(probe.time, "monotonic",
                                   side_effect=[0, 1, 1, 2, 2]):
                info = probe.poll_for_foreground(
                    _FakeQmp([black, black]), d / "out.png", loading, carousel,
                    timeout_s=2, interval_s=0,
                )
            self.assertEqual(len(info["timeline"]), 2)
            self.assertFalse(info["settled"])
            self.assertIsNone(info["settle_kind"])
            self.assertEqual(info["center_bright"], 0)

    def test_bright_module_panel_never_settles_even_with_changed_sidebars(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            before = _make_blank(d / "before.png")
            carousel = _make_carousel(d / "carousel.png")
            panel = _make_loading(d / "panel.png")
            with Image.open(panel) as im:
                draw = ImageDraw.Draw(im)
                draw.line((465, 153, 1454, 153), fill=(4, 142, 229), width=2)
                draw.rectangle((0, 90, 300, 620), fill=(0, 40, 70))
                im.save(panel)
            for tile in ("settings", "climate"):
                with self.subTest(tile=tile), mock.patch.object(
                    probe.time, "monotonic", side_effect=[0, 1, 1, 2, 2]
                ):
                    info = probe.poll_for_foreground(
                        _FakeQmp([panel, panel]), d / f"{tile}.png", before,
                        carousel, timeout_s=2, interval_s=0,
                        wait_past_stable_ui=tile == "climate",
                    )
                    self.assertGreater(info["center_bright"], 15000)
                    self.assertGreater(info["diff_vs_before"], 25000)
                    self.assertGreater(info["diff_vs_carousel"], 20000)
                    self.assertFalse(info["six_tiles"])
                    self.assertTrue(info["loading_panel"])
                    self.assertFalse(info["settled"])
                    self.assertIsNone(info["settle_kind"])

    def test_long_poll_continues_past_stable_loading_to_foreground(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            blank = _make_blank(d / "blank.png")
            carousel = _make_carousel(d / "carousel.png")
            loading = _make_loading(d / "loading.png")
            app = _make_foreground(d / "app.png")
            info = probe.poll_for_foreground(
                _FakeQmp([loading, loading, app, app]),
                d / "out.png", blank, carousel,
                timeout_s=30.0, interval_s=0.01, wait_past_stable_ui=True,
            )
            self.assertEqual(info["settle_kind"], "app")
            self.assertEqual(info["poll"], 4)

    def test_count_trace_events(self):
        with tempfile.TemporaryDirectory() as td:
            trace = Path(td) / "home-trace.local"
            prefix = (
                "carousel event=show_call homes=1 cpu=1\n"
                "filter seq=1 accepted=0\n"
                "begin seq=12 fd=21\n"
            )
            trace.write_text(prefix + (
                "home seq=12 pid=10 tid=10 fd=21 count=5\n"
                "filter seq=12 accepted=1\n"
                "carousel event=show_call homes=2 cpu=0\n"
                "carousel event=return_path homes=2 cpu=0\n"
            ))
            events = probe.count_trace_events(trace, len(prefix.encode()))
            self.assertEqual(events["observed_home_sequences"], [12])
            self.assertTrue(events["filter_accepted"])
            self.assertEqual(events["carousel_show_calls"], 1)
            self.assertEqual(events["carousel_return_paths"], 1)

    def test_no_filter_verdict_without_one_observed_home_in_window(self):
        with tempfile.TemporaryDirectory() as td:
            trace = Path(td) / "home-trace.local"
            trace.write_text("filter seq=1 accepted=0\n")
            self.assertIsNone(probe.count_trace_events(trace, 0)["filter_accepted"])

    def test_hmi_crash_accounting_captures_post_report_markers(self):
        text = "\n".join([
            "[    3.233683] imx_mmdc_probe: failed to enable automatic power saving",
            "[  297.788299] Exception: Occurred for PID 2827 (/usr/bin/AudioManager-c/usr/lib/libpluginController.so-r/usr/lib/audiomanager/routing-l/usr/lib/audiomanager/command)",
            "Exception: Occurred for PID 2827 (/usr/bin/AudioManager-c/usr/lib/libpluginController.so-r/usr/lib/audiomanager/routing-l/usr/lib/audiomanager/command)",
            "[  299.791895] Exception: Starting wd_trigger@2827.service for PID: 2827",
            "NAC_FULLOS_HMIAFKW_PIDS master=2822 hmi=4306",
            "NAC_FULLOS_REPORT_SPAN begin=617.19 end=754.10 mode=shim journal_budget=4s crash_budget=2s",
            "NAC_FULLOS_REPORT_DONE",
            "Time has been changed\rNAC_VUC_HOME_TRIGGER seq=3 rtp_seq=3 ch=5 frame=0501240501",
            "[  835.029625] Exception: Occurred for PID 4306 (/usr/bin/ovip/HMIInternalApplication/HMIInternalApplication-platformwayland)",
            "Exception: Occurred for PID 4306 (/usr/bin/ovip/HMIInternalApplication/HMIInternalApplication-platformwayland)",
            "1(systemd)---4306(HMIInternalAppl)",
            "[  835.401650] Exception: Starting wd_trigger@4306.service for PID: 4306",
            "qemu-system-arm: terminating on signal 15 from pid 760695 (python3)",
        ]) + "\n"
        acct = probe.hmi_crash_accounting(text)
        self.assertEqual(acct["scope"], "console_through_end_of_run")
        self.assertTrue(acct["report_done_found"])
        self.assertEqual(acct["report_done_line"], 7)
        # The duplicate unprefixed echo is one occurrence; non-HMI crashes and
        # the systemd process-chain line are not HMI markers.
        self.assertEqual([m["kind"] for m in acct["markers"]],
                         ["occurred", "wd_trigger"])
        self.assertEqual(acct["markers"][0]["line"], 9)
        self.assertEqual(acct["markers"][0]["pid"], 4306)
        self.assertEqual(
            acct["markers"][0]["command"],
            "/usr/bin/ovip/HMIInternalApplication/HMIInternalApplication-platformwayland")
        self.assertTrue(acct["markers"][0]["after_report_done"])
        self.assertEqual(acct["markers"][1]["line"], 12)
        self.assertEqual(acct["markers"][1]["pid"], 4306)
        self.assertEqual(acct["markers"][1]["service"], "wd_trigger@4306.service")
        self.assertTrue(acct["markers"][1]["after_report_done"])
        self.assertEqual(acct["post_report_markers"], acct["markers"])
        self.assertTrue(acct["post_report_hmi_exception_observed"])
        self.assertTrue(acct["post_report_hmi_wd_trigger_observed"])
        self.assertEqual(acct["pid_continuity"], "unmeasured")

    def test_hmi_crash_accounting_separates_pre_and_post_report(self):
        text = "\n".join([
            "NAC_FULLOS_HMIAFKW_PIDS master=2822 hmi=4306",
            "[  500.000000] Exception: Occurred for PID 4306 (/usr/bin/ovip/HMIInternalApplication/HMIInternalApplication-platformwayland)",
            "Exception: Occurred for PID 4306 (/usr/bin/ovip/HMIInternalApplication/HMIInternalApplication-platformwayland)",
            "1(systemd)---4306(HMIInternalAppl)",
            "[  500.372000] Exception: Starting wd_trigger@4306.service for PID: 4306",
            "NAC_FULLOS_REPORT_DONE",
            "[  800.000000] Exception: Occurred for PID 1523 (/usr/bin/DispMgrDaemon)",
            "Exception: Occurred for PID 1523 (/usr/bin/DispMgrDaemon)",
            "[  800.372000] Exception: Starting wd_trigger@1523.service for PID: 1523",
        ]) + "\n"
        acct = probe.hmi_crash_accounting(text)
        self.assertEqual(acct["report_done_line"], 6)
        self.assertEqual(len(acct["markers"]), 2)
        self.assertTrue(all(m["after_report_done"] is False
                            for m in acct["markers"]))
        self.assertEqual(acct["post_report_markers"], [])
        self.assertFalse(acct["post_report_hmi_exception_observed"])
        self.assertFalse(acct["post_report_hmi_wd_trigger_observed"])

    def test_hmi_crash_accounting_without_report_done_does_not_claim_post_report(self):
        text = "\n".join([
            "[  835.029625] Exception: Occurred for PID 4306 (/usr/bin/ovip/HMIInternalApplication/HMIInternalApplication-platformwayland)",
            "[  835.401650] Exception: Starting wd_trigger@4306.service for PID: 4306",
        ]) + "\n"
        acct = probe.hmi_crash_accounting(text)
        self.assertFalse(acct["report_done_found"])
        self.assertIsNone(acct["report_done_line"])
        self.assertEqual(len(acct["markers"]), 2)
        self.assertTrue(all(m["after_report_done"] is None
                            for m in acct["markers"]))
        self.assertEqual(acct["post_report_markers"], [])
        self.assertIsNone(acct["post_report_hmi_exception_observed"])
        self.assertIsNone(acct["post_report_hmi_wd_trigger_observed"])

    def test_registration_state_reports_numeric_prefix(self):
        with tempfile.TemporaryDirectory() as td:
            trace = Path(td) / "home-trace.local"
            trace.write_text(
                "carousel event=registration homes=0 cpu=0\n"
                "reg 1 1 request\n"
                "reg 2 1 deferred\n"
                "reg 3 2 request\n"
                "reg 4 2 deferred\n"
                "reg 5 0 available\n"
                "reg 6 1 replay\n"
                "reg 7 1 provider\n"
                "reg 8 1 outbound\n"
                "reg 9 2 replay\n"
                "reg 10 2 provider\n"
                "reg 11 2 outbound\n"
                "reg 12 0 home1\n"
            )
            state = probe.registration_state(trace)
            self.assertEqual(state["coverage"], "complete")
            self.assertEqual(state["request"], [1, 2])
            self.assertEqual(state["outbound"], [1, 2])
            self.assertEqual(state["broker"], [])
            self.assertEqual(state["appended"], [])

            self.assertEqual(probe.registration_state(Path(td) / "missing").get("coverage"),
                             "none")
            trace.write_text(trace.read_text() + "reg-gap\n")
            self.assertEqual(probe.registration_state(trace)["coverage"], "gap")

    def test_wait_for_registration_requires_both_rows_to_be_retained(self):
        with tempfile.TemporaryDirectory() as td:
            trace = Path(td) / "home-trace.local"
            trace.write_text(
                "reg 1 1 request\nreg 2 1 deferred\n"
                "reg 3 2 request\nreg 4 2 deferred\n"
                "reg 5 1 outbound\nreg 6 2 outbound\n"
            )
            def check_ready(expected):
                state = probe.wait_for_registration(trace, timeout_s=0)
                self.assertEqual(state["ready"], expected)
                self.assertIn("waited_s", state)

            check_ready(False)
            trace.write_text(trace.read_text() + "reg 7 1 appended\n")
            check_ready(False)
            trace.write_text(trace.read_text() + "reg 8 2 appended\n")
            check_ready(True)
            trace.write_text(trace.read_text() + "reg 9 2 removed\n")
            check_ready(False)
            trace.write_text(trace.read_text() + "reg 10 2 appended\nreg-gap\n")
            check_ready(False)

    def test_gate_slot_accepts_any_held_slot(self):
        self.assertEqual(probe.gate_slot({"NAC_QEMU_GATE_HELD": "1",
                                          "NAC_QEMU_SLOT": "2"}), "2")
        for env in ({}, {"NAC_QEMU_GATE_HELD": "1"},
                    {"NAC_QEMU_GATE_HELD": "1", "NAC_QEMU_SLOT": "x"},
                    {"NAC_QEMU_GATE_HELD": "1", "NAC_QEMU_SLOT": "0"},
                    {"NAC_QEMU_GATE_HELD": "0", "NAC_QEMU_SLOT": "1"}):
            with self.subTest(env=env):
                with self.assertRaises(SystemExit):
                    probe.gate_slot(env)

    def test_cocoa_uses_interactive_launcher(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            launcher = d / "run-native-qemu.sh"
            launcher.touch()
            self.assertEqual(probe.launcher_command(d, cocoa=True), ["sh", str(launcher)])
            env = probe.build_probe_env({"NAC_PROBE_COCOA": "1"}, d/"mon", d/"trace",
                                        d/"trig", d/"persist", assets=d, qemu=d/"qemu")
            self.assertEqual(env["NAC_NATIVE_DISPLAY"], "cocoa")
            self.assertNotIn("NAC_NATIVE_VUC_SYNC", env)
            self.assertNotIn("NAC_STOCK_AUDIO_NULL", env)
            self.assertEqual(env["NAC_STOCK_HMI_APPS"], "1")

    def test_build_probe_env_sets_unified_flags_and_qemu(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            home = d / "home"
            qemu = _executable(home / probe.QEMU_INSTALLS[1])
            assets = d / "assets"
            env = probe.build_probe_env(
                {"HOME": str(home)}, d / "mon", d / "trace", d / "trig", d / "persist",
                assets=assets, qemu=qemu)
            self.assertEqual(env["NAC_HOME_TRACE_CAROUSEL_ROUND_TRIPS"], "1")
            self.assertEqual(env["NAC_VUC_QEMU"], str(qemu))
            self.assertEqual(env["NAC_QEMU"], str(qemu))
            self.assertEqual(env["NAC_ASSETS"], str(assets))
            for k, v in probe.UNIFIED_7OVERLAY_ENV.items():
                self.assertEqual(env[k], v)
            self.assertEqual(env["NAC_STOCK_VUC_AUDIO_OFFLINE"], "1")
            self.assertEqual(env["NAC_VUC_HOME_TRIGGER_PATH"], str(d / "trig"))
            self.assertEqual(env["NAC_VUC_PERSIST_DIR"], str(d / "persist"))
            self.assertNotIn("NAC_STOCK_HMI_APPS", env)
            self.assertNotIn("NAC_STOCK_GAL2D_WITNESS", env)

    def test_build_probe_env_enables_gal2d_marker_for_combined_modes(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            for mode in ("1", "settings-first"):
                with self.subTest(mode=mode):
                    env = probe.build_probe_env(
                        {"NAC_PROBE_COMBINED": mode},
                        d / "mon", d / "trace", d / "trig", d / "persist",
                        assets=d, qemu=d / "qemu")
                    self.assertEqual(env["NAC_STOCK_GAL2D_WITNESS"], "1")

    def test_build_probe_env_defaults_to_the_installed_unified_qemu(self):
        # The unified seven-patch build carries qemu-vuc-sync.patch, so the
        # ordinary install resolves when the dedicated VUC destination is absent.
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            home = d / "home"
            qemu = _executable(home / probe.QEMU_INSTALLS[1])
            env = probe.build_probe_env({"HOME": str(home)}, d / "mon",
                                        d / "trace", d / "trig", d / "persist")
            self.assertEqual(env["NAC_VUC_QEMU"], str(qemu))
            self.assertEqual(env["NAC_QEMU"], str(qemu))

    def test_build_probe_env_keeps_an_explicit_qemu_override(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            home = d / "home"
            _executable(home / probe.QEMU_INSTALLS[1])
            explicit = _executable(d / "custom/qemu-system-arm")
            env = probe.build_probe_env(
                {"HOME": str(home), "NAC_VUC_QEMU": str(explicit),
                 "NAC_ASSETS": str(d / "tree")},
                d / "mon", d / "trace", d / "trig", d / "persist")
            self.assertEqual(env["NAC_VUC_QEMU"], str(explicit))
            self.assertEqual(env["NAC_ASSETS"], str(d / "tree"))

    def test_build_probe_env_rejects_a_stale_qemu_override(self):
        # The old /tmp default was silently used even when it was a stale build;
        # an explicit path is honoured or rejected, never replaced.
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            home = d / "home"
            _executable(home / probe.QEMU_INSTALLS[1])
            stale = d / "w91-qemu-vuc-key/bin/qemu-system-arm"
            with self.assertRaises(SystemExit) as caught:
                probe.build_probe_env(
                    {"HOME": str(home), "NAC_VUC_QEMU": str(stale)},
                    d / "mon", d / "trace", d / "trig", d / "persist")
            message = str(caught.exception)
            self.assertIn(str(stale), message)
            self.assertIn("NAC_VUC_QEMU", message)
            self.assertNotIn(str(home / probe.QEMU_INSTALLS[1]), message)

    def test_prestart_continues_past_an_unfinished_unit(self):
        """One stuck unit must not cancel the rest of the HMI app queue.

        The 2026-12-18 headed boot (/tmp/nac-headed-best.log:1773) had Climate
        stuck in ``activating``; the old ``break`` here left Settings, Drive,
        Internet, Phone and Media unstarted and the user saw only sidebars.

        The queue is now filled up front (every unit gets ``--no-block start``
        before anything is awaited) and readiness is observed against one
        shared deadline, so a stuck unit costs the queue at most that budget.
        """
        repo = Path(__file__).resolve().parents[1]
        broker = (repo / "emulator-rt/guest/stock-overlay/broker.sh").read_text()
        start = broker.index("queue_budget=")
        defer_at = broker.index('echo "NAC_STOCK_HMI_DEFER')
        done_at = broker.index("\n        done", defer_at) + len("\n        done")
        queue = broker[start:done_at]
        setup = """
            DEST=master IDEST=internal
            hmi_app_specs='climate:climate_bus media:media_bus'
            refresh_bus_names() { :; }
            clear_bus_names() { :; }
            owned() { test "$1" = master || test "$1" = internal; }
            stock_hmi_responsive() { return 0; }
            sleep() { :; }
            systemctl() {
                if test "$1" = is-active; then
                    case " $started " in
                        *" $2 "*) echo "$result" ;;
                        *) echo inactive ;;
                    esac
                else
                    started="$started $3"
                    echo "start $3"
                fi
            }
        """
        for result, expected in (("activating", ["start climate", "start media"]),
                                 ("active", ["start climate", "start media"])):
            output = subprocess.check_output(
                ["sh", "-c", setup + f"result={result}\n" + queue], text=True)
            lines = output.splitlines()
            starts = [x for x in lines if x.startswith("start ")]
            self.assertEqual(starts, expected, output)
            # Every unit is handed to systemd before the shared deadline pass
            # reports anything: no unit waits behind another one.
            drained = [x for x in lines if x.startswith("start ")]
            self.assertEqual(drained, expected, output)
            defer = [x for x in lines if x.startswith("NAC_STOCK_HMI_DEFER")]
            if result == "activating":
                self.assertTrue(defer, output)
                self.assertIn("after=climate", defer[0])
                self.assertIn("next=continue", defer[0])
                # ...and the queue still reported the next unit.
                self.assertIn("unit=media bus=media_bus", output)
            else:
                self.assertEqual(defer, [], output)
                self.assertIn("unit=media bus=media_bus state=active", output)

    def test_hmi_apps_opt_in_wiring(self):
        repo = Path(__file__).resolve().parent.parent
        build_py = (repo / "tools/build_gal_shim_overlay.py").read_text()
        broker_sh = (repo / "emulator-rt/guest/stock-overlay/broker.sh").read_text()
        launcher_sh = (repo / "run-native-qemu.sh").read_text()
        self.assertIn("'NAC_STOCK_HMI_APPS'", build_py)
        self.assertIn('NAC_STOCK_HMI_APPS:-0', broker_sh)
        for unit in (
            "ovip-sys-hmi-settings.service",
            "ovip-sys-veh-climate.service",
            "ovip-sys-media-app.service",
            "ovip-sys-veh-drive-app.service",
            "ovip-sys-conn-phone-app.service",
            "ovip-sys-conn-internet-app.service",
            "ovip-sys-conn-carplayapplication.service",
            "navapp.service",
        ):
            self.assertIn(unit, broker_sh)
        self.assertIn('NAC_STOCK_HMI_APPS:-0', launcher_sh)



class TestOfflinePrerequisites(unittest.TestCase):
    """Prerequisites resolve like run-native-qemu.sh and fail before any boot.

    The preflight on the owner host found the ordinary seven-patch QEMU install
    and the pinned header present and matching, the probe's stale
    /tmp/w91-qemu-vuc-key default stale, and ui-pixel-hd.tar.gz missing. The
    probe now resolves the launcher's defaults and names the prerequisite, the
    override and the checker instead of failing mid-boot.
    """

    def repo(self, d: Path) -> Path:
        root = d / 'repo'
        root.mkdir()
        (root / 'run-native-qemu.sh').write_text('#!/bin/sh\n')
        return root

    def home_with(self, d: Path, *installs: str) -> Path:
        home = d / 'home'
        for relative in installs:
            _executable(home / relative)
        return home

    def assets(self, d: Path, *, rootfs: bool = True, initrd: bool = True,
               whd: bool = True, whd_size: int | None = None) -> Path:
        assets = d / 'assets'
        if rootfs:
            _sparse(assets / probe.ROOTFS_IMAGE, probe.ROOTFS_MIN_BYTES)
        if initrd:
            _sparse(assets / probe.STOCK_INITRD, 1)
        if whd:
            _sparse(assets / probe.WHD_ARCHIVE,
                    probe.WHD_MIN_BYTES if whd_size is None else whd_size)
        return assets

    def test_resolve_assets_mirrors_the_launcher(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            home = d / 'home'
            worktree = d / 'worktree'
            self.assertEqual(probe.resolve_assets({'HOME': str(home)}, worktree),
                             home / 'Documents/peugeot')
            (worktree / 'firmware').mkdir(parents=True)
            self.assertEqual(probe.resolve_assets({'HOME': str(home)}, worktree),
                             worktree)
            tree = d / 'tree'
            tree.mkdir()
            self.assertEqual(
                probe.resolve_assets({'HOME': str(home), 'NAC_ASSETS': str(tree)},
                                     worktree), tree)

    def test_vuc_qemu_prefers_the_dedicated_build_then_the_unified_install(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            home = self.home_with(d, probe.QEMU_INSTALLS[1])
            self.assertEqual(probe.resolve_vuc_qemu({'HOME': str(home)}),
                             home / probe.QEMU_INSTALLS[1])
            _executable(home / probe.QEMU_INSTALLS[0])
            self.assertEqual(probe.resolve_vuc_qemu({'HOME': str(home)}),
                             home / probe.QEMU_INSTALLS[0])

    def test_vuc_qemu_skips_a_real_binary_without_nac_gal2d(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            home = d / 'home'
            stale = home / probe.QEMU_INSTALLS[0]
            unified = home / probe.QEMU_INSTALLS[1]
            stale.parent.mkdir(parents=True)
            unified.parent.mkdir(parents=True)
            stale.write_bytes(b'\0' * probe.QEMU_STUB_MAX_BYTES)
            stale.chmod(0o755)
            unified.write_bytes(b'nac-gal2d' + b'\0' * probe.QEMU_STUB_MAX_BYTES)
            unified.chmod(0o755)
            self.assertEqual(probe.resolve_vuc_qemu({'HOME': str(home)}), unified)
            with self.assertRaises(SystemExit) as caught:
                probe.resolve_vuc_qemu({'HOME': str(home),
                                        'NAC_VUC_QEMU': str(stale)})
            self.assertIn('lacks nac-gal2d', str(caught.exception))
            self.assertEqual(
                probe.resolve_vuc_qemu({'HOME': str(home), 'NAC_GAL2D': '0'}),
                stale)

    def test_qemu_override_wins_and_is_never_replaced(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            home = self.home_with(d, probe.QEMU_INSTALLS[1])
            explicit = _executable(d / 'custom/qemu-system-arm')
            self.assertEqual(
                probe.resolve_vuc_qemu({'HOME': str(home),
                                        'NAC_VUC_QEMU': str(explicit)}), explicit)
            stale = d / 'w91-qemu-vuc-key/bin/qemu-system-arm'
            with self.assertRaises(SystemExit) as caught:
                probe.resolve_vuc_qemu({'HOME': str(home),
                                        'NAC_VUC_QEMU': str(stale)})
            message = str(caught.exception)
            self.assertIn(str(stale), message)
            self.assertNotIn(str(home / probe.QEMU_INSTALLS[1]), message)

    def test_missing_qemu_names_both_installs_and_the_builder(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            home = d / 'home'
            home.mkdir()
            with self.assertRaises(SystemExit) as caught:
                probe.resolve_vuc_qemu({'HOME': str(home)})
            message = str(caught.exception)
            for install in probe.QEMU_INSTALLS:
                self.assertIn(str(home / install), message)
            self.assertIn('tools/build_qemu_native.sh', message)
            self.assertIn('NAC_VUC_QEMU', message)

    def test_non_executable_qemu_is_named(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            home = self.home_with(d, probe.QEMU_INSTALLS[1])
            (home / probe.QEMU_INSTALLS[1]).chmod(0o644)
            with self.assertRaises(SystemExit) as caught:
                probe.resolve_vuc_qemu({'HOME': str(home)})
            self.assertIn('not executable', str(caught.exception))

    def test_preflight_returns_the_resolved_plan(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            root = self.repo(d)
            assets = self.assets(d)
            home = self.home_with(d, probe.QEMU_INSTALLS[1])
            plan = probe.preflight({'HOME': str(home), 'NAC_ASSETS': str(assets)},
                                   root)
            self.assertEqual(plan['assets'], assets)
            self.assertEqual(plan['qemu'], home / probe.QEMU_INSTALLS[1])
            self.assertEqual(plan['launcher'],
                             ['sh', str(root / 'run-native-qemu.sh'), '--stock-os'])

    def test_home_dwell_uses_stock_ui_without_overriding_cocoa(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            root = self.repo(d)
            env = {"HOME": str(self.home_with(d, probe.QEMU_INSTALLS[1])),
                   "NAC_ASSETS": str(self.assets(d)), "NAC_PROBE_HOME_DWELL": "1"}
            self.assertEqual(probe.preflight(env, root)["launcher"][-2:],
                             ["--stock-ui", "--headless"])
            env["NAC_PROBE_COCOA"] = "1"
            self.assertEqual(probe.preflight(env, root)["launcher"],
                             ["sh", str(root / "run-native-qemu.sh")])


    def test_whd_fallback_assets_allow_preflight_without_archive(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            root = self.repo(d)
            assets = self.assets(d, whd=False)
            amb = assets / 'emulator-rt/guest/assets/pixel-ambiance'
            whd = assets / 'emulator-rt/guest/assets/pixel-whd'
            amb.mkdir(parents=True)
            whd.mkdir(parents=True)
            for name in ('FOND_Utilitaires.png', 'COMMON_Apps.png'):
                (amb / name).write_bytes(b'\x89PNG\r\n\x1a\n' + name.encode())
            (whd / 'FOND_trame_whd.png').write_bytes(b'\x89PNG\r\n\x1a\n')
            home = self.home_with(d, probe.QEMU_INSTALLS[1])
            plan = probe.preflight({'HOME': str(home), 'NAC_ASSETS': str(assets)}, root)
            self.assertEqual(plan['assets'], assets)
            self.assertTrue(probe.has_whd_fallback_assets(assets))

    def test_whd_carousel_readiness_marker(self):
        self.assertTrue(probe.whd_carousel_ready('NAC_WHD_CAROUSEL icons=27\n'))
        self.assertTrue(probe.whd_carousel_ready('NAC_WHD_CAROUSEL icons=18\n'))
        self.assertFalse(probe.whd_carousel_ready('NAC_WHD_CAROUSEL icons=6\n'))
        self.assertFalse(probe.whd_carousel_ready(''))


    def test_missing_whd_archive_fails_fast_with_the_hint(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            root = self.repo(d)
            assets = self.assets(d, whd=False)
            home = self.home_with(d, probe.QEMU_INSTALLS[1])
            with self.assertRaises(SystemExit) as caught:
                probe.preflight({'HOME': str(home), 'NAC_ASSETS': str(assets)}, root)
            message = str(caught.exception)
            self.assertIn('ui-pixel-hd.tar.gz', message)
            self.assertIn(str(assets / probe.WHD_ARCHIVE), message)
            self.assertIn('NAC_ASSETS', message)
            self.assertIn('ASSETS.md', message)
            self.assertIn('tools/check_assets.py', message)

    def test_truncated_asset_reports_the_size(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            root = self.repo(d)
            assets = self.assets(d, whd_size=probe.WHD_MIN_BYTES - 1)
            home = self.home_with(d, probe.QEMU_INSTALLS[1])
            with self.assertRaises(SystemExit) as caught:
                probe.preflight({'HOME': str(home), 'NAC_ASSETS': str(assets)}, root)
            self.assertIn('expected at least', str(caught.exception))

    def test_missing_rootfs_and_initramfs_are_named(self):
        for name, kwargs in (('rootfs-sd.img', {'rootfs': False}),
                             ('rt-stock-full.cpio.gz', {'initrd': False})):
            with self.subTest(asset=name), tempfile.TemporaryDirectory() as td:
                d = Path(td)
                root = self.repo(d)
                assets = self.assets(d, **kwargs)
                home = self.home_with(d, probe.QEMU_INSTALLS[1])
                with self.assertRaises(SystemExit) as caught:
                    probe.preflight({'HOME': str(home),
                                     'NAC_ASSETS': str(assets)}, root)
                self.assertIn(name, str(caught.exception))

    def test_missing_launcher_is_named(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            with self.assertRaises(SystemExit) as caught:
                probe.launcher_command(d / 'empty')
            self.assertIn('run-native-qemu.sh', str(caught.exception))

    def test_asset_minimums_stay_in_sync_with_check_assets(self):
        import check_assets
        required = {str(path.relative_to(check_assets.ROOT)): minimum
                    for path, minimum, _note in check_assets.REQUIRED}
        self.assertEqual(required[str(probe.ROOTFS_IMAGE)], probe.ROOTFS_MIN_BYTES)
        self.assertEqual(required[str(probe.WHD_ARCHIVE)], probe.WHD_MIN_BYTES)

    def test_preflight_honors_stock_initrd_override(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            root = self.repo(d)
            assets = self.assets(d, initrd=False)
            custom = d / 'custom.cpio.gz'
            custom.write_bytes(b'x')
            home = self.home_with(d, probe.QEMU_INSTALLS[1])
            plan = probe.preflight({'HOME': str(home),
                                    'NAC_ASSETS': str(assets),
                                    'NAC_STOCK_INITRD': str(custom)}, root)
            self.assertEqual(plan['assets'], assets)
            with self.assertRaises(SystemExit) as caught:
                probe.preflight({'HOME': str(home),
                                 'NAC_ASSETS': str(assets),
                                 'NAC_STOCK_INITRD': str(d / 'missing.cpio.gz')},
                                root)
            self.assertIn('NAC_STOCK_INITRD', str(caught.exception))

    def test_main_needs_an_output_directory(self):
        with mock.patch.object(sys, 'argv', ['w91_carousel_probe.py']):
            with self.assertRaises(SystemExit) as caught:
                probe.main()
        self.assertIn('usage:', str(caught.exception))

    def test_main_preflights_before_creating_the_output_dir(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'out'
            with mock.patch.object(sys, 'argv', ['w91', str(out)]), \
                    mock.patch.object(probe, 'gate_slot', return_value='1'), \
                    mock.patch.object(probe, 'preflight',
                                      side_effect=SystemExit('Missing ui-pixel-hd')):
                with self.assertRaises(SystemExit):
                    probe.main()
            self.assertFalse(out.exists())


ROOT = Path(__file__).resolve().parents[1]
HEADER = Path('/opt/homebrew/opt/qemu/include/qemu-plugin.h')
QEMU_HEADER = next(
    (path for path in home_trace.header_candidates() if path.is_file()),
    HEADER)


@unittest.skipUnless(sys.platform == 'darwin' and HEADER.exists(), 'native QEMU headers')
class RetainHmiExceptionTests(unittest.TestCase):
    LOG = "[ 1.0] Exception: Occurred for PID 7 (/usr/bin/HMIInternalApplication)\n"

    class Proc:
        def __init__(self, alive=True):
            self.alive = alive
        def poll(self):
            return None if self.alive else 0

    def run_retain(self, text, proc, window):
        now = [0.0]
        with tempfile.TemporaryDirectory() as d:
            c = Path(d) / "console.log"
            c.write_text(text)
            def sleep(s):
                now[0] += s
            r = probe.retain_console_after_hmi_exception(
                c, proc, window, clock=lambda: now[0], sleep=sleep)
        return r

    def test_env_parsing_and_cap(self):
        f = probe.retain_hmi_exception_seconds
        self.assertEqual(f({}), 0.0)
        self.assertEqual(f({probe.RETAIN_HMI_EXCEPTION_ENV: "x"}), 0.0)
        self.assertEqual(f({probe.RETAIN_HMI_EXCEPTION_ENV: "-5"}), 0.0)
        self.assertEqual(f({probe.RETAIN_HMI_EXCEPTION_ENV: "nan"}), 0.0)
        self.assertEqual(f({probe.RETAIN_HMI_EXCEPTION_ENV: "30"}), 30.0)
        self.assertEqual(f({probe.RETAIN_HMI_EXCEPTION_ENV: "9999"}), 150.0)

    def test_disabled_does_not_wait(self):
        r = self.run_retain(self.LOG, self.Proc(), 0)
        self.assertFalse(r["triggered"])

    def test_no_exception_does_not_wait(self):
        r = self.run_retain("boot ok\n", self.Proc(), 150)
        self.assertFalse(r["triggered"])
        self.assertEqual(r["waited_s"], 0.0)

    def test_exception_waits_bounded(self):
        r = self.run_retain(self.LOG, self.Proc(), 150)
        self.assertTrue(r["triggered"])
        self.assertEqual(r["waited_s"], 150.0)

    def test_exited_launcher_skips_wait(self):
        r = self.run_retain(self.LOG, self.Proc(False), 150)
        self.assertEqual(r["waited_s"], 0.0)

    def test_errors_swallowed(self):
        r = probe.retain_console_after_hmi_exception(
            Path("/nonexistent/console.log"), self.Proc(), 10)
        self.assertFalse(r["triggered"])
        self.assertIn("error", r)


@unittest.skipUnless(QEMU_HEADER.is_file(), 'native QEMU headers')
class HomeTraceRam(unittest.TestCase):
    def test_guest_ram_bounds(self):
        source = r'''
#include "native_home_trace.c"
static uint64_t translated;
bool qemu_plugin_translate_vaddr(uint64_t addr, uint64_t *pa) {
    (void)addr;
    *pa = translated;
    return true;
}
int main(void) {
    uint64_t pa;
    translated = 0x50000000;
    if (ram(0x3790de78, &pa)) return 1;
    ram_end = guest_ram_end("2G");
    if (!ram(0x3790de78, &pa)) return 2;
    translated = 0x8fffffff;
    if (!ram(0x3790de78, &pa)) return 3;
    translated++;
    if (ram(0x3790de78, &pa)) return 4;
    translated = 0x0fffffff;
    if (ram(0x3790de78, &pa)) return 5;
    return guest_ram_end(NULL) != 0x50000000 || guest_ram_end("unknown") != 0x50000000;
}
'''
        flags = subprocess.check_output(
            ['pkg-config', '--cflags', '--libs', 'glib-2.0'], text=True).split()
        link = (['-Wl,-dead_strip'] if sys.platform == 'darwin' else
                ['-ffunction-sections', '-fdata-sections', '-Wl,--gc-sections'])
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / 'bounds'
            subprocess.run(['cc', '-O2', *link,
                            '-I' + str(QEMU_HEADER.parent),
                            '-I' + str(ROOT / 'tools'), '-x', 'c', '-', *flags,
                            '-o', binary],
                           input=source, text=True, check=True)
            subprocess.run([binary], check=True)


if __name__ == "__main__":
    unittest.main()
