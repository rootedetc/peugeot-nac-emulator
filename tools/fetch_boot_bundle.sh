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
TMP=${TMPDIR:-/tmp}/$ASSET

command -v gh >/dev/null 2>&1 || { echo "gh CLI not found" >&2; exit 1; }
echo "downloading $REPO release $TAG asset $ASSET"
gh release download "$TAG" -R "$REPO" -p "$ASSET" -O "$TMP" --clobber
zstd -d -c "$TMP" | tar -xf - -C .
rm -f "$TMP"
echo "bundle unpacked at $PWD"
python3 tools/check_assets.py --staged || \
    echo "NOTE: install the missing tools (Zig/QEMU) and re-run check_assets.py --staged"
echo
echo "Next: NAC_RT_ASSETS_STAGED=1 python3 tools/prepare_rt.py"
