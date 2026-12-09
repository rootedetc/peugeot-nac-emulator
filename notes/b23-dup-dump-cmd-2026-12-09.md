# B23: `app_log_dump_command` defined twice in six_tile_witness.py

**Date:** 2026-12-09 · **Branch:** `zeron/w5-b23-fix` · **Worktree:**
`/private/tmp/nac-w5/b23-fix` · **Base:** `origin/main` (`a13bf16c`) ·
**Safety:** `vehicle_tested=false`, `installable=false`. Offline code fix:
no QEMU was started, no gate slot was taken, no `prepare_rt`, no
firmware/NAND/eMMC/SWL bytes touched.

## Root cause (pinned)

Two branches each added a function with the SAME name in different regions of
`tools/six_tile_witness.py`; git merged both hunks without a conflict and
Python keeps the LAST definition in the file:

| commit | origin | definition at that commit | on main today | shape |
|---|---|---|---|---|
| `64a4d87b` | B22 (whole-log open markers + dump wait) | line 381 | line 382 | `app_log_dump_command(tile)` |
| `0588f04f` | B20 (finish exports the tile that ran) | line 529 | line 565 | `app_log_dump_command(mode, tiles)` |

Both commits are ancestors of `origin/main` (`64a4d87b` via merge
`1b523af5`). Because the B20 definition is later in the file, import binds
`app_log_dump_command` to `(mode, tiles)`. The stage-2 open dump and the
stage-3 re-send at :1566/:1616 call it with one argument:

```
TypeError: app_log_dump_command() missing 1 required positional argument: 'tiles'
```

The witness catches it, prints `SIX witness exception: ...` and ends
`tag=exception` (2026-12-09 L4 run3c). The finish dump at :850 calls the
2-arg form correctly, which is why the app log was still captured.

## Offline repro (no QEMU)

```sh
python3 - <<'EOF'
import sys; sys.path.insert(0, 'tools')
import six_tile_witness as S
print(S.app_log_dump_command.__code__.co_firstlineno)   # 565: the B20 def won
print(S.app_log_dump_command('drive'))
EOF
```

Before the fix:

```
565
TypeError: app_log_dump_command() missing 1 required positional argument: 'tiles'
```

After the fix the same snippet still raises (the evidence dump legitimately
needs both arguments), but `S.app_log_marker_dump_command('drive')` builds the
marker dump the stage-2/3 callers want - both shapes are pinned by
`tests/test_b23_dup_dump_cmd.py`.

## Caller table

| line | call | intent | shape |
|---|---|---|---|
| :630 (`guest_logs_dump`) | `app_log_dump_command('logs', tiles)` | B13 export of every ran tile's log, `logs` mode | B20 `(mode, tiles)` |
| :850 (`finish`) | `app_log_dump_command('finish', app_log_tiles(st))` | finish evidence dump for the tile(s) that ran | B20 `(mode, tiles)` |
| :1566 (stage 2, tile open) | `app_log_marker_dump_command(tile)` | whole-log marker counts + bounded tail, bundled with the D-Bus watch in ONE extra.cmd | B22 `(tile)` |
| :1616 (stage 3) | `app_log_marker_dump_command(tile)` | re-send of the same marker dump while waiting for `SIX_MARK_<tile>` | B22 `(tile)` |
| `tests/test_fidelity_harness.py` | marker-dump assertions | B22 `(tile)` |
| `tests/test_b8_provider_evidence.py:100` | asserts `app_log_dump_command('finish'` in the witness | B20 `(mode, tiles)` |

## Fix

Rename the B22 helper to `app_log_marker_dump_command` (it is not a "mode" of
the evidence dump - the two commands do unrelated things: marker counts vs a
`nac-evidence.sh` export) and update its two call sites. `app_log_dump_command`
remains ONE function with signature `(mode, tiles)`.

Changed files:

- `tools/six_tile_witness.py`: `:382` rename, `:1566` and `:1616` call sites.
- `tests/test_fidelity_harness.py`: import + the three marker-dump references.
- `tests/test_b23_dup_dump_cmd.py` (new): pins both shapes and the names.

No pass rule, marker vocabulary, guest script, or lane behaviour changed. The
only behaviour change is that the stage-2/3 marker dump runs instead of raising
`TypeError`.

## Tests

All offline; no QEMU.

```sh
python3 -m unittest tests.test_b23_dup_dump_cmd tests.test_fidelity_harness
# 26 tests OK
python3 -m unittest tests.test_app_log_finish_tile tests.test_guest_artifact_export \
    tests.test_b8_det_forwarding
# 66 tests OK
python3 -m unittest tests.test_g2_combined      # standalone, alone on the host
# 73 tests OK
python3 -m unittest tests.test_b8_provider_evidence
# 9 tests OK
python3 -m unittest tests.test_nav_strace_prep tests.test_climate_entry_budget
# 45 tests, 2 failures - the documented pre-existing ones, unchanged:
#   test_nav_strace_prep.test_launcher_preload_is_gated_and_reaches_both_engines
#   test_climate_entry_budget.EntryLineBudget.test_r3_switch_rides_the_inline_line
```

New coverage in `tests/test_b23_dup_dump_cmd.py`: the :850 finish shape
(`app_log_dump_command('finish', app_log_tiles(st))`), the :1566 open-stage
shape and the :1616 re-send shape (`app_log_marker_dump_command(tile)`), the
`guest_logs_dump` logs shape, one definition per name, the old one-arg
evidence call raising `TypeError`, and the required arities.

## Limits

- No QEMU was started for this task; nothing here is a runtime verdict.
- The L4 drive run3c rerun still needs the witness to reach `tag=final` and to
  export `app-logs/drive.log` (rerun line in
  `notes/b20-finish-tile-2026-12-09.md`) before any `CObcLogic::` grep is a
  negative.
- Historical notes (`b22-tour-poller-2026-12-09.md`, `b20-finish-tile-...`)
  keep the old name in their text; they describe the code as of their commits.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
