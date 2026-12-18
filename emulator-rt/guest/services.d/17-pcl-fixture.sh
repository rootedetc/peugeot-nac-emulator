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
#   NAC_RT_PCL_PROFILE_NAMES=1     B9: declare + write ERG_OVIP_PROFILE_NAME_1..3
#                                  for the Settings unit (labelled fixture)
#
# B9 identity (2026-12-07): the Settings unit is `ovip-sys-hmi-settings`, the
# persistence namespace the shipped SettingsApp initialises; see
# notes/settings-b9-run-2026-12-07.md §2.

[ "${NAC_RT_PCL_FIXTURE:-0}" = "1" ] || { echo NAC_PCL_FIXTURE_SKIPPED; return 0; }

NAC_PCL_SEED=/tmp/nac/libNacPclSeed.so
NAC_PCL_DIR=/tmp/nac/assets
[ -e "$NAC_PCL_SEED" ] || { echo "NAC_PCL_FIXTURE_NO_SEEDER path=$NAC_PCL_SEED"; return 0; }


# The Settings unit is `ovip-sys-hmi-settings` (unit name minus .service),
# the persistence namespace the shipped SettingsApp initialises
# (libSettingsHMILib.so.1.0.0 cfg3b110c… literal at .rodata 0x3787e838) while
# `ovip-sys-hmi-settings-app` occurs nowhere in the shipped rootfs. The legacy
# id is accepted only so an operator's explicit NAC_RT_PCL_FIXTURE_APPS entry
# is not silently ignored; it is logged as a mismatch.
nac_pcl_tag() {
    case "$1" in
        ovip-sys-conn-internet-app)   echo internet ;;
        ovip-sys-hmi-settings)        echo settings ;;
        ovip-sys-hmi-settings-app)    echo settings ;;
        ovip-sys-media-app)           echo media ;;
        ovip-sys-veh-climate)         echo climate ;;
        ovip-sys-veh-drive-app)       echo drive ;;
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
if ! pidof pers_admin_svc >/dev/null 2>&1; then
    echo "NAC_PCL_FIXTURE_NO_PERSADMIN wait=${n}s"
    return 0
fi
echo "NAC_PCL_FIXTURE_PERSADMIN wait=${n}s"

apps=${NAC_RT_PCL_FIXTURE_APPS:-"ovip-sys-conn-internet-app ovip-sys-hmi-settings ovip-sys-media-app ovip-sys-veh-climate"}
for unit in $apps; do
    tag=$(nac_pcl_tag "$unit")
    seed=
    if [ -z "$tag" ]; then
        echo "NAC_PCL_FIXTURE_UNKNOWN_UNIT unit=$unit"
        continue
    fi
    if [ "$unit" = "ovip-sys-hmi-settings-app" ]; then
        # B9 identity: the shipped Settings process uses the unit name; this id
        # lands in a directory the reader never opens (note §2.3).
        echo "NAC_PCL_FIXTURE_UNIT_MISMATCH unit=ovip-sys-hmi-settings-app shipped=ovip-sys-hmi-settings"
    fi
    # ICE-mode (opt-in NAC_RT_PCL_ICE=1): the shipped Drive/Car selector's
    # hybrid-presence and energy telecoding bytes. The key identities are
    # proven from committed material (tools/ice_pcl_fixture.py header;
    # notes/re/ice-mode-config-2026-12-10.md); the byte encoding is NOT in any
    # shipped document, so nothing is written by default: every payload is an
    # explicit operator byte, written through the real PCL client and logged
    # as a fixture read by the seeder (NAC_PCL_SEED_READ).
    if [ "$tag" = "drive" ]; then
        if [ "${NAC_RT_PCL_ICE:-0}" = "1" ]; then
            if [ -n "${NAC_RT_PCL_ICE_HY_PRESENT_BYTE:-}" ] || \
                    [ -n "${NAC_RT_PCL_ICE_TYPE_ENERGIE_BYTE:-}" ]; then
                seed=/tmp/nac-pcl-drive-ice.txt
                {
                    echo "# app: $unit"
                    echo "# EMULATOR FIXTURE, not car data (tools/ice_pcl_fixture.py;"
                    echo "# notes/re/ice-mode-config-2026-12-10.md). Encoding unverified."
                } > "$seed"
                if [ -n "${NAC_RT_PCL_ICE_HY_PRESENT_BYTE:-}" ]; then
                    printf 'ERG_OVIP_DLZ_BTEL_ATT_DG_HY_PRESENT_000\t%02x\n' \
                        "$NAC_RT_PCL_ICE_HY_PRESENT_BYTE" >> "$seed"
                fi
                if [ -n "${NAC_RT_PCL_ICE_TYPE_ENERGIE_BYTE:-}" ]; then
                    printf 'ERG_OVIP_D32_BTEL_TYPE_ENERGIE_000\t%02x\n' \
                        "$NAC_RT_PCL_ICE_TYPE_ENERGIE_BYTE" >> "$seed"
                fi
                echo "NAC_PCL_ICE_SEED unit=$unit file=$seed hy_present=${NAC_RT_PCL_ICE_HY_PRESENT_BYTE:-unset} type_energie=${NAC_RT_PCL_ICE_TYPE_ENERGIE_BYTE:-unset} (EMULATOR FIXTURE, encoding unverified)"
            else
                # Declaration-only run: hmi-start staged the ICE RCT; the
                # seeder has nothing to write and must not run for this unit.
                echo "NAC_PCL_ICE_SEED_SKIP unit=$unit reason=no_operator_bytes"
                continue
            fi
        elif [ "${NAC_RT_PCL_OBC:-0}" = "1" ]; then
            # OBC-mode (opt-in NAC_RT_PCL_OBC=1, W89): fall through to the
            # generic per-tag seed file below (pcl-drive.txt, shipped factory
            # payloads for the OBC keys; tools/pcl_fixture_spec.py
            # DRIVE_OBC_KEYS). hmi-start staged rct-factory-drive.itz.
            echo "NAC_PCL_OBC_SEED unit=$unit file=$NAC_PCL_DIR/pcl-drive.txt (shipped factory payloads)"
        else
            # No Drive telecoding knob set: never seed the Drive unit
            # implicitly. (W89: pcl-drive.txt now exists in the assets, so
            # without this gate every pre-W89 lane that lists the drive unit
            # in NAC_RT_PCL_FIXTURE_APPS would newly seed it.)
            echo "NAC_PCL_FIXTURE_SKIPPED unit=$unit reason=drive_knob_unset"
            continue
        fi
    fi
    # W91 integration: the WiFi HWCAP block intentionally sits AFTER the
    # drive/ICE block (not between the ICE-mode comment and the drive gate).
    # Runtime behavior is identical - nac_pcl_tag gives each unit exactly one
    # tag, so the internet and drive gates are mutually exclusive and this
    # block still runs before the $seed fallback below. The placement keeps
    # the ICE-mode region free of foreign ERG_ keys for
    # tests/test_ice_pcl_fixture.py::test_seeder_writes_only_the_two_ice_keys.
    if [ "$tag" = "internet" ] && [ "${NAC_RT_PCL_WIFI_HWCAP:-0}" = "1" ]; then
        seed=/tmp/nac-pcl-internet-wifi-hwcap.txt
        if [ -f "$NAC_PCL_DIR/pcl-internet.txt" ]; then
            cp "$NAC_PCL_DIR/pcl-internet.txt" "$seed"
        else
            echo "# app: $unit" > "$seed"
        fi
        printf 'ERG_OVIP_LOADING_SETUP_HWCONFIG\t00000100000000000000\n' >> "$seed"
        echo "NAC_PCL_WIFI_HWCAP_SEED unit=$unit file=$seed key=ERG_OVIP_LOADING_SETUP_HWCONFIG val=00000100000000000000"
    fi
    # Knob paths above (ICE drive bytes, settings privacy/profile names) set
    # $seed to their RAM copy; only fall back to the packed per-tag file when
    # no knob path ran. (W89: the old unconditional reassignment made the ICE
    # drive seed file unreachable - NAC_PCL_FIXTURE_NO_FILE - whenever
    # pcl-drive.txt was absent, and would have mis-seeded ICE runs from
    # pcl-drive.txt once that file exists.)
    if [ -z "$seed" ]; then
        seed="$NAC_PCL_DIR/pcl-$tag.txt"
    fi
    if [ ! -f "$seed" ]; then
        echo "NAC_PCL_FIXTURE_NO_FILE unit=$unit path=$seed"
        continue
    fi
    # The staged copy this unit's RCT is written to (hmi-start stages the same
    # file into mnt-wt/mnt-rd/mnt-c + node/defaultData/user/1/shared_public).
    rct=/Data/mnt-wt/$unit/shared_public/resource-table-cfg.itz
    # B9 rows: ERG_OVIP_PROFILE_NAME_1..3 are read by CProfileConfiguration with
    # width 0, i.e. the RCT declaration is the read length, so the rows have to
    # be in the staged RCT before the seeder writes them. hmi-start.sh stages
    # rct-factory-settings-b9.itz (declared on the host by
    # tools/settings_b9_rct_fixture.py) for the Settings unit under this knob;
    # verify it here by reading the staged copy back (read-only), so a staging
    # bug is a marker rather than a silent empty label.
    if [ "$tag" = "settings" ] && [ "${NAC_RT_PCL_PROFILE_NAMES:-0}" = "1" ]; then
        if [ ! -f "$rct" ]; then
            echo "NAC_PCL_FIXTURE_RCT_MISSING path=$rct"
        elif command -v sqlite3 >/dev/null 2>&1; then
            b9_rows=$(sqlite3 "file:$rct?mode=ro" \
                "select count(*) from LocalDB where ResourceID like 'ERG_OVIP_PROFILE_NAME_%';" \
                2>/dev/null)
            b9_resp=$(sqlite3 "file:$rct?mode=ro" \
                "select distinct substr(Data,21,23) from LocalDB where ResourceID like 'ERG_OVIP_PROFILE_NAME_%';" \
                2>/dev/null)
            echo "NAC_PCL_FIXTURE_RCT_UNIT unit=$unit rows=${b9_rows:-0} responsible=${b9_resp:-none}"
            [ "${b9_rows:-0}" = "3" ] || \
                echo "NAC_PCL_FIXTURE_RCT_DECLARE_FAIL path=$rct rows=${b9_rows:-0}"
        elif [ -f /tmp/nac/assets/rct-factory-settings-b9.itz ] && \
                [ -x /bin/busybox ]; then
            # The shipped rootfs has no sqlite3 CLI. The staged copy is still
            # verifiable byte-for-byte against the packed B9 fixture, whose
            # three rows were declared and verified on the host
            # (tools/settings_b9_rct_fixture.py, read back by
            # tools/settings_b9_contract.py and tests.test_settings_b9). An
            # equal sha256 means the RCT the app reads IS that fixture, so the
            # rows are declared; any mismatch stays unverified (fatal).
            staged_sha=$(/bin/busybox sha256sum "$rct" 2>/dev/null \
                | /bin/busybox cut -d' ' -f1)
            source_sha=$(/bin/busybox sha256sum \
                /tmp/nac/assets/rct-factory-settings-b9.itz 2>/dev/null \
                | /bin/busybox cut -d' ' -f1)
            if [ -n "$staged_sha" ] && [ "$staged_sha" = "$source_sha" ]; then
                echo "NAC_PCL_FIXTURE_RCT_UNIT unit=$unit rows=3 responsible=$unit proof=sha256-eq-source sha256=$staged_sha"
            else
                echo "NAC_PCL_FIXTURE_RCT_UNVERIFIED path=$rct reason=sha256-mismatch staged=$staged_sha source=$source_sha"
            fi
        else
            echo "NAC_PCL_FIXTURE_RCT_UNVERIFIED path=$rct reason=no-sqlite3"
        fi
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
        # CSettingsDiagnosis::readPersoModeAvailabilityKey reads a nonzero
        # byte for the Combine Perso entry on SETTINGS_0006. RAM copy only.
        if [ "${NAC_RT_SETTINGS_TOUR:-0}" = 1 ]; then
            printf 'ERG_OVIP_EIO_BTEL_PERSO_CFG_000\t01\n' >> "$seed"
            echo "NAC_PCL_FIXTURE_SETTINGS_TOUR perso=01 (EMULATOR FIXTURE)"
        fi
        echo "NAC_PCL_FIXTURE_PROFILE_NAMES file=$seed (EMULATOR FIXTURE, not car data)"
    fi
    echo "NAC_PCL_FIXTURE_START unit=$unit tag=$tag file=$seed"
    LD_PRELOAD="$NAC_PCL_SEED" \
        NAC_PCL_SEED_APP="$unit" \
        NAC_PCL_SEED_FILE="$seed" \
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
return 0
