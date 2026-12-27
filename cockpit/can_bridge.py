# SPDX-License-Identifier: GPL-3.0-or-later
"""Packet-oriented VuC CAN bridge. The caller drives flush from its event loop.

The transport is a callable accepting one complete packet. It must either accept
it atomically, raise BlockingIOError, or raise an error to its owner. In demo
mode the default sink discards packets. Incoming packets are passed to receive.
"""
from collections import deque
import time
import socket

GAP = 0.02
READY = bytes.fromhex('42 00 00 00 00 01')
CATALOGUE = bytes.fromhex('42 0e 00')
IGNITION = {'off': (0, 0, 0), 'on': (1, 0, 0), 'run': (1, 2, 1)}


def frame_packet(can_id, data):
    data = bytes(data)
    if not 0 <= can_id <= 0x7ff or len(data) > 8:
        raise ValueError('CAN frame must have an 11-bit ID and at most 8 bytes')
    return b'\x42\x01' + can_id.to_bytes(2, 'big') + bytes((len(data),)) + data


def parse_frame(packet):
    packet = bytes(packet)
    if len(packet) < 5 or packet[:2] not in (b'\x42\x01', b'\x42\x02'):
        raise ValueError('not a VuC CAN frame')
    can_id, length = int.from_bytes(packet[2:4], 'big'), packet[4]
    if can_id > 0x7ff or length > 8 or len(packet) != 5 + length:
        raise ValueError('invalid VuC CAN frame')
    return can_id, packet[5:]


def socket_sender(sock):
    """Adapt a connected packet socket; the caller owns receiving and closing it."""
    def send(packet):
        count = sock.send(packet, socket.MSG_DONTWAIT | getattr(socket, "MSG_NOSIGNAL", 0))
        if count != len(packet):
            raise OSError("partial packet sent by CAN transport")
    return send


def set_ignition(vehicle, state):
    """Set the three 0x0F6 signals without disturbing its other fields."""
    for signal, value in zip(('s410', 's409', 's402'), IGNITION[state]):
        vehicle.set(signal, value)


class CanBridge:
    def __init__(self, send=None, on_frame=None, on_ready=None, clock=time.monotonic):
        self.send = send or (lambda packet: None)
        self.on_frame = on_frame or (lambda can_id, data: None)
        self.on_ready = on_ready or (lambda: None)
        self.clock = clock
        self.ready = send is None
        self.pending = {}  # ID -> FIFO; preserves changes for each ID
        self.last_sent = {}
        self.control = deque()

    def enqueue(self, can_id, data):
        packet = frame_packet(can_id, data)
        if not self.ready:
            return  # on_ready requests a fresh snapshot once the guest connects
        queue = self.pending.setdefault(can_id, deque())
        if len(queue) >= 256:
            queue.pop()  # retain older transitions and the newest state
        queue.append(packet)

    def receive(self, packet):
        packet = bytes(packet)
        if packet == READY:
            self.pending.clear()
            self.ready = True
            self.control.append(CATALOGUE)
            self.on_ready()
        elif packet[:2] in (b'\x42\x01', b'\x42\x02'):
            self.on_frame(*parse_frame(packet))
        elif packet == b'\x42\x0d':
            self.ready = False
            self.pending.clear()
        elif len(packet) == 3 and packet[:2] == b'\x42\x0f':
            pass  # peer acknowledged catalogue
        else:
            raise ValueError('unknown VuC packet')

    def flush(self):
        """Send eligible packets; a full transport leaves packets queued for retry."""
        while self.control:
            try:
                self.send(self.control[0])
            except BlockingIOError:
                return
            self.control.popleft()
        if not self.ready:
            return
        for can_id in list(self.pending):
            now = self.clock()
            if can_id in self.last_sent and now < self.last_sent[can_id] + GAP:
                continue
            queue = self.pending[can_id]
            try:
                self.send(queue[0])
            except BlockingIOError:
                return
            self.last_sent[can_id] = self.clock()
            queue.popleft()
            if not queue:
                del self.pending[can_id]
