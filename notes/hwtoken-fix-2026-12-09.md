# Witness `KeyError('hw_token')` on the no-frame path — root cause and fix (B14, 2026-12-09)

**Lane:** `zeron/w5-hwtoken-fix` · worktree `/private/tmp/nac-w5/hwtoken-fix`
(rebased on `origin/main f25db9b1`) · offline only, **no QEMU started, no gate
slot taken, no `prepare_rt`** · `vehicle_tested=false`, `installable=false`.

Read with `notes/STATUS-2026-12-09.md` (L7-B rerun row, B14),
`notes/home-witness-2026-12-08.md` and
`notes/witness-indexerror-fix-2026-12-09.md` (the B10 fix in the same parser).

---

## 1. Root cause (exact line)

`tools/six_tile_witness.py:1664` on main before this fix (verified on
`f25db9b1`, identical to the run's `0147e053`):

```python
if 'hw_ver_sent' not in st:
    send_cmd(HW.verify_command(st['hw_token']))     # 1664  <-- KeyError
```

`st['hw_token']` is only created in **stage 3** (`six_tile_witness.py:1480-1481`,
the baseline/dispatch sequence that starts after the app's first real frame).
A tile that never delivers a frame takes another route:

1. stage 2: no app frame, `SIX_APP_WAIT` expires → `APP TIMEOUT pixels=0`,
   `stage = 6` (pre-fix `six_tile_witness.py:1425-1436`);
2. stage 6: the one tile retry is spent → `stage = 4` without ever running
   stage 3 (pre-fix `six_tile_witness.py:1651-1653`);
3. stage 4: the home_witness branch reads `st['hw_token']` → `KeyError`.

The `observe()` wrapper catches it and calls `finish('exception', False)`, so
the summary ends `tag=exception` instead of the real app-timeout no-claim.

**Recorded evidence (both boots):**
`/tmp/w5/inet-b-9-launch.log:19-24` and `/tmp/w5/inet-b-9r-launch.log:19-24`
(committed: `evidence/wave5-internet-Bb-2026-12-09/attempt{1,2}-*/`, branch
`zeron/w5-fu-l7` `8b723ba1`):

```
SIX apps APP TIMEOUT pixels=0 {...}
SIX apps retry #1
SIX apps APP TIMEOUT pixels=0 {...}
SIX witness exception: KeyError('hw_token')
...
SIX_HOME_WITNESS_SUMMARY {..., "token": null, "witness_dispatches_total": 0}
```

Both consoles (`console-exception-end.log`) carry **zero** `HOMEZ` records and
zero `HOME_WIT_STAGE_*` markers, which confirms stage 3 never ran: no token
was ever issued. `summary.json` of both boots: `"tag": "exception"`,
`"open": false`, `"pixels": 0`, `"home_proof": "none"`.

**Not the cause:** `g2_combined.py`. Its `self.hw_token` is initialised to
`None` (`g2_combined.py:458`) and it finishes `app-timeout` at the open-stage
timeout (`g2_combined.py:638`) before any HOME step, so it has neither the
KeyError nor the exception tag.

## 2. Offline repro (no QEMU)

The new end-to-end test drives the real `witness()` stage machine with a fake
`HEADLESS_LOOP`, fake clock and scripted console; the apps stream never
delivers a frame. On pre-fix code it fails with exactly the recorded shape:

```
SIX apps APP TIMEOUT pixels=0 {...}
SIX witness exception: KeyError('hw_token')
SIX_HOME_WITNESS_SUMMARY {..., "token": null, "witness_dispatches_total": 0}
```

(`tests/test_home_witness_wiring.py::NoFrameRunTag`, run once against the
stashed pre-fix `tools/six_tile_witness.py`, then restored.)

## 3. Fix (fail-closed, no pass rule changed)

**`tools/home_witness.py`** — new `no_frame_verdict(tile, pixels, threshold,
frame, open_ok, text)`:
keeps the `prove_home` output shape, but there is no token to read: `token`
is `None` (never invented), `baseline`/`show_count`/`show_delta` are `None`,
every block count is 0, `home=False`, `home_proof='fail-closed'`. Its
`fail_closed` reasons name the gaps:

* `app never delivered a frame (pixels=0, threshold=…)`
* `home_witness token never issued: no baseline, dispatch or verify was sent
  for tile=…`
* `HOME not attempted after app timeout (fail-closed)`
* plus a crash-line reason when the console carries `NAC_RT_CRASH sig=`.

**`tools/six_tile_witness.py`**:

* `no_frame_home_guard(st, rec, tile, server, now)` runs at stage 4 before any
  `st['hw_token']` read. When no dispatch was staged (`hw_disp_sent` absent)
  it records `no_frame_verdict`, writes the per-tile artifact
  (`NN-<tile>-noframe.png` + `<NN>-<tile>-home.json` + `home-verdicts.json`),
  kills the tile and moves on (stage 5). It sends **no** BASELINE/DISPATCH/
  VERIFY command and creates no token. `None` = normal HOME sequence applies
  (a dispatch was staged), so the green path is untouched.
* `final_tag(st, passed)`: the run ends `tag=app-timeout` (now included in
  the summary `no_claim` tag set) when a tile timed out with no frame; a pass
  is still `final`. `finish()` and `prove_home()` pass rules are unchanged.

## 4. Tests

```
python3 -m unittest tests.test_home_witness tests.test_home_witness_wiring \
    tests.test_g2_combined tests.test_b8_det_forwarding \
    tests.test_profile_mock_det tests.test_guest_artifact_export
```

→ **233 tests OK** on `origin/main f25db9b1` + this fix.

New tests:

* `tests/test_home_witness.py::NoFrameVerdict` — token `None`, `home=False`,
  named frame/token reasons, crash lines read from the console, and the
  summary of such a verdict is `no-claim`, never a pass.
* `tests/test_home_witness_wiring.py::NoFramePath` — the guard writes the
  verdict, sends only the tile kill, never creates `hw_token`, and leaves a
  staged dispatch alone; `final_tag` cases.
* `tests/test_home_witness_wiring.py::NoFrameRunTag` — the end-to-end stage
  machine described in §2: final `summary.json` has `tag=app-timeout`,
  `no_claim=true`, `pass=false`, `home_witness.token=null`,
  `witness_dispatches_total=0`, per-tile `verdict=no-claim`; no
  `SIX witness exception` line; no `HOMEZ`/`nac-home-inject` command ever sent.

Known unrelated failure (documented, ignored per the task):
`tests.test_nav_strace_prep`
(`test_launcher_preload_is_gated_and_reaches_both_engines` fails identically on
clean main: `NAC_RT_TILE_DIAG_WRITE` not found in `hmi-start.sh`).

## 5. Verdict behaviour on the no-frame path (after the fix)

| field | before | after |
|---|---|---|
| `summary.tag` | `exception` | **`app-timeout`** |
| `summary.no_claim` | `false` | **`true`** |
| `summary.pass` | `false` | `false` (unchanged) |
| apps `open` / `pixels` | `false` / `0` | `false` / `0` (unchanged) |
| `home_witness.token` | `null` | `null` (never invented) |
| `witness_dispatches_total` | `0` | `0` |
| `home_witness.tiles.apps.verdict` | `missing` | **`no-claim`** |
| fail-closed reasons | none (exception) | frame + token + no-HOME reasons |

## 6. Rerun (L7-B; lead runs it, one gated boot)

Same card as `evidence/wave5-internet-Bb-2026-12-09/command.txt`; the worktree
must carry this fix and a built image (`NAC_RT_MINIMAL=1 python3
tools/prepare_rt.py`; this offline worktree has none). Fresh evidence dir and
the lead-assigned `<SLOT>`:

```
cd <LANE_WORKTREE> && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<SLOT> NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G \
NAC_PROFILE_DET=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_FIXTURE_APPS=ovip-sys-conn-internet-app \
NAC_WIFI_MOCK=1 NAC_WIFI_MOCK_VERBOSE=1 SIX_TILES=apps SIX_EVIDENCE=/tmp/w5/inet-b-<SLOT>b \
sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

Clean verdict on the no-frame shape: no `SIX witness exception:` line,
`SIX apps home=False home_proof=fail-closed ... reasons=[…]`, and
`summary.json` with `tag=app-timeout` / `no_claim=true` (not
`tag=exception`). If apps opens, the run proceeds through the normal
token-paired HOME sequence unchanged.
