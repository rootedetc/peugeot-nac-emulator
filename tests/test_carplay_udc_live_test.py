#!/usr/bin/env python3
"""Offline unit tests for tools/carplay_udc_live_test.py."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS_DIR = ROOT / "tools"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import carplay_udc_live_test as runner  # noqa: E402


class TestCarplayUdcLiveTest(unittest.TestCase):
    def test_gate_refusal_without_slot_or_dry_run(self) -> None:
        env = dict(os.environ)
        env.pop("NAC_QEMU_SLOT", None)
        env.pop("NAC_QEMU_GATE_HELD", None)
        with tempfile.TemporaryDirectory() as tmp:
            proc = subprocess.run(
                [sys.executable, str(TOOLS_DIR / "carplay_udc_live_test.py"), "--out", tmp],
                env=env,
                capture_output=True,
                text=True,
            )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("qemu_gate.sh", proc.stderr)

    def test_dry_run_command_construction(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "run"
            sock = Path(tmp) / "udc.sock"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(TOOLS_DIR / "carplay_udc_live_test.py"),
                    "--out",
                    str(out),
                    "--sock",
                    str(sock),
                    "--gadget",
                    "g_ncm",
                    "--dry-run",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            plan = json.loads(proc.stdout)
            self.assertTrue(plan["dry_run"])
            self.assertEqual(plan["snapshot"], "on")
            self.assertEqual(plan["env"]["NAC_CHIPIDEA_OTG"], "1")
            self.assertEqual(plan["env"]["NAC_CHIPIDEA_SOCK"], str(sock))
            self.assertIn("--guest-hook", plan["cmd"])
            self.assertFalse(plan["vehicle_tested"])
            self.assertFalse(plan["installable"])
            self.assertFalse(plan["real_iphone_verified"])
            self.assertTrue((out / "hooks" / "udc-hook.sh").is_file())
            self.assertTrue((out / "summary.json").is_file())

    def test_generated_hook_busybox_syntax_and_contents(self) -> None:
        for gadget, expected_modprobe in (
            ("g_ncm", "modprobe g_ncm host_addr=22:22:22:22:D1:70 dev_addr=22:22:22:33:D1:70"),
            ("g_ffs", "modprobe g_ffs"),
        ):
            script = runner.render_guest_hook(gadget)
            self.assertIn("NAC_UDC_HOOK_BEGIN", script)
            self.assertIn("NAC_UDC_HOOK_DONE", script)
            self.assertIn("NAC_UDC %s ci_hdrc.0", script)
            self.assertIn(expected_modprobe, script)
            with tempfile.TemporaryDirectory() as tmp:
                hook_file = Path(tmp) / "udc-hook.sh"
                hook_file.write_text(script, encoding="utf-8")
                chk = subprocess.run(["sh", "-n", str(hook_file)], capture_output=True, text=True)
                self.assertEqual(chk.returncode, 0, msg=chk.stderr)

    def test_role_switch_and_connect_in_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            inputs = root / "sys/bus/platform/devices/ci_hdrc.0/inputs"
            udc = root / "sys/class/udc/ci_hdrc.0"
            inputs.mkdir(parents=True)
            udc.mkdir(parents=True)
            (inputs / "usbmode").write_text("0\n")
            (udc / "state").write_text("not attached\n")
            (udc / "soft_connect").touch()
            (udc / "current_speed").write_text("high-speed\n")
            script = runner.render_guest_hook(enum_sleep=2).replace("/sys/", tmp + "/sys/")
            script = script.replace("root=\n", f"root={tmp}\n")
            stubs = "modprobe() { return 0; }\ndmesg() { :; }\nsleep() { :; }\n"
            log = subprocess.check_output(["sh"], input=stubs + script, text=True)
            self.assertEqual((inputs / "usbmode").read_bytes(), b"1")
            self.assertEqual((udc / "soft_connect").read_bytes(), b"connect")
            self.assertIn("NAC_UDC_ATTR before", log)
            self.assertIn("NAC_UDC_ATTR after", log)
            self.assertIn("after ci_hdrc.0 role=device", log)
            self.assertIn("state=detached speed=high-speed", log)

    def test_offline_summary_aggregation(self) -> None:
        console = "\n".join([
            "NAC_OTG mode=device rs=1",
            "NAC_UDC_HOOK_BEGIN gadget=g_ncm",
            "NAC_UDC before ci_hdrc.0 role=host udc=yes modules=none bound=? state=detached",
            "NAC_UDC_MODPROBE_RC rc=0 gadget=g_ncm",
            "NAC_UDC after ci_hdrc.0 role=device udc=yes modules=g_ncm bound=g_ncm state=configured",
            "NAC_UDC_HOOK_DONE gadget=g_ncm rc=0",
        ])
        usb_host_report = {
            "ok": True,
            "ncm_detected": True,
            "milestones": {
                "ncm_gadget": "pass",
            },
        }
        summary = runner.summarize_results(
            console_text=console,
            usb_host_report=usb_host_report,
            gadget="g_ncm",
            sock_path="/tmp/nac-udc-slot1.sock",
            rootfs_sha_before="abc123",
            rootfs_sha_after="abc123",
            boot_rc=0,
            usb_host_rc=0,
            elapsed_s=12.5,
            gate_slot="1",
        )
        self.assertTrue(summary["hook_begin"])
        self.assertTrue(summary["hook_done"])
        self.assertEqual(summary["modprobe_rc"], 0)
        self.assertTrue(summary["usb_host_ok"])
        self.assertTrue(summary["rootfs_sha_match"])
        self.assertEqual(summary["udc_witness"]["verdict"], "pass")
        self.assertEqual(summary["milestones"]["milestones"]["ncm_gadget"], "pass")
        self.assertEqual(summary["otg_lines"], ["NAC_OTG mode=device rs=1"])
        self.assertFalse(summary["vehicle_tested"])
        self.assertFalse(summary["installable"])
        self.assertFalse(summary["real_iphone_verified"])


if __name__ == "__main__":
    unittest.main()
