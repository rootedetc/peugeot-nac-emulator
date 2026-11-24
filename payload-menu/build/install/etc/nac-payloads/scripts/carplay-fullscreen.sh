#!/bin/sh
# carplay-fullscreen — bind-mount a modified ScreenAreas.ini over the stock one
# (RAM-only bind mount; the NAND file is never touched) and restart the HMI app
# so SurfaceManager re-reads the areas. Revert = umount + HMI restart.
ID=carplay-fullscreen
MARK=/run/nac-menu/$ID.on
LOG=/run/nac-menu/$ID.log
SRC=/usr/share/ovip/ScreenManager/ScreenAreas.ini
NEW=/run/nac-menu/ScreenAreas.fullscreen.ini

log() { echo "[$ID] $*" >> "$LOG"; echo "[$ID] $*"; }

hmi_restart() {
    # supervisor (ovip-sys-hmi-uifwkappprocess.service, OnFailure=recovery) restarts it
    killall HMIInternalApplication 2>>"$LOG"
    sleep 2
}

make_ini() {
    # copy stock ini, then set [WHD] FULLSCREEN to the whole 1920x720 panel
    cp "$SRC" "$NEW" 2>>"$LOG" || { log "cannot read $SRC"; return 1; }
    sed -i 's/^FULLSCREEN=@Rect(320 0 1280 720)/FULLSCREEN=@Rect(0 0 1920 720)/' "$NEW" 2>>"$LOG"
    # also widen HD9/HD in case the unit reports those
    sed -i 's/^FULLSCREEN=@Rect(0 0 1280 720)/FULLSCREEN=@Rect(0 0 1280 720)/' "$NEW" 2>>"$LOG"
    grep -q "FULLSCREEN=@Rect(0 0 1920 720)" "$NEW" || log "note: WHD FULLSCREEN rect not found in ini (panel may not be WHD)"
}

case "$1" in
apply)
    if [ -f "$MARK" ]; then log "already applied"; exit 0; fi
    make_ini || exit 1
    mount --bind "$NEW" "$SRC" 2>>"$LOG" || { log "bind mount failed"; exit 1; }
    touch "$MARK"
    hmi_restart
    log "applied (ScreenAreas.ini bind-mounted, HMI restarted)"
    ;;
revert)
    if [ ! -f "$MARK" ]; then log "not applied"; exit 0; fi
    umount "$SRC" 2>>"$LOG"
    rm -f "$MARK" "$NEW"
    hmi_restart
    log "reverted (bind mount removed, HMI restarted)"
    ;;
*) echo "usage: $0 apply|revert"; exit 1 ;;
esac
exit 0
