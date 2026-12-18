#!/bin/sh
set -eu
# Restrict writes to the disposable persist medium attached by the launcher.
# The stock mount unit consumes /dev/persist (the udev alias of the medium),
# but accept the underlying node too: --usb-mp3 owns /dev/sda, so the persist
# disk can enumerate as any sdX or as the stock eMMC partition name.
if ! awk '$2=="/Data/mnt-wt" &&
    $1 ~ /^\/dev\/(persist|sd[a-z]+|mmcblk[0-9]+p4)$/ {ok=1}
    END {exit !ok}' /proc/mounts; then
    echo VCAR_CALIBRATION_SKIPPED_no_snapshot_mount
    exit 0
fi
cd /run/nac-full/vcar
for file in *.txt; do
    app=${file%.txt}
    dir=/Data/mnt-wt/$app
    mkdir -p "$dir"
    table=$dir/resource-table-cfg.itz
    if [ -e "$table" ]; then
        echo "VCAR_SKIP existing_table=$table"
        continue
    fi
    cp "$app.itz" "$table"
    for sub in node defaultData user/1 shared_public; do
        mkdir -p "$dir/$sub"
        target="$dir/$sub/resource-table-cfg.itz"
        [ -e "$target" ] || cp "$app.itz" "$target"
    done
    echo "VCAR_SEED app=$app"
    NAC_PCL_SEED_APP="$app" NAC_PCL_SEED_FILE="$PWD/$file" NAC_PCL_SEED_READBACK=1 \
        LD_PRELOAD=/tmp/nac/libNacPclSeed.so /bin/busybox sleep 2
done
