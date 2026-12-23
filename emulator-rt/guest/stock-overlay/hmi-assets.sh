#!/bin/sh
# hmi-assets.sh --- stage the real HMI/status-bar assets for the stock-systemd lane.
#
# The stock unit starts HMIInternalApplication directly, so the diagnostic
# lane's stage_hmi_visual_assets() (rt-start.sh) never runs. Without it the WHD
# status-sidebar QML has no Pixel_hd art and the welcome/ambiance assets are
# missing; the bridge can then attach the real sidebars but they render black.
# This script performs the same copies/bind, only for paths under /media (tmpfs)
# and /tmp/nac; no shipped file is modified.
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export LANG=C LC_ALL=C

echo "NAC_FULLOS_HMI_ASSETS_BEGIN"
# Boot-splash milestone (interactive lanes only; absent on headless runs).
[ -d /run/nac-boot/milestones ] && : > /run/nac-boot/milestones/40-assets 2>/dev/null
[ -d /tmp/nac/assets ] || { echo "NAC_FULLOS_HMI_ASSETS missing=/tmp/nac/assets"; exit 0; }

# The welcome/ambiance images live under ./opt in the rw-data tarball.
# nac-prepare.service (After=: this unit runs after it) already decompressed
# readwrite-data.tar.gz once and left /run/nac-full/rw-data-tar.scope with the
# members it unpacked. Reuse that instead of paying a second gzip+tar pass over
# the same archive under ARM TCG; fall back to a local extraction only when the
# stamp is missing or does not cover ./opt.
rw_data_scope=$(cat /run/nac-full/rw-data-tar.scope 2>/dev/null)
case " $rw_data_scope " in
    *" ./opt "*)
        # Same destination root, same members, same permissions as the local tar.
        echo "NAC_FULLOS_HMI_ASSETS_OPT rc=0 state=reused source=nac-prepare.service"
        ;;
    *)
        /bin/tar -xzf /tmp/nac/assets/readwrite-data.tar.gz -C / ./opt 2>/dev/null
        echo "NAC_FULLOS_HMI_ASSETS_OPT rc=$? state=extracted"
        ;;
esac

welcome_target=/media/datastore/ui/HMIResources/Universes/GM/assets/images/animation/Opel/Welcome_Screen.png
if [ ! -e "$welcome_target" ] && [ -f /tmp/nac/assets/factory-welcome.png ]; then
    mkdir -p "${welcome_target%/*}" 2>/dev/null
    cp /tmp/nac/assets/factory-welcome.png "$welcome_target" 2>/dev/null &&
        echo "NAC_FULLOS_HMI_ASSETS_WELCOME staged=1"
fi

# Stock Pixel-universe staging: the generic asset archive has no Universes tree,
# so MenuPopup_GeneralMenuLogic's ambiance background and COMMON_* tile icons
# need the genuine members copied into the canonical universe locations.
if [ -d /tmp/nac/assets/pixel-ambiance ]; then
    uni=/media/datastore/ui/HMIResources/Universes/Pixel/assets/images/ambiance_1
    qmlp=/media/datastore/ui/HMIApplications/UIFramework/UIFwkApplications/HMIInternalApplication/qml/PP_secondary
    mkdir -p "$uni/common_util" "$uni/PP_secondary" "$qmlp" 2>/dev/null
    cp /tmp/nac/assets/pixel-ambiance/FOND_Utilitaires.png \
        "$uni/common_util/FOND_Utilitaires.png" 2>/dev/null
    cp /tmp/nac/assets/pixel-ambiance/FOND_Utilitaires.png \
        "$uni/trameAbiance_MenuGeneral.png" 2>/dev/null
    cp /tmp/nac/assets/pixel-ambiance/FOND_Utilitaires.png \
        "$uni/trameAbiance_Settings.png" 2>/dev/null
    staged=0
    for image in /tmp/nac/assets/pixel-ambiance/COMMON_*.png; do
        [ -f "$image" ] || continue
        name=${image##*/}
        cp "$image" "$uni/PP_secondary/$name" 2>/dev/null
        cp "$image" "$uni/PP_secondary/${name%.png}" 2>/dev/null
        cp "$image" "$qmlp/$name" 2>/dev/null
        cp "$image" "$qmlp/${name%.png}" 2>/dev/null
        staged=$((staged + 1))
    done
    echo "NAC_FULLOS_HMI_ASSETS_AMBIANCE staged=${staged}"
fi

# Real WHD sidebar/frame art: LWHDScreenUILogicZ5/RWHDScreenUILogicZ5 and the
# HMI_2121 background resolve image://ambiance/FOND_trame_whd and
# statusbar_WHD_*_click from the Pixel_hd universe.
if [ -d /tmp/nac/assets/pixel-whd ]; then
    whd=/media/datastore/ui/HMIResources/Universes/Pixel_hd/assets/images/ambiance_1
    mkdir -p "$whd/PICTOS_tactile" 2>/dev/null
    staged=0
    for image in /tmp/nac/assets/pixel-whd/*.png; do
        [ -f "$image" ] || continue
        cp "$image" "$whd/${image##*/}" 2>/dev/null && staged=$((staged + 1))
    done
    for image in /tmp/nac/assets/pixel-whd/PICTOS_tactile/*.png; do
        [ -f "$image" ] || continue
        cp "$image" "$whd/PICTOS_tactile/${image##*/}" 2>/dev/null && staged=$((staged + 1))
    done
    echo "NAC_FULLOS_HMI_ASSETS_WH_ART staged=${staged}"
fi

# WHD uses the Pixel_hd universe. Keep the original PNGs in guest tmpfs.
if [ -f /run/nac-full/whd-ambiance.tar ]; then
    whd=/media/datastore/ui/HMIResources/Universes/Pixel_hd/assets/images/ambiance_1
    mkdir -p "$whd" || exit 1
    /bin/tar -xf /run/nac-full/whd-ambiance.tar -C "$whd" || exit 1
    count=0
    for app in Apps Phone Climate Drive Media Settings Nav androidAuto carplay; do
        for suffix in "" _click _disable; do
            [ -s "$whd/PP_secondary/COMMON_${app}$suffix.png" ] && count=$((count + 1))
        done
    done
    echo "NAC_WHD_CAROUSEL icons=$count"
    if [ -s "$whd/FOND_trame_whd.png" ] && [ -s "$whd/PICTOS_tactile/0917_Notification_Tiny_vert.png" ]; then
        echo "NAC_WHD_SIDEBAR frame=1 notification_empty=1"
    fi
fi

# Stock welcome QML source binding: point only the Image source at the genuine
# Peugeot artwork (same operation as rt-start.sh --with-display's opt-in).
if [ "${NAC_RT_PEUGEOT_WELCOME:-0}" = 1 ] && [ -f /tmp/nac/assets/factory-peugeot-welcome.png ]; then
    qml=/media/datastore/ui/HMIApplications/UIFramework/UIFwkApplications/HMIInternalApplication/qml/WelcomeScreen/ScreenUILogicZWelcome.qml
    if [ -f "$qml" ] && awk '
        /^    source: ScreenInfo.displayCategory === ScreenInfo.WHD/ {
            print "    source: \"file:///tmp/nac/assets/factory-peugeot-welcome.png\""
            substituting=1; starts++; next
        }
        substituting && /"image:\/\/animation\/"/ { substituting=0; finishes++; next }
        !substituting { print }
        END { if (starts != 1 || finishes != 1) exit 1 }
    ' "$qml" > /tmp/nac-peugeot-welcome.qml 2>/dev/null &&
        mount --bind /tmp/nac-peugeot-welcome.qml "$qml"; then
        echo "NAC_FULLOS_HMI_ASSETS_PEUGEOT_WELCOME bind=1"
    else
        echo "NAC_FULLOS_HMI_ASSETS_PEUGEOT_WELCOME bind=0"
    fi
fi

# Status-line group plugins: GroupProviderApi::loadPlugins() dlopens every
# *.so in /usr/lib/ovip/GroupsPlugins. The stock Internet group plugin derefs a
# null SystemConfigurationService interface when that backend is absent; the
# diagnostic lane filters the directory to the REAL internal time/temperature
# plugin. Do the same with a RAM-only bind mount of stock files (no /usr write).
groups_src=/usr/lib/ovip/GroupsPlugins
groups_tmp=/tmp/nac-groups-plugins
if [ -d "$groups_src" ]; then
    mkdir -p "$groups_tmp" 2>/dev/null
    set -- libInternalApplicationGroupPlugin libGroupsPluginInterface
    groups_mode=internal-only
    case " $(cat /proc/cmdline) " in
        *" nac.statusbar_columns=1 "*)
            set -- "$@" libClimateApplicationGroupPlugin libPhoneApplicationGroupPlugin \
                libHMINavStatusLineExtensionPlugin
            groups_mode=whd-columns
            ;;
    esac
    for plugin do
        staged=0
        for f in "$groups_src/$plugin".so*; do
            [ -f "$f" ] || continue
            if cp -Lf "$f" "$groups_tmp/${f##*/}" 2>/dev/null; then
                staged=1
            fi
        done
        echo "NAC_FULLOS_HMI_ASSETS_GROUP plugin=$plugin staged=$staged"
    done
    if mount --bind "$groups_tmp" "$groups_src" 2>/dev/null; then
        echo "NAC_FULLOS_HMI_ASSETS_GROUPS=$groups_mode"
    else
        echo "NAC_FULLOS_HMI_ASSETS_GROUPS=bind-failed"
    fi
fi

echo "NAC_FULLOS_HMI_ASSETS_DONE"
exit 0
