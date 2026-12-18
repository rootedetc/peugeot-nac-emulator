#!/usr/bin/env python3
"""Offline tests for tools/home_witness.py — no QEMU, no guest.

The HOME verdict is the gate between "the guest said ok" and a G2 claim, so
every way it can be produced by *console artefacts* is pinned here:

  * a console that echoes the witness's own command text (the apps-run2
    failure mode: `sent=1 reply=ok` present but not read as fresh) must NOT
    produce a verdict;
  * an interleaved/torn console (two BEGINs, a truncated BEGIN, a merged
    line) must fail closed, not pass;
  * a double dispatch (the apps-run1 139 artefact: NAC_HOME_PROBE=1 or a
    retry) must be refused by `assert_single_dispatch` AND by `prove_home`;
  * a missing/`no-output` reply, a zero requestShow delta, a stale frame or a
    crash line must each fail closed.

The wire format is exercised against a real `/bin/sh` with a busybox
stand-in (NAC_WIT_BB), so the shipped guest-side snippet is covered too.
"""
import os
import json
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import home_witness as H  # noqa: E402

TOK = 'cafe0001'


# --------------------------------------------------------------------------
# fixtures: the exact record shapes the guest emits (see home_witness docstring)
# --------------------------------------------------------------------------
def baseline_text(token=TOK, count=1, *, speak=True, end=True):
    s = f'{H.MARK} {token} BEGIN BASELINE\n'
    if speak:
        s += f'{H.MARK} {token} SPEAK BASELINE\n'
    s += f'{H.MARK} {token} PAYLOAD BASELINE show_count={count}\n'
    if end:
        s += f'{H.MARK} {token} END BASELINE\n'
    return s


def dispatch_text(token=TOK, *, sent='1', cmd='36', reply='ok',
                  vuc=None, vuc_rc=None, missing=False, inject_count=1,
                  end=True):
    s = f'{H.MARK} {token} BEGIN DISPATCH\n'
    s += f'{H.MARK} {token} SPEAK DISPATCH\n'
    s += f'{H.MARK} {token} PAYLOAD DISPATCH inject_count={inject_count}\n'
    if missing:
        s += f'{H.MARK} {token} PAYLOAD DISPATCH missing=1\n'
    s += (f'{H.MARK} {token} PAYLOAD DISPATCH '
          f'spec=NAC_TILE_HOME_CMD_SPEC|dest=org.ovip.uifwk|path=/Public/Broker|'
          f'method=sltForceInputNotification|command={cmd}\n')
    line = f'NAC_TILE_HOME_CMD|sent={sent}|command={cmd}|client=HMIInternalApplication'
    if reply is not None:
        line += f'|reply={reply}'
    s += f'{H.MARK} {token} PAYLOAD DISPATCH cmd={line}\n'
    if vuc:
        s += (f'{H.MARK} {token} PAYLOAD DISPATCH vuc=NAC_TILE_HOME_VUC|'
              f'frame={vuc}|node=/dev/vuc_key|write_rc={vuc_rc}\n')
    if end:
        s += f'{H.MARK} {token} END DISPATCH\n'
    return s


def verify_text(token=TOK, *, show=2, injects=1, crash=0, sigs=0, probe=0,
                end=True):
    s = f'{H.MARK} {token} BEGIN VERIFY\n'
    s += f'{H.MARK} {token} SPEAK VERIFY\n'
    for key, val in (('show_count', show), ('hmi_log_crash', crash),
                     ('hmi_log_sigs', sigs), ('master_injects', injects),
                     ('probe_markers', probe)):
        s += f'{H.MARK} {token} PAYLOAD VERIFY {key}={val}\n'
    if end:
        s += f'{H.MARK} {token} END VERIFY\n'
    return s


def verdict(text, **kw):
    args = dict(text=text, token=TOK, tile='apps', dispatch_index=1,
                frame_t=100.0, dispatch_t=50.0, nonblack=466755,
                home_threshold=100000, carousel_nonblack=300000,
                crash_since_dispatch=0, open_ok=True)
    args.update(kw)
    return H.prove_home(**args)


def force_input(cmd):
    """One master input trace line (`nac_home_trace.c` force_input hook)."""
    return f'NAC_HOME_TRACE force_input self=0x1e05808 cmd={cmd} real=1\n'


GREEN = baseline_text() + dispatch_text() + verify_text()


# --------------------------------------------------------------------------
class GreenPath(unittest.TestCase):
    def test_green_is_the_only_pass(self):
        v = verdict(GREEN)
        self.assertTrue(v['home'], v['fail_closed'])
        self.assertEqual(v['fail_closed'], [])
        self.assertEqual(v['show_delta'], 1)
        self.assertEqual(v['home_proof'], 'counted-requestShow-1')
        self.assertEqual(v['dispatch']['sent'], '1')
        self.assertEqual(v['dispatch']['reply'], 'ok')
        self.assertEqual(v['dispatch']['command'], '36')
        self.assertEqual(v['dispatch']['spec']['dest'], 'org.ovip.uifwk')
        self.assertEqual(v['dispatch']['spec']['method'],
                         'sltForceInputNotification')
        self.assertEqual(v['verify']['master_injects_whole_log'], 1)
        self.assertFalse(v['home_via'].startswith('vehicle'))

    def test_vuc_variant_is_labelled_not_clientbroker(self):
        text = (baseline_text() + dispatch_text(sent='1', reply=None,
                                                vuc='0f01240501', vuc_rc='0')
                + verify_text())
        v = verdict(text)
        self.assertTrue(v['home'], v['fail_closed'])
        self.assertEqual(v['home_via'], 'vehicle-frame (vuc)')

    def test_larger_delta_still_passes_and_is_reported(self):
        v = verdict(baseline_text(count=3) + dispatch_text() + verify_text(show=5))
        self.assertTrue(v['home'])
        self.assertEqual(v['show_delta'], 2)

    def test_tag_order_does_not_matter(self):
        # the console can deliver the blocks in any order; pairing is by tag
        v = verdict(verify_text() + dispatch_text() + baseline_text())
        self.assertTrue(v['home'], v['fail_closed'])


# --------------------------------------------------------------------------
class VerifyReadRace(unittest.TestCase):
    """2026-12-09 drive boot: a half-delivered VERIFY block is not a verdict.

    The console delivers the guest's records one line at a time. The drive
    witness took its verdict as soon as `show_count` had arrived (the carousel
    was already counted and rendered), so it read a block with no END and no
    `master_injects` and reported 'verify block torn' although the final
    console contained the complete block. `verify_complete` is the
    read-ordering gate the drivers poll; `prove_home` keeps every strict rule.
    """

    #: exactly what the witness snapshot had: BEGIN/SPEAK/show_count/crash/sigs
    TORN = (f'{H.MARK} {TOK} BEGIN VERIFY\n'
            f'{H.MARK} {TOK} SPEAK VERIFY\n'
            f'{H.MARK} {TOK} PAYLOAD VERIFY show_count=2\n'
            f'{H.MARK} {TOK} PAYLOAD VERIFY hmi_log_crash=0\n'
            f'{H.MARK} {TOK} PAYLOAD VERIFY hmi_log_sigs=0\n')

    def test_torn_verify_is_not_complete(self):
        self.assertFalse(H.verify_complete(self.TORN, TOK))
        self.assertTrue(H.verify_complete(verify_text(), TOK))

    def test_complete_needs_every_counted_field_and_end(self):
        for key in H.VERIFY_FIELDS:
            text = ''.join(line + '\n' for line in verify_text().splitlines()
                           if f' {key}=' not in line)
            self.assertFalse(H.verify_complete(text, TOK), key)
        self.assertFalse(H.verify_complete(verify_text(end=False), TOK))

    def test_duplicate_speak_is_not_complete(self):
        dup = verify_text().replace(
            f'{H.MARK} {TOK} PAYLOAD VERIFY show_count=2',
            f'{H.MARK} {TOK} SPEAK VERIFY\n'
            f'{H.MARK} {TOK} PAYLOAD VERIFY show_count=2')
        self.assertFalse(H.verify_complete(dup, TOK))

    def test_other_runs_token_is_not_complete(self):
        self.assertFalse(H.verify_complete(verify_text('deadbeef'), TOK))

    def test_torn_snapshot_fails_closed_but_the_final_block_passes(self):
        v = verdict(baseline_text() + dispatch_text() + self.TORN)
        self.assertFalse(v['home'])
        self.assertIn('verify block torn (no clean SPEAK/END)',
                      v['fail_closed'])
        # the same run's FINAL console: the complete block is a counted pass
        v = verdict(baseline_text() + dispatch_text() + verify_text())
        self.assertTrue(v['home'], v['fail_closed'])
        self.assertEqual(v['home_proof'], 'counted-requestShow-1')


# --------------------------------------------------------------------------
class ConsoleArtifacts(unittest.TestCase):
    """The apps-run2 failure mode: text present, verdict must still be honest."""

    def test_echoed_commands_alone_are_not_a_verdict(self):
        echo = '\n'.join([H.baseline_command(TOK),
                          H.dispatch_command(TOK, '36'),
                          H.verify_command(TOK)]) + '\n'
        v = verdict(echo)
        self.assertFalse(v['home'])
        self.assertEqual(H.parse_records(echo, TOK), [])
        self.assertEqual(v['crash_lines_console'], 0)

    def test_echoed_sent_line_does_not_pass(self):
        # the exact text apps-run2 chased, present in the console but not a record
        text = ('NAC_TILE_HOME_CMD sent=1 command=36 '
                'client=HMIInternalApplication reply=ok\n')
        # ... and without the dispatch record at all, the verdict stays closed
        v = verdict(baseline_text() + verify_text() + text)
        self.assertFalse(v['home'])
        self.assertIn('dispatch blocks=0 (must be 1)', v['fail_closed'])

    def test_torn_begin_line_is_dropped_not_matched(self):
        torn = baseline_text().replace(f'{H.MARK} {TOK} BEGIN BASELINE',
                                       f'{H.MARK} {TOK} BEGI')
        v = verdict(torn + dispatch_text() + verify_text())
        self.assertFalse(v['home'])
        self.assertIn('baseline blocks=0 (must be 1)', v['fail_closed'])

    def test_two_begins_one_end_is_torn(self):
        # a console that interleaved the echo into the block: two BEGINs
        text = (baseline_text() + f'{H.MARK} {TOK} BEGIN BASELINE\n'
                + dispatch_text() + verify_text())
        v = verdict(text)
        self.assertFalse(v['home'])
        self.assertIn('baseline blocks=2 (must be 1)', v['fail_closed'])

    def test_missing_end_is_torn(self):
        v = verdict(baseline_text(end=False) + dispatch_text() + verify_text())
        self.assertFalse(v['home'])
        self.assertIn('baseline block torn (no clean SPEAK/END)',
                      v['fail_closed'])

    def test_missing_speak_is_torn(self):
        v = verdict(baseline_text(speak=False) + dispatch_text() + verify_text())
        self.assertFalse(v['home'])
        self.assertIn('baseline block torn (no clean SPEAK/END)',
                      v['fail_closed'])

    def test_duplicate_speak_is_torn(self):
        dupe = (baseline_text().replace(f'{H.MARK} {TOK} PAYLOAD BASELINE',
                                        f'{H.MARK} {TOK} SPEAK BASELINE\n'
                                        f'{H.MARK} {TOK} PAYLOAD BASELINE'))
        v = verdict(dupe + dispatch_text() + verify_text())
        self.assertFalse(v['home'])
        self.assertIn('baseline block torn (no clean SPEAK/END)',
                      v['fail_closed'])

    def test_a_line_with_extra_prefix_is_not_a_record(self):
        text = GREEN.replace(f'{H.MARK} {TOK} PAYLOAD BASELINE show_count=1',
                             'x ' + f'{H.MARK} {TOK} PAYLOAD BASELINE show_count=1')
        # the payload line is indented garbage now: the count is missing
        v = verdict(text)
        self.assertFalse(v['home'])
        self.assertIn('baseline show_count missing or garbled',
                      v['fail_closed'])

    def test_other_runs_token_is_ignored(self):
        other = (baseline_text('deadbeef', count=9) + dispatch_text('deadbeef')
                 + verify_text('deadbeef', show=9))
        v = verdict(other)          # nothing for TOK at all
        self.assertFalse(v['home'])
        self.assertIn('baseline blocks=0 (must be 1)', v['fail_closed'])


# --------------------------------------------------------------------------
class DispatchGate(unittest.TestCase):
    def test_assert_single_dispatch_refuses_the_second(self):
        H.assert_single_dispatch(0, 'apps')
        with self.assertRaises(RuntimeError):
            H.assert_single_dispatch(1, 'apps')
        with self.assertRaises(RuntimeError):
            H.assert_single_dispatch(2, 'media')

    def test_witness_dispatch_index_must_be_one(self):
        for bad in (0, 2, 3):
            v = verdict(GREEN, dispatch_index=bad)
            self.assertFalse(v['home'])
            self.assertTrue(any('witness dispatched HOME' in r
                                for r in v['fail_closed']), v['fail_closed'])

    def test_two_dispatch_blocks_fail(self):
        v = verdict(baseline_text() + dispatch_text() + dispatch_text()
                    + verify_text(injects=2))
        self.assertFalse(v['home'])
        self.assertIn('dispatch blocks=2 (must be 1)', v['fail_closed'])

    def test_whole_log_master_inject_count_is_reported_not_a_rule(self):
        # 2026-12-09 drive: the whole master log counts an unrelated
        # pre-dispatch force_input (cmd=98079) plus the single HOME. That is
        # reported as master_injects_whole_log and never fails the tile.
        v = verdict(baseline_text() + dispatch_text() + verify_text(injects=2))
        self.assertTrue(v['home'], v['fail_closed'])
        self.assertEqual(v['verify']['master_injects_whole_log'], 2)
        self.assertEqual(v['dispatch']['inject_count'], 1)

    def test_probe_markers_fail(self):
        v = verdict(baseline_text() + dispatch_text() + verify_text(probe=3))
        self.assertFalse(v['home'])
        self.assertTrue(any('NAC_HOME_PROBE' in r for r in v['fail_closed']))

    def test_injector_missing_on_guest_fails(self):
        v = verdict(baseline_text() + dispatch_text(sent='0', reply=None,
                                                    missing=True) + verify_text())
        self.assertFalse(v['home'])
        self.assertTrue(any('injector missing' in r for r in v['fail_closed']))


# --------------------------------------------------------------------------
# The 2026-12-09 wave-5b consoles, TRIMMED to the HOME records and the master
# force_input trace lines (verbatim lines from
# /tmp/w5g2/g2-drive-1/console-final.log and /tmp/w5g2/g2-media-1/console-final.log;
# evidence: evidence/g2-2026-12-09-wave5b/{drive,media}-slot1/). Unrelated
# interleaved app logs were removed; nothing else was changed.
DRIVE_CONSOLE = (
    'NAC_HOME_TRACE force_input self=0x1e05808 cmd=98079 real=1\n'
    'HOMEZ ad59dc34 BEGIN BASELINE\n'
    'HOMEZ ad59dc34 SPEAK BASELINE\n'
    'HOMEZ ad59dc34 PAYLOAD BASELINE show_count=1\n'
    'HOMEZ ad59dc34 END BASELINE\n'
    'HOMEZ ad59dc34 BEGIN DISPATCH\n'
    'HOMEZ ad59dc34 SPEAK DISPATCH\n'
    'HOMEZ ad59dc34 PAYLOAD DISPATCH guest_t=1795513620\n'
    'HOMEZ ad59dc34 PAYLOAD DISPATCH inject_count=1\n'
    'NAC_HOME_TRACE force_input self=0x1e05808 cmd=36 real=1\n'
    'HOMEZ ad59dc34 PAYLOAD DISPATCH spec=NAC_TILE_HOME_CMD_SPEC|dest=org.ovip.uifwk|path=/Public/Broker|method=sltForceInputNotification|client=HMIInternalApplication|command=36\n'
    'HOMEZ ad59dc34 PAYLOAD DISPATCH cmd=NAC_TILE_HOME_CMD|sent=1|command=36|client=HMIInternalApplication|reply=ok\n'
    'HOMEZ ad59dc34 PAYLOAD DISPATCH vuc=\n'
    'HOMEZ ad59dc34 PAYLOAD DISPATCH missing=\n'
    'HOMEZ ad59dc34 END DISPATCH\n'
    'HOMEZ ad59dc34 BEGIN VERIFY\n'
    'HOMEZ ad59dc34 SPEAK VERIFY\n'
    'HOMEZ ad59dc34 PAYLOAD VERIFY show_count=2\n'
    'HOMEZ ad59dc34 PAYLOAD VERIFY hmi_log_crash=0\n'
    'HOMEZ ad59dc34 PAYLOAD VERIFY hmi_log_sigs=0\n'
    'HOMEZ ad59dc34 PAYLOAD VERIFY master_injects=2\n'
    'HOMEZ ad59dc34 PAYLOAD VERIFY probe_markers=0\n'
    'HOMEZ ad59dc34 END VERIFY\n'
)
MEDIA_CONSOLE = (
    'HOMEZ 303e7de6 BEGIN BASELINE\n'
    'HOMEZ 303e7de6 SPEAK BASELINE\n'
    'HOMEZ 303e7de6 PAYLOAD BASELINE show_count=1\n'
    'HOMEZ 303e7de6 END BASELINE\n'
    'HOMEZ 303e7de6 BEGIN DISPATCH\n'
    'HOMEZ 303e7de6 SPEAK DISPATCH\n'
    'HOMEZ 303e7de6 PAYLOAD DISPATCH guest_t=1796808043\n'
    'HOMEZ 303e7de6 PAYLOAD DISPATCH inject_count=1\n'
    'NAC_HOME_TRACE force_input self=0x19c3220 cmd=36 real=1\n'
    'HOMEZ 303e7de6 PAYLOAD DISPATCH spec=NAC_TILE_HOME_CMD_SPEC|dest=org.ovip.uifwk|path=/Public/Broker|method=sltForceInputNotification|client=HMIInternalApplication|command=36\n'
    'HOMEZ 303e7de6 PAYLOAD DISPATCH cmd=NAC_TILE_HOME_CMD|sent=1|command=36|client=HMIInternalApplication|reply=ok\n'
    'HOMEZ 303e7de6 PAYLOAD DISPATCH vuc=\n'
    'HOMEZ 303e7de6 PAYLOAD DISPATCH missing=\n'
    'HOMEZ 303e7de6 END DISPATCH\n'
    'HOMEZ 303e7de6 BEGIN VERIFY\n'
    'HOMEZ 303e7de6 SPEAK VERIFY\n'
    'HOMEZ 303e7de6 PAYLOAD VERIFY show_count=2\n'
    'HOMEZ 303e7de6 PAYLOAD VERIFY hmi_log_crash=0\n'
    'HOMEZ 303e7de6 PAYLOAD VERIFY hmi_log_sigs=0\n'
    'HOMEZ 303e7de6 PAYLOAD VERIFY master_injects=1\n'
    'HOMEZ 303e7de6 PAYLOAD VERIFY probe_markers=0\n'
    'HOMEZ 303e7de6 END VERIFY\n'
)


class InjectWindow(unittest.TestCase):
    """B12: the double-dispatch rule counts the injector's own window.

    The whole master log is not a dispatch count. The recorded drive console
    has two `force_input` lines: an unrelated pre-dispatch `cmd=98079` from the
    Drive app's startup, then the single HOME `cmd=36`. The injector's
    BEGIN/END DISPATCH block carries `inject_count=1` and exactly one in-window
    HOME force_input, so it IS a single dispatch; the whole-log number stays
    reported as `master_injects_whole_log` and never decides.
    """

    def test_recorded_drive_console_is_one_windowed_dispatch(self):
        v = verdict(DRIVE_CONSOLE, tile='drive', token='ad59dc34')
        self.assertTrue(v['home'], v['fail_closed'])
        self.assertEqual(v['dispatch']['inject_count'], 1)
        self.assertEqual(v['dispatch']['window_force_inputs'], [36])
        self.assertEqual(v['dispatch']['window_home_inputs'], 1)
        self.assertEqual(v['dispatch']['window_other_inputs'], [])
        # the unrelated pre-dispatch input is still visible, as a report only
        self.assertEqual(v['verify']['master_injects_whole_log'], 2)

    def test_recorded_media_console_is_one_windowed_dispatch(self):
        v = verdict(MEDIA_CONSOLE, tile='media', token='303e7de6')
        self.assertTrue(v['home'], v['fail_closed'])
        self.assertEqual(v['dispatch']['inject_count'], 1)
        self.assertEqual(v['dispatch']['window_home_inputs'], 1)
        self.assertEqual(v['verify']['master_injects_whole_log'], 1)

    def test_genuine_double_dispatch_still_fails(self):
        v = verdict(baseline_text() + dispatch_text(inject_count=2)
                    + verify_text())
        self.assertFalse(v['home'])
        self.assertTrue(any('double dispatch' in r for r in v['fail_closed']),
                        v['fail_closed'])

    def test_two_home_force_inputs_in_the_window_fail(self):
        # inject_count says 1 but the master saw the HOME command twice
        # (a probe/retry inside the stock script): still a double dispatch.
        end = f'{H.MARK} {TOK} END DISPATCH'
        d = dispatch_text().replace(end, force_input(36) + force_input(36) + end)
        v = verdict(baseline_text() + d + verify_text())
        self.assertFalse(v['home'])
        self.assertEqual(v['dispatch']['window_home_inputs'], 2)
        self.assertTrue(any('inside the injector window' in r
                            for r in v['fail_closed']), v['fail_closed'])

    def test_unrelated_force_input_inside_the_window_is_not_a_home_dispatch(self):
        end = f'{H.MARK} {TOK} END DISPATCH'
        d = dispatch_text().replace(end, force_input(36) + force_input(98079) + end)
        v = verdict(baseline_text() + d + verify_text())
        self.assertTrue(v['home'], v['fail_closed'])
        self.assertEqual(v['dispatch']['window_home_inputs'], 1)
        self.assertEqual(v['dispatch']['window_other_inputs'], [98079])

    def test_missing_inject_count_fails_closed(self):
        d = dispatch_text().replace(
            f'{H.MARK} {TOK} PAYLOAD DISPATCH inject_count=1\n', '')
        v = verdict(baseline_text() + d + verify_text())
        self.assertFalse(v['home'])
        self.assertIn('injector dispatch count missing or garbled',
                      v['fail_closed'])

    def test_garbled_in_window_force_input_fails_closed(self):
        end = f'{H.MARK} {TOK} END DISPATCH'
        d = dispatch_text().replace(
            end, 'NAC_HOME_TRACE force_input self=0x1 cmd=\n' + end)
        v = verdict(baseline_text() + d + verify_text())
        self.assertFalse(v['home'])
        self.assertIn('in-window force_input count missing or garbled',
                      v['fail_closed'])

    def test_torn_dispatch_block_is_no_claim(self):
        v = verdict(baseline_text() + dispatch_text(end=False) + verify_text())
        self.assertFalse(v['home'])
        self.assertIn('dispatch block torn (no clean SPEAK/END)',
                      v['fail_closed'])
        self.assertIsNone(v['dispatch']['window_home_inputs'])


# --------------------------------------------------------------------------
class ReplyGate(unittest.TestCase):
    def test_missing_reply_field_fails(self):
        v = verdict(baseline_text() + dispatch_text(reply=None) + verify_text())
        self.assertFalse(v['home'])

    def test_no_output_reply_fails_and_is_labelled(self):
        v = verdict(baseline_text() + dispatch_text(reply='no-output')
                    + verify_text())
        self.assertFalse(v['home'])
        self.assertIn('no-output', v['home_proof'])

    def test_error_reply_fails(self):
        v = verdict(baseline_text() + dispatch_text(reply='error=timed-out')
                    + verify_text())
        self.assertFalse(v['home'])

    def test_sent_zero_fails(self):
        v = verdict(baseline_text() + dispatch_text(sent='0') + verify_text())
        self.assertFalse(v['home'])

    def test_vuc_without_writer_fails(self):
        v = verdict(baseline_text() + dispatch_text(reply=None, vuc='0f01240501',
                                                    vuc_rc='1') + verify_text())
        self.assertFalse(v['home'])

    def test_vuc_wrong_frame_fails(self):
        v = verdict(baseline_text() + dispatch_text(reply=None, vuc='0f00240501',
                                                    vuc_rc='0') + verify_text())
        self.assertFalse(v['home'])


# --------------------------------------------------------------------------
class RequestShowGate(unittest.TestCase):
    def test_zero_delta_fails(self):
        v = verdict(baseline_text(count=2) + dispatch_text() + verify_text(show=2))
        self.assertFalse(v['home'])
        self.assertTrue(any('no new counted carousel requestShow' in r
                            for r in v['fail_closed']))

    def test_count_going_backwards_fails(self):
        v = verdict(baseline_text(count=5) + dispatch_text() + verify_text(show=4))
        self.assertFalse(v['home'])

    def test_missing_baseline_count_fails(self):
        text = baseline_text().replace('show_count=1', 'show_count=')
        v = verdict(text + dispatch_text() + verify_text())
        self.assertFalse(v['home'])
        self.assertTrue(any('baseline show_count missing' in r
                            for r in v['fail_closed']))

    def test_missing_after_count_fails(self):
        text = verify_text().replace('show_count=2', 'show_count=x')
        v = verdict(baseline_text() + dispatch_text() + text)
        self.assertFalse(v['home'])
        self.assertTrue(any('post-HOME show_count missing' in r
                            for r in v['fail_closed']))


# --------------------------------------------------------------------------
class PixelGate(unittest.TestCase):
    def test_stale_frame_fails(self):
        v = verdict(GREEN, frame_t=10.0, dispatch_t=50.0)
        self.assertFalse(v['home'])
        self.assertIn('no HMI frame newer than the dispatch',
                      ' '.join(v['fail_closed']))

    def test_missing_frame_times_fail(self):
        v = verdict(GREEN, frame_t=None)
        self.assertFalse(v['home'])

    def test_below_threshold_fails(self):
        v = verdict(GREEN, nonblack=999)
        self.assertFalse(v['home'])
        self.assertTrue(any('below HOME threshold' in r
                            for r in v['fail_closed']))

    def test_missing_threshold_fails(self):
        v = verdict(GREEN, home_threshold=None)
        self.assertFalse(v['home'])

    def test_empty_carousel_region_fails(self):
        v = verdict(GREEN, carousel_nonblack=0)
        self.assertFalse(v['home'])
        self.assertTrue(any('carousel region empty' in r
                            for r in v['fail_closed']))

    def test_missing_carousel_region_measurement_fails(self):
        # None means "not measured" — never a silent pass
        v = verdict(GREEN, carousel_nonblack=None)
        self.assertFalse(v['home'])
        self.assertTrue(any('carousel region' in r for r in v['fail_closed']))


# --------------------------------------------------------------------------
class CrashGate(unittest.TestCase):
    def test_console_crash_line_fails(self):
        v = verdict(GREEN + 'NAC_RT_CRASH sig=11 pc=0x38f8b2cc\n')
        self.assertFalse(v['home'])
        self.assertEqual(v['crash_lines_console'], 1)

    def test_crash_since_dispatch_fails(self):
        v = verdict(GREEN, crash_since_dispatch=1)
        self.assertFalse(v['home'])

    def test_hmi_log_crash_fails(self):
        v = verdict(baseline_text() + dispatch_text() + verify_text(crash=1))
        self.assertFalse(v['home'])

    def test_hmi_log_sigsegv_fails(self):
        v = verdict(baseline_text() + dispatch_text() + verify_text(sigs=1))
        self.assertFalse(v['home'])

    def test_echoed_crash_grep_is_not_a_crash(self):
        # the witness's own command text mentions the marker; that is not a report
        echo = H.baseline_command(TOK) + '\n' + H.verify_command(TOK) + '\n'
        self.assertEqual(H.count_crash_lines(echo), 0)
        self.assertEqual(H.count_crash_lines('  NAC_RT_CRASH sig=6 pc=0x1\n'), 1)

    def test_shredded_uart_echo_chunk_is_not_a_crash(self):
        # g7-astra-settings-2026-12-12-slot1 console line 3395: the VERIFY
        # command echo was shredded by concurrent guest output and one chunk
        # began exactly at the marker, with CarInfo signal spam glued on.
        # Anchored, carries `sig=` — but no decimal signal number follows it,
        # while the reporter always prints one (`sig=%d`).
        shredded = ('NAC_RT_CRASH sig=\'"NAC_MOCK_CARINFO_SIGNAL member='
                    'TimeFormatUpdated path=/com/contiautomotive/carinfo/'
                    'DateTime sig=y')
        self.assertEqual(H.count_crash_lines(shredded + '\n'), 0)
        # A real report still counts.
        self.assertEqual(
            H.count_crash_lines(
                'NAC_RT_CRASH sig=11 comm=SettingsApp pid=3370 ppid=1 '
                'pc=0x38f8b2cc\n'), 1)

    def test_sig_without_digits_is_not_a_crash(self):
        # `sig=` followed by nothing is a torn/echo line, never a report.
        self.assertEqual(H.count_crash_lines('NAC_RT_CRASH sig= pc=0x1\n'), 0)
        self.assertEqual(H.count_crash_lines('NAC_RT_CRASH sig=\n'), 0)

    def test_prefixed_tagged_report_still_counts(self):
        # The crash lib prefixes some reports with its own tag; the anchor is
        # the marker + a decimal signal number, not the column.
        self.assertEqual(
            H.count_crash_lines('NAC_RT_X NAC_RT_CRASH sig=11 comm=App\n'), 1)


# --------------------------------------------------------------------------
class SummaryVerdict(unittest.TestCase):
    def _v(self, open_=True, home=True):
        return {'open': open_, 'home': home, 'home_proof': 'x',
                'show_delta': 1, 'fail_closed': []}

    def test_all_green_passes(self):
        d = {t: self._v() for t in ('media', 'nav', 'settings', 'phone',
                                    'apps', 'drive')}
        s = H.summary_verdict(d)
        self.assertTrue(s['pass'])
        self.assertEqual(s['separate'], [])
        self.assertFalse(s['vehicle_tested'])
        self.assertFalse(s['installable'])

    def test_nav_is_separate_not_a_mask(self):
        d = {t: self._v() for t in ('media', 'settings', 'phone', 'apps',
                                    'drive')}
        d['nav'] = self._v(open_=False, home=False)
        s = H.summary_verdict(d)
        self.assertTrue(s['pass'], s)      # the other five decide
        self.assertEqual(s['separate'], ['nav'])
        self.assertEqual(s['tiles']['nav']['verdict'], 'separate:nav')

    def test_nav_missing_is_separate(self):
        d = {t: self._v() for t in ('media', 'settings', 'phone', 'apps',
                                    'drive')}
        s = H.summary_verdict(d, tiles=('media', 'nav', 'settings', 'phone',
                                        'apps', 'drive'))
        self.assertTrue(s['pass'], s)
        self.assertEqual(s['separate'], ['nav'])

    def test_any_other_tile_red_fails(self):
        d = {t: self._v() for t in ('media', 'nav', 'settings', 'phone',
                                    'apps', 'drive')}
        d['media'] = self._v(home=False)
        s = H.summary_verdict(d)
        self.assertFalse(s['pass'])
        self.assertEqual(s['tiles']['media']['verdict'], 'no-claim')

    def test_open_but_no_home_fails(self):
        d = {t: self._v() for t in ('media', 'nav', 'settings', 'phone',
                                    'apps', 'drive')}
        d['phone'] = self._v(open_=True, home=False)
        self.assertFalse(H.summary_verdict(d)['pass'])

    def test_explicit_tile_list_pins_missing_tiles(self):
        d = {t: self._v() for t in ('media', 'settings')}
        s = H.summary_verdict(d, tiles=('media', 'settings', 'drive'))
        self.assertFalse(s['pass'])
        self.assertEqual(s['tiles']['drive']['verdict'], 'missing')


class NoFrameVerdict(unittest.TestCase):
    """B14: a tile that never delivered a frame is an explicit no-claim.

    The L7-B rerun (2026-12-09) ended with `APP TIMEOUT pixels=0` and then a
    `KeyError('hw_token')`: stage 3 never ran, so no token existed. The
    verdict helper must name the missing frame and token, never invent one,
    and never turn into a HOME pass.
    """

    def test_no_frame_is_fail_closed_with_named_gaps(self):
        v = H.no_frame_verdict(tile='apps', pixels=0, threshold=100000,
                               frame={'nonblack': 466755, 'carousel': 130864},
                               open_ok=False)
        self.assertFalse(v['home'])
        self.assertEqual(v['home_proof'], 'fail-closed')
        self.assertIsNone(v['token'])          # never invented
        self.assertIsNone(v['baseline'])
        self.assertIsNone(v['show_count'])
        self.assertIsNone(v['show_delta'])
        self.assertEqual(v['dispatch']['blocks'], 0)
        self.assertEqual(v['dispatch']['witness_dispatches'], 0)
        self.assertEqual(v['verify']['blocks'], 0)
        self.assertFalse(v['frame']['fresh'])
        self.assertEqual(v['frame']['nonblack'], 466755)
        self.assertFalse(v['open'])
        self.assertTrue(any('never delivered a frame' in r
                            for r in v['fail_closed']), v['fail_closed'])
        self.assertTrue(any('token never issued' in r
                            for r in v['fail_closed']), v['fail_closed'])

    def test_no_frame_verdict_reads_crash_lines_from_the_console(self):
        v = H.no_frame_verdict(tile='apps', pixels=0, threshold=2000,
                               text='NAC_RT_CRASH sig=11 pc=0x1\n')
        self.assertEqual(v['crash_lines_console'], 1)
        self.assertTrue(any('NAC_RT_CRASH' in r for r in v['fail_closed']))

    def test_summary_of_a_no_frame_verdict_is_no_claim_not_pass(self):
        v = H.no_frame_verdict(tile='apps', pixels=0, threshold=2000)
        s = H.summary_verdict({'apps': v}, tiles=('apps',))
        self.assertFalse(s['pass'])
        self.assertEqual(s['tiles']['apps']['verdict'], 'no-claim')
        self.assertFalse(s['tiles']['apps']['open'])
        self.assertFalse(s['tiles']['apps']['home'])


# --------------------------------------------------------------------------
class WireFormat(unittest.TestCase):
    """Run the guest-side snippets under a real /bin/sh with a busybox stand-in.

    Everything runs in a SUBPROCESS with ``NAC_WIT_ROOT``/``NAC_WIT_BB`` set, so
    the module's guest-root constants ($HELPER, $INJECTOR, the HMI/master log
    paths) point into a temp dir and no test can ever touch a real run's files.
    """

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='hw-wire-'))
        self.bin = self.tmp / 'bin'
        self.bin.mkdir()
        bb = self.bin / 'busybox'
        bb.write_text('#!/bin/sh\ncmd=$1; shift\nexec "$cmd" "$@"\n')
        bb.chmod(0o755)
        self.nac = self.tmp / 'nac'
        self.nac.mkdir()
        self.hmi = self.tmp / 'hmi.log'
        self.master = self.tmp / 'master.log'
        self.hmi.write_text('')
        self.master.write_text('')
        self.env = dict(os.environ,
                        NAC_WIT_BB=str(bb),
                        NAC_WIT_ROOT=str(self.nac),
                        NAC_WIT_HMI_LOG=str(self.hmi),
                        NAC_WIT_MASTER_LOG=str(self.master))
        self.env.pop('PYTHONPATH', None)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    # -- helpers ------------------------------------------------------------
    def hw(self, code: str) -> dict:
        """Run `code` with `import home_witness as H` and read its JSON result."""
        script = ('import json, sys\n'
                  f'sys.path.insert(0, {str(ROOT / "tools")!r})\n'
                  'import home_witness as H\n'
                  + code + '\n')
        r = subprocess.run([sys.executable, '-c', script], capture_output=True,
                           text=True, env=self.env, cwd=str(self.tmp))
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout.strip().splitlines()[-1])

    def run_cmd(self, build: str):
        """Run ``build`` (python expr -> str) as a shell command, in isolation.

        The command is built in the SUBPROCESS from the module's own
        functions, so its guest-side constants (busybox path, guest root, log
        paths) are this fixture's, never the host's.
        """
        script = ('import json, os, subprocess, sys\n'
                  f'sys.path.insert(0, {str(ROOT / "tools")!r})\n'
                  'import home_witness as H\n'
                  'cmd = ' + build + '\n'
                  'r = subprocess.run(["/bin/sh", "-c", cmd], '
                  'capture_output=True, text=True, env=dict(os.environ))\n'
                  'print(json.dumps({"rc": r.returncode, "out": r.stdout, '
                  '"err": r.stderr}))\n')
        r = subprocess.run([sys.executable, '-c', script],
                           capture_output=True, text=True, env=self.env,
                           cwd=str(self.tmp))
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout.strip().splitlines()[-1])

    def stage(self):
        for i in (0, 1):
            self.run_cmd('H.stage_commands()[%d]' % i)

    # -- tests --------------------------------------------------------------
    def test_commands_carry_no_record_text(self):
        for text in (H.baseline_command(TOK), H.verify_command(TOK),
                     H.dispatch_command(TOK, '36')) + tuple(H.stage_commands()):
            recs = [l for l in text.splitlines()
                    if l.strip().startswith(H.MARK + ' ')]
            self.assertEqual(recs, [], text[:200])

    def test_stage_commands_end_in_markers_and_are_short(self):
        for text in H.stage_commands():
            self.assertLessEqual(len(text), 1500)
            self.assertRegex(text, r'HOME_WIT_STAGE_\w+_OK')

    def test_stage_command_fits_the_serial_budget(self):
        # the UART input line is ~1015 B; slow-and-steady chunking is slower
        # than "impossible", so keep each send well under half the budget.
        for text in H.stage_commands():
            self.assertLessEqual(len(text), 700 * 2)

    def test_mailbox_lines_fit_the_guest_line_editor(self):
        # Regression (G2 media, 2026-12-08): the single-line VERIFY command was
        # 1859 chars once wrapped for the tty; the guest busybox line editor
        # accepted exactly 1022 of them (the echo was an exact prefix) and then
        # sat on its PS2 `>` prompt with an unterminated quote, so no VERIFY
        # records ever ran. Every PHYSICAL line the mailbox delivers must stay
        # under the guest line budget.
        prefix = 'chroot /mnt/root /bin/sh -c '
        payloads = [H.baseline_command(TOK), H.verify_command(TOK),
                    H.dispatch_command(TOK, '36')]
        payloads += list(H.stage_commands())
        for text in payloads:
            for line in (prefix + shlex.quote(text)).splitlines():
                self.assertLessEqual(
                    len(line), H.MAILBOX_LINE_MAX,
                    'mailbox line over the guest line-editor budget: %r'
                    % line[:100])

    def test_staged_payloads_are_ascii(self):
        # The stock mailbox sender encodes every extra.cmd line with
        # str.encode('ascii') (qemu_rt3.send). One non-ASCII byte anywhere in a
        # staged helper raises UnicodeEncodeError in the sender thread and the
        # command never reaches the guest (G2 evidence audit: the injector
        # template comment carried a Unicode ellipsis). Keep every payload the
        # witness stages ASCII-only.
        payloads = [H.baseline_command(TOK), H.verify_command(TOK),
                    H.dispatch_command(TOK, '36')]
        payloads += list(H.stage_commands())
        for text in payloads:
            self.assertIsInstance(text, str)
            text.encode('ascii')       # must not raise
        for src in (H.HELPER_SRC, H.INJECTOR_SRC):
            src.encode('ascii')

    def test_count_block_records_only_come_from_execution(self):
        res = self.run_cmd('H.baseline_command(%r)' % TOK)
        self.assertEqual(res['rc'], 0, res['err'])
        out = self.hw(
            f'import json\nprint(json.dumps(H.parse_records({res["out"]!r}, {TOK!r})))')
        self.assertEqual([r['kind'] for r in out],
                         ['BEGIN', 'SPEAK', 'PAYLOAD', 'END'])

    def test_count_block_counts_the_whole_hmi_log(self):
        self.hmi.write_text((H.HOME_SHOW_MARKER + '\n') * 3)
        res = self.run_cmd('H.baseline_command(%r)' % TOK)
        blk = self.hw(
            'import json\n'
            f'recs = H.parse_records({res["out"]!r}, {TOK!r})\n'
            'b = H.blocks(recs, H.BASELINE)[0]\n'
            'print(json.dumps({"ended": b["ended"], "spoke": b["spoke"],'
            ' "vals": H.values(b)}))')
        self.assertTrue(blk['ended'] and blk['spoke'], blk)
        self.assertEqual(blk['vals'].get('show_count'), '3')

    def test_count_block_without_a_log_is_zero_not_empty(self):
        self.hmi.unlink()
        res = self.run_cmd('H.baseline_command(%r)' % TOK)
        blk = self.hw(
            'import json\n'
            f'b = H.blocks(H.parse_records({res["out"]!r}, {TOK!r}), H.BASELINE)[0]\n'
            'print(json.dumps(H.values(b)))')
        self.assertEqual(blk.get('show_count'), '0')

    def test_verify_block_counts_crashes_and_injects(self):
        self.hmi.write_text(H.HOME_SHOW_MARKER + '\n')
        self.master.write_text('NAC_HOME_TRACE force_input self=0x1 cmd=36 real=1\n')
        res = self.run_cmd('H.verify_command(%r)' % TOK)
        vals = self.hw(
            'import json\n'
            f'b = H.blocks(H.parse_records({res["out"]!r}, {TOK!r}), H.VERIFY)[0]\n'
            'print(json.dumps(H.values(b)))')
        self.assertEqual(vals.get('show_count'), '1')
        self.assertEqual(vals.get('master_injects'), '1')
        self.assertEqual(vals.get('probe_markers'), '0')
        self.assertEqual(vals.get('hmi_log_crash'), '0')

    def test_dispatch_block_reports_missing_injector(self):
        self.stage()
        self.nac.joinpath('nac-home-cmd.sh').unlink(missing_ok=True)
        res = self.run_cmd("'sh %%s %%s 36' %% (H.INJECTOR, %r)" % TOK)
        self.assertNotEqual(res['rc'], 0)
        blk = self.hw(
            'import json\n'
            f'recs = H.parse_records({res["out"]!r}, {TOK!r})\n'
            'b = H.blocks(recs, H.DISPATCH)\n'
            'print(json.dumps({"n": len(b), "vals": H.values(b[0])}))')
        self.assertEqual(blk['n'], 1, res)
        self.assertEqual(blk['vals'].get('missing'), '1')
        v = self.hw(
            'import json\n'
            f'print(json.dumps(H.prove_home(text={res["out"]!r}, token={TOK!r}, '
            'tile="apps", dispatch_index=1, frame_t=100.0, dispatch_t=50.0, '
            'nonblack=466755, home_threshold=100000, carousel_nonblack=300000)))')
        self.assertFalse(v['home'])

    def test_dispatch_block_reads_the_stock_injector_output(self):
        self.stage()
        stock = self.nac / 'nac-home-cmd.sh'
        stock.write_text(
            '#!/bin/sh\n'
            'echo "NAC_TILE_HK_ENABLE client=HMIInternalApplication reply=ok"\n'
            'echo "NAC_TILE_HOME_CMD_SPEC dest=org.ovip.uifwk path=/Public/Broker '
            'method=sltForceInputNotification client=HMIInternalApplication '
            'command=$1"\n'
            'echo "NAC_TILE_HOME_CMD sent=1 command=$1 client=HMIInternalApplication '
            'reply=ok"\n')
        stock.chmod(0o755)
        res = self.run_cmd("'sh %%s %%s 36' %% (H.INJECTOR, %r)" % TOK)
        blk = self.hw(
            'import json\n'
            f'recs = H.parse_records({res["out"]!r}, {TOK!r})\n'
            'b = H.blocks(recs, H.DISPATCH)\n'
            'print(json.dumps({"n": len(b), "vals": H.values(b[0])}))')
        self.assertEqual(blk['n'], 1, res)
        vals = blk['vals']
        self.assertTrue(vals.get('cmd'), vals)
        self.assertEqual(vals.get('inject_count'), '1')
        ack = self.hw(
            f'import json\nprint(json.dumps(H._injector_ack({vals!r})))')
        self.assertEqual((ack['sent'], ack['command'], ack['reply']),
                         ('1', '36', 'ok'))
        self.assertEqual(ack['spec']['method'], 'sltForceInputNotification')

    def test_dispatch_block_reads_the_vuc_variant(self):
        self.stage()
        stock = self.nac / 'nac-home-cmd.sh'
        stock.write_text(
            '#!/bin/sh\n'
            'echo "NAC_TILE_HOME_VUC_PRE master_pid=1 vuc_key_fds=1 node=/dev/vuc_key kind=char"\n'
            'echo "NAC_TILE_HOME_VUC frame=0f01240501 node=/dev/vuc_key write_rc=0"\n'
            'echo "NAC_TILE_HOME_CMD sent=1 command=5 client=vehicle-frame mode=vuc"\n')
        stock.chmod(0o755)
        res = self.run_cmd("'sh %%s %%s 5' %% (H.INJECTOR, %r)" % TOK)
        vals = self.hw(
            'import json\n'
            f'b = H.blocks(H.parse_records({res["out"]!r}, {TOK!r}), H.DISPATCH)[0]\n'
            'print(json.dumps(H.values(b)))')
        ack = self.hw(f'import json\nprint(json.dumps(H._injector_ack({vals!r})))')
        self.assertEqual(ack['vuc_frame'], '0f01240501')
        self.assertEqual(ack['vuc_write_rc'], '0')
        self.assertEqual(ack['sent'], '1')

    def test_second_injector_call_is_counted(self):
        self.stage()
        stock = self.nac / 'nac-home-cmd.sh'
        stock.write_text('#!/bin/sh\necho "NAC_TILE_HOME_CMD sent=1 command=$1 '
                         'client=HMIInternalApplication reply=ok"\n')
        stock.chmod(0o755)
        r1 = self.run_cmd("'sh %%s %%s 36' %% (H.INJECTOR, %r)" % TOK)
        r2 = self.run_cmd("'sh %%s %%s 36' %% (H.INJECTOR, %r)" % TOK)
        self.assertNotEqual(r2['rc'], 0)
        self.assertNotIn('NAC_TILE_HOME_CMD|sent=1', r2['out'])
        other = self.run_cmd("H.dispatch_command('aaccee11', '36')")
        self.assertIn('PAYLOAD DISPATCH inject_count=1', other['out'])
        self.assertIn('NAC_TILE_HOME_CMD|sent=1', other['out'])
        counts = self.hw(
            'import json\n'
            f'a = H.values(H.blocks(H.parse_records({r1["out"]!r}, {TOK!r}),'
            ' H.DISPATCH)[0])\n'
            f'b = H.values(H.blocks(H.parse_records({r2["out"]!r}, {TOK!r}),'
            ' H.DISPATCH)[0])\n'
            'print(json.dumps([a.get("inject_count"), b.get("inject_count")]))')
        self.assertEqual(counts, ['1', '2'])
        v = self.hw(
            'import json\n'
            f'print(json.dumps(H.prove_home(text={r1["out"] + r2["out"]!r}, '
            f'token={TOK!r}, tile="apps", dispatch_index=1, frame_t=100.0, '
            'dispatch_t=50.0, nonblack=466755, home_threshold=100000, '
            'carousel_nonblack=300000)))')
        self.assertFalse(v['home'])           # two DISPATCH blocks: fail closed


class InjectorEmptyFields(unittest.TestCase):
    """B10: the injector's one() helper prints EMPTY values, never a crash.

    ``spec=``/``cmd=``/``vuc=``/``missing=`` are optional on the wire: the
    guest emits ``key=`` when its grep found nothing. The ack must name the
    absent keys instead of guessing a value, and the verdict must stay
    fail-closed without indexing any field list.
    """

    def _text(self, payload, *, end=True):
        text = baseline_text()
        text += (f'{H.MARK} {TOK} BEGIN DISPATCH\n'
                 f'{H.MARK} {TOK} SPEAK DISPATCH\n')
        for line in payload:
            text += f'{H.MARK} {TOK} PAYLOAD DISPATCH {line}\n'
        if end:
            text += f'{H.MARK} {TOK} END DISPATCH\n'
        return text + verify_text()

    def test_all_injector_fields_empty_are_named_not_invented(self):
        v = verdict(self._text(['inject_count=1', 'spec=', 'cmd=', 'vuc=',
                                'missing=']))
        self.assertFalse(v['home'])
        ack = v['dispatch']
        self.assertEqual(ack['empty_fields'],
                         ['spec', 'cmd', 'vuc', 'missing'])
        self.assertIsNone(ack['sent'])
        self.assertIsNone(ack['command'])
        self.assertIsNone(ack['reply'])
        self.assertIsNone(ack['spec'])
        self.assertIsNone(ack['vuc_frame'])
        self.assertIsNone(ack['vuc_write_rc'])
        self.assertFalse(ack['missing'])
        self.assertTrue(any('guest did not acknowledge the stock dispatch'
                            in r for r in v['fail_closed']))

    def test_partial_fields_only_name_the_absent_keys(self):
        v = verdict(self._text([
            'inject_count=1', 'spec=',
            'cmd=NAC_TILE_HOME_CMD|sent=1|command=36',
            'vuc=', 'missing=']))
        self.assertFalse(v['home'])
        self.assertEqual(v['dispatch']['empty_fields'],
                         ['spec', 'vuc', 'missing'])
        self.assertEqual(v['dispatch']['sent'], '1')
        self.assertIsNone(v['dispatch']['reply'])

    def test_missing_zero_is_not_the_injector_missing(self):
        self.assertFalse(H._injector_ack({'missing': '0'})['missing'])
        self.assertTrue(H._injector_ack({'missing': '1'})['missing'])
        self.assertFalse(H._injector_ack({'missing': ''})['missing'])

    def test_torn_dispatch_block_fails_closed_without_crashing(self):
        # BEGIN + SPEAK + one empty payload, then the console tears: no END.
        v = verdict(self._text(['inject_count=1', 'spec='], end=False))
        self.assertFalse(v['home'])
        self.assertTrue(any('dispatch block torn' in r
                            for r in v['fail_closed']))
        # the torn block is still read field by field, never indexed
        self.assertEqual(v['dispatch']['empty_fields'],
                         ['spec', 'cmd', 'vuc', 'missing'])


class ModulePurity(unittest.TestCase):
    def test_no_qemu_imports(self):
        text = (ROOT / 'tools' / 'home_witness.py').read_text()
        for bad in ('import subprocess', 'qemu', 'Popen'):
            self.assertNotIn(bad, text)

    def test_honesty_flags(self):
        text = (ROOT / 'tools' / 'home_witness.py').read_text()
        self.assertIn('vehicle_tested=false', text)
        self.assertIn('installable=false', text)


if __name__ == '__main__':
    unittest.main(verbosity=2)
