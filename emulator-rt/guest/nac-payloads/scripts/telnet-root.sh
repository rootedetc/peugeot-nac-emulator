#!/bin/sh
# Starts a real root telnetd in the emulator when busybox provides it.
ID=telnet-root
MARK=/run/nac-menu/$ID.on
STATUS=/run/nac-menu/$ID.status
LOG=/run/nac-menu/$ID.log
mkdir -p /run/nac-menu
log() { echo "[$ID] $*" >> "$LOG"; }

case "$1" in
 apply)
  [ -f "$MARK" ] && { echo "ALREADY APPLIED" > "$STATUS"; exit 0; }
  if /bin/busybox telnetd -p 23 -l /bin/sh 2>>"$LOG"; then
    echo "TELNETD :23 STARTED" > "$STATUS"
    log "telnetd started"
  else
    echo "TELNETD UNAVAILABLE (EMU)" > "$STATUS"
    log "busybox telnetd unavailable"
  fi
  : > "$MARK"
  ;;
 revert)
  [ -f "$MARK" ] || { echo "NOT APPLIED" > "$STATUS"; exit 0; }
  /bin/busybox killall telnetd 2>/dev/null
  rm -f "$MARK"
  log "telnetd stopped"
  echo "TELNETD :23 STOPPED" > "$STATUS"
  ;;
 *) echo "usage: $0 apply|revert" >&2; exit 1 ;;
esac
exit 0
