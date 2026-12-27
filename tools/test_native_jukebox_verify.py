"""Offline tests for tools/native_jukebox_verify.py.

Every DB here is synthetic and built in a temp directory by the host's own
sqlite3; no QEMU, no guest, no firmware file is touched. The point is to pin the
transport/quiescence contract from `notes/STATUS-2026-12-20.md` line 40: an
export frame either verifies or the tool says why not -- it never fills a gap.
"""

import base64
import hashlib
import io
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import native_jukebox_verify as njv  # noqa: E402

DB_PATH = njv.DB_PATH
ROOT = Path(__file__).resolve().parents[1]
GUEST_SCRIPT = ROOT / "emulator-rt/guest/stock-overlay/jukebox-export.sh"
GUEST_UNIT = (ROOT / "emulator-rt/guest/stock-overlay/run/systemd/system/"
                    "nac-jukebox-export.service")


def make_db(tables=None, rows=0, extra_sql=()):
    """Bytes of a real SQLite DB: {'tracks': ['id', 'title', 'class', ...]}."""
    tables = tables if tables is not None else {"tracks": ["id", "title"]}
    handle = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
    handle.close()
    try:
        conn = sqlite3.connect(handle.name)
        try:
            # Force a real SQLite header even for a table-less fixture: sqlite
            # writes nothing for an untouched DB, and an empty file is not a DB.
            conn.execute("CREATE TABLE _nac_fixture (x)")
            conn.execute("DROP TABLE _nac_fixture")
            for table, columns in tables.items():
                conn.execute('CREATE TABLE "%s" (%s)' % (
                    table, ", ".join('"%s"' % c for c in columns)))
                for index in range(rows):
                    values = []
                    for column in columns:
                        if column.lower() == "class":
                            values.append(0x100)
                        elif column.lower() == "id":
                            values.append(index + 1)
                        else:
                            values.append("fixture-%s-%d" % (table, index + 1))
                    conn.execute('INSERT INTO "%s" VALUES (%s)' % (
                        table, ", ".join("?" * len(values))), values)
            for statement in extra_sql:
                conn.execute(statement)
            conn.commit()
        finally:
            conn.close()
        return Path(handle.name).read_bytes()
    finally:
        os.unlink(handle.name)


def quiescent(path=DB_PATH, digest=None, reason="writer_exited", pid="2650"):
    line = "%s path=%s reason=%s pid=%s" % (njv.QUIESCENT, path, reason, pid)
    if digest:
        line += " observed_sha256=%s" % digest
    return line


def console(data, *, quiescence=None, prefix="", footer=None, extra=()):
    parts = ["NAC_MMS_INDEX_START pid=2650 alias=jukebox-player bin=/usr/bin/media-player"]
    if quiescence is None:
        quiescence = [quiescent(digest=hashlib.sha256(data).hexdigest())]
    parts.extend(quiescence)
    frame = njv.encode_frame(data, path=DB_PATH)
    if footer is not None:
        frame = frame.rsplit("\n", 1)[0] + "\n" + footer
    parts.extend((prefix + line) if line else line
                 for line in frame.split("\n"))
    parts.extend(extra)
    return "\r\n".join(parts) + "\r\n"


class FrameRoundTrip(unittest.TestCase):
    def test_encode_extract_round_trip(self):
        data = make_db(rows=3)
        frame = njv.extract_frame(njv.encode_frame(data))
        self.assertEqual(frame["data"], data)
        self.assertEqual(frame["bytes"], len(data))
        self.assertEqual(frame["sha256"], hashlib.sha256(data).hexdigest())
        self.assertEqual(frame["declared_sha256"], frame["sha256"])
        self.assertEqual(frame["clear_sha256"],
                         hashlib.sha256(base64.b64encode(data)).hexdigest())
        self.assertEqual(frame["path"], DB_PATH)
        self.assertGreater(frame["body_lines"], 1)

    def test_console_prefixes_and_second_field_are_tolerated(self):
        data = make_db(rows=1)
        text = console(data, prefix="[   12.345678] ")
        report = njv.verify(text=text)
        self.assertEqual(report["frame"]["sha256"], hashlib.sha256(data).hexdigest())
        self.assertEqual(report["verdict"], "PASS")

    def test_no_padding_base64_body_is_accepted(self):
        # A guest `base64` variant without trailing '=' padding must still
        # decode: 35 bytes -> 48 chars needing one pad character.
        data = b"SQLite format 3\x00" + b"x" * 19
        self.assertEqual(len(data) % 3, 2)
        body = base64.b64encode(data).decode().rstrip("=")
        text = "\n".join([
            "NAC_JUKEBOX_DB_BEGIN path=%s bytes=%d sha256=%s" % (
                DB_PATH, len(data), hashlib.sha256(data).hexdigest()),
            body,
            "NAC_JUKEBOX_DB_END path=%s bytes=%d sha256=%s" % (
                DB_PATH, len(data), hashlib.sha256(data).hexdigest()),
        ])
        frame = njv.extract_frame(text)
        self.assertEqual(frame["data"], data)


class PassPath(unittest.TestCase):
    def test_valid_db_with_tracks_passes(self):
        data = make_db(rows=3)
        report = njv.verify(text=console(data))
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertEqual(report["db"]["track_rows"], 3)
        self.assertTrue(report["checks"]["integrity_ok"])
        self.assertTrue(report["checks"]["quiescence_proven"])
        self.assertTrue(report["checks"]["rows_ok"])
        self.assertIn("3 track row(s)", report["claim"])
        self.assertIn(hashlib.sha256(data).hexdigest(), report["claim"])
        self.assertEqual([t["table"] for t in report["db"]["tables"]], ["tracks"])
        self.assertFalse(report["vehicle_tested"])
        self.assertFalse(report["installable"])

    def test_alternate_track_table_names_and_min_rows(self):
        for name in ("Track", "songs", "nmh_tracks", "items"):
            with self.subTest(table=name):
                data = make_db(tables={name: ["id", "title"]}, rows=2)
                report = njv.verify(text=console(data), min_rows=2)
                self.assertEqual(report["verdict"], "PASS", report["reasons"])

    def test_shipped_schema_counts_each_track_once(self):
        # Shape of the real mock-contract fixture: every track row is repeated
        # in basic_track_data / audio_data / clean_audio_data. The track count
        # must be 7, not 21, and basic_track_data carries the class column.
        tables = {
            "basic_track_data": ["track_id", "filename", "directory_id",
                                 "class", "flags"],
            "audio_data": ["track_id", "title", "track_number"],
            "clean_audio_data": ["track_id", "title", "track_number"],
            "artists": ["artist_id", "artist"],
        }
        data = make_db(tables=tables, rows=7)
        report = njv.verify(text=console(data), min_rows=7)
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertEqual(report["db"]["track_rows"], 7)
        self.assertEqual(report["db"]["track_rows_all_tables"], 21)
        self.assertEqual(report["db"]["canonical_table"], "basic_track_data")
        self.assertEqual(report["db"]["class_values"], [0x100])

    def test_class_column_counts_audio_tracks_only(self):
        tables = {
            "basic_track_data": ["track_id", "filename", "class"],
        }
        handle_bytes = make_db(tables=tables, rows=3)
        # make_db writes class=0x100; append two non-audio rows the guest
        # helper would exclude from NAC_MMS_INDEX_ROWS.
        handle = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        handle.write(handle_bytes)
        handle.close()
        try:
            conn = sqlite3.connect(handle.name)
            try:
                conn.execute(
                    'INSERT INTO basic_track_data VALUES (4, "video.mp4", 512)')
                conn.execute(
                    'INSERT INTO basic_track_data VALUES (5, "other.bin", 1)')
                conn.commit()
            finally:
                conn.close()
            data = Path(handle.name).read_bytes()
        finally:
            os.unlink(handle.name)
        text = console(data, extra=[njv.INDEX_ROWS +
                                    " rows=3 class=0x100 source=db path=" + DB_PATH])
        report = njv.verify(text=text, min_rows=3)
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertEqual(report["db"]["track_rows"], 3)
        self.assertEqual(report["db"]["tables"][0]["rows"], 5)
        self.assertTrue(report["checks"]["guest_rows_agree"])

    def test_min_rows_is_enforced(self):
        data = make_db(rows=2)
        report = njv.verify(text=console(data), min_rows=3)
        self.assertEqual(report["verdict"], "INCONCLUSIVE")
        self.assertFalse(report["checks"]["rows_ok"])
        self.assertTrue(any("need >= 3" in reason for reason in report["reasons"]))

    def test_table_with_title_column_counts_even_with_odd_name(self):
        data = make_db(tables={"Library": ["id", "uri", "title"]}, rows=4)
        report = njv.verify(text=console(data))
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertEqual(report["db"]["track_rows"], 4)

    def test_guest_row_claim_agreeing_with_host_passes(self):
        data = make_db(rows=3)
        text = console(data, extra=[njv.INDEX_ROWS +
                                    " rows=3 class=0x100 source=db path=" + DB_PATH])
        report = njv.verify(text=text)
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertTrue(report["checks"]["guest_rows_agree"])
        self.assertEqual(report["guest_row_claims"][0]["rows"], 3)

    def test_rows_no_data_is_not_a_claim(self):
        # The real console marker from a no-sqlite3 image: nothing to compare.
        data = make_db(rows=3)
        text = console(data, extra=[njv.INDEX_ROWS +
                                    " rows=no-data class=0x100 source=no-sqlite3"
                                    " bytes=%d path=%s" % (len(data), DB_PATH)])
        report = njv.verify(text=text)
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertEqual(report["guest_row_claims"], [])
        self.assertIsNone(report["checks"]["guest_rows_agree"])


class FailPath(unittest.TestCase):
    def test_missing_markers_is_inconclusive_not_fail(self):
        report = njv.verify(text="NAC_MMS_INDEX_START pid=1\nnothing here\n")
        self.assertEqual(report["verdict"], "INCONCLUSIVE")
        self.assertEqual(report["frame_error"]["reason"], "no_frame")
        self.assertIsNone(report["claim"])
        self.assertIsNone(report["db"])

    def test_refusal_marker_is_reported_and_never_a_frame(self):
        text = ("NAC_MEDIA_DB_EXPORT_REFUSED name=jukebox.db reason=writer_alive"
                " pid=2650\n")
        report = njv.verify(text=text)
        self.assertEqual(report["verdict"], "INCONCLUSIVE")
        self.assertEqual(report["export_refused"]["reason"], "writer_alive")
        self.assertTrue(any("half-write guard" in r for r in report["reasons"]))

    def test_truncated_base64_fails(self):
        data = make_db(rows=3)
        lines = njv.encode_frame(data).split("\n")
        truncated = "\n".join(lines[:-1])  # drop END
        report = njv.verify(text=truncated)
        self.assertEqual(report["verdict"], "FAIL")
        self.assertEqual(report["frame_error"]["reason"], "unterminated_frame")

    def test_chopped_body_line_fails(self):
        data = make_db(rows=3)
        lines = njv.encode_frame(data).split("\n")
        self.assertGreater(len(lines), 3)
        del lines[2]  # lose one line of base64, keep both markers
        report = njv.verify(text="\n".join(lines))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertIn(report["frame_error"]["reason"],
                      ("bad_base64", "bytes_mismatch"))

    def test_corrupt_base64_character_fails(self):
        data = make_db(rows=1)
        lines = njv.encode_frame(data).split("\n")
        lines[1] = "*" + lines[1][1:]
        report = njv.verify(text="\n".join(lines))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertEqual(report["frame_error"]["reason"], "bad_base64")

    def test_non_ascii_body_byte_fails_cleanly(self):
        # The console is read with errors='replace', so a truncated UART byte
        # arrives as U+FFFD: that is corrupt body evidence and must be a
        # reasoned FAIL, not an uncaught UnicodeEncodeError.
        data = make_db(rows=1)
        lines = njv.encode_frame(data).split("\n")
        lines[1] = lines[1] + "\ufffd"
        report = njv.verify(text="\n".join(lines))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertEqual(report["frame_error"]["reason"], "bad_base64")
        self.assertIn("ASCII base64", report["frame_error"]["detail"])

    def test_sha_mismatch_fails(self):
        data = make_db(rows=1)
        digest = hashlib.sha256(data).hexdigest()
        text = njv.encode_frame(data).replace(digest, "0" * 64)
        report = njv.verify(text=text)
        self.assertEqual(report["verdict"], "FAIL")
        self.assertEqual(report["frame_error"]["reason"], "sha_mismatch")

    def test_bytes_mismatch_between_headers_fails(self):
        data = make_db(rows=1)
        digest = hashlib.sha256(data).hexdigest()
        text = njv.encode_frame(data).rstrip("\n")
        last = text.rsplit("\n", 1)[1]
        text = text.rsplit("\n", 1)[0] + "\n" + last.replace(
            "bytes=%d" % len(data), "bytes=%d" % (len(data) - 1))
        report = njv.verify(text=text)
        self.assertEqual(report["verdict"], "FAIL")
        self.assertEqual(report["frame_error"]["reason"], "bytes_mismatch")

    def test_path_mismatch_fails(self):
        data = make_db(rows=1)
        text = njv.encode_frame(data).rstrip("\n")
        text = text.rsplit("\n", 1)[0] + "\n" + text.rsplit("\n", 1)[1].replace(
            DB_PATH, "/var/lib/mms/other.db")
        report = njv.verify(text=text)
        self.assertEqual(report["verdict"], "FAIL")
        self.assertEqual(report["frame_error"]["reason"], "path_mismatch")

    def test_duplicate_frames_fail(self):
        data = make_db(rows=1)
        report = njv.verify(text=njv.encode_frame(data) + "\n" +
                                 njv.encode_frame(data) + "\n")
        self.assertEqual(report["verdict"], "FAIL")
        self.assertEqual(report["frame_error"]["reason"], "duplicate_frame")

    def test_end_without_begin_fails(self):
        report = njv.verify(text=njv.encode_frame(b"x").split("\n")[-1] + "\n")
        self.assertEqual(report["verdict"], "FAIL")
        self.assertEqual(report["frame_error"]["reason"], "end_without_begin")

    def test_header_missing_field_fails(self):
        data = make_db(rows=1)
        text = njv.encode_frame(data).replace(" path=%s" % DB_PATH, "")
        report = njv.verify(text=text)
        self.assertEqual(report["verdict"], "FAIL")
        self.assertEqual(report["frame_error"]["reason"], "malformed_header")

    def test_guest_row_claim_contradicted_by_host_fails(self):
        data = make_db(rows=3)
        text = console(data, extra=[njv.INDEX_ROWS + " rows=7 source=db path=" + DB_PATH])
        report = njv.verify(text=text)
        self.assertEqual(report["verdict"], "FAIL")
        self.assertFalse(report["checks"]["guest_rows_agree"])
        self.assertTrue(any("disagree" in r for r in report["reasons"]))

    def test_quiescence_digest_drift_fails(self):
        data = make_db(rows=3)
        text = console(data, quiescence=[quiescent(digest="ab" * 32)])
        report = njv.verify(text=text)
        self.assertEqual(report["verdict"], "FAIL")
        self.assertTrue(report["quiescence"]["drifted"])
        self.assertIn("changed between observation and export", report["reasons"][0])

    def test_non_sqlite_payload_fails(self):
        report = njv.verify(text=njv.encode_frame(b"not a database at all"))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertFalse(report["checks"]["db_opens"])
        self.assertIn("not a SQLite 3 database", report["db"]["error"])

    def test_corrupt_sqlite_body_fails(self):
        # A real DB with its page-1 b-tree bytes smashed: sqlite3 either refuses
        # it or integrity_check reports corruption. Both are FAIL, never rows.
        data = bytearray(make_db(rows=3))
        data[100:200] = b"\xa5" * 100
        report = njv.verify(text=njv.encode_frame(bytes(data)))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertFalse(report["checks"]["integrity_ok"])
        self.assertIsNone(report["db"]["track_rows"])
        self.assertIsNotNone(report["db"]["error"])


class InconclusivePath(unittest.TestCase):
    def test_empty_valid_db_is_inconclusive(self):
        data = make_db(rows=0)
        report = njv.verify(text=console(data))
        self.assertEqual(report["verdict"], "INCONCLUSIVE")
        self.assertEqual(report["db"]["track_rows"], 0)
        self.assertTrue(report["checks"]["integrity_ok"])
        self.assertFalse(report["checks"]["rows_ok"])
        self.assertIsNone(report["claim"])

    def test_db_without_any_table_is_inconclusive(self):
        data = make_db(tables={})
        report = njv.verify(text=console(data))
        self.assertEqual(report["verdict"], "INCONCLUSIVE")
        self.assertEqual(report["db"]["tables"], [])
        self.assertIsNone(report["db"]["track_rows"])
        self.assertTrue(any("no track-like table" in r for r in report["reasons"]))

    def test_non_track_table_is_inconclusive(self):
        data = make_db(tables={"settings": ["key", "value"]}, rows=2)
        report = njv.verify(text=console(data))
        self.assertEqual(report["verdict"], "INCONCLUSIVE")
        self.assertIsNone(report["db"]["track_rows"])
        self.assertEqual([t["table"] for t in report["db"]["tables"]], ["settings"])

    def test_missing_quiescence_observer_is_inconclusive(self):
        data = make_db(rows=3)
        report = njv.verify(text=console(data, quiescence=[]))
        self.assertEqual(report["verdict"], "INCONCLUSIVE")
        self.assertFalse(report["checks"]["quiescence_proven"])
        self.assertIn("blocked at the quiescence boundary", report["reasons"][-1])

    def test_writer_alive_is_not_quiescent(self):
        data = make_db(rows=3)
        text = console(data, quiescence=[
            quiescent(digest=hashlib.sha256(data).hexdigest(),
                      reason="writer_alive")])
        report = njv.verify(text=text)
        self.assertEqual(report["verdict"], "INCONCLUSIVE")
        self.assertFalse(report["quiescence"]["quiescent"])

    def test_quiescence_for_another_path_is_inconclusive(self):
        data = make_db(rows=3)
        text = console(data, quiescence=[quiescent(path="/var/lib/mms/other.db",
                                                   digest=hashlib.sha256(data).hexdigest())])
        report = njv.verify(text=text)
        self.assertEqual(report["verdict"], "INCONCLUSIVE")
        self.assertTrue(any("not for the exported path" in r
                            for r in report["reasons"]))

    def test_timeout_reason_is_not_quiescent(self):
        data = make_db(rows=3)
        text = console(data, quiescence=[quiescent(reason="timeout")])
        report = njv.verify(text=text)
        self.assertEqual(report["verdict"], "INCONCLUSIVE")
        self.assertFalse(report["checks"]["quiescence_proven"])

    def test_stable_reason_is_quiescent(self):
        data = make_db(rows=3)
        digest = hashlib.sha256(data).hexdigest()
        text = console(data, quiescence=[
            quiescent(digest=digest, reason="stable")])
        report = njv.verify(text=text)
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertTrue(report["checks"]["quiescence_proven"])


class QuiescenceHelper(unittest.TestCase):
    def test_parse_and_check_without_frame(self):
        parsed = njv.parse_quiescence(quiescent(digest="cd" * 32) + "\n")
        self.assertTrue(parsed["quiescent"])
        checked = njv.check_quiescence(parsed, None)
        self.assertTrue(checked["proven"])
        self.assertIn("no export frame to bind it to", checked["reason"])

    def test_unknown_reason_is_not_good(self):
        parsed = njv.parse_quiescence(quiescent(reason="unknown") + "\n")
        self.assertFalse(parsed["quiescent"])

    def test_observed_digest_matching_frame_is_proven(self):
        data = make_db(rows=1)
        digest = hashlib.sha256(data).hexdigest()
        frame = njv.extract_frame(njv.encode_frame(data))
        checked = njv.check_quiescence(
            njv.parse_quiescence(quiescent(digest=digest)), frame)
        self.assertTrue(checked["proven"])
        self.assertFalse(checked["drifted"])

    def test_stable_reason_matching_frame_is_proven(self):
        data = make_db(rows=1)
        digest = hashlib.sha256(data).hexdigest()
        frame = njv.extract_frame(njv.encode_frame(data))
        checked = njv.check_quiescence(
            njv.parse_quiescence(quiescent(digest=digest, reason="stable")),
            frame)
        self.assertTrue(checked["proven"])
        self.assertFalse(checked["drifted"])

    def test_observed_byte_count_drift_fails(self):
        data = make_db(rows=1)
        digest = hashlib.sha256(data).hexdigest()
        frame = njv.extract_frame(njv.encode_frame(data))
        line = quiescent(digest=digest) + " observed_bytes=%d" % (len(data) + 1)
        checked = njv.check_quiescence(njv.parse_quiescence(line), frame)
        self.assertTrue(checked["drifted"])
        self.assertFalse(checked["proven"])


class GuestRecipe(unittest.TestCase):
    def test_recipe_is_valid_shell(self):
        import subprocess
        script = njv.guest_export_script()
        check = subprocess.run(["sh", "-n"], input=script, text=True)
        self.assertEqual(check.returncode, 0)
        for marker in (njv.BEGIN, njv.END, njv.QUIESCENT):
            self.assertIn(marker, script)

    def test_recipe_emits_a_frame_the_tool_accepts(self):
        # The documented guest snippet really runs: sha256sum/wc/base64 exist on
        # any POSIX host, `pidof media-player` matches nothing. This pins the
        # *format* the guest must print against the parser, end to end.
        import subprocess
        data = make_db(rows=3)
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "jukebox.db"
            db.write_bytes(data)
            script = njv.guest_export_script(str(db))
            run = subprocess.run(["sh", "-c", script], text=True,
                                 capture_output=True)
            self.assertEqual(run.returncode, 0, run.stderr)
        report = njv.verify(text=run.stdout)
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertEqual(report["db"]["track_rows"], 3)
        self.assertEqual(report["db"]["sha256"], hashlib.sha256(data).hexdigest())


class DirectFileMode(unittest.TestCase):
    def test_direct_db_passes_without_console(self):
        data = make_db(rows=3)
        report = njv.verify(data=data, source="jukebox.db")
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertIsNone(report["frame"])
        self.assertIsNone(report["checks"]["quiescence_proven"])
        self.assertIn("PARTIAL, not a browse claim", report["claim"])
        self.assertTrue(any("quiescence: NOT observed" in reason
                            for reason in report["reasons"]))

    def test_console_and_matching_file_pass(self):
        data = make_db(rows=3)
        report = njv.verify(text=console(data), data=data)
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertTrue(report["checks"]["console_matches_file"])

    def test_console_and_different_file_fail(self):
        report = njv.verify(text=console(make_db(rows=3)), data=make_db(rows=1))
        self.assertEqual(report["verdict"], "FAIL")
        self.assertFalse(report["checks"]["console_matches_file"])


class Cli(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def run_cli(self, *argv):
        out = io.StringIO()
        with redirect_stdout(out):
            code = njv.main(list(argv))
        return code, out.getvalue()

    def test_json_pass_and_dump(self):
        data = make_db(rows=3)
        log = self.dir / "console.log"
        log.write_text(console(data))
        dump = self.dir / "jukebox.db"
        code, out = self.run_cli("--console", str(log), "--json",
                                 "--dump-db", str(dump))
        self.assertEqual(code, 0)
        report = json.loads(out)
        self.assertEqual(report["verdict"], "PASS")
        self.assertEqual(dump.read_bytes(), data)

    def test_json_inconclusive_exit(self):
        log = self.dir / "console.log"
        log.write_text("NAC_MMS_INDEX_START pid=1\n")
        code, out = self.run_cli("--console", str(log), "--json")
        self.assertEqual(code, 2)
        self.assertEqual(json.loads(out)["verdict"], "INCONCLUSIVE")

    def test_json_fail_exit(self):
        log = self.dir / "console.log"
        log.write_text(njv.encode_frame(make_db(rows=1)).replace("sha256=", "sha256=0"))
        code, out = self.run_cli("--console", str(log), "--json")
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(out)["verdict"], "FAIL")

    def test_dump_refused_without_verified_frame(self):
        log = self.dir / "console.log"
        log.write_text("nothing\n")
        dump = self.dir / "jukebox.db"
        err = io.StringIO()
        with redirect_stdout(io.StringIO()), redirect_stderr(err):
            code = njv.main(["--console", str(log), "--dump-db", str(dump)])
        self.assertEqual(code, 2)
        self.assertFalse(dump.exists())
        self.assertIn("refusing to dump", err.getvalue())

    def test_missing_input_file_exits_3(self):
        with redirect_stderr(io.StringIO()):
            code, _out = self.run_cli("--console", str(self.dir / "nope.log"))
        self.assertEqual(code, 3)

    def test_text_output_names_verdict_and_rows(self):
        data = make_db(rows=3)
        log = self.dir / "console.log"
        log.write_text(console(data))
        code, out = self.run_cli("--console", str(log))
        self.assertEqual(code, 0)
        self.assertIn("verdict=PASS", out)
        self.assertIn("rows=3", out)

    def test_real_committed_console_is_inconclusive(self):
        # The Dec 9 stock-writer console: writer alive, no frame. The tool must
        # answer "blocked", not invent rows.
        log = (Path(__file__).resolve().parents[1] / "evidence" /
               "wave5-stockwriter-r2b-2026-12-09" / "console-final-end.log")
        if not log.is_file():
            self.skipTest("committed console log unavailable")
        code, out = self.run_cli("--console", str(log), "--json")
        self.assertEqual(code, 2)
        report = json.loads(out)
        self.assertEqual(report["verdict"], "INCONCLUSIVE")
        self.assertEqual(report["frame_error"]["reason"], "no_frame")
        self.assertEqual(report["export_refused"]["reason"], "writer_alive")
        self.assertIsNone(report["db"])


class GuestExportScript(unittest.TestCase):
    """Run the real guest helper (`stock-overlay/jukebox-export.sh`) and feed its
    console output to this tool.

    This is the pairing test the host verifier was missing: the format section
    of `native_jukebox_verify.py` is a contract with a script that lives in the
    image, so the script itself is executed here (host dash, synthetic DB in a
    temp dir) and its stdout must be a frame that verifies to PASS. Nothing is
    faked: the quiescence digest, the base64 body and the declared sha256 all
    come from the script.

    Writer detection is pointed at a fixture `proc` tree (the script's
    NAC_JUKEBOX_PROC_ROOT seam, the same shape as NAC_NATIVE_ASOUND_ROOT in
    nac-native-audio.sh) so a host with thousands of fds does not make one
    scan take seconds; one test runs against the real /proc as well.
    """

    MARKER = Path("/run/nac-full/with-jukebox-export")
    HOLDER_PID = 4242

    def setUp(self):
        if self.MARKER.exists():
            self.skipTest("host carries the guest opt-in marker %s" % self.MARKER)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.proc = self.dir / "proc"
        (self.proc / str(self.HOLDER_PID)).mkdir(parents=True)
        (self.proc / str(self.HOLDER_PID) / "comm").write_text("init\n")

    def run_guest(self, db_path, proc=None, **env_extra):
        env = {key: value for key, value in os.environ.items()
               if not key.startswith("NAC_")}
        env["NAC_JUKEBOX_DB_PATH"] = str(db_path)
        env["NAC_JUKEBOX_PROC_ROOT"] = str(self.proc if proc is None else proc)
        env["NAC_JUKEBOX_EXPORT_WAIT"] = "2"
        env["NAC_JUKEBOX_EXPORT_SETTLE"] = "1"
        env.update(env_extra)
        return subprocess.run(["sh", str(GUEST_SCRIPT)], env=env, text=True,
                              capture_output=True, timeout=120)

    def hold_fd(self, db, pid=None, name="7"):
        fd_dir = self.proc / str(pid or self.HOLDER_PID) / "fd"
        fd_dir.mkdir(parents=True, exist_ok=True)
        (fd_dir / name).symlink_to(db)

    def test_real_script_emits_a_frame_the_tool_verifies(self):
        db = self.dir / "jukebox.db"
        data = make_db(tables={"basic_track_data": ["track_id", "filename",
                                                   "class"],
                               "audio_data": ["track_id", "title"]},
                       rows=4)
        db.write_bytes(data)
        run = self.run_guest(db, NAC_NATIVE_JUKEBOX_EXPORT="1")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(run.stderr, "")
        self.assertIn(njv.QUIESCENT + " ", run.stdout)
        self.assertIn("reason=writer_exited", run.stdout)
        self.assertIn(njv.BEGIN + " ", run.stdout)
        self.assertIn(njv.END + " ", run.stdout)
        # The observer's sample and the frame must be the same bytes: the tool
        # would call a mismatch drift and FAIL the run.
        report = njv.verify(text=run.stdout, data=db.read_bytes())
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertEqual(report["db"]["track_rows"], 4)
        self.assertEqual(report["db"]["sha256"], hashlib.sha256(data).hexdigest())
        self.assertTrue(report["checks"]["quiescence_proven"])
        self.assertFalse(report["quiescence"]["drifted"])
        self.assertTrue(report["checks"]["console_matches_file"])
        self.assertIn("was quiescent first", report["claim"])

    def test_ram_copy_is_removed_and_the_db_is_never_written(self):
        db = self.dir / "jukebox.db"
        data = make_db(rows=2)
        db.write_bytes(data)
        before = sorted(Path("/tmp").glob("nac-jukebox-export.*"))
        run = self.run_guest(db, NAC_NATIVE_JUKEBOX_EXPORT="1")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(sorted(Path("/tmp").glob("nac-jukebox-export.*")), before)
        self.assertEqual(db.read_bytes(), data)

    def test_settle_zero_still_terminates_and_verifies(self):
        # NAC_JUKEBOX_EXPORT_SETTLE=0 would leave the stability loop without a
        # sleep *and* without progress; the script clamps it to 1 s.
        db = self.dir / "jukebox.db"
        db.write_bytes(make_db(rows=1))
        run = self.run_guest(db, NAC_NATIVE_JUKEBOX_EXPORT="1",
                             NAC_JUKEBOX_EXPORT_SETTLE="0")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(njv.verify(text=run.stdout)["verdict"], "PASS")

    def test_missing_db_is_inconclusive_not_a_frame(self):
        missing = self.dir / "not-there.db"
        run = self.run_guest(missing, NAC_NATIVE_JUKEBOX_EXPORT="1",
                             NAC_JUKEBOX_EXPORT_WAIT="1")
        self.assertEqual(run.returncode, 1)
        self.assertNotIn(njv.BEGIN, run.stdout)
        self.assertIn("reason=db_missing", run.stdout)
        self.assertIn(njv.QUIESCENT + " ", run.stdout)
        self.assertIn("reason=timeout", run.stdout)
        report = njv.verify(text=run.stdout)
        self.assertEqual(report["verdict"], "INCONCLUSIVE")
        self.assertEqual(report["frame_error"]["reason"], "no_frame")
        self.assertFalse(report["quiescence"]["quiescent"])

    def test_held_idle_fd_does_not_block_a_stable_export(self):
        # Stock mms keeps /var/lib/mms/jukebox.db open after indexing. An idle
        # holder is reported, but a stable digest with no sidecar is quiescent.
        db = self.dir / "jukebox.db"
        data = make_db(rows=3)
        db.write_bytes(data)
        self.hold_fd(db)
        run = self.run_guest(db, NAC_NATIVE_JUKEBOX_EXPORT="1",
                             NAC_JUKEBOX_EXPORT_WAIT="4")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn(njv.BEGIN, run.stdout)
        self.assertIn("reason=stable", run.stdout)
        self.assertIn("pid=%d" % self.HOLDER_PID, run.stdout)
        self.assertIn("writer_alive=1", run.stdout)
        report = njv.verify(text=run.stdout, data=data)
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertTrue(report["checks"]["quiescence_proven"])

    def test_trailing_slash_proc_root_still_sees_the_holder(self):
        # The pid is a prefix removal against "$proc"/; an unnormalized '//'
        # used to leave an empty pid and hide a live holder.
        db = self.dir / "jukebox.db"
        db.write_bytes(make_db(rows=3))
        self.hold_fd(db)
        run = self.run_guest(db, proc=str(self.proc) + "/",
                             NAC_NATIVE_JUKEBOX_EXPORT="1",
                             NAC_JUKEBOX_EXPORT_WAIT="4")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("pid=%d" % self.HOLDER_PID, run.stdout)
        self.assertIn("reason=stable", run.stdout)

    def test_journal_sidecar_blocks_the_export(self):
        db = self.dir / "jukebox.db"
        db.write_bytes(make_db(rows=3))
        sidecar = Path(str(db) + "-journal")
        sidecar.write_bytes(b"")
        self.hold_fd(sidecar)
        run = self.run_guest(db, NAC_NATIVE_JUKEBOX_EXPORT="1",
                             NAC_JUKEBOX_EXPORT_WAIT="1")
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertNotIn(njv.BEGIN, run.stdout)
        self.assertIn("reason=timeout", run.stdout)
        self.assertIn("state=sidecar", run.stdout)

    def test_comm_named_media_player_is_resident_not_a_write_lock(self):
        # The shipped indexer stays resident after the rows land. A stable DB
        # with no sidecar is exportable; the host tool accepts reason=stable.
        db = self.dir / "jukebox.db"
        data = make_db(rows=2)
        db.write_bytes(data)
        holder = self.proc / "9001"
        holder.mkdir()
        (holder / "comm").write_text("media-player\n")
        run = self.run_guest(db, NAC_NATIVE_JUKEBOX_EXPORT="1",
                             NAC_JUKEBOX_EXPORT_WAIT="4")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("reason=stable", run.stdout)
        self.assertIn("resident_pid=9001", run.stdout)
        self.assertIn(njv.BEGIN, run.stdout)
        report = njv.verify(text=run.stdout, data=data)
        self.assertEqual(report["verdict"], "PASS", report["reasons"])

    def test_real_proc_sidecar_still_blocks_the_export(self):
        # One run against the real /proc: a rollback journal is the half-write
        # guard, independent of whether this process holds the DB open.
        if not Path("/proc").is_dir():
            self.skipTest("this host has no /proc tree (non-Linux)")
        db = self.dir / "jukebox.db"
        db.write_bytes(make_db(rows=1))
        Path(str(db) + "-journal").write_bytes(b"journal")
        with open(db, "rb"):
            run = self.run_guest(db, proc="/proc", NAC_NATIVE_JUKEBOX_EXPORT="1",
                                 NAC_JUKEBOX_EXPORT_WAIT="1")
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertNotIn(njv.BEGIN, run.stdout)
        self.assertIn("reason=timeout", run.stdout)

    def test_opt_in_is_required(self):
        db = self.dir / "jukebox.db"
        data = make_db(rows=3)
        db.write_bytes(data)
        run = self.run_guest(db)  # no NAC_NATIVE_JUKEBOX_EXPORT
        self.assertEqual(run.returncode, 0)
        self.assertIn("state=disabled", run.stdout)
        for marker in (njv.BEGIN, njv.END, njv.QUIESCENT):
            self.assertNotIn(marker, run.stdout)
        self.assertEqual(db.read_bytes(), data)
        report = njv.verify(text=run.stdout)
        self.assertEqual(report["verdict"], "INCONCLUSIVE")

    def test_unreadable_db_does_not_emit_a_frame(self):
        db = self.dir / "jukebox.db"
        db.mkdir()  # a directory passes -s but cannot be hashed or copied
        run = self.run_guest(db, NAC_NATIVE_JUKEBOX_EXPORT="1",
                             NAC_JUKEBOX_EXPORT_WAIT="1")
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertNotIn(njv.BEGIN, run.stdout)
        self.assertIn(njv.QUIESCENT + " ", run.stdout)

    def test_oversize_db_is_refused_before_begin(self):
        # The bound exists so a runaway file cannot flood the UART with base64.
        # The guard must fire *before* BEGIN or the frame would be unterminated.
        db = self.dir / "jukebox.db"
        db.write_bytes(make_db(rows=2))
        run = self.run_guest(db, NAC_NATIVE_JUKEBOX_EXPORT="1",
                             NAC_JUKEBOX_EXPORT_MAX_BYTES="16")
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertNotIn(njv.BEGIN, run.stdout)
        self.assertIn("state=oversize", run.stdout)
        self.assertIn("limit=16", run.stdout)
        self.assertEqual(njv.verify(text=run.stdout)["verdict"], "INCONCLUSIVE")

    def test_non_numeric_limits_fall_back_to_the_defaults(self):
        # A typo in NAC_JUKEBOX_EXPORT_MAX_BYTES must not disable the guard, and
        # a zero settle must not spin the stability loop without progress.
        db = self.dir / "jukebox.db"
        db.write_bytes(make_db(rows=1))
        run = self.run_guest(db, NAC_NATIVE_JUKEBOX_EXPORT="1",
                             NAC_JUKEBOX_EXPORT_MAX_BYTES="lots",
                             NAC_JUKEBOX_EXPORT_SETTLE="x")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("max_bytes=67108864", run.stdout)
        self.assertIn("settle=1s", run.stdout)
        self.assertEqual(njv.verify(text=run.stdout)["verdict"], "PASS")

    def test_busybox_ash_runs_the_same_script(self):
        # The guest shell is busybox ash, not dash: run the real script with the
        # same interpreter class the image has when the host carries busybox.
        busybox = shutil.which("busybox")
        if not busybox:
            self.skipTest("busybox unavailable")
        db = self.dir / "jukebox.db"
        db.write_bytes(make_db(rows=2))
        env = {key: value for key, value in os.environ.items()
               if not key.startswith("NAC_")}
        env.update({"NAC_NATIVE_JUKEBOX_EXPORT": "1",
                    "NAC_JUKEBOX_DB_PATH": str(db),
                    "NAC_JUKEBOX_PROC_ROOT": str(self.proc),
                    "NAC_JUKEBOX_EXPORT_WAIT": "4"})
        run = subprocess.run([busybox, "ash", str(GUEST_SCRIPT)], env=env,
                             text=True, capture_output=True, timeout=120)
        self.assertEqual(run.returncode, 0, run.stderr)
        report = njv.verify(text=run.stdout)
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertEqual(report["db"]["track_rows"], 2)


class GuestExportStaging(unittest.TestCase):
    """The script + unit are opt-in in the packed image, never in the default."""

    def setUp(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import stock_full_boot
        self.sfb = stock_full_boot

    def packed(self, builder):
        return {record["name"]: record["body"]
                for record in self.sfb.cpio_parse(builder.finish())}

    def test_unit_runs_the_packed_script_and_is_condition_gated(self):
        unit = self.sfb.parse_unit_text(GUEST_UNIT.read_text())
        self.assertEqual(unit["Service.ExecStart"],
                         ["/bin/sh /run/nac-full/jukebox-export.sh"])
        self.assertEqual(unit["Unit.ConditionPathExists"],
                         ["/run/nac-full/with-jukebox-export",
                          "/run/nac-full/jukebox-export.sh"])
        self.assertEqual(unit["Service.StandardOutput"], ["tty"])
        self.assertEqual(unit["Service.TTYPath"], ["/dev/console"])
        self.assertEqual(self.sfb.JUKEBOX_EXPORT_MARKER,
                         "nac-full/scripts/with-jukebox-export")
        self.assertEqual(
            self.sfb.JUKEBOX_EXPORT_SCRIPT,
            "nac-full/scripts/" + GUEST_SCRIPT.name)

    def test_default_image_carries_neither_unit_script_nor_marker(self):
        builder = self.sfb.Builder()
        builder.add_tree(self.sfb.OVERLAY / "run", "nac-full/run",
                         skip=self.sfb.overlay_unit_excludes({}))
        self.sfb.add_jukebox_export(builder, {})
        records = self.packed(builder)
        self.assertNotIn("nac-full/run/systemd/system/nac-jukebox-export.service",
                         records)
        self.assertNotIn(self.sfb.JUKEBOX_EXPORT_SCRIPT, records)
        self.assertNotIn(self.sfb.JUKEBOX_EXPORT_MARKER, records)
        self.assertNotIn(self.sfb.JUKEBOX_EXPORT_TARGET_DROPIN, records)

    def test_armed_image_packs_script_marker_unit_and_target_dropin(self):
        env = {"NAC_NATIVE_JUKEBOX_EXPORT": "1"}
        builder = self.sfb.Builder()
        builder.add_tree(self.sfb.OVERLAY / "run", "nac-full/run",
                         skip=self.sfb.overlay_unit_excludes(env))
        self.sfb.add_jukebox_export(builder, env)
        records = self.packed(builder)
        unit_name = "nac-full/run/systemd/system/nac-jukebox-export.service"
        self.assertIn(unit_name, records)
        self.assertEqual(records[self.sfb.JUKEBOX_EXPORT_MARKER], b"1\n")
        self.assertEqual(records[self.sfb.JUKEBOX_EXPORT_SCRIPT],
                         GUEST_SCRIPT.read_bytes())
        self.assertEqual(records[self.sfb.JUKEBOX_EXPORT_TARGET_DROPIN],
                         b"[Unit]\nWants=nac-jukebox-export.service\n")

    def test_packed_paths_match_where_stage_sh_puts_them(self):
        # The unit's ConditionPathExists/ExecStart name /run/nac-full/<file>,
        # and stage.sh only copies /nac-full/scripts/. into /run/nac-full/.
        # Packing the script anywhere else would leave the unit permanently
        # gated off, so the archive path, the stage.sh source and the unit's
        # runtime path are pinned to one another here.
        builder = self.sfb.Builder()
        self.sfb.add_jukebox_export(builder, {"NAC_NATIVE_JUKEBOX_EXPORT": "1"})
        records = self.packed(builder)
        staged = {self.sfb.JUKEBOX_EXPORT_SCRIPT, self.sfb.JUKEBOX_EXPORT_MARKER}
        for name in staged:
            self.assertTrue(name.startswith("nac-full/scripts/"), name)
            self.assertIn(name, records)
        stage_sh = (self.sfb.OVERLAY / "stage.sh").read_text()
        self.assertIn("/nac-full/scripts/. /run/nac-full/", stage_sh)
        unit = self.sfb.parse_unit_text(GUEST_UNIT.read_text())
        for condition in unit["Unit.ConditionPathExists"]:
            self.assertEqual(condition,
                             "/run/nac-full/" +
                             condition[len("/run/nac-full/"):])
            packed = "nac-full/scripts/" + condition[len("/run/nac-full/"):]
            self.assertIn(packed, records)
        self.assertEqual(
            unit["Service.ExecStart"],
            ["/bin/sh /run/nac-full/" + GUEST_SCRIPT.name])

    def test_unit_asks_for_the_shipped_mms_unit_but_never_requires_it(self):
        # A stock boot does not start mms.service, so the probe has to pull it
        # in with Wants= (never Requires=: a failed stock unit must not fail the
        # boot) and must not mask or replace it.
        unit = self.sfb.parse_unit_text(GUEST_UNIT.read_text())
        self.assertEqual(unit["Unit.Wants"], ["mms.service"])
        self.assertIn("mms.service", " ".join(unit["Unit.After"]))
        self.assertNotIn("Unit.Requires", unit)
        self.assertNotIn("mms.service", self.sfb.mask_list())

    def test_knob_is_strictly_zero_or_one(self):
        self.sfb.overlay_unit_excludes({})  # unset: off
        self.sfb.overlay_unit_excludes({"NAC_NATIVE_JUKEBOX_EXPORT": "0"})
        for value in ("yes", "2", "true"):
            with self.subTest(value=value):
                with self.assertRaises(SystemExit):
                    self.sfb.jukebox_export_armed(
                        {"NAC_NATIVE_JUKEBOX_EXPORT": value})


if __name__ == "__main__":
    unittest.main()
