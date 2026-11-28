# carplay-wireless-readout — owner-executable read-only readout + gated enable script

**Status: scripts prepared, NOT executed anywhere** (unit: `vehicle_tested=false`; emulator:
QEMU gate still held by the data lane, `/tmp/nac-qemu-gate.lock`). Read-only Part A writes
nothing but its own `/tmp` readout. Part B is owner-gated and was not run.

## Part A — one-line command on the unit

Copy `carplay-wireless-readout.sh` to `/tmp/` on the unit (same channel you use for diag /
service access), then as root:

```sh
sh /tmp/carplay-wireless-readout.sh
```

It prints the path of a single JSON readout, e.g. `/tmp/carplay-wireless-readout-20261128-143000.json`,
containing: every matrix key with current value or a per-key error, the raw D-Bus introspection
XML of `org.ovip.diag.service.rdbi` / `org.ovip.diag.service.telecoding` /
`com.contiautomotive.diagnostic.router` (so the real read method/signature is visible),
`systemctl` status of wifi/csr_powerup/mdnsd/oip-pi-dipo/carplayapplication/rdbi,
`ip`/`lsmod`/`/dev/unifiudi0`/`/dev/usbotg1`, the CarPlay/CEDC/Wi-Fi D-Bus names,
`/etc/airplay.conf` (incl. `CarPlay/WifiTransportName`), the wifimgr hostapd shim
(`/Data/mnt-wt/public/efs/wifi/shim-hostapd.conf`), `/etc/wfd-def.conf`, and DLT tails
(`dlt-receive -a 127.0.0.1`) filtered for carplay/wifi/dipo/cinemo/bonjour/airplay + journalctl.

The unit has **no busctl/gdbus/python** — only `dbus-send` — so the script introspects with
`dbus-send --system --print-reply --dest=… / org.freedesktop.DBus.Introspectable.Introspect`,
auto-picks the first method whose name matches read/data/key, and tries candidate signatures
(`string:KEY`, `string:KEY uint32:0`, …). Per-key errors are recorded in the JSON.

### Fallback if rdbi/telecoding introspection or calls fail

1. The readout still contains the raw introspection XML — read the exact method name/args from
   it and call manually, e.g.:
   ```sh
   dbus-send --system --print-reply --dest=org.ovip.diag.service.rdbi / <IFACE>.<METHOD> string:ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000
   ```
2. Or use the HMI diagnosis menu (RDBI = "Read Data By Identifier") for the same keys.
3. Or locate the persistency files directly: `find /Data/mnt-wt -iname '*ERG*' 2>/dev/null`
   (persistency lives under `/Data/mnt-wt/…`, libpersistence_client_library + pcl keystore).
4. The DLT tail + `/etc/airplay.conf` + `shim-hostapd.conf` sections still answer the
   "is the radio/wifimgr up and which interface does NME bind" questions without D-Bus.

## Part B — gated enable (owner-only, never run by this lane)

```sh
sh /tmp/carplay-wireless-enable.sh --confirm ENABLE-NATIVE-WIRELESS-CARPLAY
sh /tmp/carplay-wireless-enable.sh --revert /tmp/cw-enable-backup-<ts>.json
```

Refuses to run without the token. Records current values to the backup JSON first (revert
snapshot), writes ONLY the minimal set (`ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000`,
`ERG_OVIP_FLAG_WIFI`, `ERG_OVIP_SSW_TELECODING_FCT_WIFI`, `ERG_DUU_BTEL_HW_WIFI_000`,
`ERG_DTW_BTEL_CONNECT_WIFI_AP_000`, `ERG_E2R_BTEL_OPTION_WIFI_000`, `ERG_OVIP_WIFI_USER_ENABLE`
= 01) via the auto-discovered diag write method, restarts `wifi.service mdnsd.service
oip-pi-dipo.service`. `--revert` writes the recorded values back. No firmware/QML/shipped
bytes are touched.

## Decisive check after Part A/B

With Wi-Fi on and a phone joined to the NAC AP, from macOS:
`dns-sd -B _carplay-ctrl._tcp local.` and `dns-sd -B _airplay._tcp local.` (+ `dns-sd -L …`
resolve, `curl http://<NAC-IP>:7000/info`). Advertised + DIPO key 01 → try iPhone wireless
CarPlay natively (dongle is fallback only). See `notes/carplay-wireless-runbook.md`.
