"""Offline checks. Only --print-config and snapshot metadata inspection run."""
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import fast_mode as fast


class FastModeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name) / "golden image"
        self.qemu = Path(tmp.name) / "qemu"
        self.qemu.write_bytes(b"fixture")
        env = patch.dict(os.environ, NAC_QEMU=str(self.qemu), NAC_ASSETS=tmp.name)
        env.start()
        self.addCleanup(env.stop)

    def invoke(self, action, *options):
        output = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            code = fast.main([action, str(self.directory), *options])
        return code, output.getvalue()

    def test_prepare_dry(self):
        code, output = self.invoke("prepare", "--slot", "8", "--dry-run")
        self.assertEqual(code, 0, output)
        self.assertIn("NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=8", output)
        self.assertIn("sh tools/qemu_gate.sh ./run-native-qemu.sh --full", output)
        self.assertIn(f"--savevm '{self.directory}'", output)
        self.assertFalse(self.directory.exists())

    def test_libraries(self):
        root = self.directory.parent
        guest = root / "emulator-rt/guest"
        guest.mkdir(parents=True)
        with patch.object(fast, "ROOT", root):
            for flag, name in fast.LIBS.items():
                (guest / name).touch()
                self.assertNotIn(flag, fast.overrides(1))
                (guest / name).write_bytes(b"built")
                self.assertEqual(fast.overrides(1)[flag], "1")

    def test_run(self):
        code, output = self.invoke("run", "--dry-run", "--guest-hook", "my hooks",
                                   "--headless", "--scale", "2", "--slot", "10")
        self.assertEqual(code, 0, output)
        self.assertIn("NAC_QEMU_SLOT_PREF=10", output)
        self.assertIn(f"--loadvm '{self.directory}' --headless --scale 2 --guest-hook", output)
        self.assertIn(str(Path("my hooks").absolute()), output)
        self.assertIn("restores RAM", output)

    @patch.object(fast.subprocess, "run")
    def test_gate_and_exit_status(self, run):
        run.return_value.returncode = 0
        with patch.object(fast, "resolve", return_value=(["./run-native-qemu.sh"], "")):
            self.assertEqual(self.invoke("run")[0], 0)
        self.assertEqual(run.call_args.args[0][:2], ["sh", "tools/qemu_gate.sh"])
        self.assertEqual(run.call_args.kwargs["env"]["NAC_QEMU_SLOTS"], "10")

    @patch.object(fast.subprocess, "run")
    def test_save(self, run):
        self.directory.mkdir()
        (self.directory / "snapshot.json").write_text(json.dumps(
            {"topology": {"mem": "3G"}, "qemu": str(self.qemu)}))
        run.return_value.returncode = 7
        self.assertEqual(self.invoke("save")[0], 7)
        self.assertEqual(run.call_args.args[0], fast.SNAPSHOT + [
            "save", str(self.directory / "qmp"), "--mem", "3G", "--qemu", str(self.qemu)])

    def test_invalid_args(self):
        for option in ("--scale", "--slot"):
            with self.assertRaises(SystemExit):
                self.invoke("run", option, "0", "--dry-run")

    def test_missing(self):
        code, output = self.invoke("status")
        self.assertEqual(code, 2)
        self.assertIn("missing", output)

    def test_status_uses_current_config_and_hash(self):
        self.directory.mkdir()
        for disk in ("root.saved", "vuc.saved"):
            (self.directory / disk).touch()
        with patch.object(fast, "status", return_value=0) as inspect:
            self.invoke("status")
            config = inspect.call_args.args[1]
        fields = dict(word.split("=", 1) for word in config.split() if "=" in word)
        topology = {key: fields.get(key, "0") for key in fast.KEYS}
        manifest = {"state": "saved", "topology": topology,
                    "qemu_sha256": hashlib.sha256(self.qemu.read_bytes()).hexdigest()}
        (self.directory / "snapshot.json").write_text(json.dumps(manifest))
        code, output = self.invoke("status")
        self.assertEqual(code, 0, output)
        with patch.dict(os.environ, NAC_RT_SMP="2" if topology["smp"] != "2" else "3"):
            self.assertEqual(self.invoke("status")[0], 2)
        self.qemu.write_bytes(b"changed")
        self.assertEqual(self.invoke("status")[0], 2)

    def test_hosts(self):
        for host in ("Linux", "Darwin"):
            with patch.object(fast.platform, "system", return_value=host), \
                    patch.object(fast.shutil, "which", side_effect=["/bin/qemu-arm", None]) as which:
                _, output = self.invoke("status")
                if host == "Linux":
                    self.assertIn("/bin/qemu-arm", output)
                    self.assertIn("bwrap missing", output)
                else:
                    which.assert_not_called()
                    self.assertIn("macOS", output)
                    self.assertIn("Linux only", output)

    @patch.object(fast.subprocess, "run")
    def test_light_when_supported(self, run):
        run.return_value.returncode = 0
        code, output = self.invoke("prepare", "--dry-run")
        self.assertEqual(code, 0)
        self.assertIn("--full --light-no-nav --savevm", output)
        run.assert_called_once()
        self.assertEqual(run.call_args.args[0][-1], "--print-config")

    @patch.object(fast.subprocess, "run")
    def test_unrelated_config_error_stops_before_gate(self, run):
        run.return_value.returncode = 2
        run.return_value.stderr = "invalid memory"
        self.assertEqual(self.invoke("run")[0], 2)
        run.assert_called_once()
