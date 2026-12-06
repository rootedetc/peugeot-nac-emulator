#!/usr/bin/env python3
"""Contract tests for the ApplicationFwkCore AFW-init preload shim (no QEMU).

`emulator-rt/guest-src/nac_afw_init.c` is preloaded into ApplicationFwkCore
(`hmi-start.sh`, not the master) to run the stock AFW extension ctors and,
since the 2026-12-06 B8 probes, to pass through QCoreApplication::exec /
QEventLoop::exec / processEvents.

The 2026-12-06 loader fault was `dlsym(handle = (void *)-2)`: the shim defined
RTLD_NEXT as -2, glibc's do_sym only special-cases 0 and -1, and
_dl_lookup_symbol_x dereferenced `handle + 0x1d0` (= 0x1ce). The crash line was
captured from /tmp/nac-hmi-framework.log, i.e. the ApplicationFwkCore process,
not the master (notes/re/b8-rtld-next-audit-2026-12-06.md).

These tests pin the one-line fix (RTLD_NEXT = -1), forbid a negative literal
other than -1 in any guest RTLD_NEXT definition, and keep the null-guarded
pass-through and the ApplicationFwkCore-only preload wiring.
"""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "emulator-rt/guest-src/nac_afw_init.c"
GUEST_SRC = ROOT / "emulator-rt/guest-src"
PREPARE = ROOT / "tools/prepare_rt.py"
HMI_START = ROOT / "emulator-rt/guest/hmi-start.sh"

# #define RTLD_NEXT ((void *)-1l)  /  ((void *)-1)  /  ((void *)-1L)
RTLD_NEXT_DEF = re.compile(
    r"#define\s+RTLD_NEXT\s+\(\s*\(void\s*\*\)\s*(-?(?:0x)?[0-9A-Fa-f]+)\s*[lL]?\s*\)"
)

HOOKS = (
    "_ZN16QCoreApplication4execEv",
    "_ZN10QEventLoop4execE6QFlagsINS_17ProcessEventsFlagEE",
    "_ZN16QCoreApplication13processEventsE6QFlagsIN10QEventLoop17ProcessEventsFlagEE",
    "_ZN16QCoreApplication13processEventsE6QFlagsIN10QEventLoop17ProcessEventsFlagEEi",
)


class RtldNextDefinitionTest(unittest.TestCase):
    def setUp(self):
        self.src = SRC.read_text()

    def test_shim_defines_glibc_rtld_next(self):
        found = [m.group(1) for m in RTLD_NEXT_DEF.finditer(self.src)]
        self.assertEqual(found, ["-1"], "nac_afw_init.c must use RTLD_NEXT=-1")

    def test_no_minus_two_sentinel_in_any_guest_shim(self):
        for path in sorted(GUEST_SRC.rglob("*")):
            if path.suffix not in (".c", ".h"):
                continue
            text = path.read_text(errors="replace")
            for match in RTLD_NEXT_DEF.finditer(text):
                self.assertEqual(
                    match.group(1), "-1",
                    "%s defines RTLD_NEXT=%s; glibc's only negative sentinel "
                    "is -1" % (path.name, match.group(1)))

    def test_no_dlsym_call_with_a_hardcoded_minus_two(self):
        self.assertNotRegex(self.src, r"dlsym\s*\(\s*\(void\s*\*\)\s*-2")
        self.assertNotRegex(self.src, r"RTLD_NEXT\s+\(\(void\s*\*\)-2")


class PassThroughTest(unittest.TestCase):
    def setUp(self):
        self.src = SRC.read_text()

    def test_every_hook_resolves_the_next_definition(self):
        for symbol in HOOKS:
            self.assertIn(symbol, self.src, symbol)
        # Four real calls; a later NOTE comment also mentions the pattern.
        code = self.src.split("/* NOTE: do NOT re-add")[0]
        self.assertEqual(code.count("dlsym(RTLD_NEXT"), 4)

    def test_resolved_original_is_null_checked_before_use(self):
        # Two resolution guards + two "missing original -> return 0" guards;
        # the processEvents hooks only forward when the original resolved.
        # Nothing calls a possibly-NULL function pointer.
        self.assertEqual(self.src.count("if (!real_exec)"), 4)
        self.assertEqual(self.src.count("if (real_pe)"), 2)
        self.assertIn("if (!real_exec) return 0;\n    return real_exec();", self.src)
        self.assertIn("if (!real_exec) return 0;\n    return real_exec(self, flags);", self.src)
        self.assertIn("if (real_pe) real_pe(flags);", self.src)
        self.assertIn("if (real_pe) real_pe(flags, maxtime);", self.src)

    def test_registration_gate_still_documented(self):
        # NAC_AFW_INIT=0 remains a registration-off switch; the pass-through
        # hooks must still be safe when it is set (they only log the marker).
        self.assertIn('getenv("NAC_AFW_INIT")', self.src)
        self.assertIn("NAC_AFW_INIT_DISABLED", self.src)


class BuildAndPreloadScopeTest(unittest.TestCase):
    def test_guest_build_links_guest_libdl_and_libc(self):
        text = PREPARE.read_text()
        start = text.index("def build_afw_init():")
        end = text.index("\ndef ", start + 10)
        body = text[start:end]
        self.assertIn("nac_afw_init.c", body)
        self.assertIn("libNacAfwInit.so", body)
        self.assertIn("lib/libdl.so.2", body)
        self.assertIn("lib/libc.so.6", body)
        self.assertIn("build_afw_init()", text)

    def test_shim_is_preloaded_into_application_framework_only(self):
        text = HMI_START.read_text()
        self.assertIn(
            'env NAC_AFW_INIT="$nac_afw_init_env" LD_PRELOAD="$afw_preload"',
            text)
        master_start = text.index("start_master_native() {")
        master_end = text.index("start_master_native", master_start + 25)
        self.assertNotIn("NacAfwInit", text[master_start:master_end],
                         "the master must not inherit this shim")


if __name__ == "__main__":
    unittest.main()
