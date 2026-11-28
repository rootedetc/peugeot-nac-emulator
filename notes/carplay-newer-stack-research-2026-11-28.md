# Newer CarPlay stack on NAC Wave 4 — transplant vs. open receiver vs. display profiles

**Date:** 2026-11-28 · **Status:** web research only; no code, no QEMU, no vehicle test
**Question:** can the NAC W4's shipped CarPlay stack (Continental AL + Cinemo NME +
Apple CarPlay Communication plug-in) be replaced/upgraded to get R15+/iOS 13+
**view areas**, the native in-CarPlay fullscreen/expand button, resizing and
wireless — or is HMI-chrome fullscreen + display profiles the realistic path?
**Inputs:** public sources cited in §8 (all fetched 2026-11-28) plus this repo's
static RE in `notes/CARPLAY-FEASIBILITY-2026-11-27.md` and
`notes/carplay-toyota-fullscreen-2026-11-28.md`.
**Honesty:** `vehicle_tested=false`, `installable=false`. Nothing here was run on
a NAC or an iPhone. NAC-specific statements are static RE or inference and are
labelled as such.

**Claim labels**

- **Fact** — stated by a cited source, or read directly out of shipped code/docs.
- **Inference** — follows from facts but is not directly demonstrated.
- **Unproven** — plausible, no end-to-end evidence (especially anything "on a NAC").

---

## 0. Bottom line

1. **The head-unit stack is not open source, and the Apple piece is licensed
   *source code*, not a redistributable binary.** Apple's WWDC16 session says
   plainly: "The communication plug-in is source code provided by Apple"
   (2016-06-12). A public copy of the plug-in's licence header confirms the
   grant is personal, non-exclusive, limited to a current MFi licensee, and
   forbids source redistribution (§1.3). Continental's AL and Cinemo's NME are
   proprietary. **Fact** for the licensing model; **Fact** for the public
   header text (the mirror itself is unauthorised — do not use it).
2. **A newer Apple plug-in cannot be transplanted into the NAC by an owner.**
   There is no separable Apple binary to swap (the plug-in is compiled into the
   Tier-1 integration), no Conti AL source to rebuild against, an ARMv7 /
   glibc 2.18 / Qt 5.5 ABI to match, and an MFi licence/certificate that is
   tied to the licensed product. **No public evidence exists of anyone doing
   this on an older head unit outside an official OEM firmware update.** The
   plug-in's binding is commercial + MFi + integration, not a documented
   "head-unit ID" check. **Fact/Inference**; §3.
3. **View areas are receiver-declared and receiver-switched; the phone draws
   the button.** The accessory lists `viewAreas[]` in `/info`, negotiates the
   `viewAreas` feature at SETUP, and later sends
   `updateViewArea {uuid, viewAreaIndex, animationDurationMillis,
   adjacentViewAreas}`. iOS then draws the "Always Available" resize control
   inside its own UI. An open-source receiver can implement this without
   Apple's plug-in: DiPlay (built on xcertplay) does; catplay did **not** as of
   issue #40 (2026-10-27), where the iPhone offered `viewAreas` and the dongle
   accepted none. **Fact** for the mechanism; **Fact** for DiPlay/catplay
   behaviour; §4.
4. **The NAC's AL cannot express view areas.** `CE_CONF_DisplayProps` is a flat
   record (6 × 32-bit + UUID), the AL has no `viewArea`/`safeArea`/
   `updateViewArea` vocabulary, and `configureDipo()` forces a 1920-wide panel
   to declare **1200 px** to the phone. The AL's schema is pre-R15 in shape and
   the stack likely predates R15; even if the underlying Apple plug-in happened
   to support the fields, the AL never passes them. **Fact** for the static RE;
   **Inference** for "likely pre-R15" (the plug-in version was not isolated).
5. **A U2W dongle adds wireless, not view areas.** In a wireless-to-wired
   dongle the **car remains the AirPlay receiver** and declares the display;
   the dongle forwards the car's `/info` to the iPhone. It cannot invent a
   second view area without desynchronising the car's compositor and touch
   map. catplay's own log shows the dongle forwarding the car's displays but
   accepting no `viewAreas`. **Fact** for the architecture; **Fact** for the
   catplay log; **Inference** for "no dongle can add view areas to a NAC that
   does not declare them".
6. **Bottom line:** a newer **native** CarPlay stack transplant is **not
   possible or legal for an owner**. The realistic path is **(a) HMI-chrome
   fullscreen + a display-profile shim** (1920×720 canvas, sensible mm, a
   car-drawn fullscreen control, session restart), with **a U2W dongle** if
   wireless is wanted. That gives native Apple CarPlay UI and a full panel,
   but **not** the in-CarPlay expand button. True native view areas require a
   newer licensed head unit or an MFi-licensed aftermarket receiver on separate
   hardware (LIVI/CarCast-class), not the NAC.

---

## 1. How the head-unit side works, and what is actually public

### 1.1 The session model

CarPlay is **phone-rendered**. The iPhone lays out its UI in points, encodes
H.264 at the pixel rectangle the car declares, and streams it over AirPlay; the
car supplies the display, audio endpoints, touch/knob input, sensors and
vehicle data. **Fact** (WWDC19: "The vehicle declares the physical size and
resolution of the display and iPhone will setup an H.264 video stream of that
size"; WWDC16 Part 2: the receiver needs "an IP-based link … an instance of the
CarPlay Communication Plug-in implementing the control protocol, audio
framework … video framework").

Transport, wired:

- The **iPhone is the USB host**; the NAC is the USB **device/accessory**
  (`g_ffs` + CDC-NCM, vendor iAP2 interface). Our RE pinned this in
  `CARPLAY-FEASIBILITY-2026-11-27.md` §1.1: `/etc/modprobe.d/carplay_ncm.conf`
  sets `g_ffs` host/dev MACs, and `carplay_ncm.sh` brings up the NCM interface.
  **Fact** (repo RE).
- All data is IP except the iAP2 control protocol. iAP2 carries identification,
  authentication, touch/HID, telephony, turn-by-turn metadata and vehicle
  sensors. **Fact** (WWDC16 Part 1).

Transport, wireless:

- Bluetooth does discovery/pairing and the iAP2 bootstrap; Wi-Fi carries the
  session (video, audio, control). The car is the Wi-Fi access point and the
  AirPlay receiver. **Fact** (WWDC17 session 717; Apple support 105109).
- The NAC's CarPlay artifacts have no wireless transport vocabulary (no
  Bonjour pairing / AirPlay wireless tunnel strings); the repo's wireless lane
  is testing whether NME's DIPO path plus the `csr_powerup`/`wifi.service`/
  `mdnsd` config gates can supply one. That is separate from the view-area
  question. **Fact** for the static absence; **Inference** for "cannot be
  enabled by pairing alone".

Video/audio protection:

- AirPlay audio and CarPlay video use **MFi-SAP** (Secure Association
  Protocol): AES-128-CTR, ECDH Curve25519, signed with the authentication IC's
  1024-bit RSA key in a Station-to-Station handshake. **Fact** (Apple Platform
  Security, 2024-05-07).

### 1.2 What is licensed to automakers / Tier-1s

The MFi Program is the umbrella. Apple's FAQ lists **CarPlay** and **iAP2** as
MFi technologies/components, and says explicitly that "vehicles that support
CarPlay over USB are part of the MFi Program". Royalty terms are NDA-only.
**Fact** (mfi.apple.com/faqs, fetched 2026-11-28).

The pieces a head unit needs:

| Piece | What it is | Public? |
|---|---|---|
| CarPlay Communication plug-in | Apple **source code** implementing the control protocol, AirPlay receive, display/audio/input plumbing | **No** — MFi licensees only; source redistribution prohibited |
| AirPlay video SDK / AirPlay audio SDK | Apple SDKs for the media transport | **No** — MFi licensees only |
| CarPlay specification / certification tools | Accessory requirements, test tools, badge | **No** — MFi/NDA |
| MFi authentication coprocessor | Apple-provided IC that holds the accessory certificate/key and signs challenges | **Hardware only**, Apple-supplied to approved manufacturers |
| Tier-1 integration (Conti AL, Cinemo NME) | Proprietary middleware, Qt/QML HMI, D-Bus services | **No** |

**Fact** for the first three and the coprocessor (MFi FAQ; Apple Platform
Security); **Fact** for the Conti/Cinemo layer from our own RE.

### 1.3 The plug-in is source code — the licence header says so

Apple's WWDC16 Part 1, at 5:01:

> "The communication plug-in is source code provided by Apple, and that receives
> the incoming video and audio streams as well as an additional communication
> stream." — WWDC16 session 722, 2016-06-12

A public GitHub mirror of an Apple AccessorySDK file reproduces the plug-in's
own header (the repository is an unauthorised mirror; the **licence text** is
the evidence, not the code):

```
File:      MFiServerPlatformLinux.c
Package:   Apple CarPlay Communication Plug-in.
Version:   410.12
Disclaimer: IMPORTANT: This Apple software is supplied to you, by Apple Inc.
("Apple"), in your capacity as a current, and in good standing, Licensee in the
MFi Licensing Program. ...
Apple grants you ... a personal, non-exclusive license ... to use, reproduce,
and modify the Apple Software in source form ... While you may not redistribute
the Apple Software in source form, should you redistribute the Apple Software in
binary form, you must retain this notice ...
```

**Fact** (header text, fetched 2026-11-28 from
`45clouds/WirelessCarPlay/source/AccessorySDK/Support/MFiServerPlatformLinux.c`).
Consequences:

- The plug-in is **not** a public binary library, and **not** open source.
- It is delivered as source drops to MFi members; Apple's security note shows
  the current release line (**R18.1**, released to the MFi Program on
  2025-04-04) and the previous vulnerable versions. **Fact** (Apple Support
  122403, 2025-04-29).
- The mirror's MIT wrapper does **not** override Apple's licence. Treat the
  mirror as evidence only; do not build from it. **Inference** (obvious from
  the header; not legal advice).

### 1.4 What R15+ view areas actually require

WWDC19 session 252 (2019-06-04) introduced the feature and the requirement:

> "All of the features we will talk about today will require the vehicle system
> to adopt new APIs available in the CarPlay Communication plug-in **R15**."

The model:

- A **view area** is the rectangle CarPlay may draw into; a **safe area** is a
  rectangle inside it guaranteed visible/interactive. **Fact** (WWDC19).
- A display may declare **multiple view areas**. The car can switch between
  them at runtime; iOS can draw an **"Always Available" button** inside the
  CarPlay UI to request the resize. The car declares the transition duration
  and receives progress so its own chrome can animate in sync. **Fact**
  (WWDC19).
- The runtime command is `updateViewArea {uuid, viewAreaIndex,
  animationDurationMillis, adjacentViewAreas}`; it **selects a previously
  declared area**, it does not redefine a rectangle. **Fact** from public
  reverse engineering (ocbm, mib2q, GeePlay, DiPlay; §8) and consistent with
  WWDC19.
- The feature is negotiated at SETUP as a feature token (`viewAreas`), not just
  declared in `/info`. catplay's issue #40 shows the iPhone offering
  `viewAreas`, `altScreen`, `uiContext`, `sessionManagement`, and the dongle
  accepting **none** — after which the iPhone does not use them. **Fact**
  (issue #40, 2026-10-27).

**Important distinction:** R15 is the minimum **Apple plug-in release** for
licensed stacks. It is not a cryptographic gate that prevents a from-scratch
receiver from implementing the same wire behaviour. DiPlay/xcertplay implement
`viewAreas` + `updateViewArea` in their own receiver and work with a real
iPhone. **Fact** (DiPlay code/docs; GeePlay VIEW_AREAS; ocbm). So "R15" explains
why the **NAC's** stack lacks the feature; it does not prove the protocol is
closed.

### 1.5 Is any of the head-unit stack open source?

No.

- Apple: plug-in + AirPlay SDKs are licensed source/SDK, not open source.
- Continental AL (`libCarPlayAL.so`), `libcarplayapi.so`, `libiap.so`: proprietary.
- Cinemo NME (`libNmeCarPlay.so`): proprietary.
- Qt 5.5/QML HMI: proprietary PSA/Conti code, Qt itself LGPL/commercial.

Public repos that contain Apple source (e.g. `45clouds/WirelessCarPlay`) are
**unauthorised mirrors**, not an open-source release. **Fact** (licence header;
repo contents). Do not use them.

---

## 2. Public CarPlay receiver/emulator projects

### 2.1 The two sides

- **Phone side (transmitter):** enumerates as an iPhone, speaks iAP2, brings up
  NCM, discovers the head unit, sends H.264/audio, receives touch/HID. It does
  **not** need an MFi chip: the phone verifies the accessory, not vice versa.
  **Fact** (orangecar; Apple's model).
- **Accessory/head-unit side (receiver):** presents the CarPlay accessory,
  performs iAP2 identification + **MFi authentication**, declares displays
  (`/info`), receives the AirPlay stream, and sends `updateViewArea`/HID.
  A real iPhone requires an Apple-issued accessory identity — a genuine MFi
  coprocessor, or Apple-issued certificate + private key, or (illegitimately)
  a leaked identity. **Fact** (project READMEs; Apple Platform Security).

That split is the key to every project below.

### 2.2 Project table

| Project (created; last state seen) | Side | Transport | How it authenticates a real iPhone | Display features | Native in-CarPlay button? | NAC relevance |
|---|---|---|---|---|---|---|
| [catplay-labs/catplay](https://github.com/catplay-labs/catplay) — 2026-07-03; active | **Dual-role** (TX + RX), from scratch in Rust | USB **and** Wi-Fi/BT | Genuine MFi chip required; also a software path loading `certificate.p7b` + `identity.pk8` (issue #24, Nov 2026) | Dongle firmware. As of issue #40 (2026-10-27) it forwards the car's displays but accepts **no** `viewAreas`; iPhone offered them and got `enabledFeatures: []` | **No** evidence; view areas not accepted at that date | Strongest public NAC W4 compatibility claim (README row; one contributor, iOS 26+ only). Wireless only; no view areas |
| [f-io/LIVI](https://github.com/f-io/LIVI) — 2025-05-02; active | **Accessory/RX** (Linux/macOS/Android/iOS) | Wired USB + wireless AP/BT | Genuine MFi coprocessor on I²C, or **LIVI Link** network MFi; README: chip "cannot be emulated", not bypassed | Main + instrument cluster, dock position left/right/bottom, per-view safe areas; `applyDisplayConfig()` marks cluster view-area changes restart-required, in-session selection supported | Likely yes (declares view areas / dock), but not demonstrated in the README | Best reference for a modern receiver; not a NAC package (ARMv7/Qt 5.5, no MFi driver work) |
| [vieiraricardo/carplay-rs](https://github.com/vieiraricardo/carplay-rs) — 2026-11-08; 4 commits, 0 stars | **RX** + `--simulate-iphone` | Wired USB/NCM/iAP2; wireless implemented, **not validated end-to-end** | Apple certs (`identity.pk8`, `certificate.p7b`), MFi chip over I²C/CH341, or remote MFi HTTP server; none included | Fixed desktop window / `/dev/fb0`; no documented view-area support | No evidence | Protocol reference; unproven, single author, not a product |
| [sbuysse/orangecar](https://github.com/sbuysse/orangecar) — 2026-10-10 | **Phone/TX** (fake iPhone) | Wired USB only | No MFi, no jailbreak; accepts the car's certificate blindly (phone side is the verifier) | Custom dashboard, not Apple CarPlay UI; 1200×512 on a Jaguar F-PACE | N/A (not a receiver) | Useful protocol harness; cannot put the owner's iPhone apps on a NAC |
| [shilapi/xcertplay](https://github.com/shilapi/xcertplay) — 2026-09-12; GPL-3.0 | **RX** for Android/AAOS | Wired + wireless | MFi chip via I²C or CH341, **local cert/key files**, or **Remote MFi/BAA**; README documents all four | "Dynamic Activity resizing with automatic re-handshaking"; main + instrument web displays; H.264/H.265 | Via DiPlay downstream (view areas) | Shows the software-cert and remote-MFi patterns; needs an Apple-issued identity |
| [shihabal3amri/DiPlay](https://github.com/shihabal3amri/DiPlay) — 2026-09-24; v0.2.22; 14.3k stars | **RX** for BYD Android | Wired + wireless | **Bundles an experimental accessory identity recovered from public Carlinkit firmware** (README); source/CI omit it; APK contains it; not Apple-certified | **View areas**: dock (auto/driver/bottom), split-screen, rotation without reconnect; `showViewArea` / `updateViewArea`; per-view safe areas; main + cluster | **Yes** — iOS draws its resize control when multiple areas are declared; ocbm calls it the "Dock resize button"; exact glyph in DiPlay not shown in docs | Proves view areas are implementable, but the bundled identity is the repo's red line. Do not reuse |
| [NumberOneBot/ChairPlay](https://github.com/NumberOneBot/ChairPlay) — 2026-10-21; GPL-3.0; 123 stars | **RX** for Windows (wireless) | BT + Wi-Fi/Ethernet | Requires **user-supplied** MFi files in `offline-mfi\` (`identity.pk8` + `certificate.p7b`); repo contains none | `display.width/height/fps`, physical mm/ppi; per-view safe areas; AltScreen cluster 1440×540; dock; view-area support inherited from DiPlay | Likely yes via DiPlay core; not explicitly shown | The "CarPlay on Windows" the owner likely saw; legitimate only with a properly obtained identity |
| [rPlayAI/carcast-public](https://github.com/rPlayAI/carcast-public) — 2026-10-06 | **RX** for Windows/macOS/iOS/Android | Wired USB CDC-NCM; wireless | Closed source; "code base proven in shipping CarPlay products"; OEM licensing. Identity mechanism not public | Multiple displays, instrument cluster, CarPlay Ultra cluster, H.264; "newest features" | Claimed (multiple displays/cluster); exact button not documented | Commercial receiver; could be licensed for custom hardware, not a NAC stack |
| [AirMirroring](https://airmirror.app/carplay-for-windows) — page updated 2026-11-05 | **RX** for Windows (Store) | Wired USB + wireless | Closed source; mechanism not public | Desktop window; no documented view areas | Not documented | Consumer "CarPlay on Windows"; not a NAC solution |
| [rhysmorgan134/node-CarPlay](https://github.com/rhysmorgan134/node-CarPlay) — 2021-07-30 | **Dongle driver** (host side) | USB (libusb/WebUSB) | The **Autokit/CCPA dongle** contains the MFi chip and terminates CarPlay | Fixed dongle H.264/PCM; no view areas | No | Wrong dongle class for NAC (NAC is itself a USB device); README: wired-to-wireless dongles will not work |
| [rhysmorgan134/react-carplay](https://github.com/rhysmorgan134/react-carplay) — 2021-08-04 | UI around node-carplay | USB dongle | Same dongle-side MFi | UI only | No | Not applicable |
| [OpenXPlay/OpenXPlay-Relay](https://github.com/OpenXPlay/OpenXPlay-Relay) | **RX relay** to head unit (browser/Carlink app) | Wireless/Wi-Fi | No Apple identity in repo; "a working setup needs one supplied by the user" | Forwards to head-unit browser/app; display features depend on output | Not documented | Another U2W/proxy shape; not a NAC package |
| `cp-wireless-to-usb-proxy` (design only, in [mib2q docs](https://github.com/luka-dev/mib2q-carplay-rgi/blob/main/docs/wireless-carplay/WIFI_AND_DISCOVERY.md), 2026-10-13) | **L2 bridge** | BT/Wi-Fi ↔ USB-NCM | Relays MFi challenge to the **head unit's own coprocessor** | Transparent L2; the head unit still declares displays | No (car declares) | Conceptually the only no-dongle-MFi wireless path; **no released code**, unproven |
| ["CarPlay-proxy"](https://github.com/search?q=carplay-proxy&type=repositories) | — | — | — | — | — | **No maintained open-source project by that exact name found** (2026-11-28). Treat the name as a design label, not a repo |

### 2.3 What the table means

- **Every working real-iPhone receiver has an Apple-issued identity somewhere**:
  a genuine MFi chip (LIVI, catplay hardware, xcertplay/DiPlay on Android),
  Apple-issued cert/key files (carplay-rs, ChairPlay, xcertplay local files),
  a remote MFi service, or a leaked identity (DiPlay). **Fact** from the
  READMEs.
- **No public project bypasses MFi for a stock iPhone.** The phone verifies the
  accessory certificate; a fake/absent identity fails. **Fact** (Apple Platform
  Security; project READMEs; absence of any contrary report).
- **Phone-side emulation is real and proven** (orangecar on a Jaguar), but it
  is a fake phone with its own dashboard — it does not give the owner's iPhone
  apps on the car screen. **Fact**.
- **View areas are not tied to Apple's plug-in.** They are a receiver-side
  declaration + feature negotiation + `updateViewArea`; DiPlay implements them.
  **Fact**.
- **The native UI is always Apple's** in a real session. The project
  reimplements the receiver/auth/transport, not the CarPlay UI. **Fact**.

### 2.4 Why the owner saw CarPlay on Windows/Mac/Linux against a real iPhone

This is expected and does **not** imply the NAC can run the same stack:

| Platform | What it likely was | Identity path | Why it works |
|---|---|---|---|
| **Mac** | Apple's **CarPlay Simulator** (Additional Tools for Xcode / Device Hub since Xcode 27) — "a Mac app that simulates a CarPlay environment and connects to iPhone, just like a car" (Apple CarPlay Developer Guide, 2026-10-13) | Apple's own tooling; mechanism not public | First-party developer tool, not a general receiver. It exposes standard/widescreen/portrait profiles (800×480, 1920×720, 900×1200) |
| **Mac/Linux** | LIVI, carplay-rs, CarCast | MFi chip, LIVI Link, Apple certs, or commercial identity | Accessory-side receiver with a real Apple identity |
| **Windows** | ChairPlay, CarCast, AirMirroring | User-supplied MFi files, commercial identity, or dongle | Same: a real Apple identity somewhere |

**Fact** for the simulator and the projects; **Inference** for which one the
owner used on each platform. The important point: a PC can be a head unit
**because it has an Apple-issued identity**, not because MFi was bypassed.

---

## 3. Can a newer Apple Communication plug-in be transplanted?

### 3.1 What "transplant" would actually mean

There is no `libCarPlayPlugin.so` in the NAC rootfs that could be replaced.
Our RE found:

- `libCarPlayAL.so.1.0.0` — Continental's application layer;
- `libcarplayapi.so.1.0.0` — HMI-facing wrapper;
- `libiap.so` — Conti iAP2 + MFi-coprocessor calls;
- `libNmeCarPlay.so` — Cinemo NME;
- `CarPlayApplication` + Qt/QML plugins + D-Bus services.

The Apple plug-in is **compiled into** the Tier-1 integration (source drop,
statically linked or built into the AL). No isolated Apple artifact with a
version string was identified. **Fact** (repo RE inventory; **Inference** that
it is statically integrated rather than a separable `.so`).

A transplant therefore means one of:

1. **Replace the whole `libCarPlayAL.so`** with a newer AL from another
   firmware/unit that already has R15+ view areas. This is a whole-component
   swap, not a plug-in swap.
2. **Rebuild the AL** against a newer Apple plug-in source. Requires Conti's AL
   source (not available) + an MFi licence + the Apple source.
3. **Binary-patch the existing AL** to construct view-area structures and call
   the plug-in's display-info API. Requires the plug-in to support the fields,
   the AL's internal structs/symbols, and a lot of ARMv7 reverse engineering.

### 3.2 Blockers, in order of strength

| Blocker | Why it blocks | Evidence | Label |
|---|---|---|---|
| **Licence** | Apple's plug-in is licensed source for current MFi licensees; personal, non-exclusive, non-transferable; source redistribution prohibited. An owner is not a licensee; taking it from another firmware is copyright infringement. | WWDC16; plug-in licence header; MFi FAQ | **Fact** |
| **No separable binary / no AL source** | The plug-in is integrated into Conti's AL. You cannot drop a new plug-in into an old AL without the AL's source/ABI and the integration glue. | Repo RE inventory; no isolated Apple artifact | **Fact/Inference** |
| **ABI / OS** | NAC is ARMv7 (i.MX6), glibc 2.18, Qt 5.5, old libstdc++; a current plug-in may assume newer C++/glibc/OpenSSL and a different platform HAL. | Repo RE; firmware inventory | **Fact** for the platform; **Inference** for the mismatch |
| **MFi chip binding** | The accessory certificate/key lives in Apple's authentication IC and is issued to the licensed manufacturer/product. The phone verifies it. A different stack must still drive that chip correctly. | Apple Platform Security; Conti `libiap.so` strings | **Fact** for MFi; **Inference** for "binding to the product" |
| **Certification / feature declaration** | Apple certifies the accessory and its feature set; a newer plug-in exposes features the unit was not certified for. The phone may accept the wire feature, but the product is out of certification. | MFi how-it-works; Apple's per-release integration model | **Inference** |
| **HMI / compositor** | View areas need the HMI to composite two layouts, animate the transition and map touch to the active rectangle. The NAC HMI has no such code path. | Repo RE; `libcarplayapi` only has local mirroring rects | **Fact** (no vocabulary); **Inference** for effort |
| **No public precedent** | No public report of transplanting a newer Apple plug-in into an older head unit; the only public "upgrades" are official OEM firmware updates or whole-head-unit retrofits. | Searches 2026-11-28; MIB2/MIB3 retrofit market is hardware replacement | **Fact** (absence) |

### 3.3 Does Apple's plug-in check the head unit's identity?

**No public evidence of a separate runtime "head-unit identity" check inside
the plug-in.** What is documented is:

- the **phone verifies the accessory** via the MFi certificate/challenge
  (Apple Platform Security);
- the plug-in is licensed and integrated per product, and Apple certifies the
  product (MFi how-it-works);
- the plug-in version determines which APIs/features the Tier-1 can use
  (WWDC19 R15; R18.1 security note).

So the binding is **commercial (licence/certification) + MFi (accessory
certificate) + architectural (source integration)**, not a documented
"unit-ID check". Apple could have undocumented checks; that is **unknown**. Do
not claim a transplant is technically impossible *only* because of an identity
check — it is blocked by the licence, the missing source, the ABI and the MFi
product binding. **Fact/Inference/Unknown** as labelled.

### 3.4 The one theoretical on-unit route

The NAC already contains an MFi coprocessor and `libiap.so` drives it. In
principle, a from-scratch receiver running on the NAC could reuse that chip for
authentication (as LIVI/xcertplay do with standard MFi chips). But:

- the chip model and I²C wiring on the NAC board are **unknown** (open RE step
  in `CARPLAY-FEASIBILITY-2026-11-27.md` §5);
- `libiap.so` is proprietary and undocumented; reusing it means reverse
  engineering its API or reimplementing the chip protocol;
- the chip is licensed to Conti/PSA for this product, not to the owner;
- no public attempt on a NAC.

**Inference, low probability.** It is the only route that could give a
from-scratch receiver on the NAC's own hardware a legitimate-ish identity, and
it is a research project, not a transplant.

---

## 4. Can an open-source receiver implement view areas/resizing itself?

**Yes — and this is the most important technical finding.**

### 4.1 The mechanism is receiver-side

1. The receiver declares one or more `viewAreas[]` per display in `/info`,
   each with `originXPixels`, `originYPixels`, `widthPixels`, `heightPixels`,
   optional `safeArea`, `viewAreaStatusBarEdge`,
   `viewAreaTransitionControl`, `viewAreaSupportsFocusTransfer`.
   **Fact** (WWDC19; ocbm; GeePlay; DiPlay).
2. The receiver negotiates the `viewAreas` feature at SETUP (the iPhone offers
   it; the receiver must accept/merge it). **Fact** (catplay issue #40;
   mib2q FINDINGS: "merge altScreen and viewAreas into the accepted features …
   iOS checks the displays against the features the receiver accepts").
3. The receiver selects an area at runtime with
   `updateViewArea {uuid, viewAreaIndex, animationDurationMillis,
   adjacentViewAreas}` on the event channel. The phone re-lays-out and
   re-encodes; the receiver keeps compositing the same stream. **Fact**
   (WWDC19; ocbm; GeePlay; mib2q).
4. iOS draws the **Always Available** resize control **inside its own UI** when
   ≥2 areas are declared. The receiver does not draw it. **Fact** (WWDC19);
   **Fact-ish** for the "Dock resize button" observation in ocbm.

**Not arbitrary:** the phone validates the declared geometry and feature set
(zero/absurd dimensions, the 9.44 MP H.264 pixel-area cap, feature acceptance
at SETUP), so a receiver can implement the documented/RE'd view-area and
safe-area features, but it cannot invent a new display feature the phone does
not know. **Fact** (ocbm/mib2q validation notes; catplay issue #40's
`enabledFeatures` merge).

### 4.2 What the projects actually do

- **DiPlay/xcertplay (Android):** declares view areas for dock position,
  split-screen and rotation; switches in-session via `showViewArea`; keeps
  touch mapping to the active rectangle. **Fact** (DiPlay code/docs; GeePlay
  VIEW_AREAS).
- **ChairPlay (Windows):** inherits DiPlay's AirPlay config, adds "per-view safe
  areas"; `display.width/height/fps` and physical mm/ppi; AltScreen cluster.
  **Fact** (ChairPlay SETUP).
- **LIVI:** main + cluster video, dock left/right/bottom, per-view safe areas;
  display-definition changes are restart-required, but view-area **selection**
  is in-session. **Fact** (LIVI README; mhi2 doc's code-level observation).
- **catplay:** as of issue #40 (2026-10-27), it forwards the car's displays but
  accepts **no** `viewAreas`; the iPhone then does not use them. A branch/issue
  #41 was opened to fix the typed `view_areas` field. **Fact** (issue #40/#41).
- **carplay-rs:** fixed desktop/embedded canvas; no documented view areas.
  **Fact** (README).

### 4.3 Display size and scale: what the projects do

They do **not** scale the video arbitrarily. They declare a canvas and let iOS
lay out:

- **ChairPlay:** `display.width/height` (default 1280×720), `display.fps`
  (30–60), physical mm or ppi. Its field notes: at ≥~1280×720 iOS draws @3x,
  below @2x; at 1920×1080 the home screen shows 5×3 icons instead of 4×2; on
  iOS 18.6 the physical size alone "changes nothing" at 100 vs 400 mm (but the
  mm ratio affects pixel shape). **Fact** (ChairPlay SETUP, tested iOS 18.6).
- **DiPlay:** declares pixel canvas, physical mm, fps, view/safe areas, status
  bar edge; uses a square canvas for rotation so both orientations are view
  areas of one stream. **Fact** (GeePlay; DiPlay docs).
- **LIVI:** main/cluster resolutions and safe areas; definition changes need a
  new `/info`/session. **Fact** (README; mhi2 doc).
- **catplay/dongles:** forward the **car's** display info; the car remains the
  receiver. **Fact** (mib2q FINDINGS; OMKE; issue #40).

This matches the Toyota note's conclusion: pixels are the canvas, mm are a
density hint (with iOS-version-dependent effects), and credible implementations
re-render at the declared geometry rather than scaling a fixed bitmap. **Fact**
for the model; **Inference** for the mm effect on a given iOS version (field
reports conflict: the 2026-09-20 dongle RE says mm changed the launcher grid;
ChairPlay's iOS 18.6 test says mm alone did nothing).

### 4.4 Is the phone-side UI still Apple's?

**Yes.** In a real session the iPhone renders CarPlay (SpringBoard/CarKit) and
streams H.264. The open-source project supplies the receiver, the display
geometry and the input; it does not reimplement the CarPlay UI. **Fact**
(WWDC16/19 model; every receiver project).

The "clone" part is the **receiver/auth/transport and the surrounding chrome**,
not the CarPlay UI. With a leaked identity (DiPlay), the UI is still Apple's but
the accessory is not licensed — that is the distinction to keep straight.

---

## 5. Practical NAC options

Assumptions: owner's unit is a NAC W4 (Continental), 1920×720 panel, shipped
stack clamps 1920-wide panels to 1200 px; no vehicle test; repo rules forbid
shipped-byte edits and require `installable=false`. Costs/timings are rough
engineering estimates, not quotes.

| Option | What it gives | Legality | Technical risk | Expected fidelity | Cost / effort | Native or clone? | Verdict |
|---|---|---|---|---|---|---|---|
| **(a) HMI-chrome fullscreen + display-profile shim** — declare 1920×720 + sane mm, draw a car-side fullscreen/exit control in HMI chrome, restart the CarPlay session on profile change | Full-panel CarPlay; better layout/density; car-drawn fullscreen control; no in-CarPlay expand button | Personal mod of own unit; no Apple code; firmware/warranty/Stellantis terms risk; repo rules mean a separate mod lane, not shipped-byte edits | **Medium-high**: AL may validate/reject 1920; compositor may be hard-coded to 1200; touch mapping; visible reconnect (seconds); HMI changes | **High** — native Apple CarPlay UI at 1920×720; fullscreen works; no Toyota-style in-video chevron | 1–3 weeks RE/integration + real-unit testing (estimate) | **Native CarPlay UI + car chrome** (closest to an OEM implementation) | **Realistic path.** Do this first |
| **(b) Replace the AL with an open-source receiver + MFi/dongle** — port LIVI/DiPlay/carplay-rs onto the NAC, or run it on a companion board | View areas, resizing, wireless (depending on build), modern protocol | GPL code is fine; **MFi identity is the issue**: need a genuine chip/cert or the NAC's chip (licensed to Conti/PSA); using a leaked identity is a red line | **Very high**: ARMv7/glibc 2.18/Qt 5.5; Rust/GStreamer; no MFi driver on the NAC; no video-input path into the Qt HMI; audio/CAN/input integration; result is the receiver's UI, not the NAC HMI | Native CarPlay video (Apple UI) in a third-party window/chrome; view areas possible; not the NAC HMI | Months; likely a separate SBC + display, not the NAC panel | **Native phone UI, clone receiver/chrome** | **No for the NAC itself.** Feasible as a separate bench/aux display |
| **(c) Transplant a newer licensed plug-in from another firmware/unit** | Potentially R15+ view areas, native button | **Not legal for an owner**: Apple source is licensed/non-transferable; source redistribution prohibited; taking it from another firmware is infringement | **Very high**: no separable binary; no Conti AL source; ABI/OS; MFi product binding; HMI/compositor; brick risk; no public precedent | Potentially native R15+ (unproven) | Very high / effectively impossible | Native if it worked | **No.** Do not attempt |
| **(d) U2W dongle in front** — Carlinkit 5.0/CPC200-2air, CatPlay-flashed Mini Ultra, etc. | Wireless CarPlay; the NAC sees a wired iPhone; no car software change | Buying a certified dongle is fine; CatPlay-flashed dongle is open firmware but still uses the dongle's MFi chip; NAC compatibility unverified | **Low**: plug in, pair, returnable; reconnect/latency quirks; some NAC reboot reports | **High** — native Apple CarPlay UI, wireless; same NAC canvas (1200×720); **no view areas / no expand button**; catplay currently rejects `viewAreas` | $40–100; minutes | **Native CarPlay UI; aftermarket accessory** | **Best for wireless only.** Not a view-area fix |
| **(e) Newer car / newer head unit / MFi-licensed aftermarket receiver on separate hardware** | True modern CarPlay (view areas, wireless, cluster) | Legal (buy a licensed product) | Low (product risk only) | Native, best | $ hundreds–thousands | Native/certified | The only way to get **true native view areas** |

### 5.1 Why (a) is the realistic path

- The blocker is the **AL's display model**, not the phone. The phone will
  happily render 1920×720 if the accessory declares it (subject to validation);
  the AL currently rewrites 1920 to 1200 (`0x4b0`) for `eEcranType` 4/5.
  **Fact** (repo decomp); **Inference** that changing it yields full-panel
  CarPlay.
- The missing native button is a **view-area feature**, not a resolution
  feature. A single 1920×720 view area gives fullscreen; it does not give the
  in-CarPlay expand control. **Fact** (WWDC19 model).
- A car-side fullscreen control is exactly what legacy OEMs do: the HMI draws
  the button, the accessory restarts the session with new display properties
  (or, if it supports view areas, sends `updateViewArea`). **Inference** from
  the BMW `carplay.ini` / Porsche profile practice and the WWDC19 model.
- The result is **native Apple CarPlay UI**, with the car's own chrome around
  it — the same architecture as a certified OEM, minus the R15 button.

### 5.2 Why (d) cannot give view areas

In a U2W dongle:

```
iPhone ──wireless──> dongle (RX toward phone, TX toward car) ──USB──> NAC
                                                              (AirPlay receiver,
                                                               declares /info)
```

The **NAC is the receiver for the wired session** and declares `/info`
(display, view areas, safe areas). The dongle must forward that to the iPhone
unchanged; if it invented a second view area, the NAC's compositor and touch
map would not know about it. Public dongle projects confirm the forwarding
model:

- mib2q FINDINGS: "The phone receives the car's dimensions, physical size,
  UUID, FPS, view areas, safe areas, initial URL … intact."
- OMKE: the dongle patch keeps the car's cluster display and forwards it; "the
  car asking to resize the view area" is **not** forwarded yet.
- catplay issue #40: the dongle forwards the car's second display but accepts
  no `viewAreas`; the iPhone then does not use them.

**Fact** for the forwarding; **Inference** that a dongle cannot add view areas
to a car that does not declare them. A dongle could declare a different canvas
to the iPhone and scale/re-encode to the NAC's canvas, but that yields a scaled
picture and a tiny in-video button, not a native full-panel layout. **Inference,
unproven on NAC.**

### 5.3 What "native" means in each row

- **(a)** Native Apple CarPlay UI; the NAC remains the licensed/certified
  accessory; only geometry/chrome is modded. Closest to "native" without Apple
  re-certification.
- **(b)** Native Apple CarPlay UI, but the receiver is a third-party
  reimplementation. If it uses the NAC's own MFi chip, it is still outside
  Conti/PSA's licence; if it uses a leaked identity, it is not legitimate.
- **(c)** Native/certified if it worked; it does not.
- **(d)** Native Apple CarPlay UI; the dongle is an aftermarket MFi accessory.
  The NAC remains the car-side receiver, so the UI is native and the accessory
  chain is legitimate (certified dongle) or open-firmware (CatPlay, still MFi
  chip).

---

## 6. Public evidence of adding view areas to older receivers / modern CarPlay on non-certified hardware

### 6.1 Older receiver + view areas

| Evidence | What it shows | Limits |
|---|---|---|
| **harman-f/mhi2_altscreen_carplay** (MHI2/MIB2 High, QNX; status 2026-10-21) | Patches the stock receiver's display info to add a **cluster** display with two `ViewArea`s + nested `SafeArea`s and an `updateViewArea` command; vehicle-observed | Cluster/AltScreen, not main-screen fullscreen; current public ZIP/physical button mapping not fully accepted; MHI2's stack already understands the view-area fields (inference). **Not NAC** |
| **DiPlay/xcertplay** (Android head units) | Full main-screen view areas: dock, split-screen, rotation; in-session `showViewArea`; real iPhones | They **replace** the receiver; they do not add view areas to an OEM stack. DiPlay uses a leaked identity |
| **ChairPlay** (Windows) | Same mechanism on a PC, with per-view safe areas and AltScreen | Requires user-supplied MFi files; not an OEM receiver |
| **BMW `carplay.ini` / Porsche profiles** | Change canvas/mm only; no view areas | Session-level geometry, not the expand button |
| **Toyota/Lexus/Ford 2022+** | Native window + in-CarPlay expand | Factory R15+ implementation; not a retrofit |

**Conclusion:** there is public evidence of adding view areas to an older
receiver **when the underlying stack already supports the view-area fields**
(MHI2 cluster patch) and of **replacing** an older receiver with an open one
that implements them (DiPlay). There is **no public evidence** of adding
main-screen view areas to a Continental NAC / PSA AL, or of a NAC getting the
Toyota-style button. **Fact** (absence) + **Inference**.

### 6.2 Modern CarPlay on non-certified hardware with a real iPhone

**Yes, but with an Apple-issued identity.** Examples:

- **ChairPlay** on Windows 11 with an iPhone 15 (iOS 18.6 / 27.2), user-supplied
  MFi files. **Fact** (README).
- **DiPlay** on BYD Android head units, wired/wireless, with the bundled
  Carlinkit-derived identity. **Fact** (README); **not legitimate**.
- **LIVI** on Linux/macOS/Android with an MFi coprocessor or LIVI Link.
  **Fact** (README).
- **CarCast** on Windows/macOS with a commercial receiver code base.
  **Fact** (README).
- **Apple CarPlay Simulator** on macOS with a real iPhone — first-party.
  **Fact** (Apple guide).

**No public evidence** of a real iPhone accepting a receiver with **no** Apple
identity at all, or of a NAC running a modern third-party receiver. **Fact**
(absence).

### 6.3 Claims to flag as unproven

- "A U2W dongle gives the NAC view areas / fullscreen button." **Unproven and
  architecturally unlikely** (§5.2).
- "CatPlay supports NAC W4." One contributor's compatibility table; iOS 26+
  only; no independent lab test. **Unproven** for the owner's car.
- "A newer Apple plug-in can be dropped into an older unit." No public report;
  blocked by licence/source/ABI. **Unproven/No.**
- "The NAC's MFi chip can be reused by an open receiver." No public attempt;
  chip model/wiring unknown. **Unproven.**
- "mm alone changes CarPlay density on every iOS version." Field reports
  conflict (2026-09-20 dongle RE vs ChairPlay iOS 18.6). **Unproven,
  iOS-dependent.**
- "The exact Toyota-style chevron appears in DiPlay." DiPlay documents
  view-area switching, not the glyph. **Unproven** (mechanism is the same).

---

## 7. Cheap checks that would change the verdict

These are static/read-only or single-variable runtime checks; no QEMU needed for
the first four.

1. **Strings check on every CarPlay artifact** (not just `libCarPlayAL.so`):
   `viewArea`, `initialViewArea`, `adjacentViewAreas`, `safeArea`,
   `displayPanels`, `updateViewArea`, `drawUIOutsideSafeArea`,
   `viewAreaTransitionControl`. If the Apple plug-in is statically linked and
   stripped, absence is not conclusive; presence would reopen the question.
   **Decisive for "does the plug-in even know the fields".**
2. **D-Bus introspection** of `com.contiautomotive.cedc` / `CE_CONF_DisplayProps`
   to name the six fields and confirm there is no array/view-area slot.
3. **Find the caller of `CarPlayApi::setMirroringWidth/Height/StartX/StartY`**
   in the shipped QML/Qt HMI. If the compositor rect is computed from the
   panel, a 1920 profile has a chance; if it is hard-coded per `eEcranType`, it
   does not.
4. **Read `eEcranType` telecoding** for the owner's VIN (4/5/"DS") and whether
   the 1200 override is unconditional.
5. **Real-unit capture** of `/info` during a normal session: record
   `displays[0]` exactly (pixels, mm, fps, features, uuid) and whether the
   iPhone ever offers `viewAreas`. If it does, the plug-in is R15-capable even
   if the AL does not use it.
6. **Single-variable profile test** (real unit, snapshot discipline): (a) mm
   only, (b) 1920×720 + BMW 292×109 mm, (c) 1280×720. Log decoded frame size,
   compositor rect and four-corner touch accuracy.
7. **Do not** write firmware/NAND/eMMC/SWL; keep `vehicle_tested=false` until
   step 6 is actually run on a car.

---

## 8. Sources (all fetched 2026-11-28 unless noted)

### Apple (primary)

- WWDC16 session 722, *Developing CarPlay Systems, Part 1*, 2016-06-12 —
  <https://developer.apple.com/videos/play/wwdc2016/722/> — "The communication
  plug-in is source code provided by Apple"; USB/IP/iAP2 model.
- WWDC16 session 723, *Developing CarPlay Systems, Part 2*, 2016-06-12 —
  <https://developer.apple.com/videos/play/wwdc2016/723/> — receiver components
  ("an instance of the CarPlay Communication Plug-in implementing the control
  protocol").
- WWDC19 session 252, *Advances in CarPlay Systems*, 2019-06-04 —
  <https://developer.apple.com/videos/play/wwdc2019/252/> — view areas, safe
  areas, multiple view areas, **Always Available button**, R15 requirement,
  transition timing.
- WWDC23 session 10150, *Optimize CarPlay for vehicle systems*, 2023-06-07 —
  <https://developer.apple.com/videos/play/wwdc2023/10150/> — dynamic screen
  resizing, windowed CarPlay, auto-inset, status-bar edge, corner masks.
- WWDC24 session 10111, *Meet the next generation of CarPlay architecture*,
  2024-06-10 — <https://developer.apple.com/videos/play/wwdc2024/10111> — the
  Communication plug-in as the main interface; MFi Program for documentation.
- Apple Platform Security, *Verifying accessories for Apple devices and
  services*, 2024-05-07 —
  <https://support.apple.com/guide/security/verifying-accessories-sec70a4f377d/web>
  — MFi certificate/challenge, authentication IC, MFi-SAP AES-128-CTR, ECDH
  Curve25519, 1024-bit RSA.
- Apple Support, *About the security content of AirPlay audio SDK 2.7.1,
  AirPlay video SDK 3.6.0.126, and CarPlay Communication Plug-in R18.1
  Updates*, 2025-04-29 — <https://support.apple.com/en-us/122403> — R18.1
  released to the MFi Program 2025-04-04; CVE-2025-24132/CVE-2025-30422.
- Apple MFi Program, *FAQs* — <https://mfi.apple.com/faqs> — CarPlay and iAP2
  are MFi technologies; "vehicles that support CarPlay over USB are part of the
  MFi Program"; royalties under NDA.
- Apple MFi Program, *How It Works* — <https://mfi.apple.com/en/how-it-works> —
  specifications, components, certification, badges.
- Apple, *CarPlay Developer Guide* (PDF), 2026-10-13 —
  <https://developer.apple.com/download/files/CarPlay-Developer-Guide.pdf> —
  CarPlay Simulator "simulates a CarPlay environment and connects to iPhone,
  just like a car"; widescreen 1920×720 and view/safe area table.
- Apple, *Using the CarPlay Simulator* —
  <https://developer.apple.com/documentation/carplay/using-the-carplay-simulator>
  — 800×480 default, 1920×720 recommended; simulator limits.
- Apple, *CarPlay* developer page — <https://developer.apple.com/carplay> —
  simulator, CarPlay Ultra.

### Apple plug-in licence evidence (public mirror — evidence only)

- `45clouds/WirelessCarPlay`, `source/AccessorySDK/Support/MFiServerPlatformLinux.c`
  — <https://github.com/45clouds/WirelessCarPlay/blob/master/source/AccessorySDK/Support/MFiServerPlatformLinux.c>
  — header "Package: Apple CarPlay Communication Plug-in. Version: 410.12";
  personal, non-exclusive MFi-licensee licence; source redistribution
  prohibited; binary redistribution with notice. **Unauthorised mirror; do not
  build from it.**

### Security research / update pipeline

- Oligo Security, *Pwn My Ride: Exploring the CarPlay Attack Surface*,
  2025-09-09 —
  <https://www.oligo.security/blog/pwn-my-ride-exploring-the-carplay-attack-surface>
  — CVE-2025-24132 in AirPlay SDK / CarPlay plug-in before R18.1; vendors slow
  to integrate; explains why old units stay old.

### Projects

- catplay — <https://github.com/catplay-labs/catplay> — created 2026-07-03;
  README (from-scratch, no SDK, MFi chip required, NAC W4 row, iOS 26+ only);
  issue #40, 2026-10-27 (iPhone offers `viewAreas`, dongle accepts none);
  issue #24, 2026-09-21/2026-11-22 (software `certificate.p7b` + `identity.pk8`
  path).
- LIVI — <https://github.com/f-io/LIVI> — created 2025-05-02; README (accessory
  side, wired/wireless, MFi coprocessor or LIVI Link, main+cluster, dock).
- carplay-rs — <https://github.com/vieiraricardo/carplay-rs> — created
  2026-11-08; 4 commits, 0 stars; README (certs/chip/remote MFi required;
  wireless not validated).
- orangecar — <https://github.com/sbuysse/orangecar> — created 2026-10-10;
  phone side, wired, no MFi, Jaguar F-PACE.
- xcertplay — <https://github.com/shilapi/xcertplay> — created 2026-09-12;
  Android receiver; MFi chip/CH341/local certs/remote MFi; dynamic resizing.
- DiPlay — <https://github.com/shihabal3amri/DiPlay> — created 2026-09-24;
  v0.2.22; README (bundled Carlinkit-derived identity; view areas/dock/split/
  rotation); code excerpt (`showViewArea`, `viewAreas`, `sidePanel`).
- ChairPlay — <https://github.com/NumberOneBot/ChairPlay> — created
  2026-10-21; README + `docs/SETUP.md` (user-supplied MFi files; display
  width/height/fps/mm; per-view safe areas; AltScreen; view areas from DiPlay).
- CarCast — <https://github.com/rPlayAI/carcast-public> — created 2026-10-06;
  README (closed source; Windows/macOS/iOS/Android; multiple displays, cluster,
  Ultra; OEM licensing).
- AirMirroring — <https://airmirror.app/carplay-for-windows> — page updated
  2026-11-05; Windows Store receiver, wired/wireless.
- node-CarPlay — <https://github.com/rhysmorgan134/node-CarPlay> — created
  2021-07-30; README (Autokit/CCPA dongle; wired-to-wireless dongles will not
  work).
- react-carplay — <https://github.com/rhysmorgan134/react-carplay> — created
  2021-08-04; UI around node-carplay.
- OpenXPlay-Relay — <https://github.com/OpenXPlay/OpenXPlay-Relay> — receiver
  relay to head unit via browser/Carlink app; no Apple identity; user supplies.
- mib2q `cp-wireless-to-usb-proxy` design —
  <https://github.com/luka-dev/mib2q-carplay-rgi/blob/main/docs/wireless-carplay/WIFI_AND_DISCOVERY.md>
  — 2026-10-13/14; L2 bridge; no released code; unproven.
- mib2q dongle FINDINGS —
  <https://github.com/kamgurgul/mib2q-carplay/blob/master/dongle/hw301/FINDINGS.md>
  — view areas/safe areas forwarded intact; `enabledFeatures` merge needed.
- OMKE, *wireless-carplay-virtual-cockpit* —
  <https://github.com/OMKE/wireless-carplay-virtual-cockpit> — 2026-10-19;
  dongle patch for Audi VC; car→phone view-area commands not forwarded yet.
- harman-f, *mhi2_altscreen_carplay* — <https://github.com/harman-f/mhi2_altscreen_carplay/blob/main/docs/architecture/NAVIGATION_COMPOSITION_AND_SAFEAREA.md>
  — MHI2 cluster view areas + `updateViewArea`; status 2026-10-21.
- lllhys/GeePlay, `docs/VIEW_AREAS.md` —
  <https://github.com/lllhys/GeePlay/blob/geely/main/docs/VIEW_AREAS.md> —
  DiPlay view-area mechanics; Apple simulator two-view-area claim; command keys.
- lvalen91/ocbm, `docs/carplay/04_CAPABILITIES_AND_CONFIG.md` —
  <https://github.com/lvalen91/ocbm/blob/main/docs/carplay/04_CAPABILITIES_AND_CONFIG.md>
  — view-area config, "Dock resize button", 2026-09-05/2026-10-19 notes.

### Local (this repo)

- `notes/CARPLAY-FEASIBILITY-2026-11-27.md` — g_ffs/NCM, Conti iAP2/MFi strings,
  7SD/7HD, no wireless, phone-harness design.
- `notes/carplay-toyota-fullscreen-2026-11-28.md` — WWDC19/Toyota, `0x4b0`
  clamp, display-profile matrix, static next checks.
- `notes/carplay-research-2026-11-28.md` — public project table, dongle class,
  legal boundaries, U2W field reports.
- `notes/carplay-wireless-enablement-2026-11-28.md` / `carplay-wireless-runbook.md`
  — DIPO/Wi-Fi gate state (for the wireless question).

---

## 9. Fact / inference ledger

| # | Claim | Label |
|---|---|---|
| 1 | CarPlay is phone-rendered; the car declares display geometry and receives H.264/AirPlay | **Fact** (WWDC16/19) |
| 2 | The CarPlay Communication plug-in is **source code** provided by Apple to MFi licensees | **Fact** (WWDC16; licence header) |
| 3 | The plug-in licence is personal, non-exclusive, tied to a current MFi licensee, and forbids source redistribution | **Fact** (licence header) |
| 4 | The head-unit stack (Conti AL, Cinemo NME, PSA HMI) is proprietary | **Fact** (repo RE; no open-source release) |
| 5 | View areas + the Always Available button require the R15+ plug-in APIs for **licensed** stacks | **Fact** (WWDC19) |
| 6 | View areas are a receiver-declared/feature-negotiated mechanism, not an Apple-plug-in-only binary feature | **Fact** (DiPlay implementation; catplay issue #40) |
| 7 | DiPlay/xcertplay implement main-screen view areas and in-session switching | **Fact** (DiPlay code/docs; GeePlay; ocbm) |
| 8 | catplay did not accept `viewAreas` as of 2026-10-27 | **Fact** (issue #40) |
| 9 | A U2W dongle forwards the car's `/info`; the car remains the AirPlay receiver | **Fact** (mib2q FINDINGS; OMKE; issue #40) |
| 10 | A dongle cannot add view areas to a car that does not declare them | **Inference** (architectural; unproven on NAC) |
| 11 | The NAC AL has no view-area vocabulary and clamps 1920 to 1200 px | **Fact** (repo decomp) |
| 12 | The NAC's Apple plug-in is pre-R15 / cannot do view areas | **Inference**, high confidence (AL schema + era); plug-in version not isolated |
| 13 | A newer Apple plug-in cannot be transplanted by an owner | **Fact/Inference** (licence, no source, ABI, MFi; no public precedent) |
| 14 | Apple's plug-in does a separate runtime head-unit identity check | **Unknown/No public evidence**; the binding is licence + MFi + integration |
| 15 | Fullscreen 1920×720 is reachable by changing display props + restarting the session | **Inference** (same mechanism as BMW `carplay.ini`; unproven on NAC) |
| 16 | HMI-chrome fullscreen + display profiles is the realistic on-unit path | **Inference** (strong; this note's verdict) |
| 17 | A U2W dongle gives wireless but not view areas on the NAC | **Inference** (strong; architecture + catplay evidence) |
| 18 | Any of this has been tested on the owner's NAC | **No** (`vehicle_tested=false`, `installable=false`) |
| 19 | A real iPhone accepts a receiver with no Apple identity at all | **No public evidence**; all working projects use a chip/cert/leaked identity |
| 20 | The owner saw CarPlay on Windows/Mac/Linux against a real iPhone | **Fact** for the possibility (ChairPlay/CarCast/LIVI/Apple Simulator); **Inference** for which tool |

---

## 10. Recommendation

1. **Do not pursue a plug-in transplant.** It is blocked by Apple's licence, the
   absence of a separable plug-in/AL source, the ARMv7/glibc/Qt ABI and the MFi
   product binding. There is no public precedent, and the legal exposure is
   real. **Fact/Inference.**
2. **Do pursue the display-profile shim first.** Change the declared canvas to
   1920×720 with a sensible physical size, keep the HMI chrome, and add a
   car-side fullscreen/exit control that restarts the CarPlay session (or, if
   the plug-in turns out to support it, sends `updateViewArea`). This gives
   native CarPlay at the full panel without touching Apple code. **Inference;
   test one variable at a time.**
3. **Accept that the native in-CarPlay expand button is out of reach on this
   stack.** It needs ≥2 view areas and R15+; the NAC AL cannot express them.
   The car-side button is the honest substitute. **Fact/Inference.**
4. **If wireless is wanted, use a U2W dongle** (returnable Carlinkit 5.0, or a
   CatPlay-flashed Mini Ultra if the owner accepts beta firmware). It does not
   add view areas; it adds wireless. **Inference; bench-test first.**
5. **If true native view areas are non-negotiable, the answer is a newer
   licensed head unit or an MFi-licensed aftermarket receiver on separate
   hardware** (LIVI/CarCast-class). The NAC is not the right substrate.
   **Inference.**
6. **Keep the repo honest:** this note is research, not an install path.
   `vehicle_tested=false`, `installable=false`; no Apple code, no leaked
   identity, no shipped-byte edits.

---

*Reviewed-by: pending owner review. This note closes the "newer stack
transplant" sub-question of T-CARPLAY-4; it supersedes nothing and refines
`CARPLAY-FEASIBILITY-2026-11-27.md`, `carplay-research-2026-11-28.md` and
`carplay-toyota-fullscreen-2026-11-28.md`.*
