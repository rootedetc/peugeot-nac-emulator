#!/bin/sh
# 99-app-diag.sh - opt-in (NAC_RT_APP_DIAG=1) live diagnostics for the
# Apps/Nav show path: the master's factory-fallback app strings, the app's
# D-Bus object inventory and the app's own log tail.
#
# Why: RE shows HMIMaster::notifyAlive() only starts the LUC app when
# mRequestedAppId (loaded from persistence, factory fallback otherwise)
# contains the app's unit string. PCL cannot load persistence here (no factory
# RCT data), so this dump reads the two static QString fallbacks directly from
# the live master process and inventories what the stalled Internet app does
# expose on D-Bus, to decide the next stock call.
[ "${NAC_RT_APP_DIAG:-0}" = "1" ] || return 0
(
    i=0
    while [ "$i" -lt 120 ]; do
        dbus-send --system --print-reply --reply-timeout=1000 \
            --dest=org.freedesktop.DBus /org/freedesktop/DBus \
            org.freedesktop.DBus.NameHasOwner \
            string:com.ovip.hmi.internet.InternetDataService 2>/dev/null |
            grep -q 'boolean true' && break
        i=$((i+1)); sleep 2
    done
    sleep "${NAC_RT_APP_DIAG_DELAY:-8}"
    mp=$(pidof UIFwkMasterProcess)
    ap=$(pidof InternetApplication)
    echo "NAC_APP_DIAG_BEGIN master=$mp app=$ap"
    # BusyBox 1.21 od has neither -A nor -t: `od -x` prints 16-bit words in
    # host (little-endian) order, so 4 bytes b0..b3 appear as "b1b0 b3b2".
    le32() {  # addr -> decimal
        set -- $(dd if=/proc/$mp/mem bs=1 skip="$1" count=4 2>/dev/null |
                od -x)
        [ $# -ge 2 ] || { echo ""; return; }
        echo $((0x$2$1))
    }
    hexstr() {  # addr len -> hex bytes (re-ordered little-endian words)
        set -- $(dd if=/proc/$mp/mem bs=1 skip="$1" count="$2" 2>/dev/null |
                od -x)
        out=""
        for w in "$@"; do
            out="$out$(printf '%s' "$w" | cut -c3-4)$(printf '%s' "$w" | cut -c1-2)"
        done
        printf '%s' "$out"
    }
    if [ -n "$mp" ] && [ -r /proc/$mp/maps ]; then
        base=$(awk '/libHMIMasterLib\.so/{print $1; exit}' /proc/$mp/maps |
               cut -d- -f1)
        echo "NAC_APP_DIAG_MASTER_LIB base=$base"
        if [ -n "$base" ]; then
            # readLastUserContext factory fallback QString object (vaddr
            # 0x377f2a9c, lib load delta 0x37720000) and fallbackLUC's
            # factory app id (0x377f2a94).
            for pair in "0xd2a9c first" "0xd2a94 second"; do
                set -- $pair
                off=$1; tag=$2
                addr=$((0x$base + off))
                dptr=$(le32 "$addr")
                echo "NAC_APP_DIAG_FALLBACK tag=$tag addr=$addr ptr=$dptr"
                case "$dptr" in
                    ''|0|4294967295) continue ;;
                esac
                ref=$(le32 "$dptr")
                size=$(le32 "$((dptr + 4))")
                echo "NAC_APP_DIAG_QSTRING tag=$tag ref=$ref size=$size"
                if [ -n "$size" ] && [ "$size" -lt 256 ]; then
                    hex=$(hexstr "$((dptr + 8))" "$((size * 2))")
                    echo "NAC_APP_DIAG_QSTRING_HEX tag=$tag hex=$hex"
                    txt=$(printf '%s' "$hex" | xxd -r -p 2>/dev/null |
                          iconv -f UTF-16LE -t UTF-8 2>/dev/null || true)
                    echo "NAC_APP_DIAG_QSTRING_TEXT tag=$tag text=$txt"
                fi
            done
        fi
    else
        echo "NAC_APP_DIAG_MASTER unreadable"
    fi
    echo "NAC_APP_DIAG_NAMES"
    dbus-send --system --print-reply --dest=org.freedesktop.DBus \
        /org/freedesktop/DBus org.freedesktop.DBus.ListNames 2>/dev/null |
        grep -o 'string "[^"]*"' | tr -d '"' | sed 's/^string //' |
        while read -r n; do
            [ -n "$ap" ] || continue
            o=$(dbus-send --system --print-reply --reply-timeout=500 \
                --dest=org.freedesktop.DBus /org/freedesktop/DBus \
                org.freedesktop.DBus.GetConnectionUnixProcessID \
                "string:$n" 2>/dev/null | grep -o '[0-9][0-9]*' | tail -1)
            [ "$o" = "$ap" ] && echo "NAC_APP_DIAG_APP_NAME $n"
        done
    echo "NAC_APP_DIAG_TREES"
    for n in $(dbus-send --system --print-reply --dest=org.freedesktop.DBus \
            /org/freedesktop/DBus org.freedesktop.DBus.ListNames 2>/dev/null |
            grep -o 'string "[^"]*"' | tr -d '"' | sed 's/^string //'); do
        [ -n "$ap" ] || continue
        o=$(dbus-send --system --print-reply --reply-timeout=500 \
            --dest=org.freedesktop.DBus /org/freedesktop/DBus \
            org.freedesktop.DBus.GetConnectionUnixProcessID "string:$n" \
            2>/dev/null | grep -o '[0-9][0-9]*' | tail -1)
        [ "$o" = "$ap" ] || continue
        walk=" "
        queue="/"
        depth=0
        while [ -n "$queue" ] && [ "$depth" -lt 4 ]; do
            next=""
            for p in $queue; do
                case "$walk" in *" $p "*) continue ;; esac
                walk="$walk$p "
                xml=$(dbus-send --system --print-reply --reply-timeout=800 \
                    --dest="$n" "$p" \
                    org.freedesktop.DBus.Introspectable.Introspect 2>/dev/null)
                [ -z "$xml" ] && continue
                if echo "$xml" | grep -q 'interface name='; then
                    echo "NAC_APP_DIAG_IFACE name=$n path=$p"
                    echo "$xml" | grep -aE 'interface name=|method name=' |
                        head -30
                fi
                for c in $(echo "$xml" | grep -ao 'node name="[^"]*"' |
                        sed 's/node name="//;s/"//'); do
                    if [ "$p" = "/" ]; then next="$next /$c"; else
                        next="$next $p/$c"; fi
                done
            done
            queue=$next
            depth=$((depth + 1))
        done
    done
    echo "NAC_APP_DIAG_APPLOG"
    tail -40 /tmp/nac-tile-apps/apps.log 2>/dev/null
    echo "NAC_APP_DIAG_END"
) &
