#!/bin/sh
# Download the public NAC Wave 4 44.07.33.32 update tar (6.3 GB) and verify its
# SHA-256. It is the official update package; see FIRMWARE.md for what the
# emulator reads and why a decrypted tree / minimal bundle may be needed.
#
# Usage: tools/fetch_firmware.sh [destination]
set -eu
cd -- "$(dirname "$0")/.."
URL="https://ds4emloty3shq.cloudfront.net/CONTINENTAL/NAC_EU/ovip-int-firmware-version/PSA_ovip-int-firmware-version_44-07-33-32_NAC-r0_NAC_EUR_WAVE4.tar"
DEST=${1:-firmware/w4-44.07.33.32/PSA_ovip-int-firmware-version_44-07-33-32_NAC-r0_NAC_EUR_WAVE4.tar}
SHA256="5bb9de22b431c0cc1f2a74020ae3251d47ec30cc394baa2ff8cb19877c6e3d3c"
EXPECTED_SIZE=6312212480

mkdir -p "$(dirname "$DEST")"
echo "downloading $URL"
echo "  -> $DEST (resumable)"
curl -L -C - --retry 3 --retry-delay 5 "$URL" -o "$DEST"

size=$(wc -c < "$DEST" | tr -d ' ')
if [ "$size" != "$EXPECTED_SIZE" ]; then
    echo "WARN: size $size != expected $EXPECTED_SIZE" >&2
fi
if command -v shasum >/dev/null 2>&1; then
    got=$(shasum -a 256 "$DEST" | awk '{print $1}')
elif command -v sha256sum >/dev/null 2>&1; then
    got=$(sha256sum "$DEST" | awk '{print $1}')
else
    echo "WARN: no sha256 tool; skipping hash check" >&2
    exit 0
fi
echo "sha256: $got"
if [ "$got" != "$SHA256" ]; then
    echo "ERROR: SHA-256 mismatch (expected $SHA256)" >&2
    exit 1
fi
echo "FIRMWARE OK"
echo "Next: see FIRMWARE.md (decrypted/extracted tree or the minimal boot bundle)."
