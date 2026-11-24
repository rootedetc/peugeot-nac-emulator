#!/usr/bin/env python3
"""Full-OS acceptance orchestrator for the real NAC lane.

One fresh boot per target (the reliable path: app processes and their service
dependencies do not share state). Each target is delegated to
tools/six_tile_witness.py, which already captures console, PNG and summary.

This is the integration shell for the plan in
notes/END-TO-END-GOAL-2026-11-24.md; W1-W5 add their own markers and checks.
Exit 0 only when every requested target passes.

Usage:
  sh tools/qemu_gate.sh python3 tools/full_os_witness.py
  python3 tools/full_os_witness.py --tiles media,phone
  python3 tools/full_os_witness.py --levels a
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

ALL_TILES = ('media', 'phone', 'settings', 'drive', 'nav', 'apps')


def run_target(target: str, evidence: Path, app_wait: float) -> dict:
    target_ev = evidence / target
    target_ev.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.update({
        'SIX_TILES': target,
        'SIX_EVIDENCE': str(target_ev),
        'SIX_APP_WAIT': str(app_wait),
        'SIX_HMI_RECLICK': '1',
        'NAC_RT_DLT': '0',
        'NAC_RT_HMI_TAIL': '0',
    })
    started = time.time()
    proc = subprocess.run(
        [sys.executable, '-u', str(ROOT / 'tools' / 'six_tile_witness.py')],
        cwd=ROOT, env=env, text=True, capture_output=True)
    log = target_ev / 'witness.log'
    log.write_text(proc.stdout + proc.stderr)
    summary_path = target_ev / 'summary.json'
    try:
        summary = json.loads(summary_path.read_text())
    except (OSError, ValueError):
        summary = {'pass': False, 'error': 'missing/invalid summary.json'}
    return {
        'target': target,
        'rc': proc.returncode,
        'seconds': round(time.time() - started, 1),
        'summary': summary,
        'evidence': str(target_ev),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--tiles', default=','.join(ALL_TILES),
                    help='comma-separated targets (media,phone,settings,drive,nav,apps)')
    ap.add_argument('--levels', default='a', help='reserved: a=diagnostic, b=stock-systemd')
    ap.add_argument('--evidence', type=Path, default=ROOT / 'evidence' / 'full')
    ap.add_argument('--app-wait', type=float, default=120.0)
    args = ap.parse_args()
    targets = tuple(t for t in args.tiles.split(',') if t)
    unknown = [t for t in targets if t not in ALL_TILES]
    if unknown:
        ap.error(f'unknown target(s): {unknown}')
    args.evidence.mkdir(parents=True, exist_ok=True)
    results = []
    for target in targets:
        print(f'FULL target={target} start', flush=True)
        result = run_target(target, args.evidence, args.app_wait)
        results.append(result)
        passed = bool(result['summary'].get('pass'))
        print(f'FULL target={target} rc={result["rc"]} pass={passed} '
              f'seconds={result["seconds"]}', flush=True)
    ok = bool(results) and all(r['rc'] == 0 and r['summary'].get('pass')
                               for r in results)
    report = {
        'pass': ok, 'level': args.levels, 'targets': targets,
        'results': results, 'vehicle_tested': False, 'installable': False,
        'finished': time.strftime('%Y-%m-%dT%H:%M:%S'),
    }
    (args.evidence / 'summary.json').write_text(json.dumps(report, indent=2) + '\n')
    print(f'FULL DONE pass={ok} evidence={args.evidence}', flush=True)
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
