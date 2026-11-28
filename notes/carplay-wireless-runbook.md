# Real-unit runbook — prove native wireless CarPlay on the NAC Wave 4 (2026-11-28)

**Framing (owner directive):** the goal is **native** wireless CarPlay in the
shipped infotainment. The U2W dongle is a fallback only. The firmware ships
the wireless stack (Cinemo NME AirPlay/Bonjour receiver in
`usr/lib/cinemo/libNmeCarPlay.so`, driven by `oip-pi-dipo.service` →
`conn_DigitalIPodOut`, plus `wifimgr`/CSR SDIO Wi-Fi, `mdnsd`) — see
`notes/carplay-wireless-2026-11-28.md` and
`notes/carplay-wireless-enablement-2026-11-28.md` for the static evidence.

**Read-only first: nothing in Part A writes to the car.** Part B (enabling)
is owner-authorized diag writes only, with recorded revert values. All
diag reads go through the shipped D-Bus diag services; discover the exact
method signature on the unit before calling (generated GDBus info is not in
plain strings):

```
# on the unit (system bus):
busctl --system introspect org.ovip.diag.service.rdbi /            # "Read Data By Identifier"
busctl --system introspect org.ovip.diag.service.telecoding /
busctl --system introspect com.contiautomotive.diagnostic.router /com/contiautomotive/DiagService
# then call the read method with the key name, e.g. ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000
```

## Part A — read-only recon (safe, do this first)

1. **Services / radio state**
   ```
   systemctl status wifi.service csr_powerup.service mdnsd.service oip-pi-dipo.service ovip-sys-conn-carplayapplication.service
   ls -l /dev/unifiudi0 ; lsmod | grep -E 'unifi|csr|hydra|sdio'
   ip link            # expect unifi1 (wlan) and/or csrp2p0 if the radio is up
   busctl --system list | grep -E 'WIFI.MgrService|cedc|CarPlayQtService'
   busctl --system call com.contiautomotive.WIFI.MgrService <obj> <iface> GetStatus   # discover path via introspect
   ```
2. **Config keys (read-only via rdbi/telecoding diag)** — read and record:
   `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000`, `ERG_OVIP_FLAG_WIFI`,
   `ERG_OVIP_SSW_TELECODING_FCT_WIFI`, `ERG_DUU_BTEL_HW_WIFI_000`,
   `ERG_DTW_BTEL_CONNECT_WIFI_AP_000`, `ERG_DTU_BTEL_CONNECT_WIFI_CLI_000`,
   `ERG_E2R_BTEL_OPTION_WIFI_000`, `ERG_OVIP_WIFI_USER_ENABLE`,
   `ERG_OVIP_WIFI_USER_MODE`, `ERG_OVIP_WIFI_AP_NAME`,
   `ERG_OVIP_OBM_WIFI_AP_CONFIG_SSID`, `ERG_OVIP_OBM_WIFI_AP_CONFIG_PWD`,
   `ERG_OVIP_CARPLAY_TRUSTED_DEVICE_LIST`, `ERG_OVIP_APW_BTEL_OPTION_BLUETOOTH_000`.
   (Image defaults are all `00`/absent — see the enablement matrix. Runtime
   values live on /Data/mnt-wt persistency.)
3. **Runtime files (read-only)**: `/Data/mnt-wt/public/efs/wifi/shim-hostapd.conf`
   (AP SSID/channel written by wifimgr), `/etc/airplay.conf` if present on EFS
   (note `CarPlay/WifiTransportName` — which interface the NME wifi transport
   binds on the real unit), `/etc/services_mDNS`, DLT logs for wifimgr/DIPO.

## Part A2 — enable Wi-Fi on the unit (Settings), join the phone

4. Settings → Wi-Fi → on (this is `ERG_OVIP_WIFI_USER_ENABLE`; needs the
   telecoding `ERG_OVIP_FLAG_WIFI` / `ERG_DUU_BTEL_HW_WIFI_000` coded `01` —
   check step 2). If Settings has no Wi-Fi entry at all, the telecoding flags
   are 00 → that is the config gate (Part B).
5. wifimgr AP: check `ApStatus`/`ApReadConfig` on `com.contiautomotive.WIFI.MgrService`;
   the AP SSID comes from `ERG_OVIP_WIFI_AP_NAME` (or OBM SSID/PWD keys) and is
   materialized in `shim-hostapd.conf`. If AP mode is coded off
   (`ERG_DTW_BTEL_CONNECT_WIFI_AP_000`=00), the unit may only do STA/P2P —
   then have the phone create the hotspot and check whether the NAC joins
   (`ERG_DTU_BTEL_CONNECT_WIFI_CLI_000`).
6. From the phone: join the NAC's Wi-Fi network (or the phone hotspot the NAC
   joined), confirm `ApListSta` shows the phone's MAC on the NAC side.

## Part A3 — the decisive check from macOS

7. On the Mac (same L2 network as the NAC):
   ```
   dns-sd -B _carplay-ctrl._tcp local.      # CarPlay control advertisement
   dns-sd -B _airplay._tcp local.           # AirPlay receiver advertisement
   dns-sd -B _raop._tcp local. ; dns-sd -B _mfi-config._tcp local.
   # resolve one instance to get host/port:
   dns-sd -L "<instance name>" _carplay-ctrl._tcp local.
   # then probe the AirPlay endpoint (default port 7000):
   curl -m 5 http://<NAC-IP>:7000/info
   ```
8. **Interpretation**
   | result | meaning | next |
   |---|---|---|
   | `_carplay-ctrl._tcp` advertised **and** `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000`=01 | native wireless CarPlay is advertised+enabled | try iPhone wireless CarPlay (phone: BT+Wi-Fi on, Settings→CarPlay); watch DLT `CarPlayBonjourService`/`AirPlay servers started` |
   | advertised but DIPO key = 00 | config/telecoding gate | Part B: set the matrix keys via official diag, recorded revert |
   | not advertised | radio/wifimgr/mdnsd layer down | check step 1 (`/dev/unifiudi0`, `wifi.service`, `mdnsd.service`, DLT), `ERG_OVIP_FLAG_WIFI`/`ERG_DUU_BTEL_HW_WIFI_000` |
   | Wi-Fi AP never appears | AP mode coded off or radio absent | `ERG_DTW_BTEL_CONNECT_WIFI_AP_000`, `ERG_OVIP_WIFI_AP_NAME`, hostapd logs |

## Part B — enablement (owner-authorized writes, reversible)

9. Record the old values from Part A (that is the revert snapshot).
10. Via the **official diag telecoding service** (`org.ovip.diag.service.telecoding`,
    `pclKeyWriteData` path) set, minimally: `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000=01`,
    `ERG_OVIP_FLAG_WIFI=01`, `ERG_DUU_BTEL_HW_WIFI_000=01`,
    `ERG_DTW_BTEL_CONNECT_WIFI_AP_000=01`, `ERG_E2R_BTEL_OPTION_WIFI_000=01`,
    `ERG_OVIP_SSW_TELECODING_FCT_WIFI=01`, `ERG_OVIP_WIFI_USER_ENABLE=01`,
    AP SSID/PWD keys as needed. **Do not** touch anything else.
11. `systemctl restart wifi.service mdnsd.service oip-pi-dipo.service`
    (or use the HMI Settings toggle, which does the same via libsystemd).
12. Repeat Part A3. **Exact revert:** write the recorded Part A values back
    through the same diag service, restart the same three units, restore the
    backed-up `/etc/airplay.conf` on EFS. No firmware bytes are modified at any
    point.

## Standing constraints

`vehicle_tested=false` until these run on the unit; `installable=false`; no
firmware/QML edits; no Apple identity reuse; no MFi bypass; emulator work
stays gated behind `tools/qemu_gate.sh` (`tools/carplay-wireless-harness/`).
Wireless is **not** claimed to work until step 7 shows the advertisement with
the DIPO key enabled and a real iPhone completes a session.
