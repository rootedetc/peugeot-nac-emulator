"""Unit tests for the com.tomtom.mapupdate.MapUpdate mock contract.

The map-update service is owned by the same guest provider as the
org.genivi.navigationcore.* names (nac_navcore_mock.c, one NAC_RT_NAVCORE_MOCK=1
gate): on the car GenKit owns com.tomtom.mapupdate.MapUpdate at
/com/tomtom/mapupdate, in the emulator lane GenKit never requests its names, so
the shipped QtSF client's IMapUpdateMapUpdate interface stays null and
CMapUpdateController::requestMapVisibilityStatus dereferences it (+0xc8) and
SIGSEGVs (notes/re/nav-mapstatus-crash-2026-12-12.md).

These are static/structural tests, in the same style as
test_navcore_mock_spec.py: they pin the contract table, verify the guest
provider implements the name/path/interface/members, verify the introspection
XML the provider answers with is well-formed and advertises the bool reply that
feeds CMapUpdateController::sltMapVisibilityStatus(bool), and verify the lane
wiring (opt-in hook, evidence markers).  Runtime proof (name actually owned on
the guest system bus) is a separate lane step and is not claimed here.

Run: python3 -m unittest tests.test_mapupdate_mock_spec -v
"""
import re
import unittest
import xml.etree.ElementTree as ET

REPO = __import__("os").path.dirname(
    __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
__import__("sys").path.insert(0, REPO + "/tools")

import navcore_mock_spec as spec  # noqa: E402


class TestContractTable(unittest.TestCase):
    def test_name_and_path_match_the_re_note(self):
        self.assertEqual(spec.MAPUPDATE["name"], "com.tomtom.mapupdate.MapUpdate")
        self.assertEqual(spec.MAPUPDATE["path"], "/com/tomtom/mapupdate")

    def test_qsf_interface_matches_shipped_registration(self):
        # MapUpdateService.xml / QtServiceFramework_5.5_system.db (RE note §4).
        self.assertEqual(spec.MAPUPDATE["qsf_interface"],
                         "com.genivi.afw.MapUpdate.MapUpdate")

    def test_path_breaks_qsf_convention_deliberately(self):
        # The shipped object path is /com/tomtom/mapupdate, NOT the QSF
        # '/' + name.replace('.', '/') the navcore interfaces follow.
        self.assertNotEqual(spec.path_for(spec.MAPUPDATE["name"]),
                            spec.MAPUPDATE["path"])

    def test_crashing_member_is_first_with_bool_reply(self):
        # requestMapVisibilityStatus+0xc8 faults on the null proxy; with the
        # proxy loaded the reply feeds sltMapVisibilityStatus(bool) (RE note §2,
        # §4), so the reply signature must be exactly one bool.
        members = {m: (i, o) for m, i, o in spec.MAPUPDATE["members"]}
        self.assertIn("RequestMapVisibilityStatus", members)
        self.assertEqual(members["RequestMapVisibilityStatus"], ("", "b"))

    def test_documented_sibling_members_present(self):
        members = {m for m, _i, _o in spec.MAPUPDATE["members"]}
        self.assertTrue({"RequestUpdatesList", "GetAvailableUpdates",
                         "RequestRegionSelectionStatus",
                         "RequestRegionSelectionDetails", "Install"}
                        .issubset(members))

    def test_visibility_fixture_is_env_overridable(self):
        self.assertEqual(spec.MAPUPDATE["visibility_env"],
                         "NAC_MAPUPDATE_VISIBLE")

    def test_lane_markers_declared(self):
        self.assertIn("NAC_MAPUPDATE_NAME_OWNED", spec.MAPUPDATE["markers"])
        self.assertIn("NAC_MAPUPDATE_MOCK_READY", spec.MAPUPDATE["markers"])


class TestSourceContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = spec.source_text()
        cls.code = spec.source_code()

    def test_source_implements_full_contract_including_mapupdate(self):
        # check_source() covers the navcore table AND the map-update literals.
        self.assertEqual(spec.check_source(), [])

    def test_provider_is_data_only(self):
        for token in spec.FORBIDDEN_SOURCE_TOKENS:
            self.assertNotIn(token, self.code)

    def test_mapupdate_dispatch_is_not_separately_gated(self):
        # One env gate (NAC_NAVCORE_MOCK) owns everything; the only map-update
        # env var is the visibility fixture value, not an extra opt-in.
        envs = set(re.findall(r'getenv\("([A-Z_0-9]+)"\)', self.code))
        self.assertEqual(envs, {"NAC_NAVCORE_MOCK", "NAC_NAVCORE_TRACE",
                                "NAC_MAPUPDATE_VISIBLE"})
        envs |= set(re.findall(r'env_double\("([A-Z_0-9]+)"', self.code))
        self.assertEqual(envs, {"NAC_NAVCORE_MOCK", "NAC_NAVCORE_TRACE",
                                "NAC_MAPUPDATE_VISIBLE",
                                "NAC_NAVCORE_LAT", "NAC_NAVCORE_LON"})
        self.assertNotIn("NAC_MAPUPDATE_MOCK", envs)

    def test_mapupdate_name_requested_in_the_ownership_loop(self):
        # The bus name must be requested by the same dbus_bus_request_name
        # loop, with its own marker, not left to a code path that never runs.
        self.assertIn("NAC_MAPUPDATE_NAME_OWNED name=%s rc=%d", self.text)
        self.assertIn("for (i = 0; i < 7; ++i)", self.text)
        self.assertIn("static struct nav_iface g_ifaces[7];", self.text)

    def test_visibility_reply_is_a_single_dbus_boolean(self):
        self.assertIn("static void reply_bool(pointer call, int value)",
                      self.text)
        self.assertIn("dbus_message_iter_append_basic(&it, DBUS_TYPE_BOOLEAN, &b)",
                      self.text)

    def test_both_interface_spellings_matched_on_the_wire(self):
        # Bus name and QtSF-registered GENIVI name are both accepted as the
        # D-Bus interface of inbound calls.
        self.assertIn('strcmp(iface, MAPUPDATE_IFACE) == 0', self.text)
        self.assertIn('strcmp(iface, MAPUPDATE_GENIVI_IFACE) == 0', self.text)

    def test_calls_are_logged_for_extension(self):
        self.assertIn("NAC_MAPUPDATE_CALL", self.text)
        self.assertIn("NAC_MAPUPDATE_VISIBILITY visible=%d", self.text)

    def test_introspection_is_wellformed_and_advertises_both_interfaces(self):
        xml = self._mapupdate_introspect_xml()
        root = ET.fromstring(xml)
        names = {i.get("name") for i in root.findall("interface")}
        self.assertIn(spec.MAPUPDATE["qsf_interface"], names)
        self.assertIn(spec.MAPUPDATE["name"], names)
        for iface in root.findall("interface"):
            methods = {m.get("name") for m in iface.findall("method")}
            self.assertTrue(
                {"RequestMapVisibilityStatus", "RequestUpdatesList",
                 "GetAvailableUpdates", "RequestRegionSelectionStatus",
                 "RequestRegionSelectionDetails", "Install"}
                .issubset(methods), iface.get("name"))
        for iface in root.findall("interface"):
            for m in iface.findall("method"):
                if m.get("name") == "RequestMapVisibilityStatus":
                    outs = [a for a in m.findall("arg")
                            if a.get("direction") == "out"]
                    self.assertEqual(len(outs), 1)
                    self.assertEqual(outs[0].get("type"), "b")

    def _mapupdate_introspect_xml(self):
        m = re.search(r'XML_MAPUPDATE\[\] =\s*(.*?);', self.text, re.S)
        self.assertTrue(m, "XML_MAPUPDATE literal not found")
        literals = re.findall(r'"((?:\\.|[^"\\])*)"', m.group(1))
        return "".join(literals).replace('\\"', '"')


class TestLaneWiring(unittest.TestCase):
    def test_hook_still_opt_in_and_references_helper(self):
        self.assertEqual(spec.check_hook(), [])

    def test_hook_documents_mapupdate_ownership(self):
        with open(spec.HOOK, "r", encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn(spec.MAPUPDATE["name"], text)
        self.assertIn("/com/tomtom/mapupdate", text)
        self.assertIn("NAC_MAPUPDATE_NAME_OWNED", text)

    def test_evidence_collector_captures_mapupdate_lines(self):
        evid = REPO + "/emulator-rt/guest/nac-evidence.sh"
        with open(evid, "r", encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("NAC_MAPUPDATE_NAME_OWNED", text)
        self.assertIn("NAC_MAPUPDATE_CALL", text)


if __name__ == "__main__":
    unittest.main()
