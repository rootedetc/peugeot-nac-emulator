"""Unit tests for the org.genivi.navigationcore.* data-only mock contract.

These are static/structural tests: they pin the shipped artifacts the contract
is derived from, verify the guest provider implements every name/path/member in
the table, verify the runtime hook stays opt-in, and verify the provider is
data-only (no drawing tokens).  Runtime proof is a separate lane step; the exact
commands are in notes/re-2026-11-28.md §B.

Run: python3 -m unittest tests.test_navcore_mock_spec -v
"""
import os
import sys
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "tools"))

import navcore_mock_spec as spec  # noqa: E402


class TestContractTable(unittest.TestCase):
    def test_names_are_genivi_navigationcore(self):
        for name, _path, _members in spec.INTERFACES:
            self.assertTrue(name.startswith("org.genivi.navigationcore."), name)

    def test_paths_follow_qsf_convention(self):
        for name, path, _members in spec.INTERFACES:
            self.assertEqual(spec.path_for(name), path)

    def test_all_six_documented_interfaces_present(self):
        leaves = {name.rsplit(".", 1)[1] for name, _p, _m in spec.INTERFACES}
        self.assertEqual(
            leaves,
            {"Session", "MapMatchedPosition", "Guidance", "Configuration",
             "Routing", "LocationInput"},
        )

    def test_session_allocates_a_handle_and_position_is_positional(self):
        by_leaf = {n.rsplit(".", 1)[1]: m for n, _p, m in spec.INTERFACES}
        self.assertIn(("createSession", "", "u"), by_leaf["Session"])
        self.assertIn(("destroySession", "u", ""), by_leaf["Session"])
        self.assertIn(("getPosition", "u", "iuddddd"), by_leaf["MapMatchedPosition"])

    def test_error_names_match_shipped_strings(self):
        for err in spec.ERRORS:
            self.assertRegex(err, r"^org\.genivi\.navigationcore\.[A-Za-z]+\.Error\.")


class TestSourceContract(unittest.TestCase):
    def test_source_implements_every_name_path_member(self):
        self.assertEqual(spec.check_source(), [])

    def test_provider_is_data_only(self):
        text = spec.source_code()
        for token in ("rgb", "pixel", "QImage", "eglSwapBuffers"):
            self.assertNotIn(token, text)

    def test_provider_never_draws_the_map(self):
        # A map renderer would need tile/image handling; the mock must not.
        text = spec.source_code()
        for token in ("tile", "PNG", "png", "basemap", "raster"):
            self.assertNotIn(token, text)

    def test_provider_logs_unknown_members_for_extension(self):
        self.assertIn("NAC_NAVCORE_CALL", spec.source_text())


class TestHookContract(unittest.TestCase):
    def test_hook_is_opt_in_and_references_helper(self):
        self.assertEqual(spec.check_hook(), [])

    def test_hook_default_is_off(self):
        with open(spec.HOOK, "r", encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn('${NAC_RT_NAVCORE_MOCK:-0}" = "1"', text)


class TestArtifactPins(unittest.TestCase):
    def test_pinned_artifacts_match(self):
        if not os.path.isdir(spec.ROOTFS):
            self.skipTest('firmware tree absent (gitignored): set NAC_ASSETS '
                          'to the pinned checkout (see ASSETS.md)')
        self.assertEqual(spec.check_artifacts(), [])


if __name__ == "__main__":
    unittest.main()
