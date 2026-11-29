# carplay-fleet2-run3 — HARNESS HANG (no CarPlay claim), but a real HMI frame

**When:** 2026-11-29 21:33–21:47 · **lane:** combined (`NAC_RT_MODE=combined`,
real `HMIInternalApplication` + real `CarPlayApplication` child)
**Command actually run:**

```
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=2 NAC_RT_SMP=1 \
CARPLAY_EVIDENCE=evidence/carplay-fleet2-run3 CARPLAY_DEADLINE=900 \
sh tools/qemu_gate.sh python3 -u tools/carplay_combined_witness.py
```

**Verdict:** `CARPLAY WITNESS NO_CLAIM applied=False geom=- hmi_frame=False
first_nonbridge=-` — and the **witness hung**, so this is
`no-claim / harness hang`, not a CarPlay result. The lead killed the witness and
the QEMU (`driver.out` stops at `carplay witness: app pid seen`).

## Two harness facts about this run (not CarPlay)

1. **Slot policy was NOT in force.** This worktree's `tools/qemu_gate.sh`
   predates the multi-slot gate (merge base `99cef55`), so
   `NAC_QEMU_SLOTS/SLOT_PREF` were ignored: the legacy lock
   `/tmp/nac-qemu-gate.lock` was taken and the witness printed
   `carplay witness: slot=1 ports=5555-5561`. The lead has since patched the
   gate so legacy and numbered runs exclude each other; any rerun from this
   worktree must first take the current gate (slot 2 → 5655..5661).
2. **The hang was the arming of `extra.cmd`.** The closing probe
   (`CAPP_PROBE`, then `CAPP_LOG`) is read back from `console.log`; the guest
   was still echoing the wrapped probe line when the serial pipe stopped
   (`tail` of `console-guest-exit.log` ends mid-`DSC_PROBE`). `console()` then
   never changed, so the log dump slept forever and the deadline could not be
   reached either (it is only checked after a probe returns). Fixed in
   `tools/carplay_combined_witness.py` by `console_watchdog()`: the lane ends
   itself (`serial-lost`) only when the console has been static for at least
   the app deadline **and** the QEMU child has exited — a slow guest alone
   never trips it.

## What IS proved by this run (real guest, real pixels)

The combined lane **does** bring the real HMI up next to the app child:

| marker | line (console-guest-exit.log) |
|---|---|
| master | `NAC_MASTER_WAIT owned=1 wait=32s attempt=1` |
| HMI pid | `NAC_RT_COMBINED_HMI_PID=1712`, `pidof HMIInternalApplication` → `1714` |
| first swap | `DSC_FIRST_SWAP=1`, `NAC_RT_COMBINED_HMI_READY=1 first_swap_wait=55s` |
| carousel | `NAC_RT_COMBINED_CAROUSEL_READY`, `DSC_CAROUSEL_WIN=1` |
| DispMgrDaemon | `DSC_DISPMGR=876` (running) |
| DisplayConfigurationService | `DSC_DISPCFG=` (still not running — non-fatal) |

**Real HMI frame:** `frames/hmi.png` / `frames/hmi.ppm` (1920×720, stream seq 4;
identical composite in `frames/composite.png`). Decoded PNG pixel scan:
**466,755 non-black pixels of 1,382,400** (carousel artwork, not host-drawn).
The previous summary printed `hmi_frame=False` only because the manifest carries
no pixel counts; the witness now records `nonblack` per stream itself.

## The CarPlay app in this same run

- `NAC_RT_COMBINED_APP_PID_1=2237 app=/usr/share/ovip/CarPlayApplication/CarPlayApplication port=5556`
- `CAPP_PROCS=1` (alive), `CAPP_LOADED=1`, `CAPP_APPLIED=0`, `CAPP_ERROR=0`
- App log (unchanged across probes): bridge preload, `NAC_RT_STREAM_CONNECTED=10.0.2.2:5556`,
  `NAC_RT_HOOK_eglCreateWindowSurface`, `NAC_RT_PBUFFER_CREATED=1920x720 screen=0`,
  then `QInotifyFileSystemWatcherEngine::addPaths: inotify_add_watch failed…`.
  **No app stream frame was delivered** (`carplay` stream = `{}` in the manifest),
  so there is still **no first non-bridge line** to report: that question stays
  open, not answered.

## Ordering in this run (corrects the earlier "124 s later" reading)

`HMI_READY` was already true when the app child started
(`hmi_ready_minus_app_pid_s = -0.1`), and the app still never reached its own
UI. So "app Qt init beat the HMI" is **not** the generator of the stall; the
app stuck after `eglCreateWindowSurface` while the HMI was up and swapping.

## Next discriminating observation (needs a slot, slot 2)

One boot with the fixed witness from the current gate:

```
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=2 NAC_RT_SMP=1 \
CARPLAY_EVIDENCE=evidence/carplay-fleet2-run4 CARPLAY_DEADLINE=240 \
sh tools/qemu_gate.sh python3 -u tools/carplay_combined_witness.py
```

Read in order: (1) `DSC_*` line set at the **first** probe — HMI pid, first swap,
carousel window; (2) whether the `carplay` stream produced any frame; (3) the
app log's full 40 lines (`app_log_lines` in `summary-*.json`) to name the first
non-bridge line. If the app log is still 8 lines ending at `QInotify…`, the next
question is whether its GUI thread ever swaps (add a swap counter to the bridge
probe), not another CarPlay configuration knob.

`vehicle_tested=false`, `installable=false`.
