#!/bin/sh
# Fetch the owner's minimal boot bundle from the private GitHub release and
# unpack it at the repo root. No mount is required; the release asset is
# downloaded with the authenticated gh CLI.
#
# Usage:
#   tools/fetch_boot_bundle.sh [tag] [asset]
# Defaults: tag=boot-assets asset=nac-boot-bundle.tar.zst
# Then:
#   NAC_RT_ASSETS_STAGED=1 python3 tools/prepare_rt.py
set -eu
cd -- "$(dirname "$0")/.."
REPO=${NAC_BOOT_REPO:-rootedetc/peugeot-nac-emulator}
TAG=${1:-${NAC_BOOT_RELEASE:-boot-assets}}
ASSET=${2:-${NAC_BOOT_ASSET:-nac-boot-bundle.tar.zst}}
EXPECTED_SHA256=${NAC_BOOT_SHA256:-0a4931f94a45afe63938f5788f56b82aebcd6cb3b8389548de6f3843789ecd6e}
TMP=${TMPDIR:-/tmp}/$ASSET

command -v gh >/dev/null 2>&1 || { echo "gh CLI not found" >&2; exit 1; }
echo "downloading $REPO release $TAG asset $ASSET"
gh release download "$TAG" -R "$REPO" -p "$ASSET" -O "$TMP" --clobber
if command -v shasum >/dev/null 2>&1; then
    got=$(shasum -a 256 "$TMP" | awk '{print $1}')
elif command -v sha256sum >/dev/null 2>&1; then
    got=$(sha256sum "$TMP" | awk '{print $1}')
else
    got=
fi
if [ -n "$got" ] && [ "$got" != "$EXPECTED_SHA256" ]; then
    echo "ERROR: bundle SHA-256 mismatch: $got (expected $EXPECTED_SHA256)" >&2
    exit 1
fi
[ -n "$got" ] && echo "bundle sha256: $got"
zstd -d -c "$TMP" | tar -xf - -C .
rm -f "$TMP"
echo "bundle unpacked at $PWD"
python3 tools/check_assets.py --staged || \
    echo "NOTE: install the missing tools (Zig/QEMU) and re-run check_assets.py --staged"
echo
echo "Next: NAC_RT_ASSETS_STAGED=1 python3 tools/prepare_rt.py"
