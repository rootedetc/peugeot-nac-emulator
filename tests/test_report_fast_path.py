#!/usr/bin/env python3
"""Offline checks for report.sh's batched probes and bounded DLT dump.

No guest, no QEMU: the shell stanzas are executed with recording stubs just
like tests/test_stock_startup_order.py's ReportProbeTest.
"""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'emulator-rt/guest/stock-overlay/report.sh'


def fragment(start, end):
    text = REPORT.read_text()
    return text[text.index(start):text.index(end, text.index(start))]


class WatchedUnitsBatchTest(unittest.TestCase):
    WATCHED = 'alpha.service beta.service gamma.service'

    def _run(self, stub_body):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            bindir = base / 'bin'
            bindir.mkdir()
            log = base / 'calls.log'
            stub = bindir / 'systemctl'
            stub.write_text('#!/bin/sh\n'
                            f'printf "%s\\n" "$*" >>"{log}"\n' + stub_body)
            stub.chmod(0o755)
            code = fragment("# Watched unit matrix. systemd 204's",
                            '# Effective startup-order')
            code = code.replace('/tmp/', str(base) + '/')
            script = 'watched="' + self.WATCHED + '"\n' + code
            proc = subprocess.run(['sh', '-c', script], capture_output=True,
                                  text=True,
                                  env={'PATH': f'{bindir}:/bin:/usr/bin'})
            return proc, log.read_text() if log.exists() else ''

    def test_single_multi_unit_show_produces_the_same_rows(self):
        stub = (
            'if [ "$1" = show ]; then\n'
            '  for a in "$@"; do case "$a" in *.service) u="$a";;\n'
            '    esac; done\n'
            'fi\n'
            'for u in alpha.service beta.service gamma.service; do\n'
            '  echo "Id=$u"; echo ActiveState=active; echo SubState=running; echo\n'
            'done\n'
            'echo InactiveExitTimestampMonotonic=9500000\n'
            'echo Id=pulseaudio.service\n'
            'echo ActiveEnterTimestampMonotonic=16000000\n'
            'echo\n'
            'echo Id=sysinit.target\n'
            'echo InactiveExitTimestampMonotonic=0\n'
            'echo ActiveEnterTimestampMonotonic=9500000\n')
        proc, calls = self._run(stub)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        lines = [l for l in proc.stdout.splitlines()
                 if l.startswith('NAC_FULLOS_UNIT ')]
        self.assertEqual(lines, [
            'NAC_FULLOS_UNIT unit=alpha.service active=active sub=running',
            'NAC_FULLOS_UNIT unit=beta.service active=active sub=running',
            'NAC_FULLOS_UNIT unit=gamma.service active=active sub=running',
        ])
        self.assertEqual(len(calls.splitlines()), 1, calls)
        self.assertIn('NAC_FULLOS_UNIT_SPAN unit=pulseaudio.service '
                      'begin_us=9500000 end_us=16000000', proc.stdout)
        self.assertNotIn('NAC_FULLOS_UNIT_SPAN unit=sysinit.target', proc.stdout)

    def test_fallback_uses_per_unit_queries_when_batch_is_empty(self):
        stub = (
            'case "$1" in\n'
            '  is-active) echo active ;;\n'
            '  show) case "$3" in SubState) echo SubState=running ;;\n'
            '         *) : ;; esac ;;\n'
            'esac\n')
        proc, calls = self._run(stub)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        lines = [l for l in proc.stdout.splitlines()
                 if l.startswith('NAC_FULLOS_UNIT ')]
        self.assertEqual(len(lines), 3, proc.stdout)
        self.assertTrue(all('active=active sub=running' in l for l in lines))
        self.assertGreaterEqual(len(calls.splitlines()), 6)


class OrderBatchTest(unittest.TestCase):
    def _run(self, order_text, stub_body):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            bindir = base / 'bin'
            bindir.mkdir()
            runtime = base / 'run'
            runtime.mkdir()
            (runtime / 'startup-order.list').write_text(order_text)
            log = base / 'calls.log'
            stub = bindir / 'systemctl'
            stub.write_text('#!/bin/sh\n'
                            f'printf "%s\\n" "$*" >>"{log}"\n' + stub_body)
            stub.chmod(0o755)
            code = fragment('order_file=/run/nac-full/startup-order.list',
                            '# Effective HMI app unit settings')
            code = code.replace('/run/nac-full/startup-order.list',
                                'RUN_ORDER_FILE')
            code = code.replace('/tmp/', str(base) + '/')
            code = code.replace('RUN_ORDER_FILE',
                                str(runtime / 'startup-order.list'))
            code = code.replace('systemctl', 'systemctl')
            script = ('order_lane=offscreen\n' + code)
            proc = subprocess.run(['sh', '-c', script], capture_output=True,
                                  text=True,
                                  env={'PATH': f'{bindir}:/bin:/usr/bin'})
            return proc, log.read_text() if log.exists() else ''

    def test_one_batched_show_evaluates_all_edges(self):
        order = (
            '# comment\n'
            'earlier.service later.service both reason\n'
            'ghost.service shadow.service both missing\n'
            'xvfb.service app.service display display-only\n')
        stub = (
            'if [ "$1" = show ]; then\n'
            '  echo Id=later.service; echo After=earlier.service; echo Before=; echo\n'
            '  echo Id=earlier.service; echo After=; echo Before=; echo\n'
            '  echo Id=ghost.service; echo After=; echo Before=; echo\n'
            '  echo Id=shadow.service; echo After=; echo Before=; echo\n'
            '  echo Id=xvfb.service; echo After=; echo Before=; echo\n'
            '  echo Id=app.service; echo After=; echo Before=; echo\n'
            'fi\n')
        proc, calls = self._run(order, stub)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('NAC_FULLOS_ORDER earlier=earlier.service '
                      'later=later.service present=1 lane=both', proc.stdout)
        self.assertIn('NAC_FULLOS_ORDER earlier=ghost.service '
                      'later=shadow.service present=0 lane=both', proc.stdout)
        self.assertIn('NAC_FULLOS_ORDER earlier=xvfb.service '
                      'later=app.service present=na lane=display', proc.stdout)
        self.assertIn('NAC_FULLOS_ORDER_COUNT edges=2 missing=1 lane=offscreen',
                      proc.stdout)
        self.assertEqual(len(calls.splitlines()), 1, calls)


class BusCheckBatchTest(unittest.TestCase):
    def _run(self, list_reply):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            bindir = base / 'bin'
            bindir.mkdir()
            log = base / 'calls.log'
            stub = bindir / 'dbus-send'
            stub.write_text(
                '#!/bin/sh\n'
                f'printf "%s\\n" "$*" >>"{log}"\n'
                'case "$*" in\n'
                '  *ListNames*) printf "%s\\n" "$LIST_REPLY" ;;\n'
                '  *NameHasOwner*) echo "method return"; echo " boolean true" ;;\n'
                'esac\n')
            stub.chmod(0o755)
            code = fragment('bus_names=$(/usr/bin/dbus-send',
                            'bus_check org.freedesktop.DBus')
            code = code.replace('/usr/bin/dbus-send', 'dbus-send')
            script = code + (
                '\nbus_check org.ovip.uifwk\n'
                'bus_check net.connman\n'
                'bus_check absent.service\n')
            env = {'PATH': f'{bindir}:/bin:/usr/bin', 'LIST_REPLY': list_reply}
            proc = subprocess.run(['sh', '-c', script], capture_output=True,
                                  text=True, env=env)
            return proc, log.read_text() if log.exists() else ''

    def test_single_list_names_call_reports_ownership(self):
        proc, calls = self._run('string "org.ovip.uifwk"\nstring "net.connman"')
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('NAC_FULLOS_NAME name=org.ovip.uifwk owner=1', proc.stdout)
        self.assertIn('NAC_FULLOS_NAME name=net.connman owner=1', proc.stdout)
        self.assertIn('NAC_FULLOS_NAME name=absent.service owner=0', proc.stdout)
        self.assertEqual(len(calls.splitlines()), 1, calls)
        self.assertIn('ListNames', calls)

    def test_no_list_reply_falls_back_to_name_has_owner(self):
        proc, calls = self._run('')
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(len(calls.splitlines()), 4, calls)  # 1 + 3 names
        self.assertIn('owner=1', proc.stdout)


class JournalWaitSleepTest(unittest.TestCase):
    def test_last_failed_iteration_does_not_sleep(self):
        text = REPORT.read_text()
        start = text.index('report_journal_wait() {')
        end = text.index('\n}\n', start) + 3
        script = (
            'journal_iters=2\njournal_step=2\n'
            'journalctl() { :; }\n'
            'sleep() { echo "SLEPT $1"; }\n'
            + text[start:end].replace('/usr/bin/journalctl', 'journalctl')
            + '\nreport_journal_wait unit pattern\n'
        )
        proc = subprocess.run(['sh', '-c', script], capture_output=True,
                              text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout.splitlines(), ['SLEPT 2', '2'])


class DltBoundTest(unittest.TestCase):
    def test_dlt_output_is_capped_and_counted(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            dlt = base / 'dltoffline'
            dlt.mkdir()
            (dlt / 'a.dlt').write_text('a')
            (dlt / 'b.dlt').write_text('b')
            fake_convert = base / 'dlt-convert'
            fake_convert.write_text(
                '#!/bin/sh\n'
                'i=0\nwhile [ "$i" -lt 50 ]; do\n'
                '  i=$((i + 1))\n'
                '  echo "999 2026/11/24 12:00:00.000000 100 ECU1 SETT 518- log info V 5 [ DispMgrServices Notify_DayNightChange $i]"\n'
                'done\n')
            fake_convert.chmod(0o755)
            code = fragment('echo "NAC_FULLOS_DLT_BEGIN"',
                            '# Final verdict.')
            code = code.replace('/tmp/', str(base) + '/')
            code = code.replace('/usr/bin/dlt-convert', str(fake_convert))
            # GNU timeout on the host takes a positional duration (the guest
            # BusyBox timeout uses -t); adapt the fragment for the test.
            code = code.replace('/usr/bin/timeout -t', 'timeout')
            env = {'PATH': '/usr/bin:/bin', 'NAC_FULLOS_DLT_LINES': '10'}
            proc = subprocess.run(['sh', '-c', code], capture_output=True,
                                  text=True, env=env)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            dlt_lines = [l for l in proc.stdout.splitlines()
                         if 'DispMgrServices' in l]
            self.assertEqual(len(dlt_lines), 10, proc.stdout)
            self.assertIn('NAC_FULLOS_DLT_LINES total=100 shown=10',
                          proc.stdout)
            self.assertIn('NAC_FULLOS_DLT_END', proc.stdout)


class NavJournalProbeTest(unittest.TestCase):
    def test_nav_journal_probe_uses_explicit_journalctl_path(self):
        code = fragment('if [ -e /run/nac-full/with-nav-start ]; then\n    for pat in NavKitApp',
                        '# Display-stack provenance')
        self.assertIn('[ -x /usr/bin/journalctl ]', code)
        self.assertIn('/usr/bin/journalctl -u nac-nav-map.service -u navkit.service', code)
        self.assertIn('NAC_FULLOS_NAVKIT_JOURNAL_BEGIN', code)
        self.assertIn('NAC_FULLOS_GENKIT_JOURNAL_BEGIN', code)
        self.assertIn('NAC_FULLOS_NAVAPP_JOURNAL_BEGIN', code)
        self.assertIn('/usr/bin/journalctl -u navapp.service --no-pager -n 80', code)
        self.assertIn('NAC_FULLOS_NAVAPP_JOURNAL_END', code)
        self.assertNotIn('command -v journalctl', code)


if __name__ == '__main__':
    unittest.main()
