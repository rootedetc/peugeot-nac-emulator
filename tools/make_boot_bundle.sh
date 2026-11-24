#!/bin/sh
# Build a minimal, self-contained boot bundle for a remote runner that cannot
# mount the owner's firmware tree. It contains only what prepare_rt.py + QEMU
# need to boot the diagnostic lane and build the initrd:
#   rootfs-sd.img, zImage, board-rt.dtb, board-headless.dtb,
#   earlyaudio-dynamic-emmc.cpio, the small runtime tars,
#   the pre-extracted Pixel/Pixel_hd assets, busybox + libc/libdl/libdbus,
#   and the guest assets.
# It does NOT contain the 13 GB source tree or the 800 MB universe tars.
#
# Usage:
#   tools/make_boot_bundle.sh [output.tar.zst]
# Then (owner decision — firmware is proprietary, private repo only):
#   gh release create boot-assets dist/nac-boot-bundle.tar.zst \
#     -R rootedetc/peugeot-nac-emulator --title "Minimal boot assets (private)" \
#     --notes "Owner-provided proprietary firmware subset for the private emulator; do not redistribute."
# Remote:
#   tools/fetch_boot_bundle.sh
#   NAC_RT_ASSETS_STAGED=1 python3 tools/prepare_rt.py
set -eu
cd -- "$(dirname "$0")/.."
ROOT=$(pwd)
OUT=${1:-dist/nac-boot-bundle.tar.zst}
TMP=$(mktemp -d "${TMPDIR:-/tmp}/nac-boot-bundle.XXXXXX")
trap 'rm -rf "$TMP"' EXIT INT TERM

FW=firmware/w4-44.07.33.32
AUTO="$FW/extract/SWL/001315031692686757/Firmware/AUTO"
IMAGES="$FW/emulator/images"
ROOTFS="$FW/unpacked/rootfs-nand/ubifs-root"

need() { [ -e "$1" ] || { echo "missing required asset: $1" >&2; exit 1; }; }
copy() { # src dst
    mkdir -p "$(dirname "$2")"
    cp -L "$1" "$2"
}

need "$IMAGES/rootfs-sd.img"
need "$IMAGES/zImage"
need "$IMAGES/board-rt.dtb"
need "$IMAGES/earlyaudio-dynamic-emmc.cpio"
need "$AUTO/1010110/NAC_B2/OVIP/readwrite-data.tar.gz"
need "$AUTO/Universes/ui-app-data-resource.tar.gz"
need "$ROOTFS/bin/busybox"
need "$ROOTFS/lib/libc-2.18.so"
need "$ROOTFS/lib/libdl-2.18.so"
need "$ROOTFS/usr/lib/libdbus-1.so.3"

# firmware images
for f in rootfs-sd.img zImage board-rt.dtb board-headless.dtb earlyaudio-dynamic-emmc.cpio; do
    [ -e "$IMAGES/$f" ] || continue
    copy "$IMAGES/$f" "$TMP/$IMAGES/$f"
done
# runtime tars (needed by the guest to populate /var and /media)
copy "$AUTO/1010110/NAC_B2/OVIP/readwrite-data.tar.gz" \
     "$TMP/$AUTO/1010110/NAC_B2/OVIP/readwrite-data.tar.gz"
copy "$AUTO/Universes/ui-app-data-resource.tar.gz" \
     "$TMP/$AUTO/Universes/ui-app-data-resource.tar.gz"
# link-time guest libraries + busybox (prepare_rt.py + pack_initrd)
for f in bin/busybox lib/libc-2.18.so lib/libc.so.6 lib/libdl-2.18.so lib/libdl.so.2 usr/lib/libdbus-1.so.3; do
    [ -e "$ROOTFS/$f" ] || continue
    copy "$ROOTFS/$f" "$TMP/$FW/unpacked/rootfs-nand/ubifs-root/$f"
done
# pre-extracted visual assets (so the 800 MB universe tars are not needed)
need "emulator-rt/guest/assets/readwrite-data.tar.gz"
need "emulator-rt/guest/assets/ui-app-data-resource.tar.gz"
for f in factory-welcome.png factory-peugeot-welcome.png; do
    need "emulator-rt/guest/assets/$f"
    copy "emulator-rt/guest/assets/$f" "$TMP/emulator-rt/guest/assets/$f"
done
for d in pixel-ambiance pixel-whd; do
    need "emulator-rt/guest/assets/$d"
    mkdir -p "$TMP/emulator-rt/guest/assets"
    cp -R "emulator-rt/guest/assets/$d" "$TMP/emulator-rt/guest/assets/$d"
done

mkdir -p "$(dirname "$OUT")"
tar -cf - -C "$TMP" . | zstd -3 -T0 -q -f -o "$OUT"
echo "bundle: $OUT"
ls -lh "$OUT"
echo
echo "Upload (owner decision; proprietary firmware, private repo only):"
echo "  gh release create boot-assets '$OUT' -R rootedetc/peugeot-nac-emulator \\"
echo "    --title 'Minimal boot assets (private)' --notes 'Owner-provided firmware subset; private only.'"
echo
echo "Remote:"
echo "  tools/fetch_boot_bundle.sh"
echo "  NAC_RT_ASSETS_STAGED=1 python3 tools/prepare_rt.py"
