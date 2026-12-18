#!/bin/sh
set -eu

# ALSA card selection for the native-audio overlay.
#
# `--audio-live` now presents a genuine QEMU `usb-audio` device on the emulated
# ChipIdea bus, which the stock snd-usb-audio module claims (modules.alias has
# the generic ic01isc01 class alias). /proc/asound/cardN holds one directory per
# registered card; the previous implementation took column 2 of
# /proc/asound/cards, i.e. the literal string "[imxesai", so its ALSA branch
# could never match and every lane fell back to the slower-than-real-time
# module-pipe-sink -> ttymxc1 witness bridge.
#
# NAC_NATIVE_ASOUND_ROOT exists only so the offline test can point the same
# logic at a fixture tree; the guest default is the real /proc/asound.
asound=${NAC_NATIVE_ASOUND_ROOT:-${NAC_ASOUND_ROOT:-/proc/asound}}

pick_card() {
    forced=${NAC_NATIVE_AUDIO_CARD:-}
    if [ -n "$forced" ]; then
        case $forced in ''|*[!0-9]*) echo "NAC_NATIVE_AUDIO_CARD must be a card index (got '$forced')" >&2; return 2 ;; esac
        echo "$forced:0"
        return 0
    fi
    # /proc/asound/cards lines are ` 0 [imxesai   ]: platform - ...`: field 1 is
    # the card NUMBER and field 2 is the bracketed card ID ("[imxesai").
    candidates=
    if [ -r "$asound/cards" ]; then
        candidates=$(awk '/^ *[0-9]+ +\[/{print $1}' "$asound/cards" 2>/dev/null) || candidates=
    else
        for dir in "$asound"/card[0-9]*; do
            [ -e "$dir" ] || continue
            n=${dir##*/card}
            case $n in ''|*[!0-9]*) continue ;; esac
            candidates="$candidates $n"
        done
    fi
    for candidate in $candidates; do
        case "$candidate" in ''|*[!0-9]*) continue ;; esac
        for node in "$asound/card$candidate"/pcm*p; do
            [ -e "$node" ] || [ -L "$node" ] || continue
            name=${node##*/pcm}
            pcm_index=${name%p}
            case "$pcm_index" in ''|*[!0-9]*) continue ;; esac
            echo "$candidate:$pcm_index"
            return 0
        done
    done
    return 0
}

case "${1:-}" in
prepare)
    stock=${2:?}
    out=${3:?}
    picked=$(pick_card) || exit 2
    card=${picked%%:*}
    pcm=${picked#*:}
    if [ -z "$picked" ]; then card=; pcm=; fi
    tmp=$(mktemp "$out.XXXXXX")
    trap 'rm -f "$tmp"' EXIT
    {
        echo '.fail'
        if [ -n "$card" ] && [ -e "$asound/card$card" ]; then
                echo "load-module module-alsa-sink sink_name=nac_native_alsa device=hw:$card,$pcm ignore_dB=1 tsched=0"
                echo 'set-default-sink nac_native_alsa'
        else
            echo 'load-module module-pipe-sink file=/tmp/nac-native-audio.pcm sink_name=nac_native_pcm format=s16le rate=44100 channels=2'
                echo 'set-default-sink nac_native_pcm'
        fi
        echo 'load-module module-native-protocol-unix'
    } >"$tmp"
    mv -f "$tmp" "$out"
    if [ -n "$card" ] && [ -e "$asound/card$card" ]; then
        echo "NAC_NATIVE_AUDIO_PREPARE card=$card pcm=$pcm sink=module-alsa-sink"
    else
        echo 'NAC_NATIVE_AUDIO_PREPARE card=none sink=module-pipe-sink pcm=/tmp/nac-native-audio.pcm'
    fi
    ;;
ready)
    socket=${2:?}
    timeout=${NAC_NATIVE_AUDIO_TIMEOUT:-10}
    i=0
    while [ "$i" -lt "$timeout" ]; do
        [ -S "$socket" ] && break
        i=$((i+1))
        sleep 1
    done
    if [ ! -S "$socket" ]; then
        echo "NAC_NATIVE_AUDIO_UNREADY reason=socket-missing socket=$socket"
        exit 1
    fi
    if ! sinks=$(LC_ALL=C timeout -t 10 -s KILL pactl -s "unix:$socket" list short sinks); then
        echo "NAC_NATIVE_AUDIO_UNREADY reason=sink-query-failed socket=$socket"
        exit 1
    fi
    if printf '%s\n' "$sinks" | grep -q 'module-alsa-sink.c'; then
        echo "NAC_NATIVE_AUDIO_READY socket=$socket sink=alsa driver=module-alsa-sink"
        exit 0
    fi
    if printf '%s\n' "$sinks" | grep -q 'module-pipe-sink.c'; then
        echo "NAC_NATIVE_AUDIO_READY socket=$socket sink=nac_native_pcm driver=module-pipe-sink"
        exit 0
    fi
    echo "NAC_NATIVE_AUDIO_UNREADY reason=no-native-sink sockets=$sinks"
    exit 1
    ;;
jukebox)
    mkdir -p /media/nac-jukebox /var/lib/mms
    mount_dir=
    i=0
    while [ "$i" -lt 20 ]; do
        if [ -d /media/usb-sda ] && find /media/usb-sda -maxdepth 2 -type f -iname '*.mp3' 2>/dev/null | grep -q .; then
            mount_dir=/media/usb-sda
            echo "NAC_NATIVE_JUKEBOX_MOUNT device=/dev/sda mount=/media/usb-sda fs=vfat source=stock-udev"
            break
        fi
        if [ -e /dev/sda ]; then
            break
        fi
        i=$((i+1))
        sleep 1
    done
    if [ -z "$mount_dir" ]; then
        device=
        for sys in /sys/block/sd? /sys/block/sd??; do
            [ -e "$sys" ] || continue
            name=${sys##*/}
            [ "$name" = "sda" ] || continue
            [ -e "/dev/$name" ] || continue
            device="/dev/$name"
            break
        done
        if [ -z "$device" ]; then
            echo 'NAC_NATIVE_JUKEBOX_NO_USB reason=no-sd-device'
            exit 0
        fi
        partition="${device}1"
        if [ -e "$partition" ]; then
            if mount -t vfat -o ro "$partition" /media/nac-jukebox 2>/dev/null; then
                mount_dir=/media/nac-jukebox
                echo "NAC_NATIVE_JUKEBOX_MOUNT device=$partition mount=/media/nac-jukebox fs=vfat"
            else
                echo "NAC_NATIVE_JUKEBOX_MOUNT_FAIL device=$partition"
                exit 0
            fi
        else
            if mount -t vfat -o ro "$device" /media/nac-jukebox 2>/dev/null; then
                mount_dir=/media/nac-jukebox
                echo "NAC_NATIVE_JUKEBOX_MOUNT device=$device mount=/media/nac-jukebox fs=vfat"
            else
                echo "NAC_NATIVE_JUKEBOX_MOUNT_FAIL device=$device"
                exit 0
            fi
        fi
    fi
    mp3=$(find "$mount_dir" -type f -iname '*.mp3' | head -1)
    if [ -n "$mp3" ]; then
        echo "NAC_NATIVE_JUKEBOX_MP3 path=$mp3 bytes=$(wc -c <"$mp3")"
        if [ -x /usr/bin/mms ]; then
            echo 'NAC_NATIVE_JUKEBOX_INDEXER mms=/usr/bin/mms'
        fi
    else
        echo 'NAC_NATIVE_JUKEBOX_NO_MP3'
    fi
    ;;
audit)
    echo "NAC_NATIVE_AUDIO_AUDIT snd_usb=$(grep -qE 'snd-usb-audio|usb_audio' /proc/modules 2>/dev/null && echo 1 || echo 0)"
    # One line per registered card: index, id, playback PCM presence. The USB
    # card is the genuine sink; imxesai has no usable DMA in the emulator.
    for dir in "$asound"/card[0-9]*; do
        [ -e "$dir" ] || continue
        n=${dir##*/card}
        id=$(cat "$dir/id" 2>/dev/null || echo none)
        pcm=0
        [ -e "$dir/pcm0p" ] && pcm=1
        echo "NAC_NATIVE_ALSA_CARD index=$n id=$id pcm0p=$pcm"
    done
    echo "NAC_NATIVE_ALSA_SINK_CARD=$(pick_card 2>/dev/null || true)"
    echo "NAC_NATIVE_USB_AUDIT ci_hdrc=$(grep -q ci_hdrc /proc/modules 2>/dev/null && echo 1 || echo 0)"
    echo "NAC_NATIVE_STORAGE_AUDIT usb_storage=$(grep -q usb_storage /proc/modules 2>/dev/null && echo 1 || echo 0)"
    echo "NAC_NATIVE_VFAT_AUDIT vfat=$(grep -q vfat /proc/filesystems 2>/dev/null && echo 1 || echo 0)"
    echo "NAC_NATIVE_ASOUND_CARDS=$(tr '\n' ';' </proc/asound/cards 2>/dev/null || echo none)"
    echo "NAC_NATIVE_SND_KO=$(find /lib/modules -name '*snd*usb*' 2>/dev/null | tr '\n' ',' || true)"
    echo "NAC_NATIVE_TTYS=$(ls /dev/ttymxc* 2>/dev/null | tr '\n' ',' || true)"
    echo "NAC_NATIVE_PA_SINK=$(pactl -s unix:/var/run/pulse/native list short sinks 2>/dev/null | tr '\n' ';')"
    echo "NAC_NATIVE_MOUNTS=$(grep -E 'sda|/media' /proc/mounts 2>/dev/null | tr '\n' ';' || true)"
    echo "NAC_NATIVE_MEDIA_MP3=$(find /media /var/lib/mms -maxdepth 4 \( -iname '*.mp3' -o -iname '*.db' \) 2>/dev/null | tr '\n' ',' || true)"
    if [ -p /tmp/nac-native-audio.pcm ] && [ -c /dev/ttymxc1 ]; then
        stty -F /dev/ttymxc1 raw -echo -opost 2>/dev/null || true
        ( cat /tmp/nac-native-audio.pcm > /dev/ttymxc1 2>/dev/null ) &
        bridge_pid=$!
        mp3=
        j=0
        while [ "$j" -lt 15 ]; do
            mp3=$(find /media -maxdepth 3 -type f -iname '*.mp3' 2>/dev/null | head -1)
            [ -n "$mp3" ] && break
            j=$((j+1))
            sleep 1
        done
        if [ -n "$mp3" ] && [ -x /run/nac-full/nac-mp3-decode ] && [ -S /var/run/pulse/native ]; then
            fmt=$(/run/nac-full/nac-mp3-decode --probe "$mp3" 2>/dev/null) || fmt=
            rate=$(printf '%s\n' "$fmt" | sed -n 's/.*rate=\([0-9][0-9]*\).*/\1/p')
            channels=$(printf '%s\n' "$fmt" | sed -n 's/.*channels=\([0-9][0-9]*\).*/\1/p')
            [ -n "$rate" ] || rate=44100
            [ -n "$channels" ] || channels=2
            echo "NAC_NATIVE_MP3_FORMAT path=$mp3 rate=$rate channels=$channels"
            echo "NAC_NATIVE_MP3_PLAY_START path=$mp3"
            if /run/nac-full/nac-mp3-decode "$mp3" | /usr/bin/pacat -s unix:/var/run/pulse/native --playback --raw --format=s16le --rate="$rate" --channels="$channels"; then
                echo "NAC_NATIVE_MP3_PLAY_DONE path=$mp3 rc=0"
            else
                echo "NAC_NATIVE_MP3_PLAY_DONE path=$mp3 rc=$?"
            fi
            sleep 1
        fi
        kill "$bridge_pid" 2>/dev/null || true
    fi
    ;;
*) exit 2 ;;
esac
