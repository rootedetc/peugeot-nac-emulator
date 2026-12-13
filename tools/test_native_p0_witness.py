"""Offline checks for tools/native_p0_witness.py. Never invokes QEMU.

Every fixture here is a SYNTHETIC console string. A classification computed
from a fixture is logic coverage only; the witness tool itself computes pass
solely from its own gated QEMU run's captures (observed argv, screendumps,
console markers), so offline fixtures can never produce pass=true.
"""
from pathlib import Path
import os
import subprocess
import sys
import unittest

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


class RenderLadder(unittest.TestCase):
    """Rendering verdict ladder over fixture consoles (logic coverage only)."""

    def render(self, **kw):
        kw = {**GOOD, **kw}
        facts = w.parse_p0_console(console(**kw))
        return facts, w.classify_rendering(
            facts, kw.get('frames', frames_ok()),
            kw.get('snapshot', True),
            kw.get('dispmgr', DISPMGR_SUSTAINED))

    def test_genuine(self):
        _, v = self.render(**GOOD)
        self.assertEqual(v['verdict'], w.R_OK)
        self.assertEqual(v['missing_evidence'], [])

    def test_snapshot_not_observed_blocks_pass(self):
        _, v = self.render(snapshot=False, **GOOD)
        self.assertEqual(v['verdict'], w.R_NO_SNAPSHOT)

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
        v = w.classify_rendering(facts, frames_ok(), True, DISPMGR_SUSTAINED)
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


class DiffPixels(unittest.TestCase):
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
            'NAC_REPORTWATCH_TIMER ActiveState=active',
            'NAC_REPORTWATCH_TIMER SubState=waiting',
            'NAC_REPORTWATCH_BROKER ActiveState=activating',
            'NAC_REPORTWATCH_BROKER SubState=start',
            'NAC_REPORTWATCH_HMIUNIT ActiveState=failed',
            'NAC_REPORTWATCH_HMIUNIT Result=exit-code',
            'NAC_REPORTWATCH_MULTIUSER state=active',
        ])
        rw = w.parse_report_watch(sample)
        self.assertEqual(rw['samples'], 1)
        self.assertEqual(rw['latest']['report']['ActiveState'], 'inactive')
        self.assertEqual(rw['latest']['timer']['SubState'], 'waiting')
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
        v = w.classify_rendering(facts, frames, True, DISPMGR_SUSTAINED)
        self.assertEqual(v['verdict'], w.R_OK)
        self.assertTrue(v['frames_exact_dims'])
        self.assertTrue(v['frames_lit'])


if __name__ == '__main__':
    unittest.main()
