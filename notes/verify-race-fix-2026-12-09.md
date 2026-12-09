# VERIFY read-race fix — drive g2 boot, 2026-12-09

**Lane:** `zeron/w5-verify-race-fix` (worktree `/private/tmp/nac-w5/verify-race`) ·
**status:** offline fix + tests READY; one gated drive boot still needed to
re-measure · **owner claim:** none.
`vehicle_tested=false`, `installable=false`.

Read with `GOALS.md` (G2/D3/D9), `notes/STATUS-2026-12-09.md` (wave-5b drive
row) and `notes/home-witness-2026-12-08.md` (the HOME proof).

---

## 1. Root cause

The drive boot on `zeron/w5-g2-media-drive` (`a44b1f86`, run
`/tmp/w5g2/g2-drive-1`, evidence
`evidence/g2-2026-12-09-wave5b/drive-slot1/`) reported `home=False` with

```
['verify block torn (no clean SPEAK/END)', 'master inject count missing or garbled']
```

although `console-final.log` contains the complete VERIFY block
(`show_count=2`, `master_injects=2`, `END VERIFY`) and the counted carousel
`requestShow` grew 1→2.

The VERIFY block is a multi-line guest script; the console delivers its
records one line at a time. The driver's wait condition stopped waiting as
soon as **`shown`** (the `show_count` payload had arrived and the delta was
≥ 1), the HMI frame was fresh and the pixel threshold was cleared. It never
required the block's own `END`:

* `tools/g2_combined.py:739-743` (pre-fix) — wait condition;
  `tools/g2_combined.py:752` (pre-fix) passed the step's `con` snapshot to
  `prove_home`, not a fresh read.
* `tools/six_tile_witness.py:1616-1624` (pre-fix) — the same wait condition
  (the verdict itself re-read the console, but it was already allowed to run
  on the torn block).

The snapshot at that moment had `BEGIN`/`SPEAK`/`show_count`/`hmi_log_crash`/
`hmi_log_sigs` only. `home_witness.prove_home` correctly failed closed on it:
no clean `SPEAK`/`END` → `verify block torn`, no `master_injects` payload →
`master inject count missing or garbled`. This is a witness read race, not a
HOME-path failure.

## 2. Offline repro (no QEMU)

From the worktree, using the recorded final console:

```python
import sys; sys.path.insert(0, 'tools')
import home_witness as HW
text = open('/private/tmp/nac-w5/drive-console-final.log', errors='replace').read()
tok = 'ad59dc34'
lines = text.splitlines(keepends=True)
cut = next(i + 1 for i, l in enumerate(lines)
           if l.startswith('HOMEZ %s PAYLOAD VERIFY hmi_log_sigs=' % tok))
torn = ''.join(lines[:cut])          # what the witness snapshot had
kw = dict(token=tok, tile='drive', dispatch_index=1, frame_t=100.0,
          dispatch_t=90.0, nonblack=466755, home_threshold=100000,
          carousel_nonblack=130864, crash_since_dispatch=0, open_ok=True)
for label, t in (('TORN', torn), ('FULL', text)):
    v = HW.prove_home(text=t, **kw)
    print(label, v['home'], v['show_delta'], v['fail_closed'])
```

Recorded output (before the fix; `prove_home` itself is unchanged):

```
drive TORN (snapshot)        complete=False home=False proof=guest-show-without-frame (rejected) delta=1    reasons=['verify block torn (no clean SPEAK/END)', 'master inject count missing or garbled']
                             newest VERIFY block: ended=False spoke=True payload=3
drive FULL (final console)   complete=True  home=False proof=guest-show-without-frame (rejected) delta=1    reasons=['master injected 2 input commands in this window (double dispatch; NAC_HOME_PROBE / retry artefact)']
                             newest VERIFY block: ended=True spoke=True payload=5
media FULL (clean block)     complete=True  home=True  proof=counted-requestShow-1        delta=1    reasons=[]
                             newest VERIFY block: ended=True spoke=True payload=5
```

The torn snapshot reproduces the recorded two reasons exactly. The full
drive console is now read completely: the counted delta is 1 and the only
remaining reason is `master_injects=2` (§5). The media run's clean block is
unchanged (`home=True`, `counted-requestShow-1`).

## 3. Fix (fail-closed, no rule relaxed)

* `tools/home_witness.py:326-354` — new shared read-ordering helpers:
  `VERIFY_FIELDS` (the counted payload keys in emission order),
  `block_complete` (own `SPEAK`, `END`, no duplicate `SPEAK`),
  `newest_block`, and `verify_complete(text, token)` (newest VERIFY block is
  complete and carries every counted field). These are **read-ordering
  rules only**; `prove_home` and the strict record grammar are untouched.
* `tools/six_tile_witness.py:1602-1630` and `tools/g2_combined.py:730-755`:
  the wait now also requires `verify_complete` (inside the existing bounded
  window `HOME_SETTLE + HOME_WAIT`), and once the wait is over the driver
  **re-reads the console** and passes that final text to `prove_home`.
  If the block is still torn at the bound, the final text is what is read and
  `prove_home` keeps `home=False` with the same torn/missing reasons
  (no-claim). Nothing that counts as a pass changed.

## 4. Tests

Command (from the worktree):

```
python3 -m unittest tests.test_home_witness tests.test_home_witness_wiring \
    tests.test_g2_combined tests.test_b8_det_forwarding tests.test_profile_mock_det
```

Result: **184 tests OK** (baseline before the change: 175 OK in the same
modules; 9 new tests).

New tests:

* `tests/test_home_witness.py::VerifyReadRace` — `verify_complete` contract:
  torn block (no `END`) is not complete; every counted field is required;
  duplicate `SPEAK` and another run's token are not complete; the torn
  snapshot fails closed with the two recorded reasons while the same run's
  final block passes (`counted-requestShow-1`).
* `tests/test_home_witness_wiring.py::Wiring.test_torn_verify_at_snapshot_waits_for_end`
  — stage 4 keeps waiting on a block with `show_count` but no `END`, and
  passes once the `END` arrives.
* `tests/test_g2_combined.py::VerifyReadRace` — the driver waits for `END`
  and passes from the final block; a genuinely torn final console stays
  no-claim with `verify block torn`; a complete final block with
  `master_injects=2` reports the double-dispatch reason and **not** the torn
  one (the verdict really comes from the final text).

Known unrelated failure: `tests.test_nav_strace_prep`
(`test_launcher_preload_is_gated_and_reaches_both_engines`) fails on clean
`origin/main` too; it is not touched by this change and is ignored per the
task.

## 5. Rerun (one gated drive boot; lead runs it)

The worktree needs a built image first (`NAC_RT_MINIMAL=1 python3
tools/prepare_rt.py`, 2 slots during the build). Fresh evidence dir: the
witness refuses to overwrite an existing HOME PNG. Slot 1, one line:

```
cd /private/tmp/nac-w5/verify-race && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=1 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_CRASH_PRELOAD=1 NAC_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_PROBE=0 NAC_HOME_CMD_RETRIES=0 NAC_HOME_SSW=1,0x24,5 NAC_HOME_SSW_AUTO=0 NAC_HOME_VUC=1 NAC_HOME_FILTER_LOG=1 NAC_HOME_EMIT=0 NAC_PROFILE_DET=1 SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 SIX_DEADLINE=1800 SIX_APP_WAIT=300 SIX_PREFLIGHT_WAIT=300 NAC_RT_APP_SERVICES=1 NAC_RT_SEED_RCT=1 NAC_RT_SEED_RCT_FACTORY=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_FIXTURE_APPS=ovip-sys-veh-drive-app NAC_W1_BROKER_HOOK=1 NAC_W1_ONCE=1 NAC_W1_BROKER_SECS=150 sh tools/qemu_gate.sh python3 -u tools/g2_combined.py --tile drive --evidence /tmp/w5g2/g2-drive-1b
```

(Swap the `cd` path if you run it in another worktree carrying this fix.)

**Expected outcome, read this before running:** the torn reasons will be
gone. `home=True` requires `master_injects=1`, and the recorded drive console
says it will be 2: the master log carries an unrelated pre-dispatch
`NAC_HOME_TRACE force_input … cmd=98079` from the Drive app's startup
keyboard input, in addition to the single HOME `cmd=36` (`inject_count=1`).
The unchanged double-dispatch rule therefore keeps drive `home=False` with
`master injected 2 input commands in this window …`. That rule counts the
whole master log, not a window since the dispatch; narrowing it would be a
pass-rule change and is deliberately **not** part of this fix. If drive is to
pass under the strict rules, that rule needs its own reviewed change (a
window anchored at the dispatch), with the same console as evidence.

## 6. No-claim

No QEMU was started for this note; no gate slot was taken; no firmware,
NAND/eMMC/SWL or shipped QML/binary bytes were touched. The fix is offline
and unit-tested only: the drive tile stays no-claim until a rerun with this
witness produces its own evidence.
