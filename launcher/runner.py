# SPDX-License-Identifier: GPL-3.0-or-later
"""Command builder and host/asset status detection for the PSA NAC Emulator."""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
from typing import Mapping

from launcher.config import LauncherConfig, VALID_MEMORY_OPTIONS
from launcher.setup import validate_assets

REPO_ROOT = Path(__file__).resolve().parents[1]
FW_SUBDIR = Path("firmware") / "w4-44.07.33.32"


@dataclass(frozen=True)
class SetupStatus:
    """Detected readiness state for QEMU and firmware assets."""

    qemu_path: Path | None
    qemu_ready: bool
    firmware_path: Path | None
    firmware_ready: bool
    mode_label: str
    action_state: str  # "ready" | "missing_qemu" | "missing_firmware" | "setup_required"
    action_label: str
    firmware_issues: tuple[str, ...] = ()


def detect_qemu_binary(
    config_override: str = "",
    env: Mapping[str, str] | None = None,
    home: Path | None = None,
) -> Path | None:
    """Locate the native patched qemu-system-arm binary."""
    env_map = env if env is not None else os.environ
    home_dir = home if home is not None else Path.home()

    candidates: list[Path] = []
    if config_override:
        candidates.append(Path(config_override).expanduser())
    if env_map.get("NAC_QEMU"):
        candidates.append(Path(env_map["NAC_QEMU"]).expanduser())
    candidates.append(home_dir / "nac-qemu-native" / "qemu-system-arm")
    if env_map.get("NAC_QEMU_BIN"):
        candidates.append(Path(env_map["NAC_QEMU_BIN"]).expanduser())
    candidates.append(home_dir / "nac-qemu-native-vuc" / "qemu-system-arm")

    for cand in candidates:
        if cand.is_file() and os.access(cand, os.X_OK):
            return cand
    return None


def detect_firmware_dir(
    config_dir: str = "",
    env: Mapping[str, str] | None = None,
    repo_root: Path | None = None,
) -> Path | None:
    """Resolve the active firmware/assets directory if present."""
    env_map = env if env is not None else os.environ
    root = repo_root if repo_root is not None else REPO_ROOT

    if config_dir:
        cand = Path(config_dir).expanduser()
        if cand.is_dir():
            return cand
        return None

    env_assets = env_map.get("NAC_ASSETS", "").strip()
    if env_assets:
        cand = Path(env_assets).expanduser()
        if cand.is_dir():
            return cand

    if (root / FW_SUBDIR).is_dir():
        return root

    return None


def compute_mode_label(config: LauncherConfig) -> str:
    """Return the human-readable launch mode pill label."""
    if config.snapshot_dir and config.snapshot_mode in ("save", "load"):
        return "Snapshot"
    if config.light_mode:
        return "Light"
    return "Full OS"


def detect_setup_status(
    config: LauncherConfig,
    env: Mapping[str, str] | None = None,
    home: Path | None = None,
    repo_root: Path | None = None,
) -> SetupStatus:
    """Inspect QEMU binary and firmware directory to compute launcher state."""
    qemu_path = detect_qemu_binary(config.qemu_bin, env=env, home=home)
    fw_path = detect_firmware_dir(config.firmware_dir, env=env, repo_root=repo_root)
    validation = validate_assets(fw_path) if fw_path is not None else None
    qemu_ready = qemu_path is not None
    fw_ready = validation.ready if validation is not None else False
    firmware_issues = validation.issues if validation is not None else ()
    mode_label = compute_mode_label(config)

    if qemu_ready and fw_ready:
        action_state = "ready"
        action_label = "▶  Launch"
    elif not qemu_ready and not fw_ready:
        action_state = "setup_required"
        action_label = "Set up assets"
    elif not qemu_ready:
        action_state = "missing_qemu"
        action_label = "Build QEMU"
    else:
        action_state = "missing_firmware"
        action_label = "Set up assets"

    return SetupStatus(
        qemu_path=qemu_path,
        qemu_ready=qemu_ready,
        firmware_path=fw_path,
        firmware_ready=fw_ready,
        mode_label=mode_label,
        action_state=action_state,
        action_label=action_label,
        firmware_issues=firmware_issues,
    )


def list_guest_hooks(hook_dir: str) -> list[str]:
    """Return sorted *.sh hook filenames in the configured guest hook directory."""
    if not hook_dir:
        return []
    path = Path(hook_dir).expanduser()
    if not path.is_dir():
        return []
    return sorted(p.name for p in path.iterdir() if p.is_file() and p.suffix == ".sh")


def build_launch_command(
    config: LauncherConfig,
    base_env: Mapping[str, str] | None = None,
) -> tuple[list[str], dict[str, str]]:
    """Build the gated run-native-qemu.sh argv and environment dictionary."""
    cfg = config.normalized()
    argv = ["sh", "tools/qemu_gate.sh", "./run-native-qemu.sh", "--full"]

    using_snapshot = bool(cfg.snapshot_dir) and cfg.snapshot_mode in ("save", "load")

    if cfg.audio_live:
        argv.append("--audio-live")
    if cfg.light_mode and not using_snapshot:
        argv.append("--light")
    if cfg.headless:
        argv.append("--headless")
    elif cfg.fit_to_screen:
        argv.extend(["--scale", "2"])

    if cfg.memory in VALID_MEMORY_OPTIONS:
        argv.extend(["--mem", cfg.memory])

    if cfg.usb_mp3_dir:
        argv.extend(["--usb-mp3", cfg.usb_mp3_dir])
    if cfg.nav_map_img:
        argv.extend(["--nav-map", cfg.nav_map_img])
    if using_snapshot:
        flag = "--savevm" if cfg.snapshot_mode == "save" else "--loadvm"
        argv.extend([flag, cfg.snapshot_dir])
    if cfg.guest_hook_dir:
        argv.extend(["--guest-hook", cfg.guest_hook_dir])

    env = dict(base_env if base_env is not None else os.environ)
    if cfg.firmware_dir:
        env["NAC_ASSETS"] = cfg.firmware_dir
    if cfg.qemu_bin:
        env["NAC_QEMU"] = cfg.qemu_bin

    return argv, env


def build_qemu_command() -> list[str]:
    """Return the command to build the patched native QEMU binary."""
    return ["sh", "tools/build_qemu_native.sh"]
