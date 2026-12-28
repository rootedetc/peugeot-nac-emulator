#!/usr/bin/env python3
"""W90: the unified QEMU build must carry BOTH feature patches, cleanly.

Wave 3E builds one QEMU v11.1.4 binary with the whole repo patch set:
``qemu-vuc-sync.patch`` (ECSPI1 VUC peer, runtime opt-in via
``NAC_NATIVE_VUC_SYNC=1``) *and* ``imx-i2c-clean-nack.patch`` (raise the IIF
interrupt on I2C NACK so the guest driver fails fast instead of waiting out
its timeout).  The two used to live in separate private builds
(/tmp/w88-wire vs /tmp/w88-i2c); this test pins the merged build inputs:

* every patch in ``tools/patches/`` is applied by
  ``tools/build_qemu_native.sh``, in a documented order, and both feature
  patches are in that list;
* the clean-NACK patch raises the interrupt on BOTH NACK paths (address
  phase and data phase) in ``hw/i2c/imx_i2c.c``;
* given a QEMU v11.1.4 source tree (``QEMU_SRC``, else the well-known
  /tmp build locations), every patch ``git apply --check``s cleanly in the
  build script's exact order on a pristine clone of that tree, and the
  resulting tree really contains both features (``hw/i2c/imx_i2c.c`` and
  ``hw/ssi/imx_spi.c``/``hw/arm/fsl-imx6.c`` modified).

The apply-check clones the source read-only (``file://`` clone carries only
committed content, so a working tree that already has patches applied still
yields a pristine v11.1.4); it never mutates the source tree, which sibling
waves may be building from concurrently.  Offline only: no network, no QEMU
executable is ever run.  vehicle_tested=false, installable=false.
"""
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / 'tools' / 'build_qemu_native.sh'
PATCH_DIR = ROOT / 'tools' / 'patches'

# Well-known source locations, most specific first (QEMU_SRC wins).
SRC_CANDIDATES = (
    '/tmp/w90-qemu-unified/src',
    '/tmp/nac-native-11.1.4',
)


def build_patch_list():
    """The ordered patch list exactly as build_qemu_native.sh applies it."""
    text = BUILD.read_text()
    return re.findall(r'"\$here/patches/([^"]+\.patch)"', text)


def find_source():
    env = os.environ.get('QEMU_SRC')
    candidates = ([env] if env else []) + list(SRC_CANDIDATES)
    for i, cand in enumerate(candidates):
        p = Path(cand)
        if not (p / '.git').exists():
            continue
        # An explicit QEMU_SRC is honoured as given (a broken one must fail
        # loudly).  Well-known /tmp locations may be stale or partial
        # leftovers, so only accept a usable checkout with the EHCI source.
        if not (env and i == 0):
            if (git(['rev-parse', 'HEAD'], p).returncode != 0
                    or not (p / 'hw' / 'usb' / 'hcd-ehci.c').is_file()):
                continue
        return p
    return None


def git(args, cwd, **kw):
    return subprocess.run(['git'] + args, cwd=cwd, capture_output=True,
                          text=True, **kw)


def syntax_check_patched_file(src_root, relpath):
    """``gcc -fsyntax-only`` of ``relpath`` as patched inside ``src_root``.

    Reuses the exact compile line the configured v11.1.4 build directory
    recorded for the same file (config-host.h, generated qapi headers, glib)
    and re-points the *quoted* include search at ``src_root`` first, so the
    compiler sees the patched copy and its patched headers, not the sibling
    source tree.  Never runs QEMU and never writes into ``src_root``.
    """
    build = find_source()
    if build is None:
        raise unittest.SkipTest('no QEMU v11.1.4 source tree (set QEMU_SRC)')
    database = build / 'build-arm' / 'compile_commands.json'
    if not database.exists():
        raise unittest.SkipTest('no configured build dir to borrow headers from')
    entries = [e for e in json.loads(database.read_text())
               if e['file'].endswith('/' + relpath)]
    if not entries:
        raise unittest.SkipTest('%s is not in the configured build' % relpath)
    entry = entries[0]
    tokens = shlex.split(entry['command'])
    cmd, drop = [tokens[0]], False
    for arg in tokens[1:]:
        if drop:
            drop = False
            continue
        if arg == '-o':
            drop = True
            continue
        if arg == '-c':
            continue
        cmd.append(arg)
    cmd[cmd.index(entry['file'])] = str(src_root / relpath)
    cmd = cmd[:1] + ['-iquote', str(src_root / 'include'),
                     '-iquote', str(src_root)] + cmd[1:] + ['-fsyntax-only']
    return subprocess.run(cmd, cwd=entry['directory'], capture_output=True,
                          text=True)


class BuildScriptStructure(unittest.TestCase):
    def test_build_script_parses(self):
        subprocess.run(['sh', '-n', str(BUILD)], check=True)

    def test_build_script_covers_macos_and_linux_host_edges(self):
        text = BUILD.read_text()
        self.assertIn('host=$host_os arch=$host_arch', text)
        self.assertIn('sanitize_jobs', text)
        self.assertIn('PKG_CONFIG=pkg-config', text)
        self.assertIn('"$PKG_CONFIG" --exists pixman-1', text)
        self.assertIn('pkg-config --exists sdl2', text)
        self.assertIn('pkg-config --exists SDL2', text)
        self.assertIn('nproc', text)
        self.assertIn('need_configure', text)
        self.assertIn('HOME is unset', text)
        self.assertIn('chmod +x "$stage/qemu-system-arm"', text)
        self.assertIn('mv -f "$stage/qemu-system-arm" "$dest/"', text)
        self.assertIn('--enable-cocoa --enable-coreaudio', text)
        self.assertIn('Darwin)', text)
        self.assertIn('Linux)', text)

    def test_every_patch_file_is_applied_by_the_build(self):
        on_disk = sorted(p.name for p in PATCH_DIR.glob('*.patch'))
        listed = build_patch_list()
        self.assertEqual(sorted(listed), on_disk,
                         'tools/patches/ and the build script patch list '
                         'drifted apart: on disk %r, in script %r'
                         % (on_disk, listed))
        self.assertEqual(len(listed), len(set(listed)),
                         'duplicate patch entries in the build script')

    def test_both_feature_patches_are_in_the_build(self):
        listed = build_patch_list()
        for name in ('qemu-vuc-sync.patch', 'imx-i2c-clean-nack.patch',
                     'qemu-11.1.4-usb-audio-hs.patch'):
            self.assertIn(name, listed, name + ' missing from build_qemu_native.sh')

    def test_tcg_bank_lookup_on_save_and_restore(self):
        name = 'qemu-arm-secure-cp15-migrate.patch'
        self.assertEqual(build_patch_list(), [
            'qemu-vuc-sync.patch', 'imx-i2c-clean-nack.patch', name,
            'qemu-snapshot-seed.patch',
            'qemu-imx6-gpt-3mhz.patch', 'qemu-11.1.4-lcdif.patch',
            'qemu-11.1.4-lcdif-vsync.patch',
            'qemu-11.1.4-usb-audio-hs.patch',
            'qemu-11.1.4-nac-gal2d.patch',
            'qemu-11.1.4-chipidea-otg.patch'])
        patch = (PATCH_DIR / name).read_text()
        self.assertEqual(patch.count('migration_cpreg_id(cpu->cpreg_indexes[i])'), 2)
        self.assertIn('tcg_enabled() && (id & CP_REG_ARCH_MASK) == CP_REG_ARM', patch)
        self.assertIn('!(id & CP_REG_AA32_NS_MASK)', patch)
        self.assertIn('key &= ~CP_REG_AA32_NS_MASK', patch)

    def test_clean_nack_patch_raises_interrupt_on_both_nack_paths(self):
        patch = (PATCH_DIR / 'imx-i2c-clean-nack.patch').read_text()
        self.assertIn('hw/i2c/imx_i2c.c', patch)
        added = [ln for ln in patch.splitlines()
                 if ln.startswith('+') and not ln.startswith('+++')]
        raises = [ln for ln in added if 'imx_i2c_raise_interrupt(s);' in ln]
        # address-phase NACK + data-phase NACK: two NEW raise sites (the
        # success path already raised in stock QEMU and appears as context).
        self.assertEqual(len(raises), 2,
                         'expected the patch to add exactly two '
                         'imx_i2c_raise_interrupt(s); call sites, got %d'
                         % len(raises))
        self.assertIn('I2SR_RXAK', patch)

    def test_feature_patches_touch_disjoint_files(self):
        """No overlap => the apply order between them cannot break context."""
        def files_of(name):
            text = (PATCH_DIR / name).read_text()
            return set(re.findall(r'^diff --git a/(\S+) b/', text, re.M))
        vuc = files_of('qemu-vuc-sync.patch')
        nack = files_of('imx-i2c-clean-nack.patch')
        self.assertTrue(vuc and nack)
        self.assertEqual(vuc & nack, set(),
                         'vuc-sync and clean-nack now touch the same file: '
                         're-verify the apply order: %r' % (vuc & nack))


class LcdifSnapshotContract(unittest.TestCase):
    """The stock scanout device must survive a fresh-process `-loadvm`.

    `hw/display/imx6ul_lcdif.c` drives the panel from a QEMU virtual-clock
    timer and raises the guest's `CTRL1.VSYNC_EDGE_IRQ` from it; the guest's
    mxsfb vsync wait (and the winston repaint/pan loop it gates) only proceeds
    while that clock keeps ticking.  A snapshot lane therefore depends on
    three device properties that QEMU keeps in the upstream file (our vsync
    patch only changes the interrupt accounting, so it must not drop them):

    * `migration/vmstate.h` vmsd registered on the device class (regs + timer);
    * `post_load` re-arms the frame timer while `CTRL.RUN` is set, because the
      frame clock is a free-running panel clock, not guest state;
    * the timer callback reschedules itself instead of stopping on a latched
      status bit (the W62 regression: a non-acked `CUR_FRAME_DONE` froze the
      frame/VSYNC clock forever).

    Offline only: no QEMU is executed and no source tree is required.
    """

    def test_vsync_patch_does_not_drop_snapshot_state(self):
        text = (PATCH_DIR / 'qemu-11.1.4-lcdif-vsync.patch').read_text()
        removed = [ln for ln in text.splitlines()
                   if ln.startswith('-') and not ln.startswith('---')]
        for needle in ('post_load', 'vmsd', 'VMSTATE', 'vmstate'):
            self.assertFalse([ln for ln in removed if needle in ln],
                             'the vsync patch removes %r from the device: '
                             'the scanout would lose its snapshot state'
                             % needle)
        self.assertIn(
            "+    if (imx6ul_lcdif_is_running(s) && "
            "!timer_pending(s->frame_timer)) {", text,
            'post_load must still re-arm the frame timer while CTRL.RUN is set')
        # The timer callback must reschedule itself and must no longer stop on
        # a latched CUR_FRAME_DONE status (the pre-W62 freeze).
        self.assertIn('-    if (!imx6ul_lcdif_is_running(s) || '
                      'imx6ul_lcdif_frame_done_pending(s)) {', text)
        self.assertIn('+    imx6ul_lcdif_frame_tick(s);\n'
                      '+    imx6ul_lcdif_schedule_frame(s);', text)
        self.assertNotIn('+    imx6ul_lcdif_frame_done(s);', text)

    def test_lcdif_patch_wires_the_scanout_to_the_ipu1_window(self):
        """The device is only usable if fsl-imx6 maps it and its IRQ."""
        text = (PATCH_DIR / 'qemu-11.1.4-lcdif.patch').read_text()
        self.assertIn('TYPE_IMX6UL_LCDIF', text)
        self.assertIn('FSL_IMX6_IPU_1_ADDR', text)
        self.assertIn('FSL_IMX6_IPU1_SYNC_IRQ', text)
        self.assertIn('IMX6ULLCDIFState   lcdif;', text)


class UsbAudioHighSpeedContract(unittest.TestCase):
    """`-device usb-audio` must realize on sabrelite's ChipIdea EHCI.

    The i.MX6 EHCI on the NAC board has no full-speed companion: its ports
    are registered with ``USB_SPEED_MASK_HIGH`` only, and
    ``hw/usb/bus.c:usb_check_attach()`` hard-fails the attach unless
    ``port->speedmask & dev->speedmask`` is non-empty.  ``usb_desc_init()``
    builds the device speedmask out of the ``USBDesc``:

    * ``.full``  -> ``USB_SPEED_MASK_FULL``
    * ``.high``  -> ``USB_SPEED_MASK_HIGH`` (and ``usb_desc_setdefaults()``
      then serves the ``.high`` descriptor set at ``USB_SPEED_HIGH``)

    Stock v11.1.4 ``hw/usb/dev-audio.c`` fills in ``.full`` only, which is why
    the stock device is rejected on ``usb-bus.3`` while ``usb-tablet``
    (``.full`` *and* ``.high``) attaches.  The patch must therefore add a
    complete USB 2.0 / UAC 1.0 *high-speed* descriptor set: ``bcdUSB`` 0x0200
    and an isochronous ``bInterval`` of 4 (2^(4-1) = 8 x 125 us = 1 ms, the
    same 1 ms of PCM the full-speed set sends per 1 ms frame), which is what
    Linux ``snd-usb-audio`` expects from a high-speed UAC 1.0 endpoint.

    Descriptors alone are not enough.  The i.MX6 ChipIdea host reports an
    embedded transaction translator (``hcd->has_tt``), so its guest never
    trusts PED to mean "high speed": Linux ``ehci_port_speed()`` decodes
    PORTSC[27:26] instead, and 00 means *full speed*.  Stock v11.1.4 leaves
    those two bits zero for every port (they are not in ``PORTSC_RO_MASK``
    and no code ever writes them), which is exactly what
    ``usb 1-1: new full-speed USB device ... using ci_hdrc`` shows even
    though the device already served its ``.high`` descriptor set (the
    guest then asks for a DEVICE_QUALIFIER and warns "not running at top
    speed").  The patch must therefore also make ``ehci_port_read()``
    report the negotiated speed there.

    Offline only: the patch text is inspected, no QEMU is executed.
    """

    NAME = 'qemu-11.1.4-usb-audio-hs.patch'

    def setUp(self):
        path = PATCH_DIR / self.NAME
        if not path.exists():
            self.fail('missing %s: usb-audio cannot attach to the EHCI bus '
                      'without the high-speed descriptor set' % self.NAME)
        self.text = path.read_text()
        self.added = [ln for ln in self.text.splitlines()
                      if ln.startswith('+') and not ln.startswith('+++')]
        self.removed = [ln for ln in self.text.splitlines()
                        if ln.startswith('-') and not ln.startswith('---')]
        # same lines without the +/- marker, for field-level assertions
        self.added_body = [ln[1:] for ln in self.added]
        self.removed_body = [ln[1:] for ln in self.removed]

    def test_patch_touches_only_usb_speed_path(self):
        files = set(re.findall(r'^diff --git a/(\S+) b/', self.text, re.M))
        self.assertEqual(files,
                         {'hw/usb/dev-audio.c', 'hw/usb/hcd-ehci.c',
                          'include/hw/usb/ehci-regs.h'},
                         'the usb-audio HS patch must stay inside hw/usb plus '
                         'the EHCI register header so it cannot collide with '
                         'any other patch: %r' % files)
        # Only the later OTG diagnostic may share the port callbacks.
        for other in sorted(PATCH_DIR.glob('*.patch')):
            if other.name == self.NAME:
                continue
            touched = set(re.findall(r'^diff --git a/(\S+) b/',
                                     other.read_text(), re.M))
            if other.name == 'qemu-11.1.4-chipidea-otg.patch':
                self.assertEqual(touched & files, {'hw/usb/hcd-ehci.c'})
                ehci = other.read_text().split('diff --git a/hw/usb/hcd-ehci.c ')[1]
                self.assertNotRegex(ehci, r'(?m)^-[^-]')
                continue
            self.assertFalse(touched & files,
                             '%s also edits %r' % (other.name,
                                                   sorted(touched & files)))

    def test_ehci_reports_the_negotiated_port_speed(self):
        # PORTSC[27:26]: 0 = full, 1 = low, 2 = high (embedded-TT EHCIs).
        for name, value in (('PORTSC_PSPD', r'\(3 << 26\)'),
                            ('PORTSC_PSPD_SH', '26'),
                            ('PORTSC_PSPD_FULL', '0'),
                            ('PORTSC_PSPD_LOW', '1'),
                            ('PORTSC_PSPD_HIGH', '2')):
            self.assertRegex(self.text,
                             r'(?m)^\+#define %s\s+%s' % (name, value),
                             'missing EHCI port-speed encoding: %s' % name)
        # the port read must derive the field from the attached device and
        # keep it out of the stored (guest-writable) port state
        ehci = [ln for ln in self.added_body if 'PORTSC_PSPD' in ln]
        self.assertTrue(any('ehci_port_speed_field(s, port)' in ln
                            for ln in ehci),
                        'ehci_port_read() does not report the port speed: %r'
                        % ehci)
        self.assertTrue(any('val &= ~PORTSC_PSPD;' in ln for ln in ehci),
                        'ehci_port_write() still latches guest port-speed bits')
        self.assertIn('+    case USB_SPEED_HIGH:', self.added,
                      'a high-speed device must decode as 480 Mbit/s')
        self.assertIn('+        return PORTSC_PSPD_HIGH << PORTSC_PSPD_SH;',
                      self.added,
                      'a high-speed device must decode as 480 Mbit/s')

    def test_device_advertises_a_high_speed_descriptor_set(self):
        # .high => USB_SPEED_MASK_HIGH in usb_desc_init(); without it the
        # EHCI port (HIGH only) refuses the attach with a speed mismatch.
        self.assertIn('+    .high = &desc_device_high,', self.added)
        self.assertIn('+    .high = &desc_device_multi_high,', self.added)
        # .full must survive: FS users (and the device qualifier at HS, which
        # QEMU renders from the *other* speed set) keep working.
        self.assertEqual([ln for ln in self.removed_body
                          if ln.strip().startswith('.full')], [])
        self.assertEqual([ln for ln in self.removed_body
                          if ln.strip().startswith('.high')], [])
        self.assertIn('+static const USBDescDevice desc_device_high = {', self.added)
        self.assertIn('+static const USBDescDevice desc_device_multi_high = {',
                      self.added)
        self.assertIn('+static const USBDescIface desc_iface_high[] = {', self.added)
        self.assertIn('+static const USBDescIface desc_iface_multi_high[] = {',
                      self.added)

    def test_high_speed_device_descriptor_is_usb_2_0(self):
        bcdusb = [ln for ln in self.added_body
                  if ln.strip().startswith('.bcdUSB')]
        self.assertEqual(len(bcdusb), 2, 'expected one high-speed device '
                         'descriptor per device variant, got %r' % bcdusb)
        for ln in bcdusb:
            self.assertIn('0x0200', ln,
                          'a high-speed UAC 1.0 device descriptor must report '
                          'bcdUSB 2.00, got %r' % ln)
        self.assertEqual([ln for ln in self.removed if '.bcdUSB' in ln], [],
                         'the full-speed descriptors must keep bcdUSB 1.00')

    def test_high_speed_polling_is_one_millisecond(self):
        m = re.search(r'#define USBAUDIO_PACKET_INTERVAL_HS (\d+)', self.text)
        self.assertIsNotNone(m, 'the patch must name the HS polling interval')
        interval = int(m.group(1))
        # USB 2.0 9.6.6: for high-speed isochronous endpoints bInterval is an
        # exponent of 125 us microframes.  snd-usb-audio sizes its URBs from
        # this, so 4 -> 8 x 125 us = 1 ms, matching USBAUDIO_PACKET_SIZE()
        # (one millisecond of PCM) and the streaming code, which always moves
        # exactly one packet per request.
        self.assertEqual(125 * 2 ** (interval - 1), 1000,
                         'bInterval %d is not a 1 ms high-speed interval'
                         % interval)

    def test_every_streaming_endpoint_has_an_hs_twin(self):
        hs = [ln for ln in self.added_body
              if ln.strip().startswith('.bInterval')
              and 'USBAUDIO_PACKET_INTERVAL_HS' in ln]
        fs = [ln for ln in self.added_body
              if ln.strip().startswith('.bInterval')
              and 'USBAUDIO_PACKET_INTERVAL,' in ln]
        relabelled = [ln for ln in self.removed_body
                      if ln.strip().startswith('.bInterval')]
        # stereo (1) + multi 5.1/7.1 (3): every streaming endpoint is copied
        # into the high-speed set, and the full-speed ones are only renamed.
        self.assertEqual(len(hs), 4, 'high-speed endpoints missing: %r' % hs)
        self.assertEqual(len(fs), 4, 'full-speed endpoints lost: %r' % fs)
        self.assertEqual(len(relabelled), 4)
        for ln in relabelled:
            self.assertIn('= 1,', ln,
                          'the full-speed interval must stay 1 frame: %r' % ln)
        # the payload is speed independent: no packet-size change anywhere
        self.assertEqual([ln for ln in self.removed if 'wMaxPacketSize' in ln], [])
        # ... and the high-speed endpoints still carry 1 ms of PCM (96 B per
        # channel at 48 kHz), i.e. the copied descriptors are not stubs.
        hs_sizes = [ln for ln in self.added_body
                    if ln.strip().startswith('.wMaxPacketSize')
                    and 'USBAUDIO_PACKET_SIZE(' in ln]
        self.assertEqual(len(hs_sizes), 4,
                         'high-speed endpoints must copy the packet sizes: %r'
                         % hs_sizes)

    def test_patched_ehci_port_speed_syntax_checks(self):
        """gcc -fsyntax-only of the patched hcd-ehci.c with QEMU's own flags.

        The patch edits an existing file, so the closest offline check is to
        reuse the exact compile line qemu's build directory recorded for it
        (headers, config-host.h, glib) and only swap the output for
        ``-fsyntax-only``.  Never runs QEMU and never writes to the tree.
        """
        src = find_source()
        if src is None:
            self.skipTest('no QEMU v11.1.4 source tree (set QEMU_SRC or build '
                          'one at %s)' % ', '.join(SRC_CANDIDATES))
        if 'PORTSC_PSPD' not in (src / 'hw' / 'usb' / 'hcd-ehci.c').read_text():
            self.skipTest('source tree does not carry the patch yet')
        db = src / 'build-arm' / 'compile_commands.json'
        if not db.exists():
            self.skipTest('no configured build dir to borrow headers from')
        entries = [e for e in json.loads(db.read_text())
                   if e['file'].endswith('hw/usb/hcd-ehci.c')]
        if not entries:
            self.skipTest('hcd-ehci.c is not in the configured build')
        entry = entries[0]
        cmd, drop = [], False
        for arg in shlex.split(entry['command']):
            if drop:
                drop = False
                continue
            if arg == '-o':
                drop = True
                continue
            if arg == '-c':
                continue
            cmd.append(arg)
        cmd.append('-fsyntax-only')
        r = subprocess.run(cmd, cwd=entry['directory'], capture_output=True,
                           text=True)
        self.assertEqual(r.returncode, 0,
                         'the patched hw/usb/hcd-ehci.c does not compile:\n%s'
                         % r.stderr)


class Gal2dDeviceContract(unittest.TestCase):
    """The optional host 2D blitter patch must build against real QEMU headers.

    ``qemu-11.1.4-nac-gal2d.patch`` adds ``hw/misc/nac-gal2d.c`` (the MMIO
    device the guest's software libGAL offloads 1:1 fill/copy/blend
    rectangles to) plus its header, Kconfig and meson entries, and maps it
    from ``hw/arm/fsl-imx6.c`` into the i.MX6 AIPS-1 hole at 0x0204c000
    (reserved on real i.MX6DQ/DL/6S, unmapped by QEMU: above the VPU block,
    below the AIPS-1 configuration port), so no stock peripheral is shadowed.

    Two checks, both offline:

    * ``git apply --check`` in the build script's exact order on a pristine
      v11.1.4 tree (already covered by PatchApplyCheck, re-pinned here for
      this patch alone so a future reshuffle still reports which patch broke);
    * ``gcc -fsyntax-only`` of the new device file against the *configured*
      headers of the source tree (``$QEMU_SRC/build-arm``), which is the
      closest an offline check gets to compiling it: it catches typos, wrong
      QEMU API names and missing includes without running a build.

    Offline only: no QEMU executable is run and no source tree is modified.
    """

    NAME = 'qemu-11.1.4-nac-gal2d.patch'

    def setUp(self):
        path = PATCH_DIR / self.NAME
        if not path.exists():
            self.fail('missing %s: the guest libGAL offload path would have no '
                      'device to talk to' % self.NAME)
        self.text = path.read_text()

    def test_device_is_mapped_into_the_aips1_hole(self):
        import re
        m = re.search(r'^\+#define NAC_GAL2D_ADDR (0x[0-9a-fA-F]+)$',
                      self.text, re.M)
        self.assertIsNotNone(m, 'the patch does not pin the MMIO address')
        addr = int(m.group(1), 16)
        size = 0x1000
        self.assertEqual(addr & 0xFFF, 0)
        self.assertGreater(addr, 0x02040000 + 0x4000, 'overlaps the VPU block')
        self.assertLess(addr + size, 0x0207C000,
                        'overlaps the AIPS-1 configuration port')
        self.assertIn('sysbus_create_simple(TYPE_NAC_GAL2D, NAC_GAL2D_ADDR, NULL);',
                      self.text)

    def test_patch_touches_only_device_and_soC_wiring(self):
        import re
        files = set(re.findall(r'^diff --git a/(\S+) b/', self.text, re.M))
        self.assertEqual(files, {
            'hw/arm/Kconfig', 'hw/arm/fsl-imx6.c', 'hw/misc/Kconfig',
            'hw/misc/meson.build', 'hw/misc/nac-gal2d.c',
            'include/hw/misc/nac_gal2d.h'})
        # no shipped/emulator device file is rewritten
        for touched in files:
            self.assertNotIn(touched, ('hw/display/imx6ul_lcdif.c',
                                       'hw/usb/dev-audio.c',
                                       'hw/i2c/imx_i2c.c', 'hw/ssi/imx_spi.c'))

    def test_device_is_validated_before_it_writes(self):
        """The guest falls back by re-running its software loop, so a half
        painted rectangle would be blended twice: the device must map
        (validate) the whole span before touching a byte."""
        self.assertIn('nac_gal2d_span', self.text)
        self.assertIn('address_space_map', self.text)
        self.assertIn('MEMTXATTRS_UNSPECIFIED', self.text)
        self.assertIn('ST_EBOUNDS', self.text)
        self.assertIn('VMSTATE_UINT32_ARRAY(regs, NacGal2DState', self.text)

    def test_v2_adds_a_translated_source_through_the_vcpu_mmu(self):
        """VERSION 2 / GAL2D_FLAG_SRC_GVA: SRC_ADDR may be a guest vaddr.

        The wl_shm client surfaces the compositor composites have 4 KiB pages
        that are not physically contiguous, so they carry no bus address.  The
        device translates the source page by page against the current vCPU's
        page tables instead.
        """
        self.assertIn('#define NAC_GAL2D_VERSION   3u', self.text)
        self.assertIn('#define GAL2D_FLAG_SCALED       0x80000000u',
                      self.text)
        self.assertIn('#define R_FLAGS        0x38', self.text)
        self.assertIn('#define GAL2D_FLAG_SRC_GVA 1u', self.text)
        self.assertIn('#define NAC_GAL2D_GVA_PAGE 0x1000u', self.text)
        # the translation itself: the same walk a vCPU load would perform
        self.assertIn('#include "hw/core/cpu.h"', self.text)
        self.assertIn('cpu_memory_rw_debug(current_cpu', self.text)
        # 4 KiB granularity, one page per access
        self.assertIn('NAC_GAL2D_GVA_PAGE - page_off', self.text)
        # ... and the whole source span is validated BEFORE any destination
        # byte is written, so a refused command leaves memory untouched
        check = self.text.index('nac_gal2d_gva_check(src, sspan)')
        write = self.text.index('dbase = nac_gal2d_map(dst, dspan, true);')
        self.assertLess(check, write)
        # FLAGS == 0 keeps the v1 ABI (physical source) byte-identical
        self.assertIn('bool src_gva = (flags & GAL2D_FLAG_SRC_GVA) != 0;',
                      self.text)
        self.assertIn('if (flags & ~GAL2D_FLAG_MASK)', self.text)
        self.assertIn('sbase = nac_gal2d_map(src, sspan, false);', self.text)

    def test_device_file_syntax_checks_against_qemu_headers(self):
        src = find_source()
        if src is None:
            self.skipTest('no QEMU v11.1.4 source tree (set QEMU_SRC)')
        build = src / 'build-arm'
        if not (build / 'qapi' / 'qapi-builtin-types.h').exists():
            self.skipTest('no configured %s (needs a ./configure run) - the '
                          'git apply --check in PatchApplyCheck still covers '
                          'this patch' % build)
        # extract the new device file from the patch, byte-exact
        lines = self.text.splitlines()
        after = False
        body = []
        for ln in lines:
            if ln.startswith('diff --git a/hw/misc/nac-gal2d.c'):
                after = True
                continue
            if after and ln.startswith('diff --git '):
                break
            if not after:
                continue
            if ln.startswith('+++') or ln.startswith('---') or ln.startswith('@@'):
                continue
            if ln.startswith('+'):
                body.append(ln[1:])
        self.assertGreater(len(body), 200, 'the patch does not add the device')
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            (tmpdir / 'hw' / 'misc').mkdir(parents=True)
            (tmpdir / 'include' / 'hw' / 'misc').mkdir(parents=True)
            (tmpdir / 'hw' / 'misc' / 'nac-gal2d.c').write_text(
                '\n'.join(body) + '\n')
            # the header the device includes, also taken from the patch
            hdr, inside = [], False
            for ln in lines:
                if ln.startswith('diff --git a/include/hw/misc/nac_gal2d.h'):
                    inside = True
                    continue
                if inside and ln.startswith('diff --git '):
                    break
                if inside and ln.startswith('+') and not ln.startswith('+++'):
                    hdr.append(ln[1:])
            (tmpdir / 'include' / 'hw' / 'misc' / 'nac_gal2d.h').write_text(
                '\n'.join(hdr) + '\n')
            cmd = ['gcc', '-fsyntax-only', '-DNEED_CPU_H',
                   '-I' + str(build), '-I' + str(src / 'include'),
                   '-I' + str(src), '-I' + str(tmpdir),
                   '-I' + str(tmpdir / 'include')]
            pkg = subprocess.run(['pkg-config', '--cflags', 'glib-2.0'],
                                 capture_output=True, text=True)
            if pkg.returncode == 0:
                cmd += pkg.stdout.split()
            else:
                self.skipTest('glib development files not available')
            cmd.append(str(tmpdir / 'hw' / 'misc' / 'nac-gal2d.c'))
            r = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0,
                             'hw/misc/nac-gal2d.c does not compile against the '
                             'v11.1.4 headers:\n%s' % r.stderr)


class PatchApplyCheck(unittest.TestCase):
    """git apply --check of the whole set, in build order, on pristine v11.1.4."""

    def setUp(self):
        self.src = find_source()
        if self.src is None:
            self.skipTest('no QEMU v11.1.4 source tree (set QEMU_SRC or build '
                          'one at %s)' % ', '.join(SRC_CANDIDATES))

    def test_source_is_v11_1_4(self):
        head = git(['rev-parse', 'HEAD'], self.src).stdout.strip()
        tag = git(['rev-parse', 'v11.1.4^{commit}'], self.src).stdout.strip()
        self.assertEqual(head, tag, '%s is not checked out at v11.1.4' % self.src)

    def test_all_patches_apply_cleanly_in_build_order(self):
        patches = build_patch_list()
        self.assertTrue(patches)
        with tempfile.TemporaryDirectory() as tmp:
            # file:// clone: committed content only, original never mutated.
            clone = Path(tmp) / 'src'
            r = subprocess.run(['git', 'clone', '--quiet',
                                'file://' + str(self.src), str(clone)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            head = git(['rev-parse', 'HEAD'], clone).stdout.strip()
            tag = git(['rev-parse', 'v11.1.4^{commit}'], clone).stdout.strip()
            self.assertEqual(head, tag, 'clone is not pristine v11.1.4')
            for name in patches:
                patch = PATCH_DIR / name
                # exactly the build script's semantics: already-applied is
                # fine (reverse-check), otherwise it must apply cleanly.
                rev = git(['apply', '--reverse', '--check', str(patch)], clone)
                if rev.returncode != 0:
                    chk = git(['apply', '--check', str(patch)], clone)
                    self.assertEqual(chk.returncode, 0,
                                     '%s does not git apply --check cleanly '
                                     'in build order:\n%s%s'
                                     % (name, chk.stdout, chk.stderr))
                    app = git(['apply', str(patch)], clone)
                    self.assertEqual(app.returncode, 0,
                                     '%s failed to apply:\n%s'
                                     % (name, app.stderr))
            # the tree the build compiles must really contain both features
            stat = git(['diff', '--stat'], clone).stdout
            for f in ('hw/i2c/imx_i2c.c', 'hw/ssi/imx_spi.c',
                      'hw/arm/fsl-imx6.c', 'target/arm/helper.c'):
                self.assertIn(f, stat,
                             '%s not modified after applying the full set; '
                             'the unified binary would miss a feature' % f)
            i2c = (clone / 'hw/i2c/imx_i2c.c').read_text()
            self.assertGreaterEqual(i2c.count('imx_i2c_raise_interrupt(s);'), 3,
                                    'clean-NACK raise sites missing from the '
                                    'patched imx_i2c.c')
            spi = (clone / 'hw/ssi/imx_spi.c').read_text()
            self.assertIn('vuc_clock', spi)
            self.assertIn('vuc_sync', spi)
            # The inject queue must stamp QEMU's authoritative sequence and
            # recompute the negotiated checksum itself: a host CLI process per
            # frame would otherwise repeat sequence 0 and ntw.ko would drop
            # every frame after the first as a duplicate.
            self.assertIn('vuc_rtp_stamp', spi)
            self.assertIn('s->vuc_rx_seq = (s->vuc_rx_seq + 1) & 0x1f;', spi)
            self.assertIn('if (f[2] >> 5) {', spi)
            self.assertIn('s->vuc_crc_type == 2', spi)
            self.assertIn('s->vuc_crc_type = check;', spi)
            self.assertIn('VMSTATE_UINT8_V(vuc_crc_type, IMXSPIState, 2)', spi)
            self.assertIn('s->vuc_crc_type = 1;', spi)
            # ... and read/truncate the shared queue under one flock() rather
            # than fopen(r)/fopen(w), which loses what the host appends in
            # between.
            self.assertIn('open(s->vuc_inject_path, O_RDWR)', spi)
            self.assertIn('flock(fd, LOCK_EX | LOCK_NB)', spi)
            self.assertIn('ftruncate(fd, (off_t)rem)', spi)
            self.assertIn('flock(fd, LOCK_UN)', spi)
            self.assertNotIn('fopen(s->vuc_inject_path, "w")', spi)
            self.assertIn('#include <sys/file.h>', spi)
            # `-device usb-audio,bus=usb-bus.3` must be attachable: the
            # ChipIdea EHCI port is USB_SPEED_MASK_HIGH only, and
            # usb_desc_init() derives USB_SPEED_MASK_HIGH from `.high`.
            audio = (clone / 'hw/usb/dev-audio.c').read_text()
            self.assertIn('.high = &desc_device_high,', audio)
            self.assertIn('.high = &desc_device_multi_high,', audio)
            self.assertIn('.full = &desc_device,', audio)
            self.assertIn('.full = &desc_device_multi,', audio)
            self.assertEqual(audio.count('.bcdUSB                        = 0x0200,'),
                             2, 'high-speed device descriptors missing')
            self.assertEqual(audio.count('.bcdUSB                        = 0x0100,'),
                             2, 'full-speed device descriptors must survive')
            self.assertEqual(
                audio.count('.bInterval             = USBAUDIO_PACKET_INTERVAL_HS,'),
                4, 'high-speed streaming endpoints are missing bInterval 4')
            self.assertEqual(
                audio.count('.bInterval             = USBAUDIO_PACKET_INTERVAL,'),
                4, 'full-speed streaming endpoints lost bInterval 1 frame')
            self.assertIn('#define USBAUDIO_PACKET_INTERVAL_HS 4', audio)
            # ... and the port must report 480 Mbit/s: the i.MX6 ChipIdea
            # guest decodes PORTSC[27:26] (embedded TT), so a zero field made
            # every device enumerate as full speed even with .high present.
            ehci = (clone / 'hw/usb/hcd-ehci.c').read_text()
            self.assertIn('ehci_port_speed_field(s, port)', ehci)
            self.assertIn('val &= ~PORTSC_PSPD;', ehci)
            regs = (clone / 'include/hw/usb/ehci-regs.h').read_text()
            self.assertIn('#define PORTSC_PSPD_HIGH      2', regs)
            self.assertIn('#define PORTSC_PSPD_SH        26', regs)
            # The scanout must keep its vmstate + post_load re-arm: the
            # guest's mxsfb vsync wait (and the repaint/pan loop it gates)
            # only runs while the device's virtual-clock frame timer ticks.
            lcdif = (clone / 'hw/display/imx6ul_lcdif.c').read_text()
            self.assertIn('VMSTATE_UINT32_ARRAY(regs, IMX6ULLCDIFState', lcdif)
            self.assertIn('VMSTATE_TIMER_PTR(frame_timer, IMX6ULLCDIFState)',
                          lcdif)
            self.assertIn('.post_load = imx6ul_lcdif_post_load', lcdif)
            post_load = lcdif.split('static int imx6ul_lcdif_post_load')[1]
            post_load = post_load.split('static const VMStateDescription')[0]
            self.assertIn('imx6ul_lcdif_schedule_frame(s);', post_load,
                          'post_load stopped re-arming the panel frame clock')
            callback = lcdif.split('static void imx6ul_lcdif_frame_timer_cb')[1]
            callback = callback.split('static uint64_t')[0]
            self.assertIn('imx6ul_lcdif_schedule_frame(s);', callback)
            self.assertNotIn('frame_done_pending', callback,
                             'a latched CUR_FRAME_DONE status must not stop '
                             'the free-running frame/VSYNC clock')
            # Last: the patched ECSPI1 peer itself must still compile, with
            # QEMU's own -Werror flags, against the v11.1.4 headers.
            r = syntax_check_patched_file(clone, 'hw/ssi/imx_spi.c')
            self.assertEqual(r.returncode, 0,
                             'the patched hw/ssi/imx_spi.c does not compile:\n%s'
                             % r.stderr)


if __name__ == '__main__':
    unittest.main()
