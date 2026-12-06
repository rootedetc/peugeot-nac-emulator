#!/bin/sh
# ONE gated Apps/HOME observation for the zeron/orch-spec-home-c variant:
# startup variant A (real AFW, NAC_RT_AFW_NATIVE=1) + the faithful five-byte
# vehicle frame {0f,01,24,05,01} on /dev/vuc_key.
#
# Variant A config is the one that owned org.ovip.uifwk on attempt 1
# (evidence/startup-afw-native-2026-12-06/spec-startup-a-run1): rebuilt shim
# libNacAfwInit.so d0245bdd…, NAC_RT_AEC_DEBUG=0, NAC_RT_AFW_NATIVE=1,
# NAC_MASTER_OWN_WAIT_SECS=180.
#
# HOME ingress: the existing guest injector (nac-home-cmd.sh, vuc mode) writes
# exactly {0f,01,24,05,01} to /dev/vuc_key; the shipped triggerCommand derives
# the SSW triple (1,0x24,5) from bytes 1..3, which is the triple
# NAC_HOME_SSW_AUTO had to force for the carousel's own registered HOME line
# 0f,00,24,05,00 -> 20,00,b2. The D-Bus force path cannot express byte[1]=1.
#
# Crash capture: NAC_RT_CRASH_PRELOAD=1 puts libNacCrash.so first in the HMI
# LD_PRELOAD, so a SIGSEGV reports PC/LR/tid.
#
# Verdict rule: only a counted NAC_HMI_TRACE requestShow
# name=MenuPopup_GeneralMenuLogic.qml strictly above the pre-press count is a
# HOME pass. A crash PC is diagnostic; it never turns HOME true. One boot only
# (SIX_BOOT_RETRIES=0), one HOME frame (NAC_HOME_CMD_RETRIES=1).
# vehicle_tested=false, installable=false.
set -eu
cd "$(dirname "$0")/../../.."
EV="$PWD/evidence/home-2026-12-06/spec-home-c-run1"
NAC_QEMU_SLOTS=10 \
NAC_QEMU_SLOT_PREF=1 \
NAC_RT_STREAM_PARK=0 \
NAC_RT_SMP=1 \
NAC_RT_AEC_DEBUG=0 \
NAC_RT_AFW_NATIVE=1 \
NAC_RT_CRASH_PRELOAD=1 \
NAC_RT_STATUSLINE_FORCE=0 \
NAC_MASTER_OWN_WAIT_SECS=180 \
NAC_HOME_TRACE=1 \
NAC_HOME_HKS=1 \
NAC_HOME_CMD_MODE=vuc \
NAC_HOME_VUC_NODE=/dev/vuc_key \
NAC_HOME_CMD_RETRIES=1 \
SIX_TILES=apps \
SIX_HOME_TRACE=1 \
SIX_BOOT_RETRIES=0 \
SIX_DEADLINE=1800 \
SIX_EVIDENCE="$EV" \
sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
