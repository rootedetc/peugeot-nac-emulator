#!/bin/sh
# Systemd catch-up: is the STOCK systemd boot finished? (read-only observer)
#
#   /nac-stock/systemd-catchup.sh [deadline-seconds]   (default 900)
#
# Runs inside the stock rootfs (started by stock-sidecar.sh after its
# initramfs-init wait+exec). It polls `systemctl is-system-running`, which
# systemd 204 answers "running" once the initial transaction is done, then
# reports every watched unit and the paths that cannot exist under QEMU.
#
# Budget: the poll loop counts ATTEMPTS, not wall time. Under QEMU/TCG the guest
# clock jumps between boots (the kernel logs "Division by zero" /
# "unsupported boot GPT-freq" in timekeeping_init), so `date +%s` can be
# useless. An attempt costs one systemctl call plus 2 s of sleep.
#
# Read-only: no unit is started, stopped or enabled, no firmware file is
# touched. Every step is non-fatal: a missing systemctl, a missing unit and a
# timeout all become markers. A marker describes THIS disposable snapshot boot.
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export LANG=C LC_ALL=C
systemctl_bin=${NAC_STOCK_SYSTEMCTL:-/usr/bin/systemctl}
deadline=${1:-900}
case "$deadline" in
    '' | *[!0-9]*) deadline=900 ;;
esac
attempts=$((deadline / 2))
[ "$attempts" -lt 1 ] && attempts=1
# These are always sampled, whatever the conf file says: they are the lane's
# own contract (boot progress + gallery of impossible devices).
always_units="ovip-core-ssw-window-manager ovip-core-ssw-display-config \
ovip-sys-hmi-uifwkmasterprocess ovip-sys-hmi-uifwksurfacemanager \
ovip-sys-hmi-uifwkappprocess wayland dbus"
watch_is_active="$always_units"
impossible="/dev/galcore /dev/fb0 /usr/bin/winston /usr/bin/wayland-viv-compositor"

conf=${NAC_STOCK_CONF:-/nac-stock/stock-sidecar.conf}
if [ -r "$conf" ]; then
    . "$conf"
    watch_is_active="$always_units ${NAC_STOCK_WATCH_IS_ACTIVE:-}"
    impossible=${NAC_STOCK_IMPOSSIBLE_PATHS:-$impossible}
else
    echo "NAC_STOCK_CATCHUP_CONF_MISSING ${conf} (built-in defaults used)"
fi

# Busybox cut is guaranteed by the initramfs; fall back to a word split only if
# it somehow is not there.
head_line() {
    if [ -x /bin/busybox ]; then /bin/busybox head -n 1
    else while IFS= read -r line; do printf '%s\n' "$line"; break; done
    fi
}

echo "NAC_STOCK_CATCHUP_BEGIN deadline=${deadline}s attempts=${attempts}" \
     "systemctl=${systemctl_bin}"
if [ -x "$systemctl_bin" ]; then
    echo "NAC_STOCK_CATCHUP_SYSTEMCTL ${systemctl_bin}"
else
    echo "NAC_STOCK_CATCHUP_NOSYSTEMCTL ${systemctl_bin} missing or not executable"
fi

state=unknown
attempt=0
while [ "$attempt" -lt "$attempts" ]; do
    attempt=$((attempt + 1))
    if [ -x "$systemctl_bin" ]; then
        state=$("$systemctl_bin" is-system-running 2>/dev/null </dev/null | head_line)
    fi
    case "$state" in
        running | degraded) break ;;
    esac
    state=unknown
    sleep 2
done
echo "NAC_STOCK_CATCHUP_STATE state=${state} attempts_used=${attempt}" \
     "configured=${attempts}"

# Unit state, one marker per unit (first line only: a broken systemctl cannot
# turn this into an unbounded log).
for unit in $watch_is_active; do
    active=$("$systemctl_bin" is-active "$unit" 2>/dev/null </dev/null | head_line)
    echo "NAC_STOCK_UNIT unit=${unit} active=${active:-unknown} systemd=${state}"
done

for path in $impossible; do
    if [ -e "$path" ]; then
        echo "NAC_STOCK_PATH path=${path} present=1"
    else
        echo "NAC_STOCK_PATH path=${path} present=0"
    fi
done

case "$state" in
    running) echo NAC_STOCK_SYSTEMD_RUNNING ;;
    degraded) echo NAC_STOCK_SYSTEMD_DEGRADED ;;
    *) echo "NAC_STOCK_CATCHUP_TIMEOUT state=${state} attempts=${attempt}" ;;
esac
echo "NAC_STOCK_CATCHUP_DONE state=${state}"
# Never fail the boot: the sidecar treats this script as information.
exit 0
