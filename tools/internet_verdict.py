#!/usr/bin/env python3
"""Emit the G6 Internet lane verdict file from a finished run directory.

WHY THIS EXISTS

tools/acceptance_aggregate.py judges G6 only from a lane verdict file
(``internet-verdict.json`` / ``verdict.json``, schema: ``verdict``,
``evidence``, ``console``) inside a directory whose name contains
``internet`` / ``internet-u1`` / ``wifi-mock``, and accepts a PASS only when
the cited console file carries all three of its markers:

    InternetHMIMain
    NAC_TILE_APP_LAUNCH tile=apps
    InternetDataService

No run has ever produced that file, so G6 can only ever read NOT-RUN there
(evidence/internet-app-dbus-2026-12-10-slot4 and the wave5-internet-* dirs
have summaries and console logs but no verdict file). This tool closes the
gap offline: it reads a finished run dir and writes the verdict file with
fail-closed semantics.

THE KNOB-NAME TRAP (checked 2026-12-12)

There is no ``NAC_RT_WIFI_MOCK`` anywhere in the tree. The WiFi mock switch
is ``NAC_WIFI_MOCK`` and it is forwarded VERBATIM by tools/qemu_rt3.py
(not ``NAC_RT_``-prefixed):

    host NAC_WIFI_MOCK=1 -> qemu_rt3 verbatim tuple
      -> emulator-rt/guest/services.d/40-nav-internet.sh nac_mock_wifi_mode()
      -> services.d/41-wifi-mock.sh preloads /tmp/nac/libNacWifiMock.so
      -> the .so owns com.contiautomotive.WIFI.MgrService (G6 mock)

Verify any name with: python3 tools/env_forwarding_audit.py NAC_WIFI_MOCK
(``NAC_MOCK_NET_WIFI_MOCK`` is the historic local knob and is NOT forwarded;
using it as an A/B control silently changes nothing - see
tests/test_wifi_control_mode.py).

ACCEPTANCE RULES (fail-closed)

The decisive readouts are exactly notes/wifi-mock-run-2026-12-07.md §7:

  PASS  needs ALL of, in the cited console file:
    - NAC_WIFI_MOCK_NAME_OWNED           (the mock owns the shipped triple)
    - >=1 NAC_WIFI_MOCK_CALL and >=1 NAC_WIFI_MOCK_REPLY out=a{sv}
    - the shipped client's acceptance line
      (sltGetStatusReplyReceived:emitting sgnGetStatus)
    - all three aggregator markers above
  FAIL  when the shipped client REJECTED a reply
    ("Can't get wifi status since dbus reply for GetStatus() is invalid"):
    the wire shape was wrong - a hard signal, never softened to no-claim.
  NO_CLAIM  anything else (per §7: "Anything less is no-claim with the run
    dir recorded"). A mock that answered but was never asked, or an app that
    opened without the Wi-Fi chain, is a NO_CLAIM, not a pass.

The mock-side markers may also come from guest-logs/nac-wifi-mock.log (the
launcher's tee target); the aggregator markers must be in the ONE cited
console file, so that file is chosen as the candidate holding all three.

No QEMU, no gate slot, no firmware touch: read-only over the run dir unless
--write is given, and --write never overwrites an existing verdict without
--force. Honesty invariants are always false in the written file.

Usage:
    python3 tools/internet_verdict.py <run-dir> [--write] [--force] [--json]
    python3 tools/internet_verdict.py <run-dir> --check   # exit 0 iff PASS

vehicle_tested=false, installable=false, installability_verified=false.
"""
import argparse
import gzip
import json
import sys
from pathlib import Path

# Aggregator contract (tools/acceptance_aggregate.py, g6 lane).
AGGREGATOR_MARKERS = (
    'InternetHMIMain',
    'NAC_TILE_APP_LAUNCH tile=apps',
    'InternetDataService',
)
VERDICT_NAME = 'internet-verdict.json'

# Mock / shipped-client markers (notes/wifi-mock-run-2026-12-07.md §4.2, §7).
MOCK_OWNED = 'NAC_WIFI_MOCK_NAME_OWNED'
MOCK_CALL = 'NAC_WIFI_MOCK_CALL'
MOCK_REPLY = 'NAC_WIFI_MOCK_REPLY'
CLIENT_ACCEPT = 'sltGetStatusReplyReceived:emitting sgnGetStatus'
CLIENT_REJECT = "Can't get wifi status since dbus reply for GetStatus() is invalid"

# Console candidates, most specific last-writer wins by order: the FIRST file
# that carries all aggregator markers is cited; otherwise the first that
# exists (so a FAIL/NO_CLAIM still cites something real). The exit dumps are
# the fallback for a guest that died before the final dump: the 2026-12-10
# slot4 run's only console with content was console-exit.log.gz while its
# console-final-end.log.gz was 0 bytes, so the run could never be judged.
CONSOLE_CANDIDATES = (
    'console.log',
    'console-apps.log',
    'console-final.log',
    'console-final-end.log',
    'console-exit.log',
    'console-guest-exit.log',
    'console-guest-exit-end.log',
    'console-apps.log.gz',
    'console-final.log.gz',
    'console-final-end.log.gz',
    'console-exit.log.gz',
)
# Extra places the launcher tees the mock's stderr (marker side only; never
# cited as the console - the aggregator's markers must be in the cited file).
MARKER_SIDECARS = (
    'guest-logs/nac-wifi-mock.log',
    'nac-wifi-mock.log',
)


def read_text(path: Path):
    """Text of a plain or .gz file, or None when unreadable.

    A truncated or 0-byte .gz raises EOFError, not OSError: unreadable is
    unreadable either way, and a verdict must never die on a bad sidecar.
    """
    try:
        if str(path).endswith('.gz'):
            with gzip.open(path, 'rt', errors='replace') as f:
                return f.read()
        return path.read_text(errors='replace')
    except (OSError, EOFError):
        return None


def read_run(run_dir: Path, console_name=None):
    """(cited console path or None, marker-side text, per-file texts).

    `console_name` (optional) is an explicit console dump name (e.g.
    ``console-stalled-end.log``): it is tried FIRST and is also the fallback
    citation, so a caller that knows which dump this run ended with is never
    defeated by the fixed candidate list. None keeps the canonical order.
    """
    names = list(CONSOLE_CANDIDATES)
    if console_name:
        if console_name in names:
            names.remove(console_name)
        names.insert(0, console_name)
    texts = {}
    for name in tuple(names) + MARKER_SIDECARS:
        p = run_dir / name
        if p.is_file():
            text = read_text(p)
            if text is not None:
                texts[name] = text
    cited = None
    for name in names:  # consoles only: the cited file must be a console
        text = texts.get(name)
        if text is not None and all(m in text for m in AGGREGATOR_MARKERS):
            cited = name
            break
    if cited is None:
        # Fall back to the first existing console, preferring one with
        # content: a 0-byte dump carries no fact, so the run's content-bearing
        # exit dump is the more informative honest citation.
        cited = (next((n for n in names if texts.get(n)), None)
                 or next((n for n in names if n in texts), None))
    sidecars = ''.join(texts.get(n, '') for n in MARKER_SIDECARS)
    return cited, sidecars, texts


def judge(run_dir: Path, console_name=None):
    """The verdict dict for one run directory (never writes anything)."""
    cited, sidecars, texts = read_run(run_dir, console_name)
    console_text = texts.get(cited, '') if cited else ''
    everything = console_text + sidecars

    checks = {
        'mock_owned': MOCK_OWNED in everything,
        'mock_call': MOCK_CALL in everything,
        'mock_reply': MOCK_REPLY in everything,
        'client_accepted': CLIENT_ACCEPT in everything,
        'client_rejected': CLIENT_REJECT in everything,
        'aggregator_markers': bool(cited) and all(
            m in console_text for m in AGGREGATOR_MARKERS),
    }
    missing = [k for k in ('mock_owned', 'mock_call', 'mock_reply',
                           'client_accepted', 'aggregator_markers')
               if not checks[k]]

    if checks['client_rejected']:
        verdict = 'FAIL'
        reason = ('shipped client rejected the GetStatus reply '
                  '(wrong shape or dict key); see wifi-mock-run-2026-12-07 §6')
    elif not missing:
        verdict = 'PASS'
        reason = 'mock owned, call+reply answered, shipped client accepted, all aggregator markers present'
    else:
        verdict = 'NO_CLAIM'
        reason = 'missing: %s' % ', '.join(missing)

    return {
        'kind': 'internet-verdict',
        'verdict': verdict,
        'evidence': str(run_dir),
        'console': str(run_dir / cited) if cited else '',
        'reason': reason,
        'checks': checks,
        'vehicle_tested': False,
        'installable': False,
        'installability_verified': False,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('run_dir', type=Path)
    ap.add_argument('--write', action='store_true',
                    help='write <run-dir>/internet-verdict.json')
    ap.add_argument('--force', action='store_true',
                    help='overwrite an existing verdict file')
    ap.add_argument('--json', action='store_true', dest='as_json',
                    help='print the verdict as JSON')
    ap.add_argument('--check', action='store_true',
                    help='exit 0 only when the verdict is PASS')
    args = ap.parse_args(argv)

    if not args.run_dir.is_dir():
        print('internet_verdict: not a directory: %s' % args.run_dir,
              file=sys.stderr)
        return 2
    verdict = judge(args.run_dir)

    if args.as_json:
        print(json.dumps(verdict, indent=2, sort_keys=True))
    else:
        print('%s: %s' % (verdict['verdict'], verdict['reason']))
        print('console: %s' % (verdict['console'] or '(none found)'))
        for k, v in sorted(verdict['checks'].items()):
            print('  %-18s %s' % (k, 'yes' if v else 'NO'))

    if args.write:
        out = args.run_dir / VERDICT_NAME
        if out.exists() and not args.force:
            print('internet_verdict: %s exists; use --force to overwrite'
                  % out, file=sys.stderr)
            return 2
        out.write_text(json.dumps(verdict, indent=2, sort_keys=True) + '\n')
        print('wrote %s' % out)

    if args.check:
        return 0 if verdict['verdict'] == 'PASS' else 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
