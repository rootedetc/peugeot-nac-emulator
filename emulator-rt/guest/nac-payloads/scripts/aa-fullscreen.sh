#!/bin/sh
# Emulator-safe variant of payload-menu/aa-fullscreen.sh.
# Writes the real vendor AA video config file in the disposable QEMU rootfs.
ID=aa-fullscreen
MARK=/run/nac-menu/$ID.on
BK=/run/nac-menu/$ID.cfg.backup
STATUS=/run/nac-menu/$ID.status
LOG=/run/nac-menu/$ID.log
CFG=/home/root/cfg
mkdir -p /run/nac-menu
log() { echo "[$ID] $*" >> "$LOG"; }

case "$1" in
 apply)
  [ -f "$MARK" ] && { echo "ALREADY APPLIED" > "$STATUS"; exit 0; }
  mkdir -p /home/root
  [ -f "$BK" ] || { [ -f "$CFG" ] && cp "$CFG" "$BK"; }
  cat > "$CFG" <<EOF
readFromFile=true
autoconnect=true
screenWidth=1920
screenHeight=720
widthMargin=0
heigthMargin=0
videoDPI=240
videoResolution=1080p
EOF
  : > "$MARK"
  log "cfg written (1920x720)"
  echo "AA CFG WRITTEN 1920X720" > "$STATUS"
  ;;
 revert)
  [ -f "$MARK" ] || { echo "NOT APPLIED" > "$STATUS"; exit 0; }
  if [ -f "$BK" ]; then cp "$BK" "$CFG"; else rm -f "$CFG"; fi
  rm -f "$MARK"
  log "cfg restored"
  echo "AA CFG RESTORED" > "$STATUS"
  ;;
 *) echo "usage: $0 apply|revert" >&2; exit 1 ;;
esac
exit 0
