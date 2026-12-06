# SIX-TILE-SHOW-PATHS — verified on-demand show path for media / nav / settings / phone / apps / drive

Status: **static recon only, 2026-11-24.** No QEMU was started; `firmware/` and
`emulator-rt/images/` were only read. This note does **not** modify
`emulator-rt/guest/nac-tile-apps.sh` or `tools/nac_tile_router.py`; the runtime
track owns those. It records what the shipped firmware actually exposes and a
proposed corrected `show_one()`.

Roots used below:

```sh
ROOT=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
IMG=firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img
PY=decomp/appshow/pystrings.py
ELF=decomp/appshow/elf.py
```

`ROOT` is the read-only UBIFS extraction used for path/string evidence. Its
files all carry host mode `0644` because the extraction tool did not restore
mode bits; that is an extraction artifact, not the guest mode (see §1).
`$IMG` is the ext4 SD image that `tools/qemu_rt3.py:82` boots as `ROOTFS_SD`.

---

## 1. Executability — VERIFIED in the boot image, not in the UBIFS extraction

All six binaries are present in `$ROOT` with the exact sizes shipped in the
guest image. The guest ext4 image was read without mounting (read-only Python
ext4 inode walker, appendix A) and every one is mode `0100555` (`r-xr-xr-x`):

| Tile | Shipped binary | `$ROOT` size | `$IMG` inode mode | SHA-256 (`$ROOT`, identical bytes in `$IMG`) |
|---|---|---|---|---|
| media | `/usr/bin/ovip/Media/MediaApp` | 255052 | `0100555` | `3d08586365342a369bf098aaaa15ad74374bae77e43280906c539accb70e98a5` |
| nav | `/usr/bin/ovip/Nav/NavigationApp` | 399220 | `0100555` | `11cff5ef305bd98e4a5998474070e2dfeb148740d65ce13824f86c68293218a8` |
| settings | `/usr/bin/ovip/Settings/SettingsApp` | 196300 | `0100555` | `298cc95056920e4ad5cb0f6f572c0143056e1f6e334f0cf0c54facd7810b0e0a` |
| phone | `/usr/bin/ovip/Conn/PhoneApplication` | 224032 | `0100555` | `9b1017c67fef4195a5c74ac678dc5038441738a101a53b5310e7548440919074` |
| apps | `/usr/bin/ovip/Conn/InternetApplication` | 1099032 | `0100555` | `16dafe78e8aa01765f8d20a159870172f4aa3a9dd9c3f3eea0ef3d993ea449a1` |
| drive | `/usr/bin/ovip/Vehicle/DriveApplication/DriveApplication` | 2249512 | `0100555` | `afe6c07b48a4018582907f98e550abb71b4196e3461465285e2a2687e077eda0` |

The six extracted image files are byte-identical to the `$ROOT` copies
(verified before truncating to `i_size`; the image stores some logical blocks as
sparse holes, e.g. MediaApp has a hole at logical block 3). Therefore
`[ -x "$bin" ]` in `nac-tile-apps.sh` passes in the guest; the UBIFS host copy
alone cannot prove it.

Evidence commands:

```sh
cd firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
shasum -a 256 usr/bin/ovip/Media/MediaApp usr/bin/ovip/Nav/NavigationApp \
  usr/bin/ovip/Settings/SettingsApp usr/bin/ovip/Conn/PhoneApplication \
  usr/bin/ovip/Conn/InternetApplication \
  usr/bin/ovip/Vehicle/DriveApplication/DriveApplication
# Linux host equivalent for the mode:
debugfs -R 'stat /usr/bin/ovip/Media/MediaApp' \
  firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img
```

---

## 2. Verified vs unverified — at a glance

| Fact | Status | Evidence |
|---|---|---|
| Six shipped binary paths exist and are executable in `$IMG` | **VERIFIED** | §1, inode mode `0100555`, hashes identical |
| Media bus `com.ovip.interHMI.Communication.MediaHMI` | **VERIFIED** | `libMediaHMIServiceAdaptor.so` 0x74e4/0x7954; `.service:14`; runtime owner in `evidence/r24` |
| Media path `/com/ovip/interHMI/Communication/MediaHMI` | **VERIFIED** | adaptor 0x7460 |
| Media show `sltOpenMediaScreen()` | **VERIFIED** | adaptor XML, `sltOpenMediaScreen` at 0x1928/0x8473; r24 log `NAC_TILE_APP_DOMAIN … sltOpenMediaScreen` |
| Settings bus `com.ovip.interHMI.Communication.SettingsHMI` | **VERIFIED (static)** | adaptor 0x5950; `.service:14` |
| Settings path `/com/ovip/interHMI/Communication/SettingsHMI` | **VERIFIED (static)** | adaptor 0x58d0 |
| Settings show `sltRequestShowSettingsPrimaryPanel()` | **VERIFIED (static)** | adaptor XML at 0x5c93 |
| Drive bus `com.ovip.hmi.DriveService` | **VERIFIED (static)** | adaptor 0x4da0; `DriveHMI.service:19` |
| Drive path **`/ODriveHMIService`** | **VERIFIED (static)** | adaptor 0x4d18; current script's path is wrong |
| Drive show `sltShowDriveScreen(int32 purpose)` | **VERIFIED (static)** | adaptor XML at 0x4f44; iface `com.ovip.hmi.DriveHMIService` |
| Phone bus **`com.ovip.hmi.PhoneService`** | **VERIFIED (static)** | stub 0x51bc; `org.conn.phone.app.service:11` |
| Phone path **`/OPhoneHMIService`** | **VERIFIED (static)** | stub 0x51d8 |
| Phone show `sltShowPhoneScreen(int32 purpose)` | **VERIFIED (static)** | stub XML; `libPhoneHMIServiceStubLib` iface `com.ovip.hmi.PhoneHMIService` |
| Apps actual bus `com.ovip.hmi.internet.InternetDataService` | **VERIFIED (static)** | `libInternetHMILib` 0xc5b48; path 0xc5b74; iface 0xd132c |
| Apps bus `com.ovip.hmi.InternetService` is owned by the app | **UNVERIFIED / likely stale** | literal occurs **only** in `org.conn.internet.app.service:12`; absent from every `usr/bin`/`usr/lib` file |
| Apps domain show method exists | **DISPROVEN** | only `IInternetDBusServer` XML exists: `sltRequestUpdateInformations` + wifi signals, no show |
| Nav bus `com.ovip.NavigationApplicationService.INavigation` | **VERIFIED (static)** | logic lib 0xacea58; `.service:12` |
| Nav bus `org.ovip.NavigationApplicationService.INavigation` | **DISPROVEN** | literal absent from the whole `usr/bin`+`usr/lib` tree |
| Nav domain show method exists | **DISPROVEN** | `INavigation` XML has only `launchGuidance` / `requestLaunchGuidance`; `ISetting`, `ISafetyLocationManagement`, `IContactBasedNavigation`, `IGuidanceSync` have none either |
| `org.conn.phone.app` / `org.conn.internet.app` are D-Bus names | **DISPROVEN** | literals absent everywhere; both are only **filenames** of `.service` files whose `Name=` is different |
| `org.ovip.uifwk.clientbroker.sgnShowMainScreen` directly shows an app | **UNVERIFIED / no receiver found** | only `libHmiCommon` (master side) defines `ClientBrokerProxy::sgnShowMainScreen`; no app library contains `clientbroker`; `HMIMasterClientLib` has no relocation to it |
| App-side show is LUC interface `com.ovip.afw.HmiAfwk.LUCInterface.sgnShowMainScreen(QString,uint)` | **VERIFIED (static)** | `libHMIApplicationBaseClassLib` 0x26638 (iface), 0x26591 (`2sgnShowMainScreen(...)`), 0x265bd (`1sltLUCRequested(...)`), `QObject::connect` at 0x377f87d0 |
| Master `org.ovip.uifwk` `/ScreenManagerServer` `requestShow(i[,u])` triggers the LUC/broker show | **VERIFIED (notes + XML)** | `libHmiScreenManager` XML offset 0x9c0dc/0x9df64; RE-REGDONE §3; RE-HMIAFKW §2 |
| Per-app screen→`SharedMemoryId` mapping is statically known | **UNVERIFIED** | shared-memory key `shm.screens.uifwk.ovip` (0x9d320) and 728-byte slot stride are verified; full layout is not |
| Drive needs `QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave2` (unit value) | **VERIFIED** | `ovip-sys-veh-drive-app.service:20`; the directory itself is absent in `$ROOT` |
| Phone needs `hfc.service`; nav needs `genkit.service` | **VERIFIED** | `ovip-sys-conn-phone-app.service:26`, `navapp.service:24`, `genkit.service:24`; neither is started by `hmi-start.sh` |
| `int32:0` is the generic primary purpose for phone/drive | **VERIFIED for the call shape, UNVERIFIED for enum value** | both interfaces accept `i`; `DrivePurposeEnum` string `In default of HMITransitionHandler::sltShowDriveScreen`; enum numeric order not dumped |

---

## 3. Verified per-tile inventory

### 3.1 media

| Item | Value |
|---|---|
| Binary / unit | `/usr/bin/ovip/Media/MediaApp` / `ovip-sys-media-app.service:29` |
| Stock args | `-platform wayland` (unit). Emulator: `-platform minimalegl` |
| Unit env | `ovip-sys-media-app.service:26`: `QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1 QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework HOME=/home/root XDG_RUNTIME_DIR=/tmp` |
| Bus name | `com.ovip.interHMI.Communication.MediaHMI` |
| Object path | `/com/ovip/interHMI/Communication/MediaHMI` |
| Interface | `com.ovip.interHMI.Communication.MediaHMI` |
| Show | `sltOpenMediaScreen()` (NoReply). Alternative `sltRequestShowZoneMedia(i zoneId, i screenId)` |
| App id / manifest | `MediaApp`, `ovip-sys-media-app.service` (`MediaManifest.xml:14,21`) |
| Screen name | `MEDIA_0001SkinLogic.qml` (strings; r21 log `ZoneManagementUser::requestShow( MEDIA_0001SkinLogic.qml )`) |

Evidence:

```sh
$PY 4 "$ROOT/usr/lib/ovip/AppFwk/Domains/libMediaHMIServiceAdaptor.so" | grep -E \
  'com\.ovip\.interHMI\.Communication\.MediaHMI|/com/ovip/interHMI/Communication/MediaHMI|sltOpenMediaScreen'
# offsets: bus 0x74e4/0x7954/0x79a4; path 0x7460; method 0x1928/0x8473
grep -n 'Name=' "$ROOT/usr/share/dbus-1/system-services/com.ovip.interHMI.Communication.MediaHMI.service"
# 14:Name=com.ovip.interHMI.Communication.MediaHMI
```

r24 runtime evidence (`notes/COMBINED-LANE-FIX.md:166-171`):
`NAC_TILE_APP_BROKER bus=com.ovip.interHMI.Communication.MediaHMI appid=MediaApp`
followed by `NAC_TILE_APP_DOMAIN … sltOpenMediaScreen` and
`NAC_RT_STREAM_CONNECTED=10.0.2.2:5556`.

### 3.2 nav

| Item | Value |
|---|---|
| Binary / unit | `/usr/bin/ovip/Nav/NavigationApp` / `navapp.service:34` |
| Stock args / cwd | `-platform wayland`; `WorkingDirectory=/usr/bin/ovip/Nav:33`; `LC_ALL=C` (`navapp.service:32`) |
| Unit env | `QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1 QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework HOME=/home/root XDG_RUNTIME_DIR=/tmp LC_ALL=C` |
| Bus names | `com.ovip.NavigationApplicationService.INavigation` (and `.ISetting`, `.ISettingInternal`, `.ISafetyLocationManagement`, `.IContactBasedNavigation`; all map to `navapp.service` in `usr/share/dbus-1/system-services/com.ovip.NavigationApplicationService.*.service`) |
| Object path | `/com/ovip/NavigationApplicationService/INavigation` |
| Interface | `com.ovip.NavigationApplicationService.INavigation` |
| Show | **none.** `INavigation` = `launchGuidance(d,d)`, `requestLaunchGuidance(s,u,(dd),a(dd),b)`. No show/screen method in any nav interface |
| App id / manifest | `NavigationApp`, `navapp.service` (`NavigationAppManifest.xml:16,23`) |
| Screen name | `NAVIGATION_0001SkinLogic.qml` (main; other `NAVIGATION_*SkinLogic.qml` panels) |
| External unit requirement | `Requires=genkit.service` (`navapp.service:24`), `genkit.service` requires `navkit.service` |

The app's own route to a screen is `HMIApplicationMain::sltRequestShowMainScreen(CommandToken)`
(`libNavigationAppLogicLib` 0x38914520) connected to `LUCHandler::sgnRequestShowMainScreen(uint)`.
That signal is emitted only by the LUCHandler show path (§4), not by any D-Bus method.

### 3.3 settings

| Item | Value |
|---|---|
| Binary / unit | `/usr/bin/ovip/Settings/SettingsApp` / `ovip-sys-hmi-settings.service:23` |
| Stock args | `-platform wayland` |
| Unit env | `ovip-sys-hmi-settings.service:21`: `QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1 HOME=/home/root QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Domains/HLS:/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework XDG_RUNTIME_DIR=/tmp` |
| Bus name | `com.ovip.interHMI.Communication.SettingsHMI` |
| Object path | `/com/ovip/interHMI/Communication/SettingsHMI` |
| Interface | `com.ovip.interHMI.Communication.SettingsHMI` |
| Show | `sltRequestShowSettingsPrimaryPanel()` (NoReply); secondary `sltRequestShowSettingsSecondaryPanel()` |
| App id / manifest | `SettingsApp`, `ovip-sys-hmi-settings.service` (`SettingsManifest.xml:4,13`) |
| Screen name | settings uses `SETTINGS_*SkinLogic.qml`; primary panel name not verified |

The current launcher omits `Domains/HLS` from `QT_PLUGIN_PATH`. That directory
exists and contains the SWL/PPS HMI service adaptors, so match the unit.

### 3.4 phone

| Item | Value |
|---|---|
| Binary / unit | `/usr/bin/ovip/Conn/PhoneApplication` / `ovip-sys-conn-phone-app.service:50` |
| Stock args | `-platform wayland` |
| Unit env | `ovip-sys-conn-phone-app.service:48`: `HOME=/home/root QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework XDG_RUNTIME_DIR=/tmp QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1` |
| Bus name | **`com.ovip.hmi.PhoneService`** |
| Object path | **`/OPhoneHMIService`** (HMI adaptor). Data-service sibling is `/OPhoneDataService`, iface `com.ovip.hmi.IPhoneDataService`, same bus, with `requestShow(string screenId)` / `requestHide(string)` |
| Interface | `com.ovip.hmi.PhoneHMIService` |
| Show | `sltShowPhoneScreen(int32 purpose)` (NoReply); overload `sltShowPhoneScreen(i purpose, s numberToDial)` |
| App id / manifest | `PhoneApplication`, `ovip-sys-conn-phone-app.service` (`PhoneAppManifest.xml:31,38`) |
| Screen name | `PHONE_0004SkinLogic.qml` / `PHONE_0004SkinLogic_DS.qml` (primary candidates) |

Evidence:

```sh
$PY 5 "$ROOT/usr/lib/ovip/Conn/libPhoneHMIServiceStubLib.so.1.0.0" | grep -E \
  'com\.ovip\.hmi\.PhoneService|/OPhoneHMIService|com\.ovip\.hmi\.PhoneHMIService|sltShowPhoneScreen'
# bus 0x51bc, path 0x51d8, iface 0x54f7/0x553b, method 0x1071/0x502f
$PY 5 "$ROOT/usr/lib/ovip/Conn/libPhoneDataServiceStubLib.so.1.0.0" | grep -E \
  'com\.ovip\.hmi\.IPhoneDataService|/OPhoneDataService|requestShow'
# iface 0xe778, path 0xd734, bus 0xd748
```

### 3.5 apps (Internet tile; QML label `hmi_1365_Button_InternetPrimaryPanel`)

| Item | Value |
|---|---|
| Binary / unit | `/usr/bin/ovip/Conn/InternetApplication` / `ovip-sys-conn-internet-app.service:35` |
| Stock args | `-platform wayland` |
| Unit env | `ovip-sys-conn-internet-app.service:33`: `HOME=/home/root QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework XDG_RUNTIME_DIR=/tmp QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1/` |
| Actual bus name | **`com.ovip.hmi.internet.InternetDataService`** |
| Object path | `/com/ovip/hmi/internet/InternetDataService` |
| Interface | `com.ovip.hmi.internet.InternetDataService.IInternetDBusServer` |
| Show | **none.** The only methods are `sltRequestUpdateInformations()`; the rest are signals |
| Claimed-but-unverified name | `com.ovip.hmi.InternetService` (only `org.conn.internet.app.service:12`; no binary literal) |
| App id / manifest | `InternetApplication`, `ovip-sys-conn-internet-app.service` (`InternetAppManifest.xml:31,38`) |
| Screen names | `INTERNET_0005SkinLogic.qml`, `INTERNET_0006SkinLogic.qml`, `INTERNET_0021…`, `INTERNET_0040…`; which is `sltShowMainScreen`'s primary is UNVERIFIED |

`HMIAdaptor::sltShowMainScreen()` and `sltRequestShowMainScreen()` exist in
`libInternetHMILib` but they are Qt slots on local adaptor objects, not D-Bus
exports: the library has no `<interface>` XML for them and no `registerObject`.

```sh
$PY 5 "$ROOT/usr/lib/ovip/Conn/libInternetHMILib.so.1.0.0" | grep -E \
  'InternetDataService|/com/ovip/hmi/internet/InternetDataService|sltShowMainScreen'
# bus 0xc5b48, path 0xc5b74, iface 0xd132c, sltShowMainScreen 0xd55e/0xc6b69
```

### 3.6 drive

| Item | Value |
|---|---|
| Binary / unit | `/usr/bin/ovip/Vehicle/DriveApplication/DriveApplication` / `ovip-sys-veh-drive-app.service:23` |
| Stock args | `-platform wayland` |
| Unit env | `ovip-sys-veh-drive-app.service:20`: **`QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave2`** `QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework:/usr/lib/qt5/plugins HOME=/home/root XDG_RUNTIME_DIR=/tmp` |
| Bus name | `com.ovip.hmi.DriveService` |
| Object path | **`/ODriveHMIService`** (note the leading `O`, no `com/ovip` path) |
| Interface | `com.ovip.hmi.DriveHMIService` |
| Show | `sltShowDriveScreen(int32 purpose)` (NoReply) |
| App id / manifest | `DriveApp`, `ovip-sys-veh-drive-app.service` (`DriveManifest.xml:19,25`) |
| Screen name | `DRIVE_0001SkinLogic.qml` (main); purpose-specific DRIVE_* panels |
| Purpose | `DrivePurposeEnum`: `PURPOSE_INVALID`, `PURPOSE_DISPLAY_OBC_PANEL`, `PURPOSE_DISPLAY_IDVR_PANEL`, `PURPOSE_DISPLAY_HYBRID_PANEL`, `PURPOSE_DISPLAY_ECOCOACHING_PANEL`; `int32:0` hits the default branch (`In default of HMITransitionHandler::sltShowDriveScreen`) |

Evidence:

```sh
$PY 4 "$ROOT/usr/lib/ovip/AppFwk/Domains/libDriveHMIServiceAdaptor.so" | grep -E \
  'com\.ovip\.hmi\.DriveService|/ODriveHMIService|com\.ovip\.hmi\.DriveHMIService|sltShowDriveScreen'
# bus 0x4da0, path 0x4d18, iface 0x4f44/0x4f88, method 0x10ca/0x4fb9
grep -n 'Name=' "$ROOT/usr/share/dbus-1/system-services/com.ovip.interHMI.Communication.DriveHMI.service"
# 19:Name=com.ovip.hmi.DriveService
```

The current launcher uses `/com/ovip/interHMI/Communication/DriveHMI`. That path
is not registered by the shipped adaptor; every drive show call to it fails
(likely with `UnknownObject`/timeout) while the app itself is already running.
This is the single most concrete "drive never shows" bug.

Note: if `prClimateButtonVisibility` is true, the same DS tile calls
`INFO_FMUX_CLIMATE` instead of `INFO_FMUX_CONFIG`. Climate is a different binary
(`/usr/bin/ovip/Vehicle/ClimateApplication/ClimateApplication`), owned bus name
`com.ovip.hmi.ClimateService`, path `/OClimateHMIService`, method
`com.ovip.hmi.ClimateHMIService.sltShowClimateScreen(int32 purpose)` (the
`ClimateHMIService` prefix is the interface/alias, not the bus name —
`notes/re/climate-service-ownership-2026-12-06.md`). The emulator has no vehicle
config, so the settings path is the expected one.

---

## 4. The real show model: domain method vs master LUC, never a direct broker signal

There are two independent show paths in this stack.

### 4.1 Domain method (app raises its own screen) — works for 4 of 6 tiles

The domain adaptor (`MediaHMIServiceAdaptor`, `SettingsHMIServiceAdaptor`,
`DriveHMIServiceAdaptor`, `PhoneHMIServiceStub/Adaptor`) is loaded **inside the
app process**. Its method calls a slot in the app's HMILib which calls
`ZoneManagementUser::requestShow(<SCREEN>_SkinLogic.qml)`; the app then talks to
the master's ScreenManager and its own screen is raised. This is why a domain
call works without knowing the app's `SharedMemoryId`:

- media: `sltOpenMediaScreen()` → `MediaDataServiceDBusServer::sltOpenMedia()` →
  `ZoneManagementUser::requestShow(MEDIA_0001SkinLogic.qml)`
  (r21 log, `evidence/r21/console-end.log:601-604`).
- settings: `sltRequestShowSettingsPrimaryPanel()`.
- drive: `sltShowDriveScreen(0)`.
- phone: `sltShowPhoneScreen(0)` (or the data-service `requestShow(screenName)`).

None of these methods exist on nav or Internet.

### 4.2 Master/LUC (the only stock path for nav and apps)

The app-side base class (`libHMIApplicationBaseClassLib.so.1.0.0`) instantiates
`LUCHandlerPriv`, connects:

- service: `HmiAfwkService`, bus `org.ovip.uifwk` (QSF descriptor
  `com.ovip.afw.HmiAfwk.LUCInterface`, path
  `/com/ovip/afw/HmiAfwk/LUCInterface`; `usr/share/ovip/AppFwk/Hmi/HmiAfwkService.xml:53`)
- signal `sgnShowMainScreen(QString appUnitFile, uint commandToken)`
  → slot `LUCHandlerPriv::sltLUCRequested(QString,uint)`

The `QObject::connect` uses the literal SIGNAL/SLOT strings at
`0x3780657c` / `0x378065ac`; the connect call is at `0x377f87d0`. The slot
filters by the app's `AppUnitFile`, then fires `LUCHandlerPriv::sgnShowMainScreen(uint)`,
which reaches `LUCHandler::sltShowMainScreen(uint)` (`0x377f8168`). That function
unconditionally emits `sgnShowMainScreen()` and `sgnRequestShowMainScreen(token)`
— no application-id check (the `string` app id in the old broker call is ignored
by the app side).

The master emits that LUC signal only after it is asked to show a screen:
`org.ovip.uifwk` `/ScreenManagerServer` `org.ovip.uifwk.screenmanagerserver.requestShow(i shmId[,u token])`
(or from `startLUCApp`/`fallbackLUC` during LUC state changes). `requestShow` is
the same call the stock HMI carousel makes when a tile is clicked.

The screen registry lives in a QSharedMemory segment keyed
`shm.screens.uifwk.ovip` (`libHmiScreenManager` 0x9d320); the server assigns the
`SharedMemoryId` at `ScreenManager::registerScreen` (`ScreenManagerSharedData`,
728-byte slot stride in the ctor disassembly). The id is therefore only known
after the app has registered its screen — which is why launching the app and
calling `requestShow` immediately, before registration, cannot work.

### 4.3 Why the current broker calls are not a show path

`org.ovip.uifwk.clientbroker.sgnShowMainScreen(s,u)` is a **master-side**
interface: the proxy symbol `ClientBrokerProxy::sgnShowMainScreen` is defined in
`libHmiCommon.so.1.0.0`, and the interface XML is also embedded in
`libHMIMasterLib.so.1.0.0` (both are master libraries). No shipped app library
contains the string `org.ovip.uifwk.clientbroker`, and `HMIMasterClientLib` has
no relocation to `ClientBrokerProxy::sgnShowMainScreen`. The app-side show
connection found in the binary is the **LUCInterface** one above, not the
clientbroker one.

Even if an app did subscribe to the clientbroker signal, Qt connects it with the
service name `org.ovip.uifwk` (the only owner is `UIFwkMasterProcess`,
`hmi-start.sh:339`). A `dbus-send --type=signal` emitted by a helper has the
helper's unique name as sender, not `org.ovip.uifwk`, so it does not satisfy the
match rule. The current launcher's `broker()` calls are, at best, unverified
no-ops; treat them as diagnostic only.

### 4.4 Consequence for nav / apps

There is **no shipped D-Bus show method** for nav or Internet. The verified
on-demand path is the stock one:

1. start the app and wait until it owns its bus and has registered its screen;
2. re-trigger the HMI carousel selection for that tile (the host already owns
   the click path), so the HMI/master calls `requestShow` on the now-registered
   screen.

A guest-only alternative is to call the master's `requestShow` with the app's
`SharedMemoryId`; the id is not statically derivable. A future helper can read
`shm.screens.uifwk.ovip` (name at slot+1, 728-byte stride, verified from the
constructor disassembly) and map e.g. `NAVIGATION_0001SkinLogic.qml` /
`INTERNET_0005SkinLogic.qml` to the id; that helper does not exist today.

For the runtime track, the clean router fix is: after `start <tile>` reports the
app bus owner / the app stream connects, send a second click burst at
`whd_center(tile)` to the HMI stream. The HMI's own carousel then performs the
stock `requestShow`; no emulator-drawn UI and no spoofed D-Bus sender are
involved.

---

## 5. Current launcher vs verified (line references in `emulator-rt/guest/nac-tile-apps.sh`)

| Tile | Current script | Verdict |
|---|---|---|
| media (154-159) | `wait_owner $NB.MediaHMI`; broker MediaApp; domain `sltOpenMediaScreen` | bus/path/method correct; broker redundant (no receiver); **domain call works** |
| settings (160-165) | `wait_owner $NB.SettingsHMI`; broker; `sltRequestShowSettingsPrimaryPanel` | correct method; **missing `Domains/HLS` in `QT_PLUGIN_PATH`**; broker redundant |
| drive (166-171) | broker DriveApp; domain `… /com/ovip/interHMI/Communication/DriveHMI com.ovip.hmi.DriveHMIService.sltShowDriveScreen` | **wrong object path**; correct `/ODriveHMIService`; **Wave1 instead of Wave2** |
| phone (172-177) | `org.conn.phone.app` then `com.ovip.hmi.PhoneService`, broker only | **`org.conn.phone.app` is a filename, not a bus name**; correct bus is `com.ovip.hmi.PhoneService`; **no domain call**; broker no-op |
| apps (178-183) | `com.ovip.hmi.InternetService` then `InternetDataService`, broker only | first name is not owned by any binary; second is the real app bus but has **no show method**; broker no-op; 5 s wait each is too short |
| nav (184-190) | `org.ovip.NavigationApplicationService.INavigation` then `com.ovip…`, broker only | first name is **nonexistent**; second is correct; **no show method**; broker no-op; 5 s wait is too short |

Also note: `start_one()` checks `[ -x "$bin" ]`, which is true in the guest
(§1), but the host UBIFS copy alone would falsely fail it.

---

## 6. Proposed corrected `show_one()` blocks

These are **proposals only**; do not apply them to `nac-tile-apps.sh` from this
note. They assume the existing `wait_owner`, `PORTS`, `NB`, `WAIT_SECS` and
`work` definitions. The NoReply methods are sent without `--print-reply`
(no reply body is defined); a failed destination still returns a non-zero exit
from `dbus-send`.

```sh
# ---- verified show helpers ------------------------------------------------
# fire-and-forget D-Bus method call (all four domain methods are NoReply)
call_app() {   # dest object_path interface.method [args...]
    d=$1 p=$2 m=$3; shift 3
    dbus-send --system --type=method_call --dest="$d" "$p" "$m" "$@" 2>/dev/null
}

# retry briefly: the bus name can be owned before the adaptor object is exported
show_domain() { # tile dest object_path interface.method [args...]
    t=$1 d=$2 p=$3 m=$4; shift 4
    i=0
    while [ "$i" -lt 10 ]; do
        call_app "$d" "$p" "$m" "$@" && break
        i=$((i+1)); sleep 1
    done
    echo "NAC_TILE_APP_SHOW tile=$t via=domain dest=$d path=$p method=$m"
}

# master ScreenManager show (needs the app's SharedMemoryId, see §4.4)
show_master() { # tile shm_id
    t=$1 id=$2
    if [ -z "$id" ]; then
        echo "NAC_TILE_APP_RECLICK_REQUIRED tile=$t reason=no_shm_id"
        return 1
    fi
    call_app org.ovip.uifwk /ScreenManagerServer \
        org.ovip.uifwk.screenmanagerserver.requestShow "int32:$id"
    echo "NAC_TILE_APP_SHOW tile=$t via=master requestShow shm=$id"
}
```

### media

```sh
media)
    wait_owner com.ovip.interHMI.Communication.MediaHMI "$WAIT_SECS" || {
        echo "NAC_TILE_APP_TIMEOUT tile=media bus=com.ovip.interHMI.Communication.MediaHMI"
        return 1
    }
    show_domain media com.ovip.interHMI.Communication.MediaHMI \
        /com/ovip/interHMI/Communication/MediaHMI \
        com.ovip.interHMI.Communication.MediaHMI.sltOpenMediaScreen
    ;;
```

### settings

```sh
settings)
    wait_owner com.ovip.interHMI.Communication.SettingsHMI "$WAIT_SECS" || {
        echo "NAC_TILE_APP_TIMEOUT tile=settings bus=com.ovip.interHMI.Communication.SettingsHMI"
        return 1
    }
    show_domain settings com.ovip.interHMI.Communication.SettingsHMI \
        /com/ovip/interHMI/Communication/SettingsHMI \
        com.ovip.interHMI.Communication.SettingsHMI.sltRequestShowSettingsPrimaryPanel
    ;;
```

### drive

```sh
drive)
    wait_owner com.ovip.hmi.DriveService "$WAIT_SECS" || {
        echo "NAC_TILE_APP_TIMEOUT tile=drive bus=com.ovip.hmi.DriveService"
        return 1
    }
    show_domain drive com.ovip.hmi.DriveService /ODriveHMIService \
        com.ovip.hmi.DriveHMIService.sltShowDriveScreen int32:0
    ;;
```

### phone

```sh
phone)
    wait_owner com.ovip.hmi.PhoneService "$WAIT_SECS" || {
        echo "NAC_TILE_APP_TIMEOUT tile=phone bus=com.ovip.hmi.PhoneService"
        return 1
    }
    show_domain phone com.ovip.hmi.PhoneService /OPhoneHMIService \
        com.ovip.hmi.PhoneHMIService.sltShowPhoneScreen int32:0
    ;;
```

Fallback only if the HMIService object is absent but the data service is up
(screen name is a candidate, not verified):

```sh
    # call_app com.ovip.hmi.PhoneService /OPhoneDataService \
    #   com.ovip.hmi.IPhoneDataService.requestShow string:PHONE_0004SkinLogic.qml
```

### apps (Internet)

```sh
apps)
    # com.ovip.hmi.InternetService is NOT owned by the shipped app.
    wait_owner com.ovip.hmi.internet.InternetDataService "$WAIT_SECS" || {
        echo "NAC_TILE_APP_TIMEOUT tile=apps bus=com.ovip.hmi.internet.InternetDataService"
        return 1
    }
    # No domain show method exists.  Use a shm id if a helper/host provides one,
    # otherwise the host must re-click the tile after registration (§4.4).
    show_master apps "${NAC_TILE_APPS_SHM_ID:-}"
    ;;
```

### nav

```sh
nav)
    wait_owner com.ovip.NavigationApplicationService.INavigation "$WAIT_SECS" || {
        echo "NAC_TILE_APP_TIMEOUT tile=nav bus=com.ovip.NavigationApplicationService.INavigation"
        return 1
    }
    # INavigation has no show method.  Same master/re-click rule as apps.
    show_master nav "${NAC_TILE_NAV_SHM_ID:-}"
    ;;
```

If `show_master` cannot be used, the corrected router behaviour is a second
click after the app is up (host-side, `tools/nac_tile_router.py`):

```python
# proposal only -- not applied here
# after launch(tile) and after the app stream reports connected:
self.server.queue_click_burst(*whd_center(tile))   # HMI carousel -> master requestShow
```

This is the stock mechanism: the click is delivered to the real HMI, the HMI
calls the master, and the master's LUC signal reaches the app that is now
registered. It does not spoof `org.ovip.uifwk` and does not draw pixels.

### env deltas for `start_one()`

| Tile | Delta vs current block |
|---|---|
| drive | `QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave2` (unit), keep `QT_PLUGIN_PATH` with `/usr/lib/qt5/plugins` |
| settings | prepend `/usr/lib/ovip/AppFwk/Domains/HLS` to `QT_PLUGIN_PATH` |
| nav | add `LC_ALL=C`; `cd /usr/bin/ovip/Nav` already happens via `${bin%/*}` |
| all | keep the current `NAC_RT_*` clears, bridge, DBus addresses, `NAC_RT_STREAM=10.0.2.2:<port>` |

The unit `QML2_IMPORT_PATH` dirs `Wave1`/`Wave2` do not exist in `$ROOT`; the
effect of the difference is therefore **UNVERIFIED**, but matching the unit is
the low-risk choice.

---

## 7. Known failure modes

| Tile | Failure | Why / evidence |
|---|---|---|
| all | app never owns its bus | `UIFwkMasterProcess` (`org.ovip.uifwk`) must be up; `hmi-start.sh:339` starts it, and `rt-start.sh:401` sources `hmi-start.sh` in `combined`. Check `NameHasOwner string:org.ovip.uifwk` before launch |
| all | app retries/exits after ~3 min | AFW registration reply must be forged by `libNacRegReply` in this lane (`NAC_RT_AEC_DEBUG=1`); r18/RE-REGDONE §4 |
| all | first-frame race | combined lane must have run `font-prewarm` and per-process `XDG_CACHE_HOME`; launcher already sets the cache dir |
| media | static screen only | no audio/media sources in the emulator; r24 rendered the static Media QML |
| settings | bus name collision | `hmi-start.sh:244-245` starts a second `SettingsApp -platform offscreen` unless `NAC_RT_SIDEBAR_SETTINGS_APP=0`; that instance owns `…SettingsHMI` and would starve the visible SettingsApp. The combined tile-router lane must set `NAC_RT_SIDEBAR_SETTINGS_APP=0` (r25 logs `NAC_RT_SIDEBAR_SETTINGS_APP_SKIPPED`) |
| drive | wrong path / wrong QML | current script's path is not registered; unit uses Wave2. Also no vehicle data (`com.ovip.vehicle.dataservice`) is started, so only the static/default DRIVE_0001 page can be expected |
| phone | never owns a bus / no primary panel | unit `Requires=hfc.service` (`:26`) and DBus-activates bluetooth/telephony; `hmi-start.sh` starts neither `hfc` nor those stacks. The app may block before registering `com.ovip.hmi.PhoneService` |
| apps | `com.ovip.hmi.InternetService` wait always times out | the name exists only in `org.conn.internet.app.service`; no binary literal. Wait on `InternetDataService` instead, and expect no show method |
| apps | offline/empty screen | connman/wifi not started by `hmi-start.sh`; the app may show its offline primary panel |
| nav | slow/no registration | `navapp.service` requires `genkit.service` → `navkit.service` (`/usr/bin/NavKitApp`); `hmi-start.sh` does not start them. Map data/services (`com.tomtom.*`, `org.genivi.navigationcore.*`) are absent |
| nav | long start | current 5 s per-bus probe is too short; nav can take minutes without its service stack. Use `WAIT_SECS` |
| any | stale zombie | the wrapper's `pidof` still lists a dead child until `stopall`; `NAC_TILE_APP_TIMEOUT` is the signal (TILE-APPS-PLAN §3) |

---

## 8. Exact evidence index

### Strings / XML in adaptor and app libraries

```sh
ROOT=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
PY=decomp/appshow/pystrings.py

$PY 4 "$ROOT/usr/lib/ovip/AppFwk/Domains/libMediaHMIServiceAdaptor.so"    | grep -E 'MediaHMI|sltOpenMediaScreen'
$PY 4 "$ROOT/usr/lib/ovip/AppFwk/Domains/libSettingsHMIServiceAdaptor.so" | grep -E 'SettingsHMI|sltRequestShowSettingsPrimaryPanel'
$PY 4 "$ROOT/usr/lib/ovip/AppFwk/Domains/libDriveHMIServiceAdaptor.so"    | grep -E 'DriveService|ODriveHMIService|sltShowDriveScreen'
$PY 4 "$ROOT/usr/lib/ovip/Conn/libPhoneHMIServiceStubLib.so.1.0.0"        | grep -E 'PhoneService|OPhoneHMIService|sltShowPhoneScreen'
$PY 4 "$ROOT/usr/lib/ovip/Conn/libPhoneDataServiceStubLib.so.1.0.0"       | grep -E 'OPhoneDataService|IPhoneDataService|requestShow'
$PY 4 "$ROOT/usr/lib/ovip/Conn/libInternetHMILib.so.1.0.0"                | grep -E 'InternetDataService|sltShowMainScreen'
$PY 4 "$ROOT/usr/lib/ovip/Nav/libNavigationAppLogicLib.so.1.0.0"          | grep -E 'NavigationApplicationService.INavigation|sgnRequestShowMainScreen'
$PY 4 "$ROOT/usr/lib/ovip/UIFramework/HMIApplicationBaseClass/libHMIApplicationBaseClassLib.so.1.0.0" | grep -E 'LUCInterface|sgnShowMainScreen|sltLUCRequested'
$PY 4 "$ROOT/usr/lib/ovip/UIFramework/ScreenManager/libHmiScreenManager.so.1.0.0" | grep -E 'shm.screens.uifwk.ovip|ScreenManagerServer|screenmanagerserver'
```

Byte offsets quoted in this note were obtained with `grep -aob` or the
equivalent `bytes.find()` on the same files; e.g.:

```sh
grep -aob 'com.ovip.hmi.DriveService' \
  "$ROOT/usr/lib/ovip/AppFwk/Domains/libDriveHMIServiceAdaptor.so"   # 0x4da0
grep -aob '/ODriveHMIService' \
  "$ROOT/usr/lib/ovip/AppFwk/Domains/libDriveHMIServiceAdaptor.so"   # 0x4d18
grep -aob 'shm.screens.uifwk.ovip' \
  "$ROOT/usr/lib/ovip/UIFramework/ScreenManager/libHmiScreenManager.so.1.0.0" # 0x9d320
```

### Absent names (the current launcher's guesses)

```sh
cd "$ROOT"
for s in org.conn.phone.app org.conn.internet.app \
         org.ovip.NavigationApplicationService.INavigation \
         com.ovip.hmi.InternetService; do
  echo "== $s"
  grep -rl --binary-files=text "$s" usr/bin usr/lib 2>/dev/null || echo "(no binary/library literal)"
done
```

Results: all four have **no** `usr/bin`/`usr/lib` literal. `org.conn.phone.app`
and `org.conn.internet.app` are only service-file **filenames**; their `Name=`
lines are `com.ovip.hmi.PhoneService` and `com.ovip.hmi.InternetService`
respectively. `com.ovip.hmi.InternetService` also has no binary literal even
though the `.service` file declares it; it is an activation name with no
verified owner.

### D-Bus / unit facts

```sh
grep -n 'Name=\|SystemdService=' "$ROOT"/usr/share/dbus-1/system-services/\
{com.ovip.interHMI.Communication.MediaHMI,com.ovip.interHMI.Communication.SettingsHMI,\
com.ovip.interHMI.Communication.DriveHMI,org.conn.phone.app,org.conn.internet.app,\
com.ovip.hmi.internet.InternetDataService,com.ovip.NavigationApplicationService.INavigation}.service

grep -n 'ExecStart\|^Environment' "$ROOT"/etc/systemd/system/\
{ovip-sys-media-app,ovip-sys-hmi-settings,ovip-sys-conn-phone-app,\
ovip-sys-conn-internet-app,ovip-sys-veh-drive-app,navapp}.service
```

Key line numbers:
- `com.ovip.interHMI.Communication.MediaHMI.service:14` → `Name=…MediaHMI`
- `com.ovip.interHMI.Communication.SettingsHMI.service:14` → `Name=…SettingsHMI`
- `com.ovip.interHMI.Communication.DriveHMI.service:19` → `Name=com.ovip.hmi.DriveService`
- `org.conn.phone.app.service:11` → `Name=com.ovip.hmi.PhoneService`
- `org.conn.internet.app.service:12` → `Name=com.ovip.hmi.InternetService`
- `com.ovip.hmi.internet.InternetDataService.service:12` → `Name=com.ovip.hmi.internet.InternetDataService`
- `com.ovip.NavigationApplicationService.INavigation.service:12` → `Name=com.ovip.NavigationApplicationService.INavigation`
- units: media env `:26`, exec `:29`; settings env `:21`, exec `:23`; phone env `:48`, exec `:50`, `Requires=hfc` `:26`; internet env `:33`, exec `:35`; drive env `:20`, exec `:23`; nav env `:32`, `WorkingDirectory:33`, `ExecStart:34`, `Requires=genkit:24`.

### Runtime anchors already in the repo

- `evidence/r24/console-final.log` — Media tile: router → `start media` →
  `NAC_TILE_APP_BROKER …MediaHMI appid=MediaApp` →
  `NAC_TILE_APP_DOMAIN …sltOpenMediaScreen` → `NAC_RT_STREAM_CONNECTED=10.0.2.2:5556`.
  (This is the only tile with end-to-end runtime proof.)
- `evidence/r21/console-end.log:601-604` — MediaApp's own
  `ZoneManagementUser::requestShow(MEDIA_0001SkinLogic.qml)` after
  `MediaDataServiceDBusServer::sltOpenMedia()`.
- `notes/RE-REGDONE.md:50-53,219-236` — master→app show signal and callers.
- `notes/RE-HMIAFKW.md:24,43-53,246` — LUC interface, object path, signal.
- `notes/TILE-APPS-PLAN.md:45-53,235-236` — earlier per-app table; the
  Drive/Phone/Internet/Nav entries are the ones corrected here.

---

## 9. UNVERIFIED (exact)

1. **Owner of `com.ovip.hmi.InternetService`** — no binary/library literal
   exists; the `.service` file is the only occurrence. It may be a legacy
   activation alias, but no process was proven to register it. Do not wait on it.
2. **Nav and Internet runtime show** — the master/LUC mechanism is verified, but
   no per-app runtime test was run here. Their screen `SharedMemoryId` values and
   the per-app `requestShow` timing are unverified.
3. **Settings / Drive / Phone runtime rendering** — their domain methods are
   statically verified but have no r24-style end-to-end proof.
4. **`int32:0` purpose semantics** for drive and phone — the interfaces accept
   `i`; `0` is the generic/default branch by string evidence, but the enum
   numeric mapping was not fully enumerated.
5. **Internet primary screen name** — `INTERNET_0005SkinLogic.qml` is the most
   likely main panel; `HMIAdaptor::sltShowMainScreen()`'s exact literal was not
   resolved. Do not hard-code it as verified.
6. **`ScreenManagerSharedData` layout** — key (`shm.screens.uifwk.ovip`),
   728-byte slot stride, screen name at slot+1 and second string at +65 are
   verified from disassembly; the rest of the struct and the id semantics are
   not.
7. **Effect of `QML2_IMPORT_PATH=…/Wave1` vs `…/Wave2`** — both directories are
   absent from `$ROOT`; unit values are verified, runtime effect is not.
8. **Whether the app has registered its screen before it owns its domain bus** —
   not proven. This is why §4.4 requires a re-click or a shm-id lookup, not a
   `requestShow` immediately after `wait_owner`.
9. **Direct clientbroker `sgnShowMainScreen` delivery** — no app-side receiver
   was found statically; if a future D-Bus trace proves delivery, the conclusion
   in §4.3 would need revisiting. The launcher's current `dbus-send` sender is
   not `org.ovip.uifwk` in any case.

---

## Appendix A — read-only ext4 mode check used in §1

No `debugfs`/`e2fsprogs` is installed on this macOS host; the image was read
with this self-contained reader (no mount, no writes). It also verifies the
file bytes against the UBIFS copy.

```python
import struct, hashlib
img = "firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img"
data = open(img, "rb").read()
sb = data[1024:2048]
bs = 1024 << sb[24]
ipg = struct.unpack_from("<I", sb, 40)[0]
inode_size = struct.unpack_from("<H", sb, 88)[0]
gd = data[bs:]                      # 4K block: GDT starts at block 1

def inode_table(g):
    return struct.unpack_from("<I", gd[g*32:(g+1)*32], 8)[0]

def read_inode(n):
    g, i = (n-1)//ipg, (n-1) % ipg
    o = inode_table(g)*bs + i*inode_size
    return data[o:o+inode_size]

def extents(ino):
    ib = ino[40:100]
    magic, entries, _max, depth, _gen = struct.unpack_from("<HHHHI", ib, 0)
    assert magic == 0xF30A
    out = []
    def walk(buf, off):
        _, en, _, dd, _ = struct.unpack_from("<HHHHI", buf, off)
        for i in range(en):
            q = off + 12 + i*12
            if dd == 0:
                lblk, ln, hi, lo = struct.unpack_from("<IHHI", buf, q)
                out.append((lblk, (hi << 32) | lo, ln - 32768 if ln > 32768 else ln))
            else:
                _, lo, hi = struct.unpack_from("<IIH", buf, q)
                leaf = (hi << 32) | lo
                walk(data[leaf*bs:(leaf+1)*bs], 0)
    walk(ib, 0)
    return out

def file_bytes(ino):
    size = struct.unpack_from("<I", ino, 4)[0] | (struct.unpack_from("<I", ino, 108)[0] << 32)
    out = bytearray(size + bs)
    for lblk, start, ln in extents(ino):
        out[lblk*bs:lblk*bs + ln*bs] = data[start*bs:(start+ln)*bs]
    return bytes(out[:size])

def listdir(ino):
    buf = file_bytes(ino); out = {}; off = 0
    while off < len(buf):
        e_ino, rec_len, name_len, _ = struct.unpack_from("<IHBB", buf, off)
        if rec_len == 0: break
        out[buf[off+8:off+8+name_len].decode("latin1")] = e_ino
        off += rec_len
    return out

def lookup(path):
    ino = 2
    for part in path.strip("/").split("/"):
        ino = listdir(read_inode(ino))[part]
    return read_inode(ino)

for p in ["/usr/bin/ovip/Media/MediaApp", "/usr/bin/ovip/Nav/NavigationApp",
          "/usr/bin/ovip/Settings/SettingsApp", "/usr/bin/ovip/Conn/PhoneApplication",
          "/usr/bin/ovip/Conn/InternetApplication",
          "/usr/bin/ovip/Vehicle/DriveApplication/DriveApplication"]:
    ino = lookup(p)
    mode = struct.unpack_from("<H", ino, 0)[0]
    blob = file_bytes(ino)
    ref = open("firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root" + p, "rb").read()
    print(p, oct(mode), len(blob), "identical", blob == ref,
          hashlib.sha256(blob).hexdigest())
```

Output: every path printed `0o100555`, the exact `$ROOT` size, `identical True`,
and the SHA-256 values in §1.

---

## Appendix B — one-line summary for the runtime track

- media → `sltOpenMediaScreen()` on `com.ovip.interHMI.Communication.MediaHMI`
  `/com/ovip/interHMI/Communication/MediaHMI` (verified end-to-end).
- settings → `sltRequestShowSettingsPrimaryPanel()` on
  `…SettingsHMI` `/com/ovip/interHMI/Communication/SettingsHMI`.
- drive → `sltShowDriveScreen(0)` on `com.ovip.hmi.DriveService`
  **`/ODriveHMIService`**.
- phone → `sltShowPhoneScreen(0)` on **`com.ovip.hmi.PhoneService`**
  **`/OPhoneHMIService`**.
- apps → real bus `com.ovip.hmi.internet.InternetDataService`, **no show
  method**; re-click the tile after registration (or master `requestShow` with
  the shm id).
- nav → real bus `com.ovip.NavigationApplicationService.INavigation`, **no show
  method**; same re-click / master `requestShow` rule.
- The broker signal in the current launcher is not an app show path; the app
  show connection is the master's LUCInterface signal, and a third-party
  `dbus-send --type=signal` cannot impersonate `org.ovip.uifwk`.
