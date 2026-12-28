"""Offline tests for tools/native_nav_map_preflight.py.

Every dataset here is synthetic and built in a temp directory, or made with the
host's own sqlite3 / e2fsprogs; the real firmware placeholder is read straight
out of `emulator-rt/guest/assets/nav-app-data-resource.tar.gz` (read-only, never
re-packed). No QEMU, no guest and no shipped firmware byte is touched, per
`notes/STATUS-2026-12-20.md` line 36.
"""

import hashlib
import json
import os
import shutil
import sqlite3
import struct
import subprocess
import sys
import tarfile
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import firmware_assets  # noqa: E402
import host_e2fsprogs as e2fs  # noqa: E402
import native_nav_map_preflight as pfp  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
FIRMWARE_TAR = firmware_assets.require(
    "emulator-rt/guest/assets/nav-app-data-resource.tar.gz"
)


def make_sqlite(path, tables=None, rows=1):
    """A real SQLite database file at `path` with the NDS tables requested."""
    tables = tables if tables is not None else {
        "versionTable": ["versionId", "creationDateTime"],
        "productDbTable": ["ndsDbSupplierId", "baselineMapId", "productId",
                           "versionId", "isDirty"],
        "buildingBlockTable": ["buildingBlockId"],
        "tileContentIndexTable": ["level", "tileId"],
    }
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(str(path))
    try:
        for table, columns in tables.items():
            connection.execute('CREATE TABLE "%s" (%s)' % (
                table, ", ".join('"%s"' % c for c in columns)))
            for index in range(rows):
                values = [index + 1 if position == 0 else "fixture-%d" % index
                          for position in range(len(columns))]
                connection.execute('INSERT INTO "%s" VALUES (%s)' % (
                    table, ", ".join("?" * len(values))), values)
        connection.commit()
    finally:
        connection.close()
    return path


def make_dataset(root, rows=1, drop=()):
    """A synthetic *valid-looking* NDS tree (never claimed as a real map)."""
    map_dir = Path(root) / "map"
    map_dir.mkdir(parents=True, exist_ok=True)
    for name in ("PSA.NKS", "ROOT.NDS"):
        if name in drop:
            continue
        make_sqlite(map_dir / name, rows=rows)
    (map_dir / "current").mkdir(exist_ok=True)
    (map_dir / "current" / "POIs").mkdir(exist_ok=True)
    return map_dir


def write_bytes(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def placeholder_bytes():
    """The firmware placeholder exactly as shipped in the SWL tar."""
    with tarfile.open(FIRMWARE_TAR) as archive:
        member = archive.extractfile("./media/nav/map/PSA.NKS")
        return member.read()


def zv_all_zero(size=pfp.PLACEHOLDER_BYTES, header=b"ZV-zlib\x00"):
    body = header + b"\x00" * (size - pfp.ZV_HEADER_BYTES)
    return body


def ext4_magic_image(path, size=8192, compat=0, incompat=0, ro_compat=0):
    """A tiny file carrying only the ext4 superblock magic (not mountable)."""
    data = bytearray(b"\x00" * size)
    data[1080:1082] = b"\x53\xef"
    struct.pack_into("<I", data, 1024 + 0x5C, compat)
    struct.pack_into("<I", data, 1024 + 0x60, incompat)
    struct.pack_into("<I", data, 1024 + 0x64, ro_compat)
    return write_bytes(path, bytes(data))


def run_cli(argv):
    out, err = StringIO(), StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = pfp.main(argv)
    return code, out.getvalue(), err.getvalue()


class FixtureCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="test-nav-preflight-")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def path(self, *parts):
        return os.path.join(self.tmp, *parts)


class PlaceholderConstantTests(unittest.TestCase):
    def test_shipped_placeholder_matches_pinned_digest(self):
        data = placeholder_bytes()
        self.assertEqual(len(data), pfp.PLACEHOLDER_BYTES)
        self.assertEqual(hashlib.sha256(data).hexdigest(),
                         pfp.PLACEHOLDER_SHA256)
        self.assertTrue(data.startswith(pfp.PLACEHOLDER_HEADER))
        self.assertEqual(pfp.container_kind(data), "ZV-zlib")
        # Pinned so the tool never again assumes the placeholder is a
        # zero-filled blob: it is a well-formed ZipVFS database with a real
        # compressed page after the 16-byte header.
        self.assertTrue(data[pfp.ZV_HEADER_BYTES:].strip(b"\x00"))


class MissingPathTests(FixtureCase):
    def test_no_input_fails_closed(self):
        report = pfp.preflight(None)
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("missing_map_input", report["reasons"])
        self.assertFalse(report["ready_for_map_frame"])

    def test_missing_directory_fails(self):
        report = pfp.preflight(self.path("does-not-exist"))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("missing_map_path", report["reasons"])
        self.assertIsNone(report["share"])
        self.assertTrue(report["limits"]["host_only"])

    def test_missing_map_dir_key_fails(self):
        empty = Path(self.path("empty"))
        empty.mkdir()
        report = pfp.preflight(str(empty))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("missing_map_dir", report["reasons"])

    def test_symlink_to_missing_path_fails(self):
        link = Path(self.path("dangling"))
        link.symlink_to(self.path("nowhere"))
        report = pfp.preflight(str(link))
        self.assertEqual(report["verdict"], "FAIL")

    def test_device_like_path_fails(self):
        fifo = self.path("fifo")
        os.mkfifo(fifo)
        try:
            report = pfp.preflight(fifo)
            self.assertEqual(report["verdict"], "FAIL")
            self.assertIn("not_a_directory_or_file", report["reasons"])
        finally:
            os.unlink(fifo)


class PlaceholderRejectionTests(FixtureCase):
    def test_real_placeholder_rejected(self):
        map_dir = Path(self.path("owner", "map"))
        write_bytes(map_dir / "PSA.NKS", placeholder_bytes())
        report = pfp.preflight(self.path("owner"))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("placeholder_psa.nks", report["reasons"])
        self.assertIn("missing_root.nds", report["reasons"])
        self.assertTrue(report["dataset"]["files"]["PSA.NKS"]["placeholder"])
        self.assertFalse(report["dataset_ok"])

    def test_placeholder_beside_valid_root_db_still_rejected(self):
        map_dir = make_dataset(self.path("owner"))
        write_bytes(map_dir / "PSA.NKS", placeholder_bytes())
        report = pfp.preflight(self.path("owner"))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("placeholder_psa.nks", report["reasons"])
        self.assertFalse(report["ready_for_map_frame"])

    def test_zv_container_without_placeholder_digest_is_not_flagged(self):
        # A ZipVFS file that is not the pinned placeholder is not mislabelled:
        # the digest, not the ZV header, is the discriminator.
        zv = pfp.PLACEHOLDER_HEADER + (pfp.SQLITE_HEADER + b"\x11" * 1024)
        map_dir = make_dataset(self.path("owner"))
        write_bytes(map_dir / "PSA.NKS", zv)
        report = pfp.preflight(self.path("owner"))
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertFalse(report["dataset"]["files"]["PSA.NKS"]["placeholder"])
        self.assertEqual(report["dataset"]["files"]["PSA.NKS"]["container"],
                         "ZV-zlib")

    def test_placeholder_tree_rejected(self):
        # Exactly the firmware tar shape: ./media/nav/map/PSA.NKS + mapupdates/.
        map_dir = Path(self.path("stage", "media", "nav", "map"))
        write_bytes(map_dir / "PSA.NKS", placeholder_bytes())
        (map_dir.parent / "mapupdates").mkdir()
        report = pfp.preflight(self.path("stage"))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("placeholder_psa.nks", report["reasons"])
        self.assertIn("placeholder_tree", report["reasons"])

    def test_empty_file_rejected(self):
        map_dir = make_dataset(self.path("owner"), drop=("ROOT.NDS",))
        write_bytes(map_dir / "ROOT.NDS", b"")
        report = pfp.preflight(self.path("owner"))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("empty_file_root.nds", report["reasons"])

    def test_zero_payload_and_truncated_rejected(self):
        map_dir = make_dataset(self.path("owner"))
        write_bytes(map_dir / "ROOT.NDS", zv_all_zero(size=8192))
        report = pfp.preflight(self.path("owner"))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("empty_payload_root.nds", report["reasons"])
        write_bytes(map_dir / "ROOT.NDS", pfp.SQLITE_HEADER + b"\x01" * 64)
        report = pfp.preflight(self.path("owner"))
        self.assertIn("truncated_root.nds", report["reasons"])
        self.assertEqual(report["verdict"], "FAIL")

    def test_unknown_container_rejected(self):
        map_dir = make_dataset(self.path("owner"))
        write_bytes(map_dir / "PSA.NKS", b"NOT-A-MAP\x00" + b"\x07" * 4096)
        report = pfp.preflight(self.path("owner"))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("unknown_container_psa.nks", report["reasons"])


class ValidDatasetTests(FixtureCase):
    def test_synthetic_nds_tree_passes_dataset(self):
        map_dir = make_dataset(self.path("owner"))
        report = pfp.preflight(self.path("owner"))
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertEqual(report["input_kind"], "directory")
        self.assertTrue(report["dataset"]["files"]["ROOT.NDS"]["container"]
                        .startswith("sqlite"))
        self.assertEqual(report["dataset"]["files"]["PSA.NKS"]
                         ["nds_tables_missing"], [])
        self.assertTrue(report["dataset"]["current_dir"])
        self.assertFalse(report["map_matched_position_owner_proven"])
        self.assertTrue(report["runtime_proof_required"])
        self.assertFalse(report["limits"]["vehicle_tested"])
        self.assertFalse(report["limits"]["installable"])
        self.assertFalse(report["limits"]["wrote_to_map_path"])
        self.assertIsNotNone(map_dir)

    def test_map_tree_path_is_accepted_directly(self):
        map_dir = make_dataset(self.path("owner"))
        report = pfp.preflight(str(map_dir))
        self.assertEqual(report["verdict"], "PASS")
        self.assertEqual(report["dataset"]["kind"], "map_tree")

    def test_export_parent_and_partition_root_are_accepted(self):
        make_dataset(self.path("export"))
        report = pfp.preflight(self.path("export"))
        self.assertEqual(report["dataset"]["kind"], "export_parent")
        make_dataset(self.path("partition", "media", "nav"))
        report = pfp.preflight(self.path("partition"))
        self.assertEqual(report["dataset"]["kind"], "partition_root")

    def test_missing_nds_tables_only_warn(self):
        map_dir = Path(self.path("owner", "map"))
        map_dir.mkdir(parents=True)
        for name in ("PSA.NKS", "ROOT.NDS"):
            make_sqlite(map_dir / name, tables={"unrelated": ["x"]})
        report = pfp.preflight(self.path("owner"))
        self.assertEqual(report["verdict"], "PASS")
        missing = report["dataset"]["files"]["ROOT.NDS"]["nds_tables_missing"]
        self.assertIn("productDbTable", missing)
        self.assertTrue(any("nds_tables_missing_root.nds" in warning
                            for warning in report["warnings"]))

    def test_directory_share_demands_an_image(self):
        make_dataset(self.path("owner"))
        report = pfp.preflight(self.path("owner"))
        self.assertEqual(report["verdict"], "PASS")
        self.assertEqual(report["share"]["state"], "image_required")
        self.assertEqual(report["share"]["qemu_args"], [])
        self.assertTrue(any("transport_image_required" in w
                            for w in report["warnings"]))
        self.assertIn("mke2fs", " ".join(report["share"]["image_recipe"]))

    def test_require_transport_blocks_directory_only(self):
        make_dataset(self.path("owner"))
        report = pfp.preflight(self.path("owner"), require_transport=True)
        self.assertEqual(report["verdict"], "BLOCKED")
        self.assertIn("readonly_transport_required", report["blocked"])
        self.assertFalse(report["ready_for_map_frame"])

    def test_data_not_modified_by_preflight(self):
        map_dir = make_dataset(self.path("owner"))
        before = {name: hashlib.sha256((map_dir / name).read_bytes())
                  .hexdigest() for name in ("PSA.NKS", "ROOT.NDS")}
        pfp.preflight(self.path("owner"))
        after = {name: hashlib.sha256((map_dir / name).read_bytes())
                 .hexdigest() for name in ("PSA.NKS", "ROOT.NDS")}
        self.assertEqual(before, after)


class SymlinkPolicyTests(FixtureCase):
    def test_relative_symlink_inside_tree_is_allowed(self):
        map_dir = make_dataset(self.path("owner"))
        (map_dir / "alias").symlink_to("ROOT.NDS")
        report = pfp.preflight(self.path("owner"))
        self.assertEqual(report["verdict"], "PASS", report["reasons"])

    def test_absolute_symlink_rejected(self):
        map_dir = make_dataset(self.path("owner"))
        (map_dir / "alias").symlink_to(str(map_dir / "ROOT.NDS"))
        report = pfp.preflight(self.path("owner"))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("symlink_not_relative", report["reasons"])

    def test_escaping_symlink_rejected(self):
        map_dir = make_dataset(self.path("owner"))
        outside = make_sqlite(Path(self.tmp) / "outside.db")
        (map_dir / "alias").symlink_to(os.path.relpath(outside, map_dir))
        report = pfp.preflight(self.path("owner"))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("symlink_escapes_map_tree", report["reasons"])


class ReadOnlyEnforcementTests(FixtureCase):
    def test_drive_arguments_are_read_only(self):
        image = ext4_magic_image(self.path("owner.ext4"))
        spec = pfp.drive_arguments(str(image), "raw", pfp.DEFAULT_LABEL)
        joined = " ".join(spec["qemu_args"])
        self.assertIn("readonly=on", joined)
        self.assertIn("format=raw", joined)
        self.assertIn("id=%s" % pfp.DRIVE_ID, joined)
        self.assertNotIn("snapshot=on", joined)
        self.assertNotIn("rw", joined.split("readonly=on")[0])
        self.assertTrue(spec["readonly"])
        self.assertFalse(spec["writable_attachment"])
        self.assertIn("ro,noload", spec["guest_mount"])
        self.assertTrue(any(c.startswith("test -s /mnt/owner-nav/map/")
                            for c in spec["guest_commands"]))

    def test_readonly_argument_shape_matches_note(self):
        spec = pfp.drive_arguments("/abs/owner.ext4", "qcow2",
                                   pfp.DEFAULT_LABEL)
        self.assertEqual(spec["qemu_args"], [
            "-drive",
            "file=/abs/owner.ext4,if=none,id=nac-owner-map,format=qcow2,"
            "readonly=on",
            "-device",
            "usb-storage,drive=nac-owner-map,bus=usb-bus.3",
        ])

    def test_comma_in_image_path_rejected(self):
        self.assertEqual(pfp.validate_qemu_path("/abs/a,b.ext4"),
                         ["qemu_path_has_comma"])
        self.assertEqual(pfp.validate_qemu_path("/abs/a\nb.ext4"),
                         ["qemu_path_has_newline"])
        self.assertEqual(pfp.validate_qemu_path("/abs/a=b.ext4"),
                         ["qemu_path_has_equals"])
        self.assertEqual(pfp.validate_qemu_path("/abs/ok.ext4"), [])

    def test_vvfat_is_refused(self):
        make_dataset(self.path("owner"))
        image = ext4_magic_image(self.path("owner.ext4"))
        report = pfp.preflight(self.path("owner"), drive_image=str(image),
                               drive_format="vvfat")
        self.assertEqual(report["verdict"], "FAIL")
        self.assertTrue(any(r.startswith("drive_format_refused")
                            for r in report["reasons"]))
        self.assertIsNone(report["share"])

    def test_conflicting_drive_image_fails(self):
        make_dataset(self.path("owner"))
        first = ext4_magic_image(self.path("a.ext4"))
        second = ext4_magic_image(self.path("b.ext4"))
        report = pfp.preflight(str(first), drive_image=str(second))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("conflicting_drive_image", report["reasons"])

    def test_gzip_tarball_is_not_a_dataset(self):
        archive = self.path("owner.tar.gz")
        subprocess.run(["tar", "-czf", archive, "-C", self.tmp, "missing"],
                       check=False, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)
        report = pfp.preflight(archive)
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("unsupported_image_format:gzip", report["reasons"])

    def test_unknown_binary_image_rejected(self):
        image = write_bytes(self.path("junk.bin"), b"\xde\xad\xbe\xef" * 512)
        report = pfp.preflight(str(image))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("unsupported_image_format:unknown", report["reasons"])


class GzipDatasetContainerTests(FixtureCase):
    """ZLIB/GZIP-wrapped trees stay explicitly unreachable, never a pass."""

    def test_wrapped_placeholder_fails(self):
        import gzip
        map_dir = Path(self.path("owner", "map"))
        write_bytes(map_dir / "PSA.NKS",
                    gzip.compress(placeholder_bytes()))
        report = pfp.preflight(self.path("owner"))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("unknown_container_psa.nks", report["reasons"])


class CliTests(FixtureCase):
    def test_cli_pass_exit_zero(self):
        make_dataset(self.path("owner"))
        code, out, _ = run_cli(["--map-path", self.path("owner"), "--json"])
        self.assertEqual(code, 0)
        report = json.loads(out)
        self.assertEqual(report["verdict"], "PASS")
        self.assertEqual(report["tool"], pfp.TOOL)
        self.assertFalse(report["map_matched_position_owner_proven"])

    def test_cli_fail_exit_one(self):
        code, out, _ = run_cli(["--map-path", self.path("nope"), "--json"])
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)["verdict"], "FAIL")

    def test_cli_blocked_exit_two(self):
        make_dataset(self.path("owner"))
        code, out, _ = run_cli(["--map-path", self.path("owner"),
                                "--require-transport", "--json"])
        self.assertEqual(code, 2)
        self.assertEqual(json.loads(out)["verdict"], "BLOCKED")

    def test_cli_no_input_exit_three(self):
        code, _, err = run_cli([])
        self.assertEqual(code, 3)
        self.assertIn("NAC_NAV_MAP_DIR", err)

    def test_cli_env_default_is_honoured(self):
        make_dataset(self.path("owner"))
        saved = os.environ.get("NAC_NAV_MAP_DIR")
        os.environ["NAC_NAV_MAP_DIR"] = self.path("owner")
        try:
            code, out, _ = run_cli(["--json"])
        finally:
            if saved is None:
                os.environ.pop("NAC_NAV_MAP_DIR", None)
            else:
                os.environ["NAC_NAV_MAP_DIR"] = saved
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["input_kind"], "directory")

    def test_cli_summary_is_one_verdict_line_plus_detail(self):
        make_dataset(self.path("owner"))
        code, out, _ = run_cli(["--map-path", self.path("owner")])
        self.assertEqual(code, 0)
        lines = out.strip().splitlines()
        self.assertTrue(lines[0].startswith(pfp.TOOL.upper() + " verdict=PASS"),
                        lines[0])
        self.assertIn("vehicle_tested=false installable=false", out)

    def test_cli_drive_args_only(self):
        make_dataset(self.path("owner"))
        image = ext4_magic_image(self.path("owner.ext4"))
        code, out, err = run_cli(["--map-path", self.path("owner"),
                                 "--drive-image", str(image),
                                 "--debugfs", self.path("missing-debugfs"),
                                 "--drive-args-only"])
        self.assertEqual(code, 2)
        self.assertEqual(out, "")
        self.assertIn("image_inspection_unavailable", err)
        code, _, err = run_cli(["--map-path", self.path("owner"),
                                "--drive-args-only"])
        self.assertEqual(code, 2)
        self.assertIn("no read-only drive arguments", err)

    def test_cli_drive_args_only_never_emits_args_for_bad_dataset(self):
        map_dir = make_dataset(self.path("owner"))
        image = ext4_magic_image(self.path("owner.ext4"))
        write_bytes(map_dir / "PSA.NKS", placeholder_bytes())
        code, out, err = run_cli(["--map-path", self.path("owner"),
                                  "--drive-image", str(image),
                                  "--drive-args-only"])
        self.assertEqual(code, 1)
        self.assertEqual(out.strip(), "")
        self.assertIn("refusing to emit drive arguments", err)

    def test_cli_vvfat_is_a_failure_exit(self):
        make_dataset(self.path("owner"))
        image = ext4_magic_image(self.path("owner.ext4"))
        code, out, _ = run_cli(["--map-path", self.path("owner"),
                                "--drive-image", str(image),
                                "--drive-format", "vvfat", "--json"])
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)["verdict"], "FAIL")

    def test_cli_guest_probe(self):
        code, out, _ = run_cli(["--guest-probe"])
        self.assertEqual(code, 0)
        self.assertIn("NAC_NAV_MAP_PROBE path=$map", out)
        self.assertIn("map=/media/nav/map", out)
        self.assertIn("PSA.NKS", out)
        self.assertIn("ROOT.NDS", out)


@unittest.skipUnless(e2fs.find_e2fs_tool("mke2fs") and e2fs.find_e2fs_tool("debugfs"),
                     "mke2fs/debugfs (e2fsprogs) not installed")
class ImageInspectionTests(FixtureCase):
    def _make_image(self, layout="map"):
        source = Path(self.path("src"))
        if layout == "map":
            make_dataset(source)
        else:
            make_dataset(source / "media" / "nav")
        image = self.path("owner.ext4")
        mke2fs = e2fs.find_e2fs_tool("mke2fs") or e2fs.find_e2fs_tool("mkfs.ext4")
        subprocess.run(
            [mke2fs, "-q", "-t", "ext4", "-O", "^64bit,^metadata_csum,"
             "^orphan_file", "-L", pfp.DEFAULT_LABEL, "-d", str(source),
             image, "8M"], check=True, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL)
        return image

    def test_image_with_map_dataset_passes_attached_read_only(self):
        image = self._make_image("map")
        report = pfp.preflight(image)
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertEqual(report["input_kind"], "image")
        self.assertEqual(report["dataset"]["inspection"], "debugfs-dump")
        self.assertEqual(report["share"]["state"], "readonly_drive")
        joined = " ".join(report["share"]["qemu_args"])
        self.assertIn("readonly=on", joined)
        self.assertIn("format=raw", joined)
        self.assertTrue(report["ready_for_map_frame"])

    def test_paired_image_requires_matching_databases(self):
        image = self._make_image()
        source = self.path("src")
        report = pfp.preflight(source, drive_image=image)
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertTrue(report["ready_for_map_frame"])

        root_db = Path(source) / "map" / "ROOT.NDS"
        root_db.unlink()
        make_sqlite(root_db, rows=2)
        report = pfp.preflight(source, drive_image=image)
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("image_dataset_mismatch:ROOT.NDS", report["reasons"])
        self.assertFalse(report["ready_for_map_frame"])
        self.assertIsNone(report["share"])

    def test_image_with_partition_root_layout_passes(self):
        image = self._make_image("partition")
        report = pfp.preflight(image)
        self.assertEqual(report["verdict"], "PASS", report["reasons"])

    def test_image_with_placeholder_fails(self):
        source = Path(self.path("src", "map"))
        write_bytes(source / "PSA.NKS", placeholder_bytes())
        image = self.path("ph.ext4")
        mke2fs = e2fs.find_e2fs_tool("mke2fs") or e2fs.find_e2fs_tool("mkfs.ext4")
        subprocess.run(
            [mke2fs, "-q", "-t", "ext4", "-O", "^64bit,^metadata_csum,"
             "^orphan_file", "-d", str(self.path("src")), image, "8M"],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        report = pfp.preflight(image)
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("placeholder_psa.nks", report["reasons"])

    def test_image_without_map_fails(self):
        source = Path(self.path("src"))
        source.mkdir()
        write_bytes(source / "unrelated.txt", b"x" * 4096)
        image = self.path("empty.ext4")
        mke2fs = e2fs.find_e2fs_tool("mke2fs") or e2fs.find_e2fs_tool("mkfs.ext4")
        subprocess.run(
            [mke2fs, "-q", "-t", "ext4", "-O", "^64bit,^metadata_csum,"
             "^orphan_file", "-d", str(source), image, "8M"],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        report = pfp.preflight(image)
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("image_missing_map_dir", report["reasons"])

    def test_image_reports_current_symlink_instead_of_missing_dir(self):
        source = Path(self.path("src"))
        map_dir = make_dataset(source)
        target = Path("DATA/00000028/00026918/00075636")
        (map_dir / target).mkdir(parents=True)
        shutil.rmtree(map_dir / "current")
        (map_dir / "current").symlink_to(str(target))
        image = self.path("symlink.ext4")
        mke2fs = e2fs.find_e2fs_tool("mke2fs") or e2fs.find_e2fs_tool("mkfs.ext4")
        subprocess.run(
            [mke2fs, "-q", "-t", "ext4", "-O", "^64bit,^metadata_csum,"
             "^orphan_file", "-L", pfp.DEFAULT_LABEL, "-d", str(source),
             image, "8M"], check=True, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL)
        report = pfp.preflight(image)
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertTrue(report["dataset"]["current_dir"])
        self.assertEqual(report["dataset"]["current_symlink"], str(target))
        self.assertFalse(any(w == "missing_current_dir" for w in report["warnings"]))
        self.assertTrue(any(w.startswith("image_current_symlink:")
                            for w in report["warnings"]))
        self.assertTrue(any(w == "missing_current_pois_dir"
                            for w in report["warnings"]))

    def test_image_map_dir_without_required_files_names_the_layout(self):
        source = Path(self.path("src", "map"))
        source.mkdir(parents=True)
        write_bytes(source / "PRODUCT.NDS", pfp.SQLITE_HEADER + b"\x11" * 1024)
        image = self.path("product-only.ext4")
        mke2fs = e2fs.find_e2fs_tool("mke2fs") or e2fs.find_e2fs_tool("mkfs.ext4")
        subprocess.run(
            [mke2fs, "-q", "-t", "ext4", "-O", "^64bit,^metadata_csum,"
             "^orphan_file", "-d", str(self.path("src")), image, "8M"],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        report = pfp.preflight(image)
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("image_missing_map_dir", report["reasons"])
        self.assertTrue(any("PRODUCT.NDS" in warning
                            for warning in report["warnings"]))
        self.assertEqual(report["dataset"]["image_guest_dir"], "/map")
        self.assertIn("PRODUCT.NDS", report["dataset"]["entry_names"])
        self.assertFalse(any(name.startswith("(")
                             for name in report["dataset"]["entry_names"]))

    def test_image_tomtom_w4_root_plus_product_passes_with_warning(self):
        source = Path(self.path("src"))
        map_dir = source / "map"
        make_sqlite(map_dir / "ROOT.NDS")
        target = Path("DATA/00000028/00011846/00000407")
        make_sqlite(map_dir / target / "PRODUCT.NDS")
        (map_dir / "current").symlink_to(str(target))
        image = self.path("tomtom-w4.ext4")
        mke2fs = e2fs.find_e2fs_tool("mke2fs") or e2fs.find_e2fs_tool("mkfs.ext4")
        subprocess.run(
            [mke2fs, "-q", "-t", "ext4", "-O", "^64bit,^metadata_csum,"
             "^orphan_file", "-L", pfp.DEFAULT_LABEL, "-d", str(source),
             image, "8M"], check=True, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL)
        report = pfp.preflight(image)
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertEqual(report["dataset"]["psa_nks_source"],
                         "absent_product_nds_present")
        self.assertIn("missing_psa.nks_using_product.nds", report["warnings"])
        self.assertTrue(report["dataset"]["files"]["PRODUCT.NDS"]["present"])
        self.assertTrue(report["dataset"]["files"]["ROOT.NDS"]["present"])
        self.assertEqual(report["dataset"]["current_symlink"], str(target))
        self.assertTrue(report["ready_for_map_frame"])

    def test_image_root_without_psa_or_product_fails(self):
        source = Path(self.path("src"))
        make_sqlite(source / "map" / "ROOT.NDS")
        image = self.path("root-only.ext4")
        mke2fs = e2fs.find_e2fs_tool("mke2fs") or e2fs.find_e2fs_tool("mkfs.ext4")
        subprocess.run(
            [mke2fs, "-q", "-t", "ext4", "-O", "^64bit,^metadata_csum,"
             "^orphan_file", "-d", str(source), image, "8M"],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        report = pfp.preflight(image)
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("missing_psa.nks", report["reasons"])

    def test_image_product_only_fails_with_missing_root(self):
        source = Path(self.path("src", "map"))
        source.mkdir(parents=True)
        write_bytes(source / "PRODUCT.NDS", pfp.SQLITE_HEADER + b"\x11" * 1024)
        image = self.path("product-only-root-check.ext4")
        mke2fs = e2fs.find_e2fs_tool("mke2fs") or e2fs.find_e2fs_tool("mkfs.ext4")
        subprocess.run(
            [mke2fs, "-q", "-t", "ext4", "-O", "^64bit,^metadata_csum,"
             "^orphan_file", "-d", str(self.path("src")), image, "8M"],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        report = pfp.preflight(image)
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("image_missing_map_dir", report["reasons"])
        self.assertIn("missing_root.nds", report["reasons"])

    def test_paired_tomtom_image_compares_product_hash(self):
        source = Path(self.path("src"))
        map_dir = source / "map"
        make_sqlite(map_dir / "ROOT.NDS")
        prod = map_dir / "DATA" / "0001" / "PRODUCT.NDS"
        make_sqlite(prod)
        image = self.path("tomtom-paired.ext4")
        mke2fs = e2fs.find_e2fs_tool("mke2fs") or e2fs.find_e2fs_tool("mkfs.ext4")
        subprocess.run(
            [mke2fs, "-q", "-t", "ext4", "-O", "^64bit,^metadata_csum,"
             "^orphan_file", "-L", pfp.DEFAULT_LABEL, "-d", str(source),
             image, "8M"], check=True, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL)
        report = pfp.preflight(str(source), drive_image=image)
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertTrue(report["ready_for_map_frame"])

        prod.unlink()
        make_sqlite(prod, rows=2)
        report = pfp.preflight(str(source), drive_image=image)
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("image_dataset_mismatch:PRODUCT.NDS", report["reasons"])
        self.assertIsNone(report["share"])


class ImageInspectionUnavailableTests(FixtureCase):
    def test_missing_debugfs_blocks_instead_of_passing(self):
        image = ext4_magic_image(self.path("owner.ext4"))
        report = pfp.preflight(image, debugfs=self.path("no-such-debugfs"))
        self.assertEqual(report["verdict"], "BLOCKED")
        self.assertIn("image_inspection_unavailable", report["blocked"])
        self.assertFalse(report["ready_for_map_frame"])

    def test_host_writable_image_is_warned(self):
        image = ext4_magic_image(self.path("owner.ext4"))
        report = pfp.preflight(image, debugfs=self.path("no-such-debugfs"))
        self.assertTrue(any(w.startswith("image_host_writable")
                            for w in report["warnings"]))
        self.assertTrue(report["transport_ok"])

    def test_paired_image_compares_required_database_hashes(self):
        source = self.path("owner")
        map_dir = make_dataset(source)
        image = ext4_magic_image(self.path("owner.ext4"))
        image_dataset = pfp.inspect_directory_dataset(str(map_dir), "image_map_dir")
        inspection = {"ok": True, "blocked": None, "dataset": image_dataset}
        with patch.object(pfp, "inspect_image_dataset", return_value=inspection):
            report = pfp.preflight(source, drive_image=image)
            self.assertEqual(report["verdict"], "PASS")
            self.assertTrue(report["ready_for_map_frame"])

            root_db = map_dir / "ROOT.NDS"
            root_db.unlink()
            make_sqlite(root_db, rows=2)
            report = pfp.preflight(source, drive_image=image)
            self.assertEqual(report["verdict"], "FAIL")
            self.assertIn("image_dataset_mismatch:ROOT.NDS", report["reasons"])
            self.assertIsNone(report["share"])

    def test_paired_directory_cannot_substitute_for_image_inspection(self):
        make_dataset(self.path("owner"))
        image = ext4_magic_image(self.path("owner.ext4"))
        report = pfp.preflight(self.path("owner"), drive_image=image,
                               debugfs=self.path("missing-debugfs"))
        self.assertEqual(report["verdict"], "BLOCKED")
        self.assertTrue(report["dataset_ok"])
        self.assertFalse(report["ready_for_map_frame"])
        self.assertIsNone(report["share"])


class TomTomOwnerLayoutTests(FixtureCase):
    """Real TomTom W4 exports omit SWL's PSA.NKS and carry ROOT.NDS + PRODUCT.NDS."""

    def _make_tomtom_tree(self, root, *, with_root=True, with_product=True):
        map_dir = Path(root) / "map"
        map_dir.mkdir(parents=True, exist_ok=True)
        if with_root:
            make_sqlite(map_dir / "ROOT.NDS")
        if with_product:
            make_sqlite(map_dir / "DATA" / "00000028" / "00011846" / "00000407"
                        / "PRODUCT.NDS")
        return map_dir

    def test_root_plus_product_without_psa_nks_passes_with_warning(self):
        self._make_tomtom_tree(self.path("owner"))
        report = pfp.preflight(self.path("owner"))
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertEqual(report["dataset"]["psa_nks_source"],
                         "absent_product_nds_present")
        self.assertIn("missing_psa.nks_using_product.nds", report["warnings"])
        self.assertTrue(report["dataset"]["files"]["PRODUCT.NDS"]["present"])

    def test_root_alone_without_psa_nks_or_product_fails(self):
        self._make_tomtom_tree(self.path("owner"), with_product=False)
        report = pfp.preflight(self.path("owner"))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("missing_psa.nks", report["reasons"])

    def test_product_only_without_top_level_root_fails(self):
        # Matches nav-map-sd.img shape (no top-level ROOT.NDS).
        self._make_tomtom_tree(self.path("owner"), with_root=False)
        report = pfp.preflight(self.path("owner"))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("missing_root.nds", report["reasons"])

    def test_placeholder_psa_nks_beside_tomtom_tree_still_fails(self):
        map_dir = self._make_tomtom_tree(self.path("owner"))
        write_bytes(map_dir / "PSA.NKS", placeholder_bytes())
        report = pfp.preflight(self.path("owner"))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("placeholder_psa.nks", report["reasons"])

    def test_paired_tomtom_layout_verifies_root_hash(self):
        source = self.path("owner")
        map_dir = self._make_tomtom_tree(source)
        image = ext4_magic_image(self.path("owner.ext4"))
        image_dataset = pfp.inspect_directory_dataset(str(map_dir), "image_map_dir")
        inspection = {"ok": True, "blocked": None, "dataset": image_dataset}
        with patch.object(pfp, "inspect_image_dataset", return_value=inspection):
            report = pfp.preflight(source, drive_image=image)
            self.assertEqual(report["verdict"], "PASS", report["reasons"])
            self.assertTrue(report["ready_for_map_frame"])

            (map_dir / "ROOT.NDS").unlink()
            make_sqlite(map_dir / "ROOT.NDS", rows=2)
            report = pfp.preflight(source, drive_image=image)
            self.assertEqual(report["verdict"], "FAIL")
            self.assertIn("image_dataset_mismatch:ROOT.NDS", report["reasons"])


class Ext4Linux310FeatureTests(FixtureCase):
    def test_superblock_orphan_file_fails_without_debugfs(self):
        image = ext4_magic_image(
            self.path("orphan.ext4"),
            compat=pfp.EXT4_FEATURE_COMPAT_ORPHAN_FILE)
        report = pfp.preflight(image, debugfs=self.path("no-such-debugfs"))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("ext4_unsupported_linux310:orphan_file", report["reasons"])
        self.assertTrue(any(pfp.LINUX310_MKE2FS_REMEDIATION in warning
                            for warning in report["warnings"]))
        self.assertEqual(report["ext4_features"]["unsupported_linux310"],
                         ["orphan_file"])

    def test_superblock_metadata_csum_and_64bit_fail(self):
        image = ext4_magic_image(
            self.path("csum64.ext4"),
            incompat=pfp.EXT4_FEATURE_INCOMPAT_64BIT,
            ro_compat=pfp.EXT4_FEATURE_RO_COMPAT_METADATA_CSUM)
        report = pfp.preflight(image, debugfs=self.path("no-such-debugfs"))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn("metadata_csum", report["ext4_features"]["unsupported_linux310"])
        self.assertIn("64bit", report["ext4_features"]["unsupported_linux310"])
        self.assertTrue(any(reason.startswith("ext4_unsupported_linux310:")
                            for reason in report["reasons"]))

    def test_linux310_compatible_magic_image_does_not_fail_features(self):
        image = ext4_magic_image(self.path("compat.ext4"))
        features = pfp.inspect_ext4_linux310_features(
            image, self.path("no-such-debugfs"))
        self.assertTrue(features["ok"])
        self.assertEqual(features["unsupported_linux310"], [])

    @unittest.skipUnless(e2fs.find_e2fs_tool("mke2fs") and e2fs.find_e2fs_tool("debugfs"),
                         "mke2fs/debugfs (e2fsprogs) not installed")
    def test_default_mke2fs_features_fail_linux310_preflight(self):
        source = Path(self.path("src"))
        make_dataset(source)
        image = self.path("default-features.ext4")
        mke2fs = e2fs.find_e2fs_tool("mke2fs") or e2fs.find_e2fs_tool("mkfs.ext4")
        subprocess.run(
            [mke2fs, "-q", "-t", "ext4", "-L", pfp.DEFAULT_LABEL, "-d",
             str(source), image, "8M"],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        features = pfp.inspect_ext4_linux310_features(image, None)
        if not features["unsupported_linux310"]:
            self.skipTest("host mke2fs did not enable 3.10-unsupported features")
        report = pfp.preflight(image)
        self.assertEqual(report["verdict"], "FAIL")
        self.assertTrue(any(reason.startswith("ext4_unsupported_linux310:")
                            for reason in report["reasons"]))
        self.assertTrue(any(pfp.LINUX310_MKE2FS_REMEDIATION in warning
                            for warning in report["warnings"]))

    @unittest.skipUnless(e2fs.find_e2fs_tool("mke2fs") and e2fs.find_e2fs_tool("debugfs"),
                         "mke2fs/debugfs (e2fsprogs) not installed")
    def test_linux310_compat_mke2fs_image_passes_feature_check(self):
        source = Path(self.path("src"))
        make_dataset(source)
        image = self.path("linux310.ext4")
        mke2fs = e2fs.find_e2fs_tool("mke2fs") or e2fs.find_e2fs_tool("mkfs.ext4")
        subprocess.run(
            [mke2fs, "-q", "-t", "ext4", "-O",
             "^64bit,^metadata_csum,^orphan_file", "-L", pfp.DEFAULT_LABEL,
             "-d", str(source), image, "8M"],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        report = pfp.preflight(image)
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertEqual(report["ext4_features"]["unsupported_linux310"], [])
        self.assertTrue(report["ready_for_map_frame"])

    def test_owner_map_image_passes_linux310_feature_check(self):
        owner = "/path/to/nac-owner-map-w4/nac-owner-map-w4.ext4"
        if not os.path.isfile(owner):
            self.skipTest("owner map image not present")
        features = pfp.inspect_ext4_linux310_features(owner, None)
        self.assertTrue(features["ok"], features)
        self.assertEqual(features["unsupported_linux310"], [])
        report = pfp.preflight(owner)
        self.assertNotIn("ext4_unsupported_linux310",
                         " ".join(report["reasons"]))
        self.assertEqual(
            (report.get("ext4_features") or {}).get("unsupported_linux310"),
            [])


if __name__ == "__main__":
    unittest.main()
