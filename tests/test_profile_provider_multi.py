"""Contract tests for the opt-in multi-client ProfileManagement provider (B8).

The provider (.so) is constructor-only: it has no program entry, so exec'ing
it can never run the constructor. These tests pin the lifecycle contract:

  1. it is opt-in and default-off; the stock single-client stub stays the
     default path;
  2. it is launched from hmi-start.sh:start_profile_mock(), i.e. BEFORE
     start_master_guarded decides, through the LD_PRELOAD hold pattern;
  3. failures are reported (missing .so / name busy / no bus) and the hold
     process is stopped instead of lingering with no bus name.

No QEMU and no build: the hook is read as text, and its two early-exit paths
are executed in a plain host shell (they touch nothing).
"""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HMI = ROOT / "emulator-rt/guest/hmi-start.sh"
HOOK = ROOT / "emulator-rt/guest/services.d/45-profile-provider-multi.sh"


class ProviderIsOptIn(unittest.TestCase):
    def test_hook_defaults_off(self):
        text = HOOK.read_text()
        guard = '[ "${NAC_RT_PROFILE_PROVIDER_MULTI:-0}" = "1" ] || {'
        self.assertIn(guard, text)
        body = [l for l in text.splitlines()
                if l.strip() and not l.strip().startswith("#")]
        self.assertTrue(body[0].startswith(guard), body[0])
        self.assertIn("NAC_RT_PROFILE_PROVIDER_MULTI_OFF", text)

    def test_single_client_stub_remains_the_default(self):
        hmi = HMI.read_text()
        # the stock stub and its default-on gate are untouched
        self.assertIn('[ "${NAC_RT_PROFILE_MOCK:-1}" = "1" ]', hmi)
        self.assertIn("LD_PRELOAD=/tmp/nac/libNacProfileMock.so", hmi)
        # the multi path is a separate opt-in, not a rewrite of the default
        self.assertIn('NAC_RT_PROFILE_PROVIDER_MULTI:-0', hmi)


class LaunchedAtThePreMasterBoundary(unittest.TestCase):
    def setUp(self):
        self.hmi = HMI.read_text()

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

    def test_second_hook_pass_is_a_no_op(self):
        # rt-start.sh sources the hook directory again after the master; the
        # pid guard must stand the second pass down instead of double-owning.
        self.assertIn("NAC_RT_PROFILE_PROVIDER_MULTI_ALREADY", HOOK.read_text())


class ConstructorOnlySoUsesTheHoldPattern(unittest.TestCase):
    def setUp(self):
        self.text = HOOK.read_text()

    def test_never_execs_the_shared_object(self):
        # code only: the header explains why exec'ing the .so is wrong
        code = "\n".join(l for l in self.text.splitlines()
                         if not l.lstrip().startswith("#"))
        self.assertNotIn('exec "$so"', code)
        self.assertNotIn("exec $so", code)

    def test_preloads_into_a_sacrificial_hold_process(self):
        self.assertIn('LD_PRELOAD="$so" /bin/busybox sleep 86400', self.text)
        self.assertIn('echo "$hold_pid" >"$pidfile"', self.text)

    def test_launch_happens_before_any_post_master_marker(self):
        self.assertIn("NAC_RT_PROFILE_PROVIDER_MULTI_ON so=", self.text)
        self.assertIn("NAC_RT_PROFILE_PROVIDER_MULTI_PID pid=$hold_pid",
                      self.text)


class FailureIsReported(unittest.TestCase):
    def setUp(self):
        self.text = HOOK.read_text()

    def test_missing_binary_is_named(self):
        self.assertIn("NAC_RT_PROFILE_PROVIDER_MULTI_MISSING path=$so",
                      self.text)

    def test_not_serving_hold_is_stopped(self):
        self.assertIn("NAC_RT_PROFILE_PROVIDER_MULTI_FAIL reason=$reason",
                      self.text)
        self.assertIn("reason=name_busy", self.text)
        self.assertIn("reason=no_bus", self.text)
        self.assertIn('kill "$hold_pid"', self.text)
        self.assertIn('rm -f "$pidfile"', self.text)

    def test_readiness_is_confirmed_from_the_provider_log(self):
        self.assertIn("NAC_PROFILE_MULTI_NAME_OWNED", self.text)
        self.assertIn("NAC_RT_PROFILE_PROVIDER_MULTI_NAME_OWNED=1", self.text)

    def test_hook_returns_promptly(self):
        # the readiness wait runs in a background subshell, the sourced body
        # ends with an immediate return
        tail = self.text.rstrip().splitlines()[-1]
        self.assertEqual(tail, "return 0")


class EarlyExitPathsRunClean(unittest.TestCase):
    """Source the hook for real in the two paths that start nothing."""

    def setUp(self):
        self.hook = str(HOOK)

    def _source(self, env):
        cmd = '. "$1"; echo RC=$?'
        r = subprocess.run(["sh", "-c", cmd, "sh", self.hook],
                           env=env, capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_knob_off(self):
        import os
        env = {k: v for k, v in os.environ.items()
               if not k.startswith("NAC_RT_PROFILE_")}
        out = self._source(env)
        self.assertIn("NAC_RT_PROFILE_PROVIDER_MULTI_OFF", out)
        self.assertNotIn("_ON so=", out)

    def test_missing_so(self):
        import os
        env = dict(os.environ)
        env["NAC_RT_PROFILE_PROVIDER_MULTI"] = "1"
        env["NAC_RT_PROFILE_MULTI_SO"] = "/nonexistent/nac-provider.so"
        out = self._source(env)
        self.assertIn("NAC_RT_PROFILE_PROVIDER_MULTI_MISSING", out)
        self.assertNotIn("_PID pid=", out)


if __name__ == "__main__":
    unittest.main()
