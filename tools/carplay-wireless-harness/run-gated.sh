#!/bin/sh
# run-gated.sh — the ONE gated entry point for the wireless-CarPlay harness.
#
# Takes one QEMU slot through tools/qemu_gate.sh and runs a single boot:
# run_harness.py starts the stock-systemd lane with the opt-in harness unit,
# the guest runs guest-setup.sh, the host runs host_probe.py, QEMU is stopped,
# and the evidence lands in the --evidence directory.
#
# Slots (owner directive 2026-11-29): NAC_QEMU_SLOTS=N selects multi-slot mode
# and NAC_QEMU_SLOT_PREF pins a specific slot. This lane never opens a 55xx
# stream port (--with-display is off, so stock_full_boot neither binds a frame
# listener nor puts NAC_RT_STREAM on the cmdline); an explicit 5555/5560
# argument is shifted into the pinned slot's range anyway, and NAC_RT_STREAM is
# exported for the display lane. CWH_DRY_RUN=1 prints the slot/port decision
# and exits without taking a slot.
#
# Usage: tools/carplay-wireless-harness/run-gated.sh [run_harness.py options]
#   e.g. NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=2 NAC_RT_SMP=1 \
#        .../run-gated.sh --evidence evidence/carplay-wireless-fleet-2026-11-29/run-1
set -eu
cd "$(dirname "$0")/../.."

SLOTS=${NAC_QEMU_SLOTS:-1}
PREF=${NAC_QEMU_SLOT_PREF:-0}
case "$SLOTS" in ''|*[!0-9]*) SLOTS=1 ;; esac
case "$PREF" in ''|*[!0-9]*) PREF=0 ;; esac
[ "$SLOTS" -lt 1 ] && SLOTS=1
[ "$PREF" -gt "$SLOTS" ] && PREF="$SLOTS"

if [ "$SLOTS" -gt 1 ]; then
    if [ "$PREF" -gt 0 ]; then
        base=$((5555 + 100 * (PREF - 1)))
    else
        base=5555   # gate assigns the first free slot; its number arrives later
    fi
    # Rebuild argv without word-splitting: only an exact 5555/5560 (display
    # stream/tile ports) is moved into this slot's range.
    original=$#
    i=0
    while [ "$i" -lt "$original" ]; do
        arg=$1
        shift
        case "$arg" in
            5555|5560) set -- "$@" "$((arg - 5555 + base))" ;;
            *) set -- "$@" "$arg" ;;
        esac
        i=$((i + 1))
    done
    NAC_RT_STREAM="10.0.2.2:$base"
    export NAC_RT_STREAM
    echo "run-gated: slots=$SLOTS pref=$PREF base_port=$base (stream ${NAC_RT_STREAM})" >&2
fi

case "${CWH_DRY_RUN:-}" in
    1)
        echo "run-gated: dry-run — not taking a slot, not starting QEMU" >&2
        exit 0
        ;;
esac

exec sh tools/qemu_gate.sh /usr/bin/python3 -u \
    tools/carplay-wireless-harness/run_harness.py "$@"
