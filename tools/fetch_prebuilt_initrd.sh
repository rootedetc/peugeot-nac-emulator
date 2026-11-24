#!/bin/sh
# Download the prebuilt diagnostic/stock initrds from the private boot-assets
# release, verify their SHA-256, and place them where run-real.sh/qemu_rt3.py
# expect them. Saves a Zig build; the guest sources are still in the repo.
#
# Use after tools/fetch_boot_bundle.sh (the bundle supplies kernel/rootfs/libs).
# Then: ./run-real.sh --skip-build   (macOS/AppKit) or the headless runner.
set -eu
cd -- "$(dirname "$0")/.."
REPO=${NAC_BOOT_REPO:-rootedetc/peugeot-nac-emulator}
TAG=${NAC_BOOT_RELEASE:-boot-assets}
mkdir -p emulator-rt/images

fetch_verify() { # asset expected_sha
    asset=$1 expected=$2
    gh release download "$TAG" -R "$REPO" -p "$asset" -O "emulator-rt/images/$asset" --clobber
    if command -v shasum >/dev/null 2>&1; then
        got=$(shasum -a 256 "emulator-rt/images/$asset" | awk '{print $1}')
    elif command -v sha256sum >/dev/null 2>&1; then
        got=$(sha256sum "emulator-rt/images/$asset" | awk '{print $1}')
    else
        echo "WARN: no sha256 tool; skipping verification for $asset" >&2
        return 0
    fi
    if [ "$got" != "$expected" ]; then
        echo "ERROR: $asset SHA-256 mismatch: $got (expected $expected)" >&2
        exit 1
    fi
    echo "$asset: $got"
}

fetch_verify rt.cpio.gz 476c38047ccb3f06d04cdee31aba1b6135ca9e2a5108b7746388d8723a9f0853
fetch_verify rt-stock.cpio.gz b94e9135f770b880c06004ad7de91ac513c38a72683de9ec8519b34a33453730

echo "prebuilt initrds installed: emulator-rt/images/"
echo "Next: ./run-real.sh --skip-build   (macOS) or the headless runner"
