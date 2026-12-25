#!/usr/bin/env python3
"""Locate keg-only Homebrew e2fsprogs tools without requiring them on PATH.

macOS Homebrew installs e2fsprogs as keg-only, so ``mkfs.ext4``, ``mke2fs``
and ``debugfs`` live under ``/opt/homebrew/opt/e2fsprogs/sbin`` (Apple
Silicon) or ``/usr/local/opt/e2fsprogs/sbin`` (Intel) and are invisible to
``shutil.which`` unless the operator prepends that directory. Callers keep
their existing graceful degradation when the tool is absent.
"""

from __future__ import annotations

import os
import shutil

HOMEBREW_E2FSPROGS_SBIN = (
    "/opt/homebrew/opt/e2fsprogs/sbin",
    "/usr/local/opt/e2fsprogs/sbin",
)
# Debian/Ubuntu install mkfs.ext4/debugfs in /usr/sbin (and /sbin on older
# layouts). A non-root PATH often omits those directories, so shutil.which
# misses a package that is actually installed.
LINUX_E2FSPROGS_SBIN = (
    "/usr/sbin",
    "/sbin",
    "/usr/local/sbin",
)


def _is_executable(path: str) -> bool:
    return bool(path) and os.path.isfile(path) and os.access(path, os.X_OK)


def search_dirs(extra_dirs=None) -> tuple:
    """PATH is tried first by ``find_e2fs_tool``; these are the fallbacks."""
    dirs = []
    env = os.environ.get("NAC_E2FSPROGS_SBIN")
    if env:
        dirs.append(env)
    if extra_dirs:
        dirs.extend(extra_dirs)
    dirs.extend(HOMEBREW_E2FSPROGS_SBIN)
    dirs.extend(LINUX_E2FSPROGS_SBIN)
    seen = set()
    ordered = []
    for directory in dirs:
        if directory and directory not in seen:
            seen.add(directory)
            ordered.append(directory)
    return tuple(ordered)


def find_e2fs_tool(name: str, extra_dirs=None) -> str | None:
    """Return an executable path for ``name``, or None when it is absent."""
    found = shutil.which(name)
    if found:
        return found
    for directory in search_dirs(extra_dirs):
        candidate = os.path.join(directory, name)
        if _is_executable(candidate):
            return candidate
    return None
