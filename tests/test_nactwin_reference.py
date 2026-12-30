"""Offline vectors only. No guest, vehicle or network."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import carplay_phone_sim as sim
import nac_quick_buttons as buttons
import native_vuc_rtp as vuc
from protocols import cluster_can as cluster, nactwin_can_ref as can

hx = bytes.fromhex


class VucTests(unittest.TestCase):
    def test_audio(self):
        for name, request, reply in [
            ("beep", "610103", "210203"), ("engine_sound", "4b0101", "0b0201"),
            ("smps", "620104", "220204"), ("unmuted", "610400", None),
        ]:
            data = hx(request)
            self.assertEqual(vuc.encode_subchannel(name, data[2]), data)
            self.assertEqual(vuc.decode_subchannel(data), (name, data[2], False))
            self.assertEqual(vuc.subchannel_reply(data + bytes(2)), hx(reply) if reply else None)
            if reply:
                self.assertEqual(vuc.decode_subchannel(hx(reply)), (name, data[2], True))
                self.assertIsNone(vuc.subchannel_reply(hx(reply)))

    def test_system(self):
        for name, op, values in [
            ("app_mode", 2, (1, 2, 3, 48)), ("diagnosis", 4, (0, 56)),
            ("emergency_shutdown", 7, (0,)), ("popup", 11, (1, 135)),
            ("degraded", 16, (3,)), ("fast_shutdown", 17, (0,)),
        ]:
            for value in values:
                raw = bytes([1, op, value])
                self.assertEqual(vuc.encode_subchannel(name, value), raw)
                self.assertEqual(vuc.decode_subchannel(raw), (name, value, False))
        for bad in ("010204", "010b80", "011101", "6101", "4b0102"):
            with self.assertRaises(ValueError):
                vuc.decode_subchannel(hx(bad))

    def test_keys(self):
        self.assertEqual(list(vuc.EHnetFlux), list(range(44)))
        self.assertEqual(list(vuc.EPressType), list(range(17)))
        self.assertEqual(vuc.key3_record(vuc.EHnetFlux.MENU, vuc.EPressType.SP),
                         (0x33, hx("05012405")))
        for key in vuc.EHnetFlux:
            for press in vuc.EPressType:
                self.assertEqual(vuc.decode_key3(*vuc.key3_record(key, press)), (key, press))
        self.assertEqual((buttons.LONG_PRESS_MS, buttons.VERY_LONG_PRESS_MS,
                          buttons.VERY_VERY_LONG_PRESS_MS), (2000, 4000, 8000))


class CanTests(unittest.TestCase):
    def test_audio(self):
        decode = lambda data: cluster.decode(0x328, data)
        self.assertEqual(decode(hx("0009240a"))["frequency_khz"], 101700)
        self.assertEqual(decode(hx("1009") + b"Ada")["calls"], 2)
        media = decode(hx("27000002ffff") + b"USB\0junk")
        self.assertEqual((media["track"], media["total"], media["title"]), (2, None, "USB"))
        self.assertEqual(decode(hx("30"))["source"], "clear")
        self.assertEqual(decode(hx("4c") + bytes(6))["kind"], "CarPlay")
        with self.assertRaises(ValueError):
            decode(hx("40"))

    def test_navigation(self):
        nav = cluster.decode(0x169, hx("8200000004500000"))
        self.assertEqual((nav["picto"], nav["arrival_km"], nav["distance_m"]), (2, 4, 2534000))
        self.assertIsNone(cluster.decode(0x169, bytes([255])*8)["eta"])
        speed = cluster.decode(0x1e9, hx("5000080000000000"))
        self.assertEqual((speed["limit_kmh"], speed["authorized"]), (80, True))
        road = cluster.decode(0x129, b"HRV" + hx("0102426800"))
        self.assertEqual((road["country"], road["lanes"], road["opposite_lanes"]), ("HRV", 3, 1))

    def test_settings(self):
        self.assertEqual(len(can.ASYMMETRIC), 4)
        for key, fitted, current, requested in [
            ("hands_free_tailgate", 37, 1, 4), ("hands_free_lock", 39, 32, 2),
            ("attention_alert", 40, 16, 1), ("speed_advisor", 36, 2, 8),
        ]:
            self.assertIn(key, can.ASYMMETRIC)
            for cid, expected in [(0x361, (1 << 63) | (1 << (63-fitted))),
                                  (0x260, (1 << 50) | current << 8),
                                  (0x15B, (1 << 50) | requested << 8)]:
                raw = expected.to_bytes(8, "big")
                self.assertEqual(can.encode(cid, **{key: 1}), raw)
                self.assertEqual(can.decode(cid, raw)[key], 1)
        self.assertEqual(can.decode(0x15b, bytes(8)), {"available": 0})

    def test_climate(self):
        self.assertEqual(can.decode(0xf6, bytes(6)+b"\x79\0")["outside_c"], 20.5)
        for cid, raw, fields in [
            (0x350, "0100004c0d354500", dict(profile=1, mono=1, left=12, right=13,
                                           intake=3, fan=5, driver=4, passenger=5)),
            (0x3d0, "0000000200000000", dict(rear=2)),
        ]:
            self.assertEqual(can.encode(cid, **fields), hx(raw))
            self.assertTrue(fields.items() <= can.decode(cid, hx(raw)).items())
        with self.assertRaises(ValueError):
            can.encode(0x350, fan=16)

    def test_catalogue(self):
        key = "ERG_OVIP_SSW_TELECODING_FCT_NAV"
        result = can.cross_check([key])
        self.assertTrue(result["navigation"][key])
        self.assertFalse(any(result["audio"].values()))


class PhoneTests(unittest.TestCase):
    def test_ncm(self):
        frame = bytes(range(60))
        block = sim.ncm_block(frame, 7)
        self.assertEqual(block[:8], b"NCMH\x0c\0\x07\0")
        self.assertEqual(sim.unpack_ncm(block), (7, frame))
        with self.assertRaises(ValueError):
            sim.unpack_ncm(block[:-1])

    def test_rtsp(self):
        phone = sim.Phone()
        with self.assertRaises(ValueError):
            phone.network_event("tcp_connected")
        phone.advance("ncm_notifications")
        phone.network_event("tcp_connected")
        self.assertEqual(phone.network_event("rtsp_probe"), sim.rtsp_auth_probe())
        self.assertEqual(phone.network, sim.NetworkStage.RTSP_AUTH_REQUIRED)
        with self.assertRaises(ValueError):
            phone.network_event("auth_success")

    def test_milestones(self):
        phone = sim.Phone()
        with self.assertRaises(ValueError):
            phone.advance("iap2_syn_ack")
        phone.advance("ncm_notifications")
        syn = phone.advance("iap2_syn")
        self.assertEqual(sim.unpack_iap2(syn)[0], 128)
        with self.assertRaises(ValueError):
            sim.unpack_iap2(syn[:-1] + bytes([syn[-1] ^ 1]))
        self.assertEqual(sim.unpack_iap2(phone.advance("iap2_syn_ack")), (64, 0, 0, 0, b""))
        self.assertEqual(phone.stage, sim.Stage.AUTH_REQUIRED)
        with self.assertRaises(PermissionError):
            phone.advance("auth_success")
        self.assertTrue(sim.rtsp_auth_probe().startswith(b"POST /auth-setup RTSP/1.0\r\n"))
