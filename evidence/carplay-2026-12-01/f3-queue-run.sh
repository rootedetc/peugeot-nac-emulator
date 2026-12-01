#!/bin/sh
# f3-carplay-b6 — start one evidence boot ONLY when this lane's pinned slot is
# free and the host has room.
#
#   sh evidence/carplay-2026-12-01/f3-queue-run.sh 1   (clean shipped AL)
#   sh evidence/carplay-2026-12-01/f3-queue-run.sh 2   (probe AL)
#
# Why: tools/qemu_gate.sh takes its multi-slot vs legacy route from
# NAC_QEMU_SLOTS, and it evaluates "is any slot live" BEFORE claiming its own
# pinned slot. A lane that waits inside the gate for slot 2 therefore flips to
# the single-slot legacy path as soon as another lane holds slot 1, which is a
# lock the slot-mode lanes can never see (observed twice on 2026-12-01: 35 min
# and 6 min of "waiting (legacy mode)" with no QEMU started). Waiting OUTSIDE
# the gate and invoking it only for a free, pinned slot keeps the property the
# gate exists for: one QEMU per agent, never more than NAC_QEMU_SLOTS live.
#
# Exit codes: 0 = the boot ran (see driver.out), 2 = bad args, 3 = host full
# for NAC_F3_WAIT seconds (no claim).
set -eu
N=${1:-1}
case "$N" in 1|2) ;; *) echo "usage: $0 [1|2]" >&2; exit 2 ;; esac
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
cd "$ROOT"
SLOT=${NAC_QEMU_SLOT_PREF:-2}
LOCK_DIR=/tmp/nac-qemu-gate.lock.slot$SLOT
WAIT=${NAC_F3_WAIT:-5400}
MAXQ=${NAC_QEMU_SLOTS:-3}
STEP=${NAC_F3_POLL:-15}

slot_free() {
    [ -d "$LOCK_DIR" ] || return 0
    p=$(cat "$LOCK_DIR/pid" 2>/dev/null || true)
    [ -n "$p" ] && kill -0 "$p" 2>/dev/null && return 1
    return 0
}

waited=0
while :; do
    live=$(pgrep -x qemu-system-arm 2>/dev/null | wc -l | tr -d ' ')
    if slot_free && [ "$live" -lt "$MAXQ" ]; then
        if [ -d "$LOCK_DIR" ]; then
            # stale (owner pid gone): the gate clears it on its next pass
            echo "f3: slot $SLOT lock is stale; letting the gate clear it"
        fi
        echo "f3: slot $SLOT free, $live/$MAXQ QEMU(s) live, after ${waited}s wait"
        NAC_QEMU_SLOTS=$MAXQ NAC_QEMU_SLOT_PREF=$SLOT \
            sh "$ROOT/evidence/carplay-2026-12-01/f3-combined-boot.sh" "$N"
        exit $?
    fi
    if [ "$waited" -ge "$WAIT" ]; then
        echo "f3: no room after ${waited}s (slot $SLOT busy or $live QEMUs live) - no claim"
        exit 3
    fi
    echo "f3: waiting for slot $SLOT ($live QEMU(s) live, ${waited}s)"
    sleep "$STEP"
    waited=$((waited + STEP))
done
