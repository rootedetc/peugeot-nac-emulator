#!/usr/bin/env python3
"""Resolve the gitignored firmware assets across checkouts.

firmware/w4-44.07.33.32/ is not in git (size + proprietary bytes; see
ASSETS.md): the primary checkout holds the tree, and secondary worktrees
point NAC_ASSETS at that checkout. Consumers resolve a checkout-relative
asset path against $NAC_ASSETS first and the worktree second — the same
convention tests/test_nac_gal_soft2d.py and tools/build_gal_shim_overlay.py
already use — so one suite and one set of lanes runs in both. When
NAC_ASSETS is set it wins: it is the explicit statement of where the
assets live. Nothing here writes anything.
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FW_REL = Path('firmware/w4-44.07.33.32')


def roots():
    """Checkout roots that may hold the firmware tree, most specific first."""
    out = []
    env = os.environ.get('NAC_ASSETS')
    if env:
        out.append(Path(env))
    out.append(ROOT)
    return out


def find(rel):
    """First existing candidate for a checkout-relative path, else None."""
    for root in roots():
        cand = root / rel
        if cand.exists():
            return cand
    return None


def require(rel):
    """find(rel), or the worktree path so a missing asset still names where
    it was expected (error messages and skip reasons stay actionable)."""
    return find(rel) or (ROOT / rel)


def fw_root():
    """The checkout root holding the firmware tree.

    All emulator assets (kernel, dtbs, initramfs, rootfs-sd.img, unpacked
    rootfs) must come from ONE tree, so callers take the whole tree from
    this root rather than mixing per-file candidates. Falls back to the
    worktree when no candidate holds the tree, so missing-asset errors
    still name the expected worktree path.
    """
    for root in roots():
        if (root / FW_REL).is_dir():
            return root
    return ROOT
