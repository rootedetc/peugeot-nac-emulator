#!/usr/bin/env python3
"""Contract tests for the guarded master start (harness fix, no QEMU).

Slow boots (175-181 s) sometimes never start UIFwkMasterProcess while fast
boots (72-81 s) always do. The guard records the bus state before the start,
logs the fake unit / real argv / pid with timestamps, preserves the master
stderr per attempt, waits for the bus and the name, and retries once.
"""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
HMI = ROOT / "emulator-rt/guest/hmi-start.sh"
FAKE = ROOT / "emulator-rt/guest/nac-fake-unit.sh"

MARKERS = (
    "NAC_MASTER_PROBE t=",
    "NAC_MASTER_BUS_WAIT wait=",
    "NAC_MASTER_START attempt=",
    "NAC_MASTER_PID attempt=",
    "NAC_MASTER_WAIT owned=",
    "NAC_MASTER_RETRY reason=not_owned attempt=2",
    "NAC_MASTER_START_FAILED attempts=",
)


class MasterGuardTest(unittest.TestCase):
    def setUp(self):
        self.src = HMI.read_text()

    def test_markers(self):
        for m in MARKERS:
            self.assertIn(m, self.src, m)

    def test_probe_happens_before_the_start(self):
        body = self.src[self.src.index("start_master_guarded() {"):]
        probe = body.index('"NAC_MASTER_PROBE')
        start = body.index('"NAC_MASTER_START')
        self.assertLess(probe, start)
        # bus socket + ListNames answered before starting
        self.assertIn("master_bus_ok", self.src)
        self.assertIn("ListNames", self.src)
        self.assertIn("-S \"$sock\"", self.src)

    def test_real_argv_and_fake_unit_are_logged(self):
        self.assertIn("fake_unit=ovip-sys-hmi-uifwkmasterprocess.service", self.src)
        self.assertIn("argv=/usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess",
                      self.src)
        fake = FAKE.read_text()
        self.assertIn("NAC_FAKE_UNIT_START unit=$unit pid=$$ t=", fake)

    def test_stderr_is_preserved_per_attempt(self):
        self.assertIn('cp /tmp/nac-hmi-master.log '
                      '"/tmp/nac-master-stderr.attempt$attempt.log"', self.src)

    def test_single_retry_only(self):
        self.assertIn('if [ "$attempt" -ge 2 ]; then', self.src)
        self.assertIn("attempt=2", self.src)
        self.assertNotIn("attempt=3", self.src)

    def test_definition_precedes_the_call(self):
        """apps-m16: defined after the call -> 'start_master_guarded: not found'."""
        defined = self.src.index("start_master_guarded() {")
        called = self.src.index("        start_master_guarded\n")
        self.assertLess(defined, called, "guard must be defined before its call")

    def test_wrapper_is_used_and_can_be_disabled(self):
        self.assertIn("start_master_guarded", self.src)
        self.assertIn('"${NAC_MASTER_GUARD:-1}" = "1"', self.src)
        self.assertIn("NAC_MASTER_GUARD_OFF", self.src)
        # the early-master opt-in keeps its own path
        self.assertIn('if [ "$master_early" = "1" ]; then', self.src)

    def test_env_knobs(self):
        self.assertIn("NAC_MASTER_BUS_WAIT_SECS:-30", self.src)
        self.assertIn("NAC_MASTER_OWN_WAIT_SECS:-60", self.src)


class NsmDriveTest(unittest.TestCase):
    """The master registers org.ovip.uifwk only from sltHMIMasterInitialized
    after HMIMaster::onUserChangeDetected (NSM Mode3/LUC). m22b's 191 s boot
    kept the process alive but never took the name, so m23 drives the real
    public NSM API (opt-in) instead of faking any reply."""

    def setUp(self):
        self.src = (ROOT / "emulator-rt/guest/hmi-start.sh").read_text()

    def test_opt_in_and_bounded(self):
        self.assertIn('if [ "${NAC_RT_NSM_DRIVE:-0}" = "1" ]; then', self.src)
        self.assertIn('NAC_RT_NSM_DRIVE_SECS:-120', self.src)
        self.assertIn("NAC_RT_NSM_DRIVE_SKIPPED", self.src)
        self.assertIn("NAC_RT_NSM_DRIVE_STARTED", self.src)
        self.assertIn("NAC_RT_NSM_DRIVE_TIMEOUT attempts=$i", self.src)
        self.assertIn("NAC_RT_NSM_DRIVE_MASTER_READY attempts=$i", self.src)

    def test_drives_only_the_public_nsm_api(self):
        # stock NodeStateManager destinations, no broker/shim substitution
        for member in ("SetApplicationMode", "SetNodeState",
                       "SetSessionState"):
            self.assertIn(member, self.src, member)
        self.assertIn("dest=org.genivi.NodeStateManager", self.src)
        self.assertIn("/org/genivi/NodeStateManager/LifecycleControl", self.src)
        # it is a plain dbus-send method call: no reply is synthesized
        self.assertIn("--type=method_call", self.src)
        self.assertNotIn("org.genivi.NodeStateManager.Consumer.SetNodeState "
                         "int32:3 2>/dev/null) || echo", self.src)

    def test_runs_in_the_background_before_the_master_gate_use(self):
        call_at = self.src.index("    nsm_drive &\n")
        self.assertIn("NAC_RT_NSM_DRIVE_STARTED", self.src[call_at - 120:call_at + 120])


if __name__ == "__main__":
    unittest.main()


class MasterServiceWaitTest(unittest.TestCase):
    """m23 fast vs m24 stalled stderr diff: both reach sensorserver setSignals,
    but only the fast boot continues to the master's own RequestName."""

    def setUp(self):
        self.src = (ROOT / "emulator-rt/guest/hmi-start.sh").read_text()

    def test_waits_for_the_named_services_before_the_first_start(self):
        self.assertIn("NAC_MASTER_SVC_WAIT wait=", self.src)
        # Default 0 since 2026-11-30: ResourcesResetManager is absent on every
        # boot, so the wait only delayed the master by 20 s and never helped.
        self.assertIn("NAC_MASTER_SVC_WAIT_SECS:-0", self.src)
        for name in ("com.ovip.afw.ProfileManagement",
                     "com.ovip.afwk.ResourcesResetManager",
                     "com.contiautomotive.sensor"):
            self.assertIn(name, self.src, name)
        # the wait must precede the first NAC_MASTER_START line
        self.assertLess(self.src.index("NAC_MASTER_SVC_WAIT wait="),
                        self.src.index('echo "NAC_MASTER_START attempt=$attempt'))

    def test_it_only_waits_never_fakes(self):
        start = self.src.index("svc_limit=$(( ${NAC_MASTER_SVC_WAIT_SECS")
        body = self.src[start:self.src.index('echo "NAC_MASTER_SVC_WAIT')]
        # NameHasOwner probes are read-only; nothing owns or answers a name
        self.assertIn("NameHasOwner", body)
        for banned in ("RequestName", "org.freedesktop.DBus.RequestName"):
            self.assertNotIn(banned, body)


class MasterMockOrderTest(unittest.TestCase):
    """B8 (2026-12-01): the two support mocks (AFW ProfileManagement, vehicle
    sensor) are started before the master, so the guard waits for THEIR names,
    logs owner state, restarts a dead mock once, and says whether the process
    it started is still the one it started."""

    def setUp(self):
        self.src = (ROOT / "emulator-rt/guest/hmi-start.sh").read_text()
        # only the guard body after the AFW-init block
        self.guard = self.src[self.src.index("start_master_guarded() {"):]

    def test_mock_wait_precedes_the_first_start(self):
        self.assertIn("NAC_MASTER_MOCK_WAIT done=1", self.guard)
        self.assertLess(self.guard.index("NAC_MASTER_MOCK_WAIT done=1"),
                        self.guard.index('echo "NAC_MASTER_START attempt=$attempt'))

    def test_owner_state_is_logged_per_mock(self):
        for name in ("com.ovip.afw.ProfileManagement",
                     "com.contiautomotive.sensor"):
            self.assertIn(name, self.guard, name)
        self.assertIn("NAC_MASTER_MOCK_OWNER name=$1 owned=$nac_owner", self.guard)
        self.assertIn("NAC_MASTER_MOCK_DEAD name=$1", self.guard)

    def test_dead_mock_is_restarted_once_through_its_own_starter(self):
        self.assertIn("NAC_MASTER_MOCK_RESTART reason=not_live", self.guard)
        self.assertIn("profile) start_profile_mock ;;", self.guard)
        self.assertIn("vehicle) . /tmp/nac/services.d/20-vehicle-status.sh ;;",
                      self.guard)
        restarts = self.guard[self.guard.index("NAC_MASTER_MOCK_RESTART"):]
        self.assertNotIn("attempt=2", restarts.split("NAC_MASTER_START", 1)[0])

    def test_mock_wait_is_bounded(self):
        self.assertIn("NAC_MASTER_MOCK_WAIT_SECS:-8", self.guard)

    def test_verdict_says_whether_the_started_process_lived(self):
        verdict = [l for l in self.guard.splitlines()
                   if 'echo "NAC_MASTER_WAIT owned=$owned_now' in l][0]
        self.assertIn("lived=$live", verdict)
        self.assertIn("comm=${comm:-gone}", verdict)
        self.assertIn("UIFwkMasterProce", self.guard)

    def test_post_verdict_liveness_watch_names_the_dead(self):
        self.assertIn("master_liveness_watch() {", self.src)
        self.assertIn("NAC_MASTER_WATCH_BEGIN secs=", self.src)
        self.assertIn("NAC_MASTER_WATCH died at=%ss name=%s pid=%s", self.src)
        self.assertIn("NAC_MASTER_WATCH_TAIL name=%s pid=%s", self.src)
        self.assertIn("NAC_MASTER_LIVENESS_SECS:-20", self.src)
        watched = self.src[self.src.index("master_liveness_watch() {"):
                           self.src.index("start_master_guarded() {")]
        for tag in ("m UIFwkMasterProcess", "p ProfileMgmtMock",
                    "s VehicleMock", "d dbus-daemon", "c CarInfo",
                    "q ApplicationFwkCore"):
            self.assertIn(tag, watched, tag)
        # observation only: the watch never terminates, starts or fakes anything
        for banned in ("kill $", "kill -TERM", "RequestName", "start_native"):
            self.assertNotIn(banned, watched, banned)

    def test_pid_census_before_each_start(self):
        self.assertIn("NAC_MASTER_CENSUS attempt=$attempt", self.guard)
        self.assertLess(self.guard.index('echo "NAC_MASTER_START attempt=$attempt'),
                        self.guard.index("NAC_MASTER_CENSUS attempt=$attempt"))

