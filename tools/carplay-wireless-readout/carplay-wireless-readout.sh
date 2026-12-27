#!/bin/sh
# carplay-wireless-readout.sh — READ-ONLY native-wireless-CarPlay readout for the NAC Wave 4 unit.
#
# RUN ON THE UNIT (root), e.g.:   sh /tmp/carplay-wireless-readout.sh
# Writes ONE JSON readout to /tmp/carplay-wireless-readout-<timestamp>.json and prints its path.
# NO writes to any config, key, unit or file other than the /tmp readout itself.
#
# What it does:
#   1. introspects org.ovip.diag.service.rdbi, org.ovip.diag.service.telecoding and
#      com.contiautomotive.diagnostic.router (raw XML saved inside the readout) to discover
#      the actual read method/signature;
#   2. reads every key of the enablement matrix via the discovered method (candidate
#      signatures tried in order; per-key error recorded if none works);
#   3. collects systemctl status, ip/ifconfig, lsmod, /dev nodes, D-Bus names;
#   4. dumps /etc/airplay.conf, the wifimgr hostapd shim, /etc/wfd-def.conf and DLT tails
#      (dlt-receive -a) filtered for carplay/wifi/dipo/cinemo/bonjour/airplay + journalctl.
#
# Fallback if rdbi/telecoding introspection or calls fail: the readout still contains the raw
# introspection XML, the D-Bus name list, the file dumps and the DLT tails; read keys manually
# from the diag menu or from persistency files under /Data/mnt-wt (see README.md).
#
# Constraints: read-only, no firmware/QML edits, vehicle_tested stays false until an owner run.
set -u
TS=$(date +%Y%m%d-%H%M%S 2>/dev/null || echo 00000000-000000)
OUT=/tmp/carplay-wireless-readout-$TS.json
TMP=$(mktemp -d /tmp/cwro.XXXXXX 2>/dev/null || { TMP=/tmp/cwro.$TS; mkdir -p "$TMP"; })
trap 'rm -rf "$TMP"' EXIT

DB="dbus-send --system --print-reply --reply-timeout=4000"

# ---- enablement matrix (from notes/carplay-wireless-enablement-2026-11-28.md §2) ----
KEYS="ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000 ERG_OVIP_FLAG_WIFI ERG_OVIP_SSW_TELECODING_FCT_WIFI ERG_DUU_BTEL_HW_WIFI_000 ERG_DTW_BTEL_CONNECT_WIFI_AP_000 ERG_DTU_BTEL_CONNECT_WIFI_CLI_000 ERG_E2R_BTEL_OPTION_WIFI_000 ERG_OVIP_WIFI_USER_ENABLE ERG_OVIP_WIFI_USER_MODE ERG_OVIP_WIFI_AP_NAME ERG_OVIP_OBM_WIFI_AP_CONFIG_SSID ERG_OVIP_OBM_WIFI_AP_CONFIG_PWD ERG_OVIP_CARPLAY_TRUSTED_DEVICE_LIST ERG_OVIP_CARPLAY_TRUSTED_DEVICE_LIST_LDBID ERG_OVIP_APW_BTEL_OPTION_BLUETOOTH_000"

jesc() { printf '%s' "$1" | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g' -e 's/\t/\\t/g' | tr '\n' ' '; }

# collect a command's stdout into a file, return status
run() { "$@" > "$TMP/out" 2>&1; echo $?; }

# ---- 1. D-Bus names + introspection ----
$DB --dest=org.freedesktop.DBus / org.freedesktop.DBus.ListNames > "$TMP/names" 2>&1
for entry in "org.ovip.diag.service.rdbi:rdbi:/" "org.ovip.diag.service.telecoding:telecoding:/" "com.contiautomotive.diagnostic.router:router:/com/contiautomotive/DiagService"; do
    dest=${entry%%:*}; rest=${entry#*:}; name=${rest%%:*}; path=${rest#*:}
    $DB --dest="$dest" "$path" org.freedesktop.DBus.Introspectable.Introspect > "$TMP/introspect-$name.xml" 2>&1
done

# pick the first method whose name looks like a read, per destination
pick_method() { # $1=introspect file ; prints "iface method"
    grep -o '<method name="[^"]*"' "$1" 2>/dev/null | sed 's/<method name="//;s/"//' \
      | grep -i -E 'read|data|key|rdbi' | head -1
}
pick_iface() { grep -o '<interface name="[^"]*"' "$1" 2>/dev/null | sed 's/<interface name="//;s/"//' | head -1; }

# ---- 2. read one key via discovered rdbi/telecoding method; candidate arg shapes ----
read_key() { # $1=key  -> prints "value" or "ERROR: ..."
    key=$1
    for pair in "rdbi:$TMP/introspect-rdbi.xml" "telecoding:$TMP/introspect-telecoding.xml"; do
        name=${pair%%:*}; xml=${pair#*:}
        [ -s "$xml" ] || continue
        m=$(pick_method "$xml"); [ -n "$m" ] || continue
        iface=$(pick_iface "$xml")
        case "$name" in
            rdbi)    dest=org.ovip.diag.service.rdbi; path=/ ;;
            telecoding) dest=org.ovip.diag.service.telecoding; path=/ ;;
        esac
        for args in "string:$key" "string:$key uint32:0" "uint32:0 string:$key" "variant:string:$key" "string:$key string:00000000"; do
            # shellcheck disable=SC2086
            out=$($DB --dest="$dest" "$path" "$iface.$m" $args 2>&1)
            case "$out" in
                *"Error"*|*"error"*) continue ;;
                *) printf '%s' "$out" | tr -d '\n' | sed 's/^[[:space:]]*//'; return 0 ;;
            esac
        done
    done
    echo "ERROR: no working read method/signature discovered (see introspect XML in readout)"
}

# ---- 3. runtime state ----
UNITS="wifi.service csr_powerup.service mdnsd.service oip-pi-dipo.service ovip-sys-conn-carplayapplication.service ovip-core-ssw-diagnosis-rdbi.service"
: > "$TMP/units"
for u in $UNITS; do
    { echo "== $u"; systemctl is-active "$u" 2>&1; systemctl status "$u" --no-pager -n 5 2>&1; } >> "$TMP/units"
done
ip -o link 2>/dev/null > "$TMP/ip" || ifconfig -a > "$TMP/ip" 2>&1
ip -o addr 2>/dev/null >> "$TMP/ip" || true
lsmod 2>/dev/null | grep -E 'unifi|csr|hydra|sdio|hci' > "$TMP/lsmod" || true
ls -l /dev/unifiudi0 /dev/usbotg1 2>&1 > "$TMP/devs"
grep -E 'WIFI.MgrService|cedc|CarPlayQtService|diag.service.rdbi|diagnostic.router|wifiapp' "$TMP/names" > "$TMP/dbusnames" 2>/dev/null || true

# ---- 4. files ----
for f in /etc/airplay.conf /Data/mnt-wt/public/efs/wifi/shim-hostapd.conf /etc/wfd-def.conf /etc/services_mDNS; do
    { echo "== $f"; cat "$f" 2>&1; } >> "$TMP/files"
done
grep -r -a -o -E 'CarPlay/[A-Za-z/]+|Xui/CarPlay/[A-Za-z]+' /etc/airplay.conf 2>/dev/null >> "$TMP/files" || true

# ---- 5. DLT + journal tails ----
timeout 6 dlt-receive -a 127.0.0.1 2>/dev/null | grep -i -E 'carplay|wifi|dipo|cinemo|bonjour|airplay|cedc' | tail -150 > "$TMP/dlt" || true
journalctl --no-pager -n 120 2>/dev/null | grep -i -E 'wifi|mdnsd|dipo|carplay|cedc|csr' | tail -80 > "$TMP/journal" || true

# ---- write the single JSON readout ----
{
  echo '{'
  echo "  \"generated\": \"$TS\", \"host\": \"$(hostname 2>/dev/null || echo nac)\", \"read_only\": true,"
  echo "  \"keys\": {"
  first=1
  for k in $KEYS; do
      v=$(read_key "$k")
      [ $first -eq 0 ] && echo ','
      first=0
      printf '    "%s": "%s"' "$(jesc "$k")" "$(jesc "$v")"
  done
  echo; echo '  },'
  for sec in names introspect-rdbi.xml introspect-telecoding.xml introspect-router.xml units ip lsmod devs dbusnames files dlt journal; do
      echo "  \"$sec\": \"$(jesc "$(cat "$TMP/$sec" 2>/dev/null)")\","
  done
  echo "  \"note\": \"read_only run; key reads used auto-discovered diag D-Bus methods; no config written\""
  echo '}'
} > "$OUT"

echo "carplay-wireless-readout: JSON readout written to $OUT"
echo "--- key summary ---"
for k in $KEYS; do printf '%-46s %s\n' "$k" "$(read_key "$k" | head -c 200)"; done
echo "--- radio/services ---"
grep -E 'unifi|csr|hydra' "$TMP/lsmod" 2>/dev/null | head -5
ls -l /dev/unifiudi0 2>/dev/null || echo "/dev/unifiudi0 MISSING"
for u in $UNITS; do printf '%-50s %s\n' "$u" "$(systemctl is-active "$u" 2>/dev/null)"; done
echo "full detail (introspection XML, DLT, files): $OUT"
