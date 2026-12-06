# RE-APPSHOW — NAC Wave 4 emulator (firmware w4-44.07.33.32)

Target rootfs: `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root` (ARM32, i.MX6, read-only).
Method: host `grep -a` / python ELF parsing (`decomp/appshow/elf.py`, `decomp/appshow/pystrings.py`) /
Apple LLVM `objdump -d` on ARM ELF (dumps in `decomp/appshow/dis/`). REA MCP (Hopper provider) failed
twice with `cleanup_incomplete` on `open_binary`, so per METHOD we fell back to host tools.

Evidence anchors below use paths relative to the rootfs plus symbol/offset names from the disassembly.

---

## GOAL 1 — tile click → real app main screen

### 1.1 Process / component map

| Role | Binary | systemd unit | Bus name(s) |
|---|---|---|---|
| Wayland compositor | `usr/bin/winston` (= `wayland-viv-compositor`, symlink, md5 ca26faf3…) | `etc/systemd/system/wayland.service` (`ExecStart=/usr/bin/wayland-viv-compositor`) | — |
| HMI master (ScreenManager server, broker client, launcher) | `usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess -platform wayland` | `ovip-sys-hmi-uifwkmasterprocess.service` | `org.ovip.uifwk`, `org.ovip.uifwk.hmilc` |
| Internal HMI app (carousel/tiles, status line) | `usr/bin/ovip/HMIInternalApplication/HMIInternalApplication -platform wayland` | `ovip-sys-hmi-uifwkappprocess.service` | `com.ovip.uifwk.internalApplicationService` |
| Surface/zone manager | `usr/bin/ovip/UIFramework/ZoneManagement/SurfaceManager` | `ovip-sys-hmi-uifwksurfacemanager.service` | — |
| App framework core (ApplicationExecutionControl) | `usr/bin/ovip/AppFwk/ApplicationFwkCore` | `ovip-core-ssw-application-framework.service` | `com.ovip.afw.ApplicationExecutionControl`, `com.ovip.afw.ContentBroker`, `com.ovip.afw.ProfileManagement` |
| GENIVI node startup | `usr/lib/node-startup-controller-1/node-startup-controller` | — | `org.genivi.NodeStartupController1` at `/org/genivi/NodeStartupController1/NodeStartupController` |
| Apps | see §1.3 | `ovip-sys-*-app.service` etc. | `com.ovip.interHMI.Communication.<Domain>HMI`, `com.ovip.hmi.<X>Service` |

### 1.2 The click chain (stock)

1. Carousel tile in `HMIInternalApplication` (QML under `qml/Carousel/…`, C++ `CCarouselHandler` in
   `usr/lib/ovip/HMIInternal/HMIInternalApplication/libHMIInternalApplication.so.1.0.0`) calls
   `uifwk::screens::ScreenManager::requestShow(ScreenID)`
   (`_ZN5uifwk7screens13ScreenManager11requestShowEPNS0_8ScreenIDE`).
2. ScreenManager client lib `usr/lib/ovip/UIFramework/ScreenManager/libHmiScreenManager.so.1.0.0`
   proxies this over the **system bus** to the master process. Embedded introspection XML (extracted
   from the lib) — bus name `org.ovip.uifwk` (from `usr/share/dbus-1/system-services/org.ovip.uifwk.service`
   → `SystemdService=ovip-sys-hmi-uifwkmasterprocess.service`), object path **`/ScreenManagerServer`**,
   interface **`org.ovip.uifwk.screenmanagerserver`**:
   - `requestShow(i sharedMemoryId)` / `requestShow(i sharedMemoryId, u token)` (NoReply)
   - `requestHide(i sharedMemoryId)`, `prefetch(i sharedMemoryId)`,
     `showSubsurface(i, s surfaceName, i x, i y, i w, i h)` / `showSubsurface(i,i,i,i)` /
     `hideSubsurface(…)`
   - signals out: `sgnShowing(i,b)`, `sgnHiding(i)`, `sgnFocusGained(i)`, `sgnFocusLost(i)`,
     `sgnShowResult(i,i)`, `sgnHideResult(i,i)`
   - C++ slots in master: `ScreenManagerServer::requestShow(int[,uint])` (mangled
     `_ZN19ScreenManagerServer11requestShowEi[j]`), `getSharedMemoryId(ScreenID*)` — the int arg **is**
     the shared-memory id of the app's screen (apps register screens via
     `ScreenManager::registerScreen` → master assigns sharedMemoryId).
3. Master (`UIFwkMasterProcess`, links `libHmiScreenManager.so.1`, `libHMIMasterLib`,
   `libHMIMasterClientLib`, `libZoneManagement.so.1`, `libwayland-ivi-client.so.0`,
   `libwayland-ivi-shell-client.so.1`) shows the screen in its zone: the SurfaceManager process
   (`ovip-sys-hmi-uifwksurfacemanager.service`) attaches the app's **ivi_surface** to the zone through
   winston's ivi plugin (`usr/lib/libwlxs-ivi.so`); each app creates its wayland surface as an
   ivi_surface (apps link `libwayland-ivi-client.so.0`, e.g. `libHMIApplicationBaseClassLib`).
4. Master tells the app to raise its main screen via the **client broker** D-Bus interface.
   From `usr/lib/ovip/UIFramework/HMIMasterLib/libHMIMasterLib.so.1.0.0` embedded XML —
   interface **`org.ovip.uifwk.clientbroker`**, object path **`/Public/Broker`** (string in
   `usr/lib/ovip/AppFwk/Domains/libHmiCommon.so.1.0.0`), on **the app's own bus name**:
   - signal **`sgnShowMainScreen(s controlServiceApplicationId, u commandToken)`** (NoReply)
     — emitted by master (`ClientBrokerProxy::sgnShowMainScreen(QString,uint)`, symbol in
     `usr/lib/ovip/AppFwk/Domains/libHmiAfwkService.so.1.0.0`); app side receives it
     (`LUCHandler::sgnShowMainScreen()` in `libMediaHMILib.so.1.0.0` etc.) and shows its main QML.
   - also `sgnShowInternalPanel(i)`, `sgnShowStatusLineGroup(v,i,s)`, `sltStartSession(v,s,s,b)`
     (applicationId, name, baseService, isInternal) etc. — the `baseService` is how master learns
     the app's bus name at AFW registration time.
5. App start: AFW core owns bus `com.ovip.afw.ApplicationExecutionControl`
   (`usr/share/dbus-1/system-services/com.ovip.afw.ApplicationExecutionControl.service` →
   `SystemdService=ovip-core-ssw-application-framework.service` → `ExecStart=/usr/bin/ovip/AppFwk/ApplicationFwkCore`).
   Object paths (strings in `usr/lib/ovip/AppFwk/Core/libControlService.so` / `libManagementService.so`):
   `/com/ovip/afw/ApplicationExecutionControl/ControlService` (interface
   `com.ovip.afw.ControlService.ControlServiceInterface`) and
   `/com/ovip/afw/ApplicationExecutionControl/ManagementService` (interface
   `com.ovip.afw.ManagementService.ManagementServiceInterface`).
   Methods: `startApplication()`, `stopApplication()`, `pauseApplication()`,
   `registerApplication`/`onRegisterApplication`, `onUnregisterApplication`,
   `CManagementService::launchApplication(quint64)` / `onLaunchApplication` —
   i.e. `StartApplication` semantics = AFW launches the app's `AppUnitFile` systemd unit
   (manifests in `usr/share/ovip/AppFwk/InstalledApplications/*.xml`, e.g. `<AppUnitFile>ovip-sys-media-app.service</AppUnitFile>`,
   `<StartMode>autostart</StartMode>`), which in stock runs the app binary with
   `-platform wayland`. Separately, **any call to an app bus name triggers D-Bus activation**:
   `usr/share/dbus-1/system-services/com.ovip.interHMI.Communication.<X>.service` files contain
   `Name=com.ovip.interHMI.Communication.<X>` + `SystemdService=ovip-sys-<app>.service`.
   Master also uses GENIVI `org.genivi.NodeStartupController1`
   (`/org/genivi/NodeStartupController1/NodeStartupController`, `CNodeStartupControllerProxy` in
   `libHMIMasterLib.so.1.0.0`).
6. App-side "make my window visible": after AFW registration the app gets
   `sltRegistrationDone(ApplicationId)` / `HmiAfwkBase::sgnRegistrationDone(uint64)`
   (`libHMIApplicationBaseClassLib`, `libHmiAfwkBase.so.1.0.0`), then on
   `sgnShowMainScreen` the app's HMI lib (e.g. `MediaHMIMain::onRegistrationDone`) shows its main
   QML screen and its ivi_surface becomes visible in the zone.

### 1.3 App inventory (bus name → activation unit → binary → domain interface → QML root)

Activation `.service` files: `usr/share/dbus-1/system-services/*.service` (Name + SystemdService).
Units: `etc/systemd/system/*.service` (ExecStart/Environment). Manifests:
`usr/share/ovip/AppFwk/InstalledApplications/*.xml`. QML roots: strings in each `lib*HMILib.so`.

| App | bus name | SystemdService | ExecStart (env: `QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework`, `HOME=/home/root`, `XDG_RUNTIME_DIR=/tmp`, often `QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1`) | domain D-Bus interface @ path | HMILib QML root |
|---|---|---|---|---|---|
| Media | `com.ovip.interHMI.Communication.MediaHMI` | `ovip-sys-media-app.service` | `/usr/bin/ovip/Media/MediaApp -platform wayland` | `com.ovip.interHMI.Communication.MediaHMI` @ `/com/ovip/interHMI/Communication/MediaHMI` — show methods: `sltOpenMediaScreen()`, `sltOpenVideoScreen()`, `sltRequestShowZoneMedia(i,i)`, … (full list in `libMediaHMIServiceAdaptor.so` XML) | `/media/datastore/ui/HMIApplications/Media/qml/MediaHMILib/` (`libMediaHMILib.so.1.0.0`) |
| Radio | `com.ovip.interHMI.Communication.RadioHMI` | `ovip-sys-radio-app.service` | `/usr/bin/ovip/Radio/RadioApp -platform wayland` | `com.ovip.interHMI.Communication.RadioHMI` @ `/com/ovip/interHMI/Communication/RadioHMI` (show via generic `sgnShowMainScreen`) | Radio HMILib |
| Audio | `com.ovip.interHMI.Communication.AudioHMI` | `ovip-sys-audio-app.service` | `/usr/bin/ovip/Audio/AudioApp -platform wayland` | `com.ovip.interHMI.Communication.AudioHMI` @ `/com/ovip/interHMI/Communication/AudioHMI` — `sltRequestShowZoneAudio(i,i)` | `/media/datastore/ui/HMIApplications/Audio/qml/AudioHMILib/` |
| Settings | `com.ovip.interHMI.Communication.SettingsHMI` | `ovip-sys-hmi-settings.service` | `/usr/bin/ovip/Settings/SettingsApp -platform wayland` | `com.ovip.interHMI.Communication.SettingsHMI` @ `/com/ovip/interHMI/Communication/SettingsHMI` — `sltRequestShowSettingsPrimaryPanel()`, `sltRequestShowSettingsSecondaryPanel()`, `sltShowPrivacyScreen()` | `/media/datastore/ui/HMIApplications/Settings/qml/SettingsHMILib/` |
| Nav | `com.ovip.NavigationApplicationService.*` | `navapp.service` | `/usr/bin/ovip/Nav/NavigationApp -platform wayland` (WorkingDirectory=/usr/bin/ovip/Nav) | nav interfaces @ navapp | `…/HMIApplications/Nav/qml/NavigationAppHMILib` (`libNavigationAppLogicLib.so.1.0.0`) |
| WebBrowser | `com.ovip.hmi.PortalBrowserService` | `ovip-sys-brw-webbrowser.service` | `/usr/bin/ovip/WebBrowser/PortalBrowserApplication -platform wayland` | PortalBrowser iface | `/media/datastore/ui/HMIApplications/WebBrowser/PortalBrowser/qml/PortalBrowserHMILib/` |
| MirrorLink | `com.ovip.interHMI.Communication.MirrorLinkHMI` | `ovip-sys-mirrorlink.service` | `/usr/bin/ovip/Mirror/MirrorApp -platform wayland` | `…MirrorLinkHMI` @ `/com/ovip/interHMI/Communication/MirrorLinkHMI` — `sltShowMirrorLinkPrimaryPanel()` | `…/Mirror/qml/MirrorLinkHMILib/` |
| AndroidAuto | `com.ovip.interHMI.Communication.AAutoHMI` | `ovip-sys-connsrv-androidauto_disabled.service` (also `ovip-sys-connsrv-androidauto.service`) | `/usr/bin/ovip/Android/AndroidAutoApp -platform wayland` | `…AAutoHMI` @ `/com/ovip/interHMI/Communication/AAutoHMI` — `sltShowAAutoMainScreen()` etc. | `…/AAuto/qml/AAutoHMILib/` |
| Drive | `com.ovip.hmi.DriveService` (+`com.ovip.vehicle.dataservice`) | `ovip-sys-veh-drive-app.service` | `/usr/bin/ovip/Vehicle/DriveApplication/DriveApplication -platform wayland` | `com.ovip.hmi.DriveHMIService` — `sltShowDriveScreen(i)` | `…/Vehicle/DriveHMILib/qml/DriveHMILib/` |
| Climate | owned bus `com.ovip.hmi.ClimateService`; interface/alias `com.ovip.hmi.ClimateHMIService` (+`org.vehicle.climate`) | `ovip-sys-veh-climate.service` | `/usr/bin/ovip/Vehicle/ClimateApplication/ClimateApplication -platform wayland` | `/OClimateHMIService` — `com.ovip.hmi.ClimateHMIService.sltShowClimateScreen(i)` | `…/Vehicle/ClimateHMILib/qml/ClimateHMILib/` |
| Speech | `com.contiautomotive.SPC.IQtSpc*` | `ovip-sys-speech-app.service` | `/usr/bin/ovip/Speech/OVIPSpeechService` | — | `libOVIPSpeechGUI.so.1.0.0` |
| Conn apps | `com.ovip.hmi.PhoneService`, `…ConnManService`, `…ConnectivityService` (bluetooth), `…InternetService`, `…MessagingService`, `…AddressBookService`, `…USBManagerService`, `…OnstarManagerService` | `ovip-sys-conn-*-app.service` | `/usr/bin/ovip/Conn/<X>Application -platform wayland` | — | `…/Conn/…/qml/<X>HMILib/` |
| HMIInternal (carousel) | `com.ovip.uifwk.internalApplicationService` | `ovip-sys-hmi-uifwkappprocess.service` | `/usr/bin/ovip/HMIInternalApplication/HMIInternalApplication -platform wayland` | object `/com/ovip/uifwk/internalApplicationService`, ifaces `continental.services.*`, `com.ovip.afw.HmiAfwk.InternalAppInterface` (see `usr/share/ovip/AppFwk/InternalApplication/InternalApplicationService.xml`, `…/Hmi/HmiAfwkService.xml` — busname for HmiAfwk ifaces is `org.ovip.uifwk`) | `/media/datastore/ui/HMIApplications/UIFramework/UIFwkApplications/HMIInternalApplication/` |
| SSW/HMISystemApplication | — | `ovip-sys-hmi-systemapp.service` | `/usr/bin/ovip/SSWHmi/HMISystemApplication -platform wayland` | — | — |
| CarPlay | `com.ovip.carplay.CarPlayQtService` | `ovip-sys-conn-carplayapplication.service` | `/usr/share/ovip/CarPlayApplication/CarPlayApplication -platform wayland` | — | `usr/share/ovip/CarPlayHMILib/libCarPlayHMILib.so.1.0.0` |

### 1.4 D-Bus method table to start + show each app from the guest (no systemd)

Start (two equivalent ways):
- (a) D-Bus activation (stock): `dbus-send --system --print-reply --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.ListActivatableNames` then call any method on the app bus name, e.g.
  `dbus-send --system --print-reply --dest=com.ovip.interHMI.Communication.MediaHMI /com/ovip/interHMI/Communication/MediaHMI com.ovip.interHMI.Communication.MediaHMI.sltRetriveAllData` → dbus-daemon starts `ovip-sys-media-app.service` via systemd. **Without systemd**: start the binary directly with the unit's Environment + `-platform wayland`; the app then owns its well-known bus name itself.
- (b) AFW: call `com.ovip.afw.ApplicationExecutionControl` `/com/ovip/afw/ApplicationExecutionControl/ControlService` `com.ovip.afw.ControlService.ControlServiceInterface.startApplication` (AFW then starts the `AppUnitFile`); master can also start nodes via `org.genivi.NodeStartupController1` `/org/genivi/NodeStartupController1/NodeStartupController`.

Show main screen (pick one, in order of fidelity to a tile click):
1. **Stock click path**: `dbus-send --system --print-reply=false --dest=org.ovip.uifwk /ScreenManagerServer org.ovip.uifwk.screenmanagerserver.requestShow int32:<sharedMemoryId> [uint32:<token>]` — master shows the screen in its zone **and** emits `sgnShowMainScreen` on the owning app's broker.
2. **Direct broker signal** (what the master effectively does): emit on the app bus
   `dbus-send --system --dest=com.ovip.interHMI.Communication.MediaHMI --type=signal /Public/Broker org.ovip.uifwk.clientbroker.sgnShowMainScreen string:"MediaApp" uint32:0`
   (signal args: `s controlServiceApplicationId`, `u commandToken`; interface `org.ovip.uifwk.clientbroker`, path `/Public/Broker`).
3. **Domain-specific method** on the app adaptor, e.g. Media:
   `dbus-send --system --dest=com.ovip.interHMI.Communication.MediaHMI /com/ovip/interHMI/Communication/MediaHMI com.ovip.interHMI.Communication.MediaHMI.sltOpenMediaScreen`
   (Settings: `sltRequestShowSettingsPrimaryPanel`; AAuto: `sltShowAAutoMainScreen`; Drive: `com.ovip.hmi.DriveService.sltShowDriveScreen(i)`; Climate: `sltShowClimateScreen(i)`; Audio: `sltRequestShowZoneAudio(i,i)`; MirrorLink: `sltShowMirrorLinkPrimaryPanel`; Media zone: `sltRequestShowZoneMedia(i,i)`).

Hide: `org.ovip.uifwk` `/ScreenManagerServer` `org.ovip.uifwk.screenmanagerserver.requestHide int32:<shmId>`; app side stop: ControlService `stopApplication`.

### 1.5 What makes the app process render its main window

App = Qt/QML wayland client (`-platform wayland`). On AFW registration (`sltRegistrationDone`) the
app creates its window as an **ivi_surface** (libwayland-ivi-client/ivi-shell, ivi id = its screen)
and on `sgnShowMainScreen` shows the main QML (`MediaHMIMain::onRegistrationDone`,
`LUCHandler::sgnShowMainScreen` in `libMediaHMILib`). The SurfaceManager process attaches that
ivi_surface to a zone via winston's `libwlxs-ivi.so` plugin; winston's `libwlxs-viv-output.so`
composites all zone surfaces onto `/dev/fb0` with the Vivante 2D engine (see Goal 2).

---

## GOAL 2 — compositor (winston) Vivante shim feasibility

### 2.1 Compositor identity and config

- `usr/bin/wayland-viv-compositor` is a **symlink to `usr/bin/winston`** (identical md5
  `ca26faf3fad5cb2e6c433f17629fa278`); `wayland.service` runs it.
- Config: `/etc/wayland/compositor.conf` (override via env `WL_COMPOSITOR_CONFIG`; string in
  winston). Contents: `fb = /dev/fb0`, `plugin = ivi, viv-output, xkb, screenshooter, notify`,
  `output-0-geometry = 160, 90`, input devices, `ivi-shell-gid=10579`, `opaque-surface-pattern=…`.
- winston dlopens plugins as **`libwlxs-<name>.so`** (strings `libwlxs-`, `wlxs_%s_plugin_info`,
  `plugin-path`, `plugin` key) from the plugin path (default `/usr/lib`). **The only output plugin
  present is `usr/lib/libwlxs-viv-output.so`** (`libwlxs-input-device`, `-ivi`, `-notify`,
  `-screenshooter`, `-tsdev`, `-udev`, `-xkb` are input/other plugins). There is **no non-Viv
  output backend** in the rootfs. So in our lane we must either shim the viv-output plugin or
  replace it via `plugin-path` + custom conf.

### 2.2 GPU touchpoints (exact symbols / ioctls)

**winston core itself does not touch the GPU**: its only ioctls are evdev/input ones
(`decomp/appshow/dis/winston.asm`: cmds `0x81004506`, `0x80204520`, `0x80614521`, `0x80184540`,
`0x80184541` at 0x1241c–0x126c8; one `open` at 0x127b4). All Vivante access is in the output plugin
and in `libGAL.so`.

**`usr/lib/libwlxs-viv-output.so`** (ELF32 ARM, disasm `decomp/appshow/dis/wlxs-viv-output.asm`):
- `DT_NEEDED`: `libwayland-server.so.0`, `libwayland-viv.so.0`, **`libGAL.so`**, libdl/libm/
  libpthread/libc.
- Strings: `/dev/galcore`, "failed to open /dev/galcore: %m", "failed to query galcore version,
  viv-output was build against %i.%i.%i.%u", "Could not open fbdev %s for output %d",
  "output plugin using Vivante's 2D API", `output-<N>-geometry`, `output-<N>-origin`, `libGAL.so`.
- Undefined (imported) Vivante/galcore-related symbols and PLT call counts in the plugin:
  `gco2D_Blit`×3, `gco2D_FilterBlitEx2`×2, `gco2D_Flush`×2, `gco2D_SetSource`×3, `gco2D_SetTarget`×2,
  `gco2D_SetClipping`, `gco2D_SetGenericSource`, `gco2D_EnableAlphaBlendAdvanced`,
  `gco2D_DisableAlphaBlend`, `gco2D_SetPixelMultiplyModeAdvanced`, `gco2D_SetSourceGlobalColorAdvanced`,
  `gcoHAL_Commit`×2, `gcoHAL_Get2DEngine`×2, `gcoOS_DeviceControl`×2, `gcoOS_InitLocalDisplayInfo`,
  `gcoSURF_Construct/ConstructWrapper/Destroy/SetBuffer/SetWindow/SetColorType/GetColorType/
  GetFormat/QueryFormat/GetSize/GetAlignedSize/GetTiling/Lock×5/Unlock×4/MapUserSurface×2/
  CopyPixels/ReferenceSurface` — plus libc `open`, `ioctl`, `mmap`×2, `access`, and wayland
  `wl_shm_buffer_get_data`×2, `wl_shm_buffer_get_{width,height,stride}`, `wlxs_buffer_*`,
  `wlxs_output_*`.
- ioctls issued **directly by the plugin** (r1 constants from disasm):
  `0x4600` FBIOGET_VSCREENINFO, `0x4601` FBIOPUT_VSCREENINFO, `0x4602` FBIOGET_FSCREENINFO,
  `0x4606` FBIOPAN_DISPLAY (at 0x176fc), `0x4611` FBIOBLANK, `0x40044620` FBIO_WAITFORVSYNC
  (at 0x2684, on the fd opened with O_RDWR; arg 0) — all on the **fbdev** fd (path from conf
  `fb = /dev/fb0`, opened at 0x1863c), plus `mmap` of that fd at 0x186e0 (double-buffered fb).

**`libGAL.so`** (the gcoHAL/gco2D implementation, disasm `decomp/appshow/dis/libGAL.asm`):
- strings `/dev/galcore`, `/dev/graphics/galcore`, `/dev/fb%d`, `/dev/graphics/fb%d`; imports
  `open`, `ioctl`, `mmap`, `dlopen`.
- The single galcore command channel: **`gcoOS_DeviceControl`** issues
  `ioctl(fd, cmd, arg)` in an EINTR-retry loop (10000 tries) at 0x362f8064
  (`bl ioctl@plt`, cmd in r6); **cmd constant `0x7530`** is loaded at ~20+ sites
  (`movw r1, #0x7530`, e.g. 0x36250f2c, 0x36251044, … 0x3628ce3c).

**Kernel ground truth** — `lib/modules/3.10.53.…-rt56/kernel/drivers/mxc/gpu-viv/galcore.ko`
(Vivante gpu-vivante-kernel **5.0.11.p8.41671**, platform `imx6q14`, `$VERSION$5.0.11:41671$`;
disasm `decomp/appshow/dis/galcore.ko.asm`):
- `drv_ioctl` at 0x7a60 accepts **only two commands**: `sub r3, r1, #0x7500; sub r3, r3, #0x30;
  cmp r3, #1; bhi → return -EINVAL` (0x7e64: `mvn r0, #24`) → **ioctl cmd `0x7530` and `0x7531`
  only**. It `copy_from_user`s a 32-byte header and a 328-byte body, then dispatches on a
  sub-command word (offset 0x30 of the body) with observed opcodes {0,1,7,12,13,37,38,40} and a
  table-indexed path for values 0..7 (`cmp r3,#7; bhi` → table at `r4+0x114`). This is the classic
  galcore "submit HAL interface command" channel — the kernel interprets GPU command buffers.
- `drv_mmap` at 0x79bc maps VMEM/command regions into userspace.
- So `/dev/galcore` interface = `open` + `mmap` + `ioctl(0x7530|0x7531, gcsHAL_INTERFACE*)`.
  (libGAL also does the fbdev ioctls 0x4600/0x4601/0x4602/0x4606/0x40044620 and odd ones
  0x4b3a/0x4b45/0x5606/0x5607 — on its own fb fd.)

### 2.3 Buffer / frame flow in the plugin (for the shim)

Repaint path (`fb_output_repaint` / `wlxs_viv_output_plugin_init` in the disasm):
1. client buffer = `wl_shm_buffer_get_data()` (CPU pointer into the wayland shm pool — already
   host-accessible);
2. wrap it: `gcoSURF_SetBuffer` / `gcoSURF_MapUserSurface` + `gcoSURF_Lock` → source surface;
3. `gco2D_SetSource`, `gco2D_SetTarget` (target = fb window surface set via `gcoSURF_SetWindow` on
   the mmap'd `/dev/fb0` pages);
4. `gco2D_Blit` / `gco2D_FilterBlitEx2` (stretch blit), optional alpha-blend setup;
5. `gco2D_Flush` + `gcoHAL_Commit` → in stock this submits via `ioctl(galcore_fd, 0x7530, …)`;
6. page flip on fbdev: `ioctl(fb_fd, 0x4606 /*FBIOPAN_DISPLAY*/, &var)` (+ `0x40044620`
   WAITFORVSYNC).

### 2.4 Verdict and plan

**Verdict: FEASIBLE — and easier at the libGAL API level than at the ioctl level.**
Everything the compositor needs from the GPU is a handful of 2D blits of wl_shm buffers into the
framebuffer. Two viable shim strategies, both inside the winston process:

- **Option A (recommended): `LD_PRELOAD` shim in the compositor process** interposing the ~25
  `gco2D_*`/`gcoSURF_*`/`gcoHAL_*`/`gcoOS_*` symbols that `libwlxs-viv-output.so` imports from
  `libGAL.so` (PLT → LD_PRELOAD wins), plus `open`/`ioctl`/`mmap` interposition for
  `/dev/galcore` (return a fake fd; answer `0x7530`/`0x7531` with success/no-op; `mmap` → anonymous
  memory) and for `/dev/fb0` (answer fb ioctls `0x4600/0x4601/0x4602/0x4606/0x4611/0x40044620` from
  a malloc'd shadow framebuffer; `mmap` of the fb fd → the shadow buffer). Implement
  `gco2D_Blit`/`gco2D_FilterBlitEx2` as a CPU blit (format convert + alpha blend) from the
  `wl_shm_buffer_get_data` pointer into the shadow fb at the target rect; `gcoSURF_Lock/Unlock/
  SetBuffer/MapUserSurface/SetWindow` just record pointers; `gcoHAL_Commit`/`gco2D_Flush` = no-op
  (or push frame); `FBIOPAN_DISPLAY` = notify the streamer. Then stream the shadow fb (800×480
  or 1280×720, XRGB) to the host over a socket/file for our emulator display. Also shim
  `gcoOS_InitLocalDisplayInfo`/`gcoOS_DeviceControl`/`gcoHAL_Get2DEngine` to return fake success.
- **Option B: swap the output plugin**: point winston at a custom conf (`WL_COMPOSITOR_CONFIG`)
  with `plugin-path=<dir>` and `plugin=myoutput`, shipping our own `libwlxs-myoutput.so`
  implementing `wlxs_<name>_plugin_info` + `wlxs_output_init/fini/repaint/create_buffer/…`
  (winston requires `buffer_read_pixels` for screenshots — strings in winston). More code than A
  but zero interposition fragility.

Caveats:
- Some clients may allocate **Vivante EGL/wl_drm buffers** via `libwayland-viv.so.0` instead of
  wl_shm; the plugin handles those through `wlxs_buffer_load/read_pixels` (imports). In our lane
  force shm (`QT_WAYLAND_*`/software rendering) or also shim `wlxs_buffer_*` to read back.
- galcore.ko only implements ioctls `0x7530/0x7531` + `mmap` — so even an ioctl-level shim would
  have to parse the 328-byte `gcsHAL_INTERFACE` command stream (sub-opcodes 13/37/38/40/…) to
  software-render the 2D command buffer; Option A avoids that entirely.
- `winston` core needs no GPU; its ioctls are evdev only. udev rule
  `usr/lib/udev/rules.d/11-restrict.rules` references galcore (permissions).
- Input plugins (`libwlxs-input-device.so`, `libwlxs-udev.so`, `libwlxs-tsdev.so`) are independent
  of the GPU and can be reused as-is.

---

## Appendix — evidence files

- `decomp/appshow/dis/wlxs-viv-output.asm`, `libGAL.asm`, `winston.asm`, `galcore.ko.asm` — full
  objdump disassembly of the four key ARM binaries.
- `decomp/appshow/elf.py` — ELF DT_NEEDED/dynsym/strings parser used for import & string evidence.
- `decomp/appshow/pystrings.py` — `strings` replacement (macOS `strings` cannot map these ARM ELFs).
- `decomp/appshow/disasm_scan.py` — resolves `open()` path args and `ioctl` r1 command constants
  (movw/movt/literal-pool) from objdump output.
- Key rootfs files: `usr/share/dbus-1/system-services/*.service`,
  `etc/systemd/system/ovip-sys-*.service`, `etc/wayland/compositor.conf`,
  `usr/share/ovip/AppFwk/InstalledApplications/*.xml`,
  `usr/lib/ovip/UIFramework/ScreenManager/libHmiScreenManager.so.1.0.0` (XML: interface
  `org.ovip.uifwk.screenmanagerserver` @ `/ScreenManagerServer`),
  `usr/lib/ovip/UIFramework/HMIMasterLib/libHMIMasterLib.so.1.0.0` (XML: interface
  `org.ovip.uifwk.clientbroker`, signal `sgnShowMainScreen(s,u)`),
  `usr/lib/ovip/AppFwk/Domains/lib*HMIServiceAdaptor.so` (per-domain interfaces),
  `usr/lib/libwlxs-viv-output.so`, `usr/lib/libGAL.so`,
  `lib/modules/…/kernel/drivers/mxc/gpu-viv/galcore.ko` (drv_ioctl accepts only 0x7530/0x7531).
