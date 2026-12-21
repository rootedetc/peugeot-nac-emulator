#!/usr/bin/env python3
"""Classify a `--vcar` console log offline into PASS / FAIL / INCONCLUSIVE.

The 2026-12-18 slot-2 lane was recorded by eye as "reached its timeout without a
completed report", which is not a verdict: the same log simultaneously proves
that the audit units loaded and sampled, that calibration never ran, and that
the boot report was *blocked* rather than late. This tool derives that split
from the console text alone -- it starts no QEMU, touches no firmware and reads
only the marker lines the guest already prints:

  NAC_STOCK_VCAR overlay=...                 the vcar archive was appended
  Unit vcar-*.service failed to load ...     staging is incomplete
  VCAR_BEGIN / VCAR_END                      one audit sample
  VCAR_UNITS rc=... failed=N                 the sample's `systemctl --failed`
  VCAR_AUDIT_DONE samples=N                  the audit loop ran to its end
  VCAR_MNT_WT_READY|ABSENT path=... waited=  the seed's bounded mount wait
  VCAR_SEED app=... | VCAR_CALIBRATION_SKIPPED_no_snapshot_mount
  VCAR_SEED_FAIL app=... step=... path=...   a write to the medium failed
  NAC_PCL_SEED_DONE app=... ok=... fail=0    positive writes, not just staging
  NAC_MOCK_VEHICLE_EXT_TEMP id=405 ...       the published telemetry value
  NAC_FULLOS_BROKER_HMI hmi=<pid> ...        the broker's HMI gate
  NAC_FULLOS_REPORT_BEGIN/-DONE              the machine-checkable report

Two markers exist because the earlier lane could not tell its own gaps apart:

* The audit samples at fixed offsets 10/30/60/90 s from its start (90 s total).
  The old loop slept 10+30+60+90 s = 190 s and the fourth sample fell past the
  operator timeout, so "three samples, no terminal marker" was a schedule bug.
* The seed script polls the mount table for a bounded time and prints
  `VCAR_MNT_WT_READY`/`VCAR_MNT_WT_ABSENT ... waited=Ns`, so a skip after a
  shortened wait reads as a lane parameter, not as an absent persist medium.

Why the report can be missing: `nac-report.service` is ordered
`After=nac-broker.service`, and `broker.sh` waits up to
NAC_FULLOS_BROKER_HMI_SECS (240 s) for HMIInternalApplication to own
`com.ovip.uifwk.internalApplicationService`. A lane that never starts the HMI
app (hmi=0) therefore holds the report hostage for four minutes, and the 240 s
`nac-report.timer` fallback does not help because the unit's start job is
already queued behind the broker. Require broker HMI ownership and a completed
report with no failed units. A PASS is a console-readiness result only; it
cannot prove a displayed temperature or unchanged rootfs bytes.

Usage:
    python3 tools/vcar_console_witness.py CONSOLE_LOG [--json]

Exit status: 0 PASS, 1 FAIL, 2 INCONCLUSIVE, 3 usage/read error.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from native_virtual_car_probe import APPS as VCAR_APPS

# vcar-seed.sh emits the staged file's basename, i.e. the PCL namespace.
APPS = tuple(sorted(VCAR_APPS.values()))
# Sample offsets in vcar-audit.sh, measured from the script's start. They are not
# sleeps to add up: the old `sleep 10; sleep 30; sleep 60; sleep 90` loop waited
# 190 s and the fourth sample fell past the operator timeout.
AUDIT_OFFSETS = (10, 30, 60, 90)
AUDIT_SAMPLES = len(AUDIT_OFFSETS)
EXT_TEMP = 'NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=121 tenths=205'

UNIT_FAILED = re.compile(r'Unit (vcar-[a-z]+)\.service failed to load')
AUDIT_DONE = re.compile(r'^VCAR_AUDIT_DONE samples=(\d+)$')
SEEDED = re.compile(r'^VCAR_SEED app=(\S+)$')
MOUNT_READY = re.compile(r'^VCAR_MNT_WT_READY path=(\S+) source=(\S+) waited=(\d+)s$')
MOUNT_ABSENT = re.compile(r'^VCAR_MNT_WT_ABSENT path=(\S+) mounts=(\S+) waited=(\d+)s$')
PCL_DONE = re.compile(r'^NAC_PCL_SEED_DONE app=(\S+) ok=(\d+) fail=(\d+)$')
SEED_FAIL = re.compile(r'^VCAR_SEED_FAIL app=(\S+) step=(\S+) path=(\S+)$')
AUDIT_END = re.compile(r'^VCAR_END rc=(\d+)$')
BROKER_HMI = re.compile(r'^NAC_FULLOS_BROKER_HMI hmi=(\d+) internal_service=([01])(?:\s|$)')
FAILED_COUNT = re.compile(r'^NAC_FULLOS_FAILED_COUNT n=(\d+)$')


class Facts:
    """What the console text states, with no interpretation."""

    def __init__(self, text: str):
        self.overlay = None
        self.units_failed = []
        self.samples = 0
        self.samples_finished = 0
        self.audit_done = None
        self.seeded = []
        self.pcl_results = {}
        self.calibration_skipped = False
        self.mnt_wt_absent = False
        self.mnt_wt_samples = []    # 'present'/'absent' per audit sample
        self.mnt_wt_ready = False
        self.mnt_wt_source = None
        self.mnt_wt_ready_wait = None
        self.mnt_wt_absent_wait = None
        self.seed_none = None
        self.probe_unavailable = []
        self.seed_failures = []     # (app, step, path) from VCAR_SEED_FAIL
        self.audit_end_rc = []      # rc of every completed sample
        self.ext_temp = False
        self.broker_hmi = None      # last hmi= value, None if the line never printed
        self.internal_service = False
        self.broker_done = False
        self.report_begin = False
        self.report_done = False
        self.failed_units = []
        self.failed_count = None
        for line in text.splitlines():
            line = line.strip()
            if line.startswith('NAC_STOCK_VCAR overlay='):
                self.overlay = line.split('=', 1)[1].strip()
            match = UNIT_FAILED.search(line)
            if match:
                self.units_failed.append(match.group(1))
            if line == 'VCAR_BEGIN' or line.startswith('VCAR_BEGIN '):
                self.samples += 1
            if line.startswith('VCAR_END rc='):
                self.samples_finished += 1
            match = AUDIT_END.match(line)
            if match:
                self.audit_end_rc.append(int(match.group(1)))
            match = AUDIT_DONE.match(line)
            if match:
                self.audit_done = int(match.group(1))
            match = SEEDED.match(line)
            if match:
                self.seeded.append(match.group(1))
            match = PCL_DONE.match(line)
            if match:
                app, ok, fail = match.groups()
                self.pcl_results[app] = {'ok': int(ok), 'fail': int(fail)}
            if line == 'VCAR_CALIBRATION_SKIPPED_no_snapshot_mount':
                self.calibration_skipped = True
            if line.startswith('VCAR_MOUNT /Data/mnt-wt '):
                self.mnt_wt_samples.append(
                    'absent' if line.endswith(' absent') else 'present')
            if line == 'VCAR_MOUNT /Data/mnt-wt absent':
                self.mnt_wt_absent = True
            match = MOUNT_READY.match(line)
            if match:
                self.mnt_wt_ready = True
                self.mnt_wt_source = match.group(2)
                self.mnt_wt_ready_wait = int(match.group(3))
            match = MOUNT_ABSENT.match(line)
            if match:
                self.mnt_wt_absent_wait = int(match.group(3))
            if line.startswith('VCAR_SEED_NONE '):
                self.seed_none = line.split('dir=', 1)[-1]
            if line.startswith('VCAR_PCL_PROBE_UNAVAILABLE '):
                self.probe_unavailable.append(
                    line.split('app=', 1)[-1].split(None, 1)[0])
            match = SEED_FAIL.match(line)
            if match:
                self.seed_failures.append(match.groups())
            if line == EXT_TEMP or line.startswith(EXT_TEMP + ' '):
                self.ext_temp = True
            match = BROKER_HMI.match(line)
            if match:
                self.broker_hmi = int(match.group(1))
                self.internal_service = match.group(2) == '1'
            if line.startswith('NAC_FULLOS_BROKER_DONE '):
                self.broker_done = True
            if line.startswith('NAC_FULLOS_REPORT_BEGIN '):
                self.report_begin = self.broker_done
            if line == 'NAC_FULLOS_REPORT_DONE':
                self.report_done = self.report_begin
            if line.startswith('NAC_FULLOS_FAILED '):
                self.failed_units.append(line.split(None, 1)[1])
            match = FAILED_COUNT.match(line)
            if match and self.report_begin:
                self.failed_count = int(match.group(1))

    def skip_detail(self):
        """Why calibration is short, in the order the console states it."""
        if not self.calibration_skipped:
            if self.seed_none is not None:
                return ' (no *.txt namespaces staged in %s)' % self.seed_none
            return ''
        waited = self.mnt_wt_absent_wait
        seen = self.mnt_wt_samples
        detail = ' (skipped: no persist medium on /Data/mnt-wt'
        if waited is not None:
            detail += ' after %d s of polling' % waited
        absent = seen.count('absent')
        if absent:
            detail += '; the audit saw it absent in %d of %d samples' \
                      % (absent, len(seen))
        elif seen:
            detail += '; the audit later saw it present in all %d samples' \
                      % len(seen)
        return detail + ')'

    def as_dict(self):
        return {'overlay': self.overlay, 'units_failed': self.units_failed,
                'audit_samples': self.samples, 'audit_done_samples': self.audit_done,
                'audit_samples_finished': self.samples_finished,
                'seeded': self.seeded, 'pcl_results': self.pcl_results,
                'calibration_skipped': self.calibration_skipped,
                'mnt_wt_absent': self.mnt_wt_absent,
                'mnt_wt_samples': self.mnt_wt_samples,
                'mnt_wt_ready': self.mnt_wt_ready,
                'mnt_wt_source': self.mnt_wt_source,
                'mnt_wt_ready_wait': self.mnt_wt_ready_wait,
                'mnt_wt_absent_wait': self.mnt_wt_absent_wait,
                'seed_none': self.seed_none,
                'probe_unavailable': self.probe_unavailable,
                'seed_failures': [list(failure) for failure in self.seed_failures],
                'audit_end_rc': self.audit_end_rc,
                'ext_temp': self.ext_temp, 'broker_hmi': self.broker_hmi,
                'internal_service': self.internal_service,
                'broker_done': self.broker_done,
                'report_begin': self.report_begin,
                'report_done': self.report_done,
                'failed_count': self.failed_count, 'failed_units': self.failed_units}


def check(facts: Facts):
    """Return (verdict, reasons, next_marker).

    Each requirement is (name, ok, marker, reason). A broken staging member is a
    FAIL -- the archive the lane booted cannot do the job. Anything else that is
    missing is INCONCLUSIVE: the lane's parameters (HMI app, persist medium,
    timeout) did not let the guest reach the marker, so no property of the stock
    system has been tested either way.
    """
    missing_pcl = [app for app in APPS
                   if facts.pcl_results.get(app, {}).get('fail') != 0
                   or not facts.pcl_results.get(app, {}).get('ok')]
    needs = [
        ('overlay', bool(facts.overlay), 'NAC_STOCK_VCAR overlay=',
         'the vcar archive was never appended to the boot image'),
        ('units', not facts.units_failed, 'Unit vcar-audit.service failed to load',
         'staged unit(s) missing from the booted archive: %s'
         % (', '.join(facts.units_failed) or 'none')),
        ('audit', facts.audit_done == facts.samples == facts.samples_finished == AUDIT_SAMPLES,
         'VCAR_AUDIT_DONE samples=%d' % AUDIT_SAMPLES,
         'audit printed %d of %d samples (audit_done=%s, finished=%d): %s'
         % (facts.samples, AUDIT_SAMPLES, facts.audit_done,
            facts.samples_finished,
            'the loop ended with a short sample count'
            if facts.audit_done is not None
            else 'the run was truncated before the terminal marker')),
        ('telemetry', facts.ext_temp, EXT_TEMP,
         'the mock vehicle never published the extended-temperature value'),
        ('calibration', sorted(facts.seeded) == list(APPS) and not missing_pcl
         and not facts.calibration_skipped,
         'NAC_PCL_SEED_DONE app=<namespace> ok=<positive> fail=0',
         'calibration did not complete for all namespaces; missing/failing writes: %s%s'
         % (', '.join(missing_pcl) or 'none',
            facts.skip_detail())),
        ('broker', bool(facts.broker_done and facts.broker_hmi and facts.internal_service),
         'NAC_FULLOS_BROKER_HMI hmi=<pid>',
         'the broker never passed its HMI gate (hmi=%s, done=%s); '
         'nac-report.service is After=nac-broker.service, so the report is '
         'blocked for up to 240 s and the timeout wins'
         % ('missing' if facts.broker_hmi is None else facts.broker_hmi,
            int(facts.broker_done))),
        ('report', facts.report_done and facts.failed_count == 0 and not facts.failed_units,
         'NAC_FULLOS_FAILED_COUNT n=0 and NAC_FULLOS_REPORT_DONE',
         'no completed zero-failed-unit report reached the console'),
    ]
    reasons = ['%s: %s' % (name, reason)
               for name, ok, _marker, reason in needs if not ok]
    # A unit that cannot load is the archive's own defect (FAIL). A missing
    # launcher line or any later gap only means this log cannot answer the
    # question (INCONCLUSIVE): a truncated log must never read as a defect.
    staging = [name for name, ok, _m, _r in needs
               if not ok and name == 'units']
    verdict = 'FAIL' if staging else ('PASS' if not reasons else 'INCONCLUSIVE')
    # Diagnostics that never change the verdict: the audit samples the mount
    # table and the seed script waits for the medium, so a skip after a shortened
    # wait reads as a lane problem rather than as an absent persist medium.
    if facts.calibration_skipped and facts.mnt_wt_absent_wait is not None:
        reasons.append('calibration-mount: no persist mount on /Data/mnt-wt after '
                       '%d s of polling' % facts.mnt_wt_absent_wait)
    if facts.probe_unavailable:
        reasons.append('calibration-probe: the PCL readback probe was unavailable '
                       'for %s' % ', '.join(facts.probe_unavailable))
    if facts.seed_none is not None:
        reasons.append('calibration-seed: no namespaces staged from %s'
                       % facts.seed_none)
    if facts.seed_failures:
        reasons.append('calibration-write: %s' % '; '.join(
            'app=%s step=%s path=%s' % failure
            for failure in facts.seed_failures))
    nonzero = [rc for rc in facts.audit_end_rc if rc]
    if nonzero:
        reasons.append('audit-status: completed sample(s) exited rc=%s'
                       % ','.join(str(rc) for rc in nonzero))
    next_marker = None
    for name, ok, marker, _reason in needs:
        if not ok:
            next_marker = marker
            break
    return verdict, reasons, next_marker


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('console', help='serial console log of a --vcar run')
    parser.add_argument('--json', action='store_true', help='machine-readable verdict')
    args = parser.parse_args(argv)
    try:
        text = Path(args.console).read_text(errors='replace')
    except OSError as error:
        print('vcar witness: %s' % error, file=sys.stderr)
        return 3
    facts = Facts(text)
    verdict, reasons, next_marker = check(facts)
    if args.json:
        print(json.dumps({'console': args.console, 'verdict': verdict,
                          'reasons': reasons, 'next_marker': next_marker,
                          'facts': facts.as_dict()}, indent=2))
    else:
        print('VCAR_WITNESS verdict=%s console=%s' % (verdict, args.console))
        for reason in reasons:
            print('  - %s' % reason)
        if next_marker:
            print('  next marker: %s' % next_marker)
        if facts.failed_units:
            print('  failed units: %s' % ', '.join(facts.failed_units))
    return {'PASS': 0, 'FAIL': 1, 'INCONCLUSIVE': 2}[verdict]


if __name__ == '__main__':
    sys.exit(main())
