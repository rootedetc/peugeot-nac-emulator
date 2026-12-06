# GOALS — canonical project goals, Definition of Done, and operating plan

**Status:** plan of record · **last consolidated:** 2026-11-27 ·
**Owner:** vehicle owner (`rootedetc`) · **repo:** private monorepo
`https://github.com/rootedetc/peugeot-nac-emulator`

**Honesty invariants (always):** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Nothing is flashed, written to NAND/eMMC or
proven on a car unless an evidence file explicitly says otherwise. QEMU runs
`snapshot=on` only.

---

## 0. G-list — the 1:1 bar (canonical)

The numbered capabilities the emulator must reach. Each row names its
acceptance test and where its evidence lives. Status column is mirrored from
`notes/STATUS-<latest>.md` (currently `notes/STATUS-2026-11-29.md`); this table is the goal board, STATUS is the live
queue. Mock data must enter through real mechanisms (D-Bus providers, RCT
fixtures, fake units, fake phone) so the REAL UI renders real screens;
host-drawn UI presented as progress is forbidden and gets reverted (G8).

| # | Capability | Acceptance | Evidence / status |
|---|---|---|---|
| G1 | Full boot: real kernel + real rootfs + shipped HMI → carousel + both sidebars, mouse-as-touch | Single command, no manual guest commands; stock lane PASS with **0 failed units**. Boot budget (owner directive 2026-11-28: "much better"): **stage 1 ≤ 45 s**, stretch **≤ 30 s** by `tools/bench_boot.py`; old 90 s D0 remains a floor, not the target | 🟢 floor met: `evidence/boot-bench/mac-d0-boot{1,2}.json` (65.5/78.1 s) + `evidence/p0-stock-mac7/`; owner-Mac 2026-11-28 baseline **66.6 s**; best admissible pair now **64.7/63.4 s** (`--frame-settle 8`, `gate_wait=0.0`, 7/7; run 1 sidebars byte-match the settled 466,755-px baseline) — measured with one concurrent nav guest, so conservative (`zeron/orch-boot45` `8eb25d0`); stage-1 ≤45 s **UNMET** (≈19 s gap) — detail `notes/boot-2026-11-28.md` + board §7.12 |
| G2 | Every carousel tile opens its real shipped app (Media, Phone, Settings, Drive, Apps/Internet, Nav) — open, usable, returns to HOME | `tools/six_tile_witness.py`: per tile `open=true` (real frame pixels) and `home=true` from the **stock vehicle input command 0x20** (`ClientBroker::sltForceInputNotification` → `CommandManager` → `requestShow(HMI_2115)`), proved by a counted new carousel requestShow | 🟡 **open proven, HOME dispatch still unmet.** Apps open deterministically on a healthy boot (`apps-m5/m10/m20`: `open=true pixels=4316`, real swap/stream, `sgnShowMainScreen`) and the HK gate is solved (`NAC_HOME_HKS=1` -> `hks=1` -> `trigger_filters` runs). The filter stage is now proven by W1 run2: all five `InputEventsFilter::acceptInput` returns are `ret=1` for the registered line `0f,00,24,05,00`, the emitted output is stock `0x20`, and B2's `runup_cleared prev=1 now=0` lands on a real app frame (`evidence/home-2026-12-06/orch-home12-run2/`). But the HMI exits 139 immediately after the emit, before a counted carousel `requestShow`, and the witness fail-closed verdict is `home_proof=host-focus-only (rejected)` — so G2 is still not passed. `CommandManager::commandReceived` rewrites SSW from the broker's 4-byte command; the faithful 5-byte `/dev/vuc_key` HOME command is `{0f,01,24,05,01}`. Media/Phone/Settings/Drive HOME proofs are stale. Blockers B1/B2, board §6–§7 |
| G3 | Status line: real HH:MM clock + temperature rendered by the shipped UI | Stock-lane PNG with real clock/temp text read from group data; no fake text | 🟡 **push channel proven, pixels unmet.** Sidebar groups attach/reparent, opacity 1.00, correct sizes; labels still `vis=0`. CarInfo owns `com.contiautomotive.carinfo` before the HMI starts and `SetTime` marshalling is fixed (`CLOCK_SET ok=1`). Echoing sensor id 736 produced `DisplayTypeUpdate with format: 9` -> `TimeGroup::sltDisplayTypeUpdated(9)` (run3 evidence now committed on main as `6cadd3b`, `evidence/statusline-2026-12-01/f3-b3-layout27-pushcheck-run3/`), so the push transport is not the blocker. W2's 2026-12-06 runs prove **all four `TimeGroup::slt*` slots fire** (~920/440/450/9 entries) — but every exit is `avail=0 valid=0`: the pull's availability byte `this[0x45]` is overwritten to 0 by `uifwk::InternalAppImpl::isDateTimeDisp()` (`libHmiAfwkService.so.1.0.0`, impl `0x376f0fa8`). The old `DATETIME_STATUS value=3` was the mock's 5-byte BSI frame vs the shipped 7-byte parser (sha256 `62596a28…` @ `0x2f874`); with the 7-byte frame, `DATETIME_STATUS value=1` on all reads. **No pixels:** 0 bright pixels in either 0…90 status band on every captured 1920×720 frame, fail-closed `NO_CLAIM` (`evidence/statusline-2026-12-06/`, board §7.5). Next: resolve the `isDateTimeDisp()` settings key and bake `NAC_RT_GRAB_STATUSLINE=1` |
| G4 | Climate/AC: real climate UI driven by mock CAN/sensor data through real service paths | Climate screen frame from shipped QML fed by mock sensor providers | 🔴 **app runs, service never owned.** `ClimateApplication` starts and writes the sensor plane (`setSignals`, 1500 calls in run7) but never owns `com.ovip.hmi.ClimateHMIService`, so there is no AC frame. Telecoding cannot fix this: the app imports no `pcl*`/`ERG_*` symbols and the 21 `featurePresence` flags come from adaptor getters (B4) |
| G5 | Media: mock song/library data through real persistence (RCT/PCL); real Media app browses and plays | Media app browsing mock library + playback state via real audio service | 🔴 radio/audio mocks walled off (D5 partial) |
| G6 | Apps/Internet: mock connectivity so real apps open and render through real paths | Internet app content rendered with mock connectivity provider | 🟡 app opens with a real frame; the content/connectivity provider is still unproven |
| G7 | Settings: fully navigable real settings UI with mock car data | Settings screens navigable in witness; mock vehicle data visible in real UI | 🟡 Settings tile opens; the profile name is three PCL keys (`ERG_OVIP_PROFILE_NAME_1..3`) with a labelled fixture ready - the page still shows the shipped `Profile N` placeholder until `pers_admin_svc` is up (B9) |
| G8 | Zero host-side stand-ins: every bridge-rendered UI page is replaced by real shipped UI, or is a documented exception with a replacement ticket | Audit: no host-drawn UI pages in the tree; exceptions listed in STATUS | ✅ enforced; only stand-ins are compositor placement + input mapping, documented |

The Definition of Done (§2) D1–D10 remains the source-of-record acceptance
wording for the P3 capability ladder; the G-list above is its capability view.
Owner goals 4, 5, 7 (CarPlay) and goal 6 (hidden/debug RE) run per §1 and §3
(P4/P5), not as G-items: they depend on the core emulator milestones.

---

## 1. Owner goals (wording normalized, intent unchanged)

The owner's original wording (with the research vocabulary intact) is archived
verbatim in nac-exploit-lab (private); the text below says the same thing in
neutral terms.

1. **Proper end-to-end emulation of the complete infotainment OS** at a
   reasonable performance/speed, with working touch emulation (mouse clicking on
   the end-user side).
2. **Be able to test device models + guest scripts inside the emulation** — see what
   works, what does not, implement custom stuff, and inject custom stuff into
   the native UI.
3. **Create an entry point for the infotainment hardware** — the easiest and
   cheapest way to inject guest scripts.
4. **Confirm full widescreen CarPlay works.**
5. **Confirm wireless CarPlay works.**
6. **Find other hidden / debug / developer stuff** in the infotainment that may
   be used on the real hardware.
7. **(added by the owner 2026-11-27) Newer / better CarPlay** — see if the unit's
   CarPlay support can be updated to support newer CarPlay features, and/or made
   faster/more efficient. Apple's CarPlay stack itself is proprietary/licensed,
   but public CarPlay-related implementations may be usable for protocol-level
   testing, widescreen/wireless enablement, or efficiency work.

Execution order (derived): goals **1–3** are the critical path; goal 6 runs
continuously as RE; the CarPlay track (goals 4, 5, 7) starts only after the
core emulator milestones (P1, P2) are green, because it depends on them
(widescreen/UI work, USB/phone stack, and a stable test lane).

---

## 2. Definition of Done (from END-TO-END-GOAL-2026-11-24.md)

A single command boots the real firmware in QEMU and, without manual guest
commands, reaches a usable full HMI. Status is the 2026-11-27 snapshot; see
`notes/STATUS-2026-11-27.md` for evidence.

| # | Criterion | Status 2026-11-27 |
|---|---|---|
| D0 | **Engineering budget (added 2026-11-27; tightened 2026-11-28):** cold boot → carousel **stage 1 ≤ 45 s, stretch ≤ 30 s** on the owner Mac, measured by `tools/bench_boot.py`; no manual guest commands. The original ≤ 90 s number is a floor | 🟢 **90 s floor met 2026-11-27 on the owner Mac:** two consecutive runs **65.5 s / 78.1 s** to `NAC_RT_COMBINED_CAROUSEL_READY`, all 7 markers, no manual guest commands (`evidence/boot-bench/mac-d0-boot{1,2}.json`; Homebrew QEMU 11.1.3, 10 vCPU, invoked with `NAC_RT_SMP=4 NAC_RT_NO_TABLET=1 NAC_RT_DBUS_TRACE=0` — the JSON's `env` field records only `NAC_RT_SMP`). 2026-11-28 baseline re-measured at **66.6 s** (`falcon-base-smp4.json`). Stage-1 ≤45 s: **UNMET** — best admissible pair **64.7 / 63.4 s** with `--frame-settle 8` (`gate_wait_seconds=0.0`, 7/7, `NAC_RT_STREAM_PARK=0`, one concurrent nav guest so conservative; run 1 frame settled at 168,267/167,624/466,755 nonblack; `zeron/orch-boot45` `8eb25d0`, board §7.12). Dominant phases unchanged: HMI Qt/QML init ~23 s from `NAC_HMI_START_BEGIN` to ready; `DISPCFG_FAIL`/`DISPMGR_TIMEOUT` still present. Cloud reference 95.3/83.8 s |
| D1 | Real WHD carousel + both status bars, real clock/date and temperature text | 🟡 carousel real in the stock lane and both status-line groups are now delivered by the real broker (`SETTINGS_0001_Group_TimeLogic_WHD.qml` + `SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml`, `evidence/p0-stock-mac7/`); the text is still not visible in the captured frame (B3 push-to-pixel gap; board §6–§7) |
| D2 | All six tiles open their **shipped** binaries and show a real app screen: Media, Phone, Navigation, Applications/Internet, Settings, Drive | 🟡 Media/Phone/Settings/Drive PASS; Apps opens a real frame (scripted HOME return pending); Nav still aborts |
| D3 | Sidebar HOME returns to the carousel; app switching and relaunch work | 🟢 for the four working tiles + interactive lane; 🔴 Apps tile HOME in the scripted witness |
| D4 | Vehicle-dependent screens show **mock data** through the same service interfaces as the car (speed, gear, fuel/range, odometer, temperatures, doors, climate, drive/eco) | 🔴 partial: sensor/vehicle mocks exist, not wired to screens |
| D5 | Radio/media mock tuner, station list, source list, playback state; null audio sink | 🔴 mocks exist, walled off in radio/audio hooks |
| D6 | Phone shows real "no phone connected"/paired states from a mock telephony/BT stack; CarPlay service state visible, real iPhone session out of scope | 🟡 phone tile renders; mock stack minimal |
| D7 | Navigation reaches its real map/guidance screen with mock GPS + local map dataset; Internet reaches its real primary panel with mock connection | 🔴 Nav stack: **D-Bus path now proven** (navcore mock owns all six `org.genivi.navigationcore.*` names; `CreateSession`/`GetPosition`/`GetAddress` answered; master emits `sgnShowMainScreen navapp.service`), then `NavigationApp` SIGSEGV in the shipped `libNavKit.NDS.so` because the official update tar contains **no NDS map dataset** (real NAC maps are a separate SD asset; the lane's `PSA.NKS` is a 16 KB placeholder). Needs an owner map-SD dump or NDS RE, not another provider patch. Internet: real frame opens; connectivity content pending |
| D8 | **No fake renders:** all UI pixels from shipped binaries/QML; mocks only provide data/services, never draw or replace a screen | ✅ enforced; the only host stand-ins are the missing compositor placement and input mapping, both documented |
| D9 | Machine-checkable acceptance run (`tools/full_os_witness.py`) captures PNG + marker per screen and exits 0 only when all above pass | 🟡 `tools/six_tile_witness.py` is the current harness; `tools/full_os_witness.py` exists but acceptance is not green |
| D10 | Snapshot-only boot (read-only rootfs, `snapshot=on`), writes no NAND/eMMC/SWL; reboot restores stock behaviour | ✅ |

Out of scope for D1–D10: real CarPlay with a phone, real radio reception, real
CAN traffic, NAND flashing, on-car validation.

---

## 3. Capability ladder — execution order

Each phase has an acceptance test that produces evidence under `evidence/`.
Do not start a phase before the previous one's acceptance is green (except
continuous RE, which runs in parallel).

| Phase | Capability | Acceptance (definition of done) | Primary goal |
|---|---|---|---|
| **P0** | Usable harness: boot within budget, reliable headless runs | **✅ met 2026-11-27 on the owner Mac:** `bench_boot.py` twice → carousel **65.5 s / 78.1 s**, all markers, no manual guest commands (`evidence/boot-bench/mac-d0-boot{1,2}.json`); stock lane **PASS with 0 failed units**, `org.ovip.uifwk` owned, `UIFwkMasterProcess` running (`evidence/p0-stock-mac7/`) | 1 |
| **P1** | **USB device-model fault-injection milestone** — an emulated device drives the *shipped* kernel stack to the designated code path | **✅ met 2026-11-27** (`evidence/usb-overflow-emu/`): QEMU `usb-nac-overflow` served the designated descriptor set; the shipped kernel's own probe path reached the designated code path and the witness marker appeared on the guest console. Details: nac-exploit-lab repo (private) | 2, 3 |
| **P2** | **Update-package verification surface** — real verifier exercised in the emulator | The stock update path is driven with (a) a valid official package, (b) the currently-broken official package (invalid cert), (c) crafted variants; verifier call sites observed (`CMS_verify` flags etc.); behavior documented | 2, 3 |
| **P3** | Real-UI breadth: status line clock/temp, all six tiles, vehicle/radio/phone/nav mocks feeding shipped QML | D1–D7 green in `six_tile_witness` with real frames; no fake text | 1 |
| **P4** | **Injection-surface milestone**: a guest-visible notification/menu surface is delivered through the shipped service and UI paths and is observable | Stock popup (proven), guest-script page, AA-fullscreen apply/revert all reproducible from a documented command. Details: nac-exploit-lab repo (private) | 2 |
| **P5** | CarPlay track (goals 4, 5, 7) + systematic hidden/debug audit. Split: P5a wired/wireless CarPlay service+UI state; P5b widescreen/ultrawide layouts; P5c "newer CarPlay" feasibility + efficiency (protocol version, newer iPhones, latency); P5d hidden/debug inventory | goals 4–5 proven as scoped (phone/car test required); P5c produces a reviewed feasibility note (what is achievable without Apple licensing) plus any enabled improvements; goal-6 inventory in `notes/` | 4, 5, 6, 7 |

**Boot measurement update (2026-12-06, board §7.18):** on the
`zeron/orch-boot45-entrypace` experimental branch, two settled baseline boots
reached carousel at 63.5/63.0 s and two with faster UART entry pacing at
45.8/47.4 s, all with seven markers and zero gate wait. This is a measured
improvement, **not** a ≤45 s pass or a stock-lane reliability verdict.

**Current focus (2026-12-06):** P3 real-UI breadth (HOME dispatch, status-line
pixels, nav data provider) is the critical path; the boot stage-1 ≤45 s / stretch
≤30 s lane runs in parallel (board §7). P0/P1 remain green. The CarPlay track
(P4/P5) resumes once P3 capability evidence lands.
**CarPlay (goal 7) status:** feasibility researched 2026-11-27 and turned into
the reviewed note `notes/CARPLAY-FEASIBILITY-2026-11-27.md` (wired NCM
`g_ffs` gadget path + MFi-coprocessor iAP2 + fixed 7SD/7HD screen types all
verified statically in the shipped stack; stack-update verdict: not
achievable; levers: dongle in front, emulator phone-side harness, bounded
efficiency knobs). **Runtime observation started 2026-11-27:** the shipped
`CarPlayApplication` starts and stays alive in the stock lane with the offscreen
QPA (`evidence/carplay-stock-mac1/NOTES.md`); no live owner of
`com.ovip.carplay.CarPlayQtService` yet and no phone session attempted. Details in
`notes/UPSTREAM-WATCH-2026-11-27.md` §5. Verified constraints: CarPlay needs an
Apple MFi authentication coprocessor + licensed Communication plug-in; the head
unit cannot be "updated" from public artifacts. Realistic levers: (a) a
CarPlay dongle **in front of** the unit for wireless/modern features (catplay's
README lists NAC W4 compatibility — unverified), (b) a modelled **phone-side
harness** in the emulator (orangecar / carplay-rs `--simulate-iphone`) to test
USB/iAP2/NCM/AirPlay receive path and measure latency without Apple keys,
(c) widescreen/wireless enablement only if firmware RE shows the renderer is
separable, and (d) efficiency work in our emulator/host layer. CarPlay Ultra is
wireless-only, automaker-integration, HEVC-based and has no demonstrated public
real-phone implementation — out of scope for NAC (i.MX6/Qt 5.5).

---

## 4. Repository strategy: monorepo now, split before public release

We stay in **one monorepo for now** (faster for the owner + multiple agents,
shared evidence and firmware-adjacent tooling), with the research material
already split out. The directory boundaries below are the future repository
boundaries; keep them clean now.

**Target repositories (before any public release / external sharing):**

| Future repo | Gets | Does NOT get |
|---|---|---|
| `peugeot-nac-emulator` | QEMU lane, guest hooks/helpers, device/host models (incl. the emulated USB test device), witnesses, boot bench, acceptance evidence, release-assets tooling | research narrative, PoCs, guest-script artifacts, firmware-derived binaries |
| `nac-re` | distilled RE: format specs (RCT/`.itz`, SWL/MediaVersion verifier, USB descriptor internals, display config), decomp dumps, REA workflows and addresses | shipped firmware bytes, emulator runtime |
| `nac-exploit-lab` (**exists**, private) | research benches, PoCs, package crafters, CVE notes, on-car procedures, decompiled reference output | emulator internals |
| `nac-payloads` | guest-script artifacts, manifests, installers, per-artifact acceptance tests | research code, RE dumps, firmware |
| `nac-dossier` (optional) | public-safe distilled documentation of how the unit works | anything private/derived that cannot be shared |

**Migration trigger:** first public release of emulator artifacts, or first
sharing of research material outside the owner — whichever comes first.
**Until then:** no research/PoC source under `emulator-rt/`; no firmware-derived
binaries anywhere in the repo; RE findings written as text/specs in
`notes/re/` (create when needed); `repos/` vendored third-party trees are
temporary and move to a `tools/fetch_repos.sh` pin file at the split.
**Done 2026-11-27:** `REPORT.md`, `notes/EXPLOIT-AND-PAYLOADS.md`, `poc/` and
`payload-menu/` moved to `nac-exploit-lab` (private). **Done 2026-11-28:** the
vendored `repos/psa-nac-usbserial-overflow/` tree moved there too
(`nac-exploit-lab/repos/`); `tools/gen_usb_overflow_blob.py` locates it via
`NAC_LAB_DIR` (default: the sibling checkout). Details: nac-exploit-lab
repo (private).

**Rule for agents:** when you create a new artifact, put it in the directory
that will become its future repo. If unsure, ask/record in
`notes/STATUS-<date>.md`.

---

## 5. Operating rules (non-negotiable)

1. **Safety/honesty:** no firmware/NAND/eMMC/SWL writes; QEMU `snapshot=on`;
   never claim on-car/flashable proof; label every limitation.
2. **One QEMU at a time** through `sh tools/qemu_gate.sh`; leave no QEMU running
   at the end of a session.
3. **Evidence per claim:** every capability claim links an `evidence/<dir>` with
   markers/logs/PNG or a committed note; stalled/flaky runs are labelled as
   such, never deleted and never counted as pass.
4. **No fake renders:** mocks may only provide data/services at the interfaces
   the stock code uses. Never draw or replace an app screen; document every host
   stand-in and its replacement plan.
5. **No edits to shipped firmware/QML/binary bytes.** Emulator-side shims are
   allowed (`emulator-rt/guest-src/`), documented and opt-in when they change
   observable behavior.
6. **RE policy:** use REA (skill `reverse-engineer-anything`, MCP server `rea`)
   for targeted static questions; prefer runtime tracing (D-Bus watchers,
   `LD_PRELOAD` spies, DLT) when cheaper; record artifact SHA-256 + function
   addresses with every RE finding. Timebox an unknown to ~90 min, then switch
   method or record the exact blocker.
7. **Coordination:** small commits, `git pull --rebase`, never force-push; the
   shared task/status board is `notes/STATUS-<date>.md` (claim a task by
   editing it with your agent name, then commit). One agent owns one lane at a
   time to avoid two QEMUs / two edits of the same file.
8. **Docs single source:** goals here; status in `notes/STATUS-<date>.md`; doc
   map in `notes/INDEX.md`. Old handoffs are historical, not current truth.

---

## 6. Lanes

| Lane | Owns | Definition of done |
|---|---|---|
| Emulator/runtime | `run-real.sh`, `tools/qemu_rt3.py`, `emulator-rt/guest*`, `tools/*witness*`, boot bench | witness/boot evidence committed; stock lane 0 failed; docs updated |
| RE (REA) | `decomp/`, `notes/re/`, format specs, binary questions | answer in a note with sha256+addresses; artifacts reproducible |
| Research bench | research benches, package crafters, PoCs, kept in `nac-exploit-lab` (private) | reproducible in emulator; labelled not-on-car |
| Guest-script lane | `emulator-rt/guest/nac-payloads/` and its per-script tests; on-car variants live in `nac-exploit-lab` (private) | real UI or real guest process only; revert path proven |
| Docs/board | `GOALS.md`, `notes/STATUS-*`, `notes/INDEX.md`, evidence notes | current, non-contradictory, one source per fact |

---

## 7. Where to start

1. This file.
2. `notes/STATUS-2026-11-27.md` — verified state, blockers, task queue.
3. `notes/CLOUD-AI-HANDOVER-2026-11-27.md` — paste-ready cloud handover.
4. `notes/INDEX.md` — which notes are current vs historical.
5. `notes/UPSTREAM-WATCH-2026-11-27.md` — external context (what exists publicly).
