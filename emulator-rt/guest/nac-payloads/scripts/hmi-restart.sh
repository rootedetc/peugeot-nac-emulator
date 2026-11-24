#!/bin/sh
# EMU-ONLY: request ONE supervised HMI restart of the disposable emulator HMI.
#
# The on-car equivalent restarts HMIInternalApplication so SurfaceManager /
# the AA libraries re-load. In the emulator the HMI is only ever relaunched by
# its own supervisor loop in emulator-rt/guest/rt-start.sh, and only when that
# supervisor was started with NAC_RT_PAYLOAD_RESTART=1 (opt-in, default off).
#
# This script never signals, kills or spawns the HMI itself and never reboots:
# it only creates /run/nac-menu/hmi-restart.request, which the supervisor
# consumes after the HMI exits on its own. Refused while the reboot-test or
# telnet-root payload is selected, and when the supervisor is not opted in.
#
# Markers: /run/nac-menu/hmi-restart.on | .status | .log  and the request file
#          /run/nac-menu/hmi-restart.request (consumed by the supervisor).
ID=hmi-restart
MARK=/run/nac-menu/$ID.on
STATUS=/run/nac-menu/$ID.status
LOG=/run/nac-menu/$ID.log
REQUEST=/run/nac-menu/hmi-restart.request
mkdir -p /run/nac-menu 2>/dev/null
log() { echo "[$ID] $*" >> "$LOG"; }
say() { echo "$*" > "$STATUS"; log "$*"; }

case "$1" in
 apply)
  if [ -f "$MARK" ] && [ -f "$REQUEST" ]; then
    say "ALREADY REQUESTED (EMU)"
    exit 0
  fi
  if [ "${NAC_RT_PAYLOAD_RESTART:-0}" != "1" ]; then
    say "REFUSED: RESTART LANE OFF (S3)"
    log "NAC_RT_PAYLOAD_RESTART is not 1; no supervisor loop exists"
    exit 1
  fi
  if [ -e /run/nac-menu/reboot-test.on ]; then
    say "REFUSED: REBOOT-TEST SELECTED (EMU)"
    exit 1
  fi
  if [ -e /run/nac-menu/telnet-root.on ]; then
    say "REFUSED: TELNET-ROOT SELECTED (EMU)"
    exit 1
  fi
  : > "$REQUEST" || { say "FAILED: CANNOT WRITE REQUEST (EMU)"; exit 1; }
  : > "$MARK"
  say "HMI RESTART REQUESTED (S3)"
  log "request=$REQUEST (supervised relaunch only)"
  echo "NAC_PAYLOAD id=$ID action=apply result=ok scope=emu-only hmi_restart=supervised"
  ;;
 revert)
  /bin/rm -f "$REQUEST" "$MARK"
  say "HMI RESTART CANCELLED (S3)"
  log "request cleared"
  echo "NAC_PAYLOAD id=$ID action=revert result=ok scope=emu-only"
  ;;
 status)
  echo "requested=$([ -f "$REQUEST" ] && echo 1 || echo 0) lane=${NAC_RT_PAYLOAD_RESTART:-0}" ;;
 *) echo "usage: $0 apply|revert|status" >&2; exit 1 ;;
esac
exit 0
