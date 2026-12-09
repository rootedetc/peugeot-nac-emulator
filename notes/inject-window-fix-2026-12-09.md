# Injector-window double-dispatch fix (B12) — 2026-12-09

**Lane:** `zeron/w5-inject-window-fix` (worktree `/private/tmp/nac-w5/inject-window`) ·
**status:** offline fix + tests READY; the drive/phone g2 reruns are the remaining
discriminator (lead runs them on slots 7–8) · **owner claim:** none.
`vehicle_tested=false`, `installable=false`.

Read with `GOALS.md` (G2/D3/D9), `notes/STATUS-2026-12-09.md` (wave-5b drive row,
residual B12), `notes/verify-race-fix-2026-12-09.md` (B11, the read race this
follows) and `notes/home-witness-2026-12-08.md` (the HOME proof).

---

## 1. Root cause

The B11 fix made the drivers read a COMPLETE VERIFY block, but the
double-dispatch rule inside `home_witness.prove_home` still counted the
master's **whole-log** `force_input` total:

* `tools/home_witness.py:173-174` (origin/main `405f51c5`) — `_MASTER_INJ`
  greps `NAC_HOME_TRACE force_input` over the whole `/tmp/nac-hmi-master.log`;
* `tools/home_witness.py:202` / `:326-327` — it is emitted as the VERIFY
  payload field `master_injects` and required to be present;
* `tools/home_witness.py:540-546` (origin/main) — `master_injects > 1` fails
  the tile as a double dispatch.

`NAC_HOME_TRACE force_input` is printed for **every** input the master
receives (`emulator-rt/guest-src/nac_home_trace.c:321-341`), not only HOME.
The recorded drive boot (`/tmp/w5g2/g2-drive-1`, evidence
`evidence/g2-2026-12-09-wave5b/drive-slot1/`) has:

```
NAC_HOME_TRACE force_input self=0x1e05808 cmd=98079 real=1   # Drive app start, before the dispatch
HOMEZ ad59dc34 BEGIN DISPATCH
HOMEZ ad59dc34 PAYLOAD DISPATCH inject_count=1               # one injector invocation
NAC_HOME_TRACE force_input self=0x1e05808 cmd=36 real=1      # the single HOME dispatch
HOMEZ ad59dc34 END DISPATCH
…
HOMEZ ad59dc34 PAYLOAD VERIFY master_injects=2                # whole log: 98079 + 36
```

So the whole-log count was 2, although the injector's own bracketed window
carries exactly one HOME dispatch (`inject_count=1`, one in-window
`force_input cmd=36`). The drive markers note records the same thing: "an
earlier unrelated pair also logs broker_entry/force_input cmd=98079".

## 2. Offline repro (no QEMU)

From the worktree, with the recorded final console:

```python
import sys; sys.path.insert(0, 'tools')
import home_witness as HW
text = open('/tmp/w5g2/g2-drive-1/console-final.log', errors='replace').read()
v = HW.prove_home(text=text, token='ad59dc34', tile='drive', dispatch_index=1,
                  frame_t=100.0, dispatch_t=90.0, nonblack=466755,
                  home_threshold=100000, carousel_nonblack=130864,
                  crash_since_dispatch=0, open_ok=True)
```

Before (origin/main `405f51c5`):

```
drive home=False proof=guest-show-without-frame (rejected) delta=1
      verify master_injects=2   reasons=['master injected 2 input commands in this window
      (double dispatch; NAC_HOME_PROBE / retry artefact)']
media home=True  proof=counted-requestShow-1 delta=1 reasons=[]
```

After (this branch):

```
drive home=True  proof=counted-requestShow-1 delta=1
      dispatch inject_count=1 window_force_inputs=[36] window_home_inputs=1 window_other_inputs=[]
      verify master_injects_whole_log=2   reasons=[]
media home=True  proof=counted-requestShow-1 delta=1
      dispatch inject_count=1 window_force_inputs=[36] window_home_inputs=1
      verify master_injects_whole_log=1   reasons=[]
```

Synthetic cases on this branch:

```
genuine double (inject_count=2)    home=False reasons=['injector dispatch count=2 (must be exactly 1; double dispatch)']
two HOME force_inputs in window   home=False reasons=['master injected 2 HOME input commands inside the injector window
                                              (double dispatch; NAC_HOME_PROBE / retry artefact)']
whole-log only (master_injects=2) home=True  reasons=[]
torn dispatch block               home=False reasons=['dispatch block torn (no clean SPEAK/END)']
missing inject_count              home=False reasons=['injector dispatch count missing or garbled']
```

## 3. New verdict semantics (fail-closed)

`home_witness.prove_home` (the single HOME verdict used by both
`tools/six_tile_witness.py` and `tools/g2_combined.py`):

| Input | Where it comes from | Role |
|---|---|---|
| `inject_count` | injector's own payload inside the BEGIN/END DISPATCH block | **pass input**: must be present, numeric and exactly `1`; missing/garbled ⇒ no-claim; `!= 1` ⇒ `home=False` (double dispatch) |
| `window_home_inputs` | count of `NAC_HOME_TRACE force_input … cmd=36/32` lines between BEGIN and END DISPATCH | **pass input**: `> 1` ⇒ `home=False` (even when `inject_count=1`, e.g. a probe/retry inside the stock script); a garbled in-window count ⇒ no-claim |
| `window_other_inputs` | in-window `force_input` with a non-HOME cmd | reported only (an unrelated input is not a HOME dispatch) |
| `master_injects_whole_log` | the old whole-log `master_injects` VERIFY field | **reported only**, never a rule |
| `probe_markers` | `NAC_HOME_PROBE` grep | unchanged rule |
| DISPATCH block missing/torn/duplicate | strict record grammar | unchanged no-claim (`dispatch blocks=N`, `dispatch block torn`) |

`tools/acceptance_aggregate.py` reads the same fields for a `home=true`
verdict (`dispatch.inject_count` / `dispatch.window_home_inputs`); the
whole-log value is only a fallback for home verdicts recorded before these
fields existed.

No other pass rule changed: the strict record grammar, the counted
requestShow delta, the fresh-frame pixel gate, the crash gate and the probe
marker rule are untouched.

## 4. Tests

From the worktree:

```
python3 -m unittest tests.test_home_witness tests.test_home_witness_wiring \
    tests.test_g2_combined tests.test_b8_det_forwarding tests.test_profile_mock_det
```

Result: **192 tests OK** (includes the new `tests.test_home_witness.InjectWindow`
class: trimmed recorded drive/media consoles, synthetic double dispatch,
two in-window HOME inputs, unrelated in-window input, missing/garbled count,
torn block). `python3 -m unittest tests.test_acceptance_aggregate` →
**66 tests OK** (two new: whole-log count alone is not a double dispatch;
windowed double dispatch is FAIL).

Known unrelated failure: `tests.test_nav_strace_prep`
(`test_launcher_preload_is_gated_and_reaches_both_engines`) fails on clean
`origin/main` too; it is not touched by this change and is ignored per the
task.

## 5. Rerun lines (lead, slots 7–8)

The worktree needs an image first (`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`,
2 slots during the build). Use fresh evidence dirs (the witness refuses to
overwrite an existing HOME PNG).

Drive (slot 7):

```
cd /private/tmp/nac-w5/inject-window && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=7 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_CRASH_PRELOAD=1 NAC_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_PROBE=0 NAC_HOME_CMD_RETRIES=0 NAC_HOME_SSW=1,0x24,5 NAC_HOME_SSW_AUTO=0 NAC_HOME_VUC=1 NAC_HOME_FILTER_LOG=1 NAC_HOME_EMIT=0 NAC_PROFILE_DET=1 SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 SIX_DEADLINE=1800 SIX_APP_WAIT=300 SIX_PREFLIGHT_WAIT=300 NAC_RT_APP_SERVICES=1 NAC_RT_SEED_RCT=1 NAC_RT_SEED_RCT_FACTORY=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_FIXTURE_APPS=ovip-sys-veh-drive-app NAC_W1_BROKER_HOOK=1 NAC_W1_ONCE=1 NAC_W1_BROKER_SECS=150 sh tools/qemu_gate.sh python3 -u tools/g2_combined.py --tile drive --evidence /tmp/w5g2/g2-drive-1b
```

Phone (slot 8; the common chain above, phone's tile knobs are empty in
`tools/wave2_launch.py` `G2_TILES`):

```
cd /private/tmp/nac-w5/inject-window && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=8 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_CRASH_PRELOAD=1 NAC_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_PROBE=0 NAC_HOME_CMD_RETRIES=0 NAC_HOME_SSW=1,0x24,5 NAC_HOME_SSW_AUTO=0 NAC_HOME_VUC=1 NAC_HOME_FILTER_LOG=1 NAC_HOME_EMIT=0 NAC_PROFILE_DET=1 SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 SIX_DEADLINE=1800 SIX_APP_WAIT=300 SIX_PREFLIGHT_WAIT=300 NAC_W1_BROKER_HOOK=1 NAC_W1_ONCE=1 NAC_W1_BROKER_SECS=150 sh tools/qemu_gate.sh python3 -u tools/g2_combined.py --tile phone --evidence /tmp/w5g2/g2-phone-2b
```

Expected on the fixed witness: drive and phone `home=True home_proof=
counted-requestShow-1` with `window_home_inputs=1`, `inject_count=1`; the
drive report may still show `master_injects_whole_log=2` as a reported
field. Anything else stays no-claim.

## 6. No-claim

No QEMU was started for this note; no gate slot was taken; no firmware,
NAND/eMMC/SWL or shipped QML/binary bytes were touched. The fix is offline
and unit-tested only: drive and phone stay no-claim until their reruns
produce their own evidence.
