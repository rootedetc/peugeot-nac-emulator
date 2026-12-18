import tempfile
import unittest
from pathlib import Path

from pathlib import Path as _Path

from native_vuc_rtp import (VUC_CAN_CHANNEL, VUC_HOME_KEY_PAYLOAD,
                            VUC_KEY_CHANNEL, VUC_LC_ON_REQUEST_PAYLOAD,
                            InjectQueue, Sequencer, admin_sync_frame, decode,
                            encode_command, format_queue_entry, frame,
                            frames_from_script, home_key_frame, queue_text,
                            record_frame, record_payload, trigger_vuc_home,
                            user_on_request)

PATCH = _Path(__file__).resolve().parent / 'patches' / 'qemu-vuc-sync.patch'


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


class GeneralFrames(unittest.TestCase):
    def test_admin_sync_is_unchanged(self):
        for mode, wire in [(1, "aaaa600060"), (2, "aaaa600001")]:
            self.assertEqual(admin_sync_frame(crc_type=mode), bytes.fromhex(wire))
            self.assertEqual(decode(bytes.fromhex(wire), crc_type=mode), (0x60, b""))

    def test_record_payload_prepends_the_channel_once(self):
        self.assertEqual(record_payload(0x01, VUC_LC_ON_REQUEST_PAYLOAD),
                         VUC_LC_ON_REQUEST_PAYLOAD)
        with self.assertRaises(ValueError):
            record_payload(VUC_CAN_CHANNEL, b"\x02\x02")
        self.assertEqual(record_payload(VUC_KEY_CHANNEL, VUC_HOME_KEY_PAYLOAD),
                         VUC_HOME_KEY_PAYLOAD)
        for bad in (0, 32):
            with self.assertRaises(ValueError):
                record_payload(bad, b"\x01")
        with self.assertRaises(ValueError):
            record_payload(VUC_CAN_CHANNEL, b"")
        with self.assertRaises(ValueError):
            record_payload(VUC_CAN_CHANNEL, b"\x01" * 252)

    def test_record_frame_round_trips(self):
        for mode in (1, 2):
            for seq in (0, 1, 31):
                payload = VUC_LC_ON_REQUEST_PAYLOAD
                pkt = record_frame(seq, VUC_CAN_CHANNEL, payload, crc_type=mode)
                self.assertEqual(decode(pkt, crc_type=mode), (seq, payload))
                with self.assertRaises(ValueError):
                    decode(pkt, crc_type=3 - mode)

class Sequencing(unittest.TestCase):
    def test_wraps_at_32_and_is_per_channel(self):
        s = Sequencer()
        self.assertEqual([s.take(VUC_KEY_CHANNEL) for _ in range(3)], [0, 1, 2])
        self.assertEqual(s.take(VUC_CAN_CHANNEL), 0)
        self.assertEqual(s.peek(VUC_KEY_CHANNEL), 3)
        s = Sequencer(30)
        self.assertEqual([s.take(VUC_CAN_CHANNEL) for _ in range(4)], [30, 31, 0, 1])
        for bad_start in (32, -1):
            with self.assertRaises(ValueError):
                Sequencer(bad_start)
        for bad_channel in (0, 32, -1):
            with self.assertRaises(ValueError):
                Sequencer().take(bad_channel)
            with self.assertRaises(ValueError):
                Sequencer().peek(bad_channel)

class CommandProtocol(unittest.TestCase):
    def test_home_lc_and_sync(self):
        self.assertEqual(encode_command("home").hex(), "aaaa0005050124050121")
        self.assertEqual(encode_command("lc").hex(), "aaaa000301020202")
        self.assertEqual(encode_command("sync").hex(), "aaaa600060")
        self.assertEqual(encode_command("sync # trailing comment").hex(),
                         "aaaa600060")

    def test_can_and_generic_channel(self):
        seq = Sequencer()
        can = encode_command("can 01 03 01 02", seq)
        self.assertEqual(decode(can), (0, bytes.fromhex("01 03 01 02")))
        chan = encode_command("chan 7 07 08 01 02", seq)
        self.assertEqual(decode(chan), (0, bytes.fromhex("07 08 01 02")))
        with self.assertRaises(ValueError):
            encode_command("chan 7 08 01 02", seq)
        self.assertEqual(seq.peek(VUC_CAN_CHANNEL), 1)

    def test_raw_is_validated_not_trusted(self):
        good = "aaaa010381030282"
        self.assertEqual(encode_command("raw " + good).hex(), good)
        with self.assertRaises(ValueError):
            encode_command("raw aaaa010381030283")
        with self.assertRaises(ValueError):
            encode_command("raw aaa")

    def test_malformed_commands_are_rejected(self):
        for line in ("", "# only a comment", "bogus", "home 1", "sync now",
                     "key 0100", "can", "can 012", "chan 5", "chan 0 0102",
                     "chan 5 zz", "chan 5 06 01"):
            with self.assertRaises(ValueError, msg=line):
                encode_command(line)

    def test_script_keeps_one_sequencer(self):
        frames = frames_from_script(
            "home\n# comment\ncan 01 02\n\nhome\n")
        self.assertEqual([decode(f)[0] for f in frames], [0, 0, 1])
        self.assertEqual([decode(f)[1][0] for f in frames],
                         [VUC_KEY_CHANNEL, VUC_CAN_CHANNEL, VUC_KEY_CHANNEL])
        with self.assertRaises(ValueError) as ctx:
            frames_from_script("home\nbogus\n")
        self.assertIn("line 2", str(ctx.exception))

class InjectQueueFile(unittest.TestCase):
    def test_queue_text_is_one_frame_per_line(self):
        frames = frames_from_script("home\nsync")
        self.assertEqual(queue_text(frames),
                         "aaaa0005050124050121\naaaa600060\n")
        self.assertEqual(format_queue_entry(frames[0]),
                         "aaaa0005050124050121\n")
        with self.assertRaises(ValueError):
            format_queue_entry("aaaa")

    def test_send_appends_whole_lines_and_sequences(self):
        with tempfile.TemporaryDirectory() as tmp:
            q = InjectQueue(_Path(tmp) / "queue" / "vuc-inject.hex")
            self.assertEqual(q.pending(), 0)
            first = q.send("home")
            self.assertEqual(q.pending(), 21)
            q.send("can 01 01 02")
            lines = q.path.read_text().splitlines()
            self.assertEqual(len(lines), 2)
            self.assertEqual(lines[0], first[0].hex())
            self.assertEqual([decode(bytes.fromhex(x))[0] for x in lines], [0, 0])
            self.assertEqual(decode(bytes.fromhex(lines[1]))[1],
                             bytes([VUC_CAN_CHANNEL, 0x01, 0x02]))
            # A second written batch keeps the per-channel sequence.
            q.send("home")
            last = bytes.fromhex(q.path.read_text().splitlines()[-1])
            self.assertEqual(decode(last)[0], 1)
            self.assertEqual(decode(last)[1], VUC_HOME_KEY_PAYLOAD)
            q.send_frames([])
            self.assertEqual(len(q.path.read_text().splitlines()), 3)

class QemuPatchContract(unittest.TestCase):
    """The QEMU extension must stay additive and keep HOME/vmstate intact."""

    def setUp(self):
        self.text = PATCH.read_text()

    def test_inject_path_is_wired_end_to_end(self):
        self.assertIn('NAC_VUC_INJECT_PATH', self.text)
        self.assertIn('vuc_inject_poll', self.text)
        self.assertIn('vuc_inject_path', self.text)
        self.assertIn('hw/arm/fsl-imx6.c', self.text)
        self.assertIn('hw/ssi/imx_spi.c', self.text)

    def test_home_trigger_and_vmstate_are_untouched(self):
        self.assertIn('NAC_VUC_HOME_TRIGGER_PATH', self.text)
        self.assertIn('0x05, 0x01, 0x24, 0x05, 0x01,', self.text)
        for field in ('VMSTATE_UINT32(vuc_home_seen, IMXSPIState)',
                      'VMSTATE_UINT8(vuc_rx_seq, IMXSPIState)',
                      'VMSTATE_TIMER_PTR(vuc_clock, IMXSPIState)'):
            self.assertIn(field, self.text)
        self.assertIn('.version_id = 1,', self.text)
        # Host-only injection counters must stay out of the migration stream.
        self.assertNotIn('VMSTATE_UINT32(vuc_inject', self.text)

    def test_relay_accepts_both_negotiated_checksums(self):
        self.assertIn('vuc_rtp_valid', self.text)
        self.assertIn('f[n - 1] == x', self.text)
        self.assertIn('(sum << 3) | 1', self.text)
        self.assertIn('f[3] + 5 != n', self.text)
