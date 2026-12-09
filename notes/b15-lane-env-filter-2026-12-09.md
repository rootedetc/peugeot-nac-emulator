# B15 — a lane env filter dropped accepted bare knobs (SWL lane), fixed 2026-12-09

Safety: `vehicle_tested=false`, `installable=false`. Offline fix only: no QEMU
was started for this work, no gate slot taken, no image built.

Worktree `/private/tmp/nac-w5/b15-fix`, branch `zeron/w5-b15-fix`, based on
`origin/main` `f25db9b1`.

## Root cause

`tools/swl_validate_session2.py:226` `build_lane_assignments()` (pre-fix
`232`-`238`) built the environment typed into the diagnostic guest entry
(`main()` line `446` → `guest_entry_command()`/`diag_export_lines()` →
`send_guest_entry()` line `590`) with

```python
keep = ("NAC_RT_", "NAC_TILE_", "NAC_MOCK_")
return {k: v for k, v in out.items()
        if (k.startswith(keep) or k == "NAC_GUEST_ENTRY") and k not in host_only}
```

so every accepted BARE guest name was silently dropped. The 2026-12-09 L1 SWL
retry4c run set `NAC_PROFILE_DET=1` (and the SSW chain) on the host, but the
guest booted `NAC_RT_PROFILE_MOCK_DET det=0 stock=1`:
`notes/w5-content-lanes-run-2026-12-09-c.md:139-142`, board B15 in
`notes/STATUS-2026-12-09.md:472`.

Why the existing tests missed it: `tests/test_b8_det_forwarding.py` pins
`tools/qemu_rt3.py`'s verbatim tuple with `ast`; it never looks at the SWL
lane's own filter.

## Fix

`tools/swl_validate_session2.py`:

* `BARE_GUEST_ENV` = the eight guest-read names: `NAC_PROFILE_DET`,
  `NAC_PROFILE_MOCK_OP1_TICKS`, `NAC_PROFILE_MOCK_OP2_TICKS`,
  `NAC_HOME_SSW`, `NAC_HOME_SSW_AUTO`, `NAC_HOME_VUC`,
  `NAC_HOME_FILTER_LOG`, `NAC_HOME_EMIT`.
* `BARE_HOST_ENV` = `NAC_HOME_CMD_RETRIES` (host/witness-side only, see the
  audit row 10; kept so a lane filter cannot silently drop an accepted knob).
* the keep predicate now also accepts those exact names. It is NOT widened:
  `NAC_HOME_` is not a blanket prefix, arbitrary host variables
  (`PATH`, `NAC_QEMU_SLOT`, …) are still dropped, and the default lane's
  entry is unchanged (a name is added only when it is set).

No change to `tools/qemu_rt3.py`: it already forwards the eight guest-read
names verbatim.

## Audit — every lane/env filter found

Searched `tools/` and `emulator-rt/` for allowlists/keep predicates/env
rebuilds (`startswith(("NAC_…`, `keep =`, `env -i`, `env = {…}` for lane
subprocesses, `os.environ.update`, `env | grep`, `/proc/<pid>/environ`).

| # | Filter (file:line) | What it selects | B15 names dropped | Fixed? |
|---|---|---|---|---|
| 1 | `tools/swl_validate_session2.py:226-262` `build_lane_assignments` | host env → SWL guest entry line | **YES, all 9**: det ×3, SSW ×5, `NAC_HOME_CMD_RETRIES` | **YES** (this branch) |
| 2 | `tools/qemu_rt3.py:1420-1435` prefixed tuple + `1439-1561` verbatim tuple | host env → every guest entry line (canonical) | det ×3 + SSW ×5 present; `NAC_HOME_CMD_RETRIES` absent — it is a host/witness setting (`six_tile_witness.py:1782`, `notes/home-witness-2026-12-08.md` §6) with no guest reader | no change needed |
| 3 | `tools/qemu_rt3.py:700-730` `DIAG_ENV_PREFIXES` | classification of already-forwarded names (export preamble vs inline) | none — it never adds/drops a name; `NAC_HOME_*` ride the preamble, `NAC_PROFILE_*` stay inline | no |
| 4 | `tools/qemu_rt3.py:54` `CARPLAY_ENV_KEYS` | CarPlay display-profile allowlist | none (not CarPlay names) | no |
| 5 | `tools/instant_boot.py:1960` `os.environ.update({… if k.startswith('NAC_RT_') …})` | `lane_env()` → process env | none: `lane_env()` (`480-497`) starts from `os.environ` and only ADDS `NAC_RT_*` keys; `update` never removes inherited bare names | no |
| 6 | `tools/bench_boot.py:42-50` `env_snapshot`, `emulator-rt/guest/nac-evidence.sh:281-282` | evidence only (JSON / LD_PRELOAD dump) — not forwarding | bare names are not recorded in the boot evidence JSON (NAC_RT_ only) | no (evidence-only; out of scope) |
| 7 | `tools/climate_witness.py:518-521` | entry-line byte estimate (warning) | none — counts names, removes nothing | no |
| 8 | `tools/carplay-wireless-harness/run_harness.py:122,137` | env → harness subprocess | none — passes every `NAC_*` name | no |
| 9 | `run-real.sh:159` `grep '^NAC_RT_'` on `instant_boot.py export-profile` | instant resume env | none — `export_profile()` (`instant_boot.py:1794-1801`) emits only `NAC_RT_*` keys | no |
| 10 | `emulator-rt/guest/nac-tile-diag-env.sh:29-99` | guest persistence allowlist for the tile launcher | none of det/SSW/retries has a tile-launcher consumer | no (not widened) |
| 11 | `env -i` launches inside the guest (`30-radio-audio.sh:58,172,194`, `40-nav-internet.sh:153,172,215,317,326,334`, `nac-home-bar.sh:107`, `nac-tile-apps.sh`, stock-overlay variants) | deliberately sanitized env for specific daemons | none — the HMI, profile-mock and HOME-shim processes that read the B15 names are started by `rt-start.sh`/`hmi-start.sh` without `env -i`; these launches read other knobs | no |
| 12 | `tools/wave2_launch.py:115-223` lane env dicts, `tools/uicontrols_ports.py:86-98`, `tools/home_bar_witness.py:94-128` | additive lane-env helpers (plan text / merged into `os.environ`) | none — they add keys; nothing removes inherited names | no |

`NAC_HOME_CMD_RETRIES` note: no guest script or binary reads it (full-tree grep
plus binary `grep -a`); it bounds the witness's re-press, not the guest. It is
therefore kept in the SWL lane assignments (row 1) but not claimed as a guest
knob, and no qemu_rt3 forward was added for it.

`python3 tools/env_forwarding_audit.py` on the nine names: det ×3 and SSW ×5
are `forwarded:verbatim`; `NAC_HOME_CMD_RETRIES` is `host-only` (its
`NAC_HOME_` prefix would route it to the export preamble if it were ever
forwarded). `NAC_MASTER_OWN_WAIT_SECS`, the already-forwarded bare reference, is
`forwarded:verbatim`.

## Tests

New `tests/test_lane_env_filters.py` (7 tests): each accepted bare name
survives `build_lane_assignments` with its value; every guest-read name is
`forwarded:verbatim` per `tools/env_forwarding_audit.py`; `NAC_HOME_CMD_RETRIES`
is pinned as `host-only` in qemu_rt3 (so a future forward forces a doc/test
update); the filter is not widened (`PATH`, `NAC_HOME_UNKNOWN`,
`NAC_QEMU_SLOT`, `NAC_RT_EXTRA_SD` still dropped); the default entry is
unchanged; the full accepted set still fits the 1015-byte serial budget.

Affected modules, all green (123 tests):

```
python3 -m unittest tests.test_lane_env_filters tests.test_swl_session_extra_cmd \
  tests.test_b8_det_forwarding tests.test_profile_mock_det \
  tests.test_env_forwarding_audit tests.test_home_trace
Ran 123 tests ... OK
```

Full discovery in this fresh worktree (no built images / untracked runtime
assets): 2051 tests, 9 failures, 21 errors, 70 skipped, 2 expected failures.
None imports or exercises the files changed here (only
`tests/test_swl_session_extra_cmd.py` imports `swl_validate_session2`, and it
is green):

* failures: `test_climate_entry_budget` (1), `test_mms_provider_contract` (3),
  `test_nav_fdt_fixture` (2), `test_nav_strace_prep` (the documented
  pre-existing clean-main failure), `test_navcore_mock_spec` (1),
  `test_screen_tour_coverage` (1), `test_statusline_datetimedisp` (1);
* errors: `test_instant_boot` (3), `test_master_gate_probe` (1),
  `test_mms_provider_contract` (13), `test_nav_fdt_fixture` (2),
  `test_nav_run3_prep` (1), `test_pcl_fixture_spec` (1).

They are unrelated to this change; several need runtime artifacts (built
images/binaries) that a fresh worktree does not carry.

## Rerun hint (SWL lane)

After a fresh `prepare_rt` image, one line (slot 6 example, same card as L1):

```
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=6 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M NAC_RT_DLT=1 NAC_RT_EXTRA_SD=$PWD/emulator-rt/images/swl-pkg.ext4 NAC_PROFILE_DET=1 NAC_HOME_SSW=1,0x24,5 NAC_HOME_SSW_AUTO=0 NAC_HOME_VUC=1 NAC_HOME_FILTER_LOG=1 NAC_HOME_EMIT=0 sh tools/qemu_gate.sh python3 -u tools/swl_validate_session2.py --run-dir /tmp/w5/swl-b15-6 --pkg-transport usb --media-dev /dev/sda
```

Accept: the console now prints `NAC_RT_PROFILE_MOCK_DET det=1 single_client=1`
(it printed `det=0 stock=1` in the L1 run); the SWL verdict itself is unchanged
by this fix.
