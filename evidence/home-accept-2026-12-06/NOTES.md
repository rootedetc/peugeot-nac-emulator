# One-boot-per-tile HOME/app-switch acceptance — offline delivery (2026-12-06)

**Lane:** `zeron/orch-wave-home-acceptance` · **Pass type:** OFFLINE. No QEMU, no
`prepare_rt` build, no worker and no gate slot were used for this pass. No
firmware/QML/binary byte was edited. `vehicle_tested=false`,
`installable=false`, `installability_verified=false`.

**Base:** merged input work (`09cdae0`) plus the witness-matrix fixes
(`572581f`, merged as `4a88d48`) and the HOME crash instrumentation
(`19941bd`, merged as `65157d2`). The runner itself is
`tools/home_switch_witness.py` at `32e5bd1`.

## What this adds

`tools/home_switch_witness.py` gives every tile its own fresh boot, because the
sequential six-tile witness loses the HMI surface for every later tile once the
HMI exits 139 on the first HOME dispatch. Each tile is delegated to
`tools/six_tile_witness.py` with `SIX_TILES=<tile>`, a fresh evidence directory
and `SIX_BOOT_RETRIES=0`; a retry directory or `SIX_BOOT_RETRY` marker is
rejected.

Acceptance is unchanged and additive:

* **open / switch-in:** guest click queued, shipped app launched, real
  1920x720 app-stream frame, bridge/GL markers, raw pixels at threshold, saved
  frame re-hashes to the summary.
* **HOME / switch-back:** the stock `0x20` command was acknowledged by the
  guest, and `NAC_HMI_TRACE requestShow
  name=MenuPopup_GeneralMenuLogic.qml` is counted **strictly higher** after the
  command than before it, with a real 1920x720 `hmi` frame whose hash also
  re-hashes.
* `guest-marker` is **not** accepted by this runner; only the counted show is.
* host focus, a bare `summary.pass`, multi-tile summaries, `no-master`,
  `stalled`, `timeout`, `guest-exit`, drawn diagnostic pages and boot retries
  all fail closed.

The sequential witness also now counts `NAC_TILE_HOME_GUEST` against a
per-tile pre-command baseline, so a stale marker from an earlier tile can no
longer prove HOME for a later one.

## Offline checks run here (no QEMU)

| Check | Result | Log |
|---|---|---|
| `python3 tools/home_switch_witness.py --self-test` | 16/16 PASS | `self-test.log` |
| `python3 tools/full_os_witness.py --self-test` | 21/21 PASS | `full-os-self-test.log` |
| 106 focused unit tests (new runner, fidelity, no-fake-UI, home trace, crash capture) | OK | `unittest.log` |
| audit of W1 run2 (`home_proof=host-focus-only (rejected)`) | FAIL closed as expected | `w1-run2-audit.log` |

The W1 run2 copy used for the audit contains only its summary and two committed
PNGs; the raw PPM paths were resolved from the committed PNGs. It is an audit
of existing no-claim evidence, not a new runtime result.

## Exact gated command (runtime; one slot, six boots)

Replace `<slot>` with the slot granted by the lead; `1` is shown. Every boot is
under the same held gate. `NAC_HOME_PROBE` is deliberately absent and
`NAC_HOME_CMD_RETRIES=1` disables the candidate re-press so each HOME attempt is
one stock dispatch; `NAC_RT_CRASH_PRELOAD=1` keeps the 19941bd PC/LR capture
armed if the HMI still exits 139.

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_QEMU_KEEPALIVE_GRACE=300 \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_CRASH_PRELOAD=1 \
NAC_RT_STATUSLINE_FORCE=0 SIX_HOME_TRACE=1 NAC_HOME_HKS=1 \
NAC_HOME_SSW=1,0x24,5 NAC_HOME_CMD_RETRIES=1 \
SIX_APP_WAIT=180 SIX_DEADLINE=2400 \
sh tools/qemu_gate.sh python3 -u tools/home_switch_witness.py \
  --evidence "$PWD/evidence/home-accept-2026-12-06/run1"
```

Offline audit of the result (no QEMU):

```sh
python3 tools/home_switch_witness.py --no-run \
  --evidence "$PWD/evidence/home-accept-2026-12-06/run1"
```

## Pass criteria

The runner exits 0 only if **all requested tiles** pass, and each tile must
have all of:

1. exactly one boot (no `-attemptN` directory, no `SIX_BOOT_RETRY` in
   `witness.log`, `SIX_BOOT_RETRIES=0`);
2. `summary.tiles == [<tile>]`, `tag=final`, `no_claim=false`,
   `drawn_page=false`;
3. `open=true`, `queued=true`, `launched=true`, `connected=true`,
   `pixels >= threshold`, real app frame with matching PPM/PNG hash;
4. `home=true`, `home_queued=true`, `home_proof=guest-hmi-carousel-show`,
   `home_show_count > home_show_baseline` (both integers), real `hmi` HOME
   frame with matching hash;
5. no `capture_skip`, no app failure marker, no host-focus-only HOME.

Until the shipped HMI survives the stock `0x20` dispatch and a counted
carousel `requestShow` appears, the honest result is `home=false` / no-claim.
No HOME is claimed by this offline pass.
