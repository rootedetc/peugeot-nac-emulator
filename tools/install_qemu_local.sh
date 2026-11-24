#!/bin/sh
# Best-effort no-sudo QEMU ARM install by downloading/extracting Debian/Ubuntu
# packages into a private prefix. This works only when the base image has
# apt lists and the extracted binary's shared libraries are already present or
# downloadable. If it fails, use an environment with qemu-system-arm or set
# NAC_QEMU to a binary.
#
# Usage: tools/install_qemu_local.sh
#        export PATH="$HOME/.local/qemu/usr/bin:$PATH"
set -eu
cd -- "$(dirname "$0")/.."
PREFIX=${NAC_QEMU_PREFIX:-$HOME/.local/qemu}

if command -v qemu-system-arm >/dev/null 2>&1; then
    echo "qemu-system-arm already on PATH: $(command -v qemu-system-arm)"
    exit 0
fi
if ! command -v apt-get >/dev/null 2>&1 || ! command -v dpkg-deb >/dev/null 2>&1; then
    echo "apt-get/dpkg-deb not available; cannot install QEMU without root." >&2
    echo "Use an environment with qemu-system-arm, or set NAC_QEMU." >&2
    exit 1
fi

TMP=$(mktemp -d "${TMPDIR:-/tmp}/nac-qemu.XXXXXX")
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$PREFIX"
cd "$TMP"

# qemu-system-arm plus the packages its binary commonly needs. Missing optional
# packages are ignored; ldd below is the real check.
for pkg in \
    qemu-system-arm qemu-system-common qemu-system-data qemu-system-gui \
    libglib2.0-0 libpixman-1-0 libsdl2-2.0-0 libaio1 libaio1t64 \
    libcapstone4 libfdt1 libslirp0 zlib1g liburing2 libepoxy0 libgbm1 \
    libgmp10 libgnutls30 libhogweed6 libnettle8 libjpeg-turbo8 libjpeg8 \
    libncursesw6 libpng16-16 libseccomp2 libtasn1-6 libudev1 libvdeplug2 \
    libx11-6 libx11-data libxcb1 libxau6 libxdmcp6 libbsd0 libmd0 \
    libpcre2-8-0 libffi8 libmount1 libselinux1 libsystemd0 liblz4-1 \
    libzstd1 libgcrypt20 libgpg-error0 libidn2-0 libunistring2 libp11-kit0 \
    libfribidi0 libthai0 libdatrie1 libgraphite2-3 libharfbuzz0b libbrotli1 \
    libfreetype6 libfontconfig1 libpixman-1-0; do
    apt-get download "$pkg" >/dev/null 2>&1 || true
done

count=0
for d in *.deb; do
    [ -f "$d" ] || continue
    dpkg-deb -x "$d" "$PREFIX" && count=$((count + 1))
done
if [ "$count" -eq 0 ]; then
    echo "no packages downloaded (apt lists missing?) — cannot install QEMU." >&2
    exit 1
fi
BIN="$PREFIX/usr/bin/qemu-system-arm"
if [ ! -x "$BIN" ]; then
    echo "qemu-system-arm binary not found after extraction." >&2
    exit 1
fi
MISSING=$(ldd "$BIN" 2>/dev/null | grep 'not found' || true)
if [ -n "$MISSING" ]; then
    echo "$MISSING" >&2
    echo "QEMU extracted but shared libraries are missing; use an environment with QEMU." >&2
    exit 1
fi
echo "QEMU installed: $BIN"
echo "Add to PATH: export PATH=\"$PREFIX/usr/bin:\$PATH\""
echo "Or: export NAC_QEMU=\"$BIN\""
