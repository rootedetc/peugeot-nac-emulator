import struct
import unittest

from tools.carplay_iap2_wire import (
    Flag, Packet, control, decode_control, descriptors, packets,
)


class WireTests(unittest.TestCase):
    ack = bytes.fromhex('ff5a0009400102005b')
    data = bytes.fromhex('ff5a00174001020a43 4040000d123400070001616263 ff')

    def test_fixed_vectors(self):
        msg = control(0x1234, [(1, b'abc')])
        frames = [Packet(Flag.ACK, 1, 2), Packet(Flag.ACK, 1, 2, 10, msg)]
        self.assertEqual(list(packets(self.ack + self.data)), frames)
        self.assertEqual(b''.join(p.encode() for p in frames), self.ack + self.data)
        self.assertEqual(decode_control(msg), (0x1234, [(1, b'abc')]))

    def test_flags_and_boundaries(self):
        for flag in (Flag.SYN, Flag.SYN | Flag.ACK, Flag.EAK, Flag.RST, Flag.SLP):
            p = Packet(flag, 255, 0)
            self.assertEqual(Packet.decode(p.encode()), p)
        p = Packet(Flag.ACK, 0, 255, 1, bytes(65525))
        self.assertEqual(Packet.decode(p.encode()), p)
        with self.assertRaises(ValueError):
            Packet(Flag.ACK, 0, 0, 1, bytes(65526)).encode()

    def test_corruption(self):
        for i in range(len(self.data)):
            bad = bytearray(self.data)
            bad[i] ^= 1
            with self.assertRaises(ValueError):
                Packet.decode(bytes(bad))
        for tail in (b'\xff', self.data[:-1], bytes(9)):
            with self.assertRaises(ValueError):
                list(packets(self.ack + tail))

    def test_control_lengths(self):
        params = [(1, b''), (1, b'ab')]
        self.assertEqual(decode_control(control(2, params)), (2, params))
        for raw in ('4040000600', '4040000a000100030000', '4040000a000100050000'):
            with self.assertRaises(ValueError):
                decode_control(bytes.fromhex(raw))


class FunctionFSTests(unittest.TestCase):
    fs = bytes.fromhex('0904000002fff00001 07050102400000 07058202400000')
    hs = fs.replace(b'\x40\x00', b'\x00\x02')

    def test_ep0_layouts(self):
        for magic, fields in ((1, [3, 3]), (3, [3, 3, 3])):
            size = 8 + 4 * len(fields) + 46
            head = struct.pack('<II' + 'I'*len(fields), magic, size, *fields)
            self.assertEqual(descriptors(head + self.fs + self.hs),
                             {'FS': {1: 64, 130: 64}, 'HS': {1: 512, 130: 512}})
        self.assertEqual(descriptors(struct.pack('<IIII', 3, 39, 2, 3) + self.hs),
                         {'HS': {1: 512, 130: 512}})

    def test_reject_bad_ep0(self):
        valid = struct.pack('<IIII', 3, 39, 1, 3) + self.fs
        for offset, value in ((0, 2), (4, 38), (8, 4), (12, 4), (20, 1),
                              (27, 0), (28, 3), (29, 65), (34, 2)):
            bad = bytearray(valid)
            bad[offset] = value
            with self.assertRaises(ValueError, msg=str(offset)):
                descriptors(bad)
