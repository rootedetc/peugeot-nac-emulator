# Slot 6 Climate follow-up, 2026-12-18

vehicle_tested=false, installable=false, installability_verified=false. Diagnostic combined lane only. No firmware, host graphics, QML, or witness acceptance changes.

## What the earlier runs actually exercised

The minimal prepare_rt build writes the freshly compiled bridge into build/libNacStreamBridge.minimal.so. The diagnostic archive still consumes guest/libNacStreamBridge.so. The tracked copy at 36778998 contains the stale carousel warning but lacks both the rendered-window fallback marker and TTL environment string present in the full source build. Consequently the 30-second fallback mentioned in the original README is not established for r2. A missing focus in the tracked build and a live focus in r3 explain the different selection results, but the timing that changed focus is unproven.

The r2 CLAP dump includes PrimaryScreen followed by SecondaryScreen. The r3 and r4 dumps contain SecondaryScreen only. Both ST_CLIM_TYPE_CFG and ST_CLIM_TYPING_CFG were 1 in r2 and r3. The captured layout differs before the control step, so the subsequent settle delay cannot explain which initial image was saved. The primary bottom A/C label is centered near (488,671) and the secondary one near (528,671). Neither a visible glyph nor a class number from another run attests a hit.

## Method

The additional runs use the original Slot 6 command environment plus NAC_ARM_USER_DEBUG=1 (kernel user_debug=31), NAC_MOCK_VEHICLE_OBSERVE=1 and NAC_RT_CRASH_PRELOAD=1. The preload records the current SIGSEGV disposition and process maps. The raw ARM register line is written before symbol resolution. ARM r11 is ucontext word 19, not word 10. The observer separately reports scalar changes on existing stored IDs, carries the peer PID and call number, and rejects foreign or ambiguous owners, table resets, rotation and duplicate scalar values. No value marker grants a causal verdict. The original named hit, live burst and repaint requirements remain intact.

### r4, PID 6465

Full bridge build, --control LabelToggleButton_QMLTYPE_18=488,671 --settle 2. Traced the handler without rearming on swap. The [Climate log](r4/app-logs/climate.log) records handler 0x378d50dc, ours=0, flags=0x14000000 on all three sampled swaps. The executable mapping of libClimateHMILib.so.1.0.0 starts at 0x378b0000 with offset zero, placing that handler at +0x250dc. This is the handler address, not the fault PC. The constructor's armed marker does not establish continued ownership. No evidence of stderr loss. The r3 log cannot retrospectively yield its missing registers.

The [secondary frame](r4/climate-frame-01-climate.png) has 11,704 nonblack pixels. Focus received all three events but the attested hit was QQuickItem at depth 2, not the requested toggle. A fresh identical frame, no observed mutation, no crash, no stream loss. Exit 2. The CLAP tree names LabelToggleButton_QMLTYPE_17, demonstrating the per-run suffix change.

### r5, PID 15928

Full bridge with GUI thread check and diagnostic SIGSEGV rearm, --control LabelToggleButton_QMLTYPE_17=528,671 --settle 4. [Actual pre-click buffer](r5/control-02-climate-before.png), [post-click buffer](r5/control-02-climate-after.png), [maps and fault](r5/app-logs/climate.log). The handler changed from 0x378d50dc to the preload at 0x76fa5c38, ours=1. The owner PID, fake-unit PID and faulting TID agree at 5060. The formatted pid=? came from a field-one parser bug corrected after this run.

The GUI thread selected the rendered fallback 0x01b41288 at guest age 15,900 ms. Visibility and exposure were both zero. Move injection immediately faulted before press, release or hit. SIGSEGV PC 0x35d519e0 = libQt5Core.so.5.5.0 +0x1519e0, QtSharedPointer::ExternalRefCountData::getAndRef(QObject const*) +0x14. LR 0x3661cd84 = libQt5Gui.so.5.5.0 +0xfcd84, QWindowSystemInterface::handleMouseEvent +0x60. SP 0x7ea17438, fault 0x424e97a4, r11 0x01b41288. No further valid frame chain. This is a two-frame trace from PC/LR, not a reconstruction of r3. The captured call path establishes an invalid window delivery in the full bridge despite the age guard. No evidence that this crash was caused by a setSignals reply. No repaint, no state claim, exit 2.

The fix checks Qt GUI ownership before dequeue, requires live top-level list membership before dereferencing window addresses and requires visible and exposed state. It rechecks after release before walking QML. This is limited to Climate. It never substitutes another control or invokes a button API. A host C regression exercises stale and null pointers, invisible, unexposed and valid windows.

### r6, PID 46871, tracked bridge replay

Repeated the r3 point, class and settle with the original tracked bridge from 36778998. Built with NAC_RT_MINIMAL=1 before the packaging change and the diagnostic preload observing and rearming at swap independently of the bridge. [Attested app log and maps](r6/app-logs/climate.log), [call site](r6/bridge-call.txt). The launch and swap TID was 5240, but the faulting TID was 5277. The release via visible exposed focus is followed by SIGSEGV at QObject::objectName() const +0, PC 0x35eb91a8 (Qt5Core +0x2b91a8), LR 0x76e79338 (libNacStreamBridge +0x1d338), SP 0x6e3a9a88, r11 0x0229a128, fault address 0x4. No valid deeper frame chain. No named hit, repaint, mutation or stream loss. Exit 2.

The call immediately preceding LR is hit_probe_log +0x25c, passing the item in r0 alone. The tracked bridge was last updated at 2c3e1ece with a one-word by-value declaration of QObject::objectName. Qt returns a nontrivial QString via a hidden result pointer in r0 and requires this in r1. The source correction in 2f708480 uses object_name(&qn, item), but the minimal build never packed it. The failure is in the passive probe after release, not evidence of a setSignals reply crash. This reproduces the r3 symptom and identifies a concrete defect in the same binary. It does not retroactively recover r3's registers. The other failure in r5 is specific to the newer fallback.

The diagnostic archive now takes a fresh full bridge from build/ during minimal preparation. It preserves the separate minimal build, the full crash reporter and both tracked bridge artifacts. No binary commits are needed. The crash observer lives in the diagnostic preload, so it can also examine older bridges.

### r7, PID 55502

Full build with GUI ownership, top-level membership and visibility guards. --control LabelToggleButton_QMLTYPE_29=528,671 --settle 2. [Before](r7/control-02-climate-before.png), [after](r7/control-02-climate-after.png), [input trace](r7/app-logs/climate.log). No crash or stream loss, fresh unchanged pixels, exit 2. Both top-level windows were live. The latest rendered mirror was 0x2190ab0 while focus was 0x231e568. The focus path subtracted dx=320, turning x=528 into x=208 and hitting only QQuickItem at depth 2. The CLAP tree lists both primary and secondary controls with suffix 33. The raw secondary A/C center is x=416+224/2=528. Its Qt screen origin is x=320, making x=848 the point to test for that layout. Both variants use the same screen origin in the captured QML trees. A raw glyph coordinate alone is insufficient.

Based on r7, the Climate selector now requires the validated rendered window. It does not substitute a different focused screen when the presented one disappears. The test target is explicitly in Qt coordinates, with the original attestation still requiring an exact match.

### r8, PID 64764, corrected minimal packaging

--control LabelToggleButton_QMLTYPE_33=848,671 --settle 2. [Before](r8/control-02-climate-before.png), [after](r8/control-02-climate-after.png), [attested Climate log](r8/app-logs/climate.log), [control verdict](r8/climate-control-02-climate.txt). The full payload binary was byte-matched inside the decompressed archive, and the old tracked binary was absent. The only top-level window was 0xc2b358. GUI ownership verified, move/press/release all via that rendered window with vis=1 exp=1. The trace confirmed local (528,671), the center of the secondary A/C label. The deepest observed item remained QQuickItem at depth 2, vis=1 en=1. CLAP shows suffix 23 this run. No named hit. A fresh 11,704-nonblack-pixel frame showed zero changed pixels. Two setSignals calls followed injection and swap 2 succeeded. No post-click SET marker and no VALUE_CHANGE were observed. No Climate crash or stream loss. Exit 2.

## Acceptance and residual risk

**G4 control remains open.** UI and wire 405 confirmed, no named causal repaint or attributable setSignals mutation. The exact raw click samples are retained starting with r5. The value observation window closes before guest evidence export, and absence of markers is unobserved, never proof of no writes. The scalar observer excludes first inserts, equal values and byte-only changes. Its last defensive check excluding a malformed missing integer was compiled and archive-verified after r8, without another live run. Multiple real clients share the store. A peer and a time window alone do not prove causation.

All five follow-up Climate logs are free of STREAM_LOST. A separate [HMI surface log](r8/app-logs/nac-hmi-surface.log) in each follow-up run reports SIGSEGV at wl_proxy_add_listener via WaylandMonitor, PC 0x360f3be4, LR 0x37674f30. There is no system-wide zero-crash claim. The remaining input boundary is the stock scene's actual event recipient. childAt reports a geometric item and cannot by itself prove which item accepted an event. A subsequent diagnostic should observe Qt event acceptance and the shipped button signal on the GUI thread before attributing any state change. No bypass or synthetic activation was used.

Every run was gated on Slot 6 with snapshot=on, NAC_PROFILE_DET=1 opt-in, NAC_MOCK_EXT_TEMP_RAW=117 and SMP=1. Every before/after SHA-256 matched 6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d. All five console-exit logs show wire 405 raw=117 tenths=185. The PIDs exited and Slot 6 had zero QEMU processes and no lock. PNGs and logs are verbatim. Redundant PPMs were omitted. Code commit dbf90bd1. All 663 selected offline tests passed with python3 -m unittest tests/test*{climate,gal,witness,bridge,crash,hit_probe}*.py. Final NAC_RT_MINIMAL=1 build and payload content checks passed.
