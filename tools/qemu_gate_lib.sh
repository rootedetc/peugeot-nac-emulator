#!/bin/sh
# One definition of "a QEMU is running", shared by tools/qemu_gate.sh and its
# keeper, so the two can never disagree about the same process.
#
# Default: `pgrep -x qemu-system-arm` (the historical, hardened check).
# NAC_KEEPER_QEMU_PATTERN overrides it ONLY for offline fault tests (a decoy
# process line) and for hosts whose binary has another name, e.g.
# emulator-rt/.../qemu-system-arm built by tools/install_qemu_local.sh; the
# override matches the command line (`pgrep -f`).
#
# Usage: . tools/qemu_gate_lib.sh; qemu_alive && ...
# set -u only: a pgrep miss is expected, never fatal.
set -u

qemu_alive() {
    case "${NAC_KEEPER_QEMU_PATTERN:-qemu-system-arm}" in
    ''|qemu-system-arm) pgrep -x qemu-system-arm >/dev/null 2>&1 ;;
    *) pgrep -f "$NAC_KEEPER_QEMU_PATTERN" >/dev/null 2>&1 ;;
    esac
}
