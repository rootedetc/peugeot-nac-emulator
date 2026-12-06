#!/bin/sh
# ONE gated Apps/HOME observation for the zeron/orch-spec-home-b variant.
#
# HOME ingress: the faithful five-byte vehicle frame {0f,01,24,05,01} written
# to /dev/vuc_key by the existing guest injector (nac-home-cmd.sh, vuc mode).
# The frame sets the shipped SSW triple to (1,0x24,5); the 4-byte broker path
# cannot (byte[1] is always 0). Crash capture: NAC_RT_CRASH_PRELOAD=1 puts
# libNacCrash.so first in the HMI LD_PRELOAD, so a SIGSEGV reports PC/LR/tid.
#
# Verdict rule: only a counted NAC_HMI_TRACE requestShow
# name=MenuPopup_GeneralMenuLogic.qml strictly above the pre-press count is a
# HOME pass. A crash PC is diagnostic; it never turns HOME true. One boot
# only (SIX_BOOT_RETRIES=0). vehicle_tested=false, installable=false.
set -eu
cd "$(dirname "$0")/../../.."
EV="$PWD/evidence/home-2026-12-06/spec-home-b-run1"
NAC_QEMU_SLOTS=10 \
NAC_QEMU_SLOT_PREF=1 \
NAC_RT_STREAM_PARK=0 \
NAC_RT_SMP=1 \
NAC_RT_CRASH_PRELOAD=1 \
NAC_RT_STATUSLINE_FORCE=0 \
NAC_HOME_TRACE=1 \
NAC_HOME_HKS=1 \
NAC_HOME_CMD_MODE=vuc \
NAC_HOME_CMD_RETRIES=1 \
SIX_TILES=apps \
SIX_HOME_TRACE=1 \
SIX_BOOT_RETRIES=0 \
SIX_DEADLINE=1800 \
SIX_EVIDENCE="$EV" \
sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
