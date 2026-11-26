# Display-config / screen-zone service contract — T-RE-2 spec

**Session:** vibe-cloud 2026-11-27 · **Scope:** the shipped display-configuration
and screen-zone machinery (DisplayConfigurationService, ScreenAreas.ini,
ScreenManager D-Bus contract, Wayland compositor config), recovered statically
from the emulator rootfs (read-only debugfs dumps). Runtime observation
pending; all artifact SHA-256s pinned below.

## 1. Zone geometry — `ScreenAreas.ini`

`/usr/share/ovip/ScreenManager/ScreenAreas.ini`
(SHA-256 `921bcf5eb653b0c239ccefa9ca2998487bea262ecb106c15538fbfd9ba9247d1`)
is the single source of screen-zone geometry, one section per panel type:

```ini
[SD]   FULLSCREEN=@Rect(0 0 800 480)    STATUSBAR=@Rect(0 55 800 425)    MINISTATUSBAR=@Rect(0 24 800 456)
[HD]   FULLSCREEN=@Rect(0 0 1280 768)  STATUSBAR=@Rect(0 88 1280 680)  MINISTATUSBAR=@Rect(0 40 1280 728)
[HD9]  FULLSCREEN=@Rect(0 0 1280 720)  STATUSBAR=@Rect(0 88 1280 632)   MINISTATUSBAR=@Rect(0 40 1280 680)
[WHD]  FULLSCREEN=@Rect(320 0 1280 720) STATUSBAR=@Rect(320 0 1280 720) MINISTATUSBAR=@Rect(320 0 1280 720)
```

Note for the emulator lane: the WHD `x=320` content origin matches the
software-compositor placement already used in the lane
(`notes/REAL-COMPOSITOR.md` quotes `[WHD] FULLSCREEN=320 0 1280 720`) — the
file is the authoritative reference for any zone-geometry work (T-STATUS-1,
status-line capture).

Companion strategy files in the same directory: `UIFWKCreationStrategy.txt`
(`#SETTINGS_0003SkinLogic.qml,CREATE_DETACHED` /
`#INTERNET_0001SkinLogic.qml,CREATE_LOCAL` — creation modes per QML skin)
and `UIFWKCacheStrategy.txt`.

## 2. DisplayConfigurationService (video timing / panel bring-up)

`/usr/bin/DisplayConfigurationService` (SHA-256
`d1fdb8e9722177449328453d07a8682d10c3d347a1b61061fa02a344d93f2443`):

- Well-known bus/interface: `com.contiautomotive.DisplayConfigurationService`
  (a Gio D-Bus skeleton, "Display Configuration service successfully
  connected to D-Bus. V:"), plus an NSM `org.genivi.NodeStateManager.Consumer`
  proxy (lifecycle/session wiring, `RegisterSSCSShutdownClient`).
- Writes panel video timing through persistency key
  **`ERG_OIP_PROD_DISPLAY_TIMINGS_LDBID`** (read/write/logged via PCL —
  connects to the T-RE-1 schema) and logs per-screen ids as `scrID=screen%d`.
- `/dev/fb0` is the output device (matches `compositor.conf`).
- Early boot variant `/usr/bin/EarlyDisplayConfiguration` (splash, per
  EMULATION.md it feeds `/dev/fb0` with the boot screens).

## 3. ScreenManager D-Bus contract — `org.ovip.uifwk.screenmanagerserver`

`/usr/lib/ovip/UIFramework/ScreenManager/libHmiScreenManager.so.1.0.0`
(SHA-256 `c39051c79f12341fa387b40da2f516ffb798df21eea35303ee65bb6f5ca96d25`)
embeds the complete introspection XML; recovered verbatim to
`notes/re/screenmanagerserver-introspection.xml` (16 methods, 6 signals).

- All methods are `NoReply`; the primary key is **`sharedMemoryId` (`i`)** —
  the same SHM id our witnesses/compositor use for surfaces.
- Signals: `sgnShowing(i shmId, b hasFocus)`, `sgnHiding(i shmId)`,
  `sgnFocusGained(i)`, `sgnFocusLost(i)`, `sgnShowResult(i shmId, i result)`,
  `sgnHideResult(i shmId, i result)`.
- Methods: `requestShow(i)` and `requestShow(i, u token)`; `requestHide(i)`;
  `prefetch(i)`; several `showSubsurface`/`hideSubsurface` overloads
  (`(i)`, `(i, s surfaceName)`, ...); `allowClickThrough`;
  `stopTimer`/`restartTimer`/`setTimerInterval(i, i msec)`.

Relevance to open lanes: the Apps HOME blocker (B2) is exactly about focus
after a LUC app shows — `sgnFocusGained/Lost` + the master's screen show
path are the observables to trace on a live box. The `u token` variant of
`requestShow` is new information for the B2 investigation (the master may
pass a token that the witness lane can watch on the bus).

## 4. Wayland compositor config — zone names

`/etc/wayland/compositor.conf` (XsEmbedded Wayland, `winston` /
`wayland-viv-compositor`): fb `/dev/fb0`, input via
`/dev/input/{localgestures0,handwriting0}` (evdev `keys0`/`globalgestures0`
ignored), `ivi` shell with `ivi-shell-gid=10579`, plugins
`ivi, viv-output, xkb, screenshooter, notify`, and — importantly — the
compositor-side surface classification:

```
opaque-surface-pattern = WelcomeSurface:NavigationAppHMILibMap-1:
  LMM_PLAT_ID_ANDROIDAUTO:CARPLAY_LOW_NO********ION_ZONE:CARPLAY_MAIN_ZONE:
  LMM_PLAT_ID_MIRRORLINK:LMM_PLAT_ID_CarLifeProjection:v4lcapture:CinemoVideo:
  /Browser/IWebPageWindow*:NaviMiddleware
```

This names the actual full-screen projection zones the compositor treats as
opaque/unmanaged: CarPlay has **two** compositor zones
(`CARPLAY_MAIN_ZONE`, `CARPLAY_LOW_NO********ION_ZONE` — censored in the
shipped config), alongside AndroidAuto, MirrorLink, CarLife, video capture
and browser surfaces. Recorded as-is (censoring is the firmware's own).

## 5. Pending runtime steps

- Observe `org.ovip.uifwk.screenmanagerserver` on the bus during a six-tile
  witness run (which `sharedMemoryId`s appear; whether `requestShow(.., u
  token)` is used by the master after a LUC app shows) → feeds B2.
- Confirm the ScreenAreas panel section active in the emulator lane (SD vs
  WHD) from the running `DisplayConfigurationService` logs.
- Map `winston`'s handling of `opaque-surface-pattern` entries vs the
  software compositor's drop-stale-surface logic.

Artifact pins: `winston` SHA-256
`8aa49a085fd17a0d8fddc2f704ddf45a15df0d24e930a932d0b47d75f682eb27`;
`compositor.conf`, `UIFWKCreationStrategy.txt` extracted in-session
(exact commands in the session log of the handover delta).
