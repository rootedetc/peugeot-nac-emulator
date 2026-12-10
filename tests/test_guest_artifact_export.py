#!/usr/bin/env python3
"""Offline tests for the guest finish-artifact export (no QEMU).

Covers:
  * tools/guest_artifact_export.py - the host reassembler: present / absent /
    capped / truncated / corrupt frames, fail closed, never a fabricated file;
  * the Media DB frame (tools/media_db_transport.py) with a real SQLite copy
    and a host row count, plus the guest-side row marker;
  * the SIX_PROFILE_STUB summary counting (READY/REGISTER/NOTIFY/SKIPPED/
    PROMOTE) the g2 lanes read instead of grepping the guest log;
  * emulator-rt/guest/nac-evidence.sh - the bounded guest-side exporter, run
    here on the host through a busybox shim against real files;
  * B19 full per-tile app logs: the guest group/export block, the host
    reassembly into <evidence>/app-logs/ (4 MiB cap, tail-preserving,
    sha256-verified, absent groups recorded) and the guest-artifacts.json
    fields;
  * env forwarding of the two Media knobs the stock-writer rerun uses.

Nothing here boots a guest or builds the runtime.
"""
from __future__ import annotations

import base64
import hashlib
import json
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

import env_forwarding_audit as AUDIT  # noqa: E402
import guest_artifact_export as G  # noqa: E402
import media_cas_fixture as CAS  # noqa: E402
import media_db_transport as T  # noqa: E402

EVIDENCE = ROOT / "emulator-rt/guest/nac-evidence.sh"
LAUNCHER = ROOT / "emulator-rt/guest/nac-tile-apps.sh"
SIX = ROOT / "tools/six_tile_witness.py"
G2 = ROOT / "tools/g2_combined.py"
QEMU_RT3 = ROOT / "tools/qemu_rt3.py"
NAME = "nac-phone-mock.log"


def log_frame(data: bytes, name: str = NAME, *, file_bytes=None,
              truncated: bool = False, sha: str | None = None,
              chunk: int = 512, drop: int | None = None,
              corrupt: int | None = None, end: bool = True) -> str:
    """One guest-format log frame (mirrors nac-evidence.sh)."""
    file_bytes = len(data) if file_bytes is None else file_bytes
    digest = sha or hashlib.sha256(data).hexdigest()
    b64 = base64.b64encode(data).decode()
    chunks = [b64[i:i + chunk] for i in range(0, len(b64), chunk)]
    lines = [f"SIX_GUEST_LOG_BEGIN name={name} file_bytes={file_bytes} "
             f"export_bytes={len(data)} truncated={int(truncated)} "
             f"sha256={digest}"]
    for i, part in enumerate(chunks):
        if i == drop:
            continue
        if i == corrupt:
            part = part[:-4] + ("AAAA" if part[-4:] != "AAAA" else "BBBB")
        lines.append(f"SIX_GUEST_LOG_DATA name={name} seq={i:04d} {part}")
    if end:
        lines.append(f"SIX_GUEST_LOG_END name={name} status=ok")
    return "\n".join(lines) + "\n"


class HostLogDecode(unittest.TestCase):
    """The host decoder accepts one exact frame and nothing weaker."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ev = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def export(self, text):
        return G.export_guest_logs(text, self.ev)

    def test_present_round_trips_into_a_real_file(self):
        data = b"hello guest log\n" * 10
        man = self.export(log_frame(data))
        self.assertEqual(man[NAME]["status"], "exported")
        self.assertEqual(man[NAME]["bytes"], len(data))
        self.assertFalse(man[NAME]["truncated"])
        self.assertEqual((self.ev / "guest-logs" / NAME).read_bytes(), data)

    def test_absent_is_recorded_and_writes_nothing(self):
        man = self.export("SIX_GUEST_LOG_ABSENT name=%s path=/tmp/%s\n"
                          % (NAME, NAME))
        self.assertEqual(man[NAME]["status"], "absent")
        self.assertFalse((self.ev / "guest-logs" / NAME).exists())

    def test_no_frame_is_no_data(self):
        man = self.export("nothing relevant\n")
        self.assertEqual(man[NAME]["status"], "no-data")
        self.assertFalse((self.ev / "guest-logs" / NAME).exists())

    def test_capped_tail_is_declared_truncated(self):
        full = bytes(range(256)) * 12
        tail = full[-1000:]
        man = self.export(log_frame(tail, file_bytes=len(full), truncated=True))
        self.assertEqual(man[NAME]["status"], "exported")
        self.assertTrue(man[NAME]["truncated"])
        self.assertEqual(man[NAME]["file_bytes"], len(full))
        self.assertEqual(man[NAME]["bytes"], len(tail))
        self.assertEqual((self.ev / "guest-logs" / NAME).read_bytes(), tail)

    def test_truncated_flag_must_match_the_sizes(self):
        data = b"x" * 700
        man = self.export(log_frame(data, file_bytes=1500, truncated=False))
        self.assertEqual(man[NAME]["status"], "bad-frame")
        self.assertEqual(man[NAME]["reason"], "truncated_flag")
        self.assertFalse((self.ev / "guest-logs" / NAME).exists())

    def test_hash_mismatch_writes_nothing(self):
        man = self.export(log_frame(b"abc", sha="0" * 64))
        self.assertEqual(man[NAME]["status"], "hash-mismatch")
        self.assertFalse((self.ev / "guest-logs" / NAME).exists())

    def test_missing_chunk_writes_nothing(self):
        man = self.export(log_frame(b"y" * 2000, drop=1))
        self.assertEqual(man[NAME]["status"], "missing-chunk")
        self.assertFalse((self.ev / "guest-logs" / NAME).exists())

    def test_corrupted_chunk_writes_nothing(self):
        # A same-length corruption is valid base64, so the whole-file sha256
        # is the layer that catches it; any non-exported status is a refusal.
        man = self.export(log_frame(b"z" * 2000, corrupt=1))
        self.assertNotEqual(man[NAME]["status"], "exported")
        self.assertIn(man[NAME]["status"], ("hash-mismatch", "corrupt-chunk"))
        self.assertFalse((self.ev / "guest-logs" / NAME).exists())

    def test_incomplete_frame_writes_nothing(self):
        man = self.export(log_frame(b"q" * 600, end=False))
        self.assertEqual(man[NAME]["status"], "truncated")
        self.assertFalse((self.ev / "guest-logs" / NAME).exists())

    def test_non_ok_end_status_is_not_exported(self):
        text = log_frame(b"q" * 600).replace("status=ok", "status=error")
        man = self.export(text)
        self.assertEqual(man[NAME]["status"], "error")
        self.assertFalse((self.ev / "guest-logs" / NAME).exists())

    def test_later_truncated_attempt_wins(self):
        text = log_frame(b"a" * 600) + log_frame(b"b" * 600, end=False)
        man = self.export(text)
        self.assertEqual(man[NAME]["status"], "truncated")
        self.assertFalse((self.ev / "guest-logs" / NAME).exists())

    def test_earlier_truncated_attempt_is_discarded(self):
        text = log_frame(b"a" * 600, end=False) + log_frame(b"b" * 600)
        man = self.export(text)
        self.assertEqual(man[NAME]["status"], "exported")
        self.assertEqual((self.ev / "guest-logs" / NAME).read_bytes(), b"b" * 600)

    def test_interleaved_noise_is_ignored(self):
        noisy = []
        for i, line in enumerate(log_frame(b"n" * 900).splitlines()):
            if i % 3 == 0:
                noisy.append("[noise] unrelated HMI console line")
            noisy.append(line)
        man = self.export("\n".join(noisy) + "\n")
        self.assertEqual(man[NAME]["status"], "exported")

    def test_empty_file_is_exported_as_empty_not_absent(self):
        man = self.export(log_frame(b""))
        self.assertEqual(man[NAME]["status"], "exported")
        self.assertEqual(man[NAME]["bytes"], 0)
        self.assertEqual((self.ev / "guest-logs" / NAME).read_bytes(), b"")

    def test_export_over_the_hard_cap_is_refused(self):
        man = G.export_guest_logs(log_frame(b"x" * 32), self.ev, max_bytes=8)
        self.assertEqual(man[NAME]["status"], "too-large")
        self.assertFalse((self.ev / "guest-logs" / NAME).exists())

    def test_guest_error_line_is_not_data(self):
        man = self.export("SIX_GUEST_LOG_ERROR name=%s reason=unreadable\n"
                          % NAME)
        self.assertEqual(man[NAME]["status"], "error")
        self.assertEqual(man[NAME]["reason"], "unreadable")
        self.assertFalse((self.ev / "guest-logs" / NAME).exists())


class AppLogExport(unittest.TestCase):
    """B19: full per-tile app logs on the same channel, 4 MiB cap, tail."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ev = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    @staticmethod
    def source(name="drive.log", path="/tmp/nac-tile-apps/drive.log"):
        return f"SIX_APP_LOG_SOURCE name={name} path={path}\n"

    def test_present_round_trips_with_source_and_sha256(self):
        data = b"CObcLogic:: update\n" * 64
        man = G.export_app_logs(
            self.source() + log_frame(data, name="drive.log"), self.ev)
        rec = man["files"]["drive.log"]
        self.assertEqual(rec["status"], "exported")
        self.assertEqual(rec["source"], "/tmp/nac-tile-apps/drive.log")
        self.assertEqual(rec["sha256"], hashlib.sha256(data).hexdigest())
        self.assertEqual(rec["bytes"], len(data))
        self.assertFalse(rec["truncated"])
        self.assertEqual((self.ev / "app-logs" / "drive.log").read_bytes(), data)

    def test_absent_group_is_recorded_and_writes_nothing(self):
        man = G.export_app_logs(
            "SIX_APP_LOG_GROUP group=hmi matches=0 globs=/tmp/nac-hmi-*.log\n",
            self.ev)
        self.assertEqual(man["groups"]["hmi"]["status"], "absent")
        self.assertEqual(man["groups"]["hmi"]["matches"], 0)
        self.assertEqual(man["groups"]["hmi"]["globs"], "/tmp/nac-hmi-*.log")
        self.assertFalse((self.ev / "app-logs").exists())

    def test_absent_reason_is_kept(self):
        # B20: an empty/unknown tile list is an explicit absence, not a 0 that
        # could be read as "the glob just did not match".
        man = G.export_app_logs(
            "SIX_APP_LOG_GROUP group=app matches=0 globs=(none) "
            "reason=no-tile\n", self.ev)
        rec = man["groups"]["app"]
        self.assertEqual(rec["status"], "absent")
        self.assertEqual(rec["reason"], "no-tile")
        self.assertEqual(man["files"], {})

    def test_over_cap_frame_is_refused(self):
        over = G.APP_LOG_MAX + 1
        text = (self.source() +
                f"SIX_GUEST_LOG_BEGIN name=drive.log file_bytes={over} "
                f"export_bytes={over} truncated=0 sha256={'0' * 64}\n"
                "SIX_GUEST_LOG_END name=drive.log status=ok\n")
        man = G.export_app_logs(text, self.ev)
        self.assertEqual(man["files"]["drive.log"]["status"], "too-large")
        self.assertFalse((self.ev / "app-logs" / "drive.log").exists())

    def test_capped_tail_keeps_last_bytes_and_declares_it(self):
        full = bytes(range(256)) * 40       # 10 KiB
        tail = full[-1000:]
        man = G.export_app_logs(
            self.source() + log_frame(tail, name="drive.log",
                                      file_bytes=len(full), truncated=True),
            self.ev)
        rec = man["files"]["drive.log"]
        self.assertEqual(rec["status"], "exported")
        self.assertTrue(rec["truncated"])
        self.assertEqual(rec["file_bytes"], len(full))
        self.assertEqual(rec["bytes"], len(tail))
        self.assertEqual(rec["sha256"], hashlib.sha256(tail).hexdigest())
        self.assertEqual((self.ev / "app-logs" / "drive.log").read_bytes(), tail)

    def test_hash_mismatch_writes_nothing(self):
        man = G.export_app_logs(
            self.source() + log_frame(b"abc", name="drive.log", sha="0" * 64),
            self.ev)
        self.assertEqual(man["files"]["drive.log"]["status"], "hash-mismatch")
        self.assertFalse((self.ev / "app-logs" / "drive.log").exists())

    def test_no_app_log_lines_is_no_data(self):
        man = G.export_app_logs("nothing here\n", self.ev)
        self.assertEqual(man["status"], "no-data")
        self.assertEqual(man["files"], {})

    def test_collect_writes_app_logs_into_the_manifest(self):
        data = b"nav bus line\n" * 20
        text = (self.source(name="nac-navcore-mock.log",
                            path="/tmp/nac-navcore-mock.log")
                + log_frame(data, name="nac-navcore-mock.log")
                + log_frame(b"phone\n", name="nac-phone-mock.log")
                + "SIX_APP_LOG_GROUP group=watch matches=0 "
                  "globs=/tmp/nac-dbus-watch.log\n")
        G.collect_finish_artifacts(text, self.ev)
        man = json.loads((self.ev / "guest-artifacts.json").read_text())
        self.assertEqual(man["app_log_max_bytes"], G.APP_LOG_MAX)
        self.assertEqual(man["app_logs"]["cap_bytes"], G.APP_LOG_MAX)
        self.assertEqual(
            man["app_logs"]["files"]["nac-navcore-mock.log"]["status"],
            "exported")
        self.assertEqual(man["app_logs"]["groups"]["watch"]["status"],
                         "absent")
        self.assertEqual(man["guest_logs"]["nac-phone-mock.log"]["status"],
                         "exported")
        self.assertFalse(man["vehicle_tested"])
        self.assertFalse(man["installable"])


class MediaDbCollect(unittest.TestCase):
    """The Media DB frame -> verified copy -> host row count."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.db = self.d / "jukebox.db"
        CAS.build_db(str(self.db), tracks=3)
        self.data = self.db.read_bytes()

    def tearDown(self):
        self.tmp.cleanup()

    def test_verified_copy_and_rows(self):
        text = T._frame(self.data)
        rec = G.export_media_db(text, self.d)
        self.assertTrue(rec["ok"], rec)
        self.assertEqual(rec["rows_class_0x100"], 3)
        out = self.d / "media-db" / "jukebox.db"
        self.assertEqual(out.read_bytes(), self.data)

    def test_guest_rows_agree_with_the_host_count(self):
        text = (T._frame(self.data)
                + "NAC_MMS_INDEX_ROWS rows=3 class=0x100 source=db "
                  "path=/var/lib/mms/jukebox.db\n")
        rec = G.export_media_db(text, self.d)
        self.assertTrue(rec["rows_agree"], rec)
        self.assertEqual(rec["guest_rows"]["source"], "db")

    def test_guest_rows_disagree_is_visible(self):
        text = (T._frame(self.data)
                + "NAC_MMS_INDEX_ROWS rows=9 class=0x100 source=db\n")
        rec = G.export_media_db(text, self.d)
        self.assertFalse(rec["rows_agree"])

    def test_no_frame_is_no_data_and_writes_nothing(self):
        rec = G.export_media_db("", self.d, name="jukebox.db")
        self.assertFalse(rec["ok"])
        self.assertEqual(rec["reason"], "no_frame")
        self.assertFalse((self.d / "media-db" / "jukebox.db").exists())

    def test_refused_frame_writes_nothing(self):
        rec = G.export_media_db(
            "SIX_MEDIA_DB_REFUSED name=jukebox.db reason=hot_sidecar\n", self.d)
        self.assertFalse(rec["ok"])
        self.assertEqual(rec["reason"], "guest_refused")
        self.assertFalse((self.d / "media-db" / "jukebox.db").exists())

    def test_collect_records_no_data_when_enabled_without_a_frame(self):
        man = G.collect_finish_artifacts("", self.d, media_db_enabled=True,
                                        media_db_name="jukebox.db")
        self.assertIn("media_db", man)
        self.assertFalse(man["media_db"]["ok"])
        self.assertTrue((self.d / "media-db.json").is_file())
        self.assertFalse((self.d / "media-db" / "jukebox.db").exists())


class ProfileStubSummary(unittest.TestCase):
    """READY/REGISTER/NOTIFY/SKIPPED/PROMOTE counts without a manual grep."""

    TEXT = "\n".join([
        "boot noise",
        "SIX_PROFILE_STUB",
        "SIX_PROFILE_STUB_LOG present=1 path=/tmp/nac-profile-mock.log lines=12",
        "SIX_PROFILE_STUB_COUNT register=0 det_register=1 skipped=2 promote=1",
        "SIX_PROFILE_STUB_COUNT notify_op1=0 notify_op2=0 det_notify_op1=1 det_notify_op2=1",
        "SIX_PROFILE_STUB_COUNT ready=1 det_ready=1 edges=1 register_all=1 notify_all=2",
        "SIX_PROFILE_STUB_OWNER",
        "NAC_PROFILE_MOCK_READY det=1 single_client=1 user=1",
        "SIX_PROFILE_STUB_OWNER_END",
        "SIX_PROFILE_STUB_EDGES",
        "NAC_PROFILE_MOCK_REGISTER det=1 n=1 client=1 seat=1 order=before_notify",
        "SIX_PROFILE_STUB_EDGES_END",
        "SIX_PROFILE_STUB_END",
        "after noise",
    ]) + "\n"

    def test_counts_are_read_from_the_newest_block(self):
        got = G.parse_profile_stub_summary(self.TEXT)
        self.assertTrue(got["present"])
        self.assertTrue(got["completed"])
        self.assertEqual(got["log"]["present"], "1")
        c = got["counts"]
        self.assertEqual(c["ready"], 1)
        self.assertEqual(c["det_ready"], 1)
        self.assertEqual(c["det_register"], 1)
        self.assertEqual(c["det_notify_op1"], 1)
        self.assertEqual(c["det_notify_op2"], 1)
        self.assertEqual(c["skipped"], 2)
        self.assertEqual(c["promote"], 1)
        self.assertEqual(c["edges"], 1)

    def test_absent_block_is_not_a_zero_summary(self):
        got = G.parse_profile_stub_summary("no profile stub here\n")
        self.assertFalse(got["present"])
        self.assertNotIn("counts", got)

    def test_a_later_block_replaces_an_earlier_one(self):
        later = self.TEXT.replace("skipped=2", "skipped=0")
        got = G.parse_profile_stub_summary(self.TEXT + later)
        self.assertEqual(got["counts"]["skipped"], 0)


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


def guest_fn(src: str, name: str) -> str:
    """One top-level shell function from nac-evidence.sh, verbatim."""
    start = src.index(f"{name}() {{")
    end = src.index("\n}\n", start) + 3
    return src[start:end]


class GuestShellExport(unittest.TestCase):
    """The guest-side function, executed on the host against real files."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.bb = busybox_shim(self.d)
        src = EVIDENCE.read_text()
        start = src.index("guest_log_export() {")
        end = src.index("\n}\n", start) + 3
        self.fn = src[start:end]

    def tearDown(self):
        self.tmp.cleanup()

    def run_export(self, path: Path, cap: int = 4096, extra_args: str = ""):
        script = self.d / "run.sh"
        script.write_text(
            f"NAC_TILE_BUSYBOX='{self.bb}'\n"
            f"SIX_GUEST_LOG_MAX={cap}\n"
            f"{self.fn}\n"
            f"guest_log_export test.log '{path}'{extra_args}\n")
        return subprocess.run(["sh", str(script)], capture_output=True,
                              text=True, timeout=180)

    def test_small_file_round_trips(self):
        log = self.d / "small.log"
        log.write_text("line one\nline two\n")
        r = self.run_export(log)
        self.assertEqual(r.returncode, 0, r.stderr)
        man = G.export_guest_logs(r.stdout, self.d, names=("test.log",))
        self.assertEqual(man["test.log"]["status"], "exported")
        self.assertFalse(man["test.log"]["truncated"])
        self.assertEqual((self.d / "guest-logs" / "test.log").read_text(),
                         log.read_text())

    def test_large_file_is_capped_to_its_tail(self):
        log = self.d / "big.log"
        log.write_bytes(bytes(range(256)) * 40)     # 10 KiB
        r = self.run_export(log, cap=4096)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("truncated=1", r.stdout)
        man = G.export_guest_logs(r.stdout, self.d, names=("test.log",))
        self.assertEqual(man["test.log"]["status"], "exported")
        self.assertTrue(man["test.log"]["truncated"])
        self.assertEqual(man["test.log"]["file_bytes"], 10240)
        self.assertEqual(man["test.log"]["bytes"], 4096)
        self.assertEqual((self.d / "guest-logs" / "test.log").read_bytes(),
                         log.read_bytes()[-4096:])

    def test_missing_file_is_absent_not_empty(self):
        r = self.run_export(self.d / "nope.log")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("SIX_GUEST_LOG_ABSENT name=test.log", r.stdout)
        self.assertNotIn("SIX_GUEST_LOG_BEGIN", r.stdout)

    def test_filter_keeps_only_matching_lines_and_still_verifies(self):
        # The climate DLT reduction: a filtered export keeps the matching
        # lines, the frame declares the TRUE source size with truncated=1,
        # and the sha256 still pins the exported bytes.
        log = self.d / "dlt.log"
        log.write_text(
            "2010/12/13 noise line one\n"
            "[x] Received signal SIG_ID_ETAT_REAR with value 20\n"
            "2010/12/13 noise line two\n"
            "[x] Received signal ST_CLIM_AUTO_CFG with value: 3\n"
            "2010/12/13 noise line three\n")
        r = self.run_export(log, cap=4096, extra_args=" 4096 'Received signal'")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("file_bytes=", r.stdout)
        man = G.export_guest_logs(r.stdout, self.d, names=("test.log",))
        rec = man["test.log"]
        self.assertEqual(rec["status"], "exported")
        self.assertTrue(rec["truncated"])
        self.assertEqual(rec["file_bytes"], len(log.read_bytes()))
        kept = (self.d / "guest-logs" / "test.log").read_text()
        self.assertEqual(kept,
                         "[x] Received signal SIG_ID_ETAT_REAR with value 20\n"
                         "[x] Received signal ST_CLIM_AUTO_CFG with value: 3\n")

    def test_filter_matching_nothing_exports_an_empty_verified_frame(self):
        log = self.d / "dlt.log"
        log.write_text("only noise\n")
        r = self.run_export(log, extra_args=" 4096 'Received signal'")
        self.assertEqual(r.returncode, 0, r.stderr)
        man = G.export_guest_logs(r.stdout, self.d, names=("test.log",))
        self.assertEqual(man["test.log"]["status"], "exported")
        self.assertEqual(man["test.log"]["bytes"], 0)
        self.assertEqual((self.d / "guest-logs" / "test.log").read_bytes(), b"")


class DltFilterProvenance(unittest.TestCase):
    """The reduced climate DLT transfer names its filter in the manifest."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ev = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    LINE = ("SIX_CLIMATE_DLT_FILTER mode=filtered-tail keep_bytes=262144 "
            "source=/tmp/nac-dlt-receive.log pattern=Received signal|ST_CLIM\n")

    def test_newest_line_wins(self):
        got = G.parse_dlt_filter("noise\n" + self.LINE + "more\n")
        self.assertEqual(got["mode"], "filtered-tail")
        self.assertEqual(got["keep_bytes"], 262144)
        self.assertEqual(got["source"], "/tmp/nac-dlt-receive.log")
        self.assertEqual(got["pattern"], "Received signal|ST_CLIM")

    def test_no_line_is_none(self):
        self.assertIsNone(G.parse_dlt_filter("plain console\n"))
        self.assertIsNone(G.parse_dlt_filter(""))

    def test_collect_manifest_carries_the_filter(self):
        data = b"[x] Received signal ST_CLIM_AUTO_CFG with value: 3\n"
        text = ("SIX_APP_LOG_SOURCE name=nac-dlt-receive.log "
                "path=/tmp/nac-dlt-receive.log\n"
                + log_frame(data, name="nac-dlt-receive.log",
                            file_bytes=2875392, truncated=True)
                + self.LINE)
        man = G.collect_finish_artifacts(text, self.ev)
        self.assertEqual(man["climate_dlt_filter"]["mode"], "filtered-tail")
        self.assertEqual(man["app_logs"]["files"]["nac-dlt-receive.log"]
                         ["status"], "exported")
        self.assertTrue(man["app_logs"]["files"]["nac-dlt-receive.log"]
                        ["truncated"])

    def test_manifest_has_no_filter_field_without_the_line(self):
        man = G.collect_finish_artifacts("", self.ev)
        self.assertNotIn("climate_dlt_filter", man)


class GuestAppLogBlock(unittest.TestCase):
    """The guest app-log group, executed on the host against real files."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.bb = busybox_shim(self.d)
        src = EVIDENCE.read_text()
        self.fn = "\n".join(guest_fn(src, n) for n in
                           ("guest_log_export", "app_log_group"))

    def tearDown(self):
        self.tmp.cleanup()

    def run_group(self, args: str, cap: int = 4096):
        script = self.d / "run.sh"
        script.write_text(
            f"TMPDIR='{self.d}'\n"
            f"NAC_TILE_BUSYBOX='{self.bb}'\n"
            f"SIX_APP_LOG_MAX={cap}\n"
            f"{self.fn}\n"
            f"app_log_group {args}\n")
        return subprocess.run(["sh", str(script)], capture_output=True,
                              text=True, timeout=180)

    def test_present_file_is_framed_and_round_trips(self):
        work = self.d / "tile-apps"
        work.mkdir()
        log = work / "drive.log"
        log.write_bytes(b"CObcLogic:: line\n" * 100)
        r = self.run_group(f"app '{log}'")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("SIX_APP_LOG_GROUP group=app matches=1", r.stdout)
        self.assertIn(f"SIX_APP_LOG_SOURCE name=drive.log path={log}",
                      r.stdout)
        man = G.export_app_logs(r.stdout, self.d)
        self.assertEqual(man["files"]["drive.log"]["status"], "exported")
        self.assertEqual(man["files"]["drive.log"]["source"], str(log))

    def test_absent_group_records_zero_matches(self):
        r = self.run_group(f"nav '{self.d}/nope-*.log'")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("SIX_APP_LOG_GROUP group=nav matches=0", r.stdout)
        self.assertNotIn("SIX_APP_LOG_SOURCE", r.stdout)

    def test_cap_keeps_the_tail(self):
        log = self.d / "big.log"
        log.write_bytes(bytes(range(256)) * 40)     # 10 KiB
        r = self.run_group(f"app '{log}'", cap=4096)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("truncated=1", r.stdout)
        man = G.export_app_logs(r.stdout, self.d)
        rec = man["files"]["big.log"]
        self.assertEqual(rec["status"], "exported")
        self.assertTrue(rec["truncated"])
        self.assertEqual(rec["file_bytes"], 10240)
        self.assertEqual(rec["bytes"], 4096)


class GuestAppLogTiles(unittest.TestCase):
    """B20: app_logs_block exports exactly the tile(s) it is told about."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.bb = busybox_shim(self.d)
        self.work = self.d / "tile-apps"
        self.work.mkdir()
        src = EVIDENCE.read_text()
        self.fn = "\n".join(guest_fn(src, n) for n in
                           ("guest_log_export", "app_log_group",
                            "app_log_paths", "app_logs_block"))

    def tearDown(self):
        self.tmp.cleanup()

    def run_block(self, args: str = "", *, env: str = "", cap: int = 4096):
        script = self.d / "run.sh"
        script.write_text(
            f"TMPDIR='{self.d}'\n"
            f"WORK='{self.work}'\n"
            f"NAC_TILE_BUSYBOX='{self.bb}'\n"
            f"SIX_APP_LOG_MAX={cap}\n"
            f"{env}\n"
            f"{self.fn}\n"
            f"app_logs_block {args}\n")
        return subprocess.run(["sh", str(script)], capture_output=True,
                              text=True, timeout=180)

    def tile_log(self, tile: str, text: str) -> Path:
        path = self.work / f"{tile}.log"
        path.write_text(text)
        return path

    def test_single_tile_exports_that_tiles_log(self):
        log = self.tile_log("drive", "CObcLogic:: update\n" * 10)
        r = self.run_block("drive")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"SIX_APP_LOG_GROUP group=app matches=1 globs={log}",
                      r.stdout)
        man = G.export_app_logs(r.stdout, self.d)
        self.assertEqual(man["files"]["drive.log"]["status"], "exported")
        self.assertEqual(man["files"]["drive.log"]["source"], str(log))
        self.assertEqual((self.d / "app-logs" / "drive.log").read_text(),
                         log.read_text())
        self.assertNotIn("apps.log", r.stdout)

    def test_multi_tile_exports_each_tiles_log(self):
        drive = self.tile_log("drive", "drive line\n")
        apps = self.tile_log("apps", "apps line\n")
        r = self.run_block("drive apps")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn(f"SIX_APP_LOG_GROUP group=app matches=2 "
                      f"globs={drive},{apps}", r.stdout)
        man = G.export_app_logs(r.stdout, self.d)
        self.assertEqual(man["files"]["drive.log"]["status"], "exported")
        self.assertEqual(man["files"]["apps.log"]["status"], "exported")

    def test_inline_tile_list_is_authoritative(self):
        # this is the channel finish()/logs use: the exact list, possibly empty
        self.tile_log("drive", "drive line\n")
        self.tile_log("apps", "apps line\n")
        r = self.run_block("", env="SIX_APP_LOG_TILES='drive,apps'")
        self.assertEqual(r.returncode, 0, r.stderr)
        man = G.export_app_logs(r.stdout, self.d)
        self.assertTrue({"apps.log", "drive.log"} <= set(man["files"]))

    def test_override_replaces_the_argument_list(self):
        self.tile_log("drive", "drive line\n")
        self.tile_log("apps", "apps line\n")
        r = self.run_block("drive", env="SIX_APP_LOG_TILE=apps")
        self.assertEqual(r.returncode, 0, r.stderr)
        man = G.export_app_logs(r.stdout, self.d)
        self.assertIn("apps.log", man["files"])
        self.assertNotIn("drive.log", man["files"])

    def test_an_empty_override_is_an_explicit_absence(self):
        self.tile_log("drive", "drive line\n")
        r = self.run_block("drive", env="SIX_APP_LOG_TILE=''")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("SIX_APP_LOG_GROUP group=app matches=0 globs=(none) "
                      "reason=no-tile", r.stdout)
        man = G.export_app_logs(r.stdout, self.d)
        self.assertEqual(man["groups"]["app"]["status"], "absent")
        self.assertEqual(man["groups"]["app"]["reason"], "no-tile")
        self.assertNotIn("drive.log", man["files"])

    def test_no_tile_argument_is_an_explicit_absence(self):
        r = self.run_block("")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("SIX_APP_LOG_GROUP group=app matches=0 globs=(none) "
                      "reason=no-tile", r.stdout)
        self.assertNotIn("SIX_APP_LOG_SOURCE", r.stdout)

    def test_invalid_tile_name_is_recorded_and_never_read(self):
        # a knob value must not read outside /tmp/nac-tile-apps
        outside = self.d / "secret.log"
        outside.write_text("secret\n")
        r = self.run_block(f"'{self.d}/secret'")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("SIX_APP_LOG_GROUP group=app-invalid matches=0 "
                      "globs=(none) reason=invalid-tile", r.stdout)
        self.assertNotIn("secret", r.stdout)



    """The export is reachable from both finish paths, and the knobs forward."""

    def test_finish_dump_and_logs_mode_export_the_logs(self):
        src = EVIDENCE.read_text()
        self.assertIn("guest_logs_block", src)
        self.assertIn("guest_log_export nac-phone-mock.log /tmp/nac-phone-mock.log",
                      src)
        self.assertIn("guest_log_export nac-wifi-mock.log /tmp/nac-wifi-mock.log",
                      src)
        self.assertIn(
            "guest_log_export nac-profile-mock.log /tmp/nac-profile-mock.log", src)
        # finish mode carries it, and the short logs mode exists for g2
        finish = src[src.index("finish)"):src.index("timeout)")]
        self.assertIn("guest_logs_block", finish)
        logs = src[src.index("logs)"):src.index("nav)")]
        self.assertIn("guest_logs_block", logs)
        self.assertIn("profile_stub_block", logs)
        self.assertIn("SIX_LOGS_DONE", logs)

    def test_app_log_block_is_wired_into_finish_and_logs(self):
        src = EVIDENCE.read_text()
        # B20: the app group is driven by the resolved tile list, not by one
        # hardcoded argument.
        self.assertIn('app_log_group app $APP_LOG_PATHS', src)
        self.assertIn(
            "app_log_group hmi /tmp/nac-hmi-*.log /tmp/nac-combined-hmi.log",
            src)
        self.assertIn(
            'app_log_group nav /tmp/nac-nav-*.log "$WORK/navkit.log"', src)
        self.assertIn("app_log_group watch /tmp/nac-dbus-watch.log", src)
        finish = src[src.index("finish)"):src.index("timeout)")]
        self.assertIn('app_logs_block "$TILE"', finish)
        logs = src[src.index("logs)"):src.index("nav)")]
        self.assertIn('app_logs_block "$TILE"', logs)

    def test_g2_report_records_the_app_logs(self):
        self.assertIn("'app_logs': artifacts.get('app_logs')",
                      G2.read_text())

    def test_stub_summary_counts_ready_and_edges(self):
        src = EVIDENCE.read_text()
        self.assertIn("^NAC_PROFILE_MOCK_READY ", src)
        self.assertIn("^NAC_PROFILE_MOCK_EDGES ", src)
        self.assertIn("NAC_PROFILE_MOCK_REGISTER ", src)
        self.assertIn("NAC_PROFILE_MOCK_NOTIFY ", src)
        self.assertIn("NAC_PROFILE_MOCK_SKIPPED ", src)
        self.assertIn("NAC_PROFILE_MOCK_PROMOTE ", src)

    def test_six_finish_collects_the_artifacts(self):
        src = SIX.read_text()
        self.assertIn("collect_guest_artifacts(console(), EV)", src)
        self.assertIn("def guest_logs_dump(", src)

    def test_g2_finish_collects_through_the_six_helper(self):
        src = G2.read_text()
        self.assertIn("guest_logs_dump(", src)
        self.assertIn("w.poll_child = poll_child", src)

    def test_media_knobs_are_forwarded_verbatim(self):
        got = AUDIT.audit(["NAC_TILE_MEDIA_DB_EXPORT",
                           "NAC_TILE_MMS_INDEX_WAIT"], QEMU_RT3)
        self.assertEqual(got["NAC_TILE_MEDIA_DB_EXPORT"], "forwarded:verbatim")
        self.assertEqual(got["NAC_TILE_MMS_INDEX_WAIT"], "forwarded:verbatim")

    def test_app_log_tile_override_is_forwarded_verbatim(self):
        # B20: the guest's app_log_paths reads SIX_APP_LOG_TILE as an explicit
        # override, so qemu_rt3 must forward the bare name - not a NAC_RT_-
        # prefixed spelling nothing reads.
        got = AUDIT.audit(["SIX_APP_LOG_TILE"], QEMU_RT3)
        self.assertEqual(got["SIX_APP_LOG_TILE"], "forwarded:verbatim")
        prefixed, _verbatim = AUDIT.forward_lists()
        self.assertNotIn("SIX_APP_LOG_TILE", prefixed)

    def test_launcher_reports_rows_fail_closed(self):
        src = LAUNCHER.read_text()
        self.assertIn('NAC_MMS_INDEX_ROWS rows=$n class=0x100 source=db', src)
        self.assertIn(
            'NAC_MMS_INDEX_ROWS rows=no-data class=0x100 source=no-sqlite3 bytes=',
            src)
        self.assertIn(
            'NAC_MMS_INDEX_ROWS rows=no-data class=0x100 source=sqlite3-failed',
            src)
        self.assertIn("class & 256", src)
        self.assertLess(src.index("NAC_MMS_INDEX_DONE"),
                        src.index("media_report_rows \"$db\""))


if __name__ == '__main__':
    unittest.main(verbosity=2)
