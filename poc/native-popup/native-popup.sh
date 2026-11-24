#!/bin/sh
# native-popup.sh — show a native NAC alert with arbitrary text.
#
# Uses the stock HMI internal application's system-bus service:
#   com.ovip.uifwk.internalApplicationService
#   /com/ovip/uifwk/internalApplicationService
#   sltRequestShowFOMPopup(title, message, imagePath, identifier)
#
# The handler (CForgeOfMobHandler::requestShowFOMPopup) stores the three strings and
# requests the stock ForgeOfMobility PopupScreen
# (qml/ForgeOfMob/FORGE_0007SkinLogic.qml), so the text is shown in the car's own UI.
# No QML/binary patch, no HMI restart, no persistent write.
#
# Usage:
#   sh native-popup.sh [TITLE] [MESSAGE] [IMAGE_PATH] [IDENTIFIER]
#   sh native-popup.sh --check          # service/interface diagnostics only
#   sh native-popup.sh --help
#
# Examples:
#   sh native-popup.sh "Hello" "World from the payload"
#   sh native-popup.sh "Payloads" "Manager loaded" file:///tmp/hello.png 1
#
# Environment overrides:
#   NAC_POPUP_BUS / NAC_POPUP_PATH / NAC_POPUP_IFACE   D-Bus names
#   NAC_DBUS_SEND                                      path to dbus-send
#   DBUS_SYSTEM_BUS_ADDRESS                            default /run/dbus/system_bus_socket
#
# Exit codes: 0 ok, 2 bad args, 3 service not owned, 4 dbus call failed, 127 no dbus-send.
set -u

# call_usermodehelper spawns the exploit's shell with an empty environment; make sure
# the script's own helpers (grep/head/sleep) resolve even if PATH was not inherited.
PATH="${PATH:-/bin:/usr/bin:/sbin:/usr/sbin}"
export PATH

BUS="${NAC_POPUP_BUS:-com.ovip.uifwk.internalApplicationService}"
OBJ="${NAC_POPUP_PATH:-/com/ovip/uifwk/internalApplicationService}"
IFACE="${NAC_POPUP_IFACE:-com.ovip.uifwk.internalApplicationService}"
METHOD="sltRequestShowFOMPopup"
DBUS_SEND="${NAC_DBUS_SEND:-}"

usage() {
    cat <<EOF
native-popup.sh — native NAC alert (stock FOM PopupScreen) with arbitrary text

Usage:
  sh native-popup.sh [TITLE] [MESSAGE] [IMAGE_PATH] [IDENTIFIER]
  sh native-popup.sh --check
  sh native-popup.sh --help

Defaults: TITLE="Hello" MESSAGE="World from the payload" IMAGE="" ID=1
IMAGE_PATH may be empty or a path/URL, e.g. file:///tmp/hello.png
IDENTIFIER is a non-negative int32 (the FOM handler ignores it).

D-Bus target:
  $BUS
  $OBJ
  $IFACE.$METHOD
EOF
}

case "${1:-}" in
    -h|--help) usage; exit 0 ;;
esac

# --- locate dbus-send -------------------------------------------------------
if [ -z "$DBUS_SEND" ]; then
    if command -v dbus-send >/dev/null 2>&1; then
        DBUS_SEND=$(command -v dbus-send)
    elif [ -x /usr/bin/dbus-send ]; then
        DBUS_SEND=/usr/bin/dbus-send
    elif [ -x /bin/dbus-send ]; then
        DBUS_SEND=/bin/dbus-send
    else
        echo "error: dbus-send not found" >&2
        exit 127
    fi
fi

# The car's bus is the standard system socket; set it explicitly for shells
# spawned by call_usermodehelper (envp is empty there).
: "${DBUS_SYSTEM_BUS_ADDRESS:=unix:path=/run/dbus/system_bus_socket}"
export DBUS_SYSTEM_BUS_ADDRESS

has_owner() {
    "$DBUS_SEND" --system --print-reply --reply-timeout=2000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner "string:$BUS" 2>/dev/null \
        | grep -q 'boolean true'
}

wait_owner() {
    n=0
    while [ "$n" -lt 20 ]; do
        if has_owner; then return 0; fi
        n=$((n + 1))
        sleep 1
    done
    return 1
}

show_check() {
    echo "dbus-send: $DBUS_SEND"
    echo "bus address: $DBUS_SYSTEM_BUS_ADDRESS"
    echo "target: $BUS $OBJ $IFACE.$METHOD"
    if wait_owner; then
        echo "service: OWNED"
    else
        echo "service: NOT OWNED (HMI not running, or the name differs on this boot)"
        return 3
    fi
    echo "--- introspection (method presence) ---"
    "$DBUS_SEND" --system --print-reply --reply-timeout=2000 \
        --dest="$BUS" "$OBJ" org.freedesktop.DBus.Introspectable.Introspect 2>&1 \
        | grep -E "interface name=\"$IFACE\"|$METHOD|method name=" \
        | head -20
    rc=$?
    [ "$rc" -eq 0 ] || echo "introspection unavailable (call may still work)"
    return 0
}

case "${1:-}" in
    --check) show_check; exit $? ;;
esac

TITLE="${1:-Hello}"
MESSAGE="${2:-World from the payload}"
IMAGE="${3:-}"
ID="${4:-1}"

case "$ID" in
    ''|*[!0-9]*)
        echo "error: IDENTIFIER must be a non-negative integer (got: $ID)" >&2
        exit 2
        ;;
esac

if ! wait_owner; then
    echo "error: $BUS is not owned on the system bus." >&2
    echo "  - is HMIInternalApplication running (the car's normal UI)?" >&2
    echo "  - check the name: $DBUS_SEND --system --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.NameList" >&2
    exit 3
fi

# No --print-reply: the method is annotated org.freedesktop.DBus.Method.NoReply.
"$DBUS_SEND" --system --type=method_call \
    --dest="$BUS" "$OBJ" "$IFACE.$METHOD" \
    "string:$TITLE" "string:$MESSAGE" "string:$IMAGE" "int32:$ID"
rc=$?

if [ "$rc" -eq 0 ]; then
    echo "native-popup: request sent (title=\"$TITLE\", id=$ID)"
else
    echo "native-popup: dbus-send failed (rc=$rc)" >&2
fi
exit "$rc"
