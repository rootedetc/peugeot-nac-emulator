#!/usr/bin/env python3
"""Offline tests for the nav run3 package (no QEMU, no guest run).

Three questions run2 left open, each turned into something a host test can
falsify:

1. CRASH PC.  nav-holder-run2 died rc=139 with NO `NAC_RT_CRASH` line, because
   `NAC_RT_CRASH_PRELOAD=1` only reached the tiles launched by `start_one` while
   NavKitApp is launched by `start_nav_stack`.  These tests pin the wiring: the
   switch reaches NavKitApp's LD_PRELOAD first, a missing .so is loud, and the
   switch travels the diag-env key list (on-demand lane) and the qemu_rt3
   allow-list (host env).

2. TAS_RANGE.  The retired private copy re-encoded one `bl` into a slab in the
   preload.  An A32 `bl` reaches +/-32 MB; the guest loader maps preloads about
   a GiB away (libNacStreamBridge.so at 0x76ee5000, evidence/w6-app-home-dbg11),
   so the encode cannot exist and the trace refused.  The arithmetic is pinned
   here, together with the fact that the retired harness's own slab placement
   (next to the library) is what hid the bug.

3. MUTEX OFFSET.  nav-holder-run2 reported `mutex_off=0x40`, which was the
   shim's own constant echoed back -- not a measurement.  The pinned image puts
   the object's mutex at +0x38 in the ctor and in the gate body.  The words are
   re-read from the image here, so a firmware change fails loudly.

Everything here is READ-ONLY analysis plus shell/Python parsing.  Nothing in
this file proves a runtime value; the gated run does.
"""
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import firmware_assets  # noqa: E402

LAUNCHER = ROOT / "emulator-rt/guest/nac-tile-apps.sh"
DIAG = ROOT / "emulator-rt/guest/nac-tile-diag-env.sh"
EVIDENCE = ROOT / "emulator-rt/guest/nac-evidence.sh"
QEMU_RT = ROOT / "tools/qemu_rt3.py"
C_SRC = ROOT / "emulator-rt/guest-src/nac_nav_holder_bind.c"
HARNESS = ROOT / "tests/nav_gate_trace_harness.c"
NOTE = ROOT / "notes/nav-holder-run-2026-12-07.md"

# The image lives in the gitignored firmware tree; resolve it through
# NAC_ASSETS first (tools/firmware_assets.py) so the offsets verify in
# secondary worktrees too. The image is never written by any of this.
IMAGE_REL = ("firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
             "/usr/lib/navkit/libNavKit.NDS.so")
IMAGE_SHA256 = "ff996fbea0c7b42dcdf6fb3384eef885b2b69f5c130c6e42969ff762fad3950e"
IMAGE_VA = 0x37970000

# the measured load base of a guest preload (libNacStreamBridge.so crash report)
PRELOAD_BASE = 0x76EE5000
ARM_BL_LIMIT = 0x02000000  # signed 24-bit word offset == +/-32 MiB


def start_nav_stack() -> str:
    src = LAUNCHER.read_text()
    i = src.index("start_nav_stack() {")
    return src[i:src.index("\nstart_cea_stack() {", i)]


def image_path() -> Path:
    return firmware_assets.require(IMAGE_REL)


def word(va: int) -> int:
    off = va - IMAGE_VA
    with image_path().open("rb") as f:
        f.seek(off)
        b = f.read(4)
    return int.from_bytes(b, "little")


def bl_reach(at: int, target: int) -> bool:
    rel = target - (at + 8)
    return -ARM_BL_LIMIT <= rel < ARM_BL_LIMIT


class CrashReporterWiringTest(unittest.TestCase):
    """NAC_RT_CRASH_PRELOAD=1 must reach NavKitApp, not only the tiles."""

    def test_navkit_launch_adds_the_reporter(self):
        body = start_nav_stack()
        self.assertIn('NAC_RT_CRASH_PRELOAD:-0}" = 1', body)
        self.assertIn("/libNacCrash.so", body)
        # first in the preload list, so it installs before the shipped libs
        self.assertIn(':${nac_ld#*=}"', body)
        self.assertIn("NAC_TILE_NAV_CRASH bind=preload", body)
        # NavKitApp's own launch lines must carry the composed list
        self.assertIn('$nac_ld', body)

    def test_switch_on_but_unpacked_is_loud(self):
        body = start_nav_stack()
        self.assertIn("NAC_TILE_NAV_CRASH_MISSING switch=1", body)

    def test_switch_is_off_by_default(self):
        body = start_nav_stack()
        # guarded: without the switch no reporter path is taken
        self.assertIn('[ "${NAC_RT_CRASH_PRELOAD:-0}" = 1 ]', body)

    def test_switch_travels_the_diag_env_key_list(self):
        src = DIAG.read_text()
        self.assertIn("printf 'NAC_RT_CRASH_PRELOAD=%s\\n'", src)
        self.assertIn("export NAC_RT_NAV_HOLDER_BIND NAC_RT_NAV_HOLDER_TRACE "
                      "NAC_RT_CRASH_PRELOAD", src)

    def test_switch_is_forwarded_from_the_host_env(self):
        src = QEMU_RT.read_text()
        # NAC_RT_CRASH_PRELOAD is NAC_RT_-prefixed: the generic NAC_RT_ loop
        # forwards it.  Pin that this lane has not switched to an allow-list.
        self.assertIn("key = 'NAC_RT_' + name", src)

    def test_mode_bit_does_not_hardcode_a_second_preload(self):
        """The reporter must extend the existing list, never replace it."""
        body = start_nav_stack()
        self.assertNotIn('nac_ld="LD_PRELOAD=$NAC_DIR/libNacCrash.so"',
                         body.replace(
                             'nac_ld="LD_PRELOAD=$NAC_DIR/libNacCrash.so"\n        fi',
                             'x'))

    def test_evidence_readout_names_the_absence(self):
        src = EVIDENCE.read_text()
        self.assertIn("SIX_NAV_CRASH_PRELOAD_LINES", src)
        self.assertIn("NO_CRASH_LINE", src)
        # absence must never be read as "the app survived"
        self.assertIn("NAC_RT_CRASH sig=", src)


class BranchRangeTest(unittest.TestCase):
    """The arithmetic behind run2's tas_range / this package's tracer_range."""

    def test_worked_example_reaches_32mib(self):
        # imm24 is a WORD offset from PC+8: the last encodable target is
        # (at+8) + 0x1fffffc, the first unencodable one (at+8) + 0x2000000.
        at = 0x3823a144
        self.assertTrue(bl_reach(at, at + 8 + 0x01FFFFFC))
        self.assertFalse(bl_reach(at, at + 8 + 0x02000000))
        self.assertTrue(bl_reach(at, at + 8 - 0x02000000))
        self.assertFalse(bl_reach(at, at + 8 - 0x02000004))

    def test_measured_preload_is_out_of_reach(self):
        for site in (0x3823A144, 0x3824FD04):
            self.assertFalse(bl_reach(site, PRELOAD_BASE),
                             f"site {site:#x} unexpectedly reaches a preload")
        span = PRELOAD_BASE - 0x3823A144
        self.assertEqual(span, 0x3ECA_AEBC)
        self.assertGreater(span, 973 * 1024 * 1024)

    def test_retired_copy_placement_is_what_hid_it(self):
        # the retired harness put the slab at 0x38000000 (next to the library),
        # where the retarget DOES encode -- which is why its green run told
        # nothing about the guest.
        slab = 0x38000000 + 0x1c
        self.assertTrue(bl_reach(slab, 0x38239638))

    def test_shim_refuses_instead_of_patching_blind(self):
        src = C_SRC.read_text()
        # the one-word redirect is still a checked encode, not a raw write
        self.assertIn("if (!w) { why = \"tracer_range\"; break; }", src)
        self.assertIn("if (!nw) return \"tas_range\";", src)
        # and the words the answer depends on are checked first
        self.assertIn("static const char *check_body(ulong bias)", src)
        self.assertIn("if (!why) why = check_body(bias);", src)

    def test_harness_pins_the_refusal(self):
        src = HARNESS.read_text()
        self.assertIn("refused ok", src)
        # the measured preload base is the one the crash report recorded
        self.assertIn("0x76ee5000", src)


class MutexOffsetTest(unittest.TestCase):
    """0x38, from the image, in both the ctor and the gate body."""

    @classmethod
    def setUpClass(cls):
        import hashlib
        if not image_path().is_file():
            raise unittest.SkipTest(
                'libNavKit.NDS.so absent (gitignored firmware tree): set '
                'NAC_ASSETS to the pinned checkout (see ASSETS.md)')
        h = hashlib.sha256(image_path().read_bytes()).hexdigest()
        assert h == IMAGE_SHA256, f"libNavKit.NDS.so sha256 changed: {h}"

    def test_gate_body_builds_its_lock_object_at_0x38(self):
        # 0x3823a150 `add r6,r0,#56`
        self.assertEqual(word(0x3823A150), 0xE2806038)

    def test_ctor_builds_its_member_at_0x38(self):
        # 0x3819d574 `str r1,[r6],#52` with r6 = this+0x38
        self.assertEqual(word(0x3819D574), 0xE4861000 | 0x34)
        # 0x3819d584 `add r9,r4,#60`: the member constructor on this+0x3c
        self.assertTrue(word(0x3819D584) == 0xE284903C)

    def test_ctor_vptr_words_are_written_before_the_member(self):
        # `str lr/r2/r3, [r4, #0x34/#0x3c/#0x44]` -- unindexed stores by their
        # U bit (bit 23 clear = subtract) and their Rn/r-encoding
        for va, expect in ((0x3819D5BC, 0xE584E034), (0x3819D5C0, 0xE584203C),
                           (0x3819D5C4, 0xE5843044)):
            self.assertEqual(word(va), expect,
                             f"{va:#x} is not str r?, [r4, #off]")

    def test_shim_constant_is_the_measured_one(self):
        src = C_SRC.read_text()
        self.assertIn("#define FX_MUTEX   0x38", src)
        self.assertIn("#define NAVKIT_GATE_MUTEX_OFF 0x38", src)
        self.assertIn("#define NAVKIT_CTOR_MUTEX_OFF 0x38", src)
        self.assertNotIn("#define FX_MUTEX   0x40", src)

    def test_trace_probe_matches_the_ctor_offset(self):
        src = C_SRC.read_text()
        self.assertIn("mutex_roundtrip(self + FX_MUTEX)", src)


class Run3PlanTest(unittest.TestCase):
    """The note must carry the command and the verdict table a lead can read."""

    def test_run3_section_exists_with_the_gated_command(self):
        src = NOTE.read_text()
        self.assertIn("## 8. Run 3", src)
        for needle in ("NAC_QEMU_SLOTS=10", "NAC_QEMU_SLOT_PREF=",
                       "NAC_QEMU=$HOME/nac-owner-map-w4/qemu-owner-map.sh",
                       "SIX_TILES=nav", "NAC_RT_NAV_HOLDER_BIND=1",
                       "NAC_RT_NAV_HOLDER_TRACE=pers",
                       "NAC_RT_CRASH_PRELOAD=1",
                       "sh tools/qemu_gate.sh"):
            self.assertIn(needle, src)

    def test_verdict_table_covers_the_three_outcomes(self):
        src = NOTE.read_text()
        low = src.lower()
        self.assertIn("gate passed", low)
        self.assertIn("harness bug, not app", low)
        self.assertIn("new crash pc named", low)
        self.assertIn("that address is the next re target", low)

    def test_no_claim_and_invariants(self):
        src = NOTE.read_text()
        for needle in ("vehicle_tested=false", "installable=false",
                       "installability_verified=false"):
            self.assertIn(needle, src)


if __name__ == "__main__":
    unittest.main()
