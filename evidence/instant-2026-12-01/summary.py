#!/usr/bin/env python3
"""Summarise the f3-instant-b7 runs: in-band park/release evidence at a glance.

Reads the instant-boot evidence JSONs (and the bridge marker counts from the
console log the harness keeps) and prints, per run, the exact facts the report
needs: did the stream channel answer (claim A), which release fired, how long
the restore took to a fresh frame and to input-ready, and - when it did not -
which link failed. Numbers are printed as recorded; nothing is inferred.
"""
import json
import sys
from pathlib import Path

EVIDENCE = Path(__file__).resolve().parent


def label_of(path):
    name = path.name
    return name[len('instant-'):-len('.json')]


def one(path):
    try:
        d = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        return [f'{path.name}: unreadable ({exc})']
    rel = d.get('stream_release') or {}
    inband = rel.get('inband') or {}
    phases = d.get('phases') or {}
    attempts = inband.get('attempts') or []
    answered = [a for a in attempts if a.get('answered')]
    releases = inband.get('releases') or []
    lines = [f'== {label_of(path)}',
             f'   reason={d.get("reason")}  claim={d.get("claim")}',
             f'   loadvm={d.get("loadvm")}  '
             f'savevm={(phases.get("savevm") or {}).get("seconds") if isinstance(phases.get("savevm"), dict) else phases.get("savevm")}',
             f'   first_frame={d.get("t_first_carousel_frame_s")}  '
             f'carousel={d.get("t_carousel_marker_s")}  '
             f'load_to_input_ready={d.get("load_to_input_ready_s")}  '
             f'within5s={d.get("within_5s_budget")}',
             f'   release_claim={d.get("release_claim")}',
             f'   cli attempts={len(attempts)} answered={len(answered)}'
             + (f' first_answer_t={answered[0]["t_s"]}s' if answered else ''),
             ]
    if answered:
        a = answered[0]['answer'] or {}
        lines.append(f'   bridge state: parked={a.get("parked")} '
                     f'park_wanted={a.get("park_wanted")} listen={a.get("listen_bound")} '
                     f'own_connects={a.get("own_connects")} tcp={a.get("tcp_state_name")}')
    unanswered = inband.get('conn_without_answer')
    if unanswered:
        lines.append(f'   connections accepted writes but answered none: {unanswered}')
    if releases:
        r = releases[-1]
        lines.append(f'   CLI release answered={r.get("answered")} t={r.get("t_s")}s '
                     f'state={(r.get("answer") or {})}')
    lines.append(f'   fade: release_mode={inband.get("release_mode")} '
                 f'carrier={rel.get("claim_carrier")} mode={rel.get("mode")}')
    sidecar = inband.get('sidecar') or []
    if sidecar:
        lines.append('   carrier samples: ' + ', '.join(
            f't={s["t"]}:stream={s["stream"]},probe={s["probe"]}' for s in sidecar[-4:]))
    probe = rel.get('probe') or {}
    if probe:
        lines.append(f'   probe fallback sent={probe.get("sent")} at '
                     f'{rel.get("t_probe_sent")}s')
    if rel.get('link_before_restore'):
        lines.append(f'   link before restore: {rel["link_before_restore"]}')
    return lines


def main(argv):
    paths = sorted(EVIDENCE.glob('instant-*.json'))
    if argv:
        paths = [p for p in paths if any(a in p.name for a in argv)]
    for p in paths:
        for line in one(p):
            print(line)
        print()
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
