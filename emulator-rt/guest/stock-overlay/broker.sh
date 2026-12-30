#!/bin/sh
# broker.sh --- W5 stock-systemd status-line broker/registration probe.
#
# The stock HMI resolves IInternalApp/ISettings through the Qt Service
# Framework (HmiAfwkService -> libHmiAfwkService.so) and registers its internal
# client on the real master (org.ovip.uifwk, /Public/Broker). This unit
# performs the same ClientBroker sequence as the car / W1 lane, then delivers
# the two genuine WHD status-line groups (time, outside temperature):
#
#   allocateBroker       V:s:HMIInternalApplication   (ClientId struct)
#   sltStartSession      V:s:HMIInternalApplication s:HmiSessionState
#                        s:HmiSessionState b:1
#   sltInitializationDone V:s:HMIInternalApplication
#   setHMIInternalAppId  V:s:HMIInternalApplication   <- adaptor trigger
#   sltLUCEnable
#   sltAlive             V:s:HMIInternalApplication s:HmiSessionState
#   sltMainScreenActive  V:s:HMIInternalApplication s:HmiSessionState
#   sltAddStatusLineGroup V:s:HMIInternalApplication i:0|1 s:qrc:/...WHD.qml
#
# It is diagnostic only: no guest rootfs file is modified, no UI is drawn
# here. libNacDbusCall.so is the variant-capable client (dbus-send 1.8 cannot
# express variants); libNacHmiRegister.so is preloaded into the HMI to trace
# QSF's own loadInterface() result for the HmiAfwk interfaces.
#
# Env: NAC_FULLOS_BROKER_SECS (default 90) bounds the re-send loop.
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export LANG=C LC_ALL=C
export DBUS_SYSTEM_BUS_ADDRESS=${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}

DEST=org.ovip.uifwk
BPATH=/Public/Broker
BIFACE=org.ovip.uifwk.clientbroker
APP=HMIInternalApplication
QML_TIME=qrc:/InternalGroups/SETTINGS_0001_Group_TimeLogic_WHD.qml
QML_TEMP=qrc:/InternalGroups/SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml
CALL=/tmp/nac/libNacDbusCall.so
SHM=/tmp/nac/libNacStatuslineShm.so
SNIFF=/tmp/nac/libNacSignalSniff.so
IDEST=com.ovip.uifwk.internalApplicationService
IPATH=/com/ovip/uifwk/internalApplicationService
SECS=${NAC_FULLOS_BROKER_SECS:-90}

# One ListNames reply answers every ownership check in a poll tick. Under ARM
# TCG each dbus-send is a full process start; the HMI queue used to pay one
# NameHasOwner per pending app per second. Cache is opt-in per tick so a
# one-shot owned() never observes a stale bus snapshot.
_nac_bus_names=

refresh_bus_names() {
    _nac_bus_names=$(/usr/bin/dbus-send --system --print-reply --reply-timeout=2000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.ListNames 2>/dev/null) || _nac_bus_names=
    case "$_nac_bus_names" in
        *'string "'*) ;;
        *) _nac_bus_names= ;;
    esac
}

clear_bus_names() {
    _nac_bus_names=
}

owned() {
    if [ -n "$_nac_bus_names" ]; then
        case "$_nac_bus_names" in
            *"\"$1\""*) return 0 ;;
        esac
        return 1
    fi
    _owned_reply=$(/usr/bin/dbus-send --system --print-reply --reply-timeout=2000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner "string:$1" 2>/dev/null)
    case "$_owned_reply" in
        *'boolean true'*) return 0 ;;
        *'boolean false'*) return 1 ;;
    esac
    # ListNames fallback: some dbus-send builds print the owner list even when
    # NameHasOwner is unavailable to this shell.
    refresh_bus_names
    if [ -n "$_nac_bus_names" ]; then
        case "$_nac_bus_names" in
            *"\"$1\""*) clear_bus_names; return 0 ;;
        esac
        clear_bus_names
        return 1
    fi
    return 1
}

proc_pid() {
    want=$1
    short=$want
    if [ "${#want}" -gt 15 ]; then
        _proc_tail=${want#???????????????}
        short=${want%"$_proc_tail"}
    fi
    for d in /proc/[0-9]*; do
        [ -r "$d/comm" ] || continue
        comm=
        IFS= read -r comm 2>/dev/null <"$d/comm" || continue
        case "$comm" in
            "$short"*) echo "${d#/proc/}"; return 0 ;;
        esac
    done
    return 1
}

introspect_has() {   # path interface [destination] [timeout_ms] -> 0 on reply
    _intro_reply=$(/usr/bin/dbus-send --system --print-reply --reply-timeout="${4:-3000}" \
        --dest="${3:-$DEST}" "$1" org.freedesktop.DBus.Introspectable.Introspect 2>/dev/null)
    case "$_intro_reply" in
        *"interface name=\"$2\""*) return 0 ;;
    esac
    return 1
}

# A single timed-out introspection is not proof that the HMI main thread is
# wedged: under TCG one reply can miss its deadline while the Qt loop is merely
# busy (2026-12-20: one `NAC_STOCK_SETTINGS=unresponsive_hmi` then skipped
# Settings, Media, Drive, Phone and Internet for the rest of the boot). Retry
# inside a small bounded window before an app is skipped. The check itself is
# unchanged: it still requires the real bus names AND a live introspection.
HMI_PROBE_TRIES=${NAC_STOCK_HMI_PROBE_TRIES:-3}
case "$HMI_PROBE_TRIES" in
    ''|*[!0-9]*) HMI_PROBE_TRIES=3 ;;
esac
[ "$HMI_PROBE_TRIES" -lt 1 ] && HMI_PROBE_TRIES=1
[ "$HMI_PROBE_TRIES" -gt 6 ] && HMI_PROBE_TRIES=6
hmi_probe_attempts=0

stock_hmi_responsive() {
    # UIAP can own its name while its Qt main thread is blocked. Starting
    # another HMI process at that point introduces another zone watchdog peer.
    # Under ARM TCG the first Qt init can take >3 s to answer; retry up to
    # HMI_PROBE_TRIES with a generous per-reply timeout.
    hmi_probe_attempts=0
    while [ "$hmi_probe_attempts" -lt "$HMI_PROBE_TRIES" ]; do
        hmi_probe_attempts=$((hmi_probe_attempts + 1))
        refresh_bus_names
        if owned "$DEST" && owned "$IDEST" &&
                introspect_has "$IPATH" "$IDEST" "$IDEST" "${NAC_STOCK_HMI_PROBE_MS:-15000}"; then
            clear_bus_names
            if [ "${home_announced:-0}" = 0 ]; then
                read -r stamp _rest < /proc/uptime
                echo "NAC_FULLOS_MILESTONE name=HOME_READY guest_s=$stamp source=hmi_introspection"
                home_announced=1
            fi
            return 0
        fi
        clear_bus_names
        [ "$hmi_probe_attempts" -lt "$HMI_PROBE_TRIES" ] && sleep 1
    done
    return 1
}

maps() {   # pid tag -> one line per matching library/qsf-db file
    pid=$1
    tag=$2
    [ -r "/proc/$pid/maps" ] || {
        echo "NAC_FULLOS_HMIAFKW_MAPS tag=$tag pid=$pid state=absent"
        return 0
    }
    # One grep+awk pass: the old per-line shell loop paid a TCG context
    # switch per maps line (hundreds of lines) whenever the broker sampled
    # the HMI/master.
    grep -aE '/libHmiAfwkService\.so|/libQt5ServiceFramework\.so|/libqsqlite\.so|/libInternalApplicationGroupPlugin\.so|/libInternalApplicationService\.so|/libHmiCommon\.so|/libAfwDateTimeService\.so|/libHMIInternalApplication\.so|QtServiceFramework_5\.5_system\.db' \
        "/proc/$pid/maps" 2>/dev/null |
        awk -v tag="$tag" -v pid="$pid" '{
            n++; path=$6; sub(/^.*\//, "", path);
            print "NAC_FULLOS_HMIAFKW_MAP tag=" tag " pid=" pid " base=" $1 " lib=" path
        } END {
            print "NAC_FULLOS_HMIAFKW_MAPS tag=" tag " pid=" pid " entries=" n+0
        }'
}

fd_check() {   # pid tag -> QSF sqlite DB fd (opened only during lookup)
    pid=$1
    tag=$2
    found=0
    for fd in "/proc/$pid/fd"/*; do
        # SQLite databases are regular files. Skip sockets, pipes and devices
        # before paying for an external readlink under TCG.
        [ -f "$fd" ] || continue
        target=$(readlink "$fd" 2>/dev/null) || continue
        case "$target" in
            *QtServiceFramework*|*services.db*)
                echo "NAC_FULLOS_HMIAFKW_DB tag=$tag pid=$pid fd=${fd##*/} path=$target"
                found=$((found + 1))
                ;;
        esac
    done
    echo "NAC_FULLOS_HMIAFKW_DB tag=$tag pid=$pid open=$found"
}

broker_call() {   # method [spec ...]
    method=$1
    shift
    spec="$DEST|$BPATH|$BIFACE.$method"
    for s in "$@"; do spec="$spec|$s"; done
    if [ "${NAC_STOCK_FOREGROUND:-0}" = 1 ]; then
        reply=$(NAC_DBUS_CALL_WAIT_MS=3000 NAC_DBUS_CALL="$spec" \
            LD_PRELOAD="$CALL" /bin/busybox true 2>&1)
        echo "NAC_FULLOS_BROKER_CALL method=$method args=$* reply=${reply:-missing}"
        return
    fi
    DBUS_SYSTEM_BUS_ADDRESS="$DBUS_SYSTEM_BUS_ADDRESS" NAC_DBUS_CALL="$spec" \
        LD_PRELOAD="$CALL" /usr/bin/timeout 30 /bin/busybox true >/dev/null 2>&1
    echo "NAC_FULLOS_BROKER_CALL method=$method args=$*"
}

statusline_internal_probe() {
    # The internal D-Bus service exposes a deprecated group-id-only slot.
    # Inspect the real object here. QML paths travel through ClientBroker.
    echo "NAC_FULLOS_STATUSLINE_PROBE begin dest=$IDEST internal_service=$(owned "$IDEST" && echo 1 || echo 0)"
    echo "NAC_FULLOS_STATUSLINE_XML path=$IPATH"
    if xml=$(/usr/bin/dbus-send --system --print-reply --reply-timeout=3000 \
        --dest="$IDEST" "$IPATH" org.freedesktop.DBus.Introspectable.Introspect 2>&1); then
        printf '%s\n' "$xml" |
            grep -aoE 'interface name="[^"]+"|method name="[^"]+"|<arg[^>]*>' |
            head -n 40
    else
        echo "NAC_FULLOS_STATUSLINE_XML_FAILED path=$IPATH reply=$xml"
    fi
    echo "NAC_SHM_PROBE_BEGIN"
    head -n 30 /proc/sysvipc/shm 2>/dev/null
    ls -la /tmp 2>/dev/null | grep -aiE 'qipc|shared'
    ls -la /dev/shm 2>/dev/null | head -n 20
    echo "NAC_SHM_PROBE_END"
    statusline_shm read
    for pair in master:UIFwkMasterProcess hmi:HMIInternalApplication; do
        tag=${pair%%:*}
        want=${pair#*:}
        pid=$(proc_pid "$want" 2>/dev/null)
        grep -a 'libInternalApplicationService\|libHmiCommon' "/proc/${pid:-0}/maps" 2>/dev/null |
            while IFS= read -r line; do
                echo "NAC_FULLOS_STATUSLINE_MAP tag=$tag pid=${pid:-0} $line"
            done
    done
}

# Cached initrds can carry the old helper. Only the exact-key helper honors
# write-keyed; the old one treats it as a read and cannot corrupt another SHM.
statusline_shm() {   # read|write-keyed -> real StatusLineSharedMemory records
    [ -r "$SHM" ] || return 0
    NAC_STATUSLINE_MODE=$1 \
    NAC_STATUSLINE_OWNER="$APP" \
    NAC_STATUSLINE_TIME="$QML_TIME" \
    NAC_STATUSLINE_TEMP="$QML_TEMP" \
    LD_PRELOAD="$SHM" /usr/bin/timeout 20 /bin/busybox true || \
        echo "NAC_FULLOS_STATUSLINE_SHM_FAILED mode=$1 rc=$?"
}

settings_shm() {     # write the SettingsSharedMemory temperature inputs
    [ -r "$SHM" ] || return 0
    NAC_STATUSLINE_MODE=settings-write LD_PRELOAD="$SHM" \
        /usr/bin/timeout 20 /bin/busybox true || \
        echo "NAC_FULLOS_STATUSLINE_SHM_TIMEOUT mode=settings-write"
}

internal_introspect() {
    echo "NAC_FULLOS_STATUSLINE_IFACE dest=$IDEST owner=$(owned "$IDEST" && echo 1 || echo 0)"
    /usr/bin/dbus-send --system --print-reply --reply-timeout=3000 \
        --dest="$IDEST" "$IPATH" org.freedesktop.DBus.Introspectable.Introspect 2>/dev/null |
        grep -aoE 'interface name="[^"]+"|method name="[^"]+"' |
        head -n 20 |
        while IFS= read -r line; do
            echo "NAC_FULLOS_STATUSLINE_XML $line"
        done
}

hmi_afwk_state() {   # -> prints the three real introspection results
    internal=0
    settings=0
    rootcom=0
    introspect_has /com/ovip/afw/HmiAfwk/InternalAppInterface \
        com.ovip.afw.HmiAfwk.InternalAppInterface && internal=1
    introspect_has /com/ovip/afw/HmiAfwk/SettingsInterface \
        com.ovip.afw.HmiAfwk.SettingsInterface && settings=1
    introspect_has /com com.ovip.afw.HmiAfwk.InternalAppInterface && rootcom=1
    echo "NAC_FULLOS_HMIAFKW_STATE internal=$internal settings=$settings com=$rootcom"
}

echo "NAC_FULLOS_BROKER_BEGIN pid=$$"
# Boot-splash milestones (interactive lanes only; absent on headless runs).
[ -d /run/nac-boot/milestones ] && : > /run/nac-boot/milestones/75-broker 2>/dev/null
[ -r "$CALL" ] || { echo "NAC_FULLOS_BROKER_MISSING path=$CALL"; exit 0; }

# The master registers org.ovip.uifwk + /Public/Broker in sltHMIMasterInitialized.
# Under TCG the master can take minutes to open /Public/Broker; the old 60 s
# cap made this unit give up just before the master was usable (stock-lane
# PASS with organ.ovip.uifwk owned but nac-broker.service failed).
MWAIT=${NAC_FULLOS_BROKER_MASTER_SECS:-240}
i=0
while [ "$i" -lt "$MWAIT" ]; do
    refresh_bus_names
    if owned "$DEST" && /usr/bin/dbus-send --system --print-reply --reply-timeout=2000 \
            --dest="$DEST" "$BPATH" org.freedesktop.DBus.Introspectable.Introspect \
            >/dev/null 2>&1; then
        break
    fi
    i=$((i + 1))
    sleep 1
done
clear_bus_names
echo "NAC_FULLOS_BROKER_MASTER owner=$(owned "$DEST" && echo 1 || echo 0) wait=${i}s"

master=$(proc_pid UIFwkMasterProcess)
echo "NAC_FULLOS_HMIAFKW_PIDS master=${master:-0} hmi=$(proc_pid HMIInternalApplication || echo 0)"
[ -n "${master:-}" ] && maps "$master" master
[ -n "${master:-}" ] && fd_check "$master" master

echo "NAC_FULLOS_HMIAFKW_BEFORE"
hmi_afwk_state

# Wait for the internal service before the W1 sequence. W69 A/B lost
# status chrome without the replays, even with the native name owned.
hmi=""
i=0
HWAIT=${NAC_FULLOS_BROKER_HMI_SECS:-240}
while [ "$i" -lt "$HWAIT" ]; do
    refresh_bus_names
    # Avoid a full /proc scan on every tick before the service registers.
    if owned "$IDEST"; then
        hmi=$(proc_pid HMIInternalApplication)
        [ -n "$hmi" ] && break
    fi
    i=$((i + 1))
    sleep 1
done
clear_bus_names
[ -n "$hmi" ] || hmi=$(proc_pid HMIInternalApplication)
echo "NAC_FULLOS_BROKER_HMI hmi=${hmi:-0} internal_service=$(owned "$IDEST" && echo 1 || echo 0) wait=${i}s"
if [ -n "${hmi:-}" ]; then
    [ -d /run/nac-boot/milestones ] && : > /run/nac-boot/milestones/85-hmi-internal 2>/dev/null
    maps "$hmi" hmi
    fd_check "$hmi" hmi
fi
echo "NAC_FULLOS_HMIAFKW_AFTER step=hmi-ready"
hmi_afwk_state

# Seed the temperature availability/value early: the HMI's SettingsSharedMemory
# segment exists as soon as the HMI's SettingsImpl starts (the getter is already
# being called), but the status-bar group binds later and the old placement of
# this write after the status-line group calls landed too late (run2 wrote
# avail=2 at ~300 s, after the group had already read 0). A second write below
# remains the final value. Data-only; no pixel is drawn here.
echo "NAC_FULLOS_SETTINGS_SHM_EARLY"
settings_shm

# Record the stock endpoint and SHM state before broker registration.
statusline_internal_probe

# Match services.d/15-app-services.sh w1_sequence once on native Wayland.
session_target=$IDEST
if [ "${NAC_STOCK_FOREGROUND:-0}" = 1 ]; then
    session_target=HmiSessionState
fi
broker_call allocateBroker "V:s:$APP"
broker_call sltStartSession "V:s:$APP" "s:HmiSessionState" "s:$session_target" "b:1"
broker_call sltInitializationDone "V:s:$APP"
broker_call setHMIInternalAppId "V:s:$APP"
if [ "${NAC_STOCK_FOREGROUND:-0}" = 1 ]; then
    /usr/bin/dbus-send --system --print-reply --reply-timeout=3000 \
        --dest=org.ovip.uifwk /Public/Broker org.ovip.uifwk.clientbroker.sltLUCEnable \
        >/dev/null && echo NAC_STOCK_WAYLAND_LUC_ENABLE=1 || echo NAC_STOCK_WAYLAND_LUC_ENABLE=0
    broker_call sltAlive "V:s:$APP" "s:HmiSessionState"
    broker_call sltMainScreenActive "V:s:$APP" "s:HmiSessionState"
fi

# Genuine WHD time/temperature group QML resources from
# libInternalApplicationGroupPlugin.so. Arm the signal logger before the calls
# so the master's sgnShowStatusLineGroup emission (or its absence) is visible.
if [ -r "$SNIFF" ] && [ ! -e /run/nac-full/fast-cold ]; then
    NAC_SNIFF_SECS=20 NAC_SNIFF_MATCH="path='/Public/Broker'" \
        LD_PRELOAD="$SNIFF" /bin/busybox true &
    sleep 1
fi
broker_call sltAddStatusLineGroup "V:s:$APP" "i:0" "s:$QML_TIME"
broker_call sltAddStatusLineGroup "V:s:$APP" "i:1" "s:$QML_TEMP"
if [ -e /run/nac-full/fast-cold ]; then
    stock_hmi_responsive || echo NAC_FAST_COLD_HMI_PROBE=pending
else
    sleep 1
fi
echo "NAC_FULLOS_HMIAFKW_AFTER step=groups"
hmi_afwk_state
settings_shm
statusline_shm read
# Fallback delivery: the master's QSF adaptor objects are absent under QEMU,
# so the HMI's ClientBrokerProxy slot may never run. Write the same two records
# (stock path, stock owner id) directly into StatusLineSharedMemory. The
# status-bar QML and the group QML are the real stock resources.
statusline_shm write-keyed
statusline_shm read
[ -d /run/nac-boot/milestones ] && : > /run/nac-boot/milestones/90-status-line 2>/dev/null

# Keep the group delivery fresh while the HMI creates/attaches the status-bar
# screens. Opt-in (default 0): the loop's per-tick introspection + SHM calls can
# block for minutes under TCG, which made the whole unit hit its start timeout
# and fail *after* the groups had already been delivered. The first delivery
# above is the unit's job; refresh is an experiment, not a requirement.
SECS=${NAC_FULLOS_BROKER_REFRESH_SECS:-0}
n=0
while [ "$n" -lt "$SECS" ]; do
    n=$((n + 2))
    sleep 2
    hmi=$(proc_pid HMIInternalApplication)
    if [ $((n % 10)) -eq 0 ]; then
        echo "NAC_FULLOS_BROKER_TICK t=${n}s hmi=${hmi:-0}"
        hmi_afwk_state
        broker_call setHMIInternalAppId "V:s:$APP"
        broker_call sltAddStatusLineGroup "V:s:$APP" "i:0" "s:$QML_TIME"
        broker_call sltAddStatusLineGroup "V:s:$APP" "i:1" "s:$QML_TEMP"
        # Re-write the SHM records too: the HMI (re)creates/initialises the
        # segment when its status-bar screens attach, which can zero records
        # written earlier (m5-20261125-005452 showed all groups flag=0).
        settings_shm
        statusline_shm write-keyed
        statusline_shm read
    fi
done

# Settings is also the master's cold fallbackLUC target. Gate its shipped
# Wayland service prestart on NAC_STOCK_SETTINGS_START=1 (default 0): in W71/W72
# unconditional SettingsApp prestart crashed with wd_trigger core dumps (68-100 MB)
# during report collection on unrelated boots. Bound the wait and keep HOME independent.
if [ "${NAC_STOCK_FOREGROUND:-0}" = 1 ]; then
    hmi_apps_enabled=0
    case "${NAC_STOCK_HMI_APPS:-0}" in
        1|all) hmi_apps_enabled=1 ;;
    esac
    nav_start_enabled=0
    if [ "${NAC_STOCK_NAV_START:-0}" = 1 ] || [ -e "${NAC_STOCK_NAV_MARKER:-/run/nac-full/with-nav-start}" ]; then
        nav_start_enabled=1
    fi
    if [ "${NAC_STOCK_SETTINGS_START:-0}" != 1 ] && [ "$hmi_apps_enabled" != 1 ]; then
        echo NAC_STOCK_SETTINGS=skipped
    else
        settings_bus=com.ovip.interHMI.Communication.SettingsHMI
        refresh_bus_names
        if owned "$settings_bus"; then
            clear_bus_names
            echo NAC_STOCK_SETTINGS=already_owned
        elif ! owned "$DEST" || ! owned "$IDEST"; then
            clear_bus_names
            echo NAC_STOCK_SETTINGS=missing_hmi
        else
            # HMIInternalApplication owns its name before its Qt main thread
            # can answer introspection. A single probe that times out (e.g.
            # under host contention) used to leave the Settings-only lane with
            # no app at all; retry within a bounded guest-uptime budget.
            hmi_deadline=${NAC_STOCK_HMI_READY_SECS:-90}
            case "$hmi_deadline" in ''|*[!0-9]*) hmi_deadline=90 ;; esac
            read -r hmi_start _rest < /proc/uptime || hmi_start=0
            hmi_start=${hmi_start%.*}
            hmi_responsive=0
            while :; do
                if stock_hmi_responsive; then hmi_responsive=1; break; fi
                read -r hmi_now _rest < /proc/uptime || hmi_now=0
                hmi_now=${hmi_now%.*}
                [ $((hmi_now - hmi_start)) -lt "$hmi_deadline" ] || break
                sleep 1
            done
            clear_bus_names
            if [ "$hmi_responsive" != 1 ]; then
                echo NAC_STOCK_SETTINGS=unresponsive_hmi
            elif systemctl --no-block start ovip-sys-hmi-settings.service; then
                # Successful Mac boots own SettingsHMI in ~2 s, but a contended
                # TCG host can still be inside SettingsHMILib language init at
                # 15 s (Slot 3 snapshot: queued owner=0 waits=15, then the
                # centre stayed dark). Keep the early-exit; raise the bound.
                settings_waits=${NAC_STOCK_SETTINGS_WAITS:-90}
                case "$settings_waits" in ''|*[!0-9]*) settings_waits=90 ;; esac
                tries=0
                settings_owner=0
                while [ "$tries" -lt "$settings_waits" ]; do
                    refresh_bus_names
                    if owned "$settings_bus"; then
                        settings_owner=1
                        break
                    fi
                    tries=$((tries + 1))
                    sleep 1
                done
                if [ "$settings_owner" = 0 ]; then
                    refresh_bus_names
                    owned "$settings_bus" && settings_owner=1
                fi
                clear_bus_names
                echo "NAC_STOCK_SETTINGS=queued owner=$settings_owner waits=$tries"
            else
                echo NAC_STOCK_SETTINGS=start_failed
            fi
        fi
    fi
    if [ "$hmi_apps_enabled" = 1 ]; then
        # Core stock HMI apps that have Wayland/QML UIs on the 6-tile WHD
        # carousel.  navapp.service is excluded from NAC_STOCK_HMI_APPS=1
        # because it Requires=genkit.service / NavKitApp which crash-loops
        # without TomTom map data and triggers wd_trigger core dumps that
        # starve HMIInternalApplication under TCG.
        # Prefer observed system-bus names over activation filenames.
        # InternetDataService indicates process presence only, not UI focus.
        # Drive failed before registration, so use its declared Name=.
        #
        # Settings is FIRST on purpose (2026-12-18 headed run,
        # /tmp/nac-headed-best.log:1773): it is the small, fast, primary
        # interactive app, and the user needs *one* real screen while the
        # heavy apps (Climate, Media writ large) are still starting under TCG.
        #
        # Climate is LAST on purpose (2026-12-18 headed live run,
        # /tmp/nac-headed-live.log): without CAN climate frames it never leaves
        # `activating`, so queuing it ahead of the others only burns a stall
        # under TCG without ever producing a screen. Media/Drive/Phone/Internet
        # do render, so they are queued right after Settings.
        hmi_app_specs="
ovip-sys-hmi-settings.service:com.ovip.interHMI.Communication.SettingsHMI
ovip-sys-media-app.service:com.ovip.interHMI.Communication.MediaHMI
ovip-sys-veh-drive-app.service:com.ovip.hmi.DriveService
ovip-sys-conn-phone-app.service:com.ovip.hmi.PhoneService
ovip-sys-conn-internet-app.service:com.ovip.hmi.internet.InternetDataService
ovip-sys-veh-climate.service:com.ovip.hmi.ClimateService
"
        if [ "${NAC_STOCK_HMI_APPS:-0}" = "all" ]; then
            hmi_app_specs="$hmi_app_specs
ovip-sys-conn-carplayapplication.service:com.ovip.carplay.CarPlayQtService
navapp.service:com.ovip.NavigationApplicationService.INavigation
"
        fi
        # When --nav-map (or NAC_STOCK_NAV_START=1) is active, queue the
        # shipped Navigation stack after the six fast core apps so it never
        # starves Settings/Media/Drive/Phone/Internet/Climate during bring-up.
        # Non---nav-map boots leave /run/nac-full/with-nav-start absent and
        # skip this block entirely.
        if [ "$nav_start_enabled" = 1 ]; then
            hmi_app_specs="$hmi_app_specs
positioning-app.service:org.genivi.positioning.EnhancedPosition
navkit.service:
genkit.service:org.genivi.navigationcore.MapMatchedPosition
"
            if [ "${NAC_STOCK_HMI_APPS:-0}" != "all" ]; then
                hmi_app_specs="$hmi_app_specs
navapp.service:com.ovip.NavigationApplicationService.INavigation
"
            fi
        fi
        # One shared deadline for the WHOLE queue phase (seconds), measured on
        # the guest clock from the first start request.  The old loop slept up
        # to 15 s per unit *sequentially* (90 s of pure waiting for the six
        # core apps under TCG) even though every unit was already queued with
        # --no-block, i.e. systemd had started them in parallel and this unit
        # was only blocking its own readiness report.  Queue first, then
        # observe against this single budget.  The same budget bounds the
        # pacing below, so the phase cannot be stretched by a stalled app.
        queue_budget=${NAC_STOCK_HMI_QUEUE_SECS:-45}
        # Pacing between two app `--no-block` starts
        # (NAC_STOCK_HMI_STAGGER_SECS, default 10, 0 disables the pacing).
        # This is an UPPER BOUND, not a fixed cost: the next app is started as
        # soon as the previous one registers its bus name, and the full value
        # is only paid when the previous app never comes up.  The bound stays
        # because two Qt/software-graphics initialisations must not land on top
        # of each other, but the old fixed 30 s x 5 = 150 s tail left Media,
        # Phone and Climate unqueued when a host capture ended at ~779 s
        # (notes/STATUS-2026-12-20.md: "the stock app queue was still
        # staggering").
        stagger=${NAC_STOCK_HMI_STAGGER_SECS:-10}
        case "$stagger" in
            ''|*[!0-9]*) stagger=10 ;;
        esac
        [ "$stagger" -gt 30 ] && stagger=30
        # Climate historically stays `activating` without CAN climate frames.
        # Once every other queued app has resolved, keep a short extra
        # observation (default: the stagger bound) and then defer Climate
        # instead of burning the rest of the shared 45 s queue budget. The
        # unit stays queued; Pass 3 still reports the deferred marker.
        climate_extra=${NAC_STOCK_CLIMATE_QUEUE_SECS:-$stagger}
        case "$climate_extra" in
            ''|*[!0-9]*) climate_extra=$stagger ;;
        esac
        [ "$climate_extra" -gt "$queue_budget" ] && climate_extra=$queue_budget
        # Bounded wait for the shipped compositor stack before the first app.
        # An app started before wayland/surface-manager own their sockets
        # initialises against a missing compositor and only ever reports
        # `deferred`, which is the stall the carousel saw on switch.
        prestart_budget=${NAC_STOCK_HMI_PRESTART_SECS:-30}
        case "$prestart_budget" in
            ''|*[!0-9]*) prestart_budget=30 ;;
        esac
        [ "$prestart_budget" -gt 120 ] && prestart_budget=120
        IFS=' ' read -r queue_begin _uptime_rest 2>/dev/null </proc/uptime || queue_begin=unknown
        # Whole seconds on the guest clock.  Under TCG one D-Bus probe can take
        # longer than a 1 s tick, so the deadlines are real seconds; the tick
        # count stays a floor so the loops always terminate without /proc.
        # Return through a shell variable so every deadline check avoids
        # forking a command-substitution subshell under TCG.
        read_queue_clock() {
            IFS=' ' read -r queue_clock _uptime_rest 2>/dev/null < /proc/uptime || queue_clock=0
            queue_clock=${queue_clock%%.*}
            case "$queue_clock" in ''|*[!0-9]*) queue_clock=0 ;; esac
        }
        # is-active prints one state per argument in order, even when
        # its exit status is nonzero (none active). Reject a short batch
        # rather than attributing a later unit's state to an earlier one.
        snapshot_states() {
            _states=
            [ "$#" -gt 0 ] || return 0
            _units=
            for _spec do
                _units="$_units ${_spec%%:*}"
            done
            _states=$(systemctl is-active $_units 2>/dev/null || true)
            _expected=$#
            set -- $_states
            if [ "$#" -eq "$_expected" ]; then
                _states="$* "
            else
                _states=
            fi
        }
        next_state() {
            if [ -z "$_states" ]; then
                st=$(systemctl is-active "$1" 2>/dev/null || true)
                return
            fi
            st=${_states%% *}
            _states=${_states#* }
        }
        prestart_spent=0
        read_queue_clock
        prestart_start=$queue_clock
        st_wayland=
        st_surface=
        while :; do
            snapshot_states wayland.service ovip-sys-hmi-uifwksurfacemanager.service
            next_state wayland.service
            st_wayland=$st
            next_state ovip-sys-hmi-uifwksurfacemanager.service
            st_surface=$st
            if [ "$st_wayland" = active ] && [ "$st_surface" = active ]; then
                break
            fi
            if [ "$prestart_spent" -ge "$prestart_budget" ]; then
                break
            fi
            read_queue_clock
            if [ $(( queue_clock - prestart_start )) -ge "$prestart_budget" ]; then
                break
            fi
            sleep 1
            prestart_spent=$((prestart_spent + 1))
        done
        echo "NAC_STOCK_HMI_PRESTART wayland=${st_wayland:-unknown} surface=${st_surface:-unknown} waited=${prestart_spent}s"
        read_queue_clock
        queue_start=$queue_clock
        queued_n=0
        prev_unit=""
        prev_bus=""
        pending=""
        prev_spec=""
        # A successful introspection proves the HMI Qt main thread is pumping
        # events. Probe once for the queue and re-arm the probe only when a
        # queued app did not come up, so the common path pays one probe instead
        # of one per app (each up to 2 s + 2 s + 3 s under TCG).
        hmi_ok=0
        stock_hmi_responsive && hmi_ok=1
        echo "NAC_STOCK_HMI_PROBE phase=barrier responsive=$hmi_ok probes=$hmi_probe_attempts"
        # Pass 1 -- queue the app units.  `--no-block` only enqueues a systemd
        # job, and the starts are paced by $stagger instead of one 15 s wait
        # after another: systemd still owns the whole queue, nothing here
        # blocks a unit behind another unit's readiness.
        snapshot_states $hmi_app_specs
        for spec in $hmi_app_specs; do
            unit=${spec%%:*}
            bus=${spec#*:}
            next_state "$unit"
            bus_owner=0
            refresh_bus_names
            [ -n "$bus" ] && owned "$bus" && bus_owner=1
            if [ "$st" = "active" ] || [ "$bus_owner" = 1 ]; then
                clear_bus_names
                echo "NAC_STOCK_HMI_APP unit=$unit bus=$bus state=already_active active=${st:-unknown} owner=$bus_owner"
                continue
            fi
            if ! owned "$DEST" || ! owned "$IDEST"; then
                clear_bus_names
                echo "NAC_STOCK_HMI_APP unit=$unit bus=$bus state=missing_hmi"
                continue
            fi
            clear_bus_names
            if [ -n "$prev_spec" ] && [ "$stagger" -gt 0 ]; then
                prev_bus=${prev_spec#*:}
                prev_ready=0
                waited=0
                read_queue_clock
                pace_start=$queue_clock
                while [ "$waited" -lt "$stagger" ]; do
                    refresh_bus_names
                    if [ -n "$prev_bus" ] && owned "$prev_bus"; then
                        prev_ready=1
                        clear_bus_names
                        break
                    fi
                    clear_bus_names
                    # Never exceed the bound in wall time either: under TCG one
                    # `owned` probe can cost more than its 1 s tick.
                    read_queue_clock
                    now=$queue_clock
                    if [ $((now - pace_start)) -ge "$stagger" ]; then
                        break
                    fi
                    if [ $((now - queue_start)) -ge "$queue_budget" ]; then
                        break
                    fi
                    sleep 1
                    waited=$((waited + 1))
                done
                echo "NAC_STOCK_HMI_STAGGER unit=$unit sleep=${stagger}s waited=${waited}s ready=$prev_ready after=$queued_n"
                # A previous app that never registered is the only signal that
                # the stack is under stress: re-arm the responsiveness probe.
                hmi_ok=$prev_ready
            fi
            if [ "$hmi_ok" != 1 ] && ! stock_hmi_responsive; then
                echo "NAC_STOCK_HMI_APP unit=$unit bus=$bus state=unresponsive_hmi probes=$hmi_probe_attempts"
                continue
            fi
            hmi_ok=1
            if ! systemctl --no-block start "$unit"; then
                echo "NAC_STOCK_HMI_APP unit=$unit bus=$bus state=start_failed"
                continue
            fi
            queued_n=$((queued_n + 1))
            prev_spec=$spec
            echo "NAC_STOCK_HMI_APP unit=$unit bus=$bus state=queued active=${st:-unknown}"
            pending="$pending $spec"
        done
        # Pass 2 -- one bounded deadline for the readiness observation: poll
        # only what is still unresolved, and never sleep per unit.  Nothing
        # here can cancel a queued unit: the jobs are already in systemd's
        # queue.
        read_queue_clock
        poll_start=$queue_clock
        spent=0
        climate_only_spent=0
        climate_only_start=
        while [ "$spent" -lt "$queue_budget" ] && [ -n "${pending# }" ]; do
            spent=$((spent + 1))
            read_queue_clock
            wall=$(( queue_clock - poll_start ))
            [ "$wall" -gt "$spent" ] && spent=$wall
            still=""
            refresh_bus_names
            snapshot_states $pending
            for spec in $pending; do
                unit=${spec%%:*}
                bus=${spec#*:}
                next_state "$unit"
                bus_owner=0
                [ -n "$bus" ] && owned "$bus" && bus_owner=1
                if [ "$st" = "active" ] || [ "$bus_owner" = 1 ]; then
                    echo "NAC_STOCK_HMI_APP unit=$unit bus=$bus state=active active=${st:-unknown} owner=$bus_owner waited=${spent}s"
                else
                    still="$still $spec"
                fi
            done
            clear_bus_names
            pending=$still
            climate_only=0
            if [ -n "${pending# }" ]; then
                climate_only=1
                for spec in $pending; do
                    case "${spec%%:*}" in
                        ovip-sys-veh-climate.service) ;;
                        *) climate_only=0 ;;
                    esac
                done
            fi
            if [ "$climate_only" = 1 ]; then
                read_queue_clock
                [ -n "$climate_only_start" ] || climate_only_start=$queue_clock
                climate_only_spent=$((climate_only_spent + 1))
                climate_wall=$(( queue_clock - climate_only_start ))
                [ "$climate_wall" -gt "$climate_only_spent" ] && climate_only_spent=$climate_wall
                if [ "$climate_only_spent" -ge "$climate_extra" ]; then
                    echo "NAC_STOCK_HMI_CLIMATE_HOLD waited=${climate_only_spent}s budget=${climate_extra}s"
                    break
                fi
            else
                climate_only_spent=0
                climate_only_start=
            fi
            [ "$spent" -lt "$queue_budget" ] && [ -n "${pending# }" ] && sleep 1
        done
        IFS=' ' read -r queue_end _uptime_rest 2>/dev/null </proc/uptime || queue_end=unknown
        echo "NAC_STOCK_HMI_QUEUE_SPAN begin=$queue_begin end=$queue_end"
        # Pass 3 -- report whatever the shared deadline left open.  A unit still
        # activating is NOT a reason to hold up the queue (2026-12-18 headed
        # run: Climate sat in `activating` for its whole budget and the old
        # `break` kept Settings/Drive/Internet/Phone/Media from ever starting).
        snapshot_states $pending
        for spec in $pending; do
            unit=${spec%%:*}
            bus=${spec#*:}
            next_state "$unit"
            bus_owner=0
            refresh_bus_names
            [ -n "$bus" ] && owned "$bus" && bus_owner=1
            clear_bus_names
            echo "NAC_STOCK_HMI_APP unit=$unit bus=$bus state=deferred active=${st:-unknown} owner=$bus_owner waited=${spent}s"
            echo "NAC_STOCK_HMI_DEFER after=$unit active=${st:-unknown} next=continue waited=${spent}s"
        done
        # InternetApplication can finish owning InternetDataService after the
        # shared 45 s queue budget (W24: owner=0 waited=25s, owner=1 at the
        # later full-OS report). Keep a bounded extra observation so the Apps
        # tile is not opened against a still-starting process.
        internet_bus=com.ovip.hmi.internet.InternetDataService
        internet_waits=${NAC_STOCK_INTERNET_WAITS:-90}
        case "$internet_waits" in ''|*[!0-9]*) internet_waits=90 ;; esac
        internet_owner=0
        internet_spent=0
        refresh_bus_names
        if owned "$internet_bus"; then
            internet_owner=1
        else
            while [ "$internet_spent" -lt "$internet_waits" ]; do
                internet_spent=$((internet_spent + 1))
                sleep 1
                refresh_bus_names
                if owned "$internet_bus"; then
                    internet_owner=1
                    break
                fi
            done
        fi
        clear_bus_names
        echo "NAC_STOCK_HMI_APP unit=ovip-sys-conn-internet-app.service bus=$internet_bus state=internet_owner active=$(systemctl is-active ovip-sys-conn-internet-app.service 2>/dev/null || true) owner=$internet_owner waited=${internet_spent}s"
    elif [ "$nav_start_enabled" = 1 ]; then
        for unit in positioning-app.service navkit.service genkit.service navapp.service; do
            if systemctl --no-block start "$unit" 2>/dev/null; then
                echo "NAC_STOCK_NAV_START unit=$unit state=queued"
            else
                echo "NAC_STOCK_NAV_START unit=$unit state=start_failed"
            fi
        done
    fi
fi

echo "NAC_FULLOS_HMIAFKW_FINAL"
[ -d /run/nac-boot/milestones ] && : > /run/nac-boot/milestones/95-hmi-apps 2>/dev/null
hmi_afwk_state
statusline_shm read
hmi=$(proc_pid HMIInternalApplication)
[ -n "${hmi:-}" ] && maps "$hmi" hmi
echo "NAC_FULLOS_BROKER_DONE t=${n}s"
exit 0
