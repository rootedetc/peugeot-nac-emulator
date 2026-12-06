# spec-home-b run1 — VERDICT: NO-CLAIM (B8 no-master; HOME frame never sent)

**Lane:** `zeron/orch-spec-home-b` (worktree `b7cbce/orch-spec-home-b`)
**Run:** one gated Apps/HOME boot, slot 1, 2026-12-06T19:05–19:12Z
**Command:** [`run-spec-home-b.sh`](run-spec-home-b.sh) · **Gate:** `qemu-gate: acquired slot 1`
**Honesty:** `vehicle_tested=false`, `installable=false`. No firmware, QML or shipped
binary byte was written; QEMU boots with `snapshot=on`. Base rootfs SHA-256 is
unchanged before/after (`6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`,
[`rootfs-sha256-before.txt`](rootfs-sha256-before.txt) /
[`rootfs-sha256-after.txt`](rootfs-sha256-after.txt)). No QEMU or gate lock was left
running.

## Verdict

**NO-CLAIM.** The one boot reached the shipped carousel, and both opt-in
observability paths were armed, but the master never owned `org.ovip.uifwk`
(`NAC_MASTER_START_FAILED attempts=2`). The witness therefore stopped at preflight
after 120 s / 9 probes, never clicked Apps, and never invoked the guest HOME
injector. The faithful five-byte frame `{0f,01,24,05,01}` was **not** written at
runtime, no counted post-command carousel `requestShow` exists, and no crash occurred
for the crash-PC capture to report.

This is a fail-closed result, not a HOME pass and not a crash-site result.

## Exact run configuration

```
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=1
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1
NAC_RT_CRASH_PRELOAD=1 NAC_RT_STATUSLINE_FORCE=0
NAC_HOME_TRACE=1 NAC_HOME_HKS=1
NAC_HOME_CMD_MODE=vuc NAC_HOME_CMD_RETRIES=1
SIX_TILES=apps SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_DEADLINE=1800
sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

The injector's `vuc` mode is the existing `nac-home-cmd.sh` path, extended with the
car's own ingress: `printf '\017\001\044\005\001' > /dev/vuc_key`. The bytes set the
shipped SSW triple to `(1,0x24,5)`, matching the carousel's registered line
`0f,00,24,05,00`; the four-byte broker path always rewrites byte[1] to 0 and cannot
express it. The exact bytes and the opt-in gate are covered offline by
`tests/test_home_trace.py::HomeInjectorVucModeTest` (the writer was verified against
a temporary node: `0f 01 24 05 01`).

## What the run actually observed

| Observation | Evidence |
|---|---|
| One boot, gate slot 1, guest entry confirmed after 745 bytes | `runner.log` lines 1–10 |
| Carousel ready at 218.3 s | `runner.log:12`; `console-no-master.log:2464` (`NAC_RT_COMBINED_CAROUSEL_READY`) |
| Master ownership never acquired: attempt 1 and 2 `owned=0`, then `NAC_MASTER_START_FAILED attempts=2` | `console-no-master.log:729,901,903` |
| Witness preflight stopped with `master_owned=False`; no tile click, no HOME command | `runner.log:13–15`; `summary.json` `"tag": "no-master"`, `home_cmd=false`, `home_proof="none"` |
| HMI crash reporter requested and armed | `NAC_RT_HMI_CRASH_PRELOAD=1` (`console-no-master.log:2364`); `NAC_RT_CRASH_HANDLER_ARMED comm=HMIInternalAppl` ×2 (`console-no-master-end.log:4106–4107`) |
| HOME trace shim loaded in the real master/HMI | `NAC_HOME_TRACE loaded=1` ×10 (`console-no-master.log`) |
| No five-byte HOME frame was sent | zero `NAC_TILE_HOME_VUC` and zero `NAC_TILE_HOME_CMD` markers in either console log |
| No crash PC/LR report | zero `NAC_RT_CRASH sig=11` lines; the HMI stayed alive and the master stall is ownership, not a SIGSEGV |
| Startup HMI show is not HOME | one `NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml` from the welcome sequence (`console-no-master-end.log:4041`), with no pre-command baseline/command pair; it is not counted |

The HMI ended up alive long enough for `nac-evidence.sh finish` to dump the HMI
log and the armed crash handler; the master never took its bus name and was
restarted once by the stock guard. The witness's fail-closed preflight correctly
refused to click.

## Why this is not a pass

- `home_queued` requires a fresh `NAC_TILE_HOME_CMD sent=1`; none was emitted.
- The HOME proof rule requires a counted `requestShow` total strictly larger than
  the pre-command count. No command and no post-command count exist.
- Crash-PC capture is diagnostic only; an armed handler without a fault is not a
  crash result.

## Next discriminating observation (not run here)

A **master-owning** boot with the same one-boot command, then the existing
witness sequence. The startup blocker (B8 master-init/ownership) is independent of
the HOME frame; the next run must first show
`NAC_MASTER_WAIT owned=1` (or the witness's OWNED preflight) before the Apps click.
If that boot reaches Apps and the HMI dies with 139, read:
`NAC_RT_CRASH sig=11 comm=HMIInternalApplication ... pc=... tid=...` plus
`NAC_HOME_TRACE hmi_sig_in` / `hmi_restart_timer` and the counted
`NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml` delta. Only a
strictly larger count is a HOME pass.

No blind retry was made: the task was one gated run, and a no-master boot is
labelled as such rather than re-run into a claim.

## Evidence index

| File | Contents |
|---|---|
| `runner.log` | gate slot, boot, preflight deadline, summary lines, exit |
| `summary.json` | fail-closed witness summary (`pass=false`, `no_claim=true`, `tag=no-master`) |
| `console-no-master.log` | full boot console: master attempts, crash preload, carousel ready |
| `console-no-master-end.log` | end-of-run bounded evidence: HMI log, armed crash handler, shows |
| `zz-final.png` | last captured frame (startup/carousel state; no Apps frame was taken) |
| `host-check.log` | `sh tools/check_host.sh` → `HOST CHECKS PASS` |
| `payload-sha256.txt` | built `libNacHomeTrace.so`, `libNacCrash.so`, `rt.cpio.gz` |
| `rootfs-sha256-before.txt` / `-after.txt` | unchanged read-only rootfs |
| `run-spec-home-b.sh` | exact reproducible command |
