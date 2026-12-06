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
other than -1 in any guest RTLD_NEXT definition, keep the null-guarded
pass-through and the ApplicationFwkCore-only preload wiring, and pin the
NAC_AFW_INIT opt-in contract that terra-fix-e1/e2 exposed: enabled mode must
load the default library list, never dlopen the literal path "1", and
enable/disable must be explicit.
"""
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "emulator-rt/guest-src/nac_afw_init.c"
GUEST_SRC = ROOT / "emulator-rt/guest-src"
ENV_HEADER = GUEST_SRC / "nac_afw_init_env.h"
ENV_TEST = GUEST_SRC / "test_afw_init_env.c"
PREPARE = ROOT / "tools/prepare_rt.py"
HMI_START = ROOT / "emulator-rt/guest/hmi-start.sh"

# #define RTLD_NEXT ((void *)-1l)  /  ((void *)-1)  /  ((void *)-1L)
RTLD_NEXT_DEF = re.compile(
    r"#define\s+RTLD_NEXT\s+\(\s*\(void\s*\*\)\s*(-?(?:0x)?[0-9A-Fa-f]+)\s*[lL]?\s*\)"
)

C_COMMENT = re.compile(r"/\*.*?\*/", re.S)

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

    def test_no_minus_two_handle_in_executable_code(self):
        # Comments keep the historical fault description; no executable line
        # may carry a -2 handle (glibc's only negative sentinel is -1).
        code = C_COMMENT.sub("", self.src)
        self.assertNotIn("-2", code, "a -2 handle is back in the shim code")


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


class AfwInitEnvContractTest(unittest.TestCase):
    """NAC_AFW_INIT: explicit enable/disable, default list, no literal path."""

    def setUp(self):
        self.src = SRC.read_text()

    def test_shim_includes_the_shared_classifier(self):
        self.assertIn('#include "nac_afw_init_env.h"', self.src)
        self.assertIn("nac_afw_init_classify(env)", self.src)
        self.assertIn("nac_afw_init_item_is_abs_path", self.src)

    def test_old_treat_every_nonempty_value_as_a_path_list_is_gone(self):
        # terra-fix-e1/e2: `NAC_AFW_INIT=1` took the custom-list branch and
        # called dlopen("1"), so the default list never ran.
        code = C_COMMENT.sub("", self.src)
        self.assertNotIn("if (!env || !*env)", code)
        self.assertNotRegex(code, r"env\[0\]\s*==\s*'0'")

    def test_custom_items_are_validated_before_dlopen(self):
        code = C_COMMENT.sub("", self.src)
        loop = code[code.index("while ((item = next_item(&cursor)) != 0)"):]
        self.assertLess(loop.index("nac_afw_init_item_is_abs_path(item)"),
                        loop.index("init_one(item, i, total)"))

    def test_default_list_is_eight_absolute_paths(self):
        match = re.search(
            r"static const char \*DEFAULT_LIBS\[\] = \{(.*?)\n\};",
            self.src, re.S)
        self.assertIsNotNone(match)
        libs = re.findall(r'"([^"]*)"', match.group(1))
        self.assertEqual(len(libs), 8, libs)
        for path in libs:
            self.assertTrue(path.startswith("/"), path)
        self.assertNotIn("1", libs, "a bare token is not a library path")

    def test_host_contract_harness_passes(self):
        # Compiles and runs the SAME classifier/validator the guest shim
        # includes. This is the behavioural proof, not a source grep.
        cc = shutil.which("cc") or shutil.which("clang")
        if not cc:
            self.skipTest("no host cc")
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / "t_afw_init_env"
            build = subprocess.run(
                [cc, "-std=c99", "-Wall", "-Wextra", "-Werror",
                 "-I", str(GUEST_SRC), "-o", str(binary), str(ENV_TEST)],
                capture_output=True, text=True, timeout=120)
            self.assertEqual(build.returncode, 0, build.stderr)
            run = subprocess.run([str(binary)], capture_output=True, text=True,
                                 timeout=60)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertIn("RESULT PASS", run.stdout)


class CallerReferenceRegistrationTest(unittest.TestCase):
    """The shipped ctor registers CallerReference; the shim must verify/repeat it.

    Without this metatype entry QtDBus refuses to relay
    CApplicationControlService::registerApplication, so no app receives
    onRegistrationDone and its HMI/data services never start. The fix calls
    the same shipped helper symbols, not a substitute service.
    """

    def setUp(self):
        self.src = SRC.read_text()
        self.code = C_COMMENT.sub("", self.src)

    def test_registration_uses_the_shipped_helper_symbols(self):
        self.assertIn("_ZN11QMetaObject14normalizedTypeEPKc", self.src)
        # split across two source literals to stay readable
        self.assertIn(
            "_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvE",
            self.src)
        self.assertIn("PFS3_S3_PKvE", self.src)
        self.assertIn("i6QFlagsINS_8TypeFlagEEPK11QMetaObject", self.src)
        # The similar PFS3_PKvE overload takes a one-argument constructor and
        # is not exported by this libQt5Core; using it made dlsym return NULL
        # (run1: NAC_AFW_INIT_CALLERREF missing norm=1 reg=0).
        self.assertNotIn("PFS3_PKvEi6QFlags", self.code)
        for helper in (
                "QMetaTypeFunctionHelperI15CallerReferenceLb1EE8DestructEPv",
                "QMetaTypeFunctionHelperI15CallerReferenceLb1EE9ConstructEPvPKv",
                "_ZN15CallerReference16staticMetaObjectE"):
            self.assertIn(helper, self.src, helper)

    def test_size_and_flags_match_the_shipped_ctor(self):
        self.assertIn("reg(storage, destruct, construct, 0x18, 3, meta)",
                      self.code)

    def test_registration_runs_after_the_extension_list(self):
        self.assertLess(self.code.index("register_caller_reference();"),
                        self.code.index("NAC_AFW_INIT_AEC_DB"))

    def test_libAEC_handle_is_captured_from_the_loaded_path(self):
        self.assertIn('ends_with(path, "libAEC.so")', self.code)
        self.assertIn("aec_handle = h;", self.code)


class ShippedQtCoreSymbolTest(unittest.TestCase):
    """The symbol must exist in the shipped libQt5Core, not just look right.

    The first runtime attempt used the PFS3_PKvE overload, which this
    libQt5Core does not export; dlsym returned NULL and AFW still could not
    relay CallerReference. Reading the shipped .dynsym is the offline check
    that would have caught it.
    """

    QT_CORE = (ROOT / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/"
               "ubifs-root/usr/lib/libQt5Core.so.5.5.0")

    def test_exported_symbol_matches_the_shim(self):
        if not self.QT_CORE.exists():
            self.skipTest("shipped rootfs not present")
        nm = shutil.which("nm")
        if not nm:
            self.skipTest("no nm")
        run = subprocess.run([nm, "-D", str(self.QT_CORE)],
                             capture_output=True, text=True, timeout=120)
        if run.returncode != 0:
            self.skipTest("nm cannot read the ARM ELF here")
        symbols = run.stdout
        self.assertIn(
            "_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvE"
            "PFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject", symbols)
        self.assertNotIn(
            "_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvE"
            "PFS3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject", symbols)


class HmiStartAfwInitContractTest(unittest.TestCase):
    """hmi-start.sh must hand over an explicit 1 (enable) or 0 (disable)."""

    def setUp(self):
        self.text = HMI_START.read_text()

    def test_enabled_and_disabled_are_explicit(self):
        self.assertRegex(
            self.text,
            r"nac_afw_init_env=1\n"
            r"    if \[ \"\$\{NAC_RT_AFW_NATIVE:-0\}\" != \"1\" \]; then\n"
            r"        nac_afw_init_env=0\n")

    def test_marker_reports_the_handed_over_value(self):
        marker = 'echo "NAC_RT_AFW_INIT_ENV=$nac_afw_init_env"'
        self.assertIn(marker, self.text)
        self.assertLess(self.text.index(marker),
                        self.text.index('env NAC_AFW_INIT="$nac_afw_init_env"'))

    def test_contract_is_documented_next_to_the_handoff(self):
        block = self.text[self.text.index("Opt-in contract"):]
        block = block[:block.index("NAC_RT_AFW_INIT_ENV=")]
        self.assertIn("default", block)
        self.assertIn("8-extension", block)


if __name__ == "__main__":
    unittest.main()
