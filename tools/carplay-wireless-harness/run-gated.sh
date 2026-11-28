#!/bin/sh
# run-gated.sh — gate wrapper for the wireless-CarPlay harness.
#
# Refuses to start QEMU while the data lane holds the gate
# (/tmp/nac-qemu-gate.lock via tools/qemu_gate.sh). When free, it boots the
# stock lane through the gate; the guest then runs guest-setup.sh and the
# host runs host_probe.py (see README.md).
set -eu
cd "$(dirname "$0")/../.."
LOCK=${NAC_QEMU_GATE:-/tmp/nac-qemu-gate.lock}
if [ -d "$LOCK" ]; then
    pid=$(cat "$LOCK/pid" 2>/dev/null || echo '?')
    echo "run-gated: QEMU gate HELD by pid $pid (data lane) — not starting QEMU." >&2
    echo "run-gated: harness is design-only until the gate is released; no-claim." >&2
    exit 2
fi
echo "run-gated: gate free — booting stock lane through tools/qemu_gate.sh"
sh tools/qemu_gate.sh ./run-real.sh --scale 2
