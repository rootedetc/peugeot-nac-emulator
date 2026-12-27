import unittest
from native_qemu_smoke import ppm_stats, stock_smoke_pass


class StockSmokeEvidenceTest(unittest.TestCase):
    def test_black_frame_is_not_pass(self):
        width, height, count = ppm_stats(b'P6\n2 1\n255\n' + b'\0' * 6)
        self.assertEqual((width, height, count), (2, 1, 0))
        result = {'screen_w': 1920, 'screen_h': 720,
                  'nonblack_pixels': count, 'failures': []}
        self.assertFalse(stock_smoke_pass({'report': 1}, result))
        result['nonblack_pixels'] = 1
        self.assertTrue(stock_smoke_pass({'report': 1}, result))
        self.assertFalse(stock_smoke_pass({}, result))
        result['failures'] = ['error']
        self.assertFalse(stock_smoke_pass({'report': 1}, result))

    def test_truncated_frame_rejected(self):
        with self.assertRaises(ValueError):
            ppm_stats(b'P6\n2 1\n255\n\0')


if __name__ == '__main__':
    unittest.main()
