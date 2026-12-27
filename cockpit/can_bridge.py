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
            self.control.clear()
            self.control.append(CATALOGUE)
            self.on_ready()
        elif packet[:2] in (b'\x42\x01', b'\x42\x02'):
            self.on_frame(*parse_frame(packet))
        elif packet == b'\x42\x0d':
            self.ready = False
            self.control.clear()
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


def bridge_to_queue(packet):
    """Channel 1 carries a complete VuC frame, including its type byte."""
    parse_frame(packet)
    return b'\x01' + bytes(packet)


def queue_to_bridge(payload):
    payload = bytes(payload)
    if payload[:1] != b'\x01':
        raise ValueError('expected CAN channel 1')
    parse_frame(payload[1:])
    return payload[1:]


class SocketTransport:
    """Drive a bridge on a connected local stream or Unix packet socket.

    The caller owns the socket and calls poll(bridge) on each event-loop tick.
    A stream record is u16 big-endian size followed by a single VuC packet.
    """
    def __init__(self, sock):
        self.sock = sock
        sock.setblocking(False)
        self.stream = getattr(sock, 'type', None) == socket.SOCK_STREAM
        self.packet_send = socket_sender(sock)
        self.input = bytearray()
        self.tail = b''
        self.tail_id = None

    def _drain(self):
        while self.tail:
            count = self.sock.send(self.tail)
            if not count:
                raise ConnectionError('CAN transport disconnected')
            self.tail = self.tail[count:]

    def send(self, packet):
        if not self.stream:
            return self.packet_send(packet)
        self._drain()
        record = len(packet).to_bytes(2, 'big') + packet
        count = self.sock.send(record)
        if not count:
            raise ConnectionError('CAN transport disconnected')
        # Once the first byte leaves, we own the rest, even across a new READY.
        self.tail = record[count:]
        self.tail_id = parse_frame(packet)[0] if self.tail and packet[:2] == b'\x42\x01' else None

    def poll(self, bridge):
        # Bound reads so a busy peer cannot starve the cyclic transmit loop.
        for _ in range(64):
            try:
                chunk = self.sock.recv(4096)
            except BlockingIOError:
                break
            if not chunk:
                raise ConnectionError('CAN transport disconnected')
            if not self.stream:
                bridge.receive(chunk)
                continue
            self.input.extend(chunk)
            while len(self.input) >= 2:
                size = int.from_bytes(self.input[:2], 'big')
                if not 2 <= size <= 13:
                    raise ValueError('invalid VuC record size')
                if len(self.input) < 2 + size:
                    break
                packet = bytes(self.input[2:2 + size])
                del self.input[:2 + size]
                bridge.receive(packet)
        try:
            self._drain()
        except BlockingIOError:
            return
        if self.tail_id is not None:
            # Pace the next frame from completion, even after a long write stall.
            bridge.last_sent[self.tail_id] = bridge.clock()
            self.tail_id = None
        bridge.flush()
