# L5 settings B9 rerun (repaired tour route + B19 app logs) — 2026-12-09

**Lane:** `zeron/w5-fu2-l5` · **Worktree:** `/private/tmp/nac-w5/fu2-l5`
(from `origin/main` `f04bdbd2`) · **Slot:** 8 · **Run:** `/tmp/w5/set-b9-8`
· **Evidence:** `evidence/wave5-settings-b9b-2026-12-09/`

**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. This is one gated emulator run; nothing here is
a car claim.

## Verdict: NO-CLAIM

The route graph is repaired and was loaded (`route.json` =
`SETTINGS_0003 → SETTINGS_0006 → SETTINGS_0014`), but **no hop was exercised**:
the tour's step 0 (tile-root capture of `SETTINGS_0003`) hit its 25 s deadline
before any click was queued, so `SETTINGS_0006`/`SETTINGS_0014` were never
requested (`requestShow SETTINGS_0003` ×13, `0006` ×0, `0014` ×0).

## Run facts

- **Build:** `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` in the lane
  worktree; image `emulator-rt/images/rt.cpio.gz` sha256
  `88e6ef9961118c93e55ee586fe6703754fb4257cb56d258d029677bb44382323`.
- **Line:** the `notes/settings-tour-route-fix-2026-12-09.md` §7 rerun line with
  `$SLOT=8`, prefixed with `NAC_PROFILE_DET=1` and the SSW chain
  (`NAC_HOME_SSW=1,0x24,5 NAC_HOME_SSW_AUTO=0 NAC_HOME_VUC=1
  NAC_HOME_FILTER_LOG=1 NAC_HOME_EMIT=0`). Self-gated
  `screen_tour_witness.py`; no second `qemu_gate.sh` wrapper.
- **B8:** master owned (`owned=1 wait=8s attempt=1`), det arm live
  (`det=1 single_client=1`, 4 anchored notify pairs, `REGISTER
  order=before_notify`). No master-guard stall.
- **SSW:** env forwarded and confirmed in-guest
  (`NAC_DIAG_EXPORT_OK_NAC_HOME_SSW=1,0x24,5`, `_AUTO=0`, `_VUC=1`).
  Registration/filter lines are not observable in this lane because
  `NAC_HOME_TRACE` is only set by `SIX_HOME_TRACE=1`, which the card line does
  not set.

## B9 checker (`b9.json`, `SIX_SETTINGS_B9`)

`status=NO_CLAIM`, reasons:

1. `shipped Settings identity: missing 'pclInitLibrary => Application: ovip-sys-hmi-settings'`
   — `NAC_RT_DLT=1` was exported (`NAC_DIAG_EXPORT_OK_NAC_RT_DLT=1`) but
   `app-logs/nac-hmi-dlt.log` is 0 bytes and no log in the evidence carries the
   line.
2. `summary says the Settings tile did not open` — the witness's `open` flag is
   false although a real 1920x720 Settings frame was captured (33,786 px,
   sha256 `4f57bea8…93f6c`): `bridge_loaded`/`gl_swap` were not in the 60-line
   window read at verdict time. Witness-window artifact, not an absent app.
3. `profile-name row label empty (ink=0, text_px=0)` with the status-row
   positive control passing (ink=1734, text_px=1392) — the primary panel is
   up, the name row is blank: active profile is Common (the active-profile
   persistence key is still undecoded), or the name was not read.

Markers that DID pass: `NAC_PCL_FIXTURE_RCT_UNIT unit=ovip-sys-hmi-settings
rows=3 responsible=ovip-sys-hmi-settings proof=sha256-eq-source
sha256=af121277…` and the exact 3-key write/read-backs (`Demo`/`Profile 2`/
`Profile 3`, `ok=3 fail=0`).

## HOME

Fail-closed: `show_delta=0` (`base=1 after=1`). The injector dispatch was sent
and acked (`sent=1 command=36 reply=ok`, `inject_count=1`) but the master log
shows `master_injects=0` and the carousel count did not move; `vuc`/`missing`
fields are empty. The stock `0x20` path was not available
(`HOME command ok=False`). Unlike the wave-5b settings PASS, no
`filter_ret cmd=5 flag=1 ret=1` line exists in this run.

## B19 app logs

The B13/B19 channel worked (`app-logs/` written, `guest-artifacts.json`
manifest with per-file sha256): `hmi` group 15 files and `watch` 1 file
exported. The `app` group globbed `/tmp/nac-tile-apps/apps.log` (matches 0)
because the finish dump ran under the default tile `apps` after the tour
aborted — so the Settings app's own log was not exported. Consequence: the
`pclInitLibrary => Application:` / `NAC_PCL_FIXTURE_RCT_UNIT` /
`ERG_OVIP_PROFILE_NAME` greps over `app-logs/*.log` are all empty; the RCT and
seed markers are visible in the console only.

## Why the tour did not advance (labelled inference)

The console shows `TOUR_LOG_<ns>` request/`_END` round trips completing with an
**empty body** about every 2 s for ~18 s: the `tail -n +1
/tmp/nac-tile-apps/settings.log | grep …` window carried no
`NAC_HMI_TRACE requestShow` lines (those live in `/tmp/nac-combined-hmi.log`).
`screen_tour_witness.poll_log()` re-issues a new token every 2 s while a round
trip is outstanding, so on a slow guest no block is ever matched to the
current token and `last_error` stays unset → the 25 s deadline reports
`not attempted: timeout or app lost focus`. Both the empty log source and the
token race are harness-side; neither is a Settings-app failure.

## Next discriminator

1. Active-profile calibration leg (the B9 no-claim): one gated run that clicks
   a profile entry in `SETTINGS_0003`'s bottom row, records the resulting
   `requestShow`, and writes the reviewed row with that evidence; the checker
   already reports `label_empty` so the run is actionable.
2. Tour harness (route leg): point the tour log window at the stream's real
   trace source (or tail both tile + combined HMI logs) and do not re-request
   `TOUR_LOG` while a poll is outstanding, then rerun the same card line.
3. Shipped identity: export the Settings app's DLT/stdout log (the finish tile
   must be `settings`, not the default `apps`) so `pclInitLibrary =>
   Application: ovip-sys-hmi-settings` can appear.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
