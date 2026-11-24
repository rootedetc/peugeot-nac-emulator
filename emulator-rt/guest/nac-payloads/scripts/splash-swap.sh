#!/bin/sh
# Emulator-safe variant: stage a replacement splash blob in RAM. /dev/fb0 does
# not exist in QEMU, so we do not decompress it onto a framebuffer.
ID=splash-swap
MARK=/run/nac-menu/$ID.on
STATUS=/run/nac-menu/$ID.status
LOG=/run/nac-menu/$ID.log
mkdir -p /run/nac-menu
log() { echo "[$ID] $*" >> "$LOG"; }

case "$1" in
 apply)
  [ -f "$MARK" ] && { echo "ALREADY APPLIED" > "$STATUS"; exit 0; }
  echo "NAC_RT_CUSTOM_SPLASH" > /run/nac-menu/splash.fb.lzo
  : > "$MARK"
  log "splash blob staged in RAM"
  echo "CUSTOM SPLASH STAGED (EMU)" > "$STATUS"
  ;;
 revert)
  [ -f "$MARK" ] || { echo "NOT APPLIED" > "$STATUS"; exit 0; }
  rm -f /run/nac-menu/splash.fb.lzo "$MARK"
  log "splash blob removed"
  echo "CUSTOM SPLASH REMOVED" > "$STATUS"
  ;;
 *) echo "usage: $0 apply|revert" >&2; exit 1 ;;
esac
exit 0
