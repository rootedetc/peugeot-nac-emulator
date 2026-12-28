"""Offline-only checks. Do not execute QEMU."""
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import native_home_trace as h
import native_p0_witness as w
import firmware_assets

CONSOLE = ('NAC_FULLOS_PROC pattern=UIFwkMasterProcess pid=91 comm=UIFwkMasterProc\r\n'
           'NAC_HOME_DLT input 2000 0 0 1 1 ECU1 UIMP FWKT log info V 1 '
           '[ CommandReader::ctor() /dev/vuc_key descriptor: 22]\r\n')
OBSERVED = {'snapshot_on': True, 'argv': 'qemu-system-arm -plugin file=/tmp/home-trace.so,out=/tmp/sample'}
ARMED = 'NAC_HOME_BUS_ARMED t_ms=500 deadline_ms=180500 owner=:1.7\r\n'
END = 'NAC_HOME_BUS_END t_ms=180540 closed=0 signals=2 ignored=1 changes=1 overflow=0\r\n'


class BusEnd(unittest.TestCase):
    def run_wait(self, text, proc_status=None, budget=0):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'console.log'
            path.write_text(text)
            return w.wait_home_bus(path, Mock(poll=lambda: proc_status), budget)

    def test_end_and_missing(self):
        outcome = self.run_wait(ARMED + END)
        self.assertTrue(outcome['end_seen'])
        self.assertEqual(outcome['signals'], 2)
        for text, reason in [(ARMED, 'host-wait-limit'),
                             ('', 'no-armed-marker-after-captures'),
                             ('NAC_HOME_BUS_ERROR=connect', 'listener-connect'),
                             ('Unit nac-home-bus.service entered failed state.',
                              'listener-service-exited')]:
            self.assertEqual(self.run_wait(text)['missing_reason'], reason)
        self.assertEqual(self.run_wait(ARMED, 1)['missing_reason'], 'launcher-exited')

    def test_late_end_and_deadline(self):
        with patch.object(w, 'follow_text', side_effect=[ARMED, ARMED+END]), \
                patch.object(w.time, 'sleep') as sleep:
            self.assertTrue(self.run_wait('', budget=1)['end_seen'])
            sleep.assert_called_once()
        with patch.object(w.time, 'monotonic', side_effect=[0, 0, 65]), \
                patch.object(w.time, 'sleep'):
            self.assertEqual(self.run_wait(ARMED, budget=65)['missing_reason'], 'host-wait-limit')


class W87Readout(unittest.TestCase):
    def test_reads_captured_producer_traces_and_site_policy(self):
        evidence = firmware_assets.require('evidence/w87-carousel-gate')
        wide = (evidence / 'wide-order.txt').read_text()
        result = h.w87_readout('armed api=7 sites=44\n' + wide)
        self.assertTrue(result['valid'], result)
        self.assertEqual(result['observer']['site_policy'], 'carousel-lifecycle')
        self.assertEqual(result['observer']['sites'], 44)
        self.assertTrue(result['carousel_observed'])

        # The 34-site producer predates the appended carousel lifecycle probes.
        legacy = h.w87_readout('armed api=7 sites=34\n')
        self.assertTrue(legacy['valid'], legacy)
        self.assertEqual(legacy['observer']['site_policy'], 'legacy-home-registration')
        self.assertEqual(legacy['carousel_observed'], [])
        unsupported_event = h.w87_readout(
            'armed api=7 sites=34\ncarousel event=handler homes=1 cpu=0\n')
        self.assertFalse(unsupported_event['valid'])
        self.assertEqual(unsupported_event['reason'],
                         'carousel-event-outside-site-coverage')

        producer = h.SOURCE.read_text()
        self.assertIn('if (!carousel_round_trips && homes>=2) goto out;', producer)
        self.assertIn('homes++;', producer)
        for item in result['carousel_observed']:
            self.assertLessEqual(item['homes'], 2)

    def test_retained_18_site_trace_remains_supported(self):
        fixture = firmware_assets.require(
            'evidence/w87-carousel-gate/wide-order.txt').read_text()
        result = h.w87_readout('armed api=7 sites=44\n' + fixture)
        self.assertTrue(result['valid'], result)
        self.assertEqual(result['observer']['aec_sites'], 18)
        self.assertEqual(result['aec_observed'][-1]['event'], 'metadata_call')

    def test_observer_deadline_outlives_full_boot_probe(self):
        # Full stock boots report near 520 s; the old 420 s deadline cut the
        # trace before the HOME menu request and looked like a stopped trace.
        source = h.SOURCE.read_text()
        self.assertIn('deadline=g_get_monotonic_time()+(gint64)2400*G_USEC_PER_SEC;',
                      source)
        self.assertNotIn('deadline=g_get_monotonic_time()+420000000;', source)
        # An unrelated mapping translated at a pinned VA is skipped, never a
        # global stop; execution still revalidates page hash and opcode.
        self.assertNotIn('stop("opcode")', source)
        self.assertIn('opcode_reject site=%u count=%u', source)

    def test_committed_slot8_captures_match_producer_versions(self):
        key_trace = firmware_assets.require(
            'evidence/w87-key-slot8/witness/home-trace.local').read_text()
        key_result = h.w87_readout(key_trace)
        self.assertTrue(key_result['valid'], key_result)
        self.assertEqual(key_result['observer']['aec_sites'], 28)
        key_events = [event for event in key_result['aec_observed']
                      if event['event'] == 'system_key']
        self.assertEqual(len(key_events), 4)
        self.assertEqual(key_events[2]['image'], 'internal')
        self.assertEqual(key_events[2]['key_equal'], 0)

        fingerprint_trace = (
            firmware_assets.require(
                'evidence/w87-fingerprint-slot8/witness/home-trace.local'
            )).read_text()
        fingerprint_result = h.w87_readout(fingerprint_trace)
        self.assertTrue(fingerprint_result['valid'], fingerprint_result)
        self.assertEqual(fingerprint_result['observer']['aec_sites'], 27)
        self.assertTrue(any(event['image'] == 'internal'
                            for event in fingerprint_result['aec_observed']))

    def test_opcode_reject_is_bounded_and_not_a_stop(self):
        base = 'armed api=7 sites=44\n'
        result = h.w87_readout(base + 'opcode_reject site=43 count=1\n')
        self.assertTrue(result['valid'], result)
        self.assertEqual(result['opcode_rejected'], [{'site': 43, 'count': 1}])
        for line in ('opcode_reject site=43 count=3',
                     'opcode_reject site=43 count=0',
                     'opcode_reject site=44 count=1',
                     'opcode_reject site=x count=1',
                     'opcode_reject site=43',
                     'opcode_reject site=43 count=1 extra=1'):
            with self.subTest(line=line):
                result = h.w87_readout(base + line + '\n')
                self.assertFalse(result['valid'])
                self.assertEqual(result['reason'], 'malformed-opcode-reject')

    def test_rejects_malformed_image_and_system_key_fields(self):
        for line in (
                'aec_sites event=system_key hmi=1 calls=1 homes=0 image=unknown '
                'bias=12345678 cpu=0 key_equal=2',
                'aec_sites event=system_key hmi=1 calls=1 homes=0 '
                'bias=12345678 cpu=0 key_equal=0',
                'aec_sites event=system_key hmi=1 calls=1 homes=0 image=internal '
                'bias=12345678 cpu=0 key_equal=0 key_equal=1',
                'aec_sites event=system_key hmi=0 calls=1 homes=0 image=internal '
                'bias=12345678 cpu=0 key_equal=0',
                'aec_sites event=system_key hmi=1 calls=1 homes=0 image=maybe '
                'bias=12345678 cpu=0 key_equal=0'):
            with self.subTest(line=line):
                result = h.w87_readout(
                    'armed api=7 sites=44\naec_armed sites=28\n' + line + '\n')
                self.assertFalse(result['valid'])
                self.assertEqual(result['reason'], 'malformed-aec-record')

    def test_observed_events_only(self):
        trace = (
            'armed api=7 sites=44\n'
            'aec_armed sites=18\n'
            'aec_sites event=constructor hmi=0 calls=0 homes=0 control_pages=111\n'
            'aec_sites event=reply hmi=0 calls=0 homes=0 control_pages=111\n'
            'aec_sites event=entry hmi=1 calls=0 homes=0\n'
            'carousel event=registration homes=0 cpu=0\n'
            'carousel event=handler homes=1 cpu=2\n'
            'carousel event=gate homes=1 cpu=2\n'
            'carousel event=return_path homes=1 cpu=2\n')
        result = h.w87_readout(trace)
        self.assertTrue(result['valid'])
        self.assertEqual(result['observer']['aec_sites'], 18)
        self.assertEqual([item['event'] for item in result['aec_observed']],
                         ['constructor', 'reply', 'entry'])
        self.assertEqual([item['image'] for item in result['aec_observed']],
                         ['unknown', 'unknown', 'internal'])
        self.assertEqual([item['event'] for item in result['carousel_observed']],
                         ['registration', 'handler', 'gate', 'return_path'])
        self.assertEqual(result['inferences'], [])

        # Missing lifecycle/reply/dispatch records remain unobserved, not absence.
        incomplete = h.w87_readout(
            'armed api=7 sites=44\n'
            'aec_armed sites=18\n'
            'aec_sites event=dispatch hmi=1 calls=1 homes=0 control_pages=111\n')
        self.assertTrue(incomplete['valid'])
        self.assertEqual(incomplete['aec_observed'][0]['event'], 'dispatch')

    def test_current_producer_timestamp_field_is_accepted(self):
        # The producer emits g_get_monotonic_time() in microseconds after the
        # image field; it can exceed 32 bits and must not invalidate a trace.
        base = ('armed api=7 sites=44\naec_armed sites=28\n')
        line = ('aec_sites event=constructor hmi=0 calls=0 homes=0 '
                'image=unknown us=9876543210 control_pages=111')
        result = h.w87_readout(base + line + '\n')
        self.assertTrue(result['valid'], result)
        self.assertEqual(result['aec_observed'][0]['event'], 'constructor')
        reply = ('aec_sites event=reply hmi=0 calls=0 homes=0 image=unknown '
                 'us=9876543210 control_pages=111 bias=12345678 cpu=0 '
                 'got=12345678 lr=12345678 sp=12345678 self=12345678 '
                 'id=000000000000001e ctx=12345678 context0=3')
        result = h.w87_readout(base + reply + '\n')
        self.assertTrue(result['valid'], result)
        self.assertEqual(result['aec_observed'][0]['event'], 'reply')
        for bad in ('us=01', 'us=abc', 'us=123 us=456', 'us=' + '9' * 20):
            damaged = line.replace('us=9876543210', bad)
            with self.subTest(bad=bad):
                result = h.w87_readout(base + damaged + '\n')
                self.assertFalse(result['valid'])
                self.assertEqual(result['reason'], 'malformed-aec-record')

    def test_extended_producer_arm_and_reject_records(self):
        base = 'armed api=7 sites=44\naec_armed sites=64\n'
        trace = (base +
                 'aec_sites event=constructor hmi=0 calls=0 homes=0 '
                 'image=unknown us=12345 control_pages=111\n'
                 'aec_reject site=backend_session count=1 pc=81234567 '
                 'translated_match=0\n'
                 'aec_producer event=lc_nsm us=12345 homes=0 cpu=0 '
                 'pc=0000b4d4 verified=1 translated_match=1\n')
        result = h.w87_readout(trace)
        self.assertTrue(result['valid'], result)
        self.assertEqual(result['observer']['aec_sites'], h.EXTENDED_AEC_SITES)
        self.assertEqual(result['aec_rejected'][0]['site'], 'backend_session')
        self.assertEqual(result['aec_rejected'][0]['base'], '81234567')
        bad_arm = h.w87_readout('armed api=7 sites=44\naec_armed sites=65\n')
        self.assertEqual(bad_arm['reason'], 'unexpected-aec-site-count')
        for line in (
                'aec_reject site=backend_session count=1 pc=81234567',
                'aec_reject site=not_a_site count=1 pc=81234567 translated_match=0',
                'aec_reject site=backend_session count=3 pc=81234567 translated_match=0',
                'aec_reject site=backend_session count=1 pc=zzzzzzzz translated_match=0'):
            result = h.w87_readout(base + line + '\n')
            self.assertFalse(result['valid'], line)
            self.assertEqual(result['reason'], 'malformed-aec-reject')
        legacy = h.w87_readout(
            'armed api=7 sites=44\naec_armed sites=28\n' +
            'aec_sites event=constructor hmi=0 calls=0 homes=0 '
            'image=unknown control_pages=111\n')
        self.assertTrue(legacy['valid'], legacy)
        wrong = h.w87_readout(
            'armed api=7 sites=44\naec_armed sites=28\n' +
            'aec_reject site=backend_session count=1 pc=81234567 '
            'translated_match=0\n')
        self.assertEqual(wrong['reason'], 'aec-event-outside-site-count')

    def test_rejects_malformed_arms_and_unsupported_sites(self):
        base = 'armed api=7 sites=44\n'
        for marker in ('aec_armed sites=x',
                       'aec_armed sites=27 extra=1',
                       'aec_armed sites=27\naec_armed sites=27'):
            with self.subTest(marker=marker):
                result = h.w87_readout(base + marker + '\n')
                self.assertFalse(result['valid'])
                self.assertEqual(result['reason'], 'malformed-aec-arm-record')

        unsupported_aec = h.w87_readout(base + 'aec_armed sites=19\n')
        self.assertFalse(unsupported_aec['valid'])
        self.assertEqual(unsupported_aec['reason'], 'unexpected-aec-site-count')

        for sites in ('0', '35', '45', '999'):
            with self.subTest(sites=sites):
                result = h.w87_readout(f'armed api=7 sites={sites}\n')
                self.assertFalse(result['valid'])
                self.assertEqual(result['reason'], 'unexpected-site-count')

        missing_count = h.w87_readout('armed api=7\n')
        self.assertFalse(missing_count['valid'])
        self.assertEqual(missing_count['reason'], 'malformed-arm-record')

    def test_stop_reject_and_malformed_records(self):
        base = 'armed api=7 sites=44\n'
        self.assertEqual(h.w87_readout(base + 'stop reason=opcode\n')['reason'],
                         'trace-stopped')
        self.assertEqual(h.w87_readout(base + 'stop reason=unknown\n')['reason'],
                         'malformed-stop-record')
        for malformed_stop in ('stop reason = deadline', 'stpo reason=deadline'):
            with self.subTest(malformed_stop=malformed_stop):
                result = h.w87_readout(base + malformed_stop + '\n')
                self.assertFalse(result['valid'])
                self.assertEqual(result['reason'], 'malformed-stop-record')
        self.assertEqual(h.w87_readout(
            base + 'aec_armed sites=27\n'
            'aec_sites event=constructor hmi=0 calls=0 homes=0\n'
            'aec_siets event=dispatch hmi=1 calls=1 homes=0\n')['reason'],
            'malformed-aec-record')
        self.assertEqual(h.w87_readout(
            base + 'carousle event=handler homes=1 cpu=0\n')['reason'],
            'malformed-carousel-record')
        self.assertEqual(h.w87_readout(
            base + 'aec_armed sites=27\n'
            'aec_sites event=not-real hmi=0 calls=0 homes=0\n')['reason'],
            'malformed-aec-record')
        self.assertEqual(h.w87_readout(
            base + 'aec_armed sites=27\n'
            'aec_reject site=dispatch count=1 base=zzzzzzzz\n')['reason'],
            'malformed-aec-reject')
        rejected = h.w87_readout(
            base + 'aec_armed sites=27\n'
            'aec_reject site=dispatch count=1 base=1234abcd\n')
        self.assertTrue(rejected['valid'])
        self.assertEqual(rejected['aec_rejected'][0]['image'], 'unknown')
        self.assertEqual(h.w87_readout(
            base + 'aec_armed sites=27\n'
            'carousel event=show_call homes=x cpu=0\n')['reason'],
            'malformed-carousel-record')

    def test_rejects_impossible_and_unbounded_counts(self):
        captured = ('armed api=7 sites=44\n' +
                    firmware_assets.require(
                        'evidence/w87-carousel-gate/wide-order.txt').read_text())
        impossible_homes = captured.replace(
            'carousel event=handler homes=2 cpu=3',
            'carousel event=handler homes=3 cpu=3', 1)
        result = h.w87_readout(impossible_homes)
        self.assertFalse(result['valid'])
        self.assertEqual(result['reason'], 'malformed-carousel-record')

        huge = '9' * 5000
        malformed = (
            f'armed api=7 sites={huge}\n',
            f'armed api=7 sites=44\naec_armed sites={huge}\n',
            f'armed api=7 sites=44\naec_armed sites=27\n'
            f'aec_sites event=dispatch hmi=1 calls=1 homes={huge}\n',
            f'armed api=7 sites=44\naec_armed sites=27\n'
            f'aec_reject site=dispatch count={huge} base=12345678\n',
            f'armed api=7 sites=44\ncarousel event=handler homes={huge} cpu=0\n',
        )
        for trace in malformed:
            with self.subTest(prefix=trace[:60]):
                result = h.w87_readout(trace)
                self.assertFalse(result['valid'])

    def test_rejects_site_count_mismatch_and_malformed_aec_markers(self):
        context = ('aec_sites event=context hmi=0 calls=0 homes=0 '
                   'bias=12345678 cpu=0 got=12345678 lr=12345678 '
                   'sp=12345678 saved=12345678\n')
        mismatch = h.w87_readout(
            'armed api=7 sites=44\naec_armed sites=18\n' + context)
        self.assertFalse(mismatch['valid'])
        self.assertEqual(mismatch['reason'], 'aec-event-outside-site-count')

        for line in ('aec_sites', 'aec_sites event=constructor hmi=0 calls=0 homes=0 extra=1'):
            with self.subTest(line=line):
                result = h.w87_readout(
                    'armed api=7 sites=44\naec_armed sites=27\n' + line + '\n')
                self.assertFalse(result['valid'])
                self.assertEqual(result['reason'], 'malformed-aec-record')

        duplicate_field = h.w87_readout(
            'armed api=7 sites=44\naec_armed sites=27\n'
            'aec_sites event=constructor hmi=0 calls=0 homes=0 '
            'control_pages=111 control_pages=111\n')
        self.assertFalse(duplicate_field['valid'])
        self.assertEqual(duplicate_field['reason'], 'malformed-aec-record')

    def test_cli_json_and_exit_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = Path(tmp) / 'good.txt'
            bad = Path(tmp) / 'bad.txt'
            good.write_text('armed api=7 sites=44\n'
                            'aec_armed sites=18\n'
                            'aec_sites event=dispatch hmi=1 calls=1 homes=0 '
                            'control_pages=111\n')
            bad.write_text('armed api=7\nstop reason=deadline\n')
            for path, exitcode in ((good, 0), (bad, 1)):
                proc = subprocess.run(
                    [sys.executable, str(ROOT / 'tools/native_home_trace.py'),
                     '--w87-readout', str(path)],
                    text=True, capture_output=True)
                self.assertEqual(proc.returncode, exitcode)
                result = json.loads(proc.stdout)
                self.assertEqual(result['valid'], exitcode == 0)
            bad.write_text('armed api=7 sites=45\n')
            proc = subprocess.run(
                [sys.executable, str(ROOT / 'tools/native_home_trace.py'),
                 '--w87-readout', str(bad)],
                text=True, capture_output=True)
            self.assertEqual(proc.returncode, 1)
            self.assertFalse(json.loads(proc.stdout)['valid'])


def pinned_installed_qemu():
    """The installed QEMU binary, only when it matches this host's pin.

    The observer module must be loaded into the exact build it was compiled
    and symbol-checked against. Provenance.test_installed_host_artifacts_
    match_pins owns the failure when the installed binary is something else;
    the behavioural fixture tests can only run against the pinned build, so
    they skip instead of reporting its absence as a fixture failure.
    """
    qemu = Path.home() / 'nac-qemu-native/qemu-system-arm'
    pin = h.qemu_pin()
    if sys.platform not in h.HEADERS or not qemu.is_file():
        return None
    if pin and hashlib.sha256(qemu.read_bytes()).hexdigest() != pin:
        return None
    return qemu


class Provenance(unittest.TestCase):
    def test_host_pins_are_exact_and_separate(self):
        self.assertEqual(set(h.QEMU_PINS), {'darwin', 'linux'})
        self.assertEqual(set(h.HEADERS), {'darwin', 'linux'})
        self.assertNotEqual(h.QEMU_PINS['darwin'], h.QEMU_PINS['linux'])
        self.assertEqual(h.HEADERS['darwin'][0],
                         Path.home() / 'nac-qemu-native/include/qemu-plugin.h')
        self.assertEqual(h.HEADERS['linux'][0],
                         Path.home() / 'nac-qemu-native/include/qemu-plugin.h')
        self.assertTrue(str(h.HEADERS['darwin'][1]).endswith(
            'include/plugins/qemu-plugin.h'))
        self.assertTrue(str(h.HEADERS['linux'][1]).endswith(
            'include/plugins/qemu-plugin.h'))
        self.assertEqual(h.HEADERS['linux'][-1],
                         Path('/usr/include/qemu/qemu-plugin.h'))
        for digest in (*h.QEMU_PINS.values(), h.HEADER_PIN):
            self.assertRegex(digest, r'\A[0-9a-f]{64}\Z')
        # QEMU and header stay out of the firmware-asset registry.
        self.assertNotIn('qemu', h.PINS)
        self.assertNotIn('header', h.PINS)

    def test_linux_aarch64_does_not_reuse_the_x86_64_qemu_pin(self):
        with patch.object(h.sys, 'platform', 'linux'), \
                patch.object(h, 'host_machine', return_value='aarch64'):
            self.assertEqual(h.qemu_pin_key(), 'linux-aarch64')
            self.assertIsNone(h.qemu_pin())
        with patch.object(h.sys, 'platform', 'linux'), \
                patch.object(h, 'host_machine', return_value='x86_64'):
            self.assertEqual(h.qemu_pin_key(), 'linux')
            self.assertEqual(h.qemu_pin(), h.QEMU_PINS['linux'])

    def test_installed_host_artifacts_match_pins(self):
        if sys.platform not in h.QEMU_PINS:
            self.skipTest('no native QEMU pins for this host')
        qemu = Path.home() / 'nac-qemu-native/qemu-system-arm'
        if not qemu.is_file():
            self.skipTest('no installed native QEMU binary')
        pin = h.qemu_pin()
        if pin:
            self.assertEqual(hashlib.sha256(qemu.read_bytes()).hexdigest(), pin)
        if h.HEADER.is_file():
            self.assertEqual(hashlib.sha256(h.HEADER.read_bytes()).hexdigest(),
                             h.HEADER_PIN)


class MappingProvenance(unittest.TestCase):
    def test_first_hits_are_site_specific(self):
        enter = 'mapping site=31 code=master\nentry broker=1\n'
        broker = 'mapping site=24 code=master\nreg 11 1 broker\n'
        screen = 'mapping site=31 code=screen\nmapping site=24 code=screen\n'
        self.assertTrue(h.mapping_provenance(screen + enter + broker + 'reg 14 2 broker\n'))
        self.assertTrue(h.mapping_provenance('reg 5 1 outbound\n'))
        for bad in (broker + enter, screen + 'entry broker=1\n', enter + 'reg 11 1 broker\n',
                    enter + broker + 'mapping site=24 code=unknown\n',
                    enter + broker + 'mapping site=31 code=master\n'):
            with self.subTest(trace=bad):
                self.assertFalse(h.mapping_provenance(bad))


@unittest.skipUnless(h.HEADER.is_file() and sys.platform in h.QEMU_PINS,
                     'pinned QEMU 11.1.4 plugin headers')
class Plugin(unittest.TestCase):
    def test_callbacks_and_attribution(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture = Path(tmp) / 'fixture'
            flags = subprocess.check_output(['pkg-config','--cflags','--libs','glib-2.0'],
                                            text=True).split()
            link = (['-Wl,-dead_strip'] if sys.platform == 'darwin' else
                    ['-Wl,--gc-sections', '-Wl,--unresolved-symbols=ignore-all'])
            subprocess.run(['cc','-O2','-Wall','-Wextra','-Werror',*link,
                            '-I'+str(h.HEADER.parent),
                            str(ROOT/'tests/native_home_trace_fixture.c'), *flags,
                            '-o',fixture],check=True)
            usr = (Path(firmware_assets.fw_root()) / 'firmware/w4-44.07.33.32'
                   '/unpacked/rootfs-nand/ubifs-root/usr')
            app_path = (usr / 'bin/ovip/HMIInternalApplication/'
                        'HMIInternalApplication')
            lib_path = usr / 'lib/ovip/AppFwk/Core/libControlService.so'
            if app_path.is_file() and lib_path.is_file():
                app = app_path.read_bytes()
                lib = lib_path.read_bytes()
                raw = app[0x3000:0x6000]+lib[0x6000:0x7000]+lib[0xa000:0xb000]
                def observe(data):
                    return subprocess.check_output([fixture,'90'],input=data)
                for mode, identity, equal in [('90', 'internal', 1), ('91', 'unknown', 0)]:
                    lines = subprocess.check_output([fixture, mode], input=raw).decode().splitlines()
                    for event, field in [('reply', ''), ('system_key', f' key_equal={equal}'), ('system', ' state=2')]:
                        row, = [line for line in lines if f'event={event} ' in line]
                        self.assertIn(f'image={identity}', row)
                        self.assertTrue(row.endswith(field), row)
                self.assertIn(b'image=unknown', subprocess.check_output([fixture,'91'], input=raw))
                for i in range(5):
                    damaged = bytearray(raw)
                    damaged[i*4096] ^= 1
                    self.assertNotIn(b'image=internal', observe(damaged))
            def run(mode):
                return subprocess.check_output([fixture,str(mode)], text=True)

            self.assertIn('consumer seq=1', run(28))
            self.assertIn('incomplete seq=1 site=4 phase=3', run(29))
            for mode in (47, 48, 49):
                trace = run(mode)
                self.assertIn('reg-gap', trace)
                self.assertNotIn(' outbound', trace)
            for mode, expected in enumerate(('filter-rejected','filter-emitted',
                                             'hotkeys-disabled','event-guard-blocked')):
                result = h.summarize(run(mode), CONSOLE, OBSERVED)
                self.assertEqual(result['events'][0]['disposition'], expected)
            def mapping(mode, page):
                return subprocess.check_output([fixture,str(mode)], input=page).decode()
            # Translation-time mismatch policy, without a TB fake: every pinned
            # site with its stock word is kept, a wrong word is skipped except
            # ENTER/BROKER, and their alternate stock words stay registered.
            policy = run(58).splitlines()
            rows = [line.split() for line in policy if line.startswith('mismatch ')]
            self.assertEqual(len(rows), h.SITES)
            for row in rows:
                fields = dict(item.split('=', 1) for item in row[1:])
                site = int(fields['site'])
                self.assertEqual(fields['good_skip'], '0')
                expected = '0' if site in (31, 24) else '1'
                self.assertEqual(fields['bad_skip'], expected, row)
                self.assertNotEqual(fields['bad_tag'], '0')
            alternate = {line.split()[1]: line.split() for line in policy
                         if line.startswith('alternate ')}
            for name in ('enter', 'broker'):
                fields = dict(item.split('=', 1) for item in alternate[name][2:])
                self.assertNotEqual(fields['tag'], '0')
                self.assertEqual(fields['skip'], '0')
            for mode in (50, 54, 55, 56):
                self.assertIn('stop reason=mapping', mapping(mode, bytes(4096)))
            root = (Path(firmware_assets.fw_root()) /
                    'firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root')
            internal_path = (root / 'usr/lib/ovip/HMIInternal/HMIInternalApplication'
                             / 'libHMIInternalApplication.so.1.0.0')
            mapping_pages = [root / 'usr/lib/ovip/UIFramework' /
                             (name + '.so.1.0.0') for name in (
                                 'HMIMasterLib/libHMIMasterLib',
                                 'ScreenManager/libHmiScreenManager')]
            # The observer's carousel/mapping pages are only exercised when
            # the pinned rootfs files are staged in this checkout.
            if internal_path.is_file() and all(
                    path.is_file() for path in mapping_pages):
                internal = internal_path.read_bytes()
                sites = re.findall(r'\[(\w+)\] = \{0x3790([0-9a-f]{4}),', h.SOURCE.read_text())
                self.assertEqual(len(sites), 10)
                for mode, (name, offset) in enumerate(sites + [('registration', 'de78')], 70):
                    start = 0x20000 + (int(offset, 16) & ~4095)
                    page = internal[start:start+4096]
                    self.assertIn(f'carousel event={name.lower()} homes=1 cpu=0',
                                  mapping(mode, page))
                    for pos in (17, int(offset, 16) & 4095):
                        bad = bytearray(page)
                        bad[pos] ^= 1
                        trace = mapping(mode, bad)
                        self.assertIn('stop reason=mapping', trace)
                        self.assertNotIn('carousel event=', trace)
                for name, label in [('HMIMasterLib/libHMIMasterLib', 'master'),
                                    ('ScreenManager/libHmiScreenManager', 'screen')]:
                    path = root / 'usr/lib/ovip/UIFramework' / (name+'.so.1.0.0')
                    page = path.read_bytes()[0x6b000:0x6c000]
                    trace = mapping(50, page)
                    for site in (31, 24):
                        self.assertIn(f'mapping site={site} code={label}', trace)
                    self.assertNotIn('stop reason=', trace)
                    self.assertEqual('entry broker=1' in trace, label=='master')
                    self.assertNotIn('entry broker=', mapping(57, page))
                    for mode in (52, 53, 54, 55, 56):
                        self.assertIn('stop reason=mapping', mapping(mode, page))
            # Lifecycle fixture bypasses master_code. Supply the two first-hit
            # records explicitly where that callback would have logged them.
            def mapped(first):
                return re.sub(r'(?m)^reg \d+ [12] broker$', lambda m:
                              'mapping site=24 code=master\n' + m[0],
                              first.replace('entry broker=1\n',
                                            'mapping site=31 code=master\nentry broker=1\n'),
                              count=1)

            def pair(mode):
                first = mapped(run(mode))
                second = first[first.index('begin seq='):].replace('seq=1', 'seq=2')
                n = first.count('\nreg ') + 1
                second = re.sub(r'reg [0-9]+ 0 home1', f'reg {n} 0 home2', second)
                return first + second

            def lifecycle(trace):
                return h.summarize(trace, CONSOLE, OBSERVED)['registration']

            direct = lifecycle(pair(60))
            self.assertEqual(direct['coverage'], 'numeric-path')
            for row in direct['at_home'][0].values():
                self.assertEqual(row['observed'], ['request', 'ready', 'direct',
                                                   'provider', 'outbound'])
            for mode in (61, 62, 63, 64):
                self.assertIn('reg-gap', run(mode))
                self.assertEqual(lifecycle(pair(mode)), {'coverage': 'incomplete'})
            for mode, missing, entry in [(40, 'available', False), (41, 'replay', False),
                                         (42, 'outbound', False), (45, 'broker', True),
                                         (46, None, True)]:
                result = lifecycle(pair(mode))
                self.assertEqual(result['coverage'], 'numeric-path')
                self.assertEqual(result['broker_slot_entry'], entry)
                for snapshot in result['at_home']:
                    for row in snapshot.values():
                        self.assertEqual(row.get('first_unobserved'), missing)
                        if mode == 46:
                            self.assertEqual(row['observed'][-2:], ['appended', 'removed'])
            # Another HMI client registering the same numeric rows is not a
            # gap: the tracked sequence stays byte-identical to mode 46.
            for mode in (100, 101):
                trace = run(mode)
                self.assertNotIn('reg-gap', trace)
                self.assertEqual(trace, run(46))
                self.assertEqual(lifecycle(pair(mode)), lifecycle(pair(46)))
            # A genuine re-registration by the tracked client resets the kind
            # sequence instead of failing it.
            again = run(102)
            self.assertNotIn('reg-gap', again)
            self.assertIn('reg 5 1 request', again)
            self.assertIn('reg 6 2 request', again)
            good = pair(46)
            screen = 'mapping site=31 code=screen\n'
            self.assertEqual(lifecycle(good + screen), lifecycle(good))
            for marker in ('mapping site=31 code=master\n', 'mapping site=24 code=master\n'):
                for damaged in (good.replace(marker, ''), good.replace(marker, '') + marker,
                                good.replace(marker, marker * 2),
                                good.replace(marker, marker.replace('master', 'screen')),
                                good.replace(marker, marker.replace('master', 'unknown'))):
                    with self.subTest(marker=marker, trace=damaged):
                        result = h.summarize(damaged, CONSOLE, OBSERVED)
                        self.assertFalse(result['attributed'])
                        self.assertEqual(result['registration'], {'coverage': 'incomplete'})
                        self.assertEqual(len(result['partial']['events']), 2)
                        self.assertNotIn('at_home', result['registration'])
            for damaged in (re.sub(r'(?m)^mapping .*\n', '', good),
                            good.replace('code=master', 'code=screen')):
                self.assertEqual(lifecycle(damaged), {'coverage': 'incomplete'})
            partial = h.summarize(good.split('begin seq=')[0], CONSOLE, OBSERVED)
            self.assertFalse(partial['attributed'])
            self.assertTrue(any(line.endswith(' appended') for line in
                                partial['partial']['records']))
            late = pair(46).replace('entry broker=1\n', '') + 'entry broker=1\n'
            self.assertEqual(lifecycle(late), {'coverage': 'incomplete'})
            self.assertEqual(lifecycle(pair(43)), {'coverage': 'incomplete'})
            # A slot-entry marker may land inside a HOME window; it must neither
            # break sequence attribution nor be counted as a row.
            inside = mapped(run(45)).splitlines()
            begin = next(i for i, s in enumerate(inside) if s.startswith('begin seq=1'))
            inside = '\n'.join(inside[:begin+1] + ['entry broker=2']
                               + inside[begin+1:]) + '\n'
            self.assertEqual(h.summarize(inside, CONSOLE, OBSERVED)['events'][0]
                             ['disposition'], 'filter-rejected')
            for bad in (run(40), pair(44), pair(46).replace('removed', 'appended'),
                        pair(40).replace('reg 2 ', 'reg 3 '), pair(40) + 'reg-gap\n',
                        pair(46).replace('entry broker=1\n', 'entry broker=2\n')):
                self.assertEqual(lifecycle(bad), {'coverage': 'incomplete'})
            self.assertEqual(run(27), f'armed api=7 sites={h.SITES}\n')
            # A trace from an observer without the send/slot probes still
            # attributes scans, but never claims a registration stage is absent.
            for older in (pair(46).replace('armed api=7 sites=44\n', 'armed api=7\n'),
                          pair(46).replace('sites=44', 'sites=31')):
                self.assertTrue(h.summarize(older, CONSOLE, OBSERVED)['attributed'])
                self.assertEqual(lifecycle(older), {'coverage': 'incomplete'})
            for damaged in (run(0).replace('rows=1', 'rows=0'),
                            run(0).replace('rows=1', 'rows=513'),
                            run(0).replace('done seq=1', '')):
                self.assertNotIn('scan', h.summarize(damaged, CONSOLE, OBSERVED)['events'][0])
            def event(mode):
                return h.summarize(run(mode), CONSOLE, OBSERVED)['events'][0]
            self.assertEqual(event(12)['scan']['state'], 'empty-list')
            self.assertEqual(event(1)['scan']['state'], 'matched-emission')
            for mode in (13, 21, 22):
                self.assertEqual(event(mode)['scan']['state'], 'no-matching-row')
            for mode in (14, 16, 17, 18, 19, 20, 23, 24, 25, 26):
                self.assertEqual(event(mode)['disposition'], 'undetermined')
                self.assertNotIn('scan', event(mode))
            for mode, name in enumerate(('faceplate', 'ssw', 'audio', 'display-context',
                                         'steering-wheel-type'), 30):
                scan = event(mode)['scan']
                self.assertEqual(scan['state'], 'matched-predicate-veto')
                self.assertEqual(scan['outputs']['32/0/178'][name], 1)
            both = event(15)['scan']
            self.assertEqual((both['rows'], both['matches']), (2, 2))
            self.assertEqual(both['outputs']['2/0/9773']['ssw'], 1)
            self.assertEqual(both['outputs']['32/0/178']['display-context'], 1)
            for mode, reason in enumerate(('deadline', 'limit', 'overlap'), 9):
                trace = run(mode)
                self.assertIn('stop reason=' + reason, trace)
                self.assertFalse(h.summarize(trace, CONSOLE, OBSERVED)['attributed'])
            for stop in ('stop reason=deadline extra=1\n',
                         'stpo reason=deadline\n'):
                self.assertFalse(h.summarize(run(1) + stop, CONSOLE, OBSERVED)
                                 ['attributed'])
            for bad in (dict(OBSERVED, snapshot_on=False), dict(OBSERVED, argv=None),
                        dict(OBSERVED, argv='qemu -plugin file=/tmp/other.so')):
                self.assertFalse(h.summarize(run(1), CONSOLE, bad)['attributed'])
            for mode in (4,5,6,7):
                self.assertFalse(h.summarize(run(mode), CONSOLE, OBSERVED)['attributed'])
            self.assertEqual(h.summarize(run(8), CONSOLE, OBSERVED)['events'][0]['disposition'],
                             'undetermined')
            for mismatch in ('', CONSOLE.replace('pid=91','pid=92'),
                             CONSOLE.replace('descriptor: 22','descriptor: 23'),
                             CONSOLE + CONSOLE.replace('pid=91','pid=93')):
                self.assertFalse(h.summarize(run(0), mismatch, OBSERVED)['attributed'])
            self.assertFalse(h.summarize(run(1), CONSOLE, None)['attributed'])

    def test_actual_signatures_and_build(self):
        firmware = (Path(firmware_assets.fw_root()) /
                    'firmware/w4-44.07.33.32')
        if not (firmware/'emulator/images/zImage').is_file():
            self.skipTest('set NAC_ASSETS to pinned firmware checkout')
        qemu = pinned_installed_qemu()
        if qemu is None:
            self.skipTest('installed QEMU is not the pinned build')
        root = firmware / 'unpacked/rootfs-nand/ubifs-root'
        # The ScreenManager pin validates the excluded mapping separately.
        pinned = [root / name for name in h.PINS
                  if '/' in name and '/ScreenManager/' not in name]
        if not all(path.is_file() for path in pinned):
            self.skipTest('pinned rootfs images not staged: set NAC_ASSETS to '
                          'the populated firmware checkout')
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'observer.so'
            h.build(qemu, firmware, out)
            self.assertTrue(out.is_file())
            with self.assertRaises(SystemExit):
                h.build(out,firmware,out)
        images = [path.read_bytes() for path in pinned]
        sites = re.findall(r'\{(0x[\da-f]+),(0x[\da-f]+)\}', h.SOURCE.read_text())
        # Literal tripwire: 50 sites[] entries (TOTAL_SITES = the 44 base COUNT
        # sites in h.SITES plus the 6 LUC_* master-panel sites added by d5eecc31)
        # and the 5 master_panel page literals beside the array = 55. Every
        # literal is ARM-opcode validated against the pinned images below, so
        # only the count expectation was stale, never an opcode/signature check.
        self.assertEqual(len(sites), 55)
        for pc, word in sites:
            matches = []
            for data in images:
                phoff, = struct.unpack_from('<I',data,28)
                size,n = struct.unpack_from('<HH',data,42)
                for i in range(n):
                    kind,offset,va,_,length,_,flags,_ = struct.unpack_from('<8I',data,phoff+size*i)
                    if kind==1 and flags&1 and va <= int(pc,16) < va+length:
                        matches.append(struct.unpack_from('<I',data,offset+int(pc,16)-va)[0])
            self.assertEqual(matches,[int(word,16)],pc)

        # Relocated AEC callbacks key on a page-relative opcode and full page.
        aec = re.findall(r'\{(0x[0-9a-f]+),(0x[0-9a-f]+),"(\w+)","([0-9a-f]{64})"\}',
                         h.SOURCE.read_text())
        self.assertEqual(len(aec), 64)
        pages = {}
        for path in ('bin/NodeStateManager', 'lib/libNodeStateMachine.so', 'bin/ovip/HMIInternalApplication/HMIInternalApplication',
                     'lib/ovip/AppFwk/Core/private/Extensions/libAppExecControlBackendPlugin.so',
                     'lib/ovip/AppFwk/Core/private/Extensions/libAEC.so',
                     'lib/ovip/AppFwk/Core/libControlService.so',
                     'lib/ovip/AppFwk/Core/libBaseClasses.so',
                     'lib/ovip/HMIInternal/HMIInternalApplication/libHMIInternalApplication.so.1.0.0'):
            data = (root / 'usr' / path).read_bytes()
            phoff, = struct.unpack_from('<I', data, 28)
            size, n = struct.unpack_from('<HH', data, 42)
            for i in range(n):
                kind, offset, va, _, length, _, flags, _ = struct.unpack_from('<8I', data, phoff+size*i)
                if kind != 1 or not flags & 1:
                    continue
                self.assertEqual(offset % 4096, va % 4096)
                for pos in range(offset & ~4095, offset+length, 4096):
                    page = data[pos:pos+4096]
                    pages[hashlib.sha256(page).hexdigest()] = page
        for off, word, name, digest in aec:
            self.assertIn(digest, pages, name)
            actual, = struct.unpack_from('<I', pages[digest], int(off, 16) & 4095)
            self.assertEqual(actual, int(word, 16), name)

        # Producer argument decoding is indexed by callback tag. Pin order,
        # exact image-relative offset and page, including interior TB sites.
        extensions = root / 'usr/lib/ovip/AppFwk/Core/private/Extensions'
        for start, library, names in (
            (50, root / 'usr/lib/libNodeStateMachine.so',
             'sem_update session_write product_pack nsm_set nsm_result '
             'rtp_open rtp_read rtp_return onuser_event onuser_entry onuser_dispatch'),
            (62, root / 'usr/lib/libNodeStateMachine.so', 'rtp_write rtp_written'),
            (28, 'libAEC.so', 'backend_session policy_session policy_change manager_change '
             'manager_available service_available service_get manager_get startup_change '
             'registration_pack registration_send manager_ready'),
            (40, 'libAppExecControlBackendPlugin.so', 'lc_nsm lc_register lc_registered '
             'lc_get lc_received lc_changed lc_convert lc_signal lc_client lc_service'),
        ):
            data = (extensions / library).read_bytes()
            for tag, expected in enumerate(names.split(), start):
                off, _, name, digest = aec[tag]
                self.assertEqual(name, expected)
                base = int(off, 16) & ~4095
                self.assertEqual(hashlib.sha256(data[base:base+4096]).hexdigest(), digest)
        # ARM PC-relative literal in the backend GetSessionState request.
        literal, = struct.unpack_from('<I', data, 0xc75c)
        session = 0xc4e0 + 8 + literal
        self.assertEqual(data[session:session+17], b'ProductLcSession\0')

        manager = (root / 'usr/bin/NodeStateManager').read_bytes()
        self.assertEqual(aec[61][:3], ('0x17414', '0xe5849204', 'session_init'))
        self.assertEqual(manager[0x1d488:0x1d499], b'ProductLcSession\0')
        self.assertEqual(struct.unpack_from('<I', manager, 0x1cd68)[0], 0x25488)
        self.assertEqual(struct.unpack_from('<I', manager, 0xf3b0)[0], 0xe3a09001)
        machine = (root / 'usr/lib/libNodeStateMachine.so').read_bytes()
        self.assertEqual(machine[0x23b78:0x23b85], b'/dev/vuc_sys\0')
        literal, = struct.unpack_from('<I', machine, 0x11710)
        session = 0x1153c + 8 + literal
        self.assertEqual(machine[session:session+17], b'ProductLcSession\0')
