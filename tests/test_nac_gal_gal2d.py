#!/usr/bin/env python3
"""Offline contract tests for the OPTIONAL host-side 2D offload ("nac-gal2d").

Two layers, both offline (no QEMU, no guest, no firmware byte touched):

1. Behaviour: compile ``tests/test_nac_gal_gal2d.c`` natively and run it.  The
   harness *is* the device — it maps a 4 KiB page PROT_NONE and emulates the
   register file from SIGSEGV/SIGTRAP — so the library's real offload code
   path (env-provided window, MAGIC probe, register writes, CMD-last,
   STATUS/PIXELS readback) is exercised, and the resulting framebuffer is
   compared byte-for-byte against the same composite run with the window
   absent (the software loop).  Covered: opaque 1:1 copy, straight
   source-over, premultiplied (never offloaded), wrong MAGIC, and a device
   that refuses the rectangle (ERR_BOUNDS → automatic fallback).

2. Cross-consistency: the register map, MAGIC, command numbers and blend
   arithmetic in the guest library must be the ones the QEMU device in
   ``tools/patches/qemu-11.1.4-nac-gal2d.patch`` implements — a silent drift
   between the two would turn every offload into a rejected command (or, far
   worse, paint the wrong pixels).  The patch must also map the device into a
   hole of the stock i.MX6 memory map (AIPS-1, 0x02044000..0x0207bfff: above
   the VPU block at 0x02040000 and below the AIPS-1 config port at
   0x0207c000), so no stock i.MX6 peripheral is shadowed.

VERSION 2 (the second half of the same lane) adds R_FLAGS /
GAL2D_FLAG_SRC_GVA so a wl_shm client surface — whose 4 KiB pages are not
physically contiguous, i.e. it has no bus address at all — is offloaded
through its LOGICAL address, translated page by page against the vCPU page
tables.  The library fault-touches one byte per source page first.  FLAGS == 0
is the VERSION 1 ABI unchanged.

Honesty: vehicle_tested=false · installable=false ·
installability_verified=false.  Runtime (QEMU) verification of the device is
the lane lead's step; this file only pins the offline contracts.
"""

import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUEST = ROOT / "emulator-rt" / "guest-src" / "nac_gal_soft2d.c"
HARNESS = ROOT / "tests" / "test_nac_gal_gal2d.c"
PATCH = ROOT / "tools" / "patches" / "qemu-11.1.4-nac-gal2d.patch"
BUILD = ROOT / "tools" / "build_qemu_native.sh"

# The i.MX6 AIPS-1 aperture and the two neighbours that bound the hole.
AIPS1_LO = 0x02000000
AIPS1_HI = 0x02200000
VPU_END = 0x02040000 + 0x4000        # FSL_IMX6_VPU_ADDR + 64 KiB block
AIPS1_CFG = 0x0207C000              # FSL_IMX6_AIPS1_CFG_ADDR

PATCH_NAME = PATCH.name


def defines(text, prefix):
    """#define <prefix><NAME> <value>  ->  {NAME: int} (hex/dec aware)."""
    out = {}
    for name, value in re.findall(
            r"^#define\s+" + re.escape(prefix) +
            r"(\w+)\s+(0x[0-9a-fA-F]+|[0-9]+)[uUlL]*\b", text, re.M):
        out[name] = int(value, 0)
    return out


class GuestHardness(unittest.TestCase):
    def test_harness_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "test_nac_gal_gal2d"
            r = subprocess.run(["cc", "-O1", "-DNAC_GAL2D_HOST_TEST",
                                "-o", str(exe), str(HARNESS)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            quiet_env = {k: v for k, v in os.environ.items()
                         if k not in ("NAC_GAL2D_STATS", "NAC_GAL2D_LAYER_TRACE")}
            run = subprocess.run([str(exe)], capture_output=True, text=True,
                                 env=quiet_env)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertIn("0 failures", run.stdout)
            # every case must have run, and the offload must have been
            # exercised at least once (otherwise the test proves nothing)
            for case in ("ok copy", "ok alpha", "ok alpha-a8-to-x8",
                         "ok premultiplied", "ok premultiplied-a8-to-x8",
                         "ok bad-magic", "ok refused", "ok xrgb-zero-padding",
                         "ok panned-damage", "ok mmio-cache", "ok overlap",
                         "ok scale", "ok xrgb-to-argb-fb", "ok stats",
                         "ok stock-layer-alpha"):
                self.assertIn(case, run.stdout)
            self.assertIn("1 device command(s)", run.stdout)
            self.assertIn("0 device command(s)", run.stdout)
            self.assertIn("ok mmio-cache: repeat command wrote 1 MMIO",
                          run.stdout)
            self.assertNotIn("NAC_GAL2D_BLIT", run.stderr)
            self.assertNotIn("NAC_GAL2D_STATS", run.stderr)
            self.assertNotIn("NAC_GAL2D_FORMAT", run.stderr)
            self.assertNotIn("NAC_GAL2D_LAYER_ALPHA", run.stderr)
            self.assertNotIn("NAC_GAL2D_LAYER ", run.stderr)
            witnessed = subprocess.run(
                [str(exe)], capture_output=True, text=True, check=True,
                env={**quiet_env, "NAC_GAL2D_WITNESS": "1"},
            )
            self.assertEqual(witnessed.stderr.count("NAC_GAL2D_BLIT status=ok\n"), 1)
            stats_env = {k: v for k, v in os.environ.items()
                         if k not in ("NAC_GAL2D_STATS", "NAC_GAL2D_LAYER_TRACE")}
            silent = subprocess.run(
                [str(exe)], capture_output=True, text=True, check=True,
                env=stats_env,
            )
            self.assertNotIn("NAC_GAL2D_STATS", silent.stderr)
            stats_env["NAC_GAL2D_STATS"] = "1"
            stats = subprocess.run(
                [str(exe)], capture_output=True, text=True, check=True,
                env=stats_env,
            )
            self.assertIn("NAC_GAL2D_STATS hit=", stats.stderr)
            self.assertIn("premult=", stats.stderr)
            self.assertIn("format-conv=", stats.stderr)
            self.assertIn("scale=", stats.stderr)
            self.assertIn("overlap=", stats.stderr)
            self.assertIn("gva-miss=", stats.stderr)
            self.assertIn("status-err=", stats.stderr)
            self.assertIn("mmio-cache-skip=", stats.stderr)
            self.assertIn("NAC_GAL2D_FORMAT path=composite src=211 dst=212 ",
                          stats.stderr)
            self.assertIn("NAC_GAL2D_FORMAT path=copy-pixels src=212 dst=211 ",
                          stats.stderr)
            self.assertIn("NAC_GAL2D_LAYER_ALPHA opacity=0 premultiplied=0\n",
                          stats.stderr)
            self.assertIn("NAC_GAL2D_LAYER_ALPHA opacity=128 premultiplied=1\n",
                          stats.stderr)


class DeviceContract(unittest.TestCase):
    def setUp(self):
        if not PATCH.exists():
            self.fail("missing %s: the guest library's offload path has no "
                      "device to talk to" % PATCH_NAME)
        self.patch = PATCH.read_text()
        self.guest = GUEST.read_text()
        self.added = [ln[1:] for ln in self.patch.splitlines()
                      if ln.startswith("+") and not ln.startswith("+++")]

    def test_patch_is_applied_by_the_build(self):
        script = BUILD.read_text()
        self.assertIn('patches/' + PATCH_NAME, script,
                      "%s is not applied by tools/build_qemu_native.sh" % PATCH_NAME)

    def test_patch_adds_a_device_and_maps_it(self):
        files = set(re.findall(r"^diff --git a/(\S+) b/", self.patch, re.M))
        self.assertEqual(files, {
            "hw/arm/Kconfig", "hw/arm/fsl-imx6.c", "hw/misc/Kconfig",
            "hw/misc/meson.build", "hw/misc/nac-gal2d.c",
            "include/hw/misc/nac_gal2d.h"})
        self.assertIn('TYPE_NAC_GAL2D "nac-gal2d"', self.patch)
        self.assertIn("CONFIG_NAC_GAL2D", self.patch)
        self.assertIn("select NAC_GAL2D", self.patch)
        # the SoC must instantiate it, or the window would be unmapped
        self.assertIn("sysbus_create_simple(TYPE_NAC_GAL2D, NAC_GAL2D_ADDR, NULL);",
                      self.patch)

    def test_window_is_in_a_hole_of_the_imx6_map(self):
        m = re.search(r"^\+#define NAC_GAL2D_ADDR (0x[0-9a-fA-F]+)$",
                      self.patch, re.M)
        self.assertIsNotNone(m, "the patch does not pin the MMIO address")
        addr = int(m.group(1), 16)
        size_m = re.search(r"^\+#define NAC_GAL2D_SIZE (0x[0-9a-fA-F]+)$",
                           self.patch, re.M)
        self.assertIsNotNone(size_m)
        size = int(size_m.group(1), 16)
        # page aligned, one 4 KiB page, inside the AIPS-1 peripheral aperture
        self.assertEqual(size, 0x1000)
        self.assertEqual(addr & 0xFFF, 0)
        self.assertGreaterEqual(addr, AIPS1_LO)
        self.assertLessEqual(addr + size, AIPS1_HI)
        # ... and inside the reserved hole between the VPU block and the
        # AIPS-1 configuration port, so no stock i.MX6 peripheral is shadowed
        self.assertGreater(addr, VPU_END,
                           "the window overlaps the VPU block")
        self.assertLess(addr + size, AIPS1_CFG,
                        "the window overlaps the AIPS-1 config port")

    def test_register_map_matches_the_guest_library(self):
        dev = defines("\n".join(self.added), "R_")
        guest = defines(self.guest, "GAL2D_R_")
        self.assertTrue(dev and guest)
        mapping = {
            "MAGIC": "MAGIC", "VERSION": "VERSION", "CMD": "CMD",
            "STATUS": "STATUS", "PIXELS": "PIXELS", "WIDTH": "WIDTH",
            "HEIGHT": "HEIGHT", "DST_ADDR": "DST_ADDR",
            "DST_STRIDE": "DST_STRIDE", "SRC_ADDR": "SRC_ADDR",
            "SRC_STRIDE": "SRC_STRIDE", "FILL_COLOR": "FILL_COLOR",
            "SRC_ALPHA": "SRC_ALPHA", "BPP": "BPP",
        }
        for dev_name, guest_name in mapping.items():
            self.assertIn(dev_name, dev, "device register %s missing" % dev_name)
            self.assertIn(guest_name, guest,
                          "guest library register %s missing" % guest_name)
            self.assertEqual(dev[dev_name], guest[guest_name],
                             "register %s is at 0x%x in the device but 0x%x in "
                             "the guest library" % (dev_name, dev[dev_name],
                                                    guest[guest_name]))

    def test_v2_flags_register_matches_the_guest_library(self):
        """VERSION 2 adds R_FLAGS; both sides must agree on offset and bits."""
        dev = defines("\n".join(self.added), "R_")
        guest = defines(self.guest, "GAL2D_R_")
        self.assertIn("FLAGS", dev, "the device has no R_FLAGS register")
        self.assertIn("FLAGS", guest, "the guest library has no GAL2D_R_FLAGS")
        self.assertEqual(dev["FLAGS"], guest["FLAGS"],
                         "R_FLAGS is at 0x%x in the device but 0x%x in the "
                         "library" % (dev["FLAGS"], guest["FLAGS"]))
        self.assertEqual(dev["FLAGS"], 0x38, "R_FLAGS must extend the v1 file")
        # the flag bit is the ABI: SRC_ADDR means "virtual" when it is set
        dev_flags = defines("\n".join(self.added), "GAL2D_FLAG_")
        guest_flags = defines(self.guest, "GAL2D_FLAG_")
        self.assertIn("SRC_GVA", dev_flags)
        self.assertEqual(dev_flags["SRC_GVA"], guest_flags["SRC_GVA"],
                         "GAL2D_FLAG_SRC_GVA differs between device and guest")
        self.assertEqual(dev_flags["SRC_GVA"], 1)
        # VERSION 2 introduced SRC_GVA; the device now answers VERSION 3
        # (still >= 2, so the GVA contract is preserved) and the library
        # gates the VERSION 3 extended blend/scale commands on it.
        dev_version = defines("\n".join(self.added), "NAC_GAL2D_")["VERSION"]
        self.assertEqual(dev_version, 3)
        self.assertEqual(defines(self.guest, "GAL2D_")["VERSION_GVA"], 2)
        self.assertEqual(defines(self.guest, "GAL2D_")["VERSION_EXT"],
                         dev_version,
                         "the library advertises the same extended ABI "
                         "version as the device")
        self.assertIn("g_gal2d_version < GAL2D_VERSION_EXT", self.guest)
        self.assertIn("g_gal2d_ext = 0", self.guest,
                      "a refused extended command must gate later blits "
                      "back to software on older devices")
        dev_flags3 = defines("\n".join(self.added), "GAL2D_FLAG_")
        guest_flags3 = defines(self.guest, "GAL2D_FLAG_")
        for flag in ("SCALED",):
            self.assertEqual(dev_flags3[flag], guest_flags3[flag])
        for flag in ("ALPHA_SRC_OPAQUE", "ALPHA_KEEP_TOP"):
            self.assertEqual(defines("\n".join(self.added), "GAL2D_")[flag],
                             defines(self.guest, "GAL2D_")[flag])

    def test_v1_abi_stays_backwards_compatible(self):
        """FLAGS == 0 must reproduce the v1 semantics exactly."""
        self.assertIn("GAL2D_FLAG_MASK    GAL2D_FLAG_SRC_GVA", self.patch)
        self.assertIn("if (flags & ~GAL2D_FLAG_MASK)", self.patch)
        self.assertIn("bool src_gva = (flags & GAL2D_FLAG_SRC_GVA) != 0;",
                      self.patch)
        # the v1 physical path is untouched: the device still maps the source
        # with address_space_map when the flag is clear
        self.assertIn("sbase = nac_gal2d_map(src, sspan, false);", self.patch)

    def test_device_translates_gva_source_pages(self):
        """SRC_GVA: per-4 KiB translation through the vCPU page tables."""
        self.assertIn("nac_gal2d_gva_read", self.patch)
        self.assertIn("nac_gal2d_gva_check", self.patch)
        # a vCPU-based translation, bounded to one 4 KiB page per access
        self.assertIn("cpu_memory_rw_debug(current_cpu", self.patch)
        self.assertIn("#define NAC_GAL2D_GVA_PAGE 0x1000u", self.patch)
        self.assertIn('#include "hw/core/cpu.h"', self.patch)
        # every source page is validated BEFORE the destination is mapped for
        # writing, so a refused command cannot paint half a rectangle
        check = self.patch.index("nac_gal2d_gva_check(src, sspan)")
        write = self.patch.index("dbase = nac_gal2d_map(dst, dspan, true);")
        self.assertLess(check, write,
                        "the GVA source must be validated before the "
                        "destination is written")
        self.assertIn("return ST_EBOUNDS;", self.patch)

    def test_guest_library_offloads_wl_shm_sources(self):
        """phys_size != 0 (wl_shm client buffer) must not stay in TCG."""
        guest = self.guest
        # the v1 rule that rejected every wl_shm surface is gone ...
        self.assertNotIn("if (!src->physical || src->phys_size) return 0;", guest)
        # ... replaced by a source-side decision that uses the logical address
        self.assertIn("src_gva = 1;", guest)
        self.assertIn("(gal_uintptr)src->logical", guest)
        self.assertIn("g_gal2d_version < GAL2D_VERSION_GVA", guest)
        # the destination still has to be real bus memory
        self.assertIn("if (!dst->physical || dst->phys_size)", guest)
        # demand-paged PTEs are faulted in one byte per 4 KiB source page
        self.assertIn("gal2d_touch_pages", guest)
        self.assertIn("#define GAL2D_PAGE_BYTES     4096u", guest)
        self.assertLess(guest.index("gal2d_touch_pages((const unsigned char"),
                        guest.index("g_gal2d[GAL2D_R_CMD / 4]"),
                        "the pages must be touched before CMD is written")
        # the flag is only written when the window answered VERSION >= 2
        self.assertIn("g_gal2d[GAL2D_R_FLAGS / 4]", guest)
        self.assertIn("g_gal2d_version >= GAL2D_VERSION_GVA", guest)

    def test_command_numbers_match(self):
        dev = defines("\n".join(self.added), "CMD_")
        guest = defines(self.guest, "GAL2D_CMD_")
        for name in ("FILL", "BLIT_COPY", "BLIT_BLEND",
                     "BLIT_BLEND_OPACITY", "BLIT_BLEND_PREMULT"):
            self.assertIn(name, dev)
            self.assertIn(name, guest)
            self.assertEqual(dev[name], guest[name],
                             "command %s differs: device 0x%x, guest 0x%x"
                             % (name, dev[name], guest[name]))
        self.assertEqual(defines("\n".join(self.added), "NAC_GAL2D_")["MAGIC"],
                         defines(self.guest, "GAL2D_")["MAGIC"],
                         "the MAGIC the device answers must be the one the "
                         "library probes for")

    def test_blend_arithmetic_is_the_same_on_both_sides(self):
        # straight source-over: (s*a + d*(255-a))/255, alpha 255 written back,
        # a == 0 leaves the destination, a >= 255 copies the source
        for text in ("\n".join(self.added), self.guest):
            flat = " ".join(text.split())
            self.assertIn("/ 255", flat)
            self.assertIn("255 - ", flat)

    def test_device_validates_before_writing(self):
        # The guest library falls back by re-running the software loop after a
        # refused command, so a partially painted rectangle would be blended
        # twice.  The device must therefore map (validate) the whole span
        # before it touches a byte.
        text = self.patch
        self.assertIn("nac_gal2d_span", text)
        self.assertIn("address_space_map", text)
        self.assertIn("MEMTXATTRS_UNSPECIFIED", text)
        # both surfaces are mapped up front, and the status carries the reason
        self.assertIn("ST_EBOUNDS", text)
        self.assertIn("ST_EPARAM", text)

    def test_device_requires_direct_writable_ram_span(self):
        # Sol 6.2 hardening: address_space_map() can return a bounce buffer for
        # non-RAM addresses (MMIO, ROM, unassigned space), which would silently
        # drop writes on unmap or touch unintended regions.  nac_gal2d_map()
        # must require a full direct RAM span (mapped == len, backed by RAM,
        # not ROM when writing), unmap with access_len=0 on reject, and let
        # callers return ST_EBOUNDS (GAL2D_ERR_BOUNDS) for software fallback.
        added = "\n".join(self.added)
        m = re.search(
            r"static void \*nac_gal2d_map\(hwaddr addr, hwaddr len, bool write\)\n\{(.*?)\n\}",
            added, re.S)
        self.assertIsNotNone(m, "nac_gal2d_map() missing from patch")
        body = m.group(1)
        self.assertIn("memory_region_from_host(host, &ram_addr)", body)
        self.assertIn("mapped != len", body)
        self.assertIn("memory_region_is_ram(mr)", body)
        self.assertIn("memory_region_is_rom(mr)", body)
        self.assertIn(
            "address_space_unmap(&address_space_memory, host, mapped, write, 0);",
            body)
        # ST_EBOUNDS (2) is non-zero != GAL2D_STATUS_OK, triggering fallback.
        dev_st = defines(added, "ST_")
        guest_st = defines(self.guest, "GAL2D_STATUS_")
        self.assertEqual(dev_st["EBOUNDS"], 2)
        self.assertNotEqual(dev_st["EBOUNDS"], guest_st["OK"])

    def test_device_has_vmstate(self):
        self.assertIn("VMSTATE_UINT32_ARRAY(regs, NacGal2DState", self.patch)
        self.assertIn("dc->vmsd = &vmstate_nac_gal2d;", self.patch)

    def test_guest_library_gained_no_device_imports(self):
        # the ABI contract (tests/test_nac_gal_soft2d.py) forbids
        # open/ioctl/mmap/close: the offload only reads an address from the
        # environment and dereferences it
        self.assertIn('getenv("NAC_GAL2D_MMIO")', self.guest)
        self.assertIn('getenv("NAC_GAL2D_STATS")', self.guest)
        self.assertIn('getenv("NAC_GAL2D_LAYER_TRACE")', self.guest)
        self.assertIn("spans_overlap", self.guest)
        for forbidden in ("open(", "ioctl(", "mmap(", "munmap(", "close("):
            self.assertNotIn(forbidden, self.guest,
                             "the shim must not gain %s: it would break the "
                             "documented 'never touches a device' ABI" % forbidden)


if __name__ == "__main__":
    unittest.main(verbosity=2)
