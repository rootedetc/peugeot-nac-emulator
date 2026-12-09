# B17 — fake-unit wrapper inherited the bridge preload (rc=127)

**Date:** 2026-12-09 · **Lane:** `zeron/w5-b17-fix` · **Worktree:**
`/private/tmp/nac-w5/b17-fix` · **Base:** `origin/main` `99f013b0`
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Offline fix: no QEMU was started, no gate slot
was taken. The pre-fix failure is the recorded boot
`evidence/wave5-climate-b4-a-2026-12-09/` (`zeron/w5-climate-a` @ `7ba7ca2c`).

## Symptom (recorded evidence)

Climate variant (a), `NAC_RT_FAKE_UNITS=1`:

```
NAC_TILE_APP_LAUNCH tile=climate pid=3110 port=5562 bin=.../ClimateApplication
NAC_TILE_APP_EXIT tile=climate rc=127 secs=0
/bin/sh: symbol lookup error: /tmp/nac/libNacStreamBridge.so: undefined symbol: pthread_create
```

The master was owned and the det stub live, so this is a launch-path blocker,
not a B8/climate-app result (`notes/w5-climate-a-2026-12-09.md`).

## Root cause (pinned in the tree, not inferred)

The inheritance point is the climate launch in
`emulator-rt/guest/nac-tile-apps.sh` (pre-fix line numbers on `origin/main`):

1. `:1660` `preload=$NAC_DIR/libNacStreamBridge.so` (plus optional guard/spy
   entries) is the app's preload chain.
2. `:1754`
   `cli="/tmp/nac/nac-fake-unit.sh ovip-sys-veh-climate.service"` makes the
   wrapper the command word of the launch.
3. `:1782-1783` the same `env -i` word list carries
   `LD_PRELOAD="$preload"` immediately before `$cli "$bin"`.

So the wrapper's `/bin/sh` process starts with `LD_PRELOAD=…libNacStreamBridge.so`.
`libNacStreamBridge.so` calls `pthread_create` from its **constructor**
(`emulator-rt/guest-src/nac_stream_bridge.c:2421` `init_stream_thread`,
`:2432` the call, guarded by `NAC_RT_STREAM` which the launch always sets;
declared at `:44`). Busybox sh does not link libpthread, so ld.so cannot
resolve the symbol and kills the shell before the first line of
`nac-fake-unit.sh` executes. The bridge's own constructor had already run
(`NAC_RT_BRIDGE_LOADED` in the app log), which is why the failure names the
bridge and not the shell.

**Consequence for the fix:** an `unset LD_PRELOAD` at the top of the wrapper
cannot work — the loader has already killed the shell. The hand-off must be
caller-side, and the wrapper only re-exports the preload on the final `exec`.

## Fix

Two guest-script changes (emulator-side, opt-in path; no shipped bytes):

1. `emulator-rt/guest/nac-fake-unit.sh`:
   - a `nac_exec()` helper builds the final chain as
     `NAC_MASTER_PRELOAD : NAC_FAKE_UNIT_PRELOAD : inherited LD_PRELOAD`,
     removes the internal hand-off variable, and `exec`s with
     `LD_PRELOAD=$pre` only when the chain is non-empty (otherwise the exact
     old bare `exec "$@"`).
   - every exec path uses it (the `fail_no_unit` early path and the final
     exec), so the default and the historic `NAC_MASTER_PRELOAD` observer
     paths keep their old semantics and ordering.
   - one marker when the hand-off is used:
     `NAC_FAKE_UNIT_PRELOAD handoff=1 exec_only=1 path=…`.
2. `emulator-rt/guest/nac-tile-apps.sh` climate fake-unit branch:
   - keeps the wrapper shell clean (`preload=` after saving it) and hands the
     same chain over as `NAC_FAKE_UNIT_PRELOAD=$cli_preload`;
   - marker `NAC_TILE_FAKE_UNIT … preload_handoff=1`;
   - the app word list is otherwise byte-identical.

**Why the app still gets the bridge:** the wrapper's final `exec` sets
`LD_PRELOAD` to the saved chain for the exec'd process only. The app process
therefore receives exactly the preload string it received before the fix
(`libNacStrlenGuard.so:…:libNacStreamBridge.so` when armed), in the same order;
the only process that no longer sees it is the busybox-sh wrapper (and its
`mkdir`/`mount`/`grep`/`date` helpers), which never needed it.

**Rejected alternative (documented):** making the bridge resolve
`pthread_create` lazily via `dlsym`. It would also need a rebuild of the
default preload and re-validation of every lane that loads the bridge; the
wrapper path is opt-in and the defect is a launch-contract error, so the
local fix was preferred.

## Offline reproduction

`tests/test_b17_preload_wrapper.py`:

- `MechanismPinTest` pins the three facts above (wrapper is `#!/bin/sh`, the
  bridge ctor calls `pthread_create` under `NAC_RT_STREAM`, the launcher put
  `LD_PRELOAD` before the wrapper and now hands it over).
- `ModelReproTest` models ld.so's eager preload load with a model shell that
  refuses `LD_PRELOAD` at startup and otherwise runs the **real** wrapper text:
  - pre-fix shape (`LD_PRELOAD=bridge wrapper …`) → rc=127,
    `symbol lookup error … undefined symbol: pthread_create`, app never ran;
  - fixed shape (`NAC_FAKE_UNIT_PRELOAD=bridge wrapper …`) → rc=0, app sees
    `LD_PRELOAD=bridge`;
  - the fixed wrapper still dies in the pre-fix shape (proof the fix cannot
    live inside the script);
  - direct launch (no wrapper) unchanged.
- `WrapperExecTest` runs the real wrapper under the host sh: hand-off reaches
  the app and is not leaked; `NAC_MASTER_PRELOAD:handoff:inherited` order;
  default path unchanged; `fail_no_unit` path still hands off.

The host has no ELF loader/busybox sh, so the loader death itself is modelled
(explicitly labelled), never claimed as executed.

## Tests

- `python3 -m unittest tests.test_b17_preload_wrapper -v` → **12 OK**.
- Related suites (`test_master_stall_probe`, `test_master_guard`,
  `test_nav_holder_run`, `test_nav_open_spy_wiring`, `test_b8_det_forwarding`,
  `test_profile_mock_det`, `test_b17_preload_wrapper`) → **112 OK** (1 skipped).
- Full suite (`python3 -m unittest discover -s tests -p 'test_*.py'`):
  **2070 tests, 10 failures + 21 errors + 70 skipped + 2 expected failures**.
  All 31 failing test ids are identical to a clean `origin/main` run
  (2058 tests, 10 failures + 22 errors): the one extra base error was a
  parallel-run port collision in `test_qemu_rt3_extra_sd` (`Errno 48`), not a
  code difference. The set includes the known pre-existing
  `test_nav_strace_prep` failure. **No new failure comes from this lane**; the
  12 added tests all pass.

## Rerun line (climate variant (a), same card, slot assigned by the lead)

The guest scripts are packed into the runtime image, so rebuild first
(`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`), then:

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$SLOT NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 NAC_RT_MEM=1G \
NAC_RT_AFW_NATIVE=1 NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_VERBOSE=1 NAC_PROFILE_DET=1 \
sh tools/qemu_gate.sh python3 -u tools/climate_witness.py --out /tmp/w5/climate-a-$SLOT --secs 900 \
  --luc-unit ovip-sys-veh-climate --probe-mode none
```

(`--run-dir` is not an argparse option of `climate_witness.py`; it derives its
own run dir from `--out`.) A boot whose console has no `rc=127` and a live
`ClimateApplication` pid is the first one that can answer the ownership split.
