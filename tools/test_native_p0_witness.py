"""Offline checks for tools/native_p0_witness.py. Never invokes QEMU.

Every fixture here is a SYNTHETIC console string. A classification computed
from a fixture is logic coverage only; the witness tool itself computes pass
solely from its own gated QEMU run's captures (observed argv, screendumps,
console markers), so offline fixtures can never produce pass=true.

The W63 section at the end additionally covers the seat-bound input fix
(notes/re/w63-wayland-input-2026-12-13.md): it executes the real guest helper
`emulator-rt/guest/stock-overlay/gal-shim/nac-input-seat.sh` against a throwaway
tree (so it proves behaviour, not text), pins the udev role rule and the
wayland.service drop-in, and covers the new witness evidence —
click-target pixel sampling, the abs-move pointer probe, the seat-binding
console parse and the verdict/reason ladder. The only reused fixture line is
the shipped `compositor.conf` key set, copied verbatim from the rootfs.
"""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import os
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import native_p0_witness as w  # noqa: E402


def console(**kw):
    """Build a synthetic stock-lane console with P0-relevant markers."""
    parts = [
        'NAC_FULLOS_MULTIUSER active=%s' % kw.get('multi', 'active'),
        'NAC_FULLOS_UNIT unit=multi-user.target active=active sub=dead',
    ]
    for unit, active in kw.get('units', {}).items():
        parts.append(f'NAC_FULLOS_UNIT unit={unit} active={active} sub=?')
    for name, pid in kw.get('procs', {}).items():
        parts.append(f'NAC_FULLOS_PROC pattern={name} pid={pid} comm=?')
    for name, owner in kw.get('names', {}).items():
        parts.append(f'NAC_FULLOS_NAME name={name} owner=%d' % (1 if owner else 0))
    for unit in kw.get('failed', []):
        parts.append(f'NAC_FULLOS_FAILED unit={unit} load=loaded active=failed sub=failed')
    if kw.get('bridge_frame'):
        parts.append('NAC_NATIVE_FB_FRAME 1920x720')
    if kw.get('tablet_bind', True):
        parts.append('[   21.175233] input: QEMU QEMU USB Tablet as '
                     '/devices/soc0/soc.1/2100000.aips-bus/2184600.usb/'
                     'ci_hdrc.2/usb3/3-1/3-1:1.0/input/input0')
        parts.append('[   21.188306] hid-generic 0003:0627:0001.0001: '
                     'input,hidraw0: USB HID v0.01 Mouse [QEMU QEMU USB Tablet]')
    if kw.get('report_done', True):
        parts.append('NAC_FULLOS_REPORT_DONE')
    return '\n'.join(parts) + '\n'


GOOD = dict(
    units={'wayland.service': 'active',
           'ovip-sys-hmi-uifwkmasterprocess.service': 'active'},
    procs={'wayland-viv-compositor': 210, 'DispMgrDaemon': 300,
           'SurfaceManager': 310},
    names={'com.contiautomotive.DisplayManager': True,
           'com.contiautomotive.DisplayConfigurationService': True},
)


def frames_ok(n=3, w_=1920, h=720, lit=100000):
    return [{'tag': f'f{i}', 'path': f'f{i}.ppm', 'w': w_, 'h': h,
             'nonblack': lit} for i in range(n)]


class Parse(unittest.TestCase):
    def test_good_console_facts(self):
        f = w.parse_p0_console(console(**GOOD))
        self.assertTrue(f['report_done'])
        self.assertEqual(f['multi_user_active'], 'active')
        self.assertEqual(f['units'].get('wayland.service'), 'active')
        self.assertEqual(f['procs'].get('wayland-viv-compositor'), 210)
        self.assertEqual(f['procs'].get('DispMgrDaemon'), 300)
        self.assertTrue(f['names'].get('com.contiautomotive.DisplayManager'))
        self.assertFalse(f['bridge_frame'])
        self.assertEqual(f['tablet_device_index'], 0)
        self.assertTrue(f['tablet_hid'])

    def test_bridge_marker_detected(self):
        f = w.parse_p0_console(console(bridge_frame=True, **GOOD))
        self.assertTrue(f['bridge_frame'])

    def test_zero_pid_proc_is_not_alive(self):
        f = w.parse_p0_console(console(procs={'DispMgrDaemon': 0}))
        self.assertEqual(f['procs'].get('DispMgrDaemon', 0), 0)

    def test_tablet_delivery_evidence_parsed(self):
        f = w.parse_p0_console(console(tablet_bind=False))
        self.assertFalse(f['tablet_hid'])


class AbsScaling(unittest.TestCase):
    def test_range_and_corners(self):
        self.assertEqual(w.to_abs(0, 1920), 0)
        self.assertEqual(w.to_abs(1919, 1920), 0x7FFF)
        self.assertEqual(w.to_abs(960, 1920), int(960 * 0x7FFF / 1919))
        self.assertEqual(w.to_abs(0, 720), 0)
        self.assertEqual(w.to_abs(719, 720), 0x7FFF)
        self.assertEqual(w.to_abs(-5, 1920), 0)
        self.assertEqual(w.to_abs(99999, 1920), 0x7FFF)

    def test_click_batches(self):
        batches = w.build_click(960, 360, 1920, 720)
        self.assertEqual(len(batches), 3)
        move, down, up = batches
        self.assertEqual(move[0]['type'], 'abs')
        self.assertEqual(move[0]['data']['axis'], 'x')
        self.assertEqual(down[0]['data'], {'down': True, 'button': 'left'})
        self.assertEqual(up[0]['data'], {'down': False, 'button': 'left'})


# dispmgr-watch fixture: >=2 ActiveState samples, all active = sustained
DISPMGR_SUSTAINED = {'samples': 2, 'active_states': ['active', 'active'],
                     'bus_names': {}, 'device_opens': set(), 'done': True}
ROOTFS_INTEGRITY_OK = {
    'sha_match': True,
    'qemu_drive': {'verified': True},
    'verified': True,
}


class RenderLadder(unittest.TestCase):
    """Rendering verdict ladder over fixture consoles (logic coverage only)."""

    def render(self, **kw):
        kw = {**GOOD, **kw}
        facts = w.parse_p0_console(console(**kw))
        return facts, w.classify_rendering(
            facts, kw.get('frames', frames_ok()),
            kw.get('snapshot', True),
            kw.get('dispmgr', DISPMGR_SUSTAINED),
            kw.get('rootfs_integrity', ROOTFS_INTEGRITY_OK))

    def test_genuine(self):
        _, v = self.render(**GOOD)
        self.assertEqual(v['verdict'], w.R_OK)
        self.assertEqual(v['missing_evidence'], [])

    def test_snapshot_not_observed_blocks_pass(self):
        _, v = self.render(snapshot=False, **GOOD)
        self.assertEqual(v['verdict'], w.R_NO_SNAPSHOT)

    def test_missing_rootfs_integrity_blocks_render_pass(self):
        _, v = self.render(rootfs_integrity=None, **GOOD)
        self.assertEqual(v['verdict'], w.R_ROOTFS)
        self.assertFalse(v['rootfs_integrity_verified'])

    def test_bridge_output_fails_even_when_everything_else_is_green(self):
        _, v = self.render(bridge_frame=True, **GOOD)
        self.assertEqual(v['verdict'], w.R_BRIDGE)

    def test_masked_wayland_is_no_compositor(self):
        _, v = self.render(
            units={},
            procs={'wayland-viv-compositor': 0, 'DispMgrDaemon': 0,
                   'SurfaceManager': 0},
            names={'com.contiautomotive.DisplayManager': False,
                   'com.contiautomotive.DisplayConfigurationService': False})
        self.assertEqual(v['verdict'], w.R_NO_COMPOSITOR)

    def test_no_multiuser(self):
        _, v = self.render(multi='unknown', **GOOD)
        self.assertEqual(v['verdict'], w.R_NO_MULTIUSER)

    def test_partial_stack(self):
        _, v = self.render(
            units={'wayland.service': 'active'},
            procs={'wayland-viv-compositor': 210, 'DispMgrDaemon': 300,
                   'SurfaceManager': 0},
            names={'com.contiautomotive.DisplayManager': True})
        self.assertEqual(v['verdict'], w.R_PARTIAL)

    def test_unowned_display_names_block(self):
        # the one confirmed well-known name (DisplayManager); unowned while
        # the procs are alive must block
        _, v = self.render(
            names={'com.contiautomotive.DisplayManager': False})
        self.assertEqual(v['verdict'], w.R_NAMES)

    def test_display_config_service_name_no_longer_required(self):
        """Regression: DisplayConfigurationService requests no well-known
        name (RE: display-config-contract.md section 2); its absence must
        not block the verdict when the confirmed name + procs are green."""
        facts = w.parse_p0_console(console(
            names={'com.contiautomotive.DisplayManager': True}, **{
                k: v for k, v in GOOD.items() if k != 'names'}))
        v = w.classify_rendering(facts, frames_ok(), True, DISPMGR_SUSTAINED,
                                 ROOTFS_INTEGRITY_OK)
        self.assertNotIn('DisplayConfigurationService', str(v['names_owned']))
        self.assertNotIn('DisplayManager name row', v['missing_evidence'])

    def test_name_only_is_not_sustained_readiness(self):
        """Regression: name ownership at one instant is not sustained
        readiness — NAC_DISPMGR samples must show the unit active."""
        _, v = self.render(dispmgr={})  # no samples at all
        self.assertEqual(v['verdict'], w.R_NOT_SUSTAINED)
        _, v = self.render(  # single active sample: needs >= 2 actives
            dispmgr={'samples': 1, 'active_states': ['active'],
                     'device_opens': set(), 'done': True})
        self.assertEqual(v['verdict'], w.R_NOT_SUSTAINED)
        _, v = self.render(  # never became active
            dispmgr={'samples': 2, 'active_states': ['activating',
                                                     'activating'],
                     'device_opens': set(), 'done': True})
        self.assertEqual(v['verdict'], w.R_NOT_SUSTAINED)
        _, v = self.render(  # active then lost: not sustained
            dispmgr={'samples': 4, 'active_states': ['activating', 'active',
                                                     'active', 'deactivating'],
                     'device_opens': set(), 'done': True})
        self.assertEqual(v['verdict'], w.R_NOT_SUSTAINED)

    def test_initial_activating_then_active_is_sustained(self):
        """Regression against the actual good runs (lead, LVDS lane): the
        unit starts 'activating' then reports 4 active samples — that IS
        sustained readiness; the previous all-active rule wrongly failed it."""
        self.assertTrue(w.dispmgr_sustained(
            {'active_states': ['activating', 'active', 'active']}))
        self.assertTrue(w.dispmgr_sustained(
            {'active_states': ['activating', 'active', 'active',
                               'active', 'active']}))
        self.assertTrue(w.dispmgr_sustained(
            {'active_states': ['active', 'active']}))
        self.assertIsNone(w.dispmgr_sustained({}))
        self.assertFalse(w.dispmgr_sustained({'active_states': ['active']}))
        self.assertFalse(w.dispmgr_sustained(
            {'active_states': ['activating']}))

    def test_actual_good_run_console_is_sustained(self):
        """The lead's actual LVDS-lane good run (context-only /tmp trace):
        activating at 17.8 s then active at 22.9/31.5/41.3/51.7 s."""
        ev = Path('/tmp/w61-native-lvds-slot3/console.log')
        if not ev.exists():
            self.skipTest('actual run console not present on this host')
        p = w.parse_dispmgr(ev.read_text(errors='replace'))
        self.assertEqual(p['active_states'],
                         ['activating', 'active', 'active', 'active',
                          'active'])
        self.assertEqual(p['samples'], 5)
        self.assertTrue(w.dispmgr_sustained(p))

    def test_stage_timeline_records_transitions_with_wall_time(self):
        tl = []
        w.stage_transition(tl, {'marker': 'NAC_FULLOS_PREPARE_DONE',
                                'line': 'x'}, 18.6)
        w.stage_transition(tl, {'marker': 'NAC_FULLOS_PREPARE_DONE',
                                'line': 'x'}, 20.0)  # same stage: no entry
        w.stage_transition(tl, {'marker': 'NAC_FULLOS_NET_READY',
                                'line': 'y'}, 21.2)
        self.assertEqual([t['marker'] for t in tl],
                         ['NAC_FULLOS_PREPARE_DONE', 'NAC_FULLOS_NET_READY'])
        self.assertEqual(tl[1]['at_s'], 21.2)

    def test_dispmgr_sustained_samples_with_open_fds_pass_gate(self):
        dispmgr = {'samples': 3, 'active_states': ['active', 'active',
                                                   'active'],
                   'device_opens': {'/dev/fb0'}, 'done': True}
        _, v = self.render(dispmgr=dispmgr)
        self.assertEqual(v['verdict'], w.R_OK)
        self.assertEqual(v['dispmgr_device_opens'], ['/dev/fb0'])

    def test_uniform_white_frame_rejected(self):
        """Regression: a blank 0xff fill is lit and full-size but is NOT
        UI compositing."""
        frames = frames_ok()
        frames[0]['uniform_white'] = True
        _, v = self.render(frames=frames)
        self.assertEqual(v['verdict'], w.R_UNIFORM)
        self.assertEqual(v['frames_uniform_white'], ['f0'])

    def test_parse_dispmgr_samples(self):
        text = ('NAC_DISPMGR_SAMPLE uptime=12.34\n'
                'NAC_DISPMGR_UNIT MainPID=1500\n'
                'NAC_DISPMGR_UNIT ActiveState=active\n'
                'NAC_DISPMGR_BUS name=DisplayManager owner=1\n'
                'NAC_DISPMGR_OPEN pid=1500 fd=3 path=/dev/fb0\n'
                'NAC_DISPMGR_SAMPLE uptime=19.34\n'
                'NAC_DISPMGR_UNIT ActiveState=active\n'
                'NAC_DISPMGR_BUS name=DisplayConfigurationService owner=0\n'
                'NAC_DISPMGR_DONE\n')
        p = w.parse_dispmgr(text)
        self.assertEqual(p['samples'], 2)
        self.assertEqual(p['active_states'], ['active', 'active'])
        self.assertEqual(p['bus_names'].get('DisplayManager'), '1')
        self.assertEqual(p['bus_names'].get('DisplayConfigurationService'),
                         '0')  # observed, NOT required by the verdict
        self.assertEqual(p['device_opens'], {'/dev/fb0'})
        self.assertTrue(p['done'])
        self.assertTrue(w.dispmgr_sustained(p))
        self.assertFalse(w.frame_uniform_white(
            b'P6\n2 1\n255\n' + b'\x00\x00\x00\xff\xff\xff'))

    def test_known_failed_units_do_not_gate(self):
        _, v = self.render(
            failed=['bluetooth.service', 'conn_recovery@bluetooth.service'])
        self.assertEqual(v['verdict'], w.R_OK)
        self.assertEqual(v['unexpected_failed_units'], [])

    def test_unexpected_failed_units_block(self):
        _, v = self.render(failed=['wayland.service'])
        self.assertEqual(v['verdict'], w.R_FAILED_UNITS)

    def test_dark_scanout_is_not_a_pass(self):
        _, v = self.render(frames=frames_ok(lit=0))
        self.assertEqual(v['verdict'], w.R_DIMENSIONS)

    def test_wrong_dimensions_block(self):
        _, v = self.render(frames=frames_ok(w_=1280, h=480))
        self.assertEqual(v['verdict'], w.R_DIMENSIONS)

    def test_no_frames_block(self):
        _, v = self.render(frames=[])
        self.assertEqual(v['verdict'], w.R_DIMENSIONS)

    def test_no_report(self):
        _, v = self.render(report_done=False)
        self.assertEqual(v['verdict'], w.R_NO_REPORT)

    def test_missing_wayland_row_is_recorded(self):
        facts = w.parse_p0_console(console(
            procs={'DispMgrDaemon': 300, 'SurfaceManager': 310},
            names={'com.contiautomotive.DisplayManager': True}))
        v = w.classify_rendering(facts, frames_ok(), True)
        self.assertIn('wayland.service unit row', v['missing_evidence'])


class InputVerdict(unittest.TestCase):
    def test_causal_with_delivery(self):
        f = w.parse_p0_console(console(**GOOD))
        i = w.classify_input(f, measured=True, causal=True, qmp_errors=[])
        self.assertEqual(i['verdict'], w.I_CAUSAL)

    def test_causal_without_tablet_delivery_is_no_claim(self):
        f = w.parse_p0_console(console(tablet_bind=False, **GOOD))
        i = w.classify_input(f, measured=True, causal=True, qmp_errors=[])
        self.assertEqual(i['verdict'], w.I_NO_CLAIM)

    def test_not_causal_is_no_claim(self):
        f = w.parse_p0_console(console(**GOOD))
        i = w.classify_input(f, measured=True, causal=False, qmp_errors=[])
        self.assertEqual(i['verdict'], w.I_NO_CLAIM)

    def test_unmeasured_is_not_measured(self):
        f = w.parse_p0_console(console(**GOOD))
        i = w.classify_input(f, measured=False, causal=None,
                             qmp_errors=['boom'])
        self.assertEqual(i['verdict'], w.I_NOT_MEASURED)
        self.assertEqual(i['qmp_errors'], ['boom'])


class DiagSchedule(unittest.TestCase):
    """Periodic raw framebuffer snapshots while the report may stall."""

    def test_first_snapshot_immediate_then_periodic_then_bounded(self):
        self.assertEqual(w.next_diag_time(0, 100.0), 100.0)     # immediate
        self.assertEqual(w.next_diag_time(1, 100.0),
                         100.0 + w.DIAG_POLL_S)
        self.assertEqual(w.next_diag_time(5, 100.0),
                         100.0 + 5 * w.DIAG_POLL_S)
        self.assertIsNone(w.next_diag_time(w.DIAG_MAX_FRAMES, 100.0))
        self.assertIsNone(w.next_diag_time(w.DIAG_MAX_FRAMES + 4, 100.0))


class TabletIndex(unittest.TestCase):
    """The A/B flips the tablet's evdev index: input0 without LVDS,
    input3 with LVDS (gesture devices take input0/1/2). Bind alone is
    capability evidence, distinct from event delivery."""

    def test_input0_without_lvds(self):
        f = w.parse_p0_console(
            'input: QEMU QEMU USB Tablet as /devices/soc0/soc.1/2100000.aips'
            '-bus/2184600.usb/ci_hdrc.2/usb3/3-1/3-1:1.0/input/input0')
        self.assertEqual(f['tablet_device_index'], 0)

    def test_input3_with_lvds(self):
        f = w.parse_p0_console(
            'input: QEMU QEMU USB Tablet as /devices/soc0/soc.1/2100000.aips'
            '-bus/2184600.usb/ci_hdrc.2/usb3/3-1/3-1:1.0/input/input3')
        self.assertEqual(f['tablet_device_index'], 3)

    def test_unbound_is_none(self):
        self.assertIsNone(
            w.parse_p0_console('no tablet here')['tablet_device_index'])

    def test_delivery_kept_distinct_from_bind(self):
        f = w.parse_p0_console(
            'input: QEMU QEMU USB Tablet as /x/input/input3\n'
            'hid-generic 0003:0627:0001: USB HID v0.01 Mouse '
            '[QEMU QEMU USB Tablet]')
        i = w.classify_input(f, measured=True, causal=False, qmp_errors=[])
        self.assertTrue(i['delivery_evidence']['kernel_bind'])
        self.assertEqual(i['delivery_evidence']['tablet_device_index'], 3)
        # measured but zero-delta: causal=false stays no-claim — bind is
        # NOT delivery
        self.assertEqual(i['verdict'], w.I_NO_CLAIM)
        i = w.classify_input(f, measured=True, causal=True, qmp_errors=[])
        self.assertEqual(i['verdict'], w.I_CAUSAL)

    def test_actual_lvds_console_uses_input3(self):
        ev = Path('/tmp/w61-native-lvds-slot3/console.log')
        if not ev.exists():
            self.skipTest('actual run console not present on this host')
        f = w.parse_p0_console(ev.read_text(errors='replace'))
        self.assertEqual(f['tablet_device_index'], 3)

    def test_actual_lvds_off_console_uses_input0(self):
        ev = Path('/tmp/w61-lvds-off-slot4/console.log')
        if not ev.exists():
            self.skipTest('actual run console not present on this host')
        f = w.parse_p0_console(ev.read_text(errors='replace'))
        self.assertEqual(f['tablet_device_index'], 0)


class HmiBlockerObservation(unittest.TestCase):
    """The HMI app unit dies with status=127 after its wayland client
    disconnects; the broker then never leaves its HMI wait loop, which
    blocks nac-report.service (After=nac-broker.service). Observation
    only — the loader diagnosis is the runtime worker's."""

    def test_status_127_lines_recorded(self):
        text = ('[FAILED] Failed to start NAC HMI application.\n'
                "ovip-sys-hmi-uifwkappprocess.service: main process exited, "
                "code=exited, status=127/NOTFOUND\n")
        f = w.parse_p0_console(text)
        self.assertEqual(len(f['hmi_status_127']), 1)
        self.assertIn('status=127', f['hmi_status_127'][0])

    def test_broker_hmi_wait_line_recorded_when_printed(self):
        f = w.parse_p0_console(
            'NAC_FULLOS_BROKER_HMI hmi=0 internal_service=0 wait=240s\n')
        self.assertIn('wait=240s', f['broker_hmi_wait'])

    def test_no_blocker_evidence_is_explicit(self):
        f = w.parse_p0_console('nothing here\n')
        self.assertEqual(f['hmi_status_127'], [])
        self.assertIsNone(f['broker_hmi_wait'])


class LastConfirmedStage(unittest.TestCase):
    def test_latest_marker_by_position_wins(self):
        text = ('mxsfb 2400000.lcdif: initialized\n'
                'NAC_FULLOS_PREPARE_DONE\n'
                'later unrelated noise\n'
                'NAC_FULLOS_NET_READY')
        s = w.last_confirmed_stage(text)
        self.assertEqual(s['marker'], 'NAC_FULLOS_NET_READY')
        self.assertEqual(s['line'], 'NAC_FULLOS_NET_READY')

    def test_order_is_positional_not_semantic(self):
        # a staged report.sh that prints REPORT_BEGIN early and later
        # sections afterwards: the last POSITION is the confirmed stage
        text = ('NAC_FULLOS_REPORT_BEGIN\n'
                'NAC_FULLOS_HMI_ASSETS_DONE\n'
                'NAC_FULLOS_HMIAFKW_STATE internal=0')
        s = w.last_confirmed_stage(text)
        self.assertEqual(s['marker'], 'NAC_FULLOS_HMI_ASSETS_DONE')

    def test_no_marker(self):
        self.assertIsNone(w.last_confirmed_stage('nothing here'))

    def test_led_run_stall_context(self):
        # real Slot 3 audit context shape: report mid-flight, deadline cut
        text = ('NAC_FULLOS_STAGE_DONE\n'
                'NAC_FULLOS_PREPARE_DONE\n'
                'NAC_FULLOS_NET_READY\n'
                'NAC_MOCK_CARINFO_SIGNAL member=SystemTimeUpdated')
        s = w.last_confirmed_stage(text)
        self.assertEqual(s['marker'], 'NAC_FULLOS_NET_READY')


class ReportStall(unittest.TestCase):
    """Guest report-stall trigger evidence (isolated from the bus-name
    correction): bounded report.sh waits name WHY the report is missing."""

    def test_serially_stacked_waits_are_parsed(self):
        text = ('NAC_MOCK_NET_ENV_READY xvfb=0 net=1 wait=240s\n'
                'NAC_FULLOS_BROKER_MASTER owner=0 wait=240s\n'
                'NAC_FULLOS_REPORT_WAIT master_nsm_attempts=12 waited=60s\n')
        r = w.parse_report_waits(text)
        self.assertEqual(r['n_waits'], 3)
        self.assertEqual(r['max_wait_s'], 240)
        self.assertTrue(all(l.startswith('NAC_') for l in r['lines']))

    def test_no_waits(self):
        r = w.parse_report_waits('NAC_FULLOS_REPORT_DONE\n')
        self.assertEqual(r, {'lines': [], 'max_wait_s': None, 'n_waits': 0})

    def test_trigger_shape_matches_committed_slot2_evidence(self):
        ev = (ROOT / 'evidence/p0-native-w61-slot2/console.log')
        if not ev.exists():
            self.skipTest('slot2 audit evidence not in this worktree')
        r = w.parse_report_waits(ev.read_text(errors='replace'))
        # the committed 300 s run stalled with the broker master wait bound
        # recorded: owner=0 wait=240s — the trigger report.sh never passed
        self.assertGreaterEqual(r['n_waits'], 1)
        self.assertIsNotNone(r['max_wait_s'])


class InterruptedDurability(unittest.TestCase):
    """Durable partial JSON keeps explicit unmeasured verdicts (exec
    session disappeared / SIGTERM)."""

    def base_result(self):
        return {'finalized': True, 'pass': True, 'cleanup': {}}

    def test_interrupted_marks_explicit_unmeasured(self):
        r = w.mark_interrupted(self.base_result(), TimeoutError('gone'))
        self.assertFalse(r['finalized'])
        self.assertFalse(r['pass'])
        self.assertEqual(r['interrupted']['type'], 'TimeoutError')
        self.assertEqual(r['rendering']['verdict'], w.R_NOT_MEASURED)
        self.assertEqual(r['input']['verdict'], w.I_NOT_MEASURED)

    def test_measured_phases_survive_an_interrupt(self):
        r = self.base_result()
        r['input'] = {'verdict': w.I_CAUSAL}
        w.mark_interrupted(r, KeyboardInterrupt())
        self.assertEqual(r['input']['verdict'], w.I_CAUSAL)
        self.assertEqual(r['rendering']['verdict'], w.R_NOT_MEASURED)

    def test_cleanup_stays_unverified_until_checked(self):
        r = w.mark_interrupted(self.base_result(), RuntimeError('x'))
        self.assertIsNone(r['cleanup']['verified_no_descendants'])

    def test_atomic_write_leaves_no_tmp_and_round_trips(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'result.json'
            w.atomic_write_json(p, {'a': 1})
            self.assertEqual(list(Path(tmp).iterdir()), [p])
            self.assertEqual(w.json.loads(p.read_text()), {'a': 1})
            w.atomic_write_json(p, {'a': 2})  # replace over existing
            self.assertEqual(w.json.loads(p.read_text()), {'a': 2})


class LockSafety(unittest.TestCase):
    """The witness never touches gate locks or other lanes' QEMUs."""

    def test_source_never_removes_gate_locks(self):
        src = (ROOT / 'tools/native_p0_witness.py').read_text()
        for banned in ('rmtree', 'os.rmdir', 'shutil.'):
            self.assertNotIn(banned, src)

    def test_descendants_are_ancestry_scoped(self):
        # a synthetic ps table: only the run's own chain is returned; an
        # unrelated lane QEMU whose ancestry leads elsewhere never matches
        rows = [
            (10, 1, '/bin/sh'),
            (20, 10, 'qemu-system-arm -M sabrelite'),   # own chain (10)
            (21, 2, 'qemu-system-arm -M other-lane'),   # foreign (root 2)
            (30, 20, 'child-of-own-qemu'),
        ]

        def fake_descendants(root_pid, table):
            rmap = {pid: ppid for pid, ppid, _ in table}
            found = []
            for pid, ppid, argv in table:
                if 'qemu-system-arm' not in argv:
                    continue
                walk, depth = ppid, 0
                while walk in rmap and depth < 64:
                    if walk == root_pid:
                        found.append(pid)
                        break
                    walk = rmap[walk]
                    depth += 1
            return found

        self.assertEqual(fake_descendants(10, rows), [20])
        self.assertNotIn(21, fake_descendants(10, rows))


class CleanupVerification(unittest.TestCase):
    def run_after_launcher_exit(self, survivors=(), ps_status=0):
        launcher_pid = 999991
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = root / 'result'
            rootfs = root / 'rootfs-sd.img'
            rootfs.write_bytes(b'fixture')
            socket_dir = root / 'socket'
            socket_dir.mkdir()
            qemu = 'qemu-system-arm -M sabrelite'
            private_arg = f' -qmp unix:{socket_dir}/q.sock,server=on,wait=off'
            # Survivors have lost their launcher ancestry. The foreign guest
            # has neither this run's group nor its private QMP argument.
            rows = [(os.getpid(), 1, os.getpgrp(), 'S', 'witness-fixture'),
                    (999992, 1, 999992, 'S', 'qemu-system-arm -qmp unix:/other/q.sock')]
            rows.extend((pid, 1, pgid, stat, qemu + (private_arg if private_qmp else ''))
                        for pid, pgid, stat, private_qmp in survivors)

            def ps(args, **kwargs):
                if args[-1] == 'pid=,ppid=,command=':
                    output = ''.join(f'{pid} {ppid} {argv}\n'
                                     for pid, ppid, _, _, argv in rows)
                    return subprocess.CompletedProcess(args, 0, output.encode())
                self.assertEqual(args[-1], 'pid=,pgid=,stat=,command=')
                output = ''.join(f'{pid} {pgid} {stat} {argv}\n'
                                 for pid, _, pgid, stat, argv in rows)
                return subprocess.CompletedProcess(args, ps_status, output)

            proc = mock.Mock(pid=launcher_pid, stdout=io.BytesIO())
            proc.poll.return_value = 0
            with mock.patch.object(sys, 'argv', ['w', '--out', str(out)]), \
                    mock.patch.dict(os.environ, NAC_QEMU_GATE_HELD='1', clear=True), \
                    mock.patch.object(w.tempfile, 'mkdtemp', return_value=str(socket_dir)), \
                    mock.patch.object(w, '_find_rootfs_path', return_value=rootfs), \
                    mock.patch.object(w.subprocess, 'Popen', return_value=proc), \
                    mock.patch.object(w.subprocess, 'run', side_effect=ps), \
                    mock.patch.object(w.os, 'killpg') as killpg, \
                    mock.patch.object(w.os, 'kill') as kill, \
                    mock.patch.object(w.signal, 'signal'), redirect_stdout(io.StringIO()):
                self.assertEqual(w.main(), 1)
            killpg.assert_not_called()
            kill.assert_not_called()
            return json.loads((out / 'result.json').read_text())['cleanup']

    def test_reparented_group_member_blocks_cleanup(self):
        cleanup = self.run_after_launcher_exit([(999993, 999991, 'S', False)])
        self.assertIs(cleanup['verified_no_descendants'], False)
        self.assertEqual(cleanup['remaining_pids'], [999993])

    def test_run_qmp_argument_blocks_cleanup_even_outside_original_group(self):
        cleanup = self.run_after_launcher_exit([(999993, 999993, 'S', True)])
        self.assertIs(cleanup['verified_no_descendants'], False)
        self.assertEqual(cleanup['remaining_pids'], [999993])

    def test_foreign_lane_and_dead_group_members_do_not_block_cleanup(self):
        cleanup = self.run_after_launcher_exit([(999993, 999991, 'Z', False)])
        self.assertIs(cleanup['verified_no_descendants'], True)

    def test_failed_process_scan_does_not_verify_cleanup(self):
        cleanup = self.run_after_launcher_exit(ps_status=1)
        self.assertIs(cleanup['verified_no_descendants'], False)


class DiffPixels(unittest.TestCase):
    def check_frames(self, left, right, count, box=None):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / 'a', Path(tmp) / 'b'
            a.write_bytes(left)
            b.write_bytes(right)
            self.assertEqual(w.diff_pixels(a, b), count)
            self.assertEqual(w.diff_bbox(a, b), box)

    def test_native_scanout(self):
        header = b'P6\n1920 720\n255\n'
        self.assertEqual(len(header), 16)
        frame = header + bytes(1920 * 720 * 3)
        self.check_frames(frame, frame[:-3] + b'RGB', 1, [1919, 719, 1920, 720])
        # Blue of one pixel and red of its neighbour share a file-aligned triple.
        self.check_frames(frame, header + b'\0\0BR' + frame[20:], 2, [0, 0, 2, 1])

    def test_comments_and_binary_whitespace(self):
        a = b'P6\n2 1\n255\n'
        b = b'P6\n# capture\n2 # width\n1\n255\n'
        pixels = b'\n #RGB'
        self.check_frames(a + pixels, b + pixels, 0)
        self.check_frames(a + pixels, b + b' #\nRGB', 1, [0, 0, 1, 1])

    def test_crlf_raster_boundary(self):
        from frame_provenance import decode_ppm
        lf = b'P6\n2 1\n255\n'
        crlf = lf.replace(b'\n', b'\r\n')
        for first in b' \t\r\n\v\f#':
            with self.subTest(first=first):
                pixels = bytes([first]) + b'# RGB'
                frame = crlf + pixels
                self.assertEqual(w._p6_frame(frame), (2, 1, decode_ppm(frame).rgb))
                self.check_frames(lf + pixels, frame, 0)
                self.check_frames(frame, lf + b'X' + pixels[1:], 1, [0, 0, 1, 1])

    def test_crlf_ambiguity(self):
        cr = b'P6\n2 1\n255\r'
        self.check_frames(cr + b'#abcde', cr + b'#abcde', 0)
        # Bare CR plus LF sample or truncated CRLF frame.
        ambiguous = cr + b'\nabcde'
        self.check_frames(ambiguous, ambiguous, -1)
        extra = cr + b'\nabcdefg'
        self.check_frames(extra, extra, -1)

    def test_incomparable(self):
        valid = b'P6\n2 1\n255\nabcdef'
        self.check_frames(valid, valid.replace(b'2 1', b'1 2'), -1)
        for bad in (valid[:-1], valid + b'x', valid.replace(b'255', b'256'),
                    valid.replace(b'P6', b'P3'), b'P6\n0 1\n255\n', b'P6\n#'):
            with self.subTest(bad=bad):
                self.check_frames(bad, bad, -1)

    def test_identical_and_different(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / 'a.ppm', Path(tmp) / 'b.ppm'
            a.write_bytes(b'P6\n2 1\n255\n' + b'\x00\x00\x00' * 2)
            b.write_bytes(b'P6\n2 1\n255\n' + b'\x00\x00\x00' + b'\xff\x00\x00')
            self.assertEqual(w.diff_pixels(a, a), 0)
            self.assertEqual(w.diff_pixels(a, b), 1)
            c = Path(tmp) / 'c.ppm'
            c.write_bytes(b'P6\n1 1\n255\n\x00\x00\x00')
            self.assertEqual(w.diff_pixels(a, c), -1)


class PointerProbe(unittest.TestCase):
    """W66 regression: probe-1 diffs against control-3, never pre-1.

    W65 false positive (slot 3): pre-1/pre-2 were lit (nonblack=338224),
    pre-3, control-1..3, probe-1 and post-1..3 were ALL black, yet the
    witness reported pointer_probe delta_px=338600 / pointer-visible
    because the probe was diffed against the first baseline frame.
    """

    def _frame(self, tmp, tag, lit):
        p = Path(tmp) / f'{tag}.ppm'
        p.write_bytes(b'P6\n16 1\n255\n' + b'\xff\xff\xff' * lit +
                      b'\x00\x00\x00' * (16 - lit))
        return {'tag': tag, 'path': str(p)}

    def test_preceding_frame_prefers_the_last_control_frame(self):
        pre1, pre3 = {'tag': 'pre-1'}, {'tag': 'pre-3'}
        ctl1, ctl3 = {'tag': 'control-1'}, {'tag': 'control-3'}
        self.assertIs(w.preceding_frame([pre1, pre3], [ctl1, ctl3]), ctl3)
        # no control frames landed: the LAST baseline frame, never pre-1
        self.assertIs(w.preceding_frame([pre1, pre3], []), pre3)
        self.assertIsNone(w.preceding_frame([], []))
        self.assertIsNone(w.preceding_frame(None, None))

    def test_black_probe_after_black_control_is_no_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            pre1 = self._frame(tmp, 'pre-1', 16)    # lit, like W65 pre-1
            ctl3 = self._frame(tmp, 'control-3', 0)  # black, like W65
            probe = self._frame(tmp, 'probe-1', 0)   # black, like W65
            # the old buggy comparison WOULD have claimed a visible move
            self.assertGreater(w.diff_pixels(pre1['path'], probe['path']), 0)
            got = w.build_pointer_probe(ctl3, probe, 1809, 141)
            self.assertEqual(got['baseline_tag'], 'control-3')
            self.assertEqual(got['delta_px'], 0)
            self.assertEqual(got['verdict'], 'no-change')

    def test_visible_probe_diffs_strictly_against_control(self):
        with tempfile.TemporaryDirectory() as tmp:
            ctl3 = self._frame(tmp, 'control-3', 0)
            probe = self._frame(tmp, 'probe-1', 1)  # one pixel moved on
            got = w.build_pointer_probe(ctl3, probe, 960, 360)
            self.assertEqual(got['baseline_tag'], 'control-3')
            self.assertEqual(got['delta_px'], 1)
            self.assertEqual(got['verdict'], 'pointer-visible')
            self.assertEqual(got['from_px'], [960, 360])
            self.assertEqual(got['to_px'], [w.POINTER_PROBE_X, w.POINTER_PROBE_Y])

    def test_probe_no_change_does_not_claim_non_delivery_on_touch(self):
        """W68: hover emits nothing on a wl_touch-only seat (the MT bridge
        emits only on press), so 'no-change' + the old wording ('no
        compositor-owned pointer yet') falsely read as non-delivery. The
        detail must name the touch-seat expectation instead."""
        with tempfile.TemporaryDirectory() as tmp:
            ctl3 = self._frame(tmp, 'control-3', 0)
            probe = self._frame(tmp, 'probe-1', 0)
            got = w.build_pointer_probe(ctl3, probe, 109, 142)
            self.assertEqual(got['verdict'], 'no-change')
            self.assertIn('wl_touch', got['detail'])
            self.assertIn('does not prove', got['detail'])

    def test_probe_wiring_uses_the_preceding_frame(self):
        src = (ROOT / 'tools/native_p0_witness.py').read_text()
        self.assertIn('preceding_frame(base, control)', src)
        self.assertIn('build_pointer_probe(', src)
        self.assertNotIn("diff_pixels(base[0]['path'], probe_frame['path'])",
                         src)


class GateRefusal(unittest.TestCase):
    def test_refuses_without_gate_env(self):
        env = dict(os.environ)
        env.pop('NAC_QEMU_GATE_HELD', None)
        r = subprocess.run(
            [sys.executable, str(ROOT / 'tools/native_p0_witness.py'),
             '--out', '/tmp/nac-p0-must-not-exist'],
            env=env, capture_output=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn(b'qemu_gate.sh', r.stdout + r.stderr)
        self.assertFalse(Path('/tmp/nac-p0-must-not-exist').exists())


class RunScriptContract(unittest.TestCase):
    def test_snapshot_on_preserved(self):
        script = (ROOT / 'run-native-qemu.sh').read_text()
        self.assertIn('format=raw,snapshot=on', script)

    def test_qmp_passthrough_supported(self):
        script = (ROOT / 'run-native-qemu.sh').read_text()
        self.assertIn('NAC_NATIVE_QMP', script)

    def test_native_qemu_binary_has_input_send_event(self):
        """The lead's QEMU must accept input-send-event (offline string check)."""
        exe = Path.home() / 'nac-qemu-native' / 'qemu-system-arm'
        if not exe.exists():
            self.skipTest('native QEMU not present on this host')
        self.assertIn(b'input-send-event', exe.read_bytes())

    def test_baseline_fb0_evidence_classifies_not_pass(self):
        """Regression against the REAL committed Slot 2 console (45ec615e).

        The fb0-lit baseline boots the HMI through the fb0
        libNacStreamBridge.so build with wayland.service masked and no
        NAC_FULLOS_REPORT_DONE inside its 180 s deadline; the witness must
        classify it as NOT a genuine-compositing pass. This proves the
        classification against real evidence bytes, not only fixtures.
        """
        ev = ROOT / 'evidence/native-stock-os-fb0-2026-12-12-slot2/console.log'
        if not ev.exists():
            self.skipTest('baseline evidence not present in this worktree')
        f = w.parse_p0_console(ev.read_text(errors='replace'))
        self.assertTrue(f['bridge_frame'])
        self.assertNotEqual(f['units'].get('wayland.service'), 'active')
        v = w.classify_rendering(f, frames_ok(), snapshot_observed=True)
        self.assertIn(v['verdict'], (w.R_NO_REPORT, w.R_BRIDGE))
        self.assertNotEqual(v['verdict'], w.R_OK)


class ReportWatchAndFrameSelectionTests(unittest.TestCase):
    def test_parse_report_watch_synthetic(self):
        sample = '\n'.join([
            'NAC_REPORTWATCH_SAMPLE uptime=44.93',
            'NAC_REPORTWATCH_REPORT ActiveState=inactive',
            'NAC_REPORTWATCH_REPORT SubState=dead',
            'NAC_REPORTWATCH_REPORT Job=42',
            'NAC_REPORTWATCH_REPORT ConditionResult=no',
            'NAC_REPORTWATCH_REPORT After=nac-broker.service,'
            'nac-prepare.service',
            'NAC_REPORTWATCH_TIMER ActiveState=active',
            'NAC_REPORTWATCH_TIMER SubState=waiting',
            'NAC_REPORTWATCH_TIMER Triggers=nac-report.service',
            'NAC_REPORTWATCH_BROKER ActiveState=activating',
            'NAC_REPORTWATCH_BROKER SubState=start',
            'NAC_REPORTWATCH_HMIUNIT ActiveState=failed',
            'NAC_REPORTWATCH_HMIUNIT Result=exit-code',
            'NAC_REPORTWATCH_MULTIUSER state=active',
        ])
        rw = w.parse_report_watch(sample)
        self.assertEqual(rw['samples'], 1)
        self.assertEqual(rw['latest']['report']['ActiveState'], 'inactive')
        self.assertEqual(rw['latest']['report']['Job'], '42')
        self.assertEqual(rw['latest']['report']['ConditionResult'], 'no')
        self.assertEqual(rw['latest']['report']['After'],
                         'nac-broker.service,nac-prepare.service')
        self.assertEqual(rw['latest']['timer']['SubState'], 'waiting')
        self.assertEqual(rw['latest']['timer']['Triggers'],
                         'nac-report.service')
        self.assertEqual(rw['latest']['broker']['ActiveState'], 'activating')
        self.assertEqual(rw['latest']['hmiunit']['ActiveState'], 'failed')
        self.assertEqual(rw['latest']['multiuser'], 'active')

    def test_parse_report_watch_actual_whitefix_console(self):
        p = Path('/tmp/w61-whitefix-slot3/console.log')
        if not p.exists():
            self.skipTest('/tmp/w61-whitefix-slot3/console.log not present')
        rw = w.parse_report_watch(p.read_text(errors='replace'))
        self.assertGreaterEqual(rw['samples'], 4)
        self.assertEqual(rw['latest']['report']['ActiveState'], 'inactive')
        self.assertEqual(rw['latest']['broker']['ActiveState'], 'activating')
        self.assertEqual(rw['latest']['hmiunit']['ActiveState'], 'failed')
        self.assertEqual(rw['latest']['multiuser'], 'active')

    def test_find_first_genuine_ui_frame(self):
        frames = [
            {'tag': 'diag-01', 'path': '/tmp/diag-01.png', 'png_path': '/tmp/diag-01.png',
             'w': 640, 'h': 480, 'nonblack': 1044, 'uniform_white': False, 'pre_report': True},
            {'tag': 'pre-1', 'path': '/tmp/pre-1.png', 'png_path': '/tmp/pre-1.png',
             'w': 1920, 'h': 720, 'nonblack': 0, 'uniform_white': False, 'pre_report': False},
            {'tag': 'pre-2', 'path': '/tmp/pre-2.png', 'png_path': '/tmp/pre-2.png',
             'w': 1920, 'h': 720, 'nonblack': 1382400, 'uniform_white': True, 'pre_report': False},
            {'tag': 'pre-3', 'path': '/tmp/pre-3.png', 'png_path': '/tmp/pre-3.png',
             'w': 1920, 'h': 720, 'nonblack': 412000, 'uniform_white': False, 'pre_report': False},
        ]
        best = w.find_first_genuine_ui_frame(frames)
        self.assertIsNotNone(best)
        self.assertEqual(best['tag'], 'pre-3')
        self.assertEqual(best['png_path'], '/tmp/pre-3.png')
        self.assertEqual(best['nonblack'], 412000)

    def test_classify_rendering_ignores_early_640x480_diag_when_post_report_ok(self):
        facts = w.parse_p0_console(console(**GOOD))
        frames = [
            {'tag': 'diag-01', 'w': 640, 'h': 480, 'nonblack': 1044,
             'uniform_white': False, 'pre_report': True},
        ] + [dict(f, pre_report=False) for f in frames_ok()]
        v = w.classify_rendering(facts, frames, True, DISPMGR_SUSTAINED,
                                 ROOTFS_INTEGRITY_OK)
        self.assertEqual(v['verdict'], w.R_OK)
        self.assertTrue(v['frames_exact_dims'])
        self.assertTrue(v['frames_lit'])


class RootfsIntegrity(unittest.TestCase):
    def test_launcher_asset_fallback_matches_native_script(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / 'checkout'
            home = Path(td) / 'home'
            fallback = home / 'Documents/peugeot'
            expected = (fallback / 'firmware/w4-44.07.33.32/emulator/images'
                        / 'rootfs-sd.img')
            expected.parent.mkdir(parents=True)
            expected.write_bytes(b'rootfs')
            root.mkdir()
            with mock.patch.object(w, 'ROOT', root), mock.patch.dict(
                    os.environ,
                    {'HOME': str(home), 'NAC_ASSETS': ''}, clear=True):
                self.assertEqual(w._find_rootfs_path(), expected.resolve())

    def test_explicit_assets_do_not_fall_back_to_checkout(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / 'checkout'
            explicit = Path(td) / 'assets'
            root_firmware = root / 'firmware'
            root_firmware.mkdir(parents=True)
            expected = (root_firmware / 'w4-44.07.33.32/emulator/images'
                        / 'rootfs-sd.img')
            expected.parent.mkdir(parents=True)
            expected.write_bytes(b'wrong image')
            with mock.patch.object(w, 'ROOT', root), mock.patch.dict(
                    os.environ,
                    {'HOME': td, 'NAC_ASSETS': str(explicit)}, clear=True):
                self.assertIsNone(w._find_rootfs_path())

    def test_observed_rootfs_drive_requires_path_id_format_and_snapshot(self):
        with tempfile.TemporaryDirectory() as td:
            rootfs = Path(td) / 'root fs.img'
            rootfs.write_bytes(b'firmware')
            (Path(td) / 'other.img').write_bytes(b'other')
            argv = (f'qemu-system-arm -drive file={rootfs},if=none,id=nacroot,'
                    'format=raw,snapshot=on -device sd-card,drive=nacroot,'
                    f'bus=sd-bus -drive file={td}/other.img,'
                    'if=none,id=extra,format=raw,snapshot=on')
            drive = w.inspect_rootfs_drive(argv, rootfs)
            self.assertTrue(drive['path_match'])
            self.assertTrue(drive['snapshot_on'])
            self.assertTrue(drive['sd_device_attached'])
            self.assertTrue(drive['verified'])
            self.assertEqual(drive['id'], 'nacroot')
            self.assertEqual(drive['format'], 'raw')

    def test_snapshot_on_on_another_drive_does_not_prove_rootfs_snapshot(self):
        with tempfile.TemporaryDirectory() as td:
            rootfs = Path(td) / 'rootfs.img'
            rootfs.write_bytes(b'firmware')
            argv = ('qemu-system-arm -drive file=/tmp/other.img,if=none,'
                    'id=nacroot,format=raw,snapshot=on '
                    '-device sd-card,drive=nacroot,bus=sd-bus')
            drive = w.inspect_rootfs_drive(argv, rootfs)
            self.assertFalse(drive['path_match'])
            self.assertFalse(drive['snapshot_on'])
            self.assertFalse(drive['verified'])
            integrity = w.assess_rootfs_integrity(
                rootfs, 'a' * 64, 'a' * 64, argv)
            self.assertFalse(integrity['verified'])
            facts = w.parse_p0_console(console(**GOOD))
            verdict = w.classify_rendering(
                facts, frames_ok(), drive['snapshot_on'], DISPMGR_SUSTAINED,
                integrity)
            self.assertNotEqual(verdict['verdict'], w.R_OK)

    def test_drive_identity_and_stable_independent_hash_are_both_required(self):
        with tempfile.TemporaryDirectory() as td:
            rootfs = Path(td) / 'rootfs.img'
            rootfs.write_bytes(b'firmware')
            argv = (f'qemu-system-arm -drive file={rootfs},if=none,id=nacroot,'
                    'format=raw,snapshot=on '
                    '-device sd-card,drive=nacroot,bus=sd-bus')
            before = w.sha256(rootfs)
            stable = w.assess_rootfs_integrity(
                rootfs, before, before, argv)
            rootfs.write_bytes(b'changed firmware')
            after = w.sha256(rootfs)
            changed = w.assess_rootfs_integrity(
                rootfs, before, after, argv)
            missing = w.assess_rootfs_integrity(
                rootfs, None, after, argv)
            facts = w.parse_p0_console(console(**GOOD))
            changed_verdict = w.classify_rendering(
                facts, frames_ok(), True, DISPMGR_SUSTAINED, changed)
            self.assertTrue(stable['verified'])
            self.assertFalse(changed['verified'])
            self.assertFalse(missing['verified'])
            self.assertEqual(changed_verdict['verdict'], w.R_ROOTFS)

    def test_launcher_storage_ambiguities(self):
        with tempfile.TemporaryDirectory() as td, mock.patch.object(w, 'ROOT', Path(td)):
            root = Path(td) / 'root.img'
            root.write_bytes(b'base')
            (Path(td) / 'alias').hardlink_to(root)
            (Path(td) / 'extra').touch()
            drive = '-drive file=root.img,if=none,id=nacroot,format=raw,snapshot=on'
            base = ('qemu-system-arm -M sabrelite -device loader,addr=0x1 '
                    '-append console=tty root=/dev/mmc ' + drive +
                    ' -device sd-card,drive=nacroot,bus=sd-bus -device usb-tablet,bus=usb-bus.3')
            self.assertTrue(w.inspect_rootfs_drive(base, root)['verified'])
            extra = drive.replace('root.img', 'extra')
            for bad in [
                    base + ' ' + extra,
                    base + ' ' + drive.replace('root.img', 'alias').replace('nacroot', 'alt'),
                    base + ' -drive', base + ' --drive file=alias',
                    base + ' -blockdev driver=raw', 'echo ' + base,
                    base + ' -device usb-storage,drive=nacroot',
                    base.replace('drive=nacroot', 'drive=alt,drive=nacroot'),
                    *(base.replace('file=root', key + ',file=root') for key in
                      ('snapshot=off', 'snapshot=on', 'format=qcow2', 'file=extra',
                       'id=alt', 'if=none', 'readonly', 'file.filename=extra'))]:
                with self.subTest(bad=bad):
                    self.assertFalse(w.inspect_rootfs_drive(bad, root)['verified'])

    def test_process_identity_and_socket(self):
        argv = '/bin/qemu-system-arm -qmp unix:/run/q,server=on,wait=off'
        with mock.patch.object(w.subprocess, 'run') as ps:
            ps.return_value = mock.Mock(returncode=0, stdout='qemu-system-arm')
            self.assertTrue(w.matches_process(42, argv, '/run/q'))
            self.assertFalse(w.matches_process(42, argv, '/other'))
            ps.return_value.stdout = 'sh'
            self.assertFalse(w.matches_process(42, argv, '/run/q'))

    def test_preflight_hash_failure_finalizes_without_spawn(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'out'
            with mock.patch.object(sys, 'argv', ['w', '--out', str(out)]), \
                    mock.patch.dict(os.environ, NAC_QEMU_GATE_HELD='1'), \
                    mock.patch.object(w, '_find_rootfs_path', return_value=Path(td)), \
                    mock.patch.object(subprocess, 'Popen') as spawn:
                self.assertEqual(w.main(), 1)
                spawn.assert_not_called()
            result = w.json.loads((out / 'result.json').read_text())
            self.assertTrue(result['finalized'])
            self.assertFalse(result['pass'])
            self.assertIn('before', result['rootfs_integrity']['hash_errors'])

    def test_rootfs_hash_errors_are_recorded(self):
        errors = {}
        with mock.patch.object(w, 'sha256', side_effect=OSError('read failed')):
            for phase in ('before', 'after'):
                self.assertIsNone(w.record_hash('root.img', phase, errors))
                self.assertEqual(errors[phase], 'read failed')

    def test_malformed_or_ambiguous_rootfs_drive_fails_closed(self):
        with tempfile.TemporaryDirectory() as td:
            rootfs = Path(td) / 'rootfs.img'
            rootfs.write_bytes(b'firmware')
            one_drive = (f'-drive file={rootfs},if=none,id=nacroot,'
                         'format=raw,snapshot=on '
                         '-device sd-card,drive=nacroot,bus=sd-bus')
            for argv in (None, one_drive.replace('snapshot=on', 'snapshot=off'),
                         one_drive + ' ' + one_drive,
                         one_drive.replace('drive=nacroot', 'drive=other'),
                         one_drive.replace('id=nacroot', 'id=other'),
                         one_drive.replace('format=raw', 'format=qcow2')):
                with self.subTest(argv=argv):
                    drive = w.inspect_rootfs_drive(argv, rootfs)
                    self.assertFalse(drive['verified'])

LAUNCHER = ROOT / 'run-native-qemu.sh'
HELPER = ROOT / 'emulator-rt/guest/stock-overlay/gal-shim/nac-input-seat.sh'
RULES = ROOT / 'emulator-rt/guest/stock-overlay/gal-shim/nac-input-tablet.rules'
DROPIN = ROOT / 'emulator-rt/guest/stock-overlay/gal-shim/wayland-input.conf'

# The shipped config shape (verbatim lines from
# /etc/wayland/compositor.conf of the 44.07.33.32 rootfs, trimmed to the keys
# this lane reasons about).
SHIPPED_CONF = """\
fb = /dev/fb0
xkbmap=/usr/share/wayland/evdev-pc105-de.xkm
pointer = /usr/share/wayland/blackpie.png, 3,15
# tsdev = /dev/input/event0
input[1] = /dev/input/localgestures0
input[2] = /dev/input/handwriting0
ignore-evdev = /dev/input/globalgestures0, /dev/input/keys0
output-0-geometry = 160, 90
disable-click-focus = 0
picking-alpha = 1
plugin = ivi, viv-output, xkb, screenshooter, notify
ivi-shell-gid=10579
"""


def run_helper(tmp: Path, extra_env=None, role_exists=True):
    """Execute the guest helper against a throwaway tree; returns (rc, log)."""
    pairs = {
        'NAC_INPUT_RULES_SRC': str(tmp / 'rules.src'),
        'NAC_INPUT_RULES_DIR': str(tmp / 'rules.d'),
        'NAC_INPUT_SRC': str(tmp / 'shipped.conf'),
        'NAC_INPUT_DIR': str(tmp / 'out'),
        'NAC_INPUT_ROLE': str(tmp / 'dev/nac-tablet0'),
        'NAC_INPUT_LOG': str(tmp / 'helper.log'),
    }
    pairs.update(extra_env or {})
    env = dict(os.environ)
    env.pop('NAC_INPUT_SEATS', None)
    env.pop('NAC_INPUT_NODE', None)
    env.update({k: v for k, v in pairs.items() if v is not None})
    proc = subprocess.run(['sh', str(HELPER)], env=env,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    log = Path(pairs['NAC_INPUT_LOG'])
    text = log.read_text() if log.exists() else (
        proc.stdout.decode() + proc.stderr.decode())
    return proc.returncode, text


class SeatBindingHelperBehaviour(unittest.TestCase):
    """The guest helper proves the fix by config generation, not by injection."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='w63input'))
        (self.tmp / 'rules.src').write_text(RULES.read_text())
        (self.tmp / 'shipped.conf').write_text(SHIPPED_CONF)
        (self.tmp / 'dev').mkdir(parents=True)
        (self.tmp / 'dev/nac-tablet0').write_text('')

    def tearDown(self):
        for p in sorted(self.tmp.rglob('*'), reverse=True):
            p.unlink() if p.is_file() else p.rmdir()
        self.tmp.rmdir()

    def test_seat1_is_bound_and_shipped_file_untouched(self):
        rc, log = run_helper(self.tmp)
        self.assertEqual(rc, 0, log)
        gen = (self.tmp / 'out/compositor.conf').read_text()
        self.assertIn('input[1] = %s' % (self.tmp / 'dev/nac-tablet0'), gen)
        # seat 2 keeps its shipped device (the client filter binds seat 1 only)
        self.assertIn('input[2] = /dev/input/handwriting0', gen)
        # Everything else survives verbatim: the same key set, same order.
        self.assertEqual(
            [line for line in gen.splitlines() if not line.startswith('input[')],
            [line for line in SHIPPED_CONF.splitlines()
             if not line.startswith('input[')])
        self.assertIn('state=bound', log)
        self.assertIn('plugin=ok', log)
        # the shipped file is only read
        self.assertEqual((self.tmp / 'shipped.conf').read_text(), SHIPPED_CONF)

    def test_rule_installed_into_the_tmpfs_rules_dir(self):
        rc, log = run_helper(self.tmp)
        self.assertEqual(rc, 0, log)
        installed = self.tmp / 'rules.d/61-nac-input-tablet.rules'
        self.assertTrue(installed.is_file())
        self.assertEqual(installed.read_text(), RULES.read_text())
        self.assertIn('rules=installed', log)

    def test_no_tablet_fails_open_to_a_verbatim_copy(self):
        rc, log = run_helper(self.tmp, {'NAC_INPUT_ROLE': str(self.tmp / 'nope'),
                                        'NAC_INPUT_RULES_SRC': None})
        self.assertEqual(rc, 0, log)
        self.assertIn('state=no-tablet', log)
        self.assertEqual((self.tmp / 'out/compositor.conf').read_text(),
                         SHIPPED_CONF)

    def test_extra_seat_is_the_documented_hedge(self):
        rc, log = run_helper(self.tmp, {'NAC_INPUT_SEATS': '1,2'})
        self.assertEqual(rc, 0, log)
        gen = (self.tmp / 'out/compositor.conf').read_text()
        node = str(self.tmp / 'dev/nac-tablet0')
        self.assertIn('input[1] = %s' % node, gen)
        self.assertIn('input[2] = %s' % node, gen)
        self.assertNotIn('handwriting0', gen)
        self.assertEqual(log.count('state=bound'), 2)

    def test_bad_seat_token_is_ignored_not_fatal(self):
        rc, log = run_helper(self.tmp, {'NAC_INPUT_SEATS': '1,x'})
        self.assertEqual(rc, 0, log)
        gen = (self.tmp / 'out/compositor.conf').read_text()
        self.assertIn('input[1] = %s' % (self.tmp / 'dev/nac-tablet0'), gen)
        self.assertIn('seat=x ignored=1', log)

    def test_config_without_an_input1_line_gets_one_appended(self):
        (self.tmp / 'shipped.conf').write_text(
            'fb = /dev/fb0\nplugin = ivi, viv-output\n')
        rc, log = run_helper(self.tmp)
        self.assertEqual(rc, 0, log)
        gen = (self.tmp / 'out/compositor.conf').read_text()
        self.assertIn('input[1] = %s' % (self.tmp / 'dev/nac-tablet0'), gen)
        self.assertIn('plugin = ivi, viv-output', gen)

    def test_a_config_without_fb_or_plugin_falls_back_verbatim(self):
        broken = 'xkbmap=/tmp/x.xkm\ninput[1] = /dev/input/localgestures0\n'
        (self.tmp / 'shipped.conf').write_text(broken)
        rc, log = run_helper(self.tmp)
        self.assertEqual(rc, 0, log)
        self.assertIn('plugin=fallback-verbatim', log)
        self.assertEqual((self.tmp / 'out/compositor.conf').read_text(), broken)

    def test_helper_never_writes_outside_its_overridable_paths(self):
        text = HELPER.read_text()
        # Absolute paths the helper may write: tmpfs role/config paths and the
        # console. Everything else it touches is either read-only input (the
        # shipped compositor config) or a variable override.
        written = set(re.findall(r'(?:>>?|cp -f \S+ |mkdir -p )"?(/[\w./-]+)',
                                 text))
        allowed_prefixes = ('/run/', '/dev/console', '/dev/null',
                            '/dev/input/nac-tablet0')
        for target in sorted(written):
            self.assertTrue(target.startswith(allowed_prefixes),
                            'unexpected write target %r' % target)
        for forbidden in ('/dev/mmcblk', '/dev/mtd', '/dev/ubi', '/dev/vuc_',
                          'flash_erase', 'mkfs', 'dd if='):
            self.assertNotIn(forbidden, text)


class SeatRuleAndDropinShape(unittest.TestCase):
    """The udev rule and the wayland drop-in are the documented ones."""

    def test_rule_matches_the_shipped_persistent_touchscreen_idiom(self):
        rules = [line for line in RULES.read_text().splitlines()
                 if line.strip() and not line.lstrip().startswith('#')]
        self.assertEqual(len(rules), 1, rules)   # one rule, nothing else
        rule = rules[0]
        self.assertIn('SUBSYSTEM=="input"', rule)
        self.assertIn('KERNEL=="event*"', rule)
        self.assertIn('ATTRS{name}=="QEMU USB Tablet"', rule)
        self.assertIn('SYMLINK+="input/nac-tablet0"', rule)
        self.assertIn('ENV{ID_INPUT}="1"', rule)
        self.assertNotIn('RUN+=', rule)             # no program execution
        self.assertNotIn('localgestures0', rule)    # no shipped-name hijack
        self.assertNotIn('/dev/input/event0', rule)  # no fixed evdev index

    def test_dropin_points_winston_at_the_generated_config_only(self):
        lines = [line for line in DROPIN.read_text().splitlines()
                 if line.strip() and not line.lstrip().startswith('#')]
        text = '\n'.join(lines)
        self.assertEqual(lines[0], '[Service]')
        self.assertIn(
            'Environment=WL_COMPOSITOR_CONFIG=/run/nac-input/compositor.conf',
            text)
        self.assertIn(
            'ExecStartPre=/bin/sh /run/nac-full/nac-input-seat.sh', text)
        self.assertNotIn('ExecStart=', text)     # never replaces the shipped one
        self.assertNotIn('/etc/wayland/compositor.conf', text.replace(
            '/run/nac-input/compositor.conf', ''))


class AbsoluteRange(unittest.TestCase):
    """QMP absolute coordinates are the usb-tablet 0..0x7FFF range."""

    def test_edges_and_centre(self):
        self.assertEqual(w.to_abs(0, 1920), 0)
        self.assertEqual(w.to_abs(1919, 1920), 0x7FFF)
        self.assertEqual(w.to_abs(1920, 1920), 0x7FFF)   # clamped
        self.assertEqual(w.to_abs(-5, 1920), 0)         # clamped
        self.assertEqual(w.to_abs(960, 1920), 0x4008)
        # y spans 719 pixel steps, x 1919: the centre of a 720-line scanout is
        # one abs unit above the centre of a 1920-pixel one.
        self.assertEqual(w.to_abs(360, 720), 16406)

    def test_round_trip_through_abs_pixels(self):
        for px in (0, 96, 640, 960, 1600, 1919):
            self.assertLessEqual(abs(w.abs_to_px(w.to_abs(px, 1920), 1920) - px),
                                 1, px)
        for py in (0, 96, 360, 719):
            self.assertLessEqual(abs(w.abs_to_px(w.to_abs(py, 720), 720) - py),
                                 1, py)

    def test_click_and_pointer_move_batches(self):
        click = w.build_click(960, 360, 1920, 720)
        self.assertEqual(len(click), 3)
        self.assertEqual([e['type'] for e in click[0]], ['abs', 'abs'])
        self.assertTrue(click[1][0]['data']['down'])
        self.assertFalse(click[2][0]['data']['down'])
        self.assertEqual(click[1][0]['data']['button'], 'left')
        move = w.build_pointer_move(96, 96, 1920, 720)
        self.assertEqual(len(move), 1)                    # no button pressed
        self.assertEqual([e['type'] for e in move[0]], ['abs', 'abs'])


def ppm(w, h, pixels):
    """Minimal P6 PPM builder: pixels is a flat list of (r, g, b)."""
    head = b'P6\n%d %d\n255\n' % (w, h)
    return head + bytes(v for px in pixels for v in px)


class ClickTargetEvidence(unittest.TestCase):
    """An empty click target is measured, never silently read as 'no input'."""

    def test_black_target_is_reported_as_empty(self):
        data = ppm(4, 4, [(0, 0, 0)] * 16)
        ev = w.click_target_evidence(data, 2, 2)
        self.assertEqual(ev['pixel'], [0, 0, 0])
        self.assertIs(ev['on_content'], False)
        self.assertIn('empty', ev['detail'])

    def test_rendered_target_is_content(self):
        pixels = [(0, 0, 0)] * 16
        pixels[2 * 4 + 2] = (200, 40, 10)      # the sampled pixel only
        data = ppm(4, 4, pixels)
        ev = w.click_target_evidence(data, 2, 2)
        self.assertEqual(ev['pixel'], [200, 40, 10])
        self.assertIs(ev['on_content'], True)

    def test_out_of_range_target_is_none_not_false(self):
        data = ppm(4, 4, [(30, 30, 30)] * 16)
        ev = w.click_target_evidence(data, 9, 9)
        self.assertIsNone(ev['pixel'])
        self.assertIsNone(ev['on_content'])

    def test_garbage_frame_never_raises(self):
        self.assertIsNone(w.ppm_pixel(b'not a ppm', 0, 0))
        ev = w.click_target_evidence(b'not a ppm', 0, 0)
        self.assertEqual(ev['pixel'], None)

    def _gradient_ppm(self, wdt=65, hgt=65):
        # Smooth blue gradient like the Wave 67 Slot 4 sidebar: every
        # adjacent step is 1/765 summed-channel --- no widget edge at all.
        pixels = []
        for yy in range(hgt):
            for xx in range(wdt):
                pixels.append((xx // 8, 20 + xx // 16, 40 + xx // 8))
        return ppm(wdt, hgt, pixels)

    def test_smooth_gradient_window_is_edge_free(self):
        """W68 Slot 4: (109,142) is lit gradient, not a widget. The window
        stats must say so: mostly non-black, zero sharp edges."""
        ev = w.click_target_evidence(self._gradient_ppm(), 32, 32)
        self.assertIs(ev['on_content'], True)
        self.assertEqual(ev['window_nonblack_frac'], 1.0)
        self.assertEqual(ev['window_edge_frac'], 0.0)

    def test_sharp_boundary_window_has_edges(self):
        pixels = [((255, 255, 255) if xx >= 32 else (0, 0, 0))
                  for yy in range(65) for xx in range(65)]
        ev = w.click_target_evidence(ppm(65, 65, pixels), 32, 32)
        self.assertGreater(ev['window_edge_frac'], 0.001)
        self.assertGreater(ev['window_nonblack_frac'], 0.4)


# The console shape of the 2026-12-12 slot3/slot4 stock runs (verbatim lines,
# truncated) plus the W63 lane markers.
CONSOLE = """\
[   25.343523] input: QEMU QEMU USB Tablet as /devices/soc0/soc.1/2100000.aips-bus/2184600.usb/ci_hdrc.2/usb3/3-1/3-1:1.0/input/input3
[   25.370031] hid-generic 0003:0627:0001.0001: input,hidraw0: USB HID v0.01 Mouse [QEMU QEMU USB Tablet] on usb-ci_hdrc.2-1/input0
ignore-evdev: Could not determine device number of /dev/input/keys0: No such file or directory
seat #2 not in filter, ignoring
NAC_INPUT_SEAT seat=1 device=/dev/input/nac-tablet0 state=bound
NAC_INPUT_SEAT config=/run/nac-input/compositor.conf plugin=ok
NAC_FULLOS_REPORT_DONE
"""


class InputPathParse(unittest.TestCase):
    """The seat-binding evidence is read from the console, not assumed."""

    def test_seat1_marker_and_filter_line(self):
        path = w.parse_input_path(CONSOLE)
        self.assertTrue(path['seat_bound'])
        self.assertEqual(path['seat1_device'], '/dev/input/nac-tablet0')
        self.assertEqual(path['config'], '/run/nac-input/compositor.conf')
        self.assertEqual(len(path['client_seat_filter_ignored']), 1)
        self.assertIn('seat #2', path['client_seat_filter_ignored'][0])
        self.assertEqual(len(path['ignore_evdev_warnings']), 1)

    def test_absent_markers_mean_unbound(self):
        path = w.parse_input_path('seat #2 not in filter, ignoring\n')
        self.assertFalse(path['seat_bound'])
        self.assertIsNone(path['seat1_device'])

    def test_only_a_seat1_marker_counts_as_bound(self):
        path = w.parse_input_path('NAC_INPUT_SEAT seat=2 device=/dev/x state=bound\n')
        self.assertFalse(path['seat_bound'])


class SeatBoundInputVerdict(unittest.TestCase):
    """causal stays the only input pass; every no-claim names its reason."""

    FACTS = {'tablet_device_index': 3, 'tablet_hid': True}

    def test_not_measured_is_never_a_pass(self):
        i = w.classify_input(self.FACTS, False, None, [])
        self.assertEqual(i['verdict'], w.I_NOT_MEASURED)

    def test_causal_with_seat_evidence(self):
        path = w.parse_input_path(CONSOLE)
        i = w.classify_input(self.FACTS, True, True, [], path=path,
                             target={'on_content': True})
        self.assertEqual(i['verdict'], w.I_CAUSAL)
        self.assertTrue(i['delivery_evidence']['seat_bound'])

    def test_zero_delta_on_an_empty_target_names_the_target(self):
        path = w.parse_input_path(CONSOLE)
        i = w.classify_input(self.FACTS, True, False, [], path=path,
                             target=w.click_target_evidence(
                                 ppm(4, 4, [(0, 0, 0)] * 16), 2, 2))
        self.assertEqual(i['verdict'], w.I_NO_CLAIM)
        self.assertIn('black/empty', i['reason'])

    def test_zero_delta_on_content_names_the_missing_reaction(self):
        path = w.parse_input_path(CONSOLE)
        i = w.classify_input(self.FACTS, True, False, [], path=path,
                             target={'on_content': True})
        self.assertEqual(i['verdict'], w.I_NO_CLAIM)
        self.assertIn('no wl_pointer', i['reason'])

    def test_zero_delta_on_smooth_background_names_the_background(self):
        """W68 Slot 4: lit target pixel on the edge-free sidebar gradient
        must not be read as 'seat-bound but the client did not react' ---
        there is no widget to react to, and delivery stays unproven."""
        path = w.parse_input_path(CONSOLE)
        pixels = [((xx // 8, 20 + xx // 16, 40 + xx // 8))
                  for yy in range(65) for xx in range(65)]
        i = w.classify_input(
            self.FACTS, True, False, [], path=path,
            target=w.click_target_evidence(ppm(65, 65, pixels), 32, 32))
        self.assertEqual(i['verdict'], w.I_NO_CLAIM)
        self.assertIn('smooth rendered background', i['reason'])

    def test_unbound_tablet_is_called_out(self):
        i = w.classify_input(self.FACTS, True, False, [], path={
            'seat_bound': False, 'seat_devices': {}, 'seat1_device': None},
            target={'on_content': True})
        self.assertFalse(i['delivery_evidence']['seat_bound'])
        self.assertIn('client-visible seat', i['reason'])

    def test_missing_seat_evidence_stays_explicit(self):
        i = w.classify_input(self.FACTS, True, False, [], path=None,
                             target={'on_content': True})
        self.assertIn('absent', i['reason'])

    def test_unbound_kernel_device_short_circuits(self):
        i = w.classify_input({'tablet_device_index': None, 'tablet_hid': False},
                             True, False, [])
        self.assertEqual(i['verdict'], w.I_NO_CLAIM)
        self.assertEqual(i['reason'], 'tablet-not-kernel-bound')

    def test_interrupted_run_never_claims_input(self):
        result = {'input': {'verdict': w.I_NOT_MEASURED}}
        out = w.mark_interrupted(result, KeyboardInterrupt('x'))
        self.assertFalse(out['pass'])
        self.assertIsNone(out['cleanup']['verified_no_descendants'])


class LauncherWiring(unittest.TestCase):
    """The lane is opt-in, --stock-os only, and appends its own RAM cpio."""

    def _sh(self, args, env=None):
        base = {k: v for k, v in os.environ.items()
                if not k.startswith('NAC_STOCK_')}
        base.pop('NAC_INPUT_SEATS', None)
        base.update(env or {})
        return subprocess.run(['sh', str(LAUNCHER)] + args, env=base,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def test_script_is_valid_posix_sh(self):
        for path in (LAUNCHER, HELPER):
            r = subprocess.run(['sh', '-n', str(path)],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.assertEqual(r.returncode, 0, r.stderr.decode())

    def test_bad_flag_value_is_rejected(self):
        r = self._sh(['--stock-os'], {'NAC_STOCK_INPUT': '2'})
        self.assertEqual(r.returncode, 2)
        self.assertIn('NAC_STOCK_INPUT must be 0 or 1', r.stderr.decode())

    def test_stock_os_is_required(self):
        # The bare command is the full stock lane (zero flags, zero env vars),
        # so the input lane resolves there instead of failing the gate.
        r = self._sh(['--print-config'], {'NAC_STOCK_INPUT': '1'})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('input=1', r.stdout.decode())
        self.assertIn('NAC_STOCK_INPUT=1 requires --stock-os',
                      LAUNCHER.read_text())

    def test_default_is_opt_in_and_hinted(self):
        text = LAUNCHER.read_text()
        self.assertIn('input_fix=${NAC_STOCK_INPUT:-0}', text)
        self.assertIn('NAC_STOCK_INPUT off=1 hint=', text)

    def test_assembly_appends_every_overlay_in_a_fixed_order(self):
        text = LAUNCHER.read_text()
        members = {
            'nac-full/scripts/nac-input-seat.sh': 'nac-input-seat.sh',
            'nac-full/scripts/nac-input-tablet.rules': 'nac-input-tablet.rules',
            'nac-full/run/systemd/system/wayland.service.d/zz-nac-input.conf':
                'wayland-input.conf',
        }
        for member, source in members.items():
            self.assertIn(member, text)
            self.assertTrue(
                (ROOT / 'emulator-rt/guest/stock-overlay/gal-shim'
                 / source).is_file(), source)
        # One cat builds the overlay: the packed base first, then each opt-in
        # RAM cpio in a fixed order (later initramfs members win). The input
        # cpio is NOT last any more: the AEC watcher, the audio null sink, the
        # shipped HMI language descriptor and the boot-splash console (armed by
        # default on headed stock-UI boots) all append after it, and the VUC
        # hook is concatenated after this whole file. Assert the exact current
        # order so a silent reorder or a dropped member fails here instead of at
        # runtime.
        flat = ' '.join(re.sub(r'\\\n', ' ', text).split())
        self.assertIn(
            'cat "$base" ${native_cpio:+"$native_cpio"} '
            '${mesa_cpio:+"$mesa_cpio"} '
            '${gal_cpio:+"$gal_cpio"} ${input_cpio:+"$input_cpio"} '
            '${aec_cpio:+"$aec_cpio"} ${audio_cpio:+"$audio_cpio"} '
            '${vuc_audio_cpio:+"$vuc_audio_cpio"} '
            '${hmi_lang_cpio:+"$hmi_lang_cpio"} '
            '${vcar_cpio:+"$vcar_cpio"} ${splash_cpio:+"$splash_cpio"} '
            '> "$tmp/overlay.img"', flat)
        # The AEC watcher and the audio null sink must never precede input:
        # their members are only additive, and input's udev rules must stay a
        # later layer than the gal shim that changes what udev binds. The
        # shipped HMI language descriptor is also additive-only (one .qm file
        # under nac-full/scripts/lang), and the splash cpio closes the list so
        # it can only ever add files.
        order = [flat.index(token) for token in (
            'cat "$base"',
            '${native_cpio:+"$native_cpio"}',
            '${mesa_cpio:+"$mesa_cpio"}',
            '${gal_cpio:+"$gal_cpio"}',
            '${input_cpio:+"$input_cpio"}',
            '${aec_cpio:+"$aec_cpio"}',
            '${audio_cpio:+"$audio_cpio"}',
            '${vuc_audio_cpio:+"$vuc_audio_cpio"}',
            '${hmi_lang_cpio:+"$hmi_lang_cpio"}',
            '${vcar_cpio:+"$vcar_cpio"}',
            '${splash_cpio:+"$splash_cpio"}',
            '> "$tmp/overlay.img"')]
        self.assertEqual(sorted(order), order)
        # The VUC hook cpio is concatenated after the finished overlay file.
        self.assertIn('cat "$tmp/overlay.img" "$vuc_cpio" > "$tmp/boot.img"',
                      flat)

    def test_no_gal_shim_means_inert_but_explicit(self):
        text = LAUNCHER.read_text()
        self.assertIn('NAC_STOCK_INPUT inert=1', text)

    def test_helper_paths_match_the_staged_overlay_layout(self):
        # stage.sh copies /nac-full/scripts/* to /run/nac-full/ (chmod 0755
        # *.sh) and merges /nac-full/run/systemd/system/** into the RAM unit
        # tree, which is where the drop-in's ExecStartPre path points.
        dropin = DROPIN.read_text()
        self.assertIn('/run/nac-full/nac-input-seat.sh', dropin)
        helper = HELPER.read_text()
        self.assertIn('RULES_SRC=${NAC_INPUT_RULES_SRC:-'
                      '/run/nac-full/nac-input-tablet.rules}', helper)


class ReactionClass(unittest.TestCase):
    """W70: per-frame visibility classifies the reaction, never the pass.

    The strict sustained gate is unchanged: post_click_min_px must
    clear max(20000, 3 * anim_floor_px). A transient spike (W68 Slot 4:
    50,900 px on post-1, gone by post-2) and a small sustained change
    (W68 Slot 3: 2,213 px on every post frame) are now NAMED, but
    neither becomes causal.
    """

    def test_strict_gate_boundaries_unchanged(self):
        self.assertEqual(w.CAUSAL_MIN_PX, 20000)
        self.assertEqual(w.CAUSAL_ANIM_FACTOR, 3)
        self.assertEqual(w.LOCALIZED_MIN_PX, 500)
        self.assertFalse(w.sustained_causal(20000, 0))   # == bar: not >
        self.assertTrue(w.sustained_causal(20001, 0))
        self.assertFalse(w.sustained_causal(30000, 10000))  # == 3x floor
        self.assertTrue(w.sustained_causal(30001, 10000))
        self.assertFalse(w.sustained_causal(25000, 10000))

    def test_sustained_causal_only_when_causal(self):
        self.assertEqual(w.classify_reaction(True, 25000, 25000, 0),
                         'sustained-causal')
        # the flag is the gate's verdict; the class trusts it verbatim
        self.assertEqual(w.classify_reaction(True, 0, 0, 0),
                         'sustained-causal')

    def test_transient_reaction_from_peak_only(self):
        # W68 Slot 4 shape: huge post-1, auto-dismissed before post-2
        self.assertEqual(w.classify_reaction(False, 1, 50900, 0),
                         'transient-reaction')
        self.assertEqual(w.classify_reaction(False, 1, 20001, 0),
                         'transient-reaction')
        # boundary: the peak must EXCEED the same bar, not equal it
        self.assertEqual(w.classify_reaction(False, 1, 20000, 0), 'none')
        self.assertEqual(w.classify_reaction(False, 1, 30000, 10000),
                         'none')
        self.assertEqual(w.classify_reaction(False, 1, 30001, 10000),
                         'transient-reaction')

    def test_transient_takes_precedence_over_localized(self):
        self.assertEqual(w.classify_reaction(False, 600, 50900, 0),
                         'transient-reaction')

    def test_localized_reaction_from_sustained_min(self):
        # W68 Slot 3 shape: 2,213 px sustained, below the causal bar
        self.assertEqual(w.classify_reaction(False, 2213, 2213, 0),
                         'localized-reaction')
        self.assertEqual(w.classify_reaction(False, 500, 500, 0),
                         'localized-reaction')   # >= 500 boundary
        self.assertEqual(w.classify_reaction(False, 499, 499, 0), 'none')
        # still must clear 3x the animation floor, strictly
        self.assertEqual(w.classify_reaction(False, 600, 600, 200), 'none')
        self.assertEqual(w.classify_reaction(False, 600, 600, 199),
                         'localized-reaction')

    def test_none_otherwise(self):
        self.assertEqual(w.classify_reaction(False, 0, 0, 0), 'none')
        self.assertEqual(w.classify_reaction(False, 100, 100, 0), 'none')
        self.assertEqual(w.classify_reaction(None, None, None, None),
                         'none')
        self.assertEqual(w.classify_reaction(False, 0, None, 0), 'none')


class PostClickEvidence(unittest.TestCase):
    """Per-frame diffs/bboxes are measured strictly vs control-3."""

    def _write(self, tmp, tag, wdt, hgt, pixels):
        p = Path(tmp) / f'{tag}.ppm'
        p.write_bytes(ppm(wdt, hgt, pixels))
        return {'tag': tag, 'path': str(p)}

    def test_per_frame_max_and_bboxes_vs_baseline(self):
        with tempfile.TemporaryDirectory() as tmp:
            black = [(0, 0, 0)] * 32
            ctl3 = self._write(tmp, 'control-3', 16, 2, list(black))
            p1 = list(black); p1[0] = (9, 9, 9); p1[31] = (9, 9, 9)
            post1 = self._write(tmp, 'post-1', 16, 2, p1)
            post2 = self._write(tmp, 'post-2', 16, 2, list(black))
            p3 = list(black); p3[1 * 16 + 2] = (255, 0, 0)
            post3 = self._write(tmp, 'post-3', 16, 2, p3)
            ev = w.build_post_click_evidence(ctl3, [post1, post2, post3])
            self.assertEqual(ev['post_click_per_frame_px'], [2, 0, 1])
            self.assertEqual(ev['post_click_max_px'], 2)
            # half-open boxes; the identical post-2 frame is null
            self.assertEqual(ev['post_click_bboxes'],
                             [[0, 0, 16, 2], None, [2, 1, 3, 2]])
            self.assertEqual(ev['post_click_baseline_tag'], 'control-3')

    def test_bbox_single_pixel_and_identical_frames(self):
        with tempfile.TemporaryDirectory() as tmp:
            black = [(0, 0, 0)] * 12
            a = self._write(tmp, 'a', 4, 3, list(black))
            b = self._write(tmp, 'b', 4, 3, list(black))
            self.assertIsNone(w.diff_bbox(a['path'], b['path']))
            c = list(black); c[2 * 4 + 1] = (1, 2, 3)
            d = self._write(tmp, 'd', 4, 3, c)
            self.assertEqual(w.diff_bbox(a['path'], d['path']),
                             [1, 2, 2, 3])

    def test_incomparable_frames_are_null_not_a_guess(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = self._write(tmp, 'a', 4, 3, [(0, 0, 0)] * 12)
            b = self._write(tmp, 'b', 2, 1, [(0, 0, 0)] * 2)
            self.assertIsNone(w.diff_bbox(a['path'], b['path']))
            ev = w.build_post_click_evidence(a, [b])
            self.assertEqual(ev['post_click_per_frame_px'], [-1])
            self.assertEqual(ev['post_click_bboxes'], [None])
            self.assertEqual(
                w.classify_reaction(False, -1, ev['post_click_max_px'], 0),
                'none')

    def test_no_baseline_is_empty_evidence(self):
        ev = w.build_post_click_evidence(None, [{'path': '/unused'}])
        self.assertEqual(ev['post_click_per_frame_px'], [])
        self.assertIsNone(ev['post_click_max_px'])
        self.assertEqual(ev['post_click_bboxes'], [])
        self.assertIsNone(ev['post_click_baseline_tag'])


class MtEmitsParse(unittest.TestCase):
    """NAC_MT_TOUCH_EMIT lines surface under input.path_evidence."""

    EMITS = ('NAC_MT_TOUCH_EMIT press n=1 tid=0 src_x=1861 src_y=6471 '
             'mt_x=1861 mt_y=6471\n'
             'NAC_MT_TOUCH_EMIT release n=1 src_x=1861 src_y=6471 '
             'mt_x=1861 mt_y=6471\n')

    def test_press_and_release_lines_recorded(self):
        path = w.parse_input_path(CONSOLE + self.EMITS)
        self.assertEqual(len(path['mt_emits']), 2)
        self.assertTrue(path['mt_emits'][0].startswith(
            'NAC_MT_TOUCH_EMIT press'))
        self.assertTrue(path['mt_emits'][1].startswith(
            'NAC_MT_TOUCH_EMIT release'))

    def test_capped_at_ten(self):
        text = ''.join(
            f'NAC_MT_TOUCH_EMIT press n={i} tid=0 src_x=1 src_y=2\n'
            for i in range(1, 13))
        emits = w.parse_input_path(text)['mt_emits']
        self.assertEqual(len(emits), 10)
        self.assertIn('n=1 ', emits[0])
        self.assertIn('n=10 ', emits[-1])

    def test_absent_emits_are_an_explicit_empty_list(self):
        self.assertEqual(w.parse_input_path(CONSOLE)['mt_emits'], [])

    def test_emit_is_evidence_never_a_pass_by_itself(self):
        # delivery at the bridge != shipped-client reaction: with the
        # causal gate False the verdict stays no-claim, emits or not
        path = w.parse_input_path(CONSOLE + self.EMITS)
        i = w.classify_input({'tablet_device_index': 3, 'tablet_hid': True},
                             True, False, [], path=path,
                             target={'on_content': True})
        self.assertEqual(i['verdict'], w.I_NO_CLAIM)
        self.assertEqual(len(i['path_evidence']['mt_emits']), 2)


class VucPersistParse(unittest.TestCase):
    """NAC_STOCK_VUC_PERSIST / NAC_VUC_PERSIST markers, when present."""

    READY_TEXT = (
        'NAC_STOCK_VUC_PERSIST hook=/run/nac-vuc-persist.sh '
        'cpio=/tmp/vuc.cpio.gz args=-drive\n'
        'NAC_VUC_PERSIST_BEGIN device=/dev/sda snapshot=on\n'
        'NAC_VUC_PERSIST_NTW loaded=1 module=ntw.ko\n'
        'NAC_VUC_PERSIST_READY\n')

    def test_ready_run_summary(self):
        v = w.parse_vuc_persist(self.READY_TEXT)
        self.assertTrue(v['present'])
        self.assertTrue(v['ready'])
        self.assertFalse(v['failed'])
        self.assertEqual(v['n_lines'], 4)
        self.assertEqual(len(v['stock_lines']), 1)
        self.assertIn('hook=', v['stock_lines'][0])
        self.assertEqual(len(v['persist_lines']), 3)
        self.assertEqual(v['lines'],
                         v['stock_lines'] + v['persist_lines'])  # order

    def test_absent_markers_are_explicitly_absent(self):
        v = w.parse_vuc_persist('NAC_FULLOS_REPORT_DONE\nnoise\n')
        self.assertFalse(v['present'])
        self.assertEqual(v['lines'], [])
        self.assertEqual(v['stock_lines'], [])
        self.assertEqual(v['persist_lines'], [])
        self.assertEqual(v['n_lines'], 0)
        self.assertFalse(v['ready'])
        self.assertFalse(v['failed'])

    def test_failed_run_is_named_not_ready(self):
        v = w.parse_vuc_persist(
            'NAC_VUC_PERSIST_BEGIN device=/dev/sda snapshot=on\n'
            'NAC_VUC_PERSIST_FAIL reason=vuc-key-absent waited=30s\n')
        self.assertTrue(v['present'])
        self.assertTrue(v['failed'])
        self.assertFalse(v['ready'])
        self.assertEqual(v['n_lines'], 2)


class ReactionWiring(unittest.TestCase):
    """The main run surfaces the new fields in result.json."""

    def test_main_uses_the_new_builders(self):
        src = (ROOT / 'tools/native_p0_witness.py').read_text()
        self.assertIn('build_post_click_evidence(post_baseline,', src)
        self.assertIn("'reaction_class': classify_reaction(", src)
        self.assertIn('sustained_causal(post_px, anim_floor)', src)
        self.assertIn('vuc_persist=parse_vuc_persist(text)', src)
        self.assertIn("'mt_emits':", src)

    def test_transient_and_localized_never_pass_input(self):
        # reaction_class is diagnostic: only causal=True can pass, and
        # classify_input is the pass-bearing verdict
        facts = {'tablet_device_index': 3, 'tablet_hid': True}
        for mn, mx in ((1, 50900), (2213, 2213)):
            self.assertNotEqual(w.classify_reaction(False, mn, mx, 0),
                                'sustained-causal')
            i = w.classify_input(facts, True, False, [],
                                 target={'on_content': True})
            self.assertEqual(i['verdict'], w.I_NO_CLAIM)


class InputCaptureWindow(unittest.TestCase):
    def run_witness(self, missing):
        class CaptureQmp:
            def __init__(self, path):
                pass

            def screendump(self, path):
                if path.stem in missing:
                    return {'error': {'desc': 'capture failed'}}
                # A stable baseline followed by a 20,200 px difference.
                pixel = (b'\xff\x00\x00' if path.stem.startswith('post-')
                         else b'\x00\x00\x00')
                path.write_bytes(b'P6\n200 101\n255\n' + pixel * 20200)
                return {'return': {}}

            def send(self, events):
                return {'return': {}}

            def close(self):
                pass

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = root / 'result'
            rootfs = root / 'rootfs-sd.img'
            rootfs.write_bytes(b'fixture')
            socket_dir = root / 'socket'
            socket_dir.mkdir()
            (socket_dir / 'q.sock').touch()
            proc = mock.Mock(pid=123, stdout=io.BytesIO())
            proc.poll.return_value = None
            report = console(**GOOD)
            with mock.patch.object(sys, 'argv', ['w', '--out', str(out)]), \
                    mock.patch.dict(os.environ, NAC_QEMU_GATE_HELD='1', clear=True), \
                    mock.patch.object(w.tempfile, 'mkdtemp', return_value=str(socket_dir)), \
                    mock.patch.object(w, '_find_rootfs_path', return_value=rootfs), \
                    mock.patch.object(w.subprocess, 'Popen', return_value=proc), \
                    mock.patch.object(w.os, 'killpg'), \
                    mock.patch.object(w.signal, 'signal'), \
                    mock.patch.object(w.time, 'sleep'), \
                    mock.patch.object(w, 'qemu_descendants', return_value=[]), \
                    mock.patch.object(w, 'follow_text', side_effect=[''] + [report] * 8), \
                    mock.patch.object(w, 'Qmp', CaptureQmp), redirect_stdout(io.StringIO()):
                rc = w.main()
            self.assertEqual(rc, 1)  # No QEMU argv or real-sized scanout.
            return json.loads((out / 'result.json').read_text())

    def test_incomplete_window_cannot_claim_sustained_input(self):
        for missing in (('pre-2',), ('control-3',), ('post-2', 'post-3')):
            with self.subTest(missing=missing):
                result = self.run_witness(missing)
                self.assertEqual(result['input']['verdict'], w.I_NOT_MEASURED)
                self.assertEqual(result['input']['reason'], 'incomplete-capture-window')
                self.assertEqual(result['input']['missing_frames'], list(missing))
                self.assertNotIn('input_causality', result)
                self.assertIn('post-1', [f['tag'] for f in result['frames']])

    def test_complete_windows_can_measure_sustained_input(self):
        result = self.run_witness(())
        self.assertEqual(result['input']['verdict'], w.I_CAUSAL)
        self.assertEqual(result['input_causality']['post_click_min_px'], 20200)


class SpawnEnvDispmgrTrace(unittest.TestCase):
    """W72: NAC_STOCK_DISPMGR_TRACE defaults on for the P0 witness child.

    classify_rendering gates on NAC_DISPMGR sample rows, but the markers
    are only packed by build_gal_shim_overlay when the var is '1'; a run
    whose caller forgot it false-failed as dispmgr-not-sustained with
    zero samples (W71 slots 3/4/5). Explicit '0' remains the opt-out.
    """

    def test_default_trace_on_when_unset(self):
        env = w.build_spawn_env({})
        self.assertEqual(env['NAC_STOCK_DISPMGR_TRACE'], '1')

    def test_explicit_zero_preserved(self):
        env = w.build_spawn_env({'NAC_STOCK_DISPMGR_TRACE': '0'})
        self.assertEqual(env['NAC_STOCK_DISPMGR_TRACE'], '0')

    def test_explicit_one_preserved_and_input_not_mutated(self):
        src = {'NAC_STOCK_DISPMGR_TRACE': '1', 'KEEP': 'yes'}
        env = w.build_spawn_env(src)
        self.assertEqual(env['NAC_STOCK_DISPMGR_TRACE'], '1')
        self.assertEqual(env['KEEP'], 'yes')
        self.assertEqual(src, {'NAC_STOCK_DISPMGR_TRACE': '1',
                                'KEEP': 'yes'})

    def test_non_zero_values_become_one(self):
        for val in ('', '2', 'yes'):
            env = w.build_spawn_env({'NAC_STOCK_DISPMGR_TRACE': val})
            self.assertEqual(env['NAC_STOCK_DISPMGR_TRACE'], '1', val)

    def test_native_display_and_qmp_still_set(self):
        env = w.build_spawn_env({}, '/tmp/q.sock')
        self.assertEqual(env['NAC_NATIVE_DISPLAY'], 'none')
        self.assertEqual(env['NAC_NATIVE_QMP'], '/tmp/q.sock')

    def test_main_wiring_uses_build_spawn_env(self):
        src = (ROOT / 'tools/native_p0_witness.py').read_text()
        self.assertIn('env = build_spawn_env(os.environ, qmp_path)', src)
        self.assertIn("result['spawn_dispmgr_trace']", src)


if __name__ == '__main__':
    unittest.main()
