# GOALS — canonical project goals, Definition of Done, and operating plan

**2026-12-23 update** · [Current board](notes/STATUS-2026-12-20.md). Only the gated native systemd workflow in README.md is supported. Earlier launch and harness instructions below are historical.


**Status:** plan of record · **last consolidated:** 2026-12-23 ·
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
acceptance test and where its evidence lives. This table is the goal board;
[STATUS](notes/STATUS-2026-12-20.md) is the live queue. Mock data must enter through real mechanisms (D-Bus providers, RCT
fixtures, fake units, fake phone) so the REAL UI renders real screens;
host-drawn UI presented as progress is forbidden and gets reverted (G8).

**Linux checkpoint (2026-12-16):** The combined lane reached the shipped
carousel and delivered the first Navigation tap to Qt. Navigation started
but produced no qualifying frame or counted HOME return. The native stock
repeat passed the P0 compositing and touch witness with `REPORT_DONE` and
zero failed units. It reached the shipped Empty list panel; the native
six-tile carousel remains unverified. Media opens and
the shipped service lists the jukebox; browsing and playback remain open.
Existing counted HOME acceptance stays at 5/6. See the [current board](notes/STATUS-2026-12-20.md)
and [Linux captures](evidence/linux-x86-bringup-2026-12-16/README.md).

**Linux checkpoint (2026-12-18):** The native systemd launcher is the only
supported path. Linux restores a lit stock frame and an advancing guest clock
from a snapshot; an interactive post-restore repaint is not yet verified.
Both HOME rows reach the native broker and the filter accepts the event, but
the visible six-tile return still needs the owner's WHD asset archive and a
completed witness. The USB/PCM witness does not prove that the stock Media app
can browse or play. See the [current board](notes/STATUS-2026-12-20.md).

**Linux checkpoint (2026-12-23):** Fixed the `umask 0007` `/tmp/nac` traversal
bug behind the `Qt5Gui QScreen::availableSize()` `SIGSEGV`, auto-packed the
full Mesa/assets display fallback + bundled Pixel WHD art, and verified a
**full-app native Linux boot with 6-tile HOME carousels on HOME 1 & 2; a later HMI exception was logged**
(`evidence/native-carousel-qscreen-fix-2026-12-23/`). Cold-boot optimizations
cut the headless report span **9×** (349.6 s → 38.3 s, `FAILED_COUNT n=0`), and
snapshot resume repainted 34,144 px on a post-resume tap (final save-point
confirmation run queued). Wired 10 verified FMUX quick-button keys, stateful
Climate & Drive telemetry/push-LED feedback in `libNacMockVehicle.so`, PCL
telecodes for Vehicle Settings / Driving Functions / Connectivity, live-verified
`PhonePlugin_BT` & `WIFI.MgrService` mocks (`evidence/slot5-connectivity-partial-2026-12-23/`),
and live-verified `/usr/bin/mms` indexing of 3 MP3 tracks into `/var/lib/mms/jukebox.db`.
Unified `dev` passes `sh tools/check_host.sh` (1,537 unit tests + 18 witness
checks, 0 failures). Media UI browsing/playback, Radio presets, `CarPlayQtService`,
Navigation map frames (needs owner `PSA.NKS`), and full post-seed Drive UI
confirmation remain open. See the [current board](notes/STATUS-2026-12-20.md).

| # | Capability | Est. % | Acceptance | Evidence / status |
|---|---|---:|---|---|
| G1 | Full boot: real kernel + real rootfs + shipped HMI → carousel + both sidebars, mouse-as-touch | **75%** | Single command, no manual guest commands; stock lane PASS with **0 failed units**. Boot budget (owner directive 2026-11-28: "much better"): **stage 1 ≤ 45 s**, stretch **≤ 30 s** by `tools/bench_boot.py`; old 90 s D0 remains a floor, not the target | 🟢 90 s floor met (`evidence/boot-bench/mac-d0-boot{1,2}.json`, 65.5/78.1 s) + `evidence/p0-stock-mac7/`. Settled A/B: 63.5/63.0 s default vs 45.8/47.4 s experimental pacing. **≤45 s unmet**; intermittent master-init stall remains. Native stock-OS P0 lane (W61–70): real stock sidebars/chrome on `/dev/fb0` (19 °C/12:14, `evidence/p0-native-lvds-2026-12-13/`) with live touch reactions measured in W68/W70 Slot 4, but the centre 6-tile carousel remains black and the witness still records `pass=false` — not a G1 pass. See [current board](notes/STATUS-2026-12-20.md). |
| G2 | Every carousel tile opens its real shipped app (Media, Phone, Settings, Drive, Apps/Internet, Nav) — open, usable, returns to HOME | **85%** | `tools/six_tile_witness.py` / `tools/g2_combined.py`: per tile `open=true` (real frame pixels) and `home=true` from the **stock vehicle input command 0x20** (`ClientBroker::sltForceInputNotification` → `CommandManager` → `requestShow(HMI_2115)`), proved by a counted new carousel requestShow | 🟢 **5 of 6 tiles PASS counted stock HOME** (`open=true`, `home=true`, `show_delta=1`, `home_proof=counted-requestShow-1`, `verdict=pass`, `ROOTFS_SHA_MATCH=YES`): Media (`d91c9436`, `evidence/g2-home-w39-media-2026-12-12-slot3/`), Drive (`a31cc4d0`, `evidence/g2-home-w41-drive-2026-12-12-slot1/`), Apps (`1bf57510`, `evidence/g2-home-w41-apps-2026-12-12-slot2/`), Settings (`b3523fe1`, `evidence/g2-home-w42-settings-2026-12-12-slot1/`), Phone (`06696d21`, `evidence/g2-home-w42-phone-2026-12-12-slot2/`). Only Navigation remains open for 6/6. **NavKit milestone:** with early shipped FDWatcher init, both crash counters are cleared to 0 (`0x38f8b2cc=0`, `0x3823a168=0`, `FDWATCH after=0x75414f18`, `944cb8a1`, `evidence/nav-astra-fdwatch-2026-12-12-slot8/`); NavKit still exits before bus ownership. See [current board](notes/STATUS-2026-12-20.md). |
| G3 | Status line: real HH:MM clock + temperature rendered by the shipped UI | **90%** | Stock-lane PNG with real clock/temp text read from group data; no fake text | 🟢 **ACCEPTED 2026-12-06** (`53be85c8`): real shared-window 1920×720 frame shows clock and temperature text; 0 failed units/crashes. Sidebar right-bar gear placement fix verified at runtime (`d58e6581`, `evidence/astra-sidebar-rw-2026-12-12-slot6/`: `NAC_RT_STATUSBAR_RW_POS observed=1600`, `left_gear_zone=0`, `right_gear_zone=743`); mock outside-temp sensor path open. |
| G4 | Climate/AC: real climate UI driven by mock CAN/sensor data through real service paths | **60%** | Climate screen frame from shipped QML fed by mock sensor providers | 🟡 **Real frame + `ClimateService` ownership + mock signal consumption + `ST_CLIM_TYPE_CFG=1`/`ST_CLIM_TYPING_CFG=1`/`ST_CLIM_AC_MAX_CFG=1` verified via real PCL** (`evidence/climate-g4-rct-2026-12-11-slot3/`). Full interactive controls acceptance remains open. |
| G5 | Media: mock song/library data through real persistence (RCT/PCL); real Media app browses and plays | **55%** | Media app browsing mock library + playback state via real audio service | 🟡 Media app opens, stock writer produces a valid 31.7 KB SQLite DB (`evidence/media-quiescent-stock-db-2026-12-10-slot7/`), shipped `/usr/bin/mms` owns `com.contiautomotive.Multimedia` in 4 s (`NAC_RT_MMS_SERVICE=1`, `evidence/mms-service-optin-2026-12-11-slot8/`), and the jukebox path is verified live: real `/usr/bin/mms` answers `ListDevices` with `jukebox`/`plug:default`/`int32 513` and `MediaApplication` opens (`pixels=10712`; `849cbda4`, `evidence/astra-mms-jukebox-2026-12-12-slot6/`). Browsing/playback next. |
| G6 | Apps/Internet: mock connectivity so real apps open and render through real paths | **30%** | Internet app content rendered with mock connectivity provider | 🟡 App opens and Qt D-Bus trace captured (`evidence/internet-app-dbus-2026-12-10-slot4/`); connectivity/content provider still unproven. |
| G7 | Settings: fully navigable real settings UI with mock car data | **50%** | Settings screens navigable in witness; mock vehicle data visible in real UI | 🟡 Settings opens, input delivery to Qt verified, opt-in hit probe (`2877f97d`) and ICE-mode PCL fixture (`4bfbf013`) merged; sub-screen navigation (0003→0006) and B9 profile name row remain open. |
| G8 | Zero host-side stand-ins: every bridge-rendered UI page is replaced by real shipped UI, or is a documented exception with a replacement ticket | **100%** | Audit: no host-drawn UI pages in the tree; exceptions listed in STATUS | ✅ Enforced; only stand-ins are compositor placement + input mapping, documented. |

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
snapshot; current evidence and limitations are on `notes/STATUS-2026-12-20.md`.

| # | Criterion | Current scope and historical evidence |
|---|---|---|
| D0 | **Engineering budget (added 2026-11-27; tightened 2026-11-28):** cold boot → carousel **stage 1 ≤ 45 s, stretch ≤ 30 s** on the owner Mac, measured by `tools/bench_boot.py`; no manual guest commands. The original ≤ 90 s number is a floor | 🟢 Historical 90 s floor met, 65.5/78.1 s. **≤45 s unmet**: settled default-pace baseline 63.5/63.0 s; experimental faster entry pace 45.8/47.4 s, all 7 markers, zero gate wait (`zeron/orch-boot45-entrypace` `b8c503a`). The experiment is not a released default or a stock-lane reliability verdict. See [current board](notes/STATUS-2026-12-20.md). |
| D1 | Real WHD carousel + both status bars, real clock/date and temperature text | 🟡 Real carousel and both status bars; G3 verified visible clock and temperature in a shared-window capture. A visible date and the mock-sensor temperature path remain unproven. |
| D2 | All six tiles open their **shipped** binaries and show a real app screen: Media, Phone, Navigation, Applications/Internet, Settings, Drive | 🟢 5 of 6 tiles pass counted stock HOME with real open + HOME-return frames (Media/Drive/Apps/Settings/Phone, see G2 evidence); Navigation still exits before bus ownership. An all-six pass is unmet. |
| D3 | Sidebar HOME returns to the carousel; app switching and relaunch work | 🟢 Met on 5 of 6 tiles under the counted stock-HOME rule (`open=true`, `home=true`, `show_delta=1`, `home_proof=counted-requestShow-1`); Navigation remains the exception. |
| D4 | Vehicle-dependent screens show **mock data** through the same service interfaces as the car (speed, gear, fuel/range, odometer, temperatures, doors, climate, drive/eco) | 🔴 partial: sensor/vehicle mocks exist, not wired to screens |
| D5 | Radio/media mock tuner, station list, source list, playback state; null audio sink | 🔴 mocks exist, walled off in radio/audio hooks |
| D6 | Phone shows real "no phone connected"/paired states from a mock telephony/BT stack; CarPlay service state visible, real iPhone session out of scope | 🟡 phone tile renders; mock stack minimal |
| D7 | Navigation reaches its real map/guidance screen with mock GPS + local map dataset; Internet reaches its real primary panel with mock connection | 🟡 NavKit crash counters cleared to 0 and the MapUpdate mock path is verified end-to-end (`fbf51c62`: zero crashes across NavKitApp + NavigationApp, `requestMapVisibilityStatus=0` answered, connected stream); no map frame yet. Internet has a real open frame; connectivity content is pending. |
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

**Boot measurement update (2026-12-12):** with the GPT 3 MHz 1.0x real-time clock fix and `NAC_RT_FAST_BOOT=1`, carousel time went from 204.1 s to **64.9 s** (3.1x faster; `evidence/boot-bench/gpt3mhz-astra-fast-1.json`; promoted to the `run-real.sh` default). The ≤45 s goal is still unmet. The native QEMU 11.1.4 LCDIF Cocoa build (`run-native-qemu.sh`) is verified live (`ef943b82`/`ed22bd8a`, `evidence/native-qemu-2026-12-12-slot2/`: 1920×720, 335,891 non-black pixels, first `fb_frame=56.9 s`, `NAC_NATIVE_TABLET=/dev/input/event0`); the capture shows the left/right sidebars while the centre UI remains black — the stock Wayland/Vivante stack does not yet render onto the native `/dev/fb0`.

**Boot measurement update (2026-12-06, board §7.18):** on the
`zeron/orch-boot45-entrypace` experimental branch, two settled baseline boots
reached carousel at 63.5/63.0 s and two with faster UART entry pacing at
45.8/47.4 s, all with seven markers and zero gate wait. This is a measured
improvement, **not** a ≤45 s pass or a stock-lane reliability verdict.
The owner accepts roughly 46–47 s for now and has de-prioritized further speed
optimization in favor of end-to-end UI functionality; the formally stated
≤45 s goal above remains unmet unless explicitly revised.

**Current focus (2026-12-14):** Trace stock HOME through the Master to
`HMI_2115` and verify the carousel on stock scanout. Wave 81 reached
registration provider entry with an empty HOME filter list, and Wave 82
hit the observer's opcode guard. Both witnesses reported `pass=false`.
See the [current board](notes/STATUS-2026-12-20.md).
The prior Wave 71 assignments were Slot 3:
retained 6-tile `HMI_2115` carousel plus a Settings tap response on
`/dev/fb0`; Slot 5: VUC/persist `/dev/persist` ready plus the boot stall
past `REPORT_BEGIN` (W70 Slot 5 `no-report`). P3 real-UI breadth is mostly
delivered — five of six tiles pass counted stock HOME, the sidebar gear fix
and Drive's ICE OBC
panel selection are verified at runtime, the shipped media daemon answers with
a real jukebox device, Navigation runs both of its processes crash-free against
the MapUpdate mock (frame swap pending), and CarPlay S3 has the shipped service
active with its DIPO availability gate seeded through the real PCL, and the
AEC `ManagementService` answers the `onLaunchApplication(app_id=5)` launch
probe with `rc=0` (`ce7d7b08`). Realistic
app data (Media browsing/playback, Climate interactive controls, Internet
connectivity content), reliable startup, the boot stage-1 ≤45 s / stretch ≤30 s
lane and Navigation's map frame are the remaining critical path. The CarPlay
track (P4/P5) continues as service-state evidence lands.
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

**Architectural pivot (Wave 59/60, 2026-12-12):** the remaining stock-OS work
moves away from 1-by-1 per-app manual patches toward genuine
hardware/kernel/bus virtualization, planned in
`notes/re/native-stock-os-gaps-2026-12-12.md` (ranked P0–P5 gaps),
`notes/re/nac-w4-hardware-boundary-inventory-2026-12-12.md` (verified
hardware-boundary map), `notes/re/winston-fbdev-design-2026-12-12.md`
(Option B: a 32-symbol software `libGAL` + `/dev/galcore` shim so unmodified
`wayland.service` + `winston` render onto `/dev/fb0`) and
`notes/re/vuc-sim-emmc-storage-2026-12-12.md` (`ntw.ko` `vuc_sim` devices, a
`Data-mnt-wt` `/dev/persist` storage image kept `snapshot=on`). P0 also fixes
the `21a4000.i2c` DTB timeout storm; P3 covers USB OTG gadget role switching.
The `run-native-qemu.sh --stock-os` lane already boots the unmodified stock
`/sbin/init` (`systemd`, `rt-stock-full.cpio.gz`) on the patched QEMU
(`mxsfb` at 3.5 s, 3 MHz GPT; `udevd` auto-binds the `usb-tablet` on `input0`;
17/20 watched units active; `fb0_lit=false`,
`evidence/native-stock-os-2026-12-12-slot2/`).
**W61–70 update (2026-12-13):** scoped software libGAL + Mesa `wl_shm`
clients now composite real stock sidebars/chrome onto `/dev/fb0`
(19 °C/12:14/icons, W64 caa61162; `evidence/p0-native-lvds-2026-12-13/`),
seat-bound MT touch is delivered to seat 1 with measured stock reactions
(W68 Slot 4 `LOADING...` dialog; W70 Slot 4 sustained Notification Center
panel, `pass=false` under the causal threshold), and `--stock-ui` plus the
snapshot-safe VUC/persist seam landed (W69). Centre 6-tile carousel remains
black upstream; Wave 71 Slot 3/Slot 5 items above are the open P0/P1/P2 path.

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
2. **QEMU only through `sh tools/qemu_gate.sh`**. The owner Mac supports ten
   numbered slots; use at most three guests for the current validation waves
   (two during runtime builds) to avoid contention. Use one worktree per guest
   and leave no QEMU running at the end of a session.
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
2. `notes/STATUS-2026-12-20.md` — current verified state and priorities.
3. `notes/INDEX.md` — which notes are current vs historical.
4. `notes/FLEET-BRIEF-2026-11-29.md` — gate and evidence discipline.
5. `notes/UPSTREAM-WATCH-2026-11-27.md` — external context (what exists publicly).
