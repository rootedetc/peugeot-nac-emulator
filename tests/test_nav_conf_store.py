"""Contract for the labelled IConfidentialValueStore test-double (REA verdict).

The persistence-daemon path was observed on 2026-12-06 to leave the
`libNavKit.NDS.so+0x38f8b2cc` SIGSEGV in place (PCL rc=0 for navkit/genkit,
CPersistence initialized).  The verdict's remaining option is a labelled
test-double store for DeviceSpecificAESKey.  These tests keep it honest:

  * the source and every runtime marker say test_double/fixture;
  * it binds through the shipped holder setter, it does not edit a shipped
    byte and it does not pretend to be the real PCL store;
  * the build fails loudly if the marker or no-unwind contract is lost;
  * prepare_rt.py packs it for the diagnostic lane.
"""
import os
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "emulator-rt/guest-src/nac_nav_conf_store.c"
BUILD = ROOT / "emulator-rt/guest-src/build_nav_conf_store.sh"
PREPARE = ROOT / "tools/prepare_rt.py"
BINARY = ROOT / "emulator-rt/guest/libNacNavConfStore.so"


class SourceIsALabelledFixture(unittest.TestCase):
    def test_source_says_test_double_and_fixture(self):
        text = SOURCE.read_text()
        self.assertIn("test-double", text)
        self.assertIn("test_double=1", text)
        self.assertIn("fixture=DeviceSpecificAESKey", text)
        self.assertIn("NOT the fix", text)
        self.assertIn("no firmware/QML/binary was", text)

    def test_binds_through_the_shipped_holder_setter(self):
        text = SOURCE.read_text()
        # The REA note's pinned facts: holder 0x3ab47344, setter 0x37c74a50.
        self.assertIn("NAVKIT_HOLDER    0x3ab47344", text)
        self.assertIn("NAVKIT_SETTER    0x37c74a50", text)
        self.assertIn("set_fn(holder, (void *)&fake_store)", text)

    def test_answers_exactly_sixteen_bytes_for_the_key(self):
        text = SOURCE.read_text()
        self.assertIn('streq(key, "DeviceSpecificAESKey") && n >= 16', text)
        self.assertIn("return 16;", text)
        # Fixed benign fixture, not a random/real key.
        self.assertIn("NACFIXTUREKEY001", text)

    def test_vtable_slots_match_the_null_store(self):
        # remove +0x0c, set +0x10, get +0x14 (REA note §4).
        text = SOURCE.read_text()
        self.assertIn("fake_remove, (void *)fake_set, (void *)fake_get", text)


class BuildContract(unittest.TestCase):
    def test_build_checks_markers_and_no_unwind(self):
        text = BUILD.read_text()
        self.assertIn("NAC_NAV_CONF_STORE", text)
        self.assertIn("DeviceSpecificAESKey", text)
        self.assertIn(".eh_frame", text)
        self.assertIn("libstdc++", text)

    def test_prepare_rt_builds_the_double(self):
        text = PREPARE.read_text()
        self.assertIn("def build_nav_conf_store()", text)
        self.assertIn("build_nav_conf_store()", text)

    def test_built_binary_is_marker_complete(self):
        if not BINARY.is_file():
            self.skipTest("libNacNavConfStore.so not built in this checkout")
        blob = BINARY.read_bytes()
        for marker in (b"NAC_NAV_CONF_STORE", b"DeviceSpecificAESKey",
                       b"test_double=1"):
            self.assertIn(marker, blob)
        self.assertNotIn(b".eh_frame", blob)
        self.assertNotIn(b"libstdc++", blob)


if __name__ == "__main__":
    unittest.main()
