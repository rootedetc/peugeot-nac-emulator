# wave5-climate-b4-c2-2026-12-09

Climate L8 variant (c) rerun, post-B17+B18, slot 9, branch `zeron/w5-climate-c2`.
`vehicle_tested=false`, `installable=false`, `installability_verified=false`.

- `run1/` = `/tmp/w5/climate-c-9b` (canonical rerun of the B18 line).
- `run2/` = `/tmp/w5/climate-c-9c` (labelled repeat; an inline-port experiment
  was overridden by `/tmp/nac-tile-diag.env`, see `commands.txt`).
- `summary.json` = machine-readable verdict; `image-sha256.txt` = build pins;
  `commands.txt` = exact commands.

Verdict: variant (c) is **LIVE** (`SENSOR_RENAME_ARMED … once=1`, rename rc=1
after master ownership), the climate app **launched rc=0 with no rc=127** and
**owns `com.ovip.hmi.ClimateService`**. No climate frame: the app's bridge dials
`10.0.2.2:5562` (slot-1 default) while the witness listens on 6362. No-claim on
the frame, with the port plumbing named as the next discriminator.

No QEMU and no lock were left behind.
