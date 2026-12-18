# W90 Wave 3I — instant-boot post-loadvm stream reconnect fix (Slot 8)

Branch `rootedetc/w90-instant-boot-restore` (base `dev` = `c94b7b11`).
All runs gated Slot 8 only (`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=8`), unified
QEMU `/tmp/w90-qemu-unified/bin/qemu-system-arm` (sha256 `8692bc87…`,
`qemu-sha256.txt`), `NAC_PROFILE_DET=1`, stock `snapshot=on` graph, rootfs-sd.img
sha256 `6c83c8b1…87d` recorded before/after EVERY run (all three match —
`rootfs-sha256-before.txt` / `rootfs-sha256-after.txt` in each run dir).
`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
No firmware/QML/binary bytes touched; no `git push`; slot 8 lock released and
zero QEMU of these runs left after each run (verified); sibling slots untouched.

## Code changes (this wave)

* `tools/instant_boot.py`
  * **Fix 1 — smoke post-load control flow (146319e1 regression).** The final
    `finish()` had been moved into a trailing `if inter is not None:` block that
    ran EVERY poll, so a poll in which the interaction was still waiting
    (verdict None) ended the run. The W90 `w90-det-smoke` run therefore ended
    one poll (~50 ms) after loadvm with `t_first_frame_after_load_s=null` and
    `reconnect_markers=0`. Now the run only finishes on a real Interaction
    verdict; a waiting poll keeps polling.
  * **Fix 2 — input-independent release driving in smoke mode.** Post-loadvm
    (and post-reload, where the second loadvm rewinds the guest onto the parked
    snapshot again) the witness now drives the release transports every waiting
    poll exactly like resume mode already did: the probe port byte 0x01
    (`release_parked`) and the in-band CLI when `NAC_INSTANT_RELEASE_DIAG=1`
    (`advance_diag_release`), plus a fresh release state + console unpark after
    the reload.
  * **Fix 3 — lost-delivery gaps (Wave 3I runs 1-2).** `probe_stream_release`
    "sent" proves only the host-side connect+send, so a byte sent while the
    guest is frozen is lost forever; the probe is now re-sent paced
    (`RELEASE_PROBE_RESEND_S=2 s`) until a fresh frame proves the release or the
    budget ends. Likewise `_watch_extra` only types a mailbox command when
    `extra.cmd` changes, so the console unpark is re-queued with a retry counter
    (`CONSOLE_UNPARK_RESEND_S=10 s`, gated on the Interaction `wait_input`
    stage so it can never clobber a pending HOME command).
  * **Diagnostic — `sample_guest_pc` / `send_cont`.** Read-only HMP
    `info registers` + `info cpus` PC samples at load+2/5/9 s, and one QMP
    `cont` when two samples show a frozen PC. This is what proved the root
    cause below.
* `emulator-rt/guest-src/nac_stream_bridge.c`
  * **Fix 4 — permanent probe/timer release.** `park_window_step` now unlinks
    `/tmp/nac/stream-park` on a probe-byte or timer release (the CLI-inband
    release already did). The input loop re-enters the park branch whenever the
    marker file exists, so without the unlink a probe release re-parks on the
    next iteration and the reconnect branch is never reached (resume-1
    2026-11-29: probe accepted, 0 console bytes, no frame). Rebuilt into
    `emulator-rt/images/rt.cpio.gz` via a full `prepare_rt.py` build
    (`NAC_RT_ASSETS_STAGED=1`); churn on untouched tracked binaries reverted —
    only `emulator-rt/build/bridge.o`, `emulator-rt/guest/libNacStreamBridge.so`
    and `emulator-rt/guest/stock-overlay/helpers/libNacStreamBridge.so` changed
    (new sha256 `88256746…`, packed initrd copy verified identical; the new
    `input_thread` carries exactly one extra BL vs the old binary — the unlink
    call).
* `tests/test_instant_boot.py` — 6 new regression tests
  (`TestSmokePostLoadGuard`: AST guards pinning the waiting-poll structure,
  release driving post-load/post-reload, loadvm release-state init, the bridge
  unlink; `_parse_pc` ARM/x86 formats; accepted-probe re-send; console unpark
  re-queue). The guard tests fail 4/5 against the pre-fix `instant_boot.py`.

## Runs (all `--mode smoke`, genuine savevm -> loadvm, nothing faked)

| run | dir | SMP | savevm | loadvm | post-loadvm result |
|---|---|---|---|---|---|
| w90-restore-verify | `.` | 2 | 419 MiB valid, 0.31 s | 0.16 s, running | witness waited the full 90 s input deadline (Fix 1 verified live); probe 0x01 accepted at load+0.055 s (Fix 2 verified live); **guest silent, no reconnect** |
| w90-restore-verify-smp1 | `smp1/` | 1 | 418 MiB valid, 0.42 s | 0.29 s, running | same silence at SMP=1; PC samples show identical registers at load+2 s and +5 s |
| w90-restore-verify-smp1c | `smp1c/` | 1 | 417 MiB valid, 0.42 s | 0.15 s, running | **root cause proven** (below) |

## Root cause (proven with register-level evidence, `smp1c/`)

After `loadvm` returns successfully (`query-status: running`), the ARM vCPU
**never executes a useful instruction**. HMP `info registers` at load+2.03 s,
+5.05 s and +9.01 s shows an identical, frozen CPU state:

```
R14=ffff0010 R15=ffff000c
PSR=60000197 -ZC- A S abt32
```

* `R15 (PC) = 0xffff000c` — the ARM **prefetch-abort vector** (high vectors).
* `R14 (LR) = 0xffff0010` — the aborted instruction fetch was AT the vector
  itself: a **recursive prefetch abort**.
* `PSR … abt32` — the CPU sits in **Abort mode with IRQs disabled**, looping on
  the abort; one QMP `cont` (sent after the second sample, recorded in
  `phases.loadvm.cont_sent`) does not revive it (third sample identical).
* Zero console bytes for the whole post-loadvm window (the CarInfo mock printed
  every ~1 s before the park), no new HMI stream generation
  (`hmi_generations=[0,1]`, `restore_epoch=1`), probe byte accepted host-side
  but with no guest-side effect — all consistent with a vCPU that never runs.

This reproduces at SMP=2 and SMP=1 and matches the lane's post-restore silence
recorded since 2026-11-28 (QEMU 11.1.3). It is a **known upstream QEMU bug**:
Launchpad **#1839807 "Snapshots freeze guest Sabrelite IMX.6 board"** — the
**Secure banked CP15 registers are not migrated during savevm/loadvm** on
TrustZone boards such as the i.MX6/sabrelite, so the restored MMU setup is
broken (our abort-loop signature); also QEMU GitLab **#467** "savevm/loadvm/
migration broken for 32-bit arm guests that use TrustZone". There is no
machine-level workaround (`-M sabrelite,secure=off` is not exposed); the fix is
a QEMU source patch migrating the Secure banked CP15 registers in
`target/arm` — the repo already has the patch infrastructure
(`tools/patches/`, `tools/build_qemu_native.sh`,
`tests/test_qemu_unified_build.py`).

## Honest status

* Genuine savevm (417-419 MiB VM state, `info snapshots` validated) and genuine
  same-process loadvm (0.15-0.29 s, VM running after) — **proven again** in all
  three runs.
* Host-side recovery chain (wait-through, release driving, probe re-send,
  console re-queue, PC/cont diagnostics) — **implemented, unit-tested, and
  verified live up to the QEMU boundary** (the witness now waits and drives the
  release instead of ending one poll after loadvm).
* Bridge permanent-release fix — **implemented, built into the runtime,
  binary-verified**; its behavioral effect is unobservable while the vCPU never
  executes post-loadvm.
* **Fresh post-restore frame / input / tile / HOME: NOT achieved — no-claim.**
  The blocker is the QEMU Secure-CP15 migration bug above, upstream of every
  stream/UART theory. No post-restore PNG exists; the three carousel PNGs in
  this directory are PRE-load frames (identical 23,893-byte carousel captures).
* Next step: patch QEMU `target/arm` to migrate the Secure banked CP15
  registers (Launchpad #1839807 / GitLab #467), rebuild via
  `tools/build_qemu_native.sh`, then re-run
  `run-instant-smoke-restore-verify-smp1c.sh` — the host/bridge recovery chain
  is ready and verified up to that boundary.
