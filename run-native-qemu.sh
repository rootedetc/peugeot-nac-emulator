#!/bin/sh
# run-native-qemu.sh — native (TCG) QEMU lane for the shipped NAC WHD OS.
#
# --stock-os (shipped rootfs, shipped HMI, optional RAM-only overlays). Every
# lane is RAM/disposable: QEMU snapshot=on, nothing written to NAND/eMMC/SWL,
# no firmware, QML or binary edits.
#
# One clean command for the interactive Stock UI (Cocoa window on macOS, SDL
# window on Linux when a display server is reachable), zero env vars needed:
#
#   sh tools/qemu_gate.sh ./run-native-qemu.sh --stock-ui
#
# The bare command is that lane: `./run-native-qemu.sh` (no flags, no env) boots
# the complete native NAC -- Stock UI lanes, virtual car, /dev/persist, VUC RTP
# inject queue, lvds/touch input, HMI app set -- and --stock-os stays available
# for the minimal bare-systemd lane.
#
# Usage:
#   ./run-native-qemu.sh                             full native NAC (UI lanes)
#   ./run-native-qemu.sh --scale 2                   same, frame fitted to screen
#   ./run-native-qemu.sh --headless                  same lane, no window
#   ./run-native-qemu.sh --full                      stock UI + phone/Wi-Fi and radio mocks
#                 One command on macOS Cocoa and Linux SDL2 (through the gate).
#   ./run-native-qemu.sh --connectivity-mocks        phone/Wi-Fi mocks only
#   ./run-native-qemu.sh --full --audio-live --usb-mp3 MUSIC --nav-map MAP
#                 Add host audio, local MP3 media and an owner-supplied map.
#                 TomTom owner maps need PSA.NKS to decrypt map tiles.
#   ./run-native-qemu.sh --stock-os --prepare-only   assemble/print, never boot
#   ./run-native-qemu.sh --stock-os                  minimal lane (no UI/vcar)
#   ./run-native-qemu.sh --stock-ui                  alias of the bare default
#   --savevm DIR  Start with a new private snapshot directory (POSIX host;
#                 Linux uses --headless or --display sdl). Once ready, run
#                 python3 tools/native_snapshot.py save DIR/qmp
#   --loadvm DIR  Resume nac-ready with identical hardware and overlay options.
#                 Requires the patched binary and qemu-img. Keep DIR private.
#                 Prints inspect topology, NAC_VUC_HOME and quick-button paths.
#   ./run-native-qemu.sh --stock-ui --no-vcar        Stock OS UI, no virtual car
#                                                    (--vcar is the default)
#   ./run-native-qemu.sh --stock-ui --usb-mp3 song.mp3 --audio-live
#                                                    USB MP3 + live host audio
#                                                    (storage on usb-bus.0;
#                                                     usb-audio on usb-bus.1)
#   ./run-native-qemu.sh --stock-ui --radio-mock     opt-in libNacRadioMock.so
#                                                    (same as NAC_STOCK_RADIO_MOCK=1)
#   ./run-native-qemu.sh --stock-ui --nav-map IMG    attach owner Navigation map
#                                                    image strictly readonly=on
#                                                    (also NAC_NAV_MAP_IMG;
#                                                     optional NAC_NAV_MAP_DIR
#                                                     for paired preflight when
#                                                     debugfs is absent)
#   ./run-native-qemu.sh --stock-ui --audio-live --audio-serial
#                                                    legacy ttymxc1 UART
#                                                    witness bridge (opt-in)
#   ./run-native-qemu.sh --stock-ui --mem 2G         custom guest RAM size
#   NAC_NATIVE_PRINT_ARGV=1 --stock-os --headless    print the assembled QEMU
#                                                    argv, never boot (tests)
#   ./run-native-qemu.sh --net                       force emulated Ethernet
#   ./run-native-qemu.sh --no-net                    keep `-nic none` (opt-out)
#   ./run-native-qemu.sh --help                      launch options
#
# The default lane is interactive, so it also arms the emulated Ethernet NIC
# (`-nic user,model=imx.enet,ipv4=on,ipv6=on`, slirp) whenever the pinned QEMU has the
# user-mode back end; `--no-net` / NAC_NATIVE_NET=0 opt out and a headless lane
# keeps `-nic none` so the smoke/tests argv stays byte-identical. A QEMU built
# without libslirp degrades to `-nic none` with one marker line on that default
# path (an explicit --net still fails closed with the rebuild hint).
#
# --net (or NAC_NATIVE_NET=1) replaces the default `-nic none` with QEMU's
# user-mode (slirp) back end bound to the SoC's only NIC model, so the modeled
# `imx.enet` FEC gets a peer, the guest's eth0 is 10.0.2.15/24 behind 10.0.2.2,
# and connmand has an online uplink. Default (unset/0) is byte-identical:
# `-nic none` is still the argv every earlier lane boots with.
#   NAC_NATIVE_NET_HOSTFWD  host->guest TCP forwards, whitespace and/or comma
#                           separated, e.g. `tcp::5555-:5555` (= host
#                           127.0.0.1:5555 -> guest 10.0.2.15:5555). Use one per
#                           port you need on the host (CarPlay RTSP 7000-7100,
#                           SSH 22, a debug port). UDP is refused on purpose:
#                           QEMU's slirp rejects `hostfwd=udp`, so the guest's
#                           mDNS/Bonjour (UDP 5353) can never be queried from the
#                           host; Bonjour evidence is a guest-side capture.
#   NAC_NATIVE_NET_BACKEND  `user` (the only wired back end; default).
# The back end must exist in the pinned binary: `-netdev user` comes from
# libslirp and is dropped when QEMU was configured without it (this repo's
# build is such a binary until libslirp is installed -- macOS: brew install
# libslirp, Debian/Ubuntu: apt install libslirp-dev, then
# QEMU_SRC=/tmp/nac-native-11.1.4 rm -rf .../build-arm; sh
# tools/build_qemu_native.sh). The launcher asks the binary itself with the
# offline `-netdev help` (never boots) and fails closed with that hint instead
# of letting QEMU report a terse parser error. The resolved NIC is reported as
# `NAC_NATIVE_NET nic=...` and, for the offline argv witness, as
# `NAC_NATIVE_ARGV_NIC -nic ...`.
#
# --stock-ui (alias --interactive) is the DEFAULT and = --stock-os plus the
# proven Stock-UI lanes, each still overridable by an explicit env value (an
# explicit 0 wins). --stock-os (or --no-ui) drops back to the minimal lane; the
# last of --stock-os/--stock-ui on the command line wins:
#   NAC_STOCK_GAL_SHIM=1  NAC_STOCK_GALCORE_STUB=1  NAC_STOCK_LVDS=1
#   NAC_STOCK_INPUT=1     NAC_STOCK_MT_TOUCH=1
#   NAC_STOCK_HMI_APPS=1  the stock HMI app set loads without any extra export
#   NAC_STOCK_VCAR=1      virtual car (statusline/vcar) overlay; --no-vcar opts
#                         out, NAC_STOCK_VCAR=0 does the same. The overlay packs a
#                         libNacMockVehicle.so built from this checkout (see the
#                         vcar block below), so the guest never runs the stale
#                         copy baked into rt-stock-full.cpio.gz.
#   NAC_TCG_WATCHDOG=1    sets WatchdogSec=0 in RAM for stock HMI + audio units.
#                         Start budgets are 300s, except 90s for display manager
#                         and 600s for the VUC-sync UI master. TCG runs far
#                         below hardware speed, so systemd's watchdog SIGABRT-kills
#                         HMIInternalApplication/audio mid-session (a multi-100 MB
#                         core dump that freezes the VM). Armed by default on the
#                         --stock-ui lane; an explicit NAC_TCG_WATCHDOG=0 opts out.
#   NAC_TCG_RADIO_BUDGET=1 extends only brs-amfmcore.service's start deadline to
#                         600s in RAM (the shipped unit inherits systemd's 90s
#                         default and systemd aborted brsCore with Result=timeout
#                         under TCG). The unit arms no watchdog, so WatchdogUSec
#                         stays 0 and brsCore must still notify readiness. Off
#                         unless set: no radio readiness or timeout change is
#                         claimed by the stock-UI lane.
#   --radio-mock / NAC_STOCK_RADIO_MOCK=1: enables standalone libNacRadioMock.so
#                         via nac-mock-radio.service (without duplicating stock
#                         PulseAudio/AudioManager/AudioSystemAdapter) and masks
#                         the hardware-only brs-amfmcore.service in RAM so it
#                         cannot D-Bus-activate and stall without Dirana3/TEF
#                         tuner hardware. Off by default.
# and a window: -display cocoa on Darwin, and on Linux the SDL window whenever a
# display server is reachable (DISPLAY or WAYLAND_DISPLAY set and the pinned
# QEMU has the sdl backend), so `--stock-ui` alone opens the native window.
# --headless, --display none or NAC_NATIVE_DISPLAY keep the clean fallback
# (serial console only, which is what tools/native_qemu_smoke.py wants).
#
# SDL2 on Linux: when the session advertises Wayland (WAYLAND_DISPLAY) and the
# caller did not pin SDL_VIDEODRIVER, an SDL lane exports SDL_VIDEODRIVER=wayland.
# SDL2's default driver under a Wayland session is x11/XWayland and that path
# segfaults on this QEMU build; the explicit wayland driver does not.
#
# --scale <n> mirrors run-real.sh's window scale (2 = half size). The LCDIF
# panel is a fixed 1920x720 device (tools/native-lcdif.dtsi). QEMU's Cocoa
# backend has no numeric scale, so n=1 keeps 1:1 pixels (plain "-display
# cocoa", byte-identical argv to the earlier lanes) and n>1 turns on the
# backend's zoom-to-fit (frame fitted to the screen). QEMU 11.1.4 SDL has no
# zoom-to-fit suboption, so an SDL headed lane maps the same --scale n>1 /
# --zoom-to-fit request onto -full-screen (the 1920x720 panel fitted to the
# host display). --zoom-to-fit and --no-zoom-to-fit set that choice
# explicitly on both backends.
#
# --print-config resolves every flag/env default, prints one line and exits:
# no gate, no asset scan, no boot (used by tools/test_native_qemu.py).
#
# NAC_STOCK_AEC_WATCH=1 (stock only): passive AEC signal capture on the
# guest console, starting before the stock AFW unit.
# NAC_STOCK_AUDIO_NULL=0|1 (stock only): use the shipped null sink with a RAM-only
# PulseAudio config. The readiness probe checks the native socket and sink.
# NAC_STOCK_VUC_AUDIO_OFFLINE=0|1 (stock only): report the unavailable VUC
# transmit path to AudioSystemAdapter and stage its disposable persistence table.
# Defaults to 1 in any stock lane with the GAL shim (the unified --stock-os
# overlay included): the virtual board has no VUC audio TX peer, so without
# the shim the adapter blocks on the missing encoder and systemd's stock
# WatchdogSec=30 kills it mid-session, dropping the AudioConfig provider the
# HMI calls synchronously.
# --audio-live uses the genuine hardware path: QEMU `usb-audio` on the same
# ChipIdea bus the verified usb-tablet uses. The shipped 3.10.53 rootfs carries
# kernel/sound/usb/snd-usb-audio.ko and modules.alias has the generic USB audio
# class alias (ic01isc01), so stock udev/ALSA/PulseAudio claim it with no guest
# change -- real-time, unlike the 115200-baud ttymxc1 witness bridge.
#   NAC_AUDIO_BACKEND   host audiodev (coreaudio|pa|pipewire|alsa|wav|none);
#                       default: coreaudio on macOS, pa on Linux, and `none`
#                       for any headless lane, so a windowless boot never fails
#                       on a missing sound server.
#   NAC_AUDIO_WAV_TEE   capture the USB-audio stream to a WAV file on the host
#                       (uses the wav audiodev; works headless, no server).
#   NAC_AUDIO_SERIAL=1  (or --audio-serial) keep the OLD witness lane: guest
#                       module-pipe-sink -> /dev/ttymxc1 -> -serial socket ->
#                       streamer. Slower than real time, kept only for proof.
#   NAC_AUDIO_USB_PROBE=auto|1|0  auto (default) asks the pinned QEMU binary
#                       whether it can attach a full-speed usb-audio device to the
#                       high-speed Chipidea port; 1/0 pins the verdict. On a
#                       binary that cannot, the lane prints
#                       NAC_NATIVE_AUDIO_FALLBACK reason=qemu-usb-fs-unsupported
#                       and uses the ttymxc1 witness bridge, so no lane fails.
#                       Boundary (verified against v11.1.4): QEMU EHCI ports are
#                       USB_SPEED_MASK_HIGH only and split transfers are TODO,
#                       while usb-audio is USB 1.0 full speed -> realize fails.
#   NAC_AUDIO_STREAMER / NAC_AUDIO_PLAYER apply to that serial witness lane.
#   NAC_AUDIO_SOCK keeps exposing the serial socket without the streamer.
# Lane 3 VUC/persist hook (NAC_STOCK_VUC_PERSIST, strict 0|1, --stock-os only):
# 1 sources tools/native_vuc_persist_hook.sh, which may set vuc_cpio (an extra
# initramfs archive, appended last) and vuc_qemu_args (extra QEMU argv, e.g. a
# disposable snapshot=on drive — never a writable firmware image). The default
# 0 sources nothing and changes no argv; 1 with the hook missing fails here,
# before any build. NAC_STOCK_VUC_HOOK overrides the hook path (offline tests).
#
# Every stock boot (--stock-os / --stock-ui / --vcar) turns this lane on: the
# shipped Data-mnt-wt.mount mounts /dev/persist at /Data/mnt-wt, and -M
# sabrelite has no eMMC/NAND persist partition, so the lane attaches a
# disposable 8 MiB ext4 image (snapshot=on, discarded on exit) whose medium
# the RAM-only guest shim aliases to /dev/persist. /Data/mnt-wt then mounts
# read-write out of the box and vcar-seed.sh stops reporting
# VCAR_CALIBRATION_SKIPPED_no_snapshot_mount. Solo persist sits on usb-bus.1.
# When --usb-mp3 and/or --nav-map also attach USB storage, every medium shares
# one usb-bot controller on usb-bus.0 (scsi-hd LUNs) so QEMU 11.1.4 does not
# abort in vmstate_register_with_alias_id. The persist disk is identified by
# filesystem label, never by its sdX letter. A host without mkfs.ext4 degrades
# to the tmpfs /Data with a warning instead of failing the boot;
# NAC_STOCK_VUC_PERSIST=0 opts out. On macOS the keg-only Homebrew e2fsprogs
# sbin dirs are searched as well as PATH; on Linux /usr/sbin and /sbin are
# searched when a non-root PATH omits them.
#
# NAC_VUC_INJECT_PATH (host-only, exported, never an argv word) names the queue
# of complete RTP frames the opt-in VUC-synced QEMU clocks to the guest's
# ECSPI1 /dev/vuc_* path. It is armed on --stock-ui, --vcar and
# NAC_NATIVE_VUC_SYNC=1, and by an explicit NAC_VUC_INJECT_PATH on any lane;
# otherwise the queue is a per-run file in this run's private temp dir. One
# marker line names it:
#   NAC_VUC_INJECT path=/tmp/nac-native.XXXXXXXX/nac-vuc-inject.hex
# Write frames from the host with tools/native_vuc_rtp.py:
#   python3 tools/native_vuc_rtp.py --queue PATH home
#   python3 tools/native_vuc_rtp.py --queue PATH can <hex>
#   (home|lc|sync|key <hex>|can <hex>|chan <n> <hex>; --dry-run prints only)
# NAC_VUC_TX_CAPTURE_PATH (host-only, exported, never an argv word, opt-in)
# names a file the patched ECSPI1 peer appends guest->host CAN/RTP frames to as
# one hex line per validated frame. Unset means the peer skips the capture path
# entirely (zero overhead); when set the launcher prints one
#   NAC_VUC_TX path=/tmp/nac-native.XXXXXXXX/nac-vuc-tx.hex
# marker so a bridge (tools/native_vuc_rtp.py --connect-tcp, cockpit/native_cockpit.py
# --tx-capture) can tail guest TX frames back into the host BSI.
# NAC_VUC_HOME_TRIGGER_PATH keeps its old HOME-counter semantics on every lane.
#
# Requires the staged native assets from README.md. NAC_ASSETS may point to a
# populated main checkout when launching from an isolated worktree.
# NAC_RT_SMP selects 1–4 vCPUs (default 4).
set -eu

# Strip only the architecture selector before native setup, preserving argv order.
_nac_arch=${NAC_ARCH-native}
_nac_remaining=$#
while [ "$_nac_remaining" -gt 0 ]; do
    _nac_remaining=$((_nac_remaining - 1))
    case "$1" in
        --arch)
            [ "$_nac_remaining" -gt 0 ] || { echo "--arch requires native or fast-usermode" >&2; exit 2; }
            _nac_arch=$2
            shift
            _nac_remaining=$((_nac_remaining - 1)) ;;
        --arch=*) _nac_arch=${1#*=} ;;
        *) set -- "$@" "$1" ;;
    esac
    shift
done
case "$_nac_arch" in
    native) ;;
    fast-usermode)
        SCRIPT_DIR=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
        exec python3 "$SCRIPT_DIR/tools/fast_usermode.py" run "$@" ;;
    *) echo "Invalid --arch '$_nac_arch' (expected native or fast-usermode)" >&2; exit 2 ;;
esac
# Host umask must not leak into appended RAM initramfs archives: the guest
# wayland.service runs as User=graphic and must traverse /tmp/nac (helpers,
# compositor-scoped libGAL shim). A restrictive host umask (e.g. 0007) otherwise
# packs directories as 0770 root:root and silently forces stock libGAL.
umask 022
# Shared host cache root for derived artifacts (packed overlays, probe
# verdicts, ...). Callers can override it; the default matches the historical
# XDG per-user cache used by the USB-audio probe. NAC_BUILD_CACHE=0 disables
# every consumer of this cache (the builders then take the direct path).
if [ -z "${HOST_CACHE_DIR:-}" ]; then
    _cache_home=${XDG_CACHE_HOME:-${HOME:-}}
    if [ -n "$_cache_home" ]; then
        HOST_CACHE_DIR=$_cache_home/psa-nac-emulator
    fi
fi
if [ -n "${HOST_CACHE_DIR:-}" ]; then
    export HOST_CACHE_DIR
fi
unset _cache_home
# Homebrew e2fsprogs is keg-only on macOS: mkfs.ext4/debugfs live under
# opt/e2fsprogs/sbin and are otherwise invisible to PATH lookups. Prepend
# those dirs when they exist so persist staging and nav-map debugfs dumps
# keep working; a host without them still degrades the same way as before.
if [ "$(uname -s)" = Darwin ]; then
    for _e2fs_sbin in /opt/homebrew/opt/e2fsprogs/sbin /usr/local/opt/e2fsprogs/sbin; do
        if [ -d "$_e2fs_sbin" ]; then
            PATH="$_e2fs_sbin:$PATH"
        fi
    done
    export PATH
    unset _e2fs_sbin
elif [ "$(uname -s)" = Linux ]; then
    PATH="/usr/sbin:/sbin:/usr/local/sbin:$PATH"
    export PATH
fi
orig_pwd=$PWD
cd "$(dirname "$0")"
mode=default
prepare_only=0
# The bare command is the full native NAC: stock_ui=1 unless --stock-os says
# otherwise (see also the --stock-os/--no-ui handling below).
stock_ui=1
fast_cold=${NAC_FAST_COLD_BOOT:-0}
full_lane=0
light=0
light_no_nav=0
display_flag=
scale=1
zoom_to_fit=
snapshot_mode=
cold_boot=0
print_config=0
usb_mp3=
usb_host=
nav_map=${NAC_NAV_MAP_IMG:-}
nav_map_dir=${NAC_NAV_MAP_DIR:-}
nav_map_label=${NAC_NAV_MAP_LABEL:-NAC_OWNER_NAV}
nav_map_manifest=${NAC_NAV_MAP_MANIFEST:-}
nav_map_fmt=
audio_live=0
audio_serial=0
vcar_flag=0
mem_flag=
net_flag=
while [ "$#" -gt 0 ]; do
    case $1 in
        --cold-boot|--no-snapshot) cold_boot=1; shift ;;
        --savevm|--loadvm)
            if [ "$#" -lt 2 ] || [ -z "$2" ]; then
                echo "run-native-qemu.sh: $1 needs a snapshot directory" >&2
                exit 2
            fi
            case "$2" in
                -*) echo "run-native-qemu.sh: $1 needs a snapshot directory (got '$2')" >&2
                    exit 2 ;;
            esac
            if [ -n "$snapshot_mode" ]; then
                echo "run-native-qemu.sh: --savevm and --loadvm cannot be combined" >&2
                exit 2
            fi
            snapshot_mode=$1
            case "$2" in /*) snapshot_dir=$2 ;; *) snapshot_dir=$orig_pwd/$2 ;; esac
            shift 2 ;;
        --stock-os|--no-ui) mode=stock; stock_ui=0; shift ;;
        --stock-ui|--interactive) stock_ui=1; shift ;;
        --full)
            stock_ui=1
            full_lane=1
            export NAC_STOCK_CONNECTIVITY_MOCKS=1 NAC_STOCK_RADIO_MOCK=1
            shift ;;
        --fast-cold) fast_cold=1; shift ;;
        --light) light=1; shift ;;
        --light-no-nav) light=1; light_no_nav=1; shift ;;
        --prepare-only) prepare_only=1; shift ;;
        --headless) display_flag=none; shift ;;
        --display)
            [ "$#" -ge 2 ] || { echo "run-native-qemu.sh: --display needs a value" >&2; exit 2; }
            display_flag=$2; shift 2 ;;
        --display=*) display_flag=${1#--display=}; shift ;;
        --scale)
            [ "$#" -ge 2 ] || { echo "run-native-qemu.sh: --scale needs a value" >&2; exit 2; }
            scale=$2; shift 2 ;;
        --scale=*) scale=${1#--scale=}; shift ;;
        --zoom-to-fit) zoom_to_fit=on; shift ;;
        --no-zoom-to-fit) zoom_to_fit=off; shift ;;
        --usb-host|--usb-host=*)
            [ -z "$usb_host" ] || { echo "--usb-host accepts one device" >&2; exit 2; }
            case "$1" in
                --usb-host) shift; usb_host=${1:-} ;;
                *) usb_host=${1#*=} ;;
            esac
            # Zero fields act as wildcards in QEMU's USB auto-attach filter.
            case "$usb_host" in
                0000:*|*:0000|*:*:*|*[!0123456789abcdefABCDEF:]*) ;;
                ????:????) shift; continue ;;
            esac
            echo "--usb-host requires nonzero four-digit hex VID:PID" >&2
            exit 2 ;;
        --usb-mp3)
            [ "$#" -ge 2 ] && [ -n "$2" ] || { echo "run-native-qemu.sh: --usb-mp3 needs a file or directory" >&2; exit 2; }
            case "$2" in -*) echo "run-native-qemu.sh: --usb-mp3 needs a file or directory (got '$2')" >&2; exit 2 ;; esac
            case "$2" in /*) usb_mp3=$2 ;; *) usb_mp3=$orig_pwd/$2 ;; esac
            shift 2 ;;
        --usb-mp3=*)
            _u=${1#--usb-mp3=}
            [ -n "$_u" ] || { echo "run-native-qemu.sh: --usb-mp3 needs a file or directory" >&2; exit 2; }
            case "$_u" in -*) echo "run-native-qemu.sh: --usb-mp3 needs a file or directory (got '$_u')" >&2; exit 2 ;; esac
            case "$_u" in /*) usb_mp3=$_u ;; *) usb_mp3=$orig_pwd/$_u ;; esac
            shift ;;
        --nav-map)
            [ "$#" -ge 2 ] && [ -n "$2" ] || { echo "run-native-qemu.sh: --nav-map needs a read-only image file" >&2; exit 2; }
            case "$2" in -*) echo "run-native-qemu.sh: --nav-map needs a read-only image file (got '$2')" >&2; exit 2 ;; esac
            case "$2" in /*) nav_map=$2 ;; *) nav_map=$orig_pwd/$2 ;; esac
            shift 2 ;;
        --nav-map=*)
            _m=${1#--nav-map=}
            [ -n "$_m" ] || { echo "run-native-qemu.sh: --nav-map needs a read-only image file" >&2; exit 2; }
            case "$_m" in -*) echo "run-native-qemu.sh: --nav-map needs a read-only image file (got '$_m')" >&2; exit 2 ;; esac
            case "$_m" in /*) nav_map=$_m ;; *) nav_map=$orig_pwd/$_m ;; esac
            shift ;;
        --audio-live) audio_live=1; shift ;;
        --audio-serial) audio_serial=1; shift ;;
        --radio-mock) NAC_STOCK_RADIO_MOCK=1; export NAC_STOCK_RADIO_MOCK; shift ;;
        --connectivity-mocks) export NAC_STOCK_CONNECTIVITY_MOCKS=1; shift ;;
        --guest-hook)
            [ "$#" -ge 2 ] && [ -n "$2" ] || { echo "run-native-qemu.sh: --guest-hook needs a directory" >&2; exit 2; }
            case "$2" in -*) echo "run-native-qemu.sh: --guest-hook needs a directory (got '$2')" >&2; exit 2 ;; esac
            case "$2" in /*) NAC_GUEST_HOOK_DIR=$2 ;; *) NAC_GUEST_HOOK_DIR=$orig_pwd/$2 ;; esac
            export NAC_GUEST_HOOK_DIR
            shift 2 ;;
        --guest-hook=*)
            _h=${1#--guest-hook=}
            [ -n "$_h" ] || { echo "run-native-qemu.sh: --guest-hook needs a directory" >&2; exit 2; }
            case "$_h" in -*) echo "run-native-qemu.sh: --guest-hook needs a directory (got '$_h')" >&2; exit 2 ;; esac
            case "$_h" in /*) NAC_GUEST_HOOK_DIR=$_h ;; *) NAC_GUEST_HOOK_DIR=$orig_pwd/$_h ;; esac
            export NAC_GUEST_HOOK_DIR
            shift ;;
        --vcar) vcar_flag=1; shift ;;
        --no-vcar) NAC_STOCK_VCAR=0; export NAC_STOCK_VCAR; shift ;;
        --gles-bridge) export NAC_GLES_BRIDGE=1; shift ;;
        --net) net_flag=1; shift ;;
        --no-net) NAC_NATIVE_NET=0; export NAC_NATIVE_NET; shift ;;
        --mem)
            [ "$#" -ge 2 ] && [ -n "$2" ] || { echo "run-native-qemu.sh: --mem needs a size (e.g. 1G, 2G)" >&2; exit 2; }
            mem_flag=$2; shift 2 ;;
        --mem=*) mem_flag=${1#--mem=}; shift ;;
        --print-config) print_config=1; shift ;;
        -h|--help)
            cat <<'EOF'
Usage: sh tools/qemu_gate.sh ./run-native-qemu.sh --full [OPTIONS]

  --arch native|fast-usermode   Override NAC_ARCH (default native). See docs/FAST-USERMODE.md.

One-command interactive session on both platforms (always through the gate):
  NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 sh tools/qemu_gate.sh \
    ./run-native-qemu.sh --full

macOS opens a Cocoa window. A Linux desktop opens an SDL2 window when
DISPLAY or WAYLAND_DISPLAY is set and the QEMU build includes SDL2.
With no options the launcher opens the stock UI with HMI apps and a virtual
car (--stock-ui). --full adds Phone/BT, Wi-Fi and radio mocks.

  --gles-bridge           Experimental GLES2 mirror (stock UI with --net)
  --light                 Cold boot without SWL installer and MirrorLink
  --light-no-nav          Also disable navapp and navkit for non-navigation tests
  --full                  Stock UI plus Phone/BT, Wi-Fi and radio mocks
  --fast-cold             HOME and Settings only, quiet cold boot (NAC_FAST_COLD_BOOT=1)
  --stock-ui              Interactive stock UI (bare command default)
  --connectivity-mocks    Enable Phone/BT and Wi-Fi mocks
  --guest-hook DIR        Stage opt-in RAM-only *.sh hooks after REPORT_DONE
  --radio-mock            Enable the radio mock
  --usb-host VID:PID      Linux only, one physical device on usb-bus.0 (cold boot)
                          Requires libusb and exclusive access. No USB media,
                          USB audio or VM snapshots. macOS IOUSBHost/usbmuxd
                          can retain the phone. Disk snapshots do not protect USB.
  --usb-mp3 FILE_OR_DIR   Attach local MP3s as a USB stick
  --nav-map IMG           Attach an owner-supplied read-only Navigation map
                          TomTom owner maps need PSA.NKS to decrypt map tiles
  --audio-live            Send guest audio to the host
                          macOS: CoreAudio. Linux: PulseAudio (pa audiodev)
  --audio-serial          Select the serial audio bridge
  --cold-boot, --no-snapshot
                          Disable automatic resume from NAC_SNAPSHOT_DIR
                          (default $NAC_ASSETS/emulator-rt/snapshots/nac-ready)
  --savevm DIR            Boot for snapshot capture and print the save command
  --loadvm DIR            Resume with the same options and media paths
                          Inspect first: python3 tools/native_snapshot.py inspect DIR
  --headless              Disable the window
  --display BACKEND       Select cocoa, sdl or none
                          cocoa is macOS-only; Linux headed windows use sdl
  --scale N               Fit the 1920x720 panel when N is greater than 1
                          Cocoa: zoom-to-fit. SDL2: fullscreen. Ignored with --headless
  --zoom-to-fit           Fit the panel (Cocoa zoom-to-fit / SDL2 fullscreen)
  --mem SIZE              Guest memory, e.g. 2G
  --stock-os              Select the minimal stock-systemd lane
  --vcar / --no-vcar      Enable or disable the virtual-car overlay
  --net / --no-net        Enable or disable emulated Ethernet
  --print-config          Print resolved options and exit without QEMU
  --prepare-only          Assemble boot artifacts and exit before guest boot

The window uses mouse-as-touch. The carousel opens on HOME, not at boot.
The Cocoa/SDL2 window title is the clean product name (QEMU adds its own
"QEMU " prefix); lane, backend and gate slot are in the NAC_NATIVE_CONFIG
and NAC_NATIVE_WINDOW witness lines. For a headed test, open the launcher
(PSA NAC Emulator.app / AppImage) rather than running QEMU directly.
After the launcher prints NAC_VUC_HOME and NAC_VUC_INJECT, from another
terminal:
  python3 tools/native_vuc_rtp.py --home-counter PATH home
  macOS: /usr/bin/python3 tools/nac_quick_buttons.py --slot N
  Linux: python3 tools/nac_quick_buttons.py --slot N
         (install python3-tk; needs a graphical session)
  Paths also work: --home-counter PATH --queue PATH

Host prerequisites:
  QEMU binary   $HOME/nac-qemu-native/qemu-system-arm
                build: sh tools/build_qemu_native.sh
  NAC_ASSETS    point at the populated checkout when this tree has no firmware
  macOS         brew install e2fsprogs  (keg-only; the launcher searches sbin)
  Linux SDL2    libsdl2-dev, then rebuild QEMU with SDL enabled
  Linux audio   libpulse-dev plus a running PulseAudio/PipeWire-pulse session

See README.md for asset requirements and snapshot examples.
Disks use snapshots. NAC_STOCK_VUC_PERSIST=0 disables the disposable medium.
EOF
            exit 0 ;;
        *) echo "run-native-qemu.sh: unknown argument: $1" >&2
           echo "run-native-qemu.sh: see $0 --help" >&2; exit 2 ;;
    esac
done
if [ -n "$usb_host" ]; then
    [ -z "$snapshot_mode" ] || { echo "--usb-host cannot save or load VM state" >&2; exit 2; }
    cold_boot=1
fi
if [ "$cold_boot" = 1 ] && [ -n "$snapshot_mode" ]; then
    echo 'cannot combine --cold-boot/--no-snapshot with --savevm or --loadvm' >&2
    exit 2
fi
case "$fast_cold" in 0|1) ;; *) echo "NAC_FAST_COLD_BOOT must be 0 or 1" >&2; exit 2 ;; esac
if [ "$fast_cold" = 1 ]; then
    if [ "$stock_ui:$full_lane" != 1:0 ] || [ -n "$snapshot_mode$nav_map" ] ||
       [ "${NAC_STOCK_NAV_START:-0}:${NAC_STOCK_RADIO_MOCK:-0}:${NAC_STOCK_GAL_SHIM:-1}" != 0:0:1 ]; then
        echo "--fast-cold requires a stock UI cold boot without --full, radio mock or navigation" >&2
        exit 2
    fi
    light=1
    light_no_nav=1
    NAC_BOOT_QUIET=1
    NAC_STOCK_HMI_APPS=0
    NAC_STOCK_SETTINGS_START=1
fi
if [ "$light" = 1 ] && { [ -n "$snapshot_mode" ] || [ "$stock_ui" != 1 ]; }; then
    echo "run-native-qemu.sh: --light requires a stock UI cold boot (no snapshots)" >&2; exit 2
fi
mem=${mem_flag:-${NAC_RT_MEM:-2G}}
case $mem in
    ''|*[!0-9MGmg]*) echo "run-native-qemu.sh: --mem must be a size like 1G or 2048M (got '$mem')" >&2; exit 2 ;;
esac
if [ "$vcar_flag" = 1 ]; then
    mode=stock
    NAC_STOCK_VCAR=1
    export NAC_STOCK_VCAR
fi
case $scale in
    ''|*[!0-9]*) echo "run-native-qemu.sh: --scale needs a positive integer (got '$scale')" >&2; exit 2 ;;
esac
if [ "$scale" -lt 1 ]; then
    echo "run-native-qemu.sh: --scale must be >= 1 (got $scale)" >&2; exit 2
fi
smp=${NAC_RT_SMP:-4}
case $smp in
    1|2|3|4) ;;
    *) echo "run-native-qemu.sh: NAC_RT_SMP must be 1, 2, 3 or 4 (got $smp)" >&2; exit 2 ;;
esac
# TCG translation-block cache. Default argv stays `-accel tcg,thread=multi`
# (no tb-size): notes/boot-2026-11-28.md found TB_SIZE=512 noisy and not a
# verified win, and notes/HANDOVER-DELTA-2026-11-28.md records 4-vCPU MTTCG
# RCU stalls on Debian QEMU. Do not change thread=multi or the SMP default
# here. NAC_RT_TB_SIZE=<MiB> is opt-in for a quiet-host remeasure only.
tb_size=${NAC_RT_TB_SIZE:-}
if [ -n "$tb_size" ]; then
    case $tb_size in
        ''|*[!0-9]*) echo "run-native-qemu.sh: NAC_RT_TB_SIZE must be an integer MiB value 1..4096 (got '$tb_size')" >&2; exit 2 ;;
    esac
    if [ "$tb_size" -lt 1 ] || [ "$tb_size" -gt 4096 ]; then
        echo "run-native-qemu.sh: NAC_RT_TB_SIZE must be an integer MiB value 1..4096 (got '$tb_size')" >&2
        exit 2
    fi
fi
accel=tcg,thread=multi
if [ -n "$tb_size" ]; then
    accel=tcg,thread=multi,tb-size=$tb_size
fi
case $display_flag in
    ''|cocoa|sdl|none) ;;
    *) echo "run-native-qemu.sh: --display must be cocoa, sdl or none (got $display_flag)" >&2; exit 2 ;;
esac
# ---- --stock-ui defaults (P3 ergonomics) ------------------------------------
# One command for the interactive Stock UI. Only unset/empty env values take the
# default: an explicit NAC_STOCK_*=0 is honoured, and every strict 0/1 check
# below still runs on the resolved value (a rejected value never boots).
if [ "$full_lane" = 1 ] && [ "$stock_ui" != 1 ]; then
    echo "run-native-qemu.sh: --full requires the stock UI lane; omit --stock-os/--no-ui or put --full last" >&2
    exit 2
fi
if [ "$stock_ui" = 1 ]; then
    mode=stock
    NAC_STOCK_GAL_SHIM=${NAC_STOCK_GAL_SHIM:-1}
    NAC_STOCK_GALCORE_STUB=${NAC_STOCK_GALCORE_STUB:-1}
    NAC_STOCK_LVDS=${NAC_STOCK_LVDS:-1}
    NAC_STOCK_INPUT=${NAC_STOCK_INPUT:-1}
    NAC_STOCK_MT_TOUCH=${NAC_STOCK_MT_TOUCH:-1}
    # Zero-env-var default: the stock HMI app set and the virtual car come up
    # without any extra export (an explicit 0 / --no-vcar still opts out). The
    # HMI set needs the GAL shim lane, so an explicit NAC_STOCK_GAL_SHIM=0 keeps
    # its own (off) default instead of failing the boot.
    if [ "${NAC_STOCK_GAL_SHIM:-1}" = 1 ]; then
        NAC_STOCK_HMI_APPS=${NAC_STOCK_HMI_APPS:-1}
    else
        NAC_STOCK_HMI_APPS=${NAC_STOCK_HMI_APPS:-0}
    fi
    NAC_STOCK_VCAR=${NAC_STOCK_VCAR:-1}
    # TCG emulation runs far below the SoC's real-time pace, so systemd's
    # hardware-speed WatchdogSec SIGABRT-kills the stock HMI/audio services
    # mid-session (live in /tmp/nac-headed-gal2d.log at uptime 299s: PID 4079
    # HMIInternalApplication-platformwayland plus a multi-100 MB core dump that
    # blanked the screen and froze the VM). The stock-UI lane therefore packs
    # the WatchdogSec=0 / TimeoutStartSec=300 drop-ins by default: the native
    # virtual car probe hands NAC_TCG_WATCHDOG to the HMI apps probe. An
    # explicit NAC_TCG_WATCHDOG=0 still opts out.
    NAC_TCG_WATCHDOG=${NAC_TCG_WATCHDOG:-1}
    export NAC_STOCK_GAL_SHIM NAC_STOCK_GALCORE_STUB NAC_STOCK_LVDS \
           NAC_STOCK_INPUT NAC_STOCK_MT_TOUCH NAC_STOCK_HMI_APPS \
           NAC_STOCK_VCAR NAC_TCG_WATCHDOG
fi
# Watchdog override lane flag: strict 0|1, resolved after the Stock-UI
# defaults so the exported value is what the guest initramfs gets. 0 keeps the
# stock unit files byte-identical (no zz-tcg.conf member is packed at all).
tcg_watchdog=${NAC_TCG_WATCHDOG:-0}
case $tcg_watchdog in
    0|1) ;;
    *) echo "NAC_TCG_WATCHDOG must be 0 or 1 (got '$tcg_watchdog')" >&2; exit 2 ;;
esac
export NAC_TCG_WATCHDOG="$tcg_watchdog"
# Radio start-budget opt-in: the shipped brs-amfmcore.service (Type=notify) has
# no TimeoutStartSec of its own, so it inherits the 90 s default and systemd
# aborted the TCG boot with Result=timeout. Strict 0|1 and inert by default, so
# every earlier lane packs the stock unit bytes unchanged; 1 adds one RAM
# drop-in that only moves the start deadline (WatchdogUSec stays 0).
radio_budget=${NAC_TCG_RADIO_BUDGET:-0}
case $radio_budget in
    0|1) ;;
    *) echo "NAC_TCG_RADIO_BUDGET must be 0 or 1 (got '$radio_budget')" >&2; exit 2 ;;
esac
export NAC_TCG_RADIO_BUDGET="$radio_budget"
radio_mock=${NAC_STOCK_RADIO_MOCK:-0}
case $radio_mock in
    0|1) ;;
    *) echo "NAC_STOCK_RADIO_MOCK must be 0 or 1 (got '$radio_mock')" >&2; exit 2 ;;
esac
export NAC_STOCK_RADIO_MOCK="$radio_mock"
radio_crash_trace=${NAC_RADIO_CRASH_TRACE:-0}
case $radio_crash_trace in
    0|1) ;;
    *) echo "NAC_RADIO_CRASH_TRACE must be 0 or 1 (got '$radio_crash_trace')" >&2; exit 2 ;;
esac
export NAC_RADIO_CRASH_TRACE="$radio_crash_trace"
# ---- display / window (resolved early so --print-config can report it) ------
# Precedence: explicit flag > NAC_NATIVE_DISPLAY > platform default.
# Is this host's QEMU built with the SDL2 backend? Only asked for a real run
# (--print-config stays deterministic and offline) and only when an interactive
# lane would otherwise fall back to headless.
qemu_has_sdl() {
    if [ "$print_config" = 1 ]; then return 0; fi
    _qemu=${NAC_QEMU:-$HOME/nac-qemu-native/qemu-system-arm}
    # A binary we cannot see is not conclusive here: the caller reports the
    # missing asset later, so answer yes rather than silently going headless.
    if [ ! -x "$_qemu" ]; then return 0; fi
    "$_qemu" -display help 2>&1 | grep -qx 'sdl'
}
display=${display_flag:-${NAC_NATIVE_DISPLAY:-}}
if [ -z "$display" ]; then
    case $(uname -s) in
        Darwin) display=cocoa ;;
        *)
            display=none
            # --stock-ui is the interactive lane: prefer the native SDL window
            # when a display server is reachable, so one command opens a window.
            if [ "$stock_ui" = 1 ] && [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ] \
               && qemu_has_sdl; then
                display=sdl
            fi ;;
    esac
fi
case $display in
    cocoa|cocoa,*|sdl|sdl,*) ;;
    none) ;;
    *) echo "Bad NAC_NATIVE_DISPLAY=$display" >&2; exit 2 ;;
esac
# Headless has no window, so --scale/--zoom-to-fit stay recorded but inert.
if [ "$display" = none ] && { [ "$scale" -gt 1 ] || [ -n "$zoom_to_fit" ]; }; then
    if [ "$print_config" = 0 ]; then
        echo 'run-native-qemu.sh: --scale/--zoom-to-fit ignored on a headless lane' >&2
    fi
fi
# Cocoa is the macOS window. Linux headed lanes use SDL2. --print-config stays
# host-independent so unit tests can resolve either backend.
if [ "$print_config" = 0 ] && [ "$(uname -s)" = Linux ]; then
    case $display in
        cocoa|cocoa,*)
            echo 'run-native-qemu.sh: --display cocoa is macOS-only' >&2
            echo '  Linux headed windows use --display sdl (or omit --display).' >&2
            echo '  Pass --headless for a serial-only lane.' >&2
            exit 2
            ;;
    esac
fi
# The macOS Cocoa window has no numeric scale: keep the plain "-display cocoa"
# argv at the default 1:1 pixels (byte-identical to every earlier lane) and
# translate an explicit --scale/--zoom-to-fit into the backend's zoom-to-fit
# suboption. Headless (none) has no window, so both are inert there.
# SDL2 on QEMU 11.1.4 has no zoom-to-fit: the same request becomes -full-screen
# so a Linux headed lane can still fit the 1920x720 panel to the host display.
qemu_full_screen=0
if [ "$display" = cocoa ]; then
    want_zoom=$zoom_to_fit
    if [ -z "$want_zoom" ] && [ "$scale" -gt 1 ]; then want_zoom=on; fi
    if [ -n "$want_zoom" ]; then display="cocoa,zoom-to-fit=$want_zoom"; fi
fi
case $display in
    sdl|sdl,*)
        want_zoom=$zoom_to_fit
        if [ -z "$want_zoom" ] && [ "$scale" -gt 1 ]; then want_zoom=on; fi
        if [ "$want_zoom" = on ]; then qemu_full_screen=1; fi
        ;;
esac
# SDL2 on Linux under a Wayland session defaults to the x11/XWayland driver,
# which segfaults on this QEMU build; pin the wayland driver instead whenever
# the session advertises it and the caller did not choose a driver itself.
if [ "$(uname -s)" = Linux ]; then
    case $display in
        sdl|sdl,*)
            if [ -z "${SDL_VIDEODRIVER:-}" ] && [ -n "${WAYLAND_DISPLAY:-}" ]; then
                SDL_VIDEODRIVER=wayland
                export SDL_VIDEODRIVER
                if [ "$print_config" = 0 ]; then
                    echo 'run-native-qemu.sh: SDL_VIDEODRIVER=wayland (XWayland SDL2 segfault guard)' >&2
                fi
            fi ;;
    esac
fi
# ---- host pointer safety (SDL lanes) ---------------------------------------
# ui/sdl2.c grabs the host pointer on HOVER, not on click:
#   SDL_WINDOWEVENT_ENTER / SDL_WINDOWEVENT_FOCUS_GAINED
#     -> absolute_mouse_grab()  (ui/sdl2.c:287)
#     -> sdl_grab_start()       (ui/sdl2.c:251)
#     -> SDL_SetWindowGrab(SDL_TRUE)  (ui/sdl2.c:274)
# and sdl_hide_cursor() then does SDL_ShowCursor(SDL_DISABLE) plus
# SDL_SetRelativeMouseMode(SDL_TRUE) for a relative device. SDL2's Wayland
# driver implements SDL_SetWindowGrab() with zwp_pointer_constraints_v1, so that
# grab confines the pointer to the QEMU window the instant it enters it. Two
# launcher-only guards, both inert outside an SDL lane, neither touching a
# guest/firmware byte:
#   * -display sdl,show-cursor=on keeps the host cursor visible and makes both
#     cursor helpers no-ops (no hidden pointer, never any relative mouse mode), 
#   * LD_PRELOAD of tools/nac_sdl_nograb.c makes the SDL grab entry points
#     no-ops, so hover never confines the pointer; the absolute usb-tablet still
#     receives every motion/click while the window is focused, because an
#     absolute pointer never needs a grab.
# display_arg is what reaches QEMU. $display stays the resolved backend name, so
# --print-config and the NAC_NATIVE_CONFIG lane line are unchanged for every
# existing caller; NAC_SDL_POINTER_GRAB=0 opts the preload guard out.
# Not affected: -display none (no window, no pointer).
# -display cocoa also gets show-cursor=on (without the SDL LD_PRELOAD guard):
# QEMU's ui/cocoa.m hides the macOS pointer ([NSCursor hide]) inside grabMouse
# (triggered on mouseEntered: for the absolute usb-tablet) unless show-cursor=on
# sets cursor_hide = 0, and the NAC touchscreen OS renders no guest cursor.
display_arg=$display
sdl_pointer=off
cursor_arg=off
case $display in
    sdl|sdl,*)
        case $display in
            *show-cursor=*) sdl_pointer=user; cursor_arg=user ;;   # caller chose explicitly
            *) display_arg="$display,show-cursor=on"; sdl_pointer=show-cursor; cursor_arg=show-cursor ;;
        esac ;;
    cocoa|cocoa,*)
        case $display in
            *show-cursor=*) cursor_arg=user ;;   # caller chose explicitly
            *) display_arg="$display,show-cursor=on"; cursor_arg=show-cursor ;;
        esac ;;
esac
sdl_nograb=0
case ${NAC_SDL_POINTER_GRAB:-1} in
    1) if [ "$sdl_pointer" != off ]; then sdl_nograb=1; fi ;;
    0) ;;
    *) echo "NAC_SDL_POINTER_GRAB must be 0 or 1 (got '${NAC_SDL_POINTER_GRAB}')" >&2; exit 2 ;;
esac
if [ "$print_config" = 0 ]; then
    case $display in
        sdl|sdl,*)
            # Both are plain SDL2 hints the caller may still override: keep the
            # host's keyboard shortcuts (no keyboard-shortcuts-inhibit) and let
            # the focus click reach the guest ("only when I click inside").
            if [ -z "${SDL_GRAB_KEYBOARD:-}" ]; then
                SDL_GRAB_KEYBOARD=0; export SDL_GRAB_KEYBOARD
            fi
            if [ -z "${SDL_MOUSE_FOCUS_CLICKTHROUGH:-}" ]; then
                SDL_MOUSE_FOCUS_CLICKTHROUGH=1; export SDL_MOUSE_FOCUS_CLICKTHROUGH
            fi ;;
    esac
fi
# ---- interactive early-boot splash (boot_splash=0|1) ------------------------
# Headed lanes only: a cold boot spends several minutes before the stock HMI
# paints its first frame (winston starts partway through and flips /dev/fb0 to
# black long before HMIInternalApplication renders). When enabled, a tiny guest
# helper owns /dev/fb0, draws a scrolling boot console plus progress bar from
# real milestones, follows winston's blank startup page, and exits cleanly the
# instant the first real non-black HMI frame appears on /dev/fb0.
#
# HARD RULE (witness safety): every --headless / display=none lane stays
# boot_splash=0 no matter what was asked for, so the P0 and snapshot witnesses
# that measure lit-vs-black /dev/fb0 frames can never mistake this splash for a
# lit HMI frame. NAC_BOOT_SPLASH=0|1 overrides the headed default only.
case ${NAC_BOOT_SPLASH:-} in
    ''|0|1) ;;
    *) echo "NAC_BOOT_SPLASH must be 0 or 1 (got '${NAC_BOOT_SPLASH}')" >&2; exit 2 ;;
esac
boot_splash=0
boot_splash_source=default
if [ "$display" = none ] && [ -z "${NAC_NATIVE_VNC:-}" ]; then
    # Never on pure headless lanes: headless framebuffer measurements stay untouched.
    boot_splash_source=headless
    if [ "${NAC_BOOT_SPLASH:-}" = 1 ]; then
        echo 'run-native-qemu.sh: NAC_BOOT_SPLASH=1 ignored on a headless lane (boot_splash=0)' >&2
    fi
elif [ "$display" = none ] && [ -n "${NAC_NATIVE_VNC:-}" ]; then
    # Embedded workspace lane (launcher-rune): VNC IS the user's headed display.
    boot_splash=1
    boot_splash_source=vnc-embedded
    if [ "${NAC_BOOT_SPLASH:-}" = 0 ]; then
        boot_splash=0
        boot_splash_source=env
    fi
else
    boot_splash=1
    if [ -n "${NAC_BOOT_SPLASH:-}" ]; then
        boot_splash=${NAC_BOOT_SPLASH}
        boot_splash_source=env
    fi
fi
if [ "$print_config" = 0 ]; then
    echo "run-native-qemu.sh: boot_splash=$boot_splash source=$boot_splash_source" >&2
fi
# ---- live host audio sink (resolved early so --print-config can report it) --
# --audio-live streams the guest PCM chardev to the host sink this platform
# actually has: macOS AudioToolbox, Linux paplay/pw-cat/aplay (auto-detected by
# tools/linux_pcm_stream.py). NAC_AUDIO_STREAMER pins the streamer script on any
# host; NAC_AUDIO_PLAYER is forwarded to the Linux streamer to pin its player.
# Unset/unused = no argv change for every lane that does not pass --audio-live.
audio_streamer=${NAC_AUDIO_STREAMER:-}
case ${NAC_AUDIO_SERIAL:-0} in
    0) ;;
    1) audio_serial=1 ;;
    *) echo "NAC_AUDIO_SERIAL must be 0 or 1 (got '${NAC_AUDIO_SERIAL}')" >&2; exit 2 ;;
esac
if [ "$audio_serial" = 1 ]; then audio_live=1; fi
if [ -z "$audio_streamer" ]; then
    case $(uname -s) in
        Darwin) audio_streamer=tools/macos_coreaudio_stream.py ;;
        Linux) audio_streamer=tools/linux_pcm_stream.py ;;
        *) audio_streamer= ;;
    esac
fi
case $audio_streamer in
    *' '*) echo "NAC_AUDIO_STREAMER must be a single path without spaces (got '$audio_streamer')" >&2; exit 2 ;;
esac
# ---- native Ethernet (--net / NAC_NATIVE_NET=1) -----------------------------
# Strict 0/1: unset/0 keeps `-nic none` (byte-identical argv for every earlier
# lane), 1 gives the modeled imx.enet FEC a slirp peer so the guest's eth0 comes
# up as 10.0.2.15/24 behind 10.0.2.2 and connmand gets an online uplink.
#
# Zero-env-var default: the interactive full lane (bare `./run-native-qemu.sh`,
# --stock-ui) turns the NIC on by itself, so `carplay`/`ssh`/connmand have an
# uplink out of the box. Three boundaries keep that safe:
#   * an explicit --net/--no-net/NAC_NATIVE_NET=0|1 always wins (net_source);
#   * a headless lane (--headless, --display none, --savevm/--loadvm on Linux)
#     never arms it, so the smoke/test argv stays byte-identical;
#   * the pinned QEMU is asked offline (`-netdev help`, no boot): a binary built
#     without libslirp degrades to `-nic none` with one marker line instead of
#     failing, while an explicitly requested --net still fails closed.
net_source=default
if [ -n "$net_flag" ]; then net_source=flag; fi
if [ "$net_source" = default ] && [ -n "${NAC_NATIVE_NET:-}" ]; then net_source=env; fi
net=${net_flag:-${NAC_NATIVE_NET:-0}}
case $net in
    0|1) ;;
    *) echo "NAC_NATIVE_NET must be 0 or 1 (got '$net')" >&2; exit 2 ;;
esac
net_auto=0
if [ "$net_source" = default ] && [ "$stock_ui" = 1 ] && [ "$display" != none ]; then
    net=1
    net_auto=1
fi
net_backend=${NAC_NATIVE_NET_BACKEND:-user}
case $net_backend in
    user) ;;
    *) echo "NAC_NATIVE_NET_BACKEND must be user (got '$net_backend')" >&2
       echo '  imx.enet is the only modeled NIC and user-mode networking is the only wired back end' >&2
       exit 2 ;;
esac
# The -nic spec is exactly the two argv words every lane already carries in the
# default case (`-nic none`); --net only changes the spec.
net_nic_spec=none
net_hostfwd=
if [ "$net" = 1 ]; then
    net_nic_spec=user,model=imx.enet,ipv4=on,ipv6=on
    # hostfwd entries, whitespace and/or comma separated. slirp forwards TCP
    # only: QEMU refuses hostfwd=udp outright, so mDNS (UDP 5353) is unreachable
    # from the host and Bonjour evidence has to come from the guest side.
    net_hostfwd=$(printf '%s' "${NAC_NATIVE_NET_HOSTFWD:-}" | tr ',' ' ')
    for fwd in $net_hostfwd; do
        case $fwd in
            tcp:*) ;;
            udp:*) echo "run-native-qemu.sh: NAC_NATIVE_NET_HOSTFWD refuses '$fwd': QEMU slirp cannot forward UDP" >&2
                   echo '  mDNS/Bonjour (UDP 5353) stays guest-side; capture it in the guest, not on the host' >&2
                   exit 2 ;;
            *) echo "run-native-qemu.sh: NAC_NATIVE_NET_HOSTFWD needs tcp: entries (got '$fwd')" >&2
               echo '  example: NAC_NATIVE_NET_HOSTFWD="tcp::5555-:5555 tcp::2222-:22"' >&2
               exit 2 ;;
        esac
        case $fwd in
            *[!A-Za-z0-9.:_\[\]-]*)
                echo "run-native-qemu.sh: NAC_NATIVE_NET_HOSTFWD has an unsafe character in '$fwd'" >&2
                exit 2 ;;
        esac
        net_nic_spec="$net_nic_spec,hostfwd=$fwd"
    done
fi
if [ "$audio_live" = 1 ] && [ "$audio_serial" = 1 ] && [ -z "$audio_streamer" ]; then
    echo "run-native-qemu.sh: --audio-serial has no host PCM sink on $(uname -s)" >&2
    echo '  set NAC_AUDIO_STREAMER to a streamer script (Darwin: tools/macos_coreaudio_stream.py, Linux: tools/linux_pcm_stream.py)' >&2
    exit 2
fi
# The genuine lane is the default: --audio-live without --audio-serial means
# QEMU usb-audio + a host audiodev (or `none` when headless).
audio_device=none
if [ "$audio_serial" = 1 ]; then
    audio_device=serial
elif [ "$audio_live" = 1 ]; then
    audio_device=usb
fi
# Opt-in gal-shim lane (winston-fbdev-design-2026-12-12 option B). Strict 0/1:
# unset/0 = byte-identical default assembly, 1 = arm the lane, anything else
# fails here instead of silently booting something else.
gal_stub=${NAC_STOCK_GALCORE_STUB:-0}
gal_shim=${NAC_STOCK_GAL_SHIM:-0}
gles_bridge=${NAC_GLES_BRIDGE:-0}
case $gles_bridge in
    0) ;;
    1)
        if [ "$stock_ui:$gal_shim:$gal_stub:$net" != 1:1:1:1 ] || [ -n "$snapshot_mode" ]; then
            echo "NAC_GLES_BRIDGE=1 requires --stock-ui --net with GAL shim and no snapshot" >&2
            exit 2
        fi
        net_auto=0 ;;
    *) echo "NAC_GLES_BRIDGE must be 0 or 1" >&2; exit 2 ;;
esac
gal2d=${NAC_GAL2D:-1}
case $gal_stub in 0|1) ;; *) echo "NAC_STOCK_GALCORE_STUB must be 0 or 1 (got $gal_stub)" >&2; exit 2 ;; esac
case $gal_shim in 0|1) ;; *) echo "NAC_STOCK_GAL_SHIM must be 0 or 1 (got $gal_shim)" >&2; exit 2 ;; esac
case $gal2d in 0|1) ;; *) echo "NAC_GAL2D must be 0 or 1 (got $gal2d)" >&2; exit 2 ;; esac
# Unset/0 keeps the default 100% GAL2D offload path. 1 enables the opt-in
# Winston source-over layer-alpha correction. Anything else fails closed.
gal_layer_alpha=${NAC_STOCK_GAL_LAYER_ALPHA:-0}
case $gal_layer_alpha in 0|1) ;; *) echo "NAC_STOCK_GAL_LAYER_ALPHA must be 0 or 1 (got $gal_layer_alpha)" >&2; exit 2 ;; esac
if [ "$gal_shim" = 1 ] && [ "$mode" != stock ]; then
    echo "NAC_STOCK_GAL_SHIM=1 requires --stock-os" >&2; exit 2
fi
if [ "$gal_stub" = 1 ] && [ "$mode" != stock ]; then
    echo "NAC_STOCK_GALCORE_STUB=1 requires --stock-os" >&2; exit 2
fi
# Restore the stock LVDS driver match only by default on stock GAL boots.
lvds=${NAC_STOCK_LVDS:-$gal_shim}
case $lvds in 0|1) ;; *) echo "NAC_STOCK_LVDS must be 0 or 1" >&2; exit 2 ;; esac
if [ "$lvds" = 1 ] && [ "$mode" != stock ]; then
    echo "NAC_STOCK_LVDS=1 requires --stock-os" >&2; exit 2
fi
# The shim lane includes the stub (the bind unit orders After= the stub unit).
if [ "$gal_shim" = 1 ]; then gal_stub=1; fi
# Seat-bound input lane (W63, notes/re/w63-wayland-input-2026-12-13.md):
# 1 = give the emulated QEMU usb-tablet the seat-1 input role through udev + a
# generated compositor config, so the shipped compositor opens it and delivers
# wl_pointer to the stock clients. Opt-in like every unproven lane: the default
# assembly stays byte-identical, and the shim lane prints a hint when this is
# off. Strict 0/1, --stock-os only, RAM-only, never on real hardware.
input_fix=${NAC_STOCK_INPUT:-0}
case $input_fix in 0|1) ;; *) echo "NAC_STOCK_INPUT must be 0 or 1 (got $input_fix)" >&2; exit 2 ;; esac
if [ "$input_fix" = 1 ] && [ "$mode" != stock ]; then
    echo "NAC_STOCK_INPUT=1 requires --stock-os" >&2; exit 2
fi
# Multitouch touchscreen lane (W64, notes/re/w64-winston-input-caps-2026-12-13.md):
# 1 = additionally create the protocol-B touchscreen the LVDS panel provides on
# real hardware (shipped uinput.ko + a tiny evdev->uinput bridge) and bind seat 1
# to it. Needed because Winston classifies every EV_ABS device as TOUCH and then
# only forwards ABS_MT_* traffic - QEMU's usb-tablet has none, so it produced no
# wl_touch events at all (delta_px=0). Opt-in, strict 0/1, --stock-os only,
# requires NAC_STOCK_INPUT=1 (the seat/config machinery it plugs into), RAM-only.
mt_touch=${NAC_STOCK_MT_TOUCH:-0}
case $mt_touch in 0|1) ;; *) echo "NAC_STOCK_MT_TOUCH must be 0 or 1 (got $mt_touch)" >&2; exit 2 ;; esac
if [ "$mt_touch" = 1 ]; then
    if [ "$mode" != stock ]; then
        echo "NAC_STOCK_MT_TOUCH=1 requires --stock-os" >&2; exit 2
    fi
    if [ "$input_fix" != 1 ]; then
        echo "NAC_STOCK_MT_TOUCH=1 requires NAC_STOCK_INPUT=1" >&2; exit 2
    fi
fi
# Opt-in loader-error diagnostic (exposes the stock HMI's first missing gco*
# symbol on the console); strictly 0/1 and only with the shim lane.
gal_diag=${NAC_STOCK_GAL_DIAG:-0}
case $gal_diag in 0|1) ;; *) echo "NAC_STOCK_GAL_DIAG must be 0 or 1 (got $gal_diag)" >&2; exit 2 ;; esac
if [ "$gal_diag" = 1 ]; then
    if [ "$mode" != stock ]; then echo "NAC_STOCK_GAL_DIAG=1 requires --stock-os" >&2; exit 2; fi
    if [ "$gal_shim" != 1 ]; then echo "NAC_STOCK_GAL_DIAG=1 requires NAC_STOCK_GAL_SHIM=1" >&2; exit 2; fi
fi
# Console chatter on interactive boots. Strict 0|1, default 0 = today's
# behaviour (systemd.log_level=info, systemd.show_status=1). NAC_BOOT_QUIET=1
# only silences systemd's OWN info/status lines: the guest's NAC_FULLOS_*
# markers are written by unit scripts straight to /dev/console, so headless and
# witness lanes keep parsing exactly the same markers.
boot_quiet=${NAC_BOOT_QUIET:-0}
case $boot_quiet in 0|1) ;; *) echo "NAC_BOOT_QUIET must be 0 or 1 (got $boot_quiet)" >&2; exit 2 ;; esac
# Opt-in stock broker/NSM lifecycle toggles (strict 0|1, default 0, --stock-os + GAL shim):
settings_start=${NAC_STOCK_SETTINGS_START:-0}
case $settings_start in 0|1) ;; *) echo "NAC_STOCK_SETTINGS_START must be 0 or 1 (got $settings_start)" >&2; exit 2 ;; esac
if [ "$settings_start" = 1 ]; then
    if [ "$mode" != stock ]; then echo "NAC_STOCK_SETTINGS_START=1 requires --stock-os" >&2; exit 2; fi
    if [ "$gal_shim" != 1 ]; then echo "NAC_STOCK_SETTINGS_START=1 requires NAC_STOCK_GAL_SHIM=1" >&2; exit 2; fi
fi
hmi_apps=${NAC_STOCK_HMI_APPS:-0}
case $hmi_apps in 0|1) ;; *) echo "NAC_STOCK_HMI_APPS must be 0 or 1 (got $hmi_apps)" >&2; exit 2 ;; esac
if [ "$hmi_apps" = 1 ]; then
    if [ "$mode" != stock ]; then echo "NAC_STOCK_HMI_APPS=1 requires --stock-os" >&2; exit 2; fi
    if [ "$gal_shim" != 1 ]; then echo "NAC_STOCK_HMI_APPS=1 requires NAC_STOCK_GAL_SHIM=1" >&2; exit 2; fi
fi
home_trace=${NAC_STOCK_HOME_TRACE:-0}
case $home_trace in 0|1) ;; *) echo "NAC_STOCK_HOME_TRACE must be 0 or 1" >&2; exit 2 ;; esac
if [ "$home_trace" = 1 ] && [ "$gal_shim" != 1 ]; then
    echo "NAC_STOCK_HOME_TRACE=1 requires NAC_STOCK_GAL_SHIM=1" >&2
    exit 2
fi
export NAC_STOCK_HOME_TRACE="$home_trace"
home_call=${NAC_STOCK_HOME_CALL:-0}
case $home_call in 0|1) ;; *) echo "NAC_STOCK_HOME_CALL must be 0 or 1" >&2; exit 2 ;; esac
if [ "$home_call" = 1 ] && [ "$gal_shim" != 1 ]; then
    echo "NAC_STOCK_HOME_CALL=1 requires NAC_STOCK_GAL_SHIM=1" >&2
    exit 2
fi
export NAC_STOCK_HOME_CALL="$home_call"
home_retry=${NAC_STOCK_HOME_RETRY:-0}
case $home_retry in 0|1) ;; *) echo "NAC_STOCK_HOME_RETRY must be 0 or 1" >&2; exit 2 ;; esac
if [ "$home_retry" = 1 ] && [ "$gal_shim" != 1 ]; then
    echo "NAC_STOCK_HOME_RETRY=1 requires NAC_STOCK_GAL_SHIM=1" >&2
    exit 2
fi
export NAC_STOCK_HOME_RETRY="$home_retry"
vuc_watch=${NAC_STOCK_VUC_WATCH:-0}
case $vuc_watch in 0|1) ;; *) echo "NAC_STOCK_VUC_WATCH must be 0 or 1" >&2; exit 2 ;; esac
if [ "$vuc_watch" = 1 ] && [ "$gal_shim" != 1 ]; then
    echo "NAC_STOCK_VUC_WATCH=1 requires NAC_STOCK_GAL_SHIM=1" >&2
    exit 2
fi
export NAC_STOCK_VUC_WATCH="$vuc_watch"
home_bus=${NAC_STOCK_HOME_BUS:-0}
case $home_bus in 0|1) ;; *) echo "NAC_STOCK_HOME_BUS must be 0 or 1" >&2; exit 2 ;; esac
if [ "$home_bus" = 1 ] && [ "$gal_shim" != 1 ]; then
    echo "NAC_STOCK_HOME_BUS=1 requires NAC_STOCK_GAL_SHIM=1" >&2
    exit 2
fi
export NAC_STOCK_HOME_BUS="$home_bus"
home_trace_plugin=${NAC_STOCK_HOME_PLUGIN:-0}
case $home_trace_plugin in 0|1) ;; *) echo "NAC_STOCK_HOME_PLUGIN must be 0 or 1" >&2; exit 2 ;; esac
if [ "$home_trace_plugin" = 1 ]; then
    if [ "$gal_shim" != 1 ] || [ "${NAC_STOCK_HOME_TRACE:-0}" != 1 ]; then
        echo 'NAC_STOCK_HOME_PLUGIN=1 requires stock GAL and NAC_STOCK_HOME_TRACE=1' >&2
        exit 2
    fi
    if [ "$prepare_only" = 0 ]; then
        case "${NAC_HOME_PLUGIN_OUT:-}" in
            ''|*,*) echo 'Use native_p0_witness.py with a comma-free output path' >&2; exit 2 ;;
        esac
    fi
fi
nsm_advance=${NAC_STOCK_NSM_ADVANCE:-0}
case $nsm_advance in 0|1) ;; *) echo "NAC_STOCK_NSM_ADVANCE must be 0 or 1 (got $nsm_advance)" >&2; exit 2 ;; esac
if [ "$nsm_advance" = 1 ]; then
    if [ "$mode" != stock ]; then echo "NAC_STOCK_NSM_ADVANCE=1 requires --stock-os" >&2; exit 2; fi
    if [ "$gal_shim" != 1 ]; then echo "NAC_STOCK_NSM_ADVANCE=1 requires NAC_STOCK_GAL_SHIM=1" >&2; exit 2; fi
fi
home_skip=${NAC_STOCK_HOME_SKIP:-0}
case $home_skip in 0|1) ;; *) echo "NAC_STOCK_HOME_SKIP must be 0 or 1 (got $home_skip)" >&2; exit 2 ;; esac
if [ "$home_skip" = 1 ]; then
    if [ "$mode" != stock ]; then echo "NAC_STOCK_HOME_SKIP=1 requires --stock-os" >&2; exit 2; fi
    if [ "$gal_shim" != 1 ]; then echo "NAC_STOCK_HOME_SKIP=1 requires NAC_STOCK_GAL_SHIM=1" >&2; exit 2; fi
fi
export NAC_STOCK_SETTINGS_START="$settings_start" NAC_STOCK_HMI_APPS="$hmi_apps" NAC_STOCK_NSM_ADVANCE="$nsm_advance" NAC_STOCK_HOME_SKIP="$home_skip"
aec_watch=${NAC_STOCK_AEC_WATCH:-0}
case $aec_watch in 0|1) ;; *) echo "NAC_STOCK_AEC_WATCH must be 0 or 1" >&2; exit 2 ;; esac
if [ "$aec_watch" = 1 ] && [ "$mode" != stock ]; then
    echo "NAC_STOCK_AEC_WATCH=1 requires --stock-os" >&2
    exit 2
fi
# The full UI needs a running PulseAudio server even without host playback.
# Its shipped config fails at the physical ESAI sink on the virtual board.
audio_null_default=0
if [ "$stock_ui" = 1 ] && [ "$gal_shim" = 1 ] && [ "$audio_live" = 0 ] &&
   [ -z "${NAC_AUDIO_SOCK:-}" ]; then
    audio_null_default=1
fi
audio_null=${NAC_STOCK_AUDIO_NULL:-$audio_null_default}
case $audio_null in 0|1) ;; *) echo "NAC_STOCK_AUDIO_NULL must be 0 or 1" >&2; exit 2 ;; esac
if [ "$audio_null" = 1 ] && [ "$mode" != stock ]; then
    echo "NAC_STOCK_AUDIO_NULL=1 requires --stock-os" >&2
    exit 2
fi
# The native virtual board has no VUC audio TX peer, independently of PulseAudio.
vuc_audio_offline_default=0
if [ "$mode" = stock ] && [ "$gal_shim" = 1 ]; then
    vuc_audio_offline_default=1
fi
vuc_audio_offline=${NAC_STOCK_VUC_AUDIO_OFFLINE:-$vuc_audio_offline_default}
case $vuc_audio_offline in
    0|1) ;;
    *) echo "NAC_STOCK_VUC_AUDIO_OFFLINE must be 0 or 1" >&2; exit 2 ;;
esac
if [ "$vuc_audio_offline" = 1 ] && [ "$mode" != stock ]; then
    echo "NAC_STOCK_VUC_AUDIO_OFFLINE=1 requires --stock-os" >&2
    exit 2
fi
vcar=${NAC_STOCK_VCAR:-0}
case $vcar in 0|1) ;; *) echo "NAC_STOCK_VCAR must be 0 or 1 (got $vcar)" >&2; exit 2 ;; esac
if [ "$vcar" = 1 ] && [ "$mode" != stock ]; then
    echo "NAC_STOCK_VCAR=1 requires --stock-os" >&2
    exit 2
fi
# The connectivity overlay supplies the phone and Wi-Fi providers. The stock
# CarPlay and Internet apps also need the ECSPI1 peer's boot-time UserOn input
# so AFW can deliver APS_START. Enable the peer for headed and headless boots.
connectivity_mocks=${NAC_STOCK_CONNECTIVITY_MOCKS:-0}
case $connectivity_mocks in 0|1) ;; *) echo "NAC_STOCK_CONNECTIVITY_MOCKS must be 0 or 1 (got $connectivity_mocks)" >&2; exit 2 ;; esac
if [ "$connectivity_mocks" = 1 ] && [ -z "${NAC_NATIVE_VUC_SYNC:-}" ]; then
    export NAC_NATIVE_VUC_SYNC=1
    echo "NAC_NATIVE_VUC_SYNC=1 source=connectivity" >&2
fi
# ---- generalized ECSPI1 VUC RTP injection channel (host-only) ---------------
# The opt-in VUC-synced QEMU (tools/patches/qemu-vuc-sync.patch) clocks complete
# RTP frames from the NAC_VUC_INJECT_PATH queue to the guest exactly like
# guest-side ECSPI1 traffic, so steering-wheel keys, CAN life phase, outside
# temperature and vehicle-state frames arrive through ntw.ko's /dev/vuc_* path.
# tools/native_vuc_rtp.py is the host writer:
#   python3 tools/native_vuc_rtp.py --queue PATH home
# Armed for the interactive lanes (--stock-ui, --vcar) and whenever the peer is
# requested (NAC_NATIVE_VUC_SYNC=1), and by an explicit NAC_VUC_INJECT_PATH on
# any lane; the default is a per-run file inside this run's private temp dir.
# The path is exported, never added to argv, so every lane's command line stays
# byte-identical and an unpatched QEMU simply ignores the variable.
# NAC_VUC_HOME_TRIGGER_PATH is a separate channel: it is inherited unchanged and
# still needs no prompt from this script (tools/w91_carousel_probe.py sets it).
# An external BSI writes the advertised queue. Only the synced peer polls it.
case ${NAC_BSI_LOOP:-0} in
    0) ;;
    1)
        if [ "${NAC_NATIVE_VUC_SYNC:-1}" != 1 ]; then
            echo 'NAC_BSI_LOOP=1 requires NAC_NATIVE_VUC_SYNC=1' >&2
            exit 2
        fi
        export NAC_NATIVE_VUC_SYNC=1
        echo 'NAC_NATIVE_VUC_SYNC=1 source=bsi-loop' >&2
        ;;
    *) echo 'NAC_BSI_LOOP must be 0 or 1' >&2; exit 2 ;;
esac
vuc_inject=0
if [ "$stock_ui" = 1 ] || [ "$vcar" = 1 ] || \
   [ "${NAC_NATIVE_VUC_SYNC:-0}" = 1 ] || [ -n "${NAC_VUC_INJECT_PATH:-}" ]; then
    vuc_inject=1
fi
# ---- Lane 3 VUC/persist hook (opt-in, --stock-os only) ----------------------
# Strict 0|1 and inert by default: 0 (or unset) sources nothing, adds no cpio
# member and no QEMU argv, so the default assembly stays byte-identical. 1 with
# the hook missing fails here, before any build work. The hook is a plain shell
# fragment sourced into this shell; it may set two values:
#   vuc_cpio       extra initramfs archive, concatenated AFTER every other cpio
#                  (later initramfs members win, so it can only add files)
#   vuc_qemu_args  extra QEMU argv, prepended to the command line (any drive it
#                  adds must be a disposable snapshot=on overlay - never the
#                  firmware image - so the snapshot-only rule still holds)
# Normalize relative NAC_NAV_MAP_IMG paths and reject QEMU option-injection chars.
if [ -n "$nav_map" ]; then
    case "$nav_map" in /*) ;; *) nav_map=$orig_pwd/$nav_map ;; esac
    case "$nav_map" in
        *,*|*=*|*'
'*)
            echo "run-native-qemu.sh: --nav-map path contains unsafe QEMU option character: $nav_map" >&2
            exit 2 ;;
    esac
fi
if [ -n "$nav_map_dir" ]; then
    case "$nav_map_dir" in /*) ;; *) nav_map_dir=$orig_pwd/$nav_map_dir ;; esac
fi
nav_map_flag=0
if [ -n "$nav_map" ]; then nav_map_flag=1; fi
# Default-enable Navigation stack startup (navkit/genkit/positioning-app/navapp)
# when --nav-map is attached; explicit NAC_STOCK_NAV_START=0|1 overrides it.
if [ -n "${NAC_STOCK_NAV_START+x}" ]; then
    case "$NAC_STOCK_NAV_START" in
        0|1) nav_start=$NAC_STOCK_NAV_START ;;
        *) echo "run-native-qemu.sh: NAC_STOCK_NAV_START must be 0 or 1 (got '$NAC_STOCK_NAV_START')" >&2; exit 2 ;;
    esac
elif [ "$nav_map_flag" = 1 ]; then
    nav_start=1
else
    nav_start=0
fi
# Minimal NavKitApp holder-bind + shipped FDWatcher init preload (strictly
# scoped to navkit.service under nav_start=1; opt out with 0).
if [ -n "${NAC_STOCK_NAV_HOLDER_BIND+x}" ]; then
    case "$NAC_STOCK_NAV_HOLDER_BIND" in
        0|1) nav_holder_bind=$NAC_STOCK_NAV_HOLDER_BIND ;;
        *) echo "run-native-qemu.sh: NAC_STOCK_NAV_HOLDER_BIND must be 0 or 1 (got '$NAC_STOCK_NAV_HOLDER_BIND')" >&2; exit 2 ;;
    esac
elif [ "$nav_start" = 1 ]; then
    nav_holder_bind=1
else
    nav_holder_bind=0
fi
vuc_persist_auto=0
if [ -z "${NAC_STOCK_VUC_PERSIST:-}" ] && [ "$mode" = stock ]; then
    # Combined USB media share one usb-bot controller (scsi-hd LUNs), so
    # --usb-mp3 no longer forces persist off to dodge the QEMU 11.1.4
    # vmstate_register_with_alias_id collision of two usb-storage devices.
    NAC_STOCK_VUC_PERSIST=1
    export NAC_STOCK_VUC_PERSIST
    vuc_persist_auto=1
fi
vuc_persist=${NAC_STOCK_VUC_PERSIST:-0}
case $vuc_persist in 0|1) ;; *) echo "NAC_STOCK_VUC_PERSIST must be 0 or 1 (got $vuc_persist)" >&2; exit 2 ;; esac
if [ "$vuc_persist" = 1 ] && [ "$mode" != stock ]; then
    echo "NAC_STOCK_VUC_PERSIST=1 requires --stock-os" >&2; exit 2
fi
vuc_hook=${NAC_STOCK_VUC_HOOK:-tools/native_vuc_persist_hook.sh}
# ---- Virtual Bluetooth HCI hardware boundary (opt-in, --stock-os only) ------
# The stock bluetooth.service runs Continental's CSR Synergy stack
# (/usr/sbin/btsvc_main), which talks to a CSR BlueCore/Hydra combo chip over a
# UART with BCSP framing; there is no BlueZ, no hciattach and no btusb path, and
# this QEMU build has no usb-bt-dongle. The genuine boundary we can supply is
# that UART: a QEMU -chardev socket on one SoC UART, answered by
# tools/native_bt_hci.py as the chip (BCSP framing + the boot-time HCI command
# set). Strict 0|1 and inert by default, so every earlier lane's argv stays
# byte-identical; 1 adds exactly one -chardev and one -serial.
#   guest tty: /dev/ttymxc1 (the second -serial; `-serial stdio` owns ttymxc0).
#   The audio lane's `-serial` is appended after this one, so it takes ttymxc2
#   and never displaces the BT UART. The launcher prints NAC_BT_HCI on stderr so
#   a boot witness knows which node to look at.
bt_hci=${NAC_NATIVE_BT_HCI:-0}
case $bt_hci in 0|1) ;; *) echo "NAC_NATIVE_BT_HCI must be 0 or 1 (got $bt_hci)" >&2; exit 2 ;; esac
if [ "$bt_hci" = 1 ] && [ "$mode" != stock ]; then
    echo "NAC_NATIVE_BT_HCI=1 requires --stock-os" >&2; exit 2
fi
if [ "$bt_hci" = 1 ] && [ ! -f tools/native_bt_hci.py ]; then
    echo "NAC_NATIVE_BT_HCI=1 requires tools/native_bt_hci.py" >&2; exit 2
fi
# NAC_BT_HCI_HOST=<dev_id> proxies the guest's standard HCI/ACL/SCO to the host
# laptop's own radio (hci<N>) instead of answering with the virtual CSR chip;
# the CSR vendor channels (BCCMD/HQ) are still answered locally. Opt-in, empty
# by default so every earlier lane's argv and behaviour is unchanged.
bt_hci_host=${NAC_BT_HCI_HOST:-}
if [ -n "$bt_hci_host" ]; then
    case $bt_hci_host in
        ''|*[!0-9]*) echo "NAC_BT_HCI_HOST must be a device number, e.g. 0 for hci0 (got $bt_hci_host)" >&2; exit 2 ;;
    esac
    if [ "$bt_hci" != 1 ]; then
        echo "NAC_BT_HCI_HOST=$bt_hci_host requires NAC_NATIVE_BT_HCI=1" >&2; exit 2
    fi
fi
if [ "$vuc_persist" = 1 ] && [ ! -f "$vuc_hook" ]; then
    echo "NAC_STOCK_VUC_PERSIST=1 requires $vuc_hook (Lane 3 VUC/persist hook)" >&2
    echo "  expected contract: vuc_cpio=<extra initramfs archive>, vuc_qemu_args=<extra QEMU argv>" >&2
    exit 2
fi
# ---- resolved lane (P3 ergonomics) -----------------------------------------
# One line for --stock-ui (stderr, so the guest serial console on stdout stays
# clean) and for --print-config, which prints it and exits without the gate,
# the asset scan or a boot.
# Optional stock overrides require explicit consent above. All boots use systemd.
mode=stock
usb_mp3_flag=0
if [ -n "$usb_mp3" ]; then usb_mp3_flag=1; fi
guest_hook_flag=0
if [ -n "${NAC_GUEST_HOOK_DIR:-}" ]; then guest_hook_flag=1; fi
snapshot_flag=none
if [ -n "$snapshot_mode" ]; then snapshot_flag=${snapshot_mode#--}; fi
window_backend=headless
case $display in
    cocoa|cocoa,*) window_backend=Cocoa ;;
    sdl|sdl,*) window_backend=SDL2 ;;
esac
# Clean user-facing window title. QEMU hardcodes its own prefix on both
# backends, so we only control the part after it:
#   Cocoa (ui/cocoa.m):  "QEMU %s"           -> "QEMU PSA NAC Emulator"
#   SDL2  (ui/sdl2.c):   "QEMU (%s-%d)%s"     -> "QEMU (PSA NAC Emulator-0)"
# Lane, backend and gate-slot detail stays in NAC_NATIVE_CONFIG and the
# NAC_NATIVE_WINDOW witness lines below, never in the -name value itself.
window_title="PSA NAC Emulator"
lane="light=$light mode=$mode gal_shim=$gal_shim galcore_stub=$gal_stub gal2d=$gal2d lvds=$lvds input=$input_fix mt_touch=$mt_touch display=$display scale=$scale fullscreen=$qemu_full_screen smp=$smp mem=$mem tb_size=${tb_size:-default} vuc_persist=$vuc_persist vuc_inject=$vuc_inject aec_watch=$aec_watch audio_null=$audio_null vuc_audio_offline=$vuc_audio_offline vcar=$vcar hmi_apps=$hmi_apps connectivity_mocks=$connectivity_mocks tcg_watchdog=$tcg_watchdog radio_budget=$radio_budget radio_mock=$radio_mock sdl_video_driver=${SDL_VIDEODRIVER:-} audio_live=$audio_live audio_device=$audio_device usb_mp3=$usb_mp3_flag nav_map=$nav_map_flag nav_start=$nav_start nav_holder_bind=$nav_holder_bind audio_streamer=${audio_streamer:-none} bt_hci=$bt_hci bt_hci_host=${bt_hci_host:-0} net=$net net_auto=$net_auto boot_splash=$boot_splash boot_splash_source=$boot_splash_source sdl_pointer=$sdl_pointer full=$full_lane guest_hook=$guest_hook_flag snapshot=$snapshot_flag window=$window_backend slot=${NAC_QEMU_SLOT:-none}"
if [ -n "$usb_host" ]; then
    if [ -n "$usb_mp3$nav_map" ] || [ "$audio_device" = usb ]; then
        echo "--usb-host conflicts with USB media, navigation or USB audio" >&2
        exit 2
    fi
    if [ "$print_config" = 0 ] && [ "$(uname -s)" != Linux ]; then
        echo "--usb-host requires Linux (macOS IOUSBHost/usbmuxd may claim phones)" >&2
        exit 2
    fi
    usb_host_device="usb-host,bus=usb-bus.0,vendorid=0x${usb_host%:*},productid=0x${usb_host#*:}"
    lane="$lane usb_host=$usb_host_device"
fi
if [ "$fast_cold" = 1 ]; then lane="$lane fast_cold=1 quiet=1 settings_start=1"; fi
if [ "$print_config" = 1 ]; then
    if [ -n "$snapshot_mode" ]; then echo "$snapshot_mode $snapshot_dir"; fi
    if [ "$vuc_inject" = 1 ]; then
        echo "NAC_VUC_INJECT path=${NAC_VUC_INJECT_PATH:-per-run}"
    fi
    if [ -n "${NAC_VUC_TX_CAPTURE_PATH:-}" ]; then
        echo "NAC_VUC_TX path=$NAC_VUC_TX_CAPTURE_PATH"
    fi
    if [ -n "${NAC_CAR_PRESET:-}" ]; then
        echo "NAC_CAR_PRESET spec=$NAC_CAR_PRESET"
    fi
    if [ "${NAC_ENGINEERING_MODE:-0}" = 1 ]; then
        echo "NAC_ENGINEERING_MODE enabled=1"
    fi
    if [ -n "${NAC_VUC_STRICT:-}" ]; then
        echo "NAC_VUC_STRICT value=$NAC_VUC_STRICT"
    fi
    if [ "$net" = 1 ]; then
        echo "NAC_NATIVE_NET nic=$net_nic_spec backend=$net_backend auto=$net_auto source=$net_source"
    fi
    echo "NAC_NATIVE_WINDOW title=$window_title backend=$window_backend slot=${NAC_QEMU_SLOT:-none}"
    echo "NAC_NATIVE_CONFIG $lane"
    exit 0
fi
if [ "$stock_ui" = 1 ]; then
    echo "run-native-qemu.sh: --stock-ui $lane" >&2
    echo "run-native-qemu.sh: gate it: sh tools/qemu_gate.sh ./run-native-qemu.sh" >&2
fi
if [ "$prepare_only" = 0 ]; then
    [ "${NAC_QEMU_GATE_HELD:-}" = 1 ] || {
        echo 'Use sh tools/qemu_gate.sh ./run-native-qemu.sh' >&2
        echo '  one command for the interactive Stock UI: sh tools/qemu_gate.sh ./run-native-qemu.sh' >&2
        exit 2; }
fi
# Fail before overlay builds: a missing USB/map path is an operator error,
# not a late QEMU argv problem. --print-config still exits above so unit
# tests can resolve flags without requiring the files to exist.
if [ -n "$usb_mp3" ] && [ ! -e "$usb_mp3" ]; then
    echo "run-native-qemu.sh: --usb-mp3 path not found: $usb_mp3" >&2
    exit 2
fi
if [ -n "$nav_map" ] && [ ! -e "$nav_map" ]; then
    echo "run-native-qemu.sh: --nav-map path not found: $nav_map" >&2
    exit 2
fi
if [ -n "${NAC_GUEST_HOOK_DIR:-}" ] && [ ! -d "$NAC_GUEST_HOOK_DIR" ]; then
    echo "run-native-qemu.sh: --guest-hook directory not found: $NAC_GUEST_HOOK_DIR" >&2
    echo '  pass a directory of RAM-only *.sh hooks (see tools/native_guest_hooks.py)' >&2
    exit 2
fi
if [ "$snapshot_mode" = --savevm ] && [ -e "$snapshot_dir" ]; then
    echo "run-native-qemu.sh: --savevm directory already exists: $snapshot_dir" >&2
    echo '  choose a new private directory; --savevm never reuses a snapshot tree' >&2
    exit 2
fi
if [ "$snapshot_mode" = --loadvm ] && [ ! -d "$snapshot_dir" ]; then
    echo "run-native-qemu.sh: --loadvm snapshot directory missing: $snapshot_dir" >&2
    echo "  inspect first: python3 tools/native_snapshot.py inspect $snapshot_dir" >&2
    exit 2
fi
assets=${NAC_ASSETS:-$PWD}
if [ -z "${NAC_ASSETS:-}" ] && [ ! -d firmware ]; then
    assets=$HOME/Documents/peugeot
fi
img=$assets/firmware/w4-44.07.33.32/emulator/images
base=${NAC_STOCK_INITRD:-$assets/emulator-rt/images/rt-stock-full.cpio.gz}
# Resolve the Zig toolchain once, in priority order, so a single NAC_ZIG or
# PATH zig satisfies every boot-time caller (a fresh PC has no
# $assets/tools/zig/zig): explicit NAC_ZIG, the assets tree, this repo's
# tools/zig (the script already assumes CWD is the repo root for tools/),
# then PATH. Fall back to the assets path so the existing missing-file
# error message still names it when nothing is found.
zig=$assets/tools/zig/zig
if [ -n "${NAC_ZIG:-}" ] && [ -x "${NAC_ZIG:-}" ]; then
    zig=$NAC_ZIG
elif [ -x "$assets/tools/zig/zig" ]; then
    zig=$assets/tools/zig/zig
elif [ -x "$PWD/tools/zig/zig" ]; then
    zig=$PWD/tools/zig/zig
elif command -v zig >/dev/null 2>&1; then
    zig=$(command -v zig)
fi
# Guest builders that resolve Zig themselves (build_jukebox_count.sh reads
# NAC_JUKEBOX_COUNT_ZIG) must see the toolchain resolved here. Export only a
# resolved executable; when none was found leave the var unset so the
# builders keep their own fallback paths.
if [ -x "$zig" ]; then
    NAC_JUKEBOX_COUNT_ZIG=${NAC_JUKEBOX_COUNT_ZIG:-$zig}
    export NAC_JUKEBOX_COUNT_ZIG
fi
qemu=${NAC_QEMU:-$HOME/nac-qemu-native/qemu-system-arm}
# Real qemu-system-arm builds are tens of MiB ELF files. --prepare-only tests
# often point NAC_QEMU at a tiny shell stub that cannot carry the nac-gal2d
# marker; skip the grep for those stand-ins (same 1 MiB cutoff as
# tools/w91_carousel_probe.py QEMU_STUB_MAX_BYTES).
qemu_needs_gal2d_marker() {
    [ -s "$1" ] || return 1
    qemu_sz=$(wc -c < "$1" | tr -d ' \n')
    [ "$qemu_sz" -ge 1000000 ] || return 1
    qemu_magic=$(dd if="$1" bs=4 count=1 2>/dev/null | od -An -tx1 | tr -d ' \n')
    case "$qemu_magic" in
        7f454c46|cffaedfe|cefaedfe|feedfacf|feedface|cafebabe|bebafeca) return 0 ;;
        *) return 1 ;;
    esac
}
if [ "${NAC_NATIVE_VUC_SYNC:-0}" = 1 ]; then
    # Opt-in ECSPI1 VUC peer (tools/patches/qemu-vuc-sync.patch): only a QEMU
    # built with that patch clocks the peer, so default to a VUC-synced build
    # instead of silently running the unpatched stock binary.
    # Reproduce from the repo:
    #   sh tools/build_qemu_native.sh
    #   QEMU_DEST=$HOME/nac-qemu-native-vuc sh tools/build_qemu_native.sh
    # The dedicated VUC destination may still be a pre-gal2d build. While
    # GAL2D is on (the default), skip a real binary that lacks nac-gal2d:
    # the DTB still enumerates /dev/uio0, MAGIC never appears, and libGAL
    # reports mmio-absent for every eligible blit.
    if [ -n "${NAC_VUC_QEMU:-}" ]; then
        qemu=$NAC_VUC_QEMU
    else
        qemu=
        for candidate in "$HOME/nac-qemu-native-vuc/qemu-system-arm" \
                         "$HOME/nac-qemu-native/qemu-system-arm"; do
            [ -s "$candidate" ] || continue
            if [ "$gal_shim" = 1 ] && [ "$gal2d" = 1 ] &&
               qemu_needs_gal2d_marker "$candidate" &&
               ! LC_ALL=C grep -aq nac-gal2d "$candidate"; then
                continue
            fi
            qemu=$candidate
            break
        done
        if [ -z "$qemu" ] && { [ "$gal_shim" != 1 ] || [ "$gal2d" != 1 ]; }; then
            qemu=${NAC_VUC_QEMU:-$HOME/nac-qemu-native-vuc/qemu-system-arm}
            [ -s "$qemu" ] || qemu=$HOME/nac-qemu-native/qemu-system-arm
        fi
    fi
    [ -n "$qemu" ] && [ -s "$qemu" ] || { echo "NAC_NATIVE_VUC_SYNC=1 needs the VUC-synced QEMU: set NAC_VUC_QEMU or build it with sh tools/build_qemu_native.sh" >&2; exit 2; }
fi
if [ "$gal_shim" = 1 ] && [ "$gal2d" = 1 ] && [ -n "${qemu:-}" ] && [ -s "$qemu" ]; then
    if qemu_needs_gal2d_marker "$qemu" &&
       ! LC_ALL=C grep -aq nac-gal2d "$qemu"; then
        echo "NAC_GAL2D=1 needs a QEMU built with nac-gal2d (nine-patch unified install at \$HOME/nac-qemu-native). Selected binary $qemu lacks the device; a stale VUC-only build maps /dev/uio0 without MAGIC and libGAL reports mmio-absent." >&2
        exit 2
    fi
fi
# Headed Cocoa and SDL expose the HOME queue. Match cocoa/sdl even after
# --scale rewrites the backend to cocoa,zoom-to-fit=... or sdl,... .
# Other headless lanes keep the explicit VUC sync opt-in.
# On a patched build with the stock carousel assets, clock the peer on the
# already selected binary. Explicit 0 opts out.
headed_interactive=0
case $display in
    cocoa|cocoa,*|sdl|sdl,*) headed_interactive=1 ;;
esac
if [ "$stock_ui" = 1 ] && [ "$headed_interactive" = 1 ] && [ "$gal_shim" = 1 ] &&
   [ -z "${NAC_NATIVE_VUC_SYNC:-}" ] && [ -x "$qemu" ] &&
   [ -s "$assets/firmware/w4-44.07.33.32/extract/SWL/001315031692686757/Firmware/AUTO/Universes/ui-pixel-hd.tar.gz" ] &&
   LC_ALL=C grep -aq NAC_NATIVE_VUC_SYNC "$qemu"; then
    export NAC_NATIVE_VUC_SYNC=1
    case $display in
        sdl|sdl,*) vuc_sync_source=sdl ;;
        *) vuc_sync_source=cocoa ;;
    esac
    echo "NAC_NATIVE_VUC_SYNC=1 source=$vuc_sync_source" >&2
fi
missing_native_file() {
    missing_path=$1
    echo "run-native-qemu.sh: missing $missing_path" >&2
    case $missing_path in
        "$qemu"|*/qemu-system-arm)
            echo "  QEMU binary not found. Build the patched native binary:" >&2
            echo "    export QEMU_SRC=/tmp/nac-native-11.1.4" >&2
            echo "    sh tools/build_qemu_native.sh" >&2
            echo "  Default install path: \$HOME/nac-qemu-native/qemu-system-arm" >&2
            echo "  Override with NAC_QEMU=/path/to/qemu-system-arm" >&2
            ;;
        *)
            echo "  Native assets are missing from $assets" >&2
            echo "  Set NAC_ASSETS to the populated checkout that holds firmware," >&2
            echo "  images, Zig and the boot initramfs (see ASSETS.md)." >&2
            if [ -z "${NAC_ASSETS:-}" ]; then
                echo "  Example: export NAC_ASSETS=\$HOME/Documents/peugeot" >&2
            fi
            ;;
    esac
    exit 1
}
for file in "$img/board-rt.dtb" "$img/zImage" "$img/rootfs-sd.img" "$base" "$qemu"; do
    [ -s "$file" ] || missing_native_file "$file"
done
# Headed SDL and Linux --audio-live fail closed with a rebuild hint instead of
# a late QEMU parser error. -display help / -audiodev help print and exit.
if [ "$print_config" = 0 ] && [ -x "$qemu" ]; then
    case $display in
        sdl|sdl,*)
            if ! "$qemu" -display help 2>&1 | grep -qx 'sdl'; then
                echo "run-native-qemu.sh: this QEMU has no SDL2 display backend" >&2
                echo "  Linux headed windows need SDL2: install libsdl2-dev (Debian/Ubuntu) or sdl2," >&2
                echo "  then rebuild: QEMU_SRC=/tmp/nac-native-11.1.4 sh tools/build_qemu_native.sh" >&2
                echo "  Or pass --headless for a serial-only lane." >&2
                exit 2
            fi
            ;;
    esac
    if [ "$(uname -s)" = Linux ] && [ "$stock_ui" = 1 ] && [ "$display" = none ] &&
       [ -z "$display_flag" ] && [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ] &&
       ! "$qemu" -display help 2>&1 | grep -qx 'sdl'; then
        echo "run-native-qemu.sh: Linux desktop has a display server, but this QEMU has no SDL2 backend" >&2
        echo "  staying headless (display=none). Install libsdl2-dev and rebuild QEMU for a window:" >&2
        echo "    QEMU_SRC=/tmp/nac-native-11.1.4 sh tools/build_qemu_native.sh" >&2
    fi
fi
# Host tools this lane shells out to. dtc is the device-tree compiler (not part
# of QEMU, and absent from many minimal Linux hosts), so a missing one used to
# surface as a bare 'dtc: not found' after the asset work. Name it up front with
# the install hint instead.
for tool in dtc cpio gzip; do
    if command -v "$tool" >/dev/null 2>&1; then continue; fi
    case $tool in
        dtc) hint='install device-tree-compiler (Debian/Ubuntu) or dtc (brew)' ;;
        cpio) hint='install cpio (Debian/Ubuntu)' ;;
        gzip) hint='install gzip' ;;
    esac
    echo "run-native-qemu.sh: missing host tool '$tool' — $hint" >&2
    exit 1
done
staging_start=$(python3 -c 'import time; print(time.monotonic())')
tmp=$(mktemp -d /tmp/nac-native.XXXXXXXX)
# The HOME counter uses the dedicated ECSPI1 channel-5 path.
if [ "$stock_ui" = 1 ] && [ -z "${NAC_VUC_HOME_TRIGGER_PATH:-}" ]; then
    NAC_VUC_HOME_TRIGGER_PATH="$tmp/nac-vuc-home.count"
    printf '0\n' > "$NAC_VUC_HOME_TRIGGER_PATH"
    export NAC_VUC_HOME_TRIGGER_PATH
fi
if [ -n "${NAC_VUC_HOME_TRIGGER_PATH:-}" ]; then
    echo "NAC_VUC_HOME path=$NAC_VUC_HOME_TRIGGER_PATH" >&2
fi

# Host-side VUC RTP injection queue (armed above). Resolve the single path the
# peer polls, export it so a patched QEMU arms vuc_inject_poll at machine init
# and report it in one marker line. The default lives in this run's private temp
# dir, so it disappears with the run; a caller-provided NAC_VUC_INJECT_PATH is
# used verbatim. No argv change.
if [ "$vuc_inject" = 1 ]; then
    vuc_inject_path=${NAC_VUC_INJECT_PATH:-$tmp/nac-vuc-inject.hex}
    export NAC_VUC_INJECT_PATH="$vuc_inject_path"
    echo "NAC_VUC_INJECT path=$vuc_inject_path" >&2
    vuc_tx_capture_path=${NAC_VUC_TX_CAPTURE_PATH:-$tmp/nac-vuc-tx.hex}
    export NAC_VUC_TX_CAPTURE_PATH="$vuc_tx_capture_path"
    echo "NAC_VUC_TX path=$vuc_tx_capture_path" >&2
elif [ -n "${NAC_VUC_TX_CAPTURE_PATH:-}" ]; then
    # Optional guest->host ECSPI1 TX capture (opt-in outside vuc_inject, host-only, never in argv).
    export NAC_VUC_TX_CAPTURE_PATH
    echo "NAC_VUC_TX path=$NAC_VUC_TX_CAPTURE_PATH" >&2
fi
audio_streamer_pid=
bt_hci_pid=
# ---- genuine USB-audio capability probe -------------------------------------
# The stock kernel ships snd-usb-audio and modules.alias carries the generic
# USB-audio class alias, but QEMU 11.1.4's Chipidea root port is an EHCI model
# that registers HIGH speed only (hw/usb/hcd-ehci.c: usb_register_port(...
# USB_SPEED_MASK_HIGH)) while QEMU's usb-audio is a full-speed USB 1.0 device
# (hw/usb/dev-audio.c: .bcdUSB = 0x0100). Attaching it fails at realize time
# ("Warning: speed mismatch ... (full speed) to bus usb-bus.3 (high speed)",
# QEMU exit 1), and QEMU's EHCI has no split transactions for a full-speed
# device behind a high-speed port ("TODO: split transfers are not
# implemented"). Everything else on this path is genuine: shipped module,
# stock udev/ALSA/PulseAudio, real descriptors.
#
# So --audio-live asks the pinned binary itself, once, before the boot, and
# falls back to the ttymxc1 witness lane instead of failing. The probe is a
# paused (-S) QEMU that never executes guest code and quits via QMP;
# it runs inside the gate the launcher already holds, one QEMU at a time.
#   NAC_AUDIO_USB_PROBE=auto|1|0   auto (default): probe; 1/0: pin the verdict
# The verdict is reported as a marker, never inferred from a QEMU version
# string, and cached on the host keyed by the QEMU binary identity (path,
# size, mtime and its sibling .nac-patches-sha256 when present) so repeated
# --audio-live launches skip the paused probe entirely. NAC_BUILD_CACHE=0
# disables the cache; NAC_USB_PROBE_CACHE_DIR overrides its directory.
if [ "$audio_device" = usb ]; then
    # One device per ChipIdea root port. Every ChipIdea bus is a single-port
    # EHCI (no companion controller, no hub), so a second device on an occupied
    # bus kills the realize: "tried to attach usb device ... to a bus with no
    # free ports". The shipped board.dtb exposes three of the four controllers
    # the machine builds, and they are the only ones that can reach the guest:
    #   usb-bus.0 -> usb 1-1 (ci_hdrc.0)   free, or USB storage (--usb-mp3 /
    #                                    --nav-map / combined usb-bot LUNs)
    #   usb-bus.1 -> usb 2-1 (ci_hdrc.1)   solo /dev/persist, or usb-audio when
    #                                    usb-bus.0 holds storage
    #   usb-bus.3 -> usb 3-1 (ci_hdrc.2)   usb-tablet
    # usb-bus.2 realizes in QEMU but is absent from the DTB: a card attached
    # there is never enumerated by Linux (no snd-usb-audio, silent pipe-sink
    # fallback), which is why the card takes usb-bus.0 when that port is free.
    # tools/native_audio_device.py carries the same default; NAC_AUDIO_USB_BUS
    # overrides both. Combined storage moves persist onto the usb-bot on
    # usb-bus.0, which frees usb-bus.1 for --audio-live.
    audio_usb_bus=${NAC_AUDIO_USB_BUS:-usb-bus.0}
    case $audio_usb_bus in
        usb-bus.0|usb-bus.1) ;;
        *) echo "NAC_AUDIO_USB_BUS must be usb-bus.0 or usb-bus.1 (got '$audio_usb_bus'): usb-bus.3 is the usb-tablet's single root port in this lane and usb-bus.2 is absent from the shipped board.dtb (QEMU realizes a device there but the guest never enumerates it)" >&2; exit 2 ;;
    esac
    usb_storage_on_bus0=0
    if [ "$usb_mp3_flag" = 1 ] || [ "$nav_map_flag" = 1 ]; then
        usb_storage_on_bus0=1
    fi
    persist_on_bus1=0
    if [ "$vuc_persist" = 1 ] && [ "$usb_storage_on_bus0" = 0 ]; then
        persist_on_bus1=1
    fi
    if [ -z "${NAC_AUDIO_USB_BUS:-}" ] && [ "$usb_storage_on_bus0" = 1 ]; then
        audio_usb_bus=usb-bus.1
        echo "NAC_NATIVE_AUDIO_USB bus=usb-bus.1 reason=usb-bus.0-holds-storage" >&2
    fi
    if [ "$audio_usb_bus" = usb-bus.0 ] && [ "$usb_storage_on_bus0" = 1 ]; then
        echo "run-native-qemu.sh: NAC_AUDIO_USB_BUS=usb-bus.0 conflicts with USB storage on usb-bus.0 (--usb-mp3/--nav-map). Leave NAC_AUDIO_USB_BUS unset to place usb-audio on usb-bus.1, or use --audio-serial." >&2
        exit 2
    fi
    if [ "$audio_usb_bus" = usb-bus.1 ] && [ "$persist_on_bus1" = 1 ]; then
        echo "run-native-qemu.sh: NAC_AUDIO_USB_BUS=usb-bus.1 conflicts with the /dev/persist medium on usb-bus.1. Leave persist on its own controller and keep usb-audio on usb-bus.0, or combine persist with --usb-mp3/--nav-map so storage shares usb-bus.0." >&2
        exit 2
    fi
    usb_probe=${NAC_AUDIO_USB_PROBE:-auto}
    case $usb_probe in
        auto|'') usb_probe=auto ;;
        0|1) ;;
        *) echo "NAC_AUDIO_USB_PROBE must be auto, 0 or 1 (got '$usb_probe')" >&2; exit 2 ;;
    esac
    if [ "$usb_probe" = auto ] && [ "$prepare_only" = 1 ]; then
        # Assemble/print lanes never boot, so they never probe.
        echo "NAC_NATIVE_AUDIO_USB qemu=unprobed device=usb-audio bus=$audio_usb_bus" >&2
    elif [ "$usb_probe" = auto ]; then
        # Cache the paused-probe verdict under the host cache. The key covers
        # the QEMU path, size, mtime and the patch manifest beside it, so a
        # rebuilt or swapped binary re-probes while repeated launches hit in a
        # few shell builtins plus two stat() calls. A missing cache root or
        # NAC_BUILD_CACHE=0 simply runs the probe as before.
        probe_cache_dir=${NAC_USB_PROBE_CACHE_DIR:-${HOST_CACHE_DIR:-}}
        if [ -z "$probe_cache_dir" ]; then
            probe_cache_home=${XDG_CACHE_HOME:-${HOME:-}}
            if [ -n "$probe_cache_home" ]; then
                probe_cache_dir=$probe_cache_home/psa-nac-emulator
            fi
        fi
        probe_cache_on=1
        case ${NAC_BUILD_CACHE:-1} in
            0|off|false|no|disabled|'') probe_cache_on=0 ;;
        esac
        probe_cache_file=
        probe_cache_key=
        if [ "$probe_cache_on" = 1 ] && [ -n "$probe_cache_dir" ] && [ -r "$qemu" ]; then
            probe_qemu_meta=$(stat -c '%s:%.9Y:%Z' "$qemu" 2>/dev/null ||
                stat -f '%z:%m:%c' "$qemu" 2>/dev/null || echo missing)
            case $qemu in
                */*) probe_stamp=${qemu%/*}/.nac-patches-sha256 ;;
                *) probe_stamp=./.nac-patches-sha256 ;;
            esac
            if [ -r "$probe_stamp" ]; then
                probe_stamp_meta=$(cksum < "$probe_stamp" 2>/dev/null || echo unreadable)
            else
                probe_stamp_meta=absent
            fi
            probe_cache_key="v1|$qemu|$probe_qemu_meta|$probe_stamp_meta|$audio_usb_bus"
            # File name keys on the binary identity; the recorded line also
            # carries the manifest so a patch-change rewrites the same entry.
            probe_cache_id="v1|$qemu|$probe_qemu_meta|$audio_usb_bus"
            probe_ck=$(printf '%s\n' "$probe_cache_id" | cksum)
            probe_crc=${probe_ck%% *}
            probe_len=${probe_ck#* }
            probe_len=${probe_len%% *}
            probe_cache_file=$probe_cache_dir/usb-audio-probe-$probe_crc-$probe_len
        fi
        usb_probe=
        if [ -n "$probe_cache_file" ] && [ -r "$probe_cache_file" ]; then
            probe_cached_key=
            probe_cached_verdict=
            {
                IFS= read -r probe_cached_key || true
                IFS= read -r probe_cached_verdict || true
            } < "$probe_cache_file"
            if [ "$probe_cached_key" = "$probe_cache_key" ]; then
                case $probe_cached_verdict in
                    0|1)
                        usb_probe=$probe_cached_verdict
                        echo "NAC_NATIVE_AUDIO_USB_PROBE cache=hit verdict=$usb_probe" >&2
                        ;;
                esac
            fi
        fi
        if [ -z "$usb_probe" ]; then
            if [ -n "$probe_cache_file" ]; then
                echo "NAC_NATIVE_AUDIO_USB_PROBE cache=miss" >&2
            fi
            # QMP processes quit in the main loop, after device realization.
            # A speed mismatch exits nonzero before that. Bound a stuck monitor
            # and reap the paused process before starting the actual guest.
            printf '%s\n' '{"execute":"qmp_capabilities"}' '{"execute":"quit"}' |
                "$qemu" -M sabrelite -display none -monitor none -serial none -nic none -S \
                    -qmp stdio -audiodev none,id=nacprobe \
                    -device "usb-audio,audiodev=nacprobe,bus=$audio_usb_bus" \
                    >/dev/null 2>&1 &
            probe_pid=$!
            if [ -n "${NAC_AUDIO_USB_PROBE_WAIT:-}" ]; then
                sleep "$NAC_AUDIO_USB_PROBE_WAIT"
            else
                ticks=0
                while [ "$ticks" -lt 40 ] && kill -0 "$probe_pid" 2>/dev/null; do
                    sleep 0.05
                    ticks=$((ticks + 1))
                done
            fi
            usb_probe=0
            if kill -0 "$probe_pid" 2>/dev/null; then
                kill "$probe_pid" 2>/dev/null || true
                wait "$probe_pid" 2>/dev/null || true
            elif wait "$probe_pid" 2>/dev/null; then
                usb_probe=1
            fi
            if [ -n "$probe_cache_file" ]; then
                if mkdir -p "$probe_cache_dir" 2>/dev/null; then
                    probe_cache_tmp="$probe_cache_file.$$"
                    if printf '%s\n%s\n' "$probe_cache_key" "$usb_probe" > "$probe_cache_tmp" 2>/dev/null; then
                        if mv -f "$probe_cache_tmp" "$probe_cache_file" 2>/dev/null; then
                            echo "NAC_NATIVE_AUDIO_USB_PROBE cache=store verdict=$usb_probe" >&2
                        else
                            rm -f "$probe_cache_tmp" 2>/dev/null || true
                        fi
                    else
                        rm -f "$probe_cache_tmp" 2>/dev/null || true
                    fi
                fi
            fi
        fi
    fi
    if [ "$usb_probe" = auto ]; then
        : # assemble/print only: the requested lane stays as-is, no verdict
    elif [ "$usb_probe" = 1 ]; then
        echo "NAC_NATIVE_AUDIO_USB qemu=supported device=usb-audio bus=$audio_usb_bus" >&2
    else
        audio_device=serial
        echo "NAC_NATIVE_AUDIO_FALLBACK reason=qemu-usb-fs-unsupported to=serial-witness" >&2
        if [ -z "$audio_streamer" ]; then
            echo 'run-native-qemu.sh: --audio-live needs a host PCM sink for the serial fallback' >&2
            echo '  (no QEMU usb-audio support in this binary and no streamer: set NAC_AUDIO_STREAMER)' >&2
            exit 2
        fi
    fi
fi
gles_pid=
cleanup_native() {
    if [ -n "$gles_pid" ]; then
        kill "$gles_pid" 2>/dev/null || true
        wait "$gles_pid" 2>/dev/null || true
    fi
    if [ -n "${bt_hci_pid:-}" ]; then
        kill "$bt_hci_pid" 2>/dev/null || true
    fi
    if [ -n "${audio_streamer_pid:-}" ]; then
        kill "$audio_streamer_pid" 2>/dev/null || true
    fi
    rm -rf "$tmp"
}
trap cleanup_native EXIT
# ---- Navigation owner map fail-closed preflight -----------------------------
if [ "$nav_map_flag" = 1 ]; then
    nav_pf_json="$tmp/nav-map-preflight.json"
    set +e
    if [ -n "$nav_map_dir" ]; then
        python3 tools/native_nav_map_preflight.py \
            --map-path "$nav_map_dir" --drive-image "$nav_map" \
            --label "$nav_map_label" --json > "$nav_pf_json" 2>"$tmp/nav-map-preflight.err"
    else
        python3 tools/native_nav_map_preflight.py \
            --map-path "$nav_map" \
            --label "$nav_map_label" --json > "$nav_pf_json" 2>"$tmp/nav-map-preflight.err"
    fi
    nav_pf_rc=$?
    set -e
    if [ "$nav_pf_rc" = 0 ]; then
        nav_map_fmt=$(python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print((d.get("image") or {}).get("format") or (d.get("share") or {}).get("image_format") or "")' "$nav_pf_json")
        case $nav_map_fmt in raw|qcow2) ;; *)
            echo "run-native-qemu.sh: --nav-map preflight returned unsupported format '$nav_map_fmt'" >&2
            exit 1 ;;
        esac
        echo "NAC_NAV_MAP_PREFLIGHT state=pass format=$nav_map_fmt image=$nav_map dir=${nav_map_dir:-none}" >&2
    elif [ "$nav_pf_rc" = 2 ] && [ -n "$nav_map_dir" ]; then
        # When debugfs is unavailable on macOS, allow ONLY if the paired
        # directory itself passes full preflight AND the image itself has zero
        # failure reasons and only image_inspection_unavailable.
        nav_dir_json="$tmp/nav-map-dir-preflight.json"
        nav_img_json="$tmp/nav-map-img-preflight.json"
        nav_pf_ok=$(python3 - "$nav_pf_json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
print("1" if (not d.get("reasons") and d.get("blocked") == ["image_inspection_unavailable"]) else "0")
PY
)
        if [ "$nav_pf_ok" != 1 ]; then
            echo "run-native-qemu.sh: --nav-map preflight BLOCKED:" >&2
            python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print("reasons:", d.get("reasons"), "blocked:", d.get("blocked"))' "$nav_pf_json" >&2
            exit 2
        fi
        if ! python3 tools/native_nav_map_preflight.py \
                --map-path "$nav_map_dir" --json > "$nav_dir_json" 2>"$tmp/nav-map-dir.err"; then
            echo "run-native-qemu.sh: --nav-map directory preflight FAILED for $nav_map_dir:" >&2
            cat "$tmp/nav-map-dir.err" >&2
            python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print("reasons:", d.get("reasons"), "blocked:", d.get("blocked"))' "$nav_dir_json" >&2 2>/dev/null || true
            exit 1
        fi
        set +e
        python3 tools/native_nav_map_preflight.py \
            --map-path "$nav_map" --label "$nav_map_label" --json > "$nav_img_json" 2>"$tmp/nav-map-img.err"
        nav_img_rc=$?
        set -e
        if [ "$nav_img_rc" != 2 ]; then
            echo "run-native-qemu.sh: --nav-map image preflight failed (rc=$nav_img_rc) for $nav_map" >&2
            cat "$tmp/nav-map-img.err" >&2
            exit 1
        fi
        nav_map_fmt=$(python3 - "$nav_img_json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
ok = (not d.get("reasons") and d.get("blocked") == ["image_inspection_unavailable"]
      and d.get("transport_ok") and (d.get("image") or {}).get("format") in ("raw", "qcow2"))
print(d["image"]["format"] if ok else "")
PY
)
        if [ -z "$nav_map_fmt" ]; then
            echo "run-native-qemu.sh: --nav-map image preflight refused $nav_map:" >&2
            python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print("reasons:", d.get("reasons"), "blocked:", d.get("blocked"))' "$nav_img_json" >&2 2>/dev/null || true
            exit 2
        fi
        echo "NAC_NAV_MAP_PREFLIGHT state=dir-verified-image-uninspected reason=image_inspection_unavailable format=$nav_map_fmt dir=$nav_map_dir image=$nav_map" >&2
    else
        echo "run-native-qemu.sh: --nav-map preflight refused $nav_map (rc=$nav_pf_rc):" >&2
        if [ -s "$nav_pf_json" ]; then
            python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print("reasons:", d.get("reasons"), "blocked:", d.get("blocked"))' "$nav_pf_json" >&2 2>/dev/null || cat "$nav_pf_json" >&2
        else
            cat "$tmp/nav-map-preflight.err" >&2
        fi
        if [ "$nav_pf_rc" = 2 ] && [ -z "$nav_map_dir" ]; then
            echo "  debugfs (e2fsprogs) is absent: pass NAC_NAV_MAP_DIR=<owner-export-dir> for paired preflight or install e2fsprogs" >&2
            echo "  macOS: brew install e2fsprogs  (keg-only sbin is searched automatically)" >&2
            echo "  Linux: apt install e2fsprogs" >&2
        fi
        exit "$nav_pf_rc"
    fi
fi
if [ "$home_trace_plugin" = 1 ]; then
    python3 tools/native_home_trace.py "$assets/firmware/w4-44.07.33.32" "$tmp/home-trace.so"
fi
dtc -qqq -I dtb -O dts -o "$tmp/board.dts" "$img/board-rt.dtb"
cat tools/native-lcdif.dtsi >> "$tmp/board.dts"
if [ "$lvds" = 1 ]; then
    cat tools/native-lvds.dtsi >> "$tmp/board.dts"
    echo "NAC_STOCK_LVDS platform=conti,lvds_display_driver status=okay"
fi
dtc -qqq -I dts -O dtb -o "$tmp/board.dtb" "$tmp/board.dts"
if [ "$mode" = stock ]; then
    boot_initrd=$base
    boot_log_level=info
    boot_show_status=1
    if [ "$boot_quiet" = 1 ]; then
        boot_log_level=warning
        boot_show_status=0
    fi
    echo "NAC_NATIVE_BOOT_CONSOLE quiet=$boot_quiet log_level=$boot_log_level show_status=$boot_show_status" >&2
    append="console=ttymxc0,115200 clk_ignore_unused nowatchdog root=/dev/mmcblk3 rootwait systemd.unit=${NAC_NATIVE_STOCK_UNIT:-nac-full-os.target} systemd.log_level=$boot_log_level systemd.log_target=console systemd.show_status=$boot_show_status"
    if [ "$fast_cold" = 1 ]; then append="$append quiet loglevel=3"; fi
    if [ "$stock_ui" = 1 ] && [ "$display" != none ]; then
        append="$append nac.interactive=1"
    elif [ "$stock_ui" = 1 ]; then
        # Headless stock-UI: nac.core_null=1 pins kernel.core_pattern=/dev/null
        # (sem_cfg / MediaApp 34-170 MB core compression stalled the 2026-12-22
        # slot-1 boot by ~44 s) and stage.sh also masks the hardware-only
        # connman/bluetooth units whose restart storm emitted ~1900 console
        # lines per boot. The mock connection hook still owns net.connman.
        append="$append nac.core_null=1"
    fi
    # Stock WHD needs the Climate, Phone and Nav group providers.
    columns_default=0
    if [ "$stock_ui" = 1 ] && [ "$hmi_apps" != 0 ] && [ "${NAC_NATIVE_VUC_SYNC:-0}" = 1 ]; then
        columns_default=1
    fi
    if [ "${NAC_RT_STATUSBAR_COLUMNS:-$columns_default}" = 1 ]; then
        append="$append nac.statusbar_columns=1"
    fi
    if [ "$radio_mock" = 1 ]; then
        append="$append nac.radio_mock=1"
    fi
    if [ "$nav_start" = 1 ]; then
        append="$append nac.nav_start=1"
    fi
    # Tell the guest initramfs that this boot has a real HCI responder on the
    # second serial port. stage.sh keeps the stock bluetooth.service (Continental
    # CSR Synergy over ttymxc1) only for `nac.bt_hci=1`, and masks it otherwise
    # under nac.interactive=1 so the unmatchable unit cannot crash-loop.
    if [ "$bt_hci" = 1 ]; then
        append="$append nac.bt_hci=1"
    fi
    # The stock HMI unit tree preloads /tmp/nac/libNacStreamBridge.so; the same
    # fb0 build as the framebuffer build replaces the packed overlay's copy (stage.sh
    # copies /nac-full/helpers into /tmp/nac), so the real HMI presents frames
    # straight to /dev/fb0 instead of a TCP viewer this lane never had.
    # GENUINE STOCK DISPLAY (NAC_STOCK_GAL_SHIM=1): stage NO native-fb bridge
    # — neither the libNacStreamBridge.so helper nor the zz-nac-native-fb.conf
    # HMI drop-in. The unmasked stock wayland.service (winston) + the software
    # libGAL own /dev/fb0; bridge staging here would fight the stock display
    # stack and fake lit-fb0 evidence. report.sh proves the absence with
    # NAC_FULLOS_DISPLAY_MODE mode=stock-wayland + NAC_FULLOS_FB_BRIDGE
    # bridge_pids=none.
    native_cpio=""
    if [ "$gal_shim" = 1 ]; then
        echo "NAC_STOCK_GAL_SHIM native_fb_bridge=excluded mode=genuine-stock-display diag=$gal_diag"
    else
        native_cpio="$tmp/native.cpio.gz"
        mkdir -p "$tmp/fb0/nac-full/helpers"
        [ -s "$zig" ] || missing_native_file "$zig"
        mkdir "$tmp/nac"
        "$zig" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
            -fno-stack-protector -nostdlib -fno-unwind-tables -fno-asynchronous-unwind-tables \
            -fPIC -DNAC_NATIVE_FB -c emulator-rt/guest-src/nac_native_display.c -o "$tmp/fb.o"
        "$zig" ld.lld -m armelf_linux_eabi -shared --hash-style=both --allow-shlib-undefined \
            -o "$tmp/nac/libNacStreamBridge.so" "$tmp/fb.o"
        cp "$tmp/nac/libNacStreamBridge.so" "$tmp/fb0/nac-full/helpers/libNacStreamBridge.so"
        # HMI unit drop-in: env for the fb0 lane. The unit tree already carries the
        # composition/status-line env; this adds the tablet + trace keys the boot
        # needs so the lane is explicit about what it launches.
        mkdir -p "$tmp/fb0/nac-full/run/systemd/system/ovip-sys-hmi-uifwkappprocess.service.d"
        cat > "$tmp/fb0/nac-full/run/systemd/system/ovip-sys-hmi-uifwkappprocess.service.d/zz-nac-native-fb.conf" <<'EOF'
# run-native-qemu.sh --stock-os fb0 lane: the HMI presents through the same
# libNacStreamBridge.so build the framebuffer build uses; no shipped byte changes.
[Service]
Environment=NAC_NATIVE_TABLET=/dev/input/event0
Environment=NAC_RT_TRACE_HMI=1
Environment=NAC_RT_STATUSBAR_REPARENT=1
Environment=NAC_RT_STATUSBAR_SHARED_LAYOUT=1
EOF
        (cd "$tmp/fb0" && printf '%s\n' \
             nac-full \
             nac-full/helpers \
             nac-full/helpers/libNacStreamBridge.so \
             nac-full/run \
             nac-full/run/systemd \
             nac-full/run/systemd/system \
             nac-full/run/systemd/system/ovip-sys-hmi-uifwkappprocess.service.d \
             nac-full/run/systemd/system/ovip-sys-hmi-uifwkappprocess.service.d/zz-nac-native-fb.conf \
             | cpio -o -H newc > "$tmp/native.cpio")
        gzip -c "$tmp/native.cpio" > "$native_cpio"
    fi
    gal_cpio=""
    if [ "$gal_stub" = 1 ]; then
        # Opt-in galcore-stub / gal-shim RAM overlay (option B of
        # notes/re/winston-fbdev-design-2026-12-12.md). The extra cpio is
        # appended AFTER the packed overlay: later initramfs members win, so
        # it carries the units/markers, the built software libGAL and — shim
        # mode only — a mask.list copy without the wayland.service line
        # (stage.sh applies masks after the overlay copy, so replacing the
        # packed list is the only unmask path). Everything is RAM-only;
        # unset the flags and this block is skipped entirely (byte-identical
        # default assembly). Opt-out inside a live guest: umount
        # /usr/lib/libGAL.so, rm /dev/galcore, or just power off (snapshot).
        gal_mode=stub
        if [ "$gal_shim" = 1 ]; then gal_mode=shim; fi
        mkdir -p "$tmp/gal"
        if [ "$gles_bridge" = 1 ]; then
            NAC_ASSETS="$assets" NAC_GAL_ZIG="$zig" NAC_GLES_HOST=0 NAC_GLES_DISPATCH=1 \
                sh emulator-rt/guest-src/nac_gles_bridge_client.build.sh "$tmp/gal/libNacGlesBridge.so"
        fi
        gal_mt_touch=0
        if [ "$input_fix" = 1 ] && [ "$mt_touch" = 1 ]; then gal_mt_touch=1; fi
        gal_jukebox=0
        if [ -n "$usb_mp3" ] || [ "$audio_live" = 1 ] || \
           [ -n "${NAC_AUDIO_SOCK:-}" ] || [ "$stock_ui" = 1 ]; then
            gal_jukebox=1
        fi
        if [ -f tools/gal_block.py ]; then
            python3 tools/gal_block.py \
                --tmp "$tmp" --assets "$assets" --zig "$zig" \
                --base "$base" --mode "$gal_mode" \
                --gal-shim "$gal_shim" --gal2d "$gal2d" \
                --stock-ui "$stock_ui" --prepare-only "$prepare_only" \
                --diag "$gal_diag" --home-call "$home_call" \
                --home-bus "$home_bus" --vuc-watch "$vuc_watch" \
                --mt-touch "$gal_mt_touch" \
                --mt-touch-out "$tmp/input/nac-full/scripts/nac-mt-touch-bridge" \
                --jukebox "$gal_jukebox" \
                --jukebox-out "$tmp/nac-jukebox-count"
        else
        libgal_arg=""
        wlegl_arg=""
        gal2d_map_arg=""
        if [ "$gal_shim" = 1 ]; then
            # tools/host_build_cache.py: content-addressed host cache, so a
            # repeated boot with unchanged sources/docs copies the previously
            # built artifact instead of re-running Zig (NAC_BUILD_CACHE=0
            # forces a fresh compile). Offline, RAM-only, no guest code.
            # Overridable sources are optional key inputs: a missing source
            # reaches the build script's own "not delivered yet" exit 3
            # instead of failing in cache-key setup.
            python3 tools/host_build_cache.py --name gal-soft2d \
                --out "$tmp/gal/libGAL.so" --out-env NAC_GAL_SOFT2D_OUT \
                --key-file emulator-rt/guest-src/build_gal_soft2d.sh \
                --key-file-optional "${NAC_GAL_SOFT2D_SRC:-emulator-rt/guest-src/nac_gal_soft2d.c}" \
                --key-file-optional "${NAC_GAL_FMT_EXACT_HEADER:-/nonexistent}" \
                --key-file-optional "$assets/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/libc.so.6" \
                --key-file-optional "$PWD/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/libc.so.6" \
                --key-env NAC_GAL_FMT_EXACT_HEADER --key-env NAC_GAL_EXTRA_LIBS \
                --tool "$zig" \
                -- sh emulator-rt/guest-src/build_gal_soft2d.sh
            libgal_arg="--libgal $tmp/gal/libGAL.so"
            if [ "$home_call" = 1 ]; then
                # Compile the stock D-Bus helper without changing the base
                # archive or the helper used by broker registration replays.
                rootfs="$assets/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
                "$zig" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
                    -fno-stack-protector -nostdlib -fno-unwind-tables -fno-asynchronous-unwind-tables \
                    -fPIC -c emulator-rt/guest-src/nac_dbus_call.c -o "$tmp/gal/home-call.o"
                "$zig" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
                    --allow-shlib-undefined -o "$tmp/gal/libNacHomeCall.so" "$tmp/gal/home-call.o" \
                    "$rootfs/usr/lib/libdbus-1.so.3" "$rootfs/lib/libc.so.6"
            fi
            if [ "$home_bus" = 1 ]; then
                gio="$assets/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib"
                "$zig" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
                    -Wl,-T,emulator-rt/guest-src/nac_home_bus.ld \
                    -DNAC_GUEST -o "$tmp/gal/nac-home-bus" emulator-rt/guest-src/nac_home_bus.c \
                    "$gio/libgio-2.0.so.0" "$gio/libgobject-2.0.so.0" \
                    "$gio/libgthread-2.0.so.0" "$gio/libglib-2.0.so.0" -lpthread
            fi
            if [ "$vuc_watch" = 1 ]; then
                "$zig" cc -target arm-linux-musleabihf -mcpu=cortex_a9 -Os -static \
                    -o "$tmp/gal/nac-vuc-watch" emulator-rt/guest-src/nac_vuc_watch.c
            fi
            python3 tools/host_build_cache.py --name wayland-egl \
                --out "$tmp/gal/libNacWaylandEgl.so" \
                --out-env NAC_WAYLAND_EGL_OUT \
                --key-file emulator-rt/guest-src/build_wayland_egl.sh \
                --key-file-optional "${NAC_WAYLAND_EGL_SRC:-emulator-rt/guest-src/nac_wayland_egl.c}" \
                --key-file-optional "$assets/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/libc.so.6" \
                --key-file-optional "$PWD/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/libc.so.6" \
                --key-env NAC_WAYLAND_EGL_HOST \
                --tool "$zig" \
                -- sh emulator-rt/guest-src/build_wayland_egl.sh
            wlegl_arg="--wayland-egl $tmp/gal/libNacWaylandEgl.so"
            if [ "$gal2d" = 1 ]; then
                # Guest-side blitter-window preload (nac_gal2d_map.c): maps the
                # nac-gal2d MMIO page (0x0204c000, MAGIC 0x4e414732) into the stock
                # winston process and exports NAC_GAL2D_MMIO for the software libGAL
                # above, whose ABI forbids open/mmap/ioctl itself. Silent fallback
                # when /dev/mem or MAGIC is absent, so an unpatched QEMU runs the
                # same software loop. Same content-addressed host cache as the other
                # per-boot guest builds (NAC_BUILD_CACHE=0 forces a rebuild).
                python3 tools/host_build_cache.py --name gal2d-map \
                    --out "$tmp/gal/libNacGal2dMap.so" \
                    --out-env NAC_GAL2D_MAP_OUT \
                    --key-file emulator-rt/guest-src/build_gal2d_map.sh \
                    --key-file-optional "${NAC_GAL2D_MAP_SRC:-emulator-rt/guest-src/nac_gal2d_map.c}" \
                    --key-file-optional "$assets/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/libc.so.6" \
                    --key-file-optional "$PWD/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/libc.so.6" \
                    --key-env NAC_GAL2D_MAP_SRC \
                    --tool "$zig" \
                    -- sh emulator-rt/guest-src/build_gal2d_map.sh
                gal2d_map_arg="--gal2d-map $tmp/gal/libNacGal2dMap.so"
            fi
        fi
        listing=""
        if [ "$prepare_only" = 1 ]; then listing="--print-listing"; fi
        diag=""
        if [ "$gal_diag" = 1 ]; then diag="--diag"; fi
        stock_ui_payload=""
        if [ "$stock_ui" = 1 ]; then stock_ui_payload="--stock-ui"; fi
        # shellcheck disable=SC2086
        NAC_ASSETS="$assets" python3 tools/build_gal_shim_overlay.py \
            --mode "$gal_mode" --base "$base" $libgal_arg $wlegl_arg \
            $gal2d_map_arg $stock_ui_payload \
            --out "$tmp/gal.cpio.gz" $diag $listing
        fi
        gal_cpio="$tmp/gal.cpio.gz"
    fi
    mesa_cpio=""
    if [ "$gal_shim" = 1 ]; then
        if [ -f tools/mesa_block.py ]; then
            python3 tools/mesa_block.py --tmp "$tmp" --assets "$assets" \
                --base "$base"
            if [ -f "$tmp/mesa-display.cpio.gz" ]; then
                mesa_cpio="$tmp/mesa-display.cpio.gz"
            fi
        elif python3 tools/build_mesa_display_overlay.py --check-base "$base"; then
            echo "NAC_STOCK_MESA_DISPLAY state=present-in-base"
        else
            mesa_guest_root="$PWD/emulator-rt/guest"
            [ -f "$mesa_guest_root/assets/readwrite-data.tar.gz" ] || \
                mesa_guest_root="$assets/emulator-rt/guest"
            NAC_ASSETS="$assets" python3 tools/host_build_cache.py \
                --name mesa-display \
                --out "$tmp/mesa-display.cpio.gz" \
                --out-env NAC_MESA_DISPLAY_OUT \
                --key-file tools/build_mesa_display_overlay.py \
                --key-tree "$mesa_guest_root/assets" \
                --key-file "$mesa_guest_root/datetimedisp-seed.sh" \
                --key-file "$mesa_guest_root/libNacPclSeed.so" \
                --key-file "$mesa_guest_root/libNacAfwInit.so" \
                --key-file "$mesa_guest_root/libNacX11Grab.so" \
                --key-file "$mesa_guest_root/libEmpty.so" \
                --key-file-optional "$assets/emulator-rt/guest/mesa/dri/swrast_dri.so" \
                --key-file-optional "$PWD/emulator-rt/guest/mesa/dri/swrast_dri.so" \
                --key-file-optional "$assets/emulator-rt/guest/assets/pixel-whd/FOND_trame_whd.png" \
                --key-file-optional "$assets/emulator-rt/guest/assets/ui-app-data-resource.tar.gz" \
                -- python3 tools/build_mesa_display_overlay.py \
                    --assets "$assets" --guest-root "$mesa_guest_root"
            mesa_cpio="$tmp/mesa-display.cpio.gz"
        fi
    fi
    if [ "$gal_shim" = 1 ] && [ "$input_fix" = 0 ]; then
        # Not an error: the verified rendering lane must stay byte-identical
        # until this lane has runtime evidence of its own.
        echo "NAC_STOCK_INPUT off=1 hint=NAC_STOCK_INPUT=1 for seat-bound input"
    fi
    input_cpio=""
    if [ "$input_fix" = 1 ]; then
        # W63 seat-bound input (notes/re/w63-wayland-input-2026-12-13.md). A
        # third RAM cpio, appended last, carrying only new files: the udev role
        # rule (copied to /run/udev/rules.d by the script), the generated-config
        # helper and the wayland.service drop-in that points winston at it.
        # Nothing shipped is replaced and no rootfs byte is written.
        if [ "$gal_shim" != 1 ]; then
            echo "NAC_STOCK_INPUT inert=1 reason=wayland.service-masked (needs NAC_STOCK_GAL_SHIM=1)"
        fi
        mkdir -p "$tmp/input/nac-full/scripts" \
                 "$tmp/input/nac-full/run/systemd/system/wayland.service.d"
        cp emulator-rt/guest/stock-overlay/gal-shim/nac-input-seat.sh \
           "$tmp/input/nac-full/scripts/nac-input-seat.sh"
        cp emulator-rt/guest/stock-overlay/gal-shim/nac-input-tablet.rules \
           "$tmp/input/nac-full/scripts/nac-input-tablet.rules"
        cp emulator-rt/guest/stock-overlay/gal-shim/wayland-input.conf \
           "$tmp/input/nac-full/run/systemd/system/wayland.service.d/zz-nac-input.conf"
        chmod 0755 "$tmp/input/nac-full/scripts/nac-input-seat.sh"
        mt_members=""
        if [ "$mt_touch" = 1 ]; then
            # W64: the bridge binary is built here (never committed) and packed
            # with its helper script, udev rule, its own drop-in, and the
            # dedicated nac-mt-touch.service unit (W66: module loading needs
            # CAP_SYS_MODULE, which wayland.service's restrict.conf drops;
            # the unit's READY edge guarantees the node before the seat
            # script runs).
            if [ -x "$tmp/input/nac-full/scripts/nac-mt-touch-bridge" ]; then
                :
            else
            python3 tools/host_build_cache.py --name mt-touch-bridge \
                --out "$tmp/input/nac-full/scripts/nac-mt-touch-bridge" \
                --out-env NAC_MT_OUT \
                --key-file emulator-rt/guest-src/build_nac_mt_touch_bridge.sh \
                --key-file emulator-rt/guest-src/nac_mt_touch_bridge.c \
                --tool "$zig" \
                -- sh emulator-rt/guest-src/build_nac_mt_touch_bridge.sh
            fi
            cp emulator-rt/guest/stock-overlay/gal-shim/nac-mt-touch.sh \
               "$tmp/input/nac-full/scripts/nac-mt-touch.sh"
            cp emulator-rt/guest/stock-overlay/gal-shim/nac-mt-touch.rules \
               "$tmp/input/nac-full/scripts/nac-mt-touch.rules"
            cp emulator-rt/guest/stock-overlay/gal-shim/nac-mt-touch.conf \
               "$tmp/input/nac-full/run/systemd/system/wayland.service.d/zz-nac-0mt-touch.conf"
            cp emulator-rt/guest/stock-overlay/gal-shim/nac-mt-touch.service \
               "$tmp/input/nac-full/run/systemd/system/nac-mt-touch.service"
            chmod 0755 "$tmp/input/nac-full/scripts/nac-mt-touch.sh"
            mt_members="nac-full/scripts/nac-mt-touch.sh
nac-full/scripts/nac-mt-touch.rules
nac-full/scripts/nac-mt-touch-bridge
nac-full/run/systemd/system/nac-mt-touch.service
nac-full/run/systemd/system/wayland.service.d/zz-nac-0mt-touch.conf"
        fi
        if [ "$prepare_only" = 1 ]; then
            (cd "$tmp/input" && printf '%s\n' \
                 nac-full \
                 nac-full/scripts \
                 nac-full/scripts/nac-input-seat.sh \
                 nac-full/scripts/nac-input-tablet.rules \
                 nac-full/run \
                 nac-full/run/systemd \
                 nac-full/run/systemd/system \
                 nac-full/run/systemd/system/wayland.service.d \
                 nac-full/run/systemd/system/wayland.service.d/zz-nac-input.conf \
                 $mt_members \
                 | cpio -o -H newc > "$tmp/input.cpio")
            gzip -c "$tmp/input.cpio" > "$tmp/input.cpio.gz"
        else
            python3 tools/final_staging.py "$tmp/input" "$tmp/input.cpio.gz"
        fi
        input_cpio="$tmp/input.cpio.gz"
        if [ "$prepare_only" = 1 ]; then
            # Proves the real archive contents (not just the intent above).
            cpio -it < "$tmp/input.cpio" | while IFS= read -r member; do
                echo "NAC_STOCK_INPUT_MEMBER $member"
            done
        fi
        if [ "$mt_touch" = 1 ]; then
            echo "NAC_STOCK_INPUT seat=${NAC_INPUT_SEATS:-1} role=/dev/input/nac-touch0 role-fallback=/dev/input/nac-tablet0 config=/run/nac-input/compositor.conf members=8 mt_touch=1"
        else
            echo "NAC_STOCK_INPUT seat=${NAC_INPUT_SEATS:-1} role=/dev/input/nac-tablet0 config=/run/nac-input/compositor.conf members=3"
        fi
    fi
    aec_cpio=""
    if [ "$aec_watch" = 1 ]; then
        aec_dir="$tmp/aec-watch/nac-full"
        aec_units="$aec_dir/run/systemd/system"
        afw_dropin=ovip-core-ssw-application-framework.service.d
        aec_source=emulator-rt/guest/stock-overlay/aec-watch
        mkdir -p "$aec_dir/helpers" "$aec_units/$afw_dropin"
        dbus_lib="$assets/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/libdbus-1.so.3"
        # Reuse the stock ARM loader's contiguous REL table layout.
        "$zig" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
            -Wl,-T,emulator-rt/guest-src/nac_home_bus.ld \
            -o "$aec_dir/helpers/nac-stock-aec-watch" emulator-rt/guest-src/nac_stock_aec_watch.c "$dbus_lib"
        cp "$aec_source/nac-stock-aec-watch.service" "$aec_units/"
        cp "$aec_source/zz-nac-aec-watch.conf" "$aec_units/$afw_dropin/"
        (cd "$tmp/aec-watch" && find nac-full -print | sort | cpio -o -H newc > "$tmp/aec-watch.cpio")
        aec_cpio="$tmp/aec-watch.cpio.gz"
        gzip -c "$tmp/aec-watch.cpio" > "$aec_cpio"
        if [ "$prepare_only" = 1 ]; then cpio -it < "$tmp/aec-watch.cpio"; fi
    fi
    audio_cpio=""
    if [ "$audio_null" = 1 ]; then
        audio_dir="$tmp/audio-null/nac-full"
        audio_units="$audio_dir/run/systemd/system"
        audio_source=emulator-rt/guest/stock-overlay/audio-null
        mkdir -p "$audio_dir/scripts" "$audio_units/pulseaudio.service.d" \
                 "$audio_units/nac-full-os.target.d"
        cp "$audio_source/nac-stock-audio-null.sh" "$audio_dir/scripts/"
        cp "$audio_source/pulseaudio.conf" "$audio_units/pulseaudio.service.d/zz-nac-audio-null.conf"
        cp "$audio_source/nac-full-os.conf" "$audio_units/nac-full-os.target.d/zz-nac-audio-null.conf"
        audio_cpio="$tmp/audio-null.cpio.gz"
        if [ "$prepare_only" = 1 ]; then
            (cd "$tmp/audio-null" && find nac-full -print | sort | cpio -o -H newc > "$tmp/audio-null.cpio")
            gzip -c "$tmp/audio-null.cpio" > "$audio_cpio"
        else
            python3 tools/final_staging.py "$tmp/audio-null" "$audio_cpio"
        fi
        if [ "$prepare_only" = 1 ]; then
            cpio -it < "$tmp/audio-null.cpio" | sed 's/^/NAC_STOCK_AUDIO_NULL_MEMBER /'
        fi
    fi
    vuc_audio_cpio=""
    if [ "$vuc_audio_offline" = 1 ]; then
        vuc_audio_cpio="$tmp/vuc-audio.cpio.gz"
        if NAC_ASSETS="$assets" python3 tools/build_vuc_audio_overlay.py \
                --out "$vuc_audio_cpio" --work "$tmp/vuc-audio" \
                --assets "$assets" --zig "$zig"; then
            :
        else
        vuc_audio_cpio=""
        vuc_audio_dir="$tmp/vuc-audio/nac-full"
        adapter_dropin="$vuc_audio_dir/run/systemd/system/ovip-core-audio-system-adapter.service.d"
        mkdir -p "$vuc_audio_dir/helpers" "$vuc_audio_dir/scripts" "$adapter_dropin"
        "$zig" cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 \
            -Os -fno-stack-protector -fno-builtin -fPIC -c \
            -o "$tmp/vuc-audio-offline.o" \
            emulator-rt/guest-src/nac_vuc_audio_offline.c
        "$zig" ld.lld -m armelf_linux_eabi -shared --hash-style=both \
            --allow-shlib-undefined \
            -o "$vuc_audio_dir/helpers/libNacVucAudioOffline.so" \
            "$tmp/vuc-audio-offline.o" \
            "$assets/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/libc.so.6" \
            "$assets/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/libdl.so.2"
        python3 tools/make_rct_fixture.py --preset audio-adapter \
            --out "$vuc_audio_dir/helpers/audio-adapter.itz"
        cp emulator-rt/guest/stock-overlay/vuc-audio/stage-audio-rct.sh "$vuc_audio_dir/scripts/"
        cp emulator-rt/guest/stock-overlay/vuc-audio/nac-audio-rct.service "$adapter_dropin/../"
        # Wants=, not Requires=: the offline shim keeps the stock
        # AudioSystemAdapter answering AudioConfig calls. If the disposable
        # persistence table cannot be staged (no /Data/mnt-wt mount, e.g. a
        # host without the guest ntw.ko), a hard dependency failed the whole
        # adapter instead of only leaving its fixture table absent.
        cat > "$adapter_dropin/zz-nac-vuc-audio-offline.conf" <<'EOF'
[Unit]
Wants=nac-audio-rct.service
After=nac-audio-rct.service
# nac-audio-rct.service is a *condition*-skipped unit when no persist medium is
# attached, so its Requires= no longer blocks this adapter. The adapter's only
# persistence input is the resource table that staging unit writes (the RCT
# rows FILE_OVIP_LUC_AUDIO_SRC / ERG_OVIP_ENT_AM_AUDIO_SOURCE), so it is not
# applicable without one either: carry the same condition instead of starting
# the shipped adapter half-configured. With a staged medium both units start.
ConditionPathIsMountPoint=/Data/mnt-wt
[Service]
StandardError=journal+console
Environment=LD_PRELOAD=/tmp/nac/libNacVucAudioOffline.so
EOF
        (cd "$tmp/vuc-audio" && find nac-full -print | sort | cpio -o -H newc > "$tmp/vuc-audio.cpio")
        vuc_audio_cpio="$tmp/vuc-audio.cpio.gz"
        gzip -c "$tmp/vuc-audio.cpio" > "$vuc_audio_cpio"
        echo "NAC_STOCK_VUC_AUDIO_OFFLINE overlay=$vuc_audio_cpio"
        fi
    fi
    hmi_lang_cpio=""
    if [ "$stock_ui" = 1 ]; then
    # Cached stock images can lack the UI-data payload. Pack the shipped English
    # catalogue under nac-full/scripts/ so stage.sh copies it to /run/nac-full;
    # nac-prepare installs it and the stock default.qm link under /media. The
    # link is needed to resolve the fallback when the vehicle language list is
    # empty; staging en-EN.qm alone still produced an empty initialization list
    # in the 2026-12-21 slot-1 run. No shipped bytes are modified.
    lang_tar=$assets/emulator-rt/guest/assets/ui-app-data-resource.tar.gz
    lang_qm="$tmp/lang/nac-full/scripts/lang/en-EN.qm"
    if [ -s "$lang_tar" ]; then
        mkdir -p "${lang_qm%/*}"
        if python3 tools/overlay_cache.py tar-member \
                --name hmi-lang-qm --archive "$lang_tar" \
                --member ./media/datastore/ui/HMILanguages/en-EN.qm \
                --out "$lang_qm" && [ -s "$lang_qm" ]; then
            hmi_lang_cpio="$tmp/lang.cpio.gz"
            if [ "$prepare_only" = 1 ]; then
                (cd "$tmp/lang" && find nac-full -print | sort | cpio -o -H newc > "$tmp/lang.cpio")
                gzip -c "$tmp/lang.cpio" > "$hmi_lang_cpio"
            else
                python3 tools/final_staging.py "$tmp/lang" "$hmi_lang_cpio"
            fi
            echo "NAC_STOCK_HMI_LANG source=${lang_tar##*/} file=en-EN.qm bytes=$(wc -c < "$lang_qm" | tr -d ' ')"
            if [ "$prepare_only" = 1 ]; then
                cpio -it < "$tmp/lang.cpio" | sed 's/^/NAC_STOCK_HMI_LANG_MEMBER /'
            fi
        else
            rm -f "$lang_qm"
            echo "NAC_STOCK_HMI_LANG state=absent reason=en-EN.qm-not-extracted" >&2
        fi
    else
        echo "NAC_STOCK_HMI_LANG state=absent reason=no-${lang_tar##*/}" >&2
    fi
    fi
    vcar_cpio=""
    if [ "$vcar" = 1 ]; then
        vcar_cpio="$tmp/vcar.cpio.gz"
        if [ -f tools/vcar_block.py ]; then
            python3 tools/vcar_block.py \
                --tmp "$tmp" --assets "$assets" --zig "$zig" \
                --prepare-only "$prepare_only"
        else
        NAC_ASSETS="$assets" python3 tools/host_build_cache.py \
            --name statusline-shm \
            --out "$tmp/libNacStatuslineShm.so" \
            --out-env NAC_STATUSLINE_OUT --out-env NAC_STATUSLINE_OBJ \
            --key-file emulator-rt/guest-src/build_statusline_shm.sh \
            --key-file emulator-rt/guest-src/nac_statusline_shm.c \
            --key-file-optional "$assets/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/libc.so.6" \
            --tool "$zig" \
            -- sh emulator-rt/guest-src/build_statusline_shm.sh
        # Fresh mock vehicle, built here (and content-hash cached) so the guest
        # always runs the 45 s DateTime pacing from this checkout's source.
        NAC_ASSETS="$assets" python3 tools/host_build_cache.py \
            --name mock-vehicle \
            --out "$tmp/libNacMockVehicle.so" \
            --out-env NAC_MOCK_VEHICLE_OUT --out-env NAC_MOCK_VEHICLE_OBJ \
            --key-file emulator-rt/guest-src/build_mock_vehicle.sh \
            --key-file emulator-rt/guest-src/nac_mock_vehicle.c \
            --key-file emulator-rt/guest-src/nac_climate_state.h \
            --key-file emulator-rt/guest-src/nac_drive_state.h \
            --key-file-optional "$assets/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/libc.so.6" \
            --key-file-optional "$assets/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/libdbus-1.so.3" \
            --tool "$zig" \
            -- sh emulator-rt/guest-src/build_mock_vehicle.sh
        python3 tools/native_virtual_car_probe.py --overlay-out "$vcar_cpio" \
            "$tmp/libNacStatuslineShm.so" "$tmp/libNacMockVehicle.so"
        echo "NAC_STOCK_VCAR overlay=$vcar_cpio mock_vehicle=$tmp/libNacMockVehicle.so"
        if [ "$prepare_only" = 1 ]; then
            # Proves the real archive carries the freshly built helpers.
            gzip -dc "$vcar_cpio" | cpio -it 2>/dev/null \
                | grep -E 'libNac(MockVehicle|StatuslineShm|PclSeed)\.so' \
                | sed 's/^/NAC_STOCK_VCAR_HELPER /'
        fi
        fi
    fi
    radio_mock_cpio=""
    if [ "$radio_mock" = 1 ]; then
        rm_dir="$tmp/radio-mock/nac-full"
        mkdir -p "$rm_dir/helpers" \
                 "$rm_dir/run/systemd/system/nac-mock-radio.service.d" \
                 "$rm_dir/run/systemd/system/ovip-sys-radio-app.service.d"
        : > "$rm_dir/with-radio-mock"
        cat > "$rm_dir/run/systemd/system/ovip-sys-radio-app.service.d/zz-nac-stock-radio-tcg.conf" <<'EOF'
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
        cat > "$rm_dir/run/systemd/system/ovip-sys-radio-app.service.d/zz-mesa-wayland.conf" <<'EOF'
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
        # systemd 204 journalctl -u only sees unit stdout when it is connected
        # to the journal. Default mock units use tty, so report.sh previously
        # printed line=- even after the helper became ready. Pack this drop-in
        # only on the opt-in radio-mock overlay so default boots stay identical.
        cat > "$rm_dir/run/systemd/system/nac-mock-radio.service.d/zz-radio-mock-journal.conf" <<'EOF'
[Service]
StandardOutput=journal+console
StandardError=journal+console
EOF
        if [ "$radio_crash_trace" = 1 ]; then
            cat > "$rm_dir/run/systemd/system/ovip-sys-radio-app.service.d/zzz-nac-radio-crash-trace.conf" <<'EOF'
[Service]
Environment=NAC_RADIO_CRASH_TRACE=1
Environment=LD_PRELOAD=/tmp/nac/libNacRadioCrashTrace.so:/tmp/nac/libNacWaylandEgl.so
EOF
            if ! NAC_ASSETS="$assets" NAC_ZIG="$zig" python3 tools/host_build_cache.py \
                    --name radio-crash-trace --out "$rm_dir/helpers/libNacRadioCrashTrace.so" \
                    --key-file emulator-rt/guest-src/build_nac_radio_crash_trace.sh \
                    --key-file emulator-rt/guest-src/nac_radio_crash_trace.c \
                    --tool "$zig" \
                    -- sh emulator-rt/guest-src/build_nac_radio_crash_trace.sh {out} >&2; then
                echo "run-native-qemu.sh: NAC_RADIO_CRASH_TRACE=1 failed to build libNacRadioCrashTrace.so" >&2
                exit 1
            fi
        fi
        if NAC_ASSETS="$assets" NAC_ZIG="$zig" python3 tools/host_build_cache.py \
                --name radio-mock --out "$rm_dir/helpers/libNacRadioMock.so" \
                --key-file emulator-rt/guest-src/build_nac_radio_mock.sh \
                --key-file emulator-rt/guest-src/nac_radio_mock.c \
                --tool "$zig" \
                -- sh emulator-rt/guest-src/build_nac_radio_mock.sh {out} >&2; then
            (cd "$tmp/radio-mock" && find nac-full -print | sort | cpio -o -H newc > "$tmp/radio-mock.cpio")
            radio_mock_cpio="$tmp/radio-mock.cpio.gz"
            gzip -c "$tmp/radio-mock.cpio" > "$radio_mock_cpio"
            echo "NAC_STOCK_RADIO_MOCK_OVERLAY cpio=$radio_mock_cpio"
        else
            echo "run-native-qemu.sh: NAC_STOCK_RADIO_MOCK=1 failed to build libNacRadioMock.so" >&2
            exit 1
        fi
    fi
    splash_cpio=""
    if [ "$boot_splash" = 1 ]; then
        # Interactive-lane only (boot_splash=1): boot progress splash on
        # /dev/fb0. A fourth RAM cpio carrying only NEW files: the static ARM
        # helper, its unit, and two wants links (sysinit.target = earliest start,
        # nac-full-os.target = the boot unit). Nothing shipped is replaced and no
        # rootfs byte is written; the helper follows winston's blank startup page
        # and exits cleanly the instant the first real non-black HMI frame lands
        # on /dev/fb0. Built through the content-addressed host cache like every
        # other per-boot guest build (NAC_BUILD_CACHE=0 forces a rebuild).
        mkdir -p "$tmp/splash/nac-full/scripts" \
                 "$tmp/splash/nac-full/run/systemd/system/sysinit.target.wants" \
                 "$tmp/splash/nac-full/run/systemd/system/nac-full-os.target.wants"
        if python3 tools/host_build_cache.py --name boot-splash \
                --out "$tmp/splash/nac-full/scripts/nac-boot-splash" \
                --out-env NAC_BOOT_SPLASH_OUT \
                --key-file emulator-rt/guest-src/build_nac_boot_splash.sh \
                --key-file emulator-rt/guest-src/nac_boot_splash.c \
                --key-file emulator-rt/guest-src/nac_menu_font.h \
                --tool "$zig" \
                -- sh emulator-rt/guest-src/build_nac_boot_splash.sh; then
            chmod 0755 "$tmp/splash/nac-full/scripts/nac-boot-splash"
            cp emulator-rt/guest/stock-overlay/boot-splash/nac-boot-splash.service \
               "$tmp/splash/nac-full/run/systemd/system/nac-boot-splash.service"
            ln -sf ../nac-boot-splash.service \
               "$tmp/splash/nac-full/run/systemd/system/sysinit.target.wants/nac-boot-splash.service"
            ln -sf ../nac-boot-splash.service \
               "$tmp/splash/nac-full/run/systemd/system/nac-full-os.target.wants/nac-boot-splash.service"
            (cd "$tmp/splash" && printf '%s\n' \
                 nac-full \
                 nac-full/scripts \
                 nac-full/scripts/nac-boot-splash \
                 nac-full/run \
                 nac-full/run/systemd \
                 nac-full/run/systemd/system \
                 nac-full/run/systemd/system/nac-boot-splash.service \
                 nac-full/run/systemd/system/sysinit.target.wants \
                 nac-full/run/systemd/system/sysinit.target.wants/nac-boot-splash.service \
                 nac-full/run/systemd/system/nac-full-os.target.wants \
                 nac-full/run/systemd/system/nac-full-os.target.wants/nac-boot-splash.service \
                 | cpio -o -H newc > "$tmp/splash.cpio")
            gzip -c "$tmp/splash.cpio" > "$tmp/splash.cpio.gz"
            splash_cpio="$tmp/splash.cpio.gz"
            echo "NAC_BOOT_SPLASH overlay=$splash_cpio helper=$tmp/splash/nac-full/scripts/nac-boot-splash members=7 source=$boot_splash_source"
        else
            # Fail-open: the splash is operator feedback, never a boot gate.
            boot_splash=0
            echo 'NAC_BOOT_SPLASH state=skipped reason=build-failed' >&2
        fi
    fi
    native_audio_cpio=""
    jukebox_cpio=""
    jukebox_count_bin=""
    usb_mp3_img=""
    if [ -n "$usb_mp3" ]; then
        [ -e "$usb_mp3" ] || { echo "run-native-qemu.sh: --usb-mp3 path not found: $usb_mp3" >&2; exit 2; }
        usb_mp3_img="$tmp/usb-mp3-fat32.img"
        python3 tools/native_audio_mp3_probe.py --build-fat32 "$usb_mp3" --image-out "$usb_mp3_img" >/dev/null
        echo "NAC_NATIVE_USB_MP3 source=$usb_mp3 image=$usb_mp3_img"
    fi
    # Guest row-count helper for the shipped MMS jukebox DB (rootfs has no
    # sqlite3 CLI). Needed by both the --usb-mp3 native-audio lane and the
    # default stock UI boot's jukebox observer.
    if [ -n "$usb_mp3" ] || [ "$audio_live" = 1 ] || [ -n "${NAC_AUDIO_SOCK:-}" ] || [ "$stock_ui" = 1 ]; then
        jukebox_count_bin="$tmp/nac-jukebox-count"
        if [ -x "$jukebox_count_bin" ]; then
            chmod 0755 "$jukebox_count_bin"
            echo "NAC_JUKEBOX_COUNT path=$jukebox_count_bin source=built"
        elif NAC_ASSETS="$assets" python3 tools/host_build_cache.py \
                --name jukebox-count --out "$jukebox_count_bin" \
                --key-file emulator-rt/guest-src/build_jukebox_count.sh \
                --key-file emulator-rt/guest-src/nac_jukebox_count.c \
                --tool "$zig" \
                -- sh emulator-rt/guest-src/build_jukebox_count.sh {out} >&2; then
            chmod 0755 "$jukebox_count_bin"
            echo "NAC_JUKEBOX_COUNT path=$jukebox_count_bin source=built"
        else
            jukebox_count_bin=""
            echo "NAC_JUKEBOX_COUNT path=$tmp/nac-jukebox-count source=missing reason=build-failed" >&2
        fi
    fi
    if [ -n "$usb_mp3" ] || [ "$audio_live" = 1 ] || [ -n "${NAC_AUDIO_SOCK:-}" ]; then
        na_dir="$tmp/native-audio/nac-full"
        na_units="$na_dir/run/systemd/system"
        na_src=emulator-rt/guest/stock-overlay/native-audio
        mkdir -p "$na_dir/scripts" "$na_units/pulseaudio.service.d" \
                 "$na_units/nac-full-os.target.d"
        cp "$na_src/nac-native-audio.sh" "$na_dir/scripts/nac-native-audio.sh"
        chmod 0755 "$na_dir/scripts/nac-native-audio.sh"
        # The stock rootfs carries no MP3 decoder (its GStreamer 0.10 ships only
        # coreelements/coreindexers and there is no gst-launch), so stage the
        # repo's reproducible ARM build of nac-mp3-decode. NAC_MP3_DECODER still
        # overrides it with an explicit binary.
        mp3_decoder=${NAC_MP3_DECODER:-}
        mp3_decoder_source=external
        if [ -z "$mp3_decoder" ]; then
            mp3_decoder="$tmp/nac-mp3-decode"
            mp3_decoder_source=built
            if ! NAC_ASSETS="$assets" python3 tools/host_build_cache.py \
                     --name mp3-decode --out "$mp3_decoder" \
                     --key-file emulator-rt/guest-src/build_mp3_decode.sh \
                     --key-file emulator-rt/guest-src/nac_mp3_decode.c \
                     --key-file emulator-rt/guest-src/third_party/minimp3/minimp3.h \
                     --tool "$zig" \
                     -- sh emulator-rt/guest-src/build_mp3_decode.sh {out} >&2; then
                mp3_decoder=
                if [ -n "$usb_mp3" ]; then
                    echo "run-native-qemu.sh: --usb-mp3 needs the guest MP3 decoder and its cross-build failed (set NAC_MP3_DECODER or fix the Zig toolchain)" >&2
                    exit 1
                fi
                echo "NAC_NATIVE_MP3_DECODER none reason=build-failed" >&2
            fi
        elif [ ! -x "$mp3_decoder" ]; then
            echo "run-native-qemu.sh: NAC_MP3_DECODER is not executable: $mp3_decoder" >&2
            exit 2
        fi
        if [ -n "$mp3_decoder" ]; then
            cp "$mp3_decoder" "$na_dir/scripts/nac-mp3-decode"
            chmod 0755 "$na_dir/scripts/nac-mp3-decode"
            echo "NAC_NATIVE_MP3_DECODER path=$mp3_decoder source=$mp3_decoder_source"
        fi
        # Only the live/serial audio lanes need the native PulseAudio sink
        # generator. A --usb-mp3-only stock boot keeps the proven stock null
        # sink (audio-null overlay), so mms playback has a working sink instead
        # of an ALSA sink bound to the unusable ESAI card.
        if [ "$audio_live" = 1 ] || [ -n "${NAC_AUDIO_SOCK:-}" ]; then
            cp "$na_src/pulseaudio.conf" "$na_units/pulseaudio.service.d/zz-nac-native.conf"
        fi
        cp "$na_src/nac-full-os.conf" "$na_units/nac-full-os.target.d/zz-nac-native.conf"
        cp "$na_src/nac-native-audio.service" "$na_units/nac-native-audio.service"
        cp "$na_src/nac-native-jukebox.service" "$na_units/nac-native-jukebox.service"
        cp "$na_src/nac-jukebox-observe.sh" "$na_dir/scripts/nac-jukebox-observe.sh"
        chmod 0755 "$na_dir/scripts/nac-jukebox-observe.sh"
        if [ -n "$jukebox_count_bin" ]; then
            cp "$jukebox_count_bin" "$na_dir/scripts/nac-jukebox-count"
            chmod 0755 "$na_dir/scripts/nac-jukebox-count"
        fi
        mkdir -p "$na_units/mms.service.d"
        cp "$na_src/mms.conf" "$na_units/mms.service.d/zz-nac-jukebox.conf"
        cp "$na_src/nac-jukebox-observe.service" "$na_units/nac-jukebox-observe.service"
        if [ -n "$usb_mp3" ]; then
            cp "$na_src/nac-usb-media.sh" "$na_dir/scripts/nac-usb-media.sh"
            chmod 0755 "$na_dir/scripts/nac-usb-media.sh"
            cp "$na_src/nac-usb-media.service" "$na_units/nac-usb-media.service"
            mkdir -p "$na_units/mms-device-monitor.service.d"
            cp "$na_src/nac-usb-media-os.conf" "$na_units/nac-full-os.target.d/zz-nac-usb-media.conf"
            cp "$na_src/mms-device-monitor.conf" "$na_units/mms-device-monitor.service.d/zz-nac-usb-media.conf"
            if NAC_ASSETS="$assets" python3 tools/native_usb_media_trace.py --build-observe "$tmp/nac-usb-media-observe"; then
                cp "$tmp/nac-usb-media-observe" "$na_dir/scripts/nac-usb-media-observe"
                chmod 0755 "$na_dir/scripts/nac-usb-media-observe"
            fi
        fi
        (cd "$tmp/native-audio" && find nac-full -print | sort | cpio -o -H newc > "$tmp/native-audio.cpio")
        native_audio_cpio="$tmp/native-audio.cpio.gz"
        gzip -c "$tmp/native-audio.cpio" > "$native_audio_cpio"
        echo "NAC_NATIVE_AUDIO_OVERLAY cpio=$native_audio_cpio audio_live=$audio_live"
    elif [ "$stock_ui" = 1 ]; then
        # Default stock UI boot (no --usb-mp3 / --audio-live): still start the
        # shipped mms + jukebox indexer service path and the read-only
        # observer, so seeded /media/datastore_rw/jukebox tracks index by
        # default while no-track boots stay inert (the unit exits after
        # NAC_NATIVE_JUKEBOX_NO_MP3 and the observer's marker is never armed).
        jb_dir="$tmp/jukebox/nac-full"
        jb_units="$jb_dir/run/systemd/system"
        jb_src=emulator-rt/guest/stock-overlay/native-audio
        mkdir -p "$jb_dir/scripts" "$jb_units/nac-full-os.target.d" \
                 "$jb_units/mms.service.d"
        cp "$jb_src/nac-native-audio.sh" "$jb_dir/scripts/nac-native-audio.sh"
        cp "$jb_src/nac-jukebox-observe.sh" "$jb_dir/scripts/nac-jukebox-observe.sh"
        chmod 0755 "$jb_dir/scripts/nac-native-audio.sh" "$jb_dir/scripts/nac-jukebox-observe.sh"
        if [ -n "$jukebox_count_bin" ]; then
            cp "$jukebox_count_bin" "$jb_dir/scripts/nac-jukebox-count"
            chmod 0755 "$jb_dir/scripts/nac-jukebox-count"
        fi
        cp "$jb_src/nac-jukebox-os.conf" "$jb_units/nac-full-os.target.d/zz-nac-jukebox.conf"
        cp "$jb_src/mms.conf" "$jb_units/mms.service.d/zz-nac-jukebox.conf"
        cp "$jb_src/nac-native-jukebox.service" "$jb_units/nac-native-jukebox.service"
        cp "$jb_src/nac-jukebox-observe.service" "$jb_units/nac-jukebox-observe.service"
        (cd "$tmp/jukebox" && find nac-full -print | sort | cpio -o -H newc > "$tmp/jukebox.cpio")
        jukebox_cpio="$tmp/jukebox.cpio.gz"
        gzip -c "$tmp/jukebox.cpio" > "$jukebox_cpio"
        echo "NAC_NATIVE_JUKEBOX_OVERLAY cpio=$jukebox_cpio"
    fi
    # Lane 3 VUC/persist hook: sourced only when NAC_STOCK_VUC_PERSIST=1, after
    # every other cpio exists so it can inspect "$tmp"/"$base" if it wants to.
    vuc_cpio=""
    vuc_qemu_args=""
    if [ "$vuc_persist" = 1 ]; then
        # Sourced in this shell, so its outputs reach the argv/initrd below.
        # errexit is off for the sourcing step on purpose: a staged-medium
        # failure must return a status this block can classify (degrade or
        # fail closed) instead of aborting the launcher mid-assembly.
        set +e
        # shellcheck disable=SC1090
        . "$vuc_hook"
        vuc_rc=$?
        set -e
        if [ "$vuc_rc" = 0 ]; then
            echo "NAC_STOCK_VUC_PERSIST hook=$vuc_hook cpio=${vuc_cpio:-none} args=${vuc_qemu_args:-none}"
        else
            # Only the automatic default degrades: an explicitly selected lane
            # (NAC_STOCK_VUC_PERSIST=1) must fail loudly instead of booting
            # without the device it was asked for.
            vuc_cpio=""
            vuc_qemu_args=""
            if [ "$vuc_persist_auto" = 1 ]; then
                # The auto default degraded to no persist medium; keep the
                # resolved lane value in sync so snapshot prepare/validate
                # never looks for a mnt-wt.img the hook did not stage.
                vuc_persist=0
                export NAC_STOCK_VUC_PERSIST=0
                echo "NAC_STOCK_VUC_PERSIST auto=1 state=skipped rc=$vuc_rc reason=stage-failed" >&2
                echo '  /Data/mnt-wt stays on the disposable tmpfs; stage the guest ntw.ko (NAC_ASSETS) and install e2fsprogs (mkfs.ext4).' >&2
                echo '  macOS: brew install e2fsprogs  (keg-only; the launcher searches /opt/homebrew/opt/e2fsprogs/sbin and /usr/local/opt/e2fsprogs/sbin)' >&2
                echo '  Linux: apt install e2fsprogs   (mkfs.ext4 lives in /usr/sbin)' >&2
                echo '  or set NAC_STOCK_VUC_PERSIST=0 to silence' >&2
            else
                exit 2
            fi
        fi
    fi
    nav_holder_cpio=""
    nav_holder_so=""
    nav_holder_rootfs="$assets/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
    if [ "$nav_start" = 1 ] && [ "$nav_holder_bind" = 1 ] && \
       [ -x "$zig" ] && [ -s "$nav_holder_rootfs/lib/libc.so.6" ] && \
       [ -s "$nav_holder_rootfs/lib/libpthread.so.0" ]; then
        NAC_ASSETS="$assets" python3 tools/host_build_cache.py \
            --name nav-holder-bind \
            --out "$tmp/libNacNavHolderBind.so" \
            --out-env NAC_NAV_HOLDER_OUT --out-env NAC_NAV_HOLDER_OBJ \
            --key-file emulator-rt/guest-src/build_nav_holder_bind.sh \
            --key-file emulator-rt/guest-src/nac_nav_holder_bind.c \
            --key-file "$nav_holder_rootfs/lib/libc.so.6" \
            --key-file "$nav_holder_rootfs/lib/libpthread.so.0" \
            --tool "$zig" \
            -- sh emulator-rt/guest-src/build_nav_holder_bind.sh
        nav_holder_so="$tmp/libNacNavHolderBind.so"
    fi
    nav_map_cpio=""
    if [ "$nav_map_flag" = 1 ]; then
        nm_dir="$tmp/nav-map/nac-full"
        nm_units="$nm_dir/run/systemd/system"
        nm_src=emulator-rt/guest/stock-overlay/nav-map
        mkdir -p "$nm_dir/scripts" "$nm_units/nac-full-os.target.wants"
        cp "$nm_src/nac-nav-map.sh" "$nm_dir/scripts/nac-nav-map.sh"
        chmod 0755 "$nm_dir/scripts/nac-nav-map.sh"
        cp "$nm_src/nac-nav-map.service" "$nm_units/nac-nav-map.service"
        ln -sf ../nac-nav-map.service \
            "$nm_units/nac-full-os.target.wants/nac-nav-map.service"
        if [ "$nav_start" = 1 ]; then
            : > "$nm_dir/with-nav-start"
        fi
        if [ -n "$nav_holder_so" ]; then
            mkdir -p "$nm_dir/helpers"
            cp "$nav_holder_so" "$nm_dir/helpers/libNacNavHolderBind.so"
            chmod 0755 "$nm_dir/helpers/libNacNavHolderBind.so"
        fi
        if [ "$nav_map_label" != NAC_OWNER_NAV ] || [ -n "$nav_map_manifest" ]; then
            mkdir -p "$nm_units/nac-nav-map.service.d"
            {
                echo '[Service]'
                echo "Environment=NAC_NAV_MAP_LABEL=$nav_map_label"
                if [ -n "$nav_map_manifest" ]; then
                    echo "Environment=NAC_NAV_MAP_MANIFEST=$nav_map_manifest"
                fi
            } > "$nm_units/nac-nav-map.service.d/zz-nac-env.conf"
        fi
        (cd "$tmp/nav-map" && find nac-full -print | sort | cpio -o -H newc > "$tmp/nav-map.cpio")
        nav_map_cpio="$tmp/nav-map.cpio.gz"
        gzip -c "$tmp/nav-map.cpio" > "$nav_map_cpio"
        echo "NAC_NAV_MAP_OVERLAY cpio=$nav_map_cpio label=$nav_map_label" >&2
        if [ "$prepare_only" = 1 ]; then
            cpio -it < "$tmp/nav-map.cpio" | sed 's/^/NAC_NAV_MAP_MEMBER /'
        fi
    elif [ -n "$nav_holder_so" ]; then
        nh_dir="$tmp/nav-holder/nac-full"
        mkdir -p "$nh_dir/helpers"
        cp "$nav_holder_so" "$nh_dir/helpers/libNacNavHolderBind.so"
        chmod 0755 "$nh_dir/helpers/libNacNavHolderBind.so"
        (cd "$tmp/nav-holder" && find nac-full -print | sort | cpio -o -H newc > "$tmp/nav-holder.cpio")
        nav_holder_cpio="$tmp/nav-holder.cpio.gz"
        gzip -c "$tmp/nav-holder.cpio" > "$nav_holder_cpio"
        echo "NAC_NAV_HOLDER_OVERLAY cpio=$nav_holder_cpio" >&2
    fi
    connectivity_cpio=""
    if [ "$connectivity_mocks" = 1 ]; then
        connectivity_cpio="$tmp/connectivity.cpio.gz"
        NAC_ASSETS="$assets" python3 tools/native_connectivity_mocks.py \
            --overlay-out "$connectivity_cpio" \
            --assets "$assets" --zig "$zig" \
            --base-initrd "$base" \
            ${mesa_cpio:+--base-initrd "$mesa_cpio"} \
            ${gal_cpio:+--base-initrd "$gal_cpio"} \
            ${vuc_cpio:+--base-initrd "$vuc_cpio"}
        if [ "$prepare_only" = 1 ]; then
            gzip -dc "$connectivity_cpio" | cpio -it 2>/dev/null \
                | grep -E 'libNac(Phone|Wifi)Mock\.so|nac-mock-(phone|wifi)\.service' \
                | sed 's/^/NAC_STOCK_CONNECTIVITY_MEMBER /'
        fi
    fi
    cat "$base" ${native_cpio:+"$native_cpio"} ${mesa_cpio:+"$mesa_cpio"} ${gal_cpio:+"$gal_cpio"} \
        ${input_cpio:+"$input_cpio"} ${aec_cpio:+"$aec_cpio"} \
        ${audio_cpio:+"$audio_cpio"} ${vuc_audio_cpio:+"$vuc_audio_cpio"} \
        ${hmi_lang_cpio:+"$hmi_lang_cpio"} ${vcar_cpio:+"$vcar_cpio"} \
        ${splash_cpio:+"$splash_cpio"} > "$tmp/overlay.img"
    if [ -n "$native_audio_cpio" ]; then
        cat "$native_audio_cpio" >> "$tmp/overlay.img"
    fi
    if [ -n "$jukebox_cpio" ]; then
        cat "$jukebox_cpio" >> "$tmp/overlay.img"
    fi
    if [ -n "$radio_mock_cpio" ]; then
        cat "$radio_mock_cpio" >> "$tmp/overlay.img"
    fi
    # Keep the pre-VUC overlay available for prepare-only inspection.
    # Live boots can append in place, avoiding repeated copies of the base.
    if [ "$prepare_only" = 1 ] && [ -n "$vuc_cpio" ]; then
        cat "$tmp/overlay.img" "$vuc_cpio" > "$tmp/boot.img"
    else
        mv "$tmp/overlay.img" "$tmp/boot.img"
        if [ -n "$vuc_cpio" ]; then
            cat "$vuc_cpio" >> "$tmp/boot.img"
        fi
    fi
    # Connectivity's mask.list must win over the VUC and navigation layers.
    for layer in "$nav_map_cpio" "$nav_holder_cpio"; do
        if [ -n "$layer" ]; then
            cat "$layer" >> "$tmp/boot.img"
        fi
    done
    if [ -n "$connectivity_cpio" ]; then
        if [ "$prepare_only" = 1 ]; then
            cat "$tmp/boot.img" "$connectivity_cpio" > "$tmp/boot-conn.img"
            mv "$tmp/boot-conn.img" "$tmp/boot.img"
        else
            cat "$connectivity_cpio" >> "$tmp/boot.img"
        fi
    fi
    if [ -n "${NAC_GUEST_HOOK_DIR:-}" ]; then
        guest_hook_cpio="$tmp/guest-hooks.cpio.gz"
        if [ "$prepare_only" = 1 ]; then
            python3 tools/native_guest_hooks.py --overlay-out "$guest_hook_cpio" --hook-dir "$NAC_GUEST_HOOK_DIR" --prepare-only
        else
            python3 tools/native_guest_hooks.py --overlay-out "$guest_hook_cpio" --hook-dir "$NAC_GUEST_HOOK_DIR"
        fi
        cat "$guest_hook_cpio" >> "$tmp/boot.img"
    fi
    # Refresh the entry point and its helpers even with a cached stock initrd.
    compat_root="$tmp/compat/nac-full"
    compat_src=emulator-rt/guest/stock-overlay
    if [ -f tools/stage_compat_overlay.py ]; then
        python3 tools/stage_compat_overlay.py \
            --out "$tmp/compat.cpio.gz" \
            --boot-initrd "$tmp/boot.img" \
            --assets "$assets" \
            --zig "${zig:-}" \
            --prepare-only "${prepare_only:-0}"
    else
    mkdir -p "$compat_root/scripts"
    cp "$compat_src/stage.sh" "$compat_root/"
    for helper in compat-stage gyro-fifo sensordatatx-ready sensordatatx-wait; do
        cp "$compat_src/scripts/$helper.sh" "$compat_root/scripts/"
    done

    stage_compat_lib() {
        enabled=$1 feature=$2 lib=$3
        case "$enabled" in
            0) return 0 ;;
            auto|1) ;;
            *) echo "NAC_COMPAT feature=$feature enabled=0 reason=invalid-flag" >&2; return 0 ;;
        esac
        # Older IIO/FB2 builders emitted lowercase stems on case-sensitive hosts.
        for dir in emulator-rt/guest "$assets/emulator-rt/guest"; do
            for name in "$lib" "${4:-$lib}"; do
                lib_path="$dir/$name"
                if [ -f "$lib_path" ] && [ -s "$lib_path" ]; then break 2; fi
            done
        done
        # Packaged apps omit ARM shared objects. Build missing defaults
        # into the host cache without writing inside a signed application.
        if [ ! -s "$lib_path" ] && [ -x "${zig:-}" ] && [ "${prepare_only:-0}" != 1 ]; then
            case "$feature" in
                vlow) stem=vlow_stub ;;
                gyro) stem=gyro_sleep ;;
                erg) stem=erg_defaults ;;
                *) stem= ;;
            esac
            if [ -n "$stem" ]; then
                builder="emulator-rt/guest-src/build_$stem.sh"
                rootfs_lib="$assets/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib"
                if NAC_ASSETS="$assets" python3 tools/host_build_cache.py \
                    --name "compat-$feature" --out "$tmp/$lib" --out-env NAC_COMPAT_OUT \
                    --key-file "$builder" --key-file "emulator-rt/guest-src/nac_$stem.c" \
                    --key-file-optional "$rootfs_lib/libc.so.6" --key-file-optional "$rootfs_lib/libdl.so.2" \
                    --tool "$zig" -- sh "$builder"; then
                    lib_path="$tmp/$lib"
                fi
            fi
        fi
        if [ ! -f "$lib_path" ] || [ ! -s "$lib_path" ]; then
            echo "NAC_COMPAT feature=$feature enabled=0 reason=library-missing library=$lib" >&2
            return 0
        fi
        if [ "$feature" = luc ]; then
            case ${NAC_LUC_UNIT:-} in
                ''|*[!A-Za-z0-9_.@-]*) echo 'NAC_COMPAT feature=luc enabled=0 reason=invalid-unit' >&2; return 0 ;;
            esac
        fi
        mkdir -p "$compat_root/helpers" "$compat_root/compat"
        cp "$lib_path" "$compat_root/helpers/$lib"
        if [ "$feature" = luc ]; then
            printf '%s\n' "$NAC_LUC_UNIT" > "$compat_root/compat/luc"
        else
            : > "$compat_root/compat/$feature"
        fi
        echo "NAC_COMPAT feature=$feature staged=1 mode=$enabled" >&2
    }
    stage_compat_lib "${NAC_VLOW_STUB:-auto}" vlow libNacVLowStub.so
    stage_compat_lib "${NAC_GYRO_SLEEP:-auto}" gyro libNacGyroSleep.so
    stage_compat_lib "${NAC_ERG_DEFAULTS:-auto}" erg libNacErgDefaults.so
    stage_compat_lib "${NAC_LUC_COMPAT:-0}" luc libNacLucCompat.so
    stage_compat_lib "${NAC_IIO_SHIM:-0}" iio libNacIioShim.so libNaciioShim.so
    stage_compat_lib "${NAC_FB2_SHIM:-0}" fb2 libNacFb2Shim.so libNacfb2Shim.so
    (cd "$tmp/compat" && find nac-full -print | sort | cpio -o -H newc > "$tmp/compat.cpio")
    gzip -c "$tmp/compat.cpio" >> "$tmp/boot.img"
    fi
    if [ "$light" = 1 ]; then
        light_root="$tmp/light/nac-full/run/systemd/system"
        for unit in ovip-sys-swl-app-installer ovip-sys-mirrorlink; do
            mkdir -p "$light_root/$unit.service.d"
            printf '[Unit]\nConditionPathExists=/qemu/never\n' > "$light_root/$unit.service.d/zz-nac-light.conf"
        done
        if [ "$light_no_nav" = 1 ]; then
            : > "$tmp/light/nac-full/with-light-no-nav"
        fi
        if [ "$fast_cold" = 1 ]; then
            # Override the old asset script in prebuilt initrds. Reuse /opt
            # extracted by prepare instead of running a second tar under TCG.
            mkdir -p "$tmp/light/nac-full/scripts"
            cp emulator-rt/guest/stock-overlay/hmi-assets.sh \
                emulator-rt/guest/stock-overlay/scripts/vcar-seed.sh "$tmp/light/nac-full/scripts/"
            : > "$tmp/light/nac-full/scripts/fast-cold"
            : > "$tmp/light/nac-full/with-fast-cold"
        fi
        python3 tools/final_staging.py "$tmp/light" "$tmp/light.cpio.gz"
        cat "$tmp/light.cpio.gz" >> "$tmp/boot.img"
        if [ "$light_no_nav" = 1 ]; then
            echo 'NAC_LIGHT_PROFILE units=ovip-sys-swl-app-installer,ovip-sys-mirrorlink,navapp,navkit navigation=disabled dlt=unchanged' >&2
        else
            echo 'NAC_LIGHT_PROFILE units=ovip-sys-swl-app-installer,ovip-sys-mirrorlink navigation=unchanged dlt=unchanged' >&2
        fi
    fi
    boot_initrd=$tmp/boot.img
fi
python3 -c 'import sys,time; print("NAC_STAGING_COMPLETE elapsed_s=%.4f" % (time.monotonic()-float(sys.argv[1])))' "$staging_start" >&2
if [ "$prepare_only" = 1 ]; then
    file "$tmp/board.dtb"
    ls -lh "$boot_initrd"
    exit 0
fi
# Headless smoke runs (tools/native_qemu_smoke.py) use NAC_NATIVE_DISPLAY=none
# plus a QMP socket for screendump; the owner's default stays the Cocoa window.
# The display was resolved from the same variable at the top of this script
# (so --headless/--display/--scale/--zoom-to-fit all apply here).
set --
if [ "$home_trace_plugin" = 1 ]; then
    # Match the HOME observer's physical RAM bound to the selected guest.
    case "$mem" in
        2G|2g|2048M|2048m) NAC_HOME_TRACE_MEM=2G ;;
        *) NAC_HOME_TRACE_MEM=1G ;;
    esac
    export NAC_HOME_TRACE_MEM
    set -- -plugin "file=$tmp/home-trace.so,out=$NAC_HOME_PLUGIN_OUT" "$@"
fi
print_quick_button_hint() {
    if [ -n "${NAC_QEMU_SLOT:-}" ]; then
        if [ "$(uname -s)" = Darwin ]; then
            printf 'Quick buttons: /usr/bin/python3 tools/nac_quick_buttons.py --slot %s\n' \
                "$NAC_QEMU_SLOT" >&2
        else
            printf 'Quick buttons: python3 tools/nac_quick_buttons.py --slot %s\n' \
                "$NAC_QEMU_SLOT" >&2
            printf '  Linux Tk: install python3-tk if the window fails to open\n' >&2
        fi
        printf '  paths: --home-counter "%s" --queue "%s"\n' \
            "${NAC_VUC_HOME_TRIGGER_PATH:-}" "${NAC_VUC_INJECT_PATH:-}" >&2
        return
    fi
    if [ "$(uname -s)" = Darwin ]; then
        printf 'Quick buttons: /usr/bin/python3 tools/nac_quick_buttons.py --home-counter "%s" --queue "%s"\n' \
            "$NAC_VUC_HOME_TRIGGER_PATH" "$NAC_VUC_INJECT_PATH" >&2
    else
        printf 'Quick buttons: python3 tools/nac_quick_buttons.py --home-counter "%s" --queue "%s"\n' \
            "$NAC_VUC_HOME_TRIGGER_PATH" "$NAC_VUC_INJECT_PATH" >&2
        printf '  Linux Tk: install python3-tk if the window fails to open\n' >&2
    fi
}
unset NAC_SNAPSHOT_CAPTURE NAC_SNAPSHOT_WORK NAC_SNAPSHOT_ROOT NAC_SNAPSHOT_VUC
snapshot_topology_args="--gal2d $gal2d --audio-live $audio_live --audio-device $audio_device --nav-map $nav_map_flag --usb-mp3 $usb_mp3_flag --radio-mock $radio_mock --connectivity-mocks $connectivity_mocks --gal-layer-alpha $gal_layer_alpha --mem $mem --smp $smp"
snapshot_identity() {
    # Exclude only the operation (save/load/none) from the resolved lane.
    python3 tools/native_snapshot_select.py "$1" "$snapshot_dir" "$qemu" \
        "$img/zImage" "$tmp/board.dtb" "$base" "$boot_initrd" "$img/rootfs-sd.img" \
        "${lane% snapshot=*}" sabrelite "$accel" "$append" "$net_nic_spec" \
        "$display_arg" "$stock_ui" "${NAC_NATIVE_VUC_SYNC:-0}" "$gal_layer_alpha"
}
# External devices, instrumentation and custom guest code require a fresh boot.
snapshot_skip=
case 1 in
    "$cold_boot") snapshot_skip=--cold-boot ;;
    "$gles_bridge") snapshot_skip=--gles-bridge ;;
    "${NAC_CHIPIDEA_OTG:-0}") snapshot_skip=NAC_CHIPIDEA_OTG ;;
    "$guest_hook_flag") snapshot_skip=--guest-hook ;;
    "$light"|"$home_trace_plugin"|"$audio_live"|"$nav_map_flag"|"$usb_mp3_flag"|"$bt_hci")
        snapshot_skip='light mode, tracing or external devices' ;;
esac
snapshot_auto=0
if [ -z "$snapshot_mode" ]; then
    snapshot_dir=${NAC_SNAPSHOT_DIR:-$assets/emulator-rt/snapshots/nac-ready}
    case "$snapshot_dir" in /*) ;; *) snapshot_dir=$orig_pwd/$snapshot_dir ;; esac
    snapshot_vuc=
    if [ "$vuc_persist" = 1 ]; then
        if [ -n "${persist_dir:-}" ]; then
            snapshot_vuc=$persist_dir/mnt-wt.img
        else
            snapshot_vuc=$(printf '%s\n' "${vuc_qemu_args:-}" | sed -n 's/.*file=\([^, ]*\).*/\1/p' | head -n 1)
        fi
    fi
    if [ -n "$snapshot_skip" ]; then
        echo "NAC_SNAPSHOT_COLD reason=$snapshot_skip" >&2
    elif [ ! -d "$snapshot_dir" ]; then
        echo "NAC_SNAPSHOT_COLD reason=no snapshot at $snapshot_dir" >&2
    elif snapshot_identity select && python3 tools/native_snapshot.py validate "$snapshot_dir" \
        --qemu "$qemu" ${snapshot_vuc:+--vuc "$snapshot_vuc"} $snapshot_topology_args; then
        snapshot_mode=--loadvm
        snapshot_auto=1
        NAC_NATIVE_QMP=${NAC_NATIVE_QMP:-$tmp/qmp}
        echo "NAC_SNAPSHOT_AUTO dir=$snapshot_dir" >&2
    else
        echo "NAC_SNAPSHOT_COLD reason=incompatible or incomplete snapshot at $snapshot_dir" >&2
    fi
fi
if [ -n "$snapshot_mode" ]; then
    # Every supported host runs the same QEMU patches; only the window differs
    # (Darwin Cocoa, Linux SDL2 or headless). The snapshot mechanism itself is
    # POSIX: tools/patches/qemu-snapshot-seed.patch stages the private overlay
    # with read/write(2) + link(2), not macOS copyfile(3).
    case $(uname -s) in
        Darwin) ;;
        Linux)
            case $display in
                none|sdl|sdl,*) ;;
                *)
                    echo 'run-native-qemu.sh: --savevm/--loadvm on Linux need --headless or --display sdl (no cocoa backend)' >&2
                    exit 2
                    ;;
            esac ;;
        *) echo "run-native-qemu.sh: --savevm/--loadvm need macOS or Linux (got $(uname -s))" >&2
           exit 2 ;;
    esac
    export NAC_SNAPSHOT_ROOT="$img/rootfs-sd.img"
    export NAC_SNAPSHOT_WORK="$snapshot_dir"
    if [ "$vuc_persist" = 1 ]; then
        export NAC_SNAPSHOT_VUC="$persist_dir/mnt-wt.img"
    fi
    if [ "$snapshot_mode" = --savevm ]; then
        # shellcheck disable=SC2086
        python3 tools/native_snapshot.py prepare "$snapshot_dir" --root "$NAC_SNAPSHOT_ROOT" \
            --qemu "$qemu" ${NAC_SNAPSHOT_VUC:+--vuc "$NAC_SNAPSHOT_VUC"} \
            $snapshot_topology_args || {
            echo "run-native-qemu.sh: --savevm prepare failed for $snapshot_dir" >&2
            exit 2
        }
        if [ -z "$snapshot_skip" ]; then
            snapshot_identity record || echo 'Snapshot identity unavailable, explicit load only' >&2
        fi
        echo "NAC_SNAPSHOT_SAVE dir=$snapshot_dir" >&2
        echo "  once ready: python3 tools/native_snapshot.py save $snapshot_dir/qmp --qemu $qemu $snapshot_topology_args" >&2
        echo "  inspect later: python3 tools/native_snapshot.py inspect $snapshot_dir --qemu $qemu $snapshot_topology_args" >&2
        export NAC_SNAPSHOT_CAPTURE=1
    else
        if [ "$snapshot_auto" = 0 ]; then
            echo "NAC_SNAPSHOT_INSPECT dir=$snapshot_dir" >&2
            # Human topology summary plus fail-closed validate in one invocation.
            # shellcheck disable=SC2086
            python3 tools/native_snapshot.py inspect "$snapshot_dir" --validate \
                --qemu "$qemu" ${NAC_SNAPSHOT_VUC:+--vuc "$NAC_SNAPSHOT_VUC"} \
                $snapshot_topology_args >&2 || {
                echo "run-native-qemu.sh: --loadvm refused $snapshot_dir (missing, corrupt, unsaved, or incompatible snapshot)" >&2
                echo "  re-run: python3 tools/native_snapshot.py inspect $snapshot_dir --qemu $qemu $snapshot_topology_args" >&2
                exit 2
            }
        fi
        if [ "$vuc_persist" = 1 ]; then
            cp "$snapshot_dir/mnt-wt.img" "$NAC_SNAPSHOT_VUC"
        fi
        echo "NAC_SNAPSHOT_LOAD dir=$snapshot_dir" >&2
        if [ -n "${NAC_VUC_HOME_TRIGGER_PATH:-}" ]; then
            echo "NAC_VUC_HOME path=$NAC_VUC_HOME_TRIGGER_PATH" >&2
            echo "  resume HOME: python3 tools/native_vuc_rtp.py --home-counter $NAC_VUC_HOME_TRIGGER_PATH home" >&2
        fi
        if [ "$vuc_inject" = 1 ] && [ -n "${NAC_VUC_INJECT_PATH:-}" ]; then
            echo "NAC_VUC_INJECT path=$NAC_VUC_INJECT_PATH" >&2
            print_quick_button_hint
        fi
        if [ -n "${NAC_VUC_TX_CAPTURE_PATH:-}" ]; then
            echo "NAC_VUC_TX path=$NAC_VUC_TX_CAPTURE_PATH" >&2
        fi
        set -- -loadvm nac-ready "$@"
    fi
    # Both lanes expose the same QMP socket: save needs it for `savevm`, and a
    # resumed lane is otherwise unobservable (no screendump, no input events).
    NAC_NATIVE_QMP=${NAC_NATIVE_QMP:-$snapshot_dir/qmp}
    # QEMU creates each disposable child in $TMPDIR (block.c create_tmp_file).
    # Keeping it inside the private snapshot directory is what lets the staged
    # seed copy and the retained <name>.saved hard link share one filesystem;
    # on Linux /tmp is tmpfs and /var/tmp is on the root fs, so a cross-device
    # link(2) would fail with EXDEV.
    TMPDIR=$snapshot_dir
    export TMPDIR
fi
# AF_UNIX sun_path is 104 bytes on macOS and 108 on Linux, including the NUL.
# A long --savevm/--loadvm directory makes $DIR/qmp fail at bind() with a
# cryptic QEMU error; refuse it here with the path and the host limit.
unix_socket_limit=107
if [ "$(uname -s)" = Darwin ]; then unix_socket_limit=103; fi
check_unix_socket_path() {
    _sock=$1
    _sock_len=$(printf '%s' "$_sock" | wc -c | tr -d ' ')
    if [ "$_sock_len" -gt "$unix_socket_limit" ]; then
        echo "run-native-qemu.sh: Unix socket path is $_sock_len bytes; $(uname -s) allows $unix_socket_limit: $_sock" >&2
        echo '  use a shorter --savevm/--loadvm directory, NAC_NATIVE_QMP, or NAC_AUDIO_SOCK' >&2
        exit 2
    fi
}
if [ -n "${NAC_NATIVE_QMP:-}" ]; then
    check_unix_socket_path "$NAC_NATIVE_QMP"
    set -- -qmp "unix:$NAC_NATIVE_QMP,server=on,wait=off" "$@"
fi
# Opt-in VNC server for the unified embedded VM window (launcher-rune).
# NAC_NATIVE_VNC=127.0.0.1:<port> (port >= 5900) makes QEMU serve RFB 3.8
# frames and pointer events on that loopback port; the launcher passes
# --headless so no separate Cocoa/SDL window opens. QEMU maps VNC display
# number n to TCP port 5900+n, so the port converts to display_num = port -
# 5900. -vnc is a remote display protocol in QEMU, independent of -display,
# so it composes with the headless lane. Unset keeps every existing lane
# byte-identical.
if [ -n "${NAC_NATIVE_VNC:-}" ]; then
    case $NAC_NATIVE_VNC in
        127.0.0.1:*)
            vnc_port=${NAC_NATIVE_VNC#127.0.0.1:}
            case $vnc_port in
                ''|*[!0-9]*|0?*)
                    echo "run-native-qemu.sh: NAC_NATIVE_VNC port is malformed: $NAC_NATIVE_VNC" >&2
                    echo '  expected 127.0.0.1:<port> with port 5900-65535, e.g. 127.0.0.1:5901' >&2
                    exit 2 ;;
            esac
            if [ "${#vnc_port}" -gt 5 ] || [ "$vnc_port" -lt 5900 ] || [ "$vnc_port" -gt 65535 ]; then
                echo "run-native-qemu.sh: NAC_NATIVE_VNC port must be 5900-65535 (got $vnc_port)" >&2
                exit 2
            fi
            vnc_display_num=$((vnc_port - 5900))
            set -- -vnc "127.0.0.1:$vnc_display_num" "$@"
            # QEMU -vnc requires keymaps/en-us in its datadir; pass -L automatically
            # when the installed qemu-system-arm lacks a compiled-in datadir.
            vnc_qemu_dir=$(dirname "$qemu")
            vnc_km_dir=""
            for cand in \
                "$vnc_qemu_dir/share/qemu" \
                "$vnc_qemu_dir/../share/qemu" \
                /opt/homebrew/share/qemu \
                /usr/local/share/qemu \
                /usr/share/qemu \
                "$HOME"/.cache/nac-emulator/qemu-*/pc-bios; do
                if [ -f "$cand/keymaps/en-us" ]; then
                    vnc_km_dir=$cand
                    break
                fi
            done
            if [ -n "$vnc_km_dir" ]; then
                set -- -L "$vnc_km_dir" "$@"
            fi ;;
        *)
            echo "run-native-qemu.sh: NAC_NATIVE_VNC must be loopback 127.0.0.1:<port> (got $NAC_NATIVE_VNC)" >&2
            echo '  expected 127.0.0.1:<port> with port 5900-65535, e.g. 127.0.0.1:5901' >&2
            exit 2 ;;
    esac
fi
if [ -n "$usb_host" ]; then
    set -- -device "$usb_host_device" "$@"
fi
if [ "$nav_map_flag" = 0 ] && [ -n "${usb_mp3_img:-}" ] && [ -z "${vuc_qemu_args:-}" ]; then
    set -- "-drive" "file=$usb_mp3_img,if=none,id=nacjukebox,format=raw,snapshot=on,cache=unsafe" \
        -device "usb-storage,drive=nacjukebox,bus=usb-bus.0" "$@"
fi
audio_sock=""
if [ "$audio_device" = serial ] || [ -n "${NAC_AUDIO_SOCK:-}" ]; then
    audio_sock=${NAC_AUDIO_SOCK:-$tmp/nac-audio.sock}
    check_unix_socket_path "$audio_sock"
    rm -f "$audio_sock"
    set -- -serial "unix:$audio_sock,server=on,wait=off" "$@"
    if [ "$audio_device" = serial ]; then
        audio_args="--unix $audio_sock"
        if [ "${NAC_AUDIO_NO_DEVICE:-0}" = 1 ]; then
            audio_args="$audio_args --no-audio-device"
        fi
        if [ -n "${NAC_AUDIO_WAV_TEE:-}" ]; then
            audio_args="$audio_args --wav-tee $NAC_AUDIO_WAV_TEE"
        fi
        [ -f "$audio_streamer" ] || {
            echo "run-native-qemu.sh: --audio-serial streamer not found: $audio_streamer" >&2
            exit 1; }
        # Linux: prove the host sink exists before QEMU boots. A session with no
        # sound server would otherwise only show up as a dead background
        # streamer after the 90 s boot. macOS never needs this (AudioToolbox is
        # part of the OS), and --no-audio-device means the tee lane anyway.
        if [ "$audio_streamer" = tools/linux_pcm_stream.py ] &&
           [ "${NAC_AUDIO_NO_DEVICE:-0}" != 1 ]; then
            python3 "$audio_streamer" --check-player >&2 || {
                echo "run-native-qemu.sh: --audio-serial has no host PCM player (see the hint above)" >&2
                exit 1; }
        fi
        # shellcheck disable=SC2086
        python3 "$audio_streamer" $audio_args &
        audio_streamer_pid=$!
    fi
fi
# Genuine hardware audio: QEMU usb-audio on the ChipIdea bus, claimed by the
# shipped snd-usb-audio module. The backend is resolved in one place
# (tools/native_audio_device.py): explicit NAC_AUDIO_BACKEND wins, then
# NAC_AUDIO_WAV_TEE, then `none` for headless, then the platform host sink.
if [ "$audio_device" = usb ]; then
    audio_backend_args=""
    if [ "$display" = none ]; then audio_backend_args="$audio_backend_args --headless"; fi
    # NAC_AUDIO_NO_DEVICE=1 keeps its old meaning: never open a host device.
    # The USB card still exists in the guest and its frames are simply discarded
    # by QEMU (backend `none`), so a guest-side playback proof needs no server.
    if [ "${NAC_AUDIO_NO_DEVICE:-0}" = 1 ]; then
        audio_backend_args="$audio_backend_args --headless"
    fi
    if [ -n "${NAC_AUDIO_BACKEND:-}" ]; then
        audio_backend_args="$audio_backend_args --backend $NAC_AUDIO_BACKEND"
    fi
    if [ -n "${NAC_AUDIO_WAV_TEE:-}" ]; then
        audio_backend_args="$audio_backend_args --wav-tee $NAC_AUDIO_WAV_TEE"
    fi
    # shellcheck disable=SC2086
    audio_qemu_args=$(python3 tools/native_audio_device.py --live --bus "$audio_usb_bus" $audio_backend_args) || {
        echo "run-native-qemu.sh: --audio-live cannot build the USB-audio device (see above)" >&2
        exit 1; }
    audio_backend_spec=$(python3 tools/native_audio_device.py --live --print-backend $audio_backend_args)
    case $audio_backend_spec in
        pa|pa,*)
            if [ -x "$qemu" ] && ! "$qemu" -audiodev help 2>&1 | grep -qx 'pa'; then
                echo "run-native-qemu.sh: --audio-live needs the PulseAudio audiodev in this QEMU" >&2
                echo "  Linux: install libpulse-dev (Debian/Ubuntu) or pulseaudio-libs-devel, then rebuild:" >&2
                echo "    QEMU_SRC=/tmp/nac-native-11.1.4 sh tools/build_qemu_native.sh" >&2
                echo "  Also keep a PulseAudio or PipeWire-pulse session running on the host." >&2
                echo "  Or omit --audio-live to keep the null sink." >&2
                exit 2
            fi
            ;;
    esac
    # shellcheck disable=SC2086
    set -- $audio_qemu_args "$@"
    echo "NAC_NATIVE_AUDIO_USB device=usb-audio bus=$audio_usb_bus backend=$audio_backend_spec" >&2
fi
# Lane 3 VUC/persist argv: empty unless NAC_STOCK_VUC_PERSIST=1 sourced a hook
# that set it, so the default command line is exactly the one every earlier
# lane used.
if [ "$nav_map_flag" = 1 ]; then
    # QEMU 11.1.4 builds non-PCI i.MX USB vmstate paths from dev->port->path
    # only ("1/usb-storage"), so two usb-storage/usb-bot devices on different
    # root controllers abort in vmstate_register_with_alias_id. Solo --nav-map
    # uses one usb-storage device; when combined with persist and/or --usb-mp3,
    # all media share ONE usb-bot controller (CONFIG_SCSI_MULTI_LUN=y) with
    # sequential scsi-hd LUNs starting at 0 (distinct "1/0:0:N/scsi-disk").
    nav_persist_img=""
    if [ -n "${vuc_qemu_args:-}" ]; then
        nav_persist_img=$(printf '%s\n' "$vuc_qemu_args" | sed -n 's/.*file=\([^, ]*\).*/\1/p' | head -n 1)
    fi
    nav_media_count=1
    if [ -n "${usb_mp3_img:-}" ]; then nav_media_count=$((nav_media_count + 1)); fi
    if [ -n "$nav_persist_img" ]; then nav_media_count=$((nav_media_count + 1)); fi
    if [ "$nav_media_count" -eq 1 ]; then
        set -- "-drive" "file=$nav_map,if=none,id=nac-owner-map,format=$nav_map_fmt,readonly=on" \
            -device "usb-storage,drive=nac-owner-map,bus=usb-bus.0" "$@"
        echo "NAC_NAV_MAP_USB mode=usb-storage bus=usb-bus.0 readonly=on" >&2
    else
        vuc_qemu_args=""
        _lun=0
        _desc=""
        _d1="" _d2="" _d3="" _d4="" _d5="" _d6=""
        if [ -n "${usb_mp3_img:-}" ]; then
            _d1="file=$usb_mp3_img,if=none,id=nacjukebox,format=raw,snapshot=on,cache=unsafe"
            _d2="scsi-hd,drive=nacjukebox,id=nacjukebox-hd,bus=nacusbstorage.0,scsi-id=0,lun=$_lun"
            _desc="lun$_lun=nacjukebox"
            _lun=$((_lun + 1))
        fi
        if [ -n "$nav_persist_img" ]; then
            _d3="file=$nav_persist_img,if=none,id=nacvucpersist,format=raw,snapshot=on,cache=unsafe"
            _d4="scsi-hd,drive=nacvucpersist,id=nacvucpersist-hd,bus=nacusbstorage.0,scsi-id=0,lun=$_lun"
            _desc="${_desc:+$_desc,}lun$_lun=nacvucpersist"
            _lun=$((_lun + 1))
        fi
        _d5="file=$nav_map,if=none,id=nac-owner-map,format=$nav_map_fmt,readonly=on"
        _d6="scsi-hd,drive=nac-owner-map,id=nac-owner-map-hd,bus=nacusbstorage.0,scsi-id=0,lun=$_lun"
        _desc="${_desc:+$_desc,}lun$_lun=nac-owner-map"
        if [ -n "$_d1" ] && [ -n "$_d3" ]; then
            set -- -device "usb-bot,id=nacusbstorage,bus=usb-bus.0" \
                "-drive" "$_d1" -device "$_d2" \
                "-drive" "$_d3" -device "$_d4" \
                "-drive" "$_d5" -device "$_d6" "$@"
        elif [ -n "$_d1" ]; then
            set -- -device "usb-bot,id=nacusbstorage,bus=usb-bus.0" \
                "-drive" "$_d1" -device "$_d2" \
                "-drive" "$_d5" -device "$_d6" "$@"
        else
            set -- -device "usb-bot,id=nacusbstorage,bus=usb-bus.0" \
                "-drive" "$_d3" -device "$_d4" \
                "-drive" "$_d5" -device "$_d6" "$@"
        fi
        echo "NAC_NAV_MAP_USB mode=usb-bot-multilun bus=usb-bus.0 readonly=on $_desc" >&2
    fi
elif [ -n "${usb_mp3_img:-}" ] && [ -n "${vuc_qemu_args:-}" ]; then
    # --usb-mp3 + persist without --nav-map: one usb-bot, two scsi-hd LUNs.
    # Two usb-storage devices on the non-PCI i.MX controllers collide on
    # vmstate path "1/usb-storage".
    persist_img=$(printf '%s\n' "$vuc_qemu_args" | sed -n 's/.*file=\([^, ]*\).*/\1/p' | head -n 1)
    [ -n "$persist_img" ] || { echo "run-native-qemu.sh: persist hook did not name a drive image for the usb-bot LUN" >&2; exit 2; }
    vuc_qemu_args=""
    set -- -device "usb-bot,id=nacusbstorage,bus=usb-bus.0" \
        "-drive" "file=$usb_mp3_img,if=none,id=nacjukebox,format=raw,snapshot=on,cache=unsafe" \
        -device "scsi-hd,drive=nacjukebox,id=nacjukebox-hd,bus=nacusbstorage.0,scsi-id=0,lun=0" \
        "-drive" "file=$persist_img,if=none,id=nacvucpersist,format=raw,snapshot=on,cache=unsafe" \
        -device "scsi-hd,drive=nacvucpersist,id=nacvucpersist-hd,bus=nacusbstorage.0,scsi-id=0,lun=1" \
        "$@"
    echo "NAC_USB_STORAGE mode=usb-bot-multilun bus=usb-bus.0 lun0=nacjukebox,lun1=nacvucpersist" >&2
elif [ -n "${vuc_qemu_args:-}" ]; then
    # shellcheck disable=SC2086
    set -- $vuc_qemu_args "$@"
fi
# Virtual Bluetooth HCI boundary argv: empty unless NAC_NATIVE_BT_HCI=1, so the
# default command line is exactly the one every earlier lane used. QEMU owns the
# socket (server=on,wait=off) and the responder connects as the guest boots.
# The variable is deliberately expanded unquoted: it carries two argv words.
# Guest UART pinned from argv order: `-serial stdio` is the first -serial
# (ttymxc0 console, the imx UARTs come up in order), so nacbt is the second
# -serial = /dev/ttymxc1, always -- the audio lane's own `-serial unix:...` is
# prepended into "$@", i.e. it lands *after* this one and takes ttymxc2. On the
# board ttymxc1 is also the Hydra/UART line-discipline port that
# /usr/sbin/csr_chip_power runs `load_hydra_extra.sh 2000000 /dev/ttymxc1`
# against (8E1, ldattach disc 19); btsvc_main's own candidates are
# /dev/ttymxc1 and /dev/ttymxc3, its compiled-in -C default is the Casira bench
# port /dev/ttyS0. See notes/re/bt-hci-boundary-2026-12-18.md.
bt_qemu_args=
if [ "$bt_hci" = 1 ]; then
    bt_sock=${NAC_BT_HCI_SOCK:-$tmp/nac-bt-hci.sock}
    check_unix_socket_path "$bt_sock"
    rm -f "$bt_sock"
    bt_args="--socket $bt_sock --trace"
    if [ -n "${NAC_BT_HCI_BD_ADDR:-}" ]; then bt_args="$bt_args --bd-addr $NAC_BT_HCI_BD_ADDR"; fi
    if [ "${NAC_BT_HCI_H4:-0}" = 1 ]; then bt_args="$bt_args --h4"; fi
    if [ -n "$bt_hci_host" ]; then bt_args="$bt_args --host-hci $bt_hci_host"; fi
    # The responder must not inherit the guest console stdout.
    # shellcheck disable=SC2086
    python3 tools/native_bt_hci.py $bt_args >/dev/null &
    bt_hci_pid=$!
    bt_qemu_args="-chardev socket,id=nacbt,path=$bt_sock,server=on,wait=off -serial chardev:nacbt"
    if [ -n "$bt_hci_host" ]; then
        echo "NAC_BT_HCI controller=host-proxy host=hci$bt_hci_host vendor_channels=bccmd,hq framing=$([ "${NAC_BT_HCI_H4:-0}" = 1 ] && echo h4 || echo bcsp) socket=$bt_sock guest_tty=ttymxc1" >&2
    else
        echo "NAC_BT_HCI controller=csr-bluecore framing=$([ "${NAC_BT_HCI_H4:-0}" = 1 ] && echo h4 || echo bcsp) socket=$bt_sock guest_tty=ttymxc1" >&2
    fi
fi
# Native Ethernet back-end check: `-netdev user` is libslirp, which a QEMU
# configured without slirp simply does not have. Ask the pinned binary itself
# with `-netdev help` (prints and exits, never boots, holds no gate slot) and
# fail closed with the fix instead of letting --net die in QEMU's parser. The
# offline argv witness still prints the assembled line and marks
# available=0, so a test can pin both the intent and the verdict.
# The automatic default (an interactive full lane that asked for nothing) is
# not an explicit request: it degrades to `-nic none` with one marker line, so
# a QEMU built without libslirp still boots the complete NAC.
if [ "$net" = 1 ]; then
    if "$qemu" -M sabrelite -netdev help 2>/dev/null | grep -qx "$net_backend"; then
        echo "NAC_NATIVE_NET nic=$net_nic_spec backend=$net_backend hostfwd=${net_hostfwd:-none} auto=$net_auto source=$net_source" >&2
    elif [ "$net_auto" = 1 ]; then
        net=0
        net_nic_spec=none
        echo "NAC_NATIVE_NET auto=1 state=skipped reason=no-$net_backend-backend" >&2
        echo '  this QEMU has no libslirp: keeping -nic none (brew install libslirp | apt install libslirp-dev to get the emulated NIC)' >&2
    elif [ "${NAC_NATIVE_PRINT_ARGV:-0}" = 1 ]; then
        echo "NAC_NATIVE_NET nic=$net_nic_spec backend=$net_backend available=0" >&2
    else
        echo "run-native-qemu.sh: this QEMU has no '$net_backend' network backend (built without libslirp)" >&2
        echo '  macOS: brew install libslirp | Debian/Ubuntu: apt install libslirp-dev' >&2
        echo '  then: QEMU_SRC=/tmp/nac-native-11.1.4 rm -rf /tmp/nac-native-11.1.4/build-arm && sh tools/build_qemu_native.sh' >&2
        echo '  without it, run the lane with -nic none (default) and capture guest-side' >&2
        exit 2
    fi
fi
# Offline argv witness (tests, no boot): one element per line plus the QEMU
# binary. NAC_NATIVE_PRINT_ARGV=1 is inert everywhere else, so every existing
# lane keeps its byte-identical command line.
if [ "${NAC_NATIVE_PRINT_ARGV:-0}" = 1 ]; then
    echo "NAC_NATIVE_ARGV_QEMU $qemu"
    # The display is part of the fixed command line, not of "$@", so it gets
    # its own witness line: -display sdl and -display cocoa lanes carry show-cursor=on.
    echo "NAC_NATIVE_ARGV_DISPLAY -display $display_arg"
    echo "NAC_NATIVE_ARGV_NAME -name $window_title"
    if [ "$qemu_full_screen" = 1 ]; then
        echo "NAC_NATIVE_ARGV_FULLSCREEN -full-screen"
    fi
    echo "NAC_NATIVE_ARGV_POINTER show_cursor=$sdl_pointer cursor_arg=$cursor_arg nograb=$sdl_nograb"
    for a in "$@"; do
        echo "NAC_NATIVE_ARGV $a"
    done
    # The NIC words sit in the fixed command line, not in "$@", so they get
    # their own line: `-nic none` by default, `-nic user,model=imx.enet,...`
    # with --net. Two argv words either way (`-nic`, spec).
    echo "NAC_NATIVE_ARGV_NIC -nic $net_nic_spec"
    exit 0
fi
if [ "$gles_bridge" = 1 ]; then
    python3 -m tools.gles_bridge.listener "$tmp/gles.ready" &
    gles_pid=$!
    attempts=100
    while [ ! -f "$tmp/gles.ready" ]; do
        if ! kill -0 "$gles_pid" 2>/dev/null || [ "$attempts" -eq 0 ]; then
            echo "NGLS listener failed to start on 127.0.0.1:49562" >&2
            exit 1
        fi
        attempts=$((attempts - 1))
        sleep 0.05
    done
fi
# Host pointer-grab guard, built into this run's private temp dir (see
# display_arg above). Fail-open: with no host compiler the lane still runs with
# show-cursor=on, so the cursor stays visible and relative mode stays off.
sdl_nograb_so=
if [ "$sdl_nograb" = 1 ]; then
    host_cc=${NAC_HOST_CC:-}
    if [ -z "$host_cc" ]; then
        for c in cc gcc clang; do
            if command -v "$c" >/dev/null 2>&1; then host_cc=$c; break; fi
        done
    fi
    if [ -n "$host_cc" ] && "$host_cc" -shared -fPIC -O2 \
            -o "$tmp/nac-sdl-nograb.so" tools/nac_sdl_nograb.c \
            2>"$tmp/nac-sdl-nograb.log"; then
        sdl_nograb_so=$tmp/nac-sdl-nograb.so
        echo "NAC_SDL_POINTER grab=none guard=preload show_cursor=$sdl_pointer so=$sdl_nograb_so cc=$host_cc" >&2
    else
        echo "NAC_SDL_POINTER grab=hover guard=show-cursor-only show_cursor=$sdl_pointer reason=no-host-compiler" >&2
        echo '  install cc/gcc for the pointer-grab shim; QEMU can still confine the pointer on hover' >&2
    fi
    if [ -n "$sdl_nograb_so" ]; then
        LD_PRELOAD="$sdl_nograb_so${LD_PRELOAD:+:$LD_PRELOAD}"
        export LD_PRELOAD
    fi
fi
full_screen_arg=
if [ "$qemu_full_screen" = 1 ]; then
    full_screen_arg=-full-screen
fi
if [ "$headed_interactive" = 1 ]; then
    echo "NAC_NATIVE_WINDOW title=$window_title backend=$window_backend slot=${NAC_QEMU_SLOT:-none}" >&2
fi
if [ "$stock_ui" = 1 ] && [ "$headed_interactive" = 1 ] && [ "$snapshot_mode" != --loadvm ]; then
    printf 'Open the app carousel after boot: python3 tools/native_vuc_rtp.py --home-counter "%s" home\n' \
        "$NAC_VUC_HOME_TRIGGER_PATH" >&2
    if [ "$vuc_inject" = 1 ]; then
        print_quick_button_hint
    fi
fi
"$qemu" -M sabrelite -accel "$accel" -smp "$smp" -m "$mem" \
    -name "$window_title" \
    -device loader,addr=0x02098000,data=0x349,data-len=4 \
    -display "$display_arg" $full_screen_arg -monitor none -serial stdio $bt_qemu_args -nic "$net_nic_spec" "$@" \
    -kernel "$img/zImage" -dtb "$tmp/board.dtb" -initrd "$boot_initrd" \
    -append "$append" \
    -drive "file=$img/rootfs-sd.img,if=none,id=nacroot,format=raw,snapshot=on,cache=unsafe" \
    -device sd-card,drive=nacroot,bus=sd-bus -device usb-tablet,bus=usb-bus.3
