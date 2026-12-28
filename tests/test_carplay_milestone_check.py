"""Offline unit tests for tools/carplay_milestone_check.py."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import carplay_milestone_check as cmc  # noqa: E402


class TestCarPlayMilestoneCheck(unittest.TestCase):
    def _assert_safety_flags(self, result: dict) -> None:
        self.assertIs(result["vehicle_tested"], False)
        self.assertIs(result["installable"], False)
        self.assertEqual(set(result["milestones"].keys()), set(cmc.MILESTONES))
        for name, status in result["milestones"].items():
            self.assertIn(status, cmc.VALID_STATUSES, f"bad status for {name}: {status}")

    def test_partial_s3_s5_baseline(self) -> None:
        log = (
            "CarPlayQtService owner=1\n"
            "DIPO seed=01\n"
        )
        res = cmc.verify_session(text=log)
        self._assert_safety_flags(res)
        self.assertEqual(res["milestones"]["service_owned"], "pass")
        self.assertEqual(res["milestones"]["iap2_transport"], "absent")
        self.assertEqual(res["milestones"]["ncm_gadget"], "absent")
        self.assertEqual(res["milestones"]["mdns_discovery"], "absent")
        self.assertEqual(res["milestones"]["rtsp_handshake"], "absent")
        self.assertEqual(res["milestones"]["mfi_auth"], "absent")
        self.assertEqual(res["milestones"]["video_first_frame"], "absent")
        self.assertEqual(res["milestones"]["audio_active"], "absent")
        self.assertEqual(res["milestones"]["touch_roundtrip"], "absent")
        self.assertIs(res["real_iphone_verified"], False)

    def test_wireless_only_discovery(self) -> None:
        log = (
            "mdnsd advertising _carplay-ctrl._tcp on eth0\n"
            "mdnsd advertising _airplay._tcp on eth0\n"
            "GET /info RTSP/1.0 200 OK\n"
        )
        res = cmc.verify_session(text=log)
        self._assert_safety_flags(res)
        self.assertEqual(res["milestones"]["mdns_discovery"], "pass")
        self.assertEqual(res["milestones"]["rtsp_handshake"], "pass")
        self.assertEqual(res["milestones"]["mfi_auth"], "absent")
        self.assertEqual(res["milestones"]["video_first_frame"], "absent")
        self.assertIs(res["real_iphone_verified"], False)

    def test_missing_mfi_blocks_real_iphone_verified(self) -> None:
        bundle = {
            "real_iphone_evidence": True,
            "log": (
                "CarPlayQtService owner=1\n"
                "DIPO seed 01\n"
                "MFi authentication coprocessor missing\n"
                "video first frame rendered\n"
            ),
        }
        res = cmc.verify_session(bundle=bundle)
        self._assert_safety_flags(res)
        self.assertEqual(res["milestones"]["service_owned"], "pass")
        self.assertEqual(res["milestones"]["mfi_auth"], "absent")
        self.assertEqual(res["milestones"]["video_first_frame"], "pass")
        self.assertIs(res["real_iphone_verified"], False)
        self.assertTrue(res["warnings"])

    def test_mocked_session_never_real_iphone_verified(self) -> None:
        bundle = {
            "real_iphone_evidence": True,
            "mock": True,
            "log": (
                "phone_mock active\n"
                "CarPlayQtService owner=1 DIPO seed 01\n"
                "MFi auth ok\n"
                "video first frame rendered\n"
            ),
        }
        res = cmc.verify_session(bundle=bundle)
        self._assert_safety_flags(res)
        self.assertIs(res["mock_detected"], True)
        self.assertIs(res["real_iphone_verified"], False)

    def test_empty_and_malformed_inputs(self) -> None:
        res_empty = cmc.verify_session(text="")
        self._assert_safety_flags(res_empty)
        self.assertIs(res_empty["real_iphone_verified"], False)
        for status in res_empty["milestones"].values():
            self.assertEqual(status, "inconclusive")

        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text("{not valid json", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(ROOT / "tools" / "carplay_milestone_check.py"), str(bad)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 2)
            payload = json.loads(proc.stdout)
            self._assert_safety_flags(payload)
            self.assertIn("error", payload)


if __name__ == "__main__":
    unittest.main()
