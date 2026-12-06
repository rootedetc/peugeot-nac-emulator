# spec-home-c run1 — VERDICT: NO-CLAIM (HOME frame written but never read; no counted carousel show)

**Lane:** `zeron/orch-spec-home-c` (worktree `b7cbce/orch-spec-home-c`)
**Run:** one gated Apps/HOME boot, gate slot 1, 2026-12-06T19:31–19:34Z
**Command:** [`run-spec-home-c.sh`](run-spec-home-c.sh) · **Gate:** `qemu-gate: acquired slot 1`
**Honesty:** `vehicle_tested=false`, `installable=false`. No firmware, QML or shipped
binary byte was written; QEMU boots with `snapshot=on`. Base rootfs SHA-256 is
unchanged before/after (`6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`,
[`rootfs-sha256-before.txt`](rootfs-sha256-before.txt) /
[`rootfs-sha256-after.txt`](rootfs-sha256-after.txt)). No QEMU process or gate
lock remained ([`qemu-after.txt`](qemu-after.txt),
[`gate-state-after.txt`](gate-state-after.txt): both empty).

## Verdict

**NO-CLAIM for HOME.** The startup half of the portfolio worked: variant A
(`NAC_RT_AFW_NATIVE=1`, rebuilt shim `d0245bdd…`, `NAC_RT_AEC_DEBUG=0`) owned
`org.ovip.uifwk` on attempt 1 again (2/2 observed under this configuration), and
the Apps tile produced a real shipped `InternetApplication` frame
(`open=true`, `pixels=2560`). The faithful five-byte frame
`{0f,01,24,05,01}` was written with `write_rc=0`, but the master held **no**
`/dev/vuc_key` file descriptor (`vuc_key_fds=0`), the master's command shim
logged **no** `trigger_command`, and the counted carousel
`requestShow name=MenuPopup_GeneralMenuLogic.qml` total stayed at its
pre-command value (1 → 1). No HOME pass and no carousel delta is claimed.

This is a fail-closed result and a precise ingress finding, not a HOME verdict.

## Exact run configuration

```
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=1
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1
NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=1
NAC_RT_CRASH_PRELOAD=1 NAC_RT_STATUSLINE_FORCE=0
NAC_MASTER_OWN_WAIT_SECS=180
NAC_HOME_TRACE=1 NAC_HOME_HKS=1
NAC_HOME_CMD_MODE=vuc NAC_HOME_VUC_NODE=/dev/vuc_key
NAC_HOME_CMD_RETRIES=1
SIX_TILES=apps SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_DEADLINE=1800
sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

The rebuilt guest shim is variant A's verified artifact:
`libNacAfwInit.so` sha256 `d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea`
(7× fixed `mvn r0,#0`, 0× old `mvn r0,#1`). The HOME trace and crash shims are
this branch's pinned artifacts; all hashes are in
[`payload-sha256.txt`](payload-sha256.txt).

## What the run actually observed

| Observation | Evidence |
|---|---|
| One boot, gate slot 1, guest entry confirmed after 765 bytes | `runner.log:1–10` |
| Variant A native AFW loaded the default 8-extension list; no `DLOPEN_FAIL`, no `INST_MISSING`, no `pc=34f49eac` | `console-final-end.log:456–563` |
| `NAC_MASTER_WAIT owned=1 wait=14s attempt=1 pid=1059`; witness preflight `master_owned=yes after 9s (probes=1)` | `console-final-end.log:721`; `runner.log:11–13` |
| Real carousel reached; boot stage measured 91.2 s | `runner.log:14`; `summary.json` `boot_time_s=91.2` |
| Apps tile routed to `InternetApplication` (pid 2902, port 5560) and produced a real 1920×720 `apps` stream frame (nonblack 338451, `pixels=2560`, bridge loaded, GL swap) | `runner.log:15–17`; `summary.json` `open=true`; [`01-apps-open.png`](01-apps-open.png) |
| Faithful frame issued: `NAC_TILE_HOME_CMD_SPEC … frame=0f01240501` | `console-final-end.log:2301` |
| Before the write: `NAC_TILE_HOME_VUC_PRE master_pid=1059 vuc_key_fds=0 node=/dev/vuc_key` | `console-final-end.log:2302` |
| Write itself returned success: `NAC_TILE_HOME_VUC frame=0f01240501 … write_rc=0`; injector printed `sent=1 command=5 client=vehicle-frame mode=vuc` | `console-final-end.log:2303–2304` |
| No `NAC_HOME_TRACE trigger_command` / `trigger_filters` / `filter_ret` anywhere in the run — the frame never reached the master's `CommandManager` | zero matches in `console-final.log` and `console-final-end.log` |
| Counted carousel show before the command: `SIX_HMI_BASE_COUNT=1`; after the command: `SIX_HMI_HOME_COUNT=1` | `console-final-end.log:2292`, `:2382` |
| Witness HOME command wait expired at its 15 s marker window (`ok=False reply=no-output`); the guest's `sent=1` line is present in the captured console afterward | `runner.log:18`; `console-final-end.log:2304` |
| No HMI SIGSEGV and no `NAC_RT_CRASH sig=11`; both crash handlers armed | `console-final-end.log:2385–2386` |

The only `MenuPopup_GeneralMenuLogic.qml` show in the live console is the
startup carousel show (`console-final.log`, one occurrence). The extra
occurrences in `console-final-end.log` are repeated end-of-run dumps of the HMI
log (`SIX_HMI_CRASH` / `SIX_SHOWS`), not new events.

## Why this is not a pass

- `write_rc=0` proves a write succeeded, not that a stock reader consumed the
  frame. The injector's `vuc_key_fds=0` shows the master had not opened
  `/dev/vuc_key`, and the master's own shim logged no `trigger_command` for any
  frame.
- The witness's HOME proof requires `guest_shows > baseline`. Both counts are 1,
  so there is no counted `requestShow` delta.
- The witness's 15 s marker window missed the injector's `sent=1` line, but that
  timing gap is not the failure: even with `home_queued=true`, the missing
  `trigger_command` and the 1 → 1 count would still fail closed.

## Root-cause observation and next discriminating step (not run here)

Observed: the RT combined lane loads only `fec.ko`
(`emulator-rt/guest/rt-start.sh`); the stock `ntw.ko` that creates
`/dev/vuc_key`, `/dev/vuc_key2/3` and `/dev/vuc_sim` (module sha256
`e3ead07d05a05e85ac80d0756b207e3763c99653ba26935d232ce933be2b3a9f`,
`notes/re/home-emit-2026-12-04.md` §3.4) was not loaded in this boot, and no
`ntw` marker appears in the console. The shell redirect then created/opened a
regular `/dev/vuc_key` path in the writable devtmpfs, which accepted five bytes
and returned 0 while no `CommandReader` was attached.

Inference (labelled): the five-byte vehicle ingress needs `ntw.ko` loaded and
`CommandReader` to have the node open **before** the write. The next
discriminating observation is one boot that loads `ntw.ko` before the master
starts, then checks that `/dev/vuc_key` is a character device and
`vuc_key_fds>=1` before issuing the same frame; the pass rule stays the same
strictly larger counted carousel `requestShow`. A guest-only fail-closed guard
in `nac-home-cmd.sh` (refuse to print `sent=1` when `vuc_key_fds=0`) is the
offline follow-up; it was not edited in this one-run task.

## Scope and evidence index

| File | Contents |
|---|---|
| `runner.log` | gate slot, boot, preflight, tile open, HOME result, exit |
| `summary.json` | fail-closed witness summary (`pass=false`, `home=false`, `home_proof=none`) |
| `console-final.log` | live serial console captured at witness finish |
| `console-final-end.log` | end-of-run bounded evidence (AFW init, master wait, VUC markers, HMI shows) |
| `00-carousel.png` | real carousel frame |
| `01-apps-open.png` / `01-apps-home.png` | real Apps stream frame before/after the HOME attempt |
| `host-check.log` | `sh tools/check_host.sh` → `HOST CHECKS PASS` |
| `payload-sha256.txt` | rebuilt AFW shim, HOME trace, crash shim, `rt.cpio.gz` |
| `rootfs-sha256-before.txt` / `-after.txt` | unchanged read-only rootfs |
| `qemu-before.txt` / `qemu-after.txt` / `gate-state-*.txt` | no QEMU or gate lock left |
| `run-spec-home-c.sh` | exact reproducible command |

No blind retry was made: the task was one gated run, and the missing ingress is
labelled as such rather than re-run into a claim.
`vehicle_tested=false`; `installable=false`.
