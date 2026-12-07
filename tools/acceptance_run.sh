#!/bin/sh
# Reproducible acceptance run (GOALS.md D9) for the six-tile / full-OS witnesses.
#
# One command takes a witness through the QEMU gate with a pinned slot, light
# guest settings, and a dedicated evidence dir, then prints a per-tile
# PASS / NO-CLAIM table read from the witness's own summary.json.
#
# Usage:
#   sh tools/acceptance_run.sh --dry-run [options]     # print env+cmd only, start nothing
#   sh tools/acceptance_run.sh [options]               # one gated run
#
# Options:
#   --witness six_tile|full_os   witness script (default six_tile)
#   --slot N                     NAC_QEMU_SLOT_PREF pin, 1..10 (default 9, clear of
#                                the runtime lanes on 1..8)
#   --tag TAG                    evidence tag (default: UTC HHMMSS)
#   --tiles a,b,c                SIX_TILES for six_tile (default: all six)
#   --deadline SECS              SIX_DEADLINE for six_tile (default 2400)
#   --mem 512M|1G                guest RAM (default 512M; light under multi-slot)
#   -- KEY=VAL ...                extra env passed through verbatim
#
# Examples:
#   sh tools/acceptance_run.sh --dry-run --slot 9 --tag smoke
#   SIX_HOME_TRACE=1 sh tools/acceptance_run.sh --witness six_tile --slot 9 --tag run1
#
# Honesty: PASS here means only what the witness summary says (per-tile
# open=true + home=true under the counted stock 0x20 HOME rule). Anything else
# is printed NO-CLAIM. vehicle_tested=false, installable=false. Normal lanes
# boot snapshot=on; no firmware/NAND/eMMC/SWL bytes are written; the slot lock
# and QEMU are released when the gate exits.
set -eu

cd "$(dirname "$0")/.."

WITNESS=six_tile
SLOT=9
TAG=$(date -u +%H%M%S)
TILES=
DEADLINE=2400
MEM=512M
DRY=0
EXTRA=

while [ $# -gt 0 ]; do
    case "$1" in
        --dry-run) DRY=1 ;;
        --witness) WITNESS=${2:?}; shift ;;
        --slot) SLOT=${2:?}; shift ;;
        --tag) TAG=${2:?}; shift ;;
        --tiles) TILES=${2:?}; shift ;;
        --deadline) DEADLINE=${2:?}; shift ;;
        --mem) MEM=${2:?}; shift ;;
        --) shift; while [ $# -gt 0 ]; do EXTRA="$EXTRA $1"; shift; done; break ;;
        *) echo "acceptance_run: unknown arg $1" >&2; exit 2 ;;
    esac
    shift
done

case "$SLOT" in ''|*[!0-9]*) echo "bad slot" >&2; exit 2 ;; esac
[ "$SLOT" -ge 1 ] && [ "$SLOT" -le 10 ] || { echo "slot must be 1..10" >&2; exit 2; }
case "$WITNESS" in six_tile|full_os) ;; *) echo "bad witness" >&2; exit 2 ;; esac
SCRIPT="tools/${WITNESS}_witness.py"
[ -f "$SCRIPT" ] || { echo "missing $SCRIPT" >&2; exit 2; }

DATE=$(date -u +%Y-%m-%d)
EV="$PWD/evidence/acceptance-$DATE-$TAG"
mkdir -p "$EV"

# Env matrix: one place defines the lane (D9 reproducibility). Ports shift by
# 100*(slot-1) inside the witnesses via tools/qemu_slots.py (MAX_SLOT=10).
set -- \
    NAC_QEMU_SLOTS=10 \
    NAC_QEMU_SLOT_PREF="$SLOT" \
    NAC_RT_STREAM_PARK=0 \
    NAC_RT_SMP=1 \
    NAC_RT_MEM="$MEM" \
    SIX_EVIDENCE="$EV"
[ -n "$TILES" ] && set -- "$@" SIX_TILES="$TILES"
[ "$WITNESS" = six_tile ] && set -- "$@" SIX_DEADLINE="$DEADLINE"
# shellcheck disable=SC2086
[ -n "$EXTRA" ] && set -- "$@" $EXTRA

# Record the exact environment (one KEY=VAL per line, unexpanded) + command.
{
    echo "date=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "branch=$(git rev-parse --abbrev-ref HEAD)"
    echo "head=$(git rev-parse HEAD)"
    echo "witness=$WITNESS slot=$SLOT tag=$TAG mem=$MEM"
    echo "evidence=$EV"
    echo "env:"
    for item in "$@"; do printf '  %s\n' "$item"; done
    printf 'cmd: sh tools/qemu_gate.sh python3 -u %s\n' "$SCRIPT"
} >"$EV/command.txt"

if [ "$DRY" = 1 ]; then
    echo "DRY-RUN witness=$WITNESS slot=$SLOT evidence=$EV"
    cat "$EV/command.txt"
    echo "DRY-RUN: nothing started; no QEMU, no gate lock taken."
    exit 0
fi

if [ "$WITNESS" = full_os ]; then
    set -- "$@" "--evidence" "$EV"
fi

rc=0
# shellcheck disable=SC2086
env "$@" sh tools/qemu_gate.sh python3 -u "$SCRIPT" \
    >"$EV/runner.log" 2>&1 || rc=$?

echo "witness_rc=$rc" | tee -a "$EV/runner.log"

# Per-tile table from the witness's own summary (fail-closed: anything not
# open=true AND home=true is NO-CLAIM, never silently passed).
python3 - "$EV" <<'PYEOF' >>"$EV/summary-table.txt" 2>&1 || true
import json, sys
from pathlib import Path
ev = Path(sys.argv[1])
p = ev / 'summary.json'
if not p.is_file():
    print('NO-CLAIM summary.json missing in %s' % ev)
    raise SystemExit(0)
s = json.loads(p.read_text())
print('ACCEPTANCE TABLE evidence=%s witness_pass=%s vehicle_tested=%s installable=%s'
      % (s.get('evidence', ev), s.get('pass'), s.get('vehicle_tested'), s.get('installable')))
detail = s.get('detail') or {}
for tile in s.get('tiles') or []:
    d = detail.get(tile) or {}
    ok = bool(d.get('open')) and bool(d.get('home'))
    verdict = 'PASS' if ok else 'NO-CLAIM'
    reason = '' if ok else ('open=%s home=%s errors=%s'
                            % (d.get('open'), d.get('home'), d.get('errors')))
    print('TILE %-8s open=%s home=%s pixels=%s verdict=%s %s'
          % (tile, d.get('open'), d.get('home'), d.get('pixels'), verdict, reason))
if s.get('no_claim'):
    print('RUN NO-CLAIM tag=%s' % s.get('tag'))
PYEOF
cat "$EV/summary-table.txt" 2>/dev/null || true

# Leave-no-QEMU check: record host state after the run. The gate releases the
# slot on exit; anything still alive is reported, never hidden.
pgrep -fl qemu-system >"$EV/qemu-after.txt" 2>/dev/null || true
find /tmp -maxdepth 1 -name 'nac-qemu-gate.lock*' -print \
    >"$EV/gate-state-after.txt" 2>/dev/null || true
if [ -s "$EV/qemu-after.txt" ] || [ -s "$EV/gate-state-after.txt" ]; then
    echo "WARNING: processes/locks remain after the gate (see $EV/qemu-after.txt, gate-state-after.txt)" >&2
fi
exit "$rc"
