#!/bin/sh
set -eu
app=${NAC_AUDIO_RCT_APP_ROOT:-/Data/mnt-wt/ovip-core-audio-system-adapter}
rct_src=${NAC_AUDIO_RCT_SOURCE:-/tmp/nac/audio-adapter.itz}
owner=${NAC_AUDIO_RCT_OWNER:-stdOVIPuser:stdOVIP}
rct=resource-table-cfg.itz

# Never populate the underlying root filesystem if the persistence mount failed.
case $app in
    /Data/mnt-wt/*)
        if ! awk '$2 == "/Data/mnt-wt" { found=1 } END { exit !found }' /proc/mounts; then
            echo 'NAC_STOCK_AUDIO_RCT error=persistence_mount_absent' >&2
            exit 1
        fi
        ;;
esac

# Every scope gets the same table: the row's storage field decides which
# table the client opens, so no scope may be a silent gap. Install with a hard
# link so an existing file or symlink cannot be replaced, including one
# created concurrently by the persistence client.
for scope in "" /node /defaultData /user /user/1 /shared_public; do
    dir=$app$scope
    if [ ! -d "$dir" ]; then
        mkdir -p "$dir"
        chown "$owner" "$dir"
    fi
    if [ -e "$dir/$rct" ] || [ -L "$dir/$rct" ]; then
        echo "NAC_STOCK_AUDIO_RCT_STAGE scope=${scope:-/} state=kept"
        continue
    fi
    tmp=$(mktemp "$dir/.nac-audio-rct.XXXXXX")
    trap 'rm -f "$tmp"' EXIT HUP INT TERM
    cp "$rct_src" "$tmp"
    chmod 644 "$tmp"
    chown "$owner" "$tmp"
    if ln "$tmp" "$dir/$rct"; then
        rm -f "$tmp"
        trap - EXIT HUP INT TERM
        echo "NAC_STOCK_AUDIO_RCT_STAGE scope=${scope:-/} state=created"
    else
        rm -f "$tmp"
        trap - EXIT HUP INT TERM
        if [ -e "$dir/$rct" ] || [ -L "$dir/$rct" ]; then
            echo "NAC_STOCK_AUDIO_RCT_STAGE scope=${scope:-/} state=kept"
        else
            echo "NAC_STOCK_AUDIO_RCT error=install_failed path=$dir/$rct" >&2
            exit 1
        fi
    fi
done
echo "NAC_STOCK_AUDIO_RCT app=${app##*/}"
