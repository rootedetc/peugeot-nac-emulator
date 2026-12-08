"""Offline contract for the fail-closed clock+temperature acceptance readout.

The readout's job is to keep five independent questions separate:

  seeded -> master_consumption -> timegroup_validity ->
  shared_window_composition -> bright_text_pixels

These tests use the **real captured evidence** from
``evidence/statusline-2026-12-06/terra-dt-disp-run1`` for the no-claim path and
for the "a real frame with no text must fail, not no-claim" path.  Synthetic
frames exist only to exercise the detector and fail-closed selection rules;
they are never written into ``evidence/`` and are never presented as a run.

No QEMU, no build, no guest, no firmware access.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import ext_temperature_readout as etr  # noqa: E402
import ppm_to_png  # noqa: E402
import statusline_acceptance as sa  # noqa: E402

RUN = ROOT / 'evidence' / 'statusline-2026-12-06' / 'terra-dt-disp-run1'
G3 = ROOT / 'evidence' / 'statusline-2026-12-06' / 'window-b-run1'
TOOL = ROOT / 'tools' / 'statusline_acceptance.py'
W, H = 1920, 720
SHARED = '0xe2e7c0'


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def write_ppm(path: Path, rgb: bytes):
    path.write_bytes(b'P6\n%d %d\n255\n' % (W, H) + rgb)


def write_pair(run_dir: Path, seq: int, rgb: bytes):
    write_ppm(run_dir / f'frame-1920x720-seq{seq}-seq{seq}.ppm', rgb)
    import warnings
    with warnings.catch_warnings():
        # ppm_to_png's writer leaves the file object to the GC; the warning is
        # unrelated to this contract and would only hide a real failure.
        warnings.simplefilter('ignore', ResourceWarning)
        ppm_to_png.write_png(run_dir / f'frame-1920x720-seq{seq}-seq{seq}.png',
                             W, H, rgb)


def blank_rgb() -> bytearray:
    return bytearray(W * H * 3)


def fill_block(rgb: bytearray, x0: int, y0: int, w: int, h: int,
               colour=b'\xff\xff\xff'):
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            o = (y * W + x) * 3
            rgb[o:o + 3] = colour


def text_like_rgb() -> bytearray:
    """Four separated strokes in each label band: text-shaped by design."""
    rgb = blank_rgb()
    for x0 in (1620, 1646, 1672, 1698):
        fill_block(rgb, x0, 20, 10, 30)
    for x0 in (40, 66, 92, 118):
        fill_block(rgb, x0, 20, 10, 30)
    return rgb


def rgb_from_png(path: Path) -> bytearray:
    raster = sa.read_png(path)
    out = bytearray(W * H * 3)
    for y in range(raster.h):
        for x in range(raster.w):
            r, g, b = raster.pixel(x, y)
            o = (y * W + x) * 3
            out[o], out[o + 1], out[o + 2] = r, g, b
    return out


def statusbar_markers(seq: int | None = None, shared: str = SHARED,
                      rw_parent: str = '0x30', rw_item_vis: str = '1',
                      window: str = SHARED) -> str:
    lines = [
        'NAC_RT_STATUSBAR_ATTACH side=LW class=LWHDScreenUILogicZ5_QMLTYPE_25 '
        'item=0x1 window=0x10',
        'NAC_RT_STATUSBAR_ATTACH side=RW class=RWHDScreenUILogicZ5_QMLTYPE_26 '
        'item=0x3 window=0x11',
        'NAC_RT_STATUSLINE_FORCE api=0x1 time=1 temp=1',
        f'NAC_RT_STATUSBAR_SHARED_LAYOUT window={shared} carousel_x=320 '
        'carousel_pos=320,0 carousel_size=1280x720 content_pos=-320,0 '
        'content_size=1920x720',
        'NAC_RT_STATUSBAR_REPARENT side=LW item=0x1 parent=0x2',
        'NAC_RT_STATUSBAR_REPARENT side=RW item=0x3 parent=0x2',
        'NAC_RT_GROUP side=LW depth=2 index=0 loader=0x20 visibility=1 '
        f'group=0x21 item=0x22 item_vis=1 opacity=1.00 size=150x85 parent=0x20 '
        f'item_window={window} loader_window={window} item_pos=35,0 item_z=0 '
        'loader_pos=0,0 in_frame=1',
        'NAC_RT_GROUP side=RW depth=1 index=0 loader=0x30 visibility=1 '
        f'group=0x31 item=0x32 item_vis={rw_item_vis} opacity=1.00 size=320x85 '
        f'parent={rw_parent} item_window={window} loader_window={window} '
        'item_pos=50,-5 item_z=0 loader_pos=0,0 in_frame=1',
    ]
    if seq is not None:
        lines.append(f'NAC_RT_STATUSBAR_FRAME seq={seq} window={shared} '
                     'size=1920x720')
    return '\n'.join(lines) + '\n'


def seed_markers() -> str:
    return (
        'NAC_DATETIMEDISP_BEGIN app=ovip-sys-hmi-uifwkmasterprocess '
        'key=ERG_DSN_BTEL_DATE_TIME_DISP_000 value=01 rct=/tmp/x\n'
        'NAC_PCL_SEED_INIT app=ovip-sys-hmi-uifwkmasterprocess rc=0\n'
        'NAC_PCL_SEED_WRITE app=ovip-sys-hmi-uifwkmasterprocess '
        'key=ERG_DSN_BTEL_DATE_TIME_DISP_000 len=1 rc=1 ok\n'
        'NAC_PCL_SEED_READ key=ERG_DSN_BTEL_DATE_TIME_DISP_000 len=1 hex=01\n'
        'NAC_PCL_SEED_DONE app=ovip-sys-hmi-uifwkmasterprocess ok=1 fail=0\n'
        'NAC_DATETIMEDISP_DONE ok=1 app=ovip-sys-hmi-uifwkmasterprocess '
        'key=ERG_DSN_BTEL_DATE_TIME_DISP_000 value=01\n'
        'NAC_MOCK_STATUSLINE_CLOCK_SET y=2026-11-24 12:11:00 ok=1\n'
        'NAC_MOCK_VEHICLE_VALUES powertrain:auto '
        'published=ext_temp:18.5C(temp_id405),temp_unit:C(id576) '
        'intended=speed:0\n'
        'CSettingsManager::ctor mDateTimeDispKey = true\n'
        'getExtTemperatureConfig : 2\n'
        'NAC_RT_TIMEGROUP_PROBE step=display_type_exit self=0x1 avail=1 valid=1\n'
        'NAC_RT_TIMEGROUP_PROBE step=system_time_exit self=0x1 avail=1 valid=1\n'
        'NAC_RT_TEMPGROUP_PROBE step=availability_exit self=0x1 avail=1 valid=1\n'
    )


def full_run(tmp: Path, seq: int = 7, rgb: bytes | None = None,
             **marker_kwargs) -> Path:
    run = tmp / 'run'
    run.mkdir()
    write_pair(run, seq, bytes(rgb if rgb is not None else text_like_rgb()))
    (run / 'console.log').write_text(
        seed_markers() + statusbar_markers(seq, **marker_kwargs))
    return run


def copy_real_run(tmp: Path) -> Path:
    run = tmp / 'real'
    run.mkdir()
    for name in ('console.log', 'statusbar-markers.txt',
                 'statusbar-capture.json',
                 'frame-1920x720-seq2-seq2.png',
                 'frame-1920x720-seq3-seq3.png'):
        shutil.copy2(RUN / name, run / name)
    return run


def run_tool(*args):
    return subprocess.run([sys.executable, str(TOOL), *map(str, args)],
                          cwd=str(ROOT), capture_output=True, text=True,
                          env={**__import__('os').environ,
                               'PYTHONDONTWRITEBYTECODE': '1'})


# ---------------------------------------------------------------------------
# real evidence: the current run must stay a staged no-claim
# ---------------------------------------------------------------------------
class RealTerraEvidenceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = sa.evaluate_run(RUN)

    def stage(self, label, name):
        return self.result['labels'][label]['stages'][name]

    def test_five_stages_are_reported_independently(self):
        self.assertEqual(list(sa.STAGES), self.result['stages'])
        for label in sa.LABELS:
            self.assertEqual(set(sa.STAGES),
                             set(self.result['labels'][label]['stages']))

    def test_seed_is_green_but_master_consumption_is_not_claimed(self):
        # The seeder's own readback (hex=01) is real, and the mock clock anchor
        # is 12:14; neither proves the master consumed the flag.
        clock_seed = self.stage('clock', 'seeded')
        self.assertEqual('PASS', clock_seed['status'])
        self.assertEqual('12:14', clock_seed['evidence']['expected_text'])
        self.assertEqual('01', clock_seed['evidence']['pcl_read_hex'])
        self.assertEqual('NO_CLAIM',
                         self.stage('clock', 'master_consumption')['status'])
        temp_seed = self.stage('temperature', 'seeded')
        self.assertEqual('PASS', temp_seed['status'])
        # The legacy VALUES 18.5C is a hard-coded old-mock label, not a value:
        # keep it descriptive and claim no raw byte / temperature.
        self.assertEqual('18.5', temp_seed['evidence']['legacy_values_label'])
        self.assertTrue(
            temp_seed['evidence']['legacy_values_descriptive_only'])
        self.assertIsNone(temp_seed['evidence']['raw'])
        self.assertIsNone(temp_seed['evidence']['celsius'])
        self.assertFalse(temp_seed['evidence']['value_claimed'])
        self.assertEqual(405, temp_seed['evidence']['sensor_id'])
        self.assertEqual('NO_CLAIM',
                         self.stage('temperature',
                                    'master_consumption')['status'])

    def test_reconnect_bytes_are_not_mistaken_for_a_slot_exit(self):
        tg = self.stage('clock', 'timegroup_validity')
        self.assertEqual('NO_CLAIM', tg['status'])
        self.assertIn('reconnect_exit avail=0 valid=0', tg['detail'])
        self.assertIn('no clock slot exit', tg['detail'])

    def test_shared_window_was_not_captured(self):
        comp = self.stage('clock', 'shared_window_composition')
        self.assertEqual('NO_CLAIM', comp['status'])
        self.assertEqual('0xe2e7c0', comp['evidence']['shared_window'])
        self.assertEqual(['LW', 'RW'], comp['evidence']['attached'])
        self.assertEqual([], comp['evidence']['frame_markers'])
        self.assertIsNone(comp['evidence']['selected_seq'])
        self.assertIn('no matching non-black', comp['detail'])

    def test_carousel_frames_are_context_only_and_never_claim_pixels(self):
        px = self.stage('clock', 'bright_text_pixels')
        self.assertEqual('NO_CLAIM', px['status'])
        self.assertIsNone(px['evidence']['acceptance_frame'])
        frames = px['evidence']['non_shared_frames']
        self.assertEqual([2, 3], [f['seq'] for f in frames])
        for frame in frames:
            self.assertFalse(frame['used_for_claim'])
            self.assertEqual(0, frame['clock']['bright_pixels'])
            self.assertEqual(0, frame['temperature']['bright_pixels'])

    def test_overall_is_no_claim_and_not_accept(self):
        self.assertEqual('NO_CLAIM', self.result['verdict'])
        self.assertFalse(self.result['accepted'])
        self.assertEqual('master_consumption',
                         self.result['labels']['clock']['blocked_by'])
        self.assertEqual('master_consumption',
                         self.result['labels']['temperature']['blocked_by'])

    def test_readout_is_read_only(self):
        before = {p.name: (p.stat().st_mtime_ns, p.stat().st_size)
                  for p in RUN.iterdir() if p.is_file()}
        sa.evaluate_run(RUN)
        after = {p.name: (p.stat().st_mtime_ns, p.stat().st_size)
                 for p in RUN.iterdir() if p.is_file()}
        self.assertEqual(before, after)


# ---------------------------------------------------------------------------
# real frame + synthetic capture marker: measured and failed, not no-claim
# ---------------------------------------------------------------------------
class RealFrameMeasurementTest(unittest.TestCase):
    def test_real_frame_with_a_capture_marker_fails_on_empty_text_bands(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = copy_real_run(Path(tmp))
            # Use the real seq3 frame; add the one marker a successful grab
            # would have produced.  The pixels stay the real captured pixels.
            rgb = rgb_from_png(run / 'frame-1920x720-seq3-seq3.png')
            write_pair(run, 3, bytes(rgb))
            text = (run / 'console.log').read_text()
            (run / 'console.log').write_text(
                text + '\nNAC_RT_STATUSBAR_FRAME seq=3 window=0xe2e7c0 '
                       'size=1920x720\n')
            result = sa.evaluate_run(run)
        comp = result['labels']['clock']['stages']['shared_window_composition']
        self.assertEqual('PASS', comp['status'])
        self.assertEqual(3, comp['evidence']['selected_seq'])
        self.assertEqual(64, len(comp['evidence']['frame_sha256']))
        for label in sa.LABELS:
            px = result['labels'][label]['stages']['bright_text_pixels']
            self.assertEqual('FAIL', px['status'])
            self.assertIn('no bright pixels', px['detail'])
            self.assertEqual(0, px['evidence']['band']['bright_pixels'])
        self.assertEqual('NO_CLAIM', result['verdict'])

    def test_bright_pixels_on_a_non_shared_frame_still_do_not_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = copy_real_run(Path(tmp))
            # Repaint seq3 with text-shaped ink, but leave the run without a
            # NAC_RT_STATUSBAR_FRAME marker: the frame cannot be selected.
            write_pair(run, 3, bytes(text_like_rgb()))
            result = sa.evaluate_run(run)
        for label in sa.LABELS:
            px = result['labels'][label]['stages']['bright_text_pixels']
            self.assertEqual('NO_CLAIM', px['status'])
            self.assertIsNone(px['evidence']['acceptance_frame'])
        self.assertEqual('NO_CLAIM', result['verdict'])


# ---------------------------------------------------------------------------
# synthetic detector contract (never evidence)
# ---------------------------------------------------------------------------
class SyntheticDetectorTest(unittest.TestCase):
    def test_text_like_frame_accepts_both_labels(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = full_run(Path(tmp))
            result = sa.evaluate_run(run)
        self.assertEqual('ACCEPT', result['verdict'])
        for label in sa.LABELS:
            entry = result['labels'][label]
            self.assertIsNone(entry['blocked_by'])
            px = entry['stages']['bright_text_pixels']
            self.assertEqual('PASS', px['status'])
            self.assertEqual(7, px['evidence']['acceptance_frame']['seq'])
            self.assertEqual(64,
                             len(px['evidence']['acceptance_frame']['sha256']))
            self.assertGreaterEqual(px['evidence']['band']['components'],
                                    sa.TEXT_MIN_COMPONENTS)

    def test_single_bright_block_is_not_text(self):
        rgb = blank_rgb()
        fill_block(rgb, 1650, 20, 100, 40)      # clock: one large component
        fill_block(rgb, 40, 20, 100, 40)        # temperature: one component
        with tempfile.TemporaryDirectory() as tmp:
            run = full_run(Path(tmp), rgb=bytes(rgb))
            result = sa.evaluate_run(run)
        for label in sa.LABELS:
            px = result['labels'][label]['stages']['bright_text_pixels']
            self.assertEqual('FAIL', px['status'])
            self.assertIn('components 1 <', px['detail'])
        self.assertEqual('NO_CLAIM', result['verdict'])

    def test_ppm_only_frame_is_a_real_frame(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp) / 'run'
            run.mkdir()
            write_ppm(run / 'frame-1920x720-seq7-seq7.ppm',
                      bytes(text_like_rgb()))
            (run / 'console.log').write_text(
                seed_markers() + statusbar_markers(7))
            result = sa.evaluate_run(run)
        comp = result['labels']['clock']['stages']['shared_window_composition']
        self.assertEqual('PASS', comp['status'])
        self.assertEqual(['ppm'], comp['evidence']['frames_on_disk']['7']['formats'])
        self.assertEqual('ACCEPT', result['verdict'])

    def test_best_bright_frame_is_selected_over_a_later_empty_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp) / 'run'
            run.mkdir()
            write_pair(run, 7, bytes(text_like_rgb()))
            write_pair(run, 8, bytes(blank_rgb()))
            (run / 'console.log').write_text(
                seed_markers() + statusbar_markers(None)
                + 'NAC_RT_STATUSBAR_FRAME seq=7 window=0xe2e7c0 '
                  'size=1920x720\n'
                + 'NAC_RT_STATUSBAR_FRAME seq=8 window=0xe2e7c0 '
                  'size=1920x720\n')
            result = sa.evaluate_run(run)
        px = result['labels']['clock']['stages']['bright_text_pixels']
        self.assertEqual('PASS', px['status'])
        self.assertEqual(7, px['evidence']['acceptance_frame']['seq'])
        self.assertEqual('ACCEPT', result['verdict'])

    def test_frame_marker_without_a_matching_seq_is_still_no_claim(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = full_run(Path(tmp), seq=7)
            text = (run / 'console.log').read_text().replace(
                'NAC_RT_STATUSBAR_FRAME seq=7',
                'NAC_RT_STATUSBAR_FRAME seq=9')
            (run / 'console.log').write_text(text)
            result = sa.evaluate_run(run)
        comp = result['labels']['clock']['stages']['shared_window_composition']
        self.assertEqual('NO_CLAIM', comp['status'])
        self.assertIsNone(comp['evidence']['selected_seq'])
        self.assertEqual('NO_CLAIM',
                         result['labels']['clock']['stages']
                         ['bright_text_pixels']['status'])


# ---------------------------------------------------------------------------
# stage-level contradictions
# ---------------------------------------------------------------------------
class StageContradictionTest(unittest.TestCase):
    def test_seed_readback_zero_fails_the_seed_stage(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = copy_real_run(Path(tmp))
            text = (run / 'console.log').read_text().replace(
                'NAC_PCL_SEED_READ key=ERG_DSN_BTEL_DATE_TIME_DISP_000 '
                'len=1 hex=01',
                'NAC_PCL_SEED_READ key=ERG_DSN_BTEL_DATE_TIME_DISP_000 '
                'len=1 hex=00')
            (run / 'console.log').write_text(text)
            result = sa.evaluate_run(run)
        seeded = result['labels']['clock']['stages']['seeded']
        self.assertEqual('FAIL', seeded['status'])
        self.assertIn('PCL readback 00', seeded['detail'])
        self.assertEqual('seeded', result['labels']['clock']['blocked_by'])

    def test_seed_with_the_wrong_app_fails_even_when_readback_is_one(self):
        text = (
            'NAC_PCL_SEED_INIT app=ovip-sys-hmi-other rc=0\n'
            'NAC_PCL_SEED_WRITE app=ovip-sys-hmi-other '
            'key=ERG_DSN_BTEL_DATE_TIME_DISP_000 len=1 rc=1 ok\n'
            'NAC_PCL_SEED_READ key=ERG_DSN_BTEL_DATE_TIME_DISP_000 len=1 hex=01\n'
            'NAC_PCL_SEED_DONE app=ovip-sys-hmi-other ok=1 fail=0\n')
        result = sa.eval_clock_seed(text)
        self.assertEqual('FAIL', result['status'])
        self.assertIn('PCL init', result['detail'])

    def test_all_failed_clock_sets_fail_the_seed_stage(self):
        text = (
            'NAC_PCL_SEED_INIT app=ovip-sys-hmi-uifwkmasterprocess rc=0\n'
            'NAC_PCL_SEED_WRITE app=ovip-sys-hmi-uifwkmasterprocess '
            'key=ERG_DSN_BTEL_DATE_TIME_DISP_000 len=1 rc=1 ok\n'
            'NAC_PCL_SEED_READ key=ERG_DSN_BTEL_DATE_TIME_DISP_000 len=1 hex=01\n'
            'NAC_PCL_SEED_DONE app=ovip-sys-hmi-uifwkmasterprocess ok=1 fail=0\n'
            'NAC_DATETIMEDISP_DONE ok=1 app=ovip-sys-hmi-uifwkmasterprocess '
            'key=ERG_DSN_BTEL_DATE_TIME_DISP_000 value=01\n'
            'NAC_MOCK_STATUSLINE_CLOCK_SET y=2026-11-24 12:11:00 ok=0 '
            'error=org.freedesktop.DBus.Error.ServiceUnknown\n')
        result = sa.eval_clock_seed(text)
        self.assertEqual('FAIL', result['status'])
        self.assertIn('CLOCK_SET', result['detail'])

    def test_send_marker_200_is_60_c_not_20_c(self):
        # The legacy label is descriptive; the SEND bytes are the raw byte.
        text = (
            'NAC_MOCK_VEHICLE_VALUES powertrain:auto '
            'published=ext_temp:18.5C(temp_id405),temp_unit:C(id576) '
            'intended=speed:0\n'
            'NAC_MOCK_VEHICLE_SEND call=60 path=sensor peer=1 id=405 '
            'sig=(iiay) len=1 bytes=200\n')
        result = sa.eval_temperature_seed(text)
        self.assertEqual(sa.PASS, result['status'], result['detail'])
        self.assertEqual(200, result['evidence']['raw'])
        self.assertEqual(600, result['evidence']['tenths'])
        self.assertEqual(60.0, result['evidence']['celsius'])
        self.assertEqual('18.5', result['evidence']['legacy_values_label'])

    def test_master_false_is_a_fail_and_true_is_a_pass(self):
        false = sa.eval_master_consumption(
            'CSettingsManager::ctor mDateTimeDispKey = false\n', 'clock')
        self.assertEqual('FAIL', false['status'])
        true = sa.eval_master_consumption(
            'SettingsSharedMemory::getDateTimeDisp : TRUE\n', 'clock')
        self.assertEqual('PASS', true['status'])
        hint = sa.eval_master_consumption(
            'SettingsImpl::sltSettingsValueChanged DateTimeDisp\n', 'clock')
        self.assertEqual('NO_CLAIM', hint['status'])

    def test_clock_slot_exit_zero_fails_and_one_passes(self):
        zero = sa.eval_timegroup(
            'NAC_RT_TIMEGROUP_PROBE step=display_type_exit self=0x1 '
            'avail=0 valid=0\n', 'clock')
        self.assertEqual('FAIL', zero['status'])
        one = sa.eval_timegroup(
            'NAC_RT_TIMEGROUP_PROBE step=display_type_exit self=0x1 '
            'avail=1 valid=1\n', 'clock')
        self.assertEqual('PASS', one['status'])

    def test_later_slot_exit_wins(self):
        text = (
            'NAC_RT_TIMEGROUP_PROBE step=display_type_exit self=0x1 '
            'avail=0 valid=0\n'
            'NAC_RT_TIMEGROUP_PROBE step=display_type_exit self=0x1 '
            'avail=1 valid=1\n')
        self.assertEqual('PASS', sa.eval_timegroup(text, 'clock')['status'])

    def test_broken_shared_group_is_a_composition_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp) / 'run'
            run.mkdir()
            write_pair(run, 7, bytes(text_like_rgb()))
            (run / 'console.log').write_text(
                seed_markers() + statusbar_markers(7, rw_item_vis='0'))
            result = sa.evaluate_run(run)
        comp = result['labels']['clock']['stages']['shared_window_composition']
        self.assertEqual('FAIL', comp['status'])
        self.assertIn('missing visible clock or temperature group',
                      comp['detail'])
        self.assertEqual('NO_CLAIM',
                         result['labels']['clock']['stages']
                         ['bright_text_pixels']['status'])


class ExtTempEncodingTest(unittest.TestCase):
    """The id-405 byte is raw half-degree+offset, never tenths."""

    def test_current_marker_raw_117_is_18_5_c_not_11_7(self):
        stage = sa.eval_temperature_seed(
            'NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=117 tenths=185 '
            'source=NAC_MOCK_EXT_TEMP_RAW\n')
        self.assertEqual(sa.PASS, stage['status'], stage['detail'])
        self.assertEqual(117, stage['evidence']['raw'])
        self.assertEqual(185, stage['evidence']['tenths'])
        self.assertEqual(18.5, stage['evidence']['celsius'])
        self.assertEqual(19, stage['evidence']['formatted'])
        self.assertNotIn('11.7', stage['detail'])

    def test_send_only_117_is_18_5_c_not_11_7(self):
        stage = sa.eval_temperature_seed(
            'NAC_MOCK_VEHICLE_SEND call=1 path=sensor peer=1 id=405 '
            'sig=(iiay) len=1 bytes=117\n')
        self.assertEqual(sa.PASS, stage['status'], stage['detail'])
        self.assertEqual(18.5, stage['evidence']['celsius'])
        self.assertNotIn('11.7', stage['detail'])

    def test_legacy_values_label_is_descriptive_only(self):
        stage = sa.eval_temperature_seed(
            'NAC_MOCK_VEHICLE_VALUES powertrain:auto '
            'published=ext_temp:18.5C(temp_id405),temp_unit:C(id576) '
            'intended=speed:0\n')
        self.assertEqual(sa.PASS, stage['status'], stage['detail'])
        self.assertEqual('18.5', stage['evidence']['legacy_values_label'])
        self.assertTrue(stage['evidence']['legacy_values_descriptive_only'])
        self.assertIsNone(stage['evidence']['raw'])
        self.assertIsNone(stage['evidence']['tenths'])
        self.assertIsNone(stage['evidence']['celsius'])
        self.assertFalse(stage['evidence']['value_claimed'])
        self.assertIn('descriptive only', stage['detail'])

    def test_current_marker_tenths_contradiction_fails(self):
        stage = sa.eval_temperature_seed(
            'NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=117 tenths=525\n')
        self.assertEqual(sa.FAIL, stage['status'])
        self.assertIn('contradicts', stage['detail'])

    def test_marker_and_send_disagreement_fails(self):
        stage = sa.eval_temperature_seed(
            'NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=117 tenths=185\n'
            'NAC_MOCK_VEHICLE_SEND call=1 path=sensor peer=1 id=405 '
            'sig=(iiay) len=1 bytes=185\n')
        self.assertEqual(sa.FAIL, stage['status'])
        self.assertIn('does not match', stage['detail'])

    def test_unavailable_sentinel_is_not_a_temperature(self):
        stage = sa.eval_temperature_seed(
            'NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=251 tenths=-1\n')
        self.assertEqual(sa.FAIL, stage['status'])
        self.assertIn('unavailable sentinel', stage['detail'])

    def test_g3_visible_stock_text_is_not_mock_sensor_attribution(self):
        # G3 accepts the rendered stock TEXT; the ext readout must keep saying
        # the direct shared-memory write is not mock-sensor attribution.
        accepted = sa.evaluate_run(G3, require='temperature')
        self.assertTrue(accepted['accepted'])
        rec = etr.analyse((G3 / 'console.log').read_text(errors='replace'))
        self.assertEqual('shm-standin', rec['status'])
        self.assertEqual('shared-memory-standin', rec['attribution'])
        self.assertFalse(rec['accepted'])


class CalibratedStockInkTest(unittest.TestCase):
    """The shipped WHD status line renders in stock steel-blue ink."""

    def test_stock_ink_is_text_like_under_the_calibrated_threshold(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp) / 'run'
            run.mkdir()
            rgb = blank_rgb()
            # Same geometry as the real frame, with the measured stock colour.
            for x0 in (1746, 1772, 1798, 1824):
                fill_block(rgb, x0, 26, 10, 35, colour=b'\x79\x89\xa3')
            for x0 in (56, 82, 108, 134):
                fill_block(rgb, x0, 26, 10, 35, colour=b'\x79\x89\xa3')
            write_pair(run, 5, bytes(rgb))
            (run / 'console.log').write_text(
                seed_markers() + statusbar_markers(5))
            result = sa.evaluate_run(run)
        for label in sa.LABELS:
            stage = result['labels'][label]['stages']['bright_text_pixels']
            self.assertEqual('PASS', stage['status'], stage['detail'])
        self.assertEqual('ACCEPT', result['verdict'])

    def test_empty_band_still_fails_with_the_calibrated_threshold(self):
        raster = sa.Raster(W, H, bytes(blank_rgb()))
        measured = sa.measure_band(raster, sa.BANDS['clock'])
        self.assertFalse(measured['text_like'])
        self.assertEqual(0, measured['bright_pixels'])


class RawGateSemanticsTest(unittest.TestCase):
    def test_clock_uses_the_datetime_valid_byte_not_the_raw_second_byte(self):
        # The real window-b run: clock visible in the frame with the probe's
        # second-service byte 0 and the DateTime gate 1.
        stage = sa.eval_timegroup(
            'NAC_RT_TIMEGROUP_PROBE step=display_type_exit self=0x1 '
            'avail=0 valid=1\n', 'clock')
        self.assertEqual('PASS', stage['status'], stage['detail'])
        self.assertIn('raw second-service byte avail=[0]', stage['detail'])

    def test_temperature_requires_availability_and_leaves_value_to_pixels(self):
        stage = sa.eval_timegroup(
            'NAC_RT_TEMPGROUP_PROBE step=availability_getter self=0x1 '
            'avail=1 valid=0 temp=-1000\n', 'temperature')
        self.assertEqual('PASS', stage['status'], stage['detail'])
        self.assertIn('value-slot valid=[0]', stage['detail'])

    def test_temperature_unavailable_is_a_fail(self):
        stage = sa.eval_timegroup(
            'NAC_RT_TEMPGROUP_PROBE step=availability_getter self=0x1 '
            'avail=0 valid=0 temp=-1000\n', 'temperature')
        self.assertEqual('FAIL', stage['status'])

    def test_multi_key_seed_selects_the_datetime_disp_rows(self):
        text = (
            'NAC_DATETIMEDISP_BEGIN app=ovip-sys-hmi-uifwkmasterprocess '
            'key=ERG_DSN_BTEL_DATE_TIME_DISP_000 value=01 rct=/tmp/x\n'
            'NAC_PCL_SEED_INIT app=ovip-sys-hmi-uifwkmasterprocess rc=0\n'
            'NAC_PCL_SEED_WRITE app=ovip-sys-hmi-uifwkmasterprocess '
            'key=ERG_DSN_BTEL_DATE_TIME_DISP_000 len=1 rc=1 ok\n'
            'NAC_PCL_SEED_READ key=ERG_DSN_BTEL_DATE_TIME_DISP_000 len=1 hex=01\n'
            'NAC_PCL_SEED_WRITE app=ovip-sys-hmi-uifwkmasterprocess '
            'key=ERG_OVIP_AD4_BTEL_T_EXT_000 len=1 rc=1 ok\n'
            'NAC_PCL_SEED_READ key=ERG_OVIP_AD4_BTEL_T_EXT_000 len=1 hex=01\n'
            'NAC_PCL_SEED_DONE app=ovip-sys-hmi-uifwkmasterprocess ok=2 fail=0\n'
            'NAC_DATETIMEDISP_DONE ok=1 app=ovip-sys-hmi-uifwkmasterprocess '
            'key=ERG_DSN_BTEL_DATE_TIME_DISP_000 value=01\n'
            'NAC_MOCK_STATUSLINE_CLOCK_SET y=2026-11-24 12:11:00 ok=1\n')
        stage = sa.eval_clock_seed(text)
        self.assertEqual('PASS', stage['status'], stage['detail'])
        self.assertEqual('2', stage['evidence']['pcl_seed_done']['ok'])

    def test_pre_fix_multi_key_summary_is_overridden_only_by_complete_evidence(self):
        base = (
            'NAC_DATETIMEDISP_BEGIN app=ovip-sys-hmi-uifwkmasterprocess '
            'key=ERG_DSN_BTEL_DATE_TIME_DISP_000 value=01 rct=/tmp/x\n'
            'NAC_PCL_SEED_INIT app=ovip-sys-hmi-uifwkmasterprocess rc=0\n'
            'NAC_PCL_SEED_WRITE app=ovip-sys-hmi-uifwkmasterprocess '
            'key=ERG_DSN_BTEL_DATE_TIME_DISP_000 len=1 rc=1 ok\n'
            'NAC_PCL_SEED_READ key=ERG_DSN_BTEL_DATE_TIME_DISP_000 len=1 hex=01\n'
            'NAC_PCL_SEED_DONE app=ovip-sys-hmi-uifwkmasterprocess ok=2 fail=0\n'
            'NAC_DATETIMEDISP_DONE ok=0 app=ovip-sys-hmi-uifwkmasterprocess '
            'reason=seed_readback\n'
            'NAC_MOCK_STATUSLINE_CLOCK_SET y=2026-11-24 12:11:00 ok=1\n')
        stage = sa.eval_clock_seed(base)
        self.assertEqual('PASS', stage['status'], stage['detail'])
        self.assertIn('ok=0 is overridden', stage['evidence']['fixture_summary'])
        broken = base.replace('hex=01', 'hex=00')
        self.assertEqual('FAIL', sa.eval_clock_seed(broken)['status'])


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
class CliTest(unittest.TestCase):
    def test_real_run_exits_nonzero_with_a_json_no_claim(self):
        proc = run_tool(RUN, '--json')
        self.assertEqual(1, proc.returncode, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual('NO_CLAIM', payload['verdict'])
        self.assertEqual(1, payload['schema'])
        self.assertFalse(payload['safety']['vehicle_tested'])
        self.assertFalse(payload['safety']['installable'])
        self.assertEqual(['clock', 'temperature'],
                         list(payload['labels']))

    def test_clock_only_requirement_does_not_upgrade_the_verdict(self):
        proc = run_tool(RUN, '--require', 'clock', '--json')
        self.assertEqual(1, proc.returncode)
        self.assertEqual('NO_CLAIM', json.loads(proc.stdout)['verdict'])

    def test_missing_directory_is_a_usage_error(self):
        proc = run_tool('/nonexistent/statusline-run', '--json')
        self.assertEqual(2, proc.returncode)
        self.assertIn('not a directory', proc.stderr)

    def test_directory_without_run_files_is_a_usage_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc = run_tool(tmp, '--json')
        self.assertEqual(2, proc.returncode)
        self.assertIn('no console.log', proc.stderr)


if __name__ == '__main__':
    unittest.main()
