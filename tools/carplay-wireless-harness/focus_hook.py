#!/usr/bin/env python3
"""Offline hook from carplay-wireless-harness probe evidence to FocusResponder.

`probe_live.py --json` and `readiness.py` emit the harness evidence.  This
hook maps that evidence onto `tools/carplay_focus_responder.py` without
opening a socket or a D-Bus connection:

* RTSP 401/403/407 (or WWW-Authenticate) is an authentication boundary: the
  responder freezes and refuses focus updates;
* RTSP 2xx marks the endpoint reachable but never implies authentication;
* absent/inconclusive evidence leaves the responder unchanged.

Use it either as a module from tests/drivers or offline from the CLI:

    python3 tools/carplay-wireless-harness/focus_hook.py \
        --probe evidence/run-1/probe.json --json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOLS = ROOT / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import carplay_focus_responder as focus  # noqa: E402


def load_probe(path):
    """Read probe evidence from a path ('-' for stdin) or return raw text."""
    if path == "-":
        return sys.stdin.read()
    return Path(path).read_text(encoding="utf-8")


def responder_from_probe(probe, *, device=focus.DEFAULT_DEVICE):
    """Return ``(responder, outcome)`` synchronized with probe evidence."""
    return focus.responder_from_harness_probe(probe, device=device)


def plan_from_probe(probe, *, device=focus.DEFAULT_DEVICE, focus_requests=()):
    """Build an offline JSON-able focus plan from harness probe evidence.

    ``focus_requests`` is an iterable of ``(kind, value)`` pairs to shape as
    D-Bus ``set<Kind>Focus`` calls when the responder is not blocked.  If the
    probe is at an auth boundary no calls are shaped at all.
    """
    responder, outcome = responder_from_probe(probe, device=device)
    plan = {
        "outcome": outcome,
        "state": responder.snapshot(),
        "calls": [],
    }
    if responder.is_blocked:
        return plan
    for kind, value in focus_requests:
        request = responder.request(kind, value)
        plan["calls"].append(request.to_dict())
    plan["state"] = responder.snapshot()
    return plan


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--probe", required=True,
                        help="probe_live JSON/text path, or '-' for stdin")
    parser.add_argument("--device", default=focus.DEFAULT_DEVICE)
    parser.add_argument("--focus", action="append", default=[],
                        metavar="KIND:VALUE",
                        help="shape a focus request when not blocked")
    parser.add_argument("--json", action="store_true",
                        help="emit JSON (always true for machine output)")
    parser.add_argument("--require-ready", action="store_true",
                        help="exit 3 when evidence stopped at auth boundary")
    args = parser.parse_args(argv)
    requests = []
    for item in args.focus:
        kind, sep, raw = item.partition(":")
        if not sep or not raw:
            parser.error("--focus expects KIND:VALUE")
        try:
            requests.append((kind, int(raw)))
        except ValueError:
            parser.error("--focus value must be an integer")
    probe = load_probe(args.probe)
    plan = plan_from_probe(probe, device=args.device, focus_requests=requests)
    print(json.dumps(plan, indent=2))
    if args.require_ready and plan["state"]["blocked"]:
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
