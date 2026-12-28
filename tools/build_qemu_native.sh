#!/bin/sh
# arm-softmmu: Cocoa + CoreAudio on macOS; SDL2 + PulseAudio headed on Linux
# when those libraries are present, otherwise a documented fallback.
# NAC_QEMU_HEADLESS_BUILD=1 forces a Linux headless build.
set -eu
here=$(CDPATH='' cd "$(dirname "$0")" && pwd)
# Never reapply a changed patch over an older partially patched checkout.
patch_id=$(python3 "$here/qemu_manifest.py")
src=${QEMU_SRC:-${XDG_CACHE_HOME:-$HOME/.cache}/nac-emulator/qemu-11.1.4-$patch_id}
if [ -z "${QEMU_DEST:-}" ] && [ -z "${HOME:-}" ]; then
    echo 'tools/build_qemu_native.sh: HOME is unset; set HOME or QEMU_DEST' >&2
    exit 1
fi
dest=${QEMU_DEST:-$HOME/nac-qemu-native}

need() {
    cmd=$1
    hint=$2
    if command -v "$cmd" >/dev/null 2>&1; then
        return 0
    fi
    echo "tools/build_qemu_native.sh: missing build tool '$cmd' — $hint" >&2
    exit 1
}

need git 'install git'
need python3 'install python3'
need make 'install make (Xcode CLT on macOS, build-essential on Debian/Ubuntu)'
need meson 'install meson (brew install meson | apt install meson ninja-build)'
need ninja 'install ninja (brew install ninja | apt install ninja-build)'
# Debian/Ubuntu sometimes ship pkgconf without a pkg-config wrapper.
PKG_CONFIG=pkg-config
if ! command -v pkg-config >/dev/null 2>&1 && command -v pkgconf >/dev/null 2>&1; then
    PKG_CONFIG=pkgconf
fi
if ! command -v "$PKG_CONFIG" >/dev/null 2>&1; then
    echo "tools/build_qemu_native.sh: missing build tool 'pkg-config' — install pkg-config (brew install pkg-config | apt install pkg-config)" >&2
    exit 1
fi
if ! command -v cc >/dev/null 2>&1 && ! command -v gcc >/dev/null 2>&1 && \
   ! command -v clang >/dev/null 2>&1; then
    echo "tools/build_qemu_native.sh: missing C compiler — install Xcode CLT (macOS) or build-essential (Debian/Ubuntu)" >&2
    exit 1
fi
if ! "$PKG_CONFIG" --exists glib-2.0; then
    echo "tools/build_qemu_native.sh: GLib development files not found (pkg-config glib-2.0)." >&2
    echo "  macOS: brew install glib" >&2
    echo "  Debian/Ubuntu: apt install libglib2.0-dev" >&2
    exit 1
fi
if ! "$PKG_CONFIG" --exists pixman-1; then
    echo "tools/build_qemu_native.sh: pixman development files not found (pkg-config pixman-1)." >&2
    echo "  macOS: brew install pixman" >&2
    echo "  Debian/Ubuntu: apt install libpixman-1-dev" >&2
    exit 1
fi

host_os=$(uname -s)
host_arch=$(uname -m)
echo "tools/build_qemu_native.sh: host=$host_os arch=$host_arch" >&2

# Bounded job count: empty/non-numeric sysctl/getconf/nproc must not become
# `make -j` (unlimited) on a small Linux aarch64 or macOS host.
sanitize_jobs() {
    jobs=$1
    case $jobs in
        ''|*[!0-9]*|0) jobs=1 ;;
    esac
    printf '%s\n' "$jobs"
}

case $host_os in
    Darwin)
        set -- --enable-cocoa --enable-coreaudio
        jobs=${QEMU_JOBS:-}
        if [ -z "$jobs" ]; then
            jobs=$(sysctl -n hw.ncpu 2>/dev/null || true)
        fi
        jobs=$(sanitize_jobs "$jobs")
        ;;
    Linux)
        linux_audio=--enable-pa
        if ! pkg-config --exists libpulse 2>/dev/null; then
            echo 'tools/build_qemu_native.sh: PulseAudio development files not found (pkg-config libpulse).' >&2
            echo '  --audio-live on Linux needs the pa audiodev. Install libpulse-dev (Debian/Ubuntu) or pulseaudio-libs-devel, then rebuild.' >&2
            echo '  Continuing without PulseAudio; headed SDL and headless/null-audio lanes still build.' >&2
            linux_audio=--disable-pa
        fi
        # Keep the historic `pkg-config --exists sdl2` probe; some distros
        # only install the SDL2.pc alias.
        sdl_ok=0
        if pkg-config --exists sdl2 2>/dev/null || pkg-config --exists SDL2 2>/dev/null; then
            sdl_ok=1
        fi
        if [ "${NAC_QEMU_HEADLESS_BUILD:-0}" != 1 ] && [ "$sdl_ok" = 1 ]; then
            set -- --disable-cocoa --disable-gtk --enable-sdl --disable-vnc "$linux_audio"
        else
            if [ "${NAC_QEMU_HEADLESS_BUILD:-0}" != 1 ]; then
                echo 'tools/build_qemu_native.sh: SDL2 not found (pkg-config sdl2); building a headless Linux binary. Install libsdl2-dev for a headed window.' >&2
            fi
            set -- --disable-cocoa --disable-gtk --disable-sdl --disable-vnc "$linux_audio"
        fi
        jobs=${QEMU_JOBS:-}
        if [ -z "$jobs" ]; then
            jobs=$(getconf _NPROCESSORS_ONLN 2>/dev/null || true)
        fi
        if [ -z "$jobs" ] && command -v nproc >/dev/null 2>&1; then
            jobs=$(nproc 2>/dev/null || true)
        fi
        jobs=$(sanitize_jobs "$jobs")
        ;;
    *) echo "Native QEMU builds require macOS or Linux (got $host_os/$host_arch)" >&2; exit 1 ;;
esac
if [ ! -e "$src" ]; then
    git clone --depth 1 --branch v11.1.4 "${QEMU_REPO_URL:-https://gitlab.com/qemu-project/qemu.git}" "$src"
fi
cd "$src"
test "$(git rev-parse HEAD)" = "$(git rev-parse 'v11.1.4^{commit}')"
# Patch order is the apply order below; every patch must git apply --check
# cleanly on a pristine v11.1.4 tree in this exact sequence (pinned by
# tests/test_qemu_unified_build.py). imx-i2c-clean-nack.patch sits alongside
# qemu-vuc-sync.patch: the unified binary carries BOTH the ECSPI1 VUC peer
# (runtime-opt-in via NAC_NATIVE_VUC_SYNC=1) and the I2C clean-NACK interrupt
# (always on; hw/i2c/imx_i2c.c is touched by no other patch, so the order
# between them is free). qemu-snapshot-seed.patch is the only patch that
# touches block.c: it stages the private savevm/loadvm overlay on any POSIX
# host (the earlier __APPLE__-only copy used copyfile(3) and failed to retain
# the saved state off macOS). qemu-11.1.4-usb-audio-hs.patch is the only
# patch that touches hw/usb/dev-audio.c: it adds a USB 2.0 high-speed
# descriptor set (bcdUSB 0x0200, isochronous bInterval 4 = 1 ms) so
# `-device usb-audio` realizes on a sabrelite ChipIdea EHCI (usb-bus.0 by
# default, usb-bus.1 when --usb-mp3 owns .0; usb-bus.3 is the tablet's port),
# whose ports advertise USB_SPEED_MASK_HIGH with no full-speed companion.
# Descriptors alone are not enough there: the guest reports an embedded
# transaction translator (hcd->has_tt), so Linux ehci_port_speed() decodes
# PORTSC[27:26] instead of trusting PED, and stock v11.1.4 leaves that field
# 00 (full speed) for every port - every device on ci_hdrc enumerated as
# full-speed. The patch therefore also derives PORTSC[27:26] from dev->speed
# in hw/usb/hcd-ehci.c (encoding in include/hw/usb/ehci-regs.h).
# qemu-11.1.4-nac-gal2d.patch is the only patch that adds hw/misc/nac-gal2d.c
# and the only one that touches hw/misc/{Kconfig,meson.build}: it is the
# optional host-side 2D blitter the guest's software libGAL offloads its
# 1:1 fill/copy/blend rectangles to (runtime-opt-in in the guest via
# NAC_GAL2D_MMIO, which names an already-mapped window; the library falls
# back to its software loop whenever the window or its MAGIC is absent).
# NAC_CHIPIDEA_OTG=1 at runtime enables USB0 role register diagnostics
# on cold boots only. No endpoint DMA, VBUS, IRQ or snapshot support.
# Apply last because its PORTSC hooks use the USB audio speed patch.
for patch in "$here/patches/qemu-vuc-sync.patch" "$here/patches/imx-i2c-clean-nack.patch" \
             "$here/patches/qemu-arm-secure-cp15-migrate.patch" \
             "$here/patches/qemu-snapshot-seed.patch" \
             "$here/patches/qemu-imx6-gpt-3mhz.patch" \
             "$here/patches/qemu-11.1.4-lcdif.patch" \
             "$here/patches/qemu-11.1.4-lcdif-vsync.patch" \
             "$here/patches/qemu-11.1.4-usb-audio-hs.patch" \
             "$here/patches/qemu-11.1.4-nac-gal2d.patch" \
             "$here/patches/qemu-11.1.4-chipidea-otg.patch"; do
    git apply --reverse --check "$patch" 2>/dev/null || git apply "$patch"
done
mkdir -p build-arm
cd build-arm
# Reconfigure when a previous tree was built for a different backend
# (headless Linux vs SDL, or a Cocoa-less leftover). Leaving a stale
# build.ninja in place silently ignored newly installed SDL2/PulseAudio.
need_configure=0
if [ ! -f build.ninja ] || [ ! -f config-host.h ]; then
    need_configure=1
elif [ "$host_os" = Darwin ]; then
    grep -q '^#define CONFIG_COCOA' config-host.h || need_configure=1
    grep -q '^#define CONFIG_AUDIO_COREAUDIO' config-host.h || need_configure=1
elif [ "$host_os" = Linux ]; then
    case " $* " in
        *' --enable-sdl '*)
            grep -q '^#define CONFIG_SDL' config-host.h || need_configure=1
            ;;
        *' --disable-sdl '*)
            grep -q '^#define CONFIG_SDL' config-host.h && need_configure=1
            ;;
    esac
    case " $* " in
        *' --enable-pa '*)
            grep -q '^#define CONFIG_AUDIO_PA' config-host.h || need_configure=1
            ;;
        *' --disable-pa '*)
            grep -q '^#define CONFIG_AUDIO_PA' config-host.h && need_configure=1
            ;;
    esac
fi
if [ "$need_configure" = 1 ]; then
    ../configure --target-list=arm-softmmu "$@"
fi
make -j"$jobs" qemu-system-arm
if [ "$host_os" = Darwin ]; then
    grep -q '^#define CONFIG_COCOA' config-host.h || {
        echo 'tools/build_qemu_native.sh: Cocoa backend missing after configure. Install Xcode command-line tools and rebuild with a clean build-arm.' >&2
        exit 1
    }
    grep -q '^#define CONFIG_AUDIO_COREAUDIO' config-host.h || {
        echo 'tools/build_qemu_native.sh: CoreAudio backend missing after configure. --audio-live on macOS needs CoreAudio; rebuild with a clean build-arm.' >&2
        exit 1
    }
fi
if [ "$host_os" = Linux ]; then
    case " $* " in
        *' --enable-sdl '*)
            grep -q '^#define CONFIG_SDL' config-host.h || {
                echo 'tools/build_qemu_native.sh: SDL2 backend missing after configure. Install libsdl2-dev and rebuild with a clean build-arm.' >&2
                exit 1
            }
            ;;
    esac
    case " $* " in
        *' --enable-pa '*)
            grep -q '^#define CONFIG_AUDIO_PA' config-host.h || {
                echo 'tools/build_qemu_native.sh: PulseAudio backend missing after configure. Install libpulse-dev and rebuild with a clean build-arm.' >&2
                exit 1
            }
            ;;
    esac
fi
# Refuse to label a build with patches changed during compilation.
[ "$patch_id" = "$(python3 "$here/qemu_manifest.py")" ] || {
    echo 'QEMU patches changed during build. Rebuild to use the new set.' >&2
    exit 1
}
mkdir -p "$dest/include"
stage=$(mktemp -d "$dest/.build.XXXXXXXX")
trap 'rm -rf "$stage"' EXIT
cp qemu-system-arm "$stage/"
chmod +x "$stage/qemu-system-arm"
cp ../include/plugins/qemu-plugin.h "$stage/"
python3 "$here/qemu_manifest.py" "$stage/qemu-system-arm" > "$stage/.nac-patches-sha256"
mv -f "$stage/qemu-plugin.h" "$dest/include/"
mv -f "$stage/qemu-system-arm" "$dest/"
mv -f "$stage/.nac-patches-sha256" "$dest/"
