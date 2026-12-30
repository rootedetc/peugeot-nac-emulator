"""Offline tests for the CarPlay focus responder and VUC subchannel acks.

No QEMU, no D-Bus daemon, no network, no firmware bytes.
"""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import carplay_focus_responder as focus  # noqa: E402
import carplay_phone_sim as sim  # noqa: E402
import native_vuc_rtp as vuc  # noqa: E402

HARNESS = ROOT / "tools" / "carplay-wireless-harness"
HX = bytes.fromhex


def load_harness_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


focus_hook = load_harness_module("carplay_focus_hook", HARNESS / "focus_hook.py")


class FocusValueTests(unittest.TestCase):
    def test_generic_focus_response_mapping(self):
        for kind, value, mapped in [
            ("Video", 4, 4), ("Video", 2, 2),
            ("Audio", 4, 3), ("Audio", 2, 2),
            ("Navigation", 4, 3), ("navigation", 0, 0),
        ]:
            method, signature, args = focus.focus_reply(kind, value, "phone")
            canonical = {"navigation": "Navigation"}.get(kind, kind)
            self.assertEqual(method, f"set{canonical}Focus")
            self.assertEqual(signature, "sii")
            self.assertEqual(args, ("phone", mapped, 1))
            self.assertEqual(focus.map_focus_value(kind, value), mapped)
        with self.assertRaises(focus.FocusError):
            focus.focus_reply("Other", 1, "phone")
        for kind in focus.FOCUS_KINDS:
            for bad in (-1, 5, True, "1", 1.0):
                with self.assertRaises(focus.FocusError):
                    focus.map_focus_value(kind, bad)
            for bad_device in ("", "a\x00b", 7):
                with self.assertRaises(focus.FocusError):
                    focus.focus_reply(kind, 1, bad_device)


class DbusShapingTests(unittest.TestCase):
    def test_shaped_method_call_fields_and_roundtrip(self):
        message = focus.shape_focus_call("Audio", 4, "phone")
        self.assertEqual(message.message_type, "method_call")
        self.assertEqual(message.member, "setAudioFocus")
        self.assertEqual(message.signature, "sii")
        self.assertEqual(message.body, ("phone", 3, 1))
        self.assertEqual(message.destination, focus.DEFAULT_DESTINATION)
        self.assertEqual(message.path, focus.DEFAULT_PATH)
        self.assertEqual(message.interface, focus.DEFAULT_INTERFACE)
        self.assertIsNone(message.error_name)
        self.assertEqual(focus.DBusMessage.from_dict(message.to_dict()), message)
        self.assertEqual(message.to_dict()["body"], ["phone", 3, 1])

        wire = message.encode_body()
        self.assertEqual(focus.decode_body("sii", wire), ("phone", 3, 1))
        self.assertEqual(focus.encode_body("sii", ("phone", 3, 1)), wire)
        self.assertIn(b"phone\x00", wire)
        # The int32 fields are little-endian and 4-byte aligned.
        self.assertEqual(wire[-8:], (3).to_bytes(4, "little") + (1).to_bytes(4, "little"))

    def test_shaped_replies_and_errors(self):
        reply = focus.shape_method_return()
        self.assertEqual((reply.message_type, reply.member, reply.signature,
                          reply.body), ("method_return", "", "", ()))
        error = focus.shape_error(focus.AUTH_ERROR_NAME, "auth required")
        self.assertEqual(error.message_type, "error")
        self.assertEqual(error.error_name, focus.AUTH_ERROR_NAME)
        self.assertEqual(error.signature, "s")
        self.assertEqual(error.body, ("auth required",))
        self.assertEqual(focus.decode_body("s", error.encode_body()),
                         ("auth required",))
        signal = focus.shape_signal("focusChanged", "si", ("Audio", 3))
        self.assertEqual(signal.message_type, "signal")
        self.assertEqual(signal.member, "focusChanged")
        self.assertEqual(signal.body, ("Audio", 3))

    def test_dbus_message_validation_rejects_bad_shapes(self):
        with self.assertRaises(focus.FocusError):
            focus.DBusMessage("bogus", member="setVideoFocus")
        with self.assertRaises(focus.FocusError):
            focus.DBusMessage("method_call", member="9bad")
        with self.assertRaises(focus.FocusError):
            focus.DBusMessage("method_call", member="ok", path="relative",
                              destination=focus.DEFAULT_DESTINATION)
        with self.assertRaises(focus.FocusError):
            focus.DBusMessage("method_call", member="ok", destination="bad name")
        with self.assertRaises(focus.FocusError):
            focus.DBusMessage("method_call", member="ok", interface="nodot")
        with self.assertRaises(focus.FocusError):
            focus.DBusMessage("method_call", member="ok", signature="sii",
                              body=("only-one",))
        with self.assertRaises(focus.FocusError):
            focus.DBusMessage("method_call", member="ok", signature="z", body=())
        with self.assertRaises(focus.FocusError):
            focus.DBusMessage("error")
        with self.assertRaises(focus.FocusError):
            focus.DBusMessage("method_call", member="ok", error_name="a.b")
        self.assertEqual(focus.encode_body("uib", (7, -2, True)),
                         focus.encode_body("uib", (7, -2, 1)))
        self.assertEqual(focus.decode_body("uib", focus.encode_body("uib", (7, -2, True))),
                         (7, -2, True))
        for bad_sig, bad_body in [("s", ("a\x00b",)), ("i", (2**40,)),
                                  ("u", (-1,)), ("b", (2,)), ("i", (True,))]:
            with self.assertRaises(focus.FocusError):
                focus.encode_body(bad_sig, bad_body)
        for bad_data in (b"\x01", b"\x05\0\0\0ab", b"\x01\0\0\0a\0\0\0",
                         b"\x02\0\0\0\0\0\0\0"):
            with self.assertRaises(focus.FocusError):
                focus.decode_body("s", bad_data)
        with self.assertRaises(focus.FocusError):
            focus.decode_body("b", b"\x02\0\0\0")

    def test_dbus_send_argv_is_offline_planning_only(self):
        message = focus.shape_focus_call("Video", 1, "phone",
                                         destination="com.example.Bus",
                                         path="/com/example/Focus",
                                         interface="com.example.Focus")
        self.assertEqual(focus.dbus_send_argv(message), [
            "--system", "--print-reply", "--dest=com.example.Bus",
            "/com/example/Focus", "com.example.Focus.setVideoFocus",
            "string:phone", "int32:1", "int32:1"])
        with self.assertRaises(focus.FocusError):
            focus.dbus_send_argv(focus.shape_method_return())


class FocusStateMachineTests(unittest.TestCase):
    def test_focus_transitions_are_independent_and_idempotent(self):
        responder = focus.FocusResponder(device="head-unit")
        self.assertEqual(responder.phase, focus.FocusPhase.READY)
        self.assertFalse(responder.is_blocked)
        for kind in focus.FOCUS_KINDS:
            self.assertEqual(responder.current(kind), {
                "value": 0, "device": None, "requested": None, "active": False})

        first = responder.transition("Video", 1, "phone")
        self.assertTrue(first.changed)
        self.assertTrue(first.active)
        self.assertEqual((first.previous_value, first.current_value), (0, 1))
        self.assertEqual(first.current_device, "phone")
        self.assertEqual(first.message.member, "setVideoFocus")
        self.assertEqual(responder.current("Video")["value"], 1)

        duplicate = responder.transition("Video", 1, "phone")
        self.assertFalse(duplicate.changed)
        self.assertEqual(responder.current("Video")["device"], "phone")

        # Audio request value 4 is mapped to 3; it does not disturb video.
        audio = responder.transition("Audio", 4, "phone")
        self.assertEqual((audio.requested, audio.mapped, audio.current_value),
                         (4, 3, 3))
        self.assertEqual(responder.current("Video")["value"], 1)

        nav = responder.transition("Navigation", 2, "phone")
        self.assertEqual(nav.current_value, 2)
        self.assertEqual(responder.current("Navigation")["device"], "phone")

        switch = responder.transition("Video", 1, "other-phone")
        self.assertTrue(switch.changed)
        self.assertEqual(switch.current_device, "other-phone")
        self.assertEqual(switch.previous_device, "phone")

        released = responder.transition("Video", 0, "other-phone")
        self.assertTrue(released.changed)
        self.assertFalse(released.active)
        self.assertIsNone(released.current_device)
        self.assertEqual(released.message.body, ("other-phone", 0, 1))
        self.assertEqual(responder.current("Video")["value"], 0)
        self.assertFalse(responder.transition("Video", 0, "other-phone").changed)
        self.assertEqual(len(responder.history), 7)
        self.assertEqual(responder.history[-1].to_dict()["kind"], "Video")

        self.assertEqual(responder.request("Audio", 0).member, "setAudioFocus")
        self.assertEqual(responder.release("Navigation").body,
                         ("head-unit", 0, 1))
        self.assertEqual(responder.respond("Video", 1), responder.history[-1].message)

    def test_invalid_requests_do_not_mutate_state(self):
        responder = focus.FocusResponder()
        for kind, value, device in [("Other", 1, "phone"),
                                    ("Video", 9, "phone"),
                                    ("Video", True, "phone"),
                                    ("Video", 1, "")]:
            with self.assertRaises(focus.FocusError):
                responder.request(kind, value, device)
            self.assertEqual(responder.history, [])
        snap = responder.snapshot()
        for slot in snap["focus"].values():
            self.assertEqual(slot["value"], 0)
            self.assertFalse(slot["active"])

    def test_inbound_dbus_calls_return_shaped_replies(self):
        responder = focus.FocusResponder()
        call = focus.shape_focus_call("Audio", 4, "phone",
                                      destination="local.Bus", interface="local.Focus")
        # Inbound call uses the same method/signature/args shape.
        inbound = focus.shape_method_call("setAudioFocus", "sii",
                                          ("phone", 4, 1),
                                          destination=None, path=None,
                                          interface=focus.DEFAULT_INTERFACE)
        reply = responder.handle_call(inbound)
        self.assertEqual(reply.message_type, "method_return")
        self.assertEqual(responder.current("Audio")["value"], 3)
        self.assertEqual(responder.current("Audio")["requested"], 4)

        wrong_sig = focus.shape_method_call(
            "setVideoFocus", "si", ("phone", 1),
            destination=None, path=None, interface=focus.DEFAULT_INTERFACE)
        err = responder.handle_call(wrong_sig)
        self.assertEqual((err.message_type, err.error_name),
                         ("error", focus.INVALID_ARGS_ERROR_NAME))
        unknown = focus.shape_method_call(
            "bogus", "sii", ("phone", 1, 1),
            destination=None, path=None, interface=focus.DEFAULT_INTERFACE)
        self.assertEqual(responder.handle_call(unknown).error_name,
                         focus.UNKNOWN_METHOD_ERROR_NAME)
        self.assertEqual(responder.handle_call("not a message").error_name,
                         focus.INVALID_ARGS_ERROR_NAME)
        dict_reply = responder.handle_call({
            "message_type": "method_call", "member": "setVideoFocus",
            "signature": "sii", "body": ["phone", 1, 1],
            "interface": focus.DEFAULT_INTERFACE})
        self.assertEqual(dict_reply.message_type, "method_return")
        self.assertEqual(call.member, "setAudioFocus")

    def test_explicit_stop_refuses_focus(self):
        responder = focus.FocusResponder()
        responder.stop("operator stop")
        self.assertTrue(responder.is_blocked)
        with self.assertRaises(focus.ResponderStoppedError):
            responder.request("Video", 1)
        reply = responder.handle_call(focus.shape_method_call(
            "setVideoFocus", "sii", ("phone", 1, 1), destination=None,
            path=None, interface=focus.DEFAULT_INTERFACE))
        self.assertEqual((reply.message_type, reply.error_name),
                         ("error", focus.STOPPED_ERROR_NAME))
        self.assertEqual(responder.history, [])


class AuthBoundaryTests(unittest.TestCase):
    def test_phone_sim_iap2_auth_boundary_freezes_responder(self):
        phone = sim.Phone()
        responder = focus.FocusResponder()
        focus.bind_phone(phone, responder)
        self.assertIs(phone._focus_responder, responder)
        self.assertEqual(responder.phase, focus.FocusPhase.READY)
        # Focus can be tracked before authentication exists.
        self.assertEqual(responder.request("Video", 1).member, "setVideoFocus")
        before = responder.snapshot()

        phone.advance("ncm_notifications")
        self.assertEqual(responder.phone_stage, "NCM_READY")
        self.assertEqual(responder.request("Audio", 2).member, "setAudioFocus")
        phone.advance("iap2_syn")
        self.assertEqual(responder.phone_stage, "IAP2_LINK")
        self.assertEqual(responder.request("Navigation", 1).member,
                         "setNavigationFocus")

        phone.advance("iap2_syn_ack")
        self.assertEqual(phone.stage, sim.Stage.AUTH_REQUIRED)
        self.assertEqual(responder.phase, focus.FocusPhase.AUTH_REQUIRED)
        self.assertTrue(responder.is_blocked)
        self.assertIn("iAP2", responder.stop_reason)
        frozen = responder.snapshot()
        self.assertEqual(frozen["focus"], {
            k: responder.current(k) for k in focus.FOCUS_KINDS})
        before_history = len(responder.history)

        with self.assertRaises(focus.AuthBoundaryError) as ctx:
            responder.request("Video", 0)
        self.assertIsInstance(ctx.exception, PermissionError)
        self.assertEqual(responder.phase, focus.FocusPhase.AUTH_REQUIRED)
        self.assertEqual(len(responder.history), before_history)
        self.assertEqual(responder.snapshot()["focus"], frozen["focus"])
        self.assertNotEqual(before["focus"], frozen["focus"])

        # An inbound call at the boundary gets an error, never a fake return.
        reply = responder.handle_call(focus.shape_method_call(
            "setVideoFocus", "sii", ("phone", 1, 1), destination=None,
            path=None, interface=focus.DEFAULT_INTERFACE))
        self.assertEqual((reply.message_type, reply.error_name),
                         ("error", focus.AUTH_ERROR_NAME))
        self.assertEqual(len(responder.history), before_history)
        with self.assertRaises(PermissionError):
            phone.advance("auth_success")

    def test_phone_sim_rtsp_auth_boundary_and_observer_hook(self):
        responder = focus.FocusResponder()
        phone = sim.Phone(focus_responder=responder)
        self.assertIs(phone._focus_responder, responder)
        phone.advance("ncm_notifications")
        self.assertEqual(phone.network, sim.NetworkStage.NCM)
        self.assertEqual(responder.phase, focus.FocusPhase.READY)
        phone.network_event("tcp_connected")
        self.assertEqual(responder.phone_network, "TCP")
        probe = phone.network_event("rtsp_probe")
        self.assertEqual(probe, sim.rtsp_auth_probe())
        self.assertEqual(phone.network, sim.NetworkStage.RTSP_AUTH_REQUIRED)
        self.assertEqual(responder.phase, focus.FocusPhase.AUTH_REQUIRED)
        self.assertIn("RTSP", responder.stop_reason)
        with self.assertRaises(focus.AuthBoundaryError):
            responder.request("Audio", 1)

    def test_sync_from_phone_is_fail_closed_for_any_auth_state(self):
        class FakePhone:
            stage = "USB"
            network = "DOWN"

        responder = focus.FocusResponder()
        fake = FakePhone()
        responder.bind_phone(fake)
        self.assertEqual(responder.phase, focus.FocusPhase.READY)
        responder.request("Video", 1)
        fake.stage = "AUTH_REQUIRED"
        responder.sync_from_phone(fake)
        self.assertTrue(responder.is_blocked)
        fake2 = FakePhone()
        fake2.network = "RTSP_AUTH_REQUIRED"
        responder2 = focus.FocusResponder()
        responder2.sync_from_phone(fake2)
        self.assertTrue(responder2.is_blocked)

    def test_harness_probe_auth_boundary_and_reachable_200(self):
        responder = focus.FocusResponder()
        ok = responder.apply_harness_probe({
            "rtsp": {"responded": True, "info_status": "RTSP/1.0 200 OK",
                     "raw_response": "RTSP/1.0 200 OK\r\nCSeq: 1\r\n\r\n"}})
        self.assertEqual((ok["reachable"], ok["status_code"],
                          ok["auth_required"]), (True, 200, False))
        self.assertEqual(responder.phase, focus.FocusPhase.READY)
        self.assertEqual(responder.request("Video", 1).member, "setVideoFocus")

        probe_401 = {
            "verdict": "pass",
            "rtsp": {
                "responded": True,
                "info_status": "RTSP/1.0 401 Unauthorized",
                "raw_response": "RTSP/1.0 401 Unauthorized\r\n"
                                "WWW-Authenticate: Basic realm=\"AirPlay\"\r\n\r\n",
            },
        }
        outcome = responder.apply_harness_probe(probe_401)
        self.assertTrue(outcome["auth_required"])
        self.assertEqual(outcome["reason"], "rtsp-auth-required")
        self.assertTrue(responder.is_blocked)
        with self.assertRaises(focus.AuthBoundaryError):
            responder.request("Audio", 1)
        reply = responder.handle_call(focus.shape_method_call(
            "setAudioFocus", "sii", ("phone", 1, 1), destination=None,
            path=None, interface=focus.DEFAULT_INTERFACE))
        self.assertEqual(reply.error_name, focus.AUTH_ERROR_NAME)

    def test_harness_probe_text_and_json_inputs(self):
        text = ("  RTSP/1.0 200 OK\n"
                "  Server: AirTunes/1\n")
        outcome = focus.classify_harness_probe(text)
        self.assertEqual((outcome["reachable"], outcome["status_code"],
                          outcome["auth_required"]), (True, 200, False))
        outcome = focus.classify_harness_probe(
            "RTSP/1.0 403 Forbidden\r\nContent-Length: 0\r\n")
        self.assertTrue(outcome["auth_required"])
        outcome = focus.classify_harness_probe(
            '{"rtsp": {"responded": true, "info_status": "RTSP/1.0 407 Proxy Authentication Required"}}')
        self.assertTrue(outcome["auth_required"])
        outcome = focus.classify_harness_probe({"verdict": "absent"})
        self.assertFalse(outcome["reachable"])
        self.assertFalse(outcome["auth_required"])
        # WWW-Authenticate alone is also an auth boundary.
        outcome = focus.classify_harness_probe(
            "RTSP/1.0 200 OK\r\nWWW-Authenticate: Digest\r\n")
        self.assertTrue(outcome["auth_required"])

    def test_harness_hook_plan_and_cli(self):
        probe_401 = {
            "rtsp": {"responded": True,
                     "info_status": "RTSP/1.0 401 Unauthorized",
                     "raw_response": "RTSP/1.0 401 Unauthorized\r\n"
                                     "WWW-Authenticate: Basic\r\n"}}
        responder, outcome = focus_hook.responder_from_probe(probe_401)
        self.assertTrue(outcome["auth_required"])
        self.assertTrue(responder.is_blocked)
        plan = focus_hook.plan_from_probe(
            probe_401, focus_requests=[("Video", 1), ("Audio", 4)])
        self.assertTrue(plan["state"]["blocked"])
        self.assertEqual(plan["calls"], [])

        ok_plan = focus_hook.plan_from_probe(
            {"rtsp": {"responded": True, "info_status": "RTSP/1.0 200 OK"}},
            device="phone", focus_requests=[("Video", 1), ("Audio", 4)])
        self.assertFalse(ok_plan["state"]["blocked"])
        self.assertEqual([call["member"] for call in ok_plan["calls"]],
                         ["setVideoFocus", "setAudioFocus"])
        self.assertEqual([call["body"] for call in ok_plan["calls"]],
                         [["phone", 1, 1], ["phone", 3, 1]])

        with tempfile.TemporaryDirectory() as tmp:
            probe_path = Path(tmp) / "probe.json"
            probe_path.write_text(json.dumps(probe_401), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(HARNESS / "focus_hook.py"),
                 "--probe", str(probe_path), "--json"],
                capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads(result.stdout)
            self.assertTrue(data["state"]["blocked"])
            self.assertEqual(data["calls"], [])
            strict = subprocess.run(
                [sys.executable, str(HARNESS / "focus_hook.py"),
                 "--probe", str(probe_path), "--json", "--require-ready"],
                capture_output=True, text=True, timeout=30)
            self.assertEqual(strict.returncode, 3, strict.stderr)


class VucSubchannelAckTests(unittest.TestCase):
    def test_aud_beep_mute_encoding_decoding(self):
        for level in (0, 1, 0x7f, 0xff):
            request = vuc.encode_subchannel("beep", level)
            self.assertEqual(request, HX(f"61 01 {level:02x}"))
            self.assertEqual(vuc.decode_subchannel(request),
                             ("beep", level, False))
            reply = vuc.aud_ack(request)
            self.assertEqual(reply, HX(f"21 02 {level:02x}"))
            self.assertEqual(vuc.decode_subchannel(reply),
                             ("beep", level, True))
            self.assertIsNone(vuc.aud_ack(reply))
            self.assertEqual(vuc.vuc_ack("aud", request), reply)
            self.assertEqual(vuc.vuc_ack(vuc.VUC_AUD_ACK_ID, request), reply)
            self.assertEqual(vuc.subchannel_reply(request), reply)

        mute = vuc.encode_subchannel("unmuted", 0)
        self.assertEqual(mute, HX("61 04 00"))
        self.assertEqual(vuc.encode_subchannel("unmuted", 1), HX("61 04 01"))
        self.assertEqual(vuc.decode_subchannel(mute), ("unmuted", 0, False))
        self.assertIsNone(vuc.aud_ack(mute))
        self.assertIsNone(vuc.subchannel_reply(mute))
        # Zero-padded device writes are accepted like decode_subchannel.
        self.assertEqual(vuc.aud_ack(HX("61 01 03 00 00")), HX("21 02 03"))
        for bad in ("61010300ff", "6104ff", "6101", "610103ff", "", "zz"):
            with self.subTest(bad=bad):
                data = HX(bad) if bad != "zz" else b"zz"
                with self.assertRaises(ValueError):
                    vuc.aud_ack(data)

    def test_engsnd_and_rad_acks(self):
        for on in (0, 1):
            request = vuc.encode_subchannel("engine_sound", on)
            self.assertEqual(request, HX(f"4b 01 {on:02x}"))
            self.assertEqual(vuc.decode_subchannel(request),
                             ("engine_sound", on, False))
            reply = vuc.engsnd_ack(request)
            self.assertEqual(reply, HX(f"0b 02 {on:02x}"))
            self.assertEqual(vuc.decode_subchannel(reply),
                             ("engine_sound", on, True))
            self.assertEqual(vuc.encode_subchannel("engine_sound", on,
                                                   response=True), reply)
            self.assertIsNone(vuc.engsnd_ack(reply))
            self.assertEqual(vuc.vuc_ack("engsnd", request), reply)
            self.assertEqual(vuc.vuc_ack(vuc.VUC_ENGSND_ACK_ID, request), reply)
        for bad in (HX("4b 01 02"), HX("4b 01 ff"), HX("4b 02 01")):
            with self.assertRaises(ValueError):
                vuc.engsnd_ack(bad)

        for cfg in (0, 1, 4, 0xaa, 0xff):
            request = vuc.encode_subchannel("smps", cfg)
            self.assertEqual(request, HX(f"62 01 {cfg:02x}"))
            self.assertEqual(vuc.decode_subchannel(request),
                             ("smps", cfg, False))
            reply = vuc.rad_ack(request)
            self.assertEqual(reply, HX(f"22 02 {cfg:02x}"))
            self.assertEqual(vuc.decode_subchannel(reply),
                             ("smps", cfg, True))
            self.assertIsNone(vuc.rad_ack(reply))
            self.assertEqual(vuc.vuc_ack("rad", request), reply)
            self.assertEqual(vuc.vuc_ack(vuc.VUC_RAD_ACK_ID, request), reply)
            self.assertEqual(vuc.subchannel_reply(request), reply)
        for bad in (HX("62 01"), HX("62 02 01"), HX("62010400ff")):
            with self.assertRaises(ValueError):
                vuc.rad_ack(bad)

    def test_groups_are_isolated_and_responder_is_opt_in(self):
        beep = HX("61 01 05")
        eng = HX("4b 01 01")
        smps = HX("62 01 04")
        with self.assertRaises(ValueError):
            vuc.aud_ack(eng)
        with self.assertRaises(ValueError):
            vuc.engsnd_ack(beep)
        with self.assertRaises(ValueError):
            vuc.rad_ack(beep)
        with self.assertRaises(ValueError):
            vuc.vuc_ack("nope", beep)
        with self.assertRaises(ValueError):
            vuc.vuc_ack(True, beep)
        responder = vuc.VucSubchannelResponder(("aud", "rad"))
        self.assertEqual(responder.devices, ("aud", "rad"))
        self.assertEqual(responder.respond("aud", beep), HX("21 02 05"))
        self.assertEqual(responder.respond(vuc.VUC_RAD_ACK_ID, smps),
                         HX("22 02 04"))
        with self.assertRaises(ValueError):
            responder.respond("engsnd", eng)
        with self.assertRaises(ValueError):
            vuc.VucSubchannelResponder(())
        # Existing generic helper behavior stays intact.
        self.assertEqual(vuc.subchannel_reply(beep), HX("21 02 05"))
        self.assertIsNone(vuc.subchannel_reply(HX("61 04 00")))
        self.assertEqual(vuc.vuc_ack_device("AUD"), "aud")
        self.assertEqual(vuc.vuc_ack_device(0x22), "rad")
        with self.assertRaises(ValueError):
            vuc.vuc_ack_device(33.0)


if __name__ == "__main__":
    unittest.main()
