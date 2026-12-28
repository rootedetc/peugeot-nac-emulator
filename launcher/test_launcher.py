# SPDX-License-Identifier: GPL-3.0-or-later
"""Headless unit tests for the PSA NAC Emulator launcher (no PySide6 required)."""

from __future__ import annotations

import os
from pathlib import Path
import stat
import tempfile
import unittest

from launcher.config import (
    LauncherConfig,
    load_config,
    reset_defaults,
    save_config,
)
from launcher.runner import (
    build_launch_command,
    build_qemu_command,
    compute_mode_label,
    detect_firmware_dir,
    detect_qemu_binary,
    detect_setup_status,
    list_guest_hooks,
)


def _make_executable(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)


class PatchManifestTests(unittest.TestCase):
    def test_patch_and_binary_must_both_match(self):
        from tools.qemu_manifest import manifest, warning, STAMP
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "patches").mkdir()
            (root / "build_qemu_native.sh").write_text('"$here/patches/a.patch"')
            patch = root / "patches/a.patch"
            patch.write_text("a")
            binary = root / "qemu-system-arm"
            binary.write_bytes(b"old")
            self.assertTrue(warning(root, binary))
            (root / STAMP).write_text(manifest(root, binary))
            self.assertFalse(warning(root, binary))
            binary.write_bytes(b"new")
            self.assertTrue(warning(root, binary))
            binary.write_bytes(b"old")
            patch.write_text("b")
            self.assertTrue(warning(root, binary))
            patch.unlink()
            self.assertTrue(warning(root, binary))


class ConfigPersistenceTests(unittest.TestCase):
    def test_load_missing_returns_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg = load_config(Path(tmp) / "missing.json")
            self.assertEqual(cfg, LauncherConfig())
            self.assertEqual(cfg.memory, "2G")
            self.assertTrue(cfg.audio_live)
            self.assertTrue(cfg.fit_to_screen)
            self.assertFalse(cfg.light_mode)
            self.assertFalse(cfg.headless)

    def test_save_and_reload_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg_path = Path(tmp) / "config.json"
            original = LauncherConfig(
                firmware_dir="/opt/nac-assets",
                usb_mp3_dir="/tmp/music",
                nav_map_img="/tmp/map.img",
                snapshot_dir="/tmp/snap",
                snapshot_mode="load",
                guest_hook_dir="/tmp/hooks",
                audio_live=False,
                light_mode=True,
                fit_to_screen=False,
                headless=True,
                memory="4G",
            )
            save_config(original, cfg_path)
            loaded = load_config(cfg_path)
            self.assertEqual(loaded, original)

    def test_invalid_values_normalize_safely(self) -> None:
        cfg = LauncherConfig(memory="99G", snapshot_mode="bogus").normalized()
        self.assertEqual(cfg.memory, "2G")
        self.assertEqual(cfg.snapshot_mode, "off")

    def test_corrupt_json_falls_back_to_defaults(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg_path = Path(tmp) / "config.json"
            cfg_path.write_text("{not valid json", encoding="utf-8")
            self.assertEqual(load_config(cfg_path), LauncherConfig())

    def test_reset_defaults_overwrites_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg_path = Path(tmp) / "config.json"
            save_config(LauncherConfig(memory="4G", headless=True), cfg_path)
            reset = reset_defaults(cfg_path)
            self.assertEqual(reset, LauncherConfig())
            self.assertEqual(load_config(cfg_path), LauncherConfig())


class CommandBuilderTests(unittest.TestCase):
    def test_default_command(self) -> None:
        argv, env = build_launch_command(
            LauncherConfig(firmware_dir="/data/fw"), base_env={}
        )
        self.assertEqual(
            argv,
            [
                "sh",
                "tools/qemu_gate.sh",
                "./run-native-qemu.sh",
                "--full",
                "--audio-live",
                "--scale",
                "2",
                "--mem",
                "2G",
            ],
        )
        self.assertEqual(env.get("NAC_ASSETS"), "/data/fw")

    def test_all_optional_flags(self) -> None:
        cfg = LauncherConfig(
            firmware_dir="/data/fw",
            usb_mp3_dir="/data/mp3",
            nav_map_img="/data/nav.img",
            snapshot_dir="/data/snap",
            snapshot_mode="save",
            guest_hook_dir="/data/hooks",
            qemu_bin="/custom/qemu-system-arm",
            audio_live=True,
            light_mode=True,  # suppressed when snapshot is active
            fit_to_screen=True,
            headless=False,
            memory="4G",
        )
        argv, env = build_launch_command(cfg, base_env={})
        self.assertIn("--audio-live", argv)
        self.assertNotIn("--light", argv)
        self.assertIn("--scale", argv)
        self.assertIn("--usb-mp3", argv)
        self.assertIn("/data/mp3", argv)
        self.assertIn("--nav-map", argv)
        self.assertIn("/data/nav.img", argv)
        self.assertIn("--savevm", argv)
        self.assertIn("/data/snap", argv)
        self.assertIn("--guest-hook", argv)
        self.assertIn("/data/hooks", argv)
        self.assertEqual(env.get("NAC_ASSETS"), "/data/fw")
        self.assertEqual(env.get("NAC_QEMU"), "/custom/qemu-system-arm")

    def test_headless_omits_scale_and_light_applies_without_snapshot(self) -> None:
        cfg = LauncherConfig(
            audio_live=False,
            light_mode=True,
            fit_to_screen=True,
            headless=True,
            memory="1G",
        )
        argv, _ = build_launch_command(cfg, base_env={})
        self.assertIn("--light", argv)
        self.assertIn("--headless", argv)
        self.assertNotIn("--scale", argv)
        self.assertNotIn("--audio-live", argv)
        self.assertIn("1G", argv)

    def test_loadvm_flag(self) -> None:
        cfg = LauncherConfig(snapshot_dir="/data/snap", snapshot_mode="load")
        argv, _ = build_launch_command(cfg, base_env={})
        self.assertIn("--loadvm", argv)
        self.assertIn("/data/snap", argv)

    def test_build_qemu_command(self) -> None:
        self.assertEqual(build_qemu_command(), ["sh", "tools/build_qemu_native.sh"])


class StatusDetectionTests(unittest.TestCase):
    def test_missing_both_returns_setup_required(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            status = detect_setup_status(
                LauncherConfig(),
                env={},
                home=Path(tmp) / "home",
                repo_root=Path(tmp) / "repo",
            )
            self.assertFalse(status.qemu_ready)
            self.assertFalse(status.firmware_ready)
            self.assertEqual(status.action_state, "setup_required")
            self.assertEqual(status.action_label, "Setup Required")
            self.assertEqual(status.mode_label, "Full OS")

    def test_missing_qemu_only_prompts_build_qemu(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fw = Path(tmp) / "assets"
            fw.mkdir()
            status = detect_setup_status(
                LauncherConfig(firmware_dir=str(fw)),
                env={},
                home=Path(tmp) / "home",
                repo_root=Path(tmp) / "repo",
            )
            self.assertFalse(status.qemu_ready)
            self.assertTrue(status.firmware_ready)
            self.assertEqual(status.action_state, "missing_qemu")
            self.assertEqual(status.action_label, "Build QEMU")

    def test_missing_firmware_only_prompts_select_firmware(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            _make_executable(home / "nac-qemu-native" / "qemu-system-arm")
            status = detect_setup_status(
                LauncherConfig(),
                env={},
                home=home,
                repo_root=Path(tmp) / "repo",
            )
            self.assertTrue(status.qemu_ready)
            self.assertFalse(status.firmware_ready)
            self.assertEqual(status.action_state, "missing_firmware")
            self.assertEqual(status.action_label, "Select Firmware")

    def test_ready_when_both_present(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            qemu = home / "nac-qemu-native" / "qemu-system-arm"
            _make_executable(qemu)
            fw = Path(tmp) / "assets"
            fw.mkdir()
            status = detect_setup_status(
                LauncherConfig(firmware_dir=str(fw), light_mode=True),
                env={},
                home=home,
                repo_root=Path(tmp) / "repo",
            )
            self.assertTrue(status.qemu_ready)
            self.assertTrue(status.firmware_ready)
            self.assertEqual(status.qemu_path, qemu)
            self.assertEqual(status.firmware_path, fw)
            self.assertEqual(status.action_state, "ready")
            self.assertEqual(status.mode_label, "Light")

    def test_detect_qemu_and_firmware_from_env(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            qemu = Path(tmp) / "custom-qemu"
            _make_executable(qemu)
            fw = Path(tmp) / "env-fw"
            fw.mkdir()
            env = {"NAC_QEMU": str(qemu), "NAC_ASSETS": str(fw)}
            self.assertEqual(
                detect_qemu_binary(env=env, home=Path(tmp) / "empty"), qemu
            )
            self.assertEqual(
                detect_firmware_dir(env=env, repo_root=Path(tmp) / "empty"), fw
            )

    def test_mode_labels(self) -> None:
        self.assertEqual(compute_mode_label(LauncherConfig()), "Full OS")
        self.assertEqual(compute_mode_label(LauncherConfig(light_mode=True)), "Light")
        self.assertEqual(
            compute_mode_label(
                LauncherConfig(snapshot_dir="/tmp/snap", snapshot_mode="save")
            ),
            "Snapshot",
        )

    def test_list_guest_hooks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            (d / "02-second.sh").write_text("#!/bin/sh\n", encoding="utf-8")
            (d / "01-first.sh").write_text("#!/bin/sh\n", encoding="utf-8")
            (d / "README.txt").write_text("ignore", encoding="utf-8")
            self.assertEqual(
                list_guest_hooks(str(d)), ["01-first.sh", "02-second.sh"]
            )
            self.assertEqual(list_guest_hooks(""), [])
            self.assertEqual(list_guest_hooks(os.path.join(tmp, "nope")), [])


if __name__ == "__main__":
    unittest.main()
