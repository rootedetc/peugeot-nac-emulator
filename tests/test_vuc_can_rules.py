"""Offline unit tests for tools/vuc_can_rules.py and 0x02/0x42 header handling."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import native_vuc_rtp as rtp
import vuc_can_rules as rules


class TxValidationTests(unittest.TestCase):
    def test_allowed_single_frame_pads_to_8_bytes(self):
        msg = bytes.fromhex("42 01 03 64 02 ab cd")
        can_id, data, reason = rules.check_tx_message(msg)
        self.assertEqual(can_id, 0x364)
        self.assertEqual(data, bytes.fromhex("ab cd 00 00 00 00 00 00"))
        self.assertIsNone(reason)

    def test_0db_allowed_on_44_refused_on_42(self):
        msg = bytes.fromhex("42 01 00 db 01 05")
        self.assertIsNone(rules.check_tx_message(msg, allow_0db=True)[2])
        with self.assertRaises(rules.VucRefusedError):
            rules.check_tx_message(msg, allow_0db=False)

    def test_vuc_owned_and_unlisted_refused_in_strict_permitted_in_open(self):
        for bad_id in (0x268, 0x3F1, 0x4A4, 0x524, 0x5E4):
            msg = b"\x42\x01" + bad_id.to_bytes(2, "big") + b"\x08" + bytes(8)
            with self.assertRaises(rules.VucRefusedError):
                rules.check_tx_message(msg, strict=True)
            can_id, data, reason = rules.check_tx_message(msg, strict=False)
            self.assertEqual(can_id, bad_id)
            self.assertEqual(len(data), 8)
            self.assertIsNotNone(reason)

    def test_long_isotp_and_timestamped_rules(self):
        payload = bytes(range(20))
        ok = b"\x42\x02" + (0x328).to_bytes(2, "big") + bytes((len(payload),)) + payload
        self.assertEqual(rules.check_tx_message(ok), (0x328, payload, None))

        bad_id = b"\x42\x02" + (0x123).to_bytes(2, "big") + b"\x01\xaa"
        with self.assertRaises(rules.VucRefusedError):
            rules.check_tx_message(bad_id)

        too_long = b"\x42\x02" + (0x328).to_bytes(2, "big") + bytes((247,)) + bytes(247)
        with self.assertRaises(rules.VucRefusedError):
            rules.check_tx_message(too_long)

        for timed_type in (0x03, 0x04):
            with self.assertRaises(rules.VucRefusedError):
                rules.check_tx_message(bytes((0x42, timed_type, 0x03, 0x64, 0x00)))

    def test_rx_header_rejected_for_tx(self):
        rx_like = bytes.fromhex("02 01 03 64 01 aa")
        with self.assertRaises(rules.VucRefusedError):
            rules.check_tx_message(rx_like)
        with self.assertRaises(ValueError):
            rtp.parse_can_packet(rx_like, direction="tx")
        self.assertEqual(rtp.parse_can_packet(rx_like, direction="rx"), (0x364, b"\xaa"))
        self.assertEqual(rtp.parse_can_packet(rx_like, direction="any"), (0x364, b"\xaa"))


class RxFilterTests(unittest.TestCase):
    def test_on_change_always_and_timed_frames(self):
        t = [0.0]
        f = rules.RxFilter(strict=True, clock=lambda: t[0])

        # 0x350 is length 8, not TIMED, not ALWAYS
        first = f.receive(0x350, b"\x01" + bytes(7), now=0.0)
        self.assertEqual(first[:5], bytes.fromhex("02 01 03 50 08"))
        self.assertIsNone(f.receive(0x350, b"\x01" + bytes(7), now=0.5))
        changed = f.receive(0x350, b"\x02" + bytes(7), now=1.0)
        self.assertEqual(changed[:5], bytes.fromhex("02 01 03 50 08"))

        # 0x0F6 is TIMED and ALWAYS
        timed1 = f.receive(0x0F6, b"\x0e" + bytes(7), now=1.0)
        self.assertEqual(timed1[:2], b"\x02\x03")
        self.assertEqual(int.from_bytes(timed1[2:6], "big"), 1000)
        self.assertEqual(int.from_bytes(timed1[6:8], "big"), 0x0F6)
        timed2 = f.receive(0x0F6, b"\x0e" + bytes(7), now=1.5)
        self.assertIsNotNone(timed2)
        self.assertEqual(int.from_bytes(timed2[2:6], "big"), 1500)

        # Length trimming (0x1D0 is 1 byte)
        short_frame = f.receive(0x1D0, b"\xab\xcd\xef", now=2.0)
        self.assertEqual(short_frame, bytes.fromhex("02 01 01 d0 01 ab"))

    def test_timeout_defaults_and_kept_masks(self):
        f = rules.RxFilter(strict=True, clock=lambda: 0.0)
        # 0x350 keeps mask 0300001f1f0f0f00
        f.receive(0x350, bytes.fromhex("ff ff ff ff ff ff ff ff"), now=0.0)
        f.receive(0x036, b"\x01" * 8, now=0.0)  # unwatched

        self.assertEqual(f.poll_timeouts(now=5.0), [])
        timed_out = f.poll_timeouts(now=5.1)
        self.assertEqual(len(timed_out), 1)
        can_id, msg = timed_out[0]
        self.assertEqual(can_id, 0x350)
        self.assertEqual(msg[:5], bytes.fromhex("02 81 03 50 08"))
        self.assertEqual(msg[5:], bytes.fromhex("03 00 00 1f 1f 0f 0f 00"))
        # Emitted only once
        self.assertEqual(f.poll_timeouts(now=6.0), [])

    def test_stop_resume_and_permissive_mode(self):
        f = rules.RxFilter(strict=True, clock=lambda: 0.0)
        f.stop(0x350)
        self.assertIsNone(f.receive(0x350, b"\x01" * 8, now=0.0))
        f.resume(0x350)
        self.assertIsNotNone(f.receive(0x350, b"\x01" * 8, now=0.1))

        p = rules.RxFilter(strict=False, clock=lambda: 0.0)
        self.assertIsNotNone(p.receive(0x7FE, b"\xaa\xbb", now=0.0))
        self.assertIsNotNone(p.receive(0x7FE, b"\xaa\xbb", now=0.1))
        self.assertEqual(p.poll_timeouts(now=100.0), [])

    def test_vuc_bridge_send_can_defaults_to_02_rx_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            q = Path(tmp) / "queue.hex"
            bridge = rtp.VucBridge(queue=q)
            sent = bridge.send_can(0x350, b"\x01\x02")
            _ctrl, payload = rtp.decode(sent)
            can_pkt = rtp.channel_payload_to_can(payload)
            self.assertEqual(can_pkt[:2], b"\x02\x01")
            self.assertEqual(rtp.parse_can_packet(can_pkt, direction="rx"), (0x350, b"\x01\x02"))
            # Explicit TX header override still works.
            sent_tx = bridge.send_can(0x364, b"\x80", header=rtp.VUC_CAN_TX_HEADER)
            can_tx = rtp.channel_payload_to_can(rtp.decode(sent_tx)[1])
            self.assertEqual(can_tx[:2], b"\x42\x01")

    def test_cli_dump_tables_and_check_tx(self):
        import io
        from contextlib import redirect_stdout, redirect_stderr

        buf = io.StringIO()
        with redirect_stdout(buf):
            self.assertEqual(rules.main(["dump-tables"]), 0)
        data = json.loads(buf.getvalue())
        self.assertEqual(len(data["tx_frame_ids"]), 28)
        self.assertEqual(data["rx_frame_count"], 71)
        self.assertIn("0x2ad", data["rx_default_ignored_ids"])

        err = io.StringIO()
        with redirect_stderr(err):
            self.assertEqual(rules.main(["check-tx", "420102680100"]), 1)
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(rules.main(["check-tx", "--permissive", "420102680100"]), 0)
        self.assertIn("PERMITTED", out.getvalue())


if __name__ == "__main__":
    unittest.main()
