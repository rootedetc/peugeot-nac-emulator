#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Entry point for the PSA NAC Wave 4 Emulator desktop launcher."""

from __future__ import annotations

import sys
from pathlib import Path

# Allow running directly as `python3 launcher/main.py` from the repo root.
_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))


def main(argv: list[str] | None = None) -> int:
    try:
        from launcher.app import run_app
    except ImportError as exc:
        print(
            "PSA NAC Emulator launcher requires PySide6.\n"
            "Install it with:\n"
            "  python3 -m pip install -r launcher/requirements.txt\n"
            f"(Import error: {exc})",
            file=sys.stderr,
        )
        return 1
    return run_app(argv if argv is not None else sys.argv)


if __name__ == "__main__":
    raise SystemExit(main())
