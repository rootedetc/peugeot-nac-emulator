#!/usr/bin/env python3
"""Offline unit tests for tools/climate_g4_readout.py (no QEMU, no guest).

Every fixture below is a console line the shipped code or the shipped launcher
prints, quoted from the pinned static RE (notes/re/climate-ownership-2026-12-07.md)
or from a kept run's console. Nothing here asserts a runtime result: the tests
pin the READOUT's decision table, including its refusal to turn an absent line
into a negative claim.
"""
import hashlib
import json
import sys
import unittest
import zlib
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import climate_g4_readout as R  # noqa: E402

SERVICE = 'com.ovip.hmi.ClimateService'
ALIAS = 'com.ovip.hmi.ClimateHMIService'

CLIMATE_IDS = ('407,482,634,641,642,643,644,645,646,647,648,649,650,651,652,'
               '653,654,655,656,659,718,719,720,741')


def report(owned=0, alias=0):
    """The guest's NAC_TILE_CLIMATE_REPORT ownership block, verbatim shape."""
    return [
        'NAC_TILE_CLIMATE_REPORT begin',
        f'NAC_TILE_CLIMATE_BUS expected={SERVICE} alias={ALIAS} '
        f'path=/OClimateHMIService iface={ALIAS}',
        f'NAC_TILE_CLIMATE_OWNER name={SERVICE} owned={owned}',
        f'NAC_TILE_CLIMATE_OWNER name={ALIAS} owned={alias}',
        'NAC_TILE_CLIMATE_REPORT end',
    ]


CLASS_HDR = ('ClimateDataServiceRegister::registerService: CClimateHMILib'
             ' Ver: logger')
CREATE = ('ClimateDataServiceRegister::registerService: invoking method '
          'createAdaptor of m_pClimateAdaptorPlugin')
REGISTERED = ('ClimateHMIServiceStub::createAdaptor: Service was registered '
              'over systemBus')
CONFIG_OK = 'ClimateHMIServiceStub::createAdaptor: DBus service config OK, create adaptor'
G2 = 'ClimateDataServiceRegister::registerService:m_pServiceImpl is NULL'
G3 = ('ClimateDataServiceRegister::registerService: m_pClimateAdaptorPlugin '
      'is NULL, AdaptorPlugin not initialized')


class OwnershipSplit(unittest.TestCase):
    """R1: the one line that separates G3 from G6."""

    def test_g3_when_the_adaptor_plugin_is_null(self):
        res = R.ownership(report() + ['Interface found'] + [G3])
        self.assertEqual(res['split'], 'G3')
        self.assertIn('QSF', res['reason'])

    def test_g6_when_create_adaptor_ran_but_register_service_failed(self):
        res = R.ownership(report() + ['Interface found', 'accessGranted: true',
                                      CREATE])
        self.assertEqual(res['split'], 'G6')
        self.assertIn(SERVICE, res['reason'])
        # G6 never claims the adaptor plugin was missing.
        self.assertNotIn('QSF', res['reason'])

    def test_g3_beats_g6_when_both_phrases_appear(self):
        # A retry can print both; the QSF failure is the first gate and must
        # not be reported as a registerService failure.
        res = R.ownership(report() + [G3, CREATE])
        self.assertEqual(res['split'], 'G3')

    def test_owned_needs_the_bus_and_the_app_line(self):
        res = R.ownership(report(owned=1) + [CREATE, REGISTERED, CONFIG_OK])
        self.assertEqual(res['split'], 'owned')
        self.assertIs(res['owned'], True)

    def test_owner_pid_line_does_not_erase_a_real_ownership_answer(self):
        # B21: the guest prints an OWNER_PID line (name= but no owned=) right
        # after a real OWNER owned=1. It matches the ownership substring, so
        # the readout must not let it overwrite the authoritative answer.
        lines = report(owned=1)
        lines.insert(3, f'NAC_TILE_CLIMATE_OWNER_PID name={SERVICE}    uint32 3120')
        self.assertEqual(R._owner_answer(lines), (True, False))
        res = R.ownership(lines + [CREATE, REGISTERED, CONFIG_OK])
        self.assertIs(res['owned'], True)
        self.assertEqual(res['split'], 'owned')

    def test_config_ok_without_bus_owner_is_a_contradiction(self):
        res = R.ownership(report(owned=0) + [CREATE, CONFIG_OK])
        self.assertEqual(res['split'], 'contradiction')

    def test_bus_owner_without_config_ok_is_a_contradiction(self):
        # Something else could own the name (a stolen name destroys G4).
        res = R.ownership(report(owned=1) + [CREATE])
        self.assertEqual(res['split'], 'contradiction')

    def test_g2_is_reported_before_any_plugin_question(self):
        res = R.ownership(report() + [G2])
        self.assertEqual(res['split'], 'G2')

    def test_no_report_and_no_app_line_is_no_app_trace_not_a_negative(self):
        res = R.ownership(['NAC_TILE_START_BEGIN tile=climate mode=start'])
        self.assertEqual(res['split'], 'no_app_trace')
        self.assertIsNone(res['owned'])

    def test_alias_is_never_an_ownership_expectation(self):
        # The alias can never be owned; a run where only the alias answer is
        # missing must not read as "the app failed to register".
        res = R.ownership(
            ['NAC_TILE_CLIMATE_OWNER name=%s owned=0' % SERVICE])
        self.assertIsNone(res['alias_owned'])

    def test_mangled_note_line_is_flagged_not_read_as_an_app_line(self):
        line = ('  1 `Interface found … createAdaptor`) or stopped earlier.    '
                '<-- a note, not a run line')
        res = R.ownership(report(owned=0) + [line])
        self.assertTrue(res['suspicious_lines'])
        # The suspicious line must not be able to satisfy the G3-vs-G6 split.
        self.assertNotEqual(res['split'], 'G6')


class TemperatureSurface(unittest.TestCase):
    """R2: values are read or explicitly unread - never defaulted."""

    def test_absent_surface_is_unread_not_defaulted(self):
        t = R.temperature_surface(report())
        self.assertFalse(t['seen']['frontLeftTemperature'])
        self.assertIsNone(t['frontLeftTemperature']['min'])
        self.assertIsNone(t['frontLeftTemperature']['step'])

    def test_flat_property_lines_are_read(self):
        t = R.temperature_surface([
            'CLIMATE frontLeftTemperature: ClimateTemperature(0x1)',
            'frontLeftTemperature.min: 15',
            'frontLeftTemperature.max: 30',
            'frontLeftTemperature.step: 0.5',
            'frontLeftTemperature.temperatureType: 1',
        ])
        fl = t['frontLeftTemperature']
        self.assertTrue(t['seen']['frontLeftTemperature'])
        self.assertEqual(fl['min'], '15')
        self.assertEqual(fl['max'], '30')
        self.assertEqual(fl['step'], '0.5')
        self.assertEqual(fl['temperatureType'], '1')

    def test_header_then_properties_is_supported(self):
        t = R.temperature_surface([
            'frontLeftTemperature:',
            'min = 14',
            'max = 28',
            'step = 0.5',
        ])
        self.assertEqual(t['frontLeftTemperature']['min'], '14')
        self.assertEqual(t['frontLeftTemperature']['max'], '28')

    def test_values_of_two_objects_do_not_mix(self):
        t = R.temperature_surface([
            'frontLeftTemperature.min: 15',
            'frontRightTemperature.min: 16',
        ])
        self.assertEqual(t['frontLeftTemperature']['min'], '15')
        self.assertEqual(t['frontRightTemperature']['min'], '16')

    def test_level_object_uses_its_own_keys(self):
        t = R.temperature_surface(['temperatureLevel:', 'min: 0', 'max: 7',
                                   'stepSize: 1', 'value: 3'])
        self.assertEqual(t['temperatureLevel']['stepSize'], '1')


class IdMap(unittest.TestCase):
    """R3: invert the registration line; never invent a name->quantity map."""

    def _lines(self):
        return [
            f'NAC_MOCK_VEHICLE_REGISTER n=24 ids={CLIMATE_IDS}',
            f'NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=24 total=24 ids={CLIMATE_IDS}',
        ]

    def test_value_inverts_to_the_registered_id(self):
        m = R.id_map(self._lines() + [
            'Received signal SIG_ID_ETAT_MONO with value: 3'])
        self.assertEqual(m['registration']['n'], 24)
        self.assertEqual(m['bound'], [{'name': 'SIG_ID_ETAT_MONO', 'value': 3,
                                       'id': 634}])

    def test_both_spellings_in_this_build_are_read(self):
        m = R.id_map(self._lines() + [
            'Received SIG_ID_TYPE_DIR with value: 1',
            'Received signal SIG_ID_PULS_AV with value: 2',
        ])
        got = {row['name']: row['id'] for row in m['bound']}
        self.assertEqual(got, {'SIG_ID_TYPE_DIR': 407, 'SIG_ID_PULS_AV': 482})

    def test_bare_received_signal_line_is_unbound_not_fitted(self):
        m = R.id_map(self._lines() + ['Received signal:'])
        self.assertEqual(m['bound'], [])
        self.assertEqual(m['unbound'], [{'name': '', 'value': None}])

    def test_out_of_range_value_is_unbound(self):
        m = R.id_map(self._lines() + [
            'Received signal SIG_ID_X with value: 99'])
        self.assertEqual(m['bound'], [])
        self.assertEqual(m['unbound'][0]['value'], 99)

    def test_duplicate_values_are_visible(self):
        m = R.id_map(self._lines() + [
            'Received signal SIG_ID_A with value: 4',
            'Received signal SIG_ID_B with value: 4',
        ])
        self.assertEqual(m['duplicate_values'], {4: ['SIG_ID_A', 'SIG_ID_B']})

    def test_no_registration_is_unmeasured(self):
        m = R.id_map(['Received signal SIG_ID_A with value: 1'])
        self.assertIsNone(m['registration'])
        self.assertIn('unmeasured', m['note'])

    def test_truncated_registration_is_not_used(self):
        m = R.id_map(['NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=40 total=40 '
                      'ids=1,2,3,...'])
        self.assertIsNone(m['registration'])

    def test_registration_without_received_lines_says_unmeasured(self):
        m = R.id_map(self._lines())
        self.assertEqual(m['bound'], [])
        self.assertIn('unmeasured', m['note'])

    def test_mock_lines_are_not_mistaken_for_received_lines(self):
        self.assertEqual(R.received(['NAC_MOCK_VEHICLE_SET call=1 n=4']), [])


class FrameRule(unittest.TestCase):
    """The accept rule for a REAL climate frame."""

    # The witness's own floor is >4000 non-black pixels (climate_witness.py
    # nb > 4000): 4500 px clears it, 2000 px does not.
    PIXELS = 4500

    def _rgb(self, n, value=b'\x10\x20\x30'):
        return value * n

    def test_identical_to_hmi_is_rejected(self):
        px = self._rgb(self.PIXELS)
        ok, why = R.frame_rule(px, px)
        self.assertFalse(ok)
        self.assertIn('identical', why)

    def test_missing_hmi_frame_is_unproven(self):
        ok, why = R.frame_rule(self._rgb(self.PIXELS), None)
        self.assertFalse(ok)
        self.assertIn('unproven', why)

    def test_missing_climate_frame_is_rejected(self):
        ok, _ = R.frame_rule(None, self._rgb(self.PIXELS))
        self.assertFalse(ok)

    def test_different_size_is_rejected(self):
        ok, why = R.frame_rule(self._rgb(self.PIXELS), self._rgb(1500))
        self.assertFalse(ok)
        self.assertIn('size', why)

    def test_different_frame_with_enough_pixels_passes_the_pixel_gate(self):
        hmi = bytearray(self._rgb(self.PIXELS))
        climate = bytearray(hmi)
        # Same shape, one pixel painted differently: only the pixel gate is
        # allowed to pass here - the markers still decide G4.
        climate[0:3] = b'\x30\x40\x50'
        ok, why = R.frame_rule(bytes(climate), bytes(hmi))
        self.assertTrue(ok)
        self.assertIn('still only pixels', why)

    def test_black_climate_frame_is_rejected(self):
        ok, why = R.frame_rule(b'\x00\x00\x00' * self.PIXELS,
                               self._rgb(self.PIXELS))
        self.assertFalse(ok)
        self.assertIn('non-black', why)

    def test_dark_different_frame_is_rejected(self):
        # 2000 non-black pixels is the size of the 2026-11-28 captures: below
        # the floor, so it must never be promoted to a screen.
        ok, why = R.frame_rule(self._rgb(2000, b'\x00\x00\x01'),
                               self._rgb(2000))
        self.assertFalse(ok)
        self.assertIn('non-black', why)

    def test_floor_matches_the_witness_threshold(self):
        witness = (REPO / 'tools' / 'climate_witness.py').read_text()
        self.assertIn('nb > 4000', witness)
        # Exactly at the witness floor is a pass for the witness, so the
        # readout must not be stricter than the run it judges.
        ok, _ = R.frame_rule(b'\x10\x20\x30' * 4001,
                             b'\x10\x20\x31' * 4001)
        self.assertTrue(ok)


class DltAdjunct(unittest.TestCase):
    """R1 adjunct: the hash-verified filtered DLT export, climate-service
    records only, and only for the owned=1-without-console-config-OK case.

    Lines quoted from the kept 2026-12-10 slot-3 run's
    app-logs/nac-dlt-receive.log (SHA-256 pinned in that run's
    guest-artifacts.json).
    """

    DLT_CREATE = ('2010/12/13 14:15:01.978000   16435640 063 ECU1 CLAP CLHM '
                  'log info V 1 [ void ClimateDataServiceRegister::'
                  'registerService() invoking method createAdaptor of '
                  'm_pClimateAdaptorPlugin]')
    DLT_REGISTERED = ('2010/12/13 14:15:01.986000   16435720 020 ECU1 CLAP '
                      'FWKT log warn V 1 [QObject* ClimateHMIServiceStub::'
                      'createAdaptor(QObject*) Service was registered over '
                      f'systemBus {SERVICE}]')
    DLT_CONFIG_OK = ('2010/12/13 14:15:01.988000   16435740 021 ECU1 CLAP '
                     'FWKT log warn V 1 [QObject* ClimateHMIServiceStub::'
                     'createAdaptor(QObject*) DBus service config OK, '
                     'create adaptor]')
    # The generic framework adaptor prints the SAME config-OK phrase, but it
    # registers com.ovip.uifwk.internalApplicationService - never R1 evidence.
    DLT_UIAP_CONFIG_OK = ('2010/12/13 14:15:01.931978   15795360 186 ECU1 UIAP '
                          'FWKT log info V 1 [ virtual QObject* '
                          'InternalApplicationAdaptor::createAdaptor(QObject*) '
                          'DBus service config OK, create adaptor]')
    # A CLAP model/config record: climate, but not a service-registration
    # record, and never a statement about complete controls.
    DLT_MODEL = ('2010/12/13 14:15:00.874000   16424580 037 ECU1 CLAP 0X0C '
                 'log info V 1 [void CClimateRearFunctionModel::'
                 'setHmiParameter(CGlobal::EClimRearHmiVar, qint32) hmiVar: '
                 'CGlobal::EClimRearHmiVar(ST_CLIM_REAR_ONOFF_CFG) val: 1]')

    def _dir(self, tmp, console_lines, dlt_text, manifest=None):
        import tempfile
        td = tempfile.mkdtemp(dir=str(tmp))
        p = Path(td)
        (p / 'console-exit.log').write_text(
            '\n'.join(console_lines) + '\n')
        log = p / 'app-logs' / 'nac-dlt-receive.log'
        log.parent.mkdir(exist_ok=True)
        log.write_text(dlt_text)
        if manifest is None:
            manifest = {'app_logs': {'files': {'nac-dlt-receive.log': {
                'sha256': hashlib.sha256(log.read_bytes()).hexdigest(),
                'source': '/tmp/nac-dlt-receive.log',
                'status': 'exported', 'truncated': True}}}}
        (p / 'guest-artifacts.json').write_text(json.dumps(manifest) + '\n')
        return p

    def _dlt(self, *lines):
        return '\n'.join(lines) + '\n'

    def test_verified_adjunct_resolves_the_owned_contradiction(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            p = self._dir(td, report(owned=1),
                          self._dlt(self.DLT_CREATE, self.DLT_REGISTERED,
                                    self.DLT_CONFIG_OK))
            res = R.readout(p)
            own = res['R1_ownership']
            self.assertEqual(own['split'], 'owned')
            self.assertEqual(own['decided_by'], 'dlt-adjunct')
            self.assertTrue(own['dlt_used'])
            self.assertEqual(own['dlt_state'], 'verified')
            self.assertEqual(own['dlt_records_n'], 3)
            # The console alone still says contradiction: the adjunct, not the
            # console, carries the app lines.
            self.assertEqual(R.ownership(report(owned=1))['split'],
                             'contradiction')

    def test_uiap_config_ok_never_satisfies_r1(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            p = self._dir(td, report(owned=1),
                          self._dlt(self.DLT_UIAP_CONFIG_OK))
            own = R.readout(p)['R1_ownership']
            self.assertEqual(own['dlt_state'], 'verified')
            self.assertEqual(own['dlt_records_n'], 0)
            self.assertEqual(own['split'], 'contradiction')
            self.assertFalse(own['dlt_used'])

    def test_model_records_are_not_climate_service_records(self):
        recs = R.climate_service_records([self.DLT_MODEL, self.DLT_REGISTERED,
                                          self.DLT_UIAP_CONFIG_OK])
        self.assertEqual(recs, [self.DLT_REGISTERED.strip()])

    def test_sha_mismatch_is_fail_closed(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            p = self._dir(td, report(owned=1),
                          self._dlt(self.DLT_REGISTERED, self.DLT_CONFIG_OK),
                          manifest={'app_logs': {'files': {
                              'nac-dlt-receive.log': {
                                  'sha256': '0' * 64,
                                  'source': '/tmp/nac-dlt-receive.log',
                                  'status': 'exported'}}}})
            res = R.readout(p)
            own = res['R1_ownership']
            self.assertEqual(own['dlt_state'], 'sha-mismatch')
            self.assertEqual(own['split'], 'contradiction')
            self.assertFalse(own['dlt_used'])
            self.assertIn('mismatch', res['dlt_adjunct']['reason'])

    def test_missing_manifest_keeps_the_console_only_decision(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            (p / 'console-exit.log').write_text(
                '\n'.join(report(owned=1)) + '\n')
            own = R.readout(p)['R1_ownership']
            self.assertEqual(own['dlt_state'], 'absent')
            self.assertEqual(own['split'], 'contradiction')

    def test_manifest_without_a_dlt_file_is_absent(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            p = self._dir(td, report(owned=1), '')
            (p / 'app-logs' / 'nac-dlt-receive.log').unlink()
            own = R.readout(p)['R1_ownership']
            self.assertEqual(own['dlt_state'], 'absent')
            self.assertEqual(own['split'], 'contradiction')

    def test_unexported_status_is_unverified(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            p = self._dir(td, report(owned=1),
                          self._dlt(self.DLT_REGISTERED, self.DLT_CONFIG_OK),
                          manifest={'app_logs': {'files': {
                              'nac-dlt-receive.log': {
                                  'sha256': '0' * 64,
                                  'source': '/tmp/nac-dlt-receive.log',
                                  'status': 'failed'}}}})
            own = R.readout(p)['R1_ownership']
            self.assertEqual(own['dlt_state'], 'unverified')
            self.assertEqual(own['split'], 'contradiction')

    def test_adjunct_without_the_record_pair_keeps_contradiction(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            p = self._dir(td, report(owned=1), self._dlt(self.DLT_CREATE))
            own = R.readout(p)['R1_ownership']
            self.assertEqual(own['dlt_state'], 'verified')
            self.assertEqual(own['split'], 'contradiction')
            self.assertIn('record pair', own['dlt_note'])

    def test_owned_false_stays_contradiction_even_with_a_verified_adjunct(self):
        # owned=0 with app-side config OK is the bus-vs-app disagreement: the
        # adjunct must not flip it in either direction.
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            p = self._dir(td, report(owned=0) + [CREATE, CONFIG_OK],
                          self._dlt(self.DLT_REGISTERED, self.DLT_CONFIG_OK))
            own = R.readout(p)['R1_ownership']
            self.assertEqual(own['split'], 'contradiction')
            self.assertFalse(own['dlt_used'])
            # And the bus answer rules even when the console itself is silent:
            # no adjunct can turn an unknown into an owned.
            p2_lines = report(owned=0)
            self.assertEqual(R.ownership(p2_lines)['split'], 'unknown')

    def test_r2_and_r3_are_never_read_from_the_adjunct(self):
        # The DLT adjunct carries temperature-surface-looking lines and
        # received-signal lines: they must not leak into R2/R3, which read the
        # console only.
        import tempfile
        dlt_text = self._dlt(
            self.DLT_REGISTERED, self.DLT_CONFIG_OK,
            '2010/12/13 14:15:00.1 ECU1 CLAP 0X0C log info V 1 ['
            'frontLeftTemperature.min: 15]',
            '2010/12/13 14:15:00.2 ECU1 CLAP 0X0C log info V 1 ['
            'void CClimateFunctionLogic::processDatLiClimHeatWindscreenInfo('
            'com::contiautomotive::sensor::TSignalList&) Received signal '
            'SIG_ID_ETAT_ASR_PLUS with value: 24]')
        with tempfile.TemporaryDirectory() as td:
            p = self._dir(td, report(owned=1), dlt_text)
            res = R.readout(p)
            self.assertEqual(res['R1_ownership']['split'], 'owned')
            self.assertFalse(res['R2_temperature']['seen']
                             ['frontLeftTemperature'])
            self.assertIsNone(
                res['R2_temperature']['frontLeftTemperature']['min'])
            self.assertIsNone(res['R3_id_map']['registration'])
            self.assertIn('unmeasured', res['R3_id_map']['note'])

    def test_witness_call_signature_is_unchanged(self):
        # The witness calls ownership(lines): the adjunct must stay optional.
        own = R.ownership(report(owned=1) + [CREATE, REGISTERED, CONFIG_OK])
        self.assertEqual(own['split'], 'owned')
        self.assertEqual(own['decided_by'], 'console')


class Cli(unittest.TestCase):
    """The CLI is offline and never boots anything."""

    def test_selftest_does_not_import_a_runner(self):
        s = (REPO / 'tools' / 'climate_g4_readout.py').read_text()
        for banned in ('run_visible_emu', 'qemu_gate', 'subprocess', 'qemu_rt3'):
            self.assertNotIn(banned, s)

    def test_no_evidence_and_no_selftest_is_an_argument_error(self):
        with self.assertRaises(SystemExit):
            R.main([])

    def test_selftest_passes_from_another_cwd(self):
        # The plan tells the operator to run it from the repo root, but a
        # copied command from /tmp must not fail with an ImportError. The child
        # is marked so it reports instead of re-running this suite (which would
        # recurse forever).
        import os
        import subprocess
        import sys
        r = subprocess.run(
            [sys.executable, str(REPO / 'tools' / 'climate_g4_readout.py'),
             '--selftest'],
            cwd='/tmp', capture_output=True, text=True, timeout=120,
            env=dict(os.environ, NAC_G4_SELFTEST_CHILD='1'))
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        self.assertIn('child_ok', r.stdout)

    def test_selftest_runs_the_suite_as_a_top_level_command(self):
        # The unmarked path (what the operator types) must really load and run
        # the tests module - not exit early.
        s = (REPO / 'tools' / 'climate_g4_readout.py').read_text()
        self.assertIn("loadTestsFromName('tests.test_climate_g4_readout')", s)
        self.assertIn("NAC_G4_SELFTEST_CHILD", s)

    def test_missing_directory_reports_an_error_not_a_verdict(self):
        res = R.readout(REPO / 'evidence' / '__no_such_climate_run__')
        self.assertIn('error', res)
        self.assertEqual(R.print_readout(res), 2)

    def test_readout_of_a_fixture_directory(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / 'console-exit.log'
            p.write_text('\n'.join(report(owned=1) + [CREATE, CONFIG_OK]) + '\n')
            res = R.readout(td)
            self.assertEqual(res['R1_ownership']['split'], 'owned')
            self.assertEqual(R.print_readout(res), 0)


class ShippedStrings(unittest.TestCase):
    """The needles must exist in the shipped libraries they are claimed from."""

    ROOTFS = (REPO / 'firmware' / 'w4-44.07.33.32' / 'unpacked' /
              'rootfs-nand' / 'ubifs-root')
    HMILIB = 'usr/lib/ovip/Vehicle/ClimateHMILib/libClimateHMILib.so.1.0.0'
    ADAPTOR = 'usr/lib/ovip/AppFwk/Domains/libClimateHMIServiceAdaptor.so'

    @classmethod
    def _blob(cls, rel):
        p = cls.ROOTFS / rel
        if not p.exists():
            raise unittest.SkipTest(f'shipped library not staged: {rel}')
        return p.read_bytes()

    def test_register_side_strings_live_in_hmi_lib(self):
        blob = self._blob(self.HMILIB)
        for needle in ('Interface found', 'accessGranted',
                       'invoking method createAdaptor',
                       'm_pClimateAdaptorPlugin is NULL',
                       'm_pServiceImpl is NULL', 'm_ServiceDbusServer is null'):
            self.assertIn(needle.encode(), blob)

    def test_adaptor_side_strings_live_in_the_adaptor(self):
        blob = self._blob(self.ADAPTOR)
        for needle in ('Service was registered over systemBus',
                       'DBus service config OK', SERVICE.encode(),
                       b'/OClimateHMIService'):
            self.assertIn(needle.encode() if isinstance(needle, str) else needle,
                          blob)


class WitnessIntegration(unittest.TestCase):
    """The witness must hand the readout something to read."""

    def test_witness_saves_the_console_the_readout_reads(self):
        s = (REPO / 'tools' / 'climate_witness.py').read_text()
        self.assertIn("console-exit.log", s)
        self.assertIn("console-{tag}.log", s)

    def test_readout_reads_the_same_file_names(self):
        s = (REPO / 'tools' / 'climate_g4_readout.py').read_text()
        # Both shapes the fleet keeps: the plain exit console and the gzipped
        # copies committed to keep the repo small (2026-12-12 wave).
        self.assertIn("console-*.log", s)
        self.assertIn("console-*.log.gz", s)
        self.assertIn("'.gz'", s)


class GzipConsole(unittest.TestCase):
    """The fleet commits gzipped console copies to keep the repo small; the
    readout must read them (plain wins when both shapes of a stem exist)."""

    def setUp(self):
        import tempfile
        self.tmp = Path(tempfile.mkdtemp(prefix='g4-gz-'))
        self.addCleanup(__import__('shutil').rmtree, self.tmp, True)

    def test_gzipped_console_is_read(self):
        import gzip
        d = self.tmp / 'run-gz'
        d.mkdir()
        with gzip.open(d / 'console-exit.log.gz', 'wt') as fh:
            fh.write('NAC_TILE_CLIMATE_OWNER name=%s owned=1\n' % SERVICE)
            fh.write('DBus service config OK\n')
        lines, files = R.read_console(d)
        self.assertEqual(len(lines), 2)
        self.assertEqual(files, [str(d / 'console-exit.log.gz')])
        own = R.ownership(lines)
        self.assertEqual(own['split'], 'owned')

    def test_plain_console_wins_over_gz_of_the_same_stem(self):
        import gzip
        d = self.tmp / 'run-both'
        d.mkdir()
        (d / 'console-exit.log').write_text('plain line\n')
        with gzip.open(d / 'console-exit.log.gz', 'wt') as fh:
            fh.write('gzipped line\n')
        lines, files = R.read_console(d)
        self.assertEqual(lines, ['plain line'])
        self.assertEqual(files, [str(d / 'console-exit.log')])

    def test_plain_and_gz_stems_both_read_in_order(self):
        import gzip
        d = self.tmp / 'run-mixed'
        d.mkdir()
        (d / 'console-02-final.log').write_text('second\n')
        with gzip.open(d / 'console-exit.log.gz', 'wt') as fh:
            fh.write('first\n')
        lines, files = R.read_console(d)
        # sorted by stem, mixed shapes: 02-final < exit
        self.assertEqual(lines, ['second', 'first'])
        self.assertEqual([Path(f).name for f in files],
                         ['console-02-final.log', 'console-exit.log.gz'])


class CfgValues(unittest.TestCase):
    """R4: the ST_CLIM_* telecoding values the run carried, from the
    hash-verified DLT adjunct (or a console echo), never defaulted."""

    DLT_GET_TYPE = ('2010/12/13 14:15:00.034000   15245240 082 ECU1 CLAP 0X0C '
                    'log info V 1 [quint32 CClimateAcFunctionModel::'
                    'getHmiParameter(CGlobal::EClimAcStateHmiVar) hmiVar: '
                    'CGlobal::EClimAcStateHmiVar(ST_CLIM_TYPE_CFG) value: 1]')
    DLT_GET_TYPING = DLT_GET_TYPE.replace('TYPE_CFG', 'TYPING_CFG')
    DLT_GET_AC_MAX = DLT_GET_TYPE.replace('TYPE_CFG', 'AC_MAX_CFG')
    DLT_SET_VAL = ('2010/12/13 14:15:01.496000   15238539 037 ECU1 CLAP 0X0C '
                   'log info V 1 [void CClimateRearFunctionModel::'
                   'setHmiParameter(CGlobal::EClimRearHmiVar, qint32) hmiVar: '
                   'CGlobal::EClimRearHmiVar(ST_CLIM_REAR_ONOFF_CFG) val: 1]')

    def test_getter_lines_are_parsed(self):
        vals = R.cfg_values([self.DLT_GET_TYPE, self.DLT_GET_TYPING,
                              self.DLT_GET_AC_MAX])
        self.assertEqual(vals, {'ST_CLIM_TYPE_CFG': 1,
                                'ST_CLIM_TYPING_CFG': 1,
                                'ST_CLIM_AC_MAX_CFG': 1})

    def test_setter_val_shape_is_parsed(self):
        self.assertEqual(R.cfg_values([self.DLT_SET_VAL]),
                         {'ST_CLIM_REAR_ONOFF_CFG': 1})

    def test_console_kv_echo_is_parsed(self):
        self.assertEqual(R.cfg_values(['ST_CLIM_TYPE_CFG=1 echo x']),
                         {'ST_CLIM_TYPE_CFG': 1})

    def test_absent_keys_stay_absent_not_defaulted(self):
        self.assertEqual(R.cfg_values(['nothing here']), {})

    def test_last_observed_value_wins(self):
        vals = R.cfg_values([self.DLT_GET_TYPING.replace('value: 1',
                                                          'value: 255'),
                              self.DLT_GET_TYPING])
        self.assertEqual(vals['ST_CLIM_TYPING_CFG'], 1)

    def _dir(self, tmp, console_lines, dlt_text):
        import tempfile
        p = Path(tempfile.mkdtemp(dir=str(tmp)))
        (p / 'console-exit.log').write_text('\n'.join(console_lines) + '\n')
        log = p / 'app-logs' / 'nac-dlt-receive.log'
        log.parent.mkdir(exist_ok=True)
        log.write_text(dlt_text)
        (p / 'guest-artifacts.json').write_text(json.dumps(
            {'app_logs': {'files': {'nac-dlt-receive.log': {
                'sha256': hashlib.sha256(log.read_bytes()).hexdigest(),
                'source': '/tmp/nac-dlt-receive.log',
                'status': 'exported', 'truncated': True}}}}) + '\n')
        return p

    def test_readout_surfaces_the_g4_keys_from_the_verified_adjunct(self):
        import tempfile
        tmp = Path(tempfile.mkdtemp(prefix='g4-cfg-'))
        self.addCleanup(__import__('shutil').rmtree, tmp, True)
        dlt = '\n'.join([self.DLT_GET_TYPE, self.DLT_GET_TYPING,
                         self.DLT_GET_AC_MAX, self.DLT_SET_VAL]) + '\n'
        d = self._dir(tmp, [
            'NAC_TILE_CLIMATE_OWNER name=%s owned=1' % SERVICE,
            'DBus service config OK'], dlt)
        res = R.readout(d)
        cfg = res['R4_cfg']
        self.assertEqual({k: v['value'] for k, v in cfg['g4_keys'].items()},
                         {'ST_CLIM_TYPE_CFG': 1, 'ST_CLIM_TYPING_CFG': 1,
                          'ST_CLIM_AC_MAX_CFG': 1})
        self.assertTrue(all(v['one'] for v in cfg['g4_keys'].values()))
        self.assertEqual(set(cfg['sources'].values()), {'dlt-verified'})
        # the manifest's private line list never leaks into the JSON summary
        self.assertNotIn('_lines', res['dlt_adjunct'])

    def test_unverified_adjunct_keeps_the_console_only_view(self):
        import tempfile
        tmp = Path(tempfile.mkdtemp(prefix='g4-cfg-bad-'))
        self.addCleanup(__import__('shutil').rmtree, tmp, True)
        dlt = self.DLT_GET_TYPE + '\n'
        d = self._dir(tmp, ['ST_CLIM_TYPE_CFG=1'], dlt)
        # break the declared sha256 so the adjunct is fail-closed
        m = json.loads((d / 'guest-artifacts.json').read_text())
        m['app_logs']['files']['nac-dlt-receive.log']['sha256'] = '0' * 64
        (d / 'guest-artifacts.json').write_text(json.dumps(m))
        res = R.readout(d)
        cfg = res['R4_cfg']
        self.assertEqual(cfg['values'], {'ST_CLIM_TYPE_CFG': 1})
        self.assertEqual(cfg['sources'], {'ST_CLIM_TYPE_CFG': 'console'})


class FrameEvidenceOffline(unittest.TestCase):
    """The G4 frame rule re-derived from the witness's saved raw frames."""

    @staticmethod
    def _png_bytes(width, height, rgb):
        import struct
        import zlib
        rows = bytearray()
        stride = width * 3
        for y in range(height):
            rows.append(0)
            rows += rgb[y * stride:(y + 1) * stride]
        def chunk(kind, payload):
            body = kind + payload
            return (struct.pack('>I', len(payload)) + body +
                    struct.pack('>I', zlib.crc32(body) & 0xFFFFFFFF))
        return (b'\x89PNG\r\n\x1a\n'
                + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
                + chunk(b'IDAT', zlib.compress(bytes(rows), 6))
                + chunk(b'IEND', b''))

    @classmethod
    def _frame(cls, w, h, ink_pixels):
        rgb = bytearray(w * h * 3)
        for i in range(ink_pixels):
            rgb[i * 3:i * 3 + 3] = b'\x40\x50\x60'
        return cls._png_bytes(w, h, bytes(rgb))

    def _dir_with_frames(self, tmp, climate_ink=5000, hmi_ink=100):
        import tempfile
        p = Path(tempfile.mkdtemp(dir=str(tmp)))
        (p / 'climate-frame-02-climate-final.png').write_bytes(
            self._frame(64, 64, climate_ink))
        (p / 'hmi-frame-02-climate-final.png').write_bytes(
            self._frame(64, 64, hmi_ink))
        return p

    def test_distinct_frames_rederive_ok(self):
        import tempfile
        tmp = Path(tempfile.mkdtemp(prefix='g4-frame-'))
        self.addCleanup(__import__('shutil').rmtree, tmp, True)
        d = self._dir_with_frames(tmp)
        fe = R.frame_evidence(d)
        self.assertEqual(fe['state'], 'rederived-from-png')
        self.assertTrue(fe['ok'], fe['reason'])

    def test_mirror_pair_is_rejected(self):
        import tempfile
        tmp = Path(tempfile.mkdtemp(prefix='g4-frame-'))
        self.addCleanup(__import__('shutil').rmtree, tmp, True)
        d = self._dir_with_frames(tmp, climate_ink=100, hmi_ink=100)
        fe = R.frame_evidence(d)
        self.assertEqual(fe['state'], 'rederived-from-png')
        self.assertFalse(fe['ok'])
        self.assertIn('byte-identical', fe['reason'])

    def test_witness_json_is_the_fallback_and_labelled(self):
        import tempfile
        tmp = Path(tempfile.mkdtemp(prefix='g4-frame-'))
        self.addCleanup(__import__('shutil').rmtree, tmp, True)
        d = tmp / 'json-only'
        d.mkdir()
        (d / 'frame-rule-02-climate-final.json').write_text(json.dumps(
            {'accepted': True, 'reason': 'witness said so'}))
        fe = R.frame_evidence(d)
        self.assertEqual(fe['state'], 'witness-reported')
        self.assertTrue(fe['ok'])

    def test_no_artifacts_is_no_claim_not_a_pass(self):
        import tempfile
        tmp = Path(tempfile.mkdtemp(prefix='g4-frame-'))
        self.addCleanup(__import__('shutil').rmtree, tmp, True)
        fe = R.frame_evidence(tmp)
        self.assertEqual(fe['state'], 'no-frame-artifacts')
        self.assertFalse(fe['ok'])


if __name__ == '__main__':
    unittest.main()
