"""RAM-only TCG service overrides and optional guest diagnostics."""
UNITS = tuple(name + ".service" for name in (
    "ovip-sys-hmi-uifwkmasterprocess", "ovip-sys-hmi-uifwkappprocess",
    "ovip-sys-hmi-uifwksurfacemanager",
    "ovip-sys-hmi-settings", "ovip-sys-veh-climate", "ovip-sys-veh-drive-app",
    "ovip-sys-media-app", "ovip-sys-conn-phone-app",
    "ovip-sys-conn-internet-app", "swl-manager",
    # The two extra carousel entries broker.sh queues for
    # NAC_STOCK_HMI_APPS=all need the same TCG start/watchdog budget as the six
    # core apps, or their shipped 90 s start timeout aborts them while Mesa
    # softpipe is still compiling shaders.
    "ovip-sys-conn-carplayapplication", "navapp",
    # The audio SystemAdapter is started by the same UI bring-up target and had
    # the identical TCG failure: /tmp/nac-headed-gal2d.log shows its
    # `stop-sigabrt timed out` right after the HMIInternalApplication abort.
    "ovip-core-audio-system-adapter",
    # In the headed v4 boot, systemd aborted DispMgrDaemon on its stock
    # start timeout before nac-gal-bind finished. The HMI master and surface
    # manager are ordered after this unit.
    "ovip-core-ssw-display-manager",
))

# The display manager is the one unit that must fail *fast*. Its DispMgrDaemon
# hardcodes an 8000 ms getSockAddress() timer and never calls
# sd_notify("READY=1") when it misses that timer, so systemd would otherwise
# block dependent HMI units. Bound startup without adding a retry loop.
DISPLAY_MANAGER = "ovip-core-ssw-display-manager.service"
DEFAULT_DROPIN = b"[Service]\nWatchdogSec=0\nTimeoutStartSec=300\n"
DISPLAY_MANAGER_DROPIN = b"[Service]\nWatchdogSec=0\nTimeoutStartSec=90s\n"


MASTER = "ovip-sys-hmi-uifwkmasterprocess.service"

# brsCore (BRS AMFMCore) is Type=notify and the shipped unit sets no
# TimeoutStartSec, so it inherits systemd's 90 s DefaultTimeoutStartSec. Under
# TCG the radio core was still `activating` when that expired: systemd logged
# `brs-amfmcore.service operation timed out. Aborting with crashDump.`, killed
# brsCore with signal 6 and recorded Result=timeout
# (/tmp/nac-crash-siginfo.QedUVO/boot.log:3034-3047,3660,3687,4283). The
# shipped unit arms no watchdog (WatchdogUSec=0), so this drop-in moves only the
# start deadline: it does not mask, restart or pre-notify the unit, and a
# brsCore that never becomes ready still fails the boot.
RADIO = "brs-amfmcore.service"
RADIO_BUDGET_DROPIN = b"[Service]\nTimeoutStartSec=600s\n"


def dropin_for(unit, *, vuc_sync=False):
    # Synchronized VUC boots can exhaust the 300 s Type=notify budget.
    # Keep readiness mandatory and leave the display manager fail-fast.
    if unit == MASTER and vuc_sync:
        return b"[Service]\nWatchdogSec=0\nTimeoutStartSec=600s\n"
    return DISPLAY_MANAGER_DROPIN if unit == DISPLAY_MANAGER else DEFAULT_DROPIN


def pack(builder, env):
    base = "nac-full/run/systemd/system/"
    for flag in ("NAC_TCG_WATCHDOG", "NAC_HMI_DIAG", "NAC_TCG_WAYLAND_GRACE",
                 "NAC_TCG_RADIO_BUDGET"):
        if env.get(flag, "0") not in ("0", "1"):
            raise ValueError(f"{flag} must be 0 or 1")
    if env.get("NAC_TCG_WATCHDOG") == "1":
        for unit in UNITS:
            builder.add_file(base + unit + ".d/zz-tcg.conf", dropin_for(
                unit, vuc_sync=env.get("NAC_NATIVE_VUC_SYNC") == "1"))
    # Opt-in and independent of the HMI watchdog lane: the radio core keeps its
    # stock 90 s deadline unless the operator asks for the TCG start budget.
    if env.get("NAC_TCG_RADIO_BUDGET") == "1":
        builder.add_file(base + RADIO + ".d/zz-tcg-radio.conf",
                         RADIO_BUDGET_DROPIN)
    # Under TCG a compositor watchdog expiry can disconnect every UI client.
    # Preserve the stock startup deadline and keep the watchdog armed.
    if env.get("NAC_TCG_WAYLAND_GRACE") == "1":
        builder.add_file(base + "wayland.service.d/zz-tcg-grace.conf",
                         b"[Service]\nWatchdogSec=60s\n")
    if env.get("NAC_HMI_DIAG") == "1":
        builder.add_file(base + "nac-full-os.target.d/hmi-diag.conf",
                         b"[Unit]\nWants=nac-hmi-diag.service\n")
        builder.add_file(base + "nac-hmi-diag.service", b"""[Unit]
DefaultDependencies=no
After=nac-prepare.service
[Service]
ExecStart=/bin/sh /run/nac-full/hmi-diag.sh
StandardOutput=tty
StandardError=tty
TTYPath=/dev/console
""")
        builder.add_file("nac-full/scripts/hmi-diag.sh", ("""#!/bin/sh
units='%s'
units="$units nac-broker.service wayland.service brs-amfmcore.service"
units="$units nac-broker.service wayland.service"
collect_hmi_crash() {
    # The stock handler moves completed archives out of its tmp directory.
    # Capture metadata and a bounded ELF core prefix for signal and map notes.
    [ -z "$collected_hmi_crash" ] || return 0
    for report in /tmp/crash_reports/crash.HMIInternalAppl-6.*-full.tar; do
        [ -f "$report" ] || continue
        core=$(tar -tf "$report" | grep '/core[.]lz4$' | head -n 1)
        info=$(tar -tf "$report" | grep '/AdditionalInfo[.]tar[.]gz$' | head -n 1)
        [ -n "$core" ] || continue
        collected_hmi_crash=$report
        echo "HMI_CRASH_BEGIN file=$report"
        if [ -n "$info" ]; then
            echo HMI_CRASH_INFO_BEGIN
            tar -xOf "$report" "$info" | head -c 262144 | base64
            echo HMI_CRASH_INFO_END
        fi
        echo HMI_CRASH_CORE_PREFIX_BEGIN
        tar -xOf "$report" "$core" | lz4 -d -c | head -c 1048576 | gzip -c | base64
        echo HMI_CRASH_CORE_PREFIX_END
        echo HMI_CRASH_END
        break
    done
}
collected_hmi_crash=
for u in $units; do
    echo HMI_STOCK "$u"
    grep -E '^(Requires|After|Type|ExecStart|TimeoutSec|WatchdogSec)=' /etc/systemd/system/"$u"
done
for delay in 60 60 90 90 90; do
    sleep "$delay"
    echo "HMI_SAMPLE uptime=$(cut -d' ' -f1 /proc/uptime)"
    # Address only the existing owner, so diagnostics cannot activate a unit.
    audio=com.contiautomotive.Ovip.Audio.IAudioConfig
    owner=$(dbus-send --system --print-reply --reply-timeout=2000 --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.GetNameOwner "string:$audio" 2>&1)
    case "$owner" in
        *'string ":'*)
            unique=$(echo "$owner" | cut -d'"' -f2 | tail -1)
            begin=$(cut -d' ' -f1 /proc/uptime)
            reply=$(dbus-send --system --print-reply --reply-timeout=8000 --dest="$unique" / "$audio.sltGetConfigValue" int32:19 2>&1)
            rc=$?
            echo "HMI_AUDIO_READ owner=$unique item=19 begin=$begin end=$(cut -d' ' -f1 /proc/uptime) rc=$rc reply=$(echo "$reply" | tail -1)"
            ;;
        *) echo "HMI_AUDIO_READ skipped=owner_lookup reply=$owner" ;;
    esac
    collect_hmi_crash
    echo HMI_MASTER_OWNER_PID
    dbus-send --system --print-reply --reply-timeout=2000 --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.GetConnectionUnixProcessID string:org.ovip.uifwk
    systemctl show ovip-sys-hmi-uifwkmasterprocess.service -p ActiveState -p SubState -p MainPID -p Result -p TimeoutStartUSec
    ps
    dbus-send --system --print-reply --dest=org.freedesktop.DBus / org.freedesktop.DBus.ListNames
    systemctl --failed --no-pager
    for u in $units; do
        echo HMI_UNIT "$u"
        systemctl show "$u" -p WatchdogUSec -p TimeoutStartUSec -p MainPID \\
            -p Result -p ExecMainCode -p ExecMainStatus -p OnFailure -p Restart
        systemctl --no-pager status "$u"
        # Preserve frame names in backtraces on the narrow guest console.
        journalctl --no-pager --full -o cat -n 100 -u "$u"
    done
    for f in /tmp/dltoffline/*.dlt; do
        [ -f "$f" ] || continue
        /usr/bin/dlt-convert -a "$f" 2>/dev/null |
            awk '{
                line=tolower($0)
                if (line ~ /distridog.*expired|deadpids:|killed pid sucessfully|failed to kill pid/)
                    print "HMI_PEER_WATCHDOG", $0
                else if (line ~ / clap |climate|driveapplication|mediaapplication|phoneapplication|internetapplication|showmainscreen|wd_trigger|uiap|watchdog|sigabrt|audioconfig|audiocontextprovider/)
                    rows[n++ %% 80]=$0
            }
            END { for (i=(n>80?n-80:0);i<n;i++) print rows[i %% 80] }'
    done
    echo HMI_SAMPLE_END
done
""" % " ".join(UNITS)).encode(), 0o755)
