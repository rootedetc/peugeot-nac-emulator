# g2 nav, wave-5b, slot 3 (worktree w2-g2-03)

**Verdict: `separate:nav`, no-claim** (expected for nav). `open=false home=false`,
tag `app-timeout`, the Navigation app died `rc=139` (SIGSEGV) after 130 s.
`vehicle_tested=false`, `installable=false`.

## Lane

Same worktree/branch/image as the settings run:
`/private/tmp/nac-wave2/w2-g2-03`, `zeron/w5-g2-settings-nav` from `origin/main`
`8488f9aa`, gate slot 3, `rt.cpio.gz` sha256
`0f390cc80659190de2a212c0e9cbc87c4995904e7f9382643a22bafe5560e9bc`.

## Command (canonical line + appended chain; run dir remapped to lane 3)

```sh
cd /private/tmp/nac-wave2/w2-g2-03 && \
NAC_HOME_CMD_RETRIES=1 NAC_HOME_HKS=1 NAC_HOME_PROBE=0 NAC_HOME_TRACE=1 \
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=3 NAC_RT_CRASH_PRELOAD=1 NAC_RT_MEM=1G \
NAC_RT_NAVCORE_MOCK=1 NAC_RT_NAV_FDT=1 NAC_RT_NAV_HOLDER_BIND=1 NAC_RT_SMP=1 \
NAC_RT_STREAM_PARK=0 NAC_W1_BROKER_HOOK=1 NAC_W1_BROKER_SECS=150 NAC_W1_ONCE=1 \
SIX_APP_WAIT=300 SIX_BOOT_RETRIES=0 SIX_DEADLINE=1800 SIX_HOME_TRACE=1 \
SIX_PREFLIGHT_WAIT=300 SIX_TILE_RETRIES=0 \
NAC_RT_MEM=1G NAC_PROFILE_DET=1 NAC_HOME_CMD_RETRIES=0 \
NAC_HOME_SSW=1,0x24,5 NAC_HOME_SSW_AUTO=0 NAC_HOME_VUC=1 \
NAC_HOME_FILTER_LOG=1 NAC_HOME_EMIT=0 \
sh tools/qemu_gate.sh python3 -u tools/g2_combined.py --tile nav \
--evidence /tmp/w5g2/g2-nav-3
```

## Markers (console-app-timeout.log, committed)

```
qemu-gate: acquired slot 3 (pid 51353)
NAC_MASTER_WAIT owned=1 wait=13s attempt=1 pid=1018 lived=0 comm=UIFwkMasterProc
NAC_TILE_NAV_HOLDER_BIND preload=/tmp/nac/libNacNavHolderBind.so mode=bind trace=0
NAC_TILE_NAV_CRASH bind=preload path=/tmp/nac/libNacCrash.so
NAC_TILE_NAV_STACK launch=NavKitApp reflect=uds:///run/navkit
NAC_TILE_NAV_STACK launch=GenKit
NAC_TILE_NAV_STACK ready=MapMatchedPosition
NAC_NAV_HOLDER LOAD comm=NavKitApp pid=3023 mode=bind module=libNavKit.NDS.so trace_pers=0 trace_fd04=0
NAC_NAV_HOLDER BIND via=shipped_setter holder=0x3ab47344 fake=0x76f549c0 after=0x76f549c0 getter=0x76f549c0 ok=1
NAC_TILE_APP_EXIT tile=nav rc=139 secs=130
NAC_TILE_APP_DIED tile=nav bus=com.ovip.NavigationApplicationService.INavigation
```

Harness stdout (g2-nav-3.wrap.log, committed):

```
G2 nav click=(568,360) queued=True
G2 nav APP TIMEOUT pixels=0
G2 DONE tile=nav pass=False exit=1 tag=app-timeout
```

`g2-verdicts.json`: `verdict=separate:nav separate=true open=false home=false
g2_pass=false`, `home_reasons=["home_witness helpers not staged", "home proof
never ran for this tile"]`.

## Reading / next discriminator

- The holder bind did its job (`BIND ... ok=1`), the stack launched
  (`NavKitApp`, `GenKit`, `ready=MapMatchedPosition`), then the app exited
  `rc=139` after 130 s before delivering a nav frame -> witness `APP TIMEOUT
  pixels=0`. This is the known nav death, now with the bind confirmed.
- No `NAC_RT_CRASH sig=` / backtrace detail was captured for the death even
  though `NAC_RT_CRASH_PRELOAD=1` and `NAC_TILE_NAV_CRASH bind=preload` are
  present; the console only carries `rc=139`. Next discriminator: the nav
  run5-wd watchdog lane (`NAC_RT_NAV_HOLDER_WD=4000`, `NAC_RT_NAV_HOLDER_TRACE=pers`)
  to name hang vs crash, or a crash-preload output path that lands in the
  preserved console.
- `G2 LANE_ENV` absent for the same reason as settings (pinned W1 keys already
  in the canonical env); guest env line shows `NAC_PROFILE_DET=1`,
  `NAC_HOME_SSW=1,0x24,5`, `NAC_RT_NAV_FDT=1`, `NAC_RT_NAV_HOLDER_BIND=1`.
- `NAC_RT_PROFILE_MOCK_DET det=1 single_client=1` present (twice, same
  start/restart shape as settings); `^NAC_PROFILE_MOCK_READY` not preserved ->
  det-stub-live is a no-claim here too.
- `SIX witness exception:` / `G2 witness exception:`: **0 occurrences**.

## Evidence files

`console-app-timeout.log`, `g2-nav-3.wrap.log`, `g2-verdicts.json`,
`SHA256SUMS`.
