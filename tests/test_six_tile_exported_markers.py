#!/usr/bin/env python3
"""Nav det-2026-12-16: attested exported marker facts must replace a lost read.

The completed Linux run at
``/tmp/opencode/nac-linux-nav-det.E7ZbzT/witness`` recorded, for tile nav::

    app-logs/nav.log:1  NAC_RT_BRIDGE_LOADED
    app-logs/nav.log:4  NAC_RT_STREAM_CONNECTED=10.0.2.2:5557

while ``summary.json`` said ``bridge_loaded=false`` and ``connected=false``.
The log was 589 lines, the in-run whole-log read (``SIX_MARK_nav``) never ran
because the serial mailbox line was mangled, and ``check_tile`` only saw the
bounded ``tail -400`` block, which had evicted lines 1-4.

These tests pin the replacement: the guest's own app log, as framed and
sha256-attested by the finish dump, is merged into the tile record right after
the export. They also pin what must NOT move or be trusted:

* a stale/cross-run file whose bytes do not hash to the frame attestation;
* a truncated export (the head with the load line may be gone);
* an entry whose guest source is not ``/tmp/nac-tile-apps/<tile>.log``;
* an export path outside this run's evidence dir;
* markers from a command echo / viewer composite (bare words without the
  bridge's own line shape);
* pixels, the frame record, ``open`` and HOME (a marker is provenance for the
  bridge, never proof that a Nav frame rendered).

No QEMU, no console: pure manifest + file bytes.
"""
import base64
import hashlib
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
_evidence = tempfile.TemporaryDirectory(prefix='nav-markers-ev-')
with patch.dict(os.environ, SIX_EVIDENCE=_evidence.name, SIX_TILES='nav'):
    import six_tile_witness as SIX  # noqa: E402
    import guest_artifact_export as GA  # noqa: E402

# The first lines of the real 2026-12-16 nav.log (589 lines; only the head
# carried the two markers).
NAV_LOG_HEAD = (
    'NAC_RT_BRIDGE_LOADED\n'
    'NAC_RT_STREAM_INPUT_START pid=3067 watch=0 own=0\n'
    'NAC_BRIDGE_CONNECT attempt=1 rc=0 target=10.0.2.2:5557\n'
    'NAC_RT_STREAM_CONNECTED=10.0.2.2:5557\n'
    'NAC_RT_HOOK_eglCreateWindowSurface\n'
    'NAC_RT_PBUFFER_CALL=1920x720 screen=0\n'
    'NAC_RT_PBUFFER_CREATED=1920x720 screen=0\n'
)


def nav_log(head=NAV_LOG_HEAD, filler=600):
    body = '\n'.join(
        'NAC_DBUS_CALL svc= path=/com/contiautomotive/sensorserver '
        'iface=com.contiautomotive.sensor.ISensorServer method=getSignals'
        for _ in range(filler))
    return (head + body + '\n').encode()


def frames(name, data, *, file_bytes=None, export_bytes=None,
           truncated=None, sha=None, status='ok'):
    """The guest's framed export of one file, as the console carries it."""
    raw = len(data)
    file_bytes = raw if file_bytes is None else file_bytes
    export_bytes = raw if export_bytes is None else export_bytes
    if truncated is None:
        truncated = int(file_bytes > export_bytes)
    sha = sha or hashlib.sha256(data).hexdigest()
    out = ['SIX_GUEST_LOG_BEGIN name=%s file_bytes=%d export_bytes=%d '
           'truncated=%d sha256=%s' % (name, file_bytes, export_bytes,
                                       truncated, sha)]
    for seq, start in enumerate(range(0, len(data), 768)):
        chunk = base64.b64encode(data[start:start + 768]).decode()
        out.append('SIX_GUEST_LOG_DATA name=%s seq=%04d %s'
                   % (name, seq, chunk))
    out.append('SIX_GUEST_LOG_END name=%s status=%s' % (name, status))
    return '\n'.join(out) + '\n'


def console_text(files, *, group_matches=None):
    """SIX_APP_LOG index lines + one frame per name.

    ``files`` maps a name to ``(source, bytes)`` or ``(source, bytes, kw)``
    where ``kw`` overrides the frame fields (file_bytes/truncated/sha/status).
    """
    out = ['SIX_APP_LOGS']
    first = next(iter(files))
    matches = len(files) if group_matches is None else group_matches
    out.append('SIX_APP_LOG_GROUP group=app matches=%d '
               'globs=/tmp/nac-tile-apps/%s' % (matches, first))
    for name, entry in files.items():
        out.append('SIX_APP_LOG_SOURCE name=%s path=%s' % (name, entry[0]))
    for name, entry in files.items():
        data = entry[1]
        kw = entry[2] if len(entry) > 2 else {}
        out.append(frames(name, data, **kw).rstrip('\n'))
    out.append('SIX_APP_LOGS_END')
    return '\n'.join(out) + '\n'


def nav_rec(**over):
    rec = {
        'attempted': True, 'clicked': True, 'open': False, 'home': False,
        'pixels': 0, 'threshold': 3000, 'queued': True, 'launched': True,
        'connected': False, 'connected_frame': False, 'retries': 1,
        'home_queued': False, 'home_focus': 'nav', 'home_seen': False,
        'home_guest': False, 'home_proof': 'fail-closed',
        'bridge_loaded': False, 'gl_swap': False, 'capture_skip': False,
        'frame': None, 'app_log_markers': 'unread', 'marker_facts': None,
        'attempt_errors': [{'attempt': 1, 'errors': ['app timeout pixels=0'],
                            'pixels': 0}],
        'app_log': '', 'errors': ['app timeout pixels=0',
                                  'no stream connect marker'],
    }
    rec.update(over)
    return rec


class ExportedMarkerFacts(unittest.TestCase):
    def setUp(self):
        self._ev = tempfile.TemporaryDirectory(prefix='nav-markers-run-')
        self.ev = Path(self._ev.name)
        self.st = {'tiles': {'nav': nav_rec()}}
        # SIX_TILES is read once at import time, and a full `unittest discover`
        # run usually imports six_tile_witness through another module first, so
        # the module-level SIX_TILES='nav' above cannot be relied on. Pin the
        # selection for this test so the assertions do not depend on import
        # order.
        self._selected = patch.object(SIX, 'SELECTED', ('nav',))
        self._selected.start()

    def tearDown(self):
        self._selected.stop()
        self._ev.cleanup()

    def export(self, text):
        return GA.collect_finish_artifacts(text, self.ev)

    def merged(self, manifest):
        SIX.merge_exported_marker_facts(self.st, manifest, self.ev)
        return self.st['tiles']['nav']

    def test_selected_tile_without_a_state_record_is_skipped_not_fatal(self):
        manifest = self.export(console_text(
            {'nav.log': ('/tmp/nac-tile-apps/nav.log', nav_log())}))
        with patch.object(SIX, 'SELECTED', ('nav', 'drive', 'apps')):
            rec = self.merged(manifest)
        # nav still merges; the tiles the summary has no record for are named
        # and skipped (no KeyError, nothing claimed for them).
        self.assertEqual(rec['marker_facts']['status'], 'attested')
        self.assertTrue(rec['connected'])

    def test_real_2026_12_16_nav_shape_merges_markers_only(self):
        manifest = self.export(console_text(
            {'nav.log': ('/tmp/nac-tile-apps/nav.log', nav_log())}))
        entry = manifest['app_logs']['files']['nav.log']
        self.assertEqual(entry['status'], 'exported')
        rec = self.merged(manifest)
        facts = rec['marker_facts']
        self.assertEqual(facts['status'], 'attested')
        self.assertEqual(facts['counts']['bridge_loaded'], 1)
        self.assertEqual(facts['counts']['stream_connected'], 1)
        self.assertEqual(facts['counts']['gl_swap'], 0)
        self.assertEqual(facts['sha256'], entry['sha256'])
        self.assertTrue(rec['bridge_loaded'])
        self.assertTrue(rec['connected'])
        # the log has no swap marker: the frame gate stays closed ...
        self.assertFalse(rec['gl_swap'])
        self.assertFalse(rec['capture_skip'])
        # ... and the frame/HOME proof is untouched
        self.assertFalse(rec['open'])
        self.assertFalse(rec['home'])
        self.assertIsNone(rec['frame'])
        self.assertEqual(rec['pixels'], 0)
        self.assertEqual(rec['home_proof'], 'fail-closed')
        # the contradicted in-run error is removed, and said so
        self.assertNotIn('no stream connect marker', rec['errors'])
        self.assertEqual(facts['errors_reconciled'],
                         ['no stream connect marker'])
        self.assertIn('app timeout pixels=0', rec['errors'])

    def test_stale_cross_run_file_is_not_trusted(self):
        manifest = self.export(console_text(
            {'nav.log': ('/tmp/nac-tile-apps/nav.log', nav_log())}))
        # another run's (or a later) file lands on the same evidence path
        (self.ev / 'app-logs' / 'nav.log').write_bytes(nav_log(filler=5))
        rec = self.merged(manifest)
        self.assertEqual(rec['marker_facts']['status'], 'hash-mismatch')
        self.assertFalse(rec['bridge_loaded'])
        self.assertFalse(rec['connected'])
        self.assertIn('no stream connect marker', rec['errors'])

    def test_truncated_export_claims_nothing(self):
        tail_only = nav_log(head='NAC_DBUS_CALL tail-only\n')
        manifest = self.export(console_text({'nav.log': (
            '/tmp/nac-tile-apps/nav.log', tail_only,
            {'file_bytes': len(tail_only) + 4096})}))
        entry = manifest['app_logs']['files']['nav.log']
        self.assertEqual(entry['status'], 'exported')
        self.assertTrue(entry['truncated'])
        rec = self.merged(manifest)
        self.assertEqual(rec['marker_facts']['status'], 'truncated')
        self.assertFalse(rec['bridge_loaded'])
        self.assertFalse(rec['connected'])

    def test_foreign_source_log_is_not_the_tile_app_log(self):
        manifest = self.export(console_text(
            {'nav.log': ('/tmp/nac-combined-hmi.log', nav_log())}))
        rec = self.merged(manifest)
        self.assertEqual(rec['marker_facts']['status'], 'source-mismatch')
        self.assertFalse(rec['bridge_loaded'])
        self.assertFalse(rec['connected'])

    def test_export_path_outside_evidence_dir_is_refused(self):
        data = nav_log()
        manifest = self.export(console_text(
            {'nav.log': ('/tmp/nac-tile-apps/nav.log', data)}))
        outside = Path(self._ev.name + '-outside')
        outside.mkdir()
        try:
            (outside / 'nav.log').write_bytes(data)
            manifest['app_logs']['files']['nav.log']['path'] = str(
                outside / 'nav.log')
            rec = self.merged(manifest)
            self.assertEqual(rec['marker_facts']['status'],
                             'path-outside-evidence')
            self.assertFalse(rec['bridge_loaded'])
            self.assertFalse(rec['connected'])
        finally:
            (outside / 'nav.log').unlink()
            outside.rmdir()

    def test_command_echo_and_composite_text_are_not_markers(self):
        echo = (
            'grep -a NAC_RT_BRIDGE_LOADED /tmp/nac-tile-apps/nav.log\n'
            'viewer composite NAC_RT_BRIDGE_LOADED frame\n'
            'NAC_RT_STREAM_CONNECTED\n'
            'viewer composite NAC_RT_GLDIAG swap#1 draw_fb=7 read_fb=0 '
            'exposed=1 renderer=viewer\n'
        ).encode()
        manifest = self.export(console_text(
            {'nav.log': ('/tmp/nac-tile-apps/nav.log', echo)}))
        rec = self.merged(manifest)
        facts = rec['marker_facts']
        self.assertEqual(facts['status'], 'attested')
        self.assertEqual(facts['counts'], {'bridge_loaded': 0,
                                           'stream_connected': 0,
                                           'gl_swap': 0, 'capture_skip': 0})
        self.assertEqual(facts['merged'], {})
        self.assertFalse(rec['bridge_loaded'])
        self.assertFalse(rec['connected'])
        self.assertFalse(rec['gl_swap'])

    def test_no_app_log_entry_keeps_the_run_read_as_the_only_fact(self):
        manifest = self.export('SIX_APP_LOGS\nSIX_APP_LOGS_END\n')
        rec = self.merged(manifest)
        self.assertEqual(rec['marker_facts']['status'], 'no-data')
        self.assertFalse(rec['bridge_loaded'])

    def test_facts_are_json_serializable_for_the_summary(self):
        manifest = self.export(console_text(
            {'nav.log': ('/tmp/nac-tile-apps/nav.log', nav_log())}))
        rec = self.merged(manifest)
        json.dumps(rec['marker_facts'])


if __name__ == '__main__':
    unittest.main()
