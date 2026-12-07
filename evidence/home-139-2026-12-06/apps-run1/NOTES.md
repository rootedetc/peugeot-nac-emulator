# apps-run1 — post-HOME exit-139 discriminator: ANSWERED (2026-12-07, lead-executed W1)

**Run:** `APP=apps SLOT=1 RUN=apps-run1 sh evidence/home-139-2026-12-06/run-home139.sh`
on `zeron/fleet-hmi139-pc` (@`0e7c2c6d` + this branch), full `prepare_rt.py` build in
this worktree, one gated boot (`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=1
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1`), `NAC_RT_CRASH_PRELOAD=1 NAC_HOME_TRACE=1
NAC_HOME_HKS=1 NAC_HOME_VUC=1 NAC_HOME_SSW=1,0x24,5 NAC_HOME_PROBE=0
NAC_RT_STATUSLINE_FORCE=0`. rootfs-sd.img sha256 identical before/after
(`6c83c8b1…`, see `rootfs-sha256-{before,after}.txt`); no QEMU/lock left
(`qemu-after.txt`, `gate-state-after.txt` empty). `vehicle_tested=false`,
`installable=false`.

## What the run proves (guest-observed markers, exact lines in console-final.log)

1. **The crash reporter WON in the HMI this time:**
   `NAC_RT_HMI_CRASH_PRELOAD=1` (`:939`),
   `NAC_RT_CRASH_HANDLER_ARMED comm=HMIInternalAppl` (`:2285-2286`) — the
   `hmi_preload()` crash-lib-first chain works.
2. **The stock HOME input command was delivered and acknowledged by the master:**
   `NAC_TILE_HOME_CMD_SPEC dest=org.ovip.uifwk path=/Public/Broker
   method=sltForceInputNotification client=HMIInternalApplication command=36`
   (`:2108`) and `NAC_TILE_HOME_CMD sent=1 command=36
   client=HMIInternalApplication reply=ok` (`:2201`). Command 36 (0x24) is the
   press code of the carousel's registered line
   `SInputLine(0xf,0,0x24,5,0) -> SOutputLine(0x20,…)` (the stock 0x20 HOME
   path; see the code comment at six_tile_witness.py:925-931).
3. **All five stock filters passed:** `NAC_HOME_FILTER name=faceplate|ssw|
   audio|displayctx|… ret=1` (`:2129-2140`), `NAC_HOME_TRACE filter_ret cmd=5
   flag=1 ret=1`, `event_guard value=1`, `hks=1`.
4. **The HMI received and dispatched it:** `NAC_HOME_TRACE hmi_sig_in` ×3,
   `carousel_cmd gate=1`, `hmi_restart_timer id=0xad74a8`.
5. **A NEW counted carousel requestShow appeared after the command:**
   `SIX_HMI_BASE_COUNT=1` (`:2099`) → `SIX_HMI_HOME_COUNT=2` (`:2282`),
   with `NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml
   id=0xad74a8` (`:2289,2297,2554`), `carousel_capture_window=0x157dcb0`
   (`:2557`), and the carousel window **rendered**:
   `render window=0x157dcb0 … nonblack=129706 rgb_or_max=255` (`:2564,2573`).
6. **NO HMI crash in this run:** zero `NAC_RT_CRASH sig=` lines and zero
   `NAC_RT_COMBINED_EXIT=` lines in either console log (grep counts 0/0); the
   last HMI-log lines are normal renders. The `SIX_HMI_CRASH` block is only the
   evidence-dump *label* (nac-evidence.sh:60), not a crash marker.

## Verdict vs the 2026-12-06 decision table

Matches `notes/re/home-exit139-context-2026-12-06.md` §5.5 row: **"one
dispatch, no 139, counted SIX_HMI_HOME_COUNT rises + fresh carousel frame"** →
the earlier exit-139 was correlated with the **double dispatch**
(`NAC_HOME_PROBE=1`, two `sgnInputCmdReceived` emissions), not with the single
stock HOME command. With `NAC_HOME_PROBE=0` the HMI stays alive and performs
its own counted `requestShow(HMI_2115)`.

## What is still no-claim (harness level, not guest level)

- The witness verdict printed `home=False home_queued=False` because
  `home_cmd_prev` was sampled after an earlier automatic delivery, so the
  `sent=1 … reply=ok` line was not "fresh" at check time
  (`reply=no-output` in runner.log). The guest-observed facts above stand on
  their own in the console log; the witness gate is the artifact. Fix on this
  branch: accept a guest-observed `sent=1 … reply=ok` marker as
  `home_queued` (the final verdict still requires the counted requestShow
  delta vs the baseline, so it stays fail-closed).
- `summary.json` `pass=False` (witness-level) — retained as-is, not relabelled.
- One boot, one tile (apps); not yet repeated for media/settings/drive/phone.
- No claim is made about the fault PC the reporter would have named — no fault
  occurred in this run.

## apps-run2 (confirmation, same branch, same slot-1 runner, 2026-12-07)

Second boot, identical env: `NAC_TILE_HOME_CMD sent=1 command=36
client=HMIInternalApplication reply=ok` (console-final.log:2202),
`SIX_HMI_BASE_COUNT=1` → `SIX_HMI_HOME_COUNT=2`, two
`requestShow name=MenuPopup_GeneralMenuLogic.qml` lines, zero
`NAC_RT_CRASH sig=` lines. 2/2 runs agree: single stock dispatch → counted
carousel requestShow 1→2, no exit-139. The witness boolean still printed
`home=False` (`reply=no-output`): the witness polls a truncated console buffer
and missed the `sent=1 … reply=ok` line inside its 15 s window — a harness
sampling artifact, recorded as no-claim at witness level; the guest-observed
markers above are the evidence. Next harness fix: poll for the sent= line with
a longer bounded wait (or grep the HMI log in the guest bracketing the
command) instead of counting occurrences in a tail-truncated buffer.
