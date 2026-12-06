#!/bin/sh
# Serialize QEMU lanes across parallel workstreams.
#
# Usage: sh tools/qemu_gate.sh <command...>
#
# Waits for /tmp/nac-qemu-gate.lock, then runs the command in the foreground.
# The command must not return until its QEMU/viewer exits; if it backgrounds
# QEMU, the gate is released too early by design (do not do that in agents).
#
# A held lock whose pid is gone (agent crashed) is removed automatically.
#
# Keep-alive (2026-11-29, instant-boot create-5): while the command runs, a
# keeper watches for qemu-system-arm. Once the child HAS started a QEMU and no
# QEMU is alive for KEEPALIVE_GRACE seconds, the QEMU workflow is over -- the
# viewer has no reason to keep polling -- so the keeper terminates the child
# and lets this shell release the lock. Without it a wrapper outlived its dead
# QEMU by ~25 min and blocked every other lane.
#
# The keeper is also the only evidence writer that survives SIGKILL: both this
# shell and the child can be killed uncatchably, but the keeper is a separate
# process (reparented to init) and appends a verdict file when it sees the
# orphaned lock/child. It writes only facts it observed:
#   reason=qemu-gone-child-killed  (it terminated a child whose QEMU died)
#   reason=gate-keeper             (it saw the holder die under it)
# It never invents a stage, a frame or a marker.
set -eu
LOCK=${NAC_QEMU_GATE:-/tmp/nac-qemu-gate.lock}
SELFDIR=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
# qemu_alive(): the one "is a QEMU running" check, shared with the keeper.
# shellcheck source=tools/qemu_gate_lib.sh
. "$SELFDIR/qemu_gate_lib.sh"
# Seconds a startable QEMU may stay absent before the child is deemed stuck.
GRACE=${NAC_QEMU_KEEPALIVE_GRACE:-60}
KEEPER=
CHILD=

# Slot protocol (fleet 2026-11-29): NAC_QEMU_LANE_PORTS is a space-separated
# "PORT,OWNER_PID" list; every row is a listener this lane's QEMU workflow owns.
# A PORT (no comma) is sent SIGTERM with the rest of the child, and its release
# is recorded in the keeper file, so the next slot can tell whether a port was
# freed by the exit path or is still held by an orphan.
_lane_release_ports() {
    meta=${NAC_KEEPER_META:-/tmp/nac-qemu-gate.lock.keeper.json}
    for row in ${NAC_QEMU_LANE_PORTS:-}; do
        port=${row%%,*}
        case "$port" in ''|*[!0-9]*) continue ;; esac
        pid=${row##*,}
        case "$pid" in ''|*[!0-9]*) continue ;; esac
        if [ -n "$pid" ]; then
            kill -TERM "$pid" 2>/dev/null || true
        fi
        printf '%s\n' "{\"port\": $port, \"pid\": ${pid:-0}, \"released\": $(date -u +%s)}" >>"$meta" 2>/dev/null || true
    done
}
# On exit (any signal the trap catches) stop the keeper and free the slot.
cleanup() {
    rc=$?
    if [ -n "${NAC_QEMU_LANE_PORTS:-}" ]; then
        echo "qemu-gate: releasing lane ports ${NAC_QEMU_LANE_PORTS}" >&2
    fi
    _lane_release_ports
    if [ -n "${KEEPER:-}" ]; then
        kill "$KEEPER" 2>/dev/null || true
        wait "$KEEPER" 2>/dev/null || true
    fi
    if [ -n "${CHILD:-}" ]; then
        kill "$CHILD" 2>/dev/null || true
    fi
    rm -rf "$LOCK"
    exit "$rc"
}
trap cleanup EXIT INT TERM

# Never acquire while a QEMU is already running without the lock. This is the
# recovery rule for a crashed/aborted holder: wait for the orphan to exit
# instead of starting a second QEMU. The holder itself acquires before it
# starts QEMU, so this only fires on a real orphan or a manual lock removal.
while qemu_alive; do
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
            if qemu_alive; then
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
echo "qemu-gate: acquired (pid $$)" >&2
# A previous holder's verdict file must never be read as this run's.
rm -f "${NAC_KEEPER_META:-/tmp/nac-qemu-gate.lock.keeper.json}" 2>/dev/null || true
# Extra QEMU arguments for ONE granted run (instant-boot release transport).
# Comma-separated so it survives make/env parsing; each item must start with
# '-' and contain no quotes or newlines. Parsed back into argv by qemu_rt3.py
# (qemu_extra_args), never by the shell: no eval of caller text here.
if [ -n "${NAC_QEMU_EXTRA:-}" ]; then
    echo "qemu-gate: NAC_QEMU_EXTRA=${NAC_QEMU_EXTRA}" >&2
    export NAC_QEMU_EXTRA
fi
# Marks a holder's descendant (bench_boot.acquire_gate reuses such a lock
# instead of waiting on its own ancestor).
export NAC_QEMU_GATE_HELD=1

"$@" &
CHILD=$!
sh "$SELFDIR/qemu_gate_keepalive.sh" "$LOCK" $$ "$CHILD" "$GRACE" &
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
