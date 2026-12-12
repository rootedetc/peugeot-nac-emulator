#!/usr/bin/env python3
"""Contract + functional tests for the opt-in watchdog-kill guard.

`emulator-rt/guest-src/nac_watchdog_guard.c` implements the DistriDog
watchdog-kill refusal pattern from UPSTREAM-WATCH-2026-12-12 section 1.2
(mxtpasontop/psa_NAC-emulator guards "refuse DistriDog watchdog kills from
libZoneManagement"):

- opt-in: the guard arms only with NAC_RT_WATCHDOG_GUARD exactly "1"; without
  it kill() forwards untouched (default off, zero behavioural change);
- refusal: kill(pid, SIGKILL|SIGTERM|SIGABRT) with pid != getpid() returns -1
  with errno EPERM and logs a bounded `NAC_WATCHDOG_GUARD_REFUSED pid=...
  sig=...` line (64-line cap) - kill() of self and every other signal still
  pass through to the real kill;
- timeout scaling: the mangled ScreenInformation::setTimeout /
  DistriDog::start interposers rescale their integer argument only when
  NAC_RT_TIMEOUT_SCALE is an integer > 1 (default 1 = no-op), fail closed
  with a missing_symbol marker if the real symbol does not resolve;
- wiring: tools/prepare_rt.py builds libNacWatchdogGuard.so into the guest
  payload from this source, same -nostdlib glibc-2.18 ABI as
  libNacCrashFork.so, and NEVER links -z now (eglibc 2.18 ld.so trap);
- no shipped firmware/QML/binary byte is touched: the shim is a preload.

The functional tests run on the HOST toolchain (no QEMU, no firmware): the
shim is compiled into a host dylib and injected into a tiny kill() driver, so
the exact refusal semantics are exercised, not just read back from source.
"""
import re
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUARD = ROOT / "emulator-rt/guest-src/nac_watchdog_guard.c"
PREPARE = ROOT / "tools/prepare_rt.py"

DRIVER_SRC = r"""
#include <errno.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
int main(int argc, char **argv) {
    if (argc < 4) return 2;
    pid_t pid = strcmp(argv[1], "self") == 0 ? getpid() : (pid_t)atoi(argv[1]);
    int sig = atoi(argv[2]);
    int count = atoi(argv[3]);
    for (int i = 0; i < count; ++i) {
        errno = 0;
        int r = kill(pid, sig);
        fprintf(stderr, "RESULT %d r=%d errno=%d\n", i, r, errno);
    }
    return 0;
}
"""


def host_cc():
    return shutil.which("cc") or shutil.which("clang") or shutil.which("gcc")


def build_dylib(tmp: Path) -> Path:
    out = tmp / "libNacWatchdogGuard.dylib"
    subprocess.run([host_cc(), "-dynamiclib", "-fPIC", "-o", str(out),
                    str(GUARD)], check=True, capture_output=True, timeout=120)
    return out


def build_driver(tmp: Path) -> Path:
    src = tmp / "guard_driver.c"
    src.write_text(DRIVER_SRC)
    out = tmp / "guard_driver"
    # -Wl,-flat_namespace: with a flat namespace the driver's binds resolve at
    # load time in link order, so the inserted guard dylib wins the kill bind
    # (the macOS analogue of ELF LD_PRELOAD interposition).
    subprocess.run([host_cc(), "-O0", "-Wl,-flat_namespace",
                    "-o", str(out), str(src)],
                   check=True, capture_output=True, timeout=120)
    return out


def run_driver(dylib: Path, driver: Path, pid: str, sig: int, count: int,
               guard: bool) -> subprocess.CompletedProcess:
    env = {"DYLD_INSERT_LIBRARIES": str(dylib), "PATH": "/usr/bin:/bin"}
    if guard:
        env["NAC_RT_WATCHDOG_GUARD"] = "1"
    return subprocess.run([str(driver), pid, str(sig), str(count)],
                          capture_output=True, text=True, timeout=60, env=env)


class GuardSyntaxTest(unittest.TestCase):
    """cc -fsyntax-only on the host toolchain (offline)."""

    def test_default_build_syntax_check(self):
        cc = host_cc()
        if not cc:
            self.skipTest("no host cc")
        proc = subprocess.run([cc, "-fsyntax-only", "-Wall", str(GUARD)],
                              capture_output=True, text=True, timeout=120)
        self.assertEqual(proc.returncode, 0, f"{proc.stdout}{proc.stderr}")


class GuardContractTest(unittest.TestCase):
    """Source-level contract of nac_watchdog_guard.c."""

    def setUp(self):
        self.src = GUARD.read_text()
        self.code = re.sub(r"/\*.*?\*/", "", self.src, flags=re.S)

    def test_gate_is_exactly_one(self):
        self.assertIn('getenv("NAC_RT_WATCHDOG_GUARD")', self.code)
        self.assertIn("e[0] == '1' && e[1] == '\\0'", self.code)

    def test_interposes_kill(self):
        self.assertIn("int kill(int pid, int sig)", self.code)

    def test_refuses_only_cross_process_deadly_signals(self):
        self.assertIn("pid != getpid()", self.code)
        self.assertIn("sig == SIGKILL_N || sig == SIGABRT_N || sig == SIGTERM_N",
                      self.code)
        for constant in ("#define SIGKILL_N 9", "#define SIGABRT_N 6",
                         "#define SIGTERM_N 15"):
            self.assertIn(constant, self.code)

    def test_refusal_sets_eperm_and_returns_minus_one(self):
        self.assertIn("nac_errno_loc()", self.code)
        self.assertIn("*nac_errno_loc() = EPERM_N;", self.code)
        self.assertIn("return -1;", self.code)

    def test_refused_marker_is_bounded(self):
        self.assertIn("NAC_WATCHDOG_GUARD_REFUSED pid=%d sig=%d", self.code)
        self.assertIn("#define GUARD_MAX_REFUSED_LOGS 64", self.code)
        self.assertIn("refused_lines < GUARD_MAX_REFUSED_LOGS", self.code)
        self.assertIn("refused_lines++;", self.code)

    def test_original_kill_comes_from_rtld_next(self):
        self.assertIn('dlsym(RTLD_NEXT, "kill")', self.code)

    def test_self_kill_and_other_signals_pass_through(self):
        # The refusal branch is the ONLY early return before the real call;
        # everything else forwards (self-kills and all other signals).
        self.assertIn("return real(pid, sig);", self.code)
        self.assertIn("return (int)syscall(37L, (long)pid, (long)sig);", self.code)

    def test_timeout_scale_is_opt_in_and_default_noop(self):
        self.assertIn('getenv("NAC_RT_TIMEOUT_SCALE")', self.code)
        self.assertIn("long v = e ? strtol(e, 0, 10) : 1;", self.code)
        self.assertIn("if (v < 1) v = 1;", self.code)
        self.assertIn("if (v > 1000) v = 1000;", self.code)

    def test_timeout_hooks_target_the_two_mangled_symbols(self):
        for symbol in ("_ZN18ScreenInformation9setTimeoutEi",
                       "_ZN9DistriDog5startEi", "_ZN9DistriDog5startEv"):
            self.assertIn(f'__asm__("{symbol}")', self.code)

    def test_missing_symbol_fails_closed(self):
        self.assertIn("NAC_WATCHDOG_GUARD missing_symbol %s", self.code)
        self.assertIn("if (!real) {", self.code)

    def test_armed_marker_only_under_the_gate(self):
        self.assertIn("NAC_WATCHDOG_GUARD armed=1 scale=%d", self.code)
        armed = self.code.split("__attribute__((constructor))")[1]
        self.assertIn("if (!guard_enabled()) return;", armed)

    def test_no_firmware_bytes_or_paths_touched(self):
        # preload only: no file access at all, no firmware paths
        for banned in ("/nac/", "rootfs-nand", "fopen", "unlink(", "open("):
            self.assertNotIn(banned, self.code, banned)


class PrepareRtWiringTest(unittest.TestCase):
    """prepare_rt.py builds libNacWatchdogGuard.so into the guest payload."""

    def setUp(self):
        self.src = PREPARE.read_text()

    def test_builder_function_exists_and_runs(self):
        self.assertIn("def build_watchdog_guard():", self.src)
        self.assertIn("    build_watchdog_guard()", self.src)

    def test_output_lands_in_the_guest_payload(self):
        self.assertIn('GUEST / "libNacWatchdogGuard.so"', self.src)

    def test_source_is_the_guard_c(self):
        self.assertIn("guest-src/nac_watchdog_guard.c", self.src)

    def test_guest_abi_matches_the_other_preloads(self):
        # same glibc-2.18 -nostdlib ABI as build_crash_fork; NEVER -z now
        body = self.src.split("def build_watchdog_guard():")[1]
        body = body.split("\ndef ")[0]
        self.assertIn('"-nostdlib"', body)
        self.assertIn('"arm-linux.3.10.0-gnueabihf.2.18"', body)
        self.assertNotIn('"-z"', body)


class GuardFunctionalTest(unittest.TestCase):
    """Host-toolchain functional test: DYLD_INSERT_LIBRARIES the shim into a
    kill() driver and exercise the refusal against a live `sleep` process.
    No QEMU, no firmware bytes."""

    @classmethod
    def setUpClass(cls):
        if not host_cc():
            raise unittest.SkipTest("no host cc")
        cls.tmp = tempfile.mkdtemp(prefix="nac-guard-test-")
        cls.dylib = build_dylib(Path(cls.tmp))
        cls.driver = build_driver(Path(cls.tmp))

    def _spawn_sleeper(self):
        proc = subprocess.Popen(["/bin/sleep", "30"],
                                stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL)
        time.sleep(0.3)
        return proc

    @staticmethod
    def _results(run) -> list:
        out = []
        for line in run.stderr.splitlines():
            if line.startswith("RESULT "):
                _, i, r, e = line.split()
                out.append((int(r.split("=")[1]), int(e.split("=")[1])))
        return out

    def test_guard_off_kill_passes_through(self):
        sleeper = self._spawn_sleeper()
        try:
            run = run_driver(self.dylib, self.driver, str(sleeper.pid), 15, 1,
                             guard=False)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(self._results(run), [(0, 0)],
                             "guard must be inert without the env gate")
            time.sleep(0.5)
            self.assertIsNotNone(sleeper.poll(),
                                 "sleep should have died from the forwarded kill")
        finally:
            if sleeper.poll() is None:
                sleeper.kill()
                sleeper.wait()

    def test_guard_on_refuses_cross_process_kill_and_logs_bounded(self):
        sleeper = self._spawn_sleeper()
        try:
            run = run_driver(self.dylib, self.driver, str(sleeper.pid), 15, 70,
                             guard=True)
            self.assertIn("NAC_WATCHDOG_GUARD armed=1 scale=1", run.stderr)
            results = self._results(run)
            self.assertEqual(len(results), 70)
            self.assertTrue(all(r == -1 and e == 13 for r, e in results),
                            results[:3])
            refused = run.stderr.count("NAC_WATCHDOG_GUARD_REFUSED")
            self.assertEqual(refused, 64, "refused log must cap at 64 lines")
            self.assertIsNone(sleeper.poll(),
                              "sleep must survive the refused SIGTERM")
        finally:
            if sleeper.poll() is None:
                sleeper.kill()
                sleeper.wait()

    def test_guard_on_refuses_sigkill_too(self):
        sleeper = self._spawn_sleeper()
        try:
            run = run_driver(self.dylib, self.driver, str(sleeper.pid), 9, 1,
                             guard=True)
            self.assertEqual(self._results(run), [(-1, 13)])
            self.assertIsNone(sleeper.poll(),
                              "sleep must survive the refused SIGKILL")
        finally:
            if sleeper.poll() is None:
                sleeper.kill()
                sleeper.wait()

    def test_guard_on_self_kill_passes_through(self):
        # kill(getpid(), SIGTERM) with the guard on: forwarded -> the driver
        # terminates by SIGTERM, proving pid == getpid() is never refused.
        run = run_driver(self.dylib, self.driver, "self", 15, 1, guard=True)
        self.assertEqual(run.returncode, -15,
                         f"self-kill was refused: {run.stderr}")


if __name__ == "__main__":
    unittest.main()
