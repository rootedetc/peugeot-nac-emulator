# apps-smp1-e — ABORTED / NO-CLAIM (owner decision)

Run aborted while in flight at the owner's instruction (no new boots after the
handoff order). The witness had printed `SIX carousel ready`; there was no
tile click, no app frame and no HOME result before the abort.

- Config: same fixtures as apps-smp1-d + witness frame-path marker grep
  (`NAC_RT_BRIDGE_LOADED` / `NAC_RT_GLDIAG swap#`) and the primary HOME click
  moved to the real top-left HOME icon (120,150), `SIX_HOME_WAIT=40`.
- No claim: open=false, home=false, pixels=0. The console is preserved as
  `console-stalled.log`; the witness stdout is `witness.out`.
- The apps OPEN result stands on `apps-smp1-d` (real frame, pixels=4316); only
  its `open` verdict was false due to a bounded-tail marker bookkeeping bug
  fixed after that run but not re-proven in a completed boot.

vehicle_tested=false, installable=false.
