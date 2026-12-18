"""RAM-only TCG service overrides and optional guest diagnostics."""
UNITS = tuple(name + ".service" for name in (
    "ovip-sys-hmi-uifwkmasterprocess", "ovip-sys-hmi-uifwkappprocess",
    "ovip-sys-hmi-settings", "ovip-sys-veh-climate", "ovip-sys-veh-drive-app",
    "ovip-sys-media-app", "ovip-sys-conn-phone-app",
    "ovip-sys-conn-internet-app", "swl-manager",
    # The audio SystemAdapter is started by the same UI bring-up target and had
    # the identical TCG failure: /tmp/nac-headed-gal2d.log shows its
    # `stop-sigabrt timed out` right after the HMIInternalApplication abort.
    "ovip-core-audio-system-adapter",
    # In the headed v4 boot, systemd aborted DispMgrDaemon on its stock
    # start timeout before nac-gal-bind finished. The HMI master and surface
    # manager are ordered after this unit; give it the same TCG start budget.
    "ovip-core-ssw-display-manager",
))

# The display manager is the one unit that must fail *fast*. Its DispMgrDaemon
# hardcodes an 8000 ms getSockAddress() timer and never calls
# sd_notify("READY=1") when it misses that timer, so systemd would otherwise
# hold the wedged unit in `activating` for the whole TimeoutStartSec budget
# (3600 s) and block every HMI unit ordered after it. 90 s is already 10x the
# stock in-process budget: past it the unit must die and be retried, not hang.
DISPLAY_MANAGER = "ovip-core-ssw-display-manager.service"
DEFAULT_DROPIN = b"[Service]\nWatchdogSec=1800s\nTimeoutStartSec=3600s\n"
DISPLAY_MANAGER_DROPIN = (b"[Service]\nWatchdogSec=1800s\nTimeoutStartSec=90s\n"
                          b"Restart=on-failure\nRestartSec=3\n")


def dropin_for(unit):
    return DISPLAY_MANAGER_DROPIN if unit == DISPLAY_MANAGER else DEFAULT_DROPIN


def pack(builder, env):
    base = "nac-full/run/systemd/system/"
    for flag in ("NAC_TCG_WATCHDOG", "NAC_HMI_DIAG"):
        if env.get(flag, "0") not in ("0", "1"):
            raise ValueError(f"{flag} must be 0 or 1")
    if env.get("NAC_TCG_WATCHDOG") == "1":
        for unit in UNITS:
            builder.add_file(base + unit + ".d/zz-tcg.conf", dropin_for(unit))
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
for u in $units; do
    echo HMI_STOCK "$u"
    grep -E '^(Requires|After|Type|ExecStart|TimeoutSec|WatchdogSec)=' /etc/systemd/system/"$u"
done
for delay in 60 60 90 90 90; do
    sleep "$delay"
    echo HMI_SAMPLE
    ps
    dbus-send --system --print-reply --dest=org.freedesktop.DBus / org.freedesktop.DBus.ListNames
    systemctl --failed --no-pager
    for u in $units; do
        echo HMI_UNIT "$u"
        systemctl show "$u" -p WatchdogUSec -p TimeoutStartUSec -p MainPID
        systemctl --no-pager status "$u"
        journalctl --no-pager -n 12 -u "$u"
    done
    for f in /tmp/dltoffline/*.dlt; do
        [ -f "$f" ] || continue
        /usr/bin/dlt-convert -a "$f" 2>/dev/null | grep -Ei " CLAP |climate|driveapplication|mediaapplication|phoneapplication|internetapplication|showMainScreen|wd_trigger" | tail -80
    done
    echo HMI_SAMPLE_END
done
""" % " ".join(UNITS)).encode(), 0o755)
