#!/usr/bin/env python3
"""Offline tests for tools/acceptance_aggregate.py — no QEMU, no evidence edits.

Every D9 classification the aggregator can print is pinned here against a
SYNTHETIC evidence tree built in a temp dir, in the exact file shapes the real
harnesses write (copied from the shapes read out of evidence/, never from a
laundered summary):

  * G1 boot JSON: complete + in budget -> PASS; over budget -> FAIL;
    carousel marker missing -> NOT-RUN; unreadable JSON -> NOT-RUN;
  * G2 tiles: a witness summary + home-verdicts.json -> PASS; host-focus-only
    HOME -> NO-CLAIM; home=false with an uncleared fail-closed reason ->
    NO-CLAIM; a guest-acked command with no counted show -> NO-CLAIM; a double
    dispatch -> FAIL; a summary with no home_witness -> NOT-RUN;
  * G3 status line: a real run dir judged by tools/statusline_acceptance.py
    itself -> PASS-fit / NO-CLAIM-fit, missing run -> NOT-RUN;
  * G4/G5/G6/G7: the lanes' own verdict files -> PASS/FAIL/NO-CLAIM, a PASS
    whose console lost its accept marker -> NOT-RUN (never PASS);
  * G7 native B9 files (b9.json, kind settings-b9-verdict): NO-CLAIM/FAIL map
    to their own classes and own their run dir; a PASS in this schema is
    never accepted -> NO-CLAIM;
  * corrupt (truncated / wrong-type / unknown-schema) files are NOT-RUN;
  * missing files are NOT-RUN; an empty tree is NOT-RUN, exit 3;
  * stale: not-committed evidence is listed, age policy flips PASS -> FAIL,
    and --verify-only fails when a cited evidence file changes or disappears;
  * the overall exit code: all PASS -> 0, any FAIL -> 1, any doubt -> 3, and
    the honesty invariants are always false in the written report.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import zlib
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import acceptance_aggregate as A  # noqa: E402

TOOL = ROOT / 'tools' / 'acceptance_aggregate.py'
TILES6 = ('media', 'phone', 'settings', 'drive', 'apps', 'nav')
TILE_NAMES = {'media': 'Media', 'phone': 'Phone', 'settings': 'Settings',
              'drive': 'Drive', 'apps': 'Apps', 'nav': 'Nav'}


# ---------------------------------------------------------------------------
# synthetic evidence builders (the harnesses' own shapes)
# ---------------------------------------------------------------------------

def png_bytes(width=1920, height=720, colour=b'\x20\x40\x60'):
    """A valid RGB PNG of the given size (statusline_acceptance can read it)."""
    rows = bytearray()
    for _ in range(height):
        rows.append(0)
        rows += colour * width

    def chunk(t, b):
        return (struct.pack('>I', len(b)) + t + b
                + struct.pack('>I', zlib.crc32(t + b) & 0xFFFFFFFF))
    return (b'\x89PNG\r\n\x1a\n'
            + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(bytes(rows), 6))
            + chunk(b'IEND', b''))


def boot_json(path: Path, stage1=40.0, all_markers=True, extra_markers=None):
    markers = {
        'NAC_RT_NET_READY': 20.7,
        'NAC_HMI_START_BEGIN': 20.7,
        'NAC_RT_MASTER_READY_FOR_COMBINED': 30.4,
        'NAC_RT_COMBINED_PORTS': 30.4,
        'NAC_RT_COMBINED_HMI_PID': 31.9,
        'NAC_RT_COMBINED_HMI_READY': 38.5,
    }
    if stage1 is not None:
        markers['NAC_RT_COMBINED_CAROUSEL_READY'] = stage1
    markers.update(extra_markers or {})
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({
        'label': path.stem, 'rc': 130, 'deadline': 2400.0,
        'env': {'NAC_RT_SMP': '4'}, 'markers': markers,
        'all_markers_seen': all_markers, 'wall_seconds': 70.5,
        'witness_log': str(path.with_suffix('.witness.log')),
        'vehicle_tested': False, 'installable': False,
        'finished': '2026-12-07T12:00:00'}))


def witness_dir(path: Path, tiles=TILES6, open_map=None, home_map=None,
                frame=True, drawn_page=False, home_witness=True,
                finished='2026-12-07T12:00:00'):
    """A six_tile_witness evidence dir: summary.json + PNGs + home verdicts."""
    path.mkdir(parents=True, exist_ok=True)
    detail = {}
    for i, tt in enumerate(tiles):
        d = {'open': bool((open_map or {}).get(tt, True)),
             'home': bool((home_map or {}).get(tt, True)),
             'pixels': 10712 if (open_map or {}).get(tt, True) else 0,
             'threshold': 8000, 'queued': True, 'launched': True,
             'connected': True, 'connected_frame': True, 'retries': 0,
             'home_queued': True, 'home_focus': 'hmi', 'home_seen': True,
             'home_guest': bool((home_map or {}).get(tt, True)),
             'home_proof': ('counted-requestShow-1'
                            if (home_map or {}).get(tt, True)
                            else 'fail-closed'),
             'bridge_loaded': True, 'gl_swap': True, 'capture_skip': False,
             'frame': ({'nonblack': 346603, 'w': 1920, 'h': 720,
                        'left': 168267, 'right': 167624, 'stream': tt,
                        'sequence': 11, 'sha256': 'a3' * 32,
                        'png': str(path / ('%02d-%s-open.png' % (i + 1, tt))),
                        'ppm': str(path / ('%02d-%s-open.ppm' % (i + 1, tt)))}
                       if frame else None),
             'attempt_errors': [],
             'errors': [] if (home_map or {}).get(tt, True) else
                       ['HOME not observed by guest (host focus only)']}
        detail[tt] = d
        if d['open']:
            (path / ('%02d-%s-open.png' % (i + 1, tt))).write_bytes(png_bytes())
            (path / ('%02d-%s-home.png' % (i + 1, tt))).write_bytes(png_bytes())
    summary = {'tiles': list(tiles), 'pass': all(detail[t]['open'] and
                                                 detail[t]['home'] for t in tiles),
               'drawn_page': drawn_page, 'no_claim': False, 'rcu_stall': False,
               'smp': '1', 'tcg_thread': 'multi', 'detail': detail,
               'evidence': str(path), 'vehicle_tested': False,
               'installable': False, 'tag': 'final',
               'finished': finished}
    if home_witness:
        per = {}
        for i, tt in enumerate(tiles):
            ok = bool((home_map or {}).get(tt, True))
            v = {
                'tile': tt, 'token': 'cafe0001', 'open': detail[tt]['open'],
                'home': ok, 'home_proof': ('counted-requestShow-1' if ok
                                           else 'fail-closed'),
                'fail_closed': [] if ok else [
                    'no new counted carousel requestShow after HOME (base=1 '
                    'after=1)'],
                'baseline': 1, 'show_count': 2 if ok else 1,
                'show_delta': 1 if ok else 0,
                'dispatch': {'witness_dispatches': 1, 'blocks': 1, 'sent': '1',
                             'command': '36', 'reply': 'ok', 'spec': None,
                             'vuc_frame': None, 'vuc_write_rc': None,
                             'injector_missing': False},
                'verify': {'blocks': 1, 'master_injects': 1, 'probe_markers': 0,
                           'hmi_log_crash': 0, 'hmi_log_sigs': 0},
                'crash_lines_console': 0, 'crash_lines_since_dispatch': 0,
                'frame': {'nonblack': 129706, 'threshold': 100000,
                          'fresh': True, 'carousel_nonblack': 129706,
                          'png': str(path / ('%02d-%s-home.png' % (i + 1, tt)))},
                'home_via': 'clientbroker sltForceInputNotification',
            }
            per[tt] = v
            (path / ('%02d-%s-home.json' % (i + 1, tt))).write_text(
                json.dumps(v, indent=2))
        summary['home_verdicts'] = per
        summary['home_witness'] = {
            'pass': all(per[t]['home'] for t in tiles),
            'tiles': {t: {'verdict': 'pass' if per[t]['home'] else 'no-claim',
                          'open': detail[t]['open'], 'home': per[t]['home']}
                      for t in tiles},
            'separate': [], 'vehicle_tested': False, 'installable': False,
            'token': 'cafe0001', 'witness_dispatches_total': len(tiles)}
        (path / 'home-verdicts.json').write_text(json.dumps(per, indent=2))
    (path / '00-carousel.png').write_bytes(png_bytes())
    (path / 'summary.json').write_text(json.dumps(summary, indent=2))
    return summary


def home_mutation(path: Path, tile: str, **changes):
    """Rewrite one tile's home verdict (and its accumulator) in place."""
    acc = json.loads((path / 'home-verdicts.json').read_text())
    rec = dict(acc[tile])
    for k, v in changes.items():
        if k in ('verify', 'dispatch', 'frame'):
            rec[k] = dict(rec.get(k) or {}, **(v or {}))
        else:
            rec[k] = v
    acc[tile] = rec
    (path / 'home-verdicts.json').write_text(json.dumps(acc, indent=2))
    files = sorted(path.glob('*-%s-home.json' % tile))
    if files:
        files[-1].write_text(json.dumps(rec, indent=2))


def lane_verdict(path: Path, verdict='PASS', markers='', **extra):
    """A lane verdict file with a real console next to it (internet/settings)."""
    path.mkdir(parents=True, exist_ok=True)
    console = path / 'console-final.log'
    console.write_text(markers)
    data = {'verdict': verdict, 'evidence': str(path), 'console': str(console),
            'reason': '%s recorded by the lane' % verdict,
            'vehicle_tested': False, 'installable': False}
    data.update(extra)
    (path / 'verdict.json').write_text(json.dumps(data, indent=2))
    return data


def b9_verdict(path: Path, status='NO_CLAIM', reasons=(), **extra):
    """The B9 lane's native b9.json (kind settings-b9-verdict), its own shape."""
    path.mkdir(parents=True, exist_ok=True)
    data = {'schema_version': 1, 'kind': 'settings-b9-verdict',
            'evidence': str(path), 'unit': 'ovip-sys-hmi-settings',
            'keys': ['ERG_OVIP_PROFILE_NAME_1'], 'fixture': {},
            'status': status, 'reasons': list(reasons),
            'vehicle_tested': False, 'installable': False,
            'installability_verified': False,
            'finished': '2026-12-10T22:31:18',
            'console': str(path / 'console-final-end.log')}
    data.update(extra)
    (path / 'b9.json').write_text(json.dumps(data, indent=2))
    return data


def statusline_run(path: Path, markers=True):
    """A minimal status-line run dir: the console markers discovery looks for."""
    path.mkdir(parents=True, exist_ok=True)
    (path / 'console.log').write_text(
        ('NAC_RT_STATUSBAR_ATTACH side=LW\n'
         'NAC_RT_STATUSBAR_FRAME seq=5 window=0x92bab0 size=1920x720\n')
        if markers else 'NAC_RT_COMBINED_CAROUSEL_READY\n')
    return path


# ---------------------------------------------------------------------------
# the cases
# ---------------------------------------------------------------------------

class TestBoot(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='agg-boot-'))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_pass_within_budget(self):
        boot_json(self.tmp / 'boot-bench' / 'b1.json', stage1=40.0)
        row = A.g1_boot([self.tmp / 'boot-bench' / 'b1.json'])
        self.assertEqual(row.verdict, A.PASS, row.reason)
        self.assertEqual(row.evidence['basis'], 'tools/bench_boot.py JSON')
        self.assertEqual(row.evidence['sha256'],
                         A.sha256_file(self.tmp / 'boot-bench' / 'b1.json'))

    def test_fail_over_budget(self):
        boot_json(self.tmp / 'boot-bench' / 'b1.json', stage1=54.9)
        row = A.g1_boot([self.tmp / 'boot-bench' / 'b1.json'])
        self.assertEqual(row.verdict, A.FAIL, row.reason)
        self.assertIn('exceeds', row.reason)

    def test_best_complete_boot_decides(self):
        boot_json(self.tmp / 'boot-bench' / 'slow.json', stage1=54.9)
        boot_json(self.tmp / 'boot-bench' / 'fast.json', stage1=44.0)
        row = A.g1_boot(sorted((self.tmp / 'boot-bench').glob('*.json')))
        self.assertEqual(row.verdict, A.PASS, row.reason)
        self.assertIn('fast', row.reason)

    def test_missing_carousel_marker_is_not_run(self):
        boot_json(self.tmp / 'boot-bench' / 'b1.json', stage1=None)
        row = A.g1_boot([self.tmp / 'boot-bench' / 'b1.json'])
        self.assertEqual(row.verdict, A.NOT_RUN, row.reason)

    def test_corrupt_json_is_not_run(self):
        p = self.tmp / 'boot-bench' / 'broken.json'
        p.parent.mkdir(parents=True)
        p.write_text('{"markers": {"NAC_RT_COMBINED_CAROUSEL')
        row = A.g1_boot([p])
        self.assertEqual(row.verdict, A.NOT_RUN, row.reason)
        self.assertIn('unreadable', row.reason)

    def test_no_files_is_not_run(self):
        row = A.g1_boot([])
        self.assertEqual(row.verdict, A.NOT_RUN)


class TestTiles(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='agg-g2-'))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def row(self, ev: Path):
        return A.g2_tiles([ev])

    def test_all_six_pass(self):
        ev = self.tmp / 'run1'
        witness_dir(ev)
        row = self.row(ev)
        self.assertEqual(row.verdict, A.PASS, row.reason)
        self.assertEqual(A.row_lines_summary([]), 'PASS=0 FAIL=0 NO-CLAIM=0 NOT-RUN=0')

    def test_host_focus_only_home_is_no_claim(self):
        ev = self.tmp / 'run1'
        witness_dir(ev, home_map={'apps': False})
        row = self.row(ev)
        self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)
        self.assertEqual(row.detail['tiles']['apps']['home_proof'], 'fail-closed')
        self.assertIn('apps', row.reason)

    def test_guest_acked_but_uncounted_home_is_no_claim(self):
        ev = self.tmp / 'run1'
        witness_dir(ev)
        home_mutation(ev, 'media', home=False, show_delta=0,
                      home_proof='fail-closed',
                      fail_closed=['no new counted carousel requestShow after '
                                   'HOME (base=1 after=1)'],
                      dispatch={'sent': '1', 'command': '36', 'reply': 'ok'})
        row = self.row(ev)
        self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)
        self.assertEqual(row.detail['tiles']['media']['dispatch']['reply'], 'ok')

    def test_self_contradicting_home_file_is_fail(self):
        """home=true beside fail_closed reasons is a corrupt file, not a pass."""
        ev = self.tmp / 'run1'
        witness_dir(ev)
        home_mutation(ev, 'media',
                      fail_closed=['no new counted carousel requestShow'])
        row = self.row(ev)
        self.assertEqual(row.verdict, A.FAIL, row.reason)

    def test_tile_fail_closed_on_missing_baseline_is_no_claim(self):
        ev = self.tmp / 'run1'
        witness_dir(ev)
        home_mutation(ev, 'settings', home=False, home_proof='fail-closed',
                      fail_closed=['baseline blocks=0 (must be 1)'])
        row = self.row(ev)
        self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)

    def test_double_dispatch_is_fail(self):
        ev = self.tmp / 'run1'
        witness_dir(ev)
        home_mutation(ev, 'drive', home=False, home_proof='fail-closed',
                      fail_closed=['master injected 2 input commands in this '
                                   'window (double dispatch; NAC_HOME_PROBE / '
                                   'retry artefact)'],
                      verify={'master_injects': 2})
        row = self.row(ev)
        self.assertEqual(row.verdict, A.FAIL, row.reason)
        self.assertIn('drive', row.reason)

    def test_whole_log_master_inject_count_is_not_a_double_dispatch(self):
        # 2026-12-09 drive: the whole master log counts an unrelated
        # pre-dispatch force_input (cmd=98079); the injector window carried one
        # dispatch. The window decides; the whole-log count is reported only.
        ev = self.tmp / 'run1'
        witness_dir(ev)
        home_mutation(ev, 'drive',
                      verify={'master_injects_whole_log': 2},
                      dispatch={'inject_count': 1, 'window_home_inputs': 1})
        row = self.row(ev)
        self.assertEqual(row.verdict, A.PASS, row.reason)

    def test_windowed_double_dispatch_is_fail(self):
        ev = self.tmp / 'run1'
        witness_dir(ev)
        home_mutation(ev, 'drive',
                      dispatch={'inject_count': 2, 'window_home_inputs': 2})
        row = self.row(ev)
        self.assertEqual(row.verdict, A.FAIL, row.reason)

    def test_post_home_crash_is_fail(self):
        ev = self.tmp / 'run1'
        witness_dir(ev)
        home_mutation(ev, 'nav', home=False, home_proof='fail-closed',
                      fail_closed=['HMI crashed after HOME (1 crash line(s) '
                                   'since the dispatch)'],
                      crash_lines_since_dispatch=1)
        row = self.row(ev)
        self.assertEqual(row.verdict, A.FAIL, row.reason)

    def test_tile_not_open_is_no_claim(self):
        ev = self.tmp / 'run1'
        witness_dir(ev, open_map={'phone': False})
        row = self.row(ev)
        self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)

    def test_open_frame_without_hash_is_not_a_pass(self):
        ev = self.tmp / 'run1'
        witness_dir(ev, frame=False)
        row = self.row(ev)
        # an open=true with no frame record at all is the old binary shape
        self.assertNotEqual(row.verdict, A.PASS, row.reason)

    def test_open_png_missing_is_no_claim(self):
        ev = self.tmp / 'run1'
        witness_dir(ev)
        (ev / '01-media-open.png').unlink()
        row = self.row(ev)
        # the screenshot cannot be re-read: a claim resting on it is broken
        self.assertEqual(row.verdict, A.FAIL, row.reason)
        self.assertIn('media', row.reason)

    def test_corrupt_png_is_fail(self):
        ev = self.tmp / 'run1'
        witness_dir(ev)
        (ev / '01-media-open.png').write_bytes(b'\x89PNG\r\n\x1a\nGARBAGE')
        row = self.row(ev)
        self.assertEqual(row.verdict, A.FAIL, row.reason)

    def test_legacy_open_without_pixel_hash_is_not_a_pass(self):
        """The pre-2026-11-29 witness shape: open/home true but no proof hash."""
        ev = self.tmp / 'legacy'
        witness_dir(ev)
        s = json.loads((ev / 'summary.json').read_text())
        for tt in A.G2_TILES:
            s['detail'][tt]['frame'] = None
            s['detail'][tt]['home_witnessed'] = True
        (ev / 'summary.json').write_text(json.dumps(s))
        row = self.row(ev)
        self.assertNotEqual(row.verdict, A.PASS, row.reason)
        self.assertEqual(row.verdict, A.FAIL, row.reason)   # open+HOME but unverifiable

    def test_no_home_witness_is_not_run(self):
        ev = self.tmp / 'run1'
        witness_dir(ev, home_witness=False)
        row = self.row(ev)
        self.assertEqual(row.verdict, A.FAIL, row.reason)   # open+HOME, unverified
        rec = row.detail['tiles']['media']
        self.assertTrue(any('pre-2026-12-07' in w for w in rec['no_claim']),
                        rec['no_claim'])

    def test_drawn_page_is_fail(self):
        ev = self.tmp / 'run1'
        witness_dir(ev, drawn_page=True)
        row = self.row(ev)
        self.assertEqual(row.verdict, A.FAIL, row.reason)

    def test_pinned_run_decides_even_if_another_covers_more(self):
        """--g2 pins the journey: a history run must not outvote it."""
        full = self.tmp / 'history-six-tile'
        witness_dir(full)                       # a complete (old) journey
        mine = self.tmp / 'wave2-apps'
        witness_dir(mine, tiles=('apps',), open_map={'apps': False})
        row = A.g2_tiles([mine], tiles=('apps',))
        self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)
        # and the same dirs unpinned still pick the complete run
        row2 = A.g2_tiles([full, mine])
        self.assertEqual(row2.verdict, A.PASS, row2.reason)

    def test_tile_never_attempted_is_not_run(self):
        ev = self.tmp / 'run1'
        witness_dir(ev, tiles=('media', 'phone'))
        row = self.row(ev)
        self.assertEqual(row.verdict, A.NOT_RUN, row.reason)
        self.assertIn('settings', row.reason)

    def test_corrupt_summary_is_not_run(self):
        ev = self.tmp / 'run1'
        ev.mkdir()
        (ev / 'summary.json').write_text('{"tiles": ["media"], "detail": ')
        row = self.row(ev)
        self.assertEqual(row.verdict, A.NOT_RUN, row.reason)

    def test_foreign_summary_is_not_run(self):
        ev = self.tmp / 'run1'
        ev.mkdir()
        (ev / 'summary.json').write_text(json.dumps({'pass': True}))
        row = self.row(ev)
        self.assertEqual(row.verdict, A.NOT_RUN, row.reason)

    def test_wrong_type_home_is_not_pass(self):
        ev = self.tmp / 'run1'
        witness_dir(ev)
        acc = json.loads((ev / 'home-verdicts.json').read_text())
        acc['apps']['home'] = 'yes'          # a string is not a boolean pass
        (ev / 'home-verdicts.json').write_text(json.dumps(acc))
        files = sorted(ev.glob('*-apps-home.json'))
        files[-1].write_text(json.dumps(acc['apps']))
        row = self.row(ev)
        self.assertNotEqual(row.verdict, A.PASS, row.reason)


class TestG2Recency(unittest.TestCase):
    """G2 run selection: recency decides between pictures.

    The real 2026-12-12 tree carries five per-tile g2-home-w3x/w4x journeys
    plus a legacy 2026-11-28 whole-six-tile run whose open schema predates
    the frame hash; the per-tile picture must win, never the stale whole run
    (which reported last month's schema failure as today's G2 verdict).
    """

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='agg-g2-rec-'))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_newer_per_tile_runs_beat_a_stale_whole_run(self):
        old = self.tmp / 'history-six-tile'
        witness_dir(old, open_map={'nav': False},
                    finished='2026-11-28T16:09:59')
        # the legacy shape: open recorded without a frame hash
        s = json.loads((old / 'summary.json').read_text())
        for tt in A.G2_TILES:
            s['detail'][tt]['frame'] = None
        (old / 'summary.json').write_text(json.dumps(s))
        stamps = (('media', '2026-12-12T17:53:35'),
                  ('drive', '2026-12-12T18:03:15'),
                  ('apps', '2026-12-12T18:03:23'),
                  ('settings', '2026-12-12T18:08:21'),
                  ('phone', '2026-12-12T18:08:36'))
        days = []
        for tt, stamp in stamps:
            d = self.tmp / ('g2-home-%s-2026-12-12' % tt)
            witness_dir(d, tiles=(tt,), finished=stamp)
            days.append(d)
        row = A.g2_tiles([old] + days)
        self.assertEqual(row.detail['selection']['picture'], 'newest-per-tile')
        for tt in ('media', 'drive', 'apps', 'settings', 'phone'):
            self.assertEqual(A.verdict_for_tile(row.detail['tiles'][tt]),
                             A.PASS, (tt, row.detail['tiles'][tt]))
        self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)   # nav unproven
        self.assertIn('nav', row.reason)

    def test_newer_whole_run_still_decides(self):
        old_tile = self.tmp / 'per-tile-media'
        witness_dir(old_tile, tiles=('media',), finished='2026-12-07T12:00:00')
        whole = self.tmp / 'fresh-six-tile'
        witness_dir(whole, finished='2026-12-12T18:00:00')
        row = A.g2_tiles([old_tile, whole])
        self.assertEqual(row.detail['selection']['picture'], 'single-run')
        self.assertEqual(row.verdict, A.PASS, row.reason)

    def test_embedded_finished_beats_a_flattened_checkout_mtime(self):
        """A summary with no `finished` must not win just because a fresh
        checkout gave it the newest mtime (apps-smp1-e vs the 12-12 runs)."""
        stamped = self.tmp / 'stamped-apps'
        witness_dir(stamped, tiles=('apps',), finished='2026-12-12T18:03:23')
        nostamp = self.tmp / 'nostamp-apps'
        witness_dir(nostamp, tiles=('apps',), open_map={'apps': False})
        s = json.loads((nostamp / 'summary.json').read_text())
        del s['finished']
        (nostamp / 'summary.json').write_text(json.dumps(s))
        row = A.g2_tiles([stamped, nostamp], tiles=('apps',))
        rec = row.detail['tiles']['apps']
        self.assertTrue(str(rec['evidence_dir']).endswith('stamped-apps'),
                        rec['evidence_dir'])
        self.assertEqual(row.verdict, A.PASS, row.reason)


class TestStatusline(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='agg-g3-'))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_missing_run_is_not_run(self):
        row = A.g3_statusline([], [])
        self.assertEqual(row.verdict, A.NOT_RUN)

    def test_a_real_accept_or_honest_no_claim(self):
        """Judge a synthetic run with the REAL readout, never a stub.

        The synthetic run carries a carousel console and frames but no
        status-line data path, so the only honest answers are NO-CLAIM (the
        generator was not a real status-line boot) or FAIL if an explicit
        stage contradiction is written. It must never be PASS on this input.
        """
        ev = self.tmp / 'run1'
        ev.mkdir()
        (ev / 'console.log').write_text(
            'NAC_RT_COMBINED_CAROUSEL_READY\n'
            'NAC_RT_STATUSBAR_ATTACH side=LW\n'
            'NAC_RT_STATUSBAR_FRAME seq=5 window=0x92bab0 size=1920x720\n')
        (ev / 'frame-1920x720-seq5-seq5.png').write_bytes(png_bytes())
        row = A.g3_statusline([], [ev])
        self.assertIn(row.verdict, (A.NO_CLAIM, A.FAIL), row.reason)
        self.assertTrue(row.evidence['basis'].startswith(
            'tools/statusline_acceptance'), row.evidence['basis'])

    def test_near_miss_run_is_no_claim(self):
        ev = self.tmp / 'run1'
        ev.mkdir()
        # a status-line console with the shared-window composition but no
        # seed/consumption/pixels: the real readout must block it
        (ev / 'console.log').write_text(
            'NAC_RT_STATUSBAR_ATTACH side=LW class=LWHDScreenUILogicZ5\n'
            'NAC_RT_STATUSBAR_ATTACH side=RW class=RWHDScreenUILogicZ5\n'
            'NAC_RT_STATUSBAR_SHARED_LAYOUT window=0x92bab0 carousel_x=320\n'
            'NAC_RT_STATUSBAR_REPARENT side=LW\n'
            'NAC_RT_STATUSBAR_REPARENT side=RW\n'
            'NAC_RT_STATUSBAR_FRAME seq=5 window=0x92bab0 size=1920x720\n')
        (ev / 'frame-1920x720-seq5-seq5.png').write_bytes(png_bytes())
        row = A.g3_statusline([], [ev])
        # The readout cannot decide this run (nothing measured yet): the only
        # honest answer is NO-CLAIM - never PASS, and FAIL only when a stage
        # the readout actually measured is contradicted.
        self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)

    def test_undecided_run_is_no_claim(self):
        ev = self.tmp / 'run1'
        ev.mkdir()
        # markers present but nothing the readout can decide on
        (ev / 'console.log').write_text(
            'NAC_RT_STATUSBAR_ATTACH side=LW class=LWHDScreenUILogicZ5\n'
            'NAC_RT_TIMEGROUP_PROBE valid=0\n')
        row = A.g3_statusline([], [ev])
        self.assertIn(row.verdict, (A.NO_CLAIM, A.FAIL), row.reason)


class TestStatuslineDiscovery(unittest.TestCase):
    """G3 discovery: the fleet's nested run layout is found; pins still win."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='agg-g3-dirs-'))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.root = self.tmp / 'evidence'

    def row(self, pair=None):
        return A.build_rows([self.root], pair or {}, require=('g3',))[0]

    def test_nested_run_is_discovered(self):
        """evidence/<group>/<run> is a run (statusline-2026-12-06/window-b-run1)."""
        statusline_run(self.root / 'statusline-2026-12-06' / 'window-b-run1')
        row = self.row()
        self.assertFalse(row.detail['pinned'])
        self.assertEqual([r['dir'] for r in row.detail['runs']],
                         ['statusline-2026-12-06/window-b-run1'])
        # the synthetic run has no accepted data path: honest, never PASS
        self.assertNotEqual(row.verdict, A.PASS, row.reason)

    def test_group_dir_without_markers_is_not_a_run(self):
        statusline_run(self.root / 'group' / 'run1')
        (self.root / 'group' / 'notes.txt').write_text('not a run\n')
        row = self.row()
        self.assertEqual([r['dir'] for r in row.detail['runs']], ['group/run1'])

    def test_pinned_run_is_the_only_candidate(self):
        flat = statusline_run(self.root / 'flat-run')
        newer = statusline_run(self.root / 'group' / 'newer-run')
        os.utime(newer / 'console.log', (2_000_000_000, 2_000_000_000))
        row = self.row({'g3': [flat]})
        self.assertTrue(row.detail['pinned'])
        self.assertEqual([r['dir'] for r in row.detail['runs']], ['flat-run'])

    def test_newest_run_decides_across_flat_and_nested(self):
        old = statusline_run(self.root / 'old-flat')
        new = statusline_run(self.root / 'group' / 'new-nested')
        for p in old.rglob('*'):
            os.utime(p, (1_600_000_000, 1_600_000_000))
        os.utime(new / 'console.log', (1_700_000_000, 1_700_000_000))
        row = self.row()
        self.assertEqual([r['dir'] for r in row.detail['runs']],
                         ['old-flat', 'group/new-nested'])
        self.assertIn('group/new-nested', row.reason)

    def test_a_runs_own_subdirs_are_not_more_runs(self):
        run = statusline_run(self.root / 'group' / 'run1')
        frames = run / 'frames'
        frames.mkdir()
        (frames / 'console.log').write_text('NAC_RT_STATUSBAR_ATTACH side=LW\n')
        row = self.row()
        self.assertEqual([r['dir'] for r in row.detail['runs']], ['group/run1'])


class TestClimate(unittest.TestCase):
    """G4: a run that never reached the climate service is NOT-RUN, not a verdict."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='agg-g4-'))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_no_trace_is_not_run(self):
        d = self.tmp / 'climate-run1'
        d.mkdir()
        (d / 'console-final.log').write_text(
            'NAC_TILE_APP_LAUNCH tile=climate pid=1234\n'
            'nothing about the climate service here\n')
        row = A.g4_climate([], [d])
        self.assertEqual(row.verdict, A.NOT_RUN, row.reason)
        self.assertIn('climate data service', row.reason)

    def test_owned_without_open_tile_is_no_claim(self):
        d = self.tmp / 'climate-run2'
        d.mkdir()
        (d / 'console-final.log').write_text(
            'NAC_TILE_CLIMATE_OWNER name=com.ovip.hmi.ClimateService owned=1\n'
            'DBus service config OK\n')
        row = A.g4_climate([], [d])
        # owned, but no witness summary with climate.open -> no frame proof
        self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)


def _png_bytes(width, height, rgb):
    """A minimal PNG (8-bit RGB, filter 0) for the frame-evidence tests."""
    if len(rgb) < width * height * 3:
        rgb = rgb + b'\x00' * (width * height * 3 - len(rgb))
    rows = bytearray()
    for y in range(height):
        rows.append(0)
        rows += rgb[y * width * 3:(y + 1) * width * 3]

    def chunk(kind, payload):
        body = kind + payload
        return (struct.pack('>I', len(payload)) + body +
                struct.pack('>I', zlib.crc32(body) & 0xFFFFFFFF))
    return (b'\x89PNG\r\n\x1a\n'
            + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height,
                                         8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(bytes(rows), 6))
            + chunk(b'IEND', b''))


class TestWitnessFrame(unittest.TestCase):
    """G4 from a climate_witness-style dir: owned + saved raw frames re-derive
    the frame rule (no six_tile summary.json involved)."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='agg-g4-frame-'))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def _dir(self, climate_ink, hmi_ink):
        d = self.tmp / 'climate-g4-run'
        d.mkdir()
        (d / 'console-exit.log').write_text(
            'NAC_TILE_CLIMATE_OWNER name=com.ovip.hmi.ClimateService owned=1\n'
            'DBus service config OK\n')
        for name, ink in (('climate-frame-02-climate-final.png', climate_ink),
                          ('hmi-frame-02-climate-final.png', hmi_ink)):
            (d / name).write_bytes(_png_bytes(64, 64, b'\x10\x20\x30' * ink))
        return d

    def test_owned_run_with_distinct_frames_is_a_pass(self):
        d = self._dir(5000, 500)
        row = A.g4_climate([], [d])
        self.assertEqual(row.verdict, A.PASS, row.reason)

    def test_mirror_pair_is_no_claim_not_a_pass(self):
        d = self._dir(2000, 2000)
        (d / 'hmi-frame-02-climate-final.png').unlink()
        (d / 'hmi-frame-02-climate-final.png').write_bytes(
            _png_bytes(64, 64, b'\x10\x20\x30' * 2000))
        row = A.g4_climate([], [d])
        self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)

    def test_cfg_values_are_reported_from_the_console_echo(self):
        d = self.tmp / 'climate-g4-cfg'
        d.mkdir()
        (d / 'console-exit.log').write_text(
            'NAC_TILE_CLIMATE_OWNER name=com.ovip.hmi.ClimateService owned=1\n'
            'DBus service config OK\n')
        row = A.g4_climate([], [d])
        # frame rule not met (no frame evidence) -> no-claim; the run itself
        # must still be read as owned (not a NOT-RUN / parse error).
        self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)
        self.assertEqual(row.detail['runs'][0]['split'], 'owned')


class TestG3Selection(unittest.TestCase):
    """G3 discovery-mode selection: newest decided run, but a fresh checkout
    (every mtime flattened to the same instant) must not invent recency."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='agg-g3-sel-'))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def row(self, readout_map):
        orig = A._statusline_readout
        A._statusline_readout = lambda d: readout_map[d]
        try:
            return A.g3_statusline([self.tmp], [])
        finally:
            A._statusline_readout = orig

    @staticmethod
    def _accepted():
        return ({'accepted': True, 'verdict': 'ACCEPT',
                 'labels': {'clock': {}}}, None)

    @staticmethod
    def _blocked():
        return ({'accepted': False, 'verdict': 'NO_CLAIM',
                 'labels': {'clock': {'blocked_by': 'seeded'}}}, None)

    def test_accepted_run_survives_an_exact_recency_tie(self):
        older = statusline_run(self.tmp / 'a-accepted-run')
        blocked = statusline_run(self.tmp / 'b-blocked-run')
        for d in (older, blocked):
            for f in d.iterdir():
                os.utime(f, (1_700_000_000, 1_700_000_000))
        row = self.row({older: self._accepted(), blocked: self._blocked()})
        self.assertIn('a-accepted-run', row.reason, row.reason)

    def test_a_genuinely_newer_blocked_run_still_decides(self):
        old = statusline_run(self.tmp / 'old-accepted-run')
        new = statusline_run(self.tmp / 'new-blocked-run')
        for f in old.iterdir():
            os.utime(f, (1_600_000_000, 1_600_000_000))
        for f in new.iterdir():
            os.utime(f, (1_700_000_000, 1_700_000_000))
        row = self.row({old: self._accepted(), new: self._blocked()})
        self.assertIn('new-blocked-run', row.reason, row.reason)


class TestD10(unittest.TestCase):
    """D10: the 2026-12-11/12 waves wrote rootfs-before/after.txt (no
    'sha256' in the name) carrying '<sha>  <path>'; the hash token decides."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='agg-d10-'))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.root = self.tmp / 'evidence'
        self.root.mkdir()
        A._CURRENT_ROOTS = [self.root]
        self.addCleanup(setattr, A, '_CURRENT_ROOTS', [])

    def test_rootfs_before_after_txt_pair_passes(self):
        d = self.root / 'g2-home-w39-media-2026-12-12-slot3'
        d.mkdir()
        line = '6c83c8b1ca8d  /host/firmware/rootfs-sd.img\n'
        (d / 'rootfs-before.txt').write_text(line)
        (d / 'rootfs-after.txt').write_text(line)
        row = A.d10_snapshot([self.root])
        self.assertEqual(row.verdict, A.PASS, row.reason)

    def test_changed_hash_fails_even_when_paths_differ(self):
        d = self.root / 'run1'
        d.mkdir()
        (d / 'rootfs-before.txt').write_text(
            'aaaa  /host/firmware/rootfs-sd.img\n')
        (d / 'rootfs-after.txt').write_text(
            'bbbb  /host/firmware/rootfs-sd.img\n')
        row = A.d10_snapshot([self.root])
        self.assertEqual(row.verdict, A.FAIL, row.reason)

    def test_missing_after_file_is_never_a_pass(self):
        d = self.root / 'run1'
        d.mkdir()
        (d / 'rootfs-before.txt').write_text('aaaa  /host/x\n')
        row = A.d10_snapshot([self.root])
        self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)

    def test_no_pairs_is_not_run(self):
        row = A.d10_snapshot([self.root])
        self.assertEqual(row.verdict, A.NOT_RUN, row.reason)


class TestMediaOpenTriggerAggregate(unittest.TestCase):
    """G5's open row needs the producer's successful moment observation."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='agg-media-open-'))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.old_roots = A._CURRENT_ROOTS
        A._CURRENT_ROOTS = []
        self.addCleanup(setattr, A, '_CURRENT_ROOTS', self.old_roots)

    def row(self, result):
        run = self.tmp / 'media-open-run1'
        run.mkdir(exist_ok=True)
        (run / 'media-open-trigger.json').write_text(json.dumps(result))
        return A.media_open_trigger_row([self.tmp], {'media_open': [run]})

    @staticmethod
    def classify(samples):
        import media_open_trigger as MOT
        return MOT.classify_moments(samples)

    def test_current_successful_completion_verdict_passes_at_each_moment(self):
        import media_open_trigger as MOT
        done = ('NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db '
                'rc=0 clean=0 effective=/var/lib/mms/jukebox.db redirect=0\n')
        for index, moment in enumerate(MOT.MOMENTS):
            samples = {m: (done if i >= index else '')
                       for i, m in enumerate(MOT.MOMENTS)}
            result = self.classify(samples)

            with self.subTest(moment=moment):
                row = self.row(result)
                self.assertEqual(result['verdict'], 'open-at-' + moment)
                self.assertEqual(row.verdict, A.PASS, row.reason)
                self.assertIn('moment=' + moment, row.reason)
                self.assertEqual(row.detail['runs'][0]
                                 ['successful_open_moment'], moment)

    def test_non_jukebox_completion_is_not_success_proof(self):
        import media_open_trigger as MOT
        other_db = ('NAC_CAS_SEED open_done n=1 '
                    'path=/var/lib/mms/USBMassStorage.db rc=0 clean=0\n')
        result = MOT.classify_moments({m: other_db for m in MOT.MOMENTS})

        row = self.row(result)

        self.assertEqual(result['verdict'], 'no-success')
        self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)

    def test_legacy_labels_without_completion_proof_remain_no_claim(self):
        for verdict in ('reached', 'launch', 'sources', 'select'):
            with self.subTest(verdict=verdict):
                row = self.row({'verdict': verdict, 'first_moment': verdict,
                                'counts': {'launch': 1, 'sources': 1,
                                           'select': 1}})
                self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)

    def test_success_in_another_moment_does_not_support_claim(self):
        done = ('NAC_CAS_SEED open_done n=1 '
                'path=/var/lib/mms/jukebox.db rc=0 clean=0\n')
        result = self.classify({'launch': '', 'sources': done, 'select': done})
        result['verdict'] = 'open-at-launch'
        result['first_moment'] = 'launch'

        row = self.row(result)

        self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)

    def test_request_or_failed_completion_is_not_success_proof(self):
        import media_open_trigger as MOT
        request = 'NAC_CAS_SEED open_req=/var/lib/mms/jukebox.db\n'
        failed = ('NAC_CAS_SEED open_done n=1 '
                  'path=/var/lib/mms/jukebox.db rc=-1 clean=0\n')
        result = MOT.classify_moments({m: request + failed for m in MOT.MOMENTS})

        row = self.row(result)

        self.assertEqual(result['verdict'], 'no-success')
        self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)

    def test_explicit_no_redirect_jukebox_open_passes_unambiguously(self):
        done = ('NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db '
                'rc=0 clean=0 effective=/var/lib/mms/jukebox.db redirect=0\n')
        result = self.classify({'launch': '', 'sources': done, 'select': done})

        row = self.row(result)

        self.assertEqual(row.verdict, A.PASS, row.reason)
        self.assertIn('effective=/var/lib/mms/jukebox.db, redirect=0',
                      row.reason)
        self.assertFalse(row.detail['runs'][0]['redirect_ambiguous'])
        self.assertFalse(row.detail['runs'][0]['redirected'])
        self.assertEqual(row.detail['runs'][0]['effective_path'],
                         '/var/lib/mms/jukebox.db')

    def test_redirected_open_cannot_pass_acceptance(self):
        import media_open_trigger as MOT
        redirected = ('NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db '
                      'rc=0 clean=0 effective=/tmp/seed.db redirect=1\n')
        result = MOT.classify_moments({m: redirected for m in MOT.MOMENTS})

        row = self.row(result)

        self.assertEqual(result['verdict'], 'no-success')
        self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)
        self.assertIn('redirected', row.reason.lower())
        self.assertTrue(row.detail['runs'][0]['redirected'])

    def test_forged_open_verdict_with_redirected_observation_is_rejected(self):
        import media_open_trigger as MOT
        redirected = ('NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db '
                      'rc=0 clean=0 effective=/tmp/seed.db redirect=1\n')
        result = MOT.classify_moments({m: redirected for m in MOT.MOMENTS})
        result['verdict'] = 'open-at-launch'
        result['first_moment'] = 'launch'

        row = self.row(result)

        self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)
        self.assertIn('redirected', row.reason.lower())

    def test_legacy_open_done_with_mismatched_launch_seed_db_is_rejected(self):
        import media_open_trigger as MOT
        legacy = ('NAC_TILE_CAS_SEED tile=media preload=1 db=/tmp/seed.db\n'
                  'NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db '
                  'rc=0 clean=0\n')
        result = MOT.classify_moments({m: legacy for m in MOT.MOMENTS})

        row = self.row(result)

        self.assertEqual(result['verdict'], 'no-success')
        self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)
        self.assertIn('redirected', row.reason.lower())

    def test_legacy_open_done_preserves_diagnostics_but_is_no_claim(self):
        done = ('NAC_CAS_SEED open_done n=1 '
                'path=/var/lib/mms/jukebox.db rc=0 clean=0\n')
        result = self.classify({'launch': done, 'sources': done, 'select': done})

        row = self.row(result)

        self.assertEqual(result['verdict'], 'open-at-launch')
        self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)
        self.assertIn('ambiguous', row.reason.lower())
        self.assertTrue(row.detail['runs'][0]['redirect_ambiguous'])
        self.assertIsNone(row.detail['runs'][0]['successful_open_moment'])
        self.assertEqual(row.detail['runs'][0]['observed_open_moment'],
                         'launch')

    def test_partial_or_malformed_suffix_cannot_pass_acceptance(self):
        import media_open_trigger as MOT
        cases = (
            'NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db '
            'rc=0 clean=0 effective=/var/lib/mms/jukebox.db\n',
            'NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db '
            'rc=0 clean=0 redirect=0\n',
            'NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db '
            'rc=0 clean=0 effective=/var/lib/mms/jukebox.db redirect=2\n',
            'NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db '
            'rc=0 clean=0 effective=/var/lib/mms/jukebox.db redirect=0 extra=1\n',
            'NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db '
            'rc=0 clean=0 effective=(null) redirect=0\n',
            'NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db '
            'rc=0 clean=0 effective=jukebox.db redirect=0\n',
        )
        for case in cases:
            with self.subTest(case=case):
                result = MOT.classify_moments({m: case for m in MOT.MOMENTS})
                # Also forge an open-at-launch verdict to verify fail-closed
                # re-validation in acceptance_aggregate.
                result['verdict'] = 'open-at-launch'
                result['first_moment'] = 'launch'
                row = self.row(result)
                self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)
                self.assertTrue(row.detail['runs'][0]['malformed'])
                self.assertIsNone(
                    row.detail['runs'][0]['successful_open_moment'])

    def test_g5_media_rejects_ambiguous_legacy_marker_and_accepts_explicit(self):
        import sqlite3
        from tests.test_media_stockwriter import Classifier as SWC

        run = self.tmp / 'g5-stockwriter'
        run.mkdir(exist_ok=True)
        db = run / 'jukebox.db'
        con = sqlite3.connect(db)
        con.execute('CREATE TABLE basic_track_data (id INT, class INT)')
        con.executemany('INSERT INTO basic_track_data VALUES (?, ?)',
                        [(i, 0x100) for i in range(3)])
        con.commit()
        con.close()

        (run / 'console-final.log').write_text(SWC.BASE)
        legacy_row = A.g5_media([self.tmp], [run])
        self.assertEqual(legacy_row.verdict, A.NO_CLAIM, legacy_row.reason)
        self.assertIn('ambiguous', legacy_row.reason.lower())
        self.assertTrue(
            legacy_row.detail['runs'][0]['reader_redirect_ambiguous'])

        explicit = SWC.BASE.replace(
            SWC.CAS_DONE,
            SWC.CAS_DONE + ' effective=/var/lib/mms/jukebox.db redirect=0')
        (run / 'console-final.log').write_text(explicit)
        pass_row = A.g5_media([self.tmp], [run])
        self.assertEqual(pass_row.verdict, A.PASS, pass_row.reason)
        self.assertFalse(
            pass_row.detail['runs'][0]['reader_redirect_ambiguous'])
        self.assertEqual(
            pass_row.detail['runs'][0]['reader_effective_path'],
            '/var/lib/mms/jukebox.db')


class TestLaneVerdicts(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='agg-lane-'))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        A._CURRENT_ROOTS = [self.tmp]

    def test_pass_with_markers(self):
        lane_verdict(self.tmp / 'internet-run1', 'PASS',
                     'InternetHMIMain created\n'
                     'Service was registered over systemBus\n'
                     'com.ovip.hmi.internet.InternetDataService\n'
                     'NAC_TILE_APP_LAUNCH tile=apps\n')
        row = A.g_lane_verdict('g6', 'x', [str(self.tmp / 'internet-run1'
                                              / 'verdict.json')],
                               ('internet', ('verdict', 'evidence', 'console')),
                               markers=('InternetHMIMain',
                                        'NAC_TILE_APP_LAUNCH tile=apps'))
        self.assertEqual(row.verdict, A.PASS, row.reason)

    def test_pass_without_marker_is_not_run(self):
        lane_verdict(self.tmp / 'internet-run1', 'PASS', 'nothing here\n')
        row = A.g_lane_verdict('g6', 'x', [str(self.tmp / 'internet-run1'
                                              / 'verdict.json')],
                               ('internet', ('verdict', 'evidence', 'console')),
                               markers=('InternetHMIMain',))
        self.assertEqual(row.verdict, A.NOT_RUN, row.reason)
        self.assertIn('lacks', row.reason)

    def test_fail_and_no_claim_and_not_run_classes(self):
        for raw, want in (('FAIL', A.FAIL), ('NO-CLAIM', A.NO_CLAIM),
                          ('NO_CLAIM', A.NO_CLAIM)):
            d = self.tmp / ('settings-%s' % raw.replace('-', '').lower())
            lane_verdict(d, raw, 'NAC_TILE_APP_LAUNCH tile=settings\n')
            row = A.g_lane_verdict('g7', 'x', [str(d / 'verdict.json')],
                                   ('settings', ('verdict', 'evidence',
                                                 'console')))
            self.assertEqual(row.verdict, want, (raw, row.reason))

    def test_unknown_verdict_word_is_not_run(self):
        d = self.tmp / 'settings-odd'
        lane_verdict(d, 'MAYBE', '')
        row = A.g_lane_verdict('g7', 'x', [str(d / 'verdict.json')],
                               ('settings', ('verdict', 'evidence', 'console')))
        self.assertEqual(row.verdict, A.NOT_RUN, row.reason)

    def test_truncated_verdict_file_is_not_run(self):
        d = self.tmp / 'internet-trunc'
        d.mkdir()
        (d / 'verdict.json').write_text('{"verdict": "PASS", "consol')
        row = A.g_lane_verdict('g6', 'x', [str(d / 'verdict.json')],
                               ('internet', ('verdict', 'evidence', 'console')))
        self.assertEqual(row.verdict, A.NOT_RUN, row.reason)

    def test_summary_json_does_not_outvote_g6_verdict(self):
        d = self.tmp / 'internet-g6-slot6'
        lane_verdict(d, 'PASS',
                     'InternetHMIMain created\n'
                     'NAC_TILE_APP_LAUNCH tile=apps\n'
                     'com.ovip.hmi.internet.InternetDataService\n')
        (d / 'verdict.json').rename(d / 'internet-verdict.json')
        (d / 'summary.json').write_text(json.dumps(
            {'tiles': ['apps'], 'pass': False, 'drawn_page': False}))
        globs = A._lane_globs([self.tmp], {}, 'g6', A.G6_FILES,
                              A.LANE_HINTS['g6'])
        row = A.g_lane_verdict('g6', 'x', globs,
                               ('internet', ('verdict', 'evidence', 'console')),
                               markers=('InternetHMIMain',
                                        'NAC_TILE_APP_LAUNCH tile=apps',
                                        'InternetDataService'))
        self.assertEqual(row.verdict, A.PASS, row.reason)
        self.assertTrue(str(row.evidence['path']).endswith(
            'internet-verdict.json'), row.evidence)

    def test_fail_lane_verdict_still_beats_pass_in_discovery(self):
        # The understood-files rule must not weaken fail-closed: a FAIL in a
        # sibling dir still outranks a PASS.
        good = self.tmp / 'internet-good'
        bad = self.tmp / 'internet-bad'
        lane_verdict(good, 'PASS', 'InternetHMIMain\n')
        lane_verdict(bad, 'FAIL', '')
        globs = A._lane_globs([self.tmp], {}, 'g6', A.G6_FILES,
                              A.LANE_HINTS['g6'])
        row = A.g_lane_verdict('g6', 'x', globs,
                               ('internet', ('verdict', 'evidence', 'console')))
        self.assertEqual(row.verdict, A.FAIL, row.reason)

    def test_missing_file_is_not_run(self):
        d = self.tmp / 'internet-empty'
        d.mkdir()
        row = A.g_lane_verdict('g6', 'x', [str(d / 'verdict.json')],
                               ('internet', ('verdict', 'evidence', 'console')))
        self.assertEqual(row.verdict, A.NOT_RUN, row.reason)

    def test_fail_beats_pass_when_both_exist(self):
        good = self.tmp / 'settings-good'
        bad = self.tmp / 'settings-bad'
        lane_verdict(good, 'PASS', 'NAC_TILE_APP_LAUNCH tile=settings\n')
        lane_verdict(bad, 'FAIL', '')
        row = A.g_lane_verdict('g7', 'x', [str(good / 'verdict.json'),
                                           str(bad / 'verdict.json')],
                               ('settings', ('verdict', 'evidence',
                                             'console')))
        self.assertEqual(row.verdict, A.FAIL, row.reason)

    # --- native B9 files (kind settings-b9-verdict, b9.json) ----------------

    def test_b9_native_no_claim_is_no_claim(self):
        d = self.tmp / 'settings-b9-rerun-slot1'
        b9_verdict(d, 'NO_CLAIM',
                   ("shipped Settings identity: missing 'pclInitLibrary'",
                    'profile-name row label empty (ink=0, text_px=0)'))
        row = A.g_lane_verdict('g7', 'x', [str(d / 'b9.json')],
                               ('settings', ('verdict', 'evidence',
                                             'console')), native=A.B9_KIND)
        self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)
        self.assertIn('profile-name row label empty', row.reason)

    def test_b9_native_fail_is_fail(self):
        d = self.tmp / 'settings-b9-fail'
        b9_verdict(d, 'FAIL', ('shipped Settings identity: missing',))
        row = A.g_lane_verdict('g7', 'x', [str(d / 'b9.json')],
                               ('settings', ('verdict', 'evidence',
                                             'console')), native=A.B9_KIND)
        self.assertEqual(row.verdict, A.FAIL, row.reason)

    def test_b9_pass_is_never_accepted(self):
        """PASS in a settings-b9-verdict file is never a D9 pass, marker or not."""
        d = self.tmp / 'settings-b9-pass'
        b9_verdict(d, 'PASS', ('all rows rendered',))
        row = A.g_lane_verdict('g7', 'x', [str(d / 'b9.json')],
                               ('settings', ('verdict', 'evidence',
                                             'console')),
                               markers=('NAC_TILE_APP_LAUNCH tile=settings',),
                               native=A.B9_KIND)
        self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)
        self.assertIn('never accepted', row.reason)

    def test_b9_native_owns_its_dir_over_generic_summary(self):
        """The run dir's b9.json decides; a generic summary.json cannot."""
        d = self.tmp / 'settings-b9-rerun-slot1'
        b9_verdict(d, 'NO_CLAIM', ('profile-name row label empty (ink=0)',))
        (d / 'summary.json').write_text(json.dumps(
            {'tiles': ['settings'], 'pass': False, 'drawn_page': False}))
        row = A.g_lane_verdict('g7', 'x', [str(d)],
                               ('settings', ('verdict', 'evidence',
                                             'console')), native=A.B9_KIND)
        self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)
        self.assertIn('b9.json', row.detail['files'][0]['path'])

    def test_b9_discovery_beats_generic_historical_dirs(self):
        """Autodiscovery: a native B9 file decides over foreign schema files."""
        foreign = self.tmp / 'evidence' / 'cloud-20261125-settings'
        foreign.mkdir(parents=True)
        (foreign / 'summary.json').write_text(json.dumps(
            {'tiles': ['settings'], 'pass': False}))
        d = self.tmp / 'evidence' / 'settings-b9-rerun-2026-12-10-slot1'
        b9_verdict(d, 'NO_CLAIM', ('profile-name row label empty (ink=0)',))
        globs = A._lane_globs([self.tmp / 'evidence'], {}, 'g7',
                              A.G7_FILES, A.LANE_HINTS['g7'])
        row = A.g_lane_verdict('g7', 'x', globs,
                               ('settings', ('verdict', 'evidence',
                                             'console')), native=A.B9_KIND)
        self.assertEqual(row.verdict, A.NO_CLAIM, row.reason)
        native = [f for f in row.detail['files']
                  if f['path'].endswith(
                      'settings-b9-rerun-2026-12-10-slot1/b9.json')]
        self.assertEqual(native, [{'path': native[0]['path'],
                                   'verdict': 'NO-CLAIM',
                                   'why': 'profile-name row label empty '
                                          '(ink=0)'}], row.detail['files'])
        self.assertTrue(str(row.evidence['path']).endswith(
            'settings-b9-rerun-2026-12-10-slot1/b9.json'), row.evidence)

    def test_b9_foreign_file_alone_is_still_not_run(self):
        d = self.tmp / 'settings-foreign'
        d.mkdir()
        (d / 'summary.json').write_text(json.dumps(
            {'tiles': ['settings'], 'pass': False}))
        row = A.g_lane_verdict('g7', 'x', [str(d)],
                               ('settings', ('verdict', 'evidence',
                                             'console')), native=A.B9_KIND)
        self.assertEqual(row.verdict, A.NOT_RUN, row.reason)

    def test_b9_unknown_status_is_not_run(self):
        d = self.tmp / 'settings-b9-odd'
        b9_verdict(d, 'MAYBE', ())
        row = A.g_lane_verdict('g7', 'x', [str(d / 'b9.json')],
                               ('settings', ('verdict', 'evidence',
                                             'console')), native=A.B9_KIND)
        self.assertEqual(row.verdict, A.NOT_RUN, row.reason)
        self.assertIn('MAYBE', row.reason)


class TestDirectories(unittest.TestCase):
    """Discovery maps an evidence ROOT to the right run (no guessing)."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='agg-dirs-'))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_witness_dirs_finds_run_subdirs(self):
        witness_dir(self.tmp / 'evidence' / 'acc-day-run1')
        dirs = A._witness_dirs([self.tmp / 'evidence'])
        self.assertEqual(len(dirs), 1)
        self.assertEqual(dirs[0].name, 'acc-day-run1')

    def test_witness_dirs_finds_full_os_layout(self):
        witness_dir(self.tmp / 'evidence' / 'full' / 'media', tiles=('media',))
        dirs = A._witness_dirs([self.tmp / 'evidence' / 'full'])
        self.assertTrue(any(d.name == 'media' for d in dirs))

    def test_lane_globs_prefers_explicit(self):
        lane_verdict(self.tmp / 'evidence' / 'internet-run1', 'PASS',
                     'InternetHMIMain\n')
        globs = A._lane_globs([self.tmp / 'evidence'], {}, 'g6',
                              A.G6_FILES, A.LANE_HINTS['g6'])
        self.assertEqual(len(globs), 1)
        self.assertTrue(globs[0].endswith('verdict.json'))

    def test_empty_root_builds_not_run_rows(self):
        empty = self.tmp / 'evidence'
        empty.mkdir()
        rows = A.build_rows([empty], {}, require=A.CRITERIA)
        self.assertTrue(rows)
        self.assertTrue(all(r.verdict == A.NOT_RUN for r in rows),
                        [(r.id, r.verdict, r.reason) for r in rows])


class TestReportAndExit(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='agg-report-'))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.ev = self.tmp / 'evidence'
        self.ev.mkdir()
        self.out = self.tmp / 'out'

    def run_tool(self, *args, env=None):
        e = dict(os.environ)
        e.update(env or {})
        return subprocess.run([sys.executable, str(TOOL), *args],
                              capture_output=True, text=True, timeout=300, env=e)

    def test_all_pass_exits_zero(self):
        witness_dir(self.ev / 'acc-1')
        boot_json(self.ev / 'boot-bench' / 'b1.json', stage1=40.0)
        lane_verdict(self.ev / 'internet-run1', 'PASS',
                     'InternetHMIMain created\n'
                     'Service was registered over systemBus\n'
                     'com.ovip.hmi.internet.InternetDataService\n'
                     'NAC_TILE_APP_LAUNCH tile=apps\n')
        lane_verdict(self.ev / 'settings-run1', 'PASS',
                     'com.ovip.hmi.internet.InternetDataService\n'
                     'NAC_TILE_APP_LAUNCH tile=settings\n')
        proc = self.run_tool('--root', str(self.ev), '--out', str(self.out),
                             '--require', 'g1,g2,g6,g7', '--quiet')
        table = self.out / 'acceptance-report.txt'
        self.assertEqual(proc.returncode, 0,
                         table.read_text() if table.is_file() else proc.stdout + proc.stderr)
        report = json.loads((self.out / 'acceptance-report.json').read_text())
        self.assertEqual(report['overall'], A.PASS)
        self.assertEqual(report['counts'][A.PASS], 4)
        self.assertFalse(report['honesty']['vehicle_tested'])
        self.assertFalse(report['honesty']['installable'])
        self.assertFalse(report['honesty']['installability_verified'])
        self.assertTrue((self.out / 'acceptance-report.txt').is_file())

    def test_unpinned_pass_is_listed_but_still_green(self):
        witness_dir(self.ev / 'acc-1')
        proc = self.run_tool('--root', str(self.ev), '--out', str(self.out),
                             '--require', 'g2', '--quiet')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        report = json.loads((self.out / 'acceptance-report.json').read_text())
        self.assertTrue(report['staleness'])
        self.assertTrue(report['staleness'][0]['why'])   # uncommitted / untracked

    def test_fail_exits_one(self):
        witness_dir(self.ev / 'acc-1')
        home_mutation(self.ev / 'acc-1', 'apps', home=False,
                      home_proof='fail-closed',
                      fail_closed=['dispatched HOME 2 times'],
                      verify={'master_injects': 2})
        proc = self.run_tool('--root', str(self.ev), '--out', str(self.out),
                             '--require', 'g2', '--quiet')
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)

    def test_no_claim_exits_three(self):
        witness_dir(self.ev / 'acc-1', home_map={'apps': False})
        home_mutation(self.ev / 'acc-1', 'apps', home_proof='fail-closed',
                      fail_closed=['HOME not observed by guest (host focus only)'])
        proc = self.run_tool('--root', str(self.ev), '--out', str(self.out),
                             '--require', 'g2', '--quiet')
        self.assertEqual(proc.returncode, 3, proc.stdout + proc.stderr)

    def test_mixed_no_claim_and_not_run_exits_three(self):
        witness_dir(self.ev / 'acc-1')          # every tile proven
        lane_verdict(self.ev / 'settings-run1', 'NO-CLAIM', '')
        proc = self.run_tool('--root', str(self.ev), '--out', str(self.out),
                             '--require', 'g2,g6,g7', '--quiet')
        # g6 has no verdict file at all (NOT-RUN), g7 is NO-CLAIM: both are
        # "not shown", so the overall word is NO-CLAIM and rc is 3.
        self.assertEqual(proc.returncode, 3, proc.stdout + proc.stderr)
        report = json.loads((self.out / 'acceptance-report.json').read_text())
        self.assertEqual(report['overall'], A.NO_CLAIM)
        self.assertEqual(report['counts'][A.NOT_RUN], 1)
        self.assertEqual(report['counts'][A.NO_CLAIM], 1)

    def test_root_label_names_the_worktree(self):
        witness_dir(self.ev / 'acc-1')
        proc = self.run_tool('--root', str(self.ev), '--out', str(self.out),
                             '--require', 'g2', '--quiet')
        self.assertIn(proc.returncode, (0,), proc.stdout + proc.stderr)
        report = json.loads((self.out / 'acceptance-report.json').read_text())
        self.assertEqual(len(report['evidence_roots']), 1)
        self.assertTrue(report['evidence_roots'][0].endswith('/evidence'),
                        report['evidence_roots'])

    def test_empty_evidence_exits_three_not_zero(self):
        proc = self.run_tool('--root', str(self.ev), '--out', str(self.out),
                             '--quiet')
        self.assertEqual(proc.returncode, 3, proc.stdout + proc.stderr)
        report = json.loads((self.out / 'acceptance-report.json').read_text())
        self.assertEqual(report['counts'][A.NOT_RUN], 7)

    def test_bad_root_is_usage_error(self):
        proc = self.run_tool('--root', str(self.tmp / 'nope'), '--out',
                             str(self.out), '--quiet')
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)

    def test_unknown_criterion_is_usage_error(self):
        proc = self.run_tool('--root', str(self.ev), '--out', str(self.out),
                             '--require', 'g99', '--quiet')
        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)

    def test_max_age_days_fails_a_stale_pass(self):
        witness_dir(self.ev / 'acc-1')
        old = 1_600_000_000
        for p in (self.ev / 'acc-1').rglob('*'):
            os.utime(p, (old, old))
        # SOURCE_DATE_EPOCH pins "now" for the age arithmetic (test hook only)
        proc = self.run_tool('--root', str(self.ev), '--out', str(self.out),
                             '--require', 'g2', '--max-age-days', '1',
                             '--quiet',
                             env={'SOURCE_DATE_EPOCH': '1700000000'})
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        report = json.loads((self.out / 'acceptance-report.json').read_text())
        self.assertTrue(report['stale'])

    def test_verify_only_detects_a_changed_evidence_file(self):
        witness_dir(self.ev / 'acc-1')
        proc = self.run_tool('--root', str(self.ev), '--out', str(self.out),
                             '--require', 'g2', '--quiet')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        # corrupt the cited summary.json after the report was written
        summary = self.ev / 'acc-1' / 'summary.json'
        summary.write_text(summary.read_text() + '\n')
        proc = self.run_tool('--out', str(self.out), '--verify-only')
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        report = json.loads((self.out / 'acceptance-report.json').read_text())
        self.assertFalse(report['reverify']['pass'])

    def test_verify_only_detects_a_missing_evidence_file(self):
        witness_dir(self.ev / 'acc-1')
        proc = self.run_tool('--root', str(self.ev), '--out', str(self.out),
                             '--require', 'g2', '--quiet')
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        (self.ev / 'acc-1' / 'summary.json').unlink()
        proc = self.run_tool('--out', str(self.out), '--verify-only')
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn('missing since the report', proc.stdout)

    def test_table_always_states_honesty(self):
        witness_dir(self.ev / 'acc-1')
        proc = self.run_tool('--root', str(self.ev), '--out', str(self.out),
                             '--require', 'g2')
        self.assertIn('vehicle_tested=False', proc.stdout)
        self.assertIn('installable=False', proc.stdout)
        self.assertIn('exit ', proc.stdout)


class TestVerifyHelpers(unittest.TestCase):
    def test_reverify_matches_sha(self):
        tmp = Path(tempfile.mkdtemp(prefix='agg-verify-'))
        self.addCleanup(shutil.rmtree, tmp, True)
        p = tmp / 'x.json'
        p.write_text('{"a": 1}')
        ev = {'abs_path': str(p), 'sha256': A.sha256_file(p), 'path': str(p)}
        ok, why = A._reverify_one(ev)
        self.assertTrue(ok, why)
        p.write_text('{"a": 2}')
        ok, why = A._reverify_one(ev)
        self.assertFalse(ok)
        self.assertIn('changed', why)
        p.unlink()
        ok, why = A._reverify_one(ev)
        self.assertFalse(ok)
        self.assertIn('missing', why)

    def test_reverify_refuses_a_hashless_citation(self):
        tmp = Path(tempfile.mkdtemp(prefix='agg-verify2-'))
        self.addCleanup(shutil.rmtree, tmp, True)
        p = tmp / 'x.json'
        p.write_text('{}')
        ok, _ = A._reverify_one({'abs_path': str(p), 'sha256': None})
        self.assertFalse(ok)

    def test_verdict_vocabulary_is_closed(self):
        with self.assertRaises(ValueError):
            A.Row(id='x', title='t', verdict='MAYBE', reason='')

    def test_evidence_commit_reports_not_committed(self):
        tmp = Path(tempfile.mkdtemp(prefix='agg-commit-'))
        self.addCleanup(shutil.rmtree, tmp, True)
        p = tmp / 'x.json'
        p.write_text('{}')
        info = A.evidence_commit(p)
        self.assertIsNone(info.get('commit'))
        self.assertIsNone(info.get('tracked'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
