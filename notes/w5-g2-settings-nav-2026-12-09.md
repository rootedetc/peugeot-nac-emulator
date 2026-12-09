# Wave-5b g2 lane: settings + nav on slot 3 (2026-12-09)

**Lane:** worktree `/private/tmp/nac-wave2/w2-g2-03`, branch
`zeron/w5-g2-settings-nav` from `origin/main` `8488f9aa` (carries the B10
witness fix, merge `7dc37bc7`), gate slot 3.
**QEMU:** two sequential boots, one worktree, slot 3 reused; no QEMU left
running by this lane at the end.
**Honesty:** `vehicle_tested=false`, `installable=false`. Both runs are
emulator-only; the nav run is a no-claim by construction.

## Image

`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` once in this worktree:

| image | sha256 |
|---|---|
| `emulator-rt/images/rt.cpio.gz` | `0f390cc80659190de2a212c0e9cbc87c4995904e7f9382643a22bafe5560e9bc` |
| `emulator-rt/images/rt-stock.cpio.gz` | `ba5526febfbb64a31b8730382a426a170e0f30cc4f86d31915ad2647defa8cce` |

## Per-tile verdicts (accept = `open=True` AND `home=True`)

| tile | open | home | verdict | evidence |
|---|---|---|---|---|
| settings | **True** (pixels=33786, frame sha256 `6645e86e…5bd27067`) | **True** (`counted-requestShow-1`, delta=1, base=1 after=2) | **PASS** | `evidence/g2-2026-12-09-wave5b/settings-slot3/` |
| nav | False (APP TIMEOUT pixels=0, app died rc=139) | False (helpers not staged; proof never ran) | `separate:nav` no-claim | `evidence/g2-2026-12-09-wave5b/nav-slot3/` |

Both boots used the canonical `wave2_launch.py --lane g2 --tiles <tile>
--slot-start 3` env plus, appended at the end of the env prefix,
`NAC_RT_MEM=1G NAC_PROFILE_DET=1 NAC_HOME_CMD_RETRIES=0 NAC_HOME_SSW=1,0x24,5
NAC_HOME_SSW_AUTO=0 NAC_HOME_VUC=1 NAC_HOME_FILTER_LOG=1 NAC_HOME_EMIT=0`
(the launcher names worktree w2-g2-01 / run `g2-<tile>-1`; only `cd` and
`--evidence` were remapped to this lane's w2-g2-03 / `g2-<tile>-3`).

## Marker lines

### settings (PASS)

```
NAC_MASTER_WAIT owned=1 wait=13s attempt=1 pid=1029 lived=0 comm=UIFwkMasterProc
NAC_RT_PROFILE_MOCK_DET det=1 single_client=1     (x2: start + failed restart)
NAC_MASTER_MOCK_DEAD name=com.ovip.afw.ProfileManagement owned=1 pid=629 lived=0 wait=8s
NAC_MASTER_MOCK_RESTART_FAILED name=com.ovip.afw.ProfileManagement owned=1
NAC_HOME_SSW set=1,36,5 readback=00000001,00000024,00000005
NAC_HOME_FILTER name=ssw ret=1 line=0000000f,00000000,00000024,00000005,...
NAC_HOME_VUC SHIM=1 frame=0f01240501 method=commandReceived cm=0x95065c real=1
NAC_HOME_TRACE trigger_command self=0x95065c bytes=0f012405 hks=1 real=1
NAC_HOME_TRACE trigger_filters self=0x95065c cmd=5 flag=1 real=1
NAC_HOME_TRACE filter_ret cmd=5 flag=1 ret=1
HOMEZ b4f6193d PAYLOAD BASELINE show_count=1
HOMEZ b4f6193d PAYLOAD VERIFY show_count=2
G2 settings open=True pixels=33786 frame_sha256=6645e86e…5bd27067 reasons=[]
G2 settings home=True home_proof=counted-requestShow-1 delta=1 frame_nonblack=466755 carousel=130864 fresh=True reasons=[]
G2 DONE tile=settings pass=True exit=0 tag=final
```

### nav (separate:nav, no-claim)

```
NAC_MASTER_WAIT owned=1 wait=13s attempt=1 pid=1018 lived=0 comm=UIFwkMasterProc
NAC_TILE_NAV_HOLDER_BIND preload=/tmp/nac/libNacNavHolderBind.so mode=bind trace=0
NAC_TILE_NAV_CRASH bind=preload path=/tmp/nac/libNacCrash.so
NAC_TILE_NAV_STACK launch=NavKitApp reflect=uds:///run/navkit
NAC_TILE_NAV_STACK launch=GenKit
NAC_TILE_NAV_STACK ready=MapMatchedPosition
NAC_NAV_HOLDER LOAD comm=NavKitApp pid=3023 mode=bind module=libNavKit.NDS.so
NAC_NAV_HOLDER BIND via=shipped_setter holder=0x3ab47344 fake=0x76f549c0 after=0x76f549c0 getter=0x76f549c0 ok=1
NAC_TILE_APP_EXIT tile=nav rc=139 secs=130
NAC_TILE_APP_DIED tile=nav bus=com.ovip.NavigationApplicationService.INavigation
G2 nav APP TIMEOUT pixels=0
G2 DONE tile=nav pass=False exit=1 tag=app-timeout
```

## No-claims and next discriminators

1. **Det-stub READY not preserved (both tiles).** `NAC_RT_PROFILE_MOCK_DET
   det=1` proves the knob reached the guest `hmi-start.sh`; `^NAC_PROFILE_MOCK_READY
   det=1` lives in the stub's guest log `/tmp/nac-profile-mock.log`, which this
   lane does not keep. So "the stub itself ran in det mode" is a no-claim, not
   an INERT verdict. Next: echo the stub log tail into the console (or copy it
   to the evidence dir) in the next lane. The mock also died and failed to
   restart (`NAC_MASTER_MOCK_DEAD` -> `RESTART_FAILED`) in both boots, while the
   master still reached `owned=1`.
2. **`filter_ret` is `cmd=5 flag=1 ret=1`, not `cmd=36`.** With
   `NAC_HOME_VUC=1` the labelled vehicle-frame driver turns the 0x24 press into
   `CommandManager::commandReceived({0f,01,24,05,01})` (the entry point
   `CommandReader` uses); the shipped filters run on the vehicle frame's press
   code 5 and accept it. The stock broker dispatch 36 was also sent
   (`sent=1 reply=ok`). This is the documented emulator-side vehicle-frame
   driver, not a car and not a stock vehicle bus.
3. **`G2 LANE_ENV` absent.** `apply_lane_env()` prints only keys it had to add;
   the canonical env already carried the pinned W1 set, and the guest ran the
   hook (`NAC_W1_BROKER_MASTER_READY`, `sltMainScreenActive`). Absence is the
   "already armed" case here.
4. **Nav crash detail missing.** `rc=139` (SIGSEGV) at 130 s after a successful
   holder bind, but no `NAC_RT_CRASH sig=`/backtrace in the preserved console.
   Next discriminator: the nav run5-wd watchdog lane
   (`NAC_RT_NAV_HOLDER_WD`, `NAC_RT_NAV_HOLDER_TRACE=pers`) to name hang vs
   crash.
5. **Witness exceptions:** `SIX witness exception:` / `G2 witness exception:`
   0 occurrences in both consoles; settings HMI log counters
   `hmi_log_crash=0 hmi_log_sigs=0`.

## Reproduce

See each evidence README for the exact one-line command. Nothing here was
retried; one boot per tile.
