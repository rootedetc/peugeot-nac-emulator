#!/usr/bin/env python3
"""Unit tests for tools/drive_content_readout.py (offline; no QEMU, no firmware).

The classifier is the acceptance gate for the Drive (D4) content run, so these
tests pin the two properties that matter most:

  * it must NEVER report `content` on the 2026-12-06 shape (sensor ids
    registered, content region empty), and
  * it must NEVER report `content` when the region has pixels that did not come
    from the mock OBC values (region-only).

Run: python3 -m unittest tests.test_drive_content_readout -q
"""
from __future__ import annotations

import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import drive_content_readout as D  # noqa: E402


def _png(width: int, height: int, fill: tuple[int, int, int],
         box: tuple[int, int, int, int] | None = None) -> bytes:
    rows = bytearray()
    for y in range(height):
        rows.append(0)
        for x in range(width):
            on = box is not None and box[0] <= x < box[2] and box[1] <= y < box[3]
            rows += bytes(fill) if (on or box is None) else b'\x00\x00\x00'

    def chunk(tag: bytes, body: bytes) -> bytes:
        return (struct.pack('>I', len(body)) + tag + body
                + struct.pack('>I', zlib.crc32(tag + body) & 0xFFFFFFFF))

    return (b'\x89PNG\r\n\x1a\n'
            + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(bytes(rows), 6))
            + chunk(b'IEND', b''))


LAUNCH = ('NAC_TILE_APP_LAUNCH tile=drive pid=3163 port=6361 '
          'bin=/usr/bin/ovip/Vehicle/DriveApplication/DriveApplication\n')
REGISTER = ('NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=53 total=53 '
            'ids=346,368,374,382,383,384,404,473,487,489,755\n')
CONSO = ('CObcLogic::processDatLiConsoValid() - Received signal SIG_ID_CONSO_ODB '
         'with value = 62\n')
# The other shipped value decoders on DRIVE_3515 (strings verified verbatim in
# DriveApplication afe6c07b…): the Instant tab's consumption, the Trip tabs'
# consumption, and the multi-byte range value.
CONSO_INST = ('CObcLogic::processDatLiConsoInst() - Received signal '
              'SIG_ID_CONSO_INSTANTANEE with value = 12\n')
CONSO_TRAJ = ('CObcLogic::processDatLiConsoTrajet() - Received signal '
              'SIG_ID_CONSO_TRAJET1 or SIG_ID_CONSO_TRAJET2  with value =  4\n')
AUTONOMIE = ('CObcLogic::processDatLiAutonomie - Received signal '
             'SIG_ID_AUTONOMIE with value = 512\n')
NOTIFY = ('CObcLogic::notify() - Received Notification for '
          'ID_INFOS_GEN_ODB_SIG_IDS_LIST , ID_INFOS_TRAJET1_ODB_SIG_IDS_LIST '
          '& ID_INFOS_TRAJET2_ODB_SIG_IDS_LIST \n')
GATE = 'CObcLogic::notify() - Obc not is in STATE_OBC_PRESENT state = 0\n'
FRAME = {'nonblack': 19599, 'w': 1920, 'h': 720, 'stream': 'drive',
         'sequence': 11, 'sha256': 'ab' * 32}
SUMMARY = {'detail': {'drive': {'open': True, 'frame': FRAME}}}


class DriveContentReadoutTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = Path(tempfile.mkdtemp(prefix='drive-content-test-'))
        cls.black = cls.tmp / 'black.png'
        cls.black.write_bytes(_png(1920, 720, (0, 0, 0), box=(0, 0, 0)))
        cls.box = cls.tmp / 'box.png'
        cls.box.write_bytes(_png(1920, 720, (0x20, 0x60, 0xA0), box=(400, 200, 900, 400)))

    # ---- the regression that this package exists to prevent ----------------
    def test_2026_12_06_shape_is_no_content(self) -> None:
        rec = D.classify(LAUNCH + REGISTER, SUMMARY, self.black)
        self.assertEqual(rec['verdict'], 'no-content')
        self.assertEqual(rec['region_nonblack'], 0)
        self.assertEqual(rec['obc_values_seen'], [])
        self.assertIn('sensor ids alone are not rendering', rec['reason'])

    def test_registered_ids_are_not_rendering(self) -> None:
        """25 post-launch registrations with an empty region is still no-content."""
        many = LAUNCH + ''.join(REGISTER for _ in range(25))
        rec = D.classify(many, SUMMARY, self.black)
        self.assertEqual(rec['verdict'], 'no-content')
        self.assertEqual(rec['console']['post_launch_registers'], 25)

    # ---- pixels alone must not pass ---------------------------------------
    def test_pixels_without_obc_chain_is_region_only(self) -> None:
        rec = D.classify(LAUNCH + REGISTER, SUMMARY, self.box)
        self.assertEqual(rec['verdict'], 'region-only')
        self.assertGreater(rec['region_nonblack'], 0)

    def test_presence_gate_is_diagnostic_not_pass(self) -> None:
        rec = D.classify(LAUNCH + REGISTER + GATE, SUMMARY, self.box)
        self.assertEqual(rec['verdict'], 'region-only')
        self.assertEqual(rec['console']['chain_counts']['obc_gate'], 1)

    def test_pixels_with_obc_value_is_content(self) -> None:
        rec = D.classify(LAUNCH + REGISTER + CONSO, SUMMARY, self.box)
        self.assertEqual(rec['verdict'], 'content')
        self.assertIn('conso_odb', rec['obc_values_seen'])
        self.assertTrue(rec['accept_line'].startswith('ACCEPT region_nonblack='))

    def test_every_shipped_value_decoder_is_a_value_marker(self) -> None:
        """Instant/Trip consumption and the multi-byte range are values too.

        Regression: only conso_odb/auton_odb/vit_moy/dist_trajet were listed,
        so a run that decoded the Instant tab's consumption (the first tab's
        primary value) classified as region-only.
        """
        for line, name in ((CONSO_INST, 'conso_inst'),
                           (CONSO_TRAJ, 'conso_traj'),
                           (AUTONOMIE, 'autonomie')):
            rec = D.classify(LAUNCH + REGISTER + line, SUMMARY, self.box)
            self.assertEqual(rec['verdict'], 'content', name)
            self.assertIn(name, rec['obc_values_seen'])

    def test_notify_without_a_value_is_still_region_only(self) -> None:
        """The notification alone (no decoder line) must not pass."""
        rec = D.classify(LAUNCH + REGISTER + NOTIFY, SUMMARY, self.box)
        self.assertEqual(rec['verdict'], 'region-only')
        self.assertEqual(rec['console']['chain_counts']['obc_notify'], 1)
        self.assertEqual(rec['obc_values_seen'], [])

    # ---- fail-closed on absent evidence -----------------------------------
    def test_missing_evidence_is_no_claim(self) -> None:
        for console, summary, label in (
            (None, SUMMARY, 'console'),
            (LAUNCH + REGISTER, None, 'summary'),
            (None, None, 'both'),
        ):
            rec = D.classify(console, summary, self.box)
            self.assertEqual(rec['verdict'], 'no-claim', label)
            self.assertIn('missing evidence', rec['reason'])

    def test_unreadable_png_is_no_claim(self) -> None:
        rec = D.classify(LAUNCH + REGISTER + CONSO, SUMMARY, self.tmp / 'absent.png')
        self.assertEqual(rec['verdict'], 'no-claim')
        self.assertIn('not measurable', rec['reason'])

    def test_no_launch_no_register_no_frame(self) -> None:
        self.assertEqual(D.classify(REGISTER, SUMMARY, self.box)['verdict'], 'no-launch')
        self.assertEqual(D.classify(REGISTER + LAUNCH, SUMMARY, self.box)['verdict'],
                         'no-register')
        self.assertEqual(D.classify(LAUNCH + REGISTER + CONSO,
                                    {'detail': {'drive': {}}}, self.box)['verdict'],
                         'no-frame')

    def test_threshold_is_respected(self) -> None:
        rec = D.classify(LAUNCH + REGISTER + CONSO, SUMMARY, self.box, threshold=10 ** 9)
        self.assertEqual(rec['verdict'], 'no-content')

    # ---- region geometry ---------------------------------------------------
    def test_region_geometry_is_the_2026_12_06_one(self) -> None:
        rec = D.classify(LAUNCH + REGISTER + CONSO, SUMMARY, self.box)
        self.assertEqual(rec['region'], {'x0': 360, 'x1': 1560, 'y0': 120, 'y1': 600})

    def test_pixels_outside_region_do_not_count(self) -> None:
        """A box painted only in the tab bar (y=640) is NOT content."""
        png = self.tmp / 'tabbar.png'
        png.write_bytes(_png(1920, 720, (0x20, 0x60, 0xA0), box=(400, 620, 1500, 700)))
        rec = D.classify(LAUNCH + REGISTER + CONSO, SUMMARY, png)
        self.assertEqual(rec['verdict'], 'no-content')
        self.assertEqual(rec['region_nonblack'], 0)

    # ---- honesty invariants ------------------------------------------------
    def test_honesty_invariants_always_false(self) -> None:
        for png in (self.black, self.box):
            rec = D.classify(LAUNCH + REGISTER + CONSO, SUMMARY, png)
            self.assertIs(rec['vehicle_tested'], False)
            self.assertIs(rec['installable'], False)
            self.assertIs(rec['installability_verified'], False)

    def test_registered_ids_are_separate_from_render_proof(self) -> None:
        """The record keeps `console` evidence distinct from `region_nonblack`."""
        rec = D.classify(LAUNCH + REGISTER + CONSO, SUMMARY, self.box)
        self.assertIn('console', rec)
        self.assertIn('region_nonblack', rec)
        self.assertNotIn('rendered_values', rec)   # never claim a value was drawn


class SelfTestTest(unittest.TestCase):
    def test_builtin_self_test_passes(self) -> None:
        self.assertEqual(D.main(['--self-test']), 0)


if __name__ == '__main__':
    unittest.main()
