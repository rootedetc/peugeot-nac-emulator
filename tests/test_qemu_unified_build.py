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


if __name__ == '__main__':
    unittest.main()
