#!/usr/bin/env python3
"""B23: the two app-log dump helpers must stay two distinctly named helpers.

2026-12-09 L4 run3c: ``tools/six_tile_witness.py`` carried TWO definitions
named ``app_log_dump_command`` - the B22 marker dump ``(tile)``
(``64a4d87b``, at :382) and the B20 evidence dump ``(mode, tiles)``
(``0588f04f``, at :565). Python keeps the last one, so the stage-2/3 callers
at :1566/:1616 that pass one argument raised
``TypeError: app_log_dump_command() missing 1 required positional argument:
'tiles'`` and the witness ended ``tag=exception`` (the finish dump at :850
used the 2-arg form correctly, which is why the log was still captured).

The fix renames the B22 helper to ``app_log_marker_dump_command``. These
tests call the exact shapes from the four call sites and pin the names, so a
future duplicate cannot silently shadow either helper again.

No QEMU: pure command construction.
"""
import inspect
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
# Keep the import's configuration and evidence outside the surrounding suite.
_evidence = tempfile.TemporaryDirectory(prefix='b23-ev-')
with patch.dict(os.environ, SIX_EVIDENCE=_evidence.name, SIX_TILES='drive'):
    import six_tile_witness as SIX  # noqa: E402

WITNESS = ROOT / 'tools/six_tile_witness.py'


class CallSiteShapes(unittest.TestCase):
    def test_finish_dump_shape_from_line_850(self):
        # finish(): st['idx'] has advanced past the only tile.
        st = {'idx': 1, 'app_log_tile': 'drive'}
        cmd = SIX.app_log_dump_command('finish', SIX.app_log_tiles(st))
        self.assertIn('SIX_APP_LOG_TILES=drive ', cmd)
        self.assertTrue(cmd.endswith('finish drive'), cmd)

    def test_open_stage_shape_from_line_1566(self):
        # Stage 2 bundles this with the D-Bus watch in ONE extra.cmd.
        cmd = SIX.app_log_marker_dump_command('drive')
        self.assertIn('echo SIX_LOG_drive;', cmd)
        self.assertIn('echo SIX_MARK_drive bridge=$(', cmd)
        self.assertIn('grep -ac NAC_RT_BRIDGE_LOADED', cmd)
        self.assertIn('tail -400 ', cmd)

    def test_stage3_resend_shape_from_line_1616(self):
        # Stage 3 re-sends the same marker dump while waiting for SIX_MARK_.
        self.assertEqual(SIX.app_log_marker_dump_command('drive'),
                         SIX.app_log_marker_dump_command('drive'))
        self.assertIn('SIX_MARK_drive', SIX.app_log_marker_dump_command('drive'))

    def test_logs_dump_shape_from_guest_logs_dump(self):
        # guest_logs_dump(): one round trip for EVERY tile the boot ran.
        cmd = SIX.app_log_dump_command('logs', ['drive', 'media'])
        self.assertIn('SIX_APP_LOG_TILES=drive,media ', cmd)
        self.assertTrue(cmd.endswith('logs media'), cmd)


class NoShadowing(unittest.TestCase):
    def test_each_helper_is_defined_once(self):
        text = WITNESS.read_text()
        self.assertEqual(text.count('def app_log_dump_command('), 1)
        self.assertEqual(text.count('def app_log_marker_dump_command('), 1)

    def test_the_one_arg_evidence_shape_is_gone(self):
        # The exact pre-fix call raised TypeError (it resolved to the B20
        # definition). It must never come back as a valid-looking call.
        with self.assertRaises(TypeError):
            SIX.app_log_dump_command('drive')
        text = WITNESS.read_text()
        self.assertNotIn('app_log_dump_command(tile)', text)
        self.assertIn('app_log_marker_dump_command(tile)', text)

    def test_arities_are_the_intended_ones(self):
        def required(fn):
            return [p.name for p in inspect.signature(fn).parameters.values()
                    if p.default is inspect.Parameter.empty]
        self.assertEqual(required(SIX.app_log_dump_command), ['mode', 'tiles'])
        self.assertEqual(required(SIX.app_log_marker_dump_command), ['tile'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
