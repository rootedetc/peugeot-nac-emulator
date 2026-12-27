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
    unit=$1; extra=$2; luc_unit=${3:-}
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
        $BB test -z "$luc_unit" || echo "Environment=LUC_UNIT=$luc_unit"
    } > "$systemd/$unit.d/zzz-nac-compat.conf"
}

$BB mkdir -p "$systemd/$sensor.d"
$BB cat > "$systemd/$sensor.d/zzz-nac-sensordatatx.conf" <<'UNIT'
[Service]
TimeoutStartSec=90s
ExecStartPost=/bin/sh /run/nac-full/sensordatatx-wait.sh $MAINPID
UNIT

if $BB test -e /nac-full/compat/vlow; then
    if $BB test -f /nac-full/helpers/libNacVLowStub.so && $BB test -f /mnt/root/usr/lib/libssw_vlow_plugin.so.1.0.0 &&
       $BB mount --bind /nac-full/helpers/libNacVLowStub.so /mnt/root/usr/lib/libssw_vlow_plugin.so.1.0.0; then
        echo 'NAC_COMPAT feature=vlow enabled=1'
    else
        echo 'NAC_COMPAT feature=vlow enabled=0 reason=mount-or-file'
    fi
fi
if $BB test -e /nac-full/compat/gyro && $BB test -f /nac-full/helpers/libNacGyroSleep.so; then
    if add_preload "$sensor" /tmp/nac/libNacGyroSleep.so; then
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
master_preload=
if $BB test -e /nac-full/compat/luc && $BB test -f /nac-full/helpers/libNacLucCompat.so; then
    master_preload=/tmp/nac/libNacLucCompat.so
fi
if $BB test -e /nac-full/compat/erg && $BB test -f /nac-full/helpers/libNacErgDefaults.so; then
    master_preload="${master_preload:+$master_preload:}/tmp/nac/libNacErgDefaults.so"
fi
if $BB test -n "$master_preload"; then
    luc_unit=
    if $BB test -e /nac-full/compat/luc; then
        IFS= read -r luc_unit < /nac-full/compat/luc || luc_unit=
    fi
    add_preload "$master" "$master_preload" "$luc_unit" || :
fi
