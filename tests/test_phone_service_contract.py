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
        # Inside start_phone_stack the provider call must precede the shipped
        # TelephonyService launch: the plugin loader scans the bus at startup.
        stack = text.split("start_phone_stack() {", 1)[1]
        hook = stack.index("start_phone_provider\n")
        telephony = stack.index("NAC_TILE_PHONE_STACK launch=TelephonyService")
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
        # The probe loop must be bounded (one attempt per candidate key).
        self.assertIn('for _k in $_keys; do', stack)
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
        m = re.search(r"for name in \('NAC_MOCK_BROKER'.*?\):"
                  r"\n\s+if os\.environ\.get\(name\) is not None:", text, re.S)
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



class PhoneRunContract(unittest.TestCase):
    """The one-command gated lane (notes/phone-run-2026-12-07.md).

    Static pins only: the launcher keys every probe candidate, the readout
    tool parses the markers it emits, and the run plan document names the
    same knobs.  Nothing here boots QEMU.
    """

    RUN_PLAN = REPO / "notes" / "phone-run-2026-12-07.md"

    def test_plan_exists_and_names_the_env(self):
        self.assertTrue(self.RUN_PLAN.is_file(), "run plan note missing")
        text = self.RUN_PLAN.read_text()
        for token in ("NAC_TILE_PHONE_MODE=paired",
                      "NAC_TILE_PHONE_KEY_PROBE=1",
                      "NAC_PHONE_MOCK_DEVICE_CONNECTION=2",
                      "NAC_QEMU_SLOT_PREF=",
                      "NAC_RT_STREAM_PARK=0", "NAC_RT_SMP=1",
                      "NAC_RT_MEM=512M", "sh tools/qemu_gate.sh",
                      "01-phone-open.png", "11904"):
            self.assertIn(token, text, f"run plan does not name {token}")
        self.assertNotIn("vehicle_tested=true", text)
        self.assertIn("vehicle_tested=false", text)
        self.assertIn("installable=false", text)

    def test_launcher_probes_all_pinned_keys(self):
        text = (REPO / "emulator-rt" / "guest" / "nac-tile-apps.sh").read_text()
        block = text.split("phone_activation_probe() {", 1)[1]
        for key in ("/com/contiautomotive/Telephony/BtObject0",
                    "/com/contiautomotive/PhonePlugin_BT/PPObject",
                    "com.contiautomotive.PhonePlugin_BT"):
            self.assertIn(key, block, f"probe does not try {key}")

    def test_readout_self_test_is_green(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "phone_readout", REPO / "tools" / "phone_readout.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.assertEqual(mod.self_test(verbose=False), 0)

    def test_readout_reads_the_run12_shape_as_no_claim(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "phone_readout", REPO / "tools" / "phone_readout.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        log = (
            "NAC_TILE_PHONE_ACTIVATE id=com.contiautomotive.PhonePlugin_BT "
            "rc=0 reply=method return\n   int32 4\n"
            "NAC_PHONE_MOCK_SET_ACTIVATION active=1\n")
        got = mod.readout(log, None, has_frame=False)
        self.assertEqual(got["keys"]["verdict"], "KEY_NONE")
        self.assertEqual(got["forward"], "FORWARD_SEEN")
        self.assertEqual(got["verdict"], "NO-CLAIM")

    def test_readout_accepts_a_key_zero_frame_changed_run(self):
        import importlib.util, tempfile
        spec = importlib.util.spec_from_file_location(
            "phone_readout", REPO / "tools" / "phone_readout.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        log = (
            "NAC_TILE_PHONE_ACTIVATE try=1 key='/com/contiautomotive/Telephony/BtObject0' "
            "reqError=0\n"
            "NAC_TILE_PHONE_AGGREGATE try=1 key='k' activation=0 connection=2 type=1 "
            "list=[Pixel 7,2,1]\n"
            "NAC_PHONE_MOCK_SET_ACTIVATION active=1\n")
        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "summary.json").write_text(
                '{"detail": {"phone": {"pixels": 24110}}}')
            (Path(td) / "01-phone-open.png").write_bytes(b"not a png")
            got = mod.readout(log, Path(td))
        # An undecodable PNG is never a frame change: the pass rule fails closed.
        self.assertEqual(got["keys"]["verdict"], "KEY_ZERO")
        self.assertEqual(got["aggregate"]["verdict"], "AGGREGATE_NONEMPTY")
        self.assertEqual(got["frame"]["verdict"], "FRAME_UNAVAILABLE")
        self.assertEqual(got["verdict"], "NO-CLAIM")


if __name__ == "__main__":
    unittest.main(verbosity=2)
