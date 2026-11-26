#!/bin/sh
# nac-spy-exec.sh - optional LD_PRELOAD wrapper for diagnostic stat tracing.
# usage: nac-spy-exec.sh <command...>
if [ "${NAC_RT_STAT_SPY:-0}" = "1" ] && [ -e /tmp/nac/libNacStatSpy.so ]; then
    LD_PRELOAD="/tmp/nac/libNacStatSpy.so${LD_PRELOAD:+:$LD_PRELOAD}" exec "$@"
fi
exec "$@"
