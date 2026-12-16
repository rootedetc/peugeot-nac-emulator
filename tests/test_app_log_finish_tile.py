#!/usr/bin/env python3
"""B20: the finish dump must export the app log of the tile that RAN.

The L4 drive run3b console showed::

    SIX_APP_LOG_GROUP group=app matches=0 globs=/tmp/nac-tile-apps/apps.log

for a boot whose only tile was drive. ``finish()`` sent
``nac-evidence.sh finish <current() or 'apps'>`` and ``current()`` is None
once the single-tile loop has advanced. These tests pin the replacement:
the tile(s) tracked in the loop state are exported, ``SIX_APP_LOG_TILE``
overrides them verbatim, and an empty list is an EXPLICIT no-tile record -
never another tile's log.

No QEMU: pure command/tile selection.
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
# Keep the import's configuration and evidence outside the surrounding suite.
_evidence = tempfile.TemporaryDirectory(prefix='b20-ev-')
with patch.dict(os.environ, SIX_EVIDENCE=_evidence.name, SIX_TILES='drive'):
    import six_tile_witness as SIX  # noqa: E402


class FinishTileSelection(unittest.TestCase):
    def test_single_tile_drive_run_targets_drive_not_apps(self):
        # the L4 drive run3b shape: the single-tile loop already advanced
        st = {'idx': 1, 'app_log_tile': 'drive'}
        tiles = SIX.app_log_tiles(st, env={})
        self.assertEqual(tiles, ['drive'])
        cmd = SIX.app_log_dump_command('finish', tiles)
        self.assertIn('SIX_APP_LOG_TILES=drive ', cmd)
        self.assertTrue(cmd.endswith('finish drive'), cmd)
        self.assertNotIn('apps', cmd)

    def test_no_tile_ran_is_an_explicit_empty_list_never_apps(self):
        tiles = SIX.app_log_tiles({}, env={})
        self.assertEqual(tiles, [])
        cmd = SIX.app_log_dump_command('finish', tiles)
        self.assertIn("SIX_APP_LOG_TILES='' ", cmd)
        self.assertTrue(cmd.endswith('finish unknown'), cmd)
        self.assertNotIn('apps', cmd)

    def test_override_wins_over_the_tracked_tile(self):
        st = {'app_log_tile': 'drive'}
        self.assertEqual(
            SIX.app_log_tiles(st, env={'SIX_APP_LOG_TILE': 'media'}),
            ['media'])

    def test_an_empty_override_is_an_explicit_no_tile(self):
        st = {'app_log_tile': 'drive'}
        self.assertEqual(SIX.app_log_tiles(st, env={'SIX_APP_LOG_TILE': ''}),
                         [])

    def test_override_accepts_a_comma_or_space_separated_list(self):
        self.assertEqual(
            SIX.app_log_tiles({}, env={'SIX_APP_LOG_TILE': 'media, drive'}),
            ['media', 'drive'])

    def test_finish_tracks_the_tile_and_has_no_apps_fallback(self):
        text = (ROOT / 'tools/six_tile_witness.py').read_text()
        self.assertIn("st['app_log_tile'] = tile", text)
        self.assertIn("app_log_dump_command('finish', app_log_tiles(st))", text)
        self.assertNotIn("current() or 'apps'", text)


if __name__ == '__main__':
    unittest.main(verbosity=2)
