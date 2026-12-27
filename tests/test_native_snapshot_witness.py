#!/usr/bin/env python3
"""Offline tests for tools/native_snapshot_witness.py (no QEMU, no assets).

The witness is a runtime tool, but its evidence parsing is pure and that is
where a wrong answer would be silent: a misparsed HMP `xp` dump would turn the
"guest did not repaint" verdict into noise, and a channel-permuted frame
comparison would report a match that is not there. These tests pin the parsers
against the exact text/bytes shapes the tool consumes at runtime, including the
HMP quirk that the address token carries no 0x prefix while the data words do,
and the LCDIF register window that decodes (offset & ~0xf) >> 4 (so a linear
xp sweep returns each register four times).

Offline only: vehicle_tested=false, installable=false.
"""
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import native_snapshot_witness as w  # noqa: E402


class FakeQmp:
    """Stands in for the witness QMP client: records commands, returns text."""

    def __init__(self, replies):
        self.replies = list(replies)
        self.commands = []

    def cmd(self, obj):
        self.commands.append(obj)
        if not self.replies:
            return {'error': 'no more replies'}
        return self.replies.pop(0)


class StalledDisplayTest(unittest.TestCase):
    @patch.object(w, 'FRAME_SIZE', (2, 1))
    @patch.object(w, 'frame', return_value={'lit': 0})
    @patch.object(w, 'lcdif_state', return_value={'cur_buf': 0x72100000,
                                                 'transfer_count': 0x10002})
    @patch.object(w, 'fb_dump')
    def test_guest_lit_even_when_scanout_black(self, dump, state, frame):
        dump.return_value = bytes.fromhex('000000ff 00000100')
        result = w.probe_stalled_display(None, '.', 'control')
        self.assertEqual(result['guest_lit_px'], 1)
        self.assertEqual(result['scanout']['lit'], 0)
        self.assertEqual(result['cur_buf_after'], 0x72100000)
        dump.return_value = b''
        result = w.probe_stalled_display(None, '.', 'control')
        self.assertIn('error', result)
        self.assertNotIn('guest_lit_px', result)

    @patch.object(w, 'frame', return_value={'lit': 0})
    @patch.object(w, 'lcdif_state', return_value={'error': 'unreadable'})
    @patch.object(w, 'fb_dump')
    def test_no_read_from_missing_buffer(self, dump, state, frame):
        result = w.probe_stalled_display(None, '.', 'resume')
        dump.assert_not_called()
        self.assertNotIn('guest_lit_px', result)


class HmpParseTest(unittest.TestCase):
    def test_address_token_is_not_mistaken_for_a_data_word(self):
        # Real xp output: the address is 16 bare hex digits, data is 0x-prefixed.
        qmp = FakeQmp([{'return': '0000000002400000: 0x000a0f21\n'}])
        self.assertEqual(w.read_words(qmp, 0x02400000, 1), [0x000A0F21])
        self.assertEqual(qmp.commands[0]['arguments']['command-line'],
                         'xp /1wx 0x2400000')

    def test_multiword_line(self):
        qmp = FakeQmp([{'return': '0000000024000040: 0x73a20000 0x00000000 '
                                 '0xffffffff\n'}])
        self.assertEqual(w.read_words(qmp, 0x02400040, 3),
                         [0x73A20000, 0x00000000, 0xFFFFFFFF])

    def test_error_reply_yields_no_words(self):
        qmp = FakeQmp([{'error': 'bad address'}])
        self.assertEqual(w.read_words(qmp, 0x02400000, 1), [])

    def test_lcdif_registers_are_read_at_their_own_offsets(self):
        """One xp per register: a linear sweep aliases four words per register."""
        values = {0x00: 0x000A0F21, 0x10: 0x01070200, 0x30: 0x02D00F00,
                  0x40: 0x73A20000, 0x50: 0x73A20000, 0x230: 0x00000000}
        lines = [{'return': '%016x: 0x%08x\n' % (w.LCDIF_BASE + off, val)}
                 for off, val in values.items()]
        qmp = FakeQmp(lines)
        state = w.lcdif_state(qmp)
        self.assertEqual(state['ctrl'], 0x000A0F21)
        self.assertEqual(state['ctrl1'], 0x01070200)
        self.assertEqual(state['transfer_count'], 0x02D00F00)
        self.assertEqual(state['cur_buf'], 0x73A20000)
        self.assertTrue(state['running'])
        self.assertEqual(len(qmp.commands), len(values))

    def test_lcdif_base_matches_the_generated_device_address(self):
        patch = (ROOT / 'tools/patches/qemu-11.1.4-lcdif.patch').read_text()
        self.assertIn('FSL_IMX6_IPU_1_ADDR', patch)
        self.assertNotIn('__APPLE__', patch)
        self.assertEqual(w.LCDIF_BASE, 0x02400000)


class PreSaveLivenessTest(unittest.TestCase):
    """A lit frame is not a live UI: the save lane must prove a reaction.

    The 2026-12-18 slot-3 lane showed the failure mode this gate exists for:
    the Settings module sat on its LOADING dialog and later blanked the panel,
    and a click in that state changed 0 px -- indistinguishable from a resume
    defect unless the save point itself is proven live.
    """

    def test_a_loading_or_blank_panel_is_not_live(self):
        self.assertFalse(w.scanout_reacted([], 0))
        self.assertFalse(w.scanout_reacted([0, 0, 0, 0], 0))

    def test_a_real_tap_that_paints_once_counts(self):
        # W70 Profile 2: 0 / 34144 / 61221 / ... then it settles.
        self.assertTrue(w.scanout_reacted([0, 34144, 61221, 61221], 0))

    def test_animation_floor_raises_the_bar(self):
        self.assertTrue(w.scanout_reacted([60000, 90000], 0))
        self.assertFalse(w.scanout_reacted([60000, 90000], 30000))

    def test_save_lane_probes_before_it_saves(self):
        source = (ROOT / 'tools/native_snapshot_witness.py').read_text()
        probe = source.index('save-liveness')
        save = source.index("native_snapshot.save(directory / 'qmp'")
        self.assertLess(probe, save,
                        'the liveness probe must run before savevm')
        self.assertIn('scanout_reacted(px, anim_floor)', source)
        self.assertIn('refusing to save', source)
        self.assertIn("topology=lane_topology(env, lane)", source)


class PostResumeCausalityTest(unittest.TestCase):
    """Delayed end-state repaint passes; a transient frame or noise does not."""

    def test_tail_repaint_must_persist(self):
        self.assertFalse(w.sustained_tail_causal([], 0))
        self.assertFalse(w.sustained_tail_causal([0, 0, 0], 0))
        self.assertTrue(w.sustained_tail_causal([0, 0, 34144, 34144], 0))
        # A change that reverts to the control is a transient, not a pass.
        self.assertFalse(w.sustained_tail_causal([34144, 34144, 0, 0], 0))
        self.assertFalse(w.sustained_tail_causal([34144], 0))

    def test_tail_repaint_respects_the_animation_floor(self):
        self.assertFalse(w.sustained_tail_causal([90000, 90000], 30000))
        self.assertTrue(w.sustained_tail_causal([90001, 90001], 30000))

    def test_post_click_window_covers_the_stock_transition_latency(self):
        self.assertGreaterEqual(w.POST_FRAMES * w.POST_FRAME_INTERVAL_S, 8.0)
        source = (ROOT / 'tools/native_snapshot_witness.py').read_text()
        self.assertIn('sustained_tail_causal(per_frame, anim_floor)', source)
        self.assertIn("'first_repaint_s'", source)


class FrameBufferEvidenceTest(unittest.TestCase):
    def _ppm(self, directory, pixels, width):
        body = b''.join(bytes(px) for px in pixels)
        path = Path(directory) / 'frame.ppm'
        path.write_bytes(b'P6\n%d %d\n255\n' % (width,
                                               len(pixels) // width) + body)
        return path

    def test_scanout_match_is_one_when_the_guest_buffer_is_the_panel(self):
        pixels = [(0, 0, 0), (255, 0, 0), (0, 255, 0), (0, 0, 255)]
        raw = bytearray()
        for r, g, b in pixels:
            raw += bytes((b, g, r, 0xff))          # 32bpp little endian, A high
        with tempfile.TemporaryDirectory() as tmp:
            ppm = self._ppm(tmp, pixels, 2)
            result = w.fb_compare(ppm, bytes(raw), 2, 2)
        self.assertEqual(result['samples'], 4)
        self.assertEqual(result['matching'], 4)
        self.assertEqual(result['ratio'], 1.0)

    def test_scanout_match_reports_a_stale_panel(self):
        pixels = [(0, 0, 0), (255, 0, 0), (0, 255, 0), (0, 0, 255)]
        raw = bytearray()
        for _ in pixels:
            raw += bytes((0, 0, 0, 0xff))          # buffer never reached panel
        with tempfile.TemporaryDirectory() as tmp:
            ppm = self._ppm(tmp, pixels, 2)
            result = w.fb_compare(ppm, bytes(raw), 2, 2)
        self.assertEqual(result['matching'], 1)     # the black target only
        self.assertLess(result['ratio'], 1.0)

    def test_lit_pixels_count(self):
        raw = bytes((0, 0, 0, 0xff, 1, 2, 3, 0xff, 0, 0, 0, 0xff))
        self.assertEqual(w.fb_lit(raw), 1)


class LivenessParsingTest(unittest.TestCase):
    def test_guest_uptime_samples(self):
        text = ('NAC_STOCK_FB t=233.44 pan=0,0 blank=unknown\n'
                'NAC_STOCK_FB t=234.59 pan=0,720 blank=unknown\n')
        self.assertEqual(w.guest_uptime(text), [233.44, 234.59])

    def test_mt_touch_delivery_markers(self):
        text = ('NAC_MT_TOUCH_EMIT press n=1 tid=0 src_x=18270\n'
                'NAC_MT_TOUCH_EMIT release n=1 tid=0 src_x=18270\n')
        self.assertEqual(w.input_delivery(text),
                         {'mt_touch_emit': 2, 'press': 1, 'release': 1})

    def test_failure_tokens_cover_a_failed_settings_prestart(self):
        for token in ('NAC_STOCK_SETTINGS=start_failed',
                      'NAC_STOCK_SETTINGS=missing_hmi'):
            self.assertIn(token, w.FAILURE_TOKENS)


class PanelClickParseTest(unittest.TestCase):
    def test_valid_clicks(self):
        self.assertEqual(w.parse_panel_click('1810,142'), (1810, 142))
        self.assertEqual(w.parse_panel_click('0,0'), (0, 0))
        self.assertEqual(w.parse_panel_click('1919,719'), (1919, 719))

    def test_malformed_and_off_panel_clicks_are_rejected(self):
        for bad in ('1810', '1,2,3', 'a,b', '-1,5', '1920,5', '5,720', ''):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    w.parse_panel_click(bad)


class LaneDefaultsTest(unittest.TestCase):
    def test_default_lane_is_unified_full_app_home_carousel(self):
        env, applied = w.apply_lane_defaults({})
        self.assertEqual(env['NAC_STOCK_HMI_APPS'], '1')
        self.assertEqual(env['NAC_STOCK_VCAR'], '1')
        self.assertEqual(env['NAC_GAL2D'], '1')
        self.assertEqual(env['NAC_GAL2D_STATS'], '1')
        self.assertEqual(env['NAC_NATIVE_VUC_SYNC'], '1')
        self.assertEqual(env['NAC_STOCK_NSM_ADVANCE'], '1')
        self.assertEqual(env['NAC_STOCK_HOME_SKIP'], '0')
        self.assertEqual(env['NAC_STOCK_GAL_LAYER_ALPHA'], '0')
        self.assertIn('NAC_STOCK_HMI_APPS', applied)
        self.assertIn('NAC_STOCK_HOME_SKIP', applied)
        self.assertTrue(w.home_carousel_save_point(env))

    def test_explicit_env_overrides_the_witness_defaults(self):
        env, applied = w.apply_lane_defaults({
            'NAC_STOCK_HMI_APPS': '0',
            'NAC_STOCK_HOME_SKIP': '1',
            'NAC_STOCK_SETTINGS_START': '1',
        })
        self.assertEqual(env['NAC_STOCK_HMI_APPS'], '0')
        self.assertEqual(env['NAC_STOCK_HOME_SKIP'], '1')
        self.assertNotIn('NAC_STOCK_HMI_APPS', applied)
        self.assertNotIn('NAC_STOCK_HOME_SKIP', applied)
        # An unset knob still gets its deterministic default.
        self.assertEqual(env['NAC_STOCK_VCAR'], '1')
        self.assertEqual(env['NAC_GAL2D'], '1')
        self.assertEqual(env['NAC_STOCK_NSM_ADVANCE'], '1')
        self.assertFalse(w.home_carousel_save_point(env))

    def test_build_snapshot_env_pins_assets_qemu_and_home_trigger(self):
        env = w.build_snapshot_env(
            {'NAC_GAL2D': '1'},
            assets=Path('/tmp/nac-assets'),
            qemu=Path('/tmp/qemu-system-arm'),
            home_trigger=Path('/tmp/vuc-home.trigger'),
            qmp_path=Path('/tmp/nac-snap-qmp'),
        )
        self.assertEqual(env['NAC_ASSETS'], '/tmp/nac-assets')
        self.assertEqual(env['NAC_VUC_QEMU'], '/tmp/qemu-system-arm')
        self.assertEqual(env['NAC_QEMU'], '/tmp/qemu-system-arm')
        self.assertEqual(env['NAC_VUC_HOME_TRIGGER_PATH'], '/tmp/vuc-home.trigger')
        self.assertEqual(env['NAC_NATIVE_QMP'], '/tmp/nac-snap-qmp')
        self.assertEqual(env['NAC_STOCK_HMI_APPS'], '1')
        self.assertEqual(env['NAC_STOCK_VCAR'], '1')
        self.assertEqual(env['NAC_GAL2D'], '1')
        self.assertEqual(env['NAC_STOCK_HOME_SKIP'], '0')
        self.assertEqual(env['NAC_NATIVE_DISPLAY'], 'none')
        self.assertEqual(env['NAC_STOCK_GAL_LAYER_ALPHA'], '0')

    def test_full_stack_mocks_are_recorded_and_passed_through(self):
        env, applied = w.apply_lane_defaults({
            'NAC_STOCK_CONNECTIVITY_MOCKS': '1',
            'NAC_STOCK_RADIO_MOCK': '1',
        })
        self.assertEqual(env['NAC_STOCK_CONNECTIVITY_MOCKS'], '1')
        self.assertEqual(env['NAC_STOCK_RADIO_MOCK'], '1')
        self.assertEqual(env['NAC_STOCK_GAL_LAYER_ALPHA'], '0')
        self.assertNotIn('NAC_STOCK_CONNECTIVITY_MOCKS', applied)
        self.assertNotIn('NAC_STOCK_RADIO_MOCK', applied)
        self.assertEqual(w.lane_topology(env), {
            'gal2d': '1',
            'audio_live': '0',
            'audio_device': 'none',
            'nav_map': '0',
            'usb_mp3': '0',
            'radio_mock': '1',
            'connectivity_mocks': '1',
            'gal_layer_alpha': '0',
            'mem': '2G',
            'smp': '4',
        })
        full = w.lane_topology(env, [
            '--full', '--usb-mp3', './music', '--nav-map', './map.img',
            '--audio-live',
        ])
        self.assertEqual(full['usb_mp3'], '1')
        self.assertEqual(full['nav_map'], '1')
        self.assertEqual(full['audio_live'], '1')
        self.assertEqual(full['audio_device'], 'usb')
        self.assertEqual(full['radio_mock'], '1')
        self.assertEqual(full['connectivity_mocks'], '1')
        built = w.build_snapshot_env(
            env,
            assets=Path('/tmp/nac-assets'),
            qemu=Path('/tmp/qemu-system-arm'),
            home_trigger=Path('/tmp/vuc-home.trigger'),
        )
        self.assertEqual(built['NAC_STOCK_CONNECTIVITY_MOCKS'], '1')
        self.assertEqual(built['NAC_STOCK_RADIO_MOCK'], '1')
        self.assertEqual(built['NAC_STOCK_GAL_LAYER_ALPHA'], '0')
        self.assertEqual(built['NAC_GAL2D'], '1')

    def test_radio_app_and_gal2d_stats_parsers(self):
        radio = w.parse_radio_app(
            'NAC_FULLOS_RADIO_APP unit=ovip-sys-radio-app.service active=active\n'
            'NAC_FULLOS_RADIO_APP prop=ActiveState value=active\n')
        self.assertEqual(radio['ActiveState'], 'active')
        stats = w.parse_gal2d_stats(
            'NAC_GAL2D_STATS hit=254 copy=200 blend=54 sw=2 premult=0 '
            'format-conv=2 scale=0 overlap=0 gva-miss=0 status-err=0 '
            'dst-miss=0 mmio-absent=0 mmio-cache-skip=0\n')
        self.assertEqual(stats['hit'], 254)
        self.assertEqual(stats['sw'], 2)
        self.assertEqual(stats['hardware_offload_pct'], 99.22)

    def test_center_lit_ignores_the_sidebars(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'frame.ppm'
            wpx, hpx = w.FRAME_SIZE
            # 1x1 style would fail dimensions; use a small synthetic frame
            # with only sidebar columns lit to prove the centre stays zero.
            row = bytearray(wpx * 3)
            for x in range(0, 320):
                row[x * 3:x * 3 + 3] = b'\xff\xff\xff'
            for x in range(1600, wpx):
                row[x * 3:x * 3 + 3] = b'\xff\xff\xff'
            body = bytes(row) * hpx
            path.write_bytes(b'P6\n%d %d\n255\n' % (wpx, hpx) + body)
            self.assertEqual(w.center_lit_px(path), 0)
            row[600 * 3:600 * 3 + 3] = b'\x80\x80\x80'
            body = bytes(row) * hpx
            path.write_bytes(b'P6\n%d %d\n255\n' % (wpx, hpx) + body)
            # 4x4 sampled grid: one lit column at x=600 yields hpx/4 hits.
            self.assertEqual(w.center_lit_px(path), len(range(0, hpx, 4)))


class CarouselResumeClickTest(unittest.TestCase):
    """Wave 4 Slot 3 restored the carousel, then the 20 s liveness wait
    outlasted the stock 7 s popup timer. The click must see a lit carousel.
    """

    def test_default_click_reopens_even_if_carousel_still_lit(self):
        env = {'NAC_STOCK_HOME_SKIP': '0'}
        self.assertTrue(w.should_reopen_carousel_before_click(
            env, click_explicit=False, carousel_lit=True))
        self.assertTrue(w.should_reopen_carousel_before_click(
            env, click_explicit=False, carousel_lit=False))

    def test_explicit_click_reopens_only_after_auto_dismiss(self):
        env = {'NAC_STOCK_HOME_SKIP': '0'}
        self.assertFalse(w.should_reopen_carousel_before_click(
            env, click_explicit=True, carousel_lit=True))
        self.assertTrue(w.should_reopen_carousel_before_click(
            env, click_explicit=True, carousel_lit=False))

    def test_settings_only_lane_does_not_reopen_carousel(self):
        env = {'NAC_STOCK_HOME_SKIP': '1'}
        self.assertFalse(w.should_reopen_carousel_before_click(
            env, click_explicit=False, carousel_lit=False))

    def test_click_flag_explicit_detects_override(self):
        self.assertFalse(w.click_flag_explicit(['witness.py', '--out', '/tmp/x']))
        self.assertTrue(w.click_flag_explicit(
            ['witness.py', '--click', '1070,670']))
        self.assertTrue(w.click_flag_explicit(
            ['witness.py', '--click=1810,142']))

    def test_carousel_lane_defaults_to_lit_media_tile(self):
        env, _applied = w.apply_lane_defaults({})
        self.assertTrue(w.home_carousel_save_point(env))
        self.assertEqual(w.default_click_for_lane(env), '565,120')
        self.assertEqual(w.resolve_click(env), (565, 120))
        self.assertEqual(w.DEFAULT_CAROUSEL_CLICK, '565,120')

    def test_settings_only_lane_keeps_footer_default_click(self):
        env, _applied = w.apply_lane_defaults({
            'NAC_STOCK_HMI_APPS': '0',
            'NAC_STOCK_HOME_SKIP': '1',
        })
        self.assertFalse(w.home_carousel_save_point(env))
        self.assertEqual(w.default_click_for_lane(env), '1070,670')
        self.assertEqual(w.resolve_click(env), (1070, 670))
        self.assertEqual(w.DEFAULT_CLICK, '1070,670')

    def test_explicit_click_overrides_both_lane_defaults(self):
        carousel, _applied = w.apply_lane_defaults({})
        settings, _applied = w.apply_lane_defaults({
            'NAC_STOCK_HOME_SKIP': '1',
        })
        self.assertEqual(w.resolve_click(carousel, '1810,142'), (1810, 142))
        self.assertEqual(w.resolve_click(settings, '565,600'), (565, 600))
        self.assertEqual(w.resolve_click(carousel, '1070,670'), (1070, 670))

    def test_wave6_rehome_carousel_default_click_is_solidly_lit(self):
        frames = Path('/tmp/nac-w7-wave6-slot3-snap-out')
        pngs = (
            frames / 'frames-png' / 'resume-rehome-carousel.png',
            frames / 'frames' / 'resume-rehome-carousel.png',
        )
        present = [path for path in pngs if path.is_file()]
        if not present:
            self.skipTest('Wave 6 Slot 3 resume-rehome carousel is not on this host')
        from PIL import Image
        env, _applied = w.apply_lane_defaults({})
        x, y = w.resolve_click(env)
        self.assertEqual((x, y), (565, 120))
        old = w.parse_panel_click(w.DEFAULT_CLICK)
        for path in present:
            with self.subTest(path=str(path)):
                im = Image.open(path).convert('RGB')
                self.assertEqual(im.size, w.FRAME_SIZE)
                lit = 0
                for yy in range(y - 10, y + 11):
                    for xx in range(x - 10, x + 11):
                        if max(im.getpixel((xx, yy))) > 0:
                            lit += 1
                self.assertEqual(lit, 21 * 21)
                self.assertGreater(max(im.getpixel((x, y))), 0)
                ox, oy = old
                old_lit = 0
                for yy in range(oy - 10, oy + 11):
                    for xx in range(ox - 10, ox + 11):
                        if max(im.getpixel((xx, yy))) > 0:
                            old_lit += 1
                self.assertEqual(old_lit, 0)
                self.assertEqual(im.getpixel(old), (0, 0, 0))

    def test_liveness_window_outlasts_stock_carousel_timer(self):
        self.assertGreater(20, w.STOCK_CAROUSEL_AUTO_CLOSE_S)
        source = (ROOT / 'tools/native_snapshot_witness.py').read_text()
        resume = source.index('def resume_lane(')
        live = source.index("watch = min(budget, 20)", resume)
        reopen = source.index('should_reopen_carousel_before_click(', resume)
        control = source.index("f'{tag}-control-{i}.ppm'", resume)
        click = source.index('for batch in build_click(x, y, w, h):', control)
        self.assertLess(live, reopen)
        self.assertLess(reopen, control)
        self.assertLess(control, click)
        self.assertIn('increment_home_counter', source)
        self.assertIn('wait_for_lit_carousel', source)
        self.assertIn('sustained_tail_causal(per_frame, anim_floor)', source)
        self.assertIn('scanout_diff_pre_save_vs_resume_px', source)
        self.assertIn('CAUSAL_MIN_PX', source)

    def test_reopen_retries_home_until_six_tiles(self):
        calls = {'seq': 0}

        def fake_increment(path):
            calls['seq'] += 1
            return calls['seq']

        waits = [(False, {'six_tiles': False}), (True, {'six_tiles': True})]

        def fake_wait(qmp, png, proc, budget=w.CAROUSEL_WAIT_S):
            return waits.pop(0)

        proc = type('P', (), {'poll': staticmethod(lambda: None)})()
        with tempfile.TemporaryDirectory() as tmp:
            trigger = Path(tmp) / 'home.trigger'
            trigger.write_text('0\n')
            with patch.object(w, 'increment_home_counter', side_effect=fake_increment), \
                    patch.object(w, 'wait_for_lit_carousel', side_effect=fake_wait):
                ok, info = w.reopen_home_carousel(
                    None, {'NAC_VUC_HOME_TRIGGER_PATH': str(trigger)},
                    proc, tmp, 'resume')
        self.assertTrue(ok)
        self.assertEqual(len(info['attempts']), 2)
        self.assertEqual(info['home_seq'], 2)

    def test_wave4_slot3_frames_show_carousel_dismissed_after_liveness(self):
        frames = Path('/tmp/nac-w7-wave4-slot3-snap-out/frames')
        first = frames / 'resume-first.ppm'
        pre = frames / 'resume-pre-1.ppm'
        if not first.is_file() or not pre.is_file():
            self.skipTest('Wave 4 Slot 3 snapshot frames are not on this host')
        from PIL import Image
        from w91_carousel_probe import has_six_carousel_tiles
        with tempfile.TemporaryDirectory() as tmp:
            first_png = Path(tmp) / 'first.png'
            pre_png = Path(tmp) / 'pre.png'
            Image.open(first).save(first_png)
            Image.open(pre).save(pre_png)
            self.assertTrue(has_six_carousel_tiles(first_png))
            self.assertFalse(has_six_carousel_tiles(pre_png))


if __name__ == '__main__':
    unittest.main()
