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
import sqlite3
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import native_jukebox_verify as njv  # noqa: E402

DB_PATH = njv.DB_PATH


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


if __name__ == "__main__":
    unittest.main()
