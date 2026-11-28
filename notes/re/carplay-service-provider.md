# CarPlayQtService — D-Bus provider/owner hunt (static, shipped tree)

**Session:** lane-re 2026-11-28 · **Scope:** static strings/xrefs only ·
No QEMU, no runtime observation. All artifacts extracted read-only from
`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/`.

## Question

Who provides / owns the D-Bus bus name `com.ovip.carplay.CarPlayQtService`
(object path `/com/ovip/carplay/CarPlayQtService`), under what conditions, and
what does the HMI's `CarPlayQtServiceInterface` expect?

## Answer (static, artifact-pinned)

**The provider is the CarPlayApplication process**, started by systemd unit
`ovip-sys-conn-carplayapplication.service`
(`ExecStart=/usr/share/ovip/CarPlayApplication/CarPlayApplication -platform
wayland`, `Type=notify`, `WantedBy=unfocussed.target`). Two cooperating
shipped libraries carry the two halves:

| side | artifact | SHA-256 | role |
|---|---|---|---|
| service side | `usr/lib/ovip/AppFwk/Domains/libCarPlayQtService.so` | `a323e24b5acc316739b356d759afb5e1dee0be632633b1437e2731c1dd3a26a6` | implements `ICarPlayQtService` (`qt_metacall`/`qt_metacast`, `sgnPrivacyChanged(b)`, `sgnCPFocusRequested()`, `sgnRequestPhoneScreen()`, `sgnCPButtonStateChanged(b)`, `enableCarPlayButton()`, `disableCarPlayButton()`); this is the object exported at `/com/ovip/carplay/CarPlayQtService` with bus name `com.ovip.carplay.CarPlayQtService` |
| adaptor side | `usr/lib/ovip/AppFwk/Domains/libCarPlayDBusSvcAdaptorPlugin.so` | `f4d4c827c10e881ef5470afce5177e5f553dc9a653a2da5a10eee2e6f5e68bef` | the QtDBus adaptor plugin; carries the same three identity strings (`/com/ovip/carplay/CarPlayQtService`, `com.ovip.carplay.CarPlayQtService`, `com.ovip.carplay.CarPlayQtService.CarPlayQtServiceInterface`) and the `<interface name="com.ovip.carplay.CarPlayQtService.CarPlayQtServiceInterface">` XML |

The identity triple (`object path`, `bus name`, `interface name`) is wired by
the Qt Mobility **Service Framework** (SFW) descriptor
`usr/share/ovip/AppFwk/Conn/CarPlayQtService.xml` (`<SFW version="1.1">`):

```xml
<service>
  <name>CarPlayQtService</name>
  <filepath>/usr/lib/ovip/AppFwk/Domains/libCarPlayQtService.so</filepath>
  <description>CarPlayQtService</description>
  <interface>
    <name>com.ovip.carplay.CarPlayQtService.CarPlayQtServiceInterface</name>
    <version>1.1</version>
    <capabilities></capabilities>
    <description>Interface that provides interaction with CarPlayHMILib</description>
    <customproperty key="servicetype">system</customproperty>
    <customproperty key="implements">ICarPlayQtService</customproperty>
    <customproperty key="bustype">dbus_system</customproperty>
    <customproperty key="busname">com.ovip.carplay.CarPlayQtService</customproperty>
  </interface>
</service>
```

The D-Bus activation file
`usr/share/dbus-1/system-services/com.ovip.carplay.CarPlayQtService.service`
maps `Name=com.ovip.carplay.CarPlayQtService` →
`SystemdService=ovip-sys-conn-carplayapplication.service`, `Exec=/bin/false`
(startup is entirely systemd-side; the Exec line is a placeholder by design —
same pattern as the `org.ovip.uifwk` / `com.ovip.uifwk.internalApplicationService`
activation files).

## Conditions on the real car

- The name is requested **lazily**: any client that opens
  `QDBusInterface("com.ovip.carplay.CarPlayQtService",
  "/com/ovip/carplay/CarPlayQtService",
  "com.ovip.carplay.CarPlayQtService.CarPlayQtServiceInterface", systemBus)`
  triggers dbus activation → systemd starts
  `ovip-sys-conn-carplayapplication.service` → `CarPlayApplication` constructs
  `ICarPlayQtService` (from `libCarPlayQtService.so`) and registers it at
  `/com/ovip/carplay/CarPlayQtService` (QtDBus `ExportAdaptors` /
  `registerService`/`registerObject` imports confirmed in the plugin).
- The CarPlay **HMI** side that consumes it is `libCarPlayHMILib.so.1.0.0`
  (`usr/share/ovip/CarPlayHMILib/`) — that is where
  `CarPlayQtServiceInterface` (the interface *name string*) is expected.
- `unfocussed.target` (WantedBy) is the CarPlay application's boot target; it
  is not part of `focussed.target`'s mandatory chain — the service can be
  absent without blocking the HMI, which matches the "no live owner of
  `com.ovip.carplay.CarPlayQtService` yet" observation in
  `evidence/carplay-stock-mac1/NOTES.md`: in the stock emulator lane the
  CarPlayApplication service is simply never started, so the name has no
  owner. On the real car the same unit exists and the owner appears when a
  client first activates the name.

## What the HMI's CarPlayQtServiceInterface expects (static)

From `libCarPlayQtService.so` + the SFW descriptor + the adaptor plugin:

- interface name `com.ovip.carplay.CarPlayQtService.CarPlayQtServiceInterface`,
  version **1.1**, system bus, no capabilities.
- Signals consumed by the HMI: `sgnPrivacyChanged(bool)`,
  `sgnCPFocusRequested()`, `sgnRequestPhoneScreen()`,
  `sgnCPButtonStateChanged(bool)`.
- Methods offered to the HMI: `enableCarPlayButton()`,
  `disableCarPlayButton()` (button state control — mirrors the
  `sgnCPButtonStateChanged` feedback).
- Implementing class `ICarPlayQtService` (abstract, `qt_metacall`/
  `qt_metacast`/`staticMetaObject` — a QObject interface).
- Object path `/com/ovip/carplay/CarPlayQtService`, bus name
  `com.ovip.carplay.CarPlayQtService`.

## Pins

| string | where |
|---|---|
| `/com/ovip/carplay/CarPlayQtService` | libCarPlayDBusSvcAdaptorPlugin.so:221 |
| `com.ovip.carplay.CarPlayQtService` | libCarPlayDBusSvcAdaptorPlugin.so:227 |
| `com.ovip.carplay.CarPlayQtService.CarPlayQtServiceInterface` | libCarPlayDBusSvcAdaptorPlugin.so:234, 288 |
| `<interface name="com.ovip.carplay.CarPlayQtService.CarPlayQtServiceInterface">` | libCarPlayDBusSvcAdaptorPlugin.so:236 (embedded SFW XML) |

Binary pins (SHA-256): `libCarPlayQtService.so` =
`a323e24b5acc316739b356d759afb5e1dee0be632633b1437e2731c1dd3a26a6`,
`libCarPlayDBusSvcAdaptorPlugin.so` =
`f4d4c827c10e881ef5470afce5177e5f553dc9a653a2da5a10eee2e6f5e68bef`.

## Open questions (not answerable statically)

- Whether `CarPlayApplication` on the real car ever *re*-registers the name
  after a CarPlay session ends (static shows registration at construction
  only).
- Whether the HMI re-queries the interface on `sgnCPFocusRequested` (no call
  sites beyond the adaptor plugin statically).
- Runtime confirmation would need the owner's supervision lane; out of scope
  for this static pass (no QEMU run in this session).
