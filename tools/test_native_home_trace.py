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

CONSOLE = ('NAC_FULLOS_PROC pattern=UIFwkMasterProcess pid=91 comm=UIFwkMasterProc\r\n'
           'NAC_HOME_DLT input 2000 0 0 1 1 ECU1 UIMP FWKT log info V 1 '
           '[ CommandReader::ctor() /dev/vuc_key descriptor: 22]\r\n')
OBSERVED = {'snapshot_on': True, 'argv': 'qemu-system-arm -plugin file=/tmp/home-trace.so,out=/tmp/sample'}
ARMED = 'NAC_HOME_BUS_ARMED t_ms=500 deadline_ms=180500 owner=:1.7\r\n'
END = 'NAC_HOME_BUS_END t_ms=180540 closed=0 signals=2 ignored=1 changes=1 overflow=0\r\n'


class NativeBuild(unittest.TestCase):
    def test_macos_keeps_linker_flags_and_symbol_spelling(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            qemu, header = base / 'qemu', base / 'qemu-plugin.h'
            for path in (qemu, header):
                path.write_bytes(b'valid')
            digest = hashlib.sha256(b'valid').hexdigest()
            with patch.object(h.sys, 'platform', 'darwin'), \
                    patch.object(h, 'HEADER', header), \
                    patch.object(h, 'PINS', {'qemu': digest, 'header': digest}), \
                    patch.object(h.subprocess, 'check_output', side_effect=[
                        '', '000 T _qemu_plugin_example\n', ' U _qemu_plugin_example\n']), \
                    patch.object(h.subprocess, 'run') as run:
                h.build(qemu, base, base / 'observer.so')
                self.assertIn('-bundle', run.call_args.args[0])
                self.assertIn('-Wl,-undefined,dynamic_lookup', run.call_args.args[0])

    def test_linux_build_checks_guest_and_symbols(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            qemu, header = base / 'qemu', base / 'qemu-plugin.h'
            firmware, output = base / 'firmware', base / 'observer.so'
            files = {'qemu': qemu, 'header': header,
                     'kernel': firmware / 'emulator/images/zImage',
                     'lib/example.so': firmware / 'unpacked/rootfs-nand/ubifs-root/lib/example.so'}
            digest = hashlib.sha256(b'valid').hexdigest()
            for path in files.values():
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b'valid')
            pins = {name: digest for name in files}
            with patch.object(h.sys, 'platform', 'linux'), \
                    patch.object(h, 'PINS', pins), patch.object(h, 'LINUX_QEMU_PIN', digest), \
                    patch.dict(os.environ, {'NAC_QEMU_PLUGIN_HEADER': str(header)}), \
                    patch.object(h.subprocess, 'check_output', side_effect=[
                        '-I/glib', '000 T qemu_plugin_example\n', ' U qemu_plugin_example\n']), \
                    patch.object(h.subprocess, 'run') as run:
                h.build(qemu, firmware, output)
                self.assertIn('-shared', run.call_args.args[0])
                self.assertIn('-fPIC', run.call_args.args[0])
            with patch.object(h.sys, 'platform', 'linux'), \
                    patch.object(h, 'PINS', pins), patch.object(h, 'LINUX_QEMU_PIN', digest), \
                    patch.dict(os.environ, {'NAC_QEMU_PLUGIN_HEADER': str(header)}), \
                    patch.object(h.subprocess, 'check_output', side_effect=[
                        '', '000 T qemu_plugin_other\n', ' U qemu_plugin_example\n']), \
                    patch.object(h.subprocess, 'run'):
                with self.assertRaisesRegex(SystemExit, 'API mismatch'):
                    h.build(qemu, firmware, output)
            files['lib/example.so'].unlink()
            with patch.object(h.sys, 'platform', 'linux'), \
                    patch.object(h, 'PINS', pins), patch.object(h, 'LINUX_QEMU_PIN', digest), \
                    patch.dict(os.environ, {'NAC_QEMU_PLUGIN_HEADER': str(header)}), \
                    patch.object(h.subprocess, 'run') as run:
                with self.assertRaisesRegex(SystemExit, 'lib/example.so'):
                    h.build(qemu, firmware, output)
                run.assert_not_called()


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
        evidence = ROOT / 'evidence/w87-carousel-gate'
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
        self.assertIn('if (homes>=2) goto out;', producer)
        self.assertIn('homes++;', producer)
        for item in result['carousel_observed']:
            self.assertLessEqual(item['homes'], 2)

    def test_retained_18_site_trace_remains_supported(self):
        fixture = (ROOT / 'evidence/w87-carousel-gate/wide-order.txt').read_text()
        result = h.w87_readout('armed api=7 sites=44\n' + fixture)
        self.assertTrue(result['valid'], result)
        self.assertEqual(result['observer']['aec_sites'], 18)
        self.assertEqual(result['aec_observed'][-1]['event'], 'metadata_call')

    def test_committed_slot8_captures_match_producer_versions(self):
        key_trace = (ROOT / 'evidence/w87-key-slot8/witness/home-trace.local').read_text()
        key_result = h.w87_readout(key_trace)
        self.assertTrue(key_result['valid'], key_result)
        self.assertEqual(key_result['observer']['aec_sites'], 28)
        key_events = [event for event in key_result['aec_observed']
                      if event['event'] == 'system_key']
        self.assertEqual(len(key_events), 4)
        self.assertEqual(key_events[2]['image'], 'internal')
        self.assertEqual(key_events[2]['key_equal'], 0)

        fingerprint_trace = (
            ROOT / 'evidence/w87-fingerprint-slot8/witness/home-trace.local').read_text()
        fingerprint_result = h.w87_readout(fingerprint_trace)
        self.assertTrue(fingerprint_result['valid'], fingerprint_result)
        self.assertEqual(fingerprint_result['observer']['aec_sites'], 27)
        self.assertTrue(any(event['image'] == 'internal'
                            for event in fingerprint_result['aec_observed']))

    def test_key_capture_preserves_gate_sequences_without_lifecycle_inference(self):
        trace = (ROOT / 'evidence/w87-key-slot8/witness/home-trace.local').read_text()
        result = h.w87_readout(trace)
        self.assertTrue(result['valid'], result)
        for home in (1, 2):
            events = [row['event'] for row in result['carousel_observed']
                      if row['homes'] == home and row['event'] in
                      ('handler', 'gate', 'return_path')]
            self.assertEqual(events, ['handler', 'gate', 'return_path'])
        internal_keys = [row for row in result['aec_observed']
                         if row['event'] == 'system_key' and row['image'] == 'internal']
        self.assertEqual([row['key_equal'] for row in internal_keys], [0])
        self.assertEqual(result['inferences'], [])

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
                    (ROOT / 'evidence/w87-carousel-gate/wide-order.txt').read_text())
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


class RequestShow(unittest.TestCase):
    def test_readout_requires_ordered_second_home_and_call_chain(self):
        arm = f'armed api=7 sites={h.SITES}\n'
        homes = ('home seq=1 pid=91 tid=91 fd=22 count=5\n'
                 'home seq=3 pid=91 tid=91 fd=22 count=5\n')
        base = arm + homes + 'filter seq=3 accepted=1\ndone seq=3\n'
        call, entry, returned = (f'request_show event={event} home=2 seq=3\n'
                                 for event in ('call', 'entry', 'return'))
        for rows, events in ((call, ['call']), (call + entry + returned,
                                                ['call', 'entry', 'return'])):
            self.assertEqual(h.w87_readout(base + rows)['request_show'],
                             {'covered': True, 'home_sequence': 3, 'events': events,
                              'skip_reason': None})
        skip = 'request_show event=skip home=2 seq=3 reason=expired\n'
        self.assertEqual(h.w87_readout(base + skip)['request_show'],
                         {'covered': True, 'home_sequence': 3, 'events': [],
                          'skip_reason': 'expired'})
        for trace in (base + skip + call, base + call + skip, base + skip + skip,
                      base + skip.replace('expired', 'unknown'), base + entry, base + call + returned, base + call + call,
                      base + call.replace('seq=3', 'seq=2'), arm + call + homes,
                      base.replace('accepted=1', 'accepted=0') + call,
                      base.replace(f'sites={h.SITES}', 'sites=44') + call):
            self.assertFalse(h.w87_readout(trace)['valid'], trace)
        detail = ('request_show event=detail home=2 seq=3 screen=HMI_2115 '
                  'route=local lookup=found item=available\n')
        chain = base + call + entry + returned
        self.assertEqual(h.w87_readout(chain + detail)['request_show_detail'],
                         {'screen': 'HMI_2115', 'route': 'local',
                          'lookup': 'found', 'item': 'available'})
        legacy = chain.replace(f'sites={h.SITES}', 'sites=46')
        self.assertTrue(h.w87_readout(legacy)['valid'])
        for trace in (legacy + detail, chain + detail + detail, base + call + detail,
                      chain + detail.replace('route=local', 'route=external'),
                      chain + detail.replace('lookup=found', 'lookup=missing')):
            self.assertFalse(h.w87_readout(trace)['valid'], trace)
        self.assertFalse(h.w87_readout('armed api=7 sites=44\n')['request_show']['covered'])

    def test_home_panel_readout(self):
        arm = f'armed api=7 sites={h.SITES}\n'
        home = 'home seq=1 pid=91 tid=91 fd=22 count=5\n'
        base = arm + home + 'filter seq=1 accepted=0\ndone seq=1\n'
        summary = 'home_panel event=summary seq=1 decision=unknown guard=entry_unobserved\n'
        hidden = 'home_panel event=hidden_in_window seq=1\n'
        result = h.w87_readout(base + summary + hidden)
        self.assertEqual(result['home_panel']['events'], [
            {'home_sequence': 1, 'decision': 'unknown', 'guard': 'entry_unobserved',
             'hide_receipt': 'observed_in_window'},
        ])
        self.assertEqual(h.w87_readout(base)['home_panel']['events'][0]['decision'], 'unknown')
        blocked = base.replace('filter seq=1 accepted=0', 'blocked seq=1')
        no_call = summary.replace('entry_unobserved', 'call_unobserved')
        self.assertTrue(h.w87_readout(blocked + no_call + hidden)['valid'])
        self.assertFalse(h.w87_readout(blocked + summary)['valid'])
        self.assertFalse(h.w87_readout(arm + home + 'done seq=1\n' + no_call)['valid'])
        legacy = base.replace(f'sites={h.SITES}', f'sites={h.PANEL_SITES}')
        legacy_decision = 'home_panel event=loading seq=1\n'
        self.assertTrue(h.w87_readout(legacy + legacy_decision + hidden)['valid'])
        for trace in (legacy + summary, base + legacy_decision, base + hidden, base + summary * 2,
                      base + summary + hidden * 2, arm + home + summary,
                      base + summary.replace('seq=1', 'seq=2'),
                      base + summary.replace('decision=unknown', 'decision=loading'),
                      base + summary + home.replace('seq=1', 'seq=2') + hidden):
            self.assertFalse(h.w87_readout(trace)['valid'], trace)

    def test_pinned_frames_and_page_rejection(self):
        default_header = h.HEADER if sys.platform == 'darwin' else h.LINUX_HEADER
        header = Path(os.environ.get('NAC_QEMU_PLUGIN_HEADER', str(default_header)))
        root = Path(os.environ.get('NAC_ASSETS', ROOT)) / (
            'firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root')
        pages = []
        for suffix, offset in (('libHMIInternalApplication.so.1.0.0', 0x2c000),
                               ('libHmiScreenManager.so.1.0.0', 0x36000),
                               ('libHmiScreenManager.so.1.0.0', 0x25000),
                               ('libHmiScreenManager.so.1.0.0', 0x1b000)):
            name = next(name for name in h.PINS if name.endswith(suffix))
            if not (root / name).is_file() or not header.is_file():
                self.skipTest('requires pinned firmware and QEMU plugin header')
            image = (root / name).read_bytes()
            self.assertEqual(hashlib.sha256(image).hexdigest(), h.PINS[name])
            pages.append(image[offset:offset+4096])
        with tempfile.TemporaryDirectory() as tmp:
            fixture = Path(tmp) / 'fixture'
            flags = subprocess.check_output(['pkg-config', '--cflags', '--libs', 'glib-2.0'],
                                            text=True).split()
            linker = (['-Wl,-dead_strip'] if sys.platform == 'darwin' else
                      ['-ffunction-sections', '-fdata-sections', '-Wl,--gc-sections'])
            subprocess.run(['cc', '-O2', '-Wall', '-Wextra', '-Werror', *linker,
                            '-I' + str(header.parent),
                            str(ROOT / 'tests/native_home_trace_fixture.c'),
                            *flags, '-o', fixture], check=True)

            def run(mode, data=b''.join(pages)):
                return subprocess.check_output([fixture, str(mode)], input=data).decode()

            def panel_page(suffix, offset):
                name = next(name for name in h.PINS if name.endswith(suffix))
                image = (root / name).read_bytes()
                self.assertEqual(hashlib.sha256(image).hexdigest(), h.PINS[name])
                return image[offset:offset+4096]

            runup_page = panel_page('libHMIInternalApplication.so.1.0.0', 0x26000)
            timing = h.w87_readout(run(81, runup_page))['timing']
            self.assertEqual(len(timing['runup']), 1)
            self.assertEqual(timing['runup'][0]['since_home_us'], {})
            rejected_runup = bytearray(runup_page)
            rejected_runup[17] ^= 1
            trace = run(81, rejected_runup)
            self.assertIn('stop reason=mapping', trace)
            self.assertNotIn('timing elapsed_us=', trace)

            master = 'libHMIMasterLib.so.1.0.0'
            panel_pages = (panel_page(master, 0x51000) + panel_page(master, 0x7c000) +
                           panel_page('libHMIInternalApplication.so.1.0.0', 0x26000) +
                           panel_page(master, 0x7b000))
            for mode, decision, guard in (
                (110, 'loading', 'verified'), (111, 'close', 'verified'),
                (112, 'unknown', 'opcode'), (113, 'loading', 'verified'),
                (114, 'unknown', 'arguments'), (115, 'unknown', 'stack'),
                (116, 'unknown', 'return_link'),
                (117, 'returned_without_watched_signal', 'verified'),
                (118, 'unknown', 'entry_unobserved'),
                (119, 'unknown', 'resume_unobserved'), (120, 'unknown', 'return_link'),
            ):
                with self.subTest(mode=mode):
                    outcome = h.w87_readout(run(mode, panel_pages))['home_panel']['events'][0]
                    self.assertEqual((outcome['decision'], outcome['guard']), (decision, guard))
                    receipt = 'unknown' if mode == 113 else 'observed_in_window'
                    self.assertEqual(outcome['hide_receipt'], receipt)
            for page in range(4):
                damaged = bytearray(panel_pages)
                damaged[page * 4096 + 4095] ^= 1
                outcome = h.w87_readout(run(110, damaged))['home_panel']['events'][0]
                self.assertEqual(outcome['decision'], 'loading' if page == 2 else 'unknown')
                self.assertEqual(outcome['guard'], 'verified' if page == 2 else 'page')
                self.assertEqual(outcome['hide_receipt'],
                                 'unknown' if page == 2 else 'observed_in_window')
            damaged = bytearray(panel_pages)
            damaged[8191] ^= 1
            silent = h.w87_readout(run(117, damaged))['home_panel']['events'][0]
            self.assertEqual((silent['decision'], silent['guard']), ('unknown', 'page'))

            def events(trace):
                return re.findall(r'^request_show event=(call|entry|return|skip) ', trace, re.M)

            self.assertEqual(events(run(92)), ['call', 'entry', 'return'])
            self.assertEqual(events(run(101)), ['call'])
            self.assertIn('request_show event=skip home=2 seq=2 reason=expired', run(102))
            self.assertEqual(events(run(93)), ['call'])
            self.assertIn('stop reason=mapping', run(94))
            self.assertEqual(events(run(94)), ['call'])
            self.assertEqual(events(run(95)), ['call', 'entry'])
            for mode, reason in ((96, 'expired'), (97, 'null_screen'),
                                 (98, 'argument_mapping'), (99, 'stack'),
                                 (100, 'null_manager')):
                with self.subTest(reason=reason):
                    trace = run(mode)
                    self.assertEqual(events(trace), ['skip'])
                    self.assertIn(f'request_show event=skip home=2 seq=2 reason={reason}', trace)
            for mode, detail in (
                (103, 'screen=HMI_2115 route=local lookup=found item=available'),
                (104, 'screen=HMI_2115 route=external lookup=unknown item=unknown'),
                (105, 'screen=HMI_2115 route=local lookup=missing item=unknown'),
                (106, 'screen=HMI_2115 route=local lookup=unknown item=unknown'),
                (107, 'screen=unknown route=local lookup=found item=available'),
                (108, 'screen=HMI_2115 route=local lookup=found item=missing'),
            ):
                with self.subTest(detail=detail):
                    self.assertIn(f'request_show event=detail home=2 seq=2 {detail}', run(mode))
            self.assertIn('stop reason=mapping', run(109))
            self.assertNotIn('event=detail', run(109))
            damaged_lookup = bytearray(b''.join(pages))
            damaged_lookup[3*4096-1] ^= 1
            self.assertIn('stop reason=mapping', run(103, damaged_lookup))
            damaged = bytearray(b''.join(pages))
            damaged[8191] ^= 1
            rejected = run(92, damaged)
            self.assertEqual(events(rejected), ['call'])
            self.assertIn('stop reason=mapping', rejected)


class Timing(unittest.TestCase):
    def test_timing_readout_and_legacy_attribution(self):
        arm = f'armed api=7 sites={h.SITES}\n'
        home = 'home seq=2 pid=91 tid=91 fd=22 count=5\n'
        runup = 'carousel event=runup homes=1 cpu=2\n'
        legacy = arm + 'begin seq=2 fd=22\n' + home + runup
        timed = legacy.replace(arm, arm + h.TIMING_HEADER + '\n').replace(
            home, home + 'timing elapsed_us=100\n').replace(
            runup, runup + 'timing elapsed_us=60000101\n')
        self.assertNotIn('timing', h.w87_readout(legacy))
        timing = h.w87_readout(timed)['timing']
        self.assertEqual(timing['home_elapsed_us'], {2: 100})
        self.assertEqual(timing['runup'], [
            {'elapsed_us': 60000101, 'cpu': 2, 'since_home_us': {2: 60000001}}])
        self.assertEqual(h.summarize(timed, CONSOLE, OBSERVED),
                         h.summarize(legacy, CONSOLE, OBSERVED))
        for bad in (timed.replace('60000101', '99'), timed.replace('60000101', '420000000'),
                    timed.replace('homes=1', 'homes=0'), timed + 'timing elapsed_us=100\n',
                    timed.replace('timing elapsed_us=100\n', ''),
                    timed.replace('timing elapsed_us=60000101\n', 'timing runup_limit=32\n')):
            self.assertEqual(h.w87_readout(bad)['reason'], 'invalid-timing-record')

    def test_runup_marker_readout(self):
        arm = f'armed api=7 sites={h.SITES}\n{h.TIMING_HEADER}\n'
        attempt = 'runup_marker event=attempt homes=0 elapsed_us=5\n'
        failure = 'runup_marker event=open_failed homes=0 elapsed_us=6\n'
        self.assertEqual(h.w87_readout(arm)['runup_marker'],
                         {'events': [], 'return_pending': False})
        self.assertTrue(h.w87_readout(arm + attempt)['runup_marker']['return_pending'])
        outcome = h.w87_readout(arm + attempt + failure)['runup_marker']
        self.assertFalse(outcome['return_pending'])
        self.assertEqual(outcome['events'][-1]['event'], 'open_failed')
        legacy = arm.replace(f'sites={h.SITES}', f'sites={h.PANEL_CHAIN_SITES}')
        self.assertNotIn('runup_marker', h.w87_readout(legacy))
        for bad in (arm + failure, arm + attempt * 2,
                    arm + attempt + failure.replace('us=6', 'us=4'),
                    arm + attempt + failure.replace('homes=0', 'homes=1'),
                    arm + attempt + failure.replace('us=6', 'us=420000000'),
                    arm + attempt.replace('attempt', 'attempt private=1'),
                    legacy + attempt):
            with self.subTest(trace=bad[:180]):
                self.assertEqual(h.w87_readout(bad)['reason'],
                                 'invalid-runup-marker-record')
        pair = attempt + failure.replace('us=6', 'us=5')
        self.assertTrue(h.w87_readout(arm + pair * 32)['valid'])
        self.assertEqual(h.w87_readout(arm + pair * 32 + attempt)['reason'],
                         'invalid-runup-marker-record')

    def test_fixture_timing_bounds(self):
        default_header = h.HEADER if sys.platform == 'darwin' else h.LINUX_HEADER
        header = Path(os.environ.get('NAC_QEMU_PLUGIN_HEADER', str(default_header)))
        header = Path(os.environ.get('NAC_QEMU_PLUGIN_HEADER', str(header)))
        if not header.is_file():
            self.skipTest('requires QEMU plugin header')
        flags = subprocess.check_output(['pkg-config', '--cflags', '--libs', 'glib-2.0'],
                                        text=True).split()
        linker = (['-Wl,-dead_strip'] if sys.platform == 'darwin' else
                  ['-ffunction-sections', '-fdata-sections', '-Wl,--gc-sections'])
        with tempfile.TemporaryDirectory() as tmp:
            fixture = Path(tmp) / 'fixture'
            subprocess.run(['cc', '-O2', '-Wall', '-Wextra', '-Werror', *linker,
                            '-I' + str(header.parent),
                            str(ROOT / 'tests/native_home_trace_fixture.c'),
                            *flags, '-o', fixture], check=True)
            for mode in ('-1', '-2'):
                trace = subprocess.check_output([fixture, mode], text=True)
                timing = h.w87_readout(trace)['timing']
                self.assertEqual(list(timing['home_elapsed_us']), [1] if mode == '-1' else [])
                self.assertEqual(len(timing['runup']), h.RUNUP_TIMING_LIMIT)
                self.assertTrue(timing['runup_truncated'])
                self.assertEqual(trace.count('timing runup_limit=32\n'), 1)
                self.assertEqual(len(h.w87_readout(trace)['carousel_observed']), 34)

            for mode, expected in (('-3', 'open_failed'), ('-4', 'open_ok')):
                trace = subprocess.check_output([fixture, mode], text=True)
                marker = h.w87_readout(trace)['runup_marker']
                self.assertEqual([event['event'] for event in marker['events']],
                                 ['attempt', expected])
            bad = subprocess.check_output([fixture, '-5'], text=True)
            self.assertEqual(h.w87_readout(bad)['reason'], 'trace-stopped')


@unittest.skipUnless(h.HEADER.exists() and sys.platform == 'darwin', 'macOS QEMU 11.1.4 headers')
class Plugin(unittest.TestCase):
    def test_callbacks_and_attribution(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture = Path(tmp) / 'fixture'
            flags = subprocess.check_output(['pkg-config','--cflags','--libs','glib-2.0'],
                                            text=True).split()
            subprocess.run(['cc','-O2','-Wall','-Wextra','-Werror','-Wl,-dead_strip',
                            '-I'+str(h.HEADER.parent), *flags,
                            str(ROOT/'tests/native_home_trace_fixture.c'),'-o',fixture],check=True)
            if os.environ.get('NAC_ASSETS'):
                usr = Path(os.environ['NAC_ASSETS']) / 'firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr'
                app = (usr/'bin/ovip/HMIInternalApplication/HMIInternalApplication').read_bytes()
                lib = (usr/'lib/ovip/AppFwk/Core/libControlService.so').read_bytes()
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
            for mode in (50, 54, 55, 56):
                self.assertIn('stop reason=mapping', mapping(mode, bytes(4096)))
            root = (Path(os.environ.get('NAC_ASSETS', ROOT)) /
                    'firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root')
            if root.is_dir():
                internal = (root / 'usr/lib/ovip/HMIInternal/HMIInternalApplication'
                            / 'libHMIInternalApplication.so.1.0.0').read_bytes()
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
        firmware = Path(os.environ.get('NAC_ASSETS',ROOT)) / 'firmware/w4-44.07.33.32'
        if not (firmware/'emulator/images/zImage').is_file():
            self.skipTest('set NAC_ASSETS to pinned firmware checkout')
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'observer.so'
            h.build(Path.home()/'nac-qemu-native/qemu-system-arm',firmware,out)
            self.assertTrue(out.is_file())
            with self.assertRaises(SystemExit):
                h.build(out,firmware,out)
        root = firmware / 'unpacked/rootfs-nand/ubifs-root'
        # ScreenManager overlaps the alternate master mapping.
        images = [(root / name).read_bytes() for name in h.PINS
                  if '/' in name and '/ScreenManager/' not in name]
        sites = re.findall(r'\{(0x[\da-f]+),(0x[\da-f]+)\}', h.SOURCE.read_text())
        self.assertEqual(len(sites), h.PANEL_CHAIN_SITES + 5)
        for pc, word in sites:
            matches = []
            candidates = images
            if int(pc,16) in (0x37756714, 0x377568d4, 0x37756814, 0x37745d00, 0x3773bc74):
                candidates = [(root / name).read_bytes() for name in h.PINS
                              if '/ScreenManager/' in name]
            for data in candidates:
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
        self.assertEqual(len(aec), 28)
        pages = {}
        for path in ('bin/ovip/HMIInternalApplication/HMIInternalApplication',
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
