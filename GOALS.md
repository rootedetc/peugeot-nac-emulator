# GOALS — canonical project goals, Definition of Done, and operating plan

**Status:** plan of record · **last consolidated:** 2026-11-27 ·
**Owner:** vehicle owner (`rootedetc`) · **repo:** private monorepo
`https://github.com/rootedetc/peugeot-nac-emulator`

**Honesty invariants (always):** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Nothing is flashed, written to NAND/eMMC or
proven on a car unless an evidence file explicitly says otherwise. Normal QEMU
runs use `snapshot=on`; the instant-boot lane has the narrowly scoped
read-only-backing overlay exception in `AGENTS.md`.

---

## 0. G-list — the 1:1 bar (canonical)

The numbered capabilities the emulator must reach. Each row names its
acceptance test and where its evidence lives. Status column is mirrored from
`notes/STATUS-<latest>.md` (currently `notes/STATUS-2026-12-06.md`); this table is the goal board, STATUS is the live
queue. Mock data must enter through real mechanisms (D-Bus providers, RCT
fixtures, fake units, fake phone) so the REAL UI renders real screens;
host-drawn UI presented as progress is forbidden and gets reverted (G8).

| # | Capability | Acceptance | Evidence / status |
|---|---|---|---|
| G1 | Full boot: real kernel + real rootfs + shipped HMI → carousel + both sidebars, mouse-as-touch | Single command, no manual guest commands; stock lane PASS with **0 failed units**. Boot budget (owner directive 2026-11-28: "much better"): **stage 1 ≤ 45 s**, stretch **≤ 30 s** by `tools/bench_boot.py`; old 90 s D0 remains a floor, not the target | 🟢 90 s floor met: `evidence/boot-bench/mac-d0-boot{1,2}.json` (65.5/78.1 s) + `evidence/p0-stock-mac7/`. Default-pace settled comparison 63.5/63.0 s; opt-in experimental pacing 45.8/47.4 s on `zeron/orch-boot45-entrypace` `b8c503a`. **Neither treatment meets ≤45 s**; no stock-lane reliability verdict follows from the A/B. See [current board](notes/STATUS-2026-12-06.md). |
| G2 | Every carousel tile opens its real shipped app (Media, Phone, Settings, Drive, Apps/Internet, Nav) — open, usable, returns to HOME | `tools/six_tile_witness.py`: per tile `open=true` (real frame pixels) and `home=true` from the **stock vehicle input command 0x20** (`ClientBroker::sltForceInputNotification` → `CommandManager` → `requestShow(HMI_2115)`), proved by a counted new carousel requestShow | 🟡 **Several app frames proven; all-six journeys unmet.** Apps, Media and Settings have real open-frame evidence; Nav still aborts. HOME run2 proved the filter and stock `0x20` emit, but the HMI exited 139 before a counted carousel request and host-focus-only was rejected. Earlier Media/Phone/Settings/Drive HOME proofs are stale. See [current board](notes/STATUS-2026-12-06.md) for branch-pinned evidence. |
| G3 | Status line: real HH:MM clock + temperature rendered by the shipped UI | Stock-lane PNG with real clock/temp text read from group data; no fake text | 🟡 **Push channel proven, readable pixels unmet.** All four time-group slots fired in `zeron/orch-status-d1` runs, but exits remained `avail=0 valid=0` and the capture was `NO_CLAIM`. Availability and shared-window presentation must both be resolved and verified in a real frame; see the [current board](notes/STATUS-2026-12-06.md). |
| G4 | Climate/AC: real climate UI driven by mock CAN/sensor data through real service paths | Climate screen frame from shipped QML fed by mock sensor providers | 🔴 **No accepted AC frame.** An earlier watch used the wrong name: the adaptor registers `com.ovip.hmi.ClimateService`, not `com.ovip.hmi.ClimateHMIService`; ownership and real climate data in the UI remain unproven. See [current board](notes/STATUS-2026-12-06.md) and [ownership analysis](notes/re/climate-service-ownership-2026-12-06.md). |
| G5 | Media: mock song/library data through real persistence (RCT/PCL); real Media app browses and plays | Media app browsing mock library + playback state via real audio service | 🔴 radio/audio mocks walled off (D5 partial) |
| G6 | Apps/Internet: mock connectivity so real apps open and render through real paths | Internet app content rendered with mock connectivity provider | 🟡 app opens with a real frame; the content/connectivity provider is still unproven |
| G7 | Settings: fully navigable real settings UI with mock car data | Settings screens navigable in witness; mock vehicle data visible in real UI | 🟡 Settings has a real open frame; the seeded profile name and complete navigation remain unproven. Persistence service availability and correct application identity both need verification (B9). |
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
commands, reaches a usable full HMI. Acceptance wording derives from the 2026-11-27
snapshot; current evidence and limitations are on `notes/STATUS-2026-12-06.md`.

| # | Criterion | Current scope and historical evidence |
|---|---|---|
| D0 | **Engineering budget (added 2026-11-27; tightened 2026-11-28):** cold boot → carousel **stage 1 ≤ 45 s, stretch ≤ 30 s** on the owner Mac, measured by `tools/bench_boot.py`; no manual guest commands. The original ≤ 90 s number is a floor | 🟢 Historical 90 s floor met, 65.5/78.1 s. **≤45 s unmet**: settled default-pace baseline 63.5/63.0 s; experimental faster entry pace 45.8/47.4 s, all 7 markers, zero gate wait (`zeron/orch-boot45-entrypace` `b8c503a`). The experiment is not a released default or a stock-lane reliability verdict. See [current board](notes/STATUS-2026-12-06.md). |
| D1 | Real WHD carousel + both status bars, real clock/date and temperature text | 🟡 carousel real in the stock lane and both status-line groups are now delivered by the real broker (`SETTINGS_0001_Group_TimeLogic_WHD.qml` + `SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml`, `evidence/p0-stock-mac7/`); the text is still not visible in the captured frame (B3 push-to-pixel gap; board §6–§7) |
| D2 | All six tiles open their **shipped** binaries and show a real app screen: Media, Phone, Navigation, Applications/Internet, Settings, Drive | 🟡 Several tiles have real open-frame evidence, including recent Media/Settings and Apps runs; Nav still aborts. An all-six pass is unmet. |
| D3 | Sidebar HOME returns to the carousel; app switching and relaunch work | 🔴 Unmet under the current counted stock-HOME rule; earlier tile HOME claims are stale and recent Media/Settings host-focus-only results were rejected. |
| D4 | Vehicle-dependent screens show **mock data** through the same service interfaces as the car (speed, gear, fuel/range, odometer, temperatures, doors, climate, drive/eco) | 🔴 partial: sensor/vehicle mocks exist, not wired to screens |
| D5 | Radio/media mock tuner, station list, source list, playback state; null audio sink | 🔴 mocks exist, walled off in radio/audio hooks |
| D6 | Phone shows real "no phone connected"/paired states from a mock telephony/BT stack; CarPlay service state visible, real iPhone session out of scope | 🟡 phone tile renders; mock stack minimal |
| D7 | Navigation reaches its real map/guidance screen with mock GPS + local map dataset; Internet reaches its real primary panel with mock connection | 🔴 Navcore provider calls were observed. The owner map archive has been delivered and data staged read-only, but NavKit still exited 139; the exact cause and `ROOT.NDS` layout remain unproven. No map frame. Internet has a real open frame; connectivity content is pending. |
| D8 | **No fake renders:** all UI pixels from shipped binaries/QML; mocks only provide data/services, never draw or replace a screen | ✅ enforced; the only host stand-ins are the missing compositor placement and input mapping, both documented |
| D9 | Machine-checkable acceptance run (`tools/full_os_witness.py`) captures PNG + marker per screen and exits 0 only when all above pass | 🟡 `tools/six_tile_witness.py` is the current harness; `tools/full_os_witness.py` exists but acceptance is not green |
| D10 | Snapshot-only boot (read-only rootfs, `snapshot=on`), writes no NAND/eMMC/SWL; reboot restores stock behaviour | ✅ for the normal snapshot lane; instant boot is a separate scoped disposable-overlay exception, not evidence that resume works. |

Out of scope for D1–D10: real CarPlay with a phone, real radio reception, real
CAN traffic, NAND flashing, on-car validation.

---

## 3. Capability ladder — execution order

Each phase has an acceptance test that produces evidence under `evidence/`.
Do not start a phase before the previous one's acceptance is green (except
continuous RE, which runs in parallel).

| Phase | Capability | Acceptance (definition of done) | Primary goal |
|---|---|---|---|
| **P0** | Usable harness: boot within budget, reliable headless runs | **Historical 90 s floor met**, not the current ≤45 s target: `bench_boot.py` twice → carousel **65.5 s / 78.1 s**, all markers, no manual guest commands (`evidence/boot-bench/mac-d0-boot{1,2}.json`); a stock lane recorded **PASS with 0 failed units** (`evidence/p0-stock-mac7/`). Repeatable startup remains open. | 1 |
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
The owner accepts roughly 46–47 s for now and has de-prioritized further speed
optimization in favor of end-to-end UI functionality; the formally stated
≤45 s goal above remains unmet unless explicitly revised.

**Current focus (2026-12-06):** P3 real-UI breadth (HOME dispatch, status-line
pixels, navigation and realistic app data) and reliable startup are the critical
path; the boot stage-1 ≤45 s / stretch ≤30 s lane runs in parallel. P0's historic
floor and P1's historical milestone remain evidenced, not the current boot target. The CarPlay track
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

1. **Safety/honesty:** no firmware/NAND/eMMC/SWL writes; QEMU `snapshot=on`
   except the documented instant-boot disposable-overlay exception in `AGENTS.md`;
   never claim on-car/flashable proof; label every limitation.
2. **QEMU only through `sh tools/qemu_gate.sh`**; default one, up to three
   coordinated numbered slots (two during runtime builds), per the fleet brief.
   Leave no QEMU running at the end of a session.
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
2. `notes/STATUS-2026-12-06.md` — current verified state, blockers and priorities.
3. `notes/INDEX.md` — which notes are current vs historical.
4. `notes/FLEET-BRIEF-2026-11-29.md` — gate and evidence discipline.
5. `notes/UPSTREAM-WATCH-2026-11-27.md` — external context (what exists publicly).
