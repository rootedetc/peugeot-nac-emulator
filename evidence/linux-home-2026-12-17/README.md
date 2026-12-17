# Linux native home witness — 2026-12-17

One gated, snapshot-only native stock-OS run using a locally built patched
QEMU 11.1.4 and the pinned HOME observer. The P0 witness finalized with
`pass=true`, genuine compositing and a causal input verdict. The rootfs
SHA-256 matched before and after, and the witness reported no live run
descendants after cleanup. The report completed at 196.7 seconds.

This is **not a home-carousel pass**. `pre-3.png` shows the shipped loading
panel. Both HOME commands reached the carousel handler and returned at its
UserOn gate. The observer saw an InternalApp-fingerprinted registration
update whose key was not SystemState; that does not establish whether a
separate SystemState publication or delivery occurred. The post-click frame
is retained as input evidence, not proof of the carousel. The lifecycle cause
and six-tile screen remain unverified.

`result.json` contains a reduced, path-free summary of the witness and trace
readout. Full local run artifacts remain under
`/workspace/scratch/native-home-witness-1/`. `vehicle_tested=false`,
`installable=false`.

## AEC observer follow-up

The second gated run enabled the passive AEC broadcast watcher and added a
read-only ProductLcSession query. The watcher reached READY, but the System
and Internal HMI processes each exited with SIGSEGV and the broker timed out;
no HOME or product-session readback was observed. The watcher did not emit
an END record or any captured signal before cleanup, so this is not evidence
that notifications were absent. P0 failed and input is no-claim. Rootfs
hashes matched and cleanup was verified. The cause of the crashes and any
relationship to the watcher are unproven. See `aec-followup.json`.

## Lifecycle readback repeat

With the AEC watcher disabled, a third gated run again passed the P0
compositing and input checks and reproduced both closed HOME gates. The NSM
`GetSessionState` reply for seat-1 `ProductLcSession` was state `1`, status
`1`, both before HOME and in the later report. `/dev/vuc_sys` existed at both
samples. These observations do not establish its node type, an NSM open
descriptor, or a functioning peer. `lifecycle-repeat.json` summarizes the
run; the raw local artifacts are under `/workspace/scratch/native-home-witness-3/`.

## Device identity probe

A fourth snapshot run observed `ProductLcSession` state `1`, status `1` and
the node's presence. The guest `stat` probe failed, so node identity and the
NSM descriptor were both `unknown`. Genuine compositing was observed, but
the input verdict was no-claim because the target had no widget edges; P0
therefore failed. Rootfs hashes and cleanup passed. See `vuc-probe.json`.

## Product-session causal experiment

The matched control observed a stock HOME handler returning at its closed
gate. In the opt-in treatment, an emulator test identity used the stock NSM
API in a disposable snapshot: the session changed from state `1` to `32` and
the observer recorded the shipped `started` and `user_on` paths. The HOME
write occurred before runup, and no carousel handler or HOME bus delivery
was observed. The treatment's P0 result was no-pass with input no-claim;
snapshot integrity and cleanup passed. This is a downstream diagnostic, not
evidence of a faithful device lifecycle or a visible carousel.

An initial treatment stopped before the setter because the guest's BusyBox
AWK rejected an ambiguous expression. The parser was corrected and tested
with BusyBox 1.21.1. Reduced results are in `product-causal.json`; full local
artifacts are under `/workspace/scratch/native-home-control/` and
`/workspace/scratch/native-home-treatment-2/`.

With a single normal HOME retry after runup, a later treatment confirmed the
session readback at `32`, observed `started` and `user_on`, and recorded the
second HOME passing the gate and executing the carousel show call. The
pre-click framebuffer still shows the loading panel
(`product-retry-pre.png`), so the carousel remains unverified. P0 compositing
and input passed; snapshot integrity and cleanup passed. The treatment remains
a test of downstream dependency, not a faithful vehicle lifecycle provider.

A follow-up with the new show-boundary observer passed P0 and rootfs/cleanup
checks, but its retry timed out before the runup marker. The observer did not
receive the second-HOME trigger, so that run cannot classify the show-call
boundary. Its reduced result is `boundary_initial` in `product-causal.json`.
With a longer retry window, a repeat passed P0 and observed HOME 2 reaching
the show call. The boundary observer emitted no matched call; its own guards
may have rejected or timed out, so the callee and visible carousel remain
unresolved. See `boundary_repeat` in the same file.
A subsequent run reported the observer's explicit `expired` reason before
the call could be correlated. P0 and rootfs/cleanup checks passed. The
separate observation window is now bounded at 60 seconds; matching remains
temporal and does not by itself prove which input caused a call.
A later snapshot run captured a matched call, ScreenManager entry and return
within that window after HOME 2. P0 and rootfs/cleanup checks passed, while
the pre-click scanout still showed the loading panel. The matched control flow
does not establish that the carousel was accepted or displayed; see
`boundary_matched` in `product-causal.json`.
The next run's matched request took the local route, found a registered
screen and an available item; the observer could not verify the screen name.
Separately, DLT retained a named HMI_2115 zone-show request after the retry.
The post-window screen bucket saturated (32 matches, 12 retained), so its
final result and stacking are unresolved. The framebuffer remained on the
loading panel. P0 and rootfs/cleanup checks passed; see `show_detail`.
In a subsequent snapshot run, named logs recorded carousel QML item creation
and a zone-show request. They also recorded the loading panel losing and later
regaining focus. The named buckets saturated, and the passive launcher
decision and hide receipt remained unknown; loading remained visible in the
captured framebuffer. P0 and rootfs/cleanup checks passed; see `panel_decision`.
A follow-up launcher-boundary run had its first HOME blocked by the stock
event guard and its retry timed out. Runup callbacks appeared later in the
trace, but those records have no timing correlation to the retry deadline.
The launcher decision and hide outcome remain unknown. P0 failed; rootfs
hashes and cleanup passed. See `panel_boundary`.
The timed baseline recorded both HOME filter acceptances and verified
Launcher returns without either watched loading or close signal; hide receipts
remain unknown. The retry observed the runup marker after 21 polls. P0 and
rootfs/cleanup checks passed, but the framebuffer still showed loading.
Host-monotonic trace timing and guest uptime are distinct clocks. See
`timed_baseline`.
An opt-in deferred-HOME comparison confirmed the test lifecycle state and
handshake, but its runup-marker wait timed out and no HOME was sent. Runup
callbacks were observed, but their host-time records cannot be directly
correlated to the guest timeout. P0 failed and input was no-claim; rootfs
hashes and cleanup passed. This does not establish a dependency on early HOME.
The pre-click frame nonetheless showed the loading panel, and no HOME bus
signal was observed. Thus an early HOME was not necessary for that panel to
appear in this run. See `deferred_home`.
A subsequent named-zone capture did not observe runup within the retry
budget; its input verdict was no-claim and it cannot resolve the zone result.
Rootfs hashes and cleanup passed; see `named_zone_no_retry`.

A Settings-prestart comparison observed stock Settings ownership and the
diagnostic session at `32`, but runup timed out and no HOME delivery was
observed. P0 reported `frame-dimensions` because its pre-click frames were
unlit (their dimensions were 1920×720), so this run cannot
classify the effect of Settings on the loading panel. Rootfs hashes and
cleanup passed; see `settings_prestart`.
