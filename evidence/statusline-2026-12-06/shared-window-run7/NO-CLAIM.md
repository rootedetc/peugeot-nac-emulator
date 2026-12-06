# Shared-window status line — run7 keepalive experiment (NO_CLAIM)

**Lane:** `zeron/orch-status-shared-window` · **Run code:** `d44c4bb` · 2026-12-06
· gate slot 2, stream 5655, released at exit. `vehicle_tested=false`,
`installable=false`.

This run tested the opt-in `NAC_RT_STATUSBAR_KEEPALIVE=1` idea after run5:
re-request the stock WHD statusbar screens from the repaint tick, hoping the
screen stays visible long enough for the clock/temperature data and a real
frame. The screen was recreated
(`NAC_RT_STATUSBAR_REPARENT state=host-stale-reset`, new host `0x6db07340`;
one `NAC_RT_STATUSBAR_SHOW_KEEPALIVE` call) but the HMI then faulted
(`HMIInternalAppl` signal 11) before any `NAC_RT_STATUSBAR_FRAME` marker.
`statusbar-capture.json` is `NO_CLAIM` (missing visible group); the merged
readout is NO_CLAIM for both labels. No frame was selected and no pixel is
claimed.

The final branch keeps this experiment **opt-in**
(`NAC_RT_STATUSBAR_KEEPALIVE=1`); the default shared lane is the run5 code
state (`89a0bf5`). The next discriminator is a stock-side keepalive or a seed
that happens before the first statusbar show; see
`../shared-window-run5/README.md`.

Safety: no firmware/QML/binary byte edited; QEMU only through the gate with
`snapshot=on`; no QEMU remains. `vehicle_tested=false`; `installable=false`.
