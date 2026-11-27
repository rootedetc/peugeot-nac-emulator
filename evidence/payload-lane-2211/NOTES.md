# guest script-lane-2211 — bounded run (240 s): HMI up, script page never reached

**Date:** 2026-11-27 22:42–22:46 CET · **Host:** owner Mac, QEMU 11.1.3,
snapshot=on. `NAC_WITNESS_DEADLINE=240` (new knob; was a hard-coded 900).

**Result: no claim.** The guest boots, the HMI process starts and emits Qt
output (`QInotifyFileSystemWatcherEngine::addPaths: inotify_add_watch failed`),
but the witness never reaches the script page and the run stops at the 240 s
deadline; QEMU is then terminated by the witness (`terminating on signal 15`),
not crashed.

This is **not** a boot regression: the same guest script boots to carousel in
**66.0 s / 69.0 s** (`evidence/boot-bench/sanity-2211.json`,
`sanity-verify.json`, same `rt.cpio.gz`, `--mode combined`). The failure is
specific to this lane (`--mode hmi`, `NAC_RT_PAYLOAD_MENU=1`,
`NAC_RT_CAROUSEL_KEEP_OPEN=1`, `TRACE_HMI=1`).

Interesting detail for the next attempt: guest kernel log timestamps reach
`[11550]` s in earlier long runs while wall time was minutes, and RCU-stall
dumps appear (`swapper/1 R running  __schedule`). A guest that is mostly idle
under TCG with a racing clock is consistent with the HMI waiting on something
that never arrives, not with a crash.

Honesty: `vehicle_tested=false`, `installable=false`; snapshot=on; no QEMU left
running.
