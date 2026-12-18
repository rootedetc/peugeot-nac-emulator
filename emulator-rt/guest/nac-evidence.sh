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
#   climate <pid>   climate (G4) end-of-run: the D-Bus owner pid vs the
#                   launcher pid from /proc (read-only), then the B13/B19
#                   framed export of the climate app log and the mock logs
#   finish  phone   adds the phone-lane DLT filtered export (parent
#                   TelephonyService activation records) + telephony.log;
#                   every other tile's finish is unchanged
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

# HOME exit-139 capture: the crash lib's ARMED line is at the START of the HMI
# log and its PC/LR report is the last thing it writes. Two bounded reads keep
# both without grepping the whole file (the render trace is huge). The two
# NAC_HOME_TRACE lines are the HMI-side markers that localise the fault
# segment; neither is a HOME proof (only a counted requestShow delta is).
hmi_crash_block() {
    /bin/busybox head -n 400 "$HMI_LOG" 2>/dev/null | \
        /bin/busybox grep -aE 'NAC_RT_CRASH_HANDLER_ARMED'
    /bin/busybox tail -n 400 "$HMI_LOG" 2>/dev/null | \
        /bin/busybox grep -aE \
        'NAC_RT_CRASH|NAC_HOME_TRACE hmi_(sig_in|restart_timer)|NAC_HMI_TRACE requestShow' | \
        /bin/busybox tail -120
}

# B8 ProfileManagement stand-in evidence (opt-in, notes/re/
# b8-master-stall-2026-12-07.md §5.2/§7).  The multi-client provider writes its
# NAC_PROFILE_MULTI_* name/register/notify records only to guest /tmp, which
# teardown discards, so this end-of-run dump is their only route into evidence.
# Both the owned and the no-master witness exits call `finish`, so both leave
# this section.  The counts scan the whole provider log (exact, not a window);
# the raw record sections are bounded head/tail windows, declared by
# SIX_PROFILE_MULTI_WINDOW.  An absent log is printed as present=0 with zero
# counts, and a NAME_BUSY line is never turned into an owner identity.
profile_count() {   # file anchored-pattern -> always a number
    n=$(/bin/busybox grep -ac "$2" "$1" 2>/dev/null) || true
    echo "${n:-0}"
}

profile_multi_block() {
    PROFILE_LOG=/tmp/nac-profile-multi.log
    echo SIX_PROFILE_MULTI
    if [ -f "$PROFILE_LOG" ]; then
        echo "SIX_PROFILE_MULTI_LOG present=1 path=$PROFILE_LOG lines=$(/bin/busybox wc -l <"$PROFILE_LOG" 2>/dev/null | /bin/busybox tr -d ' ') bytes=$(/bin/busybox wc -c <"$PROFILE_LOG" 2>/dev/null | /bin/busybox tr -d ' ')"
    else
        echo "SIX_PROFILE_MULTI_LOG present=0 path=$PROFILE_LOG"
    fi
    profile_pid=$(/bin/busybox cat /tmp/nac-profile-multi.pid 2>/dev/null)
    if [ -n "$profile_pid" ] && /bin/busybox kill -0 "$profile_pid" 2>/dev/null; then
        echo "SIX_PROFILE_MULTI_PID pid=$profile_pid alive=1"
    else
        echo "SIX_PROFILE_MULTI_PID pid=${profile_pid:-none} alive=0"
    fi
    # One count per record class, over the WHOLE log.  name_busy is exactly
    # the provider's own NAME_BUSY line: it did not acquire the name.  Who
    # holds it is NOT established here (no identity is inferred).  The notify
    # split by op is what the [0xf5] chain consumes.
    echo "SIX_PROFILE_MULTI_COUNT name_owned=$(profile_count "$PROFILE_LOG" '^NAC_PROFILE_MULTI_NAME_OWNED ') name_busy=$(profile_count "$PROFILE_LOG" '^NAC_PROFILE_MULTI_NAME_BUSY ') ready=$(profile_count "$PROFILE_LOG" '^NAC_PROFILE_MULTI_READY ')"
    echo "SIX_PROFILE_MULTI_COUNT register=$(profile_count "$PROFILE_LOG" '^NAC_PROFILE_MULTI_REGISTER ') dup=$(profile_count "$PROFILE_LOG" '^NAC_PROFILE_MULTI_DUP ') unregister=$(profile_count "$PROFILE_LOG" '^NAC_PROFILE_MULTI_UNREGISTER ')"
    echo "SIX_PROFILE_MULTI_COUNT notify_op1=$(profile_count "$PROFILE_LOG" '^NAC_PROFILE_MULTI_NOTIFY .* op=1 ') notify_op2=$(profile_count "$PROFILE_LOG" '^NAC_PROFILE_MULTI_NOTIFY .* op=2 ') notify_all=$(profile_count "$PROFILE_LOG" '^NAC_PROFILE_MULTI_NOTIFY ')"
    # Truncation semantics: counts are exact over the whole log; each raw
    # section is only the named window (owner lines are startup lines, so
    # head; register/notify are recent events, so tail).  A reader can compare
    # the windows against SIX_PROFILE_MULTI_LOG lines=<n>.
    echo "SIX_PROFILE_MULTI_WINDOW counts=full owner=head:200 register=tail:400 notify=tail:400"
    # Name/READY are startup records: read them from the head so a later
    # NOTIFY volume can never push them out of the window.
    echo SIX_PROFILE_MULTI_OWNER
    /bin/busybox head -n 200 "$PROFILE_LOG" 2>/dev/null | \
        /bin/busybox grep -aE '^NAC_PROFILE_MULTI_(READY|NAME_OWNED|NAME_BUSY|SERVICE_NAME|NO_BUS)' | \
        /bin/busybox tail -20
    echo SIX_PROFILE_MULTI_OWNER_END
    echo SIX_PROFILE_MULTI_REGISTER
    /bin/busybox tail -n 400 "$PROFILE_LOG" 2>/dev/null | \
        /bin/busybox grep -aE '^NAC_PROFILE_MULTI_(REGISTER|DUP|UNREGISTER) ' | \
        /bin/busybox tail -40
    echo SIX_PROFILE_MULTI_REGISTER_END
    echo SIX_PROFILE_MULTI_NOTIFY
    /bin/busybox tail -n 400 "$PROFILE_LOG" 2>/dev/null | \
        /bin/busybox grep -aE '^NAC_PROFILE_MULTI_NOTIFY ' | \
        /bin/busybox tail -40
    echo SIX_PROFILE_MULTI_NOTIFY_END
    echo SIX_PROFILE_MULTI_END
}

# B8 ProfileManagement stub evidence (notes/b8-det-2026-12-08.md):
# /tmp/nac-profile-mock.log was never preserved in evidence (root-cause note
# P4), so the REGISTER/NOTIFY edges of the delivery could not be read back from
# a run. This block puts them in the witness dump: an exact count of every edge
# class over the whole log, then bounded windows (the DET=1 lines carry
# op, n, client, and since_register in 100 ms ticks).
profile_stub_count() {   # file anchored-pattern -> always a number
    n=$(/bin/busybox grep -ac "$2" "$1" 2>/dev/null) || true
    echo "${n:-0}"
}

profile_stub_block() {
    STUB_LOG=/tmp/nac-profile-mock.log
    echo SIX_PROFILE_STUB
    if [ -f "$STUB_LOG" ]; then
        echo "SIX_PROFILE_STUB_LOG present=1 path=$STUB_LOG lines=$(/bin/busybox wc -l <"$STUB_LOG" 2>/dev/null | /bin/busybox tr -d ' ')"
    else
        echo "SIX_PROFILE_STUB_LOG present=0 path=$STUB_LOG"
    fi
    echo "SIX_PROFILE_STUB_COUNT register=$(profile_stub_count "$STUB_LOG" 'NAC_MOCK_PROFILE_REGISTER client=') det_register=$(profile_stub_count "$STUB_LOG" '^NAC_PROFILE_MOCK_REGISTER det=1 ') skipped=$(profile_stub_count "$STUB_LOG" '^NAC_PROFILE_MOCK_SKIPPED ') promote=$(profile_stub_count "$STUB_LOG" '^NAC_PROFILE_MOCK_PROMOTE ')"
    echo "SIX_PROFILE_STUB_COUNT notify_op1=$(profile_stub_count "$STUB_LOG" 'NAC_MOCK_PROFILE_NOTIFY op=1 ') notify_op2=$(profile_stub_count "$STUB_LOG" 'NAC_MOCK_PROFILE_NOTIFY op=2 ') det_notify_op1=$(profile_stub_count "$STUB_LOG" '^NAC_PROFILE_MOCK_NOTIFY op=1 ') det_notify_op2=$(profile_stub_count "$STUB_LOG" '^NAC_PROFILE_MOCK_NOTIFY op=2 ')"
    # READY/EDGES are the stub's own arm summary (the g2 lanes had to grep the
    # log for them by hand); register_all/notify_all are the totals the
    # per-class counts above split.  An absent log counts 0, never a guess.
    echo "SIX_PROFILE_STUB_COUNT ready=$(profile_stub_count "$STUB_LOG" '^NAC_PROFILE_MOCK_READY ') det_ready=$(profile_stub_count "$STUB_LOG" '^NAC_PROFILE_MOCK_READY det=1 ') edges=$(profile_stub_count "$STUB_LOG" '^NAC_PROFILE_MOCK_EDGES ') register_all=$(profile_stub_count "$STUB_LOG" '^NAC_PROFILE_MOCK_REGISTER ') notify_all=$(profile_stub_count "$STUB_LOG" '^NAC_PROFILE_MOCK_NOTIFY ')"
    echo SIX_PROFILE_STUB_OWNER
    /bin/busybox head -n 40 "$STUB_LOG" 2>/dev/null | \
        /bin/busybox grep -aE '^NAC_MOCK_PROFILE_(NAME_OWNED|NAME_BUSY|SERVICE_NAME|NO_BUS)|^NAC_PROFILE_MOCK_(READY|EDGES )' | \
        /bin/busybox tail -10
    echo SIX_PROFILE_STUB_OWNER_END
    echo SIX_PROFILE_STUB_EDGES
    /bin/busybox tail -n 200 "$STUB_LOG" 2>/dev/null | \
        /bin/busybox grep -aE '^NAC_PROFILE_MOCK_(REGISTER|SKIPPED|PROMOTE|NOTIFY) ' | \
        /bin/busybox tail -30
    echo SIX_PROFILE_STUB_EDGES_END
    echo SIX_PROFILE_STUB_END
}

# ---- guest log export (bounded, fail-closed) -------------------------------
# The witness collects evidence on the HOST; these logs live only in guest
# /tmp and are discarded at teardown. This block streams each file over the
# one guest->host channel (the serial console) as framed base64, so the host
# (tools/guest_artifact_export.py) can write a real file into
# <evidence>/guest-logs/. Bounded: only the TAIL of at most
# SIX_GUEST_LOG_MAX bytes (default 1 MiB; the app-log block passes
# SIX_APP_LOG_MAX, default 4 MiB) is sent; the frame declares the
# original size, the exported size and the sha256 of the EXPORTED bytes, so
# the host verifies exactly what it writes. A missing file is ABSENT, never
# an empty file, and a read error is an ERROR line, never data.
guest_log_export() {   # name path [cap_bytes] [grep_filter]
    _gname=$1
    _gpath=$2
    _gmax=${3:-${SIX_GUEST_LOG_MAX:-1048576}}
    _gfilter=$4
    _gbb=${NAC_TILE_BUSYBOX:-/bin/busybox}
    if [ ! -f "$_gpath" ]; then
        echo "SIX_GUEST_LOG_ABSENT name=$_gname path=$_gpath"
        return 0
    fi
    # One consistent snapshot: the app log can grow while it is exported (the
    # app is still alive), so the hash and the streamed data must come from the
    # SAME copied tail - two separate tail reads could disagree and the host
    # would refuse the file on its sha256 check. An optional 4th argument
    # filters the lines FIRST (grep -aE), then keeps the tail of THAT: the
    # frame still declares the true source size in file_bytes, so
    # truncated=1 reads as "not the whole file" and the sha256 still pins the
    # exact exported bytes.
    _gtmp=${TMPDIR:-/tmp}/.nac-export.$$.tmp
    if [ -n "$_gfilter" ]; then
        if ! $_gbb tail -c 1 "$_gpath" >/dev/null 2>&1; then
            $_gbb rm -f "$_gtmp"
            echo "SIX_GUEST_LOG_ERROR name=$_gname reason=unreadable"
            return 0
        fi
        $_gbb grep -aE "$_gfilter" "$_gpath" 2>/dev/null | \
            $_gbb tail -c "$_gmax" >"$_gtmp"
    elif ! $_gbb tail -c "$_gmax" "$_gpath" >"$_gtmp" 2>/dev/null; then
        $_gbb rm -f "$_gtmp"
        echo "SIX_GUEST_LOG_ERROR name=$_gname reason=unreadable"
        return 0
    fi
    _gn=$($_gbb wc -c <"$_gtmp" 2>/dev/null | $_gbb tr -d ' \n')
    case "$_gn" in
        ''|*[!0-9]*)
            $_gbb rm -f "$_gtmp"
            echo "SIX_GUEST_LOG_ERROR name=$_gname reason=unreadable"
            return 0
            ;;
    esac
    # file_bytes is the file size observed at export time.  It can race a
    # live writer; never declare less exported than we really have, and
    # truncated only when the file is bigger than the exported tail.
    _gbytes=$($_gbb wc -c <"$_gpath" 2>/dev/null | $_gbb tr -d ' \n')
    case "$_gbytes" in
        ''|*[!0-9]*) _gbytes=$_gn ;;
    esac
    [ "$_gbytes" -lt "$_gn" ] && _gbytes=$_gn
    _gtrunc=0
    [ "$_gbytes" -gt "$_gn" ] && _gtrunc=1
    _gsha=$($_gbb sha256sum "$_gtmp" 2>/dev/null | $_gbb awk '{print $1}')
    case "$_gsha" in
        ''|*[!0-9a-f]*)
            $_gbb rm -f "$_gtmp"
            echo "SIX_GUEST_LOG_ERROR name=$_gname reason=hash_failed"
            return 0
            ;;
    esac
    echo "SIX_GUEST_LOG_BEGIN name=$_gname file_bytes=$_gbytes export_bytes=$_gn truncated=$_gtrunc sha256=$_gsha"
    # 512 raw bytes per record: a short, regular line the host can reassemble
    # by sequence number, never one huge console line.
    $_gbb base64 <"$_gtmp" | $_gbb tr -d '\n\r' | \
        $_gbb awk -v n="$_gname" 'BEGIN{s=0} {
            for (i = 1; i <= length($0); i += 512) {
                printf "SIX_GUEST_LOG_DATA name=%s seq=%04d %s\n", n, s, substr($0, i, 512)
                s++
            }
        }'
    $_gbb rm -f "$_gtmp"
    echo "SIX_GUEST_LOG_END name=$_gname status=ok"
}

guest_logs_block() {
    echo SIX_GUEST_LOGS
    guest_log_export nac-phone-mock.log /tmp/nac-phone-mock.log
    guest_log_export nac-wifi-mock.log /tmp/nac-wifi-mock.log
    guest_log_export nac-profile-mock.log /tmp/nac-profile-mock.log
    echo SIX_GUEST_LOGS_END
}

# ---- per-tile app log export (B19) -----------------------------------------
# The tile's own log, the HMI logs and the nav logs live only in guest /tmp
# and are discarded at teardown.  They ride the same framed channel as the
# mock logs (host: tools/guest_artifact_export.py -> <evidence>/app-logs/),
# with their own cap: SIX_APP_LOG_MAX, default 4 MiB, tail-preserving.
# A SOURCE line names the guest path a frame came from; a GROUP line with
# matches=0 records an absent glob honestly (no invented file name).
_app_used=""

app_log_group() {   # group path...
    _grp=$1
    shift
    _matches=0
    _globs=""
    for _f in "$@"; do
        _globs="${_globs:+$_globs,}$_f"
        [ -f "$_f" ] && _matches=$((_matches + 1))
    done
    echo "SIX_APP_LOG_GROUP group=$_grp matches=$_matches globs=$_globs"
    for _f in "$@"; do
        [ -f "$_f" ] || continue
        _base=${_f##*/}
        _name=$_base
        _dup=2
        while :; do
            case " $_app_used " in
                *" $_name "*) _name="$_base-$_dup"; _dup=$((_dup + 1)) ;;
                *) break ;;
            esac
        done
        _app_used="$_app_used $_name"
        echo "SIX_APP_LOG_SOURCE name=$_name path=$_f"
        guest_log_export "$_name" "$_f" "${SIX_APP_LOG_MAX:-4194304}"
    done
}

# app_log_paths <tile...>: set APP_LOG_PATHS to the per-tile app logs to export.
# The witness passes every tile this boot ran as SIX_APP_LOG_TILES (an inline
# argument next to the dump command, not a lane knob) and an operator can
# override the list with SIX_APP_LOG_TILE (forwarded verbatim by qemu_rt3.py).
# An explicitly empty override means NO tile: it is recorded as an absent
# group, never replaced by another tile's log - the B20 bug was `finish`
# falling back to 'apps' after the single-tile loop. Names are restricted to
# the tile alphabet, so a knob value can never read outside /tmp/nac-tile-apps.
app_log_paths() {
    _bb=${NAC_TILE_BUSYBOX:-/bin/busybox}
    if [ "${SIX_APP_LOG_TILES+x}" = x ]; then
        _tiles=$(echo "$SIX_APP_LOG_TILES" | $_bb tr ',' ' ')
    else
        _tiles="$*"
    fi
    if [ "${SIX_APP_LOG_TILE+x}" = x ]; then
        _tiles=$(echo "$SIX_APP_LOG_TILE" | $_bb tr ',' ' ')
    fi
    APP_LOG_PATHS=""
    _seen=""
    for _t in $_tiles; do
        case "$_t" in
            ''|.|..|*[!A-Za-z0-9_.-]*)
                echo "SIX_APP_LOG_GROUP group=app-invalid matches=0 globs=(none) reason=invalid-tile"
                continue
                ;;
        esac
        case " $_seen " in
            *" $_t "*) continue ;;
        esac
        _seen="$_seen $_t"
        APP_LOG_PATHS="$APP_LOG_PATHS $WORK/$_t.log"
    done
}

app_logs_block() {   # tile...
    echo SIX_APP_LOGS
    app_log_paths "$@"
    if [ -n "$APP_LOG_PATHS" ]; then
        app_log_group app $APP_LOG_PATHS
    else
        echo "SIX_APP_LOG_GROUP group=app matches=0 globs=(none) reason=no-tile"
    fi
    app_log_group hmi /tmp/nac-hmi-*.log /tmp/nac-combined-hmi.log
    app_log_group nav /tmp/nac-nav-*.log "$WORK/navkit.log"
    app_log_group watch /tmp/nac-dbus-watch.log
    echo SIX_APP_LOGS_END
}

# ---- climate DLT export (filtered tail) ------------------------------------
# The climate mode used to stream /tmp/nac-dlt-receive.log whole. In the
# 2026-12-10 slot-3 run that file was 2,875,392 bytes = 7,488 console chunks;
# serial noise corrupted 13 of them (and prefixed the END line), so the frame
# could never verify and the whole DLT export was refused. Export ONLY the
# lines that carry the climate readout markers - the ST_CLIM_* CFG signals,
# the app's "Received signal" lines (R3) and the dumpQmlTree property lines
# (R2), plus the adaptor's own ownership lines (R1) - still bounded and
# tail-preserving. Provenance stays explicit: the frame keeps the true source
# size in file_bytes with truncated=1, and the SIX_CLIMATE_DLT_FILTER line
# names the mode, the cap, the source and the pattern. Everything else (the
# per-tile app logs, the HMI groups, the mock logs) keeps its full-file
# behaviour; only this transfer is reduced.
CLIMATE_DLT_FILTER_DEFAULT='Received signal|Received SIG|ST_CLIM|dumpQmlTree|frontLeftTemperature|frontRightTemperature|temperatureLevel|DBus service config OK|Service was registered over systemBus|createAdaptor'

climate_dlt_export() {
    _pat=${SIX_CLIMATE_DLT_PATTERN:-$CLIMATE_DLT_FILTER_DEFAULT}
    _max=${SIX_CLIMATE_DLT_MAX:-262144}
    echo "SIX_CLIMATE_DLT_FILTER mode=filtered-tail keep_bytes=$_max source=$DLT pattern=$_pat"
    echo "SIX_APP_LOG_SOURCE name=nac-dlt-receive.log path=$DLT"
    guest_log_export nac-dlt-receive.log "$DLT" "$_max" "$_pat"
}

# ---- phone parent activation DLT (bounded, filtered tail) ------------------
# The phone lane's parent observation (notes/w5-fu2-phone-run15c-2026-12-09.md):
# TelephonyService's activation records are the half the launcher cannot see -
# whether the parent actually forwarded SetActivation to the plugin stand-in
# and what its GetActivation/GetDeviceConnection handling returned. Those
# records live in the DLT catcher's log, so they ride the same filtered-frame
# shape as the climate mode above: bounded, tail-preserving, provenance in the
# SIX_PHONE_DLT_FILTER line. Read-only; nothing here starts or reconfigures a
# process. Gated to the phone lane: a finish dump of a non-phone run keeps its
# old dump byte for byte.
PHONE_DLT_FILTER_DEFAULT='CPluginManagerHandler|SetActivation|GetActivation|GetDeviceConnection|GetPhoneType|GetPhoneDeviceList|reqError'

phone_dlt_export() {
    _pat=${SIX_PHONE_DLT_PATTERN:-$PHONE_DLT_FILTER_DEFAULT}
    _max=${SIX_PHONE_DLT_MAX:-262144}
    echo "SIX_PHONE_DLT_FILTER mode=filtered-tail keep_bytes=$_max source=$DLT pattern=$_pat"
    echo "SIX_APP_LOG_SOURCE name=nac-dlt-receive.log path=$DLT"
    guest_log_export nac-dlt-receive.log "$DLT" "$_max" "$_pat"
}

# $1 = the finish dump's primary tile; SIX_APP_LOG_TILES (inline) is the full
# list. The export runs only when a phone tile is in that list.
phone_lane_export() {
    case " $1 $(echo "$SIX_APP_LOG_TILES" | tr ',' ' ') " in
        *" phone "*)
            phone_dlt_export
            echo "SIX_APP_LOG_SOURCE name=telephony.log path=$WORK/telephony.log"
            guest_log_export telephony.log "$WORK/telephony.log" \
                "${SIX_PHONE_TELEPHONY_LOG_MAX:-262144}"
            ;;
    esac
}

# ---- apps/drive DLT export (filtered tail) ----------------------------------
# W88 (Apps/Internet G6 + Drive OBC): the shipped InternetApplication and
# DriveApplication log through DLT, and their decisive lines - the
# InternetDataService adaptor registration ("Service was registered over
# systemBus"), the WiFi manager proxy replies (CWifiManagerService /
# sltGetStatusReplyReceived), the CObcLogic OBC gate and the DRIVE_3515 /
# Hybrid0110 panel selection - live in the DLT catcher's log, NOT in the tile
# log the bridge spy writes. Past apps/drive runs either disabled DLT
# (NAC_RT_DLT=0) or never exported this file, so "0 CObcLogic lines" was not
# a negative: the app's own messages were discarded ("Buffer full! Messages
# will be discarded"). Export a bounded, filtered, tail-preserving slice when
# an apps or drive tile is in the run - the same shape as the climate/phone
# exports above. Read-only; gated to the apps/drive lanes so every other run
# keeps its old dump byte for byte. Distinct export name so a hypothetical
# phone+apps run cannot collide with the phone export's frame name.
# W89: extended with the OBC business-app chain (CObcBusinessApp ctor
# failure line, initObcParam, the FCT-unit connect, sgnObcNotification) and
# the CDriveDiagnosisServer getValue refusals - W89 static RE proved the
# OBC presence gate reads PCL params 33-37 through getValue, and W88's
# filter dropped the ctor's "Failed to initialize Obc logic parameters"
# line, making "0 CObcLogic lines" ambiguous between "never subscribed" and
# "presence check failed".
APPS_DRIVE_DLT_FILTER_DEFAULT='InternetDBusServer|InternetHMIMain|registered over systemBus|DBus service config|CWifiManagerService|CWifiManagerModel|CWifi::|CWifiClient|CWifiSEMClient|applyWifiRestoreStrategy|Ignition key|sltGetStatusReplyReceived|wifi proxy|Can.t get wifi|CObcLogic|CObcBusinessApp|ObcBusinessApp|initObcParam|FctUnit|sgnObcNotification|CDriveDiagnosisServer|Invalid parameter|Failed to initialize|DRIVE_3515|Hybrid0110|PanelID|STATE_OBC|Received Notification|Segmentation fault'

apps_drive_dlt_export() {
    _pat=${SIX_APPS_DRIVE_DLT_PATTERN:-$APPS_DRIVE_DLT_FILTER_DEFAULT}
    _max=${SIX_APPS_DRIVE_DLT_MAX:-262144}
    echo "SIX_APPS_DRIVE_DLT_FILTER mode=filtered-tail keep_bytes=$_max source=$DLT pattern=$_pat"
    echo "SIX_APP_LOG_SOURCE name=nac-dlt-apps-drive.log path=$DLT"
    guest_log_export nac-dlt-apps-drive.log "$DLT" "$_max" "$_pat"
}

# $1 = the dump's primary tile; SIX_APP_LOG_TILES (inline) is the full list.
# The export runs only when an apps or drive tile is in that list.
apps_drive_lane_export() {
    case " $1 $(echo "$SIX_APP_LOG_TILES" | tr ',' ' ') " in
        *" apps "*|*" drive "*)
            apps_drive_dlt_export
            ;;
    esac
}

case "$MODE" in
finish)
    echo SIX_SCRIPT
    /bin/busybox tail -60 "$WORK/../nac-tile-apps.log" 2>/dev/null
    # r2: the shipped indexer's own log (its start, DB, stat probes, walk and
    # failure lines) rides the end-of-run dump, so a no-rows result does not
    # need one more console round trip to explain itself.
    echo SIX_MEDIA_INDEX_LOG
    /bin/busybox grep -aE 'NAC_MMS_INDEX|NAC_MEDIA_JUKEBOX|jukebox|mms' \
        "$WORK/mms-index.log" 2>/dev/null | /bin/busybox tail -80
    echo SIX_MEDIA_INDEX_LOG_END
    echo SIX_HMI_GROUPS
    /bin/busybox tail -n 4000 "$HMI_LOG" 2>/dev/null | /bin/busybox grep -aE \
        'NAC_RT_GROUP|NAC_RT_STATUSBAR_(ATTACH|REPARENT|SHARED_LAYOUT|FRAME)|NAC_RT_STATUSLINE_FORCE|NAC_RT_SCREENAREA' | /bin/busybox tail -300
    echo SIX_HMI_GROUPS_END
    echo SIX_HMILOG
    /bin/busybox tail -120 "$HMI_LOG" 2>/dev/null
    echo SIX_HMILOG_END
    echo SIX_HMI_CRASH
    hmi_crash_block
    echo SIX_HMI_CRASH_END
    echo SIX_HMIAFWK
    /bin/busybox tail -n 4000 "$HMI_LOG" 2>/dev/null | /bin/busybox grep -aE \
        'Allocation finished|Service not available|IInternalApp interface|ISettings interface|IDateTimeService not available' | /bin/busybox tail -40
    echo SIX_HMIAFWK_END
    echo SIX_NAVCORE
    /bin/busybox grep -aE 'NAC_NAVCORE_NAME_OWNED|NAC_MAPUPDATE_NAME_OWNED' /tmp/nac-navcore-mock.log 2>/dev/null
    echo SIX_NAVCORE_CALLS
    /bin/busybox tail -n 2000 /tmp/nac-navcore-mock.log 2>/dev/null | /bin/busybox grep -aE 'NAC_NAVCORE_CALL|NAC_MAPUPDATE_CALL' | /bin/busybox tail -120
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
    echo SIX_MMS_PROVIDER
    /bin/busybox tail -200 /tmp/nac-mms-mock.log 2>/dev/null
    echo SIX_MMS_PROVIDER_END
    profile_multi_block
    profile_stub_block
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
    /bin/busybox ps 2>/dev/null | /bin/busybox grep -aE 'HMIInternal|MediaApp|Navigation|Settings|Phone|Internet|Drive|Xvfb' | /bin/busybox head -20
    # LAST on purpose: the per-tile app logs and the mock logs
    # (phone/wifi/profile) are streamed here, bounded and framed, so every
    # earlier section is on the console even if a large log makes this dump
    # slow. The host reassembles them into <evidence>/app-logs/ and
    # <evidence>/guest-logs/.
    app_logs_block "$TILE"
    guest_logs_block
    phone_lane_export "$TILE"
    apps_drive_lane_export "$TILE"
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
    echo SIX_HMI_CRASH
    hmi_crash_block
    echo SIX_HMI_CRASH_END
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
    echo SIX_HMI_CRASH
    hmi_crash_block
    echo SIX_HMI_CRASH_END
    ;;
media)
    # The Media open-trigger discriminator
    # (notes/media-open-trigger-run-2026-12-07.md §4): one bounded snapshot of
    # the three facts a moment is judged on. Read-only; nothing is written.
    echo SIX_MEDIA_OPEN
    echo "SIX_MEDIA_OPEN_CAS_SEED=$(/bin/busybox grep -ac 'NAC_CAS_SEED open_req=' "$WORK/$TILE.log" 2>/dev/null)"
    echo "SIX_MEDIA_OPEN_STAT_SPY=$(/bin/busybox grep -ac 'path=/var/lib/mms' "$WORK/$TILE.log" 2>/dev/null)"
    /bin/busybox grep -a 'NAC_CAS_SEED open_req=' "$WORK/$TILE.log" 2>/dev/null \
        | /bin/busybox tail -5 | /bin/busybox sed -e 's/^/SIX_MEDIA_CAS /'
    /bin/busybox grep -a 'NAC_STAT_SPY .*path=/var/lib/mms' "$WORK/$TILE.log" 2>/dev/null \
        | /bin/busybox tail -5 | /bin/busybox sed -e 's/^/SIX_MEDIA_STAT /'
    echo SIX_MEDIA_OPEN_END
    echo SIX_MEDIA_CALLS
    /bin/busybox grep -ahoE 'member=[A-Za-z_]+' "$WORK/$TILE.log" \
        /tmp/nac-dbus-watch.log 2>/dev/null \
        | /bin/busybox sort | /bin/busybox uniq -c | /bin/busybox sort -rn \
        | /bin/busybox head -25
    echo SIX_MEDIA_CALLS_END
    # Stock-writer branch (notes/re/media-stockwriter-2026-12-07.md): the
    # shipped indexer wrote the DB. Read-only: the DB is only listed and
    # sha256'd here; its rows are counted on the host from a copy so the
    # classification never depends on a guest-side SQL reader.
    echo SIX_MEDIA_INDEX
    echo "SIX_MEDIA_INDEX_WALK=$(/bin/busybox grep -ac 'NAC_MMS_INDEX_WALK' /tmp/nac-tile-apps/mms-index.log /dev/null 2>/dev/null | /bin/busybox awk -F: '{s+=$2} END{print s+0}')"
    echo "SIX_MEDIA_INDEX_DB=$(/bin/busybox grep -ac 'NAC_MMS_INDEX_DB' /tmp/nac-tile-apps/mms-index.log /dev/null 2>/dev/null | /bin/busybox awk -F: '{s+=$2} END{print s+0}')"
    # r2: the two run-r1 failure modes each get their own line, so a repeat is
    # readable from the summary alone: is the tree on disk, is the writer's DB
    # directory writable, and did the writer's own opendir of the tree succeed.
    echo "SIX_MEDIA_INDEX_TREE_FILES=$(/bin/busybox find /media/datastore_rw/jukebox -type f 2>/dev/null | /bin/busybox wc -l)"
    echo "SIX_MEDIA_INDEX_DBDIR=$(/bin/busybox ls -ld /var/lib/mms 2>/dev/null | /bin/busybox awk '{print $1}')"
    echo "SIX_MEDIA_INDEX_PAYLOAD=$(/bin/busybox ls -d /tmp/nac/assets/media-jukebox /nac/assets/media-jukebox 2>/dev/null | /bin/busybox tr '\n' ' ')"
    /bin/busybox grep -a '^NAC_MMS_INDEX_WALK event=result' /tmp/nac-tile-apps/mms-index.log 2>/dev/null \
        | /bin/busybox tail -3 | /bin/busybox sed -e 's/^/SIX_MEDIA_INDEX_WALK_RESULT /'
    /bin/busybox grep -a '^NAC_MMS_INDEX_PATH ' /tmp/nac-tile-apps/mms-index.log 2>/dev/null \
        | /bin/busybox tail -8 | /bin/busybox sed -e 's/^/SIX_MEDIA_INDEX_PATH /'
    /bin/busybox grep -aE '^NAC_MMS_INDEX_(DBDIR|CHECK|TIMEOUT|STALE_DB|LOG )|^NAC_MMS_INDEX_START ' \
        /tmp/nac-tile-apps/mms-index.log 2>/dev/null \
        | /bin/busybox tail -12 | /bin/busybox sed -e 's/^/SIX_MEDIA_INDEX_HARNESS /'
    for db in /var/lib/mms/jukebox.db /var/lib/mms/${NAC_TILE_MMS_INDEX_UUID:-jukebox}.db; do
        [ -f "$db" ] || continue
        echo "SIX_MEDIA_INDEX_DB_FILE path=$db size=$(/bin/busybox wc -c <"$db" 2>/dev/null) sha256=$(/bin/busybox sha256sum "$db" 2>/dev/null | /bin/busybox awk '{print $1}')"
    done
    /bin/busybox grep -aE 'NAC_MMS_INDEX_(START|DONE|TIMEOUT|DB|WALK)' \
        /tmp/nac-tile-apps/mms-index.log 2>/dev/null \
        | /bin/busybox tail -20 | /bin/busybox sed -e 's/^/SIX_MEDIA_INDEX_MARK /'
    echo SIX_MEDIA_INDEX_END
    ;;
climate)
    # G4 owner-vs-launch PID evidence + B13/B19 export in ONE mailbox round
    # trip (tools/climate_witness.py). The ownership line names the D-Bus name
    # owner (GetConnectionUnixProcessID); the launcher line names the pid it
    # backgrounded. Record what the kernel says about the two processes.
    # Read-only: /proc is only
    # read, no process is touched. Then the climate app log and the mock logs
    # ride the same framed channel as `logs`; SIX_APP_LOG_TILES (inline, set by
    # the witness) names the tile because $2 here is the owner pid, not a tile.
    echo SIX_CLIMATE_OWNER_BLOCK
    _cpid=${2:-}
    _launch=$(/bin/busybox cat "$WORK/climate.pid" 2>/dev/null)
    echo "SIX_CLIMATE_OWNER_PID pid=${_cpid:-none}"
    echo "SIX_CLIMATE_LAUNCH_PID pid=${_launch:-none}"
    for _cp in "$_cpid" "$_launch"; do
        case "$_cp" in
            ''|*[!0-9]*) continue ;;
        esac
        if [ ! -d "/proc/$_cp" ]; then
            echo "SIX_CLIMATE_PROC pid=$_cp state=gone"
            continue
        fi
        echo "SIX_CLIMATE_PROC pid=$_cp"
        echo -n "cmdline="
        /bin/busybox tr '\000' ' ' <"/proc/$_cp/cmdline" 2>/dev/null
        echo
        echo -n "comm="
        /bin/busybox cat "/proc/$_cp/comm" 2>/dev/null
        /bin/busybox grep -aE '^(Name|State|Pid|PPid|Uid|Threads):' \
            "/proc/$_cp/status" 2>/dev/null | /bin/busybox sed -e 's/^/status /'
        echo "SIX_CLIMATE_PROC_END pid=$_cp"
    done
    echo SIX_CLIMATE_OWNER_BLOCK_END
    app_logs_block "$TILE"
    app_log_group climate /tmp/nac-combined-app-1.log
    climate_dlt_export
    guest_logs_block
    echo SIX_CLIMATE_LOGS_DONE
    ;;
logs)
    # Short finish-mode subset for the combined g2 witness (it writes its own
    # report and never runs the full `finish` dump): the B8 stub summary, the
    # per-tile app logs and the mock logs. Ends with SIX_LOGS_DONE so the host
    # can ack the dump.
    profile_stub_block
    app_logs_block "$TILE"
    guest_logs_block
    apps_drive_lane_export "$TILE"
    echo SIX_LOGS_DONE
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
    # TH-NH-1: the runtime base/holder resolver's own markers and the crash
    # site count.  The marker file is written by libNacNavHolderBind.so; the
    # count answers "did the 0x38f8b2cc fault disappear" from the app log, not
    # from a missing line in a truncated tail.
    echo SIX_NAV_HOLDER
    /bin/busybox grep -a '^NAC_NAV_HOLDER ' "$WORK/navkit.log" 2>/dev/null \
        | /bin/busybox tail -40
    /bin/busybox tail -40 /tmp/nav-holder.log 2>/dev/null
    /bin/busybox ls -l /tmp/nav-holder.log 2>&1
    # the trace's own verdict (armed | refused + reason) and the measured
    # offsets: this is where a run2-style `tas_range` refusal would show.
    /bin/busybox grep -a '^NAC_NAV_HOLDER TRACE\|^NAC_NAV_HOLDER SHAPE\|FIXTURE_SELFTEST' \
        /tmp/nav-holder.log "$WORK/navkit.log" 2>/dev/null | /bin/busybox tail -8
    echo SIX_NAV_HOLDER_END
    # Crash reporter readout (NAC_RT_CRASH_PRELOAD=1): the preload line proves
    # the reporter was in NavKitApp's LD_PRELOAD, and the NAC_RT_CRASH line is
    # the fault that killed it.  `NO_CRASH_LINE` with bind=preload means the
    # reporter lost the race to a shipped handler, NOT that the app survived
    # (the rc=139 in NAC_TILE_APP_EXIT is still the fact).
    echo SIX_NAV_CRASH_PRELOAD_LINES
    /bin/busybox grep -a 'NAC_TILE_NAV_CRASH' "$WORK/../nac-tile-apps.log" 2>/dev/null \
        | /bin/busybox head -4
    /bin/busybox grep -a 'NAC_RT_CRASH sig=' "$WORK/navkit.log" 2>/dev/null \
        | /bin/busybox head -4
    /bin/busybox grep -aq 'NAC_RT_CRASH sig=' "$WORK/navkit.log" 2>/dev/null \
        || echo NO_CRASH_LINE
    /bin/busybox grep -a 'Segmentation fault\|core dumped' "$WORK/navkit.log" 2>/dev/null \
        | /bin/busybox head -3
    echo SIX_NAV_CRASH_PRELOAD_LINES_END
    # U1a gate readout (notes/re/confstore-abi-2026-12-07.md §6): the gate and
    # key-function trace markers plus the crash-PC counts that decide the
    # verdict ("MANAGER state=real" + crash PC moved off 0x3823a168 = pass).
    echo SIX_NAV_PERS
    /bin/busybox grep -a '^NAC_NAV_PERS_' "$WORK/navkit.log" 2>/dev/null \
        | /bin/busybox tail -40
    /bin/busybox tail -40 /tmp/nav-holder.log 2>/dev/null \
        | /bin/busybox grep -a '^NAC_NAV_PERS_\|^NAC_NAV_HOLDER TRACE'
    echo "SIX_NAV_CRASH_3823A168=$(/bin/busybox grep -ac '0x3823a168' "$WORK/navkit.log" 2>/dev/null)"
    echo SIX_NAV_PERS_END
    # nav run5 (notes/re/nav-prebus-death-2026-12-07.md §7): the hang watchdog.
    # A hang leaves NO crash line, so this block is the only positive answer
    # for "the gate was entered and never left".  Fail-closed wording: absent
    # markers print NO_WD_LINE; they are never inferred from a missing tail.
    echo SIX_NAV_WD
    /bin/busybox grep -a '^NAC_NAV_WD ' /tmp/nav-wd.log 2>/dev/null \
        | /bin/busybox tail -40
    /bin/busybox grep -a '^NAC_NAV_WD ' "$WORK/navkit.log" 2>/dev/null \
        | /bin/busybox tail -40
    /bin/busybox grep -aq '^NAC_NAV_WD ' /tmp/nav-wd.log "$WORK/navkit.log" 2>/dev/null \
        || echo NO_WD_LINE
    /bin/busybox ls -l /tmp/nav-wd.log 2>&1
    echo SIX_NAV_WD_END
    # The launched reflection value (stock unit form vs the lane's bare path).
    /bin/busybox grep -a 'NAC_TILE_NAV_STACK launch=NavKitApp' \
        "$WORK/../nac-tile-apps.log" 2>/dev/null | /bin/busybox tail -3
    echo SIX_NAV_CRASH_SITE
    echo "SIX_NAV_CRASH_38F8B2CC=$(/bin/busybox grep -ac '0x38f8b2cc' "$WORK/navkit.log" 2>/dev/null)"
    /bin/busybox grep -a 'CRASH DETECTED\|NAC_RT_CRASH sig=' "$WORK/navkit.log" 2>/dev/null \
        | /bin/busybox head -6
    /bin/busybox grep -a 'PRODUCT.NDS\|ROOT.NDS\|Failed to load products\|Nds Database\|productDbTable\|compatibilityMatrixTable' \
        "$WORK/navkit.log" 2>/dev/null | /bin/busybox head -12
    echo SIX_NAV_CRASH_SITE_END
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
    echo "NAC_EVIDENCE_USAGE $0 finish|timeout|home|climate|nav <tile>"
    exit 2
    ;;
esac
