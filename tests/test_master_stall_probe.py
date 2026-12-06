#!/usr/bin/env python3
"""Contract tests for the master-init stall observers (no QEMU, no guest).

`emulator-rt/guest-src/nac_master_stall_timing.c` and `_dump.c` are preloaded
into the REAL UIFwkMasterProcess only by `tools/master_stall_probe.py`; the
guard hands them over through `NAC_MASTER_PRELOAD` and records the blocked
thread's pc/lr/sp + kernel wait channel after the master requested
org.ovip.uifwk without taking ownership.

These tests pin: the interposed symbol and its ABI, the markers, the
inert-by-default gate, the RTLD_NEXT resolver guard, the host-side ABI proof,
and the opt-in wiring in hmi-start.sh / nac-fake-unit.sh / the probe.
"""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
TIMING = ROOT / "emulator-rt/guest-src/nac_master_stall_timing.c"
DUMP = ROOT / "emulator-rt/guest-src/nac_master_stall_dump.c"
FAULT = ROOT / "emulator-rt/guest-src/nac_master_fault.c"
HMI_START = ROOT / "emulator-rt/guest/hmi-start.sh"
FAKE_UNIT = ROOT / "emulator-rt/guest/nac-fake-unit.sh"
PROBE = ROOT / "tools/master_stall_probe.py"

CREATE_METHOD_CALL = "_ZN12QDBusMessage16createMethodCallERK7QStringS2_S2_S2_"


class TimingObserverTest(unittest.TestCase):
    def setUp(self):
        self.text = TIMING.read_text()

    def test_interposes_create_method_call_with_the_bridge_abi(self):
        # the same signature the tracked bridge observer uses: hidden sret,
        # then the four QString const references
        self.assertIn('__asm__("%s")' % CREATE_METHOD_CALL, self.text)
        self.assertIn("void *out, const void *service, const void *path, "
                      "const void *iface,", self.text)
        # and calls the original with exactly those arguments
        self.assertIn(")(out, service, path, iface, method)", self.text)

    def test_log_line_is_pinned(self):
        self.assertIn("NAC_MASTER_CALL_MS t=%ld pid=%d svc=%s iface=%s method=%s",
                      self.text)
        self.assertIn("NAC_MASTER_TIMING_READY pid=%d", self.text)

    def test_inert_by_default(self):
        self.assertIn('getenv("NAC_MASTER_TIMING")', self.text)
        self.assertIn("(e && e[0] == '1' && e[1] == '\\0') ? 1 : 0", self.text)
        self.assertIn("if (timing_on()) {", self.text)

    def test_missing_symbol_cannot_break_the_master(self):
        self.assertIn("dlsym(RTLD_NEXT,", self.text)
        self.assertIn("return real ?", self.text)
        self.assertNotIn("real(out", self.text.replace(
            ")(out, service, path, iface, method)", ""))

    def test_only_observes(self):
        for banned in ("dbus_", "glDraw", "QPainter", "eglSwapBuffers",
                       "SDL_", "kill(", "signal("):
            self.assertNotIn(banned, self.text)


class DumpObserverTest(unittest.TestCase):
    def setUp(self):
        self.text = DUMP.read_text()

    def test_markers_are_pinned(self):
        for marker in ("MS_DUMP_BEGIN pid=", "MS_DUMP_WCHAN", "MS_DUMP_STACK",
                       "MS_DUMP_STAT", "MS_DUMP_END", "NAC_MASTER_DUMP_READY pid="):
            self.assertIn(marker, self.text, marker)

    def test_context_offsets_match_the_arm_sigcontext(self):
        # ucontext_t on ARM: uc_mcontext (struct sigcontext) starts at +0x14;
        # arm_sp/arm_lr/arm_pc are +0x54/+0x58/+0x5c. The observer used
        # +0x38/+0x40/+0x44 (= arm_r6/r8/r9) and probe-a5 printed addresses
        # outside every executable mapping. libNacCrash.so is the proven
        # reference: it reads u[21]/u[22]/u[23] = those same offsets.
        self.assertIn("words[0x5c / 4]", self.text)
        self.assertIn("words[0x58 / 4]", self.text)
        self.assertIn("words[0x54 / 4]", self.text)
        self.assertIn("ucontext_t, ARM EABI", self.text)
        self.assertNotIn("words[0x44 / 4]", self.text)
        self.assertNotIn("words[0x38 / 4]", self.text)
        crash = (ROOT / "emulator-rt/guest-src/nac_crash.c").read_text()
        for idx in ("u[21]", "u[22]", "u[23]"):
            self.assertIn(idx, crash)
        # sp=21, lr=22, pc=23 words == 0x54, 0x58, 0x5c
        self.assertEqual([21 * 4, 22 * 4, 23 * 4], [0x54, 0x58, 0x5c])

    def test_sigaction_abi_is_the_glibc_arm_one(self):
        # struct sigaction on glibc ARM: handler, 128-byte sigset_t, flags,
        # restorer; SA_SIGINFO = 4. A wrong layout here would corrupt the
        # guest's signal disposition.
        self.assertIn("unsigned long mask[32]", self.text)
        self.assertIn("#define SA_SIGINFO 4", self.text)
        self.assertIn("if (!words) return;", self.text)

    def test_inert_by_default_and_bounded(self):
        self.assertIn('getenv("NAC_MASTER_DUMP")', self.text)
        self.assertIn("if (!v || v[0] != '1' || v[1] != '\\0') return;", self.text)
        self.assertIn('getenv("NAC_MASTER_DUMP_MAX")', self.text)
        self.assertIn("dump_count >= max", self.text)

    def test_does_not_replace_the_handler_semantics(self):
        # one handler, SIGUSR1, no ptrace/debugger, no reply - and installed
        # with sigaction(SA_SIGINFO) so the third argument really is a
        # ucontext_t (signal() handed the handler a garbage pointer and the
        # reader faulted at 0x25c, 2026-12-06).
        self.assertIn("#define SIGUSR1_NR 10", self.text)
        self.assertIn("sa.flags = SA_SIGINFO", self.text)
        self.assertIn("sigaction(SIGUSR1_NR, &sa, 0)", self.text)
        self.assertNotIn("signal(SIGUSR1_NR", self.text)
        code = self.text[self.text.index("#define SIGUSR1_NR"):]
        for banned in ("ptrace(", "PTRACE", "dbus_"):
            self.assertNotIn(banned, code)


class FaultObserverTest(unittest.TestCase):
    """nac_master_fault.c: record the faulting context behind the shipped
    backtracer without replacing it (SIGSEGV handler chaining)."""

    def setUp(self):
        self.text = FAULT.read_text()

    def test_marker_and_ready_line_are_pinned(self):
        self.assertIn('"NAC_MASTER_FAULT pid="', self.text)
        self.assertIn('"NAC_MASTER_FAULT_READY\\n", 23', self.text)
        self.assertIn("/tmp/nac-master-fault.log", self.text)

    def test_context_offsets_match_the_arm_sigcontext(self):
        # same ARM ucontext_t offsets as nac_crash.c / the dump observer:
        # sp +0x54, lr +0x58, pc +0x5c, fault_address +0x64.
        for word in ("w[0x5c / 4]", "w[0x58 / 4]", "w[0x54 / 4]",
                     "w[0x64 / 4]"):
            self.assertIn(word, self.text)
        self.assertNotIn("w[0x38 / 4]", self.text)
        self.assertNotIn("w[0x44 / 4]", self.text)

    def test_inert_by_default(self):
        self.assertIn('getenv("NAC_MASTER_FAULT")', self.text)
        self.assertIn("v[0] != '1' || v[1] != '\\0'", self.text)

    def test_chains_to_the_shipped_handler(self):
        # the shipped backtracer must still run: remember what it installed
        # through sigaction/signal, call its wrapper, and keep the fatal
        # default (reset + re-raise) when there was none.
        self.assertIn("s->handler = act->handler", self.text)
        self.assertIn("if (s->flags & SA_SIGINFO)", self.text)
        self.assertIn("kill(getpid(), sig)", self.text)
        # and it must not fake or replace semantics
        code = self.text[self.text.index("int sigaction("):]
        for banned in ("dbus_", "ptrace("):
            self.assertNotIn(banned, code)


class GuardWiringTest(unittest.TestCase):
    def setUp(self):
        self.text = HMI_START.read_text()

    def test_dump_is_opt_in_and_after_the_verdict(self):
        self.assertIn('"${NAC_MASTER_DUMP_ON_STALL:-0}" = "1"', self.text)
        self.assertIn("master_stall_dump \"$mp\"", self.text)
        self.assertIn("NAC_MASTER_STALL_POINT seen=RequestName", self.text)
        self.assertIn('kill -USR1 "$mp"', self.text)
        # the dump runs after the ownership wait line and before the retry kill
        guard = self.text[self.text.index("start_master_guarded() {"):]
        guard = guard[:guard.index("\n}\n")]
        wait = guard.index('echo "NAC_MASTER_WAIT owned=$owned_now')
        dump = guard.index('master_stall_dump "$mp"')
        retry = guard.index("NAC_MASTER_RETRY reason=not_owned attempt=2")
        self.assertLess(wait, dump)
        self.assertLess(dump, retry)

    def test_preload_hand_off_is_opt_in(self):
        self.assertIn('"${NAC_MASTER_PRELOAD:-}"', self.text)
        # the wrapper carries the list; the guard shell no longer exports it
        self.assertIn("NAC_MASTER_PRELOAD path=$NAC_MASTER_PRELOAD", self.text)
        # default run (no NAC_MASTER_PRELOAD) keeps the historical start line
        self.assertIn("start_master_guarded", self.text)
        self.assertIn("/bin/sh /tmp/nac/nac-fake-unit.sh \\\n"
                      "                ovip-sys-hmi-uifwkmasterprocess.service", self.text)

    def test_wrappers_carry_the_preload_across_exec(self):
        text = FAKE_UNIT.read_text()
        self.assertIn('"${NAC_MASTER_PRELOAD:-}"', text)
        self.assertIn('LD_PRELOAD="${NAC_MASTER_PRELOAD}${LD_PRELOAD:+:$LD_PRELOAD}" '
                      'exec "$@"', text)
        # default path unchanged: a bare exec with no LD_PRELOAD
        self.assertTrue(text.rstrip().endswith('exec "$@"'))

    def test_preload_gates_do_not_leak_into_the_guard_shell(self):
        # probe-a1: exporting LD_PRELOAD from master_preload_env poisoned
        # cat/grep/dbus-send ("symbol lookup error"), so the guard could not
        # read its own master pid. Only the two gates may be exported; the
        # observers reach the master through NAC_MASTER_PRELOAD + the wrapper.
        body = self.text[self.text.index("master_preload_env() {"):
                         self.text.index("master_pid() {")]
        self.assertIn("export NAC_MASTER_TIMING=1 NAC_MASTER_DUMP=1", body)
        self.assertNotIn("export LD_PRELOAD", body)

    def test_early_dump_is_opt_in_and_bounded(self):
        # probe-a2: the master was gone at the 60 s verdict, so the post-verdict
        # SIGUSR1 was skipped. The early dumper must stay read-only, bounded to
        # the observer's 3 dumps, and stop as soon as the pid is gone.
        guard = self.text[self.text.index("start_master_guarded() {"):]
        guard = guard[:guard.index("\n}\n")]
        self.assertIn('"${NAC_MASTER_DUMP_EARLY_SECS:-0}" -gt 0', guard)
        self.assertIn("NAC_MASTER_DUMP_EARLY signalled=1 pid=$mp n=$n", guard)
        self.assertIn("NAC_MASTER_DUMP_EARLY gone pid=$mp n=$n", guard)
        self.assertIn("NAC_MASTER_DUMP_EARLY gone_before_ready pid=$mp", guard)
        self.assertIn("NAC_MASTER_DUMP_EARLY not_ready pid=$mp", guard)
        self.assertIn('while [ "$n" -le 3 ]', guard)
        self.assertIn('kill -USR1 "$mp"', guard)
        # never signal the pre-exec wrapper shell: wait for the observer
        ready_at = guard.index("NAC_MASTER_DUMP_READY pid=$mp")
        signal_at = guard.index('kill -USR1 "$mp"')
        self.assertLess(ready_at, signal_at)

    def test_master_pid_falls_back_to_comm_for_the_dump(self):
        # An empty pid file must not silently skip SIGUSR1; the wrapper execs
        # in place, so /proc/<pid>/comm is stable.
        self.assertIn("master_pid() {", self.text)
        self.assertIn("[ -n \"$mp\" ] || mp=$(master_pid)", self.text)
        body = self.text[self.text.index("master_pid() {"):
                         self.text.index("start_master_guarded() {")]
        self.assertIn("UIFwkMasterProce", body)
        self.assertIn("/proc/[0-9]*", body)


class ProbeTest(unittest.TestCase):
    def setUp(self):
        self.text = PROBE.read_text()

    def test_alternatives_are_labelled(self):
        self.assertIn('ALTERNATIVES = ("E", "A", "B1", "B2", "C", "F")', self.text)
        self.assertIn('--alternative', self.text)

    def test_run_dir_exists_but_console_log_does_not(self):
        # qemu_rt3 sets the child QEMU's TMPDIR to --run-dir: a MISSING run dir
        # killed QEMU with ENOENT (probe-a2); a pre-created console.log kills it
        # with "xb" (probe-a). The probe must create the dir only.
        self.assertIn("run_dir.exists()", self.text)
        self.assertIn("refusing to reuse a run dir", self.text)
        self.assertIn("run_dir.mkdir()", self.text)
        self.assertNotIn("run_dir / \"console.log\").touch", self.text)
        self.assertNotIn('console = run_dir / "console.log"', self.text)

    def test_probe_never_builds_the_lane(self):
        # the lane build is the caller's business (prepare_rt is expensive):
        # only prepare_rt.record is used, to append the probe's overlay
        self.assertNotIn("prepare_rt.main", self.text)
        self.assertIn("prepare_rt.record(", self.text)
        self.assertIn('"--console-commands"', self.text)

    def test_observers_leave_the_default_boot_byte_identical(self):
        # E adds nothing to the initrd and sets no observer env; only main()
        # decides that, through its alternative gate
        main = self.text[self.text.index("def main("):]
        self.assertIn('if alt != "E":', main)
        self.assertIn('if alt == "C":', main)
        self.assertIn('env.update(obs["env"])', main)
        # the guard's observed-handle markers are what the report is built on
        self.assertIn("MS_DUMP_WCHAN", self.text)

    def test_stream_port_follows_the_gate_slot(self):
        # Fleet brief 2026-11-29: slots shift every 55xx port by 100*(slot-1).
        # probe-a1/a2 (2026-11-29) died on an occupied default port, so the
        # probe derives its port from NAC_QEMU_SLOT instead of hard-coding one.
        self.assertIn("def lane_slot()", self.text)
        self.assertIn("_slots_module().slot_ports(slot)[0]", self.text)
        self.assertIn("def _slots_module()", self.text)
        self.assertIn('os.environ.get("NAC_QEMU_SLOT")', self.text)
        for key in ("NAC_RT_STREAM_PARK_PORT", "NAC_RT_PORT", "NAC_RT_HMI_PORT"):
            self.assertIn(key, self.text[self.text.index("def lane_stream_port()"):])
        # no guessed default: refuse instead, and refuse an occupied port
        self.assertIn("no stream port: run under the multi-slot gate", self.text)
        self.assertIn("already in use by another lane", self.text)
        self.assertNotIn('LANE_ENV["NAC_RT_PORT"]', self.text)

    def test_qemu_own_error_survives_an_aborted_lane(self):
        self.assertIn("def _quote_qemu_error(", self.text)
        self.assertIn('"qemu-stderr.log"', self.text)

    def test_stop_condition_is_a_verdict_only(self):
        # probe-a3: the probe matched the echo text of its own source/scripts
        # ('NAC_MASTER_WAIT owned=1' appears in the script body it copies into
        # the initrd) and stopped a healthy boot after ~2 min.
        self.assertIn('NAC_MASTER_WAIT owned=[01] wait=\\d+s attempt=', self.text)
        self.assertIn("NAC_MASTER_START_FAILED attempts=", self.text)
        self.assertNotIn('"|NAC_MASTER_STALL_POINT", text)', self.text)

    def test_guest_console_is_the_evidence_of_record(self):
        # probe-a3/a4: the probe polled the evidence file (qemu_rt3 startup
        # lines only), so a booted run left no markers at all
        self.assertIn('run_dir / "console.log"', self.text)
        self.assertIn('"guest-console.log"', self.text)
        self.assertIn("guest_console=run_dir / \"console.log\"", self.text)

    def test_every_console_read_tolerates_a_missing_file(self):
        # probe-a5: the early-abort path read the evidence console directly and
        # crashed with FileNotFoundError instead of writing a NO-CLAIM record
        self.assertIn("def _read_text(path: Path)", self.text)
        self.assertIn('_read_text(run_dir / "console.log")', self.text)
        self.assertNotIn('console.read_text(errors="replace")', self.text)

    def test_a_run_never_reuses_an_evidence_dir(self):
        # a re-used path let a stale console.log from an aborted attempt sit
        # inside the next run's evidence dir (probe-a4)
        self.assertIn("already has files; ", self.text)
        self.assertIn("use a new --evidence path", self.text)

    def test_lane_output_has_its_own_file(self):
        # qemu_rt3's stdout used to be redirected onto the evidence console.log
        self.assertIn('lane_log = evidence / "lane-stdout.log"', self.text)
        self.assertIn("lane: ", self.text)

    def test_harness_only_mode_proves_the_handshake_and_stops(self):
        # five slot attempts, no verdict: the harness itself is validated first
        self.assertIn('"--harness-only"', self.text)
        self.assertIn("guest confirmed the entry (NAC_ROOTFS_OK)", self.text)
        self.assertIn("HARNESS_CONFIRMED guest entry proved by qemu_rt3", self.text)
        self.assertIn('"harness_confirmed"', self.text)
        self.assertIn('"qemu_broken_pipe"', self.text)

    def test_harness_verdict_is_read_from_qemu_rt3s_own_output(self):
        # harness-1 booted with the entry confirmed, but the probe searched only
        # the guest + evidence consoles and reported harness_confirmed=false
        self.assertIn('_read_text(lane_log)', self.text)
        self.assertIn('_read_text(evidence / "lane-stdout.log")', self.text)

    def test_evidence_records_the_verdict(self):
        for key in ('"master_wait"', '"master_owned_attempt1"', '"stall_point"',
                    '"post_requestname"', '"vehicle_tested": False',
                    '"installable": False'):
            self.assertIn(key, self.text, key)
        self.assertTrue(re.search(r"probe\.json", self.text))

    def test_a_verdict_does_not_kill_the_dump(self):
        # hmi-start prints NAC_MASTER_WAIT, then signals SIGUSR1, sleeps 1 s
        # and copies stderr. probe-a6-style stopping on the verdict line would
        # kill QEMU first; keep polling for MS_DUMP_END for a bounded grace.
        self.assertIn("DUMP_GRACE_S", self.text)
        self.assertIn('want_dump = alt not in ("E", "F")', self.text)
        self.assertIn('"MS_DUMP_END" in text', self.text)
        self.assertIn("time.monotonic() - verdict_at >= DUMP_GRACE_S", self.text)

    def test_the_dump_file_is_fetched_not_trusted_to_the_uart(self):
        # probe-a4: the observer ran but the UART kept only MS_DUMP_END. The
        # probe now cats /tmp/nac-master-dump.log (and the master log) through
        # extra.cmd after the verdict and waits for a fetch marker.
        self.assertIn("FETCH_COMMAND", self.text)
        self.assertIn("/tmp/nac-master-dump.log", self.text)
        self.assertIn("NAC_DUMP_FETCH_END", self.text)
        self.assertIn('run_dir / "extra.cmd"', self.text)
        self.assertIn("FETCH_WAIT_S", self.text)

    def test_profile_mock_timing_is_not_a_master_preload(self):
        # The profile-mock timing source is a whole stub whose constructor owns
        # a bus name and loops; preloading it into the master/guard helpers
        # wedges them (probe-a1). Only the master observer/safe dump list.
        obs = self.text[self.text.index("TIMING_OBSERVERS = ("):
                        self.text.index("DUMP_OBSERVER =")]
        self.assertIn("libNacMasterStallTiming.so", obs)
        self.assertNotIn("libNacProfileMockTiming.so", obs)
        build = self.text[self.text.index("def observability("):
                          self.text.index("def patch_launcher(")]
        self.assertNotIn("nac_profile_mock_timing.c", build)

    def test_attribution_fields_are_in_the_report(self):
        for key in ('"requestname_seen"', '"dump_ready"', '"master_preload"',
                    '"svc_wait"', '"mock_owner"', '"crash_lines"',
                    '"fetch_done"', '"dump_one"', '"threads"', '"maps"'):
            self.assertIn(key, self.text, key)


class MasterEnvForwardingTest(unittest.TestCase):
    """The probe exports the observers into its own env; qemu_rt3 must forward
    them and split them off the 1015-byte entry line."""

    def setUp(self):
        self.text = (ROOT / "tools/qemu_rt3.py").read_text()

    def test_master_observer_knobs_are_forwarded(self):
        verbatim = self.text[self.text.index("for name in ('NAC_MOCK_BROKER'"):]
        verbatim = verbatim[:verbatim.index("assignments[name] = os.environ[name]")]
        for key in ("NAC_MASTER_PRELOAD", "NAC_MASTER_DUMP_ON_STALL",
                    "NAC_MASTER_DUMP_EARLY_SECS",
                    "NAC_MASTER_DUMP_READY_WAIT_SECS",
                    "NAC_MASTER_OWN_WAIT_SECS", "NAC_MASTER_SVC_WAIT_SECS"):
            self.assertIn(f"'{key}'", verbatim, key)

    def test_master_knobs_ride_the_diag_preamble(self):
        block = self.text[self.text.index("DIAG_ENV_PREFIXES = ("):
                          self.text.index("def split_diag_env(")]
        self.assertIn("'NAC_MASTER_',", block)


if __name__ == "__main__":
    unittest.main()
