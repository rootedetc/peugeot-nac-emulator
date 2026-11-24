#!/bin/sh
# stage.sh --- W5 full-OS lane: build the RAM-only /etc/systemd/system overlay.
#
# Runs synchronously from /init after the stock rootfs is mounted read-only at
# /mnt/root and before the initramfs /run and /tmp are moved into it.
#
# IMPORTANT: this script runs in the FIRMWARE INITRAMFS. Its busybox is minimal:
#   * no math support (`$((...))` is a syntax error);
#   * `[` is not an applet, and only mount/mkdir/sed/modprobe/sh/ash are
#     symlinked. Every other applet must be called as `/bin/busybox <applet>`.
# The post-switch_root scripts (prepare.sh, report.sh, xvfb.sh) run under the
# full rootfs busybox and may use the normal shell.
#
# What it does:
#   1. copies the stock /etc/systemd/system tree into a tmpfs dir
#      (/run/nac-etc-systemd), preserving every unit, drop-in and *.wants link;
#   2. overlays the W5 unit tree (/nac-full/run/systemd/system) on the copy;
#   3. replaces the units in /nac-full/mask.list with /dev/null symlinks;
#   4. bind-mounts the copy over /mnt/root/etc/systemd/system (the stock rootfs
#      is never written);
#   5. copies the small W5 scripts to /run/nac-full (the initramfs /run is moved
#      into the new root by /init afterwards);
#   6. with --with-display, copies the diagnostic /nac payload to /tmp/nac.
#
# /init then performs the stock `mount --move /run /mnt/root/run` etc. and
# switch_root, so all of this is visible to systemd and disappears with the
# QEMU snapshot.
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export LANG=C LC_ALL=C

# The firmware initramfs busybox is minimal (ash/mount/mkdir/sed/modprobe/
# switch_root only). The full rootfs busybox is available at /mnt/root/bin and
# runs in this namespace: the diagnostic lane already proves it with
# `/mnt/root/bin/busybox cp -r /nac ...` after the same mount. Use it for every
# applet that the initramfs lacks.
BB=/mnt/root/bin/busybox
if ! $BB true 2>/dev/null; then
    echo "NAC_FULLOS_STAGE_FAIL reason=no-rootfs-busybox"
    exit 1
fi

echo "NAC_FULLOS_STAGE_BEGIN pid=$$"

if ! $BB test -d /mnt/root/etc/systemd/system; then
    echo "NAC_FULLOS_STAGE_FAIL reason=no-/mnt/root/etc/systemd/system"
    exit 1
fi
if $BB mount | $BB grep -q " on /mnt/root/etc/systemd/system " 2>/dev/null; then
    echo "NAC_FULLOS_STAGE_ETC state=already-mounted"
else
    $BB rm -rf /run/nac-etc-systemd 2>/dev/null
    if ! $BB mkdir -p /run/nac-etc-systemd; then
        echo "NAC_FULLOS_STAGE_FAIL reason=no-tmpfs-target"
        exit 1
    fi
    # Preserve the complete stock unit tree (including .wants/.requires links).
    $BB cp -a /mnt/root/etc/systemd/system/. /run/nac-etc-systemd/ 2>/dev/null
    stock_count=$($BB ls /run/nac-etc-systemd 2>/dev/null | $BB wc -l)
    echo "NAC_FULLOS_STAGE_ETC copy=1 entries=${stock_count}"

    # W5 units, drop-ins and .wants links. cp -a merges directories; new unit
    # names do not collide with stock ones.
    $BB cp -a /nac-full/run/systemd/system/. /run/nac-etc-systemd/ 2>/dev/null
    echo "NAC_FULLOS_STAGE_ETC overlay=1"

    # Masks: replace the stock file with the systemd mask idiom. The list lives
    # outside the copied tree because a mask must remove, not merge.
    if $BB test -r /nac-full/mask.list; then
        while IFS= read -r line; do
            case "$line" in
                '' | '#'*) continue ;;
            esac
            set -- $line
            unit=$1
            $BB test -n "$unit" || continue
            $BB rm -f "/run/nac-etc-systemd/$unit" 2>/dev/null
            if ! $BB ln -s /dev/null "/run/nac-etc-systemd/$unit" 2>/dev/null; then
                echo "NAC_FULLOS_STAGE_MASK_FAIL unit=$unit"
            fi
        done < /nac-full/mask.list
    fi
    echo "NAC_FULLOS_STAGE_MASKS applied=1"

    if ! $BB mount --bind /run/nac-etc-systemd /mnt/root/etc/systemd/system; then
        echo "NAC_FULLOS_STAGE_FAIL reason=bind-/etc/systemd/system"
        exit 1
    fi
    echo "NAC_FULLOS_STAGE_ETC bind=1 path=/mnt/root/etc/systemd/system"
fi

# Small W5 scripts. /run is moved to /mnt/root/run right after this script.
$BB mkdir -p /run/nac-full 2>/dev/null
if $BB test -d /nac-full/scripts; then
    $BB cp -a /nac-full/scripts/. /run/nac-full/ 2>/dev/null
    $BB chmod 0755 /run/nac-full/*.sh 2>/dev/null
    $BB chmod 0755 /run/nac-full/mocks/*.sh 2>/dev/null
    echo "NAC_FULLOS_STAGE_SCRIPTS installed=1"
else
    echo "NAC_FULLOS_STAGE_SCRIPTS installed=0 reason=no-/nac-full/scripts"
fi

# Mock helper libraries (W2-W4) are needed by the stock mock units in both the
# no-display and display lanes. /tmp is moved into the new root right after
# this script.
$BB mkdir -p /tmp/nac 2>/dev/null
if $BB test -d /nac-full/helpers; then
    $BB cp -a /nac-full/helpers/. /tmp/nac/ 2>/dev/null
    echo "NAC_FULLOS_STAGE_HELPERS installed=1 path=/tmp/nac"
else
    echo "NAC_FULLOS_STAGE_HELPERS installed=0 reason=no-/nac-full/helpers"
fi

# Optional software display payload (only packed with --with-display). /tmp is
# moved to /mnt/root/tmp right after this script.
if $BB test -d /nac; then
    if $BB test "${NAC_FULLOS_WITH_DISPLAY:-0}" = "1" || $BB test -e /nac-full/with-display; then
        $BB mkdir -p /tmp/nac 2>/dev/null
        $BB cp -a /nac/. /tmp/nac/ 2>/dev/null
        # Current W2-W4 helpers (and the current stream bridge) win over the
        # diagnostic /nac copies; /nac is the older prebuilt payload.
        $BB cp -a /nac-full/helpers/. /tmp/nac/ 2>/dev/null
        echo "NAC_FULLOS_STAGE_DISPLAY payload=1 path=/tmp/nac"
    else
        echo "NAC_FULLOS_STAGE_DISPLAY payload=0 reason=not-requested"
    fi
else
    echo "NAC_FULLOS_STAGE_DISPLAY payload=0 reason=no-payload"
fi

# Software-compose selection marker for the display unit conditions. The
# initramfs /run is moved into the new root, so this survives switch_root.
if $BB test -e /nac-full/with-display; then
    : > /run/nac-software-compose
    echo "NAC_FULLOS_STAGE_COMPOSE=software marker=/run/nac-software-compose"
else
    echo "NAC_FULLOS_STAGE_COMPOSE=stock-wayland"
fi

echo "NAC_FULLOS_STAGE_READY"
echo "NAC_FULLOS_STAGE_DONE"
exit 0
