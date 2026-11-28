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
while ! mkdir "$LOCK" 2>/dev/null; do
    if [ -f "$LOCK/pid" ]; then
        p=$(cat "$LOCK/pid" 2>/dev/null)
        # A zombie holder still answers kill -0 but will never run again
        # (unreaped by the sandbox init); treat State Z as stale too.
        if ! kill -0 "$p" 2>/dev/null || grep -q '^State:.*Z' "/proc/$p/status" 2>/dev/null; then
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
"$@"
