# Ext-temp run9 — did the rename/relisten knobs disturb master startup? (offline diagnosis + run plan)

**Lane:** `zeron/fleet-exttemp-b8` (worktree
`/Users/marko/.local/share/opencode/worktree/b7cbce/fleet-exttemp-b8`).
**Mode:** OFFLINE ONLY. **No QEMU was started**, no gate lock, no `prepare_rt`
build, no firmware/QML/binary edit. The lead owns slots, the rebuild and the
verdict.
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Everything here is a **diagnosis of committed
and on-disk evidence** plus a **decision rule**; no runtime result is claimed and
the ext-temp value path stays **no-claim**.

**Inputs read:** `evidence/ext-temperature-2026-12-07/run6/console-final-end.log`
(run6, `owned=1`) and the four on-disk run7/run8 consoles
`/tmp/exttemp-run{7,7-attempt2,8,8-attempt2}/console-no-master-end.log`.
Earlier RE: [`notes/re/exttemp-master-sensorplane-2026-12-07.md`](re/exttemp-master-sensorplane-2026-12-07.md)
§5/§6/§7, [`notes/exttemp-run7-2026-12-07.md`](exttemp-run7-2026-12-07.md).
B8 model: [`notes/re/b8-master-startup-pin-2026-12-06.md`](re/b8-master-startup-pin-2026-12-06.md) §4–§5.

---

## 0. Verdict (read this if you read nothing else)

> **The rename/relisten knobs are NOT implicated. They never ran.**
> In all four run7/8 attempts `NAC_MOCK_VEHICLE_SENSOR_RENAME=1` reached the
> **guest boot line** but **not the helper process**: there is **zero**
> `NAC_MOCK_VEHICLE_SENSOR_RENAME_ARMED` line — and that line is printed **in the
> shim's constructor before any guard** (`nac_mock_vehicle.c`, knob-parse block),
> so its absence proves the variable was not in the helper's environment, not
> that a guard declined to fire. Consequently there is also **zero**
> `NAC_MOCK_VEHICLE_MASTER_OWNER`, `RENAME_BEGIN`, `RENAME_RELEASE`,
> `RENAME_REQUEST` and `PEER_RELISTEN`. The R-a/R-b experiment was **not
> executed** in run7/8, and run7/8 cannot be read as evidence about it in either
> direction. (`PEER_RELISTEN` was not even passed on the run line.)

Two separate facts follow, and they must not be conflated:

| # | fact | status |
|---|---|---|
| **F1** | run7/8 = **B8 master stall**, two attempts each, `owned=0`, `NAC_MASTER_START_FAILED attempts=2` | **observed** (4/4 attempts) |
| **F2** | the knobs never reached the helper, so run7/8 are **inconclusive about R-a/R-b** — not a negative result | **observed** (`ARMED` absent) |

**Is the B8 stall caused by the knobs?** Statically and evidentially, **no
mechanism survives**: the only knob that reached the guest at all
(`SENSOR_RENAME`) could not act before the master owned the name — it is gated on
`g_master_owned`, which `master_owner_tick` writes only **after** `org.ovip.uifwk`
is owned, which in this lane happens **only after** the gate in §2 is satisfied.
The knob is therefore *downstream of the failure it was accused of causing*.

**What actually differs between run6 and run7/8 — three deltas, all of them
fixture/plumbing, one of them a genuine confounder:**

| delta | run6 (`owned=1`) | run7/8 (`owned=0`) | can it stall the master? |
|---|---|---|---|
| `NAC_RT_EXT_TEMP_AVAIL=1` (the **pre-master PCL fixture**) | **present** | **ABSENT** — dropped by the `485db123` merge regression (§3), not by the run command | **best remaining candidate — see §3.1**; the only delta with a plausible route to master startup |
| `NAC_MOCK_EXT_TEMP_RAW=117` | present | ABSENT (same regression) | no (values only; not a gate) |
| `NAC_MOCK_VEHICLE_SENSOR_RENAME=1` | absent | present on the boot line only | **no** (never reached the helper; would be downstream anyway) |

`NAC_MOCK_VEHICLE_PEER_RELISTEN` was **never set** in run7/8, so the "relisten"
third of the spawn question is not a variable at all — it is an **untested
control**.

---

## 1. Run6 vs run7/8: exact env diff (measured from the consoles)

The lane is otherwise **identical** in all five runs: `NAC_RT_MODE=combined`,
`NAC_RT_AFW_NATIVE=1`, `NAC_RT_AEC_DEBUG=1`, `NAC_RT_SEED_RCT=1`,
`NAC_RT_DBUS_TRACE=1`, `NAC_RT_SMP=1`, `NAC_RT_STREAM_PARK=0`, port 5755. So the
"AFW-native variant A shim (`f3665a8`)" and the NSM/ProfileManagement wiring are
**not** variables between run6 and run7/8 — they are held constant (§2 checks
them anyway).

| key | run6 | run7 | run7-a2 | run8 | run8-a2 |
|---|---|---|---|---|---|
| `NAC_MOCK_VEHICLE_SENSOR_RENAME` | — | `1`* | `1`* | `1`* | `1`* |
| `NAC_MOCK_VEHICLE_PEER_RELISTEN` | — | — | — | — | — |
| `NAC_RT_EXT_TEMP_AVAIL` | `1` | **—** | **—** | **—** | **—** |
| `NAC_MOCK_EXT_TEMP_RAW` | `117` | **—** | **—** | **—** | **—** |
| `SENSOR_RENAME_ARMED` (helper marker) | — | **0** | **0** | **0** | **0** |
| `NAC_PCL_SEED_INIT` / `_READ` / `NAC_EXT_TEMP_AVAIL_SEED` | 1 / 1 / 1 | **0** | **0** | **0** | **0** |
| `NAC_RCT_SEED` | 1 | 1 | 1 | 1 | 1 |

`*` present on the `/nac/enter-guest.sh` boot line only. Reproduce with:

```sh
# env of each run (the consoles wrap the entry line, hence the two-space squash)
for d in exttemp-run7 exttemp-run7-attempt2 exttemp-run8 exttemp-run8-attempt2; do
  printf '%-22s ' "$d"
  python3 - "$d" <<'PY'
import re,sys
L=open(f'/tmp/{sys.argv[1]}/console-no-master-end.log',encoding='utf8',errors='replace')
j=re.sub(r'  ','',' '.join(l.replace('\r','') for l in L.read().splitlines()[:460]))
g=lambda p:(re.search(p,j).group(1) if re.search(p,j) else 'ABSENT')
print('RENAME=',g(r'SENSOR_RENAME=(\d)'),'RELISTEN=',g(r'PEER_RELISTEN=(\d)'),
      'RAW=',g(r'MOCK_EXT_TEMP_RAW=(\d+)'),'AVAIL=',g(r'EXT_TEMP_AVAIL=(\d)'))
PY
done
# helper-side truth: ARMED is printed in the ctor, before every guard
grep -ac 'NAC_MOCK_VEHICLE_SENSOR_RENAME_ARMED' /tmp/exttemp-run8/console-no-master-end.log   # -> 0
```

### 1.1 Why `ARMED` absent ⇒ "never reached the helper"

`nac_mock_vehicle.c`, constructor / knob-parse block:

```c
g_sensor_rename = rn && rn[0] == '1' && !rn[1];
if (g_sensor_rename)
    fprintf(stderr, "NAC_MOCK_VEHICLE_SENSOR_RENAME_ARMED name=… after_master=… once=1\n");
```

The `ARMED` line is emitted **unconditionally at construction** when the value is
exactly `1`, *before* any master-ownership check. So:

| observation | meaning |
|---|---|
| `SENSOR_RENAME_ARMED` present, `MASTER_OWNER`/`RENAME_*` absent | knob armed, master never owned the name → R-a **not tested** |
| `ARMED` absent, `SENSOR_RENAME_INVALID` absent | **the variable never entered the helper's environment** ← run7/8 |
| `SENSOR_RENAME_INVALID` present | typo; knob off |
| `NAC_MASTER_START_FAILED` + `ARMED` absent | lane no-claim (B8); **no statement about the knob** |

### 1.2 Why the boot line is not enough (the plumbing gap)

The helper is launched by `20-vehicle-status.sh`, which forwards a **fixed,
explicit** variable list:

```sh
NAC_MOCK_VEHICLE_SECS=… NAC_MOCK_VEHICLE_SIGNALS=… NAC_MOCK_VEHICLE_CLOCK=…
NAC_MOCK_VEHICLE_VERBOSE=… NAC_MOCK_VEHICLE_DEFAULT=… NAC_MOCK_VEHICLE_TAGIDS=…
NAC_MOCK_BROKER_ROUNDS=… LD_PRELOAD=/tmp/nac/libNacMockVehicle.so /bin/busybox sleep 86400 &
```

**Two independent hops lost the knobs.** First, the fixture hop (§3: the
`qemu_rt3.py` merge regression dropped `NAC_RT_EXT_TEMP_AVAIL` /
`NAC_MOCK_EXT_TEMP_RAW`, so run7/8 could not seed). Second, the helper hop below:
`NAC_MOCK_VEHICLE_SENSOR_RENAME` and `NAC_MOCK_VEHICLE_PEER_RELISTEN` are **not
in that list** in **either** copy
(`emulator-rt/guest/services.d/20-vehicle-status.sh` and
`emulator-rt/guest/stock-overlay/scripts/mocks/20-vehicle-status.sh`). A variable
merely present in the guest's shell environment is therefore **dropped** at the
helper launch. Verified offline:

```sh
grep -n 'SENSOR_RENAME\|PEER_RELISTEN' emulator-rt/guest/services.d/20-vehicle-status.sh \
     emulator-rt/guest/stock-overlay/scripts/mocks/20-vehicle-status.sh   # -> no match
```

`tools/qemu_rt3.py` **does** forward both keys to the guest (lead commit
`4719619a`), and the run7/8 boot line proves it — but `qemu_rt3.py`'s forwarding
and the helper's `Environment=`-style launch are **two different hops**, and only
the first was fixed. This is the same class of loss the media CAS lane already
suffered (`notes/exttemp-run7-2026-12-07.md` §3 predicted it; §3 said "the guest
check is `NAC_MOCK_VEHICLE_SENSOR_RENAME_ARMED` — if that line is absent, the
knob never reached the helper and run7 measured **nothing**"). run7/8 is exactly
that outcome.

**Lead action (2 lines, one file each):** add both variables to the forwarding
prefix in **both** `20-vehicle-status.sh` copies. Until then **every run9 variant
below is inert** — the `ARMED` line is the go/no-go gate for the whole plan.

---

## 2. Did the knobs interact with master ownership? (the ordering trace)

### 2.1 Master-start guard, and where ownership is decided

`hmi-start.sh` `start_master_guarded` (unchanged by this package):

```
NAC_MASTER_PROBE → NAC_MASTER_BUS_WAIT(≤30 s) → [mock wait/restart] →
NAC_MASTER_SVC_WAIT → NAC_MASTER_START attempt=N → start_native(master) →
NAC_MASTER_PID → loop ≤ NAC_MASTER_OWN_WAIT_SECS (default 60) master_owned() →
NAC_MASTER_WAIT owned=… → (one retry) → NAC_MASTER_START_FAILED attempts=2
```

**All five runs took the identical guard path** — same `MOCK_DEAD … lived=0` /
`MOCK_RESTART_FAILED` pair for ProfileManagement and the vehicle mock, same
`SVC_WAIT wait=0s missing=none`, same 60 s verdict. The guard never learns about
either knob.

### 2.2 The knob can only run after ownership — so it cannot cause it

```
main loop (200 ms poll):
  carinfo_owner_tick()
  master_owner_tick()      → dbus_bus_name_has_owner(org.ovip.uifwk), every 5 s
                             sets g_master_owned and prints MASTER_OWNER on the 0→1 edge
  sensor_rename_tick(now)  → returns immediately unless g_master_owned
```

`sensor_rename_tick`'s guard order is knob → once → **`g_master_owned`** →
attempts → `GetNameOwner(sensor) == our unique name`. `g_master_owned` is written
**only** by `master_owner_tick`, i.e. **only after** `org.ovip.uifwk` is owned.
In this lane the master owns that name only after the B8 gate (§2.3) is
satisfied. **Therefore the flap is strictly downstream of the event that failed
in run7/8.** It cannot change name-flap timing relative to master start, cannot
take `com.contiautomotive.sensor` earlier than the ctor already does (the ctor's
`RequestName` is the *same* name, unchanged), and cannot race the master's
connect — by construction it is unreachable until after the master has already
won.

The same argument applies to `peer_relisten`: it runs **only** inside
`peer_listen_and_ready()` **after** a failed first `dbus_server_listen`, i.e. on
a path where there is *no* peer server at all. In run7/8 the first listen
succeeded (`NAC_MOCK_VEHICLE_PEER_READY addr=unix:path=/tmp/nac-sensor-bus`), so
even if it had been armed it would have been a no-op.

### 2.3 What did fail — the B8 gate, unchanged from the pinned RE

The master's own interposer trace (`SIX_MASTER_TAIL` / `SIX_MASTER_ATTEMPT*`),
same instrumentation in both runs. Method sequence, in order:

```
run6  (owned=1): … registerMe → … GetSessionState ×2 → confirm → SetSessionState
                 → RequestName(#2) → onRequestApplicationDetails ×2   ⇒ OWNED
run8  (owned=0): … registerMe → … GetSessionState ×2 → SetSessionState
                 → setSignals ×3                                      ⇒ (trace ends)
```

`onRequestApplicationDetails` is exactly the
`CUIFwkMasterProcess::sltHMIMasterInitialized`-side traffic the B8 pin
(`notes/re/b8-master-startup-pin-2026-12-06.md` §4) names as the point at which
`org.ovip.uifwk` gets registered. run8 never reaches it; **all four run7/8
attempts show the same cut**:

```sh
L=/tmp/exttemp-run8/console-no-master-end.log
for pat in 'method=confirm' 'onRequestApplicationDetails' 'method=RequestName'; do
  printf '%-32s %s\n' "$pat" "$(sed -n '/SIX_MASTER_TAIL/,/SIX_MASTER_TAIL_END/p' "$L" | tr -d '\000' | grep -c "$pat")"
done
# run8 -> confirm 0 / onRequestApplicationDetails 0 / RequestName 1
# run6 -> confirm 1 / onRequestApplicationDetails 2 / RequestName 2
```

This is the pinned B8 shape: a **no-retry AND gate** fed by one-shot
`ProfileManagement.notifyClient` (`[0xf5]`) and NSM `GetSessionState` `[0xf6]`.
run7/8 stalled **at the ordinary ProfileManagement/NSM one-shot gate**, with the
knobs not even present in the helper.

### 2.4 Secondary observation, labelled as a *hypothesis*, not a cause

run7/8 also show **5 `setSignals` calls on the master's own peer connection
before the master start completes** (run6's equivalent window has none), and the
trace ends on three more `setSignals`. Because `NAC_MOCK_VEHICLE_VERBOSE=1` was
**not** set in run7/8 either, the mock never logged the corresponding
`CALL conn=peer` lines, so the *senders* cannot be attributed from the console.
Two readings are consistent with the evidence and this note does **not** pick
between them:

* they are pre-existing traffic from other clients that the missing
  `VERBOSE`/`LOG_SENDS` simply made visible in the interposer but not in the mock
  log; or
* the earlier `NAC_MASTER_MOCK_RESTART … what=vehicle` re-sourced
  `20-vehicle-status.sh`, which `rm -f`s `/tmp/nac-sensor-bus` and relaunches the
  helper **without** the two knobs, leaving a stale peer socket for the first
  `connectToPeer`.

Either way it is a **fixture/plumbing** fact, not a knob fact, and re-running with
`PEER_RELISTEN` armed plus `VERBOSE=1` (variants C/D below) is the cheap way to
attribute it, rather than a reason to delay the run9 set.

---

## 3. Root cause of the dropped fixture: a **still-live `qemu_rt3.py` regression**

This is not a run7/8 configuration mistake. It is a repository bug on `main`
today, and it blocks **every** future ext-temp fixture run — including run9
variant A. It is therefore a **hard precondition** for the whole run9 plan.

**The facts (all `git`-verifiable, offline):**

| check | result |
|---|---|
| commit `62da13ce` ("data: opt-in outside-temperature availability fixture and readout") **adds** `'EXT_TEMP_AVAIL', 'EXT_TEMP_WAIT'` to the `NAC_RT_*` forward list and `'NAC_MOCK_EXT_TEMP_RAW'` to the `NAC_MOCK_*` verbatim list | present (2 hits) |
| `62da13ce` is an **ancestor of HEAD** | yes |
| merge `485db123` ("Merge branch 'zeron/orch-wave-temperature' into fleet-status-temp **(union: … qemu_rt3 forwards)**") | the resolution **kept parent 1's `qemu_rt3.py`**, which does **not** contain the forwards |
| parent 1 `53adc130` | `EXT_TEMP_AVAIL` = **0** hits, `62da13ce` **not** an ancestor |
| parent 2 `aaf486a3` | `EXT_TEMP_AVAIL` = **1** hit, `62da13ce` **is** an ancestor |
| merge result `485db123` | `EXT_TEMP_AVAIL` = **0** hits  ← the forwards were dropped here |
| HEAD | `EXT_TEMP_AVAIL` = **0**, `EXT_TEMP_WAIT` = **0**, `NAC_MOCK_EXT_TEMP_RAW` = **0** |

Reproduce:

```sh
git show 62da13ce:tools/qemu_rt3.py      | grep -c 'EXT_TEMP_AVAIL'   # 2  (added)
git show 485db123^1:tools/qemu_rt3.py    | grep -c 'EXT_TEMP_AVAIL'   # 0  (parent 1)
git show 485db123^2:tools/qemu_rt3.py    | grep -c 'EXT_TEMP_AVAIL'   # 1  (parent 2)
git show 485db123:tools/qemu_rt3.py      | grep -c 'EXT_TEMP_AVAIL'   # 0  (merge lost it)
git show HEAD:tools/qemu_rt3.py          | grep -c 'EXT_TEMP_AVAIL'   # 0  (still lost)
```

**Consequence, stated precisely.** `hmi-start.sh` reads
`NAC_RT_EXT_TEMP_AVAIL` **inside the guest** (`hmi-start.sh:1008`), and
`qemu_rt3.py`'s forwarding loop only passes names on its explicit list. With the
entry missing, the variable never reaches the guest, so the pre-master PCL seed
block never runs. That is exactly run7/8's console:
`NAC_PCL_SEED_INIT` / `NAC_EXT_TEMP_AVAIL_SEED` **absent**, while `NAC_RCT_SEED`
(the loudly-forwarded one) ran normally.

**How run6 got the fixture anyway:** run6 was launched from a worktree whose
`qemu_rt3.py` still carried parent 2's version; run7/8 were launched after the
bad merge reached their base. This is an **inference** from the console evidence
(run6 seeded, run7/8 did not, same command shape) plus the merge fact; it is not
claimed as a verified per-worktree check.

**Fix (lead action, one line):** restore the three names in `tools/qemu_rt3.py`:

```python
# in the 'SEED_LUC' … 'NAV_WAIT_SECS' line of the NAC_RT_* loop:
'EXT_TEMP_AVAIL', 'EXT_TEMP_WAIT',
# in the NAC_MOCK_* verbatim list (next to 'NAC_MOCK_VEHICLE_TAGIDS'):
'NAC_MOCK_EXT_TEMP_RAW',
```

Then re-run `tests/test_ext_temperature_fixture.py`'s
`test_host_env_is_forwarded_to_the_guest` — it **fails on `main` today for
exactly this reason** (pre-existing, reproduced with this package stashed; my
changes do not touch it) and will pass once the forwards are restored.

**This supersedes part of §1's framing only in emphasis:** the fixture's absence
is not a coincidence of run7/8's command line, it is a merge regression. Either
way, the knobs remain unimplicated, and variant A still runs first.

---

## 3.1 The one remaining confounder, once the forwards are restored (was §3)

**Why this matters for master ownership, and why it is unresolved:** the fixture
writes `ERG_OVIP_AD4_BTEL_T_EXT_000 = 01` through the real PCL client **into the
master's persistence store, immediately before `start_master_guarded`**. That
means the master's `CPersistence` store is provably *writable and populated
before the master starts* in run6 and **not** in run7/8. The master constructs
`CSensorFwkProxy`, whose ctor does a real `CPersistence::CKey::CKey(…,
"ERG_OVIP_DRJ_BTEL_UNITS_LANGUAGE_000", 0)` read (`notes/re/exttemp-master-sensorplane-2026-12-07.md`
§2.1), plus `CExtTemperature::SM` key loads. A persistence store that is present
in one run and in an unseeded/other state in the other is a **plausible** route
from the fixture to master init, and it is *not* covered by the RE note (which
analysed run6 only).

This note does **not** claim it is the cause. It is listed as **U1** below and is
exactly why variant **A** (the fixture-restoring control) must run **first**: it
separates "run7/8 stalled because the fixture went missing" from "run7/8 stalled
because this lane is flaky at ~50 % anyway".

**Flakiness baseline (context, not a measurement):** the board's standing
description of B8 is a ~half-rate one-shot provider race
(`notes/STATUS-2026-12-06.md`, `b8-master-startup-pin` §5), and the witness lane
has recent `owned=1` boots (run6, media run2) interleaved with `owned=0` ones.
Four consecutive stalls is **consistent with** that base rate (p≈1/16 under a
fair coin, p≈0.06 at 50 %), so run7/8 do **not** by themselves require a new
cause — which is exactly why the control must be run rather than inferred.

---

## 4. The run9 variants (one line each)

Every variant is the **witness lane** (`tools/six_tile_witness.py`) with the
run6 shape held fixed. Slot placeholder `<slot>`; **run one at a time** —
`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot>`, `NAC_RT_SMP=1`, and
`NAC_RT_STREAM_PARK=0` (fleet brief). Do **not** co-schedule a `prepare_rt`
build (2-slot rule).

**Precondition 0 (all variants, including A): restore the §3 `qemu_rt3.py`
forwards** (`EXT_TEMP_AVAIL`, `EXT_TEMP_WAIT`, `NAC_MOCK_EXT_TEMP_RAW`). Until
then variant A cannot seed its fixture and would silently repeat run7/8; the
`NAC_PCL_SEED_INIT` / `NAC_EXT_TEMP_AVAIL_SEED` line numbers in block B of §6 are
the proof it worked.

**Precondition 1 for all T-variants (the §1.2 helper-forwarding patch must be in
the image):** `NAC_MOCK_VEHICLE_SENSOR_RENAME` and `NAC_MOCK_VEHICLE_PEER_RELISTEN`
added to the forwarding prefix of **both** `20-vehicle-status.sh` copies. If
`SENSOR_RENAME_ARMED` does not appear, the variant measured **nothing** — stop,
fix the plumbing, re-run; do not read the result as R-a/R-b.

| variant | question it answers | knobs |
|---|---|---|
| **A** | control: is run7/8's stall explained by the **missing fixture**? | run6 env **verbatim**, **no** knob |
| **B** | control: does a **dry** run-stamp change anything? | run6 env + all three knobs **`0`** |
| **C** | PEER_RELISTEN **alone** (clean third variable) | run6 env + `PEER_RELISTEN=1` |
| **D** | SENSOR_RENAME alone, default timing | run6 env + `SENSOR_RENAME=1` |
| **E** | SENSOR_RENAME with a **post-ownership delay** (flake lands later) | run6 env + `SENSOR_RENAME=1` + `NAC_MOCK_VEHICLE_RENAME_DELAY_MS=<ms>` |

### variant A — control (fixture restored, no knob) — run this first

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 \
NAC_RT_SEED_RCT=1 NAC_RT_APP_SERVICES=1 NAC_RT_EXT_TEMP_AVAIL=1 \
NAC_MOCK_EXT_TEMP_RAW=117 NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_VERBOSE=1 \
SIX_TILES=media SIX_EVIDENCE=/tmp/exttemp-run9a SIX_BOOT_RETRIES=3 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

### variant B — dry run-stamp (both knobs present and explicitly off)

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 \
NAC_RT_SEED_RCT=1 NAC_RT_APP_SERVICES=1 NAC_RT_EXT_TEMP_AVAIL=1 \
NAC_MOCK_EXT_TEMP_RAW=117 NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_VERBOSE=1 \
NAC_MOCK_VEHICLE_SENSOR_RENAME=0 NAC_MOCK_VEHICLE_PEER_RELISTEN=0 \
SIX_TILES=media SIX_EVIDENCE=/tmp/exttemp-run9b SIX_BOOT_RETRIES=3 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

### variant C — PEER_RELISTEN only

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 \
NAC_RT_SEED_RCT=1 NAC_RT_APP_SERVICES=1 NAC_RT_EXT_TEMP_AVAIL=1 \
NAC_MOCK_EXT_TEMP_RAW=117 NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_VERBOSE=1 \
NAC_MOCK_VEHICLE_PEER_RELISTEN=1 \
SIX_TILES=media SIX_EVIDENCE=/tmp/exttemp-run9c SIX_BOOT_RETRIES=3 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

### variant D — SENSOR_RENAME only (default timing)

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 \
NAC_RT_SEED_RCT=1 NAC_RT_APP_SERVICES=1 NAC_RT_EXT_TEMP_AVAIL=1 \
NAC_MOCK_EXT_TEMP_RAW=117 NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_VERBOSE=1 \
NAC_MOCK_VEHICLE_SENSOR_RENAME=1 \
SIX_TILES=media SIX_EVIDENCE=/tmp/exttemp-run9d SIX_BOOT_RETRIES=3 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

### variant E — SENSOR_RENAME with a post-ownership delay (**requires a shim change, §5**)

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 \
NAC_RT_SEED_RCT=1 NAC_RT_APP_SERVICES=1 NAC_RT_EXT_TEMP_AVAIL=1 \
NAC_MOCK_EXT_TEMP_RAW=117 NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_VERBOSE=1 \
NAC_MOCK_VEHICLE_SENSOR_RENAME=1 NAC_MOCK_VEHICLE_RENAME_DELAY_MS=15000 \
SIX_TILES=media SIX_EVIDENCE=/tmp/exttemp-run9e SIX_BOOT_RETRIES=3 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

**Suggested order: A → D → C → E.** variant A first (cheapest falsification of
the fixture hypothesis and of "this lane is just flaky now"); variant D next (the
original R-a question, now actually armed); variant C third (the clean relisten
control); variant E last (only meaningful once D has told us whether the flap is
reachable at all). variant B is optional — it only proves the knobs parse to
"off" and changes no behaviour, so run it only if the D/C plumbing looks
ambiguous.

**Cost note:** the fixture *env* keys ride the entry line; the `20-vehicle-status.sh`
forwarding patch is a guest payload file and needs a `prepare_rt` build before
any T-variant. That build is the lead's, not this package's.

---

## 5. The delay knob (variant E) — spec only, not implemented here

`NAC_MOCK_VEHICLE_SENSOR_RENAME=1` fires on the **first** `sensor_rename_tick`
tick after `g_master_owned` flips (≤5 s after ownership, plus a 3 s re-attempt
throttle). Variant E asks: *if the flap lands late instead of immediately, does
the master still register?* That needs one new, default-off knob in
`nac_mock_vehicle.c`:

| item | spec |
|---|---|
| env | `NAC_MOCK_VEHICLE_RENAME_DELAY_MS` (default `0` = current behaviour, byte-identical) |
| parse | digits only; `0`/absent ⇒ no delay; a non-numeric value logs `NAC_MOCK_VEHICLE_RENAME_DELAY_INVALID value=… default=0` and behaves as `0` |
| gate | inside `sensor_rename_tick`, **after** the existing `g_master_owned` and once-only guards: `if (delay_ms > 0 && now - g_master_owned_ms < delay_ms) return;` (needs `g_master_owned_ms` recorded in `master_owner_tick` on the 0→1 edge) |
| marker | `NAC_MOCK_VEHICLE_RENAME_DELAY wait_ms=<n> elapsed_ms=<m>` on the tick that actually fires |
| bounds | clamp to `0 … 60000`; a value ≥ the lane's `NAC_MASTER_OWN_WAIT_SECS` window is reported and clamped |

This is **not implemented in this package** — it is a spec for the run9 follow-up
so the variant list is complete and the lead can size the work. Variants A–D need
**no source change**.

---

## 6. The marker / grep list (exact)

```sh
R=/tmp/exttemp-run9<v>          # absolute run dir ($SIX_EVIDENCE)
L=$R/console-final-end.log      # or console.log / console-no-master-end.log

# ---- 0. KNOB PLUMBING (the go/no-go gate; do this FIRST) -------------------
grep -anE 'NAC_MOCK_VEHICLE_(SENSOR_RENAME_ARMED|SENSOR_RENAME_INVALID|PEER_RELISTEN_ARMED|PEER_RELISTEN_INVALID|RENAME_DELAY)' "$L"
#   T-variants: SENSOR_RENAME_ARMED MUST be present, else the variant is INERT.
#   variant A:  ARMED must be ABSENT (no knob passed) - that is the control.

# ---- A. master liveness / ownership / guard path ---------------------------
grep -anE 'NAC_MASTER_(PROBE|BUS_WAIT|MOCK_WAIT|MOCK_OWNER|MOCK_DEAD|MOCK_RESTART|MOCK_RESTART_FAILED|SVC_WAIT|START|CENSUS|PID|WAIT|RETRY|START_FAILED|WATCH_BEGIN|WATCH alive|WATCH died|STALL_POINT|DUMP)' "$L"
#   accept: exactly one NAC_MASTER_START attempt=1 ... NAC_MASTER_WAIT owned=1
#   reject: NAC_MASTER_START_FAILED, owned=0   (B8 - lane no-claim, not a knob verdict)

# ---- B. pre-master fixture (must PRECEDE NAC_MASTER_START) -----------------
grep -anE 'NAC_PCL_SEED_(INIT|WRITE|READ|DONE)|NAC_EXT_TEMP_AVAIL_SEED(_SKIP)?|NAC_RCT_SEED' "$L"
#   accept: NAC_PCL_SEED_READ key=ERG_OVIP_AD4_BTEL_T_EXT_000 ... hex=01 AND
#           NAC_EXT_TEMP_AVAIL_SEED ... value=01, both with a line number BELOW
#           the NAC_MASTER_START line.
#   run7/8 failed exactly here (all three absent) - this block is what variant A restores.

# ---- C. THE sensor-plane client (the discriminator) ------------------------
grep -anE 'NAC_MOCK_VEHICLE_(SOCKADDR|PEER_CONNECT|PEER_READY|PEER_LISTEN_FAIL|PEER_RELISTEN|PEER_RELISTEN_SKIP|REGISTER|CALL conn=peer)|NAC_MOCK_VEHICLE_SEND' "$L"
#   want, in order, AFTER the master start:
#     SOCKADDR addr=unix:path=/tmp/...   ->   PEER_CONNECT (a NEW conn)   ->
#     CALL conn=peer ... member=registerFor   ->   REGISTER ... total=<n> ids=... 405 ...
#   accept: a registerFor-bearing peer connection AFTER NAC_MASTER_START whose
#           CUMULATIVE ids= contains 405. n may be 17 (+ separate n=1 ids=668) or 18.
#   reject: post-start connections whose only peer call is getDrivingState
#           (SensorPrivate's handshake, not the registration).
#   PEER_LISTEN_FAIL / PEER_RELISTEN rc=0 names the R-b branch.

# ---- D. the R-a flap itself, with its ordering vs the master ---------------
grep -anE 'NAC_MOCK_VEHICLE_(MASTER_OWNER|RENAME_BEGIN|RENAME_RELEASE|RENAME_REQUEST|RENAME_SKIP|RENAME_FAIL|RENAME_DELAY)|NAC_MOCK_VEHICLE_RENAME rc=' "$L"
#   accept R-a fired: RENAME_BEGIN -> RENAME_RELEASE rc=1 -> RENAME_REQUEST rc=1 -> RENAME rc=1 once=1 after_master=1
#   RENAME_SKIP reason=owner_not_mock  => the mock did not hold the sensor name
#   RENAME_SKIP reason=no_owner        => the name was free at flap time
#   RENAME_FAIL reason=request_rc rc=4 => ReleaseName did not take (flap not observable)
#   RENAME_FAIL reason=attempts_exhausted => a FOREIGN owner held the name at 3 tries
#   ORDERING ACCEPT for "knob cannot cause the stall": every RENAME_* line's line
#   number is GREATER than the NAC_MASTER_WAIT owned=1 line's line number.
#   variant A: all of the above absent (expected).

# ---- E. mock value actually published --------------------------------------
grep -anE 'NAC_MOCK_VEHICLE_VALUES|NAC_MOCK_VEHICLE_EXT_TEMP|NAC_MOCK_VEHICLE_EXTRA id=405|NAC_MOCK_VEHICLE_SET' "$L"

# ---- F. master-side chain, from the master's own stderr --------------------
grep -anE '\[CExtTemperature|CExtTemperature::SM|HMIMaster::sltExtTemperature|SettingsImpl::updateExtTemp|register signal list (ok|error)|CSensorFwkProxy|notifyHMIMasterInitialized' "$L" /tmp/nac-hmi-master.log
#   the shipped `notifyHMIMasterInitialized: hmiMasterInitialized=... userChangeDetected=... nsmSyncFinished=...`
#   line is the direct [0xf5]/[0xf6] readout the B8 pin asks for (b8-master-startup-pin §9).

# ---- G. the B8 cut, from the interposer trace (works even on a stall) ------
for p in 'method=confirm' 'onRequestApplicationDetails' 'method=RequestName' 'method=registerMe' 'method=GetSessionState'; do
  printf '%-34s %s\n' "$p" "$(sed -n '/SIX_MASTER_TAIL/,/SIX_MASTER_TAIL_END/p' "$L" | tr -d '\000' | grep -c "$p")"
done
#   owned=1 expectation: confirm>=1, onRequestApplicationDetails>=1, RequestName>=2
#   stall  expectation: confirm=0, onRequestApplicationDetails=0, RequestName=1  (run8's shape)

# ---- H. HMI-side group ----------------------------------------------------
grep -anE 'Temperature (recieved|formated) was|Temperature availability is|TemperatureGroup' "$L"
```

**Accept rule (unchanged, restated verbatim from run7):**

> A **`registerFor`-bearing peer connection AFTER `NAC_MASTER_START`** whose
> **cumulative `ids=` contains `405`** ⇒ the master registered for ext-temp.
> A post-start connection whose **only** peer call is `getDrivingState` is the
> `SensorPrivate` handshake and is **rejected**.
> And for a T-variant to mean anything at all: **`NAC_MOCK_VEHICLE_SENSOR_RENAME_ARMED`
> must be present** (block 0). Absent ⇒ **inert**, no verdict.

---

## 7. Verdict table — fill in, do not pre-claim

Cells are keyed on the **helped** facts: block 0 (armed?), block A (`owned=1`?),
block D (flap fired, and after the master?).

| armed? | `owned=1`? | flap fired after master? | registered (405)? | reading | next action |
|---|---|---|---|---|---|
| **no** | any | — | — | **INERT** — plumbing did not reach the helper (this is run7/8's state) | apply §1.2 patch in **both** scripts, rebuild, re-run the same variant |
| no (variant A) | **yes** | — (no knob by design) | yes | control green: run7/8's stall was the **missing fixture** (U1), not the knobs | re-run D now that the control is clean |
| no (variant A) | **no** | — | no | control **stalls too** ⇒ the stall is this lane's base-rate B8 flake; run7/8 say nothing about the knobs | do **not** blame the knobs; run D + C to keep isolating, and treat startup reliability as the blocker |
| yes | **yes** | **yes** | **yes** | **R-a confirmed** for the lane | keep both knobs **off** by default; ext-temp gate moves to the `CExtTemperature` state machine (block F) |
| yes | **yes** | **yes** | **no** | slot got a second delivery and still did not register ⇒ **R-b** live | run C (`PEER_RELISTEN=1`) + `NAC_MASTER_PRELOAD` for `register signal list …` |
| yes | **yes** | **no** (`RENAME_SKIP`/`RENAME_FAIL`, see block D) | no | R-a **not tested** (the flap could not happen) | fix the flap precondition named by the skip reason, re-run D |
| yes | **no** | no (cannot fire) | no | lane no-claim (B8) — **and** the knob provably did not run (block D empty) | next slot; this is **not** a knob verdict |

**Do not** claim the ext-temperature value path (block H `Temperature recieved
was …`) from a registration: a registration is a **data-path** fact, not a pixel
or a `TemperatureGroup` fact. `vehicle_tested=false`, `installable=false`,
`installability_verified=false`.

---

## 8. What this package did vs did not do

**Done (offline):**
* read all four run7/8 consoles and run6; extracted the exact env delta (§1);
* **found a live `main` regression:** merge `485db123` dropped the
  `EXT_TEMP_AVAIL` / `EXT_TEMP_WAIT` / `NAC_MOCK_EXT_TEMP_RAW` forwards that
  `62da13ce` added, so the ext-temp fixture cannot reach the guest on current
  `main` (§3, git-verifiable);
* proved from the **source** that `ARMED` is printed in the ctor before every
  guard, so its absence means "never reached the helper" (§1.1);
* proved the helper-forwarding gap in **both** `20-vehicle-status.sh` copies
  (§1.2) — the reason run7/8 were inert;
* traced `master_owner_tick` → `sensor_rename_tick` ordering and showed the flap
  is **downstream** of ownership by construction (§2.2), and that
  `peer_relisten` is unreachable when the first listen succeeds (§2.2);
* pinned the actual failure to the B8 `[0xf5]`/`[0xf6]` cut using the
  interposer trace, with the same instrumentation in run6 (§2.3);
* surfaced the **dropped pre-master PCL fixture** as the only real confounder
  and made it variant A (§3);
* specified variants A–E, the delay-knob spec (§5), and the exact grep list with
  an explicit **inert** outcome (§6).

**Not done / no-claim:**
* **No QEMU, no run, no frame, no D-Bus reply.** Nothing here is a runtime
  result.
* **R-a vs R-b remains undecided.** run7/8 are **inconclusive**, not negative —
  the experiment never ran. The RE note's §U1/§U3 stand.
* **U1 (open):** whether the missing `NAC_RT_EXT_TEMP_AVAIL` fixture can stall
  master startup. **Updated:** the fixture's absence is now *explained* (the
  `485db123` merge regression, §3) but whether a seeded-vs-unseeded persistence
  store can stall the master is still **not proven**; variant A decides it. Plausible route (`CPersistence` store populated vs not, read by
  `CSensorFwkProxy`'s ctor), **not proven** — variant A decides it.
* **U2 (open):** the five pre-master `setSignals` in run7/8 are unattributed
  because `NAC_MOCK_VEHICLE_VERBOSE`/`_LOG_SENDS` were off; labelled hypothesis
  only (§2.4).
* **U3 (open):** the ~50 % B8 base rate is the board's figure; this package adds
  no measurement of it (four stalls is *consistent with* it).
* **Not implemented:** the delay knob (§5) and the `20-vehicle-status.sh`
  forwarding patch (§1.2, lead files). No source file was changed by this
  package; no firmware/QML/binary byte was touched.

**Honesty restated:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`.
