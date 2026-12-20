#!/bin/sh
set -eu
app=/Data/mnt-wt/ovip-core-audio-system-adapter
rct=resource-table-cfg.itz

# Never populate the underlying root filesystem if the persistence mount failed.
if ! awk '$2 == "/Data/mnt-wt" { found=1 } END { exit !found }' /proc/mounts; then
    echo 'NAC_STOCK_AUDIO_RCT error=persistence_mount_absent' >&2
    exit 1
fi

# Install with a hard link so an existing file or symlink cannot be replaced,
# including one created concurrently by the persistence client.
for scope in "" /node /defaultData /user /user/1 /shared_public; do
    dir=$app$scope
    if [ ! -d "$dir" ]; then
        mkdir -p "$dir"
        chown stdOVIPuser:stdOVIP "$dir"
    fi
    if [ "$scope" != /user ] && [ ! -e "$dir/$rct" ] && [ ! -L "$dir/$rct" ]; then
        tmp=$(mktemp "$dir/.nac-audio-rct.XXXXXX")
        trap 'rm -f "$tmp"' EXIT HUP INT TERM
        cp /tmp/nac/audio-adapter.itz "$tmp"
        chmod 644 "$tmp"
        chown stdOVIPuser:stdOVIP "$tmp"
        if ! ln "$tmp" "$dir/$rct"; then
            if [ ! -e "$dir/$rct" ] && [ ! -L "$dir/$rct" ]; then
                echo "NAC_STOCK_AUDIO_RCT error=install_failed path=$dir/$rct" >&2
                exit 1
            fi
        fi
        rm -f "$tmp"
        trap - EXIT HUP INT TERM
    fi
done
echo "NAC_STOCK_AUDIO_RCT app=${app##*/}"
