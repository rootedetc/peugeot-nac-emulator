# CarPlay research — public projects, NAC constraints, and the honest options

**Date:** 2026-11-28 · **Status:** research note, no code change, no QEMU run
**Scope:** owner goals 4 (widescreen), 5 (wireless), 7 (newer/better CarPlay) on a
Peugeot NAC Wave 4 (i.MX6, Qt 5.5, shipped wired CarPlay receiver).
**Inputs:** `notes/CARPLAY-FEASIBILITY-2026-11-27.md` (our static RE of the
shipped stack), `notes/UPSTREAM-WATCH-2026-11-27.md` §5, and the public sources
cited at the end (all fetched 2026-11-28).
**Honesty:** `vehicle_tested=false`, `installable=false`. Everything about the
NAC below is static RE or an inference from public protocol work; nothing was
run against a real iPhone, and no dongle was purchased or tested for this note.

**Claim labels used throughout**

- **Fact** — directly supported by a cited source or by our own static RE.
- **Inference** — follows from the facts but is not directly demonstrated.
- **Unproven** — a public claim or a plausible design with no end-to-end evidence
  (especially: no evidence on a NAC).

---

## 0. Bottom line first

1. **The shipped NAC stack can almost certainly do wired CarPlay with a real
   iPhone** — it contains the accessory side (iAP2 + MFi-backed authentication +
   NCM + H.264/audio), and that is the normal, licensed path. The first thing to
   fix if it does not work is the cable and the correct USB-A data port, not the
   firmware. **Fact** for the stack contents; **field report** for cable/port
   failures.
2. **Wireless: the firmware does contain a Cinemo NME AirPlay receiver and a Wi-Fi stack; the earlier “no wireless machinery” claim was wrong.** `libNmeCarPlay.so` has `AirPlayReceiverServer`, Bonjour registration, a Wi-Fi transport, H.264 and `GetIAPWifiUrl`; the rootfs also ships `usr/sbin/wifimgr`, `wifi.service`, `libAfwWifiFrameworkService.so`, and CSR/SDIO modules (`unifi_sdio`, `csr_sdio_mmc`, `sdio_uif_csr`, `hydra_*`). `/etc/airplay.conf` is referenced but absent from the read-only tree (likely generated at runtime). Whether the unit’s Wi-Fi hardware is present/enabled, whether `CarPlayApplication` starts the AirPlay receiver, and what telecoding/settings gate wireless CarPlay are **unproven** and are now a dedicated investigation lane. The WWDC17 BT-discovery + Wi-Fi-5GHz transport requirement still stands; the question is whether the NAC has the radio and the config, not whether the code exists.
3. **The only low-risk way to get wireless/modern CarPlay in front of the NAC is
   a “U2W” dongle** (wired-CarPlay-to-wireless, e.g. Carlinkit 5.0 / CPC200-2air,
   or a CatPlay-flashed Carlinkit Mini Ultra). It emulates the iPhone to the NAC
   and is a wireless accessory to the real iPhone, with its own MFi chip. The
   NAC sees an ordinary wired CarPlay phone. **Inference** from how U2W dongles
   work + catplay’s NAC W4 compatibility row; **one contributor’s table, not
   independently verified**.
4. **“CarPlay has been cracked” is half true and half misleading.** The
   *phone side* has been reimplemented without Apple keys (orangecar), because
   the phone does not authenticate itself — it verifies the accessory. The
   *accessory side* has been reimplemented (LIVI, catplay, carplay-rs,
   xcertplay), but every working real-iPhone receiver either uses a genuine MFi
   coprocessor or reuses a leaked dongle identity (DiPlay). **No public project
   bypasses MFi for a real iPhone as the source.** That is the line that matters
   for the NAC.
5. **“Newer CarPlay by patching the NAC” is not achievable.** The receiver side
   is a licensed vendor delivery tied to the MFi chip and the fixed 7SD/7HD
   display types; there is no public plug-in, image, or payload to install, and a
   reimplemented stack would still need an MFi identity and a port to ARMv7/Qt
   5.5. CarPlay Ultra is wireless-only, automaker-integrated, and has no public
   real-phone implementation. **Fact** for the licensing/hardware constraints;
   **Inference** for the port difficulty. Note the nuance: standard CarPlay is
   phone-rendered, so some new **UI** features can appear on the NAC after an
   iPhone update; features that need head-unit capabilities cannot.
6. **A Linux phone-side harness is worth building for evidence, not as the
   owner’s CarPlay solution.** It can exercise the NAC’s receive path and prove
   the shipped stack works without Apple keys, because the NAC is the
   authenticating accessory. It cannot put the owner’s iPhone apps on the NAC
   screen. **Inference**, with a proven analogue on a Jaguar F-PACE (orangecar).

**Recommendation in one line:** prove wired CarPlay with a known-good Apple
cable; if the owner wants wireless, buy a returnable Carlinkit 5.0 (or a
CatPlay-flashed Ingenic Mini Ultra if he wants open firmware) and test it on the
bench; do not patch the NAC, do not chase Ultra/widescreen, and treat the
phone-side harness as engineering evidence only.

---

## 1. Public CarPlay projects — what side, what transport, what is actually proven

### 1.1 The key architectural fact

CarPlay has two sides:

- **Phone side (transmitter):** enumerates as an iPhone, speaks iAP2, brings up
  the NCM link, discovers the head unit, and sends H.264 video + audio + receives
  touch/HID. This side does **not** need an MFi chip: the phone is the verifier,
  not the authenticated accessory.
- **Accessory/head-unit side (receiver):** presents the CarPlay accessory,
  performs iAP2 identification and **MFi authentication** (certificate +
  challenge/response), provides the display/audio/HID, and receives the AirPlay
  stream. This side needs an Apple MFi coprocessor (or an Apple-issued
  certificate/identity) to satisfy a real iPhone.

That split explains almost every project below.

### 1.2 Project table

| Project (source date) | Side implemented | Transport | MFi / Apple plug-in | What is reverse-engineered | What is proven | NAC relevance |
|---|---|---|---|---|---|---|
| [catplay-labs/catplay](https://github.com/catplay-labs/catplay) — created 2026-07-03, pushed 2026-11-28 | **Dual-role** (transmitter + receiver), from scratch in Rust | USB **and** Wi-Fi/Bluetooth | **Requires a genuine Apple MFi chip**; README says so explicitly; ships its own Yocto firmware for U2W dongles | AirPlay, HomeKit, MFi, iAP2, H.264, dongle firmware, embedded-Linux glue | Runs as “Carplay2Air” firmware on Carlinkit Mini Ultra / Wooboobox / EKIY hardware; README compatibility table lists **Peugeot 208 II (2023), Continental NAC W4, “Yes*”**, with the asterisk “compatibility might be limited to Ingenic port”; only iOS 26+ tested; known reconnect/iOS-bug limitations | **Strongest public signal** that a modern dongle can sit in front of a NAC W4; not a stack update, and the NAC row is one contributor’s report (PR #43, 2026-11-02), not a lab test |
| [f-io/LIVI](https://github.com/f-io/LIVI) — created 2025-05-02, pushed 2026-11-28 | **Accessory/head unit** (receiver), Rust + Slint | Wired USB **and** wireless (BT + own Wi-Fi AP) | **Requires an MFi coprocessor on I²C, or a “LIVI Link” dongle** that provides MFi over the network; README: the chip “cannot be emulated” and LIVI “neither ships nor bypasses” it | Apple accessory protocol, AirPlay, iAP2, MFi I²C protocol, H.264/HEVC, zero-copy GStreamer, cluster/HUD | Runs on Linux/macOS/Android; native CarPlay only with MFi hardware; carlinkit-dongle mode works without MFi; no NAC port or NAC test | Best reference for what a modern **receiver** looks like; not installable on the NAC (ARMv7/Qt 5.5, closed firmware, no MFi driver work done) |
| [vieiraricardo/carplay-rs](https://github.com/vieiraricardo/carplay-rs) — created 2026-11-08 | Receiver stack **plus** `--simulate-iphone` self-test | USB/NCM/USBMUX/iAP2 and wireless 5 GHz + BT/mDNS/AirPlay | **Requires Apple MFi certs/keys (`identity.pk8`, `certificate.p7b`) or a hardware chip**; README says credentials are not included | iAP2 link layer, MFi over iAP2, AirPlay pair-setup/verify, SRP, H.264/HEVC, NTH16/NDP16, usbmux 62078, `com.apple.carkit.service` | Self-test/desktop demo only; 0 stars, single author; wireless “not validated end-to-end with a real device”; useful as a protocol reference, not as a proven product | Good source for the **phone-side harness** shape; unproven against any real head unit |
| [sbuysse/orangecar](https://github.com/sbuysse/orangecar) — created 2026-10-10 | **Phone/transmitter side** (pretends to be an iPhone) | **Wired USB only** (USB-C OTG, role switch) | **No MFi chip, no jailbreak**; explicitly accepts the car’s certificate blindly | USB role switch, iAP2, CDC-NCM, IPv6 link-local, mDNS, RTSP/AirPlay, H.264, audio, HID touch/keys; byte-level `docs/protocol.md` | **End-to-end in a production car** (Jaguar F-PACE, InControl Touch Pro, 1200×512) for daily driving; dashboard/nav/music/OBD on the car screen | **Best harness candidate**: proves the phone side can drive a real accessory stack without Apple keys; not tested on NAC; gives a protocol checklist for what the NAC must accept |
| [shilapi/xcertplay](https://github.com/shilapi/xcertplay) — created 2026-09-12, pushed 2026-11-21 | **Accessory/head unit** for Android/AAOS | Wired + wireless | MFi via onboard I²C, CH341 I²C bridge, **local cert/key files**, or Remote MFi/BAA; README documents all four | CarPlay receiver stack, dynamic resize, main/cluster displays, H.264/H.265, wired/wireless | Reported working on Android head units; “CarPlay Ultra triggering” is explicitly untested/incomplete; not a NAC solution | Shows the **remote-MFi/BAA pattern** (a receiver can get signatures from another device); not usable on the NAC without porting |
| [shihabal3amri/DiPlay](https://github.com/shihabal3amri/DiPlay) — created 2026-09-24, pushed 2026-11-27 | **Accessory/head unit** for BYD Android | Wired + wireless | **No MFi chip.** README: the APK “bundles an experimental accessory identity recovered from public Carlinkit firmware, not a newly provisioned MFi identity”; private key is extractable | Android CarPlay receiver, local authentication, HUD/nav integration | 14k+ stars, public preview, BYD-focused; explicitly “not an Apple-certified product”; acceptance after iOS updates unresolved | **Legal/ethical red line** for this repo: do not reuse or derive that identity. Also proof that a closed head unit can be given CarPlay post-hoc — with borrowed credentials |
| [rhysmorgan134/node-CarPlay](https://github.com/rhysmorgan134/node-CarPlay) — created 2021-07-30, pushed 2025-06-08 | **Host-side dongle driver**, not a CarPlay stack | USB (libusb or WebUSB) | The **dongle** contains the MFi chip and runs the CarPlay session; the library only drives it | Dongle USB protocol, H.264/PCM demux, touch/key forwarding | Used with Carlinkit **Autokit/CCPA** dongles (CPC200-Autokit/CCPA); README warns “wired-to-wireless” dongles will **not** work with it | Wrong dongle class for the NAC; useful only as evidence that the dongle does the licensed work |
| [rhysmorgan134/react-carplay](https://github.com/rhysmorgan134/react-carplay) — created 2021-08-04, pushed 2026-01-14 | UI/application around `node-carplay` | USB dongle | Same: dongle-side MFi | UI, CANbus camera trigger, PiMost audio, key bindings | Mature Pi/AppImage app for Autokit dongles; not a CarPlay implementation | Not applicable to a device-only NAC USB port |
| [ludwig-v/wireless-carplay-dongle-reverse-engineering](https://github.com/ludwig-v/wireless-carplay-dongle-reverse-engineering) — created 2020-10-03, pushed 2026-07-23 | **Dongle hardware/firmware RE** | USB + Wi-Fi/BT dongle hardware | The dongle has the MFi chip; the repo documents unlocking/repacking firmware | i.MX6UL hardware, flash layout, firmware unpack/repack, root, custom firmware, activation | Root/custom firmware documented across Carlinkit/CPlay2Air 1.0–5.0 generations (per-device results vary); activation is still controlled by Carlinkit (`/etc/uuid_sign`); “save your original flash” | The hardware/documentation base catplay builds on; a path to a modern dongle, not to a NAC stack update |
| [amineross/showcase](https://github.com/amineross/showcase) — created 2026-05-03, pushed 2026-11-10 | **Wireless CarPlay receiver on a jailbroken iPad/iPhone** | BT + Wi-Fi hotspot | Uses the Apple device’s **own** identity/BAA; no separate MFi chip | BT discovery, iAP2, BAA authentication, Wi-Fi handoff, EAP, AirPlay pair-setup/verify, screen stream | Tested on iPad Air 1 (iOS 12.5.8, checkra1n) and iPhone 7 (iOS 15.8.4, Dopamine rootless); beta notes mention iOS 27 | Explains “CarPlay on iPad”: it is a jailbroken Apple device acting as a receiver with Apple’s own credentials — **not transferable** to a NAC |
| [marcraft2/tesla-carplay](https://github.com/marcraft2/tesla-carplay) + Carlinkit T2C | **Browser workaround** for Tesla | USB power + dongle’s Wi-Fi + Tesla browser | Commercial MFi dongle (T2C) does CarPlay; Tesla only displays a web page | H.264-in-browser, dongle web server | Field reports of working CarPlay in the Tesla browser, with known cropping/drop-out quirks (2026 Tesla updates) | Not transferable: the NAC has no browser and no CarPlay Wi-Fi/AP |
| Tesla “native CarPlay” demo (Gapiński/Wilczyński, Oct 2026) | **Modified Tesla environment** | Native window on the car display | Not disclosed; runs in a modified/exploited Tesla environment | Tesla infotainment integration | Demo only; **no public release**, AMD Ryzen cars only, no install path for owners | Not a public stack; irrelevant to NAC except as a reminder that “native” demos are not products |

### 1.3 The “CarPlay on Linux / Tesla / iPad” trio, decoded

- **Linux:** LIVI and carplay-rs are real accessory-side implementations, but
  both require a genuine MFi coprocessor (or Apple certs) for a real iPhone.
  LIVI falls back to a CarLinkit dongle or Android Auto; carplay-rs is a
  reference/self-test. **Fact** (READMEs).
- **Tesla:** the shipping workaround is a **commercial MFi dongle** (Carlinkit
  T2C) that renders CarPlay and serves it to Tesla’s browser; the “native” October
  2026 demo is a modified car environment with no public release. Neither is a
  free-standing CarPlay stack the NAC could adopt. **Fact** for the dongle path;
  **Unproven** for the native demo’s authentication mechanism.
- **iPad:** Showcase is a jailbroken iPad/iPhone used as a **wireless receiver**.
  It works because the device already has Apple’s own identity and BAA path.
  It is not “CarPlay cracked on arbitrary hardware”; it is Apple hardware
  pretending to be a car. **Fact** (README).
- **“CarPlay-proxy”:** no maintained open-source project by that exact name was
  found on GitHub on 2026-11-28 (search returned only unrelated repos). The name
  is used for closed-source middleware in some head-unit scenes, and for the
  **`cp-wireless-to-usb-proxy`** *design* referenced by the MHI2Q CarPlay project:
  a Radxa-class board that is a wireless accessory to the iPhone and a USB-gadget
  “phone” to the head unit, bridging at L2 and relaying the MFi challenge to the
  head unit’s own coprocessor. That design is **Unproven** publicly and has no
  released code we could find; it is the closest thing to a “CarPlay proxy”.
  **Fact** for the absence of a maintained repo; **Unproven** for the design.

### 1.4 What “cracked” actually means

- **Phone-side emulation without Apple keys is real and proven** (orangecar on a
  Jaguar). It produces a fake iPhone, not CarPlay for a real iPhone. **Fact.**
- **Accessory-side emulation without Apple hardware is not proven for a real
  iPhone.** The working projects either use a genuine MFi chip (LIVI, catplay,
  xcertplay), Apple certs (carplay-rs, xcertplay local certs), a remote-MFi/BAA
  service, or a leaked identity (DiPlay). **Fact** from the projects’ own READMEs.
- **No public project has bypassed MFi authentication for a stock iPhone.** The
  DiPlay identity is reuse, not a bypass; it is also legally exposed and
  fragile across iOS updates. **Inference** from the READMEs and the absence of
  any contrary report.

---

## 2. The NAC side — what must be on the other end of the USB cable

### 2.1 What the shipped stack contains (recap, with our evidence)

From `notes/CARPLAY-FEASIBILITY-2026-11-27.md` (static RE of
`rootfs-sd.img`; SHA-256s in that note):

| Finding | Evidence | Consequence |
|---|---|---|
| Wired CarPlay is a **USB gadget** (`g_ffs` + NCM), not a host-side stack | `/etc/modprobe.d/carplay_ncm.conf` sets `g_ffs` host/dev MACs; `/usr/bin/carplay_ncm.sh` finds the interface by MAC | The **NAC is the USB device**; the peer must be the USB host |
| iAP2 authentication is **coprocessor-backed** | `libiap.so` (“Conti IAP2”) strings: `RequestAuthentication expect serial number`, `iAP authentication serial number packet sent`, `iAP retrieved certificate serial number`, `no coprocesor serial requested in control session version 1` | The NAC can authenticate to a real iPhone; a phone-side harness does **not** need to authenticate itself |
| Screen types are fixed **7SD/7HD** | `libCarPlayAL.so`: `CCarPlayScreenType::identifyDisplayType()`, “Screen type is 7HD by default”, “Screen type is 7SD by default”, “The display is unknown and set by default 7SD screen type” | No widescreen/ultra/cluster layout type exists to enable |
| **No wireless-CarPlay machinery** | `CCarPlayBluetoothManager` exists, but no Bonjour pairing / AirPlay wireless tunnel strings in any CarPlay artifact | Wireless cannot be switched on in firmware |
| Efficiency hooks exist | `setAudioLatencyList()` (`CE_CONF_AudioLatency`), `ovip-sys-framerate-reduction.sh aap-hd begin/end`, four cgroup boost profiles | Bounded, reversible efficiency work only |

**Caveat:** these are static strings and configuration, not a runtime trace.
The exact USB descriptors the NAC’s `CarPlayApplication` installs at runtime
were not dumped for this note. **Fact** for the files/strings; **Inference** for
the runtime descriptor shape.

### 2.2 The wired CarPlay sequence, from the phone side

The best public byte-level description is orangecar’s
[`docs/protocol.md`](https://github.com/sbuysse/orangecar/blob/main/docs/protocol.md)
(measured on a Jaguar F-PACE, 2026-10). The short version:

1. **USB device phase.** The phone-side board enumerates as an Apple iPhone
   (`idVendor 0x05AC`, `idProduct 0x12A8`, four configurations: PTP, iPod USB +
   HID, PTP + Apple USB Multiplexor, PTP + Apple USB Ethernet). The car reads the
   descriptors and selects configuration 2.
2. **Role switch.** The car sends Apple vendor request `0x51` (“become host”);
   the board flips its USB-C port to host and the **car’s head unit re-enumerates
   as a USB device** (example: `8086:9999`).
3. **iAP2.** On the head unit’s vendor interface (`FF/F0/00`): detect
   (`FF 55 02 00 EE 10`), link setup (SYN/ACK), `0x1D00` identification,
   `0xAA00` request certificate, `0xAA02` challenge, `0xAA03` response,
   `0xAA05` authentication succeeded. The phone side can **accept the
   certificate blindly** if it has no MFi chip — the accessory is the one being
   authenticated.
4. **NCM + IPv6.** CDC-NCM comes up; the car gets an IPv6 link-local address;
   mDNS `_carplay-ctrl._tcp`; the phone connects to the head unit’s AirPlay
   receiver on TCP 7000.
5. **AirPlay session.** `SETUP /setup`, `GET /info` (displays, HID devices,
   audio formats), event channel, `RECORD`, `POST /command` for mode changes,
   `SETUP {type 110 screen}` → H.264 (AES-128-CTR), `SETUP {type 100 audio}` →
   RTP PCM, `/feedback` and keepalives, HID touch/key reports back to the phone.

For the NAC the direction is the same: **the iPhone is the host and the
initiator; the NAC is the device/accessory.** The NAC’s `CarPlayApplication`
brings up the gadget, iAP2, NCM, and the AirPlay receiver; the phone sends the
UI.

### 2.3 The minimum peer that makes the NAC open a session

**Fact** (from the sequence above) — the peer must be a USB host that can:

1. Enumerate the NAC’s gadget and select the CarPlay configuration (the NAC’s
   descriptors are vendor-defined; a generic USB host that only does NCM will
   not do).
2. Speak **iAP2** on the vendor interface: link setup, identification, and the
   authentication exchange. It must at least tolerate the NAC’s certificate and
   challenge; it does not need its own MFi identity.
3. Bring up **CDC-NCM**, IPv6 link-local, and mDNS.
4. Act as the **AirPlay sender**: RTSP `SETUP`/`RECORD`, H.264 video at the
   display’s resolution, audio streams, HID touch/key reports, keepalives.
5. Supply **VBUS** and enough current (the NAC port expects a powered host).

**Inference:** a normal iPhone does all of this in firmware; a Linux board can
do it (orangecar proves the pattern), but it must also present an iPhone-like
USB identity and iAP2 identification that the NAC’s Conti stack accepts. The NAC
may be stricter than the Jaguar about descriptor details, iAP2 feature bits, or
the phone’s identification strings; that is the main unknown.

**On the “Apple Communication plug-in”:** our static inventory shows Conti’s AL
layer, `libcarplayapi.so`, and `libiap.so`; it is consistent with a licensed
Apple CarPlay delivery underneath, but we did not isolate a specific Apple
binary. Treat “Apple plug-in” as the licensing model, not as a file we have
proven is present. **Inference.**

### 2.4 Can a Linux host/phone-side harness do it without Apple keys?

**Yes, in principle — and this is the one genuinely encouraging result.**
Because the NAC is the authenticating accessory, the harness is the *verifier*.
It can accept the NAC’s certificate without validating Apple’s signature, exactly
as orangecar does. No Apple certificate, private key, or MFi chip is needed on
the harness side. **Fact** for the protocol direction; **Inference** for NAC
acceptance; **Unproven** end-to-end on a NAC.

What the harness proves:

- the shipped `CarPlayApplication`/`CarPlayQtService` can be driven through a
  complete iAP2 + NCM + AirPlay session;
- the NAC’s display/audio/touch path works with a non-Apple source;
- latency/throughput numbers for the receive path.

What it does **not** prove or provide:

- the owner’s iPhone apps on the NAC screen (the harness is a fake phone with
  its own dashboard, like orangecar);
- wireless CarPlay;
- any permission to use Apple’s CarPlay marks or a real iPhone session.

**Practical caveat:** orangecar needed a patched `cdc_ncm` kernel module and a
specific USB-C OTG port on an Orange Pi 5 Plus. A NAC harness would need the
same kind of USB host board, a stable 5 V supply, and a lot of protocol
iteration. It is a research instrument, not a product.

### 2.5 Can a commercial wireless dongle sit in front of the NAC?

**Yes — that is the intended product category, with caveats.**

- The right class is a **“U2W” dongle**: it converts an existing **wired CarPlay**
  head unit to wireless. Carlinkit’s 5.0 / CPC200-2air is the common example; the
  listing explicitly requires “factory wired CarPlay” and says it cannot add
  CarPlay to a car without it. **Fact** (Amazon listing, 2026-11-27).
- To the NAC, the dongle must present the **phone side of the wired link**: an
  Apple-style USB identity, iAP2 identification (as the verifier of the NAC’s
  certificate), NCM, and an **AirPlay sender** that streams H.264/audio to the
  NAC’s receiver; the NAC then behaves exactly as it would with an iPhone. To the
  real iPhone, the dongle is a **wireless CarPlay accessory** over BT + Wi-Fi, with
  its own MFi chip, acting as the AirPlay receiver for the phone. **Inference**
  from the two-sided role of a U2W dongle; consistent with catplay’s dual-role
  stack and with the field reports.
- Catplay’s README compatibility table lists **Peugeot 208 II (2023), Continental
  NAC W4, “Yes*”** (asterisk: “compatibility might be limited to Ingenic port”).
  That is the strongest public claim for this exact unit. It is a **single
  contributor’s table** (PR #43, 2026-11-02), not a lab test, and catplay only
  tested iOS 26+. **Fact** for the claim; **Unproven** for the owner’s car.
- Field reports on Peugeot forums show both success and failure: a Carlinkit 3.0
  worked on a 3008/NAC W4 but had periodic disconnects requiring a NAC reboot
  (2021 thread); a 2022 508 owner in 2026 tried two different wireless adapters
  and failed, then found even wired CarPlay failed with a non-Apple cable
  (mittns.de thread, 2026-02). This is consistent with the known cable/port
  sensitivity, not proof that the dongle class is wrong. **Field reports.**
- **Wrong class:** an **Autokit/CCPA** dongle (the kind `node-carplay` drives) is
  a USB *device* that streams H.264/PCM to an Android head unit host. The NAC’s
  CarPlay path is itself a USB *device*, so an Autokit dongle has no CarPlay host
  to talk to. Do not buy that class for the NAC. **Inference** from the USB roles;
  **Fact** for the Autokit dongle’s device-side protocol (node-carplay README).

**What the dongle presents to the head unit:** from the NAC’s point of view, a
wired CarPlay phone — Apple-style USB descriptors, iAP2 identification and
authentication, NCM, and an AirPlay video/audio stream at the NAC’s reported
resolution (7HD/7SD). The dongle’s own UI is just CarPlay; the NAC does not know
it is wireless. **Inference** (strong), not a packet capture on a NAC.

---

## 3. Bluetooth — is there a wireless path in the NAC?

### 3.1 What the shipped stack does

- **CarPlay is USB-only.** The shipped artifacts contain the NCM gadget and iAP2
  path, but no wireless CarPlay bootstrap: no `_carplay-ctrl._tcp` / Bonjour
  pairing strings, no AirPlay wireless tunnel, no Wi-Fi AP configuration.
  `CCarPlayBluetoothManager` exists in the AL layer, but that is consistent with
  Bluetooth hands-free/audio/phonebook integration, not wireless CarPlay. **Fact**
  for the absence of wireless strings; **Inference** for the manager’s role.
- The NAC’s Bluetooth is for **HFP/A2DP/AVRCP/PBAP** (calls, media, contacts).
  When an iPhone is plugged into the USB port, the phone’s normal iAP2/Bluetooth
  handshake can prompt for pairing and contact sync; that is not a wireless
  CarPlay handoff. **Inference** from the stack inventory and the forum reports.
- **We did not capture the NAC’s Bluetooth SDP records.** The “USB-only” verdict
  rests on the CarPlay artifacts’ lack of wireless bootstrap and on the unit’s
  known hands-free behaviour. A real `sdptool browse` (or an HCI capture) on the
  unit would be the confirming test; it would not change the Wi-Fi/AP finding
  unless the unit also advertises an Apple CarPlay service and an access point,
  which the firmware inventory does not contain. **Honest gap.**

### 3.2 What a real iPhone needs for wireless CarPlay

Apple’s own WWDC17 “Developing Wireless CarPlay Systems” session (2017) is
explicit:

- **Bluetooth:** discovery and reconnection only; SDP + iAP2; Bluetooth 2.1 + EDR;
  Bluetooth Extended Inquiry Response (EIR).
- **Wi-Fi:** carries video, audio, and the CarPlay protocol (including iAP2);
  Wi-Fi Alliance certified access point; **5 GHz, 802.11ac recommended**; Apple
  Device Information Element; Interworking Information Element.
- **Location:** GNSS receiver, speed sensor, dead reckoning (the phone may be in
  a pocket or bag).

Apple’s support page “If you can’t connect your iPhone to CarPlay” (updated
2026-10-19) likewise says: for wireless, turn on Bluetooth **and** Wi-Fi, join the
CarPlay network, and enable Auto-Join. A 2026 Engadget explainer summarises the
same split: Bluetooth pairs/reconnects, Wi-Fi carries the session, 5 GHz is
recommended but 2.4 GHz implementations exist.

### 3.3 What that means for the NAC

- The NAC has **no CarPlay Wi-Fi access point** and no evidence of the required
  Apple Device IE / Interworking IE / Bonjour service. It cannot be the wireless
  accessory a real iPhone expects. **Fact** (static absence) + **Inference**.
- **There is no Bluetooth-only CarPlay transport.** Bluetooth cannot carry the
  video/audio session; it is discovery/reconnect only. **Fact** (WWDC17).
- Therefore: **wireless CarPlay cannot be enabled on the NAC by pairing,
  telecoding, or a settings change.** The only wireless ingress is an external
  device that is a wireless accessory to the iPhone and a wired phone to the NAC
  (a U2W dongle), or a much more ambitious L2 proxy (below). **Inference** from
  the requirements.

### 3.4 The L2 proxy idea (the only “use the NAC’s own MFi” path)

The MHI2Q CarPlay project documents a `cp-wireless-to-usb-proxy` design: a Radxa
Zero 3W that is a wireless CarPlay accessory to the iPhone (BT + Wi-Fi AP) and a
USB-gadget “phone” to the head unit, bridging at layer 2 and relaying the MFi
challenge to the head unit’s own coprocessor. In principle this would let the
NAC’s own MFi chip authenticate the iPhone while the proxy supplies the missing
radios.

Why it is **Unproven** and not a recommendation:

- it requires the proxy to speak enough iAP2 over Bluetooth to do the Wi-Fi
  handoff, then bridge NCM/AirPlay at L2 with acceptable latency;
- the NAC’s stack expects a wired USB peer; whether its timers/timeouts survive a
  Wi-Fi bridge is unknown;
- no released code or NAC test exists; the MHI2Q note itself calls the external
  report third-party and unreproduced.

It is the only conceptually clean way to get **wireless CarPlay with the NAC’s
own authentication** and no dongle MFi chip, but it is a research project, not a
product. **Inference/Unproven.**

---

## 4. Newer CarPlay — versions, features, and why a NAC payload cannot deliver them

### 4.1 “CarPlay version” is not one number

There is no single user-visible CarPlay version. The accessory declares a
**CarPlay SDK/protocol version** (catplay’s compatibility table shows examples:
`280.33.12.1`, `320.17.3`, `210.81`), and the iPhone negotiates features against
it. The NAC’s version is unknown from our static inventory; the AL layer is
Conti’s, and our inventory is consistent with a licensed Apple CarPlay delivery
underneath (see the caveat in §2.3).

The **phone OS** in late 2026 is the iOS 27 cycle (Showcase’s beta notes already
mention iOS 27); the features Apple documented for the 2025–26 cycle are iOS
26’s.

### 4.2 Current standard CarPlay features (iOS 26 cycle)

Apple’s WWDC25 “Turbocharge your app for CarPlay” session and the October 2026
CarPlay Developer Guide describe:

- **Widgets** to the left of the Dashboard (interactive on touchscreen vehicles);
- **Live Activities** in the Dashboard / as a notification;
- **compact incoming-call UI**, Messages tapbacks, pinned conversations;
- **Smart Display Zoom** on some screen configurations;
- **multitouch** gestures for navigation apps on vehicles that support them;
- **video apps while parked** in supported cars;
- **instrument-cluster/HUD** navigation metadata on supported cars;
- refreshed (Liquid Glass) appearance.

Crucially, standard CarPlay’s UI is **rendered on the iPhone** and streamed to
the head unit as H.264; the head unit mainly supplies display size, touch/keys,
audio, and capability declarations. That means some new **UI** features (widgets,
Live Activities, the compact call UI, refreshed appearance) can appear on an old
receiver after an iPhone update, subject to display size and touch support. The
features that genuinely need head-unit capability are the ones to discount on the
NAC: **multitouch**, **cluster/HUD** metadata, **video while parked**, **spatial
audio**, **wireless transport**, and any display-scaling mode the vehicle must
declare. **Fact** for the rendering model and feature list; **Inference** for
which ones the NAC will/will not get.

### 4.3 CarPlay Ultra

- Announced 2022, launched **May 2025 with Aston Martin** in the US/Canada.
- **Wireless-only**, multi-display (instrument cluster), HEVC-capable per public
  protocol work, climate/vehicle integration, automaker-branded themes; requires
  an **iPhone 12 or newer on iOS 18.5+** for the initial Aston Martin
  implementation.
- As of **2026-11-24/26**, Aston Martin is still the only production brand;
  Hyundai/Kia/Genesis and others have committed but not shipped; Audi, Mercedes,
  Volvo, Polestar, Renault have backed away. **Fact** (9to5Mac, MacObserver).
- Apple’s developer page: “The experience is completely wireless… CarPlay Ultra
  relies on the driver’s iPhone”; automakers must integrate it. **Fact.**

For the NAC: no wireless, no multi-display/cluster path, no automaker
integration, no entry point. **Out of scope, not “hard” — structurally absent.**
**Fact/Inference.**

### 4.4 Can the NAC’s receiver stack be updated by a payload/patch?

**No, for practical purposes.** Reasons, in order of strength:

1. **Licensing:** the receiver side is a licensed Apple/vendor delivery. Apple
   does not publish the Communication plug-in or a CarPlay receiver SDK for
   unlicensed third parties; access is through the MFi/CarPlay program. A payload
   cannot install what is not distributable. **Fact** for the licensing model;
   every public receiver project we read independently states that a genuine MFi
   chip or Apple-issued identity is required.
2. **Authentication:** the MFi coprocessor and its certificate are part of the
   accessory identity. Replacing the stack means either keeping that chip (and
   writing a driver/protocol layer for it) or supplying another Apple-issued
   identity. There is no public bypass. **Fact/Inference.**
3. **Hardware/firmware fit:** the NAC is ARMv7 i.MX6, Qt 5.5, fixed 7SD/7HD
   display types, no CarPlay Wi-Fi radio/AP, no general-purpose video input (the
   camera input is not a display path), no cluster. A newer receiver stack
   assumes capabilities the unit does not have. **Fact** for the hardware;
   **Inference** for the port effort.
4. **No public payload exists.** Our own RE found no updatable CarPlay package,
   and the public projects that reimplement the receiver (LIVI, carplay-rs,
   xcertplay) are separate applications for Linux/Android, not NAC packages.
   **Fact** (absence) + **Inference**.

**What “newer CarPlay” can still mean for the owner:** update the iPhone. Some
phone-side improvements arrive for free on any CarPlay receiver; accessory-
dependent features do not. That is the honest ceiling without new hardware.
**Inference.**

### 4.5 What public projects do instead

| Approach | What it gives | Why it is not a NAC stack update |
|---|---|---|
| **U2W dongle** (Carlinkit 5.0, CatPlay firmware) | Wireless CarPlay, modern iPhone support, dongle-side updates | The dongle is the accessory; the NAC stays a wired receiver. No NAC software change |
| **CarPlay AI box** (Android box + CarPlay receiver app) | CarPlay/Android/iOS apps on a box, often HDMI/CVBS/USB video out | The NAC has no HDMI/AUX video input and cannot display a UVC/HDMI source; the box would need its own screen. Not viable on a stock NAC |
| **Phone-side harness** (orangecar, carplay-rs simulate) | A fake iPhone that drives the NAC’s receiver; protocol/latency evidence | It is not the owner’s iPhone; no real CarPlay apps |
| **Accessory-side reimplementation on new hardware** (LIVI, xcertplay) | A modern CarPlay receiver on a Pi/Android board | Replaces the NAC screen/UI; does not use the NAC’s display/audio integration; needs MFi |
| **Patch/payload on the NAC** | Allegedly newer CarPlay in the stock UI | No public plug-in/identity; high brick/legal risk; hardware limits; not demonstrated |

**Impossible without Apple licensing/keys, stated plainly:**

- a new CarPlay **accessory** stack that a stock iPhone will accept, without a
  genuine MFi chip or an Apple-issued identity;
- **CarPlay Ultra** on any vehicle Apple has not licensed;
- **wireless CarPlay** on a unit with no Wi-Fi/BT-CarPlay bootstrap, unless an
  external device supplies those radios (dongle or L2 proxy);
- **FairPlay/DRM** video content in CarPlay, which is outside the CarPlay
  protocol work entirely.

---

## 5. Legal and ethical boundaries

This is engineering research on the owner’s own unit and phone; it is not legal
advice. The repo’s standing rules already say: no Apple/CarPlay identity reuse,
no MFi bypass, no shipped-firmware edits, `installable=false`.

- **Interoperability testing with the owner’s own iPhone and NAC is the
  legitimate core.** Reverse engineering for interoperability has protections in
  several jurisdictions (e.g. EU Software Directive Art. 6; US fair-use cases),
  but those protections are not unlimited and vary by country. **Fact** at a high
  level; **not legal advice.**
- **Do not extract, copy, or use Apple certificates/private keys**, and do not
  reuse a dongle-bundled identity. DiPlay’s README is explicit that it bundles an
  identity “recovered from public Carlinkit firmware”; that is exactly the line
  this repo should not cross. **Fact** (README); **red line.**
- **Do not bypass Apple authentication.** A “patch” that spoofs the MFi
  challenge/response, or a payload that installs Apple’s plug-in without a
  licence, is both technically fragile and legally exposed. **Inference.**
- **Do not flash Apple firmware or distribute Apple binaries.** Reading the
  NAC’s own firmware for research is within the repo’s rules; publishing Apple
  code or keys is not.
- **NAC firmware modification** (even the owner’s own unit) can void warranty and
  violate PSA/Stellantis terms; the emulator lane keeps `installable=false` and
  never writes NAND/eMMC/SWL. Any real-unit experiment should be external
  (cable/dongle) first.
- **Selling or distributing** a device/software that claims CarPlay requires MFi
  certification and Apple’s marks. Personal interoperability testing is a
  different activity from distribution. **Fact** (Apple MFi program).
- **Privacy:** a phone-side harness captures iAP2/NCM traffic; keep captures to
  the owner’s own devices and redact identifiers before publishing.

---

## 6. Decision matrix

Effort/cost are rough, for the owner’s car; risk is to the car/firmware, not to
the phone. “Fidelity” = how close to real, native CarPlay on the NAC screen.

| Option | Expected fidelity | Effort | Hardware / cost | Risk | What it proves | Testable in emulator? |
|---|---|---|---|---|---|---|
| **1. Real iPhone, wired USB (stock)** | **100%** — native CarPlay, all features the NAC supports | None (fix cable/port) | Apple-certified USB-A cable, $10–25 | None | The unit works as shipped; baseline for every other option | **No** — needs a real iPhone + USB host/UDC path; emulator has neither |
| **2. Wireless U2W dongle** (Carlinkit 5.0 / CPC200-2air; CatPlay-flashed Mini Ultra) | **~90–95%** — wireless CarPlay; same NAC display/audio/touch; dongle adds latency/reconnects | Low (plug in, pair) | $42–55 stock; $60–100 CatPlay dongle | Low–medium: returnable; firmware quirks; some NAC reboot/disconnect reports; CatPlay NAC row unverified | Wireless CarPlay can be added **in front of** the NAC with no unit changes; CatPlay’s NAC W4 claim | **No** — real unit only (dongle + iPhone) |
| **3. Linux phone-side harness** (orangecar on Orange Pi 5 Plus; carplay-rs) | **0% iPhone CarPlay**; 100% protocol test / own dashboard | High (days–weeks) | Orange Pi 5 Plus + NVMe + 5 V PSU, ~$150–250 | Medium: no car writes; protocol dead ends; harness may not match NAC’s descriptors | The shipped receiver path can complete an iAP2/NCM/AirPlay session from a non-Apple source; latency evidence | **Partially today** (protocol libs in a chroot / simulated peer); **full path only after** a QEMU UDC model — not built |
| **4. Wireless-to-USB L2 proxy** (Radxa/Pi as BT+Wi-Fi accessory + USB gadget phone; relay MFi to NAC) | **Potentially ~80–100%** wireless CarPlay, using the NAC’s own MFi | Very high (weeks–months) | Radxa Zero 3W/Pi + radios + PSU, ~$100–200 | High: unproven, complex, latency/timeout failures; no released code | Whether the NAC’s stack can be driven wirelessly through an L2 bridge; the only no-dongle-MFi path | **No** — needs real NAC + iPhone + radios; emulator would need UDC + Wi-Fi bridge models |
| **5. CarPlay AI box** (Android box + receiver app) | High for CarPlay **on its own output**, but **0% on the NAC** — no general-purpose video input | Medium | $100–250 + mounting | Low but useless; no NAC display path | Nothing for this unit; confirms the NAC has no AUX/HDMI ingress | **No** — hardware/display integration only |
| **6. Patch/payload to update the NAC receiver** | Unknown / likely none | Very high (RE + port + auth) | Time only, plus brick risk | **High**: bricking, warranty, legal (Apple plug-in/identity) | Whether the receiver can be modified at all; no public precedent | **Partially** — offline UI/protocol tests; real session only on the unit; not recommended |
| **7. Do nothing / accept wired** | 100% of what the unit was designed for | None | $0 | None | Baseline; no new capability | N/A |

### 6.1 Emulator vs real unit — what we can actually check

**Emulator (stock lane, no phone):**

- `CarPlayApplication` starts/stays alive; `com.ovip.carplay.CarPlayQtService`
  ownership; D-Bus policy; cgroups; the UI state when no phone is present
  (`evidence/carplay-stock-mac1/NOTES.md`; T-CARPLAY-2 is queued).
- Protocol-level work in a Linux chroot against `libiap.so`/`libcarplayapi.so`
  (option (b) in the feasibility note) — session parsing without USB.
- A simulated phone/head-unit pair (orangecar/carplay-rs self-test) to validate
  the measurement tooling before the UDC model exists.

**Only on the real unit:**

- a real iPhone session (MFi, USB host role, display/audio/touch);
- any dongle’s compatibility, pairing, latency, reconnect behaviour;
- Bluetooth hands-free/phonebook behaviour and whether the NAC’s BT stack
  interferes with the dongle;
- the actual NAC USB descriptors and whether a harness/dongle can enumerate
  them;
- widescreen rendering against the AL’s fixed 7SD/7HD display types, and panel
  fit on the owner’s actual screen.

**After a QEMU UDC model (not built):** the NAC’s gadget/iAP2/NCM receive path
could be exercised in the emulator with the phone-side harness, including
latency/throughput measurements, without Apple keys and without a car. That is
the T-CARPLAY-3 work item, and it is a real device-model project (the current
chipidea model is the host side).

---

## 7. Recommendation for the owner’s goal

**If the goal is “actual CarPlay working in my car”, do this in order:**

1. **Prove wired CarPlay with a known-good Apple cable in the correct USB-A data
   port.** Use an Apple-certified USB-A to Lightning/USB-C cable; try the port
   used for firmware/map updates, not a charge-only port. The 2026 forum thread
   shows a 508 owner failing with a non-Apple cable (a responder notes only one
   of three cables worked); the 2021 thread shows a Carlinkit 3.0 working on a
   3008/NAC W4. This is the cheapest, highest-information test and it establishes
   the baseline. **Fact/field report.**
2. **For wireless, buy a returnable Carlinkit 5.0 (CPC200-2air) and test it on
   the bench.** It is the correct U2W class, ~$42–55, requires factory wired
   CarPlay, and does not touch the car. If it works, the owner has wireless
   CarPlay with the NAC’s own display/audio/touch. If it does not, return it and
   try a CatPlay-flashed **Ingenic X1600 Mini Ultra** (the port with the NAC W4
   row), understanding that the NAC row is one contributor’s claim, so treat NAC
   compatibility as beta. **Inference from product class + public claims.**
3. **Do not patch the NAC, do not chase widescreen or Ultra.** The AL layer only
   knows 7SD/7HD; Ultra is wireless-only, automaker-integrated, and Aston
   Martin-only in production; no public payload exists. A patch would be a
   high-risk, low-probability project with legal exposure. **Fact/Inference.**
4. **For “newer CarPlay”, update the iPhone and accept the receiver’s ceiling.**
   Phone-rendered UI improvements (widgets, Live Activities, call UI, appearance)
   can arrive for free on the NAC’s wired session; accessory-dependent features
   (multitouch, video-while-parked, cluster/HUD, spatial audio, wireless) need
   head-unit capabilities the NAC does not have. **Inference.**
5. **For engineering evidence, build the phone-side harness against the real
   unit first** (orangecar/carplay-rs), and only then decide whether the QEMU UDC
   model is worth it. It proves the shipped receiver path and gives protocol
   evidence without Apple keys, but it is not the owner’s CarPlay. **Inference.**
6. **If the owner specifically wants wireless without a dongle MFi chip**, the
   only conceivable path is the L2 proxy (option 4). Treat it as a research
   project: no released code, no NAC test, high complexity. Do not promise it.

**What not to do:** buy an Autokit/CCPA dongle (wrong USB role); reuse a leaked
dongle identity (DiPlay-style); attempt an MFi bypass; flash a NAC payload to
“enable wireless”; expect a dongle to make the NAC’s panel widescreen beyond the
display type its AL layer reports.

---

## 8. Open questions that would change the verdict

1. **What USB descriptors does the NAC’s `CarPlayApplication` actually install
   at runtime?** A `lsusb`/`usbmon` capture on the real unit (host side) would
   settle whether a generic Linux host can enumerate it. **Unknown.**
2. **Does the NAC’s Conti stack accept a non-Apple phone-side iAP2 peer?** The
   Jaguar did; the NAC may be stricter. A harness test on the real unit is the
   only way to know. **Unproven.**
3. **Which MFi coprocessor is on the NAC board, and is it a standard part?** If
   it is a standard MFi 2.0c/3.0 on I²C, a future open receiver port becomes
   conceivable (still a huge project). The feasibility note lists this as an open
   RE step. **Unknown.**
4. **Does the CatPlay NAC W4 row correspond to the owner’s exact NAC variant
   (208/3008/508, firmware 44.07.33.32)?** The table says “Peugeot 208 II (2023),
   Continental NAC W4”; the owner’s unit may differ. **Unproven.**
5. **Does a U2W dongle in front of the NAC introduce the same “NAC saturates and
   needs a reboot” behaviour reported on 3008?** Only a bench test answers this.
   **Field report, not measured.**
6. **Would an L2 proxy’s latency/timeouts survive the NAC’s wired assumptions?**
   Unknown; the MHI2Q design is the closest evidence and is itself unreproduced.
   **Unproven.**

---

## Sources (fetched 2026-11-28 unless noted)

**Our own RE**

- `notes/CARPLAY-FEASIBILITY-2026-11-27.md` — static RE of the shipped NAC
  stack (g_ffs/NCM, Conti iAP2/MFi strings, 7SD/7HD screen types, no wireless
  machinery, SHA-256s).
- `notes/UPSTREAM-WATCH-2026-11-27.md` §5 — prior ecosystem scan.
- `GOALS.md` §P5 / CarPlay status; `notes/STATUS-2026-11-28.md` T-CARPLAY-2.

**Projects**

- catplay-labs/catplay — <https://github.com/catplay-labs/catplay> — created
  2026-07-03, pushed 2026-11-28; README (dual-role, MFi required, NAC W4 row,
  iOS 26+); PR #43 “README: add Peugeot 208 II / Continental NAC W4”, 2026-11-02.
- f-io/LIVI — <https://github.com/f-io/LIVI> — created 2025-05-02, pushed
  2026-11-28; README “MFi Authentication” (coprocessor or LIVI Link; “cannot be
  emulated”), native CarPlay wireless/wired, Ultra features.
- vieiraricardo/carplay-rs — <https://github.com/vieiraricardo/carplay-rs> —
  created 2026-11-08; README status/credentials (Apple certs or chip required;
  wireless not validated end-to-end).
- sbuysse/orangecar — <https://github.com/sbuysse/orangecar> — created
  2026-10-10; README (phone side, no MFi, Jaguar F-PACE end-to-end) and
  `docs/protocol.md` (byte-level USB/iAP2/NCM/AirPlay sequence).
- shilapi/xcertplay — <https://github.com/shilapi/xcertplay> — created
  2026-09-12, pushed 2026-11-21; README (MFi via I²C/CH341, local certs, Remote
  MFi, wired/wireless, Ultra trigger untested).
- shihabal3amri/DiPlay — <https://github.com/shihabal3amri/DiPlay> — created
  2026-09-24, pushed 2026-11-27; README (BYD, bundles identity “recovered from
  public Carlinkit firmware”, not Apple-certified).
- rhysmorgan134/node-CarPlay — <https://github.com/rhysmorgan134/node-CarPlay> —
  created 2021-07-30, pushed 2025-06-08; README (Autokit/CCPA dongle driver,
  H.264/PCM, “wired-to-wireless WILL NOT WORK”).
- rhysmorgan134/react-carplay — <https://github.com/rhysmorgan134/react-carplay> —
  created 2021-08-04, pushed 2026-01-14; README (CPC200-CCPA/CCPM dongle UI).
- ludwig-v/wireless-carplay-dongle-reverse-engineering —
  <https://github.com/ludwig-v/wireless-carplay-dongle-reverse-engineering> —
  created 2020-10-03, pushed 2026-07-23; README (i.MX6UL hardware, firmware
  unpack/repack, root, activation control).
- amineross/showcase — <https://github.com/amineross/showcase> — created
  2026-05-03, pushed 2026-11-10; README (jailbroken iPad/iPhone wireless receiver,
  BAA, tested devices, iOS 27 beta note).
- marcraft2/tesla-carplay — <https://github.com/marcraft2/tesla-carplay> —
  created 2021-11-28, pushed 2025-07-12; Raspberry Pi Wi-Fi/browser CarPlay for
  Tesla.
- Tesla native CarPlay demo — Not a Tesla App, 2026-10-14,
  <https://www.notateslaapp.com/news/4825/tesla-tinkerers-get-carplay-and-airplay-running-natively-videos>;
  Basenor, 2026-11-10,
  <https://www.basenor.com/blogs/news/tesla-carplay-port-4-details-that-matter-from-the-latest-demo>
  (modified AMD Ryzen Tesla, no public release).
- Carlinkit T2C on Tesla — AIBoxFix, 2026-10-09,
  <https://aiboxfix.com/car/tesla-carplay-carlinkit-t2c/> (browser method, quirks).

**Apple requirements / current features**

- Apple WWDC17 session 717, “Developing Wireless CarPlay Systems” (2017) —
  <https://devstreaming-cdn.apple.com/videos/wwdc/2017/717tmz5rl6c2t2k/717/717_developing_wireless_carplay_systems.pdf>
  — BT for discovery/reconnect (SDP, iAP2, 2.1+EDR, EIR); Wi-Fi for video/audio/
  protocol, 5 GHz 802.11ac recommended, Apple Device IE, Interworking IE; GNSS/
  speed/dead reckoning.
- Apple Support, “If you can’t connect your iPhone to CarPlay”, updated
  2026-10-19 — <https://support.apple.com/en-us/105109> — wireless requires BT +
  Wi-Fi + Auto-Join.
- Apple Developer, CarPlay — <https://developer.apple.com/carplay/> — standard
  CarPlay vs CarPlay Ultra; Ultra “completely wireless”, automaker integration;
  video apps while parked; widgets/Live Activities; multitouch; Smart Display
  Zoom.
- Apple WWDC25 session 216, “Turbocharge your app for CarPlay” (2025) —
  <https://developer.apple.com/videos/play/wwdc2025/216/> — iOS 26 features.
- Apple CarPlay Developer Guide, October 2026 —
  <https://developer.apple.com/download/files/CarPlay-Developer-Guide.pdf> —
  widgets/Live Activities, video while parked, cluster/HUD.
- 9to5Mac, “CarPlay Ultra coming to these cars, according to Apple”,
  2026-11-24 — <https://9to5mac.com/2026/11/24/carplay-ultra-automakers/> —
  Aston Martin only in production; committed brands; dropouts.
- MacObserver, “Apple CarPlay Ultra: All Supported Cars and Upcoming Brands”,
  2026-11-26 —
  <https://www.macobserver.com/tips/round-ups/apple-carplay-ultra-all-supported-cars-and-upcoming-brands/>
  — Aston Martin models, iPhone 12+/iOS 18.5+, brand list.
- Engadget, “Bluetooth Or Wi-Fi: How Does Wireless CarPlay Connect?”,
  2026-08-29 —
  <https://www.engadget.com/2246396/how-does-wireless-apple-carplay-connect-bluetooth-wifi/>
  — BT pairing/reconnect, Wi-Fi session, 5 GHz recommended.

**Dongles / field reports**

- Carlinkit 5.0 (CPC200-2air) Amazon listing, price checked 2026-11-27 —
  <https://www.amazon.com/Carlinkit-Wireless-CarPlay-Android-Adapter/dp/B0HDC6NP8J>
  — $46.99, requires factory wired CarPlay, 2.4/5 GHz, iPhone 6+/iOS 10+.
- Carlinkit 5.0 review/price ledger, Dash & Drive, 2026-10-12 —
  <https://dashanddrive.com/connectivity/carlinkit-5-2air-review> — $44.79,
  prerequisite, power draw.
- Mittns Peugeot forum, “CarPlay auf NAC Wave4 wie?”, 2026-02-19 —
  <https://www.mittns.de/thread/3797-carplay-auf-nac-wave4-wie/> — 508 owner,
  two wireless adapters fail; cable/port sensitivity; Bluetooth PAN-NAP prompt.
- Forum Peugeot, “Carplay Sans FIL”, 2021-08-16 —
  <https://www.forum-peugeot.com/Forum/threads/carplay-sans-fil.126368/> —
  Carlinkit 3.0 works on 3008/NAC W4, periodic disconnects, NAC reboot.
- MHI2Q CarPlay project, wireless/Wi-Fi reference (integrated 2026-09-29,
  on-unit 2026-10-13) — `luka-dev/mib2q-carplay-rgi`,
  `docs/wireless-carplay/WIFI_AND_DISCOVERY.md` — `cp-wireless-to-usb-proxy`
  design, L2 bridge, MFi relay; third-party/unreproduced.

---

*Reviewed-by: pending owner review. This note supersedes nothing; it refines
`notes/CARPLAY-FEASIBILITY-2026-11-27.md` with public-source detail and the
2026-11-28 decision matrix. Keep `vehicle_tested=false`, `installable=false`.*
