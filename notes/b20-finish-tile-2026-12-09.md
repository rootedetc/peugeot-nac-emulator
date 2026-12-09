# B20: the finish dump exported the wrong tile's app log

**Date:** 2026-12-09 · **Branch:** `zeron/w5-b20-fix` · **Base:** `origin/main`
(`fcdc642d`) · **Safety:** `vehicle_tested=false`, `installable=false`. Offline
code fix only: no QEMU was started, no gate slot taken, no `prepare_rt`, no
firmware/NAND/eMMC/SWL bytes touched.

## Root cause (pinned)

`tools/six_tile_witness.py` on `origin/main`:

```
759:    def current():
760:        return SELECTED[st['idx']] if st['idx'] < total else None
...
771:            send_cmd('sh /tmp/nac/nac-evidence.sh finish ' + (current() or 'apps'))
776:            if console().count('SIX_DONE') <= dump_before:
777:                send_cmd('sh /tmp/nac/nac-evidence.sh finish '
778:                         + (current() or 'apps'))
```

`finish()` is reached from stage 1 with `tile = current() is None` (the
single-tile loop has already done `st['idx'] += 1`). The hardcoded `'apps'`
fallback then wins, and `emulator-rt/guest/nac-evidence.sh` `app_logs_block`
globs `/tmp/nac-tile-apps/apps.log` only. In the L4 drive run3b
(`zeron/w5-fu2-l4` @ `48d585e6`) the boot ran **drive**, so `drive.log` was
never streamed: the exported `app-log-export.txt` shows
`matches=0 globs=/tmp/nac-tile-apps/apps.log`, and the `CObcLogic::` grep 0
was **not** a negative (U2 undecided).

## Offline repro (no QEMU)

The run shape is one tile, then the loop advances past it:

```sh
SIX_EVIDENCE=/tmp/b20-repro-ev SIX_TILES=drive python3 - <<'EOF'
import sys; sys.path.insert(0, 'tools')
import six_tile_witness as SIX
SELECTED = ('drive',); st = {'idx': 1, 'app_log_tiles': ['drive']}; total = 1
def current(): return SELECTED[st['idx']] if st['idx'] < total else None
print('OLD:', 'sh /tmp/nac/nac-evidence.sh finish ' + (current() or 'apps'))
print('NEW:', SIX.app_log_dump_command('finish', SIX.app_log_tiles(st, env={})))
EOF
```

Before / after:

```
OLD: sh /tmp/nac/nac-evidence.sh finish apps
NEW: SIX_APP_LOG_TILES=drive sh /tmp/nac/nac-evidence.sh finish drive
```

No-tile / empty override:

```
SIX_APP_LOG_TILES='' sh /tmp/nac/nac-evidence.sh finish unknown
```

## Fix

- `tools/six_tile_witness.py`
  - `app_log_tiles(st, env)` (:519): `SIX_APP_LOG_TILE` (explicit override,
    wins even when empty) else the tile tracked in `st['app_log_tile']`;
    **no fallback tile**.
  - `app_log_dump_command(mode, tiles)` (:528): sends the exact list as the
    inline `SIX_APP_LOG_TILES=<csv>` plus a primary tile for the other dump
    sections (`unknown` when none) - the old `'apps'` fallback is gone.
  - stage 1 (:1256) records the tile it is working on; `finish()` (:814) uses
    the helper for the send and the one ack-based re-send.
  - `guest_logs_dump(..., tiles=())` (:568) takes the whole tile list and
    sends the same command shape in `logs` mode.
- `tools/g2_combined.py` (:467, :594): `G2Witness.tiles_run` holds every tile
  the boot ran (one today, appended for a future multi-tile g2) and the
  `logs` dump exports **all** of them, not one.
- `emulator-rt/guest/nac-evidence.sh` (`app_log_paths` :269,
  `app_logs_block` :296): paths come from `SIX_APP_LOG_TILES` (exact list,
  inline), or `SIX_APP_LOG_TILE` (override), or the tile arguments. Names are
  restricted to `[A-Za-z0-9_.-]`, so a knob never reads outside
  `/tmp/nac-tile-apps`. No tile ⇒ `SIX_APP_LOG_GROUP group=app matches=0
  globs=(none) reason=no-tile`; an invalid name ⇒ `group=app-invalid …
  reason=invalid-tile`. Never another tile's log.
- `tools/qemu_rt3.py` (:1563): `SIX_APP_LOG_TILE` added to the verbatim
  forward tuple (the `env_forwarding_audit.py` classification is pinned by
  `tests.test_guest_artifact_export`).
- `tools/guest_artifact_export.py` (:88-90, :316-322, :365-369): the group
  parser keeps the optional `reason=` field, so `guest-artifacts.json` records
  the absence explicitly (`groups.app = {matches: 0, globs: "(none)",
  reason: "no-tile", status: "absent"}`) instead of a silent nothing.

## Tests

```sh
python3 -m unittest tests.test_app_log_finish_tile        # 6 tests OK
python3 -m unittest tests.test_guest_artifact_export      # 55 tests OK
python3 -m unittest tests.test_g2_combined                # 73 tests OK
python3 -m unittest tests.test_b8_det_forwarding tests.test_profile_mock_det \
    tests.test_env_forwarding_audit tests.test_b8_provider_evidence \
    tests.test_home_trace tests.test_tile_apps_luc_gate tests.test_lane_env_filters
# 125 tests OK
python3 -m unittest tests.test_nav_strace_prep tests.test_climate_entry_budget
# 45 tests, 2 failures - the documented pre-existing ones, unrelated:
#   test_nav_strace_prep.test_launcher_preload_is_gated_and_reaches_both_engines
#   test_climate_entry_budget.EntryLineBudget.test_r3_switch_rides_the_inline_line
```

One more pre-existing failure was observed and is **not** from this change:
`tests.test_phone_forwarding_chain.PreflightTest.test_witness_stops_at_preflight_when_knobs_are_missing`
asserts the literal `'phone-knob-missing')` in `six_tile_witness.py`, which is
already absent on unmodified `origin/main` (checked with `git show`), so it
fails on main too. `tests.test_nav_run3_prep.MutexOffsetTest` cannot run in this
fresh worktree (no read-only firmware symlink; environmental, unrelated).

New coverage: single-tile drive finish targets `drive.log` (not `apps`); no
tile is an explicit empty list; override wins, including an empty override;
multi-tile export writes each tile's log; invalid names are recorded and not
read; the g2 logs dump sends the whole tile list.

## L4 rerun line

Rebuild first (the guest script is packed into the image), then the card line
with `$SLOT` and the post-B8 switch `NAC_PROFILE_DET=1` (L4 does not judge
HOME, so no SSW chain):

```sh
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
cd <lane-wt> && EV=/tmp/w5/drive-r3-$SLOT && mkdir -p "$EV" && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$SLOT NAC_RT_STREAM_PARK=0 NAC_RT_MEM=1G NAC_RT_SMP=1 NAC_RT_TCG_THREAD=multi NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=1 NAC_RT_CRASH_PRELOAD=1 NAC_RT_STATUSLINE_FORCE=0 NAC_MASTER_OWN_WAIT_SECS=180 NAC_RT_APP_SERVICES=1 NAC_RT_FAKE_UNITS=1 NAC_RT_SEED_RCT=1 NAC_RT_SEED_RCT_FACTORY=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_FIXTURE_APPS=ovip-sys-veh-drive-app NAC_RT_DLT=1 NAC_RT_VEHICLE_KIND=ice NAC_RT_EV_ENABLED=0 NAC_MOCK_VEHICLE_POWERTRAIN=ice NAC_MOCK_VEHICLE_DEFAULT=1 NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_SIGNALS='368=252.33,404=0,755=110.214.6,812=124.1,813=0,752=30,487=62,473=1,346=0.0,744=0,806=68.0,807=72.0,808=65.0,809=45.0,810=52.0,811=38.0,818=50.0' SIX_TILES=drive SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 SIX_APP_WAIT=300 SIX_HOME_WAIT=45 SIX_DEADLINE=1800 SIX_DUMP_WAIT=120 SIX_DUMP_RETRY_WAIT=60 SIX_EVIDENCE="$EV" NAC_PROFILE_DET=1 sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

Read after the run (never a claim before this; accept only with
`app-logs/drive.log` captured and sha-verified):

```sh
grep -ac 'CObcLogic::' "$EV/app-logs/drive.log"
grep -a  'CObcLogic::' "$EV/app-logs/drive.log" | head -40
python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(json.dumps(d["app_logs"], indent=2))' "$EV/guest-artifacts.json"
python3 tools/drive_content_readout.py --evidence "$EV"
# CObcLogic:: > 0 -> STATE_OBC_PRESENT is the gate; 0 WITH drive.log captured
# -> never called; no drive.log or a group matches=0 -> still undecided.
```

## Limits

- A log proves what the shipped process printed, not that the UI accepted it.
- The finish dump is bounded by `SIX_DUMP_WAIT`/`SIX_DUMP_RETRY_WAIT`; a cut
  dump is `truncated`, never an absent log. The app-log cap stays 4 MiB/file,
  tail-preserving.
- `SIX_APP_LOG_TILES` is an inline argument of the dump command, not a lane
  knob; only `SIX_APP_LOG_TILE` is forwarded by `qemu_rt3.py`.
- `climate_witness.py` still does not call the B13 collector (known gap).
