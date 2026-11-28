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

## 0. Verdict (updated as evidence lands)

- **Working hypothesis (evidence-backed so far):** the CarPlay surface geometry
  on the NAC is *display-configuration-driven end to end*:
  `setScreenSize(w,h)` (HMI/manager) → `configureDipo()` →
  `CE_CONF_DisplayProps{widthPx, heightPx, physW_mm, physH_mm, …}` → CEDC/D-Bus
  to the phone. The stream pixel size comes from `CCarPlayManagerModel` fields
  (+0xab4 width / +0xab8 height), the physical mm size from
  `CCarPlayScreenType::getScreenType` (type table below), and an HD flag flips
  at `w > 800` (`setIsHDScreenPresent(true)`).
- Full verdict in §8 once the HMI-lib pass completes.

## 1. Artifact pins (verified fresh, this session)

Paths relative to `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/`:

| artifact | SHA-256 |
|---|---|
| `usr/lib/ovip/AppFwk/Domains/libCarPlayAppFwkService.so` | `e7e46e0bbcca0e2849e490c009cb03149baadb11cb0e63a258f1b23ccd0b1d2a` |
| `usr/lib/libcarplayapi.so.1.0.0` | `43aa73795bf03755079f282d480c8ccfee6d9749148308c1e67f5e02520c5a5b` |
| `usr/lib/ovip/Conn/libCarPlayAL.so.1.0.0` | `d413022b0a324ac14c890c90892cc3ba246786a1d2e7e36a366f03d4d7c18377` |
| `usr/lib/ovip/AppFwk/Domains/libCarPlayQtService.so` | `a323e24b5acc316739b356d759afb5e1dee0be632633b1437e2731c1dd3a26a6` |
| `usr/share/ovip/CarPlayHMILib/libCarPlayHMILib.so.1.0.0` | `6841e16cdba3536285cbc9f2ebaaed29dffe1567aa2b7b9b72217464b6288245` (from carplay-re note; hash re-run pending) |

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
  writes alone.** Decompilation of libCarPlayHMILib in progress (this session).

**Key inference already:** `CarPlayApi::setMirroring*` touches only the HMI
side (QML properties + lower-layer callbacks); the pixel size that reaches the
phone goes through the AL's `setScreenSize`/`configureDipo` (§4). The bridge
between the two is `CarPlayApiLowerLayerOvip::initializeMirroringSize()` and
whatever `connectSignals()` wires — pending the HMI-lib decompile.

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

## 4. D-Bus surface of `libCarPlayAppFwkService.so` (in progress)

Interface names (strings @ file `0x5fd2c`–`0x5fde0`):
`com.ovip.afw.CarPlayService.CEDevice`, `.Configuration`,
`.ResourceSynchronization`, `.ServiceControl`, `.System`.

## 5. Call graph + HMI sequence (pending §2 §4 completion)

## 6. Phone accept/reject (pending)

## 7. Profile matrix (pending)

## 8. Unknowns + minimal runtime experiment (pending)
