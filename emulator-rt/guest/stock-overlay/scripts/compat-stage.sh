#!/bin/sh
# Called by stage.sh with full-rootfs busybox, before the unit tree is bound.
set -u
BB=${BB:-/mnt/root/bin/busybox}
systemd=/run/nac-etc-systemd
sensor=ovip-core-ssw-sensorframework.service
master=ovip-sys-hmi-uifwkmasterprocess.service

# Systemd's later Environment= replaces the previous value. Preserve simple
# existing LD_PRELOAD assignments; refuse unusual syntax rather than clobber it.
add_preload() {
    unit=$1; extra=$2; luc_unit=${3:-}; iio_dir=${4:-}
    previous=
    for conf in "$systemd/$unit" "$systemd/$unit.d"/*.conf; do
        $BB test -f "$conf" || continue
        lines=$($BB grep '^[[:space:]]*Environment=.*LD_PRELOAD=' "$conf" 2>/dev/null || :)
        $BB test -n "$lines" || continue
        value=$($BB printf '%s\n' "$lines" | $BB sed -n 's/^[[:space:]]*Environment=LD_PRELOAD=\([^ "[:space:]]*\)$/\1/p; s/^[[:space:]]*Environment="LD_PRELOAD=\([^ "[:space:]]*\)"$/\1/p' | $BB tail -n 1)
        if ! $BB test -n "$value"; then
            echo "NAC_COMPAT unit=$unit enabled=0 reason=complex-preload"
            return 1
        fi
        previous=$value
    done
    $BB mkdir -p "$systemd/$unit.d" || return 1
    {
        echo '[Service]'
        echo "Environment=LD_PRELOAD=$extra${previous:+:$previous}"
        $BB test -z "$iio_dir" || echo "Environment=IIO_DIR=$iio_dir"
        $BB test -z "$luc_unit" || echo "Environment=LUC_UNIT=$luc_unit"
    } > "$systemd/$unit.d/zzz-nac-compat.conf" || return 1
    echo "NAC_COMPAT unit=$unit enabled=1 preload=$extra"
}

requested() {
    $BB test -e "/nac-full/compat/$1" || return 1
    if ! $BB test -s "/nac-full/helpers/$2"; then
        echo "NAC_COMPAT feature=$1 enabled=0 reason=library-missing library=$2"
        return 1
    fi
    return 0
}

# Respect the final mask tree, including any lane-specific replacements.
if $BB test "$($BB readlink "$systemd/$sensor" 2>/dev/null || :)" = /dev/null; then
    echo 'NAC_COMPAT feature=sensordatatx enabled=0 reason=sensor-masked'
else
    $BB mkdir -p "$systemd/$sensor.d"

    $BB cat > "$systemd/$sensor.d/zzz-nac-sensordatatx.conf" <<'UNIT'
[Service]
TimeoutStartSec=90s
ExecStartPost=/bin/sh /run/nac-full/sensordatatx-wait.sh $MAINPID
UNIT

    if requested gyro libNacGyroSleep.so && add_preload "$sensor" /tmp/nac/libNacGyroSleep.so; then
        $BB cat > "$systemd/nac-gyro-fifo.service" <<'UNIT'
[Unit]
Description=NAC blocking gyro FIFO
DefaultDependencies=no
Before=ovip-core-ssw-sensorframework.service
[Service]
ExecStart=/bin/sh /run/nac-full/gyro-fifo.sh
UNIT
        $BB cat > "$systemd/$sensor.d/zzz-nac-gyro.conf" <<'UNIT'
[Unit]
Requires=nac-gyro-fifo.service
After=nac-gyro-fifo.service
UNIT
    fi
fi

if requested vlow libNacVLowStub.so; then
    # initramfs rootfs cannot be bind-mounted on this kernel. Use the same
    # movable /run tmpfs as the systemd tree and the AirPlay config.
    if $BB test -f /mnt/root/usr/lib/libssw_vlow_plugin.so.1.0.0 &&
       $BB cp /nac-full/helpers/libNacVLowStub.so /run/nac-vlow.so &&
       $BB mount --bind /run/nac-vlow.so /mnt/root/usr/lib/libssw_vlow_plugin.so.1.0.0; then
        echo 'NAC_COMPAT feature=vlow enabled=1'
    else
        echo 'NAC_COMPAT feature=vlow enabled=0 reason=mount-or-file'
    fi
fi

# ExportProtocol owns /dev/fb2. Leave frame dumping off for normal boots.
if requested fb2 libNacFb2Shim.so; then
    add_preload ovip-core-ssw-export-protocol.service /tmp/nac/libNacFb2Shim.so || :
fi

master_preload=
iio_dir=
luc_unit=
if requested luc libNacLucCompat.so; then
    IFS= read -r luc_unit < /nac-full/compat/luc || luc_unit=
    master_preload=/tmp/nac/libNacLucCompat.so
fi
if requested erg libNacErgDefaults.so; then
    master_preload="${master_preload:+$master_preload:}/tmp/nac/libNacErgDefaults.so"
fi
if requested iio libNacIioShim.so; then
    # Keep a provisioned ImageIO store, or use RAM on a read-only stock root.
    if ! $BB test -d /mnt/root/var/lib/nac-iio; then
        iio_dir=/run/nac-iio
        $BB mkdir -p "$iio_dir" || exit 1
    fi
    master_preload="${master_preload:+$master_preload:}/tmp/nac/libNacIioShim.so"
fi
if $BB test -n "$master_preload"; then
    add_preload "$master" "$master_preload" "$luc_unit" "$iio_dir" || :
fi
