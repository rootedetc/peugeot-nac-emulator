#!/bin/sh
# Native Wayland only. One vehicle HOME press after broker registration.
# The W63 integer-only call cannot carry the steering type or pressed byte.
node=/dev/vuc_key
master_reader() {
    for proc in /proc/[0-9]*; do
        read -r name < "$proc/comm" 2>/dev/null || continue
        [ "$name" = UIFwkMasterProc ] || continue
        for fd in "$proc"/fd/*; do
            [ "$(readlink "$fd" 2>/dev/null)" = "$node" ] && return 0
        done
    done
    return 1
}

press_home() {
    if [ ! -p "$node" ] || ! master_reader; then
        echo NAC_STOCK_HOME_SKIP=no_master_fifo
        return
    fi
    # Match the existing vehicle witness hotkey handshake. A successful
    # method return alone says nothing about the HMI's UserOn state.
    reply=$(NAC_DBUS_CALL_WAIT_MS=5000 \
        NAC_DBUS_CALL='org.ovip.uifwk|/Public/Broker|org.ovip.uifwk.clientbroker.sltSetFirstTimeRunupIsDone|V:s:HMIInternalApplication' \
        LD_PRELOAD=/tmp/nac/libNacDbusCall.so /bin/busybox true)
    echo "NAC_STOCK_HOME_HK $reply"
    case "$reply" in 'REPLY ok '*) ;; *) return 0 ;; esac
    # Linux O_RDWR prevents a blocking open if Master exits after the fd check.
    if printf '\017\001\044\005\001' 1<>"$node"; then
        echo NAC_STOCK_HOME_WRITE=0f01240501
    else
        echo NAC_STOCK_HOME_WRITE=error
    fi
}

/usr/bin/dbus-send --system --print-reply --reply-timeout=3000 \
    --dest=org.ovip.uifwk /Public/Broker org.ovip.uifwk.clientbroker.sltLUCEnable \
    >/dev/null && echo NAC_STOCK_WAYLAND_LUC_ENABLE=1 || echo NAC_STOCK_WAYLAND_LUC_ENABLE=0
if [ -r /tmp/nac/libNacSignalSniff.so ]; then
    NAC_SNIFF_SECS=12 NAC_SNIFF_MATCH="path='/Public/Broker'" \
        LD_PRELOAD=/tmp/nac/libNacSignalSniff.so /bin/busybox true &
    observer=$!
    sleep 1
fi
press_home
if [ -n "$observer" ]; then wait "$observer" || :; fi
