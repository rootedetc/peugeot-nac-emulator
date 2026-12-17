#!/usr/bin/env python3
"""Offline tests for the Media stock-writer branch (no QEMU, no firmware build).

Companion to `notes/re/media-stockwriter-2026-12-07.md` and
`notes/media-stockwriter-run-2026-12-07.md`.  These pin, entirely on the host:

  1. the guest observer's marker formatter, by compiling the REAL
     `nac_mms_index_format()` from `emulator-rt/guest-src/nac_mms_index.c`
     natively and checking exact bytes;
  2. the jukebox-tree fixture: deterministic bytes, valid WAVs, tags present,
     extension inside `product_audio_filetypes`, and a tamper-detecting check;
  3. the fail-closed classifier in `tools/media_stockwriter_readout.py`
     (rows-written / no-reader / no-rows / no-writer / no-data / no-claim),
     including a real SQLite row count;
  4. the static RE pins this branch rests on — the shipped indexer is
     `media-player`, `mms` is NOT the indexer, `jukebox-player` is absent, and
     `mms`'s `0x800` spawn path execs `ipod-player` — asserted against the
     read-only firmware tree when it is available;
  5. the observer's build script targets the guest ABI and is opt-in, and the
     observer never defines a row reader.

Run: python3 -m unittest tests.test_media_stockwriter -v
`vehicle_tested=false`, `installable=false`.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import sqlite3
import struct
import subprocess
import sys
import tempfile
import unittest
import wave

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import media_jukebox_fixture as JBX  # noqa: E402
import media_stockwriter_readout as RD  # noqa: E402

SRC = ROOT / "emulator-rt/guest-src/nac_mms_index.c"
BUILD = ROOT / "emulator-rt/guest-src/build_mms_index.sh"
JBOX = ROOT / "tools/media_jukebox_fixture.py"
FIRMWARE = ROOT / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"

_HARNESS = r"""
#include <stdio.h>
int nac_mms_index_format(char *buf, unsigned long cap, const char *kind,
                         const char *fields);
int main(int argc, char **argv)
{
    char buf[640];
    int n;
    if (argc < 3) return 2;
    n = nac_mms_index_format(buf, sizeof buf, argv[1],
                             argv[2][0] ? argv[2] : (const char *)0);
    fwrite(buf, 1, (size_t)n, stdout);
    return 0;
}
"""


class FormatterContract(unittest.TestCase):
    """The exact bytes the guest prints, without a guest."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        d = Path(cls.tmp.name)
        src = d / "fmt_unit.c"
        # Stop at the first interposer: the formatter needs only snprintf.
        text = SRC.read_text()
        head = text.split("int MMS_DB_open_database", 1)[0]
        src.write_text(head + "\n")
        harness = d / "harness.c"
        harness.write_text(_HARNESS)
        cls.exe = d / "fmt_test"
        r = subprocess.run(["cc", "-O0", "-o", str(cls.exe), str(harness),
                            str(src)], capture_output=True, text=True)
        if r.returncode != 0:
            raise unittest.SkipTest("native cc unavailable: " + r.stderr[-400:])

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def fmt(self, kind, fields):
        r = subprocess.run([str(self.exe), kind, fields], capture_output=True,
                           text=True, timeout=20)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_db_marker_exact_bytes(self):
        self.assertEqual(self.fmt("DB", "event=done n=1 rc=0"),
                         "NAC_MMS_INDEX_DB event=done n=1 rc=0\n")

    def test_walk_marker_exact_bytes(self):
        self.assertEqual(
            self.fmt("WALK", "event=open n=2 path=/media/datastore_rw/jukebox"),
            "NAC_MMS_INDEX_WALK event=open n=2 path=/media/datastore_rw/jukebox\n")

    def test_null_fields_are_labelled_not_crashing(self):
        self.assertEqual(self.fmt("DB", ""), "NAC_MMS_INDEX_DB \n")

    def test_formatter_matches_python_classifier(self):
        # A console built from the C formatter must classify as rows-written.
        lines = [
            self.fmt("START", "pid=1 alias=jukebox-player uuid=jukebox").strip(),
            self.fmt("DB", "event=open n=1 path=/var/lib/mms/jukebox.db flags=2 rc=-1").strip(),
            self.fmt("DB", "event=done n=1 rc=0").strip(),
            self.fmt("WALK", "event=open n=2 path=/media/datastore_rw/jukebox").strip(),
            self.fmt("DONE", "rows=3 sha256=abc").strip(),
            "NAC_MEDIA_JUKEBOX_TREE_READY path=/media/datastore_rw/jukebox files=3 tree_sha256=abc",
            "NAC_TILE_MMS_INDEX tile=media preload=1 db=/var/lib/mms/jukebox.db",
            "NAC_CAS_SEED open_req=/var/lib/mms/jukebox.db",
            "NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db "
            "rc=0 clean=0",
        ]
        out = RD._classify_rows("\n".join(lines), 3)
        self.assertEqual(out["verdict"], "rows-written", out)


class ObserverSource(unittest.TestCase):
    def test_build_script_targets_the_guest_abi(self):
        text = BUILD.read_text()
        self.assertIn("arm-linux.3.10.0-gnueabihf.2.18", text)
        self.assertIn("-nostdlib", text)
        self.assertIn("libNacMmsIndex.so", text)

    def test_observer_defines_no_row_reader(self):
        """Faking the reader would prove nothing (G8/D8)."""
        text = SRC.read_text()
        for sym in ("MMS_DBs_get_track_info", "MMS_DB_get_num_tracks",
                    "MMS_DB_browse", "MMS_DBs_get_total_basic_track_count"):
            self.assertNotIn(f"{sym}(", text)

    def test_observer_only_observes_and_forwards(self):
        text = SRC.read_text()
        # Every interposer must call through to the resolved real function.
        for real in ("real_cas_open(", "real_opendir(", "real_unlink(",
                     "fn(path, flags, mode)"):
            self.assertIn(real, text)

    def test_observer_watches_the_two_real_paths(self):
        text = SRC.read_text()
        self.assertIn("/media/datastore_rw/jukebox", text)
        self.assertIn("/var/lib/mms", text)

    def test_observer_is_opt_in_by_env(self):
        text = SRC.read_text()
        self.assertIn("NAC_MMS_INDEX_ROOT", text)
        self.assertIn("NAC_MMS_INDEX_DBDIR", text)


class LauncherWiring(unittest.TestCase):
    """The guest hook must not let a stale fake DB stand in for the writer's."""

    def setUp(self):
        self.sh = (ROOT / "emulator-rt/guest/nac-tile-apps.sh").read_text()

    def test_indexer_functions_exist_and_are_opt_in(self):
        self.assertIn("stage_media_jukebox() {", self.sh)
        self.assertIn("start_media_indexer() {", self.sh)
        self.assertIn('[ "${NAC_TILE_MMS_INDEX:-0}" = 1 ]', self.sh)

    def test_r2_payload_root_is_not_the_initramfs_path(self):
        """run r1 read the fixture from /nac, which the chroot cannot see."""
        self.assertIn("nac_payload_root() {", self.sh)
        self.assertIn('src_dir=${NAC_TILE_MEDIA_JBX_SRC:-$payload/assets/media-jukebox}', self.sh)
        self.assertNotIn('src_dir=${NAC_TILE_MEDIA_JBX_SRC:-/nac/', self.sh)
        self.assertIn("cas_payload=$(nac_payload_root)", self.sh)

    def test_r2_dbdir_is_created_before_the_start(self):
        self.assertIn("nac_ensure_dbdir() {", self.sh)
        self.assertIn("nac_mms_rw_dir() {", self.sh)
        ensure = self.sh.index('nac_ensure_dbdir "$rwdir"')
        start = self.sh.index('"$alias" $args')
        self.assertLess(ensure, start, "the dir must exist before the writer starts")
        self.assertIn("NAC_MMS_INDEX_DBDIR path=$d state=$st writable=$w", self.sh)
        # it reads the stock config instead of hard-coding the path twice
        self.assertIn("mms_rw_dir", self.sh)
        self.assertIn("/var/lib/mms", self.sh)

    def test_r2_start_line_repeats_the_s1_gap(self):
        self.assertIn("s1_gap=no_shipped_starter_in_image", self.sh)

    def test_alias_points_at_the_shipped_binary(self):
        self.assertIn("/bin/ln -sf /usr/bin/media-player", self.sh)

    def test_cas_fixture_skips_the_db_the_indexer_owns(self):
        self.assertIn("NAC_MEDIA_CAS_FIXTURE_SKIP reason=stock_writer_owns_db", self.sh)
        # the skip must be keyed on the same uuid the indexer writes
        self.assertIn("idx_uuid=${NAC_TILE_MMS_INDEX_UUID:-jukebox}", self.sh)
        self.assertIn('[ "$id" = "$idx_uuid" ]', self.sh)

    def test_provider_stands_down_unless_explicitly_paired(self):
        self.assertIn("NAC_MMS_PROVIDER_STANDDOWN reason=stock_writer_index", self.sh)
        self.assertIn("NAC_MMS_MOCK_WITH_INDEX", self.sh)

    def test_indexer_runs_before_the_app_launch(self):
        idx = self.sh.index("start_media_indexer\n")
        launch = self.sh.index("NAC_TILE_APP_LAUNCH tile=$t")
        self.assertLess(idx, launch)


class EnvForwarding(unittest.TestCase):
    """A knob read in the guest but not forwarded is measured 'off'."""

    def test_qemu_rt3_forwards_every_indexer_knob(self):
        src = (ROOT / "tools/qemu_rt3.py").read_text()
        for knob in ("NAC_TILE_MMS_INDEX", "NAC_TILE_MMS_INDEX_UUID",
                     "NAC_TILE_MMS_INDEX_ARGS", "NAC_TILE_MMS_INDEX_WAIT",
                     "NAC_TILE_MEDIA_JBX_SRC", "NAC_TILE_MEDIA_JBX_ROOT",
                     # r2: resolved inside the chroot, overridable from outside
                     "NAC_TILE_PAYLOAD_ROOT", "NAC_TILE_MMS_CONF",
                     "NAC_MMS_MOCK_WITH_INDEX"):
            self.assertIn(f"'{knob}'", src, knob)

    def test_prepare_rt_builds_and_packs_the_tree(self):
        src = (ROOT / "tools/prepare_rt.py").read_text()
        self.assertIn("build_mms_index()", src)
        self.assertIn("stage_media_jukebox_fixture()", src)
        self.assertIn('"media-jukebox"', src)

    def test_evidence_snapshot_reports_the_indexer(self):
        src = (ROOT / "emulator-rt/guest/nac-evidence.sh").read_text()
        self.assertIn("SIX_MEDIA_INDEX", src)
        self.assertIn("SIX_MEDIA_INDEX_DB_FILE", src)

    def test_evidence_snapshot_names_the_r1_failure_modes(self):
        src = (ROOT / "emulator-rt/guest/nac-evidence.sh").read_text()
        for line in ("SIX_MEDIA_INDEX_TREE_FILES", "SIX_MEDIA_INDEX_DBDIR",
                     "SIX_MEDIA_INDEX_WALK_RESULT", "SIX_MEDIA_INDEX_PATH",
                     "SIX_MEDIA_INDEX_HARNESS", "SIX_MEDIA_INDEX_LOG"):
            self.assertIn(line, src, line)


class JukeboxTree(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name) / "jukebox"

    def tearDown(self):
        self.tmp.cleanup()

    def test_build_is_deterministic(self):
        a = JBX.build_tree(str(self.dir))
        b = JBX.build_tree(str(self.dir))
        self.assertEqual(a["tree_sha256"], b["tree_sha256"])
        self.assertEqual(len(a["entries"]), 3)

    def test_files_are_valid_wavs(self):
        m = JBX.build_tree(str(self.dir))
        JBX.check_tree(str(self.dir))
        for e in m["entries"]:
            p = self.dir / e["relpath"]
            with wave.open(str(p)) as w:
                self.assertEqual(w.getnchannels(), 1)
                self.assertEqual(w.getframerate(), JBX.SAMPLE_RATE)
                self.assertEqual(w.getsampwidth(), 2)
                self.assertAlmostEqual(w.getnframes() / w.getframerate(),
                                       JBX.FRAME_SECONDS, places=6)

    def test_tags_are_present_ascii(self):
        JBX.build_tree(str(self.dir))
        p = self.dir / "01-fixture-artist/01-fixture-track-one.wav"
        raw = p.read_bytes()
        self.assertIn(b"INFO", raw)
        self.assertIn(b"INAM", raw)
        self.assertIn(b"Fixture Track One", raw)
        self.assertIn(b"IART", raw)

    def test_extension_is_in_product_audio_filetypes(self):
        # /etc/mms.conf product_audio_filetypes=mp3|mp2|ogg|wav|wma|aac|m4a|m4b
        allowed = set("mp3|mp2|ogg|wav|wma|aac|m4a|m4b".split("|"))
        m = JBX.build_tree(str(self.dir))
        for e in m["entries"]:
            self.assertIn(e["ext"], allowed)

    def test_tree_stays_small(self):
        m = JBX.build_tree(str(self.dir))
        self.assertLess(m["total_bytes"], 64 * 1024)

    def test_check_detects_tampering(self):
        JBX.build_tree(str(self.dir))
        JBX.check_tree(str(self.dir), 3)
        p = self.dir / "01-fixture-artist/01-fixture-track-one.wav"
        data = bytearray(p.read_bytes())
        data[-1] ^= 0xFF
        p.write_bytes(bytes(data))
        with self.assertRaises(SystemExit):
            JBX.check_tree(str(self.dir), 3)

    def test_check_detects_a_missing_file(self):
        JBX.build_tree(str(self.dir))
        (self.dir / "02-fixture-artist/03-fixture-track-three.wav").unlink()
        with self.assertRaises(SystemExit):
            JBX.check_tree(str(self.dir), 3)

    def test_manifest_records_the_root_and_digest(self):
        JBX.build_tree(str(self.dir))
        man = self.dir / JBX.MANIFEST_NAME
        self.assertTrue(man.is_file())
        data = json.loads(man.read_text())
        self.assertEqual(data["root"], "/media/datastore_rw/jukebox")
        self.assertEqual(len(data["tree_sha256"]), 64)

    def test_cli_build_and_check(self):
        r = subprocess.run([sys.executable, str(JBOX), "build", "--out", str(self.dir)],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("NAC_MEDIA_JUKEBOX_TREE_READY", r.stdout)
        r = subprocess.run([sys.executable, str(JBOX), "check", "--out", str(self.dir)],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("NAC_MEDIA_JUKEBOX_TREE_OK", r.stdout)


class LauncherRuntime(unittest.TestCase):
    """Run the REAL launcher functions on the host (no QEMU, no rootfs).

    The r1 failures were path mistakes inside a shell hook, which a source-text
    assertion cannot catch.  These tests source nac-tile-apps.sh with
    NAC_TILE_LIB_ONLY=1 and call the staging functions in a temp directory.
    Every /bin/busybox call is shadowed by a PATH shim, so the host run behaves
    like the guest's busybox without needing one.
    """

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.bin = self.d / "bin"
        self.bin.mkdir()
        bb = self.bin / "busybox"
        bb.write_text('#!/bin/sh\nexec "$@"\n')
        bb.chmod(0o755)
        self.payload = self.d / "payload"
        self.src = self.payload / "assets" / "media-jukebox"
        self.src.mkdir(parents=True)
        JBX.build_tree(str(self.src), files=3)
        self.media = self.d / "media"
        self.var = self.d / "var"

    def tearDown(self):
        self.tmp.cleanup()

    def _run(self, env_extra: str, body: str) -> tuple[int, str]:
        script = self.d / "run.sh"
        script.write_text(
            "set -e\n"
            f"PATH={self.bin}:/usr/bin:/bin:$PATH\n"
            f"NAC_TILE_LIB_ONLY=1 NAC_DIR={self.d / 'nac'} "
            f"NAC_TILE_WORK={self.d / 'work'} "
            f"NAC_TILE_PAYLOAD_ROOT={self.payload} "
            f"NAC_TILE_MEDIA_JBX_ROOT={self.media / 'jukebox'} "
            "NAC_TILE_MMS_INDEX=1\n"
            f"export NAC_TILE_LIB_ONLY NAC_DIR NAC_TILE_WORK NAC_TILE_PAYLOAD_ROOT "
            f"NAC_TILE_MEDIA_JBX_ROOT NAC_TILE_MMS_INDEX\n"
            f"{env_extra}\n"
            f". '{ROOT / 'emulator-rt/guest/nac-tile-apps.sh'}'\n"
            f"{body}\n")
        r = subprocess.run(["sh", str(script)], capture_output=True, text=True,
                           timeout=120)
        return r.returncode, r.stdout + r.stderr

    def test_stage_copies_the_tree_to_the_path_the_writer_reads(self):
        rc, out = self._run("", "stage_media_jukebox")
        self.assertEqual(rc, 0, out)
        self.assertIn("NAC_MEDIA_JUKEBOX_TREE_READY", out)
        self.assertNotIn("TREE_MISSING", out)
        staged = sorted(p.name for p in (self.media / "jukebox").rglob("*.wav"))
        self.assertEqual(len(staged), 3, staged)
        self.assertIn("seen=3", out)

    def test_missing_payload_is_named_with_its_candidates(self):
        rc, out = self._run(f"NAC_TILE_MEDIA_JBX_SRC={self.d}/nope",
                            "stage_media_jukebox || echo LAUNCHER_RC=$?")
        self.assertIn("NAC_MEDIA_JUKEBOX_TREE_MISSING", out)
        self.assertIn("NAC_MEDIA_JUKEBOX_TREE_CANDIDATE", out)
        self.assertIn("LAUNCHER_RC=1", out)

    def test_dbdir_is_created_writable(self):
        rc, out = self._run("", f"nac_ensure_dbdir {self.var}/lib/mms")
        self.assertEqual(rc, 0, out)
        self.assertIn(f"NAC_MMS_INDEX_DBDIR path={self.var}/lib/mms state=created "
                      "writable=1", out)
        self.assertTrue((self.var / "lib/mms").is_dir())

    def test_dbdir_existing_is_reported_not_recreated(self):
        (self.var / "lib/mms").mkdir(parents=True)
        rc, out = self._run("", f"nac_ensure_dbdir {self.var}/lib/mms")
        self.assertEqual(rc, 0, out)
        self.assertIn("state=exists writable=1", out)

    def test_dbdir_failure_is_fatal_and_named(self):
        blocker = self.d / "blocker"
        blocker.write_text("x")
        rc, out = self._run("", f"if nac_ensure_dbdir {blocker}/lib/mms; then "
                                "echo LAUNCHER_RC=0; else echo LAUNCHER_RC=1; fi")
        self.assertIn("state=FAILED writable=0", out)
        self.assertIn("LAUNCHER_RC=1", out)

    def test_payload_root_falls_back_to_the_chroot_copy(self):
        # $NAC_DIR is /tmp/nac inside the chroot; its sibling assets/ is the
        # payload.  r1 looked at /nac instead and found nothing.
        root = self.d / "chroot"
        nac = root / "tmp" / "nac"
        nac.mkdir(parents=True)
        (root / "tmp" / "assets" / "media-jukebox").mkdir(parents=True)
        script = self.d / "pr.sh"
        script.write_text(
            f"PATH={self.bin}:/usr/bin:/bin:$PATH\n"
            f"NAC_TILE_LIB_ONLY=1 NAC_DIR={nac} NAC_TILE_WORK={self.d / 'work'} "
            "NAC_TILE_PAYLOAD_ROOT=\n"
            ". '" + str(ROOT / 'emulator-rt/guest/nac-tile-apps.sh') + "'\n"
            "NAC_DIR=" + str(nac) + "\n"
            "nac_payload_root\n")
        r = subprocess.run(["sh", str(script)], capture_output=True, text=True,
                           timeout=60,
                           env={**os.environ, "NAC_TILE_PAYLOAD_ROOT": ""})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        got = os.path.realpath(r.stdout.strip().splitlines()[-1])
        self.assertEqual(got, os.path.realpath(root / "tmp"))

    def test_rw_dir_comes_from_the_stock_config(self):
        cfg = self.d / "mms.conf"
        # The path comes from the config, not from a hard-coded literal.
        cfg.write_text("[MMS]\nmms_rw_dir=/var/lib/mms\njukebox_path=/media/x\n")
        rc, out = self._run(f"NAC_TILE_MMS_CONF={cfg}", "nac_mms_rw_dir")
        self.assertIn("/var/lib/mms", out)
        cfg.write_text("[MMS]\nmms_rw_dir=/srv/mmsdb\n")
        rc, out = self._run(f"NAC_TILE_MMS_CONF={cfg}", "nac_mms_rw_dir")
        self.assertIn("/srv/mmsdb", out)
        # An unreadable config falls back to the documented default.
        rc, out = self._run(f"NAC_TILE_MMS_CONF={self.d}/no-such.conf",
                            "nac_mms_rw_dir")
        self.assertIn("/var/lib/mms", out)


class Classifier(unittest.TestCase):
    """Fail-closed ladder, including a real SQLite row count."""

    BASE = "\n".join([
        "NAC_MEDIA_JUKEBOX_TREE_READY path=/media/datastore_rw/jukebox files=3 tree_sha256=abc",
        "NAC_TILE_MMS_INDEX tile=media preload=1 db=/var/lib/mms/jukebox.db",
        "NAC_MMS_INDEX_START pid=812 alias=jukebox-player uuid=jukebox",
        "NAC_MMS_INDEX_DB event=open n=1 path=/var/lib/mms/jukebox.db flags=2 rc=-1",
        "NAC_MMS_INDEX_DB event=done n=1 rc=0",
        "NAC_MMS_INDEX_WALK event=open n=2 path=/media/datastore_rw/jukebox",
        "NAC_MMS_INDEX_DONE rows=3 sha256=deadbeef",
        "NAC_CAS_SEED open_req=/var/lib/mms/jukebox.db",
        "NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db rc=0 clean=0",
    ])

    CAS_REQ = "NAC_CAS_SEED open_req=/var/lib/mms/jukebox.db"
    CAS_DONE = ("NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db "
                "rc=0 clean=0")

    def _db(self, path, rows):
        con = sqlite3.connect(path)
        con.execute("CREATE TABLE basic_track_data (track_id INTEGER PRIMARY KEY,"
                    " filename TEXT, directory_id INTEGER, class INTEGER, flags INTEGER)")
        for i in range(rows):
            con.execute("INSERT INTO basic_track_data VALUES (?,?,?,?,?)",
                        (i + 1, f"t{i}.wav", 1, 0x100, 0))
        con.execute("INSERT INTO basic_track_data VALUES (99,'v.mp4',1,0x200,0)")
        con.commit()
        con.close()

    def test_rows_written(self):
        with tempfile.TemporaryDirectory() as d:
            db = os.path.join(d, "jukebox.db")
            self._db(db, 3)
            out = RD.classify(self.BASE, db)
            self.assertEqual(out["verdict"], "rows-written", out)
            self.assertEqual(out["db_rows"], 3)  # video row excluded
            self.assertTrue(out["rows_ok"])

    def test_no_reader_when_the_app_never_opened(self):
        with tempfile.TemporaryDirectory() as d:
            db = os.path.join(d, "jukebox.db")
            self._db(db, 3)
            console = self.BASE.replace(
                self.CAS_REQ + "\n" + self.CAS_DONE, "")
            out = RD.classify(console, db)
            self.assertEqual(out["verdict"], "no-reader", out)
            self.assertEqual(out["reader_status"], "none")
            self.assertFalse(out["checks"]["reader_open_requested"])
            self.assertFalse(out["checks"]["reader_open_ok"])

    def test_reader_request_alone_is_not_an_open(self):
        """open_req is printed before the real open; it is not a result."""
        with tempfile.TemporaryDirectory() as d:
            db = os.path.join(d, "jukebox.db")
            self._db(db, 3)
            out = RD.classify(self.BASE.replace(self.CAS_DONE, ""), db)
            self.assertEqual(out["verdict"], "no-reader", out)
            self.assertEqual(out["reader_status"], "requested")
            self.assertTrue(out["checks"]["reader_open_requested"])
            self.assertFalse(out["checks"]["reader_open_ok"])
            self.assertIsNone(out["reader_done_line"])
            self.assertIn("no open_done", out["next"])

    def test_reader_failed_open_is_not_an_open(self):
        """A matched open_done with rc != 0 is a failure, not a request."""
        with tempfile.TemporaryDirectory() as d:
            db = os.path.join(d, "jukebox.db")
            self._db(db, 3)
            failed = self.CAS_DONE.replace("rc=0", "rc=7").replace(
                "clean=0", "clean=-1")
            out = RD.classify(self.BASE.replace(self.CAS_DONE, failed), db)
            self.assertEqual(out["verdict"], "no-reader", out)
            self.assertEqual(out["reader_status"], "failed")
            self.assertTrue(out["checks"]["reader_open_failed"])
            self.assertFalse(out["checks"]["reader_open_ok"])
            self.assertEqual(out["reader_rc"], 7)
            self.assertEqual(out["reader_fail_line"], failed)
            self.assertIn("FAILED", out["next"])

    def test_reader_done_must_match_the_requested_path(self):
        """A successful open of another DB does not open this one."""
        with tempfile.TemporaryDirectory() as d:
            db = os.path.join(d, "jukebox.db")
            self._db(db, 3)
            other = self.CAS_DONE.replace(
                "path=/var/lib/mms/jukebox.db",
                "path=/var/lib/mms/USBMassStorage.db")
            out = RD.classify(self.BASE.replace(self.CAS_DONE, other), db)
            self.assertEqual(out["verdict"], "no-reader", out)
            self.assertEqual(out["reader_status"], "requested")
            self.assertFalse(out["checks"]["reader_open_ok"])

    def test_reader_explicit_no_redirect_accepts_unambiguously(self):
        with tempfile.TemporaryDirectory() as d:
            db = os.path.join(d, "jukebox.db")
            self._db(db, 3)
            unredirected = (self.CAS_DONE
                            + " effective=/var/lib/mms/jukebox.db redirect=0")
            out = RD.classify(self.BASE.replace(self.CAS_DONE, unredirected), db)
            self.assertEqual(out["verdict"], "rows-written", out)
            self.assertEqual(out["reader_effective_path"],
                             "/var/lib/mms/jukebox.db")
            self.assertFalse(out["reader_redirect"])
            self.assertFalse(out["reader_redirect_ambiguous"])

    def test_reader_redirected_open_is_not_a_real_jukebox_open(self):
        with tempfile.TemporaryDirectory() as d:
            db = os.path.join(d, "jukebox.db")
            self._db(db, 3)
            redirected = self.CAS_DONE + " effective=/tmp/seed.db redirect=1"
            out = RD.classify(self.BASE.replace(self.CAS_DONE, redirected), db)
            self.assertEqual(out["verdict"], "no-reader", out)
            self.assertEqual(out["reader_status"], "redirected")
            self.assertFalse(out["checks"]["reader_open_ok"])
            self.assertTrue(out["checks"]["reader_open_redirected"])
            self.assertIn("REDIRECTED", out["next"])

    def test_reader_legacy_marker_with_mismatched_seed_db_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            db = os.path.join(d, "jukebox.db")
            self._db(db, 3)
            console = ("NAC_TILE_CAS_SEED tile=media preload=1 db=/tmp/seed.db\n"
                       + self.BASE)
            out = RD.classify(console, db)
            self.assertEqual(out["verdict"], "no-reader", out)
            self.assertEqual(out["reader_status"], "redirected")

    def test_reader_legacy_marker_remains_compatible_and_flagged_ambiguous(self):
        with tempfile.TemporaryDirectory() as d:
            db = os.path.join(d, "jukebox.db")
            self._db(db, 3)
            out = RD.classify(self.BASE, db)
            self.assertEqual(out["verdict"], "rows-written", out)
            self.assertTrue(out["reader_redirect_ambiguous"])
            self.assertIn("ambiguous", out["next"].lower())

    def test_reader_partial_or_malformed_suffix_is_rejected(self):
        suffixes = (
            " effective=/var/lib/mms/jukebox.db",
            " redirect=0",
            " effective=/var/lib/mms/jukebox.db redirect=2",
            " effective=/var/lib/mms/jukebox.db redirect=0 extra=1",
            " effective=(null) redirect=0",
            " effective=jukebox.db redirect=0",
            " bogus=1",
        )
        with tempfile.TemporaryDirectory() as d:
            db = os.path.join(d, "jukebox.db")
            self._db(db, 3)
            for suffix in suffixes:
                with self.subTest(suffix=suffix):
                    out = RD.classify(
                        self.BASE.replace(self.CAS_DONE, self.CAS_DONE + suffix),
                        db)
                    self.assertEqual(out["verdict"], "no-reader", out)
                    self.assertEqual(out["reader_status"], "malformed")
                    self.assertFalse(out["checks"]["reader_open_ok"])
                    self.assertTrue(out["checks"]["reader_open_malformed"])
                    self.assertIn("malformed", out["next"].lower())

    def test_reader_success_after_a_failed_retry_is_an_open(self):
        """openDb retries; a later rc=0 is the successful matching result."""
        with tempfile.TemporaryDirectory() as d:
            db = os.path.join(d, "jukebox.db")
            self._db(db, 3)
            retry = self.CAS_DONE.replace("n=1", "n=2").replace(
                "rc=0", "rc=7")
            console = self.BASE.replace(
                self.CAS_DONE, retry + "\n" + self.CAS_DONE)
            out = RD.classify(console, db)
            self.assertEqual(out["verdict"], "rows-written", out)
            self.assertEqual(out["reader_status"], "opened")
            self.assertEqual(out["reader_rc"], 0)

    def test_no_rows_when_the_writer_wrote_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            db = os.path.join(d, "jukebox.db")
            self._db(db, 0)
            out = RD.classify(self.BASE, db)
            self.assertEqual(out["verdict"], "no-rows", out)
            self.assertFalse(out["rows_ok"])

    def test_no_writer_when_the_db_never_opened_ok(self):
        console = self.BASE.replace("NAC_MMS_INDEX_DB event=done n=1 rc=0", "")
        with tempfile.TemporaryDirectory() as d:
            db = os.path.join(d, "jukebox.db")
            self._db(db, 3)
            out = RD.classify(console, db)
            self.assertEqual(out["verdict"], "no-writer", out)

    def test_no_data_when_the_indexer_never_started(self):
        console = self.BASE.replace(
            "NAC_MMS_INDEX_START pid=812 alias=jukebox-player uuid=jukebox", "")
        with tempfile.TemporaryDirectory() as d:
            db = os.path.join(d, "jukebox.db")
            self._db(db, 3)
            out = RD.classify(console, db)
            self.assertEqual(out["verdict"], "no-data", out)

    def test_no_data_when_the_indexer_never_finished(self):
        console = self.BASE.replace("NAC_MMS_INDEX_DONE rows=3 sha256=deadbeef", "")
        with tempfile.TemporaryDirectory() as d:
            db = os.path.join(d, "jukebox.db")
            self._db(db, 3)
            out = RD.classify(console, db)
            self.assertEqual(out["verdict"], "no-data", out)

    def test_no_claim_when_the_run_was_not_armed(self):
        out = RD.classify("just a boot log\n", None)
        self.assertEqual(out["verdict"], "no-claim", out)

    def test_no_data_without_a_db_snapshot(self):
        out = RD.classify(self.BASE, None)
        self.assertEqual(out["verdict"], "no-data", out)

    def test_unreadable_db_is_reported_not_fatal(self):
        out = RD.classify(self.BASE, "/nonexistent/x.db")
        self.assertEqual(out["verdict"], "no-data", out)
        self.assertIsNotNone(out["db_error"])

    def test_exit_code_is_fail_closed(self):
        with tempfile.TemporaryDirectory() as d:
            log = os.path.join(d, "console.log")
            with open(log, "w") as f:
                f.write(self.BASE)
            r = subprocess.run([sys.executable,
                                str(ROOT / "tools/media_stockwriter_readout.py"),
                                "--console", log], capture_output=True, text=True,
                               timeout=60)
            self.assertEqual(r.returncode, 1)
            self.assertIn("MEDIA_STOCKWRITER", r.stdout)

    def test_self_test_passes(self):
        r = subprocess.run([sys.executable,
                            str(ROOT / "tools/media_stockwriter_readout.py"),
                            "--self-test"], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"self-test: (\d+)/\1 passed")


@unittest.skipUnless(FIRMWARE.is_dir(), "firmware tree not present")
class StaticPins(unittest.TestCase):
    """The RE claims this branch rests on, asserted against the real tree."""

    def _strings(self, rel):
        r = subprocess.run(["strings", "-a", str(FIRMWARE / rel)],
                           capture_output=True, text=True, timeout=120)
        return r.stdout

    def test_media_player_reads_jukebox_path(self):
        self.assertIn("jukebox_path", self._strings("usr/bin/media-player"))
        self.assertIn("Jukebox Player", self._strings("usr/bin/media-player"))

    def test_mms_is_not_the_indexer(self):
        s = self._strings("usr/bin/mms")
        self.assertNotIn("jukebox_path", s)
        self.assertNotIn("jukebox-player", s)

    def test_jukebox_player_alias_is_absent(self):
        self.assertFalse((FIRMWARE / "usr/bin/jukebox-player").exists())
        self.assertTrue((FIRMWARE / "usr/bin/msc-player").is_symlink())

    def test_mms_spawn_dispatcher_classes(self):
        # 0x14ebc cmp r9,#0x10 ; 0x14ec4 cmp r9,#0x800 ; fork at 0x15104
        data = (FIRMWARE / "usr/bin/mms").read_bytes()
        text_off, text_addr = 0x6310, 0xE310

        def word(addr):
            return struct.unpack_from("<I", data, text_off + addr - text_addr)[0]

        self.assertEqual(word(0x14EBC), 0xE3590010)  # cmp r9, #0x10
        self.assertEqual(word(0x14EC4), 0xE3590B02)  # cmp r9, #0x800
        self.assertEqual(word(0x14FC8) & 0xFF000000, 0xEB000000)  # bl g_shell_parse_argv
        self.assertEqual(word(0x15104) & 0xFF000000, 0xEB000000)  # bl fork

    def test_indexer_artifact_sha256(self):
        want = "ef4780ed634e92e7f82d0656a9e0d89b4e0c997ec4d274ec141a1acd7183bc30"
        h = hashlib.sha256((FIRMWARE / "usr/bin/media-player").read_bytes()).hexdigest()
        self.assertEqual(h, want)

    def test_mms_artifact_sha256(self):
        want = "6fc6c39f1369058c36814db4620cd31bc3bbc490ad2610de0ce407e953f54a76"
        h = hashlib.sha256((FIRMWARE / "usr/bin/mms").read_bytes()).hexdigest()
        self.assertEqual(h, want)

    def test_conf_pins(self):
        want = "45de17faa7b9064dfec6e5b2900b0d586bb3683171a096532998f52026d718dc"
        h = hashlib.sha256((FIRMWARE / "etc/mms.conf").read_bytes()).hexdigest()
        self.assertEqual(h, want)

    def test_conf_audio_filetypes_admit_wav(self):
        text = (FIRMWARE / "etc/mms.conf").read_text()
        line = [ln for ln in text.splitlines()
                if ln.startswith("product_audio_filetypes")][0]
        self.assertIn("wav", line.split("=", 1)[1].split("|"))

    def test_conf_paths(self):
        text = (FIRMWARE / "etc/mms.conf").read_text()
        self.assertIn("mms_rw_dir=/var/lib/mms", text)
        self.assertIn("jukebox_path=/media/datastore_rw/jukebox", text)


class LiveJukeboxCasPreload(unittest.TestCase):
    """start_live_jukebox arms the CAS open observer into the shipped indexer.

    The jukebox-mode lane used to start the shipped indexer (media-player as
    jukebox-player) with NO observer at all, so its real
    /var/lib/mms/jukebox.db open was invisible to the witness.  The shared
    NAC_TILE_MEDIA_CAS=1 knob now preloads the observe-and-forward
    libNacCasSeed.so into that launch, logged either way.  These tests source
    the REAL launcher with NAC_TILE_LIB_ONLY=1 and drive start_live_jukebox
    with stubs; the host has no /bin/busybox, so the background exec itself
    fails harmlessly and only the marker/decision logic is asserted here (the
    LD_PRELOAD wiring on the env -i line is pinned structurally).
    """

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.bin = self.d / "bin"
        self.bin.mkdir()
        # dbus-send stub: NameHasOwner true, ListDevices answers one jukebox
        # struct so the confirm loop finishes on the first attempt.
        dbus = self.bin / "dbus-send"
        dbus.write_text(
            '#!/bin/sh\n'
            'case "$*" in\n'
            '  *NameHasOwner*) echo "   boolean true" ;;\n'
            '  *ListDevices*)\n'
            '    echo "method return sender=:1.0 -> dest=:1.2 reply_serial=2"\n'
            '    echo "   array ["\n'
            '    echo "      struct {"\n'
            '      echo \'         string "jukebox"\'\n'
            '    echo "      }"\n'
            '    echo "   ]" ;;\n'
            'esac\n'
            'exit 0\n')
        dbus.chmod(0o755)
        self.payload = self.d / "payload"
        self.src = self.payload / "assets" / "media-jukebox"
        self.src.mkdir(parents=True)
        JBX.build_tree(str(self.src), files=3)
        self.nac = self.d / "nac"
        self.nac.mkdir()
        self.work = self.d / "work"
        self.work.mkdir()
        self.mms_conf = self.d / "mms.conf"
        self.mms_conf.write_text(
            "[MMS]\nmms_rw_dir=%s/var/lib/mms\n" % self.d)
        self.cas_lib = self.nac / "libNacCasSeed.so"

    def tearDown(self):
        self.tmp.cleanup()

    def _run(self, knob, lib_present):
        if lib_present:
            self.cas_lib.write_bytes(b"fixture-observer")
        elif self.cas_lib.exists():
            self.cas_lib.unlink()
        script = self.d / "run.sh"
        script.write_text(
            f"PATH={self.bin}:/usr/bin:/bin:$PATH\n"
            f"NAC_TILE_LIB_ONLY=1 NAC_TILE_NAC_DIR={self.nac} "
            f"NAC_TILE_WORK={self.work} "
            f"NAC_TILE_PAYLOAD_ROOT={self.payload} "
            f"DBUS_SYSTEM_BUS_ADDRESS=unix:path={self.d}/bus \n"
            f"export NAC_TILE_LIB_ONLY NAC_TILE_NAC_DIR NAC_TILE_WORK "
            f"NAC_TILE_PAYLOAD_ROOT DBUS_SYSTEM_BUS_ADDRESS\n"
            f"{knob}\n"
            f". '{ROOT / 'emulator-rt/guest/nac-tile-apps.sh'}'\n"
            # Stub the steps that would touch host paths or need the guest:
            # staging/dbdir are covered by LauncherRuntime; here only the
            # CAS-preload decision and launch wiring are under test.
            "owned() { return 0; }\n"
            "stage_media_jukebox() { return 0; }\n"
            "nac_ensure_dbdir() { return 0; }\n"
            "nac_mms_rw_dir() { echo " + str(self.d / "var/lib/mms") + "; }\n"
            "start_live_jukebox || echo LAUNCHER_RC=$?\n")
        r = subprocess.run(["sh", str(script)], capture_output=True, text=True,
                           timeout=120)
        return r.returncode, r.stdout + r.stderr

    def test_knob_off_logs_knob_off_and_never_names_a_preload(self):
        rc, out = self._run("NAC_TILE_MEDIA_CAS=0\nexport NAC_TILE_MEDIA_CAS",
                            lib_present=True)
        self.assertIn("NAC_MMS_JUKEBOX_CAS preload=0 reason=knob-off", out)
        self.assertNotIn("NAC_MMS_JUKEBOX_CAS preload=1", out)

    def test_knob_on_with_lib_logs_preload_1(self):
        rc, out = self._run("NAC_TILE_MEDIA_CAS=1\nexport NAC_TILE_MEDIA_CAS",
                            lib_present=True)
        self.assertIn(f"NAC_MMS_JUKEBOX_CAS preload=1 lib={self.cas_lib}", out)

    def test_knob_on_with_missing_lib_is_a_measured_fact(self):
        rc, out = self._run("NAC_TILE_MEDIA_CAS=1\nexport NAC_TILE_MEDIA_CAS",
                            lib_present=False)
        self.assertIn(f"NAC_MMS_JUKEBOX_CAS preload=0 lib={self.cas_lib} "
                      "missing=1", out)
        self.assertNotIn("NAC_MMS_JUKEBOX_CAS preload=1", out)

    def test_launch_line_carries_the_preload_into_the_env_i_exec(self):
        sh = (ROOT / "emulator-rt/guest/nac-tile-apps.sh").read_text()
        start = sh.index("start_live_jukebox() (")
        body = sh[start:start + 4000]
        self.assertIn('LD_PRELOAD="$jbx_cas_preload"', body)
        self.assertIn('jbx_cas_lib=${NAC_TILE_CAS_SEED_LIB:-'
                      '$NAC_DIR/libNacCasSeed.so}', body)
        # the observer decision is gated on the shared media knob
        self.assertIn('if [ "${NAC_TILE_MEDIA_CAS:-0}" = "1" ]; then', body)


if __name__ == "__main__":
    unittest.main()
