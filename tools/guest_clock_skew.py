#!/usr/bin/env python3
"""Measure the guest/wall clock skew of a diagnostic-lane boot (offline, no QEMU).

The Wave-4 vendor kernel (3.10.53-rt56) registers its sched clock at 3 MHz
("sched_clock: 32 bits at 3000kHz") and expects to find GPT1 CR=0x349/PR=0
programmed by the bootloader at hand-off. QEMU's fsl-imx6/sabrelite feeds the
GPT at 66 MHz against that assumption (upstream finding
mxtpasontop/psa_NAC-emulator cca5b766, notes/UPSTREAM-WATCH-2026-12-12.md
section 1.2), so guest kernel timestamps run many times faster than the host
wall clock. This tool measures the actual ratio from evidence that already
exists on disk, without booting anything:

    guest kernel timestamp of a console marker
        divided by the wall seconds the same marker took in a boot-bench run

    python3 tools/guest_clock_skew.py \
        --console evidence/nav-mapupdate-2026-12-12-slot8/console-app-timeout.log \
        --bench evidence/boot-bench/apps-master-a.json

Output is print-only: it never writes into evidence/.
"""
import argparse
import json
import re
import sys
from pathlib import Path

# Kernel printk timestamps: "[  996.166832] ...".
KERNEL_TS = re.compile(r'^\[\s*(\d+)\.(\d{6})\]')
# Upstream's theory: QEMU feeds the i.MX6 GPT at 66 MHz, the vendor kernel
# assumes 3 MHz -> 22x. The measured ratio is the ground truth; the theory is
# only the reference band the report compares against.
THEORETICAL_RATIO = 66.0 / 3.0
# A marker line may be separated from its nearest kernel-timestamp line by a
# few userspace lines; wider gaps make the pairing unreliable.
MARKER_WINDOW = 10
# Errors must be machine-readable: callers gate on exit codes only.
EXIT_OK = 0
EXIT_INPUT = 2
EXIT_NO_ANCHOR = 3


def kernel_ts_of_line(line: str):
    """Kernel timestamp (seconds) of one console line, or None."""
    match = KERNEL_TS.match(line)
    if match is None:
        return None
    return int(match.group(1)) + int(match.group(2)) / 1e6


def kernel_ts_series(text: str):
    """(line_index, ts) for every kernel-timestamped line, in file order."""
    out = []
    for index, line in enumerate(text.splitlines()):
        ts = kernel_ts_of_line(line)
        if ts is not None:
            out.append((index, ts))
    return out


def marker_guest_ts(text: str, marker: str):
    """Kernel timestamp of the nearest kernel-ts line around `marker`.

    Returns (ts, line_index, distance) or None when the marker is missing or
    no kernel-timestamped line sits within MARKER_WINDOW lines of it.
    """
    lines = text.splitlines()
    for index, line in enumerate(lines):
        if marker not in line:
            continue
        best = None
        for offset in range(-MARKER_WINDOW, MARKER_WINDOW + 1):
            probe = index + offset
            if probe < 0 or probe >= len(lines):
                continue
            ts = kernel_ts_of_line(lines[probe])
            if ts is None:
                continue
            distance = abs(offset)
            if best is None or distance < best[2]:
                best = (ts, probe, distance)
        if best is not None:
            return best
        return None
    return None


def marker_wall_seconds(bench: dict, marker: str):
    """Wall seconds a boot-bench run needed for `marker`, or None."""
    markers = bench.get('markers') or {}
    value = markers.get(marker)
    if not isinstance(value, (int, float)) or value <= 0:
        return None
    return float(value)


def measure(console_text: str, bench: dict, marker: str):
    """(ratio, guest_ts, wall_s, line_index) or None when unmeasurable."""
    anchor = marker_guest_ts(console_text, marker)
    if anchor is None:
        return None
    guest_ts, line_index, _ = anchor
    wall = marker_wall_seconds(bench, marker)
    if wall is None:
        return None
    return guest_ts / wall, guest_ts, wall, line_index


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--console', required=True, type=Path,
                        help='a guest console log (console.log / console-*.log)')
    parser.add_argument('--bench', required=True, type=Path,
                        help='a tools/bench_boot.py JSON (evidence/boot-bench/*.json)')
    parser.add_argument('--marker', default='NAC_RT_NET_READY',
                        help='marker present in both the console and the bench JSON')
    parser.add_argument('--json', action='store_true',
                        help='machine-readable single-line JSON report')
    args = parser.parse_args()

    console_text = args.console.read_text(errors='replace') if args.console.is_file() else None
    try:
        bench = json.loads(args.bench.read_text()) if args.bench.is_file() else None
    except ValueError:
        bench = None
    if console_text is None or bench is None:
        print(f'GPT-CLOCK-SKEW FAIL: missing input '
              f'(console={args.console} bench={args.bench})', file=sys.stderr)
        return EXIT_INPUT

    result = measure(console_text, bench, args.marker)
    series = kernel_ts_series(console_text)
    guest_span = (series[-1][1] - series[0][1]) if series else 0.0
    report = {
        'marker': args.marker,
        'measurable': result is not None,
        'theoretical_ratio': round(THEORETICAL_RATIO, 2),
        'guest_kernel_ts_span_s': round(guest_span, 3),
        'vehicle_tested': False,
        'installable': False,
    }
    if result is None:
        print(f'GPT-CLOCK-SKEW FAIL: marker {args.marker!r} has no '
              f'(console kernel ts x bench wall s) pair', file=sys.stderr)
        report['reason'] = 'no marker pair'
        if args.json:
            print(json.dumps(report, sort_keys=True))
        return EXIT_NO_ANCHOR

    ratio, guest_ts, wall, line_index = result
    report.update({
        'ratio': round(ratio, 1),
        'marker_guest_kernel_ts_s': round(guest_ts, 3),
        'marker_wall_s': round(wall, 1),
        'marker_console_line': line_index + 1,
    })
    if args.json:
        print(json.dumps(report, sort_keys=True))
    else:
        print('GPT-CLOCK-SKEW guest clock runs '
              f'{ratio:.0f}x faster than the host wall clock '
              f'({args.marker}: guest kernel ts {guest_ts:.1f}s vs '
              f'{wall:.1f}s wall; theoretical 66MHz/3MHz = {THEORETICAL_RATIO:.0f}x)')
    return EXIT_OK


if __name__ == '__main__':
    raise SystemExit(main())
