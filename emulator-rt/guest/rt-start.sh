#!/bin/sh
# Real-time NAC HMI entry: like psa_NAC-emulator's hmi-display-start.sh, but the HMI
# streams frames to NAC_RT_STREAM and takes input back on the same TCP connection.
#
# Display: the default is the real car geometry, WHD 1920x720 (two 320px
# sidebars around a 1280x720 content area, see ScreenAreas.ini [WHD]). Passing
# SD (./run-emu.sh 800 480) is a diagnostic that keeps the older 800x480 layout.
export PATH=/bin:/sbin:/usr/bin:/usr/sbin

NAC_RT_W=${NAC_RT_W:-1920}
NAC_RT_H=${NAC_RT_H:-720}
export NAC_RT_W NAC_RT_H
# NOTE on the factory layout category: ScreenInfo::setResolution() classifies the
# display by matching the QScreen size against UiKitSettings::screenResolutions()
# (built-in SD 800x480 / HD 1280x768 / WHD 1920x720, optionally overridden by an
# ini file that the UiKit platform plugin loads). It does NOT read an
# environment variable -- `grep UIFwkTelecoding_WHD` matches no firmware binary
# or QML in this rootfs, so an env-var override would be dead code and is
# deliberately NOT used. What the emulator can verify is what Qt reports
# (NAC_RT_SCREEN_INFO) and what ScreenInfo resolves (NAC_RT_SCREENINFO); both are
# logged by the bridge, so the actual category for any geometry is measured, not
# assumed. If Windows Sidebar milestone 2 is pursued on WHD, start from those
# markers and from the ratio of NAC_RT_PBUFFER_CREATED surfaces (see
# notes/REALTIME-EMU.md "WHD" section).

start_stream_network() {
    # slirp maps its guest gateway to the host loopback TCP listener.
    insmod /lib/modules/*/kernel/drivers/net/ethernet/freescale/fec.ko 2>/dev/null
    if ! ifconfig eth0 10.0.2.15 netmask 255.255.255.0 up; then
        echo NAC_RT_NET_FAILED
        return 1
    fi
    echo NAC_RT_NET_READY
}

# Boot plan D1: the master's black-panel logic waits for NSM *and* the
# DisplayManager bus name. Wait for the name before SurfaceManager so the zone
# rectangles it publishes are populated, and start the DisplayConfiguration
# service that feeds it (it is a stock systemd unit,
# ovip-core-ssw-display-config.service). Every step is non-fatal: a missing
# service only logs NAC_RT_*_TIMEOUT/FAIL and the boot continues exactly as
# before, so the existing witnesses keep passing.
dbus_name_present() {
    dbus-send --system --print-reply --reply-timeout=2000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner "string:$1" 2>/dev/null | grep -q 'boolean true'
}

wait_for_name() {
    service=$1
    seconds=$2
    # G1 boot budget (2026-12-12): the GPT 3 MHz guest clock runs at 1.0x wall
    # time, so every sleep here costs exactly what it says. Poll every 0.2 s
    # (nac-tile-apps.sh already relies on fractional busybox sleep) and keep
    # the knob's "seconds" meaning: five steps per second.
    attempt=0
    while [ "$attempt" -lt $((seconds * 5)) ]; do
        if dbus_name_present "$service"; then
            return 0
        fi
        attempt=$((attempt+1))
        sleep 0.2
    done
    return 1
}

# Select the stream bridge. The 1:1 lane always uses the default artifact,
# which is compiled without the emulator-drawn payload/WHDSHELL pages.
# The research lanes set NAC_RT_BRIDGE=diag after building the separate
# artifact with NAC_BRIDGE_DIAG_MENU=1; a missing diag artifact is a hard error
# (never a silent fallback to the default bridge).
bridge_so() {
    if [ "${NAC_RT_BRIDGE:-default}" = "diag" ]; then
        if [ -e /tmp/nac/libNacStreamBridge.diag.so ]; then
            printf '%s' /tmp/nac/libNacStreamBridge.diag.so
            return 0
        fi
        echo "NAC_DIAG_MENU_UNAVAILABLE reason=no_diag_artifact hint=build_with_NAC_BRIDGE_DIAG_MENU" >&2
        return 1
    fi
    if [ "${NAC_RT_BRIDGE:-default}" != "default" ]; then
        echo "NAC_RT_BRIDGE must be default or diag (got ${NAC_RT_BRIDGE})" >&2
        return 1
    fi
    printf '%s' /tmp/nac/libNacStreamBridge.so
}
BRIDGE_SO=$(bridge_so) || { echo "NAC_RT_BRIDGE selection failed; refusing to start without a bridge" >&2; exit 2; }

# LD_PRELOAD chain for the HMI process. The stream bridge is always last.
# NAC_RT_CRASH_PRELOAD=1 additionally preloads libNacCrash.so FIRST, so its
# eglCreateWindowSurface hook is the last SIGSEGV handler installed and the
# HMI's own installBacktracer()/libGAL handlers cannot hide the fault PC/LR
# (HOME exit-139 capture, notes/re/home-exit139-context-2026-12-06.md §5.1).
# NAC_RT_STATUSLINE_FORCE=1 additionally preloads libNacStatuslineForce.so,
# which drives the real stock StatusLineApi::sltTimeGroupVisible/
# sltTemperatureGroupVisible slots so the WHD clock/temperature groups can
# paint once their SHM records are written (opt-in; default lane unchanged).
hmi_preload() {
    # Opt-in run-up timing shim (default off): defers the HMI's
    # setRunupComplete so the launched app's sltAlive meets HMIMaster[+0x1c9]==0
    # and the stock notifyAlive show branch can start the LUC app.
    runup=
    if [ "${NAC_RT_RUNUP_HOLD:-0}" = "1" ] && [ -e /tmp/nac/libNacRunupHold.so ]; then
        runup=/tmp/nac/libNacRunupHold.so:
        # markers go to stderr: hmi_preload is captured with $( ), so anything
        # echoed to stdout becomes part of LD_PRELOAD (apps-m17: the marker
        # string was glued to the .so path and the shim never loaded)
        echo "NAC_RUNUP_HOLD_PRELOAD=1" >&2
    fi
    # Crash reporter first: it must win the eglCreateWindowSurface hook so it
    # can re-arm after the stock installBacktracer()/libGAL SIGSEGV handlers.
    # Requested-but-missing is logged as 0 so a run cannot read as armed.
    crash=
    if [ "${NAC_RT_CRASH_PRELOAD:-0}" = "1" ]; then
        if [ -e /tmp/nac/libNacCrash.so ]; then
            crash=/tmp/nac/libNacCrash.so:
            echo "NAC_RT_HMI_CRASH_PRELOAD=1" >&2
        else
            echo "NAC_RT_HMI_CRASH_PRELOAD=0 reason=missing_lib" >&2
        fi
    fi
    if [ "${NAC_RT_STATUSLINE_FORCE:-0}" = "1" ] && [ -e /tmp/nac/libNacStatuslineForce.so ]; then
        echo "NAC_RT_STATUSLINE_FORCE_PRELOAD=1" >&2
        printf '%s' "${crash}${runup}/tmp/nac/libNacStatuslineForce.so:$BRIDGE_SO"
    else
        printf '%s' "${crash}${runup}$BRIDGE_SO"
    fi
}
# HMI-side half of the opt-in HOME trace (same NAC_HOME_TRACE=1 switch): the
# carousel command hook only exists inside HMIInternalApplication, so the same
# shim is preloaded there too. PRINT-ONLY: every entry logs what the stock
# function was handed and always calls the original. Without the env (or the
# file) this prints nothing and the HMI's LD_PRELOAD is byte-identical.
hmi_trace_preload() {
    if [ "${NAC_HOME_TRACE:-0}" = "1" ] && [ -e /tmp/nac/libNacHomeTrace.so ]; then
        echo "NAC_HOME_TRACE_PRELOAD_HMI=/tmp/nac/libNacHomeTrace.so" >&2
        printf ' /tmp/nac/libNacHomeTrace.so'
    fi
}

# W51 timed out on all three optional names. Keep the probes and failure
# markers, but bound their grace period in the experimental combined lane.
configure_boot_waits() {
    nac_systemd_wait=15
    nac_dispcfg_wait=20
    nac_dispmgr_wait=45
    # The native framebuffer lane (run-native-qemu.sh, NAC_NATIVE_FB=1) runs
    # mode=hmi; without it here NAC_RT_FAST_BOOT=1 was a silent no-op there
    # and the boot sat ~80 s in these optional-name probes.
    if [ "${NAC_RT_MODE:-}:${NAC_RT_FAST_BOOT:-0}" = combined:1 ] ||
       [ "${NAC_RT_MODE:-}:${NAC_RT_FAST_BOOT:-0}:${NAC_NATIVE_FB:-0}" = hmi:1:1 ]; then
        nac_systemd_wait=2
        nac_dispcfg_wait=2
        nac_dispmgr_wait=2
        : "${NAC_MASTER_MOCK_WAIT_SECS:=1}"
        : "${NAC_MASTER_LIVENESS_WATCH:=0}"
        echo NAC_RT_FAST_BOOT_ACTIVE
    fi
}
configure_boot_waits

start_display_stack() {
    # NAC_RT_DISPMGR_EARLY=1 already started it in hmi-start.sh (right after
    # the bus) to overlap its TCG init with the rest of the staging. Measured
    # neutral on the 2026-11-28 owner-Mac host; default stays 0.
    if [ "${NAC_RT_DISPMGR_EARLY:-0}" = "1" ] &&
       [ -s /tmp/nac-hmi-dispmgr.pid ] &&
       kill -0 "$(cat /tmp/nac-hmi-dispmgr.pid)" 2>/dev/null; then
        echo NAC_RT_DISPMGR_EARLY_REUSED
    else
        start_native dispmgr /usr/bin/DispMgrDaemon
    fi
    # The display-configuration service only starts when its own guard file is
    # absent, exactly like the stock unit's ConditionPathExists.
    if [ "${NAC_RT_DISPCFG:-1}" != 0 ] && [ ! -e /run/prohibit_service_start ]; then
        start_native dispcfg /usr/bin/DisplayConfigurationService
        if wait_for_name com.contiautomotive.DisplayConfigurationService "$nac_dispcfg_wait"; then
            echo NAC_RT_DISPCFG_READY
        else
            echo NAC_RT_DISPCFG_FAIL
        fi
    else
        echo NAC_RT_DISPCFG_SKIPPED
    fi
    if [ "${NAC_RT_DISPMGR_WAIT:-1}" != 0 ]; then
        if wait_for_name com.contiautomotive.DisplayManager "$nac_dispmgr_wait"; then
            echo NAC_RT_DISPMGR_READY
        else
            echo NAC_RT_DISPMGR_TIMEOUT
        fi
    else
        echo NAC_RT_DISPMGR_WAIT_SKIPPED
    fi
    start_native surface /usr/bin/ovip/UIFramework/ZoneManagement/SurfaceManager
}

# Payload-lane helpers. stage_aa_candidate_env() records the pins of the AA
# candidate bytes that were actually packed (/run/nac-menu/defs/...) so the
# guest payload script verifies exactly those bytes. launch_hmi() is the single
# HMI launch path: the first launch and the optional supervised relaunch use the
# identical environment, which is what makes a payload-lane restart meaningful.
stage_aa_candidate_env() {
    cand_dir=
    mkdir -p /run/nac-menu/defs 2>/dev/null
    for base in /tmp/nac/aa-candidate/r3 /tmp/nac/aa-candidate /nac/aa-candidate/r3 /nac/aa-candidate; do
        [ -d "$base" ] || continue
        for dir in "$base"/*/ "$base"/; do
            [ -f "${dir}aauto_geometry_and_crop.offline.so" ] || continue
            cand_dir=${dir%/}
            break 2
        done
    done
    if [ -z "$cand_dir" ]; then
        echo NAC_AA_CANDIDATE_ABSENT
        return 0
    fi
    stock=729c8f66ad835ce6fb62833311e635474a32213dfac0545257f925da29a98585
    cand_sha=$(/bin/busybox sha256sum "$cand_dir/aauto_geometry_and_crop.offline.so" 2>/dev/null | /bin/busybox awk '{print $1}')
    cand_size=$(/bin/busybox wc -c < "$cand_dir/aauto_geometry_and_crop.offline.so" 2>/dev/null | /bin/busybox tr -d ' ')
    cfg_sha=$(/bin/busybox sha256sum "$cand_dir/cfg.candidate" 2>/dev/null | /bin/busybox awk '{print $1}')
    printf 'STOCK_SHA=%s\nCAND_SHA=%s\nCAND_SIZE=%s\nCFG_SHA=%s\nBUNDLE_DIR=%s\n' \
        "$stock" "$cand_sha" "$cand_size" "$cfg_sha" "$cand_dir" \
        > /run/nac-menu/defs/aa-fullscreen-real.env
    NAC_AA_CANDIDATE_DIR=$cand_dir
    NAC_AA_CANDIDATE_SHA=$cand_sha
    NAC_AA_CANDIDATE_CFG_SHA=$cfg_sha
    if [ "$cand_sha" = "416c25474ff3004dd3cbcf0487a44006c3a423c8dc4d2bb83e7142d7571ac42f" ]; then
        echo "NAC_AA_CANDIDATE_STAGED dir=$cand_dir sha=${cand_sha%????????????} emu_scope=isolated no_vehicle_claim=true vehicle_tested=false"
    else
        echo "NAC_AA_CANDIDATE_SHA_MISMATCH dir=$cand_dir sha=$cand_sha"
    fi
}

# One supervised HMI launch. Used for the first start and for the single
# payload-lane relaunch, so both get the identical environment.
launch_hmi() {
    hmi_stream=NAC_RT_STREAM=10.0.2.2:${NAC_RT_PORT:-5555}
    [ "${NAC_NATIVE_FB:-0}" != 1 ] || hmi_stream=
    # The launch line is echoed explicitly (instead of using the function's
    # status, which the fallbacks below overwrite) so `NAC_RT_HMI_EXIT` appears
    # exactly once per launch: the default lane logs it once, and every witness
    # that asserts "the HMI did not restart" keeps working unchanged.
    echo NAC_RT_HMI_LAUNCH
    # supervis=1 (first launch of the payload lane) or supervis=2 (the single
    # relaunch). The pid here is the supervisor's own, so a restart request can
    # address the loop instead of guessing the HMI's pid.
    if [ -n "$supervis" ]; then echo $$ > /tmp/nac-rt-hmi.pid; fi
    software_display /bin/busybox env QT_QPA_PLATFORM=${NAC_RT_QPA_PLATFORM:-minimalegl} QSG_RENDER_LOOP=basic OVIP_UIFWK_WELCOME_ANIMATION=1 OVIP_UIFWK_DUMP_QML_TREE=1 \
        $hmi_stream NAC_RT_W=$NAC_RT_W NAC_RT_H=$NAC_RT_H NAC_QT_NATIVE_INTERFACE_FALLBACK=1 \
        NAC_RT_SCREEN=${NAC_RT_SCREEN:-all} \
        NAC_RT_SCREEN_DEBUG=${NAC_RT_SCREEN_DEBUG:-1} \
        NAC_RT_PAYLOAD_MENU=${NAC_RT_PAYLOAD_MENU:-0} \
        NAC_RT_PAYLOAD_RESTART=${NAC_RT_PAYLOAD_RESTART:-0} \
        NAC_RT_NAVIGATE=${NAC_RT_NAVIGATE:-0} \
        NAC_RT_WHDSHELL=${NAC_RT_WHDSHELL:-0} \
        NAC_RT_STATUSBAR_SHOW=${NAC_RT_STATUSBAR_SHOW:-0} \
        NAC_RT_COMPOSE=${NAC_RT_COMPOSE:-0} \
        NAC_RT_WM_PLACE=${NAC_RT_WM_PLACE:-0} \
        NAC_RT_EPOCH=${NAC_RT_EPOCH:-0} \
        NAC_RT_NAV_TICK_MS=${NAC_RT_NAV_TICK_MS:-60} \
        NAC_RT_NAV_TTL_MS=${NAC_RT_NAV_TTL_MS:-1500} \
        NAC_RT_DBUS_TRACE=${NAC_RT_DBUS_TRACE:-0} \
        LD_PRELOAD="$(hmi_preload)" \
        /usr/bin/ovip/HMIInternalApplication/HMIInternalApplication -platform minimalegl
    last_hmi_rc=$?
    echo "NAC_RT_HMI_EXIT=$last_hmi_rc"
    return "$last_hmi_rc"
}

# Stock visual asset staging, shared by the default HMI lane and the combined
# lane. r20: the combined branch exits its case before the old inline block, so
# the real Pixel_hd status-bar art and the welcome/ambiance images were never
# staged — the carousel rendered but both sidebars stayed black. Every image is
# the genuine stock asset; this only copies it into the guest overlay.
stage_hmi_visual_assets() {
    # hmi-start.sh only extracts ./var from the rw data tar; the welcome and
    # ambiance images live under ./opt/ui (e.g. WelcomeScreen/Welcome_Screen.png).
    tar -xzf /tmp/nac/assets/readwrite-data.tar.gz -C / ./opt 2>/dev/null
    echo NAC_RT_OPT_EXTRACT_RC=$?
    welcome_target=/media/datastore/ui/HMIResources/Universes/GM/assets/images/animation/Opel/Welcome_Screen.png
    if [ ! -e "$welcome_target" ] && [ -f /tmp/nac/assets/factory-welcome.png ]; then
        if mkdir -p "${welcome_target%/*}" && cp /tmp/nac/assets/factory-welcome.png "$welcome_target"; then
            echo NAC_RT_FACTORY_WELCOME_ASSET_STAGED
        fi
    fi
    ls -lL /opt/ui/WelcomeScreen/Welcome_Screen.png 2>&1
    if [ "$NAC_RT_PEUGEOT_WELCOME" = 1 ]; then
        # Bypass only the asset provider for this diagnostic. Keep the stock QML
        # Image, visibility binding, mouse handler, and HMI executable unchanged.
        welcome_qml=/media/datastore/ui/HMIApplications/UIFramework/UIFwkApplications/HMIInternalApplication/qml/WelcomeScreen/ScreenUILogicZWelcome.qml
        if [ -f /tmp/nac/assets/factory-peugeot-welcome.png ] &&
            awk '
                /^    source: ScreenInfo.displayCategory === ScreenInfo.WHD/ {
                    print "    source: \"file:///tmp/nac/assets/factory-peugeot-welcome.png\""
                    substituting=1; starts++; next
                }
                substituting && /"image:\/\/animation\/"/ { substituting=0; finishes++; next }
                !substituting { print }
                END { if (starts != 1 || finishes != 1) exit 1 }
            ' "$welcome_qml" > /tmp/nac-peugeot-welcome.qml &&
            mount --bind /tmp/nac-peugeot-welcome.qml "$welcome_qml"; then
            echo NAC_RT_FACTORY_PEUGEOT_WELCOME_BOUND
        else
            echo NAC_RT_FACTORY_PEUGEOT_WELCOME_BIND_FAILED
        fi
    fi
    # Stock Pixel-universe staging for the opt-in carousel diagnostic: the generic
    # HMI asset archive has no Universes tree, so MenuPopup_GeneralMenuLogic's
    # trameAbiance_MenuGeneral background and PP_secondary COMMON_* tile icons have
    # no source. Stage the genuine members (regular copies; tar hardlinks were
    # resolved at build time) into both the canonical universe location and the
    # QML-relative path the tile iconSource uses. Guest overlay only, opt-in.
    if [ "$NAC_RT_CAROUSEL_TEST" = 1 ] && [ -d /tmp/nac/assets/pixel-ambiance ]; then
        uni=/media/datastore/ui/HMIResources/Universes/Pixel/assets/images/ambiance_1
        qmlp=/media/datastore/ui/HMIApplications/UIFramework/UIFwkApplications/HMIInternalApplication/qml/PP_secondary
        if mkdir -p "$uni/common_util" "$uni/PP_secondary" "$qmlp"; then
            cp /tmp/nac/assets/pixel-ambiance/FOND_Utilitaires.png "$uni/common_util/FOND_Utilitaires.png" &&
            cp /tmp/nac/assets/pixel-ambiance/FOND_Utilitaires.png "$uni/trameAbiance_MenuGeneral.png" &&
            cp /tmp/nac/assets/pixel-ambiance/FOND_Utilitaires.png "$uni/trameAbiance_Settings.png"
            staged=0
            for image in /tmp/nac/assets/pixel-ambiance/COMMON_*.png; do
                [ -f "$image" ] || continue
                name=${image##*/}
                cp "$image" "$uni/PP_secondary/$name"
                cp "$image" "$uni/PP_secondary/${name%.png}"
                cp "$image" "$qmlp/$name"
                cp "$image" "$qmlp/${name%.png}"
                staged=$((staged+1))
            done
            echo "NAC_RT_PIXEL_AMBIANCE_STAGED=$staged"
        else
            echo NAC_RT_PIXEL_AMBIANCE_STAGE_FAILED
        fi
    fi
    # Real WHD sidebar/frame art: the L/R W H D status-bar QML and the HMI_2121
    # background resolve image://ambiance/FOND_trame_whd and statusbar_WHD_*_click
    # from the Pixel_hd universe; the generic asset archive has no Universes tree.
    # Stage the genuine members from the Pixel_hd archive (guest rootfs snapshot,
    # opt-in with the real-status-bar mode).
    if [ "$NAC_RT_STATUSBAR_SHOW" = 1 ] && [ -d /tmp/nac/assets/pixel-whd ]; then
        whduni=/media/datastore/ui/HMIResources/Universes/Pixel_hd/assets/images/ambiance_1
        if mkdir -p "$whduni/PICTOS_tactile"; then
            whd_staged=0
            for image in /tmp/nac/assets/pixel-whd/*.png; do
                [ -f "$image" ] || continue
                cp "$image" "$whduni/${image##*/}" && whd_staged=$((whd_staged+1))
            done
            for image in /tmp/nac/assets/pixel-whd/PICTOS_tactile/*.png; do
                [ -f "$image" ] || continue
                cp "$image" "$whduni/PICTOS_tactile/${image##*/}" && whd_staged=$((whd_staged+1))
            done
            echo "NAC_RT_WHD_ASSETS_STAGED=$whd_staged"
        else
            echo NAC_RT_WHD_ASSET_STAGE_FAILED
        fi
    fi
}

# ---- DLT capture (RE: etc/dlt.conf, /usr/bin/dlt-daemon, dlt.socket unit) ----
# Findings from the shipped read-only rootfs:
#  * etc/dlt.conf: OfflineTraceDirectory=/tmp/dltoffline,
#    OfflineTraceFileSize=5000000, OfflineTraceMaxSize=20000000; the daemon
#    writes "%s/dlt_offlinetrace_%s.dlt" files there (dlt-daemon strings).
#  * /usr/bin/dlt-daemon has dlt_daemon_socket_open() with bind()/listen() and
#    logs "Listening on the default DLT port." (GENIVI default TCP 3490), but
#    dlt.service starts it with NO arguments (ExecStart=/usr/bin/dlt-daemon) and
#    dlt.socket is only a FIFO /tmp/dlt, NOT a systemd TCP socket.
#  * No guest startup script brings `lo` up, so `dlt-receive -a localhost`
#    (127.0.0.1:3490) fails with "ERROR: connect() failed!" and the downstream
#    /tmp/nac-dlt-receive.log stays empty (r12/r13/r14 console logs).
# Fix: bring loopback up, KEEP the live TCP dlt-receive attempt (the original
# line is not broken), and ALSO decode the guaranteed offline .dlt files with
# the shipped /usr/bin/dlt-convert into the SAME log so the probes that grep
# /tmp/nac-dlt-receive.log (nac-app-show.sh / nac-trace-probe.sh) keep working.
start_dlt_capture() {
    dlt_log=/tmp/nac-dlt-receive.log
    : > "$dlt_log"
    ifconfig lo 127.0.0.1 up 2>/dev/null
    mkdir -p /tmp/dltoffline 2>/dev/null
    # (a) live TCP client on the default DLT port (kept, not broken)
    dlt-receive -a localhost >>"$dlt_log" 2>&1 &
    dlt_tcp_pid=$!
    echo "$dlt_tcp_pid" >/tmp/nac-dlt-receive.pid
    # (b) offline-trace fallback: dlt.conf guarantees .dlt files here. Decode
    #     them a few times (bounded) so messages written later also appear.
    (
        n=0
        while [ "$n" -lt 6 ]; do
            for f in /tmp/dltoffline/*.dlt; do
                [ -f "$f" ] || continue
                /usr/bin/dlt-convert -a "$f" >>"$dlt_log" 2>&1
            done
            n=$((n+1))
            sleep 10
        done
    ) &
    echo $! >/tmp/nac-dlt-convert.pid
    # (c) one OK/FAIL marker with the exact diagnostic counts
    (
        sleep 12
        bytes=$(( $(/bin/busybox wc -c < "$dlt_log") ))
        nfiles=$(( $(ls /tmp/dltoffline/*.dlt 2>/dev/null | /bin/busybox wc -l) ))
        nalive=0
        kill -0 "$dlt_tcp_pid" 2>/dev/null && nalive=1
        echo "NAC_RT_DLT_DIAG bytes=$bytes offline_files=$nfiles tcp_pid=$dlt_tcp_pid tcp_alive=$nalive"
        # dlt-receive EXITS immediately on "ERROR: connect() failed!", so a
        # still-alive tcp client means the TCP capture really connected. Offline
        # .dlt files existing means the daemon is writing its guaranteed trace.
        # Do not claim OK just because the log has bytes (that can be usage text).
        if [ "$nalive" = "1" ] || [ "$nfiles" -gt 0 ]; then
            echo "NAC_RT_DLT_OK tcp_alive=$nalive offline_files=$nfiles bytes=$bytes"
        else
            echo "NAC_RT_DLT_FAIL reason=no_tcp_client_and_no_offline_trace"
        fi
    ) &
}

# Optional service hooks: one self-contained script per missing mock/service
# stack. Each file is sourced after the real master is up and must return
# promptly (start long-lived helpers in the background). This keeps parallel
# workstreams out of the shared startup file.
#
# Vehicle gate (2026-11-28): the loader lives in service-hooks.sh so it can be
# tested offline. A hook that declares "# NAC_RT_HOOK_VEHICLE=ev" is skipped
# when the resolved profile is ICE (NAC_RT_EV_ENABLED=0). The owner's car is
# ICE; see tools/vehicle_profile.py and notes/UX-LOGS-VEHICLE-2026-11-28.md.
start_service_hooks() {
    d=${NAC_RT_SERVICES_D:-/tmp/nac/services.d}
    if [ -f /tmp/nac/service-hooks.sh ]; then
        # The gated loader is sourced in-process, so hooks keep the exact
        # environment/function visibility they had when rt-start.sh sourced
        # them directly.
        NAC_RT_SERVICES_D="$d"
        NAC_RT_EV_ENABLED="${NAC_RT_EV_ENABLED:-1}"
        export NAC_RT_SERVICES_D NAC_RT_EV_ENABLED
        . /tmp/nac/service-hooks.sh
        nac_start_service_hooks
        return 0
    fi
    # Fallback for an older payload (no service-hooks.sh): unchanged loop.
    for f in "$d"/*.sh; do
        [ -f "$f" ] || continue
        echo "NAC_RT_SERVICE_HOOK ${f##*/}"
        . "$f"
    done
}

# Verbose log mirror (opt-in): tags the guest logs into the serial console so
# tools/log_window.py can show live per-source tabs. Exit immediately when
# NAC_RT_VERBOSE is not 1, so the default lane is byte-identical.
if [ "${NAC_RT_VERBOSE:-0}" = "1" ] && [ -f /tmp/nac/verbose-log-mirror.sh ]; then
    /bin/sh /tmp/nac/verbose-log-mirror.sh &
    echo "NAC_RT_VERBOSE_MIRROR pid=$!"
fi
echo "NAC_RT_VEHICLE_PROFILE kind=${NAC_RT_VEHICLE_KIND:-auto} ev=${NAC_RT_EV_ENABLED:-1}"

case "${NAC_RT_MODE:-hmi}" in
    portal)
        start_stream_network || exit 1
        export HOME=/home/root XDG_RUNTIME_DIR=/tmp QT_QPA_PLATFORM=offscreen
        export NAC_RT_STREAM=10.0.2.2:${NAC_RT_PORT:-5555}
        echo NAC_RT_PORTAL_LAUNCH
        /tmp/nac/portal-render
        rc=$?
        echo NAC_RT_PORTAL_EXIT=$rc
        exit "$rc"
        ;;
    app)
        # Real-application lane: boot the SAME service stack as the HMI lane
        # (private system bus, NSM, AppFwk, master, display services), then run
        # a real application binary (default: the factory MediaApp) on the
        # software display with the stream bridge instead of
        # HMIInternalApplication. This is how a real app process is exercised
        # under QEMU; no app QML/logic is reimplemented by the emulator.
        start_stream_network || exit 1
        . /tmp/nac/hmi-start.sh
        start_display_stack
        . /tmp/nac/software-display.sh
        if ! start_software_display; then
            echo NAC_RT_XVFB_FAILED
            cat /tmp/nac-xvfb.log
            exit 1
        fi
        app_path=${NAC_RT_APP:-/usr/bin/ovip/Media/MediaApp}
        # Wait for the real master bus name first: apps register through the
        # master's ClientBroker, so launching before org.ovip.uifwk is owned
        # just makes them retry/exit.
        wait_attempt=0
        # 0.2 s poll steps (G1 boot budget 2026-12-12): the knob keeps its
        # "attempts ≈ seconds" meaning, so the bound is scaled by 5.
        wait_max=$(( ${NAC_RT_MASTER_WAIT_ATTEMPTS:-600} * 5 ))
        wait_ms=${NAC_RT_MASTER_WAIT_TIMEOUT_MS:-5000}
        while [ "$wait_attempt" -lt "$wait_max" ]; do
            if dbus-send --system --print-reply --reply-timeout="$wait_ms" \
                --dest=org.freedesktop.DBus /org/freedesktop/DBus \
                org.freedesktop.DBus.NameHasOwner string:org.ovip.uifwk 2>/dev/null \
                | grep -q 'boolean true'; then
                echo NAC_RT_MASTER_READY_FOR_APP
                break
            fi
            wait_attempt=$((wait_attempt+1))
            sleep 0.2
        done
        # Forge the AFW onRegisterApplication delayed reply as a FALLBACK only:
        # the authentic fix is the writable AEC DB staging in hmi-start.sh which
        # lets the stock AFW fire onDatabaseReady and reply natively. The helper
        # is armed EXACTLY ONCE per boot via the shared guarded arm_regreply()
        # (defined in hmi-start.sh, sourced above); set NAC_RT_REGREPLY_EARLY=1
        # to arm it there instead. Both bus vars point at the same socket.
        # With NAC_RT_AEC_DEBUG=0 the REAL ApplicationFwkCore owns the AEC name,
        # so arming the stand-in would only fight it for the bus name.
        [ "${NAC_RT_AEC_DEBUG:-1}" = "1" ] && arm_regreply
        start_service_hooks
        echo "NAC_RT_APP_LAUNCH app=$app_path"
        app_preload=/tmp/nac/libNacStreamBridge.so
        [ -e /tmp/nac/libNacStrlenGuard.so ] && app_preload="/tmp/nac/libNacStrlenGuard.so:$app_preload"
        [ "${NAC_RT_CRASH_PRELOAD:-0}" = 1 ] && [ -e /tmp/nac/libNacCrash.so ] &&
            app_preload="/tmp/nac/libNacCrash.so:$app_preload"
        # capture the DLT stream so app logs (registration, errors) are visible
        start_dlt_capture
        software_display /bin/busybox env QT_QPA_PLATFORM=minimalegl QSG_RENDER_LOOP=basic \
            OVIP_UIFWK_WELCOME_ANIMATION=0 OVIP_UIFWK_DUMP_QML_TREE=1 \
            QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1 \
            QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework \
            HOME=/home/root XDG_RUNTIME_DIR=/tmp \
            DBUS_SYSTEM_BUS_ADDRESS="${nac_bus_addr:-unix:path=/run/dbus/system_bus_socket}" \
            DBUS_SESSION_BUS_ADDRESS="${nac_bus_addr:-unix:path=/run/dbus/system_bus_socket}" \
            NAC_RT_DBUS_TRACE=${NAC_RT_DBUS_TRACE:-0} \
            NAC_RT_STREAM=10.0.2.2:${NAC_RT_PORT:-5555} NAC_RT_W=$NAC_RT_W NAC_RT_H=$NAC_RT_H \
            NAC_RT_SCREEN=all NAC_RT_SCREEN_DEBUG=0 \
            NAC_QT_NATIVE_INTERFACE_FALLBACK=1 LD_PRELOAD="$app_preload" \
            "$app_path" -platform minimalegl
        rc=$?
        echo "NAC_RT_APP_EXIT=$rc"
        exit "$rc"
        ;;
    probe)
        start_stream_network || exit 1
        . /tmp/nac/software-display.sh
        start_software_display || { echo NAC_RT_XVFB_FAILED; cat /tmp/nac-xvfb.log; exit 1; }
        echo NAC_RT_PROBE_LAUNCH
        software_display /bin/busybox env QT_QPA_PLATFORM=minimalegl \
            NAC_RT_STREAM=10.0.2.2:${NAC_RT_PORT:-5555} \
            NAC_RT_W=$NAC_RT_W NAC_RT_H=$NAC_RT_H NAC_RT_SWAPS=${NAC_RT_SWAPS:-8} \
            NAC_RT_SCREEN=${NAC_RT_SCREEN:-all} \
            NAC_RT_SCREEN_DEBUG=${NAC_RT_SCREEN_DEBUG:-0} \
            NAC_QT_NATIVE_INTERFACE_FALLBACK=1 LD_PRELOAD=/tmp/nac/libNacStreamBridge.so \
            /tmp/nac/qt-render-probe -platform minimalegl
        rc=$?
        echo NAC_RT_PROBE_EXIT=$rc
        exit "$rc"
        ;;
    combined)
        # Real OS emulation: run the stock WHD carousel/sidebars HMI AND one or
        # more real app processes CONCURRENTLY, each with its OWN NAC_RT_STREAM
        # port so their GL frames never collide on the host viewer. HMI defaults
        # to 10.0.2.2:5555, apps to 5556, 5557, ... (see BOOT-LANE.md).
        # Nothing here is a mock: every process is a shipped ARM binary running
        # under the real service stack started by hmi-start.sh.
        start_stream_network || exit 1
        . /tmp/nac/hmi-start.sh
        # Xvfb uses its own libraries and socket. Join the service launch
        # before querying the master or starting any display client.
        display_job=
        if [ "${NAC_RT_FAST_BOOT:-0}" = 1 ]; then
            start_display_stack &
            display_job=$!
        else
            start_display_stack
        fi
        . /tmp/nac/software-display.sh
        if ! start_software_display; then
            echo NAC_RT_XVFB_FAILED
            cat /tmp/nac-xvfb.log
            exit 1
        fi
        if [ -n "$display_job" ]; then
            wait "$display_job" || exit 1
            echo NAC_RT_DISPLAY_JOINED
        fi
        nac_bus=${nac_bus_addr:-${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}}
        # Apps register through the master's ClientBroker; wait for the real
        # master name before launching any process (same as the app lane).
        # Slow-host knobs: a congested TCG system bus can take seconds per
        # NameHasOwner round-trip (or never answer when wedged); the defaults
        # below are upper bounds and are harmless on fast hosts.
        wait_attempt=0
        # 0.2 s poll steps (G1 boot budget 2026-12-12): the knob keeps its
        # "attempts ≈ seconds" meaning, so the bound is scaled by 5.
        wait_max=$(( ${NAC_RT_MASTER_WAIT_ATTEMPTS:-600} * 5 ))
        wait_ms=${NAC_RT_MASTER_WAIT_TIMEOUT_MS:-5000}
        while [ "$wait_attempt" -lt "$wait_max" ]; do
            if dbus-send --system --print-reply --reply-timeout="$wait_ms" \
                --dest=org.freedesktop.DBus /org/freedesktop/DBus \
                org.freedesktop.DBus.NameHasOwner string:org.ovip.uifwk 2>/dev/null \
                | grep -q 'boolean true'; then
                echo NAC_RT_MASTER_READY_FOR_COMBINED
                break
            fi
            wait_attempt=$((wait_attempt+1))
            sleep 0.2
        done
        # One forged-reply helper per boot (guard file). Honors NAC_RT_REGREPLY
        # and the optional NAC_RT_REGREPLY_EARLY=1 arm in hmi-start.sh. Skipped
        # when the real ApplicationFwkCore is the AEC owner (AEC_DEBUG=0).
        [ "${NAC_RT_AEC_DEBUG:-1}" = "1" ] && arm_regreply
        start_service_hooks
        # DLT capture (live TCP + offline-trace fallback), NAC_RT_DLT_OK/FAIL.
        [ "${NAC_RT_DLT:-1}" = "1" ] && start_dlt_capture
        nac_hmi_port=${NAC_RT_HMI_PORT:-${NAC_RT_PORT:-5555}}
        nac_app_port0=${NAC_RT_APP_PORT_BASE:-$((nac_hmi_port+1))}
        echo "NAC_RT_COMBINED_PORTS hmi=$nac_hmi_port app_base=$nac_app_port0"
        # Multi-slot QEMU gate (owner directive 2026-11-29): the tile launcher's
        # stream ports are offset from the HMI port, so slots 2/3 keep
        # 5655..5761 / 5755..5761. Exported here because every app this lane
        # launches inherits it, and published in the diag env file so a later
        # host press (which runs in the guest shell) uses the same base.
        NAC_TILE_PORT_BASE=${NAC_TILE_PORT_BASE:-$nac_hmi_port}
        export NAC_TILE_PORT_BASE
        printf 'NAC_TILE_PORT_BASE=%s\n' "$NAC_TILE_PORT_BASE" \
            >> "${NAC_TILE_DIAG_ENV:-/tmp/nac-tile-diag.env}" 2>/dev/null || true
        echo "NAC_RT_TILE_PORT_BASE base=$NAC_TILE_PORT_BASE"
        stage_hmi_visual_assets
        # ---- Qt / fontconfig process isolation (r20) ----------------------
        # r19: the HMI aborted in its FIRST FcConfigBuildFonts while the app
        # child was initialising Qt concurrently. fontconfig 1.9.2 scans font
        # directories and writes shared caches (/var/lib/fontconfig,
        # $XDG_CACHE_HOME/fontconfig). Two simultaneous first-runs are the only
        # difference from the standalone HMI lane (which works). Two fixes,
        # both process-local and RAM-only:
        #  1. font-prewarm runs in a throwaway process before any UI process:
        #     it constructs a QFont (the exact call that crashed) so the shared
        #     fontconfig cache is complete before the HMI/app start.
        #  2. every UI process gets its own XDG_CACHE_HOME for Qt's private
        #     caches; HMI-only capture gates are explicitly cleared for app
        #     children further below.
        nac_cache_root=/tmp/nac-qtcache
        mkdir -p "$nac_cache_root/hmi" "$nac_cache_root/apps" 2>/dev/null
        if [ -x /tmp/nac/font-prewarm ]; then
            /tmp/nac/font-prewarm -platform offscreen
            echo "NAC_RT_FONT_PREWARM_RC=$?"
        else
            echo NAC_RT_FONT_PREWARM_MISSING
        fi
        # HMI lane: stock HMIInternalApplication on the WHD software display,
        # with the same env knobs as launch_hmi() plus both bus addresses.
        nac_hmi_preload=$(hmi_preload)
        nac_hmi_preload="$nac_hmi_preload$(hmi_trace_preload)"
        software_display /bin/busybox env QT_QPA_PLATFORM=${NAC_RT_QPA_PLATFORM:-minimalegl} QSG_RENDER_LOOP=basic \
            OVIP_UIFWK_WELCOME_ANIMATION=1 OVIP_UIFWK_DUMP_QML_TREE=1 \
            NAC_RT_GROUP_DUMP=${NAC_RT_GROUP_DUMP:-0} \
            HOME=/home/root XDG_RUNTIME_DIR=/tmp XDG_CACHE_HOME="$nac_cache_root/hmi" \
            NAC_RT_STREAM=10.0.2.2:$nac_hmi_port NAC_RT_W=$NAC_RT_W NAC_RT_H=$NAC_RT_H \
            NAC_RT_STREAM_PARK=${NAC_RT_STREAM_PARK:-0} \
            NAC_RT_STREAM_PARK_PORT=${NAC_RT_STREAM_PARK_PORT:-0} \
            NAC_RT_STREAM_PARK_AUTO_S=${NAC_RT_STREAM_PARK_AUTO_S:--1} \
            NAC_QT_NATIVE_INTERFACE_FALLBACK=1 \
            NAC_RT_SCREEN=${NAC_RT_SCREEN:-all} \
            NAC_RT_SCREEN_DEBUG=${NAC_RT_SCREEN_DEBUG:-1} \
            NAC_RT_PAYLOAD_MENU=${NAC_RT_PAYLOAD_MENU:-0} \
            NAC_RT_PAYLOAD_RESTART=${NAC_RT_PAYLOAD_RESTART:-0} \
            NAC_RT_NAVIGATE=${NAC_RT_NAVIGATE:-0} \
            NAC_RT_WHDSHELL=${NAC_RT_WHDSHELL:-0} \
            NAC_RT_STATUSBAR_SHOW=${NAC_RT_STATUSBAR_SHOW:-0} \
            NAC_RT_COMPOSE=${NAC_RT_COMPOSE:-0} \
            NAC_RT_WM_PLACE=${NAC_RT_WM_PLACE:-0} \
            NAC_RT_EPOCH=${NAC_RT_EPOCH:-0} \
            NAC_RT_NAV_TICK_MS=${NAC_RT_NAV_TICK_MS:-60} \
            NAC_RT_NAV_TTL_MS=${NAC_RT_NAV_TTL_MS:-1500} \
            NAC_RT_DBUS_TRACE=${NAC_RT_DBUS_TRACE:-0} \
            DBUS_SYSTEM_BUS_ADDRESS="$nac_bus" DBUS_SESSION_BUS_ADDRESS="$nac_bus" \
            LD_PRELOAD="$nac_hmi_preload" \
            /usr/bin/ovip/HMIInternalApplication/HMIInternalApplication \
            -platform ${NAC_RT_QPA_PLATFORM:-minimalegl} \
            >/tmp/nac-combined-hmi.log 2>&1 &
        hmi_pid=$!
        echo "NAC_RT_COMBINED_HMI_PID=$hmi_pid"
        # Serialise the two Qt GUI stacks: do not start any app child until the
        # HMI has produced its first EGL swap (i.e. its Qt/QML/font stack is
        # up). Bounded; a dead HMI or a boot without swaps does not block the
        # lane. NAC_RT_COMBINED_HMI_WAIT overrides the timeout in seconds.
        hmi_ready=0
        hmi_wait=0
        while [ "$hmi_wait" -lt "${NAC_RT_COMBINED_HMI_WAIT:-240}" ]; do
            if grep -q 'NAC_RT_HOOK_eglSwapBuffers' /tmp/nac-combined-hmi.log 2>/dev/null; then
                hmi_ready=1
                break
            fi
            kill -0 "$hmi_pid" 2>/dev/null || break
            hmi_wait=$((hmi_wait+1))
            sleep 1
        done
        echo "NAC_RT_COMBINED_HMI_READY=$hmi_ready first_swap_wait=${hmi_wait}s"
        # Carousel-ready watcher (non-blocking): a NACI tile click must not be
        # pressed before the stock carousel item exists. The HMI opens it 5 s
        # after its first render in NAC_RT_CAROUSEL_TEST mode; the bridge logs
        # 'carousel_capture_window' at WINDOW_ATTACH. Bounded; the marker is
        # echoed on the serial console for host witnesses.
        #
        (
            carousel_wait=0
            while [ "$carousel_wait" -lt "${NAC_RT_COMBINED_CAROUSEL_WAIT:-600}" ]; do
                if grep -q 'carousel_capture_window' /tmp/nac-combined-hmi.log 2>/dev/null; then
                    echo NAC_RT_COMBINED_CAROUSEL_READY
                    exit 0
                fi
                if ! kill -0 "$hmi_pid" 2>/dev/null; then
                    echo NAC_RT_COMBINED_HMI_DIED
                    echo NAC_RT_COMBINED_HMI_LOG_BEGIN
                    tail -60 /tmp/nac-combined-hmi.log 2>/dev/null
                    echo NAC_RT_COMBINED_HMI_LOG_END
                    exit 0
                fi
                carousel_wait=$((carousel_wait+1))
                sleep 1
            done
            echo NAC_RT_COMBINED_CAROUSEL_TIMEOUT
        ) &
        # App lane(s): NAC_RT_APPS = comma-separated real binary paths.
        # Each app gets its own port (5556, 5557, ...) and its own log file.
        #
        # T-CARPLAY-7: opt-in CarPlay display-profile shim for the app child.
        # The host forwards NAC_CARPLAY_* (tools/qemu_rt3.py); when any is set
        # and the shim was staged in /tmp/nac, it is preloaded in front of the
        # stream bridge. Both are LD_PRELOAD entries; only the shim defines
        # setClientProperties, so the order is informational. Default (no
        # NAC_CARPLAY_*): LD_PRELOAD is exactly the bridge, as before.
        carplay_ld=/tmp/nac/libNacStreamBridge.so
        if [ -n "${NAC_CARPLAY_PROFILE:-}${NAC_CARPLAY_W:-}${NAC_CARPLAY_H:-}${NAC_CARPLAY_PHYS_W:-}${NAC_CARPLAY_PHYS_H:-}" ]; then
            if [ -e /tmp/nac/libNacCarPlayProfile.so ]; then
                carplay_ld="/tmp/nac/libNacCarPlayProfile.so:$carplay_ld"
                echo "NAC_RT_CARPLAY_PRELOAD=$carplay_ld profile=${NAC_CARPLAY_PROFILE:-explicit-only}"
            else
                echo "NAC_RT_CARPLAY_SHIM_MISSING path=/tmp/nac/libNacCarPlayProfile.so"
            fi
        fi
        apps_csv=${NAC_RT_APPS:-/usr/bin/ovip/Media/MediaApp}
        case "$apps_csv" in
        auto|ondemand)
            # Tile-router lane: the HMI starts now; real apps are started on
            # demand by /tmp/nac/nac-tile-apps.sh when the host clicks a tile.
            echo NAC_RT_COMBINED_APPS_ONDEMAND=1
            apps_csv=
            ;;
        esac
        combined_pids="$hmi_pid"
        n=0
        while IFS= read -r app_path; do
            [ -n "$app_path" ] || continue
            n=$((n+1))
            app_port=$((nac_app_port0 + n - 1))
            mkdir -p "$nac_cache_root/apps/$n" 2>/dev/null
            # HMI-only bridge gates MUST be cleared here. r19 exported
            # NAC_RT_PEUGEOT_WELCOME=1 / NAC_RT_CAROUSEL_TEST=1 globally (the
            # HMI needs them); busybox env inherits the parent environment, so
            # the app child inherited them too. In stream_frame() those gates
            # make capture_this_window false, which drops every app frame
            # BEFORE send_frame_packet()/stream_connect() - hence the missing
            # NAC_RT_STREAM_CONNECTED despite three real GL swaps.
            software_display /bin/busybox env QT_QPA_PLATFORM=minimalegl QSG_RENDER_LOOP=basic \
                OVIP_UIFWK_WELCOME_ANIMATION=0 OVIP_UIFWK_DUMP_QML_TREE=1 \
                QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1 \
                QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework \
                HOME=/home/root XDG_RUNTIME_DIR=/tmp XDG_CACHE_HOME="$nac_cache_root/apps/$n" \
                NAC_RT_PEUGEOT_WELCOME=0 NAC_RT_CAROUSEL_TEST=0 NAC_RT_CAROUSEL_KEEP_OPEN=0 \
                NAC_RT_STATUSBAR_SHOW=0 NAC_RT_COMPOSE=0 NAC_RT_WHDSHELL=0 NAC_RT_NAVIGATE=0 \
                NAC_RT_TRACE_HMI=0 NAC_RT_SUPPRESS_ONOFF=0 NAC_RT_WELCOME_TEST=0 \
                NAC_RT_PAYLOAD_MENU=0 NAC_RT_PAYLOAD_RESTART=0 NAC_RT_WM_PLACE=0 \
                NAC_RT_EPOCH=0 \
                DBUS_SYSTEM_BUS_ADDRESS="$nac_bus" DBUS_SESSION_BUS_ADDRESS="$nac_bus" \
                NAC_RT_DBUS_TRACE=${NAC_RT_DBUS_TRACE:-0} \
                NAC_RT_STREAM=10.0.2.2:$app_port NAC_RT_W=$NAC_RT_W NAC_RT_H=$NAC_RT_H \
                NAC_RT_SCREEN=all NAC_RT_SCREEN_DEBUG=${NAC_RT_SCREEN_DEBUG:-0} \
                NAC_QT_NATIVE_INTERFACE_FALLBACK=1 LD_PRELOAD="$carplay_ld" \
                "$app_path" -platform minimalegl \
                >"/tmp/nac-combined-app-$n.log" 2>&1 &
            ap=$!
            echo "NAC_RT_COMBINED_APP_PID_$n=$ap app=$app_path port=$app_port"
            echo "NAC_RT_COMBINED_APP_ENV n=$n peugeot_welcome=0 carousel_test=0 cache=$nac_cache_root/apps/$n"
            combined_pids="$combined_pids $ap"
        done <<EOF
$(printf '%s' "$apps_csv" | /bin/busybox tr ',' '\n')
EOF
        echo "NAC_RT_COMBINED_APPS_COUNT=$n"
        # Do NOT wait on the first process: keep EVERY HMI/app alive. `wait`
        # with all pids returns only when the last one exits, and never kills
        # or reaps a still-running process.
        wait $combined_pids
        echo "NAC_RT_COMBINED_EXIT=$?"
        exit 0
        ;;
esac

# Runtime payload menu: stage the emulator-safe payload scripts where the
# in-HMI bridge can execute them (RAM/rootfs only, never NAND or SWL).
# Native tile navigation (NAC_RT_NAVIGATE=1, opt-in, interactive mode only) is
# passed to the HMI below together with its two pacing values; the bridge
# ignores it unless NAC_RT_PAYLOAD_MENU is also enabled, so the automated
# witnesses keep their exact previous behaviour.
mkdir -p /etc/nac-payloads/scripts /run/nac-menu /run/nac-menu/defs
cp /tmp/nac/nac-payloads/scripts/*.sh /etc/nac-payloads/scripts/ 2>/dev/null
echo "NAC_PAYLOAD_SCRIPTS_STAGED=$(ls /etc/nac-payloads/scripts/*.sh 2>/dev/null | /bin/busybox wc -l)"
stage_aa_candidate_env
# Payload-lane HMI supervision, opt-in (NAC_RT_PAYLOAD_RESTART=1, default off).
# When it is on the HMI is started exactly as before but from a supervised
# wrapper that records its pid in /tmp/nac-rt-hmi.pid and, if it ever exits
# while /run/nac-menu/hmi-restart.request exists, relaunches it ONCE with the
# identical environment (software_display + LD_PRELOAD bridge included). The
# direct-HMI fallbacks below (without software_display / without the bridge)
# are never taken in that lane: they would leave the guest with an HMI that
# cannot stream, which the payload page and every witness depend on.
if [ "${NAC_RT_PAYLOAD_RESTART:-0}" = "1" ]; then
    payload_restart=1
    echo NAC_RT_PAYLOAD_RESTART_ENABLED
else
    payload_restart=0
    echo NAC_RT_PAYLOAD_RESTART_OFF
fi

. /tmp/nac/hmi-start.sh
stage_hmi_visual_assets
start_service_hooks

# The master's black-panel logic waits on NSM *and* the DisplayManager
# (com.contiautomotive.DisplayManager from DispMgrDaemon) before it shows the
# main screen. Start it next to nsm/framework/master.
start_display_stack
. /tmp/nac/software-display.sh
if ! start_software_display; then
    echo NAC_RT_XVFB_FAILED
    cat /tmp/nac-xvfb.log
    exit 1
fi

# Status-line group plugins are filtered with a RAM-only tmpfs bind in
# hmi-start.sh (no /usr write). See NAC_RT_GROUP_PLUGINS.

if [ "${NAC_NATIVE_FB:-0}" = 1 ]; then
    . /tmp/nac/native-tablet.sh
else
# slirp network: guest 10.0.2.15, host 10.0.2.2 (the frame/input channel)
insmod /lib/modules/*/kernel/drivers/net/ethernet/freescale/fec.ko 2>/dev/null
ip link set eth0 up 2>/dev/null
ifconfig eth0 10.0.2.15 netmask 255.255.255.0 up 2>/dev/null
route add default gw 10.0.2.2 2>/dev/null
# Under TCG the emulated FEC PHY can report NO-CARRIER for minutes (MDIO read
# timeouts while vCPUs contend), which silently kills every stream connect().
# Wait for carrier before starting services; re-cycle the link a few times.
i=0
while [ "$(cat /sys/class/net/eth0/carrier 2>/dev/null)" != "1" ] && [ $i -lt 90 ]; do
    i=$((i + 1))
    if [ $((i % 10)) = 0 ]; then
        ip link set eth0 down 2>/dev/null
        sleep 1
        ip link set eth0 up 2>/dev/null
    fi
    sleep 2
done
echo "NAC_RT_NET_CARRIER=$(cat /sys/class/net/eth0/carrier 2>/dev/null) after ${i} polls"
echo NAC_RT_NET_READY
fi
/tmp/nac/hello; echo "HELLO_RC=$?"
/lib/ld-linux-armhf.so.3 /tmp/nac/hello; echo "HELLO_LDSO_RC=$?"
/lib/ld-linux-armhf.so.3 --list /tmp/nac/libMinTest.so; echo "LIST_RC=$?"
LD_PRELOAD=/tmp/nac/libEmpty.so /bin/busybox echo EMPTY_PRELOAD_TEST 2>&1
LD_PRELOAD=/tmp/nac/libNacStreamBridge.so /bin/busybox sh -c 'kill -SEGV $$' 2>&1; echo "HANDLER_TEST_RC=$?"
LD_PRELOAD=/tmp/nac/libNacStreamBridge.so /bin/busybox echo BRIDGE_PRELOAD_TEST 2>&1
ps 2>/dev/null | grep -aE "dlt|nsm|Framework|Master|Surface|dbus" | head -8
echo NAC_RT_SERVICES_ABOVE

(
    supervis=$payload_restart
    last_hmi_rc=
    for attempt in $(seq 1 1200); do
        if dbus-send --system --print-reply --reply-timeout=2000 --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.NameHasOwner string:org.ovip.uifwk | grep -q 'boolean true'; then
            launch_hmi
            if [ "$supervis" = "0" ] && [ "$last_hmi_rc" != "0" ]; then
                echo NAC_RT_RETRY_NOBRIDGE
                software_display /bin/busybox env QT_QPA_PLATFORM=minimalegl QSG_RENDER_LOOP=basic OVIP_UIFWK_WELCOME_ANIMATION=1 \
                    NAC_QT_NATIVE_INTERFACE_FALLBACK=1 \
                    /usr/bin/ovip/HMIInternalApplication/HMIInternalApplication -platform minimalegl
                echo "NAC_RT_HMI_EXIT_NOBRIDGE=$?"
                echo NAC_RT_MINIMAL_TEST
                software_display /bin/busybox env QT_QPA_PLATFORM=minimal QSG_RENDER_LOOP=basic OVIP_UIFWK_WELCOME_ANIMATION=1 \
                    NAC_QT_NATIVE_INTERFACE_FALLBACK=1 \
                    /usr/bin/ovip/HMIInternalApplication/HMIInternalApplication -platform minimal
                echo "NAC_RT_HMI_EXIT_MINIMAL=$?"
            fi
            if [ "$supervis" = "0" ]; then
                exit
            fi
            # Payload lane (NAC_RT_PAYLOAD_RESTART=1): only an explicit
            # request file brings the HMI back, and only once per request. The
            # relaunch goes through the identical launch_hmi (same env, bridge,
            # software_display), never through the fallbacks above.
            if [ -f /run/nac-menu/hmi-restart.request ] && [ "$supervis" = "1" ]; then
                rm -f /run/nac-menu/hmi-restart.request
                echo "NAC_HMI_RESTART_REQUEST consumed after $last_hmi_rc"
                echo NAC_RT_HMI_RELAUNCH
                supervis=2
                launch_hmi
            else
                echo "NAC_RT_HMI_SUPERVISOR_EXIT after $last_hmi_rc (no restart request)"
            fi
            exit
        fi
        sleep 1
    done
    echo NAC_RT_MASTER_TIMEOUT
) 2>&1 | /bin/busybox tee /tmp/nac-rt-hmi.log &
# optional pipeline sanity probe: paints a colored pattern through the same bridge
if [ -n "$NAC_RT_PROBE" ]; then
    (
        for i in $(seq 1 600); do
            dbus-send --system --print-reply --reply-timeout=2000 --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.NameHasOwner string:org.ovip.uifwk 2>/dev/null | grep -q 'boolean true' && break
            sleep 1
        done
        software_display /bin/busybox env QT_QPA_PLATFORM=minimalegl NAC_RT_STREAM=10.0.2.2:${NAC_RT_PORT:-5555} NAC_RT_W=$NAC_RT_W NAC_RT_H=$NAC_RT_H NAC_RT_SWAPS=${NAC_RT_SWAPS:-8} NAC_RT_SCREEN=${NAC_RT_SCREEN:-all} NAC_RT_SCREEN_DEBUG=${NAC_RT_SCREEN_DEBUG:-0} NAC_QT_NATIVE_INTERFACE_FALLBACK=1 \
            LD_PRELOAD=/tmp/nac/libNacStreamBridge.so \
            /tmp/nac/qt-render-probe -platform minimalegl
        echo "NAC_RT_PROBE_EXIT=$?"
    ) 2>&1 | /bin/busybox tee /tmp/nac-rt-probe.log &
fi
echo NAC_RT_START_END
