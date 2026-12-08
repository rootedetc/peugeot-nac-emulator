# Wave-2 launch — one command per lane, one worktree per lane (2026-12-08)

**Lane:** `zeron/fleet-wave2-launch` (worktree `fleet-wave2-launch`).
**Status:** offline prep READY — **no runtime run was made here**, no QEMU was
started, no evidence was produced. This note is the **run plan** for the lead;
the board ([`STATUS-2026-12-08.md`](STATUS-2026-12-08.md)) owns every verdict.
`vehicle_tested=false`, `installable=false`, `installability_verified=false`.

Read with [`../GOALS.md`](../GOALS.md) (G2, D9), [`g2-combined-2026-12-08.md`](g2-combined-2026-12-08.md)
(the six-tile observer and its env), [`re/b8-master-stall-2026-12-07.md`](re/b8-master-stall-2026-12-07.md)
(B8 gate, shims, §7 A/B) and [`FLEET-BRIEF-2026-11-29.md`](FLEET-BRIEF-2026-11-29.md)
(gate/slot/port discipline).

---

## 1. Why the last wave cost six boots and returned nothing

| Fact | Evidence | Consequence |
|---|---|---|
| `emulator-rt/images/.qemu-rt.lock` is **exclusive per workspace** (`flock`, `tools/qemu_rt3.py:1641`) | board 2026-12-07/08 | **one QEMU per worktree**; six lanes need six worktrees, on top of the ten gate slots |
| The g2 x6 launch line was **hand-typed** and passed `NAC_RT_AFW_NATIVE=1` instead of the rt-start W1 set (`NAC_W1_BROKER_HOOK=1`, `NAC_W1_ONCE=1`) | `/tmp/g2-launch3.sh`, `/tmp/g2-*-*/console-guest-exit.log` | the W1 broker hook never armed; every tile ended before command 1 |
| `NAC_MOCK_BROKER_GATE_GIVEUP` was read as the failure | same consoles | it is a **normal line**: `evidence/w6-app-lucshow-5/console-final.log` has `NAC_MOCK_BROKER_ROUND n=1` *and* `GIVEUP` in one healthy boot |
| The combined lane exits on its own when the HMI process ends (`wait $combined_pids`, `NAC_RT_COMBINED_EXIT=`) | `emulator-rt/guest/rt-start.sh:745` | a killed HMI ends the boot cleanly → the old tag `guest-exit` with `sent_commands=0` |
| The B8 batch used the same line | `/tmp/b8-launch.sh` | no B8 verdict either (5/6 no-claim) |

## 2. What this package changed (offline only)

### 2.1 `tools/g2_combined.py` — the W1 lane env + named early exits

* `LANE_ENV = {NAC_W1_BROKER_HOOK=1, NAC_W1_ONCE=1, NAC_W1_BROKER_SECS=150}`
  is applied in `_boot` for **every tile** (`apply_lane_env`, printed as
  `G2 LANE_ENV …` in the console). Previously only `apps` armed the hook.
  `NAC_W1_ONCE=1` keeps the hook's background re-registration from resetting
  the broker descriptor type (`services.d/15-app-services.sh` §106);
  `NAC_W1_BROKER_SECS` bounds that loop so no helper outlives the tile.
* `SIX_BOOT_RETRIES=0` / `SIX_TILE_RETRIES=0` are pinned (a retried tile is a
  second HOME dispatch).
* `early_exit_tag()` names a boot that ended **before any command**:
  `guest-exit-hmi` (`NAC_RT_COMBINED_EXIT=`) or `gate-giveup`
  (`NAC_MOCK_BROKER_GATE_GIVEUP`). A run that sent anything keeps its own tag,
  and the `helpers-not-staged` fail-closed rule is unchanged (helpers never
  staged → no dispatch).
* Tests: `tests/test_g2_combined.py` now 64 (13 new: `LaneEnv`, `EarlyExit`,
  `BrokerGateMarkers`), plus `tests.test_home_witness tests.test_home_witness_wiring` 70.
  The gate-fix commit is `6f23befa`.

**What the fix does NOT establish:** that six parallel guests now finish. The
W1 set is what the debug lanes documented; whether the *combined* lane's HMI
survives the tile router under six-way load is exactly what the g2 wave
measures. A lane that dies differently now says so by name.

### 2.2 `tools/wave2_launch.py` — generated lanes

```
python3 tools/wave2_launch.py --dry-run --lane probe        # staging checks (3 boots)
python3 tools/wave2_launch.py --dry-run --lane b8 --count 3 # B8 A/B (6 boots)
python3 tools/wave2_launch.py --dry-run --lane g2           # G2 six tiles (6 boots)
```

Each command **plans** lanes (worktree, branch, slot, run dir, memory, env) and
each lane's **one line** is `cd <worktree> && <env> sh tools/qemu_gate.sh <tool>`.
Without `--dry-run` it also creates what the plan needs:

* `git worktree add -B <branch> <path> main` per lane (`/tmp/nac-wave2/…`); a
  reused worktree must be clean and registered, a prunable record is pruned,
  a non-worktree directory is refused;
* the guest runtime: `--share-payload <worktree with emulator-rt/images>` copies
  `rt.cpio.gz` / `rt-stock.cpio.gz` into the lane (SHA-256 compared, source read
  only; the image is host-side emulator output — no firmware byte is read or
  written), or `--build-payload` runs `NAC_RT_MINIMAL=1 tools/prepare_rt.py`
  (expensive: only right before a granted window).

Rules the generator enforces: ten slots (`NAC_QEMU_SLOTS=10`,
`NAC_QEMU_SLOT_PREF=1..10`, distinct), ports from `tools/qemu_slots.py`,
`NAC_RT_SMP=1`, `NAC_RT_MEM=512M` (`1G` for phone / nav / settings), run dirs
≤ 70 bytes for the QMP socket (`/tmp/w2/…`), `NAC_RT_STREAM_PARK=0`.
`--lane all` (12 lanes at `--count 3`) is refused, not truncated: B8 and g2 run
as two commands in the brief's order. Tests: 50 in `tests/test_wave2_launch.py`.

**Extra lanes need extra worktrees.** Six more `git worktree add` (≈50 MB each
before a payload) on the owner Mac; if disk is tight, run probe+B8 (9 lanes)
then g2 (6) in two waves and drop the probe worktrees after.

---

## 3. Run order for the lead (gated; nothing here starts on its own)

### 3.0 Once, offline (no QEMU)

```sh
cd /Users/marko/Documents/peugeot && git pull --rebase
WT=/Users/marko/.local/share/opencode/worktree/b7cbce/fleet-wave2-launch
# plan only — touches nothing:
python3 $WT/tools/wave2_launch.py --dry-run --lane probe --readouts
```

Then create the lanes. `--share-payload` needs a worktree whose
`emulator-rt/images/rt.cpio.gz` is already built (e.g. `fleet-g2-combined`);
pick the **newest** one and record the SHA-256 it prints (it goes in the plan).

```sh
python3 $WT/tools/wave2_launch.py --lane probe --count 3 \
    --share-payload /Users/marko/.local/share/opencode/worktree/b7cbce/fleet-g2-combined \
    --base zeron/fleet-wave2-launch --out /tmp/w2-plan-probe.txt
# then read /tmp/w2-plan-probe.txt: three one-line commands (slots 1-3)
```

The generator branches each lane from `--base` (here this branch, so the fixed
`g2_combined.py` and the launcher go with it).

### 3.1 Probe: 3 lanes, slots 1-3 (≈25-35 min) — **always no-claim**

```sh
probe-nodisp-01  grep -a 'NAC_MASTER_PRELOAD path=' <run>/console*.log   # must be ABSENT
probe-arm-02     grep -a 'NAC_MASTER_PRELOAD path=' <run>/console*.log   # must show the path
probe-shim-03    grep -aE 'NAC_PROFILE_MULTI_(READY|NAME_OWNED)' <run>/console*.log /tmp/nac-profile-multi.log
```

* **staging confirmed** when `probe-arm` prints `NAC_MASTER_PRELOAD path=…`
  and the master reaches its first marker, and `probe-shim` prints the
  provider's `NAC_PROFILE_MULTI_NAME_OWNED` (or `NAME_BUSY`). Then 3.2 can
  measure.
* **staging inert** (no `NAC_MASTER_PRELOAD path=` in the arm, or
  `PROFILE_MULTI… MISSING`): **stop**, the delivered image does not carry the
  shims — rebuild with `--build-payload` (the B8 pin §6 P2) and rerun 3.1. Do
  not spend six B8 boots on inert knobs.
* The probe tile is the warm-up tile and is never clicked, so its
  `summary.json` is a no-claim by construction; it may also end
  `no-master`/`tag=…` — that reading is "staging + boot", not a B8 result.

### 3.2 B8 A/B: 6 lanes, slots 1-6 (≈30-45 min) — control x3 then shim x3

```sh
python3 $WT/tools/wave2_launch.py --lane b8 --count 3 \
    --share-payload <same source> --base zeron/fleet-wave2-launch \
    --out /tmp/w2-plan-b8.txt
```

Run the three `b8-control-*` lines **first**. If all three control boots own
(`NAC_MASTER_WAIT owned=1`), the lane is healthy that window: the shim proves
nothing and the run repeats until a control boot stalls (B8 pin §7).

Readout per lane (in `/tmp/w2-plan-b8.txt` and `--readouts`):

```sh
R=/tmp/w2/b8c-1                      # or /tmp/w2/b8s-4…6
grep -a 'NAC_MASTER_PRELOAD path=' $R/console*.log                  # observer armed?
grep -aE 'NAC_MASTER_GATE_(READY|OPCODES|ARMED)' $R/console*.log $R/master-stderr*.log
grep -ac 'NAC_MASTER_GATE_PATCH_REFUSED' $R/console*.log $R/master-stderr*.log   # must be 0
grep -a 'NAC_MASTER_GATE_THIS' $R/console*.log $R/master-stderr*.log
grep -aE 'NAC_MASTER_(START|WAIT|START_FAILED)' $R/console*.log     # owned rate
```

Decision table (B8 pin §7, unchanged):

| control | shim | reading |
|---|---|---|
| all `owned=1` | n/a | lane healthy; **no statement** about the shim; repeat |
| stall, `state=waiting_f5` | `owned=1` x3 | multi-client `[0xf5]` **is** the cause for this lane |
| stall, `state=waiting_f5` | still `waiting_f5` | notify reaches the plugin, not `[0xf5]`: user-switch **service** leg next |
| stall, `state=waiting_f6` | any | provider irrelevant; NSM session-sync leg is the target |
| stall, no `NAC_MASTER_GATE_*` | n/a | observer never loaded → arm inert, rerun 3.1 |

### 3.3 G2: 6 lanes, slots 1-6 as 3.2 frees them (≈35-45 min)

```sh
python3 $WT/tools/wave2_launch.py --lane g2 \
    --share-payload <same source> --base zeron/fleet-wave2-launch \
    --out /tmp/w2-plan-g2.txt
```

Env per tile is the `g2-combined-2026-12-08.md` §3 row **plus** the W1 fix; the
nav lane is planned and is reported `separate:nav` (it is expected to abort).

Readout, per run dir `/tmp/w2/g2-<tile>-<n>`:

```sh
grep -a 'G2 LANE_ENV' $R/console*.log                       # the fix armed W1
grep -aE 'G2 (PREFLIGHT|DONE)|G2 [a-z]+ (open=|home=)' $R/console*.log
cat $R/g2-verdicts.json                                     # open/home/evidence
```

`tag=guest-exit-hmi` / `tag=gate-giveup` with `sent_commands=0` is a **harness
no-claim** that names the cause; `tag=helpers-not-staged` is the fail-closed
rule (no dispatch). A tile that reaches `G2 DONE … pass=True` still needs the
**PNG review** (G2 wording) before any board claim.

All six together (no QEMU):

```sh
python3 tools/g2_combined_summary.py --scan '/tmp/w2/g2-*'    # G2 ALL {…}
```

### 3.4 Content lanes (after 3.2/3.3, slots as they free)

The content lanes are unchanged and live in their own notes; they go through
the same discipline (own worktree, own slot, `NAC_QEMU_SLOTS=10`):

| lane | note | command source |
|---|---|---|
| SWL retry4c (sd-card transport) | `swl-driverA-run-2026-12-07.md` | lane note |
| phone run15 (extended key sweep) | `phone-run-2026-12-07.md` | lane note |
| climate b4-run3 b/c | `climate-r1-run-2026-12-07.md` | lane note |
| stock-writer r2 | `media-stockwriter-run-2026-12-07.md` (+ `re/media-stockwriter-2026-12-07.md`) | lane note |
| drive run3 | `drive-content-run-2026-12-07.md` | lane note |
| settings B9 | `settings-b9-run-2026-12-07.md` | lane note |
| nav run5-wd | `nav-holder-run-2026-12-07.md` | lane note |
| internet A/B | `re/internet-service-contract-2026-12-07.md` | lane note |

### 3.5 D9 aggregate at the end (one command, no QEMU)

```sh
python3 tools/acceptance_aggregate.py --root evidence \
    --g2 /tmp/w2/g2-media-1 /tmp/w2/g2-phone-2 /tmp/w2/g2-settings-3 \
          /tmp/w2/g2-drive-4 /tmp/w2/g2-apps-5 /tmp/w2/g2-nav-6 \
    --out evidence/acceptance-report-2026-12-08-wave2
# exit 0 only when every in-scope criterion is PASS and every PASS re-verifies
git add evidence/acceptance-report-2026-12-08-wave2 && git commit
```

(The index in `/tmp/w2/g2-<tile>-<n>` is the tile's position in the plan, not
the slot; `--g2` takes the run dirs the plan printed.)

### 3.6 After the wave

* `pgrep -fl qemu-system-arm` → none; `ls /tmp/nac-qemu-gate.lock.slot*` → none.
* Each lane's `status:` line (in `--readouts`) checks its own worktree lock and
  its run dir; the `stop:` line talks only to that lane's QMP socket.
* Drop the worktrees when the wave is read out (`git worktree remove <path>`);
  the run dirs under `/tmp/w2` are the evidence to copy first.

## 4. What is no-claim right now

* **No QEMU in this package.** The gate fix, the launcher, the probe design and
  the 50 + 64 offline tests are all that exist; every verdict above is unmeasured.
* The W1 env is the *debug-lane* set; that it makes the **combined** lane's HMI
  survive six parallel boots is the hypothesis the g2 wave tests, not a result.
* The staging probe cannot pass or fail a tile; it only says whether the guest
  image carries the shims. `/tmp/nac/libNacMasterGateProbe.so` did not exist on
  this host at prep time and no evidence file in the tree shows it in a
  delivered image — assume nothing until 3.1 prints `NAC_MASTER_PRELOAD path=`.
* `NAC_MOCK_BROKER_GATE_GIVEUP` is **not** a failure signal and not a staging
  marker; no harness in this package greps it for anything but a tag.
* The g2 tile envs are copied from the run note, not re-derived; a fixture
  drift in the note propagates here by design (one source).
