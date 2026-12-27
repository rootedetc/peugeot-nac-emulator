# SPDX-License-Identifier: GPL-3.0-or-later
"""Persistent configuration for the PSA NAC Emulator launcher."""

from __future__ import annotations

from dataclasses import asdict, dataclass, fields
import json
from pathlib import Path
from typing import Any

VALID_MEMORY_OPTIONS = ("1G", "2G", "4G")
VALID_SNAPSHOT_MODES = ("off", "save", "load")


def default_config_path() -> Path:
    """Return the default user config file path."""
    return Path.home() / ".config" / "psa-nac-emulator" / "config.json"


@dataclass
class LauncherConfig:
    """Serializable launcher settings."""

    firmware_dir: str = ""
    usb_mp3_dir: str = ""
    nav_map_img: str = ""
    snapshot_dir: str = ""
    snapshot_mode: str = "off"  # "off" | "save" | "load"
    guest_hook_dir: str = ""
    qemu_bin: str = ""
    audio_live: bool = True
    light_mode: bool = False
    fit_to_screen: bool = True
    headless: bool = False
    memory: str = "2G"

    def normalized(self) -> "LauncherConfig":
        """Return a copy with validated/normalized values."""
        mem = self.memory if self.memory in VALID_MEMORY_OPTIONS else "2G"
        snap_mode = (
            self.snapshot_mode
            if self.snapshot_mode in VALID_SNAPSHOT_MODES
            else "off"
        )
        return LauncherConfig(
            firmware_dir=str(self.firmware_dir or "").strip(),
            usb_mp3_dir=str(self.usb_mp3_dir or "").strip(),
            nav_map_img=str(self.nav_map_img or "").strip(),
            snapshot_dir=str(self.snapshot_dir or "").strip(),
            snapshot_mode=snap_mode,
            guest_hook_dir=str(self.guest_hook_dir or "").strip(),
            qemu_bin=str(self.qemu_bin or "").strip(),
            audio_live=bool(self.audio_live),
            light_mode=bool(self.light_mode),
            fit_to_screen=bool(self.fit_to_screen),
            headless=bool(self.headless),
            memory=mem,
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self.normalized())

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "LauncherConfig":
        valid_names = {f.name for f in fields(cls)}
        filtered = {k: v for k, v in data.items() if k in valid_names}
        return cls(**filtered).normalized()


def load_config(path: Path | None = None) -> LauncherConfig:
    """Load launcher config from disk, returning defaults if absent or invalid."""
    cfg_path = path or default_config_path()
    if not cfg_path.is_file():
        return LauncherConfig()
    try:
        raw = json.loads(cfg_path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            return LauncherConfig()
        return LauncherConfig.from_dict(raw)
    except (OSError, json.JSONDecodeError, TypeError, ValueError):
        return LauncherConfig()


def save_config(config: LauncherConfig, path: Path | None = None) -> Path:
    """Persist launcher config atomically to disk."""
    cfg_path = path or default_config_path()
    cfg_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = cfg_path.with_suffix(".json.tmp")
    payload = json.dumps(config.to_dict(), indent=2, sort_keys=True) + "\n"
    tmp_path.write_text(payload, encoding="utf-8")
    tmp_path.replace(cfg_path)
    return cfg_path


def reset_defaults(path: Path | None = None) -> LauncherConfig:
    """Reset settings to defaults and save if a path is provided."""
    cfg = LauncherConfig()
    if path is not None:
        save_config(cfg, path)
    return cfg
