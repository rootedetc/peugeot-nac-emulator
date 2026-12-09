# B22 — screen-tour poller: log source, token race, open-marker window

**Lane:** `zeron/w5-b22-fix` · **Worktree:** `/private/tmp/nac-w5/b22-fix`
(from `origin/main` `fcdc642d`) · **Kind:** offline harness fix, no QEMU started.

**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. This note changes host-side witness code only;
it is not a screen or capability claim. The Settings app itself was fine in the
2026-12-09 L5 run (`requestShow SETTINGS_0003` ×13).

## Root causes (base `fcdc642d`)

1. **One log source, never recorded** — `tools/screen_tour_witness.py:392-394`:
   for a tile stream the poller tailed only `/tmp/nac-tile-apps/<stream>.log`.
   `/tmp/nac-combined-hmi.log` (the HMI process's stderr, where the HMI-side
   bridge prints `NAC_HMI_TRACE requestShow`) was never read, and no record
   said which source a run used.
2. **Token re-issued while outstanding** — `tools/screen_tour_witness.py:480-493`:
   `if now < self.next_request: return None` fell through to
   `self.next_request = now + 2; self.request = time.monotonic_ns()`. Every 2 s
   the token still in flight was replaced, so a block for it could never match
   the current token. On deadline the step reported the generic
   `timeout or app lost focus` with no timeout fact (`last_error` unset).
3. **Open-marker window** — `tools/six_tile_witness.py:1474-1484`: one shared
   `grep -aE 'NAC_RT_BRIDGE_LOADED|NAC_RT_GLDIAG swap#' | tail -6` plus
   `tail -60`. A single `BRIDGE_LOADED` line is evicted by six later GLDIAG
   lines, and anything older than 60 lines is invisible. Worse,
   `tools/six_tile_witness.py:1527` waited for the `SIX_LOG` dump **after**
   `tour.step()`, so the tour's first `TOUR_LOG` could overwrite the dump in
   the single-slot `extra.cmd` mailbox; in the recorded run the dump never
   reached the console at all.

## Reproduction from the recorded evidence

Source: `evidence/wave5-settings-b9b-2026-12-09/console-final-end.log`
(offline parse; the console is read as text, so CRLF is normalised).

| Fact | Value |
|---|---|
| complete `TOUR_LOG_<token> ... _END` blocks | **11** |
| blocks matched by the poller | **0** — `tour-run.json` step 0 is `not_attempted`, which under the old matcher is only possible if no block ever carried the current token |
| distinct token echoes / spacing | 11, consecutive deltas **2.0–2.02 s** (= the `now + 2` re-issue interval) |
| block bodies with a clean `requestShow name=SETTINGS_0003SkinLogic.qml` | 3/11 (the rest carry a one-char UART-interleave prefix, e.g. `cNAC_HMI_TRACE`) |
| `NAC_TOUR_GL_FRAME` sequences in the blocks | only 0/1; the captured frame is sequence 11 |
| log sources actually tailed | `/tmp/nac-tile-apps/settings.log` only (`tail -n +1 …`) |
| `SIX_LOG_settings` blocks in the final console | **0** |
| `summary.json detail.settings` | `open=false bridge_loaded=false gl_swap=false`, `pixels=33786`, frame `seq=11` |
| exported `app-logs/nac-combined-hmi.log` | has `NAC_RT_BRIDGE_LOADED`; 0 `SETTINGS_0003` requestShow |

Correction to the card wording, from the evidence: the 13 `SETTINGS_0003`
requestShow lines on the console came from the **app** process's own log (the
bridge is preloaded there too), not from the combined HMI log. The combined log
is still a required source for HMI-side shows, so the fix reads both; but the
primary reason step 0 never advanced is the token race, and the primary reason
`open=false` is that the marker dump never ran, not only its 60-line window.

## Fixes

`tools/screen_tour_witness.py`:

- `tour_log_sources(stream)` returns the combined HMI log first, then the tile
  log (de-duplicated, never empty). `log_line_counts()` takes **one baseline per
  source** (a shared offset would skip or replay lines); `log_window()` tails
  each source from its own baseline inside a subshell, then one bounded grep.
- `poll_log()` keeps **one outstanding request**. The token is retired only by
  its own complete block or by an explicit timeout (`TOUR_LOG_TIMEOUT`,
  default 8 s): the timeout is appended to `log_timeouts`, named in
  `log_error`, printed, and written onto the step; the deadline reason prefers
  it over the generic text. A late block for a superseded token is ignored.
- `tour-run.json` (child and final) records `log_sources`; captured steps also
  record `log_starts`.

`tools/six_tile_witness.py`:

- `app_log_dump_command(tile)`: per-marker-family whole-log `grep -c` into one
  bounded `SIX_MARK_<tile> bridge=N gl=N skip=N` line, split marker greps, and
  a bounded `tail -400` for context.
- `app_log_marker_counts()` parses that line fail-closed (missing/garbled ⇒
  `None` ⇒ no marker inferred); `check_tile()` merges the counts into
  `bridge_loaded` / `gl_swap` / `capture_skip` and records
  `app_log_markers=counted|unread`.
- Stage 3 waits for `SIX_MARK_<tile>` **before** the tour starts polling
  (bounded 14 s, one re-send after 7 s), so the dump cannot be overwritten.

No pass rule changed: `open_verdict`, `frame_error`, `home_verdict` and the
counted-HOME rule are untouched.

## Tests

- `tools/test_screen_tour*.py`: **66 OK** (2 skipped) — new `TourPollerTests`:
  sources, per-source baseline, stable token, recorded timeout + re-issue,
  late block ignored, deadline reports the timeout, empty round trip stays a
  named no-claim, baseline requires every source count.
- `tests/test_fidelity_harness.py`: **19 OK** — new `AppLogMarkerTests`:
  whole-log counts in the dump, fail-closed parse, marker outside the tail
  still yields `open=True`.
- `tests/test_settings_b9.py`: **OK**. `tests/test_b8_det_forwarding.py`: **OK**.
- `tests/test_screen_tour_coverage.py`: 1 failure
  (`test_committed_report_is_in_sync`, the committed coverage report is stale) —
  fails identically on the main checkout at `fcdc642d`, pre-existing.
- Full `tests/` discover: 2105 tests, 10 failures / 21 errors, none in the
  changed paths. Verified pre-existing/environmental: the same modules fail on
  the main checkout, and the extra errors in a fresh worktree are
  `FileNotFoundError` on the gitignored `firmware/w4-44.07.33.32/unpacked`
  extraction. `test_nav_strace_prep` and
  `test_climate_entry_budget…test_r3_switch_rides_the_inline_line` are among the
  confirmed pre-existing failures.

## Rerun line (L5 settings B9)

Same lane as the 2026-12-09 run: `NAC_PROFILE_DET=1` + the SSW chain, on a
B22-fixed worktree with a fresh image.

```sh
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$SLOT NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_MEM=1G NAC_RT_APP_SERVICES=1 NAC_RT_SEED_RCT=1 \
NAC_RT_SEED_RCT_FACTORY=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_PROFILE_NAMES=1 \
NAC_RT_DLT=1 NAC_PROFILE_DET=1 \
NAC_HOME_SSW=1,0x24,5 NAC_HOME_SSW_AUTO=0 NAC_HOME_VUC=1 \
NAC_HOME_FILTER_LOG=1 NAC_HOME_EMIT=0 \
python3 -u tools/screen_tour_witness.py --run \
  --screen SETTINGS_0014SkinLogic.qml --evidence /tmp/w5/set-b9-$SLOT
python3 tools/settings_b9_witness.py --evidence /tmp/w5/set-b9-$SLOT \
  --out /tmp/w5/set-b9-$SLOT/b9.json
```

Read `tour-run.json` first: `log_sources` must name both logs, and any
`log_timeouts` entry is an explicit guest-slow/no-echo fact, not a silent
no-claim.

## Remaining honest limits

- The L5 blocks carried `NAC_TOUR_GL_FRAME seq=0/1` while the viewer frame was
  sequence 11 (a per-process swap counter vs the stream sequence). A matched
  block can therefore still fail the GL-sequence rule; that is the next
  no-claim to investigate, not something this fix changed.
- UART interleaving can still prefix a `requestShow` line (e.g.
  `cNAC_HMI_TRACE`); the strict `SHOW` regex keeps that fail-closed.
- No QEMU was started for this task; nothing here is a runtime verdict.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
