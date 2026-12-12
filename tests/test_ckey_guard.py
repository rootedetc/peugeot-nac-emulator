#!/usr/bin/env python3
"""Contract tests for the CPersistence::CKey::getFilePath guard preload.

`emulator-rt/guest-src/nac_ckey_guard.c` is the opt-in shim for the trap in
notes/UPSTREAM-WATCH-2026-12-12.md §1.2: the shipped
`CPersistence::CKey::getFilePath(char**, unsigned int*, int*)` leaves some
out-slots uninitialised on its early-return paths and the shipped Settings
callers consume stale stack bytes (Settings crash upstream; our task: the same
crash class must not be reproducible through our Settings lane).

Contract pinned here (no QEMU):
- the shim compiles (host `cc -fsyntax-only`) and exports the exact mangled
  symbol;
- with NAC_RT_CKEY_GUARD=1 every out-slot is zeroed BEFORE the RTLD_NEXT call
  and the real return value passes through (behavioural, host harness);
- with the gate off it is a pure pass-through and prints no marker;
- the NAC_CKEY_GUARD stderr marker is bounded (first hit, then one line per
  4096), so it cannot flood the app log;
- prepare_rt.py builds libNacCkeyGuard.so alongside the other guest .so s.
"""
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "emulator-rt/guest-src/nac_ckey_guard.c"
BUILD_SCRIPT = ROOT / "emulator-rt/guest-src/build_ckey_guard.sh"
HARNESS = ROOT / "tests/ckey_guard_behaviour.c"
PREPARE = ROOT / "tools/prepare_rt.py"

SYMBOL = "_ZN12CPersistence4CKey11getFilePathEPPcPjPi"
MARKER = "NAC_CKEY_GUARD"
GATE = "NAC_RT_CKEY_GUARD"

RTLD_NEXT_DEF = re.compile(
    r"#define\s+RTLD_NEXT\s+\(\s*\(void\s*\*\)\s*(-?(?:0x)?[0-9A-Fa-f]+)\s*[lL]?\s*\)"
)


def run_harness(mode):
    cc = shutil.which("cc") or shutil.which("clang")
    if not cc:
        raise unittest.SkipTest("no host cc")
    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp) / "ckey-harness"
        build = subprocess.run(
            [cc, "-std=c99", "-Wall", "-o", str(binary), str(HARNESS), str(SRC)],
            capture_output=True, text=True, timeout=120)
        if build.returncode != 0:
            raise AssertionError("harness build failed: " + build.stderr)
        run = subprocess.run([str(binary), mode], capture_output=True,
                             text=True, timeout=60)
        return run.returncode, run.stdout + "\n" + run.stderr


class ShimSourceTest(unittest.TestCase):
    def setUp(self):
        self.src = SRC.read_text()

    def test_interposes_the_exact_mangled_symbol(self):
        self.assertRegex(
            self.src,
            r"int\s+_ZN12CPersistence4CKey11getFilePathEPPcPjPi\s*\(")
        self.assertIn(SYMBOL, self.src)

    def test_signature_is_three_out_slots(self):
        body = self.src[self.src.index("getFilePathEPPcPjPi("):]
        self.assertIn("char **path", body)
        self.assertIn("unsigned int *size", body)
        self.assertIn("int *handle", body)

    def test_gate_is_the_documented_env_var(self):
        self.assertIn('getenv("%s")' % GATE, self.src)
        self.assertIn("NAC_RT_CKEY_GUARD", self.src)

    def test_rtld_next_is_glibc_minus_one(self):
        # The B8 loader fault (dlsym((void *)-2)) must not come back here.
        found = [m.group(1) for m in RTLD_NEXT_DEF.finditer(self.src)]
        self.assertEqual(found, ["-1"], "RTLD_NEXT must be (void *)-1l")

    def test_out_slots_are_cleared_not_leaked_or_freed(self):
        code = self.src
        self.assertIn("*path = (char *)0", code)
        self.assertIn("*size = 0", code)
        self.assertIn("*handle = -1", code)

    def test_marker_is_bounded(self):
        self.assertIn('"%s hits=%%u\\n"' % MARKER, self.src)
        self.assertIn("% 4096U", self.src)

    def test_clearing_happens_before_the_rtld_next_call(self):
        body = self.src[self.src.index("ckey_gate_on())"):]
        clear = body.index('if (path) *path = (char *)0;')
        forward = body.index("return real(path, size, handle);")
        self.assertLess(clear, forward)
        self.assertIn("dlsym((void *)-1l", body[clear:forward])


class HostBehaviourTest(unittest.TestCase):
    """The REAL shim source, compiled and driven on the host (no QEMU)."""

    def test_gate_on_clears_outputs_passes_return_through(self):
        rc, out = run_harness("on")
        self.assertEqual(rc, 0, out)
        self.assertIn("RESULT PASS", out)

    def test_gate_off_is_pure_passthrough(self):
        rc, out = run_harness("off")
        self.assertEqual(rc, 0, out)
        self.assertIn("RESULT PASS", out)


class BuildWiringTest(unittest.TestCase):
    def test_build_script_targets_the_guest_abi(self):
        text = BUILD_SCRIPT.read_text()
        self.assertIn("arm-linux.3.10.0-gnueabihf.2.18", text)
        self.assertIn("-mcpu=cortex_a9", text)
        self.assertIn("-nostdlib", text)
        self.assertIn("libNacCkeyGuard.so", text)
        self.assertIn("lib/libdl-2.18.so", text)
        self.assertIn("lib/libc.so.6", text)

    def test_prepare_rt_builds_it_with_the_other_guest_sos(self):
        text = PREPARE.read_text()
        start = text.index("def build_ckey_guard():")
        end = text.index("\ndef ", start + 10)
        body = text[start:end]
        self.assertIn("build_ckey_guard.sh", body)
        self.assertIn("libNacCkeyGuard.so", body)
        self.assertIn("nac_ckey_guard.c", BUILD_SCRIPT.read_text())
        self.assertIn("build_ckey_guard()", text)
        # run_all must invoke it after the build functions start (packing picks
        # up everything under emulator-rt/guest/*.so).
        run_all = text[text.index("def run_all():"):]
        self.assertLess(run_all.index("build_stat_spy()"),
                        run_all.index("build_ckey_guard()"))


if __name__ == "__main__":
    unittest.main()
