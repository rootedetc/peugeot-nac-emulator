#!/usr/bin/env python3
"""extract_gal_fmt_table.py — build-time companion for the Wave 61 software
libGAL (emulator-rt/guest-src/nac_gal_soft2d.c).

The committed C source carries the 72 gceSURF_FORMAT descriptors ONLY as a
clean, documented scalar table (GOALS.md §4 bars firmware-derived binaries
in git — no firmware byte blob is committed anywhere in this lane).  This
tool is the offline bridge to the read-only firmware tree:

  --verify   reconstruct the descriptors from the committed scalar table
             (parsed from nac_gal_soft2d.c) and compare them, scalar for
             scalar, against the shipped libGAL's own static table
             (lookup helper @0x362aa898, table base @0x3631635c).  Read-only;
             exits non-zero on any mismatch.

  --exact <out.h>
             emit a byte-exact descriptor header (verbatim 100-byte rows
             with the three pointer words zeroed + the name/sub-table meta)
             for a NAC_GAL_FMT_EXACT_HEADER parity build.  The output is a
             BUILD PRODUCT derived from firmware bytes: it must go to a
             gitignored path (default emulator-rt/build/) and must never be
             committed.

Both modes need the firmware tree (firmware/w4-44.07.33.32/...); nothing here
writes to any firmware/NAND/eMMC/SWL path.

Honesty: vehicle_tested=false · installable=false ·
installability_verified=false.
"""

import argparse
import hashlib
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "emulator-rt" / "guest-src" / "nac_gal_soft2d.c"
SHIPPED_LIBGAL = (ROOT / "firmware" / "w4-44.07.33.32" / "unpacked" /
                  "rootfs-nand" / "ubifs-root" / "usr" / "lib" / "libGAL.so")

TABLE_BASE = 0x3631635C        # static descriptor table (verified)
GROUPS = {1: (0, 3), 2: (3, 26), 3: (29, 26), 4: (55, 17)}  # base index/count


def load_shipped(path):
    data = path.read_bytes()
    expected = "3bc05cc3ab043eedc6047ac7a599a681eec9b580b13f5e99ee47a77504f4af71"
    if hashlib.sha256(data).hexdigest() != expected:
        sys.exit(f"unsupported stock libGAL.so at {path}, expected SHA-256 {expected}")
    e_phoff, = struct.unpack_from("<I", data, 0x1C)
    e_phentsize, e_phnum = struct.unpack_from("<HH", data, 0x2A)
    segs = []
    for i in range(e_phnum):
        o = e_phoff + i * e_phentsize
        p_type, p_offset, p_vaddr, _, p_filesz, _ = struct.unpack_from("<6I", data, o)
        if p_type == 1:
            segs.append((p_vaddr, p_offset, p_filesz))

    def v2f(v):
        for va, off, sz in segs:
            if va <= v < va + sz:
                return off + (v - va)
        raise ValueError(f"vaddr {v:#x} not mapped")

    def w(v):
        return struct.unpack_from("<I", data, v2f(v))[0]

    def blob(v, n):
        f = v2f(v)
        return data[f:f + n]

    out = {}
    for grp, (gidx, gcount) in GROUPS.items():
        g = TABLE_BASE + grp * 8
        baseptr, count = w(g), w(g + 4)
        assert count == gcount, f"group {grp} count {count} != {gcount}"
        for i in range(count):
            e = baseptr + 100 * i
            fmt = w(e + 4)
            b = bytearray(blob(e, 100))
            name = blob(w(e), 64).split(b"\0")[0].decode()
            sub = 1 if w(e + 0x50) != w(e + 0x5c) else 0
            for pw in (0x00, 0x50, 0x5c):
                struct.pack_into("<I", b, pw, 0)   # pointer words zeroed
            out[fmt] = dict(name=name, sub=sub, blob=bytes(b))
    return out


def parse_committed_scalars():
    """Parse the clean scalar table straight out of the committed C source
    (so --verify checks the REAL committed data, not a copy)."""
    text = SRC.read_text()
    m = re.search(r"^\} g_fmtscalar\[\] = \{(.*?)^\};", text, re.S | re.M)
    if not m:
        sys.exit("g_fmtscalar table not found in " + str(SRC))
    rows = []
    for line in m.group(1).splitlines():
        nums = re.findall(r"(0x[0-9A-Fa-f]+|\d+)u?", line)
        if len(nums) < 16:
            continue
        vals = [int(n, 0) for n in nums[:19]]
        nm = re.search(r"g_fmtname_(\d+)", line)
        rows.append(vals + [int(nm.group(1))])
    assert rows, "no scalar rows parsed"
    return rows


def reconstruct(row):
    (fmt, sub, bits, flags, x0c, x14, x18, x1c, x20, x24,
     comp_ar, comp_gb, dup_ar, dup_gb, tail_id, tail_cls, x54, x58, x60,
     _name) = row
    b = bytearray(100)
    for off, val in ((0x04, fmt), (0x08, flags), (0x0c, x0c), (0x10, bits),
                     (0x14, x14), (0x18, x18), (0x1c, x1c), (0x20, x20),
                     (0x24, x24),
                     (0x30, comp_ar), (0x34, comp_gb), (0x3c, dup_ar),
                     (0x40, dup_gb), (0x48, tail_id), (0x4c, tail_cls),
                     (0x54, x54), (0x58, x58), (0x60, x60)):
        struct.pack_into("<I", b, off, val)
    return bytes(b)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--stock-libgal", type=Path, default=SHIPPED_LIBGAL)
    ap.add_argument("--verify", action="store_true",
                    help="verify the committed scalar table against the "
                         "read-only firmware table (offline, read-only)")
    ap.add_argument("--exact", metavar="OUT_H",
                    help="emit a byte-exact (gitignored) descriptor header "
                         "for NAC_GAL_FMT_EXACT_HEADER parity builds")
    args = ap.parse_args()
    if not args.verify and not args.exact:
        ap.error("nothing to do: pass --verify and/or --exact OUT_H")

    shipped = load_shipped(args.stock_libgal)
    rows = parse_committed_scalars()
    committed = {row[0]: row for row in rows}

    if args.exact:
        out = Path(args.exact)
        out.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            "/* GENERATED by tools/extract_gal_fmt_table.py --exact — DO NOT",
            " * EDIT, DO NOT COMMIT.  Byte-exact gceSURF_FORMAT descriptors",
            " * extracted from the read-only firmware tree (a BUILD PRODUCT",
            " * derived from firmware bytes; GOALS.md §4 bars firmware-derived",
            " * binaries in git, so this file must stay on a gitignored path).",
            " * Pointer words (+0x00/+0x50/+0x5c) are zeroed; the shim rewrites",
            " * them to local copies at first use. */",
            "#ifndef NAC_GAL_FMT_EXACT_H",
            "#define NAC_GAL_FMT_EXACT_H",
            f"#define GAL_FMT_DESC_COUNT {len(shipped)}u",
            "typedef struct { unsigned int format; const char *name;",
            "                 const unsigned char *sub_b; } gal_fmt_meta_exact;",
            "",
        ]
        lines.append("static const unsigned char g_fmtdesc_exact[][100] = {")
        for fmt in sorted(shipped):
            b = shipped[fmt]["blob"]
            lines.append("    {")
            for r in range(0, 100, 16):
                lines.append("        " + ", ".join("0x%02x" % x for x in b[r:r + 16]) + ",")
            lines.append("    },")
        lines.append("};")
        lines.append("")
        # names + sub-tables as local copies (the shim patches pointers)
        lines.append("static const unsigned char gal_fmtsub_exact_A[16] = { 0,0,0,0, 1,0,0,0, 2,0,0,0, 3,0,0,0 };")
        lines.append("static const unsigned char gal_fmtsub_exact_B[16] = { 2,0,0,0, 1,0,0,0, 0,0,0,0, 3,0,0,0 };")
        lines.append("static const gal_fmt_meta_exact g_fmtmeta_exact[] = {")
        for fmt in sorted(shipped):
            e = shipped[fmt]
            lines.append('    { %du, "%s", %s },' % (
                fmt, e["name"],
                "gal_fmtsub_exact_B" if e["sub"] else "gal_fmtsub_exact_A"))
        lines.append("};")
        lines.append("#endif /* NAC_GAL_FMT_EXACT_H */")
        out.write_text("\n".join(lines) + "\n")
        print(f"exact header written: {out} ({out.stat().st_size} bytes) — "
              f"gitignored build product, do not commit")

    if args.verify:
        bad = []
        for fmt, row in sorted(committed.items()):
            ref = shipped.get(fmt)
            if ref is None:
                bad.append((fmt, "not in shipped table"))
                continue
            if reconstruct(row) != ref["blob"]:
                bad.append((fmt, "descriptor mismatch"))
        missing = sorted(set(shipped) - set(committed))
        extra = sorted(set(committed) - set(shipped))
        if bad or missing or extra:
            for f in bad:
                print("MISMATCH:", f)
            if missing:
                print("MISSING from committed table:", missing)
            if extra:
                print("EXTRA in committed table:", extra)
            sys.exit(1)
        print(f"verify OK: {len(committed)} committed scalar rows reproduce "
              f"the shipped libGAL descriptor table field-for-field "
              f"(pointer words excluded by design)")


if __name__ == "__main__":
    main()
