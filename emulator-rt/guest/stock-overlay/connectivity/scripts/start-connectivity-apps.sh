#!/bin/sh
# start-connectivity-apps.sh --- start the shipped connectivity apps
# through systemd once the master, display and mock providers are up.
#
# A target wants link starts this unit even when the optional broker app
# queue is disabled. It is ordered After=nac-broker.service and waits for
# both org.ovip.uifwk and com.ovip.uifwk.internalApplicationService before
# starting Phone, Internet and CarPlay through their normal systemd units.
# These names establish HMI readiness. AFW drives application startup from
# the stock lifecycle, which needs the virtual VUC UserOn input independently
# of this launcher. CarPlay also needs the shipped app's DIPO availability gate.
set -u
export DBUS_SYSTEM_BUS_ADDRESS=${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}
DBUSSEND=${NAC_CONNECTIVITY_DBUSSEND:-/usr/bin/dbus-send}
SYSTEMCTL=${NAC_CONNECTIVITY_SYSTEMCTL:-/usr/bin/systemctl}
WAIT=${NAC_CONNECTIVITY_APPS_WAIT:-240}
MASTER_NAME=org.ovip.uifwk
UIFWK_NAME=com.ovip.uifwk.internalApplicationService

owned() {
    "$DBUSSEND" --system --print-reply --reply-timeout=2000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner "string:$1" 2>/dev/null |
        grep -q 'boolean true'
}

echo "NAC_CONNECTIVITY_APPS_BEGIN prohibit=$([ -e /run/prohibit_service_start ] && echo 1 || echo 0)"
n=0
master_up=0
uifwk_up=0
while [ "$n" -lt "$WAIT" ]; do
    master_up=$(owned "$MASTER_NAME" && echo 1 || echo 0)
    uifwk_up=$(owned "$UIFWK_NAME" && echo 1 || echo 0)
    if [ "$master_up" = 1 ] && [ "$uifwk_up" = 1 ]; then
        break
    fi
    n=$((n + 1))
    sleep 1
done
echo "NAC_CONNECTIVITY_APPS_READY wait=${n}s master=$master_up uifwk=$uifwk_up"
if [ "$master_up" != 1 ] || [ "$uifwk_up" != 1 ]; then
    echo "NAC_CONNECTIVITY_APPS_SKIP reason=hmi_not_ready master=$master_up uifwk=$uifwk_up"
    echo "NAC_CONNECTIVITY_APPS_END"
    exit 0
fi
# PCL seed first so InternetApplication reads the Connectivity capability
# keys before INTERNET_0006 binds features.*.available / .enabled.
# seed-connectivity-features.sh skips the live rewrite when boot vcar-seed
# already wrote the keys.
if [ -x /run/nac-full/seed-connectivity-features.sh ] ||
   [ -f /run/nac-full/seed-connectivity-features.sh ]; then
    /bin/sh /run/nac-full/seed-connectivity-features.sh || true
fi
# Start one unit at a time. Launching MirrorLink, the browser and both
# Android Auto units together with Phone/Internet/CarPlay stalled Settings
# and Drive on the 731e5dd0 full-app boots.
STAGGER=${NAC_CONNECTIVITY_APPS_STAGGER_S:-1}
first=1
for unit in \
    ovip-sys-conn-phone-app.service \
    ovip-sys-conn-internet-app.service \
    ovip-sys-conn-carplayapplication.service \
    oip-pi-mirrorlink.service \
    ovip-sys-mirrorlink.service \
    ovip-sys-brw-webbrowser.service \
    oip-pi-androidauto.service \
    ovip-sys-connsrv-androidauto.service; do
    if [ "$first" = 1 ]; then
        first=0
    elif [ "$STAGGER" != 0 ]; then
        sleep "$STAGGER"
    fi
    if "$SYSTEMCTL" --no-block start "$unit"; then
        echo "NAC_CONNECTIVITY_APPS start=ok unit=$unit"
    else
        echo "NAC_CONNECTIVITY_APPS start=fail unit=$unit"
    fi
done
echo "NAC_CONNECTIVITY_APPS_END"
exit 0
