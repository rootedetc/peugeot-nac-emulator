# CarPlay display profiles — fleet wrap-up (2026-11-29 night)

One-line truth for the morning: **the shim works, the geometry claim is
unproven, and the block is now named** — the shipped `CarPlayApplication` never
gets past its own start-up in the combined lane, so the interposed
`setClientProperties` is never called.

## Proven (markers quoted from committed evidence)

| fact | marker | evidence |
|---|---|---|
| shim loads inside the SHIPPED app | `NAC_CARPLAY_PROFILE_LOADED shim=libNacCarPlayProfile.so profile=full active=1 w=1920 h=720 physW=292 physH=109` | `evidence/carplay-fleet-run2/app-log-deadline.txt` |
| preload chain host→guest | `NAC_RT_CARPLAY_PRELOAD=/tmp/nac/libNacCarPlayProfile.so:/tmp/nac/libNacStreamBridge.so profile=full` | `evidence/carplay-fleet-run2/console-deadline.log` |
| app alive, no crash, no invalid env | `CAPP_PROCS=1`, `CAPP_ERROR=0`, `CAPP_INVALID=0` in 9/9 probes | same console |
| shim build pinned | `libNacCarPlayProfile.so` sha256 `c907a56d…`, source `ff35eccc…`, rebuilt from scratch byte-identical | `python3 tools/prepare_rt.py` 2026-11-29 20:21 |

## No-claim

- **1920x720 / 292x109 declaration: never applied.** `CAPP_APPLIED=0` in 9/9
  probes (run2) and 26/26 (run1) — `setClientProperties` was never called, so
  there is no `NAC_CARPLAY_PROFILE_APPLIED` geometry line.
- **Why (the app's own log, all 9 lines, run2):** after
  `NAC_RT_PBUFFER_CREATED=1920x720 screen=0` the log ends at
  `QInotifyFileSystemWatcherEngine::addPaths: inotify_add_watch failed: No such
  file or directory`. **No CarPlay-model line and no UI line at all** — the app
  never loads its QML, so the AL init path that would call
  `configureDipo` → `setClientProperties` never runs. The lane's display stack
  was also down in that run (`NAC_RT_DISPCFG_FAIL`, `NAC_MOCK_PIDS … hmi=none`,
  `NAC_RT_DISPMGR_TIMEOUT`).
- **Confounder still unexercised:** even with a UI, the shipped availability
  gate reads `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000`, whose coding default is
  `"data":"00"` (override `0x010088b4`, conf archive offset 640473571 in
  `rootfs-sd.img`; strings `readCarPlayAvailabilityKeyFromSSWConfig`,
  `Carplay Feature NOT available`). Platform differs too: the emulator lane runs
  `-platform minimalegl`, the unit `-platform wayland`.

## Changed (commits on `zeron/fleet-carplay-profile`)

- `7f57a7f` — a fresh worktree has no `emulator-rt/images/`; the lane now names
  `python3 tools/prepare_rt.py` instead of dying on a bare `OSError`
  (+ `MissingWorkspaceTest`; tests 45/45).
- `400f5d1` — run2 evidence (NO_CLAIM, 9 probes, app log preserved).
- `7f64dd4` — witness honours the per-slot 55xx shift
  (`NAC_RT_PORT` → HMI/APP ports; slot 2 = 5655/5656) and binds only its two
  listeners, so concurrent QEMUs cannot collide.

## Morning command (needs a slot; nothing else)

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_SMP=1 NAC_RT_PORT=5555 \
CARPLAY_EVIDENCE=evidence/carplay-fleet-run3 CARPLAY_DEADLINE=240 \
  sh tools/qemu_gate.sh python3 -u tools/carplay_combined_witness.py
```

It can only pass if the shipped app gets past its UI start-up; read the app-log
tail first. If the log still ends at `QInotify…`, the next discriminator is a
guest-side probe of the app's own init (entry QML, missing Qt plugin), **not**
another boot of this lane — see `evidence/carplay-fleet-run2/NOTES.md`.

`vehicle_tested=false`, `installable=false`. No QEMU or slot lock was held by
this lane at wrap-up (`slot3` belonged to `master_stall_probe`).
