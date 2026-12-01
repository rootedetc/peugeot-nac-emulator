master_sock_path() {
    case "${DBUS_SYSTEM_BUS_ADDRESS:-}" in
        unix:path=*) echo "${DBUS_SYSTEM_BUS_ADDRESS#unix:path=}" ;;
        *) echo /run/dbus/system_bus_socket ;;
    esac
}
master_bus_ok() {
    [ -S "$1" ] || return 1
    dbus-send --system --print-reply --reply-timeout=1000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.ListNames >/dev/null 2>&1
}
master_owned() {
    dbus-send --system --print-reply --reply-timeout=1000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner string:org.ovip.uifwk 2>/dev/null \
        | grep -q 'boolean true'
}
# Opt-in root-cause observer (tools/master_stall_probe.py): one second after the
# master's own RequestName appears in its log - or at the attempt verdict if it
# never gets there - ask the live master, from inside itself (SIGUSR1 handled by
# libNacMasterStallDump.so), for its blocked thread's pc/lr/sp and kernel wait
# channel. Read-only: nothing is answered, no name is owned, no reply faked.
# Off unless NAC_MASTER_DUMP_ON_STALL=1.
master_stall_dump() {
    [ "${NAC_MASTER_DUMP_ON_STALL:-0}" = "1" ] || return 0
    mp=$1
    [ -n "$mp" ] && kill -0 "$mp" 2>/dev/null || { echo "NAC_MASTER_DUMP skipped=no_pid"; return 0; }
    if grep -qa 'method=RequestName' /tmp/nac-hmi-master.log 2>/dev/null; then
        echo "NAC_MASTER_STALL_POINT seen=RequestName"
    else
        echo "NAC_MASTER_STALL_POINT seen=none"
    fi
    kill -USR1 "$mp" 2>/dev/null && echo "NAC_MASTER_DUMP signalled pid=$mp" \
        || echo "NAC_MASTER_DUMP signal_failed pid=$mp"
    sleep 1
}
# Inherit the probe's observers into the master only. The mode/unit wrappers are
# POSIX sh, so an existing LD_PRELOAD is carried across explicitly.
master_preload_env() {
    pre=
    [ -n "${LD_PRELOAD:-}" ] && pre=$LD_PRELOAD
    [ -n "${NAC_MASTER_PRELOAD:-}" ] && pre="${pre:+$pre:}$NAC_MASTER_PRELOAD"
    [ -n "$pre" ] && export LD_PRELOAD="$pre"
    export NAC_MASTER_TIMING=1 NAC_MASTER_DUMP=1
}
# B8 (2026-12-01): post-verdict liveness observation. The stall is not always
# "the master never starts" - on some boots the master process is gone within a
# second or two of the verdict. This watcher samples, for a bounded window, who
# we started (master, ProfileManagement mock, vehicle mock, real daemons) and
# prints one line per process that dies, with the last 4 lines of that process's
# stderr when we hold them. Read-only: it never restarts or fakes anything.
master_liveness_watch() {
    [ "${NAC_MASTER_LIVENESS_WATCH:-1}" = "1" ] || return 0
    exec 9>/tmp/nac-master-watch.lock
    if [ -d /proc/self/fd ] && ( : >&9 ) 2>/dev/null; then
        if ! flock -n 9 2>/dev/null; then
            echo "NAC_MASTER_WATCH_SKIPPED reason=already_running"
            exec 9>&-
            return 0
        fi
    elif [ -e /tmp/nac-master-watch.running ]; then
        wpid=$(cat /tmp/nac-master-watch.running 2>/dev/null)
        if [ -n "$wpid" ] && kill -0 "$wpid" 2>/dev/null; then
            echo "NAC_MASTER_WATCH_SKIPPED reason=already_running"
            exec 9>&-
            return 0
        fi
    fi
    (
        echo $$ > /tmp/nac-master-watch.running
        secs=${NAC_MASTER_LIVENESS_SECS:-20}
        {
            echo "m UIFwkMasterProcess /tmp/nac-hmi-master.log"
            echo "p ProfileMgmtMock /tmp/nac-profile-mock.log"
            echo "s VehicleMock /tmp/nac-mock-vehicle.log"
            echo "d dbus-daemon /tmp/nac-hmi-dbus.log"
            echo "c CarInfo /tmp/nac-hmi-carinfo.log"
            echo "q ApplicationFwkCore /tmp/nac-hmi-framework.log"
        } > /tmp/nac-master-watch.list
        printf 'NAC_MASTER_WATCH_BEGIN secs=%s\n' "$secs"
        i=0
        while [ "$i" -lt "$secs" ]; do
            while read -r kind tag logf; do
                case "$kind" in
                    m) p=$(cat /tmp/nac-hmi-master.pid 2>/dev/null) ;;
                    p) p=$(cat /tmp/nac-profile-mock.pid 2>/dev/null) ;;
                    s) p=$(cat /tmp/nac-mock-vehicle.pid 2>/dev/null) ;;
                    q) p=$(cat /tmp/nac-hmi-framework.pid 2>/dev/null) ;;
                    *) p=$(pidof "$tag" 2>/dev/null | awk '{print $1}') ;;
                esac
                [ -n "$p" ] || continue
                [ -e "/tmp/nac-watch-alive.$kind.$p" ] && continue
                if kill -0 "$p" 2>/dev/null; then
                    : > "/tmp/nac-watch-alive.$kind.$p"
                    printf 'NAC_MASTER_WATCH alive at=%ss name=%s pid=%s\n' "$i" "$tag" "$p"
                else
                    : > "/tmp/nac-watch-alive.$kind.$p"
                    printf 'NAC_MASTER_WATCH died at=%ss name=%s pid=%s\n' "$i" "$tag" "$p"
                    if [ -n "$logf" ] && [ -s "$logf" ]; then
                        printf 'NAC_MASTER_WATCH_TAIL name=%s pid=%s\n' "$tag" "$p"
                        tail -n 4 "$logf" 2>/dev/null
                    fi
                fi
            done < /tmp/nac-master-watch.list
            i=$((i+1)); sleep 1
        done
        printf 'NAC_MASTER_WATCH_END secs=%s\n' "$secs"
    ) &
}
start_master_guarded() {
    sock=$(master_sock_path)
    exists=0; [ -S "$sock" ] && exists=1
    answers=0; master_bus_ok "$sock" && answers=1
    echo "NAC_MASTER_PROBE t=$(date +%s 2>/dev/null) socket=$exists listnames=$answers path=$sock"
    i=0
    wlimit=${NAC_MASTER_BUS_WAIT_SECS:-30}
    while [ "$i" -lt "$wlimit" ] && [ "$answers" != 1 ]; do
        i=$((i+1)); sleep 1
        answers=0; master_bus_ok "$sock" && answers=1
    done
    echo "NAC_MASTER_BUS_WAIT wait=${i}s ready=$answers"
    # ---- bounded wait for the support mocks the master's init talks to -----
    # B8 (2026-12-01): ~2/3 of boots the master never issues RequestName. Two
    # of the names its init touches first are owned by OUR support processes
    # (the AFW ProfileManagement mock and the vehicle/sensor mock), so before
    # the master is started this stage WAITS (bounded) for them to own their
    # names, prints who owns what, and restarts a dead mock once - logging the
    # restart. It never fakes a name or a reply; a name that stays missing is
    # reported and the start goes ahead.
    # Markers: NAC_MASTER_MOCK_WAIT / NAC_MASTER_MOCK_OWNER /
    #          NAC_MASTER_MOCK_RESTART reason=... / NAC_MASTER_MOCK_DEAD.
    # Env: NAC_MASTER_MOCK_WAIT_SECS (8, 0 disables).
    nac_mock_owner() {   # 0 = owned (or not a mock name in this lane), 1 = not
        dbus-send --system --print-reply --reply-timeout=1000 \
            --dest=org.freedesktop.DBus /org/freedesktop/DBus \
            org.freedesktop.DBus.NameHasOwner "string:$1" 2>/dev/null \
            | grep -q 'boolean true'
    }
    nac_mock_pid_ok() {  # <pidfile> <expected comm>
        # /proc/<pid>/comm is the primary check (guest busybox sleep reports
        # "sleep"; the `sleep` in the name is not an argument). Without /proc
        # (host test harness) fall back to `ps -o args=`; <comm> "unknown"
        # means "liveness only" for a mock whose comm is not pinned.
        p=$(cat "$1" 2>/dev/null)
        [ -n "$p" ] && kill -0 "$p" 2>/dev/null || return 1
        [ "$2" = unknown ] && return 0
        [ -r "/proc/$p/comm" ] && { [ "$(cat "/proc/$p/comm" 2>/dev/null)" = "$2" ] && return 0; }
        ps -o args= -p "$p" 2>/dev/null | grep -q -- "$2" && return 0
        return 1
    }
    nac_wait_mock() {    # <owner> <pidfile> <comm> <what>
        nac_mw=0; nac_mlimit=${NAC_MASTER_MOCK_WAIT_SECS:-8}
        while :; do
            nac_mock_owner "$1" && nac_mock_pid_ok "$2" "$3" && break
            [ "$nac_mw" -ge "$nac_mlimit" ] && break
            nac_mw=$((nac_mw+1)); sleep 1
        done
        nac_owner=0; nac_mock_owner "$1" && nac_owner=1
        if nac_mock_pid_ok "$2" "$3"; then
            nac_pid=$(cat "$2" 2>/dev/null)
            echo "NAC_MASTER_MOCK_OWNER name=$1 owned=$nac_owner pid=$nac_pid lived=1 wait=${nac_mw}s"
        else
            nac_old=$(cat "$2" 2>/dev/null)
            echo "NAC_MASTER_MOCK_DEAD name=$1 owned=$nac_owner pid=${nac_old:-none} lived=0 wait=${nac_mw}s"
            echo "NAC_MASTER_MOCK_RESTART reason=not_live name=$1 what=$4 attempt=1"
            case "$4" in
                profile) start_profile_mock ;;
                vehicle) . /tmp/nac/services.d/20-vehicle-status.sh ;;
            esac
            nac_mw=0
            while [ "$nac_mw" -lt "$nac_mlimit" ]; do
                nac_mock_owner "$1" && nac_mock_pid_ok "$2" "$3" && break
                nac_mw=$((nac_mw+1)); sleep 1
            done
            nac_owner=0; nac_mock_owner "$1" && nac_owner=1
            knob=NAC_RT_PROFILE_RESTARTED
            [ "$4" = vehicle ] && knob=NAC_MOCK_VEHICLE_RESTARTED
            if nac_mock_pid_ok "$2" "$3"; then
                echo "$knob name=$1 owned=$nac_owner pid=$(cat "$2" 2>/dev/null) lived=1 wait=${nac_mw}s"
            else
                echo "NAC_MASTER_MOCK_RESTART_FAILED name=$1 owned=$nac_owner"
            fi
        fi
    }
    case "${NAC_RT_MODE:-hmi}" in
        app|combined)
            # The mock may not be up yet at this point of the boot (the late
            # call site below runs after app_services/framework): then there is
            # nothing to own a name and nothing to restart yet, so say so.
            if [ "${NAC_RT_PROFILE_MOCK:-1}" = "1" ]; then
                if [ -f /tmp/nac-profile-mock.pid ]; then
                    nac_wait_mock com.ovip.afw.ProfileManagement \
                        /tmp/nac-profile-mock.pid sleep profile
                else
                    echo "NAC_MASTER_MOCK_OWNER name=com.ovip.afw.ProfileManagement owned=0 pid=none lived=unknown wait=0s why=not_started_yet"
                fi
            fi
            if [ -e /tmp/nac-mock-vehicle.pid ]; then
                nac_wait_mock com.contiautomotive.sensor \
                    /tmp/nac-mock-vehicle.pid sleep vehicle
            else
                echo "NAC_MASTER_MOCK_OWNER name=com.contiautomotive.sensor owned=0 pid=none lived=unknown wait=0s why=not_started_yet"
            fi
            ;;
    esac
    echo "NAC_MASTER_MOCK_WAIT done=1 mode=${NAC_RT_MODE:-hmi}"
    # ---- bounded wait for the services the master's init touches first ----
    # m23 (fast, owned) vs m24 (stalled) stderr diff: both reach
    # sensorserver setSignals, but only the fast boot continues to the
    # master's own RequestName(org.ovip.uifwk) -> onRequestApplicationDetails.
    # ProfileManagement/ResourcesResetManager are registered just before that
    # point, so a slow peer can leave the init sequence waiting. This only
    # WAITS (bounded); it never fakes a name or a reply. Names absent in the
    # lane are simply reported and do not block the start.
    # Measured 2026-11-30 across 12 boots: `ResourcesResetManager` is missing
    # on EVERY boot, including the fast ones that own org.ovip.uifwk in 14-28 s,
    # so this wait never finds a complete set - it only delays the master by 20 s
    # (a healthy boot cost 20 s of boot time for nothing). Default 0; opt in
    # with NAC_MASTER_SVC_WAIT_SECS when a host is known to need it.
    svc_limit=${NAC_MASTER_SVC_WAIT_SECS:-0}
    svc_wait=0
    svc_missing=""
    while [ "$svc_wait" -lt "$svc_limit" ]; do
        svc_missing=""
        for n in com.ovip.afw.ProfileManagement \
                 com.ovip.afwk.ResourcesResetManager \
                 com.contiautomotive.sensor; do
            dbus-send --system --print-reply --reply-timeout=1000 \
                --dest=org.freedesktop.DBus /org/freedesktop/DBus \
                org.freedesktop.DBus.NameHasOwner "string:$n" 2>/dev/null \
                | grep -q 'boolean true' || svc_missing="$svc_missing $n"
        done
        [ -z "$svc_missing" ] && break
        svc_wait=$((svc_wait+1)); sleep 1
    done
    echo "NAC_MASTER_SVC_WAIT wait=${svc_wait}s missing=${svc_missing:-none}"
    attempt=1
    while :; do
        echo "NAC_MASTER_START attempt=$attempt t=$(date +%s 2>/dev/null) fake_unit=ovip-sys-hmi-uifwkmasterprocess.service argv=/usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess -platform offscreen"
        # B8 (2026-12-01): a pid census at the moment of the start, so a crash
        # report or a dead process can be tied to a name instead of guessed.
        echo "NAC_MASTER_CENSUS attempt=$attempt bus=$(pidof dbus-daemon 2>/dev/null | tr ' ' ',') mocks=$(cat /tmp/nac-profile-mock.pid 2>/dev/null),$(cat /tmp/nac-mock-vehicle.pid 2>/dev/null) carinfo=$(pidof CarInfo 2>/dev/null) sensor=$(pidof SensorFramework 2>/dev/null) appfwk=$(pidof ApplicationFwkCore 2>/dev/null)"
        # Root-cause observer hand-off (inert unless NAC_MASTER_PRELOAD is set):
        # the wrappers exec the real master with these observers preloaded.
        start_master_native() {
            if [ -n "${NAC_MASTER_PRELOAD:-}" ]; then
                master_preload_env
                echo "NAC_MASTER_PRELOAD path=$LD_PRELOAD"
            fi
            start_native master /bin/sh /tmp/nac/nac-spy-exec.sh \
                /bin/sh /tmp/nac/nac-fake-unit.sh \
                ovip-sys-hmi-uifwkmasterprocess.service \
                /usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess -platform offscreen
        }
        start_master_native
        mp=$(cat /tmp/nac-hmi-master.pid 2>/dev/null)
        echo "NAC_MASTER_PID attempt=$attempt pid=$mp"
        w=0; owned_now=0
        olimit=${NAC_MASTER_OWN_WAIT_SECS:-60}
        while [ "$w" -lt "$olimit" ]; do
            master_owned && { owned_now=1; break; }
            w=$((w+1)); sleep 1
        done
        # B8 (2026-12-01): is the process we started still the one we started?
        # A recycled pid (the loader clone trick) would make the verdict and any
        # later crash report refer to a different process - say so explicitly.
        live=0; comm="?"
        if [ -n "$mp" ] && kill -0 "$mp" 2>/dev/null; then
            comm=$(cat "/proc/$mp/comm" 2>/dev/null)
            [ "$comm" = UIFwkMasterProce ] && live=1
        fi
        echo "NAC_MASTER_WAIT owned=$owned_now wait=${w}s attempt=$attempt pid=$mp lived=$live comm=${comm:-gone}"
        # Start the sampler right after the verdict so the death (if any) is
        # dated and named, not inferred.
        master_liveness_watch
        # Opt-in: the master's own blocked-thread evidence, taken while its
        # transport connection is still alive (attempt 1 is killed below).
        master_stall_dump "$mp"
        if [ "$owned_now" = 1 ]; then
            return 0
        fi
        # preserve this attempt's stderr before a retry truncates it
        cp /tmp/nac-hmi-master.log "/tmp/nac-master-stderr.attempt$attempt.log" 2>/dev/null
        if [ "$attempt" -ge 2 ]; then
            echo "NAC_MASTER_START_FAILED attempts=$attempt"
            return 1
        fi
        echo "NAC_MASTER_RETRY reason=not_owned attempt=2"
        [ -n "$mp" ] && kill "$mp" 2>/dev/null
        sleep 2
        attempt=2
    done
}

