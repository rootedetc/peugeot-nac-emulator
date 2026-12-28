#!/usr/bin/env python3
"""Read-only diagnostics for the STOCK-systemd lane's startup ordering.

Two questions, both answerable without QEMU:

    1. Is the ordering contract in
       emulator-rt/guest/stock-overlay/scripts/startup-order.list expressed by
       the effective overlay unit/drop-in text, acyclic and spelled with real
       unit names?
    2. What do the RECORDED runs say? For one evidence directory (or all of
       them) this reads units.tsv (the systemd snapshot the guest printed) and,
       when present, console.txt (systemd's "Starting ..." progress lines).

The second half is descriptive, not causal. units.tsv is a point-in-time
snapshot, so "prerequisite failed and dependent failed" is a correlation; it
does not prove that ordering caused the failure. Likewise a console
"Starting A" before "Starting B" is an observed start-event inversion, not a
systemd transaction proof. The tool prints those words on purpose.

Commands (all read-only; no QEMU, no build, no firmware required):

    python3 tools/stock_unit_order.py --check
    python3 tools/stock_unit_order.py --run evidence/p0-stock-mac7
    python3 tools/stock_unit_order.py --scan
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import firmware_assets  # noqa: E402
OVERLAY = ROOT / 'emulator-rt/guest/stock-overlay'
STARTUP_ORDER = OVERLAY / 'scripts/startup-order.list'
EVIDENCE = firmware_assets.require('evidence')
STOCK_INVENTORY = EVIDENCE / 'm5-static' / 'm5-units.tsv'
STOCK_DESCRIPTIONS = EVIDENCE / 'm5-static' / 'm5-units.json'
HMI_APP_UNIT = 'ovip-sys-hmi-uifwkappprocess.service'

UNIT_SUFFIXES = ('.service', '.target', '.timer', '.socket', '.mount',
                 '.path', '.automount')
ANSI = re.compile(r'\x1b\[[0-9;?]*[ -/]*[@-~]')
# systemd 204 prints one of:
#          Starting "Application Framework Core Process"...
# [  OK  ] Started D-Bus System Message Bus.
START_LINE = re.compile(
    r'^(?:\[[^\]]*\]\s*)?(Starting|Started)\s+(.+?)(?:\.\.\.|\.)\s*$')


# --------------------------------------------------------------- units.tsv
def parse_units_tsv(path: Path) -> list[tuple[str, str, str]]:
    """Parse the guest's unit matrix.

    The header is part of the contract: a file that does not start with
    ``unit\\tactive\\tsub`` is a different artifact (m5-units.tsv is the static
    inventory), not a run snapshot. Empty snapshots are valid: the guest
    printed the header but no unit rows, which means "no report", not "all
    units absent".
    """
    lines = path.read_text(errors='replace').splitlines()
    if not lines:
        return []
    if lines[0] != 'unit\tactive\tsub':
        raise ValueError(f'{path}: unexpected header {lines[0]!r}')
    rows: list[tuple[str, str, str]] = []
    seen: set[str] = set()
    for number, line in enumerate(lines[1:], 2):
        if not line.strip():
            continue
        parts = line.split('\t')
        if len(parts) != 3 or not all(part.strip() for part in parts):
            raise ValueError(f'{path}:{number}: expected unit/active/sub, got {line!r}')
        unit, active, sub = parts
        if unit in seen:
            raise ValueError(f'{path}:{number}: duplicate unit {unit}')
        seen.add(unit)
        rows.append((unit, active, sub))
    return rows


def unit_state_map(rows: list[tuple[str, str, str]]) -> dict[str, tuple[str, str]]:
    return {unit: (active, sub) for unit, active, sub in rows}


def failed_units(rows: list[tuple[str, str, str]]) -> list[str]:
    return [unit for unit, active, _ in rows if active == 'failed']


# ------------------------------------------------------------- descriptions
def _normalise_description(text: str) -> str:
    return text.strip().strip('"').strip()


def load_descriptions() -> dict[str, list[str]]:
    """Description -> unit names, from the stock inventory and the overlay.

    A description that names more than one unit stays ambiguous and is skipped
    by the console parser instead of being guessed.
    """
    index: dict[str, list[str]] = {}

    def add(description: str, unit: str):
        description = _normalise_description(description)
        if not description:
            return
        names = index.setdefault(description, [])
        if unit not in names:
            names.append(unit)

    if STOCK_DESCRIPTIONS.is_file():
        data = json.loads(STOCK_DESCRIPTIONS.read_text())
        for row in data.get('rows', []):
            add(row.get('description', ''), row.get('unit', ''))
    unit_dir = OVERLAY / 'run/systemd/system'
    if unit_dir.is_dir():
        for path in sorted(unit_dir.iterdir()):
            if path.is_dir() or not path.name.endswith(UNIT_SUFFIXES):
                continue
            for raw in path.read_text(errors='replace').splitlines():
                if raw.startswith('Description='):
                    add(raw.split('=', 1)[1], path.name)
                    break
    return index


def resolve_description(index: dict[str, list[str]], description: str) -> str | None:
    names = index.get(_normalise_description(description), [])
    return names[0] if len(names) == 1 else None


def parse_console_starts(text: str,
                         descriptions: dict[str, list[str]] | None = None
                         ) -> list[dict]:
    """systemd ``Starting`` events, in console order.

    Each event carries the line number so an inversion can be pointed at the
    exact evidence line. ``Started`` lines are ignored for ordering (they
    describe completion, and Type=notify completion is exactly what an
    ``After=`` edge waits for).
    """
    if descriptions is None:
        descriptions = load_descriptions()
    events: list[dict] = []
    clean = ANSI.sub('', text)
    for number, raw in enumerate(clean.splitlines(), 1):
        line = raw.rstrip('\r').strip()
        match = START_LINE.match(line)
        if not match or match.group(1) != 'Starting':
            continue
        description = _normalise_description(match.group(2))
        events.append({
            'line': number,
            'description': description,
            'unit': resolve_description(descriptions, description),
        })
    return events


def _first_start(events: list[dict]) -> dict[str, dict]:
    first: dict[str, dict] = {}
    for event in events:
        unit = event.get('unit')
        if unit and unit not in first:
            first[unit] = event
    return first


def console_order(events: list[dict], edges) -> list[dict]:
    """Compare contract edges against the recorded console start events.

    ``status`` is one of:
      * ``ordered``           earlier's Starting line precedes later's
      * ``inverted``          later's Starting line precedes earlier's
      * ``unobserved``        at least one endpoint has no Starting line
    """
    first = _first_start(events)
    result = []
    for earlier, later, lane, reason in edges:
        left = first.get(earlier)
        right = first.get(later)
        if left is None or right is None:
            status = 'unobserved'
        elif left['line'] < right['line']:
            status = 'ordered'
        else:
            status = 'inverted'
        result.append({
            'earlier': earlier,
            'later': later,
            'lane': lane,
            'reason': reason,
            'status': status,
            'earlier_line': left['line'] if left else None,
            'later_line': right['line'] if right else None,
        })
    return result


# ------------------------------------------------------ snapshot diagnostics
def diagnose_units(rows: list[tuple[str, str, str]], edges) -> list[dict]:
    """Classify each contract edge from one units.tsv snapshot.

    The categories are deliberately state descriptions, not verdicts. In
    particular ``earlier_failed`` does not mean the dependent failed because
    of it: After= is ordering only, so systemd still starts the dependent.
    """
    state = unit_state_map(rows)
    result = []
    for earlier, later, lane, reason in edges:
        if not rows:
            category = 'no_report'
        elif earlier not in state or later not in state:
            category = 'unrecorded'
        else:
            earlier_state = state[earlier][0]
            later_state = state[later][0]
            if earlier_state == 'active' and later_state == 'active':
                category = 'both_active'
            elif earlier_state == 'failed':
                category = 'earlier_failed'
            elif later_state == 'failed':
                category = 'later_failed'
            elif earlier_state != 'active':
                category = f'earlier_{earlier_state}'
            elif later_state != 'active':
                category = f'later_{later_state}'
            else:
                category = 'both_active'
        result.append({
            'earlier': earlier,
            'later': later,
            'lane': lane,
            'reason': reason,
            'category': category,
            'earlier_state': state.get(earlier),
            'later_state': state.get(later),
        })
    return result


def load_order_markers(run_dir: Path) -> list[tuple[str, str, str]]:
    """Guest NAC_FULLOS_ORDER rows, from markers.json or console.txt."""
    markers = run_dir / 'markers.json'
    if markers.is_file():
        data = json.loads(markers.read_text())
        rows = []
        for rest in data.get('by_key', {}).get('NAC_FULLOS_ORDER', []):
            fields = {}
            for token in rest.split():
                if '=' in token:
                    key, value = token.split('=', 1)
                    fields[key] = value
            if fields.get('earlier') and fields.get('later'):
                rows.append((fields['earlier'], fields['later'],
                             fields.get('present', '?')))
        return rows
    console = run_dir / 'console.txt'
    if not console.is_file():
        return []
    rows = []
    for line in console.read_text(errors='replace').splitlines():
        marker = re.search(r'(?<![\w])NAC_FULLOS_ORDER\s+(.*)$', line)
        if not marker:
            continue
        fields = {}
        for token in marker.group(1).split():
            if '=' in token:
                key, value = token.split('=', 1)
                fields[key] = value
        if fields.get('earlier') and fields.get('later'):
            rows.append((fields['earlier'], fields['later'],
                         fields.get('present', '?')))
    return rows


# --------------------------------------------------------------- evidence scan
def iter_run_snapshots(root: Path = EVIDENCE):
    """(run_dir, units.tsv) for every recorded stock-lane snapshot."""
    for path in sorted(root.rglob('units.tsv')):
        try:
            header = path.read_text(errors='replace').splitlines()[:1]
        except OSError:
            continue
        if header == ['unit\tactive\tsub']:
            yield path.parent, path


def scan_evidence(root: Path = EVIDENCE, edges=None) -> dict:
    from tools import stock_full_boot as sfb
    if edges is None:
        edges = read_edges()
    snapshots = 0
    empty = 0
    invalid = []
    unit_counts: dict[str, dict[str, int]] = {}
    categories: dict[str, int] = {}
    per_run = []
    cycles_total = 0
    runs_with_cycles = 0
    cycle_jobs: dict[str, int] = {}
    for run_dir, path in iter_run_snapshots(root):
        try:
            rows = parse_units_tsv(path)
        except (ValueError, OSError) as exc:
            invalid.append(str(exc))
            continue
        snapshots += 1
        if not rows:
            empty += 1
        for unit, active, sub in rows:
            counts = unit_counts.setdefault(unit, {})
            counts[f'{active}/{sub}'] = counts.get(f'{active}/{sub}', 0) + 1
        diagnosis = diagnose_units(rows, edges)
        for item in diagnosis:
            categories[item['category']] = categories.get(item['category'], 0) + 1
        run_cycles = 0
        console = run_dir / 'console.txt'
        if console.is_file():
            cycles = sfb.parse_ordering_cycles(
                console.read_text(errors='replace'))
            run_cycles = len(cycles)
            cycles_total += run_cycles
            if cycles:
                runs_with_cycles += 1
            for cycle in cycles:
                job = cycle['deleted'] or '?'
                cycle_jobs[job] = cycle_jobs.get(job, 0) + 1
        per_run.append({
            'run': str(run_dir.relative_to(root)),
            'units': len(rows),
            'failed': failed_units(rows),
            'ordering_cycles': run_cycles,
            'edge_categories': {item['category']: 0 for item in diagnosis},
        })
        for item in diagnosis:
            per_run[-1]['edge_categories'][item['category']] += 1
    return {
        'snapshots': snapshots,
        'empty': empty,
        'invalid': invalid,
        'units': {unit: dict(sorted(counts.items()))
                  for unit, counts in sorted(unit_counts.items())},
        'edge_categories': dict(sorted(categories.items())),
        'ordering_cycles': cycles_total,
        'runs_with_ordering_cycles': runs_with_cycles,
        'ordering_cycle_deleted_jobs': dict(sorted(cycle_jobs.items())),
        'runs': per_run,
    }


# ----------------------------------------------------------------- contract
def read_edges(path: Path = STARTUP_ORDER):
    from tools import stock_full_boot as sfb
    return sfb.read_startup_order(path)


def known_unit_names() -> set[str]:
    names: set[str] = {HMI_APP_UNIT}
    if STOCK_INVENTORY.is_file():
        for line in STOCK_INVENTORY.read_text(errors='replace').splitlines()[1:]:
            unit = line.split('\t', 1)[0].strip()
            if unit:
                names.add(unit)
    unit_dir = OVERLAY / 'run/systemd/system'
    if unit_dir.is_dir():
        for path in unit_dir.iterdir():
            if not path.is_dir() and path.name.endswith(UNIT_SUFFIXES):
                names.add(path.name)
    return names


def contract_errors() -> tuple[list[str], list[str]]:
    """Errors and warnings for startup-order.list."""
    from tools import stock_full_boot as sfb
    errors: list[str] = []
    warnings: list[str] = []
    try:
        edges = sfb.read_startup_order()
    except SystemExit as exc:
        return [str(exc)], warnings
    seen = set()
    graph: dict[str, set[str]] = {}
    for earlier, later, lane, reason in edges:
        key = (earlier, later)
        if key in seen:
            errors.append(f'duplicate edge {earlier} -> {later}')
        seen.add(key)
        graph.setdefault(earlier, set()).add(later)
        if earlier == later:
            errors.append(f'self edge {earlier}')
    # Cycle check (DFS).
    visiting: set[str] = set()
    done: set[str] = set()

    def visit(node: str, trail: list[str]):
        if node in visiting:
            errors.append('cycle: ' + ' -> '.join(trail + [node]))
            return
        if node in done:
            return
        visiting.add(node)
        for child in sorted(graph.get(node, ())):
            visit(child, trail + [node])
        visiting.remove(node)
        done.add(node)

    for node in sorted(graph):
        visit(node, [])
    known = known_unit_names()
    for earlier, later, lane, reason in edges:
        for unit in (earlier, later):
            if unit not in known:
                errors.append(f'unknown unit {unit} in edge {earlier} -> {later}')
    # Recorded runs (223 console/console.log files at 2026-12-06) show systemd
    # breaking the same two-node cycle by deleting
    # systemd-journald.socket/start. The only
    # overlay edge in that cycle was nac-prepare's Before=systemd-journald.socket;
    # keep every overlay unit out of that edge so the regression cannot return.
    unit_dir = OVERLAY / 'run/systemd/system'
    if unit_dir.is_dir():
        for path in sorted(unit_dir.iterdir()):
            if not path.is_file() or not path.name.endswith('.service'):
                continue
            data = sfb.parse_unit(path)
            if 'systemd-journald.socket' in sfb._dep_set(data, 'Unit.Before'):
                errors.append(
                    f'{path.name}: Before=systemd-journald.socket recreates the '
                    'recorded nac-prepare/journald ordering cycle')
    for missing in sfb.startup_order_missing():
        errors.append(
            f"not expressed by overlay: {missing['earlier']} -> "
            f"{missing['later']} ({missing['reason']})")
    if not STOCK_INVENTORY.is_file():
        warnings.append(f'{STOCK_INVENTORY.relative_to(ROOT)} missing; '
                        'only overlay unit names were checked')
    return errors, warnings


# ------------------------------------------------------------------- output
def print_run(run_dir: Path) -> int:
    rows_path = run_dir / 'units.tsv'
    if not rows_path.is_file():
        print(f'RUN {run_dir}: no units.tsv', file=sys.stderr)
        return 2
    rows = parse_units_tsv(rows_path)
    edges = read_edges()
    failed = failed_units(rows)
    print(f'RUN {run_dir}')
    print(f'  units={len(rows)} failed={len(failed)}'
          + (f' ({", ".join(failed)})' if failed else ''))
    for unit, active, sub in rows:
        if active != 'active':
            print(f'  state {unit:52s} {active:10s} {sub}')
    marker_rows = load_order_markers(run_dir)
    if marker_rows:
        bad = [row for row in marker_rows if row[2] not in ('1', 'na')]
        na = [row for row in marker_rows if row[2] == 'na']
        print(f'  order markers={len(marker_rows)} missing={len(bad)} '
              f'other-lane={len(na)}')
        for earlier, later, present in bad:
            print(f'  ORDER MISSING {earlier} -> {later} present={present}')
    else:
        print('  order markers=- (guest report predates the contract probe)')
    console = run_dir / 'console.txt'
    if console.is_file():
        from tools import stock_full_boot as sfb
        console_text = console.read_text(errors='replace')
        events = parse_console_starts(console_text)
        compared = console_order(events, edges)
        observed = [item for item in compared if item['status'] != 'unobserved']
        inverted = [item for item in observed if item['status'] == 'inverted']
        print(f'  console start events={len(events)} comparable_edges={len(observed)} '
              f'inverted={len(inverted)}')
        for item in inverted:
            print(f'  CONSOLE INVERSION {item["earlier"]} -> {item["later"]} '
                  f'(earlier_line={item["earlier_line"]} later_line={item["later_line"]})')
        cycles = sfb.parse_ordering_cycles(console_text)
        print(f'  systemd ordering cycles={len(cycles)}')
        for cycle in cycles:
            print(f'  ORDER CYCLE {cycle["unit"]} deleted={cycle["deleted"] or "?"} '
                  f'path={" -> ".join(cycle["path"])}')
    diagnosis = diagnose_units(rows, edges)
    counts: dict[str, int] = {}
    for item in diagnosis:
        counts[item['category']] = counts.get(item['category'], 0) + 1
    print('  snapshot edge categories: ' +
          ', '.join(f'{key}={value}' for key, value in sorted(counts.items())))
    return 0


def print_scan(root: Path) -> int:
    summary = scan_evidence(root)
    print(f'SCAN {root}')
    print(f'  snapshots={summary["snapshots"]} empty={summary["empty"]} '
          f'invalid={len(summary["invalid"])}')
    print(f'  ordering cycles={summary["ordering_cycles"]} from '
          f'{summary["runs_with_ordering_cycles"]} run(s)')
    for job, count in summary['ordering_cycle_deleted_jobs'].items():
        print(f'  cycle deleted job {job}={count}')
    for message in summary['invalid']:
        print(f'  INVALID {message}')
    print('  edge categories: ' +
          ', '.join(f'{key}={value}'
                    for key, value in summary['edge_categories'].items()))
    for unit, counts in summary['units'].items():
        if any(state.startswith('failed/') for state in counts):
            print(f'  {unit:52s} ' +
                  ' '.join(f'{state}={count}' for state, count in counts.items()))
    return 0 if not summary['invalid'] else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true',
                        help='validate the overlay ordering contract (default)')
    parser.add_argument('--run', type=Path, action='append', default=[],
                        help='diagnose one recorded evidence directory')
    parser.add_argument('--scan', action='store_true',
                        help='summarise every recorded units.tsv snapshot')
    args = parser.parse_args(argv)

    if args.run:
        status = 0
        for run_dir in args.run:
            status = max(status, print_run(run_dir))
        return status
    if args.scan:
        return print_scan(EVIDENCE)
    errors, warnings = contract_errors()
    print('=== stock startup-order contract')
    for warning in warnings:
        print(f'warn {warning}')
    for error in errors:
        print(f'FAIL {error}')
    if errors:
        print(f'ORDER CONTRACT FAIL ({len(errors)} errors)')
        return 1
    print(f'ORDER CONTRACT PASS ({len(read_edges())} edges)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
