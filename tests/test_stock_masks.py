"""Offline checks for the stock lane's build-time mask and environment knobs."""
import os
import unittest
from unittest import mock

from tools import stock_full_boot as sfb


class MaskTextTest(unittest.TestCase):
    def test_default_mask_keeps_the_stock_clock_daemon(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop('NAC_RT_DATETIME_DAEMON', None)
            self.assertNotIn('date-and-time.service', sfb.mask_text().decode())

    def test_datetime_daemon_knob_adds_one_mask_line(self):
        with mock.patch.dict(os.environ, {'NAC_RT_DATETIME_DAEMON': '1'}):
            self.assertNotIn('date-and-time.service', sfb.mask_text().decode())
        with mock.patch.dict(os.environ, {'NAC_RT_DATETIME_DAEMON': '0'}):
            text = sfb.mask_text().decode()
            units = [l for l in text.splitlines()
                     if l.strip() and not l.startswith('#')]
            self.assertEqual(units.count('date-and-time.service'), 1)
            self.assertEqual(text.count('date-and-time.service'), 1)
            # The stock list itself must survive unchanged.
            base = [l for l in (sfb.OVERLAY / 'mask.list').read_text().splitlines()
                    if l.strip() and not l.startswith('#')]
            self.assertEqual(units[:len(base)], base)


if __name__ == '__main__':
    unittest.main()
