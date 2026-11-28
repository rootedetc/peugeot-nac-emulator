# Instant boot design review

**Verdict:** GO for a gated same-process save/load feasibility test. NO-GO for
cross-process `--resume` as designed at the reviewed revisions. The proposed
writable overlay omits the required SD `snapshot=on` flag, and the current
bridge can sleep indefinitely on a restored TCP connection. The user-facing
claim requires two fresh-process restores, each reaching an input-ready real
carousel within 5 seconds and each opening a real tile and returning HOME.

Static review of `zeron/falcon-review` at `008b55c` and the committed candidate at
`zeron/falcon-instant` `2fd5011`, read through Git in this worktree. The lane's
`notes/instant-boot-2026-11-28.md` was absent from both revisions. No QEMU or
runtime tests were run. `vehicle_tested=false`, `installable=false`.

## 1. What QEMU can save

| Component | Finding and required change |
| --- | --- |
| SD storage | [`qemu_argv()`](../tools/qemu_rt3.py#L102) attaches `nacroot` as a raw backing image with `snapshot=on`, behind `sd-card` on `sd-bus`. QEMU puts a writable temporary qcow2 above the raw base. The v11.1.3 block-layer selection checks inserted, writable, snapshot-capable top nodes. The SD attachment by itself does not exclude its top node. This graph is a candidate for same-process internal snapshots, subject to actual VMState/device checks. The temporary node and its internal tag disappear when QEMU exits. Passing `snapshot=on` on a named qcow2 creates another temporary top layer. |
| Disk and VMState | An internal VM snapshot contains CPU, RAM and supported device state plus the selected disk snapshots. Keep the same SD model, bus, geometry, and block contents. A named writable qcow2 top backed by the immutable raw base would carry both disk rollback and VMState into a new process. It requires an explicit change to the literal repository rule for the instant lane because that top must be opened directly. The candidate does this without resolving that rule. A private disposable artifact limits writes to emulator scratch but still omits the flag. |
| Separate VMState disk | Keeping `snapshot=on` on the SD while adding a separate writable, named qcow2 for VMState works only if the restored SD sectors also match the save point. HMP and startup `-loadvm` select the default group, which includes the writable temporary SD node. Native QMP can select only the state node, but the default [guest mount](../emulator-rt/guest/enter-guest.sh#L15) is `rw`, so discarding the SD delta risks inconsistent guest filesystem state. This option needs a genuinely immutable SD path with verified tmpfs/overlay writes, or a deliberately captured, immutable matching disk image and reproducible attachment. A file migration stream also needs a matching disk view. A disk-only `qemu-img snapshot` cannot restore RAM and devices. |
| Device state | The SD card and SDHCI, i.MX FEC NIC, UART and core timers have state descriptions in the pinned upstream source. Keep the same QEMU build and machine/device topology, including the USB tablet setting. libslirp registers its own state hooks. The bridge's ordinary connection to the host viewer still needs a new TCP session. A save/load error or a missing state section must be treated as a compatibility result for the exact graph. |
| QMP and serial | Keep `-qmp unix:…` separate from `-serial stdio`. Neither requires a transport change for VMState. Use a fresh run directory, the QMP greeting and `qmp_capabilities`, and a current state query. Prefer `snapshot-save` / `snapshot-load` with explicit node names and unique job IDs. Wait for the matching terminal job result and check errors and run state. With HMP via `human-monitor-command`, inspect returned text as well as QMP errors, verify the fresh tag has nonzero VMState, and verify successful loading. A command reply or an existing tag alone is insufficient. A failed load after disk rollback requires discarding the run and starting from clean scratch. |

Cache validity must include a manifest for the QEMU version/build, machine type,
CPU/SMP, accelerator settings, RAM, devices including tablet presence, block
graph and SD/base digest, kernel, DTB, initrd/bridge digest, and the effective
combined-lane guest arguments and stream roles/ports. Pin the launch inputs to
that manifest and reject changes before load. New launcher environment
variables cannot update already-running guest processes. Use private scratch,
unique tags, and an offline backing-chain inspection tied to the intended base.
Keep the base read-only and record its hash before and after the full test.

Upstream references for the implementation above:

- [QEMU disk images and VM snapshots](https://qemu-project.gitlab.io/qemu/system/images.html),
  [temporary overlay creation](https://github.com/qemu/qemu/blob/v11.1.3/block.c),
  [snapshot block-node selection](https://github.com/qemu/qemu/blob/v11.1.3/block/snapshot.c).
- [QEMU save/load implementation](https://github.com/qemu/qemu/blob/v11.1.3/migration/savevm.c),
  [QMP snapshot job schema](https://github.com/qemu/qemu/blob/v11.1.3/qapi/migration.json),
  [startup load path](https://github.com/qemu/qemu/blob/v11.1.3/system/vl.c).
- [SD card](https://github.com/qemu/qemu/blob/v11.1.3/hw/sd/sd.c),
  [SDHCI](https://github.com/qemu/qemu/blob/v11.1.3/hw/sd/sdhci.c),
  [i.MX FEC](https://github.com/qemu/qemu/blob/v11.1.3/hw/net/imx_fec.c),
  [i.MX UART](https://github.com/qemu/qemu/blob/v11.1.3/hw/char/imx_serial.c),
  [i.MX GPT](https://github.com/qemu/qemu/blob/v11.1.3/hw/timer/imx_gpt.c),
  [QEMU slirp hooks](https://github.com/qemu/qemu/blob/v11.1.3/net/slirp.c).

## 2. Restore boundaries and recovery

**Guest TCP and input.** [`stream_connect()`](../emulator-rt/guest-src/nac_stream_bridge.c#L278)
opens guest TCP to `10.0.2.2` and the configured port. The guest's fd, TCP state,
and blocked `recv()` can rewind. The viewer and QEMU host sockets belong to
their host processes. [`input_thread()`](../emulator-rt/guest-src/nac_stream_bridge.c#L2275)
reconnects and sends `cached_frame` only when `stream_sock < 0`. Its EOF/error
path clears the fd value and parser byte count after `recv()` returns, but it
does not establish a receive deadline. The three-second send timeout in
`stream_connect()` does not wake that receive. [`send_frame_packet()`](../emulator-rt/guest-src/nac_stream_bridge.c#L391)
retries a full NACF packet on a new socket after send failure, but there may
be no next swap on the idle carousel. Closing the viewer after taking the
snapshot cannot fix a guest fd already recorded as connected.

Prefer a capture barrier with the pointer up, guest and host input drained,
and stream transport parked with its fd closed. Hold reconnect until resume
and release it through a bounded control path independent of that TCP stream.
Bind viewer listeners before running the restored guest. For saves made with
a live connection, add a bounded guest idle liveness mechanism using a
heartbeat or a resume/reset signal independent of that connection. Log the
reset and the first new full NACF packet. Size the connect, wake, retry and
send budgets within 5 seconds in aggregate. The current 500 ms / 2 s sleeps
and blocking send/connect under `stream_lock()` can consume that budget.
Use one fd ownership path (or synchronized generation ownership) to cancel and
close exactly once after outstanding I/O is released. The existing read-side
`shutdown()` clears the global fd without closing it. Closing/reopening from
both paths also risks an fd-number reuse race. Keep the GUI thread out of
blocking network I/O. [`enqueue_input()` and `deliver_input_events()`](../emulator-rt/guest-src/nac_stream_bridge.c#L2012)
need the same generation boundary for partial NACI, queued events, and button
state. Quiesce Qt's delivered press state at capture and cancel any outstanding
gesture on the GUI thread. Never replay input from a previous epoch.

**Viewer and tile router.** [`ViewerServer._accept()` and
`_disconnect_stream()`](../tools/rt_viewer.py#L344) already rebuild
`FrameParser` and `InputQueue` for each socket. [`poll()`](../tools/rt_viewer.py#L434)
stamps the frame generation on receipt, [`_input_fault()`](../tools/rt_viewer.py#L552)
forces a reconnect, and `can_queue()` / `queue_input()` require a current
generation frame. But `_disconnect_stream()` holds `latest`, and
[`_focus_stream()` / `_rebuild_composite()`](../tools/rt_viewer.py#L424) use
retained frames to form the display. [`compose()`](../tools/nac_multistream.py#L333)
uses the HMI's sidebars and, when focused, the app's center. A composite can
therefore look good with stale inputs. On in-process restore, block input,
drop all connections under the viewer lock, clear retained raw/composite
state, and reset the router's pending press, launch debounce and focus to HMI.
Accept only fresh sockets/frames from the restore epoch. Start fresh viewer,
router, and AppKit processes for fresh-process resume, which also clears
[`run_native_viewer()`](../tools/rt_viewer_mac.py#L18)'s partial pipe frames
and input. Record per-stream generations and `can_queue` at both tile and
sidebar coordinates. The guest's frame sequence can rewind. Use host restore
epoch, socket generation and receive time as freshness evidence.

The [`routed_queue_input()` closure](../tools/run_visible_emu.py#L119) passes
acceptance to [`TileRouter.on_event()`](../tools/nac_tile_router.py#L122).
`TileRouter.launch()` writes `extra.cmd` and changes host focus before an app
frame exists. HOME routes to HMI via `ViewerServer._route()` and changes host
focus immediately through the router. Queue acceptance proves enqueueing only.
Keep `NAC_TILE_HOST_HOME` disabled in the witness. Require a post-click guest
app launch and corresponding app frame, then a post-HOME guest HMI show/focus
transition and return to the real carousel. Reuse the
[`home_verdict()`](../tools/six_tile_witness.py#L66) gate with a pre-click
console baseline. Prefer a correlated input delivery and completed guest show
over a generic show request count when unrelated requests can race it.

**HMI EGL and timers.** [`eglCreateWindowSurface()`](../emulator-rt/guest-src/nac_stream_bridge.c#L254)
creates a guest Mesa pbuffer, and [`stream_frame()`](../emulator-rt/guest-src/nac_stream_bridge.c#L1858)
reads the current guest surface. The pbuffer, Qt objects and compositor cache
belong to guest memory in this software-rendered lane. No host GL surface
needs to migrate. Preserve the guest state and try one safe GUI-thread update
after reconnect, if needed. The guest's cached real frame is valid for fast
initial display on a fresh connection, provided subsequent interactions prove
the renderer is live. Use [`eglSwapBuffers()`](../emulator-rt/guest-src/nac_stream_bridge.c#L2395)
and the [`QCoreApplication::sendPostedEvents()` hook](../emulator-rt/guest-src/nac_stream_bridge.c#L2220)
as existing GUI-thread delivery points. Confirm the idle HMI wakes and runs a
fresh render or guest transition. Leave surface creation and Qt timer
activation on their owner thread. Avoid forcing EGL recreation or calling
`grabWindow()` from inside a swap.

Guest kernel/Qt timers resume from saved guest state and can rewind relative
to the host timeline. Host timeouts, debounce and old video timestamps keep
advancing. The wall-clock epoch passed by `qemu_rt3.main()` is applied on the
first `eglSwapBuffers()` only. Restoring that process does not apply a new
epoch. Check guest monotonic progress and one real Qt timeout after load.
Determine actual RTC/wall-clock behavior with a deliberately aged snapshot.
If a current clock is required, resync once via a guest-aware wall-clock path
and record the before/after offset. Leave monotonic time alone.

**Serial and QMP.** [`boot()`](../tools/qemu_rt3.py#L342) normally waits
for a shell, calls `send_guest_entry()`, then enables
[`_watch_extra()`](../tools/qemu_rt3.py#L265). Resume must skip the first two
steps and keep a fresh console reader and tile command sender. The UART's
emulated state can rewind. Python pipes, console offsets, the sender's queued
commands, and pending `extra.cmd` are host state. Snapshot only with the
sender disabled/drained and UART input idle. On restore, start a clean sender
with no stale command file, keep stdout drained, and require a post-click
guest serial acknowledgement. On in-process load, discard or fence old serial
input and baseline logs at the restore boundary. Do not use historical boot
lines or reattached logs as restore evidence.

## 3. Minimal acceptance sequence

1. **Cold baseline and capture.** Use the QEMU gate, fresh run/evidence paths,
   an unchanged base and the exact proposed interactive configuration.
   Verify the cold ready marker and 1920×720 real carousel plus both sidebars.
   Verify the chosen known-good tile and HOME in a matched cold control when
   that exact configuration lacks a passing baseline. Capture an idle
   carousel with no app foregrounded, no queued gesture or serial command,
   and the transport at the capture barrier. Save to a fresh tag. Record QMP
   outcome, state size, block graph and hashes. For a same-process smoke test,
   keep that instance under the gate. For instant startup, quit and verify the
   tag survived before starting a fresh process.
2. **Restore A.** Use fresh listeners, logs and input state. Start a host
   monotonic clock immediately before QEMU launch, or before the load request
   for the same-process test. Record load completion, new HMI connection, first
   complete real carousel frame and input readiness separately. Score the
   5-second budget at the first frame that is presentable and accepts input.
   Report frontend/setup and gate/port wait separately. A headless result
   must be labelled headless until the visible frontend is checked.
3. **Interact.** Send one normal move/press/release through the actual router,
   then require fresh guest launch/acknowledgement, observed app focus and
   newly received real app pixels on the expected stream. Click a real HOME
   target through the HMI sidebar while the app is focused. Require accepted
   input, fresh correlated guest transition, and real carousel display. Use
   separate bounded deadlines for tile and HOME. Save raw and composed frames
   and a console/QMP timeline. A returned carousel may be pixel-identical.
4. **Restore B.** Stop the first restore and start again from the same tag
   with a new QEMU/viewer, exercising the full interaction again. In the
   same-process diagnostic also consider loading after the app has changed
   state to catch rollback contamination. Record exact settings and timings
   per attempt. Verify base digest, close listeners, stop QEMU and release the
   gate on every outcome.

**No-claim cases:** unsupported block/VMState, an HMP error disguised as a
successful QMP response, a disk-only or missing tag, version/topology/hash
mismatch, port/gate contention, unexpected cold boot, guest stall or crash,
only one successful restore, either restore over 5 seconds, black/welcome/
held frames, no current HMI generation, no fresh app frame, input rejection or
stuck button, or HOME supported only by host focus, an unrelated log line or
a pre-HOME image. Report partial milestones and the actual failure separately.

## 4. Ranked risks and candidate checks

1. **P0 · Storage contract and launch compatibility.** Test the current
   temporary graph in-process first. Resolve the literal flag requirement
   before testing a direct writable overlay. A separate state node needs
   matching SD sectors. The candidate's `instant_boot.lane_env()` defaults to
   SMP=4 and no tablet, while `run-real.sh --resume` does not import that
   topology, and the reviewed interactive baseline is SMP=1. Drive capture,
   headless resume and visible resume from one pinned profile. Test rejection
   of wrong SMP/tablet/base and resolve the branch's launcher drift with
   current main-lane options preserved.
2. **P0 · Idle bridge stall on a rewound TCP session.** Prove a forced
   disconnect/reconnect while the guest is idle, including a partial NACF/NACI
   transfer and an absent listener. Require bounded recovery, a new HMI socket
   and whole frame, no stale gesture and live input in both restores. A cached
   guest frame can accelerate display once transport generation is proven.
3. **P1 · Witness false positives and timing.** In candidate
   `instant_boot.do_savevm()` / `witness()`, HMP return text and an existing
   tag can mask a failed save. Validate a unique tag with VMState and enforce
   the 5-second verdict. `witness()` uses a nonblack size threshold for the
   first carousel and its `can_queue()` wait sleeps inside the loop that owns
   `server.poll()`. Use nonblocking deadline states with polling throughout.
   Require generation freshness, an actual carousel signature, fresh app
   launch/frames and guest HOME evidence. Make `--no-click` a timing-only
   result. Start clocks at named boundaries and retain sufficient precision to
   classify the target accurately.
4. **P2 · Paused or aged guest state.** Confirm timer progress, usable serial
   and a real post-load render or HMI transition after a deliberately aged
   save. Record wall-clock behavior separately from launch timing.
