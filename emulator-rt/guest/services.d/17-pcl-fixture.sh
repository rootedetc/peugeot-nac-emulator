#!/bin/sh
# 17-pcl-fixture.sh - write the real PCL data a car has on its factory
# persistency partition (data only, no UI).
#
# The emulator ships the factory telecoding document
#   /usr/share/ovip/Si/configurableDefaultData-factory-settings-nac-eu-hd.json_*
# but no /Data partition, so every app's PCL read fails/returns nothing. This
# hook writes the shipped values through the real persistence client API:
#
#   RCT row  : pre-seeded by hmi-start (NAC_RT_SEED_RCT=1 +
#              NAC_RT_SEED_RCT_FACTORY=1 -> rct-factory-<tag>.itz)
#   payload  : libNacPclSeed.so -> pclKeyWriteData(0, key, 0, 0, buf, len)
#
# Files come from tools/pcl_fixture_spec.py, packed under /tmp/nac/assets/.
# Opt-in. Markers: NAC_PCL_FIXTURE_*, NAC_PCL_SEED_*.
#
# Runs two ways: sourced by the boot hook loader (normal), and as a plain script
# from the tile launcher (NAC_TILE_PCL_STACK=1) - hence the final `exit 0`
# guard: `return` outside a sourced file is an error in busybox ash.
#
# Env:
#   NAC_RT_PCL_FIXTURE=1            enable
#   NAC_RT_PCL_FIXTURE_APPS        space-separated units (default: the four
#                                  units the fixtures were generated for;
#                                  climate seeds nothing - it has no factory
#                                  value - but its run proves PCL init/RCT)
#   NAC_RT_PCL_FIXTURE_WAIT        seconds to wait for pers_admin_svc (30)
#   NAC_RT_PCL_PRIVACY_BYTE        optional 0..255 byte for
#                                  ERG_OVIP_PRIVACY_MODE_VALUE (mapping to the
#                                  three Settings choices is UNVERIFIED; no
#                                  default is written)
#   NAC_RT_PCL_PROBE_KEYS          space-separated extra keys the probe below
#                                  checks against the settings RCT and the
#                                  seeder's read-back (default: the three
#                                  profile-name keys)

[ "${NAC_RT_PCL_FIXTURE:-0}" = "1" ] || { echo NAC_PCL_FIXTURE_SKIPPED; return 0; }
# Seeded before the master (hmi-start.sh start_service_hooks 17): no host-derived
# vehicle mock is up yet, which only matters for the late-position mock stack,
# not for writing PCL rows. Mark the position so evidence cannot be misread.
if [ "${NAC_RT_PCL_FIXTURE_PRE_MASTER:-0}" = "1" ]; then
    echo "NAC_PCL_FIXTURE_POSITION early=1 (hook 17 runs before the master)"
    # The RCT files are staged by the same boot hook list, so they are NOT on
    # disk yet at this point: stage them here (idempotent copy of the boot
    # fixture, nothing invented) or the seeder would have no resource table.
    nac_rct_src=/tmp/nac/assets/rct-factory-settings.itz
    if [ -f "$nac_rct_src" ]; then
        for nac_d in /Data/mnt-wt /Data/mnt-rd /Data/mnt-c; do
            for nac_sub in "" /node /defaultData /user/1 /shared_public; do
                mkdir -p "$nac_d/ovip-sys-hmi-settings-app$nac_sub" 2>/dev/null
                cp "$nac_rct_src" \
                    "$nac_d/ovip-sys-hmi-settings-app$nac_sub/resource-table-cfg.itz" 2>/dev/null
            done
        done
        echo "NAC_PCL_FIXTURE_RCT pre_master=1 src=$nac_rct_src (boot fixture, staged early)"
        # Verification with a tool the guest already runs: sqlite stores the
        # row id as TEXT, so the key names appear verbatim in the file and the
        # guest's busybox grep -a reads it as bytes. No new executable: a
        # -nostdlib ARM helper linked here never started (f3-run5/6/7).
        for nac_f in /Data/mnt-wt/ovip-sys-hmi-settings-app/shared_public/resource-table-cfg.itz \
                     /Data/mnt-wt/ovip-sys-hmi-settings-app/resource-table-cfg.itz; do
            [ -f "$nac_f" ] || continue
            nac_hits=$(/bin/busybox grep -a -o -E 'ERG_OVIP_PROFILE_NAME_[123]' "$nac_f" 2>/dev/null | /bin/busybox wc -l)
            nac_sz=$(/bin/busybox wc -c < "$nac_f" 2>/dev/null)
            echo "NAC_RCT_ROWS file=$nac_f bytes=${nac_sz:-0} profile_key_strings=${nac_hits:-0}"
        done
    else
        echo "NAC_PCL_FIXTURE_RCT pre_master=1 src=$nac_rct_src MISSING"
    fi
    # Do not re-seed after the master: the second run would write the same
    # bytes again, and the first run's read-back is the evidence of record.
    export NAC_RT_PCL_FIXTURE_RAN=1
elif [ "${NAC_RT_PCL_FIXTURE_RAN:-0}" = "1" ]; then
    echo NAC_PCL_FIXTURE_ALREADY_SEEDED position=late
    return 0
fi

NAC_PCL_SEED=/tmp/nac/libNacPclSeed.so
NAC_PCL_DIR=/tmp/nac/assets
[ -e "$NAC_PCL_SEED" ] || { echo "NAC_PCL_FIXTURE_NO_SEEDER path=$NAC_PCL_SEED"; return 0; }

nac_pcl_tag() {
    case "$1" in
        ovip-sys-conn-internet-app) echo internet ;;
        ovip-sys-hmi-settings-app)  echo settings ;;
        ovip-sys-media-app)         echo media ;;
        ovip-sys-veh-climate)       echo climate ;;
        *) echo "" ;;
    esac
}

# libpersistence_client_library registers with the persistence administrator;
# without it every pcl* call fails with -36/-1001. app_services() started it
# before the HMI, so this is a short wait, not a dependency.
n=0
wait_max=${NAC_RT_PCL_FIXTURE_WAIT:-30}
while [ "$n" -lt "$wait_max" ]; do
    pidof pers_admin_svc >/dev/null 2>&1 && break
    n=$((n+1))
    sleep 1
done
# NAC_RT_PCL_HOLD_RCT=1 (early order): PAS being absent is NOT fatal. The point
# of that order is the RCT rows - a PCL client that finds no row creates one
# whose 212-byte config is zeroed, and such a row can never be read back. The
# *values* still need PAS, so they are skipped and said so.
hold_rct=0
[ "${NAC_RT_PCL_HOLD_RCT:-0}" = "1" ] && [ "${NAC_RT_PCL_FIXTURE_PRE_MASTER:-0}" = "1" ] && hold_rct=1
if ! pidof pers_admin_svc >/dev/null 2>&1; then
    if [ "$hold_rct" = "1" ]; then
        echo "NAC_PCL_FIXTURE_PERSADMIN_MISSING wait=${n}s hold_rct=1 (rows only, no values)"
    else
        echo "NAC_PCL_FIXTURE_NO_PERSADMIN wait=${n}s"
        return 0
    fi
else
    echo "NAC_PCL_FIXTURE_PERSADMIN wait=${n}s"
fi

apps=${NAC_RT_PCL_FIXTURE_APPS:-"ovip-sys-conn-internet-app ovip-sys-hmi-settings-app ovip-sys-media-app ovip-sys-veh-climate"}
for unit in $apps; do
    tag=$(nac_pcl_tag "$unit")
    if [ -z "$tag" ]; then
        echo "NAC_PCL_FIXTURE_UNKNOWN_UNIT unit=$unit"
        continue
    fi
    seed="$NAC_PCL_DIR/pcl-$tag.txt"
    if [ ! -f "$seed" ]; then
        echo "NAC_PCL_FIXTURE_NO_FILE unit=$unit path=$seed"
        continue
    fi
    # Optional settings privacy byte: appended to a RAM copy only when the
    # operator supplies it (the byte -> radio-button mapping is not proven).
    if [ "$tag" = "settings" ] && [ -n "${NAC_RT_PCL_PRIVACY_BYTE:-}" ]; then
        seed=/tmp/nac-pcl-settings.txt
        cp "$NAC_PCL_DIR/pcl-settings.txt" "$seed" 2>/dev/null
        printf 'ERG_OVIP_PRIVACY_MODE_VALUE\t%s\n' \
            "$NAC_RT_PCL_PRIVACY_BYTE" >> "$seed"
        echo "NAC_PCL_FIXTURE_PRIVACY byte=$NAC_RT_PCL_PRIVACY_BYTE (mapping unverified)"
    fi
    # Optional user-profile names (EMULATOR FIXTURE, not car data): SettingsApp
    # reads ERG_OVIP_PROFILE_NAME_1..3; a car's names are user data and are in
    # no shipped document, so this is opt-in and every value is logged as
    # fixture by the seeder (NAC_PCL_SEED_READ).
    if [ "$tag" = "settings" ] && [ "${NAC_RT_PCL_PROFILE_NAMES:-0}" = "1" ]; then
        seed=/tmp/nac-pcl-settings.txt
        cp "$NAC_PCL_DIR/pcl-settings.txt" "$seed" 2>/dev/null
        if [ -f "$NAC_PCL_DIR/pcl-settings-userprofile.txt" ]; then
            grep -v '^#' "$NAC_PCL_DIR/pcl-settings-userprofile.txt" \
                >> "$seed" 2>/dev/null
        fi
        if [ -n "${NAC_RT_PCL_PRIVACY_BYTE:-}" ]; then
            printf 'ERG_OVIP_PRIVACY_MODE_VALUE\t%s\n' \
                "$NAC_RT_PCL_PRIVACY_BYTE" >> "$seed"
        fi
        echo "NAC_PCL_FIXTURE_PROFILE_NAMES file=$seed (EMULATOR FIXTURE, not car data)"
    fi
    echo "NAC_PCL_FIXTURE_START unit=$unit tag=$tag file=$seed"
    # The reader path, reported per key (default: the profile names). The lister
    # reports RCT membership only; the seeder below reports what the REAL PCL
    # client answers (WRITE / SIZE / READ) for the same keys.
    tags_probe=${NAC_RT_PCL_PROBE_KEYS:-"ERG_OVIP_PROFILE_NAME_1 ERG_OVIP_PROFILE_NAME_2 ERG_OVIP_PROFILE_NAME_3"}
    # A minimal exec probe first: it says whether a dynamic ARM binary started
    # from this hook at all (the full lister needs it; without the probe a
    # "Segmentation fault" cannot be told apart from "instrument never ran").
    if [ -x /tmp/nac/nac-ls-probe.so ]; then
        /tmp/nac/nac-ls-probe.so "/Data/mnt-wt/$unit/shared_public/resource-table-cfg.itz" 2>&1
        echo "NAC_PCL_PROBE_EXEC rc=$?"
    fi
    if [ -x /tmp/nac/nac-rct-ls ]; then
        # The write context's RCT is shared_public (libpers_common GOT:
        # gLinkedSharedPublicWtPath -> /Data/mnt-wt/<app>/shared_public/
        # resource-table-cfg.itz, notes/END-TO-END-STATUS.md); the per-app root
        # file is reported too because the seed copies both.
        for nac_p in "/Data/mnt-wt/$unit/shared_public/resource-table-cfg.itz" \
                     "/Data/mnt-wt/$unit/resource-table-cfg.itz"; do
            [ -f "$nac_p" ] || continue
            echo "NAC_PCL_PROBE_RCT unit=$unit path=$nac_p"
            # shellcheck disable=SC2086
            /tmp/nac/nac-rct-ls "$nac_p" $tags_probe 2>&1
        done
    else
        echo "NAC_PCL_PROBE_NO_TOOL path=/tmp/nac/nac-rct-ls"
    fi
    if [ "$hold_rct" = "1" ]; then
        echo "NAC_PCL_FIXTURE_HOLD_RCT unit=$unit file=$seed (values skipped: no PAS yet)"
        continue
    fi
    LD_PRELOAD="$NAC_PCL_SEED" \
        NAC_PCL_SEED_APP="$unit" \
        NAC_PCL_SEED_FILE="$seed" \
        NAC_PCL_SEED_READ_WIDTH="${NAC_RT_PCL_READ_WIDTH:-0}" \
        /bin/busybox sleep 2 &
    seed_pid=$!
    n=0
    while kill -0 "$seed_pid" 2>/dev/null && [ "$n" -lt 20 ]; do
        n=$((n+1))
        sleep 1
    done
    if kill -0 "$seed_pid" 2>/dev/null; then
        echo "NAC_PCL_FIXTURE_TIMEOUT unit=$unit wait=${n}s"
        kill -9 "$seed_pid" 2>/dev/null
    fi
    wait "$seed_pid" 2>/dev/null
    echo "NAC_PCL_FIXTURE_END unit=$unit"
done
echo "NAC_PCL_FIXTURE_DONE apps=$apps"
( return 0 ) 2>/dev/null || exit 0
