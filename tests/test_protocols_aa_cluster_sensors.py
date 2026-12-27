# SPDX-License-Identifier: GPL-3.0-or-later
# Tests for helpers derived from DrumSlayers' GPL-3.0-or-later protocol research.
import struct
import tempfile
import unittest
from pathlib import Path

from tools.protocols import aa_cinemo as cinemo
from tools.protocols import aa_sensors_pipe as sensors
from tools.protocols import cluster_export as cluster


class CinemoTests(unittest.TestCase):
    def test_patch_and_missing_elements(self):
        xml = b'<root>' + b''.join(old for old, _ in cinemo._PATCHES) + b'</root>'
        patched = cinemo.patch_cinemo_xml(xml)
        for old, new in cinemo._PATCHES:
            self.assertNotIn(old, patched)
            self.assertIn(new, patched)
            with self.assertRaises(ValueError):
                cinemo.patch_cinemo_xml(xml.replace(old, b''))
        self.assertIn(cinemo._PATCHES[0][0], xml)

    def test_usb_hub(self):
        with tempfile.TemporaryDirectory() as directory:
            hub = cinemo.create_dummy_usb_hub(directory)
            self.assertEqual(hub, Path(directory) / 'usb1')
            self.assertEqual({p.name for p in hub.iterdir()}, {'descriptors', 'busnum', 'devnum', 'bConfigurationValue', 'speed'})
            self.assertEqual((hub / 'descriptors').read_bytes().hex(), '12010002090000406b1d020000030302010109021900010100e0000904000001090000000705810304000c')
            for name, value in [('busnum', '1\n'), ('devnum', '1\n'), ('bConfigurationValue', '1\n'), ('speed', '480\n')]:
                self.assertEqual((hub / name).read_text(), value)
            with self.assertRaises(FileExistsError):
                cinemo.create_dummy_usb_hub(directory)

    def test_focus(self):
        for kind, mapped in [('Video', 4), ('Audio', 3), ('Navigation', 3)]:
            self.assertEqual(cinemo.focus_reply(kind, 4, 'phone'), (f'set{kind}Focus', 'sii', ('phone', mapped, 1)))
            self.assertEqual(cinemo.focus_reply(kind, 2, 'phone')[2], ('phone', 2, 1))
        with self.assertRaises(ValueError):
            cinemo.focus_reply('Other', 4, 'phone')


class ClusterTests(unittest.TestCase):
    def test_export_and_rewrite(self):
        frame = cluster.encode_export_frame(cluster.SOURCE_ANDROID_AUTO, [(cluster.TITLE, b'Hi'), (cluster.COVER, b'')], pid=0x12345678)
        self.assertEqual(frame.hex(), 'a852778d130000785634121402778d0902004869778d040000')
        rewritten = cluster.rewrite_export_source(frame)
        self.assertEqual(rewritten[:11], frame[:11])
        self.assertEqual(rewritten[11], cluster.SOURCE_USB)
        self.assertEqual(rewritten[12:], frame[12:])
        self.assertEqual(cluster.encode_export_frame(0, [], pid=0)[7:11], b'\0' * 4)
        for bad in (b'', frame[:-1], frame + b'x', frame[:13] + b'xx' + frame[15:]):
            with self.assertRaises(ValueError):
                cluster.rewrite_export_source(bad)
        with self.assertRaises(ValueError):
            cluster.rewrite_export_source(frame, 256)

    def test_lvds_objects_and_padding(self):
        def obj(tag, payload):
            return bytes((tag, 0, 0, 8, 0, 1, 0)) + len(payload).to_bytes(3, 'big') + b'\x12\x34' + payload
        plain = b'abc' + obj(cluster.TITLE, b'hello') + obj(cluster.COVER, bytes(range(250)) * 300)
        padded = b''.join(plain[i:i+3] + (b'\xff' if len(plain[i:i+3]) == 3 else b'') for i in range(0, len(plain), 3))
        self.assertEqual(cluster.strip_bgrx_padding(padded), plain)
        self.assertEqual(cluster.parse_media_objects(padded), {cluster.TITLE: b'hello', cluster.COVER: bytes(range(250)) * 300})
        plain = obj(cluster.ARTIST, b'ab')[:-1]
        padded = b''.join(plain[i:i+3] + (b'\x00' if len(plain[i:i+3]) == 3 else b'') for i in range(0, len(plain), 3))
        with self.assertRaises(ValueError):
            cluster.parse_media_objects(padded)
        self.assertEqual(cluster.parse_media_objects(b''), {})

    def test_session_ack(self):
        self.assertEqual(cluster.build_session_ack(0xa5), bytes.fromhex('40a50000'))
        with self.assertRaises(ValueError):
            cluster.build_session_ack(256)


class SensorTests(unittest.TestCase):
    def assert_frame(self, frame, function, sequence, payload):
        self.assertEqual(frame[:2], b'\xaa\xaa')
        self.assertEqual(len(frame), 83 + len(payload))
        mark, version, kind, length, sender, seq = sensors.HEADER.unpack(frame[2:82])
        self.assertEqual((mark.rstrip(b'\0'), version.rstrip(b'\0'), kind, length, sender.rstrip(b'\0'), seq),
                         (b'aap', b'1.0', function, len(payload), b'nac508-bridge', sequence))
        self.assertEqual(frame[82:-1], payload)
        self.assertEqual(frame[-1], sensors.fletcher8(frame[2:-1]))

    def test_checksum(self):
        self.assertEqual(sensors.fletcher8(b''), 0)
        self.assertEqual(sensors.fletcher8(bytes([1, 2, 3])), 10)
        self.assertEqual(sensors.fletcher8(bytes([255, 255, 1])), 1)

    def test_fuel(self):
        payload = struct.pack('<64x?3xi?3xi??2x', True, 0, True, 123, True, False)
        self.assert_frame(sensors.build_fuel_frame(42, 0, 123, False), sensors.FUEL, 42, payload)
        self.assert_frame(sensors.build_fuel_frame(0), sensors.FUEL, 0, bytes(84))

    def test_environment(self):
        payload = struct.pack('<64x?3xi?3xi', True, -12500, True, 101325)
        self.assert_frame(sensors.build_environment_frame(7, -12.5, 101.325), sensors.ENVIRONMENT, 7, payload)
        self.assert_frame(sensors.build_environment_frame(0), sensors.ENVIRONMENT, 0, bytes(80))

    def test_limits(self):
        self.assertEqual(len(sensors.encode_frame(8, bytes(sensors.MAX_CONTENT), 0)), 83 + sensors.MAX_CONTENT)
        with self.assertRaises(ValueError):
            sensors.encode_frame(8, bytes(sensors.MAX_CONTENT + 1), 0)
        with self.assertRaises(ValueError):
            sensors.encode_frame(8, b'', 0, b'x' * 51)


if __name__ == '__main__':
    unittest.main()
