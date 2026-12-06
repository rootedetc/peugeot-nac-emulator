# run1 attempt2 — INTERRUPTED, no-claim (B1 dispatch observed, legs 2/3 not observed)

**Run:** 2026-12-06, W1 HOME B1+B2, host_class=owner-mac qemu=11.1.4 slot=2.
**Command:** `NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=2 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 SIX_TILES=apps SIX_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_PROBE=1 NAC_HOME_SSW=1,0x24,5 SIX_BOOT_RETRIES=2 SIX_EVIDENCE=$PWD/evidence/home-2026-12-06/orch-home12-run1 sh tools/qemu_gate.sh python3 tools/six_tile_witness.py`
**Status:** the host witness was stopped (SIGINT, rc=130) by an orchestrator HOLD message ~1 s after the stock HOME command. There is **no HOME verdict** (no `summary.json`, no `SIX_HMI_HOME_COUNT`, no home frame). This file records only what the guest console had already written.
**Honesty:** `vehicle_tested=false`, `installable=false`. Legs 2 and 3 are **no-claim**.

## Boot facts

- Attempt 1 (`orch-home12-run1/`): B8 master never owned (`boot_time_s=191.1`, `PREFLIGHT DEADLINE`, no click). Labelled no-claim / no-master.
- Attempt 2 (this dir): carousel ready, `master_owned=yes after 9s`, Apps open `pixels=4316` (`01-apps-open.png`, nonblack=340207, sequence=14, sha256 3526541d…).

## B1 leg 1 — MET on the stock broker path (markers from `console-interrupted.log`)

```
2273 NAC_HOME_TRACE trigger_command self=0x1365b84 bytes=00000024 hks=1 real=1
2281 NAC_HOME_TRACE trigger_filters self=0x1365b84 cmd=36 flag=0 real=1
2283 NAC_HOME_SSW set=1,36,5 readback=00000001,00000024,00000005
2285 NAC_HOME_SSW readback2=00000001,00000024,00000005 ... filter=0x1365ba0
2291 NAC_HOME_FILTER name=faceplate ret=1 line=0000000f,00000000,00000024,00000005,00000000,013d9940,00000001,00000020
2307 NAC_HOME_FILTER name=ssw       ret=1 line=0000000f,00000000,00000024,00000005,...
2309 NAC_HOME_FILTER_STATE where=ssw_after self=0x1365ba0 +4=1 +8=36 +c=5
2311 NAC_HOME_FILTER name=audio     ret=1 ...
2313 NAC_HOME_FILTER name=displayctx ret=1 ...
2315 NAC_HOME_FILTER name=steering  ret=1 ...
2319 NAC_HOME_TRACE emit_entry self=0x1365b84 out=0x13f1220 in=0x13f1204 real=1
2321 NAC_HOME_TRACE emit_words out=20000000,00000000,b2000000,... in=0f000000,00000000,24000000,05000000,...
2469 NAC_HOME_TRACE filter_ret cmd=36 flag=0 ret=1
2650 NAC_HOME_PROBE flag cmd=36 flag=1 ret=1
```

The second HOME registration (`displayFilterType=0`, output `SOutputLine(0x02,…)`) was correctly vetoed (`displayctx ret=0`), so exactly the registered line whose output is the stock HMI command **0x20** was emitted (`emit_words out=20000000 …`). This is the first run that attributes a dispatch to the HOME line.

## Not observed

- **Leg 2 (B2):** no `runup_cleared` line in this boot; `runup_done … after=0` at 2261 means `HMIMaster[+0x1c9]` was already 0 when `notifyAlive` ran, so the shim's clear branch had nothing to report. Next observation: a boot where the run-up-complete path sets `+0x1c9=1` before the app's `sltAlive` (ssw3 had `runup_cleared prev=1 now=0`).
- **Leg 3 (counted HMI requestShow + home frame):** the witness was killed before the `nac-evidence.sh home apps` dump completed. Separately, the guest printed `NAC_RT_COMBINED_EXIT=139` (HMI exit SIGSEGV) at console line 2491, i.e. during the master's post-dispatch probe. Whether the dispatch caused the HMI crash is **not proven** (the same marker appears in 21 older evidence files). Next observation: rerun with the home evidence dump completing and, if the HMI still exits 139, tail `/tmp/nac-combined-hmi.log` + a crash-reporter backtrace (`NAC_RT_CRASH_PRELOAD=1`).

## Evidence files

- `console-interrupted.log` — full serial console of the interrupted attempt 2.
- `qemu-stderr.log` — host QEMU termination (`signal 15`, witness cleanup).
- `00-carousel.png`, `01-apps-open.png` (+ PPMs; PPMs gitignored) — real captured frames before HOME.
