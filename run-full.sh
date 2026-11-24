#!/bin/sh
# run-full.sh — one-command acceptance lane for the entire-OS goal.
#
# Usage:
#   ./run-full.sh                 # all six tiles, existing initrd
#   ./run-full.sh --build         # rebuild the guest first
#   ./run-full.sh --tiles media,phone
#   ./run-full.sh --levels a      # diagnostic initramfs (B is stock-systemd, WIP)
#
# QEMU is serialized with tools/qemu_gate.sh so parallel workstreams cannot
# start two guests. Evidence: evidence/full/<tile>/ + evidence/full/summary.json.
set -eu
cd -- "$(dirname "$0")"

BUILD=1
for arg in "$@"; do
    [ "$arg" = "--no-build" ] && BUILD=0
done
if [ "$BUILD" = 1 ]; then
    sh tools/build_mocks.sh
    NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
    # drop --build/--no-build from the argument list
    set -- $(for a in "$@"; do
        [ "$a" = "--build" ] || [ "$a" = "--no-build" ] || printf '%s ' "$a"
    done)
fi

exec sh tools/qemu_gate.sh python3 -u tools/full_os_witness.py "$@"
