"""Host-internal viewer input record parser.

The AppKit viewer sends view-local coordinates plus the displayed geometry over
a local pipe; the transport must tolerate fragmented reads, junk, several
records in one read, and a legacy already-mapped NACI record. No QEMU or GUI.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from rt_viewer import INPUT_PACKET, VIEW_INPUT_PACKET  # noqa: E402
from rt_viewer_mac import parse_viewer_input  # noqa: E402


def view_record(kind, x, y, vw, vh, fw, fh):
    return VIEW_INPUT_PACKET.pack(b"NACV", kind, x, y, vw, vh, fw, fh)


def legacy_record(kind, x, y):
    return INPUT_PACKET.pack(b"NACI", kind, x, y)


class ParseViewerInputTests(unittest.TestCase):
    def test_complete_view_record(self):
        buf = bytearray(view_record(1, 10, 20, 900, 500, 400, 240))
        self.assertEqual(parse_viewer_input(buf),
                         [("view", 1, 10, 20, 900, 500, 400, 240)])
        self.assertFalse(buf)

    def test_fragmented_record_is_kept_until_complete(self):
        raw = view_record(2, 399, 239, 400, 265, 400, 240)
        buf = bytearray()
        for byte in raw[:-1]:
            buf.append(byte)
            self.assertEqual(parse_viewer_input(buf), [])
        buf.append(raw[-1])
        self.assertEqual(parse_viewer_input(buf),
                         [("view", 2, 399, 239, 400, 265, 400, 240)])

    def test_magic_straddling_a_read(self):
        raw = view_record(1, 1, 2, 3, 4, 5, 6)
        buf = bytearray(raw[:3])
        self.assertEqual(parse_viewer_input(buf), [])
        self.assertEqual(bytes(buf), b"NAC")
        buf.extend(raw[3:])
        self.assertEqual(parse_viewer_input(buf),
                         [("view", 1, 1, 2, 3, 4, 5, 6)])

    def test_two_records_one_read_keep_order(self):
        buf = bytearray(view_record(1, 1, 2, 3, 4, 5, 6)
                        + view_record(2, 7, 8, 9, 10, 11, 12))
        self.assertEqual(parse_viewer_input(buf), [
            ("view", 1, 1, 2, 3, 4, 5, 6),
            ("view", 2, 7, 8, 9, 10, 11, 12),
        ])

    def test_junk_before_a_record_is_dropped(self):
        buf = bytearray(b"garbage\x00\xff" + view_record(1, 4, 5, 6, 7, 8, 9))
        self.assertEqual(parse_viewer_input(buf),
                         [("view", 1, 4, 5, 6, 7, 8, 9)])

    def test_unknown_kind_is_dropped_but_following_record_survives(self):
        buf = bytearray(view_record(3, 1, 2, 3, 4, 5, 6)
                        + view_record(1, 9, 8, 7, 6, 5, 4))
        self.assertEqual(parse_viewer_input(buf),
                         [("view", 1, 9, 8, 7, 6, 5, 4)])

    def test_legacy_naci_record_is_accepted(self):
        buf = bytearray(legacy_record(1, 320, 240))
        self.assertEqual(parse_viewer_input(buf), [("legacy", 1, 320, 240)])
        self.assertFalse(buf)

    def test_mixed_legacy_and_view_records(self):
        buf = bytearray(legacy_record(0, 1, 2)
                        + view_record(2, 3, 4, 5, 6, 7, 8))
        self.assertEqual(parse_viewer_input(buf), [
            ("legacy", 0, 1, 2),
            ("view", 2, 3, 4, 5, 6, 7, 8),
        ])

    def test_junk_only_buffer_keeps_at_most_a_partial_magic(self):
        buf = bytearray(b"complete garbage")
        self.assertEqual(parse_viewer_input(buf), [])
        self.assertEqual(len(buf), 3)


if __name__ == "__main__":
    unittest.main()
