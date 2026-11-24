#!/bin/sh
# reboot-test — safe reboot chain test (notes/PHASE2.md: run once with someone
# watching the unit). All payload state is RAM-only, so the unit boots stock.
# apply = reboot now. revert = no-op (if you see this, the unit already survived).
ID=reboot-test
LOG=/run/nac-menu/$ID.log

log() { echo "[$ID] $*" >> "$LOG"; echo "[$ID] $*"; }

case "$1" in
apply)
    log "rebooting now — power-off reverts all payloads"
    sync
    reboot -f
    # if reboot -f is unavailable:
    # echo b > /proc/sysrq-trigger
    ;;
revert)
    log "revert is a no-op (unit already rebooted)"
    ;;
*) echo "usage: $0 apply|revert"; exit 1 ;;
esac
exit 0
