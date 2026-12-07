#!/usr/bin/env python3
"""Offline proof of the nav holder-bind shim (no QEMU, no guest run).

What is pinned here (notes/re/confstore-abi-2026-12-07.md §6, slot-4 prep)
------------------------------------------------------------------------
1. WIRING  NAC_RT_NAV_HOLDER_BIND / NAC_RT_NAV_HOLDER_TRACE travel host env
   -> qemu_rt3 allow-list (and the 1015-byte entry-line preamble) -> the one
   diag-env key list -> nac-tile-apps.sh's start_nav_stack word list, and the
   launch word list is unchanged when the switch is off.
2. HOST BUILD of the real guest source with NAC_NAV_HOLDER_TEST: the
   /proc/self/maps reader crosses procfs page boundaries (run 1, 2026-12-06),
   and the runtime=link VA + bias arithmetic is pinned (run 3).
3. DECODER vs THE FIRMWARE IMAGE: the pinned prologues, the gate's own lock
   `bl`, and the single retargeted `bl` of the FUN_3823a020 copy are read
   from the real libNavKit.NDS.so and must match the shim's assumptions.
4. FIXTURE SHAPE: contract-faithful per the ABI note (store get 16 / set 0 are
   NOT part of this fixture; it is an object SHAPE only), a real mutex that
   never overlaps a base-vptr write, +0x08 storing r1.
5. MARKETERS + VERDICT WORDING the slot-4 run's evidence must carry,
   including the binding labelling rule (get rc=-1 / fd04_rc=0 is STOCK).
6. GUEST BUILD: libNacNavHolderBind.so builds with hidden symbols, so
   preloading it cannot interpose on libc.

A gated run is still the only thing that can prove anything about the guest;
nothing here does.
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
WITNESS = ROOT / "tools/six_tile_witness.py"
C_SRC = ROOT / "emulator-rt/guest-src/nac_nav_holder_bind.c"
ASM_SRC = ROOT / "emulator-rt/guest-src/nac_nav_holder_trace.S"
BUILD = ROOT / "emulator-rt/guest-src/build_nav_holder_bind.sh"
MAPS_HARNESS = ROOT / "tests/nav_holder_maps_harness.c"
TRACE_HARNESS = ROOT / "tests/nav_gate_trace_harness.c"
FW = ROOT / ("firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/"
             "usr/lib/navkit/libNavKit.NDS.so")
EVIDENCE_SH = ROOT / "emulator-rt/guest/nac-evidence.sh"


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


def host_cc() -> str:
    cc = shutil.which("cc")
    if not cc:
        raise unittest.SkipTest("no host cc")
    return cc


class DiagEnvTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.diag = self.base / "nac-tile-diag.env"

    def tearDown(self):
        self.tmp.cleanup()

    def test_switch_and_trace_round_trip_through_the_one_key_list(self):
        script = ('. "%s"\nnac_tile_diag_write\n. "%s"\nnac_tile_diag_load\n'
                  'printf "%%s/%%s" "${NAC_RT_NAV_HOLDER_BIND:-unset}" '
                  '"${NAC_RT_NAV_HOLDER_TRACE:-unset}"' % (HELPER, HELPER))
        env = env_dict(self.base, NAC_TILE_DIAG_ENV=str(self.diag),
                       NAC_RT_NAV_HOLDER_BIND="1",
                       NAC_RT_NAV_HOLDER_TRACE="both")
        r = subprocess.run(["sh", "-c", script], env=env,
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("NAC_RT_NAV_HOLDER_BIND=1", self.diag.read_text())
        self.assertIn("NAC_RT_NAV_HOLDER_TRACE=both", self.diag.read_text())
        self.assertEqual(r.stdout, "1/both")

    def test_default_is_off(self):
        script = '. "%s"\nnac_tile_diag_write\n' % HELPER
        env = env_dict(self.base, NAC_TILE_DIAG_ENV=str(self.diag))
        r = subprocess.run(["sh", "-c", script], env=env,
                           capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("NAC_RT_NAV_HOLDER_BIND=0", self.diag.read_text())
        self.assertIn("NAC_RT_NAV_HOLDER_TRACE=0", self.diag.read_text())


class LauncherTest(unittest.TestCase):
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
        # The launcher backgrounds both engines; under a loaded host the
        # grandchild can outlive a call that returns immediately, so wait for
        # it instead of racing it (a lost dump is how these tests flake).
        r = subprocess.run(["sh", "-c", script, "sh"], env=env,
                           capture_output=True, text=True, timeout=60)
        for dump in (self.navkit_dump, self.genkit_dump):
            self.wait_dump(dump, timeout=30.0)
        return r

    def wait_dump(self, path: Path, timeout: float = 30.0) -> str:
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
            "NAC_TILE_NAV_HOLDER_BIND preload=%s mode=bind trace=0"
            % self.holder_so, r.stdout)
        for name, dump in (("NavKitApp", self.navkit_dump),
                           ("GenKit", self.genkit_dump)):
            child = parse_dump(self.wait_dump(dump))
            self.assertIn(str(self.holder_so), child.get("LD_PRELOAD", ""),
                          name)
            self.assertEqual(child.get("NAC_NAV_HOLDER_BIND"), "1", name)
            self.assertEqual(child.get("NAC_NAV_HOLDER_LOG"),
                             "/tmp/nav-holder.log", name)
            self.assertNotIn("NAC_RT_NAV_HOLDER_TRACE", child, name)
            # Still the shipped env -i contract, not the launcher's env.
            self.assertNotIn("NAC_TILE_NAC_DIR", child, name)

    def test_trace_selector_reaches_the_preload(self):
        self.write_diag(NAC_RT_NAV_HOLDER_BIND="1",
                        NAC_RT_NAV_HOLDER_TRACE="both")
        r = self.run_launch()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("trace=both", r.stdout)
        for dump in (self.navkit_dump, self.genkit_dump):
            child = parse_dump(self.wait_dump(dump))
            self.assertEqual(child.get("NAC_RT_NAV_HOLDER_TRACE"), "both")

    def test_trace_off_when_bind_off(self):
        self.write_diag(NAC_RT_NAV_HOLDER_TRACE="both")
        r = self.run_launch()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for dump in (self.navkit_dump, self.genkit_dump):
            child = parse_dump(self.wait_dump(dump))
            self.assertNotIn("NacNavHolderBind", child.get("LD_PRELOAD", ""))
            self.assertNotIn("NAC_RT_NAV_HOLDER_TRACE", child)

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


class HostHarnessTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.cc = host_cc()

    def tearDown(self):
        self.tmp.cleanup()

    def build(self, src: Path, out: str) -> Path:
        exe = self.base / out
        r = subprocess.run(
            [self.cc, "-DNAC_NAV_HOLDER_TEST", "-I",
             str(ROOT / "emulator-rt/guest-src"), str(src), "-o", str(exe)],
            capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return exe

    def test_maps_reader_crosses_procfs_pages_and_keeps_link_arithmetic(self):
        lines = []
        for i in range(120):
            start = 0x10000000 + i * 0x1000
            lines.append(
                "%08x-%08x r-xp 00000000 fe:00 %d /usr/lib/libfill%03d.so"
                % (start, start + 0x1000, 1000 + i, i))
        nav_at = len("\n".join(lines)) + 1
        self.assertGreater(nav_at, 4096,
                           "fixture must push the library past one proc page")
        lines.append("4a408000-4ab8b000 rw-p 02a90000 fe:00 4242 "
                     "/usr/lib/navkit/libNavKit.NDS.so")
        start = 0x47970000          # bias 0x10000000
        lines.append("%08x-%08x r-xp 00000000 fe:00 4242 "
                     "/usr/lib/navkit/libNavKit.NDS.so"
                     % (start, start + 0x2a91000))
        fixture = self.base / "nav.maps"
        fixture.write_text("\n".join(lines) + "\n")
        exe = self.build(MAPS_HARNESS, "maps")
        r = subprocess.run([str(exe), str(fixture)], capture_output=True,
                           text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("lines=122", r.stdout)
        self.assertIn("bias=0x10000000", r.stdout)
        # runtime = bias + absolute link VA (run 3 got this wrong)
        self.assertIn("image=0x47970000", r.stdout)
        self.assertIn("get=0x47c74a48", r.stdout)
        self.assertIn("set=0x47c74a50", r.stdout)
        self.assertIn("holder=0x4ab47344", r.stdout)
        self.assertIn("vtable=0x4a428cd0", r.stdout)

    def test_maps_reader_keeps_the_link_base_when_bias_is_zero(self):
        fixture = self.base / "zero.maps"
        fixture.write_text(
            "37970000-3a409000 r-xp 00000000 fe:00 1 "
            "/usr/lib/navkit/libNavKit.NDS.so\n"
            "3a408000-3ab8b000 rw-p 02a90000 fe:00 1 "
            "/usr/lib/navkit/libNavKit.NDS.so\n")
        exe = self.build(MAPS_HARNESS, "maps0")
        r = subprocess.run([str(exe), str(fixture)], capture_output=True,
                           text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("bias=0x0", r.stdout)

    @unittest.skipUnless(FW.is_file(), "firmware image not present")
    def test_tracer_decoder_matches_the_shipped_image(self):
        exe = self.build(TRACE_HARNESS, "trace")
        r = subprocess.run([str(exe), str(FW)], capture_output=True,
                           text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("HARNESS PASS", r.stdout)
        self.assertIn("gate lock bl word=0xebe5c396 target=0x37baafc4 ok",
                      r.stdout)
        # the check's own words are pinned against the image (the decoder the
        # tracer depends on), and the retired copy's `bl` still decodes
        self.assertIn("check_body=ok ok", r.stdout)
        self.assertIn("tas bl word=0xebfffd7d target=0x38239638 ok", r.stdout)


class SourceGuardsTest(unittest.TestCase):
    def test_switch_names_are_forwarded(self):
        self.assertIn("'NAV_HOLDER_BIND'", QEMU_RT.read_text())
        # TRACE rides the prefixed NAC_RT_NAV_HOLDER_ export preamble AND the
        # bare-name forward list; run4 asked for `pers` and the preload still
        # logged `reason=switch_off` because the name was missing here.
        self.assertIn("'NAV_HOLDER_TRACE'", QEMU_RT.read_text())
        self.assertIn("NAV_HOLDER_TRACE", QEMU_RT.read_text())
        self.assertIn("NAC_RT_NAV_HOLDER_", QEMU_RT.read_text())  # preamble
        self.assertIn("NAC_RT_NAV_HOLDER_BIND", HELPER.read_text())
        self.assertIn("NAC_RT_NAV_HOLDER_TRACE", HELPER.read_text())
        self.assertIn("libNacNavHolderBind.so", LAUNCHER.read_text())
        self.assertIn("NAC_RT_NAV_HOLDER_TRACE", LAUNCHER.read_text())

    def test_source_resolves_the_live_base_before_calling(self):
        src = C_SRC.read_text()
        for needle in (
            "/proc/self/maps",               # live load bias, never assumed
            "ELF_MAGIC",                     # mapped image check
            "ARM_STR_R1_R0_4",               # shipped setter opcode
            "ARM_LDR_R0_R0_4",               # shipped getter opcode
            "NAC_NAV_HOLDER BASE",
            "NAC_NAV_HOLDER BIND via=shipped_setter",
            "NAC_NAV_HOLDER FAIL",
        ):
            self.assertIn(needle, src, needle)
        for forbidden in ("system(", "execl(", "execv(", "popen("):
            self.assertNotIn(forbidden, src, forbidden)

    def test_fixture_is_layout_faithful(self):
        """§6 Part 2 of the ABI note, checked as source facts."""
        src = C_SRC.read_text()
        # +0x08 must STORE r1 (register-observer), not answer a question
        slot8 = src[src.index("static void slot_register(void)"):]
        slot8 = slot8[:slot8.index("static void slot_registration(void)")]
        self.assertIn("mov %0, r0", slot8)
        self.assertIn("mov %1, r1", slot8)
        # run4: the object owning +0x08 is the block top (r0 may be a base
        # sub-object such as the consumer's this+0x34)
        self.assertIn("top = self & ~0x7fUL", slot8)
        self.assertIn("*(volatile u32 *)(top + FX_REG) = (u32)obs;", slot8)
        self.assertIn("refused=not_our_block", slot8)
        # a real mutex at +0x38-family, initialised, never a constant
        self.assertIn("pthread_mutex_init(o + FX_MUTEX, 0)", src)
        self.assertIn("mutex_roundtrip=%d", src)
        # dtor thunks never free
        dtor = src[src.index("static void slot_dtor(void)"):]
        dtor = dtor[:dtor.index("static void *fixture_vtable(void)")]
        self.assertNotIn("free(", dtor)
        # every vtable word starts null, so a stray call NPEs rather than 0
        vt = src[src.index("static void *fixture_vtable(void)"):]
        vt = vt[:vt.index("static int build_fixture(void)")]
        self.assertIn("memzero(g_fixture_vt, sizeof g_fixture_vt)", vt)
        # the mutex lives at the MEASURED offset: 0x38 is the ctor's member
        # (0x3819d574 `str r1,[r6],#52` with r6 = this+0x38) and the same
        # object the gate body locks (0x3823a150 `add r6,r0,#56`).  nav run2
        # logged 0x40, which was this constant echoed back -- never measured.
        # See notes/nav-holder-run-2026-12-07.md §3 for the re-derivation.
        self.assertIn("#define FX_MUTEX   0x38", src)
        self.assertIn("#define FX_MUTEX_END 0x50", src)
        self.assertIn("#define NAVKIT_GATE_MUTEX_OFF 0x38", src)
        self.assertIn("#define NAVKIT_CTOR_MUTEX_OFF 0x38", src)
        self.assertIn('"ctor_mutex_off=0x38 abi_mutex_off=0x38 in_object=1', src)
        self.assertNotIn("#define FX_MUTEX   0x40", src)

    def test_labelling_rule_is_in_the_source(self):
        src = C_SRC.read_text()
        self.assertIn("get rc=-1", src)
        self.assertIn("fd04_rc=0", src)
        self.assertIn("FABRICATED", src)
        self.assertIn("NAC_NAV_HOLDER NULSTORE", src)
        self.assertIn("this_bad=1 reason=not_module_object", src)
        self.assertIn("site=0x%lx this=0x%lx rc=%ld first=1", src)

    def test_trace_is_a_restored_redirection_of_one_word(self):
        src = C_SRC.read_text()
        self.assertIn("TRACE_BYE", src)
        self.assertIn("*(volatile u32 *)g_tr[i].va = g_tr[i].orig0;", src)
        self.assertIn("restored=%d", src)
        asm = ASM_SRC.read_text()
        self.assertIn("add     lr, r5, #4", asm)   # resumes the shipped body
        self.assertIn(".hidden nac_holder_trace_enter", asm)

    def test_evidence_script_surfaces_gate_and_crash_counts(self):
        s = EVIDENCE_SH.read_text()
        self.assertIn("SIX_NAV_CRASH_3823A168=", s)
        self.assertIn("NAC_NAV_PERS_", s)
        self.assertIn("SIX_NAV_PERS", s)

    def test_witness_verdict_wording(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("w", WITNESS)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        passed = ("NAC_NAV_HOLDER MANAGER state=real\n"
                  "SIX_NAV_CRASH_3823A168=0\n")
        u1a = ("NAC_NAV_PERS_GATE this_bad=1 reason=not_module_object "
               "vptr=0x1 this=0x2\nSIX_NAV_CRASH_3823A168=1\n")
        still = "SIX_NAV_CRASH_3823A168=3\n"
        self.assertIn("gate_passed", m.nav_holder_observation(passed)["verdict"])
        self.assertIn("U1a_open",
                      m.nav_holder_observation(u1a)["verdict"])
        self.assertIn("U1a_open",
                      m.nav_holder_observation(still)["verdict"])
        self.assertTrue(m.nav_holder_observation(passed)["manager_real"])

    def test_build_script_hides_every_symbol(self):
        s = BUILD.read_text()
        self.assertIn("-fvisibility=hidden", s)
        self.assertIn("nm -D --defined-only", s)
        self.assertIn("NAC_NAV_HOLDER_EXPECT_MUTEX=24", s)
        self.assertIn("nac_nav_holder_trace.S", s)
        self.assertIn("shipped_setter", s)
        self.assertIn("this_bad", s)


if __name__ == "__main__":
    unittest.main()
