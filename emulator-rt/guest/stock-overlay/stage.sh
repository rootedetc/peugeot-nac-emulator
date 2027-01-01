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
export BB
if ! $BB true 2>/dev/null; then
    echo "NAC_FULLOS_STAGE_FAIL reason=no-rootfs-busybox"
    exit 1
fi

IFS=' ' read -r stage_begin _uptime_rest 2>/dev/null </proc/uptime || stage_begin=unknown
echo "NAC_FULLOS_STAGE_BEGIN pid=$$ uptime=$stage_begin"

# The receiver expects /etc/airplay.conf, which is absent in the boot image.
# Stage it before the nested systemd unit bind, never by remounting root.
stage_airplay_config() {
    $BB cp /nac-full/airplay.conf /run/nac-airplay.conf || return 1
    if $BB test -f /mnt/root/etc/airplay.conf && ! $BB test -L /mnt/root/etc/airplay.conf; then
        $BB mount --bind /run/nac-airplay.conf /mnt/root/etc/airplay.conf || return 1
    else
        $BB mkdir /run/nac-carplay-etc || return 1
        $BB cp -a /mnt/root/etc/. /run/nac-carplay-etc/ || return 1
        $BB rm -f /run/nac-carplay-etc/airplay.conf || return 1
        $BB cp /run/nac-airplay.conf /run/nac-carplay-etc/airplay.conf || return 1
        $BB mount --bind /run/nac-carplay-etc /mnt/root/etc || return 1
    fi
    echo 'NAC_FULLOS_STAGE_AIRPLAY ram_config=1'
}

if $BB test -f /nac-full/airplay.conf && ! stage_airplay_config; then
    echo 'NAC_FULLOS_STAGE_AIRPLAY ram_config=0'
fi

# The GAL overlay is appended to either base. Keep --with-display data
# archives, but let the shipped systemd units select their Wayland platform.
stock_gal=0
if $BB test -e /nac-full/scripts/with-gal-shim; then
    stock_gal=1
fi
export stock_gal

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

    # W5 units, drop-ins and .wants links. Busybox cp -a does NOT merge into an
    # existing directory, and the stock tree already contains every
    # <unit>.service.d, so a recursive copy silently dropped all 13
    # zz-nac-qemu.conf drop-ins. The stock unit then ran with its stock
    # ExecStart/Environment: no LD_PRELOAD bridge, no -platform minimalegl and no
    # status-line env, which is the B7 failure. Copy entry by entry so that
    # existing directories are merged instead of skipped.
    # No shell arithmetic here: the stock initramfs ash is built without math
    # support, so $(( )) aborts stage.sh (that is a one-way trip to the rescue
    # shell). Count with wc instead.
    # Plain globbing, two levels: <unit> at the root, <unit>.d/<conf> and
    # <target>.wants/<link> one level down. busybox find returns nothing for
    # "\\( -type f -o -type l \\)" in this initramfs and ash has no math, so
    # neither find nor $(( )) is usable; a copy failure is reported explicitly.
    echo "NAC_FULLOS_STAGE_ETC src_root=$($BB ls -1 /nac-full/run/systemd/system 2>/dev/null | $BB wc -l | $BB tr -d ' ') src_unitd=$($BB ls -1 /nac-full/run/systemd/system/ovip-sys-hmi-uifwkappprocess.service.d 2>/dev/null | $BB tr '\n' ',' )"
    # One full-rootfs busybox shell keeps the per-entry test/mkdir decisions as
    # shell builtins (the initramfs `[` applet is absent and each `$BB test`
    # fork costs TCG time). Only the actual copy and a missing-directory mkdir
    # remain external. Group copies by destination directory.
    $BB sh <<'NAC_STAGE_OVERLAY'
copy_group() {
    test "$#" -gt 0 || return 0
    test -d "$parent" || $BB mkdir -p "$parent" 2>/dev/null
    $BB cp -a "$@" "$parent/" 2>/dev/null && return 0
    # Retain per-entry diagnostics if the batch was only partly copied.
    for src do
        $BB cp -a "$src" "$parent/" 2>/dev/null ||
            echo "NAC_FULLOS_STAGE_OVERLAY_FAIL file=${src#/nac-full/run/systemd/system/}"
    done
}
parent=
set --
for overlay_src in /nac-full/run/systemd/system/* /nac-full/run/systemd/system/*/*; do
    test -e "$overlay_src" || continue
    test -d "$overlay_src" && continue
    rel=${overlay_src#/nac-full/run/systemd/system/}
    if test "${stock_gal:-0}" = 1; then
        # Skip only our W5 substitutions. Stock files and dependencies
        # are already in the RAM tree. Both W5 display owners otherwise
        # require X0 and reject the software-compose marker.
        case "$rel" in
            ovip-core-ssw-display-*.service.d/zz-nac-qemu.conf|\
            ovip-sys-hmi-uifwk*.service.d/zz-nac-qemu.conf|\
            ovip-sys-hmi-systemapp.service.d/zz-nac-qemu.conf)
                echo "NAC_FULLOS_STAGE_GAL_SKIP file=$rel"
                continue ;;
        esac
    fi
    overlay_dst=/run/nac-etc-systemd/$rel
    if test "$parent" != "${overlay_dst%/*}"; then
        copy_group "$@"
        set --
        parent=${overlay_dst%/*}
    fi
    set -- "$@" "$overlay_src"
done
copy_group "$@"
NAC_STAGE_OVERLAY
    if $BB test "$stock_gal" = 1; then
        # Restore only the non-display virtualization-boundary ordering, bus,
        # QML import path, and TCG watchdog/timeout allowances that the skipped
        # W5 zz-nac-qemu.conf drop-ins carried. Never override ExecStart or
        # -platform here: the shipped units stay on stock -platform wayland.
        $BB mkdir -p \
            /run/nac-etc-systemd/wayland.service.d \
            /run/nac-etc-systemd/ovip-core-ssw-display-manager.service.d \
            /run/nac-etc-systemd/node-health-monitor.service.d \
            /run/nac-etc-systemd/ovip-sys-hmi-uifwkmasterprocess.service.d \
            /run/nac-etc-systemd/ovip-sys-hmi-uifwkappprocess.service.d \
            /run/nac-etc-systemd/ovip-sys-hmi-systemapp.service.d \
            /run/nac-etc-systemd/ovip-sys-hmi-uifwksurfacemanager.service.d \
            /run/nac-etc-systemd/ovip-sys-hmi-settings.service.d \
            /run/nac-etc-systemd/ovip-core-audio-system-adapter.service.d \
            /run/nac-etc-systemd/ovip-core-audio-shm-updater.service.d \
            /run/nac-etc-systemd/media-audiomanager.service.d \
            /run/nac-etc-systemd/brs-amfmcore.service.d \
            /run/nac-etc-systemd/pulseaudio.service.d \
            /run/nac-etc-systemd/ovip-sys-media-app.service.d \
            /run/nac-etc-systemd/ovip-sys-veh-drive-app.service.d \
            /run/nac-etc-systemd/ovip-sys-veh-climate.service.d \
            /run/nac-etc-systemd/ovip-sys-conn-phone-app.service.d \
            /run/nac-etc-systemd/ovip-sys-conn-internet-app.service.d \
            /run/nac-etc-systemd/nac-broker.service.d \
            /run/nac-etc-systemd/nac-report.service.d 2>/dev/null
        # Write all stock-wayland drop-ins and probe the Mesa client drop-ins
        # in ONE full-rootfs busybox shell.  Inside it `cat` is a shell
        # function built on read/echo rather than the external applet, so the
        # drop-in files and checks cost no extra forks under TCG (the
        # `$BB cat <<'EOF'` lines keep their literal form; BB is cleared so
        # they dispatch to that function).
        $BB sh <<'NAC_STAGE_STOCK_DROPINS'
BB=
cat() {
    while IFS= read -r _cat_line; do
        echo "$_cat_line"
    done
    return 0
}
        # The W5 display-manager drop-in is skipped in this Wayland lane.
        # Keep its bounded TCG watchdog allowance without its X11 settings.
        # NHM and Wayland also inherit hardware-sized watchdogs. Keep the
        # stock HMI, Settings and Climate watchdogs armed during app warm-up.
        # Sort after zz-tcg.conf, which can still be present from the packed
        # base image or the HMI apps overlay.
        for unit in wayland ovip-core-ssw-display-manager node-health-monitor \
                    ovip-sys-hmi-uifwkmasterprocess ovip-sys-hmi-uifwkappprocess \
                    ovip-sys-hmi-settings ovip-sys-veh-climate; do
            $BB cat <<'EOF' > "/run/nac-etc-systemd/$unit.service.d/zz-z-nac-stock-tcg.conf"
[Service]
WatchdogSec=1800s
TimeoutStartSec=900
TimeoutStopSec=600s
EOF
        done
        $BB cat <<'EOF' > /run/nac-etc-systemd/ovip-sys-hmi-uifwkmasterprocess.service.d/zz-nac-stock-wayland.conf
[Unit]
Wants=nac-vuc-key.service
After=nac-vuc-key.service
Wants=ovip-core-audio-system-adapter.service
After=ovip-core-audio-system-adapter.service
After=nac-prepare.service dbus.service node-state-manager.service node-startup-controller.service ovip-core-ssw-application-framework.service ovip-core-ssw-display-manager.service wayland.service nac-datetimedisp.service
[Service]
Environment=QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1
Environment=DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket
Environment=DBUS_SESSION_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket
EOF
        # UIAP was blocked on a synchronous AudioConfig reply when the
        # distributed zone watchdog aborted it. Start the stock provider
        # before HMI initialization so the first request can use a ready unit,
        # and give it the same TCG budget as the HMI: the shipped unit arms
        # WatchdogSec=30 and Type=notify, so under TCG systemd aborted the
        # adapter mid-session (`ovip-core-audio-system-adapter.service watchdog
        # timeout!`, status=6/ABRT) and every restart dropped the AudioConfig
        # provider the HMI calls synchronously.
        $BB cat <<'EOF' > /run/nac-etc-systemd/ovip-core-audio-system-adapter.service.d/zz-nac-stock-audio.conf
[Unit]
After=nac-prepare.service dbus.service node-state-manager.service ovip-core-ssw-application-framework.service
[Service]
WatchdogSec=0
TimeoutStartSec=900
TimeoutStopSec=600s
EOF
        # brsCore (brs-amfmcore.service) is Type=notify and inherits systemd's
        # 90 s start deadline (the shipped unit sets no TimeoutStartSec and no
        # watchdog). Under TCG it was still activating at 90 s, so systemd
        # aborted it (`brs-amfmcore.service operation timed out. Aborting with
        # crashDump.`, signal 6, Result=timeout). Move only the start deadline;
        # the stock binary still has to notify readiness.
        # AudioManager (com.contiautomotive.Multimedia.AudioManager) is the
        # stock audio-source / routing service MediaApp queries at launch. Its
        # shipped unit is Type=dbus with a 15 s TimeoutSec and WatchdogSec=15,
        # so under TCG it is SIGABRT-killed before owning the bus and the app
        # sees no audio sources / playback stalls. Give it the same TCG budget
        # and start the stock SHM updater first (the oip-cpi-mandatory.target
        # ordering is not part of this lane's target).
        $BB cat <<'EOF' > /run/nac-etc-systemd/media-audiomanager.service.d/zz-nac-stock-audiomanager.conf
[Unit]
Wants=ovip-core-audio-shm-updater.service
After=ovip-core-audio-shm-updater.service
[Service]
WatchdogSec=0
TimeoutStartSec=300
TimeoutStopSec=600s
EOF
        $BB cat <<'EOF' > /run/nac-etc-systemd/ovip-core-audio-shm-updater.service.d/zz-nac-stock-audio.conf
[Service]
WatchdogSec=0
TimeoutStartSec=300
TimeoutStopSec=600s
EOF
        $BB cat <<'EOF' > /run/nac-etc-systemd/brs-amfmcore.service.d/zz-nac-stock-radio.conf
[Service]
TimeoutStartSec=600s
EOF
        # pulseaudio.service is Type=notify and the shipped unit sets no
        # TimeoutStartSec, so it inherits systemd's 90 s default. Under TCG
        # the first start expired (`pulseaudio.service operation timed out.
        # Aborting with crashDump.`) before the null-sink READY edge; Restart=
        # later brought the socket up. Move only the start deadline.
        $BB cat <<'EOF' > /run/nac-etc-systemd/pulseaudio.service.d/zz-nac-stock-pulse.conf
[Service]
TimeoutStartSec=300
TimeoutStopSec=600s
EOF
        $BB cat <<'EOF' > /run/nac-etc-systemd/ovip-sys-hmi-uifwkappprocess.service.d/zz-nac-stock-wayland.conf
[Unit]
After=nac-prepare.service dbus.service wayland.service ovip-core-audio-system-adapter.service ovip-sys-hmi-uifwksurfacemanager.service ovip-sys-hmi-uifwkmasterprocess.service ovip-core-ssw-carinfo.service nac-hmi-assets.service
Wants=ovip-core-ssw-carinfo.service
[Service]
ExecStartPre=/bin/sh /run/nac-full/wait-master-broker.sh
Environment=QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1
Environment=DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket
Environment=DBUS_SESSION_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket
# Cool down between HMI process restarts.
Restart=on-failure
RestartSec=30s
EOF
        $BB cat <<'EOF' > /run/nac-etc-systemd/ovip-sys-hmi-systemapp.service.d/zz-nac-stock-wayland.conf
[Unit]
After=nac-prepare.service dbus.service wayland.service ovip-sys-hmi-uifwksurfacemanager.service ovip-sys-hmi-uifwkmasterprocess.service
[Service]
ExecStartPre=/bin/sh /run/nac-full/wait-master-broker.sh
Environment=QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1
Environment=QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework
Environment=HOME=/home/root
Environment=XDG_RUNTIME_DIR=/tmp
Environment=DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket
Environment=DBUS_SESSION_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket
WatchdogSec=1800s
TimeoutStartSec=900
TimeoutStopSec=600s
EOF
        $BB cat <<'EOF' > /run/nac-etc-systemd/ovip-sys-hmi-uifwksurfacemanager.service.d/zz-nac-stock-wayland.conf
[Unit]
After=nac-prepare.service dbus.service wayland.service ovip-core-ssw-display-manager.service ovip-sys-hmi-uifwkmasterprocess.service
[Service]
Environment=QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1
Environment=QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework
Environment=HOME=/home/root
Environment=XDG_RUNTIME_DIR=/tmp
Environment=DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket
Environment=DBUS_SESSION_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket
WatchdogSec=1800s
TimeoutStartSec=900
TimeoutStopSec=600s
EOF
        # Carousel apps get a TCG-sized watchdog/start/stop budget too: their
        # stock start timeout aborts them (`status=6/ABRT`) while Mesa softpipe
        # is still compiling shaders on the four TCG vCPUs.
        $BB cat <<'EOF' > /run/nac-etc-systemd/ovip-sys-media-app.service.d/zz-nac-stock-wayland.conf
[Unit]
Wants=media-audiomanager.service mms.service nac-native-jukebox.service
After=media-audiomanager.service mms.service
[Service]
WatchdogSec=0
TimeoutStartSec=900
TimeoutStopSec=600s
EOF
        $BB cat <<'EOF' > /run/nac-etc-systemd/ovip-sys-veh-drive-app.service.d/zz-nac-stock-wayland.conf
[Service]
WatchdogSec=0
TimeoutStartSec=900
TimeoutStopSec=600s
EOF
        $BB cat <<'EOF' > /run/nac-etc-systemd/ovip-sys-conn-phone-app.service.d/zz-nac-stock-wayland.conf
[Service]
WatchdogSec=0
TimeoutStartSec=900
TimeoutStopSec=600s
EOF
        $BB cat <<'EOF' > /run/nac-etc-systemd/ovip-sys-conn-internet-app.service.d/zz-nac-stock-wayland.conf
[Service]
WatchdogSec=0
TimeoutStartSec=900
TimeoutStopSec=600s
EOF
        $BB cat <<'EOF' > /run/nac-etc-systemd/nac-broker.service.d/zz-nac-stock-carousel.conf
[Service]
Environment=NAC_STOCK_FOREGROUND=1
ExecStartPost=/bin/sh /run/nac-full/stock-home.sh
EOF
        # Sample scanout metadata only after the report. Never hold its
        # completion marker or inject input into the no-click controls.
        $BB cat <<'EOF' > /run/nac-etc-systemd/nac-report.service.d/zz-nac-fb-watch.conf
[Unit]
Wants=nac-fb-watch.service
EOF
        $BB cat <<'EOF' > /run/nac-etc-systemd/nac-fb-watch.service
[Unit]
DefaultDependencies=no
After=nac-report.service
[Service]
Type=simple
StandardOutput=tty
TTYPath=/dev/console
ExecStart=/bin/sh /run/nac-full/stock-home.sh observe
EOF
        # Keep a writer open across presses so the stock QSocketNotifier
        # cannot spin on EOF. Never replace a kernel-provided device.
        $BB cat <<'EOF' > /run/nac-etc-systemd/nac-vuc-key.service
[Unit]
DefaultDependencies=no
After=nac-prepare.service
ConditionPathExists=!/dev/vuc_key
[Service]
Type=simple
ExecStartPre=/usr/bin/mkfifo -m 0600 /dev/vuc_key
ExecStart=/bin/sh -c 'exec 9<>/dev/vuc_key; while :; do /bin/sleep 3600; done'
EOF
        echo "NAC_FULLOS_STAGE_STOCK_WAYLAND dropins=22"
        # Evidence line: which of the six app units actually have the
        # Mesa/wayland client drop-in on the staged /etc overlay. A run log
        # without them is the only way to tell an env regression apart from a
        # genuine in-process SIGSEGV (see tools/build_gal_shim_overlay.py,
        # HMI_APP_UNITS).
        for app in ovip-sys-hmi-settings ovip-sys-media-app \
                   ovip-sys-veh-drive-app ovip-sys-conn-phone-app \
                   ovip-sys-conn-internet-app ovip-sys-veh-climate; do
            rel=$app.service.d/zz-mesa-wayland.conf
            if test -f "/run/nac-etc-systemd/$rel"; then
                echo "NAC_STOCK_MESA_DROPIN unit=$app.service present=1"
            elif test -f "/tmp/nac/$rel"; then
                echo "NAC_STOCK_MESA_DROPIN unit=$app.service present=gal-shim-cpio"
            else
                echo "NAC_STOCK_MESA_DROPIN unit=$app.service present=0"
            fi
        done
NAC_STAGE_STOCK_DROPINS
    fi

    echo "NAC_FULLOS_STAGE_ETC overlay=1 dirs=$($BB ls -d /run/nac-etc-systemd/*.d 2>/dev/null | $BB wc -l | $BB tr -d ' ')"
    if $BB test -f /run/nac-etc-systemd/ovip-sys-hmi-uifwkappprocess.service.d/zz-nac-qemu.conf; then
        echo "NAC_FULLOS_STAGE_ETC hmi_dropin=1"
    else
        echo "NAC_FULLOS_STAGE_ETC hmi_dropin=0"
    fi

    # Promote lower-priority stock definitions only when no /etc override of
    # the same name exists, so recovery in vendor-only units is filtered too.
    #
    # Speed: /usr/lib/systemd/system and /lib/systemd/system are symlinks to
    # /etc/systemd/system (455 files), and the RAM copy carries the same 455
    # units plus drop-ins. The original per-file `$BB test` / `$BB grep` /
    # `$BB awk` loops spawned ~4,300 dynamically linked processes under ARM
    # TCG (~45 s of every cold boot). Run the whole filter in ONE full-rootfs
    # busybox shell: `[`/`test` are shell builtins, and one recursive grep +
    # a single recursive grep over the RAM tree replace the per-file spawns.
    $BB sh <<'NAC_STAGE_FILTER' || exit 1
set -u
BB=${BB:-}
# 1. Promote recovery-carrying vendor-only units. Resolve each vendor path so
#    the stock /lib and /usr/lib symlinks into /etc are scanned only once.
seen=""
for vendor in /mnt/root/usr/lib/systemd/system /mnt/root/lib/systemd/system; do
    test -d "$vendor" || continue
    real=$(cd "$vendor" 2>/dev/null && pwd -P) || continue
    case " $seen " in *" $real "*) continue ;; esac
    seen="$seen $real"
    matches=$($BB grep -rl '^[[:space:]]*OnFailure[[:space:]]*=.*recovery@' "$real" 2>/dev/null) || matches=""
    test -n "$matches" || continue
    while IFS= read -r source; do
        test -n "$source" || continue
        test -f "$source" || continue
        test -L "$source" && continue
        case "$source" in
            "$real"/*.d/*.conf) ;;
            "$real"/*/*) continue ;;
            "$real"/*) ;;
            *) continue ;;
        esac
        relative=${source#"$real"/}
        destination=/run/nac-etc-systemd/$relative
        if test ! -e "$destination" && test ! -L "$destination"; then
            test -d "${destination%/*}" || $BB mkdir -p "${destination%/*}" || exit 1
            $BB cp "$source" "$destination" || exit 1
        fi
    done <<EOF
$matches
EOF
done

# 2. systemd 204 does not reliably clear OnFailure via a drop-in. Filter
#    unavailable recovery jobs from RAM unit files and their drop-ins before
#    systemd loads them; keep unrelated handlers and all service failures.
stage_root=/run/nac-etc-systemd/
matches=$($BB grep -rl '^[[:space:]]*OnFailure[[:space:]]*=.*recovery@' "${stage_root%/}" 2>/dev/null) || matches=""
test -n "$matches" || exit 0
batch=
first_unit=
set --
while IFS= read -r candidate; do
    test -n "$candidate" || continue
    # Match the original glob scope: top-level units and *.d/*.conf drop-ins
    # only (never cgroups/, .wants symlinks or other subdirectories).
    case "$candidate" in
        "$stage_root"*.d/*.conf) ;;
        "$stage_root"*/*) continue ;;
        "$stage_root"*)
            if test -n "$first_unit"; then
                batch=${stage_root}.nac-recovery-$$
            fi
            first_unit=$candidate ;;
        *) continue ;;
    esac
    set -- "$@" "$candidate"
done <<EOF
$matches
EOF
test "$#" -gt 0 || exit 0
# Run awk once across the selected units. Close each output before opening
# the next, including for units consisting solely of a removed directive.
# The stock tree has 110 top-level matches. Stage them under their
# original names so one mv can install them all. Drop-ins stay separate.
if test -n "$batch"; then
    $BB mkdir "$batch" || exit 1
fi
if ! $BB awk -v root="$stage_root" -v batch="$batch" '
        FNR == 1 {
            if (out != "") close(out)
            name = substr(FILENAME, length(root) + 1)
            out = FILENAME ".tmp"
            if (batch != "" && !index(name, "/")) out = batch "/" name
            printf "%s", "" > out
        }
        /^[[:space:]]*OnFailure[[:space:]]*=/ {
            original = $0
            sub(/^[^=]*=/, "", $0)
            n = split($0, words, /[[:space:]]+/)
            keep = ""; removed = 0
            for (i = 1; i <= n; i++) {
                if (words[i] ~ /^(conn_)?recovery@[^[:space:]]*$/) removed = 1
                else if (words[i] != "") keep = keep " " words[i]
            }
            if (removed) {
                if (keep != "") print "OnFailure=" substr(keep, 2) > out
                next
            }
            $0 = original
        }
        { print > out }
    ' "$@"; then
    echo "NAC_FULLOS_STAGE_RECOVERY_FAIL file=batch"
    exit 1
fi
if test -n "$batch"; then
    $BB mv "$batch"/* "$stage_root" || {
        echo "NAC_FULLOS_STAGE_RECOVERY_FAIL file=batch"
        exit 1
    }
    $BB rmdir "$batch" || exit 1
fi
for ram_unit do
    case "${ram_unit#"$stage_root"}" in
        */*) ;;
        *) test -z "$batch" || continue ;;
    esac
    $BB mv "$ram_unit.tmp" "$ram_unit" || {
        echo "NAC_FULLOS_STAGE_RECOVERY_FAIL file=$ram_unit"
        exit 1
    }
done
NAC_STAGE_FILTER
    echo "NAC_FULLOS_STAGE_RECOVERY filtered=1"

    # Masks: replace the stock file with the systemd mask idiom. The list lives
    # outside the copied tree because a mask must remove, not merge.
    if $BB test -r /nac-full/mask.list; then
        # One full-rootfs busybox shell: the initramfs has no `[` applet, and
        # the old per-unit `$BB test`/`$BB rm`/`$BB ln` forks cost TCG time
        # for every mask.list entry. Same /dev/null symlink idiom.
        $BB sh <<'NAC_STAGE_MASKS'
BB=${BB:-/mnt/root/bin/busybox}
while IFS= read -r line; do
    case "$line" in
        '' | '#'*) continue ;;
    esac
    set -- $line
    unit=$1
    test -n "$unit" || continue
    # As for the individual masks below, -f replaces the unit in one
    # invocation and -n prevents following a link to a directory.
    if ! $BB ln -sfn /dev/null "/run/nac-etc-systemd/$unit" 2>/dev/null; then
        echo "NAC_FULLOS_STAGE_MASK_FAIL unit=$unit"
    fi
done < /nac-full/mask.list
NAC_STAGE_MASKS
    fi
    echo "NAC_FULLOS_STAGE_MASKS applied=1"

    # Interactive TCG only: allow normal activation, but don't spin on missing
    # hardware and don't let the stock crash reporter compress a core dump.
    # The initramfs busybox is minimal: `printf` is NOT symlinked into PATH (see
    # the header of this file), so a bare `printf` printed "printf: not found"
    # twice and the redirection still created an EMPTY drop-in, which is why
    # Restart=no never applied and connman/bluetooth kept restart-storming.
    # Every applet must be called as an applet of the full rootfs busybox.
    #
    # Restart=no is NOT enough for units that stock D-Bus activation and
    # `Wants=` re-trigger: nac-headed-v5 still logged 8x connman.service and 7x
    # bluetooth.service starts. Only a mask (a unit file that cannot start) ends
    # the loop.
    if $BB grep -qw 'nac[.]interactive=1' /proc/cmdline; then
        # The stock crash reporter starts wd_trigger@<pid>.service for every
        # aborting process (sem_cfg's `timeout -s SIGABRT`, the harness helper)
        # and each one compresses a 68-100 MB core. Masking a template covers
        # every @<pid> instance and cannot be overwritten at runtime.
        $BB ln -sfn /dev/null /run/nac-etc-systemd/wd_trigger@.service
        # connman.service: the connection stack in this lane is owned by
        # services.d/40-nav-internet.sh, which spawns /usr/sbin/connmand -n -r
        # itself (NAC_MOCK_NET_CONNMAN=1, started by nac-mock-net.service), so
        # masking the stock unit keeps net.connman and kills only the 8x storm.
        $BB rm -f /run/nac-etc-systemd/connman.service
        $BB ln -sfn /dev/null /run/nac-etc-systemd/connman.service
        # bluetooth.service runs Continental's CSR Synergy stack on a UART that
        # only exists when the run script hands the guest a HCI responder. That
        # lane is signalled as nac.bt_hci=1 on the kernel cmdline (added by
        # run-native-qemu.sh next to nac.interactive=1), so keep the stock unit
        # exactly when the chip is emulated.
        if $BB grep -qw 'nac[.]bt_hci=1' /proc/cmdline; then
            echo 'NAC_FULLOS_STAGE_INTERACTIVE bt=stock reason=bt_hci-on-cmdline'
        else
            $BB rm -f /run/nac-etc-systemd/bluetooth.service
            $BB ln -sfn /dev/null /run/nac-etc-systemd/bluetooth.service
            echo 'NAC_FULLOS_STAGE_INTERACTIVE bt=masked reason=no-bt_hci'
        fi
        # Kernel variable policy. prepare.sh writes core_pattern=/dev/null from
        # nac-prepare.service, but systemd-sysctl ("Apply Kernel Variables",
        # systemd 204) starts AFTER it in the same transaction and re-applied
        # the stock crash compressor: sem_cfg's 34.8 MB core then took ~86 s to
        # package. systemd-sysctl reads *.conf from /etc, /run and /usr/lib
        # /sysctl.d ordered by file name, and the initramfs /run is moved to the
        # new root before switch_root, so a 99- file here wins without writing
        # the read-only stock rootfs.
        $BB mkdir -p /run/sysctl.d
        $BB printf 'kernel.core_pattern = /dev/null\n' > /run/sysctl.d/99-nac-interactive.conf
        echo "NAC_FULLOS_STAGE_INTERACTIVE masked=wd_trigger@.service,connman.service sysctl_core=$($BB cat /run/sysctl.d/99-nac-interactive.conf 2>/dev/null)"
    fi

    # Headless stock-UI: suppress the stock crash-dump compressor (sem_cfg and
    # MediaApp SIGABRTs each spent ~44 s compressing a 34-170 MB core under
    # TCG, 2026-12-22 slot-1 logs). The hardware-only connman/bluetooth units
    # also restart-storm forever in this lane: the mock connection hook owns
    # net.connman (no stock connman hardware) and there is no HCI responder
    # unless nac.bt_hci=1. Each restart printed ~10 console lines; 1881 such
    # lines were measured in one Slot-1 boot (the serial console is the boot
    # bottleneck under TCG). Mask them exactly like the interactive branch;
    # wd_trigger@ stays stock because core_pattern already discards cores.
    if $BB grep -qw 'nac[.]core_null=1' /proc/cmdline; then
        $BB mkdir -p /run/sysctl.d
        $BB printf 'kernel.core_pattern = /dev/null\n' > /run/sysctl.d/99-nac-interactive.conf
        $BB rm -f /run/nac-etc-systemd/connman.service
        $BB ln -sfn /dev/null /run/nac-etc-systemd/connman.service
        if $BB grep -qw 'nac[.]bt_hci=1' /proc/cmdline; then
            echo 'NAC_FULLOS_STAGE_CORE_POLICY bt=stock reason=bt_hci-on-cmdline'
        else
            $BB rm -f /run/nac-etc-systemd/bluetooth.service
            $BB ln -sfn /dev/null /run/nac-etc-systemd/bluetooth.service
            echo 'NAC_FULLOS_STAGE_CORE_POLICY bt=masked reason=no-bt_hci'
        fi
        echo "NAC_FULLOS_STAGE_CORE_POLICY core=null token=core_null"
    fi

    # Opt-in radio D-Bus mock: brsCore (brs-amfmcore.service) requires
    # avDiranaBoot.exe pipes (/run/audio/dirana_boot*.pipe), Dirana3/TEF tuner
    # I2C/SPI (/run/audio/avI2cD3Hs, /dev/spidev2.1) and never calls
    # sd_notify("READY=1") in CLifeCycleMgr::transitionFinished without them.
    # Mask the hardware-only unit only when the mock owns its D-Bus names.
    if $BB grep -qw 'nac[.]radio_mock=1' /proc/cmdline || $BB test -e /nac-full/with-radio-mock; then
        $BB mkdir -p /run/nac-full 2>/dev/null
        : > /run/nac-full/with-radio-mock
        $BB rm -f /run/nac-etc-systemd/brs-amfmcore.service
        $BB ln -sfn /dev/null /run/nac-etc-systemd/brs-amfmcore.service
        # Optional RadioApp: shipped unit is Type=notify, WatchdogSec=120s,
        # TimeoutSec=120s, ExecStart=RadioApp -platform wayland. Give it the
        # same Mesa/Wayland client env and TCG start budget as the carousel
        # apps, and order it after the mock owns the brsCore D-Bus names.
        # Default non-mock boots never enter this block.
        $BB mkdir -p /run/nac-etc-systemd/ovip-sys-radio-app.service.d
        $BB cat <<'EOF' > /run/nac-etc-systemd/ovip-sys-radio-app.service.d/zz-nac-stock-radio-tcg.conf
[Unit]
Wants=nac-mock-radio.service nac-broker.service ovip-sys-hmi-uifwkappprocess.service
After=nac-mock-radio.service wayland.service ovip-sys-hmi-uifwkmasterprocess.service ovip-sys-hmi-uifwkappprocess.service nac-broker.service
[Service]
WatchdogSec=0
TimeoutStartSec=900
TimeoutStopSec=600s
Environment=QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1
Environment=DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket
Environment=DBUS_SESSION_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket
StandardOutput=journal+console
StandardError=journal+console
EOF
        if ! $BB test -f /run/nac-etc-systemd/ovip-sys-radio-app.service.d/zz-mesa-wayland.conf; then
            $BB cat <<'EOF' > /run/nac-etc-systemd/ovip-sys-radio-app.service.d/zz-mesa-wayland.conf
[Unit]
Wants=ovip-sys-hmi-uifwksurfacemanager.service
After=wayland.service ovip-sys-hmi-uifwksurfacemanager.service
[Service]
Environment=EGL_PLATFORM=wayland
Environment=LIBGL_ALWAYS_SOFTWARE=1
Environment=GALLIUM_DRIVER=softpipe
Environment=LIBGL_DRIVERS_PATH=/tmp/nac/mesa/dri
Environment=LD_LIBRARY_PATH=/tmp/nac-mesa-client
Environment=LD_PRELOAD=/tmp/nac/libNacWaylandEgl.so
Environment=QSG_RENDER_LOOP=basic
Environment=LP_NUM_THREADS=1
EOF
        fi
        echo "NAC_FULLOS_STAGE_RADIO_MOCK enabled=1 brs_amfmcore=masked radio_app=optional"
    fi

    # Navigation stack activation (default on when --nav-map is attached, or
    # explicitly via NAC_STOCK_NAV_START=1). Give the four shipped units
    # TCG-sized startup/watchdog budgets and order them after nac-nav-map and
    # nac-mock-nav without editing any shipped unit, ExecStart or binary bytes.
    if $BB grep -qw 'nac[.]nav_start=1' /proc/cmdline || $BB test -e /nac-full/with-nav-start; then
        $BB mkdir -p /run/nac-full 2>/dev/null
        : > /run/nac-full/with-nav-start
        $BB mkdir -p \
            /run/nac-etc-systemd/navkit.service.d \
            /run/nac-etc-systemd/genkit.service.d \
            /run/nac-etc-systemd/positioning-app.service.d \
            /run/nac-etc-systemd/navapp.service.d 2>/dev/null
        $BB sh <<'NAC_STAGE_NAV_START'
BB=
cat() {
    while IFS= read -r _cat_line; do
        echo "$_cat_line"
    done
    return 0
}
        $BB cat <<'EOF' > /run/nac-etc-systemd/navkit.service.d/zz-nac-stock-nav.conf
[Unit]
Wants=nac-nav-map.service nac-mock-nav.service
After=nac-prepare.service dbus.service nac-nav-map.service nac-mock-nav.service
[Service]
WatchdogSec=0
TimeoutStartSec=900
TimeoutStopSec=600s
RestartSec=5s
StandardOutput=journal
StandardError=journal
EOF
        if $BB test -f /nac-full/helpers/libNacNavHolderBind.so; then
            $BB cat <<'EOF' >> /run/nac-etc-systemd/navkit.service.d/zz-nac-stock-nav.conf
Environment=LD_PRELOAD=/tmp/nac/libNacNavHolderBind.so
Environment=NAC_NAV_HOLDER_BIND=1
Environment=NAC_NAV_HOLDER_FDWATCH=1
EOF
            echo "NAC_FULLOS_STAGE_NAV_HOLDER enabled=1 unit=navkit.service"
        fi
        $BB cat <<'EOF' > /run/nac-etc-systemd/genkit.service.d/zz-nac-stock-nav.conf
[Unit]
Wants=nac-nav-map.service nac-mock-nav.service navkit.service
After=nac-prepare.service dbus.service nac-nav-map.service nac-mock-nav.service navkit.service
[Service]
WatchdogSec=0
TimeoutSec=900s
TimeoutStartSec=900
TimeoutStopSec=600s
RestartSec=10s
Environment=DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket
Environment=DBUS_SESSION_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket
StandardOutput=journal
StandardError=journal
EOF
        $BB cat <<'EOF' > /run/nac-etc-systemd/positioning-app.service.d/zz-nac-stock-nav.conf
[Unit]
Wants=nac-nav-map.service nac-mock-nav.service
After=nac-prepare.service dbus.service nac-nav-map.service nac-mock-nav.service
[Service]
WatchdogSec=0
TimeoutStartSec=900
TimeoutStopSec=600s
RestartSec=5s
StandardOutput=journal
StandardError=journal
EOF
        $BB cat <<'EOF' > /run/nac-etc-systemd/navapp.service.d/zz-nac-stock-nav.conf
[Unit]
Wants=nac-nav-map.service nac-mock-nav.service
After=nac-prepare.service dbus.service wayland.service ovip-sys-hmi-uifwkmasterprocess.service ovip-sys-hmi-uifwksurfacemanager.service nac-nav-map.service nac-mock-nav.service genkit.service
[Service]
WatchdogSec=0
TimeoutStartSec=900
TimeoutStopSec=600s
RestartSec=10s
Environment=DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket
Environment=DBUS_SESSION_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket
StandardOutput=journal
StandardError=journal
EOF
NAC_STAGE_NAV_START
        # GenKit links libEGL/libGLESv2/libwayland-client/libMapViewer2 without
        # matching the Qt-oriented markers in build_gal_shim_overlay.py, so it
        # never received zz-mesa-wayland.conf. Also emit navapp's drop-in if
        # absent (e.g. shallow asset checkouts without etc/systemd units).
        for _nav_wl_unit in genkit.service navapp.service; do
            if ! $BB test -f "/run/nac-etc-systemd/${_nav_wl_unit}.d/zz-mesa-wayland.conf"; then
                $BB cat <<'EOF' > "/run/nac-etc-systemd/${_nav_wl_unit}.d/zz-mesa-wayland.conf"
[Unit]
Wants=ovip-sys-hmi-uifwksurfacemanager.service
After=wayland.service ovip-sys-hmi-uifwksurfacemanager.service
[Service]
Environment=EGL_PLATFORM=wayland
Environment=LIBGL_ALWAYS_SOFTWARE=1
Environment=GALLIUM_DRIVER=softpipe
Environment=LIBGL_DRIVERS_PATH=/tmp/nac/mesa/dri
Environment=LD_LIBRARY_PATH=/tmp/nac-mesa-client
Environment=LD_PRELOAD=/tmp/nac/libNacWaylandEgl.so
Environment=QSG_RENDER_LOOP=basic
Environment=LP_NUM_THREADS=1
EOF
            fi
        done
        echo "NAC_FULLOS_STAGE_NAV_START enabled=1 dropins=6"
    fi

    if $BB test -e /nac-full/with-light-no-nav; then
        for _light_nav_unit in navapp.service navkit.service; do
            $BB rm -f "/run/nac-etc-systemd/$_light_nav_unit"
            $BB ln -s /dev/null "/run/nac-etc-systemd/$_light_nav_unit"
        done
    fi

    # Suppress D-Bus/NSM auto-activation too. Keep the master, internal
    # application, Settings fallback, Wayland and status providers intact.
    if $BB test -e /nac-full/with-fast-cold; then
        for unit in ovip-sys-media-app ovip-sys-radio-app ovip-sys-veh-drive-app \
                ovip-sys-conn-phone-app ovip-sys-conn-internet-app \
                ovip-sys-veh-climate ovip-sys-conn-carplayapplication; do
            $BB ln -sfn /dev/null "/run/nac-etc-systemd/$unit.service" || exit 1
        done
        # Overlap master startup with audio. UIAP still waits for both,
        # preserving its synchronous AudioConfig dependency.
        master_conf=/run/nac-etc-systemd/ovip-sys-hmi-uifwkmasterprocess.service.d/zz-nac-stock-wayland.conf
        $BB grep -vxF 'After=ovip-core-audio-system-adapter.service' "$master_conf" > "$master_conf.tmp" &&
            $BB mv "$master_conf.tmp" "$master_conf" || exit 1
        echo NAC_FAST_COLD_MASKS=applied
    fi

    # Opt-in engineering menu: avoid waiting on ~50 slow/missing units in
    # unfocussed.target when launching SEMApplication.
    if $BB test -e /nac-full/with-eng-menu; then
        sem_unit=/run/nac-etc-systemd/ovip-sys-spy-semapplication.service
        if $BB test -f "$sem_unit"; then
            $BB grep -vxF 'After=unfocussed.target' "$sem_unit" > "$sem_unit.tmp" &&
                $BB mv "$sem_unit.tmp" "$sem_unit" || exit 1
            echo "NAC_ENG_MENU_STAGE semapplication=unfocussed_stripped"
        fi
    fi

    $BB sh /nac-full/scripts/compat-stage.sh || echo "NAC_COMPAT stage=failed"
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

# /tmp is moved into the new root right after this script.
$BB mkdir -p /tmp/nac 2>/dev/null
# Stage display data before the helper libraries so current W2-W4 and stream
# helpers override the older prebuilt display copies with one helper copy.
display_payload=0
display_reason=no-payload
if $BB test -d /nac; then
    if $BB test "${NAC_FULLOS_WITH_DISPLAY:-0}" = "1" || $BB test -e /nac-full/with-display; then
        display_payload=1
        $BB cp -a /nac/. /tmp/nac/ 2>/dev/null
    else
        display_reason=not-requested
    fi
fi
if $BB test -d /nac-full/helpers; then
    $BB cp -a /nac-full/helpers/. /tmp/nac/ 2>/dev/null
    echo "NAC_FULLOS_STAGE_HELPERS installed=1 path=/tmp/nac"
else
    echo "NAC_FULLOS_STAGE_HELPERS installed=0 reason=no-/nac-full/helpers"
fi
# Shipped wayland.service runs as User=graphic.
$BB chmod 0755 /tmp/nac 2>/dev/null
if $BB test "$display_payload" = 1; then
    echo "NAC_FULLOS_STAGE_DISPLAY payload=1 path=/tmp/nac"
else
    echo "NAC_FULLOS_STAGE_DISPLAY payload=0 reason=$display_reason"
fi

# Software-compose selection marker for the display unit conditions. The
# initramfs /run is moved into the new root, so this survives switch_root.
if $BB test "$stock_gal" = 1; then
    # Either packed tree can supply a bridge even without the fb0 append.
    $BB rm -f /tmp/nac/libNacStreamBridge.so || exit 1
    # Enable the PCL DateTimeDisp + CExtTemperature telecoding fixture so
    # SettingsSharedMemory::getDateTimeDisp() is TRUE and the stock TimeGroup /
    # OutsideTemperatureGroup render clock and outside temperature.
    : > /run/nac-full/with-datetimedisp
    echo "NAC_FULLOS_STAGE_COMPOSE=stock-wayland gal=1 datetimedisp=1"
elif $BB test -e /nac-full/with-display; then
    : > /run/nac-software-compose
    echo "NAC_FULLOS_STAGE_COMPOSE=software marker=/run/nac-software-compose"
else
    echo "NAC_FULLOS_STAGE_COMPOSE=stock-wayland"
fi

echo "NAC_FULLOS_STAGE_READY"
IFS=' ' read -r stage_end _uptime_rest 2>/dev/null </proc/uptime || stage_end=unknown
echo "NAC_FULLOS_STAGE_DONE uptime=$stage_end"
exit 0
