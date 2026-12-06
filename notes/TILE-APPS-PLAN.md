# TILE-APPS-PLAN — carousel tile → real app: verified mapping + designs (`nac-tile-apps.sh`, `nac_tile_router.py`)

Read-only analysis; no QEMU, no `prepare_rt.py`, no build, no write outside this file.
`RS`=`emulator-rt/guest/rt-start.sh`, `SW`=`…/software-display.sh`, `HS`=`…/hmi-start.sh`,
`BR`=`emulator-rt/guest-src/nac_stream_bridge.c`, `ROOT`=`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root`,
`UI`=`firmware/w4-44.07.33.32/unpacked/ui/media/datastore/ui`. Shipped `/media` is its own squashfs; `ROOT/media` is EMPTY.
## 1. Verified stock carousel (six tiles)

**1.1 Geometry — QML is authoritative; NAC-CAROUSEL-INPUT-ABI.md §10 describes the wrong skin.**
`UI/HMIApplications/UIFramework/UIFwkApplications/HMIInternalApplication/qml/Carousel/MenuPopup_GeneralMenuLogic_DS.qml`
("DS" = SD 800×480 variant):
- L33-39 full-frame `Item`, `anchors.topMargin … dpiPx(30)` **only on WHD**. L42-138 six `ButtonCarousel_DS`,
  `implicitW/H = background.width/height` (`ButtonCarousel_DS.qml:11-12`,
  the `image://ambiance/common_util/General_Menu_*` bitmap).
- Anchors verbatim: Media L61-64 `top`+`right`; Phone L109-112 `horizontalCenter`+`bottom`;
  Nav L128-131 `horizontalCenter`+`top`; Internet L93-96 `top`+`left`; Settings L77-80
  `bottom`+`left`; Drive L45-48 `bottom`+`right`. `position`: TopL/M/R = Drive/Phone/Settings,
  BottomL/M/R = Media/Nav/Internet (L51,67,83,99,117,134).
- Exact bitmap side W is in the **Pixel** PNGs (`/tmp/nac/assets/pixel-ambiance/COMMON_*.png`);
  W is **unverified** in the rootfs, but tag count 2 (left) vs 3 (right) forces `G(310/2)=155`:
  (155,80)/(155,240)/(155,400) hit Media/Nav/Settings, while `G(110/2)=55` hits nothing. With a
  centred column: **left x 0..310, right x 490..800**, rows 0..160..320..480. Same map as BR:1363-1371
  `carousel_tile_at` (proven by r17-r19 clicks).

**1.2 Tile → SD centre → WHD → index.** WHD `x = CONTENT_X0 + sx*CONTENT_W/SD_W` (320 + sx*1280/800),
`y = sy*720/480` (BR:474-478, `tools/shell_witness.py:38-45`; `rt_viewer.map_input` = identity).
Both ratios exact → integral centres. **Trap:** the multiplier is 1280, never the 1920 frame width
(that maps (155,80)→(630,120), (645,400)→(1610,600), past the content edge).

| Tile (label) | SD | WHD | `focusableItems` idx | `app_ids`/page (BR:609-611) | click enum (DS L54,70,86,102,121,137) | App |
|---|---|---|---|---|---|---|
| Media ("Music", or "Radio" L65 DS) | (155,80) | (568,120) | 4 | 0 | `INFO_FMUX_MEDIA` | MediaApp |
| Phone | (645,80) | (1352,120) | 0 | 1 | `INFO_FMUX_PHONE` | Phone |
| Nav | (155,240) | (568,360) | 3 | 2 | `INFO_FMUX_NAV` | NavigationApp |
| Internet/"Apps" | (645,240) | (1352,360) | 2 | 3 | `INFO_FMUX_WEB` | Internet / WebBrowser |
| Settings (Climate when `prClimateButtonVisibility`, DS L81-86) | (155,400) | (568,600) | 1 | 4 | `INFO_FMUX_CONFIG` / `_CLIMATE` | SettingsApp / Climate |
| Drive | (645,400) | (1352,600) | 5 | 5 | `INFO_FMUX_DRIVE` | DriveApplication |

Focus order `MenuPopup_GeneralMenuLogic_DS.qml:141-148` = Phone, Settings, Internet, Nav, Media, Drive. The
non-DS `MenuPopup_GeneralMenuLogic.qml` (2 columns, `focusableItems` L157-166 = Media, Phone, Nav, Internet,
Settings, Drive) is **not** the rendered skin.

**1.3 Per-app data (shipped files only; "path" = object path).**

| App | Binary (`ExecStart`) | Unit | Bus name(s) | Path | Show method |
|---|---|---|---|---|---|
| Media | `/usr/bin/ovip/Media/MediaApp` | `ovip-sys-media-app.service:26` | `com.ovip.interHMI.Communication.MediaHMI` (`ROOT/usr/share/dbus-1/system-services/com.ovip.interHMI.Communication.MediaHMI.service:16`) | `/com/ovip/interHMI/Communication/MediaHMI` (`ROOT/usr/lib/ovip/AppFwk/Domains/libMediaHMIServiceAdaptor.so`) | `…MediaHMI.sltOpenMediaScreen()` (0 args); `sltRequestShowZoneMedia(i,i)` |
| Settings | `/usr/bin/ovip/Settings/SettingsApp` | `ovip-sys-hmi-settings.service:25` | `com.ovip.interHMI.Communication.SettingsHMI` | `/com/ovip/interHMI/Communication/SettingsHMI` (`libSettingsHMIServiceAdaptor.so`) | `…SettingsHMI.sltRequestShowSettingsPrimaryPanel()` |
| Drive | `/usr/bin/ovip/Vehicle/DriveApplication/DriveApplication` | `ovip-sys-veh-drive-app.service:23` | `com.ovip.hmi.DriveService` — **file** `com.ovip.interHMI.Communication.DriveHMI.service` has `Name=com.ovip.hmi.DriveService`; also `org.vehicle.drive.app`, `com.ovip.vehicle.dataservice` | **unverified** (no `/…` literal) | `com.ovip.hmi.DriveHMIService.sltShowDriveScreen(i purpose)` |
| Climate | `/usr/bin/ovip/Vehicle/ClimateApplication/ClimateApplication` | `ovip-sys-veh-climate.service:28` | owned `com.ovip.hmi.ClimateService`; interface/alias `com.ovip.hmi.ClimateHMIService`; also `org.vehicle.climate` | `/OClimateHMIService` (RE 2026-12-06) | `com.ovip.hmi.ClimateHMIService.sltShowClimateScreen(i purpose)` |
| Phone | `/usr/bin/ovip/Conn/PhoneApplication` | `ovip-sys-conn-phone-app.service:50` | app side **unverified**; QSF `org.conn.phone.app` | — | no adaptor (`libPhoneHMILib.so`) |
| Internet | `/usr/bin/ovip/Conn/InternetApplication` | `ovip-sys-conn-internet-app.service` | `com.ovip.hmi.InternetService` (`com.ovip.hmi.internet.InternetDataService.service`) | — | portal app `/usr/bin/ovip/WebBrowser/PortalBrowserApplication` |
| Radio (Media tile when radio) | `/usr/bin/ovip/Radio/RadioApp` | `ovip-sys-radio-app.service:119` | `com.ovip.interHMI.Communication.RadioHMI` (literal in binary) | `/com/ovip/interHMI/Communication/RadioHMI` | **none** → `sgnShowMainScreen` only |

Broker signal, every app: `org.ovip.uifwk.clientbroker.sgnShowMainScreen(s controlServiceApplicationId,
u commandToken)` @ `/Public/Broker` on the app's connection — XML in `ROOT/usr/lib/ovip/UIFramework/HMIMasterLib/libHMIMasterLib.so.1.0.0`,
proxy `ClientBrokerProxy::sgnShowMainScreen(QString,uint)` (`libHmiAfwkService.so.1.0.0`), app slot
`LUCHandler::sgnShowMainScreen()` (`libHMIApplicationBaseClassLib.so.1.0.0`). AppId literals in the HMI
libs: `MediaApp`, `SettingsApp`, `PhoneApplication`, `DriveApp`; Nav/Internet **unverified** → use `uint32:0`
+ the domain method. Legitimately empty without a car: Phone (BT/Telephony), Climate/Drive (vehicle data),
Media/Radio (no sources → label "Music"), Nav (TomTom `com.tomtom.*` + maps). Settings is the only
tile with no vehicle dependency.

**1.4 Wiring constraints.** (a) The click never names an app — `carouselHandler.applicationChanged(INFO_FMUX_X)`
is C++ (`libHMIInternalApplication.so.1.0.0`) and the app is shown only when the master emits
`sgnShowMainScreen` (RE-APPSHOW §1.2 step 4) → the router must do click **and** broker/domain show.
(b) `NAC_RT_NAVIGATE=1` makes a QML click drive `setFocusIndex`+`activateCurrentFocusItem` (BR:1378-1440) and,
with `NAC_RT_PAYLOAD_MENU=1` (`interactive_mode`), a drawn "EMULATOR PAGE" (BR:1115-1162) → require
`NAC_RT_NAVIGATE=0 NAC_RT_PAYLOAD_MENU=0` on the combined HMI. (c) The capture gate `BR:1780-1795` drops
every app swap if the child inherits `NAC_RT_CAROUSEL_TEST=1` (no registered carousel window in an app) —
the r19 cause (COMBINED-AUDIT §1-2, `evidence/r19/console-final.log:804-866`); RS:377-388 still launches
apps with inherit-all `env K=V`. The combined HMI's `OVIP_UIFWK_WELCOME_ANIMATION=1` (RS:346) likewise makes
the welcome window win the gate if it renders.

## 2. Step 5 — host lane prerequisite (read only here)
`tools/run_visible_emu.py` `--mode` must accept `combined` (STATUS §H.5, BOOT-LANE §5); ports come from
`tools/nac_multistream.py:177-212` (`hmi`, app n = base+n-1). Invocation matching this design
(`len(NAC_RT_APPS) == len(NAC_RT_PORTS)-1`, BOOT-LANE §5):
```sh
NAC_RT_HMI_PORT=5556 NAC_RT_APP_PORT_BASE=5557 \
NAC_RT_APPS=/usr/bin/ovip/Media/MediaApp,/usr/bin/ovip/Nav/NavigationApp,/usr/bin/ovip/Settings/SettingsApp,\
/usr/bin/ovip/Conn/PhoneApplication,/usr/bin/ovip/Conn/InternetApplication,\
/usr/bin/ovip/Vehicle/DriveApplication/DriveApplication \
./tools/run_visible_emu.py --mode combined --ports 5556-5562 \
  --stream-names 5556=hmi,5557=media,5558=nav,5559=settings,5560=phone,5561=apps,5562=drive
```

## 3. Guest `emulator-rt/guest/nac-tile-apps.sh` (`/bin/sh`, busybox; `sh -n` verified)
`nac-tile-apps.sh start|show <tile>` = launch if absent → wait for owner → show. `kill|stopall|list`.
Resident budget 2 + eviction; per-tile log; one-shot lock. Busybox `env` has no `-u`, so inherited HMI
knobs are cleared with `VAR=0` (every BR reader treats `0` as off, COMBINED-AUDIT §2.1).

```sh
#!/bin/sh
# nac-tile-apps.sh start|show <tile> | kill|stopall|list   tile: media nav settings phone apps drive
NAC_BUS=${nac_bus_addr:-${DBUS_SYSTEM_BUS_ADDRESS:-unix:path=/run/dbus/system_bus_socket}}
work=/tmp/nac-tile-apps; reg=$work/registry; mkdir -p "$work"
MAX_APPS=${NAC_TILE_MAX_APPS:-2}; WAIT_SECS=${NAC_TILE_WAIT_SECS:-240}
PORTS='5557 media /usr/bin/ovip/Media/MediaApp
5558 nav /usr/bin/ovip/Nav/NavigationApp
5559 settings /usr/bin/ovip/Settings/SettingsApp
5560 phone /usr/bin/ovip/Conn/PhoneApplication
5561 apps /usr/bin/ovip/Conn/InternetApplication
5562 drive /usr/bin/ovip/Vehicle/DriveApplication/DriveApplication'
# app-lane env (RS:283-291 unit env + RS:286 SW display env) + explicit HMI-knob clears
app_env() {   # port binary...
    /bin/busybox env -i PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root XDG_RUNTIME_DIR=/tmp \
        QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1 \
        QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework \
        QT_QPA_PLATFORM=minimalegl QSG_RENDER_LOOP=basic OVIP_UIFWK_WELCOME_ANIMATION=0 \
        OVIP_UIFWK_DUMP_QML_TREE=1 DBUS_SYSTEM_BUS_ADDRESS="$NAC_BUS" \
        DBUS_SESSION_BUS_ADDRESS="$NAC_BUS" NAC_RT_DBUS_TRACE=0 \
        NAC_RT_STREAM=10.0.2.2:"$1" NAC_RT_W=${NAC_RT_W:-1920} NAC_RT_H=${NAC_RT_H:-720} \
        NAC_RT_SCREEN=all NAC_RT_SCREEN_DEBUG=0 NAC_QT_NATIVE_INTERFACE_FALLBACK=1 \
        NAC_RT_PEUGEOT_WELCOME=0 NAC_RT_CAROUSEL_TEST=0 NAC_RT_CAROUSEL_KEEP_OPEN=0 \
        NAC_RT_SUPPRESS_ONOFF=0 NAC_RT_TRACE_HMI=0 NAC_RT_PAYLOAD_MENU=0 NAC_RT_NAVIGATE=0 \
        NAC_RT_WHDSHELL=0 NAC_RT_COMPOSE=0 NAC_RT_STATUSBAR_SHOW=0 NAC_RT_WM_PLACE=0 \
        NAC_RT_PAYLOAD_RESTART=0 NAC_RT_EPOCH=0 \
        LD_LIBRARY_PATH=/tmp/nac-mesa-client LIBGL_DRIVERS_PATH=/tmp/nac/mesa/dri \
        EGL_PLATFORM=x11 DISPLAY=:0 LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=softpipe \
        LD_PRELOAD=/tmp/nac/libNacStreamBridge.so "$2" -platform minimalegl; }
field() { echo "$PORTS" | /usr/bin/awk -v t="$1" -v c="$2" '$2==t{print $c}'; }      # 1 port 2 tile 3 bin
app_pid() { p=$(/bin/busybox pidof "${1##*/}"); echo "${p%% *}"; }
wait_bus() { i=0; while [ "$i" -lt "$2" ]; do
        dbus-send --system --print-reply --reply-timeout=1000 --dest=org.freedesktop.DBus \
            /org/freedesktop/DBus org.freedesktop.DBus.NameHasOwner "string:$1" 2>/dev/null \
            | grep -q 'boolean true' && return 0; i=$((i+1)); sleep 1; done; return 1; }
evict_one() {  # LRU kill; never the tile being started
    victim=$(/usr/bin/awk -v new="${1##*/}" '$2!=new{v=$2} END{print v}' "$reg")
    kill "$(app_pid "$(field "$victim" 3)")" 2>/dev/null
    /usr/bin/awk -v v="$victim" '$1!=v' "$reg" >"$reg.new" && mv "$reg.new" "$reg"
    echo "NAC_TILE_APP_EVICT tile=$victim"; }
start_one() {  # tile
    bin=$(field "$1" 3); port=$(field "$1" 1)
    [ -x "$bin" ] || { echo "NAC_TILE_APP_START_FAIL tile=$1 reason=no_binary"; return 1; }
    [ -n "$(app_pid "$bin")" ] && return 0
    [ "$(/usr/bin/awk 'END{print NR}' "$reg")" -ge "$MAX_APPS" ] && evict_one "$1"
    echo "NAC_TILE_APP_LAUNCH tile=$1 app=$bin port=$port"; echo "$1" >>"$reg"
    app_env "$port" "$bin" >"$work/$1.log" 2>&1 & echo $! >"$work/$1.pid"; }
wait_owner() { wait_bus "$1" "$WAIT_SECS" || { echo "NAC_TILE_APP_TIMEOUT tile=$2 bus=$1"; return 1; }
               echo "NAC_TILE_APP_READY tile=$2 bus=$1"; }
show_broker() { dbus-send --system --dest="$1" --type=signal /Public/Broker \
                    org.ovip.uifwk.clientbroker.sgnShowMainScreen "string:$2" uint32:0; }
show_domain() { dbus-send --system --print-reply --reply-timeout=5000 --dest="$1" "$2" "$3"; }
NB=com.ovip.interHMI.Communication
case "$1" in
start|show) t=$2; [ -n "$(field "$t" 1)" ] || { echo "NAC_TILE_APP_UNKNOWN tile=$t"; exit 2; }
    if [ "$1" = start ]; then ( flock 9; start_one "$t" ) 9>"$work/.lock"; fi
    case "$t" in
    media)    wait_owner $NB.MediaHMI media && show_domain $NB.MediaHMI \
                  /com/ovip/interHMI/Communication/MediaHMI $NB.MediaHMI.sltOpenMediaScreen ;;
    settings) wait_owner $NB.SettingsHMI settings && show_domain $NB.SettingsHMI \
                  /com/ovip/interHMI/Communication/SettingsHMI $NB.SettingsHMI.sltRequestShowSettingsPrimaryPanel ;;
    drive)    wait_owner com.ovip.hmi.DriveService drive && show_broker com.ovip.hmi.DriveService DriveApp ;;
    phone)    show_broker org.conn.phone.app PhoneApplication ;;
    apps)     show_broker com.ovip.hmi.InternetService InternetApplication ;;
    nav)      show_broker org.ovip.NavigationApplicationService.INavigation NavigationApp ;;
    esac; echo "NAC_TILE_APP_SHOW_SENT tile=$t" ;;
kill) kill "$(app_pid "$(field "$2" 3)")" 2>/dev/null
      /usr/bin/awk -v v="$2" '$1!=v' "$reg" >"$reg.new" && mv "$reg.new" "$reg"
      echo "NAC_TILE_APP_KILLED tile=$2" ;;
stopall) for p in "$work"/*.pid; do kill "$(cat "$p")" 2>/dev/null; done; : >"$reg"
         echo NAC_TILE_APPS_STOPPED ;;
list) echo NAC_TILE_APPS_REG; cat "$reg" ;;
esac
```

Markers: `NAC_TILE_APP_{LAUNCH,START_FAIL,READY,TIMEOUT,EVICT,SHOW_SENT,KILLED,UNKNOWN}`,
`NAC_TILE_APPS_STOPPED`, `NAC_TILE_APPS_REG`. Registry = tile names only (pid via `pidof`, so no stale
pids). Logs `$work/<tile>.log`, pid `$work/<tile>.pid`, lock `$work/.lock`.
**Child reaping:** a child that exits while the wrapper lives stays a zombie and `pidof` still lists it
(busybox `ash` has no reap builtin) → guards can miss a dead app; `NAC_TILE_APP_TIMEOUT` after 240 s is the
signal, and a `combined`-lane restart must `stopall` first. Never add a blanket `wait` (blocks clicks).
**`rt-start.sh` call site (not owned here):** in the HMI line (RS:346-360) force `NAC_RT_NAVIGATE=0
NAC_RT_PAYLOAD_MENU=0` (r19's `-append` set them), and when `NAC_RT_APPS=auto` replace the app loop
(RS:373-392) with one `nac-tile-apps.sh start <tile>` in table order; otherwise leave it.

## 4. Host `tools/nac_tile_router.py` (pure Python, no QEMU; `run_self_test()` passes)
```python
SD_W, SD_H = 800, 480
CONTENT_X0, WHD_W, WHD_H = 320, 1920, 720
CONTENT_W = WHD_W - 2 * CONTENT_X0                 # 1280 — NOT the frame width
LEFT_COL, RIGHT_COL, ROWS = (0, 310), (490, 800), (0, 160, 320, 480)   # DS anchors
SD_HOME = {"media": (155, 80), "nav": (155, 240), "settings": (155, 400),
           "phone": (645, 80), "apps": (645, 240), "drive": (645, 400)}
PORTS = {"media": 5557, "nav": 5558, "settings": 5559, "phone": 5560, "apps": 5561, "drive": 5562}
APPS = {"media": "MediaApp", "nav": "NavigationApp", "settings": "SettingsApp",
        "phone": "PhoneApplication", "apps": "InternetApplication", "drive": "DriveApplication"}
FOCUS_IDX = {"media": 4, "phone": 0, "nav": 3, "apps": 2, "settings": 1, "drive": 5}

def sd_to_whd(sx, sy):                 # exact integer form of 320+sx*1280/800, sy*720/480
    return (CONTENT_X0 + sx * CONTENT_W // SD_W, sy * WHD_H // SD_H)

def whd_center(tile): return sd_to_whd(*SD_HOME[tile])

def tile_at_whd(x, y):                 # exact integer hit test, no float (boundaries are integers)
    cx, cy = x - CONTENT_X0, y         # rt_viewer.map_input clamps to the frame first
    if not (0 <= cx < CONTENT_W and 0 <= cy < WHD_H): return None
    col = "L" if cx * SD_W < LEFT_COL[1] * CONTENT_W else \
          "R" if cx * SD_W >= RIGHT_COL[0] * CONTENT_W else None
    row = 0 if cy * SD_H < ROWS[1] * WHD_H else 1 if cy * SD_H < ROWS[2] * WHD_H else 2
    return {("L", 0): "media", ("R", 0): "phone", ("L", 1): "nav",
            ("L", 2): "settings", ("R", 1): "apps", ("R", 2): "drive"}.get((col, row))

def route(server, tile):               # ViewerServer API: rt_viewer.py:395 set_focus, :638 burst
    server.queue_click_burst(*whd_center(tile))    # x-zone routes it to the HMI stream (:551-571)
    app_name = "app%d" % (PORTS[tile] - 5557)      # nac_multistream naming; --stream-names: media/nav/…
    for name in (APPS[tile], tile, app_name):
        if name in getattr(server, "streams", ()):
            return server.set_focus(name)
    return server.set_focus(app_name)              # unknown name = no focus, centre stays HMI

def run_self_test():
    def ok(c, m):
        if not c: raise AssertionError(m)
    ok(sd_to_whd(155, 80) == (568, 120) and sd_to_whd(645, 400) == (1352, 600), "formula")
    for t, (sx, sy) in SD_HOME.items():
        wx, wy = whd_center(t)
        ok(tile_at_whd(wx, wy) == t, "centre %s" % t)
        ok(tile_at_whd(wx - 20, wy) == t and tile_at_whd(wx + 20, wy) == t, "inside %s" % t)
        ok(320 <= wx < 1600, "content x %s" % t)
    ok(tile_at_whd(120, 360) is None and tile_at_whd(1800, 120) is None, "sidebars")
    ok(tile_at_whd(960, 360) is None and tile_at_whd(816, 120) is None, "dead column 816..1103")
    ok(tile_at_whd(815, 120) == "media" and tile_at_whd(1104, 120) == "phone", "column edges")
    ok(sorted(PORTS.values()) == list(range(5557, 5563)), "ports 5557..5562")
    ok(len({PORTS[t] - 5557 for t in SD_HOME}) == 6, "unique appN")
    ok(set(FOCUS_IDX) == set(SD_HOME) == set(APPS), "maps aligned")
    ok(SD_HOME["media"] == (155, 80) and SD_HOME["drive"] == (645, 400), "witness points")
    return True                                    # `python3 tools/nac_tile_router.py` exits 0/1
```
`(1352,120)` = Phone even when the tile shows the AA/CarPlay icon (DS L109-120, cosmetic only).
Tiles are non-contiguous: the centre strip (SD 310..490 → WHD 816..1103) returns `None`.

## 5. Open questions / risks
**Unverified:** Pixel `General_Menu_*` bitmap size (hence the 310/490 split); Drive/Climate object paths and
Drive/Climate broker appIds; Phone/Internet/Nav own bus names (`ConnectToBus` strings survive only in the
HMI libs, single letters optimised away) and Nav/Internet appIds; whether the domain method reaches the app
after dbus-activation name mapping (mitigated by sending broker first); whether MediaApp's frame is its main
QML (r18 reached `sltInitializationDone` + a non-black frame, `evidence/r18/app-live.png` 10 395 px — not
proven to be the media screen).
**Risks:** rendering without car data (only Media + Settings likely; Nav/Phone/Internet/Drive/Climate may
show empty pages or exit — launching six is not a rendering claim); RAM (1920×720 RGB24 = 4.15 MB/frame,
one pbuffer + `calloc(w*h,4)` per swap, BR:251-261/1765; 6 apps ≈ 25 MB pbuffers + 30-60 MB QML each →
cap 2); bus-name collisions: none between the six tiles, but `NAC_RT_STATUSBAR_SHOW=1` starts a second
`SettingsApp -platform offscreen` (HS:200-201) that loses `…SettingsHMI`; `INTERNET` vs `WEB` are different
apps (`InternetApplication` vs `PortalBrowserApplication`); with `NAC_RT_AEC_DEBUG=1` the debug service owns
`com.ovip.afw.ApplicationExecutionControl` (HS:223-233) so AFW `startApplication` cannot launch — direct
exec is required; Radio/Nav/Phone service stacks (`com.conti.radio.*`, `com.tomtom.*`, `org.genivi.navigationcore.*`,
BT/Telephony) are not started by `hmi-start.sh` at all; `dbus-send` shows success only via
`NAC_TILE_APP_SHOW_SENT` + `NAC_RT_STREAM_CONNECTED`, never by a reply.
