# Guest log / Media DB export at witness finish (B13)

**Date:** 2026-12-09 · **Branch:** `zeron/w5-log-export` · **Base:** `origin/main`
(`468ff065`) · **Commits:** `049fd987` (code + tests), `b61af994` (non-ok END
check + this note), `eeef7a40` (logs last in the finish dump).

**Safety:** `vehicle_tested=false`, `installable=false`. Offline plumbing only:
no QEMU was started, no gate slot taken, no `prepare_rt`, no firmware/NAND/
eMMC/SWL bytes touched. The guest scripts are read-only exporters.

## Why (B13)

The 2026-12-09 content lanes found accept markers that are unreachable from the
serial console because the guest logs that carry them are never exported:

| guest file | markers the lanes need |
|---|---|
| `/tmp/nac-phone-mock.log` | `NAC_PHONE_MOCK_SET_ACTIVATION`, `NAC_PHONE_MOCK_CALL/REPLY` |
| `/tmp/nac-wifi-mock.log` | `NAC_WIFI_MOCK_CALL/REPLY` |
| `/tmp/nac-profile-mock.log` | `NAC_PROFILE_MOCK_READY`, `REGISTER`, `NOTIFY` (the `NAC_PROFILE_DET=1` edges) |
| `/var/lib/mms/<uuid>.db` | `class=0x100` row count for the stock-writer lane |

`SIX_EVIDENCE` is a HOST path; the guest cannot write into it. The only
guest→host channel in this lane is the serial console, so every artifact rides
it framed and the host reassembles it.

## What is exported, where

At finish (six-tile `finish` dump and the new short `logs` mode for g2):

* `nac-evidence.sh` streams each guest log as framed base64 (see below).
* The host (`tools/guest_artifact_export.py`, called from
  `six_tile_witness.finish()` and `g2_combined.G2Witness.finish()`) writes:
  * `<evidence>/guest-logs/<name>` only for a **verified** frame;
  * `<evidence>/guest-artifacts.json` - manifest with every expected log:
    `exported` (bytes/file_bytes/truncated/sha256/path), `absent`,
    `no-data`, `truncated`, `hash-mismatch`, `missing-chunk`, `too-large`, …
  * `<evidence>/media-db/<uuid>.db` + `<evidence>/media-db.json` when the
    Media DB frame is present (or `NAC_TILE_MEDIA_DB_EXPORT=1`): transport
    verdict, sha256, bytes, host row count `rows_class_0x100`, the guest's own
    `NAC_MMS_INDEX_ROWS` when it printed one, and `rows_agree`.
* The `SIX_PROFILE_STUB` summary is in the console dump and, parsed, in
  `guest-artifacts.json` under `profile_stub`.

The g2 witness writes its console copy in `write_report()` after the dump, so
`console-<tag>.log` contains the exported frames; the six-tile witness keeps
`console-<tag>.log` / `console-<tag>-end.log` as before.

## Frame format and size caps

Guest (`guest_log_export` in `emulator-rt/guest/nac-evidence.sh`):

```text
SIX_GUEST_LOG_BEGIN name=<n> file_bytes=<n> export_bytes=<n> truncated=<0|1> sha256=<hex>
SIX_GUEST_LOG_DATA name=<n> seq=<4d> <base64, 512 raw bytes per record>
SIX_GUEST_LOG_END name=<n> status=ok
SIX_GUEST_LOG_ABSENT name=<n> path=<p>          # file missing: no file is created
SIX_GUEST_LOG_ERROR name=<n> reason=<token>     # read/hash failure: no data
```

* **Cap: 1 MiB per log** (`SIX_GUEST_LOG_MAX`, guest-side default 1048576).
  Over the cap the **tail** is sent (`truncated=1`), because the newest lines
  carry the finish-time edges. The host enforces the same 1 MiB hard cap and
  refuses a larger declared export.
* `sha256` is over the **exported** bytes; `file_bytes` is the original size.
  The host writes a file only when the frame is complete, the chunk sequence is
  contiguous, `export_bytes` matches the decoded length, `truncated` matches
  `file_bytes > export_bytes`, and the sha256 matches. A later truncated
  attempt wins over an earlier complete one (newest truth, same rule as the
  Media transport).
* Media DB: unchanged existing transport
  (`emulator-rt/guest/nac-media-db-export.sh` + `tools/media_db_transport.py`),
  default cap 1 MiB (`NAC_TILE_MEDIA_DB_EXPORT_MAX`), hard max 8 MiB. The host
  copy is written only after per-chunk digest, total size/sha256 and
  `PRAGMA quick_check` pass.

## Stub summary (g2 lanes)

`SIX_PROFILE_STUB_COUNT` now also carries the det-stub arm/edge totals (exact
counts over the whole log, not a window):

```text
SIX_PROFILE_STUB_COUNT ready=<n> det_ready=<n> edges=<n> register_all=<n> notify_all=<n>
SIX_PROFILE_STUB_COUNT register=<n> det_register=<n> skipped=<n> promote=<n>
SIX_PROFILE_STUB_COUNT notify_op1=<n> notify_op2=<n> det_notify_op1=<n> det_notify_op2=<n>
```

`READY det=1 single_client=1` is the stub's own arm-live line (the launcher's
`NAC_RT_PROFILE_MOCK_DET det=1 single_client=1` stays in the master log).
An absent log prints `SIX_PROFILE_STUB_LOG present=0` and zero counts - never
a guessed owner identity.

## Knobs

* `NAC_TILE_MEDIA_DB_EXPORT`, `NAC_TILE_MMS_INDEX_WAIT` **already exist** and
  are **already forwarded verbatim** to the guest - `tools/env_forwarding_audit.py`
  says `forwarded:verbatim ... diag-preamble` for both (plus `_EXPORT_MAX`,
  `_EXPORT_COPIES`, `_CHUNK`). No qemu_rt3 change was needed. The launcher
  reads the wait at `emulator-rt/guest/nac-tile-apps.sh` (`NAC_TILE_MMS_INDEX_WAIT`,
  default 90 s) and gates the DB transport on `NAC_TILE_MEDIA_DB_EXPORT=1`
  (default off).
* `NAC_MMS_INDEX_ROWS` is emitted by the launcher after `NAC_MMS_INDEX_DONE`:
  `rows=<n> class=0x100 source=db` when guest `sqlite3` answers,
  `rows=no-data class=0x100 source=no-sqlite3 bytes=<n>` when it is absent,
  `rows=no-data ... source=sqlite3-failed` when the read-only query fails.
  It never prints `rows=0` for "not measured".
* Timing knobs (host): `SIX_LOGS_WAIT` (20 s) / `SIX_LOGS_RETRY_WAIT` (10 s)
  bound the g2 log round-trip; `SIX_GUEST_LOG_MAX` is guest-side only.

## Tests

`tests/test_guest_artifact_export.py` (34 tests): present/absent/no-data,
capped tail, truncated-flag mismatch, hash mismatch, missing/corrupted chunk,
incomplete and later-truncated frames, interleaved noise, empty file, hard-cap
refusal, guest error line; Media DB verified copy + host rows + guest-row
agreement/disagreement + refused frame; stub-summary counting
(READY/REGISTER/NOTIFY/SKIPPED/PROMOTE); the real guest shell function on the
host via a busybox shim (small file, capped tail, absent); wiring of finish/
logs mode, g2 finish, and env forwarding.

Commands and results in this worktree:

```sh
python3 -m unittest tests.test_guest_artifact_export                        # 34 OK
python3 -m unittest tests.test_guest_artifact_export tests.test_b8_det_forwarding \
    tests.test_profile_mock_det tests.test_media_db_transport tests.test_g2_combined \
    tests.test_media_stockwriter tests.test_home_witness tests.test_home_witness_wiring
#                                                                           # 321 OK (9 skipped)
python3 -m unittest discover -s tests
# 2033 tests, 7 failures + 21 errors, 70 skipped, 2 expected failures
```

The `discover` failures/errors are all outside this change (the fresh worktree
has no `firmware/` tree, so `test_mms_provider_contract`,
`test_nav_fdt_fixture`, `test_navcore_mock_spec`, `test_pcl_fixture_spec`,
`test_instant_boot`, `test_master_gate_probe`, `test_nav_run3_prep` cannot read
their shipped inputs), plus the documented pre-existing
`tests.test_nav_strace_prep.test_launcher_preload_is_gated_and_reaches_both_engines`
(`NAC_RT_TILE_DIAG_WRITE` not in `hmi-start.sh`; the shared diag-env writer
block changed the text it greps for) and `test_statusline_datetimedisp`'s seed
contract. This branch does not touch `hmi-start.sh` or any of those inputs.

## Rerun lines for the blocked lanes

L3 stock-writer r2 (adds `NAC_TILE_MEDIA_DB_EXPORT=1`, raises the wait to 300;
`$SLOT` is the gate slot, `<lane-wt>` a worktree built from this branch/main
with a `prepare_rt` image):

```sh
cd <lane-wt> && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$SLOT NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_AFW_NATIVE=1 NAC_RT_AEC_DEBUG=0 NAC_MASTER_OWN_WAIT_SECS=180 NAC_RT_STATUSLINE_FORCE=0 NAC_TILE_MMS_INDEX=1 NAC_TILE_MMS_INDEX_UUID=jukebox NAC_TILE_MMS_INDEX_WAIT=300 NAC_TILE_MEDIA_DB_EXPORT=1 NAC_TILE_MEDIA_CAS=1 NAC_TILE_STAT_SPY=1 NAC_RT_DBUS_TRACE=1 SIX_TILES=media SIX_BOOT_RETRIES=0 SIX_DEADLINE=1500 SIX_STALL=600 SIX_EVIDENCE=/tmp/w5/msw-r2-$SLOT sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

Read after the run (never a claim before this):

```sh
python3 tools/media_stockwriter_readout.py \
    --console /tmp/w5/msw-r2-$SLOT/console-*-end.log \
    --db /tmp/w5/msw-r2-$SLOT/media-db/jukebox.db
# and: /tmp/w5/msw-r2-$SLOT/media-db.json, guest-artifacts.json
# accept: NAC_MMS_INDEX_ROWS rows=<n> class=0x100 source=db (n >= 3) and
#         media_db.rows_class_0x100 == guest_rows.rows, verdict rows-written
```

L2 phone run15 (same card, with the zsh quoting defect fixed: only the VALUE of
`NAC_TILE_PHONE_KEYS` is quoted; the log is now exported automatically):

```sh
cd <lane-wt> && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$SLOT NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_AFW_NATIVE=1 NAC_MASTER_OWN_WAIT_SECS=180 NAC_RT_AEC_DEBUG=0 NAC_TILE_PHONE_MODE=paired NAC_TILE_PHONE_KEY_PROBE=1 NAC_TILE_PHONE_KEYS='/com/contiautomotive/PhonePlugin_BT2/PPObject /com/contiautomotive/PhonePlugin_BT2 com.contiautomotive.PhonePlugin_BT2 /com/contiautomotive/Telephony/BtObject0/ com.contiautomotive.TelephonyService' NAC_PHONE_MOCK_DEVICE_CONNECTION=2 NAC_PHONE_MOCK_TYPE_SWEEP=0,1,2 SIX_TILES=phone SIX_EVIDENCE=/tmp/w5/phone-r15-$SLOT SIX_BOOT_RETRIES=1 SIX_DEADLINE=2400 SIX_PREFLIGHT_WAIT=240 SIX_APP_WAIT=400 sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

Next discriminator if the split persists (STATUS 2026-12-09 L2):

```sh
# same line + NAC_RT_DBUS_TRACE=1 NAC_PHONE_MOCK_ACTIVATION=0
grep -aE 'NAC_PHONE_MOCK_(SET_ACTIVATION|CALL|REPLY)' /tmp/w5/phone-r15-$SLOT/guest-logs/nac-phone-mock.log
grep -a 'NAC_PROFILE_STUB_COUNT' /tmp/w5/phone-r15-$SLOT/console-*-end.log
```

g2 lanes: nothing to add to the command - `G2Witness.finish()` sends the short
`logs` mode itself (bounded, skipped when the guest already exited); read
`<G2_EVIDENCE>/guest-logs/` and `guest-artifacts.json`.

## Limits / no-claim

* A log is evidence of what the mock **printed**, not that the shipped UI
  accepted the state. The accept markers still have to be judged in order.
* Export is a snapshot at finish: a log rotated/truncated by the guest keeps
  only the last 1 MiB, declared as `truncated=1`.
* Row counts come from the verified DB copy on the host. `rows_class_0x100`
  is `null` with `rows_error` when the table cannot be read - never 0.
* No QEMU ran for this change: every guest-side path is tested on the host
  through a busybox shim; the real lanes must still produce the evidence.
