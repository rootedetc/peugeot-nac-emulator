#!/bin/sh
# 18-mms-service.sh - opt-in launcher for the SHIPPED multimedia service.
#
# Offline + runtime proof (notes/re/media-mms-launch-2026-12-10.md,
# evidence/mms-owner-2026-12-10-slot8/summary.json): the shipped
# `mms.service` (ExecStart=/usr/bin/mms, no arguments) is NOT in the
# multi-user boot closure (`in_multi_user_closure=false`), so a normal boot
# never starts it and `com.contiautomotive.Multimedia` is unowned
# (`provider_never_started`). This hook starts exactly the unit's ExecStart
# line so one gated run can observe the real provider instead of a mock.
#
# What is real / what is not:
#   real  /usr/bin/mms            the stock binary, stock config (/etc/mms.conf)
#   not faked  no systemd: the unit's WatchdogSec=40 is not provided, no
#              watchdog replies are sent; no name or reply is forged.
# Playback audio additionally needs PulseAudio (null sink): start it with the
# 30-radio-audio.sh hook (NAC_RT_RADIO_AUDIO=1); this hook only proves bus
# ownership and does not touch audio.
#
# Env:
#   NAC_RT_MMS_SERVICE=1         enable (default 0: inert, byte-identical boot)
#   NAC_RT_MMS_SERVICE_BIN       binary override for OFFLINE TESTS ONLY
#                                (default /usr/bin/mms = the shipped ExecStart)
#   NAC_RT_MMS_SERVICE_OWN_WAIT_SECS   bounded wait for the bus name (20)
#   NAC_RT_MMS_SERVICE_EXIT_WATCH=0    disable the exit watcher
#   NAC_TILE_MEDIA_CAS=1         shared media knob: ALSO preloads the CAS open
#                                 observer (libNacCasSeed.so) into the shipped
#                                 mms launched here, so the daemon's own real
#                                 /var/lib/mms/jukebox.db open reaches the
#                                 serial console as the NAC_CAS_SEED accept
#                                 line (default off; observe-and-forward only,
#                                 never a redirect)
#   NAC_RT_MMS_CAS_SEED_LIB       observer path override for OFFLINE TESTS ONLY
#                                 (default /tmp/nac/libNacCasSeed.so)
#   NAC_RT_MMS_JUKEBOX_REG=1     after owned=1, make one read-only
#                                Manager.ListDevices call against the running
#                                mms and log what devices it reports, then one
#                                read-only Introspectable.Introspect on the
#                                same path/iface whose matching lines are
#                                logged so a lane run records the exact D-Bus
#                                method signatures mms exposes (default
#                                0: no call at all). Read-only by construction:
#                                ListDevices only. Wave 25 Slot 8
#                                (NAC_RT_MMS_DEVICES_ERR) proved ListDevices
#                                takes a single int32: the probe now sends
#                                int32:0. CreateCustomDevice is NOT called by
#                                this probe - it is a read-write call that
#                                forks a plugin child (in-binary handler class
#                                0x800, device type 0x802;
#                                notes/re/media-stockwriter-2026-12-07.md 2.3);
#                                its D-Bus signature is instead captured
#                                read-only from the Introspect reply as
#                                NAC_RT_MMS_CREATE_SIG.
#   NAC_RT_MMS_CREATE_JUKEBOX=1  historical negative probe only. Type 2050
#                                selects ipod-player and empty args have
#                                caused loss of service. Disabled in live
#                                NAC_TILE_MMS_MODE=jukebox mode.
#
# Markers:
#   NAC_RT_MMS_SERVICE_SKIPPED        knob off (the default boot)
#   NAC_RT_MMS_SERVICE_NO_BIN         binary absent/not executable
#   NAC_RT_MMS_SERVICE_ALREADY        already running (pid file liveness)
#   NAC_RT_MMS_SERVICE_START bin=.. pid=..
#   NAC_RT_MMS_SERVICE_CAS preload=1 lib=..        observer armed into mms
#   NAC_RT_MMS_SERVICE_CAS preload=0 reason=knob-off | preload=0 lib=.. missing=1
#   NAC_RT_MMS_SERVICE_NAME owned=0|1 wait=Ns name=com.contiautomotive.Multimedia
#   NAC_RT_MMS_DEVICES_SKIPPED reason=no_owner        reg probe + unowned name
#   NAC_RT_MMS_DEVICES_CALL method=ListDevices rc=0   the read-only probe
#   NAC_RT_MMS_DEVICES_ERR err=..                     first stderr line when
#                                                     the probe fails (rc != 0)
#   NAC_RT_MMS_DEVICES count=N                        structs in the reply
#   NAC_RT_MMS_DEVICES_ENTRY dev=N <string values>    one line per device
#   NAC_RT_MMS_INTROSPECT <line>                      lines from the read-only
#                                                     Introspectable.Introspect
#                                                     reply matching
#                                                     ListDevices /
#                                                     CreateCustomDevice /
#                                                     method name= (max 20)
#   NAC_RT_MMS_CREATE_SIG <line>                     the CreateCustomDevice
#                                                     method block from the
#                                                     same Introspect reply:
#                                                     its method line plus up
#                                                     to 10 following lines,
#                                                     stopping at </method>
#   NAC_RT_MMS_DEVICES_CREATE_SKIPPED reason=...      why the read-only probe
#                                                     does not call
#                                                     CreateCustomDevice
#   NAC_RT_MMS_CREATE_SKIPPED reason=..               the read-write create
#                                                     probe skipped (no owner)
#   NAC_RT_MMS_CREATE_CALL rc=N                       the CreateCustomDevice
#                                                     call's exit status
#   NAC_RT_MMS_CREATE_OUT out=..                      first stdout line of the
#                                                     create call
#   NAC_RT_MMS_CREATE_ERR err=..                      first stderr line of the
#                                                     create call
#   NAC_RT_MMS_DEVICES_AFTER_CREATE count=N|err=..    read-only ListDevices
#                                                     after the create call
#   NAC_RT_MMS_SERVICE_EXIT pid=.. rc=N   process died (with the last log lines)
#   NAC_RT_MMS_SERVICE_WATCH pid=..       exit-watcher subshell pid

[ "${NAC_RT_MMS_SERVICE:-0}" = "1" ] || { echo NAC_RT_MMS_SERVICE_SKIPPED; return 0; }

nac_mms_bin=${NAC_RT_MMS_SERVICE_BIN:-/usr/bin/mms}
[ -x "$nac_mms_bin" ] || { echo "NAC_RT_MMS_SERVICE_NO_BIN bin=$nac_mms_bin"; return 0; }

# Idempotent: another boot/restart already owns it (pidof is the primary check;
# the pid file covers a stale /proc read, never a live liveness claim).
if [ -n "$(pidof mms 2>/dev/null)" ]; then
    echo "NAC_RT_MMS_SERVICE_ALREADY pid=$(pidof mms 2>/dev/null | awk '{print $1}')"
    return 0
fi

# /var is a fresh tmpfs in the diagnostic lane; the shipped
# /etc/tmpfiles.d/mms.conf creates /var/lib/mms (0770 media:media) at boot.
mkdir -p /var/lib/mms 2>/dev/null

nac_mms_log=/tmp/nac-mms.log
nac_mms_rc=/tmp/nac-mms.rc
: > "$nac_mms_log" 2>/dev/null
rm -f "$nac_mms_rc" 2>/dev/null

# Both bus variables point at the one lane bus (hmi-start.sh convention), so a
# Qt client asking for the session bus lands on the same socket.
nac_mms_bus=${nac_bus_addr:-${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}}

# Opt-in CAS open observer for the SHIPPED mms daemon (NAC_TILE_MEDIA_CAS=1,
# the same knob that arms the observer in the MediaApp tile).  Diagnosis
# (notes/re/media-mms-cas-open-2026-12-17.md): MediaApp's in-process reader
# open (MMSCasController::openDb) has no caller in this image, so the process
# that really opens /var/lib/mms/jukebox.db is the shipped mms daemon itself
# (four BL call sites to MMS_DB_open_database@plt: 0xe990, 0x3782c, 0x3bf68,
# 0x40d08) when it registers and serves the jukebox device.  Preloading the
# observe-and-forward observer here makes that real open visible on the serial
# console as the accept line
#   NAC_CAS_SEED open_done n=<n> path=/var/lib/mms/jukebox.db rc=0 ...
#       effective=/var/lib/mms/jukebox.db redirect=0
# The observer never redirects (NAC_RT_CAS_SEED_DB stays unset in this lane)
# and never defines a row function.  Default off: with the knob unset the
# launch below is byte-identical to every earlier run (LD_PRELOAD empty).
nac_mms_cas_lib=${NAC_RT_MMS_CAS_SEED_LIB:-/tmp/nac/libNacCasSeed.so}
nac_mms_cas_preload=
if [ "${NAC_TILE_MEDIA_CAS:-0}" = "1" ]; then
    if [ -f "$nac_mms_cas_lib" ]; then
        nac_mms_cas_preload=$nac_mms_cas_lib
        echo "NAC_RT_MMS_SERVICE_CAS preload=1 lib=$nac_mms_cas_lib"
    else
        echo "NAC_RT_MMS_SERVICE_CAS preload=0 lib=$nac_mms_cas_lib missing=1"
    fi
else
    echo "NAC_RT_MMS_SERVICE_CAS preload=0 reason=knob-off"
fi

# One wrapper subshell stays alive exactly as long as mms does: it prints the
# START/PID markers, waits for the bounded ownership verdict, then reports the
# REAL exit status via `wait` (no polling, no inferred liveness). The hook
# returns promptly; the wrapper is backgrounded from here.
(
    DBUS_SYSTEM_BUS_ADDRESS="$nac_mms_bus" \
        DBUS_SESSION_BUS_ADDRESS="$nac_mms_bus" \
        LD_PRELOAD="$nac_mms_cas_preload" \
        "$nac_mms_bin" >>"$nac_mms_log" 2>&1 &
    nac_mms_pid=$!
    echo "$nac_mms_pid" >/tmp/nac-mms.pid
    echo "NAC_RT_MMS_SERVICE_START bin=$nac_mms_bin pid=$nac_mms_pid"
    # Bounded ownership wait: the whole point of the run is whether the
    # started mms OWNS com.contiautomotive.Multimedia. Read-only NameHasOwner
    # probes only; nothing is answered or faked.
    n=0
    limit=${NAC_RT_MMS_SERVICE_OWN_WAIT_SECS:-20}
    while [ "$n" -lt "$limit" ]; do
        if dbus-send --system --print-reply --reply-timeout=1000 \
                --dest=org.freedesktop.DBus /org/freedesktop/DBus \
                org.freedesktop.DBus.NameHasOwner \
                string:com.contiautomotive.Multimedia 2>/dev/null \
                | grep -q 'boolean true'; then
            break
        fi
        n=$((n + 1)); sleep 1
    done
    echo "NAC_RT_MMS_SERVICE_NAME owned=$(dbus-send --system --print-reply \
        --reply-timeout=1000 --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner string:com.contiautomotive.Multimedia \
        2>/dev/null | grep -q 'boolean true' && echo 1 || echo 0) wait=${n}s"
    # Opt-in read-only device probe (NAC_RT_MMS_JUKEBOX_REG=1, default 0):
    # one Manager.ListDevices call, same path/iface the shipped Media app
    # uses. Wave 16 Slot 8 proved the call pattern reaches the running mms
    # but returned empty - this marker set turns "what does mms report" into
    # logged evidence without any write against the stock binary.
    if [ "${NAC_RT_MMS_JUKEBOX_REG:-0}" = "1" ]; then
        nac_mms_owned=$(dbus-send --system --print-reply --reply-timeout=1000 \
            --dest=org.freedesktop.DBus /org/freedesktop/DBus \
            org.freedesktop.DBus.NameHasOwner \
            string:com.contiautomotive.Multimedia 2>/dev/null \
            | grep -q 'boolean true' && echo 1 || echo 0)
        if [ "$nac_mms_owned" != "1" ]; then
            echo "NAC_RT_MMS_DEVICES_SKIPPED reason=no_owner"
        else
            # stderr goes to its own file: Wave 23 Slot 8 saw rc=1 with the
            # reason swallowed by 2>&1 into a reply that was then discarded.
            nac_mms_err=/tmp/nac-mms-devices.err
            nac_mms_devices=$(dbus-send --system --print-reply \
                --reply-timeout=2000 \
                --dest=com.contiautomotive.Multimedia \
                /com/contiautomotive/Multimedia \
                com.contiautomotive.Multimedia.Manager.ListDevices \
                int32:0 \
                2>"$nac_mms_err")
            rc=$?
            echo "NAC_RT_MMS_DEVICES_CALL method=ListDevices rc=$rc"
            if [ "$rc" = "0" ]; then
                # Reply signature a(ssssiu); one "struct {" per device.
                nac_mms_count=$(printf '%s\n' "$nac_mms_devices" \
                    | grep -c 'struct {')
                echo "NAC_RT_MMS_DEVICES count=$nac_mms_count"
                printf '%s\n' "$nac_mms_devices" | awk '
                    /struct \{/ { n++; buf=""; ind=1; next }
                    ind && /string / {
                        line=$0; sub(/.*string /, "", line)
                        gsub(/"/, "", line)
                        buf = buf (buf == "" ? "" : " ") line
                    }
                    ind && /\}/ {
                        print "NAC_RT_MMS_DEVICES_ENTRY dev=" n " " buf
                        ind=0
                    }'
            else
                # First stderr line only: dbus-send errors ("Failed to open
                # connection", unknown-method, ...) can span several lines.
                echo "NAC_RT_MMS_DEVICES_ERR err=$(head -n 1 "$nac_mms_err" 2>/dev/null)"
            fi
            # Bounded read-only introspection of the same path/iface the
            # shipped Media app uses: logs the method signatures mms actually
            # exposes. The Introspect lines keep the existing 20-line cap;
            # CreateCustomDevice additionally gets its method block (the
            # method line plus up to 10 following lines, stopping at
            # </method>) as NAC_RT_MMS_CREATE_SIG so a lane run captures its
            # full signature even when filler methods eat the generic cap.
            nac_mms_intro=$(dbus-send --system --print-reply \
                --reply-timeout=2000 \
                --dest=com.contiautomotive.Multimedia \
                /com/contiautomotive/Multimedia \
                org.freedesktop.DBus.Introspectable.Introspect 2>&1)
            printf '%s\n' "$nac_mms_intro" | awk '
                /CreateCustomDevice/ {
                    m++; if (m <= 11) print "NAC_RT_MMS_CREATE_SIG " $0
                    n++; if (n <= 20) print "NAC_RT_MMS_INTROSPECT " $0
                    grab=10
                    next
                }
                grab > 0 {
                    m++; if (m <= 11) print "NAC_RT_MMS_CREATE_SIG " $0
                    grab--
                    if ($0 ~ /<\/method>/) grab=0
                    next
                }
                /ListDevices|method name=/ {
                    n++; if (n <= 20) print "NAC_RT_MMS_INTROSPECT " $0
                }'
            rm -f "$nac_mms_err" 2>/dev/null
            # This probe stays read-only by construction; the read-write
            # create call is gated behind NAC_RT_MMS_CREATE_JUKEBOX below.
            echo "NAC_RT_MMS_DEVICES_CREATE_SKIPPED reason=read_only_probe"
        fi
    fi
    # Keep the historical (iss) probe out of real player registration.
    if [ "${NAC_RT_MMS_CREATE_JUKEBOX:-0}" = "1" ] && \
       [ "${NAC_TILE_MMS_MODE:-off}" != jukebox ]; then
        nac_mms_owned=$(dbus-send --system --print-reply --reply-timeout=1000 \
            --dest=org.freedesktop.DBus /org/freedesktop/DBus \
            org.freedesktop.DBus.NameHasOwner \
            string:com.contiautomotive.Multimedia 2>/dev/null \
            | grep -q 'boolean true' && echo 1 || echo 0)
        if [ "$nac_mms_owned" != "1" ]; then
            echo "NAC_RT_MMS_CREATE_SKIPPED reason=no_owner"
        else
            nac_mms_c_out=/tmp/nac-mms-create.out
            nac_mms_c_err=/tmp/nac-mms-create.err
            dbus-send --system --print-reply --reply-timeout=10000 \
                --dest=com.contiautomotive.Multimedia \
                /com/contiautomotive/Multimedia \
                com.contiautomotive.Multimedia.Manager.CreateCustomDevice \
                int32:2050 string:jukebox string:"" \
                >"$nac_mms_c_out" 2>"$nac_mms_c_err"
            rc=$?
            echo "NAC_RT_MMS_CREATE_CALL rc=$rc"
            # First line only: dbus-send replies/errors can span several
            # lines (same first-line discipline as the ListDevices probe).
            echo "NAC_RT_MMS_CREATE_OUT out=$(head -n 1 "$nac_mms_c_out" 2>/dev/null)"
            echo "NAC_RT_MMS_CREATE_ERR err=$(head -n 1 "$nac_mms_c_err" 2>/dev/null)"
            rm -f "$nac_mms_c_out" "$nac_mms_c_err" 2>/dev/null
            # Read-only follow-up: did the fork register a device?
            nac_mms_err=/tmp/nac-mms-create-devices.err
            nac_mms_devices=$(dbus-send --system --print-reply \
                --reply-timeout=2000 \
                --dest=com.contiautomotive.Multimedia \
                /com/contiautomotive/Multimedia \
                com.contiautomotive.Multimedia.Manager.ListDevices \
                int32:0 \
                2>"$nac_mms_err")
            rc=$?
            if [ "$rc" = "0" ]; then
                nac_mms_count=$(printf '%s\n' "$nac_mms_devices" \
                    | grep -c 'struct {')
                echo "NAC_RT_MMS_DEVICES_AFTER_CREATE count=$nac_mms_count"
            else
                echo "NAC_RT_MMS_DEVICES_AFTER_CREATE err=$(head -n 1 "$nac_mms_err" 2>/dev/null)"
            fi
            rm -f "$nac_mms_err" 2>/dev/null
        fi
    fi
    if [ "${NAC_RT_MMS_SERVICE_EXIT_WATCH:-1}" != "1" ]; then
        exit 0
    fi
    wait "$nac_mms_pid"
    rc=$?
    echo "$rc" > "$nac_mms_rc"
    echo "NAC_RT_MMS_SERVICE_EXIT pid=$nac_mms_pid rc=$rc"
    tail -n 8 "$nac_mms_log" 2>/dev/null
) &
echo "NAC_RT_MMS_SERVICE_WATCH pid=$!"
return 0
