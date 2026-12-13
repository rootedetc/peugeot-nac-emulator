"""Offline-only checks. Do not execute QEMU."""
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
            def run(mode):
                return subprocess.check_output([fixture,str(mode)], text=True)

            for mode, expected in enumerate(('filter-rejected','filter-emitted',
                                             'hotkeys-disabled','event-guard-blocked')):
                result = h.summarize(run(mode), CONSOLE, OBSERVED)
                self.assertEqual(result['events'][0]['disposition'], expected)
            def pair(mode):
                first = run(mode)
                second = first[first.index('begin seq='):].replace('seq=1', 'seq=2')
                n = first.count('\nreg ') + 1
                second = re.sub(r'reg [0-9]+ 0 home1', f'reg {n} 0 home2', second)
                return first + second

            def lifecycle(trace):
                return h.summarize(trace, CONSOLE, OBSERVED)['registration']

            for mode, missing in [(40, 'available'), (41, 'replay'), (42, 'broker'),
                                  (43, None)]:
                result = lifecycle(pair(mode))
                self.assertEqual(result['coverage'], 'numeric-path')
                for snapshot in result['at_home']:
                    for row in snapshot.values():
                        self.assertEqual(row.get('first_unobserved'), missing)
                        if mode == 43:
                            self.assertEqual(row['observed'][-2:], ['appended', 'removed'])
            for bad in (run(40), pair(44), pair(43).replace('removed', 'appended'),
                        pair(40).replace('reg 2 ', 'reg 3 '), pair(40) + 'reg-gap\n'):
                self.assertEqual(lifecycle(bad), {'coverage': 'incomplete'})
            self.assertEqual(run(27), 'armed api=7\n')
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
        images = [(root / name).read_bytes() for name in h.PINS if '/' in name]
        sites = re.findall(r'\{(0x[\da-f]+),(0x[\da-f]+)\}', h.SOURCE.read_text())
        self.assertEqual(len(sites), 35)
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
