#!/bin/sh
# nac-mt-touch.sh --- W64 multitouch touchscreen for the stock Wayland lane.
#
# Runs as wayland.service's ExecStartPre (drop-in
# wayland.service.d/zz-nac-0mt-touch.conf, staged by run-native-qemu.sh
# --stock-os when NAC_STOCK_MT_TOUCH=1), BEFORE nac-input-seat.sh
# (zz-nac-input.conf sorts after this file). It closes the last input gap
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
# hardware: `modprobe uinput`, create a protocol-B MT touchscreen
# (/run/nac-full/nac-mt-touch-bridge), let udev name it
# /dev/input/nac-touch0, and let nac-input-seat.sh bind seat 1 to that node.
# Events still travel the real kernel input layer (HID -> evdev -> uinput ->
# evdev -> winston -> wl_touch -> Qt5); nothing is injected host-side and no
# shipped byte is replaced.
#
# Everything is RAM-only (/run, /dev); fail-open: on any failure the script
# exits 0 without creating a node, and nac-input-seat.sh then falls back to the
# W63 tablet role node exactly as before. QEMU-lane-only
# (vehicle_tested=false, installable=false).
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
exec >"${NAC_MT_LOG:-/dev/console}" 2>&1

echo "NAC_MT_TOUCH_BEGIN pid=$$"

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
if command -v udevadm >/dev/null 2>&1; then
    udevadm control --reload >/dev/null 2>&1 ||
        echo "NAC_MT_TOUCH udevadm=reload-failed"
else
    echo "NAC_MT_TOUCH udevadm=absent"
fi

# ------------------------------------------------------------------- uinput
# CONFIG_INPUT_UINPUT=m; the shipped modules.dep lists
# kernel/drivers/input/misc/uinput.ko (input-core.ko is its only dependency).
if [ -e "$UINPUT" ]; then
    echo "NAC_MT_TOUCH uinput=present path=$UINPUT"
else
    if command -v modprobe >/dev/null 2>&1 && modprobe uinput >/dev/null 2>&1; then
        echo "NAC_MT_TOUCH uinput=modprobe-ok"
    else
        echo "NAC_MT_TOUCH uinput=modprobe-failed err=$?"
    fi
    n=0
    while [ ! -e "$UINPUT" ] && [ "$n" -lt "$WAIT" ]; do
        sleep 1
        n=$((n + 1))
    done
    [ -e "$UINPUT" ] && echo "NAC_MT_TOUCH uinput=present path=$UINPUT waited=${n}s" ||
        echo "NAC_MT_TOUCH uinput=absent path=$UINPUT waited=${n}s"
fi
if [ ! -e "$UINPUT" ]; then
    echo "NAC_MT_TOUCH state=no-uinput role=$ROLE"
    echo "NAC_MT_TOUCH_DONE"
    exit 0
fi

# ------------------------------------------------------------------ source
# This runs BEFORE nac-input-seat.sh, so the W63 role node
# /dev/input/nac-tablet0 may not exist yet: fall back to the same sysfs name
# scan that script uses (QEMU usb-tablet -> hid-generic -> evdev).
if [ ! -e "$SOURCE" ]; then
    for sysfs in /sys/class/input/event*; do
        [ -r "$sysfs/device/name" ] || continue
        case "$(cat "$sysfs/device/name" 2>/dev/null)" in
            *Tablet*|*tablet*)
                echo "NAC_MT_TOUCH source-resolved devnode=/dev/input/${sysfs##*/} via=sysfs"
                SOURCE=/dev/input/${sysfs##*/}
                break ;;
        esac
    done
fi
if [ ! -e "$SOURCE" ]; then
    echo "NAC_MT_TOUCH state=no-source path=$SOURCE"
    echo "NAC_MT_TOUCH_DONE"
    exit 0
fi

if [ ! -x "$BRIDGE" ]; then
    echo "NAC_MT_TOUCH state=no-bridge path=$BRIDGE"
    echo "NAC_MT_TOUCH_DONE"
    exit 0
fi

# ------------------------------------------------------------------ bridge
# Long-running; systemd keeps ExecStartPre children in the unit's cgroup, so it
# is stopped together with wayland.service. Its own stdout goes to the same
# console stream for the first lines, then to a tmpfs log.
"$BRIDGE" --source "$SOURCE" --uinput "$UINPUT" --name "$NAME" \
    > "${NAC_MT_BRIDGE_LOG:-/dev/console}" 2>&1 &
BRIDGE_PID=$!
echo "NAC_MT_TOUCH bridge=started pid=$BRIDGE_PID source=$SOURCE name=$NAME"

# --------------------------------------------------------------- role node
n=0
while [ ! -e "$ROLE" ] && [ "$n" -lt "$WAIT" ]; do
    sleep 1
    n=$((n + 1))
done
if command -v udevadm >/dev/null 2>&1; then
    udevadm trigger --subsystem-match=input >/dev/null 2>&1 ||
        echo "NAC_MT_TOUCH udevadm=trigger-failed"
    udevadm settle --timeout=5 >/dev/null 2>&1 ||
        echo "NAC_MT_TOUCH udevadm=settle-timeout"
fi

RESOLVED=""
if [ -e "$ROLE" ]; then
    RESOLVED=$ROLE
    echo "NAC_MT_TOUCH node=$RESOLVED source=udev waited=${n}s"
else
    for sysfs in /sys/class/input/event*; do
        [ -r "$sysfs/device/name" ] || continue
        [ "$(cat "$sysfs/device/name" 2>/dev/null)" = "$NAME" ] || continue
        devnode=/dev/input/${sysfs##*/}
        mkdir -p "$DIR" 2>/dev/null
        if [ -e "$devnode" ] && ln -sf "$devnode" "$ROLE" 2>/dev/null; then
            RESOLVED=$ROLE
            echo "NAC_MT_TOUCH node=$RESOLVED source=sysfs devnode=$devnode"
        elif [ -e "$devnode" ]; then
            RESOLVED=$devnode
            echo "NAC_MT_TOUCH node=$RESOLVED source=sysfs devnode=$devnode link=failed"
        fi
        break
    done
fi

if [ -z "$RESOLVED" ]; then
    echo "NAC_MT_TOUCH state=no-node role=$ROLE waited=${n}s"
else
    # Proof the node really advertises what the classification needs, read
    # straight from the kernel (this is the capability set Winston tests).
    if command -v udevadm >/dev/null 2>&1; then
        udevadm info --query=property --name "$RESOLVED" 2>/dev/null |
            grep -E '^(ID_INPUT|ID_INPUT_TOUCHSCREEN|ID_INPUT_ABS|DEVNAME)=' |
            sed 's/^/NAC_MT_TOUCH_PROP /'
    fi
    echo "NAC_MT_TOUCH state=ready node=$RESOLVED bridge_pid=$BRIDGE_PID"
fi
echo "NAC_MT_TOUCH_SOURCE $SOURCE"
echo "NAC_MT_TOUCH_DONE"
exit 0
