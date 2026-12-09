# Witness IndexError in HOME parsing — root cause and fix (B10, 2026-12-09)

**Lane:** `zeron/w5-witness-indexerror` · worktree
`/private/tmp/nac-w5/witness-fix` · offline only, **no QEMU started** ·
`vehicle_tested=false`, `installable=false`.

Read with `notes/STATUS-2026-12-09.md` (B10) and
`notes/home-witness-2026-12-08.md` (the HOME proof this parser belongs to).

---

## 1. Root cause (exact line)

`tools/six_tile_witness.py:1400-1402` on main `e2777509`:

```python
base_hits = re.findall(r'SIX_HMI_BASE_COUNT=(\d+)', console())
fresh = len(base_hits) > st.get('hmi_base_prev', -1)     # 1400
if fresh:
    st['hmi_base'] = int(base_hits[-1])                  # 1402  <-- IndexError
```

This is the **legacy** baseline parser (the `SIX_HMI_BASE_COUNT=` marker is
only sent when `SIX_HOME_WITNESS=0`). It ran unconditionally right after the
token-paired baseline branch, which sets `st['hmi_base_sent']` from a recorded
`HOMEZ … BASELINE` block but never sets `st['hmi_base_prev']`. On the next tick:

1. `base_hits` is `[]` (the legacy marker was never sent, so it is not in the
   console);
2. `hmi_base_prev` is absent, so it defaults to `-1`;
3. `0 > -1` is true → `fresh=True`;
4. `base_hits[-1]` → `IndexError: list index out of range`.

This matches the committed evidence exactly: in
`evidence/b8det-wave5-det-a/d1/console-exception-end.log:906-909` (and d2,
d3, d4) the console ends with the complete token-paired baseline block
(`HOMEZ 4e3f6f7d BEGIN/SPEAK/PAYLOAD show_count=1/END BASELINE`) and no
`SIX_HMI_BASE_COUNT` marker. The summary then shows the real Media frame
(`pixels=10712`, `01-media-open.png` kept) with `tag=exception`,
`open=False home=False`.

**Not the cause:** splitting/indexing of the injector's `spec=`/`cmd=`/`vuc=`/
`missing=` fields. `_injector_ack()` parses them with `re.search`, never with a
field index, and the injector's `one()` is shell (`grep | tail | tr`) that
prints an empty value. The "one() indexes an empty list" guess in
`notes/b8det-wave5-2026-12-09-det-b.md` is wrong; the empty-field handling was
nevertheless hardened (see §3) because it was the stated suspect.

Note on evidence: the committed evidence contains the console at exception
time and the summaries, and the notes record the exception message
(`SIX witness exception: IndexError('list index out of range')`), but no
Python traceback was committed. The raising line above was reconstructed by
offline repro and agrees with where the console stops.

## 2. Offline repro

Minimal, against main's lines 1399-1402, with the state the home-witness
baseline branch leaves and the recorded console text:

```python
import re
st = {'hmi_base_sent': 101.0, 'hmi_base': 1, 'hmi_base_ok': True}
console_text = ('HOMEZ 4e3f6f7d BEGIN BASELINE\n'
                'HOMEZ 4e3f6f7d SPEAK BASELINE\n'
                'HOMEZ 4e3f6f7d PAYLOAD BASELINE show_count=1\n'
                'HOMEZ 4e3f6f7d END BASELINE\n')
base_hits = re.findall(r'SIX_HMI_BASE_COUNT=(\d+)', console_text)   # []
fresh = len(base_hits) > st.get('hmi_base_prev', -1)                 # True
st['hmi_base'] = int(base_hits[-1])                                  # IndexError
```

Before the fix: `IndexError: list index out of range`. The trimmed recorded
snippet is a committed regression case (`RECORDED_B10_CONSOLE` in
`tests/test_home_witness_wiring.py`).

## 3. Fix (fail-closed, no pass rule changed)

`tools/six_tile_witness.py`:

* the legacy step is extracted to `legacy_hmi_base(st, text, now, send)`;
* it is a **no-op while the token-paired proof is active** (`home_witness_off()`
  false) — that proof settles its baseline from its own record and never sends
  the legacy marker, so there is nothing to parse (and `hmi_base_ok` stays as
  the record set it);
* even in legacy mode an empty hit list is never "fresh"
  (`bool(base_hits) and …`), so `base_hits[-1]` cannot run on `[]`; after the
  bounded 20 s wait with no marker the step records `hmi_base_ok=False` and
  `home_show_baseline=0` (fail closed, never an invented count).

`tools/home_witness.py` (`_injector_ack`):

* `spec=`, `cmd=`, `vuc=`, `missing=` are optional on the wire; an absent value
  stays `None` (`missing=False`) and the key is named in
  `dispatch.empty_fields` in the verdict;
* `missing` is parsed from its value (`_int(...) == 1`, raw kept as
  `missing_raw`) instead of `bool('0')` being true;
* the strict record grammar `_REC` is unchanged.

What the verdict fields are on empty fields (media, no dispatch block is a
different case):

| field | value |
|---|---|
| `dispatch.sent` / `command` / `reply` | `None` |
| `dispatch.spec` / `vuc_frame` / `vuc_write_rc` | `None` |
| `dispatch.missing` / `missing_raw` | `False` / `None` |
| `dispatch.empty_fields` | `['spec', 'cmd', 'vuc', 'missing']` |
| `fail_closed` | `guest did not acknowledge the stock dispatch (sent=None command=None reply=None)` |
| `home` / `home_proof` | `False` / `fail-closed` |

`open` is still computed by the unchanged `open_verdict()` from the frame that
landed; the fix only removes the crash path, it does not turn anything into a
pass. A valid `cmd=…sent=1…reply=ok` with empty `spec`/`vuc`/`missing` passes
exactly as before (those fields were never pass criteria).

## 4. Tests

* `python3 -m unittest tests.test_home_witness tests.test_home_witness_wiring`
  → **80 tests OK** (new: empty spec/cmd/vuc/missing, torn dispatch block,
  recorded B10 console, legacy-mode wait → fail-closed, legacy marker read).
* `python3 -m unittest tests.test_home_witness tests.test_home_witness_wiring tests.test_g2_combined tests.test_b8_det_forwarding tests.test_profile_mock_det`
  → **175 tests OK**.
* Broader run over every test module importing the two touched tools
  (23 modules): **687 tests**, 1 failure, 1 skipped, 2 expected failures. The
  failure is `tests.test_nav_strace_prep.TestSpySourceContract.test_launcher_preload_is_gated_and_reaches_both_engines`
  (`NAC_RT_TILE_DIAG_WRITE` not found in `hmi-start.sh`), which fails
  identically on clean main `e2777509` and is unrelated to this change.

## 5. Rerun (lead; one gated media boot, no QEMU was run here)

Run in a lane worktree that has a built image (this offline worktree has none;
do not run `prepare_rt` here). `NAC_PROFILE_DET=1` reproduces the D1–D4 arm;
the witness fix is independent of it. `<SLOT>` is the lead's to assign (ports
shift by 100 per slot).

```
cd <LANE_WORKTREE> && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<SLOT> NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M NAC_RT_CRASH_PRELOAD=1 NAC_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_PROBE=0 NAC_HOME_CMD_RETRIES=1 SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 SIX_DEADLINE=1800 SIX_APP_WAIT=300 SIX_PREFLIGHT_WAIT=300 SIX_TILES=media SIX_EVIDENCE=/tmp/hw-med-<SLOT> NAC_W1_BROKER_HOOK=1 NAC_TILE_MMS_MODE=mock NAC_MMS_MOCK_DEVICE=jukebox NAC_PROFILE_DET=1 sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

Clean verdict = no `SIX witness exception:` line; `SIX media home=… open=…`
with `reasons=[…]` either green or an explicit fail-closed list, and
`summary.json` without `tag=exception`.
