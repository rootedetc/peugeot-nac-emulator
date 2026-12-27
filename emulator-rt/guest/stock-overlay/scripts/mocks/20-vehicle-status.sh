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
# Wire signal 405 (outside temperature) raw byte; forwarded explicitly at the
# helper launch below (run9 §1.2 lead). Empty/unset keeps the helper default.
NAC_MOCK_EXT_TEMP_RAW=${NAC_MOCK_EXT_TEMP_RAW:-}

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

# The bounded B4 witness records what the stock CarInfo service reports.
case " $(cat /proc/cmdline) " in
    *" nac.statusbar_b4=1 "*) export NAC_RT_MOCK_VERBOSE=1 ;;
esac

NAC_MOCK_VEHICLE_SECS="$NAC_MOCK_VEHICLE_SECS" \
NAC_MOCK_VEHICLE_SIGNALS="$NAC_MOCK_VEHICLE_SIGNALS" \
NAC_MOCK_VEHICLE_CLOCK="$NAC_MOCK_VEHICLE_CLOCK" \
NAC_MOCK_EXT_TEMP_RAW="$NAC_MOCK_EXT_TEMP_RAW" \
NAC_MOCK_VEHICLE_VERBOSE="${NAC_MOCK_VEHICLE_VERBOSE:-0}" \
LD_PRELOAD=/tmp/nac/libNacMockVehicle.so \
    /bin/busybox sleep 86400 &
pid=$!
echo "$pid" >/tmp/nac-mock-vehicle.pid
echo "NAC_MOCK_VEHICLE_STARTED pid=$pid"
echo "NAC_MOCK_STATUSLINE_HOOK started pid=$pid"

# CarInfo's SensorProxy connects once at startup. Hold the ordering edge
# (Before=carinfo/date-time/master) until the mock actually owns the two
# sensor names, otherwise those stock clients never see a provider.
i=0
while [ "$i" -lt 30 ]; do
    if /usr/bin/dbus-send --system --print-reply --reply-timeout=1000 \
            --dest=org.freedesktop.DBus /org/freedesktop/DBus \
            org.freedesktop.DBus.NameHasOwner \
            string:com.contiautomotive.sensor 2>/dev/null | grep -q 'boolean true'; then
        break
    fi
    i=$((i + 1))
    sleep 1
done
echo "NAC_MOCK_VEHICLE_NAMES_WAIT sensor_owner=$([ "$i" -lt 30 ] && echo 1 || echo 0) wait=${i}s"
return 0
