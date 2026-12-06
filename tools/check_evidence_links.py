#!/usr/bin/env python3
"""Check the `evidence/...` links and marker lines in a claim document.

Why this exists: the STATUS board and GOALS table are only as good as the
paths and marker lines they cite.  This tool makes the cheap half mechanical:
extract every full `evidence/...` path from a Markdown file, check that it
exists (in the working tree or at a git ref), and -- when a small manifest is
given -- grep the cited marker substrings out of the cited file and report the
line numbers.

It deliberately does NOT decide whether a claim is true.  It reports
path-existence and substring-presence; the reviewer still reads the artifact.

Usage:
  python3 tools/check_evidence_links.py notes/STATUS-2026-11-29.md
  python3 tools/check_evidence_links.py --root . --ref main GOALS.md
  python3 tools/check_evidence_links.py --manifest markers.tsv notes/STATUS-*.md
  python3 tools/check_evidence_links.py --selftest

Manifest format (one entry per line, `#` comments and blank lines ignored):

  evidence/path/file.log | marker substring
  evidence/path/file.log<TAB>marker substring
  evidence/path/file.log:marker substring

A substring prefixed with `!` asserts the marker is ABSENT (useful for the
"x0" half of a claim, e.g. `NAC_TILE_CLIMATE_OWNER`).  Exact-substring matching
is intentional: an abridged board quote (``CLOCK_SET ok=1`` for
``NAC_MOCK_STATUSLINE_CLOCK_SET ... ok=1``) is a finding, not a silent pass.

Exit: 0 = every extracted path exists and every manifest marker matched;
      1 = a path is missing or a marker/absence check failed;
      2 = usage/IO error.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import re
import subprocess
import sys
import tempfile
from pathlib import Path

# A full `evidence/...` token.  The negative lookbehind keeps a path such as
# `nac-exploit-lab/evidence/...` (a different repository) out of the audit.
EVIDENCE_RE = re.compile(r"(?<![\w/.-])evidence/[A-Za-z0-9._+{}/,-]+")
TRAILING = ".,;:!?)]'\"`"


def expand_braces(path: str) -> list[str]:
    """Expand one `{a,b}` group; recurse for several groups."""
    match = re.search(r"\{([^{}]+)\}", path)
    if not match:
        return [path]
    out: list[str] = []
    for option in match.group(1).split(","):
        out.extend(expand_braces(path[: match.start()] + option + path[match.end() :]))
    return out


def extract_evidence_paths(text: str) -> list[str]:
    """Return de-duplicated, brace-expanded evidence paths in file order."""
    seen: set[str] = set()
    paths: list[str] = []
    for token in EVIDENCE_RE.findall(text):
        token = token.rstrip(TRAILING)
        for path in expand_braces(token):
            path = path.rstrip("/")
            if path and path not in seen:
                seen.add(path)
                paths.append(path)
    return paths


def _git_show(root: Path, ref: str, rel: str) -> bytes | None:
    proc = subprocess.run(
        ["git", "-C", str(root), "show", f"{ref}:{rel}"],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
    )
    return proc.stdout if proc.returncode == 0 else None


def exists(root: Path, rel: str, ref: str | None = None) -> bool:
    """True if `rel` exists in the working tree or at `ref`."""
    if ref:
        proc = subprocess.run(
            ["git", "-C", str(root), "cat-file", "-e", f"{ref}:{rel}"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return proc.returncode == 0
    return (root / rel).exists()


def read_bytes(root: Path, rel: str, ref: str | None = None) -> bytes | None:
    if ref:
        return _git_show(root, ref, rel)
    path = root / rel
    if not path.is_file():
        return None
    return path.read_bytes()


def marker_lines(text: str, substring: str) -> list[int]:
    """1-based line numbers containing `substring` (exact substring match)."""
    return [n for n, line in enumerate(text.split("\n"), 1) if substring in line]


def parse_manifest(path: Path) -> list[tuple[str, str]]:
    entries: list[tuple[str, str]] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if " | " in line:
            rel, marker = line.split(" | ", 1)
        elif "\t" in line:
            rel, marker = line.split("\t", 1)
        elif ":" in line:
            rel, marker = line.split(":", 1)
        else:
            raise SystemExit(f"bad manifest line (need path | marker): {raw!r}")
        rel = rel.strip()
        marker = marker.strip()
        if not rel or not marker:
            raise SystemExit(f"bad manifest line (empty field): {raw!r}")
        entries.append((rel.rstrip("/"), marker))
    return entries


def check_document(
    md: Path, root: Path, ref: str | None
) -> tuple[int, int]:
    text = md.read_text(encoding="utf-8", errors="replace")
    paths = extract_evidence_paths(text)
    missing = 0
    print(f"== {md}  ({len(paths)} evidence path(s){', ref=' + ref if ref else ''})")
    for rel in paths:
        if exists(root, rel, ref):
            kind = "dir " if (ref is None and (root / rel).is_dir()) else "file"
            print(f"  EXISTS  {rel}  [{kind}]")
        else:
            missing += 1
            print(f"  MISSING {rel}")
    return len(paths), missing


def check_manifest(
    manifest: Path, root: Path, ref: str | None
) -> tuple[int, int]:
    entries = parse_manifest(manifest)
    failures = 0
    print(f"== manifest {manifest}  ({len(entries)} marker(s){', ref=' + ref if ref else ''})")
    for rel, marker in entries:
        absent = marker.startswith("!")
        needle = marker[1:] if absent else marker
        if not exists(root, rel, ref):
            failures += 1
            print(f"  FAIL    {rel} (path missing)")
            continue
        data = read_bytes(root, rel, ref)
        if data is None:
            failures += 1
            print(f"  FAIL    {rel} (not a readable file)")
            continue
        text = data.decode("utf-8", errors="replace")
        hits = marker_lines(text, needle)
        if absent:
            if hits:
                failures += 1
                print(f"  FAIL    {rel} :: !{needle}  (present at lines {hits[:8]})")
            else:
                print(f"  OK      {rel} :: !{needle}  (absent)")
        else:
            if hits:
                shown = ", ".join(str(n) for n in hits[:8])
                more = "" if len(hits) <= 8 else f", ... ({len(hits)} total)"
                print(f"  OK      {rel} :: {needle}  (lines {shown}{more})")
            else:
                failures += 1
                print(f"  MISS    {rel} :: {needle}")
    return len(entries), failures


def selftest() -> int:
    """Self-contained extraction/existence/marker/absence test."""
    with tempfile.TemporaryDirectory(prefix="evidence-links-") as tmp:
        root = Path(tmp)
        (root / "evidence/a").mkdir(parents=True)
        (root / "evidence/a/run.log").write_text(
            "boot\nmarker one\nmarker two\n", encoding="utf-8"
        )
        (root / "evidence/a/run1.json").write_text('{"ok": 1}\n', encoding="utf-8")

        md = (
            "See `evidence/a/run.log`, `evidence/a/run{1,2}.json` and\n"
            "`nac-exploit-lab/evidence/other/x.log` (must be ignored).\n"
        )
        paths = extract_evidence_paths(md)
        expected = ["evidence/a/run.log", "evidence/a/run1.json", "evidence/a/run2.json"]
        assert paths == expected, (paths, expected)

        assert exists(root, "evidence/a/run.log") is True
        assert exists(root, "evidence/a/run2.json") is False
        assert marker_lines("a\nmarker one\nmarker two\n", "marker") == [2, 3]
        assert marker_lines("a\nmarker one\n", "not-there") == []

        manifest = root / "manifest.tsv"
        manifest.write_text(
            "# path | marker\n"
            "evidence/a/run.log | marker one\n"
            "evidence/a/run.log | !marker three\n"
            "evidence/a/run1.json:ok\n",
            encoding="utf-8",
        )
        entries = parse_manifest(manifest)
        assert entries == [
            ("evidence/a/run.log", "marker one"),
            ("evidence/a/run.log", "!marker three"),
            ("evidence/a/run1.json", "ok"),
        ], entries

        # A deliberately failing marker must be counted, not ignored.
        manifest_bad = root / "bad.tsv"
        manifest_bad.write_text("evidence/a/run.log | nope\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            _, failures = check_manifest(manifest_bad, root, None)
        assert failures == 1, failures

    print("SELFTEST PASS")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("markdown", nargs="*", help="Markdown claim file(s)")
    parser.add_argument("--root", default=".", help="repo root (default: .)")
    parser.add_argument("--ref", default=None, help="git ref to read paths from")
    parser.add_argument("--manifest", default=None, help="marker manifest file")
    parser.add_argument("--selftest", action="store_true", help="run built-in self-test")
    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()

    if not args.markdown and not args.manifest:
        parser.print_usage(sys.stderr)
        print("need a Markdown file and/or --manifest (or --selftest)", file=sys.stderr)
        return 2

    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"root is not a directory: {root}", file=sys.stderr)
        return 2

    total_paths = total_missing = 0
    total_markers = total_failures = 0
    try:
        for name in args.markdown:
            md = Path(name)
            if not md.is_file():
                print(f"markdown not found: {md}", file=sys.stderr)
                return 2
            paths, missing = check_document(md, root, args.ref)
            total_paths += paths
            total_missing += missing
        if args.manifest:
            manifest = Path(args.manifest)
            if not manifest.is_file():
                print(f"manifest not found: {manifest}", file=sys.stderr)
                return 2
            markers, failures = check_manifest(manifest, root, args.ref)
            total_markers += markers
            total_failures += failures
    except SystemExit as exc:
        print(str(exc), file=sys.stderr)
        return 2

    print(
        f"== summary: {total_paths} path(s), {total_missing} missing; "
        f"{total_markers} marker(s), {total_failures} failed"
    )
    return 1 if (total_missing or total_failures) else 0


if __name__ == "__main__":
    sys.exit(main())
