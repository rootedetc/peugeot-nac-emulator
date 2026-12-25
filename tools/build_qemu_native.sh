#!/bin/sh
# arm-softmmu: Cocoa on macOS; SDL2 headed on Linux when libsdl2 is present,
# otherwise headless. NAC_QEMU_HEADLESS_BUILD=1 forces a Linux headless build.
set -eu
here=$(CDPATH='' cd "$(dirname "$0")" && pwd)
src=${QEMU_SRC:-/tmp/nac-native-11.1.4}
dest=${QEMU_DEST:-$HOME/nac-qemu-native}
case $(uname -s) in
    Darwin)
        set -- --enable-cocoa
        jobs=${QEMU_JOBS:-$(sysctl -n hw.ncpu)}
        ;;
    Linux)
        if [ "${NAC_QEMU_HEADLESS_BUILD:-0}" != 1 ] && pkg-config --exists sdl2 2>/dev/null; then
            set -- --disable-cocoa --disable-gtk --enable-sdl --disable-vnc
        else
            if [ "${NAC_QEMU_HEADLESS_BUILD:-0}" != 1 ]; then
                echo 'tools/build_qemu_native.sh: SDL2 not found (pkg-config sdl2); building a headless Linux binary. Install libsdl2-dev for a headed window.' >&2
            fi
            set -- --disable-cocoa --disable-gtk --disable-sdl --disable-vnc
        fi
        jobs=${QEMU_JOBS:-$(getconf _NPROCESSORS_ONLN)}
        ;;
    *) echo 'Native QEMU builds require macOS or Linux' >&2; exit 1 ;;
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
for patch in "$here/patches/qemu-vuc-sync.patch" "$here/patches/imx-i2c-clean-nack.patch" \
             "$here/patches/qemu-arm-secure-cp15-migrate.patch" \
             "$here/patches/qemu-snapshot-seed.patch" \
             "$here/patches/qemu-imx6-gpt-3mhz.patch" \
             "$here/patches/qemu-11.1.4-lcdif.patch" \
             "$here/patches/qemu-11.1.4-lcdif-vsync.patch" \
             "$here/patches/qemu-11.1.4-usb-audio-hs.patch" \
             "$here/patches/qemu-11.1.4-nac-gal2d.patch"; do
    git apply --reverse --check "$patch" 2>/dev/null || git apply "$patch"
done
mkdir -p build-arm
cd build-arm
if [ ! -f build.ninja ]; then
    ../configure --target-list=arm-softmmu "$@"
fi
make -j"$jobs" qemu-system-arm
if [ "$1" = --enable-cocoa ]; then
    grep '^#define CONFIG_COCOA' config-host.h
fi
mkdir -p "$dest"
rm -f "$dest/qemu-system-arm"
cp qemu-system-arm "$dest/"
# The HOME trace plugin compiles against the matching header, so install the
# v11.1.4 one beside the binary (tools/native_home_trace.py pins its digest).
mkdir -p "$dest/include"
rm -f "$dest/include/qemu-plugin.h"
cp ../include/plugins/qemu-plugin.h "$dest/include/"
