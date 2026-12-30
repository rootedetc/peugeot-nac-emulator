# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline 508 II feedback and VuC transport tests."""
import select
import socket
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from cockpit.bsi_feedback import BsiFeedback
from cockpit.can_bridge import (CATALOGUE, GAP, READY, bridge_to_queue,
                                frame_packet, parse_frame, queue_to_bridge)
from cockpit.nac_emu_backend import Backend

ZERO = bytes(8)


def record(packet):
    return len(packet).to_bytes(2, 'big') + packet


class FeedbackTest(unittest.TestCase):
    def setUp(self):
        self.now = 0.0
        self.wall = 1800000000.0
        self.out = []
        self.bsi = BsiFeedback(self.out.append, clock=lambda: self.now, wall=lambda: self.wall)
        self.bsi.receive(READY)
        self.bsi.flush()
        self.assertEqual(self.out.pop(0), CATALOGUE)
        self.initial = dict(map(parse_frame, self.out))
        self.out.clear()

    def tx(self, can_id, data):
        self.bsi.receive(frame_packet(can_id, data))

    def tick(self, dt=.021):
        self.now += dt
        self.bsi.flush()
        frames = dict(map(parse_frame, self.out))
        self.out.clear()
        return frames

    def test_profile_and_periodic_snapshot(self):
        self.assertEqual(len(self.initial), 71)
        self.assertEqual(self.initial[0x036], bytes.fromhex('0000030c210400a0'))
        self.assertEqual(self.tick(.1).keys(), {0x0B6, 0x0E6, 0x10B, 0x3F0})
        self.assertEqual(self.tick(.9), self.initial)

    def test_ignition_and_exterior(self):
        self.bsi.command('ext', -7)
        for state, bits in [('off', 0), ('on', 8), ('run', 14)]:
            self.bsi.ignition(state)
            frame = self.tick()[0x0F6]
            self.assertEqual(frame[0] & 0x1f, bits)
            self.assertEqual(frame[6], 66)
            self.assertEqual(frame[7] & 0x30, 0x10)
        with self.assertRaises(ValueError):
            self.bsi.command('ext', 86)

    def test_temperature_edges_and_acmax_restore(self):
        for mask, expected in [(128, (12, 11)), (64, (11, 11)), (32, (11, 12)), (16, (11, 11))]:
            press = bytes([mask]) + bytes(7)
            self.tx(0x364, press)
            self.tx(0x364, press)
            data = self.tick(.120)[0x350]
            self.assertEqual((data[3] & 31, data[4] & 31), expected)
            self.tx(0x364, ZERO)
        press = bytes.fromhex('0000400000000000')
        self.tx(0x364, press)
        self.assertEqual(self.tick(.120)[0x350][3:5], b'\x80\x00')
        self.tx(0x364, press)
        self.assertNotIn(0x350, self.tick())
        self.tx(0x364, ZERO)
        self.tx(0x364, press)
        self.assertEqual(self.tick(.120)[0x350], self.initial[0x350])

    def test_air_distribution_fan_and_centre(self):
        self.bsi.command('centre', 6)
        self.tx(0x364, bytes.fromhex('0978000000000000'))
        frames = self.tick(.120)
        self.assertEqual(frames[0x2AD][0] & 28, 24)
        data = frames[0x350]
        self.assertEqual(data[0] & 12, 8)
        self.assertEqual(data[3] & 64, 64)
        self.assertEqual(data[5:7], b'\xb4\x33')
        self.bsi.command('off')
        self.assertEqual(self.tick()[0x350][5] & 15, 1)
        self.bsi.command('off')
        self.assertEqual(self.tick()[0x350][5] & 15, 4)
        self.bsi.command('auto')
        self.assertEqual(self.tick()[0x350][5] & 15, 0)

    def test_settings_independent_valid_groups(self):
        original = self.initial[0x260]
        self.tx(0x15B, ZERO)
        self.assertNotIn(0x260, self.tick())
        self.tx(0x15B, bytes.fromhex('9fc0000000000000'))
        first = self.tick()[0x260]
        self.assertEqual(first, bytes([0x9f, original[1] | 0xc0]) + original[2:])
        self.tx(0x15B, bytes.fromhex('0005112233445566'))
        second = self.tick()[0x260]
        self.assertEqual(second, bytes.fromhex('9fc5112233445566'))

    def test_led_held_then_repressed(self):
        self.tx(0x1A9, ZERO)
        press = bytes.fromhex('0000000000008000')
        self.tx(0x1A9, press)
        self.assertEqual(self.tick()[0x227][3] & 12, 4)
        self.tx(0x1A9, press)
        self.assertNotIn(0x227, self.tick())
        self.tx(0x1A9, ZERO)
        self.tx(0x1A9, press)
        self.assertEqual(self.tick()[0x227], self.initial[0x227])

    def test_mirrors_only_changed_signals(self):
        for src, dst in [(0x21B, 0x220), (0x19B, 0x267), (0x1DB, 0x2A7)]:
            self.tx(src, ZERO)
            self.assertNotIn(dst, self.tick())
            self.tx(src, b'\xff')  # a short DLC must not replace the baseline
            self.tx(src, b'\x00\x4d' + bytes(6))
            expected = bytearray(self.initial[dst])
            expected[1] = 77
            self.assertEqual(self.tick()[dst], expected)

    def test_clock_sync_and_advance(self):
        self.tx(0x39B, ZERO)
        self.tx(0x39B, bytes([155, 3, 14, 9, 41, 0, 0, 0]))
        for minute in [41, 43]:
            data = self.tick()[0x276]
            self.assertEqual([a & b for a, b in zip(data, (255, 15, 63, 31, 63))],
                             [155, 3, 14, 9, minute])
            self.wall += 120

    def test_reconnect_resets_edges_and_resends_current_state(self):
        press = b'\x80' + bytes(7)
        self.tx(0x364, press)
        self.assertEqual(self.tick(.120)[0x350][3], 12)
        self.bsi.receive(b'\x42\x0d')
        self.assertEqual(self.tick(1), {})
        self.bsi.receive(READY)
        self.bsi.flush()
        self.assertEqual(self.out.pop(0), CATALOGUE)
        self.assertEqual(dict(map(parse_frame, self.out))[0x350][3], 12)
        self.out.clear()
        self.tx(0x364, press)
        self.assertEqual(self.tick(.120)[0x350][3], 13)

    def test_pacing_and_retry(self):
        self.assertEqual(GAP, .02)
        self.bsi.ignition('off')
        self.assertEqual(self.tick(.019), {})
        self.bsi.ignition('on')
        def blocked(packet):
            raise BlockingIOError
        self.bsi.send = blocked
        self.assertEqual(self.tick(.001), {})
        self.assertTrue(self.bsi.ready)
        self.bsi.send = self.out.append
        self.assertEqual(self.tick(0)[0x0F6][0] & 31, 8)
        self.bsi.ignition('run')
        self.assertEqual(self.tick(.019), {})
        self.assertEqual(self.tick(.002)[0x0F6][0] & 31, 14)

    def test_zones_parameter_and_env(self):
        import os
        from unittest import mock

        out = []
        bsi = BsiFeedback(out.append, clock=lambda: self.now, wall=lambda: self.wall, zones=1)
        bsi.receive(READY)
        bsi.flush()
        bsi.command('temp_l', 14)
        self.assertEqual((bsi.car.state['temp_l'], bsi.car.state['temp_r']), (14, 14))
        with mock.patch.dict(os.environ, {'NAC_CLIMATE_ZONES': '1'}):
            env_bsi = BsiFeedback(out.append, clock=lambda: self.now, wall=lambda: self.wall)
        self.assertEqual(env_bsi.car.zones, 1)
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop('NAC_CLIMATE_ZONES', None)
            default_bsi = BsiFeedback(out.append, clock=lambda: self.now, wall=lambda: self.wall)
        self.assertEqual(default_bsi.car.zones, 2)


class TransportTest(unittest.TestCase):
    def test_queue_adapter(self):
        packet = frame_packet(0x350, ZERO)
        payload = bytes.fromhex('01 42 01 03 50 08') + ZERO
        self.assertEqual(bridge_to_queue(packet), payload)
        self.assertEqual(queue_to_bridge(payload), packet)
        for bad in [b'', packet, payload[:-1], b'\x05' + packet]:
            with self.assertRaises(ValueError):
                queue_to_bridge(bad)

    def test_tcp_loopback(self):
        with socket.socket() as listener:
            listener.bind(('127.0.0.1', 0))
            listener.listen()
            with socket.create_connection(listener.getsockname(), timeout=2) as client:
                peer, _ = listener.accept()
                with peer, client.makefile('rb') as stream:
                    def read():
                        size = int.from_bytes(stream.read(2), 'big')
                        return stream.read(size)
                    now = 0
                    bsi = BsiFeedback(sock=peer, clock=lambda: now)
                    client.sendall(record(READY))
                    self.assertTrue(select.select([peer], [], [], 2)[0])
                    bsi.poll()
                    self.assertEqual(read(), CATALOGUE)
                    baseline = dict(parse_frame(read()) for _ in range(71))
                    self.assertEqual(baseline[0x350][3], 11)
                    now = .025
                    client.sendall(record(frame_packet(0x364, b'\x80' + bytes(7))))
                    self.assertTrue(select.select([peer], [], [], 2)[0])
                    bsi.poll()
                    self.assertFalse(select.select([client], [], [], 0)[0])
                    now += .120
                    bsi.poll()
                    for _ in range(len(baseline)):
                        can_id, data = parse_frame(read())
                        if can_id == 0x350:
                            break
                    self.assertEqual((can_id, data[3]), (0x350, 12))

    def test_fragmentation_coalescing_and_partial_write(self):
        class Peer:
            type = socket.SOCK_STREAM
            incoming = [record(READY)[:1]]
            sent = bytearray()
            def setblocking(self, flag):
                pass
            def recv(self, size):
                if not self.incoming:
                    raise BlockingIOError
                return self.incoming.pop(0)
            def send(self, packet):
                if len(self.sent) == 1 and self.blocked:
                    raise BlockingIOError
                self.sent.extend(packet[:1])
                return 1
        peer = Peer()
        peer.blocked = True
        bsi = BsiFeedback(sock=peer, clock=lambda: 0)
        bsi.poll()
        self.assertFalse(bsi.ready)
        peer.incoming.append(record(READY)[1:] + record(b'\x42\x0f\x00'))
        bsi.poll()
        self.assertEqual(peer.sent, b'\x00')
        peer.blocked = False
        bsi.poll()
        bsi.poll()
        self.assertEqual(peer.sent[:5], record(CATALOGUE))
        self.assertEqual(len(peer.sent), 5 + 71 * 15)

    def test_backend_queue_transport_and_guest_tx_feedback(self):
        import native_vuc_rtp as v
        with tempfile.TemporaryDirectory() as tmp:
            queue = Path(tmp) / 'inject.hex'
            tx = Path(tmp) / 'tx.hex'
            backend = Backend(queue=queue, tx_capture=tx)
            seen = []
            bus = SimpleNamespace(
                frame=SimpleNamespace(connect=lambda cb: None),
                resend=lambda: seen.append('ready'),
                from_nac=lambda can_id, data: seen.append((can_id, data)),
                sim=SimpleNamespace(
                    vehicle=SimpleNamespace(on_tx=lambda *args: None),
                    frame_364=lambda data: None))
            backend.attach_bus(bus)
            self.assertTrue(backend.can.ready)
            backend._from_bus('rx', 0x350, b'\x01\x02')
            backend.flush_can()
            lines = queue.read_text().splitlines()
            self.assertEqual(len(lines), 1)
            _crc, control, payload = v.decode_tx_packet(bytes.fromhex(lines[0]))
            self.assertLess(control, 32)
            self.assertEqual(v.channel_payload_to_can(payload),
                             frame_packet(0x350, b'\x01\x02'))
            data = b'\x80' + bytes(7)
            guest = v.record_frame(
                0, 1, v.can_channel_payload(frame_packet(0x364, data)))
            tx.write_text(guest.hex() + '\n')
            backend.flush_can()
            self.assertIn((0x364, data), seen)

    @unittest.skipUnless(sys.platform.startswith('linux'), 'Linux Unix packet sockets')
    def test_seqpacket(self):
        peer, client = socket.socketpair(socket.AF_UNIX, socket.SOCK_SEQPACKET)
        with peer, client:
            client.settimeout(2)
            bsi = BsiFeedback(sock=peer)
            client.send(READY)
            bsi.poll()
            self.assertEqual(client.recv(16), CATALOGUE)
            self.assertEqual(len(dict(parse_frame(client.recv(16)) for _ in range(71))), 71)
