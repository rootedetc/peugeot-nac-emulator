#!/bin/sh
# unionfs-overlay — runtime-only unionfs over /usr (upper layer in tmpfs).
# We deliberately do NOT run /etc/enable_unionfs.sh (it rewrites /sbin/init on
# NAND); this mounts unionfs live, so power-off reverts everything.
ID=unionfs-overlay
MARK=/run/nac-menu/$ID.on
LOG=/run/nac-menu/$ID.log
UP=/run/nac-menu/unionfs-upper
MNT=/usr

log() { echo "[$ID] $*" >> "$LOG"; echo "[$ID] $*"; }

case "$1" in
apply)
    if [ -f "$MARK" ]; then log "already applied"; exit 0; fi
    modprobe unionfs 2>>"$LOG" || insmod /lib/modules/*/kernel/fs/unionfs/unionfs.ko 2>>"$LOG"
    mkdir -p "$UP"
    mount -t unionfs -o dirs="$UP"=rw:/usr=ro unionfs "$MNT" 2>>"$LOG" || { log "unionfs mount failed"; exit 1; }
    touch "$MARK"
    log "applied (unionfs over /usr, upper=$UP tmpfs)"
    ;;
revert)
    if [ ! -f "$MARK" ]; then log "not applied"; exit 0; fi
    umount "$MNT" 2>>"$LOG"
    rm -f "$MARK"
    log "reverted (unionfs unmounted; /usr is stock again)"
    ;;
*) echo "usage: $0 apply|revert"; exit 1 ;;
esac
exit 0
