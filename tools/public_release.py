#!/usr/bin/env python3
"""Build or verify an offline, byte-pinned public source ZIP."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import zipfile


ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "tools/public_release_allowlist.json"
SOURCE_PATH = re.compile(
    r"(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+\.(?:c|h|py|sh|md|txt|patch)"
)
EXCLUDED_COMPONENTS = {
    "evidence", "firmware", "decomp", "repos", "notes", "assets",
    "rootfs", "payloads", "poc",
}
MAX_FILE = 2 * 1024 * 1024
MAX_TOTAL = 32 * 1024 * 1024


_GIT_GLOBAL_OPTIONS = None


def _git_global_options():
    """Git options for release reads, supporting hosts without --no-lazy-fetch."""
    global _GIT_GLOBAL_OPTIONS
    if _GIT_GLOBAL_OPTIONS is None:
        probe = subprocess.run(
            ["git", "--no-lazy-fetch", "--version"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        _GIT_GLOBAL_OPTIONS = ["--no-replace-objects"]
        if probe.returncode == 0:
            _GIT_GLOBAL_OPTIONS.append("--no-lazy-fetch")
    return _GIT_GLOBAL_OPTIONS


def git(*args):
    return subprocess.check_output(
        ["git", *_git_global_options(), "-C", str(ROOT), *args]
    )


def source_archive(manifest):
    if not isinstance(manifest, list) or not manifest:
        raise ValueError("no approved source files")
    approved = {}
    for entry in manifest:
        if not isinstance(entry, dict) or set(entry) != {"path", "sha256"}:
            raise ValueError("expected path and sha256 for each entry")
        path, digest = entry["path"], entry["sha256"]
        if (
            not isinstance(path, str)
            or not SOURCE_PATH.fullmatch(path)
            or EXCLUDED_COMPONENTS.intersection(path.lower().split("/"))
        ):
            raise ValueError(f"unsupported source path: {path!r}")
        if path.lower() in approved:
            raise ValueError(f"duplicate or case-colliding path: {path}")
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError(f"invalid SHA-256 for {path}")
        approved[path.lower()] = (path, digest)

    head = git("rev-parse", "--verify", "HEAD^{commit}").strip().decode("ascii")
    output = io.BytesIO()
    total = 0
    with zipfile.ZipFile(output, "w") as archive:
        for path, digest in sorted(approved.values()):
            record = git("ls-tree", "-z", head, "--", path)
            match = re.fullmatch(
                rb"100(?:644|755) blob ([0-9a-f]+)\t" + re.escape(path.encode()) + rb"\0",
                record,
            )
            if not match:
                raise ValueError(f"expected a tracked regular file: {path}")
            oid = match[1].decode("ascii")
            size = int(git("cat-file", "-s", oid))
            total += size
            if size > MAX_FILE or total > MAX_TOTAL:
                raise ValueError(f"source size limit exceeded at {path}")
            data = git("cat-file", "blob", oid)
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError(f"approved digest differs: {path}")
            if any(not char.isprintable() and char not in "\t\r\n"
                   for char in data.decode("utf-8")):
                raise ValueError(f"expected UTF-8 source text: {path}")
            info = zipfile.ZipInfo(path)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "verify"))
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    try:
        expected = source_archive(json.loads(MANIFEST.read_text(encoding="utf-8")))
        if args.action == "build":
            with args.archive.open("xb") as stream:
                stream.write(expected)
        else:
            with args.archive.open("rb") as stream:
                if stream.read(len(expected) + 1) != expected:
                    raise ValueError("archive differs from the approved source ZIP")
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f"public release: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
