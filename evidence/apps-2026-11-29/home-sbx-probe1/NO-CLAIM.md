# home-sbx-probe1 — NO-CLAIM (sandbox SMP=1 boot, master never owned → B1/B2 probe never fired)

`vehicle_tested=false`, `installable=false`. One gate slot
(`NAC_QEMU_SLOTS=1 NAC_QEMU_SLOT_PREF=1`, slot-1 ports 5555-5561, probe 5605),
QEMU 10.0.13 (Debian trixie, private no-sudo prefix `~/.local/qemu`,
`NAC_QEMU` + `LD_LIBRARY_PATH` set), `snapshot=on` diagnostic lane, guest
entry confirmed (`NAC_ROOTFS_OK` after an 845-byte entry line — under the
1015 cap). Host: Debian 13 cloud sandbox, 5 vCPU / 6 GiB, `NAC_RT_SMP=1`.

## Exact command

```sh
env NAC_RT_SMP=1 NAC_RT_TCG_THREAD=multi NAC_RT_SYSTEMD_SHIM=1 \
 NAC_RT_SEED_LUC=1 NAC_RT_LUC_SESSION=1 NAC_RT_FAKE_UNITS=1 \
 NAC_RT_SEED_HMI_LUC=1 NAC_RT_SEED_RCT=1 NAC_RT_APP_SERVICES=1 \
 NAC_W1_BROKER_HOOK=1 NAC_W1_ONCE=1 NAC_RT_TILE_LUC_SET_APP=1 \
 NAC_RT_STAT_SPY=1 NAC_RT_DBUS_WATCH=1 NAC_RT_DBUS_WATCH_SECS=3600 \
 NAC_RT_LUC_PROBE=1 NAC_RT_LUC_PROBE_SILENT=1 NAC_RT_DLT=1 \
 NAC_TILE_HOST_HOME=0 SIX_TILES=apps \
 SIX_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_PROBE=1 \
 NAC_RT_STREAM_PARK=0 NAC_RT_DBUS_TRACE=0 \
 SIX_EVIDENCE=evidence/apps-2026-11-29/home-sbx-probe1 \
 SIX_APP_WAIT=900 SIX_HOME_WAIT=180 SIX_DEADLINE=7200 SIX_TILE_RETRIES=0 SIX_DIAG=1 \
 sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

## What happened

- Guest entry OK at 845 bytes; the `NAC_HOME_TRACE=1 NAC_HOME_HKS=1
  NAC_HOME_PROBE=1` preamble exports landed (visible in the console echo and
  `NAC_HOME_TRACE loaded=1` in pids 1195/1200/1203/1207/1209 — the shim
  preloaded into the master and app processes, i.e. **B2's shim built and
  loaded fine**).
- Master guard: `NAC_MASTER_WAIT owned=0 wait=60s attempt=1`, `attempt=2`,
  then `NAC_MASTER_START_FAILED attempts=2` — the B8 class (slow-boot master
  stall) hit on this sandbox; `org.ovip.uifwk` was never owned.
- No tile was ever launched (`NAC_TILE_APP_LAUNCH` absent), so no HOME command
  was sent and **neither B1 probe A (`triggerFilters flag=1`) nor probe B
  (5-byte line replay) executed**. No `runup_cleared` line either (that needs
  an app `notifyAlive`).
- Run stopped by the operator at ~95 min wall (witness still waiting, no
  verdict printed); QEMU terminated, gate lock released, no QEMU left running.

## No-claim

`open`/`home`/`filter_ret`/`runup_cleared`: all unobserved. This run says
nothing for or against B1/B2 — it is blocked by B8 on this host, exactly the
known ~50% sandbox boot instability. Next: one retry at `NAC_RT_SMP=2`
(untested middle ground between the 4-vCPU RCU-stall pattern and the clean
but slow SMP=1), else SMP=1 retry with `tools/master_stall_probe.py` armed
for the B8 attribution.

Evidence files: `console.log`, `qemu-stderr.log` (this dir).
