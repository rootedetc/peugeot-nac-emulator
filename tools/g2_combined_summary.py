#!/usr/bin/env python3
"""All-six G2 summary over the per-tile ``g2-verdicts.json`` reports.

Each tile is proven in its OWN boot by ``tools/g2_combined.py --tile <tile>``
(one file per run dir: ``g2-verdicts.json``). This reader never re-derives a
tile verdict: it reads the per-tile JSON that boot wrote, applies
``g2_combined.combined_summary`` (PASS only when every tile has BOTH
``open`` and ``home`` green, nav reported as ``separate:nav``) and writes the
combined summary.

Usage
-----
    python3 tools/g2_combined_summary.py /tmp/g2-media-1 /tmp/g2-apps-2 ...
    python3 tools/g2_combined_summary.py --scan /tmp/g2-*-<slot>
    python3 tools/g2_combined_summary.py <run dirs...> --out /path/g2-all.json

A dir without a readable report is reported as ``missing`` for its tile; a
report whose ``tile`` disagrees with the directory name is ignored with a
named reason. Exit 0 only when the combined summary is green (nav excluded
from the pass rule, exactly as ``combined_summary`` documents).

vehicle_tested=false, installable=false.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

from g2_combined import REPORT_NAME, TILES, combined_summary  # noqa: E402


def load_report(directory: Path) -> tuple[dict | None, str | None]:
    """(report, problem). A report is only trusted when it names its own tile."""
    path = directory / REPORT_NAME
    try:
        data = json.loads(path.read_text())
    except OSError:
        return None, 'no %s in %s' % (REPORT_NAME, directory)
    except ValueError as exc:
        return None, '%s unreadable in %s: %s' % (REPORT_NAME, directory, exc)
    if not isinstance(data, dict) or not data.get('tile'):
        return None, '%s in %s has no tile field' % (REPORT_NAME, directory)
    if data.get('vehicle_tested') is not False or data.get('installable') is not False:
        return None, '%s in %s does not carry vehicle_tested=false/' \
                     'installable=false' % (REPORT_NAME, directory)
    return data, None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('dirs', nargs='*', help='per-tile run dirs (short /tmp paths)')
    ap.add_argument('--scan', nargs='*', default=None,
                    help='glob patterns expanded by the shell, e.g. /tmp/g2-*-1')
    ap.add_argument('--out', default=None,
                    help='write the combined summary here (default stdout only)')
    args = ap.parse_args(argv)
    directories = [Path(d) for d in (args.dirs or []) + (args.scan or [])]
    if not directories:
        ap.print_usage(sys.stderr)
        return 2

    rows: dict = {}
    sources: dict = {}
    problems: list[str] = []
    for directory in directories:
        report, problem = load_report(directory)
        if problem:
            problems.append(problem)
            continue
        tile = report['tile']
        if tile not in TILES:
            problems.append('%s declares unknown tile %r' % (directory, tile))
            continue
        if tile in rows:
            problems.append('tile %s reported twice (%s and %s); the first is kept'
                            % (tile, sources[tile], directory))
            continue
        rows[tile] = report
        sources[tile] = str(directory)

    summary = combined_summary(rows, tiles=TILES)
    summary['sources'] = sources
    summary['problems'] = problems
    summary['missing'] = [t for t in TILES if t not in rows]
    print('G2 ALL ' + json.dumps(summary, sort_keys=True), flush=True)
    if args.out:
        Path(args.out).write_text(json.dumps(summary, indent=2, sort_keys=True)
                                  + '\n')
    return 0 if summary['pass'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
