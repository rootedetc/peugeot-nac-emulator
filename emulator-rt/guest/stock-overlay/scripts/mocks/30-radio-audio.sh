#!/bin/sh
# 30-radio-audio.sh — W3 real Radio/Audio stack for the NAC diagnostic lane.
#
# Sourced by rt-start.sh start_service_hooks() after the real master is up and
# before the HMI/apps start. It starts long-lived helpers in the background and
# returns immediately. Nothing here draws UI: every screen pixel still comes
# from the shipped RadioApp/AudioApp QML.
#
# What is real / what is mock:
#   real  /usr/bin/pulseaudio (system mode, stock /etc/pulse/default.pa)
#   real  /usr/bin/AudioManager + stock routing/command plugins
#   real  /usr/bin/ovip/Audio/AudioSystemAdapter, AudioSourceShmUpdater
#   mock  /tmp/nac/libNacRadioMock.so — owns the REAL brsCore D-Bus names
#         (com.continental_corporation.DBus.radioservices.RadioMessageService
#          /HwModule /TMCService) and answers the serialized radioMessage wire
#         protocol. brsCore itself needs the tuner I2C device and is not used.
#
# Env knobs (all optional):
#   NAC_RT_RADIO_AUDIO=0       disable the whole hook
#   NAC_RT_RADIO_AUDIO_APPS=1  also launch RadioApp (5562) and AudioApp (5563)
#   NAC_RT_RADIO_PORT=5562     RadioApp stream port
#   NAC_RT_AUDIO_PORT=5563     AudioApp stream port
#   NAC_MOCK_RADIO_DATA=0      radio mock handshake only (no status frames)
#   NAC_MOCK_RADIO_SECS=...    radio mock lifetime (default 36000)
#
# Markers: NAC_MOCK_AUDIO_*, NAC_MOCK_RADIO_*.

# Opt-in: other workstreams' witnesses share this initrd and should not pay for
# the audio/radio services unless they are the subject of the run.
#   NAC_STOCK_RADIO_MOCK=1 or /run/nac-full/with-radio-mock starts ONLY
#   libNacRadioMock.so (stock systemd already owns PulseAudio, AudioManager,
#   and AudioSystemAdapter in --stock-os).
#   NAC_RT_RADIO_AUDIO=1 (or the legacy NAC_RT_TILE_WAIT_SECS=4242 sentinel)
#   additionally starts the diagnostic PulseAudio/AudioManager helper stack.
NAC_RADIO_MOCK_ONLY=0
if [ "${NAC_STOCK_RADIO_MOCK:-0}" = "1" ] || [ -e /run/nac-full/with-radio-mock ]; then
    NAC_RADIO_MOCK_ONLY=1
elif [ "${NAC_RT_RADIO_AUDIO:-0}" = "1" ] || \
   [ "${NAC_RT_TILE_WAIT_SECS:-}" = "4242" ]; then
    :
else
    echo NAC_MOCK_RADIO_SKIPPED reason=disabled
    echo NAC_MOCK_AUDIO_SKIPPED reason=disabled
    return 0
fi
[ "${NAC_RT_TILE_MAX_APPS:-}" = "4243" ] && NAC_RT_RADIO_AUDIO_APPS=1

NAC_BUS=${nac_bus_addr:-${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}}
NAC_RADIO_PORT=${NAC_RT_RADIO_PORT:-5562}
NAC_AUDIO_PORT=${NAC_RT_AUDIO_PORT:-5563}
NAC_RA_WORK=/tmp/nac-radio-audio
# /var/run is a symlink to volatile/run in the stock rootfs; in the diagnostic
# lane /var is a fresh tmpfs, so the symlink target must be created explicitly.
mkdir -p "$NAC_RA_WORK" /var/volatile/run/pulse /run/pulse \
    /var/lib/pulse /tmp/home/pulse 2>/dev/null
[ -e /var/run ] || ln -s volatile/run /var/run 2>/dev/null

if [ "$NAC_RADIO_MOCK_ONLY" = "1" ]; then
    echo NAC_MOCK_AUDIO_SKIPPED reason=stock-systemd-owned
else

nac_ra_env() {
    # Common service environment: private bus + stock audio paths.
    /bin/busybox env -i \
        PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
        XDG_RUNTIME_DIR=/tmp \
        DBUS_SYSTEM_BUS_ADDRESS="$NAC_BUS" DBUS_SESSION_BUS_ADDRESS="$NAC_BUS" \
        PULSE_RUNTIME_PATH=/var/run/pulse PULSE_STATE_PATH=/var/lib/pulse \
        PULSE_SERVER=unix:/var/run/pulse/native \
        "$@"
}

nac_ra_start() {   # name command...
    name=$1; shift
    "$@" >"$NAC_RA_WORK/$name.log" 2>&1 &
    echo $! >"$NAC_RA_WORK/$name.pid"
    echo "NAC_MOCK_AUDIO_START name=$name pid=$!"
}

# ---- PulseAudio: the stock server with the stock default.pa ----------------
# default.pa tries the real ALSA card first (fails without hardware), then
# loads module-null-sink unconditionally and sets it as the default sink.
# This is the standard "null audio backend" for the emulator.
if [ -x /usr/bin/pulseaudio ] && [ -z "$(/bin/busybox pidof pulseaudio 2>/dev/null)" ]; then
    nac_ra_env /usr/bin/pulseaudio --system --disallow-exit \
        --disallow-module-loading --log-level=3 --log-target=stderr \
        >"$NAC_RA_WORK/pulseaudio.log" 2>&1 &
    echo $! >"$NAC_RA_WORK/pulseaudio.pid"
    echo "NAC_MOCK_AUDIO_PULSE_START pid=$!"
    i=0
    while [ "$i" -lt 20 ]; do
        { [ -S /var/run/pulse/native ] || [ -S /run/pulse/native ]; } && break
        i=$((i+1)); sleep 1
    done
    if [ -S /var/run/pulse/native ]; then
        echo "NAC_MOCK_AUDIO_PULSE_READY socket=/var/run/pulse/native sink=null"
    elif [ -S /run/pulse/native ]; then
        echo "NAC_MOCK_AUDIO_PULSE_READY socket=/run/pulse/native sink=null"
    else
        echo "NAC_MOCK_AUDIO_PULSE_FAIL socket_missing=1 log=$NAC_RA_WORK/pulseaudio.log"
    fi
else
    echo "NAC_MOCK_AUDIO_PULSE_SKIPPED already_running_or_absent"
fi

# ---- AudioSourceShmUpdater first (stock unit: Before=media-audiomanager) --
if [ -x /usr/bin/ovip/Audio/AudioSourceShmUpdater ] && \
   [ -z "$(/bin/busybox pidof AudioSourceShmUpdater 2>/dev/null)" ]; then
    nac_ra_start audioshmupdater nac_ra_env /usr/bin/ovip/Audio/AudioSourceShmUpdater
else
    echo "NAC_MOCK_AUDIO_SHM_UPDATER_SKIPPED"
fi

# ---- AudioManager: the real GENIVI audio manager --------------------------
if [ -x /usr/bin/AudioManager ] && [ -z "$(/bin/busybox pidof AudioManager 2>/dev/null)" ]; then
    nac_ra_start audiomanager nac_ra_env /usr/bin/AudioManager \
        -c/usr/lib/libpluginController.so \
        -r/usr/lib/audiomanager/routing \
        -l/usr/lib/audiomanager/command
else
    echo "NAC_MOCK_AUDIO_MANAGER_SKIPPED already_running_or_absent"
fi

# ---- Real sound generator (SoundGen/SoundGeneratorInterface) --------------
if [ -x /usr/bin/ovip/Audio/SoundGenerator ] && \
   [ -z "$(/bin/busybox pidof SoundGenerator 2>/dev/null)" ]; then
    nac_ra_start soundgenerator nac_ra_env /usr/bin/ovip/Audio/SoundGenerator
else
    echo "NAC_MOCK_AUDIO_SOUND_GENERATOR_SKIPPED"
fi

if [ -x /usr/bin/ovip/Audio/AudioSystemAdapter ] && \
   [ -z "$(/bin/busybox pidof AudioSystemAdapter 2>/dev/null)" ]; then
    nac_ra_start audiosystemadapter nac_ra_env /usr/bin/ovip/Audio/AudioSystemAdapter
else
    echo "NAC_MOCK_AUDIO_SYSTEM_ADAPTER_SKIPPED"
fi
fi

# ---- Mock tuner/radio middleware (real brsCore names + wire format) --------
# libNacRadioMock.so writes NAC_MOCK_RADIO_* to stderr. Keep a copy in
# radio-mock.log, but tee onto the unit stdout/stderr so the markers reach
# the console and (with the radio-mock journal drop-in) the systemd journal.
# report.sh greps journalctl -u nac-mock-radio.service for those lines.
nac_radio_publish_markers() {
    log="$NAC_RA_WORK/radio-mock.log"
    i=0
    while [ "$i" -lt 20 ]; do
        if [ -f "$log" ] && grep -q 'NAC_MOCK_RADIO_SERVICE_READY' "$log" 2>/dev/null; then
            break
        fi
        i=$((i + 1))
        sleep 1
    done
    if [ -f "$log" ]; then
        grep -a 'NAC_MOCK_RADIO_SERVICE_READY' "$log" 2>/dev/null | tail -n 1
        grep -a 'NAC_MOCK_RADIO_PRESETS' "$log" 2>/dev/null | tail -n 1
        grep -a 'NAC_MOCK_RADIO_CMD' "$log" 2>/dev/null | tail -n 3
        if grep -q 'NAC_MOCK_RADIO_SERVICE_READY' "$log" 2>/dev/null; then
            echo "NAC_MOCK_RADIO_MARKERS_VISIBLE source=journal+console+log"
        else
            echo "NAC_MOCK_RADIO_MARKERS_PENDING log=$log"
        fi
    fi
}

if [ -e /tmp/nac/libNacRadioMock.so ] && \
   ! { [ -s "$NAC_RA_WORK/radio-mock.pid" ] && \
       kill -0 "$(cat "$NAC_RA_WORK/radio-mock.pid" 2>/dev/null)" 2>/dev/null; }; then
    radio_log="$NAC_RA_WORK/radio-mock.log"
    : > "$radio_log"
    /bin/busybox env -i \
        PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root XDG_RUNTIME_DIR=/tmp \
        DBUS_SYSTEM_BUS_ADDRESS="$NAC_BUS" DBUS_SESSION_BUS_ADDRESS="$NAC_BUS" \
        NAC_MOCK_RADIO_SECS="${NAC_MOCK_RADIO_SECS:-36000}" \
        NAC_MOCK_RADIO_DATA="${NAC_MOCK_RADIO_DATA:-1}" \
        LD_PRELOAD=/tmp/nac/libNacRadioMock.so \
        /bin/busybox sleep 100000 2>&1 | /bin/busybox tee "$radio_log" &
    radio_pid=$!
    echo "$radio_pid" >"$NAC_RA_WORK/radio-mock.pid"
    if [ "$NAC_RADIO_MOCK_ONLY" = "1" ]; then
        echo "NAC_MOCK_RADIO_START pid=$radio_pid service=RadioMessageService mode=stock-only"
    else
        echo "NAC_MOCK_RADIO_START pid=$radio_pid service=RadioMessageService"
    fi
    nac_radio_publish_markers
elif [ -s "$NAC_RA_WORK/radio-mock.pid" ] && \
     kill -0 "$(cat "$NAC_RA_WORK/radio-mock.pid" 2>/dev/null)" 2>/dev/null; then
    echo "NAC_MOCK_RADIO_ALREADY_RUNNING pid=$(cat "$NAC_RA_WORK/radio-mock.pid")"
    nac_radio_publish_markers
else
    echo "NAC_MOCK_RADIO_MISSING path=/tmp/nac/libNacRadioMock.so"
fi

if [ "$NAC_RADIO_MOCK_ONLY" = "1" ]; then
    # Optional shipped RadioApp start. Default non-mock boots never source
    # this branch. The mock hook itself runs as soon as D-Bus is up, which is
    # before nac-broker / UIAP. Starting RadioApp then applied the FM station
    # list into an HMI that was not ready and the shipped process SEGV'd.
    # Wait until broker + UIAP are active, then --no-block so this unit can
    # stay alive. zz-nac-stock-radio-tcg.conf also After=/Wants= those units.
    if [ -x /usr/bin/systemctl ] || [ -x /bin/systemctl ]; then
        radio_wait=0
        radio_uiap=unknown
        radio_broker=unknown
        while [ "$radio_wait" -lt 600 ]; do
            radio_uiap=$(systemctl is-active ovip-sys-hmi-uifwkappprocess.service 2>/dev/null || true)
            radio_broker=$(systemctl is-active nac-broker.service 2>/dev/null || true)
            if [ "$radio_uiap" = "active" ] && [ "$radio_broker" = "active" ]; then
                break
            fi
            radio_wait=$((radio_wait + 1))
            sleep 1
        done
        echo "NAC_STOCK_RADIO_APP_WAIT uiap=${radio_uiap:-unknown} broker=${radio_broker:-unknown} waited=${radio_wait}s"
        if systemctl --no-block start ovip-sys-radio-app.service >/dev/null 2>&1; then
            echo "NAC_STOCK_RADIO_APP_START unit=ovip-sys-radio-app.service mode=optional"
        else
            echo "NAC_STOCK_RADIO_APP_START_PENDING unit=ovip-sys-radio-app.service"
        fi
    else
        echo "NAC_STOCK_RADIO_APP_START_SKIPPED reason=no-systemctl"
    fi
    return 0
fi

# ---- Optional real app launch (dedicated stream ports) --------------------
# In the combined lane the HMI must get its first swap first; starting two Qt
# GUI stacks at once was the r19 fontconfig crash. The app lane has no HMI, so
# it can start immediately after the mock service is up.
nac_start_app() {   # tag port binary log
    tag=$1 port=$2 bin=$3 log=$4
    [ -x "$bin" ] || { echo "NAC_MOCK_${tag}_APP_MISSING path=$bin"; return 1; }
    (
        cd "${bin%/*}" 2>/dev/null || cd /
        /bin/busybox env -i \
            PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
            XDG_RUNTIME_DIR=/tmp XDG_CACHE_HOME=/tmp/nac-qtcache/apps/"$tag" \
            QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1:/usr/lib/qt5/qml \
            QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework \
            QT_QPA_PLATFORM=minimalegl QSG_RENDER_LOOP=basic \
            OVIP_UIFWK_WELCOME_ANIMATION=0 OVIP_UIFWK_DUMP_QML_TREE=1 \
            DBUS_SYSTEM_BUS_ADDRESS="$NAC_BUS" DBUS_SESSION_BUS_ADDRESS="$NAC_BUS" \
            NAC_RT_W=${NAC_RT_W:-1920} NAC_RT_H=${NAC_RT_H:-720} \
            NAC_RT_SCREEN=all NAC_RT_SCREEN_DEBUG=0 \
            NAC_RT_PEUGEOT_WELCOME=0 NAC_RT_CAROUSEL_TEST=0 NAC_RT_CAROUSEL_KEEP_OPEN=0 \
            NAC_RT_SUPPRESS_ONOFF=0 NAC_RT_TRACE_HMI=0 NAC_RT_PAYLOAD_MENU=0 \
            NAC_RT_NAVIGATE=0 NAC_RT_WHDSHELL=0 NAC_RT_COMPOSE=0 \
            NAC_RT_STATUSBAR_SHOW=0 NAC_RT_WM_PLACE=0 \
            NAC_RT_PAYLOAD_RESTART=0 NAC_RT_EPOCH=0 \
            NAC_QT_NATIVE_INTERFACE_FALLBACK=1 \
            LD_LIBRARY_PATH=/tmp/nac-mesa-client LIBGL_DRIVERS_PATH=/tmp/nac/mesa/dri \
            EGL_PLATFORM=x11 DISPLAY=:0 LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=softpipe \
            LD_PRELOAD=/tmp/nac/libNacStreamBridge.so \
            "$bin" -platform minimalegl >>"$log" 2>&1
    ) &
    echo $! >"$NAC_RA_WORK/${tag}.pid"
    echo "NAC_MOCK_${tag}_APP_START pid=$! port=$port bin=$bin"
}

# Master ScreenManager show helper (W4's real shm registry reader). Radio has
# no domain show method; its LUC/screen path is the master's requestShow.
NAC_RA_SHOW_SO=/tmp/nac/services.d/libNacShmShow.so
nac_ra_keyfile() {
    for f in /tmp/qipc_sharedmemory_shmscreensuifwkovip* \
             "${TMPDIR:-/nonexistent}"/qipc_sharedmemory_shmscreensuifwkovip*; do
        [ -e "$f" ] || continue
        echo "$f"
        return 0
    done
    return 1
}
nac_ra_show() {   # name wait
    [ -e "$NAC_RA_SHOW_SO" ] || { echo "NAC_MOCK_SHOW_SKIPPED reason=no_helper name=$1"; return 1; }
    keyfile=$(nac_ra_keyfile)
    NAC_SHMSHOW_ACTION=show NAC_SHMSHOW_NAME="$1" \
        NAC_SHMSHOW_WAIT_SECS="${2:-60}" NAC_SHMSHOW_KEYFILE="$keyfile" \
        LD_PRELOAD="$NAC_RA_SHOW_SO" DBUS_SYSTEM_BUS_ADDRESS="$NAC_BUS" \
        /bin/busybox true
}
nac_audio_domain_show() {
    i=0
    while [ "$i" -lt 30 ]; do
        dbus-send --system --type=method_call --reply-timeout=1000 \
            --dest=com.ovip.interHMI.Communication.AudioHMI \
            /com/ovip/interHMI/Communication/AudioHMI \
            com.ovip.interHMI.Communication.AudioHMI.sltRequestShowZoneAudio \
            int32:0 int32:0 2>/dev/null && {
                echo "NAC_MOCK_AUDIO_SHOW via=domain AudioHMI.sltRequestShowZoneAudio"
                return 0
            }
        i=$((i+1)); sleep 1
    done
    echo "NAC_MOCK_AUDIO_SHOW_FAIL via=domain"
    return 1
}

if [ "${NAC_RT_RADIO_AUDIO_APPS:-0}" = "1" ]; then
    (
        if [ "${NAC_RT_MODE:-hmi}" = "combined" ]; then
            i=0
            while [ "$i" -lt 240 ]; do
                grep -q 'NAC_RT_HOOK_eglSwapBuffers' /tmp/nac-combined-hmi.log 2>/dev/null && break
                i=$((i+1)); sleep 1
            done
            sleep 5
        else
            sleep 5
        fi
        nac_start_app radio "$NAC_RADIO_PORT" /usr/bin/ovip/Radio/RadioApp \
            "$NAC_RA_WORK/radio-app.log"
        nac_start_app audio "$NAC_AUDIO_PORT" /usr/bin/ovip/Audio/AudioApp \
            "$NAC_RA_WORK/audio-app.log"
        sleep 15
        # Both are real stock show paths: master requestShow for the registered
        # Radio screen, the Audio app's own domain method for Audio.
        nac_ra_show 'RADIO_0001SkinLogic.qml' "${NAC_MOCK_RADIO_SHOW_WAIT:-90}" \
            && echo "NAC_MOCK_RADIO_SHOW via=master requestShow" \
            || echo "NAC_MOCK_RADIO_SHOW_PENDING"
        nac_audio_domain_show
        sleep 2
        nac_ra_show 'AUDIO_0001SkinLogic.qml' 20 \
            && echo "NAC_MOCK_AUDIO_SHOW via=master requestShow screen=AUDIO_0001" \
            || { nac_ra_show 'AUDIO_0009SkinLogic.qml' 20 \
                 && echo "NAC_MOCK_AUDIO_SHOW via=master requestShow screen=AUDIO_0009" \
                 || echo "NAC_MOCK_AUDIO_SHOW_PENDING"; }
    ) &
    echo "NAC_MOCK_RADIO_AUDIO_APPS_SCHEDULED radio=$NAC_RADIO_PORT audio=$NAC_AUDIO_PORT"
else
    echo "NAC_MOCK_RADIO_AUDIO_APPS_OFF (set NAC_RT_RADIO_AUDIO_APPS=1 to launch)"
fi
