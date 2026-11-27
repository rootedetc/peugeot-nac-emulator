# COMBINED-LANE-FIX — r20: app frames + fontconfig isolation

Status: **implemented 2026-11-24; boot proof pending** (`evidence/r20/`).
Scope: `emulator-rt/guest/rt-start.sh` (combined branch), new
`emulator-rt/guest-src/font_prewarm.c`, `emulator-rt/guest-src/nac_stream_bridge.c`
(capture-skip marker + idle input heartbeat), `emulator-rt/guest-src/nac_regreply.c`
(log filter), `tools/nac_multistream.py` (full-frame app crop).

## 1. Why r19 lost both streams (BLOCKER 2) — CONFIRMED

r19 exported `NAC_RT_PEUGEOT_WELCOME=1` and `NAC_RT_CAROUSEL_TEST=1` globally
in the QEMU `-append` env. The app child is started with `busybox env …`, which
**adds** variables to the inherited environment, so MediaApp inherited both.

In the bridge (`nac_stream_bridge.c`):

```c
int capture_this_window = hmi_carousel_test_enabled() ?
    ((hmi_carousel_window && hmi_last_rendered == hmi_carousel_window) ||
     (!hmi_carousel_window && hmi_welcome_window && ...)) :
    (!hmi_welcome_capture_enabled() || ...);
...
if (!capture_this_window) { free(pixels); return; }
```

`hmi_carousel_window` / `hmi_welcome_window` are process statics filled only by
the HMI's `registerScreen` (`HMI_2115` / `WELCOME`) and `WINDOW_ATTACH`; an app
process never sets them. Result: every app frame was dropped **before**
`send_frame_packet()` → `stream_connect()`, so there was no
`NAC_RT_STREAM_CONNECTED` even though MediaApp performed 3 real GL swaps.
This was proven independently by `notes/COMBINED-AUDIT.md` §1.

**Fix:** app children explicitly clear every HMI-only knob
(`NAC_RT_PEUGEOT_WELCOME=0`, `NAC_RT_CAROUSEL_TEST=0`, `NAC_RT_CAROUSEL_KEEP_OPEN=0`,
`NAC_RT_TRACE_HMI=0`, `NAC_RT_SUPPRESS_ONOFF=0`, `NAC_RT_WELCOME_TEST=0`,
guest script/compose/shell/nav/statusbar/wm/epoch = 0). They keep `NAC_RT_W/H`,
`NAC_RT_SCREEN=all`, `NAC_RT_STREAM`, the Qt/QML/DBus/LD_PRELOAD env and the
`software_display` Mesa env. A one-shot `NAC_RT_CAPTURE_SKIP …` marker now
records the gate inputs if a future lane drops frames again.

## 2. Why the HMI aborted in fontconfig (BLOCKER 1)

The HMI's **first** `FcConfigBuildFonts` was triggered lazily by a QML binding
that constructs a `QFont` (r19 stack: `FcFreeTypeQueryFace` →
`FcConfigBuildFonts` → `QGuiApplication::font` → `QFont::QFont` →
`QQmlPropertyPrivate::write`), and it coincided with MediaApp's own Qt/fontconfig
first-run. The standalone HMI lane never aborts. Fonts: `etc/fonts/fonts.conf`
points at `/usr/share/fonts` (a symlink to a populated `/usr/lib/fonts`, 27
faces), with shared cachedirs `/var/lib/fontconfig`, `$XDG_CACHE_HOME/fontconfig`
and `~/.fontconfig`, and a 30 s rescan; `XDG_CACHE_HOME` was set nowhere.

**Fixes, all RAM/process-local:**
1. **F0 serialisation** — after launching the HMI, the combined branch waits
   (bounded, `NAC_RT_COMBINED_HMI_WAIT`, default 240 s) for the HMI's first
   `NAC_RT_HOOK_eglSwapBuffers` before starting any app child. Marker:
   `NAC_RT_COMBINED_HMI_READY=<0|1> first_swap_wait=<n>s`.
2. **Font prewarm** — new `font-prewarm` helper (`font_prewarm.c`, built by
   `prepare_qt_helper`) runs once before the HMI: it constructs a throwaway
   `QGuiApplication` + `QFont` (the exact call that crashed), building the
   shared fontconfig cache in isolation. It draws nothing, owns no bus name.
   Marker: `NAC_RT_FONT_PREWARM_OK` / `NAC_RT_FONT_PREWARM_RC=<n>`.
3. **Per-process `XDG_CACHE_HOME`** for Qt's private caches
   (`/tmp/nac-qtcache/{hmi,apps/N}`). `/var/lib/fontconfig` remains the shared,
   prewarmed fontconfig cache.

If the abort persists, the next step is full per-process fontconfig state
(`FONTCONFIG_FILE` with a copied `fonts.conf` whose `<cachedir>` is private,
`FONTCONFIG_PATH` for `conf.d`); see `notes/COMBINED-AUDIT.md` §3 (F1).

## 3. Idle input heartbeat

The stock app QML is static after its first render (r18: 3 swaps, then idle), so
swap-only NACI delivery would leave clicks inside a real app screen queued
forever. `QCoreApplication::sendPostedEvents` (already interposed for the nav
driver) now also drains the NACI queue on the GUI thread, with a reentrancy
guard. Interactive script-page mode is unchanged (it still acts on the socket
thread). No new Qt symbol interposition; the existing, verified hook is reused.

### 3b. COMPOSE / STATUSBAR are no longer script-page-only

r19 and the first r20 boot set `NAC_RT_COMPOSE=1`/`NAC_RT_STATUSBAR_SHOW=1`
without the script page. The bridge used to gate both on `interactive_mode`
(which only `NAC_RT_PAYLOAD_MENU>=1` sets), so the HMI silently streamed only
the capture-gated carousel/welcome window: no sidebars, no composed frames, and
the first `NAC_RT_CAPTURE_SKIP carousel_test=1 … rendered=(nil)` proved it. In
r20 `compose_mode` and `statbar_show_mode` now depend only on their own env
flags; the existing interactive lanes are unchanged (`PAYLOAD_MENU` still sets
`interactive_mode`, which keeps the guest script/shell input paths). This lets the
combined lane run the real stock mouse path with guest scripts off.

### 3c. r20: first composed frame, real app in the centre, and the stock status-line group plugin crash

r20 (evidence/r20) proved the two r19 blockers fixed:
`NAC_FONT_PREWARM_OK`, `NAC_RT_COMBINED_HMI_READY=1 first_swap_wait=24s`,
`NAC_RT_STREAM_CONNECTED=10.0.2.2:5555` and `:5556`. The app frame in
`evidence/r20/03-app-open.png` is the real Media screen placed in the WHD centre
(10,712 non-black pixels; OPTIONS at x≈400, SOURCES at x≈1485 after the
`center_region` fix).

But the HMI then died: `SIGSEGV` in
`InternetHMIGroupPlugin::initialize+0xcd8` ← `GroupProviderApi::loadPlugins`
(`libInternalAppApi.so`). Disassembly shows the plugin checks
`this+0x18` (a successful `SystemConfigurationService` interface lookup,
`bustype=local`, `/usr/share/ovip/AppFwk/Ssw/Diag/SystemConfigurationService.xml`);
when the lookup fails it takes a failure path that dereferences a null member.
The diagnostic stack has no car configuration/SSW backend, so the group plugins
are not usable. **Fix:** `hmi-start.sh` stages a RAM-only filtered view of
`/usr/lib/ovip/GroupsPlugins` (bind mount) containing only the stock
`libInternalApplicationGroupPlugin.so` (the real time/temperature group QML)
and `libGroupsPluginInterface.so`; the other plugins (internet, radio, phone,
climate, mirrorlink, nav, connection manager) belong to services the emulator
does not have. Marker: `NAC_RT_GROUP_PLUGINS=internal-only (tmpfs bind, real
files)`. `NAC_RT_GROUP_PLUGINS=all` restores the stock directory (and the known
crash). No pixels are drawn by the emulator.


### 3d. r21: the combined branch skipped the stock visual asset staging

r21 proved the group-plugin filter works (`NAC_RT_GROUP_PLUGINS=internal-only`,
no SIGSEGV) and produced a real carousel (`evidence/r21/01-whd-carousel.png`:
Music/Phone/Navigation/Applications/Settings/Vehicle) plus the real Media screen
in the centre (`03-app-open.png`, 10,712 px). But both sidebar strips were
black. Root cause: the `combined)` case ends with `exit 0`, so the visual asset
staging that lives *after* the case never ran in that lane:
`tar ./opt`, the Peugeot welcome bind, the Pixel ambiance assets and — most
importantly — the **Pixel_hd status-bar art**
(`NAC_RT_WHD_ASSETS_STAGED`). The stock status-bar QML then has no
`image://ambiance/FOND_trame_whd` source and renders black.

Fix: the staging is now the shared `stage_hmi_visual_assets()` function in
`rt-start.sh`, called by the default HMI lane and by the combined branch before
the HMI launch. Also removed an older workaround in the default flow that
**moved** `libInternetHMIGroupPlugin.so*` out of `/usr/lib/ovip/GroupsPlugins`
(a write outside the allowed tmpfs/overlay paths); the RAM-only tmpfs bind in
`hmi-start.sh` replaces it.

r22 then produced the full goal frame (`evidence/r22/03-app-open.png`):
real WHD sidebars (335,891 non-black pixels in the two 320-px strips) plus the
real Media QML in the centre (10,712 px). Console markers:

```
NAC_RT_WHD_ASSETS_STAGED=12
NAC_RT_STATUSBAR_ATTACH side=LW class=LWHDScreenUILogicZ5_QMLTYPE_7 …
NAC_RT_STATUSBAR_ATTACH side=RW class=RWHDScreenUILogicZ5_QMLTYPE_16 …
NAC_RT_STATUSBAR_SHOW_REQUEST side=LW … call=1 side=RW … call=1 manager=…
NAC_RT_STREAM_CONNECTED=10.0.2.2:5555
NAC_RT_STREAM_CONNECTED=10.0.2.2:5556
NAC_RT_INJECT type=0/1/2 … x=568 y=120   (Media tile, real Qt mouse)
NAC_RT_INJECT type=0/1/2 … x=110 y=675   (inside the real Media app)
```
Both processes were alive at the end (`ps`: HMIInternalApplication, MediaApp).
The harness printed `pass=False` only because its `no_abort` test matched the
word "Aborted" inside the *echoed grep command*; the fixed check looks only at
the dumped log sections. (The HMI tile click hit `NAC_RT_INJECT_STALE … via=focus`
in that boot because the stock carousel window was transiently not in
`topLevelWindows`; the raw touch was still delivered, and the host tile router
does not depend on that cache.)

r24 is the **end-to-end tile-router proof** (`evidence/r24/02-media-open.png`):
the HMI starts alone (`NAC_RT_COMBINED_APPS_ONDEMAND=1`,
`NAC_RT_COMBINED_APPS_COUNT=0`), a real NACI click on the Music tile writes
`nac-tile-apps.sh start media` via the host router, and the **shipped
`MediaApp` is started on demand**:

```
NAC_TILE_ROUTER_QUEUED tile=media seq=1
NAC_TILE_APP_LAUNCH tile=media pid=2581 port=5556 bin=/usr/bin/ovip/Media/MediaApp
NAC_TILE_APP_BROKER bus=com.ovip.interHMI.Communication.MediaHMI appid=MediaApp
NAC_TILE_APP_DOMAIN … sltOpenMediaScreen
NAC_TILE_APP_SHOW_SENT tile=media
NAC_RT_STREAM_CONNECTED=10.0.2.2:5556
```

The captured frame has the real sidebars and the real Media QML in the centre;
a subsequent sidebar click logs `NAC_TILE_HOME via=sidebar` and the focus is
back on `hmi`. `T21 DONE pass=True` (all criteria). The app's stream reconnected
twice under the viewer's Python compositing load (`NAC_RT_STREAM_LOST` →
`NAC_RT_STREAM_CONNECTED`); the bridge's reconnect resends the whole frame, so
the evidence frame is intact. This is the same code path `./run-real.sh` uses.


## 4. AEC debug log flood

`nac_regreply.c::log_message` no longer prints `getRegisteredApplications`
(the AFW clients poll it constantly). `REGREPLY SENT`, `REGREPLY_MATCH` and
`REGREPLY_TICK` are unchanged; `NAC_REGREPLY_LOG_ALL=1` restores every line.

## 5. Host viewer: full-frame app crop

`nac_multistream.py::center_region` now crops a 1920×720 app stream from
`x=0..1280` (its real content, evidence/r18) and places it at `[320,1600)`,
instead of cropping `[320,1600)`. Click routing is unchanged: a centre click is
sent to the app as `lx = px - 320`. Self-test now distinguishes the two rules
(50 assertions).

## 6. Expected r20 markers

```
NAC_RT_FONT_PREWARM_OK
NAC_RT_COMBINED_HMI_PID=…
NAC_RT_COMBINED_HMI_READY=1 first_swap_wait=…s
NAC_RT_COMBINED_PORTS hmi=5555 app_base=5556
NAC_RT_COMBINED_APP_ENV n=1 peugeot_welcome=0 carousel_test=0 …
NAC_RT_STREAM_CONNECTED=10.0.2.2:5555   (HMI)
NAC_RT_STREAM_CONNECTED=10.0.2.2:5556   (MediaApp)
NAC_RT_STATUSBAR_REGISTER side=LW/RW …
```
and **no** `Aborted`, no `NAC_RT_CAPTURE_SKIP carousel_test=1`.

## 7. Honest limits

- The AEC registration service remains the documented DEBUG stand-in in this
  lane (`NAC_RT_AEC_DEBUG=1`); all UI pixels are the stock binaries'.
- The host viewer's centre placement is the missing winston compositor's job;
  it is host-side compositing of real pixels, not emulator-drawn UI.
- Nothing here is vehicle-tested / installable (`vehicle_tested=false`,
  `installable=false`).
