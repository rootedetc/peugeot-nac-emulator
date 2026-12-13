#!/bin/sh
# macOS, arm-softmmu. A private checkout keeps the GPT-only build intact.
set -eu
here=$(CDPATH='' cd "$(dirname "$0")" && pwd)
src=${QEMU_SRC:-/tmp/nac-native-11.1.4}
dest=${QEMU_DEST:-$HOME/nac-qemu-native}
if [ ! -e "$src" ]; then
    git clone --depth 1 --branch v11.1.4 "${QEMU_REPO_URL:-https://gitlab.com/qemu-project/qemu.git}" "$src"
fi
cd "$src"
test "$(git rev-parse HEAD)" = "$(git rev-parse 'v11.1.4^{commit}')"
for patch in "$here/patches/qemu-imx6-gpt-3mhz.patch" \
             "$here/patches/qemu-11.1.4-lcdif.patch" \
             "$here/patches/qemu-11.1.4-lcdif-vsync.patch"; do
    git apply --reverse --check "$patch" 2>/dev/null || git apply "$patch"
done
mkdir -p build-arm
cd build-arm
if [ ! -f build.ninja ]; then
    ../configure --target-list=arm-softmmu --enable-cocoa
fi
make -j"${QEMU_JOBS:-$(sysctl -n hw.ncpu)}" qemu-system-arm
grep '^#define CONFIG_COCOA' config-host.h
mkdir -p "$dest"
cp qemu-system-arm "$dest/"
