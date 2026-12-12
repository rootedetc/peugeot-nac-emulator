#!/usr/bin/env python3
"""Host-only unit tests for tools/guest_clock_skew.py (no QEMU, no evidence writes).

    /usr/bin/python3 tools/test_guest_clock_skew.py

Exit 0 prints "GPT-CLOCK-SKEW TESTS PASS".
"""
from pathlib import Path
import json
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
sys.dont_write_bytecode = True
import guest_clock_skew as g  # noqa: E402

results = []


def check(name, ok, detail=''):
    results.append((name, ok))
    print(f'{"ok  " if ok else "FAIL"} {name}' + (f' -- {detail}' if detail and not ok else ''))


CONSOLE = (
    '[    0.000000] Booting Linux on physical CPU 0x0\r\n'
    '[    0.000000] sched_clock: 32 bits at 3000kHz\r\n'
    '[    1.652788] Switching to clocksource mxc_timer1\r\n'
    'noise line without timestamp\r\n'
    '[  100.534810] fec 2188000.ethernet eth0: registered PHC device 0\r\n'
    '[  100.758810] fec: Link is Up\r\n'
    'NAC_RT_NET_READY\r\n'
    'NAC_HMI_START_BEGIN\r\n'
    '[  105.084712] hrtimer: interrupt took 5632000 ns\r\n'
)

BENCH = {'markers': {'NAC_RT_NET_READY': 20.0, 'NAC_HMI_START_BEGIN': 20.5}}


def test_kernel_ts_parsing():
    check('kernel ts parses integer part', g.kernel_ts_of_line('[  100.534810] x') == 100.53481)
    check('kernel ts parses zero padding', g.kernel_ts_of_line('[    0.000000] x') == 0.0)
    check('plain line has no ts', g.kernel_ts_of_line('NAC_RT_NET_READY') is None)
    check('marker line only matches at line start',
          g.kernel_ts_of_line('x [    1.000000]') is None)


def test_series_and_marker_pairing():
    series = g.kernel_ts_series(CONSOLE)
    want = [0.0, 0.0, 1.652788, 100.53481, 100.75881, 105.084712]
    check('series keeps file order',
          len(series) == len(want) and
          all(abs(t - w) < 1e-6 for (_, t), w in zip(series, want)),
          repr([t for _, t in series]))
    anchor = g.marker_guest_ts(CONSOLE, 'NAC_RT_NET_READY')
    check('marker pairs to the nearest kernel-ts line', anchor is not None and
          abs(anchor[0] - 100.75881) < 1e-9, repr(anchor))
    check('marker pair reports the line index', anchor is not None and anchor[1] == 5,
          repr(anchor))
    check('missing marker yields None', g.marker_guest_ts(CONSOLE, 'NAC_NOT_THERE') is None)


def test_measure():
    got = g.measure(CONSOLE, BENCH, 'NAC_RT_NET_READY')
    check('ratio is guest ts over wall seconds',
          got is not None and abs(got[0] - 100.75881 / 20.0) < 1e-9, repr(got))
    check('unpaired wall seconds abort the measurement',
          g.measure(CONSOLE, {'markers': {'NAC_RT_NET_READY': None}},
                    'NAC_RT_NET_READY') is None)
    check('non-positive wall seconds abort the measurement',
          g.measure(CONSOLE, {'markers': {'NAC_RT_NET_READY': 0}}, 'NAC_RT_NET_READY') is None)


def test_cli_on_temp_fixtures():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        console = tmp / 'console.log'
        bench = tmp / 'bench.json'
        console.write_bytes(CONSOLE.encode())
        bench.write_text(json.dumps(BENCH))
        # sys.argv is read by argparse; exercise the real CLI end to end.
        argv = sys.argv
        try:
            sys.argv = ['guest_clock_skew.py', '--console', str(console),
                        '--bench', str(bench), '--json']
            rc = g.main()
        finally:
            sys.argv = argv
        check('CLI exits 0 on a measurable pair', rc == 0, f'rc={rc}')
        missing = tmp / 'nope.log'
        try:
            sys.argv = ['guest_clock_skew.py', '--console', str(missing),
                        '--bench', str(bench), '--json']
            rc = g.main()
        finally:
            sys.argv = argv
        check('CLI exits 2 on a missing console', rc == g.EXIT_INPUT, f'rc={rc}')


def test_main_module_runs():
    import subprocess
    proc = subprocess.run(
        [sys.executable, str(ROOT / 'tools' / 'guest_clock_skew.py'), '--help'],
        capture_output=True, text=True, timeout=30)
    check('--help exits 0', proc.returncode == 0, proc.stderr[:200])


def main():
    test_kernel_ts_parsing()
    test_series_and_marker_pairing()
    test_measure()
    test_cli_on_temp_fixtures()
    test_main_module_runs()
    failed = [name for name, ok in results if not ok]
    print(f'GPT-CLOCK-SKEW TESTS {"PASS" if not failed else "FAIL"} '
          f'({len(results) - len(failed)}/{len(results)})')
    return 1 if failed else 0


if __name__ == '__main__':
    raise SystemExit(main())
