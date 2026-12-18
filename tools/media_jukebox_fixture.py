#!/usr/bin/env python3
"""Build/verify the minimal **jukebox tree** the shipped MMS indexer scans.

Companion to `notes/re/media-stockwriter-2026-12-07.md`.  The Media app's
track rows come from `/var/lib/mms/<device>.db`, and that DB is written by the
shipped local-store indexer `/usr/bin/media-player` (run as `jukebox-player`),
which walks `/etc/mms.conf` `jukebox_path` (= `/media/datastore_rw/jukebox`).
The open-trigger run proved the app never opens a DB that no writer produced
(run3 verdict `never`), so this branch stages the **input** the real writer
consumes rather than the output it would have produced.

This tool writes DATA ONLY:
  * a small directory tree of real, decodable WAV files whose extension is in
    `product_audio_filetypes` (so the indexer's extension filter admits them),
  * a JSON manifest with the per-file SHA-256 and the tree digest, so the guest
    staging step and the witness can pin exactly which bytes were indexed.

It never writes a database.  A DB staged from here would be the CAS-seed
experiment again, which is a different (already answered) question.

Why WAV: `/etc/mms.conf` admits `wav`; PCM needs no encoder, and a RIFF
`LIST/INFO` chunk (`INAM`/`IART`/`IPRD`/`ICRD`) carries tags as plain ASCII, so
an indexer that reads tags from the file finds them and one that only reads the
file name still gets a usable row.  Every file is 0.5 s, 8 kHz, mono, 16-bit
(~8 KiB), keeping the whole tree under ~30 KiB for the initrd.

Usage:
  python3 tools/media_jukebox_fixture.py build  --out <dir> [--files 3]
  python3 tools/media_jukebox_fixture.py check  --out <dir>
  python3 tools/media_jukebox_fixture.py tree                 # print the tree

Offline only; `vehicle_tested=false`, `installable=false`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import struct
import sys
import wave

DEFAULT_ROOT = "/media/datastore_rw/jukebox"
MANIFEST_NAME = "jukebox-tree.manifest.json"

# The fixture's own identity.  Seven files in three directories: the first
# three are the original committed tree (byte-identical, so a 3-file build
# reproduces the pinned tree_sha256), tracks 4-7 extend it for the Wave 3F
# 3-vs-7 browsing-row differential (2026-12-18).
DEFAULT_TRACKS = (
    ("Fixture Artist One", "Fixture Album One", "Fixture Track One", "01-fixture-track-one.wav"),
    ("Fixture Artist One", "Fixture Album One", "Fixture Track Two", "02-fixture-track-two.wav"),
    ("Fixture Artist Two", "Fixture Album Two", "Fixture Track Three", "03-fixture-track-three.wav"),
    ("Fixture Artist Two", "Fixture Album Two", "Fixture Track Four", "04-fixture-track-four.wav"),
    ("Fixture Artist Three", "Fixture Album Three", "Fixture Track Five", "05-fixture-track-five.wav"),
    ("Fixture Artist Three", "Fixture Album Three", "Fixture Track Six", "06-fixture-track-six.wav"),
    ("Fixture Artist Three", "Fixture Album Three", "Fixture Track Seven", "07-fixture-track-seven.wav"),
)

# Three artist directories, so `directorys` gets more than one row and the
# indexer's folder walk (max_folder_depth) is exercised at depth 2.
LAYOUT = {
    "01-fixture-track-one.wav": "01-fixture-artist",
    "02-fixture-track-two.wav": "01-fixture-artist",
    "03-fixture-track-three.wav": "02-fixture-artist",
    "04-fixture-track-four.wav": "02-fixture-artist",
    "05-fixture-track-five.wav": "03-fixture-artist",
    "06-fixture-track-six.wav": "03-fixture-artist",
    "07-fixture-track-seven.wav": "03-fixture-artist",
}

SAMPLE_RATE = 8000
FRAME_SECONDS = 0.5
AMPLITUDE = 8000  # quiet 440 Hz tone; the indexer keys on tags, not waveform

# The committed primary tree (emulator-rt/guest/assets/media-jukebox) is the
# first DEFAULT_FILES tracks; the Wave 3F differential builds the extended
# tree only with an explicit --files 7 / files=7, so a bare rebuild always
# reproduces the committed tree byte-for-byte.
DEFAULT_FILES = 3


def _riff_info(tags: dict[str, str]) -> bytes:
    """A RIFF LIST/INFO chunk with the given ASCII tags."""
    body = b""
    for fourcc, value in tags.items():
        data = value.encode("ascii", "replace") + b"\0"
        if len(data) & 1:
            data += b"\0"
        body += fourcc.encode("ascii") + struct.pack("<I", len(data)) + data
    out = b"LIST" + struct.pack("<I", len(body)) + b"INFO" + body
    return out


def _write_wav(path: str, artist: str, album: str, title: str, index: int) -> None:
    """Write a mono 16-bit PCM WAV with RIFF INFO tags."""
    n_frames = int(SAMPLE_RATE * FRAME_SECONDS)
    # A deterministic, distinct tone per file so a truncated/corrupt file is
    # detectable by the per-file sha rather than by ear.
    freq = 440.0 * (1 + index)
    step = freq / SAMPLE_RATE
    frames = bytearray()
    for i in range(n_frames):
        v = int(AMPLITUDE * (((i * step) % 1.0) * 2.0 - 1.0))
        frames += struct.pack("<h", v)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(bytes(frames))
    # Append a LIST/INFO chunk.  `wave` cannot write arbitrary chunks, so the
    # chunk is spliced in *after the data chunk* and both RIFF and `data` sizes
    # are rewritten (a LIST chunk inserted before `data` would leave `data`'s
    # own size field pointing at the old offsets and readers reject it).
    tags = {"INAM": title, "IART": artist, "IPRD": album, "ICRD": "2026"}
    with open(path, "rb") as f:
        data = bytearray(f.read())
    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise SystemExit(f"{path}: wave module wrote a non-RIFF file")
    # Find the `data` chunk and its declared size; the INFO chunk goes right
    # after it, at the end of the file.
    pos = 12
    data_size_at = None
    data_size = None
    while pos + 8 <= len(data):
        cid = bytes(data[pos:pos + 4])
        csize = struct.unpack_from("<I", data, pos + 4)[0]
        if cid == b"data":
            data_size_at = pos + 4
            data_size = csize
            break
        pos += 8 + csize + (csize & 1)
    if data_size_at is None:
        raise SystemExit(f"{path}: no data chunk")
    end = data_size_at + 4 + data_size
    chunk = _riff_info(tags)
    out = data[:end] + chunk + data[end:]
    struct.pack_into("<I", out, 4, len(out) - 8)
    with open(path, "wb") as f:
        f.write(out)


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 16), b""):
            h.update(block)
    return h.hexdigest()


def build_tree(out_dir: str, files: int = DEFAULT_FILES) -> dict:
    """Create the tree under `out_dir`; returns the manifest dict."""
    if files < 1 or files > len(DEFAULT_TRACKS):
        raise SystemExit(f"files must be 1..{len(DEFAULT_TRACKS)}")
    os.makedirs(out_dir, exist_ok=True)
    entries = []
    for i, (artist, album, title, name) in enumerate(DEFAULT_TRACKS[:files]):
        subdir = LAYOUT[name]
        d = os.path.join(out_dir, subdir)
        os.makedirs(d, exist_ok=True)
        path = os.path.join(d, name)
        _write_wav(path, artist, album, title, i)
        entries.append({
            "relpath": f"{subdir}/{name}",
            "filename": name,
            "ext": name.rsplit(".", 1)[1].lower(),
            "size": os.path.getsize(path),
            "sha256": _sha256(path),
            "tags": {"TITLE": title, "ARTIST": artist, "ALBUM": album},
        })
    # Tree digest: sha256 over the sorted (relpath, sha256) pairs, so the
    # witness can pin the exact staged set with one string.
    tree = hashlib.sha256()
    for e in sorted(entries, key=lambda x: x["relpath"]):
        tree.update(f"{e['relpath']}\0{e['sha256']}\n".encode())
    manifest = {
        "NAC_MEDIA_JUKEBOX_TREE": 1,
        "root": DEFAULT_ROOT,
        "files": len(entries),
        "total_bytes": sum(e["size"] for e in entries),
        "sample_rate": SAMPLE_RATE,
        "frame_seconds": FRAME_SECONDS,
        "ext_allowed_by": "product_audio_filetypes (/etc/mms.conf)",
        "tree_sha256": tree.hexdigest(),
        "entries": entries,
    }
    with open(os.path.join(out_dir, MANIFEST_NAME), "w") as f:
        json.dump(manifest, f, indent=2, sort_keys=True)
        f.write("\n")
    return manifest


def check_tree(out_dir: str, expect_files: int | None = None) -> dict:
    """Verify a built tree against its manifest.  Raises on any mismatch."""
    man_path = os.path.join(out_dir, MANIFEST_NAME)
    if not os.path.isfile(man_path):
        raise SystemExit(f"check: missing manifest {man_path}")
    with open(man_path) as f:
        manifest = json.load(f)
    if manifest.get("NAC_MEDIA_JUKEBOX_TREE") != 1:
        raise SystemExit("check: unsupported manifest version")
    entries = manifest["entries"]
    if expect_files is not None and len(entries) != expect_files:
        raise SystemExit(f"check: manifest has {len(entries)} files, want {expect_files}")
    tree = hashlib.sha256()
    for e in sorted(entries, key=lambda x: x["relpath"]):
        p = os.path.join(out_dir, e["relpath"])
        if not os.path.isfile(p):
            raise SystemExit(f"check: missing file {p}")
        if _sha256(p) != e["sha256"]:
            raise SystemExit(f"check: sha256 mismatch {p}")
        if os.path.getsize(p) != e["size"]:
            raise SystemExit(f"check: size mismatch {p}")
        with wave.open(p, "rb") as w:
            if w.getnchannels() != 1 or w.getframerate() != SAMPLE_RATE or w.getsampwidth() != 2:
                raise SystemExit(f"check: unexpected WAV format {p}")
        tree.update(f"{e['relpath']}\0{e['sha256']}\n".encode())
    if tree.hexdigest() != manifest["tree_sha256"]:
        raise SystemExit("check: tree digest mismatch")
    if {e["ext"] for e in entries} - {"wav", "mp3", "ogg"}:
        raise SystemExit("check: an extension is not in product_audio_filetypes")
    return {
        "files": len(entries),
        "total_bytes": manifest["total_bytes"],
        "tree_sha256": manifest["tree_sha256"],
        "root": manifest["root"],
    }


def print_tree() -> None:
    print(f"{DEFAULT_ROOT}/")
    seen = []
    for artist, _album, _title, name in DEFAULT_TRACKS:
        sub = LAYOUT[name]
        if sub not in seen:
            seen.append(sub)
            print(f"|-- {sub}/")
        print(f"|   `-- {name}")
    print(f"\n({len(DEFAULT_TRACKS)} files, 3 directories; 0.5 s 8 kHz mono PCM WAV + RIFF INFO tags)")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="create the tree + manifest")
    b.add_argument("--out", required=True)
    b.add_argument("--files", type=int, default=DEFAULT_FILES)
    c = sub.add_parser("check", help="verify a built tree")
    c.add_argument("--out", required=True)
    c.add_argument("--files", type=int, default=None)
    sub.add_parser("tree", help="print the tree sketch")
    a = ap.parse_args(argv)

    if a.cmd == "build":
        m = build_tree(a.out, a.files)
        print(f"NAC_MEDIA_JUKEBOX_TREE_READY path={a.out} files={m['files']} "
              f"bytes={m['total_bytes']} tree_sha256={m['tree_sha256']}")
        return 0
    if a.cmd == "check":
        f = check_tree(a.out, a.files)
        print(f"NAC_MEDIA_JUKEBOX_TREE_OK files={f['files']} bytes={f['total_bytes']} "
              f"tree_sha256={f['tree_sha256']}")
        return 0
    print_tree()
    return 0


if __name__ == "__main__":
    sys.exit(main())
