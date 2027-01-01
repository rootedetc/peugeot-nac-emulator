# SPDX-License-Identifier: GPL-3.0-or-later
"""Authorized-input asset validation and helper invocation for the Python launcher."""

from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
import shutil
from typing import Any

FW_REL = Path("firmware/w4-44.07.33.32")
AUTO_REL = Path("extract/SWL/001315031692686757/Firmware/AUTO")
BOOT_IMAGES = (
    "rootfs-sd.img",
    "zImage",
    "board-rt.dtb",
    "board-headless.dtb",
    "earlyaudio-dynamic-emmc.cpio",
)
ROOTFS_FILES = (
    "bin/busybox",
    "lib/libc.so.6",
    "lib/libdl.so.2",
    "usr/lib/libdbus-1.so.3",
)


@dataclass(frozen=True)
class ValidationReport:
    assets: Path
    ready: bool
    issues: tuple[str, ...]
    warnings: tuple[str, ...]


def _nonempty(path: Path) -> bool:
    try:
        return path.is_file() and path.stat().st_size > 0
    except OSError:
        return False


def validate_assets(assets: Path) -> ValidationReport:
    """Return launch-blocking issues instead of treating any directory as ready."""
    assets = Path(assets).expanduser()
    firmware = assets / FW_REL
    issues: list[str] = []
    warnings: list[str] = []
    if not firmware.is_dir():
        issues.append(f"missing {firmware}")
    for name in BOOT_IMAGES:
        path = firmware / "emulator/images" / name
        if not _nonempty(path):
            issues.append(f"missing or empty boot artifact: {path}")
    initrd = assets / "emulator-rt/images/rt-stock-full.cpio.gz"
    if not _nonempty(initrd):
        issues.append(
            f"missing runtime initramfs: {initrd} "
            "(import a prepared emulator-rt or build it with the project tools)"
        )
    rootfs = firmware / "unpacked/rootfs-nand/ubifs-root"
    for relative in ROOTFS_FILES:
        path = rootfs / relative
        if not _nonempty(path):
            issues.append(f"missing unpacked rootfs file: {path}")
    auto = firmware / AUTO_REL
    for relative in (
        "1010110/NAC_B2/OVIP/readwrite-data.tar.gz",
        "Universes/ui-app-data-resource.tar.gz",
    ):
        path = auto / relative
        if not _nonempty(path):
            issues.append(f"missing runtime data archive: {path}")
    pixel_archive = auto / "Universes/ui-pixel-hd.tar.gz"
    staged_pixel = assets / "emulator-rt/guest/assets/pixel-whd/FOND_trame_whd.png"
    staged_ambiance = assets / "emulator-rt/guest/assets/pixel-ambiance/FOND_Utilitaires.png"
    if not _nonempty(pixel_archive) and not (
        _nonempty(staged_pixel) and _nonempty(staged_ambiance)
    ):
        issues.append(
            "missing Pixel artwork: provide ui-pixel-hd.tar.gz or the staged "
            "pixel-whd/pixel-ambiance fallback"
        )
    zig = assets / "tools/zig/zig"
    if not _nonempty(zig):
        warnings.append(f"Zig 0.14.1 is not staged at {zig}; runtime rebuilds may require it")
    return ValidationReport(assets, not issues, tuple(issues), tuple(warnings))


def find_prepare_binary(repo_root: Path) -> Path | None:
    """Locate the native helper in a source checkout or packaged app."""
    candidates: list[Path] = []
    override = os.environ.get("NAC_PREPARE_BIN", "").strip()
    if override:
        candidates.append(Path(override).expanduser())
    candidates.extend(
        (
            repo_root / "launcher-rs/target/release/psa-nac-prepare-assets",
            repo_root / "launcher-rs/target/debug/psa-nac-prepare-assets",
        )
    )
    which = shutil.which("psa-nac-prepare-assets")
    if which:
        candidates.append(Path(which))
    for candidate in candidates:
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return candidate
    return None


def prepare_command(
    binary: Path,
    source: Path,
    output: Path,
    runtime_source: Path,
) -> list[str]:
    return [
        str(binary),
        "prepare",
        "--source",
        str(Path(source).expanduser()),
        "--output",
        str(Path(output).expanduser()),
        "--runtime-source",
        str(Path(runtime_source).expanduser()),
        "--json",
    ]


def parse_report(payload: str) -> dict[str, Any]:
    """Parse the helper's JSON report and reject malformed success output."""
    report = json.loads(payload)
    if not isinstance(report, dict) or not isinstance(report.get("validation"), dict):
        raise ValueError("helper returned no validation report")
    return report


def find_pipeline_script(repo_root: Path) -> Path | None:
    """Locate tools/prepare_from_update.py in a source checkout."""
    override = os.environ.get("NAC_PIPELINE_SCRIPT", "").strip()
    candidates: list[Path] = []
    if override:
        candidates.append(Path(override).expanduser())
    candidates.append(repo_root / "tools/prepare_from_update.py")
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


def online_pipeline_command(
    script: Path,
    base: Path,
    output: Path,
    *,
    force: bool = False,
) -> list[str]:
    """Build the command for the online official-update pipeline."""
    python = os.environ.get("NAC_PYTHON", "python3")
    command = [
        python,
        str(script),
        "all",
        "--base",
        str(Path(base).expanduser()),
        "--output",
        str(Path(output).expanduser()),
    ]
    if force:
        command.append("--force")
    return command


def online_status_command(script: Path, base: Path) -> list[str]:
    """Build the command for the online pipeline status check."""
    python = os.environ.get("NAC_PYTHON", "python3")
    return [
        python,
        str(script),
        "status",
        "--base",
        str(Path(base).expanduser()),
        "--json",
    ]
