#!/bin/sh
# Keep both FIFO ends open so SensorFramework's open succeeds and reads block.
set -eu
if [ -e /dev/gyro ] && [ ! -p /dev/gyro ]; then
    echo 'NAC_GYRO_FIFO existing non-FIFO; refusing to replace' >&2
    exit 1
fi
[ -p /dev/gyro ] || mkfifo /dev/gyro
exec 3<>/dev/gyro
while :; do sleep 3600; done
