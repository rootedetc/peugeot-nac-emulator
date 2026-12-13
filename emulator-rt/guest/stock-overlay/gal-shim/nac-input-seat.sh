#!/bin/sh
# nac-input-seat.sh --- W63 seat-bound input for the stock Wayland lane.
#
# Runs as wayland.service's ExecStartPre (drop-in
# wayland.service.d/zz-nac-input.conf, staged by run-native-qemu.sh --stock-os
# when NAC_STOCK_INPUT=1). It closes the input gap diagnosed in
# notes/re/w63-wayland-input-2026-12-13.md:
#
#   * winston gets its input devices ONLY from the compositor config
#     (`input[N] = <path>`; the udev input plugin is not in the plugin list and
#     the tsdev plugin is not loaded), and the shipped config names the LVDS
#     panel proxy nodes /dev/input/localgestures0 and handwriting0. Those
#     kernel devices exist under QEMU (lvds_ts.ko registers them) but carry no
#     events, so nothing is ever forwarded to the clients.
# W64 addition: when the uinput multitouch bridge (nac-mt-touch.sh, own drop-in
# zz-nac-0mt-touch.conf, opt-in NAC_STOCK_MT_TOUCH=1) has already created
# /dev/input/nac-touch0, THIS script binds that protocol-B touchscreen instead
# of the tablet node - because Winston never classifies an absolute-position
# device as a pointer. Default behaviour without that node is unchanged.
#
#   * every stock client inherits WL_SEAT_FILTER=1 from
#     /etc/systemd/system.conf DefaultEnvironment and therefore binds seat #1
#     only ("seat #2 not in filter, ignoring" in the client log).
#
# So this script gives the emulated HID pointer (QEMU usb-tablet -> hid-generic
# -> evdev) the role the panel has on real hardware: a stable udev role node
# (/dev/input/nac-tablet0) plus a generated compositor config whose seat-1
# device is that node. Nothing is injected host-side: the events travel the
# real kernel stack (HID -> evdev -> winston -> wl_pointer -> Qt5).
#
# Everything is RAM-only (/run); the stock rootfs is never written and no
# shipped byte is replaced. Fail-open: if anything here cannot be done, a
# verbatim copy of the shipped config is left in place so the lane behaves
# exactly as before this feature. QEMU-lane-only
# (vehicle_tested=false, installable=false).
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
exec >"${NAC_INPUT_LOG:-/dev/console}" 2>&1

echo "NAC_INPUT_SEAT_BEGIN pid=$$"

# Paths are overridable only so the offline test (tests/test_native_p0_witness.py)
# can execute this script against a throwaway tree; the guest lane runs the
# defaults unchanged.
RULES_SRC=${NAC_INPUT_RULES_SRC:-/run/nac-full/nac-input-tablet.rules}
RULES_DIR=${NAC_INPUT_RULES_DIR:-/run/udev/rules.d}
RULES_DST=$RULES_DIR/61-nac-input-tablet.rules
SRC=${NAC_INPUT_SRC:-/etc/wayland/compositor.conf}
DIR=${NAC_INPUT_DIR:-/run/nac-input}
DST=$DIR/compositor.conf
ROLE=${NAC_INPUT_ROLE:-/dev/input/nac-tablet0}
# W64 (notes/re/w64-winston-input-caps-2026-12-13.md): Winston never makes a
# wl_pointer out of an absolute-position device - EV_ABS is classified as TOUCH
# and then filtered through mtdev, which for QEMU's usb-tablet (no ABS_MT_*)
# emits nothing at all. When the W64 bridge has already created the protocol-B
# touchscreen node (nac-mt-touch.sh, which runs before this script), that node
# is the device to bind: it is the shape the LVDS panel has on real hardware.
ROLE_MT=${NAC_INPUT_MT_ROLE:-/dev/input/nac-touch0}
SEATS=${NAC_INPUT_SEATS:-1}

# ---------------------------------------------------------------- udev role
# /run/udev/rules.d is one of systemd-udevd's three rule directories
# (strings: /etc/udev/rules.d, /run/udev/rules.d, /usr/lib/udev/rules.d), so a
# tmpfs drop-in is honoured without touching the read-only rootfs.
if [ -r "$RULES_SRC" ]; then
    mkdir -p "$RULES_DIR" 2>/dev/null
    if cp -f "$RULES_SRC" "$RULES_DST" 2>/dev/null; then
        echo "NAC_INPUT_SEAT rules=installed path=$RULES_DST"
    else
        echo "NAC_INPUT_SEAT rules=FAILED path=$RULES_DST"
    fi
else
    echo "NAC_INPUT_SEAT rules=missing path=$RULES_SRC"
fi

if command -v udevadm >/dev/null 2>&1; then
    udevadm control --reload >/dev/null 2>&1 ||
        echo "NAC_INPUT_SEAT udevadm=reload-failed"
    udevadm trigger --subsystem-match=input >/dev/null 2>&1 ||
        echo "NAC_INPUT_SEAT udevadm=trigger-failed"
    udevadm settle --timeout=10 >/dev/null 2>&1 ||
        echo "NAC_INPUT_SEAT udevadm=settle-timeout"
else
    echo "NAC_INPUT_SEAT udevadm=absent"
fi

# ------------------------------------------------------------- resolve node
# Preferred: the udev role node. Fallback: resolve the device the same way the
# diagnostic lane does (scan /sys/class/input/*/device/name for the QEMU HID
# pointer) and point a tmpfs symlink at its devnode. No events are synthesised
# in either path.
NODE=""
if [ -n "${NAC_INPUT_NODE:-}" ] && [ -e "$NAC_INPUT_NODE" ]; then
    NODE=$NAC_INPUT_NODE
    echo "NAC_INPUT_SEAT node=$NODE source=env"
elif [ -e "$ROLE_MT" ]; then
    NODE=$ROLE_MT
    echo "NAC_INPUT_SEAT node=$NODE source=mt-bridge role=$ROLE_MT"
elif [ -e "$ROLE" ]; then
    NODE=$ROLE
    echo "NAC_INPUT_SEAT node=$NODE source=udev"
else
    for sysfs in /sys/class/input/event*; do
        [ -r "$sysfs/device/name" ] || continue
        case "$(cat "$sysfs/device/name" 2>/dev/null)" in
            *Tablet*|*tablet*)
                devnode=/dev/input/${sysfs##*/}
                mkdir -p "$DIR" 2>/dev/null
                if [ -e "$devnode" ] && ln -sf "$devnode" "$ROLE" 2>/dev/null; then
                    NODE=$ROLE
                    echo "NAC_INPUT_SEAT node=$NODE source=sysfs devnode=$devnode"
                elif [ -e "$devnode" ]; then
                    NODE=$devnode
                    echo "NAC_INPUT_SEAT node=$NODE source=sysfs devnode=$devnode link=failed"
                fi
                break ;;
        esac
    done
fi
if [ -z "$NODE" ]; then
    echo "NAC_INPUT_SEAT state=no-tablet role=$ROLE"
fi

# --------------------------------------------------------- generated config
# winston reads the config path from WL_COMPOSITOR_CONFIG (getenv at
# winston+0xcb58); the drop-in sets it to $DST, so $DST must always be a valid
# compositor config, modified or not.
mkdir -p "$DIR" 2>/dev/null
if [ ! -r "$SRC" ]; then
    echo "NAC_INPUT_SEAT state=FAILED reason=no-shipped-config path=$SRC"
    exit 0
fi

tmp=$DST.tmp
if ! cp -f "$SRC" "$tmp" 2>/dev/null; then
    echo "NAC_INPUT_SEAT state=FAILED reason=no-tmpfs-copy"
    exit 0
fi

if [ -n "$NODE" ]; then
    for seat in $(printf '%s' "$SEATS" | tr ',' ' '); do
        case "$seat" in
            [1-9]) ;;
            *) echo "NAC_INPUT_SEAT seat=$seat ignored=1"; continue ;;
        esac
        if grep -q "^[[:space:]]*input\[$seat\][[:space:]]*=" "$tmp"; then
            sed "s|^\([[:space:]]*input\[$seat\][[:space:]]*=\).*|\1 $NODE|" \
                "$tmp" > "$tmp.new" 2>/dev/null &&
                mv -f "$tmp.new" "$tmp"
        else
            printf 'input[%s] = %s\n' "$seat" "$NODE" >> "$tmp"
        fi
        if grep -q "^input\[$seat\] = $NODE$" "$tmp"; then
            echo "NAC_INPUT_SEAT seat=$seat device=$NODE state=bound"
        else
            echo "NAC_INPUT_SEAT seat=$seat device=$NODE state=unbound"
        fi
    done
else
    echo "NAC_INPUT_SEAT state=verbatim reason=no-tablet"
fi

# Fail-open validation: the generated file must still carry the framebuffer and
# plugin settings; otherwise ship the untouched stock config instead.
if grep -q "^[[:space:]]*fb[[:space:]]*=" "$tmp" &&
   grep -q "^[[:space:]]*plugin[[:space:]]*=" "$tmp"; then
    mv -f "$tmp" "$DST"
    echo "NAC_INPUT_SEAT config=$DST plugin=ok"
else
    cp -f "$SRC" "$DST"
    echo "NAC_INPUT_SEAT config=$DST plugin=fallback-verbatim"
fi
echo "NAC_INPUT_SEAT_SOURCE $SRC"
grep -n "^[[:space:]]*input\[" "$DST" 2>/dev/null | sed 's/^/NAC_INPUT_SEAT_LINE /'
echo "NAC_INPUT_SEAT_DONE"
exit 0
