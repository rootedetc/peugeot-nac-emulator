#!/usr/bin/env python3
"""Offline end-to-end proof of the nav open-spy wiring (no QEMU/guest/build).

What this pins
--------------
``NAC_RT_NAV_OPEN_SPY`` and ``NAC_RT_NAV_SPY_REGISTRY`` must travel the real
path: host runner -> qemu_rt3 entry preamble -> hmi-start.sh persistence ->
``/tmp/nac-tile-diag.env`` -> extra.cmd shell -> ``nac-tile-apps.sh`` ->
the ``env -i`` word list of the shipped NavKitApp/GenKit launch.

The 2026-12-06 readout reported ``inconclusive:spy_not_loaded`` even though the
host forwarded both switches. Two failure modes made that possible:

* the launcher's plain (non-fake-unit) launch words omitted ``$nac_ld``, so the
  switch arrived but ``libNacNavOpenSpy.so`` could never be preloaded;
* the boot writer and the launcher reader kept separate key lists, so a key
  could be persisted on one side and silently dropped on the other.

These tests execute the real shared diag-env helper, the real launcher reader
and the real ``env -i`` child construction with sandboxed guest paths (the
helper's production default path is asserted separately). Fake engine
executables dump the environment they were actually given, so the assertions
are about the child environment, not about source text.
"""
import os
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "emulator-rt/guest/nac-tile-apps.sh"
HELPER = ROOT / "emulator-rt/guest/nac-tile-diag-env.sh"
HMI = ROOT / "emulator-rt/guest/hmi-start.sh"


def write_exe(path: Path, body: str) -> None:
    path.write_text(body)
    path.chmod(0o755)


def env_dict(base: Path, **extra: str) -> dict[str, str]:
    """A minimal host environment: never inherit the developer's NAC_* keys."""
    env = {
        "PATH": "/usr/bin:/bin:/usr/sbin:/sbin",
        "HOME": str(base / "home"),
        "LC_ALL": "C",
    }
    env.update(extra)
    return env


def parse_env_file(text: str) -> dict[str, str]:
    values = {}
    for line in text.splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            values[key] = value
    return values


def parse_dump(text: str) -> dict[str, str]:
    values = {}
    for line in text.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            values[key] = value
    return values


class NavOpenSpyWiringTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.nac = self.base / "nac"
        self.work = self.base / "work"
        self.engine = self.base / "navengine"
        self.etc = self.engine / "etc"
        self.mapdir = self.base / "nav-map"
        self.navkit_etc = self.base / "navkit-etc"
        for d in (self.nac, self.work, self.engine, self.etc, self.mapdir,
                  self.navkit_etc):
            d.mkdir(parents=True, exist_ok=True)
        # The runtime packs guest/* into /tmp/nac, so the test does the same.
        shutil.copy(HELPER, self.nac / "nac-tile-diag-env.sh")
        self.spy_so = self.nac / "libNacNavOpenSpy.so"
        self.spy_so.write_text("stub guest preload\n")
        self.diag = self.base / "nac-tile-diag.env"

        self.navkit_dump = self.base / "navkit.env"
        self.navkit_args = self.base / "navkit.args"
        self.genkit_dump = self.base / "genkit.env"
        self.genkit_args = self.base / "genkit.args"
        self.navkit = self.base / "NavKitApp"
        self.genkit = self.base / "GenKit"
        self.engine_body(self.navkit, self.navkit_dump, self.navkit_args)
        self.engine_body(self.genkit, self.genkit_dump, self.genkit_args)

        # `env -i ...`: the host env(1) has exactly the semantics the guest
        # busybox applet is used for here.
        self.bb = self.base / "busybox"
        write_exe(self.bb, "#!/bin/sh\nexec /usr/bin/env \"$@\"\n")
        # Fake systemd cgroup wrapper for the fake-unit branch: drop the unit
        # name and exec the real launch word list unchanged.
        self.fake_unit = self.base / "nac-fake-unit.sh"
        write_exe(self.fake_unit,
                  "#!/bin/sh\nunit=$1\nshift\nexec \"$@\"\n")

    def tearDown(self):
        self.tmp.cleanup()

    @staticmethod
    def engine_body(path: Path, dump: Path, argv: Path) -> None:
        write_exe(path,
                  "#!/bin/sh\n"
                  "/usr/bin/env > \"%s\"\n"
                  "printf '%%s\\n' \"$*\" > \"%s\"\n"
                  "exit 0\n" % (dump, argv))

    # -- harness ------------------------------------------------------------
    def write_diag(self, **values: str) -> None:
        script = '. "%s"\nnac_tile_diag_write\n' % HELPER
        env = env_dict(self.base, NAC_TILE_DIAG_ENV=str(self.diag), **values)
        r = subprocess.run(["sh", "-c", script], env=env,
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def launch_env(self) -> dict[str, str]:
        return env_dict(
            self.base,
            NAC_TILE_LIB_ONLY="1",
            NAC_TILE_NAC_DIR=str(self.nac),
            NAC_TILE_WORK=str(self.work),
            NAC_TILE_DIAG_ENV=str(self.diag),
            NAC_TILE_NAVKIT_BIN=str(self.navkit),
            NAC_TILE_GENKIT_BIN=str(self.genkit),
            NAC_TILE_NAV_SPY_SO=str(self.spy_so),
            NAC_TILE_NAV_ENGINE_DIR=str(self.engine),
            NAC_TILE_NAV_ETC_DIR=str(self.etc),
            NAC_TILE_NAV_MAP_DIR=str(self.mapdir),
            NAC_TILE_NAVKIT_ETC=str(self.navkit_etc),
            NAC_TILE_BUSYBOX=str(self.bb),
            NAC_TILE_FAKE_UNIT_HELPER=str(self.fake_unit),
            NAC_TILE_NAV_WAIT_SECS="0",
            NAC_RT_NAV_WAIT_SECS="0",
        )

    def run_launch(self) -> subprocess.CompletedProcess:
        # Override the bus/process probes only: the launch word list itself
        # (the thing under test) is the real start_nav_stack code.
        script = (
            '. "%s"\n'
            'app_pid() { :; }\n'
            'wait_owner() { return 0; }\n'
            'sleep() { :; }\n'
            'start_nav_stack\n'
        ) % LAUNCHER
        return subprocess.run(["sh", "-c", script, "sh"], env=self.launch_env(),
                              capture_output=True, text=True, timeout=60)

    def wait_dump(self, path: Path, timeout: float = 10.0) -> str:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if path.is_file() and path.stat().st_size:
                return path.read_text()
            time.sleep(0.05)
        self.fail("engine did not start / write %s (launcher output follows)"
                  % path)

    def run_and_wait(self) -> tuple[subprocess.CompletedProcess, dict, dict]:
        r = self.run_launch()
        nav = parse_dump(self.wait_dump(self.navkit_dump))
        gen = parse_dump(self.wait_dump(self.genkit_dump))
        return r, nav, gen

    # -- 1. the persistence file itself ------------------------------------
    def test_writer_persists_the_two_nav_spy_switches(self):
        self.write_diag(NAC_RT_NAV_OPEN_SPY="1",
                        NAC_RT_NAV_SPY_REGISTRY="0",
                        NAC_RT_NAV_WAIT_SECS="60")
        values = parse_env_file(self.diag.read_text())
        self.assertEqual(values["NAC_RT_NAV_OPEN_SPY"], "1")
        self.assertEqual(values["NAC_RT_NAV_SPY_REGISTRY"], "0")
        self.assertEqual(values["NAC_RT_NAV_WAIT_SECS"], "60")

    def test_writer_keeps_the_historical_defaults(self):
        self.write_diag()
        values = parse_env_file(self.diag.read_text())
        self.assertEqual(values["NAC_RT_NAV_OPEN_SPY"], "0")
        self.assertEqual(values["NAC_RT_NAV_SPY_REGISTRY"], "1")
        self.assertEqual(values["NAC_RT_NAV_WAIT_SECS"], "20")

    def test_default_persistence_path_is_the_guest_path(self):
        r = subprocess.run(
            ["sh", "-c", '. "%s"; printf "%%s" "$NAC_TILE_DIAG_ENV"' % HELPER],
            env=env_dict(self.base), capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stdout, "/tmp/nac-tile-diag.env")
        # Both consumers must go through the one helper (no second key list).
        self.assertIn("nac_tile_diag_write", HMI.read_text())
        self.assertIn("nac_tile_diag_load", LAUNCHER.read_text())

    # -- 2. the actual tile launch word list -------------------------------
    def test_spy_and_registry_reach_both_nav_engines(self):
        self.write_diag(NAC_RT_NAV_OPEN_SPY="1",
                        NAC_RT_NAV_SPY_REGISTRY="1")
        r, nav, gen = self.run_and_wait()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("NAC_TILE_NAV_SPY preload=%s registry=1" % self.spy_so,
                      r.stdout)
        self.assertIn("NAC_TILE_NAV_STACK launch=NavKitApp", r.stdout)
        self.assertIn("NAC_TILE_NAV_STACK launch=GenKit", r.stdout)
        for name, child in (("NavKitApp", nav), ("GenKit", gen)):
            self.assertIn(str(self.spy_so), child.get("LD_PRELOAD", ""), name)
            self.assertEqual(child.get("NAC_NAV_OPEN_SPY"), "1", name)
            self.assertEqual(child.get("NAC_NAV_SPY_LOG"),
                             "/tmp/nav-open-spy.log", name)
            self.assertEqual(child.get("NAC_NAV_SPY_REGISTRY"), "1", name)
            # The launch environment is still the shipped one (env -i), not
            # the launcher's whole environment.
            self.assertNotIn("NAC_TILE_NAC_DIR", child, name)

    def test_registry_switch_off_is_forwarded_as_off(self):
        self.write_diag(NAC_RT_NAV_OPEN_SPY="1",
                        NAC_RT_NAV_SPY_REGISTRY="0")
        r, nav, gen = self.run_and_wait()
        self.assertIn("registry=0", r.stdout)
        for child in (nav, gen):
            self.assertEqual(child.get("NAC_NAV_OPEN_SPY"), "1")
            self.assertNotIn("NAC_NAV_SPY_REGISTRY", child)

    def test_spy_switch_off_does_not_preload_the_observer(self):
        self.write_diag(NAC_RT_NAV_OPEN_SPY="0")
        r, nav, gen = self.run_and_wait()
        self.assertNotIn("NAC_TILE_NAV_SPY preload", r.stdout)
        for child in (nav, gen):
            self.assertNotIn("NAC_NAV_OPEN_SPY", child)
            self.assertNotIn("libNacNavOpenSpy", child.get("LD_PRELOAD", ""))

    def test_missing_preload_is_loud_instead_of_silently_off(self):
        self.write_diag(NAC_RT_NAV_OPEN_SPY="1")
        self.spy_so.unlink()
        r, nav, _gen = self.run_and_wait()
        self.assertIn("NAC_TILE_NAV_SPY_MISSING switch=1 path=%s"
                      % self.spy_so, r.stdout)
        self.assertNotIn("NAC_NAV_OPEN_SPY", nav)

    def test_fake_unit_branch_receives_the_same_environment(self):
        self.write_diag(NAC_RT_NAV_OPEN_SPY="1",
                        NAC_RT_NAV_SPY_REGISTRY="1",
                        NAC_RT_FAKE_UNITS="1")
        r, nav, gen = self.run_and_wait()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for name, child in (("NavKitApp", nav), ("GenKit", gen)):
            self.assertIn(str(self.spy_so), child.get("LD_PRELOAD", ""), name)
            self.assertEqual(child.get("NAC_NAV_OPEN_SPY"), "1", name)
            self.assertEqual(child.get("NAC_NAV_SPY_REGISTRY"), "1", name)


if __name__ == "__main__":
    unittest.main()
