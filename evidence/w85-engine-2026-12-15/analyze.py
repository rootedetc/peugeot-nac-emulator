"""From this directory, pass the private probe directory as argv[1]."""

import csv
import json
from pathlib import Path
import re
import runpy
import sys
from collections import Counter

root = Path(sys.argv[1])
console = (root / "witness/console.log").read_bytes()
matches = list(re.finditer(rb"ENG85 ([GCBF])((?: [0-9a-f]{8}){17})", console))
assert len(matches) == console.count(b"ENG85 ")
records = []
for m in matches:
    kind = m[1].decode()
    thread, pc, engine, slot, mask, *coords = [int(s, 16) for s in m[2].split()]
    if not records:
        assert kind == "G" and slot and engine and thread
        identity = (thread, engine)
        base = pc - 0x16164
    assert (thread, engine) == identity
    assert mask == dict(G=0, C=1, B=3, F=7)[kind]
    assert pc - base == dict(G=0x16164, C=0x571C, B=0x5900, F=0x6A64)[kind]
    rects = [
        " ".join(map(str, coords[i * 4 : i * 4 + 4])) if mask & (1 << i) else ""
        for i in range(3)
    ]
    records.append([m.start(), kind, "T1", "E1", hex(pc - base - 4), *rects])
with open("calls.csv", "w") as stream:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow("console_byte api thread engine callsite clip dst sub".split())
    writer.writerows(records)
print(Counter((r[1], r[5], r[6].split()[1] if r[6] else "") for r in records))
rows = runpy.run_path("../w83-filter-damage-2026-12-15/compare.py")["rows"]
with open("frames.csv", "w") as stream:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(
        "run frame cur_before cur_after left centre right centre_rgb_sha256 png_sha256".split()
    )
    summary = rows(root, "strict", writer)
assert (root / "released").exists() and not (root / "builds").read_bytes()
assert (
    b"rootfs-sd.img,if=none,id=nacroot,format=raw,snapshot=on"
    in (root / "argv").read_bytes()
)
Path("summary.json").write_text(json.dumps(summary, indent=2) + "\n")
