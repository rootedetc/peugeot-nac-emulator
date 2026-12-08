#!/usr/bin/env python3
"""Offline tests for the B8 deterministic single-client ProfileManagement stub.

Package: ``zeron/fleet-b8-det`` (notes/b8-det-2026-12-08.md).

What is proven HERE (host only, no QEMU, no guest, no bus):

1. **The stub's edge machine, executed.** ``emulator-rt/guest-src/
   test_profile_mock_det.c`` #includes the real ``nac_profile_mock.c`` and
   replaces the libdbus entry points with a recorder, so the registerMe ->
   notifyClient schedule under test is the shipped one. It runs 20 scripted
   sequences (control:stock, master-first, mock-first/late, re-register,
   double-register, second client, payload/parser/knob guards) and prints one
   JSON verdict per case; this test fails on any non-``ok`` line and on any
   missing case.
2. **The source contract.** Knob name/default, markers, single-client invariant
   (no per-client table), and "off by default = stock behaviour" are pinned by
   reading the C, because the simulation cannot prove what the *guest* will do.

What is NOT proven here: nothing about the guest. The rebuilt ``.so`` is
UNVERIFIED until the lead's ``prepare_rt`` build and the gated A/B of the note.
"""
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "emulator-rt/guest-src/nac_profile_mock.c"
HARNESS = ROOT / "emulator-rt/guest-src/test_profile_mock_det.c"
BUILD = ROOT / "emulator-rt/guest-src/build_profile_mock.sh"

# every case the harness must run (a silently dropped case fails the test)
EXPECTED_CASES = {
    "control_master_registers_late",
    "control_early_register_anchor_is_loop",
    "det_register_emits_nothing",
    "det_master_first_order",
    "det_mock_first_late_register",
    "det_no_replay_without_reregister",
    "det_reregister_is_idempotent",
    "det_reregister_one_more_pair",
    "det_second_client_deferred",
    "det_payload_shape",
    "det_ints_then_string_tolerated",
    "det_empty_client_ignored",
    "det_off_without_client_is_noop",
    "det_op1_zero_immediate",
    "emit_tally",
}


def _host_cc():
    for cc in ("cc", "clang", "gcc"):
        path = shutil.which(cc)
        if path:
            return path
    return None


class SimulationTest(unittest.TestCase):
    """Compile and run the real stub's state machine on the host."""

    @classmethod
    def setUpClass(cls):
        cls.cc = _host_cc()
        if not cls.cc:
            raise unittest.SkipTest("no host C compiler")
        cls.tmp = tempfile.TemporaryDirectory()
        cls.bin = Path(cls.tmp.name) / "profile_mock_det"
        r = subprocess.run(
            [cls.cc, "-Wall", "-Wextra", "-Wno-unused-parameter",
             "-Wno-unused-function", "-Wno-builtin-requires-header",
             "-std=c99", "-o", str(cls.bin), str(HARNESS)],
            capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            raise AssertionError("harness build failed:\n%s\n%s"
                                 % (r.stdout, r.stderr))
        run = subprocess.run([str(cls.bin)], capture_output=True, text=True,
                             timeout=120)
        if run.returncode != 0:
            raise AssertionError("harness exited %d\n%s\n%s" % (
                run.returncode, run.stdout[-2000:], run.stderr[-2000:]))
        cls.lines = [json.loads(l) for l in run.stdout.splitlines() if l.strip()]

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def by_case(self, name):
        for line in self.lines:
            if line["case"] == name:
                return line
        self.fail("case %r missing from the harness output" % name)

    def test_every_case_ran_and_passed(self):
        got = {l["case"] for l in self.lines}
        missing = EXPECTED_CASES - got
        self.assertFalse(missing, "cases not run: %s" % sorted(missing))
        failed = [l for l in self.lines if not l["ok"]]
        self.assertFalse(failed, "failing cases: %s" % json.dumps(failed)[:2000])

    def test_order_is_register_then_notify_and_exactly_once(self):
        line = self.by_case("det_master_first_order")
        ops = [(n["t"], n["op"]) for n in line["notify"]]
        # registerMe at tick 30, delays 15/45 ticks
        self.assertEqual(ops, [(45, 1), (75, 2)])
        self.assertTrue(all(n["client"] == "1" for n in line["notify"]))

    def test_late_register_is_anchored_to_the_registration(self):
        line = self.by_case("det_mock_first_late_register")
        ops = [(n["t"], n["op"]) for n in line["notify"]]
        # 90 ticks idle, register at 90 -> +15 = 105, +45 = 135
        self.assertEqual(ops, [(105, 1), (135, 2)])

    def test_no_replay_on_timer(self):
        line = self.by_case("det_no_replay_without_reregister")
        self.assertEqual(len(line["notify"]), 2)

    def test_reregistration_is_idempotent(self):
        # three registrations (one of them doubled in the same tick) -> 3 pairs
        line = self.by_case("det_reregister_one_more_pair")
        self.assertEqual([n["op"] for n in line["notify"]], [1, 2, 1, 2, 1, 2])

    def test_second_client_is_served_after_the_target(self):
        line = self.by_case("det_second_client_deferred")
        seen = [(n["client"], n["op"]) for n in line["notify"]]
        self.assertEqual(seen, [("1", 1), ("1", 2), ("2", 1), ("2", 2)])
        self.assertEqual(line["replies"], 2, "both registerMe must be answered")

    def test_stock_control_keeps_its_loop_anchored_schedule(self):
        # the control arm is what the A/B compares against: it must stay the
        # 2026-12 behaviour (loop counter, pair immediate for a late client)
        line = self.by_case("control_master_registers_late")
        ops = [(n["t"], n["op"]) for n in line["notify"]]
        self.assertEqual(ops, [(61, 1), (62, 2)])

    def test_emit_tally_matches_every_section(self):
        self.assertTrue(self.by_case("emit_tally")["ok"])


class StubSourceContract(unittest.TestCase):
    """The parts the simulation cannot prove: wiring, markers, invariants."""

    @classmethod
    def setUpClass(cls):
        cls.code = SRC.read_text()
        # drop the block comments: they document the OLD behaviour on purpose
        cls.bare = re.sub(r"/\*.*?\*/", "", cls.code, flags=re.S)

    def test_knob_is_off_by_default(self):
        self.assertIn('getenv("NAC_PROFILE_DET")', self.bare)
        self.assertIn("v[0] == '1' && v[1] == '\\0'", self.bare)
        # det is only true for the exact string "1"; anything else stays stock
        self.assertIn("det = (v && v[0] == '1' && v[1] == '\\0') ? 1 : 0;",
                      self.bare)

    def test_stock_path_is_untouched(self):
        # the control schedule still uses the loop counter and its own counter
        self.assertIn("void tick_stock(", self.bare)
        self.assertIn("ticks >= 15", self.bare)
        self.assertIn("ticks >= 45", self.bare)
        # the stock markers the existing log readers grep are still printed
        for marker in ("NAC_MOCK_PROFILE_NAME_OWNED", "NAC_MOCK_PROFILE_REGISTER",
                       "NAC_MOCK_PROFILE_NOTIFY"):
            self.assertIn(marker, self.code)
        # and the stock log line format is unchanged
        self.assertIn('"NAC_MOCK_PROFILE_NOTIFY op=1 client=%s seat=%d user=%d',
                      self.code)
        self.assertIn('"NAC_MOCK_PROFILE_REGISTER client=%s seat=%d',
                      self.code)

    def test_det_markers_are_positional(self):
        for marker in ("NAC_PROFILE_MOCK_EDGES", "NAC_PROFILE_MOCK_REGISTER",
                       "NAC_PROFILE_MOCK_NOTIFY", "NAC_PROFILE_MOCK_SKIPPED",
                       "NAC_PROFILE_MOCK_PROMOTE", "NAC_PROFILE_MOCK_READY"):
            self.assertIn(marker, self.code)
        # the notify line carries the edge evidence: det, ordinal, client, op,
        # and the tick distance from its own registerMe
        # the format string is split across C lines: match its literal halves
        self.assertIn('"NAC_PROFILE_MOCK_NOTIFY op=1 det=1 n=%d client=%s seat=%d "',
                      self.code)
        self.assertIn('"user=%d since_register=%ld\\n"', self.code)
        self.assertIn('"NAC_PROFILE_MOCK_REGISTER det=1 n=%d client=%s seat=%d "',
                      self.code)
        self.assertIn("order=before_notify", self.code)

    def test_single_client_invariant(self):
        # no per-client table: one id, one seat, one schedule (the multi-client
        # provider was REJECTED - this package must not grow one)
        self.assertIn("static char client_id[128]", self.bare)
        self.assertNotIn("g_clients", self.bare)
        self.assertNotIn("MAX_CLIENTS", self.bare)
        # the only queue is the "served later" list, bounded
        self.assertIn("#define DET_MAX_WAIT 4", self.bare)
        self.assertIn("single_client_busy", self.code)

    def test_det_schedules_on_the_register_tick(self):
        # the anchor is det_reg_ticks (set in handle_register), never `ticks`
        self.assertIn("det_reg_ticks = ticks;", self.bare)
        self.assertIn("since = ticks - det_reg_ticks;", self.bare)
        # op=1 fires once: 1 = pending, 2 = sent (a bare truth test resends)
        self.assertIn("if (det_op1_due == 1 && since >= det_op1_ticks)",
                      self.bare)

    def test_never_writes_firmware_or_owns_the_master_name(self):
        # no filesystem access at all (`read_write` is libdbus' poll loop, so
        # the check is on bare calls, not on substrings)
        self.assertNotIn("org.ovip.uifwk", self.bare)
        for banned in ("open(", "fopen(", "mmap", "fwrite(", "pwrite("):
            self.assertNotIn(banned, self.bare)
        self.assertIsNone(re.search(r"(?<![_\w])write\(", self.bare))
        # it only ever requests the two ProfileManagement names
        names = set(re.findall(r"dbus_bus_request_name\(conn, (\w+)", self.bare))
        self.assertEqual(names, {"PROFILE_NAME", "PROFILE_SERVICE_NAME"})

    def test_testing_hook_is_compile_time_only(self):
        # the host harness must not change the guest binary: the only
        # TESTING-conditional code is the neutered constructor
        guarded = re.findall(r"#ifdef NAC_PROFILE_MOCK_TESTING(.*?)#endif",
                             self.code, flags=re.S)
        self.assertTrue(guarded)
        for block in guarded:
            self.assertIn("nac_profile_mock_ctor_inert", block)


class BridgeSourceContract(unittest.TestCase):
    def test_build_script_matches_prepare_rt_flags(self):
        text = BUILD.read_text()
        for flag in ("arm-linux.3.10.0-gnueabihf.2.18", "-mcpu=cortex_a9",
                     "-Os", "-nostdlib", "-fno-unwind-tables",
                     "-fno-asynchronous-unwind-tables", "-fPIC",
                     "armelf_linux_eabi", "libdbus-1.so.3", "libc.so.6"):
            self.assertIn(flag, text, flag)
        self.assertIn("--check", text)
        self.assertIn("prepare_rt", text)
        for marker in ("NAC_PROFILE_DET", "NAC_PROFILE_MOCK_EDGES",
                       "NAC_PROFILE_MOCK_NOTIFY"):
            self.assertIn(marker, text)


class KnobReachesTheGuest(unittest.TestCase):
    """The run7/8 inert-knob class: a knob read in the guest but not forwarded
    measures "off" no matter what the host passes."""

    def setUp(self):
        self.rt3 = (ROOT / "tools/qemu_rt3.py").read_text()
        self.hmi = (ROOT / "emulator-rt/guest/hmi-start.sh").read_text()

    def test_qemu_rt3_forwards_the_knob(self):
        self.assertIn("'PROFILE_DET'", self.rt3)

    def test_hmi_start_reads_the_bare_name(self):
        # hmi-start.sh runs in the guest and reads the BARE name (a
        # NAC_RT_-prefixed read would be a third name that never matches)
        self.assertIn('"${NAC_PROFILE_DET:-0}" = "1"', self.hmi)
        self.assertIn('NAC_PROFILE_DET="${NAC_PROFILE_DET:-0}"', self.hmi)
        self.assertIn('NAC_PROFILE_MOCK_OP1_TICKS="${NAC_PROFILE_MOCK_OP1_TICKS:-15}"',
                      self.hmi)
        self.assertIn('NAC_PROFILE_MOCK_OP2_TICKS="${NAC_PROFILE_MOCK_OP2_TICKS:-45}"',
                      self.hmi)

    def test_arm_is_labelled_on_the_console(self):
        self.assertIn("NAC_RT_PROFILE_MOCK_DET det=1 single_client=1", self.hmi)
        self.assertIn("NAC_RT_PROFILE_MOCK_DET det=0 stock=1", self.hmi)

    def test_evidence_carries_the_stub_log(self):
        ev = (ROOT / "emulator-rt/guest/nac-evidence.sh").read_text()
        self.assertIn("profile_stub_block", ev)
        self.assertIn("SIX_PROFILE_STUB_COUNT", ev)
        # both counts are exact over the whole log, not a window
        self.assertIn("NAC_PROFILE_MOCK_NOTIFY op=1 ", ev)
        self.assertIn("NAC_MOCK_PROFILE_NOTIFY op=1 ", ev)


@unittest.skipUnless(shutil.which("sh"), "no sh")
class ShellArmBehaviour(unittest.TestCase):
    """Run the real start_profile_mock() in a host shell with a fake preload
    and `sleep`, so the arm decision is measured, not read."""

    ARM_PATH = "/tmp/nac-prodettest"

    def run_arm(self, env):
        """Source ONLY start_profile_mock() and run it against a redirected
        /tmp/nac-prodettest (the function's own /tmp paths are rewritten), so a
        host test can never touch a real lane's /tmp/nac."""
        text = (ROOT / "emulator-rt/guest/hmi-start.sh").read_text()
        start = text.index("start_profile_mock() {")
        end = text.index("\n}\n", start) + 3
        fn = text[start:end].replace("/tmp/nac/libNacProfileMock.so",
                                     self.ARM_PATH + "/libNacProfileMock.so")
        fn = fn.replace("/tmp/nac-profile-mock.pid",
                        self.ARM_PATH + "/mock.pid")
        fn = fn.replace("/tmp/nac-profile-mock.log",
                        self.ARM_PATH + "/mock.log")
        fn = fn.replace("/tmp/nac/services.d/45-profile-provider-multi.sh",
                        self.ARM_PATH + "/no-such-hook.sh")
        with tempfile.TemporaryDirectory() as d:
            fake_sleep = Path(d) / "sleep"
            fake_sleep.write_text("#!/bin/sh\necho \"sleep $*\"\n")
            fake_sleep.chmod(0o755)
            arm = Path(self.ARM_PATH)
            arm.mkdir(exist_ok=True)
            (arm / "libNacProfileMock.so").write_bytes(b"x")
            try:
                body = (
                    "set -eu\n"
                    "PATH=%s:/usr/bin:/bin:/sbin\n"
                    "%s\n"
                    "NAC_RT_MODE=app\n"
                    "start_profile_mock\n"
                ) % (d, fn)
                env2 = {k: v for k, v in os.environ.items()
                        if not k.startswith("NAC_")}
                env2.update(env)
                return subprocess.run(["sh", "-c", body], capture_output=True,
                                      text=True, timeout=60, env=env2)
            finally:
                shutil.rmtree(self.ARM_PATH, ignore_errors=True)

    def test_det_off_prints_stock(self):
        r = self.run_arm({"NAC_RT_PROFILE_MOCK": "1", "NAC_RT_AEC_DEBUG": "1"})
        self.assertIn("NAC_RT_PROFILE_MOCK_DET det=0 stock=1", r.stdout, r.stderr)
        self.assertIn("NAC_RT_PROFILE_MOCK_STARTED", r.stdout, r.stderr)

    def test_det_on_prints_treatment(self):
        r = self.run_arm({"NAC_RT_PROFILE_MOCK": "1", "NAC_RT_AEC_DEBUG": "1",
                          "NAC_PROFILE_DET": "1"})
        self.assertIn("NAC_RT_PROFILE_MOCK_DET det=1 single_client=1", r.stdout,
                      r.stderr)

    def test_det_reaches_the_hold_process(self):
        # the knob must be in the hold's environment, not just echoed
        r = self.run_arm({"NAC_RT_PROFILE_MOCK": "1", "NAC_RT_AEC_DEBUG": "1",
                          "NAC_PROFILE_DET": "1"})
        self.assertEqual(r.returncode, 0, r.stderr)
        # the stub's own markers land in the log only from inside the guest;
        # here the hold is faked, so assert the env assignment is in the source
        self.assertIn('NAC_PROFILE_DET="${NAC_PROFILE_DET:-0}"',
                      (ROOT / "emulator-rt/guest/hmi-start.sh").read_text())


if __name__ == "__main__":
    unittest.main()
