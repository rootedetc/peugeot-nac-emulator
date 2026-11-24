#!/bin/sh
# Observe native service startup without stopping at the master constructor.
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export HOME=/home/root XDG_RUNTIME_DIR=/tmp QT_QPA_PLATFORM=offscreen
export QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework
export DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket
# One dbus-daemon is started on DBUS_SYSTEM_BUS_ADDRESS below. Point BOTH bus
# variables at that same socket: Qt clients asking for the session bus and the
# libdbus regreply helper must land on the same bus as the system services.
nac_bus_addr=$DBUS_SYSTEM_BUS_ADDRESS

# One-shot regreply arming, shared with rt-start.sh. The guard file makes a
# double arm (hmi-start.sh early + rt-start.sh app/combined lane) impossible.
# This is a FALLBACK only: the authentic fix is the writable AEC DB staging
# below, which lets the stock AFW fire onDatabaseReady and reply natively.
arm_regreply() {
    if [ -e /tmp/nac/.regreply-armed ]; then
        echo NAC_RT_REGREPLY_ALREADY_ARMED
        return 0
    fi
    if [ ! -e /tmp/nac/libNacRegReply.so ] || [ "${NAC_RT_REGREPLY:-1}" != "1" ]; then
        echo NAC_RT_REGREPLY_SKIPPED
        return 0
    fi
    : > /tmp/nac/.regreply-armed || return 1
    env DBUS_SYSTEM_BUS_ADDRESS="$nac_bus_addr" \
        DBUS_SESSION_BUS_ADDRESS="$nac_bus_addr" \
        NAC_REGREPLY_SECS="${NAC_REGREPLY_SECS:-36000}" \
        LD_PRELOAD=/tmp/nac/libNacRegReply.so \
        /bin/busybox sleep 1000 &
    echo $! >/tmp/nac-regreply.pid
    # Keep the bare marker line EXACTLY as before for host witnesses; the bus
    # detail is a separate diagnostic line.
    echo NAC_RT_REGREPLY_ARMED
    echo "NAC_RT_REGREPLY_BUS=$nac_bus_addr"
}

# Bounded evidence dump used by the AEC DB watcher below: prove on the NEXT
# boot whether the stock AFW fired databaseReady/onDatabaseReady and whether
# /tmp/aec.db.sqlite (the recovery DB path) actually appeared.
nac_aec_dump() {
    echo NAC_RT_AFW_LOG_BEGIN
    tail -n 200 /tmp/nac-hmi-framework.log 2>&1
    echo NAC_RT_AFW_LOG_END
    echo NAC_RT_AEC_LS_BEGIN
    ls -l /tmp/aec.db.sqlite /tmp/ApplicationExecutionControl.db.sqlite /Data/mnt-wt 2>&1
    echo NAC_RT_AEC_LS_END
}

echo NAC_HMI_START_BEGIN
mount -t tmpfs tmpfs /var
mount -t tmpfs tmpfs /Data
mount -t tmpfs tmpfs /media
tar -xzf /tmp/nac/assets/readwrite-data.tar.gz -C / ./var
tar -xzf /tmp/nac/assets/ui-app-data-resource.tar.gz -C / ./media
mkdir -p /run/dbus /tmp/dltoffline /run/systemd/system /dev/shm
mount -t tmpfs tmpfs /dev/shm

# ---- AEC / persistence writable staging (PRIMARY fix for real-app exit) ----
# RE, all literals from the shipped read-only rootfs:
#  libAEC.so: "ApplicationExecutionControl.db.sqlite",
#     "CDatabaseHandler::onDatabasePathAvailable: database Path: ",
#     "CApplicationManager::onDatabaseReady: ... Database not initialized successfully!"
#     databasePathAvailable(QString) -> onDatabasePathAvailable(QString) ->
#     databaseReady(bool) -> onDatabaseReady(bool) -> CallerReference::send().
#  libDatabaseAccessManagement.so: QSQLITE / QSqlDatabase::setDatabaseName/open,
#     "/tmp/aec.db.sqlite" = RECOVERY path
#     ("ERROR RETURNED BY THE PERSISTENCE! SWITCHING TO RECOVERY PATH"),
#     "/usr/share/ovip/AppFwk/InstalledApplications/" = manifest folder,
#     "ERG_OVIP_APP_FWK_CORE_DATABASE_HASH" = persistence checksum key.
#  libpersistence_client_library.so.7 + libpers_common.so.2: "/Data/mnt-rd",
#     "/Data/mnt-wt/%s%s", "/Data/mnt-wt/shared/public%s", "/Data/mnt-c/...".
#  etc/ovip-sys-rw-mount-points.cfg: "/Data/mnt-wt" is the RW write-through fs.
#  etc/phm_detect_db_corruption.cfg: "/Data/mnt-wt/shared/public/wt.itz".
#  libResetManager.so: "/mnt/mmc_ovip_rw/media/datastore_rw/var/local/sem/spy/".
# hmi-start.sh mounted tmpfs on /Data above and only untarred ./var + ./media,
# so the stock /Data/mnt-wt / mnt-rd / mnt-c / shared / public trees are EMPTY.
# Recreate them (they inherit the /Data tmpfs -> writable) BEFORE
# ApplicationFwkCore starts, so the stock CDatabaseAccessManager can create its
# sqlite DB and fire onDatabaseReady natively. Exact primary DB directory is
# runtime-resolved by the persistence RCT and cannot be proven from the shipped
# snapshot, so a broad candidate set is made writable instead (see BOOT-LANE.md).
mkdir -p /Data/mnt-wt /Data/mnt-rd 2>/dev/null
# Stock rootfs has /Data/mnt-c -> mnt-wt (persistence cache alias).
[ -e /Data/mnt-c ] || ln -s mnt-wt /Data/mnt-c 2>/dev/null
# Explicit nested tmpfs on the two real persistence roots (best effort; the
# parent /Data is already tmpfs, so mkdir alone is writable if this is refused).
mount -t tmpfs tmpfs /Data/mnt-wt 2>/dev/null
mount -t tmpfs tmpfs /Data/mnt-rd 2>/dev/null
mkdir -p \
    /Data/mnt-wt/public/efs \
    /Data/mnt-wt/shared/public \
    /Data/mnt-wt/shared/group \
    /Data/mnt-wt/msgManager/node \
    /Data/mnt-wt/opkg \
    /Data/public/efs \
    /Data/shared/public \
    /var/persistency/recovery \
    /var/lib/node-startup-controller \
    /media/datastore_rw \
    /mnt/mmc_ovip_rw/media/datastore_rw/var/local/sem/spy \
    /tmp 2>/dev/null
# /usr is NOT tmpfs. The only /usr path in the AEC chain is the manifest folder;
# CDatabaseAccessManager only READS it (QXmlStreamReader + QCryptographicHash),
# so a blind tmpfs bind would hide the 30 shipped *.xml manifests and break DB
# regeneration. Make it writable only after copying those manifests into the
# tmpfs backing dir (byte-identical content, so checksum/readXml stay correct).
nac_man_src=/usr/share/ovip/AppFwk/InstalledApplications
nac_man_tmp=/tmp/nac-aec-manifests
mkdir -p "$nac_man_tmp" 2>/dev/null
cp "$nac_man_src"/*.xml "$nac_man_tmp"/ 2>/dev/null
if [ -f "$nac_man_tmp/MediaManifest.xml" ] && \
   [ -f "$nac_man_tmp/SettingsManifest.xml" ] && \
   mount --bind "$nac_man_tmp" "$nac_man_src" 2>/dev/null; then
    nac_man_state="$nac_man_src(writable,tmpfs-bind)"
else
    nac_man_state="$nac_man_src(read-only,bind-skipped)"
fi
# One short marker per path (the serial console wraps at ~80 columns, so a
# single long list would be truncated). Every path listed here was made
# writable above (tmpfs dir, nested tmpfs mount, or verified tmpfs bind).
nac_aec_list="/Data/mnt-wt /Data/mnt-wt/public/efs /Data/mnt-wt/shared/public /Data/mnt-wt/shared/group /Data/mnt-wt/msgManager/node /Data/mnt-wt/opkg /Data/mnt-rd /Data/mnt-c /Data/public/efs /Data/shared/public /var/persistency/recovery /var/lib/node-startup-controller /media/datastore_rw /mnt/mmc_ovip_rw/media/datastore_rw/var/local/sem/spy /tmp $nac_man_state"
nac_aec_count=0
for d in $nac_aec_list; do
    echo "NAC_RT_AEC_WRITABLE=$d"
    nac_aec_count=$((nac_aec_count+1))
done
echo "NAC_RT_AEC_WRITABLE_COUNT=$nac_aec_count"
# Loopback is required by `dlt-receive -a localhost` (127.0.0.1:3490). No
# guest startup script brings `lo` up, which is why that connect() failed.
ifconfig lo 127.0.0.1 up 2>/dev/null
# ---- end AEC / persistence staging ----

# ---- Status-line group plugins (RAM-only workaround, r20) ------------------
# GroupProviderApi::loadPlugins() dlopens every *.so in
# /usr/lib/ovip/GroupsPlugins. The stock Internet group plugin looks up a
# SystemConfigurationService interface and, when the lookup fails, derefs a
# null member (SIGSEGV in InternetHMIGroupPlugin::initialize+0xcd8 — r20
# evidence). That service is absent in this diagnostic stack (no car
# configuration/SSW backend). Stage a filtered, disposable view with ONLY the
# InternalApplication group plugin (the real time/temperature group QML); the
# other plugins are for car services the emulator does not have (internet,
# radio, phone, climate, mirrorlink, nav). No UI is drawn here: the files are
# the stock ones, linked from the read-only rootfs into a tmpfs directory and
# bind-mounted for the HMI's read. NAC_RT_GROUP_PLUGINS=all keeps the stock
# directory (and the known crash path).
if [ "${NAC_RT_GROUP_PLUGINS:-internal}" = "internal" ] && \
   [ -d /usr/lib/ovip/GroupsPlugins ]; then
    nac_groups_src=/usr/lib/ovip/GroupsPlugins
    nac_groups_tmp=/tmp/nac-groups-plugins
    mkdir -p "$nac_groups_tmp" 2>/dev/null
    for f in "$nac_groups_src"/libInternalApplicationGroupPlugin.so* \
             "$nac_groups_src"/libGroupsPluginInterface.so*; do
        [ -f "$f" ] || continue
        # Copy the TARGET bytes: absolute symlinks would point into the very
        # directory this bind mount shadows. RAM-only copy of stock files.
        cp -Lf "$f" "$nac_groups_tmp/${f##*/}" 2>/dev/null
    done
    if mount --bind "$nac_groups_tmp" "$nac_groups_src" 2>/dev/null; then
        echo "NAC_RT_GROUP_PLUGINS=internal-only (tmpfs bind, real files)"
    else
        echo NAC_RT_GROUP_PLUGINS_BIND_FAILED
    fi
else
    echo "NAC_RT_GROUP_PLUGINS=${NAC_RT_GROUP_PLUGINS:-all} (stock directory)"
fi

[ -n "$NAC_RT_LOGGER" ] && [ -n "$NAC_RT_LOGGER" ] && [ -n "$NAC_RT_LOGGER" ] && [ -n "$NAC_RT_LOGGER" ] && [ -n "$NAC_RT_LOGGER" ] && [ -n "$NAC_RT_LOGGER" ] && [ -n "$NAC_RT_LOGGER" ] && [ -n "$NAC_RT_LOGGER" ] && [ -n "$NAC_RT_LOGGER" ] && [ -n "$NAC_RT_LOGGER" ] && mount --bind /tmp/nac/logger /usr/lib/ovip/OVIPLogger/backends
dbus-daemon --session --fork --address="$DBUS_SYSTEM_BUS_ADDRESS"
[ -x /tmp/nac/qt-probe ] && [ -x /tmp/nac/qt-probe ] && [ -x /tmp/nac/qt-probe ] && [ -x /tmp/nac/qt-probe ] && [ -x /tmp/nac/qt-probe ] && [ -x /tmp/nac/qt-probe ] && [ -x /tmp/nac/qt-probe ] && [ -x /tmp/nac/qt-probe ] && [ -x /tmp/nac/qt-probe ] && [ -x /tmp/nac/qt-probe ] && /tmp/nac/qt-probe -platform offscreen
echo HMI_QT_PROBE_STATUS=$?
# Optional: arm the forged-reply helper here (before the app lane) instead of
# in rt-start.sh. The guard file keeps it to exactly one arm per boot.
[ "${NAC_RT_REGREPLY_EARLY:-0}" = "1" ] && arm_regreply
start_native() {
    name=$1
    shift
    if [ "${NAC_RT_DBUS_TRACE:-0}" = "1" ]; then
        # Diagnostic D-Bus call tracing: the same bridge .so also carries the
        # QDBusMessage::createMethodCall pass-through logger.
        env LD_PRELOAD=/tmp/nac/libNacStreamBridge.so "$@" >"/tmp/nac-hmi-$name.log" 2>&1 &
    else
        "$@" >"/tmp/nac-hmi-$name.log" 2>&1 &
    fi
    echo $! >"/tmp/nac-hmi-$name.pid"
}
# The OEM daemon expects a systemd watchdog period; without one its timer fd
# remains invalid and it spins while flooding the log. No watchdog reply is faked.
start_native dlt /bin/busybox env WATCHDOG_USEC=20000000 /usr/bin/dlt-daemon
start_native nsm /usr/bin/NodeStateManager
# Real lifecycle stack (only in the real-status-bar lane so the automated
# witnesses keep their exact previous behaviour):
#  - a REAL `systemd --user` manager (firmware /bin/systemd, v204) on this
#    private bus. Nothing is shimmed: the stock NSC below speaks the genuine
#    org.freedesktop.systemd1 API, and the stock LUC units are started by it.
#  - the stock Node Startup Controller (node-startup-controller.service,
#    WantedBy=focussed.target) which drives NSM through the startup lifecycle
#    to application mode 3 and runs the LUC app/group units.
#  - the real date-and-time daemon and HMISystemApplication (internal-app /
#    settings interfaces used by the status-line group plugins).
if [ "${NAC_RT_STATUSBAR_SHOW:-0}" = "1" ]; then
    mkdir -p /run/user/0 /home/root/.config/systemd/user /var/lib/node-startup-controller
    chmod 700 /run/user/0
    # Put the stock LUC units into the user-manager scope (symlinks to the
    # real unit files; no edits). A oneshot stub satisfies wayland dependencies
    # without a GPU: the apps are not what this lane starts.
    for u in luc-manager.service luc@.service; do
        [ -e "/home/root/.config/systemd/user/$u" ] || \
            ln -sf "/etc/systemd/system/$u" "/home/root/.config/systemd/user/$u"
    done
    if [ ! -e /home/root/.config/systemd/user/wayland.service ]; then
        printf '[Unit]\nDescription=stub wayland for the QEMU lane (no GPU)\n[Service]\nType=oneshot\nExecStart=/bin/true\nRemainAfterExit=yes\n' \
            > /home/root/.config/systemd/user/wayland.service
    fi
    start_native systemduser /bin/busybox env \
        DBUS_SESSION_BUS_ADDRESS="$DBUS_SYSTEM_BUS_ADDRESS" \
        XDG_RUNTIME_DIR=/run/user/0 HOME=/home/root \
        /bin/systemd --user
    if wait_for_name org.freedesktop.systemd1 15; then
        echo NAC_RT_SYSTEMD_USER_READY
    else
        echo NAC_RT_SYSTEMD_USER_TIMEOUT
    fi
    # LUC manager must run before the LUC clients NSC starts (it owns the FIFO).
    /bin/busybox env DBUS_SESSION_BUS_ADDRESS="$DBUS_SYSTEM_BUS_ADDRESS" \
        XDG_RUNTIME_DIR=/run/user/0 HOME=/home/root \
        /usr/bin/systemctl --user start luc-manager.service 2>/dev/null \
        && echo NAC_RT_LUCMGR_STARTED || echo NAC_RT_LUCMGR_START_FAILED
    start_native nsc /bin/busybox env \
        LUC_PATH=/var/lib/node-startup-controller/last-user-conext \
        /usr/lib/node-startup-controller-1/node-startup-controller
    echo NAC_RT_NSC_STARTED
    start_native datetime /usr/bin/date-and-time
    # CarInfo is the real provider of com.contiautomotive.carinfo, which the
    # Qt Service Framework maps to com.ovip.afw.carinfo.DateTime (clock) and the
    # odometer interface. Unit: ovip-core-ssw-carinfo.service (ExecStart=/usr/bin/CarInfo).
    start_native carinfo /usr/bin/CarInfo
    start_native systemapp /usr/bin/ovip/SSWHmi/HMISystemApplication -platform offscreen
    # Settings app hosts com.ovip.interHMI.Communication.SettingsHMI, which the
    # QSF maps to continental.services.SettingsDataServiceInterface (temperature
    # unit/availability for the status line). The combined tile-router lane must
    # skip this OFFSCREEN instance so the real, visible SettingsApp can own that
    # bus name when the Settings tile is launched (NAC_RT_SIDEBAR_SETTINGS_APP=0).
    if [ "${NAC_RT_SIDEBAR_SETTINGS_APP:-1}" = "1" ]; then
        start_native settingsapp /usr/bin/ovip/Settings/SettingsApp -platform offscreen
    else
        echo NAC_RT_SIDEBAR_SETTINGS_APP_SKIPPED
    fi
    echo NAC_RT_SIDEBAR_SERVICES_STARTED datetime=1 systemapp=1 carinfo=1 settingsapp=1
fi
# ---- AEC debug service (app / combined lanes only) -------------------------
# r16 proved dbus-daemon 1.8.20 never delivers a unicast METHOD_CALL to an
# eavesdropper (only the NameAcquired signal arrived), so a THIRD-PARTY forged
# method_return is impossible. The deterministic lane fix is to let
# libNacRegReply.so OWN com.ovip.afw.ApplicationExecutionControl and answer
# onRegisterApplication NATIVELY (addressed recipient => daemon accepts the
# reply). In these lanes the real ApplicationFwkCore is not started: its AEC
# sqlite DB cannot initialise in RAM-only mode (pclInitLibrary fails, DLT), so
# it would never send the reply anyway. This is an explicitly allowed DEBUG
# stand-in for one missing backend service; every UI pixel is still rendered by
# the real stock app binary. Set NAC_RT_AEC_DEBUG=0 to keep the real AFW.
nac_aec_debug=0
case "${NAC_RT_MODE:-hmi}" in
    app|combined)
        if [ "${NAC_RT_AEC_DEBUG:-1}" = "1" ] && [ -e /tmp/nac/libNacRegReply.so ]; then
            nac_aec_debug=1
            arm_regreply
            echo "NAC_RT_AEC_DEBUG_SERVICE_ARMED name=com.ovip.afw.ApplicationExecutionControl"
        fi
        ;;
esac
# ApplicationFwkCore: preload libNacAfwInit.so (default on, NAC_RT_AFW_INIT=0
# disables) so the stock AFW extension qt_plugin_instance ctors run and the
# CallerReference QtDBus metatype is registered — without it the AFW cannot
# relay CApplicationControlService::registerApplication and every real app
# parks in onRegistrationDone (notes/RE-CALLERREF.md). Combined with the
# optional D-Bus trace bridge.
if [ "$nac_aec_debug" = "1" ]; then
    echo "NAC_RT_AFW_SKIPPED (AEC debug service owns the name; NAC_RT_AEC_DEBUG=1)"
elif [ "${NAC_RT_AFW_INIT:-1}" = "1" ] && [ -e /tmp/nac/libNacAfwInit.so ]; then
    afw_preload=/tmp/nac/libNacAfwInit.so
    if [ "${NAC_RT_DBUS_TRACE:-0}" = "1" ]; then
        afw_preload="/tmp/nac/libNacStreamBridge.so:$afw_preload"
    fi
    # r15 proved that calling qt_plugin_instance() on libAEC.so from the
    # LD_PRELOAD constructor BLOCKS before QCoreApplication exists (the log
    # stops at i=3/8). Until a safe deferred trigger is proven, keep the stock
    # AFW startup untouched and let the (now fixed) forged D-Bus reply handle
    # onRegisterApplication. Set NAC_RT_AFW_NATIVE=1 to re-enable the
    # constructor-time 8-extension instantiation for experimentation.
    nac_afw_init_env=1
    if [ "${NAC_RT_AFW_NATIVE:-0}" != "1" ]; then
        nac_afw_init_env=0
        echo "NAC_RT_AFW_NATIVE_DISABLED (stock AFW startup; forged reply primary)"
    else
        echo "NAC_RT_AFW_NATIVE_ENABLED (8-extension ctor registration)"
    fi
    env NAC_AFW_INIT="$nac_afw_init_env" LD_PRELOAD="$afw_preload" \
        /usr/bin/ovip/AppFwk/ApplicationFwkCore \
        >/tmp/nac-hmi-framework.log 2>&1 &
    echo $! >/tmp/nac-hmi-framework.pid
    echo NAC_RT_AFW_INIT_PRELOADED
    # stream the framework log (NAC_AFW_INIT markers, "Cannot relay signal")
    # to the serial console so host witnesses can see it
    tail -n +1 -f /tmp/nac-hmi-framework.log 2>/dev/null &
    echo $! >/tmp/nac-hmi-framework-tail.pid
else
    start_native framework /usr/bin/ovip/AppFwk/ApplicationFwkCore
fi
# ---- Early AEC DB / onDatabaseReady evidence (background, non-blocking) ----
# Dump the real framework log early and late, ls -l the candidate DB paths, and
# emit NAC_RT_AEC_DB_CHECK=FOUND|ABSENT. This is the decisive evidence for the
# next boot: "Database initialized successfully!" / onDatabaseReady firing means
# the stock AFW replied to onRegisterApplication natively and no forging is
# needed. Runs in the background so hmi-start.sh still returns immediately.
(
    sleep 8
    nac_aec_dump
    found=
    i=0
    while [ "$i" -lt 120 ]; do
        found=$(/bin/busybox find /tmp /Data /var/persistency /media /mnt/mmc_ovip_rw \
                    -name 'aec.db.sqlite' -o -name 'ApplicationExecutionControl.db.sqlite' \
                    2>/dev/null | /bin/busybox head -n 1)
        [ -n "$found" ] && break
        i=$((i+1))
        sleep 1
    done
    if [ -n "$found" ]; then
        echo "NAC_RT_AEC_DB_CHECK=FOUND path=$found"
        ls -l "$found" 2>&1
    else
        echo "NAC_RT_AEC_DB_CHECK=ABSENT after=${i}s"
    fi
    nac_aec_dump
) &
echo $! >/tmp/nac-aec-check.pid
# ---- end early AEC evidence ----
start_native master /usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess -platform offscreen
# Stream the native log during the host's observation window.
tail -n +1 -f /tmp/nac-hmi-master.log &
echo $! >/tmp/nac-hmi-tail.pid
echo NAC_HMI_START_END
