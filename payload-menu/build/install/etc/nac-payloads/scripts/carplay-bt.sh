#!/bin/sh
# carplay-bt — telecoding zone 2108 DZR (ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000).
# Written through the agent's pcl control line (127.0.0.1:8766), i.e. the same
# persistence store (pclKeyWriteData) the OBD diag tool uses. Group/app:
# ovip-sys-conn-carplay. Fallback if the agent is down: PyPSADiag over OBD.
ID=carplay-bt
MARK=/run/nac-menu/$ID.on
LOG=/run/nac-menu/$ID.log
APP=ovip-sys-conn-carplay
KEY=ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000
CTRL=127.0.0.1
PORT=8766

log() { echo "[$ID] $*" >> "$LOG"; echo "[$ID] $*"; }

setkey() { # setkey <hex>
    printf 'setkey %s %s %s\n' "$APP" "$KEY" "$1" | nc -w 3 "$CTRL" "$PORT" 2>>"$LOG"
}
getkey() {
    printf 'getkey %s %s\n' "$APP" "$KEY" | nc -w 3 "$CTRL" "$PORT" 2>>"$LOG"
}

case "$1" in
apply)
    if [ -f "$MARK" ]; then log "already applied"; exit 0; fi
    r=$(setkey 01)
    log "setkey 01 -> $r"
    case "$r" in OK*) touch "$MARK"; log "applied" ;; *) log "FAILED (agent down?) — fallback: PyPSADiag zone 2108 DZR=01"; exit 1 ;; esac
    ;;
revert)
    if [ ! -f "$MARK" ]; then log "not applied"; exit 0; fi
    r=$(setkey 00)
    log "setkey 00 -> $r"
    case "$r" in OK*) rm -f "$MARK"; log "reverted" ;; *) log "FAILED to clear — fallback: PyPSADiag zone 2108 DZR=00"; exit 1 ;; esac
    ;;
*) echo "usage: $0 apply|revert"; exit 1 ;;
esac
exit 0
