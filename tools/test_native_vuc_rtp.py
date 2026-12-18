import tempfile
import unittest
from pathlib import Path

from native_vuc_rtp import (VUC_HOME_KEY_PAYLOAD, VUC_KEY_CHANNEL, decode,
                            frame, home_key_frame, trigger_vuc_home,
                            user_on_request)


class Peer(unittest.TestCase):
    def test_sync(self):
        for mode, suffix in [(1, "60"), (2, "01")]:
            packet = bytes.fromhex("aa aa 60 00 " + suffix)
            self.assertEqual(frame(96, crc_type=mode), packet)
            self.assertEqual(decode(packet, crc_type=mode), (96, b""))
            with self.assertRaises(ValueError):
                decode(packet, crc_type=3-mode)

    def test_lifecycle(self):
        payload = bytes.fromhex("01 02 02")
        for mode, check in [(1, "02"), (2, "41")]:
            packet = bytes.fromhex("aa aa 00 03 01 02 02 " + check)
            self.assertEqual(frame(0, payload, crc_type=mode), packet)
            self.assertTrue(user_on_request(decode(packet, crc_type=mode)[1]))
            for i in range(len(packet)):
                bad = bytearray(packet)
                bad[i] ^= 1
                with self.assertRaises(ValueError):
                    decode(bad, crc_type=mode)
        for data in ("c10000000000", "0102", "010201", "020202"):
            self.assertFalse(user_on_request(bytes.fromhex(data)))

    def test_wire_boot_and_ack(self):
        boot = bytearray.fromhex("c10000000000")
        boot[0] &= 0xbf  # ntw.ko rtp_write + 0x40
        self.assertEqual(frame(0, boot), bytes.fromhex("aaaa000681000000000087"))
        self.assertEqual(frame(32), bytes.fromhex("aaaa200020"))
        self.assertEqual(frame(1, bytes.fromhex("810302")), bytes.fromhex("aaaa010381030282"))
        for seq in range(32):
            self.assertEqual(decode(frame(32 | seq)), (32 | seq, b""))

    def test_home_key_frame_and_trigger(self):
        for seq in range(32):
            pkt = home_key_frame(seq)
            self.assertEqual(pkt[:4], bytes([0xAA, 0xAA, seq, 0x05]))
            self.assertEqual(pkt[4:9], VUC_HOME_KEY_PAYLOAD)
            self.assertEqual(pkt[4], VUC_KEY_CHANNEL)
            self.assertEqual(pkt[9], seq ^ 0x21)
            self.assertEqual(decode(pkt), (seq, VUC_HOME_KEY_PAYLOAD))
        with self.assertRaises(ValueError):
            home_key_frame(32)
        with tempfile.TemporaryDirectory() as tmp:
            trig = Path(tmp) / "vuc-home.trigger"
            trigger_vuc_home(trig, 1)
            self.assertEqual(trig.read_text(), "1\n")
            trigger_vuc_home(trig, 2)
            self.assertEqual(trig.read_text(), "2\n")
            with self.assertRaises(ValueError):
                trigger_vuc_home(trig, 0)
