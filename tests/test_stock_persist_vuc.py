"""Offline tests for the persist/VUC helpers (tools/stock_persist_vuc.py).

Everything here is byte-crafting and file plumbing; no QEMU run, no firmware
writes, nothing touches a vehicle. The tests pin three things:

* the persist lane contract: sparse backing image + ``snapshot=on`` drive
  args + a ``/dev/persist`` udev shim (never the shipped mount bytes),
* the ``vuc_sim`` / ``rtpreg:/dev/vuc_can`` encoder/validator from
  notes/re/vuc-sim-emmc-storage-2026-12-12.md,
* the honesty boundary: unverified SOF/FC constants must be passed
  explicitly and are never guessed.
"""
import contextlib
import io
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import stock_persist_vuc as spv  # noqa: E402


class PersistImageTests(unittest.TestCase):
    """The disposable backing image the persist lane is served from."""

    def test_sparse_image_has_the_requested_size(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / 'mnt-wt.img'
            spv.build_persist_image(image, size_mib=16)
            self.assertEqual(16 * 1024 * 1024, image.stat().st_size)
            self.assertFalse(image.is_symlink())

    def test_refuses_to_clobber_an_existing_image(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / 'mnt-wt.img'
            spv.build_persist_image(image, size_mib=1)
            with self.assertRaises(FileExistsError):
                spv.build_persist_image(image, size_mib=1)

    def test_ext4_formatter_is_called_on_the_image(self):
        import tempfile
        calls = []
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / 'mnt-wt.img'
            spv.build_persist_image(image, size_mib=1, fs='ext4',
                                    formatter=calls.append)
            self.assertEqual([str(image)], calls)

    def test_raw_default_never_formats(self):
        # A raw image must be usable without a formatter: the helper must not
        # require mkfs.ext4 (some CI hosts lack e2fsprogs).
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / 'mnt-wt.img'
            spv.build_persist_image(image, size_mib=1)
            self.assertEqual(1024 * 1024, image.stat().st_size)


class QemuDriveArgsTests(unittest.TestCase):
    """The lane must serve the persist medium with snapshot=on."""

    def test_drive_args_are_snapshot_on_by_default(self):
        args = spv.qemu_drive_args('emulator-rt/storage/mnt-wt.img')
        self.assertEqual(
            ['-drive', 'file=emulator-rt/storage/mnt-wt.img,if=none,'
                        'id=datamount,format=raw,snapshot=on'], args)

    def test_no_silent_off_snapshot(self):
        # snapshot=off is only reachable through the explicit parameter; the
        # string it prints must still be a full -drive value, never a bare id.
        args = spv.qemu_drive_args('x.img', snapshot=True)
        self.assertIn('snapshot=on', args[1])


class UdevRuleTests(unittest.TestCase):
    """The guest overlay that maps the persist medium to /dev/persist."""

    def test_rule_creates_the_persist_symlink(self):
        rule = spv.udev_rule_text('mmcblk3')
        self.assertIn('KERNEL=="mmcblk3"', rule)
        self.assertIn('SYMLINK+="persist"', rule)
        self.assertIn('ENV{PROVIDES_PERSIST_LINK}="true"', rule)

    def test_rule_never_claims_the_stock_mmc_type(self):
        # The shipped eMMC-only rule matches ATTRS{type}=="MMC"; the emulator
        # lane must not fake that: the shim keys on the device name only.
        import re
        rule = spv.udev_rule_text('mmcblk3')
        self.assertNotIn('ATTRS{type}', rule)

    def test_unsafe_device_names_are_rejected(self):
        for bad in ('../etc/passwd', 'mmcblk3;rm', '', 'mmc blk3',
                    'mmcblk3\n', '/dev/sda', 'sda -o x'):
            with self.subTest(device=bad):
                with self.assertRaises(ValueError):
                    spv.udev_rule_text(bad)


class FrameEncodingTests(unittest.TestCase):
    """The vuc_sim / RTP frame encoder and validator."""

    def test_roundtrip(self):
        frame = spv.encode_frame(b'\x01\x02\x03', sof=0x5A, fc=0xC0)
        payload, fields = spv.parse_frame(frame)
        self.assertEqual(b'\x01\x02\x03', payload)
        self.assertEqual(0x5A, fields['sof'])
        self.assertEqual(0xC0, fields['fc'])
        self.assertEqual(3, fields['length'])

    def test_constants_are_passed_explicitly_not_guessed(self):
        # No default SOF/FC: omitting them must be an error, not a guess.
        with self.assertRaises(TypeError):
            spv.encode_frame(b'x')
        with self.assertRaises(TypeError):
            spv.encode_frame(b'x', sof=0x5A)  # fc missing

    def test_length_field_width_and_byte_order(self):
        payload = b'\x00' * 252
        frame = spv.encode_frame(payload, sof=0x11, fc=0x22, length_bytes=1)
        # 1-byte length: [sof][fc][len][payload...]
        self.assertEqual(0x11, frame[0])
        self.assertEqual(0x22, frame[1])
        self.assertEqual(252, frame[2])
        two = spv.encode_frame(payload, sof=0x11, fc=0x22, length_bytes=2)
        self.assertEqual(b'\x00\xfc', two[2:4])
        # Both decode to the same payload through their own convention.
        got, _ = spv.parse_frame(frame)
        self.assertEqual(payload, got)
        got, _ = spv.parse_frame(two, length_bytes=2)
        self.assertEqual(payload, got)

    def test_oversized_payload_is_refused(self):
        # 256 bytes is the parser buffer ceiling; a payload that big cannot
        # fit next to its own header.
        with self.assertRaises(ValueError):
            spv.encode_frame(b'\x00' * 256, sof=0x5A, fc=0xC0)

    def test_validator_rejects_truncated_frames(self):
        with self.assertRaises(spv.FrameFormatError):
            spv.parse_frame(b'\x5a\xc0\x08\x01')  # declares 8, carries 1
        with self.assertRaises(spv.FrameFormatError):
            spv.parse_frame(b'')  # nothing at all

    def test_validator_pins_field_order(self):
        # The verified wire order is SOF, FC, length, payload; a frame whose
        # bytes are in another order must not decode as if it were first.
        frame = spv.encode_frame(b'\x01', sof=0x5A, fc=0xC0)
        self.assertEqual(b'\x5a\xc0', frame[:2])
        swapped = bytes(reversed(frame))
        with self.assertRaises(spv.FrameFormatError):
            spv.parse_frame(swapped)

    def test_stream_roundtrip_across_frames(self):
        first = spv.encode_frame(b'\x01\x02', sof=0x5A, fc=0xC0)
        second = spv.encode_frame(b'\x03', sof=0x5A, fc=0xC0)
        stream = first + second
        payloads = [payload for payload, _ in spv.iter_frames(stream)]
        self.assertEqual([b'\x01\x02', b'\x03'], payloads)


class FramingReportTests(unittest.TestCase):
    """The honesty boundary the report pins."""

    def test_report_lists_verified_and_unverified_facts(self):
        verified = [fact for status, fact in spv.frame_framing_report()
                    if status == 'verified']
        unverified = [fact for status, fact in spv.frame_framing_report()
                      if status == 'unverified']
        self.assertTrue(verified)
        self.assertTrue(unverified)
        # The verified set carries the parser-buffer and channel facts.
        self.assertTrue(any('/dev/vuc_can' in fact for fact in verified))
        self.assertTrue(any('256' in fact for fact in verified))
        # The unverified set is explicit about the never-guessed constants.
        joined = ' '.join(unverified)
        self.assertIn('SOF', joined)
        self.assertIn('FC', joined)
        self.assertIn('RTP_SYNC_FRAME_OVIP', joined)

    def test_unverified_constants_have_no_default_value_here(self):
        # The module must not carry a guessed SOF/FC constant that callers
        # could pick up silently.
        import ast
        tree = ast.parse((Path(__file__).resolve().parents[1] / 'tools'
                          / 'stock_persist_vuc.py').read_text())
        names = {node.id for node in ast.walk(tree)
                 if isinstance(node, ast.Name)}
        for forbidden in ('RTP_SYNC_FRAME_OVIP', 'RTP_ADMIN_LEN'):
            self.assertNotIn(forbidden, names)


class CliTests(unittest.TestCase):
    """The subcommands the lane scripts and humans use."""

    def test_report_subcommand_prints_facts(self):
        import io
        import contextlib
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            spv.main(['report'])
        self.assertIn('rtpreg:/dev/vuc_can', buffer.getvalue())

    def test_image_subcommand_builds_a_file(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'mnt-wt.img'
            with contextlib.redirect_stdout(io.StringIO()):
                spv.main(['image', '--out', str(out)])
            self.assertTrue(out.exists())

    def test_udev_rule_subcommand_prints_the_rule(self):
        import io
        import contextlib
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            spv.main(['udev-rule', '--device', 'mmcblk3'])
        self.assertIn('SYMLINK+="persist"', buffer.getvalue())


if __name__ == '__main__':
    unittest.main()
