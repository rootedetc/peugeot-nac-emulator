# Readout payload + gated enable script (2026-11-28)

Owner asked for Part A to be executable without manual introspection. Delivered under
`tools/carplay-wireless-readout/`:

- `carplay-wireless-readout.sh` — **read-only**, one-liner on the unit:
  `sh /tmp/carplay-wireless-readout.sh`. Writes a single JSON readout to
  `/tmp/carplay-wireless-readout-<ts>.json` and prints the path. It auto-introspects
  `org.ovip.diag.service.rdbi`, `org.ovip.diag.service.telecoding`,
  `com.contiautomotive.diagnostic.router` with `dbus-send` (the unit has **no busctl/gdbus/
  python** — verified in the rootfs; only `dbus-send` exists), auto-picks the first
  read-like method, tries candidate signatures, and records per-key values or per-key
  errors. Also collects: systemctl status of wifi/csr_powerup/mdnsd/oip-pi-dipo/
  carplayapplication/rdbi units, `ip`/`lsmod`/`/dev/unifiudi0`/`/dev/usbotg1`, CarPlay/CEDC/
  Wi-Fi D-Bus names, `/etc/airplay.conf` (incl. `CarPlay/WifiTransportName`), wifimgr's
  `shim-hostapd.conf`, `/etc/wfd-def.conf`, DLT tails (`dlt-receive -a 127.0.0.1` filtered
  for carplay/wifi/dipo/cinemo/bonjour/airplay) + journalctl. **No config writes.**
  Fallbacks if rdbi/telecoding calls fail: raw introspection XML is in the readout, manual
  `dbus-send … <IFACE>.<METHOD> string:<KEY>` one-liner, HMI diag menu (RDBI = Read Data By
  Identifier), or `find /Data/mnt-wt -iname '*ERG*'` on the persistency partition
  (see `tools/carplay-wireless-readout/README.md`).
- `carplay-wireless-enable.sh` — **Part B, owner-gated, NOT run**: requires
  `--confirm ENABLE-NATIVE-WIRELESS-CARPLAY`; records current values to
  `/tmp/cw-enable-backup-<ts>.json` (revert snapshot), writes only the minimal key set
  (DIPO on/off, FLAG_WIFI, SSW_TELECODING_FCT_WIFI, DUU_HW_WIFI, DTW_AP, E2R_OPTION_WIFI,
  WIFI_USER_ENABLE = 01) via the auto-discovered write method, restarts
  wifi/mdnsd/oip-pi-dipo; `--revert <backup.json>` restores. No shipped-byte changes.
- `README.md` — one-liner + fallbacks + decisive check.

Static notes baked into the scripts: the rdbi service speaks RDBI ("Read Data By
Identifier", "Wrong FunctionID!" string in `DiagSvcPrdRdbi`); the generic diag entry point
is `com.contiautomotive.diagnostic.router` → object `/com/contiautomotive/DiagService`,
interface `com.contiautomotive.diagnostic.service`, method `handle-diagsvc-function`
(`libdiagserviceaccess.so`); rdbi/telecoding units are
`ovip-core-ssw-diagnosis-rdbi.service` / `…-telecoding.service`, bus names
`org.ovip.diag.service.rdbi` / `org.ovip.diag.service.telecoding`. DLT is pulled live with
`dlt-receive -a 127.0.0.1` (dlt-daemon on localhost; log files under
`/tmp/crash_reports/dlt-transfer` per `etc/dlt-system.conf`).

## Emulator harness (item 3) — GATED, no-claim

The QEMU gate is still held by the data lane (`/tmp/nac-qemu-gate.lock`, pid 56292 at
writing), so `tools/carplay-wireless-harness/run-gated.sh` correctly refuses to start QEMU.
Nothing was run; **no claim** about `_carplay-ctrl._tcp`/`_airplay._tcp` advertisement over
eth0 or `/info` output. When the gate is released, the run is: stock-lane boot → guest
`tools/carplay-wireless-harness/guest-setup.sh` (unmask mdnsd, start mdnsd + oip-pi-dipo +
carplayapplication, bind-mount `/run/airplay.conf` with `CarPlay/WifiTransportName=eth0`) →
host `python3 tools/carplay-wireless-harness/host_probe.py --guest 10.0.2.15`. If the NME
transport refuses eth0, that result is reported as-is and the harness stops at the design
(no-claim marker per the directive).

Commits: see branch log (`tools/carplay-wireless-readout/` + this note).
