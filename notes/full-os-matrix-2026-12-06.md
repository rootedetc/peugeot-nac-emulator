# Full-OS witness matrix — offline row list and fail-closed tile re-proof plan

**Worker/lane:** W22, queue row 11 (D2/D9), `zeron/orch-witness-matrix` /
`b7cbce/orch-witness-matrix`. **Base at start:** `00dfc8e`; rebased onto
`origin/main` `feab03f` before committing this note. **Pass type:** **OFFLINE**
— no QEMU was started, no gate slot or lock was taken, no gated command was
run. Host class for the offline tooling only: `owner-mac` / Darwin arm64.

**Honesty invariants:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Nothing here is a new runtime claim. Every
"state" cell is either (a) a committed evidence path, (b) the board's
`notes/STATUS-2026-11-29.md` §7.5 verdict, or (c) output of the offline
validators in this pass. No PNG was rendered, no frame was synthesized, no
screen was accepted from a summary alone.

---

## 0. TL;DR

1. `python3 tools/full_os_witness.py --matrix --no-run` is **red**:
   **0 of 18 required rows PASS**, exit code **1**. Six tile rows report
   `missing summary`; twelve extra rows report `no screen driver evidence
   directory` (§1). That is the correct fail-closed state, not an error in the
   command.
2. **All six tiles need re-proof.** Media/Phone/Settings/Drive are only
   *historically* `pass=true`; their committed summaries have
   `home_proof=None`, `frame=None`, `bridge_loaded=None`, `gl_swap=None`, so
   they fail the current validator outright. Apps' newest post-fail-closed run
   proves `open` and **rejects** HOME (`host-focus-only (rejected)`). Nav never
   opens (`rc=139`). HOME dispatch is the single shared blocker: the HMI exits
   **139** immediately after the stock `0x20` emit, before a counted carousel
   `requestShow` (§4).
3. The matrix is **18 grouped rows over a 505-row manifest**, but only 16 rows
   have a static member mapping. `boot_welcome` and `carplay` have none, and a
   grouped row can currently be claimed by one `screen.json`. This is the
   largest remaining harness gap (§5, gap G8).
4. Seven harness gaps were fixed offline on this branch: `--help` no longer
   boots QEMU; committed PNG evidence can now be re-hashed (raw `*.ppm` is
   gitignored); `--no-run` no longer overwrites the summary it audits; a
   single-run evidence directory can be re-proved; and HOME now requires a real
   HMI frame plus a counted `requestShow` delta. Tests: 21 self-test checks,
   19 fidelity tests, 0 QEMU (§5–§6).

---

## 1. What the offline command actually says

Command (exactly as tasked):

```sh
python3 tools/full_os_witness.py --matrix --no-run
```

Full log: `evidence/full-os-matrix-2026-12-06/matrix-no-run.log` (RC=1).
Abridged:

```
FULL target=media start
FULL target=media rc=1 pass=False seconds=0.0
... (media, phone, settings, drive, apps, nav: all rc=1 pass=False)
FULL screen=carousel status=UNCOVERED fails=['no screen driver evidence directory']
FULL screen=statusline status=UNCOVERED fails=['no screen driver evidence directory']
FULL screen=media status=UNCOVERED fails=['missing summary']
FULL screen=media_tabs status=UNCOVERED fails=['no screen driver evidence directory']
FULL screen=phone status=UNCOVERED fails=['missing summary']
FULL screen=phone_states status=UNCOVERED fails=['no screen driver evidence directory']
FULL screen=settings status=UNCOVERED fails=['missing summary']
FULL screen=settings_subpages status=UNCOVERED fails=['no screen driver evidence directory']
FULL screen=drive status=UNCOVERED fails=['missing summary']
FULL screen=apps status=UNCOVERED fails=['missing summary']
FULL screen=apps_online status=UNCOVERED fails=['no screen driver evidence directory']
FULL screen=nav status=UNCOVERED fails=['missing summary']
FULL screen=nav_map status=UNCOVERED fails=['no screen driver evidence directory']
FULL screen=climate status=UNCOVERED fails=['no screen driver evidence directory']
FULL screen=popup status=UNCOVERED fails=['no screen driver evidence directory']
FULL screen=boot_welcome status=UNCOVERED fails=['no screen driver evidence directory']
FULL screen=shutdown status=UNCOVERED fails=['no screen driver evidence directory']
FULL screen=carplay status=UNCOVERED fails=['no screen driver evidence directory']
FULL DONE pass=False evidence=.../evidence/full
```

Why the two different `UNCOVERED` reasons:

* a **tile** row is read from `<evidence>/<tile>/summary.json` (or, after this
  branch's fix, a flat `<evidence>/summary.json` that contains that tile);
* an **extra** row needs `<screen-evidence>/<row>/screen.json` + the frame
  file. No such driver exists for any extra row yet.

The validator's contract is in `tools/full_os_witness.py`:
`SCREENS` (`:50`), `validate_tile_evidence` (`:288`),
`validate_screen_evidence` (`:346`), `validate_matrix` (`:423`). It fails
closed: a missing driver is `UNCOVERED`, never skipped. The 18 required rows are
`REQUIRED_SCREENS` (`:71`) and are exactly the rows enumerated in §2.

---

## 2. The row list: expected real frame and fail-closed criteria

### 2.1 Common rules applied to every row

**Tile rows (`kind=tile`, driven by `tools/six_tile_witness.py`, one fresh boot
per tile):**

| # | Rule | Source marker / field |
|---|---|---|
| T1 | `summary.pass=true` and `drawn_page=false` | `summary.json` |
| T2 | the tile click reached the guest and the shipped app launched | `NAC_TILE_ROUTER_QUEUED tile=<t>`, `NAC_TILE_APP_LAUNCH tile=<t>` |
| T3 | the app's **raw stream** has ≥ its threshold non-black px | `detail.pixels` (media 8000, nav 3000, settings 3000, phone 2000, apps 2000, drive 3000) |
| T4 | the shipped process ran the bridge and presented a GL surface | `NAC_RT_BRIDGE_LOADED`, `NAC_RT_GLDIAG swap#`; `capture_skip=false` |
| T5 | a real 1920×720 frame from `glReadPixels`, attributed to the tile stream | `frame.w/h=1920/720`, `frame.stream=<t>`, `frame.source=glReadPixels` |
| T6 | the saved frame still hashes to the summary's raw-RGB SHA-256 | `frame.sha256` re-hashed from PPM **or committed PNG** (`tools/full_os_witness.py:105`) |
| T7 | the composed frame is not black | frame non-black ≥ threshold |
| T8 | HOME is a **guest** return, not host focus | `home=true`; `home_proof ∈ {guest-hmi-carousel-show, guest-marker}`; `home_frame` is a real 1920×720 `hmi` frame whose hash matches |
| T9 | `guest-hmi-carousel-show` carries a **counted** delta | `home_show_count > home_show_baseline` where the count is `NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml` in `/tmp/nac-combined-hmi.log` before/after the stock command |
| T10 | no failure marker in the app log | no `Aborted`, `Segmentation fault`, `NAC_TILE_APP_TIMEOUT`, `NAC_TILE_APP_NO_BUS`, `NAC_TILE_APP_START_FAIL`; no `NAC_RT_CAPTURE_SKIP` |

**Extra rows (`kind=extra`, need a per-screen driver that writes
`<row>/screen.json` + `screen.ppm`/`screen.png`):**

| # | Rule | Source |
|---|---|---|
| E1 | `screen.json` names the row and `pass=true` | `validate_screen_evidence` |
| E2 | pixel source is `glReadPixels`; `w/h=1920/720`; a real `NAC_RT_GLDIAG swap#` marker is listed | `pixel_proof` |
| E3 | `stream` is set; shell rows use `hmi`, app rows name the app stream | `SHELL_SCREENS` (`tools/full_os_witness.py:79`) |
| E4 | the frame file (PPM or committed PNG) re-hashes to `pixel_proof.sha256` | `ppm_sha256` |
| E5 | non-black ≥ `threshold`; optional `regions[]` can require per-band `min_nonblack` / `min_bright` (`luma_min`, default 150) | region validator, new on this branch |
| E6 | if `requires_home`, `home_proof` must be guest evidence | existing rule |
| E7 | no host-drawn bridge page may appear in the run | `drawn_page` / G8 |

> **Content is not yet machine-checked by non-black alone.** A black app over
> live sidebars can exceed a low threshold; `regions[]` narrows that, but the
> "is it the right shipped panel?" check is still a human review of the PNG
> until per-row region/template checks are authored. This is gap **G8/G9** in
> §5 and is why every row below names the shipped surface it must show.

### 2.2 The 18 required rows

`manifest` = SkinLogic screens mapped to that grouped row by
`tools/screen_audit.json` §4 (a screen can feed more than one row). "State
2026-12-06" is the fail-closed verdict, not the historical label.

| # | Row | Kind / stream | Expected real frame (shipped owner → content) | Row-specific fail-closed criteria (on top of T1–T10 / E1–E7) | Manifest | State 2026-12-06 |
|---:|---|---|---|---|---:|---|
| 1 | `carousel` | extra / `hmi` | `MenuPopup_GeneralMenuLogic.qml` in `HMIInternalApplication`: real WHD carousel between the two stock 320 px sidebars | regions: left 0–320 ≥1000, right 1600–1920 ≥1000, centre 320–1600 >0; `NAC_RT_COMBINED_CAROUSEL_READY` logged | 15 | **UNCOVERED** — real frame exists (`evidence/p0-stock-mac7`, 466,755 non-black) but no `screen.json` driver |
| 2 | `statusline` | extra / `hmi` | `LWHDScreenUILogicZ5.qml` + `RWHDScreenUILogicZ5.qml`; `SETTINGS_0001_Group_TimeLogic_WHD.qml` (clock) + `SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml` (temp) | `hmi` frame; top-band regions for left (temp) and right (clock) with `min_bright` at `luma_min=150`; no `--:--` placeholder; both labels `item_vis=1 in_frame=1` | 15 | **UNCOVERED** — W2: 0 bright px in both 0…90 bands on every frame; no pixels (`evidence/statusline-2026-12-06/`, board §7.5) |
| 3 | `media` | tile / `media` | `MediaApp` / `MEDIA_0001SkinLogic.qml`: real media primary panel (source/list/tabs) | T1–T10; content review of the PNG | 27 | **FAIL (historical-only)** — `evidence/r25`: pass/open/home=true, pixels=10,712, but `home_proof=None`, `frame=None`, no GL markers → validator FAIL |
| 4 | `media_tabs` | extra / `media` | MediaApp sources/list/options/picture/video (`MEDIA_*`, `PICTURE_*`, `VIDEOTV_*`) | one `screen.json` per reached tab; click coordinates reviewed; data via real library/RCT | 27 | **UNCOVERED** — no tab driver |
| 5 | `phone` | tile / `phone` | `PhoneApplication` / `PHONE_0004SkinLogic.qml`: real "No phone connected"/BT search panel | T1–T10; content review | 72 | **FAIL (historical-only)** — `evidence/r32`: pass/open/home=true, pixels=11,904, but no proof/frame/GL fields |
| 6 | `phone_states` | extra / `phone` | PhoneApplication paired/contacts/dial/BT states (`CONNECT_*`, `ADDRBOOK_*`) | each state has its own frame; real telephony/BT service path, no invented text | 72 | **UNCOVERED** — no driver, no mock BT/telephony state |
| 7 | `settings` | tile / `settings` | `SettingsApp` / `SETTINGS_0003SkinLogic.qml`: real profile panel (Audio, Turn off screen, Profile 1/2/3) | T1–T10; content review | 24 | **FAIL (historical-only)** — `evidence/guard-settings`: pass/open/home=true, pixels=33,786, but no proof/frame/GL fields |
| 8 | `settings_subpages` | extra / `settings` | `SETTINGS_0006/0013/0014/0040/0050/0070/0071/0101/0103/0110/0111/0121/0123/0200/0203/0206`, `Tab*` | reviewed click rectangle per subpage; `SETTINGS_0006`/`0014` are the two manifest `subpage_navigation` rows | 24 | **UNCOVERED** — root panel only; no subpage driver |
| 9 | `drive` | tile / `drive` | `DriveApplication` / `DRIVE_0001SkinLogic.qml`: real Flow/Statistics/Charge panel | T1–T10; content review | 81 | **FAIL (historical-only)** — `evidence/guard-drive`: pass/open/home=true, pixels=22,428, but no proof/frame/GL fields |
| 10 | `apps` | tile / `apps` | `InternetApplication` / `INTERNET_0005SkinLogic.qml`: real Apps/Internet primary panel | T1–T10 (the only row with a post-fail-closed open proof) | 58 | **FAIL — HOME rejected.** Newest run `evidence/home-2026-12-06/orch-home12-run2`: `open=true pixels=4316`, `home_proof=host-focus-only (rejected)`, exit 139 |
| 11 | `apps_online` | extra / `apps` | InternetApplication online/content/browser/weather panels (`INTERNET_*`) | real connectivity provider through shipped names; no mock text | 58 | **UNCOVERED** — no provider/driver |
| 12 | `nav` | tile / `nav` | `NavigationApp` + GenKit/`NavKitApp` / `NAVIGATION_0001SkinLogic.qml`: real map/guidance | T1–T10; a real map frame, not a splash or error page | 117 | **FAIL / no-claim** — `NAC_TILE_APP_EXIT tile=nav rc=139 secs=111`; crash anchor `libNavKit.NDS.so+0x38f8b2cc`; no pixels |
| 13 | `nav_map` | extra / `nav` | real map + guidance states, roads/labels | data through real map interfaces; NDS dataset staged read-only; no invented map pixels | 117 | **UNCOVERED / blocked** — W10: a placeholder cannot boot-to-map; OD1 dataset mandatory |
| 14 | `climate` | extra / `climate` | `ClimateHMILib` / `CLIMATE_*` with real sensor values (21 °C, outside temp) | real `com.ovip.hmi.ClimateService` owner (W11 corrected name); a host stream port must be added to `nac_tile_router.PORTS` (only 5562 exists guest-side) | 24 | **UNCOVERED / no-claim** — run8 B8 no-master, no AC frame (`evidence/climate-2026-12-06/run8/`) |
| 15 | `popup` | extra / `hmi` | `HMISystemPopups` `ONOFF_0010–0017`, `DIAGNOSIS_*`, FOM popup; stock `sltRequestShowFOMPopup` | `hmi` stream; one frame per popup trigger; real NSM trigger, no drawn page | 8 | **UNCOVERED** — historical FOM popup `evidence/r28/02-popup.png` (163,978 px), but no `screen.json` |
| 16 | `boot_welcome` | extra / `hmi` | `ScreenUILogicZWelcome.qml`; stock Peugeot welcome art via `NAC_RT_PEUGEOT_WELCOME=1` | `hmi` stream; real welcome window before carousel; capture before the compositor drops it | 0 mapped | **UNCOVERED** — historical `notes/REALTIME-EMU.md:324-327` (13,983 px), not re-captured |
| 17 | `shutdown` | extra / `hmi` | `HMI_StandByPanel.qml`; real NSM shutdown/standby transition | `hmi` stream; one frame per standby/shutdown state; real NSM request | 15 | **UNCOVERED** — never attempted |
| 18 | `carplay` | extra / `carplay` | `CarPlayApplication` / `CarPlayHMILib` `INTERNET_0605/0608/0701/07011/6003/0008/0020` | app stream; `com.ovip.carplay.CarPlayQtService` owner; state screen only, no phone session | 0 mapped (7 CarPlay screens are `matrix_rows: []`) | **UNCOVERED / blocked** — service owner=0, no frame |

**Row → manifest gaps (from `tools/screen_audit.json`):** framebuffer 109,
service_owner 272, map_dataset 117, subpage_navigation 2, screen_data 5.
Runtime status of the 485 SkinLogic rows is still `open 5 / blocked 1 /
not_attempted 499`; `tools/screen_audit.py --check` is in sync (505 rows).

**Rows with no manifest mapping:** `boot_welcome` (the welcome QML is mapped to
`carousel`/`statusline`/`shutdown`) and `carplay` (7 screens exist, matrix list
empty). This is a plan/docs gap, not a runtime one — see G10 in §5.

---

## 3. Tile re-proof under the fail-closed rule

### 3.1 Which tiles need re-proof and why

All six. The re-proof rule is not "the app opened once"; it is
**real app frame pixels + a counted guest carousel `requestShow` after the
stock HOME command, in one post-fail-closed run, with hashes that survive a
committed checkout** (T1–T10). No tile meets that today.

| Tile | Board §7.5 label (historical) | Newest evidence / exact marker | Open under fail-closed? | HOME under fail-closed? | Re-proof needed because |
|---|---|---|---|---|---|
| **Media** | PASS (historical) | `evidence/r25/summary.json`: `pass=true`, `media open=true home=true pixels=10712`; PNG `evidence/r25/01-media-open.png` | **No** — no `home_proof`, `frame`, `bridge_loaded`, `gl_swap` fields; predates the provenance contract | **No** — HOME counted from host focus in the old rule; `grep -c NAC_HMI_TRACE` = 0 in that log (fidelity §A.3) | both legs |
| **Phone** | PASS (historical) | `evidence/r32/summary.json`: `pass=true`, `open/home=true`, `pixels=11904` | **No** — same missing provenance | **No** — same host-focus rule | both legs |
| **Settings** | PASS (historical) | `evidence/guard-settings/summary.json`: `pass=true`, `open/home=true`, `pixels=33786` | **No** — same missing provenance | **No** — same host-focus rule | both legs |
| **Drive** | PASS (historical) | `evidence/guard-drive/summary.json`: `pass=true`, `open/home=true`, `pixels=22428` | **No** — same missing provenance | **No** — same host-focus rule | both legs |
| **Apps** | real frame, HOME rejected | `evidence/home-2026-12-06/orch-home12-run2/summary.json`: `open=true pixels=4316`, `bridge_loaded=true gl_swap=true`, `frame.stream=apps`, `sha256=2dbc0449…`; `home=false`, `home_proof=host-focus-only (rejected)`; `SIX_HMI_BASE_COUNT=1` → `SIX_HMI_HOME_COUNT=1`; `NAC_RT_COMBINED_EXIT=139` | **Yes** (post-fail-closed) | **No** — HMI exits 139 before a counted carousel show | HOME leg + a run where the HMI survives the emit |
| **Nav** | rc=139, no-claim | `NAC_TILE_APP_EXIT tile=nav rc=139 secs=111` (run1); run2-mapw4: `rc=139 secs=101` (retry 64), anchor `libNavKit.NDS.so+0x38f8b2cc`, `pixels=0`, `open=false` | **No** — no app frame at all | **No** — nothing to return from | open leg first; HOME is moot until a frame exists |

> **Do not "fix" the historical rows by relabelling them.** They are valid
> historical runs; under the current evidence standard they are simply not
> acceptance. Re-run them.

### 3.2 Exact per-tile pass criteria (the re-proof definition)

Every tile re-proof must satisfy **all** of:

1. **One fresh post-fail-closed run** with `SIX_EVIDENCE` inside this
   worktree (`$PWD/evidence/...`, never the main worktree), `NAC_RT_STREAM_PARK=0`,
   gate-assigned slot, `host_class=owner-mac qemu=11.1.4 slot=<n>` recorded.
2. **Tile open:** `NAC_TILE_ROUTER_QUEUED tile=<t>`, `NAC_TILE_APP_LAUNCH
   tile=<t>`, `NAC_RT_STREAM_CONNECTED`, `NAC_RT_BRIDGE_LOADED`,
   `NAC_RT_GLDIAG swap#` in `<t>.log`; `detail.pixels ≥ threshold`
   (media 8000, phone 2000, settings 3000, drive 3000, apps 2000, nav 3000).
3. **Real frame:** 1920×720, `stream=<t>`, `source=glReadPixels`,
   `frame.sha256` re-hashes from the saved frame (PPM now, committed PNG after
   this branch), composed non-black ≥ threshold.
4. **Expected content:** the PNG visibly shows the shipped screen named in §2
   (Media `MEDIA_0001`, Phone `PHONE_0004`, Settings `SETTINGS_0003`, Drive
   `DRIVE_0001`, Apps `INTERNET_0005`, Nav `NAVIGATION_0001` map/guidance).
   Non-black alone is not enough; record the visual review in the run note.
5. **HOME dispatch:** `home_queued=true` (guest acknowledged the stock
   `0x20` via `NAC_TILE_HOME_CMD sent=1 command=32`), `home_focus='hmi'`,
   **and** a strictly new counted
   `NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml`
   (`SIX_HMI_HOME_COUNT > SIX_HMI_BASE_COUNT`), recorded as
   `home_show_baseline`/`home_show_count`.
6. **HOME frame:** `home_frame` is a real 1920×720 `hmi` frame with its own
   SHA-256 that re-hashes from the saved file; non-black > 0.
7. **Fail-closed negatives:** `pass=true`, `drawn_page=false`, no
   `Aborted`/`Segmentation fault`/`NAC_TILE_APP_TIMEOUT`/`NAC_TILE_APP_NO_BUS`,
   no `NAC_RT_CAPTURE_SKIP`.
8. **Acceptance re-run:** `python3 tools/full_os_witness.py --matrix --no-run
   --screens <t> --tiles <t> --evidence <run-dir>` exits 0.

Until criterion 5/6 can be produced, a tile stays **no-claim**, even if 1–4
pass. That is exactly the Apps state today.

### 3.3 Exact per-tile commands (runtime; do not run offline)

One tile per fresh boot. Replace `<n>` with the gate-assigned slot and `<t>`
with the tile; the gate exports `NAC_QEMU_SLOT`, so `qemu_slots` shifts ports
by `100*(slot-1)`.

```sh
# in b7cbce/orch-witness-matrix, with an explicit orchestrator GO slot=<n>
sh tools/qemu_gate.sh env \
  SIX_TILES=<t> \
  SIX_EVIDENCE="$PWD/evidence/full-os-2026-12-06/<t>" \
  SIX_DEADLINE=2400 SIX_APP_WAIT=180 \
  NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
  PYTHONDONTWRITEBYTECODE=1 \
  python3 -u tools/six_tile_witness.py

# offline acceptance of that one run (no QEMU):
python3 tools/full_os_witness.py --matrix --no-run \
  --screens <t> --tiles <t> \
  --evidence "$PWD/evidence/full-os-2026-12-06/<t>"
```

All six tiles in one gated chain (six boots; the gate is held across them):

```sh
sh tools/qemu_gate.sh env \
  SIX_EVIDENCE="$PWD/evidence/full-os-2026-12-06/run1" \
  SIX_DEADLINE=2400 SIX_APP_WAIT=180 \
  NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
  PYTHONDONTWRITEBYTECODE=1 \
  python3 -u tools/full_os_witness.py \
  --evidence "$PWD/evidence/full-os-2026-12-06/run1" --app-wait 180
```

**Slot need for this pass: none** (offline complete). **The next run needs one
slot per tile boot.** With HOME unfixed, the expected honest result of any tile
run is `open=true, home=false, home_proof=host-focus-only (rejected)` plus
`NAC_RT_COMBINED_EXIT=139`; do not spend slots blind-rerunning until §4's
discriminating observation lands.

---

## 4. HOME dispatch — the shared blocker for five of six tiles

Board §7.5 (W1 HOME) is the authoritative latest state:

* **Filter leg MET.** All five `InputEventsFilter::acceptInput` returns are
  `ret=1` for the carousel line `0f,00,24,05,00`; the emitted output is the
  stock `0x20` (`out=20000000,b2000000…`). Evidence
  `evidence/home-2026-12-06/orch-home12-run2/console-final.log` lines
  2226/2234/2236/2240/2250/2252/2254/2256/2258/2264/2266 (on
  `zeron/orch-home12`, commit `ffae737`).
* **B2 MET.** `runup_cleared prev=1 now=0
  name='ovip-sys-conn-internet-app.service'` on a real app frame
  (`pixels=4316`).
* **HOME dispatch NO-CLAIM.** `SIX_HMI_BASE_COUNT=1` →
  `SIX_HMI_HOME_COUNT=1` (no new carousel show), `NAC_RT_COMBINED_EXIT=139`
  immediately after the emit; `summary.json` says
  `"home_proof": "host-focus-only (rejected)"`. Correlation (ret=1 runs exit
  139, ret=0 runs do not) is **not** causation.
* **Run3 / attempt2:** both boots were B8 `tag=no-master` (master never owned
  `org.ovip.uifwk`), so no app/filter leg ran. That is retry 2 of the 2-retry
  cap; **no blind rerun**.
* **Offline root-cause candidate (W1, unmerged):**
  `CommandManager::commandReceived` rewrites SSW from the broker's 4-byte
  command, so the faithful 5-byte `/dev/vuc_key` HOME command is
  `{0f,01,24,05,01}`. This is a hypothesis to test, not a proven fix.

**Next discriminating observation (one master-owning boot, HOME probe OFF):**
capture the HMI fault PC/LR at the exit-139 point (non-minimal bridge build /
`NAC_RT_CRASH_PRELOAD=1`) and decide between (a) the D-Bus
`sgnInputCmdReceived` handler, (b) `CCarouselHandler::sltInputCommandReceived`,
and (c) `requestShow(HMI_2115)`. If the fault is in the carousel handler, the
5-byte command shape is causal; if it is earlier, the shape is irrelevant.
**A tile HOME PASS is impossible until this run exists**, for Media/Phone/
Settings/Drive/Apps alike; Nav has no frame to return from yet.

---

## 5. Harness gaps found (and what was fixed on this branch)

### 5.1 Gap inventory (the Fix column is what this branch did)

| # | Gap (concrete) | Why it mattered | Fix |
|---|---|---|---|
| G1 | `tools/six_tile_witness.py` ignores argv; `--help` boots QEMU and writes evidence into the cwd (recorded incident, board §7.7) | a documentation command started a guest and wrote into main's tree | `main()` argv guard: `--help` prints usage and exits 0; any other option exits 2; evidence dir is created only after the guard (`tools/six_tile_witness.py:1148-1171`) |
| G2 | `full_os_witness` re-hashed only `*.ppm`, but `evidence/**/*.ppm` is gitignored — **no committed evidence could ever validate** | `--no-run` was unusable on a checkout/CI | stdlib PNG decoder + `read_frame()`; hashes the same raw RGB from a committed PNG (`tools/full_os_witness.py:105-201`) |
| G3 | `--matrix --no-run` wrote `<evidence>/summary.json`, overwriting the very summary it audited | an audit could destroy the run's own evidence | no-run writes `full_os_report.json`; the input summary is never touched (`:585`) |
| G4 | a single-run evidence dir (e.g. W1 run2's `summary.json` at the root) was reported `missing summary` | offline re-proof of an existing run required copying files into `<evidence>/<tile>/` | no-run accepts a flat `<evidence>/summary.json` when it contains the requested tile; tile evidence dir follows it (`:533-546`) |
| G5 | the non-black threshold was measured on the **composed** frame, whose sidebars are ~336k px | a black app could pass a 2,000 px threshold on sidebar art alone | `detail.pixels` (raw app stream) is now required ≥ threshold (`:305`) |
| G6 | HOME acceptance was a bare `home_proof` string; the saved HOME frame was discarded | a claim could not be checked without a rerun, and "real frame pixels" was not enforced | witness records `home_frame` + `home_show_baseline`/`home_show_count`; validator requires a 1920×720 `hmi` frame with a matching hash and `count > baseline` (`tools/six_tile_witness.py:985-989`, `tools/full_os_witness.py:251-286`) |
| G7 | shell rows `popup`/`boot_welcome`/`shutdown` were rejected when they used the `hmi` stream | three required rows could never pass | `SHELL_SCREENS` (`:79`) |
| G8 | a grouped row could be claimed by one `screen.json` (15/24/27/58/72/81/117 members) | exactly the over-claim the audit warns about (fidelity §B.3) | **not fixed — proposal below** |
| G9 | `statusline`/`carousel` row content (clock/temp, sidebars) had no per-region check | non-black alone cannot prove clock/temp text | `regions[]` with `min_nonblack`/`min_bright`/`luma_min` added (`:230`, `:396-414`); the status-line **driver** is still missing, so the row stays UNCOVERED |
| G10 | 18 required rows, only 16 have a `matrix_rows` mapping (`boot_welcome`, `carplay` unmapped) | a row can never be traced to its 505-manifest members | **not fixed — proposal below** |
| G11 | missing tile summary is labelled `UNCOVERED` ("no evidence") like a missing driver | conflates "driver not written" with "run not captured" | **not fixed — cosmetic proposal** |
| G12 | `climate` has no host stream port (`nac_tile_router.PORTS` has six app ports; only the guest script knows 5562) | the climate row cannot capture a frame even if the app renders | **not fixed — belongs to the climate lane** |
| G13 | `SIX_BOOT_RETRIES` defaults to 3; a six-tile chain can boot up to 18 times | time/cost, not a false pass | **not changed**; documented here |

### 5.2 Proposed fixes not made (need a design decision or another lane)

**G8 — grouped-row member coverage (highest value).** Add an optional
`members` array to `screen.json`:

```json
{"screen": "media", "members": [
  {"qml": "MEDIA_0001SkinLogic.qml", "evidence": "MEDIA_0001.png", "pass": true},
  {"qml": "MEDIA_0006SkinLogic.qml", "pass": false,
   "reason": "subpage click geometry unproven"}]}
```

Validator rule: if `members` is present, the row is `PARTIAL` (not PASS) unless
every mapped member is `pass=true` or has an explicit, reviewed
`out_of_scope` reason; if absent, the row is `PARTIAL` and the report says so.
This turns a one-frame claim into an honest coverage statement without
inventing evidence.

**G10 — row mapping.** Either add `boot_welcome`/`carplay` to
`tools/screen_audit.json` `matrix_rows` (welcome: `ScreenUILogicZWelcome.qml`;
carplay: the 7 `CarPlayHMILib` screens) or mark them `out_of_scope` in
`SCREENS` with a reason. Until then, §2's `manifest` column is 0 for both.

**G11 — status vocabulary.** Report `NO-EVIDENCE` for a missing
`summary.json`/`screen.json`, `NO-DRIVER` for a missing extra-row driver
directory, and keep `UNCOVERED` for both in the exit code. Purely diagnostic;
no acceptance change.

**G12 — climate port.** Add `climate: 5562` to `nac_tile_router.PORTS` and a
listener name, then a `climate` driver. This is a runtime change and belongs to
W5/W11, not this offline lane.

### 5.3 What the fixes do **not** do

* They do not make any row PASS. The 18-row matrix is still red, correctly.
* They do not relax a criterion. Every new check is additive; the only
  behaviour widened is "a committed PNG is an acceptable container for the
  same raw RGB bytes" and "HMI-shell rows may name the `hmi` stream".
* They do not touch firmware/QML/shipped binaries, and no QEMU was started.

---

## 6. Tests and evidence for this pass

All commands are offline (no QEMU, no gate):

| Check | Result | Log |
|---|---|---|
| `python3 tools/full_os_witness.py --matrix --no-run` | RC=1, 18/18 rows UNCOVERED/FAIL (expected) | `evidence/full-os-matrix-2026-12-06/matrix-no-run.log` |
| `python3 tools/full_os_witness.py --self-test` | **PASS**, 21 checks | `evidence/full-os-matrix-2026-12-06/self-test.log` |
| `python3 -m unittest tests.test_fidelity_harness -v` | **OK**, 19 tests | `evidence/full-os-matrix-2026-12-06/unittest-fidelity.log` |
| `python3 -m unittest tests.test_no_fake_ui tests.test_screen_audit tests.test_fidelity_harness` | **OK**, 48 tests; audit in sync 505 rows | same run, output in this note |
| off-line re-proof of W1 HOME run2 (PNG-only copy) | RC=1; `home_proof='host-focus-only (rejected)'`; input `summary.json` untouched | `evidence/full-os-matrix-2026-12-06/w1-run2-reproof.log` |
| `python3 tools/six_tile_witness.py --help` / `--dry-run` | text exit 0 / refused exit 2; no guest | `evidence/full-os-matrix-2026-12-06/witness-argv-guard.log` |

The W1 run2 source summary is copied verbatim (metadata only) to
`evidence/full-os-matrix-2026-12-06/w1-run2-summary-source.json` for
traceability; its PNGs stay on `zeron/orch-home12`.

---

## 7. Exact next-run plan (needs a slot; do not run offline)

Priority follows the board's CEO order and the HOME dependency:

1. **HOME discriminating run (1 slot, one boot)** — W1's lane, not this one:
   `NAC_HOME_PROBE` off, master-owning boot required, capture the HMI fault
   PC/LR at exit 139; then decide the 4-byte vs 5-byte `/dev/vuc_key` shape.
   Without this, every tile HOME re-proof will repeat `host-focus-only
   (rejected)`.
2. **Apps re-proof (1 slot)** — the only tile with a post-fail-closed open
   frame; rerun after step 1. Command in §3.3.
3. **Media/Phone/Settings/Drive re-proof (1 slot each)** — historical evidence
   is not acceptance; run the same command with `<t>`.
4. **Nav open leg** — blocked on OD1 (real NDS tree) and the map-data service
   owners; no tile HOME until a frame exists.
5. **Extra rows** — in parallel, offline: author `screen.json` drivers
   (carousel/statusline/popup/welcome/shutdown first; they are the shell
   surfaces the owner sees on every screen). Each driver needs a real frame and
   the §2.1 E1–E7 fields; `regions[]` now lets carousel assert both sidebars and
   statusline assert bright clock/temp pixels.
6. **Acceptance** — after each run:
   `python3 tools/full_os_witness.py --matrix --no-run --screens <row> --tiles <tile> --evidence <run-dir>`.
   A full green matrix additionally needs the G8 member-coverage decision.

**Slot request:** none for this pass (offline). The next runtime step needs
**one slot** for the HOME discriminating boot; tile re-proofs need one slot per
tile afterwards. This worker is not READY-waiting.

---

## 8. Honest limitations

* No runtime claim was made or re-verified. The historical Media/Phone/
  Settings/Drive rows are quoted from their committed summaries, not re-run.
* The PNG re-hash path was tested on synthetic PNGs and on W1's committed run2
  PNGs; it assumes the witness saved the same frame it hashed (true in
  `save()`, where `latest_frame` and `composited_frame` are the same object
  after `_refresh`). It is not a substitute for a fresh run.
* `regions[]` is a mechanism, not proof: no status-line or carousel driver
  exists, so no region check has run against a real guest frame.
* A grouped row still cannot be proven by one frame (G8). Do not read any
  future single-frame `carousel`/`media` PASS as covering 15/27 members.
* The HOME root-cause candidate (5-byte `{0f,01,24,05,01}`) is an offline
  hypothesis from W1's analysis; only a master-owning boot with the fault PC/LR
  can confirm or reject it.
* `vehicle_tested=false`, `installable=false`; the firmware, NAND/eMMC and SWL
  were never written; no QEMU was started in this pass.

---

*W22 deliverable; queue row 11 (D2/D9). Harness commits are listed in the
report to the orchestrator; this note is the offline row list and re-proof
plan.*
