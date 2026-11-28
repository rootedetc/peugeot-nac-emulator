# Wireless CarPlay on NAC Wave 4 — static investigation of the shipped wireless machinery (2026-11-28)

**Branch:** `zeron/falcon-carplay-wireless` · **Scope:** static only — strings,
symbols, DTB decompile, kernel ikconfig, systemd units, opkg lists, read-only
extraction from `firmware/w4-44.07.33.32/unpacked/`. **No QEMU run** (the data
lane owns the gate this session), no firmware/QML edits, `vehicle_tested=false`,
`installable=false`.

**Corrects:** `notes/carplay-research-2026-11-28.md` point 2 / §2.1 row 4 and §3
("no wireless machinery / no Bonjour / no AirPlay tunnel in any CarPlay
artifact") and `notes/CARPLAY-FEASIBILITY-2026-11-27.md` §1.4. Those scans
looked at the OVIP CarPlay artifacts (`libCarPlayAL.so`, `libcarplayapi.so`,
`CarPlayApplication`) and missed the **separate Cinemo/DIPO wireless stack**
(`usr/lib/cinemo/libNmeCarPlay.so` + `conn_DigitalIPodOut` + `wifimgr`). The
wireless machinery **is shipped**. What is *not* established is whether it is
**enabled** on the owner's unit or ever completes a session with a real
iPhone — that needs the real-unit checks in §5.

**Claim labels:** Fact = directly supported below · Inference = follows from
the facts · Unproven = no end-to-end evidence (anywhere).

---

## 0. Verdict summary

| Question | Verdict |
|---|---|
| Wireless code present in firmware? | **YES — Fact.** Cinemo NME CarPlay receiver (`libNmeCarPlay.so`) with AirPlay receiver server, Bonjour `_carplay-ctrl._tcp`/`_airplay._tcp`/`_raop._tcp`/`_mfi-config._tcp`, `NmeWifiTransportServer` (Wi-Fi iAP transport), plus `wifimgr` (CSR Wi-Fi mgr with AP/P2P/WFD), `mdnsd`, connman, hostapd/wpa_supplicant/dnsmasq, and the OVIP AL's `conn_WLAN` CEDC connection type. |
| Wi-Fi radio present in the unit? | **YES by shipped hardware description — Fact for the static evidence** (enabled SDIO slot in DTB, CSR `unifi_sdio`/`hydra_sdio`/`csr_sdio_mmc` modules with SDIO IDs in `modules.alias`, CSR chip firmware `.hcf` files, `csr_powerup.service`). Whether the radio actually enumerates on the owner's unit = real-unit check (§5). **In the QEMU emulator: NO — Fact** (headless DTB disables both usdhc slots that could carry it; QEMU has no CSR/unifi SDIO device model). |
| Config enabled? | **UNKNOWN — Fact that image defaults are OFF** (`ERG_OVIP_FLAG_WIFI`, `ERG_OVIP_SSW_TELECODING_FCT_WIFI`, `ERG_DUU_BTEL_HW_WIFI_000`, `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000` all default `00` in the shipped CSVs); the runtime values live in the unit's persistency, not in the image. Real-unit read required (§5). |
| Does the shipped CarPlayApplication start the NME receiver? | **Not directly — Fact.** `CarPlayApplication` (GUI) links `libCarPlayAL.so.1`/`libCarPlayAppFwkService.so`/`libCarPlayHMILib` and its systemd unit `Wants`/`After= oip-pi-dipo.service`; the NME library is instantiated by the **separate DIPO service** (`conn_DigitalIPodOut`, bus name `com.contiautomotive.cedc`) via the Cinemo class factory. NME is not "only a library": it is the session engine behind the CEDC/wireless path. |
| Can the emulator exercise the wireless path? | **Not as-is — Fact.** No SDIO slot in the headless DTB, no radio model, `mdnsd` masked. A protocol-level CEDC/AirPlay test over emulated ethernet is possible in a non-stock overlay (§6). |
| Wireless CarPlay works with a real iPhone? | **Unproven — do not claim.** Needs the §5 real-unit test. |

---

## 1. Artifact pins (SHA-256, computed 2026-11-28 from the unpacked tree)

Paths relative to `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/`
unless noted.

| artifact | SHA-256 |
|---|---|
| `usr/lib/cinemo/libNmeCarPlay.so` (1,039,160 B) | `35d2cef724429e68bb7bc296d06d718cbb8ef5ae6d89039ea1ade21f34f65dd7` |
| `usr/bin/conn_DigitalIPodOut` | `69d412d314ab87daff427d3762b5f2eee8dd79769ed720070b70b877e6a65b85` |
| `usr/sbin/wifimgr` | `eb7d4b3aa0da21f13f18529e55dfa54dfcd9aab51e804ad16fdfe7a2e041929c` |
| `usr/bin/ovip/Conn/InternetApplication` | `16dafe78e8aa01765f8d20a159870172f4aa3a9dd9c3f3eea0ef3d993ea449a1` |
| `usr/lib/ovip/AppFwk/Domains/libAfwWifiFrameworkService.so` | `f36e230128901246f9b1751177213cf18b577d06014d2e16b3c41ba22a6861d9` |
| `usr/lib/ovip/AppFwk/Domains/libAfwWifiAppService.so` | `706113c673b1b6d175e1191dcd84fdb33956ddc3fdd211ad5a51403b9cfc04b1` |
| `usr/lib/cinemo/cinemo_classes.xml` | `a17f0865c4b5e56649d48463dc666f6955d659dee8994f09f3ecb88d8ce22a8d` |
| `etc/systemd/system/wifi.service` | `cb4e7f430fd10826f2987420764d3582482c0bf5814556350485037515ad41a2` |
| `etc/systemd/system/oip-pi-dipo.service` | `13f5099f781ed246dbdc798b0b4b78ce68b7111a8944cfc78ae5b74c88a35488` |
| `etc/systemd/system/mdnsd.service` | `bbe252c862de8e41a1fc4b488b547d032f9cde32663d2768c67971d8387215d2` |
| `etc/wfd-def.conf` | `4844b78bb0b22b147357c506418e2c736d6a30260cbdce9dfcd51a5c3129ddf7` |
| `lib/modules/3.10.53…-rt56/extra/unifi_sdio.ko` | `da2f1f2ee6a977169ffd574fd954d3f8c64df67044be456f1c6505de7ddc47e2` |
| `…/extra/csr_sdio_mmc.ko` | `80f8d4967c4d16d34922754103c86a9fd2205c190cd5fc63942b432727175681` |
| `…/extra/hydra_sdio.ko` | `2272fc6a85c66dfe6d8c9e8808698d350a17eaac26c03cbe1d1cc86c8b971456` |
| `…/extra/sdio_uif_csr.ko` | `2b2402e89bb6b3ba000e3ae44be5b7d51844fa107e535fb41fd37996b28c3a7e` |
| `firmware/w4-44.07.33.32/emulator/images/board-orig.dtb` | `f4e59f998921a6b7ab6604f570205fedfa993d209c3bdd4af954e66daa54d3e4` |
| `firmware/w4-44.07.33.32/emulator/images/board-headless.dtb` | `1926fb971f548c7fa78e8852f109dde8395bda2674ca74f3bc59a4ac187e65c5` |
| `…/ubifs-root/boot/zImage` (ikconfig source) | `6b20aa706a3d155c95b538c8e9d58c6b178ff6819c8b7db995c706612648c852` |

CarPlay-side pins (from `notes/re/carplay-re-2026-11-28.md`, re-verified):
`CarPlayApplication` `22e7f9f7…74d0`, `libCarPlayAL.so.1.0.0`
`d413022b…8377`, `libcarplayapi.so.1.0.0` `43aa7379…0c5a5b` (per the re note's
flagged digest), `libCarPlayQtService.so` `a323e24b…a6a6`,
`libCarPlayAppFwkService.so` `e7e46e0b…1d2a`, `libiap.so` `333193f1…cf2a`.

---

## 2. Startup / ownership diagram (static)

```
systemd (unfocussed.target)
├─ csr_powerup.service ── /usr/sbin/csr_chip_power -c all -x on   ("Load hydra driver and powerup curator")
├─ mdnsd.service ─────── /usr/sbin/mdnsd  (Apple mDNSResponder; /etc/services_mDNS)   [masked in emulator overlay]
├─ wifi.service ──────── /usr/sbin/wifimgr  BusName=com.contiautomotive.WIFI.MgrService
│                          D-Bus API: ApEnable/ApDisable/ApReadConfig/ApWriteConfig/
│                          ApGetTetherMode/ApSetTetherMode/ApListSta/ApWpsStart/…,
│                          GetStatus/GetTechnologies/ScanEnable/…
│                          hostapd via /Data/mnt-wt/public/efs/wifi/shim-hostapd.conf,
│                          P2P iface csrp2p0, WFD /etc/wfd-def.conf, dnsmasq,
│                          start_ipfwmasq unifi1, /dev/unifiudi0, unifi_helper
│                          → libAfwWifiFrameworkService.so / libAfwWifiAppService.so
│                          → com.wifiapp.service.dbus (InternetApplication)
├─ oip-pi-dipo.service ─ /usr/bin/conn_DigitalIPodOut debug   BusName=com.contiautomotive.cedc
│                          Requires=mdnsd wayland mms oip-pi-dynamicfirewall iptables
│                          └─ CCinemoCarPlayHandler
│                             └─ Cinemo factory (cinemo_classes.xml:
│                                CinemoCarPlay → NmeCreateCinemoCarPlay, create_dll NmeCarPlay)
│                                └─ dlopen usr/lib/cinemo/libNmeCarPlay.so
│                                   ├─ AirPlay receiver server (RTSP /setup /record /info…)
│                                   ├─ CarPlayBonjourService → advertises
│                                   │    _carplay-ctrl._tcp, _airplay._tcp, _raop._tcp,
│                                   │    _mfi-config._tcp, _hap._tcp  (via mdnsd,
│                                   │    T_CARPLAY_ZEROCONF_TYPE_DNSRESPONDER)
│                                   ├─ NmeWifiTransportServer::Create(…, WifiCallback, …)  ← Wi-Fi iAP transport
│                                   ├─ file/USB iAP transport ("Cannot create iap transport
│                                   │    without file location")
│                                   └─ reads /etc/airplay.conf  (ABSENT from RO rootfs → runtime file on EFS)
└─ ovip-sys-conn-carplayapplication.service  (Wants+After=oip-pi-dipo.service, Requires=hfc.service)
   └─ /usr/share/ovip/CarPlayApplication/CarPlayApplication -platform wayland   (GUI app,
      hmi::carplay::app::GuiCarPlayApplication)
      ├─ links: libCarPlayAL.so.1, libCarPlayAppFwkService.so, libCarPlayHMILib.so.1,
      │         libcarplayapi.so.1 (CarPlayApi / CarPlayApiLowerLayer, exposed to QML via
      │         usr/lib/qt5/qml/CarPlayApi/libdeclarative_carplayapiplugin.so)
      ├─ dlopens /usr/lib/ovip/Conn/CarPlay/libATPPluginController.so — FILE ABSENT in this
      │   image (usr/lib/ovip/Conn/CarPlay/ does not exist) → runtime fallback
      │   "CarPlayApp: Couldn't load library: libATPPluginController.so!"
      ├─ D-Bus: com.ovip.carplay.CarPlayQtService @ /com/ovip/carplay/CarPlayQtService
      │         (libCarPlayQtService.so + libCarPlayDBusSvcAdaptorPlugin.so)
      └─ libCarPlayAppFwkService.so exports CarPlayService on bus com.contiautomotive.cedc
         (interfaces com.ovip.afw.CarPlayService.CEDevice/Configuration/… per
         usr/share/ovip/AppFwk/Conn/CarPlayService.xml)

libCarPlayAL.so session layer (connsvc::carplay::al):
├─ CCarPlayConnectionManager — CEDC connection types include conn_WLAN (string present)
├─ CCarPlayUSBManager — /dev/usbotg1, g_ffs + NCM gadget (carplay_ncm.conf) = WIRED path
├─ CCarPlayBluetoothManager — ERG_OVIP_APW_BTEL_OPTION_BLUETOOTH_000 (BT for discovery/HFP)
├─ CCarPlayTrustedDevicesManager — ERG_OVIP_CARPLAY_TRUSTED_DEVICE_LIST(+_LDBID)
└─ CCarPlayScreenType — fixed 7SD/7HD (unchanged by the wireless finding)
```

**Answer to Q1:** the shipped `CarPlayApplication` does **not** itself start the
NME AirPlay receiver. It is a GUI/service shell over the OVIP AL
(`libCarPlayAL`), which owns USB-gadget sessions (`CCarPlayUSBManager`,
`/dev/usbotg1`, g_ffs/NCM) **and** CEDC connections of type `conn_WLAN`. The
Cinemo NME receiver (`libNmeCarPlay.so` — AirPlay server + Bonjour +
`NmeWifiTransportServer`) is started by the separate `oip-pi-dipo.service`
(`conn_DigitalIPodOut`, bus name `com.contiautomotive.cedc`), which
`ovip-sys-conn-carplayapplication.service` explicitly `Wants`/`After`s. So NME
is not "only a library": it is the engine of the DIPO/CEDC (network, i.e.
potentially wireless) CarPlay path, and the OVIP CarPlay app depends on that
service being up. Conditions: everything is gated by
`ConditionPathExists=!/run/prohibit_service_start`, the Wi-Fi feature keys in
§4, and — for the wired path — USB plug-in (`/dev/usbotg1` watch). The
`libATPPluginController.so` dlopen target is **absent from this firmware**
(the `usr/lib/ovip/Conn/CarPlay/` directory does not exist), so the app runs
its built-in AL path with the logged fallback. **Fact** for all of the above
(files/strings/units); **Inference** for the exact runtime wiring order.

---

## 3. Wi-Fi hardware verdict — "code exists" vs "radio present" vs "config enabled"

**Code exists — Fact:** `wifimgr`, `libAfwWifi{Framework,App}Service.so`,
`wifi.service`, `com.contiautomotive.WIFI.MgrService` D-Bus activation,
connman integration, hostapd/wpa_supplicant/dnsmasq binaries, WFD config.

**Radio present (shipped hardware description) — Fact for the static evidence:**

- DTB `board-orig.dtb` (decompiled with `dtc`): aliases `mmc1`/`mmc2` →
  `usdhc@02198000` with `status="okay"`, `bus-width=<8>`, `non-removable`,
  `enable-sdio-wakeup`, `keep-power-in-suspend` — an **enabled 8-bit SDIO
  slot** (the Wi-Fi/BT combo chip slot); `mmc0` = `usdhc@02190000` 4-bit
  non-removable (storage); `usdhc@02194000`/`usdhc@0219c000` disabled.
- `modules.alias`: `sdio:c*v032A*` (CSR/Qualcomm vendor 0x032A, many device
  IDs) → `csr_sdio_mmc`; `modules.dep`: `unifi_sdio.ko → hydra_sdio.ko →
  csr_sdio_mmc.ko → oska.ko`, `sdio_uif_csr.ko → csr_sdio_mmc.ko` — the CSR
  "hydra" SDIO Wi-Fi driver chain is shipped in `extra/`.
- Chip firmware: `/lib/firmware/CSR_4422XXXX_*.hcf`, `subsys*_config*.hcf`,
  `subsys*_patch*_fw*.hcf`, per-variant dirs `csr_default/ sgm/ gwm/ wave2/`
  (package `oip-conn-csr-synergy-9300`), plus `/usr/sbin/unifi_helper`,
  `/usr/sbin/csr_chip_power`, `csr_powerup.service`/`csr_powerdown.path`.
  `wifimgr` references `/lib/firmware/unifi-sdio-0/{c4,def}_ufmib.dat` — that
  dir is **not** in the RO rootfs (loaded at runtime, EFS/persistency side).
- Kernel ikconfig (extracted from `zImage`, `CONFIG_IKCONFIG=y`):
  `CONFIG_WIRELESS=y`, `CONFIG_WIRELESS_EXT=y`, `CONFIG_CFG80211=m` +
  `CONFIG_CFG80211_WEXT=y`, **`CONFIG_MAC80211` not set** — i.e. no
  mac80211 stack; Wi-Fi is driven by the **proprietary CSR unifi wext driver**
  over SDIO (consistent with `/dev/unifiudi0` + ioctls in wifimgr).
  `CONFIG_BT=m`, `CONFIG_BT_HCIUART=m` (+ATH3K), `CONFIG_IPV6=m`,
  netfilter/iptables/NAT-MASQUERADE `=m` (for AP/tether mode).
- `wifimgr` capabilities: **AP mode** (hostapd, `shim-hostapd.conf` written
  to `/Data/mnt-wt/public/efs/wifi/`, dnsmasq, `start_ipfwmasq unifi1`),
  **P2P** (`csrp2p0`, `Starting P2P subsystem`), **WFD/Miracast**
  (`-c /etc/wfd-def.conf`: `device_name=Conti_611`, `manufacturer=CSR`,
  p2p listen/oper channel 1), STA via connman scan.

**Radio present in the QEMU emulator — NO, Fact:** the emulator boots
`-M sabrelite` with `emulator/images/board-headless.dtb`, which
`repos/psa_NAC-emulator/tools/dtb.py::headless()` derives from `board-orig.dtb`
by setting `usdhc@02190000` and `usdhc@02198000` `status="disabled"` (only
`usdhc@0219c000` is kept, repurposed for the emulator SD image). QEMU's
sabrelite has **no CSR/unifi SDIO function model** behind any usdhc, so the
guest `unifi_sdio` module has nothing to bind; `mdnsd.service` is masked in
`emulator-rt/guest/stock-overlay/mask.list`; `wifi.service` is not masked but
`wifimgr` cannot find `/dev/unifiudi0`. ⇒ **the emulator has no Wi-Fi radio,
no Bonjour responder, no AirPlay endpoint.**

**Config enabled — Unknown; image defaults OFF (Fact):** see §4. The shipped
CSVs default the Wi-Fi flags to `00`; runtime values are in the unit's
persistency (rwdata is not part of the image), so only a real-unit read
settles it.

---

## 4. Config / telecoding gates for wireless CarPlay (exact keys)

| key | referenced by | image default | role |
|---|---|---|---|
| `ERG_OVIP_FLAG_WIFI` | `usr/bin/ovip/Conn/InternetApplication`, `usr/bin/DiagSvcPrdRdbi`, `usr/share/ovip/Si/advancedCustomerSettings.csv` | `data:"00"` | global Wi-Fi feature flag (Settings → Wi-Fi visibility) |
| `ERG_OVIP_SSW_TELECODING_FCT_WIFI` | `usr/bin/DiagSvcPrdTelecoding`, `OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv` | `"00"` | telecoding: Wi-Fi function fitted |
| `ERG_DUU_BTEL_HW_WIFI_000` | registry CSV (group `Telecoding_Fct_WIFI`) | `"00"` | telecoding: Wi-Fi **hardware** present |
| `ERG_DTW_BTEL_CONNECT_WIFI_AP_000` | registry CSV | `"00"` | telecoding: Wi-Fi **AP mode** |
| `ERG_DTU_BTEL_CONNECT_WIFI_CLI_000` | registry CSV | `"00"` | telecoding: Wi-Fi **client (STA)** mode |
| `ERG_E2R_BTEL_OPTION_WIFI_000` | registry CSV | `"00"` | "BTEL has a Wi-Fi functionality" |
| `ERG_OVIP_WIFI_USER_ENABLE` / `ERG_OVIP_WIFI_USER_MODE` | `InternetApplication` | runtime persistency | user Wi-Fi on/off + mode |
| `ERG_OVIP_WIFI_AP_NAME` | registry CSV (row marked DELETED by default) | — | AP SSID |
| `ERG_OVIP_OBM_WIFI_AP_CONFIG_SSID` / `…_PWD` | `usr/bin/ovip/Conn/OnstarBoxManagerApplication` | runtime | AP credentials |
| **`ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000`** | `InternetApplication` (`CWifiPersistenceClient::readCarPlayState()` — strings "Wifi CarPlay state", "default to CarPlay", "MIRRORLINK and CARPLAY will be handled in HMI") **and** `libCarPlayAL.so` | runtime persistency | **the CarPlay-over-Wi-Fi / DIPO on-off gate** — the closest thing to a "wireless CarPlay toggle" |
| `ERG_OVIP_CARPLAY_TRUSTED_DEVICE_LIST`(+`_LDBID`) | `libCarPlayAL.so` `CCarPlayTrustedDevicesManager` | runtime | trusted wireless CarPlay devices |
| `ERG_OVIP_APW_BTEL_OPTION_BLUETOOTH_000` | `libCarPlayAL.so` `CCarPlayBluetoothManager` | runtime | BT on/off used by the AL (discovery/HFP side) |
| `/etc/airplay.conf` | `usr/lib/cinemo/libNmeCarPlay.so` only | **absent from RO rootfs** | NME AirPlay receiver config; created/read at runtime (EFS) |
| `T_CARPLAY_ZEROCONF_TYPE_DNSRESPONDER`, `T_CARPLAY_LOGCONFIG`, `T_CARPLAY_HEARTBEAT_TIMEOUT` | `libNmeCarPlay.so` env | runtime | zeroconf backend = mdnsd; log/heartbeat tuning |

**Answer to Q3:** wireless CarPlay is gated by the combination
`ERG_OVIP_FLAG_WIFI` + `ERG_OVIP_SSW_TELECODING_FCT_WIFI` +
`ERG_DUU_BTEL_HW_WIFI_000`/`ERG_DTW…AP_000` (radio fitted & AP mode) +
`ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000` (DIPO/CarPlay-over-Wi-Fi on) +
`ERG_OVIP_CARPLAY_TRUSTED_DEVICE_LIST` (paired/trusted phone), with the AP
SSID/credentials from `ERG_OVIP_WIFI_AP_NAME` / `ERG_OVIP_OBM_WIFI_AP_CONFIG_*`
and the NME receiver tuned by `/etc/airplay.conf` + Bonjour via `mdnsd`.

---

## 5. Exact real-unit checks (nothing here has been run; `vehicle_tested=false`)

1. **Is the radio there and up?** `ls /dev/unifiudi0`, `lsmod | grep -E 'unifi|csr|hydra'`,
   `ip link` for `unifi1`/`csrp2p0`, DLT/wifimgr logs (`wifimgr` app id in DLT),
   `busctl call com.contiautomotive.WIFI.MgrService … GetStatus / GetTechnologies`,
   `wifi.service`/`csr_powerup.service` status. Read
   `ERG_DUU_BTEL_HW_WIFI_000` and `ERG_OVIP_FLAG_WIFI` via the diag service
   (`DiagSvcPrdRdbi`).
2. **Is the wireless-CarPlay toggle on?** read
   `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000` (the key `readCarPlayState()` uses) and
   check the HMI Settings for the CarPlay-over-Wi-Fi/DIPO entry ("MIRRORLINK and
   CARPLAY will be handled in HMI"); check `oip-pi-dipo.service` status and the
   `com.contiautomotive.cedc` bus name owner.
3. **Is the AP up and what does it advertise?** wifimgr `ApStatus`/
   `ApReadConfig`, `/Data/mnt-wt/public/efs/wifi/shim-hostapd.conf` (SSID vs
   `ERG_OVIP_WIFI_AP_NAME`), then from a phone joined to the NAC's AP:
   **Bonjour browse for `_carplay-ctrl._tcp` and `_airplay._tcp`**
   (`dns-sd -B _carplay-ctrl._tcp local.`) — this is the single decisive check
   that the whole chain (radio → wifimgr AP → mdnsd → libNmeCarPlay
   `CarPlayBonjourService`) is live.
4. **AirPlay endpoint:** RTSP on the advertised port (AirPlay default 7000;
   `CarPlayControl connecting to %s on port %d`), `GET /info`; check
   `/etc/airplay.conf` on the rw side (EFS) for overrides.
5. **Trusted device / pairing:** `ERG_OVIP_CARPLAY_TRUSTED_DEVICE_LIST` content;
   BT side `ERG_OVIP_APW_BTEL_OPTION_BLUETOOTH_000` and `sdptool browse` for any
   CarPlay service record (the old note's open gap).
6. **Only then** a real iPhone wireless session — out of scope for this lane.

**Single next real-unit test:** with Wi-Fi enabled on the unit, from a phone
joined to the NAC's AP, browse Bonjour for **`_carplay-ctrl._tcp`** (and read
`ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000` via diag). If the service is advertised,
the wireless CarPlay accessory path is enabled end-to-end at the advertisement
level; if not, the toggle/telecoding keys above say which gate is closed.

---

## 6. Emulator: can it exercise the wireless path?

**Answer to Q4:** not as shipped — **Fact**: the emulator's headless DTB
disables both storage/SDIO usdhc controllers (`usdhc@02190000`,
`usdhc@02198000`), QEMU sabrelite has no CSR/unifi SDIO device model, `mdnsd`
is masked, and `wifimgr` has no `/dev/unifiudi0`. **The radio is absent in the
emulator.** What *can* be proven without hardware:

1. **Stock lane (no hardware model):** boot and observe `wifi.service`/
   `csr_powerup.service` failure behavior and masked `mdnsd` — documents that
   the wireless path is inert under QEMU (evidence, not a feature).
2. **Protocol-level wireless path over emulated ethernet (non-stock overlay,
   no radio needed):** the CEDC/AirPlay path is plain TCP/IP + Bonjour. Unmask
   `mdnsd.service`, start `oip-pi-dipo.service` (+ CarPlay service), attach a
   host-side harness through QEMU user networking (slirp) to the guest's `fec`
   ethernet, and drive a fake CE device: mDNS browse on 5353, CEDC session on
   `com.contiautomotive.cedc`/its TCP port, then RTSP AirPlay (SETUP/RECORD,
   H.264) against `libNmeCarPlay`'s receiver — exercising
   `NmeWifiTransportServer` + `CarPlayBonjourService` + the AL `conn_WLAN`
   handling with PCAP + DLT timestamps. This proves the shipped *code* can
   carry a wireless-style session inside the emulator; it does **not** prove a
   radio or a real iPhone.
3. **Wired path** still needs the chipidea **UDC** model (T-CARPLAY-3,
   unchanged).

**Minimal emulator test plan:** (a) stock boot, capture systemd/DLT state of
wifi/csr/mdnsd/dipo units → expect radio-absent signatures; (b) overlay with
mdnsd + dipo unmasked, harness on slirp: Bonjour announce/resolve
`_carplay-ctrl._tcp`, CEDC connect, AirPlay `/info`+`/setup`+`RECORD` with a
synthetic H.264 stream, record latency JSON under `evidence/`; (c) report —
with the explicit caveat that no SDIO radio exists in the model and no real
iPhone was involved. To model an actual radio you would need a new QEMU SDIO
device model behind `usdhc@02198000` plus a host-side AP/phone harness — a
device-model project, not built.

---

## 7. Open questions

- Runtime persistency values on the owner's unit for the §4 keys (image
  defaults are `00`; only a real-unit diag read settles enabled/disabled).
- Does `libNmeCarPlay`'s wifi transport require the NAC to be **AP**
  (`ERG_DTW…AP_000`) or also work as STA joining a phone hotspot (P2P/WFD)?
  Static strings show both AP and P2P subsystems; unresolved.
- Role split between the OVIP AL's own `conn_WLAN` CEDC handling and the
  DIPO/NME receiver for the same session — which one serves a real iPhone
  wireless session is not decidable statically.
- `libATPPluginController.so` is absent from this image (also for
  Android/Mirror) — what transport plugin was intended there is unknown.
- `/etc/airplay.conf` contents at runtime (RO tree lacks it) — read on the unit.

**Standing constraints unchanged:** no firmware/QML/shipped edits, no fake UI,
no Apple identity reuse, no MFi bypass, `vehicle_tested=false`,
`installable=false`. Wireless CarPlay is **not** claimed to work until the §5
real-unit test (Bonjour `_carplay-ctrl._tcp` advertisement + DIPO key read)
and ultimately a real-iPhone session.
