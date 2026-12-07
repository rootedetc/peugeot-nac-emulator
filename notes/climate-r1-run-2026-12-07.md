# Climate (G4) R1/R2/R3 — gated run plan, 2026-12-07

**Lane:** `zeron/fleet-climate-run` (worktree
`.../worktree/b7cbce/fleet-climate-run`). **Status: OFFLINE PREP ONLY** — no
QEMU was started, no gate lock was taken, no `prepare_rt` build was run. The
lead owns the QEMU GO and the board.
**§8 (the b4-run3/B8 prep) lives on `zeron/fleet-climate-b8`** (worktree
`.../worktree/b7cbce/fleet-climate-b8`), same offline-only status.
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Nothing in this note is a runtime result; every
runtime statement is a **plan** or a **decision rule**.

**What this package closes, if the run lands the expected lines:**

| item | question | decided by |
|---|---|---|
| **B4** | was "the app never owns the climate service" a *measurement* bug? | `NAC_TILE_CLIMATE_OWNER name=com.ovip.hmi.ClimateService owned=1` + the app's own `DBus service config OK` |
| **G3 vs G6** | if ownership is missing, which gate fires? | one line: `m_pClimateAdaptorPlugin is NULL` (G3, QSF loadInterface/dlopen) vs `invoking method createAdaptor` present and `DBus service config OK` absent (G6, `registerService` at `0x6d74`) |
| **R2** | the real `frontLeftTemperature.{min,max,step,temperatureType}` | the values in the app's own QML-tree dump (`OVIP_UIFWK_DUMP_QML_TREE=1`) |
| **R3** | the sensor id → signal map | `Received signal SIG_ID_X with value: N` with `NAC_MOCK_VEHICLE_TAGIDS=1`; value `k` is the `k`-th id of the registration call |

Static contract, addresses and the guard table:
[`notes/re/climate-ownership-2026-12-07.md`](re/climate-ownership-2026-12-07.md)
§1.3 (`createAdaptor 0x6b5c`, `registerObject /OClimateHMIService 0x6bdc`,
`registerService 0x6d74`), §1.5 (guards G2/G3/G6), §5 (R1–R3).

---

## 1. What was built offline (this branch)

| file | change |
|---|---|
| `tools/climate_g4_readout.py` | **new.** Offline readout: `ownership()` decides the B4/G3/G6 split from console text, `temperature_surface()` reads R2, `id_map()` inverts the R3 registration, `frame_rule()` is the accept rule for a real climate frame. Never starts QEMU; import surface has no runner. |
| `tools/climate_witness.py` | imports the readout, prints `CLIMATE R1/R2/R3` lines live and saves them as `climate-readout-<tag>.txt`; saves `climate-clhm-<tag>.txt` (the app's own ownership-step lines, alone); `received-signal-<tag>.txt` now also matches the app's second spelling `Received SIG_ID_…`; prints `CLIMATE FRAME_RULE tag=… accepted=0|1 reason=…` computed from the two frames this run actually captured. |
| `emulator-rt/guest/nac-tile-apps.sh` (`climate_report`) | `--- clhm` tail 20 → **60** lines (the ownership steps print before the `Received signal` flood, so too small a tail could hide `Interface found` and blur the G3/G6 split); `--- dlt` matches both `Received signal` and `Received SIG_ID_`; new bounded `--- applogrcv` section reads the same lines from the app's own log, because the DLT capture is best-effort (`NAC_RT_DLT_OK` may fail). |
| `tests/test_climate_g4_readout.py` | **new**, 40 offline tests: the full decision table, the "absent ⇒ unmeasured, never False" rule, the truncated-registration and bare-`Received signal:` rules, the frame rule, and that each needle really exists in the shipped `.so` it is claimed from. |
| `tests/test_climate_entry_budget.py` | **new**, 5 offline tests: the witness's own env must fit `qemu_rt3.ENTRY_LINE_LIMIT` (1015 B) including the slot-10 port window. |

`NAC_MOCK_VEHICLE_TAGIDS=1` is already set by the witness and is an **inline**
entry-line key (863 B of 1015 B used; `NAC_TILE_*` ride the export preamble),
so R3 costs no boot budget.

**No mock owns `com.ovip.hmi.ClimateService`.** Nothing in this package adds a
provider for that name: it must stay owned by the shipped
`ClimateApplication` through `ClimateHMIServiceStub::createAdaptor`. Climate
values continue to arrive on the id-indexed sensor plane served by
`emulator-rt/guest-src/nac_mock_vehicle.c`. If a run ever shows
`owned=1` while the app never logged `DBus service config OK`, the readout
reports `split=contradiction` and tells you to read
`NAC_TILE_CLIMATE_OWNER_PID` — that is the signature of a stolen name, which
would destroy G4 rather than advance it.

---

## 2. Pre-flight (offline, no slot)

```sh
cd <worktree>                              # zeron/fleet-climate-run
python3 -m unittest tests.test_climate_g4_readout tests.test_climate_entry_budget \
                      tests.test_climate_run7 tests.test_climate_contract \
                      tests.test_climate_service_contract \
                      tests.test_climate_feature_presence
python3 tools/climate_g4_readout.py --selftest
```

**b4-run3 additions** (`zeron/fleet-climate-b8`):

```sh
python3 -m unittest tests.test_climate_b8        # 31 offline tests
python3 tools/climate_b8.py --selftest           # same, runnable from any cwd
python3 tools/climate_b8.py --variants           # the three one-line commands
```

## 3. The gated run (one boot; lead's slot)

`<slot>` is the slot the lead grants. Ports shift by `100*(slot-1)` automatically
(`tools/qemu_slots.py`); the `--run-dir` must be **absolute and short** because
QEMU binds its QMP socket relative to its own cwd and the path has a <104-byte
limit (2026-12-07: two ext-temp runs died at guest entry on a relative
`--run-dir`).

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_MEM=512M sh tools/qemu_gate.sh python3 -u tools/climate_witness.py \
  --out evidence/climate-2026-12-07/b4-run1 --secs 900 \
  --run-dir /tmp/nac-clim-<slot> --luc-unit ovip-sys-veh-climate --probe-mode none
```

* `NAC_RT_STREAM_PARK=0` — this is not an instant-boot lane (its hostfwd
  collided; run7 was killed in a 3-guest window).
* `NAC_RT_SMP=1`, `NAC_RT_MEM=512M` — light guest for a multi-run window.
* `--secs 900` — the trap and the LUC re-arm path need the budget; the witness
  aborts early on `NAC_MASTER_START_FAILED` and labels the boot
  `CLIMATE MASTER_STALL`.
* The witness sets the rest itself (LUC unit seed, RCT/PCL fixtures, DLT,
  `NAC_MOCK_VEHICLE_TAGIDS=1`, slot ports).

**Revision caveat:** only boot when the payload was built from this branch
(`python3 tools/prepare_rt.py`, 2 slots during the build). The witness's
Python half is read from the worktree at run time, but `climate_report` lives
in the guest payload — a stale payload gives the old 20-line `--- clhm` tail
and no `--- applogrcv` section.

---

## 4. Read-outs, in order

1. **B8 gate.** `NAC_MASTER_START_FAILED` / `CLIMATE MASTER_STALL` ⇒
   **labelled no-claim**, not a B4 answer; re-run, never count it.
2. **Launcher reached the app.** `NAC_TILE_START_BEGIN tile=climate`,
   `NAC_TILE_LUC_ARM … state=armed|unconfirmed`,
   `NAC_TILE_APP_LAUNCH tile=climate pid=…`. No `LAUNCH` line ⇒ the app never
   started; nothing below is an app statement.
3. **The app's own sensor registration.** `NAC_MOCK_VEHICLE_REGISTER peer=1
   on=1 n=24 ids=407,482,634,641,…,720,741` — the app is alive and sampling.
4. **R1 / the split** (from `climate-readout-*.txt` or
   `python3 tools/climate_g4_readout.py --evidence <dir>`):

   | read-out | verdict |
   |---|---|
   | `owned=1`, `DBus service config OK` seen, `NAC_TILE_CLIMATE_OWNER_PID` names the ClimateApplication pid | **B4 closed** as a name-contract error; ownership is not the gate. G4 still needs a frame (§6) |
   | `split=G3`: `m_pClimateAdaptorPlugin is NULL, AdaptorPlugin not initialized` | **G3** — the QSF `loadInterface`/dlopen of `libClimateHMIServiceAdaptor.so` failed *inside the app*. Next: `QT_PLUGIN_PATH`/QSF DB readability in the app's env, and the dlopen error |
   | `split=G6`: `invoking method createAdaptor` present, `DBus service config OK` absent | **G6** — `QDBusConnection::registerService("com.ovip.hmi.ClimateService")` at `0x6d74` returned false. Next: capture the `QDBusConnection` warning and `NameHasOwner` for the name from a second connection |
   | `split=G2`: `m_pServiceImpl is NULL` | **G2** — no in-process DBus server; `ClimateDataServiceDBusServer` cast failed earlier (`m_ServiceDbusServer is null`) |
   | `split=no_app_trace` with `n=24` registration present | the app ran but never built `CClimateHMIMain` (G0 class) — read the app-log head, not the service name |
   | `split=contradiction` | record both sides (`NAC_TILE_CLIMATE_OWNER_PID`!), do not pick one |
   | `split=unknown` / missing report | **no-claim**: the measurement did not reach the host |

   The alias `com.ovip.hmi.ClimateHMIService` can never be owned — a line
   `NAC_TILE_CLIMATE_OWNER name=com.ovip.hmi.ClimateHMIService owned=0` is
   **expected** and is not a failure.
5. **R2.** `CLIMATE R2 … frontLeftTemperature min=… max=… step=…
   temperatureType=…` (plus `temperatureInteger/temperatureDecimal` and the
   `temperatureLevel` block). If the section says `unread`, the dump did not
   reach the console: the numbers stay **unmeasured** — do not substitute the
   15.0–30.0 °C / 0.5 guess.
6. **R3.** `CLIMATE R3 … registration_n=24 bound=SIG_ID_X=<id> …`. The
   binding is arithmetic on the mock's own tag values; the readout never says
   which id *means* temperature. `R3_NOTE` explains an empty map (no DLT, no
   `Received signal` lines) as **unmeasured**, not as absence.

## 5. Marker lines to grep

```sh
grep -aE 'NAC_MASTER_START_FAILED|NAC_TILE_START_BEGIN tile=climate|NAC_TILE_LUC_ARM|NAC_TILE_APP_LAUNCH tile=climate|NAC_TILE_APP_SHOW tile=climate|NAC_TILE_CLIMATE_BUS|NAC_TILE_CLIMATE_OWNER|NAC_TILE_CLIMATE_OWNER_PID|NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=24' \
  evidence/climate-2026-12-07/b4-run1/console-exit.log
grep -aE 'Interface found|accessGranted|invoking method createAdaptor|m_pClimateAdaptorPlugin is NULL|m_ServiceDbusServer is null|m_pServiceImpl is NULL|Service was registered over systemBus|DBus service config OK' \
  evidence/climate-2026-12-07/b4-run1/climate-clhm-*.txt
grep -aE '^CLIMATE (R1|R2|R3|FRAME_RULE)' \
  evidence/climate-2026-12-07/b4-run1/climate-readout-*.txt
python3 tools/climate_g4_readout.py --evidence evidence/climate-2026-12-07/b4-run1
```

## 6. Accept rule for a REAL climate frame (G4)

A frame is the AC screen only when **all** of these hold:

1. `NAC_TILE_APP_SHOW tile=climate` in the console (the stock
   `sltShowClimateScreen(0)` call landed on the owned name, `/OClimateHMIService`).
2. The captured `climate` stream frame is **not byte-identical** to the `hmi`
   frame of the same run — identical bytes are the app bridge mirroring the
   carousel (the 2026-11-28 run1/run2 "6181-px" captures and run5's "15737-px"
   capture are exactly that, per `notes/climate-handover-2026-11-29.md`).
3. Same frame dimensions, and > 4000 non-black pixels (`climate_witness.py`'s
   own floor; `frame_rule()` uses the same number).
4. The frame's printed `left/centre/right/bottom/top` band counts read as a
   different layout than the **carousel mirror** captured in the same run —
   `CLIMATE FRAME_RULE accepted=1` plus those bands are the evidence; the
   owner's real-unit photos `evidence/reference-real-ui-2026-11-28/04-climate.jpeg`
   / `05-climate2.jpeg` are the layout reference, not a pixel diff (no
   calibration exists for them).

`CLIMATE FRAME_RULE accepted=1` is a **pixel** statement only. Even then G4
stays **no-claim** unless R1 shows `owned=1` in the same run and the rendered
values can be traced to plane values (R3 map + a second run publishing those
ids). A green ownership line with a mirror frame is a **no-claim**; so is a
distinct frame with `owned=0`.

## 7. What this package does NOT claim

* No QEMU run, no frame, no D-Bus reply, no ownership observation.
  `grep -rah 'NAC_TILE_CLIMATE_OWNER' evidence/` still finds **zero real run
  lines** — after this branch it never will be zero *because of the harness*.
* R2's numbers are unmeasured until a run prints them; R3's map is unmeasured
  until a run carries `Received signal` lines.
* The `--- applogrcv` section assumes the app's own log carries the same
  `Received signal` lines as DLT; that is an assumption of the plan, checked by
  the run, not by this note.
* `NAC_MOCK_VEHICLE_TAGIDS=1` gives every registered id a **position** value;
  those values are nonsense as vehicle data (0x01…0x18). A run that publishes
  realistic values needs the R3 map from *this* run first.

---

## 8. b4-run2 → b4-run3: the B8 prep (offline, `zeron/fleet-climate-b8`)

**Status: OFFLINE ONLY.** No QEMU, no gate lock, no `prepare_rt` build. b4-run2
stalled on master ownership (`CLIMATE MASTER_STALL`, `NAC_MASTER_WAIT owned=0`
attempts 1–2). This section applies the ext-temp B8 diagnosis
([`exttemp-run9-2026-12-07.md`](exttemp-run9-2026-12-07.md)) to this lane instead
of guessing, and it turned up **two things that change the run plan**.

### 8.1 The measured env diff: b4-run1 vs b4-run2

Both runs' guest entry lines were read from the consoles
(`/tmp/nac-climate-b4-run{1,2}/console.log`) with the console's own 80-column
wrap undone (`tools/climate_b8.py --diff`). **39 keys each**, and the only
differences are:

| key | b4-run1 (`owned=1` in 15 s) | b4-run2 (stall) |
|---|---|---|
| `NAC_RT_SEED_HMI_LUC_UNIT` | `ovip-sys-veh-climate` | **`ovip-sys-veh-climate.service`** |
| `NAC_RT_EPOCH` | `1796668798` | `1796670429` |

Everything else — `NAC_RT_AFW_NATIVE=1`, `NAC_RT_SEED_RCT=1`,
`NAC_RT_SEED_RCT_FACTORY=1`, `NAC_RT_PCL_FIXTURE=1`, `NAC_RT_APP_SERVICES=1`,
`NAC_MOCK_VEHICLE_TAGIDS=1`, `NAC_RT_STREAM_PARK=0`, `NAC_RT_SMP=1` — is
**identical**. So `AFW_NATIVE` was **not** the missing knob in b4-run2: the
climate witness does *not* set it, yet run1 (same witness) owned the master, so
the guest default already owned in run1's boot.

**The one real delta is a `.service` suffix.** `hmi-start.sh:897` appends
`.service` unconditionally:

```sh
nac_hmi_luc_unit="luc@${NAC_RT_SEED_HMI_LUC_UNIT:-ovip-sys-conn-internet-app}.service"
```

b4-run2 was launched with `--luc-unit ovip-sys-veh-climate.service`, so the
guest wrote and logged
`NAC_HMI_LUC_SEED unit=luc@ovip-sys-veh-climate.service.service`; b4-run1 wrote
`luc@ovip-sys-veh-climate.service`. The documented command in §3 and
`tools/climate_witness.py`'s `--luc-unit` default both use the bare unit, so
b4-run2 deviated from the plan.

**What this does and does not mean.** The LUC file is read by the master's
`writeLastUserContext`/app-start path, i.e. **after** it owns `org.ovip.uifwk`;
with a double-suffixed unit the LUC app id matches nothing, so the climate app
would never be started as the LUC app even on an owning boot. It is **not**
proven to cause a master stall, and the ext-temp note's `[0xf5]`/`[0xf6]`
one-shot AND-gate remains the standing B8 model. Recorded as **U4** (§8.5).

**b4-run2 never reached the fixtures.** Its console has **zero**
`NAC_RT_SERVICE_HOOK*`, `NAC_PCL_*`, `NAC_TILE_*` and `NAC_RT_COMBINED_*` lines;
it ends `NAC_HMI_START_END` → `NAC_RT_NSM_DRIVE_SKIPPED` and stops. b4-run1
continues past that into the carousel. So b4-run2 is a stall certified at the
guard, with nothing downstream measured — a no-claim, as the board says.

### 8.2 Two structural facts the plan has to respect

**(i) The PCL fixture is always *post*-master in this lane.** `NAC_RT_PCL_FIXTURE`
is served by `emulator-rt/guest/services.d/17-pcl-fixture.sh`, a *service hook*.
`service-hooks.sh` is sourced only from `rt-start.sh`, in the on-demand-app
paths and AFTER `. /tmp/nac/hmi-start.sh` (which is what runs
`start_master_guarded`). The only *pre*-master fixture in the guest is the
`NAC_RT_EXT_TEMP_AVAIL` block at `hmi-start.sh:1027`, and the climate witness
does not set it. So the witness's `NAC_RT_PCL_FIXTURE=1` comment ("PCL factory
fixture through the real client") describes a hook that runs **after** the
master — it cannot be the pre-master seeding that ext-temp run6 had. Any
seeded-vs-unseeded reading of a climate run must therefore key on
`NAC_RCT_SEED` (pre-master, `hmi-start.sh:1003`) and not on `NAC_PCL_SEED_*`
(post-master). `tools/climate_b8.py` reports the ordering explicitly
(`before_master=0|1|-`) so a run cannot be misread.

**(ii) `NAC_MASTER_OWN_WAIT_SECS` cannot be set from the host — a live bug.**
`tools/qemu_rt3.py:1346` lists `'MASTER_OWN_WAIT_SECS'` **inside the `NAC_RT_`-
prefixed loop**, so the guest receives `NAC_RT_MASTER_OWN_WAIT_SECS`, while the
guard reads the bare name (`hmi-start.sh:487`,
`olimit=${NAC_MASTER_OWN_WAIT_SECS:-60}`). Nothing translates between them.
Consequence: the `NAC_MASTER_OWN_WAIT_SECS=180` in
`evidence/home-139-2026-12-06/run-home139.sh` and in the earlier plan was
**inert** — it never left the host process env (home-139's own console carries
no such line, and its master owned in 15 s, so it never noticed).
**A 180 s ownership window is not reachable in this lane today**; every run,
including b4-run3 variant (a), gets the guard's **60 s** default. Variant (a) is
therefore specified **without** the knob rather than with a lying one. Fixing
this is a one-line guest/host change and is **the lead's call**, not this
package's (see §8.6).

### 8.3 The b4-run3 variants (one line each)

All three are the **climate witness lane**, one boot at a time,
`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot>`, `NAC_RT_SMP=1`,
`NAC_RT_STREAM_PARK=0`. `<slot>` is the lead's to grant; ports shift by
`100*(slot-1)` (`tools/qemu_slots.py`). `--run-dir` is absolute and short
(QMP path limit; two ext-temp runs died on a relative path). Outputs go to
short `/tmp` dirs and can be moved into `evidence/` afterwards.

**Precondition:** the guest payload must be built **in this worktree** first
(`python3 tools/prepare_rt.py`, 2 slots during the build), because
`climate_report` and the `--- applogrcv` section live in the payload.

```sh
cd /Users/marko/.local/share/opencode/worktree/b7cbce/fleet-climate-b8
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
```

**(a) control — the owned-run shape that actually reaches the guest**

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 NAC_RT_AFW_NATIVE=1 NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_VERBOSE=1 sh tools/qemu_gate.sh python3 -u tools/climate_witness.py --out /tmp/clb3a --secs 900 --run-dir /tmp/nac-clb3-<slot> --luc-unit ovip-sys-veh-climate --probe-mode none
```

**(b) U1 — seeded vs unseeded persistence store (SEED_RCT off)**

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 NAC_RT_AFW_NATIVE=1 NAC_RT_SEED_RCT=0 NAC_RT_SEED_RCT_FACTORY=0 NAC_RT_PCL_FIXTURE=0 sh tools/qemu_gate.sh python3 -u tools/climate_witness.py --out /tmp/clb3b --secs 900 --run-dir /tmp/nac-clb3-<slot> --luc-unit ovip-sys-veh-climate --probe-mode none
```

**(c) sensor plane — SENSOR_RENAME armed**

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 NAC_RT_AFW_NATIVE=1 NAC_MOCK_VEHICLE_SENSOR_RENAME=1 NAC_MOCK_VEHICLE_VERBOSE=1 sh tools/qemu_gate.sh python3 -u tools/climate_witness.py --out /tmp/clb3c --secs 900 --run-dir /tmp/nac-clb3-<slot> --luc-unit ovip-sys-veh-climate --probe-mode none
```

**Order: a → b → c.** (a) first, because it is the cheapest falsification of
"this lane is just flaky at the board's B8 base rate". (b) second: it is the
U1 discriminator and its *expected* failure mode (the app's PCL init failing a
different way) is itself the measurement. (c) last: it is inert unless
`NAC_MOCK_VEHICLE_SENSOR_RENAME_ARMED` appears (block 0 of the grep list).

### 8.4 The B8 grep list (block A + the fixture ordering + the cut)

Add these to §5. `L` is the run's console (`console-exit.log` once moved into
`evidence/`, or `console.log` in the `/tmp` run dir).

```sh
L=/tmp/clb3<v>/console-exit.log

# ---- block 0: knob plumbing (go/no-go for variant c) ----------------------
grep -anE 'NAC_MOCK_VEHICLE_(SENSOR_RENAME_ARMED|SENSOR_RENAME_INVALID|PEER_RELISTEN_ARMED)' "$L"
#   variant c: SENSOR_RENAME_ARMED MUST be present, else the variant is INERT.
#   variant a/b: ARMED must be ABSENT (no knob passed).

# ---- block A: master liveness / ownership / guard path --------------------
grep -anE 'NAC_MASTER_(PROBE|BUS_WAIT|MOCK_WAIT|MOCK_OWNER|MOCK_DEAD|MOCK_RESTART|MOCK_RESTART_FAILED|SVC_WAIT|START|CENSUS|PID|WAIT|RETRY|START_FAILED|WATCH_BEGIN|WATCH alive|WATCH died|STALL_POINT|DUMP)' "$L"
#   accept: one NAC_MASTER_START attempt=1 ... NAC_MASTER_WAIT owned=1
#   reject: NAC_MASTER_START_FAILED / NAC_MASTER_WAIT owned=0  -> B8 no-claim

# ---- block B: pre-master fixture, and its ORDERING vs the master -----------
grep -anE 'NAC_RCT_SEED|NAC_EXT_TEMP_AVAIL_SEED|NAC_PCL_SEED_(INIT|WRITE|READ|DONE)|NAC_PCL_FIXTURE' "$L"
#   ACCEPT for "seeded before the master": the NAC_RCT_SEED line number is BELOW
#   the NAC_MASTER_START line number.
#   NAC_PCL_* lines are expected to be ABOVE (post-master service hook, §8.2i).
#   An absent NAC_RCT_SEED with SEED_RCT=1 is a no-claim about seeding.

# ---- b4-run2's delta: the LUC unit actually written ----------------------
grep -anE 'NAC_HMI_LUC_SEED unit=' "$L"
#   must read luc@ovip-sys-veh-climate.service -- a DOUBLED
#   ".service.service" means --luc-unit carried the suffix (b4-run2's shape).

# ---- block G: the B8 cut --------------------------------------------------
sed -n '/SIX_MASTER_TAIL/,/SIX_MASTER_TAIL_END/p' "$L" | tr -d '\000' | grep -cE 'method=confirm|onRequestApplicationDetails|method=RequestName'
#   The climate witness does NOT call nac-evidence.sh, so this block is EMPTY
#   in this lane -- the cut is UNMEASURED here, not "0". Only six_tile_witness
#   emits SIX_MASTER_TAIL. Say "unmeasured", never "the master sent no confirm".
```

The G3-vs-G6 split readout (§4 item 4) is unchanged and still comes from
`climate-clhm-*.txt` + `NAC_TILE_CLIMATE_OWNER … owned=0|1` — b4-run3 adds a
block, it does not replace one.

`python3 tools/climate_b8.py --evidence <dir>` prints all of the above as
`CLIMATE_B8*` lines, including `before_master=0|1|-`.

### 8.5 Open items (no-claim)

| id | item | status |
|---|---|---|
| **U4** | does the doubled `luc@….service.service` unit (b4-run2) affect master ownership, or only the post-ownership LUC app start? | **open** — it is a real run-line deviation, and the file is read after ownership, so the mechanism is *not* established either way |
| **U1** | seeded vs unseeded `CPersistence` as a stall cause | **open** — variant (b) is the discriminator; §8.2(i) shows the climate witness's `NAC_RT_PCL_FIXTURE` cannot serve as the "seeded" side |
| **U3** | the ~50 % B8 base rate in this lane | **open** — b4-run1 owned, b4-run2 stalled; n=2 says nothing |
| **U5** | can the cut be measured in the climate lane at all? | **open** — needs `nac-evidence.sh` (or an equivalent) called from the climate witness; not changed here |

### 8.6 Lead actions this package does not take

1. **`NAC_MASTER_OWN_WAIT_SECS` forwarding** (§8.2ii): either rename the
   `qemu_rt3.py` list entry into the verbatim loop, or make `hmi-start.sh` read
   `NAC_RT_MASTER_OWN_WAIT_SECS`. Until then no lane has a >60 s guard window
   and every "180 s" run line is inert.
2. **Climate-lane B8 trace** (§8.5 U5): have `climate_witness.py` issue
   `sh /tmp/nac/nac-evidence.sh finish climate` (or a bounded `SIX_MASTER_TAIL`
   equivalent) when the stall is detected, so block G stops being unmeasured.

Both are guest/host behaviour changes and are deliberately **not** made here.

---

## 9. Honesty (the whole note, §1–§8)

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
**No QEMU was started by this package**: no gate lock was taken, no guest was
contacted, no `prepare_rt` build was run, and no firmware, QML or binary byte was
modified. Every runtime statement in §8 is a **plan** or a **reading of an
existing console**, never a result of a run this branch started. The b4-run3
variants are commands for the lead to schedule on a slot it grants; none of them
has been executed here.

The two lead-visible findings in §8 — the inert `NAC_MASTER_OWN_WAIT_SECS`
forward (§8.2ii) and the always-post-master `NAC_RT_PCL_FIXTURE` hook (§8.2i) —
are **offline source facts**, reproducible with `grep`/`git show` on `main`
today, and are pinned by `tests/test_climate_b8.py` so they cannot silently
regress into "measured" claims.
