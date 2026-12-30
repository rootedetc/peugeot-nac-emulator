#!/bin/sh
# report.sh --- W5 full-OS lane: print the systemd unit matrix and the D-Bus
# name owners to the serial console, then stop the boot lane's "watch".
#
# The report is the machine-checkable output of tools/stock_full_boot.py. It is
# a systemd unit (nac-report.service) started either after multi-user.target or
# by nac-report.timer after 240 s if multi-user never completes. It is
# read-only: no unit is started, stopped or edited, and no stock file is touched.
#
# Every line is a single console line because the emulated UART wraps at ~80
# columns. The host parser strips ANSI colour codes and reads:
#   NAC_FULLOS_SYSTEM        systemd is-system-running state
#   NAC_FULLOS_MULTIUSER     multi-user.target active state
#   NAC_FULLOS_UNIT          one watched unit (active/sub)
#   NAC_FULLOS_FAILED        one failed unit from `systemctl --failed`
#   NAC_FULLOS_NAME          one D-Bus name + owner boolean
#   NAC_FULLOS_PROC          one relevant process (pid + comm)
#   NAC_FULLOS_REPORT_DONE   final line; the host may stop QEMU
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export LANG=C LC_ALL=C
export COLUMNS=1000

exec >/dev/console 2>&1

report_begin=0
IFS=' ' read -r report_begin _uptime_rest 2>/dev/null < /proc/uptime || report_begin=0
echo "NAC_FULLOS_REPORT_BEGIN pid=$$ uptime=$report_begin"
echo "NAC_FULLOS_HOSTNAME name=$(hostname 2>/dev/null)"

# ---- W63: lane-aware wait budgets for the three journal waits ---------------
# Three bounded waits below exist to catch a marker that may still arrive. In
# the GAL-shim / stock-wayland lane (`run-native-qemu.sh --stock-os` with
# NAC_STOCK_GAL_SHIM=1, lane marker /run/nac-full/with-gal-shim) none of them
# can ever be satisfied, and the measured Slot 3/4 consoles showed them eating
# 62 s + 58 s + 26 s of a ~183 s report:
#   * nac-mock-*.service log to the serial tty, not the journal, so
#     `journalctl -u` returns nothing -> all four MOCK_READY rows are line=-
#     and the 12 x 5 s wait is pure dead time;
#   * the native-fb stream bridge is deliberately NOT staged in that lane, so
#     NAC_RT_STREAM_CONNECTED / NAC_NATIVE_FB_FRAME never appear -> the second
#     12 x 5 s wait is pure dead time;
#   * /tmp/crash_reports does not exist in the stock lane -> crash-extract.sh
#     burned its 20 x 1 s wait.
# Only the budgets change: every evidence row (MULTIUSER, UNIT, FAILED, PROC,
# NAME, MOCK_READY, HMI_STREAM, CRASH_REPORT, REPORT_DONE) still prints. Without
# the marker each budget keeps its historical value, so the legacy Xvfb lane
# (NAC_STOCK_GAL_SHIM=0) is byte-for-byte unchanged.
report_shim=0
if [ -e /run/nac-full/with-gal-shim ]; then report_shim=1; fi
if [ "$report_shim" = 1 ]; then
    report_mode=shim
    journal_iters=${NAC_FULLOS_REPORT_JOURNAL_ITERS:-2}
    journal_step=${NAC_FULLOS_REPORT_JOURNAL_STEP:-2}
    crash_wait=${NAC_FULLOS_CRASH_WAIT:-2}
else
    report_mode=legacy
    journal_iters=${NAC_FULLOS_REPORT_JOURNAL_ITERS:-12}
    journal_step=${NAC_FULLOS_REPORT_JOURNAL_STEP:-5}
    crash_wait=${NAC_FULLOS_CRASH_WAIT:-20}
fi

# The HOME profile takes one journal sample after broker completion.
if [ -e /run/nac-full/fast-cold ]; then
    journal_iters=1
    crash_wait=0
fi

# Bounded wait for a journal marker. Check first; sleep only when another
# attempt remains. A miss on the last iteration used to pay one extra
# journal_step of dead time (2 s shim / 5 s legacy) after the budget was
# already exhausted. Attempt counts and evidence rows are unchanged.
report_journal_wait() {
    _unit=$1
    _pat=$2
    _n=0
    while [ "$_n" -lt "$journal_iters" ]; do
        if /usr/bin/journalctl -u "$_unit" --no-pager -n 500 2>/dev/null |
                grep -qE "$_pat"; then
            break
        fi
        _n=$((_n + 1))
        [ "$_n" -lt "$journal_iters" ] && sleep "$journal_step"
    done
    echo "$_n"
}

# Bounded wait for systemd to finish its initial transaction. systemd 204
# answers "running" or "degraded"; both are a finished transaction. TCG boots
# this rootfs in minutes, so the budget is generous but finite.
# This image's systemctl answers "unknown" for the whole boot even while
# multi-user is active (and this unit only starts after multi-user or at the
# 240 s fallback timer), so an active multi-user target is the same
# transaction-finished fact: break on it instead of burning the full 60 s
# floor (fb0 lane, 2026-12-12: the report must finish inside the 180 s
# smoke deadline).
state=unknown
i=0
while [ "$i" -lt 90 ]; do
    state=$(systemctl is-system-running 2>/dev/null | head -n 1)
    case "$state" in
        running | degraded | starting) break ;;
    esac
    if [ "$(systemctl is-active multi-user.target 2>/dev/null | head -n 1)" = active ]; then
        state=unknown
        break
    fi
    i=$((i + 1))
    # systemd can still answer unknown while multi-user is active;
    # do not burn the whole 450 s budget on that. Proceed to the table.
    [ "$i" -ge 12 ] && break
    sleep 5
done
echo "NAC_FULLOS_SYSTEM state=${state:-unknown} waited=$((i * 5))s"

# The report can be started by the 240 s fallback timer while the master/NSM
# are still coming up. Wait for the two names the milestone needs (bounded)
# before sampling the table; a broken boot still gets its table after 300 s.
name_owned() {
    /usr/bin/dbus-send --system --print-reply --reply-timeout=3000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner "string:$1" 2>/dev/null |
        grep -q 'boolean true'
}
w=0
while [ "$w" -lt 60 ]; do
    if name_owned org.ovip.uifwk && name_owned org.genivi.NodeStateManager; then
        break
    fi
    w=$((w + 1))
    sleep 5
done
echo "NAC_FULLOS_REPORT_WAIT master_nsm_attempts=${w} waited=$((w * 5))s"

multi=$(systemctl is-active multi-user.target 2>/dev/null | head -n 1)
echo "NAC_FULLOS_MULTIUSER active=${multi:-unknown}"
if [ "$w" -lt 60 ] && [ "$multi" = active ]; then
    read -r stamp _rest < /proc/uptime
    echo "NAC_FULLOS_MILESTONE name=SERVICES_READY guest_s=$stamp"
fi
if [ -e /sys/class/net/eth0 ]; then
    echo "NAC_FULLOS_NET iface=eth0 present=1"
else
    echo "NAC_FULLOS_NET iface=eth0 present=0"
fi

# Failed units first: this is the unit status table the milestone asks for.
failed_file=/tmp/nac-fullos-failed.txt
: >"$failed_file"
systemctl list-units --failed --no-legend --no-pager --full >"$failed_file" 2>/dev/null ||
    systemctl --failed --no-legend --no-pager --full >"$failed_file" 2>/dev/null
failed_count=0
while read -r unit load active sub rest; do
    [ -n "${unit:-}" ] || continue
    failed_count=$((failed_count + 1))
    echo "NAC_FULLOS_FAILED unit=${unit} load=${load:-?} active=${active:-?} sub=${sub:-?}"
done <"$failed_file"
echo "NAC_FULLOS_FAILED_COUNT n=${failed_count}"

# Watched unit matrix. list-units --all is one systemctl call; the watch list
# is the subset the milestone names. A unit that is not loaded prints
# active=unknown.
watched="multi-user.target nac-prepare.service nac-xvfb.service
dbus.service node-state-manager.service node-startup-controller.service
ovip-sys-hmi-start-luc.service ovip-core-ssw-application-framework.service
ovip-core-ssw-display-config.service ovip-core-ssw-display-manager.service
ovip-sys-hmi-uifwksurfacemanager.service wayland.service
ovip-sys-hmi-uifwkmasterprocess.service ovip-sys-hmi-uifwkappprocess.service
ovip-sys-hmi-systemapp.service ovip-core-ssw-carinfo.service
date-and-time.service dlt.service nac-hmi-assets.service nac-broker.service
ovip-sys-conn-carplayapplication.service
ovip-sys-conn-phone-app.service ovip-sys-conn-internet-app.service
ovip-sys-veh-drive-app.service nac-connectivity-apps.service
nac-mock-phone.service nac-mock-wifi.service
oip-pi-telephonyservice.service hfc.service"
# T-CARPLAY-2: the CarPlay unit is WantedBy=unfocussed.target, which this lane
# does not pull, so without an explicit start it is merely "unknown". Start the
# SHIPPED service (the offscreen QPA comes from the zz- drop-in) and report the
# real state it reaches. Observation only: no phone is simulated, no UI drawn.
# The unit itself is not in this lane's unit pack (`preload_units` loads a
# curated set), so `systemctl start` cannot find it (active=unknown). Run the
# SHIPPED binary directly instead: this is observation of the real artifact,
# with the same offscreen QPA substitution the master/app use. No phone is
# simulated and no UI is drawn.
if [ -e /run/nac-full/fast-cold ]; then
    # The direct diagnostic bypasses systemd masks and waits eight seconds.
    echo "NAC_FULLOS_CARPLAY_DIRECT state=skipped reason=fast-cold"
elif [ -x /run/nac-full/carplay-s3.sh ]; then
    sh /run/nac-full/carplay-s3.sh
elif [ "${NAC_FULLOS_CARPLAY:-1}" = "1" ] && [ -x /usr/share/ovip/CarPlayApplication/CarPlayApplication ]; then
    # T-CARPLAY-7: opt-in display profile. When NAC_CARPLAY_PROFILE (or an
    # explicit NAC_CARPLAY_W/H/PHYS_W/PHYS_H) is set and the shim was staged
    # at /tmp/nac/libNacCarPlayProfile.so, preload it into the SHIPPED binary.
    # No NAC_CARPLAY_* set -> no preload, byte-identical stock behaviour.
    # The shim only rewrites the args of setClientProperties (see
    # emulator-rt/guest-src/nac_carplay_profile.c) and logs
    # NAC_CARPLAY_PROFILE_APPLIED; it is staged into /tmp/nac by
    # stock_full_boot.py when a profile is requested.
    _cp_preload=
    # Resolve the staged shim from either place it can land (/tmp/nac from
    # nac-full/helpers and the diagnostic /nac payload; /nac as a fallback if
    # the copy is skipped), then report the guard state unconditionally: after
    # a no-profile result this line is the evidence for WHICH half failed.
    _cp_shim=
    for _p in /tmp/nac/libNacCarPlayProfile.so /nac/libNacCarPlayProfile.so; do
        if [ -e "$_p" ]; then _cp_shim=$_p; break; fi
    done
    _cp_env="${NAC_CARPLAY_PROFILE:-}"
    for _k in NAC_CARPLAY_W NAC_CARPLAY_H NAC_CARPLAY_PHYS_W NAC_CARPLAY_PHYS_H; do
        eval "_v=\${$_k:-}"
        [ -n "$_v" ] && _cp_env="$_cp_env $_k=$_v"
    done
    echo "NAC_FULLOS_CARPLAY_GUARD env=[${_cp_env:-none}] shim=${_cp_shim:-none}"
    if [ -n "${NAC_CARPLAY_PROFILE:-}${NAC_CARPLAY_W:-}${NAC_CARPLAY_H:-}${NAC_CARPLAY_PHYS_W:-}${NAC_CARPLAY_PHYS_H:-}" ] \
        && [ -n "$_cp_shim" ]; then
        _cp_preload="LD_PRELOAD=$_cp_shim \
NAC_CARPLAY_PROFILE=${NAC_CARPLAY_PROFILE:-} \
NAC_CARPLAY_W=${NAC_CARPLAY_W:-} \
NAC_CARPLAY_H=${NAC_CARPLAY_H:-} \
NAC_CARPLAY_PHYS_W=${NAC_CARPLAY_PHYS_W:-} \
NAC_CARPLAY_PHYS_H=${NAC_CARPLAY_PHYS_H:-}"
        echo "NAC_FULLOS_CARPLAY_PROFILE profile=${NAC_CARPLAY_PROFILE:-explicit-only} preload=$_cp_shim"
    fi
    env $_cp_preload \
    DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket \
    DBUS_SESSION_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket \
    QT_QPA_PLATFORM=offscreen HOME=/home/root XDG_RUNTIME_DIR=/tmp \
        /usr/share/ovip/CarPlayApplication/CarPlayApplication -platform offscreen \
        >/tmp/nac-carplay-direct.log 2>&1 &
    _cp=$!
    # Stock lane: fixed 8 s liveness window, unchanged.
    # Profile lane: the shim marker appears only after the shipped AL has
    # initialised the HMI adaptor (CarPlayHMIUIFwkAdaptor::initialize ->
    # setScreenSize -> configureDipo -> setClientProperties), which is well
    # past that window (a bare stock run logs nothing but "Time has been
    # changed" in 8 s). Poll for the marker instead of guessing, bounded by
    # NAC_FULLOS_CARPLAY_SETTLE (default 150 s) so a broken boot still ends.
    if [ -n "$_cp_preload" ]; then
        _budget=${NAC_FULLOS_CARPLAY_SETTLE:-150}
        _waited=0
        while [ "$_waited" -lt "$_budget" ]; do
            grep -q 'NAC_CARPLAY_PROFILE_APPLIED' /tmp/nac-carplay-direct.log 2>/dev/null && break
            kill -0 "$_cp" 2>/dev/null || break
            sleep 5
            _waited=$((_waited + 5))
        done
        sleep 2
        echo "NAC_FULLOS_CARPLAY_SETTLE waited=${_waited}s budget=${_budget}s"
    else
        sleep "${NAC_FULLOS_CARPLAY_SETTLE:-8}"
    fi
    if kill -0 "$_cp" 2>/dev/null; then
        echo "NAC_FULLOS_CARPLAY_DIRECT state=alive pid=$_cp"
    else
        wait "$_cp" 2>/dev/null
        echo "NAC_FULLOS_CARPLAY_DIRECT state=exited rc=$?"
    fi
    echo "NAC_FULLOS_CARPLAY_LOG_BEGIN"
    tail -n 20 /tmp/nac-carplay-direct.log 2>/dev/null
    echo "NAC_FULLOS_CARPLAY_LOG_END"
    if [ -n "$_cp_preload" ]; then
        # Deterministic proof lines for the profile run. One short marker per
        # line because the emulated UART wraps at ~80 columns, so a long
        # marker would be unparseable in console.log.
        echo "NAC_FULLOS_CARPLAY_LOADED_COUNT n=$(grep -c 'NAC_CARPLAY_PROFILE_LOADED' /tmp/nac-carplay-direct.log 2>/dev/null || true)"
        echo "NAC_FULLOS_CARPLAY_APPLIED_COUNT n=$(grep -c 'NAC_CARPLAY_PROFILE_APPLIED' /tmp/nac-carplay-direct.log 2>/dev/null || true)"
        echo "NAC_FULLOS_CARPLAY_INVALID_COUNT n=$(grep -c 'NAC_CARPLAY_PROFILE_INVALID' /tmp/nac-carplay-direct.log 2>/dev/null || true)"
        echo "NAC_FULLOS_CARPLAY_ERROR_COUNT n=$(grep -c 'NAC_CARPLAY_PROFILE_ERROR' /tmp/nac-carplay-direct.log 2>/dev/null || true)"
        _geom=$(sed -n 's/.*NAC_CARPLAY_PROFILE_APPLIED profile=[^ ]* width=\([0-9]*\) height=\([0-9]*\) physW=\([0-9]*\) physH=\([0-9]*\).*/width=\1 height=\2 physW=\3 physH=\4/p' /tmp/nac-carplay-direct.log 2>/dev/null | head -n 1)
        [ -n "$_geom" ] && echo "NAC_FULLOS_CARPLAY_GEOM $_geom"
    fi
fi

# W-CARPLAY-S1 (opt-in): the read-only CPS1 CarPlay ownership sweep, packed
# into this image by stock_full_boot.py from tools/carplay_s1_witness.py when
# NAC_FULLOS_CPS1_SWEEP=1. The marker file keeps the default image
# byte-identical; the sweep itself only reads /proc, the system bus and
# systemctl state, and runs here while the direct-run CarPlayApplication above
# is still alive and before NAC_FULLOS_REPORT_DONE stops the host watch.
if [ -e /run/nac-full/with-cps1 ] && [ -x /run/nac-full/cps1-sweep.sh ]; then
    sh /run/nac-full/cps1-sweep.sh
fi


# CarInfo DateTime interface, for the exact SetTime signature (bounded, one call).
if [ -x /usr/bin/dbus-send ]; then
    echo "NAC_FULLOS_CARINFO_DT_XML_BEGIN"
    /usr/bin/dbus-send --system --print-reply --reply-timeout=8000 \
        --dest=com.contiautomotive.carinfo /com/contiautomotive/carinfo/DateTime \
        org.freedesktop.DBus.Introspectable.Introspect 2>&1 | head -n 80
    echo "NAC_FULLOS_CARINFO_DT_XML_END"
fi

# Watched unit matrix. systemd 204's systemctl has no --value; a single
# `show` call for all watched units replaces 2 x 21 forked systemctl runs
# under TCG. If the multi-unit response is unusable (offline stub/old build),
# fall back to the historical per-unit calls: same rows, same values.
unit_props=/tmp/nac-fullos-unit-props.txt
unit_states=/tmp/nac-fullos-unit-states.txt
: >"$unit_props"
: >"$unit_states"
timed_units="sysinit.target pulseaudio.service ovip-core-audio-system-adapter.service"
if [ -e /run/nac-full/vcar ]; then
    timed_units="$timed_units vcar-calibration.service"
fi
systemctl show -p Id -p ActiveState -p SubState \
    -p InactiveExitTimestampMonotonic -p ActiveEnterTimestampMonotonic \
    $watched $timed_units >"$unit_props" 2>/dev/null
if [ -s "$unit_props" ]; then
    # These transition timestamps are guest monotonic microseconds.
    awk -v RS='' -F '\n' -v states="$unit_states" -v timed="$timed_units" '
        BEGIN {
            n = split(timed, names, " ")
            for (i = 1; i <= n; i++) profile[names[i]] = 1
        }
        {
            id = ""; act = "unknown"; substate = "?"; begin = 0; end = 0
            for (i = 1; i <= NF; i++) {
                split($i, prop, "=")
                if (prop[1] == "Id") id = prop[2]
                if (prop[1] == "ActiveState" && prop[2] != "") act = prop[2]
                if (prop[1] == "SubState" && prop[2] != "") substate = prop[2]
                if (prop[1] == "InactiveExitTimestampMonotonic") begin = prop[2]
                if (prop[1] == "ActiveEnterTimestampMonotonic") end = prop[2]
            }
            if (id == "") next
            if (!(id in profile)) print id " " act " " substate > states
            if (begin + 0 > 0 && end + 0 >= begin + 0)
                print "NAC_FULLOS_UNIT_SPAN unit=" id " begin_us=" begin " end_us=" end
        }
    ' "$unit_props"
fi
unit_batch_ok=$(awk -v watched="$watched" '
    BEGIN { n=split(watched, a, /[ \n\t]+/); for (i=1; i<=n; i++) if (a[i] != "") want[a[i]]=1 }
    { seen[$1]=1 }
    END { for (u in want) if (!(u in seen)) { print 0; exit } print 1 }
' "$unit_states")
if [ "$unit_batch_ok" = 1 ]; then
    while IFS=' ' read -r _unit _active _sub; do
        [ -n "${_unit:-}" ] || continue
        echo "NAC_FULLOS_UNIT unit=${_unit} active=${_active:-unknown} sub=${_sub:-?}"
    done <"$unit_states"
else
    for unit in $watched; do
        line=$(systemctl is-active "$unit" 2>/dev/null | head -n 1)
        # systemd 204's systemctl has no --value; show prints Property=Value.
        sub=$(systemctl show -p SubState "$unit" 2>/dev/null | sed -n 's/^SubState=//p' | head -n 1)
        echo "NAC_FULLOS_UNIT unit=${unit} active=${line:-unknown} sub=${sub:-?}"
    done
fi

# Effective startup-order contract. The host's `stock_full_boot.py --check`
# validates the same list offline; this guest-side probe proves the overlay
# After=/Before= edges actually merged into the units systemd loaded. It is
# read-only (systemctl show only) and bounded: one property line per edge.
order_file=/run/nac-full/startup-order.list
order_edges=0
order_missing=0
order_lane=offscreen
[ -e /run/nac-software-compose ] && order_lane=display
order_has_dep() {
    _prop=$1
    _unit=$2
    _want=$3
    _value=$(systemctl show -p "$_prop" "$_unit" 2>/dev/null |
             sed -n "s/^${_prop}=//p" | head -n 1)
    case " ${_value:-} " in
        *" $_want "*) return 0 ;;
    esac
    return 1
}
if [ -r "$order_file" ]; then
    echo "NAC_FULLOS_ORDER_CONTRACT path=${order_file} present=1 lane=${order_lane}"
    # One batched `systemctl show` for every unit named by the contract
    # replaces up to 2 x 33 systemctl processes under TCG. On an unusable
    # response (offline stub / old systemd), fall back to the per-edge
    # order_has_dep path below, byte-identical rows.
    order_units_file=/tmp/nac-fullos-order-units.txt
    order_props=/tmp/nac-fullos-order-props.txt
    order_table=/tmp/nac-fullos-order-table.txt
    order_rows=/tmp/nac-fullos-order-rows.txt
    awk '!/^[[:space:]]*#/ && NF >= 3 {print $1; print $2}' \
        "$order_file" | sort -u >"$order_units_file"
    order_units_list=$(tr '\n' ' ' <"$order_units_file")
    : >"$order_props"
    : >"$order_table"
    if [ -n "$order_units_list" ] && \
       systemctl show -p Id -p After -p Before $order_units_list >"$order_props" 2>/dev/null && \
       [ -s "$order_props" ]; then
        awk '
            function flush() {
                if (seen) print id "\t" after "\t" before
            }
            /^Id=/ { flush(); id=substr($0, 4); after=""; before=""; seen=1; next }
            /^After=/ { after=substr($0, 7); next }
            /^Before=/ { before=substr($0, 8); next }
            END { flush() }
        ' "$order_props" >"$order_table"
    fi
    order_batch_ok=$(awk -F'\t' 'NR == FNR { want[$1]=1; next }
        { seen[$1]=1 }
        END { for (u in want) if (!(u in seen)) { print 0; exit } print 1 }
    ' "$order_units_file" "$order_table")
    if [ "$order_batch_ok" = 1 ]; then
        awk -v lane="$order_lane" '
            function has(list, want,   n, i, a) {
                n = split(list, a, /[[:space:]]+/)
                for (i = 1; i <= n; i++) if (a[i] == want) return 1
                return 0
            }
            FNR == NR {
                split($0, a, "\t");
                after[a[1]]=a[2]; before[a[1]]=a[3];
                next
            }
            BEGIN { edges=0; missing=0 }
            {
                line=$0
                sub(/#.*/, "", line)
                sub(/^[[:space:]]+/, "", line)
                n=split(line, f, /[[:space:]]+/)
                if (n < 3) next
                e=f[1]; l=f[2]; ln=f[3]
                if (ln == "display" && lane != "display") {
                    print "NAC_FULLOS_ORDER earlier=" e " later=" l " present=na lane=display"
                    next
                }
                p = (has(after[l], e) || has(before[e], l)) ? 1 : 0
                print "NAC_FULLOS_ORDER earlier=" e " later=" l " present=" p " lane=" ln
                edges++
                if (!p) missing++
            }
            END {
                print "NAC_FULLOS_ORDER_COUNT edges=" edges " missing=" missing " lane=" lane
            }
        ' "$order_table" "$order_file" >"$order_rows"
        cat "$order_rows"
    else
        order_edges=0
        order_missing=0
        while IFS= read -r _line; do
            _line=${_line%%#*}
            set -- $_line
            [ "$#" -ge 3 ] || continue
            _earlier=$1
            _later=$2
            _lane=$3
            if [ "$_lane" = display ] && [ "$order_lane" != display ]; then
                echo "NAC_FULLOS_ORDER earlier=${_earlier} later=${_later}" \
                     "present=na lane=display"
                continue
            fi
            _present=0
            if order_has_dep After "$_later" "$_earlier" ||
                order_has_dep Before "$_earlier" "$_later"; then
                _present=1
            fi
            order_edges=$((order_edges + 1))
            [ "$_present" = 1 ] || order_missing=$((order_missing + 1))
            echo "NAC_FULLOS_ORDER earlier=${_earlier} later=${_later}" \
                 "present=${_present} lane=${_lane}"
        done <"$order_file"
        echo "NAC_FULLOS_ORDER_COUNT edges=${order_edges} missing=${order_missing}" \
             "lane=${order_lane}"
    fi
else
    echo "NAC_FULLOS_ORDER_CONTRACT path=${order_file} present=0 lane=${order_lane}"
    echo "NAC_FULLOS_ORDER_COUNT edges=0 missing=0 lane=${order_lane}"
fi

# Effective HMI app unit settings: B4 runs show no HMI output at all, so record
# what systemd will actually execute (drop-ins and stock unit merged) before
# blaming the app. Bounded: one property block per line, never the full dump.
if systemctl show -p ExecStart ovip-sys-hmi-uifwkappprocess.service >/dev/null 2>&1; then
    _hmi_unit_props=$(systemctl show -p ExecStart -p Environment -p User \
        -p StandardError -p StandardOutput -p NotifyAccess -p DropInPaths \
        ovip-sys-hmi-uifwkappprocess.service 2>/dev/null)
    for _prop in ExecStart Environment User StandardError StandardOutput NotifyAccess; do
        _val=$(printf '%s\n' "$_hmi_unit_props" | sed -n "s/^${_prop}=//p" | head -n 1 | cut -c1-400)
        echo "NAC_FULLOS_HMI_UNIT prop=${_prop} value=${_val:-?}"
    done
    # A/B runs showed the stock ExecStart and stock environment, i.e. our
    # drop-in was not in effect. Record whether it exists on disk and whether
    # /etc/systemd/system is the staged bind mount, so the next run decides
    # between "copy/mount missing" and "systemd ignored the drop-in".
    echo "NAC_FULLOS_HMI_UNIT etc_mount=$(awk '$2=="/etc/systemd/system"{print $1" "$3}' /proc/mounts 2>/dev/null | head -n 1)"
    _ddir=/etc/systemd/system/ovip-sys-hmi-uifwkappprocess.service.d
    echo "NAC_FULLOS_HMI_UNIT dropin_dir=$(ls -1 "$_ddir" 2>/dev/null | tr '\n' ',' | cut -c1-200)"
    if [ -f "$_ddir/zz-nac-qemu.conf" ]; then
        echo "NAC_FULLOS_HMI_UNIT dropin_present=1 bytes=$(wc -c <"$_ddir/zz-nac-qemu.conf" 2>/dev/null)"
        echo "NAC_FULLOS_HMI_UNIT dropin_execstart=$(sed -n 's/^ExecStart=\(.*\)/\1/p' "$_ddir/zz-nac-qemu.conf" 2>/dev/null | tail -n 1 | cut -c1-160)"
    else
        echo "NAC_FULLOS_HMI_UNIT dropin_present=0"
    fi
    # What systemd itself loaded (DropInPaths exists on 208+; older units print ?).
    echo "NAC_FULLOS_HMI_UNIT dropin_paths=$(printf '%s\n' "$_hmi_unit_props" | sed -n 's/^DropInPaths=//p' | cut -c1-300)"
    # The staged tree itself, independent of the /etc bind.
    echo "NAC_FULLOS_HMI_UNIT run_dir=$(ls -la /run/systemd/system/ovip-sys-hmi-uifwkappprocess.service.d 2>/dev/null | tr '\n' '|' | cut -c1-300)"
    echo "NAC_FULLOS_HMI_UNIT staged_dir=$(ls -la /run/nac-etc-systemd/ovip-sys-hmi-uifwkappprocess.service.d 2>/dev/null | tr '\n' '|' | cut -c1-400)"
    _hmi_pid=$(pidof HMIInternalApplication 2>/dev/null | cut -d' ' -f1)
    if [ -n "${_hmi_pid:-}" ] && [ -r "/proc/${_hmi_pid}/cmdline" ]; then
        echo "NAC_FULLOS_HMI_UNIT cmdline=$(tr '\0' ' ' <"/proc/${_hmi_pid}/cmdline" | cut -c1-300)"
        echo "NAC_FULLOS_HMI_UNIT environ_preload=$(tr '\0' '\n' <"/proc/${_hmi_pid}/environ" 2>/dev/null | grep -a '^LD_PRELOAD=' | cut -c1-200)"
    else
        echo "NAC_FULLOS_HMI_UNIT cmdline=not-running"
    fi
fi

# D-Bus names. These are the names W1-W4 and the W5 gate key on; every row
# comes from the bus daemon's own reply. One ListNames query replaces 16
# dbus-send processes under TCG; if it produces nothing, each row falls back
# to the historical NameHasOwner call.
bus_names=$(/usr/bin/dbus-send --system --print-reply --reply-timeout=3000 \
    --dest=org.freedesktop.DBus /org/freedesktop/DBus \
    org.freedesktop.DBus.ListNames 2>/dev/null)
bus_check() {
    name=$1
    if [ -n "$bus_names" ]; then
        case "$bus_names" in
            *"\"$name\""*) echo "NAC_FULLOS_NAME name=${name} owner=1" ;;
            *) echo "NAC_FULLOS_NAME name=${name} owner=0" ;;
        esac
        return
    fi
    if /usr/bin/dbus-send --system --print-reply --reply-timeout=3000 \
            --dest=org.freedesktop.DBus /org/freedesktop/DBus \
            org.freedesktop.DBus.NameHasOwner "string:$name" 2>/dev/null |
            grep -q 'boolean true'; then
        echo "NAC_FULLOS_NAME name=${name} owner=1"
    else
        echo "NAC_FULLOS_NAME name=${name} owner=0"
    fi
}
bus_check org.freedesktop.DBus
bus_check org.ovip.uifwk
bus_check org.ovip.uifwk.hmilc
bus_check com.ovip.uifwk.internalApplicationService
bus_check org.genivi.NodeStateManager
bus_check org.freedesktop.systemd1
bus_check com.contiautomotive.InfrastructureServices.DateAndTime
bus_check com.contiautomotive.carinfo
# T-CARPLAY-2: the shipped CarPlay stack's own service name (goal 4/5/7
# observation; no phone, no fake UI).
bus_check com.ovip.carplay.CarPlayQtService
bus_check com.contiautomotive.DisplayConfigurationService
bus_check com.contiautomotive.DisplayManager
bus_check com.ovip.afw.ApplicationExecutionControl
bus_check com.contiautomotive.sensor
bus_check com.contiautomotive.sensorserver
# G6: the connection service InternetApplication waits on, and the name the
# stock Internet unit owns. Both are only ever reported from the daemon's own
# reply; a 0 is the discriminator between "the mock stack did not come up" and
# "the app rejected an existing provider".
bus_check net.connman
bus_check com.ovip.hmi.internet.InternetDataService
# Connectivity overlay (opt-in Phone/BT + WiFi mocks): report the shipped
# service names they feed. A 0 is always the bus daemon's own answer.
bus_check com.contiautomotive.PhonePlugin_BT
bus_check com.contiautomotive.TelephonyService
bus_check com.ovip.hmi.PhoneService
bus_check com.ovip.hmi.DriveService
bus_check com.contiautomotive.WIFI.MgrService
bus_check com.wifiapp.service.dbus
if [ -e /run/nac-full/with-nav-start ]; then
    bus_check org.genivi.navigationcore.MapMatchedPosition
    bus_check com.tomtom.mapupdate.MapUpdate
    bus_check org.genivi.positioning.EnhancedPosition
    bus_check com.ovip.NavigationApplicationService.INavigation
fi

# Process facts (honest: a unit can be active without a live process only for
# oneshot/RemainAfterExit units; these are the real binaries). /proc/<pid>/comm
# is limited to 15 bytes, so match the 15-byte prefix of the expected name.
#
# Builtins only. The per-PID lookup used to fork `echo | cut` for the prefix
# and one `cat` per /proc entry, for every pattern (14 patterns per report).
# The 2026-12-16 console.log reached this block and ended before the
# compositor rows, so the fork cost is a latency suspect, not a proven cause.
# `read` replaces the per-PID `cat`; `2>/dev/null` precedes the input
# redirection so a PID that vanished between the glob and the open only fails
# the read and is skipped (the -r guard covers the common case). Prefix,
# first-match order and the NAC_FULLOS_PROC row format are unchanged.
proc_pid() {
    want=$1
    short=$want
    if [ "${#want}" -gt 15 ]; then
        _tail=${want#???????????????}
        short=${want%"$_tail"}
    fi
    for d in /proc/[0-9]*; do
        [ -r "$d/comm" ] || continue
        IFS= read -r comm 2>/dev/null <"$d/comm" || continue
        case "$comm" in
            "$short"*) echo "${d#/proc/}"; return 0 ;;
        esac
    done
    return 1
}
for pat in NodeStateManager node-startup-controller ApplicationFwkCore \
           UIFwkMasterProcess HMIInternalApplication HMISystemApplication \
           CarInfo date-and-time DispMgrDaemon DisplayConfigurationService \
           SurfaceManager wayland-viv-compositor winston \
           dbus-daemon; do
    pid=$(proc_pid "$pat")
    if [ -n "$pid" ]; then
        comm=$(cat "/proc/$pid/comm" 2>/dev/null)
        echo "NAC_FULLOS_PROC pattern=${pat} pid=${pid} comm=${comm:-?}"
    else
        echo "NAC_FULLOS_PROC pattern=${pat} pid=0 comm=-"
    fi
done
if [ -e /run/nac-full/with-nav-start ]; then
    for pat in NavKitApp GenKit PositioningApp NavigationApp; do
        pid=$(proc_pid "$pat")
        if [ -n "$pid" ]; then
            comm=$(cat "/proc/$pid/comm" 2>/dev/null)
            echo "NAC_FULLOS_PROC pattern=${pat} pid=${pid} comm=${comm:-?}"
        else
            echo "NAC_FULLOS_PROC pattern=${pat} pid=0 comm=-"
        fi
    done
    for u in nac-nav-map.service navkit.service genkit.service positioning-app.service navapp.service; do
        st=$(systemctl is-active "$u" 2>/dev/null || true)
        echo "NAC_FULLOS_NAV_UNIT unit=${u} active=${st:-unknown}"
    done
    if [ "${NAC_FULL_REPORT_DUMP:-0}" = 1 ] && [ -x /usr/bin/journalctl ]; then
        echo "NAC_FULLOS_NAV_JOURNAL_BEGIN"
        /usr/bin/journalctl -u nac-nav-map.service -u navkit.service -u genkit.service \
            -u positioning-app.service -u navapp.service --no-pager -n 80 2>/dev/null || true
        echo "NAC_FULLOS_NAV_JOURNAL_END"
        echo "NAC_FULLOS_NAVKIT_JOURNAL_BEGIN"
        /usr/bin/journalctl -u navkit.service --no-pager -n 80 2>/dev/null || true
        echo "NAC_FULLOS_NAVKIT_JOURNAL_END"
        echo "NAC_FULLOS_GENKIT_JOURNAL_BEGIN"
        /usr/bin/journalctl -u genkit.service --no-pager -n 80 2>/dev/null || true
        echo "NAC_FULLOS_GENKIT_JOURNAL_END"
        echo "NAC_FULLOS_NAVAPP_JOURNAL_BEGIN"
        /usr/bin/journalctl -u navapp.service --no-pager -n 80 2>/dev/null || true
        echo "NAC_FULLOS_NAVAPP_JOURNAL_END"
    fi
fi

# Display-stack provenance (witness review 2026-12-12): which display path is
# live, and whether the native-fb bridge is mapped anywhere. Exact owners:
#   wayland.service                          /usr/bin/wayland-viv-compositor
#                                            (winston; SyslogIdentifier=WESTON)
#   ovip-core-ssw-display-manager.service    /usr/bin/DispMgrDaemon
#   ovip-core-ssw-display-config.service     /usr/bin/DisplayConfigurationService
#   ovip-sys-hmi-uifwksurfacemanager.service SurfaceManager
# The genuine stock display option (gal-shim lane, /run/nac-full/with-gal-shim)
# must show mode=stock-wayland with the native-fb bridge ABSENT: no process
# maps libNacStreamBridge.so and the HMI journal carries no NAC_NATIVE_FB
# marker. In the other modes the same rows are still factual (the xvfb variant
# preloads the bridge, the offscreen default has neither).
display_mode=offscreen
[ -e /run/nac-software-compose ] && display_mode=software-compose
[ -e /run/nac-full/with-gal-shim ] && display_mode=stock-wayland
echo "NAC_FULLOS_DISPLAY_MODE mode=${display_mode}"
bridge_pids=none
# The GAL-shim lane never stages the native-fb bridge. Scanning every
# /proc/<pid>/maps is wasted TCG work when the library is absent; keep the
# scan whenever the .so is present so a stray preload is still reported.
if [ -e /tmp/nac/libNacStreamBridge.so ] || [ -e /nac/libNacStreamBridge.so ]; then
    for d in /proc/[0-9]*; do
        [ -r "$d/maps" ] || continue
        grep -aq 'libNacStreamBridge.so' "$d/maps" 2>/dev/null || continue
        case "$bridge_pids" in none) bridge_pids="" ;; esac
        bridge_pids="${bridge_pids}${d#/proc/},"
    done
fi
fb_journal=unknown
if [ -x /usr/bin/journalctl ]; then
    fb_journal=$(/usr/bin/journalctl -u ovip-sys-hmi-uifwkappprocess.service \
        --no-pager -n 500 2>/dev/null | grep -ac 'NAC_NATIVE_FB')
fi
echo "NAC_FULLOS_FB_BRIDGE mode=${display_mode} bridge_pids=${bridge_pids%,}" \
     "native_fb_journal=${fb_journal}"

# The W5 mock interfaces W2-W4 plug into. Only presence/state is reported; the
# mock processes own their own NAC_MOCK_* markers.
_mock_units="nac-mock-vehicle.service nac-mock-radio.service nac-mock-nav.service nac-mock-net.service"
_mock_show=$(systemctl show -p Id -p ActiveState $_mock_units 2>/dev/null)
for unit in $_mock_units; do
    active=$(printf '%s\n' "$_mock_show" | awk -v u="$unit" '
        /^Id=/ { id=substr($0,4) }
        /^ActiveState=/ { if (id==u) { print substr($0,13); exit } }
    ')
    if [ -z "$active" ]; then
        active=$(systemctl is-active "$unit" 2>/dev/null | head -n 1)
    fi
    echo "NAC_FULLOS_MOCK unit=${unit} active=${active:-unknown}"
done

# W2-W4 helpers print NAC_MOCK_* to stderr, which systemd captures in the
# journal. Wait briefly for the W2 readiness marker, then print the exact lines
# to the console as evidence that the mock owns its real interfaces.
if [ -x /usr/bin/journalctl ]; then
    mock_attempts=$(report_journal_wait nac-mock-vehicle.service \
        'NAC_MOCK_VEHICLE_READY')
    echo "NAC_FULLOS_REPORT_STEP step=mock_journal_wait mode=${report_mode}" \
         "attempts=${mock_attempts} interval=${journal_step}s" \
         "budget=$((journal_iters * journal_step))s"
    mock_journal_unit=
    mock_line() {
        unit=$1
        marker=$2
        if [ "$mock_journal_unit" != "$unit" ]; then
            mock_journal=$(/usr/bin/journalctl -u "$unit" --no-pager -n 400 2>/dev/null)
            mock_journal_unit=$unit
        fi
        line=$(printf '%s\n' "$mock_journal" | grep -a "$marker" | tail -n 1)
        # Radio mock markers used to live only in radio-mock.log because the
        # helper's stderr was redirected away from the unit. Fall back to that
        # log so MOCK_READY still captures line= when the journal is empty.
        if [ -z "$line" ] && [ "$unit" = "nac-mock-radio.service" ] && \
           [ -f /tmp/nac-radio-audio/radio-mock.log ]; then
            line=$(grep -a "$marker" /tmp/nac-radio-audio/radio-mock.log 2>/dev/null |
                   tail -n 1)
        fi
        if [ -n "$line" ]; then
            echo "NAC_FULLOS_MOCK_READY unit=${unit} marker=${marker} line=${line}"
        else
            echo "NAC_FULLOS_MOCK_READY unit=${unit} marker=${marker} line=-"
        fi
    }
    mock_line nac-mock-vehicle.service NAC_MOCK_VEHICLE_READY
    mock_line nac-mock-radio.service NAC_MOCK_RADIO_SERVICE_READY
    mock_line nac-mock-radio.service NAC_MOCK_RADIO_PRESETS
    mock_line nac-mock-radio.service NAC_MOCK_RADIO_CMD
    mock_line nac-mock-nav.service NAC_MOCK_NAV_HOOK
    mock_line nac-mock-net.service NAC_MOCK_NET_HOOK
    mock_line nac-mock-net.service NAC_MOCK_NET_CONNMAN
    if [ "${NAC_FULL_REPORT_DUMP:-0}" = 1 ]; then
        echo "NAC_FULLOS_MOCK_JOURNAL_BEGIN unit=nac-mock-vehicle.service"
        /usr/bin/journalctl -u nac-mock-vehicle.service --no-pager -n 400 2>/dev/null |
            grep -a 'NAC_MOCK_VEHICLE' | tail -n 6
        echo "NAC_FULLOS_MOCK_JOURNAL_END"
    fi

    # Re-sample after the wait: this is the state the milestone reports.
    _mock_show=$(systemctl show -p Id -p ActiveState $_mock_units 2>/dev/null)
    for unit in $_mock_units; do
        active=$(printf '%s\n' "$_mock_show" | awk -v u="$unit" '
            /^Id=/ { id=substr($0,4) }
            /^ActiveState=/ { if (id==u) { print substr($0,13); exit } }
        ')
        if [ -z "$active" ]; then
            active=$(systemctl is-active "$unit" 2>/dev/null | head -n 1)
        fi
        echo "NAC_FULLOS_MOCK_FINAL unit=${unit} active=${active:-unknown}"
    done

    # Exact process state/syscall for the display-stack suspects. /proc/<pid>/syscall
# is the concrete "what is it blocked in" fact when a unit is activating/failed.
proc_state() {
    name=$1
    short=$name
    if [ "${#name}" -gt 15 ]; then
        _ps_tail=${name#???????????????}
        short=${name%"$_ps_tail"}
    fi
    for d in /proc/[0-9]*; do
        [ -r "$d/comm" ] || continue
        comm=
        IFS= read -r comm 2>/dev/null <"$d/comm" || continue
        case "$comm" in
            "$short"*) ;;
            *) continue ;;
        esac
        pid=${d#/proc/}
        _ps_state=
        while IFS= read -r _ps_line 2>/dev/null; do
            case "$_ps_line" in
                State:*)
                    _ps_state=${_ps_line#State:}
                    _ps_state=${_ps_state#"${_ps_state%%[! 	]*}"}
                    break ;;
            esac
        done 2>/dev/null <"$d/status"
        wchan=
        IFS= read -r wchan 2>/dev/null <"$d/wchan" || wchan=
        syscall=
        IFS= read -r syscall 2>/dev/null <"$d/syscall" || syscall=
        stack=
        _ps_n=0
        while [ "$_ps_n" -lt 2 ] && IFS= read -r _ps_line 2>/dev/null; do
            stack="${stack}${_ps_line};"
            _ps_n=$((_ps_n + 1))
        done 2>/dev/null <"$d/stack"
        echo "NAC_FULLOS_PROCSTATE pattern=${name} pid=${pid} state=${_ps_state:-?} wchan=${wchan:-?} syscall=${syscall:-?} stack=${stack:-?}"
        return 0
    done
    echo "NAC_FULLOS_PROCSTATE pattern=${name} pid=0"
}
proc_state DispMgrDaemon
proc_state SurfaceManager
proc_state UIFwkMasterProcess
proc_state HMIInternalApplication
proc_state CarInfo
proc_state date-and-time

# HMI stream bridge (--with-display). The bridge prints
    # NAC_RT_STREAM_CONNECTED (TCP lane) and frame diagnostics to stderr, which
    # systemd captures in the journal. Wait briefly so the marker is present
    # before the host stops the boot. The fb0 lane (run-native-qemu.sh
    # --stock-os) never opens a TCP stream: its frames go straight to /dev/fb0,
    # so its marker NAC_NATIVE_FB_FRAME is the equivalent "bridge is live" fact.
    # The gal-shim lane stages NO bridge at all (run-native-qemu.sh prints
    # native_fb_bridge=excluded, NAC_FULLOS_FB_BRIDGE reports bridge_pids=none),
    # so there the wait can never be satisfied and uses the short budget.
    stream_attempts=$(report_journal_wait \
        ovip-sys-hmi-uifwkappprocess.service \
        'NAC_RT_STREAM_CONNECTED|NAC_NATIVE_FB_FRAME')
    echo "NAC_FULLOS_REPORT_STEP step=stream_journal_wait mode=${report_mode}" \
         "attempts=${stream_attempts} interval=${journal_step}s" \
         "budget=$((journal_iters * journal_step))s"
    stream_journal=$(/usr/bin/journalctl -u ovip-sys-hmi-uifwkappprocess.service \
        --no-pager -n 500 2>/dev/null |
        grep -aE 'NAC_RT_STREAM|NAC_RT_SCREEN_INFO|NAC_RT_PBUFFER|NAC_RT_GLDIAG|NAC_RT_HOOK')
    stream_line=$(printf '%s\n' "$stream_journal" | grep -a 'NAC_RT_STREAM_CONNECTED' | tail -n 1)
    if [ -n "$stream_line" ]; then
        echo "NAC_FULLOS_HMI_STREAM connected=1 line=${stream_line}"
    else
        echo "NAC_FULLOS_HMI_STREAM connected=0 line=-"
    fi
    if [ "${NAC_FULL_REPORT_DUMP:-0}" = 1 ]; then
        [ -z "$stream_journal" ] || printf '%s\n' "$stream_journal" | tail -n 10
    fi

    # Exact crash/abort lines for the display-stack units, if any. The console
    # already carries the kernel exception lines; these are the unit journal
    # lines (signal, main process exited, timeout) the milestone asks for.
    for unit in ovip-core-ssw-display-manager ovip-sys-hmi-uifwksurfacemanager; do
        /usr/bin/journalctl -u "$unit.service" --no-pager -n 300 2>/dev/null |
            grep -aE 'Exception: Crash|Crash in|signal|timed out|main process exited' |
            tail -n 4 |
            while IFS= read -r line; do
                echo "NAC_FULLOS_CRASH unit=${unit}.service line=${line}"
            done
    done
fi

# HmiAfwk/QSF facts. The QSF lookup is the client-side fact that matters:
# libHmiAfwkService.so may be loaded into the HMI process, so a missing /com
# object on the master is not by itself a failed lookup. libNacHmiRegister.so
# (preloaded with NAC_HMI_TRACE_QSF=1) prints begin/end + object/error for the
# HMI's own QServiceManager::loadInterface calls.
echo "NAC_FULLOS_SHM_BEGIN"
ls -l /tmp/qipc_sharedmemory* 2>/dev/null
cat /proc/sysvipc/shm 2>/dev/null
echo "NAC_FULLOS_SHM_END"
echo "NAC_FULLOS_HMIAFKW_BEGIN"
if [ -f /usr/etc/xdg/Nokia/QtServiceFramework_5.5_system.db ]; then
    echo "NAC_FULLOS_HMIAFKW_DB_QSF present=1 path=/usr/etc/xdg/Nokia/QtServiceFramework_5.5_system.db"
else
    echo "NAC_FULLOS_HMIAFKW_DB_QSF present=0"
fi
for pat in UIFwkMasterProcess HMIInternalApplication; do
    pid=$(proc_pid "$pat")
    if [ -n "$pid" ]; then
        echo "NAC_FULLOS_HMIAFKW_PROC tag=${pat} pid=${pid}"
        grep -aE 'libHmiAfwkService|libQt5ServiceFramework|libqsqlite|libInternalApplicationGroupPlugin|libAfwDateTimeService|libHMIInternalApplication|QtServiceFramework_5.5_system.db' \
            "/proc/$pid/maps" 2>/dev/null |
            awk -v tag="$pat" -v pid="$pid" '{print "NAC_FULLOS_HMIAFKW_MAP tag=" tag " pid=" pid " base=" $1 " lib=" $6}' |
            sort -u
    else
        echo "NAC_FULLOS_HMIAFKW_PROC tag=${pat} pid=0"
    fi
done
if [ -x /usr/bin/journalctl ]; then
    # Keep the missing-interface counts over the same journal window.
    # Stream through awk once so normal boots never buffer or echo the log.
    /usr/bin/journalctl -u ovip-sys-hmi-uifwkappprocess.service \
        --no-pager -n 2000 2>/dev/null |
        awk -v dump="${NAC_FULL_REPORT_DUMP:-0}" '
            /IInternalApp interface is not available/ { ni++ }
            /ISettings interface is not available/ { ns++ }
            /IDateTimeService.*not available/ { nd++ }
            dump == "1" && /NAC_HMI_QSF|IInternalApp interface is not available|ISettings interface is not available|IDateTimeService.*not available/ {
                lines[n++ % 60] = $0
            }
            END {
                for (i = n > 60 ? n - 60 : 0; i < n; i++)
                    print "NAC_FULLOS_HMIAFKW_QSF " lines[i % 60]
                printf "NAC_FULLOS_HMIAFKW_MISSING internalapp=%d settings=%d datetime=%d\n", ni, ns, nd
            }'
    if [ "${NAC_FULL_REPORT_DUMP:-0}" = 1 ]; then
        /usr/bin/journalctl -u nac-broker.service --no-pager -n 400 2>/dev/null |
            grep -aE 'NAC_FULLOS_BROKER|NAC_FULLOS_HMIAFKW' | tail -n 40 |
            while IFS= read -r line; do
                echo "NAC_FULLOS_BROKER_LOG ${line}"
            done
    fi
fi
echo "NAC_FULLOS_HMIAFKW_END"

# Crash report members (the stock crashDump tarballs) and DLT display logs.
if [ -x /run/nac-full/crash-extract.sh ]; then
    NAC_FULLOS_CRASH_WAIT="$crash_wait" /run/nac-full/crash-extract.sh
fi
# Conversion and UART output are expensive under TCG. Opt in on the
# guest report service with NAC_FULL_REPORT_DUMP=1 for forensic captures.
if [ "${NAC_FULL_REPORT_DUMP:-0}" = 1 ]; then
    echo "NAC_FULLOS_DLT_BEGIN"
    ls -l /tmp/dltoffline 2>/dev/null | head -n 20
    # Bound the DLT evidence dump: every matching console line costs ~0.2 s on
    # the emulated UART, and three rotated 5 MB files used to emit ~1000 lines
    # (~200 s of the report). Keep the newest matching lines plus an honest
    # timeout marker if a conversion is cut short.
    dlt_timeout=${NAC_FULLOS_DLT_TIMEOUT_SECS:-15}
    case "$dlt_timeout" in ''|*[!0-9]*) dlt_timeout=15 ;; esac
    dlt_max=${NAC_FULLOS_DLT_LINES:-60}
    case "$dlt_max" in ''|*[!0-9]*|0) dlt_max=60 ;; esac
    dlt_tmp=/tmp/nac-fullos-dlt.txt
    dlt_rc=/tmp/nac-fullos-dlt.rc
    : >"$dlt_tmp"
    for f in /tmp/dltoffline/*.dlt; do
        [ -f "$f" ] || continue
        echo "NAC_FULLOS_DLT_FILE $f"
        # B3 status-line data path: the shipped HMI/master log the real
        # SettingsSharedMemory getters and the external-temperature state to DLT.
        # Surface those lines so the fail-closed statusline_acceptance readout can
        # see master consumption; the console is only a transport, the strings and
        # values are the stock processes' own. Keep the display filter too.
        : >"$dlt_rc"
        ( /usr/bin/timeout -t "$dlt_timeout" /usr/bin/dlt-convert -a "$f" 2>/dev/null
          echo $? >"$dlt_rc" ) |
            grep -aiE 'DispMgr|DisplayConfig|DisplayManager|SurfaceManager|wayland|display|DateTimeDisp|isDateTimeDisp|ExtTemp|TemperatureGroup|CKey|mDateTimeDisp|STATE_EXT_TEMP|DAT_LI_EXT_TEMP|CExtTemperature|INFO_SET_EXT_TEMP' >>"$dlt_tmp"
        dlt_file_rc=$(cat "$dlt_rc" 2>/dev/null)
        case "$dlt_file_rc" in
            124|137) echo "NAC_FULLOS_DLT_TIMEOUT file=$f seconds=$dlt_timeout" ;;
        esac
    done
    dlt_total=$(wc -l <"$dlt_tmp" 2>/dev/null | tr -d ' ')
    tail -n "$dlt_max" "$dlt_tmp"
    if [ "${dlt_total:-0}" -gt "$dlt_max" ]; then dlt_shown=$dlt_max; else dlt_shown=${dlt_total:-0}; fi
    echo "NAC_FULLOS_DLT_LINES total=${dlt_total:-0} shown=${dlt_shown:-0}"
    echo "NAC_FULLOS_DLT_END"
    # Final verdict. The host can stop QEMU after REPORT_DONE, so finish the dump here.
fi

# The host requires multi-user + the bus + NSM + master.
# systemd 204 in this image can report `unknown` from is-system-running while
# multi-user is active and systemctl unit queries work; the unit state is the
# authoritative fact, so accept running/degraded/starting/unknown when
# multi-user is active (the host does the same).
verdict=ok
case "${state:-unknown}" in
    running | degraded | starting | unknown) ;;
    *) verdict=no-systemd ;;
esac
[ "$multi" = active ] || verdict=no-multiuser
[ -e /tmp/system_bus.pid ] || verdict=no-bus
if ! /usr/bin/dbus-send --system --print-reply --reply-timeout=3000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.NameHasOwner string:org.ovip.uifwk 2>/dev/null |
        grep -q 'boolean true'; then
    verdict=no-master
fi
# Opt-in connectivity overlay probe: read-only D-Bus evidence for the mock
# PhonePlugin_BT / WIFI.MgrService providers and their shipped consumers.
if [ -x /run/nac-full/connectivity-probe.sh ]; then
    /bin/sh /run/nac-full/connectivity-probe.sh
fi
# RadioApp is opt-in on the radio-mock lane. Capture its unit state and
# journal so a startup SEGV or QML/HMI error is visible in the report even
# when the serial console only shows systemd's "status=11/SEGV" line.
if [ -e /run/nac-full/with-radio-mock ] || [ "${NAC_STOCK_RADIO_MOCK:-0}" = "1" ]; then
    radio_active=$(systemctl is-active ovip-sys-radio-app.service 2>/dev/null | head -n 1)
    echo "NAC_FULLOS_RADIO_APP unit=ovip-sys-radio-app.service active=${radio_active:-unknown}"
    if systemctl show -p ExecStart ovip-sys-radio-app.service >/dev/null 2>&1; then
        _radio_props=$(systemctl show -p ExecStart -p Environment -p User \
            -p StandardError -p StandardOutput -p NotifyAccess -p ActiveState \
            -p SubState -p Result -p ActiveEnterTimestampMonotonic \
            ovip-sys-radio-app.service 2>/dev/null)
        for _prop in ExecStart Environment User StandardError StandardOutput NotifyAccess ActiveState SubState Result ActiveEnterTimestampMonotonic; do
            _val=$(printf '%s\n' "$_radio_props" | sed -n "s/^${_prop}=//p" | head -n 1 | cut -c1-768)
            echo "NAC_FULLOS_RADIO_APP prop=${_prop} value=${_val:-?}"
        done
    fi
    if [ "${radio_active:-unknown}" = "failed" ]; then
        if ! grep -q '^ovip-sys-radio-app\.service ' "$failed_file" 2>/dev/null; then
            failed_count=$((failed_count + 1))
        fi
        echo "NAC_FULLOS_FAILED_LATE unit=ovip-sys-radio-app.service active=failed"
    fi
    if [ "${NAC_FULL_REPORT_DUMP:-0}" = 1 ]; then
        echo "NAC_FULLOS_RADIO_APP_JOURNAL_BEGIN unit=ovip-sys-radio-app.service"
        if [ -x /usr/bin/journalctl ]; then
            /usr/bin/journalctl -u ovip-sys-radio-app.service --no-pager -n 80 2>/dev/null |
                tail -n 40 |
                while IFS= read -r line; do
                    echo "NAC_FULLOS_RADIO_APP_JOURNAL line=${line}"
                done
        fi
        echo "NAC_FULLOS_RADIO_APP_JOURNAL_END"
    fi
fi
echo "NAC_FULLOS_READY verdict=${verdict} failed_units=${failed_count}"

# W63: one row that makes the next run self-measuring instead of reconstructed.
# begin/end are /proc/uptime seconds, so report_span_s brackets everything above
# (Slot 3 W62: begin=60.25 end=~236, ~176 s, dominated by the two 12 x 5 s
# journal waits and the 20 x 1 s crash wait this revision bounds per lane).
report_end=0
IFS=' ' read -r report_end _uptime_rest 2>/dev/null < /proc/uptime || report_end=0
echo "NAC_FULLOS_REPORT_SPAN begin=${report_begin} end=${report_end}" \
     "mode=${report_mode} journal_budget=$((journal_iters * journal_step))s" \
     "crash_budget=${crash_wait}s"

read -r stamp _rest < /proc/uptime
echo "NAC_FULLOS_MILESTONE name=DIAG_COMPLETE guest_s=$stamp"
echo "NAC_FULLOS_REPORT_DONE"
exit 0
