# CarPlay feasibility on NAC Wave 4 (owner goals 4, 5, 7) — reviewed note

**Date:** 2026-11-27 · **Owners of the decision:** the vehicle owner
**Inputs:** public ecosystem scan `notes/UPSTREAM-WATCH-2026-11-27.md` §5
+ our static RE of the shipped CarPlay stack (this note, evidence below).
**Honesty:** all our-side findings are static (rootfs strings/symbols,
extracted read-only via debugfs); nothing has been run with a real iPhone,
`vehicle_tested=false`, `installable=false`.

## 1. What the shipped firmware actually contains (our RE)

Artifacts pinned (SHA-256, extracted from `rootfs-sd.img`):

| artifact | SHA-256 |
|---|---|
| `/usr/share/ovip/CarPlayApplication/CarPlayApplication` | `22e7f9f75b8d8bfd40d20ce06943e6f7c21c7fb2e406ee396605a131f27474d0` |
| `/usr/lib/ovip/Conn/libCarPlayAL.so.1.0.0` | `d413022b0a324ac14c890c90892cc3ba246786a1d2e7e36a366f03d4d7c18377` |
| `/usr/lib/libiap.so` | `333193f1fa1546dc524bebdb438c00e7abc5d73a444283244c28907fc2bfcf2a` |
| `/usr/lib/libcarplayapi.so.1.0.0` | `43aa73795bf03755079f282d480c8ccfee6d9749148300c1e67f5e02520c5a5b` |
| `/usr/lib/ovip/AppFwk/Domains/libCarPlayQtService.so` | `a323e24b5acc316739b356d759afb5e1dee0be632633b1437e2731c1dd3a26a6` |
| `/etc/modprobe.d/carplay_ncm.conf` | `0d91eb4b0f3299a079e17a1846ca2b0d53fe76eb53f761b1a47938fe18705479` |

Stack inventory (full list in the session evidence, `ls -l -r` walk):
`ovip-sys-conn-carplayapplication.service` (systemd unit + cgroup configs
`audio-carplay`, `sk-boost-carplay`, `udev-boost-carplay`, `Z0-boost-carplay`),
AppFwk domain plugins (`libCarPlayDBusSvcAdaptorPlugin.so`,
`libCarPlayQtService.so`, `libCarPlayAppFwkService.so`), Qt QML plugins
(`CarPlayApi`, `CarPlayApiTest`), D-Bus policy
`com.ovip.carplay.CarPlayQtService.conf`, `libNmeCarPlay.so` (cinemo),
`libCarPlayHMILib.so`.

Findings that decide the questions:

1. **Wired path is NCM-over-USB-gadget (`g_ffs`), not a host-side stack.**
   `/etc/modprobe.d/carplay_ncm.conf`:
   `options g_ffs host_addr=22:22:22:22:D1:70 dev_addr=22:22:22:33:D1:70`;
   `/usr/bin/carplay_ncm.sh` finds the interface by that MAC and
   `ifconfig`s it. The unit *is the USB device*; the iPhone is the host.
   This matters for emulation: QEMU must model the chipidea **UDC** (device
   controller) side, not the host side — today's QEMU chipidea model is the
   host side that our usb-overflow lane uses.
2. **iAP2 with MFi coprocessor dependency is explicit.** `libiap.so`
   ("Conti IAP2") strings: `[iap] <<RequestAuthentication expect serial
   number`, `[iap] authentication serial number packet sent`,
   `[iap] iAP retrieved certificate serial number %s`, `[iap] no
   coprocesor serial requested in control session version 1` — the
   accessory identity/certificate flow is coprocessor-backed. Matches the
   public consensus that the MFi chip cannot be emulated.
3. **Screen types are fixed 7" SD/HD.** `libCarPlayAL.so`:
   `CCarPlayScreenType::identifyDisplayType()`, "Screen type is 7HD by
   default", "Screen type is 7SD by default", "The display is unknown and
   set by default 7SD screen type", `setScreenSize(quint32, quint32)`,
   `sgnScreenSize`. No widescreen/ultra/cluster types exist in the shipped
   AL layer.
4. **No wireless-CarPlay session machinery found.**
   `CCarPlayBluetoothManager` exists in the AL layer, but no wireless
   CarPlay (Bonjour pairing/AirPlay tunnel) strings appear in any CarPlay
   artifact — consistent with NAC W4 shipping wired-only CarPlay.
5. **Efficiency hooks exist.** `CCarPlayConfigurationManager::
   setAudioLatencyList()` (`CE_CONF_AudioLatency` cedc config),
   `ovip-sys-framerate-reduction.sh aap-hd begin/end` hooks in
   `libCarPlayAL.so` (shared AA/CP screen resource management), plus the
   four cgroup boost profiles.

## 2. Verdict per owner goal (decision list)

| Goal | Verdict | Why |
|---|---|---|
| 4 — widescreen CarPlay | **Not achievable on this firmware** | AL knows only 7SD/7HD screen types; no widescreen layout type exists to enable. A dongle in front of the NAC (§3) is the only widescreen ingress, and it renders on the dongle, not the NAC. |
| 5 — wireless CarPlay | **Not achievable on this firmware** | No wireless CarPlay machinery in the shipped stack (§1.4). Same dongle alternative. |
| 7a — "newer CarPlay" (features/phones) | **Not achievable by updating the unit's stack** | Apple's Communication plug-in + MFi coprocessor make the accessory side a licensed delivery; our RE confirms the identity path is coprocessor-backed (§1.2). Public projects (LIVI, catplay) still need the MFi chip for real phones. |
| 7b — newer CarPlay *in front of* the NAC | **Feasible via dongle (owner-facing path)** | catplay's compatibility list names NAC W4 (README claim, unverified); stock Carlinkit/CarPlay2Air units are the low-risk product path. The NAC then just displays the dongle's video. Verify compatibility on the bench first — never flash anything to reach it. |
| 7c — protocol testing without Apple keys | **Feasible as emulator tooling (T-CARPLAY-3)** | orangecar / carplay-rs `--simulate-iphone` act as the *phone* side; against our emulator they exercise NAC's USB-gadget/iAP2/NCM receive path. No MFi chip, no Apple identity involved. |
| 7d — efficiency | **Partially in our control** | Emulator/host layer fully (measurement, zero-copy in our pipelines). On-unit only via the existing cedc audio-latency config/framerate-reduction hooks — bounded, reversible, no Apple stack changes. |
| CarPlay Ultra | **Out of scope** | Wireless-only, HEVC, automaker-integration; NAC hardware/firmware has no entry point (§1.3, §1.4). |

Standing constraints (unchanged): do not reuse/derive Apple/CarPlay accessory
identities or dumped dongle credentials (DiPlay's bundled identity is
explicitly off-limits); no attempt to bypass Apple's MFi programme; no
replacing the licensed stack.

## 3. Recommended actions (priority)

1. **P5c done → close goal 7 as "feasibility note delivered"**; the decision
   above stands: stack update = no; dongle = maybe (bench-verify);
   emulator harness = yes (below).
2. **T-CARPLAY-2 (emulator, stock behavior only):** boot the stock lane and
   observe the shipped CarPlay service state (unit, D-Bus
   `com.ovip.carplay.CarPlayQtService`, cgroups) *without* any phone — this
   is the P5a slice we can already do; no fake UI.
3. **T-CARPLAY-3 (phone-side harness design):** see §4.
4. **Dongle evaluation (owner, hardware bench):** try a catplay-firmware
   dongle or stock Carlinkit with the owner's iPhone, on the bench, in front
   of the NAC. Record which NAC input it uses and whether it is acceptable.
   No unit software changes required.

## 4. Phone-side test harness design (T-CARPLAY-3, emulator tooling)

Goal: exercise NAC's wired-CarPlay *receive* path in QEMU with a
deterministic phone-side simulator, measure latency/throughput, no Apple keys.

**Hard prerequisite (new RE finding):** NAC CarPlay is a **USB gadget
(UDC)** stack (`g_ffs`/FunctionFS + NCM). QEMU's chipidea model currently
exposes the *host* side (we use it for the usb-overflow lane). Options, in
order of preference:
  a. Extend the QEMU chipidea model with a device-side (UDC) endpoint and
     back it with an in-process iAP2/NCM peer (`usb-dump`/gadgetfs-style
     FunctionFS file interface for the guest's g_ffs). This is a real
     device-model work item, sized like the usb-overflow model but bigger.
  b. If (a) is too heavy for now: run the harness against the *protocol*
     libraries only — extract `libiap.so` sessions in a Linux chroot
     (statically linkable consumers) — protocol-level coverage without the
     USB layer.
  c. Loopback-only fallback: orangecar/carplay-rs' own `--simulate` modes
     talking to each other inside the emulator harness, validating the
     measurement tooling before the UDC model exists.

**Harness shape (either path):** `emulator-rt/carplay-harness/` — a Python
adapter that (1) starts the phone-side simulator (orangecar Rust binary or
carplay-rs), (2) records a PCAP of the NCM/iAP2 exchange, (3) timestamps
H.264 frame requests vs arrivals and audio buffer events from DLT/D-Bus
markers, (4) emits a JSON latency report under `evidence/carplay-harness/`.
Deliverable is measurement evidence, not a fake CarPlay screen — all pixels
on the NAC side stay stock.

**Out of scope for the harness:** real iPhone sessions (needs MFi),
wireless (unit has none), Ultra.

## 5. Open questions / next RE steps

- ~~Does the shipped kernel have the gadget path?~~ **Answered:**
  `lab/car.config` has `CONFIG_USB_GADGET=y`, `CONFIG_USB_FUNCTIONFS=m`,
  `USB_FUNCTIONFS_NCM=y`, `USB_FUNCTIONFS_AUDIO=y`, `USB_G_NCM=m` — exactly
  the `g_ffs` NCM+audio path the firmware conf configures. The UDC-model
  prerequisite is a QEMU-side question now, not a guest-config one.
- Where does the MFi coprocessor sit on the NAC board (I2C device
  identification) — only relevant if we ever need the wired path to work
  with a real phone; dongle path avoids it.
- `CCarPlayBluetoothManager` role: BT audio for CarPlay, or vestigial
  wireless bootstrap? Static follow-up on the AL layer, low priority.

Reviewed-by: pending owner review; agents should treat §2 as the decision
list to confirm.
