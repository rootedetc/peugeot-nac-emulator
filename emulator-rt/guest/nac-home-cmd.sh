#!/bin/sh
# nac-home-cmd.sh - deliver the stock HOME input command to the HMI.
#
# On a real NAC the HOME button is a vehicle *input command*, not a screen
# control: the master's CommandManager dispatches it to the registered client
# lines and the HMI's CCarouselHandler::sltInputCommandReceived() runs
# `getHmiCommand() == 0x20 -> ScreenManager::requestShow(HMI_2115)`
# (decomp/HMIInternalApplication.c:12132). The 320 px sidebars have no HOME
# icon (LWHDScreenUILogicZ5.qml: notification/settings only), which is why a
# click at (120,150) never returned the carousel.
#
# The shipped ClientBroker exposes the stock force-input surface for exactly
# this command:
#   dest org.ovip.uifwk  path /Public/Broker
#   iface org.ovip.uifwk.clientbroker  method sltForceInputNotification
#   args  v clientId (ClientId struct)  i command
# ClientBroker::sltForceInputNotification (libHMIMasterLib 0x3778b560) looks up
# the client's broker descriptor and calls HMIMaster::forceInputNotification
# (0x3776003c) -> CommandManager::triggerKeyboardCommand (0x377719ac) ->
# triggerCommand -> the registered lines. Nothing is drawn or faked here: the
# HMI must still perform its own requestShow and the witness still requires a
# new MenuPopup_GeneralMenuLogic requestShow after the command.
#
# Usage: nac-home-cmd.sh [command]      (default 32 = 0x20, the HOME command)
#
# Env: NAC_HOME_CLIENT_ID (default HMIInternalApplication),
#      NAC_HOME_CMD (default 32),
#      NAC_TILE_NAC_DIR (default /tmp/nac; holds libNacDbusCall.so),
#      NAC_TILE_CALL_EXE (default /bin/busybox; the preload host),
#      NAC_TILE_HOME_CMD_WAIT_MS (default 3000; reply wait).
#
# Markers: NAC_TILE_HOME_CMD_SPEC, NAC_TILE_HOME_CMD sent=0|1 ... reply=ok|<err>
NAC_BUS=${nac_bus_addr:-${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}}
NAC_DIR=${NAC_TILE_NAC_DIR:-/tmp/nac}
CALL_EXE=${NAC_TILE_CALL_EXE:-/bin/busybox}
client=${NAC_HOME_CLIENT_ID:-HMIInternalApplication}
cmd=${1:-${NAC_HOME_CMD:-32}}
wait_ms=${NAC_TILE_HOME_CMD_WAIT_MS:-3000}

# Stock HK enable: CommandManager::checkEventGuard() returns the master's
# HKs-enabled flag (+0x90), which is 0 until HMIMaster::sltSetFirstTimeRunupIsDone
# runs (it does setHksEnabled(true), RE: 0x37760804 -> 0x3776ff64). Until then
# triggerCommand logs "HKs disabled because of event guard." and drops every
# input command BEFORE triggerFilters - exactly the apps-m8 trace
# (broker_entry -> force_input -> trigger_keyboard -> trigger_command, stop).
# Send the same stock broker method first (idempotent, data/control only).
if [ "${NAC_HOME_HK_ENABLE:-1}" = 1 ]; then
    hk_spec="org.ovip.uifwk|/Public/Broker|org.ovip.uifwk.clientbroker.sltSetFirstTimeRunupIsDone|V:s:$client"
    hk_out=$(DBUS_SYSTEM_BUS_ADDRESS="$NAC_BUS" NAC_DBUS_CALL="$hk_spec" \
          NAC_DBUS_CALL_WAIT_MS="$wait_ms" \
          LD_PRELOAD="$NAC_DIR/libNacDbusCall.so" "$CALL_EXE" true 2>&1)
    if echo "$hk_out" | grep -q 'REPLY ok'; then
        echo "NAC_TILE_HK_ENABLE client=$client reply=ok"
    elif echo "$hk_out" | grep -q 'REPLY error='; then
        echo "NAC_TILE_HK_ENABLE client=$client $(echo "$hk_out" | grep -o 'REPLY error=[^ ]*' | head -n 1)"
    else
        echo "NAC_TILE_HK_ENABLE client=$client reply=no-output"
    fi
fi

# Opt-in HOME finalizer marker: only this marker lets the HMI-side shim call
# the stock CCarouselHandler::openCarousel in place of the broken stock
# QDBusVariant demarshal. The marker is consumed by that shim.
if [ "${NAC_HOME_HMI_DIRECT:-0}" = "1" ]; then
    mkdir -p /tmp/nac 2>/dev/null
    : > /tmp/nac/home-direct.arm 2>/dev/null
    echo "NAC_TILE_HOME_HMI_DIRECT_ARM path=/tmp/nac/home-direct.arm"
fi

spec="org.ovip.uifwk|/Public/Broker|org.ovip.uifwk.clientbroker.sltForceInputNotification|V:s:$client|i:$cmd"
echo "NAC_TILE_HOME_CMD_SPEC dest=org.ovip.uifwk path=/Public/Broker method=sltForceInputNotification client=$client command=$cmd"

out=$(DBUS_SYSTEM_BUS_ADDRESS="$NAC_BUS" NAC_DBUS_CALL="$spec" \
      NAC_DBUS_CALL_WAIT_MS="$wait_ms" \
      LD_PRELOAD="$NAC_DIR/libNacDbusCall.so" "$CALL_EXE" true 2>&1)

if echo "$out" | grep -q 'REPLY ok'; then
    echo "NAC_TILE_HOME_CMD sent=1 command=$cmd client=$client reply=ok"
    exit 0
fi
if echo "$out" | grep -q 'REPLY error='; then
    echo "NAC_TILE_HOME_CMD sent=0 command=$cmd client=$client $(echo "$out" | grep -o 'REPLY error=[^ ]*' | head -n 1)"
    exit 1
fi
echo "NAC_TILE_HOME_CMD sent=0 command=$cmd client=$client reply=no-output"
exit 1
