#!/usr/bin/env python3
"""Offline unit tests for tools/native_all_apps_witness.py."""
from __future__ import annotations

import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import native_all_apps_witness as witness
import w91_carousel_probe as probe


def _make_blank(path: Path) -> Path:
    Image.new("RGB", (1920, 720), (0, 0, 0)).save(path)
    return path


def _make_loading(path: Path) -> Path:
    """Stock module-loading panel: blue header divider + sparse dark body."""
    im = Image.new("RGB", (1920, 720), (0, 0, 0))
    draw = ImageDraw.Draw(im)
    draw.rectangle((480, 150, 1439, 157), fill=(20, 120, 210))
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
    draw.rectangle((500, 160, 1420, 560), fill=accent)
    im.save(path)
    return path


def _make_center_bright(path: Path, n_bright: int, accent=(200, 200, 200)) -> Path:
    """Paint exactly n_bright pixels inside the 1000x600 centre crop.

    Extra lit pixels sit in the left sidebar so a Phone-like 11,670-bright
    centre still clears the pretap/carousel diff gates.
    """
    im = Image.new("RGB", (1920, 720), (0, 0, 0))
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 0, 319, 719), fill=(20, 40, 80))
    remaining = int(n_bright)
    y = 60
    while remaining > 0 and y < 660:
        width = min(remaining, 1000)
        draw.line((460, y, 460 + width - 1, y), fill=accent)
        remaining -= width
        y += 1
    im.save(path)
    return path


def _passing_open():
    return {
        "open": True,
        "reasons": [],
        "loading_panel": False,
        "six_tiles": False,
        "center_bright": 20000,
        "diff_vs_before": 30000,
        "diff_vs_carousel": 25000,
    }


def _passing_home(seq=2):
    return {
        "six_tiles_heuristic": True,
        "trace": {
            "observed_home_sequences": [seq],
            "filter_accepted": True,
            "carousel_show_calls": 1,
            "carousel_return_paths": 1,
        },
    }


def _tile_record(name, *, open_info=None, home_info=None):
    return {
        "name": name,
        "open": open_info or _passing_open(),
        "home": home_info or _passing_home(),
    }


class GateAndCli(unittest.TestCase):
    def test_gate_slot_requires_held_slot(self):
        self.assertEqual(witness.gate_slot({
            "NAC_QEMU_GATE_HELD": "1", "NAC_QEMU_SLOT": "4"}), "4")
        for env in ({}, {"NAC_QEMU_GATE_HELD": "1"},
                    {"NAC_QEMU_GATE_HELD": "1", "NAC_QEMU_SLOT": "x"},
                    {"NAC_QEMU_GATE_HELD": "1", "NAC_QEMU_SLOT": "0"},
                    {"NAC_QEMU_GATE_HELD": "0", "NAC_QEMU_SLOT": "1"}):
            with self.subTest(env=env), self.assertRaises(SystemExit):
                witness.gate_slot(env)

    def test_live_main_refuses_without_gate(self):
        with mock.patch.dict(os.environ, {}, clear=True), \
                mock.patch.object(witness, "run_live") as live:
            with self.assertRaises(SystemExit) as raised:
                witness.main(["--out", "/tmp/nac-all-apps-should-not-run"])
            self.assertIn("gate", str(raised.exception).lower())
            live.assert_not_called()

    def test_list_tiles_and_dry_run_do_not_need_gate_or_qemu(self):
        env = {k: v for k, v in os.environ.items() if k != "NAC_QEMU_GATE_HELD"}
        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(witness, "run_live") as live, \
                mock.patch("sys.stdout", new_callable=io.StringIO) as stdout:
            self.assertEqual(witness.main(["--list-tiles"]), 0)
            listed = json.loads(stdout.getvalue())
            names = [row["name"] for row in listed["tiles"]]
            self.assertEqual(names, list(witness.ALL_TILE_NAMES))
            self.assertFalse(listed["vehicle_tested"])
            live.assert_not_called()

        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(witness, "run_live") as live, \
                mock.patch("sys.stdout", new_callable=io.StringIO) as stdout:
            self.assertEqual(witness.main(["--dry-run", "--tiles", "media,settings"]), 0)
            plan = json.loads(stdout.getvalue())
            self.assertEqual([row["name"] for row in plan["tiles"]],
                             ["media", "settings"])
            self.assertEqual(plan["tiles"][0]["xy"], [565, 120])
            self.assertEqual(plan["tiles"][1]["xy"], [1810, 142])
            self.assertFalse(plan["installable"])
            self.assertFalse(plan["layer_trace"])
            live.assert_not_called()

        with mock.patch.dict(os.environ, env, clear=True), \
                mock.patch.object(witness, "run_live") as live, \
                mock.patch("sys.stdout", new_callable=io.StringIO) as stdout:
            self.assertEqual(witness.main(["--dry-run", "--layer-trace"]), 0)
            plan = json.loads(stdout.getvalue())
            self.assertTrue(plan["layer_trace"])
            live.assert_not_called()


class Gal2dStats(unittest.TestCase):
    def test_format_counters_are_optional_for_older_captures(self):
        w20 = ("NAC_GAL2D_STATS hit=125 copy=0 blend=125 sw=131 premult=0 "
               "format-conv=131 scale=0 overlap=0 gva-miss=0 status-err=0 "
               "dst-miss=0 mmio-absent=0 mmio-cache-skip=871")
        previous = witness.parse_gal2d_stats(w20)
        self.assertEqual(previous["format_conv"], 131)
        self.assertNotIn("format_copy", previous)
        line = w20 + " format-copy=2 format-composite=129"
        current = witness.parse_gal2d_stats(w20 + "\n" + line + "\n")
        self.assertEqual(current["format_copy"], 2)
        self.assertEqual(current["format_composite"], 129)
        self.assertEqual(current["line"], line)
        recorded = witness.gal2d_stats_record(w20 + "\n" + line + "\n")
        self.assertEqual(recorded["hit"], 125)
        self.assertEqual(recorded["copy"], 0)
        self.assertEqual(recorded["blend"], 125)
        self.assertEqual(recorded["sw"], 131)
        self.assertEqual(recorded["format_composite"], 129)
        older = witness.gal2d_stats_record(w20)
        self.assertIsNone(older["format_composite"])
        self.assertIsNone(witness.gal2d_stats_record("no stats"))


class TileSelection(unittest.TestCase):
    def test_default_all_is_six_carousel_tiles(self):
        self.assertEqual(witness.parse_tiles("all"), witness.CAROUSEL_TILES)
        self.assertEqual(witness.parse_tiles(None), witness.CAROUSEL_TILES)
        self.assertEqual(len(witness.CAROUSEL_TILES), 6)

    def test_subset_aliases_and_settings(self):
        self.assertEqual(witness.parse_tiles("media,nav,gear"),
                         ("media", "navigation", "settings"))
        self.assertEqual(witness.parse_tiles("all-with-settings"),
                         witness.ALL_TILE_NAMES)
        self.assertEqual(witness.parse_tiles("phone,phone,climate"),
                         ("phone", "climate"))

    def test_unknown_or_empty_selection_fails_closed(self):
        with self.assertRaises(ValueError):
            witness.parse_tiles("radio")
        with self.assertRaises(ValueError):
            witness.parse_tiles(",")
        with self.assertRaises(SystemExit):
            witness.main(["--dry-run", "--tiles", "radio"])

    def test_verified_coordinates(self):
        expected = {
            "media": (565, 120),
            "climate": (565, 600),
            "navigation": (565, 360),
            "drive": (1355, 600),
            "phone": (1355, 120),
            "apps": (1355, 360),
            "settings": (1810, 142),
        }
        for name, xy in expected.items():
            self.assertEqual(witness.TILES[name]["xy"], xy)

    def test_launcher_is_headless_stock_ui_on_this_host(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "run-native-qemu.sh").write_text("#!/bin/sh\n")
            self.assertEqual(
                witness.launcher_command(root),
                ["sh", str(root / "run-native-qemu.sh"), "--stock-ui", "--headless"])
            nav = root / "map.img"
            nav.write_bytes(b"map")
            cmd = witness.launcher_command(root, nav_map=nav)
            self.assertEqual(cmd[-2:], ["--nav-map", str(nav.absolute())])
            usb = root / "media-jukebox"
            usb.mkdir()
            (usb / "track.wav").write_bytes(b"RIFF")
            cmd = witness.launcher_command(root, usb_mp3=usb)
            self.assertEqual(cmd[-2:], ["--usb-mp3", str(usb.absolute())])
            both = witness.launcher_command(root, nav_map=nav, usb_mp3=usb)
            self.assertEqual(
                both[-4:],
                ["--nav-map", str(nav.absolute()),
                 "--usb-mp3", str(usb.absolute())])


class PixelGates(unittest.TestCase):
    def test_black_centre_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            before = _make_blank(d / "before.png")
            carousel = _make_carousel(d / "carousel.png")
            blank = _make_blank(d / "blank.png")
            info = witness.classify_open_frame(blank, before, carousel)
            self.assertFalse(info["open"])
            self.assertIn("black_or_dim_centre", info["reasons"])
            self.assertEqual(probe.center_bright_pixels(blank), 0)

    def test_phone_bright_pixel_floor_rejects_black_and_accepts_11670(self):
        self.assertEqual(witness.MIN_CENTER_BRIGHT, 8000)
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            before = _make_blank(d / "before.png")
            carousel = _make_carousel(d / "carousel.png")
            blank = _make_blank(d / "blank.png")
            black = witness.classify_open_frame(blank, before, carousel)
            self.assertFalse(black["open"])
            self.assertEqual(black["center_bright"], 0)
            self.assertIn("black_or_dim_centre", black["reasons"])

            phone = _make_center_bright(d / "phone.png", 11670)
            self.assertEqual(probe.center_bright_pixels(phone), 11670)
            info = witness.classify_open_frame(phone, before, carousel)
            self.assertGreaterEqual(info["center_bright"], witness.MIN_CENTER_BRIGHT)
            self.assertTrue(info["open"], info)
            self.assertNotIn("black_or_dim_centre", info["reasons"])
            self.assertGreaterEqual(info["center_body_bright"],
                                    witness.MIN_CENTER_BODY_BRIGHT)

    def test_stale_previous_app_frame_is_rejected(self):
        self.assertEqual(witness.MIN_DIFF_PREVIOUS_APP, 10000)
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            before = _make_blank(d / "before.png")
            carousel = _make_carousel(d / "carousel.png")
            drive = _make_foreground(d / "drive.png", accent=(40, 90, 160))
            stale = _make_foreground(d / "media.png", accent=(40, 90, 160))
            genuine = _make_foreground(d / "phone.png", accent=(180, 80, 40))
            self.assertEqual(probe.diff_pixels(drive, stale), 0)
            stale_info = witness.classify_open_frame(
                stale, before, carousel, previous_app_path=drive)
            self.assertFalse(stale_info["open"], stale_info)
            self.assertIn("same_as_previous_app", stale_info["reasons"])
            self.assertLess(stale_info["diff_vs_previous_app"],
                            witness.MIN_DIFF_PREVIOUS_APP)

            first = witness.classify_open_frame(drive, before, carousel)
            self.assertTrue(first["open"], first)
            self.assertIsNone(first["diff_vs_previous_app"])

            next_info = witness.classify_open_frame(
                genuine, before, carousel, previous_app_path=drive)
            self.assertTrue(next_info["open"], next_info)
            self.assertGreaterEqual(next_info["diff_vs_previous_app"],
                                    witness.MIN_DIFF_PREVIOUS_APP)
            self.assertNotIn("same_as_previous_app", next_info["reasons"])

    def test_loading_panel_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            before = _make_blank(d / "before.png")
            carousel = _make_carousel(d / "carousel.png")
            loading = _make_loading(d / "loading.png")
            self.assertTrue(probe.has_module_loading_panel(loading))
            info = witness.classify_open_frame(loading, before, carousel)
            self.assertFalse(info["open"])
            self.assertTrue(info["loading_panel"])
            self.assertIn("loading_panel", info["reasons"])

    def test_genuine_foreground_is_accepted(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            before = _make_blank(d / "before.png")
            carousel = _make_carousel(d / "carousel.png")
            fg = _make_foreground(d / "fg.png")
            info = witness.classify_open_frame(fg, before, carousel)
            self.assertTrue(info["open"], info)
            self.assertGreaterEqual(info["center_bright"], witness.MIN_CENTER_BRIGHT)
            self.assertFalse(info["loading_panel"])
            self.assertFalse(info["six_tiles"])

    def test_carousel_frame_is_not_an_app_open(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            before = _make_blank(d / "before.png")
            carousel = _make_carousel(d / "carousel.png")
            info = witness.classify_open_frame(carousel, before, carousel)
            self.assertFalse(info["open"])
            self.assertIn("carousel_still_visible", info["reasons"])

    def test_settings_first_prehome_does_not_mask_a_genuine_open(self):
        """01-before-home can already be Settings; compare against pretap carousel."""
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            prehome = _make_foreground(d / "01-before-home.png", accent=(60, 140, 200))
            carousel = _make_carousel(d / "02-carousel.png")
            settings = _make_foreground(d / "03-settings-app.png", accent=(60, 140, 200))
            against_prehome = witness.classify_open_frame(settings, prehome, carousel)
            self.assertFalse(against_prehome["open"])
            self.assertIn("insufficient_diff_vs_before", against_prehome["reasons"])
            self.assertLess(against_prehome["diff_vs_before"], witness.MIN_DIFF_BEFORE)
            self.assertGreaterEqual(against_prehome["diff_vs_carousel"],
                                    witness.MIN_DIFF_CAROUSEL)
            against_pretap = witness.classify_open_frame(settings, carousel, carousel)
            self.assertTrue(against_pretap["open"], against_pretap)
            self.assertGreaterEqual(against_pretap["diff_vs_before"],
                                    witness.MIN_DIFF_BEFORE)
            self.assertGreaterEqual(against_pretap["center_bright"],
                                    witness.MIN_CENTER_BRIGHT)
            self.assertFalse(against_pretap["loading_panel"])
            self.assertFalse(against_pretap["six_tiles"])

    def test_drive_tab_bar_alone_is_not_an_open(self):
        """W24 Drive settled on tab labels while the list body was still black."""
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            before = _make_blank(d / "before.png")
            carousel = _make_carousel(d / "carousel.png")
            tabs = d / "drive-tabs.png"
            im = Image.new("RGB", (1920, 720), (0, 0, 0))
            draw = ImageDraw.Draw(im)
            draw.rectangle((0, 0, 319, 719), fill=(20, 40, 80))
            draw.rectangle((1600, 0, 1919, 719), fill=(20, 40, 80))
            draw.rectangle((520, 620, 900, 650), fill=(40, 140, 220))
            draw.rectangle((1040, 620, 1400, 650), fill=(180, 180, 180))
            im.save(tabs)
            info = witness.classify_open_frame(tabs, before, carousel)
            self.assertGreaterEqual(info["center_bright"], witness.MIN_CENTER_BRIGHT)
            self.assertLess(info["center_body_bright"], witness.MIN_CENTER_BODY_BRIGHT)
            self.assertFalse(info["open"], info)
            self.assertIn("empty_centre_body", info["reasons"])

    def test_drive_list_is_not_six_carousel_tiles(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "drive.png"
            im = Image.new("RGB", (1920, 720), (0, 0, 0))
            draw = ImageDraw.Draw(im)
            for y in (80, 200, 320, 440, 560):
                draw.rectangle((400, y, 1500, y + 28), fill=(220, 220, 220))
            im.save(path)
            self.assertFalse(probe.has_six_carousel_tiles(path))
            carousel = _make_carousel(Path(td) / "carousel.png")
            self.assertTrue(probe.has_six_carousel_tiles(carousel))


class HomeAndVerdict(unittest.TestCase):
    def test_missing_counted_home_is_rejected(self):
        ok, reasons = witness.counted_home_ok(
            {"observed_home_sequences": [2], "filter_accepted": True,
             "carousel_show_calls": 0},
            True)
        self.assertFalse(ok)
        self.assertIn("missing_counted_show_call", reasons)

        ok, reasons = witness.counted_home_ok(
            {"observed_home_sequences": [], "filter_accepted": None,
             "carousel_show_calls": 1},
            True)
        self.assertFalse(ok)
        self.assertIn("missing_counted_home_sequence", reasons)
        self.assertIn("home_filter_not_accepted", reasons)

        ok, reasons = witness.counted_home_ok(_passing_home()["trace"], False)
        self.assertFalse(ok)
        self.assertIn("six_tile_heuristic_failed", reasons)

        ok, reasons = witness.counted_home_ok(_passing_home()["trace"], True)
        self.assertTrue(ok)
        self.assertEqual(reasons, [])

        ok, reasons = witness.counted_home_ok(
            _passing_home()["trace"], True, diff_vs_app=0)
        self.assertFalse(ok)
        self.assertIn("home_unchanged_from_app", reasons)

        ok, reasons = witness.counted_home_ok(
            _passing_home()["trace"], True,
            diff_vs_app=witness.MIN_HOME_DIFF_VS_APP)
        self.assertTrue(ok)

    def test_partial_subset_pass_and_fail(self):
        requested = witness.parse_tiles("media,phone")
        passing = [
            _tile_record("media"),
            _tile_record("phone"),
        ]
        verdict = witness.overall_verdict(
            requested, passing, sha_match=True, cleanup_ok=True)
        self.assertTrue(verdict["pass"], verdict)
        self.assertEqual(verdict["failed"], [])

        failing = [
            _tile_record("media"),
            _tile_record("phone", home_info={
                "six_tiles_heuristic": True,
                "trace": {"observed_home_sequences": [3],
                          "filter_accepted": False,
                          "carousel_show_calls": 1},
            }),
        ]
        verdict = witness.overall_verdict(
            requested, failing, sha_match=True, cleanup_ok=True)
        self.assertFalse(verdict["pass"])
        self.assertEqual(verdict["failed"], ["phone"])

        missing = [_tile_record("media")]
        verdict = witness.overall_verdict(
            requested, missing, sha_match=True, cleanup_ok=True)
        self.assertFalse(verdict["pass"])
        self.assertEqual(verdict["missing"], ["phone"])

    def test_rootfs_hash_mismatch_fails_even_when_tiles_pass(self):
        requested = witness.parse_tiles("climate")
        verdict = witness.overall_verdict(
            requested, [_tile_record("climate")],
            sha_match=False, cleanup_ok=True)
        self.assertFalse(verdict["pass"])
        self.assertIn("rootfs_sha_mismatch", verdict["reasons"])

        verdict = witness.overall_verdict(
            requested, [_tile_record("climate")],
            sha_match=True, cleanup_ok=True, nav_sha_match=False)
        self.assertFalse(verdict["pass"])
        self.assertIn("nav_map_sha_mismatch", verdict["reasons"])

    def test_cleanup_failure_blocks_pass(self):
        verdict = witness.overall_verdict(
            ("media",), [_tile_record("media")],
            sha_match=True, cleanup_ok=False)
        self.assertFalse(verdict["pass"])
        self.assertIn("cleanup_not_verified", verdict["reasons"])


class ConsoleAccounting(unittest.TestCase):
    def test_exception_accounting_classifies_apps_and_deduplicates(self):
        log = "\n".join([
            "NAC_FULLOS_REPORT_DONE",
            "[  10.0] Exception: Occurred for PID 11 (/usr/bin/MediaApplication)",
            "Exception: Occurred for PID 11 (/usr/bin/MediaApplication)",
            "Exception: Starting wd_trigger@11.service for PID: 11",
            "[  20.0] Exception: Occurred for PID 22 (/usr/bin/ovip/HMIInternalApplication/HMIInternalApplication-platformwayland)",
            "Exception: Occurred for PID 33 (/usr/bin/DriveApplication)",
            "Exception: Occurred for PID 44 (/usr/bin/DispMgrDaemon)",
            "NAC_GAL2D_BLIT status=ok",
            "NAC_FULLOS_FAILED_COUNT n=2",
        ])
        acct = witness.app_exception_accounting(log)
        self.assertEqual(acct["per_app"]["media"]["occurred"], 1)
        self.assertEqual(acct["per_app"]["media"]["wd_trigger"], 1)
        self.assertEqual(acct["per_app"]["hmi"]["occurred"], 1)
        self.assertEqual(acct["per_app"]["drive"]["occurred"], 1)
        self.assertEqual(acct["per_app"]["other"]["occurred"], 1)
        self.assertEqual(acct["occurred_count"], 4)
        self.assertEqual(witness.parse_failed_count(log), 2)
        self.assertTrue(witness.gal2d_blit_ok(log))
        self.assertIsNone(witness.parse_failed_count("no markers"))
        self.assertFalse(witness.gal2d_blit_ok("NAC_GAL2D_BLIT status=fail"))
        stats_only = (
            "NAC_GAL2D_STATS hit=512 copy=2 blend=510 sw=0 premult=0 "
            "format-conv=0 scale=0 overlap=0 gva-miss=0 status-err=0 "
            "dst-miss=0 mmio-absent=0 mmio-cache-skip=3299"
        )
        self.assertTrue(witness.gal2d_blit_ok(stats_only))
        self.assertFalse(witness.gal2d_blit_ok(
            stats_only.replace("hit=512", "hit=0")))
        self.assertFalse(witness.gal2d_blit_ok(
            stats_only.replace("mmio-absent=0", "mmio-absent=1")))
        self.assertFalse(witness.dlt_dump_busy("NAC_HOME_DLT_END"))
        self.assertTrue(witness.dlt_dump_busy(
            "NAC_HOME_DLT_BEGIN file=x\nstill converting"))
        self.assertFalse(witness.dlt_dump_busy(
            "NAC_HOME_DLT_BEGIN file=x\nNAC_HOME_DLT_END decoder_rc=0"))

    def test_parse_gal2d_stats_keeps_the_last_sample(self):
        log = "\n".join([
            "NAC_GAL2D_STATS hit=1 copy=1 blend=0 sw=2 premult=0 format-conv=0 "
            "scale=0 overlap=0 gva-miss=1 status-err=0 dst-miss=0 mmio-absent=1 "
            "mmio-cache-skip=0",
            "NAC_GAL2D_STATS hit=9 copy=7 blend=2 sw=3 premult=1 format-conv=0 "
            "scale=0 overlap=0 gva-miss=1 status-err=0 dst-miss=0 mmio-absent=1 "
            "mmio-cache-skip=0",
        ])
        stats = witness.parse_gal2d_stats(log)
        self.assertEqual(stats["hit"], 9)
        self.assertEqual(stats["copy"], 7)
        self.assertEqual(stats["blend"], 2)
        self.assertEqual(stats["sw"], 3)
        self.assertEqual(stats["gva_miss"], 1)
        self.assertIsNone(witness.parse_gal2d_stats("no stats here"))

    def test_build_witness_env_passes_launcher_flags_through(self):
        sock = Path("/tmp/nac-all-apps-qmp-test")
        env = witness.build_witness_env(
            {
                "NAC_GAL2D": "1",
                "NAC_GAL2D_STATS": "1",
                "NAC_GAL2D_WITNESS": "1",
                "NAC_GAL2D_LAYER_TRACE": "1",
                "NAC_WAYLAND_SERVER_TRACE": "1",
                "NAC_STOCK_VCAR": "1",
                "NAC_STOCK_CONNECTIVITY_MOCKS": "1",
                "NAC_STOCK_RADIO_MOCK": "1",
                "NAC_STOCK_HMI_APPS": "1",
            },
            sock,
            Path("/tmp/home-trace.local"),
            Path("/tmp/vuc-home.trigger"),
            Path("/tmp/vuc-persist"),
            assets=Path("/tmp/assets"),
            qemu=Path("/tmp/qemu-system-arm"),
        )
        self.assertEqual(env["NAC_GAL2D"], "1")
        self.assertEqual(env["NAC_GAL2D_STATS"], "1")
        self.assertEqual(env["NAC_GAL2D_WITNESS"], "1")
        self.assertEqual(env["NAC_GAL2D_LAYER_TRACE"], "1")
        self.assertEqual(env["NAC_WAYLAND_SERVER_TRACE"], "1")
        self.assertEqual(env["NAC_STOCK_GAL2D_WITNESS"], "1")
        self.assertEqual(env["NAC_STOCK_VCAR"], "1")
        self.assertEqual(env["NAC_STOCK_CONNECTIVITY_MOCKS"], "1")
        self.assertEqual(env["NAC_STOCK_RADIO_MOCK"], "1")
        self.assertEqual(env["NAC_STOCK_HMI_APPS"], "1")
        self.assertEqual(env["NAC_RT_SMP"], "4")
        self.assertEqual(env["NAC_NATIVE_QMP"], str(sock))

    def test_build_witness_env_defaults_unified_vcar_and_gal2d(self):
        env = witness.build_witness_env(
            {},
            Path("/tmp/nac-all-apps-qmp-test"),
            Path("/tmp/home-trace.local"),
            Path("/tmp/vuc-home.trigger"),
            Path("/tmp/vuc-persist"),
            assets=Path("/tmp/assets"),
            qemu=Path("/tmp/qemu-system-arm"),
        )
        self.assertEqual(env["NAC_STOCK_VCAR"], "1")
        self.assertEqual(env["NAC_GAL2D"], "1")
        self.assertEqual(env["NAC_GAL2D_STATS"], "1")
        self.assertEqual(env["NAC_GAL2D_WITNESS"], "1")
        self.assertEqual(env["NAC_STOCK_GAL2D_WITNESS"], "1")
        self.assertEqual(env["NAC_STOCK_HMI_APPS"], "1")

    def test_layer_trace_flag_forwards_gal2d_layer_trace(self):
        parser = witness.build_parser()
        defaults = parser.parse_args(["--out", "/tmp/nac-all-apps"])
        self.assertFalse(defaults.layer_trace)
        enabled = parser.parse_args(["--out", "/tmp/nac-all-apps", "--layer-trace"])
        self.assertTrue(enabled.layer_trace)
        env = {}
        witness.apply_layer_trace(env, True)
        self.assertEqual(env["NAC_GAL2D_LAYER_TRACE"], "1")
        untouched = {}
        witness.apply_layer_trace(untouched, False)
        self.assertNotIn("NAC_GAL2D_LAYER_TRACE", untouched)

    def test_dispmgr_bus_early_owner_sequence(self):
        log = "\n".join([
            "NAC_DISPMGR_BUS name=DisplayConfigurationService owner=0",
            "NAC_DISPMGR_BUS name=DisplayManager owner=1",
            "NAC_DISPMGR_BUS name=sensor owner=0",
            "NAC_DISPMGR_BUS name=sensorserver owner=0",
            "NAC_DISPMGR_BUS name=DisplayConfigurationService owner=0",
            "NAC_DISPMGR_BUS name=DisplayManager owner=1",
            "NAC_DISPMGR_BUS name=sensor owner=1",
            "NAC_DISPMGR_BUS name=sensorserver owner=1",
        ])
        parsed = witness.parse_dispmgr_bus_sequence(log)
        self.assertEqual(parsed["sample_count"], 2)
        self.assertEqual(parsed["first_owners"]["DisplayManager"], "1")
        self.assertEqual(parsed["first_owners"]["sensor"], "0")
        self.assertEqual(len(parsed["early"]), 2)
        self.assertEqual(parsed["early"][1][2]["owner"], "1")
        empty = witness.parse_dispmgr_bus_sequence("no markers")
        self.assertEqual(empty["sample_count"], 0)
        self.assertEqual(empty["first_owners"], {})

    def test_sidebar_blue_px_separates_gradient_from_black_sidebars(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            gradient = d / "gradient.png"
            black = d / "black.png"
            im = Image.new("RGB", (1920, 720), (0, 0, 0))
            draw = ImageDraw.Draw(im)
            # Paint a blue-dominant ambiance wash in both gradient zones.
            draw.rectangle((0, 80, 319, 639), fill=(1, 32, 52))
            draw.rectangle((1600, 80, 1919, 639), fill=(1, 32, 52))
            im.save(gradient)
            Image.new("RGB", (1920, 720), (0, 0, 0)).save(black)
            g = witness.measure_sidebar_blue(gradient)
            b = witness.measure_sidebar_blue(black)
            self.assertGreaterEqual(g["sidebar_blue_px"]["left"],
                                    witness.SIDEBAR_AMBIANCE_MIN_PX)
            self.assertGreaterEqual(g["sidebar_blue_px"]["right"],
                                    witness.SIDEBAR_AMBIANCE_MIN_PX)
            self.assertEqual(g["sidebar_ambiance"], "blue_gradient")
            self.assertEqual(b["sidebar_blue_px"]["total"], 0)
            self.assertEqual(b["sidebar_ambiance"], "solid_black_or_sparse")
            # Diagnostic metric must not change the open/HOME pass contract.
            before = _make_blank(d / "before.png")
            carousel = _make_carousel(d / "carousel.png")
            fg = _make_foreground(d / "fg.png")
            info = witness.classify_open_frame(fg, before, carousel)
            self.assertTrue(info["open"], info)
            self.assertIn("sidebar_blue_px", info)

    def test_real_s8_s10_pngs_when_present(self):
        s8 = Path("/tmp/nac-all-apps-layer-trace-slot1/02-carousel.png")
        s10 = Path("/tmp/nac-all-apps-6of6-pass-slot1/02-carousel.png")
        if not s8.is_file() or not s10.is_file():
            self.skipTest("S8/S10 evidence PNGs are not on this host")
        g = witness.measure_sidebar_blue(s8)
        b = witness.measure_sidebar_blue(s10)
        self.assertEqual(g["sidebar_ambiance"], "blue_gradient")
        self.assertEqual(b["sidebar_ambiance"], "solid_black_or_sparse")
        self.assertGreater(g["sidebar_blue_px"]["left"], 50000)
        self.assertGreater(g["sidebar_blue_px"]["right"], 50000)
        self.assertLess(b["sidebar_blue_px"]["left"], 5000)
        self.assertLess(b["sidebar_blue_px"]["right"], 5000)
        self.assertGreater(g["sidebar_blue_px"]["total"],
                           10 * b["sidebar_blue_px"]["total"])

    def test_carousel_ready_for_tap_rejects_black_or_app_frame(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_p = Path(tmp)
            carousel = _make_carousel(tmp_p / "carousel.png")
            blank = _make_blank(tmp_p / "blank.png")
            app = _make_foreground(tmp_p / "app.png")
            self.assertTrue(witness.carousel_ready_for_tap(carousel))
            self.assertFalse(witness.carousel_ready_for_tap(blank))
            self.assertFalse(witness.carousel_ready_for_tap(app))

    def test_invalid_capture_never_authorizes_a_tap(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.png"
            for data in (None, b"broken", b"small"):
                if data == b"small":
                    Image.new("RGB", (10, 10)).save(path)
                elif data:
                    path.write_bytes(data)
                for kind in ("gear", "carousel"):
                    self.assertNotEqual(witness.pretap_action_for_tile(kind, path), "tap")

    def test_black_poll_then_two_app_frames(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "app.png"
            frames = iter([False, False, True, True])

            def classify(*args, **kwargs):
                painted = next(frames)
                return painted, dict(center_bright=10000, center_body_bright=5000 if painted else 0,
                                     six_tiles=False, loading_panel=False,
                                     diff_vs_before=50000, diff_vs_carousel=50000)

            with mock.patch.object(probe, "capture_png", lambda q, p: p.touch()), \
                    mock.patch.object(probe, "is_foreground_frame", side_effect=classify), \
                    mock.patch.object(probe, "diff_pixels", return_value=100):
                fg = probe.poll_for_foreground(None, path, path, path, interval_s=0,
                                               require_stable_app=True)
            self.assertEqual(fg["poll"], 4)
            self.assertEqual(fg["settle_kind"], "app")
            log = Path(tmp) / "console"
            layer = "NAC_GAL2D_LAYER sw=1280 sh=720 dx=320 dy=0 dw=1280 dh=720 opacity=255 alpha=0 skip=0 src_nz=0\n"
            log.write_text(layer * 2 + "wl_touch@5.down(10, 11, wl_surface@8, 0, 3.0, 2.0)\n")
            info = {"open": True, "reasons": []}
            witness.annotate_foreground(info, fg, log, len(layer), (1810, 142))
            report = info["compositor"]
            self.assertTrue(info["open"])
            self.assertEqual(report["black_polls"], [1, 2])
            self.assertEqual(len(report["visible_layers"]), 1)
            self.assertEqual(report["layers"][0]["src_nz"], 0)
            self.assertEqual(report["points"][0]["status"], "hit")
            self.assertEqual(len(report["touch_events"]), 1)

    def test_timeout_cannot_pass_on_last_paint_or_invent_layer_miss(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "console"
            log.touch()
            info = {"open": True, "reasons": []}
            fg = dict(settled=False, settle_kind=None,
                      timeline=[dict(poll=1, center_bright=0, center_body_bright=0)])
            witness.annotate_foreground(info, fg, log, 0, (565, 120))
            self.assertFalse(info["open"])
            self.assertIn("foreground_unsettled", info["reasons"])
            self.assertEqual(info["compositor"]["points"], [])

    def test_sidebar_gear_waits_for_modal_carousel_close(self):
        """Settings gear needs RWHD focus; an open carousel popup swallows the tap."""
        self.assertEqual(witness.TILES["settings"]["kind"], "gear")
        self.assertEqual(witness.TILES["settings"]["xy"], (1810, 142))
        self.assertGreaterEqual(witness.SIDEBAR_CAROUSEL_CLOSE_TIMEOUT_S,
                                witness.STOCK_CAROUSEL_AUTO_CLOSE_S)
        with tempfile.TemporaryDirectory() as tmp:
            tmp_p = Path(tmp)
            carousel = _make_carousel(tmp_p / "carousel.png")
            blank = _make_blank(tmp_p / "blank.png")
            app = _make_foreground(tmp_p / "app.png")
            self.assertFalse(witness.sidebar_ready_for_tap(carousel))
            self.assertTrue(witness.sidebar_ready_for_tap(blank))
            self.assertTrue(witness.sidebar_ready_for_tap(app))
            self.assertEqual(witness.pretap_action_for_tile("gear", carousel),
                             "wait_close")
            self.assertEqual(witness.pretap_action_for_tile("gear", app), "tap")
            self.assertEqual(witness.pretap_action_for_tile("carousel", carousel),
                             "tap")
            self.assertEqual(witness.pretap_action_for_tile("carousel", app),
                             "rehome")
            # Sidebar pretap must never reopen the modal carousel.
            self.assertNotEqual(witness.pretap_action_for_tile("gear", app),
                                "rehome")
            self.assertNotEqual(witness.pretap_action_for_tile("gear", carousel),
                                "rehome")

    def test_poll_for_carousel_close_does_not_require_home(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_png = Path(tmp) / "closed.png"
            frames = {"n": 0}

            def _capture(_qmp, path):
                frames["n"] += 1
                if frames["n"] < 3:
                    _make_carousel(path)
                else:
                    _make_foreground(path)

            with mock.patch.object(witness, "capture_png", side_effect=_capture), \
                    mock.patch.object(witness.time, "sleep"):
                closed, wait_s = witness.poll_for_carousel_close(
                    object(), out_png, timeout_s=5.0, interval_s=0.0)
            self.assertTrue(closed)
            self.assertGreaterEqual(frames["n"], 3)
            self.assertGreaterEqual(wait_s, 0.0)
            self.assertTrue(witness.sidebar_ready_for_tap(out_png))

            frames["n"] = 0

            def _stuck(_qmp, path):
                frames["n"] += 1
                _make_carousel(path)

            with mock.patch.object(witness, "capture_png", side_effect=_stuck), \
                    mock.patch.object(witness.time, "sleep"), \
                    mock.patch.object(witness.time, "monotonic",
                                      side_effect=[0.0, 0.1, 0.2, 6.0, 6.1]):
                closed, wait_s = witness.poll_for_carousel_close(
                    object(), out_png, timeout_s=5.0, interval_s=0.0)
            self.assertFalse(closed)
            self.assertFalse(witness.sidebar_ready_for_tap(out_png))

    def test_qmp_closed_connection_is_a_runtime_error(self):
        from native_p0_witness import Qmp
        qmp = Qmp.__new__(Qmp)
        sock_r, sock_w = __import__("socket").socketpair()
        self.addCleanup(sock_r.close)
        self.addCleanup(sock_w.close)
        sock_r.settimeout(2.0)
        qmp.sock = sock_r
        qmp.f = sock_r.makefile("rwb")

        def _close_qmp_file():
            try:
                qmp.f.close()
            except OSError:
                pass

        self.addCleanup(_close_qmp_file)
        sock_w.close()
        with self.assertRaises(RuntimeError) as raised:
            qmp.cmd({"execute": "query-status"})
        self.assertIn("QMP connection closed", str(raised.exception))

    def test_honesty_flags_are_always_false(self):
        self.assertEqual(witness.HONESTY, {
            "vehicle_tested": False,
            "installable": False,
            "installability_verified": False,
        })

    def test_continue_on_fail_defaults_off_and_fail_closed_exit(self):
        parser = witness.build_parser()
        defaults = parser.parse_args(["--out", "/tmp/nac-all-apps"])
        self.assertFalse(defaults.continue_on_fail)
        enabled = parser.parse_args(["--out", "/tmp/nac-all-apps",
                                     "--continue-on-fail"])
        self.assertTrue(enabled.continue_on_fail)
        self.assertIsNone(defaults.usb_mp3)
        forwarded = parser.parse_args([
            "--out", "/tmp/nac-all-apps",
            "--usb-mp3", "emulator-rt/guest/assets/media-jukebox",
        ])
        self.assertEqual(forwarded.usb_mp3,
                         "emulator-rt/guest/assets/media-jukebox")

    def test_usb_mp3_argv_is_forwarded_on_dry_run(self):
        env = {k: v for k, v in os.environ.items() if k != "NAC_QEMU_GATE_HELD"}
        with tempfile.TemporaryDirectory() as td:
            usb = Path(td) / "media-jukebox"
            usb.mkdir()
            (usb / "track.wav").write_bytes(b"RIFF")
            with mock.patch.dict(os.environ, env, clear=True), \
                    mock.patch.object(witness, "run_live") as live, \
                    mock.patch("sys.stdout", new_callable=io.StringIO) as stdout:
                self.assertEqual(witness.main([
                    "--dry-run", "--tiles", "media",
                    "--usb-mp3", str(usb),
                ]), 0)
                plan = json.loads(stdout.getvalue())
                self.assertEqual(plan["usb_mp3"], str(usb.absolute()))
                self.assertEqual(plan["launcher"][-2:],
                                 ["--usb-mp3", str(usb.absolute())])
                live.assert_not_called()
        with self.assertRaises(SystemExit):
            witness.resolve_usb_mp3("/tmp/nac-all-apps-missing-usb-mp3")
        requested = witness.parse_tiles("settings,climate")
        verdict = witness.overall_verdict(
            requested,
            [_tile_record("settings", open_info={
                "open": False,
                "reasons": ["insufficient_diff_vs_before"],
                "loading_panel": False,
                "six_tiles": False,
                "center_bright": 20000,
            }),
             _tile_record("climate")],
            sha_match=True, cleanup_ok=True)
        self.assertFalse(verdict["pass"])
        self.assertEqual(verdict["failed"], ["settings"])


if __name__ == "__main__":
    unittest.main()
