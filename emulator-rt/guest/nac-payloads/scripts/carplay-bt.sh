#!/bin/sh
# Emulator-safe variant: the persistence/pcl daemons are not provisioned in the
# headless emulator, so record the telecoding intent in RAM only.
ID=carplay-bt
MARK=/run/nac-menu/$ID.on
STATUS=/run/nac-menu/$ID.status
LOG=/run/nac-menu/$ID.log
mkdir -p /run/nac-menu
log() { echo "[$ID] $*" >> "$LOG"; }

case "$1" in
 apply)
  [ -f "$MARK" ] && { echo "ALREADY APPLIED" > "$STATUS"; exit 0; }
  echo 01 > /run/nac-menu/dzr_2108.hex
  : > "$MARK"
  log "zone 2108 DZR = 01 (emu)"
  echo "ZONE 2108 DZR SET (EMU)" > "$STATUS"
  ;;
 revert)
  [ -f "$MARK" ] || { echo "NOT APPLIED" > "$STATUS"; exit 0; }
  echo 00 > /run/nac-menu/dzr_2108.hex
  rm -f "$MARK"
  log "zone 2108 DZR = 00 (emu)"
  echo "ZONE 2108 DZR CLEARED (EMU)" > "$STATUS"
  ;;
 *) echo "usage: $0 apply|revert" >&2; exit 1 ;;
esac
exit 0
