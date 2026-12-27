#!/bin/sh
# datetimedisp-seed.sh - opt-in B3 fixture: seed the stock status-line
# DateTimeDisp key through the real PCL client before the HMI master starts.
#
# Why this file exists (W26/W27 reconciled, notes/re/statusline-datetimedisp-
# reconcile-2026-12-06.md): the shipped master's CSettingsManager ctor does
#
#   CPersistence::CKey("ERG_DSN_BTEL_DATE_TIME_DISP_000")
#     -> CKey::load(bool&) -> pclKeyReadData(...)
#     -> SharedMemoryManager::setDateTimeDisp(bool)
#     -> SettingsSharedMemory::setDateTimeDisp(bool)
#
# and uifwk::InternalAppImpl::isDateTimeDisp() (the TimeGroup availability
# gate) reads that shared-memory byte.  On the car the byte originates in the
# SSW telecoding/Coding registry; the emulator artifacts ship the registry and
# the factory default (00) but no /Data persistency partition.  This script is
# the DATA FIXTURE: a valid RCT declaration for the master's PCL namespace plus
# one 1-byte value written with the shipped pclKeyWriteData(), exactly the way
# the factory/dealer telecoding path would materialise it.
#
# It draws nothing, replaces no stock file and changes no shipped byte.  Every
# failure is fail-closed (exit 0, explicit NAC_DATETIMEDISP_* marker) so a
# missing fixture cannot block the boot; the master then behaves exactly as it
# does today (availability 0, clock hidden).
#
# Env:
#   NAC_DATETIMEDISP_APP       PCL app namespace (default: the master unit)
#   NAC_DATETIMEDISP_KEY       resource id (default ERG_DSN_BTEL_DATE_TIME_DISP_000)
#   NAC_DATETIMEDISP_VALUE     one hex byte (default 01; any nonzero = display on)
#   NAC_DATETIMEDISP_RCT       staged RCT fixture (default /tmp/nac/assets/...)
#   NAC_DATETIMEDISP_SEEDER    libNacPclSeed.so (default /tmp/nac/libNacPclSeed.so)
#   NAC_DATETIMEDISP_PAS_WAIT  seconds to wait for PAS (default 30)
#   NAC_DATETIMEDISP_START_PAS 1 = start the real pers_admin_svc if absent
#   NAC_DATETIMEDISP_TEMP      1 = also seed the outside-temperature display
#                              enable key (ERG_OVIP_AD4_BTEL_T_EXT_000=01).
#                              The master CExtTemperature state machine loads
#                              that CKey before it can report AVAILABLE; the
#                              real car gets it from the same factory/dealer
#                              telecoding data, not from our mock sensor plane.
#
# Markers: NAC_DATETIMEDISP_* plus the seeder's NAC_PCL_SEED_* lines.

set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin

APP=${NAC_DATETIMEDISP_APP:-ovip-sys-hmi-uifwkmasterprocess}
KEY=${NAC_DATETIMEDISP_KEY:-ERG_DSN_BTEL_DATE_TIME_DISP_000}
VALUE=${NAC_DATETIMEDISP_VALUE:-01}
RCT=${NAC_DATETIMEDISP_RCT:-/tmp/nac/assets/rct-master-datetimedisp.itz}
SEEDER=${NAC_DATETIMEDISP_SEEDER:-/tmp/nac/libNacPclSeed.so}
PAS_WAIT=${NAC_DATETIMEDISP_PAS_WAIT:-30}
START_PAS=${NAC_DATETIMEDISP_START_PAS:-0}
TEMP=${NAC_DATETIMEDISP_TEMP:-0}
TEMP_KEY=${NAC_DATETIMEDISP_TEMP_KEY:-ERG_OVIP_AD4_BTEL_T_EXT_000}
TEMP_VALUE=${NAC_DATETIMEDISP_TEMP_VALUE:-01}
SEED_FILE=/tmp/nac-datetimedisp-seed.txt
SEED_LOG=/tmp/nac-datetimedisp-seed.log
PAS_LOG=/tmp/nac-persadm-datetimedisp.log

log() {
    echo "NAC_DATETIMEDISP_$*"
}

log "BEGIN app=$APP key=$KEY value=$VALUE temp=$TEMP rct=$RCT"
if [ "$TEMP" = "1" ]; then
    log "TEMP_KEY key=$TEMP_KEY value=$TEMP_VALUE"
fi

if [ ! -f "$RCT" ]; then
    log "MISSING what=rct path=$RCT"
    exit 0
fi
if [ ! -f "$SEEDER" ]; then
    log "MISSING what=seeder path=$SEEDER"
    exit 0
fi

# 1. Wait for /Data/mnt-wt to be mounted and writable before staging the RCT.
wt_wait=0
while [ "$wt_wait" -lt 15 ] && [ ! -w /Data/mnt-wt ]; do
    wt_wait=$((wt_wait + 1))
    sleep 1
done
log "MNT_WT wait=${wt_wait}s writable=$([ -w /Data/mnt-wt ] && echo 1 || echo 0)"

stage_rct() {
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
}

stage_rct
if [ "$copies" -eq 0 ]; then
    log "STOP reason=rct_not_staged"
    exit 0
fi

# 2. PAS must own org.genivi.persistence.admin before pclInitLibrary(); the
#    stock lane does not start it in nac-full-os.target, so opt-in start the
#    real binary.  Prefer the stock unit when systemd is PID 1; the diagnostic
#    lane has no systemd and falls back to the same shipped binary directly.
pas_pid=$(pidof pers_admin_svc 2>/dev/null | awk '{print $1}')
if [ -z "$pas_pid" ] && [ "$START_PAS" = "1" ]; then
    if [ -x /usr/bin/systemctl ] &&
       [ "$(cat /proc/1/comm 2>/dev/null)" = "systemd" ]; then
        /usr/bin/systemctl start pas-daemon.service >/tmp/nac-pas-unit.log 2>&1
        log "PAS_START unit=pas-daemon.service rc=$?"
    fi
    pas_pid=$(pidof pers_admin_svc 2>/dev/null | awk '{print $1}')
    if [ -z "$pas_pid" ] && [ -x /usr/bin/pers_admin_svc ]; then
        /usr/bin/pers_admin_svc >"$PAS_LOG" 2>&1 &
        log "PAS_START direct=pers_admin_svc pid=$!"
    fi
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

# 3. Write the one-byte keys with the real PCL API (libNacPclSeed constructor:
#    pclInitLibrary(app,0) -> pclKeyWriteData(0,key,0,0,buf,1)).
#    Use a bounded retry loop to avoid intermittent PAS/mnt-wt readiness races.
{
    printf '%s\t%s\n' "$KEY" "$VALUE"
    if [ "$TEMP" = "1" ]; then
        printf '%s\t%s\n' "$TEMP_KEY" "$TEMP_VALUE"
    fi
} >"$SEED_FILE" 2>/dev/null || {
    log "STOP reason=seed_file path=$SEED_FILE"
    exit 0
}
log "SEED_BEGIN file=$SEED_FILE"
SEED_RETRIES=${NAC_DATETIMEDISP_RETRIES:-5}
attempt=1
seed_ok=0
while [ "$attempt" -le "$SEED_RETRIES" ]; do
    if [ "$attempt" -gt 1 ]; then
        sleep 2
        stage_rct
    fi
    LD_PRELOAD="$SEEDER" \
        NAC_PCL_SEED_APP="$APP" \
        NAC_PCL_SEED_FILE="$SEED_FILE" \
        NAC_PCL_SEED_READBACK=1 \
        /bin/busybox sleep 2 >"$SEED_LOG" 2>&1
    rc=$?
    cat "$SEED_LOG"
    log "SEED_RC attempt=$attempt rc=$rc"

    ok=1
    grep -q "NAC_PCL_SEED_READ key=$KEY .*hex=$VALUE" "$SEED_LOG" || ok=0
    if [ "$TEMP" = "1" ]; then
        grep -q "NAC_PCL_SEED_READ key=$TEMP_KEY .*hex=$TEMP_VALUE" "$SEED_LOG" || ok=0
    fi
    if grep -Eq "NAC_PCL_SEED_DONE app=$APP ok=[1-9][0-9]* fail=0" "$SEED_LOG" &&
       [ "$ok" = "1" ]; then
        seed_ok=1
        break
    fi
    attempt=$((attempt + 1))
done
if [ "$seed_ok" = "1" ]; then
    log "DONE ok=1 app=$APP key=$KEY value=$VALUE temp=$TEMP attempts=$attempt"
else
    log "DONE ok=0 app=$APP reason=seed_readback attempts=$SEED_RETRIES"
fi
exit 0
