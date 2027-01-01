"""Offline launcher checks. Never execute a VM."""
import contextlib
import io
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import fast_usermode as fast
sys.path.pop(0)
RUN = "./run-native-qemu.sh"
BUILD = "./tools/build_fast_usermode.sh"


class FastTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name) / "VM files"
        self.stock = Path(tmp.name) / "unpacked/rootfs-nand/stock"
        self.env = dict(NAC_FAST_USERMODE_DIR=str(self.base),
                        NAC_FAST_ROOTFS=str(self.stock), NAC_ARCH="native")

    def call(self, *args, **env):
        return subprocess.run(args, cwd=ROOT, capture_output=True, text=True,
                              env={**os.environ, **self.env, **env}, timeout=10)

    def test_invalid(self):
        result = self.call(RUN, "--arch", "invalid")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Invalid --arch", result.stderr)

    def test_unbuilt(self):
        result = self.call(RUN, "--headless", "--arch", "fast-usermode")
        self.assertEqual(result.returncode, 1)
        self.assertIn(BUILD, result.stderr)
        self.assertIn("kernel", result.stderr)

    def test_environment(self):
        result = self.call(RUN, NAC_ARCH="fast-usermode")
        self.assertEqual(result.returncode, 1)
        self.assertIn(BUILD, result.stderr)
        result = self.call(RUN, "--arch", "native", "--help", NAC_ARCH="fast-usermode")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--savevm", result.stdout)

    def test_probe(self):
        result = self.call(sys.executable, "tools/fast_usermode.py", "--probe", "--json")
        report = json.loads(result.stdout)
        self.assertFalse(report["ready"])
        self.assertEqual(report["arch"], "fast-usermode")
        self.assertIsInstance(report["accel_available"], bool)
        self.assertIn(report["accel"], ("hvf", "kvm", "none"))
        self.assertTrue({"host_os", "host_arch", "display_note"} <= report.keys())
        self.assertIn(BUILD, report["build_hint"])
        self.assertTrue({"kernel", "initrd", "stock_hmi", "qemu_arm"} <= set(report["missing"]))
        for check in report["checks"]:
            self.assertEqual(set(check), {"name", "ok", "detail", "path"})

    def test_missing_ui_override_blocks_launch(self):
        missing = self.base / "missing-ui"
        result = self.call(sys.executable, "tools/fast_usermode.py", "--probe", "--json",
                           NAC_FAST_UI=str(missing))
        report = json.loads(result.stdout)
        self.assertIn("stock_ui", report["missing"])
        check = next(c for c in report["checks"] if c["name"] == "stock_ui")
        self.assertEqual(check["path"], str(missing.resolve()))

    def test_ui_fallback_requires_matching_hmi(self):
        home = self.base.parent
        extracted = home / "Documents/peugeot" / fast.UNPACKED
        reference = extracted / "rootfs-nand/ubifs-root" / fast.HMI
        local = self.stock.parent.parent / fast.UI_TREE
        with patch.object(Path, "home", return_value=home), patch.dict(os.environ, NAC_FAST_UI=""):
            for path in (self.stock / fast.HMI, reference):
                path.parent.mkdir(parents=True)
                path.write_bytes(b"same")
            self.assertEqual(fast.resolve_ui(self.stock), extracted / fast.UI_TREE)
            reference.write_bytes(b"different")
            self.assertEqual(fast.resolve_ui(self.stock), local)
            reference.write_bytes(b"same")
            local.mkdir(parents=True)
            self.assertEqual(fast.resolve_ui(self.stock), local)

    def dry_command(self, system, arch):
        for path in (self.base / "kernel", self.base / "initrd",
                     self.base / "runtime/qemu-arm", self.stock / fast.HMI):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"fixture")
        ui = self.stock.parent.parent / fast.UI_TREE
        (ui / fast.WELCOME).mkdir(parents=True, exist_ok=True)
        (ui / "HMIResources").mkdir(exist_ok=True)
        output = io.StringIO()
        with patch.dict(os.environ, self.env), patch.object(fast.platform, "system", return_value=system), \
                patch.object(fast.platform, "machine", return_value=arch), \
                patch.object(fast.shutil, "which", side_effect=lambda name: "/bin/" + name), \
                patch.object(fast.subprocess, "check_output", return_value="1"), \
                patch.object(os, "access", return_value=True), \
                patch.object(sys, "argv", ["fast", "run", "--dry-run"]), \
                contextlib.redirect_stdout(output):
            os.environ.pop("NAC_FAST_QEMU", None)
            self.assertTrue(fast.probe()["ready"])
            self.assertIn("No OpenGL/virgl", fast.probe()["display_note"])
            self.assertEqual(fast.main(), 0)
        cmd = shlex.split(output.getvalue())
        self.assertIn("/runtime/qemu-arm", cmd[cmd.index("-append") + 1])
        self.assertEqual(output.getvalue().count("readonly=on"), 3)
        self.assertIn("-snapshot", cmd)
        self.assertIn(f"path={ui.resolve()},mount_tag=ui,", output.getvalue())
        self.assertIn("127.0.0.1:0", cmd)
        return cmd

    def test_hvf(self):
        cmd = self.dry_command("Darwin", "arm64")
        self.assertEqual(cmd[0], "/bin/qemu-system-aarch64")
        self.assertIn("hvf", cmd)
        self.assertIn("coreaudio,id=sound", cmd)
        self.assertNotIn("virgl", " ".join(cmd))

    def test_kvm(self):
        for arch in ("x86_64", "aarch64"):
            cmd = self.dry_command("Linux", arch)
            self.assertEqual(cmd[0], "/bin/qemu-system-" + arch)
            self.assertIn("kvm", cmd)
            self.assertNotIn("-audiodev", cmd)

    def test_build(self):
        for script in (RUN, BUILD):
            self.assertEqual(self.call("bash", "-n", script).returncode, 0)
        for target in ("macos-hvf", "linux-kvm", "auto"):
            result = self.call(BUILD, "--target", target, "--dry-run", "--out-dir", str(self.base))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Linux 6.6", result.stdout)
        self.assertFalse(self.base.exists())
        self.assertEqual(self.call(BUILD, "--target", "bogus").returncode, 2)
        result = self.call(BUILD, "--check")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("MISSING", result.stdout)

    def test_staging(self):
        source = self.stock / fast.HMI
        source.parent.mkdir(parents=True)
        source.write_bytes(b"fixture")
        result = self.call(BUILD, NAC_FAST_KERNEL=str(source), NAC_FAST_INITRD=str(source),
                           NAC_FAST_QEMU_ARM=str(source))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.base / "runtime/qemu-arm").read_bytes(), b"fixture")

    def test_vnc_override_with_headless(self):
        for path in (self.base / "kernel", self.base / "initrd",
                     self.base / "runtime/qemu-arm", self.stock / fast.HMI):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"fixture")
        ui = self.stock.parent.parent / fast.UI_TREE
        (ui / fast.WELCOME).mkdir(parents=True, exist_ok=True)
        (ui / "HMIResources").mkdir(exist_ok=True)
        output = io.StringIO()
        env = {**self.env, "NAC_FAST_VNC": "127.0.0.1:5907"}
        with patch.dict(os.environ, env), patch.object(fast.platform, "system", return_value="Darwin"), \
                patch.object(fast.platform, "machine", return_value="arm64"), \
                patch.object(fast.shutil, "which", side_effect=lambda name: "/bin/" + name), \
                patch.object(fast.subprocess, "check_output", return_value="1"), \
                patch.object(os, "access", return_value=True), \
                patch.object(sys, "argv", ["fast", "run", "--dry-run", "--headless"]), \
                contextlib.redirect_stdout(output):
            os.environ.pop("NAC_FAST_QEMU", None)
            self.assertEqual(fast.main(), 0)
        cmd = shlex.split(output.getvalue())
        self.assertIn("-display", cmd)
        self.assertEqual(cmd[cmd.index("-display") + 1], "none")
        self.assertIn("-vnc", cmd)
        self.assertEqual(cmd[cmd.index("-vnc") + 1], "127.0.0.1:7")


if __name__ == "__main__":
    unittest.main()
