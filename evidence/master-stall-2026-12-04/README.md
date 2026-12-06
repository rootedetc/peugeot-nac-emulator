# Master-stall probe — 2026-12-04/05 (B8, attribution lane)

Read-only observer runs of `tools/master_stall_probe.py` on the owner Mac.
Each boot is `NAC_QEMU_SLOTS=3` gated (via `sh tools/qemu_gate.sh`), the SD
rootfs opens with `snapshot=on`, nothing is written to firmware/NAND/eMMC/SWL.
`vehicle_tested=false`, `installable=false`.

Host class: owner Mac (Apple Silicon), QEMU 11.x. These 2026-12-04/05 JSONs did
not record the exact QEMU version (the `host_class=owner-mac qemu=11.1.4`
label started on 2026-12-06); treat them as owner-Mac-class historical runs.

## Run table

| Probe | Alt | Result | Claim |
|---|---|---|---|
| `probe-a1` | A | master crashed `sig=11 pc=34f49eac` in `ld-2.18.so` (base `0x34f40000`); no ownership | crash reproduced (diagnosis only) |
| `probe-a2` | A | `owned=0` both attempts, master gone before the verdict (`lived=0`) | stall reproduced; **no dump** |
| `probe-a3` | A | early SIGUSR1 signalled, master gone (`DUMP_EARLY gone … n=2`) | stall reproduced; **no dump** |
| `probe-a4` | A | 3 early signals, UART kept only `MS_DUMP_END` | stall reproduced; dump transport needed the file |
| `probe-a5` | A | **dump captured, written to `/tmp/nac-master-dump.log`, fetched host-side** | SUCCESS (mechanical path) |
| `probe-e1` | E | control: `owned=1` in 38 s; `/proc/<pid>/maps` samples | healthy control + load bases |
| `probe-f1` | F | `owned=0`, master gone; fault observer never printed READY | fault observer **NOT proven** |

## Proven — the SIGUSR1 dump path end to end (probe-a5)

Chain: stall detected → SIGUSR1 into the live master → observer block appended
to `/tmp/nac-master-dump.log` → probe `cat`s the file through `extra.cmd` →
compact `MS_DUMP_ONE` line lands in `probe.json`. Exact markers:

```
NAC_MASTER_DUMP_EARLY signalled=1 pid=1516 n=1
MS_DUMP_BEGIN pid=1516 sig=10 n=1 pc=0xeef1fa10 lr=0xeef42b61 sp=0xeef82be7
MS_DUMP_ONE pid=1516 pc=0xeef1fa10 lr=0xeef42b61 sp=0xeef82be7
MS_DUMP_WCHAN 0
MS_DUMP_THREAD 1516 comm=UIFwkMasterProc wchan=0 stat=1516 (UIFwkMasterProc) R …
MS_DUMP_END
NAC_DUMP_FETCH_END
```

`probe.json` records `"dump_ready": true, "fetch_done": true` and the compact
line under `"dump_one"`; `master-dump.log` holds the whole block. Guest console
`probe-a5/guest-console.log` lines 547 and 561 are the same block twice — once
as the master's stderr (UART) and once as the fetched file — which is the proof
that the file transport worked, not just the console.

Three signals were requested; only one block (`n=1`) is in the file. `kill()`
still returns success for a not-yet-reaped process, so the later signals may
have hit a dead/zombie master. Delivery count is **no-claim**; one dump is
enough for attribution.

## Defect found offline and fixed here (why the values are no-claim)

The block's `pc/lr/sp` were read at `ucontext+0x38/+0x40/+0x44`. On ARM EABI
`uc_mcontext` starts at `+0x14`, so those words are `arm_r6/arm_r8/arm_r9`;
`arm_sp/arm_lr/arm_pc` are at `+0x54/+0x58/+0x5c`. The tracked, working crash
reporter (`emulator-rt/guest-src/nac_crash.c`) reads `u[21]/u[22]/u[23]`
(`0x54/0x58/0x5c`) and produces plausible values in the same guest.

Cross-check from the recorded runs:

- `probe-a1` crash reporter: `pc=34f49eac` in `ld-2.18.so` (base `0x34f40000`),
  `sp=749a1aa8`, i.e. code near `0x34f…` and stack near `0x749a…`.
- `probe-a5` dump: `pc=0xeef1fa10 lr=0xeef42b61 sp=0xeef82be7` — none of those
  are in an executable mapping. `probe-e1` maps show the master at
  `0x00008000-0x00055000` and `ld-2.18.so` at `0x34f40000+`; `probe-a1`'s
  crash line puts `libc-2.18.so` at `0x34f70000+`.
- Therefore the recorded `MS_DUMP_ONE` pc/lr/sp are **not** the interrupted
  context. Fixed in this branch (dump + fault observers + tests); **any
  attribution claim from these old values is no-claim**.

`MS_DUMP_WCHAN 0` is expected and is not evidence: the handler runs on the
signalled thread, which is running by definition, so `/proc/self/wchan` reads
`0`. The per-thread `MS_DUMP_THREAD` rows (state + wchan per tid) are the
authority; `MS_DUMP_STAT`'s first field names the handling tid.

## No-claim list and the next discriminating observation

1. **B8 attribution (pc/wchan of the blocked master)** — no-claim. Next: one
   fresh gated boot with the corrected offsets **and** `NAC_MASTER_MAPS_DUMP=1`;
   rebase the dumped pc against the maps sample at the same second and name the
   function (e.g. `poll`/`__libc_do_syscall` or a spin in Qt). Do not claim B8
   eliminated from any run.
2. **Fault observer (`nac_master_fault.c`, alt F)** — no-claim. `probe-f1`
   printed `NAC_MASTER_PRELOAD path=/tmp/nac/libNacMasterFault.so` but no
   `NAC_MASTER_FAULT_READY`, so the observer is not confirmed loaded and no
   `sig=11` context was recorded. Next: `--alternative F` on a host where the
   crash reproduces, or check the master's stderr for a loader error first.
3. **Dump delivery count** — no-claim (see above).

## RE pins (sha256 + addresses)

Shipped artifacts under `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root`:

| Artifact | Path | sha256 |
|---|---|---|
| Master binary | `usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess` | `cbb706eca74ff9927617e03ec4809f395ea38454e3813320c3d070eb841ee5f4` |
| Loader | `lib/ld-2.18.so` | `410c348cc9fe79d0d85ee826711a6497b7d72850d6056f1dbd2d1b0c9654ca70` |
| libc | `lib/libc-2.18.so` | `dfe6371966bc0cb94fdf1531943e423279235743aa670bba7fbfc41a661316cc` |
| HMI utils | `usr/lib/ovip/UIFramework/HMIUtils/libHMIUtils.so.1` | `3df06609f6ca617d4c528b529341cbd78a0be536055debd29435f20fba5ca1b8` |

- `libHMIUtils.so.1` dynsym: `uifwk::utils::installBacktracer()` @ `0x37552e54`,
  `uifwk::utils::Backtracer::Backtracer()` @ `0x37553128` — the shipped
  backtracer the fault observer must chain to.
- `probe-a1` crash addresses as module+offset (dynsym is stripped; no symbol):
  `pc 0x34f49eac = ld-2.18.so + 0x9eac`; `lr 0x35074e18 = libc-2.18.so + 0x104e18`.
- ARM `ucontext_t` offsets used by both observers and the proven crash reporter:
  `arm_sp +0x54`, `arm_lr +0x58`, `arm_pc +0x5c`, `fault_address +0x64`.

## Offline build check (2026-12-06, no QEMU)

Both observers were compiled host-side through the probe's own `zig_cc` path
(`python3 tools/master_stall_probe.py`'s `observability()` in a temp dir), which
also proves the edited C is buildable:

| Built observer | sha256 |
|---|---|
| `libNacMasterStallDump.so` (corrected offsets) | `65a0da3f5bcbc780af8bc6a02c4acb6c05b9208bc7077f5c632c81d40a7e0681` |
| `libNacMasterFault.so` (corrected offsets) | `9603ca7e11b28904c548141f1a7000d56edc3461df0a09815a0870f2070069f7` |

These are outputs, not shipped bytes; they are rebuilt from source by the probe
each run and are not committed.

## Exact next-run command (needs a gate GO, slot 1)

```
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_MASTER_MAPS_DUMP=1 \
sh tools/qemu_gate.sh python3 tools/master_stall_probe.py \
  --alternative A --evidence evidence/master-stall-2026-12-06/probe-a1 --timeout 1200
```

The probe derives its stream port from `NAC_QEMU_SLOT` (5555 + 100·(slot−1)) and
refuses an occupied port; the guard already retries the master once
(`attempt=1/2`), which is the B8 retry allowance. Rebuild the payload first
(`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`) when `tools/check_host.sh`
reports the launcher stale.
