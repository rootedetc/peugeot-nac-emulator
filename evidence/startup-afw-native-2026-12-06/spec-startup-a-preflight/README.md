# spec-startup-a — AFW native default-list preflight

**Status: NO-CLAIM (not run).** No QEMU was started, no `prepare_rt` build was
run, and no runtime marker is claimed. This package records the offline
preflight and the exact one-boot discriminator that is ready to run when the
lead grants a build and a gate slot.

- **Lane:** `zeron/orch-spec-startup-a` (worktree only)
- **HEAD:** `471676194d84c2f9a0e68b3f2ae349c5a54de319` — includes merged
  `f3665a8` (AFW init explicit enable/default contract)
- **Date:** 2026-12-06
- **Honesty:** `vehicle_tested=false`, `installable=false`; no firmware/NAND/
  eMMC/SWL writes; QEMU only through `tools/qemu_gate.sh`.

## Why this is no-claim

The task requires one gated boot with `NAC_RT_AFW_NATIVE=1
NAC_RT_AEC_DEBUG=0` against the merged default-list contract. Two runtime
prerequisites are absent in this worktree, and the task explicitly says *no
build unless the lead says*:

1. `emulator-rt/images/rt.cpio.gz` does not exist (gitignored build product).
2. The tracked guest shim is still the pre-fix artifact:
   `emulator-rt/guest/libNacAfwInit.so` sha256
   `535bdc57b7b2136053f35021f03e2148c37de6dc45b6b0a1e32fe418bea76319` with
   **7× `mvn r0,#1`** (`RTLD_NEXT = -2`) and **0× `mvn r0,#0`** (`-1`).

A native boot on that stale shim would exercise the old parser/loader and
reproduce the known ApplicationFwkCore fault (`pc=34f49eac`), not the merged
contract. It would therefore be a guaranteed no-claim, not a discriminating
run. Because this non-interactive session had no lead GO for a build or slot, I
did not start one. This follows the fleet rule: send `READY`, state the exact
command, and wait.

## What was verified offline

- Branch clean at `4716761`; `f3665a8` is an ancestor.
- `tests/test_afw_init.py` + `tests/test_master_stall_probe.py`: **43 tests
  pass** (`offline-checks.txt`). The AFW suite includes the compiled host
  classifier test (`RESULT PASS`) and pins `RTLD_NEXT=-1`, no `-2` executable
  handle, default-list mode for `NAC_AFW_INIT=1`, and the ApplicationFwkCore-only
  preload wiring.
- `hmi-start.sh` hands over `NAC_AFW_INIT=1` for `NAC_RT_AFW_NATIVE=1` and
  prints `NAC_RT_AFW_INIT_ENV=1`; `NAC_RT_AEC_DEBUG=0` keeps the real
  ApplicationFwkCore (the debug AEC service is only armed in `app`/`combined`).
- `tools/qemu_rt3.py` forwards `NAC_RT_AFW_NATIVE` and `NAC_RT_AEC_DEBUG` to the
  guest; `tools/master_stall_probe.py` uses `env.setdefault`, so explicit
  caller values win over its `LANE_ENV` defaults.
- All eight pinned default extension libraries exist in the read-only firmware
  (full sha256s in `preflight.txt`), and the guest `libc-2.18.so` /
  `libdl-2.18.so` needed by the shim link are present.
- The two gitignored shared inputs absent at spawn were restored as symlinks
  (not edits): `firmware -> /Users/marko/Documents/peugeot/firmware` and
  `tools/zig/zig -> /Users/marko/Documents/peugeot/tools/zig/zig`.
- At preflight time slots 1 and 2 were held by sibling spec lanes; the gate
  default is 10 slots.

## Exact next run (needs lead GO for build + slot)

Build first (quiet window; verifies the fix before QEMU):

```sh
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
shim=$(shasum -a 256 emulator-rt/guest/libNacAfwInit.so | awk '{print $1}')
[ "$shim" != 535bdc57b7b2136053f35021f03e2148c37de6dc45b6b0a1e32fe418bea76319 ] \
  || { echo "STALE_SHIM: abort"; exit 1; }
# post-build signature: 0x mvn r0,#1 (old -2), 7x mvn r0,#0 (fixed -1)
python3 - <<'PY'
import pathlib
b = pathlib.Path('emulator-rt/guest/libNacAfwInit.so').read_bytes()
print('old_mvn1=%d fixed_mvn0=%d' % (b.count(bytes.fromhex('0100e0e3')),
                                     b.count(bytes.fromhex('0000e0e3'))))
PY
shasum -a 256 emulator-rt/images/rt.cpio.gz
```

Then one gated boot. Do not pin a slot in the busy portfolio window: the gate
assigns the first free slot and exports `NAC_QEMU_SLOT`, and the probe derives
its stream port from it. Cap the gate at 9 slots so the assigned number always
fits `master_stall_probe.lane_slot()` (1..9):

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_MAX_HOST_SLOTS=9 \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=1 \
NAC_RT_HMI_TAIL=0 NAC_MASTER_OWN_WAIT_SECS=180 \
sh tools/qemu_gate.sh python3 tools/master_stall_probe.py \
  --alternative E \
  --evidence "$PWD/evidence/startup-afw-native-2026-12-06/spec-startup-a-run1" \
  --timeout 1200
```

`--alternative E` is the stock lane with the guard markers only; no master
observers are added. The probe refuses a non-empty evidence directory, so a
retry must use a new path (e.g. `spec-startup-a-run1-attempt2`). The probe stops
at the first `NAC_MASTER_WAIT` verdict; attempt 1 is the observation.

## Markers to capture and decision table

Expected AFW framework channel (streamed to the guest console from
`/tmp/nac-hmi-framework.log`, also dumped by the early/late `nac_aec_dump`):

- `NAC_RT_AFW_NATIVE_ENABLED (8-extension ctor registration)`
- `NAC_RT_AFW_INIT_ENV=1`
- `NAC_AFW_INIT_CTOR_BEGIN`
- `NAC_AFW_INIT_BEGIN trigger=constructor mode=default`
- `NAC_AFW_INIT_AEC_DB path=/tmp/aec.db.sqlite ...`
- `NAC_AFW_INIT_LIB i=1/8 … i=8/8` (all eight paths)
- `NAC_AFW_INIT_DLOPEN_OK` / `NAC_AFW_INIT_INST` / `NAC_AFW_INIT_REGTYPE` /
  `NAC_AFW_INIT_LIB_DONE` (per loaded extension; note any `DLOPEN_FAIL` or
  `INST_MISSING`)
- `NAC_AFW_INIT_END trigger=constructor libs=8`
- `NAC_AFW_INIT_CTOR_END`
- no `NAC_RT_CRASH ... pc=34f49eac` (old `-2` loader fault)

Master guard:

- `NAC_MASTER_WAIT owned=1 wait=<N>s attempt=1 pid=<pid> lived=1
  comm=UIFwkMasterProce` → owned
- `NAC_MASTER_WAIT owned=0 ...` / `NAC_MASTER_START_FAILED` → not owned

| Observation | Label |
|---|---|
| default-mode markers, all 8 libs attempted, `libs=8`, no `34f49eac`, **and** `owned=1` attempt 1 | **PASS** for the AFW default-list runtime contract + master ownership |
| default-mode markers/full list, no `34f49eac`, but `owned=0` | AFW contract observed; **startup no-claim** (report both) |
| `34f49eac` still present | **NO-CLAIM** — verify the initrd actually contains the rebuilt shim sha256 before interpreting |
| constructor blocks before `libs=8` (e.g. at 3/8) | **NO-CLAIM** — record the last `NAC_AFW_INIT_LIB`/`LIB_DONE` pair; this is the known second variable |
| no AFW markers at all | **NO-CLAIM** — check `NAC_RT_AFW_INIT_PRELOADED`, `/tmp/nac/libNacAfwInit.so`, and the guest `hmi-start.sh` overlay |

## Safety / scope

- No firmware, QEMU image, QML or shipped binary bytes were changed.
- No QEMU process was started by this lane; no gate slot or lock was acquired.
- `GOALS.md`, `notes/STATUS-*.md`, and `notes/INDEX.md` were not edited.
- `preflight.txt` records the host, QEMU version, HEAD, clean-tree count, shim
  hashes/signatures, missing initrd, restored symlinks, live QEMUs and slot
  locks at preflight time.
