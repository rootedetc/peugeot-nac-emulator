#!/usr/bin/env python3
"""Contract tests for the crash reporter's attribution fields (B8, 2026-12-01).

`evidence/master-stall-2026-11-29/probe-a6/NO-CLAIM.md` states the limit this
test locks down: "NAC_RT_CRASH carries no pid field, so the report cannot be
attributed to the master". The reporter now names comm/pid/ppid, walks a
bounded frame chain, and can print a support tag; the fork helper names a
forked child. Source-level contract only - the .so is cross-compiled by
tools/prepare_rt.py (build_crash / build_crash_fork).
"""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
CRASH = ROOT / "emulator-rt/guest-src/nac_crash.c"
FORK = ROOT / "emulator-rt/guest-src/nac_crash_fork.c"
PREPARE = ROOT / "tools/prepare_rt.py"


class CrashReporterAttributionTest(unittest.TestCase):
    def setUp(self):
        self.src = CRASH.read_text()

    def test_report_names_the_process(self):
        self.assertIn("NAC_RT_CRASH sig=%d comm=%s pid=%s ppid=%s", self.src)
        self.assertIn('read_field("/proc/self/comm"', self.src)
        self.assertIn("read_stat_field(1,", self.src)    # pid
        self.assertIn("read_stat_field(4,", self.src)    # ppid

    def test_report_names_the_faulting_thread(self):
        # The HOME exit-139 capture has to say whether the fault was on the
        # GUI/main thread (tid == pid) or on a QtDBus/pool thread. ARM EABI
        # __NR_gettid is 224; there is no gettid() wrapper in glibc 2.18.
        self.assertIn("extern long syscall(long, ...);", self.src)
        self.assertIn("tid = syscall(224", self.src)
        self.assertIn("ppid=%s tid=%ld pc=%08lx", self.src)

    def test_rearms_after_the_stock_uifwk_backtracer(self):
        # apps-run1 showed the stock libHMIUtils handler was current at the
        # post-HOME fault, so the reporter must win again after the HMI's own
        # uifwk::utils::installBacktracer() call.
        self.assertIn('"_ZN5uifwk5utils17installBacktracerEv"', self.src)
        self.assertIn("void nac_crash_install_backtracer(void)", self.src)
        self.assertIn("if (real) real();\n    install_handlers();", self.src)

    def test_report_has_a_bounded_backtrace(self):
        self.assertIn("NAC_RT_CRASH_STACK n=%d fp=%08lx pc=%08lx", self.src)
        self.assertIn("i < 12 && cur && cur > sp && cur < sp + 0x800000",
                      self.src)
        self.assertIn("unmapped", self.src)

    def test_optional_support_tag_is_only_printed_when_set(self):
        self.assertIn("NAC_CRASH_TAG", self.src)
        self.assertIn("NAC_RT_CRASH_TAG tag=%s pid=%s", self.src)
        self.assertIn("if (tag && tag[0])", self.src)

    def test_it_stays_an_observer(self):
        # never answer, rename or keep the process alive after a fault
        for banned in ("RequestName", "signal(", "raise(", "prctl("):
            self.assertNotIn(banned, self.src, banned)
        self.assertIn("_exit(128 + sig);", self.src)

    def test_handler_is_armed_with_its_process_name(self):
        self.assertIn('NAC_RT_CRASH_HANDLER_ARMED comm=%s', self.src)


class CrashForkHelperTest(unittest.TestCase):
    def setUp(self):
        self.src = FORK.read_text()

    def test_names_the_child(self):
        self.assertIn("NAC_RT_CRASH_FORKCHILD how=%s comm=%s pid=", self.src)
        self.assertIn("NAC_RT_CRASH_FORK_ARMED", self.src)

    def test_interposes_fork_and_clone_only(self):
        self.assertIn("int fork(void) {", self.src)
        self.assertIn("int clone(", self.src)
        for banned in ("execve", "RequestName", "sigaction"):
            self.assertNotIn(banned, self.src, banned)

    def test_marker_file_is_optional(self):
        self.assertIn('if (!getenv("NAC_CRASH_FORK")) return;', self.src)


class PrepareBuildsBothTest(unittest.TestCase):
    def test_built_and_in_the_rt_payload(self):
        src = PREPARE.read_text()
        self.assertIn("def build_crash_fork():", src)
        self.assertIn("build_crash_fork()", src)
        self.assertIn('GUEST / "libNacCrashFork.so"', src)
        self.assertIn('GUEST / "libNacCrash.so"', src)


if __name__ == "__main__":
    unittest.main()
