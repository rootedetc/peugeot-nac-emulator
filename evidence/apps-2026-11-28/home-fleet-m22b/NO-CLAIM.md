# home-fleet-m22b — NO-CLAIM (the boot never reached the app or HOME)

`vehicle_tested=false`, `installable=false`. One QEMU, diagnostic lane, through
`tools/qemu_gate.sh` (gate acquired pid 31593, QEMU pid 31599, lock released,
no QEMU left running).

## What the run actually did

The run stopped **before** the app: the master never owned `org.ovip.uifwk`.

```
NAC_HOME_TRACE_PRELOAD path=/tmp/nac/libNacHomeTrace.so      (payload OK)
NAC_MASTER_PROBE t=702 socket=1 listnames=1
NAC_MASTER_BUS_WAIT wait=0s ready=1
NAC_MASTER_START attempt=1 t=702 fake_unit=ovip-sys-hmi-uifwkmasterprocess.service
NAC_MASTER_PID attempt=1 pid=842
NAC_MASTER_WAIT owned=0 wait=60s attempt=1
NAC_MASTER_RETRY reason=not_owned attempt=2
NAC_MASTER_START attempt=2 t=1795513320 ...
NAC_MASTER_PID attempt=2 pid=1306
NAC_MASTER_WAIT owned=0 wait=60s attempt=2
NAC_MASTER_START_FAILED attempts=2
NAC_W1_BROKER_MASTER_ABSENT wait=30s
NAC_MOCK_BROKER_GATE master=0 broker=0 hmi=1 attempt=31 traffic=0
```

`NAC_MOCK_PIDS` shows a master PID alive at every sample (842, then 1306) while
`PRE_MASTER_STATE=ABSENT` / `NAC_MOCK_NET_MASTER_OWNER=0` throughout: the
process lived but never took the bus name. This is the known slow-boot state,
not a HOME-path result.

```
SIX RUN SUMMARY tile=apps boot_time_s=191.2 master_owned=False ckey_save=na
  tile_click_queued=False slt_msa_replies=0 slt_msa_non_ok=0 app_launch=False
  slt_alive=False swap=False stream_connected=False pixels=0
  home_proof=none home_cmd=False home_guest=False open=False home=False
SIX PREFLIGHT DEADLINE after 120s (probes=10, no OWNED); no click, no-claim
```

The preflight gate did its job: with no master it did not click, so no HOME
command, no `hks_enable`, no `filter_ret`, no `carousel_cmd` and no counted
MenuPopup delta exist for this boot. `summary.json` → `"no_claim": true`.

## What this run DOES and DOES NOT show

- **Does**: the HMI-side preload wiring loaded in the real HMI process —
  `NAC_HOME_TRACE_PRELOAD_HMI=/tmp/nac/libNacHomeTrace.so` and
  `NAC_HOME_TRACE loaded=1 pid=4227` (the HMI), `NAC_RUNUP_HOLD loaded=1`.
  The packed shim was verified byte-identical to the new build before boot
  (sha256 `ed5ae1a1…b179bc`, extracted from `rt.cpio.gz`).
- **Does not**: anything about HOME, `req_reassert`, `carousel_cmd` or the
  `+0x54` gate. Those markers require the app to be open and a command
  injected; neither happened.
- **Not attributable**: the master never owning the name matches the known
  boot instability on a loaded host (`boot_time_s=191.2`); this run alone
  cannot say whether the new `LD_PRELOAD` in the HMI contributed, because in
  the same window the master failed on its **first** start (before any HMI was
  launched) and its own stderr log was not preserved for this attempt.
  The master-log probe (`/tmp/nac-hmi-master.log`) was empty and the
  combined HMI log was not collected because the witness aborted at preflight.

## Next discriminating observation

Re-run the identical command on a quiet host (target `boot_time_s` ≲ 90 s,
`PRE_MASTER_OWNED=boolean true`). Discriminators, in order:

1. `NAC_MASTER_WAIT owned=1` before the carousel → gate open, then read
   `notify_req` / `req_reassert` / `start_luc` and the counted
   `SIX_HMI_BASE_COUNT` → `SIX_HMI_HOME_COUNT` pair.
2. If `owned=0` repeats while the A/B control (same command,
   `NAC_HOME_TRACE=0`) owns the name, the HMI preload is implicated; the
   preload is a single `printf` behind the env gate, so that outcome would be
   a harness finding, not a firmware finding.
