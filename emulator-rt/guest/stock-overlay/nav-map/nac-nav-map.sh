#!/bin/sh
# RAM-only read-only mount helper for an owner-supplied Navigation map image.
#
# Resolves the read-only USB/SCSI ext4 medium by volume label (default
# NAC_OWNER_NAV), mounts it with `-o ro,noload` at /run/owner-nav (writable
# tmpfs; /mnt lives on the read-only stock rootfs), verifies the
# container inventory + manifest SHA-256, and bind-mounts /run/owner-nav/map
# read-only onto /media/nav/map. Never writes to the owner map image or rootfs.
set -eu

if [ -d /run/nac-full ] && [ -w /dev/console ]; then
    exec >/dev/console 2>&1
fi

LABEL=${NAC_NAV_MAP_LABEL:-NAC_OWNER_NAV}
WAIT=${NAC_NAV_MAP_WAIT:-90}
SHARE=${NAC_NAV_MAP_SHARE:-/run/owner-nav}
TARGET=${NAC_NAV_MAP_TARGET:-/media/nav/map}
MOUNTS=${NAC_NAV_MAP_MOUNTS:-/proc/mounts}
CONFIG_STOCK=${NAC_NAV_MAP_CONFIG_STOCK:-/etc/navkit/deauville-genkit-config.xml}
CONFIG_LIVE=${NAC_NAV_MAP_CONFIG_LIVE:-/media/datastore_rw/nav/navengine/etc/deauville-genkit-config.xml}
PLACEHOLDER=272ca8426f698ca28802bb75016c3d081460e9ee87581d87444ed75ea3070203

fail() {
    printf '%s\n' "NAC_OWNER_MAP_REFUSED reason=$1"
    exit 1
}

# Read the ext4 superblock magic (0xEF53 at +1080) and 16-byte label (+1144)
# using /sbin/blkid when available (util-linux in W4 rootfs), falling back to
# hexdump/od + dd (no external tools required).
ext4_label() {
    if command -v hexdump >/dev/null 2>&1; then
        _magic=$(dd if="$1" bs=1 skip=1080 count=2 2>/dev/null \
            | hexdump -ve '1/1 "%02x"' 2>/dev/null)
    else
        _magic=$(dd if="$1" bs=1 skip=1080 count=2 2>/dev/null \
            | od -An -tx1 2>/dev/null | tr -d ' \n')
    fi
    [ "$_magic" = "53ef" ] || return 1
    dd if="$1" bs=1 skip=1144 count=16 2>/dev/null | tr -d '\000'
}

resolve_device() {
    DEV_PATH=
    if [ -x /sbin/blkid ]; then
        _blk=$(/sbin/blkid -L "$LABEL" 2>/dev/null | head -n 1 || true)
        if [ -n "$_blk" ] && [ -b "$_blk" ]; then
            DEV_PATH=$_blk
            return 0
        fi
    fi
    for _dev in /dev/sd? /dev/sd?? /dev/mmcblk?p?; do
        [ -b "$_dev" ] || continue
        if [ "$(ext4_label "$_dev" 2>/dev/null || true)" = "$LABEL" ]; then
            DEV_PATH=$_dev
            return 0
        fi
    done
    return 1
}

echo "NAC_OWNER_MAP_BEGIN label=$LABEL target=$TARGET ro=1"

# Ensure the storage/filesystem modules are loaded (best-effort if built-in).
for _mod in sd_mod usb-storage ext4; do
    modprobe "$_mod" 2>/dev/null || true
done

# Check live mount boundaries before mounting anything over /media/nav/map.
media_root=$(dirname "$(dirname "$TARGET")")
awk -v m="$media_root" '$2 == m && $3 == "tmpfs" { ok = 1 } END { exit !ok }' "$MOUNTS" ||
    fail media_not_tmpfs

nav_root=$(dirname "$TARGET")
if awk -v p="$nav_root" '$2 == p || index($2, p "/") == 1 { found = 1 } END { exit !found }' "$MOUNTS"; then
    fail nav_already_mounted
fi

for _proc in NavKitApp GenKit NavigationApp; do
    if pidof "$_proc" >/dev/null 2>&1; then
        fail nav_already_running
    fi
done

# Verify shipped GenKit config points map_base_path at /media/nav/map.
[ -f "$CONFIG_STOCK" ] || fail missing_config
if [ -f "$CONFIG_LIVE" ]; then
    cmp -s "$CONFIG_LIVE" "$CONFIG_STOCK" || fail config_mismatch
fi
grep -Eq 'name="map_base_path"[[:space:]]+value="/media/nav/map"' "$CONFIG_STOCK" ||
    fail invalid_map_base

# Wait bounded for the labeled block device to enumerate.
i=0
while ! resolve_device; do
    [ "$i" -lt "$WAIT" ] || break
    sleep 1
    i=$((i + 1))
done
if [ -z "${DEV_PATH:-}" ] || [ ! -b "$DEV_PATH" ]; then
    _seen=$(ls /dev/sd? /dev/sd?? /dev/mmcblk?p? 2>/dev/null | tr '\n' ',' || true)
    echo "NAC_OWNER_MAP_DIAG waited=${i}s devs=${_seen:-none}"
    fail missing_device
fi

mkdir -p "$SHARE" || fail mkdir_share_failed
if ! awk -v p="$SHARE" '$2 == p { found = 1 } END { exit !found }' "$MOUNTS"; then
    mount -t ext4 -o ro,noload "$DEV_PATH" "$SHARE" 2>/dev/null || fail mount_failed
fi
awk -v p="$SHARE" '$2 == p && $4 ~ /(^|,)ro(,|$)/ { ok = 1 } END { exit !ok }' "$MOUNTS" ||
    fail share_not_read_only

map_dir=$SHARE/map
[ -d "$map_dir" ] && [ ! -L "$map_dir" ] || fail missing_map

# Reject placeholder PSA.NKS; when PSA.NKS is absent (TomTom map updates omit
# it because it ships in SWL nav-app-data-resource), accept either the real
# TomTom DATA/ROOT.NDS layout or a legacy top-level ROOT.NDS plus a non-empty
# PRODUCT.NDS inside the map tree. Emit an honest diagnostic because TomTom NDS
# building blocks carry non-NULL encryptionKeyId values requiring PSA.NKS.
if [ -s "$map_dir/PSA.NKS" ]; then
    _sum=$(sha256sum "$map_dir/PSA.NKS" 2>/dev/null) || fail container_unreadable
    [ "${_sum%% *}" != "$PLACEHOLDER" ] || fail placeholder_container
else
    root_db=
    if [ -f "$map_dir/ROOT.NDS" ] && [ -s "$map_dir/ROOT.NDS" ] && [ ! -L "$map_dir/ROOT.NDS" ]; then
        root_db=$map_dir/ROOT.NDS
    elif [ -f "$map_dir/DATA/ROOT.NDS" ] && [ -s "$map_dir/DATA/ROOT.NDS" ] && [ ! -L "$map_dir/DATA/ROOT.NDS" ]; then
        root_db=$map_dir/DATA/ROOT.NDS
    fi
    [ -n "$root_db" ] || fail missing_container
    _prod=$(find "$map_dir" -type f -iname PRODUCT.NDS -size +0c -print 2>/dev/null | head -n 1) ||
        fail container_unreadable
    [ -n "$_prod" ] || fail missing_container
    _links=
    if command -v stat >/dev/null 2>&1; then
        _links=$(stat -c %h "$root_db" 2>/dev/null || true)
    fi
    echo "NAC_OWNER_MAP_DIAG nks=absent root=$root_db hardlinks=${_links:-unknown}"
fi

# Verify manifest SHA-256: explicit NAC_NAV_MAP_MANIFEST wins; otherwise prefer
# the fast sentinel manifest (avoids hashing 5+ GiB under ARM TCG), falling
# back to owner-nav.sha256.
manifest=${NAC_NAV_MAP_MANIFEST:-}
if [ -z "$manifest" ]; then
    if [ -s "$SHARE/owner-map-sentinel.sha256" ]; then
        manifest=$SHARE/owner-map-sentinel.sha256
    elif [ -s "$SHARE/owner-nav.sha256" ]; then
        manifest=$SHARE/owner-nav.sha256
    else
        fail missing_manifest
    fi
fi
[ -s "$manifest" ] || fail missing_manifest
(cd "$SHARE" && sha256sum -c "$manifest" >/dev/null 2>&1) || fail hash_mismatch
manifest_sum=$(sha256sum "$manifest" 2>/dev/null) || fail missing_manifest

mkdir -p "$TARGET" "$nav_root/mapupdates" || fail invalid_target
mount --bind "$map_dir" "$TARGET" 2>/dev/null || fail bind_failed
if ! mount -o remount,bind,ro "$TARGET" 2>/dev/null ||
   ! awk -v p="$TARGET" '$2 == p && $4 ~ /(^|,)ro(,|$)/ { ok = 1 } END { exit !ok }' "$MOUNTS"; then
    umount "$TARGET" 2>/dev/null || fail unbind_failed
    fail bind_not_read_only
fi

printf '%s\n' "NAC_OWNER_MAP_READY target=$TARGET ro=1 source=$DEV_PATH label=$LABEL manifest=$manifest manifest_sha256=${manifest_sum%% *}"
