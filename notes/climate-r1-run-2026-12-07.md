# Climate (G4) R1/R2/R3 — gated run plan, 2026-12-07

**Lane:** `zeron/fleet-climate-run` (worktree
`.../worktree/b7cbce/fleet-climate-run`). **Status: OFFLINE PREP ONLY** — no
QEMU was started, no gate lock was taken, no `prepare_rt` build was run. The
lead owns the QEMU GO and the board.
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

*No runtime claim is made by this note. `vehicle_tested=false`,
`installable=false`, `installability_verified=false`. No QEMU was started; no
firmware, QML or binary byte was modified.*
