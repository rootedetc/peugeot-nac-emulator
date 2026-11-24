#!/bin/sh
# The on-car payload reboots the unit to prove the boot chain. Rebooting QEMU
# would destroy the emulator session, so in the emulator this only records the
# selection. On the car use payload-menu/payloads/scripts/reboot-test.sh.
ID=reboot-test
MARK=/run/nac-menu/$ID.on
STATUS=/run/nac-menu/$ID.status
LOG=/run/nac-menu/$ID.log
mkdir -p /run/nac-menu
log() { echo "[$ID] $*" >> "$LOG"; }

case "$1" in
 apply)
  [ -f "$MARK" ] && { echo "ALREADY APPLIED" > "$STATUS"; exit 0; }
  : > "$MARK"
  log "selected (not executed in emulator)"
  echo "ON-CAR ONLY - NOT RUN IN EMU" > "$STATUS"
  ;;
 revert)
  [ -f "$MARK" ] || { echo "NOT APPLIED" > "$STATUS"; exit 0; }
  rm -f "$MARK"
  log "selection cleared"
  echo "REBOOT TEST DESELECTED" > "$STATUS"
  ;;
 *) echo "usage: $0 apply|revert" >&2; exit 1 ;;
esac
exit 0
