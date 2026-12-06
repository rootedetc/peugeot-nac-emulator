# Tour witness + home-bar run2 — offline run prep (W13, 2026-12-06)

**Lane:** `zeron/orch-tour-prep` · **Worker:** W13 (offline, no QEMU) ·
**Branch base:** `main` @ `633c6e9` (rebased; prep written against `ae30e0f`) ·
**Status:** prep only; nothing below was run.
**Honesty:** `vehicle_tested=false`, `installable=false`. No QEMU, no gate lock,
no `prepare_rt` build in this lane. No host-drawn UI, no invented coordinates,
no pre-rendered frames. Every claim below cites shipped QML bytes, a committed
note, or committed code; anything unmeasured is labelled **no-claim** with the
observation that would settle it.

**Sources reconciled:** `notes/screen-tour-2026-11-28.md`,
`notes/home-bar-2026-11-28.md`,
`notes/settings-0014-calibration-2026-11-29.md`,
`notes/fleet-uicontrols-2026-11-29.md`, and the read-only `zeron/f3-tour-bar`
lane (`3049766` + commit `af12521`, tour-driver parts only).

**Board context this prep assumes:** `notes/STATUS-2026-11-29.md` §7.2 rows
1/6/11 — HOME B1/B2 still blocks the HOME leg, `f3-tour-bar` is unmerged but
its tour-driver fix is now ported here (see §6).

---

## 0. One-line answer

* **MEDIA_0001 tour — READY to run** (1 step, tile root, real evidence path
  exists: 25 recorded `requestShow name=MEDIA_0001SkinLogic.qml`).
* **SETTINGS_0014 tour — BLOCKED, not runnable as declared.** The committed
  route models `SETTINGS_0006` as tile-delivered; the shipped QML says the
  Settings tile shows `SETTINGS_0003` and `SETTINGS_0006` sits behind its
  bottom-left *Secondary access* button, whose `ButtonRow` geometry is not
  statically readable (§2.2). One frame + one rect are missing; do **not**
  spend a slot on it until they exist. A one-boot diagnostic is offered in §3.3
  and is explicitly **not** a tour attempt.
* **Home-bar run2 — READY to run as a D2/tile run**, and it is **expected to
  fail closed on the HOME leg** until B1/B2 lands. Its value today is the tile
  leg plus the HOME ladder evidence naming the stop (§4.3).

---

## 1. What each deliverable is

### 1.1 The tour witness (`tools/screen_tour_witness.py`)

One tile-to-screen route per boot (the runner drives exactly one app stream).
`--screen` accepts a unique basename. The runner acquires the gate itself, then
delegates boot, tile click, the reviewed clicks, the raw-frame capture and the
HOME check to `tools/six_tile_witness.py`. Pass is per step and fail-closed
(§4.1), plus the run-level HOME rule (§4.2).

### 1.2 The physical home bar (`tools/home_bar.py` / `home_bar_witness.py`)

A **host control surface** (Tk window) that presses the same stock paths a
mouse click on the real bar would. Its window never draws into the emulated
1920×720 frame; the viewer refuses any `click` record (`HOME_BAR_CONTROL_REFUSED`),
so a stale window cannot press a guessed coordinate. The bar itself has **no
click rectangles** — its buttons are commands, listed in §2.3.

---

## 2. Consolidated step lists and rects (fail-closed)

All WHD coordinates are frame coordinates (1920×720). A reviewed app click is
checked *after* the viewer's `subtract320` transform against its own
`item_bounds` in the app's 1280×720 surface; a point is accepted only inside
`320 ≤ x < 1600` and inside its rectangle.

### 2.1 MEDIA_0001 — runnable, 1 step

Manifest row (committed): `HMIApplications/Media/qml/MediaHMILib/MEDIA_0001SkinLogic.qml`,
stream `media`, entry `status=existing_tile_route`, parent
`.../Carousel/MenuPopup_GeneralMenuLogic.qml`, `action=sltOpenMediaScreen()`,
`xy=[568,120]`, no `item_bounds`.

| Step | Target QML | Delivered by | WHD point | Rect | Status |
|---:|---|---|---|---|---|
| 1 | `MEDIA_0001SkinLogic.qml` | **six_tile's own tile click** (the route root) | `(568,120)` = `whd_center('media')` | — (tile cell, no rect) | ready |

**Why no second click:** the tile click already opened Media, so the screen the
step captures *is* that open. Re-sending its carousel coordinate with the app
focused would land app-local `(248,120)` inside the shipped Media UI, i.e. a
stray press on a control the route never reviewed. The driver now records such
a step as `placement=tile-entry`, `naci_queued=<the tile click's ack>`, and
proves it from the app's own open-stage `requestShow` + `NAC_TOUR_GL_FRAME`
(driver change §6.1). Real evidence the open-stage show exists: 25
`NAC_HMI_TRACE requestShow name=MEDIA_0001SkinLogic.qml id=0xc4ac30` lines in
`evidence/r19/console-final.log`.

### 2.2 SETTINGS_0014 — declared 2 steps, shipped app needs 3

Committed route (`tools/screen_tour_manifest.json`, `route()` result):

| Step | Target QML | Parent in manifest | WHD point | Rect (app-local) | Status |
|---:|---|---|---|---|---|
| 1 | `SETTINGS_0006SkinLogic.qml` | carousel popup, `tile(settings)` | `(568,600)` | `[0,360,427,360]` | reviewed — **topology wrong** |
| 2 | `SETTINGS_0014SkinLogic.qml` | `SETTINGS_0006SkinLogic.qml` | `(960,540)` primary | `[427,360,427,360]` | reviewed estimate |
| 2′ | same, fallback | same | `(533,540)` `no_datetime` | `[0,360,427,360]` | reviewed estimate |

**What the shipped QML actually says** (44.07.33.32 UI extraction, read-only;
`firmware/w4-44.07.33.32/unpacked/ui/media/datastore/ui/HMIApplications/Settings/qml/SettingsHMILib/`):

* `SETTINGS_0003SkinLogic.qml` — **`PrimaryScreen`**, `context: "SETTINGS_0003"`
  (the Settings tile root; `notes/fidelity-2026-11-28.md` row 17 records it open,
  33,786 px). Its `bottomArea: ButtonRow` → `leftButtonArea` holds a
  `LabelButton` with `text: "settings_1001_Button_SecondaryAccess"` and
  `onClicked: screenManager.requestShow(prScreenID_Z1_11)` with the comment
  *"Open secondary panel: SETTINGS_0006_SecondaryPanel"*.
  sha256 `0d41df6e62194d7e4d81ed43d5b5858878ef0becb8efffb01c45ddcd4c1659b0`.
* `SETTINGS_0006SkinLogic.qml` — **`SecondaryScreen`**, `context: "SETTINGS_0006"`,
  title `settings_2515_Label_PanelTitle`; one `SmartGrid { itemsInUpperRow: 3 }`
  with six `TwoToneButton`s. `settings_options_combine_perso` is the **5th**
  (middle cell, row 2), `visible: SettingsApi.getCombinePersoAvailable()`,
  `onClicked: screenManager.requestShow(prScreenID_Z1_55)`.
  sha256 `d5c261550de49d518e514812d8a1cf7a6fb09d84b35836a5599a1b52ffb909fb`.
* `SETTINGS_0014SkinLogic.qml` — **`ConfirmableSecondaryScreen`**,
  `context: "SETTINGS_0014"`, title `hmi_1104_Label_MenuTitle`. This is the
  Combine-Perso cluster/skin list — so step 2's `(960,540)` rect is the *button
  in `SETTINGS_0006` that opens 0014*, exactly as its manifest parent says. That
  part is consistent.
  sha256 `03eb76b5840c9068c19f32ebfd223ab0c2373fc845d0c65364472103ad8ed67b`.

**The gap (evidence-backed, not an inference):** the tile cannot show
`SETTINGS_0006`. The declared step 1 is therefore unprovable and the route is
missing one hop:

| True step | Target QML | Delivered by | WHD point | Status |
|---:|---|---|---|---|
| 1 | `SETTINGS_0003SkinLogic.qml` | six_tile's tile click at `(568,600)` | — (tile cell) | ready (tile root, same rule as §2.1) |
| 2 | `SETTINGS_0006SkinLogic.qml` | click the **Secondary access** `LabelButton` (bottom-left `ButtonRow`) | **UNREVIEWED** | **blocked**: `ButtonRow`/`LabelButton` are UiKit native types; width is `dpiPx(140)` (±`200` max, `fillWidth`, `fillHeight`), but the row origin/height and the content-slot inset are not in QML — the same unmeasured factor as `notes/settings-0014-calibration-2026-11-29.md` §4 |
| 3 | `SETTINGS_0014SkinLogic.qml` | click Combine Perso cell in `0006` | `(960,540)` `[427,360,427,360]`, fallback `(533,540)` `[0,360,427,360]` | reviewed estimate (§2.2 note below) |

**Next offline job (no slot):** capture/obtain one real `SETTINGS_0003` frame
(the app open is already in `evidence/guard-settings/01-settings-open.png`),
read the bottom-left button's pixel box from it, convert to app-local
subtract320 space, add it as a `reviewed_coordinates` row for `SETTINGS_0006`
with `parent: SETTINGS_0003SkinLogic.qml`, `action: requestShow(prScreenID_Z1_11)`,
then re-run `python3 tools/screen_tour_witness.py --screen SETTINGS_0014SkinLogic.qml`
(no `--run`) and require the 3-step path. Do **not** guess the rect: a wrong
rect either does nothing (fails closed, wasted slot) or presses another control
(which the exact-QML show rule would catch, but the run would still be burnt).

**Also still an estimate, unchanged:** step 3's cell assumes the `SmartGrid`
fills the whole 1280×720 app surface. `SecondaryScreen` draws a title, so the
grid may start below it; the run's `attempts_used` says which placement (if
any) worked and the fallback covers only the Time/Date-hidden case.

### 2.3 Physical home bar — commands, no rects

Bar order and keys (`tools/home_bar.py`): `HOME AC NAV PHONE MEDIA SETTINGS
DRIVE APPS` = keys `1..8`; the `Home` key is HOME. Every press goes through the
guest FIFO mailbox, one command in flight, ack matched on `seq` + per-window
token, retries with a new seq, `NAC_HOME_BAR_QUEUE_FULL` on overflow.

| Button | Stock path (guest) | Evidence that can pass |
|---|---|---|
| **HOME** | `sh /tmp/nac/nac-home-bar.sh home` → `nac-home-cmd.sh` → ClientBroker `sltForceInputNotification(v:s="HMIInternalApplication", i:32)` (vehicle command `0x20`) → `CCarouselHandler::sltInputCommandReceived` → `requestShow(HMI_2115)` | guest ack + broker `reply=ok` + a **strictly larger counted** `NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml`. Host focus is never evidence. **Not a screen click.** The old `(120,150)` click was removed (it is the notification/settings icon on 44.07). |
| **AC** | `nac-home-bar.sh climate`: `NameHasOwner com.ovip.hmi.ClimateHMIService`; if owned → `sltShowClimateScreen int32:0`, else `NAC_HOME_BAR_AC_UNAVAILABLE reason=no_service_owner` | **record-only** — never a pass until a climate service owner exists (G4/B4). Note the probe name itself is now known to be wrong: W11 (`notes/re/climate-service-ownership-2026-12-06.md`) found no shipped component registers `com.ovip.hmi.ClimateHMIService`; the adaptor registers **`com.ovip.hmi.ClimateService`**, and ownership is guarded in `ClimateDataServiceRegister::registerService()` (`0x378d3ac8`). So run2's AC line will read `no_service_owner` by construction; renaming the probe is a B4-lane change, not this prep's. |
| **NAV / PHONE / MEDIA / SETTINGS / DRIVE / APPS** | `nac-tile-apps.sh start <tile>` (the same launcher the carousel router uses) + viewer focus on that stream | guest ack + the tile's **own new frame sequence** + focus + the launcher's own marker |

There is no BACK button: the shipped WHD shell has no verified BACK control and
inventing one would be a fake control. HOME (`0x20`) is the stock return.

**Note a stale line in `notes/home-bar-2026-11-28.md` §7/§8:** it says the
witness does not press HOME (`home_attempted=false`). That is superseded —
`tools/home_bar.py` now maps HOME to `kind="guest"` with the injector
(`notes/fleet-uicontrols-2026-11-29.md` §1), so run2 **does** press it and the
verdict fails only on `guest_home_show` while B1 is open.

---

## 3. Exact gated commands (paste-ready)

Slot is the orchestrator's `GO slot=<n>`; ports shift by `100*(n-1)` and come
from `tools/qemu_slots.py` (`5555-5561`, `5655-5661`, `5755-5761`). Every lane
except instant-boot sets `NAC_RT_STREAM_PARK=0`; in a multi-slot window
`NAC_RT_SMP=1`. Host class to record in every report:
`host_class=owner-mac qemu=11.1.4 slot=<n>`.

### 3.1 Preflight — offline, immediately before the slot request

```sh
cd /Users/marko/.local/share/opencode/worktree/b7cbce/orch-tour-prep
test -e firmware || ln -s /Users/marko/Documents/peugeot/firmware firmware

# FULL build (no NAC_RT_MINIMAL): the minimal variant writes
# build/libNacStreamBridge.minimal.so and never packs guest/libNacStreamBridge.so,
# so the guest would run a bridge without NAC_TOUR_GL_FRAME and every tour step
# would fail closed at the post-show GL-sequence check.
python3 tools/prepare_rt.py
python3 - <<'PY'
import gzip
d = gzip.open('emulator-rt/images/rt.cpio.gz','rb').read()
assert b'NAC_TOUR_GL_FRAME' in d, 'packed bridge has no tour GL marker'
assert b'nac/nac-home-bar.sh' in d or b'nac-home-cmd.sh' in d
print('payload ok', len(d), 'bytes')
PY
sh tools/check_host.sh | tail -3     # expect ROOTFS_IMAGE_OK + 747 tests, no payload-launcher FAIL
```

Baseline recorded here 2026-12-06: `ROOTFS_IMAGE_OK
sha256=6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`;
`check_host.sh` = 747 tests, 1 pre-existing error
(`test_instant_boot.TestFleetSlots` needs the not-built initrd). Build with no
other guest running (or at most two).
This worktree had **no** `firmware` symlink and **no** `emulator-rt/images/rt.cpio.gz`
at prep time — both are required before any run.

### 3.2 Run A — MEDIA_0001 tour (the run that can close its step)

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=<n> \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
python3 tools/screen_tour_witness.py --run \
  --screen MEDIA_0001SkinLogic.qml \
  --evidence evidence/tour-2026-12-06/media0001-run1
```

The runner acquires `tools/qemu_gate.sh` itself (do **not** wrap it in a second
gate), takes the tile route, and on a B8 stall retries into
`evidence/tour-2026-12-06/media0001-run1-attempt2` (up to 4). The verdict is
read from the **last** attempt that has a summary (`home-access.json.evidence_dir`
names it).

Expected today, by design: step 1 **passes** (real frame + show), and the
run-level verdict is **`SIX DONE pass=False`** because the HOME leg still has no
counted carousel show. That split is the deliverable of run A; label it
"screen step proven, HOME leg no-claim (B1/B2)".

### 3.3 Run B — SETTINGS_0014, OPTIONAL diagnostic only

```sh
# NOT a tour attempt. Only if the orchestrator wants the missing fact now.
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=<n> \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
python3 tools/screen_tour_witness.py --run \
  --screen SETTINGS_0014SkinLogic.qml \
  --evidence evidence/tour-2026-12-06/settings0014-diag1
```

Expected: step 1 fails closed with `screen_tour.error = "no current guest
requestShow for exact QML filename"` (the Settings app log shows
`SETTINGS_0003`, not `SETTINGS_0006`), no `screen.json`, and the app log is the
evidence that settles §2.2. Label it **no-claim, route gap confirmed/refuted** —
never "Settings tour attempted". If the log instead shows `SETTINGS_0006` from
the tile click, the manifest topology is right and §2.2 must be revised.

### 3.4 Run C — home-bar run2 (D2 tile leg + HOME ladder)

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=<n> \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
sh tools/qemu_gate.sh /usr/bin/python3 tools/home_bar_witness.py \
  --out evidence/home-bar-2026-12-06/run2 \
  --tile media --step-timeout 240 --deadline 600 --dump-console
```

`home_bar_witness.py` does **not** gate itself — the `sh tools/qemu_gate.sh`
wrapper is required (it is what exports `NAC_QEMU_SLOT`, which the witness turns
into `--ports`/`--stream-names`). Optional extra: `--buttons
HOME,MEDIA,PHONE,SETTINGS,DRIVE,APPS,NAV` presses each once and verifies each on
its own stream (AC is record-only).

Expected today: tile leg **pass**, HOME leg **fail closed** with
`missing=[guest_home_show]` and `home_proof=none`; `home.chain` names the last
stock stage reached (today: at best `filter_ret`, per B1) and whether
`HKs disabled because of event guard` appeared. That is the run2 result until
B1/B2 closes — do not hold the slot for a green bar.

---

## 4. Pass criteria per step, and the labelling rules

### 4.1 One captured step (`frame_error`, unchanged by this lane)

All of the following, on the step's own stream and log window:

1. **Input accepted**: the tile click's NACI ack (tile root), or a reviewed
   click inside its own `item_bounds` with `click_transform=subtract320`.
2. **Real frame**: raw 1920×720, exactly `1920*720*3` RGB bytes.
3. **Real pixels**: non-black count ≥ the tile threshold — media 8000,
   settings/drive/nav 3000, phone/apps 2000 — and the saved PPM re-validates
   the same dimensions + sha256.
4. **Guest show**: the last `NAC_HMI_TRACE requestShow name=<exact QML> id=<id>`
   in the window has the exact filename and a non-null id.
5. **Guest capture**: `NAC_TOUR_GL_FRAME seq=<frame.sequence>` occurs **after**
   that show line.
6. **No failure marker** in the window: `NAC_RT_CAPTURE_SKIP`,
   `NAC_TILE_APP_EXIT`, `Segmentation fault`, `Aborted`.
7. **Fresh across steps**: a step after the first must be a new sequence and
   different pixels from the previous step (the first step is exempt: its parent
   is the tile's own open frame).

A step writes `NN-<QML>/` with `screen.png`, `screen.ppm`, `guest.log` (first
line `NAC_SCREEN_TOUR_STEP index=… screen=… sequence=… sha256=…`) and
`screen.json` (`placement`, `attempts_used`, `pixel_proof`).

### 4.2 The run-level verdict (`summary_verdict`, fail-closed, unchanged)

The route must be fully captured in order, `summary.pass is True`,
`drawn_page is False`, and **for the tile's stream**: `home` + `home_queued`
true with `home_proof ∈ {guest-hmi-carousel-show, guest-marker}` — i.e. a
counted guest carousel `requestShow` above the pre-command baseline. Host focus
alone is never accepted. Emulator-drawn pages (`NAC_PAYLOAD_MENU_ENABLED`,
`NAC_RT_WHDSHELL_REQUEST=1`, `PORTAL_MENU`) force `pass=False`.

`home-access.json` (new, §6.1) is **descriptive only**: it says whether HOME
dispatched, the last ladder stage, and the exact blocker. It never turns a
failed run into a pass.

### 4.3 Labelling rules (apply to whatever run2 produces)

* A run ending `SIX DONE pass=False` is **no-claim for the route**, even when
  step PNGs exist. Cite a step only as "step N captured: `<qml>` seq=N
  sha256=…", never as "screen proven".
* Cite a frame only together with its `screen.json` sha256 + GL sequence; never
  cite a PNG alone, and never cite `zz-final.png` as a screen.
* `home_proof=host-focus-only` / viewer `focus` / `home.focus` are **routing**,
  not evidence.
* AC on the bar is `record_only` (`no_claim=record_only_until_climate_service_owner`).
* A B8 stall (`SIX PREFLIGHT … no OWNED`, `tag=no-master`) is a labelled retry;
  only the last attempt's summary may be read (`final_evidence`, §6.2).
* An aborted/killed run keeps its evidence and is labelled as aborted, never
  deleted and never counted.
* Every report line carries `host_class`, `slot`, and the evidence path.

---

## 5. Post-run checklist (paste-ready, ~20 s)

```sh
EV=evidence/tour-2026-12-06/media0001-run1        # or the -attemptN dir
python3 - "$EV" <<'PY'
import json,sys,pathlib
ev=pathlib.Path(sys.argv[1]); s=json.loads((ev/'summary.json').read_text())
t=s.get('screen_tour') or {}
print('pass=',s.get('pass'),'tag=',s.get('tag'),'drawn_page=',s.get('drawn_page'))
print('captured=',[r['screen'].split('/')[-1] for r in t.get('captured') or []])
print('requested=',[r.split('/')[-1] for r in t.get('requested') or []])
print('steps=',[(x['index'],x['screen'].split('/')[-1],x['sequence'],x['sha256'][:12])
                for x in t.get('steps') or []])
print('error=',t.get('error'))
d=s.get('detail',{}).get('media',{})
print('home: proof=',d.get('home_proof'),'queued=',d.get('home_queued'),'pixels=',d.get('pixels'))
PY
cat "${EV%-attempt*}/home-access.json"
```

Verdict mapping: step files present + `pass=False` only because of `home*` →
"screen step proven, HOME no-claim". `error` non-null → the named step rule
failed; quote it verbatim.

---

## 6. Harness fixes on this branch (code, offline-tested)

Both commits are on `zeron/orch-tour-prep` (not merged). Nothing else in
`tools/` was touched; shipped QML/binary bytes were only read.

### 6.1 `f8841ae` — tile-root steps, first-step staleness, per-run HOME verdict, slot ports

1. **Tile-root step is capture-only.** `Tour.step`'s baseline phase clicked a
   tile route's root a second time (carousel `(568,120)` → app-local
   `(248,120)`) and its `click_in_item` check rejects `existing_tile_route`
   rows, so a MEDIA_0001 route died before capture. The root now uses the tile
   click's own ack and the app log from line 1, and records
   `placement=tile-entry`.
2. **`previous_step`.** `frame_error`'s "must be newer" test was unconditional;
   the first step's parent is the tile's own open frame, so it could never
   pass. Ported from the reviewed `zeron/f3-tour-bar` work (`af12521`).
3. **Per-step tokens + `home-access.json`.** Each `guest.log` opens with
   `NAC_SCREEN_TOUR_STEP`; `six_tile_witness` writes `screen_tour.steps` and the
   pre-click carousel count; the tour writes `home-access.json`
   (`home_dispatch`, `home_stop`, `home_blocker`, `accepted`, `ladder`). Also
   ported from `af12521` (plus backfilling the baseline into steps captured
   before the count is read).
4. **Slot ports were pinned before the gate assigned one.** The tour passed
   `SIX_PORTS=5555-5561` down to a child the gate had put on slot 2/3 (=
   collision with the lane owning 5555). `child_env()` now forwards only a
   caller's explicit override and lets `six_tile_witness` resolve
   `NAC_QEMU_SLOT`.

### 6.2 `e0ef680` — read the retried attempt

`six_tile_witness` retries a `no-master` boot into `<ev>-attempt<n>`; the tour
read `<ev>/summary.json` only, so a good attempt 2 was judged by attempt 1's
no-claim summary. `final_evidence()` selects the last attempt that holds a
summary and records `home-access.json.evidence_dir`.

### 6.3 Offline test evidence (no QEMU)

```sh
PYTHONPATH=tools python3 -m unittest test_screen_tour -v   # 21 tests, OK
python3 tools/uicontrols_selftest.py                       # fail-closed cases OK
python3 tools/screen_tour_witness.py                       # 505 rows / 485 SkinLogic
python3 tools/screen_tour_witness.py --screen SETTINGS_0014SkinLogic.qml
#   -> SETTINGS_0006SkinLogic.qml -> SETTINGS_0014SkinLogic.qml  (the declared 2-step route)
python3 -m unittest discover -s tests
# pre-port baseline on the old base: 22 asset-missing failures; after rebasing on
# 633c6e9 exactly one remains — test_instant_boot.TestFleetSlots needs the
# initrd that only a prepare_rt build creates in this worktree. No failure is in
# a file this lane touched (verified by stash + rediff before the rebase).
```

**Not ported from `f3-tour-bar`** (out of scope for a prep lane, they touch the
guest HMI lane): its `nac_home_trace.c`/`libNacHomeTrace.so` changes,
`hmi-start.sh`, `qemu_rt3.py`, and its own boot-retry default. The HOME ladder
markers the new verdict reads are the ones main's shim already logs.

---

## 7. Blocked / open, with the next observation

| # | Blocker | Next observation |
|---|---|---|
| T1 | `SETTINGS_0014` route topology (§2.2) | one `SETTINGS_0003` frame → reviewed rect for the bottom-left *Secondary access* `LabelButton`; then the offline `--screen` path must be 3 steps. Needs no slot. |
| T2 | `SETTINGS_0014` step 3 content box (UiKit `SmartGrid` origin, title bar) | the run's `attempts_used` + `screen.json` placement; if both placements miss, calibrate from the parent frame (same method as T1) |
| T3 | HOME leg (B1/B2) | run A/C give `home-access.json` / `home.chain`: the last ladder stage and whether `emit_words` fired. A pass needs a counted carousel show — W1's `orch-home12` lane owns that. |
| T4 | No payload in this worktree | `prepare_rt.py` full build at the slot (§3.1); the tour cannot pass without `NAC_TOUR_GL_FRAME` in the packed bridge |
| T5 | B8 boot stall (~50 %/boot) | retries are labelled per attempt; read the last summary only (§6.2) |

No runtime slot requested: run A/C belong to whichever worker gets the next
`GO slot=<n>`; run B only if the orchestrator wants T1's fact from the guest.

---

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
No QEMU, no gate lock, no guest build in this lane. Nothing above is a screen
claim.
