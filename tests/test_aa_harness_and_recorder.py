import datetime
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools import aa_harness, can_replay, can_signal_recorder
from tools.protocols import aa_sensors_pipe, cluster_export


class HarnessTests(unittest.TestCase):
    def test_patch_and_hub(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            src, dst = root / 'in', root / 'out'
            original = b'<create>NmeCreateDeviceVIV</create><create>NmeCreateCodecVPU</create><create_dll>NmeVideoVPU</create_dll>'
            src.write_bytes(original)
            aa_harness.main(['--patch-cinemo', str(src), str(dst)])
            self.assertEqual(src.read_bytes(), original)
            self.assertIn(b'NmeCreateDeviceNullVideo', dst.read_bytes())
            with self.assertRaises(SystemExit):
                aa_harness.main(['--patch-cinemo', str(src), str(src)])
            aa_harness.main(['--stage-usb-hub', d])
            self.assertEqual((root / 'usb1' / 'speed').read_text(), '480\n')

    def test_send_and_rewrite(self):
        with patch.object(aa_harness, 'write_frame') as write:
            aa_harness.main(['--send-fuel', '--sequence', '3', '--level', '42', '--low', 'false'])
            write.assert_called_once_with('/tmp/AndroidAutoPipe', aa_sensors_pipe.build_fuel_frame(3, 42, None, False))
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d) / 'in', Path(d) / 'out'
            src.write_bytes(cluster_export.encode_export_frame(20, [(9, b'title')], 1))
            aa_harness.main(['--rewrite-cluster-source', str(src), str(dst)])
            self.assertEqual(dst.read_bytes(), cluster_export.rewrite_export_source(src.read_bytes()))

    def test_single_write(self):
        with patch('tools.aa_harness.os.open', return_value=7), patch('tools.aa_harness.os.write', return_value=1) as write, patch('tools.aa_harness.os.close') as close:
            with self.assertRaises(OSError):
                aa_harness.write_frame('pipe', b'abc')
            write.assert_called_once_with(7, b'abc')
            close.assert_called_once_with(7)


class RecorderReplayTests(unittest.TestCase):
    def test_format_parse_and_reject(self):
        line = can_signal_recorder.format_line(datetime.datetime(2020, 1, 1, 12, 3, 4, 567999), 331, b'\x00\xff')
        self.assertEqual(line, '12:03:04.567\t331\t00ff\n')
        self.assertEqual(can_signal_recorder.parse_line(line), (43384567, 331, b'\x00\xff'))
        for bad in ['24:00:00.000\t1\t00', '00:00:00.000\t1\tf', 'bad', '00:00:00.000\t-1\t00']:
            with self.assertRaises(ValueError):
                can_signal_recorder.parse_line(bad)

    def test_positions_and_replay(self):
        with tempfile.TemporaryDirectory() as d:
            table = Path(d) / 'table'
            table.write_text('## RX 0x123 test\n  s331 bit=1.7 len=8\n## TX 0x234 test\n  s332 bit=1.7 len=8\n')
            mapping = can_replay.positions(table)
            self.assertEqual(mapping, {331: (0x123, 56, 8)})
            events = can_replay.replay_events(['23:59:59.999\t331\t01\n', '00:00:00.000\t331\t02\n'], mapping)
            self.assertEqual(events, [(0, 0x123, b'\x01' + bytes(7)), (.02, 0x123, b'\x02' + bytes(7))])
            with self.assertRaises(ValueError):
                can_replay.replay_events(['broken'], mapping)
            with self.assertRaises(ValueError):
                can_replay.replay_events([], mapping, 0)

    def test_pacer_independent_ids(self):
        p = can_replay.Pacer()
        self.assertEqual([p.schedule(1, 0), p.schedule(2, 0), p.schedule(1, 0)], [0, 0, .02])


if __name__ == '__main__':
    unittest.main()
