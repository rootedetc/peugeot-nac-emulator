# FOM popup runbook — native UI injection via `sltRequestShowFOMPopup`

**Status:** static-analysis runbook, prepared 2026-11-24 against the shipped
`44.07.33.32_NAC-r0` rootfs and the live-emulator guest scripts.
**Runtime-proven later the same day:** `tools/fom_popup_witness.py` booted the
combined HMI lane, got `NameHasOwner=true` + the introspection method, sent the
NoReply call, and captured `NAC_HMI_TRACE requestShow name=FORGE_0007SkinLogic.qml`,
`NAC_HMI_TRACE popup_capture_window=…`, and a visible **FOM TEST / “Hello from
the guest payload lane”** popup over the real carousel. Evidence:
`evidence/r27/` (first visual) and `evidence/r28/` (clean automated PASS).
The image path used in the proof was the staged
`/media/datastore/ui/HMIResources/Universes/Pixel_hd/assets/images/ambiance_1/FOND_trame_whd.png`;
the `/opt/ovip/Vehicle/alert_hd.png` example below is illustrative and is not
staged by the current lane.

**Scope:** this only opens a stock popup in the HMI process. It writes no NAND,
no QML, no binary, no persistent state. Reboot restores everything.

---

## 1. Exact D-Bus target (verified, not inferred from notes)

| Field | Value | Static evidence |
|---|---|---|
| Bus | **system** (`DBUS_SYSTEM_BUS_ADDRESS`), emulator socket `/run/dbus/system_bus_socket` | `emulator-rt/guest/hmi-start.sh` starts one `dbus-daemon --session --fork --address="$DBUS_SYSTEM_BUS_ADDRESS"`; `rt-start.sh` exports the same address |
| Destination (bus name) | `com.ovip.uifwk.internalApplicationService` | `libInternalApplicationAdaptor.so`: `registerService` string, 41 chars; QSF `InterfaceProperty.c_busname` for `continental.services.IForgeOfMobility` (`c_bustype=dbus_system`); `libInternalApplicationService.so` |
| Object path | `/com/ovip/uifwk/internalApplicationService` | `libInternalApplicationAdaptor.so`: 42-char string passed to `QDBusConnection::registerObject`; client proxy literal in `libInternalApplicationService.so`; `unregisterObject` in `decomp/HMIInternalApplication.c:21449` |
| Interface | `com.ovip.uifwk.internalApplicationService` | Embedded D-Bus introspection XML in `libInternalApplicationAdaptor.so` (`<interface name="com.ovip.uifwk.internalApplicationService">`) |
| Method | `sltRequestShowFOMPopup` | Same XML; adaptor symbol `_ZN33InternalApplicationServiceAdaptor22sltRequestShowFOMPopupERK7QStringS2_S2_i` |
| Signature | **`sssi`** — `string title, string message, string imagePath, int32 identifier` | Same XML: `<arg direction="in" type="s" name="title"/>`, `message`, `imagePath`, `<arg direction="in" type="i" name="identifier"/>` |
| Reply | **No reply** | XML annotation `<annotation value="true" name="org.freedesktop.DBus.Method.NoReply"/>`; adaptor slot calls the handler directly |

The method is a **method call**, not a signal. `dbus-send` defaults to
`--type=signal`, so `--type=method_call` is mandatory. Because the method is
annotated NoReply, **do not use `--print-reply`**; the service will not answer
and `dbus-send` will block until its reply timeout (default 25 s) before
printing an error. The call still executes.

The 4th argument is logged but **has no effect**: `decomp/HMIInternalApplication.c`
(`InternalAppPublicInterface::sltRequestShowFOMPopup`, ~line 22558) streams
`identifier` to `qDebug()` and then calls
`CForgeOfMobHandler::requestShowFOMPopup(title, message, imagePath)` — only the
three strings are forwarded. `CForgeOfMobHandler` stores them as
`prTitle`/`prMessage`/`prImage` and calls
`uifwk::screens::ScreenManager::requestShow()` on the screen registered as
`ForgeOfMobScreen` / `HMI_ForgeOfMob` (QML
`qml/ForgeOfMob/FORGE_0007SkinLogic.qml`, decomp lines ~32602–32872).

---

## 2. The one command

Run this **inside the guest** (via `extra.cmd` or a guest root shell). It is a
single line, contains no single quotes, and survives the host
`shlex.quote` → guest `sh -c` → `chroot … sh -c` path.

```sh
DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket /usr/bin/dbus-send --system --type=method_call --dest=com.ovip.uifwk.internalApplicationService /com/ovip/uifwk/internalApplicationService com.ovip.uifwk.internalApplicationService.sltRequestShowFOMPopup string:"FOM TEST" string:"Hello from the guest payload lane" string:"file:///opt/ovip/Vehicle/alert_hd.png" int32:1
```

What it does:

- `string:"FOM TEST"` → `title` (the stock UI applies `Font.Capitalize`, so it
  renders as **Fom Test**);
- `string:"Hello from the guest payload lane"` → `message` (the QML `Label`
  wraps at most 5 lines);
- `string:"file:///opt/ovip/Vehicle/alert_hd.png"` → `imagePath` (right half;
  this is the stock 130×110 alert icon extracted into the guest overlay by
  `stage_hmi_visual_assets` in the combined/default lane);
- `int32:1` → `identifier` (ignored by the handler; any int32 works).

**Text-only variant** (lowest-risk first shot; blank right half):

```sh
DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket /usr/bin/dbus-send --system --type=method_call --dest=com.ovip.uifwk.internalApplicationService /com/ovip/uifwk/internalApplicationService com.ovip.uifwk.internalApplicationService.sltRequestShowFOMPopup string:"FOM TEST" string:"Hello from the guest payload lane" string:"" int32:1
```

`string:""` is accepted by the D-Bus server (the handler does no validation);
it yields an empty `Image.source` and a blank image half. The shipped C++
client library would reject it before sending (see §6), but `dbus-send`
bypasses that library.

---

## 3. Prerequisites and waiting

1. **The HMI lane must be running**, not the single-app lane. The service is
   owned by the HMI process (`/usr/bin/ovip/HMIInternalApplication/HMIInternalApplication`),
   started by `rt-start.sh` / `hmi-start.sh` in `hmi`, `combined` and the tile
   lanes. `./run-real.sh --app` starts MediaApp only and does **not** register
   this service.
2. **The private bus daemon must be up** at
   `/run/dbus/system_bus_socket` (`hmi-start.sh` starts it).
3. **Wait until the HMI has produced its first frame and the carousel exists.**
   In the combined/tile lane the console markers are
   `NAC_RT_COMBINED_HMI_READY=1` and `NAC_RT_COMBINED_CAROUSEL_READY`.
   In a HMI-only lane, wait for `NAC_RT_HMI_LAUNCH` and the bridge's
   `NAC_RT_HOOK_eglSwapBuffers` in `/tmp/nac-rt-hmi.log`.
4. **Wait until the service name is owned.** The call is a no-reply method, so
   a mis-addressed call fails silently. Check this first (expected:
   `boolean true`):

```sh
DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket /usr/bin/dbus-send --system --print-reply --reply-timeout=2000 --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.NameHasOwner string:com.ovip.uifwk.internalApplicationService
```

A one-line wait loop (paste as one `extra.cmd` line; no single quotes):

```sh
i=0; while [ $i -lt 120 ]; do DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket /usr/bin/dbus-send --system --print-reply --reply-timeout=1000 --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.NameHasOwner string:com.ovip.uifwk.internalApplicationService 2>/dev/null | /bin/busybox grep -q "boolean true" && break; i=$((i+1)); sleep 1; done; echo FOM_WAIT_i=$i
```

5. **Optional but stronger: confirm the method is exported** via introspection:

```sh
DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket /usr/bin/dbus-send --system --print-reply --reply-timeout=3000 --dest=com.ovip.uifwk.internalApplicationService /com/ovip/uifwk/internalApplicationService org.freedesktop.DBus.Introspectable.Introspect | /bin/busybox grep -c sltRequestShowFOMPopup
```

Expected `1`. This proves the object path and interface, not just the name owner.

6. **Image file (only for the image variant):**
   `/opt/ovip/Vehicle/alert_hd.png` exists after `stage_hmi_visual_assets`
   (`NAC_RT_OPT_EXTRACT_RC=0` in the combined/default lane). If it is absent,
   the popup still appears with text and the QML logs `Image.Error`; that is
   non-fatal. Other staged choices:
   - `/media/datastore/ui/HMIResources/Universes/Pixel_hd/assets/images/ambiance_1/FOND_trame_whd.png`
     (1920×720; staged when `NAC_RT_STATUSBAR_SHOW=1`, as in `run-real.sh`);
   - `image://ambiance/FOND_trame_whd` (Qt image-provider form; QML only);
   - any readable PNG in `/tmp` via `file:///tmp/your.png`.

7. **Guest diagnostic channel:** the launcher must have been started with
   `--console-commands` (the `run-real.sh` / `run_visible_emu.py` default) so
   that `extra.cmd` is polled. The diagnostic lane wraps each line as
   `chroot /mnt/root /bin/sh -c '<line>'` (see `tools/qemu_rt3.py:216`), so the
   rootfs `/usr/bin/dbus-send` is available. One command per poll tick (>1 s
   apart); the watcher keys off `extra.cmd` mtime and coalesces writes.

---

## 4. Injecting through `extra.cmd`

The runner prints its run directory, or take the newest one. Write **one**
line, then leave it alone for a few seconds:

```sh
RUN=$(ls -dt /tmp/nac-visible-* | head -1)
printf '%s\n' 'DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket /usr/bin/dbus-send --system --type=method_call --dest=com.ovip.uifwk.internalApplicationService /com/ovip/uifwk/internalApplicationService com.ovip.uifwk.internalApplicationService.sltRequestShowFOMPopup string:"FOM TEST" string:"Hello from the guest payload lane" string:"file:///opt/ovip/Vehicle/alert_hd.png" int32:1' > "$RUN/extra.cmd"
```

Do not write several different commands into `extra.cmd` within one watcher
tick; they are coalesced and only the last is sent (r14 lesson in
`notes/STATUS-2026-11-23.md`). The serial console is paced by the launcher
(~15 ms/char), so a line of this length takes a few seconds to enter.

If `dbus-send` is missing from `PATH` or the shell's environment:

- set `PATH=/bin:/sbin:/usr/bin:/usr/sbin` (a `call_usermodehelper` shell on
  the car can have an empty environment; the emulator's `extra.cmd` shell
  normally already has this PATH);
- use the absolute path `/usr/bin/dbus-send` (already in the command above);
- or bypass the env with `--bus=unix:path=/run/dbus/system_bus_socket` instead
  of `--system` (they are mutually exclusive; `dbus-send --help` in the rootfs
  lists both);
- or use the diagnostic helper (present in the initramfs as
  `/nac/nac-dbus-call` and copied to `/tmp/nac/nac-dbus-call` in the
  diagnostic rootfs; the running launcher prints `chroot /mnt/root` for
  `extra.cmd`). It takes a `NAC_DBUS_CALL` spec and sets NoReply itself:

```sh
DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket NAC_DBUS_CALL="com.ovip.uifwk.internalApplicationService|/com/ovip/uifwk/internalApplicationService|com.ovip.uifwk.internalApplicationService.sltRequestShowFOMPopup|s:FOM TEST|s:Hello from the guest payload lane|s:file:///opt/ovip/Vehicle/alert_hd.png|i:1" /lib/ld-linux-armhf.so.3 /tmp/nac/nac-dbus-call
```

The helper's fields are `dest|path|interface.method|sig:value|...`; avoid `|`
in the title/message. Invoking it through `/lib/ld-linux-armhf.so.3` works even
if the copied file lost its executable bit.

---

## 5. Expected evidence

### 5.1 Console / command

- The serial console echoes the `extra.cmd` line and then the shell prompt.
- `dbus-send` with no `--print-reply` prints nothing and exits 0. Exit 0 only
  proves the message was handed to the bus, **not** that the service accepted
  it. Use the HMI log markers below as the proof.

### 5.2 HMI process log (authoritative)

Combined/tile lane writes the HMI stderr to `/tmp/nac-combined-hmi.log`;
the HMI-only default lane additionally tees it to `/tmp/nac-rt-hmi.log` and the
serial console. Expected lines (anchors; Qt may add a timestamp/category prefix
and inserts its own spaces between streamed arguments, so grep on the markers,
not on this exact whitespace):

```
void InternalAppPublicInterface::sltRequestShowFOMPopup(QString, QString, QString, qint32) applicationID 1 title:  FOM TEST message  Hello from the guest payload lane imagePath  file:///opt/ovip/Vehicle/alert_hd.png
void CForgeOfMobHandler::requestShowFOMPopup(QString, QString, QString) title:  FOM TEST  msg:  Hello from the guest payload lane  imagePath:  file:///opt/ovip/Vehicle/alert_hd.png
```

Dump them with:

```sh
/bin/busybox tail -n 40 /tmp/nac-combined-hmi.log
```

(or `/tmp/nac-rt-hmi.log` for the HMI-only lane).

QML image path (from `FORGE_0007SkinLogic.qml`):

```
FORGE_0007_Popup.getImagePath(state) 1forgeOfMobHandler.prImage file:///opt/ovip/Vehicle/alert_hd.png
FORGE_0007_Popup: Image.Ready the image has been loaded
```

An invalid/unreadable image gives `FORGE_0007_Popup: Image.Error an error
occurred while loading the image` and a blank right half, but still shows the
popup. With a blank `string:""` there is no `Image.Ready`/`Image.Error` line,
only (at most) the `getImagePath` state log.

### 5.3 Visual

- Stream **5555**, named `hmi` by `run-real.sh` (`hmi=5555 apps=5556..5561`);
  in the combined lane the viewer's HMI tab must be focused. If a tile app is
  focused, click the sidebar (HOME) or the HMI tab first; the popup is drawn by
  the HMI process, not by the app stream, and the host compositor only shows
  the app content while the app is focused.
- The frame is the stock **Forge-of-Mobility popup**: a full-screen `Screen`
  with the alert background, a centred popup box, a top bar with the stock
  back/close arrow at its left and the title (capitalised: **Fom Test**), the
  message in the left half, and the image in the right half. The QML debug
  borders (`blue`/`orange`/`red`) are disabled (`debugVisibility: false`).
- The popup screen is drawn over the HMI content for the duration; the stock
  sidebars/status-bar windows may remain visible around it. Closing returns to
  the previous HMI screen.
- HMI stays alive: no `NAC_RT_HMI_EXIT` / `NAC_RT_COMBINED_HMI_DIED` in the
  console, `ps` still shows `HMIInternalApplication`, and the stream keeps
  updating.

For a file, start the viewer with `tools/run_visible_emu.py --snapshot
/tmp/nac-fom.ppm` (the option is fixed at launch; the file tracks the latest
displayed frame), or capture the viewer window on macOS. The current boot was
not launched with `--snapshot`, so visual proof for it is the viewer itself.

---

## 6. Arguments and `imagePath` semantics

| `imagePath` value | D-Bus server / QML | Shipped C++ client (`IForgeOfMobilityImpl::requestShowPopup`) |
|---|---|---|
| `""` | accepted; blank image half, no error | **rejected**: it compares all three strings to empty and logs “Not all parameters were set correctly! Popup will not display.” |
| `/opt/ovip/Vehicle/alert_hd.png` (plain absolute path) | accepted; Qt Quick resolves an absolute path against the QML base URL as a local file | accepted only if `QFile(path).exists()` — this is the client’s expected form |
| `file:///opt/ovip/Vehicle/alert_hd.png` | accepted; QML `Image.source` is a URL | rejected by `QFile::exists()` (it is not a filesystem path) |
| `image://ambiance/FOND_trame_whd` | accepted if the HMI image provider/asset is staged | rejected by `QFile::exists()` |
| nonexistent path / malformed PNG | accepted; `Image.Error`, blank right half, no crash | rejected earlier (“Image does not exist!”) or decoder error |

The D-Bus server does **no** path validation: it copies the string into
`prImage`, emits `sgnImagePathChanged`, and the QML sets
`Image.source = forgeOfMobHandler.prImage`. The HMI runs as root, so any
readable guest path is in scope. For a D-Bus-only test `file:///…` is the
unambiguous QML form; for code that uses the shipped client library, pass a
plain existing absolute path. Use a real PNG (the stock assets are PNG); a
malformed image is a decoder problem, not something the popup handler checks.

`title` and `message` are arbitrary UTF-8 strings and are not validated by the
server; the QML `Label` wraps the message with `maximumLineCount: 5` and
`elide: Text.ElideRight`. Very long strings are truncated visually, not a
crash. `identifier` is a plain int32 and is ignored by the handler.

---

## 7. Closing, blocking, crash risk

- **Closing does not require a D-Bus call.** The stock `PopupScreen` has
  `showCloseButton`/`enableCloseButton` defaulting to true; the FOM QML does not
  override them. The top-left back arrow calls `container.closeClicked()` and
  `screenManager.requestHide(thisScreenID)`. Click it with the viewer's mouse
  (a real NACI touch). The FOM interface has **no** hide/close method; there is
  no `sltHideFOMPopup` in the introspection XML.
- **A second `sltRequestShowFOMPopup` does not close it.** It replaces
  `prTitle`/`prMessage`/`prImage`, emits the change signals, and requests the
  screen again; the popup stays up with the new content.
- **It does not block the caller.** The method is NoReply; `dbus-send` without
  `--print-reply` sends and exits. The handler runs on the HMI GUI thread;
  `ScreenManager::requestShow` may synchronously create/load the QML on the
  first show (noticeable under TCG), but the bus call has no reply to wait for.
- **Crash risk is low but not zero.** The handler does not validate the screen
  ID, zone or strings. Calling it before the HMI has registered the screen
  (early boot) or while the HMI/QML stack is unhealthy is the risky case; wait
  for the name owner plus the first swap/carousel. An invalid image is handled
  as `Image.Error`. The combined lane has no HMI supervisor: if the HMI dies,
  reboot the VM (`NAC_RT_HMI_EXIT` / `NAC_RT_COMBINED_HMI_DIED` in the console
  is the marker). Nothing is persisted.
- **Emulator vs car bus policy.** The emulator's “system” bus is a
  `dbus-daemon --session` on the system socket, whose default policy allows the
  call. The shipped rootfs links `/etc/dbus-1/system.d -> system.d.open`, and
  even the closed set has a service policy that allows
  `send_destination="com.ovip.uifwk.internalApplicationService"` from the
  default context (`etc/dbus-1/system.d.closed/com.ovip.uifwk.internalApplicationService.conf`).
  That is static evidence that the car should accept it, but it is **not**
  runtime-proven on a car.
- **Focus/compositing caveat (emulator only).** The host viewer shows one
  stream at a time. The popup lives in the HMI stream 5555; with a tile app
  focused, the host composition shows the app's content and only the HMI
  sidebars, so the popup may be invisible until the HMI tab/sidebar HOME is
  selected. This is host-viewer behaviour, not an HMI failure.

---

## 8. Failure diagnosis

| Symptom / output | Likely cause | What to do |
|---|---|---|
| `NameHasOwner` returns `boolean false` | HMI not started, wrong lane (`--app`), wrong bus address, or service registration failed | Run the HMI/combined lane; wait for `NAC_RT_COMBINED_HMI_READY=1` + `NAC_RT_COMBINED_CAROUSEL_READY`; check `ps` output for `HMIInternalApplication`; verify `DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket` |
| `Failed to connect to socket …` / `Connection refused` | Bus daemon not up or wrong path | Check `ls -l /run/dbus/system_bus_socket`; use the exact `unix:path=` address or `--bus=unix:path=/run/dbus/system_bus_socket` |
| `dbus-send: not found` (127) | Initramfs shell PATH; no chroot | Use `/usr/bin/dbus-send`; export `PATH=/bin:/sbin:/usr/bin:/usr/sbin`; fall back to `/tmp/nac/nac-dbus-call` via `/lib/ld-linux-armhf.so.3` |
| Command hangs, then prints a timeout | `--print-reply` was used although the method is NoReply | Omit `--print-reply`; the call itself did reach the service, but re-send without it |
| Exit 0, no popup, no `sltRequestShowFOMPopup` log line | Wrong destination/path/interface/method, service not owned, or message dropped | Run `NameHasOwner` and the introspection `grep -c sltRequestShowFOMPopup`; compare the exact case-sensitive names above |
| Log markers present, no pixels | Viewer focused on an app stream; HMI behind; stream 5555 not displayed | Select the HMI tab / click sidebar HOME; check `NAC_RT_STREAM_CONNECTED=…:5555` in the HMI log |
| Popup shows but text empty | `title`/`message` were empty or the QML screen is from another universe/asset set | Use the non-empty command in §2; check `FORGE_0007SkinLogic.qml` exists under `/media/datastore/.../HMIInternalApplication/qml/ForgeOfMob/` |
| Right half blank; `FORGE_0007_Popup: Image.Error` | Image path missing/unreadable, or `QFile` URL form used with the client API | Use `file:///opt/ovip/Vehicle/alert_hd.png` (D-Bus) or a plain existing path (client API); `ls -l` the file in the guest |
| Popup cannot be dismissed | Close button missed, or popup is on a surface the host is not showing | Click the top-left back arrow inside the popup box; switch to the HMI tab; otherwise reboot the VM (RAM-only test) |
| `NAC_RT_HMI_EXIT` / `NAC_RT_COMBINED_HMI_DIED` after the call | HMI process crashed (bad early state or image decoder) | Capture the HMI log and console; reboot; re-run only after the service is owned; report the log if reproducible |

---

## 9. Static evidence index

- `emulator-rt/guest/hmi-start.sh`: bus address export and
  `dbus-daemon --session --fork --address="$DBUS_SYSTEM_BUS_ADDRESS"`.
- `emulator-rt/guest/rt-start.sh`: `launch_hmi` env (`NAC_RT_STREAM=10.0.2.2:5555`),
  combined-lane HMI launch and `/tmp/nac-combined-hmi.log`.
- `tools/qemu_rt3.py:216-243`: `extra.cmd` → `chroot /mnt/root /bin/sh -c '<line>'`.
- `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/AppFwk/Domains/libInternalApplicationAdaptor.so`:
  `registerObject` path, `registerService` bus name, embedded introspection XML
  with `sltRequestShowFOMPopup` (`s s s i`, NoReply).
- `firmware/.../usr/lib/ovip/AppFwk/Domains/libInternalApplicationService.so`:
  client proxy path/name, `requestShowPopup(QString,QString,QString,qint32)`,
  `QFile::exists` validation, `Image does not exist!` /
  `Not all parameters were set correctly! Popup will not display.` strings.
- `decomp/HMIInternalApplication.c`: `sltRequestShowFOMPopup` (~22558),
  `CForgeOfMobHandler::requestShowFOMPopup` (~32872), screen registration
  `ForgeOfMobScreen` / `HMI_ForgeOfMob` / `qml/ForgeOfMob/FORGE_0007SkinLogic.qml`
  (~32602).
- `firmware/.../ui/media/datastore/ui/HMIApplications/UIFramework/UIFwkApplications/HMIInternalApplication/qml/ForgeOfMob/FORGE_0007SkinLogic.qml`:
  `PopupScreen { title: forgeOfMobHandler.prTitle; alertMode: true }`,
  `Label { text: forgeOfMobHandler.prMessage }`,
  `Image { source: getImagePath(forgeImage.status) }`.
- `firmware/.../usr/lib/libuikit_universe_Pixel.so.1.0.0` (embedded
  `PopupScreen.qml`): close button default visible/enabled; `onClicked` →
  `container.closeClicked()` + `screenManager.requestHide(thisScreenID)`.
- QSF DB `usr/etc/xdg/Nokia/QtServiceFramework_5.5_system.db`:
  `continental.services.IForgeOfMobility` → `c_busname=com.ovip.uifwk.internalApplicationService`,
  `c_bustype=dbus_system`; `usr/share/ovip/AppFwk/InternalApplication/InternalApplicationService.xml`.
- `etc/dbus-1/system.d.closed/com.ovip.uifwk.internalApplicationService.conf`:
  allow own/send/receive for root and default policy.
