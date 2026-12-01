#!/bin/sh
# Guest-side evidence probe for B6 ("why does the SHIPPED CarPlayApplication
# never reach setClientProperties?"), f3-carplay-b6.
#
# Runs INSIDE the guest (chrooted rootfs, combined lane) as
#   /tmp/nac/f3-carplay-probe.sh <app_log> <label> [preload_path]
# and prints ONE bounded block on the serial console per invocation. Every line
# is a measurement taken in this guest: no value is composed on the host.
#
# It answers the four questions the task asks, in order:
#   1. the app's FIRST non-bridge log line (the point where the shipped AL
#      reports that it refuses to start), plus the full log;
#   2. /proc/<pid>/maps filtered for CarPlay / AL / HMI / Qt modules - proves
#      which image of each module the process actually has;
#   3. whether the QML entry is ever opened (search_addpath / QML loads) and
#      which QML/import directories exist;
#   4. CAPP_* counters and process state over the same window.
#
# Nothing is written into firmware bytes: the probe only reads. An optional
# preload path (copied into /tmp) is reported as loaded=1 only when the
# process really has that .so mapped.
set -u

APP_LOG=${1:-/tmp/nac-combined-app-1.log}
LABEL=${2:-probe}
PRELOAD=${3:-}

echo "F3_CAPP_BEGIN label=$LABEL log=$APP_LOG"

# ---- 4. process state -----------------------------------------------------
APP_PID=""
for p in /proc/[0-9]*; do
    pid=${p#/proc/}
    if [ -r "$p/cmdline" ] && tr '\0' ' ' <"$p/cmdline" 2>/dev/null | grep -q CarPlayApplication; then
        APP_PID=$pid
        break
    fi
done
echo "F3_APP_PID=${APP_PID:-none}"
if [ -n "$APP_PID" ] && [ -r "/proc/$APP_PID/stat" ]; then
    # field 3 = state (R/S/D/T/Z), field 23/24 = vsize/rss pages
    awk '{print "F3_APP_STATE state=" $3 " ppid=" $4 " nthreads=" $20}' "/proc/$APP_PID/stat" 2>/dev/null
fi
echo "F3_APP_THREADS=$(ls -d /proc/"${APP_PID:-0}"/task/* 2>/dev/null | wc -l | tr -d ' ')"
echo "F3_APP_FDS=$(ls /proc/"${APP_PID:-0}"/fd 2>/dev/null | wc -l | tr -d ' ')"
echo "F3_APP_WCHAN n=$(cat /proc/"${APP_PID:-0}"/wchan 2>/dev/null || echo '-')"

# ---- 2. mapped CarPlay / AL / HMI / Qt modules ---------------------------
if [ -n "$APP_PID" ] && [ -r "/proc/$APP_PID/maps" ]; then
    echo "F3_MAPS_BEGIN"
    awk '{print $6}' "/proc/$APP_PID/maps" 2>/dev/null \
        | grep -E 'CarPlay|libHmi|libHMIMaster|libQt5|libEGL|libGLESv2|libGAL|wayland|libNac|ATP|libssw' \
        | sort -u | sed 's/^/F3_MAP /'
    echo "F3_MAPS_END"
    # which copy of the AL image is in this process
    awk '{print $6}' "/proc/$APP_PID/maps" 2>/dev/null | grep -F 'libCarPlayAL' | sort -u \
        | sed 's/^/F3_MAP_AL /'
    if [ -n "$PRELOAD" ]; then
        if awk '{print $6}' "/proc/$APP_PID/maps" 2>/dev/null | grep -qF "$PRELOAD"; then
            echo "F3_PRELOAD_MAPPED path=$PRELOAD loaded=1"
        else
            echo "F3_PRELOAD_MAPPED path=$PRELOAD loaded=0"
        fi
    fi
else
    echo "F3_MAPS_BEGIN"
    echo "F3_MAPS_END"
fi

# ---- 3. QML / import paths ------------------------------------------------
for d in /media/datastore/ui/HMIApplications/CarPlay \
         /media/datastore/ui/HMIApplications/CarPlay/qml \
         /media/datastore/ui/HMIApplications/CarPlay/qml/CarPlayHMILib \
         /usr/lib/qt5/qml/CarPlayApi \
         /usr/lib/qt5/qml/CarPlayApiTest \
         /usr/lib/qt5/qml/Wave1; do
    if [ -d "$d" ]; then echo "F3_QMLDIR present=$d entries=$(ls "$d" | wc -l | tr -d ' ')";
    else echo "F3_QMLDIR missing=$d"; fi
done
if [ -n "$APP_PID" ] && [ -r "/proc/$APP_PID/fd" ]; then
    echo "F3_APP_OPEN_QML n=$(ls -l /proc/"$APP_PID"/fd 2>/dev/null | grep -c '\.qml')"
fi
# CarPlay qml resources that already live INSIDE the shipped binaries
for f in /usr/share/ovip/CarPlayHMILib/libCarPlayHMILib.so.1.0.0 \
         /usr/lib/ovip/AppFwk/Domains/libCarPlayAppFwkService.so; do
    if [ -r "$f" ]; then
        echo "F3_QML_IN_BINARY file=$(basename "$f") n=$(grep -ac 'SkinLogic.qml' "$f" 2>/dev/null)"
    fi
done

# ---- 1. the app log, in full + the first non-bridge line -----------------
if [ -r "$APP_LOG" ]; then
    echo "F3_LOG_BYTES=$(wc -c <"$APP_LOG" | tr -d ' ')"
    echo "F3_LOG_LINES=$(wc -l <"$APP_LOG" | tr -d ' ')"
    FIRST=$(grep -vE '^(NAC_RT_BRIDGE_LOADED|NAC_CARPLAY_PROFILE_|NAC_BRIDGE_CONNECT|NAC_RT_STREAM_|NAC_RT_HOOK_|NAC_RT_PBUFFER_|NAC_RT_CAPTURE_SKIP|NAC_RT_COMPOSE|NAC_RT_PEUGEOT|NAC_RT_WM_)' "$APP_LOG" 2>/dev/null | head -n 3)
    echo "F3_FIRST_NONBRIDGE_BEGIN"
    printf '%s\n' "${FIRST:-<none>}"
    echo "F3_FIRST_NONBRIDGE_END"
    echo "F3_LOG_BEGIN"
    cat "$APP_LOG" 2>/dev/null
    echo "F3_LOG_END"
else
    echo "F3_LOG_BYTES=missing"
fi

# Two words, marked once: the dots keep the guest shell from treating the
# marker as an unterminated command line (trap recorded in FLEET-BRIEF).
echo F3_CAPP_END dot=".FF" label="$LABEL"
