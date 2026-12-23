#!/bin/sh
set -eu
app=${NAC_AUDIO_RCT_APP_ROOT:-/Data/mnt-wt/ovip-core-audio-system-adapter}
rct_src=${NAC_AUDIO_RCT_SOURCE:-/tmp/nac/audio-adapter.itz}
owner=${NAC_AUDIO_RCT_OWNER:-stdOVIPuser:stdOVIP}
rct=resource-table-cfg.itz

# Never populate the underlying root filesystem if the persistence mount
# failed. /Data itself is a RAM tmpfs in this lane (prepare.sh), so an absent
# persist medium (for example the --usb-mp3 lane, which cannot attach a second
# usb-storage device) may still hold the disposable table on that tmpfs.
case $app in
    /Data/mnt-wt/*)
        if ! awk '$2 == "/Data/mnt-wt" { found=1 } END { exit !found }' /proc/mounts; then
            if awk '$2 == "/Data" && $3 == "tmpfs" { found=1 } END { exit !found }' /proc/mounts; then
                echo 'NAC_STOCK_AUDIO_RCT_WARN persistence_mount_absent staging_on_tmpfs=1' >&2
                mkdir -p /Data/mnt-wt
            else
                echo 'NAC_STOCK_AUDIO_RCT error=persistence_mount_absent' >&2
                exit 1
            fi
        fi
        ;;
esac

# Every scope gets the same table: the row's storage field decides which
# table the client opens, so no scope may be a silent gap. Create the first
# missing entry once (copy + mode + owner), then hard-link the remaining
# scopes to it: every scope is on the same mounted ext4 persistence medium and
# the stock client only reads the table. This keeps the same inode-preserving
# semantics (an existing file or symlink is never replaced) with a fraction of
# the process spawns under ARM TCG (~2 s per scope before).
created_src=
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
    if [ -n "$created_src" ] && ln "$created_src" "$dir/$rct" 2>/dev/null; then
        echo "NAC_STOCK_AUDIO_RCT_STAGE scope=${scope:-/} state=created"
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
        [ -n "$created_src" ] || created_src=$dir/$rct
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
