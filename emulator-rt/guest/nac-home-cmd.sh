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
#      NAC_HOME_CMD_MODE=dbus|vuc (default dbus). `vuc` writes the faithful
#        5-byte vehicle frame {0f,01,24,05,01} to /dev/vuc_key, the ingress
#        CommandReader::readCommand() reads in the car. The frame sets the
#        shipped SSW triple to (1,0x24,5), which is the carousel's own
#        registered line; the broker path cannot express byte[1]=1.
#      NAC_HOME_VUC_NODE (default /dev/vuc_key; /dev/vuc_sim is write-only),
#      NAC_HOME_VUC_REQUIRE_FD=1 (default): fail closed when the master does
#        not hold the node open, because a write with no reader is not delivery.
#      NAC_TILE_NAC_DIR (default /tmp/nac; holds libNacDbusCall.so),
#      NAC_TILE_CALL_EXE (default /bin/busybox; the preload host),
#      NAC_TILE_HOME_CMD_WAIT_MS (default 3000; reply wait).
#
# Markers: NAC_TILE_HOME_CMD_SPEC, NAC_TILE_HOME_CMD sent=0|1 ... reply=ok|<err>
#          NAC_TILE_HOME_VUC_PRE ... vuc_key_fds=<n> (vuc mode)
#          NAC_TILE_HOME_VUC frame=0f01240501 node=<path> write_rc=<n> (vuc mode)
NAC_BUS=${nac_bus_addr:-${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}}
NAC_DIR=${NAC_TILE_NAC_DIR:-/tmp/nac}
CALL_EXE=${NAC_TILE_CALL_EXE:-/bin/busybox}
client=${NAC_HOME_CLIENT_ID:-HMIInternalApplication}
cmd=${1:-${NAC_HOME_CMD:-32}}
wait_ms=${NAC_TILE_HOME_CMD_WAIT_MS:-3000}
mode=${NAC_HOME_CMD_MODE:-dbus}
vuc_node=${NAC_HOME_VUC_NODE:-/dev/vuc_key}
vuc_require_fd=${NAC_HOME_VUC_REQUIRE_FD:-1}
vuc_fallback=${NAC_HOME_VUC_FALLBACK:-0}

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

# Faithful vehicle ingress: a real HOME press is a five-byte frame on
# /dev/vuc_key (CommandReader::readCommand -> CommandManager::commandReceived).
# The shipped triggerCommand derives the SSW triple from bytes 1..3, so only
# this frame carries (1,0x24,5); the broker path always sends byte[1]=0.
# The node is created by the stock oip/ntw.ko, which hmi-start must load before
# the master starts (NAC_RT_VUC_KEY=1); a successful write with no reader is
# not delivery, so require the master's own fd unless explicitly disabled.
if [ "$mode" = vuc ]; then
    echo "NAC_TILE_HOME_CMD_SPEC dest=vehicle-frame node=$vuc_node frame=0f01240501"
    hp=$(/bin/busybox pidof UIFwkMasterProcess 2>/dev/null | /bin/busybox cut -d' ' -f1)
    fds=0
    if [ -n "$hp" ] && [ -d "/proc/$hp/fd" ]; then
        fds=$(/bin/busybox ls -l "/proc/$hp/fd" 2>/dev/null | /bin/busybox grep -ac 'vuc_key')
    fi
    if [ -c "$vuc_node" ]; then node_kind=char; elif [ -e "$vuc_node" ]; then node_kind=regular; else node_kind=absent; fi
    echo "NAC_TILE_HOME_VUC_PRE master_pid=${hp:-none} vuc_key_fds=$fds node=$vuc_node kind=$node_kind"
    if [ "$vuc_require_fd" = 1 ] && [ "$fds" -lt 1 ]; then
        echo "NAC_TILE_HOME_VUC_SKIP reason=no_master_fd node=$vuc_node kind=$node_kind"
        if [ "$vuc_fallback" = 1 ]; then
            # Labelled fallback: the same stock ClientBroker command the
            # diagnostic lane has used, delivered by the caller's D-Bus shim.
            # It is one stock dispatch; the counted requestShow still decides.
            echo "NAC_TILE_HOME_VUC_FALLBACK reason=no_master_fd mode=dbus"
        else
            echo "NAC_TILE_HOME_CMD sent=0 command=5 client=vehicle-frame mode=vuc reply=no-reader"
            exit 1
        fi
    else
        printf '\017\001\044\005\001' > "$vuc_node" 2>/dev/null
        rc=$?
        echo "NAC_TILE_HOME_VUC frame=0f01240501 node=$vuc_node write_rc=$rc"
        if [ "$rc" -eq 0 ]; then
            echo "NAC_TILE_HOME_CMD sent=1 command=5 client=vehicle-frame mode=vuc"
            exit 0
        fi
        if [ "$vuc_fallback" = 1 ]; then
            echo "NAC_TILE_HOME_VUC_FALLBACK reason=write_rc_$rc mode=dbus"
        else
            echo "NAC_TILE_HOME_CMD sent=0 command=5 client=vehicle-frame mode=vuc reply=write-rc-$rc"
            exit 1
        fi
    fi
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
