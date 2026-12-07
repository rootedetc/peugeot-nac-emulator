#!/usr/bin/env python3
"""Guard the nav pre-bus-ownership note and the run5 wiring (OFFLINE).

Everything here is read-only and runs on the host: no QEMU, no guest, no build
of guest code. The two things it protects are the ones a later agent is most
likely to break silently:

  1. the *positive control* of `tools/navkitapp_stringrefs.py` — if the xref
     tool ever stops finding the one reference it CAN find, every `NOREF` claim
     in `notes/re/nav-prebus-death-2026-12-07.md` becomes worthless, and a tool
     that finds nothing at all would make them look true;
  2. the run5 switch plumbing — a `NAC_RT_NAV_*` key that is written to the
     diagnostic file but never exported, or forwarded by qemu_rt3 but never
     written, is silently ignored (the exact failure this note documents for
     the earlier holder switches).
"""
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTE = ROOT / "notes/re/nav-prebus-death-2026-12-07.md"
XREF = ROOT / "tools/navkitapp_stringrefs.py"
APPS = ROOT / "emulator-rt/guest/nac-tile-apps.sh"
DIAG = ROOT / "emulator-rt/guest/nac-tile-diag-env.sh"
EVID = ROOT / "emulator-rt/guest/nac-evidence.sh"
RT3 = ROOT / "tools/qemu_rt3.py"
WITNESS = ROOT / "tools/six_tile_witness.py"

FW_REL = ("firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/"
          "usr/bin/NavKitApp")
# this worktree first, then the main checkout (tests already do this)
FW_CANDIDATES = (ROOT / FW_REL, Path("/Users/marko/Documents/peugeot") / FW_REL)

NAVKITAPP_SHA256 = ("aed78b5b212e0f084f2bd6cfdc63bb46a0bfff378cedc2c225e1ac"
                    "32887573df")

# Strings the note claims have NO ordinary reference in NavKitApp .text.
NOREF_STRINGS = {
    0x20152c: "NavKitApp version %s Starting",
    0x2015d0: "Press Ctrl-C or 'Q' to quit",
    0x2016c0: "main() now returning",
    0x201698: "Could not run CNavIpcClient",
    0x20519c: "Could not create CNavIpcClient thread",
    0x202194: "ROOT.NDS",
    0x202184: ".lockNavKitApp",
}
# The positive control: this one IS referenced (literal-pool word at 0x28d78).
REF_STRING = 0x201938
REF_SITE = 0x28d78


def image():
    for p in FW_CANDIDATES:
        if p.is_file():
            return p
    return None


def run_xref(img, *vas):
    return subprocess.run(
        [sys.executable, str(XREF), str(img)] + [f"{v:x}" for v in vas],
        capture_output=True, text=True, timeout=120)


class XrefToolTest(unittest.TestCase):
    """The note's `NOREF` claims are only as good as the tool's control."""

    def setUp(self):
        img = image()
        if img is None:
            self.skipTest("NavKitApp not in this worktree or the main checkout")
        self.img = img
        import hashlib
        h = hashlib.sha256(self.img.read_bytes()).hexdigest()
        if h != NAVKITAPP_SHA256:
            self.skipTest(f"NavKitApp sha256 is {h}, not the pinned build")

    def test_positive_control_finds_the_single_instance_banner(self):
        r = run_xref(self.img, REF_STRING)
        self.assertIn("REF", r.stdout.splitlines()[0],
                      "the xref tool must find the ONE reference the image "
                      "really has; otherwise every NOREF claim is vacuous:\n"
                      + r.stdout + r.stderr)
        self.assertIn(f"{REF_SITE:08x}", r.stdout)

    def test_negative_controls_have_no_reference(self):
        r = run_xref(self.img, *NOREF_STRINGS)
        for va, label in NOREF_STRINGS.items():
            line = f"NOREF {va:08x}"
            self.assertIn(line, r.stdout,
                          f"{label!r} at {va:08x} is now REFERENCED - the "
                          f"note's §3 table is stale:\n" + r.stdout)

    def test_split_main_body_returns_before_its_only_literal(self):
        """NavKitMain's target pops at +0x6ca5c before the literal at +0x6ca70."""
        img = self.img
        d = img.read_bytes()
        # vaddr = 0x8000 + file_off for PT_LOAD #0 of this image
        pop = d[0x6ca5c - 0x8000:0x6ca5c - 0x8000 + 4]
        self.assertEqual(pop.hex(), "3880bde8",
                         "0x6ca5c is no longer `pop {r3,r4,r5,r15}`; "
                         "re-read note §3 item 4")
        ldr = d[0x6ca70 - 0x8000:0x6ca70 - 0x8000 + 4]
        self.assertEqual(ldr.hex(), "3c009fe5",
                         "0x6ca70 is no longer the `ldr r0,[pc,#0x3c]` that "
                         "picks up the banner literal")

    def test_pcl_init_is_a_pre_name_dependency(self):
        """§3.1: pclInitLibrary is called once, from the guarded singleton."""
        d = self.img.read_bytes()
        # +0x5c45c must be `bl <plt pclInitLibrary>` = eb + signed imm24
        w = int.from_bytes(d[0x5c45c - 0x8000:0x5c45c - 0x8000 + 4], "little")
        self.assertEqual(w >> 24, 0xeb, "0x5c45c is no longer a BL")
        imm = w & 0xffffff
        if imm & 0x800000:
            imm -= 0x1000000
        target = (0x5c45c + 8 + imm * 4) & 0xffffffff
        self.assertEqual(target, 0x14e34,
                         "the pclInitLibrary PLT stub moved; update §3.1")
        # and the guard singleton wrapper
        w = int.from_bytes(d[0x5c4f8 - 0x8000:0x5c4f8 - 0x8000 + 4], "little")
        self.assertEqual(w, 0xe92d4830, "0x5c4f8 is no longer the wrapper prologue")

    def test_no_dbus_symbols_in_navkitapp(self):
        """§3 item 8: dbus is absent; libdl.2 and PCL are present."""
        d = self.img.read_bytes()
        self.assertNotIn(b"dbus_bus_", d,
                         "a dbus symbol appeared - §3 item 8 must be "
                         "re-checked")
        for needed in (b"libdl.so.2",
                       b"libpersistence_client_library.so.7"):
            self.assertIn(needed, d,
                          f"{needed!r} is no longer NEEDED by NavKitApp; the "
                          f"note's §3.1 claim about PCL/libdl is stale")


class Run5WiringTest(unittest.TestCase):
    """Every new NAC_RT_NAV_* key must travel the full guest path."""

    KEYS = ("NAC_RT_NAV_HOLDER_WD", "NAC_RT_NAV_REFLECTION_SUFFIX")

    def test_keys_are_written_exported_and_forwarded(self):
        diag = DIAG.read_text()
        rt3 = RT3.read_text()
        for key in self.KEYS:
            self.assertIn(key, diag, f"{key} is not persisted by the diag file")
            bare = key.removeprefix("NAC_RT_")
            self.assertIn(bare, rt3,
                          f"{key} is not forwarded by qemu_rt3.py")
        # exported on load, not just written
        load = diag.split("nac_tile_diag_load()", 1)[1]
        for key in self.KEYS:
            self.assertIn(key, load, f"{key} is written but never exported")

    def test_reflection_suffix_restores_the_unit_value(self):
        apps = APPS.read_text()
        self.assertIn("uds:///run/navkit;3000", apps,
                      "the stock unit's ;3000 form is not reachable")
        self.assertIn("reflect=$nav_reflection", apps,
                      "the launcher does not report the value it used, so a "
                      "run cannot prove which form it launched")
        # the bare path stays the default (run4 parity)
        self.assertIn("${NAC_RT_NAV_REFLECTION_PORT:-uds:///run/navkit}", apps)

    def test_evidence_reads_the_watchdog_and_is_fail_closed(self):
        ev = EVID.read_text()
        self.assertIn("SIX_NAV_WD", ev)
        self.assertIn("NO_WD_LINE", ev)
        self.assertIn("/tmp/nav-wd.log", ev)

    def test_witness_retries_a_lost_single_slot_command(self):
        w = WITNESS.read_text()
        self.assertIn("def retry_lost_cmd", w)
        self.assertIn("PENDING_CMD", w)
        self.assertIn("SIX CMD RETRY", w)

    def test_cli_parses(self):
        for p in (WITNESS, RT3):
            src = p.read_text()
            compile(src, str(p), "exec")


class NoteTest(unittest.TestCase):
    def test_note_has_pins_command_and_verdicts(self):
        t = NOTE.read_text()
        for pin in ("aed78b5b212e0f084f2bd6cfdc63bb46a0bfff378cedc2c225e1ac"
                    "32887573df",
                    "ff996fbea0c7b42dcdf6fb3384eef885b2b69f5c130c6e42969ff762"
                    "fad3950e",
                    "11cff5ef305bd98e4a5998474070e2dfeb148740d65ce13824f86c68"
                    "293218a8"):
            self.assertIn(pin, t)
        for marker in ("NAC_NAV_WD ARMED", "NAC_NAV_WD HUNG", "SIX_NAV_WD",
                       "vehicle_tested=false", "installable=false"):
            self.assertIn(marker, t)
        self.assertIn("sh tools/qemu_gate.sh python3 -u "
                      "tools/six_tile_witness.py", t)
        self.assertIn("no_claim", t)

    def test_note_does_not_claim_a_run(self):
        """This package ran nothing: the note must say so in the header."""
        head = "\n".join(NOTE.read_text().splitlines()[:12])
        self.assertIn("no QEMU", head)


if __name__ == "__main__":
    unittest.main(verbosity=2)
