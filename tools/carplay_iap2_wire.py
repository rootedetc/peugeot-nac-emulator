"""Offline iAP2 packet and FunctionFS ep0 capture inspector.

python3 tools/carplay_iap2_wire.py packets capture.bin [--control-session 10]
python3 tools/carplay_iap2_wire.py descriptors ep0.bin

Start at a link packet boundary after detection. Control session IDs come
from SYN negotiation. No USB access, authentication or session state machine.
"""
import argparse
from dataclasses import dataclass
from enum import IntFlag
from pathlib import Path
import struct


class Flag(IntFlag):
    SYN = 0x80
    ACK = 0x40
    EAK = 0x20
    RST = 0x10
    SLP = 0x08


def checksum(data):
    return bytes([-sum(data) & 255])


@dataclass(frozen=True)
class Packet:
    flags: Flag
    seq: int
    ack: int
    session: int = 0
    payload: bytes = b''

    def encode(self):
        size = 9 + len(self.payload) + bool(self.payload)
        if size > 65535 or int(self.flags) & ~0xf8:
            raise ValueError('invalid length or reserved flags')
        head = struct.pack('>HHBBBB', 0xff5a, size, self.flags, self.seq,
                           self.ack, self.session)
        return head + checksum(head) + self.payload + (
            checksum(self.payload) if self.payload else b'')

    @classmethod
    def decode(cls, raw):
        if len(raw) < 9 or raw[:2] != b'\xffZ':
            raise ValueError('short header or bad SOP')
        size, flags, seq, ack, session = struct.unpack_from('>HBBBB', raw, 2)
        if size != len(raw) or size == 10 or flags & 7:
            raise ValueError('invalid length or reserved flags')
        if sum(raw[:9]) & 255 or sum(raw[9:]) & 255:
            raise ValueError('bad link checksum')
        return cls(Flag(flags), seq, ack, session, raw[9:-1])


def packets(raw):
    pos = 0
    while pos < len(raw):
        size = int.from_bytes(raw[pos+2:pos+4], 'big')
        yield Packet.decode(raw[pos:pos+size])
        pos += size


def control(message_id, parameters=()):
    """Parameters are ordered (ID, bytes) pairs, including repeated IDs."""
    body = b''.join(struct.pack('>HH', len(data) + 4, key) + data
                    for key, data in parameters)
    return struct.pack('>HHH', 0x4040, len(body) + 6, message_id) + body


def decode_control(raw):
    if len(raw) < 6 or raw[:2] != b'@@':
        raise ValueError('invalid control header')
    size, message = struct.unpack_from('>HH', raw, 2)
    if size != len(raw):
        raise ValueError('control length mismatch')
    params = []
    pos = 6
    while pos < size:
        length = int.from_bytes(raw[pos:pos+2], 'big')
        if length < 4 or pos + length > size:
            raise ValueError('invalid parameter length')
        key = int.from_bytes(raw[pos+2:pos+4], 'big')
        params.append((key, raw[pos+4:pos+length]))
        pos += length
    return message, params


def descriptors(raw):
    """Validate a single vendor bulk IN/OUT interface, FFS v1 or FS/HS v2."""
    if len(raw) < 16:
        raise ValueError('short ep0 write')
    magic, size, flags = struct.unpack_from('<III', raw)
    if size != len(raw) or magic not in (1, 3):
        raise ValueError('invalid FunctionFS header')
    pos = 8 if magic == 1 else 12
    if magic == 1:
        flags = 3
    if flags not in (1, 2, 3):
        raise ValueError('only FS/HS descriptor sets supported')
    speeds = [s for bit, s in ((1, 'FS'), (2, 'HS')) if flags & bit]
    counts = {}
    for speed in speeds:
        if pos + 4 > size:
            raise ValueError('missing descriptor count')
        counts[speed] = struct.unpack_from('<I', raw, pos)[0]
        pos += 4
    result = {}
    identity = None
    for speed, count in counts.items():
        if magic == 1 and not count:
            continue
        interface = raw[pos:pos+9]
        if (count != 3 or len(interface) != 9 or
                interface[:6] != bytes.fromhex('09 04 00 00 02 ff')):
            raise ValueError('expected one vendor interface with two endpoints')
        pos += 9
        endpoints = {}
        for _ in range(2):
            ep = raw[pos:pos+7]
            if len(ep) != 7 or ep[:2] != b'\x07\x05' or ep[3] != 2:
                raise ValueError('expected bulk endpoint')
            address = ep[2]
            mps = int.from_bytes(ep[4:6], 'little')
            if address & 0x70 or not address & 15 or mps not in (
                    (512,) if speed == 'HS' else (8, 16, 32, 64)):
                raise ValueError('invalid address or packet size')
            endpoints[address] = mps
            pos += 7
        if {a >> 7 for a in endpoints} != {0, 1}:
            raise ValueError('need both IN and OUT')
        current = interface, tuple(endpoints)
        if identity and identity != current:
            raise ValueError('inconsistent speed layouts')
        identity = current
        result[speed] = endpoints
    if not result or pos != size:
        raise ValueError('empty or trailing descriptor data')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kind', choices=['packets', 'descriptors'])
    parser.add_argument('capture', type=Path)
    parser.add_argument('--control-session', type=lambda v: int(v, 0))
    args = parser.parse_args()
    data = args.capture.read_bytes()
    try:
        if args.kind == 'descriptors':
            print(descriptors(data))
        else:
            for pkt in packets(data):
                print(pkt)
                if pkt.session == args.control_session and pkt.payload:
                    print(decode_control(pkt.payload))
    except ValueError as exc:
        parser.error(str(exc))
