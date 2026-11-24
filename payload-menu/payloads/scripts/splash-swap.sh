#!/bin/sh
# splash-swap — bind-mount a custom splash over /usr/share/screens/screen3.fb.lzo
# (the file /usr/bin/splash.sh lzop-decompresses to /dev/fb0 at boot).
# Put your own lzo-compressed fb at /run/nac-menu/splash.fb.lzo before applying;
# if absent, we generate a solid-color one with the stock lzop. RAM-only.
ID=splash-swap
MARK=/run/nac-menu/$ID.on
LOG=/run/nac-menu/$ID.log
DST=/usr/share/screens/screen3.fb.lzo
NEW=/run/nac-menu/splash.fb.lzo

log() { echo "[$ID] $*" >> "$LOG"; echo "[$ID] $*"; }

case "$1" in
apply)
    if [ -f "$MARK" ]; then log "already applied"; exit 0; fi
    if [ ! -f "$NEW" ]; then
        # solid dark-blue 1920x720 raw RGB888 (fb format used by splash.sh):
        # 1920*720*3 = 4147200 bytes, fits tmpfs; compress with stock lzop.
        # (drop your own lzo file at /run/nac-menu/splash.fb.lzo to use it instead)
        yes "$(printf '\020\040\140')" 2>>"$LOG" | head -c 4147200 2>>"$LOG" | lzop -c > "$NEW" 2>>"$LOG" || { log "lzop synthesis failed"; exit 1; }
    fi
    mount --bind "$NEW" "$DST" 2>>"$LOG" || { log "bind mount failed"; exit 1; }
    touch "$MARK"
    log "applied (next boot splash = $NEW); show it now with: lzop -dc $DST > /dev/fb0"
    lzop -dc "$DST" > /dev/fb0 2>>"$LOG"
    ;;
revert)
    if [ ! -f "$MARK" ]; then log "not applied"; exit 0; fi
    umount "$DST" 2>>"$LOG"
    rm -f "$MARK"
    log "reverted (stock splash restored)"
    ;;
*) echo "usage: $0 apply|revert"; exit 1 ;;
esac
exit 0
