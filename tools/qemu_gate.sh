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
# The slot count is configuration, not a hard-coded cap. Owner target
# (2026-12-06, verified host facts): 10 concurrent QEMU VMs on the owner Mac
# (24 GiB RAM / hw.memsize 25,769,803,776 B, 10 cores, 264 GiB free disk).
# Per-guest budget is NAC_RT_MEM=1G guest RAM; measured host RSS for one
# booting TCG guest is about 1.2-1.6 GiB, so 10 guests fit a ~20 GiB budget
# with margin. The earlier 3-slot cap and the 4 GiB/swap-kill note were the
# old cloud sandbox, not this host. NAC_QEMU_MAX_HOST_SLOTS is an optional
# host-aware ceiling; the build-time limit stays NAC_QEMU_BUILD_SLOTS=2.
# Instant-boot park-port rules (+50 per slot) are unchanged.
#
# A held lock whose pid is gone (agent crashed) is removed automatically.
#
# Keep-alive keeper (2026-11-29 create-5, unioned 2026-12-06 from
# zeron/fleet2-instant-liveness @1bd31fb): while the command runs, a separate
# keeper process (tools/qemu_gate_keepalive.sh) watches for a QEMU. Once the
# child HAS started a QEMU and no QEMU is alive for NAC_QEMU_KEEPALIVE_GRACE
# seconds (default 60), the workflow is over, so the keeper terminates the
# child and this shell releases its lock. Without it a wrapper outlived its
# dead QEMU by ~25 min and blocked every other lane.
#
# The keeper is strictly additive and per-slot: the gate passes it the lock it
# actually holds ($LOCK.slotN in slot mode, $LOCK in legacy mode), so every
# slot gets its own keeper and its own verdict file. The keeper may only
# terminate a child whose QEMU is gone beyond the grace, and it NEVER releases
# a lock itself -- a lock held by a live holder is only ever freed by the
# gate's own exit trap / stale-lock rules below. The verdict file
# (<held-lock>.keeper.json, or $NAC_KEEPER_META) records observed facts only:
# reason=qemu-gone-child-killed / gate-keeper, never an invented marker.
set -eu
LOCK=${NAC_QEMU_GATE:-/tmp/nac-qemu-gate.lock}
SLOTS=${NAC_QEMU_SLOTS:-10}
case "$SLOTS" in ''|*[!0-9]*) SLOTS=1 ;; esac
[ "$SLOTS" -lt 1 ] && SLOTS=1
# Optional host-aware ceiling: never grant more slots than this, even when
# NAC_QEMU_SLOTS is higher. Unset = no ceiling beyond NAC_QEMU_SLOTS.
MAX_HOST=${NAC_QEMU_MAX_HOST_SLOTS:-}
case "$MAX_HOST" in ''|*[!0-9]*) MAX_HOST=$SLOTS ;; esac
[ "$MAX_HOST" -lt 1 ] && MAX_HOST=1
[ "$MAX_HOST" -gt "$SLOTS" ] && MAX_HOST=$SLOTS
SLOTS=$MAX_HOST

SELFDIR=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
# shellcheck source=tools/qemu_gate_lib.sh
. "$SELFDIR/qemu_gate_lib.sh"
# The gate's own qemu_alive() keeps its historic COUNT semantics (the capacity
# wait below compares a number); the lib's boolean qemu_alive is for the
# keeper. Both honour NAC_KEEPER_QEMU_PATTERN, so the gate and the keeper can
# never disagree about the same process.
qemu_alive() { qemu_alive_count; }

# Keeper state (only set once a lock is held; see run_with_keeper).
GRACE=${NAC_QEMU_KEEPALIVE_GRACE:-60}
KEEPER=
CHILD=
HELD_LOCK=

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


# Lane-port release (instant-boot lane announces its listener ports as
# NAC_QEMU_LANE_PORTS, "PORT,PID" rows; bare PORT rows are recorded only).
# Runs on every gate exit so a finished run never leaves its ports bound by an
# orphan; it signals ONLY pids the lane itself announced, never a lock holder.
_lane_release_ports() {
    meta=${NAC_KEEPER_META:-$HELD_LOCK.keeper.json}
    for row in ${NAC_QEMU_LANE_PORTS:-}; do
        port=${row%%,*}
        pid=${row##*,}
        case "$port" in ''|*[!0-9]*) continue ;; esac
        [ "$pid" = "$port" ] && pid=0   # bare port row: record, nothing to signal
        case "$pid" in ''|*[!0-9]*) continue ;; esac
        if [ "$pid" -gt 0 ]; then
            kill -TERM "$pid" 2>/dev/null || true
        fi
        printf '{"port": %s, "pid": %s, "released": %s}\n' \
            "$port" "$pid" "$(date -u +%s)" >>"$meta" 2>/dev/null || true
    done
}

# Exit trap for run_with_keeper: stop the keeper, stop the child, release the
# lock this gate actually holds (never another slot's, never a live holder's).
gate_cleanup() {
    rc=$?
    if [ -n "${NAC_QEMU_LANE_PORTS:-}" ]; then
        echo "qemu-gate: releasing lane ports ${NAC_QEMU_LANE_PORTS}" >&2
        _lane_release_ports
    fi
    if [ -n "${KEEPER:-}" ]; then
        kill "$KEEPER" 2>/dev/null || true
        wait "$KEEPER" 2>/dev/null || true
    fi
    if [ -n "${CHILD:-}" ]; then
        kill "$CHILD" 2>/dev/null || true
    fi
    if [ -n "${HELD_LOCK:-}" ]; then
        rm -rf "$HELD_LOCK"
    fi
    exit "$rc"
}

# Run the command in the background with the keeper watching it, then exit
# with the command's status. HELD_LOCK is the lock dir this gate holds.
run_with_keeper() {
    HELD_LOCK=$1
    shift
    trap gate_cleanup EXIT INT TERM
    # A previous holder's verdict file must never be read as this run's.
    rm -f "${NAC_KEEPER_META:-$HELD_LOCK.keeper.json}" 2>/dev/null || true
    "$@" &
    CHILD=$!
    sh "$SELFDIR/qemu_gate_keepalive.sh" "$HELD_LOCK" $$ "$CHILD" "$GRACE" &
    KEEPER=$!
    # wait must not be interrupted by our own TERM trap before the child is
    # reaped: loop until the child is gone, then take its status.
    set +e
    while :; do
        wait "$CHILD"
        rc=$?
        kill -0 "$CHILD" 2>/dev/null || break
    done
    set -e
    exit "$rc"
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
            echo "qemu-gate: acquired slot $i (pid $$)" >&2
            # Same nested-gate contract as the single-slot path below: the
            # child must not take a second lock of its own (create-5 deadlock).
            export NAC_QEMU_GATE_HELD=1
            export_extra
            run_with_keeper "$L" "$@"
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
while [ "$(qemu_alive)" -gt 0 ]; do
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
            if [ "$(qemu_alive)" -gt 0 ]; then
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
run_with_keeper "$LOCK" "$@"
