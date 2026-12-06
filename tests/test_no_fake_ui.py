#!/usr/bin/env python3
"""G8 guard: the 1:1 acceptance lane must never enable host-drawn UI.

The shipped firmware renders every pixel.  Two diagnostic-only features in
emulator-rt/guest-src/nac_stream_bridge.c can paint over the shipped frame
(the payload menu and the WHDSHELL per-tile "app page").  They are compiled
out of the 1:1 bridge (`#ifdef NAC_BRIDGE_DIAG_MENU`), opt-in only in a
separately named research artifact, and must stay off in the 1:1 lane; if a
future change enables them in the launcher or a witness, this test fails
before an evidence run can claim 1:1.

This is a static contract test: it does not start QEMU and does not inspect
pixels.  Runtime pixel provenance is covered by the fidelity audit note.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Launchers/witnesses that produce acceptance or reference evidence.
ONE_TO_ONE_FILES = (
    "run-real.sh",
    "tools/bench_boot.py",
    "tools/qemu_rt3.py",
    "tools/run_visible_emu.py",
    "tools/rt_stock_witness.py",
    "tools/six_tile_witness.py",
    "tools/full_os_witness.py",
    "tools/home_switch_witness.py",
    "tools/combined_witness.py",
)

# Assignment forms: NAME=0/1/2, NAME="${NAME:-1}", export NAME=...
ASSIGN = re.compile(
    r"NAC_RT_(?:PAYLOAD_MENU|WHDSHELL)\s*=\s*[\"']?(?:\$\{[^}]*:-)?([0-9]+)",
)


DIAG_SYMBOLS = (
    "render_menu", "render_app_page", "menu_rect", "menu_text",
    "menu_triangle", "shell_sidebars", "shell_clock", "present_content",
    "menu_action", "stream_cached", "nav_hint", "EMULATOR PAGE",
    "PATCHES & PAYLOADS", "NAC_MENU_TOGGLE",
)


class TestCompileContract(unittest.TestCase):
    """The drawing code must be absent from the DEFAULT preprocessed source.

    This uses the real C preprocessor, not a grep: it proves the #ifdef split
    actually removes the drawing translation units from the 1:1 build.
    """

    def _preprocess(self, *defines):
        cc = shutil.which("cc") or shutil.which("clang")
        if not cc:
            self.skipTest("no C preprocessor available")
        cmd = [cc, "-E", "-P"]
        cmd += [f"-D{d}" for d in defines]
        cmd.append(str(ROOT / "emulator-rt/guest-src/nac_stream_bridge.c"))
        proc = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return proc.stdout

    def test_default_source_excludes_drawing_symbols(self):
        text = self._preprocess()
        for symbol in DIAG_SYMBOLS:
            self.assertNotIn(symbol, text,
                             f"default build still contains {symbol!r}")
        self.assertIn("NAC_DIAG_MENU_UNAVAILABLE", text,
                      "default build must log a clear unavailable marker")
        self.assertIn("NAC_RT_BRIDGE_LOADED", text,
                      "default build lost the real stream bridge")

    def test_diag_source_defines_the_drawing_path(self):
        text = self._preprocess("NAC_BRIDGE_DIAG_MENU")
        for symbol in DIAG_SYMBOLS:
            self.assertIn(symbol, text,
                          f"diag build is missing {symbol!r}")

    def test_artifacts_are_distinct(self):
        prep = (ROOT / "tools/prepare_rt.py").read_text()
        self.assertIn("NAC_BRIDGE_DIAG_MENU", prep)
        self.assertIn("libNacStreamBridge.diag.so", prep)
        self.assertIn('"-DNAC_BRIDGE_DIAG_MENU"', prep)
        self.assertIn('default_defines = ["-DNAC_RT_MINIMAL"] if minimal else []', prep)
        self.assertRegex(prep, r"diag_guest\s*=\s*GUEST / \"libNacStreamBridge.diag.so\"")
        start = (ROOT / "emulator-rt/guest/rt-start.sh").read_text()
        self.assertIn("libNacStreamBridge.diag.so", start)
        self.assertIn("NAC_DIAG_MENU_UNAVAILABLE", start)
        self.assertIn("NAC_RT_BRIDGE", start)

    def test_built_artifacts_if_present(self):
        default = ROOT / "emulator-rt/guest/libNacStreamBridge.so"
        diag = ROOT / "emulator-rt/guest/libNacStreamBridge.diag.so"
        if default.is_file():
            self.assertNotIn(b"EMULATOR PAGE", default.read_bytes(),
                             "default .so still contains the emulator page")
        if diag.is_file():
            self.assertIn(b"EMULATOR PAGE", diag.read_bytes(),
                          "diag .so is missing the emulator page")


class TestNoFakeUiInOneToOneLane(unittest.TestCase):
    def test_run_real_disables_both_host_pages(self):
        text = (ROOT / "run-real.sh").read_text()
        self.assertRegex(text, r"export\s+NAC_RT_PAYLOAD_MENU=0\b")
        self.assertRegex(text, r"export\s+NAC_RT_WHDSHELL=0\b")

    def test_acceptance_files_never_enable_a_host_page(self):
        offenders = []
        for rel in ONE_TO_ONE_FILES:
            path = ROOT / rel
            if not path.is_file():
                continue
            for lineno, line in enumerate(path.read_text().splitlines(), 1):
                if line.lstrip().startswith("#"):
                    continue
                for m in ASSIGN.finditer(line):
                    if int(m.group(1)) != 0:
                        offenders.append(f"{rel}:{lineno}: {line.strip()}")
        self.assertEqual(offenders, [], "\n".join(offenders))

    def test_bridge_pages_remain_opt_in(self):
        src = (ROOT / "emulator-rt/guest-src/nac_stream_bridge.c").read_text()
        # The fake page is only reached from shell_mode, and shell_mode is
        # itself derived from the payload menu level AND the WHDSHELL env,
        # all inside the compile-time guard (see TestCompileContract).
        self.assertIn('getenv("NAC_RT_PAYLOAD_MENU")', src)
        self.assertIn('env_flag("NAC_RT_WHDSHELL")', src)
        self.assertRegex(
            src,
            r"shell_mode\s*=\s*interactive_mode\s*&&\s*env_flag\(\"NAC_RT_WHDSHELL\"\)",
        )
        # No unconditional call path into render_app_page: the call must sit in
        # a shell_mode-guarded block.
        lines = src.splitlines()
        calls = [i for i, line in enumerate(lines) if "render_app_page();" in line
                 and not line.lstrip().startswith("/*")]
        self.assertTrue(calls, "render_app_page is no longer called")
        for idx in calls:
            window = "\n".join(lines[max(0, idx - 4):idx + 1])
            self.assertIn("shell_mode", window,
                          f"render_app_page call not shell_mode-guarded near line {idx + 1}")


if __name__ == "__main__":
    unittest.main()
