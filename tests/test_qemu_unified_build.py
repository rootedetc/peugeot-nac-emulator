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
import os
import re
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
    for cand in candidates:
        p = Path(cand)
        if (p / '.git').exists():
            return p
    return None


def git(args, cwd, **kw):
    return subprocess.run(['git'] + args, cwd=cwd, capture_output=True,
                          text=True, **kw)


class BuildScriptStructure(unittest.TestCase):
    def test_build_script_parses(self):
        subprocess.run(['sh', '-n', str(BUILD)], check=True)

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
        for name in ('qemu-vuc-sync.patch', 'imx-i2c-clean-nack.patch'):
            self.assertIn(name, listed, name + ' missing from build_qemu_native.sh')

    def test_tcg_bank_lookup_on_save_and_restore(self):
        name = 'qemu-arm-secure-cp15-migrate.patch'
        self.assertEqual(build_patch_list(), [
            'qemu-vuc-sync.patch', 'imx-i2c-clean-nack.patch', name,
            'qemu-snapshot-seed.patch',
            'qemu-imx6-gpt-3mhz.patch', 'qemu-11.1.4-lcdif.patch',
            'qemu-11.1.4-lcdif-vsync.patch'])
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


if __name__ == '__main__':
    unittest.main()
