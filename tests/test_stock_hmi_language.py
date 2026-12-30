#!/usr/bin/env python3
"""Offline pins for the stock lane's HMI language descriptor staging.

The failure this file pins was observed in one gated run
(``/tmp/opencode/live-vcar-slot1/console.log``, 2026-12-21):

    sgnInitializeLanguage arg0=...s:-9016-1 arg1=v( arg0=a()) arg2=u:4294967295
    sgnInitializeLanguage arg0=...s:SettingsHMILib-9016-0 arg1=v( arg0=a()) arg2=u:4294967295
    Exception: Crash in SettingsApp<9016>, thread 9016, signal 11, pc 37686820
    ovip-sys-hmi-settings.service: main process exited, code=dumped, status=11/SEGV

The later ``/tmp/opencode/live-wave3-slot1/console.log`` staged en-EN.qm at
line 425, but still sent an empty array at 1033 and 1036. The decompiled master
filters the directory scan through the configured vehicle language list, and
when that list is empty it resolves ``default.qm`` to determine the fallback
language. The stock archive provides this absolute symlink to ``en-EN.qm``; staging
only the target omitted this fallback. Preparing both recreates the archive's
layout without altering shipped bytes. The live effect remains unverified.
"""
from pathlib import Path
import contextlib
import gzip
import io
import os
import subprocess
import sys
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import stock_full_boot as sfb  # noqa: E402

PREPARE = ROOT / 'emulator-rt/guest/stock-overlay/prepare.sh'
LAUNCHER = ROOT / 'run-native-qemu.sh'
DECOMP = ROOT / 'decomp/hmimaster-full.c'
LANG_DIR = '/media/datastore/ui/HMILanguages'
QT_QM_MAGIC = b'\x3c\xb8\x64\x18'
START = '# HMI language catalogue.'
MARKER = 'NAC_FULLOS_PREPARE_LANG'


def asset_member(artifact=sfb.LANG_TAR):
    with tarfile.open(artifact, 'r:gz') as archive:
        handle = archive.extractfile(sfb.LANG_TAR_MEMBER)
        if handle is None:
            raise AssertionError(sfb.LANG_TAR_MEMBER)
        return handle.read()


def prepare_block():
    """The language block of prepare.sh (comment + one ``if`` statement)."""
    text = PREPARE.read_text()
    start = text.index(START)
    end = text.index('\nfi\n', start) + len('\nfi\n')
    return text[start:end]


def launcher_block():
    """The launcher's cached-base language cpio block."""
    text = LAUNCHER.read_text()
    start = text.index('    hmi_lang_cpio=""')
    end = text.index('    vcar_cpio=""', start)
    return text[start:end]


def run_prepare_block(base, source=True, existing=False, empty_dir=False, alias=None):
    """Execute the real prepare.sh block against a throw-away guest root."""
    root = Path(base)
    media = root / 'media'
    runtime = root / 'run/nac-full'
    media.mkdir(parents=True)
    lang_dir = media / 'datastore/ui/HMILanguages'
    if existing or empty_dir or alias is not None:
        lang_dir.mkdir(parents=True)
    if existing:
        (lang_dir / 'en-EN.qm').write_bytes(b'existing')
    if alias is not None:
        (lang_dir / 'default.qm').symlink_to(alias)
    if source:
        (runtime / 'lang').mkdir(parents=True)
        (runtime / 'lang/en-EN.qm').write_bytes(b'shipped-descriptor')
    block = prepare_block().replace(LANG_DIR, str(media / 'datastore/ui/HMILanguages'))
    block = block.replace('/run/nac-full/lang', str(runtime / 'lang'))
    script = root / 'block.sh'
    script.write_text('#!/bin/sh\nset -u\n' + block)
    return subprocess.run(['/bin/sh', str(script)], capture_output=True,
                          text=True, timeout=10)


def run_launcher_block(base, assets):
    root = Path(base)
    script = root / 'lang.sh'
    script.write_text('#!/bin/sh\nset -eu\n'
                      f'assets={assets}\ntmp={root}/out\n'
                      'prepare_only=0\nstock_ui=1\nmkdir -p "$tmp"\n'
                      + launcher_block())
    run = subprocess.run(['/bin/sh', str(script)], capture_output=True,
                         text=True, timeout=60)
    return run, root / 'out/lang.cpio.gz'


def firmware_asset_root():
    """An ``assets/`` root whose emulator-rt/guest/assets holds the archive.

    The launcher reads the archive from the asset checkout, not from the repo
    tree, so point at whichever checkout actually staged it.
    """
    for base in (Path(os.environ.get('NAC_ASSETS') or sfb.ROOT), sfb.ROOT,
                 Path.home() / 'Documents/peugeot'):
        candidate = base / 'emulator-rt/guest/assets/ui-app-data-resource.tar.gz'
        if candidate.is_file():
            return base
    return None


class LanguageAssetTest(unittest.TestCase):
    @unittest.skipUnless(sfb.LANG_TAR.is_file(),
                         'staged ui-app-data-resource.tar.gz not in this checkout')
    def test_builder_packs_the_shipped_descriptor_under_the_scripts_tree(self):
        builder = sfb.Builder()
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(sfb.add_hmi_language(builder), 1_036_862)
        self.assertIn('+ HMI language descriptor', out.getvalue())
        members = {record['name']: record['body']
                   for record in sfb.cpio_parse(builder.finish())}
        # nac-full/scripts/ is what stage.sh copies to /run/nac-full, which is
        # where the prepare.sh block reads it from.
        self.assertEqual(sfb.LANG_MEMBER, 'nac-full/scripts/lang/en-EN.qm')
        self.assertIn(sfb.LANG_MEMBER, members)
        self.assertEqual(members[sfb.LANG_MEMBER], asset_member())
        self.assertTrue(members[sfb.LANG_MEMBER].startswith(QT_QM_MAGIC))

    @unittest.skipUnless(sfb.LANG_TAR.is_file(),
                         'staged ui-app-data-resource.tar.gz not in this checkout')
    def test_stock_archive_supplies_default_alias(self):
        with tarfile.open(sfb.LANG_TAR, 'r:gz') as archive:
            alias = archive.getmember('./media/datastore/ui/HMILanguages/default.qm')
            self.assertTrue(alias.issym())
            self.assertEqual(alias.linkname,
                             '/media/datastore/ui/HMILanguages/en-EN.qm')

    def test_missing_asset_packs_nothing_and_reports_it(self):
        builder = sfb.Builder()
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / 'ui-app-data-resource.tar.gz'
            self.assertIsNone(sfb.add_hmi_language(builder, missing))
        names = {record['name'] for record in sfb.cpio_parse(builder.finish())}
        self.assertNotIn(sfb.LANG_MEMBER, names)
        self.assertEqual(names, {'TRAILER!!!'})

    def test_build_image_wires_it_for_the_headless_lane(self):
        source = (ROOT / 'tools/stock_full_boot.py').read_text()
        self.assertIn('if not with_display:', source)
        self.assertIn('add_hmi_language(builder)', source)
        # The display payload already extracts the whole directory.
        self.assertLess(source.index('add_jukebox_export(builder'),
                        source.index('add_hmi_language(builder)'))


class PrepareStagingTest(unittest.TestCase):
    def test_installs_the_descriptor_under_the_media_tmpfs(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = run_prepare_block(tmp)
            self.assertEqual(run.returncode, 0, run.stderr)
            staged = Path(tmp) / 'media/datastore/ui/HMILanguages/en-EN.qm'
            self.assertEqual(staged.read_bytes(), b'shipped-descriptor')
            self.assertIn(f'{MARKER} path={Path(tmp) / "media/datastore/ui/HMILanguages"} '
                          'file=en-EN.qm state=staged', run.stdout)

    def test_stages_the_stock_default_alias_for_empty_language_configuration(self):
        # getDefaultLanguage reads this alias to identify the fallback;
        # the stock archive supplies it alongside en-EN.qm.
        with tempfile.TemporaryDirectory() as tmp:
            run = run_prepare_block(tmp)
            self.assertEqual(run.returncode, 0, run.stderr)
            alias = Path(tmp) / 'media/datastore/ui/HMILanguages/default.qm'
            self.assertTrue(alias.is_symlink())
            self.assertEqual(os.readlink(alias),
                             str(Path(tmp) / 'media/datastore/ui/HMILanguages/en-EN.qm'))

    def test_existing_descriptor_is_preserved_and_gets_missing_alias(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = run_prepare_block(tmp, existing=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            lang_dir = Path(tmp) / 'media/datastore/ui/HMILanguages'
            self.assertEqual((lang_dir / 'en-EN.qm').read_bytes(), b'existing')
            self.assertTrue((lang_dir / 'default.qm').is_symlink())

    def test_empty_directory_is_populated(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = run_prepare_block(tmp, empty_dir=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            lang_dir = Path(tmp) / 'media/datastore/ui/HMILanguages'
            self.assertEqual((lang_dir / 'en-EN.qm').read_bytes(), b'shipped-descriptor')
            self.assertTrue((lang_dir / 'default.qm').is_symlink())

    def test_existing_default_alias_is_not_replaced_even_if_dangling(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = run_prepare_block(tmp, alias='/nonexistent/stock-target')
            self.assertEqual(run.returncode, 0, run.stderr)
            alias = Path(tmp) / 'media/datastore/ui/HMILanguages/default.qm'
            self.assertEqual(os.readlink(alias), '/nonexistent/stock-target')

    def test_never_overwrites_a_display_payload_and_never_invents_a_file(self):
        for existing, source in ((True, True), (False, False)):
            with self.subTest(existing=existing, source=source):
                with tempfile.TemporaryDirectory() as tmp:
                    run = run_prepare_block(tmp, source=source,
                                            existing=existing)
                    self.assertEqual(run.returncode, 0, run.stderr)
                    self.assertNotIn(f'{MARKER} path=', run.stdout)
                    lang_dir = Path(tmp) / 'media/datastore/ui/HMILanguages'
                    self.assertEqual(lang_dir.is_dir(), existing)
                    if existing:
                        self.assertEqual((lang_dir / 'en-EN.qm').read_bytes(),
                                         b'existing')
                    if not source:
                        self.assertFalse((lang_dir / 'en-EN.qm').exists())

    def test_block_runs_after_the_media_tmpfs_mount(self):
        text = PREPARE.read_text()
        self.assertLess(text.index('mount_one /media'),
                        text.index(START))
        self.assertLess(text.index(START),
                        text.index('NAC_FULLOS_PREPARE_DONE'))

    @unittest.skipUnless(DECOMP.is_file(), 'decompiled master not checked in')
    def test_the_scan_path_is_the_one_the_guest_fills(self):
        # Grounds the staging path in the shipped code, not in a guess.
        decomp = DECOMP.read_text()
        scan = decomp[decomp.index('//==== readLanguageList @ 37776448'):]
        fallback = decomp[decomp.index('//==== getFinalLanguageList @ 37775b90'):
                          decomp.index('//==== readLanguageList @ 37776448')]
        self.assertIn('"/media/datastore/ui/HMILanguages/"', scan)
        self.assertIn('QFileInfo::suffix()', scan)
        self.assertIn('CUnitsLanguage::get_INFO_SET_LANGUAGE_LIST', fallback)
        self.assertIn('LanguageDescriptor::getDefaultLanguage()', fallback)
        self.assertIn(LANG_DIR, prepare_block())

    def test_prepare_block_shell_parses(self):
        shells = [sh for sh in ('/bin/sh', '/bin/dash', '/bin/bash')
                  if Path(sh).exists()]
        self.assertTrue(shells)
        for shell in shells:
            run = subprocess.run([shell, '-n', str(PREPARE)],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)


class CachedBaseLauncherTest(unittest.TestCase):
    @unittest.skipUnless(sfb.LANG_TAR.is_file(),
                         'staged ui-app-data-resource.tar.gz not in this checkout')
    def test_launcher_packs_the_same_descriptor_for_cached_base_images(self):
        import shutil
        if not shutil.which('cpio'):
            self.skipTest('requires cpio')
        assets = firmware_asset_root()
        if assets is None:
            self.skipTest('no asset checkout carries the app-data archive')
        # The launcher reads the archive from the asset checkout, exactly as it
        # does for the cached rt-stock-full.cpio.gz.
        with tempfile.TemporaryDirectory() as tmp:
            run, archive = run_launcher_block(tmp, assets)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn('NAC_STOCK_HMI_LANG source=ui-app-data-resource.tar.gz '
                          'file=en-EN.qm bytes=1036862', run.stdout)
            members = {record['name']: record['body']
                       for record in sfb.cpio_parse(gzip.decompress(archive.read_bytes()))}
            self.assertEqual(members[sfb.LANG_MEMBER], asset_member())

    def test_launcher_reports_a_missing_archive_without_packing_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            run, archive = run_launcher_block(tmp, Path(tmp) / 'no-assets')
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn('NAC_STOCK_HMI_LANG state=absent', run.stderr)
            self.assertFalse(archive.exists())

    def test_launcher_block_is_in_the_overlay_cat_list(self):
        text = LAUNCHER.read_text()
        self.assertIn('${hmi_lang_cpio:+"$hmi_lang_cpio"}', text)
        self.assertLess(text.index('hmi_lang_cpio=""'),
                        text.index('${hmi_lang_cpio:+"$hmi_lang_cpio"}'))

    def test_language_cpio_is_stock_ui_only(self):
        # The minimal --stock-os lane assembles no HMI payload; a member that
        # only the stock-UI lane needs must stay out of its initrd.
        block = launcher_block()
        gate = block.index('if [ "$stock_ui" = 1 ]; then')
        self.assertIn('hmi_lang_cpio=""', block[:gate])
        self.assertGreater(block.index('hmi_lang_cpio="$tmp/lang.cpio.gz"'), gate)


if __name__ == '__main__':
    unittest.main()
