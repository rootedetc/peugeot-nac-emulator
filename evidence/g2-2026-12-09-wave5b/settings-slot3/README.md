# g2 settings, wave-5b, slot 3 (worktree w2-g2-03)

**Verdict: PASS** (`open=True` AND `home=True`, counted new carousel requestShow 1 -> 2).
`vehicle_tested=false`, `installable=false`.

## Lane

- Branch `zeron/w5-g2-settings-nav`, base `origin/main` `8488f9aa` (carries the
  B10 witness fix, merge `7dc37bc7`).
- Worktree `/private/tmp/nac-wave2/w2-g2-03`, gate slot 3
  (`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=3`).
- Image built once in this worktree with `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`:
  `emulator-rt/images/rt.cpio.gz` sha256
  `0f390cc80659190de2a212c0e9cbc87c4995904e7f9382643a22bafe5560e9bc`
  (`rt-stock.cpio.gz` `ba5526febfbb64a31b8730382a426a170e0f30cc4f86d31915ad2647defa8cce`).

## Command (canonical line from wave2_launch + appended chain; run dir remapped to lane 3)

The `wave2_launch.py --lane g2 --tiles settings --slot-start 3 ... --dry-run
--commands` line names worktree w2-g2-01 and run dir `g2-settings-1`; this lane is
w2-g2-03 / `g2-settings-3`, so only `cd` and `--evidence` were remapped. Env is
the canonical `G2_COMMON` + settings fixture knobs, then the chain appended at
the end of the env prefix:

```sh
cd /private/tmp/nac-wave2/w2-g2-03 && \
NAC_HOME_CMD_RETRIES=1 NAC_HOME_HKS=1 NAC_HOME_PROBE=0 NAC_HOME_TRACE=1 \
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=3 NAC_RT_CRASH_PRELOAD=1 NAC_RT_MEM=1G \
NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_FIXTURE_APPS=ovip-sys-hmi-settings \
NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 NAC_W1_BROKER_HOOK=1 NAC_W1_BROKER_SECS=150 \
NAC_W1_ONCE=1 SIX_APP_WAIT=300 SIX_BOOT_RETRIES=0 SIX_DEADLINE=1800 \
SIX_HOME_TRACE=1 SIX_PREFLIGHT_WAIT=300 SIX_TILE_RETRIES=0 \
NAC_RT_MEM=1G NAC_PROFILE_DET=1 NAC_HOME_CMD_RETRIES=0 \
NAC_HOME_SSW=1,0x24,5 NAC_HOME_SSW_AUTO=0 NAC_HOME_VUC=1 \
NAC_HOME_FILTER_LOG=1 NAC_HOME_EMIT=0 \
sh tools/qemu_gate.sh python3 -u tools/g2_combined.py --tile settings \
--evidence /tmp/w5g2/g2-settings-3
```

## Markers (console-final.log, committed)

```
qemu-gate: acquired slot 3 (pid 48571)
NAC_MASTER_WAIT owned=1 wait=13s attempt=1 pid=1029 lived=0 comm=UIFwkMasterProc
NAC_RT_PROFILE_MOCK_DET det=1 single_client=1
NAC_RT_PROFILE_MOCK_STARTED
NAC_MASTER_MOCK_DEAD name=com.ovip.afw.ProfileManagement owned=1 pid=629 lived=0 wait=8s
NAC_MASTER_MOCK_RESTART reason=not_live name=com.ovip.afw.ProfileManagement what=profile attempt=1
NAC_RT_PROFILE_MOCK_DET det=1 single_client=1
NAC_RT_PROFILE_MOCK_ALREADY
NAC_MASTER_MOCK_RESTART_FAILED name=com.ovip.afw.ProfileManagement owned=1
NAC_HOME_SSW set=1,36,5 readback=00000001,00000024,00000005
NAC_HOME_FILTER name=ssw ret=1 line=0000000f,00000000,00000024,00000005,...
NAC_HOME_VUC SHIM=1 frame=0f01240501 method=commandReceived cm=0x95065c real=1
NAC_HOME_TRACE trigger_command self=0x95065c bytes=0f012405 hks=1 real=1
NAC_HOME_TRACE trigger_filters self=0x95065c cmd=5 flag=1 real=1
NAC_HOME_TRACE filter_ret cmd=5 flag=1 ret=1
HOMEZ b4f6193d PAYLOAD BASELINE show_count=1
HOMEZ b4f6193d PAYLOAD VERIFY show_count=2
```

Harness stdout (g2-settings-3.wrap.log, committed):

```
G2 settings open=True pixels=33786 frame_sha256=6645e86e9fe0a1e8a24b31429bc95048e82616a13287d9458b1a85c54bd27067 reasons=[]
G2 settings HOME dispatch=36 (single) frames_before=None
G2 settings HOME command ok=True sent=1 command=36 reply=ok
G2 settings BLOCKS BASELINE=1 DISPATCH=1 VERIFY=1 token=b4f6193d sent=7
G2 settings home=True home_proof=counted-requestShow-1 delta=1 frame_nonblack=466755 carousel=130864 fresh=True reasons=[]
G2 DONE tile=settings pass=True exit=0 tag=final
```

`g2-verdicts.json`: `verdict=pass open=true home=true g2_pass=true
separate=false home_proof=counted-requestShow-1 show_delta=1`.

## Absences / no-claims (exact)

- `G2 LANE_ENV` is **absent** because `apply_lane_env()` prints only keys it had
  to add, and the canonical env already carried the pinned W1 set
  (`NAC_W1_BROKER_HOOK=1 NAC_W1_ONCE=1 NAC_W1_BROKER_SECS=150`); the guest ran
  the hook (`NAC_W1_BROKER_MASTER_READY`, `sltMainScreenActive` calls). Absence
  here is the "already armed" case, not an inert lane.
- `^NAC_PROFILE_MOCK_READY det=1` is **not in the preserved console**: the stub
  writes it to its guest log (`/tmp/nac-profile-mock.log`), which this lane does
  not preserve. The `NAC_RT_PROFILE_MOCK_DET det=1` line proves the knob reached
  the guest `hmi-start.sh`; whether the stub itself ran in det mode is a
  **no-claim** for this run. Next discriminator: echo the stub log tail into the
  console (or copy it into the evidence dir) in the next lane.
  The same boot shows `NAC_MASTER_MOCK_DEAD ... lived=0` + a failed mock restart
  after the pair; the master nevertheless reached `owned=1`, so this did not
  block ownership but must not be read as a healthy mock.
- `filter_ret` is `cmd=5 flag=1 ret=1`, not `cmd=36`: with `NAC_HOME_VUC=1` the
  labelled vehicle-frame driver turns the 0x24 press into
  `CommandManager::commandReceived({0f,01,24,05,01})` (the entry point
  `CommandReader` uses), so the shipped filters run on the vehicle frame's
  press code 5. The stock broker dispatch 36 was also sent (`sent=1 reply=ok`).
  The counted requestShow delta is the proof, not the marker alone.
- `NAC_HOME_SSW_AUTO flux=` runtime line: **0 occurrences** (the fixed triple
  path was used, no AUTO rewrite).
- `SIX witness exception:` / `G2 witness exception:`: **0 occurrences**.
- Real crash markers (`NAC_RT_CRASH sig=`, `CRASH DETECTED`): **0**; the HMI
  log counters in the VERIFY block are `hmi_log_crash=0 hmi_log_sigs=0`.

## Evidence files

`console-final.log`, `g2-settings-3.wrap.log`, `g2-verdicts.json`,
`01-settings-open.png`/`.ppm` (1920x720 frame, sha256
`6645e86e9fe0a1e8a24b31429bc95048e82616a13287d9458b1a85c54bd27067`),
`01-settings-home.png`, `SHA256SUMS`.
