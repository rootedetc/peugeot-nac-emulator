#!/bin/sh
# carplay-wireless-enable.sh — OWNER-GATED Part B write script (DO NOT RUN from this lane).
#
# STATUS: PREPARED, NEVER EXECUTED. It requires an explicit confirm token and is meant to be
# run by the owner on the real unit only, after reviewing the read-only readout
# (/tmp/carplay-wireless-readout-*.json from carplay-wireless-readout.sh).
#
# Usage (on the unit, as root):
#   sh /tmp/carplay-wireless-enable.sh --confirm ENABLE-NATIVE-WIRELESS-CARPLAY
#   sh /tmp/carplay-wireless-enable.sh --revert /tmp/cw-enable-backup-<ts>.json   # exact revert
#
# What it does:
#   1. refuses to run without --confirm ENABLE-NATIVE-WIRELESS-CARPLAY;
#   2. records the CURRENT value of every matrix key to /tmp/cw-enable-backup-<ts>.json
#      (that file is the exact revert snapshot);
#   3. writes ONLY the minimal enabling set via the telecoding/r dbi diag write method
#      (auto-discovered from introspection; candidate signatures tried, result recorded):
#        ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000 = 01   (DIPO / CarPlay-over-Wi-Fi ON — the toggle)
#        ERG_OVIP_FLAG_WIFI                  = 01
#        ERG_OVIP_SSW_TELECODING_FCT_WIFI    = 01
#        ERG_DUU_BTEL_HW_WIFI_000            = 01
#        ERG_DTW_BTEL_CONNECT_WIFI_AP_000    = 01   (AP mode for phone-joins-NAC)
#        ERG_E2R_BTEL_OPTION_WIFI_000        = 01
#        ERG_OVIP_WIFI_USER_ENABLE           = 01
#      value encodings tried: byte:1 / string:01 / uint32:1 (whichever the service accepts);
#   4. restarts wifi.service mdnsd.service oip-pi-dipo.service (runtime only);
#   5. prints the decisive next check: from a phone on the NAC AP,
#      dns-sd -B _carplay-ctrl._tcp local.  (on macOS) and readout again.
#
# Revert: --revert <backup.json> writes the recorded values back through the same method and
# restarts the same units. No firmware/QML/shipped bytes are touched at any point.
set -u
CONFIRM_TOKEN="ENABLE-NATIVE-WIRELESS-CARPLAY"
KEYS="ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000 ERG_OVIP_FLAG_WIFI ERG_OVIP_SSW_TELECODING_FCT_WIFI ERG_DUU_BTEL_HW_WIFI_000 ERG_DTW_BTEL_CONNECT_WIFI_AP_000 ERG_E2R_BTEL_OPTION_WIFI_000 ERG_OVIP_WIFI_USER_ENABLE"
DB="dbus-send --system --print-reply --reply-timeout=5000"
TMP=$(mktemp -d /tmp/cwen.XXXXXX 2>/dev/null || { TMP=/tmp/cwen.$$; mkdir -p "$TMP"; })

die() { echo "carplay-wireless-enable: $*" >&2; exit 1; }

mode=""
case "${1:-}" in
  --confirm) [ "${2:-}" = "$CONFIRM_TOKEN" ] || die "missing/wrong confirm token (expected: $CONFIRM_TOKEN)"; mode=write ;;
  --revert)  [ -n "${2:-}" ] && [ -f "$2" ] || die "--revert needs the backup file from a previous run"; mode=revert ;;
  *) die "refusing to run without explicit confirmation. Usage: $0 --confirm $CONFIRM_TOKEN | $0 --revert <backup.json>" ;;
esac

# discover read+write methods on telecoding (fallback rdbi)
pickre() { grep -o '<method name="[^"]*"' "$1" 2>/dev/null | sed 's/<method name="//;s/"//' | grep -i -E 'read|data|key' | head -1; }
pickwr() { grep -o '<method name="[^"]*"' "$1" 2>/dev/null | sed 's/<method name="//;s/"//' | grep -i -E 'write|data|key' | head -1; }
$DB --dest=org.ovip.diag.service.telecoding / org.freedesktop.DBus.Introspectable.Introspect > "$TMP/tel.xml" 2>&1
$DB --dest=org.ovip.diag.service.rdbi / org.freedesktop.DBus.Introspectable.Introspect > "$TMP/rdbi.xml" 2>&1
WM=$(pickwr "$TMP/tel.xml"); [ -n "$WM" ] || WM=$(pickwr "$TMP/rdbi.xml")
RM=$(pickre "$TMP/tel.xml"); [ -n "$RM" ] || RM=$(pickre "$TMP/rdbi.xml")
[ -n "$WM" ] || die "no write method discovered via introspection — use the official diag tool/HMI instead; NOT proceeding"
WI=$(grep -o '<interface name="[^"]*"' "$TMP/tel.xml" 2>/dev/null | sed 's/<interface name="//;s/"//' | head -1)
WD=org.ovip.diag.service.telecoding; WP=/

call_key() { # $1=method $2=key $3=value-or-empty -> prints reply or ERROR
    m=$1; key=$2; val=$3
    if [ -n "$val" ]; then
        for args in "string:$key byte:$val" "string:$key string:$val" "string:$key uint32:$val"; do
            # shellcheck disable=SC2086
            out=$($DB --dest="$WD" "$WP" "$WI.$m" $args 2>&1)
            case "$out" in *"Error"*|*"error"*) continue ;; *) printf '%s' "$out" | tr -d '\n'; return 0 ;; esac
        done
    else
        for args in "string:$key" "string:$key uint32:0" "uint32:0 string:$key"; do
            # shellcheck disable=SC2086
            out=$($DB --dest="$WD" "$WP" "$WI.$m" $args 2>&1)
            case "$out" in *"Error"*|*"error"*) continue ;; *) printf '%s' "$out" | tr -d '\n' | sed 's/^[[:space:]]*//'; return 0 ;; esac
        done
    fi
    echo "ERROR: no working signature for $m"
}

if [ "$mode" = write ]; then
    TS=$(date +%Y%m%d-%H%M%S 2>/dev/null || echo 00000000-000000)
    BK=/tmp/cw-enable-backup-$TS.json
    echo "carplay-wireless-enable: recording current values to $BK (this is the revert snapshot)"
    { echo '{'; first=1
      for k in $KEYS; do
          v=""; [ -n "$RM" ] && v=$(call_key "$RM" "$k" "")
          [ $first -eq 0 ] && echo ','; first=0
          printf '  "%s": "%s"' "$k" "$(printf '%s' "$v" | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g' | tr '\n' ' ')"
      done
      echo; echo '}'; } > "$BK"
    echo "carplay-wireless-enable: backup written. If any value shows ERROR, stop and read keys manually from the readout before proceeding."
    for k in $KEYS; do
        if call_key "$WM" "$k" 1 >/dev/null 2>&1; then echo "carplay-wireless-enable: wrote $k = 01"; else echo "carplay-wireless-enable: FAILED to write $k (left unchanged)"; fi
    done
    for u in wifi.service mdnsd.service oip-pi-dipo.service; do systemctl restart "$u" 2>&1 && echo "restarted $u"; done
    echo "carplay-wireless-enable: done. Revert with: $0 --revert $BK"
    echo "Decisive check: from a phone on the NAC AP (macOS): dns-sd -B _carplay-ctrl._tcp local."
else
    echo "carplay-wireless-enable: revert mode — writing back values from $2"
    grep -o '"[^"]*": "[^"]*"' "$2" 2>/dev/null | while IFS=: read -r k v; do
        k=$(echo "$k" | tr -d '" '); v=$(echo "$v" | tr -d '" ')
        case "$v" in ERROR*|"") continue ;; esac
        call_key "$WM" "$k" "$v" >/dev/null 2>&1 && echo "reverted $k" || echo "revert FAILED for $k"
    done
    for u in wifi.service mdnsd.service oip-pi-dipo.service; do systemctl restart "$u" 2>&1; done
    echo "carplay-wireless-enable: revert done."
fi
