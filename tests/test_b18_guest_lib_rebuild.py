#!/usr/bin/env python3
"""B18: a packed guest lib with a build script must not silently go stale.

``prepare_rt`` packs ``emulator-rt/guest/*.so`` into ``rt.cpio.gz``. Libs that
exist only as committed prebuilts drift from their source: climate-c
(2026-12-09) proved ``NAC_MOCK_VEHICLE_SENSOR_RENAME`` inert in the image
because ``libNacMockVehicle.so`` (sha256 ``81a6a32a...``) predated the source
implementation, and ``prepare_rt`` never rebuilt it.

These tests pin the lib table (every packed lib that has a build script must be
listed), the marker contract (each marker is really implemented by its source),
and the rebuild-if-stale decision (fresh libs are untouched, stale/always ones
are rebuilt and re-verified). Host only: no QEMU, no firmware build.
"""
import contextlib
import hashlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

try:
    import prepare_rt
except FileNotFoundError:
    # prepare_rt reads the pinned firmware (busybox) at import time.
    prepare_rt = None

# lib -> (build script, always rebuild). Pinned so dropping an entry fails.
EXPECTED = {
    "libNacMockVehicle.so": ("build_mock_vehicle.sh", True),
    "libNacRadioMock.so": ("build_nac_radio_mock.sh", False),
    "libNacStatuslineForce.so": ("build_statusline_force.sh", False),
    "libNacStrlenGuard.so": ("build_strlen_guard.sh", False),
    "services.d/libNacShmShow.so": ("build_nac_shm_show.sh", False),
}

PREPARE = ROOT / "tools" / "prepare_rt.py"


def _entries():
    return prepare_rt.GUEST_LIB_BUILDS


def _write_lib(guest, lib, marker):
    path = guest / lib
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\x7fELF fake " + marker.encode() + b"\0")


class FakeRun:
    """Stand-in for subprocess.run that records scripts and rewrites libs."""

    def __init__(self, guest, write_marker=True):
        self.guest = guest
        self.write_marker = write_marker
        self.calls = []
        self.script_to_lib = {script: lib
                              for lib, script, _s, _m, _a in _entries()}
        self.markers = {lib: marker
                        for lib, _s, _src, marker, _a in _entries()}

    def __call__(self, argv, **kwargs):
        script = Path(argv[1]).name
        self.calls.append(script)
        if self.write_marker:
            lib = self.script_to_lib[script]
            _write_lib(self.guest, lib, self.markers[lib])
        return subprocess.CompletedProcess(argv, 0, "", "")


@unittest.skipIf(prepare_rt is None,
                 "prepare_rt imports the pinned firmware tree")
class GuestLibTableTest(unittest.TestCase):
    def test_every_packed_lib_with_a_build_script_is_listed(self):
        table = {lib: (script, always)
                 for lib, script, _src, _marker, always in _entries()}
        self.assertEqual(table, EXPECTED)

    def test_markers_are_source_implemented(self):
        for lib, _script, source, marker, _always in _entries():
            src = ROOT / "emulator-rt/guest-src" / source
            self.assertTrue(src.is_file(), f"{lib}: missing source {source}")
            self.assertIn(marker, src.read_text(errors="replace"),
                          f"{lib}: {source} no longer implements {marker}; "
                          "the staleness check would pass vacuously")

    def test_build_scripts_exist(self):
        for lib, script, _src, _marker, _always in _entries():
            self.assertTrue((ROOT / "emulator-rt/guest-src" / script).is_file(),
                            f"{lib}: missing {script}")


@unittest.skipIf(prepare_rt is None,
                 "prepare_rt imports the pinned firmware tree")
class StalenessCheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.guest = Path(self.tmp.name)
        for lib, _s, _src, marker, _a in _entries():
            _write_lib(self.guest, lib, marker)

    def tearDown(self):
        self.tmp.cleanup()

    def check(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = prepare_rt.check_guest_libs(self.guest)
        return rc, out.getvalue()

    def test_fresh_tree_passes(self):
        rc, out = self.check()
        self.assertEqual(rc, 0, out)
        self.assertIn("all fresh", out)

    def test_hidden_marker_is_reported_stale(self):
        # simulate a .so built before the source implemented the knob
        _write_lib(self.guest, "libNacMockVehicle.so", "SOMETHING_ELSE")
        rc, out = self.check()
        self.assertEqual(rc, 1, out)
        self.assertIn("GUEST_LIB_STALE libNacMockVehicle.so", out)
        self.assertIn("NAC_MOCK_VEHICLE_SENSOR_RENAME", out)
        self.assertNotIn("GUEST_LIB_STALE libNacRadioMock.so", out)

    def test_missing_lib_is_reported_stale(self):
        (self.guest / "libNacRadioMock.so").unlink()
        rc, out = self.check()
        self.assertEqual(rc, 1, out)
        self.assertIn("GUEST_LIB_STALE libNacRadioMock.so", out)

    def test_marker_removed_from_source_is_reported(self):
        entries = (("libNacMockVehicle.so", "build_mock_vehicle.sh",
                    "nac_mock_vehicle.c", "NO_SUCH_MARKER_EVER", True),)
        problems = prepare_rt.guest_lib_problems(self.guest, entries)
        self.assertEqual(len(problems), 1)
        self.assertIn("marker not implemented", problems[0][2])


@unittest.skipIf(prepare_rt is None,
                 "prepare_rt imports the pinned firmware tree")
class RebuildDecisionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.guest = Path(self.tmp.name)
        for lib, _s, _src, marker, _a in _entries():
            _write_lib(self.guest, lib, marker)

    def tearDown(self):
        self.tmp.cleanup()

    def build(self, run):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            prepare_rt.build_guest_libs(self.guest, run=run)
        return out.getvalue()

    def test_fresh_tree_still_rebuilds_only_always_entries(self):
        run = FakeRun(self.guest)
        self.build(run)
        self.assertEqual(run.calls, ["build_mock_vehicle.sh"])

    def test_stale_lib_is_rebuilt_but_fresh_ones_are_not(self):
        _write_lib(self.guest, "libNacRadioMock.so", "OLD_BUILD")
        run = FakeRun(self.guest)
        self.build(run)
        self.assertEqual(run.calls,
                         ["build_mock_vehicle.sh", "build_nac_radio_mock.sh"])

    def test_rebuild_without_the_marker_fails_closed(self):
        _write_lib(self.guest, "libNacRadioMock.so", "OLD_BUILD")
        run = FakeRun(self.guest, write_marker=False)
        with self.assertRaises(SystemExit) as caught:
            self.build(run)
        self.assertIn("still lacks", str(caught.exception))
        self.assertEqual(run.calls,
                         ["build_mock_vehicle.sh", "build_nac_radio_mock.sh"])

    def test_failing_script_aborts_the_payload_build(self):
        _write_lib(self.guest, "libNacRadioMock.so", "OLD_BUILD")

        def failing(argv, **kwargs):
            return subprocess.CompletedProcess(argv, 1, "boom", "bad")

        with self.assertRaises(SystemExit) as caught:
            self.build(failing)
        self.assertIn("guest lib build failed", str(caught.exception))


class CliDispatchTest(unittest.TestCase):
    def test_check_runs_before_any_build_or_pack(self):
        text = PREPARE.read_text()
        check = text.index("if '--check' in sys.argv:")
        # rindex: the last "run_all()" is the __main__ call, not the def
        self.assertLess(check, text.rindex("run_all()"),
                        "--check must exit before the payload build")
        self.assertLess(check, text.index("'--bridge-only' in sys.argv"),
                        "--check must not take the build lock")


class BuildScriptCheckTest(unittest.TestCase):
    """build_mock_vehicle.sh --check: offline, never writes the tracked lib."""

    SCRIPT = ROOT / "emulator-rt/guest-src/build_mock_vehicle.sh"
    TRACKED = ROOT / "emulator-rt/guest/libNacMockVehicle.so"
    ZIG = ROOT / "tools/zig/zig"
    ROOTFS = ROOT / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"

    def test_check_builds_to_tmp_and_never_touches_the_tracked_lib(self):
        if not self.ZIG.is_file() or not (self.ROOTFS / "lib/libc.so.6").is_file():
            self.skipTest("needs tools/zig and the pinned firmware rootfs")
        before = hashlib.sha256(self.TRACKED.read_bytes()).hexdigest()
        r = subprocess.run(["sh", str(self.SCRIPT), "--check"],
                           capture_output=True, text=True, timeout=300)
        # 0 = tracked .so is the current source build, 3 = prepare_rt must
        # rebuild the image. Anything else is a build failure.
        self.assertIn(r.returncode, (0, 3), r.stderr[-2000:])
        self.assertIn("build_mock_vehicle: rebuilt=", r.stdout)
        self.assertEqual(hashlib.sha256(self.TRACKED.read_bytes()).hexdigest(),
                         before, "--check must never write the tracked .so")

    def test_check_mode_guards_the_source_markers(self):
        script = self.SCRIPT.read_text()
        for marker in ("NAC_MOCK_VEHICLE_SENSOR_RENAME",
                       "NAC_MOCK_VEHICLE_SENSOR_RENAME_ARMED"):
            self.assertIn(marker, script)
        self.assertIn("exit 3", script)


if __name__ == "__main__":
    unittest.main()
