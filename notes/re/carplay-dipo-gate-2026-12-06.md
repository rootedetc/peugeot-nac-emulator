# CarPlay DIPO telecoding gate — full read/write path and the other startup gates (RE, 2026-12-06)

**Lane:** `zeron/orch-re-carplay-dipo` (W39, OFFLINE) · **Scope:** static RE of
the shipped W4 image plus a data-only enablement design. No QEMU, no build, no
firmware/QML/binary edits. `vehicle_tested=false`, `installable=false`.
**Parent blocker:** B6 / P5a (CarPlay app never reaches `setClientProperties`;
the gate in W7's note `notes/re/carplay-init-gate-2026-12-06.md`).
**Builds on (does not re-derive):** W7's gate note, W12's
`notes/re/settings-pers-admin-2026-12-06.md` (PAS/PCL/RCT), and the local
decomp dumps `decomp/libCarPlayAL.c`, `decomp/hmimaster-full.c`,
`decomp/pcl-all.c`, `decomp/persadmin-all.c`.

All paths below are relative to
`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/` (read-only).
Addresses are ELF virtual addresses (vaddr) as emitted by `objdump -d`; file
offsets are given where they are the stable evidence anchor.

---

## 0. Verdict

1. **The DIPO coding gate is confirmed exactly as W7 recorded, and it has a
   second, earlier layer that W7 left as an open question.** The CarPlay app
   asks the local `SystemConfigurationService` for the feature cap `"DIPO"`;
   that implementation reads a **10-byte PCL blob
   `ERG_OVIP_LOADING_SETUP_VARIANTS`** and tests **byte 2, bit 4** (mask
   `0x10`). That blob has **no registry row and no value in any of the four
   shipped factory documents** (on a real unit it is produced by the loading
   setup, so its real value follows the vehicle coding); in the emulator, unless
   it is seeded, the cap answers its caller default (`0`) and the coding key
   `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000` is **never read at all**.
   Enabling only the coding byte is therefore useless unless the cap blob is
   present and has that bit set (or the caller default/answer is changed,
   which we do not do).
2. **Two layers, both in RAM-only, data-only form, are enough to open the
   app's own gate:** (a) `ERG_OVIP_LOADING_SETUP_VARIANTS` with byte2|=`0x10`,
   and (b) `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000` = one byte `0x01`, both visible
   in the CarPlay process's PCL namespace (app id `ovip-sys-conn-carplay`,
   PAS up). The shipped default of (b) is a **single `0x00` byte**, not the
   ASCII string "00"; writing ASCII `30 30` would *enable* the gate spuriously
   (`buf[0]='0'`).
3. **A third gate exists in the HMI master, and it is an OR of three keys:**
   `HMIMaster::HMIMaster()` (libHMIMasterLib) builds
   `COffboardStateAvailability`, loads DiPO / MirrorLink / Android-Auto coding
   keys and sets off-board availability = `DiPO != 0 || ML != 0 || AAP != 0`.
   All three ship `00` in the registry; the **factory defaults set MirrorLink
   to `01`**, and if a key cannot be read the byte keeps its initial `1`
   (fail-open). In today's emulator the master's RCT declares none of them, so
   this gate is fail-open; it must be kept open deliberately if it is seeded.
4. **Every other ERG_OVIP key on the startup chain is enumerated in §4**
   (startup constructors called from `CCarPlayManagerModel::CCarPlayManagerModel`
   / `CCarPlayDiagnosis` ctor / managers' `init`). Only the DIPO cap+coding
   pair and the HMI off-board OR-gate block *CarPlay availability*; the rest
   are parameters (video timing/LUM, carline/brand/manufacturer/model),
   feature gates (privacy, climate, Bluetooth) or runtime state (trusted
   device list, route, PPUID) that do not emit `StopApplication`.
5. **Production write path:** telecoding/calibration writes are performed by
   `diagMgrProcess` (PCL app id `ovip-core-ssw-diagnosis`) and
   `DiagSvcTsw` (app id `ovip-core-ssw-diagnosis-tsw`); the coding document
   maps `DZR_BTEL_DIPO_ON_OFF_000` to **telecoding byte 7 bit 5 (mask 0x20)**
   and the PCL key, and the diag process writes the 1-byte function value
   through `pclKeyWriteData`. The cap blob's producer is the loading-setup
   path; `DiagSvcTsw` *reads* it (0x27c1c) and `diagMgrProcess` carries the
   literal, but **the exact blob writer call site is no-claim** (see §7).

---

## 1. Artifacts

| artifact | role | sha256 |
|---|---|---|
| `usr/lib/ovip/Conn/libCarPlayAL.so.1.0.0` | CarPlay app logic; contains the whole `CCarPlayDiagnosis` gate | `d413022b0a324ac14c890c90892cc3ba246786a1d2e7e36a366f03d4d7c18377` |
| `usr/lib/libSystemConfiguration.so` | implements `appFwk_scGetFeatureCapValue` / `scGetFeatureCapValue` (the `"DIPO"` cap) | `0946b3f98c4e5655b3821e58ca4a3010356999099d0b38f1a190d7e585124ab8` |
| `usr/lib/ovip/UIFramework/HMIMasterLib/libHMIMasterLib.so.1.0.0` | HMI master; `COffboardStateAvailability` OR-gate | `0af842e06f2786a920c6edd688b252c8bf7b32e5286521f37a0b0f53cbf979ec` |
| `usr/lib/ovip/UIFramework/HMIUtils/libHMIUtils.so.1.0.0` | `CPersistence::CKey::load` used by the master | `3df06609f6ca617d4c528b529341cbd78a0be536055debd29435f20fba5ca1b8` |
| `usr/lib/libpersistence_client_library.so.7.3.10` | PCL client (`pclInitLibrary`, `pclKey*`) | `7efeed9a6bd8364f705e7a919beee3ae91a8996cb723be983acfd3a01a08255a` |
| `usr/bin/diagMgrProcess` | SSW diagnosis master; telecoding read/write | `da442913190304471fe30f08f5f7ea366ee7fece1830fe742431028b8f85730c` |
| `usr/bin/DiagSvcTsw` | SSW diagnostic service TSW; reads the caps blob | `ca228e4ac60f538bc469679a839219c55363fd2b1ac03968a41eadedfe78001a` |
| `usr/lib/libswlprodext.so` | SWL production extension; reads the caps blob | `545d757483780036733fd57de4a5dbddcb80fcad5ce61e280b7cf050574a5bd5` |
| `usr/share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv` | registry (ids/sizes/defaults/owners) | `e83eca1d264a736ae21ac9fdec562474705986ee2666137327a2183587c3a820` |
| `etc/SysCfg/SysCfgMapCodingFile.xml` | coding-function → PCL key mapping | `99158f334f7abf3619fedd2d1b8203809aedfa8258368c8740190646730bb4a8` |
| `etc/SysCfg/CodingCstCodingFile.xml` | coding-frame byte/bit + default | `358091db0e28147692c4ec2a4d238318542d8168c97923324cd43c59e23ea59` |
| `usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess` | also names the DIPO key (role no-claim) | `cbb706eca74ff9927617e03ec4809f395ea38454e3813320c3d070eb841ee5f4` |
| `usr/bin/ovip/Conn/InternetApplication` | `CWifiPersistenceClient::readCarPlayState` names the key (role no-claim) | `16dafe78e8aa01765f8d20a159870172f4aa3a9dd9c3f3eea0ef3d993ea449a1` |

**REA status (honest):** the native providers cannot analyse ARM ELF on this
host (Ghidra 12.1.4 < required 12.2; Hopper/IDA/Kuna absent;
`inspect_binary_layout` is Linux-x64 only). The REA `inspect_with_objdump`
provider did run and retains **artifact-identity Evidence** (SHA-256) for:
`libCarPlayAL.so.1.0.0` `ev_848b37b8da9f7fca3d5952c43263ef5ab40f0cc14e651129b1a7964d0a796ef3`
(parent `ev_2ea5532d0286b95c5b71767f2f58957cebc6bb5223362a99943edd1e1383f10a`),
`libSystemConfiguration.so` `ev_785c2bb1e897fb6150c7ecd3e7c0dc20c741d3ead81eae893cd093aab6f45db5`
(parent `ev_72cfa34346dbe3969ea08dc09f651d6fd7f380d6c4ff96f2cd5c5fa0a9e89356`),
`libHMIMasterLib.so.1.0.0` `ev_17f65ab2b3e275e741a2f0ae254ba9584c214c50673dbf194c6fbbfa5cedd9ab`
(parent `ev_fc869bab81f8026cbcd5d485c4cdaa193b8a822bb710cb346420414fb0634011`).
Symbol-scoped disassembly through REA returned empty stdout (Apple `objdump
--disassemble=<sym>` does not handle these prelinked ARM objects), so every
instruction address below is from the local reproduction command in §8.

---

## 2. The DIPO coding gate — exact read path (libCarPlayAL `d413022b…`)

Control flow (all confirmed in `decomp/libCarPlayAL.c` and re-checked in
`objdump -d`):

```
CarPlayApplication main()
 └ CCarPlayAppLogicMain::onStartApplication()                 0x37d49ca8
    ├ isCarPlayAvailable()  <call 0x37d49dd4>                 0x37d831bc
    │   └ return this[8]  <ldrb r0,[r8,#8] at 0x37d832e4>
    ├ false -> HmiAfwkBase::emitStopApplication() <0x37d49f1c>
    └ true  -> HmiAfwkBase::emitStartApplication() <0x37d49fd0>

CCarPlayDiagnosis::getInstance()                              0x37d8def0
 └ CCarPlayDiagnosis::CCarPlayDiagnosis()                     0x37d8dc00
    ├ pclInitLibrary("ovip-sys-conn-carplay", 1)  <call 0x37d8dda8>
    │     literal "ovip-sys-conn-carplay" @ vaddr 0x37e20f38 (file 0x120f38)
    ├ readCarPlayVideoLUMFromPersitency(this)     <call 0x37d8ddb0>
    ├ readProductPlanIDFromPersistency(this)      <call 0x37d8ddb8>
    └ readInfoFromSSW(this)                       <call 0x37d8ddc0>
       └ readCarPlayAvailability(iface)          0x37d869f0
          ├ cap = iface->vtable[0x30]("DIPO", 0)  <blx r12 at 0x37d86a6c>
          ├ cap != 1 -> this[8] = 0               ("Carplay Feature NOT available")
          └ cap == 1 -> this[8] = 1
                       readCarPlayAvailabilityKeyFromPersistency()  <call 0x37d86ec4>
                         0x37d8630c
                         └ readSingleByteKeyFromPCL(0,
                              "ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000", &b)
                              <call 0x37d86454>; string vaddr 0x37e206f4
                            ├ ok  -> this[8] = (b != 0)   (decomp 0x37d8630c tail)
                            └ fail-> this[8] stays 0
```

`readSingleByteKeyFromPCL` (`0x37d852a8`):

| step | vaddr | behaviour |
|---|---|---|
| `pclKeyGetSize(0,key,0,0)` | `0x37d853f4` | `n = row size`; `n < 1` → warn + false |
| `pclKeyReadData(0,key,0,0,buf,n)` | `0x37d85578` | `rc < 0` → warn + false |
| `*out = buf[0]` | tail | **raw first byte**, no hex/string parsing |

**Semantics / default:** the registry row is
`1;ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000;0x010088b4;1;1;;ovip-sys-conn-carplay;CONNSVC;PSA_NAC_WAVEX;uidn3539;;;Coding;Telecoding_Fct_BTEL; --- ;default;…`
with `"size":"1","data":"00"` (CSV line 214) → **one byte `0x00`**, gate
false. The CSV `data` field is hex bytes, not text: e.g.
`ERG_OIP_MMS_GPS_NMEA_TYPES` has `"data":"6e6f6e65"` (= `none`) and
`ERG_OIP_HWI_APPLE_AUTH_DEVICE` `"data":"2f6465762f737069646576342e30"` (= `/dev/spidev4.0`),
so `"00"` is exactly one `0x00` byte. (Writing the two ASCII characters
`"00"` would store `30 30`, whose first byte is non-zero and would *enable*
the gate spuriously.) The `0x010088b4` "raw-byte key" is the
registry/telecoding resource id; the PCL API here is called with the **name
string** and `ldbid = 0` (`User=SYS`, `Seat=0` per
`SysCfgMapCodingFile.xml` 1136–1151).

`onStartApplication` is therefore a hard stop: gate false ⇒ the app calls
`emitStopApplication()`; nothing downstream (AppFwk registration,
`setClientProperties`, geometry) is reached. This is the B6 stop point.

---

## 3. The feature-cap layer — `appFwk_scGetFeatureCapValue("DIPO")`

W7 left this open ("does the cap read ERG_OVIP_SVR_APPLE_DIPO?"). It does
**not** read that key directly:

```
libCarPlayAL readCarPlayAvailability (0x37d869f0)
 └ SystemConfigurationService plugin (bustype=local, in-process)
    libSystemConfigurationService.so appFwk_scGetFeatureCapValue 0x378441c4
    └ libSystemConfiguration.so scGetFeatureCapValue             0x37956828
       ├ static table g_astructFeatCapTable @ vaddr 0x379644fc
       │   {char* name, uint32 id}: GN_BASE 0x0002, COVER_ART 0x0102,
       │   VOICEREC 0x0202, MIRRORLINK 0x0302, DIPO 0x0402, VIDEO 0x0502
       ├ strcmp(name, "DIPO") -> id 0x0402  (bytes: low=byte index 2,
       │   high=bit number 4)
       ├ pclKeyReadData(0, "ERG_OVIP_LOADING_SETUP_VARIANTS", 0,0, buf, 10)
       │   key literal @ vaddr 0x37959ab0  <call 0x3795693c>
       ├ rc != 10 -> return caller default (0)   <0x379568a0>
       └ rc == 10 -> cap = (buf[2] >> 4) & 1     <0x379569ec..0x37956a10>
```

So the **exact cap input is `ERG_OVIP_LOADING_SETUP_VARIANTS`, byte 2, bit 4
(`0x10`)**, read as a 10-byte PCL value. The name is also confirmed in
`usr/lib/libswlprodext.so` (`… could not be read from persistency !`),
`usr/bin/DiagSvcTsw` (read at `0x27c1c`, function start `0x27bd8`) and
`usr/bin/diagMgrProcess` (string at vaddr `0x20cec`). It has **no row in the
registry CSV and no value in the two shipped factory-default documents**, so on
a unit where PCL works but the blob was never produced the cap is `0`.

`ERG_OVIP_SVR_APPLE_DIPO` (`0x0100bf80`, size 1, default `00`, owner
`ovip-core-ssw-diag-calibration`, `Calibration_Fct_SVR`, `CodingCstCodingFile.xml`
5189–5200: byte 0, mask `0x80`) is a **calibration input**, not a PCL key read
by this path. Whether the loading-setup blob is derived from that calibration
bit at production is **not observed** (see §7) — writing the calibration bit
alone will not update the blob at runtime.

---

## 4. PCL backing store (RCT row / pers_admin) — how the value is stored

From `decomp/pcl-all.c`, `decomp/persadmin-all.c`, W12's note and
`tools/make_rct_fixture.py`:

| element | observation | address / path |
|---|---|---|
| init / app id | `pclInitLibrary(name, 1)` stores the per-process app id; RCT gate `stat()`s the per-app dir, warn only if absent | `0x35623d1c`; `check_if_rct_exists_for_app 0x35635ffc` |
| hard failure | PAS IPC down ⇒ `pclInitLibrary` returns `-0x24` (−36) and every key call fails | (W7 measured `rc=-36`) |
| RCT file | `/Data/mnt-wt/<app>/resource-table-cfg.itz` (fallback `/Data/mnt-rd/…`); the emulator also copies to `/Data/mnt-c`, `/node`, `/defaultData`, `/user/1`, `/shared_public` | `hmi-start.sh` seed block |
| RCT row | 212-byte `PersistenceConfigurationKey_s`: `policy, storage, type, permission, max_size, responsible[64], custom_name[64], customID[64]` | `tools/make_rct_fixture.py:cfg_blob`; parser in `persadmin-all.c` (`policy/storage/type/permission/max_size/responsible/custom_name/customID`) |
| storage scopes | `storage 0` local (per app), `1` shared_public, `2` custom (`custom_name = shared_group_XX`); DB path is built from app id + user/seat + scope | `get_db_path_and_key 0x35635894`, `get_db_context 0x35635d04` |
| key access | `pclCheckDataAccess` refuses if PCL uninitialised / RCT absent / locked | `0x35636540` |
| read | `pclKeyGetSize` (`0x35627e1c`) then `pclKeyReadData` (`0x356280c8`) → `persistence_get_data` (`0x35631150`); **if no DB value, `pers_get_defaults` (`0x35630338`) returns the RCT row default** | — |
| write | `pclKeyWriteData` (`0x356283bc`) → `persistence_set_data` (`0x35631698`) → `persComDbWriteKey` + change notification; returns bytes written (`rc > 0` success) | — |
| PAS | `pers_admin_svc`, bus name `org.genivi.persistence.admin`, object `/org/genivi/persistence/admin`; the on-car RCTs are installed by the persistence resource install (`persadmin_tool`), not present in the rootfs | W12 §A/§C |

**Consequence for the gate:** a read succeeds only if (a) PAS is up,
(b) the calling process's app id has an RCT file, (c) that RCT declares the key
row (else `Not RCT available`), and (d) the RCT is not locked. If the row is
declared but no value was written, the **row default** is returned — for DIPO
that is `0x00`, so the gate stays false. A write is scoped to the caller's
storage scope, not to the row's `responsible` app: the diag process writes under
`ovip-core-ssw-diagnosis`, so the consumer only sees it when the row/DB is a
**shared** scope (on-car design, inference) or when the same app id seeds it
(emulator shortcut).

---

## 5. Gate matrix — every ERG_/PCL key read on the CarPlay startup chain

`Startup` = reachable from `CarPlayApplication` start without a D-Bus round
trip: `CCarPlayDiagnosis` ctor, `CCarPlayManagerModel` (lazy
`getInstance` `0x37d521a4` → ctor `0x37d51b48`, which constructs
`ConfigurationManager` at `0x37d51bd4` and `ScreenType` at `0x37d51e70`), the
managers' `init`, and `HMIMaster`'s ctor.
All addresses are in `libCarPlayAL.so.1.0.0` unless stated.

| # | key (exact string) | registry id / size / default | read site (fn @ vaddr; call site) | blocks / controls | how to set |
|---|---|---|---|---|---|
| 1 | `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000` | `0x010088b4` / 1 / `00` | `readCarPlayAvailabilityKeyFromPersistency` `0x37d8630c` (call `0x37d86454`) | **CarPlay availability**; false ⇒ `emitStopApplication` (B6 stop) | telecoding byte7/bit5; RCT row + `pclKeyWriteData` 1 byte `01` in the CarPlay app id; restart the app |
| 2 | `ERG_OVIP_LOADING_SETUP_VARIANTS` | no row / absent | `libSystemConfiguration.so:scGetFeatureCapValue` `0x37956828` (read `0x3795693c`; test `0x379569ec`) | **`"DIPO"` feature cap** (layer 1; if ≠1 key #1 is never read) | 10-byte PCL value with `byte[2] |= 0x10` in the same app id (produced by loading setup on a real unit) |
| 3 | `ERG_OVIP_SVR_APPLE_DIPO` | `0x0100bf80` / 1 / `00` | not read by the CarPlay path (calibration input) | (inference) possible production source of #2 | calibration/telecoding; unproven link to #2 |
| 4 | `ERG_OVIP_CARPLAY_VIDEO_LUM` | no row / absent | `readCarPlayVideoLUMFromPersitency` `0x37d898ec` (get `0x37d89928`, read `0x37d89958`; write `0x37d8a2d0`) | video luminance parameter (not a boolean gate) | optional 1-byte write in the app id |
| 5 | `ERG_OIP_MMS_IPOD_PPUID` | no row / absent | `readProductPlanIDFromPersistency` `0x37d8ad70` (read `0x37d8aec8`; write `0x37d8aa14`) | product-plan id used by display config; on read failure/empty it writes the shipped literal `"401cfd46"` (0x37d8a8a8) | app self-seeds; no action |
| 6 | `ERG_OVIP_DIAG_ML_MANUFACTURER` | `0x8100ac87` / 32 / `"psa"` | `readManufacturerFromPersistency` `0x37d84b48` (config ctor `0x37d5da90`, call `0x37d5dcf0`) | manufacturer string for DIPO config | coding/calibration ASCII value |
| 7 | `ERG_OVIP_E3W_BTEL_DAT_DG_CARLINE_002` | `0x010088b2` / 1 / `00` | `readCarlineKeyFromPesistency` `0x37d86fe4` (ctor call `0x37d5dd0c`) | carline number → `m_CarLine` (`byte+1`) | telecoding; RCT + 1-byte value |
| 8 | `ERG_OVIP_DME_BTEL_DAT_DG_BRAND_CFG_000` | `0x010088a0` / 1 / `00` | `readBrandKeyFromPesistency` `0x37d876d0` (ctor call `0x37d5ddf8`) | brand config | telecoding; RCT + 1-byte value |
| 9 | `ERG_OIP_MMS_IPOD_IAP_SID_MODELIDENTIFIER` | no row / absent | `readModelIdentifierFromPCL` `0x37d88b08` (ctor call `0x37d5dd00`) | model identifier string | string value |
| 10 | `ERG_OIP_HWI_BT_MACADDR` | no row / absent (6 bytes) | `getBTHostAdress` `0x37d83884` (get `0x37d83aa4`, read `0x37d83cac`), called by `reverseBTKey` `0x37d5a8d4` (call `0x37d5a99c`) | BT host address for CarPlay BT/wireless | 6-byte MAC value |
| 11 | `ERG_OVIP_THD` | `0x0100ba82` / 2 / `03 20` | `CCarPlayScreenType` ctor `0x37d95364` (calls `0x37d95410/0x37d95428/0x37d95440` → `readUInt64KeyFromPCL 0x37d87e9c`) | video timing calibration (not disabled) | calibration (defaults already non-zero) |
| 12 | `ERG_OVIP_TVFP` | `0x0100ba87` / 2 / `00 0A` | same | video timing | calibration |
| 13 | `ERG_OVIP_TVD` | `0x0100ba86` / 2 / `01 E0` | same | video timing | calibration |
| 14 | `ERG_OVIP_BTEL_BT` | `0x01008780` / 1 / `00` (**factory `01`**) | `getBluetoothFeaturePresence` `0x37d8cb08` (read `0x37d8cb64`), `BluetoothManager` ctor `0x37d7c468` | Bluetooth feature presence | factory/telecoding `01` |
| 15 | `ERG_OVIP_APW_BTEL_OPTION_BLUETOOTH_000` | `0x01008781` / 1 / `00` (**factory `01`**) | same (read `0x37d8cfd0`) | Bluetooth option | factory/telecoding `01` |
| 16 | `ERG_OVIP_EOE_BTEL_DIPO_PRIVACY_ACTIVAT_000_1` | `0x0100d991` / 1 / `00` | `isPrivacyModeAvailable` `0x37d8b9cc` (read `0x37d8bb1c`), from `PrivacyManager::sltPrivacyServiceStarted` `0x37dc09e8` | CP privacy-mode availability | telecoding; RCT + `01` |
| 17 | `ERG_OVIP_DG5_BTEL_CLIM_ACTIVATION_000` | `0x01008d80` / 1 / `00` | `isClimateAvailable` `0x37d8c18c` (read `0x37d8c2f4`), called from `ScreenType::setScreenType` (`0x37d9566c/…613c`) and `AppLogic::isClimateAvailable` `0x37d47a1c` | CP climate feature (ANDed with #18) | telecoding `01` |
| 18 | `ERG_OVIP_E85_BTEL_CLIM_STATUSLINE_000` | `0x0100c980` / 1 / `00` | `isClimateAvailable` (read `0x37d8c438`) | CP climate status-line group | telecoding `01` |
| 19 | `ERG_OVIP_ROUTE_PLANNED` | no row / absent | `isInternalRouteActive` `0x37d85c2c` (read `0x37d85d70`), `GuidanceManager::init` `0x37d93438` | internal-route state (not a coded gate) | runtime state written by the app |
| 20 | `ERG_OVIP_CARPLAY_TRUSTED_DEVICE_LIST` | no row / absent | `readDeviceIDCacheFromPersistency` `0x37d8959c` (get `0x37d895d8`, read `0x37d89600`; write `0x37d892dc`), from `TrustedDevicesManager::init` `0x37dc3888` | wireless trusted-device cache | runtime list written by the app |
| 21 | `ERG_DUZ_BTEL_DIAG_ML_ON_OFF_000` | `0x810088aa` / 1 / `00` (**factory `01`**) | **libHMIMasterLib** `COffboardStateAvailability` ctor `0x377b666c` (load `0x377b6814`) | HMI off-board OR-gate (MirrorLink) | factory/telecoding `01` |
| 22 | `ERG_OVIP_EEN_BTEL_AAP_ON_OFF_000` | `0x0100d480` / 1 / `00` | same ctor (load `0x377b6924`) | HMI off-board OR-gate (Android Auto) | telecoding `01` |
| 23 | `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000` | (same as #1) | same ctor (load `0x377b6700`) | HMI off-board OR-gate (DiPO) | same value as #1; keep the master's view fail-open or `01` |

Adjacent readers with **no-claim on effect** (string present, function not
pinned in this pass): `usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess` and
`usr/bin/ovip/Conn/InternetApplication`
(`CWifiPersistenceClient::readCarPlayState(). Failed readData for
ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000 returned …`). Neither is on the
`CarPlayApplication` start path; they are consumers of the same value (state /
connectivity), not additional start gates.

### 5.1 The HMI master OR-gate (libHMIMasterLib, sha `0af842e0…`)

```
HMIMaster::HMIMaster()                                        0x37766158
 └ COffboardStateAvailability::COffboardStateAvailability()  0x377b666c
    *this = 1                                                  0x377b66b4
    byte slots sp+0xd/e/f = 1                                  0x377b66f0..0x377b66f8
    CKey(DIPO).load(&sp+0xd)    <0x377b6700>    -> slot stays 1 on failure
    CKey(ML).load(&sp+0xe)      <0x377b6814>
    CKey(AAP).load(&sp+0xf)     <0x377b6924>
    tail: if DIPO!=0 -> 1; else if ML!=0 -> 1; else if AAP!=0 -> 1;
          else *this = 0                                       0x377b6a2c..0x377b6a4c
 └ offBoardAvailability() (logs true/false)                    0x377b5e64
    SharedMemoryManager::offBoardStateChanged(bool)            <0x3776711c>
```

Key strings @ vaddr `0x377d9e28` (DIPO), `0x377d9e4c` (ML), `0x377d9e6c` (AAP).
With all three rows present and `00`, off-board availability becomes **0**; with
any read failure it stays **1** (fail-open, inference from the prefilled slots —
labelled; the runtime line `COffboardStateAvailability::offBoardAvailability()`
prints the answer). This is why seeding DIPO `00` into the master without also
seeding ML/AAP can hide the off-board entry.

---

## 6. Production write path (telecoding / calibration) + addresses

### 6.1 Coding documents (data, not bytes)

* `etc/SysCfg/SysCfgMapCodingFile.xml` 1136–1151 — Function
  `DZR_BTEL_DIPO_ON_OFF_000` maps to
  `Address ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000`, `Offset 00h`, `Size 01h`,
  `Type ldbid=0h User=SYS Seat=0h`.
* `etc/SysCfg/CodingCstCodingFile.xml` 949–961 — `StorageInfo Start 07h End 07h
  Size 01h Mask 20h` → **telecoding byte 7, bit 5**; `DefVal 00`.
* `ERG_OVIP_SVR_APPLE_DIPO` maps to `Calibration_Fct_SVR` byte 0 mask `80h`
  (`SysCfgMapCodingFile.xml` 6240–6252, `CodingCstCodingFile.xml` 5189–5200).

### 6.2 Writers

| binary (sha) | PCL app id (literal) | write call | evidence |
|---|---|---|---|
| `diagMgrProcess` `da442913…` | `ovip-core-ssw-diagnosis` (`0x20b24`) | `pclKeyWriteData` at **`0x1a14c`**, only site; function starts `0x19d74`; `pclKeyReadData` `0x17590`/`0x1a4f8` | `pclInitLibrary` call `0x17530`; function `0x16f94` logs `ssw_ThreadDiagCmdManager`, `ssw_SendCodingDataToVuC` (0x20468), `ssw_ReadCodingDataForVuC` (0x2044c) |
| `DiagSvcTsw` `ca228e4a…` | `ovip-core-ssw-diagnosis-tsw` (`0x2a668`) | `pclKeyWriteData` ×8 (e.g. `0x27fe8`); reads `ERG_OVIP_LOADING_SETUP_VARIANTS` at **`0x27c1c`** (fn `0x27bd8`, 0x307dc) | `pclInitLibrary` `0xec80` |
| `libswlprodext.so` `545d7574…` | — | reads the caps blob (logs “could not be read from persistency”) | — |

**How the value is written (inference, labelled):** the diag framework reads
the coding frame (telecoding byte 7) and writes the extracted 1-byte function
value through `pclKeyWriteData(ldbid=0, key, user=0, seat=0, buf, 1)`; the
mapped PCL value for "enabled" is `0x01` (registry default encoding is a
1-byte hex payload; W7 §3 confirms `rc=1` for a 1-byte write). The *ASCII*
string `"00"` is **not** the stored form. The cap blob writer is the loading
setup; its exact call site is **no-claim** (the literal exists in
`diagMgrProcess` at `0x20cec` and the blob is read by `DiagSvcTsw`
`0x27c1c`, but this pass did not resolve the producer call).

---

## 7. Observations vs inferences vs no-claim

**Observations (static, this session):**
* `CCarPlayDiagnosis` ctor order and the exact PCL init app id
  `ovip-sys-conn-carplay` (§2).
* `readSingleByteKeyFromPCL` semantics (`pclKeyGetSize` → `pclKeyReadData` →
  `buf[0]`), the DIPO key literal and default `00` (§2).
* `readCarPlayAvailability` cap query `vtable[0x30]("DIPO",0)` and the
  cap→key ordering; `isCarPlayAvailable` returns `this[8]`; `onStartApplication`
  emit stop/start (§2).
* `scGetFeatureCapValue` reads `ERG_OVIP_LOADING_SETUP_VARIANTS` (10 bytes) and
  returns `(buf[2]>>4)&1` for `DIPO`; the 6-entry table and ids (§3).
* PCL RCT file path/row schema/scopes/read-default/write semantics (§4).
* The HMI master OR-gate and the three keys (§5.1).
* Every key/address/default in the §5 matrix.
* Registry/factory values: DIPO `00`; MirrorLink `00` in registry but `01` in
  the shipped factory documents; `ERG_OVIP_BTEL_BT` /
  `ERG_OVIP_APW_BTEL_OPTION_BLUETOOTH_000` / `ERG_OVIP_SVR_APPLE_SIRI_EF` `01`
  in the factory documents; `LOADING_SETUP_VARIANTS` absent from both.

**Inferences (labelled):**
* The car stores telecoding keys in a shared PCL scope so that
  `diagMgrProcess` (app id `ovip-core-ssw-diagnosis`) can write what
  `ovip-sys-conn-carplay` reads; the exact `storage`/`responsible` combination
  of the on-car RCT rows is not in the rootfs.
* The loading-setup blob is produced from the calibration/coding inputs at
  production; the `ERG_OVIP_SVR_APPLE_DIPO` calibration bit is a candidate
  input, not established.
* A failed `CKey::load` leaves the HMI slot at its prefilled `1`
  (fail-open) — consistent with the code, not yet observed at runtime.
* The enabled coding value is one byte `0x01`.

**No-claim:**
* `ERG_OVIP_LOADING_SETUP_VARIANTS` producer call site (diag/SSW writer).
* Role/effect of the `UIFwkMasterProcess` and `InternetApplication` readers.
* Any runtime value, any screen/frame, any claim that enabling these gates
  produces a CarPlay session; `vehicle_tested=false`, `installable=false`.
* The `diagMgrProcess` D-Bus method that reaches `0x1a14c` (the function is
  identified; the request path was not traced).
* Whether the cap blob's other bits must be set for other features
  (GN_BASE/COVER_ART/VOICEREC/MIRRORLINK/VIDEO) — we only set DIPO.

**Integrity observation (not from this lane):** the unpacked rootfs also
contains `usr/lib/ovip/Conn/libCarPlayAL.so.1.probe` — a **documented B6 probe
copy**, not a silent corruption: `evidence/carplay-2026-12-01/prepare-probe.py`
deterministically patches the `isCarPlayAvailable` debug/return load at
**vaddr `0x37d832c4`** (`ldr r0,[sp,#4]; ldrb r1,[r0,#0x14]` → `mov r0,#1;
mov r0,r0`) so the routine takes the “available” branch; sha256
`ae25d4adfd3dcd4f9286df166872ea425ab9cbb04862bcdf575aca27492afa35`, mtime
2026-12-01 22:01. It is bind-mounted over the shipped path inside a guest RAM
overlay by `tools/carplay_b6_witness.py` / `f3-carplay-entry.sh`; the shipped
`libCarPlayAL.so.1.0.0` is byte-identical (`d413022b…`) and the loader symlinks
(`libCarPlayAL.so{,.1,.1.0}`) point at the shipped file. **No claim in this
note uses the probe.** Flag for the lead: the probe copy lives inside the
shared unpacked firmware tree rather than a gitignored mirror — worth
confirming that is the intended location.

*Cross-check of that probe against this RE:* it patches the same function this
note identifies (`isCarPlayAvailable` `0x37d831bc`), which is independent
confirmation that the DIPO gate is the first stop; it does **not** show that the
gate can be opened by data.

**Cross-check of the B6 probe's effect (important, static):**
`prepare-probe.py` patches vaddr `0x37d832c4`, but in the shipped
`isCarPlayAvailable` (spans `0x37d831bc`–`0x37d833b4`) that address is the
**second debug-string block**:
`ldr r0,[sp,#4]; ldrb r1,[r0,#0x14]; cmp r1,#0; bne 0x37d83350`, used only to
choose a log suffix. The routine's return is `ldrb r0,[r8,#8]` at
**`0x37d832e4`**, where `r8 = this` (set at `0x37d831d0`), i.e. `this[8]`; the
patch does not touch it. So the probe copy cannot make `isCarPlayAvailable()`
return true — at most it suppresses the "not available" string. This is an
observation from the shipped disassembly plus the documented patch bytes (no
runtime was run here); it means the B6 "what comes after the gate" question is
still **untested**, and §8's data-only open is the correct experiment.
*Flag for the lead:* the claim in `evidence/carplay-2026-12-01/NOTES.md` §2
that the probe makes `isCarPlayAvailable()` return true is not supported by the
patch site; that evidence window should be re-labelled as a log-selection probe.

---

## 8. Emulator enablement (data-only; no shipped bytes; `snapshot=on`)

This is a **fixture**, not a car value. It is the minimal way to make the
shipped code's own gate answer "available" so B6's next stop point becomes
observable.

1. **PAS up.** `NAC_RT_APP_SERVICES=1`, `NAC_RT_PERSIST=1` (defaults in
   `app|combined`); confirm `pidof pers_admin_svc` and
   `NameHasOwner org.genivi.persistence.admin` before starting the app.
   Without it `pclInitLibrary` returns `-36` (W7 observed exactly this).
2. **RCT for `ovip-sys-conn-carplay`.** Build a real RCT (data only) with the
   rows the reader declares:
   ```sh
   python3 tools/make_rct_fixture.py --out rct-carplay.itz \
     --app ovip-sys-conn-carplay \
     --data ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000=01 \
     --data ERG_OVIP_LOADING_SETUP_VARIANTS=00001000000000000000
   ```
   (`--data KEY=HEX` declares the row with room for exactly that payload; the
   10-byte hex above is `00 00 10 00 00 00 00 00 00 00`, i.e. only the DIPO
   bit.) Place it at `/Data/mnt-wt/ovip-sys-conn-carplay/resource-table-cfg.itz`
   (and the fallbacks) as `hmi-start.sh` does. Row storage is local first;
   shared scopes are untested and the repo already recorded a
   master-ownership regression when a shared row was used for the master's
   Last-App-Id key (`tools/make_rct_fixture.py` header note).
3. **Seed the two values through the real API** (same app id,
   `libNacPclSeed.so` / `pclKeyWriteData`):
   * `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000` = `01` (1 byte; **not** ASCII `"00"`);
   * `ERG_OVIP_LOADING_SETUP_VARIANTS` = 10 bytes with byte 2 = `0x10`
     (`00 00 10 00 00 00 00 00 00 00` — one valid fixture pattern; only the
     DIPO bit is set).
   Verify with the seeder's `NAC_PCL_SEED_READ` (1 byte `01`, 10 bytes).
4. **Keep the HMI master fail-open or seed it consistently.** The current
   master RCT is `rct-localdb.itz` and declares none of the three OR-gate keys
   (`hmi-start.sh`), so `COffboardStateAvailability` stays `1`. If the master
   RCT is extended, set DIPO `01` (or MirrorLink `01`, matching the factory
   default) or leave the rows out — do **not** add all three as `00`.
5. **Restart the consumer.** The gate is evaluated once per process in the
   `CCarPlayDiagnosis` ctor, so restart `CarPlayApplication`
   (`ovip-sys-conn-carplayapplication.service`) after seeding. The app's own
   DLT lines are the proof of the two layers:
   `CPAL_Diag :: readCarPlayAvailabilityKeyFromSSWConfig::appFwk_scGetFeatureCapValue = 1`,
   `CPAL_Diag :: Carplay Feature coded available, checking persistency key`,
   `CPAL_Diag :: DIAG_DIPO_ON_OFF = 1`, `CPAL_Diag :: isCarPlayAvailable`,
   then `CPAL_Main :: onStartApplication`.
6. **Revert** = reboot the QEMU guest (`snapshot=on` discards the overlay); the
   shipped image and the registry remain unchanged.

**Not claimed:** that this produces a CarPlay frame/session. The next stop
points after the gate are AppFwk registration / `setClientProperties` (B6) and
the Apple MFi/NCM path.

---

## 9. Single next observation that moves the parent blocker

**One gated boot with PAS up + the two-row CarPlay RCT + the two seeded
values, harvesting the app's DLT (not its 0-byte stdio).** Read, in order:
`appFwk_scGetFeatureCapValue = 1` → `DIAG_DIPO_ON_OFF = 1` →
`isCarPlayAvailable` → `onStartApplication`. If the first line is `= 1` but the
second is `= 0`, the seeding app id/scope is wrong (write went to a different
PCL namespace). If the first line is `= 0`, the 10-byte blob was not returned
exactly (size/row). If both are 1 and the app still stops, the break is
downstream of DIPO (AppFwk registration), which is W7's next branch. This is
the cheapest discrimination and needs no new RE.

*(Do not use the leftover `libCarPlayAL.so.1.probe` in the shared firmware tree
for this run; use the shipped `libCarPlayAL.so.1.0.0` sha `d413022b…`.)*

---

## 10. Reproduction commands (offline, read-only)

```sh
R=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
objdump -d "$R/usr/lib/ovip/Conn/libCarPlayAL.so.1.0.0" > /tmp/cpal.dis
strings -a -t x "$R/usr/lib/ovip/Conn/libCarPlayAL.so.1.0.0" | \
  grep ERG_OVIP                      # file offsets; +0x37d3d978-0x3d978 = vaddr
objdump -d "$R/usr/lib/libSystemConfiguration.so" | sed -n '/scGetFeatureCapValue/,/^$/p'
objdump -d "$R/usr/lib/ovip/UIFramework/HMIMasterLib/libHMIMasterLib.so.1.0.0" | \
  sed -n '/COffboardStateAvailabilityC2Ev/,/^$/p'
objdump -d "$R/usr/bin/diagMgrProcess" | grep -n 'pclKeyWriteData@plt'
objdump -d "$R/usr/bin/DiagSvcTsw" | grep -n 'pclKeyWriteData@plt\|LOADING_SETUP'
sha256sum "$R/usr/lib/ovip/Conn/libCarPlayAL.so.1.0.0"
```

**Honesty:** all of the above is static. Nothing here ran the shipped code,
wrote firmware/NAND/eMMC/SWL bytes, or demonstrates a CarPlay screen.
`vehicle_tested=false`, `installable=false`.
