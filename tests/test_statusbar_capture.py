"""Offline checks for the stock B4 capture gate and lossless frame pairs."""
import struct
import tempfile
import unittest
import zlib
from pathlib import Path

from tools.stock_full_boot import FrameListener, non_null_ptr, statusbar_capture


MARKERS = """NAC_RT_STATUSBAR_ATTACH side=LW
NAC_RT_STATUSBAR_ATTACH side=RW
NAC_RT_STATUSLINE_FORCE time=1 temp=1
NAC_RT_STATUSBAR_SHARED_LAYOUT window=0x10 carousel_x=320
NAC_RT_STATUSBAR_REPARENT side=LW
NAC_RT_STATUSBAR_REPARENT side=RW
NAC_RT_GROUP side=LW depth=2 index=0 loader=0xa group=0xb item=0xc parent=0xa item_vis=1 item_window=0x10 loader_window=0x10
NAC_RT_GROUP side=RW depth=1 index=0 loader=0xd group=0xe item=0xf parent=0xd item_vis=1 item_window=0x10 loader_window=0x10
NAC_RT_STATUSBAR_FRAME seq=9 window=0x10 size=1920x720
"""


class StatusbarCaptureTest(unittest.TestCase):
    def test_requires_same_frame_sequence_and_both_live_groups(self):
        pair = (Path('capture.ppm'), Path('capture.png'))
        self.assertEqual(statusbar_capture(MARKERS, {9: pair}), (9, 'visual review required'))
        self.assertIsNone(statusbar_capture(MARKERS, {8: pair})[0])
        for incomplete in (
            MARKERS.replace('ATTACH side=RW', 'ATTACH side=?'),
            MARKERS.replace('parent=0xd', 'parent=0xa'),
            MARKERS.replace('item_window=0x10', 'item_window=0x11'),
            MARKERS.replace('item=0xf', 'item=(nil)'),
            MARKERS.replace('item=0xf', 'item=0x0'),
            MARKERS.replace('group=0xe', 'group=0x0'),
            MARKERS.replace('group=0xb', 'group=(nil)'),
            MARKERS.replace('group=0xb', 'group=0x00000000'),
            MARKERS.replace('item_vis=1', 'item_vis=0'),
            MARKERS.replace('1920x720', '1280x720'),
        ):
            with self.subTest(markers=incomplete):
                self.assertIsNone(statusbar_capture(incomplete, {9: pair})[0])

    def test_null_pointer_text_never_counts_as_attached(self):
        pair = (Path('capture.ppm'), Path('capture.png'))
        self.assertEqual(statusbar_capture(MARKERS, {9: pair}), (9, 'visual review required'))
        for null in ('0x0', '0x00', '0x00000000', '(nil)', 'nil', '0', '(null)', ''):
            for field in ('group=0xe', 'item=0xf'):
                with self.subTest(value=null, field=field):
                    broken = MARKERS.replace(field, field.split('=')[0] + '=' + null)
                    self.assertIsNone(statusbar_capture(broken, {9: pair})[0])

    def test_non_null_ptr_parses_instead_of_prefix_matching(self):
        self.assertTrue(non_null_ptr('0x12e0560'))
        self.assertTrue(non_null_ptr('0x1'))
        self.assertFalse(non_null_ptr('0x0'))
        self.assertFalse(non_null_ptr('0x00000000'))
        self.assertFalse(non_null_ptr('(nil)'))
        self.assertFalse(non_null_ptr('nil'))
        self.assertFalse(non_null_ptr(''))
        self.assertFalse(non_null_ptr(None))
        self.assertFalse(non_null_ptr('0xzz'))

    def test_frame_pair_preserves_leading_whitespace_pixels(self):
        with tempfile.TemporaryDirectory() as tmp:
            listener = FrameListener(0, Path(tmp))
            rgb = b' \t\n' + bytes(1920 * 720 * 3 - 3)
            listener._frame(8, 1920, 720, rgb[:-1])
            self.assertEqual(listener.frame_pairs, {})
            listener._frame(9, 1920, 720, rgb)
            ppm, png = listener.frame_pairs[9]
            self.assertEqual(ppm.read_bytes(), b'P6\n1920 720\n255\n' + rgb)
            data = png.read_bytes()
            self.assertEqual(struct.unpack_from('>II', data, 16), (1920, 720))
            length = struct.unpack_from('>I', data, 33)[0]
            rows = zlib.decompress(data[41:41 + length])
            stride = 1920 * 3 + 1
            self.assertEqual(b''.join(rows[y + 1:y + stride] for y in range(0, len(rows), stride)), rgb)


if __name__ == '__main__':
    unittest.main()
