# Fleet brief — 2026-11-29 evening (lead: main chat)

You are one of ten agents finishing this emulator. Read this file first, then
your own task section in the spawn message. The lead integrates; you own one
work package in one git worktree.

## Hard rules (non-negotiable)

- `vehicle_tested=false`, `installable=false`. Never fake a render, a frame, a
  D-Bus reply or a pass. No host-drawn UI, no pre-rendered screens.
- Never write firmware, NAND, eMMC or SWL bytes. Guest-only overlays/env and
  host-side tools only.
- **QEMU slots (owner directive 2026-12-06, host-class verified): up to TEN
  concurrent QEMUs on the owner Mac** (24 GiB RAM / 10 cores / 264 GiB free
  disk; `hw.memsize` 25,769,803,776 B). Always run through
+  `sh tools/qemu_gate.sh …` with
  `NAC_QEMU_SLOTS=10`; the gate assigns you `NAC_QEMU_SLOT=1..10` and
  `NAC_QEMU_MAX_HOST_SLOTS` can cap a smaller host. Do NOT start a
  QEMU until the lead messages you `GO`. Send `READY <task> cmd=<one line>
  eta=<min>` and wait. Leave no QEMU and no slot lock.
  The 2026-11-29 "three QEMUs" rule was the old 4 GiB cloud sandbox, not this
  Mac.
- **Every lane EXCEPT fleet-instant sets `NAC_RT_STREAM_PARK=0`.** With the
  default, `qemu_rt3` adds a `hostfwd tcp::<base+50>` to every boot; two lanes on
  one slot then collide on that host port (this cost data run4 a boot). Only the
  instant-boot lane needs the park probe.
- **Capacity (host-class qualified, 2026-12-06):** on the owner Mac
  (24 GiB / 10 cores) the target is 10 concurrent QEMUs at `NAC_RT_MEM=1G`
  guest RAM each (measured host RSS ~1.2-1.6 GiB per booting TCG guest, so a
  ~20 GiB budget with margin); with a `prepare_rt` build running use two
  slots. The historic "three guests + a build SIGKILLed QEMU at 2.6 GiB swap
  of 4 GiB" observation was the old 4 GiB cloud sandbox, not this host. The
  gate refuses to exceed `NAC_QEMU_SLOTS` live QEMUs, including children that
  outlived their lock.
- **Port discipline per slot** (avoid collisions): add `100*(slot-1)` to every
  55xx port you set - slot 1 keeps 5555/5560, slot 2 uses 5655/5660, slot 3
  uses 5755/5760. Use `NAC_RT_STREAM=10.0.2.2:<5555+100*(slot-1)>`, and shift
  `--ports`/tile ports the same way. In a multi-slot window use
  `NAC_RT_SMP=1` so ten TCG guests do not starve the 10-core host.
- Work only in your own worktree (given in your prompt), on branch
  `zeron/fleet-<name>`. Small commits, push after each meaningful step.
  Never force-push, never edit `GOALS.md`, `notes/STATUS-*.md` or
  `notes/INDEX.md` (lead-owned).
- Host builds (`python3 tools/prepare_rt.py`) are expensive: do them only right
  before a granted runtime slot, not during offline prep.
- If a run fails or is inconclusive, label it `no-claim` with the evidence path
  and say what the next discriminating observation is. No retry-guessing.

## Where we are (2026-11-29 evening)

- **Boot instability**: fixed by the master guard in `hmi-start.sh`
  (`NAC_MASTER_PROBE` → `BUS_WAIT` → `START` → `WAIT owned=1`, one retry).
  Guarded runs own `org.ovip.uifwk` in 28–35 s. `apps-m20/m21b` booted fast and
  opened the app (`pixels=4316`).
- **Apps HOME**: the HKs event guard was the blocker; the opt-in shim
  (`NAC_HOME_HKS=1`) calls the stock `CommandManager::setHksEnabled(true)` and
  `trigger_command` now shows `hks=1`, `trigger_filters` runs. HOME is ONE step
  from closing: the filter/dispatch stage (`filter_ret`, registered input-line
  words, `sgnInputCmdReceived`).
- **Status line**: CarInfo owns `com.contiautomotive.carinfo` before the HMI
  starts (ordering gate) and `GetDateTimeStatus` returns 1, but TimeGroup never
  receives a status update (`status_updated` never fires) and its labels stay
  `vis=0`. Probe ABI bugs fixed; `layout23` (no connect interposer, getinterface
  + status_updated + CarInfo DateTime introspection) is prepared.
- **Climate**: the app runs and writes the sensor plane but never owns
  `com.ovip.hmi.ClimateHMIService`; run5/run6 no-claim. Probes moved off the
  serial console into a guest-side `climate_report`; `setSignals` is stateful
  and observable; run7 ready.
- **Instant boot**: cold boot 65–84 s; `savevm 0.33–0.46 s`, VMState 404–432 MiB
  valid; same-process `loadvm 0.18 s`. Post-restore the guest is **silent**
  (0-byte console, no frame); parked snapshots can never be released through
  the restored UART. Candidate fix: a release byte on the stream port
  (serial-ACK probe) or a bridge-internal release timer.
- **Payload native menu**: LAYOUT PASS in the real HMI (sister repo).
- **CarPlay**: the display-profile shim loads inside the shipped app
  (`CAPP_LOADED=1`, 26/26) but `CAPP_APPLIED=0` — geometry unproven. Wireless is
  config-gated (`ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000` etc. default `00`); the
  emulator can only prove the shipped Ethernet/Bonjour path.
- **Known traps**: the serial entry line accepts ~1015 bytes (the harness now
  splits diag env into a preamble; keep commands short). The restored UART does
  not echo. The guest shell stops consuming `extra.cmd` after the tile start.
  `pclKeyWriteData` returns bytes written (`rc > 0` is success).

## Your deliverable

A short report to the lead: what you proved (with evidence paths and exact
marker lines), what is no-claim, what you changed (commit ids), the exact
next-run command, and whether you need a runtime slot. Then stop.
