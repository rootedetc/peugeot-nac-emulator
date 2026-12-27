#!/bin/sh
# Keeper for tools/qemu_gate.sh: no QEMU, no lease.
#
# Usage (only from qemu_gate.sh): qemu_gate_keepalive.sh LOCK GATE_PID CHILD_PID GRACE
#
# Why: create-5 (2026-11-29) held /tmp/nac-qemu-gate.lock for ~25 min after its
# QEMU had died. The lane's own viewer kept polling, the lock stayed held and
# every other lane queued behind a dead run. The witness now detects a dead
# QEMU itself (tools/instant_liveness.py); this keeper is the same rule *from
# outside*, so it also covers a viewer that ignores its child, a viewer killed
# by one signal handler too many, and a SIGKILLed holder.
#
# Rules (only observable facts, never a guess about the guest):
#   * wait until the child has started at least one QEMU process;
#   * from then on, if no QEMU is alive for GRACE seconds, kill the child
#     (TERM, then KILL) and write reason=qemu-gone-child-killed;
#   * if the gate pid (the qemu_gate.sh shell) disappears while the child is
#     still alive, the lock is orphaned: kill the child and write
#     reason=gate-keeper (this is the SIGKILL-the-holder case);
#   * never start, stop or inspect anything else; never touch the guest, the
#     firmware image or the overlay;
#   * NEVER release a lock: this script only ever terminates the CHILD (the
#     command the gate ran). Removing a lock stays with the gate shell's own
#     exit trap, and the gate's stale-lock clearing still refuses while the
#     holder pid is alive or a QEMU is running -- a lock held by a live
#     holder is never freed from here.
# The verdict file is a sibling of the lock directory, so this script never
# writes inside the lock (the gate owns that path):
#   <lock>.keeper.json   -- one line of JSON, harness-readable.
# In multi-slot mode the gate passes the SLOT lock (/tmp/nac-qemu-gate.lock.slotN),
# so every slot gets its own keeper and its own verdict file.
#
# set -u only: set -e would abort on an expected pgrep miss.
set -u
LOCK=${1:?lock path}
GATE_PID=${2:?gate pid}
CHILD=${3:?child pid}
GRACE=${4:-60}
OUT=${NAC_KEEPER_META:-$LOCK.keeper.json}

alive() { kill -0 "$1" 2>/dev/null; }
# qemu_alive(): one definition in tools/qemu_gate_lib.sh, shared with the gate.
SELFDIR=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
# shellcheck source=tools/qemu_gate_lib.sh
. "$SELFDIR/qemu_gate_lib.sh"

write_verdict() {
    reason=$1
    ts=$(date -u +%Y-%m-%dT%H:%M:%SZ)
    printf '{"schema":1,"reason":"%s","at":"%s","gate_pid":%s,"child_pid":%s,"grace_s":%s,"vehicle_tested":false,"installable":false}\n' \
        "$reason" "$ts" "$GATE_PID" "$CHILD" "$GRACE" >"$OUT" 2>/dev/null || true
    echo "qemu-gate keeper: $reason (gate $GATE_PID, child $CHILD)" >&2
}

kill_child() {
    alive "$CHILD" || return 0
    kill -TERM "$CHILD" 2>/dev/null || true
    n=0
    while alive "$CHILD" && [ "$n" -lt 20 ]; do
        sleep 1
        n=$((n+1))
    done
    alive "$CHILD" && kill -KILL "$CHILD" 2>/dev/null || true
    return 0
}

# Phase 1: wait for the child to start a QEMU (a slow build never had one).
seen_qemu=0
absent=0
while alive "$CHILD"; do
    if qemu_alive; then
        seen_qemu=1
        absent=0
    elif [ "$seen_qemu" = 1 ]; then
        absent=$((absent+1))
        if [ "$absent" -ge "$GRACE" ]; then
            write_verdict qemu-gone-child-killed
            kill_child
            exit 0
        fi
    fi
    # The holder disappearing under a live child is the orphaned-lock case.
    if ! alive "$GATE_PID"; then
        if alive "$CHILD"; then
            write_verdict gate-keeper
        fi
        # The holder is gone whatever the child does next: we are orphaned
        # (we would otherwise run forever once $CHILD is reparented).
        kill_child
        exit 0
    fi
    sleep 1
done

# Phase 2: the child ended. If the gate shell also vanished (SIGKILLed), the
# lock it left behind is a dead lease with no verdict: say so.
if ! alive "$GATE_PID"; then
    write_verdict gate-keeper
fi
exit 0
