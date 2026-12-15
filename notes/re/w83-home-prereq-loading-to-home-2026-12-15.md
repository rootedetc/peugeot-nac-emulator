# W83/W84 — LOADING-to-HOME carousel prerequisites (offline investigation)

**Safety:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Offline only: no QEMU run, no firmware/QML/binary
bytes touched, no STATUS/GOALS/INDEX edit (lead-owned). This note synthesises
already-committed evidence and static decompilation; it claims no new runtime result.

**Branch caveat (read first):** this worktree HEAD is `c3cf401a` (W83 pan
evidence) on the integrated W82 diagnostics (`8fc40da2`). The W83 clip-ABI trace
(`96e4b49a`), the experimental FilterBlit-damage comparison (`dec5ea87`,
`08c19934`), the W84 strict-vs-mode-1 control (`464541b4`, `782803a8`) and the
offline GAL clip/store characterisation (`ac56a790`, branch
`rootedetc/w83-gal-clip`) are **not merged here** — they live on
`rootedetc/w84-contract` / `rootedetc/w83-gal-clip`. Citations below name the
branch commit for anything not on this HEAD.

## 1. What the prerequisite chain actually is (static, pinned)

Four distinct gates sit between a HOME press and six visible tiles. Conflating
them is what made W61–W82 hard to read:

1. **Master ingress / filter registration.** Vehicle frame `{0f,01,24,05,01}`
   on `/dev/vuc_key` → `CommandReader::readCommand` → `triggerCommand` →
   SSW/display filters → `ClientBroker::sgnInputCmdReceived` →
   `CCarouselHandler::sltInputCommandReceived`. The broker-only
   `sltForceInputNotification(0x24)` path builds byte[1]=0 and is vetoed by
   SSWFilter (source: `notes/re/home-0x20-rootcause-2026-12-12.md` §2;
   decomp `hmimaster-full.c` `triggerCommand`/`triggerFilters`).
2. **Launcher loading-panel branch (Master side, before/independent of the
   carousel handler).** `Launcher::processInputEvent(int,bool)` @0x3779bc3c
   (`decomp/hmimaster-full.c:39910–40315`): looks the command up in the
   KeysHandling hash (`this+0x18`); on the accepted path it `hkBoost`s /
   `skBoost`s and emits `sgnCloseLoadingPanel(2)` then `(1)` and clears the
   cached command (`this+0x10 = -1`); on the other path it emits
   `sgnShowLoadingPanel(panel)` and **caches** the command ID.
   `Launcher::loadingPanelWasHidden` @0x377960a0 scans zones for
   `ONOFF_0017_ModuleIsCharging`; `Launcher::triggerCachedKey` @0x377964ec
   re-emits `sgnInputCommand(cached)` only if zone 3 is not shown, else it
   re-watches zone 3. The InternalApp side is `sltShowPanel` case 0 →
   `showLoadingPanel` + `requestShow(ONOFF_0017_ModuleIsCharging)`
   (source: `notes/re/w66-shm-screens-rootcause-2026-12-13.md` §Loading panel,
   `notes/re/w68-carousel-disasm-2026-12-13.md` §2).
3. **Carousel UserOn gate (InternalApp side).**
   `CCarouselHandler::sltInputCommandReceived` @0x3790ca04
   (`decomp/libHMIInternalApplication.c:12130–12340`) returns immediately if
   `this[0x54]==0`; only then, for `getHmiCommand()==0x20`, does it call
   `ScreenManager::requestShow(this+0xc)` (the saved `HMI_2115` ID).
   `this[0x54]` is set to 1 only by `onEnterUserOnState` @0x3790d2f0, called
   from `applicationStarted` @0x3790619c (decomp lines 8080–8131, 12468–12519).
4. **Runup marker ≠ UserOn.** `setRunupComplete` @0x37906cb4 creates
   `/tmp/uifwk.internalapp.runup_complete` from exactly two callers (player
   state 0; `zonesChanged` zone-0-shown + black-panel absent). The file helper
   latches before `QFile::open` and ignores failure, so marker presence/absence
   proves neither UserOn nor HOME acceptance (source:
   `notes/re/w68-runup-carousel-2026-12-13.md`, `w68-carousel-disasm` §1).

Separately, the Master LUC fallback is a **settings-shaped** gate:
`sltLucTimedOut` → if zone 0 hidden, `fallbackLUC` scans BrokerDescriptors for
a configured fallback name; match → `notifyShowMainScreen`, exhaustion →
`showInternalPanel(0)` (panel-0 fallback) (source: `w68-carousel-disasm` §2).
Panel 0 is therefore the expected visible outcome when the fallback target
(SettingsHMI, per `notes/re/w71-carousel-settings-2026-12-13.md`) is not
registered/owned — without any carousel involvement.

## 2. What W83/W84 evidence proves, gate by gate

### Gate 1 (registration/filter): solved in the W83 configuration — do not re-chase

- W82 combined candidate (`9d7f3f53`, board `notes/STATUS-2026-12-14.md`):
  both numeric HOME rows retained at both scans, matched emissions, listener
  recorded 2 signals; still `pass=false`, no visible carousel.
- W83 render run (`evidence/w83-render-2026-12-15/result.json`, base
  `8fc40da2`, slot 4): “Both filters accepted and both commands reached
  CCarouselHandler” (DLT ticks 512790 / 514727 / 631468), `home_signals=2` in
  the pan run (`evidence/w83-pan-2026-12-15/result.json`). The empty-filter-list
  era (W80/W81, `STATUS-2026-12-13.md` §§Wave 80–81) is closed for this lane
  configuration (reply-capable helper + HOME retry after runup marker).

### Gate C (emulator GAL/virtualization boundary): explains blackness, not panel choice

- W83 pan (`evidence/w83-pan-2026-12-15/README.md`, `centre.csv`,
  `lcdif.csv`, `scanout.csv`; base `ce2f03c3`, slot 4): all 13 centre
  FilterBlits had coloured sources (14,112 then 7,175 px) but page 1
  (`dst_top=0`, CUR_BUF `0x45c46000`) stayed black while page 0
  (`dst_top=720`) retained the pixels; the pointer-only probe on page 0
  visually shows the stock LOADING panel. Loss is localised to the software
  composition path **before scanout**.
- W83 clip-ABI trace (branch `rootedetc/w84-contract` `96e4b49a`,
  `evidence/w83-clip-abi-2026-12-15/README.md`): events 1–2 set page-1 then
  page-0 clips; all 59 FilterBlits retained event 2's clip; all 29 page-1
  calls had zero vertical overlap with it. The stock plugin's FilterBlit
  callsite (@0x6a60) never calls `SetClipping` — the shim's single sticky
  `g_2d.clip` (left by the previous Blit helper, plugin @0x569c–0x5718) is the
  suspect. Offline characterisation, still unmerged:
  `rootedetc/w83-gal-clip` `ac56a790`
  (`notes/re/w83-gal-clip-store-2026-12-15.md` on that branch): clip-space /
  page-offset mismatch and sticky-clip mechanisms both reproduce the loss
  offline; neither is proven as *the* runtime cause.
- W84 control (branch `rootedetc/w84-contract`, `464541b4` + `782803a8`,
  `evidence/w84-strict-2026-12-15/README.md`): with
  `NAC_STOCK_GAL_FILTER_DAMAGE=strict`, all 29 page-1 destinations lacked
  bounded markers and scanout went black pre-input (`pass=false`); with mode
  `1`, both pages showed identical centre content and the P0 witness passed
  its input rule — but the content was LOADING pre-click and **“Empty list”**
  (Notification Center) post-click, `home_signals=2`, **no six tiles in either
  arm**.

Inference boundary: the GAL clip defect is emulator-side virtualization
boundary (`nac_gal_soft2d.c`, software libGAL in place of `/dev/galcore` +
Vivante; see `notes/re/nac-w4-hardware-boundary-inventory-2026-12-12.md` §1
and `notes/re/winston-fbdev-design-2026-12-12.md`). Fixing visibility (mode 1)
changed *whether* the centre is seen, not *what* the stock stack chose to
show. Any further prerequisite experiment run under strict/default clipping
is uninformative about gates 1–3 because the centre is black regardless.

### Gates 2–3 (loading transition / UserOn / fallback): still open, now isolated

With visibility fixed (mode 1), the stock stack's visible sequence is
LOADING panel (14,112 px) → touch → Empty list (7,175 px). No run in
W83/W84 shows a counted `requestShow(HMI_2115)` followed by retained tiles on
the native lane, and none records the `UserOn` byte, `applicationStarted`,
`sltLoadingPanelWasHidden`, or `triggerCachedKey` replay. The DLT strings
behind the W83 render summary (“command 1, sltShowLoadingPanel(), command 2”)
are not preserved verbatim in the committed evidence — their exact mapping to
`sgnShowLoadingPanel` / `sgnCloseLoadingPanel(1|2)` / cached-command replay is
**unknown** and must be captured as strings next time, not paraphrased.

Prior partial discriminators, all confounded or indirect:

- W73 (different slots, board `STATUS-2026-12-13.md` Wave 73 table):
  Settings-prestart-only → Notification Center “Empty list” (338,224 pre-lit
  px); NSM-advance-only → “The module is loading” (4,130 pre-lit px). Different
  slots/timing, and neither arm had the W83 HOME-trace configuration, so these
  do not separate settings from NSM.
- W70/W71 consoles (`notes/re/w70-useron-6tile-2026-12-13.md`,
  `w71-carousel-settings-2026-12-13.md`): `GetNodeState=2` (BaseRunning),
  `HmiSessionState=3`, no node-3/5 sample, no `UserOn` observation, no runup
  marker in some runs; SettingsHMI ownership unrecorded. The guarded NSM
  advance now exists in `emulator-rt/guest/stock-overlay/stock-home.sh`
  (read/`GetApplicationMode` check, steps 2→3→4→5 with readback, gated by
  `NAC_STOCK_NSM_ADVANCE=1`, lines ~211–251) — but W83/W84 all ran with
  `NAC_STOCK_NSM_ADVANCE=0 NAC_STOCK_VUC_PERSIST=0`.
- Persist/settings-data: `/dev/persist` was absent in all W83/W84 runs
  (tmpfs `/Data`), so persisted LUC context is empty and `luc-nsc.sh` falls
  back to NSC (per w70 note). VUC/persist opt-in is a confounded arm: W73/W74
  showed a `udevadm settle` race and boot-stall past `REPORT_BEGIN`
  (`STATUS-2026-12-13.md` §§VUC/persist startup). It must not be varied in the
  same experiment as NSM/Settings.

## 3. Hypotheses, stated so each can lose

- **H-signal (missing lifecycle/UserOn):** NSM never leaves BaseRunning(2) in
  the native lane, `applicationStarted`/`onEnterUserOnState` never fires,
  `this[0x54]=0`, so even an accepted HOME (gate 1 passed, handler entered)
  cannot reach `requestShow(HMI_2115)`. Prediction: guarded NSM advance to
  FullyOperational(5) changes handler outcome; Settings prestart alone does not.
- **H-settings (missing fallback target):** SettingsHMI is not owned/registered
  as a broker descriptor when `sltLucTimedOut`/`fallbackLUC` runs, so the
  Master exhausts the descriptor scan and requests `showInternalPanel(0)`
  (LOADING/internal panel) instead of `notifyShowMainScreen`. Prediction:
  `NAC_STOCK_SETTINGS_START=1` makes the fallback name match; visible outcome
  changes toward carousel/Settings; NSM alone does not.
- **H-loading (loading-panel lifecycle never completes):** HOME is accepted
  but routed through `processInputEvent`'s loading branch — panel shown,
  command cached at `this+0x10` — and the hide/replay leg
  (`sltLoadingPanelWasHidden` → `HMIMaster::loadingPanelWasHidden` →
  `triggerCachedKey`, gated on zone 3 not shown) never completes, so the
  cached HOME never replays as command 32 to the carousel handler.
  Prediction: neither NSM nor Settings arm produces tiles; DLT shows
  `sgnShowLoadingPanel` after HOME with no following hide/replay/`requestShow`
  sequence, in every arm.
- **H-virtualization-only:** already refuted as a *sufficient* explanation by
  W84 mode 1 (content visible on both pages, still no tiles). It remains a
  necessary control condition: centre visibility must be fixed (mode 1) for
  any of the above to be observable.

## 4. Concrete next experiment (one gated slot, 2×2 factorial, passive logging)

**Base:** `rootedetc/w84-contract` tip `782803a8` (contains mode-1
`dec5ea87` + strict control `464541b4`), or cherry-pick those two onto
`8fc40da2`. Do not start from `c3cf401a` alone — it lacks FILTER_DAMAGE.

**Constant across all arms** (from
`evidence/w83-filter-damage-2026-12-15/command.sh` on that branch, slot 3,
click `(109,142)` = left apps bar, the W84 Empty-list baseline):

```sh
NAC_STOCK_GAL_FILTER_DAMAGE=1 NAC_STOCK_GAL_TRACE=1 NAC_STOCK_HOME_CALL=1 \
NAC_QEMU_SLOTS=10 NAC_QEMU_MAX_HOST_SLOTS=3 NAC_QEMU_SLOT_PREF=3 \
NAC_STOCK_GAL_SHIM=1 NAC_STOCK_GALCORE_STUB=1 NAC_STOCK_LVDS=1 \
NAC_STOCK_INPUT=1 NAC_STOCK_MT_TOUCH=1 NAC_STOCK_HOME_PLUGIN=1 \
NAC_STOCK_HOME_TRACE=1 NAC_STOCK_HOME_BUS=1 NAC_STOCK_HOME_RETRY=1 \
NAC_STOCK_VUC_WATCH=1 NAC_STOCK_VUC_PERSIST=0 \
sh tools/qemu_gate.sh python3 "$out/probe.py" --out "$out/witness" \
  --deadline 360 --click-x 109 --click-y 142
```

Sequential same-slot arms, varying **only** the two candidate prerequisites
(repeat A0 at the end as a drift check; W84 timing was uncontrolled, so
interleaving matters):

| Arm | `NAC_STOCK_NSM_ADVANCE` | `NAC_STOCK_SETTINGS_START` | Discriminates |
|---|---|---|---|
| A0 | 0 | 0 | baseline replicate (expect LOADING → Empty list) |
| A1 | 1 | 0 | H-signal |
| A2 | 0 | 1 | H-settings |
| A3 | 1 | 1 | interaction / both-missing |

**Passive measurements per arm** (existing observers only; no forcing of
NodeState beyond the already-guarded stock-home.sh advance, no UserOn/runup
synthesis, no direct `requestShow`, no persist writes):

1. HOME trace plugin: both rows retained? scans emitted? (regression check only)
2. Bus listener: `home_signals` count; `NAC_HOME_BUS_ARMED`/owner/end markers.
3. DLT window HOME−5 s … HOME+15 s, **verbatim strings retained**, searching:
   `sltInputCommandReceived`, `applicationStarted`, `onEnterUserOnState`,
   `sgnShowLoadingPanel`, `sgnCloseLoadingPanel`, `loadingPanelWasHidden`,
   `triggerCachedKey`, `sgnInputCommand`, `requestShow` (with screen ID —
   `HMI_2115` vs `ONOFF_0017_ModuleIsCharging` vs `SETTINGS_0004`),
   `showInternalPanel`, `notifyShowMainScreen`, `fallbackLUC`.
4. Lifecycle readbacks already logged by stock-home.sh: `GetNodeState` /
   `GetApplicationMode` before HOME and after each NSM step; Settings owner
   (`NAC_STOCK_SETTINGS` markers) and broker descriptor presence for the
   fallback name; runup file mtime before/after HOME.
5. Frames: centre RGB px + hashes per captured page with LCDIF `CUR_BUF`
   bracket (W84 frames.csv/filter.csv method), so a black centre is never
   mistaken for an upstream decision again.

**Decision rules:**

- A1 (or A3) tiles + `requestShow(HMI_2115)` delta, A0/A2 unchanged →
  H-signal supported; H-settings refuted as sole cause.
- A2 (or A3) tiles/`notifyShowMainScreen`, A0/A1 unchanged → H-settings
  supported; check descriptor list confirms the mechanism, not just outcome.
- A3 only → both prerequisites were independently necessary; keep both opt-ins.
- No arm tiles, and DLT shows show-loading → no hide → no cached replay →
  H-loading supported: the next experiment becomes panel-hide provenance
  (who emits the InternalApp hide signal for `ONOFF_0017`, and which zone
  state `triggerCachedKey` is waiting on), **not** more HOME presses or
  registration tracing.
- Any arm where centre is black on the scanned page invalidates that arm
  (virtualization control failed); rerun is a new arm, not evidence.

**Explicitly out of scope for this experiment:** VUC/persist on/off (separate
boot-stall confound), direct `nac_hmi_trace.h` carousel-test hooks
(`onEnterUserOnState`/`openCarousel` forcing, used only by the run-real lane —
see `w71-carousel-settings` §Why run-real opens HOME), and any change to
stock GAL clip semantics beyond the already-isolated mode-1 diagnostic.
Mode 1 stays opt-in/experimental; this experiment uses it as a visibility
control, not as a proposed default.

## 5. Source index

- Boards: `notes/STATUS-2026-12-14.md` (W80–W82 HOME chain, safety flags),
  `notes/STATUS-2026-12-13.md` (W61–W81 detail, W73 NSM/Settings arms).
- W83 evidence on this HEAD: `evidence/w83-render-2026-12-15/result.json`
  (handler reached, centre sources all zero-centre-RGB in WHD captures),
  `evidence/w83-pan-2026-12-15/{README.md,result.json,centre.csv,lcdif.csv,scanout.csv}`.
- W83/W84 evidence on `rootedetc/w84-contract` (`782803a8`):
  `evidence/w83-clip-abi-2026-12-15/`, `evidence/w83-filter-damage-2026-12-15/`,
  `evidence/w84-strict-2026-12-15/`; offline GAL analysis on
  `rootedetc/w83-gal-clip` (`ac56a790`).
- Static: `decomp/libHMIInternalApplication.c` (8080, 12130, 12468),
  `decomp/hmimaster-full.c` (triggerCommand ~13965–14122, processInputEvent
  39910, loadingPanelWasHidden 36560, triggerCachedKey 36718),
  `notes/re/home-0x20-rootcause-2026-12-12.md`,
  `notes/re/w64-astra-carousel-rootcause-2026-12-13.md`,
  `notes/re/w66-shm-screens-rootcause-2026-12-13.md`,
  `notes/re/w68-carousel-disasm-2026-12-13.md`,
  `notes/re/w68-runup-carousel-2026-12-13.md`,
  `notes/re/w70-useron-6tile-2026-12-13.md`,
  `notes/re/w71-carousel-settings-2026-12-13.md`,
  `notes/re/w72-nsm-carousel-2026-12-13.md`,
  `notes/re/nac-w4-hardware-boundary-inventory-2026-12-12.md`,
  `notes/re/native-stock-os-gaps-2026-12-12.md`.
- Code: `emulator-rt/guest/stock-overlay/stock-home.sh` (guarded NSM advance,
  runup-gated HOME retry), `run-native-qemu.sh` (`NAC_STOCK_NSM_ADVANCE` /
  `NAC_STOCK_SETTINGS_START` validation, lines ~186–246).

No runtime claim is made by this note. `pass=false` stands for carousel
acceptance on the native lane until a gated run shows retained six-tile
`HMI_2115` content on `/dev/fb0` scanout.
