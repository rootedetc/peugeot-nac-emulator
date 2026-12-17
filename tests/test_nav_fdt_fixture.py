"""Contract tests for the NavKitApp factory-data-tree fixture (emulator-fdt.txt).

The fixture exists because NavKitApp, with no device attached, reads a factory
data tree from its working folder and otherwise crashes with TomTom's
"Ensure working folder is set and emulator-fdt.txt is present in it! No device
code! Gonna crash now!".

These tests pin the honesty properties that make the fixture admissible as
evidence at all:
  * it always declares itself an unverified laboratory fixture;
  * every non-literal value stays tagged PLACEHOLDER (no invented value can
    masquerade as observed vehicle data);
  * its key paths are the ones actually present in the shipped NavKitApp, and
    collectively cover every /features/ and /options/ path the binary carries;
  * the staging hook is opt-in and prints the file's identity when it runs.

Run: python3 -m unittest tests.test_nav_fdt_fixture -v
"""
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import nav_fdt_fixture as fdt  # noqa: E402

HOOK = ROOT / "emulator-rt/guest/services.d/44-nav-fdt-fixture.sh"


class FixtureIsHonest(unittest.TestCase):
    def test_check_passes(self):
        if not fdt.NAVKIT_APP.is_file():
            self.skipTest('NavKitApp absent (gitignored firmware tree): set '
                          'NAC_ASSETS to the pinned checkout (see ASSETS.md)')
        self.assertEqual(fdt.check(), [])

    def test_header_marks_it_unverified(self):
        text = fdt.FIXTURE.read_text()
        self.assertIn("UNVERIFIED LABORATORY FIXTURE", text)
        self.assertIn("Nothing in this file is observed", text)

    def test_no_value_can_pose_as_real(self):
        text = fdt.FIXTURE.read_text()
        for _label, path, value in fdt.KEYS:
            m = re.search(rf"^{re.escape(path)}\s+(\S+)\s*$", text, re.M)
            self.assertIsNotNone(m, path)
            if value not in fdt.LITERAL_OK:
                self.assertIn("PLACEHOLDER", m.group(1), path)

    def test_generator_is_the_only_author(self):
        # The committed file must equal what the generator renders, so a
        # hand-edit cannot silently drift from the recovered key set.
        self.assertEqual(fdt.FIXTURE.read_text(), fdt.render())


class KeysMatchTheShippedBinary(unittest.TestCase):
    def setUp(self):
        if not fdt.NAVKIT_APP.is_file():
            self.skipTest('NavKitApp absent (gitignored firmware tree): set '
                          'NAC_ASSETS to the pinned checkout (see ASSETS.md)')

    def test_paths_exist_in_navkitapp(self):
        blob = fdt.NAVKIT_APP.read_bytes()
        for _label, path, _value in fdt.KEYS:
            self.assertIn(path.encode(), blob, path)

    def test_no_binary_path_is_left_out(self):
        blob = fdt.NAVKIT_APP.read_bytes()
        found = {p.decode() for p in re.findall(
            rb"/(?:features|options)/[a-z0-9-]+(?:/[a-z0-9-]+)*", blob)}
        known = {p for _l, p, _v in fdt.KEYS}
        self.assertEqual(found - known, set())


class StagingHookIsOptIn(unittest.TestCase):
    def test_defaults_off(self):
        text = HOOK.read_text()
        guard = '[ "${NAC_RT_NAV_FDT:-0}" = "1" ] || return 0'
        self.assertIn(guard, text)
        body = [l for l in text.splitlines()
                if l.strip() and not l.strip().startswith("#")]
        self.assertEqual(body[0], guard)

    def test_staging_uses_the_shipped_working_folder(self):
        text = HOOK.read_text()
        self.assertIn("/media/datastore_rw/nav/navengine", text)
        self.assertIn("NAC_FDT_FIXTURE_STAGED", text)


if __name__ == "__main__":
    unittest.main()
