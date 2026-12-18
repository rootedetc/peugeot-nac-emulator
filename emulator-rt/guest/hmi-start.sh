#!/bin/sh
# Observe native service startup without stopping at the master constructor.
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export HOME=/home/root XDG_RUNTIME_DIR=/tmp QT_QPA_PLATFORM=offscreen
export QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework
export DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket
# One dbus-daemon is started on DBUS_SYSTEM_BUS_ADDRESS below. Point BOTH bus
# variables at that same socket: Qt clients asking for the session bus and the
# libdbus regreply helper must land on the same bus as the system services.
nac_bus_addr=$DBUS_SYSTEM_BUS_ADDRESS
# T-BOOT-4: 1 when UIFwkMasterProcess was started right after the bus (see the
# opt-in block below); the historical late start is then skipped.
master_early=0

# One-shot regreply arming, shared with rt-start.sh. The guard file makes a
# double arm (hmi-start.sh early + rt-start.sh app/combined lane) impossible.
# This is a FALLBACK only: the authentic fix is the writable AEC DB staging
# below, which lets the stock AFW fire onDatabaseReady and reply natively.
arm_regreply() {
    if [ -e /tmp/nac/.regreply-armed ]; then
        echo NAC_RT_REGREPLY_ALREADY_ARMED
        return 0
    fi
    if [ ! -e /tmp/nac/libNacRegReply.so ] || [ "${NAC_RT_REGREPLY:-1}" != "1" ]; then
        echo NAC_RT_REGREPLY_SKIPPED
        return 0
    fi
    : > /tmp/nac/.regreply-armed || return 1
    env DBUS_SYSTEM_BUS_ADDRESS="$nac_bus_addr" \
        DBUS_SESSION_BUS_ADDRESS="$nac_bus_addr" \
        NAC_REGREPLY_SECS="${NAC_REGREPLY_SECS:-36000}" \
        LD_PRELOAD=/tmp/nac/libNacRegReply.so \
        /bin/busybox sleep 1000 &
    echo $! >/tmp/nac-regreply.pid
    # Keep the bare marker line EXACTLY as before for host witnesses; the bus
    # detail is a separate diagnostic line.
    echo NAC_RT_REGREPLY_ARMED
    echo "NAC_RT_REGREPLY_BUS=$nac_bus_addr"
}

# Bounded evidence dump used by the AEC DB watcher below: prove on the NEXT
# boot whether the stock AFW fired databaseReady/onDatabaseReady and whether
# /tmp/aec.db.sqlite (the recovery DB path) actually appeared.
nac_aec_dump() {
    echo NAC_RT_AFW_LOG_BEGIN
    tail -n 200 /tmp/nac-hmi-framework.log 2>&1
    echo NAC_RT_AFW_LOG_END
    echo NAC_RT_AEC_LS_BEGIN
    ls -l /tmp/aec.db.sqlite /tmp/ApplicationExecutionControl.db.sqlite /Data/mnt-wt 2>&1
    echo NAC_RT_AEC_LS_END
}

echo NAC_HMI_START_BEGIN
mount -t tmpfs tmpfs /var
mount -t tmpfs tmpfs /Data
mount -t tmpfs tmpfs /media
tar -xzf /tmp/nac/assets/readwrite-data.tar.gz -C / ./var
tar -xzf /tmp/nac/assets/ui-app-data-resource.tar.gz -C / ./media
mkdir -p /run/dbus /tmp/dltoffline /run/systemd/system /dev/shm
mount -t tmpfs tmpfs /dev/shm

# On-demand tile-app diagnostics (nac-tile-apps.sh diag) are launched from the
# initramfs shell, which does not inherit this environment. Persist the
# diagnostic switches in RAM so the launcher can pick them up; normal boots
# keep every one of them at its default and the launcher behaviour is
# byte-identical.
#
# initramfs shell, which does not inherit this environment. Persist the switches
# in RAM so the launcher can pick them up; normal boots keep the historic
# defaults and the launcher behaviour is byte-identical.
#
# ONE definition of the switch list: emulator-rt/guest/nac-tile-diag-env.sh.
# This block used to carry its own printf key list, which silently kept losing
# names added to the shared writer (phone run13, 2026-12-07: NAC_TILE_PHONE_MODE
# was in the shared list, never in this copy, so the launcher read mode=off and
# the whole D6 provider arm was inert). The writer is proven, not assumed: when
# the helper is missing or cannot write, say so on the console.
if [ -f /tmp/nac/nac-tile-diag-env.sh ] && \
        . /tmp/nac/nac-tile-diag-env.sh 2>/dev/null && \
        nac_tile_diag_write; then
    echo NAC_RT_TILE_DIAG_ENV_WRITTEN path=${NAC_TILE_DIAG_ENV:-/tmp/nac-tile-diag.env}
else
    echo NAC_RT_TILE_DIAG_ENV_WRITE_FAILED helper=/tmp/nac/nac-tile-diag-env.sh
fi
# nav run4 REGRESSION (found in run5 prep, notes/re/nav-prebus-death-
# 2026-12-07.md §2.2): this file used to be a hand-written printf list that
# carried 11 keys, while nac-tile-apps.sh read the shared list from
# nac-tile-diag-env.sh. The 13 keys that only existed in the shared list -
# NAC_RT_NAV_OPEN_SPY, NAC_RT_NAV_SPY_REGISTRY, NAC_RT_NAV_STACK_ALL,
# NAC_RT_NAV_HOLDER_BIND, NAC_RT_NAV_HOLDER_TRACE, NAC_RT_CRASH_PRELOAD,
# the NAC_TILE_PHONE_* / NAC_PHONE_MOCK_* family and (added 2026-12-07 with
# this fix) NAC_RT_NAV_HOLDER_WD / NAC_RT_NAV_REFLECTION_SUFFIX - were
# therefore NEVER persisted, so the launcher always saw them unset. That is
# why run4 asked for NAC_RT_NAV_HOLDER_TRACE=pers and the preload still
# logged `TRACE pers=off fd04=off reason=switch_off`: the switch never
# reached it. One definition only: nac_tile_diag_write().
nactile_diag_helper=/tmp/nac/nac-tile-diag-env.sh
if [ -f "$nactile_diag_helper" ]; then
    . "$nactile_diag_helper"
    nac_tile_diag_write || echo NAC_TILE_DIAG_WRITE_FAILED
else
    echo NAC_TILE_DIAG_HELPER_MISSING path=$nactile_diag_helper
fi

# ---- AEC / persistence writable staging (PRIMARY fix for real-app exit) ----
# RE, all literals from the shipped read-only rootfs:
#  libAEC.so: "ApplicationExecutionControl.db.sqlite",
#     "CDatabaseHandler::onDatabasePathAvailable: database Path: ",
#     "CApplicationManager::onDatabaseReady: ... Database not initialized successfully!"
#     databasePathAvailable(QString) -> onDatabasePathAvailable(QString) ->
#     databaseReady(bool) -> onDatabaseReady(bool) -> CallerReference::send().
#  libDatabaseAccessManagement.so: QSQLITE / QSqlDatabase::setDatabaseName/open,
#     "/tmp/aec.db.sqlite" = RECOVERY path
#     ("ERROR RETURNED BY THE PERSISTENCE! SWITCHING TO RECOVERY PATH"),
#     "/usr/share/ovip/AppFwk/InstalledApplications/" = manifest folder,
#     "ERG_OVIP_APP_FWK_CORE_DATABASE_HASH" = persistence checksum key.
#  libpersistence_client_library.so.7 + libpers_common.so.2: "/Data/mnt-rd",
#     "/Data/mnt-wt/%s%s", "/Data/mnt-wt/shared/public%s", "/Data/mnt-c/...".
#  etc/ovip-sys-rw-mount-points.cfg: "/Data/mnt-wt" is the RW write-through fs.
#  etc/phm_detect_db_corruption.cfg: "/Data/mnt-wt/shared/public/wt.itz".
#  libResetManager.so: "/mnt/mmc_ovip_rw/media/datastore_rw/var/local/sem/spy/".
# hmi-start.sh mounted tmpfs on /Data above and only untarred ./var + ./media,
# so the stock /Data/mnt-wt / mnt-rd / mnt-c / shared / public trees are EMPTY.
# Recreate them (they inherit the /Data tmpfs -> writable) BEFORE
# ApplicationFwkCore starts, so the stock CDatabaseAccessManager can create its
# sqlite DB and fire onDatabaseReady natively. Exact primary DB directory is
# runtime-resolved by the persistence RCT and cannot be proven from the shipped
# snapshot, so a broad candidate set is made writable instead (see BOOT-LANE.md).
mkdir -p /Data/mnt-wt /Data/mnt-rd 2>/dev/null
# Stock rootfs has /Data/mnt-c -> mnt-wt (persistence cache alias).
[ -e /Data/mnt-c ] || ln -s mnt-wt /Data/mnt-c 2>/dev/null
# Explicit nested tmpfs on the two real persistence roots (best effort; the
# parent /Data is already tmpfs, so mkdir alone is writable if this is refused).
mount -t tmpfs tmpfs /Data/mnt-wt 2>/dev/null
mount -t tmpfs tmpfs /Data/mnt-rd 2>/dev/null
mkdir -p \
    /Data/mnt-wt/public/efs \
    /Data/mnt-wt/shared/public \
    /Data/mnt-wt/shared/group \
    /Data/mnt-wt/msgManager/node \
    /Data/mnt-wt/opkg \
    /Data/public/efs \
    /Data/shared/public \
    /var/persistency/recovery \
    /var/lib/node-startup-controller \
    /media/datastore_rw \
    /mnt/mmc_ovip_rw/media/datastore_rw/var/local/sem/spy \
    /tmp 2>/dev/null
# /usr is NOT tmpfs. The only /usr path in the AEC chain is the manifest folder;
# CDatabaseAccessManager only READS it (QXmlStreamReader + QCryptographicHash),
# so a blind tmpfs bind would hide the 30 shipped *.xml manifests and break DB
# regeneration. Make it writable only after copying those manifests into the
# tmpfs backing dir (byte-identical content, so checksum/readXml stay correct).
nac_man_src=/usr/share/ovip/AppFwk/InstalledApplications
nac_man_tmp=/tmp/nac-aec-manifests
mkdir -p "$nac_man_tmp" 2>/dev/null
cp "$nac_man_src"/*.xml "$nac_man_tmp"/ 2>/dev/null
if [ -f "$nac_man_tmp/MediaManifest.xml" ] && \
   [ -f "$nac_man_tmp/SettingsManifest.xml" ] && \
   mount --bind "$nac_man_tmp" "$nac_man_src" 2>/dev/null; then
    nac_man_state="$nac_man_src(writable,tmpfs-bind)"
else
    nac_man_state="$nac_man_src(read-only,bind-skipped)"
fi
# One short marker per path (the serial console wraps at ~80 columns, so a
# single long list would be truncated). Every path listed here was made
# writable above (tmpfs dir, nested tmpfs mount, or verified tmpfs bind).
nac_aec_list="/Data/mnt-wt /Data/mnt-wt/public/efs /Data/mnt-wt/shared/public /Data/mnt-wt/shared/group /Data/mnt-wt/msgManager/node /Data/mnt-wt/opkg /Data/mnt-rd /Data/mnt-c /Data/public/efs /Data/shared/public /var/persistency/recovery /var/lib/node-startup-controller /media/datastore_rw /mnt/mmc_ovip_rw/media/datastore_rw/var/local/sem/spy /tmp $nac_man_state"
nac_aec_count=0
for d in $nac_aec_list; do
    echo "NAC_RT_AEC_WRITABLE=$d"
    nac_aec_count=$((nac_aec_count+1))
done
echo "NAC_RT_AEC_WRITABLE_COUNT=$nac_aec_count"
# Loopback is required by `dlt-receive -a localhost` (127.0.0.1:3490). No
# guest startup script brings `lo` up, which is why that connect() failed.
ifconfig lo 127.0.0.1 up 2>/dev/null
# ---- end AEC / persistence staging ----

# ---- Status-line group plugins (RAM-only workaround, r20) ------------------
# GroupProviderApi::loadPlugins() dlopens every *.so in
# /usr/lib/ovip/GroupsPlugins. The stock Internet group plugin looks up a
# SystemConfigurationService interface and, when the lookup fails, derefs a
# null member (SIGSEGV in InternetHMIGroupPlugin::initialize+0xcd8 — r20
# evidence). That service is absent in this diagnostic stack (no car
# configuration/SSW backend). Stage a filtered, disposable view with ONLY the
# InternalApplication group plugin (the real time/temperature group QML); the
# other plugins are for car services the emulator does not have (internet,
# radio, phone, climate, mirrorlink, nav). No UI is drawn here: the files are
# the stock ones, linked from the read-only rootfs into a tmpfs directory and
# bind-mounted for the HMI's read. NAC_RT_GROUP_PLUGINS=all keeps the stock
# directory (and the known crash path).
if [ "${NAC_RT_GROUP_PLUGINS:-internal}" = "internal" ] && \
   [ -d /usr/lib/ovip/GroupsPlugins ]; then
    nac_groups_src=/usr/lib/ovip/GroupsPlugins
    nac_groups_tmp=/tmp/nac-groups-plugins
    mkdir -p "$nac_groups_tmp" 2>/dev/null
    for f in "$nac_groups_src"/libInternalApplicationGroupPlugin.so* \
             "$nac_groups_src"/libGroupsPluginInterface.so*; do
        [ -f "$f" ] || continue
        # Copy the TARGET bytes: absolute symlinks would point into the very
        # directory this bind mount shadows. RAM-only copy of stock files.
        cp -Lf "$f" "$nac_groups_tmp/${f##*/}" 2>/dev/null
    done
    if mount --bind "$nac_groups_tmp" "$nac_groups_src" 2>/dev/null; then
        echo "NAC_RT_GROUP_PLUGINS=internal-only (tmpfs bind, real files)"
    else
        echo NAC_RT_GROUP_PLUGINS_BIND_FAILED
    fi
else
    echo "NAC_RT_GROUP_PLUGINS=${NAC_RT_GROUP_PLUGINS:-all} (stock directory)"
fi

[ -n "$NAC_RT_LOGGER" ] && mount --bind /tmp/nac/logger /usr/lib/ovip/OVIPLogger/backends
dbus-daemon --session --fork --address="$DBUS_SYSTEM_BUS_ADDRESS"
[ -x /tmp/nac/qt-probe ] && /tmp/nac/qt-probe -platform offscreen
echo HMI_QT_PROBE_STATUS=$?
start_native() {
    name=$1
    shift
    # Opt-in, inert by default: trace the stock HOME input-command path inside
    # the real master only (NAC_HOME_TRACE=1). The .so resolves its originals
    # with dlsym(RTLD_NEXT) and does nothing when the symbol is missing, so it
    # cannot break the master; without the env it is not preloaded at all.
    home_trace=
    if [ "$name" = master ] && [ "${NAC_HOME_TRACE:-0}" = "1" ] \
            && [ -e /tmp/nac/libNacHomeTrace.so ]; then
        home_trace=/tmp/nac/libNacHomeTrace.so
        echo "NAC_HOME_TRACE_PRELOAD path=$home_trace"
    fi
    if [ "${NAC_RT_DBUS_TRACE:-0}" = "1" ]; then
        # Diagnostic D-Bus call tracing: the same bridge .so also carries the
        # QDBusMessage::createMethodCall pass-through logger.
        env LD_PRELOAD="${home_trace:+$home_trace:}/tmp/nac/libNacStreamBridge.so" \
            "$@" >"/tmp/nac-hmi-$name.log" 2>&1 &
    elif [ -n "$home_trace" ]; then
        env LD_PRELOAD="$home_trace" "$@" >"/tmp/nac-hmi-$name.log" 2>&1 &
    else
        "$@" >"/tmp/nac-hmi-$name.log" 2>&1 &
    fi
    echo $! >"/tmp/nac-hmi-$name.pid"
}
# ---- master start guard (harness fix, not a firmware change) --------------
# Slow boots (175-181 s) sometimes never start UIFwkMasterProcess at all while
# fast boots (72-81 s) always do; the HMI then runs with no org.ovip.uifwk and
# every LUC call is ServiceUnknown. This wrapper records the bus state before
# the start, logs the fake unit / real argv / pid with timestamps, preserves
# the master's own stderr per attempt, waits for the bus and for the name, and
# retries the start once. Markers:
#   NAC_MASTER_PROBE socket=0|1 listnames=0|1
#   NAC_MASTER_BUS_WAIT wait=Ns ready=0|1
#   NAC_MASTER_START attempt=N t=... fake_unit=... argv=...
#   NAC_MASTER_PID attempt=N pid=...
#   NAC_MASTER_WAIT owned=0|1 wait=Ns attempt=N
#   NAC_MASTER_RETRY reason=not_owned attempt=2
#   NAC_MASTER_START_FAILED attempts=N
# Env: NAC_MASTER_BUS_WAIT_SECS (30), NAC_MASTER_OWN_WAIT_SECS (60).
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
    # 0.2 s poll steps (G1 boot budget 2026-12-12, guest clock 1.0x wall):
    # the knob keeps its seconds meaning, so the bound is scaled by 5 and the
    # printed marker stays in whole seconds.
    wlimit=$(( ${NAC_MASTER_BUS_WAIT_SECS:-30} * 5 ))
    while [ "$i" -lt "$wlimit" ] && [ "$answers" != 1 ]; do
        i=$((i+1)); sleep 0.2
        answers=0; master_bus_ok "$sock" && answers=1
    done
    i=$((i / 5))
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
        # 0.2 s poll steps (G1 boot budget 2026-12-12): nac_mw counts 0.2 s
        # steps while the limit stays in seconds; the marker keeps printing
        # whole seconds.
        nac_mw=0; nac_mlimit=$(( ${NAC_MASTER_MOCK_WAIT_SECS:-8} * 5 ))
        while :; do
            nac_mock_owner "$1" && nac_mock_pid_ok "$2" "$3" && break
            [ "$nac_mw" -ge "$nac_mlimit" ] && break
            nac_mw=$((nac_mw+1)); sleep 0.2
        done
        nac_mw=$((nac_mw / 5))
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
                nac_mw=$((nac_mw+1)); sleep 0.2
            done
            nac_mw=$((nac_mw / 5))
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
            # The profile stand-in is whichever one start_profile_mock launched:
            # the opt-in multi-client provider has its own hold process/pidfile.
            if [ "${NAC_RT_PROFILE_PROVIDER_MULTI:-0}" = "1" ] &&
               [ -f /tmp/nac-profile-multi.pid ]; then
                nac_wait_mock com.ovip.afw.ProfileManagement \
                    /tmp/nac-profile-multi.pid sleep profile
            elif [ "${NAC_RT_PROFILE_MOCK:-1}" = "1" ]; then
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
    svc_limit=$(( ${NAC_MASTER_SVC_WAIT_SECS:-0} * 5 ))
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
        svc_wait=$((svc_wait+1)); sleep 0.2
    done
    svc_wait=$((svc_wait / 5))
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
        # 0.2 s poll steps (G1 boot budget 2026-12-12): the knob keeps its
        # seconds meaning, so the bound is scaled by 5 and the NAC_MASTER_WAIT
        # marker keeps printing whole seconds.
        olimit=$(( ${NAC_MASTER_OWN_WAIT_SECS:-60} * 5 ))
        while [ "$w" -lt "$olimit" ]; do
            master_owned && { owned_now=1; break; }
            # A master process that already exited can never own the name;
            # fail the attempt now instead of spending the full bounded wait
            # before the single retry. Both wrappers (nac-spy-exec.sh /
            # nac-fake-unit.sh) exec, so $mp stays valid for kill -0.
            if [ -z "$mp" ] || ! kill -0 "$mp" 2>/dev/null; then
                master_gone=1
                break
            fi
            w=$((w+1)); sleep 0.2
        done
        w=$((w / 5))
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

# Opt-in boot-speed reorder: DispMgrDaemon only needs the bus and the mounted
# /var,/Data,/media (all ready here). Starting it now lets its
# com.contiautomotive.DisplayManager name appear while the rest of the service
# staging runs, instead of after it. Started AFTER qt-probe so two Qt processes
# never race on a cold fontconfig cache (r19). Default 0 => the historical
# start order in start_display_stack. Measured 2026-11-28 on the owner Mac:
# neutral (the name still did not appear before the master was ready), so this
# is a knob for hosts where the display name gates the master, not a default.
if [ "${NAC_RT_DISPMGR_EARLY:-0}" = "1" ]; then
    start_native dispmgr /usr/bin/DispMgrDaemon
    echo NAC_RT_DISPMGR_EARLY_STARTED
fi
# AFW ProfileManagement stand-in (user-switch detection). Moved above the
# early-master block so T-BOOT-4 can start it before UIFwkMasterProcess; the
# late call site reuses it (pid guard) when T-BOOT-4 is off.
start_profile_mock() {
    # B8 multi-client stand-in (opt-in): it replaces the single-client stub and
    # must own com.ovip.afw.ProfileManagement BEFORE the master's
    # ProfileManagerConsumer registers, so it is launched here at this existing
    # pre-master profile boundary. The hook is sourced (not exec'd), starts the
    # constructor-only .so through the LD_PRELOAD hold pattern and waits
    # synchronously for real name ownership; its exit status - not pid
    # liveness - decides whether there is a fallback. The default lane never
    # enters this block, so its timing is unchanged.
    if [ "${NAC_RT_PROFILE_PROVIDER_MULTI:-0}" = "1" ]; then
        if [ -f /tmp/nac/services.d/45-profile-provider-multi.sh ]; then
            . /tmp/nac/services.d/45-profile-provider-multi.sh
            nac_pm_rc=$?
            [ "$nac_pm_rc" = 0 ] && return 0
            if [ "${NAC_RT_PROFILE_MOCK:-1}" = "1" ]; then
                echo "NAC_RT_PROFILE_PROVIDER_MULTI_FALLBACK reason=not_ready"
            else
                echo "NAC_RT_PROFILE_PROVIDER_MULTI_NO_FALLBACK reason=not_ready mock=0"
            fi
        else
            echo "NAC_RT_PROFILE_PROVIDER_MULTI_FALLBACK reason=hook_absent"
        fi
    fi
    [ "${NAC_RT_PROFILE_MOCK:-1}" = "1" ] || { echo NAC_RT_PROFILE_MOCK_SKIPPED; return 0; }
    [ "${NAC_RT_AEC_DEBUG:-1}" = "1" ] || { echo NAC_RT_PROFILE_MOCK_AFW_REAL; return 0; }
    [ -e /tmp/nac/libNacProfileMock.so ] || { echo NAC_RT_PROFILE_MOCK_MISSING; return 0; }
    # B8 deterministic single-client delivery (notes/b8-det-2026-12-08.md):
    # opt-in. Default off = the stock 2026-12 stub schedule. The marker is
    # printed here so a run can prove which arm the guest actually executed.
    if [ "${NAC_PROFILE_DET:-0}" = "1" ]; then
        echo "NAC_RT_PROFILE_MOCK_DET det=1 single_client=1"
    else
        echo "NAC_RT_PROFILE_MOCK_DET det=0 stock=1"
    fi
    if [ -f /tmp/nac-profile-mock.pid ] &&
       kill -0 "$(cat /tmp/nac-profile-mock.pid 2>/dev/null)" 2>/dev/null; then
        echo NAC_RT_PROFILE_MOCK_ALREADY
        return 0
    fi
    DBUS_SYSTEM_BUS_ADDRESS="$DBUS_SYSTEM_BUS_ADDRESS" \
        NAC_PROFILE_DET="${NAC_PROFILE_DET:-0}" \
        NAC_PROFILE_MOCK_OP1_TICKS="${NAC_PROFILE_MOCK_OP1_TICKS:-15}" \
        NAC_PROFILE_MOCK_OP2_TICKS="${NAC_PROFILE_MOCK_OP2_TICKS:-45}" \
        LD_PRELOAD=/tmp/nac/libNacProfileMock.so \
        /bin/busybox sleep 86400 >/tmp/nac-profile-mock.log 2>&1 &
    echo $! >/tmp/nac-profile-mock.pid
    echo NAC_RT_PROFILE_MOCK_STARTED
}
# T-BOOT-4 (opt-in, default off): start the real UIFwkMasterProcess right after
# the bus and the Qt font probe, so its ~10 s init overlaps the lifecycle stack
# and the four offscreen sidebar Qt apps (started below) instead of following
# them. The four sidebar apps are already background processes, so they run
# concurrently; the explicit bounded waits at the end of this script cover
# master name + sidebar providers. Deliberately limited to lanes without
# persistence seeding (SEED_RCT/SEED_HMI_LUC/DATETIME_DISP=0) and to the debug AEC reply
# service (AEC_DEBUG=1), because those prerequisites are staged later in the
# historical order; any other combination keeps the old order and says so.
case "${NAC_RT_MODE:-hmi}" in
app|combined)
    if [ "${NAC_RT_MASTER_EARLY:-0}" = "1" ]; then
        if [ "${NAC_RT_AEC_DEBUG:-1}" != "1" ]; then
            echo NAC_RT_MASTER_EARLY_SKIPPED reason=aec_debug
        elif [ "${NAC_RT_SEED_RCT:-0}" = "1" ] || [ "${NAC_RT_SEED_HMI_LUC:-0}" = "1" ] ||
             [ "${NAC_RT_DATETIME_DISP:-0}" = "1" ]; then
            echo NAC_RT_MASTER_EARLY_SKIPPED reason=persistence_seed
        else
            master_early=1
            start_profile_mock
            start_native master /bin/sh /tmp/nac/nac-spy-exec.sh \
                /bin/sh /tmp/nac/nac-fake-unit.sh \
                ovip-sys-hmi-uifwkmasterprocess.service \
                /usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess -platform offscreen
            echo NAC_RT_MASTER_EARLY_STARTED
        fi
    fi
    ;;
esac
# Optional: arm the forged-reply helper here (before the app lane) instead of
# in rt-start.sh. The guard file keeps it to exactly one arm per boot.
[ "${NAC_RT_REGREPLY_EARLY:-0}" = "1" ] && arm_regreply
# The OEM daemon expects a systemd watchdog period; without one its timer fd
# remains invalid and it spins while flooding the log. No watchdog reply is faked.
# DLT is opt-out for automated witnesses: the daemon detaches, reopens
# /dev/console and can flood the emulated UART; that starves extra.cmd input.
if [ "${NAC_RT_DLT:-1}" = "1" ]; then
    start_native dlt /bin/busybox env WATCHDOG_USEC=20000000 /usr/bin/dlt-daemon
fi
start_native nsm /bin/sh /tmp/nac/nac-spy-exec.sh /bin/sh /tmp/nac/nac-fake-unit.sh node-state-manager.service /usr/bin/NodeStateManager
# Real lifecycle stack (only in the real-status-bar lane so the automated
# witnesses keep their exact previous behaviour):
#  - a REAL `systemd --user` manager (firmware /bin/systemd, v204) on this
#    private bus. Nothing is shimmed: the stock NSC below speaks the genuine
#    org.freedesktop.systemd1 API, and the stock LUC units are started by it.
#  - the stock Node Startup Controller (node-startup-controller.service,
#    WantedBy=focussed.target) which drives NSM through the startup lifecycle
#    to application mode 3 and runs the LUC app/group units.
#  - the real date-and-time daemon and HMISystemApplication (internal-app /
#    settings interfaces used by the status-line group plugins).
if [ "${NAC_RT_STATUSBAR_SHOW:-0}" = "1" ]; then
    mkdir -p /run/user/0 /home/root/.config/systemd/user /var/lib/node-startup-controller
    chmod 700 /run/user/0
    # Put the stock LUC units into the user-manager scope (symlinks to the
    # real unit files; no edits). A oneshot stub satisfies wayland dependencies
    # without a GPU: the apps are not what this lane starts.
    for u in luc-manager.service luc@.service; do
        [ -e "/home/root/.config/systemd/user/$u" ] || \
            ln -sf "/etc/systemd/system/$u" "/home/root/.config/systemd/user/$u"
    done
    if [ ! -e /home/root/.config/systemd/user/wayland.service ]; then
        printf '[Unit]\nDescription=stub wayland for the QEMU lane (no GPU)\n[Service]\nType=oneshot\nExecStart=/bin/true\nRemainAfterExit=yes\n' \
            > /home/root/.config/systemd/user/wayland.service
    fi
    # NAC_RT_LUC_SKIP_NSC=1: keep the sidebar services below (datetime/
    # carinfo/systemapp/settingsapp) but skip the systemd-user/shim/NSC
    # lifecycle stack - for Task B statusbar experiments on hosts where the
    # NSC spawn freezes the guest (see notes/CLOUD-SESSION-2026-11-26.md).
    if [ "${NAC_RT_LUC_SKIP_NSC:-0}" = "1" ]; then
        echo NAC_RT_LUC_STACK_SKIPPED
    else
    start_native systemduser /bin/busybox env \
        DBUS_SESSION_BUS_ADDRESS="$DBUS_SYSTEM_BUS_ADDRESS" \
        XDG_RUNTIME_DIR=/run/user/0 HOME=/home/root \
        /bin/systemd --user
    if wait_for_name org.freedesktop.systemd1 "${nac_systemd_wait:-15}"; then
        echo NAC_RT_SYSTEMD_USER_READY
    else
        echo NAC_RT_SYSTEMD_USER_TIMEOUT
    fi
    # The real systemd --user above segfaults on this kernel; give the stock
    # NSC a minimal systemd1 Manager that executes the luc@ unit bodies itself.
    if [ "${NAC_RT_SYSTEMD_SHIM:-0}" = "1" ] && [ -e /tmp/nac/libNacSystemdShim.so ]; then
        start_native systemdshim /bin/busybox env NAC_SYSTEMD_SHIM=1 \
            LD_PRELOAD=/tmp/nac/libNacSystemdShim.so /bin/busybox sleep 86400
        sleep 1
        echo NAC_RT_SYSTEMD_SHIM_STARTED
    fi
    # LUC manager must run before the LUC clients NSC starts (it owns the FIFO).
    # In the shim lane this call is skipped: the v204 systemctl here talks to the
    # shim Manager and every boot that reaches this call with the shim live
    # has frozen at exactly this point (w6-apps-shim6/7/8/9 consoles; the
    # non-shim lane keeps the stock call).
    if [ "${NAC_RT_SYSTEMD_SHIM:-0}" = "1" ]; then
        echo NAC_RT_LUCMGR_SKIPPED_IN_SHIM_LANE
    else
        /bin/busybox env DBUS_SESSION_BUS_ADDRESS="$DBUS_SYSTEM_BUS_ADDRESS" \
            XDG_RUNTIME_DIR=/run/user/0 HOME=/home/root \
            /usr/bin/systemctl --user start luc-manager.service 2>/dev/null \
            && echo NAC_RT_LUCMGR_STARTED || echo NAC_RT_LUCMGR_START_FAILED
    fi
    # The v204-era "systemctl --user" cannot reach the shim's Manager (it
    # prefers the private user-manager socket), so in this lane the luc-manager
    # never started and /tmp/luc-manager.fifo never existed (w6-apps-shim4
    # evidence). Run the stock unit body directly, exactly as the unit's
    # ExecStart would, so NSC's later luc@ clients have their FIFO peer.
    if [ ! -e /tmp/luc-manager.fifo ]; then
        # NOT started directly: the stock script daemonizes only under a
        # /bin/systemd parent, and its dlt-adaptor-stdin pipeline reopens
        # /dev/console and froze the whole lane (w6-apps-shim6 evidence).
        # The stock luc-client.sh creates the FIFO itself when it needs it,
        # and the missing manager does not gate the StartUnit/LUC markers.
        echo NAC_RT_LUCMGR_DIRECT_SKIPPED
    fi
    # NAC_RT_NSC_DELAY: park the NSC start past the master/HMI init churn.
    # On a loaded TCG guest the vCPU scheduler stalls at exactly this spawn
    # (see notes/CLOUD-SESSION-2026-11-26.md freeze forensics); the knob is
    # opt-in for diagnostic boots and defaults to no delay.
    [ -n "${NAC_RT_NSC_DELAY:-}" ] && sleep "$NAC_RT_NSC_DELAY"
    # NOTE: the backslash after `env` is load-bearing. Commit 6d086fd dropped it
    # (trailing space instead), which made `start_native nsc /bin/busybox env`
    # run `busybox env` and then execute NSC synchronously in this script: the
    # lane blocked forever right before NAC_RT_NSC_STARTED (the "NSC spawn
    # freeze" in evidence/w6-apps-shim6..14-frozen). Keep the continuation.
    start_native nsc /bin/busybox env \
        LUC_PATH=/var/lib/node-startup-controller/last-user-conext \
        /bin/sh /tmp/nac/nac-spy-exec.sh \
        /bin/sh /tmp/nac/nac-fake-unit.sh node-startup-controller.service \
        /usr/lib/node-startup-controller-1/node-startup-controller
    echo NAC_RT_NSC_STARTED
    fi
    # NAC_RT_LUC_ONLY=1 keeps the systemd1-shim/NSC/NSM lifecycle stack but
    # skips the offscreen Qt sidebar apps (datetime/carinfo/systemapp/
    # settingsapp): on an I/O-starved TCG guest these dominate the load
    # average and starve the master's init, so Task A (StartUnit -> LUC ->
    # sgnShowMainScreen) can be probed without them.
    if [ "${NAC_RT_LUC_ONLY:-0}" = "1" ]; then
        echo NAC_RT_LUC_ONLY_SIDEBARS_SKIPPED
    else
    # NAC_RT_DATETIME_DAEMON=0 skips the stock date-and-time daemon. Its
    # CarInfo SetTime round-trip can feed back into another client's clock
    # write and make systemd log "Time has been changed" thousands of times,
    # which floods the 115200 console and starves the HMI start. The mock
    # vehicle already sets a valid clock once at boot.
    if [ "${NAC_RT_DATETIME_DAEMON:-1}" = "1" ]; then
        start_native datetime /usr/bin/date-and-time
    else
        echo NAC_RT_DATETIME_DAEMON_SKIPPED
    fi
    # CarInfo is the real provider of com.contiautomotive.carinfo, which the
    # Qt Service Framework maps to com.ovip.afw.carinfo.DateTime (clock) and the
    # odometer interface. Unit: ovip-core-ssw-carinfo.service (ExecStart=/usr/bin/CarInfo).
    start_native carinfo /usr/bin/CarInfo
    start_native systemapp /usr/bin/ovip/SSWHmi/HMISystemApplication -platform offscreen
    # Settings app hosts com.ovip.interHMI.Communication.SettingsHMI, which the
    # QSF maps to continental.services.SettingsDataServiceInterface (temperature
    # unit/availability for the status line). The combined tile-router lane must
    # skip this OFFSCREEN instance so the real, visible SettingsApp can own that
    # bus name when the Settings tile is launched (NAC_RT_SIDEBAR_SETTINGS_APP=0).
    if [ "${NAC_RT_SIDEBAR_SETTINGS_APP:-1}" = "1" ]; then
        start_native settingsapp /usr/bin/ovip/Settings/SettingsApp -platform offscreen
    else
        echo NAC_RT_SIDEBAR_SETTINGS_APP_SKIPPED
    fi
    echo NAC_RT_SIDEBAR_SERVICES_STARTED datetime=1 systemapp=1 carinfo=1 settingsapp=1
    fi
fi
# ---- Real app-dependency services (Settings/Drive M1) ----------------------
# Settings and Drive are not satisfied by the carousel stack: both consult the
# shipped SSW/OVIP services while their main window is constructed. Start the
# real daemons (their stock units' ExecStart lines) before any on-demand app is
# launched. Every one is optional: a failure only logs a NAC_RT_*_FAIL marker
# and the boot continues (the combined lane's witnesses are unaffected).
app_services() {
    [ "${NAC_RT_APP_SERVICES:-0}" = "1" ] || { echo NAC_RT_APP_SERVICES_SKIPPED; return 0; }
    # Vehicle/sensor mock (W2 hook) is idempotent (pid file) and the master and
    # CarInfo want its names while they initialise, not 300 s later. Source it
    # here so it is up before the master starts; start_service_hooks later sees
    # the pid file and reports ALREADY_RUNNING.
    if [ -f /tmp/nac/services.d/20-vehicle-status.sh ] && [ -e /tmp/nac/libNacMockVehicle.so ]; then
        . /tmp/nac/services.d/20-vehicle-status.sh
    fi
    # Sensor framework: Settings' SettingsAppLogic calls
    # com.contiautomotive.sensor getSockAddress. W2's 20-vehicle-status hook
    # already owns that name with its mock (when present), so only start the
    # real daemon when the hook is not installed.
    if [ "${NAC_RT_SENSORFW:-1}" = "1" ] && [ -x /usr/bin/SensorFramework ] &&
       [ ! -e /tmp/nac/libNacMockVehicle.so ] &&
       [ -z "$(pidof SensorFramework)" ]; then
        start_native sensorfw /bin/busybox env GNSS_DIR=/etc/pos /usr/bin/SensorFramework
        echo NAC_RT_SENSORFW_STARTED
    fi
    # Persistence admin + cache: libpersistence_client_library (used by Drive
    # and by CPersistence in the Settings window) registers with the real
    # org.genivi.persistence.admin daemon; without it pclInitLibrary fails.
    if [ "${NAC_RT_PERSIST:-1}" = "1" ]; then
        for s in "persadm /usr/bin/pers_admin_svc" "perscache /usr/bin/ssw_pers_cache_svc"; do
            set -- $s
            n=$1; shift
            [ -x "$1" ] || continue
            [ -n "$(pidof "${1##*/}")" ] && continue
            start_native "$n" "$@"
            echo "NAC_RT_PERSIST_START $n"
        done
    fi
    # User profile manager: Settings' CProfileConfiguration connects to
    # org.genivi.profile_mgmt_ctrl (stock unit oip_not_used_user-profile-mgr).
    if [ "${NAC_RT_PROFILE:-1}" = "1" ] && [ -x /usr/bin/UserProfileManager ] &&
       [ -z "$(pidof UserProfileManager)" ]; then
        start_native profile /usr/bin/UserProfileManager
        echo NAC_RT_PROFILE_STARTED
    fi
    # AudioManager / AudioSystemAdapter belong to W3's 30-radio-audio hook,
    # which starts PulseAudio first and then the real daemons; do not race it.
    # The AFW ProfileManagement mock is started by start_profile_mock() before
    # the master, independent of app_services (see below).
    # CEA stack for Drive is started by the tile launcher (start_cea_stack) so
    # it cannot race the HMI's first Qt/font initialisation at boot.
}
case "${NAC_RT_MODE:-hmi}" in
    app|combined) app_services ;;
    *) echo NAC_RT_APP_SERVICES_SKIPPED mode=${NAC_RT_MODE:-hmi} ;;
esac
# ---- AEC debug service (app / combined lanes only) -------------------------
# r16 proved dbus-daemon 1.8.20 never delivers a unicast METHOD_CALL to an
# eavesdropper (only the NameAcquired signal arrived), so a THIRD-PARTY forged
# method_return is impossible. The deterministic lane fix is to let
# libNacRegReply.so OWN com.ovip.afw.ApplicationExecutionControl and answer
# onRegisterApplication NATIVELY (addressed recipient => daemon accepts the
# reply). In these lanes the real ApplicationFwkCore is not started: its AEC
# sqlite DB cannot initialise in RAM-only mode (pclInitLibrary fails, DLT), so
# it would never send the reply anyway. This is an explicitly allowed DEBUG
# stand-in for one missing backend service; every UI pixel is still rendered by
# the real stock app binary. Set NAC_RT_AEC_DEBUG=0 to keep the real AFW.
nac_aec_debug=0
case "${NAC_RT_MODE:-hmi}" in
    app|combined)
        if [ "${NAC_RT_AEC_DEBUG:-1}" = "1" ] && [ -e /tmp/nac/libNacRegReply.so ]; then
            nac_aec_debug=1
            arm_regreply
            echo "NAC_RT_AEC_DEBUG_SERVICE_ARMED name=com.ovip.afw.ApplicationExecutionControl"
        fi
        ;;
esac
# ApplicationFwkCore: preload libNacAfwInit.so (default on, NAC_RT_AFW_INIT=0
# disables) so the stock AFW extension qt_plugin_instance ctors run and the
# CallerReference QtDBus metatype is registered — without it the AFW cannot
# relay CApplicationControlService::registerApplication and every real app
# parks in onRegistrationDone (notes/RE-CALLERREF.md). Combined with the
# optional D-Bus trace bridge.
if [ "$nac_aec_debug" = "1" ]; then
    echo "NAC_RT_AFW_SKIPPED (AEC debug service owns the name; NAC_RT_AEC_DEBUG=1)"
elif [ "${NAC_RT_AFW_INIT:-1}" = "1" ] && [ -e /tmp/nac/libNacAfwInit.so ]; then
    afw_preload=/tmp/nac/libNacAfwInit.so
    if [ "${NAC_RT_DBUS_TRACE:-0}" = "1" ]; then
        afw_preload="/tmp/nac/libNacStreamBridge.so:$afw_preload"
    fi
    # Opt-in contract (parsed by nac_afw_init_env.h, shared with its host
    # test): NAC_AFW_INIT=1 explicitly enables and loads the default
    # 8-extension list in dependency order; =0 explicitly disables
    # registration and keeps only the pass-through hooks; an absolute
    # colon-separated list selects custom libraries. terra-fix-e1/e2 passed 1
    # but the old parser treated every nonempty value except "0" as a literal
    # path list, so it called dlopen("1") and the default list never ran
    # (evidence NO-CLAIM). Keep native mode opt-in: r15 saw the constructor
    # block at extension 3/8 in the old shim, so the stock/forged-reply lane
    # stays the default until a native run is observed.
    nac_afw_init_env=1
    if [ "${NAC_RT_AFW_NATIVE:-0}" != "1" ]; then
        nac_afw_init_env=0
        echo "NAC_RT_AFW_NATIVE_DISABLED (stock AFW startup; forged reply primary)"
    else
        echo "NAC_RT_AFW_NATIVE_ENABLED (8-extension ctor registration)"
    fi
    echo "NAC_RT_AFW_INIT_ENV=$nac_afw_init_env"
    env NAC_AFW_INIT="$nac_afw_init_env" LD_PRELOAD="$afw_preload" \
        /usr/bin/ovip/AppFwk/ApplicationFwkCore \
        >/tmp/nac-hmi-framework.log 2>&1 &
    echo $! >/tmp/nac-hmi-framework.pid
    echo NAC_RT_AFW_INIT_PRELOADED
    # stream the framework log (NAC_AFW_INIT markers, "Cannot relay signal")
    # to the serial console so host witnesses can see it
    tail -n +1 -f /tmp/nac-hmi-framework.log 2>/dev/null &
    echo $! >/tmp/nac-hmi-framework-tail.pid
else
    start_native framework /usr/bin/ovip/AppFwk/ApplicationFwkCore
fi
# ---- Early AEC DB / onDatabaseReady evidence (background, non-blocking) ----
# Dump the real framework log early and late, ls -l the candidate DB paths, and
# emit NAC_RT_AEC_DB_CHECK=FOUND|ABSENT. This is the decisive evidence for the
# next boot: "Database initialized successfully!" / onDatabaseReady firing means
# the stock AFW replied to onRegisterApplication natively and no forging is
# needed. Runs in the background so hmi-start.sh still returns immediately.
(
    sleep 8
    nac_aec_dump
    found=
    i=0
    while [ "$i" -lt 120 ]; do
        found=$(/bin/busybox find /tmp /Data /var/persistency /media /mnt/mmc_ovip_rw \
                    -name 'aec.db.sqlite' -o -name 'ApplicationExecutionControl.db.sqlite' \
                    2>/dev/null | /bin/busybox head -n 1)
        [ -n "$found" ] && break
        i=$((i+1))
        sleep 1
    done
    if [ -n "$found" ]; then
        echo "NAC_RT_AEC_DB_CHECK=FOUND path=$found"
        ls -l "$found" 2>&1
    else
        echo "NAC_RT_AEC_DB_CHECK=ABSENT after=${i}s"
    fi
    nac_aec_dump
) &
echo $! >/tmp/nac-aec-check.pid
# ---- end early AEC evidence ----
# AFW ProfileManagement stand-in (user-switch detection), isolated from
# app_services so it can run before the master even when
# NAC_RT_APP_SERVICES=0. The master's ApplicationLifecycle loads the shipped
# libUserSwitchDetection.so, which sends registerMe() to
# com.ovip.afw.ProfileManagement and waits for the stock notifyClient()
# signal. That bus name is normally owned by an AFW extension
# (libProfileManager.so) which is not loaded while the documented debug AEC
# reply service stands in for ApplicationFwkCore. The mock owns the name
# before the master starts, answers the plugin's calls and emits the real
# notifyClient(op=1/2) signal; the master then runs its own
# onUserChangeDetected -> sltHMIMasterInitialized path and registers
# org.ovip.uifwk + /Public/Broker + the HmiAfwk settings objects.
# Default-on: the mock initializes the master without breaking the carousel;
# set NAC_RT_PROFILE_MOCK=0 to disable. The definition now lives above the
# T-BOOT-4 early block; call it here only when the early start did not run.
if [ "$master_early" != "1" ]; then
    case "${NAC_RT_MODE:-hmi}" in
        app|combined) start_profile_mock ;;
    esac
fi
    if [ "${NAC_RT_SEED_HMI_LUC:-0}" = "1" ]; then
        # Data fixture only: the Last User Context file the stock HMI master
        # writes itself in production (writeLastUserContext ->
        # /Data/mnt-wt/ovip-sys-hmi-uifwkmasterprocess/node/
        #  hmi-ovip-luc-application.txt). On a real second boot this file
        # exists; the cold emulator rootfs has no /Data persistence. Values:
        # one "luc@<instance>.service" line.
        nac_hmi_luc_dir=/Data/mnt-wt/ovip-sys-hmi-uifwkmasterprocess
        mkdir -p "$nac_hmi_luc_dir/node" "$nac_hmi_luc_dir/defaultData" 2>/dev/null
        nac_hmi_luc_unit="luc@${NAC_RT_SEED_HMI_LUC_UNIT:-ovip-sys-conn-internet-app}.service"
        printf '%s\n' "$nac_hmi_luc_unit" > "$nac_hmi_luc_dir/node/hmi-ovip-luc-application.txt"
        cp "$nac_hmi_luc_dir/node/hmi-ovip-luc-application.txt" \
            "$nac_hmi_luc_dir/defaultData/hmi-ovip-luc-application.txt" 2>/dev/null
        echo "NAC_HMI_LUC_SEED unit=$nac_hmi_luc_unit"
    fi
    # The interactive shell that starts the tile apps does not inherit this
    # script's environment (console commands run in the rdinit shell), so pass
    # the opt-in LUC-context flag to the tile router through a file.
    if [ "${NAC_RT_TILE_LUC_SET_APP:-0}" = "1" ]; then
        : > /tmp/nac/luc-show-enabled
        echo "NAC_TILE_LUC_SET_APP_ENABLED"
    fi
    # ---- missing factory persistence data fixture (opt-in) ----------------
    # The emulator artifacts do not ship the factory /Data persistency
    # partition (see notes/RE-LUC-CHAIN-2026-11-26.md): there is no
    # resource-table-cfg.itz, so the persistence client library aborts with
    # "Not RCT available for application <name>" and every CKey read/write
    # fails. PCL only requires that the per-application RCT *file exists* and
    # is a valid SQLite DB; lldb then creates its own RCT/LocalDB tables and
    # resources absent from the RCT are created locally with the default path
    # ("create resource not in PRCT"). This fixture supplies exactly that
    # empty SQLite database for the known emulator units - it is data that a
    # real car has on its factory partition, never shipped binary bytes.
    if [ "${NAC_RT_SEED_RCT:-0}" = "1" ]; then
        nac_rct_units=${NAC_RT_SEED_RCT_UNITS:-"ovip-sys-hmi-uifwkmasterprocess node-state-manager node-startup-controller ovip-sys-conn-internet-app ovip-sys-hmi-settings ovip-sys-radio-app"}
        # NAC_RT_SEED_RCT_NAV=1 adds the nav stack units (B3/T-NAV-1):
        # genkit.service owns the org.genivi.navigationcore.* D-Bus names the
        # shipped NavigationApp aborts without; its persistence init needs
        # its declared ERG_* resources in the RCT (error -32 otherwise),
        # so it gets rct-nav-genkit.itz (tools/make_rct_fixture.py --preset
        # genkit, resource IDs recovered from the shipped GenKit strings).
        if [ "${NAC_RT_SEED_RCT_NAV:-0}" = "1" ]; then
            case " $nac_rct_units " in
                *" genkit "*) ;; *) nac_rct_units="$nac_rct_units genkit" ;;
            esac
            case " $nac_rct_units " in
                *" navkit "*) ;; *) nac_rct_units="$nac_rct_units navkit" ;;
            esac
            case " $nac_rct_units " in
                *" navapp "*) ;; *) nac_rct_units="$nac_rct_units navapp" ;;
            esac
        fi
        # NAC_RT_SEED_RCT_FACTORY=1 gives the apps an RCT that declares the
        # shipped factory telecoding resources (tools/pcl_fixture_spec.py) so
        # libNacPclSeed.so can write their values through the real PCL API.
        if [ "${NAC_RT_SEED_RCT_FACTORY:-0}" = "1" ]; then
            for nac_u in ovip-sys-media-app ovip-sys-veh-climate; do
                case " $nac_rct_units " in
                    *" $nac_u "*) ;; *) nac_rct_units="$nac_rct_units $nac_u" ;;
                esac
            done
        fi
        # ICE-mode (opt-in NAC_RT_PCL_ICE=1): the Drive unit needs the two
        # declared energy telecoding rows (tools/ice_pcl_fixture.py) before
        # libNacPclSeed may write operator-supplied values.
        if [ "${NAC_RT_PCL_ICE:-0}" = "1" ]; then
            for nac_u in ovip-sys-veh-drive-app; do
                case " $nac_rct_units " in
                    *" $nac_u "*) ;; *) nac_rct_units="$nac_rct_units $nac_u" ;;
                esac
            done
        fi
        # OBC-mode (opt-in NAC_RT_PCL_OBC=1, W89): the Drive unit needs the
        # declared OBC telecoding rows (tools/pcl_fixture_spec.py
        # DRIVE_OBC_KEYS) so CDriveDiagnosisServer::getValue(33..37) reads
        # real PCL data and libNacPclSeed may write the shipped factory
        # payloads (pcl-drive.txt).
        if [ "${NAC_RT_PCL_OBC:-0}" = "1" ]; then
            for nac_u in ovip-sys-veh-drive-app; do
                case " $nac_rct_units " in
                    *" $nac_u "*) ;; *) nac_rct_units="$nac_rct_units $nac_u" ;;
                esac
            done
        fi
        for nac_u in $nac_rct_units; do
            # The master also needs the resources it owns (Last-App-Id key and
            # the HMI LUC file); genkit/navkit get their own declared
            # resources (see above); the other units only need a valid RCT file
            # so the client library's existence gate passes.
            nac_rct_tag=
            case "$nac_u" in
                ovip-sys-hmi-uifwkmasterprocess)
                    nac_rct=/tmp/nac/assets/rct-localdb.itz ;;
                genkit)
                    nac_rct=/tmp/nac/assets/rct-nav-genkit.itz ;;
                navkit)
                    nac_rct=/tmp/nac/assets/rct-nav-navkit.itz ;;
                ovip-sys-conn-internet-app) nac_rct_tag=internet ;;
                ovip-sys-hmi-settings)     nac_rct_tag=settings ;;
                ovip-sys-media-app)         nac_rct_tag=media ;;
                ovip-sys-veh-climate)       nac_rct_tag=climate ;;
                ovip-sys-veh-drive-app)
                    # ICE-mode telecoding fixture (opt-in NAC_RT_PCL_ICE=1):
                    # declare the hybrid-presence / energy keys the shipped
                    # Drive selector reads (tools/ice_pcl_fixture.py). A
                    # declaration alone changes no value; payloads, if the
                    # operator supplies bytes, are written later through the
                    # real PCL seeder (services.d/17-pcl-fixture.sh).
                    if [ "${NAC_RT_PCL_ICE:-0}" = "1" ] && \
                            [ -f /tmp/nac/assets/rct-factory-drive-ice.itz ]; then
                        nac_rct=/tmp/nac/assets/rct-factory-drive-ice.itz
                        echo "NAC_PCL_ICE_RCT unit=$nac_u src=$nac_rct (declared: HY_PRESENT + TYPE_ENERGIE, no payload)"
                    elif [ "${NAC_RT_PCL_OBC:-0}" = "1" ] && \
                            [ -f /tmp/nac/assets/rct-factory-drive.itz ]; then
                        # OBC-mode (opt-in NAC_RT_PCL_OBC=1, W89): declare the
                        # OBC telecoding keys (params 33-37) the shipped
                        # CObcLogic presence chain reads through
                        # CDriveDiagnosisServer::getValue; payloads come from
                        # pcl-drive.txt via the real PCL seeder.
                        nac_rct=/tmp/nac/assets/rct-factory-drive.itz
                        echo "NAC_PCL_OBC_RCT unit=$nac_u src=$nac_rct (declared: OBC params 33-37)"
                    else
                        nac_rct=/tmp/nac/assets/rct-empty.itz
                    fi ;;
                *)
                    nac_rct=/tmp/nac/assets/rct-empty.itz ;;
            esac
            if [ -n "$nac_rct_tag" ]; then
                nac_rct=/tmp/nac/assets/rct-factory-$nac_rct_tag.itz
                # B9 (G7): the Settings profile name is read through width-0 PCL
                # keys, i.e. the RCT declaration IS the read length, so the
                # profile-name rows must be in the staged RCT. The guest has no
                # python3, so the declared variant is produced on the host
                # (tools/settings_b9_rct_fixture.py) and only used under the
                # opt-in knob. Without it the file is byte-identical to today's.
                if [ "$nac_rct_tag" = "internet" ] && \
                        [ "${NAC_RT_PCL_WIFI_HWCAP:-0}" = "1" ]; then
                    nac_rct=/tmp/nac/assets/rct-factory-internet-wifi-hwcap.itz
                    if [ -f "$nac_rct" ]; then
                        echo "NAC_PCL_WIFI_HWCAP_RCT unit=$nac_u src=$nac_rct (declared: ERG_OVIP_LOADING_SETUP_VARIANTS)"
                    else
                        echo "NAC_PCL_FIXTURE_RCT_DECLARE_FAIL missing=$nac_rct"
                        nac_rct=/tmp/nac/assets/rct-factory-$nac_rct_tag.itz
                    fi
                fi
                if [ "$nac_rct_tag" = "settings" ] && \
                        [ "${NAC_RT_PCL_PROFILE_NAMES:-0}" = "1" ]; then
                    nac_rct=/tmp/nac/assets/rct-factory-settings-b9.itz
                    if [ -f "$nac_rct" ]; then
                        echo "NAC_B9_CONTRACT_RCT unit=$nac_u src=$nac_rct (declared: ERG_OVIP_PROFILE_NAME_1..3)"
                    else
                        echo "NAC_PCL_FIXTURE_RCT_DECLARE_FAIL missing=$nac_rct"
                        nac_rct=/tmp/nac/assets/rct-factory-$nac_rct_tag.itz
                    fi
                fi
                # Climate CFG gates (G4): ST_CLIM_TYPING_CFG / ST_CLIM_AC_MAX_CFG
                # feed from two Wave 4 keys (tools/pcl_fixture_spec.py
                # CLIMATE_WAVE4_KEYS) that are NOT in the Wave 2 registry CSV
                # the factory climate RCT was generated from, so pclKeyWriteData
                # rejects them unless the rows are declared. The declared
                # variant is produced on the host
                # (tools/climate_cfg_rct_fixture.py) and carries the two extra
                # rows on top of the factory climate RCT, same TYPE_CLIM row
                # shape (1-byte, local, no payload). The 01 values keep coming
                # from pcl-climate.txt via the PCL seeder. Without the file the
                # staged RCT is byte-identical to today's.
                if [ "$nac_rct_tag" = "climate" ] && \
                        [ -f /tmp/nac/assets/rct-factory-climate-cfg.itz ]; then
                    nac_rct=/tmp/nac/assets/rct-factory-climate-cfg.itz
                    echo "NAC_CLIMATE_CFG_RCT unit=$nac_u src=$nac_rct (declared: TYPAGE + AC_MAX, no payload)"
                fi
                # No factory fixture for this build: fall back to the empty
                # RCT (valid file, app writes its own resources).
                [ -f "$nac_rct" ] || nac_rct=/tmp/nac/assets/rct-empty.itz
            fi
            for nac_d in /Data/mnt-wt /Data/mnt-rd /Data/mnt-c; do
                for nac_sub in /shared_public /node /defaultData /user/1 ""; do
                    # shared_public is the path libpers_common links for a
                    # shared resource; write it last so every other staging
                    # path of this unit carries the same file.
                    mkdir -p "$nac_d/$nac_u$nac_sub" 2>/dev/null
                    cp "$nac_rct" \
                        "$nac_d/$nac_u$nac_sub/resource-table-cfg.itz" 2>/dev/null
                done
            done
        done
        echo "NAC_RCT_SEED units=$nac_rct_units"
    fi
    # ---- B3 clock availability: opt-in DateTimeDisp PCL fixture -----------
    # The master's CSettingsManager ctor reads ERG_DSN_BTEL_DATE_TIME_DISP_000
    # through the real PCL client before SharedMemoryManager publishes the
    # isDateTimeDisp() flag.  Seed the declared RCT row and the one byte here,
    # before start_master_guarded, so the ctor's CKey::load() sees it.  This is
    # data only (registry default 00 -> fixture 01); no stock file is changed.
    # The script starts the real pers_admin_svc in this lane when
    # NAC_RT_APP_SERVICES did not, because pclInitLibrary() needs it.
    if [ "${NAC_RT_DATETIME_DISP:-0}" = "1" ]; then
        NAC_DATETIMEDISP_START_PAS=1 NAC_DATETIMEDISP_TEMP=1 \
            /bin/sh /tmp/nac/datetimedisp-seed.sh
    fi
    # ---- external-temperature availability fixture (opt-in) ----------------
    # CExtTemperature::SM loads ERG_OVIP_AD4_BTEL_T_EXT_000 in
    # do_STATE_DISPLAY_SETTING at master start. Without it the state machine
    # settles in EXT_TEMP_ABS (SettingsSharedMemory availability 0), and
    # slt_Ch_DAT_LI_EXT_TEMP only leaves states 2/3, so a later sensor 405
    # value cannot make the status-line group visible (TemperatureGroup::
    # getTemperatureAvailability returns availability == 2). This is the only
    # pre-master point where the RCT is present and pers_admin_svc is up.
    # 01 is an EMULATOR FIXTURE (the shipped registry default is 00); the
    # value is written through the real PCL client and logged as fixture.
    if [ "${NAC_RT_EXT_TEMP_AVAIL:-0}" = "1" ] && [ "$master_early" != "1" ]; then
        nac_ext_seed=/tmp/nac/assets/pcl-master-exttemp.txt
        nac_ext_rct=/Data/mnt-wt/ovip-sys-hmi-uifwkmasterprocess/resource-table-cfg.itz
        n=0
        while [ "$n" -lt "${NAC_RT_EXT_TEMP_WAIT:-10}" ] &&
              ! { pidof pers_admin_svc >/dev/null 2>&1 &&
                  dbus_name_present org.genivi.persistence.admin; }; do
            n=$((n + 1))
            sleep 1
        done
        if [ -f "$nac_ext_seed" ] && [ -e /tmp/nac/libNacPclSeed.so ] &&
           [ -f "$nac_ext_rct" ] && pidof pers_admin_svc >/dev/null 2>&1 &&
           dbus_name_present org.genivi.persistence.admin; then
            LD_PRELOAD=/tmp/nac/libNacPclSeed.so \
                NAC_PCL_SEED_APP=ovip-sys-hmi-uifwkmasterprocess \
                NAC_PCL_SEED_FILE="$nac_ext_seed" \
                /bin/busybox sleep 2
            echo "NAC_EXT_TEMP_AVAIL_SEED key=ERG_OVIP_AD4_BTEL_T_EXT_000 value=01 source=emulator-fixture"
        else
            echo "NAC_EXT_TEMP_AVAIL_SEED_SKIP file=$nac_ext_seed rct=$( [ -f "$nac_ext_rct" ] && echo 1 || echo 0 ) persadmin=$( pidof pers_admin_svc >/dev/null 2>&1 && echo 1 || echo 0 ) persbus=$( dbus_name_present org.genivi.persistence.admin && echo 1 || echo 0 ) wait=${n}s"
        fi
    elif [ "${NAC_RT_EXT_TEMP_AVAIL:-0}" = "1" ]; then
        echo "NAC_EXT_TEMP_AVAIL_SEED_SKIP reason=master_early_master (fixture must precede master start)"
    fi
    if [ "$master_early" = "1" ]; then
        echo NAC_RT_MASTER_EARLY_REUSED
    elif [ "${NAC_MASTER_GUARD:-1}" = "1" ]; then
        start_master_guarded
    else
        echo NAC_MASTER_GUARD_OFF
        start_native master /bin/sh /tmp/nac/nac-spy-exec.sh \
            /bin/sh /tmp/nac/nac-fake-unit.sh \
            ovip-sys-hmi-uifwkmasterprocess.service \
            /usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess -platform offscreen
    fi

# ---- NSM lifecycle drive (the master's init gate) -------------------------
# UIFwkMasterProcess registers org.ovip.uifwk and publishes the HmiAfwk
# Settings/Command/LUC objects only from sltHMIMasterInitialized, which runs
# after HMIMaster::onUserChangeDetected (NSM Mode3/LUC). In the car the stock
# NodeStartupController drives NSM through systemd; systemd --user cannot run
# under this kernel (it segfaults, r3), so the same *public NSM API* is driven
# directly (notes/RE-REGDONE §4.1, notes/RE-HMIAFKW §6). No reply is faked and
# no process is replaced: every call goes to the real NodeStateManager, which
# answers with its own error codes (int32 Ok=1). Without this the on-demand
# apps' ClientBroker calls hit a name nobody owns and Settings/Drive abort.
nsm_drive() {
    i=0
    limit=${NAC_RT_NSM_DRIVE_SECS:-120}
    sleep 2
    while [ "$i" -lt "$limit" ]; do
        i=$((i+1))
        if dbus-send --system --print-reply --reply-timeout=1000 \
            --dest=org.freedesktop.DBus /org/freedesktop/DBus \
            org.freedesktop.DBus.NameHasOwner string:org.ovip.uifwk 2>/dev/null \
            | grep -q 'boolean true'; then
            echo "NAC_RT_NSM_DRIVE_MASTER_READY attempts=$i"
            return 0
        fi
        dbus-send --system --type=method_call --dest=org.genivi.NodeStateManager \
            /org/genivi/NodeStateManager/LifecycleControl \
            org.genivi.NodeStateManager.LifecycleControl.SetApplicationMode int32:4 \
            2>/dev/null
        dbus-send --system --type=method_call --dest=org.genivi.NodeStateManager \
            /org/genivi/NodeStateManager/LifecycleControl \
            org.genivi.NodeStateManager.LifecycleControl.SetNodeState int32:3 \
            2>/dev/null
        dbus-send --system --type=method_call --dest=org.genivi.NodeStateManager \
            /org/genivi/NodeStateManager/LifecycleControl \
            org.genivi.NodeStateManager.LifecycleControl.SetNodeState int32:5 \
            2>/dev/null
        dbus-send --system --type=method_call --dest=org.genivi.NodeStateManager \
            /org/genivi/NodeStateManager/Consumer \
            org.genivi.NodeStateManager.Consumer.SetSessionState \
            string:HmiSessionState int32:2 2>/dev/null
        [ "$i" = 1 ] && echo "NAC_RT_NSM_DRIVE attempt=$i"
        sleep 2
    done
    echo "NAC_RT_NSM_DRIVE_TIMEOUT attempts=$i"
}
if [ "${NAC_RT_NSM_DRIVE:-0}" = "1" ]; then
    nsm_drive &
    echo NAC_RT_NSM_DRIVE_STARTED
else
    echo NAC_RT_NSM_DRIVE_SKIPPED
fi
# Stream the native log during interactive observation. Automated witnesses
# set NAC_RT_HMI_TAIL=0: app/master logging can flood the emulated UART and
# starve the extra.cmd input channel (which is how tile launches are lost).
if [ "${NAC_RT_HMI_TAIL:-1}" = "1" ]; then
    tail -n +1 -f /tmp/nac-hmi-master.log &
    echo $! >/tmp/nac-hmi-tail.pid
fi
# T-BOOT-4: wait for both sides before returning to rt-start.sh. The master
# wait does not delay the boot (rt-start waits for the same name next) and
# makes the early start measurable. The sidebar waits are bounded and only
# logged: a missing optional provider must not become a boot failure.
if [ "$master_early" = "1" ]; then
    if wait_for_name org.ovip.uifwk 120; then
        echo NAC_RT_MASTER_EARLY_READY
    else
        echo NAC_RT_MASTER_EARLY_TIMEOUT
    fi
    nac_side_names=0
    wait_for_name com.contiautomotive.carinfo 20 && nac_side_names=$((nac_side_names+1))
    wait_for_name com.ovip.interHMI.Communication.SettingsHMI 20 && nac_side_names=$((nac_side_names+1))
    nac_side_pids=0
    for nac_side in datetime carinfo systemapp settingsapp; do
        if [ -s "/tmp/nac-hmi-$nac_side.pid" ] &&
           kill -0 "$(cat "/tmp/nac-hmi-$nac_side.pid")" 2>/dev/null; then
            nac_side_pids=$((nac_side_pids+1))
        fi
    done
    echo "NAC_RT_SIDEBAR_EARLY names=$nac_side_names pids=$nac_side_pids"
fi
echo NAC_HMI_START_END
