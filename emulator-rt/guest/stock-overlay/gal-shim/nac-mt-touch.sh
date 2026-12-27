#!/bin/sh
# nac-mt-touch.sh --- W64/W66 multitouch touchscreen for the stock Wayland lane.
#
# Runs as the MAIN process of the dedicated nac-mt-touch.service (staged by
# run-native-qemu.sh --stock-os when NAC_STOCK_MT_TOUCH=1;
# Type=simple, Before=wayland.service, pulled in by the
# zz-nac-0mt-touch.conf drop-in's Wants=/After=; the unit's ExecStartPre
# creates the /run/nac-input/mt-touch-active marker before this script runs).
# It closes the last input gap
# proven in notes/re/w64-winston-input-caps-2026-12-13.md:
#
#   * Winston never creates a wl_pointer for an absolute-position device:
#     capability POINTER is set only for EV_REL, and everything with EV_ABS
#     goes through mtdev as TOUCH (FUN_000123a4 @ winston+0x123a4).
#   * QEMU's `usb-tablet` therefore lands in Winston's multitouch branch
#     (FUN_00011e38 @ winston+0x11e38), which consumes only ABS_MT_SLOT /
#     ABS_MT_POSITION_X / ABS_MT_POSITION_Y / ABS_MT_TRACKING_ID. The tablet
#     has no ABS_MT_* axis, so no slot ever changes and no wl_touch event is
#     ever emitted - the observed delta_px = 0.
#   * A real multitouch USB HID device is not an option on this kernel:
#     CONFIG_HID_MULTITOUCH is not set (kernel.config:2349). CONFIG_INPUT_UINPUT
#     is =m (kernel.config:1455) and kernel/drivers/input/misc/uinput.ko ships
#     in the rootfs, and the LVDS panel on real hardware is a protocol-B
#     touchscreen (lvds_ts.ko: input_mt_init_slots / input_mt_report_slot_state
#     / input_mt_sync_frame).
#
# So this script gives the emulated pointer the shape the panel has on real
# hardware: load the shipped uinput.ko, create a protocol-B MT touchscreen
# (/run/nac-full/nac-mt-touch-bridge), let udev name it
# /dev/input/nac-touch0, and let nac-input-seat.sh bind seat 1 to that node.
# Events still travel the real kernel input layer (HID -> evdev -> uinput ->
# evdev -> winston -> wl_touch -> Qt5); nothing is injected host-side and no
# shipped byte is replaced.
#
# W66 corrections (Wave 65 gated runs showed uinput=modprobe-failed err=127
# and udevadm=absent inside wayland.service's ExecStartPre, leaving the
# tablet fallback bound and delta_px at 0):
#
#   1. `command -v` cannot be trusted in the shipped BusyBox v1.21.1 ash:
#      it does not resolve external commands via PATH (verified against the
#      shipped bytes: /sbin/modprobe -> /bin/kmod and /usr/bin/udevadm exist
#      and are executable in the SD rootfs, yet `command -v` reported both
#      absent; report.sh's `command -v dbus-send` likewise comes up empty
#      while a bare `systemctl` runs fine). The `&&` short-circuit meant the
#      loader was never even attempted. Every helper here is therefore
#      addressed by absolute path + `[ -x ... ]`, and each module-load
#      attempt logs the exact loader used and its first stderr line.
#   2. Module loading must not run inside wayland.service: the shipped
#      restrict.conf drop-in bounds its capabilities to CAP_SYS_RAWIO only,
#      so finit_module(2) would fail with EPERM (no CAP_SYS_MODULE) even for
#      root ExecStartPre children. The dedicated unit runs as root with the
#      default capability set, and as a long-running main process it also
#      removes the ExecStartPre background-child / inherited-fd lifecycle
#      hazard: this script stays foreground (`wait`) for the unit's whole
#      life and the bridge's stdio goes to a tmpfs log.
#
# W67 corrections (Wave 66 gated runs):
#
#   3. Type=simple, not Type=notify: the shipped systemd v204 readiness
#      helper has no --pid option and exits before systemd can inspect the
#      sender PID's cgroup ("Cannot find unit for notify message of PID
#      ..."), so no readiness notification is sent from this script at all.
#      Ordering instead comes from the unit's ExecStartPre=, which systemd
#      v204 runs synchronously BEFORE releasing After=nac-mt-touch.service
#      to wayland.service: /run/nac-input/mt-touch-active is therefore
#      guaranteed present before nac-input-seat.sh starts, and that script
#      polls cleanly behind the marker until /dev/input/nac-touch0 is
#      linked (falling back immediately if this script removes the marker
#      on its fail-open path).
#   4. The USB HID source is waited for, not probed once: in Slot 3 the
#      QEMU USB Tablet had not finished probing when this script first
#      looked, so a single check failed open with state=no-source. The
#      source lookup below now polls for up to $WAIT seconds.
#
# W68 observability: the bridge's stdio goes to $BRIDGE_LOG
# (/run/nac-input/mt-bridge.log), which the P0 witness cannot dump (it has
# no guest shell access during QMP) --- so the first NAC_MT_TOUCH_EMIT
# press/release lines are mirrored by the bridge itself to /dev/console
# (bounded: 5 each), stdout is line-buffered in the bridge, and this
# script dumps the first 30 bridge-log lines to the console when the
# bridge exits (or on the fail-open path) as NAC_MT_TOUCH_LOG lines.
#
# Everything is RAM-only (/run, /dev); fail-open: on any failure the script
# removes its active marker and exits 0 without creating a node, and
# nac-input-seat.sh then falls back to the W63 tablet role node exactly as
# before. QEMU-lane-only (vehicle_tested=false, installable=false).
set -u
# NAC_MT_PATH overridable only so the offline tests can stub loaders (e.g. a
# fake `insmod`) ahead of the guest dirs; the guest lane runs the default.
export PATH=${NAC_MT_PATH:-/bin:/sbin:/usr/bin:/usr/sbin}
exec >"${NAC_MT_LOG:-/dev/console}" 2>&1

echo "NAC_MT_TOUCH_BEGIN pid=$$ path=$PATH"

# Overridable only so tests/test_nac_mt_touch_bridge.py can execute this
# script against a throwaway tree; the guest lane runs the defaults unchanged.
RULES_SRC=${NAC_MT_RULES_SRC:-/run/nac-full/nac-mt-touch.rules}
RULES_DIR=${NAC_MT_RULES_DIR:-/run/udev/rules.d}
RULES_DST=$RULES_DIR/62-nac-mt-touch.rules
BRIDGE=${NAC_MT_BRIDGE:-/run/nac-full/nac-mt-touch-bridge}
SOURCE=${NAC_MT_SOURCE:-/dev/input/nac-tablet0}
ROLE=${NAC_MT_ROLE:-/dev/input/nac-touch0}
UINPUT=${NAC_MT_UINPUT:-/dev/uinput}
NAME=${NAC_MT_NAME:-NAC MT Touch}
WAIT=${NAC_MT_WAIT:-15}
DIR=${NAC_MT_DIR:-/run/nac-input}
MODULES_DIR=${NAC_MT_MODULES:-/lib/modules}
SYSFS_INPUT=${NAC_MT_SYSFS_INPUT:-/sys/class/input}
DEV_INPUT=${NAC_MT_DEV_INPUT:-/dev/input}
MODULE_SYSFS=${NAC_MT_MODULE_SYSFS:-/sys/module}
UINPUT_SYSFS=${NAC_MT_UINPUT_SYSFS:-/sys/class/misc/uinput/dev}
ACTIVE_MARKER=$DIR/mt-touch-active
BRIDGE_LOG=${NAC_MT_BRIDGE_LOG:-$DIR/mt-bridge.log}

# Surface the bridge's own log on the console, bounded to the first 30
# lines (W68): setup proof + first NAC_MT_TOUCH_EMIT press/release lines.
# The witness has no guest shell access, so this dump is the only way the
# bridge log reaches a preserved console.log at bridge exit.
dump_bridge_log() {
    if [ -r "$BRIDGE_LOG" ]; then
        head -n 30 "$BRIDGE_LOG" 2>/dev/null | sed 's/^/NAC_MT_TOUCH_LOG /' || true
    fi
}

# Fail-open exit: drop the active marker first (so nac-input-seat.sh takes
# the tablet fallback immediately instead of polling for a node that will
# never come), then exit 0.
finish_fail() {
    rm -f "$ACTIVE_MARKER" 2>/dev/null
    dump_bridge_log
    echo "NAC_MT_TOUCH_DONE"
    exit 0
}

# The active marker is written before any wait: the unit's ExecStartPre
# already created it before this script started (synchronous on systemd
# v204, ahead of the After= edge to wayland.service), and re-creating it
# here keeps the marker correct when the script is run standalone.
# nac-input-seat.sh keys its bounded MT-node poll off it.
mkdir -p "$DIR" 2>/dev/null
if : > "$ACTIVE_MARKER" 2>/dev/null; then
    echo "NAC_MT_TOUCH active-marker path=$ACTIVE_MARKER"
else
    echo "NAC_MT_TOUCH active-marker=FAILED path=$ACTIVE_MARKER"
fi

# ---------------------------------------------------------------- udev role
# Installed before the device exists so udev applies it on the device's own
# "add" event (/run/udev/rules.d is one of systemd-udevd's three rule dirs).
if [ -r "$RULES_SRC" ]; then
    mkdir -p "$RULES_DIR" 2>/dev/null
    if cp -f "$RULES_SRC" "$RULES_DST" 2>/dev/null; then
        echo "NAC_MT_TOUCH rules=installed path=$RULES_DST"
    else
        echo "NAC_MT_TOUCH rules=FAILED path=$RULES_DST"
    fi
else
    echo "NAC_MT_TOUCH rules=missing path=$RULES_SRC"
fi
# Absolute candidates only: `command -v udevadm` reports absent for the
# shipped /usr/bin/udevadm under this BusyBox ash (see header note 1).
UDEVDAM=""
for _cand in /usr/bin/udevadm /bin/udevadm /sbin/udevadm; do
    if [ -x "$_cand" ]; then
        UDEVDAM=$_cand
        break
    fi
done
if [ -n "$UDEVDAM" ]; then
    echo "NAC_MT_TOUCH udevadm=present path=$UDEVDAM"
    "$UDEVDAM" control --reload >/dev/null 2>&1 ||
        echo "NAC_MT_TOUCH udevadm=reload-failed"
else
    echo "NAC_MT_TOUCH udevadm=absent"
fi

# ------------------------------------------------------------------- uinput
# CONFIG_INPUT_UINPUT=m; the shipped modules.dep lists
# kernel/drivers/input/misc/uinput.ko (input-core.ko is its only dependency,
# already loaded by evdev/hid - the guard below only insmods it if its
# /sys/module entry is missing). Loaders are tried in a fixed order with
# absolute paths first; the exact loader and its first stderr line are
# logged per attempt. Direct insmod of the .ko comes first because it needs
# neither modules.dep nor a working kmod configuration.
UINPUT_KO=""
for _ko in "$MODULES_DIR"/*/kernel/drivers/input/misc/uinput.ko; do
    [ -r "$_ko" ] && { UINPUT_KO=$_ko; break; }
done
if [ -n "$UINPUT_KO" ]; then
    echo "NAC_MT_TOUCH uinput-ko path=$UINPUT_KO"
else
    echo "NAC_MT_TOUCH uinput-ko=missing dir=$MODULES_DIR"
fi

# try_loader <label> <cmd...> --- logs the attempt and its first stderr
# line, returns the command's exit status.
try_loader() {
    echo "NAC_MT_TOUCH uinput=try loader=$1"
    _lbl=$1
    shift
    _out=$("$@" 2>&1)
    _rc=$?
    _line1=$(printf '%s' "$_out" | head -n 1)
    if [ "$_rc" -eq 0 ]; then
        echo "NAC_MT_TOUCH uinput=loaded loader=$_lbl${_line1:+ detail=$_line1}"
        return 0
    fi
    echo "NAC_MT_TOUCH uinput=loader-failed loader=$_lbl err=$_rc${_line1:+ detail=$_line1}"
    return 1
}

UINPUT_LOADED=0
if [ -e "$UINPUT" ]; then
    echo "NAC_MT_TOUCH uinput=present path=$UINPUT"
else
    # input-core.ko guard: only needed if evdev/hid have not loaded it yet.
    if [ ! -d "$MODULE_SYSFS/input_core" ]; then
        CORE_KO=""
        for _ko in "$MODULES_DIR"/*/kernel/drivers/input/input-core.ko; do
            [ -r "$_ko" ] && { CORE_KO=$_ko; break; }
        done
        if [ -n "$CORE_KO" ]; then
            echo "NAC_MT_TOUCH input-core=insmod path=$CORE_KO"
            if [ -x /sbin/insmod ]; then
                try_loader input-core:/sbin/insmod /sbin/insmod "$CORE_KO" || true
            fi
            if [ ! -d "$MODULE_SYSFS/input_core" ] && [ -x /bin/busybox ]; then
                try_loader input-core:/bin/busybox /bin/busybox insmod "$CORE_KO" || true
            fi
        fi
    fi
    # Direct insmod of the shipped .ko, then modprobe by name.
    if [ -n "$UINPUT_KO" ]; then
        if [ "$UINPUT_LOADED" -eq 0 ] && [ -x /sbin/insmod ]; then
            try_loader /sbin/insmod /sbin/insmod "$UINPUT_KO" && UINPUT_LOADED=1
        fi
        if [ "$UINPUT_LOADED" -eq 0 ]; then
            try_loader insmod insmod "$UINPUT_KO" && UINPUT_LOADED=1
        fi
        if [ "$UINPUT_LOADED" -eq 0 ] && [ -x /bin/busybox ]; then
            try_loader /bin/busybox-insmod /bin/busybox insmod "$UINPUT_KO" && UINPUT_LOADED=1
        fi
    fi
    if [ "$UINPUT_LOADED" -eq 0 ] && [ -x /sbin/modprobe ]; then
        try_loader /sbin/modprobe /sbin/modprobe uinput && UINPUT_LOADED=1
    fi
    if [ "$UINPUT_LOADED" -eq 0 ] && [ -x /bin/kmod ]; then
        try_loader /bin/kmod-modprobe /bin/kmod modprobe uinput && UINPUT_LOADED=1
    fi
    if [ "$UINPUT_LOADED" -eq 0 ] && [ -x /bin/busybox ]; then
        try_loader /bin/busybox-modprobe /bin/busybox modprobe uinput && UINPUT_LOADED=1
    fi
    n=0
    while [ ! -e "$UINPUT" ] && [ "$n" -lt "$WAIT" ]; do
        sleep 1
        n=$((n + 1))
    done
    if [ -e "$UINPUT" ]; then
        echo "NAC_MT_TOUCH uinput=present path=$UINPUT waited=${n}s"
    else
        echo "NAC_MT_TOUCH uinput=absent path=$UINPUT waited=${n}s"
    fi
fi

# devtmpfs fallback: the module may be loaded while /dev/uinput never
# appeared (e.g. devtmpfs not mounted on /dev in this namespace). The
# authoritative major:minor is /sys/class/misc/uinput/dev; the shipped
# miscdevice registers minor 223, so 10:223 is the documented default when
# the sysfs file is unreadable but the module is known loaded.
if [ ! -e "$UINPUT" ]; then
    if [ "$UINPUT_LOADED" -eq 1 ] || [ -d "$MODULE_SYSFS/uinput" ]; then
        _uv=$(cat "$UINPUT_SYSFS" 2>/dev/null)
        case $_uv in
            *:*)
                _maj=${_uv%%:*}
                _min=${_uv##*:}
                ;;
            *)
                _maj=10
                _min=223
                ;;
        esac
        case $_maj in ''|*[!0-9]*) _maj=10 ;; esac
        case $_min in ''|*[!0-9]*) _min=223 ;; esac
        _out=$(mknod "$UINPUT" c "$_maj" "$_min" 2>&1)
        _rc=$?
        _line1=$(printf '%s' "$_out" | head -n 1)
        if [ "$_rc" -eq 0 ] && [ -e "$UINPUT" ]; then
            echo "NAC_MT_TOUCH uinput=mknod path=$UINPUT dev=$_maj:$_min"
        else
            echo "NAC_MT_TOUCH uinput=mknod-failed err=$_rc dev=$_maj:$_min${_line1:+ detail=$_line1}"
        fi
    fi
fi

if [ ! -e "$UINPUT" ]; then
    echo "NAC_MT_TOUCH state=no-uinput role=$ROLE"
    finish_fail
fi

# ------------------------------------------------------------------ source
# The seat script has not run yet, so the W63 role node
# /dev/input/nac-tablet0 may not exist: fall back to the same sysfs name
# scan that script uses (QEMU usb-tablet -> hid-generic -> evdev).
#
# W67: USB HID enumeration races this lookup (Wave 66 Slot 3 checked once
# before the tablet probed and failed open with state=no-source), so poll
# for up to $WAIT seconds, re-checking $SOURCE and re-scanning sysfs each
# second, and only fail open when the wait expires.
n=0
while [ "$n" -lt "$WAIT" ]; do
    if [ -e "$SOURCE" ]; then
        echo "NAC_MT_TOUCH source-resolved source=$SOURCE waited=${n}s"
        break
    fi
    for sysfs in "$SYSFS_INPUT"/event*; do
        [ -r "$sysfs/device/name" ] || continue
        case "$(cat "$sysfs/device/name" 2>/dev/null)" in
            *Tablet*|*tablet*)
                devnode=$DEV_INPUT/${sysfs##*/}
                [ -e "$devnode" ] || continue
                SOURCE=$devnode
                echo "NAC_MT_TOUCH source-resolved devnode=$SOURCE via=sysfs waited=${n}s"
                break ;;
        esac
    done
    [ -e "$SOURCE" ] && break
    sleep 1
    n=$((n + 1))
done
if [ ! -e "$SOURCE" ]; then
    echo "NAC_MT_TOUCH state=no-source path=$SOURCE waited=${n}s"
    finish_fail
fi

if [ ! -x "$BRIDGE" ]; then
    echo "NAC_MT_TOUCH state=no-bridge path=$BRIDGE"
    finish_fail
fi

# ------------------------------------------------------------------ bridge
# Long-running MAIN-CGROUP child of the dedicated unit: stdio goes to the
# tmpfs log + /dev/null (never the unit's console/journal pipes, which a
# leftover fd could block), and this script `wait`s below so systemd sees
# the bridge for the unit's whole lifetime and stops it with the unit.
"$BRIDGE" --source "$SOURCE" --uinput "$UINPUT" --name "$NAME" \
    > "$BRIDGE_LOG" 2>&1 </dev/null &
BRIDGE_PID=$!
echo "NAC_MT_TOUCH bridge=started pid=$BRIDGE_PID source=$SOURCE name=$NAME"

# --------------------------------------------------------------- role node
# Poll BOTH the udev role node and the sysfs name inside the wait loop and
# link the role symlink the moment the evdev node appears (no dead wait
# behind a missing udevadm, and no post-loop-only scan).
RESOLVED=""
RESOLVED_SRC=""
n=0
while [ "$n" -lt "$WAIT" ] && [ -z "$RESOLVED" ]; do
    if [ -e "$ROLE" ]; then
        RESOLVED=$ROLE
        RESOLVED_SRC=udev
        break
    fi
    for sysfs in "$SYSFS_INPUT"/event*; do
        [ -r "$sysfs/device/name" ] || continue
        [ "$(cat "$sysfs/device/name" 2>/dev/null)" = "$NAME" ] || continue
        devnode=$DEV_INPUT/${sysfs##*/}
        [ -e "$devnode" ] || continue
        mkdir -p "${ROLE%/*}" 2>/dev/null
        if ln -sf "$devnode" "$ROLE" 2>/dev/null; then
            RESOLVED=$ROLE
        else
            RESOLVED=$devnode
        fi
        RESOLVED_SRC=sysfs
        break
    done
    [ -n "$RESOLVED" ] && break
    sleep 1
    n=$((n + 1))
done

if [ -z "$RESOLVED" ] && [ -n "$UDEVDAM" ]; then
    # Belt-and-braces: one trigger+settle round, then a final role check.
    "$UDEVDAM" trigger --subsystem-match=input >/dev/null 2>&1 ||
        echo "NAC_MT_TOUCH udevadm=trigger-failed"
    "$UDEVDAM" settle --timeout=5 >/dev/null 2>&1 ||
        echo "NAC_MT_TOUCH udevadm=settle-timeout"
    [ -e "$ROLE" ] && { RESOLVED=$ROLE; RESOLVED_SRC=udev; }
fi

if [ -z "$RESOLVED" ]; then
    echo "NAC_MT_TOUCH state=no-node role=$ROLE waited=${n}s"
    kill "$BRIDGE_PID" 2>/dev/null
    wait "$BRIDGE_PID" 2>/dev/null
    finish_fail
fi
echo "NAC_MT_TOUCH node=$RESOLVED source=$RESOLVED_SRC waited=${n}s"

# Proof the node really advertises what the classification needs, read
# straight from the kernel (this is the capability set Winston tests).
if [ -n "$UDEVDAM" ]; then
    "$UDEVDAM" info --query=property --name "$RESOLVED" 2>/dev/null |
        grep -E '^(ID_INPUT|ID_INPUT_TOUCHSCREEN|ID_INPUT_ABS|DEVNAME)=' |
        sed 's/^/NAC_MT_TOUCH_PROP /'
fi
echo "NAC_MT_TOUCH state=ready node=$RESOLVED bridge_pid=$BRIDGE_PID"
echo "NAC_MT_TOUCH_SOURCE $SOURCE"
echo "NAC_MT_TOUCH_DONE"

# Stay foreground for the unit's lifetime: the bridge is the long-running
# process, this shell is its tracked parent. A bridge exit propagates its
# status (Restart=on-failure in the unit then re-runs setup); a unit stop
# SIGTERMs this shell and the cgroup teardown takes the bridge with it.
wait "$BRIDGE_PID"
BRIDGE_RC=$?
echo "NAC_MT_TOUCH bridge=exited pid=$BRIDGE_PID err=$BRIDGE_RC"
dump_bridge_log
exit "$BRIDGE_RC"
