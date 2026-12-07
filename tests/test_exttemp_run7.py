#!/usr/bin/env python3
"""Offline contract tests for the ext-temp run7 mock knobs (R-a / R-b).

No QEMU, no guest, no firmware bytes. Three claims are pinned here:

  * the two new knobs (NAC_MOCK_VEHICLE_SENSOR_RENAME, ..._PEER_RELISTEN) are
    opt-in and OFF by default, so an unchanged lane behaves exactly as before
    (no post-start ReleaseName/RequestName, one historical dbus_server_listen,
    no new boot-path marker);
  * the rename path is bounded (once) and only fires after the master owns
    org.ovip.uifwk and while this mock holds com.contiautomotive.sensor;
  * the marker grammar the run-plan note greps for is present, and the accept
    rule ("a registerFor-bearing peer connection after NAC_MASTER_START whose
    cumulative ids= contains 405; reject connections whose only peer call is
    getDrivingState") reads a console the way the note says.

The C source is inspected as text; tests/test_exttemp_run7.py also compiles it
with a host compiler when one is available (a syntax check only -- the ARM
build is the lead's prepare_rt run and stays UNVERIFIED here).
"""
import os
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
MOCK_SRC = REPO / 'emulator-rt' / 'guest-src' / 'nac_mock_vehicle.c'
BUILD = REPO / 'emulator-rt' / 'guest-src' / 'build_mock_vehicle.sh'
NOTE = REPO / 'notes' / 'exttemp-run7-2026-12-07.md'

SENSOR_NAME = 'com.contiautomotive.sensor'
MASTER_NAME = 'org.ovip.uifwk'


def src() -> str:
    return MOCK_SRC.read_text()


class OptInDefaultOff(unittest.TestCase):
    """The default path must be the historical path."""

    def test_both_knobs_are_documented_in_the_preamble(self):
        s = src()
        self.assertIn('NAC_MOCK_VEHICLE_SENSOR_RENAME', s)
        self.assertIn('NAC_MOCK_VEHICLE_PEER_RELISTEN', s)

    def test_flags_default_to_zero_and_reject_anything_but_exactly_1(self):
        s = src()
        # Strict '1' (nothing after it), so '10' or '1x' cannot arm a knob.
        self.assertIn('g_sensor_rename = rn && rn[0] == \'1\' && !rn[1];', s)
        self.assertIn('g_peer_relisten = pr && pr[0] == \'1\' && !pr[1];', s)
        # Both globals initialise to 0 (static storage) and the tick functions
        # return immediately when the knob is off.
        self.assertRegex(s, r'static int g_sensor_rename;\s')
        self.assertRegex(s, r'static int g_peer_relisten;\s')
        self.assertRegex(s, r'if \(!g_sensor_rename \|\| g_sensor_rename_state != 0\) return;')
        self.assertRegex(s, r'if \(!g_sensor_rename \|\| !g_sys_conn\) return;')

    def test_no_rename_or_release_on_the_default_boot_path(self):
        """The ReleaseName *call* may only appear inside sensor_rename_tick."""
        s = src()
        call = 'dbus_bus_release_name(g_sys_conn'
        body = s[s.index('static void sensor_rename_tick'):]
        body = body[:body.index('/* The master owns org.ovip.uifwk')]
        self.assertEqual(s.count(call), 1)
        self.assertIn(call, body)
        # And it is unreachable unless the opt-in flag is 1 (guard is the
        # first statement of the function that contains the call).
        func = s[s.index('static void sensor_rename_tick'):]
        guard = func.index('if (!g_sensor_rename')
        self.assertLess(guard, func.index(call))
    def test_ctor_listen_is_the_historical_call(self):
        """The unconditional listen is dbus_server_listen(SENSOR_BUS_ADDR, ...)
        with no unlink before it; the unlink lives only in the opt-in retry."""
        s = src()
        listen = s[s.index('static void peer_listen_and_ready'):]
        listen = listen[:listen.index('static int object_introspectable')]
        first = listen.index('dbus_server_listen(SENSOR_BUS_ADDR')
        self.assertNotIn('unlink', listen[:first])
        self.assertIn('g_peer_relisten', listen)
        # The retry (and only the retry) unlinks the stale socket path.
        retry = s[s.index('static int peer_relisten_fallback'):]
        retry = retry[:retry.index('static void peer_listen_and_ready')]
        self.assertIn('unlink(path)', retry)
        self.assertIn('kill(prev, 0)', retry)

    def test_ids_raw_and_fixture_are_untouched(self):
        """The note's do-not-change list: 405, raw 117 path, PCL fixture 01."""
        s = src()
        self.assertIn('case 405: buf[0] = (unsigned char)ext_temp_raw(); return 1;', s)
        self.assertIn('#define EXT_TEMP_RAW_DEFAULT 185', s)
        self.assertIn('NAC_MOCK_EXT_TEMP_RAW', s)
        # 405 is in the mock's own sensor list; nothing renamed ids.
        self.assertIn('static const int32_t known[] = { 405, 571, 572', s)
        # The fixture itself is the lead's hmi-start.sh block, not this file.
        start = (REPO / 'emulator-rt' / 'guest' / 'hmi-start.sh').read_text()
        self.assertIn('NAC_EXT_TEMP_AVAIL_SEED key=ERG_OVIP_AD4_BTEL_T_EXT_000 value=01', start)


class RenameOnceOnly(unittest.TestCase):
    """R-a must fire at most once, after the master, and never steal a name."""

    def setUp(self):
        s = src()
        self.body = s[s.index('static void sensor_rename_tick'):]
        self.body = self.body[:self.body.index('/* The master owns org.ovip.uifwk')]

    def test_guards_precede_the_flap(self):
        b = self.body
        i_knob = b.index('if (!g_sensor_rename')
        i_master = b.index('if (!g_master_owned) return;')
        i_owner = b.index('sensor_name_owned_by_mock()')
        i_release = b.index('dbus_bus_release_name')
        self.assertLess(i_knob, i_master)
        self.assertLess(i_master, i_owner)
        self.assertLess(i_owner, i_release)

    def test_state_becomes_done_and_blocks_a_second_flap(self):
        self.assertIn('g_sensor_rename_state = 1;', self.body)
        # The first line of the tick short-circuits once the state is not 0.
        self.assertTrue(self.body.splitlines()[4].strip().startswith('if (!g_sensor_rename'))

    def test_foreign_owner_is_never_touched(self):
        self.assertIn('NAC_MOCK_VEHICLE_RENAME_SKIP reason=owner_not_mock', self.body)
        # An error reply from GetNameOwner means "somebody else owns it".
        helper = src()[src().index('static int sensor_name_owned_by_mock'):]
        helper = helper[:helper.index('static void dither_ms')]
        self.assertIn('cstreq(o, mine)) ? 1 : -1', helper)

    def test_attempts_are_bounded(self):
        self.assertIn('g_sensor_rename_attempts >= 3', self.body)
        self.assertIn('NAC_MOCK_VEHICLE_RENAME_FAIL reason=attempts_exhausted', self.body)

    def test_master_detection_uses_the_existing_owner_marker(self):
        tick = src()[src().index('static void master_owner_tick'):]
        tick = tick[:tick.index('/* R-b secondary')]
        self.assertIn('dbus_bus_name_has_owner(g_sys_conn, BROKER_DEST', tick)
        self.assertIn('NAC_MOCK_VEHICLE_MASTER_OWNER', tick)

    def test_ticks_run_in_the_main_loop(self):
        s = src()
        loop = s[s.index('while ((mono_ms() - start)'):]
        loop = loop[:loop.index('NAC_MOCK_VEHICLE_DONE')]
        self.assertIn('master_owner_tick();', loop)
        self.assertIn('sensor_rename_tick(now);', loop)


class MarkerGrammar(unittest.TestCase):
    """Every marker the run-plan note greps for exists in the source."""

    def test_rename_markers(self):
        s = src()
        for marker in ('NAC_MOCK_VEHICLE_SENSOR_RENAME_ARMED',
                       'NAC_MOCK_VEHICLE_MASTER_OWNER',
                       'NAC_MOCK_VEHICLE_RENAME_BEGIN',
                       'NAC_MOCK_VEHICLE_RENAME_RELEASE',
                       'NAC_MOCK_VEHICLE_RENAME_REQUEST',
                       'NAC_MOCK_VEHICLE_RENAME_SKIP',
                       'NAC_MOCK_VEHICLE_RENAME_FAIL',
                       'NAC_MOCK_VEHICLE_RENAME rc=1'):
            self.assertIn(marker, s, marker)

    def test_relisten_markers(self):
        s = src()
        for marker in ('NAC_MOCK_VEHICLE_PEER_RELISTEN_ARMED',
                       'NAC_MOCK_VEHICLE_PEER_RELISTEN ',
                       'NAC_MOCK_VEHICLE_PEER_RELISTEN_SKIP',
                       'NAC_MOCK_VEHICLE_PEER_LISTEN_FAIL'):
            self.assertIn(marker, s, marker)

    def test_a_successful_flap_logs_the_accept_line(self):
        """`NAC_MOCK_VEHICLE_RENAME rc=1 ... once=1 after_master=1` is the one
        line the run plan treats as 'R-a fired'."""
        line = [l for l in src().splitlines() if 'NAC_MOCK_VEHICLE_RENAME rc=' in l][0]
        self.assertIn('rc=1', line)
        self.assertIn('once=1', line)
        self.assertIn('after_master=1', line)


class LogAcceptRule(unittest.TestCase):
    """The accept rule from the note, exercised on synthetic consoles.

    Implemented here the way the note states it so the run plan and the test
    cannot drift: a peer connection is a *registration* connection iff it
    carries a registerFor call, and its cumulative REGISTER ids must include
    405. A connection whose only peer call is getDrivingState is the plugin
    handshake and is rejected.
    """

    @staticmethod
    def verdict(log: str) -> dict:
        lines = log.splitlines()
        master = next((i for i, l in enumerate(lines) if 'NAC_MASTER_START ' in l), None)
        fired = any('NAC_MOCK_VEHICLE_RENAME rc=1' in l for l in lines)
        if master is None:
            return {'fired': fired, 'registered': False, 'reason': 'no_master_start'}
        # A "connection" is the span from a PEER_CONNECT to the next one (or
        # to the end). Only spans after the master start count.
        spans, cur = [], None
        for l in lines[master:]:
            if 'NAC_MOCK_VEHICLE_PEER_CONNECT' in l:
                if cur is not None:
                    spans.append(cur)
                cur = []
            elif cur is not None:
                cur.append(l)
        if cur is not None:
            spans.append(cur)
        for span in spans:
            calls = [l for l in span if 'NAC_MOCK_VEHICLE_CALL conn=peer' in l]
            if not any('member=registerFor' in l for l in calls):
                continue
            for l in span:
                m = re.search(r'NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=\d+ '
                              r'total=(\d+) ids=([0-9,]+)', l)
                if not m:
                    continue
                ids = {int(x) for x in m.group(2).split(',') if x}
                if 405 in ids:
                    return {'fired': fired, 'registered': True,
                            'reason': 'registerFor_405'}
        # Say which shape we saw, not just "no".
        if any('getDrivingState' in l for span in spans for l in span) and \
                not any('member=registerFor' in l for span in spans for l in span):
            return {'fired': fired, 'registered': False, 'reason': 'driving_state_only'}
        return {'fired': fired, 'registered': False, 'reason': 'no_registerFor_405'}

    PRE = ('NAC_MOCK_VEHICLE_PEER_CONNECT\n'
           'NAC_MOCK_VEHICLE_CALL conn=peer path=/com/contiautomotive/sensorserver '
           'iface=com.contiautomotive.sensor.ISensorServer member=registerFor\n'
           'NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=1 total=1 ids=404\n')

    def test_run6_shape_is_not_registered(self):
        """run6: pre-master registration, then a post-start connection whose
        only peer call is getDrivingState -> R-a not fired, not registered."""
        log = (self.PRE
               + 'NAC_MASTER_START attempt=1\n'
               + 'NAC_MASTER_WAIT owned=1 wait=9s attempt=1\n'
               + 'NAC_MOCK_VEHICLE_SOCKADDR addr=unix:path=/tmp/nac-sensor-bus\n'
               + 'NAC_MOCK_VEHICLE_PEER_CONNECT\n'
               + 'NAC_MOCK_VEHICLE_CALL conn=peer path=/com/contiautomotive/sensorserver '
                 'iface=com.contiautomotive.sensor.ISensorServer member=getDrivingState\n')
        self.assertEqual(self.verdict(log),
                         {'fired': False, 'registered': False, 'reason': 'driving_state_only'})

    def test_pre_master_registration_does_not_count(self):
        log = (self.PRE + 'NAC_MASTER_START attempt=1\n')
        self.assertFalse(self.verdict(log)['registered'])

    def test_post_start_registerFor_with_405_accepts(self):
        ids = ('571,572,573,574,575,576,577,405,734,735,736,737,738,739,740,474,555,668')
        log = ('NAC_MASTER_START attempt=1\n'
               'NAC_MOCK_VEHICLE_SENSOR_RENAME_ARMED name=com.contiautomotive.sensor '
               'after_master=org.ovip.uifwk once=1\n'
               'NAC_MOCK_VEHICLE_MASTER_OWNER name=org.ovip.uifwk owned=1\n'
               'NAC_MOCK_VEHICLE_RENAME rc=1 name=com.contiautomotive.sensor once=1 after_master=1\n'
               'NAC_MOCK_VEHICLE_SOCKADDR addr=unix:path=/tmp/nac-sensor-bus\n'
               'NAC_MOCK_VEHICLE_PEER_CONNECT\n'
               'NAC_MOCK_VEHICLE_CALL conn=peer path=/com/contiautomotive/sensorserver '
               'iface=com.contiautomotive.sensor.ISensorServer member=registerFor\n'
               f'NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=18 total=18 ids={ids}\n')
        self.assertEqual(self.verdict(log),
                         {'fired': True, 'registered': True, 'reason': 'registerFor_405'})

    def test_registerFor_without_405_is_not_registered(self):
        log = ('NAC_MASTER_START attempt=1\n'
               'NAC_MOCK_VEHICLE_PEER_CONNECT\n'
               'NAC_MOCK_VEHICLE_CALL conn=peer path=/com/contiautomotive/sensorserver '
               'iface=com.contiautomotive.sensor.ISensorServer member=registerFor\n'
               'NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=2 total=2 ids=404,480\n')
        v = self.verdict(log)
        self.assertFalse(v['registered'])
        self.assertEqual(v['reason'], 'no_registerFor_405')

    def test_driving_state_then_registerFor_on_the_same_connection_accepts(self):
        """The union observable: a connection may carry the handshake first."""
        log = ('NAC_MASTER_START attempt=1\n'
               'NAC_MOCK_VEHICLE_PEER_CONNECT\n'
               'NAC_MOCK_VEHICLE_CALL conn=peer path=/com/contiautomotive/sensorserver '
               'iface=com.contiautomotive.sensor.ISensorServer member=getDrivingState\n'
               'NAC_MOCK_VEHICLE_CALL conn=peer path=/com/contiautomotive/sensorserver '
               'iface=com.contiautomotive.sensor.ISensorServer member=registerFor\n'
               'NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=17 total=17 '
               'ids=571,572,573,574,575,576,577,405,734,735,736,737,738,739,740,474,555\n'
               'NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=1 total=18 ids=668\n')
        self.assertTrue(self.verdict(log)['registered'])


class HostSyntaxCheck(unittest.TestCase):
    """A host syntax check only. The ARM cross build is prepare_rt's job."""

    def test_source_parses_on_the_host(self):
        cc = shutil.which('clang') or shutil.which('cc')
        if not cc:
            self.skipTest('no host compiler')
        proc = subprocess.run(
            [cc, '-fsyntax-only', '-std=gnu89',
             '-Wno-builtin-requires-header',
             '-Wno-incompatible-library-redeclaration',
             '-Wno-comment', str(MOCK_SRC)],
            capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_release_name_is_a_declared_libdbus_symbol(self):
        """The shim declares its own ABI (no headers in the sysroot)."""
        self.assertIn('extern int dbus_bus_release_name(pointer, const char *, void *);',
                      src())
        self.assertIn('extern pointer dbus_bus_get_unique_name(pointer);', src())

    def test_build_script_is_unchanged_and_still_targets_the_guest_abi(self):
        s = BUILD.read_text()
        self.assertIn('arm-linux.3.10.0-gnueabihf.2.18', s)
        self.assertIn('nac_mock_vehicle.c', s)


class EnvForwarding(unittest.TestCase):
    """The knobs have to reach the helper, or a run measures nothing.

    host (NAC_RT_*/NAC_MOCK_*) -> guest env -> the helper's own Environment=.
    The stock lane spells the mock's env out in its own unit, so both paths
    are asserted here; a missing forward is the exact failure the media CAS
    lane hit (host passed the key, guest never saw it).

    These three live in the lead's files (tools/qemu_rt3.py, the two
    20-vehicle-status.sh hooks, tools/stock_full_boot.py), which this package
    is not allowed to edit. They are marked expectedFailure so the suite is
    green on this branch while still naming the open work: when the lead lands
    the forwarding, remove the decorator and they turn into real guards.
    """

    @unittest.expectedFailure
    def test_qemu_rt3_forwards_the_rename_knob(self):
        text = (REPO / 'tools' / 'qemu_rt3.py').read_text()
        self.assertIn('NAC_MOCK_VEHICLE_SENSOR_RENAME', text)
        self.assertIn('NAC_MOCK_VEHICLE_PEER_RELISTEN', text)

    @unittest.expectedFailure
    def test_stock_lane_units_spell_the_knob_out(self):
        boot = (REPO / 'tools' / 'stock_full_boot.py').read_text()
        self.assertIn('NAC_MOCK_VEHICLE_SENSOR_RENAME', boot)

    @unittest.expectedFailure
    def test_service_hook_hands_the_knob_to_the_helper(self):
        for rel in ('emulator-rt/guest/services.d/20-vehicle-status.sh',
                    'emulator-rt/guest/stock-overlay/scripts/mocks/20-vehicle-status.sh'):
            s = (REPO / rel).read_text()
            self.assertIn('NAC_MOCK_VEHICLE_SENSOR_RENAME=', s, rel)

    def test_helper_reads_only_the_documented_names(self):
        """No hidden NAC_RT_ alias: the lead must forward these exact keys."""
        s = src()
        self.assertEqual(s.count('getenv("NAC_MOCK_VEHICLE_SENSOR_RENAME")'), 1)
        self.assertEqual(s.count('getenv("NAC_MOCK_VEHICLE_PEER_RELISTEN")'), 1)


class RunPlanNote(unittest.TestCase):
    def test_note_exists_and_carries_the_gated_command(self):
        if not NOTE.exists():
            self.fail('notes/exttemp-run7-2026-12-07.md is missing')
        s = NOTE.read_text()
        self.assertIn('tools/qemu_gate.sh', s)
        self.assertIn('six_tile_witness', s)
        self.assertIn('NAC_MOCK_VEHICLE_SENSOR_RENAME=1', s)
        self.assertIn('SIX_EVIDENCE=', s)
        self.assertIn('NAC_RT_EXT_TEMP_AVAIL=1', s)
        self.assertIn('NAC_MOCK_EXT_TEMP_RAW=117', s)
        # Honesty invariants and the rejected shape.
        self.assertIn('vehicle_tested=false', s)
        self.assertIn('installable=false', s)
        self.assertIn('getDrivingState', s)

    def test_note_grep_blocks_are_in_the_re_res_order(self):
        s = NOTE.read_text()
        a = s.index('# ---- A.')
        b = s.index('# ---- B.')
        c = s.index('# ---- C.')
        d = s.index('# ---- D.')
        e = s.index('# ---- E.')
        f = s.index('# ---- F.')
        self.assertTrue(a < b < c < d < e < f)


if __name__ == '__main__':
    unittest.main()
