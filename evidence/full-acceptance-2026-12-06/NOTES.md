# Full-acceptance aggregation — offline evidence, 2026-12-06

**Pass type:** offline only. No QEMU was started, no gate slot or lock was
taken, no guest/build/firmware step ran. `vehicle_tested=false`,
`installable=false`, `installability_verified=false`. Nothing here is a
runtime pass or a six-tile claim.

This evidence accompanies `tools/full_acceptance.py`, the independent
machine-checkable gate for the six tile journeys (G2/D2/D3/D9). It is the
reconciliation layer over the current `tools/six_tile_witness.py` and
`tools/full_os_witness.py` evidence: it does not trust the witness's
`pass`/`open`/`home` booleans and re-derives each verdict from the raw
artifacts.

## What the gate requires per tile

One fresh run per tile, with exactly one tile per `summary.json`:

1. Raw console (`console-final-end.log`) has the tile router and app-launch
   markers, and the tile's own `SIX_LOG_<tile>` block has
   `NAC_RT_BRIDGE_LOADED`, `NAC_RT_GLDIAG swap#`, and
   `NAC_RT_STREAM_CONNECTED=`; `NAC_RT_CAPTURE_SKIP` and app-death markers
   fail.
2. The open frame artifact is inside the run directory, is 1920x720, hashes
   to the summary's raw-RGB SHA-256, and the center band between the stock
   320 px sidebars has at least the tile's independent threshold. A black app
   cannot pass on live sidebar pixels.
3. HOME is the counted stock command: a `NAC_TILE_HOME_CMD sent=1 command=32`
   acknowledgement between the raw `SIX_HMI_BASE_COUNT` and the final
   `SIX_HMI_HOME_COUNT`, with `count > baseline`. The summary's recorded
   baseline/count must equal the raw console values.
4. The HOME frame is a real 1920x720 `hmi` frame inside the run directory,
   hashes to the summary, differs from the open frame, and was captured after
   it (sequence). It must show non-black shell bands and carousel center.
5. No emulator-drawn page, no `NAC_RT_COMBINED_EXIT=139/134`, no
   RCU-stall/no-claim tag, and the six run directories are distinct; each HOME
   frame differs from its own open frame.

Missing evidence is FAIL, never skipped. A grouped `summary.json` covering
more than one tile is refused: the supported reliable path is one boot per
tile, as produced by `full_os_witness.py --tiles ...`.

## Exact commands

Run the six tiles (runtime; not run in this offline pass; gate slot required):

```sh
sh tools/qemu_gate.sh env \
  NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
  python3 tools/full_os_witness.py \
    --tiles media,phone,settings,drive,nav,apps \
    --evidence "$PWD/evidence/full-acceptance-2026-12-06/run1" \
    --app-wait 180
```

Then run the independent offline gate over that evidence root:

```sh
python3 tools/full_acceptance.py --root \
  "$PWD/evidence/full-acceptance-2026-12-06/run1"
# exit 0 only when all six rows PASS; report:
#   evidence/full-acceptance-2026-12-06/run1/full_acceptance_report.json
```

The same gate can be pointed at six explicit per-tile runs:

```sh
python3 tools/full_acceptance.py \
  --run media="$PWD/evidence/run1/media" \
  --run phone="$PWD/evidence/run1/phone" \
  --run settings="$PWD/evidence/run1/settings" \
  --run drive="$PWD/evidence/run1/drive" \
  --run nav="$PWD/evidence/run1/nav" \
  --run apps="$PWD/evidence/run1/apps" \
  --json "$PWD/evidence/run1/full_acceptance_report.json"
```

Offline checks in this pass:

| Check | Result | Log |
|---|---|---|
| `python3 tools/full_acceptance.py --self-test` | PASS, 29 synthetic checks, 0 QEMU | `self-test.log` |
| `python3 -m unittest tests.test_full_acceptance -v` | OK, 18 tests | `unittest-full-acceptance.log` |
| `python3 -m unittest tests.test_fidelity_harness tests.test_full_acceptance tests.test_no_fake_ui tests.test_screen_audit -v` | OK, 66 tests; audit in sync 505 rows | `unittest-reconciliation.log` |
| `python3 -m unittest tests.test_home_trace tests.test_nav_acceptance tests.test_qemu_slots tests.test_tile_apps_luc_gate -v` | OK, 101 tests (HOME/count and witness wiring) | `unittest-witness.log` |
| `python3 tools/full_os_witness.py --self-test` | PASS, 21 checks (merged branch harness) | `full-os-self-test.log` |
| Real historical negative: `--run apps=evidence/apps-2026-11-28/apps-m21b` | RC=1, fail closed | `real-apps-m21b.log`, `real-apps-m21b-report.json` |
| Historical six audit: r25/r32/guard-settings/guard-drive/apps-m21b (nav absent) | RC=1, **0/6 PASS**; old summaries lack the current provenance/HOME count and Apps' HOME is rejected | `historical-six.log`, `historical-six-report.json` |

The real negative is the 2026-11-29 Apps HOME run (`host-focus-only
(rejected)`, `SIX_HMI_BASE_COUNT=1` -> `SIX_HMI_HOME_COUNT=1`, HMI exit 139).
The gate fails it on the missing guest HOME, the missing HOME frame and the
zero counted delta — the same fail-closed result the board records.

The historical four open frames are not rejected by an arbitrary new threshold:
the independent center-band count exactly reproduces their old app-stream
`pixels` (media 10,712; phone 11,904; settings 33,786; drive 22,428). They fail
because their summaries predate the frame/bridge/HOME provenance fields, and
because their HOME was host-focus-only — exactly the stale claims the board
says must be re-proven.

## Honest limitations

- No six-tile runtime evidence exists in this worktree; the gate's green path
  is proven only against synthetic fixtures in the self-test/tests.
- The gate checks the six tile journeys, not the full 18-row
  `tools/full_os_witness.py --matrix` list. Matrix rows remain as reported by
  that harness.
- The aggregator verifies artifact hashes and per-band pixels; it does not
  semantically classify the shipped screen content. Visual review of each
  accepted PNG is still required before calling a screen correct.
- The live HOME crash instrumentation (`nac-home-cmd.sh`,
  `emulator-rt/guest-src/nac_home_trace.c`, `NAC_RT_CRASH_PRELOAD`) was not
  modified.
