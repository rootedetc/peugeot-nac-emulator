#!/bin/sh
# One definition of "a QEMU is running", shared by the gate keeper
# (tools/qemu_gate_keepalive.sh) and the gate (tools/qemu_gate.sh), so the two
# can never disagree about the same process.
#
# Default: `pgrep -x qemu-system-arm` (the historical, hardened check).
# NAC_KEEPER_QEMU_PATTERN overrides it ONLY for offline fault tests (a decoy
# process line) and for hosts whose binary has another name, e.g.
# emulator-rt/.../qemu-system-arm built by tools/install_qemu_local.sh; the
# override matches the command line (`pgrep -f`).
#
# Usage: . tools/qemu_gate_lib.sh; qemu_alive && ... / qemu_alive_count
# The gate redefines qemu_alive() to return a COUNT (its capacity wait
# compares a number); keep both spellings in sync here.
# set -u only: a pgrep miss is expected, never fatal.
set -u

qemu_alive_pids() {
    case "${NAC_KEEPER_QEMU_PATTERN:-qemu-system-arm}" in
    ''|qemu-system-arm) pgrep -x qemu-system-arm 2>/dev/null ;;
    *) pgrep -f "$NAC_KEEPER_QEMU_PATTERN" 2>/dev/null ;;
    esac
}

qemu_alive() {
    [ -n "$(qemu_alive_pids)" ]
}

qemu_alive_count() {
    qemu_alive_pids | wc -l | tr -d ' '
}
