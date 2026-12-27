"""Offline tests for tools/native_radio_media_walk.py (no QEMU)."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
WALK = ROOT / "tools/native_radio_media_walk.py"
sys.path.insert(0, str(ROOT / "tools"))

import native_radio_media_walk as walk  # noqa: E402


class NativeRadioMediaWalkTests(unittest.TestCase):
    def test_dry_run_lists_proven_taps_and_counted_home_helpers(self) -> None:
        res = subprocess.run(
            [sys.executable, str(WALK), "--dry-run"],
            capture_output=True, text=True, cwd=str(ROOT),
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        plan = json.loads(res.stdout)
        self.assertEqual(plan["mode"], "dry-run")
        self.assertEqual(plan["taps"]["music"], [565, 120])
        self.assertEqual(plan["taps"]["presets"], [1001, 671])
        self.assertEqual(plan["taps"]["list"], [1265, 671])
        self.assertEqual(plan["taps"]["sources"], [1488, 668])
        self.assertEqual(plan["taps"]["leave_list"], [700, 175])
        self.assertEqual(plan["taps"]["list_back"], [376, 43])
        self.assertEqual(plan["taps"]["usb_candidate"], [1200, 270])
        self.assertIn("List is left before SOURCES", " ".join(plan["pass_criteria"]))
        self.assertFalse(plan["audio_live"])
        self.assertNotIn("--audio-live", plan["launcher"])
        self.assertIn("counted HOME opens the six-tile carousel", plan["pass_criteria"])
        self.assertIn("native_all_apps_witness.counted_home_ok", plan["reused_helpers"])
        self.assertIn("w91_carousel_probe.poll_for_carousel", plan["reused_helpers"])
        self.assertIn("native_vuc_rtp.trigger_vuc_home", plan["reused_helpers"])
        self.assertFalse(plan["vehicle_tested"])
        self.assertFalse(plan["installable"])
        self.assertFalse(plan["installability_verified"])

    def test_live_run_refuses_outside_the_qemu_gate(self) -> None:
        env = {k: v for k, v in os.environ.items()
               if k not in ("NAC_QEMU_GATE_HELD", "NAC_QEMU_SLOT")}
        res = subprocess.run(
            [sys.executable, str(WALK), "--out", "/tmp/nac-radio-media-walk-refuse"],
            capture_output=True, text=True, cwd=str(ROOT), env=env,
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("qemu gate slot required", res.stderr + res.stdout)

    def test_source_reuses_counted_home_helpers_and_has_no_custom_home_loop(self) -> None:
        text = WALK.read_text(encoding="utf-8")
        self.assertIn("from native_all_apps_witness import", text)
        self.assertIn("counted_home_ok", text)
        self.assertIn("poll_for_home_return", text)
        self.assertIn("wait_for_dlt_idle", text)
        self.assertIn("from w91_carousel_probe import", text)
        self.assertIn("wait_for_registration", text)
        self.assertIn("poll_for_carousel", text)
        self.assertIn("trigger_vuc_home", text)
        self.assertNotIn("for _home_spin", text)
        self.assertIn("a custom HOME loop is not used", text)

    def test_radio_open_fails_closed_without_fm_seed_or_active_radio_app(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            frame = Path(tmp) / "radio.png"
            pretap = Path(tmp) / "pretap.png"
            carousel = Path(tmp) / "carousel.png"
            for path in (frame, pretap, carousel):
                path.write_bytes(b"png")
            with patch.object(walk, "classify_open_frame", side_effect=lambda *a, **k: {
                "open": True, "reasons": [], "center_bright": 20000,
            }):
                missing_seed = walk.classify_radio_open(
                    frame, pretap, carousel, "RadioApp started")
                self.assertFalse(missing_seed["open"])
                self.assertIn("missing_fm_preset_seed", missing_seed["reasons"])
                seeded = (
                    "NAC_MOCK_RADIO_PRESETS count=6 active_uid=1 freq_khz=87800 ps=F.INTER\n"
                    "NAC_FULLOS_RADIO_APP prop=ActiveState value=active\n"
                    "NAC_HOME_DLT show [ZoneManagementUser::requestShow(result= SR_SHOWN_FOCUSED )] "
                    "for screen:  RADIO_0001SkinLogic.qml\n"
                )
                ok = walk.classify_radio_open(frame, pretap, carousel, seeded)
                self.assertTrue(ok["open"])

    def test_chrome_and_walk_verdict_fail_closed(self) -> None:
        chrome_fail = {
            "name": "presets",
            "ok": False,
            "reasons": ["black_or_dim_centre"],
        }
        verdict = walk.walk_verdict(
            radio_open={"open": True, "reasons": []},
            chrome=[chrome_fail],
            home={"trace": {}, "six_tiles_heuristic": False, "diff_vs_app": 0},
            sha_match=True,
            cleanup_ok=True,
            usb={"opened": False},
            require_usb=False,
        )
        self.assertFalse(verdict["pass"])
        self.assertIn("presets_failed", verdict["reasons"])
        self.assertIn("home_filter_not_accepted", verdict["reasons"])

        usb_required = walk.walk_verdict(
            radio_open={"open": True, "reasons": []},
            chrome=[{"name": "sources", "ok": True, "reasons": []}],
            home={
                "trace": {
                    "observed_home_sequences": [2],
                    "filter_accepted": True,
                    "carousel_show_calls": 1,
                },
                "six_tiles_heuristic": True,
                "diff_vs_app": 30000,
            },
            sha_match=True,
            cleanup_ok=True,
            usb={"opened": True, "screen": {"ok": True, "latest": walk.STEP_SCREENS["usb"]}},
            require_usb=True,
        )
        self.assertFalse(usb_required["pass"])
        self.assertIn("usb_media_not_opened", usb_required["reasons"])

    def test_counted_home_ok_is_the_shared_all_apps_helper(self) -> None:
        from native_all_apps_witness import counted_home_ok
        self.assertIs(walk.counted_home_ok, counted_home_ok)
        ok, reasons = walk.counted_home_ok(
            {
                "observed_home_sequences": [1],
                "filter_accepted": True,
                "carousel_show_calls": 1,
            },
            True,
            25000,
        )
        self.assertTrue(ok, reasons)

    def test_audio_live_and_wlegl_trace_passthrough(self) -> None:
        env = dict(os.environ, NAC_WLEGL_TRACE="1")
        res = subprocess.run(
            [sys.executable, str(WALK), "--dry-run", "--audio-live"],
            capture_output=True, text=True, cwd=str(ROOT), env=env,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        plan = json.loads(res.stdout)
        self.assertTrue(plan["audio_live"])
        self.assertIn("--audio-live", plan["launcher"])
        self.assertEqual(plan["wlegl_trace"], "1")

        # --wlegl-trace also arms NAC_WLEGL_TRACE=1 even when unset in env.
        clean_env = {k: v for k, v in os.environ.items() if k != "NAC_WLEGL_TRACE"}
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            child_from_env = walk.build_walk_env(
                dict(clean_env, NAC_WLEGL_TRACE="1"),
                t / "sock", t / "trace", t / "trig", t / "persist",
                assets=t, qemu=t / "qemu", wlegl_trace=False,
            )
            self.assertEqual(child_from_env.get("NAC_WLEGL_TRACE"), "1")
            child_from_flag = walk.build_walk_env(
                clean_env,
                t / "sock", t / "trace", t / "trig", t / "persist",
                assets=t, qemu=t / "qemu", wlegl_trace=True,
            )
            self.assertEqual(child_from_flag.get("NAC_WLEGL_TRACE"), "1")
            child_default = walk.build_walk_env(
                clean_env,
                t / "sock", t / "trace", t / "trig", t / "persist",
                assets=t, qemu=t / "qemu", wlegl_trace=False,
            )
            self.assertNotIn("NAC_WLEGL_TRACE", child_default)

    def test_parse_audio_usb_markers_extracts_alsa_and_msc_db(self) -> None:
        sample = "\n".join([
            "NAC_NATIVE_AUDIO_PREPARE card=5 pcm=0 sink=module-alsa-sink",
            "NAC_NATIVE_AUDIO_READY socket=/var/run/pulse/native sink=alsa driver=module-alsa-sink",
            "NAC_USB_MEDIA_DB path=/var/lib/mms/MSC_4E41_434A.db bytes=31744 uuid=MSC_4E41_434A waited=0s",
            "NAC_USB_MEDIA_READY usb1=1 reason=msc-listed uuid=MSC_4E41_434A mount=/media/4E41-434A",
            "CAudioSourceAdapter::updateAudioUnavailabilityAtRunUp - available source - usb_audio",
            "NAC_MMS_INDEX_ROWS rows=3",
        ])
        markers = walk.parse_audio_usb_markers(sample)
        self.assertIn("card=5 pcm=0", markers["native_audio_prepare"])
        self.assertIn("sink=alsa", markers["native_audio_ready"])
        self.assertIn("MSC_4E41_434A.db bytes=31744", markers["usb_media_db"])
        self.assertIn("usb1=1", markers["usb_media_ready"])
        self.assertIn("available source - usb_audio", markers["usb_audio_available"])
        self.assertIn("rows=3", markers["mms_index_rows"])

    def test_screen_identity_rejects_scrolled_station_list_as_sources(self) -> None:
        radio = (
            "NAC_HOME_DLT show [ZoneManagementUser::requestShow( RADIO_0001SkinLogic.qml "
            "opaqueRegions:  ( QRect( topLeft: QPoint( x: 0 , y: 0 ) , bottomRight: "
            "QPoint( x: 1279 , y: 719 ) ) ) )]\n"
            "NAC_HOME_DLT show [ZoneManagementUser::requestShow(result= SR_SHOWN_UNFOCUSED )] "
            "for screen:  RADIO_0001SkinLogic.qml\n"
        )
        listed = radio + (
            "NAC_HOME_DLT show [ZoneManagementUser::requestShow( RADIO_0013SkinLogic.qml "
            "opaqueRegions:  ( QRect( topLeft: QPoint( x: 0 , y: 0 ) , bottomRight: "
            "QPoint( x: 1279 , y: 719 ) ) ) )]\n"
            "NAC_HOME_DLT show [ZoneManagementUser::requestShow(result= SR_SHOWN_FOCUSED )] "
            "for screen:  RADIO_0013SkinLogic.qml\n"
        )
        self.assertIsNone(walk.latest_hmi_screen(radio))
        self.assertTrue(walk.classify_screen_identity(listed, "RADIO_0013SkinLogic.qml")["ok"])
        sources_fail = walk.classify_screen_identity(listed, "AUDIO_0009SkinLogic.qml")
        self.assertFalse(sources_fail["ok"])
        self.assertIn("unexpected_screen_identity", sources_fail["reasons"])
        self.assertIn("station_list_still_open", sources_fail["reasons"])
        missing = walk.classify_screen_identity("no dlt here", "AUDIO_0009SkinLogic.qml")
        self.assertFalse(missing["ok"])
        self.assertIn("missing_dlt_screen_identity", missing["reasons"])
        left = listed + (
            "NAC_HOME_DLT show [ZoneManagementUser::sgnFocusChanged(context= RADIO_0013 , "
            "focus= TRUE )] Found Screen:  RADIO_0001SkinLogic.qml\n"
        )
        self.assertTrue(walk.classify_screen_identity(left, "RADIO_0001SkinLogic.qml")["ok"])
        sources = left + (
            "NAC_HOME_DLT show [ZoneManagementUser::requestShow(result= SR_SHOWN_FOCUSED )] "
            "for screen:  AUDIO_0009SkinLogic.qml\n"
        )
        self.assertTrue(walk.classify_screen_identity(sources, "AUDIO_0009SkinLogic.qml")["ok"])
        media = sources + (
            "NAC_HOME_DLT state Zone:  0 Name:  MEDIA_0001\n"
        )
        self.assertFalse(walk.classify_screen_identity(media, "MEDIA_0001SkinLogic.qml")["ok"])

    def test_only_focused_results_survive_until_focus_loss(self):
        target = walk.STEP_SCREENS["music"]
        show = f"NAC_HOME_DLT show [requestShow(result= SR_SHOWN_FOCUSED )] for screen: {target}\n"
        for line in (f"NAC_HOME_DLT show requestShow( {target} )",
                     show.replace("SR_SHOWN_FOCUSED", "SR_REJECTED"),
                     show.replace("SR_SHOWN_FOCUSED", "SR_SHOWN_UNFOCUSED"),
                     show.replace("NAC_HOME_DLT", "journal")):
            self.assertIsNone(walk.latest_hmi_screen(line))
        loss = f"NAC_HOME_DLT show [sgnFocusChanged(context= RADIO , focus= FALSE )] Found Screen: {target}\n"
        self.assertIsNone(walk.latest_hmi_screen(show + loss + show))
        self.assertNotEqual(walk.latest_hmi_screen(show + show.replace(target, "OTHER.qml")), target)

    def test_per_tap_dlt_uptime_selection_and_replay(self):
        def record(tick, payload, index=1):
            return f"NAC_HOME_DLT show {index} 2026/11/24 12:15:07.057610 {tick} 087 ECU1 UIAP Scrn [{payload}]\n"

        for step, field in (("presets", "RADIO_0001 activeTab=Presets"),
                            ("usb", "MEDIA_0001 currentSource=usb_audio")):
            target = walk.STEP_SCREENS[step]
            focused = f"[requestShow(result= SR_SHOWN_FOCUSED )] for screen: {target}"
            before = record(10, focused) + record(11, field)

            def check(suffix):
                return walk.classify_screen_identity(before + suffix, target, before=before, step=step)

            self.assertFalse(check("")["ok"])
            self.assertFalse(check(record(10, focused, 999) + record(11, field, 998))["ok"])
            self.assertFalse(check(record(12, field))["ok"])
            generic = record(12, focused) + record(13, "available source - usb_audio")
            self.assertIn(f"missing_{step}_selection", check(generic)["reasons"])
            valid = generic + record(14, field)
            # A delayed dump can contain newer ticks that still predate the tap.
            self.assertTrue(check(valid)["candidate"])
            self.assertFalse(check(valid)["ok"])
            self.assertIn(walk.NO_BOUNDARY, check(valid)["reasons"])
            self.assertIn(f"missing_{step}_selection", check(valid)["reasons"])
            self.assertFalse(check(valid + record(15, field.split("=")[0] + "=Other"))["ok"])
            loss = f"[sgnFocusChanged(context= app , focus= FALSE )] Found Screen: {target}"
            self.assertFalse(check(valid + record(16, loss) + valid)["candidate"])
            self.assertFalse(check(valid + record(16, loss) + record(17, focused))["ok"])
            self.assertFalse(walk.classify_screen_identity(valid, target, before=before, step=step)["ok"])

    def test_delayed_focus_is_diagnostic_only(self):
        before = "NAC_HOME_DLT state 1 2026/11/24 12:16:36.570983 4172665 083 ECU1 Zone\n"
        delayed = ("NAC_HOME_DLT show 24971 2026/11/24 12:16:36.575148 4172728 116 ECU1 "
                   "RAPP Scrn [requestShow(result= SR_SHOWN_FOCUSED )] for screen: RADIO_0001SkinLogic.qml\n")
        row = walk.classify_screen_identity(before + delayed, walk.STEP_SCREENS["music"],
                                            before=before, step="music")
        self.assertFalse(row["ok"])
        self.assertTrue(walk.diagnostic_candidate(row, "music"))
        unrelated = before.replace("4172665", "4172666")
        tab = walk.classify_screen_identity(before + unrelated, walk.STEP_SCREENS["presets"],
                                            before=before, step="presets")
        self.assertFalse(tab["ok"])
        self.assertTrue(walk.diagnostic_candidate(tab, "presets"))
        tab["reasons"].append("radio_app_crash")
        self.assertFalse(walk.diagnostic_candidate(tab, "presets"))

    def test_classify_chrome_requires_expected_screen(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            frame = Path(tmp) / "after.png"
            previous = Path(tmp) / "before.png"
            frame.write_bytes(b"png")
            previous.write_bytes(b"png")
            console = (
                "NAC_FULLOS_RADIO_APP prop=ActiveState value=active\n"
                "NAC_HOME_DLT show [ZoneManagementUser::requestShow(result= SR_SHOWN_FOCUSED )] "
                "for screen:  RADIO_0013SkinLogic.qml\n"
            )
            with patch.object(walk, "frame_state", return_value={
                "center_bright": 20000, "loading_panel": False, "six_tiles": False,
            }), patch.object(walk, "diff_pixels", return_value=50000):
                row = walk.classify_chrome_frame(
                    frame, previous, console, "AUDIO_0009SkinLogic.qml")
            self.assertFalse(row["ok"])
            self.assertIn("station_list_still_open", row["reasons"])


if __name__ == "__main__":
    unittest.main()
