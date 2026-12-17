#!/bin/sh
# Manual pre-launch step for the disposable snapshot guest.
set -eu

fail() {
    printf '%s\n' "NAC_OWNER_MAP_REFUSED reason=$1" >&2
    exit 1
}

[ "$#" -eq 2 ] || fail invalid_arguments
share=$1
manifest=$2
target=/media/nav/map
config=/media/datastore_rw/nav/navengine/etc/deauville-genkit-config.xml
placeholder=272ca8426f698ca28802bb75016c3d081460e9ee87581d87444ed75ea3070203

[ "$share" = /mnt/owner-nav ] || fail invalid_share_path
[ "$(readlink -f "$share" 2>/dev/null)" = "$share" ] || fail invalid_share_path
[ -d "$share/map" ] && [ ! -L "$share/map" ] || fail missing_map
[ -s "$manifest" ] || fail missing_manifest

# Check the live guest mounts. The host launcher must independently use snapshot=on.
awk '$2 == "/media" && $3 == "tmpfs" { ok = 1 } END { exit !ok }' /proc/mounts ||
    fail media_not_tmpfs
awk -v path="$share" '$2 == path && $4 ~ /(^|,)ro(,|$)/ { ok = 1 } END { exit !ok }' /proc/mounts ||
    fail share_not_read_only
if awk '$2 == "/media/nav" || index($2, "/media/nav/") == 1 { found = 1 }
        END { exit !found }' /proc/mounts; then
    fail nav_already_mounted
fi
[ -d "$target" ] && [ "$(readlink -f "$target" 2>/dev/null)" = "$target" ] ||
    fail invalid_target
[ -f "$config" ] && [ -f /etc/navkit/deauville-genkit-config.xml ] || fail missing_config
cmp -s "$config" /etc/navkit/deauville-genkit-config.xml ||
    fail config_mismatch
grep -Eq 'name="map_base_path"[[:space:]]+value="/media/nav/map"' "$config" ||
    fail invalid_map_base

for process in NavKitApp GenKit NavigationApp; do
    if pidof "$process" >/dev/null 2>&1; then
        fail nav_already_running
    fi
done

# Require positive evidence of a non-placeholder candidate. This is an
# inventory check. The shipped engine decides schema and product compatibility.
map="$share/map"
if [ -s "$map/PSA.NKS" ]; then
    checksum=$(sha256sum "$map/PSA.NKS" 2>/dev/null) || fail container_unreadable
    [ "${checksum%% *}" != "$placeholder" ] || fail placeholder_container
else
    # NavKit opens this exact path. DATA subtrees have their own ROOT.NDS
    # files, which cannot substitute for the top-level database.
    root="$map/ROOT.NDS"
    [ -f "$root" ] && [ -s "$root" ] && [ ! -L "$root" ] || fail missing_container
    product=$(find "$map" -type f -iname PRODUCT.NDS -size +0c -print 2>/dev/null) || fail container_unreadable
    [ -n "$product" ] || fail missing_container
fi

manifest=$(readlink -f "$manifest" 2>/dev/null) || fail missing_manifest
(cd "$share" && sha256sum -c "$manifest" >/dev/null 2>&1) || fail hash_mismatch
manifest_checksum=$(sha256sum "$manifest" 2>/dev/null) || fail missing_manifest

mount --bind "$map" "$target" 2>/dev/null || fail bind_failed
if ! mount -o remount,bind,ro "$target" 2>/dev/null ||
   ! awk -v path="$target" '$2 == path && $4 ~ /(^|,)ro(,|$)/ { ok = 1 } END { exit !ok }' /proc/mounts; then
    umount "$target" 2>/dev/null || fail unbind_failed
    fail bind_not_read_only
fi

printf '%s\n' "NAC_OWNER_MAP_READY target=$target ro=1 manifest_sha256=${manifest_checksum%% *}"
