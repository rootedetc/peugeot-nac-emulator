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

from tools import stock_full_boot as sfb
from tools import stock_unit_order as suo

ROOT = Path(__file__).resolve().parents[1]
OVERLAY = ROOT / 'emulator-rt/guest/stock-overlay'
ORDER = OVERLAY / 'scripts/startup-order.list'
REPORT = OVERLAY / 'report.sh'
EVIDENCE = ROOT / 'evidence'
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


if __name__ == '__main__':
    unittest.main()
