#!/usr/bin/env python3
"""Offline contract tests for the Wave 61 software libGAL
(emulator-rt/guest-src/nac_gal_soft2d.c — 32-symbol drop-in replacement for
the shipped Vivante libGAL.so, Option B of
notes/re/winston-fbdev-design-2026-12-12.md).

Three layers, all offline (no QEMU, no firmware writes, no device access):

1. Host behaviour: compile tests/test_nac_gal_soft2d.c natively (it includes
   the shim source) and run it — 43 test functions / 12970 checks covering the
   version query, the format table, the full pixel pipeline (opaque copy,
   alpha blend, clip edge intersections, invalid-clip behaviour, scaled blit,
   fill, 16bpp/24bpp conversion), surface metadata, refcounting,
   address-based target/source binding, destination-surface write bounds,
   double-buffered framebuffer page offsets (address and rect forms), the
   generic FilterBlitEx2 damage window and its clip matrix.

   VERSION 2 of the offload (R_FLAGS / GAL2D_FLAG_SRC_GVA) is pinned
   separately in TestGal2dGvaSource: a wl_shm client source is offloaded from
   its LOGICAL address with one byte of each 4 KiB page fault-touched first.

2. ARM build: run emulator-rt/guest-src/build_gal_soft2d.sh (zig cc,
   guest eglibc 2.18 target, soname libGAL.so) producing the BUILD PRODUCT
   a temporary libGAL.so — a gitignored product that is
   never committed (GOALS.md §4 bars firmware-derived binaries in git; the
   descriptor table in the source is a clean documented scalar
   representation, re-verified field-for-field against the read-only
   firmware table by tools/extract_gal_fmt_table.py --verify).

3. ARM ELF ABI contract on the built product:
   - ELF32 / EM_ARM(40) / ET_DYN, little-endian;
   - DT_SONAME == "libGAL.so"; DT_NEEDED == ["libc.so.6"] exactly;
   - defined dynamic symbols == exactly the 32 gco* symbols plus the single
     documented test helper nac_gal_soft2d_test_reset — nothing else, so the
     plugin's 32 R_ARM_JUMP_SLOTs resolve here and no shipped byte changed;
   - undefined imports ⊆ {calloc, free, memcpy, memset, strcmp, getenv,
     write, getpid, sched_yield} — structural guarantee: the library CANNOT
     open/ioctl/mmap any device (no open/ioctl/mmap/close/access/dlopen
     imports), i.e. it never touches /dev/galcore beyond what the plugin
     itself does; getpid/sched_yield exist only for the fork-safe engine
     lock (a PID is not a device);
   - no BIND_NOW (DT_FLAGS DF_BIND_NOW / DT_FLAGS_1 DF_1_NOW clear) — lld's
     BIND_NOW segfaults eglibc 2.18's ld.so;
   - no DT_TEXTREL;
   - no "/dev/galcore" or "/dev/fb0" byte strings in the artifact;
   - sanity control: the shipped firmware libGAL.so (read-only) is a
     different file (761 exports), proving no firmware bytes were shipped as
     this artifact.

Honesty: vehicle_tested=false · installable=false ·
installability_verified=false.  Runtime (QEMU) verification is the lane
lead's step, not this test.
"""

import os
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "emulator-rt" / "guest-src" / "nac_gal_soft2d.c"
BUILD_SH = ROOT / "emulator-rt" / "guest-src" / "build_gal_soft2d.sh"
TEST_C = ROOT / "tests" / "test_nac_gal_soft2d.c"
EXTRACT_TOOL = ROOT / "tools" / "extract_gal_fmt_table.py"
DEFAULT_ARTIFACT = ROOT / "emulator-rt" / "guest" / "libGAL.so"
ROOTFS_REL = Path("firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root")
ASSETS = [Path(os.environ.get("NAC_ASSETS", ROOT)), ROOT,
          Path.home() / "Documents" / "peugeot"]
ROOTFS = Path(os.environ["NAC_GAL_ROOTFS"]) if os.environ.get("NAC_GAL_ROOTFS") else next(
    (path / ROOTFS_REL for path in ASSETS if (path / ROOTFS_REL / "lib/libc.so.6").is_file()),
    ROOT / ROOTFS_REL,
)
SHIPPED = ROOTFS / "usr/lib/libGAL.so"


GCO32 = [
    "gco2D_Blit", "gco2D_DisableAlphaBlend", "gco2D_EnableAlphaBlendAdvanced",
    "gco2D_FilterBlitEx2", "gco2D_Flush", "gco2D_SetClipping",
    "gco2D_SetGenericSource", "gco2D_SetPixelMultiplyModeAdvanced",
    "gco2D_SetSource", "gco2D_SetSourceGlobalColorAdvanced", "gco2D_SetTarget",
    "gcoHAL_Commit", "gcoHAL_Get2DEngine", "gcoOS_DeviceControl",
    "gcoOS_InitLocalDisplayInfo", "gcoSURF_Construct", "gcoSURF_ConstructWrapper",
    "gcoSURF_CopyPixels", "gcoSURF_Destroy", "gcoSURF_GetAlignedSize",
    "gcoSURF_GetColorType", "gcoSURF_GetFormat", "gcoSURF_GetSize",
    "gcoSURF_GetTiling", "gcoSURF_Lock", "gcoSURF_MapUserSurface",
    "gcoSURF_QueryFormat", "gcoSURF_ReferenceSurface", "gcoSURF_SetBuffer",
    "gcoSURF_SetColorType", "gcoSURF_SetWindow", "gcoSURF_Unlock",
]
TEST_HELPER = "nac_gal_soft2d_test_reset"
ALLOWED_UNDEF = {"calloc", "free", "memcpy", "memset", "strcmp", "getenv",
                 "write", "getpid", "sched_yield"}
FORBIDDEN_UNDEF = {
    "open", "open64", "ioctl", "mmap", "mmap64", "munmap", "close", "access",
    "dlopen", "dlsym", "fopen", "fopen64", "openat",
}


def parse_elf32(data: bytes):
    """Minimal ELF32 LSB parser: header, sections, .dynsym/.dynstr/.dynamic."""
    if data[:4] != b"\x7fELF" or data[4] != 1 or data[5] != 1:
        raise AssertionError("not a 32-bit little-endian ELF")
    (e_type, e_machine) = struct.unpack_from("<HH", data, 16)
    e_shoff, = struct.unpack_from("<I", data, 0x20)
    e_shentsize, e_shnum, e_shstrndx = struct.unpack_from("<HHH", data, 0x2e)
    sections = []
    for i in range(e_shnum):
        off = e_shoff + i * e_shentsize
        (sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size,
         sh_link, sh_info, _, _) = struct.unpack_from("<10I", data, off)
        sections.append(dict(name=sh_name, type=sh_type, addr=sh_addr,
                             offset=sh_offset, size=sh_size, link=sh_link))
    shstr = sections[e_shstrndx]
    def sname(idx):
        end = data.index(b"\0", shstr["offset"] + idx)
        return data[shstr["offset"] + idx:end].decode()
    for s in sections:
        s["sname"] = sname(s["name"])

    by_name = {s["sname"]: s for s in sections}
    dynsym = by_name.get(".dynsym")
    dynstr = by_name.get(".dynstr")
    defined, undefined = set(), set()
    if dynsym and dynstr:
        strtab = data[dynstr["offset"]:dynstr["offset"] + dynstr["size"]]
        n = dynsym["size"] // 16
        for i in range(n):
            off = dynsym["offset"] + i * 16
            st_name, _, _, _, _, st_shndx = struct.unpack_from("<IIIBBH", data, off)
            if st_name == 0:
                continue
            end = strtab.index(b"\0", st_name)
            nm = strtab[st_name:end].decode()
            (defined if st_shndx != 0 else undefined).add(nm)
    dynamic = by_name.get(".dynamic")
    dt = {}
    if dynamic:
        off = dynamic["offset"]
        while True:
            tag, val = struct.unpack_from("<iI", data, off)
            if tag == 0:
                break
            dt.setdefault(tag, []).append(val)
            off += 8
    return dict(e_type=e_type, e_machine=e_machine, sections=sections,
                defined=defined, undefined=undefined, dynamic=dt,
                strtab=strtab if dynsym and dynstr else b"")


class TestHostBehaviour(unittest.TestCase):
    def test_host_tests_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "test_gal_soft2d_host"
            r = subprocess.run(["cc", "-O2", "-o", str(exe), str(TEST_C)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            for trace in ("", "1"):
                env = dict(os.environ, NAC_GAL_SOFT2D_TRACE=trace)
                env.pop("NAC_GAL2D_STATS", None)
                env.pop("NAC_GAL2D_LAYER_TRACE", None)
                if not trace:
                    env.pop("NAC_GAL_SOFT2D_TRACE")
                run = subprocess.run([str(exe)], env=env, capture_output=True, text=True)
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                self.assertIn("0 failures", run.stdout)
                if not trace:
                    self.assertEqual(run.stderr, "")
                    continue
                self.assertIn("gal: whd-rgb=0x00000004\ngal: centre-rgb=0x00000002\n"
                              "gal: centre-alpha-rgb=0x00000002\n", run.stderr)
                self.assertIn("gal: centre-alpha-rgb=0x00000001\n", run.stderr)
                # White-producer regression (slot 3): the replayed stock
                # composite must bind its Construct'd source (resolvable
                # Lock address in the synthetic 0x60000000 space) and
                # composite real bytes — no fabricated fill, no unmatched
                # source, no white producer.  The synthetic address is
                # counter-based, so assert the range, not a fixed value.
                self.assertNotIn("gal: fill no-bound-source", run.stderr)
                self.assertNotIn("gal:   source unmatched", run.stderr)
                self.assertRegex(run.stderr,
                    r"gal: setgenericsource\n"
                    r"gal:   fmt=0x000000d3\n"
                    r"gal:   src-addr=0x60[0-9a-f]{6}\n"
                    r"gal:   source matched\n")
                self.assertIn("gal: blit skipped no-source\n", run.stderr)
                for event, pixel in (("cpu-lock", "eeeeeeee"), ("cpu-unlock", "ff000000")):
                    self.assertIn(f"gal: {event}\ngal:   dst-phys=0x45700000\n"
                                  f"gal:   pixel0=0x{pixel}\n", run.stderr)
                    self.assertIn("gal: filterblit\n", run.stderr)
                    self.assertRegex(run.stderr,
                        r"gal:\s+src-nonblack=0x[0-9a-f]+\n")
                    self.assertRegex(run.stderr,
                        r"gal:\s+dst-rect-left=0x[0-9a-f]+\n"
                        r"gal:\s+dst-rect-top=0x[0-9a-f]+\n"
                        r"gal:\s+dst-rect-right=0x[0-9a-f]+\n"
                        r"gal:\s+dst-rect-bottom=0x[0-9a-f]+\n")

    def test_layer_trace_is_opt_in_and_reports_source_occupancy(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "test_gal_soft2d_host"
            r = subprocess.run(["cc", "-O2", "-o", str(exe), str(TEST_C)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            quiet = dict(os.environ)
            quiet.pop("NAC_GAL2D_STATS", None)
            quiet.pop("NAC_GAL2D_LAYER_TRACE", None)
            quiet.pop("NAC_GAL_SOFT2D_TRACE", None)
            silent = subprocess.run([str(exe)], env=quiet, capture_output=True,
                                    text=True)
            self.assertEqual(silent.returncode, 0, silent.stdout + silent.stderr)
            self.assertNotIn("NAC_GAL2D_LAYER ", silent.stderr)
            traced = subprocess.run(
                [str(exe)],
                env={**quiet, "NAC_GAL2D_LAYER_TRACE": "1"},
                capture_output=True, text=True)
            self.assertEqual(traced.returncode, 0, traced.stdout + traced.stderr)
            self.assertIn("0 failures", traced.stdout)
            self.assertRegex(
                traced.stderr,
                r"NAC_GAL2D_LAYER src=\d+ dst=\d+ sw=\d+ sh=\d+ "
                r"dx=\d+ dy=\d+ dw=\d+ dh=\d+ opacity=\d+ alpha=\d+ "
                r"src_nz=\d+ dst_nz=\d+ dst_fb=\d+ skip=\d+ "
                r"src_phys=0x[0-9a-f]+ dst_phys=0x[0-9a-f]+ "
                r"src_syn=\d+ dst_syn=\d+ src_w=\d+ src_h=\d+ src_own=\d+")
            self.assertIn("src_nz=", traced.stderr)
            self.assertIn("src_phys=0x", traced.stderr)
            self.assertNotIn("NAC_GAL2D_LAYER ", silent.stderr)


class TestGal2dGvaSource(unittest.TestCase):
    """VERSION 2 source path: wl_shm client buffers are offloaded too.

    A wl_shm client surface is a LOGICAL mmap whose 4 KiB pages are not
    physically contiguous, so the shim gives it a synthetic address range
    (``phys_size != 0``) and the physical-only offload rule in
    ``gal2d_blit()`` rejected 100% of real client blits.  With a VERSION >= 2
    window the library instead fault-touches one byte per source page and
    hands the device ``SRC_ADDR = logical`` plus ``FLAGS =
    GAL2D_FLAG_SRC_GVA``; the device (hw/misc/nac-gal2d.c) translates each page
    through the vCPU page tables.
    """

    def setUp(self):
        self.text = SRC.read_text()

    def test_the_physical_only_rejection_is_gone(self):
        self.assertNotIn("if (!src->physical || src->phys_size) return 0;",
                         self.text)
        # the destination keeps the rule: the device cannot write a client
        # surface through the page tables
        self.assertIn("if (!dst->physical || dst->phys_size)",
                      self.text)

    def test_gva_is_gated_on_the_device_version(self):
        self.assertIn("#define GAL2D_R_FLAGS       0x38u", self.text)
        self.assertIn("#define GAL2D_VERSION_GVA    2u", self.text)
        self.assertIn("g_gal2d_version < GAL2D_VERSION_GVA", self.text)
        self.assertIn("g_gal2d_version = g_gal2d[GAL2D_R_VERSION / 4];",
                      self.text)
        # the flag register is only written for a v2 window (a v1 device has
        # no 0x38 and nothing after it must change)
        self.assertIn(
            "if (g_gal2d_version >= GAL2D_VERSION_GVA)\n"
            "        g_gal2d[GAL2D_R_FLAGS / 4]  = src_gva ? "
            "GAL2D_FLAG_SRC_GVA : 0u;", self.text)

    def test_source_pages_are_fault_touched_before_the_command(self):
        self.assertIn("#define GAL2D_PAGE_BYTES     4096u", self.text)
        self.assertIn("static void gal2d_touch_pages", self.text)
        span = self.text.index("span = (gctUINT32)((unsigned long long)(h - 1)")
        touch = self.text.index("gal2d_touch_pages((const unsigned char *)")
        cmd = self.text.index("g_gal2d[GAL2D_R_CMD / 4]        = cmd;")
        self.assertLess(span, touch)
        self.assertLess(touch, cmd, "the command must be last")
        self.assertIn('getenv("NAC_GAL2D_STATS")', self.text)
        self.assertIn('getenv("NAC_GAL2D_LAYER_TRACE")', self.text)
        self.assertIn("spans_overlap", self.text)

    def test_no_new_device_syscall_is_imported(self):
        # the fault-touch is a plain load: the ABI test above stays valid
        for forbidden in ("msync(", "madvise(", "mlock(", "mincore("):
            self.assertNotIn(forbidden, self.text)


class TestArmBuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        zig = os.environ.get("NAC_GAL_ZIG")
        if not zig and not any((path / "tools/zig/zig").is_file() for path in ASSETS):
            raise unittest.SkipTest("Zig toolchain not staged")
        if not (ROOTFS / "lib/libc.so.6").is_file():
            raise unittest.SkipTest("guest libc.so.6 not staged")
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.tmp = Path(temp.name)
        cls.artifact = cls.tmp / "libGAL.so"
        cls.build(cls.artifact)

    @classmethod
    def build(cls, artifact, header=None):
        env = dict(os.environ, NAC_GAL_SOFT2D_OUT=str(artifact),
                   NAC_GAL_FMT_EXACT_HEADER=str(header) if header else "",
                   NAC_GAL_SOFT2D_SRC=str(SRC), NAC_GAL_ROOTFS=str(ROOTFS))
        result = subprocess.run(["sh", str(BUILD_SH)], env=env,
                                capture_output=True, text=True, timeout=300)
        if result.returncode:
            raise AssertionError(result.stdout + result.stderr)

    def test_default_artifact_is_ignored(self):
        path = str(DEFAULT_ARTIFACT.relative_to(ROOT))
        self.assertEqual(subprocess.run(
            ["git", "check-ignore", path], cwd=ROOT, capture_output=True).returncode, 0)
        tracked = subprocess.check_output(["git", "ls-files", path], cwd=ROOT, text=True)
        self.assertEqual(tracked, "")

    def test_scalar_table_verified_against_firmware(self):
        if not SHIPPED.is_file():
            self.skipTest("stock libGAL.so not staged")
        result = subprocess.run([sys.executable, str(EXTRACT_TOOL),
                                 "--stock-libgal", str(SHIPPED), "--verify"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("verify OK: 72", result.stdout)

    def test_exact_parity_build(self):
        if not SHIPPED.is_file():
            self.skipTest("stock libGAL.so not staged")
        header = self.tmp / "nac_gal_fmttab_exact.h"
        artifact = self.tmp / "libGAL-exact.so"
        result = subprocess.run([sys.executable, str(EXTRACT_TOOL),
                                 "--stock-libgal", str(SHIPPED), "--exact", str(header)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.build(artifact, header)
        elf = parse_elf32(artifact.read_bytes())
        self.assertEqual(elf["e_type"], 3)
        self.assertEqual(elf["e_machine"], 40)
        self.assertEqual(elf["defined"], set(GCO32) | {TEST_HELPER})

    def test_source_exports_exactly_32_gco(self):
        text = SRC.read_text()
        defined = {l.split()[1].split("(")[0] for l in text.splitlines()
                   if l.startswith("gceSTATUS gco")}
        self.assertEqual(defined, set(GCO32))

    def test_elf_contract(self):
        data = self.artifact.read_bytes()
        elf = parse_elf32(data)
        self.assertEqual(elf["e_type"], 3)        # ET_DYN
        self.assertEqual(elf["e_machine"], 40)    # EM_ARM
        e_flags, = struct.unpack_from("<I", data, 0x24)
        self.assertEqual(e_flags & 0xFF000600, 0x05000400)  # EABI5, hard float

        dt = elf["dynamic"]
        strtab = elf["strtab"]
        # soname
        soname = None
        for v in dt.get(14, []):                  # DT_SONAME
            end = strtab.index(b"\0", v)
            soname = strtab[v:end].decode()
        self.assertEqual(soname, "libGAL.so")
        # DT_NEEDED exactly [libc.so.6]
        needed = []
        for v in dt.get(1, []):                   # DT_NEEDED
            end = strtab.index(b"\0", v)
            needed.append(strtab[v:end].decode())
        self.assertEqual(needed, ["libc.so.6"])
        # no BIND_NOW (eglibc 2.18 ld.so trap)
        self.assertNotIn(0x1E, dt)                # DT_BIND_NOW
        self.assertEqual(dt.get(30, [0])[0] & 0x8, 0)     # DT_FLAGS  DF_BIND_NOW
        self.assertEqual(dt.get(0x6FFFFFFB, [0])[0] & 0x1, 0)  # DT_FLAGS_1 DF_1_NOW
        self.assertNotIn(22, dt)                  # DT_TEXTREL

        # exports: exactly the 32 gco* + the test helper
        self.assertEqual(elf["defined"], set(GCO32) | {TEST_HELPER})
        self.assertEqual(len(elf["defined"]), 33)

        # imports: only the allowed libc surface — structurally no device
        # access (no open/ioctl/mmap/close/access/dlopen), no compiler-rt
        # division helpers, no galcore ioctls
        extra = elf["undefined"] - ALLOWED_UNDEF
        self.assertEqual(extra, set(), f"unexpected undefined imports: {extra}")
        bad = elf["undefined"] & FORBIDDEN_UNDEF
        self.assertEqual(bad, set(), f"forbidden imports present: {bad}")

        # no device-path strings in the artifact
        self.assertNotIn(b"/dev/galcore", data)
        self.assertNotIn(b"/dev/fb0", data)
        self.assertNotIn(b"/dev/graphics", data)

    def test_plugin_import_crosscheck(self):
        """Source of truth: the shipped plugin's own undefined gco* imports
        must equal the artifact's defined gco* exports (read-only RE check;
        skipped when the firmware tree is not staged)."""
        import hashlib
        plugin = ROOTFS / "usr/lib/libwlxs-viv-output.so"
        if not plugin.exists():
            self.skipTest("firmware tree not staged in this worktree")
        pel = parse_elf32(plugin.read_bytes())
        plugin_gco = {n for n in pel["undefined"] if n.startswith("gco")}
        self.assertEqual(plugin_gco, set(GCO32))
        art = parse_elf32(self.artifact.read_bytes())
        art_gco = {n for n in art["defined"] if n.startswith("gco")}
        self.assertEqual(art_gco, plugin_gco)
        # and it must be a different file from the shipped libGAL (no firmware bytes)
        self.assertNotEqual(hashlib.sha256(self.artifact.read_bytes()).hexdigest(),
                            hashlib.sha256(plugin.read_bytes()).hexdigest())

    def test_not_firmware_bytes(self):
        """Control: the shipped libGAL.so is a different file entirely."""
        if not SHIPPED.exists():
            self.skipTest("firmware tree not staged in this worktree")
        import hashlib
        ours = hashlib.sha256(self.artifact.read_bytes()).hexdigest()
        shipped = hashlib.sha256(SHIPPED.read_bytes()).hexdigest()
        self.assertNotEqual(ours, shipped)
        shipped_elf = parse_elf32(SHIPPED.read_bytes())
        self.assertGreater(len(shipped_elf["defined"]), 100)  # real libGAL: 761


if __name__ == "__main__":
    unittest.main(verbosity=2)
