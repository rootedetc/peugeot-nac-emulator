#!/usr/bin/env python3
"""Offline pins for the phone-plugin stand-in.

The phone tile already reaches the real no-phone screen (hfc +
TelephonyService + PhoneApplication).  The missing provider is the shipped
Bluetooth phone plugin.  These tests pin the plugin contract as parsed out of
the shipped TelephonyService GDBus metadata and hold the data-only stand-in,
launcher hook and forwarding path to it.

Nothing here boots QEMU.  A green run proves the static contract; a frame needs
the runtime observation described in the module docstring and the final report.

Run: python3 -m unittest tests.test_phone_service_contract -v
Set NAC_PHONE_FIRMWARE_ROOT to the staged ubifs-root to run the artifact pins.
"""
from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))

import phone_service_contract as contract  # noqa: E402


def _rootfs_staged() -> bool:
    return os.path.exists(os.path.join(
        contract.ROOTFS, "usr/bin/TelephonyService"))


class PhonePluginContract(unittest.TestCase):
    def setUp(self):
        if not _rootfs_staged():
            self.skipTest("firmware rootfs not staged")

    def test_artifact_pins(self):
        self.assertEqual(contract.check_artifacts(), [])

    def test_plugin_and_parent_contract_match_shipped_metadata(self):
        self.assertEqual(contract.check_contract(), [])

    def test_shipped_plugin_has_no_gdbus_properties(self):
        # 2026-12-06: the connected-state hypothesis named GDBusPropertyInfo
        # values.  Both the provider wrapper and the TelephonyService client
        # metadata carry NULL property arrays, so Properties.GetAll is
        # correctly empty; state is methods/signals.
        for rel in ("usr/bin/PhonePluginBtWrapper",
                    "usr/bin/TelephonyService"):
            parsed = contract.parse_interfaces(
                os.path.join(contract.ROOTFS, rel),
                list(contract.PLUGIN_INTERFACES))
            for name, body in parsed.items():
                self.assertEqual(body["properties"], [], f"{rel}:{name}")

    def test_setactivation_contract(self):
        self.assertEqual(contract.check_activation(), [])

    def test_parent_device_list_is_phone_id_type_name(self):
        # GetPhoneDeviceList is a(sis): the phone app builds connectedPhone from
        # this list, so a plugin that is active + connected must appear here.
        parent = contract.parse_interfaces(
            os.path.join(contract.ROOTFS, "usr/bin/TelephonyService"),
            ["com.contiautomotive.TelephonyService.PluginManager"])
        methods = {name: (args_in, args_out)
                   for name, args_in, args_out
                   in parent[
                       "com.contiautomotive.TelephonyService.PluginManager"
                   ]["methods"]}
        self.assertEqual(methods["GetPhoneDeviceList"][0], [])
        self.assertEqual(methods["GetPhoneDeviceList"][1],
                         [("count", "q"), ("phoneList", "a(sis)")])


class PhoneMockSource(unittest.TestCase):
    def test_source_contract(self):
        self.assertEqual(contract.check_source(), [])

    def test_introspection_declares_only_answered_members(self):
        text = Path(contract.SOURCE).read_text()
        import re
        node = re.search(r"k_introspect\[\]\s*=\s*(.*?);", text, re.S)
        self.assertIsNotNone(node)
        declared = set(re.findall(r'<method name=\\?"([^\\"]+)\\?"',
                                  node.group(1)))
        handled = set(re.findall(r'cstreq\(member,\s*\\?"([^\\"]+)\\?"', text))
        self.assertEqual(declared - handled, set())

    def test_paired_and_no_phone_modes_are_distinct(self):
        text = Path(contract.SOURCE).read_text()
        self.assertIn('cstreq(mode, "paired")', text)
        self.assertIn('cstreq(member, "GetActivation")', text)
        self.assertIn('g_paired ? k_device_connection_connected : 0', text)

    def test_setactivation_reads_the_boolean_and_signals(self):
        text = Path(contract.SOURCE).read_text()
        code = contract._source_code()
        self.assertIn("dbus_message_iter_get_basic", text)
        self.assertIn("NAC_PHONE_MOCK_SET_ACTIVATION", text)
        self.assertIn("g_paired = active ? 1 : 0;", code)
        self.assertIn(
            'emit_signal_int(conn, IFACE_PLUGIN, "ActivationChanged"',
            code)

    def test_never_replaces_the_app(self):
        code = contract._source_code()
        for token in ("PhoneApplication", "system(", "execv", "fork("):
            self.assertNotIn(token, code)

    def test_never_draws_or_reads_pcl(self):
        code = contract._source_code()
        for token in contract.FORBIDDEN_SOURCE_TOKENS:
            self.assertNotIn(token, code)


class PhoneLauncherHook(unittest.TestCase):
    def test_launcher_contract(self):
        self.assertEqual(contract.check_launcher(), [])

    def test_existing_no_phone_stack_is_preserved(self):
        text = Path(contract.LAUNCHER).read_text()
        stack = text.split("start_phone_stack()", 1)[1]
        self.assertIn("/usr/bin/hfc", stack)
        self.assertIn("/usr/bin/TelephonyService", stack)
        self.assertIn("start_phone_provider", stack)

    def test_provider_is_started_before_telephony_service(self):
        text = Path(contract.LAUNCHER).read_text()
        hook = text.index("start_phone_provider()")
        telephony = text.index("NAC_TILE_PHONE_STACK launch=TelephonyService")
        self.assertLess(hook, telephony)

    def test_activation_preflight_is_inside_the_phone_stack(self):
        text = Path(contract.LAUNCHER).read_text()
        stack = text.split("start_phone_stack()", 1)[1]
        # The preflight must run in start_phone_stack, before the tile router
        # launches PhoneApplication, and only for the paired fixture.
        self.assertIn("NAC_TILE_PHONE_ACTIVATE", stack)
        self.assertIn(".SetActivation string:", stack)
        self.assertIn("NAC_TILE_PHONE_AGGREGATE", stack)
        self.assertIn("NAC_TILE_PHONE_KEY_PROBE", stack)
        self.assertIn('while [ "$_ai" -lt 10 ]', stack)
        self.assertIn('[ "${NAC_TILE_PHONE_MODE:-off}" = paired ]', stack)


class PhoneModeIsForwarded(unittest.TestCase):
    def test_forwarding_contract(self):
        self.assertEqual(contract.check_forwarding(), [])

    def test_diag_env_persists_the_mode(self):
        # 2026-12-06: the persisted switch list moved into one shared helper.
        text = Path(contract.DIAG_ENV).read_text()
        self.assertIn("NAC_TILE_PHONE_MODE=%s", text)
        self.assertIn("${NAC_TILE_PHONE_MODE:-off}", text)
        self.assertIn("export NAC_TILE_PHONE_MODE", text)
        self.assertIn("nac-tile-diag-env.sh", Path(contract.HMI_START).read_text())

    def test_qemu_rt3_forwards_the_mode(self):
        text = Path(contract.QEMU_RT3).read_text()
        import re
        m = re.search(r"for name in \('NAC_MOCK_BROKER'.*?\):", text, re.S)
        self.assertIsNotNone(m)
        self.assertIn("'NAC_TILE_PHONE_MODE'", m.group(0))


class PhoneMockBuildWiring(unittest.TestCase):
    def test_build_contract(self):
        self.assertEqual(contract.check_build(), [])

    def test_build_script_is_the_same_nostdlib_pattern(self):
        text = Path(contract.BUILD_SH).read_text()
        self.assertIn("-nostdlib", text)
        self.assertIn("libdbus-1.so.3", text)
        self.assertIn("libNacPhoneMock.so", text)


class PhoneContractCommand(unittest.TestCase):
    def test_human_readable_command_passes_static_checks(self):
        problems = (contract.check_source() + contract.check_launcher()
                    + contract.check_forwarding() + contract.check_build())
        self.assertEqual(problems, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
