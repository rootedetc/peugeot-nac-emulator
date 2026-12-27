#!/usr/bin/env python3
"""Offline tests for tools/vcar_console_witness.py (no QEMU, no firmware).

The fixtures are console text only. The last one replays the marker sequence the
2026-12-18 slot-2 lane actually printed, which is the case that used to be
recorded as prose ("reached its timeout without a completed report") instead of
a classified verdict.
"""
import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import vcar_console_witness as witness  # noqa: E402

AUDIT = ROOT / 'emulator-rt/guest/stock-overlay/scripts/vcar-audit.sh'


def sample(uptime, mnt_wt='ext4 rw', rc=0, units_rc=0, failed=0):
    return (
        'VCAR_BEGIN epoch=1795513261 uptime=%s\n'
        'VCAR_MOUNT /Data/mnt-wt %s\n'
        'VCAR_MOUNT /media/nav/map absent\n'
        'VCAR_DEVICE /dev/vuc_can present\n'
        'VCAR_DEVICE /dev/fb0 present\n'
        'VCAR_UNITS rc=%d failed=%d\n'
        'VCAR_END rc=%d\n' % (uptime, mnt_wt, units_rc, failed, rc))


def complete_run(samples=witness.AUDIT_SAMPLES, seeded=witness.APPS,
                 hmi=1468, report=True):
    parts = ['NAC_STOCK_VCAR overlay=/tmp/nac-native.x/vcar.cpio.gz\n']
    parts += [sample(55.0 + 30 * i) for i in range(samples)]
    if samples == witness.AUDIT_SAMPLES:
        parts.append('VCAR_AUDIT_DONE samples=%d\n' % samples)
    for app in seeded:
        parts.append('VCAR_SEED app=%s\n' % app)
        parts.append('NAC_PCL_SEED_DONE app=%s ok=3 fail=0\n' % app)
    parts.append('NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=121 tenths=205 '
                 'source=NAC_MOCK_EXT_TEMP_RAW\n')
    if hmi is not None:
        parts.append('NAC_FULLOS_BROKER_HMI hmi=%d internal_service=1 wait=9s\n'
                     % hmi)
        parts.append('NAC_FULLOS_BROKER_DONE t=12s\n')
    if report:
        parts.append('NAC_FULLOS_REPORT_BEGIN pid=900 uptime=233.1\n')
        parts.append('NAC_FULLOS_FAILED_COUNT n=0\n')
        parts.append('NAC_FULLOS_REPORT_DONE\n')
    return ''.join(parts)


class VerdictTest(unittest.TestCase):
    def verdict(self, text):
        return witness.check(witness.Facts(text))

    def test_complete_run_passes(self):
        verdict, reasons, next_marker = self.verdict(complete_run())
        self.assertEqual(verdict, 'PASS')
        self.assertEqual(reasons, [])
        self.assertIsNone(next_marker)

    def test_a_stale_image_that_cannot_load_the_units_fails(self):
        text = ('NAC_STOCK_VCAR overlay=/tmp/x/vcar.cpio.gz\n'
                'Cannot add dependency job for unit vcar-audit.service, '
                'ignoring: Unit vcar-audit.service failed to load: No such file '
                'or directory.\n')
        verdict, reasons, next_marker = self.verdict(text)
        self.assertEqual(verdict, 'FAIL')
        self.assertEqual(next_marker, 'Unit vcar-audit.service failed to load')
        self.assertTrue(any('vcar-audit' in reason for reason in reasons))
        self.assertIn('missing from the booted archive: vcar-audit',
                      ' '.join(reasons))

    def test_an_audit_cut_off_by_the_timeout_is_not_done(self):
        # The observed lane: three samples, no terminal marker.
        text = complete_run(samples=3, seeded=(), hmi=None, report=False)
        facts = witness.Facts(text)
        self.assertEqual(facts.samples, 3)
        self.assertIsNone(facts.audit_done)
        verdict, _reasons, _next = self.verdict(text)
        self.assertEqual(verdict, 'INCONCLUSIVE')

    def test_a_completed_loop_with_the_wrong_count_is_also_not_done(self):
        text = complete_run(samples=3) + 'VCAR_AUDIT_DONE samples=3\n'
        verdict, reasons, next_marker = self.verdict(text)
        self.assertEqual(verdict, 'INCONCLUSIVE')
        self.assertEqual(next_marker, 'VCAR_AUDIT_DONE samples=4')
        self.assertTrue(any('short sample count' in reason for reason in reasons))

    def test_calibration_skipped_for_want_of_a_medium_is_inconclusive(self):
        text = complete_run(seeded=()) + 'VCAR_CALIBRATION_SKIPPED_no_snapshot_mount\n'
        verdict, reasons, next_marker = self.verdict(text)
        self.assertEqual(verdict, 'INCONCLUSIVE')
        self.assertTrue(next_marker.startswith('NAC_PCL_SEED_DONE '))
        self.assertTrue(any('persist medium' in reason for reason in reasons))

    def test_a_medium_that_never_arrives_names_the_bounded_wait(self):
        """The seed polls instead of skipping on one check; report the wait."""
        text = (complete_run(samples=0, seeded=(), hmi=None, report=False)
                + 'VCAR_MNT_WT_ABSENT path=/Data/mnt-wt mounts=/proc/mounts '
                  'waited=60s\n'
                  'VCAR_CALIBRATION_SKIPPED_no_snapshot_mount\n')
        verdict, reasons, _next = self.verdict(text)
        self.assertEqual(verdict, 'INCONCLUSIVE')
        self.assertTrue(any('after 60 s of polling' in reason
                            for reason in reasons))
        self.assertTrue(any('calibration-mount' in reason for reason in reasons))

    def test_a_medium_that_arrives_within_the_wait_calibrates(self):
        text = complete_run().replace(
            'NAC_MOCK_VEHICLE_EXT_TEMP',
            'VCAR_MNT_WT_READY path=/Data/mnt-wt source=/dev/persist waited=3s\n'
            'NAC_MOCK_VEHICLE_EXT_TEMP')
        facts = witness.Facts(text)
        self.assertTrue(facts.mnt_wt_ready)
        self.assertEqual(facts.mnt_wt_source, '/dev/persist')
        self.assertEqual(facts.mnt_wt_ready_wait, 3)
        self.assertEqual(self.verdict(text)[0], 'PASS')

    def test_the_audit_mount_samples_separate_absent_from_late(self):
        late = (complete_run(samples=0, seeded=(), hmi=None, report=False)
                + sample(55.0, mnt_wt='absent') + sample(86.0, mnt_wt='absent')
                + sample(146.0) + sample(176.0)
                + 'VCAR_CALIBRATION_SKIPPED_no_snapshot_mount\n')
        facts = witness.Facts(late)
        self.assertEqual(facts.mnt_wt_samples,
                         ['absent', 'absent', 'present', 'present'])
        verdict, reasons, _next = self.verdict(late)
        self.assertEqual(verdict, 'INCONCLUSIVE')
        self.assertTrue(any('absent in 2 of 4 samples' in reason
                            for reason in reasons))
        # The 2026-12-18 lane: every audit sample had the medium mounted, yet
        # the seed skipped. That is a calibration-time wait gap, not an absent
        # medium, and the reason has to say so.
        whole_boot = (complete_run(samples=0, seeded=(), hmi=None, report=False)
                      + ''.join(sample(55.0 + 30 * i) for i in range(4))
                      + 'VCAR_CALIBRATION_SKIPPED_no_snapshot_mount\n')
        facts = witness.Facts(whole_boot)
        self.assertEqual(facts.mnt_wt_samples, ['present'] * 4)
        _verdict, reasons, _next = self.verdict(whole_boot)
        self.assertTrue(any('present in all 4 samples' in reason
                            for reason in reasons))

    def test_an_unavailable_readback_probe_is_reported_without_failing(self):
        text = complete_run().replace(
            'NAC_MOCK_VEHICLE_EXT_TEMP',
            'VCAR_PCL_PROBE_UNAVAILABLE app=extra preload=/tmp/nac/absent.so\n'
            'NAC_MOCK_VEHICLE_EXT_TEMP')
        verdict, reasons, _next = self.verdict(text)
        self.assertEqual(verdict, 'PASS')
        self.assertTrue(any('readback probe was unavailable' in reason
                            for reason in reasons))

    def test_an_empty_seed_directory_names_the_directory(self):
        text = (complete_run(seeded=(), hmi=None, report=False)
                + 'VCAR_SEED_NONE dir=/run/nac-full/vcar\n')
        verdict, reasons, _next = self.verdict(text)
        self.assertEqual(verdict, 'INCONCLUSIVE')
        self.assertTrue(any('no namespaces staged from '
                            '/run/nac-full/vcar' in reason for reason in reasons))

    def test_a_report_without_the_broker_gate_names_the_blocker(self):
        # No HMI app in the lane -> broker.sh sits in its 240 s HMI wait, so
        # NAC_FULLOS_BROKER_DONE never prints and the report is blocked behind
        # it. The verdict must name that chain, not just "no report".
        text = complete_run(hmi=None, report=False)
        verdict, reasons, next_marker = self.verdict(text)
        self.assertEqual(verdict, 'INCONCLUSIVE')
        self.assertEqual(next_marker, 'NAC_FULLOS_BROKER_HMI hmi=<pid>')
        self.assertTrue(any('After=nac-broker.service' in reason
                            for reason in reasons))
        self.assertTrue(any('240 s' in reason for reason in reasons))

    def test_report_begin_without_report_done_is_not_a_report(self):
        text = complete_run().replace('NAC_FULLOS_REPORT_DONE\n', '')
        verdict, _reasons, next_marker = self.verdict(text)
        self.assertEqual(verdict, 'INCONCLUSIVE')
        self.assertIn('NAC_FULLOS_REPORT_DONE', next_marker)

    def test_seed_marker_alone_does_not_prove_calibration(self):
        text = '\n'.join(line for line in complete_run().splitlines()
                         if not line.startswith('NAC_PCL_SEED_DONE '))
        self.assertEqual(self.verdict(text)[0], 'INCONCLUSIVE')

    def test_positive_seed_requires_no_failed_writes(self):
        text = complete_run().replace('ok=3 fail=0', 'ok=2 fail=1', 1)
        self.assertEqual(self.verdict(text)[0], 'INCONCLUSIVE')

    def test_hmi_pid_has_to_own_the_internal_service(self):
        text = complete_run().replace('internal_service=1', 'internal_service=0')
        self.assertEqual(self.verdict(text)[0], 'INCONCLUSIVE')

    def test_completed_report_with_a_failed_unit_is_not_a_pass(self):
        text = complete_run().replace('FAILED_COUNT n=0', 'FAILED_COUNT n=1')
        self.assertEqual(self.verdict(text)[0], 'INCONCLUSIVE')

    def test_the_observed_slot2_fixed_lane_is_inconclusive_with_a_marker(self):
        """Replay of /tmp/opencode/vcar-slot2-fixed/console.log markers.

        Units present, sampled at uptime 55/86/146, calibration skipped for lack
        of /Data/mnt-wt, HMI app absent so the broker never printed
        NAC_FULLOS_BROKER_HMI/DONE, no report -- and the host timeout killed QEMU.
        """
        text = ('NAC_STOCK_VCAR overlay=/tmp/nac-native.xzqRWM3D/vcar.cpio.gz\n'
                'NAC_FULLOS_BROKER_GATE master=0 broker=0 hmi=0 attempt=1 traffic=0\n'
                + sample(55.0) + 'VCAR_CALIBRATION_SKIPPED_no_snapshot_mount\n'
                + sample(86.0) + sample(146.16)
                + 'NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=121 tenths=205 '
                  'source=NAC_MOCK_EXT_TEMP_RAW\n'
                  'NAC_FULLOS_BROKER_MASTER owner=1 wait=24s\n'
                  'NAC_FULLOS_HMIAFKW_PIDS master=2396 hmi=0\n'
                  'qemu-system-arm: terminating on signal 15 from pid 1 (timeout)\n')
        facts = witness.Facts(text)
        self.assertEqual(facts.samples, 3)
        self.assertTrue(facts.calibration_skipped)
        self.assertIsNone(facts.broker_hmi)
        self.assertFalse(facts.report_begin)
        verdict, reasons, next_marker = self.verdict(text)
        self.assertEqual(verdict, 'INCONCLUSIVE')
        self.assertEqual(next_marker, 'VCAR_AUDIT_DONE samples=4')
        self.assertIn('calibration', ' '.join(reasons))

    def test_an_empty_log_is_inconclusive_and_never_passes(self):
        verdict, reasons, _next = self.verdict('')
        self.assertEqual(verdict, 'INCONCLUSIVE')
        self.assertEqual(len(reasons), 6)  # every gate but the unit load

    def test_a_completed_sample_reports_its_own_status_not_systemctl_s(self):
        """`systemctl --failed` exits non-zero; that must not read as a failure.

        The recorded slot-2 log ended every sample with `rc=1`, the status of
        `systemctl --failed` early in boot. A sample that ran to completion now
        ends `rc=0` and the query gets its own line.
        """
        text = complete_run().replace('VCAR_UNITS rc=0 failed=0',
                                      'VCAR_UNITS rc=1 failed=2')
        facts = witness.Facts(text)
        self.assertEqual(facts.audit_end_rc, [0, 0, 0, 0])
        verdict, reasons, _next = self.verdict(text)
        self.assertEqual(verdict, 'PASS')
        self.assertEqual(reasons, [])

    def test_a_legacy_sample_status_is_reported_but_is_not_a_verdict(self):
        text = complete_run().replace('VCAR_END rc=0', 'VCAR_END rc=1')
        verdict, reasons, _next = self.verdict(text)
        self.assertEqual(verdict, 'PASS')
        self.assertTrue(any(reason.startswith('audit-status:')
                            for reason in reasons))

    def test_a_failed_write_names_the_namespace_and_step(self):
        text = complete_run(seeded=witness.APPS[:-1])
        text += ('VCAR_SEED_FAIL app=%s step=copy path=/Data/mnt-wt/%s/'
                 'resource-table-cfg.itz\n' % (witness.APPS[-1],
                                               witness.APPS[-1]))
        verdict, reasons, _next = self.verdict(text)
        self.assertEqual(verdict, 'INCONCLUSIVE')
        self.assertTrue(any('calibration-write:' in reason and
                            'step=copy' in reason for reason in reasons))

    def test_a_shortened_mount_wait_is_named_as_a_lane_parameter(self):
        text = complete_run(seeded=())
        text += ('VCAR_MNT_WT_ABSENT path=/Data/mnt-wt mounts=/proc/mounts '
                 'waited=5s\nVCAR_CALIBRATION_SKIPPED_no_snapshot_mount\n')
        verdict, reasons, _next = self.verdict(text)
        self.assertEqual(verdict, 'INCONCLUSIVE')
        self.assertTrue(any('after 5 s of polling' in reason
                            for reason in reasons))


class AuditScriptContractTest(unittest.TestCase):
    """The terminal marker the witness requires must be what the guest prints."""

    def test_the_audit_loop_prints_a_terminal_marker(self):
        text = AUDIT.read_text()
        self.assertIn('echo "VCAR_AUDIT_DONE samples=$samples"', text)
        self.assertIn('samples=$((samples + 1))', text)
        self.assertLess(text.index('samples=0'), text.index('for offset in'))
        # The marker is the script's last command: the loop really ended.
        self.assertTrue(text.rstrip().endswith(
            'echo "VCAR_AUDIT_DONE samples=$samples"'))

    def test_samples_are_offsets_not_cumulative_sleeps(self):
        """Regression: 10+30+60+90 s of sleep pushed sample 4 past the timeout.

        The 2026-12-18 slot-2 lane sampled at uptime 55/86/146 and was killed
        during the fourth sample because the old loop slept 190 s in total.
        """
        self.assertEqual(witness.AUDIT_OFFSETS, (10, 30, 60, 90))
        self.assertEqual(witness.AUDIT_SAMPLES, len(witness.AUDIT_OFFSETS))
        text = AUDIT.read_text()
        self.assertIn('for offset in 10 30 60 90; do', text)
        self.assertIn('wait_until "$offset"', text)
        code = '\n'.join(line for line in text.splitlines()
                         if not line.lstrip().startswith('#'))
        self.assertNotIn('sleep "$delay"', code)
        self.assertNotIn('for delay in', code)
        # The unit query is the one unbounded call in the sample body: a D-Bus
        # stall there would hold the loop exactly like the old cumulative sleeps.
        self.assertIn('timeout "${VCAR_AUDIT_UNIT_TIMEOUT_S:-20}"', code)

    def test_a_completed_sample_status_is_not_the_units_query_status(self):
        code = '\n'.join(line for line in AUDIT.read_text().splitlines()
                         if not line.lstrip().startswith('#'))
        self.assertIn('VCAR_UNITS rc=$units_rc failed=', code)
        self.assertIn('echo "VCAR_END rc=0"', code)
        # `systemctl --failed` exiting 1 must not become the sample's rc anymore.
        self.assertNotIn('echo "VCAR_END rc=$?"', code)


class UnitOrderingContractTest(unittest.TestCase):
    """The vcar archive must carry what makes /Data/mnt-wt ready in time."""

    OVERLAY = ROOT / 'emulator-rt/guest/stock-overlay'

    def setUp(self):
        import sys
        sys.path.insert(0, str(ROOT / 'tools'))
        import native_virtual_car_probe as probe
        self.raw = probe.overlay()

    def unit(self, name):
        return (self.OVERLAY / 'run/systemd/system' / name).read_text()

    def test_the_audit_and_the_seed_run_after_the_persist_unit(self):
        for name in ('vcar-audit.service', 'vcar-calibration.service'):
            with self.subTest(unit=name):
                after = [line for line in self.unit(name).splitlines()
                         if line.startswith('After=')]
                self.assertEqual(len(after), 1)
                self.assertIn('nac-vuc-persist.service', after[0].split())

    def test_the_seed_unit_bounds_its_wait_and_its_runtime(self):
        text = self.unit('vcar-calibration.service')
        self.assertIn('Environment=NAC_VCAR_MNT_WAIT_S=', text)
        # The bounded wait (60 s) plus the copies and probes must finish inside
        # the unit budget, or systemd kills it mid-namespace.
        wait = int(text.split('NAC_VCAR_MNT_WAIT_S=', 1)[1].split()[0])
        budget = int(text.split('TimeoutStartSec=', 1)[1].split()[0].rstrip('s'))
        self.assertLess(wait, budget)

    def test_the_vcar_archive_packs_the_units_and_the_fixed_scripts(self):
        members = {
            'vcar-audit.service':
                b'nac-full/run/systemd/system/vcar-audit.service',
            'vcar-calibration.service':
                b'nac-full/run/systemd/system/vcar-calibration.service',
            'vcar-audit.sh': b'nac-full/scripts/vcar-audit.sh',
            'vcar-seed.sh': b'nac-full/scripts/vcar-seed.sh',
        }
        for name, member in members.items():
            with self.subTest(member=name):
                self.assertIn(member, self.raw)
        # The packed script is the one this test reads, not a stale copy.
        self.assertIn(AUDIT.read_bytes()[:200], self.raw)
        self.assertIn((self.OVERLAY / 'scripts/vcar-seed.sh').read_bytes()[:200],
                      self.raw)



class CommandLineTest(unittest.TestCase):
    def run_main(self, *argv):
        out = io.StringIO()
        with redirect_stdout(out):
            status = witness.main(list(argv))
        return status, out.getvalue()

    def test_exit_codes_follow_the_verdict(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'console.log'
            path.write_text(complete_run())
            self.assertEqual(self.run_main(str(path))[0], 0)
            path.write_text(complete_run()[:0])
            self.assertEqual(self.run_main(str(path))[0], 2)
            path.write_text('Unit vcar-audit.service failed to load\n')
            self.assertEqual(self.run_main(str(path))[0], 1)
            self.assertEqual(self.run_main(str(Path(tmp) / 'absent.log'))[0], 3)

    def test_json_mode_carries_the_next_marker(self):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'console.log'
            path.write_text(complete_run(samples=3, hmi=None, report=False))
            status, out = self.run_main(str(path), '--json')
        self.assertEqual(status, 2)
        payload = json.loads(out)
        self.assertEqual(payload['verdict'], 'INCONCLUSIVE')
        self.assertEqual(payload['next_marker'], 'VCAR_AUDIT_DONE samples=4')
        self.assertEqual(payload['facts']['audit_samples'], 3)


if __name__ == '__main__':
    unittest.main()
