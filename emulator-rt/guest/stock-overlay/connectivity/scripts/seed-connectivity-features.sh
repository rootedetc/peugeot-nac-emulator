#!/bin/sh
# seed-connectivity-features.sh --- fail-closed PCL seed for the four
# INTERNET_0006 Connectivity buttons. Draws nothing and edits no shipped
# byte. Uses the real libNacPclSeed.so / pclKeyWriteData path when the
# seeder and persist mount are present; otherwise reports the gap.
#
# Keys (CWifiPersistenceClient readers in InternetApplication):
#   ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000     readCarPlayState
#   ERG_OVIP_EEN_BTEL_AAP_ON_OFF_000      readAndroidAutoAppState
#   ERG_DUZ_BTEL_DIAG_ML_ON_OFF_000       readMirrorLinkState
#   ERG_OVIP_BZ3_BTEL_ATT_DG_INTERNET_000 getInternetBrowserAvailability
#   ERG_OVIP_EHT_BTEL_CONF_WEB_PORTAL_001 getInternetBrowserAvailability
#   ERG_OVIP_D2E_BTEL_ATT_DG_CONF_INTERNET_001 getInternetBrowserAvailability
#
# Markers: NAC_CONNECTIVITY_PCL_*
set -u
APP=${NAC_CONNECTIVITY_PCL_APP:-ovip-sys-conn-internet-app}
SEEDER=${NAC_CONNECTIVITY_PCL_SEEDER:-/tmp/nac/libNacPclSeed.so}
MOUNT=${NAC_CONNECTIVITY_PCL_MOUNT:-/Data/mnt-wt}
SEED_FILE=/tmp/nac-connectivity-pcl-seed.txt
SEED_LOG=/tmp/nac-connectivity-pcl-seed.log

echo "NAC_CONNECTIVITY_PCL_BEGIN app=$APP"

# Boot vcar-seed already wrote these keys before Settings/Drive started.
# Re-running pclInitLibrary()+writes here correlated with Settings/Drive
# status=6/ABRT on 731e5dd0; keep the boot seed and skip the live rewrite.
MARK=${NAC_CONNECTIVITY_PCL_MARK:-/tmp/nac-pcl-seeded-$APP}
if [ -e "$MARK" ]; then
    echo "NAC_CONNECTIVITY_PCL_SKIP reason=already_seeded app=$APP mark=$MARK"
    echo "NAC_CONNECTIVITY_PCL_DONE app=$APP src=$MARK"
    exit 0
fi

if [ ! -d "$MOUNT/$APP" ] && [ ! -d "$MOUNT" ]; then
    echo "NAC_CONNECTIVITY_PCL_SKIP reason=no_persist path=$MOUNT"
    exit 0
fi
if [ ! -r "$SEEDER" ]; then
    echo "NAC_CONNECTIVITY_PCL_SKIP reason=no_seeder path=$SEEDER"
    exit 0
fi

# Prefer the vcar fixture when the virtual-car lane already staged it.
VCAR_TXT=/run/nac-full/vcar/${APP}.txt
if [ -r "$VCAR_TXT" ]; then
    SRC=$VCAR_TXT
else
    cat > "$SEED_FILE" << 'EOF'
ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000	01
ERG_OVIP_EEN_BTEL_AAP_ON_OFF_000	01
ERG_DUZ_BTEL_DIAG_ML_ON_OFF_000	01
ERG_OVIP_BZ3_BTEL_ATT_DG_INTERNET_000	01
ERG_OVIP_EHT_BTEL_CONF_WEB_PORTAL_001	01
ERG_OVIP_D2E_BTEL_ATT_DG_CONF_INTERNET_001	0b01
EOF
    SRC=$SEED_FILE
fi

NAC_PCL_SEED_APP="$APP" NAC_PCL_SEED_FILE="$SRC" NAC_PCL_SEED_READBACK=1 \
    LD_PRELOAD="$SEEDER" /bin/busybox true >"$SEED_LOG" 2>&1 || true
if grep -q "NAC_PCL_SEED_DONE app=$APP" "$SEED_LOG" 2>/dev/null; then
    grep "NAC_PCL_SEED_DONE app=$APP" "$SEED_LOG" | tail -1 |
        sed 's/^/NAC_CONNECTIVITY_PCL_/'
    echo "NAC_CONNECTIVITY_PCL_DONE app=$APP src=$SRC"
else
    echo "NAC_CONNECTIVITY_PCL_SKIP reason=seed_failed app=$APP src=$SRC"
    [ -r "$SEED_LOG" ] && head -20 "$SEED_LOG" | sed 's/^/NAC_CONNECTIVITY_PCL_LOG /'
fi
exit 0
