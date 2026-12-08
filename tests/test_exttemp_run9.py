#!/usr/bin/env python3
"""Offline tests for the ext-temp run9 diagnosis (notes/exttemp-run9-2026-12-07.md).

Three claims are pinned here, all against text -- no QEMU, no guest, no firmware:

  1. **The run7/8 knobs never reached the mock helper.** The shim prints
     NAC_MOCK_VEHICLE_SENSOR_RENAME_ARMED in its constructor *before* every
     guard, so an absent ARMED line means the variable was not in the helper's
     environment. The helper's launcher forwards a fixed variable list that does
     not include either knob -- in BOTH copies of 20-vehicle-status.sh.

  2. **The R-a flap is downstream of master ownership by construction.**
     sensor_rename_tick returns unless g_master_owned, and only
     master_owner_tick writes g_master_owned, after org.ovip.uifwk is owned. So
     the knob cannot disturb master startup: it is unreachable until the master
     has already won.

  3. **The diagnosis tool reads a console the way the note says**, including the
     load-bearing `inert` outcome: a stalled run with the knob lost is a B8
     no-claim and says nothing about R-a/R-b.

Where a committed console exists (run6) it is used directly; run7/8 consoles live
in /tmp and are only used when present, so this suite never depends on them.
"""
import importlib.util
import os
import re
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
MOCK_SRC = REPO / 'emulator-rt' / 'guest-src' / 'nac_mock_vehicle.c'
NOTE = REPO / 'notes' / 'exttemp-run9-2026-12-07.md'
TOOL = REPO / 'tools' / 'exttemp_run_diagnosis.py'
RUN6 = REPO / 'evidence' / 'ext-temperature-2026-12-07' / 'run6' / 'console-final-end.log'

LAUNCHERS = (
    REPO / 'emulator-rt' / 'guest' / 'services.d' / '20-vehicle-status.sh',
    REPO / 'emulator-rt' / 'guest' / 'stock-overlay' / 'scripts' / 'mocks'
    / '20-vehicle-status.sh',
)

ARMED = 'NAC_MOCK_VEHICLE_SENSOR_RENAME_ARMED'
MASTER_OWNER = 'NAC_MOCK_VEHICLE_MASTER_OWNER'

TMP_RUNS = ('/tmp/exttemp-run7', '/tmp/exttemp-run7-attempt2',
            '/tmp/exttemp-run8', '/tmp/exttemp-run8-attempt2')


def load_tool():
    """Import tools/exttemp_run_diagnosis.py without needing it to be a package."""
    spec = importlib.util.spec_from_file_location('exttemp_run_diagnosis', TOOL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def mock_src() -> str:
    return MOCK_SRC.read_text()


class KnobReachedTheHelper(unittest.TestCase):
    """Claim 1: ARMED is authoritative; the RT launcher is wired, the stock
    overlay launcher is still missing the rename/relisten knobs."""

    def test_armed_is_printed_before_every_guard(self):
        """ARMED must be emitted in the knob-parse block, not behind a state check.

        This is what makes 'ARMED absent' mean 'the variable never arrived'
        rather than 'a guard declined'. Pin it by source position: the ARMED
        fmt string must come after the parse and before sensor_rename_tick,
        whose master-ownership guard would otherwise gate it.
        """
        src = mock_src()
        arm = src.find('NAC_MOCK_VEHICLE_SENSOR_RENAME_ARMED')
        self.assertGreater(arm, 0, 'ARMED marker string is missing from the mock source')
        # The only thing allowed to precede it on this path is the parse.
        parse = src.find('g_sensor_rename = rn && rn[0]')
        self.assertGreater(parse, 0)
        self.assertLess(parse, arm, 'ARMED must follow the parse, not a guard')

        # sensor_rename_tick holds every runtime guard. ARMED must NOT be inside
        # it: that function definition may appear anywhere in the file, so the
        # invariant is containment, not source order.
        tick = src.find('static void sensor_rename_tick(long long now)')
        self.assertGreater(tick, 0)
        tick_end = src.find('\n}\n', tick)
        self.assertGreater(tick_end, tick)
        self.assertFalse(tick <= arm <= tick_end,
                         'ARMED must not live inside sensor_rename_tick (it would '
                         'be gated by the g_master_owned guard and could not prove '
                         'the variable reached the helper)')

        # And ARMED's emission must be guarded only by the parsed flag itself.
        guard = src.rfind('if (g_sensor_rename)', parse, arm)
        self.assertGreater(guard, parse,
                           'ARMED must sit directly under `if (g_sensor_rename)`')

    def test_rt_launcher_forwards_the_knobs_and_the_stock_overlay_does_not(self):
        """The run9 plumbing fix landed in the RT lane only.

        services.d is wired (the witness lane can now arm R-a); the
        stock-overlay launcher still drops the knobs, so a stock-lane T-variant
        would remain INERT until that copy (and stock_full_boot.mock_env_lines)
        forwards them.
        """
        knobs = ('NAC_MOCK_VEHICLE_SENSOR_RENAME',
                 'NAC_MOCK_VEHICLE_PEER_RELISTEN')
        rt, stock = LAUNCHERS
        for path in LAUNCHERS:
            self.assertTrue(path.is_file(), f'missing launcher {path}')
        for knob in knobs:
            self.assertIn(knob + '=', rt.read_text(),
                          f'{rt.name} must hand {knob} to the helper')
            self.assertNotIn(knob, stock.read_text(),
                             f'{stock.name} now forwards {knob}: update '
                             'notes/exttemp-run9-2026-12-07.md §1.2 and this test')

    def test_forwarded_list_is_the_place_the_knobs_would_go(self):
        """Sanity: the launchers DO forward a list, so 'not forwarded' is meaningful."""
        for path in LAUNCHERS:
            text = path.read_text()
            self.assertIn('NAC_MOCK_VEHICLE_SECS=', text)
            self.assertIn('LD_PRELOAD=/tmp/nac/libNacMockVehicle.so', text)

    def test_qemu_rt3_does_forward_them(self):
        """The first hop is fixed; the loss is the second hop only.

        Pins the asymmetry the note describes: qemu_rt3 forwards to the guest,
        the guest launcher drops them at the helper.
        """
        text = (REPO / 'tools' / 'qemu_rt3.py').read_text()
        self.assertIn('NAC_MOCK_VEHICLE_SENSOR_RENAME', text)
        self.assertIn('NAC_MOCK_VEHICLE_PEER_RELISTEN', text)


class FlapIsDownstreamOfOwnership(unittest.TestCase):
    """Claim 2: the knob cannot disturb master startup."""

    def test_sensor_rename_tick_returns_unless_master_owned(self):
        src = mock_src()
        start = src.find('static void sensor_rename_tick(long long now)')
        end = src.find('/* The master owns org.ovip.uifwk only after', start)
        self.assertGreater(start, 0)
        self.assertGreater(end, start)
        body = src[start:end]
        self.assertIn('if (!g_master_owned) return;', body,
                      'sensor_rename_tick must stay behind the g_master_owned guard')

    def test_only_master_owner_tick_writes_g_master_owned(self):
        """One writer: no other path can arm the flap early."""
        src = mock_src()
        # Assignments to the global (declaration/definition excluded).
        writes = re.findall(r'^\s*g_master_owned\s*=\s*([^;]+);', src, re.M)
        self.assertEqual(writes, ['owned'],
                         f'g_master_owned has unexpected writers: {writes}')
        # And the one writer lives in master_owner_tick.
        start = src.find('static void master_owner_tick(void)')
        end = src.find('\n}', start)
        self.assertIn('g_master_owned = owned;', src[start:end])
        # It only ever writes the result of a NameHasOwner probe.
        self.assertIn('dbus_bus_name_has_owner(g_sys_conn, BROKER_DEST', src[start:end])

    def test_master_owner_tick_runs_before_sensor_rename_tick(self):
        """Ordering in the main loop: the owner probe feeds the flap, not vice versa."""
        src = mock_src()
        loop = src.find('carinfo_owner_tick();\n        carinfo_owned_kick_tick();')
        self.assertGreater(loop, 0)
        tail = src[loop:loop + 400]
        self.assertIn('master_owner_tick();', tail)
        self.assertIn('sensor_rename_tick(now);', tail)
        self.assertLess(tail.index('master_owner_tick();'),
                        tail.index('sensor_rename_tick(now);'))

    def test_peer_relisten_only_runs_after_a_failed_first_listen(self):
        """R-b's knob is inert when the first listen succeeded (run7/8's case)."""
        src = mock_src()
        start = src.find('static void peer_listen_and_ready(void)')
        end = src.find('\n}', start)
        body = src[start:end]
        self.assertRegex(
            body,
            r'if \(\(!g_server \|\| dbus_error_is_set\(&g_peer_err\)\) '
            r'&& g_peer_relisten\)',
            'relisten must stay behind a failed-first-listen condition')


class DiagnosisTool(unittest.TestCase):
    """Claim 3: the tool reads a console the way the note says."""

    @classmethod
    def setUpClass(cls):
        cls.tool = load_tool()

    def console(self, lines):
        f = tempfile.NamedTemporaryFile('w', suffix='.log', delete=False)
        f.write('\n'.join(lines) + '\n')
        f.close()
        self.addCleanup(os.unlink, f.name)
        return Path(f.name)

    def test_run6_is_a_control_with_fixture_before_master_and_no_registration(self):
        lines = self.tool.read_lines(RUN6)
        rec = self.tool.analyse(lines)
        self.assertEqual(rec['master_ownership'], 'owned')
        self.assertEqual(rec['plumbing'], 'never_reached_helper')
        self.assertEqual(rec['flap'], 'not_armed')
        self.assertEqual(rec['verdict'], 'control_no_knob')
        self.assertTrue(rec['fixture_before_master'],
                        'run6 seeded the PCL/AVAIL fixture before NAC_MASTER_START')
        # run6 registered nothing: its only post-start peer call is the handshake.
        self.assertEqual(rec['registration'], 'handshake_only')
        self.assertEqual(rec['peer_calls_after_start'], ['getDrivingState'])

    def test_stalled_run_with_lost_knob_is_b8_no_claim(self):
        """The run7/8 shape as synthetic lines: stall wins over the plumbing story."""
        lines = [
            'NAC_RT_EXT_TEMP_AVAIL=1 on the boot line means nothing here',
            'NAC_MOCK_VEHICLE_PEER_CONNECT',
            'NAC_MASTER_START attempt=1 t=1 fake_unit=x argv=y',
            'NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=18 total=18 ids=571,572,573,574,575,576,577,405,734',
            'NAC_MASTER_WAIT owned=0 wait=60s attempt=1 pid=1250 lived=0 comm=UIFwkMasterProc',
            'NAC_MASTER_START_FAILED attempts=2',
        ]
        rec = self.tool.analyse(lines, knob_requested=True)
        self.assertEqual(rec['master_ownership'], 'stalled')
        self.assertEqual(rec['plumbing'], 'never_reached_helper')
        self.assertEqual(rec['verdict'], 'b8_master_stall',
                         'a stalled lane is a B8 no-claim; the knobs are not implicated')

    def test_armed_but_no_flap_is_ra_not_tested(self):
        lines = [
            f'{ARMED} name=com.contiautomotive.sensor after_master=org.ovip.uifwk once=1',
            'NAC_MASTER_START attempt=1 t=1 fake_unit=x argv=y',
            'NAC_MASTER_WAIT owned=1 wait=24s attempt=1 pid=1 lived=0 comm=UIFwkMasterProc',
        ]
        rec = self.tool.analyse(lines)
        self.assertEqual(rec['plumbing'], 'armed')
        self.assertEqual(rec['verdict'], 'ra_not_tested')

    def test_armed_fired_after_master_and_registered_is_ra_confirmed(self):
        lines = [
            f'{ARMED} name=com.contiautomotive.sensor after_master=org.ovip.uifwk once=1',
            'NAC_MASTER_START attempt=1 t=1 fake_unit=x argv=y',
            'NAC_MASTER_WAIT owned=1 wait=24s attempt=1 pid=1 lived=0 comm=UIFwkMasterProc',
            f'{MASTER_OWNER} name=org.ovip.uifwk owned=1',
            'NAC_MOCK_VEHICLE_RENAME_BEGIN name=com.contiautomotive.sensor master=1 attempt=1',
            'NAC_MOCK_VEHICLE_RENAME_RELEASE name=com.contiautomotive.sensor rc=1',
            'NAC_MOCK_VEHICLE_RENAME_REQUEST name=com.contiautomotive.sensor rc=1',
            'NAC_MOCK_VEHICLE_RENAME rc=1 name=com.contiautomotive.sensor once=1 after_master=1',
            'NAC_MOCK_VEHICLE_PEER_CONNECT',
            'NAC_MOCK_VEHICLE_CALL conn=peer path=/x member=registerFor',
            'NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=18 total=18 '
            'ids=571,572,573,574,575,576,577,405,734,735,736,737,738,739,740,474,555,668',
        ]
        rec = self.tool.analyse(lines)
        self.assertEqual(rec['flap'], 'fired_after_master')
        self.assertIn(405, rec['register_ids_405'])
        self.assertEqual(rec['verdict'], 'ra_confirmed')

    def test_armed_fired_after_master_without_register_is_rb(self):
        lines = [
            f'{ARMED} name=com.contiautomotive.sensor after_master=org.ovip.uifwk once=1',
            'NAC_MASTER_START attempt=1 t=1 fake_unit=x argv=y',
            'NAC_MASTER_WAIT owned=1 wait=24s attempt=1 pid=1 lived=0 comm=UIFwkMasterProc',
            f'{MASTER_OWNER} name=org.ovip.uifwk owned=1',
            'NAC_MOCK_VEHICLE_RENAME rc=1 name=com.contiautomotive.sensor once=1 after_master=1',
            'NAC_MOCK_VEHICLE_PEER_CONNECT',
            'NAC_MOCK_VEHICLE_CALL conn=peer path=/x member=getDrivingState',
        ]
        rec = self.tool.analyse(lines)
        self.assertEqual(rec['registration'], 'handshake_only')
        self.assertEqual(rec['verdict'], 'rb_live')

    def test_registerfor_without_405_is_not_an_accept(self):
        """The accept rule needs 405 in the cumulative ids=, not just registerFor."""
        lines = [
            'NAC_MASTER_START attempt=1 t=1',
            'NAC_MASTER_WAIT owned=1 wait=9s attempt=1',
            'NAC_MOCK_VEHICLE_PEER_CONNECT',
            'NAC_MOCK_VEHICLE_CALL conn=peer path=/x member=registerFor',
            'NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=2 total=2 ids=404,480',
        ]
        rec = self.tool.analyse(lines)
        self.assertEqual(rec['verdict'], 'registered_but_wrong_ids')
        self.assertNotIn(405, rec['register_ids_405'])

    def test_register_before_master_start_is_not_counted(self):
        """A pre-start registration (CarInfo-like) must not satisfy the accept rule."""
        lines = [
            'NAC_MOCK_VEHICLE_PEER_CONNECT',
            'NAC_MOCK_VEHICLE_CALL conn=peer path=/x member=registerFor',
            'NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=18 total=18 ids=571,577,405',
            'NAC_MASTER_START attempt=1 t=1',
            'NAC_MASTER_WAIT owned=0 wait=60s attempt=1',
            'NAC_MASTER_START_FAILED attempts=2',
        ]
        rec = self.tool.analyse(lines)
        self.assertEqual(rec['registration'], 'none')
        self.assertEqual(rec['verdict'], 'b8_master_stall')

    def test_nul_and_cr_bytes_are_tolerated(self):
        """The guest UART interleaves NULs and CRs; the reader must not care."""
        f = tempfile.NamedTemporaryFile('wb', suffix='.log', delete=False)
        f.write(b'NAC_MASTER_START attempt=1 t=1\r\x00\n'
                b'NAC_MASTER_WAIT owned=1 wait=9s attempt=1\r\x00\n')
        f.close()
        self.addCleanup(os.unlink, f.name)
        rec = self.tool.analyse(self.tool.read_lines(Path(f.name)))
        self.assertEqual(rec['master_ownership'], 'owned')

    def test_check_exit_code_fails_closed_on_inconclusive(self):
        p = self.console(['nothing useful here'])
        self.assertEqual(self.tool.main([str(p), '--check']), 1)
        p2 = self.console(['NAC_MASTER_START attempt=1 t=1',
                           'NAC_MASTER_WAIT owned=1 wait=9s attempt=1'])
        self.assertEqual(self.tool.main([str(p2), '--check']), 0)

    def test_committed_run6_console_classifies_stably(self):
        """End-to-end over the committed console through the CLI path."""
        rec = self.tool.analyse(self.tool.read_lines(RUN6))
        self.assertEqual(rec['verdict'], 'control_no_knob')
        self.assertTrue(rec['fixture_before_master'])

    @unittest.skipUnless(all(Path(d).is_dir() for d in TMP_RUNS),
                         'run7/8 consoles are not committed (lead-owned /tmp evidence)')
    def test_live_run7_8_consoles_are_b8_stalls_with_inert_knobs(self):
        """If the lead's /tmp evidence is present, pin the note's actual finding."""
        for d in TMP_RUNS:
            console = self.tool.find_console(Path(d))
            rec = self.tool.analyse(self.tool.read_lines(console), knob_requested=True)
            self.assertEqual(rec['master_ownership'], 'stalled', d)
            self.assertEqual(rec['plumbing'], 'never_reached_helper', d)
            self.assertEqual(rec['verdict'], 'b8_master_stall', d)
            self.assertFalse(rec['fixture_before_master'], d)


class FixtureForwardingRegression(unittest.TestCase):
    """§3: the ext-temp fixture forwards were dropped by merge 485db123.

    This test is expected to FAIL once the lead restores the three names; that is
    the fix landing. It is written as an xfail-on-fix so the suite stays green
    while still naming the defect loudly in its message.
    """

    def test_fixture_forwards_are_missing_on_this_tree(self):
        src = (REPO / 'tools' / 'qemu_rt3.py').read_text()
        missing = [k for k in ('EXT_TEMP_AVAIL', 'EXT_TEMP_WAIT',
                               'NAC_MOCK_EXT_TEMP_RAW') if k not in src]
        if not missing:
            self.skipTest('the §3 forwards are restored: update '
                          'notes/exttemp-run9-2026-12-07.md §3 and delete this test')
        # The regression is real and still live: say exactly what is missing.
        self.assertIn('EXT_TEMP_AVAIL', missing,
                      f'partially restored? still missing: {missing}')
        self.assertIn('NAC_MOCK_EXT_TEMP_RAW', missing)


class NoteContract(unittest.TestCase):
    """The run plan note must stay honest and self-consistent."""

    def test_note_exists_and_names_the_verdict(self):
        text = NOTE.read_text()
        self.assertIn('The rename/relisten knobs are NOT implicated', text)
        self.assertIn('inert', text)
        self.assertIn('SENSOR_RENAME_ARMED', text)

    def test_note_carries_the_honesty_triple(self):
        text = NOTE.read_text()
        for claim in ('vehicle_tested=false', 'installable=false',
                      'installability_verified=false'):
            self.assertIn(claim, text)

    def test_note_lists_every_variant_and_the_accept_rule(self):
        text = NOTE.read_text()
        for v in ('variant A', 'variant B', 'variant C', 'variant D', 'variant E'):
            self.assertIn(v, text)
        self.assertIn('cumulative `ids=` contains `405`', text)
        self.assertIn('rejected', text)   # getDrivingState-only connections

    def test_note_does_not_claim_a_runtime_result(self):
        text = NOTE.read_text()
        lower = text.lower()
        for bad in ('we confirmed', 'run9 passed', 'run9 owns', 'verified owned=1'):
            self.assertNotIn(bad, lower)
        self.assertIn('No QEMU was started', text)


if __name__ == '__main__':
    unittest.main()
