#!/usr/bin/env python3
"""Opt-in RAM-only packager for custom native-guest hook scripts.

Strictly opt-in: without ``--hook-dir`` (or ``NAC_GUEST_HOOK_DIR``) this tool
refuses to pack. It never starts QEMU, never writes firmware/NAND/eMMC/SWL,
and never edits shipped QML or binary bytes.

The overlay is a gzip newc cpio concatenated onto the stock initramfs by
Wave 2's ``run-native-qemu.sh`` integration. Guest files land under
``nac-full/`` so ``stage.sh`` copies:

  * ``nac-user-hooks.sh`` and ``user-hooks.env`` to ``/run/nac-full/``
  * packed user scripts to ``/run/nac-full/user-hooks/``
  * ``nac-user-hooks.service`` into the RAM systemd tree

The guest runner then stages validated scripts into RAM-only
``/run/nac-user-hooks/`` and executes them only after
``NAC_FULLOS_REPORT_DONE``.

vehicle_tested=false, installable=false, installability_verified=false.
"""
from __future__ import annotations

import argparse
import gzip
import os
import re
import stat
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUEST = ROOT / "emulator-rt/guest/stock-overlay/user-hooks"
RUNNER = GUEST / "nac-user-hooks.sh"
UNIT = GUEST / "nac-user-hooks.service"

NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,62}\.sh$")
MAX_BYTES = 65536
MAX_TOTAL = 262144
MAX_COUNT = 16
TIMEOUT_MIN = 1
TIMEOUT_MAX = 300
TIMEOUT_DEFAULT = 30
REPORT_WAIT_DEFAULT = 1800


class HookError(SystemExit):
    """Fail-closed packager error (exit 2)."""

    def __init__(self, message: str):
        super().__init__(f"native_guest_hooks: {message}")
        self.message = message


def _refuse(message: str) -> None:
    raise HookError(message)


def parse_timeout(raw: str | int | None, default: int = TIMEOUT_DEFAULT) -> int:
    if raw in (None, ""):
        return default
    try:
        value = int(raw, 10)
    except (TypeError, ValueError):
        _refuse(f"timeout must be an integer {TIMEOUT_MIN}..{TIMEOUT_MAX} (got {raw!r})")
    if not TIMEOUT_MIN <= value <= TIMEOUT_MAX:
        _refuse(f"timeout must be an integer {TIMEOUT_MIN}..{TIMEOUT_MAX} (got {value})")
    return value


def resolve_hook_dir(explicit: Path | None, env: dict | None = None) -> Path:
    env = os.environ if env is None else env
    raw = explicit if explicit is not None else env.get("NAC_GUEST_HOOK_DIR")
    if not raw:
        _refuse("opt-in required: pass --hook-dir or set NAC_GUEST_HOOK_DIR")
    path = Path(raw)
    if path.is_symlink():
        _refuse(f"hook dir must not be a symlink: {path}")
    if not path.is_dir():
        _refuse(f"hook dir is not a directory: {path}")
    return path.resolve()


def _is_within(child: Path, parent: Path) -> bool:
    try:
        child.relative_to(parent)
        return True
    except ValueError:
        return False


def validate_hook_dir(hook_dir: Path) -> list[tuple[str, bytes]]:
    """Return sorted (name, bytes) for every accepted script. Fail closed."""
    if hook_dir.is_symlink() or not hook_dir.is_dir():
        _refuse(f"hook dir is not a real directory: {hook_dir}")
    root = hook_dir.resolve()
    found: list[tuple[str, bytes]] = []
    total = 0
    try:
        entries = sorted(hook_dir.iterdir(), key=lambda p: p.name)
    except OSError as exc:
        _refuse(f"cannot list hook dir {hook_dir}: {exc}")
    for entry in entries:
        name = entry.name
        if name in (".", ".."):
            _refuse(f"rejected name {name!r}")
        if entry.is_symlink():
            _refuse(f"symlink rejected: {name}")
        if entry.is_dir():
            _refuse(f"subdirectory rejected: {name}")
        if not entry.is_file():
            _refuse(f"non-regular file rejected: {name}")
        if not NAME_RE.match(name):
            _refuse(f"name must match {NAME_RE.pattern}: {name}")
        resolved = entry.resolve()
        if not _is_within(resolved, root):
            _refuse(f"path escapes hook dir: {name}")
        info = entry.lstat()
        if not stat.S_ISREG(info.st_mode):
            _refuse(f"non-regular file rejected: {name}")
        size = info.st_size
        if size < 1 or size > MAX_BYTES:
            _refuse(f"size {size} outside 1..{MAX_BYTES}: {name}")
        data = entry.read_bytes()
        if len(data) != size:
            _refuse(f"size changed while reading: {name}")
        if b"\0" in data:
            _refuse(f"NUL byte rejected: {name}")
        total += size
        if total > MAX_TOTAL:
            _refuse(f"total size exceeds {MAX_TOTAL}")
        found.append((name, data))
        if len(found) > MAX_COUNT:
            _refuse(f"more than {MAX_COUNT} scripts")
    if not found:
        _refuse("hook dir contains no *.sh scripts")
    return found


def render_env(timeout: int, report_wait: int = REPORT_WAIT_DEFAULT) -> bytes:
    lines = (
        f"NAC_USER_HOOK_TIMEOUT={timeout}\n"
        f"NAC_USER_HOOK_REPORT_WAIT={report_wait}\n"
        f"NAC_USER_HOOK_MAX_BYTES={MAX_BYTES}\n"
        f"NAC_USER_HOOK_MAX_TOTAL={MAX_TOTAL}\n"
        f"NAC_USER_HOOK_MAX_COUNT={MAX_COUNT}\n"
    )
    return lines.encode("ascii")


def overlay(scripts: list[tuple[str, bytes]], timeout: int) -> bytes:
    """Build the RAM-only user-hooks overlay cpio bytes (gzip not applied)."""
    sys.path.insert(0, str(ROOT / "tools"))
    import stock_full_boot as stock  # noqa: PLC0415

    if not RUNNER.is_file() or not UNIT.is_file():
        _refuse(f"missing guest runner sources under {GUEST}")
    builder = stock.Builder()
    builder.add_dir("nac-full")
    builder.add_dir("nac-full/scripts")
    builder.add_file("nac-full/scripts/nac-user-hooks.sh", RUNNER.read_bytes(), 0o755)
    builder.add_file("nac-full/scripts/user-hooks.env", render_env(timeout), 0o644)
    builder.add_file("nac-full/scripts/with-user-hooks", b"1\n", 0o644)
    builder.add_dir("nac-full/scripts/user-hooks")
    for name, data in scripts:
        builder.add_file(f"nac-full/scripts/user-hooks/{name}", data, 0o755)
    builder.add_file(
        "nac-full/run/systemd/system/nac-user-hooks.service",
        UNIT.read_bytes(),
        0o644,
    )
    builder.add_symlink(
        "nac-full/run/systemd/system/nac-full-os.target.wants/nac-user-hooks.service",
        "../nac-user-hooks.service",
    )
    return builder.finish()


def member_names(raw: bytes) -> list[str]:
    sys.path.insert(0, str(ROOT / "tools"))
    import stock_full_boot as stock  # noqa: PLC0415

    return [rec["name"] for rec in stock.cpio_parse(raw) if rec["name"] != "TRAILER!!!"]


def pack(hook_dir: Path, timeout: int) -> tuple[bytes, list[tuple[str, bytes]]]:
    scripts = validate_hook_dir(hook_dir)
    return overlay(scripts, timeout), scripts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--overlay-out", type=Path,
                        help="gzip newc overlay path (required unless --validate-only)")
    parser.add_argument("--hook-dir", type=Path,
                        help="directory of user *.sh scripts (or NAC_GUEST_HOOK_DIR)")
    parser.add_argument("--timeout", default=None,
                        help=f"per-script timeout seconds {TIMEOUT_MIN}..{TIMEOUT_MAX} "
                             f"(default {TIMEOUT_DEFAULT}; or NAC_GUEST_HOOK_TIMEOUT)")
    parser.add_argument("--prepare-only", action="store_true",
                        help="validate, pack, list overlay members; never boot")
    parser.add_argument("--validate-only", action="store_true",
                        help="validate the hook dir and exit; write nothing")
    args = parser.parse_args(argv)

    env = os.environ
    timeout = parse_timeout(
        args.timeout if args.timeout is not None else env.get("NAC_GUEST_HOOK_TIMEOUT")
    )
    hook_dir = resolve_hook_dir(args.hook_dir, env)
    scripts = validate_hook_dir(hook_dir)

    if args.validate_only:
        print(f"NAC_USER_HOOKS_VALID n={len(scripts)} timeout={timeout} "
              f"dir={hook_dir}")
        for name, data in scripts:
            print(f"NAC_USER_HOOKS_SCRIPT name={name} bytes={len(data)}")
        return 0

    if args.overlay_out is None:
        parser.error("--overlay-out is required unless --validate-only")

    raw = overlay(scripts, timeout)
    args.overlay_out.parent.mkdir(parents=True, exist_ok=True)
    args.overlay_out.write_bytes(gzip.compress(raw, mtime=0))
    print(f"NAC_USER_HOOKS overlay={args.overlay_out} n={len(scripts)} "
          f"timeout={timeout} prepare_only={int(args.prepare_only)}")
    if args.prepare_only:
        for name in member_names(raw):
            print(f"NAC_USER_HOOKS_MEMBER {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
