#!/bin/sh
# 20-vehicle-status.sh - W2 mock vehicle/sensor stack (sourced by rt-start.sh).
#
# Starts one long-lived guest helper, libNacMockVehicle.so, preloaded into a
# sacrificial busybox sleep.  The helper owns the shipped sensor-framework
# names (com.contiautomotive.sensor / .sensorserver), serves the real
# ISensorServer + ISensorConnection interfaces and a peer D-Bus server at
# unix:path=/tmp/nac-sensor-bus, so CarInfo, UIFwkMasterProcess, Drive and
# Climate receive mock values through their normal service path.  It also
# calls real CarInfo SetTime so the stock HMI clock is valid and advancing.
#
# This file must return promptly; the helper is backgrounded.  Markers:
#   NAC_MOCK_VEHICLE_* / NAC_MOCK_STATUSLINE_* (from the helper)
#   NAC_RT_SERVICE_HOOK 20-vehicle-status.sh (from the loader)

NAC_MOCK_VEHICLE_SECS=${NAC_MOCK_VEHICLE_SECS:-36000}
NAC_MOCK_VEHICLE_SIGNALS=${NAC_MOCK_VEHICLE_SIGNALS:-}
NAC_MOCK_VEHICLE_CLOCK=${NAC_MOCK_VEHICLE_CLOCK:-1}
# Wire signal 405 (outside temperature): the raw BSI byte the helper serves
# for id 405. Forwarded explicitly at the helper launch below (the run9 §1.2
# lead, notes/exttemp-run9-2026-12-07.md): a knob that is only present in the
# guest shell environment is dropped at the helper launch, so the launch list
# is the contract. Empty/unset keeps the helper's own default (185).
NAC_MOCK_EXT_TEMP_RAW=${NAC_MOCK_EXT_TEMP_RAW:-}
# One bounded broker round by default. The broker is a visibility link, not a
# data path; repeating allocate/startSession every few seconds wedges the
# master. 0 disables, max 5.
NAC_MOCK_BROKER_ROUNDS=${NAC_MOCK_BROKER_ROUNDS:-1}
# Vehicle profile (tools/vehicle_profile.py): "auto" keeps the historical
# neutral mock; "ice" is the owner's car and reports no EV powertrain.
NAC_MOCK_VEHICLE_POWERTRAIN=${NAC_MOCK_VEHICLE_POWERTRAIN:-auto}

if [ ! -e /tmp/nac/libNacMockVehicle.so ]; then
    echo "NAC_MOCK_VEHICLE_MISSING path=/tmp/nac/libNacMockVehicle.so"
    echo "NAC_MOCK_STATUSLINE_HOOK missing=libNacMockVehicle.so"
    return 0
fi

# A previous run of this hook (or a manual probe) may have left the helper up.
if [ -f /tmp/nac-mock-vehicle.pid ]; then
    old=$(cat /tmp/nac-mock-vehicle.pid 2>/dev/null)
    if [ -n "$old" ] && kill -0 "$old" 2>/dev/null; then
        echo "NAC_MOCK_VEHICLE_ALREADY_RUNNING pid=$old"
        echo "NAC_MOCK_STATUSLINE_HOOK already_running pid=$old"
        return 0
    fi
fi

rm -f /tmp/nac-sensor-bus 2>/dev/null

NAC_MOCK_VEHICLE_SECS="$NAC_MOCK_VEHICLE_SECS" \
NAC_MOCK_VEHICLE_SIGNALS="$NAC_MOCK_VEHICLE_SIGNALS" \
NAC_MOCK_VEHICLE_CLOCK="$NAC_MOCK_VEHICLE_CLOCK" \
NAC_MOCK_EXT_TEMP_RAW="$NAC_MOCK_EXT_TEMP_RAW" \
NAC_MOCK_VEHICLE_POWERTRAIN="$NAC_MOCK_VEHICLE_POWERTRAIN" \
NAC_MOCK_VEHICLE_VERBOSE="${NAC_MOCK_VEHICLE_VERBOSE:-1}" \
NAC_MOCK_VEHICLE_DEFAULT="$NAC_MOCK_VEHICLE_DEFAULT" \
NAC_MOCK_VEHICLE_TAGIDS="$NAC_MOCK_VEHICLE_TAGIDS" \
NAC_MOCK_VEHICLE_SENSOR_RENAME="$NAC_MOCK_VEHICLE_SENSOR_RENAME" \
NAC_MOCK_VEHICLE_PEER_RELISTEN="$NAC_MOCK_VEHICLE_PEER_RELISTEN" \
NAC_MOCK_VEHICLE_LOG_SENDS="$NAC_MOCK_VEHICLE_LOG_SENDS" \
NAC_MOCK_VEHICLE_OBSERVE="$NAC_MOCK_VEHICLE_OBSERVE" \
NAC_MOCK_BROKER_ROUNDS="$NAC_MOCK_BROKER_ROUNDS" \
LD_PRELOAD=/tmp/nac/libNacMockVehicle.so \
    /bin/busybox sleep 86400 &
pid=$!
echo "$pid" >/tmp/nac-mock-vehicle.pid
echo "NAC_MOCK_VEHICLE_STARTED pid=$pid"
echo "NAC_MOCK_STATUSLINE_HOOK started pid=$pid"
# Master/HMI PID witness: proves whether the bounded broker round preserves
# both processes. Read-only; no D-Bus traffic.
(
    i=0
    while [ "$i" -lt 10 ]; do
        m=$(cat /tmp/nac-hmi-master.pid 2>/dev/null)
        h=$(pidof HMIInternalApplication 2>/dev/null | /bin/busybox awk '{print $1}')
        echo "NAC_MOCK_PIDS t=$((i * 20))s master=${m:-none} hmi=${h:-none}"
        i=$((i + 1))
        sleep 20
    done
) &
echo "NAC_MOCK_PIDS_WATCH pid=$!"

# NSM lifecycle is deliberately NOT driven here: W1 owns master/HmiAfwk
# registration.  The ProductLcSession SetSessionState signature on this build
# is (ssii), not (si); driving it from W2 is out of scope and was removed.
return 0
