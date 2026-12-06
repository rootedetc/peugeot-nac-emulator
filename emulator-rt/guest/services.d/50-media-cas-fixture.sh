#!/bin/sh
# 50-media-cas-fixture.sh - stage the data-only Media CAS device DB.
#
# The Media list rows are read IN-PROCESS: MediaApp loads the shipped
# libAfwMediaAppFrameworkService.so, which opens <mms_rw_dir>/<device>.db
# through libcas-mms.so (notes/re/media-cas-seed-2026-12-06.md §2-§4).  The
# emulator ships no factory media DB and /var/lib/mms is absent from the image
# (mms.conf says mms_rw_dir=/var/lib/mms; /etc/tmpfiles.d creates it on a real
# boot).  This hook copies the fixture built by tools/media_cas_fixture.py to
# that exact path before any Media app launch.  The rows are still produced by
# the shipped reader; this hook only supplies data, it never draws or fakes a
# D-Bus member.
#
# Opt-in.  The rootfs is attached format=raw,snapshot=on, so this write lands
# only in the QEMU overlay; the base rootfs-sd.img is never written.
#
# Env:
#   NAC_RT_MEDIA_CAS_FIXTURE  1 enables (default off)
#   NAC_RT_MEDIA_CAS_DEVICE   device id (default jukebox = local-store case)
#   NAC_RT_MEDIA_CAS_DIR      destination dir (default /var/lib/mms, mms.conf)
#   NAC_RT_MEDIA_CAS_SRC      source DB (default /tmp/nac/assets/media-cas/<id>.db)
#
# Markers:
#   NAC_MEDIA_CAS_FIXTURE_STAGED path=<p> device=<id> bytes=<n> sha256=<hex>
#   NAC_MEDIA_CAS_FIXTURE_MISSING src=<p> device=<id>
#   NAC_MEDIA_CAS_FIXTURE_REFUSED device=<id> reason=invalid_id
#   NAC_MEDIA_CAS_FIXTURE_COPY_FAILED src=<p> dest=<p>
#   NAC_MEDIA_CAS_FIXTURE_WRITER pid=<n>   (only when /usr/bin/mms is running)
[ "${NAC_RT_MEDIA_CAS_FIXTURE:-0}" = "1" ] || return 0

device=${NAC_RT_MEDIA_CAS_DEVICE:-jukebox}
# The settings DB is a different schema version (2) and must never be seeded by
# this path.  Reject anything that is not a plain device id.
case "$device" in
    ''|*[!A-Za-z0-9_.-]*|mms_settings)
        echo "NAC_MEDIA_CAS_FIXTURE_REFUSED device=$device reason=invalid_id"
        return 0
        ;;
esac

dir=${NAC_RT_MEDIA_CAS_DIR:-/var/lib/mms}
src=${NAC_RT_MEDIA_CAS_SRC:-/tmp/nac/assets/media-cas/$device.db}
dest=$dir/$device.db

if [ ! -f "$src" ]; then
    echo "NAC_MEDIA_CAS_FIXTURE_MISSING src=$src device=$device"
    return 0
fi

/bin/mkdir -p "$dir" 2>/dev/null
if ! /bin/cp -f "$src" "$dest" 2>/dev/null; then
    echo "NAC_MEDIA_CAS_FIXTURE_COPY_FAILED src=$src dest=$dest"
    return 0
fi
/bin/busybox chmod 0644 "$dest" 2>/dev/null

# The normal writer is /usr/bin/mms (mms.service, WantedBy=unfocussed.target)
# and its device monitor is masked in this lane.  Report what was actually
# seen instead of assuming the writer cannot clobber the fixture mid-run.
if /bin/busybox pidof mms >/dev/null 2>&1; then
    echo "NAC_MEDIA_CAS_FIXTURE_WRITER pid=$(/bin/busybox pidof mms)"
fi

sz=$(/bin/busybox wc -c <"$dest" 2>/dev/null)
sha=$(/bin/busybox sha256sum "$dest" 2>/dev/null | /bin/busybox cut -d' ' -f1)
echo "NAC_MEDIA_CAS_FIXTURE_STAGED path=$dest device=$device bytes=${sz:-?} sha256=${sha:-?}"
return 0
