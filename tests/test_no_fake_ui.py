#!/usr/bin/env python3
"""G8 guard: the 1:1 acceptance lane must never enable host-drawn UI.

The shipped firmware renders every pixel.  Two diagnostic-only features in
emulator-rt/guest-src/nac_stream_bridge.c can paint over the shipped frame
(the payload menu and the WHDSHELL per-tile "app page").  They are opt-in and
must stay off in the 1:1 lane; if a future change enables them in the launcher
or a witness, this test fails before an evidence run can claim 1:1.

This is a static contract test: it does not start QEMU and does not inspect
pixels.  Runtime pixel provenance is covered by the fidelity audit note.
"""
from __future__ import annotations

import re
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
    "tools/combined_witness.py",
)

# Assignment forms: NAME=0/1/2, NAME="${NAME:-1}", export NAME=...
ASSIGN = re.compile(
    r"NAC_RT_(?:PAYLOAD_MENU|WHDSHELL)\s*=\s*[\"']?(?:\$\{[^}]*:-)?([0-9]+)",
)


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
        # itself derived from the payload menu level AND the WHDSHELL env.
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
