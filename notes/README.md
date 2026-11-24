# notes/ — index

Everything written down about the Peugeot NAC (Wave 3 HW, Wave 4 SW `44.07.33.32`)
investigation. Start here, then open the file for the topic you need.

| File | What it is |
|---|---|
| `../REPORT.md` | **Top-level report** for the owner: unit identification, what can/cannot be done, the USB-serial root exploit, QEMU emulation summary, safety rules, next steps. |
| `FINDINGS.md` | Verified facts ledger: firmware download/decrypt, hashes matching community pins, signature chain (CMS/SWL) disassembly evidence, hardware facts, links. |
| `EMULATION.md` | Emulation guide: which QEMU scripts boot what, images, DTB details, gotchas. |
| `REALTIME-EMU.md` | **Runtime emulator: usage + honest limitations.** How to run the visible AppKit emulator, the carousel modes, what is verified end-to-end, what remains diagnostic-only. Read the "Stock boot versus the stock display" section before claiming anything is a real car boot. |
| `NAC-CAROUSEL-INPUT-ABI.md` | **Reverse-engineering record for UI input.** Exact symbol addresses, Qt 5.5 ARM32 ABI facts (QList/QEvent/QMouseEvent layouts, activate overloads), why raw QML mouse events never reach tiles (BaseScreen input gate + winston/InputEvents command channel), the uikit activation chain, the `applicationChanged` native witness, interposition rules (incl. the `dlsym(RTLD_NEXT)` local-scope trap), asset staging, evidence index, open follow-ups. |
| `PROJECT-STATUS.md` | Status tracker: what is done, the "runtime payload menu" feature concept/architecture, remaining tasks, safety invariants. |
| `PAYLOAD-MENU.md` | Phase 3 build notes for the runtime payload menu (agent, payloads, telecoding store pinned). |
| `PHASE2.md` | Safety-first plan: reversible runtime mods, AA/CarPlay fullscreen, USB ports, telecoding, browser channel. |
| `HANDOFF-PROMPT.md` | The prompt used to hand the emulator task to another model (historical; reflects the state at 2026-11-22 12:33, before the carousel input work finished). |
| `HANDOFF-PROMPT-2026-11-23.md` | **⭐ PASTE-READY HANDOFF PROMPT** for the next agent/model. Self-contained: mission, real-not-fake contract, safety rules, reading order, what works / what is broken (the two r19 blockers with exact evidence), what not to redo, environment gotchas, first commands, expectations. |
| `STATUS-2026-11-23.md` | **⭐ CURRENT WORK STATUS / HANDOVER — READ FIRST.** Self-contained: verbatim user intent, exact state at handover, the two open combined-lane blockers with evidence, tooling gotchas, queued agent work, exact first commands, real-vs-debug authenticity ledger, ordered remaining work. |
| `REAL-APPS.md` | Real-app launching investigation. **§3h = the 8-layer root cause** (AFW extension/DB chain, `pclInitLibrary`, eavesdrop impossibility, `t((i)(i)ay)`, iterator + `read_write_dispatch` bugs, helper lifetime). **§3i = the r18 BREAKTHROUGH** (first real MediaApp QML pixels, `evidence/r18/app-live.png`). |
| `RE-REGDONE.md` | The AFW `onRegisterApplication` / "registration done" handshake: exact D-Bus surface, `CallerReference` delayed reply, app-side async `callWithCallback`, master side, and the lane failure + fix recipe. |
| `RE-CALLERREF.md` / `RE-CALLERREF2.md` | Why the AFW logs `Cannot relay signal … CallerReference`. **It is a red herring / non-fatal** — `CallerReference` is registered via plain `QMetaType::registerNormalizedType` and never gets `registerMarshallOperators`; the direct Qt connection still runs. |
| `RE-HMIAFKW.md` | Where the `com.ovip.afw.HmiAfwk.*` interfaces should be published (QSF path convention), the provider (UIFwk master + `libHmiAfwkService.so`), and the trigger sequence (NSM mode-3/LUC + broker `allocateBroker` / `sltStartSession(b:1)` / `setHMIInternalAppId`). |
| `RE-STATUSLINE.md` | Status-line group visibility + data-provider chain (`sltAddStatusLineGroup` → `StatusLineSharedMemory` → `CStatusLineGroupsController` → `sgnTimeGroupVisibile` → `StatusLineApi` → QML `GroupLoader`), the QSF system DB, CarInfo datetime, temperature. **Appendix (2026-11-23): external cross-ref to `CStatusLineManager::isStatusLineAllowed() @0x378fdea0`.** |
| `RE-APPSHOW.md` | Tile click → real app screen D-Bus chain (`ScreenManager::requestShow` → `/ScreenManagerServer` → `sgnShowMainScreen`), full app inventory (bus name / unit / binary / domain iface / QML root), and winston `viv-output` compositor feasibility. |
| `RE-HANDSHAKE-FIX.md` | Implementation-level fix report for the registration reply: eavesdrop source analysis, reply-tracking verdict, verified `t((i)(i)ay)` signature, iterator bug, `BecomeMonitor` attempt, app-exit analysis. |
| `BOOT-LANE.md` | Guest boot-lane implementation record: AEC/persistence writable staging (16 paths incl. `/Data/mnt-wt`), DLT capture fix, one-shot regreply guard, the `NAC_RT_MODE=combined` lane, all new `NAC_RT_*` markers. |
| `VIEWER-MULTISTREAM.md` | Host multi-stream viewer: port/name convention (5555→hmi, 5556→app0…), WHD compositing rules (sidebars from hmi, centre from focused app), focus/click API, 49-assertion self-test, backwards compatibility. **Update 2026-11-24:** a full-frame app stream is cropped from `x=0..1280` (real app content, r18) and placed at `[320,1600)`. |
| `COMBINED-AUDIT.md` | Independent r19 audit: the app capture-gate proof (`NAC_RT_CAROUSEL_TEST` inherited, no carousel window in an app), the env matrix, and the fontconfig shared-cache analysis. |
| `COMBINED-LANE-FIX.md` | **r20–r22 fixes:** app capture gates, font-prewarm + HMI-first serialisation, the stock `InternetHMIGroupPlugin` SIGSEGV and RAM-only group-plugin filter, COMPOSE/STATUSBAR decoupling, idle input heartbeat, stock visual asset staging, viewer crop. Exact markers + honest limits. |
| `TILE-APPS-PLAN.md` | Verified six-tile map (DS skin), per-app bus/object/show methods, the `nac-tile-apps.sh` and `nac_tile_router.py` designs, risks/unverified list. |
| `EMULATION-GUIDE.md` | **User-facing guide:** `./run-real.sh`, controls/tile map, real-vs-debug ledger, evidence, safety, honest limits, troubleshooting. |
| `RE-VIV-SHIM.md` | Real `winston` / `libwlxs-viv-output.so` LD_PRELOAD shim RE + prototype (`decomp/viv-shim/`). Exact 32 `gco*` imports, 6 `/dev/fb0` ioctls, 0 plugin galcore ioctls. **Verdict: PARTIALLY achievable** — compositor startup high-confidence, real app pixels gated on `wl_shm` vs `wl_viv` buffer type. |
| `EXTERNAL-FULLSCREEN-LAB.md` | **Index + verdict** for the externally supplied `NAC_Fullscreen_Lab_44.07.33.32` bundle. It is a portable subset of the Steprant AA-fullscreen repo **already cloned in `repos/` and already integrated** into our payload lane; byte-identical to our firmware; nothing to re-stage; does not fix the current blockers. |
| `EXTERNAL-LAB-ARM-VERIFY.md` | Hash/size proof that both target `.so`s are byte-identical to our rootfs, `verifica.py` replication, and ARM BEFORE/AFTER disassembly **with stock function names** (`AAutoHMIUIFwkAdaptor::getVisibleArea`, `AAutoHMIScreenManagerAdaptor::getVisibleArea`, `AAutoHMIUIFwkAdaptor::sltScreenSize`, `CStatusLineManager::isStatusLineAllowed`). |
| `EXTERNAL-LAB-GITHUB.md` | The Steprant repo at the pinned commit with 58 URL citations, progress beyond the pin, the `repos/` survey, and the provenance/source set (`fonti.json`, `installazione_v4/fonti_v4.json`, `docs/SOURCES.md`) that the bundle references but omits. |
| `EXTERNAL-LAB-INTEGRATION.md` | VALUABLE / NOT-VALUABLE table for the external bundle, exact our-file paths, safety prohibitions, and an honest verdict against each open blocker. |
| `TASK3-PAYLOAD-LANE-MEMO.md` | Payload-lane implementation memo; records `PAYLOAD WITNESS PASS (real)` and the exact AA-candidate hashes. |
| `PAYLOAD-MENU-EMU.md` | Runtime payload menu: architecture, the SETTINGS → PATCHES & PAYLOADS page, geometry, nine-row layout, witness notes. |
| `NAV-PAYLOADS-EMU.md` | Native carousel tile navigation + payload page: exact GUI-thread chain, evidence, env knobs. |
| `REAL-COMPOSITOR.md` | Real-window WHD compositing: how the stock `ScreenManager::requestShow` screens are placed at `ScreenAreas.ini [WHD]` geometry. |
| `EXPLOIT-AND-PAYLOADS.md` | USB-serial overflow / payload delivery research record. |
| `FINDINGS.md` | Verified facts ledger: firmware download/decrypt, hashes matching community pins, signature chain (CMS/SWL) disassembly evidence, hardware facts, links. |
| `EMULATION.md` | Emulation guide: which QEMU scripts boot what, images, DTB details, gotchas. |
| `PROJECT-STATUS.md` | Status tracker: what is done, the "runtime payload menu" feature concept/architecture, remaining tasks, safety invariants. |
| `PAYLOAD-MENU.md` | Phase 3 build notes for the runtime payload menu (agent, payloads, telecoding store pinned). |
| `PHASE2.md` | Safety-first plan: reversible runtime mods, AA/CarPlay fullscreen, USB ports, telecoding, browser channel. |
| `HANDOFF-PROMPT.md` | The prompt used to hand the emulator task to another model (historical; reflects the state at 2026-11-22 12:33, before the carousel input work finished). |

**Evidence** lives outside `notes/`: `evidence/r12` … `evidence/r24`
(`evidence/r18/app-live.png` is the first real-app frame;
`evidence/r22/03-app-open.png` is the combined lane with real WHD sidebars +
real Media QML; `evidence/r24/02-media-open.png` is the tile-router lane:
click → shipped app starts on demand → real sidebars + app).
**Deep RE artefacts** live under `decomp/` (`appshow/`, `afw-callerref/`,
`regdone/`, `statusline/`, `hmiafek/`, `viv-shim/`).

## Quick commands (from the workspace root)

```sh
./run-real.sh            # REAL WHD OS + real apps, clickable (combined lane)
./run-real.sh --app      # single real MediaApp lane (no HMI sidebars)
./run-carousel.sh        # genuine factory UI, live mouse-as-touch, native macOS window
./run-carousel-test.sh   # automated click witness, prints WITNESS PASS / FAIL
./run-visible-emu.sh     # firmware QtWebKit offline menu (portal mode by default)
./run-visible-emu.sh --mode probe   # GL/EGL smoke test
```

## Ground rules that keep this safe

- No NAND/eMMC flashing, no unsigned SWL, no bootloader/OCOTP writes — everything
  runtime-only (tmpfs / unionfs / cfg / telecoding / browser).
- `firmware/` and `repos/` are read-only inputs; all emulator work lives in
  `tools/`, `emulator-rt/`, `notes/` and the `run-*.sh` wrappers.
- The emulator runs the **factory HMI under a diagnostic initramfs/chroot**; it is
  not a complete stock-systemd car boot. Do not describe it as one.
