# HOME portfolio variant — one gated Apps run: exact verdict

**Verdict: NO-CLAIM.** The one boot never reached master ownership
(`org.ovip.uifwk` was never owned), so the Apps tile was never clicked, no
HOME command was sent, and no post-command counted carousel `requestShow`
exists. The requested stock `0x20` HOME path is **untested** by this run.
This is not a HOME pass and says nothing for or against the HOME dispatch
itself. `vehicle_tested=false`; `installable=false`;
`installability_verified=false`.

**Run:** `apps-run1` · **tile:** `apps` · **boots:** 1
(`mode=one-boot-per-tile`, `SIX_BOOT_RETRIES=0`) · **gate slot:** 2
(slot 1 was occupied by another lane's boot ramp; it was not touched) ·
**wall:** 345.5 s, reported boot time 200.3 s · **finished:**
2026-12-06T18:55:32 (host local).

**Branch / base:** `zeron/orch-spec-home-a`, run at merge commit
`d61e1b01d382fd9cdefef15f4e5219b1d928e531` (merge of
`zeron/orch-wave-home-acceptance`, which carries the HOME instrumentation and
`tools/home_switch_witness.py`). The board files (`GOALS.md`,
`notes/STATUS-2026-12-06.md`, `notes/INDEX.md`) were not changed.

## Exact gated command

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 NAC_QEMU_KEEPALIVE_GRACE=300 \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_CRASH_PRELOAD=1 \
NAC_RT_STATUSLINE_FORCE=0 SIX_HOME_TRACE=1 NAC_HOME_HKS=1 \
NAC_HOME_SSW=1,0x24,5 NAC_HOME_CMD_RETRIES=1 \
SIX_APP_WAIT=180 SIX_DEADLINE=2400 \
sh tools/qemu_gate.sh python3 -u tools/home_switch_witness.py \
  --tiles apps \
  --evidence "$PWD/evidence/home-portfolio-2026-12-06/apps-run1"
```

`qemu-gate: acquired slot 2 (pid 32301)`. The runner's own environment record
is `apps/run_env.json`; the driver transcript is
`../apps-run1-driver.log`. QEMU was the host's
`qemu-system-arm` 11.1.4, `snapshot=on` diagnostic lane.

## What the run recorded

| Fact | Exact marker / file |
|---|---|
| Carousel reached, preflight started | `witness.log`: `SIX carousel ready`; `SIX PREFLIGHT window=120s` |
| Master start attempt 1 | `apps/console-no-master.log:580`: `NAC_MASTER_START attempt=1 ... argv=/usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess -platform offscreen` |
| Master never owned (attempt 1) | `apps/console-no-master.log:740`: `NAC_MASTER_WAIT owned=0 wait=60s attempt=1 pid=1254 lived=0 comm=UIFwkMasterProc` |
| Master start attempt 2 | `apps/console-no-master.log:753` |
| Master never owned (attempt 2) | `apps/console-no-master.log:914`: `NAC_MASTER_WAIT owned=0 wait=60s attempt=2 pid=1729 lived=0 comm=UIFwkMasterProc` |
| Guard gave up | `apps/console-no-master.log:916`: `NAC_MASTER_START_FAILED attempts=2` |
| Preflight stopped before any click/HOME | `witness.log`: `SIX PREFLIGHT DEADLINE after 120s (probes=10, no OWNED); no click, no-claim` |
| Instrumentation was loaded | `apps/console-no-master.log:584,586,588,606` and `:756,759,761,764`: `NAC_HOME_TRACE loaded=1 pid=1254/1259/1729/1733` |
| Requested SSW env reached the guest | `apps/console-no-master.log:384`: `NAC_DIAG_EXPORT_OK_NAC_HOME_SSW=1,0x24,5` |
| No HOME command was sent | zero `NAC_TILE_HOME_CMD sent=` lines in both console logs |
| No HOME input path was entered | zero `NAC_HOME_TRACE trigger_command`, `force_input`, `hks_enable`, `hmi_sig_in`, or `carousel_cmd` lines |
| Runner verdict is fail-closed | `apps/summary.json`: `tag="no-master"`, `no_claim=true`, `detail.apps.open=false`, `detail.apps.home=false`, `home_proof="none"`, `home_show_baseline=null`, `home_show_count=null` |
| Acceptance report | `home_accept_report.json`: `pass=false`, `mode="one-boot-per-tile"`, `tiles=["apps"]`; `results[0].pass=false` |
| Offline fail-closed audit | `python3 tools/home_switch_witness.py --no-run --tiles apps ...` also exits 1 with the same fails (`../audit-no-run.log`, `home_accept_report.audit.json`) |

The final console dump also contains three
`NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml` lines
(`apps/console-no-master-end.log:4195,4255,4452`). They are startup/diagnostic
dump lines from the HMI log; there was no pre-command baseline and no HOME
command, and the runner recorded `home_show_baseline=null` /
`home_show_count=null`. They are **not** a counted post-HOME
`requestShow` and are not used as a HOME proof.

## Why `NAC_HOME_SSW` has no `set=` marker

`NAC_HOME_SSW` is consumed by the opt-in trace shim only after the stock
`triggerCommand` path is entered (`configure_ssw` is called from the
`NAC_HOME_PROBE` one-shot probe). This run never sent a command and never
entered `triggerCommand`, so no `NAC_HOME_SSW set=...` readback could exist.
The env value being visible in the guest is not proof it was applied to a HOME
dispatch. Likewise, `NAC_HOME_HKS=1` was loaded with the shim but no
`hks_enable` marker exists because `forceInputNotification` was never called.

## Next discriminating observation

Not a blind retry. The next HOME observation needs a master-owning boot (or a
startup correction that makes `org.ovip.uifwk` owned) before the stock `0x20`
dispatch can be tested. Until then, the counted carousel `requestShow` delta
for Apps HOME remains unproven.
