# Ext-temp run7 — the R-a name-flap knob and a re-listenable peer server (gated run plan)

**Lane:** `zeron/fleet-exttemp-run7` (worktree
`/Users/marko/.local/share/opencode/worktree/b7cbce/fleet-exttemp-run7`).
**Mode:** OFFLINE BUILD ONLY — **no QEMU was started**, no gate lock, no
`prepare_rt` build, no firmware/QML/binary edit. The lead owns the slot, the
rebuild and the verdict.
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Everything below is an **implementation** or a
**decision rule**; nothing here is a runtime result. The shim is **UNVERIFIED**
until run7 produces the accept line.

**Base RE:** [`notes/re/exttemp-master-sensorplane-2026-12-07.md`](re/exttemp-master-sensorplane-2026-12-07.md)
§5 (the R-a vs R-b discriminator), §6 (the grep list), §7 (the two predicted
fixes). **Fixture background:** [`notes/ext-temperature-2026-12-06.md`](ext-temperature-2026-12-06.md).

**What run6 established (observed, committed):** the master connects to the
sensor plane (`getSockAddress` ×3, one post-start `PEER_CONNECT`) but its only
peer call is `getDrivingState`; there is **no `registerFor`** anywhere after the
master start. R-a (the `sgnInterfaceChanged` slot never fired) and R-b (the peer
client never reached the mock's `new_peer_connection`) were **both open**.

---

## 1. What was built offline (this branch)

| file | change |
|---|---|
| `emulator-rt/guest-src/nac_mock_vehicle.c` | **R-a:** `NAC_MOCK_VEHICLE_SENSOR_RENAME=1` (default 0) — once, **after** the master owns `org.ovip.uifwk`, `ReleaseName` + `RequestName("com.contiautomotive.sensor")` so the master's `ServiceWatcher` sees one real `serviceRemoved`+`serviceAdded` ⇒ `sgnInterfaceChanged` ⇒ `reconnectToService` ⇒ `registerFor(<ctor ids>)`. **R-b secondary:** `NAC_MOCK_VEHICLE_PEER_RELISTEN=1` (default 0) — a second helper unlinks the stale socket and re-listens once, and only when the previous helper's pid is dead. Ids, raw and PCL fixture are **unchanged**. |
| `tests/test_exttemp_run7.py` | **new**, offline tests: default path byte-identical, opt-in only on exactly `1`, once-only semantics, foreign owner never touched, marker grammar, the §6 accept rule on synthetic consoles, host syntax check. |
| `notes/exttemp-run7-2026-12-07.md` | this note. |

**Not touched (deliberate):** sensor id **405**, `NAC_MOCK_EXT_TEMP_RAW` (raw
**117** = 18.5 °C) and the pre-master PCL fixture (**`01`**). The RE note §7 says
not to change them and the tests pin that. The optional 405→17 plane-key
hypothesis is left alone: `NAC_MOCK_VEHICLE_SIGNALS=405=117` already exists and
the static pairing is unreferenced rodata (§2.2a there), so a 17 fix would be a
guess, not a lever.

### 1.1 Exactly what the knob does (C, `sensor_rename_tick`)

```
main loop → master_owner_tick()   (every 5 s, NameHasOwner org.ovip.uifwk)
          → sensor_rename_tick()
   guards, in this order, all before any D-Bus call on the sensor name:
     1. knob is exactly "1"                 else return        (default path)
     2. g_sensor_rename_state == 0 (armed)  else return        (fires once)
     3. org.ovip.uifwk currently owned      else return        (never early)
     4. < 3 attempts so far                 else RENAME_FAIL   (bounded)
     5. GetNameOwner(com.contiautomotive.sensor) == our unique name
                                            else RENAME_SKIP reason=owner_not_mock
                                                 / reason=no_owner
   flap:  ReleaseName  → 400 ms  → RequestName (flags 0, the ctor's own flags)
   accept only on rc=1  (ALREADY_OWNER rc=4 is retried, then bounded out)
```

The name is **never** taken from a foreign owner: `RequestName` is called only
when `GetNameOwner` returned the mock's own unique bus name, so a shipped
adaptor that legitimately owns `com.contiautomotive.sensor` cannot be displaced.

### 1.2 Exactly what the peer-relisten knob does

The **first** `dbus_server_listen(unix:path=/tmp/nac-sensor-bus)` is the same
call, in the same order, with the same `PEER_READY` / `PEER_LISTEN_FAIL`
markers as before — 20-vehicle-status.sh still does the `rm -f` for the first
helper. The knob only adds the **second-helper** behaviour: if this helper's own
listen fails and the pid file names a **dead** previous helper, it unlinks the
stale socket and retries once. A **live** previous helper is left alone
(`PEER_RELISTEN_SKIP reason=previous_helper_alive`). This is the run6
`NAC_MASTER_MOCK_DEAD … lived=0` path: `lived=0` was a pid-liveness false
negative, the hook returned `ALREADY_RUNNING`, and nothing ever re-listened.

---

## 2. THE gated run7 command (one line)

Slot placeholder `NAC_QEMU_SLOT_PREF=<slot>`; same witness lane and ext-temp
fixture as run6, plus the R-a knob. QEMU is **not** run here.

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_SEED_RCT=1 NAC_RT_APP_SERVICES=1 NAC_RT_EXT_TEMP_AVAIL=1 \
NAC_MOCK_EXT_TEMP_RAW=117 NAC_MOCK_VEHICLE_SENSOR_RENAME=1 \
NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_VERBOSE=1 \
SIX_TILES=media SIX_EVIDENCE=/tmp/exttemp-run7 SIX_BOOT_RETRIES=3 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

Notes for the lead:

* `SIX_BOOT_RETRIES` labels any retry as `…-attempt2` and keeps each attempt's
  own no-claim; the note reads the **last** attempt that owned the master.
* `NAC_MOCK_VEHICLE_SENSOR_RENAME=1` and `NAC_MOCK_VEHICLE_PEER_RELISTEN=1`
  must reach the helper via its own hook. **See §3 — forwarding is not in this
  package's file scope.**
* `NAC_MOCK_VEHICLE_VERBOSE=1` is the small switch that puts every handled call
  (`NAC_MOCK_VEHICLE_CALL conn=peer … member=…`) on the console; without it a
  `registerFor` is still logged, but a `getDrivingState` that shares a
  connection with it cannot be told apart.
* Rebuild required only if the mock shim is part of the payload the lane builds;
  the mock source is `emulator-rt/guest-src/nac_mock_vehicle.c`.

---

## 3. Forwarding: the knob has to reach the helper (LEAD ACTION)

The helper is a `sleep` with `LD_PRELOAD=…libNacMockVehicle.so`. Its
`Environment=` list is fixed, so a host key that nobody forwards is invisible in
the guest — the media CAS lane lost a run to exactly this. The forwarding
changes live in the lead's files, **not opened here**:

| host → guest | where |
|---|---|
| `NAC_MOCK_VEHICLE_SENSOR_RENAME` / `NAC_MOCK_VEHICLE_PEER_RELISTEN` in the verbatim list | `tools/qemu_rt3.py` (the `NAC_MOCK_VEHICLE_*` verbatim block next to `NAC_MOCK_VEHICLE_LOG_SENDS`) |
| `export NAC_MOCK_VEHICLE_SENSOR_RENAME=…` on the helper launch | `emulator-rt/guest/services.d/20-vehicle-status.sh` and `emulator-rt/guest/stock-overlay/scripts/mocks/20-vehicle-status.sh` |
| `Environment=NAC_MOCK_VEHICLE_SENSOR_RENAME=…` for the stock lane | `tools/stock_full_boot.py` `mock_env_lines()` |

`tests/test_exttemp_run7.py` (`EnvForwarding`) asserts all three and **fails on
this branch** until they exist; that is intended: a green test would be a lie
(it is marked `expectedFailure` so the suite stays green and still names the
work). The guest-side check is `NAC_MOCK_VEHICLE_SENSOR_RENAME_ARMED` — if that
line is absent, the knob never reached the helper and run7 measured **nothing**.

**Entry-line budget (measured, offline):** with this run's `NAC_RT_*` set,
`qemu_rt3.guest_entry_command()` produces **432 / 1015 bytes** and
`NAC_MOCK_VEHICLE_SENSOR_RENAME` is **not** in it (the verbatim list in
`tools/qemu_rt3.py` does not forward it). Adding both keys to that list costs
`NAC_MOCK_VEHICLE_SENSOR_RENAME=1 ` + `NAC_MOCK_VEHICLE_PEER_RELISTEN=1 ` =
**78 B**, i.e. about **510 / 1015**. They start with `NAC_MOCK_`, which is not
in `DIAG_ENV_PREFIXES`, so they ride the entry line, not the export preamble —
no change to the ≤1015 B rule.

---

## 4. The grep list, in the RE note's order

```sh
L=$SIX_EVIDENCE/console-final-end.log   # or console.log; the harness writes both

# ---- A. master liveness and ownership -------------------------------------
grep -anE 'NAC_MASTER_(PROBE|BUS_WAIT|MOCK_DEAD|MOCK_RESTART|MOCK_RESTART_FAILED|START|CENSUS|PID|WAIT|START_FAILED|WATCH_BEGIN)' "$L"
#   accept: exactly one NAC_MASTER_START attempt=1 … NAC_MASTER_WAIT owned=1
#   reject: NAC_MASTER_START_FAILED, or owned=0

# ---- B. pre-master fixture (must be BEFORE the master start) ---------------
grep -anE 'NAC_PCL_SEED_(INIT|WRITE|READ|DONE)|NAC_EXT_TEMP_AVAIL_SEED(_SKIP)?' "$L"
#   accept: NAC_PCL_SEED_READ … hex=01 AND NAC_EXT_TEMP_AVAIL_SEED … value=01

# ---- C. THE sensor-plane client (the discriminator) ------------------------
grep -anE 'NAC_MOCK_VEHICLE_(SOCKADDR|PEER_CONNECT|PEER_READY|PEER_LISTEN_FAIL|PEER_RELISTEN|REGISTER|CALL conn=peer)|NAC_MOCK_VEHICLE_RENAME' "$L"

# ---- D. mock value actually published -------------------------------------
grep -anE 'NAC_MOCK_VEHICLE_VALUES|NAC_MOCK_VEHICLE_EXT_TEMP|NAC_MOCK_VEHICLE_EXTRA id=405' "$L"

# ---- E. master-side state machine / signals (post-registration) ------------
grep -anE '\[CExtTemperature|CExtTemperature::SM|HMIMaster::sltExtTemperature|SettingsImpl::updateExtTemp|register signal list (ok|error)|CSensorFwkProxy' "$L" /tmp/nac-hmi-master.log

# ---- F. HMI-side group ----------------------------------------------------
grep -anE 'Temperature (recieved|formated) was|Temperature availability is|TemperatureGroup' "$L"
```

Block **C** also greps `NAC_MOCK_VEHICLE_RENAME*` and
`NAC_MOCK_VEHICLE_PEER_RELISTEN*` (run7's new markers) so the R-a fired/not-fired
cell comes from the same block as registration.

---

## 5. The accept rule (one sentence)

> A **`registerFor`-bearing peer connection AFTER `NAC_MASTER_START`** whose
> **cumulative `ids=` contains `405`** ≥ registered. A post-start connection
> whose **only** peer call is `getDrivingState` is the `SensorPrivate` handshake
> and is **rejected** — it proves the master connected, not that it registered.

`n` may be **17** (plus a separate `n=1 ids=668`) or **18**; the mock unions the
ids per connection, so "not exactly 18" is not a failure. Absence of `405` in
*any* post-start `REGISTER line` means the registration never happened.

---

## 6. Verdict table for run7 (fill in, do not pre-claim)

| R-a fired? (the mock's own markers) | registered? (block C testify) | reading | next action |
|---|---|---|---|
| **fired** (`NAC_MOCK_VEHICLE_RENAME rc=1 … once=1 after_master=1`) | **yes** (registerFor + 405 after master) | **R-a confirmed** for the lane: the master **can** run `reconnectToService`; the ext-temp gate moves to the `CExtTemperature` state machine (presence in block E) | keep the knob **off** as default; file a follow-up for the shipped-behaviour question (was the slot missed before the sensor name even existed?) |
| **fired** | **no** (only `getDrivingState`, or `registerFor` without 405) | the slot was given a second delivery and **still** did not register: **R-b** is now the live branch (peer client failed) | run9 with `NAC_MOCK_VEHICLE_PEER_RELISTEN=1` + `NAC_MASTER_PRELOAD` to capture the master's own `register signal list …` line |
| **not fired** (`RENAME_SKIP reason=owner_not_mock`, `RENAME_FAIL`, or absent because the knob never reached the helper) | any | **inconclusive** — R-a was not tested. Do not read "not registered" as "R-a excluded". Fix §3 forwarding before re-running | fix the knob plumbing, re-run |
| not fired (master `owned=0` / `START_FAILED`) | any | lane no-claim (B8 master stall), as run6 | next slot |

**Do not** claim the ext-temperature value path (block F `Temperature recieved
was …`) from a registration: a registration is a data-path fact, not a pixel or
a `TemperatureGroup` fact. `vehicle_tested=false`, `installable=false`,
`installability_verified=false`.

---

## 7. Open / UNVERIFIED in this package

* **UNVERIFIED (runtime):** does one `ReleaseName`+`RequestName` flap actually
  re-emit `sgnInterfaceChanged` in this master? That is exactly what run7 is
  for. The RE note §U3 leaves the emission timing unresolved.
* **UNVERIFIED (build):** no ARM cross toolchain in this worktree
  (`tools/zig/zig` absent), so `libNacMockVehicle.so` was **not** rebuilt here.
  Only a host `clang -fsyntax-only` check passed (also asserted in the tests).
  The lead's `prepare_rt` build is the first real compile.
* **UNVERIFIED (forwarding):** §3 is another lane's files; until it lands the
  knob is inert in the guest and `…_ARMED` will be absent.
* **Not done on purpose:** ids/raw/PCL unchanged (RE §7); no plane key 17.
* **No side effect claimed** on `NAC_MOCK_VEHICLE_READY`, `VALUE S`, or the
  status line: both knobs are off by default and neither touches the signal
  table.

**Honesty restated:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. This note implements a shim and a decision
rule; it proves nothing about the car, and it does not produce a frame.
