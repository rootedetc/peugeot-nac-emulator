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
set -eu
LOCK=${NAC_QEMU_GATE:-/tmp/nac-qemu-gate.lock}
# Never acquire while a QEMU is already running without the lock. This is the
# recovery rule for a crashed/aborted holder: wait for the orphan to exit
# instead of starting a second QEMU. The holder itself acquires before it
# starts QEMU, so this only fires on a real orphan or a manual lock removal.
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
echo "qemu-gate: acquired (pid $$)" >&2
# Tell a self-gating child (tools/instant_boot.py, bench_boot, stock_full_boot)
# that this wrapper IS its gate: bench_boot.acquire_gate() then reuses this lock
# instead of waiting on its own ancestor. Without this, wrapping a self-gating
# lane deadlocks until the caller is killed (create-5, 2026-11-29 21:18).
export NAC_QEMU_GATE_HELD=1
# Extra QEMU arguments for ONE granted run (instant-boot release transport).
# Comma-separated so it survives make/env parsing; each item must start with
# '-' and contain no quotes or newlines. Parsed back into argv by qemu_rt3.py
# (qemu_extra_args), never by the shell: no eval of caller text here.
if [ -n "${NAC_QEMU_EXTRA:-}" ]; then
    echo "qemu-gate: NAC_QEMU_EXTRA=${NAC_QEMU_EXTRA}" >&2
    export NAC_QEMU_EXTRA
fi
"$@"
