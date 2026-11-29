#!/bin/sh
# Serialize QEMU lanes across parallel workstreams, with an optional multi-slot
# mode (owner directive 2026-11-29: several QEMUs may run at once).
#
# Usage: sh tools/qemu_gate.sh <command...>
#
# NAC_QEMU_SLOTS=1 (default): one global lock at /tmp/nac-qemu-gate.lock, the
# historic behaviour every lane and test expects.
#
# NAC_QEMU_SLOTS=N>1: N independent slots (/tmp/nac-qemu-gate.lock.slot1..N).
# The gate takes the first free slot, exports NAC_QEMU_SLOT=<n> to the command
# and releases it on exit. Lanes sharing the host must use the slot number to
# pick non-colliding stream ports (see the fleet brief) and must never run more
# than one QEMU per slot.
#
# A held lock whose pid is gone (agent crashed) is removed automatically.
set -eu
LOCK=${NAC_QEMU_GATE:-/tmp/nac-qemu-gate.lock}
SLOTS=${NAC_QEMU_SLOTS:-1}
case "$SLOTS" in ''|*[!0-9]*) SLOTS=1 ;; esac
[ "$SLOTS" -lt 1 ] && SLOTS=1

# Extra QEMU arguments for ONE granted run (instant-boot release transport).
# Comma-separated so it survives make/env parsing; each item must start with
# '-' and contain no quotes or newlines. Parsed back into argv by qemu_rt3.py
# (qemu_extra_args), never by the shell: no eval of caller text here.
export_extra() {
    if [ -n "${NAC_QEMU_EXTRA:-}" ]; then
        echo "qemu-gate: NAC_QEMU_EXTRA=${NAC_QEMU_EXTRA}" >&2
        export NAC_QEMU_EXTRA
    fi
}


# Legacy (single-lock) and numbered-slot runs must see each other: a legacy
# holder binds the historic 5555 ports with no slot number, so it is invisible
# to the slot registry unless we check its lock explicitly (and vice versa).
legacy_live() {
    [ -d "$LOCK" ] || return 1
    p=$(cat "$LOCK/pid" 2>/dev/null || true)
    [ -n "${p:-}" ] && kill -0 "$p" 2>/dev/null
}
slots_live() {
    for s in 1 2 3 4 5 6 7 8; do
        SL="$LOCK.slot$s"
        [ -d "$SL" ] || continue
        p=$(cat "$SL/pid" 2>/dev/null || true)
        [ -n "${p:-}" ] && kill -0 "$p" 2>/dev/null && return 0
    done
    return 1
}


# Never let more QEMUs run than there are slots. This also catches a QEMU that
# outlived its own lock (gate released, child alive): it still holds host ports.
qemu_alive() { pgrep -x qemu-system-arm 2>/dev/null | wc -l | tr -d ' '; }
wait_for_capacity() {
    while [ "$(qemu_alive)" -ge "$SLOTS" ]; do
        echo "qemu-gate: $(qemu_alive) QEMU(s) alive, capacity=$SLOTS; waiting" >&2
        sleep 5
    done
}

if [ "$SLOTS" -gt 1 ]; then
    # Optional pin: NAC_QEMU_SLOT_PREF=1..SLOTS waits for that exact slot, so a
    # lane can hardcode its port base instead of computing it at runtime.
    PREF=${NAC_QEMU_SLOT_PREF:-0}
    case "$PREF" in ''|*[!0-9]*) PREF=0 ;; esac
    [ "$PREF" -gt "$SLOTS" ] && PREF="$SLOTS"
    # Multi-slot: take the first free slot; never touch the legacy lock.
    i=1
    [ "$PREF" -gt 0 ] && i="$PREF"
    wait_for_capacity
    while legacy_live; do
        echo "qemu-gate: legacy single-lock holder active; waiting (slot mode)" >&2
        sleep 5
    done
    while :; do
        L="$LOCK.slot$i"
        if mkdir "$L" 2>/dev/null; then
            echo $$ >"$L/pid"
            NAC_QEMU_SLOT=$i
            export NAC_QEMU_SLOT
            NAC_QEMU_GATE_HELD=1
            export NAC_QEMU_GATE_HELD
            trap 'rm -rf "$L"' EXIT INT TERM
            echo "qemu-gate: acquired slot $i (pid $$)" >&2
            # Same nested-gate contract as the single-slot path below: the
            # child must not take a second lock of its own (create-5 deadlock).
            export NAC_QEMU_GATE_HELD=1
            export_extra
            "$@"
            exit $?
        fi
        if [ -f "$L/pid" ]; then
            p=$(cat "$L/pid" 2>/dev/null || true)
            if [ -n "${p:-}" ] && ! kill -0 "$p" 2>/dev/null; then
                echo "qemu-gate: clearing stale slot $i (pid $p)" >&2
                rm -rf "$L"
                continue
            fi
        fi
        if [ "$PREF" -gt 0 ]; then
            sleep 5
            continue
        fi
        i=$((i + 1))
        if [ "$i" -gt "$SLOTS" ]; then
            i=1
            sleep 5
        fi
    done
fi

# ---- single-slot (historic) path -----------------------------------------
# Never acquire while a QEMU is already running without the lock. This is the
# recovery rule for a crashed/aborted holder: wait for the orphan to exit
# instead of starting a second QEMU. The holder itself acquires before it
# starts QEMU, so this only fires on a real orphan or a manual lock removal.
wait_for_capacity
while slots_live; do
    echo "qemu-gate: numbered slot holder active; waiting (legacy mode)" >&2
    sleep 5
done
while pgrep -x qemu-system-arm >/dev/null 2>&1; do
    if [ -d "$LOCK" ]; then
        break   # normal holder: the lock path below serializes us
    fi
    echo "qemu-gate: QEMU is running without the lock; waiting for it to exit" >&2
    sleep 5
done
while ! mkdir "$LOCK" 2>/dev/null; do
    if [ -f "$LOCK/pid" ]; then
        p=$(cat "$LOCK/pid" 2>/dev/null)
        # A zombie holder still answers kill -0 but will never run again
        # (unreaped by the sandbox init); treat State Z as stale too.
        if ! kill -0 "$p" 2>/dev/null || grep -q '^State:.*Z' "/proc/$p/status" 2>/dev/null; then
            # Do not clear the lock while its QEMU is still alive: that is the
            # orphan case that previously allowed two QEMUs to run.
            if pgrep -x qemu-system-arm >/dev/null 2>&1; then
                echo "qemu-gate: stale lock $LOCK but a QEMU is still running; waiting" >&2
                sleep 5
                continue
            fi
            echo "qemu-gate: clearing stale lock $LOCK (pid $p)" >&2
            rm -rf "$LOCK"
            continue
        fi
    fi
    sleep 5
done
echo $$ >"$LOCK/pid"
trap 'rm -rf "$LOCK"' EXIT INT TERM
# Tell any child harness (stock_full_boot.ensure_gate) it is already inside a
# gate. The pid-file ancestor check misses multi-slot locks, so this is the
# authoritative signal and prevents a pinned slot from waiting on itself.
NAC_QEMU_GATE_HELD=1
export NAC_QEMU_GATE_HELD
echo "qemu-gate: acquired (pid $$)" >&2
# Tell a self-gating child (tools/instant_boot.py, bench_boot, stock_full_boot)
# that this wrapper IS its gate: bench_boot.acquire_gate() then reuses this
# lock (slot or legacy) instead of waiting on its own ancestor. Without this,
# wrapping a self-gating lane deadlocks until the caller is killed (create-5,
# 2026-11-29 21:18).
export NAC_QEMU_GATE_HELD=1
export_extra
"$@"
