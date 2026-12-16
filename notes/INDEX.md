# NOTES INDEX — which document is current vs historical

Rule: **current truth lives in `GOALS.md` + `notes/STATUS-<date>.md`.** Every
other note is either a lane reference (still useful) or a historical handoff
(kept for evidence, not for planning). If a lane note contradicts STATUS, STATUS
wins; fix the lane note or mark it historical.

## Moved to nac-exploit-lab (private), 2026-11-27

| Was | Now |
|---|---|
| `REPORT.md` | moved to nac-exploit-lab (private) — research investigation write-up |
| `notes/EXPLOIT-AND-PAYLOADS.md` | moved to nac-exploit-lab (private) — research memo |
| `poc/` | moved to nac-exploit-lab (private) — proof-of-concept scripts |
| `payload-menu/` | moved to nac-exploit-lab (private) — on-car guest-script lane (agent, guest scripts, build, emulator test driver) |
| `notes/PAYLOAD-MENU-EMU.md` | moved to nac-exploit-lab (private) — interactive menu architecture/verification |
| `notes/PAYLOAD-MENU.md` | moved to nac-exploit-lab (private) — on-car build notes + telecoding store |
| `notes/NAV-PAYLOADS-EMU.md` | moved to nac-exploit-lab (private) — nav/guest-script lane notes |
| `notes/TASK3-PAYLOAD-LANE-MEMO.md` | moved to nac-exploit-lab (private) — guest-script lane memo |
| `notes/FOM-POPUP-RUNBOOK.md` | moved to nac-exploit-lab (private) — popup runbook |
| `notes/USB-OVERFLOW-EMU-RUNBOOK.md` | moved to nac-exploit-lab (private) — device-model runbook |
| `notes/EXTERNAL-LAB-*.md`, `notes/EXTERNAL-FULLSCREEN-LAB.md` | moved to nac-exploit-lab (private) — external lab integration notes |

Do not need these for emulator work. Pre-split snapshots of `AGENTS.md`,
`GOALS.md` and `HANDOFF.md` are archived there too
(`archive/emulator-docs-pre-split-2026-11-27/`).

Historical notes below still name the old paths on purpose: they are the record
of what was touched at the time. When a *live* doc needs the material, point it
at nac-exploit-lab.

## Current / authoritative

| File | What it is |
|---|---|
| `GOALS.md` (repo root) | Canonical goals; **§0 G-list is the 1:1 bar**; DoD, capability ladder, repo strategy, operating rules, lanes |
| `notes/STATUS-2026-12-14.md` | **Current board (authoritative).** Carousel acceptance red. Waves 80–81 saw empty stock HOME filter lists. Wave 82 reached the stock guest report and the opt-in observer stopped on its opcode guard. |
| `notes/STATUS-2026-12-13.md` | **Historical/detailed evidence:** Waves 61–81 evidence detail. Waves 71–81 include empty HOME filter lists and the stop at unobserved broker forwarding; pass=false; superseded as the current board by 2026-12-14. |
| `notes/STATUS-2026-12-12.md` | **Prior board:** 2026-12-12 milestones — G2/D3 5-of-6 counted stock HOME passes, NavKit crash counters cleared to 0, CarPlay S3 service active + AEC `onLaunchApplication(5)` `rc=0` probe, Native QEMU LCDIF framebuffer verified live (sidebars; centre UI black) + unmodified stock systemd boot (17/20 units), Climate G4 keys live, Media G5 ownership, Wave 60 pivot to hardware-boundary virtualization, ~65% overall. |
| `notes/STATUS-2026-12-11.md` | **Prior board:** December 11 Waves 12–14, `mms.service` ownership breakthrough, and carry-forward queue. |
| `notes/STATUS-2026-12-10.md` | **Prior board:** December 10 waves and midnight wrap-up. |
| `notes/re/home-0x20-rootcause-2026-12-12.md` | **HOME/G2:** root cause of `hw_delta=0` for counted stock HOME on all five open tiles — master-side SSW filter veto of the force-input ingress; armed vehicle-frame discriminator and G8-compliant fix. |
| `notes/re/media-mms-launch-2026-12-10.md` | **Media:** `mms.service` multi-user closure gap and Slot 8 `ListDevices`/ownership analysis. |
| `notes/re/sidebar-double-gear-2026-12-10.md` | **Sidebar visual bug:** root cause of double-gear Settings icon on left bar (role-4 compositor placement). |
| `notes/re/carplay-emulator-plan-2026-12-10.md` | **CarPlay:** macOS QEMU USB probe, staged S1–S3 shim boundary, and real-iPhone passthrough verdict. |
| `notes/re/nac-w4-hardware-boundary-inventory-2026-12-12.md` | **Native Stock-OS / Hardware boundary:** Wave 4 inventory mapping display/GPU, touch, VUC/CAN, storage, audio/USB UDC, and stock systemd unit gaps to QEMU/kernel drivers. |
| `notes/re/native-stock-os-gaps-2026-12-12.md` | **Native Stock-OS `--stock-os` gaps:** live Slot 2 systemd-on-LCDIF boot findings and ranked P0–P5 hardware/kernel/compositor roadmap. |
| `notes/re/winston-fbdev-design-2026-12-12.md` | **Winston / Wayland fbdev design:** `libwlxs-viv-output.so` 32-symbol `libGAL` surface + Option B software `libGAL` shim & `/dev/galcore` plan for unmodified `wayland.service`. |
| `notes/re/vuc-sim-emmc-storage-2026-12-12.md` | **VUC / eMMC storage design:** `ntw.ko` `vuc_sim` + `rtpreg:/dev/vuc_can` + `Data-mnt-wt.mount` (`/dev/persist`) native QEMU boundary spec. |
| `notes/STATUS-2026-12-09.md` | **Prior board:** wave-5 results and the December 9 wrap-up. |
| `notes/STATUS-2026-12-08.md` | **Historical board:** full 2026-12-08 wave-4 investigation (kept, evidence intact). |
| `notes/b8-det-2026-12-08.md` | Opt-in deterministic single-client startup stub: offline evidence and gated A/B recipe. |
| `notes/STATUS-2026-12-07.md` | **Historical board:** full 2026-12-07 investigation (kept, evidence intact). |
| `notes/STATUS-2026-12-06.md` | **Historical board:** full 2026-12-06 investigation, portfolio verdicts and evidence pointers. |
| `notes/STATUS-2026-11-29.md` | **Historical board:** preserved investigation history and evidence, including later 2026-12-06 additions (§7); superseded by the current board. |
| `notes/STATUS-2026-11-28.md` | Previous board (historical detail for B1–B9 ancestry, drop-in fix, boot baseline) |
| `notes/FLEET-BRIEF-2026-11-29.md` | Rulebook for the 20-agent fleet: hard rules, gate/slot/port discipline, per-package scope |
| `notes/boot-2026-11-28.md` | Boot-speed lane: phase split, tb-size matrix, bench gate-wait fix, next targets |
| `notes/virtualization-2026-11-28.md` | Why ARMv7 cannot be hardware-virtualized on Apple Silicon; KVM/translator options; TCG+savevm verdict |
| `notes/alt-emulators-2026-11-28.md` | Alternative ARMv7/i.MX6 emulators and JITs: Dynarmic, Renode, SkyEye, Simics, gem5, Corellium; no faster path |
| `notes/instant-boot-review-2026-11-28.md` | Sol design review of savevm/loadvm: storage, stale streams, input/evidence, go/no-go |
| `notes/instant-boot-2026-11-28.md` | Instant boot: savevm/loadvm, pinned manifest, bounded stream reconnect |
| `notes/data-providers-2026-11-28.md` | Media/Settings/Climate/Internet data contracts; PCL factory-fixture write path |
| `notes/apps-2026-11-28.md` | Apps tile: LUC gate fixes, per-run results, HOME correction |
| `notes/home-bar-2026-11-28.md` | Physical quick-switch bar: mapping, stock input paths, HOME via 0x20, AC dependency |
| `notes/screen-tour-2026-11-28.md` | 505-entry screen manifest + fail-closed tour witness |
| `notes/carplay-display-profiles-2026-11-28.md` | CarPlay fullscreen/scale profile shim (`libNacCarPlayProfile.so`) |
| `notes/carplay-wireless-enablement-2026-11-28.md` | DIPO/Wi-Fi startup chain + telecoding key matrix |
| `notes/carplay-wireless-runbook.md` | Read-only real-unit recon, Bonjour test, gated reversible enablement |
| `notes/re/nds-map-2026-11-28.md` | NDS map contract, PSA.NKS role, owner-map staging helper |
| `notes/re/ice-mode-config-2026-12-10.md` | ICE-mode (non-EV) configuration: proven energy/hybrid telecoding keys, why the Drive tile shows the hybrid skin, opt-in PCL fixture + witness recipe |
| `notes/UX-LOGS-VEHICLE-2026-11-28.md` | ICE vehicle profile, EV-skip inventory, live log window and verbose mode |
| `notes/debug-2026-11-28.md` | Apps-witness code audit (stream-connect, RCU stalls, HOME verdict) |
| `notes/plan-2026-11-28.md` | Runtime verification plan: official package, B2/B4 session, capture recipe |
| `notes/fidelity-2026-11-28.md` | 1:1 fidelity audit: pixel provenance, 28-row screen matrix, fail-closed harness |
| `notes/re-2026-11-28.md` | HmiAfwk in-process correction, navcore provider, climate/media/settings D-Bus map, host-draw audit |
| `notes/STATUS-2026-11-27.md` | Previous board: verified state, blockers B1–B6, known traps (still the detail reference) |
| `notes/INDEX.md` | This file |
| `notes/CLOUD-AI-HANDOVER-2026-11-27.md` | Paste-ready generic handover prompt for a cloud AI + detail |
| `notes/MISTRAL-VIBE-HANDOVER-2026-11-27.md` | Mistral Vibe Cloud-specific paste-ready prompt (offline-first: REA/specs/code, runtime pending) |
| `notes/HANDOVER-DELTA-2026-11-27.md` | Session handoff log; **the "HANDOFF TO A LOCAL AI" block at the top is the newest session summary** (env recipes, next commands, traps), continuation blocks 4–5 below it |
| `notes/HANDOVER-DELTA-2026-11-28.md` | Sandbox bring-up + lane-health session (2026-11-28): QEMU/Zig without root, sbx boot bench 107.9 s, the 4-vCPU MTTCG RCU-stall/app-abort reproduction on Debian QEMU 10 and 7.2, and the patient SMP=1 recipe |
| `notes/MISTRAL-PROJECT-INSTRUCTIONS.md` | Standing project instructions for Mistral (put in project settings, applies every session) |
| `notes/UPSTREAM-WATCH-2026-12-16.md` | 16-project read-only ecosystem review (2026-12-16): 7 new NAC CarPlay/AA/camera/TMC/toolbox repos, `afu1986` renamed/expanded to `NAC-Carplay-AndroidAuto-fullscreen` (4 firmware profiles + AA), licensing watch (5 repos without license, `nac-shell-bridge` issue #1), security repos summarized high-level. Read-only; not emulator evidence |
| `notes/UPSTREAM-WATCH-2026-12-13.md` | CarPlay/NAC upstream assessment: `ludwig-v/catplay` (`0.34-mod`, dongle-side PSA NAC cluster/guidance/artwork relay & `viewArea`) and `afu1986/NAC-CarPlay-Fullscreen` (44.07.33.32 WHD 1920×720 binary/QML/`wl_ivi_shell` alpha-picking touch routing). Read-only context; not emulator evidence |
| `notes/UPSTREAM-WATCH-2026-12-12.md` | Latest ecosystem scan: `open-my-nac` (ESP32-S3 USB jailbreak, two descriptor geometries) and `psa_NAC-emulator` (GPT 3 MHz). Read-only; not emulator evidence |
| `notes/UPSTREAM-WATCH-2026-11-27.md` | Public ecosystem / upstream dependency scan; targeted benign commits-and-issues refresh dated 2026-12-06 at the top, with coverage limits |
| `notes/PROJECT-GOALS-2026-11-24.md` | Source-of-record: owner goals verbatim (§0), per-goal status history |
| `notes/END-TO-END-GOAL-2026-11-24.md` | Source-of-record: Definition of Done D1–D10 used by `GOALS.md` |
| `notes/EMULATION-GUIDE.md`, `notes/EMULATION.md` | How the emulator is put together and how to run/debug it |
| `notes/BOOT-LANE.md` | Lane/environment reference (paths, services, quirks) |
| `notes/BOOT-SPEED-2026-11-25.md` | Boot-time benchmark plan + results table (keep updating it) |
| ~~`notes/EXPLOIT-AND-PAYLOADS.md`~~ | moved to nac-exploit-lab (private) on 2026-11-27 |
| `notes/RE-LUC-CHAIN-2026-11-26.md` | RE dossier for the master/NSC/NSM/LUC/persistence chain (incl. recovered RCT format) |
| `REPOS.md`, `ASSETS.md`, `FIRMWARE.md`, `RELEASE-ASSETS.md` | Third-party inventory, required assets, firmware, release assets |
| `HANDOFF.md`, `README.md` | Entry points (HANDOFF has a 2026-11-27 START HERE block; older sections historical) |

## Waves 61–70 — native stock-OS / P0 lane notes (2026-12-12 → 2026-12-13)

For Wave 72 and Wave 73 runtime results and local witness paths, see
the [current P0 board](STATUS-2026-12-13.md#p0-stock-ui--touch--wave-73-verification).

Lane note → sanitized runtime summary in
`evidence/p0-native-lvds-2026-12-13/` (see that directory's `README.md` for the
run table and the W61–W70 sections; the Wave 70 sanitized evidence is
committed and the raw runs remain at `/tmp/w70-p0-slot*/result.json`). All of
these are offline RE / triage / design notes unless the row says otherwise;
none of them carries a runtime verdict of its own.

| Note | What it is |
|---|---|
| `notes/re/gal-physaddr-2026-12-13.md` | **Wave 61 (GAL):** review and correction of the 1 MiB-step synthetic GAL address allocator introduced by the white-producer fix, before real multi-surface compositing. |
| `notes/re/lcdif-vsync-2026-12-13.md` | **W62-F (display/kernel):** root cause of the `MXCFB_WAIT_FOR_VSYNC` timeouts (`CTRL1.VSYNC_EDGE_IRQ_EN`, bit 12) and the QEMU `imx6ul-lcdif` VSYNC model patch (`aa7fd015`). |
| `notes/re/w62-stock-wayland-timeline-2026-12-13.md` | **W62 (stock Wayland):** sanitized `--stock-os` Wayland / SurfaceManager / broker timeline with per-PID state transitions and session facts. |
| `notes/re/w63-centre-carousel-2026-12-13.md` | **W63 (centre UI):** why only the bare blue sidebars rendered on the Mesa lane — centre carousel `HMI_2115` and statusline widget root cause. |
| `notes/re/w63-mesa-client-audit-2026-12-13.md` | **W63 (client stack):** `libNacWaylandEgl` ABI pins and the multi-client audit of the Mesa softpipe client stack. |
| `notes/re/w63-wayland-input-2026-12-13.md` | **W63-J (input):** why the `usb-tablet` clicked nothing and the seat-bound (`/dev/input/nac-tablet0`) fix that followed. |
| `notes/re/w64-astra-carousel-rootcause-2026-12-13.md` | **W64 (HOME ingress):** the stock HOME ingress mismatch and why the centre stays blank (168 267 / 0 / 167 624 px recount). |
| `notes/re/w64-winston-input-caps-2026-12-13.md` | **W64-O (input):** Winston evdev capability classification, Qt5 touch/pointer handling, and the multitouch fix. |
| `notes/re/w65-centre-1280-2026-12-13.md` | **W65 (centre surfaces):** the 1280×720 centre surfaces are compositor-ready but upstream-empty; stock carousel show wiring. |
| `notes/re/w66-shm-screens-rootcause-2026-12-13.md` | **W66 (screens):** stock Wayland runup and screen ownership — the empty detached registry in `libHmiScreenManager registerScreen`. |
| `notes/re/w68-touch-triage-2026-12-13.md` | **W68-X (touch triage):** Wave 67 triage — bridge bound clean, `0..32767` scaling proven correct, click target had no widget, emits were unobservable; basis for the bounded `NAC_MT_TOUCH_EMIT` observability the Wave 68 runs use. |
| `notes/re/w68-runup-carousel-2026-12-13.md` | **W68 (HOME timing):** native HOME timing and the screen key; why the runup marker cannot diagnose the blocked branch. |
| `notes/re/w68-carousel-disasm-2026-12-13.md` | **W68 (disassembly):** offline ARM disassembly of `libHMIInternalApplication` / `libHMIMasterLib` / `libHmiAfwkService` for the HOME runup and the black panel. |
| `notes/re/w70-useron-6tile-2026-12-13.md` | **W70 (foreground/UserOn):** offline analysis behind restoring the W1 foreground broker sequence + NSM observation before HOME (`7a0bddcf`/`ed8212b5`) — no forcing of NodeState, impersonation or persistence writes; next gated witness must correlate NSM replies with runup, six visible tiles and sustained Settings/Apps screens. No QEMU run in this note. |

### 2026-12-12 RE notes not listed above (now indexed)

| Note | What it is |
|---|---|
| `notes/re/native-p0-witness-2026-12-12.md` | The P0 acceptance witness itself (`tools/native_p0_witness.py`): frame/input/report gates, offline logic tests, what it refuses to claim. |
| `notes/re/native-p0-witness-interrupt-2026-12-12.md` | P0 witness interruption record (Slot 3 stale-lock recovery) — **no runtime verdict is claimed for any run named in it**. |
| `notes/re/nav-post-fdwatch-2026-12-12.md` | Nav post-FDWatch: NavKitApp is clean; the remaining gate is NavigationApp's own crash (Slot 8 evidence). |
| `notes/re/nav-mapstatus-crash-2026-12-12.md` | `requestMapVisibilityStatus+0xc8`: the null is the `IMapUpdateMapUpdate` service-client interface (names the object `nav-post-fdwatch` §4 left open). |
| `notes/re/nav-zero-crash-render-2026-12-12.md` | Nav zero-crash run: why there is still no frame, and the next render lever (Slot 8, wave 47). |
| `notes/re/carplay-s3-next-2026-12-12.md` | CarPlay S3 `owned_interface=false` root cause on the Slot 5 run (boot is clean; the exported-interface witness fails). |
| `notes/re/gpt-clock-audit-2026-12-12.md` | RE note: GPT clock audit (offline, from logs/JSON already committed under `evidence/`). |

## 2026-11-29 fleet output (current lane notes)

| Note | Package |
|---|---|
| `notes/FLEET-BRIEF-2026-11-29.md` | fleet rulebook (hard rules, gate/slot/port discipline, capacity) |
| `notes/nav-emulator-fdt-2026-11-29.md` | **nav**: `emulator-fdt.txt` is the missing TomTom emulator factory-data tree (root cause of `rc=139`) |
| `notes/statusline-clock-signal-2026-11-29.md` | **status line**: CarInfo status vs sensor push/pull, the id that decides it |
| `notes/climate-feature-presence-2026-11-29.md` | **climate**: 21 `featurePresence` flags, their getters, and why telecoding cannot set them |
| `notes/climate-handover-2026-11-29.md` | climate run table (run5/6/7) and run8 plan |
| `notes/media-content-path-2026-11-29.md` | **media**: `IMediaServices` boundary; track rows come from in-process CAS |
| `notes/settings-profile-2026-11-29.md` | **settings**: the three `ERG_OVIP_PROFILE_NAME_*` PCL keys and the fixture |
| `notes/screen-audit-2026-11-29.md` | **audit**: 505-row screen map, gaps and tour priorities |
| `notes/settings-0014-calibration-2026-11-29.md` | **tour**: reviewed click rects for `SETTINGS_0006`/`SETTINGS_0014` |
| `notes/fleet-uicontrols-2026-11-29.md` | **bar/tour**: per-slot ports end to end, fail-closed rules |
| `notes/fidelity-diff-2026-11-29.md` | **fidelity**: real-photo diff harness, what matches and what cannot be aligned yet |
| `notes/carplay-wireless-fleet-checklist.md` | **wireless**: marker list + COUNT decision table for the harness run |
| `notes/carplay-fleet-wrapup-2026-11-29.md` | **carplay**: `CAPP_APPLIED=0` cause class (app UI never starts) |

## Lane references (current unless marked)

- Apps/show: `RE-APPSHOW.md`, `RE-HMIAFKW.md`, `SIX-TILE-SHOW-PATHS.md`,
  `TILE-APPS-PLAN.md`, `TILE-WITNESS-PLAN.md`, `RE-REGDONE.md`
- Status line: `RE-STATUSLINE.md`, `RE-VIV-SHIM.md`, `REAL-COMPOSITOR.md`
- Runtime/combined lane: `COMBINED-LANE-FIX.md`, `COMBINED-AUDIT.md`,
  `RUNTIME-2026-11-24.md`, `REALTIME-EMU.md`, `VIEWER-MULTISTREAM.md`
- Apps/services: `REAL-APPS.md`, `W1-APP-RUNTIME.md`, `W2-VEHICLE-STATUS.md`,
  `W3-RADIO-AUDIO.md`, `W4-NAV-INTERNET.md`, `W5-FULL-OS.md`,
  `W6-ACCEPTANCE.md`
- CarPlay lane: `CARPLAY-FEASIBILITY-2026-11-27.md` (goal 7 verdicts,
  shipped-stack RE pins, phone-harness design); `carplay-research-2026-11-28.md`
  (public projects, wireless options); `carplay-toyota-fullscreen-2026-11-28.md`
  (Toyota windowed/expand = native CarPlay view areas; NAC display-props/scale
  profiles, no in-session resize in the shipped stack);
  `carplay-newer-stack-research-2026-11-28.md` (transplant verdict: Apple
  plug-in is licensed source, not swappable; open receivers can implement view
  areas; HMI-chrome fullscreen + display profiles is the realistic NAC path)
- 2026-12-07 fleet RE/run-plan notes: `re/climate-ownership-2026-12-07.md`,
  `re/phone-telephony-contract-2026-12-07.md`, `re/media-mock-contract-2026-12-07.md`,
  `re/swl-verifier-2026-12-07.md`, `re/nav-cpersistence-32-2026-12-07.md`,
  `re/confstore-abi-2026-12-07.md`, `re/internet-service-contract-2026-12-07.md`,
  `re/internet-features-u1-2026-12-07.md`, `re/wifi-mgrservice-contract-2026-12-07.md`,
  `re/exttemp-master-sensorplane-2026-12-07.md`, `exttemp-run7-2026-12-07.md`,
  `re/media-stockwriter-2026-12-07.md`, `home-witness-2026-12-08.md`, `exttemp-run9-2026-12-07.md`,
  `re/drive-content-2026-12-07.md`, `settings-b9-run-2026-12-07.md`,
  `phone-run-2026-12-07.md`, `nav-holder-run-2026-12-07.md`,
  `swl-driverA-run-2026-12-07.md`, `media-open-trigger-run-2026-12-07.md`,
  `climate-r1-run-2026-12-07.md`, `ext-temperature-2026-12-06.md`,
  `climate-ownership-plan-2026-12-07.md`, `b8-det-2026-12-08.md`
  (B8 v2 deterministic single-client profile stub, merged 5b9b9b24)
- RE specs: `re/` (distilled static-RE specs with artifact SHA-256 pins;
  current: `re/swl-verifier-recon.md` update-verifier recon,
  `re-2026-11-28.md` HmiAfwk in-process correction + navcore provider contract
  + climate/media/settings D-Bus map + host-draw audit)
- RE misc: `RE-CALLERREF*.md`, `RE-HANDSHAKE-FIX.md`, `FINDINGS.md`,
  `PHASE2.md`, `NAC-CAROUSEL-INPUT-ABI.md`
- Historical boards (superseded by STATUS): `ACTIVE-GOALS.md` (now a pointer),
  `END-TO-END-STATUS.md`, `PROJECT-STATUS.md`, `ORCHESTRATION.md`

## Historical handoffs (do not plan from these)

`CLOUD-HANDOFF-2026-11-26.md`, `LOCAL-HANDOFF-2026-11-26.md`,
`CLOUD-SESSION-2026-11-25.md`, `CLOUD-SESSION-2026-11-26.md`,
`CLOUD-HANDOVER-2026-11-25.md`, `CLOUD-HANDOFF-END-2026-11-25.md`,
`LOCAL-CONTINUE-2026-11-25.md`, `LOCAL-CONTINUE-2026-11-25 2.md`,
`HANDOFF-PROMPT.md`, `HANDOFF-PROMPT-2026-11-23.md`,
`STATUS-2026-11-23.md`, `CODEX-REMOTE-PROMPT.md` (superseded by the
2026-11-27 cloud handover for current work).

Archive policy: when a handoff/status doc is superseded, prepend a banner
pointing at `GOALS.md` + current `STATUS` rather than deleting it; keep evidence
paths intact.
