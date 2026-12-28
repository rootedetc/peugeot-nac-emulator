#!/bin/sh
# This helper is staged under /run only by the native stock audio opt-in.
set -eu

case "$1" in
    prepare)
        # Preserve the shipped null sink, native authentication and routing
        # modules. Reject other layouts rather than discarding their ALSA line.
        tmp=$(mktemp "$3.XXXXXX")
        trap 'rm -f "$tmp"' EXIT
        if ! awk '
            $0 == "load-module module-alsa-sink device=hw:imxesai,0 ignore_dB=1 tsched=0" {
                # Keep the stock null default for clients that use it by name.
                print "load-module module-null-sink sink_name=alsa_output.hw_imxesai_0"
                alsa++; next
            }
            $0 == "load-module module-null-sink" { sink++ }
            $0 == "load-module module-native-protocol-unix" { native++ }
            $0 == "set-default-sink null" { default_sink++ }
            { print }
            END { if (alsa != 1 || sink != 1 || native != 1 || default_sink != 1) exit 1 }
        ' "$2" >"$tmp"; then
            echo 'NAC_STOCK_AUDIO_NULL_FAIL reason=unexpected-stock-config' >&2
            exit 1
        fi
        mv -f "$tmp" "$3"
        ;;
    ready)
        socket=$2
        if [ ! -S "$socket" ]; then
            echo "NAC_STOCK_AUDIO_NULL_UNREADY reason=socket-missing socket=$socket"
            exit 1
        fi
        if ! sinks=$(LC_ALL=C timeout -t 10 -s KILL pactl -s "unix:$socket" list short sinks); then
            echo "NAC_STOCK_AUDIO_NULL_UNREADY reason=sink-query-failed socket=$socket"
            exit 1
        fi
        if ! printf '%s\n' "$sinks" | awk '
            $2 == "null" && $3 ~ /(^|\/)module-null-sink[.]c$/ { found = 1 }
            END { exit !found }
        '; then
            echo "NAC_STOCK_AUDIO_NULL_UNREADY reason=null-sink-missing socket=$socket"
            exit 1
        fi
        echo "NAC_STOCK_AUDIO_NULL_READY socket=$socket sink=null driver=module-null-sink.c"
        ;;
    *) exit 2 ;;
esac
