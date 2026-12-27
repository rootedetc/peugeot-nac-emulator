#!/bin/sh
# carplay-dipo-seed.sh - opt-in CarPlay S3 fixture: seed the DIPO
# availability key through the real PCL client before CarPlayApplication
# starts.
#
# libSystemConfiguration.so scGetFeatureCapValue("DIPO", 0) first reads
# exactly ten bytes from VARIANTS and extracts byte 2 bit 4. Only then
# does libCarPlayAL.so read the one-byte DIPO switch in the same namespace.
# Set only that capability in the disposable CarPlay data fixture.
# It draws nothing, replaces no stock file and changes no shipped byte.  Every
# failure is fail-closed (exit 0, explicit NAC_CARPLAY_DIPO_* marker) so a
# missing fixture cannot block the boot; CarPlayApplication then behaves
# exactly as it does today (availability 0, no D-Bus server).
#
# Env:
#   NAC_CARPLAY_DIPO_APP       PCL app namespace (default: the shipped
#                              pclInitLibrary argument, ovip-sys-conn-carplay)
#   NAC_CARPLAY_DIPO_KEY       resource id (default ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000)
#   NAC_CARPLAY_DIPO_VALUE     one hex byte (default 01; the enabled coding value)
#   NAC_CARPLAY_DIPO_RCT       staged RCT fixture (default /tmp/nac/assets/...)
#   NAC_CARPLAY_DIPO_SEEDER    libNacPclSeed.so (default /tmp/nac/libNacPclSeed.so)
#   NAC_CARPLAY_DIPO_PAS_WAIT  seconds to wait for PAS (default 30)
#   NAC_CARPLAY_DIPO_START_PAS 1 = start the real pers_admin_svc if absent
#
# Markers: NAC_CARPLAY_DIPO_* plus the seeder's NAC_PCL_SEED_* lines.

set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin

APP=${NAC_CARPLAY_DIPO_APP:-ovip-sys-conn-carplay}
KEY=${NAC_CARPLAY_DIPO_KEY:-ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000}
VALUE=${NAC_CARPLAY_DIPO_VALUE:-01}
RCT=${NAC_CARPLAY_DIPO_RCT:-/tmp/nac/assets/rct-factory-carplay-dipo.itz}
SEEDER=${NAC_CARPLAY_DIPO_SEEDER:-/tmp/nac/libNacPclSeed.so}
PAS_WAIT=${NAC_CARPLAY_DIPO_PAS_WAIT:-30}
START_PAS=${NAC_CARPLAY_DIPO_START_PAS:-0}
SEED_FILE=/tmp/nac-carplay-dipo-seed.txt
SEED_LOG=/tmp/nac-carplay-dipo-seed.log
PAS_LOG=/tmp/nac-persadm-carplay-dipo.log

log() {
    echo "NAC_CARPLAY_DIPO_$*"
}

log "BEGIN app=$APP key=$KEY value=$VALUE rct=$RCT"

if [ ! -f "$RCT" ]; then
    log "MISSING what=rct path=$RCT"
    exit 0
fi
if [ ! -f "$SEEDER" ]; then
    log "MISSING what=seeder path=$SEEDER"
    exit 0
fi

# 1. Declare the key in the CarPlay app's per-app RCT.  The PCL client
#    resolves /Data/mnt-wt/<app>/resource-table-cfg.itz (the diagnostic
#    hmi-start.sh stages the same candidate set).  A copy failure is
#    reported, never faked.
copies=0
for root in /Data/mnt-wt /Data/mnt-rd /Data/mnt-c; do
    for sub in "" /node /defaultData /user/1 /shared_public; do
        dir="$root/$APP$sub"
        mkdir -p "$dir" 2>/dev/null || continue
        if cp "$RCT" "$dir/resource-table-cfg.itz" 2>/dev/null; then
            copies=$((copies + 1))
        fi
    done
done
log "RCT_STAGE app=$APP rct=$RCT copies=$copies"
if [ "$copies" -eq 0 ]; then
    log "STOP reason=rct_not_staged"
    exit 0
fi

# 2. PAS must own org.genivi.persistence.admin before pclInitLibrary(); the
#    stock lane does not start it in nac-full-os.target, so opt-in start the
#    real binary via its stock unit (systemd is PID 1 in this lane).
pas_pid=$(pidof pers_admin_svc 2>/dev/null | awk '{print $1}')
if [ -z "$pas_pid" ] && [ "$START_PAS" = "1" ]; then
    if [ -x /usr/bin/systemctl ] &&
       [ "$(cat /proc/1/comm 2>/dev/null)" = "systemd" ]; then
        /usr/bin/systemctl start pas-daemon.service >/tmp/nac-pas-unit.log 2>&1
        log "PAS_START unit=pas-daemon.service rc=$?"
    fi
    pas_pid=$(pidof pers_admin_svc 2>/dev/null | awk '{print $1}')
fi

i=0
pas_up=0
while [ "$i" -lt "$PAS_WAIT" ]; do
    pas_pid=$(pidof pers_admin_svc 2>/dev/null | awk '{print $1}')
    if dbus-send --system --print-reply --reply-timeout=1000 \
           --dest=org.freedesktop.DBus /org/freedesktop/DBus \
           org.freedesktop.DBus.NameHasOwner \
           string:org.genivi.persistence.admin 2>/dev/null |
           grep -q 'boolean true'; then
        pas_up=1
        break
    fi
    i=$((i + 1))
    sleep 1
done
log "PAS wait=${i}s pid=${pas_pid:-none} owned=$pas_up"
if [ "$pas_up" != "1" ]; then
    log "STOP reason=pas_missing wait=${i}s"
    exit 0
fi

# 3. Supply both inputs in one PCL session.
CAP_KEY=ERG_OVIP_LOADING_SETUP_VARIANTS
CAP_VALUE=00001000000000000000
printf '%s\t%s\n' "$CAP_KEY" "$CAP_VALUE" "$KEY" "$VALUE" >"$SEED_FILE" 2>/dev/null || {
    log "STOP reason=seed_file path=$SEED_FILE"
    exit 0
}
log "SEED_BEGIN file=$SEED_FILE"
LD_PRELOAD="$SEEDER" \
    NAC_PCL_SEED_APP="$APP" \
    NAC_PCL_SEED_FILE="$SEED_FILE" \
    NAC_PCL_SEED_READBACK=1 \
    /bin/busybox sleep 2 >"$SEED_LOG" 2>&1
rc=$?
cat "$SEED_LOG"
log "SEED_RC rc=$rc"

if [ "$rc" = 0 ] &&
   grep -Fxq "NAC_PCL_SEED_READ key=$CAP_KEY len=10 hex=$CAP_VALUE" "$SEED_LOG" &&
   grep -Fxq "NAC_PCL_SEED_READ key=$KEY len=1 hex=$VALUE" "$SEED_LOG" &&
   grep -Fxq "NAC_PCL_SEED_DONE app=$APP ok=2 fail=0" "$SEED_LOG"; then
    log "DONE ok=1 app=$APP key=$KEY value=$VALUE"
else
    log "DONE ok=0 app=$APP reason=seed_readback"
fi
exit 0
