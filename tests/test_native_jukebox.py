"""Offline tests for the native MMS jukebox indexing + observer contract.

No QEMU, no firmware write: every database is a synthetic SQLite file built in
a temp directory, and the guest shell script is driven with its documented
path/bin seams so the real staging/indexer/observer code runs on the host.
"""

import base64
import ctypes.util
import hashlib
import os
import shutil
import sqlite3
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OBSERVER = ROOT / "emulator-rt/guest/stock-overlay/native-audio/nac-jukebox-observe.sh"
GUEST = ROOT / "emulator-rt/guest/stock-overlay/native-audio/nac-native-audio.sh"
COUNT_SRC = ROOT / "emulator-rt/guest-src/nac_jukebox_count.c"
COUNT_BUILD = ROOT / "emulator-rt/guest-src/build_jukebox_count.sh"
LAUNCHER = ROOT / "run-native-qemu.sh"
NATIVE_DIR = ROOT / "emulator-rt/guest/stock-overlay/native-audio"


def have_cc():
    return bool(shutil.which("cc") or shutil.which("gcc"))


def zig_toolchain():
    for candidate in (
        os.environ.get("NAC_JUKEBOX_COUNT_ZIG"),
        os.environ.get("NAC_ASSETS") and
        str(Path(os.environ["NAC_ASSETS"]) / "tools/zig/zig"),
        str(ROOT / "tools/zig/zig"),
    ):
        if candidate and os.access(candidate, os.X_OK):
            return candidate
    return None


def sqlite_lib():
    """Host libsqlite3 path for dlopen; None when the host has no sqlite."""
    override = os.environ.get("TEST_SQLITE3_LIB")
    if override and Path(override).is_file():
        return override
    found = ctypes.util.find_library("sqlite3")
    if found:
        if Path(found).is_file():
            return found
        for directory in (
            Path("/usr/lib/x86_64-linux-gnu"),
            Path("/usr/lib/aarch64-linux-gnu"),
            Path("/usr/lib64"),
            Path("/usr/lib"),
            Path("/lib/x86_64-linux-gnu"),
        ):
            for candidate in (directory / found, directory / (found + ".0")):
                if candidate.is_file():
                    return str(candidate)
    for pattern in ("/usr/lib/*/libsqlite3.so.0", "/usr/lib/libsqlite3.so.0"):
        matches = sorted(Path("/").glob(pattern.lstrip("/")))
        if matches:
            return str(matches[0])
    # Darwin keeps system libraries in the dyld shared cache: find_library
    # returns '/usr/lib/libsqlite3.dylib' (or a bare name) that dlopen resolves
    # even though Path.is_file() and a Linux directory sweep find nothing.
    if found:
        return found
    return None


def build_host_counter(out_dir):
    cc = shutil.which("cc") or shutil.which("gcc")
    if not cc:
        return None
    binary = Path(out_dir) / "nac-jukebox-count-host"
    subprocess.run(
        [cc, "-O2", "-DNAC_JUKEBOX_HOST", "-o", str(binary), str(COUNT_SRC), "-ldl"],
        check=True, capture_output=True, text=True, timeout=120)
    return binary


def make_db(path, audio_rows=3, other_rows=1):
    path = Path(path)
    conn = sqlite3.connect(path)
    try:
        conn.execute(
            "CREATE TABLE basic_track_data (track_id INTEGER PRIMARY KEY, "
            "filename TEXT, directory_id INTEGER, class INTEGER, flags INTEGER)")
        row_id = 0
        for index in range(audio_rows):
            row_id += 1
            conn.execute(
                "INSERT INTO basic_track_data VALUES (?, ?, 1, 256, 0)",
                (row_id, f"track-{index + 1}.mp3"))
        for index in range(other_rows):
            row_id += 1
            conn.execute(
                "INSERT INTO basic_track_data VALUES (?, ?, 1, 512, 0)",
                (row_id, f"video-{index + 1}.mp4"))
        conn.commit()
    finally:
        conn.close()
    return path


class JukeboxCountHelperTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def test_host_counter_counts_only_class_0x100(self):
        binary = build_host_counter(self.tmp)
        if not binary:
            self.skipTest("no host C compiler")
        lib = sqlite_lib()
        if not lib:
            self.skipTest("no host libsqlite3")
        db = make_db(self.tmp / "jukebox.db", audio_rows=3, other_rows=2)
        result = subprocess.run(
            [str(binary), "--lib", lib, str(db)],
            capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr)
        lines = result.stdout.strip().splitlines()
        self.assertEqual(
            lines[0], f"rows=3 total=5 class=0x100 source=db path={db}")
        self.assertIn("track=1 class=0x100 filename=track-1.mp3", lines)
        self.assertIn("track=4 class=0x200 filename=video-1.mp4", lines)

    def test_host_counter_fails_closed_on_non_sqlite_and_missing(self):
        binary = build_host_counter(self.tmp)
        if not binary:
            self.skipTest("no host C compiler")
        lib = sqlite_lib() or "libsqlite3.so.0"
        junk = self.tmp / "junk.db"
        junk.write_bytes(b"not a sqlite database at all")
        junk_run = subprocess.run(
            [str(binary), "--lib", lib, str(junk)],
            capture_output=True, text=True, timeout=20)
        self.assertNotEqual(junk_run.returncode, 0)
        self.assertIn("rows=no-data", junk_run.stdout)
        self.assertIn("reason=not-sqlite", junk_run.stdout)
        missing = subprocess.run(
            [str(binary), "--lib", lib, str(self.tmp / "missing.db")],
            capture_output=True, text=True, timeout=20)
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("reason=open-failed", missing.stdout)

    def test_guest_counter_builds_arm_elf_without_linking_sqlite(self):
        if not zig_toolchain():
            self.skipTest("no pinned Zig toolchain")
        out = self.tmp / "nac-jukebox-count"
        result = subprocess.run(
            ["sh", str(COUNT_BUILD), str(out)],
            capture_output=True, text=True, timeout=180,
            env=dict(os.environ, NAC_ASSETS=os.environ.get("NAC_ASSETS", str(ROOT))))
        self.assertEqual(result.returncode, 0, result.stderr)
        data = out.read_bytes()
        self.assertEqual(data[:4], b"\x7fELF")
        self.assertEqual(data[4], 1)  # 32-bit
        self.assertEqual(struct.unpack_from("<H", data, 18)[0], 40)  # ARM
        self.assertIn(b"/lib/ld-linux-armhf.so.3", data)
        self.assertIn(b"/usr/lib/libsqlite3.so.0", data)
        needed = None
        if shutil.which("readelf"):
            needed = subprocess.run(
                ["readelf", "-d", str(out)], capture_output=True, text=True)
        if needed is not None and needed.returncode == 0:
            self.assertNotIn("libsqlite3", needed.stdout)


class JukeboxObserverTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.db = make_db(self.tmp / "jukebox.db", audio_rows=3, other_rows=1)
        self.proc = self.tmp / "proc"
        self.proc.mkdir()
        self.counter = build_host_counter(self.tmp)
        self.lib = sqlite_lib()

    def observer_env(self, **overrides):
        env = {
            "PATH": "/usr/bin:/bin",
            "LC_ALL": "C",
            "NAC_JUKEBOX_DB_PATH": str(self.db),
            "NAC_JUKEBOX_PROC_ROOT": str(self.proc),
            "NAC_JUKEBOX_COUNT_BIN": str(self.counter or "/nonexistent"),
            "NAC_SQLITE3_LIB": self.lib or "libsqlite3.so.0",
            "NAC_JUKEBOX_EXPORT_WAIT": "10",
            "NAC_JUKEBOX_EXPORT_SETTLE": "1",
            "NAC_JUKEBOX_EXPORT_STABLE": "2",
            "NAC_JUKEBOX_OBSERVE_EXPORT": "0",
        }
        env.update({k: str(v) for k, v in overrides.items()})
        return env

    def run_observer(self, **overrides):
        return subprocess.run(
            ["sh", str(OBSERVER)], capture_output=True, text=True, timeout=30,
            env=self.observer_env(**overrides))

    def test_stable_db_reports_quiescent_rows_and_frame(self):
        result = self.run_observer(NAC_JUKEBOX_OBSERVE_EXPORT="1")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        data = self.db.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        self.assertIn("NAC_MMS_INDEX_QUIESCENT ", result.stdout)
        self.assertIn("reason=writer_exited", result.stdout)
        self.assertIn(f"observed_bytes={len(data)}", result.stdout)
        self.assertIn(f"observed_sha256={digest}", result.stdout)
        sys.path.insert(0, str(ROOT / "tools"))
        import native_jukebox_verify as njv
        report = njv.verify(text=result.stdout, data=data)
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        if self.counter:
            self.assertIn(
                f"NAC_MMS_INDEX_ROWS rows=3 total=4 class=0x100 source=db "
                f"path={self.db}", result.stdout)
            self.assertIn(
                "NAC_MMS_INDEX_TRACK track=1 class=0x100 filename=track-1.mp3",
                result.stdout)
        lines = result.stdout.splitlines()
        begin = next(i for i, line in enumerate(lines)
                     if line.startswith("NAC_JUKEBOX_DB_BEGIN "))
        end = next(i for i, line in enumerate(lines)
                   if line.startswith("NAC_JUKEBOX_DB_END "))
        body = b"".join(line.strip().encode() for line in lines[begin + 1:end])
        self.assertEqual(base64.b64decode(body), data)
        self.assertIn(f"sha256={digest}", lines[end])

    def test_resident_media_player_does_not_block_quiescence(self):
        pid_dir = self.proc / "1234"
        pid_dir.mkdir()
        (pid_dir / "comm").write_text("media-player\n")
        result = self.run_observer(NAC_JUKEBOX_OBSERVE_EXPORT="1")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("reason=stable", result.stdout)
        self.assertIn("resident_pid=1234", result.stdout)
        self.assertIn("writer_alive=0", result.stdout)
        sys.path.insert(0, str(ROOT / "tools"))
        import native_jukebox_verify as njv
        report = njv.verify(text=result.stdout, data=self.db.read_bytes())
        self.assertEqual(report["verdict"], "PASS", report["reasons"])
        self.assertTrue(report["checks"]["quiescence_proven"])

    def test_open_writer_fd_is_reported_not_hidden(self):
        pid_dir = self.proc / "4321" / "fd"
        pid_dir.mkdir(parents=True)
        (pid_dir / "7").symlink_to(self.db)
        result = self.run_observer()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("pid=4321", result.stdout)
        self.assertIn("writer_alive=1", result.stdout)

    def test_read_only_fd_holder_is_reported_without_writer_flag(self):
        proc_pid = self.proc / "5555"
        (proc_pid / "fd").mkdir(parents=True)
        (proc_pid / "fd" / "7").symlink_to(self.db)
        (proc_pid / "fdinfo").mkdir()
        (proc_pid / "fdinfo" / "7").write_text("pos:\t0\nflags:\t0100000\n")
        result = self.run_observer()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("holder_pid=5555", result.stdout)
        self.assertIn("pid=none", result.stdout)
        self.assertIn("writer_alive=0", result.stdout)
        self.assertIn("reason=stable", result.stdout)

    def test_jukebox_player_comm_counts_as_resident(self):
        pid_dir = self.proc / "6789"
        pid_dir.mkdir()
        (pid_dir / "comm").write_text("jukebox-player\n")
        result = self.run_observer()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("resident_pid=6789", result.stdout)
        self.assertIn("writer_alive=0", result.stdout)

    def test_sidecar_prevents_quiescence_until_removed(self):
        sidecar = Path(str(self.db) + "-journal")
        sidecar.write_bytes(b"journal")
        stalled = self.run_observer(NAC_JUKEBOX_EXPORT_WAIT="3")
        self.assertNotEqual(stalled.returncode, 0)
        self.assertIn("reason=timeout", stalled.stdout)
        self.assertIn("state=not-quiescent", stalled.stdout)
        sidecar.unlink()
        ok = self.run_observer(NAC_JUKEBOX_EXPORT_WAIT="6")
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        self.assertIn("reason=writer_exited", ok.stdout)

    def test_missing_db_times_out_without_a_fake_row_count(self):
        missing = self.tmp / "missing.db"
        result = self.run_observer(NAC_JUKEBOX_DB_PATH=missing,
                                   NAC_JUKEBOX_EXPORT_WAIT="2")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("reason=timeout", result.stdout)
        self.assertIn("state=no-db", result.stdout)
        self.assertNotIn("NAC_MMS_INDEX_ROWS", result.stdout)

    def test_no_helper_prints_no_data_not_zero(self):
        result = self.run_observer(NAC_JUKEBOX_COUNT_BIN="/nonexistent")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("NAC_MMS_INDEX_ROWS rows=no-data", result.stdout)
        self.assertIn("reason=no-helper", result.stdout)

    def test_oversize_db_is_not_exported(self):
        result = self.run_observer(NAC_JUKEBOX_OBSERVE_EXPORT="1",
                                   NAC_JUKEBOX_EXPORT_MAX_BYTES="10")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("NAC_JUKEBOX_EXPORT state=oversize", result.stdout)
        self.assertNotIn("NAC_JUKEBOX_DB_BEGIN", result.stdout)

    def test_non_numeric_max_bytes_falls_back_to_default(self):
        result = self.run_observer(NAC_JUKEBOX_OBSERVE_EXPORT="1",
                                   NAC_JUKEBOX_EXPORT_MAX_BYTES="not-a-number")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("NAC_JUKEBOX_DB_BEGIN", result.stdout)


class JukeboxGuestStagingTests(unittest.TestCase):
    """Drive `nac-native-audio.sh jukebox` with fake mounts/bus/binaries."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.media = self.tmp / "media"
        self.proc = self.tmp / "proc"
        self.bin = self.tmp / "bin"
        self.tmpdir = self.tmp / "tmp"
        self.run = self.tmp / "run"
        for directory in (self.media, self.proc, self.bin, self.tmpdir, self.run):
            directory.mkdir()
        self.dbus_log = self.tmp / "dbus.log"
        self.mount_log = self.tmp / "mount.log"
        self.player_log = self.tmp / "tmp/media-player.log"

    def write_stub(self, name, body):
        path = self.bin / name
        path.write_text("#!/bin/sh\n" + body)
        path.chmod(0o755)
        return path

    def install_stubs(self, owned="true", list_reply=True):
        self.write_stub("dbus-send", (
            f'echo "$*" >> "{self.dbus_log}"\n'
            'case "$*" in\n'
            '  *NameHasOwner*)\n'
            f'    echo "   boolean {owned}" ;;\n'
            '  *ListDevices*)\n'
        ) + (
            '    printf "method return sender=:1.0 -> dest=:1.2 reply_serial=2\\n"\n'
            '    printf "   array [\\n"\n'
            '    printf "      struct {\\n"\n'
            '    printf \'         string ""\\n\'\n'
            '    printf \'         string "jukebox"\\n\'\n'
            '    printf \'         string "plug:default"\\n\'\n'
            '    printf \'         string ""\\n\'\n'
            '    printf "         int32 513\\n"\n'
            '    printf "         uint32 2222194\\n"\n'
            '    printf "      }\\n"\n'
            '    printf "   ]\\n"\n'
            if list_reply else
            '    printf "   array [\\n   ]\\n"\n'
        ) + '    ;;\n'
            'esac\n'
            'exit 0\n')
        self.write_stub("mms", "exit 0\n")
        self.write_stub("media-player", (
            f'printf "%s\\n" "$0 $*" >> "{self.player_log}"\n'
            'exit 0\n'))
        self.write_stub("busybox", (
            '[ "$1" = "env" ] && shift\n'
            'exec /usr/bin/env "$@"\n'))
        self.write_stub("mount", f'echo "$*" >> "{self.mount_log}"\nexit 0\n')
        self.write_stub("pidof", "echo 4242\n")

    def write_mount(self, mountpoint, source="/dev/sda"):
        self.proc.mkdir(exist_ok=True)
        (self.proc / "mounts").write_text(
            f"{source} {mountpoint} vfat ro,relatime 0 0\n")

    def run_jukebox(self, **env_overrides):
        env = dict(
            os.environ,
            NAC_NATIVE_PROC_ROOT=str(self.proc),
            NAC_NATIVE_MEDIA_ROOT=str(self.media),
            NAC_NATIVE_VAR_LIB=str(self.tmp / "var/lib"),
            NAC_NATIVE_TMP=str(self.tmpdir),
            NAC_NATIVE_RUN=str(self.run),
            NAC_NATIVE_BIN=str(self.bin),
            NAC_NATIVE_BUSYBOX=str(self.bin / "busybox"),
            NAC_NATIVE_MOUNT=str(self.bin / "mount"),
            NAC_NATIVE_PIDOF=str(self.bin / "pidof"),
            NAC_MMS_BOOT_WAIT="2",
            NAC_NATIVE_JUKEBOX_WAIT="1",
        )
        env.update(env_overrides)
        return subprocess.run(
            ["sh", str(GUEST), "jukebox"], capture_output=True, text=True,
            timeout=30, env=env)

    def test_stock_udev_mount_is_staged_and_indexer_registers(self):
        self.install_stubs()
        usb = self.media / "4E41-434A"
        usb.mkdir(parents=True)
        (usb / "01-JUKEB.MP3").write_bytes(b"\xff\xfb" + b"0" * 100)
        (usb / "02-JUKEB.MP3").write_bytes(b"\xff\xfb" + b"1" * 100)
        self.write_mount(usb)
        result = self.run_jukebox()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("NAC_NATIVE_JUKEBOX_MOUNT", result.stdout)
        self.assertIn("source=stock-udev", result.stdout)
        self.assertIn("NAC_NATIVE_JUKEBOX_MP3", result.stdout)
        self.assertIn("count=2", result.stdout)
        self.assertIn("NAC_NATIVE_JUKEBOX_STAGE", result.stdout)
        self.assertIn("mode=bind", result.stdout)
        self.assertIn("NAC_MMS_JUKEBOX_MMS owned=1", result.stdout)
        self.assertIn("NAC_MMS_JUKEBOX_START", result.stdout)
        self.assertIn("NAC_MMS_JUKEBOX_LISTED", result.stdout)
        self.assertIn("NAC_MMS_JUKEBOX_REPLY", result.stdout)
        self.assertTrue((self.run / "nac-full/jukebox-armed").is_file())
        alias = self.tmpdir / "nac/jukebox-player"
        self.assertTrue(alias.is_symlink())
        self.assertEqual(alias.resolve(), (self.bin / "media-player").resolve())
        self.assertEqual(self.player_log.read_text().strip(),
                         f"{alias} -u jukebox")
        self.assertIn(f"--bind {usb} {self.media / 'datastore_rw/jukebox'}",
                      self.mount_log.read_text())
        self.assertIn("NameHasOwner", self.dbus_log.read_text())
        self.assertIn("ListDevices", self.dbus_log.read_text())

    def test_seeded_jukebox_path_indexes_without_a_usb_mount(self):
        self.install_stubs()
        seeded = self.media / "datastore_rw/jukebox/artist"
        seeded.mkdir(parents=True)
        (seeded / "track.mp3").write_bytes(b"\xff\xfb" + b"0" * 100)
        result = self.run_jukebox()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("source=seeded", result.stdout)
        self.assertIn("mode=seeded", result.stdout)
        self.assertIn("NAC_MMS_JUKEBOX_START", result.stdout)
        self.assertFalse(self.mount_log.exists())

    def test_seeded_wav_tree_is_indexable_too(self):
        self.install_stubs()
        seeded = self.media / "datastore_rw/jukebox/artist"
        seeded.mkdir(parents=True)
        (seeded / "track.wav").write_bytes(b"RIFF" + b"0" * 100)
        result = self.run_jukebox()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("source=seeded", result.stdout)
        self.assertIn("NAC_NATIVE_JUKEBOX_AUDIO", result.stdout)
        self.assertIn("count=1", result.stdout)
        self.assertIn("NAC_MMS_JUKEBOX_START", result.stdout)

    def test_no_usb_and_no_seeded_tracks_is_inert(self):
        self.install_stubs()
        result = self.run_jukebox()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("NAC_NATIVE_JUKEBOX_NO_USB", result.stdout)
        self.assertNotIn("NAC_MMS_JUKEBOX_START", result.stdout)
        self.assertFalse((self.run / "nac-full/jukebox-armed").exists())

    def test_unowned_mms_fails_closed_without_starting_indexer(self):
        self.install_stubs(owned="false")
        usb = self.media / "4E41-434A"
        usb.mkdir(parents=True)
        (usb / "01-JUKEB.MP3").write_bytes(b"\xff\xfb" + b"0" * 100)
        self.write_mount(usb)
        result = self.run_jukebox()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("NAC_MMS_JUKEBOX_MMS owned=0", result.stdout)
        self.assertIn("NAC_MMS_JUKEBOX_SKIP reason=no_mms_owner", result.stdout)
        self.assertNotIn("NAC_MMS_JUKEBOX_START", result.stdout)
        self.assertFalse((self.run / "nac-full/jukebox-armed").exists())

    def test_unlisted_jukebox_device_is_not_confirmed(self):
        self.install_stubs(list_reply=False)
        usb = self.media / "4E41-434A"
        usb.mkdir(parents=True)
        (usb / "01-JUKEB.MP3").write_bytes(b"\xff\xfb" + b"0" * 100)
        self.write_mount(usb)
        # The media-player stub exits immediately, so the bounded wait breaks
        # as soon as kill -0 fails.
        result = self.run_jukebox()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("NAC_MMS_JUKEBOX_UNCONFIRMED", result.stdout)

    def test_skips_non_media_mounted_block_device(self):
        self.install_stubs()
        self.proc.mkdir(exist_ok=True)
        (self.proc / "mounts").write_text(
            "/dev/sda /Data/mnt-wt ext4 rw,relatime 0 0\n")
        # Simulate the real helper check directly (host /sys/block has no sda).
        script = (
            "media_root=" + str(self.media) + "\n"
            "proc_root=" + str(self.proc) + "\n"
            + GUEST.read_text()[
                GUEST.read_text().index("device_mounted_non_media() {"):
                GUEST.read_text().index("\njukebox_mms_owned()")
            ]
            + "\ndevice_mounted_non_media /dev/sda && echo SKIP_SDA || echo MOUNT_SDA\n"
            + "device_mounted_non_media /dev/sdb && echo SKIP_SDB || echo MOUNT_SDB\n"
        )
        res = subprocess.run(["sh", "-c", script], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(res.stdout.splitlines(), ["SKIP_SDA", "MOUNT_SDB"])

    def test_prepares_mms_dirs_and_runs_indexer_as_media_when_available(self):
        self.install_stubs()
        chown_log = self.tmp / "chown.log"
        chmod_log = self.tmp / "chmod.log"
        su_log = self.tmp / "su.log"
        self.write_stub("id", 'test "$1" = media && exit 0; exit 1\n')
        self.write_stub("chown", f'echo "$*" >> "{chown_log}"\nexit 0\n')
        self.write_stub("chmod", f'echo "$*" >> "{chmod_log}"\nexit 0\n')
        self.write_stub(
            "su",
            f'echo "$*" >> "{su_log}"\n'
            'while [ "$#" -gt 0 ]; do\n'
            '  if [ "$1" = "-c" ]; then exec /bin/sh -c "$2"; fi\n'
            '  shift\n'
            'done\n'
            'exit 1\n',
        )
        seeded = self.media / "datastore_rw/jukebox/artist"
        seeded.mkdir(parents=True)
        (seeded / "track.mp3").write_bytes(b"\xff\xfb" + b"0" * 100)
        existing_db = self.tmp / "var/lib/mms/jukebox.db"
        existing_db.parent.mkdir(parents=True, exist_ok=True)
        existing_db.write_bytes(b"SQLite format 3\x00")
        result = self.run_jukebox(
            NAC_NATIVE_ID=str(self.bin / "id"),
            NAC_NATIVE_CHOWN=str(self.bin / "chown"),
            NAC_NATIVE_CHMOD=str(self.bin / "chmod"),
            NAC_NATIVE_SU=str(self.bin / "su"),
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("NAC_MMS_JUKEBOX_USER user=media", result.stdout)
        self.assertIn("umask 007;", su_log.read_text())
        self.assertIn("-s /bin/sh media -c", su_log.read_text())
        self.assertIn("media:media", chown_log.read_text())
        self.assertIn(str(existing_db), chown_log.read_text())
        self.assertIn("0770 " + str(self.tmp / "var/lib/mms"), chmod_log.read_text())
        self.assertIn("2770 " + str(self.tmpdir / "mms"), chmod_log.read_text())
        self.assertIn("0660 " + str(existing_db), chmod_log.read_text())


class JukeboxUnitAndLauncherTests(unittest.TestCase):
    def test_units_wire_the_observer_and_mms_env(self):
        unit = (NATIVE_DIR / "nac-jukebox-observe.service").read_text()
        self.assertIn("After=nac-prepare.service nac-native-jukebox.service", unit)
        self.assertIn("ConditionPathExists=/run/nac-full/jukebox-armed", unit)
        self.assertIn("ConditionPathExists=/run/nac-full/nac-jukebox-observe.sh", unit)
        self.assertIn("ConditionPathExists=/run/nac-full/nac-jukebox-count", unit)
        self.assertIn("ExecStart=/bin/sh /run/nac-full/nac-jukebox-observe.sh", unit)
        self.assertIn("WantedBy=nac-full-os.target", unit)
        jukebox_unit = (NATIVE_DIR / "nac-native-jukebox.service").read_text()
        self.assertIn("After=nac-prepare.service mms.service", jukebox_unit)
        self.assertIn("Wants=mms.service", jukebox_unit)
        self.assertIn("TimeoutStartSec=300s", jukebox_unit)
        mms = (NATIVE_DIR / "mms.conf").read_text()
        self.assertIn("PermissionsStartOnly=true", mms)
        self.assertIn("UMask=007", mms)
        self.assertIn("chown media:media /var/lib/mms /tmp/mms /tmp/oip-media", mms)
        self.assertIn("chmod 0770 /var/lib/mms", mms)
        self.assertIn("chmod 2770 /tmp/mms /tmp/oip-media", mms)
        self.assertIn("WatchdogSec=0", mms)
        self.assertIn("DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket", mms)
        target = (NATIVE_DIR / "nac-full-os.conf").read_text()
        self.assertIn("nac-jukebox-observe.service", target)
        default_target = (NATIVE_DIR / "nac-jukebox-os.conf").read_text()
        self.assertIn("nac-native-jukebox.service", default_target)
        self.assertIn("nac-jukebox-observe.service", default_target)

    def test_launcher_stages_jukebox_in_usb_and_default_stock_boots(self):
        text = LAUNCHER.read_text()
        self.assertIn("--name jukebox-count", text)
        self.assertIn("build_jukebox_count.sh", text)
        self.assertIn("NAC_JUKEBOX_COUNT path=", text)
        self.assertIn("NAC_NATIVE_JUKEBOX_OVERLAY cpio=", text)
        self.assertIn("elif [ \"$stock_ui\" = 1 ]", text)
        self.assertIn("nac-jukebox-observe.sh", text)
        self.assertIn("nac-jukebox-observe.service", text)
        self.assertIn("mms.service.d/zz-nac-jukebox.conf", text)
        self.assertIn("nac-jukebox-os.conf", text)

    def test_shell_scripts_pass_syntax_check(self):
        for script in (OBSERVER, GUEST):
            result = subprocess.run(["sh", "-n", str(script)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
