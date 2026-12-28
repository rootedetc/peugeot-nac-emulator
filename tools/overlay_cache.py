#!/usr/bin/env python3
"""Content-addressed host cache for packed initramfs (``.cpio.gz``) overlays.

The per-boot launcher re-packs several initramfs overlays on every launch.
The GAL-shim overlay alone is ~45 MB of assets compressed by Python's zlib
(5-7 s per launch) and the connectivity/persist overlays re-read the packed
base initrds just to recover one member.  This module stores finished cache
artifacts under the host cache directory keyed by the exact input material
(content hashes, env knob values, codec identity), so an unchanged launch is
a hardlink/copy instead of a re-pack:

    $NAC_OVERLAY_CACHE_DIR
    else $HOST_CACHE_DIR
    else ${NAC_BUILD_CACHE_DIR:-${XDG_CACHE_HOME:-$HOME/.cache}/nac-emulator}/overlays

Writes are atomic (build in a private temp directory, then a single rename;
the final copy to the requested output is temp-file + link/copy + rename), so
parallel gate slots can share the cache without ever observing a partial
archive.  ``NAC_BUILD_CACHE=0`` (also ``off``/``false``/``no``/``disabled``)
bypasses the cache entirely and writes straight to the requested path.

Offline only: no network, no guest/QEMU code.
vehicle_tested=false, installable=false.
"""

from __future__ import annotations

import errno
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

KEY_FORMAT = "nac-overlay-cache-v1"
BYTES_PER_CHUNK = 1 << 20
FALSY = {"0", "off", "false", "no", "disabled", ""}


def cache_enabled() -> bool:
    return os.environ.get("NAC_BUILD_CACHE", "1").strip().lower() not in FALSY


def cache_root() -> Path:
    for name in ("NAC_OVERLAY_CACHE_DIR", "HOST_CACHE_DIR"):
        value = os.environ.get(name)
        if value:
            return Path(value)
    override = os.environ.get("NAC_BUILD_CACHE_DIR")
    if override:
        return Path(override) / "overlays"
    xdg = os.environ.get("XDG_CACHE_HOME")
    base = Path(xdg) if xdg else Path.home() / ".cache"
    return base / "nac-emulator" / "overlays"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        while True:
            chunk = handle.read(BYTES_PER_CHUNK)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def fingerprint_file(path: Path, required: bool = True) -> str:
    path = Path(path)
    try:
        return f"sha256={sha256_file(path)} bytes={path.stat().st_size}"
    except OSError as exc:
        if required:
            raise FileNotFoundError(f"cache key input unreadable: {path}: {exc}")
        return f"missing(errno={exc.errno})"


def _tree_memo_enabled() -> bool:
    return cache_enabled() and any(
        os.environ.get(name)
        for name in ("HOST_CACHE_DIR", "NAC_OVERLAY_CACHE_DIR",
                     "NAC_BUILD_CACHE_DIR"))


def tree_fingerprint(path: Path) -> str:
    """Fingerprint a directory tree: relative paths, modes, targets, bytes.

    On hosts using the explicit host cache, the content digest is memoized
    behind a stat manifest (path, size, mtime_ns, mode, symlink target) so an
    unchanged 80 MB asset tree costs one directory walk instead of re-reading
    every byte on every boot.  Any stat change recomputes the full content
    hash, and NAC_BUILD_CACHE=0 never reads or writes the memo.
    """
    path = Path(path)
    try:
        info = path.lstat()
    except OSError as exc:
        return f"path={path} missing(errno={exc.errno})"
    if not path.is_dir() or path.is_symlink():
        return f"path={path} not-a-dir mode={info.st_mode:x}"
    memo_enabled = False
    entries = sorted(path.rglob("*"),
                     key=lambda p: p.relative_to(path).as_posix())
    manifest = hashlib.sha256()
    stats = []
    total_bytes = 0
    for entry in entries:
        rel = entry.relative_to(path).as_posix()
        st = entry.lstat()
        if entry.is_symlink():
            target = os.readlink(entry)
            line = f"L {rel} -> {target}\n"
            record = (rel, "L", st.st_mode, target)
        elif entry.is_dir():
            line = f"D {rel} {st.st_mode & 0o777:o} {st.st_mtime_ns} {st.st_ctime_ns}\n"
            record = (rel, "D", st.st_mode, None)
        elif entry.is_file():
            total_bytes += st.st_size
            line = (f"F {rel} {st.st_mode & 0o777:o} {st.st_size} "
                    f"{st.st_mtime_ns} {st.st_ctime_ns} {st.st_ino}\n")
            record = (rel, "F", st.st_mode, entry)
        else:
            continue
        manifest.update(line.encode())
        stats.append(record)
    manifest_hex = manifest.hexdigest()
    memo_path = None
    # Only memoize large asset trees (>8 MiB); small source/test trees keep
    # an unconditional exact content hash with no stat shortcut.
    memo_enabled = _tree_memo_enabled() and total_bytes >= 8 * 1024 * 1024
    if memo_enabled:
        key = sha256_bytes(str(path.resolve()).encode())
        memo_path = cache_root() / f".tree-fp-{key}.json"
        try:
            meta = json.loads(memo_path.read_text())
        except (OSError, ValueError):
            meta = {}
        if (meta.get("manifest") == manifest_hex and
                isinstance(meta.get("digest"), str)):
            return f"tree={path} sha256={meta['digest']}"
    digest = hashlib.sha256()
    for rel, kind, mode, extra in stats:
        if kind == "L":
            digest.update(f"L {rel} -> {extra}\n".encode())
        elif kind == "D":
            digest.update(f"D {rel} {mode & 0o777:o}\n".encode())
        else:
            digest.update(f"F {rel} {mode & 0o777:o} "
                          f"{sha256_file(extra)}\n".encode())
    digest_hex = digest.hexdigest()
    if memo_path is not None:
        try:
            memo_path.parent.mkdir(parents=True, exist_ok=True)
            tmp = memo_path.with_name(
                f"{memo_path.name}.{os.getpid()}.tmp")
            tmp.write_text(json.dumps({"manifest": manifest_hex,
                                       "digest": digest_hex}) + "\n")
            os.replace(tmp, memo_path)
        except OSError:
            pass
    return f"tree={path} sha256={digest_hex}"


def tool_fingerprint(path: Path) -> str:
    """Path + stat identity + ``version`` of a host tool (e.g. mkfs.ext4)."""
    try:
        info = Path(path).stat()
    except OSError as exc:
        return f"missing path={path} err={exc.errno}"
    parts = [f"path={path}", f"real={Path(path).resolve()}",
             f"size={info.st_size}", f"mtime_ns={info.st_mtime_ns}"]
    try:
        out = subprocess.run([str(path), "version"], capture_output=True,
                             text=True, timeout=30)
        lines = out.stdout.strip().splitlines()
        parts.append("version=" + (lines[0] if out.returncode == 0 and lines
                                   else f"unavailable(rc={out.returncode})"))
    except (OSError, subprocess.SubprocessError) as exc:
        parts.append(f"version=unavailable({type(exc).__name__})")
    return " ".join(parts)


def build_digest(name: str, material) -> tuple[str, list[str]]:
    lines = [f"format={KEY_FORMAT}", f"name={name}"]
    lines.extend(str(item) for item in material)
    digest = hashlib.sha256("\n".join(lines).encode() + b"\n").hexdigest()
    return digest, lines


def atomic_write_bytes(destination: Path, data: bytes, mode: int = 0o644) -> None:
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    handle, tmp_name = tempfile.mkstemp(dir=str(destination.parent),
                                        prefix=f".{destination.name}.")
    tmp = Path(tmp_name)
    try:
        with os.fdopen(handle, "wb") as out:
            out.write(data)
        os.chmod(tmp, mode)
        os.replace(tmp, destination)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


def install_file(source: Path, destination: Path,
                 mode: int | None = 0o644) -> None:
    """Atomically place `source` at `destination`, preferring a hardlink.

    A hardlink makes repeated slot launches effectively free when cache and
    runtime temp live on one filesystem (e.g. tmpfs); across filesystems it
    falls back to a copy.  Neither path ever mutates the cached artifact.
    """
    source = Path(source)
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    handle, tmp_name = tempfile.mkstemp(dir=str(destination.parent),
                                        prefix=f".{destination.name}.")
    os.close(handle)
    tmp = Path(tmp_name)
    try:
        try:
            os.unlink(tmp)
            os.link(source, tmp)
        except OSError as exc:
            if exc.errno not in (errno.EXDEV, errno.EPERM, errno.EMLINK,
                                 errno.EACCES, errno.ENOTSUP, errno.EOPNOTSUPP):
                raise
            shutil.copyfile(source, tmp)
        if mode is not None:
            os.chmod(tmp, mode)
        os.replace(tmp, destination)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


def _read_meta(path: Path) -> dict:
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _annotate(name: str, result: str, digest: str, out: Path, quiet: bool) -> None:
    if quiet:
        return
    print(f"NAC_OVERLAY_CACHE name={name} result={result} "
          f"key={digest[:12]} out={out}", flush=True)


def _tar_member_extract(archive: Path, member: str) -> bytes:
    import io
    import tarfile
    with tarfile.open(archive, "r:*") as tar:
        handle = tar.extractfile(member)
        if handle is None:
            raise FileNotFoundError(f"tar member missing: {member}")
        return handle.read()


def cached_file(name: str, material, out_path: Path, producer,
                *, mode: int = 0o644, quiet: bool = False) -> dict:
    """Serve `out_path` from cache or run `producer(build_path)` once.

    `producer(path)` must write the final artifact to `path`.  On a cache hit
    the stored artifact is installed atomically at `out_path` without calling
    the producer.  Returns metadata with ``result`` (hit/build/bypass),
    ``key``, ``bytes`` and ``sha256``.
    """
    out_path = Path(out_path)
    digest, lines = build_digest(name, material)
    if not cache_enabled():
        out_path.parent.mkdir(parents=True, exist_ok=True)
        producer(out_path)
        if not out_path.is_file():
            raise RuntimeError(f"overlay cache producer produced no file: {out_path}")
        return {"result": "bypass", "key": digest, "out": str(out_path),
                "bytes": out_path.stat().st_size,
                "sha256": sha256_file(out_path)}

    root = cache_root()
    entry = root / f"{name}-{digest[:32]}"
    meta_path = entry / "meta.json"
    artifact = entry / "artifact"
    if artifact.is_file() and meta_path.is_file():
        meta = _read_meta(meta_path)
        if meta.get("key") == digest:
            try:
                install_file(artifact, out_path, mode)
            except OSError as exc:
                print(f"overlay_cache: cache hit unusable ({exc}); rebuilding",
                      file=sys.stderr)
            else:
                _annotate(name, "hit", digest, out_path, quiet)
                result = dict(meta)
                result.update({"result": "hit", "key": digest,
                               "out": str(out_path), "material": lines})
                return result

    root.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(dir=str(root), prefix=f".tmp-{name}-"))
    try:
        build_artifact = work / "artifact"
        producer(build_artifact)
        if not build_artifact.is_file():
            raise RuntimeError(
                f"overlay cache producer produced no file: {build_artifact}")
        build_artifact.chmod(mode)
        meta = {
            "format": KEY_FORMAT,
            "name": name,
            "key": digest,
            "material": lines,
            "sha256": sha256_file(build_artifact),
            "bytes": build_artifact.stat().st_size,
            "mode": mode,
        }
        (work / "meta.json").write_text(
            json.dumps(meta, indent=2, sort_keys=True) + "\n")
        try:
            os.replace(work, entry)
        except OSError:
            # Another slot published this key first: keep theirs, ours is done.
            shutil.rmtree(work, ignore_errors=True)
            if not artifact.is_file() or _read_meta(meta_path).get("key") != digest:
                raise
        source = artifact if artifact.is_file() else work / "artifact"
        install_file(source, out_path, mode)
        _annotate(name, "build", digest, out_path, quiet)
        result = dict(meta)
        result.update({"result": "build", "key": digest,
                       "out": str(out_path)})
        return result
    finally:
        if work.exists():
            shutil.rmtree(work, ignore_errors=True)


def cached_bytes(name: str, material, out_path: Path, builder,
                 *, mode: int = 0o644, quiet: bool = False) -> dict:
    """Byte-oriented convenience wrapper around :func:`cached_file`."""
    return cached_file(
        name, material, out_path,
        lambda target: Path(target).write_bytes(builder()),
        mode=mode, quiet=quiet)


def fetch_existing(name: str, material, outputs: dict, *,
                   quiet: bool = False) -> dict | None:
    """Install a previously cached entry if one matches, else return None.

    Used as a fast pre-check before an expensive producer builds its inputs;
    the caller still publishes through :func:`cached_files` on a miss.
    """
    if not cache_enabled():
        return None
    digest, lines = build_digest(name, material)
    root = cache_root()
    entry = root / f"{name}-{digest[:32]}"
    meta_path = entry / "meta.json"
    if not meta_path.is_file():
        return None
    meta = _read_meta(meta_path)
    if (meta.get("key") != digest or "extra" not in meta or
            not all((entry / file_name).is_file() for file_name in outputs)):
        return None
    try:
        for file_name, spec in outputs.items():
            install_file(entry / file_name, Path(spec["dest"]),
                         spec.get("mode", 0o644))
    except OSError as exc:
        print(f"overlay_cache: cache hit unusable ({exc}); rebuilding",
              file=sys.stderr)
        return None
    first = Path(next(iter(outputs.values()))["dest"])
    _annotate(name, "hit", digest, first.parent, quiet)
    result = dict(meta)
    result.update({"result": "hit", "key": digest, "material": lines})
    return result


def cached_files(name: str, material, outputs: dict, *,
                 extra_fn=None, quiet: bool = False) -> dict:
    """Cache several co-produced files under one key.

    ``outputs`` maps a stable artifact file name to a dict with keys
    ``dest`` (requested output Path), ``producer`` (callable taking a Path),
    and optional ``mode`` (default 0644).  Every artifact is published
    atomically with the same key so hit/miss decisions never mix generations.

    ``extra_fn`` (optional) is called once after a cache miss/bypass and
    returns JSON-serializable metadata (e.g. a builder summary) stored with
    the entry and replayed from metadata on a hit, so a hit never has to
    recompute the producer's in-memory bookkeeping.
    """
    digest, lines = build_digest(name, material)
    out_dirs = [Path(spec["dest"]).parent for spec in outputs.values()]
    for directory in out_dirs:
        directory.mkdir(parents=True, exist_ok=True)

    if not cache_enabled():
        meta = {}
        for file_name, spec in outputs.items():
            dest = Path(spec["dest"])
            spec["producer"](dest)
            if not dest.is_file():
                raise RuntimeError(
                    f"overlay cache producer produced no file: {dest}")
            meta[file_name] = {"sha256": sha256_file(dest),
                               "bytes": dest.stat().st_size}
        result = {"result": "bypass", "key": digest, "files": meta}
        if extra_fn is not None:
            result["extra"] = extra_fn()
        return result

    root = cache_root()
    entry = root / f"{name}-{digest[:32]}"
    meta_path = entry / "meta.json"
    if meta_path.is_file():
        meta = _read_meta(meta_path)
        extra = meta.get("extra")
        if (meta.get("key") == digest and
                (extra_fn is None or isinstance(extra, dict)) and
                all((entry / file_name).is_file() for file_name in outputs)):
            try:
                for file_name, spec in outputs.items():
                    install_file(entry / file_name, Path(spec["dest"]),
                                 spec.get("mode", 0o644))
            except OSError as exc:
                print(f"overlay_cache: cache hit unusable ({exc}); rebuilding",
                      file=sys.stderr)
            else:
                first = Path(next(iter(outputs.values()))["dest"])
                _annotate(name, "hit", digest, first.parent, quiet)
                result = dict(meta)
                result.update({"result": "hit", "key": digest,
                               "material": lines})
                return result

    root.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(dir=str(root), prefix=f".tmp-{name}-"))
    try:
        meta = {"files": {}}
        for file_name, spec in outputs.items():
            target = work / file_name
            spec["producer"](target)
            if not target.is_file():
                raise RuntimeError(
                    f"overlay cache producer produced no file: {target}")
            mode = spec.get("mode", 0o644)
            target.chmod(mode)
            meta["files"][file_name] = {
                "sha256": sha256_file(target),
                "bytes": target.stat().st_size,
                "mode": mode,
            }
        if extra_fn is not None:
            meta["extra"] = extra_fn()
        meta.update({
            "format": KEY_FORMAT,
            "name": name,
            "key": digest,
            "material": lines,
        })
        (work / "meta.json").write_text(
            json.dumps(meta, indent=2, sort_keys=True) + "\n")
        try:
            os.replace(work, entry)
        except OSError:
            shutil.rmtree(work, ignore_errors=True)
            if _read_meta(meta_path).get("key") != digest:
                raise
        for file_name, spec in outputs.items():
            source = entry / file_name
            if not source.is_file():
                source = work / file_name
            install_file(source, Path(spec["dest"]), spec.get("mode", 0o644))
        first = Path(next(iter(outputs.values()))["dest"])
        _annotate(name, "build", digest, first.parent, quiet)
        result = dict(meta)
        result.update({"result": "build", "key": digest})
        return result
    finally:
        if work.exists():
            shutil.rmtree(work, ignore_errors=True)


def _main(argv=None) -> int:
    import argparse
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="cmd", required=True)
    extract = sub.add_parser("tar-member",
                             help="cache-extract one member from a tar archive")
    extract.add_argument("--name", required=True)
    extract.add_argument("--archive", required=True, type=Path)
    extract.add_argument("--member", required=True)
    extract.add_argument("--out", required=True, type=Path)
    extract.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)
    if args.cmd == "tar-member":
        try:
            material = [
                "archive=" + fingerprint_file(args.archive),
                "member=" + args.member,
                "codec=tar-member-v1",
            ]
            cached_bytes(
                args.name, material, args.out,
                lambda: _tar_member_extract(args.archive, args.member),
                mode=0o644, quiet=args.quiet)
        except (OSError, RuntimeError, KeyError, ValueError) as exc:
            print(f"overlay_cache: tar-member: {exc}", file=sys.stderr)
            return 2
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(_main())
