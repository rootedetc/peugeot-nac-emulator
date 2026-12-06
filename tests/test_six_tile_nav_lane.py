"""Pin the nav lane's stock persistence prerequisites in the six-tile witness.

NavKitApp/GenKit are PCL clients.  A nav-only witness boot must start the real
persistence administrator, seed the per-unit RCTs and give PCL the systemd
cgroup name it resolves the unit from; otherwise the shipped engine logs
``unable to initialize persistence library`` and the profile holder stays
null.  These are services/data only - the check below must never allow the
witness to substitute pixels.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'tools' / 'six_tile_witness.py'


class NavLaneDefaults(unittest.TestCase):
    def setUp(self):
        self.src = SOURCE.read_text(encoding='utf-8')

    def test_nav_selection_sets_the_three_persistence_knobs(self):
        start = self.src.index("if 'nav' in SELECTED:")
        block = self.src[start:self.src.index('# Opt-in HOME-path trace', start)]
        for knob in ('NAC_RT_APP_SERVICES', 'NAC_RT_SEED_RCT_NAV',
                     'NAC_RT_FAKE_UNITS'):
            self.assertRegex(
                block, r"setdefault\('%s',\s*'1'\)" % re.escape(knob), knob)

    def test_defaults_are_setdefault_not_forced(self):
        # A caller must still be able to run the nav lane with the services off
        # for a contrast boot; the witness only supplies the stock values.
        for line in self.src.splitlines():
            if any(k in line for k in ('NAC_RT_APP_SERVICES',
                                       'NAC_RT_SEED_RCT_NAV',
                                       'NAC_RT_FAKE_UNITS')):
                self.assertNotIn('os.environ[', line)

    def test_no_pixel_or_draw_hook_in_the_nav_block(self):
        start = self.src.index("if 'nav' in SELECTED:")
        block = self.src[start:self.src.index('# Opt-in HOME-path trace', start)]
        for banned in ('qimage', 'eglswapbuffers', 'fill_rect', 'draw_line'):
            self.assertNotIn(banned, block.lower())


if __name__ == '__main__':
    unittest.main()
