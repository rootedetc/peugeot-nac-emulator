# Native wireless CarPlay — enablement investigation (static/design, 2026-11-28)

**Branch:** `zeron/falcon-carplay-wireless` · **Owner directive (2026-11-28):**
native wireless CarPlay in the shipped infotainment is the goal; the U2W
dongle is fallback only. The unit has BT + Wi-Fi + DAB, and the firmware ships
the NME AirPlay/Bonjour/Wi-Fi stack + CSR SDIO radio — "wireless impossible" is
not acceptable.

**Scope:** static + design only. No QEMU (gate held by the data lane —
`/tmp/nac-qemu-gate.lock` pid present at writing; harness is gated/no-claim).
No firmware/QML/shipped-byte edits. `vehicle_tested=false`,
`installable=false`. Inputs: `notes/carplay-wireless-2026-11-28.md` (pins,
hardware verdict), read-only tree
`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/`.

---

## 1. Exact DIPO / wireless startup chain (Q1)

```
unfocussed.target
├─ csr_powerup.service        /usr/sbin/csr_chip_power -c all -x on   (hydra driver + chip power)
├─ wifi.service               /usr/sbin/wifimgr  BusName=com.contiautomotive.WIFI.MgrService
│                              After/Wants=csr_powerup, connman; AP via hostapd (EFS shim-hostapd.conf),
│                              P2P csrp2p0, WFD /etc/wfd-def.conf, /dev/unifiudi0, unifi_helper
├─ mdnsd.service              /usr/sbin/mdnsd  (Apple mDNSResponder; masked in emulator overlay)
├─ oip-pi-dipo.service        /usr/bin/conn_DigitalIPodOut debug  BusName=com.contiautomotive.cedc
│                              Requires=mdnsd wayland mms oip-pi-dynamicfirewall iptables
│                              └─ CCinemoCarPlayHandler → Cinemo factory (cinemo_classes.xml:
│                                 CinemoCarPlay → NmeCreateCinemoCarPlay, create_dll NmeCarPlay)
│                                 └─ dlopen usr/lib/cinemo/libNmeCarPlay.so
│                                    ├─ AirPlay RTSP receiver, CarPlayBonjourService
│                                    │   (_carplay-ctrl/_airplay/_raop/_mfi-config._tcp via mdnsd)
│                                    ├─ NmeWifiTransportServer (config key CarPlay/WifiTransportName)
│                                    ├─ file/USB iAP transport (CarPlay/IAP/FilePath)
│                                    └─ reads /etc/airplay.conf (RO tree lacks it → runtime EFS file)
└─ ovip-sys-conn-carplayapplication.service  (Wants+After=oip-pi-dipo.service, Requires=hfc.service)
   └─ CarPlayApplication -platform wayland
      ├─ links libCarPlayAL.so.1 (CCarPlayConnectionManager: conn_USB + conn_WLAN,
      │    CCarPlayUSBManager /dev/usbotg1 g_ffs/NCM, CCarPlayBluetoothManager,
      │    CCarPlayTrustedDevicesManager), libCarPlayAppFwkService.so (CarPlayService on
      │    bus com.contiautomotive.cedc), libCarPlayHMILib, libcarplayapi (QML CarPlayApi)
      └─ dlopen /usr/lib/ovip/Conn/CarPlay/libATPPluginController.so → dlsym startCarPlayAtp /
         startCarPlayAppATP — FILE ABSENT in this image (dir does not exist) → logged fallback
         "CarPlayApp: Couldn't load library: libATPPluginController.so!" / "pointer 0"
```

**USB vs CEDC/WLAN decision (Q1):** `libCarPlayAL.so` carries the
`CE_DEV_ConnectionType` enum with exactly the strings `conn_USB` and
`conn_WLAN`. `CCarPlayUSBManager` watches `/dev/usbotg1` (gadget plug-in →
wired iAP2/NCM session). The CEDC side (`libCarPlayAppFwkService.so` on bus
`com.contiautomotive.cedc`, object `/com/contiautomotive/cedc`, interfaces
`…CEDevice/Configuration/ResourceSynchronization/ServiceControl/System`,
methods `connect`/`disconnect`/`getCEDeviceList`/`getConnectionState`…)
accepts CE devices over the **network** when "the CEDC service gets active the
service starts to listen on the network for CEDC capable CE devices"
(string in `conn_DigitalIPodOut`). DIPO ("Digital iPod Out") is the CE-device
dock protocol; CarPlay-over-DIPO is the wireless path. **Fact** for the
strings/units; **Inference** for the exact runtime arbitration between
conn_USB and conn_WLAN (no decompile of `CCarPlayConnectionManager` yet —
next RE step if the lane continues).

**What starts/stops DIPO:** `oip-pi-dipo.service` is `WantedBy=unfocussed.target`
with `ConditionPathExists=!/run/prohibit_service_start` (the staged-start
mechanism; `ovip-sys-start-unfocussed-staged.service` references
`/run/prohibit_service_start`). The **config gate** is
`ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000`, read by `UIFwkMasterProcess`,
`libHMIMasterLib.so`, `InternetApplication`
(`CWifiPersistenceClient::readCarPlayState()`, strings "Wifi CarPlay state",
"default to CarPlay", "MIRRORLINK and CARPLAY will be handled in HMI") and
`libCarPlayAL.so` — i.e. the HMI Settings toggle starts/stops DIPO via
libsystemd (UIFwkMasterProcess links `libsystemd-daemon`). **Fact** for the
readers/units; **Inference** that the HMI toggle calls StartUnit/StopUnit on
`oip-pi-dipo.service`.

---

## 2. Read-only enablement matrix (Q2) — no writes to the car

Runtime values live in the **persistency keystore on the writeable /Data
partition** (`/Data/mnt-wt/...`, `libpersistence_client_library.so.7` +
`libpcl-keystore-plugin*`; the RO image only carries defaults). Read paths:
D-Bus diag services — `org.ovip.diag.service.rdbi` ("Read Data By Identifier",
`DiagSvcPrdRdbi`, unit `ovip-core-ssw-diagnosis-rdbi.service`) and
`org.ovip.diag.service.telecoding` (`DiagSvcPrdTelecoding`, both use
`pclKeyReadData`), and the diag router `com.contiautomotive.diagnostic.router`
(`diagMgrProcess`, object `/com/contiautomotive/DiagService`, generated
interface `com.contiautomotive.diagnostic.service`, method
`handle-diagsvc-function`). Exact method signatures are in the binaries'
generated GDBus info, not plain strings — on the unit, discover first:
`busctl --system introspect org.ovip.diag.service.rdbi /` (then call), or use
the HMI diag menu. All of the below are **reads**.

| key | image default | where runtime value lives | how to read (read-only) | value that enables native wireless |
|---|---|---|---|---|
| `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000` | `00` (CodingCstCodingFile DefVal, Start 07h) | persistency (/Data/mnt-wt), type SYS/ldbid 0 | rdbi/telecoding D-Bus read; SysCfg map `etc/SysCfg/SysCfgMapCodingFile.xml` | **`01`** — DIPO/CarPlay-over-Wi-Fi on ("Wifi CarPlay state") |
| `ERG_OVIP_FLAG_WIFI` | `00` (advancedCustomerSettings.csv) | persistency, owner `ovip-sys-conn-internet-app` | rdbi read (DiagSvcPrdRdbi references it) + `com.wifiapp.service.dbus` `getAvailability` | `01` — Wi-Fi feature visible/enabled |
| `ERG_OVIP_SSW_TELECODING_FCT_WIFI` | `00` (registry CSV) | telecoding storage | telecoding diag service read | `01` — Wi-Fi function coded |
| `ERG_DUU_BTEL_HW_WIFI_000` | `00` (Start 00h) | telecoding storage | telecoding read | `01` — Wi-Fi hardware coded present |
| `ERG_DTW_BTEL_CONNECT_WIFI_AP_000` | `00` | telecoding storage | telecoding read | **`01`** — AP mode coded (needed for phone-joins-NAC model) |
| `ERG_DTU_BTEL_CONNECT_WIFI_CLI_000` | `00` | telecoding storage | telecoding read | `01` if STA/client mode is used instead |
| `ERG_E2R_BTEL_OPTION_WIFI_000` | `00` | telecoding storage | telecoding read | `01` — "BTEL has Wi-Fi functionality" |
| `ERG_OVIP_WIFI_AP_NAME` | row DELETED by default | persistency (InternetApplication) | rdbi read; effective SSID also in `/Data/mnt-wt/public/efs/wifi/shim-hostapd.conf` (wifimgr writes it) | any SSID string; phone must join this network |
| `ERG_OVIP_OBM_WIFI_AP_CONFIG_SSID` / `…_PWD` | runtime | persistency (OnstarBoxManagerApplication) | rdbi read | AP credentials if OBM-managed AP is used |
| `ERG_OVIP_WIFI_USER_ENABLE` / `ERG_OVIP_WIFI_USER_MODE` | runtime | persistency (InternetApplication) | rdbi read / Settings | `01` user Wi-Fi on |
| `ERG_OVIP_CARPLAY_TRUSTED_DEVICE_LIST`(+`_LDBID`) | runtime | persistency (libCarPlayAL CCarPlayTrustedDevicesManager) | rdbi read | phone BT/Wi-Fi ID present = trusted wireless device |
| `ERG_OVIP_APW_BTEL_OPTION_BLUETOOTH_000` | runtime | persistency (libCarPlayAL CCarPlayBluetoothManager) | rdbi read | BT on for discovery/HFP |
| `/etc/airplay.conf` (+ cinemo keys `CarPlay/WifiTransportName`, `CarPlay/IAP/FilePath`, `CarPlay/Bonjour/ZeroconfType`, `Xui/CarPlay/WiFiChannel/WiFiPassphrase/BluetoothAddress`) | absent from RO rootfs | runtime EFS file | `cat` on the unit (rw partition) | `CarPlay/WifiTransportName` = the WLAN interface (real unit) — confirms which interface the NME wifi transport binds |

Enabling values `01` are **Inference** from flag naming + `00` defaults; the
real unit's current values decide everything — read them first (runbook).

---

## 3. Missing libATPPluginController.so (Q3)

- **Fact:** `/usr/lib/ovip/Conn/CarPlay/` does not exist in this image; the
  same dlopen path is absent for Android (`/usr/lib/ovip/Android/…`) and
  Mirror. `CarPlayApplication` dlopens it and dlsym's `startCarPlayAtp` /
  `startCarPlayAppATP` (+ `catchATPSignal`), logging "Couldn't load library" /
  "pointer 0" on failure.
- **Verdict: NOT required for the DIPO/wireless path.** `conn_DigitalIPodOut`
  contains no ATP reference (grep over the tree: only CarPlayApplication,
  AndroidAutoApp, MirrorApp). The DIPO service loads NME through the Cinemo
  class factory directly. The ATP plugin is the *app-side* transport plugin
  launcher for the CarPlayApplication GUI path (wired ATP); its absence makes
  CarPlayApplication log a fallback and continue with the built-in AL —
  **Inference**, since the failure branch is not decompiled.
- **Data/config path without patching shipped bytes: YES.** The wireless
  session engine (NME) is started by `oip-pi-dipo.service` — a runtime
  `systemctl start` needs no byte patch — and its interface/transport choice
  is data: `CarPlay/WifiTransportName` in `/etc/airplay.conf` (rw file).
  **Minimal patch surface, if one were ever genuinely required: only the
  missing `libATPPluginController.so` for the CarPlayApplication ATP path —
  and only if the DIPO path proves insufficient.** Not done, not needed so
  far; documented here per the directive.

---

## 4. Reversible enablement design (Q4) — no shipped-byte patch

**Emulator (first, gated):** `tools/carplay-wireless-harness/` —
`run-gated.sh` (refuses while the gate lock is held), `guest-setup.sh`
(RAM-only: unmask mdnsd, start mdnsd + oip-pi-dipo + carplayapplication,
optionally bind-mount `/run/airplay.conf` with `CarPlay/WifiTransportName=eth0`
over the RO `/etc/airplay.conf`), `host_probe.py` (unicast DNS-SD browse of
`_carplay-ctrl._tcp` / `_airplay._tcp` to 10.0.2.15:5353 + RTSP `/info`).
Revert = QEMU `snapshot=on` reboot; nothing persists. Proves: Bonjour
advertisement + AirPlay control reachability of the shipped code over IP.
Cannot prove: MFi/iAP2/H.264/real iPhone/radio (no SDIO model — Fact).
NME transport binding: `NmeWifiTransportServer::Create(…, WifiCallback,
NmeString)` takes an explicit interface name from config — it is **not
string-hard-bound to a WLAN device** in shipped bytes (no `unifi`/`wlan`
match in the lib; `interfaceName`/`ifindex`/`bind` are generic), so an
Ethernet-pointed config is a data change, not a patch. **Inference** — verify
at runtime via DLT.

**Real unit (owner-authorized, reversible):** (1) read-only recon + key
reads per the runbook (`notes/carplay-wireless-runbook.md`); (2) write only
the matrix keys via the **official diag telecoding service**
(`pclKeyWriteData` path in `DiagSvcPrdTelecoding`) after recording old
values; (3) `systemctl restart wifi.service oip-pi-dipo.service` (or let the
HMI toggle do it); (4) decisive check: from macOS on the NAC AP,
`dns-sd -B _carplay-ctrl._tcp local.` then iPhone wireless CarPlay;
(5) **exact revert:** write back the recorded key values, restart the same
units, remove any runtime airplay.conf changes (it lives on EFS — back it up
first). No firmware writes anywhere in this design.

---

## 5. Single most likely reason native wireless is off

**Configuration, not hardware or code:** the feature is compiled in and the
radio slot is wired (DTB/modules/firmware — see
`notes/carplay-wireless-2026-11-28.md` §3), but every gate defaults to `00`
in the shipped coding files — above all **`ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000`
(DIPO/CarPlay-over-Wi-Fi off, the key the HMI reads as "Wifi CarPlay state")
and `ERG_DTW_BTEL_CONNECT_WIFI_AP_000` (Wi-Fi AP mode off)**, plus
`ERG_OVIP_FLAG_WIFI` / `ERG_DUU_BTEL_HW_WIFI_000` at 00. If the unit's
runtime values are also 00, that alone explains "no wireless CarPlay" with
full hardware present. If they read 01, the next suspects are
`/run/prohibit_service_start` staging or `mdnsd`/`wifimgr` not running — all
decidable by the runbook's read-only checks.

**Decisive check (unchanged, Q5):** on the real unit with Wi-Fi on, from a
phone joined to the NAC AP: `dns-sd -B _carplay-ctrl._tcp local.` (+ read
`ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000` via diag). Advertised+enabled → try
iPhone wireless CarPlay natively; advertised+key=00 → telecoding gate (matrix
§2); not advertised → radio/wifimgr/mdnsd layer.
