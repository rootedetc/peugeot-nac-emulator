# SPDX-License-Identifier: GPL-3.0-or-later
import sys
import socket
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).parent / 'car'))
from vehicle import Vehicle
from can_bridge import CanBridge, CATALOGUE, GAP, READY, frame_packet, parse_frame, set_ignition, socket_sender
from nac_emu_backend import Backend


class Clock:
    now = 100.0
    def __call__(self):
        return self.now


class Signal:
    def connect(self, callback):
        self.callback = callback
    def emit(self, *args):
        self.callback(*args)


class BridgeTest(unittest.TestCase):
    def test_framing_and_handshake(self):
        sent, received, ready = [], [], []
        bridge = CanBridge(sent.append, lambda *x: received.append(x), lambda: ready.append(True))
        bridge.enqueue(0x123, b'\x11')
        bridge.receive(READY)
        bridge.flush()
        self.assertEqual(sent, [CATALOGUE])
        self.assertEqual(ready, [True])
        packet = frame_packet(0x123, b'\x11\x22')
        self.assertEqual(packet, bytes.fromhex('42 01 01 23 02 11 22'))
        self.assertEqual(parse_frame(packet), (0x123, b'\x11\x22'))
        bridge.receive(packet.replace(b'\x01', b'\x02', 1))
        self.assertEqual(received, [(0x123, b'\x11\x22')])
        for bad in (b'', bytes.fromhex('42 01 01 23 02 ff'), bytes.fromhex('42 01 08 00 00')):
            with self.assertRaises(ValueError):
                parse_frame(bad)
        with self.assertRaises(ValueError):
            frame_packet(1, bytes(9))

    def test_per_id_pacing_and_order(self):
        clock, sent = Clock(), []
        bridge = CanBridge(lambda p: sent.append((clock(), p)), clock=clock)
        bridge.receive(READY)
        bridge.flush()
        bridge.enqueue(1, b'a')
        bridge.enqueue(1, b'b')
        bridge.enqueue(2, b'c')
        bridge.flush()
        clock.now += GAP - .001
        bridge.flush()
        self.assertEqual([parse_frame(p)[1] for _, p in sent[1:]], [b'a', b'c'])
        clock.now += .0011
        bridge.flush()
        self.assertEqual(parse_frame(sent[-1][1]), (1, b'b'))
        self.assertGreaterEqual(sent[-1][0] - sent[1][0], GAP)

    def test_backpressure_retains_peer_and_order(self):
        clock, sent = Clock(), []
        blocked = [True]
        def send(packet):
            if blocked[0]:
                raise BlockingIOError()
            sent.append(packet)
        bridge = CanBridge(send, clock=clock)
        bridge.receive(READY)
        bridge.enqueue(1, b'a')
        bridge.flush()
        self.assertTrue(bridge.ready)
        blocked[0] = False
        bridge.flush()
        self.assertEqual(sent, [CATALOGUE, frame_packet(1, b'a')])
        clock.now += GAP + .001
        bridge.enqueue(1, b'b')
        blocked[0] = True
        bridge.flush()
        blocked[0] = False
        bridge.flush()
        self.assertEqual(sent[-1], frame_packet(1, b'b'))

    def test_socket_sender_uses_nonblocking_flag(self):
        calls = []
        class Socket:
            def send(self, packet, flags):
                calls.append((packet, flags))
                raise BlockingIOError()
        bridge = CanBridge(socket_sender(Socket()))
        bridge.receive(READY)
        bridge.flush()
        self.assertTrue(calls[0][1] & socket.MSG_DONTWAIT)
        self.assertTrue(bridge.ready)
        self.assertEqual(list(bridge.control), [CATALOGUE])

    def test_backend_packet_socket_bidirectional(self):
        class PacketSocket:
            def __init__(self):
                self.incoming, self.sent = [], []
            def setblocking(self, value):
                self.blocking = value
            def recv(self, size):
                if not self.incoming:
                    raise BlockingIOError()
                return self.incoming.pop(0)
            def send(self, packet, flags):
                self.sent.append(packet)
                return len(packet)
            def close(self):
                pass
        client = PacketSocket()
        backend = Backend(can_socket=client)
        self.addCleanup(backend.close)
        seen = []
        bus = SimpleNamespace(frame=Signal(), resend=lambda: seen.append('ready'),
                              from_nac=lambda i, d: seen.append((i, d)),
                              sim=SimpleNamespace(vehicle=SimpleNamespace(on_tx=lambda *x: None),
                                                  frame_364=lambda d: None))
        backend.attach_bus(bus)
        client.incoming.append(READY)
        backend.flush_can()
        self.assertEqual(client.sent.pop(0), CATALOGUE)
        self.assertEqual(seen, ['ready'])
        bus.frame.emit('rx', 0x123, b'a')
        backend.flush_can()
        self.assertEqual(client.sent.pop(0), frame_packet(0x123, b'a'))
        client.incoming.append(frame_packet(0x234, b'b'))
        backend.flush_can()
        self.assertEqual(seen[-1], (0x234, b'b'))

    def test_ignition_preserves_other_signals(self):
        vehicle = Vehicle()
        vehicle.set('s405', 100)
        for state, expected in [('off', (0, 0, 0)), ('on', (1, 0, 0)), ('run', (1, 2, 1))]:
            set_ignition(vehicle, state)
            self.assertEqual(tuple(vehicle.value(s) for s in ('s410', 's409', 's402')), expected)
            self.assertEqual(vehicle.value('s405'), 100)
        with self.assertRaises(KeyError):
            set_ignition(vehicle, 'invalid')

    def test_demo_backend_and_guest_integration(self):
        backend = Backend()
        vehicle = Vehicle()
        seen = []
        bus = SimpleNamespace(frame=Signal(), resend=lambda: seen.append('ready'),
                              from_nac=lambda i, d: seen.append((i, d)),
                              sim=SimpleNamespace(vehicle=vehicle, frame_364=lambda d: seen.append(d)))
        backend.attach_bus(bus)
        bus.frame.emit('rx', 0x123, b'\x01')
        backend.flush_can()
        self.assertFalse(backend.can.pending)
        backend.ignition('off')
        self.assertEqual(vehicle.value('s410'), 0)
        backend.receive_can(frame_packet(0x364, bytes(8)))
        self.assertEqual(seen, [(0x364, bytes(8)), bytes(8)])


if __name__ == '__main__':
    unittest.main()
