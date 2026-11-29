# climate fleet run7 — NO CLAIM (host-side QEMU termination, report channel broken)

Command (slot 2, gate lock acquired: `qemu-gate: acquired slot 2 (pid 82745)`):

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=2 NAC_RT_SMP=1 \
NAC_RT_DLT=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_SEED_RCT_FACTORY=1 \
sh tools/qemu_gate.sh python3 -u tools/climate_witness.py \
  --out evidence/climate-fleet-run7 --secs 900 --luc-unit ovip-sys-veh-climate \
  --hmi-port 5655 --climate-port 5662
```

`vehicle_tested=false`, `installable=false`.

## What the run proved

| # | marker (in `console.log`) | meaning |
|---|---|---|
| 1 | `guest entry: attempt 1/3: guest confirmed the entry (NAC_ROOTFS_OK) after 927 bytes` | boot clean, entry line under the 1015 B cap |
| 2 | `NAC_RT_COMBINED_HMI_READY=1 first_swap_wait=32s` | HMI real, fast |
| 3 | `NAC_MOCK_NET_MASTER_OWNER=1 name=org.ovip.uifwk` | master owns its name this time (run6 did not) |
| 4 | `NAC_RT_COMBINED_CAROUSEL_READY` (line 724) | carousel real |
| 5 | `CLIMATE_START_BG` (line 754) | **extra.cmd landed** — the launcher start was delivered and echoed |
| 6 | `NAC_PCL_SEED_DONE app=ovip-sys-veh-climate ok=10 fail=0` | the ten `01` fixture keys written through the real PCL client (emulator fixture choice, not the car's coding) |
| 7 | `NAC_MOCK_VEHICLE_SET call=1 n=4 total=4` … `call=1500 n=2 total=7` | a client wrote the sensor plane 1500 times over ~6 min |

## What it did NOT prove

* **No domain ownership.** No `com.ovip.hmi.ClimateHMIService` on the bus, no
  `NAC_TILE_APP_SHOW`, no AC frame, no mirror frame (`nonblack=0 size=0x0`).
* **The 1500 `setSignals` writes are NOT attributed to ClimateApplication.**
  There is no `NAC_MOCK_VEHICLE_REGISTER n=24 ids=407,482,634,…` in this
  console — the registration run6 captured for the climate app. So the writer
  may be another client, and "the app was alive" cannot be claimed from it.
  The launcher's own output went to the guest RAM log and was never fetched
  (see defect 1), so `NAC_TILE_APP_LAUNCH` was not observable at all.

## Why the harness aborted: host-side termination, not a guest fault

* `driver.out`: `CLIMATE SNAPSHOT child-exit nonblack=0 size=0x0` →
  `CLIMATE CHILD_EXIT` → `guest launcher exited (1)`.
* `qemu-stderr.log` is **0 bytes**; no QEMU crash report in
  `~/Library/Logs/DiagnosticReports`; no `jetsam`/`memorystatus` kill in the
  unified log for that window.
* The guest was **healthy at the last console line** (`NAC_MOCK_VEHICLE_SET
  call=1500`), i.e. the VM did not fault, panic or stall.
* My gate released slot 2 correctly and the same lock was taken minutes later
  by another lane (`fleet-wireless`), so nothing was left behind.

Conclusion: the QEMU process was terminated by a signal from another process
during a 3-guest window (swap was 2.6 GiB of 4 GiB). Which process is not
determinable from inside this run — the next run records it (see fix 2).

## Defects found and fixed offline

1. **The guest report never reached the host (real harness bug).**
   The witness starts the launcher as
   `sh nac-tile-apps.sh start climate >/tmp/nac-tile-start.log 2>&1 &`, so every
   plain `echo` in `climate_report` went into that RAM file — the console only
   ever carried `CLIMATE_START_BG`. Even a perfect run would have produced an
   empty report. Fixed: `climate_report` now writes every line to stdout **and**
   `/dev/console` (`cprint()`), so it needs no host command and no probe.
2. **The abort was unattributable.** The witness now writes `child-exit.txt`
   with `poll_child_rc`, whether that is a signal or an exit status, and the
   guest's last console line, and prints `CLIMATE CHILD_EXIT rc=… <why>` plus
   `CLIMATE GUEST_LAST_CONSOLE …`.

## Next run (only when the gate is held)

Same command; the console will then carry the full `NAC_TILE_CLIMATE_REPORT
begin … end` block (watch/exit/applog/stream/Received-signal/presence/bus
names) on the miss path, and `child-exit.txt` will name the killer if it happens
again.

Discriminating observation for the next attempt, in order:
1. does `NAC_TILE_APP_LAUNCH tile=climate pid=…` appear (launcher reached the
   exec at all)?
2. does `NAC_MOCK_VEHICLE_REGISTER … n=24 ids=407,482,634,…` appear (the app
   registered its sensor set)?
3. does `NAC_TILE_CLIMATE_REPORT … --- names` list
   `com.ovip.hmi.ClimateHMIService`?
