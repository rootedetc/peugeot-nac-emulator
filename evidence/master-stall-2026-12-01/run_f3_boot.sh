#!/bin/sh
# f3 (master-stall, B8) gated boot. Usage: run_f3_boot.sh <attempt-label>
# One QEMU, slot 2 (NAC_QEMU_SLOT_PREF=2 -> ports 5655+), snapshot=on, no host
# park port; raw diagnostic combined lane. The console ends up in
# <repo>/evidence/master-stall-2026-12-01/<label>/console.log.
set -eu
python3 tools/check_rootfs_image.py | tee /dev/stderr | grep -q ROOTFS_IMAGE_OK || { echo "f3: refusing to boot on a MISMATCH/MISSING rootfs image"; exit 3; }
cd "$(dirname "$0")/../.."
label=${1:?attempt label}
out=evidence/master-stall-2026-12-01/$label
test -e "$out" && { echo "refusing to reuse $out"; exit 2; }
mkdir -p "$out"
run=/tmp/nac-f3-$label
rm -rf "$run"; mkdir -p "$run"
export NAC_RT_ASSETS_STAGED=1 NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=2
export NAC_RT_PORT=5655 NAC_RT_HMI_PORT=5655 NAC_RT_APP_PORT_BASE=5656
export NAC_RT_MODE=combined NAC_RT_SMP=2 NAC_RT_TCG_THREAD=multi \
 NAC_RT_W=1920 NAC_RT_H=720 NAC_RT_COMPOSE=1 NAC_RT_STATUSBAR_SHOW=1 \
 NAC_RT_CAROUSEL_TEST=1 NAC_RT_CAROUSEL_KEEP_OPEN=1 NAC_RT_SUPPRESS_ONOFF=1 \
 NAC_RT_PEUGEOT_WELCOME=1 NAC_RT_TRACE_HMI=1 NAC_RT_SCREEN_DEBUG=1 \
 NAC_RT_DBUS_TRACE=0 NAC_RT_DBUS_WATCH=1 NAC_RT_DBUS_WATCH_SECS=3600 \
 NAC_RT_APPS=auto NAC_RT_SIDEBAR_SETTINGS_APP=0 NAC_RT_GROUP_PLUGINS=internal \
 NAC_RT_HMI_TAIL=1 NAC_RT_DLT=0 NAC_TILE_MAX_APPS=2 \
 NAC_RT_SYSTEMD_SHIM=1 NAC_RT_SEED_LUC=1 NAC_RT_LUC_SESSION=1 NAC_RT_FAKE_UNITS=1 \
 NAC_RT_SEED_HMI_LUC=1 NAC_RT_SEED_RCT=1 NAC_RT_STAT_SPY=1 \
 NAC_RT_LUC_PROBE=1 NAC_RT_LUC_PROBE_SILENT=1 NAC_W1_ONCE=1 \
 NAC_RT_TILE_LUC_SET_APP=1 NAC_RT_APP_SERVICES=1 NAC_W1_BROKER_HOOK=1 \
 NAC_RT_STREAM_PARK=0 NAC_RT_CRASH_PRELOAD=1 NAC_RT_MASTER_OWN_WAIT_SECS=90 \
 SIX_BOOT_RETRIES=3 NAC_MASTER_GUARD=1
date -u +'f3 boot %Y-%m-%dT%H:%M:%SZ label='"$label" > "$out/started.txt"
# One QEMU per attempt; a boot that never reaches the master verdict is a
# stall (B8) and costs a retry, not the run: up to SIX_BOOT_RETRIES (3).
attempt=1
while [ "$attempt" -le "${SIX_BOOT_RETRIES:-3}" ]; do
    r="$run-a$attempt"
    rm -rf "$r"; mkdir -p "$r"
    echo "f3 attempt=$attempt run-dir=$r" | tee "$out/attempt$attempt.txt"
    sh tools/qemu_gate.sh python3 -u tools/qemu_rt3.py \
       --run-dir "$r" --console-commands \
       > "$out/lane-stdout-attempt$attempt.log" \
       2> "$out/lane-stderr-attempt$attempt.log" || true
    cp "$r/console.log" "$out/console-attempt$attempt.log" 2>/dev/null || true
    verdict=$(grep -E 'NAC_MASTER_WAIT owned=[01]' "$out/console-attempt$attempt.log" 2>/dev/null | tail -1)
    if [ -n "$verdict" ]; then
        echo "f3 attempt=$attempt verdict: $verdict"
        cp "$out/console-attempt$attempt.log" "$out/console.log"
        echo "f3_verdict_attempt=$attempt" > "$out/verdict.txt"
        break
    fi
    echo "f3 attempt=$attempt no master verdict (stall) -> retry" | tee -a "$out/attempt$attempt.txt"
    attempt=$((attempt+1))
done
date -u +'f3 boot end %Y-%m-%dT%H:%M:%SZ' > "$out/ended.txt"
[ -s "$out/console.log" ] || echo "no console.log" > "$out/CONSOLE-MISSING"
echo "f3: console -> $out/console.log ($(wc -l < "$out/console.log" 2>/dev/null || echo 0) lines)"
