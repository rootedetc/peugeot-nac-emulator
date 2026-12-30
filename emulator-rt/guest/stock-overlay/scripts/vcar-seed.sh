#!/bin/sh
set -eu
# Restrict writes to the disposable persist medium attached by the launcher.
#
# The stock mount unit consumes /dev/persist (the udev alias of the medium), and
# in this lane nac-vuc-persist.service is what mounts it on /Data/mnt-wt. The
# unit that runs this script is ordered After=nac-vuc-persist.service, but
# `After=` is only ordering: a degraded lane (no mkfs.ext4, NAC_STOCK_VUC_PERSIST
# =0) or a medium that enumerates late leaves the mount table empty at this
# point. A single check used to convert that race into a permanent skip -- the
# 2026-12-18 slot-2 log printed VCAR_CALIBRATION_SKIPPED_no_snapshot_mount while
# the boot was still bringing the medium up -- so the readiness check below is
# bounded, records how long it waited, and only then skips.
MOUNTS=${NAC_VCAR_MOUNTS:-/proc/mounts}
MOUNT_POINT=${NAC_VCAR_MOUNT_POINT:-/Data/mnt-wt}
SEED_DIR=${NAC_VCAR_SEED_DIR:-/run/nac-full/vcar}
WAIT=${NAC_VCAR_MNT_WAIT_S:-60}
PRELOAD=${NAC_VCAR_PCL_PRELOAD:-/tmp/nac/libNacPclSeed.so}
PROBE=${NAC_VCAR_PCL_PROBE:-}

# mnt_wt_source -- print the device mounted on $MOUNT_POINT, nothing when absent.
# Accept every name the persist medium has had in this lane: the udev alias, the
# kernel sdX/mmcblk name, a /dev/disk/by-* symlink (what udev hands the shipped
# mount unit) and the LABEL= form. A tmpfs, overlay or other filesystem on that
# path is not the persist medium, and an empty mount point stays distinct from an
# absent one: calibration never writes to /Data when it cannot land on the medium.
mnt_wt_source() {
    awk -v p="$MOUNT_POINT" '
        $2 == p &&
        ($1 ~ /^\/dev\/(persist|sd[a-z]+[0-9]*|mmcblk[0-9]+p[0-9]+|disk\/by-[^\/]+\/[^\/]+)$/ ||
         $1 == "LABEL=persist") {print $1; found=1; exit}
        END {exit !found}' "$MOUNTS" 2>/dev/null
}

waited=0
mnt_src=$(mnt_wt_source || :)
while [ -z "$mnt_src" ] && [ "$waited" -lt "$WAIT" ]; do
    sleep 1
    waited=$((waited + 1))
    mnt_src=$(mnt_wt_source || :)
done
if [ -z "$mnt_src" ]; then
    echo "VCAR_MNT_WT_ABSENT path=$MOUNT_POINT mounts=$MOUNTS waited=${waited}s"
    echo VCAR_CALIBRATION_SKIPPED_no_snapshot_mount
    exit 0
fi
echo "VCAR_MNT_WT_READY path=$MOUNT_POINT source=$mnt_src waited=${waited}s"

if [ ! -d "$SEED_DIR" ]; then
    echo "VCAR_SEED_NONE dir=$SEED_DIR"
    exit 0
fi
cd "$SEED_DIR"
# An unexpanded glob stays literal; refuse to copy "*.itz" instead of failing
# the unit halfway through a namespace list.
set -- *.txt
if [ ! -e "$1" ]; then
    echo "VCAR_SEED_NONE dir=$SEED_DIR"
    exit 0
fi
for file in *.txt; do
    app=${file%.txt}
    # These three consumers are masked for the entire HOME-only boot.
    if [ -e /run/nac-full/fast-cold ]; then
        case "$app" in
            ovip-sys-conn-internet-app|ovip-sys-veh-drive-app|ovip-sys-veh-climate) continue ;;
        esac
    fi
    dir=$MOUNT_POINT/$app
    table=$dir/resource-table-cfg.itz

    # A write error on the medium (read-only, ENOSPC, a mount that went away)
    # used to abort the unit under `set -e`: the remaining namespaces were never
    # seeded and nothing on the console said why. Name the namespace and the
    # step, then go on with the others.
    if ! mkdir -p "$dir"; then
        echo "VCAR_SEED_FAIL app=$app step=mkdir path=$dir"
        continue
    fi
    if [ -e "$table" ]; then
        echo "VCAR_SKIP existing_table=$table"
        continue
    fi
    if ! cp "$app.itz" "$table"; then
        echo "VCAR_SEED_FAIL app=$app step=copy path=$table"
        continue
    fi
    seeded=1
    for sub in node defaultData user/1 shared_public; do
        target=$dir/$sub/resource-table-cfg.itz
        if ! mkdir -p "$dir/$sub"; then
            echo "VCAR_SEED_FAIL app=$app step=mkdir path=$dir/$sub"
            seeded=0
            continue
        fi
        if [ ! -e "$target" ] && ! cp "$app.itz" "$target"; then
            echo "VCAR_SEED_FAIL app=$app step=copy path=$target"
            seeded=0
        fi
    done
    if [ "$seeded" = 0 ]; then
        continue
    fi
    echo "VCAR_SEED app=$app"
    seed_ok=0
    if [ -n "$PROBE" ] && [ -x "$PROBE" ]; then
        if NAC_PCL_SEED_APP="$app" NAC_PCL_SEED_FILE="$PWD/$file" NAC_PCL_SEED_READBACK=1 \
            "$PROBE"; then
            seed_ok=1
        else
            echo "VCAR_SEED_FAIL app=$app step=readback path=$PROBE"
        fi
    elif [ -r "$PRELOAD" ]; then
        # The preload constructor completes writes, readback and deinit
        # before BusyBox starts its applet.
        if NAC_PCL_SEED_APP="$app" NAC_PCL_SEED_FILE="$PWD/$file" NAC_PCL_SEED_READBACK=1 \
            LD_PRELOAD="$PRELOAD" /bin/busybox true; then
            seed_ok=1
        else
            echo "VCAR_SEED_FAIL app=$app step=readback path=$PRELOAD"
        fi
    else
        # The tables are on the medium, but no readback probe ran: print the gap
        # instead of letting the unit die before the remaining namespaces.
        echo "VCAR_PCL_PROBE_UNAVAILABLE app=$app preload=$PRELOAD"
    fi
    # Late connectivity seeding must not pclInitLibrary() again after Settings
    # and Drive are already running. Record a successful boot seed so that
    # later helper can skip the live rewrite.
    if [ "$seed_ok" = 1 ]; then
        mark_dir=${NAC_VCAR_SEED_MARK_DIR:-/tmp}
        : > "$mark_dir/nac-pcl-seeded-$app" 2>/dev/null || true
    fi
done
