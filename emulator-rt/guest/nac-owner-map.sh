#!/bin/sh
# Manual pre-launch step for the disposable snapshot guest.
set -eu

fail() {
    printf '%s\n' "NAC_OWNER_MAP_ERROR $*" >&2
    exit 1
}

[ "$#" -eq 2 ] || fail 'usage: nac-owner-map.sh /mnt/owner-nav /path/to/owner-nav.sha256'
share=$1
manifest=$2
target=/media/nav/map
config=/media/datastore_rw/nav/navengine/etc/deauville-genkit-config.xml
placeholder=272ca8426f698ca28802bb75016c3d081460e9ee87581d87444ed75ea3070203

[ "$share" = /mnt/owner-nav ] || fail 'expected the dedicated /mnt/owner-nav share'
[ "$(readlink -f "$share")" = "$share" ] || fail 'share path resolves elsewhere'
[ -d "$share/map" ] && [ ! -L "$share/map" ] || fail 'expected an installed map directory'
[ -s "$manifest" ] || fail 'missing SHA-256 manifest'

# Check the live guest mounts. The host launcher must independently use snapshot=on.
awk '$2 == "/media" && $3 == "tmpfs" { ok = 1 } END { exit !ok }' /proc/mounts ||
    fail '/media must be tmpfs'
awk -v path="$share" '$2 == path && $4 ~ /(^|,)ro(,|$)/ { ok = 1 } END { exit !ok }' /proc/mounts ||
    fail 'owner share must be mounted read-only'
if awk '$2 == "/media/nav" || index($2, "/media/nav/") == 1 { found = 1 }
        END { exit !found }' /proc/mounts; then
    fail 'existing /media/nav mount or submount'
fi
[ -d "$target" ] && [ "$(readlink -f "$target")" = "$target" ] ||
    fail 'expected the real placeholder staging directory'
[ -f "$config" ] && cmp -s "$config" /etc/navkit/deauville-genkit-config.xml ||
    fail 'staged GenKit configuration differs from stock or is missing'
grep -Eq 'name="map_base_path"[[:space:]]+value="/media/nav/map"' "$config" ||
    fail 'stock GenKit configuration does not point at the bind target'

for process in NavKitApp GenKit NavigationApp; do
    if pidof "$process" >/dev/null 2>&1; then
        fail "$process already running"
    fi
done

# Require positive evidence of a non-placeholder candidate. This is an
# inventory check. The shipped engine decides schema and product compatibility.
map="$share/map"
if [ -s "$map/PSA.NKS" ]; then
    checksum=$(sha256sum "$map/PSA.NKS")
    [ "${checksum%% *}" != "$placeholder" ] || fail 'PSA.NKS is the firmware placeholder'
else
    root=$(find "$map" -type f -iname ROOT.NDS -size +0c -print)
    product=$(find "$map" -type f -iname PRODUCT.NDS -size +0c -print)
    [ -n "$root" ] && [ -n "$product" ] || fail 'missing PSA.NKS or ROOT.NDS and PRODUCT.NDS'
fi

manifest=$(readlink -f "$manifest")
(cd "$share" && sha256sum -c "$manifest" >/dev/null) || fail 'owner map manifest mismatch'
manifest_checksum=$(sha256sum "$manifest")

mount --bind "$map" "$target" || fail 'bind failed'
if ! mount -o remount,bind,ro "$target" ||
   ! awk -v path="$target" '$2 == path && $4 ~ /(^|,)ro(,|$)/ { ok = 1 } END { exit !ok }' /proc/mounts; then
    umount "$target" || fail 'read-only verification failed and unmount failed'
    fail 'read-only verification failed'
fi

printf '%s\n' "NAC_OWNER_MAP_READY target=$target ro=1 manifest_sha256=${manifest_checksum%% *}"
