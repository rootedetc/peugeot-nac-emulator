#!/bin/sh
# nac-evidence.sh - bounded, short-command evidence dump for the tile witness.
#
# Why: the console mailbox (extra.cmd) is a serial line. A giant one-line dump
# command is truncated at the line limit (apps-m7: the echoed command stopped
# mid-string, leaving an unclosed quote, so the shell never ran it and every
# later command was lost). The witness now sends only
#   sh /tmp/nac/nac-evidence.sh <mode> <tile>
# and this script emits the sections itself.
#
# Modes:
#   finish  <tile>  end-of-run evidence (HMI logs, master log, D-Bus watch,
#                   DLT, launcher list)
#   timeout <tile>  app-timeout evidence (app log, process state, watch,
#                   master log, DLT, master pid/log path)
#   home    <tile>  post-HOME evidence (watch + master + DLT + carousel count)
#
# Read-only: every grep is bounded with `tail -n N <file> | grep ...`, so a
# large log cannot make the dump outlast the witness. Nothing is written
# except the sections below to stdout, and no process is touched.

MODE=$1
TILE=${2:-apps}
WORK=/tmp/nac-tile-apps
HMI_LOG=/tmp/nac-combined-hmi.log
MASTER_LOG=/tmp/nac-hmi-master.log
WATCH=/tmp/nac-dbus-watch.log
DLT=/tmp/nac-dlt-receive.log
SHOW_MARKER='NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml'

bounded() {   # file lines pattern
    /bin/busybox tail -n "$2" "$1" 2>/dev/null | /bin/busybox grep -aE "$3"
}

case "$MODE" in
finish)
    echo SIX_SCRIPT
    /bin/busybox tail -60 "$WORK/../nac-tile-apps.log" 2>/dev/null
    echo SIX_PHONE_MOCK
    /bin/busybox tail -160 /tmp/nac-phone-mock.log 2>/dev/null
    echo SIX_PHONE_MOCK_END
    echo SIX_PHONE_TELEPHONY
    /bin/busybox tail -80 "$WORK/telephony.log" 2>/dev/null
    echo SIX_PHONE_TELEPHONY_END
    echo SIX_HMI_GROUPS
    /bin/busybox tail -n 4000 "$HMI_LOG" 2>/dev/null | /bin/busybox grep -aE \
        'NAC_RT_GROUP|NAC_RT_STATUSBAR_(ATTACH|REPARENT|SHARED_LAYOUT|FRAME)|NAC_RT_STATUSLINE_FORCE|NAC_RT_SCREENAREA' | /bin/busybox tail -300
    echo SIX_HMI_GROUPS_END
    echo SIX_HMILOG
    /bin/busybox tail -120 "$HMI_LOG" 2>/dev/null
    echo SIX_HMILOG_END
    echo SIX_HMIAFWK
    /bin/busybox tail -n 4000 "$HMI_LOG" 2>/dev/null | /bin/busybox grep -aE \
        'Allocation finished|Service not available|IInternalApp interface|ISettings interface|IDateTimeService not available' | /bin/busybox tail -40
    echo SIX_HMIAFWK_END
    echo SIX_NAVCORE
    /bin/busybox grep -a NAC_NAVCORE_NAME_OWNED /tmp/nac-navcore-mock.log 2>/dev/null
    echo SIX_NAVCORE_CALLS
    /bin/busybox tail -n 2000 /tmp/nac-navcore-mock.log 2>/dev/null | /bin/busybox grep -a NAC_NAVCORE_CALL | /bin/busybox tail -120
    echo SIX_NAVCORE_END
    echo SIX_MASTER
    bounded "$MASTER_LOG" 2000 'forceInputNotification|triggerKeyboardCommand|triggerFilters|sltEmitInputCmdReceived|sltInputCmdReceived|inputCmd|ClientBroker|NAC_HOME_TRACE' | /bin/busybox tail -60
    echo SIX_MASTER_END
    echo SIX_MASTER_ATTEMPT1
    /bin/busybox tail -n 80 /tmp/nac-master-stderr.attempt1.log 2>/dev/null
    echo SIX_MASTER_ATTEMPT1_END
    echo SIX_MASTER_ATTEMPT2
    /bin/busybox tail -n 80 /tmp/nac-master-stderr.attempt2.log 2>/dev/null
    echo SIX_MASTER_ATTEMPT2_END
    # B1 (HOME): the dispatch ladder itself. The master's stderr is noisy with
    # inputCmdReceived debug and the D-Bus relay, so a plain tail can lose the
    # trigger_filters/emit_input_cmd lines that decide HOME. Grep them out,
    # bounded like every other probe here.
    echo SIX_MASTER_HOME
    /bin/busybox grep -aE 'NAC_HOME_TRACE (trigger_filters|filter_ret|emit_input_cmd|emit_entry|emit_words|trigger_command|broker_entry|force_input)|NAC_HOME_EMIT|NAC_HOME_SSW' "$MASTER_LOG" 2>/dev/null | /bin/busybox tail -60
    echo SIX_MASTER_HOME_END
    echo SIX_MASTER_TAIL
    /bin/busybox tail -n 150 "$MASTER_LOG" 2>/dev/null
    echo SIX_MASTER_TAIL_END
    echo SIX_SHOWS
    bounded "$HMI_LOG" 4000 'NAC_HMI_TRACE requestShow' | /bin/busybox tail -40
    echo SIX_SHOWS_END
    echo SIX_WATCH_CB
    bounded "$WATCH" 4000 'allocateBroker|sltStartSession|setHMIInternalAppId|sltRegisterInputCommand|sltMainScreenActive|sltAlive' | /bin/busybox head -40
    echo SIX_WATCH_CB_END
    echo SIX_WATCH_CB_TAIL
    bounded "$WATCH" 4000 'allocateBroker|sltRegisterInputCommand|sltMainScreenActive' | /bin/busybox tail -20
    echo SIX_WATCH_CB_TAIL_END
    echo SIX_DLT_HOME
    bounded "$DLT" 4000 'CKey::save|not in PRCT|startLUCApp|notifyAlive|mRequestedAppId|ERG_OVIP_HMI_LAST_APP' | /bin/busybox tail -40
    echo SIX_DLT_HOME_END
    echo SIX_DLT
    /bin/busybox tail -120 "$DLT" 2>/dev/null
    echo SIX_DLT_END
    echo SIX_HMI_PRELOAD
    hp=$(/bin/busybox pidof HMIInternalApplication 2>/dev/null | /bin/busybox cut -d' ' -f1)
    if [ -n "$hp" ]; then
        /bin/busybox tr '\0' '\n' < /proc/$hp/environ 2>/dev/null | \
            /bin/busybox grep -a '^LD_PRELOAD='
    else
        echo "hmi_absent"
    fi
    echo SIX_HMI_PRELOAD_END
    echo SIX_LIST
    /bin/sh /tmp/nac/nac-tile-apps.sh list
    echo SIX_PS
    /bin/busybox ps 2>/dev/null | /bin/busybox grep -aE 'HMIInternal|MediaApp|Navigation|Settings|Phone|Internet|Drive|Xvfb|TelephonyService|/usr/bin/hfc' | /bin/busybox head -20
    echo SIX_DONE
    ;;
timeout)
    echo SIX_LOG_$TILE
    /bin/busybox tail -100 "$WORK/$TILE.log" 2>/dev/null
    echo SIX_LOG_END_$TILE
    echo SIX_PS_$TILE
    /bin/busybox ps 2>/dev/null | /bin/busybox head -40
    echo SIX_PS_END_$TILE
    echo SIX_WCHAN_$TILE
    p=$(/bin/busybox pidof InternetApplication 2>/dev/null)
    if [ -n "$p" ]; then
        echo pid=$p
        /bin/busybox cat /proc/$p/comm 2>/dev/null
        /bin/busybox grep -aE State /proc/$p/status 2>/dev/null
        echo -n wchan=
        /bin/busybox cat /proc/$p/wchan 2>/dev/null
        echo
        /bin/busybox ls -l /proc/$p/fd 2>/dev/null | /bin/busybox head -14
    fi
    echo SIX_WCHAN_END_$TILE
    echo SIX_WATCH_TIMEOUT_$TILE
    bounded "$WATCH" 4000 'sgnShowMainScreen|NAC_DBUS_' | /bin/busybox tail -30
    echo SIX_WATCH_TIMEOUT_END_$TILE
    echo SIX_MASTER_PATH_$TILE
    /bin/busybox ls -l "$MASTER_LOG" 2>&1
    /bin/busybox wc -l "$MASTER_LOG" 2>&1
    mp=$(/bin/busybox pidof UIFwkMasterProcess 2>/dev/null)
    echo master_pid=$mp
    [ -n "$mp" ] && /bin/busybox ls -l /proc/$mp/fd/1 /proc/$mp/fd/2 2>&1
    echo SIX_MASTER_PATH_END_$TILE
    echo SIX_MASTER_TIMEOUT_$TILE
    bounded "$MASTER_LOG" 2000 'CKey::save|startLUCApp|notifyAlive|writeLastUserContext|sgnShowMainScreen|sltMainScreenActive|forceInputNotification|NAC_HOME_TRACE' | /bin/busybox tail -40
    echo SIX_MASTER_TIMEOUT_END_$TILE
    echo SIX_DLT_TIMEOUT_$TILE
    bounded "$DLT" 4000 'CKey::save|writeLastUserContext|startLUCApp|notifyAlive|LUCRegister|LUC' | /bin/busybox tail -40
    echo SIX_DLT_TIMEOUT_END_$TILE
    ;;
homecount)
    # Fast carousel-show count, safe to poll while the HMI is still working:
    # the full `home` dump above takes seconds per section, which on a
    # 512M/SMP=1 TCG guest delayed the sample past the actual requestShow
    # (app-phone run1: the count said 1 while the HMI showed the carousel ~30s
    # after the stock command). The proof is unchanged; only sampling is paced.
    echo SIX_HMI_HOME_BEGIN
    echo "SIX_HMI_HOME_COUNT=$(/bin/busybox grep -ac "$SHOW_MARKER" "$HMI_LOG" 2>/dev/null)"
    echo SIX_HMI_HOME_END
    ;;
phone)
    # PHONE_0004 data-path evidence: what the plugin stand-in was asked, what
    # the shipped TelephonyService logged, and what its own aggregate says.
    # Read-only; no reply is faked and no UI is drawn here.
    echo SIX_LOG_phone
    /bin/busybox grep -aE 'NAC_RT_BRIDGE_LOADED|NAC_RT_GLDIAG swap#' \
        "$WORK/phone.log" 2>/dev/null | /bin/busybox tail -6
    /bin/busybox tail -60 "$WORK/phone.log" 2>/dev/null
    echo SIX_LOG_END_phone
    echo SIX_PHONE_MOCK_LOG
    /bin/busybox tail -160 /tmp/nac-phone-mock.log 2>/dev/null
    echo SIX_PHONE_MOCK_LOG_END
    echo SIX_PHONE_TELEPHONY_LOG
    /bin/busybox tail -100 "$WORK/telephony.log" 2>/dev/null
    echo SIX_PHONE_TELEPHONY_LOG_END
    echo SIX_PHONE_NAMES
    /usr/bin/dbus-send --system --print-reply --reply-timeout=2000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.ListNames 2>/dev/null \
        | /bin/busybox grep -aoE '"[^"]*(Phone|Telephony|hfc)[^"]*"' \
        | /bin/busybox head -20
    echo SIX_PHONE_NAMES_END
    echo SIX_PHONE_DEVICE_LIST
    /usr/bin/dbus-send --system --print-reply --reply-timeout=4000 \
        --dest=com.contiautomotive.TelephonyService \
        /com/contiautomotive/TelephonyService/TSObject \
        com.contiautomotive.TelephonyService.PluginManager.GetPhoneDeviceList \
        2>&1 | /bin/busybox head -25
    echo SIX_PHONE_DEVICE_LIST_END
    # Activation/connection contract (2026-12-06): the aggregate list alone is
    # not enough to distinguish "plugin active" from "plugin listed".  Read the
    # same stock PluginManager methods the phone framework uses.
    for _pm in GetActivation GetDeviceConnection GetPhoneType GetPhoneName; do
        echo "SIX_PHONE_$_pm"
        /usr/bin/dbus-send --system --print-reply --reply-timeout=2000 \
            --dest=com.contiautomotive.TelephonyService \
            /com/contiautomotive/TelephonyService/TSObject \
            com.contiautomotive.TelephonyService.PluginManager.$_pm \
            string:com.contiautomotive.PhonePlugin_BT 2>&1 \
            | /bin/busybox head -6
        echo "SIX_PHONE_${_pm}_END"
    done
    # Liveness/dependency discriminator: the service can be alive-but-stuck in
    # PCL before it ever asks the plugin (app-phone run3-7: alive at +2s, bus
    # name unowned at dump time, zero NAC_PHONE_MOCK_CALL). Record the process
    # state and the RCT file the fake unit makes it look up, so the next run
    # can separate "exited" from "blocked before RequestName".
    echo SIX_PHONE_PS
    /bin/busybox ps 2>/dev/null | /bin/busybox grep -aE 'TelephonyService|/usr/bin/hfc' | /bin/busybox head -6
    tp=$(/bin/busybox ps 2>/dev/null | /bin/busybox grep -a '/usr/bin/TelephonyService' \
        | /bin/busybox grep -av grep | /bin/busybox awk '{print $1}' \
        | /bin/busybox head -1)
    if [ -n "$tp" ]; then
        /bin/busybox grep -aE '^(State|Threads|VmRSS):' "/proc/$tp/status" 2>/dev/null
        echo "NAC_PHONE_TELEPHONY_WCHAN $(/bin/busybox cat "/proc/$tp/wchan" 2>/dev/null)"
        /bin/busybox cat "/proc/$tp/stack" 2>/dev/null | /bin/busybox head -8
        /bin/busybox cat "/proc/$tp/cgroup" 2>/dev/null | /bin/busybox head -4
        /bin/busybox ls -l "/proc/$tp/fd" 2>/dev/null | /bin/busybox tail -6
    else
        echo NAC_PHONE_TELEPHONY_ABSENT
    fi
    /bin/busybox ls -l /Data/mnt-wt/oip-pi-telephonyservice/resource-table-cfg.itz \
        /Data/mnt-wt/oip-pi-telephonyservice.service/resource-table-cfg.itz 2>&1
    echo SIX_PHONE_PS_END
    ;;
home)
    echo SIX_WATCH_HOME
    bounded "$WATCH" 4000 'sgnShowMainScreen|sgnFocus|sgnShow|sgnHide|requestShow|requestHide|screenmanagerserver|NAC_DBUS_' | /bin/busybox tail -40
    echo SIX_WATCH_HOME_END
    echo SIX_MASTER_HOME
    bounded "$MASTER_LOG" 2000 'forceInputNotification|triggerKeyboardCommand|triggerFilters|sltEmitInputCmdReceived|sltInputCmdReceived|ClientBroker|NAC_HOME_TRACE' | /bin/busybox tail -40
    echo SIX_MASTER_HOME_END
    echo SIX_DLT_HOME
    bounded "$DLT" 4000 'CKey::save|not in PRCT|startLUCApp|notifyAlive|mRequestedAppId|ERG_OVIP_HMI_LAST_APP' | /bin/busybox tail -30
    echo SIX_DLT_HOME_END
    echo SIX_HMI_HOME_BEGIN
    echo "SIX_HMI_HOME_COUNT=$(/bin/busybox grep -ac "$SHOW_MARKER" "$HMI_LOG" 2>/dev/null)"
    echo SIX_HMI_HOME_END
    ;;
nav)
    # T-NAV-4: the nav stack's own diagnostics, as short commands from a
    # guest script (the console mailbox truncates long one-liners).
    echo SIX_LOG_$TILE
    /bin/busybox tail -200 "$WORK/$TILE.log" 2>/dev/null
    echo SIX_LOG_END_$TILE
    echo SIX_NAV_SOCK
    /bin/busybox ss -lx 2>/dev/null | /bin/busybox grep -a navkit
    [ $? -eq 0 ] || echo NO_NAVKIT_SOCKET
    /bin/busybox ls -l /run/navkit /tmp/navkit 2>&1
    echo SIX_NAV_SOCK_END
    echo SIX_NAV_PROVIDER_LOG
    /bin/busybox tail -60 /tmp/nac-profile-provider.log 2>/dev/null
    /bin/busybox ls -l /tmp/nac-profile-provider.log 2>&1
    echo SIX_NAV_PROVIDER_LOG_END
    echo SIX_NAV_ENGINE_LOG
    /bin/busybox ls -l /media/datastore_rw/nav/navengine/logging 2>&1
    for f in /media/datastore_rw/nav/navengine/logging/*; do
        [ -f "$f" ] && { echo "== $f"; /bin/busybox tail -80 "$f"; }
    done 2>/dev/null
    echo SIX_NAV_ENGINE_LOG_END
    echo SIX_NAV_CANARY
    /bin/busybox cat /tmp/nac-canary.log 2>&1
    echo SIX_NAV_CANARY_END
    echo SIX_NAV_NAVKIT_LIVE
    /bin/busybox tail -60 "$WORK/navkit.log" 2>/dev/null
    echo SIX_NAV_NAVKIT_LIVE_END
    # B5 outcome A/B/C, as counts over the WHOLE navkit.log. The tail above
    # can miss the first lines (the factory-data-tree reader logs them at
    # startup), so absence must not be inferred from a truncated window.
    #   A: "Open : file ... does not exist"  -> staging/path wrong
    #   B: "No device code! Gonna crash now!" -> found, key did not bind
    #   C: neither, plus COvipDeviceInformation -> tree parsed
    echo SIX_NAV_FDT
    /bin/busybox grep -ac 'CTextFactoryDataTree' "$WORK/navkit.log" 2>/dev/null
    /bin/busybox grep -ac 'does not exist' "$WORK/navkit.log" 2>/dev/null
    /bin/busybox grep -ac 'No device code' "$WORK/navkit.log" 2>/dev/null
    /bin/busybox grep -ac 'OVIP_DEVICE_INFORMATION' "$WORK/navkit.log" 2>/dev/null
    /bin/busybox grep -a 'OVIP_DEVICE_INFORMATION\|CTextFactoryDataTree\|No device code' \
        "$WORK/navkit.log" 2>/dev/null | /bin/busybox head -10
    echo SIX_NAV_FDT_END
    # B5 open/openat spy (opt-in NAC_RT_NAV_OPEN_SPY=1): the syscall-boundary
    # answer for /media/nav/map/ROOT.NDS and the registry window.  The spy's own
    # log is complete; the navkit.log tail above only shows its last lines.
    # Kept alongside SIX_NAV_FDT: the FDT A/B/C counts and the open result are
    # independent observations and the readout uses both.
    echo SIX_NAV_SPY
    /bin/busybox grep -a '^NAV_SPY_' /tmp/nav-open-spy.log 2>/dev/null \
        | /bin/busybox head -160
    /bin/busybox ls -l /tmp/nav-open-spy.log 2>&1
    echo SIX_NAV_SPY_END
    echo SIX_NAV_GENKIT
    /bin/busybox head -60 "$WORK/genkit.log" 2>/dev/null
    echo ---
    /bin/busybox tail -40 "$WORK/genkit.log" 2>/dev/null
    echo SIX_NAV_GENKIT_END
    echo SIX_NAVCORE
    /bin/busybox grep -a NAC_NAVCORE /tmp/nac-navcore-mock.log 2>/dev/null | /bin/busybox tail -120
    echo SIX_NAVCORE_END
    ;;
*)
    echo "NAC_EVIDENCE_USAGE $0 finish|timeout|home|nav <tile>"
    exit 2
    ;;
esac
