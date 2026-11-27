# External "NAC Fullscreen Lab 44.07.33.32" bundle — integration assessment

**Date:** 2026-11-23 (Europe/Zagreb)
**Assessed by:** `lab-integration` subagent (write scope: this file ONLY)
**Source:** `~/Downloads/NAC_Fullscreen_Lab_44.07.33.32/` — **READ-ONLY**, Italian
"Android Auto a schermo intero" research patch, revision 3, EXACT firmware
`44.07.33.32_NAC-r0`.
**Author:** this note only. No other file in the workspace was modified; no QEMU,
`tools/prepare_rt.py`, build, or write to `firmware/`, `repos/`, `patched/`,
`emulator-rt/` or the Downloads bundle was performed.

> **MANDATORY FLAGS — carry into every doc that mentions this work:**
> `scope = OFFLINE RESEARCH CANDIDATE`, `vehicle_tested = false`,
> `installable = false` (manifest) / `installability_verified = false` (plan),
> `original_input_files_modified = false`. These are the bundle's own claims, not
> our achievements. See §3 and §5.

---

## 0. BOTTOM LINE (read this first)

**This "external" bundle is not external to our project.** The three functional
files in it are **byte-identical (same SHA-256)** to copies already vendored at
`repos/peugeot-nac-android-auto-fullscreen/`:

| Bundle file | SHA-256 | Our vendored copy | Identical |
|---|---|---|---|
| `patch_fullscreen_plan.json` | `75c52d25c5af91c941330c3c3f0e4ace92b02822cf9bcadb6081f80081c0fdb7` | `repos/peugeot-nac-android-auto-fullscreen/patch_fullscreen_plan.json` | ✅ |
| `patch_fullscreen_lab.py` | `fdd28ff85cd13e5a74b4a5f5ba656c01a913baebdcb3a9e89bc794fc532d5e53` | `repos/peugeot-nac-android-auto-fullscreen/patch_fullscreen_lab.py` | ✅ |
| `config_laboratorio.py` | `c49b69509020a33df4103772951fcc3d6064a8c7e7e30a8d3f0aa36592c7d341` | `repos/peugeot-nac-android-auto-fullscreen/config_laboratorio.py` | ✅ |

`tools/stage_aa_candidate.py` **imports `patch_fullscreen_lab` and
`config_laboratorio` directly from that repo** (lines 166-176), re-pins the plan
and every original firmware file by SHA-256 (lines 58-79, 111-159), calls
`patch_fullscreen_lab.prepare()` into a fresh `emulator-rt/build/aa-candidate/r3/`
directory, and re-verifies every product. `tools/prepare_rt.py::stage_aa_candidate()`
packs those products into `emulator-rt/guest/aa-candidate/<rev>/` →
`/nac/aa-candidate/<rev>/` in the initramfs. The guest toggle
`emulator-rt/guest/nac-payloads/scripts/aa-fullscreen-real.sh` bind-mounts the
candidate over the stock `libAAutoHMILib.so.1.0.0` and writes the plan
`/home/root/cfg`, with an instant hash-verified revert. `run-payload-test.sh`
is its automated witness.

**Runtime-verified already** (`notes/TASK3-PAYLOAD-LANE-MEMO.md`,
`notes/PAYLOAD-MENU-EMU.md` §"Real AA candidate lane"): staged products are
```
aauto_geometry_and_crop.offline.so      518940  416c2547…  (bundle candidate_sha256)
sidebars_with_native_focus.offline.so   421304  c206d418…  (bundle candidate_sha256)
AAutoScreen.candidate.qml                3237  c12b2629…  (bundle QML_CANDIDATE_SHA256)
cfg.candidate (1080p, heigthMargin=360)  119  82dd06f7…  (render_cfg(PROFILE))
```
and the apply/revert witness passed (`PAYLOAD WITNESS PASS (real)`), with
`vehicle_tested=false`, `installable=false`. The research write-up now in
nac-exploit-lab (private) §3 and `patched/` show
the same binaries were also produced by `tools/apply_patch.py` with every
`before_hex` chunk and both `candidate_sha256` values matching.

**Consequence:** for the AA-fullscreen goal there is **nothing new to
incorporate**. The honest work left is (1) documenting this cross-reference,
(2) carrying the no-vehicle / license flags, (3) optionally hardening our cfg
validation and generalising the reversible-toggle verification. This bundle is
an **AA graphics patch, not an emulator/services fix**, and it helps **none** of
the STATUS §H.5 / §6 open blockers (see §4).

---

## 1. Cross-reference: bundle geometry / QML / cfg vs OUR project

### 1.1 WHD geometry — CONFIRMED, with exact files

| Claim | Verdict | Exact evidence in OUR project |
|---|---|---|
| Panel **1920×720** | ✅ CONFIRMED | `emulator-rt/guest-src/nac_rt_resolution.h`: `NAC_RT_WHD_W 1920`, `NAC_RT_WHD_H 720`; `notes/STATUS-2026-11-23.md` §0 line 262; `notes/REAL-COMPOSITOR.md` §1 |
| **320 px** sidebars, left `0..320`, right `1600..1920` | ✅ CONFIRMED | `nac_rt_resolution.h`: `NAC_RT_WHD_SIDEBAR 320`; `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/share/ovip/ScreenManager/ScreenAreas.ini` `[WHD]` `@Rect(320 0 1280 720)`; `notes/VIEWER-MULTISTREAM.md` lines 71-72 |
| **1280×720** content area `x 320..1600` | ✅ CONFIRMED | same `ScreenAreas.ini` (all three of `MINISTATUSBAR`, `STATUSBAR`, `FULLSCREEN` are `@Rect(320 0 1280 720)`); `nac_stream_bridge.c` line 708; `notes/REAL-COMPOSITOR.md` line 31 |

Exact files located in our rootfs (task 1):
- `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/share/ovip/ScreenManager/ScreenAreas.ini` — **the** `ScreenAreas.ini`; `[WHD]` block at lines 16-19.
- `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/qt5/qml/UiKit/libdeclarative_uikitplugin.so.1.0.0` + `qmldir` — the UiKit plugin that supplies `ScreenInfo`, `DisplayCategory` (SD=0/HD=1/WHD=2/HD9=3, per `notes/HANDOFF-PROMPT.md`), and the `Screen` / `FullscreenContentScreen` base types.
- `firmware/w4-44.07.33.32/unpacked/ui/media/datastore/ui/HMIApplications/AAuto/qml/AAutoHMILib/INTERNET_0033SkinLogic.qml` — **our AA screen** (see §1.2).
- **Correction / honest gap:** the bundle's `unchanged_shared_files` names
  `UiKit/Screen.qml` and `UiKit/FullscreenContentScreen.qml`. Those **do not
  exist as standalone `.qml` files** in our unpacked rootfs; the `UiKit/` dir
  contains only `qmldir` and `libdeclarative_uikitplugin.so.1.0.0`. They are
  compiled into the plugin / qrc, referenced by type from QML. Our notes confirm
  the relationship: `notes/FINDINGS.md` line 21 ("AA QML …
  (FullscreenContentScreen + LayerWidget)"), `notes/NAC-CAROUSEL-INPUT-ABI.md`
  line 135 (UiKit plugin path), `notes/PHASE2.md` line 28. So the "unchanged"
  claim is about the shared base **type**, not a file we can diff.

### 1.2 QML delta — naming correction + confirmed insertion point

The bundle inserts `QML_DELTA` after `context: "INTERNET_0033"` in
`AAutoScreen.qml`. In our firmware the file is **named
`INTERNET_0033SkinLogic.qml`** (confirmed line 33: `context: "INTERNET_0033"`;
line 30: `FullscreenContentScreen { id: root … }`; line 26 `import UiKit 1.0`).
`tools/stage_aa_candidate.py` line 56 sets `QML_REL` to exactly that path and
pins it at `QML_SHA256 = 5eeabbf1…` (identical to the bundle's `QML_SHA256`).
So the bundle's "AAutoScreen.qml" **is** our `INTERNET_0033SkinLogic.qml`.

The actual delta (`grafica/AAutoScreen.qml.inc`) is more precise than a bare
`WHD` flag: it uses
`ScreenInfo.displayCategory === ScreenInfo.WHD && ScreenInfo.width === 1920
&& ScreenInfo.height === 720`, then `x: nacLabWHD ? 0 : (WHD ? 320 : 0)` and
`width: nacLabWHD ? ScreenInfo.width : (WHD ? ScreenInfo.width - 640 : …)`.
Effect: on the exact WHD panel, AA becomes **x=0, width=1920** (fullscreen,
sidebars removed); every other category keeps the stock 1280-wide content with
the 320 px offset. Because `Screen.qml` / `FullscreenContentScreen.qml` /
`ScreenAreas.ini` are deliberately **unchanged**, the 1280×720 content area and
the two 320 px sidebars remain for the rest of the HMI.

**Conflict with OUR emulator (important):** `notes/REAL-COMPOSITOR.md` §5 and
`nac_stream_bridge.c` lines 707-710 place the factory 1280×720 content at
**x=320** and composite the real 320 px status-bar windows at `x=0`/`x=1600`.
Our user contract (`notes/STATUS-2026-11-23.md` §H.2, §0) is explicitly
**"WHD 1920x720 with sidebars visible"**. The bundle's whole purpose is the
opposite (make AA fullscreen, hide sidebars for focused AA). Applying its QML in
our composed lane would fight the compositor. It is moot in practice: per
`notes/PAYLOAD-MENU-EMU.md` lines 440-443 and
`notes/TASK3-PAYLOAD-LANE-MEMO.md` §"Risks" #3, **no AA frame is observable in
QEMU** (no phone, no decoder, no USB session) — the candidate's real effect
cannot be seen here, and none of our witnesses claim it.

### 1.3 cfg profile — cross-reference to our `aa-candidate`

`grafica/profilo_WHD.cfg` (7 keys):
```
readFromFile=true / screenWidth=1920 / screenHeight=1080 / widthMargin=0
/ heigthMargin=360 / videoDPI=240 / videoResolution=1080p
```
`1080 − 360 = 720` visible height, `1920 − 0 = 1920` visible width → the
**1920×720 visible window matches our WHD panel**, while the declared video
surface is 1920×1080 cropped vertically. The `nacLabWHD` guard checks
`ScreenInfo` 1920×720 (the panel), **not** the 1920×1080 video surface — these
are two different rectangles and the bundle keeps them consistent. Note the
intentional misspelling `heigthMargin` (preserved by the validator).

Our project already stages exactly this: `tools/prepare_rt.py` lines 236-239
assert `screenHeight=1080`, `heigthMargin=360`, `readFromFile=true` in
`cfg.candidate`; `tools/stage_aa_candidate.py` line 155-158 documents it as the
"vertical profile: 1080p with 360 total vertical margin … different from the
older emu aa-fullscreen cfg (1920x720, margin 0)"; `aa-fullscreen-real.sh`
lines 112-115 grep the two lines before writing `/home/root/cfg`. `PROFILE` /
`render_cfg(PROFILE)` are the bundle's own `patch_fullscreen_lab.py` constants
(byte-identical to `repos/`). The **older** row `aa-fullscreen.sh` writes a
different cfg (`screenWidth=1920`, `heigthMargin=0`, `videoResolution=1080p`,
`screenHeight` not 1080) — this is the one the 7-key validator would harden.

`notes/FINDINGS.md` line 21 independently confirms the consumer:
`libAndroidAutoAppLogic.so` reads `/home/root/cfg` with exactly these 7 keys
(including the misspelling).

### 1.4 `NAC_RT_SCREEN=all` / `NAC_RT_COMPOSE=1` and the real status-bar windows

These are **complementary, not equivalent** — the task's phrasing should be read
as "surface sizing" + "window placement":

- **`NAC_RT_SCREEN=all` (default)** — `emulator-rt/guest-src/nac_rt_resolution.h`
  lines 53-83: `rt_surface_size()` returns `NAC_RT_W × NAC_RT_H` (1920×720) for
  **every** surface ordinal. It is the deliberate pre-WHD regression-safe
  default: because *every* `QQuickWindow` gets the same 1920×720 pbuffer at the
  origin, UiKit's `ScreenInfo::setResolution` sees one geometry and the HMI stays
  in `DisplayCategory=WHD(2)` (no category flip from a secondary surface).
  `NAC_RT_SCREEN=primary|cluster` are the **experiments** for WHD sidebar work;
  `all` is what the existing witnesses run on. `nac_stream_bridge.c` line 250
  calls `rt_surface_size()` at `eglCreateWindowSurface`.
- **`NAC_RT_COMPOSE=1`** — `notes/REAL-COMPOSITOR.md` §5 and
  `nac_stream_bridge.c` lines 697-860: with `all`, `minimalegl` gives every
  `QQuickWindow` the same 1920×720 pbuffer at origin, so the factory 1280×720
  content lands in the top-left corner and the car's winston `[WHD]` zone
  placement is simply missing (§1 of that note). The software compositor fixes
  **placement**: it keeps each window's last RGBA surface and recomposes —
  black canvas → background → welcome → factory content placed at **x=320**
  (the `ScreenAreas.ini [WHD] FULLSCREEN=320 0 1280 720` origin) → the **real**
  LW/RW status-bar windows already drawn at their QML `x=0` / `x=1600` →
  popups — and emits one 1920×720 `NACF` frame
  (`NAC_RT_COMPOSE_FRAME … content=1280x720@320,0`). So `NAC_RT_COMPOSE=1` is
  what actually **places** the real 320 px status-bar windows into the two
  sidebars while the content sits at `320..1600`.
- **`NAC_RT_STATUSBAR_SHOW=1`** is the third flag: it calls the stock
  `uifwk::screens::ScreenManager::requestShow(ScreenID*)` for the registered
  `STATUSBAR_LEFT` / `STATUSBAR_RIGHT` IDs — the exact call
  `CStatusLineManager::showWHDStatusBar()` makes (`notes/REAL-COMPOSITOR.md` §4).
  All three are ON by default in `run-carousel.sh` / `run-emu.sh`
  (`notes/REAL-COMPOSITOR.md` §8).
- Honest limit (`notes/REAL-COMPOSITOR.md` §4, §9): the *frame art* and real
  status-bar QML/buttons render, but the **data-driven text (clock / outside
  temperature / climate) stays empty** because the backing `StatusLineApi` /
  group services are absent in QEMU. This is blocker (c) and this bundle does
  not address it.

---

## 2. VALUABLE / NOT-VALUABLE table

`Already in our project?` is the decisive column: everything the bundle does for
AA fullscreen is **already staged, hash-pinned and runtime-verified**. "VALUABLE"
below means *a concrete, non-redundant change to an OUR file is still warranted*;
"NOT VALUABLE" means *nothing new to incorporate* (usually because it is already
incorporated, or because it opposes our goal). All "files that would change" are
**follow-up candidates — this task changed only this note**.

| # | Bundle item | Verdict | Already in our project? | Exact OUR file(s) that would change (follow-up) + concrete effect |
|---|---|---|---|---|
| 1 | `nacLabWHD` QML delta (make an app fullscreen, `x:0 / width:1920`, UiKit base + `ScreenAreas.ini` unchanged) | **NOT VALUABLE** | ✅ YES — staged as `AAutoScreen.candidate.qml` (`c12b2629…`) by `patch_fullscreen_lab.py::patch_qml()`; pinned in `tools/stage_aa_candidate.py`; packed by `tools/prepare_rt.py` | No change. Also **conflicts** with our sidebars-visible goal and with `NAC_RT_COMPOSE` placing content at x=320 (§1.2/§1.4). Our host viewer already has an equivalent "replace mode" showing a focused app's full 1920×720 frame (`notes/VIEWER-MULTISTREAM.md` lines 110-111). |
| 2 | 1080p/360-margin AA video profile (`profilo_WHD.cfg` / `PROFILE`) + our `aa-candidate` | **NOT VALUABLE** | ✅ YES — `cfg.candidate` (`82dd06f7…`) staged by `tools/prepare_rt.py`, written to `/home/root/cfg` by `aa-fullscreen-real.sh`, runtime-verified in `run-payload-test.sh` | No change. `tools/prepare_rt.py:236-239` and `aa-fullscreen-real.sh:112-115` already pin `1920x1080 / 360 / 1080p / 240`. |
| 3 | **7-key cfg validator** (`config_laboratorio.py::validate_cfg`: ASCII, ≤4096, exactly one `=`, all 7 keys, canonical decimal ints, `readFromFile` exactly `true`, `videoResolution ∈ {480p,720p,1080p}`, requires the `heigthMargin` misspelling) | **VALUABLE** (hardening) | ⚠️ PARTIAL — `tools/stage_aa_candidate.py` imports `render_cfg()`; `tools/prepare_rt.py` checks only 3 of 7 keys by substring; `aa-fullscreen-real.sh` greps only 2 lines | `tools/stage_aa_candidate.py` (call `validate_cfg()` in `verify_directory()`), `tools/prepare_rt.py` (lines 236-239), `emulator-rt/guest/nac-payloads/scripts/aa-fullscreen-real.sh` (lines 112-115), `emulator-rt/guest/nac-payloads/scripts/aa-fullscreen.sh` (older 1920×720/0 cfg, lines 16-29). **Effect:** fail-closed on *any* malformed/tampered cfg (extra keys, comments, blank lines, non-canonical integers, wrong resolution, wrong `readFromFile`) before it is staged or written to `/home/root/cfg`; closes the gap where only 3/7 keys are checked today. |
| 4 | **Hash-pinned reversible `prepare` / `restore-copy` / `verifica.py` methodology** as a model for our payload toggles | **VALUABLE** (low priority, generalisation) | ⚠️ PARTIAL — the **AA toggle already uses it**: `aa-fullscreen-real.sh` does `STOCK_SHA`/`CAND_SHA` preflight, tmpfs copy, single-file bind, sha-through-mount, stock-sha-restored revert; `tools/stage_aa_candidate.py` uses `O_EXCL`/fail-closed/re-pin; `patch_fullscreen_lab.prepare()` does byte-exact `restore` verification. `verifica.py` itself (verify the 4 ARM `.bin` + QML delta + cfg against the plan) has **no OUR equivalent**. | New `tools/verify_payload_bundles.py` (modelled on `verifica.py`) + the other 8 toggles in `emulator-rt/guest/nac-payloads/scripts/` (`aa-fullscreen.sh`, `carplay-bt.sh`, `carplay-fullscreen.sh`, `hmi-restart.sh`, `reboot-test.sh`, `splash-swap.sh`, `telnet-root.sh`, `unionfs-overlay.sh`). **Effect:** one uniform, byte-exact, reversible verification for every payload, not just AA; a `verifica`-style check that a distributed/staged bundle is internally consistent before any guest sees it. Honest caveat: this is methodology polish, not a capability gap. |
| 5 | "Hide sidebars only for focused AA in WHD" native logic as a **REFERENCE** for our sidebar compositing | **NOT VALUABLE** | ❌ NO (and should stay out) | No change. It is an **anti-goal**: our contract is sidebars *visible* (`notes/STATUS-2026-11-23.md` §H.2 / §0), and `tools/nac_multistream.py` already routes sidebars from the `hmi` stream with focus-based centre/replace modes (`notes/VIEWER-MULTISTREAM.md` §"WHD zone routing"). Adopting the hide-on-AA-focus behaviour would break the composed WHD frame. Its only value is **negative/documentary**: it confirms our compositor's default (sidebars on) is correct. Captured as RE evidence under row 6. |
| 6 | **Exact native function offsets as RE evidence** for how the stock HMI controls the WHD rectangle | **VALUABLE** (documentation / RE) | ⚠️ PARTIAL — research write-up in nac-exploit-lab §3, `notes/RE-HMIAFKW.md`, `notes/RE-STATUSLINE.md`, `notes/REAL-APPS.md` §3h study these libs, but the 4 plan vaddrs/file offsets are not collected in one place | **This note** (`notes/EXTERNAL-LAB-INTEGRATION.md`, §2.1 below) records them; a follow-up could annotate `notes/FINDINGS.md`, `notes/RE-STATUSLINE.md`, `notes/RE-HMIAFKW.md`, `decomp/`. **Effect:** anchors the stock WHD-rectangle control to our RE notes — `0x37d8c65c` BLS→B width clamp, `0x37da6a54` WHD visible rect, `0x37d8ebfc` 1080p crop; and places `0x378fdea0` in the same `CStatusLineManager` region as `sltInternalAppInterfaceChanged @0x378fda94` that our status-line notes decompile. Useful reference for blockers (c)/(e) investigations, **not a fix**. |
| 7 | `scope=OFFLINE RESEARCH CANDIDATE`, `vehicle_tested=false`, `installable=false`, `installability_verified=false`, `original_input_files_modified=false` + `THIRD_PARTY_NOTICES.md` / MIT notice | **VALUABLE** (must-carry documentation) | ⚠️ PARTIAL — flags present in `tools/stage_aa_candidate.py` manifest, `aa-fullscreen-real.sh`, `notes/PAYLOAD-MENU-EMU.md`, `notes/TASK3-PAYLOAD-LANE-MEMO.md`; **not** consolidated with the license constraints | **This note** (§3/§5). Follow-up: propagate a one-line pointer into `notes/STATUS-2026-11-23.md`, `notes/PAYLOAD-MENU-EMU.md`, `HANDOFF.md`. **Effect:** legal/safety compliance; prevents any future reader from mistaking the staged candidate for a vehicle-installable, signed, or redistributable artifact. |
| 8 | DHU desktop test profile (`[general] inputmode=touch, 1920x1080, dpi=240, marginheight=360, cropmargins=true`) | **NOT VALUABLE** | ✅ YES (repo already has `repos/peugeot-nac-android-auto-fullscreen/docs/validation/dhu/*.ini`, per `notes/EMULATION.md` line 22) | No change. Requires a real phone; explicitly "not tested in this research"; no phone/decoder/USB session exists in QEMU. |
| 9 | The four ARM byte blocks (`arm/*.bin`) + `verifica.py` | **NOT VALUABLE** | ✅ YES — regenerated into `patched/` by `tools/apply_patch.py` (research write-up in nac-exploit-lab §3, hashes matched), staged as `.offline.so` in `emulator-rt/build/aa-candidate/r3/`; `tools/stage_aa_candidate.py` re-verifies every product | No change. |

### 2.1 Native offsets recorded for RE (row 6)

All from `patch_fullscreen_plan.json` in the bundle == `repos/peugeot-nac-android-auto-fullscreen/patch_fullscreen_plan.json`.

| Library | size / orig sha → cand sha | ELF vaddr | file offset | len | Label |
|---|---|---|---|---|---|
| `usr/lib/ovip/AAuto/libAAutoHMILib.so.1.0.0` | 518940 / `729c8f66…` → `416c2547…` | `0x37d8c65c` | 247388 (0x3c65c) | 4 | Remove AA-only 1280 width clamp (`05 00 00 9a` BLS → `05 00 00 ea` B; only 1 byte differs) — confirmed by `repos/…/PROCEDURA_LABORATORIO_v2.md` line 52 |
| same | — | `0x37da6a54` | 354900 | 128 | AA-only WHD visible rectangle |
| same | — | `0x37d8ebfc` | 257020 | 160 | Exact 1080p crop alignment |
| `usr/lib/ovip/HMIInternal/HMIInternalApplication/libHMIInternalApplication.so.1.0.0` | 421304 / `aa2364a0…` → `c206d418…` | `0x378fdea0` | 122528 | 268 | Hide sidebars only for focused AA in WHD |

`0x378fdea0` is **0x40C bytes** from `CStatusLineManager::sltInternalAppInterfaceChanged
@0x378fda94` in the *same* library (`notes/RE-HMIAFKW.md` line 149,
`notes/RE-STATUSLINE.md`), i.e. inside the WHD status-bar state-machine region
our notes already decompile (`establishStatusBarStateWHD` ←
`showWHDStatusBar`). That is the one genuinely new RE cross-reference this
bundle gives us. `logging_change` in the plan says the replaced blocks skip
diagnostic logging while retaining function frames/canaries/unwind sections.

---

## 3. What must NOT be incorporated

**Hard prohibitions (carry verbatim into our docs):**
- ❌ **Vehicle installation** of any kind. No bench/2008 GT claim.
- ❌ **USB / SWL update packaging**, no "service"/dealer update archive, no
  accepted NAC signature. `LEGGIMI.txt` line 20 states the car's USB update
  requires a signature the NAC accepts; the bundle contains **only** lab
  graphics changes.
- ❌ **Signed firmware**, firmware decryption keys, OEM signing keys,
  certificates, `.pdb`/dSYM/debug companions, or any complete proprietary image.
- ❌ **ANY write to `firmware/`** — our unpacked rootfs tree is the read-only
  reference. It must stay a read-only pin source (`tools/stage_aa_candidate.py`
  reads it, never writes it).
- ❌ **NAND / eMMC / UBIFS writes**, no `rootfs-sd.img` mutation with
  `snapshot=off` on the real image, no `unionfs over /usr` in a vehicle context,
  no root remount, no reboot-test in the car.
- ❌ **bootloader / OCOTP / eFuse** changes of any kind.
- ❌ Re-licensing or redistributing Stellantis/PSA/Continental firmware, Google
  Android Auto, Qt, Linux, OpenSSL, or the QML/`.so` bytes as if MIT-covered.

**Flags to carry (bundle's own claims, not our results):**
`scope = OFFLINE RESEARCH CANDIDATE`; `vehicle_tested = false`;
`installable = false` (manifest) and `installability_verified = false` (plan);
`original_input_files_modified = false`; `runtime_original_cfg_acquired = false`;
`runtime_calibration_offsets_acquired = false`; `executed_with_phone = false`.
`notes/STATUS-2026-11-23.md` §H.3 already instructs: "Do **not** claim
`vehicle_tested` or `installable` — both **false**."

**THIRD_PARTY_NOTICES.md constraints (verbatim intent):**
- The **MIT grant covers ONLY original contributions** to the research project.
  It does **not** relicense Stellantis/PSA/Continental firmware, Google Android
  Auto, Qt, Linux, OpenSSL, or cited third-party repos.
- **No complete proprietary image, library, QML resource, certificate, firmware
  decryption key, or OEM signing key is included.** The version-pinned plan
  includes only short original/replacement byte intervals needed to identify and
  reverse the transformation; paths/symbols/hashes/config observations **do not
  grant rights to distribute the underlying firmware**.
- **No third-party firmware/QML/library is redistributed here.**
- "No external project is vendored here" applies to the **bundle**. Our
  `repos/peugeot-nac-android-auto-fullscreen/` is a separate earlier git clone
  of the public GitHub project (cited in `LEGGIMI.txt` line 23); keep its
  `LICENSE` / `THIRD_PARTY_NOTICES.md` intact and do not copy its code into
  `firmware/` or present it as our own.
- Python deps (pyelftools, Unicorn, lzallright, …) keep their own licenses.
- This is an **independent community research project**; names/trademarks
  identify systems studied only.

> Reminder from `notes/STATUS-2026-11-23.md` §H.2 / §0 and
> `notes/EMULATION.md` line 20: **everything stays RAM/disposable** —
> `snapshot=on`, diagnostic initramfs + tmpfs, no permanent firmware edits.

---

## 4. Applicability to our OPEN blockers (STATUS §H.5 / §6) — HONEST verdict

`notes/STATUS-2026-11-23.md` §H.5 itself lists **two** blockers (r19):
(1) combined-lane HMI fontconfig crash, (2) neither stream connects. Items
(c)-(e) below are the broader §H.3 "do not claim done" / §6 "WHAT IS LEFT"
items the brief groups with them. Verdict for **all five: this bundle does NOT
help**. It is an AA fullscreen **graphics** patch (QML `x`/`width`, three ARM
blocks in `libAAutoHMILib`, one ARM block in `libHMIInternalApplication`, a
video cfg, a DHU phone profile) — it contains no fontconfig, stream, D-Bus,
app-registration, group-provider, or wayland/viv-compositor code.

| ID | Blocker (exact evidence) | Does the bundle help? | Honest reason |
|---|---|---|---|
| (a) | **Combined-lane HMI fontconfig crash** — §H.5(1): `libfontconfig.so.1(FcConfigBuildFonts)` → `QFontconfigDatabase::defaultFont()` → `QGuiApplication::font()` → `QQmlComponent::create` → `Aborted`; two Qt processes share one Xvfb / fontconfig cache | ❌ **NO** | Pure Qt/fontconfig/XDG_CACHE_HOME env issue. The bundle has no font, env, or Xvfb content. Fix is per-process fontconfig cache isolation + identical HMI env (`notes/STATUS-2026-11-23.md` §6.1). |
| (b) | **Streams not connecting** — §H.5(2): no `NAC_RT_STREAM_CONNECTED` although `nc 10.0.2.2 5555/5556` RC=0, 1920×720 pbuffers + 3 GL swaps exist; suspect `send_frame_packet()`/`stream_connect()`/`software_display`/`NAC_RT_SCREEN` gating with two bridge instances | ❌ **NO** | `nac_stream_bridge.c` socket/frame path. The bundle never touches `NAC_RT_STREAM`, `send_frame_packet`, or the NACF protocol. `NAC_RT_SCREEN` is **ours** (`nac_rt_resolution.h`), not the bundle's. |
| (c) | **Status-bar clock/temperature text** — §6.5 / §5 line 488: group QML visible, data path not satisfied; `notes/RE-STATUSLINE.md`, `notes/RE-HMIAFKW.md` | ❌ **NO** (one *weak* RE overlap) | Needs `sltAddStatusLineGroup(0, SETTINGS_0001_Group_TimeLogic_WHD.qml)` / group providers published on `org.ovip.uifwk`. The bundle only *hides* sidebars for focused AA. Overlap: its `0x378fdea0` block sits in the same `CStatusLineManager` region our notes decompile (§2.1) — useful as a **map reference**, but it renders no text and fixes no service. |
| (d) | **Tile click → real app launching** — §6.3 / §5 line 487: map six carousel tile centres → app bus names + `sgnShowMainScreen`, switch viewer focus; needs real master/app services | ❌ **NO** | App registration / D-Bus / AFW extension chain (`notes/REAL-APPS.md` §3h/§3i, `notes/RE-HANDSHAKE-FIX.md`). The bundle is AA-only and assumes an *already-running* AA session with a phone. |
| (e) | **Real wayland / winston compositor** — §6.6 / §5 line 489: `notes/RE-VIV-SHIM.md` prototype, PARTIALLY achievable; `wl_shm` vs `wl_viv` unknown; `/dev/galcore` + Vivante GPU absent in QEMU (`notes/REALTIME-EMU.md` lines 265-266, `emulator-rt/guest/stock-sidecar.conf` `NAC_STOCK_IMPOSSIBLE_PATHS`) | ❌ **NO** | The bundle patches `libHMIInternalApplication.so`'s *HMI-side* sidebar state, not `wayland-viv-compositor`/`winston`/`libwlxs-viv-output`. Our `NAC_RT_COMPOSE=1` software compositor is a documented diagnostic substitute (`notes/REAL-COMPOSITOR.md` §9). No wayland code, no `/dev/galcore`, no buffer-type answer. |

**Which (if any) it actually helps: NONE.** The closest is a documentation-only
RE cross-reference for (c) (§2.1 / row 6) and a *negative* confirmation for our
compositor default under (e). Do not overclaim. Our goal is "emulate the full
NAC OS with app launching and clickable UI" — an AA-only fullscreen tweak is
orthogonal to it and, for (a)/(b)/(d), completely unrelated.

**Also honest:** even for its *own* advertised effect, the bundle is
unverifiable in our environment (`notes/PAYLOAD-MENU-EMU.md` lines 440-443):
no phone, no decoder, no USB session → no AA frame in QEMU. Our
`run-payload-test.sh` proves only the **payload mechanics** (staging, hash pin,
single-file bind, cfg write, markers, instant revert), not AA rendering.

---

## 5. "If we ever test it" — safety rule

Any patched libs / QML / cfg from this research must be staged **ONLY** into the
**RAM initrd overlay / tmpfs inside the QEMU guest, under `snapshot=on`** —
never into the read-only firmware tree.

Concrete, already-existing safe path (do not invent a new one):
1. `tools/stage_aa_candidate.py` writes **only** under
   `emulator-rt/build/aa-candidate/<rev>/` (`O_EXCL`, fail-closed, re-pinned).
2. `tools/prepare_rt.py::stage_aa_candidate()` copies the 4 verified products
   into `emulator-rt/guest/aa-candidate/<rev>/`, packed as
   `/nac/aa-candidate/<rev>/` in `rt.cpio.gz` (RAM initramfs).
3. `emulator-rt/guest/nac-payloads/scripts/aa-fullscreen-real.sh` copies the
   candidate `.so` to `/run/nac-menu/aa-real/` (tmpfs), does a **single-file
   `mount --bind`** over `libAAutoHMILib.so.1.0.0`, writes the plan cfg to
   `/home/root/cfg` with a `/run/nac-menu` backup, and reverts by `umount` +
   stock-sha re-verification. **Nothing persists after the emulator exits.**
4. `notes/EMULATION.md` line 20-22 and `notes/REALTIME-EMU.md` line 542 describe
   the same `snapshot=on` / copy-of-image discipline.

Forbidden even in QEMU: writing the patched bytes into
`firmware/w4-44.07.33.32/unpacked/**`, into `repos/**`, into `patched/**` as a
*new* firmware edit, into the on-car payload lane (nac-exploit-lab, private), or booting
the real `rootfs-sd.img` with `snapshot=off`. `patched/` already holds
hash-verified copies produced by `tools/apply_patch.py` for the historical
overlay experiment (research write-up in nac-exploit-lab §3) — treat those as **reference artifacts**,
not as a place to add new writes in this task.

---

## 6. Concrete incorporation candidates (summary for the lead)

Only three follow-ups are worth considering; all are **low priority** relative
to §H.5 / §6 and all would be **new, disjoint-scope tasks** (this task wrote
only this note):

1. **Harden cfg validation (row 3)** — `tools/stage_aa_candidate.py`,
   `tools/prepare_rt.py`, `emulator-rt/guest/nac-payloads/scripts/aa-fullscreen-real.sh`,
   `emulator-rt/guest/nac-payloads/scripts/aa-fullscreen.sh`. Use the bundle's
   `validate_cfg()` (already importable from
   `repos/peugeot-nac-android-auto-fullscreen/config_laboratorio.py`) instead of
   3-key substring / 2-line grep checks.
2. **Generalise reversible-toggle verification (row 4)** — new
   `tools/verify_payload_bundles.py` (modelled on `verifica.py`) + the 8 other
   payload scripts. One uniform byte-exact `prepare`/`restore` check.
3. **Record the RE offsets (row 6) + carry the flags (row 7)** — done here;
   optionally add one-line pointers in `notes/STATUS-2026-11-23.md`,
   `notes/PAYLOAD-MENU-EMU.md`, `HANDOFF.md` in a later doc task.

Do **not** re-stage, re-apply, rebuild, or re-run QEMU for this bundle: it is
already staged and runtime-verified, and the current blockers are elsewhere.

---

## 7. Sources read for this assessment

OUR project: `notes/STATUS-2026-11-23.md` (§H, §H.5, §0, §5, §6),
`notes/REAL-APPS.md` (headings, §3h/§3i), `notes/REAL-COMPOSITOR.md`,
`notes/REALTIME-EMU.md`, `notes/EMULATION.md`, `notes/NAC-CAROUSEL-INPUT-ABI.md`,
`notes/PAYLOAD-MENU-EMU.md`, `notes/TASK3-PAYLOAD-LANE-MEMO.md`,
`notes/VIEWER-MULTISTREAM.md`, `notes/FINDINGS.md`, `notes/RE-STATUSLINE.md`,
`notes/RE-HMIAFKW.md`, `emulator-rt/guest-src/nac_stream_bridge.c`,
`emulator-rt/guest-src/nac_rt_resolution.h`, `emulator-rt/guest/stock-sidecar.conf`,
`run-payload-test.sh`, `tools/prepare_rt.py`, `tools/stage_aa_candidate.py`,
`emulator-rt/guest/nac-payloads/scripts/aa-fullscreen-real.sh`,
`emulator-rt/guest/nac-payloads/scripts/aa-fullscreen.sh`,
`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/share/ovip/ScreenManager/ScreenAreas.ini`,
`firmware/.../INTERNET_0033SkinLogic.qml`,
`firmware/.../usr/lib/qt5/qml/UiKit/`, `patched/`, `tools/apply_patch.py`.

External READ-ONLY bundle: `LEGGIMI.txt`, `LICENSE`, `THIRD_PARTY_NOTICES.md`,
`patch_fullscreen_plan.json`, `patch_fullscreen_lab.py`, `config_laboratorio.py`,
`verifica.py`, `grafica/AAutoScreen.qml.inc`, `grafica/profilo_WHD.cfg`,
`arm/*.bin`. Plus byte-comparison against
`repos/peugeot-nac-android-auto-fullscreen/` (identical hashes, §0).
