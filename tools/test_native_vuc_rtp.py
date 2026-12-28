import json
import os
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from pathlib import Path as _Path

from native_vuc_rtp import (VUC_CAN_CHANNEL, VUC_HOME_KEY_PAYLOAD,
                            VUC_KEY_CHANNEL, VUC_LC_ON_REQUEST_PAYLOAD,
                            VUC_FMUX_KEYS, InjectQueue, Sequencer,
                            TcpVucBridge, TxCaptureReader, VucBridge,
                            admin_sync_frame, can_channel_payload,
                            channel_payload_to_can, decode,
                            decode_guest_tx_packet, decode_records,
                            decode_tx_line, decode_tx_packet, encode_command,
                            encode_record, format_queue_entry, frame,
                            fmux_key_frame, fmux_key_payload,
                            frames_from_script, home_key_frame,
                            parse_can_packet, queue_text, record_frame,
                            record_payload, trigger_vuc_home,
                            user_on_request)

PATCH = _Path(__file__).resolve().parent / 'patches' / 'qemu-vuc-sync.patch'
FIXTURE = _Path(__file__).resolve().parents[1] / 'tests' / 'fixtures' / 'vuc_rtp_vectors.json'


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

    def test_fmux_key_frames_match_the_verified_layout(self):
        self.assertEqual(fmux_key_payload("menu"), VUC_HOME_KEY_PAYLOAD)
        self.assertEqual(fmux_key_frame(0, "menu").hex(),
                         "aaaa0005050124050121")
        expected = {
            "climate": "05 01 00 05 01",
            "nav": "05 01 01 05 01",
            "drive": "05 01 02 05 01",
            "media": "05 01 03 05 01",
            "web": "05 01 04 05 01",
            "config": "05 01 05 05 01",
            "phone": "05 01 06 05 01",
            "climate_options": "05 01 22 05 01",
            "menu": "05 01 24 05 01",
            "volume_up": "05 01 65 05 01",
            "volume_down": "05 01 66 05 01",
        }
        self.assertEqual(set(expected), set(VUC_FMUX_KEYS))
        for name, wire in expected.items():
            with self.subTest(name=name):
                self.assertEqual(fmux_key_payload(name),
                                 bytes.fromhex(wire))
                pkt = fmux_key_frame(7, name)
                self.assertEqual(pkt[:4], bytes([0xAA, 0xAA, 7, 0x05]))
                self.assertEqual(decode(pkt), (7, bytes.fromhex(wire)))
        for bad in ("unknown", "", "nope"):
            with self.assertRaises(ValueError):
                fmux_key_payload(bad)
        for bad in (-1, 256, "x"):
            with self.assertRaises(ValueError):
                fmux_key_payload(bad)
        for bad in (-1, 32):
            with self.assertRaises(ValueError):
                fmux_key_frame(bad, "media")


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
                     "chan 5 zz", "chan 5 06 01", "fmux", "fmux a b",
                     "fmux nope", "fmux 300"):
            with self.assertRaises(ValueError, msg=line):
                encode_command(line)

    def test_fmux_command_encodes_named_and_numeric_keys(self):
        self.assertEqual(encode_command("fmux media").hex(),
                         "aaaa0005050103050106")
        self.assertEqual(encode_command("fmux 0x24").hex(),
                         "aaaa0005050124050121")
        self.assertEqual(encode_command("fmux volume_up").hex(),
                         "aaaa0005050165050160")
        seq = Sequencer()
        self.assertEqual(decode(encode_command("fmux climate", seq))[0], 0)
        self.assertEqual(decode(encode_command("fmux phone", seq))[0], 1)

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

class SharedVectorParity(unittest.TestCase):
    """Rust launcher-rs and Python share the exact RTP/can framing vectors."""

    def test_frames_records_and_can_frames_match_fixture(self):
        data = json.loads(FIXTURE.read_text())
        for entry in data['frames']:
            with self.subTest(name=entry['name']):
                payload = bytes.fromhex(entry['payload_hex'])
                packet = frame(entry['control'], payload, crc_type=entry['crc_type'])
                self.assertEqual(packet.hex(), entry['packet_hex'])
                self.assertEqual(decode(packet, crc_type=entry['crc_type']),
                                 (entry['control'], payload))
                self.assertEqual(decode_tx_packet(packet),
                                 (entry['crc_type'], entry['control'], payload))
        for entry in data['records']:
            with self.subTest(name=entry['name']):
                pkt = record_frame(entry['seq'], entry['channel'],
                                   bytes.fromhex(entry['body_hex']),
                                   crc_type=entry['crc_type'])
                self.assertEqual(pkt.hex(), entry['packet_hex'])
        for entry in data['can_frames']:
            with self.subTest(name=entry['name']):
                packet = bytes.fromhex(entry['packet_hex'])
                payload = can_channel_payload(packet)
                self.assertEqual(payload.hex(), entry['channel1_payload_hex'])
                self.assertEqual(channel_payload_to_can(payload), packet)
                rtp = record_frame(entry['seq'], VUC_CAN_CHANNEL, payload,
                                   crc_type=entry['crc_type'])
                self.assertEqual(rtp.hex(), entry['rtp_hex'])
                self.assertEqual(decode_guest_tx_packet(rtp),
                                 (entry['seq'], entry['can_id'],
                                  bytes.fromhex(entry['data_hex'])))
                self.assertEqual(parse_can_packet(packet),
                                 (entry['can_id'], bytes.fromhex(entry['data_hex'])))


class Channel1QueueAndTxCapture(unittest.TestCase):
    def test_inject_queue_encodes_channel1_can_and_detects_tx(self):
        with tempfile.TemporaryDirectory() as tmp:
            queue_path = _Path(tmp) / 'queue.hex'
            packet = bytes.fromhex('42 01 03 64 08 80 00 00 00 00 00 00 00')
            q = InjectQueue(queue_path)
            frames = q.send_can(packet)
            self.assertEqual(q.pending(), 39)
            self.assertEqual(decode_tx_packet(frames[0])[2][:1],
                             bytes((VUC_CAN_CHANNEL,)))
            self.assertEqual(channel_payload_to_can(decode(frames[0])[1]), packet)
            q.send_can(packet)
            lines = queue_path.read_text().splitlines()
            self.assertEqual([decode(bytes.fromhex(line))[0] for line in lines],
                             [0, 1])
            self.assertEqual([parse_can_packet(channel_payload_to_can(
                decode(bytes.fromhex(line))[1])) for line in lines],
                [(0x364, packet[5:])] * 2)
            self.assertEqual(decode_guest_tx_packet(bytes.fromhex(lines[0])),
                             (0, 0x364, packet[5:]))
            with self.assertRaises(ValueError):
                q.send_can(b'\x42\x08\x00\x00')

    def test_tx_capture_reader_handles_partial_lines_and_rotation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = _Path(tmp) / 'tx.hex'
            packet = bytes.fromhex('42 01 03 64 08 80 00 00 00 00 00 00 00')
            payload = can_channel_payload(packet)
            frame1 = record_frame(0, 1, payload)
            frame2 = record_frame(1, 1, payload, crc_type=2)
            reader = TxCaptureReader(path)
            self.assertEqual(reader.poll(), [])
            path.write_text(frame1.hex() + '\n' + frame2.hex()[:12])
            self.assertEqual(reader.poll(), [(0, 0x364, packet[5:])])
            with path.open('a') as handle:
                handle.write(frame2.hex()[12:] + '\n')
            self.assertEqual(reader.poll(), [(1, 0x364, packet[5:])])
            self.assertEqual(reader.poll(), [])
            # malformed/admin lines are ignored; truncation restarts at zero
            bad = 'zz\n' + admin_sync_frame().hex() + '\n'
            path.write_text(bad + frame1.hex()[:8])
            self.assertEqual(reader.poll(), [])
            with path.open('a') as handle:
                handle.write(frame1.hex()[8:] + '\n')
            self.assertEqual(reader.poll(), [(0, 0x364, packet[5:])])

    def test_vuc_bridge_sends_channel1_and_polls_guest_tx(self):
        with tempfile.TemporaryDirectory() as tmp:
            queue = _Path(tmp) / 'queue.hex'
            tx = _Path(tmp) / 'tx.hex'
            bridge = VucBridge(queue, tx)
            packet = bytes.fromhex('42 01 07 01 02 de ad')
            sent = bridge.send_packet(packet)
            self.assertEqual(decode(sent)[1], can_channel_payload(packet))
            self.assertEqual(bridge.poll_tx(), [])
            guest = record_frame(0, 1, can_channel_payload(packet))
            tx.write_text(guest.hex() + '\n')
            self.assertEqual(bridge.poll_tx(), [(0x701, b'\xde\xad')])
            with self.assertRaises(ValueError):
                bridge.send_packet(b'not a can frame')
            with self.assertRaises(ValueError):
                decode_tx_line(guest.hex()[:-1] + '0')
            with self.assertRaises(RuntimeError):
                VucBridge().send_packet(packet)

    def test_tcp_bridge_cli_parses_target_and_rejects_bad_address(self):
        import native_vuc_rtp as v
        args = v.build_parser().parse_args([
            '--queue', '/tmp/q', '--tx-capture', '/tmp/t',
            '--connect-tcp', '127.0.0.1:1234'])
        self.assertEqual(v.parse_host_port(args.connect_tcp), ('127.0.0.1', 1234))
        for bad in ('nope', '127.0.0.1:', ':1', '127.0.0.1:0',
                    '127.0.0.1:70000'):
            with self.assertRaises(ValueError):
                v.parse_host_port(bad)

    def test_framed_tcp_bridge_round_trips_both_directions(self):
        with tempfile.TemporaryDirectory() as tmp:
            queue = _Path(tmp) / 'queue.hex'
            tx = _Path(tmp) / 'tx.hex'
            peer, client = socket.socketpair()
            with peer, client:
                peer.setblocking(False)
                client.setblocking(False)
                bridge = VucBridge(queue, tx)
                link = TcpVucBridge(peer, bridge, send_ready=True)
                ready = client.recv(64)
                while len(ready) < 8:
                    ready += client.recv(64)
                self.assertEqual(ready, encode_record(bytes.fromhex('42 00 00 00 00 01')))
                packet = bytes.fromhex('42 01 07 01 02 de ad')
                client.send(encode_record(packet) + encode_record(
                    bytes.fromhex('42 0e 00')))
                link.poll()
                lines = queue.read_text().splitlines()
                self.assertEqual(len(lines), 1)
                self.assertEqual(channel_payload_to_can(
                    decode(bytes.fromhex(lines[0]))[1]), packet)
                # CATALOGUE was acknowledged with a catalogue-ack control record.
                ack = client.recv(64)
                while len(ack) < 5:
                    ack += client.recv(64)
                self.assertEqual(ack, encode_record(bytes.fromhex('42 0f 00')))
                guest = record_frame(0, 1, can_channel_payload(packet))
                tx.write_text(guest.hex() + '\n')
                link.poll()
                out = client.recv(64)
                while len(out) < 2:
                    out += client.recv(64)
                records = decode_records(bytearray(out))
                self.assertEqual(records, [packet])
                self.assertEqual(decode_records(bytearray(
                    encode_record(packet)[:3])), [])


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

    def test_tx_capture_is_env_gated_and_vmstate_free(self):
        self.assertIn('NAC_VUC_TX_CAPTURE_PATH', self.text)
        self.assertIn('vuc_tx_capture_path', self.text)
        self.assertIn('static void vuc_capture_tx', self.text)
        self.assertIn('O_WRONLY | O_APPEND | O_CREAT | O_NONBLOCK', self.text)
        self.assertIn('vuc_capture_tx(s, tx + i, len + 5);', self.text)
        self.assertIn('!s->vuc_tx_capture_path', self.text)
        added_vmstate = [line for line in self.text.splitlines()
                         if line.startswith('+') and 'VMSTATE_' in line]
        self.assertFalse([line for line in added_vmstate
                          if 'tx_capture' in line or 'tx' in line.split(',')[0][-8:]])
        # The capture call is only reached after a checksum-valid frame.
        clock = self.text.split('static void vuc_clock', 1)[1]
        clock = clock.split('static void vuc_push_rx', 1)[0]
        self.assertLess(clock.index('if (!check) {'),
                        clock.index('vuc_capture_tx(s, tx + i, len + 5);'))

    def test_inject_restamps_the_rtp_sequence(self):
        """A process per frame restarts the host sequence at 0; the peer must
        stamp its own s->vuc_rx_seq or ntw.ko drops the rest as duplicates."""
        self.assertIn('vuc_rtp_stamp(s, raw, (unsigned)n);', self.text)
        self.assertIn('s->vuc_rx_seq = (s->vuc_rx_seq + 1) & 0x1f;', self.text)
        stamp = self.text.split('static void vuc_rtp_stamp', 1)[1]
        stamp = stamp.split('static void vuc_inject_poll', 1)[0]
        # data frames only: admin frames (>= 0x20, e.g. the 0x60 SYNC) verbatim
        self.assertIn('if (f[2] >> 5) {', stamp)
        self.assertIn('f[2] = s->vuc_rx_seq & 0x1f;', stamp)
        # checksum recomputed with the negotiated type, not the caller's byte
        self.assertIn('s->vuc_crc_type == 2', stamp)
        self.assertIn('f[n - 1] = ', stamp)
        self.assertIn('s->vuc_crc_type = check;', self.text)

    def test_inject_queue_is_locked_not_truncated_after_close(self):
        """fopen(r)/fclose/fopen(w) loses lines the host appends in between."""
        self.assertIn('open(s->vuc_inject_path, O_RDWR)', self.text)
        self.assertIn('flock(fd, LOCK_EX | LOCK_NB)', self.text)
        self.assertIn('flock(fd, LOCK_UN)', self.text)
        self.assertIn('ftruncate(fd, (off_t)rem)', self.text)
        self.assertIn('lseek(fd, 0, SEEK_SET)', self.text)
        self.assertIn('#include <sys/file.h>', self.text)
        self.assertNotIn('fopen(s->vuc_inject_path, "w")', self.text)
        poll = self.text.split('static void vuc_inject_poll', 1)[1]
        poll = poll.split('static void imx_spi_common_reset', 1)[0]
        self.assertIn('LOCK_NB', poll)
        self.assertLess(poll.index('flock(fd, LOCK_EX | LOCK_NB)'),
                        poll.index('read(fd, buf'), 'the lock must come first')
        self.assertLess(poll.index('read(fd, buf'),
                        poll.index('ftruncate(fd,'), 'truncate under the lock')


class HostAppendLock(unittest.TestCase):
    """InjectQueue appends under fcntl.flock(LOCK_EX), like the peer reads."""

    def test_send_frames_takes_an_exclusive_flock(self):
        source = SCRIPT.read_text()
        self.assertIn('import fcntl', source)
        body = source.split('def send_frames', 1)[1].split('def enqueue', 1)[0]
        self.assertIn('fcntl.flock(fp.fileno(), fcntl.LOCK_EX)', body)
        self.assertIn('fcntl.flock(fp.fileno(), fcntl.LOCK_UN)', body)
        self.assertLess(body.index('LOCK_EX'), body.index('fp.write(block)'))

    def test_enqueue_is_the_same_locked_append(self):
        with tempfile.TemporaryDirectory() as tmp:
            q = InjectQueue(_Path(tmp) / 'vuc-inject.hex')
            frames = q.send('home')
            q.enqueue(q.encode('lc'))
            lines = q.path.read_text().splitlines()
            self.assertEqual(lines[0], frames[0].hex())
            self.assertEqual([decode(bytes.fromhex(x))[1] for x in lines],
                             [VUC_HOME_KEY_PAYLOAD, VUC_LC_ON_REQUEST_PAYLOAD])


SCRIPT = _Path(__file__).resolve().parent / 'native_vuc_rtp.py'
LAUNCHER = _Path(__file__).resolve().parents[1] / 'run-native-qemu.sh'


def run_cli(*args):
    """`python3 tools/native_vuc_rtp.py ...` — offline, no QEMU, no guest."""
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                          capture_output=True, text=True, timeout=60)


class HostCli(unittest.TestCase):
    """The one-command host writer for a running guest's inject queue."""

    def test_home_queues_one_whole_line_and_prints_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            queue = _Path(tmp) / 'run' / 'nac-vuc-inject.hex'
            res = run_cli('--queue', queue, 'home')
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(res.stdout, 'aaaa0005050124050121\n')
            # one whole line, newline-terminated: the peer only consumes whole
            # lines, so the file must be exactly what format_queue_entry yields
            self.assertEqual(queue.read_text(), 'aaaa0005050124050121\n')
            self.assertEqual(decode(bytes.fromhex(queue.read_text().strip())),
                             (0, VUC_HOME_KEY_PAYLOAD))

    def test_every_command_appends_one_decodable_frame(self):
        cases = [
            (('lc',), VUC_LC_ON_REQUEST_PAYLOAD),
            (('can', '01', '03', '01', '02'), bytes.fromhex('01 03 01 02')),
            (('chan', '7', '07', '08'), bytes.fromhex('07 08')),
            (('key', '05', '01', '24', '05', '01'), VUC_HOME_KEY_PAYLOAD),
            (('fmux', 'media'), bytes.fromhex('05 01 03 05 01')),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            queue = _Path(tmp) / 'vuc-inject.hex'
            for argv, payload in cases:
                res = run_cli('--queue', queue, *argv)
                self.assertEqual(res.returncode, 0, res.stderr)
                last = bytes.fromhex(queue.read_text().splitlines()[-1])
                self.assertEqual(decode(last), (0, payload))
            res = run_cli('--queue', queue, 'sync')
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(queue.read_text().splitlines()[-1], 'aaaa600060')
            self.assertEqual(len(queue.read_text().splitlines()), 6)

    def test_sequence_is_pinned_per_invocation(self):
        """Each invocation is its own process: sequence comes from --seq/--start."""
        with tempfile.TemporaryDirectory() as tmp:
            queue = _Path(tmp) / 'vuc-inject.hex'
            for _ in range(3):
                self.assertEqual(run_cli('--queue', queue, 'home').returncode, 0)
            self.assertEqual([decode(bytes.fromhex(x))[0]
                              for x in queue.read_text().splitlines()],
                             [0, 0, 0])
            self.assertEqual(run_cli('--queue', queue, '--seq', '7', 'home')
                             .returncode, 0)
            self.assertEqual(run_cli('--queue', queue, '--start', '31', 'lc')
                             .returncode, 0)
            lines = queue.read_text().splitlines()
            self.assertEqual([decode(bytes.fromhex(x))[0] for x in lines[-2:]],
                             [7, 31])

    def test_crc_type_is_honoured(self):
        with tempfile.TemporaryDirectory() as tmp:
            queue = _Path(tmp) / 'vuc-inject.hex'
            res = run_cli('--queue', queue, '--crc-type', '2', 'sync')
            self.assertEqual(res.returncode, 0, res.stderr)
            packet = bytes.fromhex(queue.read_text().strip())
            self.assertEqual(packet, bytes.fromhex('aaaa600001'))
            self.assertEqual(decode(packet, crc_type=2), (0x60, b''))

    def test_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            queue = _Path(tmp) / 'vuc-inject.hex'
            res = run_cli('--queue', queue, '--dry-run', 'home')
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(res.stdout, 'aaaa0005050124050121\n')
            self.assertFalse(queue.exists())

    def test_rejected_commands_exit_2_and_queue_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            queue = _Path(tmp) / 'vuc-inject.hex'
            for argv in (('bogus',), ('home', 'now'), ('can',), ('can', '012'),
                         ('chan', '0', '0102'), ('chan', '5', '06', '01'),
                         ('raw', 'aaaa010381030283'), ('fmux', 'nope'),
                         ('fmux',)):
                res = run_cli('--queue', queue, *argv)
                self.assertEqual(res.returncode, 2, (argv, res.stdout))
                self.assertIn('native_vuc_rtp.py: error:', res.stderr)
                self.assertFalse(queue.exists(), argv)
            # Without --slot the CLI never guesses a guest's queue path
            res = run_cli('home')
            self.assertEqual(res.returncode, 2)
            self.assertIn('--queue', res.stderr)
            self.assertIn('--slot', res.stderr)

    def test_slot_idle_is_an_error_and_queues_nothing(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith('NAC_')}
        env['NAC_QEMU_GATE'] = '/tmp/nac-quick-buttons-no-such-gate.lock'
        res = subprocess.run(
            [sys.executable, str(SCRIPT), '--slot', '9', 'home'],
            capture_output=True, text=True, timeout=60, env=env)
        self.assertEqual(res.returncode, 2)
        self.assertIn('slot 9 is not running', res.stderr)


def launcher_env(**extra):
    """A clean lane: no inherited NAC_* flags, no held gate slot."""
    env = {k: v for k, v in os.environ.items() if not k.startswith('NAC_')}
    env.pop('NAC_QEMU_GATE_HELD', None)
    env.update(extra)
    return env


def print_config(*args, **env_vars):
    """`--print-config` (no gate, no asset scan, no boot) -> (cfg, stdout)."""
    res = subprocess.run([str(LAUNCHER), '--print-config', *args],
                         env=launcher_env(**env_vars), capture_output=True,
                         text=True, timeout=120)
    if res.returncode != 0:
        raise AssertionError('rc=%s stderr=%s' % (res.returncode, res.stderr))
    line = [l for l in res.stdout.splitlines()
            if l.startswith('NAC_NATIVE_CONFIG ')]
    assert len(line) == 1, res.stdout
    cfg = dict(part.split('=', 1) for part in line[0].split()[1:])
    return cfg, res.stdout


class LauncherWiring(unittest.TestCase):
    """run-native-qemu.sh arms and reports the inject queue (offline only)."""

    def markers(self, stdout):
        return [l for l in stdout.splitlines() if l.startswith('NAC_VUC_INJECT ')]

    def test_interactive_lanes_arm_the_queue(self):
        for args in (('--stock-ui',), ('--vcar',)):
            with self.subTest(args=args):
                cfg, stdout = print_config(*args)
                self.assertEqual(cfg['vuc_inject'], '1')
                self.assertEqual(self.markers(stdout), ['NAC_VUC_INJECT path=per-run'])

    def test_vuc_sync_arms_the_queue_without_stock_ui(self):
        cfg, stdout = print_config(NAC_NATIVE_VUC_SYNC='1')
        self.assertEqual(cfg['vuc_inject'], '1')
        self.assertEqual(self.markers(stdout), ['NAC_VUC_INJECT path=per-run'])

    def test_plain_stock_lane_stays_inert(self):
        cfg, stdout = print_config('--stock-os')
        self.assertEqual(cfg['vuc_inject'], '0')
        self.assertEqual(self.markers(stdout), [])

    def test_explicit_path_wins_and_arms_any_lane(self):
        cfg, stdout = print_config('--stock-os',
                                   NAC_VUC_INJECT_PATH='/tmp/nac-q/vuc.hex')
        self.assertEqual(cfg['vuc_inject'], '1')
        self.assertEqual(self.markers(stdout),
                         ['NAC_VUC_INJECT path=/tmp/nac-q/vuc.hex'])
        cfg, stdout = print_config('--stock-ui',
                                   NAC_VUC_INJECT_PATH='/tmp/nac-q/vuc.hex')
        self.assertEqual(self.markers(stdout),
                         ['NAC_VUC_INJECT path=/tmp/nac-q/vuc.hex'])

    def test_boot_exports_the_resolved_path_and_keeps_home_trigger(self):
        script = LAUNCHER.read_text()
        # exported (inherited by QEMU), never an argv word: every lane's command
        # line stays byte-identical and the queue is not a QEMU device
        self.assertIn('export NAC_VUC_INJECT_PATH="$vuc_inject_path"', script)
        self.assertIn('vuc_inject_path=${NAC_VUC_INJECT_PATH:-$tmp/', script)
        self.assertIn('echo "NAC_VUC_INJECT path=$vuc_inject_path" >&2', script)
        # The USB-audio probe and `-netdev help` also invoke `"$qemu" -M`.
        # Pin the actual boot argv so later stderr path reprints (loadvm)
        # cannot be mistaken for a QEMU command-line word.
        boot = script.split('"$qemu" -M sabrelite -accel', 1)[1]
        self.assertNotIn('NAC_VUC_INJECT', boot)
        self.assertIn('if [ "$stock_ui" = 1 ] && [ -z "${NAC_VUC_HOME_TRIGGER_PATH:-}" ]', script)
        self.assertIn('export NAC_VUC_HOME_TRIGGER_PATH', script)
        self.assertIn('NAC_VUC_HOME_TRIGGER_PATH', (
            _Path(__file__).resolve().parent / 'w91_carousel_probe.py').read_text())

    def test_tx_capture_marker_is_opt_in_and_never_argv(self):
        cfg, stdout = print_config('--stock-ui',
                                   NAC_VUC_TX_CAPTURE_PATH='/tmp/nac-q/tx.hex')
        self.assertEqual(cfg['vuc_inject'], '1')
        self.assertIn('NAC_VUC_TX path=/tmp/nac-q/tx.hex', stdout.splitlines())
        cfg, stdout = print_config('--stock-ui')
        self.assertFalse([line for line in stdout.splitlines()
                          if line.startswith('NAC_VUC_TX ')])
        script = LAUNCHER.read_text()
        self.assertIn('export NAC_VUC_TX_CAPTURE_PATH', script)
        self.assertIn('echo "NAC_VUC_TX path=$NAC_VUC_TX_CAPTURE_PATH" >&2', script)
        boot = script.split('"$qemu" -M sabrelite -accel', 1)[1]
        self.assertNotIn('NAC_VUC_TX', boot)

class PortedControlsTest(unittest.TestCase):
    def test_control_codes_and_bsi_separation(self):
        import native_vuc_rtp as v
        expected = {"climate": 0, "nav": 1, "drive": 2, "media": 3,
                    "web": 4, "phone": 6, "amplify": 0x20, "volume": 0x1d,
                    "voice": 0x1e, "wheel_vol_up": 0x0c, "wheel_vol_down": 0x0d,
                    "wheel_mute": 0x1b, "src": 0x11, "wheel_phone": 0x16,
                    "wheel": 0x10, "list": 0x0f, "seek_prev": 0x0b, "seek_next": 0x0a}
        for key, code in expected.items():
            self.assertEqual(v.control_key_payload(key, 0), bytes((5, 1, code, 0)))
            for action in ("short", "long"):
                packets = v.control_frames(key, action, start=31)
                self.assertEqual([v.decode(p)[1][3] for p in packets], list(v.key_event_values(key, action)))
                self.assertEqual([v.decode(p)[0] for p in packets], [((31 + i) % 32) for i in range(len(packets))])
        self.assertEqual(set(v.BSI_CONTROLS), {"stop_start", "defrost_front", "recirc", "defrost_rear", "clim_off", "hazard"})
        for key in v.BSI_CONTROLS:
            with self.assertRaises(ValueError):
                v.control_key_payload(key, 0)

    def test_profiles_and_rotaries(self):
        import native_vuc_rtp as v
        self.assertEqual(v.key_event_values("media", "long"), (0, 13, 6))
        self.assertEqual(v.key_event_values("voice", "short"), (0, 16))
        self.assertEqual(v.key_event_values("voice", "long"), (0, 15))
        self.assertEqual(v.key_event_values("seek_next", "short"), (0, 16, 5))
        self.assertEqual(v.key_event_values("seek_prev", "long"), (0, 2, 11))
        self.assertEqual(v.rotary_payload("volume", 2), bytes.fromhex("05 02 00 02"))
        self.assertEqual(v.rotary_payload("wheel", 2), bytes.fromhex("05 02 01 fe"))
        self.assertEqual(v.rotary_payload("wheel", -2, acceleration=3), bytes.fromhex("05 02 01 02 03"))
        for n in (0, 128, -128):
            with self.assertRaises(ValueError):
                v.rotary_payload("volume", n)
        self.assertEqual(v.decode(v.encode_command("rotary wheel 1"))[1], bytes.fromhex("05 02 01 ff"))
        self.assertEqual(v.decode(v.encode_command("event voice 0x10"))[1], bytes.fromhex("05 01 1e 10"))
