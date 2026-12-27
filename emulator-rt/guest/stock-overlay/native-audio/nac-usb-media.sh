#!/bin/sh
# nac-usb-media.sh — RAM-only starter/observer for the shipped USB MSC path.
#
# Stock chain (Wave 4 44.07.33.32):
#   /dev/sda -> 50-mount-usb.rules TAG mounted, mount /media/<ID_FS_UUID>
#   mms-device-monitor (libudev, tag "mounted") spawns /usr/bin/msc-player
#     argv: -d <dev> -m <mount> -s <uuid> -f vfat
#   msc-player registers ListDevices type 0x402 MSC
#   Media CAudioSourceAdapter::sendAvailability -> Audio HMI_SRC_USB_1
#   AudioApi.audioSources.usb1.enabled -> AUDIO_0009 USB button
#
# The native overlay currently remaps the same stick to jukebox uuid
# "jukebox" type 0x201 INTERNAL. That path indexes tracks and never sets
# usb1.enabled. This helper starts the shipped monitor binary (the stock
# unit is masked) and waits for an MSC ListDevices row. It draws no UI and
# edits no shipped bytes.
set -u

proc_root=${NAC_USB_MEDIA_PROC_ROOT:-/proc}
media_root=${NAC_USB_MEDIA_MEDIA_ROOT:-/media}
var_lib=${NAC_USB_MEDIA_VAR_LIB:-/var/lib}
tmp_dir=${NAC_USB_MEDIA_TMP:-/tmp}
run_dir=${NAC_USB_MEDIA_RUN:-/run}
bin_dir=${NAC_USB_MEDIA_BIN:-/usr/bin}
pidof_bin=${NAC_USB_MEDIA_PIDOF:-pidof}
mounts_file=${NAC_USB_MEDIA_MOUNTS:-$proc_root/mounts}
observe_bin=${NAC_USB_MEDIA_OBSERVE_BIN:-/run/nac-full/nac-usb-media-observe}

export DBUS_SYSTEM_BUS_ADDRESS=${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}
export DBUS_SESSION_BUS_ADDRESS=${DBUS_SESSION_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}
export PULSE_RUNTIME_PATH=${PULSE_RUNTIME_PATH:-/var/run/pulse}

mms_owned() {
    "$bin_dir/dbus-send" --system --print-reply --reply-timeout=1000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner \
        string:com.contiautomotive.Multimedia 2>/dev/null | grep -q 'boolean true'
}

monitor_pid() {
    "$pidof_bin" mms-device-monitor 2>/dev/null | awk '{print $1}'
}

msc_pid() {
    "$pidof_bin" msc-player 2>/dev/null | awk '{print $1}'
}

stock_usb_mount() {
    # Stock udev mounts /media/<ID_FS_UUID>. Reject nested aliases such as
    # /media/datastore_rw/jukebox. Use index/substr so macOS and busybox awk
    # both accept the matcher (a [^/] class is not portable).
    awk '$3 == "vfat" && index($2, "/media/") == 1 &&
         index(substr($2, 8), "/") == 0 &&
         $2 != "/media/jukebox" && $2 != "/media/nac-jukebox" {
             print $1, $2
             exit
         }' "$mounts_file" 2>/dev/null
}

list_devices() {
    "$bin_dir/dbus-send" --system --print-reply --reply-timeout=2000 \
        --dest=com.contiautomotive.Multimedia /com/contiautomotive/Multimedia \
        com.contiautomotive.Multimedia.Manager.ListDevices int32:0 2>&1
}

reply_has_msc() {
    # Live jukebox replies carry int32 513 (0x201 INTERNAL). MSC is 1026
    # (0x402). Accept either the decimal or a uuid that is not "jukebox"
    # together with type 1026.
    awk '
        /struct \{/ { inside=1; uuid=""; type="" }
        inside && $1=="string" {
            gsub(/"/, "", $2)
            if (uuid=="") uuid=$2
            else if (seen_uuid==0) { uuid=$2; seen_uuid=1 }
        }
        inside && $1=="int32" { type=$2 }
        /\}/ {
            if (inside && type=="1026") found=1
            inside=0; seen_uuid=0
        }
        END { exit !found }
    '
}

msc_list_uuid() {
    # Live ListDevices UUID is MSC_<FS_UUID with '-' -> '_'>, e.g.
    # MSC_4E41_434A, not the udev mount name 4E41-434A.
    awk '
        /struct \{/ { inside=1; n=0; type=""; uuid="" }
        inside && $1=="string" {
            n++
            gsub(/"/, "", $2)
            if (n==2) uuid=$2
        }
        inside && $1=="int32" && type=="" { type=$2 }
        /\}/ {
            if (inside && type=="1026" && uuid != "") { print uuid; exit }
            inside=0
        }
    '
}

msc_uuid_from_mount() {
    # Fallback when ListDevices text is unavailable: media-player builds
    # unique IDs as "<type>_<serial>" with '-' rewritten to '_'.
    printf 'MSC_%s\n' "$(printf '%s' "$1" | tr '-' '_')"
}

find_msc_db() {
    # Persistent MMS DBs live at $mms_rw_dir/<uuid>.db (/var/lib/mms).
    # msc-player also keeps a working copy at /tmp/mms/<uuid>/<uuid>.db.
    # The udev mount UUID is not the MMS device UUID.
    msc_uuid=$1
    mount_uuid=$2
    if [ -n "$msc_uuid" ] && [ -s "$var_lib/mms/${msc_uuid}.db" ]; then
        printf '%s\n' "$var_lib/mms/${msc_uuid}.db"
        return 0
    fi
    if [ -n "$msc_uuid" ] && [ -s "$tmp_dir/mms/${msc_uuid}/${msc_uuid}.db" ]; then
        printf '%s\n' "$tmp_dir/mms/${msc_uuid}/${msc_uuid}.db"
        return 0
    fi
    if [ -n "$mount_uuid" ] && [ -s "$var_lib/mms/${mount_uuid}.db" ]; then
        printf '%s\n' "$var_lib/mms/${mount_uuid}.db"
        return 0
    fi
    return 1
}

start_monitor() {
    existing=$(monitor_pid)
    if [ -n "$existing" ]; then
        echo "NAC_USB_MEDIA_MONITOR state=already-running pid=$existing"
        return 0
    fi
    if [ ! -x "$bin_dir/mms-device-monitor" ]; then
        echo "NAC_USB_MEDIA_MONITOR state=missing bin=$bin_dir/mms-device-monitor"
        return 1
    fi
    mkdir -p "$tmp_dir/mms" "$tmp_dir/oip-media" "$var_lib/mms" \
             "$tmp_dir/nac" /dev/ffs-conti 2>/dev/null || true
    log="$tmp_dir/nac-usb-media-monitor.log"
    : > "$log"
    "$bin_dir/mms-device-monitor" >"$log" 2>&1 &
    pid=$!
    echo "$pid" > "$tmp_dir/nac-usb-media-monitor.pid"
    sleep 1
    if kill -0 "$pid" 2>/dev/null; then
        echo "NAC_USB_MEDIA_MONITOR state=started pid=$pid bin=$bin_dir/mms-device-monitor"
        return 0
    fi
    echo "NAC_USB_MEDIA_MONITOR state=exited pid=$pid"
    head -n 8 "$log" 2>/dev/null | sed 's/^/NAC_USB_MEDIA_MONITOR_LOG /'
    return 1
}

case "${1:-}" in
monitor)
    start_monitor
    ;;
arm)
    mkdir -p "$tmp_dir/nac" "$run_dir/nac-full" 2>/dev/null || true
    mms_wait=${NAC_USB_MEDIA_MMS_WAIT:-120}
    mount_wait=${NAC_USB_MEDIA_MOUNT_WAIT:-60}
    msc_wait=${NAC_USB_MEDIA_MSC_WAIT:-60}
    case $mms_wait in ''|*[!0-9]*) mms_wait=120 ;; esac
    case $mount_wait in ''|*[!0-9]*) mount_wait=60 ;; esac
    case $msc_wait in ''|*[!0-9]*) msc_wait=60 ;; esac

    i=0
    while [ "$i" -lt "$mms_wait" ]; do
        mms_owned && break
        i=$((i + 1))
        sleep 1
    done
    owned=0
    mms_owned && owned=1
    echo "NAC_USB_MEDIA_MMS owned=$owned waited=${i}s pid=$($pidof_bin mms 2>/dev/null | awk '{print $1}')"
    if [ "$owned" != 1 ]; then
        echo "NAC_USB_MEDIA_READY usb1=0 reason=no_mms_owner"
        exit 1
    fi

    mount_line=
    i=0
    while [ "$i" -lt "$mount_wait" ]; do
        mount_line=$(stock_usb_mount)
        [ -n "$mount_line" ] && break
        i=$((i + 1))
        sleep 1
    done
    if [ -z "$mount_line" ]; then
        echo "NAC_USB_MEDIA_MOUNT state=absent waited=${i}s"
        echo "NAC_USB_MEDIA_READY usb1=0 reason=no-stock-usb-mount"
        exit 1
    fi
    mount_dev=${mount_line%% *}
    mount_dir=${mount_line#* }
    uuid=${mount_dir##*/}
    echo "NAC_USB_MEDIA_MOUNT state=stock-udev device=$mount_dev mount=$mount_dir uuid=$uuid fs=vfat waited=${i}s"

    start_monitor || {
        echo "NAC_USB_MEDIA_READY usb1=0 reason=monitor-start-failed"
        exit 1
    }

    i=0
    msc=
    while [ "$i" -lt "$msc_wait" ]; do
        msc=$(msc_pid)
        [ -n "$msc" ] && break
        i=$((i + 1))
        sleep 1
    done
    if [ -n "$msc" ]; then
        echo "NAC_USB_MEDIA_MSC pid=$msc waited=${i}s alias=msc-player bin=$bin_dir/media-player"
    else
        echo "NAC_USB_MEDIA_MSC pid=none waited=${i}s"
    fi

    reply_file="$tmp_dir/nac-usb-media-listdevices.txt"
    attempt=0
    list_attempts=${NAC_USB_MEDIA_LIST_ATTEMPTS:-30}
    case $list_attempts in ''|*[!0-9]*) list_attempts=30 ;; esac
    [ "$list_attempts" -ge 1 ] || list_attempts=1
    rc=1
    reply=
    while [ "$attempt" -lt "$list_attempts" ]; do
        attempt=$((attempt + 1))
        rc=0
        reply=$(list_devices) || rc=$?
        printf '%s\n' "$reply" > "$reply_file"
        if [ "$attempt" -le 3 ]; then
            echo "NAC_USB_MEDIA_PROBE attempt=$attempt rc=$rc reply=$(printf '%s' "$reply" | head -n 2 | tr '\n' ';')"
        fi
        if [ "$rc" = 0 ] && printf '%s\n' "$reply" | reply_has_msc; then
            msc_uuid=$(printf '%s\n' "$reply" | msc_list_uuid)
            [ -n "$msc_uuid" ] || msc_uuid=$(msc_uuid_from_mount "$uuid")
            echo "NAC_USB_MEDIA_LISTED uuid=$msc_uuid mount_uuid=$uuid type=MSC type_id=1026 attempt=$attempt"
            printf '%s\n' "$reply" | sed 's/^/NAC_USB_MEDIA_REPLY /'
            if [ -x "$observe_bin" ]; then
                "$observe_bin" classify "$mounts_file" "$reply_file" || true
            fi
            db_wait=${NAC_USB_MEDIA_DB_WAIT:-8}
            case $db_wait in ''|*[!0-9]*) db_wait=8 ;; esac
            db=
            db_i=0
            while [ "$db_i" -le "$db_wait" ]; do
                db=$(find_msc_db "$msc_uuid" "$uuid") && break
                db_i=$((db_i + 1))
                [ "$db_i" -le "$db_wait" ] && sleep 1
            done
            if [ -n "$db" ] && [ -s "$db" ]; then
                echo "NAC_USB_MEDIA_DB path=$db bytes=$(wc -c <"$db" | tr -d ' ') uuid=$msc_uuid waited=${db_i}s"
            else
                echo "NAC_USB_MEDIA_DB path=$var_lib/mms/${msc_uuid}.db state=absent uuid=$msc_uuid mount_uuid=$uuid tried=$var_lib/mms/${msc_uuid}.db,$tmp_dir/mms/${msc_uuid}/${msc_uuid}.db,$var_lib/mms/${uuid}.db waited=${db_i}s"
            fi
            : > "$run_dir/nac-full/usb-media-armed"
            echo "NAC_USB_MEDIA_READY usb1=1 reason=msc-listed uuid=$msc_uuid mount=$mount_dir"
            exit 0
        fi
        sleep 1
    done
    echo "NAC_USB_MEDIA_UNCONFIRMED attempt=$attempt rc=$rc"
    printf '%s\n' "$reply" | sed 's/^/NAC_USB_MEDIA_REPLY /'
    if [ -x "$observe_bin" ]; then
        "$observe_bin" classify "$mounts_file" "$reply_file" || true
    fi
    echo "NAC_USB_MEDIA_READY usb1=0 reason=no-msc-device uuid=$uuid"
    exit 1
    ;;
observe)
    reply_file=${2:-$tmp_dir/nac-usb-media-listdevices.txt}
    if [ -x "$observe_bin" ]; then
        "$observe_bin" classify "$mounts_file" "$reply_file"
        exit $?
    fi
    echo "NAC_USB_MEDIA_OBSERVE state=no-helper bin=$observe_bin"
    exit 1
    ;;
*)
    echo "usage: nac-usb-media.sh monitor|arm|observe" >&2
    exit 2
    ;;
esac
