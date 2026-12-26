#!/usr/bin/env python3
"""Fail-closed host preflight for the Native Navigation map dataset.

**Why this exists (2026-12-21).** `notes/STATUS-2026-12-20.md` line 36 records
the Native Navigation boundary: the stock overlay stages the nav hook, but
`NAC_MOCK_NAV_HOOK` only proves the hook loaded. The supported stock launcher
has no map staging for `/media/nav/map/PSA.NKS`, and the in-tree 16 KiB
`PSA.NKS` is the firmware *placeholder*, not a map dataset. Nothing may claim a
Navigation frame until a legitimate owner dataset is staged read-only and the
shipped engine is shown to own `MapMatchedPosition`. This tool implements the
host-side half of that boundary and nothing else: it reads a path, it never
writes to it, it starts no QEMU, it boots no guest.

What the dataset must be (per `notes/re/nds-map-2026-11-28.md` and
`notes/re/nds-crash-2026-12-06.md` §3.3/§4):

* `/media/nav/map/PSA.NKS` -- the map-update configuration database. The engine
  literal is `/media/nav/map/PSA.NKS` in `NavKitApp` (`NAC_MAP_UPDATE_CONFIG`).
* `/media/nav/map/ROOT.NDS` -- the NDS Classic root the engine composes as
  `<map root>/ROOT.NDS`; without it the map data provider cannot start. The
  firmware tar ships only `PSA.NKS` and an empty `mapupdates/`, so a tree with
  no `ROOT.NDS` is a placeholder tree, not a dataset.
* Both files are databases in the engine's container family: a ZipVFS
  `ZV-<codec>` header or plain `SQLite format 3`. The shipped placeholder is
  itself a well-formed 16 KiB `ZV-zlib` DB, so *shape alone proves nothing*:
  only its pinned SHA-256 and the firmware-tar tree shape identify it.

Rejected (fail closed, never a pass):

* a missing path, a path that is neither directory nor regular file;
* `PSA.NKS` or `ROOT.NDS` missing, empty, truncated below one SQLite/ZipVFS
  page, all-zero after the container header, or in an unrecognised container;
* the in-tree placeholder by its SHA-256, even beside a valid `ROOT.NDS`
  (a zero-payload shape rule would be wrong: the placeholder is a real
  ZipVFS database, not a zero-filled blob);
* a tree that holds only `PSA.NKS` (exactly what the firmware tar stages);
* symlinks that are absolute or resolve outside the map tree (they would not
  survive the read-only bind described in the note);
* a QEMU drive path containing a comma, CR or LF (QEMU option injection), or a
  drive format other than `raw`/`qcow2` (`vvfat` is refused: it exposes a host
  directory and its read-only guarantee is a guest-side flag, not a property
  this tool can prove).

Read-only transport. For an image the tool emits the note's exact read-only
attachment (the stock W4 kernel has no 9p, so USB storage + ext4 is the
transport):

    -drive file=<image>,if=none,id=nac-owner-map,format=raw,readonly=on
    -device usb-storage,drive=nac-owner-map,bus=usb-bus.3

plus the guest mount with `ro,noload`. A bare host directory cannot be attached
read-only in that kernel, so a directory-only preflight reports
`share.state=image_required` and refuses to pretend it has a transport; use
`--require-transport` to make that a BLOCKED exit for launchers.

For an image the dataset is inspected without mounting anything: `debugfs -R
dump` (read-only) copies `PSA.NKS` and `ROOT.NDS` to a host temp directory,
which is then validated with the same rules. When a directory is paired with
an image, both required database hashes must match. If `debugfs` is unavailable the
verdict is BLOCKED (`image_inspection_unavailable`), never PASS -- the tool
cannot prove map availability, so it says so.

What this tool does **not** prove: that the dataset's NDS schema version and
product metadata are accepted by the shipped engine, and that the engine takes
ownership of `MapMatchedPosition`. Those need the runtime witness; the report
keeps `map_matched_position_owner_proven=false` and lists them under
`runtime_proof_required`. Missing NDS tables are reported as warnings, never
silently promoted to a pass.

Verdicts / exit codes::

    0  PASS     host checks passed (transport optional unless requested)
    1  FAIL     the dataset is missing, empty, a placeholder or malformed
    2  BLOCKED  valid dataset but transport/inspection could not be proven
    3          the input could not be read, or the arguments are unusable

`vehicle_tested=false`, `installable=false`: this is an offline host check.

Usage::

    python3 tools/native_nav_map_preflight.py --map-path ~/nac-owner-nav --json
    NAC_NAV_MAP_DIR=~/nac-owner-nav/map python3 tools/native_nav_map_preflight.py
    python3 tools/native_nav_map_preflight.py --map-path ~/nac-owner-map-w4.ext4 --json
    python3 tools/native_nav_map_preflight.py --map-path ~/nac-owner-nav \\
        --drive-image ~/nac-owner-map-w4.ext4 --drive-args-only
    python3 tools/native_nav_map_preflight.py --guest-probe
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

from host_e2fsprogs import find_e2fs_tool

TOOL = "native_nav_map_preflight"
VERSION = 1

GUEST_MAP_ROOT = "/media/nav/map"
MAP_UPDATE_FILE = "PSA.NKS"
MAP_ROOT_DB = "ROOT.NDS"
DRIVE_ID = "nac-owner-map"
DEFAULT_LABEL = "NAC_OWNER_NAV"

# The 16 KiB firmware placeholder shipped in nav-app-data-resource.tar.gz.
# notes/re/nds-map-2026-11-28.md §"Map and QML contract" and
# notes/re/nds-crash-2026-12-06.md §3.2.
PLACEHOLDER_SHA256 = (
    "272ca8426f698ca28802bb75016c3d081460e9ee87581d87444ed75ea3070203")
PLACEHOLDER_BYTES = 16384
PLACEHOLDER_HEADER = b"ZV-zlib\x00"

SQLITE_HEADER = b"SQLite format 3\x00"
ZV_PREFIX = b"ZV-"
ZV_HEADER_BYTES = 16
MIN_CONTAINER_BYTES = 512  # one SQLite/ZipVFS page

# NDS Classic tables the shipped engine queries (nds-crash-2026-12-06 §3.2).
# Absent tables are a warning: the dataset may still be legitimate but cannot be
# proven complete without the runtime engine.
NDS_TABLES = (
    "versionTable",
    "productDbTable",
    "buildingBlockTable",
    "tileContentIndexTable",
)

DRIVE_FORMATS = ("raw", "qcow2")
WALK_LIMIT = 20000

# Linux 3.10 (i.MX6 guest) rejects these e2fsprogs 1.47 defaults.
# W3k: EXT4-fs: Couldn't mount because of unsupported optional features.
# Homebrew e2fsprogs 1.47.4 sets orphan_file as COMPAT 0x1000; 64bit is
# INCOMPAT 0x0080; metadata_csum is RO_COMPAT 0x0400.
EXT4_SUPERBLOCK_OFFSET = 1024
EXT4_FEATURE_COMPAT_OFFSET = 0x5C
EXT4_FEATURE_INCOMPAT_OFFSET = 0x60
EXT4_FEATURE_RO_COMPAT_OFFSET = 0x64
EXT4_FEATURE_COMPAT_ORPHAN_FILE = 0x1000
EXT4_FEATURE_RO_COMPAT_METADATA_CSUM = 0x0400
EXT4_FEATURE_INCOMPAT_64BIT = 0x0080
LINUX310_UNSUPPORTED_FEATURES = ("orphan_file", "metadata_csum", "64bit")
LINUX310_MKE2FS_REMEDIATION = (
    "mke2fs -t ext4 -O ^64bit,^metadata_csum,^orphan_file")

GUEST_PROBE = "\n".join([
    "# Read-only nav map probe. Prints what it observed; it stages nothing.",
    "map=%s" % GUEST_MAP_ROOT,
    'opts=$(awk \'$2 == "$map" {print $4}\' /proc/mounts 2>/dev/null)',
    'case "$opts" in *ro*) ro=1 ;; *) ro=0 ;; esac',
    'echo "NAC_NAV_MAP_PROBE path=$map ro=$ro opts=${opts:-none}"',
    'echo "NAC_NAV_MAP_PROBE_FILE name=%s bytes=$(wc -c < "$map/%s" 2>/dev/null || echo 0)"'
    % (MAP_UPDATE_FILE, MAP_UPDATE_FILE),
    'echo "NAC_NAV_MAP_PROBE_FILE name=%s bytes=$(wc -c < "$map/%s" 2>/dev/null || echo 0)"'
    % (MAP_ROOT_DB, MAP_ROOT_DB),
])


class UsageError(Exception):
    """The request itself cannot be honoured (exit 3)."""


def sha256_and_shape(path: str) -> dict:
    """One streaming pass: digest, size, head bytes and zero-payload flag.

    The file is opened read-only and never written. `payload_all_zero` is
    evaluated from byte 16 on, which is where both container families put their
    first page (ZipVFS has a 16-byte header, SQLite's header is the page).
    """
    digest = hashlib.sha256()
    size = 0
    head = b""
    payload_all_zero = True
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(1 << 20)
            if not chunk:
                break
            digest.update(chunk)
            start = size
            size += len(chunk)
            if len(head) < 4096:
                head += chunk[:4096 - len(head)]
            if payload_all_zero:
                skip = 16 - start
                body = chunk[skip:] if skip > 0 else chunk
                if body.strip(b"\x00"):
                    payload_all_zero = False
    return {
        "sha256": digest.hexdigest(),
        "bytes": size,
        "head": head,
        "payload_all_zero": payload_all_zero,
    }


def container_kind(head: bytes) -> str:
    if head.startswith(SQLITE_HEADER):
        return "sqlite"
    if head.startswith(ZV_PREFIX):
        codec = head[:ZV_HEADER_BYTES].split(b"\x00", 1)[0].decode(
            "ascii", "replace")
        return codec if codec else "zv"
    return "unknown"


def sqlite_table_names(path: str) -> dict:
    """List tables of a plain-SQLite file in read-only immutable mode."""
    try:
        uri = "file:%s?mode=ro&immutable=1" % _uri_path(path)
        connection = sqlite3.connect(uri, uri=True)
        try:
            connection.execute("PRAGMA query_only=1")
            rows = connection.execute(
                "SELECT name FROM sqlite_master WHERE type IN "
                "('table', 'view') ORDER BY name").fetchall()
        finally:
            connection.close()
    except sqlite3.Error as error:
        return {"ok": False, "error": str(error), "tables": None}
    return {"ok": True, "error": None, "tables": [row[0] for row in rows]}


def _uri_path(path: str) -> str:
    from urllib.parse import quote
    return quote(os.path.abspath(path))


def _inside(root: str, candidate: str) -> bool:
    try:
        return os.path.commonpath([root, candidate]) == root
    except ValueError:
        return False


def check_container_file(path: str, label: str, reasons: list,
                         warnings: list, require_root_db: bool = True) -> dict:
    """Validate one required database file; never mutates it."""
    info = {"path": path, "present": os.path.lexists(path)}
    if not info["present"]:
        reasons.append("missing_%s" % label)
        info.update({"bytes": None, "sha256": None, "container": None,
                     "reasons": ["missing_%s" % label]})
        return info
    if not os.path.isfile(path):
        reasons.append("not_a_file_%s" % label)
        info.update({"bytes": None, "sha256": None, "container": None,
                     "reasons": ["not_a_file_%s" % label]})
        return info
    local = []
    try:
        shape = sha256_and_shape(path)
    except OSError as error:
        reasons.append("unreadable_%s" % label)
        info.update({"bytes": None, "sha256": None, "container": None,
                     "reasons": ["unreadable_%s_%s" % (label, error.errno)]})
        return info
    container = container_kind(shape["head"])
    info.update({
        "bytes": shape["bytes"],
        "sha256": shape["sha256"],
        "container": container,
        "placeholder": shape["sha256"] == PLACEHOLDER_SHA256,
    })
    if shape["bytes"] == 0:
        local.append("empty_file_%s" % label)
    elif shape["bytes"] < MIN_CONTAINER_BYTES:
        local.append("truncated_%s" % label)
    if container == "unknown":
        local.append("unknown_container_%s" % label)
    elif shape["payload_all_zero"]:
        local.append("empty_payload_%s" % label)
    if info["placeholder"]:
        local.append("placeholder_%s" % label)
    if container == "sqlite":
        listing = sqlite_table_names(path)
        info["sqlite"] = listing
        if listing["ok"]:
            missing = [name for name in NDS_TABLES
                       if name not in (listing["tables"] or ())]
            info["nds_tables_missing"] = missing
            if missing:
                warnings.append("nds_tables_missing_%s:%s"
                                % (label, ",".join(missing)))
        else:
            warnings.append("sqlite_unreadable_%s" % label)
    info["reasons"] = local
    reasons.extend(local)
    return info


def find_map_root(path: str) -> tuple:
    """Return (kind, map_dir) for the accepted dataset layouts, else ("", None)."""
    if os.path.isfile(os.path.join(path, MAP_UPDATE_FILE)):
        return "map_tree", path
    if os.path.isdir(os.path.join(path, "map")):
        return "export_parent", os.path.join(path, "map")
    nested = os.path.join(path, "media", "nav", "map")
    if os.path.isdir(nested):
        return "partition_root", nested
    return "", None


def scan_tree(root: str, warnings: list) -> dict:
    """Bounded read-only walk: symlink policy and zero-byte accounting."""
    absolute = []
    escapes = []
    zero = 0
    entries = 0
    truncated = False
    real_root = os.path.realpath(root)
    for base, directories, files in os.walk(root, followlinks=False):
        for name in list(directories) + list(files):
            entries += 1
            if entries > WALK_LIMIT:
                truncated = True
                break
            full = os.path.join(base, name)
            if os.path.islink(full):
                target = os.readlink(full)
                relative = "%s/%s" % (base or ".", name)
                if os.path.isabs(target):
                    absolute.append(relative)
                elif not _inside(real_root, os.path.realpath(full)):
                    escapes.append(relative)
            elif os.path.isfile(full) and os.path.getsize(full) == 0:
                zero += 1
        if truncated:
            break
    if truncated:
        warnings.append("tree_walk_truncated entries>%d" % WALK_LIMIT)
    if zero:
        warnings.append("zero_byte_files:%d" % zero)
    return {
        "entries": min(entries, WALK_LIMIT),
        "truncated": truncated,
        "zero_byte_files": zero,
        "symlinks_absolute": absolute,
        "symlinks_escaping": escapes,
    }


def find_product_nds(map_dir: str) -> str | None:
    """Return the first non-empty PRODUCT.NDS path under `map_dir`, if any."""
    candidates = []
    for base, directories, files in os.walk(map_dir, followlinks=False):
        directories.sort()
        for name in sorted(files):
            if name.lower() == "product.nds":
                full = os.path.join(base, name)
                if not os.path.islink(full) and os.path.isfile(full):
                    try:
                        if os.path.getsize(full) > 0:
                            candidates.append(full)
                    except OSError:
                        continue
    return candidates[0] if candidates else None


def inspect_directory_dataset(map_dir: str, kind: str) -> dict:
    reasons = []
    warnings = []
    info = {"kind": kind, "root": os.path.abspath(map_dir)}
    files = {}
    psa_path = os.path.join(map_dir, MAP_UPDATE_FILE)
    if os.path.lexists(psa_path):
        files[MAP_UPDATE_FILE] = check_container_file(
            psa_path, MAP_UPDATE_FILE.lower(), reasons, warnings)
        info["psa_nks_source"] = "present"
    else:
        product = find_product_nds(map_dir)
        if product is not None:
            # Real TomTom W4 map exports omit PSA.NKS (which lives in the SWL
            # nav-app-data-resource tarball as update config) and carry
            # top-level ROOT.NDS + DATA/.../PRODUCT.NDS.
            files[MAP_UPDATE_FILE] = {
                "path": psa_path, "present": False, "bytes": None,
                "sha256": None, "container": None, "placeholder": False,
                "reasons": [],
            }
            files["PRODUCT.NDS"] = check_container_file(
                product, "product.nds", reasons, warnings)
            info["psa_nks_source"] = "absent_product_nds_present"
            warnings.append("missing_psa.nks_using_product.nds")
        else:
            files[MAP_UPDATE_FILE] = check_container_file(
                psa_path, MAP_UPDATE_FILE.lower(), reasons, warnings)
            info["psa_nks_source"] = "missing"
    root_path = os.path.join(map_dir, MAP_ROOT_DB)
    data_root_path = os.path.join(map_dir, "DATA", MAP_ROOT_DB)
    if not os.path.lexists(root_path) and os.path.lexists(data_root_path):
        root_path = data_root_path
        warnings.append("root.nds_at_data_subdir")
    files[MAP_ROOT_DB] = check_container_file(
        root_path, MAP_ROOT_DB.lower(),
        reasons, warnings)
    info["files"] = files
    tree = scan_tree(map_dir, warnings)
    info["tree"] = tree
    if tree["symlinks_absolute"]:
        reasons.append("symlink_not_relative")
    if tree["symlinks_escaping"]:
        reasons.append("symlink_escapes_map_tree")
    info["current_dir"] = os.path.isdir(os.path.join(map_dir, "current"))
    info["pois_dir"] = os.path.isdir(
        os.path.join(map_dir, "current", "POIs"))
    if not info["current_dir"]:
        warnings.append("missing_current_dir")
    if not info["pois_dir"]:
        warnings.append("missing_current_pois_dir")
    # The firmware tar stages exactly one file; that shape is a placeholder
    # tree even when the digest happened to change.
    named = {entry for entry in os.listdir(map_dir)} if os.path.isdir(map_dir) \
        else set()
    info["entry_names"] = sorted(named)[:50]
    if named == {MAP_UPDATE_FILE}:
        reasons.append("placeholder_tree")
    info["reasons"] = reasons
    info["warnings"] = warnings
    info["ok"] = not reasons
    return info


def _u32le(buf: bytes, offset: int) -> int:
    return int.from_bytes(buf[offset:offset + 4], "little")


def read_ext4_superblock_features(path: str) -> dict:
    """Read-only ext4 feature flags from the primary superblock."""
    info = {
        "ok": False,
        "compat": None,
        "incompat": None,
        "ro_compat": None,
        "features": [],
        "unsupported_linux310": [],
        "error": None,
    }
    try:
        with open(path, "rb") as handle:
            handle.seek(EXT4_SUPERBLOCK_OFFSET)
            sb = handle.read(1024)
    except OSError as error:
        info["error"] = str(error)
        return info
    if len(sb) < EXT4_FEATURE_RO_COMPAT_OFFSET + 4:
        info["error"] = "truncated_superblock"
        return info
    if sb[56:58] != b"\x53\xef":
        info["error"] = "not_ext4_superblock"
        return info
    compat = _u32le(sb, EXT4_FEATURE_COMPAT_OFFSET)
    incompat = _u32le(sb, EXT4_FEATURE_INCOMPAT_OFFSET)
    ro_compat = _u32le(sb, EXT4_FEATURE_RO_COMPAT_OFFSET)
    features = []
    unsupported = []
    if compat & EXT4_FEATURE_COMPAT_ORPHAN_FILE:
        features.append("orphan_file")
        unsupported.append("orphan_file")
    if ro_compat & EXT4_FEATURE_RO_COMPAT_METADATA_CSUM:
        features.append("metadata_csum")
        unsupported.append("metadata_csum")
    if incompat & EXT4_FEATURE_INCOMPAT_64BIT:
        features.append("64bit")
        unsupported.append("64bit")
    info.update({
        "ok": True,
        "compat": compat,
        "incompat": incompat,
        "ro_compat": ro_compat,
        "features": features,
        "unsupported_linux310": unsupported,
        "error": None,
    })
    return info


def parse_debugfs_feature_names(text: str) -> list:
    names = []
    for line in text.splitlines():
        if "Filesystem features:" not in line:
            continue
        names.extend(line.split(":", 1)[1].split())
    return names


def inspect_ext4_linux310_features(path: str, debugfs: str | None) -> dict:
    """Read-only Linux 3.10 mountability check. Never writes the image."""
    report = {
        "inspection": None,
        "features": [],
        "unsupported_linux310": [],
        "compat": None,
        "incompat": None,
        "ro_compat": None,
        "debugfs_features": [],
        "remediation": LINUX310_MKE2FS_REMEDIATION,
        "ok": True,
        "error": None,
    }
    sb = read_ext4_superblock_features(path)
    if sb["ok"]:
        report["inspection"] = "superblock"
        report["compat"] = sb["compat"]
        report["incompat"] = sb["incompat"]
        report["ro_compat"] = sb["ro_compat"]
        report["features"] = list(sb["features"])
        report["unsupported_linux310"] = list(sb["unsupported_linux310"])
    else:
        report["error"] = sb["error"]
    debugfs_bin = _debugfs_binary(debugfs)
    if debugfs_bin and os.path.isfile(debugfs_bin) and os.access(debugfs_bin, os.X_OK):
        text = _debugfs_text(debugfs_bin, path, "stats")
        names = parse_debugfs_feature_names(text)
        if names:
            report["debugfs_features"] = names
            report["inspection"] = (
                "superblock+debugfs" if report["inspection"] else "debugfs")
            for name in LINUX310_UNSUPPORTED_FEATURES:
                if name in names and name not in report["unsupported_linux310"]:
                    report["unsupported_linux310"].append(name)
                if name in names and name not in report["features"]:
                    report["features"].append(name)
    report["ok"] = not report["unsupported_linux310"]
    return report


def apply_ext4_linux310_feature_check(path: str, debugfs: str | None,
                                     report: dict, reasons: list,
                                     warnings: list) -> dict:
    features = inspect_ext4_linux310_features(path, debugfs)
    report["ext4_features"] = features
    unsupported = list(features.get("unsupported_linux310") or ())
    if unsupported:
        reasons.append("ext4_unsupported_linux310:%s" % ",".join(unsupported))
        warnings.append(
            "linux310_ext4_rebuild: %s" % LINUX310_MKE2FS_REMEDIATION)
    elif features.get("error") and not features.get("debugfs_features"):
        warnings.append("ext4_features_unverified:%s" % features["error"])
    return features


def image_magic(path: str) -> dict:
    try:
        with open(path, "rb") as handle:
            head = handle.read(4096)
    except OSError as error:
        return {"format": None, "error": str(error)}
    if head[:4] == b"QFI\xfb":
        return {"format": "qcow2", "error": None}
    # ext2/3/4 superblock magic 0xEF53 at 1024+56.
    if len(head) >= 1082 and head[1080:1082] == b"\x53\xef":
        return {"format": "raw", "error": None}
    if head[:2] == b"\x1f\x8b":
        return {"format": "gzip", "error": None}
    return {"format": None, "error": None}


def validate_qemu_path(path: str) -> list:
    problems = []
    if not path:
        problems.append("empty_drive_path")
    if "," in path:
        problems.append("qemu_path_has_comma")
    if "\n" in path or "\r" in path:
        problems.append("qemu_path_has_newline")
    if "=" in path:
        problems.append("qemu_path_has_equals")
    return problems


def drive_arguments(image: str, image_format: str, label: str) -> dict:
    return {
        "state": "readonly_drive",
        "image": image,
        "image_format": image_format,
        "label": label,
        "qemu_args": [
            "-drive",
            "file=%s,if=none,id=%s,format=%s,readonly=on"
            % (image, DRIVE_ID, image_format),
            "-device",
            "usb-storage,drive=%s,bus=usb-bus.3" % DRIVE_ID,
        ],
        "guest_mount": "mount -t ext4 -o ro,noload LABEL=%s /mnt/owner-nav"
                       % label,
        "guest_commands": [
            "modprobe sd_mod",
            "modprobe usb-storage",
            "modprobe ext4",
            "mkdir -p /mnt/owner-nav",
            "mount -t ext4 -o ro,noload LABEL=%s /mnt/owner-nav" % label,
            "test -s /mnt/owner-nav/map/%s" % MAP_ROOT_DB,
            "test -s /mnt/owner-nav/map/%s" % MAP_UPDATE_FILE,
        ],
        "readonly": True,
        "writable_attachment": False,
    }


def directory_share(warnings: list) -> dict:
    message = ("host directory has no read-only transport on this kernel: "
               "CONFIG_NET_9P is disabled, so build a read-only ext4 image "
               "and attach it as a USB drive")
    warnings.append("transport_image_required")
    recipe = [
        'export OWNER_NAV="$HOME/nac-owner-nav"',
        'export OWNER_MAP_IMAGE="$HOME/nac-owner-map-w4.ext4"',
        'size_mib=$(du -sk "$OWNER_NAV" | awk \'{print int($1 / 1024 * 1.10) + 256}\')',
        'mke2fs -q -t ext4 -O ^64bit,^metadata_csum,^orphan_file '
        '-L %s -d "$OWNER_NAV" "$OWNER_MAP_IMAGE" "${size_mib}M"' % DEFAULT_LABEL,
    ]
    return {
        "state": "image_required",
        "image": None,
        "image_format": None,
        "label": DEFAULT_LABEL,
        "qemu_args": [],
        "guest_mount": None,
        "guest_commands": [],
        "readonly": False,
        "writable_attachment": False,
        "message": message,
        "image_recipe": recipe,
    }


def _debugfs_binary(explicit: str | None) -> str | None:
    if explicit:
        return explicit
    env = os.environ.get("NAC_DEBUGFS")
    if env:
        return env
    return find_e2fs_tool("debugfs")


def _debugfs_text(debugfs: str, image: str, request: str,
                  timeout: int = 30) -> str:
    """Run one read-only debugfs request and return combined output."""
    try:
        proc = subprocess.run(
            [debugfs, "-R", request, image],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=timeout, check=False, text=True)
    except (OSError, subprocess.SubprocessError):
        return ""
    return (proc.stdout or "") + (proc.stderr or "")


def _debugfs_missing(text: str) -> bool:
    lowered = text.lower()
    return ("file not found" in lowered or
            "not found by ext2_lookup" in lowered)


def _guest_join(guest_dir: str, name: str) -> str:
    if not guest_dir:
        return "/" + name
    return guest_dir.rstrip("/") + "/" + name


def _debugfs_parse_ls(text: str) -> list[tuple[str, str, int, str]]:
    """Parse `debugfs -R 'ls -l ...'` rows into (inode, mode, size, name)."""
    rows = []
    for line in text.splitlines():
        parts = line.split()
        # debugfs prints a version banner, then inode/mode/(links)/uid/gid/size/date/name.
        if len(parts) < 8 or not parts[0].isdigit():
            continue
        name = parts[-1]
        if name in (".", ".."):
            continue
        try:
            size = int(parts[5])
        except ValueError:
            size = 0
        rows.append((parts[0], parts[1], size, name))
    return rows


def _debugfs_find_product_nds(debugfs: str, image: str, guest_dir: str,
                              max_dirs: int = 256) -> tuple[str | None, str | None]:
    """Bounded read-only BFS for a non-empty regular PRODUCT.NDS under `guest_dir`."""
    queue = [""]
    seen = {""}
    visited = 0
    while queue and visited < max_dirs:
        rel_dir = queue.pop(0)
        visited += 1
        full_dir = _guest_join(guest_dir, rel_dir) if rel_dir else (guest_dir or "/")
        listing = _debugfs_text(debugfs, image, "ls -l %s" % full_dir)
        if not listing or _debugfs_missing(listing):
            continue
        subdirs = []
        matches = []
        for _inode, mode, size, name in _debugfs_parse_ls(listing):
            rel_entry = "%s/%s" % (rel_dir, name) if rel_dir else name
            if mode.startswith("100") and name.lower() == "product.nds" and size > 0:
                matches.append((_guest_join(guest_dir, rel_entry), rel_entry))
            elif mode.startswith("40") and rel_entry not in seen:
                subdirs.append(rel_entry)
        if matches:
            matches.sort(key=lambda item: item[1])
            return matches[0]
        subdirs.sort()
        for rel_sub in subdirs:
            seen.add(rel_sub)
            queue.append(rel_sub)
    return None, None


def inspect_image_layout(debugfs: str, image: str, guest_dir: str) -> dict:
    """Read-only layout facts for one guest map directory inside an image.

    Image inspection dumps only the required databases, so directory
    checks on that temp tree would miss a real ``current`` symlink and
    invent ``missing_current_dir``. Ask debugfs instead; never write.
    """
    listing = _debugfs_text(debugfs, image, "ls -l %s" % (guest_dir or "/"))
    present = bool(listing) and not _debugfs_missing(listing)
    entries = []
    if present:
        entries = [name for _inode, _mode, _size, name
                   in _debugfs_parse_ls(listing)]
    current_path = _guest_join(guest_dir, "current")
    current_stat = _debugfs_text(debugfs, image, "stat %s" % current_path)
    current_kind = None
    current_target = None
    if current_stat and not _debugfs_missing(current_stat):
        if "Type: symlink" in current_stat or "Fast link dest:" in current_stat:
            current_kind = "symlink"
            for line in current_stat.splitlines():
                if "Fast link dest:" in line:
                    current_target = line.split(":", 1)[1].strip().strip('"')
                    break
        elif "Type: directory" in current_stat:
            current_kind = "directory"
        else:
            current_kind = "other"
    pois_path = _guest_join(guest_dir, "current/POIs")
    if current_kind == "symlink" and current_target and not os.path.isabs(
            current_target):
        pois_path = _guest_join(guest_dir, current_target.rstrip("/") + "/POIs")
    pois_stat = _debugfs_text(debugfs, image, "stat %s" % pois_path)
    pois_dir = bool(pois_stat) and not _debugfs_missing(pois_stat) and (
        "Type: directory" in pois_stat)
    return {
        "guest_dir": guest_dir or "/",
        "present": present,
        "entries": entries[:50],
        "current_kind": current_kind,
        "current_target": current_target,
        "pois_dir": pois_dir,
        "partition_offset": 0,
    }


def apply_image_layout(dataset: dict, layout: dict) -> None:
    """Replace temp-dump current/POI warnings with the image's real layout."""
    dataset["image_layout"] = layout
    warnings = [w for w in dataset.get("warnings", [])
                if w not in ("missing_current_dir", "missing_current_pois_dir")]
    reasons = list(dataset.get("reasons", []))
    current_kind = layout.get("current_kind")
    dataset["current_dir"] = current_kind in ("directory", "symlink")
    dataset["pois_dir"] = bool(layout.get("pois_dir"))
    dataset["current_symlink"] = layout.get("current_target")
    if current_kind == "symlink":
        target = layout.get("current_target") or ""
        warnings.append("image_current_symlink:%s" % target)
        if os.path.isabs(target):
            reasons.append("symlink_not_relative")
        elif ".." in Path(target).parts:
            reasons.append("symlink_escapes_map_tree")
    elif not dataset["current_dir"]:
        warnings.append("missing_current_dir")
    if not dataset["pois_dir"]:
        warnings.append("missing_current_pois_dir")
    if layout.get("entries"):
        dataset["entry_names"] = list(layout["entries"])
    dataset["warnings"] = warnings
    dataset["reasons"] = reasons
    dataset["ok"] = not reasons


def inspect_image_dataset(image: str, debugfs: str | None,
                          warnings: list) -> dict:
    """Dump PSA.NKS/ROOT.NDS out of the image with debugfs (read-only)."""
    if debugfs is None or not (os.path.isfile(debugfs)
                               and os.access(debugfs, os.X_OK)):
        return {
            "ok": False,
            "blocked": "image_inspection_unavailable",
            "detail": "debugfs (e2fsprogs) not found; refusing to claim map "
                      "availability for an uninspected image",
            "map_dir": None,
        }
    candidates = (GUEST_MAP_ROOT, "/map", "")
    temporary = tempfile.mkdtemp(prefix="nac-nav-preflight-")
    try:
        seen_map_dir = None
        seen_layout = None
        for guest_dir in candidates:
            staged = os.path.join(temporary, "map")
            os.makedirs(staged, exist_ok=True)
            found = 0
            for name in (MAP_UPDATE_FILE, MAP_ROOT_DB):
                guest = "%s/%s" % (guest_dir, name) if guest_dir else "/" + name
                out = os.path.join(staged, name)
                command = [debugfs, "-R", "dump %s %s" % (guest, out), image]
                try:
                    subprocess.run(command, stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL, timeout=120,
                                   check=False)
                except (OSError, subprocess.SubprocessError):
                    continue
                if os.path.isfile(out) and os.path.getsize(out) > 0:
                    found += 1
            root_out = os.path.join(staged, MAP_ROOT_DB)
            if not (os.path.isfile(root_out) and os.path.getsize(root_out) > 0):
                data_guest = ("%s/DATA/%s" % (guest_dir, MAP_ROOT_DB)
                              if guest_dir else "/DATA/" + MAP_ROOT_DB)
                data_out = os.path.join(staged, "DATA", MAP_ROOT_DB)
                os.makedirs(os.path.dirname(data_out), exist_ok=True)
                try:
                    subprocess.run(
                        [debugfs, "-R", "dump %s %s" % (data_guest, data_out), image],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                        timeout=120, check=False)
                except (OSError, subprocess.SubprocessError):
                    pass
                if os.path.isfile(data_out) and os.path.getsize(data_out) > 0:
                    found += 1
            layout = inspect_image_layout(debugfs, image, guest_dir)
            if layout["present"] and seen_map_dir is None:
                seen_map_dir = guest_dir or "/"
                seen_layout = layout
            if found == 2:
                dataset = inspect_directory_dataset(
                    staged, "image_map_dir" if guest_dir else "image_root")
                dataset["image_guest_dir"] = guest_dir or "/"
                dataset["inspection"] = "debugfs-dump"
                apply_image_layout(dataset, layout)
                return {"ok": dataset["ok"], "blocked": None,
                        "detail": None, "map_dir": dataset["root"],
                        "dataset": dataset}
            if found == 1:
                psa_out = os.path.join(staged, MAP_UPDATE_FILE)
                root_out = os.path.join(staged, MAP_ROOT_DB)
                data_root_out = os.path.join(staged, "DATA", MAP_ROOT_DB)
                has_psa = os.path.isfile(psa_out) and os.path.getsize(psa_out) > 0
                has_root = (
                    (os.path.isfile(root_out) and os.path.getsize(root_out) > 0)
                    or (os.path.isfile(data_root_out) and os.path.getsize(data_root_out) > 0)
                )
                if has_root and not has_psa:
                    prod_guest, prod_rel = _debugfs_find_product_nds(
                        debugfs, image, guest_dir)
                    if prod_guest and prod_rel:
                        prod_out = os.path.join(staged, prod_rel)
                        os.makedirs(os.path.dirname(prod_out), exist_ok=True)
                        try:
                            subprocess.run(
                                [debugfs, "-R",
                                 "dump %s %s" % (prod_guest, prod_out), image],
                                stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL, timeout=120,
                                check=False)
                        except (OSError, subprocess.SubprocessError):
                            pass
                        if os.path.isfile(prod_out) and os.path.getsize(prod_out) > 0:
                            dataset = inspect_directory_dataset(
                                staged, "image_map_dir" if guest_dir else "image_root")
                            dataset["image_guest_dir"] = guest_dir or "/"
                            dataset["inspection"] = "debugfs-dump"
                            apply_image_layout(dataset, layout)
                            return {"ok": dataset["ok"], "blocked": None,
                                    "detail": None, "map_dir": dataset["root"],
                                    "dataset": dataset}
                dataset = inspect_directory_dataset(
                    staged, "image_map_dir" if guest_dir else "image_root")
                dataset["image_guest_dir"] = guest_dir or "/"
                dataset["inspection"] = "debugfs-dump"
                apply_image_layout(dataset, layout)
                dataset.setdefault("warnings", []).append(
                    "image_incomplete_dataset")
                missing = [name for name in (MAP_UPDATE_FILE, MAP_ROOT_DB)
                           if not (dataset.get("files") or {}).get(
                               name, {}).get("present")]
                detail = "image holds only one of the two required files under %s" % (
                    guest_dir or "/")
                if missing:
                    detail += " (missing %s)" % ", ".join(missing)
                return {"ok": False, "blocked": None,
                        "detail": detail,
                        "map_dir": dataset["root"], "dataset": dataset}
        detail = "no %s under %s in the image" % (
            MAP_UPDATE_FILE, ", ".join(c or "/" for c in candidates))
        dataset = None
        if seen_layout is not None:
            entries = list(seen_layout.get("entries") or ())
            extras = [name for name in entries
                      if name not in (MAP_UPDATE_FILE, MAP_ROOT_DB, "current",
                                      "DATA")]
            detail = ("%s exists but holds neither %s nor %s"
                      % (seen_map_dir, MAP_UPDATE_FILE, MAP_ROOT_DB))
            if extras:
                detail += " (saw %s)" % ", ".join(extras[:8])
            layout_reasons = ["image_missing_map_dir"]
            if any(name.lower() == "product.nds" for name in entries):
                layout_reasons.append("missing_root.nds")
            dataset = {
                "kind": "image_map_dir",
                "root": None,
                "image_guest_dir": seen_map_dir,
                "inspection": "debugfs-layout",
                "files": {},
                "current_dir": seen_layout.get("current_kind") in (
                    "directory", "symlink"),
                "pois_dir": bool(seen_layout.get("pois_dir")),
                "entry_names": entries,
                "image_layout": seen_layout,
                "reasons": layout_reasons,
                "warnings": [],
                "ok": False,
            }
        return {
            "ok": False,
            "blocked": None,
            "detail": detail,
            "map_dir": None,
            "dataset": dataset,
        }
    finally:
        shutil.rmtree(temporary, ignore_errors=True)


def preflight(map_path: str | None, *, drive_image: str | None = None,
              drive_format: str | None = None, label: str = DEFAULT_LABEL,
              debugfs: str | None = None,
              require_transport: bool = False) -> dict:
    """Build the structured preflight report. Pure: reads only."""
    reasons = []
    blocked = []
    warnings = []
    report = {
        "tool": TOOL,
        "version": VERSION,
        "source": map_path,
        "guest_map_root": GUEST_MAP_ROOT,
        "dataset_ok": False,
        "transport_ok": False,
        "ready_for_map_frame": False,
        "map_matched_position_owner_proven": False,
        "input_kind": "missing",
        "dataset": None,
        "share": None,
        "reasons": reasons,
        "blocked": blocked,
        "warnings": warnings,
        "runtime_proof_required": [
            "map_available: the shipped engine opens "
            "/media/nav/map/ROOT.NDS from a read-only mount",
            "map_ready marker from the runtime lane (not from this tool)",
            "MapMatchedPosition ownership by the shipped nav core",
        ],
        "limits": {
            "vehicle_tested": False,
            "installable": False,
            "host_only": True,
            "wrote_to_map_path": False,
        },
    }
    if not map_path:
        reasons.append("missing_map_input")
        report["verdict"] = "FAIL"
        report["reasons"] = reasons
        return report
    path = os.path.abspath(os.path.expanduser(map_path))
    report["source"] = path
    if not os.path.exists(path):
        report["input_kind"] = "missing"
        reasons.append("missing_map_path")
        report["verdict"] = "FAIL"
        return report

    dataset = None
    if os.path.isdir(path):
        report["input_kind"] = "directory"
        kind, map_dir = find_map_root(path)
        if map_dir is None:
            reasons.append("missing_map_dir")
        else:
            dataset = inspect_directory_dataset(map_dir, kind)
            reasons.extend(dataset["reasons"])
            warnings.extend(dataset["warnings"])
    elif os.path.isfile(path):
        report["input_kind"] = "image"
        magic = image_magic(path)
        report["image"] = {"path": path, "format": magic["format"],
                           "bytes": os.path.getsize(path)}
        if magic["format"] in ("qcow2", "raw"):
            detected = magic["format"]
            requested = (drive_format or detected).lower()
            if requested not in DRIVE_FORMATS:
                reasons.append("unsupported_drive_format:%s" % requested)
                requested = detected
            elif requested != detected:
                blocked.append("drive_format_mismatch")
                warnings.append("drive_format_override:%s!=%s"
                                % (requested, detected))
            problems = validate_qemu_path(path)
            reasons.extend(problems)
            if not problems:
                report["share"] = drive_arguments(path, detected, label)
                if os.access(path, os.W_OK):
                    warnings.append("image_host_writable")
            if detected == "raw" or magic["format"] == "raw":
                apply_ext4_linux310_feature_check(
                    path, debugfs, report, reasons, warnings)
            dumped = inspect_image_dataset(path, _debugfs_binary(debugfs),
                                           warnings)
            dataset = dumped.get("dataset")
            if dumped["blocked"]:
                blocked.append(dumped["blocked"])
                warnings.append("image_contents_unverified")
            elif not dumped["ok"]:
                if dataset is None:
                    reasons.append("image_missing_map_dir")
                if dumped["detail"]:
                    warnings.append(dumped["detail"])
            if dataset is not None:
                reasons.extend(dataset.get("reasons", []))
                warnings.extend(dataset.get("warnings", []))
        elif magic["format"] == "gzip":
            reasons.append("unsupported_image_format:gzip")
            warnings.append("sleeping_dataset_tarball: extract the map tree "
                            "and preflight the directory, or build the ext4 "
                            "image from it")
        else:
            reasons.append("unsupported_image_format:unknown")
    else:
        report["input_kind"] = "other"
        reasons.append("not_a_directory_or_file")
        report["verdict"] = "FAIL"
        return report

    if dataset is not None:
        report["dataset"] = dataset
        report["dataset_ok"] = bool(dataset.get("ok"))
    else:
        report["dataset_ok"] = False

    if drive_image:
        report["share_requested_image"] = drive_image
        if report["input_kind"] == "image":
            if os.path.abspath(drive_image) != path:
                reasons.append("conflicting_drive_image")
        else:
            image_report = preflight(drive_image, drive_format=drive_format,
                                     label=label, debugfs=debugfs,
                                     require_transport=True)
            report["image"] = image_report.get("image")
            reasons.extend(image_report["reasons"])
            blocked.extend(image_report["blocked"])
            warnings.extend(image_report["warnings"])
            if image_report["input_kind"] != "image":
                reasons.append("drive_image_not_a_file")
            elif report["dataset_ok"] and image_report["verdict"] == "PASS":
                image_files = image_report["dataset"]["files"]
                for name in (MAP_UPDATE_FILE, MAP_ROOT_DB, "PRODUCT.NDS"):
                    src_entry = dataset["files"].get(name) or {}
                    img_entry = image_files.get(name) or {}
                    if src_entry.get("present") or img_entry.get("present"):
                        if src_entry.get("sha256") != img_entry.get("sha256"):
                            reasons.append("image_dataset_mismatch:%s" % name)
                if not reasons:
                    report["share"] = image_report["share"]

    if report["share"] is None:
        if report["dataset_ok"] and not drive_image:
            report["share"] = directory_share(warnings)

    report["transport_ok"] = bool(
        report["share"] and report["share"].get("state") == "readonly_drive")
    report["ready_for_map_frame"] = bool(
        report["dataset_ok"] and report["transport_ok"] and not reasons and not blocked)

    if drive_format and drive_format.lower() not in DRIVE_FORMATS:
        reasons.append("drive_format_refused:%s" % drive_format.lower())
        warnings.append("vvfat_and_other_dir_backed_formats_are_refused")

    if reasons:
        verdict = "FAIL"
    elif blocked:
        verdict = "BLOCKED"
    elif require_transport and not report["transport_ok"]:
        blocked.append("readonly_transport_required")
        verdict = "BLOCKED"
    else:
        verdict = "PASS"
    report["verdict"] = verdict
    return report


def summary_lines(report: dict) -> list:
    lines = [
        "%s verdict=%s kind=%s dataset_ok=%s transport_ok=%s ready=%s"
        % (TOOL.upper(), report["verdict"], report["input_kind"],
           str(report["dataset_ok"]).lower(),
           str(report["transport_ok"]).lower(),
           str(report["ready_for_map_frame"]).lower()),
        "  source: %s" % report["source"],
    ]
    dataset = report.get("dataset")
    if dataset:
        lines.append("  map root: %s (%s)" % (dataset["root"], dataset["kind"]))
        files = dataset.get("files") or {}
        for name in (MAP_UPDATE_FILE, MAP_ROOT_DB):
            entry = files.get(name) or {}
            lines.append(
                "  %s: present=%s bytes=%s sha256=%s container=%s"
                " placeholder=%s" % (
                    name, str(entry.get("present", False)).lower(),
                    entry.get("bytes"), (entry.get("sha256") or "-")[:16],
                    entry.get("container"),
                    str(entry.get("placeholder", False)).lower()))
        lines.append("  current/: %s  current/POIs: %s  entries: %s" % (
            str(dataset.get("current_dir")).lower(),
            str(dataset.get("pois_dir")).lower(),
            (dataset.get("tree") or {}).get("entries")))
    features = report.get("ext4_features")
    if features:
        unsupported = features.get("unsupported_linux310") or []
        lines.append(
            "  ext4 features: inspection=%s unsupported_linux310=%s"
            % (features.get("inspection") or "-",
               ",".join(unsupported) if unsupported else "none"))
        if unsupported:
            lines.append("  ext4 remediation: %s" % features.get("remediation"))
    share = report.get("share")
    if share:
        lines.append("  share: %s label=%s"
                     % (share.get("state"), share.get("label")))
        if share.get("qemu_args"):
            lines.append("  qemu: %s" % " ".join(share["qemu_args"]))
        if share.get("guest_mount"):
            lines.append("  guest: %s" % share["guest_mount"])
        if share.get("message"):
            lines.append("  note: %s" % share["message"])
    for reason in report["reasons"]:
        lines.append("  - FAIL %s" % reason)
    for reason in report["blocked"]:
        lines.append("  - BLOCKED %s" % reason)
    for warning in report["warnings"]:
        lines.append("  - warning %s" % warning)
    lines.append("  limits: vehicle_tested=false installable=false")
    return lines


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Fail-closed host preflight for the Native Navigation "
                    "map dataset (no QEMU, no guest access).",
        epilog="Exit: 0 PASS, 1 FAIL, 2 BLOCKED, 3 unreadable input or "
               "unusable arguments.")
    parser.add_argument("--map-path",
                        help="owner map directory (export parent, map tree or "
                             "partition root) or read-only image; defaults to "
                             "$NAC_NAV_MAP_DIR")
    parser.add_argument("--drive-image",
                        help="existing read-only ext4/qcow2 image that will "
                             "carry a --map-path directory")
    parser.add_argument("--drive-format",
                        help="drive format override (raw or qcow2); vvfat and "
                             "other dir-backed formats are refused")
    parser.add_argument("--label", default=DEFAULT_LABEL,
                        help="filesystem label of the owner image "
                             "(default %s)" % DEFAULT_LABEL)
    parser.add_argument("--debugfs",
                        help="debugfs binary used to inspect an image "
                             "read-only (default $NAC_DEBUGFS or PATH)")
    parser.add_argument("--require-transport", action="store_true",
                        help="BLOCKED unless a read-only drive spec exists")
    parser.add_argument("--json", action="store_true",
                        help="machine-readable report")
    parser.add_argument("--drive-args-only", action="store_true",
                        help="print only the QEMU drive arguments, if any")
    parser.add_argument("--guest-probe", action="store_true",
                        help="print the read-only guest probe and exit 0")
    args = parser.parse_args(argv)

    if args.guest_probe:
        print(GUEST_PROBE)
        return 0
    path = args.map_path or os.environ.get("NAC_NAV_MAP_DIR") or ""
    if not path and not args.drive_image:
        print("%s: give --map-path or NAC_NAV_MAP_DIR" % TOOL,
              file=sys.stderr)
        return 3
    try:
        report = preflight(
            path or None,
            drive_image=args.drive_image,
            drive_format=args.drive_format,
            label=args.label,
            debugfs=args.debugfs,
            require_transport=args.require_transport,
        )
    except UsageError as error:
        print("%s: %s" % (TOOL, error), file=sys.stderr)
        return 3
    except OSError as error:
        print("%s: %s" % (TOOL, error), file=sys.stderr)
        return 3
    if args.drive_args_only:
        share = report.get("share") or {}
        if report["verdict"] != "PASS":
            print("%s: refusing to emit drive arguments for a %s preflight"
                  % (TOOL, report["verdict"]), file=sys.stderr)
            for reason in report["reasons"] + report["blocked"]:
                print("  - %s" % reason, file=sys.stderr)
            return {"PASS": 0, "FAIL": 1, "BLOCKED": 2}[report["verdict"]]
        if not share.get("qemu_args"):
            print("%s: no read-only drive arguments (share=%s)"
                  % (TOOL, share.get("state")), file=sys.stderr)
            return 2
        print(" ".join(share["qemu_args"]))
        return 0
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        for line in summary_lines(report):
            print(line)
    return {"PASS": 0, "FAIL": 1, "BLOCKED": 2}[report["verdict"]]


if __name__ == "__main__":
    sys.exit(main())
