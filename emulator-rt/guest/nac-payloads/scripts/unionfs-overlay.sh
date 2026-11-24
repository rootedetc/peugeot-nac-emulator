#!/bin/sh
# Emulator-safe variant: prepare the tmpfs upper layer without mounting over
# /usr (the running HMI is executing from there).
ID=unionfs-overlay
MARK=/run/nac-menu/$ID.on
STATUS=/run/nac-menu/$ID.status
LOG=/run/nac-menu/$ID.log
mkdir -p /run/nac-menu
log() { echo "[$ID] $*" >> "$LOG"; }

case "$1" in
 apply)
  [ -f "$MARK" ] && { echo "ALREADY APPLIED" > "$STATUS"; exit 0; }
  mkdir -p /run/nac-menu/unionfs-upper
  : > "$MARK"
  log "upper layer ready in tmpfs"
  echo "UNIONFS UPPER READY (EMU)" > "$STATUS"
  ;;
 revert)
  [ -f "$MARK" ] || { echo "NOT APPLIED" > "$STATUS"; exit 0; }
  rm -rf /run/nac-menu/unionfs-upper "$MARK"
  log "upper layer removed"
  echo "UNIONFS UPPER REMOVED" > "$STATUS"
  ;;
 *) echo "usage: $0 apply|revert" >&2; exit 1 ;;
esac
exit 0
