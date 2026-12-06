#!/bin/sh
# nac-carplay-init-probe.sh - B6 / P5a: why the SHIPPED CarPlayApplication never
# reaches setClientProperties. Runs INSIDE the guest (chrooted rootfs) and
# prints ONE bounded block; every line is a measurement taken in this guest.
#
#   sh /tmp/nac/nac-carplay-init-probe.sh <log> <label> [settle] [app_path]
#
# What it answers, in the order the shipped code crosses them:
#   1. did the app reach its own start callback  -> CPAL_Main :: onStartApplication
#      and the diagnosis ctor  -> CPAL_Diag :: CCarPlayDiagnosis: pclInitLibrary
#   2. the EXACT gate inputs, printed by the shipped binary itself
#      -> CPAL_Diag :: ...appFwk_scGetFeatureCapValue = <N>
#      -> CPAL_Diag :: DIAG_DIPO_ON_OFF = <N>            (only when <N> == 1)
#      plus an independent read-only PCL readback of ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000
#   3. /proc/<pid>/maps for the relevant libraries, incl. which libCarPlayAL
#      image the process really has (path + sha256)
#   4. the QML entry question: .qml paths really opened (LD_PRELOAD open trace,
#      deduped) + the QML import dirs on disk
#   5. the process/thread state at sample time (state/wchan/syscall) so "the
#      log stops here" can be attributed instead of guessed
#
# Nothing is written except the app log and the reader's log in /tmp (RAM).
# No shipped byte is touched; the shim only interposes and forwards.
#
# Env knobs (all optional): CAPP_APP, CAPP_KEY, CAPP_SETTLE, CAPP_PRELOAD.
set -u

LOG=${1:-/tmp/nac-capp-init.log}
LABEL=${2:-probe}
SETTLE=${3:-150}
APP=${4:-${CAPP_APP:-/usr/share/ovip/CarPlayApplication/CarPlayApplication}}
KEY=${CAPP_KEY:-ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000}
PRE=${CAPP_PRELOAD:-/tmp/nac/libNacCappInit.so}
READER_LOG=/tmp/nac-capp-pcl.log
[ -r "$PRE" ] || PRE=

echo "CAPP_BEGIN label=$LABEL log=$LOG settle=$SETTLE app=$APP key=$KEY"

# ---- lane prerequisites (a missing master makes every result no-setup) -----
# rt-start.sh already waited for the master before it starts the HMI stack, but
# wait again here (bounded) so a slow B8 boot cannot be misread as an app stall.
n=0
while [ "$n" -lt 180 ]; do
    dbus-send --system --print-reply --reply-timeout=2000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner string:org.ovip.uifwk 2>/dev/null \
        | grep -q 'boolean true' && break
    n=$((n + 1))
    sleep 1
done
echo "CAPP_MASTER_WAIT wait=${n}s"
echo "CAPP_MASTER=$(dbus-send --system --print-reply --reply-timeout=3000 \
    --dest=org.freedesktop.DBus /org/freedesktop/DBus \
    org.freedesktop.DBus.NameHasOwner string:org.ovip.uifwk 2>/dev/null | grep -c 'boolean true')"
for svc in pers_admin_svc ssw_pers_cache_svc diagMgrProcess CarInfo HMISystemApplication; do
    echo "CAPP_SVC name=$svc pid=$(pidof "$svc" 2>/dev/null | tr ' ' ',' || true)"
done
echo "CAPP_SFW_XML=$( [ -r /usr/share/ovip/AppFwk/Ssw/Diag/SystemConfigurationService.xml ] && echo 1 || echo 0 )"
echo "CAPP_SFW_DBUS=$(dbus-send --system --print-reply --reply-timeout=2000 \
    --dest=org.freedesktop.DBus /org/freedesktop/DBus \
    org.freedesktop.DBus.NameHasOwner \
    string:com.contiautomotive.ssw.diag.ISystemConfigurationService 2>/dev/null | grep -c 'boolean true')"
if [ -r "$PRE" ]; then
    echo "CAPP_PRELOAD path=$PRE present=1 sha=$(sha256sum "$PRE" 2>/dev/null | cut -c1-16)"
else
    echo "CAPP_PRELOAD path=$PRE present=0"
fi
echo "CAPP_APP_FILE sha=$(sha256sum "$APP" 2>/dev/null | cut -c1-16)"

# ---- start the shipped app exactly as the stock drop-in does ----------------
# Platform: the unit says `-platform wayland`; wayland is masked in this lane,
# so the documented drop-in substitutes `offscreen` (same substitution as the
# HMI master/app). The rest of the unit's own environment is kept.
QT_QPA_PLATFORM=offscreen \
QT_LOGGING_RULES='*.debug=true' \
QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1 \
QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework:/usr/lib/ovip/AppFwk/Domains/HLS \
HOME=/home/root XDG_RUNTIME_DIR=/tmp \
NAC_CAPP_TRACE=1 NAC_CAPP_OPEN_TRACE=1 \
LD_PRELOAD="$PRE" \
    "$APP" -platform offscreen >"$LOG" 2>&1 &
p=$!
echo "CAPP_LAUNCH pid=$p platform=offscreen"

# ---- bounded settle: stop early if the app exits --------------------------
n=0
while [ "$n" -lt "$SETTLE" ]; do
    kill -0 "$p" 2>/dev/null || { echo "CAPP_EXITED after=${n}s"; break; }
    sleep 1
    n=$((n + 1))
done
echo "CAPP_ALIVE=$(kill -0 "$p" 2>/dev/null && echo 1 || echo 0) settle=${n}s"

# ---- 5. process / thread state -------------------------------------------
if [ -r "/proc/$p/status" ]; then
    grep -E '^(State|Threads|VmRSS|VmSize|SigQ)' "/proc/$p/status" 2>/dev/null \
        | sed 's/^/CAPP_STATUS /'
    echo "CAPP_WCHAN $(cat "/proc/$p/wchan" 2>/dev/null || echo -)"
    echo "CAPP_CMDLINE $(tr '\0' ' ' <"/proc/$p/cmdline" 2>/dev/null)"
    i=0
    for t in /proc/"$p"/task/*; do
        [ -d "$t" ] || continue
        i=$((i + 1))
        echo "CAPP_THREAD n=$i tid=${t##*/} comm=$(cat "$t/comm" 2>/dev/null) state=$(awk '{print $3}' "$t/stat" 2>/dev/null) wchan=$(cat "$t/wchan" 2>/dev/null)"
        [ "$i" -ge 20 ] && break
    done
fi

# ---- 3. mapped libraries -------------------------------------------------
if [ -r "/proc/$p/maps" ]; then
    echo "CAPP_MAPS_BEGIN"
    awk '{print $6}' "/proc/$p/maps" 2>/dev/null \
        | grep -E 'CarPlay|libHmi|libQt5|libEGL|libGLESv2|libssw|libpersistence|libSystemConfiguration|libNac|ATP' \
        | sort -u | sed 's/^/CAPP_MAP /'
    echo "CAPP_MAPS_END"
    al=$(awk '{print $6}' "/proc/$p/maps" 2>/dev/null | grep -m1 'libCarPlayAL')
    if [ -n "${al:-}" ] && [ -r "$al" ]; then
        echo "CAPP_AL_PATH=$al sha=$(sha256sum "$al" 2>/dev/null | cut -c1-16)"
    else
        echo "CAPP_AL_PATH=${al:-none}"
    fi
    echo "CAPP_SYSCFG_MAPPED=$(awk '{print $6}' "/proc/$p/maps" 2>/dev/null | grep -c 'libSystemConfigurationService')"
else
    echo "CAPP_MAPS_BEGIN"
    echo "CAPP_MAPS_END"
fi

# ---- 4. QML entry: what was opened + what exists -------------------------
echo "CAPP_OPEN_QML_COUNT=$(grep -c '^NAC_CAPP_OPEN_QML' "$LOG" 2>/dev/null | head -n 1)"
echo "CAPP_APP_FD_QML=$(ls -l /proc/"$p"/fd 2>/dev/null | grep -c '\.qml')"
ls -l /proc/"$p"/fd 2>/dev/null | sed -n 's/.*-> \(.*\.qml\)$/CAPP_FD_QML \1/p' | head -n 20
for d in /usr/lib/qt5/qml/Wave1 \
         /media/datastore/ui/HMIApplications/CarPlay \
         /media/datastore/ui/HMIApplications/CarPlay/qml \
         /usr/lib/qt5/qml/CarPlayApi; do
    if [ -d "$d" ]; then
        echo "CAPP_QMLDIR present=$d n=$(ls "$d" 2>/dev/null | wc -l | tr -d ' ')"
    else
        echo "CAPP_QMLDIR missing=$d"
    fi
done

# ---- 2b. independent read-only PCL readback ------------------------------
# A sacrificial process: the shim constructor does pclInitLibrary() +
# pclKeyGetSize() + pclKeyReadData() and prints the raw bytes. The app's own
# read is the same API (libCarPlayAL @0x37d852a8); this is the cross-check.
if [ -r "$PRE" ]; then
    echo "CAPP_PCL_READER_BEGIN"
    NAC_CAPP_PCL_READ_KEY="$KEY" NAC_CAPP_PCL_APP=ovip-sys-conn-carplay \
        LD_PRELOAD="$PRE" /bin/busybox sleep 2 >"$READER_LOG" 2>&1
    sed 's/^/CAPP_READER /' "$READER_LOG" 2>/dev/null | head -n 20
    echo "CAPP_PCL_READER_END"
fi

# ---- 1+2. the app's own log: FIRST non-probe lines, then the whole log ---
if [ -r "$LOG" ]; then
    echo "CAPP_LOG_BYTES=$(wc -c <"$LOG" | tr -d ' ')"
    echo "CAPP_LOG_LINES=$(wc -l <"$LOG" | tr -d ' ')"
    # Short, unambiguous gate markers derived from the app's own log lines.
    # They stay inside the serial line budget even when the qDebug text wraps.
    cap=$(grep -o 'appFwk_scGetFeatureCapValue = [-0-9]*' "$LOG" 2>/dev/null | tail -n 1 | sed 's/.*= //')
    dipo=$(grep -o 'DIAG_DIPO_ON_OFF = [-0-9]*' "$LOG" 2>/dev/null | tail -n 1 | sed 's/.*= //')
    echo "CAPP_GATE_CAP=${cap:-none}"
    echo "CAPP_GATE_DIPO=${dipo:-none}"
    grep -q 'Carplay Feature NOT available' "$LOG" 2>/dev/null && echo CAPP_GATE_FEATURE=not-available
    grep -q 'Carplay Feature coded available' "$LOG" 2>/dev/null && echo CAPP_GATE_FEATURE=coded
    grep -q 'CarPlay session is not enabled' "$LOG" 2>/dev/null && echo CAPP_GATE_DECISION=stopApplication
    grep -q 'CPAL_Diag :: CCarPlayDiagnosis: pclInitLibrary' "$LOG" 2>/dev/null && echo CAPP_GATE_REACHED=diagnosis-ctor
    grep -q 'CPAL_Main :: onStartApplication' "$LOG" 2>/dev/null && echo CAPP_GATE_REACHED=onStartApplication
    first=$(grep -vE '^(NAC_CAPP_|NAC_RT_|NAC_BRIDGE_CONNECT|NAC_CARPLAY_PROFILE_)' "$LOG" 2>/dev/null | head -n 1)
    case "$first" in
        'CPAL_Main :: onStartApplication'*) echo CAPP_FIRST_CLASS=onStartApplication ;;
        QInotify*) echo CAPP_FIRST_CLASS=qinotify ;;
        '') echo CAPP_FIRST_CLASS=none ;;
        *) echo CAPP_FIRST_CLASS=other ;;
    esac
    echo "CAPP_GATE_LINES_BEGIN"
    grep -E 'CPAL_|CarPlay session|Carplay Feature|DIAG_DIPO|Null Cfg pointer|readSingleByteKey|Error while reading' "$LOG" 2>/dev/null | head -n 30
    echo "CAPP_GATE_LINES_END"
    echo "CAPP_FIRST_NONPROBE_BEGIN"
    grep -vE '^(NAC_CAPP_|NAC_RT_|NAC_BRIDGE_CONNECT|NAC_CARPLAY_PROFILE_)' "$LOG" 2>/dev/null | head -n 8
    echo "CAPP_FIRST_NONPROBE_END"
    echo "CAPP_LOG_BEGIN"
    head -n 400 "$LOG" 2>/dev/null
    echo "CAPP_LOG_END"
else
    echo "CAPP_LOG_BYTES=missing"
fi

echo "CAPP_ALIVE_END=$(kill -0 "$p" 2>/dev/null && echo 1 || echo 0)"
# Two words, marked once: the dots keep the guest shell from treating the
# marker as an unterminated command line (trap recorded in FLEET-BRIEF).
echo CAPP_END dot=".FF" label="$LABEL"
