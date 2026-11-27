# carplay-stock-mac1/2/3 — shipped CarPlay stack observed in the stock lane (T-CARPLAY-2, first half)

**Date:** 2026-11-27 22:47–22:52 CET · **Host:** owner Mac, Homebrew QEMU
11.1.3, snapshot=on, `NAC_FULLOS_QUIET=1 NAC_RT_SMP=4`,
`stock_full_boot.py --with-display --timeout 600`.

Observation only. No phone, no simulated device, no drawn UI, no firmware
writes. `vehicle_tested=false`, `installable=false`.

## What was measured

| run | lane | result | CarPlay observation |
|---|---|---|---|
| mac1 | stock lane | **PASS**, 0 failed units | `ovip-sys-conn-carplayapplication.service active=unknown sub=dead`; `com.ovip.carplay.CarPlayQtService owner=0` |
| mac2 | stock lane + explicit `systemctl start` of the unit | **PASS** (2 unrelated failed units) | still `active=unknown` — the unit is **not in this lane's unit pack**, so systemd cannot start it by name |
| mac3 | stock lane + the shipped binary run directly | PARTIAL (host warm-state flake: NSM name missing, stream never connected) | **`NAC_FULLOS_CARPLAY_DIRECT state=alive pid=7589`** — the shipped `CarPlayApplication` starts and keeps running; its own log is empty; `com.ovip.carplay.CarPlayQtService owner=0` |

Also measured in every run:

```
NAC_HMI_QSF pid=<hmi> find_begin query=com.ovip.carplay.CarPlayQtService.CarPlayQtServiceInterface
NAC_HMI_QSF pid=<hmi> find_end   query=com.ovip.carplay.CarPlayQtService.CarPlayQtServiceInterface descriptors=1
```

The shipped HMI's QSF **does** look up the CarPlay Qt service interface and finds
one type descriptor, but no live instance owns the name.

## What this establishes

- The shipped `CarPlayApplication` binary **runs in the emulator** with the same
  offscreen QPA substitution the HMI master/app already use, and stays alive
  without a phone. That is the first runtime observation of the CarPlay track
  (owner goals 4/5/7) in this project.
- The stock systemd unit is not usable for observation here because the lane
  loads a curated unit pack (`preload_units: unit_pack_file = /tmp/sys-uni`)
  that does not contain `ovip-sys-conn-carplayapplication.service`.
- With no phone and no MFi coprocessor, the app neither draws nor claims
  `com.ovip.carplay.CarPlayQtService` — consistent with the feasibility note's
  static verdict (MFi-backed identity path). So "CarPlay service state visible"
  needs either the Qt-service provider side or a later phone-side harness
  (T-CARPLAY-3); nothing here claims a phone session.

## Next (documented, not done)

- Find who provides `com.ovip.carplay.CarPlayQtService` (the QSF type exists in
  the HMI) and observe that provider's state in the lane.
- Then decide between the T-CARPLAY-3 phone-side harness and stopping the track
  at the feasibility verdict.

The direct-run observation is in `emulator-rt/guest/stock-overlay/report.sh`
(`NAC_FULLOS_CARPLAY`, default on; it is a backgrounded diagnostic process, not
a unit, so it cannot add failed units to the P0 gate).
