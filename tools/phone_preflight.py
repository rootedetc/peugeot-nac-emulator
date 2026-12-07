#!/usr/bin/env python3
"""Phone lane (D6) preflight: fail the run LOUDLY when the knobs never arrived.

Why this file exists (phone run13, 2026-12-07): the run passed
``NAC_TILE_PHONE_MODE=paired`` and the fixture knobs on the host, the guest
never saw any of them (``qemu_rt3`` had no forward for them and
``hmi-start.sh`` wrote the diag switch file from its own private key list), so
``nac-tile-apps.sh`` read ``mode=off``, started no stand-in, and the whole run
ended ``NO_DATA``. Nothing in the harness distinguished

  * "the fixture never armed"           -> harness/plumbing, not a phone fact
  * "the fixture armed, probe said 4"   -> a real TelephonyService fact

from each other: the deliverable was a no-claim that said nothing about D6.
The preflight below is that missing distinction. It reads ONLY guest-origin
records and returns non-zero when an asked-for fixture did not arrive, so the
run stops with a named cause instead of a silent NO_DATA.

Inputs (all produced inside the guest, never by the host):

  * the entry-line echo probes ``NAC_DIAG_EXPORT_OK_<NAME>=<value>`` that
    ``qemu_rt3.send_guest_entry`` writes for every preamble name, and
  * ``NAC_TILE_PHONE_PROVIDER_ARMED arm=0|1 mode=<m> reason=<why> rc=<n>``
    from ``start_phone_stack`` (cconsole'd, so it survives the RAM-log
    redirection), plus the failure lines it guards.

Usage (after the boot, before trusting any report):

    python3 tools/phone_preflight.py <evidence-dir|log> [--mode paired]

Exit 0 only when every asked-for knob is echoed with the expected value AND the
launcher reports ``arm=1``. Exit 1 with one line per missing fact otherwise.
``--self-test`` runs the offline cases; it never boots anything.

vehicle_tested=false, installable=false. Nothing here is a runtime claim: the
module only classifies evidence that a real run would have to produce.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# Knobs the phone lane asks for, with the value the run intends. Each one must
# be echoed by the guest (entry-line proof) for the fixture to be "asked for".
EXPECTED = {
    'NAC_TILE_PHONE_MODE': 'paired',
    'NAC_TILE_PHONE_KEY_PROBE': '1',
    'NAC_PHONE_MOCK_DEVICE_CONNECTION': '2',
}

ECHO_RE = re.compile(
    r'NAC_DIAG_EXPORT_OK_(?P<name>[A-Z][A-Z0-9_]*)=(?P<value>[^\s]*)')
ARMED_RE = re.compile(
    r'NAC_TILE_PHONE_PROVIDER_ARMED\s+arm=(?P<arm>\d)\s+mode=(?P<mode>\S*)'
    r'\s+reason=(?P<reason>\S*)\s+rc=(?P<rc>-?\d+)')
ENV_RE = re.compile(
    r'NAC_PHONE_PROVIDER_ENV\s+mode=(?P<mode>\S*)\s+diagenv=(?P<diag>\S*)')
BAD = (
    'NAC_TILE_PHONE_PROVIDER_NOT_ARMED',
    'NAC_TILE_APP_START_FAIL tile=phone',
    'NAC_RT_TILE_DIAG_ENV_WRITE_FAILED',
    'NAC_PHONE_PROVIDER_BAD_MODE',
    'NAC_PHONE_PROVIDER_MISSING',
    'NAC_PHONE_PROVIDER_TIMEOUT',
    'NAC_PHONE_PROVIDER_BUSY',
)


def read_log(path: Path) -> str:
    if path.is_dir():
        parts = []
        for name in ('console-final-end.log', 'console.log',
                     'console-final.log'):
            candidate = path / name
            if candidate.is_file():
                parts.append(candidate.read_text(errors='replace'))
        if not parts:
            for candidate in sorted(path.glob('console*.log')):
                parts.append(candidate.read_text(errors='replace'))
        return '\n'.join(parts)
    return path.read_text(errors='replace')


def echoes(text: str) -> dict[str, str]:
    """Every ``NAC_DIAG_EXPORT_OK_<NAME>=<value>`` the guest printed.

    The LAST occurrence wins: a retried entry re-proves the same names.
    """
    found: dict[str, str] = {}
    for m in ECHO_RE.finditer(text):
        found[m.group('name')] = m.group('value')
    return found


def preflight(text: str, expected: dict[str, str] | None = None,
              *, mode: str | None = None) -> dict:
    """Classify one run's guest evidence. Never raises on absent records."""
    want_mode = mode or (expected or {}).get('NAC_TILE_PHONE_MODE', 'paired')
    expected = dict(EXPECTED if expected is None else expected)
    # The mode the caller asked for decides the expected fixture: an explicit
    # `off` lane asks for the historic stack, so "not armed" is correct there
    # (and only there).
    expected['NAC_TILE_PHONE_MODE'] = want_mode
    got = echoes(text)
    problems: list[dict] = []

    # 1. Every asked-for knob must have been echoed BY THE GUEST with its
    #    intended value. A missing echo means the entry line or the preamble
    #    lost it; a wrong value means something rewrote it.
    for name, want in expected.items():
        have = got.get(name)
        if have is None:
            problems.append({
                'check': 'knob_not_in_guest', 'name': name, 'want': want,
                'why': 'no NAC_DIAG_EXPORT_OK_ echo for this name; the knob '
                       'never reached the guest shell'})
        elif want and have != want:
            problems.append({
                'check': 'knob_value_mismatch', 'name': name, 'want': want,
                'have': have,
                'why': 'the guest echoed a different value than the run asked'})

    # 2. The diag switch file must exist in the guest (launcher reads it).
    env = ENV_RE.search(text)
    if env is None:
        problems.append({
            'check': 'provider_env_missing',
            'why': 'no NAC_PHONE_PROVIDER_ENV line: start_phone_provider '
                   'never ran (the launcher did not reach the phone stack)'})
    elif env.group('diag') != 'present':
        problems.append({
            'check': 'diag_env_absent', 'diagenv': env.group('diag'),
            'why': 'the launcher read the diag env with NO switch file: every '
                   'knob falls back to its default (off)'})

    # 3. The launcher must report the arm attempt, and it must have succeeded.
    armed = ARMED_RE.search(text)
    if armed is None:
        problems.append({
            'check': 'provider_armed_missing',
            'why': 'no NAC_TILE_PHONE_PROVIDER_ARMED line: the phone stack '
                   'never reported whether the fixture was launched'})
    elif armed.group('arm') != '1':
        if want_mode == 'off':
            # Nothing was asked for: correct, not a failure.
            pass
        else:
            problems.append({
                'check': 'provider_not_armed', 'mode': armed.group('mode'),
                'reason': armed.group('reason'), 'rc': armed.group('rc'),
                'why': 'the fixture was asked for and did not arm'})
    elif armed.group('mode') != want_mode:
        problems.append({
            'check': 'provider_mode_mismatch', 'want': want_mode,
            'have': armed.group('mode'),
            'why': 'the launcher armed a different fixture than the run asked'})

    # 4. Those are the loud markers the launcher emits on its own failures;
    #    any of them is a named cause rather than a timeout.
    for token in BAD:
        if token in text:
            problems.append({'check': 'failure_marker', 'marker': token,
                             'why': 'the guest reported this failure directly'})

    return {
        'ok': not problems,
        'expected': expected,
        'echoed': {k: got.get(k) for k in expected},
        'problems': problems,
    }


def self_test(verbose: bool = True) -> int:
    checks = 0

    def ok(cond, message):
        nonlocal checks
        if not cond:
            raise AssertionError('PHONE PREFLIGHT SELF-TEST FAIL: ' + message)
        checks += 1
        if verbose:
            print('PASS ' + message)

    good_echo = ('NAC_DIAG_EXPORT_OK_NAC_TILE_PHONE_MODE=paired\n'
                 'NAC_DIAG_EXPORT_OK_NAC_TILE_PHONE_KEY_PROBE=1\n'
                 'NAC_DIAG_EXPORT_OK_NAC_PHONE_MOCK_DEVICE_CONNECTION=2\n')
    good_arm = ('NAC_PHONE_PROVIDER_ENV mode=paired diagenv=present\n'
                'NAC_TILE_PHONE_PROVIDER_ARMED arm=1 mode=paired reason=armed rc=0\n')

    rep = preflight(good_echo + good_arm)
    ok(rep['ok'] and not rep['problems'], 'complete evidence passes')
    ok(rep['echoed']['NAC_TILE_PHONE_MODE'] == 'paired',
       'echo map carries the mode')

    # The run13 signature: knobs never reached the guest.
    run13 = ('NAC_PHONE_PROVIDER_ENV mode=off diagenv=present\n'
             'NAC_PHONE_PROVIDER_OFF mode=off\n'
             'NAC_TILE_PHONE_PROVIDER_ARMED arm=0 mode=off reason=disabled rc=0\n')
    rep = preflight(run13)
    checks_seen = {p['check'] for p in rep['problems']}
    ok(not rep['ok'], 'run13 signature is rejected')
    ok('knob_not_in_guest' in checks_seen, 'run13: knobs flagged as absent')
    ok('provider_not_armed' in checks_seen,
       'run13: asked-for mode off is NOT accepted as success')

    # Asked for paired, armed nothing, with the launcher's own failure line.
    rep = preflight(good_echo +
                    'NAC_TILE_PHONE_PROVIDER_ARMED arm=0 mode=paired '
                    'reason=provider_failed_rc1 rc=1\n'
                    'NAC_TILE_PHONE_PROVIDER_NOT_ARMED mode=paired no_probe=1\n')
    ok(not rep['ok'], 'failed arm is rejected')
    ok(any(p.get('reason') == 'provider_failed_rc1' for p in rep['problems']),
       'failed arm names the launcher reason')
    ok(any(p.get('marker', '').startswith(
        'NAC_TILE_PHONE_PROVIDER_NOT_ARMED') for p in rep['problems']),
       'failed arm surfaces the loud marker')

    # A knob echoed with the wrong value.
    rep = preflight(good_echo.replace('_MODE=paired', '_MODE=no-phone') + good_arm)
    ok(any(p['check'] == 'knob_value_mismatch' for p in rep['problems']),
       'wrong echoed value is rejected')

    # No switch file in the guest.
    rep = preflight(good_echo +
                    'NAC_PHONE_PROVIDER_ENV mode=paired diagenv=absent\n'
                    'NAC_TILE_PHONE_PROVIDER_ARMED arm=1 mode=paired '
                    'reason=armed rc=0\n')
    ok(any(p['check'] == 'diag_env_absent' for p in rep['problems']),
       'absent diag switch file is rejected')

    # Deliberate off lane: not armed is correct and must pass.
    rep = preflight(
        'NAC_DIAG_EXPORT_OK_NAC_TILE_PHONE_MODE=off\n'
        'NAC_DIAG_EXPORT_OK_NAC_TILE_PHONE_KEY_PROBE=0\n'
        'NAC_DIAG_EXPORT_OK_NAC_PHONE_MOCK_DEVICE_CONNECTION=2\n'
        'NAC_PHONE_PROVIDER_ENV mode=off diagenv=present\n'
        'NAC_TILE_PHONE_PROVIDER_ARMED arm=0 mode=off reason=disabled rc=0\n',
        expected={'NAC_TILE_PHONE_MODE': 'off',
                  'NAC_TILE_PHONE_KEY_PROBE': '0',
                  'NAC_PHONE_MOCK_DEVICE_CONNECTION': '2'},
        mode='off')
    ok(rep['ok'], 'explicit off lane passes (nothing was asked for)')

    # No launcher record at all (the launcher never ran).
    rep = preflight(good_echo)
    ok(any(p['check'] == 'provider_env_missing' for p in rep['problems']),
       'missing launcher records are named')

    print(f'PHONE_PREFLIGHT_SELF_TEST PASS checks={checks}')
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('evidence', nargs='?', type=Path,
                    help='evidence dir or console log of one phone run')
    ap.add_argument('--mode', default=None,
                    help='fixture the run asked for (default: paired)')
    ap.add_argument('--out', type=Path, help='write the JSON report here')
    ap.add_argument('--self-test', action='store_true',
                    help='run the offline cases (no boot, no run)')
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if a.evidence is None:
        ap.error('give an evidence dir/log or --self-test')
    report = preflight(read_log(a.evidence), mode=a.mode)
    report['evidence'] = str(a.evidence)
    out = json.dumps(report, indent=2, sort_keys=True) + '\n'
    if a.out:
        a.out.write_text(out)
    print(out, end='')
    if not report['ok']:
        for p in report['problems']:
            print('PHONE_PREFLIGHT_FAIL ' + p['check'] + ': ' + p['why'],
                  file=sys.stderr)
    return 0 if report['ok'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
