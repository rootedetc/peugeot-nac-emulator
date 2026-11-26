> **Historical — superseded 2026-11-27.** Current goals: `GOALS.md`. Current status: `notes/STATUS-2026-11-27.md`. Doc map: `notes/INDEX.md`. Kept for evidence/context; do not plan from this file.

# LOCAL CONTINUATION — 2026-11-25 (post-cloud takeover)

Owner-authorized work. `vehicle_tested=false`, `installable=false`.
Branch: `w5-statusline-wip` (local merge of `origin/main` @ `c984a81` with the
owner's uncommitted WIP preserved). No cloud commit was trusted blindly; the
witness findings below are from real gated boots on this Mac.

## What was merged / preserved

- Local WIP committed first (`833deb7`): `hmi_force_statusline_visibility()`
  (real `InternalAppApi` -> `StatusLineApi::sltTimeGroupVisible` /
  `sltTemperatureGroupVisible` at sidebar attach), GroupLoader walk, explicit
  internal-app broker descriptor (`allocateBroker` / `sltStartSession` /
  `sltInitializationDone` / `setHMIInternalAppId`), `libNacDbusCall.so`.
- `origin/main` merged (`b628a57`). The only real conflict was the committed
  binary `emulator-rt/guest/libNacStreamBridge.so`; resolved by rebuilding from
  the merged source and re-syncing the stock-lane helper copy (`694b19c`).
- Witness acceptance tightened (`559e954`): a rejected NACI push no longer
  counts as a HOME return (`NAC_TILE_HOST_HOME=1` opts back into the old lab
  behaviour); frames-vs-marker stream facts and retry/attempt errors are kept
  separately in `summary.json`.
- Cloud's statusline SHM scan fallback and broker re-write loop were kept (they
  are harmless), but see the correction below: the helper's key string was
  wrong, so the cloud's "segment absent" conclusion was a helper bug.

## Boot speed on this Mac (real measurements, `tools/bench_boot.py`)

| config | NET_READY | MASTER_READY | HMI_PID | HMI_READY | CAROUSEL_READY |
|---|---|---|---|---|---|
| `NAC_RT_SMP=1` (default) | 19.1s | 40.8s | 41.8s | 52.4s | **60.4s** |
| `NAC_RT_SMP=4` | 24.8s | 55.2s | 58.7s | 76.4s | **79.2s** |

Conclusion: on this Mac the default `-smp 1` is *faster*; the cloud sandbox's
`NAC_RT_SMP=4` win was slow-TCG-host-specific and must not become the default.
Evidence: `evidence/boot-bench/mac-smp1.witness.log`,
`evidence/boot-bench/mac-smp4.witness.log`.

## Statusline correction (verified against the real firmware)

- The `StatusLineSharedMemory` key is `shared.hmicommon.syshmi.ovip`. Qt's key
  file is `/tmp/qipc_sharedmemory_` + key with non-alphanumerics removed +
  `sha1(key)` hex:
  `/tmp/qipc_sharedmemory_sharedhmicommonsyshmiovip7c15d0dc6a4931bcbf4b1f7fa15bd4799f61772c`.
  The helper previously used a wrong guessed key, which is why every earlier
  run reported `state=absent`. With the correct key the helper attaches
  (`shmid=0 bytes=3213`) and write mode lands group 0/1 records.
- Killing the old conclusion: the time/temperature groups painted by the WHD
  sidebars are **HMI-local plugin groups**, not app-registered SHM groups. The
  real status-bar QML (`.../HMIInternalApplication/qml/StatusBar/
  RWHDScreenUILogicZ5.qml`) binds
  `visibility: StatusLineApi.isTimeGroupVisible` and
  `group: GroupProviderApi.groupStatusLineTime`; the temperature group in
  `LWHDScreenUILogicZ5.qml` has the same plugin source. So writing the SHM
  records cannot make the clock/temp appear by itself.
- The direct-QSF service path is not callable with `dbus-send`: the HMI
  internal service is a QServiceFramework endpoint, and
  `/com/ovip/uifwk/internalApplicationService continental.services.IStatusLine`
  returns `UnknownInterface`/`NoReply`. The master `/Public/Broker` calls do
  work and emit `sgnShowStatusLineGroup` with a real
  `HMIInternalApplication` ClientId when the WIP registration is used.
- Stock boot with the WIP bridge (`evidence/w6-stock-probe1`, `probe2`) reaches
  `REPORT_DONE`/`0 failed units` in probe1, `stream connected`, both WHD
  sidebars attached, `NAC_RT_STATUSLINE_FORCE api=... time=1 temp=1` executes,
  and the SHM records are written — but the clock/temperature text is still not
  painted and both status-bar windows report `nonblack=0` in the render trace.
  Open question is now the GroupProviderApi/GroupLoader component, not SHM.
- Instrumentation added: bounded `NAC_RT_GROUP_DUMP` of the real post-attach
  `QQuickItem` tree (GroupLoader class/visibility/group/item) from the swap
  hook, plus `QT_LOGGING_RULES=default.debug=true` in the stock HMI variant to
  surface the stock group-provider's own "Loaded group"/plugin error messages.

## Evidence index

- `evidence/w6-stock-probe1` — stock full-OS PASS: 0 failed units, stream + 7
  frames, sidebars attach, SHM write/read verified, no clock/temp text.
- `evidence/w6-stock-probe2` — same + force log; stopped early (partial).
- `evidence/boot-bench/` — SMP measurements.
- `evidence/cloud-20261125-*` — cloud session evidence (kept, not re-labelled).

## Next actions

1. Probe3 (in flight): read `NAC_RT_GROUP_DUMP`/QML debug to see whether
   `GroupLoader` has a real group/item and what visibility it gets.
2. If the group is null: inspect `GroupProviderApi::loadPlugins` GroupSize
   selection in the HMI process; if the group exists but the item is null:
   inspect `GroupLoader::setGroup`/component creation.
3. Then decide whether the missing paint is in the status-bar window or the
   software compositor (`NAC_RT_COMPOSE_FRAME surfaces=...`).
4. Apps/Nav (P0-B) still open; run a focused `SIX_DIAG` boot after statusline.

## Six-tile diagnostic acceptance (real, strict witness)

`SIX_TILES=media,phone,settings,drive,apps,nav`, `NAC_RT_SMP=1`, strict HOME
(a rejected NACI push no longer counts), evidence `evidence/w6-six-tile-1`:

| tile | result | pixels / evidence |
|---|---|---|
| media | PASS | 10,712 px, stream + HOME return |
| phone | PASS | 11,904 px, stream + HOME return |
| settings | PASS | 33,786 px, stream + HOME return |
| drive | PASS | 22,428 px, stream + HOME return (cloud sandbox could not run this) |
| apps | FAIL | InternetApplication launches, allocates broker, `sltApplicationIdAvailable`, then stalls; 0 screen slots, no frame |
| nav | FAIL | NavigationApp aborts before bus ownership (retry also aborts) |

So the Mac state is honestly 4/6 with the owner's original thresholds restored
(the cloud's host-only HOME shortcut was not used). Settings was also re-run
standalone (`evidence/w6-diag-groups`, `w6-diag-groups2/3`) with the same
strict result.

## Apps/Nav current lead

- `InternetApplication` complete ClientBroker registration and
  `onRegisterApplication`, creates its EGL/PBUFFER surface, then stops before
  `registerScreen`; `shm.screens.uifwk.ovip` slots stay 0.
- Cloud RE is right that the app waits for the master's `sgnShowMainScreen`
  (`ClientBroker::notifyShowMainScreen`), and no `sgnShowMainScreen` appears on
  the bus in our runs.
- The HMI itself calls `sltMainScreenActive`; apps call
  `sltApplicationIdAvailable`/`sltMainScreenActive`. The missing step is the
  master's LUC app start. `show_master_or_reclick` now tries the stock
  `sltLUCEnable` broker method (env `NAC_TILE_MASTER_LUC`, default 1) and logs
  the reply; probe in flight (`evidence/w6-apps-luc1`).

### Apps/Nav probes tried (all real boots, all negative so far)

- `evidence/w6-apps-luc1`: `sltLUCEnable` is accepted by the real master
  (method return), but no `sgnShowMainScreen` appears and the app still
  registers 0 shm.screens slots. The app log ends after
  `NAC_QT_NATIVE_INTERFACE_FALLBACK` + `PortalBrowserService` RequestName.
- `evidence/w6-apps-nsm1`: enabling `NAC_RT_NSM_DRIVE=1` in the combined lane
  makes the master never own `org.ovip.uifwk` (`NSM_DRIVE_TIMEOUT`,
  `sltLUCEnable` -> ServiceUnknown), so that drive must stay off in this lane.
- Net: Apps/Nav remain blocked on a stock master LUC/show trigger. The four
  working tiles use shipped domain `slt*Show*` methods; Apps/Nav have none, so
  their path genuinely is master `notifyShowMainScreen` after LUC app start.

## Status-bar composition experiment (2026-11-26)

- Root cause refined: under `minimalegl` every `QQuickWindow` swaps through the
  same EGL surface (`surface=0x...` identical in every render trace), so the
  status-bar windows never get an `afterRendering` pass of their own and the
  swap-hook readback is black. The frame's sidebar art is the main-window
  background, not the status-bar QML.
- Working path found: `QQuickWindow::grabWindow()` reads the real window scene.
  In the diagnostic lane it fired for the RW sidebar
  (`evidence/w6-grab3`: `NAC_RT_STATUSBAR_GRAB window=... 1920x720 stride=7680`)
  and the composited frame showed a real status-bar QML icon (settings gear) —
  proof that grabbed QML pixels can reach the NACF frame. QImage is stored
  top-down and status-bar surfaces are cropped to 320 px and placed
  left/right from `role` (3/4).
- Stock lane: the sidebar windows do not receive `afterRendering` at all, and
  calling `grabWindow()` from inside `eglSwapBuffers` re-enters the renderer on
  the shared surface and crashed `HMIInternalApplication`
  (`crash.HMIInternalAppl`, `evidence/w6-stock-grab4`, 1 failed unit). That
  call was reverted; stock run `w6-stock-grab5` re-verified stable (0 failed
  units).
- Next statusline step: a safe GUI-thread grab trigger (QML/QTimer/invokeMethod
  hook) after the status-bar screens are shown, then re-check for clock/temp
  text. The `grabWindow` + compositor plumbing is in place.

- After gating the grab path behind `NAC_RT_GRAB_STATUSLINE=1`, the stock lane
  was re-verified stable: `evidence/w6-stock-stable` = `REPORT_DONE`,
  `FAILED_COUNT n=0`, stream + frames, sidebars attach. Default stock
  acceptance is back to the verified baseline; the grab experiment is opt-in
  only.

## Round-2 probes (2026-11-26)

### Xvfb root capture (statusline alternative) — blocked
- Added opt-in `libNacX11Grab.so` (`emulator-rt/guest-src/nac_x11_grab.c`,
  started by `services.d/95-x11-grab.sh`, env `NAC_RT_X11_GRAB=1`,
  `NAC_RT_X11_STREAM=1` streams `/tmp/nac-x11.rgb` via a bridge thread).
- `XOpenDisplay(:0)` succeeds (`NAC_X11_GRAB display=open`), but
  `XGetImage(root,1920x720)` **never returns** while the HMI is live
  (`evidence/w6-x11-1/2/3`: no `image=ok` marker). The X server's only client
  is the EGL/minimalegl renderer, so a blocking image read on the root is not
  usable here. The path stays opt-in/off by default; default lane unchanged.

### Apps/Nav LUC path — RE lead found
- `UIFwkMasterProcess` registers a `org.genivi.NodeStateManager.LifeCycleConsumer`
  adaptor (`LifeCycleConsumerAdaptor`) and has `sgnBeginLUCRegistration` /
  `FinishLUCRegistration`; NSM calls `LifecycleRequest(u Request, u RequestId)`
  on the registered consumer. That is the missing master show trigger
  (`sgnBeginLUCRegistration` -> `HMIMaster::startLUCApp` ->
  `ClientBroker::notifyShowMainScreen`).
- Next: find the master's registered bus name/path and the NSM
  `LifecycleRequest` enum values (NSM binary strings: `NsmcLucRequired`,
  `lifecycle-request`), then call `LifecycleRequest` directly and watch for
  `sgnShowMainScreen` + `shm.screens` slots.

### Statusline summary
- Grab path proven but no safe GUI-thread trigger yet: `grabWindow()` from
  swap/afterRendering crashes the HMI; XGetImage blocks; the compositor
  plumbing (`comp_store_qimage`, role crop/placement) is in place behind
  `NAC_RT_GRAB_STATUSLINE=1`.

### Round-2 negative results (kept honest)
- `grabWindow()` from the `sendPostedEvents` GUI-thread hook also crashed the
  stock HMI (`evidence/w6-stock-grab6`, `ovip-sys-hmi-uifwkappprocess` failed).
  All three grab triggers (swap, afterRendering, sendPostedEvents) are fatal
  under this minimalegl/Qt 5.5 setup; the opt-in flag stays off and the stock
  lane was re-verified stable with it off. The compositor grab path is not a
  viable statusline fix without a different renderer.
- Gentler NSM drive (`SetApplicationMode 4` -> `SetNodeState 3/5` ->
  `SetSessionState 2`) after master ownership returned normally
  (`evidence/w6-apps-luc2`) but still produced no `sgnShowMainScreen` and
  0 `shm.screens` slots. Needs the actual NSM LifeCycleConsumer request path,
  not the public state setters.

## Round-3 (2026-11-26) — systemd1 shim for the stock NSC

- Root cause of apps/nav: the real `systemd --user` segfaults on this 3.10
  kernel, so the stock Node Startup Controller cannot start its `luc@` units
  and never drives NSM to LUC registration; the master therefore never emits
  `sgnShowMainScreen`, and Internet/Navigation never register a screen
  (`shm.screens` slots stay 0).
- Added `emulator-rt/guest-src/nac_systemd_shim.c` (built to
  `/tmp/nac/libNacSystemdShim.so`, started by `hmi-start.sh` when
  `NAC_RT_SYSTEMD_SHIM=1`). It owns `org.freedesktop.systemd1` and answers
  Manager `Subscribe`/`StartUnit`/`GetUnit`/`GetUnitFileState`; `StartUnit` on
  a `luc@<instance>.service` executes the stock `luc-client.sh <instance>`.
- Verified the shim owns the name and NSC reaches `Manager.Subscribe`
  (`evidence/w6-apps-shim2`, `w6-lucprobe2`: `NameHasOwner
  org.freedesktop.systemd1 -> true`, `NAC_SYSTEMD_SHIM call member=Subscribe`).
  NSC then stops; the next concrete step is to satisfy whatever it waits for
  next (likely Manager job signals / GetUnit behaviour) and observe the first
  `StartUnit luc@...`.
- Probe hooks added (opt-in, safe): `services.d/97-luc-drive.sh`
  (`NAC_RT_LUC_DRIVE=1`), `services.d/98-luc-probe.sh` (`NAC_RT_LUC_PROBE=1`).
