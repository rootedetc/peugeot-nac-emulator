# Climate control on Slot 6, 2026-12-18

vehicle_tested=false, installable=false, installability_verified=false. Diagnostic combined lane only. No changes to shipped software, GL, guest input or verdict rules.

## Reproduction

Built with NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py, using the owner firmware and zig symlinks. All runs used the following environment through sh tools/qemu_gate.sh python3 -u tools/climate_witness.py with --out pointing at the run subdirectory.

    NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=6 NAC_RT_STREAM_PARK=0
    NAC_ASSETS=/Users/marko/Documents/peugeot NAC_PROFILE_DET=1
    NAC_MOCK_EXT_TEMP_RAW=117 NAC_RT_SMP=1 NAC_RT_CRASH_PRELOAD=1

* r1 at 2ae82577 used --control LabelToggleButton_QMLTYPE_13=808,671 with the default 8-second settle. The monitored process was 17997. See [raw Climate](r1/climate-frame-01-climate.png), [raw HMI](r1/hmi-frame-01-climate.png) and [composite](r1/01-climate.png) from the same snapshot. The composite shows HOME while Climate shows AUTO, OPTIONS, A/C and OFF. The raw A/C label is centered near x=488. The W89 composite alone cannot establish what the app rendered. One STREAM_LOST after swap 1, queued=1, no attested hit, unchanged pixels and no post-click store marker. Exit 2.
* r2 used the polling change in 10d8a8ee, --control LabelToggleButton_QMLTYPE_9=488,671 --settle 14. PID 27785. The class was measured in r1. QML suffixes vary between launches. This also changes point and timing, so the two runs are not a controlled isolation of crash causality.

## Diagnosis

W89 commit 267a7f54 r2-det and r3-det, and the older slot-3 RCT climate.log, record successful GL reads on framebuffer zero. Settings (settings-b9-rerun-2026-12-10-slot1), Drive (w88-apps-drive-2026-12-18-slot7/runB-drive), Media (w88-media-cas-slot5-2026-12-17) and the master also use default framebuffer zero. In nac-tile-apps.sh the common app launch uses minimalegl, basic QSG, Mesa X11 softpipe and libNacStreamBridge, with Climate passing preload through the fake unit. Navigation also has a separate NavKit service path. No evidence implicates Wayland or the native GAL soft2d/EGL shim in this lane. Climate reached eglCreateWindowSurface and eglSwapBuffers. The actual pixels in r1 disprove a framebuffer-zero failure.

The witness stopped reading both sockets during settle. nac_stream_bridge.c sets a 3-second send timeout for 4,147,200-byte RGB payloads. send_frame_packet closes and retries a failed transmission. rt_viewer rejects bursts without a current generation frame. The old 8-second pause can span both attempts. The fix polls throughout settle. This addresses starvation, without treating a successful queue as delivery. W89 r2 has a shell Segmentation fault line without PC, LR or stack. Its DLT QML dump does not identify a faulting instruction. A stream failure alone cannot establish SIGSEGV causality.

Offline verification ran python3 -m unittest tests/test*{climate,gal,witness}*.py with 564 tests passing. The added simulated clock test checks that the default settle polls continuously. Profile determinism remains opt-in.

## Live result with polling

r2 raw Climate had 15,737 nonblack pixels and the same recognizable controls as r1. The HMI was distinct. No STREAM_LOST or segfault in the exported Climate log. The burst queued, NAC_RT_NACI_RX recorded (488,671), then NAC_RT_INJECT_NO_WINDOW for move, press and release. No fresh frame, no hit and no post-click store marker. Exit 2. The class suffix this time was 18. The receive path therefore works up to the window selector. live_input_window uses focus or the GUI-thread rendered-window fallback with a 30-second guest freshness bound. No claim which fallback condition failed. Settings has a live via=focus example in settings-tour-timeout15-2026-12-10-slot1/app-logs/settings.log. The mock total counts distinct stored IDs, so a change to an existing ID may leave it flat. No relaxation of that check.

r3 uses the same polling build with --control LabelToggleButton_QMLTYPE_18=488,671 --settle 2 to test a shorter delay before injection. PID 84797.

r3 showed CLIMATE SETTINGS, A/C and OFF on the raw stream (11,704 nonblack pixels). This variant places A/C lower-center, so the prior run's target cannot identify a button in this scene. The guest injected move, press and release at (488,671) via focus with vis=1 exp=1. Two setSignals calls followed, then Segmentation fault. NAC_RT_CRASH_HANDLER_ARMED is present but no PC/LR, stack or named HIT was emitted. No STREAM_LOST, no fresh repaint, no post-click store marker. Exit 2. A crash without a stream loss and a loss without a crash argue against treating them as one defect. Next diagnostic should capture the fault context independently of guest signal handler ownership, and trace the GUI thread and actual window selection at release. The evidence cannot distinguish application, Qt or bridge fault.

## Acceptance and integrity

Genuine Climate stream and wire 405 passed in all three runs. No named causal repaint or CONTROL_STATE_DELTA pass. Every console-exit.log carries raw=117 tenths=185 source=NAC_MOCK_EXT_TEMP_RAW. Each argv has snapshot=on. Each before/after pair matched SHA-256 6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d. All three PIDs exited, no Slot 6 QEMU or /tmp/nac-qemu-gate.lock.slot6 remained. Raw PNGs, logs and verdicts are preserved verbatim. Redundant PPMs are omitted.
