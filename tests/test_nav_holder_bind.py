#!/usr/bin/env python3
"""Offline proof of the TH-NH-1 nav holder-resolver wiring (no QEMU/build).

What this pins
--------------
The merged REA verdict (notes/re/nds-rc139-profile-dependency-2026-12-06.md)
requires the live libNavKit.NDS.so base/holder to be resolved at runtime, not
assumed from the link VAs.  The guest preload that does that is opt-in and must
travel the real path:

  host env NAC_RT_NAV_HOLDER_BIND -> qemu_rt3 allow-list -> guest boot env ->
  hmi-start.sh -> /tmp/nac-tile-diag.env (one shared key list) ->
  nac-tile-apps.sh start_nav_stack -> env -i word list of NavKitApp/GenKit.

These tests execute the real diag-env helper and the real launcher start word
list with fake engines that dump the environment they were actually given.  The
C source test is a guard check (maps resolution + shipped opcode validation),
not a substitute for the gated run: a bound fixture only proves the causal
chain, never a navigation pass.
"""
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "emulator-rt/guest/nac-tile-apps.sh"
HELPER = ROOT / "emulator-rt/guest/nac-tile-diag-env.sh"
QEMU_RT = ROOT / "tools/qemu_rt3.py"
C_SRC = ROOT / "emulator-rt/guest-src/nac_nav_holder_bind.c"
BUILD = ROOT / "emulator-rt/guest-src/build_nav_holder_bind.sh"


def write_exe(path: Path, body: str) -> None:
    path.write_text(body)
    path.chmod(0o755)


def env_dict(base: Path, **extra: str) -> dict:
    env = {
        "PATH": "/usr/bin:/bin:/usr/sbin:/sbin",
        "HOME": str(base / "home"),
        "LC_ALL": "C",
    }
    env.update(extra)
    return env


def parse_dump(text: str) -> dict:
    values = {}
    for line in text.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            values[key] = value
    return values


class NavHolderDiagEnvTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.diag = self.base / "nac-tile-diag.env"

    def tearDown(self):
        self.tmp.cleanup()

    def test_switch_round_trips_through_the_one_key_list(self):
        script = '. "%s"\nnac_tile_diag_write\n. "%s"\nnac_tile_diag_load\n' \
                 'printf "%%s" "${NAC_RT_NAV_HOLDER_BIND:-unset}"' % (
                     HELPER, HELPER)
        env = env_dict(self.base, NAC_TILE_DIAG_ENV=str(self.diag),
                       NAC_RT_NAV_HOLDER_BIND="1")
        r = subprocess.run(["sh", "-c", script], env=env,
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("NAC_RT_NAV_HOLDER_BIND=1", self.diag.read_text())
        self.assertEqual(r.stdout, "1")

    def test_default_is_off(self):
        script = '. "%s"\nnac_tile_diag_write\n' % HELPER
        env = env_dict(self.base, NAC_TILE_DIAG_ENV=str(self.diag))
        r = subprocess.run(["sh", "-c", script], env=env,
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("NAC_RT_NAV_HOLDER_BIND=0", self.diag.read_text())


class NavHolderLauncherTest(unittest.TestCase):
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
        self.holder_so = self.nac / "libNacNavHolderBind.so"
        self.holder_so.write_text("stub guest preload\n")
        self.diag = self.base / "nac-tile-diag.env"

        self.navkit_dump = self.base / "navkit.env"
        self.genkit_dump = self.base / "genkit.env"
        self.navkit = self.base / "NavKitApp"
        self.genkit = self.base / "GenKit"
        for path, dump in ((self.navkit, self.navkit_dump),
                           (self.genkit, self.genkit_dump)):
            write_exe(path, "#!/bin/sh\n/usr/bin/env > \"%s\"\nexit 0\n" % dump)

        self.bb = self.base / "busybox"
        write_exe(self.bb, "#!/bin/sh\nexec /usr/bin/env \"$@\"\n")
        self.fake_unit = self.base / "nac-fake-unit.sh"
        write_exe(self.fake_unit, "#!/bin/sh\nunit=$1\nshift\nexec \"$@\"\n")

    def tearDown(self):
        self.tmp.cleanup()

    def write_diag(self, **values: str) -> None:
        script = '. "%s"\nnac_tile_diag_write\n' % HELPER
        env = env_dict(self.base, NAC_TILE_DIAG_ENV=str(self.diag), **values)
        r = subprocess.run(["sh", "-c", script], env=env,
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def run_launch(self) -> subprocess.CompletedProcess:
        script = (
            '. "%s"\n'
            'app_pid() { :; }\n'
            'wait_owner() { return 0; }\n'
            'sleep() { :; }\n'
            'start_nav_stack\n'
        ) % LAUNCHER
        env = env_dict(
            self.base,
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
            NAC_TILE_NAV_WAIT_SECS="0",
            NAC_RT_NAV_WAIT_SECS="0",
        )
        return subprocess.run(["sh", "-c", script, "sh"], env=env,
                              capture_output=True, text=True, timeout=60)

    def wait_dump(self, path: Path, timeout: float = 10.0) -> str:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if path.is_file() and path.stat().st_size:
                return path.read_text()
            time.sleep(0.05)
        self.fail("engine did not start / write %s" % path)

    def test_switch_on_preloads_both_nav_engines(self):
        self.write_diag(NAC_RT_NAV_HOLDER_BIND="1")
        r = self.run_launch()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(
            "NAC_TILE_NAV_HOLDER_BIND preload=%s mode=bind" % self.holder_so,
            r.stdout)
        for name, dump in (("NavKitApp", self.navkit_dump),
                           ("GenKit", self.genkit_dump)):
            child = parse_dump(self.wait_dump(dump))
            self.assertIn(str(self.holder_so), child.get("LD_PRELOAD", ""),
                          name)
            self.assertEqual(child.get("NAC_NAV_HOLDER_BIND"), "1", name)
            self.assertEqual(child.get("NAC_NAV_HOLDER_LOG"),
                             "/tmp/nav-holder.log", name)
            # Still the shipped env -i contract, not the launcher's env.
            self.assertNotIn("NAC_TILE_NAC_DIR", child, name)

    def test_switch_off_keeps_the_launch_word_list_unchanged(self):
        self.write_diag()
        r = self.run_launch()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("NAC_TILE_NAV_HOLDER_BIND", r.stdout)
        for name, dump in (("NavKitApp", self.navkit_dump),
                           ("GenKit", self.genkit_dump)):
            child = parse_dump(self.wait_dump(dump))
            self.assertNotIn("NAC_NAV_HOLDER_BIND", child, name)
            self.assertNotIn("NacNavHolderBind", child.get("LD_PRELOAD", ""),
                             name)

    def test_switch_on_but_unpacked_is_loud(self):
        self.write_diag(NAC_RT_NAV_HOLDER_BIND="1")
        self.holder_so.unlink()
        r = self.run_launch()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("NAC_TILE_NAV_HOLDER_BIND_MISSING switch=1", r.stdout)
        for dump in (self.navkit_dump, self.genkit_dump):
            child = parse_dump(self.wait_dump(dump))
            self.assertNotIn("NAC_NAV_HOLDER_BIND", child)


class NavHolderMapsReaderTest(unittest.TestCase):
    """Pin the multi-page /proc/self/maps read that run 1 got wrong.

    Linux 3.10 returns at most one 4 KiB page per read() on maps. The first
    gated run therefore saw 58 lines and never reached the library. This test
    compiles the real guest source for the host and feeds it a >4 KiB fixture;
    a one-read reader fails here, so the bug cannot silently return.
    """

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.harness = self.base / "harness"
        self.fixture = self.base / "nav.maps"

    def tearDown(self):
        self.tmp.cleanup()

    def build_harness(self):
        cc = shutil.which("cc")
        if not cc:
            self.skipTest("no host cc")
        r = subprocess.run(
            [cc, "-DNAC_NAV_HOLDER_TEST", "-I",
             str(ROOT / "emulator-rt/guest-src"),
             str(ROOT / "tests/nav_holder_maps_harness.c"),
             "-o", str(self.harness)],
            capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_reader_crosses_procfs_page_boundaries(self):
        lines = []
        for i in range(120):
            start = 0x10000000 + i * 0x1000
            lines.append(
                "%08x-%08x r-xp 00000000 fe:00 %d /usr/lib/libfill%03d.so"
                % (start, start + 0x1000, 1000 + i, i))
        nav_at = len("\n".join(lines)) + 1
        self.assertGreater(nav_at, 4096,
                           "fixture must push the library past one proc page")
        start = 0x47970000          # bias 0x10000000
        lines.append("%08x-%08x r-xp 00000000 fe:00 4242 "
                     "/usr/lib/navkit/libNavKit.NDS.so"
                     % (start, start + 0x2a91000))
        # Real second PT_LOAD layout: p_vaddr - p_offset is 0x37978000, i.e.
        # 0x8000 above the image base. A one-constant rule reports a false
        # inconsistent_mappings here (run 2, 2026-12-06).
        lines.append("4a408000-4ab8b000 rw-p 02a90000 fe:00 4242 "
                     "/usr/lib/navkit/libNavKit.NDS.so")
        self.fixture.write_text("\n".join(lines) + "\n")
        self.build_harness()
        r = subprocess.run([str(self.harness), str(self.fixture)],
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("lines=122", r.stdout)
        self.assertIn("bias=0x10000000", r.stdout)

    def test_reader_keeps_the_link_base_when_bias_is_zero(self):
        self.fixture.write_text(
            "37970000-3a409000 r-xp 00000000 fe:00 1 "
            "/usr/lib/navkit/libNavKit.NDS.so\n"
            "3a408000-3ab8b000 rw-p 02a90000 fe:00 1 "
            "/usr/lib/navkit/libNavKit.NDS.so\n")
        self.build_harness()
        r = subprocess.run([str(self.harness), str(self.fixture)],
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("bias=0x0", r.stdout)

    def test_runtime_addresses_are_bias_plus_link_va(self):
        """Pin the arithmetic that run 3 got wrong.

        bias is a load bias, so runtime = bias + absolute link VA. Treating
        the link VAs as offsets from the image base produced 0x304a50 instead
        of 0x37c74a50 and the setter check refused (run 3, 2026-12-06).
        """
        self.fixture.write_text(
            "37970000-3a409000 r-xp 00000000 fe:00 1 "
            "/usr/lib/navkit/libNavKit.NDS.so\n")
        self.build_harness()
        r = subprocess.run([str(self.harness), str(self.fixture)],
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("image=0x47970000", r.stdout)
        self.assertIn("get=0x47c74a48", r.stdout)
        self.assertIn("set=0x47c74a50", r.stdout)
        self.assertIn("holder=0x4ab47344", r.stdout)
        self.assertIn("vtable=0x4a428cd0", r.stdout)


class NavHolderSourceGuardsTest(unittest.TestCase):
    def test_host_runner_forwards_the_switch(self):
        self.assertIn("'NAV_HOLDER_BIND'", QEMU_RT.read_text())

    def test_source_resolves_the_live_base_before_calling(self):
        src = C_SRC.read_text()
        for needle in (
            "/proc/self/maps",              # live load bias, never assumed
            "ELF_MAGIC",                    # mapped image check
            "ARM_STR_R1_R0_4",              # shipped setter opcode
            "ARM_LDR_R0_R0_4",              # shipped getter opcode
            "NAC_NAV_HOLDER BASE",
            "NAC_NAV_HOLDER BIND via=shipped_setter",
            "NAC_NAV_HOLDER FAIL",
        ):
            self.assertIn(needle, src, needle)
        for forbidden in ("system(", "execl(", "execv(", "popen("):
            self.assertNotIn(forbidden, src, forbidden)
        self.assertIn("NAC_RT_NAV_HOLDER_BIND", HELPER.read_text())
        self.assertIn("libNacNavHolderBind.so", LAUNCHER.read_text())
        self.assertTrue(BUILD.is_file())
        self.assertIn("libNacNavHolderBind.so", BUILD.read_text())


if __name__ == "__main__":
    unittest.main()
