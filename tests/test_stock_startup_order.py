#!/usr/bin/env python3
"""Offline checks for the STOCK-systemd startup ordering contract and diagnostics.

No QEMU, no build, no firmware tree: the tests read the overlay units/drop-ins,
the shared startup-order.list, the guest report script, and the units.tsv /
console.txt snapshots already recorded under evidence/. The evidence cases are
deliberately real runs: p0-stock-mac7 (PASS, 0 failed units), w6-stock-grab6
(HMI app failed while the master was up) and carplay-stock-3 (master/HMI stack
failed).
"""
from pathlib import Path
import subprocess
import unittest
from unittest import mock

from tools import firmware_assets
from tools import stock_full_boot as sfb
from tools import stock_unit_order as suo

ROOT = Path(__file__).resolve().parents[1]
OVERLAY = ROOT / 'emulator-rt/guest/stock-overlay'
ORDER = OVERLAY / 'scripts/startup-order.list'
REPORT = OVERLAY / 'report.sh'
EVIDENCE = firmware_assets.require('evidence')
WATCHED_UNITS = (
    'multi-user.target nac-prepare.service nac-xvfb.service dbus.service '
    'node-state-manager.service node-startup-controller.service '
    'ovip-sys-hmi-start-luc.service '
    'ovip-core-ssw-application-framework.service '
    'ovip-core-ssw-display-config.service '
    'ovip-core-ssw-display-manager.service '
    'ovip-sys-hmi-uifwksurfacemanager.service '
    'ovip-sys-hmi-uifwkmasterprocess.service '
    'ovip-sys-hmi-uifwkappprocess.service '
    'ovip-sys-hmi-systemapp.service ovip-core-ssw-carinfo.service '
    'date-and-time.service dlt.service nac-hmi-assets.service nac-broker.service'
).split()


def read_edges():
    return sfb.read_startup_order(ORDER)


class ContractFileTest(unittest.TestCase):
    def test_contract_parses_and_is_unique(self):
        edges = read_edges()
        self.assertGreaterEqual(len(edges), 30)
        self.assertEqual(len(edges), len(set((a, b) for a, b, _, _ in edges)))
        for earlier, later, lane, reason in edges:
            self.assertTrue(earlier.endswith(('.service', '.target')), earlier)
            self.assertTrue(later.endswith(('.service', '.target')), later)
            self.assertNotEqual(earlier, later)
            self.assertIn(lane, ('both', 'display'), (earlier, later))
            self.assertTrue(reason, (earlier, later))

    def test_every_declared_edge_is_expressed_by_the_overlay(self):
        missing = sfb.startup_order_missing()
        self.assertEqual(missing, [], missing)

    def test_contract_names_are_real_units(self):
        known = suo.known_unit_names()
        for earlier, later, _, _ in read_edges():
            self.assertIn(earlier, known)
            self.assertIn(later, known)

    def test_contract_is_acyclic_and_consistent(self):
        errors, _ = suo.contract_errors()
        self.assertEqual(errors, [], '\n'.join(errors))

    def test_shipped_phase_edges_are_present(self):
        edges = {(a, b) for a, b, _, _ in read_edges()}
        for edge in (
            # mandatory phase: dbus + NSM/NSC before the focussed HMI stack
            ('dbus.service', 'node-state-manager.service'),
            ('dbus.service', 'node-startup-controller.service'),
            ('node-state-manager.service', 'ovip-core-ssw-application-framework.service'),
            ('node-startup-controller.service', 'ovip-core-ssw-application-framework.service'),
            ('node-state-manager.service', 'ovip-sys-hmi-start-luc.service'),
            ('node-startup-controller.service', 'ovip-sys-hmi-start-luc.service'),
            ('node-state-manager.service', 'ovip-sys-hmi-uifwkmasterprocess.service'),
            ('node-startup-controller.service', 'ovip-sys-hmi-uifwkmasterprocess.service'),
            # data providers must exist before their first stock consumer
            ('nac-mock-vehicle.service', 'ovip-core-ssw-carinfo.service'),
            ('nac-mock-vehicle.service', 'date-and-time.service'),
            ('nac-mock-vehicle.service', 'ovip-sys-hmi-uifwkmasterprocess.service'),
            ('ovip-core-ssw-application-framework.service',
             'ovip-sys-hmi-uifwkmasterprocess.service'),
            ('ovip-sys-hmi-uifwkmasterprocess.service',
             'ovip-sys-hmi-uifwkappprocess.service'),
            ('ovip-core-ssw-carinfo.service', 'ovip-sys-hmi-uifwkappprocess.service'),
            ('nac-net.service', 'ovip-sys-hmi-uifwkappprocess.service'),
            ('nac-hmi-assets.service', 'ovip-sys-hmi-uifwkappprocess.service'),
            ('nac-xvfb.service', 'ovip-sys-hmi-uifwkappprocess.service'),
            # report must sample after the broker it describes
            ('ovip-sys-hmi-uifwkmasterprocess.service', 'nac-broker.service'),
            ('nac-broker.service', 'nac-report.service'),
        ):
            self.assertIn(edge, edges)

    def test_missing_edge_is_detected(self):
        with mock.patch.object(sfb, 'read_startup_order',
                               return_value=[('ghost.service', 'shadow.service',
                                              'both', 'test')]), \
             mock.patch.object(sfb, 'effective_unit_data', return_value={}):
            self.assertEqual(
                sfb.startup_order_missing(),
                [{'earlier': 'ghost.service', 'later': 'shadow.service',
                  'lane': 'both', 'reason': 'test'}])


class OverlayEdgesTest(unittest.TestCase):
    def test_dropins_carry_the_lifecycle_phase(self):
        for name in ('ovip-core-ssw-application-framework.service',
                     'ovip-sys-hmi-start-luc.service',
                     'ovip-sys-hmi-uifwkmasterprocess.service',
                     'ovip-core-ssw-carinfo.service',
                     'date-and-time.service'):
            conf = (OVERLAY / 'run/systemd/system' /
                    f'{name}.d/zz-nac-qemu.conf').read_text()
            self.assertIn('node-state-manager.service', conf, name)
            self.assertIn('node-startup-controller.service', conf, name)
            self.assertIn('After=', conf, name)
            # Ordering only: these units stay Wants=/independent, never Requires=.
            self.assertNotIn('Requires=node-', conf, name)

    def test_hmi_variants_wait_for_master_and_carinfo(self):
        for name in ('hmi-app-xvfb.conf', 'hmi-app-offscreen.conf'):
            text = (OVERLAY / 'variants' / name).read_text()
            self.assertIn('ovip-sys-hmi-uifwkmasterprocess.service', text, name)
            self.assertIn('ovip-core-ssw-carinfo.service', text, name)

    def test_display_variant_waits_for_display_inputs(self):
        text = (OVERLAY / 'variants' / 'hmi-app-xvfb.conf').read_text()
        for unit in ('nac-xvfb.service', 'nac-net.service', 'nac-hmi-assets.service'):
            self.assertIn(unit, text)

    def test_guest_report_reads_the_shared_contract(self):
        text = REPORT.read_text()
        self.assertIn('/run/nac-full/startup-order.list', text)
        self.assertIn('NAC_FULLOS_ORDER ', text)
        self.assertIn('NAC_FULLOS_ORDER_COUNT', text)
        self.assertIn('order_has_dep After', text)
        self.assertIn('order_has_dep Before', text)

    def test_guest_report_shell_parses(self):
        shells = [sh for sh in ('/bin/sh', '/bin/dash', '/bin/bash')
                  if Path(sh).exists()]
        self.assertTrue(shells)
        for shell in shells:
            run = subprocess.run([shell, '-n', str(REPORT)],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)

    def test_prepare_does_not_recreate_the_journald_socket_cycle(self):
        text = (OVERLAY / 'run/systemd/system/nac-prepare.service').read_text()
        before = set()
        for line in text.splitlines():
            if line.startswith('Before='):
                before.update(line.split('=', 1)[1].split())
        self.assertNotIn('systemd-journald.socket', before)
        # The service edge that protects the tmpfs /var must remain.
        self.assertIn('systemd-journald.service', before)

    def test_recorded_console_cycle_is_detected_offline(self):
        text = (EVIDENCE / 'w6-stock-grab6/console.txt').read_text(
            errors='replace')
        cycles = sfb.parse_ordering_cycles(text)
        self.assertEqual(len(cycles), 1)
        self.assertEqual(cycles[0]['unit'], 'nac-prepare.service')
        self.assertEqual(cycles[0]['deleted'], 'systemd-journald.socket')
        self.assertEqual(cycles[0]['path'],
                         ['nac-prepare.service', 'systemd-journald.socket',
                          'nac-prepare.service'])

    def test_cycle_parser_ignores_healthy_console_lines(self):
        self.assertEqual(sfb.parse_ordering_cycles('Started D-Bus.\n'), [])

    def test_contract_is_packed_into_the_runtime_script_dir(self):
        self.assertIn('startup-order.list', sfb.PACKED_SCRIPTS)
        self.assertTrue(ORDER.is_file())
        source = (ROOT / 'tools/stock_full_boot.py').read_text()
        self.assertIn("'nac-full/scripts/startup-order.list'", source)


class HostParserTest(unittest.TestCase):
    def test_order_markers_become_rows_and_missing_edges(self):
        markers = {'by_key': {'NAC_FULLOS_ORDER': [
            'earlier=dbus.service later=nac-prepare.service present=0',
            'earlier=nac-broker.service later=nac-report.service present=1',
            'earlier=nac-xvfb.service later=app.service present=na',
        ]}}
        rows = sfb.order_rows(markers)
        self.assertEqual(rows, [
            ('dbus.service', 'nac-prepare.service', '0'),
            ('nac-broker.service', 'nac-report.service', '1'),
            ('nac-xvfb.service', 'app.service', 'na'),
        ])
        self.assertEqual(sfb.order_missing(rows),
                         [('dbus.service', 'nac-prepare.service', '0')])

    def test_static_check_mentions_order_contract(self):
        source = (ROOT / 'tools/stock_full_boot.py').read_text()
        self.assertIn('startup_order_missing()', source)
        self.assertIn('startup order:', source)


class EvidenceSnapshotTest(unittest.TestCase):
    """Pin the real units.tsv snapshots that ground the ordering contract."""

    def test_p0_stock_mac7_is_the_zero_failure_reference(self):
        rows = suo.parse_units_tsv(
            EVIDENCE / 'p0-stock-mac7/units.tsv')
        self.assertEqual(len(rows), 19)
        self.assertEqual(suo.failed_units(rows), [])
        state = suo.unit_state_map(rows)
        for unit in ('node-state-manager.service',
                     'node-startup-controller.service',
                     'ovip-core-ssw-application-framework.service',
                     'ovip-sys-hmi-uifwkmasterprocess.service',
                     'ovip-sys-hmi-uifwkappprocess.service'):
            self.assertEqual(state[unit][0], 'active', unit)

    def test_w6_grab6_shows_hmi_app_failed_while_master_is_up(self):
        rows = suo.parse_units_tsv(EVIDENCE / 'w6-stock-grab6/units.tsv')
        self.assertEqual(suo.failed_units(rows),
                         ['ovip-sys-hmi-uifwkappprocess.service'])
        state = suo.unit_state_map(rows)
        self.assertEqual(state['ovip-sys-hmi-uifwkmasterprocess.service'],
                         ('active', 'running'))
        # The snapshot is descriptive: NSM/NSC are healthy, the app is not.
        diagnosis = suo.diagnose_units(rows, read_edges())
        categories = {(item['earlier'], item['later']): item['category']
                      for item in diagnosis}
        self.assertEqual(
            categories[('ovip-sys-hmi-uifwkmasterprocess.service',
                        'ovip-sys-hmi-uifwkappprocess.service')],
            'later_failed')

    def test_carplay_stock_3_shows_the_master_stack_failure(self):
        rows = suo.parse_units_tsv(EVIDENCE / 'carplay-stock-3/units.tsv')
        self.assertEqual(
            sorted(suo.failed_units(rows)),
            ['nac-broker.service',
             'ovip-core-ssw-application-framework.service',
             'ovip-sys-hmi-uifwkappprocess.service',
             'ovip-sys-hmi-uifwkmasterprocess.service'])
        diagnosis = suo.diagnose_units(rows, read_edges())
        categories = {(item['earlier'], item['later']): item['category']
                      for item in diagnosis}
        # Both endpoints failed; the category names the earlier one first so
        # the report does not imply the master failed because of the dependent.
        self.assertEqual(
            categories[('ovip-core-ssw-application-framework.service',
                        'ovip-sys-hmi-uifwkmasterprocess.service')],
            'earlier_failed')

    def test_empty_snapshot_is_a_no_report_not_all_absent(self):
        path = EVIDENCE / 'w6-stock-cloud-20261126/units.tsv'
        self.assertEqual(suo.parse_units_tsv(path), [])
        diagnosis = suo.diagnose_units([], read_edges())
        self.assertEqual({item['category'] for item in diagnosis}, {'no_report'})

    def test_every_recorded_snapshot_parses(self):
        snapshots = 0
        for _, path in suo.iter_run_snapshots(EVIDENCE):
            suo.parse_units_tsv(path)
            snapshots += 1
        self.assertGreaterEqual(snapshots, 100)

    def test_watched_contract_units_appear_in_recorded_snapshots(self):
        seen = set()
        for _, path in suo.iter_run_snapshots(EVIDENCE):
            seen.update(unit for unit, _, _ in suo.parse_units_tsv(path))
        for unit in WATCHED_UNITS:
            self.assertIn(unit, seen, unit)

    def test_inventory_file_is_not_treated_as_a_run_snapshot(self):
        with self.assertRaises(ValueError):
            suo.parse_units_tsv(EVIDENCE / 'm5-static/m5-units.tsv')

    def test_scan_is_deterministic_and_counts_real_runs(self):
        first = suo.scan_evidence(EVIDENCE)
        second = suo.scan_evidence(EVIDENCE)
        self.assertEqual(first, second)
        self.assertGreaterEqual(first['snapshots'], 100)
        self.assertGreaterEqual(first['empty'], 8)
        self.assertEqual(first['invalid'], [])
        self.assertGreater(first['edge_categories'].get('both_active', 0), 0)
        self.assertGreaterEqual(first['ordering_cycles'], 1)
        self.assertGreaterEqual(first['runs_with_ordering_cycles'], 1)
        self.assertEqual(first['ordering_cycle_deleted_jobs'],
                         {'systemd-journald.socket': first['ordering_cycles']})


class ConsoleOrderTest(unittest.TestCase):
    def test_p0_console_shows_luc_starting_before_nsm(self):
        text = (EVIDENCE / 'p0-stock-mac7/console.txt').read_text(
            errors='replace')
        events = suo.parse_console_starts(text)
        by_unit = {event['unit']: event for event in events}
        self.assertIn('node-state-manager.service', by_unit)
        self.assertIn('ovip-sys-hmi-start-luc.service', by_unit)
        # Evidence line: "Started LUC HMI." precedes "Starting
        # NodeStateManager (NSM)" in the un-ordered lane.
        self.assertGreater(by_unit['node-state-manager.service']['line'],
                           by_unit['ovip-sys-hmi-start-luc.service']['line'])
        compared = {item['earlier'] + '->' + item['later']: item
                    for item in suo.console_order(events, read_edges())}
        inverted = compared['node-state-manager.service->'
                            'ovip-sys-hmi-start-luc.service']
        self.assertEqual(inverted['status'], 'inverted')
        self.assertEqual(inverted['earlier_line'], 516)
        self.assertEqual(inverted['later_line'], 512)

    def test_started_lines_are_not_treated_as_start_events(self):
        descriptions = {'D-Bus System Message Bus': ['dbus.service']}
        text = ('[  OK  ] Started D-Bus System Message Bus.\n'
                '         Starting D-Bus System Message Bus...\n')
        events = suo.parse_console_starts(text, descriptions)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]['unit'], 'dbus.service')

    def test_ambiguous_description_is_not_guessed(self):
        descriptions = {'Shared': ['a.service', 'b.service']}
        events = suo.parse_console_starts('Starting Shared...\n',
                                          descriptions)
        self.assertEqual(len(events), 1)
        self.assertIsNone(events[0]['unit'])

    def test_console_order_can_be_computed_without_qemu(self):
        text = (EVIDENCE / 'p0-stock-mac7/console.txt').read_text(
            errors='replace')
        events = suo.parse_console_starts(text)
        compared = suo.console_order(events, read_edges())
        statuses = {item['status'] for item in compared}
        self.assertIn('ordered', statuses)
        self.assertIn('inverted', statuses)
        self.assertIn('unobserved', statuses)


class ReportProbeTest(unittest.TestCase):
    """Exercise report.sh's new probe with recording systemctl stubs."""

    def test_probe_marks_na_offscreen_and_detects_a_missing_edge(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            bindir = base / 'bin'
            bindir.mkdir()
            runtime = base / 'run'
            runtime.mkdir()
            (runtime / 'startup-order.list').write_text(
                'nac-prepare.service dbus.service both present\n'
                'ghost.service shadow.service both absent\n'
                'nac-xvfb.service app.service display other-lane\n')
            log = base / 'systemctl.log'
            stub = bindir / 'systemctl'
            stub.write_text(
                '#!/bin/sh\n'
                'printf "%s\\n" "$*" >>"$STUB_LOG"\n'
                'case "$3 $4" in\n'
                '  "After dbus.service") echo "After=nac-prepare.service";;\n'
                '  *) echo "";;\n'
                'esac\n')
            stub.chmod(0o755)
            # Run only the probe fragment, not the full report, so the test
            # does not need the stock guest binaries.
            text = REPORT.read_text()
            start = text.index('order_file=/run/nac-full/startup-order.list')
            end = text.index('# Effective HMI app unit settings')
            fragment = text[start:end]
            fragment = fragment.replace('/run/nac-full/startup-order.list',
                                        str(runtime / 'startup-order.list'))
            script = base / 'probe.sh'
            script.write_text('#!/bin/sh\nset -u\n' + fragment)
            script.chmod(0o755)
            env = {'PATH': f'{bindir}:/bin:/usr/bin', 'STUB_LOG': str(log),
                   'HOME': str(base)}
            run = subprocess.run(['/bin/sh', str(script)], capture_output=True,
                                 text=True, env=env)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn('NAC_FULLOS_ORDER earlier=nac-prepare.service '
                          'later=dbus.service present=1 lane=both',
                          run.stdout)
            self.assertIn('NAC_FULLOS_ORDER earlier=ghost.service '
                          'later=shadow.service present=0 lane=both',
                          run.stdout)
            self.assertIn('NAC_FULLOS_ORDER earlier=nac-xvfb.service '
                          'later=app.service present=na lane=display',
                          run.stdout)
            self.assertIn('NAC_FULLOS_ORDER_COUNT edges=2 missing=1',
                          run.stdout)


class ReportProcLookupTest(unittest.TestCase):
    """report.sh's NAC_FULLOS_PROC lookup is builtins-only.

    The 2026-12-16 stock console reached the PROC block (rows through
    SurfaceManager, ~line 2077) and ended before the compositor rows. proc_pid()
    used to fork `echo | cut` for the 15-byte prefix plus one `cat` per /proc
    entry, for each of the 14 patterns, so the fork cost is a latency suspect
    (not a proven cause). The block is run here against a /proc-shaped fixture:
    a known match, a name that is not running, the 15-byte comm truncation,
    first-match order, and entries that vanish between the glob and the open
    (dangling symlink, comm that is a directory). Nothing here needs QEMU.
    """

    START = 'proc_pid() {'
    END = '# Display-stack provenance'
    # pid -> comm, exactly as /proc/<pid>/comm holds it (15 bytes max). 0200 and
    # 0250 share a comm so the first entry in glob order must win.
    COMMS = {
        '0100': 'SurfaceManager',
        '0200': 'HMIInternalAppl',
        '0250': 'HMIInternalAppl',
        '0300': 'date-and-time',
        '0400': 'CarInfo',
        '0500': 'ApplicationFwkC',
        '0600': 'winston',
        '0700': 'dbus-daemon',
    }

    def _fixture(self, base):
        proc = base / 'proc'
        proc.mkdir()
        for pid, comm in self.COMMS.items():
            (proc / pid).mkdir()
            (proc / pid / 'comm').write_text(comm + '\n')
        # The two hostile entries sit before every match in glob order, so a
        # lookup that stops or aborts on them loses the whole table.
        (proc / '0010').symlink_to('/nonexistent')       # vanished pid dir
        (proc / '0020').mkdir()
        (proc / '0020' / 'comm').mkdir()                 # comm open/read error
        for n in range(20):                              # unrelated live procs
            (proc / f'{2000 + n}').mkdir()
            (proc / f'{2000 + n}' / 'comm').write_text('kthreadd\n')
        return proc

    def _block(self, proc):
        """The real proc_pid() + PROC row loop, pointed at `proc`."""
        text = REPORT.read_text()
        first = text.index(self.START)
        last = text.index(self.END, first)
        return text[first:last].replace('/proc', str(proc))

    @staticmethod
    def _fields(row):
        out = {}
        for part in row.split(' ')[1:]:
            key, _, value = part.partition('=')
            out[key] = value
        return out

    def _run(self, base, script, path):
        run = base / 'block.sh'
        run.write_text('#!/bin/sh\nset -u\n' + script)
        env = {'PATH': path, 'HOME': str(base), 'LANG': 'C', 'LC_ALL': 'C',
               'STUB_LOG': str(base / 'cat.log')}
        return subprocess.run(['/bin/sh', str(run)], capture_output=True,
                              text=True, env=env, timeout=60)

    def _rows(self, out):
        lines = [line for line in out.splitlines()
                 if line.startswith('NAC_FULLOS_PROC ')]
        return {self._fields(line)['pattern']: self._fields(line)
                for line in lines}, lines

    def test_match_missing_truncation_and_first_match_order(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            proc = self._fixture(base)
            stub = base / 'bin'                 # records every cat invocation
            stub.mkdir()
            cat = stub / 'cat'
            cat.write_text('#!/bin/sh\nprintf "%s\\n" "$*" >>"$STUB_LOG"\n'
                           'exec /bin/cat "$@"\n')
            cat.chmod(0o755)
            run = self._run(base, self._block(proc), f'{stub}:/usr/bin:/bin')
            self.assertEqual(run.returncode, 0, run.stderr)
            # The vanished/short-circuited entries must not add console noise.
            self.assertEqual(run.stderr, '')
            by_pattern, lines = self._rows(run.stdout)
            self.assertEqual(len(lines), 14)     # every pattern keeps its row
            for line in lines:
                self.assertRegex(
                    line, r'^NAC_FULLOS_PROC pattern=\S+ pid=\d+ comm=\S+$')
            self.assertEqual(by_pattern['SurfaceManager']['pid'], '0100')
            self.assertEqual(by_pattern['SurfaceManager']['comm'],
                             'SurfaceManager')
            # Not running: the historical pid=0 comm=- row.
            self.assertEqual(by_pattern['wayland-viv-compositor']['pid'], '0')
            self.assertEqual(by_pattern['wayland-viv-compositor']['comm'], '-')
            # 15-byte prefix match, and first match in glob order (0200 wins).
            self.assertEqual(by_pattern['HMIInternalApplication']['pid'],
                             '0200')
            self.assertEqual(by_pattern['HMIInternalApplication']['comm'],
                             'HMIInternalAppl')
            # One cat per matched pattern for the row's comm field, and none
            # per /proc entry: the per-PID sweep itself forked no cat.
            log = (base / 'cat.log').read_text().splitlines()
            matched = {f['pid'] for f in by_pattern.values() if f['pid'] != '0'}
            self.assertEqual(len(matched), 7)
            self.assertEqual(len(log), len(matched),
                             f'{len(log)} cat calls: {log[:3]}')
            self.assertEqual({Path(path).parent.name for path in log}, matched)

    def test_lookup_finds_pids_with_no_external_command_at_all(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            proc = self._fixture(base)
            empty = base / 'empty'
            empty.mkdir()
            run = self._run(base, self._block(proc), str(empty))
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(run.stderr, '')
            by_pattern, lines = self._rows(run.stdout)
            self.assertEqual(len(lines), 14)
            # Same pids as the run with a working PATH: the lookup itself used
            # only shell builtins (read/case expansions), not cat/cut/echo.
            self.assertEqual(by_pattern['SurfaceManager']['pid'], '0100')
            self.assertEqual(by_pattern['HMIInternalApplication']['pid'],
                             '0200')
            self.assertEqual(by_pattern['dbus-daemon']['pid'], '0700')
            self.assertEqual(by_pattern['winston']['pid'], '0600')
            # Only the row's display field degrades to its existing `?`
            # fallback, which is the proof no external cat ran here.
            self.assertEqual(by_pattern['SurfaceManager']['comm'], '?')

    def test_per_pid_cat_and_prefix_pipeline_are_gone(self):
        block = self._block(Path('/proc'))
        self.assertIn('IFS= read -r comm 2>/dev/null <"$d/comm" || continue',
                      block)
        self.assertNotIn('comm=$(cat "$d/comm', block)
        self.assertNotIn('cut -c1-15', block)
        self.assertIn('if [ "${#want}" -gt 15 ]; then', block)


class ReportProcStateTest(unittest.TestCase):
    """report.sh's NAC_FULLOS_PROCSTATE block is builtins-only.

    It used to fork echo|cut for the prefix plus sed/cat/head/tr per /proc
    file for each of the 6 patterns, at the end of an already long report.
    Run the real proc_state() + call list against a /proc-shaped fixture with
    empty PATH to prove no external command is needed, and check that missing
    files still degrade to the historical `?` placeholders without stderr.
    """

    START = 'proc_state() {'
    END = 'proc_state date-and-time\n'

    def _block(self, proc):
        text = REPORT.read_text()
        first = text.index(self.START)
        last = text.index(self.END, first) + len(self.END)
        return text[first:last].replace('/proc', str(proc))

    @staticmethod
    def _fields(row):
        import re
        return dict(re.findall(r'(\w+)=([^=]*?)(?= \w+=|$)', row))

    def test_state_fields_and_builtins_only(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            proc = base / 'proc'
            proc.mkdir()
            # 0100: full data, 15-byte comm, tabs/spaces in State, 2-line
            # stack. 0200: same comm prefix must lose to first-match order.
            d = proc / '0100'
            d.mkdir()
            (d / 'comm').write_text('SurfaceManager\n')
            (d / 'status').write_text('Name:\tSurfaceManager\n'
                                      'State:\tS (sleeping)\n'
                                      'Pid:\t256\n')
            (d / 'wchan').write_text('futex_wait_queue_me\n')
            (d / 'syscall').write_text('202 0 1 2 3 4 5 6 0x7f 0x7fff\n'
                                       'second line ignored\n')
            (d / 'stack').write_text('[<0>] futex\n[<1>] do_futex\n'
                                     '[<2>] ignored\n')
            d = proc / '0200'
            d.mkdir()
            (d / 'comm').write_text('SurfaceManager\n')
            # 0500: HMIInternalApplication truncates to HMIInternalAppl.
            d = proc / '0500'
            d.mkdir()
            (d / 'comm').write_text('HMIInternalAppl\n')
            (d / 'status').write_text('State:   D (disk sleep)\n')
            # 0600: missing status/wchan/syscall/stack -> ? placeholders.
            d = proc / '0600'
            d.mkdir()
            (d / 'comm').write_text('DispMgrDaemon\n')
            (proc / '0010').symlink_to('/nonexistent')
            empty = base / 'empty'
            empty.mkdir()
            run = base / 'state.sh'
            run.write_text('#!/bin/sh\nset -u\n' + self._block(proc))
            env = {'PATH': str(empty), 'HOME': str(base), 'LANG': 'C',
                   'LC_ALL': 'C'}
            res = subprocess.run(['/bin/sh', str(run)], capture_output=True,
                                 text=True, env=env, timeout=60)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(res.stderr, '')
            rows = [self._fields(line) for line in res.stdout.splitlines()
                    if line.startswith('NAC_FULLOS_PROCSTATE ')]
            by = {row['pattern']: row for row in rows}
            self.assertEqual(len(rows), 6)
            self.assertEqual(by['SurfaceManager']['pid'], '0100')
            self.assertEqual(by['SurfaceManager']['state'], 'S (sleeping)')
            self.assertEqual(by['SurfaceManager']['wchan'], 'futex_wait_queue_me')
            self.assertEqual(by['SurfaceManager']['syscall'],
                             '202 0 1 2 3 4 5 6 0x7f 0x7fff')
            self.assertEqual(by['SurfaceManager']['stack'],
                             '[<0>] futex;[<1>] do_futex;')
            self.assertEqual(by['HMIInternalApplication']['pid'], '0500')
            self.assertEqual(by['HMIInternalApplication']['state'],
                             'D (disk sleep)')
            self.assertEqual(by['HMIInternalApplication']['wchan'], '?')
            self.assertEqual(by['HMIInternalApplication']['syscall'], '?')
            self.assertEqual(by['HMIInternalApplication']['stack'], '?')
            self.assertEqual(by['DispMgrDaemon']['pid'], '0600')
            self.assertEqual(by['DispMgrDaemon']['state'], '?')
            self.assertEqual(by['DispMgrDaemon']['wchan'], '?')
            self.assertEqual(by['DispMgrDaemon']['syscall'], '?')
            self.assertEqual(by['DispMgrDaemon']['stack'], '?')
            self.assertEqual(by['CarInfo']['pid'], '0')


if __name__ == '__main__':
    unittest.main()
