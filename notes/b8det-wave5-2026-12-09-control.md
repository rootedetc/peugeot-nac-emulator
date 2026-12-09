# B8 v2 A/B — CONTROL arm C1–C4 (wave 5, 2026-12-09)

**Lane:** `zeron/w4-b8det-c1` · worktree `/private/tmp/nac-w4/b8det-c1` · gate slot 1
(`NAC_QEMU_SLOT_PREF=1`, all four runs acquired slot 1).
**Mode:** four QEMU control boots through `tools/qemu_gate.sh`, sequentially, one
worktree lock at a time; `snapshot=on`; nothing written to firmware/NAND/eMMC/SWL;
no shipped firmware/QML/binary edited.
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. The B8 ownership fact below is the guest's own
`NAC_MASTER_WAIT` line; nothing here is an on-car or installability claim.

Plan of record: [`b8-det-2026-12-08.md`](b8-det-2026-12-08.md) §5. This note is
the C arm only; the D arm is owned by the other wave-5 lanes.

## 0. Verdict card

| # | claim | status | evidence |
|---|---|---|---|
| C-A | Control arm owned the HMI master in **2 of 4** boots (`owned=1` in C2, C4; `owned=0`×2 → `START_FAILED attempts=2` in C1, C3) | **measured** | `/tmp/w5/b8-c1..c4`, committed copies `evidence/b8det-wave5-control/c1..c4/` |
| C-B | The control arm really ran the **stock** stub: `NAC_RT_PROFILE_MOCK_DET det=0 stock=1` in all 4, and **zero** `NAC_PROFILE_MOCK_*` lines in all 4 | **measured** | same |
| C-C | The stock stub sent its notify pair (`notify_op1=1 notify_op2=1`) in **all four** boots, including both stalls | **measured** | `SIX_PROFILE_STUB_COUNT` lines below |
| C-D | Success is not deterministic in this lane: the same command, same image, same slot owns or stalls | **measured (n=4)** | table §2 |
| C-E | The witness HOME stage crashed with `IndexError` in both owned runs (C2, C4) | **measured, witness-side, not B8** | §5.1 |

## 1. Build used by all four runs

```
cd /private/tmp/nac-w4/b8det-c1
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
```

* `emulator-rt/images/rt.cpio.gz` sha256
  `7ac2a0ffeb4f9e4a819ffb86447fe84e2c698813747c11bb18d4b485c6ac6f2e`
* `emulator-rt/guest/libNacProfileMock.so` rebuilt to
  `c60a5455f8d091ee8ab7b9bfe09f43fcd4926b5c4242d5e36b24712f5a22ae02`
  (tracked 2026-12 build was `049a9b2e70ae363a2c3b09675a00ea689a55d92da7b47b6438b6e36cd7ff0979`).
* Build provenance check: `gzip -dc emulator-rt/images/rt.cpio.gz | grep -a -c
  'NAC_PROFILE_MOCK_READY det=1'` → `1`, i.e. the image carries the v2 stub whose
  det branch exists (the control never takes it).
* `tools/zig` is gitignored and was symlinked from the main checkout for the
  build only (not part of any commit).

## 2. Runs

Identical command for all four; only `SIX_EVIDENCE` changed
(`/tmp/w5/b8-c1` … `b8-c4`):

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=1 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G \
NAC_RT_AEC_DEBUG=1 NAC_RT_PROFILE_MOCK=1 NAC_RT_PROFILE_PROVIDER_MULTI=0 NAC_PROFILE_DET=0 \
SIX_TILES=media SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 SIX_PREFLIGHT_WAIT=300 \
SIX_EVIDENCE=/tmp/w5/b8-c1 sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

| run | slot | evidence dir (and committed copy) | arm-live | `NAC_PROFILE_MOCK_*` lines | master outcome | stub counts reg / notify1 / notify2 / det | verdict tag | boot_time_s |
|---|---|---|---|---|---|---|---|---|
| C1 | 1 | `/tmp/w5/b8-c1` → `evidence/b8det-wave5-control/c1/` | `det=0 stock=1` | **0** | `owned=0` ×2 → `START_FAILED attempts=2` | 4 / 1 / 1 / 0 | `no-master` (no_claim=True) | 157.2 |
| C2 | 1 | `/tmp/w5/b8-c2` → `evidence/b8det-wave5-control/c2/` | `det=0 stock=1` | **0** | `owned=1` (20 s) | 3 / 1 / 1 / 0 | `exception` | 82.9 |
| C3 | 1 | `/tmp/w5/b8-c3` → `evidence/b8det-wave5-control/c3/` | `det=0 stock=1` | **0** | `owned=0` ×2 → `START_FAILED attempts=2` | 4 / 1 / 1 / 0 | `no-master` (no_claim=True) | 189.6 |
| C4 | 1 | `/tmp/w5/b8-c4` → `evidence/b8det-wave5-control/c4/` | `det=0 stock=1` | **0** | `owned=1` (19 s) | 3 / 1 / 1 / 0 | `exception` | 81.8 |

`arm-live` is the `NAC_RT_PROFILE_MOCK_DET` line; the control proof additionally
requires no `NAC_PROFILE_MOCK_*` line (the det-prefixed markers), which held in
all four.

## 3. Exact marker lines

C1 (`console-no-master-end.log`):

```
NAC_RT_PROFILE_MOCK_DET det=0 stock=1
NAC_MASTER_WAIT owned=0 wait=60s attempt=1 pid=1019 lived=0 comm=UIFwkMasterProc
NAC_MASTER_WAIT owned=0 wait=60s attempt=2 pid=1487 lived=0 comm=UIFwkMasterProc
NAC_MASTER_START_FAILED attempts=2
SIX_PROFILE_STUB_LOG present=1 path=/tmp/nac-profile-mock.log lines=8
SIX_PROFILE_STUB_COUNT register=4 det_register=0 skipped=0 promote=0
SIX_PROFILE_STUB_COUNT notify_op1=1 notify_op2=1 det_notify_op1=0 det_notify_op2=0
NAC_MOCK_PROFILE_NAME_OWNED name=com.ovip.afw.ProfileManagement
NAC_MOCK_PROFILE_SERVICE_NAME rc=1 name=com.ovip.afw.ProfileManagementService
```

C2 (`console-exception-end.log`):

```
NAC_RT_PROFILE_MOCK_DET det=0 stock=1
NAC_MASTER_WAIT owned=1 wait=20s attempt=1 pid=1025 lived=0 comm=UIFwkMasterProc
SIX_PROFILE_STUB_LOG present=1 path=/tmp/nac-profile-mock.log lines=7
SIX_PROFILE_STUB_COUNT register=3 det_register=0 skipped=0 promote=0
SIX_PROFILE_STUB_COUNT notify_op1=1 notify_op2=1 det_notify_op1=0 det_notify_op2=0
```

C3 (`console-no-master-end.log`):

```
NAC_RT_PROFILE_MOCK_DET det=0 stock=1
NAC_MASTER_WAIT owned=0 wait=60s attempt=1 pid=1015 lived=0 comm=UIFwkMasterProc
NAC_MASTER_WAIT owned=0 wait=60s attempt=2 pid=1475 lived=0 comm=UIFwkMasterProc
NAC_MASTER_START_FAILED attempts=2
SIX_PROFILE_STUB_COUNT register=4 det_register=0 skipped=0 promote=0
SIX_PROFILE_STUB_COUNT notify_op1=1 notify_op2=1 det_notify_op1=0 det_notify_op2=0
```

C4 (`console-exception-end.log`):

```
NAC_RT_PROFILE_MOCK_DET det=0 stock=1
NAC_MASTER_WAIT owned=1 wait=19s attempt=1 pid=1020 lived=0 comm=UIFwkMasterProc
SIX_PROFILE_STUB_COUNT register=3 det_register=0 skipped=0 promote=0
SIX_PROFILE_STUB_COUNT notify_op1=1 notify_op2=1 det_notify_op1=0 det_notify_op2=0
```

Preflight lines (host stdout):

```
C1: SIX PREFLIGHT DEADLINE after 300s (probes=24, no OWNED); no click, no-claim
C2: SIX PREFLIGHT master_owned=yes after 9s (probes=1)
C3: SIX PREFLIGHT DEADLINE after 300s (probes=23, no OWNED); no click, no-claim
C4: SIX PREFLIGHT master_owned=yes after 9s (probes=1)
```

## 4. Aggregate and decision-table reading

**Control arm: owned 2/4** (C2, C4), stalls 2/4 (C1, C3).

`b8-det-2026-12-08.md` §5 decision table has rows for "C owned 0–1/4" and
"C owned ≥3/4"; **2/4 is in neither row**. The honest reading:

* The lane is **flaky, not deterministically stalled**: the identical command
  and image owned twice and stalled twice. No single-boot ownership result is
  meaningful on its own.
* Neither template reading applies: I cannot say "the stub's timing was the lost
  `[0xf5]`" (that needs C 0–1/4), and I cannot say "lane was healthy" (needs
  C ≥3/4). The treatment comparison needs the D arm's own 4 boots, read against
  this 50 % control rate, not against an assumed deterministic stall.
* The stock stub sent its notify pair in every boot, stalls included. Pair
  presence alone therefore does not predict ownership in this lane, which is
  the mechanism shape §2.4 describes (pair not delivered to the registering id
  / before its `registerMe`) but does not prove it.

No accept/reject statement about `NAC_PROFILE_DET=1` is made here.

## 5. No-claim / side observations (not B8, not counted)

### 5.1 Witness HOME-stage exception in both owned runs

C2 and C4 printed, right after a real media open frame
(`pixels=10712`, `connected_frame=true`):

```
SIX witness exception: IndexError('list index out of range')
```

and finished with `tag=exception`, `pass=False`, `no_claim=False`,
`witness_dispatches_total=0`. This is witness-side (the HOME-witness lane,
after the master was already owned); it does not affect the
`NAC_MASTER_WAIT` ownership measurement, which is guest-emitted earlier. It
does mean those two runs carry **no g2/HOME verdict**. The witness catches the
exception and prints only its repr, so the exact line is not localized. Next
discriminating observation: rerun one boot with `SIX_HOME_WITNESS=0` (legacy
HOME path) to confirm the crash is in the home_witness lane, or add a
`traceback.print_exc()` to `observe()` in `tools/six_tile_witness.py`.

### 5.2 Tile open is not claimed

C2/C4 show real media frames (10712 non-black px) but `open=False` in the
verdict (`bridge_loaded=false`, `gl_swap=false` fail closed). No tile-open
claim is made from this lane.

### 5.3 Control edges are not visible

`SIX_PROFILE_STUB_EDGES` is empty in all four controls by construction: it greps
the det-prefixed `NAC_PROFILE_MOCK_*` edges, while the stock stub writes
`NAC_MOCK_PROFILE_*`. The control's register/notify **order** therefore cannot
be read from this block, only the counts in §3.

### 5.4 `check_host.sh` exit 1 (unresolved)

`sh tools/check_host.sh` exited 1 in this worktree with its output truncated by
`tail -20` (the last lines are a stock-lane command fixture, no visible FAIL).
It was not rerun to avoid competing with the fleet's QEMU lanes. Next
discriminating observation: rerun with the full log captured and read the first
failing test. This is independent of the four boots above.

## 6. Reproduce

Runs: §2 command with `SIX_EVIDENCE` pointing at a fresh short dir; the guest
runtime must be the §1 image (sha256 above) or the arm is not the same one.
Durable copies of the end-of-run consoles and `summary.json`:
`evidence/b8det-wave5-control/c1..c4/` (this commit).
