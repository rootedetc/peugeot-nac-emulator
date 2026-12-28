#!/usr/bin/env python3
"""Content-addressed host cache for the per-boot guest cross-compilations.

`run-native-qemu.sh` rebuilds its guest binaries (libGAL.so,
libNacWaylandEgl.so, nac-mt-touch-bridge, libNacStatuslineShm.so,
nac-mp3-decode) with Zig on every boot, which costs seconds per slot even when
nothing changed.  This helper wraps one build script:

    python3 tools/host_build_cache.py --name gal-soft2d \
        --out "$tmp/gal/libGAL.so" \
        --key-file emulator-rt/guest-src/nac_gal_soft2d.c \
        --tool "$zig" --out-env NAC_GAL_SOFT2D_OUT \
        -- sh emulator-rt/guest-src/build_gal_soft2d.sh

The cache key is a SHA-256 over the build's identity: the build script text,
the source and header contents, the Zig binary path/version, the guest sysroot
libraries and any extra key material passed with --key-text/--key-env.  On a
hit the cached binary is copied to --out and the recorded build output is
replayed (so `NAC_GAL_SOFT2D_BUILD ... sha256=...`-style markers stay in the
launcher's stdout); on a miss the builder runs once and its artifact is stored
under

    ${NAC_BUILD_CACHE_DIR:-${XDG_CACHE_HOME:-$HOME/.cache}/nac-emulator/guest-bins}

Writes are atomic (build in a private temp directory, then a single rename;
the final copy to --out is temp-file + rename), so parallel gate slots can
share the cache without ever observing a half-written binary.

`NAC_BUILD_CACHE=0` (also `off`/`false`/`no`) bypasses the cache entirely: the
builder runs against the real --out path, exactly like before this helper
existed.

Offline only: nothing here reaches the network and no guest/QEMU code runs.
vehicle_tested=false, installable=false.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

KEY_FORMAT = "nac-host-build-cache-v1"
BYTES_PER_CHUNK = 1 << 20
FALSY = {"0", "off", "false", "no", "disabled", ""}


class BuildCacheError(RuntimeError):
    """A cache setup problem (never a builder failure)."""


def cache_root() -> Path:
    override = os.environ.get("NAC_BUILD_CACHE_DIR")
    if override:
        return Path(override)
    xdg = os.environ.get("XDG_CACHE_HOME")
    base = Path(xdg) if xdg else Path.home() / ".cache"
    return base / "nac-emulator" / "guest-bins"


def cache_enabled() -> bool:
    return os.environ.get("NAC_BUILD_CACHE", "1").strip().lower() not in FALSY


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(BYTES_PER_CHUNK)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


_TOOL_FINGERPRINT_CACHE: dict[tuple[str, int, int], str] = {}


def tool_fingerprint(path: Path) -> str:
    """Path + file identity + `--version` of a host tool (the Zig binary).

    The version string is the authoritative signal but costs one short
    subprocess; the stat data keeps the key stable if the tool is replaced by
    an identically-versioned build and still changes if the invocation fails.
    Repeated calls in one process (launcher/batch helpers) reuse the cached
    fingerprint while path/size/mtime are unchanged.
    """
    try:
        info = path.stat()
    except OSError as exc:
        return f"missing path={path} err={exc.errno}"
    cache_key = (str(path), info.st_size, info.st_mtime_ns)
    cached = _TOOL_FINGERPRINT_CACHE.get(cache_key)
    if cached is not None:
        return cached
    parts = [f"path={path}", f"real={path.resolve()}",
             f"size={info.st_size}", f"mtime_ns={info.st_mtime_ns}"]
    try:
        out = subprocess.run([str(path), "version"], capture_output=True,
                             text=True, timeout=30)
        version = out.stdout.strip().splitlines()
        parts.append("version=" + (version[0] if out.returncode == 0 and version
                                   else f"unavailable(rc={out.returncode})"))
    except (OSError, subprocess.SubprocessError) as exc:
        parts.append(f"version=unavailable({type(exc).__name__})")
    result = " ".join(parts)
    _TOOL_FINGERPRINT_CACHE[cache_key] = result
    return result


def file_fingerprint(path: Path, required: bool) -> str:
    try:
        return f"path={path} sha256={sha256_file(path)}"
    except OSError as exc:
        if required:
            raise BuildCacheError(f"cache key input unreadable: {path}: {exc}")
        return f"path={path} sha256=missing(errno={exc.errno})"


def tree_fingerprint(path: Path) -> str:
    """Fingerprint a directory tree: relative paths, modes, targets, bytes.

    A missing tree changes the key rather than failing, matching
    --key-file-optional semantics so a fallback asset root still caches.
    """
    try:
        info = path.lstat()
    except OSError as exc:
        return f"path={path} missing(errno={exc.errno})"
    if not path.is_dir() or path.is_symlink():
        return f"path={path} not-a-dir mode={info.st_mode:x}"
    digest = hashlib.sha256()
    entries = sorted(path.rglob('*'), key=lambda p: p.relative_to(path).as_posix())
    for entry in entries:
        rel = entry.relative_to(path).as_posix()
        st = entry.lstat()
        if entry.is_symlink():
            digest.update(f"L {rel} -> {os.readlink(entry)}\n".encode())
        elif entry.is_dir():
            digest.update(f"D {rel} {st.st_mode & 0o777:o}\n".encode())
        elif entry.is_file():
            digest.update(f"F {rel} {st.st_mode & 0o777:o} "
                          f"{sha256_file(entry)}\n".encode())
    return f"tree={path} sha256={digest.hexdigest()}"


def compute_key(args) -> tuple[str, list[str]]:
    """Return (hex digest, material lines) for one build invocation."""
    material: list[str] = [f"format={KEY_FORMAT}", f"name={args.name}"]
    for line in sorted(args.key_text or []):
        material.append(f"text={line}")
    for name in sorted(args.key_env or []):
        material.append(f"env={name}={os.environ.get(name, '<unset>')}")
    for tool in args.tool or []:
        material.append("tool=" + tool_fingerprint(Path(tool)))
    for spec in args.key_file or []:
        material.append("file=" + file_fingerprint(Path(spec), required=True))
    for spec in args.key_file_optional or []:
        material.append("optional=" +
                        file_fingerprint(Path(spec), required=False))
    for spec in args.key_tree or []:
        material.append("tree=" + tree_fingerprint(Path(spec)))
    digest = hashlib.sha256("\n".join(material).encode() + b"\n").hexdigest()
    return digest, material


def atomic_install(source: Path, destination: Path, mode: int | None) -> None:
    """Copy `source` to `destination` via temp file + rename (never partial)."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    handle, tmp_name = tempfile.mkstemp(dir=str(destination.parent),
                                        prefix=f".{destination.name}.")
    os.close(handle)
    tmp = Path(tmp_name)
    try:
        shutil.copyfile(source, tmp)
        os.chmod(tmp, mode if mode is not None else 0o755)
        os.replace(tmp, destination)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


def replay(log_text: str, recorded_out: str, wanted_out: Path) -> None:
    """Re-emit a cached build log with the build path rewritten to `wanted_out`."""
    text = log_text
    if recorded_out:
        text = text.replace(recorded_out, str(wanted_out))
    if text:
        sys.stdout.write(text if text.endswith("\n") else text + "\n")
        sys.stdout.flush()


def run_builder(argv: list[str], env: dict[str, str],
                out_envs: list[str],
                build_out: Path) -> subprocess.CompletedProcess:
    run_env = dict(env)
    for name in out_envs:
        run_env[name] = str(build_out)
    command = [arg.replace("{out}", str(build_out)) for arg in argv]
    return subprocess.run(command, env=run_env, capture_output=True, text=True)


def emit_streams(proc: subprocess.CompletedProcess) -> str:
    """Forward the builder's streams, returning what the caller logs."""
    if proc.stdout:
        sys.stdout.write(proc.stdout)
        sys.stdout.flush()
    if proc.stderr:
        sys.stderr.write(proc.stderr)
        sys.stderr.flush()
    return proc.stdout or ""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Content-addressed cache around one guest cross-build.")
    parser.add_argument("--name", required=True,
                        help="cache namespace, e.g. gal-soft2d")
    parser.add_argument("--out", required=True,
                        help="artifact path the launcher consumes")
    parser.add_argument("--key-file", action="append", default=[],
                        help="file whose content is part of the key (required)")
    parser.add_argument("--key-file-optional", action="append", default=[],
                        help="same, but a missing file only changes the key")
    parser.add_argument("--key-tree", action="append", default=[],
                        help="directory tree whose paths/modes/bytes are key material")
    parser.add_argument("--key-text", action="append", default=[],
                        help="extra literal key material, e.g. extra-libs=-lm")
    parser.add_argument("--key-env", action="append", default=[],
                        help="env var name whose value is key material")
    parser.add_argument("--tool", action="append", default=[],
                        help="host tool (Zig) whose path/version is key material")
    parser.add_argument("--out-env", action="append", default=[],
                        help="export VAR=<build path> for the builder")
    parser.add_argument("--quiet-annotation", action="store_true",
                        help="suppress the NAC_BUILD_CACHE status line")
    parser.add_argument("command", nargs=argparse.REMAINDER,
                        help="-- <builder command line> ({out} is substituted)")
    args = parser.parse_args(argv)

    command = list(args.command)
    if command and command[0] == "--":
        command = command[1:]
    if not command:
        parser.error("missing -- <builder command>")

    out = Path(args.out)
    env = dict(os.environ)

    # Bypass: build straight at the requested path, no cache reads or writes.
    if not cache_enabled():
        out.parent.mkdir(parents=True, exist_ok=True)
        proc = run_builder(command, env, args.out_env, out)
        emit_streams(proc)
        return proc.returncode

    try:
        digest, material = compute_key(args)
    except BuildCacheError as exc:
        print(f"host_build_cache: {exc}", file=sys.stderr)
        return 2

    entry = cache_root() / f"{args.name}-{digest[:32]}"
    meta_path = entry / "meta.json"
    artifact_path = entry / "artifact"
    log_path = entry / "build.log"

    if artifact_path.is_file() and meta_path.is_file():
        try:
            meta = json.loads(meta_path.read_text())
        except (OSError, ValueError):
            meta = {}
        if meta.get("key") == digest:
            if not args.quiet_annotation:
                print(f"NAC_BUILD_CACHE name={args.name} result=hit "
                      f"key={digest[:12]} out={out}")
            try:
                replay(log_path.read_text() if log_path.is_file() else "",
                       meta.get("build_out", ""), out)
                atomic_install(artifact_path, out,
                               meta.get("mode") if isinstance(
                                   meta.get("mode"), int) else None)
            except OSError as exc:
                print(f"host_build_cache: cache hit unusable ({exc}); "
                      f"rebuilding", file=sys.stderr)
            else:
                return 0

    # Miss: build inside a private temp directory on the cache filesystem.
    root = cache_root()
    root.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(dir=str(root), prefix=f".tmp-{args.name}-"))
    try:
        build_out = work / "artifact"
        proc = run_builder(command, env, args.out_env, build_out)
        stdout_text = emit_streams(proc)
        if proc.returncode != 0:
            return proc.returncode
        if not build_out.is_file():
            print(f"host_build_cache: {args.name} builder succeeded but "
                  f"produced no artifact: {build_out}", file=sys.stderr)
            return 2
        # Guest artifacts are executables or shared objects: keep them +x the
        # way the build scripts would leave them in the live tree.
        mode = 0o755
        build_out.chmod(mode)
        (work / "meta.json").write_text(json.dumps({
            "format": KEY_FORMAT,
            "name": args.name,
            "key": digest,
            "material": material,
            "build_out": str(build_out),
            "out": str(out),
            "mode": mode,
            "sha256": sha256_file(build_out),
            "bytes": build_out.stat().st_size,
        }, indent=2, sort_keys=True) + "\n")
        (work / "build.log").write_text(stdout_text)
        try:
            os.replace(work, entry)          # single atomic publish
        except OSError:
            # Another slot published this key first: keep theirs, ours is done.
            shutil.rmtree(work, ignore_errors=True)
        atomic_install(artifact_path if artifact_path.is_file()
                       else work / "artifact", out, mode)
        if not args.quiet_annotation:
            print(f"NAC_BUILD_CACHE name={args.name} result=build "
                  f"key={digest[:12]} out={out}")
        return 0
    finally:
        if work.exists():
            shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
