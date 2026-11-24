#!/bin/sh
# aa-fullscreen — write /home/root/cfg so libAndroidAutoAppLogic renders AA fullscreen.
# Idempotent: marker in /run/nac-menu (tmpfs). Only allowed write target here is
# /home/root/cfg (vendor config file); original is backed up once and restored on revert.
ID=aa-fullscreen
MARK=/run/nac-menu/$ID.on
BK=/run/nac-menu/$ID.cfg.backup
LOG=/run/nac-menu/$ID.log
CFG=/home/root/cfg

log() { echo "[$ID] $*" >> "$LOG"; echo "[$ID] $*"; }

write_cfg() {
    # / is mounted ro on NAND rootfs; the vendor cfg payload does the same remount dance
    mount -o remount,rw / 2>>"$LOG"
    if [ ! -f "$BK" ] && [ -f "$CFG" ]; then
        cp "$CFG" "$BK" 2>>"$LOG"
    fi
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
    sync
    mount -o remount,ro / 2>>"$LOG"
}

restore_cfg() {
    mount -o remount,rw / 2>>"$LOG"
    if [ -f "$BK" ]; then
        cp "$BK" "$CFG" 2>>"$LOG"
    else
        rm -f "$CFG" 2>>"$LOG"
    fi
    sync
    mount -o remount,ro / 2>>"$LOG"
}

case "$1" in
apply)
    if [ -f "$MARK" ]; then log "already applied"; exit 0; fi
    write_cfg
    touch "$MARK"
    log "applied (cfg written; takes effect on next AA plug-in)"
    ;;
revert)
    if [ ! -f "$MARK" ]; then log "not applied"; exit 0; fi
    restore_cfg
    rm -f "$MARK"
    log "reverted (original cfg restored)"
    ;;
*) echo "usage: $0 apply|revert"; exit 1 ;;
esac
exit 0
