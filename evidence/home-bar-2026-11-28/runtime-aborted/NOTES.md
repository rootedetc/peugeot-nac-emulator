# Runtime check attempt — ABORTED, not a pass (2026-11-28 17:0x)

**Status: NOT A PASS. Kept for the record, never counted as evidence of a
working button bar.** No home-bar interaction happened in this run.

## Command

```sh
sh tools/qemu_gate.sh /usr/bin/python3 -u <driver>.py
# driver: combined lane, headless, --tile-router, --home-bar (NAC_RT_HOME_BAR=1),
# NAC_RT_VEHICLE=ice, ports 5555-5561, skip-build
```

(`driver.log` is the full stdout; the driver itself is an ad-hoc gated script,
not committed: it waits for `NAC_RT_COMBINED_CAROUSEL_READY`, then drives the
window's own `BarState` to press MEDIA, HOME and AC.)

## What happened

* The gate was acquired (pid 51506) after the data lane's `climate_witness`
  released it. QEMU started (pid 52388) and the guest booted normally:
  `console.log` reaches `NAC_HMI_START_END` and 82 s of
  `REGREPLY_TICK` heartbeat lines.
* **No `NAC_RT_COMBINED_CAROUSEL_READY`**: the run was terminated before Qt/QML
  finished. `qemu-stderr.log`:

  ```
  qemu-system-arm: terminating on signal 15 from pid 59223 (<unknown process>)
  ```

  The signal came from a process outside this run (pid 59223 is not the driver,
  not `qemu_rt3.py` of this run, and is gone).
* At that moment **two other lanes were running QEMUs concurrently**: the data
  lane's `climate_witness.py --secs 420` and the instant-boot lane's
  `instant_boot.py --mode smoke --deadline 1200` (run dir
  `/tmp/nac-visible-vz2ahtgq`). The shared `/tmp/nac-qemu-gate.lock` was also
  inconsistent (its pid file did not match the running climate witness), i.e.
  the one-QEMU-at-a-time rule was not in effect.
* The driver therefore never pressed a button: `run.json` has empty
  `checks`/`markers`/`frames` and `exit: 143`.

## What this run does show (limits stated)

* The repacked `rt.cpio.gz` boots to the HMI start with the new guest payload
  (`nac/nac-home-bar.sh` packed); nothing in the payload breaks the boot.
* It says **nothing** about the HOME click path, the tile commands or the AC
  probe. Those rest on the offline tests (`tests/test_home_bar.py`) until a
  clean gated run exists.

## Next attempt

Run exactly the same command when no other QEMU is alive (check
`pgrep -fl qemu-system-arm` and that `/tmp/nac-qemu-gate.lock` is absent before
starting). Expected markers in `console.log`: `NAC_HOME_BAR_TILE tile=media`,
`NAC_TILE_APP_LAUNCH tile=media`, `NAC_HOME_BAR_ACK seq=…`, `NAC_TILE_HOME
via=sidebar` (viewer log), `NAC_HOME_BAR_AC_STATUS owner=no`.
