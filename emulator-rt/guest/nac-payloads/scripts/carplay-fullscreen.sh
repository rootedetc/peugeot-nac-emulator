#!/bin/sh
# Emulator-safe variant: stage the WHD fullscreen rect without restarting the
# running HMI (which would kill the emulator session).
ID=carplay-fullscreen
MARK=/run/nac-menu/$ID.on
STATUS=/run/nac-menu/$ID.status
LOG=/run/nac-menu/$ID.log
INI=/run/nac-menu/ScreenAreas.ini
mkdir -p /run/nac-menu
log() { echo "[$ID] $*" >> "$LOG"; }

case "$1" in
 apply)
  [ -f "$MARK" ] && { echo "ALREADY APPLIED" > "$STATUS"; exit 0; }
  cat > "$INI" <<EOF
[WHD]
FULLSCREEN=@Rect(0 0 1920 720)
EOF
  : > "$MARK"
  log "fullscreen rect staged in RAM"
  echo "FULLSCREEN RECT STAGED (EMU)" > "$STATUS"
  ;;
 revert)
  [ -f "$MARK" ] || { echo "NOT APPLIED" > "$STATUS"; exit 0; }
  rm -f "$INI" "$MARK"
  log "staged rect removed"
  echo "FULLSCREEN RECT REMOVED" > "$STATUS"
  ;;
 *) echo "usage: $0 apply|revert" >&2; exit 1 ;;
esac
exit 0
