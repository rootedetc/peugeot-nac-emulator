#!/usr/bin/env python3
"""Wave 3F (2026-12-18) offline pins: media browsing rows + live playback.

Covers the clean opt-in harness support added for the w90 media lane:

* the bridge's NAC_RT_MEDIA_TOUR stock focus/activate channel
  (emulator-rt/guest-src/nac_stream_bridge.c) — input delivery through the
  shipped UiKit BaseButton::activate(), never a row interposer;
* the env plumbing (nac-tile-apps.sh launch env, qemu_rt3.py forward list);
* the witness's data-driven browse click plan (SIX_MEDIA_CLICKS) and the
  opt-in playback probe stage (SIX_MEDIA_PLAYBACK);
* the 7-track jukebox fixture extension (first three tracks byte-identical
  to the committed 3-file tree) and prepare_rt's alt-tree packing;
* the guest playback probe script (emulator-rt/guest/nac-media-playback.sh).

Run: python3 -m unittest tests.test_media_wave3f -v
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

WITNESS = ROOT / 'tools' / 'six_tile_witness.py'
BRIDGE = ROOT / 'emulator-rt' / 'guest-src' / 'nac_stream_bridge.c'
LAUNCHER = ROOT / 'emulator-rt' / 'guest' / 'nac-tile-apps.sh'
PLAYBACK = ROOT / 'emulator-rt' / 'guest' / 'nac-media-playback.sh'
QEMU_RT3 = ROOT / 'tools' / 'qemu_rt3.py'
PREPARE = ROOT / 'tools' / 'prepare_rt.py'
FIXTURE = ROOT / 'tools' / 'media_jukebox_fixture.py'
COMMITTED_TREE = ROOT / 'emulator-rt' / 'guest' / 'assets' / 'media-jukebox'

# The committed 3-file tree digest, pinned by evidence/w88-media-cas-slot5-
# 2026-12-17 (NAC_MEDIA_JUKEBOX_TREE_READY tree_sha256=a6389e2f...).
COMMITTED_TREE_SHA256 = (
    'a6389e2f4a4966c4a815d894eb2fb93e55e60116f02b2e98801d40d3d173b059')


def read(p: Path) -> str:
    return p.read_text(errors='replace')


def load_witness(case, env: dict | None = None):
    """Import the witness module fresh under a controlled environment.

    The witness reads its SIX_* knobs from os.environ both at import and at
    call time, so the test env stays applied until the case cleans up.
    """
    saved = dict(os.environ)

    def restore():
        os.environ.clear()
        os.environ.update(saved)
    case.addCleanup(restore)
    for k in ('SIX_MEDIA_MOMENTS', 'SIX_MEDIA_CLICKS', 'SIX_MEDIA_PLAYBACK'):
        os.environ.pop(k, None)
    if env:
        os.environ.update(env)
    os.environ.setdefault('SIX_TILES', 'media')
    ev = tempfile.TemporaryDirectory(prefix='w90-witness-ev-')
    case.addCleanup(ev.cleanup)
    os.environ['SIX_EVIDENCE'] = ev.name
    spec = importlib.util.spec_from_file_location('_w90_witness_probe', WITNESS)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class MediaClickPlanParsing(unittest.TestCase):
    """SIX_MEDIA_CLICKS is parsed defensively; nothing is ever guessed."""

    def setUp(self):
        self.mod = load_witness(self)

    def test_valid_plan(self):
        plan = self.mod.parse_media_clicks('1170,668,sources;944,668,list')
        self.assertEqual(plan, [(1170, 668, 'sources'), (944, 668, 'list')])

    def test_malformed_entries_are_skipped(self):
        plan = self.mod.parse_media_clicks('bad;1,2;3,x,label;;4,5,ok')
        self.assertEqual(plan, [(1, 2, 'click0'), (4, 5, 'ok')])

    def test_labels_are_filename_safe(self):
        plan = self.mod.parse_media_clicks('1,2,select row! (v2)')
        self.assertEqual(plan[0][2], 'select_row_v2_')

    def test_empty_string_yields_no_plan(self):
        self.assertEqual(self.mod.parse_media_clicks(''), [])
        self.assertEqual(self.mod.parse_media_clicks('   '), [])

    def test_missing_label_gets_a_stable_default(self):
        plan = self.mod.parse_media_clicks('10,20;30,40,named')
        self.assertEqual([p[2] for p in plan], ['click0', 'named'])


class MediaProbeGating(unittest.TestCase):
    """Every probe stage is opt-in; the default path is unchanged."""

    def test_all_off_by_default(self):
        mod = load_witness(self)
        self.assertFalse(mod.media_moments_enabled())
        self.assertFalse(mod.media_playback_enabled())
        self.assertFalse(mod.media_probe_enabled())

    def test_clicks_alone_enable_the_probe(self):
        mod = load_witness(self, {'SIX_MEDIA_CLICKS': '1,2, sources'.replace(' ', '')})
        self.assertTrue(mod.media_probe_enabled())
        self.assertFalse(mod.media_moments_enabled())

    def test_playback_alone_enables_the_probe(self):
        mod = load_witness(self, {'SIX_MEDIA_PLAYBACK': '1'})
        self.assertTrue(mod.media_probe_enabled())
        self.assertTrue(mod.media_playback_enabled())

    def test_zero_values_stay_off(self):
        mod = load_witness(self, {'SIX_MEDIA_PLAYBACK': '0', 'SIX_MEDIA_MOMENTS': 'no'})
        self.assertFalse(mod.media_probe_enabled())


class WitnessBrowseStages(unittest.TestCase):
    """The stage machine wiring for the browse clicks and playback probe."""

    def setUp(self):
        self.src = read(WITNESS)

    def test_dispatch_covers_the_new_stages(self):
        self.assertIn("elif st['stage'] in (10, 11, 12, 13, 14, 15):", self.src)

    def test_click_plan_skips_the_hardcoded_moment_clicks(self):
        # A configured plan owns the sequence: no double activation.
        self.assertGreaterEqual(self.src.count(
            "parse_media_clicks(os.environ.get('SIX_MEDIA_CLICKS'"), 3,
            'stage 10 (two exits) + stage 13 routing must all consult the plan')

    def test_outputs_are_written(self):
        self.assertIn("media-clicks.json", self.src)
        self.assertIn("media-playback.json", self.src)
        self.assertIn("sh /tmp/nac/nac-media-playback.sh", self.src)

    def test_playback_markers_are_collected_not_invented(self):
        body = self.src.split("if st['stage'] == 15:", 1)[1]
        body = body.split("st['stage'] = 3", 1)[0]
        self.assertIn("'NAC_MEDIA_PLAYBACK' in l", body)
        self.assertIn("console()", body)

    def test_browse_stage_machine_drives_clicks_and_captures(self):
        """Behavioral: a 2-click plan produces 2 bursts + 2 captures."""
        mod = load_witness(self, {'SIX_MEDIA_CLICKS': '11,22,first;33,44,second',
                            'SIX_MEDIA_MOMENT_WAIT': '5'})

        class Srv:
            focus = 'media'

            def queue_click_burst_stream(self, name, x, y):
                return True

        st = {'stage': 13, 'tiles': {'media': {}},
              'media_moments': {m: {'text': ''} for m in ('launch', 'sources', 'select')}}
        sent, saved = [], []
        con = lambda: ''
        step = lambda t: mod.media_open_moment_step(
            st, t, Srv(), 'media', sent.append,
            lambda server, name: saved.append(name) or {'nonblack': 1, 'sha256': 'x' * 64},
            con)
        step(0.0)    # stage 13: classify, route to the plan (stage 14)
        self.assertEqual(st['stage'], 14)
        step(1.0)    # click 0 sent
        step(2.0)    # waiting
        step(10.0)   # click 0 captured, click 1 next
        step(11.0)   # click 1 sent
        step(20.0)   # click 1 captured
        step(21.0)   # plan done -> stage 3 (no playback configured)
        self.assertEqual(st['stage'], 3)
        self.assertEqual(len(st['media_clicks']), 2)
        self.assertEqual([c['label'] for c in st['media_clicks']],
                         ['first', 'second'])
        self.assertEqual(len(saved), 2)
        out = json.loads((mod.EV / 'media-clicks.json').read_text())
        self.assertEqual(out['distinct_frames'], 1)  # same fake sha twice
        self.assertTrue(out['all_identical'])
        self.assertFalse(out['vehicle_tested'])


class BridgeMediaTourChannel(unittest.TestCase):
    """The bridge gate is opt-in, stock-API only, and marker-instrumented."""

    def setUp(self):
        self.src = read(BRIDGE)

    def test_gate_requires_unit_media_and_the_knob(self):
        m = re.search(r'static int media_tour_enabled\(void\) \{(.*?)\n\}',
                      self.src, re.S)
        self.assertIsNotNone(m)
        body = m.group(1)
        self.assertIn('NAC_RT_APP_UNIT', body)
        self.assertIn('"media"', body)
        self.assertIn('NAC_RT_MEDIA_TOUR', body)

    def test_activation_uses_the_stock_uikit_button_api(self):
        m = re.search(r'static int stock_button_activate\(void \*win.*?\n\}',
                      self.src, re.S)
        self.assertIsNotNone(m)
        body = m.group(0)
        self.assertIn('BaseButton', body)
        self.assertIn('_ZN10BaseButton8activateEv', body)
        self.assertIn('childItems', body)
        # no row function, no DB function, no render call in the input path
        for forbidden in ('MMS_DB', 'openDb', 'eglSwapBuffers', 'QPicture'):
            self.assertNotIn(forbidden, body)

    def test_marker_and_gui_thread_gate(self):
        self.assertIn('NAC_MEDIA_ACTIVATE', self.src)
        self.assertIn('int media = media_tour_enabled();', self.src)
        self.assertIn('!gui_thread || !settings_gui_thread()', self.src)

    def test_knob_off_keeps_the_raw_mouse_path(self):
        # deliver_input_events still resolves handle_mouse and delivers it
        # when neither tour is enabled.
        body = self.src.split('static void deliver_input_events(int gui_thread) {', 1)[1]
        self.assertIn('handle_mouse(win, local, local, buttons_state', body)


class EnvPlumbing(unittest.TestCase):
    """A knob read in the guest but not forwarded is measured off."""

    def test_qemu_rt3_forwards_nac_rt_media_tour(self):
        import env_forwarding_audit as AUDIT
        prefixed, _verbatim = AUDIT.forward_lists(QEMU_RT3)
        self.assertIn('MEDIA_TOUR', prefixed)

    def test_launcher_passes_the_knob_into_the_app_env(self):
        src = read(LAUNCHER)
        self.assertIn('NAC_RT_MEDIA_TOUR="${NAC_RT_MEDIA_TOUR:-0}"', src)
        # next to the settings tour knob it mirrors
        self.assertLess(src.index('NAC_RT_MEDIA_TOUR="${NAC_RT_MEDIA_TOUR:-0}"'),
                        src.index('NAC_RT_APP_UNIT="$t"'))

    def test_hit_probe_is_forwarded_too(self):
        # the run relies on the passive hit observer to name the item under
        # each click; it must reach the app environment as well
        import env_forwarding_audit as AUDIT
        prefixed, _verbatim = AUDIT.forward_lists(QEMU_RT3)
        self.assertIn('HIT_PROBE', prefixed)
        self.assertIn('NAC_RT_HIT_PROBE="${NAC_RT_HIT_PROBE:-0}"', read(LAUNCHER))

    def test_diag_env_persists_the_knob_to_the_tile_router(self):
        """Run A measured the trap: the knob reached the guest env but not the
        tile router, because the router reads the persisted switch list in
        nac-tile-diag-env.sh, not the boot environment. Both the writer and
        the loader must carry the name (phone run13 / nav run4 regressions)."""
        src = read(ROOT / 'emulator-rt' / 'guest' / 'nac-tile-diag-env.sh')
        write = src.split('nac_tile_diag_write() {', 1)[1].split('nac_tile_diag_load()', 1)[0]
        load = src.split('nac_tile_diag_load() {', 1)[1]
        self.assertIn("printf 'NAC_RT_MEDIA_TOUR=%s\\n' \"${NAC_RT_MEDIA_TOUR:-0}\"", write)
        self.assertIn('export NAC_RT_MEDIA_TOUR', load)
        # the launcher really loads that file
        launcher = read(LAUNCHER)
        self.assertIn('nac_tile_diag_load', launcher)


class JukeboxFixtureSevenTracks(unittest.TestCase):
    """The 7-track tree extends the committed 3-track tree byte-for-byte."""

    def setUp(self):
        sys.path.insert(0, str(ROOT / 'tools'))
        import media_jukebox_fixture as F
        self.F = F

    def test_three_file_build_reproduces_the_committed_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.F.build_tree(tmp, files=3)
            facts = self.F.check_tree(tmp, expect_files=3)
            self.assertEqual(facts['tree_sha256'], COMMITTED_TREE_SHA256)
            committed = json.loads(
                (COMMITTED_TREE / 'jukebox-tree.manifest.json').read_text())
            for entry in committed['entries']:
                a = Path(tmp) / entry['relpath']
                b = COMMITTED_TREE / entry['relpath']
                self.assertEqual(a.read_bytes(), b.read_bytes(), entry['relpath'])

    def test_seven_file_build_and_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            m = self.F.build_tree(tmp, files=7)
            facts = self.F.check_tree(tmp, expect_files=7)
            self.assertEqual(facts['files'], 7)
            self.assertEqual(m['files'], 7)
            self.assertNotEqual(facts['tree_sha256'], COMMITTED_TREE_SHA256)
            # the first three entries are the committed ones, unchanged
            committed = json.loads(
                (COMMITTED_TREE / 'jukebox-tree.manifest.json').read_text())
            for old, new in zip(committed['entries'], m['entries'][:3]):
                self.assertEqual(old['relpath'], new['relpath'])
                self.assertEqual(old['sha256'], new['sha256'])

    def test_out_of_range_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(SystemExit):
                self.F.build_tree(tmp, files=8)


class PrepareRtAltTree(unittest.TestCase):
    """One built initrd carries both A/B trees (source-structure pin)."""

    def setUp(self):
        self.src = read(PREPARE)

    def test_alt_tree_knob_and_destination(self):
        self.assertIn('NAC_MEDIA_JBX_ALT_FILES', self.src)
        self.assertIn('media-jukebox-alt', self.src)
        self.assertIn('NAC_MEDIA_JUKEBOX_ALT_TREE_PACKED', self.src)

    def test_alt_tree_uses_the_same_builder_and_checker(self):
        body = self.src.split('def stage_media_jukebox_fixture', 1)[1]
        body = body.split('\ndef ', 1)[0]
        self.assertEqual(body.count('media_jukebox_fixture.build_tree'), 2)
        self.assertEqual(body.count('media_jukebox_fixture.check_tree'), 2)

    def test_primary_tree_default_unchanged(self):
        body = self.src.split('def stage_media_jukebox_fixture', 1)[1]
        body = body.split('\ndef ', 1)[0]
        self.assertIn('NAC_MEDIA_JBX_FILES", "3"', body)


class GuestPlaybackProbe(unittest.TestCase):
    """The probe script is bounded, prefixed, and talks to the real service."""

    def setUp(self):
        self.src = read(PLAYBACK)

    def test_shell_syntax(self):
        r = subprocess.run(['sh', '-n', str(PLAYBACK)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_every_marker_carries_the_prefix(self):
        self.assertIn('NAC_MEDIA_PLAYBACK_PREFIX:-NAC_MEDIA_PLAYBACK', self.src)
        self.assertIn('say() { echo "$P $*"; }', self.src)

    def test_targets_the_shipped_mms_surface(self):
        self.assertIn('DEST=com.contiautomotive.Multimedia', self.src)
        self.assertIn('com.contiautomotive.Multimedia.Manager', self.src)
        self.assertIn('com.contiautomotive.Multimedia.Playback', self.src)
        self.assertIn('GetPlaybackStatus', self.src)
        self.assertIn('"$PLB.Play"', self.src)
        self.assertIn('"$PLB.Stop"', self.src)
        self.assertIn('Introspect', self.src)

    def test_position_is_read_twice_with_a_gap(self):
        self.assertIn('POSITION_1', self.src)
        self.assertIn('POSITION_2', self.src)
        i1 = self.src.index('POSITION_1')
        i2 = self.src.index('POSITION_2')
        self.assertIn('sleep 3', self.src[i1:i2])

    def test_pulse_audio_checks_are_stock_and_honest(self):
        self.assertIn('PULSE_SOCKET', self.src)
        self.assertIn('list short sinks', self.src)
        self.assertIn('list short sink-inputs', self.src)
        self.assertIn('PULSE_PACTL present=0', self.src)

    def test_no_writes_and_no_mocking(self):
        for forbidden in ('libNacMmsMock', 'LD_PRELOAD', '> /var', 'tee ',
                          'module-null-sink', 'paplay', 'pacat'):
            self.assertNotIn(forbidden, self.src)

    def test_bounded_waits(self):
        self.assertIn('--reply-timeout', self.src)
        self.assertIn('NAC_MEDIA_PLAYBACK_TIMEOUT_MS:-4000', self.src)


if __name__ == '__main__':
    unittest.main()
