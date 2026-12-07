#!/usr/bin/env python3
"""Offline contract for the opt-in HMI crash / PC-LR capture (HOME exit 139).

W1 run2 proved the stock dispatch (`filter_ret ret=1`, emitted 0x20) and then
the HMI died with 139 before any counted carousel `requestShow`. The stock
`installBacktracer()` handler prints only its own frames, and the existing
`NAC_RT_CRASH_PRELOAD` wiring applied to app children only. The plan in
`notes/re/home-exit139-context-2026-12-06.md` section 5 needs three things that
must be verifiable without QEMU:

  1. the crash reporter is preloaded into the HMI only on the explicit
     `NAC_RT_CRASH_PRELOAD=1` opt-in, FIRST in LD_PRELOAD so its egl hook is
     the last SIGSEGV handler installed;
  2. the host forwards that env to the guest (a guest knob the host drops is
     silently absent, the m23 trap);
  3. the reporter names the faulting thread and the HMI shim prints the two
     PC/LR segment markers.

No runtime is started here, and the tests also pin the fail-closed HOME rule:
none of these diagnostics can turn a HOME verdict true. Only a strictly larger
counted `NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml` total
(or the guest marker) can do that.
"""
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
RT_START = ROOT / "emulator-rt/guest/rt-start.sh"
EVIDENCE = ROOT / "emulator-rt/guest/nac-evidence.sh"
CRASH = ROOT / "emulator-rt/guest-src/nac_crash.c"
HOME_TRACE = ROOT / "emulator-rt/guest-src/nac_home_trace.c"
QEMU_RT3 = ROOT / "tools/qemu_rt3.py"
WITNESS = ROOT / "tools/six_tile_witness.py"


def _flat(text):
    """Collapse whitespace so formatting changes do not break assertions."""
    return " ".join(text.split())


def _slice(text, start, end, label=""):
    at = text.index(start)
    return text[at:text.index(end, at)], label


class HmiCrashPreloadTest(unittest.TestCase):
    """`hmi_preload()` is the only HMI LD_PRELOAD chain (both launch paths)."""

    def setUp(self):
        self.text = RT_START.read_text()
        body, _ = _slice(self.text, "hmi_preload() {", "\n# HMI-side half")
        self.body = _flat(body)

    def test_crash_preload_is_opt_in(self):
        self.assertIn('if [ "${NAC_RT_CRASH_PRELOAD:-0}" = "1" ]; then',
                      self.body)
        self.assertIn("if [ -e /tmp/nac/libNacCrash.so ]; then", self.body)
        self.assertIn("crash=/tmp/nac/libNacCrash.so:", self.body)
        # empty by default: without the env the preload string is unchanged
        self.assertIn("crash= ", self.body)
        self.assertEqual(self.body.count("NAC_RT_HMI_CRASH_PRELOAD=1"), 1)

    def test_missing_library_is_reported_not_silently_skipped(self):
        self.assertIn("NAC_RT_HMI_CRASH_PRELOAD=0 reason=missing_lib",
                      self.body)

    def test_crash_library_is_first_and_bridge_is_last(self):
        statusline = '"${crash}${runup}/tmp/nac/libNacStatuslineForce.so:$BRIDGE_SO"'
        default = '"${crash}${runup}$BRIDGE_SO"'
        self.assertIn(statusline, self.body)
        self.assertIn(default, self.body)
        # markers are captured by $( ), so they must go to stderr
        self.assertIn('echo "NAC_RT_HMI_CRASH_PRELOAD=1" >&2', self.body)
        self.assertIn('echo "NAC_RT_HMI_CRASH_PRELOAD=0 reason=missing_lib" >&2',
                      self.body)

    def test_shell_still_parses(self):
        proc = subprocess.run(["sh", "-n", str(RT_START)],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_evidence_script_still_parses(self):
        proc = subprocess.run(["sh", "-n", str(EVIDENCE)],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)


class CrashEnvForwardTest(unittest.TestCase):
    def test_host_forwards_the_knob_to_the_guest(self):
        text = QEMU_RT3.read_text()
        key = "'CRASH_PRELOAD'"
        self.assertIn(key, text)
        # it must be in the NAC_RT_ loop that builds assignments, before the
        # `key = 'NAC_RT_' + name` expansion
        self.assertLess(text.index(key), text.index("key = 'NAC_RT_' + name"))

    def test_knob_rides_the_diag_preamble_not_the_entry_line(self):
        # run4 already carries several NAC_RT_* keys; keep the entry line under
        # the 1015-byte serial cap.
        text = QEMU_RT3.read_text()
        self.assertIn("'NAC_RT_CRASH_PRELOAD',", text)
        self.assertLess(text.index("'NAC_RT_CRASH_PRELOAD',"),
                        text.index("def split_diag_env("))


class CrashReportThreadTest(unittest.TestCase):
    def setUp(self):
        self.src = CRASH.read_text()

    def test_names_the_faulting_thread_with_arm_gettid(self):
        self.assertIn("extern long syscall(long, ...);", self.src)
        self.assertIn("tid = syscall(224", self.src)
        self.assertIn("ppid=%s tid=%ld pc=%08lx", self.src)
        # PC/LR/fault fields must stay in the same report line
        for field in ("pc=%08lx", "lr=%08lx", "sp=%08lx", "fp=%08lx",
                      "fault=%08lx"):
            self.assertIn(field, self.src)

    def test_still_exits_after_printing(self):
        self.assertIn("_exit(128 + sig);", self.src)


class HmiMarkerHooksTest(unittest.TestCase):
    """The two markers must be print-only and run before the stock call."""

    SYMBOLS = (
        "_ZN5uifwk15ICommandManager19sgnInputCmdReceivedERKN11InputEvents11SOutputLineERKNS1_11SExtraParamE",
        "_ZN5uifwk7screens13ScreenManager12restartTimerEPNS0_8ScreenIDE",
    )

    def setUp(self):
        self.src = HOME_TRACE.read_text()

    def test_interposes_the_exact_shipped_symbols(self):
        for name in self.SYMBOLS:
            self.assertIn('__asm__("%s")' % name, self.src, name)

    def test_markers_are_documented_and_emitted(self):
        self.assertIn("NAC_HOME_TRACE hmi_sig_in cmd=%d self=%p real=%d",
                      self.src)
        self.assertIn("NAC_HOME_TRACE hmi_restart_timer self=%p id=%p real=%d",
                      self.src)
        # both are HMI-half markers, gated by the same NAC_HOME_TRACE opt-in
        self.assertIn('getenv("NAC_HOME_TRACE")', self.src)
        for hook, marker in (
                ("void nac_home_hmi_sig(", "NAC_HOME_TRACE hmi_sig_in"),
                ("void nac_home_hmi_restart(", "NAC_HOME_TRACE hmi_restart_timer")):
            body = self.src[self.src.index(hook):]
            body = body[:body.index(marker)]
            self.assertIn("if (trace_on()) {", body, marker)

    def test_signal_marker_logs_before_the_stock_signal(self):
        body, _ = _slice(self.src,
                         "void nac_home_hmi_sig(void *self, void *out, void *extra)\n{",
                         "/* ---- uifwk::screens::ScreenManager::restartTimer")
        self.assertIn("trace_on()", body)
        self.assertIn("NAC_HOME_TRACE hmi_sig_in", body)
        self.assertLess(body.index("NAC_HOME_TRACE hmi_sig_in"),
                        body.index("))real)(self, out, extra);"))
        # apps-run2: this signal's first argument is not the carousel's
        # polymorphic SOutputLine (word0=0x20), so the hook must not read a
        # vtable from it. Log cmd=-1 and pass the stock call through untouched.
        self.assertIn("int cmd = -1;", body)
        self.assertNotIn("void **vt = *(void ***)out;", body)
        for banned in ("requestShow", "memcpy", "strcpy", "requestHide"):
            self.assertNotIn(banned, body, banned)
        for assignment in ("out =", "extra =", "self =", "*((unsigned char *)"):
            self.assertNotIn(assignment, body, assignment)

    def test_restart_timer_marker_logs_before_the_stock_call(self):
        body, _ = _slice(self.src,
                         "void nac_home_hmi_restart(void *self, void *screen)\n{",
                         "__attribute__((constructor))")
        self.assertIn("trace_on()", body)
        self.assertIn("NAC_HOME_TRACE hmi_restart_timer", body)
        self.assertLess(body.index("NAC_HOME_TRACE hmi_restart_timer"),
                        body.index("))real)(self, screen);"))
        for banned in ("requestShow", "memcpy", "strcpy", "requestHide"):
            self.assertNotIn(banned, body, banned)
        for assignment in ("screen =", "self =", "*((unsigned char *)"):
            self.assertNotIn(assignment, body, assignment)

    def test_no_home_show_is_fabricated(self):
        # The shim only logs; it must never call a show/request API or write
        # the witness markers itself. Comments elsewhere explain requestShow,
        # so only the two new hook bodies are checked here.
        for start, end in (
                ("void nac_home_hmi_sig(", "/* ---- uifwk::screens"),
                ("void nac_home_hmi_restart(", "__attribute__((constructor))")):
            body, _ = _slice(self.src, start, end)
            for banned in ("requestShow", "sgnShowMainScreen",
                           "NAC_TILE_HOME_GUEST", "SIX_HMI_HOME_COUNT"):
                self.assertNotIn(banned, body, banned)


class NoFakeHomeProofTest(unittest.TestCase):
    """Diagnostics are not proof: the witness rule stays fail-closed."""

    def setUp(self):
        self.witness = WITNESS.read_text()
        self.evidence = EVIDENCE.read_text()

    def test_proof_still_requires_a_counted_show_or_guest_marker(self):
        body, _ = _slice(self.witness, "def home_proof(",
                         "def open_verdict(")
        self.assertIn("if guest_marker:", body)
        self.assertIn("return 'guest-marker'", body)
        self.assertIn("if guest_shows > baseline:", body)
        self.assertIn("return 'guest-hmi-carousel-show'", body)
        self.assertIn("return 'host-focus-only (rejected)'", body)
        # none of the crash/trace diagnostics is a proof branch
        for marker in ("hmi_sig_in", "hmi_restart_timer", "NAC_RT_CRASH"):
            self.assertNotIn(marker, body, marker)

    def test_verdict_still_needs_the_guest_side(self):
        body, _ = _slice(self.witness, "def home_verdict(",
                         "def home_proof(")
        self.assertIn("return bool(home_queued and focus_now == 'hmi' "
                      "and guest_home)", body)

    def test_count_is_the_exact_requestshow_marker(self):
        count_line = [l for l in self.evidence.splitlines()
                      if "SIX_HMI_HOME_COUNT=" in l and "grep" in l]
        self.assertEqual(len(count_line), 1, count_line)
        self.assertIn('$SHOW_MARKER', count_line[0])
        self.assertIn("SHOW_MARKER='NAC_HMI_TRACE requestShow "
                      "name=MenuPopup_GeneralMenuLogic.qml'", self.evidence)
        for diagnostic in ("hmi_sig_in", "hmi_restart_timer", "NAC_RT_CRASH"):
            self.assertNotIn(diagnostic, count_line[0], diagnostic)

    def test_new_markers_are_absent_from_the_witness_proof_code(self):
        for diagnostic in ("NAC_HOME_TRACE hmi_sig_in",
                           "NAC_HOME_TRACE hmi_restart_timer",
                           "NAC_RT_HMI_CRASH_PRELOAD"):
            self.assertNotIn(diagnostic, self.witness, diagnostic)

    def test_a_log_full_of_diagnostics_still_counts_zero_shows(self):
        # Same counting rule as the witness: exact marker substrings only.
        marker = "NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml"
        log = "\n".join([
            "NAC_RT_CRASH_HANDLER_ARMED comm=HMIInternalApplication",
            "NAC_RT_CRASH sig=11 comm=HMIInternalApplication pid=7 "
            "ppid=1 tid=7 pc=376f5f5c lr=376f5f00 fault=1",
            "NAC_HOME_TRACE hmi_sig_in cmd=32 self=0x1 real=1",
            "NAC_HOME_TRACE hmi_restart_timer self=0x2 id=0x3 real=1",
        ])
        self.assertEqual(
            sum(1 for line in log.splitlines() if marker in line), 0)

    def test_evidence_capture_keeps_the_crash_markers_bounded(self):
        self.assertIn("hmi_crash_block() {", self.evidence)
        self.assertIn("head -n 400", self.evidence)
        self.assertIn("tail -n 400", self.evidence)
        self.assertIn("NAC_RT_CRASH_HANDLER_ARMED", self.evidence)
        self.assertIn("NAC_HOME_TRACE hmi_(sig_in|restart_timer)",
                      self.evidence)
        # three modes can observe the HMI death (finish, timeout, home)
        self.assertEqual(self.evidence.count("hmi_crash_block\n"),
                         3)


if __name__ == "__main__":
    unittest.main()
