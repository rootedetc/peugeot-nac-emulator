# Objective 3b — instant-boot smoke with NAC_PROFILE_DET=1 (Slot 8)

Run: `../run-instant-smoke-det.sh` (verbatim, one directory up), executed
2026-12-18 ~04:23–04:27 local, gated slot 8
(`qemu-gate: acquired slot 8 (pid 54862)` in `launcher.log`), unified binary
`/tmp/w90-qemu-unified/bin/qemu-system-arm` sha256 `8692bc87…` (`qemu-sha256.txt`),
`NAC_PROFILE_DET=1 NAC_RT_SMP=2` (SMP=2: multi-slot window courtesy, see the
script header; smoke verifies no manifest so the pinned SMP is free),
`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=8`.

Command: `python3 tools/instant_boot.py --mode smoke --label w90-det-smoke
--evidence <this dir>` (the tool takes/reuses the gate itself; wrapped in
`sh tools/qemu_gate.sh` per wave discipline).

## Results (all from `instant-smoke-w90-det-smoke.json` + `launcher.log`)

**Cold boot with NAC_PROFILE_DET=1 — carousel REACHED (B8 stall broken past
in this run).** First real carousel frame at t=260.80 s (nonblack=13983
pixels, `w90-det-smoke-carousel.png` saved), `NAC_RT_COMBINED_CAROUSEL_READY`
at t=269.07 s. The master was owned (`NAC_MOCK_PIDS master=2412`) and the HMI
came up — no master-ownership stall occurred in this run. (260 s is slow:
host load from sibling waves + SMP=2; the time is honest, not a claim.)

**Genuine savevm — PROVEN.** QMP `savevm smoke` at t=271.20 s, return "",
`info snapshots` lists tag `smoke` with **vm_state_bytes=439,353,344
(419 MiB)**, vm_clock `0000:04:31.133`, `query_status` running,
`valid=True`, savevm took 0.43 s.

**Genuine loadvm — PROVEN (mechanically).** Restore barrier first: stream
park latched (`parked=True`, ack `hmi-socket-dropped`, 2.13 s), tile router
reset. QMP `loadvm smoke` returned "" with err=None in **0.24 s**
(t_request 271.685 s → t_return 271.924 s), `query_status` after: running,
snapshot still listed. Unpark sent.

**Post-restore fresh frame + UART/stream recovery — NOT ACHIEVED (honest
no-claim).** `t_first_frame_after_load_s=null`, `t_input_ready_s=null`,
`within_5s_budget=null`, `hmi_generations=[0,1]`,
`reconnect_markers {NAC_RT_STREAM_CONNECTED: 0, NAC_RT_STREAM_LOST: 0}`,
no tile click / HOME interaction (`interaction.click/home` empty),
`reason=interaction-incomplete`, tool exit 1. "save_png: no composited frame
yet; nothing to save" — after the loadvm the witness saw no new composited
frame within its restore budget, so the tile-click + stock HOME 0x20 proof
and the second loadvm never ran. This is the lane's known open post-restore
recovery problem (the resume-1 signature: the restored UART/frame path does
not deliver within budget), recorded as-is — nothing faked, no weakened
check. The 5 s input-ready design target is therefore **unmet** in this run.

**Integrity.** rootfs-sd.img sha256 `6c83c8b1…87d` identical before/after
(`rootfs-sha256-before.txt` / `rootfs-sha256-after.txt`); smoke boots the
stock `snapshot=on` graph (no overlay written; no `nac-instant.qcow2` left
behind); slot 8 lock released, no QEMU of this run remains; sibling slots
untouched. The evidence env snapshot records `NAC_PROFILE_DET: 1`
(`env` block of the JSON) — the W90 `env_snapshot` allowlist fix.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
