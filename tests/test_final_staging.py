import gzip
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import final_staging
import stage_compat_overlay
import stock_full_boot


class StagingTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        env = patch.dict(os.environ, NAC_OVERLAY_CACHE_DIR=tmp.name, NAC_BUILD_CACHE='1')
        env.start()
        self.addCleanup(env.stop)

    def test_hit_invalidation_corruption_and_bypass(self):
        out = self.root / 'out'
        builds = []
        def build():
            builds.append(1)
            return b'archive'
        def run(base='base'):
            return final_staging.cached('test', [base], out, build)
        self.assertEqual(run(), 'miss')
        out.write_bytes(b'changed')
        self.assertEqual(run(), 'hit')
        self.assertEqual(out.read_bytes(), b'archive')
        self.assertEqual(len(builds), 1)
        blob, = (p for p in (self.root / 'final-v1').iterdir() if not p.suffix)
        blob.write_bytes(b'corrupt')
        self.assertEqual(run(), 'miss')
        self.assertEqual(run(), 'hit')
        self.assertEqual(run('new-base'), 'miss')
        with patch.dict(os.environ, NAC_BUILD_CACHE='0'):
            self.assertEqual(run(), 'bypass')

    def test_tree_modes_and_contents(self):
        tree = self.root / 'tree'
        tree.mkdir()
        script = tree / 'helper'
        out = self.root / 'out'
        script.write_bytes(b'one')
        def pack():
            return final_staging.pack(tree, out)
        self.assertEqual(pack(), 'miss')
        self.assertEqual(pack(), 'hit')
        script.chmod(0o755)
        self.assertEqual(pack(), 'miss')
        script.write_bytes(b'two')
        self.assertEqual(pack(), 'miss')
        self.assertIn(b'two', gzip.decompress(out.read_bytes()))

    def test_cached_compat_replays_markers_and_refreshes_guest_scripts(self):
        boot = self.root / 'boot'
        out = self.root / 'compat.gz'
        args = ['--out', str(out), '--boot-initrd', str(boot),
                '--assets', str(self.root), '--prepare-only', '1']
        with patch.dict(os.environ, NAC_VLOW_STUB='0'):
            boot.write_bytes(b'base')
            stage_compat_overlay.main(args)
            data = out.read_bytes()
            records = {r['name']: r['body'] for r in stock_full_boot.cpio_parse(gzip.decompress(data))}
            for script in ('broker.sh', 'report.sh'):
                self.assertEqual(records['nac-full/scripts/' + script],
                                 (stock_full_boot.OVERLAY / script).read_bytes())
            boot.write_bytes(b'new-base')
            with patch.object(stage_compat_overlay, 'producer', side_effect=AssertionError):
                stage_compat_overlay.main(args)
            self.assertEqual(boot.read_bytes(), b'new-base' + data)

    def test_compat_flags(self):
        def material(env):
            return stage_compat_overlay.material_for(self.root, None, True, env)
        for _, flag, *_ in stage_compat_overlay.FEATURES:
            self.assertNotEqual(material({}), material({flag: '0'}))


class MilestoneTests(unittest.TestCase):
    def test_first_valid_per_clock_and_legacy_rows(self):
        rows = ['NAC_FULLOS_REPORT_DONE']
        for name in ('FIRST_ILLUMINATED_FRAME', 'HOME_READY', 'SERVICES_READY', 'DIAG_COMPLETE'):
            clock = 'host_s' if name.startswith('FIRST') else 'guest_s'
            for value in ('bad', '-1', '12.3', '14'):
                rows.append(f'NAC_FULLOS_MILESTONE name={name} {clock}={value}')
        parsed = stock_full_boot.parse_markers('\n'.join(rows))
        self.assertEqual(parsed['lines'], rows)
        self.assertEqual(len(parsed['milestones']), 4)
        self.assertEqual(parsed['milestones']['HOME_READY'], {'guest_s': 12.3})
        self.assertEqual(parsed['milestones']['FIRST_ILLUMINATED_FRAME'], {'host_s': 12.3})
        self.assertEqual(stock_full_boot.parse_markers(rows[0])['milestones'], {})

    def test_service_timeout_never_reports_ready(self):
        text = (stock_full_boot.OVERLAY / 'report.sh').read_text()
        start = text.index('if [ "$w" -lt 60 ]')
        block = text[start:text.index('\nfi', start) + 3]
        end = text[text.rindex('read -r stamp'):]
        with tempfile.TemporaryDirectory() as tmp:
            uptime = Path(tmp) / 'uptime'
            uptime.write_text('42.10 9.80\n')
            for attempts, state, ready in [(60, 'active', False), (1, 'inactive', False),
                                            (0, 'active', True)]:
                script = (block + '\n' + end).replace('/proc/uptime', str(uptime))
                output = subprocess.check_output(['sh', '-c', script], text=True,
                                                 env=dict(os.environ, w=str(attempts), multi=state))
                self.assertEqual('SERVICES_READY' in output, ready)
                self.assertTrue(output.endswith('DIAG_COMPLETE guest_s=42.10\nNAC_FULLOS_REPORT_DONE\n'))

    def test_only_first_lit_whd_frame(self):
        with tempfile.TemporaryDirectory() as tmp:
            listener = stock_full_boot.FrameListener(0, Path(tmp), max_frames=0)
            listener._frame(0, 1, 1, b'abc')
            black = bytes(1920 * 720 * 3)
            listener._frame(1, 1920, 720, black)
            self.assertIsNone(listener.first_lit_s)
            for seq in (2, 3):
                listener._frame(seq, 1920, 720, b'x' + black[1:])
            self.assertEqual(listener.log.read_text().count('FIRST_ILLUMINATED_FRAME'), 1)
