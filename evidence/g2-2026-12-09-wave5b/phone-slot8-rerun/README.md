# g2 phone rerun (slot 8) with the B11+B12-fixed witness — 2026-12-09

Rerun of the wave-5b phone boot (run `/tmp/w5g2/g2-phone-2`, no-claim on the
VERIFY read race + whole-log inject count). Worktree `/private/tmp/nac-w5/rerun-phone`,
branch `zeron/w5-rerun-phone` from `origin/main` @ `1f87561a` (carries B10
`7dc37bc7`, B11 `9ec51b3b`/`bd955f98`, B12 `d197af04`/`6db8be2f`).

**Verdict: PASS** — `G2 DONE tile=phone pass=True exit=0 tag=final`;
`g2_pass=true`, `open=true`, `home=true`, `home_proof=counted-requestShow-1`,
`delta=1`.

- **open:** real shipped Phone frame, 1920×720, `pixels=11904`,
  sha256 `eb212e85b679d8d0d5a5ad709fb0be2e947e4797432afc1c67344d6f7ca8799a`
  (`open_reasons=[]`, PNG checked).
- **home:** counted carousel requestShow `BASELINE show_count=1` →
  `VERIFY show_count=2` (`show_delta=1`); fresh frame `nonblack=584691`
  (threshold 100000), `carousel_nonblack=248800`, `fresh=True`,
  `home_reasons=[]`. Dispatch through the stock vehicle input command:
  `sltForceInputNotification` → `/Public/Broker`, `command=36`,
  `client=HMIInternalApplication`, `sent=1`, `reply=ok`.
- **windowed B12 fields:** `dispatch.inject_count=1`,
  `dispatch.window_home_inputs=1` (`window_force_inputs=[36]`,
  `window_other_inputs=[]`); `verify.master_injects_whole_log=1` is reported
  only, never a rule.
- **arm:** `NAC_MASTER_WAIT owned=1 wait=18s attempt=1`,
  `NAC_RT_PROFILE_MOCK_DET det=1 single_client=1`, SSW
  `set=1,36,5 readback=00000001,00000024,00000005`,
  `filter_ret cmd=5 flag=1 ret=1`.
- **cleanliness:** 0 `SIX witness exception` lines; 0 crash lines
  (`hmi_log_crash=0 hmi_log_sigs=0`, `crash_lines_console=0`,
  `crash_lines_since_dispatch=0`).

**Labelled caveat (not a claim):** `NAC_PROFILE_MOCK_READY` does not appear in
the g2 console because the stub's stderr lands in guest
`/tmp/nac-profile-mock.log`, which the g2 witness does not export (B13
systemic log-export gap). Arm-liveness is carried by the `DET` marker +
`owned=1` + the acked single dispatch, not by that line.

Image: `emulator-rt/images/rt.cpio.gz` sha256
`ca448084537dc1309edd60ac0a56233dbcde3b6544579f69c2b1e4e34d0d04e7`
(built once from `origin/main` @ `1f87561a` with `NAC_RT_MINIMAL=1`).
Command: the exact rerun line in `notes/w5-g2-phone-rerun-2026-12-09.md`.
`vehicle_tested=false`, `installable=false`; QEMU snapshot lane only.
