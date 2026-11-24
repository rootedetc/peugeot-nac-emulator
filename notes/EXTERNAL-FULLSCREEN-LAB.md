# External bundle reviewed: `NAC_Fullscreen_Lab_44.07.33.32/`

**Reviewed:** 2026-11-23 · **Source:** `/Users/marko/Downloads/NAC_Fullscreen_Lab_44.07.33.32/`
(read-only, 13 files / 60 KB, Italian) · **Three subagents** (`lab-arm`,
`lab-github`, `lab-integration`) checked it in parallel; each wrote one
disjoint-scope note. This file is the index + consolidated verdict.

**Deliverables produced by this review (all in `notes/`):**

| File | What it covers |
|---|---|
| `notes/EXTERNAL-LAB-ARM-VERIFY.md` | Hash/size verification against our firmware, `verifica.py` replication, ARM BEFORE/AFTER disassembly with exact function names and offsets, aa-candidate cross-check, QML original |
| `notes/EXTERNAL-LAB-GITHUB.md` | Steprant GitHub repo at the pinned commit (58 URL citations), progress beyond the pin, `repos/` survey, provenance/source files, honest fetch caveats |
| `notes/EXTERNAL-LAB-INTEGRATION.md` | VALUABLE / NOT-VALUABLE table, exact our-file paths, safety prohibitions, honest verdict against our open blockers |
| `notes/EXTERNAL-FULLSCREEN-LAB.md` | **This file** — index + consolidated verdict |

Also updated: `notes/RE-STATUSLINE.md` (new external cross-reference appendix),
`notes/STATUS-2026-11-23.md` and `HANDOFF.md` (discovery pointers).

---

## 1. BOTTOM LINE

**Nothing technically new needs to be incorporated — the bundle is a compact,
portable distribution subset of research our project already vendored and fully
integrated.** But the review was still valuable: it independently re-verified
our exact firmware hashes, produced exact ARM function names/offsets that were
previously undocumented, confirmed our WHD geometry from a second source, and
surfaced a citable primary-source provenance set.

Concretely:

- The Downloads bundle is the **rev-3 "Android Auto fullscreen" lab candidate**
  from `https://github.com/Steprant/peugeot-nac-android-auto-fullscreen`
  (pinned commit `79c854bb877a361f560a652a02368132f3ee409d`, 2026-10-30).
- That repo is **already cloned locally** at
  `repos/peugeot-nac-android-auto-fullscreen/` (shallow clone, HEAD
  `e8945ba`, 2026-11-18 = upstream HEAD). The bundle's three functional files
  (`patch_fullscreen_plan.json`, `patch_fullscreen_lab.py`,
  `config_laboratorio.py`) are **byte-identical** to the local repo copies
  (plan SHA-256 `75c52d25…fdb7`).
- Our project **already consumed** the r3 candidate:
  `tools/stage_aa_candidate.py` → `emulator-rt/build/aa-candidate/r3/` →
  `tools/prepare_rt.py::stage_aa_candidate()` →
  `emulator-rt/guest/aa-candidate/r3/` → `/nac/aa-candidate/r3/` in the RAM
  initrd → `emulator-rt/guest/nac-payloads/scripts/aa-fullscreen-real.sh`
  (hash-pinned single-file bind + stock-sha-verified revert) →
  `run-payload-test.sh` witness. `notes/TASK3-PAYLOAD-LANE-MEMO.md` records
  `PAYLOAD WITNESS PASS (real)` with the exact bundle hashes.
- **Therefore: do NOT re-stage, rebuild, or re-run anything for this bundle.**
  The two open blockers are elsewhere (see §5).

---

## 2. VERIFIED FACTS (all hashes exact, independently checked twice)

### 2.1 Applicability to OUR exact firmware

| Target | Our rootfs | Plan `original_sha256` | Match |
|---|---|---|---|
| `usr/lib/ovip/AAuto/libAAutoHMILib.so.1.0.0` | 518 940 B, `729c8f66ad835ce6fb62833311e635474a32213dfac0545257f925da29a98585` | same | ✔ |
| `usr/lib/ovip/HMIInternal/HMIInternalApplication/libHMIInternalApplication.so.1.0.0` | 421 304 B, `aa2364a06f826f4562da9aa063e6909fadd9ac30287f1a8337671b18101483b6` | same | ✔ |
| `ui/media/datastore/ui/HMIApplications/AAuto/qml/AAutoHMILib/INTERNET_0033SkinLogic.qml` | 2756 B, `5eeabbf143009cebeec61a583678219310b887cc2062509d6ecf5b482f184537` | `QML_SHA256` | ✔ |

- All four `arm/*.bin` blocks are byte-identical to the plan's `after_hex`;
  the bundle's own `verifica.py` prints *"Verificati i quattro blocchi ARM, la
  modifica QML e il profilo video."* (RC=0).
- Writing `after_hex` at the four plan `file_offset`s reproduces both
  `candidate_sha256` values exactly (`416c2547…` / `c206d418…`); byte-exact
  restoration works. `changed_bytes` 273 / 239 = count of differing bytes,
  **not** span length (292 / 268).
- Our staged `emulator-rt/guest/aa-candidate/r3/*.offline.so` hash exactly to
  those candidate pins, and `cfg.candidate` is the identical 1080p/360-margin
  profile. `prepare_rt.py` fail-closed re-verifies all pins before packing.
- **Naming discrepancy:** the bundle calls the AA QML `AAutoScreen.qml`; the
  real file is `INTERNET_0033SkinLogic.qml` (one `context: "INTERNET_0033"`,
  line 33). `AAutoScreen.qml` does not exist as a standalone file.

### 2.2 ARM offsets → stock function names (NEW, previously undocumented)

Load bases: `libAAutoHMILib.so` PT_LOAD r-x `p_vaddr=0x37d50000`,
`libHMIInternalApplication.so` `0x378e0000`; `file_offset = vaddr − base`
holds exactly for all four chunks.

| ELF vaddr | File off | Len | Function (demangled) | Effect |
|---|---|---|---|---|
| `0x37d8c65c` | 247388 | 4 | `AAutoHMIUIFwkAdaptor::getVisibleArea()` +0x6FC | `0500009a` (`bls`) → `050000ea` (`b`): makes the 1280-width clamp (`cmp r4,#1280`; center a 1280-wide rect) **always skipped** → full width |
| `0x37da6a54` | 354900 | 128 | `AAutoHMIScreenManagerAdaptor::getVisibleArea(bool)` +0x6C | Guards QRect left=320 / top=0 / right=1599 / bottom=719; on exact match rewrites left=0 / right=1919 |
| `0x37d8ebfc` | 257020 | 160 | `AAutoHMIUIFwkAdaptor::sltScreenSize(uint,uint,uint,uint)` +0x77C | Checks 1920/720/1080/360, writes `y = −180` (`rsb r0,r0,#0` of 180) |
| `0x378fdea0` | 122528 | 268 | **`CStatusLineManager::isStatusLineAllowed()`** +0x50 | Checks WHD/focus byte `[r5,#0x60]`, zone monitor, enum 13/17/22, and a string compare against embedded literal `INTERNET_0033SkinLogic`; sets `r4=0` (hide sidebars) only on full match |

- `00f020e3` = LE ARM word `0xe320f000` = **NOP** padding; the
  `INTERNET_0033SkinLogic` ASCII bytes at block +0xA8 are **DATA, not code**.
- Branch targets are hard-coded absolute vaddrs tied to this exact prelinked
  build; **runtime behaviour unverified**.
- Vendored `.s` sources in the local repo
  (`native_{geometry,crop,status}_guard.s`) confirm all three guards' intent.
- **New cross-reference for our status-line work:** `0x378fdea0` is 0x40C from
  `CStatusLineManager::sltInternalAppInterfaceChanged @0x378fda94` in the same
  lib that `notes/RE-STATUSLINE.md` already decompiles. Added as an appendix
  there. This is a *pointer*, not a fix for the clock/temperature gap.

### 2.3 Geometry / upstream findings (second-source confirmation)

From `repos/peugeot-nac-android-auto-fullscreen/docs/TECHNICAL_FINDINGS.md`:

- `ScreenAreas.ini [WHD]` gives MINISTATUSBAR / STATUSBAR / FULLSCREEN the
  **same** central rectangle `x=320, y=0, w=1280, h=720`; two QML sidebar
  components are 320 px, right starts at `x=1600`. ✅ matches our
  `nac_rt_resolution.h` and `notes/REAL-COMPOSITOR.md`.
- Shared `Screen.qml` clamps the WHD child to `x=320`, `width =
  ScreenInfo.width − 640`. `UiKit/Screen.qml` and
  `UiKit/FullscreenContentScreen.qml` are **compiled into the UiKit
  plugin/qrc**, not standalone files in our unpack.
- `/usr/lib/ovip/Android/libAndroidAutoAppLogic.so` contains the reader for
  `/home/root/cfg` with keys `readFromFile`, `screenWidth`, `screenHeight`,
  `widthMargin`, **`heigthMargin`** (misspelling is in the binary),
  `videoDPI`, `videoResolution`. It is a local internal file reader, **not** a
  proven telecoding switch.
- Candidate uses a 1920×1080 encoded frame with 360 total vertical margin,
  DPI 240, visible 1920×720 container; crop guard produces `y = −180`.
- Signature path (upstream RE, not ours): `SwlProdValidateMedia @0x11a9c`,
  signature call `@0x124b8`, `libsecuUtils` wrapper `0x377757b0 →
  0x3776f468`, `CMS_verify @0x3776f874` with flags `0x2040` (CMS_NOCRL |
  CMS_DETACHED). Explicitly **not** a working unsigned-update route.

**Honest correction to our own docs:** `NAC_RT_SCREEN=all` is *surface sizing*
(every `QQuickWindow` gets the same 1920×720 pbuffer at origin);
`NAC_RT_COMPOSE=1` is *placement* (content at x=320, real LW/RW status-bar
windows at x=0 / x=1600). They are complementary and both ON by default.

### 2.4 GitHub / upstream status

- Steprant repo: **public, active**, pinned commit `79c854b`
  (2026-10-30, 3rd of 5 commits). Status verbatim: *"offline research
  prototype. There is no verified installer and no demonstrated fullscreen
  operation on a real NAC."* `installable=false`, `vehicle_tested=false`.
  MIT, 4 stars, 5 open issues, blocker = reversible hardware access + signing
  key (issue #1). 53 historical rev-3 tests on **desktop Qt 5.15.19**, not NAC
  Qt 5.5; no handset/ECU/display/CAN.
- HEAD `e8945ba` (2026-11-18) is 2 commits newer: adds `ROADMAP.md` and
  `docs/validation/dhu/{whd-1080p,central-720p,wide-720p}.ini`
  (`whd-1080p.ini`: 1920×1080, `marginheight=360`, `cropmargins=true`,
  `inputmode=touch`). HEAD README unchanged.
- `repos/peugeot-nac-android-auto-fullscreen/` is a **shallow clone** (1
  commit), so `79c854b` is not a local git object — but the upstream commit
  graph proves it is an ancestor; local file byte sizes match the pinned tree.
- `mxtpasontop/psa_NAC-emulator` HEAD `472cb17` (2026-11-21) still says
  *"Complete HMI and rendered touchscreen — Not implemented"*; no progress.
- `repos/` has 13 dirs. `repos/psa-nac-usbserial-overflow` targets the same
  `44.07.33.32_NAC-r0` / i.MX6 / 3.10.53 and seeks UART root — not cited by
  Steprant. Only genuine **new** repo candidate: `dragouf/PSA-Arduino-NAC-RCC`
  (credited upstream, absent from `repos/`).

### 2.5 Provenance set (the single most valuable NEW pointer)

The bundle's `THIRD_PARTY_NOTICES.md` credits
`fonti.json`, `installazione_v4/fonti_v4.json`, `docs/SOURCES.md` — **none of
which are in the bundle** (no `installazione_v4/` or `docs/` dir at all). They
DO exist upstream at the pin and in our local `repos/` checkout. They give
citable primary sources relevant to our emulator:

- Stellantis WebPortal v1 Infotainment System / WHD schema
- Google Android DHU video configuration
- Qt 5.5.0 `qtbase` corelib (QRC / QString / QMap / QList)
- Wayland `wl_touch` spec (surface-local coordinates, fixed values)
- Unicorn Engine emulation tutorial; OpenSSL 1.0.2k `cms.h`; Linux 3.10
  `decompress_unlzo.c`
- Exact official firmware archive **D1**: 6 312 212 480 bytes, 192 tar
  members, ETag `10d55f4c74a6c7d8b860d523279afe42-121`
- PSA/Continental OSS source page, `ubi_reader` 0.8.16, ludwig-v diag repos

Full citation list with 58 markdown links: `notes/EXTERNAL-LAB-GITHUB.md`.

---

## 3. VALUABLE / NOT VALUABLE (for our goal)

| Item | Verdict |
|---|---|
| Exact ARM function names + offsets (§2.2) | **VALUABLE** — now recorded in `notes/EXTERNAL-LAB-ARM-VERIFY.md`; `CStatusLineManager::isStatusLineAllowed()` cross-ref appended to `notes/RE-STATUSLINE.md` |
| 7-key cfg validator (`config_laboratorio.py::validate_cfg`) | **VALUABLE, optional hardening** — our `prepare_rt.py` (lines 236-239) currently checks only 3 substrings; `aa-fullscreen-real.sh` uses a 2-line grep. A fail-closed full `validate_cfg()` would be more rigorous. Low priority. |
| Hash-pinned reversible `prepare` / `restore-copy` / `verifica.py` methodology | **VALUABLE as a pattern** — could extend to the other payload scripts; already applied to the one AA toggle |
| Provenance / primary-source citations | **VALUABLE** — recorded in `notes/EXTERNAL-LAB-GITHUB.md` |
| `docs/TECHNICAL_FINDINGS.md` geometry + `/home/root/cfg` reader | **VALUABLE as second-source confirmation** |
| `nacLabWHD` QML delta (`x:0`, `width:1920`) | **NOT VALUABLE / anti-goal** — already staged, and it **removes sidebars**, conflicting with our "sidebars visible" contract and compose-at-x=320. Moot in QEMU (no phone → no AA frame). |
| 1080p/360-margin cfg + `aa-candidate` | **Already staged and runtime-verified** — no action |
| "Hide sidebars only for focused AA in WHD" native logic | **Anti-goal** (would break sidebars-visible); our viewer already has focus routing in `tools/nac_multistream.py` |
| DHU desktop profiles | Needs a real phone; already in local repo `docs/validation/dhu/*.ini` |
| `arm/*.bin` blocks | Already regenerated into `patched/` by `tools/apply_patch.py` |

**Does it help our open blockers?** Honest answer: **no**, it helps none of
them. This is an AA graphics patch, not an emulator/services fix.

| Blocker (`notes/STATUS-2026-11-23.md §H.5` / §6) | Helped? |
|---|---|
| (a) combined-lane HMI fontconfig `FcConfigBuildFonts` crash | No |
| (b) streams not connecting / `NAC_RT_STREAM_CONNECTED` missing | No |
| (c) status-bar clock/temperature text | No (only a weak RE pointer via `0x378fdea0`) |
| (d) tile click → real app launching (AFW/D-Bus/registration) | No |
| (e) real wayland/winston/viv-output compositor | No (`/dev/galcore` absent in QEMU) |

---

## 4. SAFETY / FLAGS (carried verbatim, do not drop)

- Bundle scope: **"OFFLINE RESEARCH CANDIDATE"** / `"COPIES ON PC ONLY"` /
  `"DISPOSABLE QEMU EMULATOR ONLY - RAM/tmpfs state inside the diagnostic
  initramfs guest; no NAND/eMMC write, no SWL/USB installer, no unionfs over
  /usr, no reboot"`.
- `vehicle_tested=false`, `installable=false`,
  `installability_verified=false`, `original_input_files_modified=false`,
  `runtime_original_cfg_acquired=false`,
  `runtime_calibration_offsets_acquired=false`, `executed_with_phone=false`,
  `no_vehicle_claim=true`.
- **MUST NOT**: vehicle installation, USB/SWL update packaging, accepted NAC
  signature, signed firmware/keys/certs, **any write to `firmware/`**,
  NAND/eMMC/UBIFS, bootloader/OCOTP/HAB fuses, unionfs-over-/usr, root
  remount, `snapshot=off` on the real `rootfs-sd.img`.
- `THIRD_PARTY_NOTICES.md`: MIT covers **only original contributions**; no
  firmware / QML / library / certificate / key redistributed; no external
  project vendored *in the bundle* (our `repos/` clone is separate — keep its
  LICENSE / NOTICES). Qt, OpenSSL, Linux, Stellantis/PSA/Continental, Google
  Android Auto retain their own rights.
- If ever tested again: patched libs/QML/cfg go **only** into the RAM initrd
  overlay / tmpfs under QEMU `snapshot=on`, via the existing safe path
  `stage_aa_candidate.py` → `prepare_rt.py` (`/nac/aa-candidate/`) →
  `aa-fullscreen-real.sh` (tmpfs copy + single-file bind + `/run/nac-menu`
  backup + stock-sha-verified revert).

---

## 5. RECOMMENDATION TO THE NEXT MODEL

1. **Do not re-stage / rebuild / re-run anything for this bundle.** It is
   already integrated and verified (`PAYLOAD WITNESS PASS (real)`).
2. Keep working on `notes/STATUS-2026-11-23.md §H.5`: the **combined-lane
   fontconfig crash** and the **missing `NAC_RT_STREAM_CONNECTED`** are the
   real blockers to the goal.
3. Optional, low-priority: harden the cfg validation in
   `tools/prepare_rt.py` / `tools/stage_aa_candidate.py` to the full 7-key
   validator; extend the hash-pinned reversible pattern to other payload
   scripts.
4. Use `notes/EXTERNAL-LAB-GITHUB.md` as the citation index when writing up
   WHD geometry, `wl_touch`, Qt 5.5, or firmware provenance.
5. Use `notes/EXTERNAL-LAB-ARM-VERIFY.md` §"Task 3" as the RE reference for
   stock WHD rectangle / sidebar native functions.

---

## 6. FILES CHANGED IN THIS REVIEW

Created: `notes/EXTERNAL-FULLSCREEN-LAB.md`,
`notes/EXTERNAL-LAB-ARM-VERIFY.md`, `notes/EXTERNAL-LAB-GITHUB.md`,
`notes/EXTERNAL-LAB-INTEGRATION.md`.
Appended: `notes/RE-STATUSLINE.md` (external cross-reference appendix),
`notes/STATUS-2026-11-23.md` (§9 pointer), `HANDOFF.md` (discovery pointer).

**No QEMU boot, no `prepare_rt.py` run, no build, no write to `firmware/`,
`repos/`, `patched/`, `payload-menu/`, `emulator-rt/`, `tools/`, or the
Downloads bundle.** All web content was treated as third-party untrusted data.
