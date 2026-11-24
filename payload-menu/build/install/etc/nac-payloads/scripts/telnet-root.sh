#!/bin/sh
# telnet-root — start busybox telnetd on :23 (root shell; the exploit's sed
# payload leaves root with an empty password). RAM-only: killing telnetd reverts.
ID=telnet-root
MARK=/run/nac-menu/$ID.on
LOG=/run/nac-menu/$ID.log

log() { echo "[$ID] $*" >> "$LOG"; echo "[$ID] $*"; }

case "$1" in
apply)
    if [ -f "$MARK" ]; then log "already applied"; exit 0; fi
    if ps 2>/dev/null | grep -q "[t]elnetd"; then touch "$MARK"; log "telnetd already running"; exit 0; fi
    /usr/sbin/telnetd -p 23 -l /bin/sh 2>>"$LOG" || telnetd -p 23 -l /bin/sh 2>>"$LOG" || { log "telnetd start failed"; exit 1; }
    touch "$MARK"
    log "applied (telnetd on :23)"
    ;;
revert)
    if [ ! -f "$MARK" ]; then log "not applied"; exit 0; fi
    killall telnetd 2>>"$LOG"
    rm -f "$MARK"
    log "reverted (telnetd killed)"
    ;;
*) echo "usage: $0 apply|revert"; exit 1 ;;
esac
exit 0
