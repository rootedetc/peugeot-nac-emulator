#!/usr/bin/env python3
"""Prove the run4 fix's invariants OFFLINE (no QEMU, no guest).

Two independent parts, both read-only against the pinned library:

A. THE WART, REPRODUCED.  `tests/nav_wart_mutation.c` models the 24-byte
   guest mutex at object+0x38 and does what nav run3's build_fixture() did --
   init, then write the "vptr" words at +0x34/+0x3e/+0x44 over it -- and shows
   the lock round trip answers EINVAL (22: run3's `mutex_roundtrip=22`); the
   fixed order leaves the mutex words untouched (round trip 0).

B. THE REAL GUEST SOURCE.  `tests/nav_fixture_harness.c` includes
   emulator-rt/guest-src/nac_nav_holder_bind.c with -DNAC_NAV_HOLDER_TEST and
     * re-reads the observer consumer's words (0x38f8b220..0x38f8b2dc) from the
       pinned libNavKit.NDS.so and fails if any differs from the constants the
       shim logs use (SKIPped when the image is not in this worktree);
     * runs the guest's own build_fixture() on the HOST libpthread (the same
       source, host ABI) and asserts the mutex survives it;
     * prints the SHAPE / SHAPE_GUESS / FIXTURE markers, and the test checks
       their keys agree (one FX_MUTEX constant, one 0x38).

Nothing here is a runtime value: the gated slot run is the only proof.
"""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
C_SRC = ROOT / "emulator-rt/guest-src/nac_nav_holder_bind.c"
WART = ROOT / "tests/nav_wart_mutation.c"
HARNESS = ROOT / "tests/nav_fixture_harness.c"
FW = ROOT / ("firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/"
             "usr/lib/navkit/libNavKit.NDS.so")
# the image also lives in the main checkout when this worktree has none
FW_ALT = Path("/Users/marko/Documents/peugeot").joinpath(
    "firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/"
    "usr/lib/navkit/libNavKit.NDS.so")


def cc():
    c = shutil.which("cc")
    if not c:
        raise unittest.SkipTest("no host cc")
    return c


def image():
    for p in (FW, FW_ALT):
        if p.is_file():
            return p
    return None


class WartMutationTest(unittest.TestCase):
    """run3's roundtrip=22, reproduced and fixed in one program."""

    def test_old_order_einval_new_order_zero(self):
        tmp = Path(tempfile.mkdtemp())
        exe = tmp / "wart"
        r = subprocess.run([cc(), "-O1", "-Wall", str(WART), "-o", str(exe)],
                           capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        r = subprocess.run([str(exe)], capture_output=True, text=True,
                           timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        vals = dict(t.split("=", 1) for t in r.stdout.split() if "=" in t)
        self.assertEqual(vals["old_roundtrip"], "22",
                         "run3's number must be EINVAL in this model")
        self.assertEqual(vals["new_roundtrip"], "0")
        self.assertEqual(vals["w44_after"], "0x76f20df0",
                         "the old build wrote a pointer into the mutex")
        self.assertEqual(vals["w34"], "0x0")
        self.assertEqual(vals["off"], "0x38")
        self.assertIn("00000000 00000000 00000000 00000000 00000000 00000000",
                      r.stdout, "the model's init must be all-zero words")
        self.assertIn("old_mutex_after=", r.stdout)


class FixtureHarnessTest(unittest.TestCase):
    """the real guest source, host-built, against the pinned image."""

    @classmethod
    def setUpClass(cls):
        img = image()
        if not img:
            raise unittest.SkipTest("pinned libNavKit.NDS.so not present")
        cls.img = img
        cls.tmp = Path(tempfile.mkdtemp())
        cls.exe = cls.tmp / "fx"
        r = subprocess.run(
            [cc(), "-DNAC_NAV_HOLDER_TEST", "-I",
             str(ROOT / "emulator-rt/guest-src"), str(HARNESS), "-o",
             str(cls.exe)], capture_output=True, text=True, timeout=180)
        if r.returncode != 0:
            raise AssertionError(r.stdout + r.stderr)

    def run_harness(self):
        return subprocess.run([str(self.exe), str(self.img)],
                              capture_output=True, text=True, timeout=120)

    def test_shipped_words_survive_the_read(self):
        r = self.run_harness()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        txt = r.stdout
        for name in ("consumer_w14_observer_word", "consumer_w40_dependency_store",
                     "consumer_w38_vptr_over_mutex", "consumer_w3c_faulting_load",
                     "gate_add_r6_r0_38", "consumer_passes_this34"):
            self.assertRegex(txt, r"PASS %s va=0x[0-9a-f]+" % name, txt)
        self.assertNotIn("FAIL", txt)
        self.assertIn("PASS consumer_words rc=ok", txt)

    def test_guest_fixture_builds_and_the_mutex_survives(self):
        r = self.run_harness()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        txt = r.stdout
        self.assertIn("PASS build_fixture rc=1", txt)
        self.assertIn("PASS second_roundtrip rc=0", txt)
        self.assertIn("PASS word_v34_is_zero w=0x0", txt)
        self.assertIn("fails=0", txt)
        self.assertIn("match_location34=1", txt)
        self.assertIn("match_location34=0", txt)
        self.assertEqual(txt.count("refused=not_our_block"), 5)
        # the markers the console must carry in run4
        shape = [l for l in txt.splitlines() if "NAC_NAV_HOLDER SHAPE " in l]
        guess = [l for l in txt.splitlines()
                 if "NAC_NAV_HOLDER SHAPE_GUESS " in l]
        fix = [l for l in txt.splitlines() if "NAC_NAV_HOLDER FIXTURE " in l]
        self.assertTrue(shape and guess and fix, txt)
        kv = dict(t.split("=", 1) for t in shape[0].split() if "=" in t)
        self.assertEqual(kv["mutex_off"], "0x38")
        self.assertEqual(kv["ctor_mutex_off"], "0x38")
        self.assertEqual(kv["abi_mutex_off"], "0x38")
        self.assertEqual(kv["size"], "0x68")
        gk = dict(t.split("=", 1) for t in guess[0].split() if "=" in t)
        self.assertEqual(gk["ext_ctor"], "0x38f8b22c")
        self.assertEqual(gk["vptr_off"], "0x38")
        self.assertEqual(gk["mutex"], "0x38")
        self.assertEqual(gk["vptr_word"], "0xe5843038")
        self.assertEqual(gk["zeroes_mutex"], "0")
        fk = dict(t.split("=", 1) for t in fix[0].split() if "=" in t)
        self.assertEqual(fk["mutex_roundtrip"], "0")
        self.assertEqual(fk["errno_name"], "0")


class SourceShapeTest(unittest.TestCase):
    """the fix, as source facts (the part a guest build must not undo)."""

    def setUp(self):
        self.src = C_SRC.read_text()

    def _fixture_body(self):
        """the build_fixture() source text (a line scan, so no literal
        arithmetic can be mangled by the editor)"""
        lines = self.src.splitlines(True)
        start = next(i for i, l in enumerate(lines)
                     if l.startswith("static int build_fixture(void)"))
        end = next(i for i, l in enumerate(lines) if i > start
                   and "trampoline is assembly" in l)
        return "".join(lines[start:end])


    def test_no_vptr_words_are_written_over_the_mutex(self):
        self.assertNotIn("FX_V3CW", self.src)
        self.assertNotIn("FX_V44W", self.src)
        body = self._fixture_body()
        self.assertNotIn("(volatile u32 *)(o + FX_MUTEX)", body)
        # the only vptr-word writes are the two base words at +0x00/+0x04
        self.assertEqual(body.count("(u32)(ulong)g_fixture_vt;"), 2, body)
        self.assertIn("(volatile u32 *)(o + FX_VPTR) = (u32)(ulong)"
                      "g_fixture_vt;", body)
        self.assertIn("(volatile u32 *)(o + FX_VPTR2) = (u32)(ulong)"
                      "g_fixture_vt;", body)

    def test_probe_runs_after_every_write(self):
        body = self._fixture_body()
        init = body.index("rc = pthread_mutex_init(o + FX_MUTEX, 0);")
        probe = body.index("rt = pthread_mutex_lock(o + FX_MUTEX);")
        self.assertGreater(probe, init)
        # every object write the fixture makes must precede the probe
        for write in ("(volatile u32 *)(o + FX_VPTR) =",
                      "(volatile u32 *)(o + FX_V34W)"):
            self.assertLess(body.index(write), probe, write)
        self.assertNotIn("g_self_observer", self.src)

    def test_the_conflict_is_named_in_the_source(self):
        self.assertIn("0x38f8b2c8", self.src)
        self.assertIn("EINVAL", self.src)
        self.assertIn("mutex_roundtrip=22", self.src)
        self.assertIn("NAC_NAV_HOLDER SHAPE_GUESS", self.src)
        self.assertIn("NAC_NAV_HOLDER CONSUMER va=", self.src)

    def test_observer_slot_stores_into_the_object(self):
        slot = self.src[self.src.index("static ulong slot_register(ulong self, ulong obs)"):]
        slot = slot[:slot.index("static ulong slot_base(")]
        self.assertIn("self != top", slot)
        self.assertIn("*(volatile u32 *)(top + FX_REG) = (u32)obs;", slot)
        self.assertIn("refused=not_our_block", slot)
        self.assertNotIn("bx lr", slot)

    def test_mutex_errors_are_named_not_guessed(self):
        self.assertIn('case 22: return "EINVAL";', self.src)
        self.assertIn('case 35: return "EDEADLK";', self.src)
        self.assertIn("errno_name=%s", self.src)


class Run4PlanTest(unittest.TestCase):
    """the plan the lead runs, pinned so a later edit cannot drift from it."""

    def test_note_has_the_run4_command_and_verdicts(self):
        note = (ROOT / "notes/nav-holder-run-2026-12-07.md").read_text()
        fence = note[note.index("## 11.6"):]
        fence = fence[fence.index("```sh"):]
        fence = fence[:fence.index("```", 5)]
        for need in ("NAC_RT_NAV_HOLDER_BIND=1", "NAC_RT_CRASH_PRELOAD=1",
                     "SIX_TILES=nav", "SIX_EVIDENCE=/tmp/nav-r4",
                     "NAC_RT_OWNER_MAP=1", "qemu-owner-map.sh",
                     "NAC_QEMU_SLOT_PREF=<slot>", "tools/qemu_gate.sh"):
            self.assertIn(need, fence, need)
        # the verdict the lead must be able to fill in, verbatim
        self.assertIn("SIX_NAV_CRASH_38F8B2CC=0", note)
        self.assertIn("MANAGER state=real", note)
        self.assertIn("0x38f8b2cc null-holder deref CLOSED", note)
        self.assertIn("holder still null at the consumer", note)
        self.assertIn("which service supplies `IActiveUserProfileManager`", note)
        self.assertIn("UNVERIFIED", note)

    def test_root_cause_is_written_down(self):
        note = (ROOT / "notes/nav-holder-run-2026-12-07.md").read_text()
        sec = note[note.index("### 11.2"):note.index("### 11.3")]
        self.assertIn("EINVAL (22)", sec)
        self.assertIn("+0x3e", sec)
        self.assertIn("+0x44", sec)
        self.assertIn("mutex_rc=0", sec)
        self.assertIn("0x38f8b2c8", note)   # the shipped conflict, named


if __name__ == "__main__":
    unittest.main()
