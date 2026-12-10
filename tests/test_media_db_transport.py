#!/usr/bin/env python3
"""Offline tests for the Media guest->host DB transport (no QEMU).

Covers the three pieces of the transport:
  * tools/media_db_transport.py - the host reassembler/verifier, fail closed;
  * emulator-rt/guest/nac-media-db-export.sh - the bounded guest exporter,
    run here on the host against a real SQLite fixture with a busybox shim;
  * the opt-in launcher hook / qemu_rt3 env forwarding that make it reachable
    in an ordinary Media stock-writer run.

Nothing here boots a guest or builds the runtime.
"""
from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
sys.path.insert(0, str(TOOLS))

import media_cas_fixture as CAS  # noqa: E402
import media_db_transport as T  # noqa: E402

EXPORTER = ROOT / "emulator-rt/guest/nac-media-db-export.sh"
LAUNCHER = ROOT / "emulator-rt/guest/nac-tile-apps.sh"
QEMU_RT3 = ROOT / "tools/qemu_rt3.py"
NAME = "jukebox.db"


def make_fixture(path: Path, tracks: int = 3) -> bytes:
    CAS.build_db(str(path), tracks=tracks)
    return path.read_bytes()


def busybox_shim(dirpath: Path) -> Path:
    """A host stand-in for the guest's /bin/busybox applet calls."""
    real = shutil.which("sha256sum")
    shasum = shutil.which("shasum")
    if real:
        sha_line = 'exec sha256sum "$@"'
    elif shasum:
        sha_line = f'exec {shasum} -a 256 "$@"'
    else:  # pragma: no cover - every supported host has one
        raise unittest.SkipTest("no sha256sum/shasum on this host")
    bb = dirpath / "busybox"
    bb.write_text("#!/bin/sh\n"
                  "app=$1; shift\n"
                  'case "$app" in\n'
                  f"  sha256sum) {sha_line} ;;\n"
                  '  *) exec "$app" "$@" ;;\n'
                  "esac\n")
    bb.chmod(0o755)
    return bb


class HostDecode(unittest.TestCase):
    """The host decoder must accept one exact frame and nothing weaker."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.d = Path(cls.tmp.name)
        cls.data = make_fixture(cls.d / NAME)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def decode(self, text, **kw):
        return T.decode_text(text, **kw)

    def test_round_trip_fixture_db(self):
        got = self.decode(T._frame(self.data))
        self.assertTrue(got["ok"], got)
        self.assertEqual(got["verdict"], "db-exported")
        self.assertEqual(got["sha256"],
                         __import__("hashlib").sha256(self.data).hexdigest())
        self.assertEqual(got["data"], self.data)

    def test_missing_chunk_is_no_claim(self):
        got = self.decode(T._frame(self.data, drop=2))
        self.assertFalse(got["ok"])
        self.assertEqual(got["verdict"], "no-claim")
        self.assertEqual(got["reason"], "missing_chunk")

    def test_one_corrupt_copy_is_survived(self):
        got = self.decode(T._frame(self.data, corrupt={(2, 0)}))
        self.assertTrue(got["ok"], got)
        self.assertGreaterEqual(got["copies_rejected"], 1)

    def test_all_copies_corrupt_is_no_claim(self):
        got = self.decode(T._frame(self.data, copies=1, corrupt={(2, 0)}))
        self.assertFalse(got["ok"])
        self.assertEqual(got["reason"], "bad_chunk")

    def test_conflicting_copies_are_rejected(self):
        import base64
        import hashlib
        text = T._frame(self.data, copies=1)
        other = base64.b64encode(b"x" * 48).decode()
        osha = hashlib.sha256(other.encode()).hexdigest()[:8]
        text = text.replace("\n", f"\nSIX_MEDIA_DB seq=0000 sha={osha} data={other}\n", 1)
        got = self.decode(text)
        self.assertFalse(got["ok"])
        self.assertEqual(got["reason"], "conflicting_copies")

    def test_truncated_frame_is_no_claim(self):
        got = self.decode(T._frame(self.data, end=False))
        self.assertFalse(got["ok"])
        self.assertEqual(got["reason"], "incomplete_frame")

    def test_later_truncated_attempt_wins_the_no_claim(self):
        got = self.decode(T._frame(self.data) + T._frame(self.data, end=False))
        self.assertFalse(got["ok"])
        self.assertEqual(got["reason"], "incomplete_frame")

    def test_earlier_truncated_attempt_is_discarded(self):
        got = self.decode(T._frame(self.data, end=False) + T._frame(self.data))
        self.assertTrue(got["ok"], got)

    def test_name_is_part_of_the_contract(self):
        got = self.decode(T._frame(self.data, name="other.db"))
        self.assertFalse(got["ok"])
        self.assertEqual(got["reason"], "name_mismatch")

    def test_total_sha_mismatch_is_no_claim(self):
        got = self.decode(T._frame(self.data, total_sha="0" * 64))
        self.assertFalse(got["ok"])
        self.assertEqual(got["reason"], "sha_mismatch")

    def test_writer_done_sha_must_not_contradict(self):
        text = (T._frame(self.data) +
                "NAC_MMS_INDEX_DONE db=/var/lib/mms/jukebox.db pid=1 "
                "bytes=1 sha256=" + "0" * 64 + " secs=1\n")
        got = self.decode(text)
        self.assertFalse(got["ok"])
        self.assertEqual(got["reason"], "writer_sha_mismatch")

    def test_writer_done_sha_is_cross_checked_when_present(self):
        import hashlib
        sha = hashlib.sha256(self.data).hexdigest()
        text = (T._frame(self.data) +
                f"NAC_MMS_INDEX_DONE db=/var/lib/mms/jukebox.db pid=1 "
                f"bytes=1 sha256={sha} secs=1\n")
        got = self.decode(text)
        self.assertTrue(got["ok"], got)
        self.assertTrue(got["writer_done_matches"])

    def test_non_sqlite_payload_is_refused(self):
        got = self.decode(T._frame(b"definitely not sqlite"))
        self.assertFalse(got["ok"])
        self.assertEqual(got["reason"], "not_sqlite")

    def test_size_cap(self):
        got = self.decode(T._frame(self.data), max_bytes=16)
        self.assertFalse(got["ok"])
        self.assertEqual(got["reason"], "too_large")

    def test_guest_refusal_is_reported(self):
        got = self.decode("SIX_MEDIA_DB_REFUSED name=jukebox.db reason=hot_sidecar\n")
        self.assertFalse(got["ok"])
        self.assertEqual(got["reason"], "guest_refused")

    def test_extract_writes_the_verified_bytes(self):
        con = self.d / "console.log"
        con.write_text(T._frame(self.data))
        out = self.d / "copy.db"
        got = T.extract_console(con, out)
        self.assertTrue(got["ok"], got)
        self.assertEqual(out.read_bytes(), self.data)

    def test_extract_failure_leaves_no_output(self):
        con = self.d / "bad.log"
        con.write_text(T._frame(self.data, drop=0))
        out = self.d / "bad.db"
        got = T.extract_console(con, out)
        self.assertFalse(got["ok"])
        self.assertFalse(out.exists())

    def test_extract_refuses_a_corrupt_sqlite(self):
        bad = bytearray(self.data)
        bad[16:18] = b"\x00\x00"          # invalid page size, magic still there
        con = self.d / "corrupt.log"
        con.write_text(T._frame(bytes(bad)))
        out = self.d / "corrupt.db"
        got = T.extract_console(con, out)
        self.assertFalse(got["ok"], got)
        self.assertEqual(got["reason"], "sqlite_quick_check_failed")
        self.assertFalse(out.exists())

    def test_self_test_passes(self):
        r = subprocess.run([sys.executable, str(TOOLS / "media_db_transport.py"),
                            "--self-test"], capture_output=True, text=True,
                           timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_select_console_prefers_the_newest_end_copy(self):
        d = self.d / "sel1"
        d.mkdir()
        for name, mtime in (("console-final.log", 100),
                            ("console-final-end.log", 200),
                            ("console-guest-exit-end.log", 300)):
            p = d / name
            p.write_text(name)
            os.utime(p, (mtime, mtime))
        self.assertEqual(Path(T.select_console(d)).name,
                         "console-guest-exit-end.log")

    def test_select_console_falls_back_then_reports_none(self):
        d = self.d / "sel2"
        d.mkdir()
        p = d / "console-timeout.log"
        p.write_text("x")
        os.utime(p, (100, 100))
        self.assertEqual(Path(T.select_console(d)).name, "console-timeout.log")
        empty = self.d / "sel3"
        empty.mkdir()
        self.assertIsNone(T.select_console(empty))

    def test_cli_console_dir_round_trip(self):
        ev = self.d / "cli-ev"
        ev.mkdir()
        (ev / "console-final-end.log").write_text(T._frame(self.data))
        out = self.d / "cli-copy.db"
        r = subprocess.run(
            [sys.executable, str(TOOLS / "media_db_transport.py"),
             "--console-dir", str(ev), "--out", str(out)],
            capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(out.read_bytes(), self.data)

    def test_cli_console_dir_without_artifact_fails_closed(self):
        ev = self.d / "cli-empty"
        ev.mkdir()
        out = self.d / "cli-none.db"
        r = subprocess.run(
            [sys.executable, str(TOOLS / "media_db_transport.py"),
             "--console-dir", str(ev), "--out", str(out)],
            capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 1)
        self.assertIn("no_console_artifact", r.stdout)
        self.assertFalse(out.exists())


class ConsoleArtifact(unittest.TestCase):
    """The recipe must name the file six_tile_witness really writes."""

    def test_witness_dumps_full_console_copies_into_evidence(self):
        src = (ROOT / "tools/six_tile_witness.py").read_text()
        # dump_console is a full-file copy of the serial capture, not the
        # bounded in-memory tail, and finish() dumps before and after the
        # evidence mailbox command.
        self.assertIn(
            "shutil.copy(Path(d) / 'console.log', EV / f'console-{tag}.log')",
            src)
        self.assertIn("dump_console(tag + '-end')", src)

    def test_recipe_uses_the_real_dbus_knob_and_console_artifact(self):
        text = (ROOT / "notes/media-stockwriter-run-2026-12-07.md").read_text()
        self.assertIn("NAC_RT_DBUS_TRACE=1", text)
        self.assertNotIn("NAC_TILE_DBUS_TRACE=1", text)
        self.assertIn("--console-dir", text)
        self.assertIn("console-<tag>-end.log", text)
        self.assertNotIn("--console /tmp/nac-media-stockwriter", text)


class GuestExporter(unittest.TestCase):
    """The guest-side script, executed on the host against a real fixture."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.bb = busybox_shim(self.d)
        self.db = self.d / NAME
        self.data = make_fixture(self.db)

    def tearDown(self):
        self.tmp.cleanup()

    def run_export(self, db: Path | None = None, name: str = NAME,
                   env: dict | None = None):
        e = dict(os.environ,
                 NAC_TILE_BUSYBOX=str(self.bb),
                 NAC_TILE_MEDIA_DB_EXPORT_MAX="1048576")
        e.update(env or {})
        return subprocess.run(["sh", str(EXPORTER), str(db or self.db), name],
                              capture_output=True, text=True, timeout=180,
                              env=e)

    def test_export_round_trips_through_the_host_decoder(self):
        r = self.run_export()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        got = T.decode_text(r.stdout)
        self.assertTrue(got["ok"], got)
        self.assertEqual(got["data"], self.data)

    def test_chunk_and_copy_knobs_change_the_frame_not_the_bytes(self):
        r = self.run_export(env={"NAC_TILE_MEDIA_DB_CHUNK": "192",
                                 "NAC_TILE_MEDIA_DB_EXPORT_COPIES": "1"})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("chunk=192", r.stdout)
        self.assertIn("copies=1", r.stdout)
        got = T.decode_text(r.stdout)
        self.assertTrue(got["ok"], got)
        self.assertEqual(got["data"], self.data)

    def test_bad_transport_knobs_are_refused(self):
        r = self.run_export(env={"NAC_TILE_MEDIA_DB_CHUNK": "100"})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("reason=bad_chunk", r.stdout)
        self.assertNotIn("SIX_MEDIA_DB_BEGIN", r.stdout)

    def test_export_is_read_only_and_never_writes_six_evidence(self):
        src = EXPORTER.read_text()
        code = "\n".join(ln for ln in src.splitlines()
                         if not ln.lstrip().startswith("#"))
        self.assertNotIn("SIX_EVIDENCE", code)
        self.assertNotIn("of=", code)          # no dd output file
        self.assertNotIn("rm -", code)
        self.assertIn("SIX_MEDIA_DB_BEGIN", src)
        self.assertIn("SIX_MEDIA_DB_END", src)
        self.assertIn("sha256sum", src)
        self.assertIn("refuse symlink", src)

    def test_symlink_is_refused(self):
        real = self.d / "real"
        real.mkdir()
        (real / NAME).write_bytes(self.data)
        link_dir = self.d / "link"
        link_dir.mkdir()
        link = link_dir / NAME
        link.symlink_to(real / NAME)
        r = self.run_export(db=link)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("reason=symlink", r.stdout)
        self.assertNotIn("SIX_MEDIA_DB_BEGIN", r.stdout)

    def test_non_sqlite_is_refused(self):
        bad = self.d / "bad.db"
        bad.write_text("not a database")
        r = self.run_export(db=bad, name="bad.db")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("reason=not_sqlite", r.stdout)
        self.assertNotIn("SIX_MEDIA_DB_BEGIN", r.stdout)

    def test_hot_wal_is_refused(self):
        (self.d / (NAME + "-wal")).write_text("pending pages")
        r = self.run_export()
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("reason=hot_sidecar", r.stdout)
        self.assertNotIn("SIX_MEDIA_DB_BEGIN", r.stdout)

    def test_size_cap_is_refused(self):
        r = self.run_export(env={"NAC_TILE_MEDIA_DB_EXPORT_MAX": "8"})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("reason=too_large", r.stdout)
        self.assertNotIn("SIX_MEDIA_DB_BEGIN", r.stdout)

    def test_path_and_name_must_agree(self):
        r = self.run_export(name="other.db")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("reason=path_name_mismatch", r.stdout)
        self.assertNotIn("SIX_MEDIA_DB_BEGIN", r.stdout)


class LauncherHook(unittest.TestCase):
    """The opt-in switch, its env forwarding, and the real hook function."""

    def test_default_is_off_and_the_hook_follows_the_writer(self):
        src = LAUNCHER.read_text()
        self.assertIn('[ "${NAC_TILE_MEDIA_DB_EXPORT:-0}" = 1 ]', src)
        self.assertLess(src.index("NAC_MMS_INDEX_DONE"),
                        src.index("media_export_db \"$db\" \"$uuid.db\""))

    def test_qemu_rt3_forwards_the_transport_knobs(self):
        src = QEMU_RT3.read_text()
        for knob in ("NAC_TILE_MEDIA_DB_EXPORT",
                     "NAC_TILE_MEDIA_DB_EXPORT_MAX",
                     "NAC_TILE_MEDIA_DB_EXPORT_COPIES",
                     "NAC_TILE_MEDIA_DB_CHUNK"):
            self.assertIn(f"'{knob}'", src, knob)

    def run_hook(self, db: Path, export: str | None, call: str | None = None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        d = Path(tmp.name)
        bb = busybox_shim(d)
        script = d / "hook.sh"
        script.write_text(
            f"PATH=/usr/bin:/bin:$PATH\n"
            f"NAC_TILE_LIB_ONLY=1 NAC_TILE_NAC_DIR={ROOT / 'emulator-rt/guest'} "
            f"NAC_TILE_WORK={d / 'work'} "
            f"NAC_TILE_DIAG_ENV={d / 'absent-diag.env'} "
            f"NAC_TILE_BUSYBOX={bb}\n"
            f"export NAC_TILE_LIB_ONLY NAC_TILE_NAC_DIR NAC_TILE_WORK "
            f"NAC_TILE_DIAG_ENV NAC_TILE_BUSYBOX\n"
            + (f"NAC_TILE_MEDIA_DB_EXPORT={export}\n"
               f"export NAC_TILE_MEDIA_DB_EXPORT\n" if export is not None else "")
            + f". '{LAUNCHER}'\n"
            + (call or f"media_export_db '{db}' {NAME}") + "\n")
        return subprocess.run(["sh", str(script)], capture_output=True,
                              text=True, timeout=180)

    def test_live_writer_is_refused(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        db = Path(tmp.name) / NAME
        make_fixture(db)
        r = self.run_hook(
            db, "1",
            call="media_writer_alive() { return 0; }\n"
                 f"media_export_db '{db}' {NAME} 4242")
        self.assertIn("NAC_MEDIA_DB_EXPORT_REFUSED name=jukebox.db "
                      "reason=writer_alive pid=4242", r.stdout)
        self.assertNotIn("SIX_MEDIA_DB_BEGIN", r.stdout)

    def test_quiescent_writer_allowed_but_new_walk_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / NAME
            make_fixture(db)
            setup = (
                'mkdir -p "$work"\n'
                'media_writer_alive() { return 0; }\n'
                'echo "NAC_MMS_INDEX_WALK event=result n=9 path=/mock '
                'ok=1 rc=0 errno=0" > "$work/mms-index.log"\n'
            )
            call = f"media_export_db '{db}' {NAME} 4242"
            result = self.run_hook(db, "1", call=setup + call)
            self.assertIn("NAC_MEDIA_DB_EXPORT_QUIESCENT", result.stdout)
            self.assertIn("SIX_MEDIA_DB_END", result.stdout)
            result = self.run_hook(
                db, "1",
                call=setup + 'echo "NAC_MMS_INDEX_WALK event=open n=10" '
                     '>> "$work/mms-index.log"\n' + call)
            self.assertIn("reason=writer_alive", result.stdout)
            self.assertNotIn("SIX_MEDIA_DB_BEGIN", result.stdout)

    def test_zombie_is_not_alive(self):
        # /proc state is the answer; kill -0 succeeds on a zombie child.
        src = LAUNCHER.read_text()
        self.assertIn("^State:.*zombie", src)

    KNOBS = ("NAC_TILE_MEDIA_DB_EXPORT", "NAC_TILE_MEDIA_DB_EXPORT_MAX",
             "NAC_TILE_MEDIA_DB_EXPORT_COPIES", "NAC_TILE_MEDIA_DB_CHUNK")

    def test_knobs_ride_the_preamble_not_the_diag_file(self):
        import qemu_rt3
        vals = {k: "1" for k in self.KNOBS}
        pre, inline = qemu_rt3.split_diag_env(vals)
        self.assertEqual(pre, vals)
        self.assertEqual(inline, {})
        # nac_tile_diag_load sources its file unconditionally; these names
        # must stay out of it or a written default would overwrite the boot
        # preamble value the launcher reads.
        helper = (ROOT / "emulator-rt/guest/nac-tile-diag-env.sh").read_text()
        for knob in self.KNOBS:
            self.assertNotIn(knob, helper, knob)

    def test_pack_initrd_names_it_under_nac(self):
        src = (ROOT / "tools/prepare_rt.py").read_text()
        self.assertIn("GUEST.rglob('*')", src)
        self.assertIn("name = 'nac/' + relative", src)
        self.assertTrue(
            (ROOT / "emulator-rt/guest/nac-media-db-export.sh").is_file())

    def test_chroot_entry_copies_nac_into_the_rootfs_and_launcher_uses_it(self):
        entry = (ROOT / "emulator-rt/guest/enter-guest-rt.sh").read_text()
        self.assertIn("cp -r /nac /mnt/root/tmp/nac", entry)
        self.assertIn("chroot /mnt/root /bin/sh /tmp/nac/", entry)
        launcher = LAUNCHER.read_text()
        self.assertIn("NAC_DIR=${NAC_TILE_NAC_DIR:-/tmp/nac}", launcher)
        self.assertIn('"$NAC_DIR/nac-media-db-export.sh"', launcher)

    def test_hook_off_by_default(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        db = Path(tmp.name) / NAME
        make_fixture(db)
        r = self.run_hook(db, None)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("NAC_MEDIA_DB_EXPORT_OFF", r.stdout)
        self.assertNotIn("SIX_MEDIA_DB_BEGIN", r.stdout)

    def test_hook_exports_when_enabled(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        db = Path(tmp.name) / NAME
        data = make_fixture(db)
        r = self.run_hook(db, "1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("NAC_MEDIA_DB_EXPORT_START", r.stdout)
        self.assertIn("NAC_MEDIA_DB_EXPORT_RC name=jukebox.db rc=0", r.stdout)
        got = T.decode_text(r.stdout)
        self.assertTrue(got["ok"], got)
        self.assertEqual(got["data"], data)


if __name__ == "__main__":
    unittest.main()
