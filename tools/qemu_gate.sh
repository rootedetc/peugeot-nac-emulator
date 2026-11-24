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
    if [ -f "$LOCK/pid" ] && ! kill -0 "$(cat "$LOCK/pid" 2>/dev/null)" 2>/dev/null; then
        echo "qemu-gate: clearing stale lock $LOCK" >&2
        rm -rf "$LOCK"
        continue
    fi
    sleep 5
done
echo $$ >"$LOCK/pid"
trap 'rm -rf "$LOCK"' EXIT INT TERM
echo "qemu-gate: acquired (pid $$)" >&2
"$@"
