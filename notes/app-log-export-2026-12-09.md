# Full per-tile app log export through the B13 channel (B19)

**Date:** 2026-12-09 · **Branch:** `zeron/w5-b19-fix` · **Base:** `origin/main`
(`3ba3a57f`) · **Commit:** `53851809` (code + tests) · this note is a second
commit.

**Safety:** `vehicle_tested=false`, `installable=false`. Offline plumbing
only: no QEMU was started, no gate slot taken, no `prepare_rt`, no firmware/
NAND/eMMC/SWL bytes touched. The guest script is a read-only exporter.

## Why (B19)

The B13 export (`notes/log-export-2026-12-09.md`) carried only the three mock
logs. Several lanes were blocked because the **full app log** was not
available and the console only carries a 60-line window:

| lane | needs |
|---|---|
| L4 drive run3 | `/tmp/nac-tile-apps/drive.log`, grep `CObcLogic::` while the app is alive (never-called vs not-captured was undecided) |
| L5 settings B9 | the shipped Settings process's own `pclInitLibrary => Application: ovip-sys-hmi-settings` line + RCT declaration |
| nav run5-wd / fallback | the nav and D-Bus watch logs (`/tmp/nac-nav-*.log`, `/tmp/nac-dbus-watch.log`) |

## What is exported, where

`emulator-rt/guest/nac-evidence.sh` `app_logs_block <tile>` runs at the end of
the six-tile `finish` dump and of the g2 `logs` mode. It emits
`SIX_APP_LOG_GROUP` / `SIX_APP_LOG_SOURCE` lines and framed exports for:

| group | guest sources |
|---|---|
| `app` | `/tmp/nac-tile-apps/<tile>.log` (the current tile) |
| `hmi` | `/tmp/nac-hmi-*.log` + `/tmp/nac-combined-hmi.log` |
| `nav` | `/tmp/nac-nav-*.log` + `/tmp/nac-tile-apps/navkit.log` |
| `watch` | `/tmp/nac-dbus-watch.log` |

The host (`tools/guest_artifact_export.py: export_app_logs()`, called from
`six_tile_witness.finish()` and `g2_combined.G2Witness.finish()`) writes:

* `<evidence>/app-logs/<name>` - only for a **verified** frame. `<name>` is the
  guest basename (a duplicate basename in one dump gets a `-2`, `-3` suffix;
  the source path is always recorded).
* `<evidence>/guest-artifacts.json` - `app_logs`:
  * `cap_bytes` - the per-file cap actually applied;
  * `files.<name>` - `exported` (`bytes`, `file_bytes`, `truncated`, `sha256`,
    `source`, `path`), or one of `absent`, `no-data`, `truncated`,
    `hash-mismatch`, `size-mismatch`, `missing-chunk`, `corrupt-chunk`,
    `too-large`, `bad-frame`, `error`;
  * `groups.<group>` - `matches`, `globs` and `status=absent` when the glob
    matched nothing (recorded, never an invented file name);
  * `status=no-data` when the console carries no app-log declaration at all.
* `app_log_max_bytes` at the manifest top level. `guest_logs`,
  `media_db`/`media-db.json`, `profile_stub`, `log_max_bytes`,
  `vehicle_tested=false`, `installable=false` are unchanged.

`six_tile_witness.collect_guest_artifacts()` prints the `app_logs` record in
its `SIX GUEST_ARTIFACTS` line, and the g2 report carries it under
`evidence.guest_artifacts.app_logs`.

## Caps and truncation semantics

* **Mock logs:** unchanged, 1 MiB (`SIX_GUEST_LOG_MAX`, host `LOG_MAX`).
* **App logs:** 4 MiB per file (`SIX_APP_LOG_MAX` guest-side default
  4194304; host `APP_LOG_MAX = APP_LOG_HARD_MAX = 4194304`). The cap is
  guest-side and not forwarded in this change; it is a default, not a lane
  knob.
* Over the cap the **tail** is sent (`truncated=1`): the newest lines matter
  for a finish-time readout. The frame declares `file_bytes` (original size),
  `export_bytes` (what was sent) and the `sha256` of the **exported** bytes;
  the host re-checks all of them and refuses the file on any mismatch.
* One consistent snapshot: the guest copies the tail to a guest tmp file
  once, then hashes and streams **that copy**, so a live writer cannot make
  the declared hash disagree with the data (the previous two-read version
  could fail exactly when the app was still alive). `file_bytes` is the size
  observed at export time; it is clamped to `>= export_bytes` and
  `truncated` is exactly `file_bytes > export_bytes` - the host's invariant
  is never violated by a racing writer.
* A partial frame never creates a file. Missing files are recorded absent;
  nothing is fabricated or padded.

## What did NOT change

* The 60-line `SIX_LOG_<tile>` console blocks (`timeout` mode) and every
  other evidence section are untouched - they are console summaries, not the
  export.
* The mock-log export, Media DB transport and `SIX_PROFILE_STUB` summary.

## Tests

`tests/test_guest_artifact_export.py`, new coverage:

* host: app-log present round-trip with `source` + sha256, absent group
  recorded (no file), over-cap refusal, capped-tail truncation
  (`truncated=true`, original `file_bytes`, sha256 of the tail), hash
  mismatch, no-data, and the `guest-artifacts.json` fields;
* guest: `app_log_group` executed on the host through the busybox shim -
  present file framed and round-tripped, absent group `matches=0`, 4 KiB cap
  keeps the tail of a 10 KiB file.

Results in this worktree:

```sh
python3 -m unittest tests.test_guest_artifact_export
# 46 tests OK
python3 -m unittest tests.test_guest_artifact_export tests.test_b8_det_forwarding \
    tests.test_profile_mock_det tests.test_g2_combined tests.test_media_db_transport
# 187 tests OK
python3 -m unittest tests.test_nav_strace_prep tests.test_climate_entry_budget
# 45 tests, 2 failures - both documented pre-existing, unrelated:
#   test_nav_strace_prep.test_launcher_preload_is_gated_and_reaches_both_engines
#   test_climate_entry_budget.EntryLineBudget.test_r3_switch_rides_the_inline_line
```

No QEMU ran; the guest-side paths are exercised on the host through the
busybox shim.

## Rerun lines

The app-log export needs **no new env** - it rides the existing finish dump.
The dump is bigger now, so the wait knobs are raised where shown (they only
bound how long the witness waits for `SIX_DONE`; a cut dump is recorded as
`truncated`, never faked).

L4 drive run3 (`$SLOT` = gate slot, `<lane-wt>` = worktree built from this
branch/main with a `prepare_rt` image; sensor fixture unchanged from run2):

```sh
cd <lane-wt> && EV=/tmp/w5/drive-r3-$SLOT && mkdir -p "$EV" && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$SLOT NAC_RT_STREAM_PARK=0 NAC_RT_MEM=1G NAC_RT_SMP=1 NAC_RT_TCG_THREAD=multi NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=1 NAC_RT_CRASH_PRELOAD=1 NAC_RT_STATUSLINE_FORCE=0 NAC_MASTER_OWN_WAIT_SECS=180 NAC_RT_APP_SERVICES=1 NAC_RT_FAKE_UNITS=1 NAC_RT_SEED_RCT=1 NAC_RT_SEED_RCT_FACTORY=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_FIXTURE_APPS=ovip-sys-veh-drive-app NAC_RT_DLT=1 NAC_RT_VEHICLE_KIND=ice NAC_RT_EV_ENABLED=0 NAC_MOCK_VEHICLE_POWERTRAIN=ice NAC_MOCK_VEHICLE_DEFAULT=1 NAC_MOCK_VEHICLE_LOG_SENDS=1 'NAC_MOCK_VEHICLE_SIGNALS=368=252.33,404=0,755=110.214.6,812=124.1,813=0,752=30,487=62,473=1,346=0.0,744=0,806=68.0,807=72.0,808=65.0,809=45.0,810=52.0,811=38.0,818=50.0' SIX_TILES=drive SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 SIX_APP_WAIT=300 SIX_HOME_WAIT=45 SIX_DEADLINE=1800 SIX_DUMP_WAIT=120 SIX_DUMP_RETRY_WAIT=60 SIX_EVIDENCE="$EV" sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

Read after the run (never a claim before this):

```sh
grep -ac 'CObcLogic::' "$EV/app-logs/drive.log"
grep -a  'CObcLogic::' "$EV/app-logs/drive.log" | head -40
grep -ac 'requestShow name=DRIVE_3515SkinLogic' "$EV/app-logs/nac-combined-hmi.log" "$EV/app-logs/nac-hmi-master.log"
python3 tools/drive_content_readout.py --evidence "$EV"
python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(json.dumps(d["app_logs"], indent=2))' "$EV/guest-artifacts.json"
# accept (card §L4): all CObcLogic:: counts 0 WITH the app log captured
#   => U2 decided the other way (never called), go to §5-B of the run note;
#   obc_notify>0 / obc_gate>0 => STATE_OBC_PRESENT is the gate (§5-A).
```

L5 settings B9 (self-gated `screen_tour_witness.py` - do **not** wrap it in
`qemu_gate.sh` again):

```sh
cd <lane-wt> && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$SLOT NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_APP_SERVICES=1 NAC_RT_SEED_RCT=1 NAC_RT_SEED_RCT_FACTORY=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_PROFILE_NAMES=1 python3 -u tools/screen_tour_witness.py --run --screen SETTINGS_0014SkinLogic.qml --evidence /tmp/w5/set-b9-$SLOT
python3 tools/settings_b9_witness.py --evidence /tmp/w5/set-b9-$SLOT --out /tmp/w5/set-b9-$SLOT/b9.json
```

Read the shipped Settings identity / RCT declaration from the exported logs
(the console window used to hide them):

```sh
grep -a 'pclInitLibrary => Application:' /tmp/w5/set-b9-$SLOT/app-logs/*.log
grep -a 'NAC_B9_CONTRACT_RCT\|NAC_PCL_FIXTURE_RCT_UNIT\|ERG_OVIP_PROFILE_NAME' /tmp/w5/set-b9-$SLOT/app-logs/*.log
# accept (card §L5): the app's own pclInitLibrary line names
# ovip-sys-hmi-settings, the RCT contract line names the B9 fixture, and
# SIX_SETTINGS_B9 {"status": "PASS", ...} from the checker.
```

## Limits / no-claim

* A log proves what the shipped process **printed**, not that the UI accepted
  the state; the tile verdict still comes from the frame + counted HOME.
* The export is a finish-time snapshot: a file bigger than 4 MiB keeps only
  its last 4 MiB (`truncated=1`). If the finish dump is cut by the wait, the
  frame is recorded `truncated` and no file is written - raise
  `SIX_DUMP_WAIT`/`SIX_DUMP_RETRY_WAIT` (six-tile) or
  `SIX_LOGS_WAIT`/`SIX_LOGS_RETRY_WAIT` (g2) and rerun; never treat a cut dump
  as an absent log.
* `SIX_APP_LOG_MAX` is a guest-side default, not forwarded by `qemu_rt3.py`
  in this change.
* `climate_witness.py` still does not call the B13 collector (known gap, out
  of scope here).
