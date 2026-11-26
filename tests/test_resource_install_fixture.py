"""Tests for the pers_admin resource-installation JSON fixture (T-RE-1).

Offline only: schema conformance of the builder and the validator. The
schema was recovered from the shipped configurableDefaultData files (see
notes/re/rct-resource-install-schema.md); if the firmware image is staged,
the shipped documents are validated against the same schema too.
"""
import json
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import resource_install_fixture as rif  # noqa: E402

ROOTFS = REPO / 'firmware' / 'w4-44.07.33.32' / 'emulator' / 'images' / 'rootfs-sd.img'
CDD_DIR = '/usr/share/ovip/Si'
CDD_FILES = [
    'configurableDefaultData-factory-settings-nac-eu-hd.json_NAND-eMMC',
    'configurableDefaultData-factory-settings-nac-eu-hd.json_eMMC-only',
    'configurableDefaultData-factory-settings-nac-eu-sd.json_NAND-eMMC',
    'configurableDefaultData-factory-settings-nac-eu-sd.json_eMMC-only',
]


class BuilderValidator(unittest.TestCase):
    def test_build_produces_conformant_fixture(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / 'fix.json'
            doc = rif.build('shared', '0.1.0',
                            {'K1': b'\x01', 'K2': b'\x00\x10'}, out)
            self.assertEqual(rif.validate(doc), [])
            self.assertEqual(doc['resources']['K1'],
                             {'size': '1', 'data': '01'})
            self.assertEqual(doc['resources']['K2'],
                             {'size': '2', 'data': '0010'})
            again = json.loads(out.read_text())
            self.assertEqual(rif.validate(again), [])

    def test_validator_rejects_bad_documents(self):
        cases = [
            ({}, ["missing top-level key 'config_appl'",
                  "missing top-level key 'version'",
                  "missing top-level key 'resources'"]),
            ({'config_appl': 'a', 'version': '1', 'resources': []},
             ['resources must be an object']),
            ({'config_appl': 'a', 'version': '1',
              'resources': {'K': {'size': '1', 'data': '0102'}}},
             ['K: size 1 != len(data)/2 2']),
            ({'config_appl': 'a', 'version': '1',
              'resources': {'K': {'size': '1', 'data': 'zz'}}},
             ['K: data is not valid hex']),
            ({'config_appl': 'a', 'version': '1',
              'resources': {'K': {'data': '01'}}},
             ["K: missing key 'size'"]),
        ]
        for doc, expect in cases:
            errs = rif.validate(doc)
            self.assertEqual(errs, expect, doc)

    def test_cli_roundtrip(self):
        import subprocess, tempfile
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / 'fix.json'
            tar = Path(d) / 'fix.tar.gz'
            r = subprocess.run(
                [sys.executable, str(REPO / 'tools' / 'resource_install_fixture.py'),
                 'build', '--app', 'demo', '--resource', 'K1=01',
                 '--resource', 'K2=deadbeef', '--out', str(out),
                 '--tar', str(tar)],
                capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            r = subprocess.run(
                [sys.executable, str(REPO / 'tools' / 'resource_install_fixture.py'),
                 'validate', str(out)],
                capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn('OK', r.stdout)
            import tarfile
            with tarfile.open(tar) as tf:
                names = tf.getnames()
            self.assertEqual(names, ['demo.json'])


@unittest.skipUnless(ROOTFS.exists(), 'rootfs-sd.img not staged')
class ShippedDocumentsConform(unittest.TestCase):
    """If the firmware image is present, every shipped configurableDefaultData
    document must validate against the recovered schema. Uses debugfs
    read-only; skipped silently when debugfs is missing."""

    def test_all_shipped_files_conform(self):
        import shutil, subprocess, tempfile, os
        if not shutil.which('debugfs'):
            self.skipTest('debugfs not available')
        n = 0
        with tempfile.TemporaryDirectory() as d:
            for name in CDD_FILES:
                dst = Path(d) / name
                r = subprocess.run(
                    ['debugfs', '-R', f'dump {CDD_DIR}/{name} {dst}', str(ROOTFS)],
                    capture_output=True, text=True)
                if not dst.exists():
                    self.fail(f'could not dump {name}: {r.stderr}')
                doc = json.loads(dst.read_text())
                errs = rif.validate(doc)
                self.assertEqual(errs, [], name)
                n += 1
        self.assertEqual(n, len(CDD_FILES))


if __name__ == '__main__':
    unittest.main()
