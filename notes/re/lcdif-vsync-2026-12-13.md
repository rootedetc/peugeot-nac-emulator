# MXCFB_WAIT_FOR_VSYNC timeout — cause and QEMU `imx6ul-lcdif` fix (W62-F)

- Date: 2026-12-13 · Branch: `rootedetc/w62-lcdif-vsync`
- Method: **offline only** — console-log analysis of the two W61 P0 lanes,
  static disassembly of the shipped `kernel.bin` and of the shipped
  `libwlxs-viv-output.so`, read-only inspection of the QEMU 11.1.4 source tree
  and the upstream model. **No QEMU was run in this lane**; no firmware, DTB or
  binary byte was modified.
- `vehicle_tested=false` · `installable=false` · `installability_verified=false`

## 0. Verdict

The guest is right and the emulator model is incomplete. Linux `mxsfb`'s
`MXCFB_WAIT_FOR_VSYNC` arms **`CTRL1.VSYNC_EDGE_IRQ_EN` (bit 12)** and waits for
**`CTRL1.VSYNC_EDGE_IRQ` (bit 8)`**; QEMU's `imx6ul-lcdif` model only models
`CUR_FRAME_DONE_IRQ` (bit 9 / enable bit 13), so it never asserts the level-high
GIC SPI 6 line the driver waits on. Every call therefore burns the driver's
500-jiffy (HZ=500 → 1 s) timeout and returns `-ETIME` (62), which userspace
prints as `MXCFB_WAIT_FOR_VSYNC: Timer expired` — and because winston's repaint
loop is barriered on that ioctl, the compositor repaints at ~1 fps.

The DTB is **not** the bug: `tools/native-lcdif.dtsi` already carries
`interrupts = <0 6 4>` (SPI 6, level high), matching
`tools/patches/qemu-11.1.4-lcdif.patch`, which connects LCDIF IRQ 0 to
`FSL_IMX6_IPU1_SYNC_IRQ` (= 6). Verified in the local QEMU tree
(`include/hw/arm/fsl-imx6.h`: `#define FSL_IMX6_IPU1_SYNC_IRQ 6`; and
`gic_set_irq()` in `hw/intc/arm_gic.c` maps input line *N* to SPI *N*, i.e. GIC
ID 38). The fix is QEMU-side only and is shipped as
`tools/patches/qemu-11.1.4-lcdif-vsync.patch`.

## 1. What the two W61 lanes recorded (read-only console analysis)

Both lanes: stock `wayland.service` unmasked
(`NAC_FULLOS_STAGE_COMPOSE=stock-wayland`, `mask_removed=wayland.service`) with
a live `wayland-viv-compositor` (slot 4 pid 1838, slot 3 pid 1723).

| lane | console | `mxsfb ... mxs wait for vsync timeout` | `MXCFB_WAIT_FOR_VSYNC: Timer expired` | first / last timeout | median interval |
|---|---|---|---|---|---|
| `w61-p0-diag-slot4` | `/tmp/w61-p0-diag-slot4/console.log` | **318** | **318** | 33.912836 s / 368.139523 s | **1.003 s** (315 of 317 deltas ≈1 s) |
| `w61-p0-verify-slot3` | `/tmp/w61-p0-verify-slot3/console.log` | **303** | 0 (see note) | 31.331324 s / 352.614705 s | **1.003 s** (300 of deltas ≈1 s) |

Notes on the table:
- The kernel message is `dev_err()`-formatted and prefixed with the uptime; the
  `MXCFB_WAIT_FOR_VSYNC: Timer expired` line is userspace `perror()` output with
  **no** kernel prefix (see §3). Slot 3 ran without the GAL/loader serial trace,
  so that line only reached the journal; the 303 kernel timeouts prove the same
  1 Hz ioctl storm happened there. Slot 4 counted one `perror` per kernel
  timeout (318/318, adjacent lines).
- Both lanes show exactly one long gap right after the first timeout (slot 4:
  15.023 s, slot 3: 17.327 s) and then an unbroken ~1 s cadence to the end of
  the capture (5.5 min / 5.4 min).
- Correlation with GAL activity (slot 4, the only lane with the shim trace):
  `gal: blit` appears exactly **twice** (console lines 1153 and 1325) with 30
  `gal:` trace lines in total. The first composite sits between the last kernel
  message at 28.955 s and the first vsync timeout at 33.912836 s; the second
  blit precedes the second timeout at 48.935945 s. Two composite blits in a
  368 s run is consistent with a repaint pipeline that spends the whole frame
  budget inside the failed vsync ioctl.

## 2. Guest side — what the shipped kernel actually programs (verified)

`firmware/w4-44.07.33.32/emulator/images/kernel.bin` is the raw ARM kernel
image. Base `0x80008000` was established from its own literal pool: the words at
`0x80188cd8`, `0x80188ccc` and `0x80188a14` hold the `.rodata` addresses of
`"mxs wait for vsync timeout\n"`, `"can't wait for VSYNC when fb is blank\n"`
and `"lcd pixel rate set failed: %d\n"`, mutually consistent for exactly that
base. `tools/armdis.py` then gives `mxsfb_ioctl()` (the wait is inlined) at
`0x80188bfc`:

```
0x80188c04  ldr  r3, = 0x40044620        ; MXCFB_WAIT_FOR_VSYNC
0x80188c08  cmp  r1, r3                  ; cmd
0x80188c0c  bne  -> return -EINVAL
0x80188c10  ldr  r3, [r0, #704]           ; host->cur_blank
0x80188c14  cmp  r3, #0                   ; FB_BLANK_UNBLANK
0x80188c18  beq  0x80188c2c
0x80188c1c  ldr  r1, = "can't wait for VSYNC when fb is blank\n"
0x80188c24  bl   dev_err
0x80188c28  b    -> return -EINVAL
0x80188c2c  str  r3, [r0, #672]           ; host->wait4vsync = 0
0x80188c30  add  r0, r0, #0x2a4           ; &host->vsync_complete
0x80188c38  bl   init_completion (0x8004d3c8)
0x80188c58  ldr  r3, [r4, #640]           ; host->base  (LCDIF MMIO)
0x80188c5c  mov  r2, #0x100               ; CTRL1_VSYNC_EDGE_IRQ      (bit 8)
0x80188c60  str  r2, [r3, #24]            ; LCDC_CTRL1 + REG_CLR  (0x10+8)
0x80188c68  strb r3, [r4, #668]           ; host->wait4vsync = 1
0x80188c80  ldr  r3, [r4, #640]           ; host->base
0x80188c84  mov  r2, #0x1000              ; CTRL1_VSYNC_EDGE_IRQ_EN   (bit 12)
0x80188c88  str  r2, [r3, #20]            ; LCDC_CTRL1 + REG_SET  (0x10+4)
0x80188c8c  mov  r1, #0x1f4               ; 500 jiffies  (HZ = 500 -> 1 s)
0x80188c94  bl   wait_for_completion_interruptible_timeout
0x80188c98  subs r5, r0, #0
0x80188c9c  bne  -> return 0 (ret > 0)
0x80188ca4  ldr  r1, = "mxs wait for vsync timeout\n"
0x80188ca8  bl   dev_err
0x80188cac  strb r5, [r4, #668]           ; host->wait4vsync = 0
0x80188cb0  mvn  r0, #0x3d                ; return -62 = -ETIME
0x80188cb4  pop  {r3, r4, r5, pc}
```

Three facts follow directly:

1. the driver waits on **bit 8 with enable bit 12**, and it clears a stale bit 8
   (`CTRL1 + REG_CLR`, `0x100`) before arming — so the model has to latch bit 8
   *while the enable is set* and must honour the CLR alias for `CTRL1`;
2. the timeout is `1 * HZ` with **HZ = 500** (500 jiffies), which is exactly the
   measured 1.003 s cadence;
3. the failure value is `-ETIME` (62), whose glibc string is `"Timer expired"` —
   the userspace half of the console pair.

This matches the NXP/Boundary BSP `mxsfb.c` source shape (`mxsfb_wait_for_vsync()`
+ `mxsfb_irq_handler()` completing on `(ctrl1 & CTRL1_IRQ_ENABLE_MASK) >> 12`
& `CTRL1_VSYNC_EDGE_IRQ`), i.e. the shipped driver is the vendor variant, not
mainline 3.10 (mainline's `mxsfb` has no vsync ioctl at all).

## 3. Userspace side — `libwlxs-viv-output.so` (verified)

`usr/lib/libwlxs-viv-output.so` (sha256 `27bbda47…f0b221`) calls the ioctl
directly on its fb fd:

```
0x2670  ldr  r0, [r1, #0xe4]      ; output->fb_fd
0x267c  movw r1, #0x4620
0x2680  movt r1, #0x4004          ; r1 = 0x40044620  MXCFB_WAIT_FOR_VSYNC
0x2684  bl   ioctl
0x2688  cmp  r0, #0
0x268c  popge {r3, pc}            ; success -> return
0x2690  ldr  r0, [pc, #8]         ; -> 0x19890  "MXCFB_WAIT_FOR_VSYNC"
0x269c  b    perror               ; perror() -> "MXCFB_WAIT_FOR_VSYNC: <strerror>"
```

`perror()` on `errno = ETIME` produces exactly the console text
`MXCFB_WAIT_FOR_VSYNC: Timer expired`. The return value is **discarded**: the
helper returns void, so a timeout can never break the loop.

Consequence for the repaint pipeline (strings of the same binary:
`vsync_worker`, `trigger_vsync`, `vsync_worker_sync_done`,
`output-x-vsync`, `failed to init barrier for vsync worker`,
`vsync-worker: output-%d running|vsync done`, `trigger-vsync: failed to wait for
barrier`, `w->output->repaint_state == WLXS_REPAINT_WAITFORVSYNC ||
WLXS_REPAINT_PENDING`, plus `pthread_barrier_wait@plt` call sites at `0x170b4`,
`0x17348`, `0x18554` and the 4-byte pipe read at `0x17a68`): winston drives a
dedicated `vsync_worker` pthread per output, triggered over a pipe, and the main
repaint path waits on a barrier until the worker's vsync ioctl returns. With the
ioctl taking 1 s, each repaint costs 1 s → **~1 fps, not a dead loop**.

Runtime confirmation of "retries, does not break": 303–318 *consecutive*
timeouts per lane at a flat 1.003 s cadence for over five minutes, with the
compositor process still alive at report time in both lanes and only two
composite blits recorded in slot 4.

Also verified: `/etc/wayland/compositor.conf` has **no** vsync toggle. The
plugin's documented keys are `fb`, `output-<N>-origin`, `output-<N>-geometry`
(strings: `fb = <fbdev-0>, <fbdev-1>, ...`, `output-<N>-origin = <x>, <y>`,
`output-<N>-geometry = <phys_width>, <phys_height>`); the earlier design-note
guess about an `output-%d-vsync` key is wrong, so there is no shipped-config
workaround — the kernel/QEMU boundary is the only correct fix point.

## 4. Emulator side — the defect in QEMU 11.1.4 `imx6ul-lcdif`

Source tree used to build `~/nac-qemu-native/qemu-system-arm`:
`QEMU_SRC=/tmp/nac-native-11.1.4` (v11.1.4, `git log` at `d82d183 Update version
for 11.1.4 release`, with `tools/patches/qemu-imx6-gpt-3mhz.patch` and
`tools/patches/qemu-11.1.4-lcdif.patch` applied per
`tools/build_qemu_native.sh`). `hw/display/imx6ul_lcdif.c` is upstream's, and
before this lane's patch it had:

- `REG32(CTRL1)` fields for `CUR_FRAME_DONE_IRQ` (9) and `CUR_FRAME_DONE_IRQ_EN`
  (13) only — no `VSYNC_EDGE_IRQ` (8) / `VSYNC_EDGE_IRQ_EN` (12);
- `imx6ul_lcdif_update_irq()` raising the line only for
  `CUR_FRAME_DONE_IRQ_EN && CUR_FRAME_DONE_IRQ`;
- a one-shot frame timer: `imx6ul_lcdif_maybe_schedule_frame()` refused to
  re-arm while `CUR_FRAME_DONE_IRQ` was still latched, and the callback also
  returned early in that state.

So the guest's `CTRL1+REG_SET ← 0x1000` was stored and ignored, the frame timer
fired once and then latched `CUR_FRAME_DONE_IRQ` (which nothing acks — Linux
only acks it when it waits for a flip), and the timer was never re-armed. The
model therefore delivered **zero** interrupts to SPI 6 for the rest of the run.

## 5. Fix shipped in this lane

`tools/patches/qemu-11.1.4-lcdif-vsync.patch` (applies to a pristine v11.1.4
tree; wired into `tools/build_qemu_native.sh` after the LCDIF patch):

- adds `FIELD(CTRL1, VSYNC_EDGE_IRQ, 8, 1)` and
  `FIELD(CTRL1, VSYNC_EDGE_IRQ_EN, 12, 1)`;
- `imx6ul_lcdif_update_irq()` now asserts the level line when *either*
  `CUR_FRAME_DONE_IRQ_EN && CUR_FRAME_DONE_IRQ` or
  `VSYNC_EDGE_IRQ_EN && VSYNC_EDGE_IRQ` is true (this is a level-high SPI, as
  the DTB `interrupts = <0 6 4>` says, so the driver's ack in its ISR drops it);
- new `imx6ul_lcdif_frame_tick()` latches `CUR_FRAME_DONE_IRQ`
  unconditionally and `VSYNC_EDGE_IRQ` only while its enable is set (so an edge
  recorded while the guest was not waiting cannot complete the next wait before
  a real frame boundary);
- `imx6ul_lcdif_frame_timer_cb()` now latches the tick and **always** re-arms
  while `CTRL.RUN` is set, and `imx6ul_lcdif_maybe_schedule_frame()` no longer
  gates on the un-acked `CUR_FRAME_DONE_IRQ` status; the
  `imx6ul_lcdif_frame_done_pending()` helper (and its use in `post_load`) went
  away with that gate.

No `vmstate` change: the status/enable bits live in the existing `regs[]` array,
so migration state stays version 1. Frame period is left at the upstream 16 ms
(the real timing is 16.67 ms at 60 Hz; a 62.5 Hz model tick only shortens the
worst-case vsync latency and is not a correctness issue).

Rebuild (owner/lead, outside this lane):

```sh
QEMU_SRC=/tmp/nac-native-11.1.4 sh tools/build_qemu_native.sh   # patches + make qemu-system-arm
# the script copies the binary to $QEMU_DEST (default ~/nac-qemu-native/)
```

Checks performed **offline** in this lane: `git apply --check` and
`git apply --stat` on a pristine v11.1.4 tree (clean, `1 file changed, 39
insertions(+), 17 deletions(-)`), and a compile of the patched translation unit
(`ninja libsystem.a.p/hw_display_imx6ul_lcdif.c.o` in the existing
`/tmp/nac-native-11.1.4/build-arm`) — clean, no warnings. The temporary patch
application and the compiled object were removed afterwards, so that tree and
`~/nac-qemu-native/qemu-system-arm` are exactly as this lane found them.

## 6. What is still open (needs a gated run by the lead)

1. Rebuild QEMU with the new patch and rerun a P0 native lane
   (`tools/native_p0_witness.py`); the discriminator is the absence of
   `mxs wait for vsync timeout` / `MXCFB_WAIT_FOR_VSYNC: Timer expired` **and**
   more than ~1 composite blit per second (`gal: blit` cadence in the traced
   lane).
2. If the timeouts persist with the patch applied, the next place to look is the
   driver's interrupt path rather than the DTB: check `/proc/interrupts` line 38
   for a growing count and confirm `request_irq()` bound (the driver prints
   nothing on success, so absence of the error is the signal).
3. Nothing here claims pixels, frame rate or compositor correctness — this lane
   only removes a 1 s-per-frame throttle. Rendering and input verdicts remain
   owned by the witness lanes.

## 7. Evidence index

- `/tmp/w61-p0-diag-slot4/console.log`, `/tmp/w61-p0-verify-slot3/console.log`
  (owner-side run dirs; raw serial output stays local, not committed).
- `firmware/w4-44.07.33.32/emulator/images/kernel.bin` (shipped kernel image,
  disassembled read-only; base `0x80008000`).
- `…/unpacked/rootfs-nand/ubifs-root/usr/lib/libwlxs-viv-output.so`
  (sha256 `27bbda47d3488ced2ac08a1fdb2e81dd43a44f1aa7d050f3d015101df5f0b221`).
- QEMU tree `QEMU_SRC=/tmp/nac-native-11.1.4` (`hw/display/imx6ul_lcdif.c`,
  `hw/intc/arm_gic.c`, `include/hw/arm/fsl-imx6.h`), read-only apart from the
  apply/reverse check above.
- `tools/patches/qemu-11.1.4-lcdif-vsync.patch`, `tools/build_qemu_native.sh`,
  `tools/test_native_qemu.py` (patch-set regression),
  `tools/native-lcdif.dtsi` (unchanged).

`vehicle_tested=false` · `installable=false` · `installability_verified=false` ·
offline analysis, 0 QEMU runs in this lane.
