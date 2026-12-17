#!/bin/sh
# arm-softmmu: Cocoa on macOS, headless on Linux.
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
        set -- --disable-cocoa --disable-gtk --disable-sdl --disable-vnc
        jobs=${QEMU_JOBS:-$(getconf _NPROCESSORS_ONLN)}
        ;;
    *) echo 'Native QEMU builds require macOS or Linux' >&2; exit 1 ;;
esac
if [ ! -e "$src" ]; then
    git clone --depth 1 --branch v11.1.4 "${QEMU_REPO_URL:-https://gitlab.com/qemu-project/qemu.git}" "$src"
fi
cd "$src"
test "$(git rev-parse HEAD)" = "$(git rev-parse 'v11.1.4^{commit}')"
for patch in "$here/patches/qemu-vuc-sync.patch" "$here/patches/qemu-imx6-gpt-3mhz.patch" \
             "$here/patches/qemu-11.1.4-lcdif.patch" \
             "$here/patches/qemu-11.1.4-lcdif-vsync.patch"; do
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
cp qemu-system-arm "$dest/"
