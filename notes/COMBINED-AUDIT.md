# COMBINED-AUDIT — r19 `combined` lane: lost app stream + HMI fontconfig abort

Read-only audit of `rt-start.sh` (combined branch), `software-display.sh`,
`hmi-start.sh`, `guest-src/nac_stream_bridge.c` (BR),
`guest-src/nac_hmi_trace.h` (TR), `evidence/r19/console-final.log` (CFL),
the ubifs `etc/fonts`, `tools/rt_viewer.py`, `tools/run_visible_emu.py`.
RS = the launch blocks in `rt-start.sh`. No QEMU run; only this file written.

## 0. Facts (line-cited)

- Mode env arrives via the QEMU `-append` global env: `NAC_RT_MODE=combined
  NAC_RT_TRACE_HMI=1 NAC_RT_PEUGEOT_WELCOME=1 NAC_RT_CAROUSEL_TEST=1
  NAC_RT_CAROUSEL_KEEP_OPEN=1 NAC_RT_SUPPRESS_ONOFF=1 NAC_RT_STATUSBAR_SHOW=1
  NAC_RT_COMPOSE=1 NAC_RT_APPS=… NAC_RT_HMI_PORT=5555 NAC_RT_APP_PORT_BASE=5556`
  (CFL:372-379).
- App child env in-guest: `PID=2381 ¦ QT_QPA_PLATFORM=minimalegl ¦
  NAC_RT_PORT=5555 ¦ NAC_RT_STREAM=10.0.2.2:5556` (CFL:853-860).
- MediaApp: PBUFFER 1920x720, 3 swaps, `glerror_after_read=0x0`
  (CFL:804, 806-866); **no `NAC_RT_STREAM_CONNECTED`** (grep empty).
- HMI: PBUFFER (CFL:715-718), registered STATUSBAR_LEFT/RIGHT, HMI_2115,
  ForgeOfMobScreen, StandByScreen (CFL:728-750), then abort
  `FcConfigSubstituteWithPat -> FcConfigBuildFonts -> FcFreeTypeQueryFace` …
  `font -> …SourceLoaded` (CFL:626-652, 715-750); no `eglSwapBuffers` hook.
- Forged AEC reply service owns the AEC name in this lane (CFL:424-425).

## 1. Path to `send_frame_packet()` — hypothesis **CONFIRMED**

`eglSwapBuffers` (BR:2126; knobs read once at BR:2132-2148) calls
`stream_frame(display, surface)` unconditionally (BR:2193) → presented-surface
check BR:1718 → `glReadPixels` BR:1768 → gate BR:1780:

```c
int capture_this_window = hmi_carousel_test_enabled() ?
    ((hmi_carousel_window && hmi_last_rendered == hmi_carousel_window) ||
     (!hmi_carousel_window && hmi_welcome_window && hmi_last_rendered == hmi_welcome_window)) :
    (!hmi_welcome_capture_enabled() || (hmi_welcome_window && hmi_last_rendered == hmi_welcome_window));
...
if (!capture_this_window) { free(pixels); return; }   /* BR:1795 */
```
Both predicates read the env per call and are true only for `"1"` (TR:3-16:
`NAC_RT_CAROUSEL_TEST`, `NAC_RT_PEUGEOT_WELCOME`). `hmi_carousel_window` /
`hmi_welcome_window` are process statics (TR:18) assigned only in
`WINDOW_ATTACH` when `registerScreen` already saw `HMI_2115` (TR:267-282,
556-568) — HMI-only. `hmi_last_rendered` *is* set in the app (TR:480).

So in the app child the carousel branch is taken, both windows are NULL →
`capture_this_window=0` → return **before** `present_factory` (BR:865), hence
before `send_frame_packet` (BR:871, which would call
`stream_sock = stream_connect()` at BR:361). `stream_connect` prints
`NAC_RT_STREAM_CONNECTED` only on success (BR:293), and `send_frame_packet`
returns silently (BR:362) — the missing marker needs no TCP explanation.

Verdict: **correct** — `busybox env …` (RS:377-388) only *adds* variables, so
the global `=1` knobs (CFL:372-379) are the decisive gate inputs. Gap (not the
cause): with `NAC_RT_CAROUSEL_TEST=1` the carousel branch replaces the welcome
branch (`openCarousel()` only at +5 s, TR:488-496); r19 logged no
`carousel_capture_window`.

## 2. Env the app child must set/clear

| Var | Effect | App |
|---|---|---|
| `NAC_RT_CAROUSEL_TEST` | capture gate (BR:1780-83), `openCarousel()` (TR:488-96), QML input probes (TR:677, 696-778), keep-open (TR:799) | **0/absent** |
| `NAC_RT_PEUGEOT_WELCOME` | other gate input (BR:1783), welcome capture (TR:556-59) | **0/absent** |
| `NAC_RT_TRACE_HMI` | verbose trace + `log_screen_info` (TR:3-6, 484-486) | 0 |
| `NAC_RT_CAROUSEL_KEEP_OPEN` / `NAC_RT_SUPPRESS_ONOFF` / `NAC_RT_WELCOME_TEST` | hide denial (TR:799), ONOFF popup (TR:336), `openWelcomePanel` (TR:866) | 0 |
| `NAC_RT_PAYLOAD_MENU`/`NAC_RT_NAVIGATE`/`NAC_RT_WHDSHELL`/`NAC_RT_STATUSBAR_SHOW`/`NAC_RT_COMPOSE`/`NAC_RT_WM_PLACE`/`NAC_RT_PAYLOAD_RESTART` | `menu_level`,`interactive_mode`,`shell_mode`,`statbar_show_mode`,`compose_mode` (BR:2132-48), nav (BR:1277) | 0 (HMI-only on RS:351-360) |
| `NAC_RT_EPOCH` / `NAC_RT_SCREEN_DEBUG` | clock step (BR:2154-69), screen dumps (BR:184-240) | HMI only / 0 (RS:385) |
| `NAC_RT_SCREEN`/`NAC_RT_W`/`NAC_RT_H` | sizing (BR:176-177; `nac_rt_resolution.h:55-83`) | `all` + W/H (RS:384-85) |
| `NAC_AFW_INIT*` | framework ctor gating (`nac_afw_init.c:204,300`) | absent |
| `HOME`, `XDG_RUNTIME_DIR`, Qt/QML/DBus/`LD_PRELOAD` vars | as in the working `app` lane RS:272-283 | keep |

Fix — the app never needs the inherited global env (replaces RS:377-388):
```sh
software_display /bin/busybox env -i \
    PATH=/bin:/sbin:/usr/bin:/usr/sbin HOME=/home/root XDG_RUNTIME_DIR=/tmp \
    QT_QPA_PLATFORM=minimalegl QSG_RENDER_LOOP=basic \
    OVIP_UIFWK_WELCOME_ANIMATION=0 OVIP_UIFWK_DUMP_QML_TREE=1 \
    QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1 \
    QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework \
    DBUS_SYSTEM_BUS_ADDRESS="$nac_bus" DBUS_SESSION_BUS_ADDRESS="$nac_bus" \
    NAC_QT_NATIVE_INTERFACE_FALLBACK=1 LD_PRELOAD=/tmp/nac/libNacStreamBridge.so \
    NAC_RT_STREAM=10.0.2.2:$app_port NAC_RT_W=$NAC_RT_W NAC_RT_H=$NAC_RT_H \
    NAC_RT_SCREEN=all NAC_RT_DBUS_TRACE=${NAC_RT_DBUS_TRACE:-0} \
    "$app_path" -platform minimalegl >"/tmp/nac-combined-app-$n.log" 2>&1 &
```
Minimum if `env -i` is not adopted: add `NAC_RT_CAROUSEL_TEST=0
NAC_RT_PEUGEOT_WELCOME=0` to that line.
Other gates checked, not responsible: `screen_mode` (HMI page only, BR:334,
1816), `compose_mode`/`shell_mode` (false without `NAC_RT_PAYLOAD_MENU`,
BR:2141), `stream_lock` (BR:353-357; not on the drop path, though its 3 s
`SO_SNDTIMEO` BR:290 can stall the HMI GUI), `BR:1718/1720/1729` (fine,
CFL:806), and `NAC_RT_NO_INPUT` (BR:2180: input thread only, **never** a send
gate). Viewers bind every port (`rt_viewer.py:202-251`;
`run_visible_emu.py:83-90`), matching CFL:501.

## 3. Blocker A — first `FcConfigBuildFonts` abort

Bottom-up (CFL:626-652): QML property write → `QVariant::convert(int)` →
`QFont()` → `QGuiApplication::font()` triggers the **lazy** per-process font
build; `QFontconfigDatabase::defaultFont()` runs it exactly once. Above
`QQmlComponent::create` the frames run `QQmlPropertyPrivate::write` →
`writeBinding` → `QQmlBinding::update`, i.e. the binding body itself builds the
`QFont`; that first pattern resolution is where family coverage is decided.
Likely aborts here: a fontconfig assertion (`malloc()` → `__assert_fail`) or
`FcFreeTypeQueryFace`'s degenerate-face check (0 em/glyphs).

1. **Most likely — shared, unset fontconfig cache home + 30 s rescan.** The
   ubifs `etc/fonts/fonts.conf` declares `<dir>/usr/share/fonts</dir>`,
   `<dir prefix="xdg">fonts</dir>`, `<dir>~/.fonts</dir>`; cachedirs
   `/var/lib/fontconfig`, `<cachedir prefix="xdg">fontconfig</cachedir>`,
   `~/.fontconfig`; `<config><rescan><int>30</int></rescan></config>`;
   `conf.d` is 17 symlinks into `/usr/share/fontconfig/conf.avail`.
   `XDG_CACHE_HOME` is set nowhere (RS:272-283, 377-388; CFL:853-860), so both
   Qt processes resolve the same cache home from `HOME=/home/root`
   (`~/.cache/fontconfig`, plus deprecated `~/.fontconfig`), and both scan
   `<dir prefix="xdg">fonts</dir>` → `/home/root/.cache/fonts`, absent.
   Unpatched fontconfig 1.9.2 (`libfontconfig.so.1 -> .1.9.2`, 227 KB) aborts
   on a `FcDirCacheLoad`/`FcFreeTypeQueryFace` failure while another process
   saves the same directory (the app is mid-render of
   `MEDIA_0001SkinLogic.qml`, CFL:654-678, right at its font/binding phase);
   the 30 s rescan lets one process reload the dir cache mid-write.
   *Snapshot caveat*: `/usr/share/fonts` being "empty" is true only at the
   path level — it is a symlink to `/usr/lib/fonts`, which holds 27 faces /
   22 MB (`PeugeotRegularV4500.ttf` 5.5 MB, `GMSansUI_Condensed_Global_V1_6.ttf`
   4.8 MB, Vera*, `Tfont_1010b_T*.otf`); a face there could trip the FreeType
   check, but only the cache-family substitution decides which is opened.
2. **Likely (same family, deterministic): no `FONTCONFIG_FILE`/`FONTCONFIG_PATH`
   is set anywhere**, so both processes use the built-in `/etc/fonts/fonts.conf`
   and share both cache directories; an app write in the few hundred ms
   between the two `fork()`s makes the HMI's first build read an inconsistent
   dir cache. Matches "standalone HMI never aborts".
3. **Moderate: memory/TCG pressure** — app 378m RSS (CFL:618), 1 G guest,
   softpipe, 5.5 MB `glReadPixels` per swap (BR:1731/1768); no
   `Cannot allocate`/`Failed to allocate` logged; downgraded.
4. **Low: fd exhaustion** (`/var/lib/fontconfig`, `/tmp/.X11-unix/X0`); no
   `Too many open files` logged; downgraded.
5. **Not the cause: the bridge** — it mutates Qt only via the
   `QPlatformNativeInterface` fallback (BR:129-150) and surface/geometry hooks
   (BR:152-258); identical in the standalone lane.

**Least-invasive deterministic fix, in order.** F0: start the HMI, wait for one
`NAC_RT_HOOK_eglSwapBuffers` (BR:2178), *then* start apps; insert after RS:367:
```sh
hmi_wait=${NAC_RT_HMI_SWAP_TIMEOUT:-90}
while [ "$hmi_wait" -gt 0 ]; do
    grep -aq NAC_RT_HOOK_eglSwapBuffers /tmp/nac-combined-hmi.log 2>/dev/null &&
        { echo NAC_RT_HMI_FIRST_SWAP; break; }
    kill -0 "$hmi_pid" 2>/dev/null || { echo NAC_RT_HMI_DIED_BEFORE_SWAP; break; }
    sleep 1; hmi_wait=$((hmi_wait-1))
done
[ "$hmi_wait" -le 0 ] && echo NAC_RT_HMI_SWAP_TIMEOUT
```
F1: per-process fontconfig state (covers a persistent race), before launches:
```sh
mkdir -p /tmp/nac-fc/hmi/cache /tmp/nac-fc/app/cache
for who in hmi app; do
    ln -sf /etc/fonts/conf.d /tmp/nac-fc/$who/conf.d
    sed -e "s#<cachedir>[^<]*</cachedir>#<cachedir>/tmp/nac-fc/$who/cache</cachedir>#g" \
        /etc/fonts/fonts.conf > /tmp/nac-fc/$who/fonts.conf
done
```
HMI env (RS:345-364) add `XDG_CACHE_HOME=/tmp/nac-fc/hmi
FONTCONFIG_FILE=/tmp/nac-fc/hmi/fonts.conf FONTCONFIG_PATH=/tmp/nac-fc/hmi`;
app env (§2) add the same three with `app` (`FONTCONFIG_PATH` so
`<include ignore_missing="yes">conf.d</include>` still resolves). F2 hardening:
`mkdir -p /var/lib/fontconfig` once (absent in the fatfs tree).
**Provable / not provable**: the snapshot proves the config and the 27-face
font dir; it cannot prove runtime `rootfs-sd.img` contents (opened
`snapshot=on`, `tools/qemu_rt3.py:82,105-107`) nor runtime `/var` (tmpfs,
`hmi-start.sh:51`); r19 captured neither `XDG_CACHE_HOME` nor
`~/.cache`/`/var/lib/fontconfig` contents.

## 4. Evidence that distinguishes the hypotheses (new boot)

1. Gate (B): log once at BR:1795 — `NAC_RT_CAPTURE_SKIP carousel_test=%d
   welcome=%d carousel=%p welcome_w=%p rendered=%p`; `… carousel_test=1
   welcome=1 carousel=0x0 welcome_w=0x0` in the app confirms it. After the
   fix: `NAC_RT_STREAM_CONNECTED=10.0.2.2:5556` in
   `/tmp/nac-combined-app-1.log` and non-zero frames on host `:5556`.
2. Fontconfig (A): per pid before the first Qt launch emit `NAC_RT_FC_ENV
   pid=$p $(tr '\0' '\n' </proc/$p/environ | grep -E
   '^(HOME|XDG_CACHE_HOME|FONTCONFIG_FILE|FONTCONFIG_PATH)=')` plus `ls -la
   /home/root/.cache/fontconfig /home/root/.fontconfig /var/lib/fontconfig`
   and `stat -c '%n %s %y'` of their files. Then: `NAC_RT_HMI_FIRST_SWAP`
   before `NAC_RT_COMBINED_APP_PID_1` with no abort → race (1/2) confirmed,
   F0 sufficient; abort with F1 (distinct `XDG_CACHE_HOME` in
   `NAC_RT_FC_ENV`) → the font set itself, use `NAC_RT_CRASH sig=6 pc=…
   sym+off in libfontconfig/libfreetype` (BR:66-101) to name the function;
   `Cannot allocate memory` → (3); `Too many open files` → (4).
3. Ordering: `NAC_RT_COMBINED_HMI_PID`, `NAC_RT_COMBINED_APP_PID_n`,
   `NAC_RT_HMI_EXIT=n` (RS:367, 390, 400) around `NAC_RT_HMI_FIRST_SWAP`.

## 5. Verdicts in one line each

1. Confirmed: `capture_this_window` (BR:1780-83) is 0 in the app child (env
   `NAC_RT_CAROUSEL_TEST=1`+`NAC_RT_PEUGEOT_WELCOME=1` inherited via
   `busybox env`; no `HMI_2115`/`WELCOME` registration), so BR:1795 returns
   before `present_factory`/`send_frame_packet`/`stream_connect`.
2. Clear the two gate knobs plus the other HMI-only knobs of §2 (or `env -i`);
   `menu_level`, `screen_mode`, `stream_lock`, `NAC_RT_NO_INPUT` are not send
   gates.
3. Most likely both processes share the unset `XDG_CACHE_HOME` fontconfig home
   (`~/.cache/fontconfig`/`~/.fontconfig`, `<rescan>30</rescan>`) and the first
   `FcConfigBuildFonts` races the app's cache write, aborting in
   `FcFreeTypeQueryFace`; memory/fd pressure is lower. Least-invasive: F0 + F1.
4. Distinguishers: `NAC_RT_CAPTURE_SKIP`, `NAC_RT_STREAM_CONNECTED` per port,
   `NAC_RT_HMI_FIRST_SWAP` vs `NAC_RT_COMBINED_APP_PID_1`, `NAC_RT_FC_ENV`,
   `NAC_RT_CRASH pc/symbol`, plus OOM/fd messages (§4).
