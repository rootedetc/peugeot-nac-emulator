"""Contract tests for the opt-in multi-client ProfileManagement provider (B8).

The provider (.so) is constructor-only: it has no program entry, so exec'ing
it can never run the constructor. These tests pin the lifecycle contract:

  1. it is opt-in and default-off; the stock single-client stub stays the
     default path and the default lane's timing is untouched;
  2. it is launched from hmi-start.sh:start_profile_mock(), i.e. BEFORE
     start_master_guarded decides, through the LD_PRELOAD hold pattern;
  3. readiness is the provider's own NAME_OWNED marker (printed only after
     dbus_bus_request_name returned PRIMARY_OWNER), waited for synchronously
     and bounded - not "the hold pid is alive";
  4. failures are reported and final: the hold is stopped and the later
     services.d pass cannot retry the treatment after the master decision;
  5. the sourced hook does not clobber generic caller-shell variables.

No QEMU and no build. Static checks read the shell/C sources; the behavioral
tests source the hook in a host shell with a fake hold executable and a
temporary runtime dir, so the success, name-busy, timeout and no-retry paths
run for real (the fake hold prints exactly the provider's markers).
"""
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HMI = ROOT / "emulator-rt/guest/hmi-start.sh"
HOOK = ROOT / "emulator-rt/guest/services.d/45-profile-provider-multi.sh"
PROVIDER_C = ROOT / "emulator-rt/guest-src/nac_profile_provider_multi.c"

GUARD = '[ "${NAC_RT_PROFILE_PROVIDER_MULTI:-0}" = "1" ] || {'


def hook_code():
    """Hook text without comments (comments explain what code must not do)."""
    return "\n".join(l for l in HOOK.read_text().splitlines()
                     if not l.lstrip().startswith("#"))


class ProviderIsOptIn(unittest.TestCase):
    def test_hook_defaults_off(self):
        text = HOOK.read_text()
        self.assertIn(GUARD, text)
        body = [l for l in text.splitlines()
                if l.strip() and not l.strip().startswith("#")]
        self.assertTrue(body[0].startswith(GUARD), body[0])
        self.assertIn("NAC_RT_PROFILE_PROVIDER_MULTI_OFF", text)

    def test_single_client_stub_remains_the_default(self):
        hmi = HMI.read_text()
        self.assertIn('[ "${NAC_RT_PROFILE_MOCK:-1}" = "1" ]', hmi)
        self.assertIn("LD_PRELOAD=/tmp/nac/libNacProfileMock.so", hmi)
        self.assertIn('NAC_RT_PROFILE_PROVIDER_MULTI:-0', hmi)

    def test_default_lane_timing_is_unchanged(self):
        # The hook is only sourced under the knob, and its guard is the first
        # executable line: the default lane pays nothing.
        hmi = HMI.read_text()
        src = hmi.index('. /tmp/nac/services.d/45-profile-provider-multi.sh')
        self.assertIn('if [ "${NAC_RT_PROFILE_PROVIDER_MULTI:-0}" = "1" ]; then',
                      hmi[hmi.rindex("start_profile_mock() {", 0, src):src])
        code = hook_code()
        self.assertNotIn("sleep", code[:code.index("NAC_RT_PROFILE_PROVIDER_MULTI_OFF")])


class LaunchedAtThePreMasterBoundary(unittest.TestCase):
    def setUp(self):
        self.hmi = HMI.read_text()
        self.hook = HOOK.read_text()

    def test_hook_is_sourced_inside_start_profile_mock(self):
        fn = self.hmi.index("start_profile_mock() {")
        hook = self.hmi.index("45-profile-provider-multi.sh", fn)
        stub = self.hmi.index("LD_PRELOAD=/tmp/nac/libNacProfileMock.so", fn)
        self.assertLess(hook, stub,
                        "multi provider must be decided before the single stub")

    def test_profile_start_precedes_the_master_decision(self):
        call = self.hmi.index("app|combined) start_profile_mock ;;")
        master = self.hmi.index("        start_master_guarded\n")
        self.assertLess(call, master,
                        "start_profile_mock must run before start_master_guarded")

    def test_master_guard_waits_on_the_multi_hold_process(self):
        self.assertIn("nac_wait_mock com.ovip.afw.ProfileManagement",
                      self.hmi)
        self.assertIn("/tmp/nac-profile-multi.pid sleep profile", self.hmi)

    def test_fallback_is_based_on_readiness_not_pid_liveness(self):
        fn = self.hmi.index("start_profile_mock() {")
        gate = self.hmi.index('[ "${NAC_RT_PROFILE_MOCK:-1}" = "1" ] || {', fn)
        block = self.hmi[fn:gate]
        self.assertNotIn("kill -0", block,
                         "a live hold pid is not ownership")
        self.assertIn("nac_pm_rc=$?", block)
        self.assertIn('[ "$nac_pm_rc" = 0 ] && return 0', block)

    def test_no_fallback_after_explicit_profile_mock_0(self):
        self.hmi.index('NAC_RT_PROFILE_PROVIDER_MULTI_NO_FALLBACK')
        self.assertIn(
            'NAC_RT_PROFILE_PROVIDER_MULTI_NO_FALLBACK reason=not_ready mock=0',
            self.hmi)
        # ... and the stock gate below still decides, so MOCK=0 starts nothing
        self.assertIn(
            '[ "${NAC_RT_PROFILE_MOCK:-1}" = "1" ] || { echo NAC_RT_PROFILE_MOCK_SKIPPED; return 0; }',
            self.hmi)

    def test_failed_pre_master_treatment_cannot_be_retried(self):
        check = self.hook.index('NAC_RT_PROFILE_PROVIDER_MULTI_SKIPPED reason=premaster_failed')
        launch = self.hook.index('NAC_RT_PROFILE_PROVIDER_MULTI_ON so=')
        self.assertLess(check, launch)
        self.assertIn('nac_pm_failed=$nac_pm_dir/nac-profile-multi.failed',
                      self.hook)
        self.assertIn(': >"$nac_pm_failed"', self.hook)


class ConstructorOnlySoUsesTheHoldPattern(unittest.TestCase):
    def setUp(self):
        self.code = hook_code()

    def test_never_execs_the_shared_object(self):
        self.assertNotIn('exec "$so"', self.code)
        self.assertNotIn("exec $so", self.code)

    def test_preloads_into_a_sacrificial_hold_process(self):
        self.assertIn('LD_PRELOAD="$nac_pm_so" "$nac_pm_hold" sleep 86400',
                      self.code)
        self.assertIn('echo "$nac_pm_hold_pid" >"$nac_pm_pidfile"', self.code)

    def test_readiness_wait_is_synchronous(self):
        lines = self.code.splitlines()
        hold = next(i for i, l in enumerate(lines)
                    if "LD_PRELOAD=" in l and "$nac_pm_hold" in l)
        self.assertTrue(lines[hold].rstrip().endswith("&"), lines[hold])
        # nothing after the launch is backgrounded: the caller consumes the
        # return status of the foreground wait
        for line in lines[hold + 1:]:
            s = line.rstrip()
            # a lone background '&', not the '&&' of a short-circuit
            self.assertFalse(s.endswith("&") and not s.endswith("&&"), line)
        self.assertIn("while [ \"$nac_pm_n\" -lt \"$nac_pm_limit\" ]", self.code)
        self.assertIn("sleep 1", self.code)


class ReadinessComesFromTheProvider(unittest.TestCase):
    """Marker order is read from the shipped provider source, not assumed."""

    def setUp(self):
        self.c = PROVIDER_C.read_text()
        self.hook = hook_code()

    def test_name_owned_precedes_ready_in_the_provider(self):
        owned = self.c.index('"NAC_PROFILE_MULTI_NAME_OWNED')
        ready = self.c.index('"NAC_PROFILE_MULTI_READY')
        self.assertLess(owned, ready)
        # ... and it is printed only after RequestName returned a name
        req = self.c.index("dbus_bus_request_name(conn, PROFILE_NAME")
        self.assertLess(req, owned)

    def test_hook_waits_on_the_ownership_marker(self):
        self.assertIn("NAC_PROFILE_MULTI_NAME_OWNED", self.hook)
        self.assertIn('if [ "$nac_pm_state" = owned ]', self.hook)
        self.assertIn("NAC_RT_PROFILE_PROVIDER_MULTI_NAME_OWNED=1", self.hook)

    def test_terminal_failure_markers_are_the_providers(self):
        for marker in ("NAC_PROFILE_MULTI_NAME_BUSY", "NAC_PROFILE_MULTI_NO_BUS"):
            self.assertIn(marker, self.c)
            self.assertIn(marker, self.hook)

    def test_timeout_is_bounded_and_named(self):
        self.assertIn("NAC_RT_PROFILE_MULTI_WAIT:-5", self.hook)
        self.assertIn("nac_pm_state=timeout", self.hook)


class FailureIsReported(unittest.TestCase):
    def setUp(self):
        self.code = hook_code()

    def test_missing_binary_is_named_and_not_ready(self):
        self.assertIn("NAC_RT_PROFILE_PROVIDER_MULTI_MISSING path=$nac_pm_so",
                      self.code)
        missing = self.code[self.code.index("NAC_RT_PROFILE_PROVIDER_MULTI_MISSING"):]
        self.assertIn("return 1", missing)

    def test_not_serving_hold_is_stopped(self):
        self.assertIn("NAC_RT_PROFILE_PROVIDER_MULTI_FAIL reason=$nac_pm_state",
                      self.code)
        self.assertIn('kill "$nac_pm_hold_pid"', self.code)
        self.assertIn('rm -f "$nac_pm_pidfile"', self.code)
        self.assertIn("return 1", self.code[self.code.index("_FAIL reason"):])


class VariableHygiene(unittest.TestCase):
    def test_sourced_code_assigns_only_namespaced_shell_variables(self):
        for line in hook_code().splitlines():
            m = re.match(r"\s*([a-z_][a-z0-9_]*)=", line)
            if m:
                self.assertTrue(m.group(1).startswith("nac_pm_"),
                                "generic variable leaks into caller: " + line)
        # uppercase assignments are per-command env, not shell state
        for line in hook_code().splitlines():
            m = re.match(r"\s*([A-Z_][A-Z0-9_]*)=", line)
            if m:
                self.assertIn(m.group(1), ("NAC_PROFILE_MULTI_USER",
                                           "NAC_PROFILE_MULTI_OP1_MS",
                                           "NAC_PROFILE_MULTI_OP2_MS",
                                           "LD_PRELOAD"), line)


class BehaviourWithAFakeHold(unittest.TestCase):
    """Source the hook for real; the hold is a script that prints the
    provider's markers, so the readiness decision runs exactly as in the
    guest."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.so = self.dir / "libNacProfileProviderMulti.so"
        self.so.write_bytes(b"not-a-real-so\n")
        # the hook stands down if a single-client stub is live; never the case
        # on a host, but do not depend on it
        stub = Path("/tmp/nac-profile-mock.pid")
        if stub.exists():
            try:
                os.kill(int(stub.read_text().strip() or "0"), 0)
                self.skipTest("a live single-client stub pidfile exists")
            except (OSError, ValueError):
                pass

    def tearDown(self):
        pidfile = self.dir / "nac-profile-multi.pid"
        if pidfile.exists():
            try:
                os.kill(int(pidfile.read_text().strip()), 15)
            except (OSError, ValueError):
                pass
        self.tmp.cleanup()

    def _hold(self, marker=None):
        p = self.dir / ("hold-%s.sh" % (marker or "silent"))
        body = "#!/bin/sh\n"
        if marker:
            body += 'echo "%s name=com.ovip.afw.ProfileManagement"\n' % marker
        body += "exec sleep 30\n"
        p.write_text(body)
        p.chmod(0o755)
        return p

    def _run(self, hold, wait="2"):
        env = {k: v for k, v in os.environ.items()
               if not k.startswith("NAC_RT_PROFILE_")}
        env.update({
            "NAC_RT_PROFILE_PROVIDER_MULTI": "1",
            "NAC_RT_PROFILE_MULTI_SO": str(self.so),
            "NAC_RT_PROFILE_MULTI_DIR": str(self.dir),
            "NAC_RT_PROFILE_MULTI_HOLD": str(hold),
            "NAC_RT_PROFILE_MULTI_WAIT": wait,
        })
        r = subprocess.run(["sh", "-c", '. "$1"; echo "HOOK_RC=$?"',
                            "sh", str(HOOK)],
                           env=env, capture_output=True, text=True, timeout=30)
        self.assertIn("HOOK_RC=", r.stdout, r.stderr)
        return int(r.stdout.rsplit("HOOK_RC=", 1)[1].strip()), r.stdout

    def test_name_owned_is_success(self):
        rc, out = self._run(self._hold("NAC_PROFILE_MULTI_NAME_OWNED"))
        self.assertEqual(rc, 0, out)
        self.assertIn("NAC_RT_PROFILE_PROVIDER_MULTI_NAME_OWNED=1", out)
        self.assertTrue((self.dir / "nac-profile-multi.pid").exists())

    def test_name_busy_is_failure_and_stops_the_hold(self):
        rc, out = self._run(self._hold("NAC_PROFILE_MULTI_NAME_BUSY"))
        self.assertEqual(rc, 1, out)
        self.assertIn("NAC_RT_PROFILE_PROVIDER_MULTI_FAIL reason=name_busy", out)
        self.assertFalse((self.dir / "nac-profile-multi.pid").exists())
        self.assertTrue((self.dir / "nac-profile-multi.failed").exists())

    def test_no_marker_times_out_and_is_final(self):
        rc, out = self._run(self._hold(), wait="1")
        self.assertEqual(rc, 1, out)
        self.assertIn("NAC_RT_PROFILE_PROVIDER_MULTI_FAIL reason=timeout", out)
        self.assertFalse((self.dir / "nac-profile-multi.pid").exists())
        # a second pass (the post-master services.d pass) must not retry
        rc2, out2 = self._run(self._hold("NAC_PROFILE_MULTI_NAME_OWNED"))
        self.assertEqual(rc2, 1, out2)
        self.assertIn("NAC_RT_PROFILE_PROVIDER_MULTI_SKIPPED reason=premaster_failed",
                      out2)
        self.assertFalse((self.dir / "nac-profile-multi.pid").exists())

    def test_missing_so_returns_not_ready(self):
        self.so.unlink()
        rc, out = self._run(self._hold())
        self.assertEqual(rc, 1, out)
        self.assertIn("NAC_RT_PROFILE_PROVIDER_MULTI_MISSING", out)

    def test_knob_off_is_a_no_op(self):
        env = {k: v for k, v in os.environ.items()
               if not k.startswith("NAC_RT_PROFILE_")}
        r = subprocess.run(["sh", "-c", '. "$1"; echo "HOOK_RC=$?"',
                            "sh", str(HOOK)],
                           env=env, capture_output=True, text=True, timeout=30)
        self.assertIn("NAC_RT_PROFILE_PROVIDER_MULTI_OFF", r.stdout)
        self.assertIn("HOOK_RC=0", r.stdout)


if __name__ == "__main__":
    unittest.main()
