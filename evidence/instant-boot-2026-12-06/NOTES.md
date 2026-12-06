# Instant-boot B7 — 2026-12-06 run record (hazy evidence, no over-claim)

**Host class:** owner-mac, Apple M5, macOS 27.0.1, QEMU 11.1.4, TCG.
**Lane:** `zeron/orch-instant-release`, slot 1, `NAC_RT_SMP=1`,
`NAC_RT_STREAM_PARK=1`, `NAC_INSTANT_RELEASE_DIAG=1`, one QEMU at a time via
`tools/qemu_gate.sh`.
**Honesty:** `vehicle_tested=false`, `installable=false`. The base
`rootfs-sd.img` sha256 was recorded before/after every create and is unchanged
(`6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`); the
firmware image is only ever a read-only backing file.

## What is proven

| Fact | Evidence (JSON path under this directory) | Marker |
| --- | --- | --- |
| Park latched before savevm, bridge's own state read back over a guest-initiated socket | `instant-create-create-3.json`, `-4`, `-5` | `INSTANT park: bridge NACR parked=1 transport=control … own=1`, fields `parked:1, park_wanted:true, listen_bound:true, own_connects:1` |
| savevm valid, VMState 402–423 MiB | same | `savevm.valid=true`, `vm_state_bytes` 421527552 / 437256192 / 443547648, 0.81–1.93 s |
| Guest healthy at save time | `instant-create-create-4.json` (`cpu_before_savevm`) | `status=running r15=7365d4ae psr=60000030` (Thumb user mode) |
| Quiescent capture (vCPU stopped) also saves | `instant-create-create-5.json` | `stopped_first=true`, `query_status=paused`, `cont` sent |
| Boot to a real carousel frame (pre-savevm) | `create-{1..5}-carousel.png` | 95.7 s (create-3) / 192.8–193.4 s (create-4/5, B8-lottery boots) |

## The blocking fact (no-claim on restore-to-usable)

Every fresh-process resume restores the VM but the guest **immediately faults
and never executes**:

* QMP `info registers` at t=3.07 s and t=5.64 s after QEMU start is identical:
  `R15=ffff000c` (ARM high-vector page), `PSR=60000197` (`abt32`, IRQ masked),
  `R14=ffff0010`, `R02=8023c548`.
  Evidence: `instant-resume-resume-6.json`, `-7`, `-9.json` (`cpu_samples`).
* `-d int` (resume-9) names the first exception:
  `Taking exception 3 [Prefetch Abort] on CPU 0 … IFSR 0x9 IFAR 0x8023c550`,
  then an unbroken loop `IFSR 0x1b IFAR 0xffff000c`
  (excerpt: `instant-resume-resume-9-qemu-debug-excerpt.log`; the full 500 MB
  log was not kept).
  IFSR 0x9 is a translation fault: the first fetch after `-loadvm` is not mapped.
* Because the guest never executes, it never dials the reverse control channel
  (`control_channel.connections=0`, `pings=0` in every resume), never
  reconnects the HMI stream, and no post-restore frame exists.
  The `hmi_generations` churn seen in earlier evidence is the host's own
  sidecar sampler (it connects to the viewer port), now recorded separately
  and not a guest reconnect.
* This is independent of the capture instant: a vCPU-stopped save (create-5,
  `stop → savevm → cont`) aborts identically on resume-7.

Therefore, for this task:

* `park.parked=true` — **proven pre-savevm** (bridge NACR, 1.86–2.33 s after the
  latch).
* NACP/NACR wire trace — **proven pre-savevm over the reverse control channel**:
  host sends `4e 41 43 52 01 00` (`NACR` action 1 pad), bridge answers the
  14-byte record `4e 41 43 52 01 01 01 01 01 01 00 01 ff 00`
  (`parked=1, park_wanted=1, listen=1, own=1, attempts=1, releases=0,
  watch=1, tcp=ff`).
* host→guest `NACR`/`0x01` over the slirp hostfwd — **no-claim/unusable**:
  create-1 ECONNRESET, create-2 EOF, resume-1/2 accepted-but-never-answered.
  The guest-initiated channel was added precisely because of this.
* loadvm → fresh frame → `within_5s_budget` — **no-claim**: `within_5s_budget`
  is null in every run because no post-restore frame exists; a fresh-process
  `-loadvm` also has no separately observable load duration (it happens inside
  QEMU startup).
* tile/HOME leg, both fresh restores — **not reached / no-claim** (resume-6/7/8/9
  all end `boot-stalled` with the guest in the abort vector).

## Next discriminating observations (in order)

1. **Is the MMU/TTBR state restored?** Compare `SCTLR`, `TTBR0`, `TTBCR`,
   `DACR` immediately before savevm and immediately after `-loadvm` (QEMU GDB
   stub cp15 reads, or HMP `info tlb` before/after). If the post-load values
   differ from the saved ones, this is a QEMU migration defect for
   `sabrelite`/`cortex-a9` and no guest-side change can fix it.
2. **Same-process control:** run `--mode smoke` on the current runtime. If the
   in-process `loadvm` also aborts at `IFAR 0x8023c550`/`0xffff000c`, the fault
   is in QEMU's loadvm path itself, not in fresh-process startup.
3. **QEMU version/model matrix:** repeat one resume with QEMU 11.1.3 (the
   fleet's older binary) and with an explicit `-cpu cortex-a9`/`cortex-a15`.
   A version that restores the MMU state is the prerequisite for the whole
   instant-boot goal.
4. Only after (1)–(3): re-run the chain (create → resume ×2, tile/HOME) and
   score `within_5s_budget`.

## Run index

Creates: `create-1` (old build, probe readback failed), `create-2` (guest diag),
`create-3` (reverse control channel, boot 95.7 s), `create-4` (pre-save CPU
sample), `create-5` (vCPU-stopped save).
Resumes: `resume-1` (pre-fix crashes/no-claim), `resume-2` (ordering fix),
`resume-3/4` (link sampling; churn identified as the sidecar),
`resume-5` (control channel; 0 guest connections), `resume-6/7/8/9` (CPU/PSR,
stopped capture, unimp, int trace). All resumes: `boot-stalled`, no frame.
