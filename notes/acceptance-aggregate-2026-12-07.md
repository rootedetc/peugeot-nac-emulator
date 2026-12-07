# D9 acceptance aggregate — run plan (2026-12-07)

**What this is.** `tools/acceptance_aggregate.py` joins the per-lane verdict
artifacts the 2026-12-07 harnesses already write into **one machine-checkable
D9 report**, so "is D9 green?" stops being a manual read of a dozen notes. It
runs no QEMU, writes only its own report, and never edits evidence.

Companion to `tools/acceptance_run.sh` (merged `3693747c`, one gated witness run
-> one evidence dir) and `notes/W6-ACCEPTANCE.md` §6 (the env matrix). That tool
*produces* one lane's evidence; this one *judges* every lane's evidence.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.

---

## 1. The one-line command for the lead (after a wave)

```sh
python3 tools/acceptance_aggregate.py \
    --root evidence \
    --root ../fleet-home-witness/evidence \
    --root ../fleet-media-run/evidence \
    --root ../fleet-swl-run/evidence \
    --root ../fleet-climate-run/evidence \
    --root ../fleet-phone-run/evidence \
    --out evidence/acceptance-report-$(date -u +%Y%m%d-%H%M%S)
```

`--root` is an evidence ROOT (its children are evidence dirs; `boot-bench/` is
read for G1). One `--root` per worktree: the fleet keeps one `evidence/` per
`worktree/b7cbce/fleet-*`, so a run whose evidence was not merged yet is only
seen if its worktree root is passed. Paths in the report are printed relative
to the root, so the same report reads the same from any checkout.

Discovery, in words (nothing is guessed):

| criterion | what it reads | where it looks |
|---|---|---|
| G1 boot | `tools/bench_boot.py` JSON (`markers`, `all_markers_seen`) | `<root>/boot-bench/*.json`, or `--g1 <file|dir>` |
| G2 six tiles | `six_tile_witness` `summary.json` + `home-verdicts.json` / `NN-<tile>-home.json` + the open PNGs | any `<root>/<run>/summary.json` (also `full_os_witness` `<root>/<run>/<tile>/summary.json`), or `--g2 <dir>` |
| G3 status line | `statusline_acceptance.evaluate_run(run_dir)` re-run live | first-level dirs carrying `NAC_RT_STATUSBAR*`/`NAC_RT_TIMEGROUP_PROBE`; the **newest** run decides, or `--g3 <dir>` to pin |
| G4 climate | `climate_g4_readout.readout(dir)` (ownership) + that dir's witness `summary.json` (`climate.open`) + `climate_g4_readout.frame_rule` (not the carousel mirror) | dirs named `*climate*` / carrying `NAC_TILE_CLIMATE*`, or `--g4 <dir>` |
| G5 media | `media_stockwriter_readout.classify(console, db)` | dirs carrying `NAC_MMS_INDEX*`/`NAC_MEDIA_JUKEBOX*`/`NAC_CAS_SEED*`, or `--g5 <dir>` |
| G6 Internet | the lane's verdict file (`verdict.json`: `verdict`+`evidence`+`console`) | dirs named `*internet*` / `*wifi-mock*`, or `--g6 <dir>` |
| G7 Settings | the lane's verdict file (same schema) | dirs named `*settings*`, or `--g7 <dir>` |

After the first wave, **pin the lanes you care about** rather than relying on
discovery over 300+ historical runs:

```sh
python3 tools/acceptance_aggregate.py \
    --root evidence \
    --g1 evidence/boot-bench/mac-d0-boot1.json \
    --g3 evidence/statusline-2026-12-06/window-b-run1 \
    --g2 evidence/acceptance-2026-12-07-wave2 \
    --out evidence/acceptance-report-wave2
```

`--gN` is the same as `--pair gN=…` (repeatable). A value is a run **dir** (or
a verdict **file**, whose parent is used).

Extra rows (not in the default D9 scope, demand them explicitly):
`--require ... ,g8,d10,nav,p2,exttemp,media_open,g2:media,g2:phone,g2:settings,
g2:drive,g2:apps,g2:nav` (`--require all` = every row). They are always
informational (`required: false`) and never change D9's exit code.

---

## 2. Exit codes — the exact D9 semantics

| rc | overall | meaning |
|---|---|---|
| **0** | `PASS` | Every **in-scope** criterion (default `g1,g2,g3,g4,g5,g6,g7`) is `PASS`, and every PASS's cited evidence was re-read successfully at build time. A PASS whose evidence is **not committed yet** is still `0` but appears under `STALE / UNPINNED` in the table and in `staleness` in the JSON — it is not re-verifiable until the evidence is committed. |
| **1** | `FAIL` | At least one in-scope criterion is `FAIL`, or `--verify-only` found a PASS whose cited artifact changed/disappeared, or `--max-age-days N` found a PASS older than N days (the row becomes `STALE: …` + `FAIL`). The report names the criterion and the files. |
| **3** | `NO-CLAIM` / `NOT-RUN` | Nothing failed, but at least one in-scope criterion is `NO-CLAIM` (evidence exists, decides nothing yet) or `NOT-RUN` (evidence absent/corrupt). Both are "expected, not shown", so the overall word is `NO-CLAIM` and the individual `NOT-RUN` rows are named in the table and in `counts`. **D9 is not green**; this is the honest red, not a pass. |
| **2** | — | Tool/usage error (bad `--root`, unknown `--require` name, unreadable report for `--verify-only`). Never a verdict. |

**The pass rule is fail-closed:** missing file → `NOT-RUN`; truncated or
wrong-typed JSON → `NOT-RUN`; a verdict file whose schema this tool does not
know → `NOT-RUN`; a summary that says `open=true` without the fields that
define today's open → `FAIL` (broken claim) or `NOT-RUN` (legacy shape), never
`PASS`; `home: true` beside non-empty `fail_closed`, or a per-tile file that
disagrees with `home-verdicts.json` → `FAIL` (inconsistent evidence).

**Stale passes.** A PASS is "stale" when its evidence is not committed (no
`evidence_commit`) or not tracked. The table lists why. Re-verify later:

```sh
python3 tools/acceptance_aggregate.py --out evidence/acceptance-report-<tag> --verify-only
```

which re-reads every PASS's cited path and SHA-256 and exits `1` if any
artifact changed or vanished (it rewrites the same report with
`reverify: {pass, failures}`).

---

## 3. What a PASS may and may not mean

* **PASS is per criterion, decided by re-reading the lane's own artifacts** with
  the lane's own classifier (the modules are imported, never re-implemented).
* **G2 PASS** means, for every tile in the run: `open` true with a frame
  `sha256` + the bridge/GL markers, the open PNG re-readable at 1920x720, and
  `home` true from the counted stock-`0x20` rule (`home_witness`: exactly one
  dispatch, counted `requestShow` delta ≥ 1, fresh carousel frame, zero crash
  lines). Host-focus-only HOME is `NO-CLAIM`; a double dispatch or a crash in
  the HOME window is `FAIL`.
* **G3 PASS** means `statusline_acceptance.py` returns `ACCEPT` for clock **and**
  temperature in the run's own frames. It says nothing about the mock
  sensor→temperature value path (`exttemp` row).
* **G1 PASS** means the fastest complete boot reached the carousel in
  ≤ 45 s (the fastest *complete* boot decides; a slow boot beside a fast one is
  history, not a contradiction).
* **Every report states the honesty invariants** and `qemu_runs: 0`.

---

## 4. Offline tests (no QEMU)

```sh
python3 -m unittest tests.test_acceptance_aggregate -v     # 59 tests
```

Synthetic evidence trees in temp dirs, one per classification: all-PASS
(exit 0), host-focus-only HOME, guest-acked-but-uncounted HOME, self-contradicting
HOME file, double dispatch (`FAIL`), post-HOME crash (`FAIL`), missing/corrupt/
truncated/foreign summary and verdict files (`NOT-RUN`), legacy witness format
(not a PASS), tile never attempted (`NOT-RUN`), empty evidence root (exit 3),
`FAIL` (exit 1), bad root / unknown criterion (exit 2), `--max-age-days`,
`--verify-only` detecting changed and missing evidence, and the honesty
invariants in the written report.

---

## 5. Known limits (read before quoting a report)

1. **G6/G7 need a verdict file in the lane's schema** (`verdict` ∈
   `PASS/FAIL/NO-CLAIM/NOT-RUN`, plus `evidence` and `console`; a `PASS` must
   also have its accept marker in the cited console). Until the internet and
   settings lanes write one, those rows are `NOT-RUN` — by design: no schema,
   no claim.
2. **Discovery over old evidence is history-blind**: it reads whatever is under
   the roots. Pass the worktree roots of the current wave (or `--gN` pins) to
   judge the current wave.
3. **G4 PASS needs one run that both owns the service and opened the climate
   tile**: `climate_g4_readout` split `owned` (bus says
   `NameHasOwner=1` for `com.ovip.hmi.CLIMATE`) **and** that same dir's witness
   `summary.json` with `climate.open` **and** a climate frame that is not the
   carousel mirror (`climate_g4_readout.frame_rule`). The 2026-12-07 climate
   runs are all no-claim, so today's row is a no-claim with the split named.
4. **Evidence commit ids** come from `git log -1 -- <path>`; a run whose
   evidence is not committed has none and is labelled, never invented.
5. **G1 reflects the current owner directive** (`≤45 s` stage 1, `GOALS.md` §0
   G1/D0). The owner accepted ~46–47 s "for now" (board §3, 2026-12-06) while
   the stated goal stays unmet: the row is `FAIL` above 45 s until the goal or
   the budget explicitly moves. The budget is a constant (`BOOT_STAGE1_BUDGET`)
   so a re-scope is one line and one test.
6. The aggregator never decides "the screen looks right" — visual review of the
   saved PNGs is still required, exactly as `notes/W6-ACCEPTANCE.md` §2 says.
