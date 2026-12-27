"""Offline --full flag composability for the native Cocoa/SDL2 launcher.

No QEMU boot: --print-config resolves flags, and fail-closed checks run
before overlay packing. vehicle_tested=false.
"""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LAUNCHER = REPO / "run-native-qemu.sh"


def clean_env(**extra):
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("NAC_STOCK_", "NAC_NATIVE_", "NAC_GAL2D"))}
    env.pop("NAC_QEMU_GATE_HELD", None)
    env.update(extra)
    return env


def run_launcher(*args, **extra):
    return subprocess.run(
        ["sh", str(LAUNCHER), *args],
        cwd=str(REPO), env=clean_env(**extra),
        capture_output=True, text=True, timeout=60)


def config(*args, **extra):
    res = run_launcher(*args, "--print-config", **extra)
    if res.returncode != 0:
        raise AssertionError("rc=%s stderr=%s" % (res.returncode, res.stderr))
    line = [ln for ln in res.stdout.splitlines()
            if ln.startswith("NAC_NATIVE_CONFIG ")]
    if len(line) != 1:
        raise AssertionError(res.stdout)
    parsed = dict(part.split("=", 1) for part in line[0].split()[1:])
    return parsed, res.stdout


class FullLauncherComposeTests(unittest.TestCase):
    def test_full_composes_media_audio_map_scale_and_guest_hook(self):
        with tempfile.TemporaryDirectory() as tmp:
            hooks = Path(tmp) / "hooks"
            hooks.mkdir()
            for backend in ("cocoa", "sdl"):
                with self.subTest(backend=backend):
                    cfg, out = config(
                        "--full", "--display", backend, "--scale", "2",
                        "--audio-live", "--usb-mp3", "./music",
                        "--nav-map", "./map.img", "--guest-hook", str(hooks),
                        "--savevm", "/tmp/nac-full-compose")
                    for feature in ("vcar", "hmi_apps", "connectivity_mocks",
                                    "radio_mock", "audio_live", "usb_mp3",
                                    "nav_map", "guest_hook"):
                        self.assertEqual(cfg[feature], "1", feature)
                    self.assertEqual(cfg["full"], "1")
                    self.assertEqual(cfg["snapshot"], "savevm")
                    self.assertEqual(cfg["scale"], "2")
                    self.assertIn("NAC_NATIVE_WINDOW title=", out)
                    self.assertIn("--full", out)
                    if backend == "cocoa":
                        self.assertEqual(cfg["window"], "Cocoa")
                        self.assertIn("Cocoa", out)
                    else:
                        self.assertEqual(cfg["window"], "SDL2")
                        self.assertEqual(cfg["fullscreen"], "1")

    def test_headless_full_keeps_witness_safe_defaults(self):
        cfg, out = config("--full", "--headless", "--scale", "2")
        self.assertEqual(cfg["display"], "none")
        self.assertEqual(cfg["boot_splash"], "0")
        self.assertEqual(cfg["window"], "headless")
        self.assertEqual(cfg["full"], "1")
        self.assertIn("backend=headless", out)

    def test_print_config_does_not_require_media_paths(self):
        cfg, _ = config("--full", "--headless", "--usb-mp3", "/no/such/mp3",
                        "--nav-map", "/no/such/map.img",
                        "--guest-hook", "/no/such/hooks")
        self.assertEqual(cfg["usb_mp3"], "1")
        self.assertEqual(cfg["nav_map"], "1")
        self.assertEqual(cfg["guest_hook"], "1")

    def test_fail_closed_guest_hook_and_snapshot_dirs(self):
        with tempfile.TemporaryDirectory() as tmp:
            existing = Path(tmp) / "snap"
            existing.mkdir()
            hook_file = Path(tmp) / "hook.sh"
            hook_file.write_text("echo no\n")
            cases = (
                (["--full", "--headless", "--prepare-only",
                  "--guest-hook", "/no/such/nac-hooks"],
                 "--guest-hook directory not found"),
                (["--full", "--headless", "--prepare-only",
                  "--guest-hook", str(hook_file)],
                 "--guest-hook directory not found"),
                (["--full", "--headless", "--prepare-only",
                  "--savevm", str(existing)],
                 "--savevm directory already exists"),
                (["--full", "--headless", "--prepare-only",
                  "--loadvm", str(Path(tmp) / "missing-snap")],
                 "--loadvm snapshot directory missing"),
            )
            for args, needle in cases:
                with self.subTest(args=args):
                    res = run_launcher(*args)
                    self.assertEqual(res.returncode, 2, (args, res.stderr))
                    self.assertIn(needle, res.stderr)

    def test_help_covers_window_title_inspect_and_slot_quick_buttons(self):
        res = run_launcher("--help")
        self.assertEqual(res.returncode, 0, res.stderr)
        for token in ("--full", "--guest-hook", "--savevm", "--loadvm",
                      "inspect", "Cocoa", "SDL2", "--slot N",
                      "nac_quick_buttons.py", "vehicle_tested=false",
                      "installable=false", "installability_verified=false"):
            self.assertIn(token, res.stdout)

    def test_launcher_source_sets_qemu_name_and_loadvm_inspect(self):
        text = LAUNCHER.read_text()
        self.assertIn('-name "$window_title"', text)
        self.assertIn("NAC_NATIVE_WINDOW title=", text)
        self.assertIn("native_snapshot.py inspect", text)
        self.assertIn("print_quick_button_hint", text)
        self.assertIn("tools/nac_quick_buttons.py --slot", text)


if __name__ == "__main__":
    unittest.main()
