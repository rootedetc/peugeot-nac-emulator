# CarPlay fullscreen/windowed surface — static RE of the display-config path (2026-11-28)

**Branch:** `zeron/falcon-carplay-fs` · **Scope:** static RE only. No QEMU, no
firmware edits, `vehicle_tested=false`, `installable=false`. Question: can the
shipped NAC CarPlay stack provide a Toyota-style windowed/fullscreen CarPlay
surface by changing **display configuration only** (no CarPlay stack
modification)?

**Read-first notes consulted:** `notes/carplay-research-2026-11-28.md`,
`notes/carplay-wireless-2026-11-28.md`, `notes/re/carplay-re-2026-11-28.md`,
`notes/re/glm-re-2026-11-28.md`, `notes/re/display-config-contract.md`.

**Claim labels:** **Obs** = observation (string/symbol/decompile evidence,
cited by artifact+address) · **Inf** = inference · **Unk** = unknown /
unprovable statically.

## 0. Verdict

- **Yes — the CarPlay surface geometry is display-configuration-driven end to
  end**, but with **one hardcoded cap**: the pixel size advertised to the phone
  is `setScreenSize(HMI window w,h)` → `configureDipo()` →
  `CE_CONF_DisplayProps` → CEDC → `libNmeCarPlay.so` → AirPlay display list.
  For screen types 4/5 (the 1920-wide 10,25"/12,3" glass) `configureDipo`
  **forces width = 1200 px** (`0x4b0`, AL `0x37d5111c` @ line 8511–8514), so a
  true 1920×720 CarPlay stream is **not reachable by telecoding alone** — the
  override has no condition besides ecranType ∈ {4,5}.
- **Windowed/fullscreen placement** is not a runtime API: no resize slot exists
  in `libCarPlayHMILib` (grep across the decompile: none). The size is pushed
  exactly twice — `CarPlayHMIBLAdaptor::initialize()` and
  `sltOnStartApplication()` — from the UIFwk window rect. A windowed↔fullscreen
  switch is therefore a **startup-profile change** (window rect source +
  compositor zone), not a live call.
- **Scale (DPI) profiles** are telecoded: PCL keys `ERG_OVIP_THD/TVFP/TVD`
  select ecranType 1–5, and each type carries hardcoded physical mm (the DPI
  input). UI scale can be retuned by changing the type keys — at the cost of
  the mm table being fixed per type.
- Most promising single change: **`ERG_OVIP_THD=1280` (+TVFP=71, TVD=720 →
  type 3) with a 1280×720 CarPlay window** (existing ScreenAreas `[HD9]`/`[WHD]`
  zones) → advertises 1280×720 @ 199×112 mm, windowed or fullscreen via the
  zone geometry, no stack modification. Details in §7.

## 0b. Method note (also recorded §1)

REA (`rea` MCP) providers are unusable on this host (Hopper blocked by macOS
Apple-events authorization; Ghidra provider rejects installed 12.1.4, needs
≥12.2; IDA/Kuna unconfigured) — error records retrieved 2026-11-28. Worked
around with the committed Ghidra 12.2 headless decompilation corpus
(`tools/ghidra_decomp.sh`; `libCarPlayHMILib.c` generated this session with the
same script), `strings -a -t x`, and python ELF parsing. Cited evidence =
artifact + Ghidra VA (link-base) + decomp line, no REA evidence IDs.

## 1. Artifact pins (verified fresh, this session)

Paths relative to `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/`:

| artifact | SHA-256 |
|---|---|
| `usr/lib/ovip/AppFwk/Domains/libCarPlayAppFwkService.so` | `e7e46e0bbcca0e2849e490c009cb03149baadb11cb0e63a258f1b23ccd0b1d2a` |
| `usr/lib/libcarplayapi.so.1.0.0` | `43aa73795bf03755079f282d480c8ccfee6d9749148308c1e67f5e02520c5a5b` |
| `usr/lib/ovip/Conn/libCarPlayAL.so.1.0.0` | `d413022b0a324ac14c890c90892cc3ba246786a1d2e7e36a366f03d4d7c18377` |
| `usr/lib/ovip/AppFwk/Domains/libCarPlayQtService.so` | `a323e24b5acc316739b356d759afb5e1dee0be632633b1437e2731c1dd3a26a6` |
| `usr/share/ovip/CarPlayHMILib/libCarPlayHMILib.so.1.0.0` | `6841e16cdba3536285cbc9f2ebaaed29dffe1567aa2b7b9b72217464b6288245` (re-verified this session) |
| `usr/lib/cinemo/libNmeCarPlay.so` | `35d2cef724429e68bb7bc296d06d718cbb8ef5ae6d89039ea1ade21f34f65dd7` (added: the AirPlay-side consumer) |

**Method note.** REA (`rea` MCP) providers are unavailable on this host:
Hopper auto-selection fails on macOS Apple-events authorization, Ghidra
12.1.4 is rejected by REA's ≥12.2 gate, IDA/Kuna unconfigured (error records
retrieved 2026-11-28). Analysis therefore rests on the committed Ghidra 12.2
headless decompilations produced by `tools/ghidra_decomp.sh`
(`decomp/libCarPlayAL.c`, `decomp/libCarPlayAppFwkService.c`,
`decomp/libcarplayapi.c`, `decomp/libCarPlayDBusAdaptor.c` — this worktree,
plus `libCarPlayHMILib.c` generated this session), `strings -a -t x`, and
`llvm-objdump`/ELF parsing where needed. Ghidra link VAs = file VA; for the AL
string data, VA `0x37e2xxxx` ↔ file offset `0x12xxxx` (VA − 0x37d00000).

## 2. `libcarplayapi.so` — the QML-facing surface (Obs)

ELF32 ARM, **exported symbols** (`.dynsym`, not stripped exports):

- `CarPlayApi` (QObject singleton, `instance()` at VA `0x379f2f64`; ctor
  `0x379f2ecc`): fields at `this+8` = `CarPlayApiLowerLayer*`, `this+0xc` =
  `QString connectedDeviceFriendlyName`, `this+0x10` = climateAvailability,
  `this+0x11` = isHDScreen, `this+0x12` = mirroringPrivacyRestriction,
  `this+0x14/0x18/0x1c/0x20` = mirroringStartX/StartY/Width/Height (int).
- **QML metaobject** (string table @ file `0x5d8c`): properties
  `connectedDeviceFriendlyName, climateAvailability, mirroringStartX,
  mirroringStartY, mirroringWidth, mirroringHeight, isHDScreen,
  mirroringPrivacyRestriction, GPSDataAccess`; signals
  `mirroringStartXChanged, mirroringStartYChanged, mirroringWidthChanged,
  mirroringHeightChanged, mirroringPrivacyRestrictionChanged,
  connectedDeviceFriendlyNameChanged`; methods `setPrivacyOff, setPrivacyOn,
  approveGPSDataAccess` (bool).
- **Setters are pure state stores that emit the Qt signal** (decompiled, exact):
  - `setIsHDScreen(bool)` @ `0x379f3044`: `this[0x11] = b` — **no signal, no
    forwarding**. Pure QML-visible flag.
  - `setMirroringStartX/Y/Width/Height(int)` @ `0x379f33bc/0x379f3474/0x379f352c/0x379f35e4`:
    store at +0x14/0x18/0x1c/0x20, emit the matching `*Changed` signal.
  - `setMirroringPrivacyRestriction(bool)` @ `0x379f32a8`: store + emit.
  - `setClimateAvailability(bool)` @ `0x379f3218`: store `this[0x10]` — no signal.
  - `approveGPSDataAccess(bool)` @ `0x379f3318`: if lower layer set, call
    `lowerLayer->vtable[+0x30]()` (args dropped — bool passed in r0 of the
    virtual call per ARM ABI).
  - `setPrivacyOff()/setPrivacyOn()` @ `0x379f3654/0x379f36b0`:
    `lowerLayer->vtable[+0x34]/[+0x38]`.
- `CarPlayApiLowerLayer` (abstract; `__cxa_pure_virtual` in its vtable) is
  installed via `setLowerLayer` @ `0x379f308c`. **The implementation is
  `CarPlayApiLowerLayerOvip` in `libCarPlayHMILib.so.1.0.0`** (symbols:
  `CarPlayApiLowerLayerOvip::approveGPSDataAccess(bool)`, `onPrivacyOff()`,
  `onPrivacyOn()`, `setHmiAdaptor(HMIAdaptor*)`, `setBLAdaptor(CarPlayHMIBLAdaptor*)`,
  **`initializeMirroringSize()`**, `connectSignals()`, `initialize()`,
  and it calls `CarPlayApi::setMirroringStartX/Y/Width/Height/setIsHDScreen/setClimateAvailability`).
  ⇒ **the mirroring rect and HD flag are set by the HMI library, not by QML
  writes alone.** Bridge now fully decoded (HMILib decompile, this session):

  - `initializeMirroringSize()` @ `0x37c969d8`:
    `CarPlayApi::setMirroringStartX/Y(HMIAdaptor::getScreenStartX/Y())`,
    `setMirroringWidth/Height(CarPlayHMIBLAdaptor::getScreenWidth/Height())`,
    then **`CarPlayApi::setIsHDScreen(CarPlayHMIBLAdaptor::isOffsetNeeded())`**.
  - `isOffsetNeeded()` @ `0x37ca212c`: `(getEcranType() − 4) < 2` — i.e.
    **isHDScreen ⇔ ecranType ∈ {4,5}** (the 1920-wide types). QML `isHDScreen`
    is derived, not independent.
  - `CarPlayApiLowerLayerOvip::connectSignals()` @ `0x37c96a98`: wires only
    `sgnConnectedDeviceFriendlyNameChanged` → QML friendly name and
    `sgnPrivacyChanged` → `sltMirroringPrivacyRestrictionEnabled`. **No
    size-change signal is forwarded to QML** — mirroring geometry is pushed
    once (below), there is no live-resize path.

**Bridge conclusion (was inference, now proven):** `CarPlayApi::setMirroring*`
feeds only QML rendering; the pixel size that reaches the phone goes through
the AL's `setScreenSize`→`configureDipo` (§3.2). Both are initialised from the
same HMI adaptors at startup.

### 2b. Who calls what, and when (HMILib, Obs)

- `CarPlayHMIUIFwkAdaptor::initialize()` (decomp ~line 67290): logs
  *"sending screen size to BL"* with `w = rect.right−rect.left+1`,
  `h = rect.bottom−rect.top+1` (rect fields at adaptor `+0x34/0x38/0x3c/0x40`)
  and calls `CarPlayHMIBLAdaptor::setScreenSize(w,h)` (call at line 67329).
- `CarPlayHMIBLAdaptor::setScreenSize` @ `0x37ca1f40`: logs
  *"called ICarPlayAppLogic->setScreenSize"* and forwards via the
  `ICarPlayAppLogic` proxy (`this+8`) vtable slot **+0x48** (decompiler drops
  the w/h args; slot identity from the AL's virtual `CCarPlayAppLogic::setScreenSize`).
- `initializeMirroringSize()` is called from exactly two places:
  `CarPlayHMIBLAdaptor::initialize` (line 50723) and
  `sltOnStartApplication` (line 51141). **No other trigger** — grep for
  `sltResize/setScreenArea/geometryChanged/fullscreen` in the whole HMILib
  decompile: zero hits. Geometry is startup-fixed.

## 3. `libCarPlayAL.so` — screen types, physical size, and the 1920 branch (Obs)

### 3.1 `CCarPlayScreenType` (namespace `connsvc::carplay::al`)

- ctor @ `0x37d95364`: reads PCL (telecoding) keys via
  `CCarPlayDiagnosis::readUInt64KeyFromPCL`:
  - `ERG_OVIP_THD` → `this+0x08` (u64)
  - `ERG_OVIP_TVFP` → `this+0x10` (u64)
  - `ERG_OVIP_TVD` → `this+0x18` (u64)
- `getScreenType(CarInfo brand, CarInfo model, quint32& physW, quint32& physH)`
  @ `0x37d98220`: stores the two CarInfo strings at `this+0x28`/`this+0x2c`,
  then `identifyDisplayType()` → `setScreenType(type, physW, physH)`.
- `identifyDisplayType()` @ `0x37d97930` — the type decision tree (Obs,
  decompiled; constants checked against stored u64s):

| condition | result eEcranType |
|---|---|
| THD == 0x500 (1280) & TVFP == 8 | **1** |
| THD == 0x500 & TVFP == 0x47 (71) & TVD == 0x2d0 (720) | **3** |
| THD == 0x500 & TVFP == 0x47 (71) | **2** |
| THD == 0x780 (1920) & product string contains **"DS"** & model string != <s1> & != <s2> | **5** |
| THD == 0x780 (1920) | **4** (also the fall-through of the DS branch) |
| THD == 800 & (TVFP & ~1) == 0x21 (33/35) | **1** |
| THD == 800 & TVFP == 0x20 (32) | **2** |
| anything else | **1** + warning "The display is unknown and set by default 7SD screen type" |

  Strings `s1`,`s2` compared against the model string at `0x37e223a4/0x37e223a8`
  (identity pending byte dump). `isDS3Context()` @ `0x37d985a8` and
  `CCarPlayManagerModel::isDS3Context()` @ `0x37d4cb94` gate the same "DS"
  product-string check elsewhere.
- `setScreenType(eEcranType, quint32& physW, quint32& physH)` @ `0x37d954a8`
  (8340 B switch) — the **physical size table** (Out params; both branches
  selected by `CCarPlayDiagnosis::isClimateAvailable()`):

| eEcranType | log label (VA→file string) | physW×physH (no climate) | physW×physH (climate) |
|---|---|---|---|
| 1 | " EcranPrincipale 7 inch " (`0x37e2217c`→`0x12217c`) | 153 × 92 mm | 153 × 87 mm |
| 2 | " EcranPrincipale 8 inch " (`0x37e22230`→`0x122230`) | 174 × 104 mm | 174 × 98 mm |
| 3 | " EcranPrincipale 9 inch " (`0x37e2228c`→`0x12228c`) | 199 × 112 mm | 199 × 106 mm |
| 4 | " EcranPrincipale 10,25 inch HD" (`0x37e222a8`→`0x1222a8`) | 153 × 91 mm (fixed, no climate branch) | same |
| 5 | " EcranPrincipale 12,3 inch HD" (`0x37e222f0`→`0x1222f0`) | 183 × 109 mm (fixed) | same |

  ⚠ Case-4/5 physical sizes look small for their labels (153×91 mm ≈ 7");
  interpretation of units/semantics is **Inf** pending the phone-side use
  (they may be the *active-area* dims the phone uses for DPI, not the glass).
  The string↔case mapping is by shared low-16-bit offset (file `0x122xxx`),
  verified for cases 1/3/4/5 and 2 (`0x37e22230`).

### 3.2 The manager-model wiring — `configureDipo()` (Obs)

`CCarPlayManagerModel` fields: `+0xab4` = width (px), `+0xab8` = height (px),
`+0xabc` = physW (mm), `+0xac0` = physH (mm); `+0xaac` = `CCarPlayScreenType*`.

- `setAIOAndDefaultDisplayValues()` @ `0x37d51068`: defaults `+0xabc = 153`,
  `+0xac0 = 92` (no climate) or `87` (climate) — the 7SD default.
- `CCarPlayManagerModel::setScreenSize(quint32 w, quint32 h)` @ `0x37d515f0`:
  - `+0xab4 = w; +0xab8 = h`
  - **`if (w > 800)` → `CCarPlayVideoManager::setIsHDScreenPresent(true)`**
  - then `configureDipo()`, then if privacy==2 && !systemOff →
    `CCarPlayConnectionManager::startDipoInitialization()`.
- `CCarPlayManagerModel::configureDipo()` @ `0x37d5111c`:
  1. defaults (above); `getHWConfig()` string compare;
  2. `getScreenType(getBrand(), getCarline(), +0xabc, +0xac0)` (fills mm);
  3. **DS3 override:** if `vtable[+0x48](this)` (isDS3Context) →
     `+0xabc = 153; +0xac0 = 87` with log **"DS3 - set lower physical height"**
     (string VA `0x37e180a8` → file `0x1180a8`);
  4. **`getEcranType()`; if type ∈ {4,5}: `0x4b0 = 1200` → `+0xab4 = 1200` and
     width arg = 1200**;
  5. `CCarPlayConfigurationManager::setClientProperties(width, height, physW, physH)`
     with `width = +0xab4`, `height = +0xab8`.
- `CCarPlayConfigurationManager::setClientProperties(quint32,quint32,quint32,quint32)`
  @ `0x37d5e4fc` builds a `CE_CONF_DisplayProps` and (further down the same
  function, to confirm) ships the client-properties structure:

  ```
  props.f0 = 4;            // constant
  props.f1 = 0x1e;         // 30 — constant
  props.f2 = param_2 (height px)
  props.f3 = param_1 (width px)
  props.f4 = param_4 (physH mm)
  props.f5 = param_3 (physW mm)
  props.f6 = "e5f7a68d-7b0f-4305-984b-974f677a150b" (QString, display UUID)
  ```
  plus `"CarPlay 10.0"`, `"Darwin 13.0.0 ARM"`, HID key descriptor
  (`UUID15`), audio format `0x8814` etc. — the full CEDC client-properties
  bundle. (Field-name assignment f0/f1 = **Inf** until the iAP2 mapping in
  §4.3 is confirmed.)

### 3.3 `CE_CONF_*` metatypes (from `libCarPlayAppFwkService.so`, Obs)

- `qDBusMarshallHelper<CE_CONF_DisplayProps>` @ `0x37bf82c8`: structure of
  **6 × uint32 + QString** marshalled in order f0..f5, f6 — matches §3.2.
- `qDBusMarshallHelper<CE_CONF_DisplayFeatures>` @ `0x37bf6578` +
  demarshall @ `0x37bf5dfc`: **a single int32** (flags word).
- `QList<CE_CONF_DisplayProps>` is a registered metatype (the CEDC
  Configuration interface carries a list of displays).

## 4. D-Bus surface of `libCarPlayAppFwkService.so` (final)

Interface names (strings @ file `0x5fd2c`–`0x5fde0`):
`com.ovip.afw.CarPlayService.CEDevice`, `.Configuration`,
`.ResourceSynchronization`, `.ServiceControl`, `.System`; bus
`com.contiautomotive.cedc` (service XML `usr/share/ovip/AppFwk/Conn/CarPlayService.xml`).

- `CCarPlayConfigurationManager::setClientProperties(w,h,physW,physH)`
  @ `0x37d5e4fc` (AL) builds the CEDC bundle:
  - `CE_CONF_DisplayProps`: marshalled as **6×uint32 + QString** in order
    f0..f6; field names proven by the struct's own logging
    (AL lines 16575–16620): `+0x8=highPixels` (= height px, despite the name),
    `+0xc=widthPixels`, `+0x10=heightPhysical`, `+0x14=widthPhysical`;
    `+0x18` = display UUID
    `"e5f7a68d-7b0f-4305-984b-974f677a150b"`. f0=4 and f1=0x1e=30 are written
    as constants in `setClientProperties` (no log name recovered; candidate
    readings: display-id / refresh-rate).
  - shipped via `IServiceConfiguration` proxy: vtable **+0x3c** =
    `setProperties(CE_CONF_Properties)` (wraps a `QList<DisplayProps>`),
    and vtable **+0x44** = `setVideoConfiguration()` which pushes
    `CAR_PLAY_DIPO_VIDEO_ZONES` (video-zone rects; width computed as
    `zones[+0xc] − zones[+8]`, masked `& 0xffff`) — @ AL `0x37d5a074`.
  - **Consumer proven on the NME side by exact string match** in
    `usr/lib/cinemo/libNmeCarPlay.so`: `displays`, `MainScreen`,
    `displayUUID`, `widthPixels`, `heightPixels`, `widthPhysical`,
    `heightPhysical` (AirPlayScreenReceiver cluster) → the AirPlay
    `/info` display list is built from exactly these keys.

## 5. Call graph + HMI sequence (complete)

```
CarPlayHMIUIFwkAdaptor::initialize()                 [HMILib 67329]
  └─ CarPlayHMIBLAdaptor::setScreenSize(w,h)         [0x37ca1f40; "called ICarPlayAppLogic->setScreenSize"]
      └─ ICarPlayAppLogic proxy vtable +0x48
          └─ CCarPlayAppLogic::setScreenSize(w,h)    [AL 3226]
              ├─ CCarPlayManagerModel::setScreenSize: +0xab4=w, +0xab8=h
              │    if (w > 800) CCarPlayVideoManager::setIsHDScreenPresent(true)   [AL 8628; 1-byte bool @0x19a]
              └─ CCarPlayManagerModel::configureDipo()  [AL 0x37d5111c]
                   ├─ setAIOAndDefaultDisplayValues(): +0xabc=153, +0xac0=92|87(climate)
                   ├─ hw=getHWConfig(); if hw=="AIO" → SKIP type detection, width = model +0xab4
                   ├─ else getScreenType(brand, carline, +0xabc, +0xac0):
                   │     identifyDisplayType()  ← PCL keys THD/TVFP/TVD, brand "DS" check
                   ├─ getEcranType(); if type ∈ {4,5}: +0xab4 = 0x4b0 (1200)   ← HARDCODED WIDTH CAP
                   └─ setClientProperties(+0xab4, +0xab8, +0xabc, +0xac0)
                        └─ CE_CONF_Properties ──IServiceConfiguration +0x3c──▶ CEDC
                             └─ libNmeCarPlay ──▶ AirPlay /info displays[]
                                  (displayUUID, widthPixels, heightPixels,
                                   widthPhysical, heightPhysical, MainScreen)
```

## 6. What the phone would accept/reject

- NME builds the AirPlay display list directly from the CEDC DisplayProps
  (exact key match above) — the phone-side AirPlay client renders whatever
  resolution the receiver advertises; Apple's CarPlay UI scale is then derived
  phone-side from pixels vs the physical mm pair. **Obs for the key flow,
  Inf for the phone-side scale derivation** (not in this firmware).
- Reject risk concentrates in: (a) mm/pixel ratios outside Apple's accepted
  display classes — e.g. 800×480 @ 153×92 mm is the stock class, any profile
  keeping that ratio family (16:9-ish pixel + sane DPI) is low risk;
  (b) the compositor/video zones must match the advertised aspect or DIPO
  scales/crops (see `setVideoConfiguration`, zone width `r−l & 0xffff`).
- The `w > 800` HD flip (`setIsHDScreenPresent`) only sets the internal flag +
  `isHDScreen` QML property; nothing in the AL validates w/h further —
  **the AL accepts arbitrary sizes; rejection can only come from the phone.**

## 7. Profile matrix

| profile | THD | HMI window | advertised px | phys (mm) | risk |
|---|---|---|---|---|---|
| stock 7SD | 800 | 800×480 | 800×480 | 153×92 (87 climate) | none (stock) |
| stock 7HD/9" | 1280 | 1280×720 | 1280×720 | 199×112 | none (stock) |
| **3" HD on 10,25" (type 3 retune)** | 1280 | 1280×720 | 1280×720 | 199×112 | low phone-side; HMI window must exist in ScreenAreas |
| **10,25" fullscreen (stock type 4)** | 1920 | 1920×720 | **1200×720 (capped)** | 153×91 | stock path; stream never exceeds 1200 px |
| windowed on 10,25" | 1280 | 1280×720 @ x=320 | 1280×720 | 199×112 | needs [WHD] zone present; no cap hit |
| DS3 (carline 6/10) | 800 | 800×480 | 800×480 | 153×**87** (DS3 lower height) | none (stock) |

## 8. Unknowns + minimal runtime experiment

- **f0/f1 in `CE_CONF_DisplayProps`** — written as constants 4 and 30 in
  `setClientProperties`; no name recovered. Candidate: display-id + refresh.
  Test: log-capture at runtime and diff against marshalled struct.
- **AIO shortcut bypass** — `getHWConfig()=="AIO"` skips type detection and
  forces width = model width; exact side effects on climate/HMI unknown.
  Test: runtime `getHWConfig()` probe (read-only) to see which branch ships.
- **No resize slot in HMILib** — geometry is startup-fixed; a live
  window/fullscreen toggle would need a new `setScreenSize` caller (patch) or
  an existing entry point not present in this build.
- **Phone-side scale derivation** — inferred from AirPlay display-list keys,
  not proven in this firmware; test by advertising 1280×720 on a 7SD unit and
  reading the phone's reported UI scale.
