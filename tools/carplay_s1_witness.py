#!/usr/bin/env python3
"""W-CARPLAY-S1 witness: stock-lane CarPlay service-ownership sweep.

W-CARPLAY-S1 (notes/re/carplay-emulator-plan-2026-12-10 section 5): observe,
with shipped binaries only, whether the D-Bus name
com.ovip.carplay.CarPlayQtService gains a live owner, which process has
libCarPlayQtService.so mapped, and what the CarPlayApplication's own log says
at the availability gate (the ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000 PCL key).

Evidence channels, both read-only:
  * the stock-lane boot console (stock_full_boot.py), whose NAC_FULLOS_*
    block from the shipped overlay's report.sh carries the app's liveness
    and its availability-gate log lines;
  * the CPS1_* sweep markers. The stock lane has no guest command channel
    (systemd owns the console; QEMU stdin is DEVNULL), so live mode delivers
    the sweep at image-build time: stock_full_boot.py packs SWEEP_SCRIPT plus
    a /run/nac-full/with-cps1 marker into the RAM-only overlay when
    NAC_FULLOS_CPS1_SWEEP=1 (set automatically below), and report.sh runs the
    sweep after its CarPlay direct-run block and before NAC_FULLOS_REPORT_DONE.
    The parser below reads the markers back from the same console;
    --print-sweep still prints the block for inspection.

Fail-closed verdict ladder: a claim ("service_owned") is made only when the
sweep completed (CPS1_DONE), the application was seen running, the ownership
probe ran, the availability-gate line was captured, AND the bus name has an
owner pid or libCarPlayQtService.so is mapped in a live process. Everything
else is a named no-claim, never a bare False.

Honesty flags are constants: vehicle_tested=false, installable=false,
installability_verified=false. snapshot=on only; QEMU only through
tools/qemu_gate.sh (this tool refuses to boot on its own).

Usage:
  NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=1 sh tools/qemu_gate.sh \
      python3 tools/carplay_s1_witness.py --out evidence/carplay-s1-<date> \
      --secs 1800
  python3 tools/carplay_s1_witness.py --self-test     # offline, 0 QEMU
  python3 tools/carplay_s1_witness.py --from-console c.log --out out/
  python3 tools/carplay_s1_witness.py --print-sweep
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

BUS_NAME = 'com.ovip.carplay.CarPlayQtService'
APP_BIN = '/usr/share/ovip/CarPlayApplication/CarPlayApplication'
UNIT = 'ovip-sys-conn-carplayapplication.service'
UNFOCUSED_TARGET = 'unfocussed.target'
LIB_SERVICE = 'libCarPlayQtService.so'
LIB_ADAPTOR = 'libCarPlayDBusSvcAdaptorPlugin.so'
PCL_KEY = 'ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000'

# The stock lane's own console markers (shipped overlay report.sh; read only).
DIRECT_RE = re.compile(
    r'^NAC_FULLOS_CARPLAY_DIRECT state=(\w+)(?: pid=(\d+))?\s*$')
LOG_BEGIN = 'NAC_FULLOS_CARPLAY_LOG_BEGIN'
LOG_END = 'NAC_FULLOS_CARPLAY_LOG_END'
GATE_DISABLED_LINE = 'CarPlay session is not enabled'

# CPS1_* markers. Every line stays <= ~80 columns: the emulated serial
# console wraps long lines, and a wrapped marker is an unparseable marker.
SWEEP_BEGIN = 'CPS1_BEGIN'
SWEEP_DONE = 'CPS1_DONE'

# The sweep: /proc, dbus-send and systemctl reads only, no writes. comm is
# matched with a prefix glob because the kernel truncates comm to 15 bytes
# ("CarPlayApplicat"); the library grep uses the stem so the .so suffix
# version does not matter.
SWEEP_SCRIPT = '''\
echo CPS1_BEGIN
for p in /proc/[0-9]*
do
  c=$(cat "$p/comm" 2>/dev/null)
  case "$c" in
    CarPlayApplicat*) echo "CPS1_APP ${p#/proc/}" ;;
  esac
  grep -q libCarPlayQtService "$p/maps" 2>/dev/null &&
    echo "CPS1_MAP ${p#/proc/} libCarPlayQtService.so"
  grep -q libCarPlayDBusSvcAdaptorPlugin "$p/maps" 2>/dev/null &&
    echo "CPS1_MAP ${p#/proc/} libCarPlayDBusSvcAdaptorPlugin.so"
done
m=org.freedesktop.DBus
i=org.freedesktop.DBus.GetConnectionUnixProcessID
l=org.freedesktop.DBus.ListNames
n=com.ovip.carplay.CarPlayQtService
o=$(dbus-send --system --print-reply --dest=$m / $i string:$n 2>/dev/null)
echo "CPS1_OWNER $(echo "$o" | sed -n 's/.*uint32 //p' | tr -d ' ')"
c=$(dbus-send --system --print-reply --dest=$m / $l 2>/dev/null |
  grep -c carplay)
echo "CPS1_NAMES $c"
echo "CPS1_UNIT $(systemctl is-active \\
  ovip-sys-conn-carplayapplication.service 2>/dev/null)"
echo "CPS1_UNFOC $(systemctl is-active unfocussed.target 2>/dev/null)"
echo "CPS1_I2C $(ls /dev 2>/dev/null | grep -c '^i2c')"
echo CPS1_DONE
'''


def sweep_install_commands() -> list:
    """Guest commands that stage the sweep in /tmp (RAM) and run it once.

    Nothing outside /tmp is written; the heredoc keeps the script verbatim.
    """
    lines = ['mkdir -p /tmp/nac',
             "cat > /tmp/nac/cps1-sweep.sh <<'CPS1EOF'"]
    lines.extend(SWEEP_SCRIPT.rstrip('\n').split('\n'))
    lines.append('CPS1EOF')
    lines.append('sh /tmp/nac/cps1-sweep.sh')
    return lines


# --------------------------------------------------------------------------
# Parsing (pure readers; every miss is a no-claim, never a bare False)
# --------------------------------------------------------------------------

def parse_sweep(text: str) -> dict:
    """Parse the CPS1_* markers out of console text."""
    out = {
        'begin_seen': False,
        'complete': False,
        'app_pids': [],
        'maps': [],
        'owner': None,
        'owner_seen': False,
        'names': None,
        'unit_state': None,
        'unfoc_state': None,
        'i2c': None,
    }
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith('CPS1_APP '):
            token = line[len('CPS1_APP '):].strip()
            if token.isdigit():
                out['app_pids'].append(int(token))
        elif line.startswith('CPS1_MAP '):
            parts = line[len('CPS1_MAP '):].split()
            if len(parts) == 2 and parts[0].isdigit():
                out['maps'].append({'pid': int(parts[0]), 'lib': parts[1]})
        elif line.startswith('CPS1_OWNER'):
            token = line[len('CPS1_OWNER'):].strip()
            out['owner_seen'] = True
            if token.isdigit():
                out['owner'] = int(token)
        elif line.startswith('CPS1_NAMES '):
            token = line[len('CPS1_NAMES '):].strip()
            if token.isdigit():
                out['names'] = int(token)
        elif line.startswith('CPS1_UNIT'):
            token = line[len('CPS1_UNIT'):].strip()
            if token:
                out['unit_state'] = token
        elif line.startswith('CPS1_UNFOC'):
            token = line[len('CPS1_UNFOC'):].strip()
            if token:
                out['unfoc_state'] = token
        elif line.startswith('CPS1_I2C '):
            token = line[len('CPS1_I2C '):].strip()
            if token.isdigit():
                out['i2c'] = int(token)
        elif line == SWEEP_BEGIN:
            out['begin_seen'] = True
        elif line == SWEEP_DONE:
            out['complete'] = True
    return out


def parse_stock_carplay(text: str) -> dict:
    """Parse the NAC_FULLOS_CARPLAY_* block of the stock-lane console."""
    out = {
        'direct_state': None,
        'direct_pid': None,
        'app_log': None,
        'app_log_lines': 0,
        'gate_disabled_line_seen': False,
    }
    for raw in text.splitlines():
        m = DIRECT_RE.match(raw.strip())
        if m:
            out['direct_state'] = m.group(1)
            if m.group(2):
                out['direct_pid'] = int(m.group(2))
    if LOG_BEGIN in text:
        begin = text.index(LOG_BEGIN) + len(LOG_BEGIN)
        end = text.find(LOG_END, begin)
        if end >= 0:
            out['app_log'] = text[begin:end]
            out['app_log_lines'] = len(out['app_log'].splitlines())
            out['gate_disabled_line_seen'] = GATE_DISABLED_LINE in out['app_log']
    return out


def merge_view(console_text: str) -> dict:
    """The merged view of one console, ready for verdict().

    The *_known / *_seen fields separate "the sweep answered no" from "the
    channel never ran": only positive evidence contributes to a claim.
    """
    sweep = parse_sweep(console_text)
    stock = parse_stock_carplay(console_text)
    app_running = bool(sweep['app_pids']) or stock['direct_state'] == 'alive'
    app_pid = (sweep['app_pids'][0] if sweep['app_pids']
               else stock['direct_pid'])
    owned = (sweep['owner'] is not None
             or any(m['lib'] == LIB_SERVICE for m in sweep['maps']))
    mapped_pids = sorted({m['pid'] for m in sweep['maps']
                          if m['lib'] == LIB_SERVICE})
    if stock['gate_disabled_line_seen']:
        gate, gate_line = 'closed', GATE_DISABLED_LINE
    elif stock['app_log'] is not None:
        # The log was captured but the disabled line is absent: the enabled
        # path's marker is not pinned, so this stays an observation, never an
        # "enabled" claim.
        gate, gate_line = 'open-unproven', None
    else:
        gate, gate_line = None, None
    copro_known = sweep['i2c'] is not None
    return {
        'sweep': sweep,
        'stock': stock,
        'app_running': app_running,
        'app_pid': app_pid,
        'owned': owned,
        'owner': sweep['owner'],
        'mapped_pids': mapped_pids,
        'dipo_gate': gate,
        'dipo_gate_line': gate_line,
        'dipo_key': PCL_KEY,
        'coprocessor': {
            'known': copro_known,
            'i2c_nodes': sweep['i2c'],
            'present': (sweep['i2c'] or 0) > 0 if copro_known else None,
        },
        'unit_state': sweep['unit_state'],
        'unit_known': sweep['unit_state'] is not None,
        'unfoc_state': sweep['unfoc_state'],
        'sweep_complete': sweep['complete'],
    }


# --------------------------------------------------------------------------
# Verdict (fail-closed)
# --------------------------------------------------------------------------

def verdict(view: dict) -> tuple:
    """(pass, reason). Every missing piece is a named no-claim."""
    if not view['sweep']['begin_seen'] and view['stock']['direct_state'] is None:
        return False, 'no_evidence'
    if not view['app_running']:
        return False, 'carplay_app_not_running'
    if not view['sweep']['begin_seen']:
        return False, 'sweep_not_run'
    if not view['sweep_complete']:
        return False, 'sweep_incomplete'
    if not view['sweep']['owner_seen']:
        return False, 'ownership_no_data'
    if view['dipo_gate_line'] is None:
        return False, 'dipo_gate_no_data'
    if view['owned']:
        return True, 'service_owned'
    return False, 'service_unowned'


# Honesty flags are constants; no code path may rewrite them.
HONESTY_FLAGS = {
    'vehicle_tested': False,
    'installable': False,
    'installability_verified': False,
}


def build_summary(view: dict, out_dir, meta: dict = None) -> dict:
    """The summary.json. Honesty flags are constants, never run-derived."""
    ok, reason = verdict(view)
    summary = {
        'lane': 'W-CARPLAY-S1',
        'pass': ok,
        'reason': reason,
        'snapshot': 'on',
        'gate': 'tools/qemu_gate.sh',
        'app_running': view['app_running'],
        'app_pid': view['app_pid'],
        'owned': view['owned'],
        'owner': view['owner'],
        'mapped_pids': view['mapped_pids'],
        'dipo_gate': view['dipo_gate'],
        'dipo_gate_line': view['dipo_gate_line'],
        'dipo_key': view['dipo_key'],
        'coprocessor': dict(view['coprocessor']),
        'unit_state': view['unit_state'],
        'unit_known': view['unit_known'],
        'unfoc_state': view['unfoc_state'],
        'sweep_complete': view['sweep_complete'],
        # Task-named aliases, kept in sync with the fields above.
        'carplay_app_running': view['app_running'],
        'carplay_qt_service_owned': view['owned'],
        'dipo_pcl_gate': {
            'key': view['dipo_key'],
            'value': view['dipo_gate'],
            'log_line': view['dipo_gate_line'],
        },
        'coprocessor_present': view['coprocessor']['present'],
    }
    summary.update(HONESTY_FLAGS)
    for key, value in (meta or {}).items():
        summary[key] = value
    summary['finished'] = time.strftime('%Y-%m-%dT%H:%M:%S')
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    (Path(out_dir) / 'summary.json').write_text(
        json.dumps(summary, indent=2, sort_keys=True) + '\n')
    return summary


def write_evidence(view: dict, out_dir, console_text: str = ''):
    """The witness-side extracts, verbatim, next to summary.json."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / 'markers-cps1.txt').write_text(
        ''.join(line + '\n' for line in console_text.splitlines()
                if line.strip().startswith('CPS1_')))
    (out_dir / 'carplay-app-log.txt').write_text(
        view['stock']['app_log'] or '')
    (out_dir / 'carplay-service-contract.txt').write_text(
        '\n'.join([
            f'bus_name={BUS_NAME}',
            f'app_binary={APP_BIN}',
            f'unit={UNIT}',
            f'unfocussed_target={UNFOCUSED_TARGET}',
            f'lib_service={LIB_SERVICE}',
            f'lib_adaptor={LIB_ADAPTOR}',
            f'pcl_key={PCL_KEY}',
            'expected_unit_state_in_stock_lane=not-in-unit-pack',
            'expected_coprocessor=absent',
        ]) + '\n')


# --------------------------------------------------------------------------
# Gate enforcement
# --------------------------------------------------------------------------

def gate_check(env: dict = None) -> tuple:
    """(ok, reason). This tool boots only under tools/qemu_gate.sh."""
    env = os.environ if env is None else env
    if env.get('NAC_QEMU_GATE_HELD') != '1':
        return False, 'not_under_gate'
    if env.get('NAC_QEMU_SNAPSHOT') not in (None, '', 'on'):
        return False, 'snapshot_off'
    return True, 'ok'


# --------------------------------------------------------------------------
# Live mode: one stock-lane boot through the gate, then parse its console
# --------------------------------------------------------------------------

def live_child_env(environ: dict = None) -> dict:
    """The environment the live stock_full_boot child receives.

    Live mode arms the sweep automatically: NAC_FULLOS_CPS1_SWEEP=1 makes
    stock_full_boot.build_image() pack SWEEP_SCRIPT + the /run/nac-full/
    with-cps1 marker into the RAM-only overlay, and report.sh runs the sweep
    before NAC_FULLOS_REPORT_DONE. An explicit caller value wins, so
    NAC_FULLOS_CPS1_SWEEP=0 reproduces the old sweep-less boot (which then
    fails closed with sweep_not_run).
    """
    env = dict(os.environ if environ is None else environ)
    env.setdefault('NAC_FULLOS_CPS1_SWEEP', '1')
    return env


def run_live(out_dir, secs: float, live: bool) -> int:
    ok, reason = gate_check()
    if not ok:
        print(f'CPS1_GATE refused: {reason}')
        print('run me as: NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=1 '
              'sh tools/qemu_gate.sh python3 tools/carplay_s1_witness.py '
              '--out <dir> --secs <N>')
        return 2
    child_env = live_child_env()
    print(f"CPS1_DELIVERY sweep=NAC_FULLOS_CPS1_SWEEP="
          f"{child_env['NAC_FULLOS_CPS1_SWEEP']} "
          f"mechanism=build-time-overlay/report.sh", flush=True)
    boot_dir = Path(out_dir) / 'boot'
    cmd = [sys.executable, str(ROOT / 'tools' / 'stock_full_boot.py'),
           '--with-display', '--evidence', str(boot_dir),
           '--timeout', str(max(60, int(secs)))]
    if os.environ.get('CPS1_SKIP_BUILD') == '1':
        cmd.append('--skip-build')
    if live:
        cmd.append('--live')
    print('CPS1_BOOT ' + ' '.join(cmd), flush=True)
    started = time.monotonic()
    proc = subprocess.run(cmd, cwd=str(ROOT), env=child_env)
    console = boot_dir / 'console.log'
    if not console.is_file():
        print('CPS1_BOOT no console.log produced', flush=True)
        return 1
    text = console.read_text(errors='replace')
    view = merge_view(text)
    write_evidence(view, out_dir, text)
    summary = build_summary(view, out_dir, meta={
        'boot_rc': proc.returncode,
        'boot_seconds': round(time.monotonic() - started, 1),
        'boot_console': str(console),
        'sweep_delivery': child_env['NAC_FULLOS_CPS1_SWEEP'] == '1'
        and 'stock-lane-image (nac-full/scripts/cps1-sweep.sh via report.sh)'
        or 'disabled (NAC_FULLOS_CPS1_SWEEP=0)',
    })
    print('CPS1_SUMMARY ' + json.dumps(summary, sort_keys=True), flush=True)
    return 0 if summary['pass'] else 1


def run_from_console(console_path, out_dir) -> int:
    """Analyze an existing console log (no QEMU)."""
    text = Path(console_path).read_text(errors='replace')
    view = merge_view(text)
    write_evidence(view, out_dir, text)
    summary = build_summary(view, out_dir, meta={'source': str(console_path)})
    print('CPS1_SUMMARY ' + json.dumps(summary, sort_keys=True), flush=True)
    return 0 if summary['pass'] else 1


# --------------------------------------------------------------------------
# Self-test: synthetic console shapes, zero QEMU
# --------------------------------------------------------------------------

def synth_console(owned: bool = True, mapped: bool = True,
                  alive: bool = True, gate: bool = True,
                  complete: bool = True, begin: bool = True) -> str:
    """A synthetic stock-lane console with CPS1 markers."""
    lines = ['NAC_FULLOS_CARPLAY_GUARD env=[none] shim=none']
    if alive:
        lines.append('NAC_FULLOS_CARPLAY_DIRECT state=alive pid=316')
    else:
        lines.append('NAC_FULLOS_CARPLAY_DIRECT state=exited rc=1')
    lines.append('NAC_FULLOS_CARPLAY_LOG_BEGIN')
    lines.append('Time has been changed')
    if gate:
        lines.append(GATE_DISABLED_LINE)
    lines += ['NAC_FULLOS_CARPLAY_LOG_END']
    if begin:
        lines.append(SWEEP_BEGIN)
        if alive:
            lines.append('CPS1_APP 316')
        if mapped:
            lines.append('CPS1_MAP 316 libCarPlayQtService.so')
            lines.append('CPS1_MAP 316 libCarPlayDBusSvcAdaptorPlugin.so')
        lines.append('CPS1_OWNER 316' if owned else 'CPS1_OWNER none')
        lines.append('CPS1_NAMES 1')
        lines.append('CPS1_UNIT inactive')
        lines.append('CPS1_UNFOC inactive')
        lines.append('CPS1_I2C 0')
        if complete:
            lines.append(SWEEP_DONE)
    return '\n'.join(lines) + '\n'


def run_self_test(verbose: bool = True) -> int:
    checks = []

    def check(cond: bool, msg: str):
        if cond is False:
            raise AssertionError('CPS1_SELF_TEST FAIL: ' + msg)
        checks.append(msg)
        if verbose:
            print('PASS ' + msg, flush=True)

    def mutated(**kw):
        return verdict(merge_view(synth_console(**kw)))

    ok, reason = verdict(merge_view(synth_console()))
    check(ok and reason == 'service_owned', 'owned sweep passes')

    ok, reason = mutated(owned=False)
    check(ok and reason == 'service_owned',
          'owner absent but service lib mapped still owns (plan OR-rule)')
    ok, reason = mutated(owned=False, mapped=False)
    check(not ok and reason == 'service_unowned', 'unmapped lib fails closed')
    ok, reason = mutated(complete=False)
    check(not ok and reason == 'sweep_incomplete',
          'truncated sweep fails closed')
    ok, reason = mutated(alive=False)
    check(not ok and reason == 'carplay_app_not_running',
          'exited app fails closed')
    ok, reason = mutated(gate=False)
    check(not ok and reason == 'dipo_gate_no_data',
          'missing availability-gate line fails closed')
    ok, reason = mutated(begin=False)
    check(not ok and reason == 'sweep_not_run',
          'stock markers without the sweep stay a no-claim')
    ok, reason = verdict(merge_view(''))
    check(not ok and reason == 'no_evidence', 'empty console fails closed')
    ok, reason = verdict(merge_view('CPS1_BEGIN\nCPS1_APP 316\n'))
    check(not ok and reason == 'sweep_incomplete',
          'half-delivered sweep fails closed')

    view = merge_view(synth_console())
    check(view['dipo_gate'] == 'closed'
          and view['dipo_gate_line'] == GATE_DISABLED_LINE,
          'shipped availability-gate line reads closed')
    view = merge_view(synth_console(gate=False))
    check(view['dipo_gate'] == 'open-unproven'
          and view['dipo_gate_line'] is None,
          'missing gate line stays an observation, never "enabled"')
    check(view['sweep']['names'] == 1, 'carplay name count parsed')
    check(view['unit_state'] == 'inactive', 'unit state parsed')
    check(view['unfoc_state'] == 'inactive', 'unfocussed-target state parsed')

    view = merge_view(synth_console())
    check(view['coprocessor'] == {'known': True, 'i2c_nodes': 0,
                                  'present': False},
          'absent coprocessor recorded for the record')
    view = merge_view('CPS1_BEGIN\nCPS1_DONE\n')
    check(view['coprocessor']['present'] is None,
          'coprocessor without sweep data is a no-claim')

    import tempfile
    for owned_flag in (True, False):
        view = merge_view(synth_console(owned=owned_flag, mapped=owned_flag))
        summary = build_summary(view, tempfile.mkdtemp(prefix='cps1-selftest-'))
        check(summary['vehicle_tested'] is False
              and summary['installable'] is False
              and summary['installability_verified'] is False,
              'honesty flags stay false')
        check(summary['carplay_app_running'] is True
              and summary['carplay_qt_service_owned'] is owned_flag,
              'task-named markers track the parsed view')
        check(summary['dipo_pcl_gate']['key'] == PCL_KEY
              and summary['coprocessor_present'] is False,
              'dipo_pcl_gate and coprocessor_present recorded')
        check(summary['snapshot'] == 'on'
              and summary['gate'] == 'tools/qemu_gate.sh',
              'summary pins snapshot=on and the gate')

    ok, why = gate_check({})
    check(not ok and why == 'not_under_gate', 'refused outside the gate')
    ok, why = gate_check({'NAC_QEMU_GATE_HELD': '1'})
    check(ok and why == 'ok', 'accepted under the gate')
    ok, why = gate_check({'NAC_QEMU_GATE_HELD': '1',
                          'NAC_QEMU_SNAPSHOT': 'off'})
    check(not ok and why == 'snapshot_off', 'snapshot=off refused')

    lines = sweep_install_commands()
    check(all(len(l) <= 80 for l in lines), 'sweep lines fit ~80 columns')
    body = SWEEP_SCRIPT.replace('2>/dev/null', '')
    for bad in ('>', 'rm ', 'mv ', 'dd ', 'mkfs', 'tee '):
        check(bad not in body, f'sweep body is read-only (no {bad!r})')
    check(lines[-1] == 'sh /tmp/nac/cps1-sweep.sh',
          'sweep stages into /tmp only and runs once')

    env = live_child_env({})
    check(env['NAC_FULLOS_CPS1_SWEEP'] == '1',
          'live mode arms the CPS1 sweep by default')
    env = live_child_env({'NAC_FULLOS_CPS1_SWEEP': '0'})
    check(env['NAC_FULLOS_CPS1_SWEEP'] == '0',
          'an explicit NAC_FULLOS_CPS1_SWEEP=0 is preserved')
    env = live_child_env({'NAC_FULLOS_CPS1_SWEEP': 'x'})
    check(env['NAC_FULLOS_CPS1_SWEEP'] == 'x',
          'an invalid NAC_FULLOS_CPS1_SWEEP is forwarded to fail the build')

    report = (ROOT / 'emulator-rt' / 'guest' / 'stock-overlay' /
              'report.sh').read_text()
    check('/run/nac-full/with-cps1' in report
          and '/run/nac-full/cps1-sweep.sh' in report,
          'report.sh runs the packed CPS1 sweep (with-cps1 gate)')
    check(report.index('/run/nac-full/with-cps1')
          < report.index('echo "NAC_FULLOS_REPORT_DONE"'),
          'the CPS1 sweep precedes NAC_FULLOS_REPORT_DONE (host stops there)')

    print(f'CPS1_SELF_TEST PASS ({len(checks)} checks, 0 QEMU)')
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', help='evidence directory')
    ap.add_argument('--secs', type=float, default=1800.0,
                    help='boot budget passed to stock_full_boot (default 1800)')
    ap.add_argument('--live', action='store_true',
                    help='echo the stock-lane console while it runs')
    ap.add_argument('--from-console',
                    help='analyze an existing console log (no QEMU)')
    ap.add_argument('--print-sweep', action='store_true',
                    help='print the guest CPS1 sweep block and exit')
    ap.add_argument('--self-test', action='store_true',
                    help='synthetic console shapes, zero QEMU')
    args = ap.parse_args()
    if args.self_test:
        return run_self_test()
    if args.print_sweep:
        print('\n'.join(sweep_install_commands()), end='')
        return 0
    if args.from_console:
        if not args.out:
            ap.error('--from-console needs --out')
        return run_from_console(args.from_console, args.out)
    if not args.out:
        ap.error('--out is required (or use --self-test / --print-sweep)')
    return run_live(args.out, args.secs, args.live)


if __name__ == '__main__':
    sys.exit(main())
