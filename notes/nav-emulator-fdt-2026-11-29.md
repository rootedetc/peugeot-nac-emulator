# NavKitApp factory data tree (emulator-fdt.txt) — offline recovery

Static/offline only. `vehicle_tested=false`, `installable=false`. No shipped
byte modified: everything below either reads the shipped tree or writes a new
file into the guest overlay.

## Why this exists

`libNavKit.NDS.so` + `libConnector.so` carry TomTom's own emulator message:

```
Ensure working folder is set and emulator-fdt.txt is present in it!No device code! Gonna crash now!
```

(`libNavKit.NDS.so` VA `0x286c624`; identical text in `libConnector.so`.) This is
the emulator path: with no real device attached, NavKit reads its factory data
from a **text file in the working folder**. That is upstream of `/run/navkit`
and of the whole user-profile question, so it is the right thing to fix first.

## 1. Working folder

| Evidence | Value |
|---|---|
| `navkit.service` `WorkingDirectory=` | `/media/datastore_rw/nav/navengine` |
| tile launcher (`nac-tile-apps.sh:430`) | `cd /media/datastore_rw/nav/navengine` |
| any `working`/`folder` setting in `etc/navkit/*.xml` | **none** |

So the file is looked up relative to the process cwd, which both lanes set to
`/media/datastore_rw/nav/navengine`. No config key overrides it.

## 2. Parse format — recovered from NavKitApp

`CTextFactoryDataTree` / `CFDTDeviceInformation` live in `/usr/bin/NavKitApp`
(class names at file `0x1fae28`/`0x1fae58`). The device-information reader's
own label/key pairs at file `0x1faca4`–`0x1fadcc` give the schema directly: each
label is followed by its **slash-separated tree path**:

| Label (log text) | Tree path |
|---|---|
| `MUID` | `/features/device-serial` |
| `ExpansionCardId` | `/features/media-id-0` |
| `OTA name` | `/features/ota-name` |
| `GPS firmware version` | `/options/gps/firmware-version` |
| `GPS type` | `/options/gps/type` |
| `Is screen wide` | `/options/screen/is-wide` |
| `IMEI code` | `/options/gprs/imei` |
| `ICCID code` | `/options/gprs/iccid` |

Those eight are the **complete** set of `/features/*` and `/options/*`
literal paths in the binary (exhaustive regex over its strings).

Related evidence that the tree is path-addressed: the sibling
`CFileValueStore` writes `key=`/`valuestore.bin`, and `CFeatureConfigurationLinux`
reads `featureconfiguration.txt` as bare flag lines (`3DLandmarks`,
`3DBuildings`, `OfflineTripLogging`) — i.e. NavKit's factory-side text readers
are simple line-oriented formats, not XML.

**Not established:** the exact line syntax (`/path value` vs `/path=value`),
the node delimiters, and whether a header/footer is required. The binary's two
`Open` diagnostics only report missing-file and open errors, so the format must
be settled by the run's own parse result — see "how the run decides".

## 3. Device code — no shipped source

Honest position: **the shipped tree contains no device code.**

| Searched | Result |
|---|---|
| `etc/navkit/*.xml` (incl. `settings.xml`, `deauville-genkit-config.xml`) | no device/serial/code key |
| `etc/navkit/p4changelist` | only `Change 3404286 on 2023/08/10` |
| `*.meta.xml` | product `P6CNS`, customer `PSA`, version `23.32.4` — product identity, not a device code |
| whole rootfs | no `emulator-fdt.txt` (the firmware ships none; it is the *emulator's* file) |

Therefore every value in the fixture is a **labelled placeholder**, never a
value presented as observed. The fixture header says so, and each field carries
`PLACEHOLDER` in its value so a run log cannot be mistaken for real vehicle data.

## How the run decides

One boot, nav tile, with the fixture staged into the working folder before
`NavKitApp` starts. The discriminator is the app's own first lines:

* `CTextFactoryDataTree::Open : file … does not exist` → the file was not found
  (staging or path wrong), and nothing about the format was learned;
* the crash text `No device code! Gonna crash now!` → found but **without** a
  device code, i.e. the path/key did not bind;
* no `Open` error and no "No device code" → the tree parsed; NavKit proceeds and
  the next diagnostic (NDS init or the profile dependency) becomes the signal.

`NAC_RT_NAV_FDT=1` opt-in stages the fixture; default off, so no other lane's
behaviour changes.
