# native-popup — native "hello world" alert on the NAC

A single-shell-script POC that makes the car's own HMI show a **native alert popup with
arbitrary title and message**, using the stock Forge-of-Mobility `PopupScreen`. No QML
patch, no binary patch, no HMI restart, no NAND write: it calls a D-Bus method the HMI
internal application already exposes on the system bus.

This is the payload-injection POC for the USB-serial root exploit: the exploit gives a
root shell; this script proves that a payload can drive the real UI.

## What it calls

```
Destination:  com.ovip.uifwk.internalApplicationService
Path:         /com/ovip/uifwk/internalApplicationService
Interface:    com.ovip.uifwk.internalApplicationService
Method:       sltRequestShowFOMPopup
Arguments:    string title, string message, string imagePath, int32 identifier
```

`CForgeOfMobHandler::requestShowFOMPopup()` stores the three strings as
`prTitle`/`prMessage`/`prImage` and calls `ScreenManager::requestShow()` on the
`ForgeOfMobScreen` (`HMI_ForgeOfMob`), whose QML is the stock
`qml/ForgeOfMob/FORGE_0007SkinLogic.qml` — a `PopupScreen` (`alertMode: true`) with
`title: forgeOfMobHandler.prTitle` and a `Label` whose `text` is
`forgeOfMobHandler.prMessage`.

Evidence and the full analysis: [`notes/EXPLOIT-AND-PAYLOADS.md`](../../notes/EXPLOIT-AND-PAYLOADS.md).

## Usage

Run it from the root shell you get after the exploit (the `car-telnet` preset gives you
one on port 23 over the car's Wi-Fi hotspot):

```sh
# show the default hello
sh /tmp/native-popup.sh

# custom text
sh /tmp/native-popup.sh "Hello" "World from the payload"

# with an image and an identifier
sh /tmp/native-popup.sh "Payloads" "Manager loaded" file:///tmp/hello.png 1

# diagnostics only (is the service owned? does it expose the method?)
sh /tmp/native-popup.sh --check
```

Arguments: `[TITLE] [MESSAGE] [IMAGE_PATH] [IDENTIFIER]` — defaults
`Hello` / `World from the payload` / empty / `1`. `IMAGE_PATH` may be empty, an absolute
path, or a `file://` URL. `IDENTIFIER` is an int32; the FOM handler ignores it (it exists
in the D-Bus signature).

Environment overrides: `NAC_POPUP_BUS`, `NAC_POPUP_PATH`, `NAC_POPUP_IFACE`,
`NAC_DBUS_SEND`, `DBUS_SYSTEM_BUS_ADDRESS`.

## Preconditions

1. The unit is booted normally and the HMI internal application is running (it is the
   normal UI process; if the carousel/UI is up, this service is registered).
2. Root shell from the exploit (or any root shell; the call itself needs no root, but
   the bus policy and the shell do).
3. `dbus-send` exists (the firmware ships `/usr/bin/dbus-send`).

## Expected result

The stock alert popup appears over the current screen with your title and message, with
the usual close button. Re-running updates the text. Power-off returns everything to
stock (nothing was written).

## Troubleshooting

| Output | Meaning | What to try |
|---|---|---|
| `service: NOT OWNED` / `exit 3` | The HMI internal app is not up, or the bus name differs on this boot. | Wait for the UI, re-run; check `NameList`; verify the process is running. |
| `dbus-send: dbus-send not found` | No dbus tool in PATH. | Set `NAC_DBUS_SEND=/usr/bin/dbus-send`. |
| `AccessDenied` | The system bus is using the *closed* policy set on this unit. | The shipped rootfs links `system.d -> system.d.open`; check `/etc/dbus-1/system.d` on the car. Do not edit NAND for the POC. |
| Call succeeds, no popup | HMI not in a showable state, or the popup is behind another surface. | Wait until the normal UI is idle; try again; check the HMI process/logs. |
| Popup shows but empty | QML/asset issue. | Use non-empty title/message, empty image; check the FOM QML path on this firmware. |

## First-run order (safety)

On a real car, the first shot should still be the **`car-reboot` chain test** from
[`notes/PHASE2.md`](../../notes/PHASE2.md) with someone watching. Then use `car-telnet`
and this POC. Never run the exploit while driving.

## Testing without the car

The emulator runs the same `HMIInternalApplication`, which registers the same service.
Once the emulated HMI is up, run the same `dbus-send` from the guest console (the
launcher's `--console-commands` `extra.cmd`, or the serial shell) and watch the streamed
frame. That validates the call end-to-end without touching the car. This is a read-only
test of the payload lane; it does not change the emulator.
