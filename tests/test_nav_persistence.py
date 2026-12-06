"""Offline contract for the nav persistence ordering (REA verdict 2026-12-06).

`libNavKit.NDS.so+0x38f8b2cc` is the null IActiveUserProfileManager holder:
the shipped `CActiveUserProfileManager` cannot obtain/persist the 16-byte
`DeviceSpecificAESKey` while the bound `IConfidentialValueStore` is the null
store. The stock path is the real PAS (`pers_admin_svc`) + cache + PCL before
NavKitApp/GenKit; the test-double alternative is a labelled fixture.

What this pins, without QEMU:
  1. the diag-env helper persists the new switches and the launcher exports
     them to its children;
  2. `start_nav_stack` starts the stock persistence daemons **before** the
     first NavKitApp launch and prints a machine-readable ready/order marker;
  3. the PCL interposer reaches both nav engines when requested;
  4. switching the guard off leaves the historical launch order untouched.

The launcher is executed with sandboxed guest paths (the same technique as
tests/test_nav_open_spy_wiring.py); no real daemon is started.
"""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "emulator-rt/guest/nac-tile-apps.sh"
HELPER = ROOT / "emulator-rt/guest/nac-tile-diag-env.sh"


def write_exe(path: Path, body: str) -> None:
    path.write_text(body)
    path.chmod(0o755)


def parse_env(text: str) -> dict[str, str]:
    values = {}
    for line in text.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            values[k] = v
    return values


class NavPersistenceTest(unittest.TestCase):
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
        shutil.copy(HELPER, self.nac / "nac-tile-diag-env.sh")
        self.diag = self.base / "nac-tile-diag.env"

        # Fake stock daemons: they only record the environment they were given.
        self.persadm_log = self.base / "persadm.log"
        self.perscache_log = self.base / "perscache.log"
        self.persadm = self.base / "pers_admin_svc"
        self.perscache = self.base / "ssw_pers_cache_svc"
        write_exe(self.persadm,
                  "#!/bin/sh\n/usr/bin/env > '%s'\nexit 0\n" % self.persadm_log)
        write_exe(self.perscache,
                  "#!/bin/sh\n/usr/bin/env > '%s'\nexit 0\n" % self.perscache_log)

        # Fake engines dump their environment, like the spy-wiring test.
        self.navkit_dump = self.base / "navkit.env"
        self.genkit_dump = self.base / "genkit.env"
        self.navkit = self.base / "NavKitApp"
        self.genkit = self.base / "GenKit"
        for exe, dump in ((self.navkit, self.navkit_dump),
                          (self.genkit, self.genkit_dump)):
            write_exe(exe, "#!/bin/sh\n/usr/bin/env > '%s'\nexit 0\n" % dump)

        self.pcl_spy = self.nac / "libNacPclSpy.so"
        self.pcl_spy.write_text("stub guest preload\n")
        self.conf_store = self.nac / "libNacNavConfStore.so"
        self.conf_store.write_text("stub guest preload\n")
        self.bb = self.base / "busybox"
        write_exe(self.bb, "#!/bin/sh\nexec /usr/bin/env \"$@\"\n")
        self.fake_unit = self.base / "nac-fake-unit.sh"
        write_exe(self.fake_unit, "#!/bin/sh\nunit=$1\nshift\nexec \"$@\"\n")

    def tearDown(self):
        self.tmp.cleanup()

    def env(self, **extra: str) -> dict[str, str]:
        env = {
            "PATH": "/usr/bin:/bin:/usr/sbin:/sbin",
            "HOME": str(self.base / "home"),
            "LC_ALL": "C",
            "DBUS_SYSTEM_BUS_ADDRESS": "unix:path=/run/dbus/system_bus_socket",
        }
        env.update(extra)
        return env

    def write_diag(self, **values: str) -> None:
        script = '. "%s"\nnac_tile_diag_write\n' % HELPER
        env = self.env(NAC_TILE_DIAG_ENV=str(self.diag), **values)
        r = subprocess.run(["sh", "-c", script], env=env,
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def launch(self, **extra: str) -> subprocess.CompletedProcess:
        # Only the probes are stubbed; the launch word list under test is the
        # real start_nav_stack / ensure_nav_persistence code.
        script = (
            '. "%s"\n'
            'app_pid() {\n'
            '  case "$1" in\n'
            '    *pers_admin_svc) [ -s "%s" ] && echo 4242 ;;\n'
            '    *ssw_pers_cache_svc) [ -s "%s" ] && echo 4243 ;;\n'
            '    *) : ;;\n'
            '  esac\n'
            '}\n'
            'name_owned() { [ -s "%s" ]; }\n'
            'wait_owner() { return 0; }\n'
            'sleep() { /bin/sleep 0.01 2>/dev/null || :; }\n'
            'bin=/caller/sentinel\n'
            'start_nav_stack\n'
            'printf "BIN_AFTER=%%s\\n" "$bin"\n'
        ) % (LAUNCHER, self.persadm_log, self.perscache_log, self.persadm_log)
        env = self.env(
            NAC_TILE_LIB_ONLY="1",
            NAC_TILE_NAC_DIR=str(self.nac),
            NAC_TILE_WORK=str(self.work),
            NAC_TILE_DIAG_ENV=str(self.diag),
            NAC_TILE_NAVKIT_BIN=str(self.navkit),
            NAC_TILE_GENKIT_BIN=str(self.genkit),
            NAC_TILE_NAV_ENGINE_DIR=str(self.engine),
            NAC_TILE_NAV_ETC_DIR=str(self.etc),
            NAC_TILE_NAV_MAP_DIR=str(self.mapdir),
            NAC_TILE_NAVKIT_ETC=str(self.navkit_etc),
            NAC_TILE_BUSYBOX=str(self.bb),
            NAC_TILE_FAKE_UNIT_HELPER=str(self.fake_unit),
            NAC_TILE_PERS_ADMIN_BIN=str(self.persadm),
            NAC_TILE_PERS_CACHE_BIN=str(self.perscache),
            NAC_TILE_NAV_WAIT_SECS="0",
            NAC_RT_NAV_WAIT_SECS="0",
            **extra,
        )
        return subprocess.run(["sh", "-c", script, "sh"], env=env,
                              capture_output=True, text=True, timeout=60)

    def wait_file(self, path: Path, timeout: float = 10.0) -> str:
        import time
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if path.is_file() and path.stat().st_size:
                return path.read_text()
            time.sleep(0.05)
        self.fail("expected file was not written: %s" % path)

    # -- 1. the shared diag-env contract ------------------------------------
    def test_diag_env_persists_persistence_switches(self):
        self.write_diag(NAC_RT_NAV_PERSIST="0", NAC_RT_NAV_PCL_SPY="1",
                        NAC_TILE_NAV_PERSIST_WAIT_SECS="7")
        values = parse_env(self.diag.read_text())
        self.assertEqual(values["NAC_RT_NAV_PERSIST"], "0")
        self.assertEqual(values["NAC_RT_NAV_PCL_SPY"], "1")
        self.assertEqual(values["NAC_TILE_NAV_PERSIST_WAIT_SECS"], "7")

    def test_diag_env_defaults_are_persist_on_spy_off(self):
        self.write_diag()
        values = parse_env(self.diag.read_text())
        self.assertEqual(values["NAC_RT_NAV_PERSIST"], "1")
        self.assertEqual(values["NAC_RT_NAV_PCL_SPY"], "0")
        self.assertEqual(values["NAC_TILE_NAV_PERSIST_WAIT_SECS"], "30")

    # -- 2. ordering: persistence before the first engine -------------------
    def test_persistence_starts_before_navkit_and_reports_ready(self):
        self.write_diag(NAC_RT_NAV_PERSIST="1")
        r = self.launch()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        out = r.stdout
        self.assertIn("NAC_TILE_NAV_PERSIST start=persadm", out)
        self.assertIn("NAC_TILE_NAV_PERSIST start=perscache", out)
        self.assertIn("NAC_TILE_NAV_PERSIST ready=1", out)
        self.assertIn("order=before-navkit", out)
        # Ordering is the observable contract, not just the marker text.
        self.assertLess(out.index("NAC_TILE_NAV_PERSIST ready=1"),
                        out.index("NAC_TILE_NAV_STACK launch=NavKitApp"))
        # Both daemons got the real system-bus address and a minimal HOME.
        for log in (self.persadm_log, self.perscache_log):
            env = parse_env(self.wait_file(log))
            self.assertEqual(env.get("DBUS_SYSTEM_BUS_ADDRESS"),
                             "unix:path=/run/dbus/system_bus_socket")
            self.assertEqual(env.get("HOME"), "/home/root")
            self.assertNotIn("NAC_TILE_NAC_DIR", env)

    def test_guard_off_keeps_the_historical_launch_order(self):
        self.write_diag(NAC_RT_NAV_PERSIST="0")
        r = self.launch()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("NAC_TILE_NAV_PERSIST skipped=0", r.stdout)
        self.assertNotIn("NAC_TILE_NAV_PERSIST start=", r.stdout)
        self.assertFalse(self.persadm_log.exists())
        self.assertIn("NAC_TILE_NAV_STACK launch=NavKitApp", r.stdout)

    def test_persistence_helper_does_not_clobber_the_callers_bin(self):
        """The 2026-12-06 run2 regression: start_one() keeps the tile binary in
        the global `bin`; nav_pers_start() reused that name, so the router
        launched ssw_pers_cache_svc instead of NavigationApp.  Pin the
        invariant: the caller's bin survives the whole nav-stack helper."""
        self.write_diag(NAC_RT_NAV_PERSIST="1")
        r = self.launch()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        after = [l for l in r.stdout.splitlines() if l.startswith("BIN_AFTER=")]
        self.assertEqual(after, ["BIN_AFTER=/caller/sentinel"])

    # -- 3. the PCL observation reaches both engines ------------------------
    def test_pcl_spy_reaches_both_nav_engines(self):
        self.write_diag(NAC_RT_NAV_PERSIST="1", NAC_RT_NAV_PCL_SPY="1")
        r = self.launch()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("NAC_TILE_NAV_PCL_SPY preload=%s" % self.pcl_spy,
                      r.stdout)
        for name, dump in (("NavKitApp", self.navkit_dump),
                           ("GenKit", self.genkit_dump)):
            env = parse_env(self.wait_file(dump))
            self.assertIn(str(self.pcl_spy), env.get("LD_PRELOAD", ""), name)
            self.assertNotIn("NAC_TILE_NAC_DIR", env, name)

    def test_pcl_spy_off_does_not_preload_the_interposer(self):
        self.write_diag(NAC_RT_NAV_PERSIST="1", NAC_RT_NAV_PCL_SPY="0")
        r = self.launch()
        self.assertNotIn("NAC_TILE_NAV_PCL_SPY preload", r.stdout)
        for dump in (self.navkit_dump, self.genkit_dump):
            env = parse_env(self.wait_file(dump))
            self.assertNotIn("libNacPclSpy", env.get("LD_PRELOAD", ""))

    # -- 4. the labelled test-double store is opt-in and labelled -----------
    def test_conf_store_is_off_by_default_and_persisted(self):
        self.write_diag()
        values = parse_env(self.diag.read_text())
        self.assertEqual(values["NAC_RT_NAV_CONF_STORE"], "0")
        self.write_diag(NAC_RT_NAV_CONF_STORE="1")
        values = parse_env(self.diag.read_text())
        self.assertEqual(values["NAC_RT_NAV_CONF_STORE"], "1")

    def test_conf_store_preload_is_labelled_and_reaches_both_engines(self):
        self.write_diag(NAC_RT_NAV_PERSIST="1", NAC_RT_NAV_CONF_STORE="1")
        r = self.launch()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("NAC_TILE_NAV_CONF_STORE preload=%s test_double=1"
                      % self.conf_store, r.stdout)
        for name, dump in (("NavKitApp", self.navkit_dump),
                           ("GenKit", self.genkit_dump)):
            env = parse_env(self.wait_file(dump))
            self.assertIn(str(self.conf_store), env.get("LD_PRELOAD", ""), name)
            self.assertEqual(env.get("NAC_NAV_CONF_STORE"), "1", name)
            self.assertEqual(env.get("NAC_NAV_CONF_STORE_LOG"),
                             "/tmp/nav-conf-store.log", name)

    def test_conf_store_off_does_not_preload(self):
        self.write_diag(NAC_RT_NAV_PERSIST="1", NAC_RT_NAV_CONF_STORE="0")
        r = self.launch()
        self.assertNotIn("NAC_TILE_NAV_CONF_STORE preload", r.stdout)
        for dump in (self.navkit_dump, self.genkit_dump):
            env = parse_env(self.wait_file(dump))
            self.assertNotIn("libNacNavConfStore", env.get("LD_PRELOAD", ""))
            self.assertNotIn("NAC_NAV_CONF_STORE", env)


if __name__ == "__main__":
    unittest.main()
