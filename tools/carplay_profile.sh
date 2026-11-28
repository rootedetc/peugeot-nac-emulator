#!/bin/sh
# carplay_profile.sh - control for the opt-in CarPlay display profiles
# (T-CARPLAY-7) on the NAC Wave 4 1920x720 panel.
#
# A profile rewrites only what the SHIPPED CarPlayApplication declares to the
# phone in setClientProperties(w,h,physW,physH) -> CE_CONF_DisplayProps ->
# /info displays[0] (widthPixels/heightPixels/widthPhysical/heightPhysical),
# via an LD_PRELOAD shim (emulator-rt/guest/libNacCarPlayProfile.so). No
# firmware/QML/binary byte is modified; vehicle_tested=false,
# installable=false. Invalid input fails safe to stock.
#
# Usage:
#   tools/carplay_profile.sh list
#       print the profile table + the inferred stock declaration
#   tools/carplay_profile.sh validate <profile|stock> [W H PHYS_W PHYS_H]
#       exit 0 iff the request is valid
#   tools/carplay_profile.sh env <profile|stock> [W H PHYS_W PHYS_H]
#       print shell exports; source them before tools/stock_full_boot.py to
#       bake the profile into the stock-lane image (nac-report drop-in +
#       staged shim):
#           eval "$(tools/carplay_profile.sh env full)"
#           python3 tools/stock_full_boot.py --with-display
#   tools/carplay_profile.sh guest-command <profile|stock> [...]
#       exact command line for the stock guest direct-run path (report.sh)
#   tools/carplay_profile.sh real-unit-command <profile|stock> [...]
#       exact command to try FIRST on a real/bench unit
#   tools/carplay_profile.sh revert
#       the stock command (no preload, no env) - the default behaviour
#
# The table/validation/command text live in tools/carplay_profiles.py; the
# guest shim embeds the same table (tests/test_carplay_profile.py locks them).
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
PY=${PYTHON:-python3}
TOOL="$ROOT/tools/carplay_profiles.py"

cmd=${1:-list}
case "$cmd" in
list)
    exec "$PY" "$TOOL" table
    ;;
validate)
    shift; exec "$PY" "$TOOL" validate-cmd "$@"
    ;;
env)
    shift; exec "$PY" "$TOOL" env "$@"
    ;;
guest-command)
    shift; exec "$PY" "$TOOL" guest-command "$@"
    ;;
real-unit-command)
    shift; exec "$PY" "$TOOL" real-unit-command "$@"
    ;;
revert)
    echo "# revert = no NAC_CARPLAY_* env, no LD_PRELOAD -> byte-identical stock behaviour"
    "$0" real-unit-command stock
    "$0" guest-command stock
    ;;
*)
    echo "usage: $0 {list|validate|env|guest-command|real-unit-command|revert} [profile [W H PHYS_W PHYS_H]]" >&2
    exit 2
    ;;
esac
