#!/bin/sh
# run-gated.sh — the ONE gated entry point for the wireless-CarPlay harness.
#
# Refuses while the gate is held (/tmp/nac-qemu-gate.lock via
# tools/qemu_gate.sh) — exit 2, no QEMU touched. When free it takes the gate for
# exactly one run: tools/carplay-wireless-harness/run_harness.py boots the
# stock-systemd lane with the opt-in harness unit, the guest runs
# guest-setup.sh, the host runs host_probe.py, QEMU is stopped, and evidence is
# written under evidence/carplay-wireless-2026-11-28/run-N/.
#
# Usage: tools/carplay-wireless-harness/run-gated.sh [run_harness.py options]
#   e.g. .../run-gated.sh --evidence evidence/carplay-wireless-2026-11-28/run-1
set -eu
cd "$(dirname "$0")/../.."
LOCK=${NAC_QEMU_GATE:-/tmp/nac-qemu-gate.lock}
if [ -d "$LOCK" ]; then
    pid=$(cat "$LOCK/pid" 2>/dev/null || echo '?')
    echo "run-gated: QEMU gate HELD by pid $pid — not starting QEMU." >&2
    echo "run-gated: harness is design-only until the gate is released; no-claim." >&2
    exit 2
fi
echo "run-gated: gate free — starting ONE harness run under tools/qemu_gate.sh" >&2
exec sh tools/qemu_gate.sh /usr/bin/python3 -u \
    tools/carplay-wireless-harness/run_harness.py "$@"
