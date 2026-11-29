#!/bin/sh
# stock-sidecar.sh --- stock-systemd lane sidecar (S2-S3 of the boot plan).
#
# Started out of band by tools/qemu_rt3.py (--stock-init, --sidecar-systemd by
# default) inside the stock rootfs. It does NOT replace systemd: systemd stays
# PID 1 and keeps owning its units and the system journal. The sidecar only
# observes, and starts a private copy of the parts of the HMI stack that the
# failed stock units never managed to start.
#
# Stages (each bounded, each non-fatal):
#   0  wait for the stock initramfs init's switch_root hand-off (the initramfs
#      shell is not allowed to touch the rootfs: nothing is mounted there yet).
#   1  private tmpfs state dir; record the display-services order.
#   2  galcore fast-fail policy (opt-in NAC_RT_GALCORE_POLICY=skip): the stock
#      wayland.service ExecStartPre polls /dev/galcore for 50 s and both
#      wayland.service and ovip-core-ssw-window-manager.service then abort with
#      a crashDump ~110 s into the boot
#      (firmware/w4-44.07.33.32/emulator/boot-full.log). skip mode stops those
#      two units and gives them Restart=no drop-ins in the disposable
#      snapshot's /run only, then logs the fast-fail marker NAC_RT_GALCORE_POLICY=skip.
#   3  systemd catch-up (systemd-catchup.sh): bounded, read-only poll of
#      `systemctl is-system-running` + per-unit is-active + impossible paths.
#   4  sidecar display/HMI stack: hmi-start.sh (private D-Bus system bus,
#      /var /Data /media tmpfs, logger), software-display.sh (Xvfb + Mesa
#      softpipe), DisplayConfigurationService -> DispMgrDaemon ->
#      SurfaceManager in that order, then the stock HMI binary on that Xvfb
#      through /nac/libNacStreamBridge.so.
#   5  markers and NAC_STOCK_SUMMARY.
#
# PIXELS: /dev/galcore, /dev/fb0, /usr/bin/winston and the stock wayland HMI
# cannot exist under QEMU -M sabrelite (no display device; the rootfs' only
# EGL/GLES is Vivante; its only compositor needs /dev/galcore). Stock graphics
# are therefore impossible in this lane: every pixel on the host comes from the
# sidecar's Xvfb + Mesa softpipe HMI. See notes/REALTIME-EMU.md, "Stock-systemd
# lane".
#
# SAFETY: systemd-owned files are never edited; the only writes outside the
# sidecar's own tmpfs are /run/systemd/system/<unit>.d/50-nac-stock-rt.conf
# drop-ins, in the snapshot guests' tmpfs. Firmware artifacts are read-only
# inputs; NAND/eMMC/SWL content, bootloader and OCOTP are never touched.
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export LANG=C LC_ALL=C
ulimit -c 0 2>/dev/null || true   # the stock watchdog aborts with a core dump otherwise

resume=${NAC_STOCK_RESUME:-0}
if [ ! -r /nac/hmi-start.sh ] && [ -r /tmp/nac/hmi-start.sh ]; then
    NAC=/tmp/nac
else
    NAC=/nac
fi
conf=/nac-stock/stock-sidecar.conf
[ -r "$conf" ] || conf=$NAC/stock-sidecar.conf
if [ -r "$conf" ]; then
    . "$conf"
    echo "NAC_STOCK_SIDECAR_CONF ${conf}"
else
    echo "NAC_STOCK_SIDECAR_CONF_MISSING ${conf}"
fi

state_dir=${NAC_STOCK_STATE_DIR:-/tmp/nac-stock}
hmi_wait=${NAC_STOCK_HMI_WAIT:-420}
catchup_deadline=${NAC_STOCK_CATCHUP_SECONDS:-900}
poll_timeout=900        # hand-off wait, 1 s per attempt
galcore_policy=${NAC_RT_GALCORE_POLICY:-observe}
case "$galcore_policy" in
    skip | observe) ;;
    *) echo "NAC_STOCK_GALCORE_POLICY_UNKNOWN value=${galcore_policy} (observe used)"
       galcore_policy=observe ;;
esac

# ---------------------------------------------------------------- markers/count
# Every failed stage is reported once with a marker (NAC_STOCK_FAIL) and counted
# in `failed`, so the final NAC_STOCK_SUMMARY line is exactly the number of
# failures printed above it - sidecar stages and subsystems, never stock units.
failed=0
fail_stage() {
    name=$1
    detail=$2
    failed=$((failed + 1))
    echo "NAC_STOCK_FAIL stage=${name} detail=${detail}"
    echo "NAC_STOCK_SIDECAR_STAGE stage=${name} status=failed"
}
stage_done_file() {
    echo "$state_dir/done.$1"
}
stage_done() {
    echo "done" >"$(stage_done_file "$1")" 2>/dev/null
    echo "NAC_STOCK_SIDECAR_STAGE stage=$1 status=done"
}
stage_was_done() {
    [ -f "$(stage_done_file "$1")" ]
}

head_line() {
    while IFS= read -r line; do printf '%s\n' "$line"; break; done
}

echo "NAC_STOCK_SIDECAR_BEGIN pid=$$ nac=${NAC} resume=${resume}" \
     "galcore=${galcore_policy}" \
     "display_order=${NAC_STOCK_DISPLAY_ORDER:-?}" \
     "stock_graphics=impossible sidecar_pixels=1"

# ---------------------------------------------------------------- 0. initramfs
# The stock initramfs init logs "[init] Switching root (init:/sbin/init)" right
# before its final switch_root + exec; until then the rootfs is not mounted in
# this namespace, so anything this script wrote would land in the initramfs
# tmpfs and vanish. The wait is a plain sleep loop on that one line.
if stage_was_done initrd; then
    echo "NAC_STOCK_INITRD_HANDOFF resume=1 (already observed)"
else
    handoff=0
    i=0
    while [ "$i" -lt "$poll_timeout" ]; do
        if dmesg 2>/dev/null | grep -a -q 'Switching root (init:/sbin/init)'; then
            handoff=1
            break
        fi
        i=$((i + 1))
        sleep 1
    done
    echo "NAC_STOCK_INITRD_HANDOFF found=${handoff} waited=${i}s"
    if [ "$handoff" = 1 ]; then
        stage_done initrd
    else
        fail_stage initrd "no switch_root hand-off line after ${poll_timeout}s"
    fi
fi

# ---------------------------------------------------------------- 1. private fs
# A sidecar session whose serial data was lost can be re-attached with
# NAC_STOCK_RESUME=1: the private state dir exists exactly once per boot, so the
# stages that ran under the first session are NOT repeated (the display stack
# then holds the bus names and re-running hmi-start.sh would fight it).
# A re-attach only skips stages when the first session's tmpfs is still there;
# without it (or with resume=0) every stage runs again.
mkdir -p "$state_dir" 2>/dev/null
if mount | grep -q -e " $state_dir " 2>/dev/null; then
    echo "NAC_STOCK_TMPFS path=${state_dir} already_mounted=1"
else
    mount -t tmpfs -o mode=0755 tmpfs "$state_dir" 2>/dev/null
    rc=$?
    echo "NAC_STOCK_TMPFS path=${state_dir} mounted=$([ "$rc" = 0 ] && echo 1 || echo 0)"
fi

# ------------------------------------------------- 2. galcore fast-fail policy
if stage_was_done galcore; then
    echo "NAC_STOCK_GALCORE_POLICY resume=1 (policy already applied)"
    if [ "$galcore_policy" = skip ]; then
        echo "NAC_RT_GALCORE_POLICY=skip"
    fi
else
    # A marker in the guest's own state dir: a later tool that sees the stock
    # display units failed can read WHY they were not allowed to poll.
    echo "galcore=${galcore_policy} reason=no-device-under-qemu time=$(date 2>/dev/null)" \
        >"$state_dir/galcore.policy" 2>/dev/null
    if [ "$galcore_policy" = skip ]; then
        mkdir -p /run/systemd/system
        for unit in ovip-core-ssw-window-manager.service wayland.service; do
            drop=/run/systemd/system/$unit.d
            mkdir -p "$drop"
            # Restart=no overrides the stock drop-in's Restart= (the stock units
            # themselves are only read). tmpfs only: the rootfs is read-only in
            # this boot.
            printf '[Service]\nRestart=no\n' >"$drop/50-nac-stock-rt.conf"
            echo "NAC_STOCK_GALCORE_DROPIN unit=${unit} path=${drop}/50-nac-stock-rt.conf"
            /usr/bin/systemctl stop "$unit" >/dev/null 2>&1
            echo "NAC_STOCK_GALCORE_STOP unit=${unit} rc=$?"
        done
        # The deterministic fast-fail policy marker the host/docs key on.
        echo "NAC_RT_GALCORE_POLICY=skip"
    else
        # observe: report what the stock boot did about /dev/galcore, change nothing.
        for unit in wayland.service ovip-core-ssw-window-manager.service; do
            active=$(/usr/bin/systemctl is-active "$unit" 2>/dev/null | head_line)
            echo "NAC_STOCK_GALCORE_OBSERVE unit=${unit} active=${active:-unknown}"
        done
    fi
    stage_done galcore
fi

# ------------------------------------------------------- 3. stock boot catch-up
if stage_was_done catchup; then
    echo "NAC_STOCK_SIDECAR_STAGE stage=catchup status=resumed"
else
    # systemd-catchup.sh prints its own NAC_STOCK_CATCHUP_* markers (the
    # emitted sidecar contract: CATCHUP_BEGIN/STATE, UNIT) on the same console.
    sh "$NAC/systemd-catchup.sh" "$catchup_deadline" 2>&1
    rc=$?
    if [ "$rc" -ne 0 ]; then
        fail_stage catchup "systemd-catchup.sh rc=${rc}"
    else
        echo "NAC_STOCK_SIDECAR_STAGE stage=catchup status=ran"
        stage_done catchup
    fi
fi

# ---------------------------------------------- 4a. private bus + display stack
bus_up=0
if [ -e /run/system_bus_socket ] || [ -e /run/dbus/system_bus_socket ]; then
    bus_up=1
    echo NAC_STOCK_BUS_CATCHUP found=1
fi
if [ "$resume" = 1 ] && [ "$bus_up" = 1 ] && [ -d "$state_dir" ] &&
    ls "$state_dir"/*.pid >/dev/null 2>&1; then
    echo "NAC_STOCK_STACK_RESUME bus=present pids=$(ls "$state_dir"/*.pid 2>/dev/null | wc -l)"
else
    if [ ! -r "$NAC/hmi-start.sh" ] || [ ! -r "$NAC/software-display.sh" ]; then
        fail_stage stack "missing ${NAC}hmi-start.sh or ${NAC}software-display.sh"
    else
        # hmi-start.sh is the psa_NAC-emulator reference start-up order, re-staged
        # by tools/prepare_rt.py with the default lane's two edits (the OEM
        # logger bind and the offscreen qt-probe are optional). It mounts
        # /var /Data /media as tmpfs and starts the private system bus.
        echo NAC_STOCK_STACK_BEGIN
        sh "$NAC/hmi-start.sh" </dev/null 2>&1
        bus_state=down
        if [ -e /run/system_bus_socket ] || [ -e /run/dbus/system_bus_socket ]; then
            bus_state=up
        fi
        echo "NAC_STOCK_SIDECAR_STAGE stage=bus status=${bus_state}"
        if [ "$bus_state" = down ]; then
            fail_stage bus "no private system bus socket after hmi-start.sh"
        fi
        # Xvfb + Mesa softpipe: the only "display" that exists under QEMU.
        ( . "$NAC/software-display.sh"; start_software_display )
        xvfb_ok=0
        if [ -e /tmp/.X11-unix/X0 ]; then
            xvfb_ok=1
            echo NAC_STOCK_XVFB ok=1
            stage_done xvfb
        else
            echo NAC_STOCK_XVFB ok=0
            fail_stage xvfb "start_software_display left no /tmp/.X11-unix/X0"
        fi
        # Display services in the plan's order. The stock systemd may have
        # already started (and restarted) DispMgrDaemon et al.; two copies would
        # fight over the same bus names, so stop the failed stock units first
        # (SIDECAR_STOP_SYSTEMD=1, the default; 0 keeps whatever the stock
        # systemd did and only logs what the sidecar's own starts say).
        if [ "${SIDECAR_STOP_SYSTEMD:-1}" = 1 ]; then
            for unit in ${NAC_STOCK_STACK_UNITS:-}; do
                /usr/bin/systemctl stop "$unit" >/dev/null 2>&1
                echo "NAC_STOCK_STACK_UNIT_STOP unit=${unit} rc=$?"
            done
        fi
        start_native() {
            name=$1
            pid_file=$state_dir/$name.pid
            shift
            "$@" >"$state_dir/$name.log" 2>&1 </dev/null &
            child=$!
            echo "$child" >"$pid_file"
            echo "NAC_STOCK_DISPLAY service=${name} pid=${child}"
        }
        start_native displayconfig /usr/bin/DisplayConfigurationService
        start_native dispmgr /usr/bin/DispMgrDaemon
        # DisplayManager is what the master's black-panel logic waits for.
        # Nothing is faked if it never appears: the stage fails and is counted.
        display_ok=0
        attempt=0
        while [ "$attempt" -lt 45 ]; do
            if /usr/bin/dbus-send --system --print-reply --reply-timeout=2000 \
                --dest=org.freedesktop.DBus /org/freedesktop/DBus \
                org.freedesktop.DBus.NameHasOwner \
                string:com.contiautomotive.DisplayManager 2>/dev/null |
                grep -a -q 'boolean true'; then
                display_ok=1
                break
            fi
            if [ -e /run/prohibit_service_start ]; then
                echo NAC_STOCK_DISPLAY_PROHIBIT flag=/run/prohibit_service_start
                break
            fi
            attempt=$((attempt + 1))
            sleep 1
        done
        echo "NAC_STOCK_DISPLAY display_manager ready=${display_ok} attempts=${attempt}"
        if [ "$display_ok" = 1 ]; then
            stage_done display
        else
            fail_stage display "DisplayManager bus name absent after ${attempt}s"
        fi
        start_native surface /usr/bin/ovip/UIFramework/ZoneManagement/SurfaceManager
        # Optional, opt-in: the stock master + the NSM pair a real car runs (this
        # is what makes the HMI's very first surface appear). Default off: NSM's
        # lifecycle registration completes against services this boot lacks, so
        # the master pays for it in TCG seconds.
        if [ "${SIDECAR_STACK_MASTER:-0}" = 1 ]; then
            start_native nsm /usr/bin/NodeStateManager
            start_native master /usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess -platform offscreen
            echo "NAC_STOCK_SIDECAR_STAGE stage=master status=started"
        else
            echo "NAC_STOCK_MASTER_SKIPPED reason=opt-in-SIDECAR_STACK_MASTER"
            echo "NAC_STOCK_SIDECAR_STAGE stage=master status=skipped"
        fi
        # NSM lifecycle observation stub: opt-in, observation only, never answers
        # the bus (see stub-nsm-lifecycle.sh for why).
        if [ "${SIDECAR_STUB_NSM:-0}" = 1 ] && [ -r "$NAC/stub-nsm-lifecycle.sh" ]; then
            NAC_STOCK_NSM_LOG_DIR=$state_dir sh "$NAC/stub-nsm-lifecycle.sh" watch \
                >"$state_dir/nsm-stub.log" 2>&1 &
            echo "NAC_STOCK_NSM_STUB start pid=$!"
        else
            echo "NAC_STOCK_NSM_STUB start skipped=opt-in-SIDECAR_STUB_NSM"
        fi
        stage_done stack
    fi
fi

# ------------------------------------------------------------ 4b. sidecar HMI
hmi_pid=
if [ ! -r "$NAC/software-display.sh" ] ||
    [ ! -e /usr/bin/ovip/HMIInternalApplication/HMIInternalApplication ]; then
    fail_stage hmi "missing HMI binary or ${NAC}software-display.sh"
elif [ ! -e /tmp/.X11-unix/X0 ]; then
    fail_stage hmi "no Xvfb display to render into"
elif [ -s "$state_dir/hmi.pid" ] && kill -0 "$(cat "$state_dir/hmi.pid")" 2>/dev/null; then
    hmi_pid=$(cat "$state_dir/hmi.pid")
    echo "NAC_STOCK_HMI_RESUME pid=${hmi_pid}"
    stage_done hmi
else
    # The stock HMI has no wayland compositor to talk to: run the vehicle's own
    # HMI binary on the sidecar's Xvfb through the stream bridge, exactly like
    # the default diagnostic lane. This is where the pixels come from.
    # Opt-in run-up timing shim (default off), same env as the diagnostic
    # lane: defer the HMI's setRunupComplete so a launched app's sltAlive can
    # still meet HMIMaster[+0x1c9]==0. The marker goes to stderr (this
    # subshell redirects stdout+stderr to hmi.log), never into LD_PRELOAD.
    stock_hmi_preload=$NAC/libNacStreamBridge.so
    if [ "${NAC_RT_RUNUP_HOLD:-0}" = "1" ] && [ -e "$NAC/libNacRunupHold.so" ]; then
        stock_hmi_preload=$NAC/libNacRunupHold.so:$stock_hmi_preload
        echo "NAC_RUNUP_HOLD_PRELOAD=1" >&2
    fi
    (
        . "$NAC/software-display.sh"
        software_display /bin/busybox env QT_QPA_PLATFORM=minimalegl \
            QSG_RENDER_LOOP=basic OVIP_UIFWK_WELCOME_ANIMATION=1 \
            NAC_QT_NATIVE_INTERFACE_FALLBACK=1 \
            NAC_RT_STREAM=10.0.2.2:${NAC_RT_PORT:-5555} \
            NAC_RT_W=${NAC_RT_W:-1920} NAC_RT_H=${NAC_RT_H:-720} \
            NAC_RT_SCREEN=${NAC_RT_SCREEN:-all} \
            NAC_RT_PAYLOAD_MENU=${NAC_RT_PAYLOAD_MENU:-0} \
            NAC_RT_NAVIGATE=${NAC_RT_NAVIGATE:-0} \
            LD_PRELOAD=$stock_hmi_preload \
            /usr/bin/ovip/HMIInternalApplication/HMIInternalApplication \
            -platform minimalegl
    ) </dev/null >"$state_dir/hmi.log" 2>&1 &
    hmi_pid=$!
    echo "$hmi_pid" >"$state_dir/hmi.pid"
    echo "NAC_STOCK_HMI pid=${hmi_pid} log=${state_dir}/hmi.log"
    stage_done hmi
fi

# ---------------------------------------------------------------- 5. summary
# The lane's pixel criterion: the bridge connected to the host viewer socket
# (NAC_RT_STREAM_CONNECTED, written by libNacStreamBridge.so). Bounded by
# NAC_STOCK_HMI_WAIT, measured in attempts so a jumped guest clock cannot make
# the wait unbounded or empty.
stream_ok=0
if [ -n "$hmi_pid" ]; then
    n=0
    while [ "$n" -lt "$hmi_wait" ]; do
        if grep -a -q 'NAC_RT_STREAM_CONNECTED' "$state_dir/hmi.log" 2>/dev/null; then
            stream_ok=1
            break
        fi
        kill -0 "$hmi_pid" 2>/dev/null || break
        n=$((n + 1))
        sleep 1
    done
    echo "NAC_STOCK_HMI_STREAM ok=${stream_ok} waited=${n}s"
    [ "$stream_ok" = 1 ] || fail_stage hmi_stream "no NAC_RT_STREAM_CONNECTED in ${n}s"
fi

# failed= is the count of everything this boot's sidecar logged as failed
# (stages above plus the HMI stream check). It never counts stock systemd units.
stages=$(ls "$state_dir"/done.* 2>/dev/null | wc -l | tr -d ' ')
echo "NAC_STOCK_SUMMARY failed=${failed} stages_complete=${stages}" \
     "galcore=${galcore_policy} stream_ok=${stream_ok}" \
     "stock_graphics=impossible sidecar_pixels=1"
echo NAC_STOCK_SIDECAR_READY
# Stay resident: keep the child tree (private bus, Xvfb, HMI) in one session
# leader and let a lost serial connection be re-attached with NAC_STOCK_RESUME=1
# (the markers above are then reproducible without restarting anything).
wait
