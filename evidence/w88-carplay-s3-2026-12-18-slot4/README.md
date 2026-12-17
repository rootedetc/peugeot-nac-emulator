# w88-carplay-s3-2026-12-18-slot4 — CarPlay S3 ownership diagnosis run

**When:** 2026-12-18 ~00:38–00:46 local · **slot:** 4 (only slot used) ·
**commit:** `12f4d0d7` + DLT-filter commit · **command:**

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=4 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_ASSETS=/Users/marko/Documents/peugeot NAC_FULLOS_CARPLAY_DIPO=1 \
sh tools/qemu_gate.sh python3 tools/carplay_s3_witness.py \
  --out evidence/w88-carplay-s3-2026-12-18-slot4
```

**Verdict: `owned_interface=false` — reproduced and diagnosed, not fixed.**
The shipped `CarPlayApplication` never takes ownership of
`com.ovip.carplay.CarPlayQtService` in this lane. No fake D-Bus stub was
introduced; the probe only reads.

## What the run proves (console.log, verbatim markers)

- Boot clean: `boot_rc=0`, report-done after 108 s, rootfs SHA-256
  `6c83c8b1…` identical before/after, `snapshot=on` and `-smp 1` in
  `qemu-argv.txt`, slot-4 lock released, no QEMU left.
- DIPO availability seed through the real PCL client:
  `NAC_CARPLAY_DIPO_DONE ok=1 … value=01` (15 RCT copies, PAS owned).
- AEC launch probe: `CPS3_AEC_LAUNCH app_id=5 rc=0`.
- Ownership: `CPS3_PID main=1768 owner=0 mapped=0 iface=0`,
  `CPS3_BUS first= last=`, `NAC_FULLOS_NAME name=com.ovip.carplay.CarPlayQtService owner=0`.
- **Bus connection (new proof):** `CPS3_BUSCONN pid=1768 connected=1
  unique=:1.21` — the app IS connected to the system bus (the older
  `bus_fd=0` heuristic can only ever match the listener socket, never a
  client, so it always read 0; it is not evidence of "no bus").
- **App's own DLT log (new, readable dump):** the shipped app read its
  manifest `/usr/share/ovip/AppFwk/InstalledApplications/CarPlayApplication.xml`
  and **registered with the Application Framework**:
  `ApplicationID 'CarP' registered for PID 1768, Description=This is CarPlay
  Application`, then printed `This is CarPlay Application` — and nothing
  further (no `applogic started`, no `Gui Application is starting:`, no
  `CPAL_` model lines anywhere in the 1.2 MB DLT trace).
- Stage discriminators: `libCarPlayQtService.so mapped=0` and
  `libCarPlayDBusSvcAdaptorPlugin.so mapped=0` (both are dlopen'd on demand,
  so the registration chain never ran); `libCarPlayAL.so`,
  `libCarPlayAppFwkService.so`, `libCarPlayHMILib.so`,
  `libSystemConfigurationService.so` mapped=1 (may be plain DT_NEEDED
  linkage, not executed init); `libATPPluginController.so mapped=0`.
  `CPS3_QMLFD n=0` (no QML file ever opened), journal n=20 (only an early
  Qt sqldrivers plugin scan), 11 threads idle in `poll_schedule_timeout`.

## Interpretation (evidence-backed, limits labelled)

The registration chain that would own the name —
`CarPlayHMICore::initialize()` → `HMIAdaptor::startDBusServer()` →
`CarPlayHMIDBusServer::RegisterService` → `ServiceManager::loadAdaptor(
"CarPlayDBusSvcAdaptorPlugin")` → `registerService(
"com.ovip.carplay.CarPlayQtService")` (decomp/libCarPlayHMILib.c:50715-50721,
decomp/libCarPlayDBusAdaptor.c:507/840) — **never executes**: neither
on-demand library is ever mapped and `GetNameOwner` stays empty.

Ruled out by this run: the probe itself, the unit start, bus addressing
(connected=1), the DIPO availability seed (ok=1 through the real PCL), and
the AEC launch probe (rc=0). The app registers with the AppFwk and then
stalls before the HMI-core construction that precedes `startDBusServer()`;
the exact instruction-level cause inside the shipped binary is **not**
proven (it would need deeper runtime tracing than this task allowed).

Recorded environment facts, not proven causal: the app's entry-gate library
`/usr/lib/ovip/Conn/CarPlay/libATPPluginController.so` is absent from both
shipping rootfs images (SD `rootfs-sd.img` and eMMC `rootfs-emmc.fsn`,
verified by ext4 directory walk and raw directory-entry scan — all string
occurrences are app-binary rodata), so its absence is likely tolerated on
real hardware; and in the display=0 harness lane
(evidence/w88-cwh-capture-2026-12-18-slot4) the same shipped app SIGSEGVs at
~124 s (`crashes.tsv`: `pid=3892 signal=11 pc=37686820`), while in this
display=1 lane it stays alive but idle.

**Recommended next lever:** deliver the AEC launch early (a oneshot that
waits for the app's AEC registration, then calls `onLaunchApplication`)
rather than at report time, and trace the app's post-registration init
(LD_PRELOAD spy on the AppFwk interface acquisition) to name the exact
stall point.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
No firmware/QML/binary bytes were modified; QEMU ran `snapshot=on` through
`tools/qemu_gate.sh` on slot 4 only.
