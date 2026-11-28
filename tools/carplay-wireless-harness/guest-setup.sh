#!/bin/sh
# guest-setup.sh — GATED guest-side setup for the wireless-CarPlay protocol harness.
#
# Run INSIDE a gated QEMU stock-lane boot (via emulator-rt/guest/enter-guest-rt.sh),
# only after the data lane releases tools/qemu_gate.sh. Everything here is
# RAM-only (/run, tmpfs) or a runtime systemd action: the stock rootfs is
# mounted read-only and is never written; QEMU runs with snapshot=on, so a
# reboot is a complete revert.
#
# What it does:
#   1. unmask mdnsd.service if the stock overlay masked it (mask.list), reload systemd;
#   2. start the shipped wireless path: mdnsd, oip-pi-dipo (conn_DigitalIPodOut ->
#      libNmeCarPlay), and ovip-sys-conn-carplayapplication (CarPlayApplication);
#   3. optionally place an /etc/airplay.conf (bind-mount a /run copy over the
#      read-only path) pointing the NME wifi transport at the emulated eth0;
#   4. report status. eth0 (10.0.2.15, slirp) is configured by stock net.sh.
#
# Note: wifi.service/wifimgr will still fail in the emulator (no /dev/unifiudi0,
# headless DTB disables the usdhc SDIO slot) — that is expected and is itself
# evidence that the emulator has no radio. The harness exercises the CEDC/
# Bonjour/AirPlay code over emulated Ethernet instead.
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin

say() { echo "carplay-wireless-harness: $*"; }

# 1. unmask mdnsd if masked (mask symlinks to /dev/null live in /run/systemd/system)
if [ -L /run/systemd/system/mdnsd.service ] && [ ! -e /run/systemd/system/mdnsd.service ]; then
    rm -f /run/systemd/system/mdnsd.service
    say "unmasked mdnsd.service"
fi
systemctl daemon-reload 2>/dev/null || true

# 2. start the shipped wireless/CarPlay services (runtime only, reversible)
for u in mdnsd.service oip-pi-dipo.service ovip-sys-conn-carplayapplication.service; do
    systemctl start "$u" 2>/dev/null && say "started $u" || say "start $u failed (see systemctl status)"
done

# 3. optional airplay.conf: NME reads /etc/airplay.conf; absent in the RO tree
#    (runtime file on EFS on a real unit). Bind a /run copy over the RO path.
#    Key namespace is slash-style (libNmeBaseClasses: CarPlay/WifiTransportName,
#    CarPlay/IAP/FilePath, CarPlay/Bonjour/ZeroconfType) — format inferred, verify
#    via DLT at runtime; NME falls back to built-in defaults if the file is missing.
if [ "${HARNESS_AIRPLAY_CONF:-1}" = "1" ] && [ ! -e /etc/airplay.conf ]; then
    cat > /run/airplay.conf <<'EOF'
# carplay-wireless harness: point the NME wifi transport at emulated eth0.
# Inferred key namespace (slashes) from libNmeBaseClasses.so strings; the real
# unit's file lives on EFS and may use a different layout — verify with DLT.
CarPlay/WifiTransportName=eth0
CarPlay/Bonjour/ZeroconfType=dnsresponder
EOF
    mount --bind /run/airplay.conf /etc/airplay.conf 2>/dev/null \
        && say "bind-mounted /run/airplay.conf -> /etc/airplay.conf" \
        || say "could not bind airplay.conf (NME will use built-in defaults)"
fi

# 4. report
say "--- status ---"
systemctl is-active mdnsd.service oip-pi-dipo.service ovip-sys-conn-carplayapplication.service 2>/dev/null
ip -o addr show eth0 2>/dev/null || ifconfig eth0 2>/dev/null | head -2
dbus-send --system --print-reply --dest=org.freedesktop.DBus / org.freedesktop.DBus.ListNames 2>/dev/null \
    | grep -o -E 'com\.contiautomotive\.cedc|com\.ovip\.carplay\.CarPlayQtService' | sort -u
say "done; from the host run: python3 tools/carplay-wireless-harness/host_probe.py --guest 10.0.2.15"
