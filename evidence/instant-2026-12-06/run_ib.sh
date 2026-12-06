#!/bin/sh
# instant-boot lane, 2026-12-06 (B7: park/release observable over the stream).
#
# The capture is PARKED before savevm (NAC_RT_STREAM_PARK=1), so the restored
# guest has no frame socket until the release. The release is driven in-band:
# the bridge's probe listener answers NACP/NACR (attempt -> release), and after
# the reconnect the frame socket answers NACP/NACR too (status). Only the
# instant-boot lane may keep NAC_RT_STREAM_PARK set.
#
# Every QEMU goes through tools/qemu_gate.sh; this script is meant to be its
# command:  NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 sh tools/qemu_gate.sh \
#             sh evidence/instant-2026-12-06/run_ib.sh create create-1 2400
#
# create and resume MUST use the same slot (the manifest pins slot/probe port)
# and the same SMP (the VM was saved with that CPU count).
set -u
cd "$(dirname "$0")/../.." || exit 1
MODE=${1:?usage: run_ib.sh <create|smoke|resume> <label> [deadline_s]}
LABEL=${2:?label}
DEADLINE=${3:-2400}
export NAC_QEMU_SLOTS=${NAC_QEMU_SLOTS:-3}
export NAC_QEMU_SLOT_PREF=${NAC_QEMU_SLOT_PREF:-1}
export NAC_RT_ASSETS_STAGED=1
# instant lane only: the capture barrier is this lane's subject
export NAC_RT_STREAM_PARK=1
export NAC_RT_STREAM_PARK_AUTO_S=0
# the bridge's own park/release markers must reach the console for evidence
export NAC_INSTANT_HMI_TAIL=1
# 2026-12-01/06: park/release over the in-band NACP/NACR channel
export NAC_INSTANT_RELEASE_DIAG=1
# multi-slot window: one vCPU per guest (fleet brief, 2026-11-29)
export NAC_RT_SMP=${NAC_RT_SMP:-1}
export NAC_RT_TCG_THREAD=multi
export IB_WALL_DEADLINE_S=${IB_WALL_DEADLINE_S:-3000}
exec python3 -u tools/instant_boot.py --mode "$MODE" --label "$LABEL" \
    --deadline "$DEADLINE" \
    --evidence evidence/instant-boot-2026-12-06
