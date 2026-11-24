#!/usr/bin/env python3
"""Apply Steprant's patch_fullscreen_plan.json to our extracted 44.07.33.32 rootfs files.
Verifies original sha256 pins, applies chunks at file offsets, verifies candidate sha256."""
import hashlib, json, shutil
from pathlib import Path

ROOT = Path("/Users/marko/Documents/peugeot")
ROOTFS = ROOT / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
PLAN = json.loads((ROOT / "repos/peugeot-nac-android-auto-fullscreen/patch_fullscreen_plan.json").read_text())
OUT = ROOT / "patched"
OUT.mkdir(exist_ok=True)

def sha(b): return hashlib.sha256(b).hexdigest()

ok = True
for f in PLAN["files"]:
    src = ROOTFS / f["source_path"]
    data = bytearray(src.read_bytes())
    orig = sha(data)
    match = orig == f["original_sha256"]
    print(f"{f['source_path']}: size={len(data)} (plan {f['size']}) orig_sha_match={match}")
    ok &= match and len(data) == f["size"]
    for ch in f["chunks"]:
        off, ln = ch["file_offset"], ch["length"]
        before = bytes(data[off:off+ln]).hex()
        assert before == ch["before_hex"], f"before mismatch at {off:#x}: {before[:32]}…"
        data[off:off+ln] = bytes.fromhex(ch["after_hex"])
        print(f"  chunk '{ch['label']}' @{off:#x} len {ln}: before OK, patched")
    cand = sha(data)
    cmatch = cand == f["candidate_sha256"]
    print(f"  candidate sha256 match={cmatch} ({cand})")
    ok &= cmatch
    dst = OUT / f["source_path"].replace("/", "__")
    dst.write_bytes(data)
    print(f"  wrote {dst}")

print("ALL PINS MATCH" if ok else "MISMATCH — do not deploy")
