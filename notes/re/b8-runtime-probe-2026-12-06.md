# B8 runtime probe — one gated boot that separates a guest-code fault from a machine/timing stall

**Status:** design only (offline). No QEMU was started, no build was run, no
worker was spawned. `vehicle_tested=false`, `installable=false`.
**Lane:** `zeron/orch-b8-runtime-probe` (this note only).
**Authority:** [`GOALS.md`](../../GOALS.md) and
[`notes/STATUS-2026-12-06.md`](../STATUS-2026-12-06.md) remain the current
truth; this is a lane design, not a status update.

This note designs **one** future gated owner-Mac boot. It is deliberately a
discrimination run, not another blind retry: the boot must say whether a failed
master start is (a) a guest-code fault, (b) a live process blocked in a wait, or
(c) a late-but-progressing machine/timing outcome. A boot that succeeds is a
control, not proof that anything was fixed.

---

## 1. What the existing evidence actually establishes

Reviewed: `tools/master_stall_probe.py`; `emulator-rt/guest/hmi-start.sh`
master guard and AFW start; `emulator-rt/guest-src/nac_master_stall_dump.c`,
`nac_master_fault.c`; `notes/re/b8-rtld-next-audit-2026-12-06.md`;
`evidence/master-stall-2026-{11-29,12-01}` on `main`; and the unmerged
`zeron/orch-b8-stall` + `zeron/orch-b8-fix-terra` evidence.

| Evidence | Established | Not established |
|---|---|---|
| `probe-a5` (`zeron/orch-b8-stall`, 2026-12-04) | SIGUSR1 dump reaches `/tmp/nac-master-dump.log` and is fetched host-side; compact `MS_DUMP_ONE` survives the UART | Old `ucontext` offsets were wrong (`+0x38/0x40/0x44` = r6/r8/r9); pc/lr/sp are no-claim |
| `probe-a1` 2026-12-06 (`zeron/orch-b8-stall` `01bdd2e`) | B8 reproduced on the owner Mac; early dump, maps, and fetch worked; the run exposed the dump observer's `signal()` self-crash, which `01bdd2e` fixes with `sigaction(SA_SIGINFO)` | Which process produced `pc=34f49eac`; master `pc/wchan` (the dump missed it) |
| RTLD_NEXT audit (`notes/re/b8-rtld-next-audit-2026-12-06.md`) | `34f49eac` is `ld-2.18.so+0x9eac` = `_dl_lookup_symbol_x` on `dlsym(handle=(void *)-2)`; the only in-tree producer is `nac_afw_init.c`, preloaded into **ApplicationFwkCore**, not the master; the source fix is `RTLD_NEXT=-1` | That the AFW crash is B8's cause; that the fix makes the master own; any runtime result before a rebuild |
| Built shim on `main` | `emulator-rt/guest/libNacAfwInit.so` is still the pre-fix artifact `sha256 535bdc57…a76319` | A source-only merge changes the boot; `prepare_rt` must rebuild it |
| `terra-fix-e1/e2` (`zeron/orch-b8-fix-terra` `4a94bf0`) | Rebuilt shim `4cfc5de3…e530`; e1 had the constructor disabled; e2 hit the old `dlopen("1")` contract bug; both kept `NAC_RT_HMI_TAIL=0` and saw `NAC_RT_CRASH pc=3637d858` in the framework channel (`libQt5DBus`, `QDBusMessage::service()+0x8`, fault `0xb`) | The framework channel attributes the crash to **ApplicationFwkCore at process level**, but the line has no pid. The master was `lived=0`; its own log was not fetched and it had no tagged fault observer, so no master crash signature is in evidence. Neither run attributes the master. |
| `probe-f1` (alt F) | Fault observer preloaded | It was inert: `NAC_MASTER_FAULT` is **not forwarded** by `tools/qemu_rt3.py` (the verbatim master list stops at `NAC_MASTER_GUARD`), so `NAC_MASTER_FAULT_READY` never appeared |

Consequences for the design:

1. Do not run on `main` as-is: its dump observer has the old `signal()` bug and
   no early dump/maps/file fetch, and its `qemu_rt3.py` drops every
   `NAC_MASTER_*` knob.
2. Do not run alt F alone: it has no timing/dump and the one missing forward
   makes it inert.
3. Keep `NAC_RT_HMI_TAIL=0` as e1/e2 did: the AFW framework stream is then the
   only live log, so a framework `NAC_RT_CRASH` is AFW-channel. Do not repeat
   `probe-f1`'s `HMI_TAIL=1`, which mixes the master live tail into the same
   console. The master log is fetched host-side after the verdict instead.
4. Do not set `NAC_RT_AFW_NATIVE=1`: the 8-extension constructor is a second
   variable and is not needed; the `-2` fault happened in the **interposer**
   at the first `QEventLoop::exec`, even with the constructor disabled.
5. The known AFW fault and a possible master fault must be observed in
   **separate channels with separate tags** in the same boot.

---

## 2. The one observation

**One gated boot, one slot, one QEMU, owner-Mac QEMU 11.1.4.** The boot runs the
stock lane with the real ApplicationFwkCore (AEC debug service off), the
rebuilt `RTLD_NEXT=-1` shim, and three read-only master observers in one
preload: timing, SIGUSR1 stall dump, and a pid-tagged fatal-fault wrapper.

The instrument is `tools/master_stall_probe.py --alternative A` on a branch that
contains the `zeron/orch-b8-stall` observer set (`c79cc2a`, `c181346`,
`187a56e`, `ebd3cbc`, `1de608a`, `01bdd2e`), plus a three-line uncommitted
wrapper that forces alternative A to also build/load `nac_master_fault.c`.
The wrapper is host-side only; it changes no guest reply, no shipped byte, and
no observer semantics.

Why this is discriminating:

- **Timing observer** (`NAC_MASTER_CALL_MS`) gives the master's D-Bus call
  timeline with monotonic ms. New calls after the first dump mean the process
  is progressing; an identical last call at +20/+40/+60/+180 s means it is
  stuck at that call.
- **SIGUSR1 dump** gives the master's live thread states and per-thread
  `wchan`: `S` + `poll_schedule_timeout`/`futex_wait_queue_me`/`pipe_wait`
  is a blocked wait, not a fatal fault; `R` with `wchan=0` at every sample is a
  spinning process and is labelled no-claim.
- **Fault observer** wraps the shipped backtracer via `sigaction`/`signal` and
  prints `NAC_MASTER_FAULT pid=… sig=… pc=… lr=… sp=… addr=…` plus
  `NAC_MASTER_FAULT_READY`; this is the only pid-tagged master-fault evidence.
- **Channel separation:** `NAC_RT_HMI_TAIL=0` leaves the AFW framework live
  tail as the only live log on the console, the same discipline e1/e2 used.
  Any `NAC_RT_CRASH` there is framework-channel; the master's own log is
  fetched after the verdict and is tagged by the fault observer. This adds the
  master attribution e1/e2 did not have.

### 2.1 Run-branch prerequisites (not done here)

The run branch must contain **both** fixes and the missing forward:

1. AFW source `RTLD_NEXT=-1` + explicit enable/default contract (`main`
   `f3665a8`, or the fix-only `45ea8fc`).
2. The `zeron/orch-b8-stall` observer set through `01bdd2e`.
3. One word in `tools/qemu_rt3.py`'s verbatim master list:
   `'NAC_MASTER_FAULT'` (without it, the fault observer is inert exactly as in
   `probe-f1`).

Known-good ancestry checks:

```sh
git merge-base --is-ancestor f3665a8 HEAD || \
  git merge-base --is-ancestor 45ea8fc HEAD   # AFW source fix
git merge-base --is-ancestor 01bdd2e HEAD     # observer set
grep -n "NAC_MASTER_FAULT" tools/qemu_rt3.py
```

Then rebuild **before** taking a gate slot, in a quiet window (no other QEMU):

```sh
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
shim=$(shasum -a 256 emulator-rt/guest/libNacAfwInit.so | awk '{print $1}')
[ "$shim" != "535bdc57b7b2136053f35021f03e2148c37de6dc45b6b0a1e32fe418bea76319" ] \
  || { echo "STALE_SHIM: old -2 artifact; abort"; exit 1; }
echo "shim=$shim"
shasum -a 256 emulator-rt/images/rt.cpio.gz
```

If the shim hash is still `535bdc57…a76319`, the boot contains the old `-2`
artifact: abort before QEMU.

### 2.2 Exact environment

| Variable | Value | Reason |
|---|---|---|
| `NAC_QEMU_SLOTS` | `3` | fleet ceiling; the gate assigns one slot |
| `NAC_QEMU_SLOT_PREF` | `1` | pin slot 1; if held, the gate waits (or remove it and let the gate assign) |
| `NAC_RT_STREAM_PARK` | `0` | non-instant lane; no `+50` hostfwd collision |
| `NAC_RT_SMP` | `1` | one guest; avoids 4-vCPU TCG starvation and matches the patient recipe |
| `NAC_RT_AEC_DEBUG` | `0` | keeps the real ApplicationFwkCore; the probe's `LANE_ENV` would default it to 1 |
| `NAC_RT_AFW_NATIVE` | `0` | constructor off; interposers still loaded, so the fixed `RTLD_NEXT` is exercised at first `QEventLoop::exec` |
| `NAC_MASTER_OWN_WAIT_SECS` | `180` | separates late ownership from a 60 s timeout |
| `NAC_MASTER_DUMP_EARLY_SECS` | `20` | early dumps at READY+20/+40/+60 s |
| `NAC_MASTER_DUMP_MAX` | `4` | 3 early + 1 post-verdict sample |
| `NAC_MASTER_DUMP_READY_WAIT_SECS` | `60` | do not signal the wrapper shell before the observer is in the real master |
| `NAC_MASTER_MAPS_DUMP` | `1` | maps at 1/3/6 s to rebase the dumped pc |
| `NAC_MASTER_LIVENESS_SECS` | `30` | post-verdict death sample |
| `NAC_MASTER_LIVENESS_WATCH` | `1` | explicit |
| `NAC_MASTER_SVC_WAIT_SECS` | `0` | `ResourcesResetManager` is normally absent; the 20 s wait is pure delay |
| `NAC_RT_HMI_TAIL` | `0` | separate channels; master log is fetched after the verdict |
| `NAC_RT_DBUS_TRACE` | `1` (probe default) | bridge crash reporter + D-Bus trace; do not override |
| `NAC_RT_PROFILE_MOCK` / `NAC_RT_FAKE_UNITS` / `NAC_RT_NSM_DRIVE` | `1` (probe defaults) | the master's normal init dependencies; changing them adds variables |

### 2.3 Exact command

Write the uncommitted wrapper first (from the run worktree root):

```sh
cat > /tmp/nac-b8-probe-g.py <<'PY'
#!/usr/bin/env python3
"""One-boot B8 discriminator: A's timing+dump plus the tagged fault observer.

Host-side scratch wrapper. The run branch must provide the 01bdd2e observer
set and the NAC_MASTER_FAULT forward; nothing here changes guest behaviour.
"""
import sys

sys.path.insert(0, "tools")
import master_stall_probe as probe

_observability = probe.observability


def observability(directory, *, timing, dump, fault=False):
    # Alternative A calls this with fault=False; force the third observer in.
    return _observability(directory, timing=timing, dump=dump, fault=True)


probe.observability = observability
raise SystemExit(probe.main())
PY
```

Then, after the rebuild and with an explicit lead `GO`:

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=0 \
NAC_MASTER_OWN_WAIT_SECS=180 \
NAC_MASTER_DUMP_EARLY_SECS=20 \
NAC_MASTER_DUMP_MAX=4 \
NAC_MASTER_DUMP_READY_WAIT_SECS=60 \
NAC_MASTER_MAPS_DUMP=1 \
NAC_MASTER_LIVENESS_SECS=30 \
NAC_MASTER_SVC_WAIT_SECS=0 \
NAC_RT_HMI_TAIL=0 \
sh tools/qemu_gate.sh python3 /tmp/nac-b8-probe-g.py \
  --alternative A \
  --evidence "$PWD/evidence/master-stall-2026-12-06/probe-g1" \
  --timeout 1500
```

The evidence path must be fresh; the probe refuses a non-empty directory. If a
retry is ever authorized, use `probe-g1-attempt2`, never reuse the path.

**Attempt 1 is the observation.** The probe stops QEMU after the first fetched
verdict, so the guard's attempt 2 (when attempt 1 failed) is partial context,
not a second sample. Do not count an attempt-2 `owned=1` line as this run's
verdict; the 180 s clock above refers to attempt 1.

Preflight (before the gate, write outside the probe's evidence dir so the probe
does not refuse it):

```sh
{ uname -a
  qemu-system-arm --version | head -1
  git rev-parse HEAD
  shasum -a 256 emulator-rt/guest/libNacAfwInit.so \
                  emulator-rt/images/rt.cpio.gz
} | tee /tmp/nac-b8-probe-g1-preflight.txt
pgrep -fl '[q]emu-system-arm' || true
ls -d /tmp/nac-qemu-gate.lock* 2>/dev/null || true
```

After the run, copy the preflight and a short README into the evidence dir, then
check cleanup:

```sh
pgrep -fl '[q]emu-system-arm' || true      # must be empty
ls -d /tmp/nac-qemu-gate.lock* 2>/dev/null || true   # must be empty
ls -l evidence/master-stall-2026-12-06/probe-g1
```

### 2.4 Gate-slot handling

- Request `GO` and one slot **after** the rebuild. The build must not overlap a
  live QEMU (fleet brief capacity rule).
- The gate exports `NAC_QEMU_SLOT`; the probe derives its stream port from
  `tools/qemu_slots.py` (`5555 + 100*(slot-1)`). Do **not** set `NAC_RT_PORT`.
  `probe.json` must show the same `slot` and `stream_port` the gate logged.
- `NAC_QEMU_SLOTS=3` is the ceiling, not a request for three guests; this
  observation is exactly one QEMU. `NAC_RT_STREAM_PARK=0` prevents the
  `+50` port from colliding with the next slot.
- If slot 1 is held, either wait or let the lead grant another slot; the probe
  works in any slot because it reads `NAC_QEMU_SLOT`. Never manually delete a
  live holder's lock.
- If the gate keeper kills the child because QEMU disappeared, or the probe
  reports `port … already in use`, `guest never entered`, `[Errno 32] Broken
  pipe`, or a host/library failure, the run is **NO-CLAIM** and does not count
  as a B8 observation. The fleet's 2-consecutive-retry cap applies.
- Normal QEMU discipline: `snapshot=on`; no `NAC_QEMU_EXTRA`; no instant-boot
  overlay; no firmware/NAND/eMMC/SWL writes.

---

## 3. Markers required for an interpretable run

### 3.1 Preflight / instrument

- `guest confirmed the entry (NAC_ROOTFS_OK)` in `lane-stdout.log`.
- `NAC_RT_AFW_INIT_PRELOADED`, `NAC_RT_AFW_INIT_ENV=0`,
  `NAC_AFW_INIT_DISABLED trigger=constructor` — the shim is loaded, the
  constructor is off, and the interposers are the ones being exercised.
- `NAC_MASTER_PRELOAD path=/tmp/nac/libNacMasterStallTiming.so:/tmp/nac/libNacMasterFault.so:/tmp/nac/libNacMasterStallDump.so`
  (`probe.json.master_preload`). Any other set is an instrument failure.
- `NAC_MASTER_FAULT_READY` (no pid) and `NAC_MASTER_DUMP_READY
  pid=<master-pid>` in the fetched `/tmp/nac-hmi-master.log`. If either is
  absent, the corresponding observer did not load; the affected verdict is
  no-claim.
- `NAC_MASTER_PID attempt=N pid=<mp>`; every `MS_DUMP_ONE` and
  `NAC_MASTER_FAULT` must carry the same pid to be attributed to this attempt.
  A bridge `NAC_RT_CRASH` without `comm=`/`pid=` is **not** master-attributed.
- Maps present: `NAC_MASTER_MAPS_BEGIN/END` (1/3/6 s), not only
  `NAC_MASTER_MAPS_GONE`, for the pc rebase.

### 3.2 AFW channel (framework log only)

- `NAC_RT_AFW_LOG_BEGIN` / `NAC_RT_AFW_LOG_END` bounded dumps; the live
  framework tail is unbounded but is the only live log because `HMI_TAIL=0`.
- `NAC_RT_BRIDGE_LOADED` before any crash line.
- `NAC_RT_CRASH sig=… pc=… lr=… sp=… fault=…` — framework-channel crash.
  Check `pc` against the known signatures below.
- `NAC_MASTER_CENSUS attempt=N … appfwk=<pid|empty>` — AFW alive at master
  start.
- `NAC_MASTER_WATCH alive|died … name=ApplicationFwkCore pid=…` — AFW liveness
  at/after the verdict.
- `NAC_RT_AEC_DB_CHECK=FOUND|ABSENT` — context only; not a pass/fail.

### 3.3 Master channel (fetched master log)

- `NAC_MASTER_START attempt=N`, `NAC_MASTER_CALL_MS t=<ms> … svc=… method=…`.
- `NAC_MASTER_STALL_POINT seen=RequestName|seen=none`; `probe.json`
  `requestname_seen` / `post_requestname`.
- `NAC_MASTER_DUMP_EARLY signalled=1 pid=… n=…` or `gone`/`not_ready`.
- `MS_DUMP_ONE pid=… pc=… lr=… sp=…`; `MS_DUMP_THREAD tid=… comm=…
  wchan=… state=…`; `MS_DUMP_STAT` (the handling tid is the first field).
- `NAC_MASTER_WAIT owned=0|1 wait=<n>s attempt=N pid=<mp> lived=0|1 comm=…`.
- `NAC_MASTER_START_FAILED attempts=2` only if both attempts fail.
- `NAC_MASTER_FAULT pid=<mp> sig=… pc=… lr=… sp=… addr=…` — the master
  crash tag.
- A bridge `NAC_RT_CRASH sig=… pc=…` line in the master log is **untagged** in
  the current reporter (no `comm=`/`pid=`). It is context, not a master fault
  tag: absence is not a no-fault result, and presence is not proof the master
  faulted. Only `NAC_MASTER_FAULT pid=<mp>` attributes the master.

### 3.4 Known fault signatures (do not confuse them)

| Signature | Location | Meaning | Action in this run |
|---|---|---|---|
| `pc=34f49eac`, `fault=0x1ce` | `ld-2.18.so+0x9eac` (`_dl_lookup_symbol_x`) | old `nac_afw_init` `RTLD_NEXT=-2` | must be gone; if present, the image has the old shim → `NO_CLAIM_STALE_SHIM` |
| `pc=3637d858`, `fault=0xb` | `libQt5DBus.so.5`, `QDBusMessage::service()+0x8` | separate QtDBus null-deref seen in the framework channel in fix-terra e1/e2 (`HMI_TAIL=0`); AFW process-level, no pid | record raw pc/channel; framework channel = AFW guest-code fault; a master-tagged occurrence = master guest-code fault |
| `pc=76f50628` / `pc in libNacMasterStallDump.so` | dump observer `+0x10628` | old `signal()` handler self-crash | old observer; abort instrument verdict |
| `pc=0xeef1fa10 …` | old dump `ucontext` values | wrong offsets (`r6/r8/r9`) | old observer; no pc/wchan claim |

If AFW still dies at `3637d858` with the constructor disabled, it crashed
before/independently of the `QEventLoop::exec` interposer. That boot neither
validates nor invalidates the `RTLD_NEXT=-1` fix: absence of `34f49eac` is
necessary but not sufficient to say "the -1 shim works".

---

## 4. Decision table (evaluate after the run)

Inputs, in order: (1) preflight/instrument markers, (2) AFW channel, (3) master
state at the 180 s verdict, (4) fault tags, (5) dump/maps. A row is only usable
when the markers named in columns 2–4 are present; otherwise fall to the
no-claim rows.

| # | AFW channel | Master at 180 s | Fault tags / dump | Verdict | Claim |
|---|---|---|---|---|---|
| 1 | any | any | preflight or instrument marker missing; stale shim; no `NAC_ROOTFS_OK`; port/host error | `NO_CLAIM_PREFLIGHT` or `NO_CLAIM_HOST` | none; fix the instrument and re-plan |
| 2 | `pc=34f49eac` | any | any | `NO_CLAIM_STALE_SHIM` | the boot did not contain the rebuilt `-1` shim; no master/AFW conclusion |
| 3 | other crash, e.g. `3637d858` | owned (`owned=1`, any wait) | no master tag | `AFW_GUEST_FAULT_MASTER_OWNS` | AFW guest-code fault is real but **not necessary** for master ownership; do not call the AFW fix sufficient |
| 4 | other crash | dead before 180 s | `NAC_MASTER_FAULT pid=<mp>` | `BOTH_GUEST_FAULTS` | both processes faulted; guest-code fault class; record both pcs; no timing claim |
| 5 | other crash | alive at 180 s, `lived=1`, main thread `S` with a wait `wchan` | no master tag | `AFW_FAULT_MASTER_BLOCKED` | AFW guest-code fault exists, but the master is **blocked, not faulted**; machine/timing or a missing-event wait. If the last `NAC_MASTER_CALL_MS` names an AFW-owned service, label a guest-fault chain, not pure timing |
| 6 | clean (no framework crash; AFW alive at verdict) | owned `<60 s` | no tag | `CONTROL_NO_STALL` | no B8 reproduction; not a fix and not a causal result |
| 7 | clean | owned `60–180 s` | no tag (a dump is optional) | `MASTER_LATE_TIMING` | machine/timing supported: the master eventually completed |
| 8 | clean | alive at 180 s, `lived=1`, `MS_DUMP_THREAD` main thread `S` with `poll_schedule_timeout`/`futex_wait_queue_me`/`pipe_wait`, pc inside an `r-xp` map | no master tag; `NAC_MASTER_FAULT_READY` present | `MASTER_BLOCKED_NO_FAULT` | fatal master fault excluded; blocked wait is consistent with machine/timing or a missing event. It is **not** proof the host is too slow |
| 9 | clean | alive at 180 s, but main thread `R`/`wchan=0` at every sample, or pc not in any mapped `r-xp` | no master tag | `NO_CLAIM_SPIN_OR_BAD_DUMP` | observer cannot distinguish a spin from a bad sample; next = CPU profile, not another blind boot |
| 10 | clean | dead before 180 s | `NAC_MASTER_FAULT pid=<mp>` | `MASTER_GUEST_FAULT` | guest-code fault confirmed; pc/lr/addr are the next RE input |
| 11 | clean | dead before 180 s | no tag, no `MS_DUMP_ONE`, no crash line | `NO_CLAIM_DEATH_UNATTRIBUTED` | clean exit vs unreported fault is unresolved; next = `_exit`/exit-status observer, not a timing claim |
| 12 | other crash | dead before 180 s | no master tag, no `MS_DUMP_ONE` | `NO_CLAIM_MASTER_DEATH_WITH_AFW_FAULT` | AFW guest-code fault observed; master death unattributed; do not call it timing or a master fault; next = the tagged observer or an exit-status observer |
| 13 | AFW dead, no crash line | any | any | `NO_CLAIM_AFW_DEATH` | AFW death is unattributed; master verdict may still be usable only if its own row is fully satisfied, otherwise no-claim |

**Row 8 refinement (missing peer vs live wait):** take the last
`NAC_MASTER_CALL_MS … svc=<name>` before the stall and compare it with the
ownership evidence. If `<name>`'s owner is recorded dead/absent
(`NAC_MASTER_WATCH died …`, `NAC_MASTER_CENSUS … appfwk=empty`,
`NAC_MASTER_MOCK_DEAD`), classify `MASTER_BLOCKED_MISSING_PEER`: a
guest-code/service fault chain, not machine timing. If the owner is alive and
the master is still blocked, the evidence is consistent with machine/timing or
an in-guest deadlock; it is not proof of either. Record `svc=` and the owner
state with the verdict.

**Pass definition for this observation:** rows 3–10 are "passed" only when all
their required markers are in the evidence and no preflight/host row applies.
"Passed" means the observation is interpretable; it never means the emulator is
fixed, B8 is eliminated, or the AFW fix is validated. Rows 2 and 11–13 are
no-claim by construction.

**Always no-claim:** B8 root cause, boot reliability, a fix's sufficiency, the
AFW crash's per-crash pid (the framework reporter has no pid), and any
on-vehicle/installable claim. A single boot cannot overcome the ~50 % B8 base
rate: rows 3 and 6 are never causal proof.

---

## 5. What the run must write to evidence

`evidence/master-stall-2026-12-06/probe-g1/`:

- `probe.json` — the probe's own record (`slot`, `stream_port`, `master_wait`,
  `dump_ready`, `fetch_done`, `dump_one`, `threads`, `maps`, `fault_ready`,
  `fault_lines`, `crash_lines`, `master_preload`, `requestname_seen`).
- `guest-console.log` — the console of record, including the AFW framework
  stream and the host-fetched master log.
- `lane-stdout.log` — qemu_rt3's entry/gate verdict.
- `master-dump.log` — the dump block(s) extracted by the probe.
- `preflight.txt` — commit, host, QEMU version, shim/initrd SHA-256 (copied from
  `/tmp/nac-b8-probe-g1-preflight.txt` after the run).
- `calls.txt` — `NAC_MASTER_CALL_MS` lines extracted from the fetched master
  log, with the count before/after each early dump (the progress test).
- `README.md` — one page: exact command, slot/port, hashes, the row chosen from
  §4, and the no-claim list. If no row is satisfied, `NO-CLAIM.md` instead.

Do not edit `GOALS.md`, `notes/STATUS-*.md`, or `notes/INDEX.md` from this lane.

---

## 6. Coordination and non-goals

- This is one runtime observation. It does **not** reopen the static loader RE
  (`notes/re/b8-rtld-next-audit-2026-12-06.md` is the pin) and does not run a
  QEMU-version/timing matrix; the qemu-eval lane owns host/QEMU comparisons.
- The observer code already exists on `zeron/orch-b8-stall`; the only new host
  artifact is the uncommitted `/tmp/nac-b8-probe-g.py` wrapper. No worker, no
  build, no QEMU in this design pass.
- If the lead cannot land the one-word `NAC_MASTER_FAULT` forward before the
  slot, run `tools/master_stall_probe.py --alternative A` directly (not the
  wrapper) with the same env and label the master-fault half
  `NO_CLAIM_INSTRUMENT`; the blocked-vs-timing half still works, but do not
  claim a fault verdict.
- Stop after the one boot. Report the exact command, the row, the raw marker
  lines, and the cleanup state (`pgrep`, lock dirs). Do not retry to get a
  preferred row.

`vehicle_tested=false`, `installable=false`.
