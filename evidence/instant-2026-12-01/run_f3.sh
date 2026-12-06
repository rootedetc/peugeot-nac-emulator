#!/bin/sh
# f3-instant-b7 run wrapper (slot 3). Every QEMU goes through tools/qemu_gate.sh.
# Usage: sh evidence/instant-2026-12-01/run_f3.sh <create|resume> <label> [deadline_s]
set -u
cd "$(dirname "$0")/../.."
MODE=$1
LABEL=$2
DEADLINE=${3:-2400}
export NAC_QEMU_SLOTS=3
export NAC_QEMU_SLOT_PREF=3
export NAC_RT_ASSETS_STAGED=1
# instant lane only: the capture barrier is this lane's subject
export NAC_RT_STREAM_PARK=1
export NAC_RT_STREAM_PARK_AUTO_S=0
export NAC_INSTANT_HMI_TAIL=1
# 2026-12-01: make park/release observable over the stream channel itself
export NAC_INSTANT_RELEASE_DIAG=1
export NAC_RT_SMP=${NAC_RT_SMP:-2}
export NAC_RT_TCG_THREAD=multi
export IB_WALL_DEADLINE_S=${IB_WALL_DEADLINE_S:-3000}
# B8 lottery (lead 2026-12-01): a stalled attempt is a labelled no-claim and the
# retry runs under a new label. IB_STALL_S: no carousel by then = stall.
export IB_STALL_S=${IB_STALL_S:-420}
export IB_BOOT_RETRIES=${IB_BOOT_RETRIES:-2}
exec python3 -u tools/instant_boot.py --mode "$MODE" --label "$LABEL" --deadline "$DEADLINE"
