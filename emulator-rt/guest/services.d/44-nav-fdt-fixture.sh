#!/bin/sh
# 44-nav-fdt-fixture.sh - stage the factory data tree NavKitApp needs when no
# real device is attached (T-NAV-4, second front).
#
# Why: libNavKit.NDS.so / libConnector.so carry TomTom's emulator message
#   "Ensure working folder is set and emulator-fdt.txt is present in it!
#    No device code! Gonna crash now!"
# With no device attached NavKit reads emulator-fdt.txt from its WORKING FOLDER
# (navkit.service WorkingDirectory= and the tile launcher both use
# /media/datastore_rw/nav/navengine). Nothing in the shipped tree provides that
# file, and the firmware ships no device code, so the fixture is an explicitly
# labelled placeholder (notes/nav-emulator-fdt-2026-11-29.md).
#
# The file is a LABORATORY FIXTURE, not vehicle data. It is staged only when
# NAC_RT_NAV_FDT=1, so no other lane's behaviour changes.
#
# Markers: NAC_FDT_FIXTURE_STAGED path=<p> bytes=<n> sha256=<...>
#          NAC_FDT_FIXTURE_MISSING src=<p>
[ "${NAC_RT_NAV_FDT:-0}" = "1" ] || return 0

dest_dir=${NAC_RT_NAV_FDT_DIR:-/media/datastore_rw/nav/navengine}
src=${NAC_RT_NAV_FDT_SRC:-/tmp/nac/nav/emulator-fdt.txt}
dest="$dest_dir/emulator-fdt.txt"

if [ ! -f "$src" ]; then
    # Tried both known payload locations so a stale payload is visible.
    for cand in /tmp/nac/services.d/emulator-fdt.txt \
                /tmp/nac/emulator-fdt.txt; do
        [ -f "$cand" ] && { src=$cand; break; }
    done
fi
if [ ! -f "$src" ]; then
    echo "NAC_FDT_FIXTURE_MISSING src=$src"
    return 0
fi

# NavKitApp must be able to open it; create the folder if the nav stack has not
# yet (the launcher makes it, this keeps the hook order-independent).
/bin/mkdir -p "$dest_dir" 2>/dev/null
if ! /bin/cp -f "$src" "$dest" 2>/dev/null; then
    echo "NAC_FDT_FIXTURE_COPY_FAILED src=$src dest=$dest"
    return 0
fi
sz=$(/bin/busybox wc -c <"$dest" 2>/dev/null)
sha=$(/bin/busybox sha256sum "$dest" 2>/dev/null | /bin/busybox cut -d' ' -f1)
echo "NAC_FDT_FIXTURE_STAGED path=$dest bytes=${sz:-?} sha256=${sha:-?}"
return 0
