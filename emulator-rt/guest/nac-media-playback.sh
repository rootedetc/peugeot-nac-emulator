#!/bin/sh
# nac-media-playback.sh — Wave 3F objective 2 (2026-12-18): bounded live
# playback probe against the SHIPPED mms daemon (com.contiautomotive.Multimedia)
# and the stock PulseAudio null sink, in the diagnostic rt lane.
#
# Opt-in only: the witness runs this solely when SIX_MEDIA_PLAYBACK=1, via
#   chroot /mnt/root /bin/sh -c 'sh /tmp/nac/nac-media-playback.sh'
# (the same extra.cmd route nac-evidence.sh uses). Nothing here is started at
# boot; without the witness command this file is inert payload.
#
# Every printed line carries the NAC_MEDIA_PLAYBACK prefix so the witness can
# collect the markers from the serial console into media-playback.json.
# A call that fails logs its rc and reply; a marker that never appears is
# reported absent by the witness. This script never claims a playback state
# it did not read back from the real service.
#
# Read-only apart from the playback commands themselves (Play/Stop are real
# method calls on the real service — the same calls the shipped MediaApp
# would make). No files are written, no service is replaced or mocked, no
# audio is synthesized; the null sink is the stock /etc/pulse/default.pa one.

P=${NAC_MEDIA_PLAYBACK_PREFIX:-NAC_MEDIA_PLAYBACK}
BUS=${NAC_MEDIA_PLAYBACK_BUS:-unix:path=/run/dbus/system_bus_socket}
DEST=com.contiautomotive.Multimedia
OBJPATH=/com/contiautomotive/Multimedia
MGR=com.contiautomotive.Multimedia.Manager
PLB=com.contiautomotive.Multimedia.Playback
DEV=${NAC_MEDIA_PLAYBACK_DEVICE:-jukebox}
TIMEOUT_MS=${NAC_MEDIA_PLAYBACK_TIMEOUT_MS:-4000}
PLAY_SECS=${NAC_MEDIA_PLAYBACK_PLAY_SECS:-8}
PULSE_RUNTIME=${PULSE_RUNTIME_PATH:-/var/run/pulse}

PATH=/bin:/sbin:/usr/bin:/usr/sbin
export PATH
export DBUS_SYSTEM_BUS_ADDRESS="$BUS"

say() { echo "$P $*"; }

# One bounded D-Bus call; every reply line is prefixed so the witness sees
# the whole answer, not just the header. `lines` bounds the reply echo
# (the introspection XML is long; everything else is short).
call() {   # label lines interface.method [args...]
    label=$1; lines=$2; shift 2
    out=$(dbus-send --system --print-reply --reply-timeout="$TIMEOUT_MS" \
         --dest="$DEST" "$OBJPATH" "$@" 2>&1)
    rc=$?
    say "CALL $label rc=$rc"
    echo "$out" | /bin/busybox head -"$lines" | /bin/busybox sed "s/^/$P REPLY $label /"
    return $rc
}

say "START bus=$BUS dest=$DEST device=$DEV timeout_ms=$TIMEOUT_MS play_secs=$PLAY_SECS"

# 1. Does the SHIPPED mms own the name? Bounded wait, fail fast and honest.
i=0
owned=0
while [ "$i" -lt 15 ]; do
    if dbus-send --system --print-reply --reply-timeout=1000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner "string:$DEST" 2>/dev/null \
        | /bin/busybox grep -q 'boolean true'; then
        owned=1
        break
    fi
    i=$((i + 1))
    sleep 1
done
say "OWNER name=$DEST owned=$owned waited_secs=$i"
[ "$owned" = 1 ] || { say "DONE reason=no_owner"; exit 0; }

# 1b. Who owns the AudioManager name (the app's other media bus)?
if dbus-send --system --print-reply --reply-timeout=1000 \
    --dest=org.freedesktop.DBus /org/freedesktop/DBus \
    org.freedesktop.DBus.NameHasOwner "string:com.contiautomotive.Multimedia.AudioManager" \
    2>/dev/null | /bin/busybox grep -q 'boolean true'; then
    say "OWNER name=com.contiautomotive.Multimedia.AudioManager owned=1"
else
    say "OWNER name=com.contiautomotive.Multimedia.AudioManager owned=0"
fi

# 2. The real introspected surface (bounded but generous: the XML names every
#    interface and method signature, which is what the report needs instead of
#    guessed signatures).
call INTROSPECT 100 org.freedesktop.DBus.Introspectable.Introspect

# 3. The real device list (the same call MediaApp makes at launch).
call LISTDEVICES 20 "$MGR.ListDevices" int32:0

# 4. Playback state before any control call. Run A measured the (si) form
#    rejected with InvalidArgument and the daemon naming `(s)` as GetPosition's
#    expected type, so BOTH forms are attempted and every reply is recorded;
#    nothing is retried silently and no error is hidden.
call STATUS_BEFORE_SI 8 "$PLB.GetPlaybackStatus" "string:$DEV" int32:0
call STATUS_BEFORE_S 8 "$PLB.GetPlaybackStatus" "string:$DEV"

# 5. Real play command on the real service, then read the state back twice
#    with a gap, so position advancement is measured, not assumed.
call PLAY_SI 8 "$PLB.Play" "string:$DEV" int32:0
call PLAY_S 8 "$PLB.Play" "string:$DEV"
sleep "$PLAY_SECS"
call STATUS_DURING_SI 8 "$PLB.GetPlaybackStatus" "string:$DEV" int32:0
call STATUS_DURING_S 8 "$PLB.GetPlaybackStatus" "string:$DEV"
call POSITION_1 8 "$PLB.GetPosition" "string:$DEV"
sleep 3
call POSITION_2 8 "$PLB.GetPosition" "string:$DEV"

# 6. Stock PulseAudio null sink: candidate sockets, the stock pactl when the
#    rootfs ships it, and the process table. Absence is a measured fact.
for sock in "$PULSE_RUNTIME/native" /run/pulse/native /tmp/pulse-native \
            "${XDG_RUNTIME_DIR:-/nonexistent}/pulse/native"; do
    if [ -S "$sock" ]; then
        say "PULSE_SOCKET path=$sock present=1"
    else
        say "PULSE_SOCKET path=$sock present=0"
    fi
done
if command -v pactl >/dev/null 2>&1; then
    say "PULSE_PACTL present=1"
    for sock in "$PULSE_RUNTIME/native" /run/pulse/native; do
        [ -S "$sock" ] || continue
        pactl -s "unix:$sock" list short sinks 2>&1 \
            | /bin/busybox head -8 | /bin/busybox sed "s/^/$P PULSE_SINKS /"
        pactl -s "unix:$sock" list short sink-inputs 2>&1 \
            | /bin/busybox head -8 | /bin/busybox sed "s/^/$P PULSE_SINK_INPUTS /"
    done
else
    say "PULSE_PACTL present=0"
fi
for d in /proc/[0-9]*; do
    [ -r "$d/comm" ] || continue
    c=$(/bin/busybox cat "$d/comm" 2>/dev/null)
    case "$c" in
        *pulse*|*audio*) say "PULSE_PROC pid=${d#/proc/} comm=$c" ;;
    esac
done

# 7. Stop and read the state back once more (both forms again).
call STOP_SI 8 "$PLB.Stop" "string:$DEV" int32:0
call STOP_S 8 "$PLB.Stop" "string:$DEV"
call STATUS_AFTER_S 8 "$PLB.GetPlaybackStatus" "string:$DEV"

say "DONE reason=completed"
exit 0
