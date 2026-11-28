#!/bin/sh
# Require the opt-in diagnostic bridge artifact (payload menu / WHD shell).
#
# The 1:1 artifact (libNacStreamBridge.so) is compiled WITHOUT the
# emulator-drawn pages. The research launchers must use the separate
# libNacStreamBridge.diag.so built with NAC_BRIDGE_DIAG_MENU=1. There is no
# silent fallback: a missing artifact is a hard error with the build command.
#
# Source this file from a launcher after `cd` to the repo root:
#   . tools/require_diag_bridge.sh

DIAG_BRIDGE=emulator-rt/guest/libNacStreamBridge.diag.so
if [ ! -f "$DIAG_BRIDGE" ]; then
    echo "diag bridge missing: build it with 'NAC_RT_MINIMAL=1 NAC_BRIDGE_DIAG_MENU=1 python3 tools/prepare_rt.py'" >&2
    exit 2
fi
if [ -f emulator-rt/images/rt.cpio.gz ] && [ "$DIAG_BRIDGE" -nt emulator-rt/images/rt.cpio.gz ]; then
    echo "diag bridge is newer than rt.cpio.gz: repack with 'NAC_RT_MINIMAL=1 NAC_BRIDGE_DIAG_MENU=1 python3 tools/prepare_rt.py'" >&2
    exit 2
fi
export NAC_RT_BRIDGE=diag
export NAC_BRIDGE_DIAG_MENU=1
