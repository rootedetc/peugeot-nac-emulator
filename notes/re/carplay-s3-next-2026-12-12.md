# CarPlay S3: why `owned_interface=false` (Slot 5, 2026-12-12)

Evidence base: `evidence/carplay-s3-2026-12-12-slot5/` (commit `e6878776`
drop-in, run from wave42 checkout). Boot itself is clean (`boot_rc=0`,
`rootfs_sha_match=true`, no `NAC_FULLOS_CARPLAY_DIRECT`); the failure is
isolated to the exported-interface witness.

## Exact console lines (boot/console.log)

- `CPS3_PID main=1472 owner=0 mapped=0 iface=0` (probe block, `CPS3_BEGIN`
  .. `CPS3_DONE`)
- `CPS3_BUS first= last=` — no unique-owner poll ever succeeded
- `NAC_FULLOS_NAME name=com.ovip.carplay.CarPlayQtService owner=0`
- `NAC_FULLOS_UNIT unit=ovip-sys-conn-carplayapplication.service active=active sub=running`
- `NAC_HMI_QSF pid=2314 find_end query=com.ovip.carplay.CarPlayQtService.CarPlayQtServiceInterface descriptors=1`
  (HMI-side QSF scan *did* find the interface descriptor)

## What this rules out

- **Not the probe.** `carplay-s3.sh` ran to completion (CPS3 block present);
  `systemctl show -p MainPID` resolved, so the unit was up when sampled.
- **Not the unit file / launch.** The unit is `active sub=running` — systemd
  started the shipped `CarPlayApplication` (Type=notify) and it stayed up.
- **Not packaging.** The QSF descriptor for
  `com.ovip.carplay.CarPlayQtService.CarPlayQtServiceInterface` is present and
  discoverable (`descriptors=1` above), and `libCarPlayDBusSvcAdaptorPlugin.so`
  ships in the image; the failure is at runtime, not a missing file.
- **Not bus addressing.** The unit's `DBUS_SYSTEM_BUS_ADDRESS` /
  `DBUS_SESSION_BUS_ADDRESS` drop-in values are correct (see
  `zz-nac-qemu.conf`); nothing in the log suggests a connect error path ran.

## What the evidence pins down

`mapped=0` is the decisive fact: `libCarPlayDBusSvcAdaptorPlugin.so` was never
mapped into PID 1472. The plugin is only dlopen'd through
`ServiceManager::loadAdaptor` on the `HMIAdaptor::startDBusServer()` path
(`decomp/libCarPlayHMILib.c:36348-36349`, called from the init chain at
`50715-50721`). So the process never got that far — or the load itself
failed. Two candidate causes remain:

1. **Never reached:** `startDBusServer()` is downstream of the availability
   gate (`CCarPlayDiagnosis::readCarPlayAvailability` →
   `readSingleByteKeyFromPCL(..., "ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000", ...)`,
   `decomp/libCarPlayAL.c:38310-38383`). Only an SSW value of 1 proceeds;
   otherwise availability=0 and the app idles without a D-Bus server.
2. **Reached but failed:** `loadAdaptor` could fail on plugin/env resolution —
   but `QT_DEBUG_PLUGINS=1` was armed in the `zz-s3.conf` drop-in for exactly
   this, and the journal produced nothing.

The journal channel is currently blind either way: the probe's
`CARPLAY_JOURNAL` grep returned zero lines, which cannot distinguish "no
matching lines" from "logs go to DLT only, never the journal" (both messages
of that form are DLT-side in the shipped app).

## Next lever (one gated run)

Re-run S3 with the probe extended to answer *why* the plugin is absent, not
just that it is:

- Dump the raw unit journal unconditionally: `journalctl -b -u
  ovip-sys-conn-carplayapplication.service -n 400 -o cat` plus a line-count
  marker — separates "app logged a plugin failure" from "journal is empty".
- Dump `/proc/<main>/wchan`, `State`, and the fd list filtered for
  `system_bus_socket` — distinguishes "app blocked before registration" from
  "app never opened the bus".
- If the journal stays silent, the app never reaches `loadAdaptor`; the
  discriminator then is the availability path: seed the PCL/SSW fixture
  (`ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000`=1) in a follow-up run and watch for the
  registered name. Do not skip straight to seeding — capture the lifecycle
  first so a negative result stays interpretable.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`
throughout; no firmware/QML/binary bytes changed.
