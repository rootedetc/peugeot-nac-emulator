# carplay-fleet-run2 — NO_CLAIM, and the app's log names the block

**When:** 2026-11-29 20:35–20:41 · **slot:** one gated boot (gate acquired, released;
no QEMU left).
**Command:** `CARPLAY_EVIDENCE=evidence/carplay-fleet-run2 CARPLAY_DEADLINE=240 \
sh tools/qemu_gate.sh python3 -u tools/carplay_combined_witness.py`
**Runtime:** full `python3 tools/prepare_rt.py` in this worktree (rc=0, 20:21,
`rt.cpio.gz` 49,646,295 B; shim `c907a56d…` byte-identical to the pinned build).
**Verdict:** `CARPLAY WITNESS NO_CLAIM applied=False geom=-`

## Console (verbatim, from console-deadline.log)

```
NAC_RT_CARPLAY_PRELOAD=/tmp/nac/libNacCarPlayProfile.so:/tmp/nac/libNacStreamBridge.so profile=full
NAC_RT_COMBINED_APP_PID_1=… app=/usr/share/ovip/CarPlayApplication/CarPlayApplication port=5556
CAPP_LOADED=1
CAPP_APPLIED=0
CAPP_ERROR=0
CAPP_INVALID=0
CAPP_PROCS=1
```

`CAPP_PROCS=1`: the shipped `CarPlayApplication` was **alive** the whole way; it
did not crash. `CAPP_APPLIED=0` in every probe; the deadline (240 s after the
app pid) expired first.

## The app's own log — all 9 lines (app-log-deadline.txt)

```
NAC_RT_BRIDGE_LOADED
NAC_CARPLAY_PROFILE_LOADED shim=libNacCarPlayProfile.so profile=full active=1 w=1920 h=720 physW=292 physH=109 (0 = passthrough of the stock value)
NAC_BRIDGE_CONNECT attempt=1 rc=0 target=10.0.2.2:5556
NAC_RT_STREAM_CONNECTED=10.0.2.2:5556
NAC_RT_HOOK_eglCreateWindowSurface
NAC_RT_PBUFFER_CALL=1920x720 screen=0
NAC_RT_PBUFFER_CREATED=1920x720 screen=0
QInotifyFileSystemWatcherEngine::addPaths: inotify_add_watch failed: No such file or directory
```

## What that names (Fact vs Inference)

- **Fact:** the app log contains **no `CPAL_MngrModel ::` debug line**, no
  `setClientProperties`/`widthPixels` log, and no QML/`..ml` or
  `.ptf` load line — none of the app's own startup chatter beyond the bridge
  and the preload. **Inference:** the shipped app has not got as far as its own
  Qt/QML UI; nothing in its log comes from the app's CarPlay model. The AL only
  reaches `configureDipo` through the HMI-connection path, so with no UI and no
  HMI connection the interposed call is never made. This is exactly the shim-independent block hypothesis from
  notes/carplay-display-profiles-2026-11-28.md §4b, now **observed in the app's
  own log** rather than inferred from the console.
- **Fact:** the shim is fine: `NAC_CARPLAY_PROFILE_LOADED … profile=full
  active=1 w=1920 h=720 physW=292 physH=109` proves the constructor parsed the
  env **inside the shipped binary**; the interposed call is simply never reached.
- **Fact:** the lane never got the display stack up in this run:
  `NAC_RT_DISPCFG_FAIL`, `NAC_MOCK_PIDS t=160s master=1291 hmi=none`,
  `NAC_RT_DISPMGR_TIMEOUT` — the same display-lane failure that makes the stock
  lane B7. This is a second, independent block on the same dependency: without
  a display, the app cannot create the surface its HMI UI needs.

## Confounder (config), for the record — not exercised here

Even with a UI, the AL's pre-ALE availability gate reads
`ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000`, which ships `data":"00"` (override
`0x010088b4`; conf archive offset 640473571 in `rootfs-sd.img`; logic strings
`readCarPlayAvailabilityKeyFromSSWConfig` → "Carplay Feature NOT available").
Committed m21b consoles show
`get_db_context => resource not in PRCT … ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000`.
So a future `CAPP_APPLIED=0` must be read against **three** stacked gates:
app UI → HMI connection, DIPO telecoding, platform switch
(`-platform minimalegl` here vs `wayland` on the unit).

## Next discriminating observation

Do not add another witness run of this lane: it cannot reach the AL until the
combined lane's display stack (`DISPCFG`/`DISPMGR`, `hmi=none`) comes up. The
next useful observation is a run where the console prints a real HMI pid and a
frame, then read the app log for its **first non-bridge line** — if that line
is a `CPAL_MngrModel ::` entry we can judge the telecoding gate; if the log
still ends at `QInotify…`, the app's UI init is blocked earlier still.
