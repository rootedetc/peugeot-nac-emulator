#!/bin/sh
set -eu
app=/Data/mnt-wt/ovip-core-audio-system-adapter
rct=resource-table-cfg.itz

# The file resource is created by the stock persistence client. Supply its
# RCT on the guest's disposable mount and preserve any existing tables.
for scope in "" /node /defaultData /user /user/1 /shared_public; do
    dir=$app$scope
    if [ ! -d "$dir" ]; then
        mkdir -p "$dir"
        chown stdOVIPuser:stdOVIP "$dir"
    fi
    if [ "$scope" != /user ] && [ ! -e "$dir/$rct" ]; then
        cp /tmp/nac/audio-adapter.itz "$dir/$rct"
        chown stdOVIPuser:stdOVIP "$dir/$rct"
    fi
done
echo "NAC_STOCK_AUDIO_RCT app=${app##*/}"
