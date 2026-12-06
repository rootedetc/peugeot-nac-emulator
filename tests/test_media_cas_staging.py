"""Offline contract tests for the Media CAS data fixture staging.

The development-time fixture (tools/media_cas_fixture.py) is packed by
tools/prepare_rt.py under /nac/assets/media-cas/; the guest tile launcher
copies it to /var/lib/mms/<device>.db before MediaApp starts when
NAC_TILE_MEDIA_CAS=1. These tests pin that wiring and the staging markers
without QEMU or a guest.
"""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "emulator-rt/guest/nac-tile-apps.sh"
PREPARE = ROOT / "tools/prepare_rt.py"
WITNESS = ROOT / "tools/six_tile_witness.py"
STAT_SPY = ROOT / "emulator-rt/guest-src/nac_stat_spy.c"
QEMU_RT3 = ROOT / "tools/qemu_rt3.py"


class StagingWiringTest(unittest.TestCase):
    def test_launcher_has_the_opt_in_hook(self):
        src = LAUNCHER.read_text()
        self.assertIn("stage_media_cas()", src)
        self.assertIn("NAC_TILE_MEDIA_CAS", src)
        self.assertIn("NAC_MEDIA_CAS_FIXTURE_READY path=", src)
        self.assertIn("media) stage_media_cas ;;", src)
        self.assertIn("media) start_media_provider ;;", src)

    def test_launcher_preloads_the_stat_spy_for_tiles_on_request(self):
        src = LAUNCHER.read_text()
        self.assertIn("NAC_TILE_STAT_SPY_PRELOAD", src)
        self.assertIn('NAC_TILE_STAT_SPY:-0', src)

    def test_stat_spy_watches_the_cas_directory(self):
        src = STAT_SPY.read_text()
        self.assertIn('strstr(path, "/var/lib/mms")', src)
        self.assertIn('strstr(path, "jukebox")', src)
        # narrow mode: log only the CAS path, so the tile app's own resource
        # table polling cannot flood the app log and evict the bridge marker
        self.assertIn('getenv("NAC_STAT_SPY_MEDIA")', src)
        self.assertIn("NAC_STAT_SPY_MEDIA", LAUNCHER.read_text())

    def test_prepare_rt_packs_the_fixture(self):
        src = PREPARE.read_text()
        self.assertIn("stage_media_cas_fixture()", src)
        self.assertIn("NAC_MEDIA_CAS_FIXTURE_PACKED", src)
        self.assertIn("nac/assets/media-cas", src)

    def test_witness_records_the_media_data_observations(self):
        src = WITNESS.read_text()
        self.assertIn("def media_cas_facts", src)
        self.assertIn("NAC_MEDIA_CAS_FIXTURE_READY", src)
        self.assertIn("NAC_STAT_SPY", src)
        # observational only: the fail-closed OPEN verdict must not consume it
        open_verdict = src.split("def open_verdict", 1)[1].split(
            "def console_block", 1)[0]
        self.assertNotIn("cas", open_verdict)
        # The SOURCES interaction is opt-in and captured, not scored. The
        # click is env-overridable so a screenshot can re-target it; the
        # defaults hit the shipped source label (run4's 1420 hit the gap).
        self.assertIn("SIX_MEDIA_SOURCES", src)
        self.assertIn("SIX_MEDIA_SOURCES_X", src)
        self.assertIn("SIX_MEDIA_SOURCES_Y", src)
        self.assertIn("'1490'", src)
        self.assertIn("'672'", src)
        self.assertIn("frame_sources", src)

    def test_qemu_rt3_forwards_the_media_data_knobs(self):
        """Run1 measured fixture_ready=false: the host knobs never reached the
        guest because they were absent from the env forwarding lists."""
        src = QEMU_RT3.read_text()
        for name in ("NAC_TILE_MEDIA_CAS", "NAC_TILE_MEDIA_CAS_SRC",
                     "NAC_TILE_MEDIA_CAS_DIR", "NAC_TILE_STAT_SPY",
                     "NAC_MMS_MOCK_DEVICE", "NAC_MMS_MOCK_TRACKS",
                     "NAC_MMS_MOCK_ALBUM", "NAC_MMS_MOCK_ARTIST",
                     "NAC_MMS_MOCK_ACTIVE_DEVICE", "NAC_MMS_MOCK_DEVICE_TYPE"):
            self.assertIn("'%s'" % name, src, name)
        self.assertIn("'NAC_MMS_MOCK_'", src)


class StagingRuntimeTest(unittest.TestCase):
    def _stage(self, *, switch: str, with_source: bool, device=None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        src_dir = base / "assets/media-cas"
        src_dir.mkdir(parents=True)
        if with_source:
            (src_dir / "jukebox.db").write_bytes(b"sqlite-fixture-bytes")
            (src_dir / "jukebox.manifest.txt").write_text(
                "NAC_MEDIA_CAS_MANIFEST 1\nrows=7\n")
        dst = base / "var/lib/mms"
        env = dict(os.environ)
        env.update({
            "NAC_TILE_LIB_ONLY": "1",
            "NAC_TILE_MEDIA_CAS": switch,
            "NAC_TILE_MEDIA_CAS_SRC": str(src_dir),
            "NAC_TILE_MEDIA_CAS_DIR": str(dst),
        })
        if device is not None:
            env["NAC_MMS_MOCK_DEVICE"] = device
        script = f'. "{LAUNCHER}"\nstage_media_cas\n'
        out = subprocess.run(["sh", "-c", script], env=env,
                             capture_output=True, text=True, timeout=30)
        return out, dst, base

    def test_off_switch_is_inert(self):
        out, dst, _ = self._stage(switch="0", with_source=True)
        self.assertIn("NAC_MEDIA_CAS_FIXTURE_OFF", out.stdout)
        self.assertFalse(dst.exists())

    def test_missing_fixture_is_labelled(self):
        out, dst, _ = self._stage(switch="1", with_source=False)
        self.assertIn("NAC_MEDIA_CAS_FIXTURE_MISSING", out.stdout)

    def test_ready_copies_the_shipped_reader_path(self):
        out, dst, _ = self._stage(switch="1", with_source=True)
        self.assertIn("NAC_MEDIA_CAS_FIXTURE_READY path=", out.stdout)
        target = dst / "jukebox.db"
        self.assertEqual(target.read_bytes(), b"sqlite-fixture-bytes")
        self.assertIn(str(target), out.stdout)

    def test_mock_device_gets_its_own_db_name_too(self):
        out, dst, _ = self._stage(switch="1", with_source=True,
                                  device="USBMassStorage")
        self.assertIn("path=" + str(dst / "jukebox.db"), out.stdout)
        self.assertIn("path=" + str(dst / "USBMassStorage.db"), out.stdout)
        self.assertTrue((dst / "USBMassStorage.db").is_file())


if __name__ == "__main__":
    unittest.main()
