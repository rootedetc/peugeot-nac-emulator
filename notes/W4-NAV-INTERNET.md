# W4 — Navigation / Internet master show (`requestShow(shmId)`)

Status: **static path verified; master-show runtime blocked by a shared-lane HMI
regression (carousel not shown), not by W4's hook.** `vehicle_tested=false`,
`installable=false`, `installability_verified=false`.

Firmware: `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root` (read-only).
New files:

| File | Purpose |
|---|---|
| `emulator-rt/guest-src/nac_shm_show.c` | ARM guest helper: reads `shm.screens.uifwk.ovip`, maps a screen to its `SharedMemoryId`, calls the master's `requestShow(i)` |
| `emulator-rt/guest/services.d/40-nav-internet.sh` | W4 hook: nav data staging + lazy NavKit/GenKit/Positioning, on-demand show watcher, `NAC_MOCK_NAV_*` / `NAC_MOCK_NET_*` |
| `emulator-rt/guest/services.d/libNacShmShow.so` | built helper (packed as `/tmp/nac/services.d/libNacShmShow.so`) |
| `evidence/m4-nav-internet/` | console + PNG + summary + registry dump |
| `notes/W4-NAV-INTERNET.md` | this file |

No shipped binary/QML is patched. The helper only reads a shared-memory segment
and sends a NoReply D-Bus method to the shipped master.

---

## 1. Why a master-show helper is needed

Navigation and Internet have no shipped domain show method:

* `com.ovip.NavigationApplicationService.INavigation` has only
  `launchGuidance(d,d)` / `requestLaunchGuidance(...)`; no show/screen method.
* `com.ovip.hmi.internet.InternetDataService` has only
  `sltRequestUpdateInformations()` and signals.

The stock show path is the same one the carousel uses:

```
org.ovip.uifwk /ScreenManagerServer
org.ovip.uifwk.screenmanagerserver.requestShow(int32 sharedMemoryId)
```

`ScreenManagerServer::requestShow(int)` (`libHmiScreenManager.so.1.0.0`
`0x3776d2d4`) → `getScreenID(int)` (`0x3776c644`) →
`ScreenManager::requestShow(ScreenID*)` (`0x37756714`). The int is the
`SharedMemoryId` assigned at screen registration.

A direct carousel re-click after registration did **not** show the app
(`evidence/r34`): the HMI's second click does not re-run the master LUC show for
an already-lauched app in this lane. The master method is needed.

---

## 2. `shm.screens.uifwk.ovip` — verified layout

Evidence: ARM32 disassembly of
`usr/lib/ovip/UIFramework/ScreenManager/libHmiScreenManager.so.1.0.0`
(Apple LLVM `objdump -d`; symbols present), plus the QSharedMemory implementation
in `usr/lib/libQt5Core.so.5.5.0`.

### 2.1 Segment creation

`ScreenManagerSharedData::ScreenManagerSharedData()` @ `0x37799e48`:

```
QSharedMemory::create(0x0ccba0, ReadWrite)     ; 838,560 bytes
data = QSharedMemory::data()
new (data) ScreenManagerSharedData::SharedData()
```

`ScreenManagerSharedData::SharedData::SharedData()` @ `0x377917f8`:

* 1000 × `RegisteredScreenData` at offset 0, **stride 728** (0..728,000);
* 20 × `SubsurfaceList` (5,528 bytes each) at offset 728,000
  (728,000 + 110,560 = 838,560).

`ScreenManagerSharedData::addNewScreen()` @ `0x37795650` returns the slot index;
that index **is** the `SharedMemoryId` (`getFreeSlot()` @ `0x37791200` scans
0..999 for a zero in-use byte; `getFreeSlot` returns `-1` when full).

### 2.2 Slot layout (728 bytes)

`ScreenManagerSharedData::RegisteredScreenData::addInformation(QString const&,
ScreenInformation const&)` @ `0x3779449c`:

| Offset | Size | Field | Evidence |
|---|---|---|---|
| +0 | 1 | in-use flag (`1` = registered) | `strb r5,[r4]` @ `0x37794630` |
| +1 | 64 | `QCoreApplication::applicationName()` | `qstrncpy(slot+1, …, 64)`; globals filled from `applicationName()` in the `ScreenManagerSharedData` ctor @ `0x37799ea4` |
| +65 | 128 | `QCoreApplication::applicationDirPath()` | `qstrncpy(slot+65, …, 128)`; `applicationDirPath()` @ `0x37799edc` |
| +193 | 128 | **QML base name** passed to `registerScreen` (e.g. `INTERNET_0005SkinLogic`, `NAVIGATION_0001SkinLogic`) | `qstrncpy(slot+193, arg1, 128)`; `getQmlObjectName(id)` @ `0x377956e0` returns `QString::fromAscii(slot+193)` |
| +324 | 404 | `ScreenInformationData` | `ScreenInformationData::operator=` @ `0x37791358` |

`ScreenInformationData` (404 bytes):

| Offset | Size | Field |
|---|---|---|
| +0 | 4 | zone (enum int) |
| +4 | 4 | flags/int |
| +8 | 256 | screen QML absolute path (`QFileInfo::absoluteFilePath`) |
| +264 | 64 | QML/object string 1 |
| +328 | 64 | QML/object string 2 |
| +392 | 4 | int |
| +396 | 4 | int |
| +400 | 1 | bool |

The QML base name is derived by `QFileInfo::baseName()` in
`CScreenManagerWrapper::registerScreen(...)` (`libNavigationAppLogicLib.so`
`0x389273a4`, call to `ScreenManager::registerScreen` @ `0x389277d4`), so the
slot contains `NAVIGATION_0001SkinLogic` without the `.qml` suffix.

### 2.3 Qt native key file / SysV key

`QSharedMemory` on this Qt 5.5 build is SysV:

* `QSharedMemory::setKey(QString)` @ `0x35edfaf4` calls
  `QSharedMemoryPrivate::makePlatformSafeKey(key, "qipc_sharedmemory_")`;
* `makePlatformSafeKey` @ `0x35ede618` strips non-`[A-Za-z]`, appends the
  SHA-1 hex of the UTF-8 key and prefixes `QDir::tempPath()`;
* `handle()` @ `0x35ee5364` does `ftok(path, 'Q')` + `shmget(key, size, mode)`.

For `key = "shm.screens.uifwk.ovip"`:

```
safe key   = "shmscreensuifwkovip"
sha1 hex   = b4424ae3307651d0fc9d5072130063d22ed0d111
native key = /tmp/qipc_sharedmemory_shmscreensuifwkovipb4424ae3307651d0fc9d5072130063d22ed0d111
proj id    = 'Q'
```

(The helper also globs `/tmp/qipc_sharedmemory_shmscreensuifwkovip*` and can
fall back to `/proc/sysvipc/shm` looking for the 838,560-byte segment, so a
TMPDIR/naming change does not need a rebuild.)

---

## 3. The exact show call

```
dbus-send --system --type=method_call --dest=org.ovip.uifwk \
  /ScreenManagerServer \
  org.ovip.uifwk.screenmanagerserver.requestShow int32:<slot>
```

or, from the helper:

```
NAC_SHMSHOW_ACTION=show NAC_SHMSHOW_NAME=INTERNET_ NAC_SHMSHOW_PREFER=0005 \
NAC_SHMSHOW_WAIT_SECS=90 LD_PRELOAD=/tmp/nac/services.d/libNacShmShow.so \
  /bin/busybox true
```

Markers: `NAC_SHMSHOW_SHM`, `NAC_SHMSHOW_SLOT`, `NAC_SHMSHOW_MATCH`,
`NAC_SHMSHOW_BEST`, `NAC_SHMSHOW_SHOW id=… via=requestShow`.

The 2-argument `requestShow(i,u)` exists too (command token) but the 1-argument
NoReply call is the stock show used by the external screen manager.

---

## 4. Hook `40-nav-internet.sh`

Sourced by `rt-start.sh:start_service_hooks()` after `org.ovip.uifwk` is up.
It returns immediately and runs one background worker (tee'd to
`/tmp/nac-mock-nav-net.log`).

Behaviour:

1. Waits for Xvfb (`/tmp/.X11-unix/X0`) and `eth0 10.0.2.15` (hmi mode brings
   them up after the hooks; combined mode before them), then for the HMI's first
   `eglSwapBuffers` marker (Qt/fontconfig serialisation, same rule the combined
   lane uses). Bounded, non-fatal.
2. Stages `/media/datastore_rw/nav/navengine/etc` from `/etc/navkit`
   (stock unit `ConditionPathExists` + WorkingDirectory) and records whether
   `/media/nav/map/PSA.NKS` exists.
3. Starts NavKitApp + GenKit + PositioningApp **lazily** (on a nav show request
   or `NAC_MOCK_NAV_AUTOSTART=1`), with the stock unit env:
   `NAVKIT_REFLECTION_PORT=uds:///run/navkit`; GenKit
   `-c deauville-genkit-config.xml`; PositioningApp
   `-c …/positioning.xml` with `LD_LIBRARY_PATH=/usr/lib/navkit`.
4. Watches `/tmp/nac-tile-apps.log` for the stock launcher's
   `NAC_TILE_APP_RECLICK_REQUIRED tile=apps|nav` marker (the launcher has no shm
   helper) and performs the master `requestShow` once per occurrence.
5. Accepts a manual trigger file `/tmp/nac-mock-nav-net/trigger`:
   `apps`, `nav`, `dump`, `id <n>` (one per line). This is the safe
   id-discovery experiment if name matching changes.
6. Optional boot knobs (not needed by the tile router):
   `NAC_MOCK_NET_AUTOSTART=1`, `NAC_MOCK_NAV_AUTOSTART=1`,
   `NAC_MOCK_NAV_NET_AUTOSHOW=1`, `NAC_MOCK_NAV_NET_MAX_SLOTS=200`.
   `NAC_MOCK_NAV_NET=0` disables the hook, `NAC_MOCK_NAV_STACK=0` skips nav.

Markers: `NAC_MOCK_NET_HOOK`, `NAC_MOCK_NAV_HOOK`, `NAC_MOCK_NET_ENV_READY`,
`NAC_MOCK_NET_HMI_READY`, `NAC_MOCK_NET_KEYFILE`, `NAC_MOCK_NET_WATCH`,
`NAC_MOCK_TRIGGER`, `NAC_MOCK_SHOW_REQUEST`, `NAC_MOCK_SHOW_OK`,
`NAC_MOCK_SHOW_FAIL`, `NAC_MOCK_NAV_STAGE`, `NAC_MOCK_NAV_MAP`,
`NAC_MOCK_NAV_STACK`.

---

## 5. Navigation stack / map blocker

The stock units are:

| Unit | ExecStart | WorkingDirectory |
|---|---|---|
| `navkit.service` | `/usr/bin/NavKitApp` | `/media/datastore_rw/nav/navengine` |
| `genkit.service` | `/usr/bin/GenKit -c deauville-genkit-config.xml` | `…/navengine/etc` |
| `positioning-app.service` | `/usr/bin/PositioningApp -c …/positioning.xml` | `…/navengine/etc` |
| `navapp.service` | `/usr/bin/ovip/Nav/NavigationApp -platform wayland` | `/usr/bin/ovip/Nav` |

`genkit.service` has `ConditionPathExists=/media/datastore_rw/nav/navengine/etc`.

`deauville-genkit-config.xml`:

```
<setting name="map_base_path"  value="/media/nav/map" />
<setting name="poi_base_path"  value="/media/nav/map/current/POIs" />
<setting name="mapviewer uri"  value="file:///usr/share/navkit/data/home/SceneRenderer" />
```

**Exact missing blob:** `/media/nav/map/PSA.NKS` (the TomTom NDS map; the stock
`media-nav.mount_NAND-eMMC` mounts `/dev/mmcblk1p4` at `/media/nav`). It is not
in the firmware update we boot, and not in `ui-app-data-resource.tar.gz`
(which only carries the QML/HMI resources). `NavKitApp` contains the literal
`/media/nav/map/PSA.NKS`; without it the map/guidance data cannot be loaded, but
the shipped NavigationApp and its QML still start and register their screens.
`/usr/share/navkit/data/home/SceneRenderer` (renderer resources) is present.

`/media/datastore_rw/nav/navengine` is a writable runtime tree, not shipped; the
hook creates `etc/`, `positioning/settings`, `positioning/logs` and copies
`/etc/navkit/*` there before NavKit/GenKit start.

### Mock GPS / positioning

`positioning.xml` enables PPS (208), Gyroscope (194), Tacho (209), WheelEvent and
BKF/BCC algorithms, and logs to
`/media/datastore_rw/nav/navengine/etc/positioning/logs/`. PositioningApp is
started by the hook. There is no GNSS device in QEMU and no sensor data, so a
real fix is not expected. The map window may stay at the default position; that
is a data mock limit, not a UI mock. The exact missing pieces are the NDS map
above and a CAN/sensor position feed (`/options/gps/*` + SNS/PPS sources).

---

## 6. Runtime evidence and result

Lane note: the **hmi-only** lane (`NAC_RT_MODE=hmi`) was tried first and is not
usable for this path in the current tree: the real `ApplicationFwkCore` never
completes the master's own AFW registration (the AEC DB is absent), so
`org.ovip.uifwk` is never owned and `HMIInternalApplication` is never launched
(`evidence/m4-nav-internet/console-hmi-attempt.log`). The **combined** lane
(`NAC_RT_APPS=ondemand`) arms `libNacRegReply.so` instead of the real AFW, which
is the lane that owns `org.ovip.uifwk`, launches the HMI and registers app
screens; the runtime validation therefore uses combined.

### 6.1 Nonblocking hook — verified in the live combined boot

`40-nav-internet.sh` was restructured so the sourced file has **no foreground
wait, watcher, pipeline or worker**: it prints its markers, forks the worker
and a log-mirroring `tail` in background subshells, and returns. Live markers
(`evidence/m4-nav-internet/console-degraded-carousel-timeout.log`):

```
NAC_RT_SERVICE_HOOK 40-nav-internet.sh
NAC_MOCK_NET_HOOK_SOURCED=1
NAC_MOCK_NET_HOOK_RETURN=1          @42 s from the gate/boot
NAC_RT_COMBINED_PORTS hmi=5555 app_base=5556   (same second)
NAC_RT_COMBINED_HMI_PID=1593        @44 s
NAC_RT_COMBINED_HMI_READY=1         @84 s
```

A host-side source test of the same file returns in **0.00 s**. The loader no
longer waits on W4.

### 6.2 Current shared-lane blocker (not W4)

The first combined boot reached the HMI's first swap but **never produced the
carousel**:

```
NAC_RT_COMBINED_HMI_READY=1 first_swap_wait=127s
NAC_RT_COMBINED_CAROUSEL_TIMEOUT
NAC_MOCK_BROKER_ROUND n=1 master_pid=573
```

`/tmp/nac-combined-hmi.log` was empty (the HMI process never wrote its QML
trace), there was no `carousel_capture_window`, and CarInfo was
`ServiceUnknown`.

A second controlled boot with W2's broker calls disabled
(`NAC_MOCK_BROKER=0`, sensor/clock data kept) **still timed out**:

```
NAC_RT_SERVICE_HOOK 15-app-services.sh
NAC_RT_SERVICE_HOOK 20-vehicle-status.sh
NAC_RT_SERVICE_HOOK 40-nav-internet.sh
NAC_MOCK_NET_HOOK_SOURCED=1 / RETURN=1   @31 s
NAC_RT_COMBINED_PORTS hmi=5555 app_base=5556 @31 s
NAC_RT_COMBINED_HMI_PID                     @31 s
NAC_RT_COMBINED_HMI_READY=1                 @51 s
NAC_RT_COMBINED_CAROUSEL_TIMEOUT
(no NAC_MOCK_BROKER_ROUND: broker disabled as requested)
```

So W2's broker round is **not** the carousel regression. The lead's baseline
A/B identified W1's `services.d/15-app-services.sh` default-on ClientBroker
registration (`sltStartSession(..., HMIInternalApplication, ..., isInternal=1)`
/ `setHMIInternalAppId`) as the culprit; it has since been made opt-in
(`NAC_W1_BROKER_HOOK=1`, default off) and the shared initrd rebuilt. W4's hook
does not touch the master until a nav/Internet show is requested, and its
sourced path returned at 31 s in this boot.

`40-nav-internet.sh` still found the registry key file and staged the nav tree
in both boots:

```
NAC_MOCK_NET_KEYFILE=/tmp/qipc_sharedmemory_shmscreensuifwkovipb4424ae3307651d0fc9d5072130063d22ed0d111
NAC_MOCK_NAV_STAGE dir=/media/datastore_rw/nav/navengine/etc
NAC_MOCK_NAV_MAP=missing path=/media/nav/map/PSA.NKS
```

**No Navigation or Internet frame is claimed yet.** The next boot uses the
rebuilt shared image (W1 broker opt-in, W4 hook enabled) and, if the carousel
is stable, runs the Internet then Navigation master-show tests.

See `evidence/m4-nav-internet/`:

* `console-hmi-attempt.log` — hmi-only lane (master name absent);
* `console-degraded-carousel-timeout.log` — combined lane, hook nonblocking
  proof and carousel timeout;
* `witness-degraded-carousel-timeout.log` — marker timings;
* `console-carousel-timeout-w2.log` — earlier unbounded-broker boot
  (`NAC_MOCK_BROKER_ROUND n=175`), kept for contrast;
* `01-hmi-carousel.png`, `02-internet.png`, `03-navigation.png`,
  `summary.json` — **pending a stable shared carousel**; not claimed.

---

## 7. Blocker summary

1. **Map data**: `/media/nav/map/PSA.NKS` (NDS map) is absent. NavigationApp's
   QML panel can start/register/show without it, but the map/route view cannot
   draw real map data.
2. **Positioning**: no GNSS/sensor feed; PositioningApp starts but cannot
   produce a real fix. A mock position source would need the SNS/PPS or
   NavKit simulation interface.
3. **Build wiring**: `tools/build_mocks.sh` calls
   `emulator-rt/guest-src/build_nac_shm_show.sh`, which builds
   `emulator-rt/guest/services.d/libNacShmShow.so`; the locked shared build
   (`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`) packs it. The hook uses
   `/tmp/nac/services.d/libNacShmShow.so` directly (it also falls back to
   `/tmp/nac/libNacShmShow.so`). No private services directory is used.
   `tools/qemu_rt3.py` forwards `NAC_MOCK_BROKER` / `NAC_MOCK_BROKER_ROUNDS`
   verbatim for the controlled W2 broker A/B.

## 8. Build command

```sh
# Official shared build (serialized by the build lock):
sh tools/build_mocks.sh
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
```

`build_nac_shm_show.sh` runs the equivalent of:

```sh
ROOT=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
tools/zig/zig cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
  -fno-stack-protector -nostdlib -fno-unwind-tables \
  -fno-asynchronous-unwind-tables -fPIC \
  -c -o emulator-rt/build/shm_show.o emulator-rt/guest-src/nac_shm_show.c
tools/zig/zig ld.lld -m armelf_linux_eabi -shared --hash-style=both \
  --allow-shlib-undefined -o emulator-rt/guest/services.d/libNacShmShow.so \
  emulator-rt/build/shm_show.o \
  "$ROOT/usr/lib/libdbus-1.so.3" "$ROOT/lib/libc.so.6"
```

`-nostdlib` shared object + `LD_PRELOAD` into `busybox` is the established
pattern (`nac_dbus_call.c`, `nac_regreply.c`); do **not** use `-z now`.
