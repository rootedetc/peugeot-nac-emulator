#!/bin/sh
set -eu

# Wave 4 ALSA card/device topology (stock guest):
#   imxesai           ESAI card, PCM devices 0-3 (no usable DMA in emulation;
#                     its ESAI sink watchdog-kills PulseAudio, so never pick it
#                     as the emulator sink)
#   soundbluetooth    Bluetooth SCO/stream PCM card
#   soundtexttospee   text-to-speech PCM card (soundtexttospeech driver)
#   soundsoundgener   sound-generator PCM card
#   imxspdif          S/PDIF card (capture-only on this board)
#   .asoundrc aliases primary, cpmedia, waveformrec, debug, and the
#                     synchroloop-0/1 synchronous loopback devices
# Native clients address ESAI by name; prepare exports the safe backend under
# the PulseAudio sink name alsa_output.hw_imxesai_0 (genuine USB-Audio card
# when it has playback evidence, otherwise the module-pipe-sink witness).
#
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
export DBUS_SYSTEM_BUS_ADDRESS=${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}
# Path/bin seams keep the jukebox staging logic testable on the host; every
# default is the real guest path.
proc_root=${NAC_NATIVE_PROC_ROOT:-/proc}
sys_block=${NAC_NATIVE_SYS_BLOCK:-/sys/block}
dev_root=${NAC_NATIVE_DEV_ROOT:-/dev}
media_root=${NAC_NATIVE_MEDIA_ROOT:-/media}
var_lib=${NAC_NATIVE_VAR_LIB:-/var/lib}
tmp_dir=${NAC_NATIVE_TMP:-/tmp}
run_dir=${NAC_NATIVE_RUN:-/run}
bin_dir=${NAC_NATIVE_BIN:-/usr/bin}
busybox_bin=${NAC_NATIVE_BUSYBOX:-/bin/busybox}
mount_bin=${NAC_NATIVE_MOUNT:-mount}
pidof_bin=${NAC_NATIVE_PIDOF:-pidof}
chown_bin=${NAC_NATIVE_CHOWN:-chown}
chmod_bin=${NAC_NATIVE_CHMOD:-chmod}
su_bin=${NAC_NATIVE_SU:-/bin/su}
id_bin=${NAC_NATIVE_ID:-id}
snd_root=${NAC_NATIVE_SND_ROOT:-/dev/snd}

# First playback PCM index of card $1, or nothing. Three evidences, in order:
# the /proc/asound/cardN/pcm<p>p dirs, the /dev/snd/pcmCN<D>p device nodes
# PulseAudio actually opens, and the flat /proc/asound/pcm list
# ("05-00: QEMU USB Audio : ... : playback 1 : capture 0"). The proc-dir
# shape alone is NOT sufficient on the stock 3.10 guest: gated Slot-3 runs
# (9-patch QEMU, usb-audio on usb-bus.1) register card 5 "Audio" (USB-Audio,
# high speed) with no cardN/pcm*p node for any card, so a dir-only probe
# always fell back to module-pipe-sink even though the card was present.
card_playback_pcm() {
    _cbp_card=$1
    for node in "$asound/card$_cbp_card"/pcm*p; do
        [ -e "$node" ] || [ -L "$node" ] || continue
        _cbp_name=${node##*/pcm}
        _cbp_index=${_cbp_name%p}
        case "$_cbp_index" in ''|*[!0-9]*) continue ;; esac
        echo "$_cbp_index"
        return 0
    done
    for node in "$snd_root/pcmC${_cbp_card}D"*p; do
        [ -e "$node" ] || [ -L "$node" ] || continue
        _cbp_name=${node##*/pcmC${_cbp_card}D}
        _cbp_index=${_cbp_name%p}
        case "$_cbp_index" in ''|*[!0-9]*) continue ;; esac
        echo "$_cbp_index"
        return 0
    done
    if [ -r "$asound/pcm" ]; then
        awk -v card="$_cbp_card" '
            /^ *[0-9]+-[0-9]+:/ {
                split($1, cd, "-"); gsub(/:/, "", cd[2])
                if ((cd[1] + 0) == (card + 0) && $0 ~ /playback [1-9]/) {
                    print cd[2] + 0; exit
                }
            }' "$asound/pcm" 2>/dev/null || true
    fi
    return 0
}

pick_card() {
    forced=${NAC_NATIVE_AUDIO_CARD:-}
    if [ -n "$forced" ]; then
        case $forced in ''|*[!0-9]*) echo "NAC_NATIVE_AUDIO_CARD must be a card index (got '$forced')" >&2; return 2 ;; esac
        # Name the forced card's first real playback PCM, not always pcm0p.
        # With no playback evidence at all, fall back to :0 here and let
        # prepare's guard keep the pipe sink (see below).
        forced_pcm=$(card_playback_pcm "$forced")
        echo "$forced:${forced_pcm:-0}"
        return 0
    fi
    # /proc/asound/cards lines are ` 0 [imxesai   ]: platform - ...`: field 1
    # is the card NUMBER, field 2 the bracketed card ID ("[imxesai"), and the
    # driver follows "]:". Only a USB-Audio driver card is a genuine sink in
    # this guest: gated evidence shows the imxesai/stub cards expose playback
    # PCMs (pcmC0D0p ... in /dev/snd) but the ESAI has no usable DMA path in
    # the emulator (the shipped ESAI sink watchdog-kills PulseAudio), and
    # the serial witness lane needs the pipe sink when no USB card exists.
    # So: cards file present -> USB-Audio cards only, in file order. Cards file
    # unreadable: fall back to any card directory with playback evidence.
    candidates=
    if [ -r "$asound/cards" ]; then
        candidates=$(awk '/^ *[0-9]+ +\[/ && /\]: USB-Audio/{print $1}' "$asound/cards" 2>/dev/null) || candidates=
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
        candidate_pcm=$(card_playback_pcm "$candidate")
        if [ -n "$candidate_pcm" ]; then
            echo "$candidate:$candidate_pcm"
            return 0
        fi
    done
    return 0
}

# ---- native USB jukebox helpers -------------------------------------------
jukebox_mounted_dir() {
    # Stock udev mounts the vfat stick by filesystem UUID (e.g.
    # /media/4E41-434A), not by a fixed name. Pick the first vfat mount that
    # actually carries a supported audio file (mms.conf product_audio_filetypes).
    for mp in $(awk '$3 == "vfat" {print $2}' "$proc_root/mounts" 2>/dev/null || true); do
        if find "$mp" -maxdepth 4 -type f 2>/dev/null |
            grep -Eiq '\.(mp3|mp2|ogg|wav|wma|aac|m4a|m4b)$'; then
            echo "$mp"
            return 0
        fi
    done
    return 1
}

jukebox_seeded_dir() {
    if [ -d "$media_root/datastore_rw/jukebox" ] && \
       find "$media_root/datastore_rw/jukebox" -maxdepth 4 -type f 2>/dev/null |
           grep -Eiq '\.(mp3|mp2|ogg|wav|wma|aac|m4a|m4b)$'; then
        echo "$media_root/datastore_rw/jukebox"
        return 0
    fi
    return 1
}

device_is_ext4() {
    # Skip non-media ext4 LUNs (auto-persist / owner-nav map) before attempting
    # a fallback vfat mount, even if they are not mounted yet or sit under
    # /media/nav/map. Check the ext2/3/4 superblock magic 0xEF53 at +1080.
    _die_dev=$1
    [ -r "$_die_dev" ] || return 1
    if command -v hexdump >/dev/null 2>&1; then
        _die_magic=$(dd if="$_die_dev" bs=1 skip=1080 count=2 2>/dev/null \
            | hexdump -ve '1/1 "%02x"' 2>/dev/null)
    elif command -v od >/dev/null 2>&1; then
        _die_magic=$(dd if="$_die_dev" bs=1 skip=1080 count=2 2>/dev/null \
            | od -An -tx1 2>/dev/null | tr -d ' \n')
    else
        return 1
    fi
    [ "$_die_magic" = "53ef" ]
}

device_read_hex() {
    _drh_dev=$1
    _drh_skip=$2
    _drh_count=$3
    if command -v hexdump >/dev/null 2>&1; then
        dd if="$_drh_dev" bs=1 skip="$_drh_skip" count="$_drh_count" 2>/dev/null \
            | hexdump -ve '1/1 "%02x"' 2>/dev/null
    elif command -v od >/dev/null 2>&1; then
        dd if="$_drh_dev" bs=1 skip="$_drh_skip" count="$_drh_count" 2>/dev/null \
            | od -An -tx1 2>/dev/null | tr -d ' \n'
    fi
}

device_is_vfat() {
    # Positive FAT identification: boot signature 0x55AA at +510, and the
    # OEM/FS type "FAT" at +54 (FAT12/16) or +82 (FAT32). Combined USB LUNs
    # may place the MP3 stick on sda, sdb, or sdc; letter order is not used.
    _div_dev=$1
    [ -r "$_div_dev" ] || return 1
    _div_sig=$(device_read_hex "$_div_dev" 510 2)
    [ "$_div_sig" = "55aa" ] || return 1
    _div_fat16=$(dd if="$_div_dev" bs=1 skip=54 count=3 2>/dev/null || true)
    _div_fat32=$(dd if="$_div_dev" bs=1 skip=82 count=3 2>/dev/null || true)
    [ "$_div_fat16" = "FAT" ] || [ "$_div_fat32" = "FAT" ]
}

pick_vfat_lun() {
    # First vfat whole-disk or first-partition LUN among sd* devices.
    for _pvl_sys in "$sys_block"/sd? "$sys_block"/sd??; do
        [ -e "$_pvl_sys" ] || continue
        _pvl_name=${_pvl_sys##*/}
        _pvl_dev="$dev_root/$_pvl_name"
        [ -e "$_pvl_dev" ] || continue
        if device_mounted_non_media "$_pvl_dev"; then
            continue
        fi
        if device_is_ext4 "$_pvl_dev"; then
            continue
        fi
        if device_is_vfat "$_pvl_dev"; then
            echo "$_pvl_dev"
            return 0
        fi
        if [ -e "${_pvl_dev}1" ] && device_is_vfat "${_pvl_dev}1"; then
            echo "${_pvl_dev}1"
            return 0
        fi
    done
    return 1
}

device_mounted_non_media() {
    dev=$1
    awk -v d="$dev" -v mr="$media_root" '
        ($1 == d || (index($1, d) == 1 && substr($1, length(d) + 1) ~ /^[0-9]+$/)) &&
        ($2 != mr && index($2, mr "/") != 1) { found=1; exit }
        END { exit !found }
    ' "$proc_root/mounts" 2>/dev/null
}

jukebox_mms_owned() {
    "$bin_dir/dbus-send" --system --print-reply --reply-timeout=1000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner \
        string:com.contiautomotive.Multimedia 2>/dev/null | grep -q 'boolean true'
}

case "${1:-}" in
prepare)
    stock=${2:?}
    out=${3:?}
    picked=$(pick_card) || exit 2
    # PulseAudio can start before udev coldplug has loaded snd-usb-audio and
    # probed the card (gated runs: PA chose the pipe sink while the USB card
    # appeared only later). Wait a bounded time for a USB playback card to
    # appear instead of deciding the sink from that early snapshot; the
    # drop-in raises TimeoutStartSec to 300 for this ExecStartPre. A forced
    # card never waits (pick_card always returns non-empty for it), and
    # NAC_NATIVE_AUDIO_CARD_WAIT=0 disables the wait.
    card_wait=${NAC_NATIVE_AUDIO_CARD_WAIT:-120}
    case $card_wait in ''|*[!0-9]*) card_wait=120 ;; esac
    waited=0
    while [ -z "$picked" ] && [ "$waited" -lt "$card_wait" ]; do
        sleep 1
        waited=$((waited + 1))
        picked=$(pick_card) || exit 2
    done
    if [ "$waited" -gt 0 ]; then
        if [ -n "$picked" ]; then
            echo "NAC_NATIVE_AUDIO_CARD_WAIT waited=${waited}s found=1 picked=$picked"
        else
            echo "NAC_NATIVE_AUDIO_CARD_WAIT waited=${waited}s found=0"
        fi
    fi
    card=${picked%%:*}
    pcm=${picked#*:}
    if [ -z "$picked" ]; then card=; pcm=; fi
    # The ALSA sink is generated only when the picked card really has a
    # playback PCM (any of the card_playback_pcm evidences). A forced card
    # that is capture-only used to emit hw:N,0 anyway, and the leading
    # .fail then aborted PulseAudio startup instead of keeping the proven
    # pipe-sink fallback.
    use_alsa=0
    if [ -n "$card" ]; then
        playback_pcm=$(card_playback_pcm "$card")
        if [ -n "$playback_pcm" ]; then
            use_alsa=1
            pcm=$playback_pcm
        fi
    fi
    tmp=$(mktemp "$out.XXXXXX")
    trap 'rm -f "$tmp"' EXIT
    {
        echo '.fail'
        # Wave 4 clients address ESAI by name. Give the safe backend that
        # name directly so no ESAI DMA or optional remap module is needed.
        if [ "$use_alsa" = 1 ]; then
            echo "load-module module-alsa-sink sink_name=alsa_output.hw_imxesai_0 device=hw:$card,$pcm ignore_dB=1 tsched=0"
        else
            echo 'load-module module-pipe-sink file=/tmp/nac-native-audio.pcm sink_name=alsa_output.hw_imxesai_0 format=s16le rate=44100 channels=2'
        fi
        echo 'set-default-sink alsa_output.hw_imxesai_0'
        echo 'load-module module-native-protocol-unix'
    } >"$tmp"
    mv -f "$tmp" "$out"
    if [ "$use_alsa" = 1 ]; then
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
        echo "NAC_NATIVE_AUDIO_READY socket=$socket sink=alsa_output.hw_imxesai_0 driver=module-pipe-sink"
        exit 0
    fi
    echo "NAC_NATIVE_AUDIO_UNREADY reason=no-native-sink sockets=$sinks"
    exit 1
    ;;
jukebox)
    mkdir -p "$media_root/nac-jukebox" "$media_root/datastore_rw/jukebox" \
             "$var_lib/mms" "$tmp_dir/mms" "$tmp_dir/oip-media" "$tmp_dir/nac" 2>/dev/null
    has_media_user=0
    if "$id_bin" media >/dev/null 2>&1; then
        has_media_user=1
        "$chown_bin" media:media "$var_lib/mms" "$tmp_dir/mms" "$tmp_dir/oip-media" 2>/dev/null || true
    fi
    "$chmod_bin" 0770 "$var_lib/mms" 2>/dev/null || true
    "$chmod_bin" 2770 "$tmp_dir/mms" "$tmp_dir/oip-media" 2>/dev/null || true
    "$chmod_bin" 0755 "$tmp_dir/nac" 2>/dev/null || true
    mount_dir=
    source_kind=
    seen_vfat=0
    skipped_non_media=0
    jukebox_wait=${NAC_NATIVE_JUKEBOX_WAIT:-30}
    case $jukebox_wait in ''|*[!0-9]*) jukebox_wait=30 ;; esac
    i=0
    while [ "$i" -lt "$jukebox_wait" ]; do
        mount_dir=$(jukebox_mounted_dir 2>/dev/null || true)
        if [ -n "$mount_dir" ]; then
            source_kind=stock-udev
            mount_src=$(awk -v mp="$mount_dir" '$2 == mp { print $1; exit }' \
                "$proc_root/mounts" 2>/dev/null || true)
            echo "NAC_NATIVE_JUKEBOX_MOUNT device=${mount_src:-vfat} mount=$mount_dir fs=vfat source=stock-udev"
            break
        fi
        if pick_vfat_lun >/dev/null 2>&1; then
            # Leave stock udev time to finish 50-mount-usb.rules (it uses
            # /media/<ID_FS_UUID>) before falling back to a private mount.
            seen_vfat=$((seen_vfat + 1))
            [ "$seen_vfat" -ge 12 ] && break
        fi
        i=$((i+1))
        sleep 1
    done
    if [ -z "$mount_dir" ]; then
        for sys in "$sys_block"/sd? "$sys_block"/sd??; do
            [ -e "$sys" ] || continue
            name=${sys##*/}
            [ -e "$dev_root/$name" ] || continue
            if device_mounted_non_media "$dev_root/$name"; then
                echo "NAC_NATIVE_JUKEBOX_SKIP_DEVICE device=$dev_root/$name reason=mounted-non-media"
                skipped_non_media=1
                continue
            fi
            if device_is_ext4 "$dev_root/$name"; then
                echo "NAC_NATIVE_JUKEBOX_SKIP_DEVICE device=$dev_root/$name reason=ext4-non-media"
                skipped_non_media=1
            fi
        done
        device=$(pick_vfat_lun 2>/dev/null || true)
        if [ -n "$device" ]; then
            if "$mount_bin" -t vfat -o ro "$device" "$media_root/nac-jukebox" 2>/dev/null; then
                mount_dir="$media_root/nac-jukebox"
                source_kind=fallback
                echo "NAC_NATIVE_JUKEBOX_MOUNT device=$device mount=$mount_dir fs=vfat source=fallback"
            else
                echo "NAC_NATIVE_JUKEBOX_MOUNT_FAIL device=$device"
            fi
        fi
    fi
    if [ -z "$mount_dir" ]; then
        if mount_dir=$(jukebox_seeded_dir 2>/dev/null); then
            source_kind=seeded
            echo "NAC_NATIVE_JUKEBOX_MOUNT device=none mount=$mount_dir fs=existing source=seeded"
        fi
    fi
    if [ -z "$mount_dir" ]; then
        _have_sd=0
        for sys in "$sys_block"/sd? "$sys_block"/sd??; do
            [ -e "$sys" ] || continue
            _have_sd=1
            break
        done
        if [ "$_have_sd" = 0 ] || [ "$skipped_non_media" = 1 ]; then
            echo 'NAC_NATIVE_JUKEBOX_NO_USB reason=no-sd-device'
        else
            echo 'NAC_NATIVE_JUKEBOX_NO_MP3'
        fi
        exit 0
    fi

    tracks=$(find "$mount_dir" -maxdepth 6 -type f 2>/dev/null |
             grep -Ei '\.(mp3|mp2|ogg|wav|wma|aac|m4a|m4b)$')
    mp3=$(printf '%s\n' "$tracks" | sed -n '1p')
    if [ -n "$mp3" ]; then
        mp3_count=$(printf '%s\n' "$tracks" | grep -c . | tr -d ' ')
        case $mp3 in
            *.[Mm][Pp]3) echo "NAC_NATIVE_JUKEBOX_MP3 path=$mp3 bytes=$(wc -c <"$mp3" | tr -d ' ') count=${mp3_count:-0}" ;;
            *) echo "NAC_NATIVE_JUKEBOX_AUDIO path=$mp3 bytes=$(wc -c <"$mp3" | tr -d ' ') count=${mp3_count:-0}" ;;
        esac
        if [ -x "$bin_dir/mms" ] && [ -x "$bin_dir/media-player" ]; then
            echo 'NAC_NATIVE_JUKEBOX_INDEXER mms=/usr/bin/mms bin=/usr/bin/media-player root=/media/datastore_rw/jukebox'
        else
            echo 'NAC_NATIVE_JUKEBOX_NO_INDEXER reason=shipped_binary_missing'
            exit 0
        fi
    else
        echo 'NAC_NATIVE_JUKEBOX_NO_MP3'
        exit 0
    fi

    # The shipped indexer walks /etc/mms.conf jukebox_path. Mirror the USB
    # mount there read-only (bind mount first, copy fallback) so the DB rows
    # carry the canonical /media/datastore_rw/jukebox paths.
    if [ "$mount_dir" != "$media_root/datastore_rw/jukebox" ]; then
        stage_mode=
        if awk -v src="$mount_dir" -v dst="$media_root/datastore_rw/jukebox" \
            '$1 == src && $2 == dst { found=1 } END { exit !found }' "$proc_root/mounts" 2>/dev/null; then
            stage_mode=existing-bind
        elif "$mount_bin" --bind "$mount_dir" "$media_root/datastore_rw/jukebox" 2>/dev/null; then
            stage_mode=bind
            "$mount_bin" -o remount,ro,bind "$media_root/datastore_rw/jukebox" 2>/dev/null || true
        elif cp -a "$mount_dir"/. "$media_root/datastore_rw/jukebox/" 2>/dev/null; then
            stage_mode=copy
        fi
        echo "NAC_NATIVE_JUKEBOX_STAGE path=$media_root/datastore_rw/jukebox source=$mount_dir mode=${stage_mode:-failed}"
        if [ -z "$stage_mode" ]; then
            echo 'NAC_NATIVE_JUKEBOX_STAGE_FAIL reason=stage-failed'
            exit 1
        fi
    else
        echo "NAC_NATIVE_JUKEBOX_STAGE path=$media_root/datastore_rw/jukebox source=$mount_dir mode=seeded"
    fi

    # mms owns com.contiautomotive.Multimedia and serves ListDevices; wait for
    # its name before starting the shipped resident indexer under the
    # jukebox-player argv[0] alias (the only starter missing in this image).
    mms_wait=${NAC_MMS_BOOT_WAIT:-120}
    case $mms_wait in ''|*[!0-9]*) mms_wait=120 ;; esac
    i=0
    while [ "$i" -lt "$mms_wait" ]; do
        jukebox_mms_owned && break
        i=$((i + 1))
        sleep 1
    done
    mms_owned=0
    jukebox_mms_owned && mms_owned=1
    echo "NAC_MMS_JUKEBOX_MMS owned=$mms_owned waited=${i}s pid=$($pidof_bin mms 2>/dev/null | awk '{print $1}')"
    if [ "$mms_owned" != 1 ]; then
        echo 'NAC_MMS_JUKEBOX_SKIP reason=no_mms_owner'
        exit 1
    fi

    alias="$tmp_dir/nac/jukebox-player"
    if ! ln -sf "$bin_dir/media-player" "$alias" 2>/dev/null; then
        echo "NAC_NATIVE_JUKEBOX_ALIAS_FAIL path=$alias"
        exit 1
    fi
    log="$tmp_dir/nac-jukebox-player.log"
    : > "$log"
    if [ "$has_media_user" = 1 ]; then
        "$chown_bin" media:media "$log" 2>/dev/null || true
        "$chmod_bin" 0664 "$log" 2>/dev/null || true
        for existing_db in "$var_lib/mms"/jukebox.db*; do
            [ -e "$existing_db" ] || continue
            "$chown_bin" media:media "$existing_db" 2>/dev/null || true
            "$chmod_bin" 0660 "$existing_db" 2>/dev/null || true
        done
    fi
    if [ "$has_media_user" = 1 ] && [ -x "$su_bin" ]; then
        jukebox_user=media
        "$su_bin" -s /bin/sh media -c \
            "umask 007; exec '$busybox_bin' env -i PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME='$var_lib/mms' DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket DBUS_SESSION_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket PULSE_RUNTIME_PATH=/var/run/pulse '$alias' -u jukebox" \
            >"$log" 2>&1 &
    else
        jukebox_user=root
        "$busybox_bin" env -i \
            PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root \
            DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket \
            DBUS_SESSION_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket \
            PULSE_RUNTIME_PATH=/var/run/pulse \
            "$alias" -u jukebox >"$log" 2>&1 &
    fi
    idx=$!
    echo "$idx" > "$tmp_dir/nac-jukebox-player.pid"
    mkdir -p "$run_dir/nac-full" 2>/dev/null
    : > "$run_dir/nac-full/jukebox-armed"
    echo "NAC_MMS_JUKEBOX_USER user=$jukebox_user"
    echo "NAC_MMS_JUKEBOX_START pid=$idx alias=jukebox-player uuid=jukebox bin=$bin_dir/media-player args=-u jukebox root=$media_root/datastore_rw/jukebox s1_gap=no_shipped_starter_in_image"
    sleep 1
    if kill -0 "$idx" 2>/dev/null; then
        echo "NAC_MMS_JUKEBOX_ALIVE pid=$idx"
    else
        echo "NAC_MMS_JUKEBOX_EXITED pid=$idx"
        head -n 8 "$log" 2>/dev/null | sed 's/^/NAC_MMS_JUKEBOX_LOG /'
    fi

    attempt=0
    reply=
    rc=1
    list_attempts=${NAC_MMS_JUKEBOX_LIST_ATTEMPTS:-30}
    case $list_attempts in ''|*[!0-9]*) list_attempts=30 ;; esac
    [ "$list_attempts" -ge 1 ] || list_attempts=1
    while [ "$attempt" -lt "$list_attempts" ]; do
        attempt=$((attempt + 1))
        rc=0
        reply=$("$bin_dir/dbus-send" --system --print-reply --reply-timeout=2000 \
            --dest=com.contiautomotive.Multimedia /com/contiautomotive/Multimedia \
            com.contiautomotive.Multimedia.Manager.ListDevices int32:0 2>&1) || rc=$?
        if [ "$attempt" -le 3 ]; then
            echo "NAC_MMS_JUKEBOX_PROBE attempt=$attempt rc=$rc reply=$(printf '%s' "$reply" | head -n 2 | tr '\n' ';')"
        fi
        if [ "$rc" = 0 ] && printf '%s\n' "$reply" | awk '
            /struct \{/ { inside=1 }
            inside && $1=="string" && $2=="\"jukebox\"" { matched=1 }
            /\}/ { if (inside && matched) found=1; inside=matched=0 }
            END { exit !found }'; then
            echo "NAC_MMS_JUKEBOX_LISTED pid=$idx attempt=$attempt"
            if [ "$has_media_user" = 1 ]; then
                for existing_db in "$var_lib/mms"/jukebox.db*; do
                    [ -e "$existing_db" ] || continue
                    "$chown_bin" media:media "$existing_db" 2>/dev/null || true
                    "$chmod_bin" 0660 "$existing_db" 2>/dev/null || true
                done
            fi
            printf '%s\n' "$reply" | sed 's/^/NAC_MMS_JUKEBOX_REPLY /'
            exit 0
        fi
        if ! kill -0 "$idx" 2>/dev/null; then
            break
        fi
        sleep 1
    done
    echo "NAC_MMS_JUKEBOX_UNCONFIRMED pid=$idx attempt=$attempt rc=$rc"
    if [ -s "$log" ]; then
        tail -12 "$log" 2>/dev/null | sed 's/^/NAC_MMS_JUKEBOX_LOG /'
    fi
    exit 1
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
        playback_pcm=$(card_playback_pcm "$n")
        echo "NAC_NATIVE_ALSA_CARD index=$n id=$id pcm0p=$pcm playback=${playback_pcm:-none}"
    done
    echo "NAC_NATIVE_ALSA_SINK_CARD=$(pick_card 2>/dev/null || true)"
    echo "NAC_NATIVE_SND_DEVICES=$(ls "$snd_root" 2>/dev/null | tr '\n' ',' || true)"
    echo "NAC_NATIVE_ASOUND_PCM=$(tr '\n' ';' <"$asound/pcm" 2>/dev/null || echo none)"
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
