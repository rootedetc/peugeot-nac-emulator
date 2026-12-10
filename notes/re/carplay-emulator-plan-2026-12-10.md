# CarPlay in the emulator — engineering plan + host feasibility verification (2026-12-10)

**Lane:** `zeron/dec10-wave10-carplay` · **Type:** plan + host-side probes only.
**No QEMU was started, no `prepare_rt.py` was run, no firmware/QML/binary byte
was edited.** Guest-side facts are static RE from the pinned prior notes
(`notes/CARPLAY-FEASIBILITY-2026-11-27.md`,
`notes/re/carplay-service-provider.md`,
`notes/carplay-wireless-harness-plan-2026-12-06.md`, this repo's `decomp/`);
host-side facts were measured on this Mac today.

**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Nothing below claims a phone session, a
CarPlay screen, or on-unit behaviour.

---

## 0. Verdicts (one table)

| Path | Verdict | Decisive fact |
|---|---|---|
| (a) Virtualized/simulated phone-side harness, in stages | **Feasible; the first stage needs no USB work at all** | `CarPlayApplication` already runs in the stock lane (`evidence/carplay-stock-mac1/` mac3); the missing pieces are service activation + the availability gate, both reachable with emulator-side mock data through real mechanisms. A real *session* additionally needs a QEMU UDC device model (new work) and hits the MFi wall |
| (b) Real iPhone USB-passthrough into QEMU on macOS | **Not feasible end-to-end** | Three independent blockers: (1) the NAC is the USB *device* (`g_ffs`/NCM gadget) and QEMU has no UDC/device-controller model — `usb-host` is role-inverted; (2) macOS claims/usbmuxd and libusb coexistence untested, `usb-redir` not compiled in, isochronous H.264 under TCG unrealistic; (3) iAP2 MFi coprocessor absent — a hard stop for any real phone regardless of USB |

---

## 1. Host QEMU capabilities observed on this Mac (measured 2026-12-10)

Host: `Darwin ... 27.2.0 ... arm64` (Apple Silicon, T8142), macOS 27.2.1.
QEMU: Homebrew `qemu 11.1.4` (`/opt/homebrew/bin/qemu-system-arm`).
libusb: Homebrew `libusb 1.0.30`. No iPhone is currently attached (three empty
AppleT8142USBXHCI controllers in `ioreg -p IOUSB`); `com.apple.usbmuxd` is
running as a system LaunchDaemon.

| Probe | Result |
|---|---|
| `qemu-system-arm -device help \| grep -i usb` | `usb-host`, `usb-hub` + the standard virtual device set (`usb-tablet`, `usb-storage`, `usb-net`, `usb-serial`, `usb-ccid`, `usb-mtp`, `usb-uas`, `usb-bot`, `usb-audio`, hubs/EHCI/UHCI/XHCI PCI controllers) |
| `qemu-system-arm -device usb-redir,help` | **`Device 'usb-redir' not found`** — libusbredir is not compiled into this build |
| `qemu-system-arm -device usb-host,help` | registered, with `hostbus`, `hostaddr`, `hostport`, `hostdevice`, `vendorid`, `productid`, `guest-reset`, `guest-resets-all`, `isobufs`, `isobsize`, `pcap` properties |
| `otool -L qemu-system-arm` | links `/opt/homebrew/opt/libusb/lib/libusb-1.0.0.dylib` **and** `/System/Library/Frameworks/IOKit.framework` + CoreFoundation — the libusb Darwin backend is the compiled usb-host transport |
| `info qtree` on `-M sabrelite` | four `usb-chipidea` instances at MMIO `0x2184000/200/400/600` with child buses `usb-bus.0..3`; **host-mode controllers only** (each exposes a `usb-bus`, i.e. a downstream bus for devices). The lane attaches `usb-tablet` to `usb-bus.3` (`tools/qemu_rt3.py:USBTABLET`) and the nav map lane already proves `usb-storage` on `usb-bus.0` (`NAC_RT_EXTRA_SD`) |
| `-device help` for a UDC / device-mode controller | **none exists** — QEMU mainline has no USB *device*-controller (peripheral/UDC) model at all, for any machine |

Consequence for the role question: CarPlay wired on NAC is
**USB device/gadget** — the NAC is the device, the iPhone is the host
(`/etc/modprobe.d/carplay_ncm.conf` pins `g_ffs` MACs
`host_addr=22:22:22:22:D1:70 dev_addr=22:22:22:33:D1:70`;
`/usr/bin/carplay_ncm.sh` finds the NCM interface by that MAC). The guest
kernel has the gadget path (`CONFIG_USB_GADGET=y`, `USB_FUNCTIONFS=m`,
`USB_FUNCTIONFS_NCM=y`, `USB_FUNCTIONFS_AUDIO=y`, `USB_G_NCM=m` per the
feasibility note §5) but QEMU's `usb-chipidea` model exposes only the host
side — the same model the usb-overflow lane (P1) drives as host. **The guest
can never be enumerated by anything today**: no UDC model, no device-mode
controller, and `usb-host` (present, libusb-backed) gives the *opposite*
role — the guest would enumerate a real iPhone as a device on its own
downstream bus, which never touches `g_ffs`/NCM.

---

## 2. Guest boundary map (static, pinned)

Service chain, from `notes/re/carplay-service-provider.md` (SHA-256-pinned
artifacts) + `evidence/carplay-stock-mac1/`:

| Layer | Component | Boundary detail |
|---|---|---|
| systemd unit | `ovip-sys-conn-carplayapplication.service` | `ExecStart=/usr/share/ovip/CarPlayApplication/CarPlayApplication -platform wayland`, `Type=notify`, `WantedBy=unfocussed.target`. D-Bus activation file maps `com.ovip.carplay.CarPlayQtService` → this unit. **Not in the stock lane's curated unit pack** (`/tmp/sys-uni`) — mac2 could not start it by name |
| service side | `libCarPlayQtService.so` | implements `ICarPlayQtService`; the object exported at `/com/ovip/carplay/CarPlayQtService` with bus name `com.ovip.carplay.CarPlayQtService`; signals `sgnPrivacyChanged(b)`, `sgnCPFocusRequested()`, `sgnRequestPhoneScreen()`, `sgnCPButtonStateChanged(b)`; methods `enableCarPlayButton()`, `disableCarPlayButton()` |
| adaptor side | `libCarPlayDBusSvcAdaptorPlugin.so` | registers object + service name over systemBus (decompiled registration sequence at `decomp/libCarPlayDBusAdaptor.c:505-846`, log line `Service com.ovip.carplay.CarPlayQtService registered over systemBus`) |
| SFW descriptor | `CarPlayQtService.xml` | `<bustype>dbus_system</bustype>`, `<busname>com.ovip.carplay.CarPlayQtService</busname>`, interface `...CarPlayQtServiceInterface` v1.1, `servicetype=system` |
| HMI consumer | `libCarPlayHMILib.so` + HMI QSF | stock lane: QSF **finds 1 type descriptor** for the interface but `owner=0` — no live owner (mac1/mac3) |
| availability gate | `CCarPlayDiagnosis::readCarPlayAvailabilityKeyFromPersistency()` | `decomp/libCarPlayAL.c:38310` — `readSingleByteKeyFromPCL(this,0,"ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000",…)`, file `CCarPlayDiagnosis.cpp`; coding path `readCarPlayAvailabilityKeyFromSSWConfig::appFwk_scGetFeature` + persistency key (wireless plan §4). Image default `00` → `CarPlay session is not enabled` + `emitStopApplication()` |
| wired transport | `g_ffs` (FunctionFS) + NCM, USB role switch | the unit is the USB **device**; interface configured by MAC in `/usr/bin/carplay_ncm.sh` |
| iAP2 | `libiap.so` ("Conti IAP2") | `[iap] <<RequestAuthentication expect serial number`, `[iap] no coprocesor serial requested in control session version 1` — accessory identity is **MFi-coprocessor-backed** (I2C); no coprocessor model exists in the emulator |
| wireless receive path | `oip-pi-dipo.service` → `conn_DigitalIPodOut` → `libNmeCarPlay.so` (Bonjour/AirPlay) | separate leg; owned by `notes/carplay-wireless-harness-plan-2026-12-06.md` (PLAN, run not started). Not duplicated here |

Runtime facts from the stock lane (mac1–mac3): the shipped
`CarPlayApplication` **runs and stays alive** under the same offscreen QPA
substitution the HMI uses, with an empty own log; nothing owns the D-Bus
name; the unit is absent from the lane's unit pack.

Precedent for emulator-side shims on this exact process: T-CARPLAY-7
already ships an opt-in runtime `LD_PRELOAD` guest shim
(`emulator-rt/guest-src/nac_carplay_profile.c` + host table
`tools/carplay_profiles.py`) that adjusts only the four display-prop numbers
the shipped AL declares — no shipped bytes edited. The staged S1/S2 boundary
below uses the same pattern class (runtime/injection side, labelled).

---

## 3. Path (a) — virtualized/simulated phone-side harness

### 3.1 The minimum mock/shim boundary (staged; no Apple keys anywhere)

The target for the *minimum* boundary is D6's wording: **service ownership +
real CarPlayApplication UI state ("no phone connected"-class state), all
pixels shipped**. It does **not** need USB, a phone, or MFi:

1. **S1 — service activation (emulator-side, allowed).** Make
   `ovip-sys-conn-carplayapplication.service` startable in the stock lane:
   either add the shipped unit file to the lane's curated unit pack
   (`emulator-rt` initramfs sidecar territory, the same place the stock
   sidecar already injects runtime files) or start the shipped binary +
   adaptor plugin directly as the existing `NAC_FULLOS_CARPLAY_DIRECT`
   diagnostic does. Success marker: D-Bus
   `com.ovip.carplay.CarPlayQtService owner=<pid>` (name requested lazily by
   any QDBusInterface client, or registered at app construction).
   *Unknown to observe:* whether registration also needs the
   `unfocussed.target` dependency chain or the D-Bus policy file's user
   match — the first witness run answers this (§5).
2. **S2 — availability gate (mock data through the real mechanism).** The
   app gates itself on `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000` read via the real
   PCL/persistency service (and the SSW coding path). The G8-compliant mock
   is a persistency fixture through the real persistence interface — the
   same pattern as the Media provider / climate configuration fixtures; it
   never writes telecoding on anything, emulator-side only, labelled. Gate
   evidence: the shipped log lines flip from `CarPlay session is not
   enabled` to the enabled path.
3. **S3 — UI state.** With 1+2, the app should reach its real
   "CarPlay not connected" state through the shipped QML — the D6 slice.
   Verify via the existing frame/marker oracle, no host-drawn UI.

Only **beyond** that does the USB/MFi layer matter:

4. **S4 — a real session in the emulator.** Needs, in dependency order:
   a QEMU **UDC (device-mode) chipidea endpoint** backed by FunctionFS, so
   the guest's `g_ffs` sees a bus peer; a **phone-side simulator** on the
   other end (§3.2); and an iAP2 session that survives the missing MFi
   coprocessor. This is wireless-plan §6 PH-2 — real device-model work,
   sized above the (host-side) usb-overflow model, and the MFi wall applies:
   the guest's `libiap.so` expects its coprocessor to answer authentication
   challenges. Orangecar's phone side *accepts the accessory certificate
   blindly*, which may let a session proceed despite the accessory side
   being unauthenticated — **hypothesis, not a claim**; the first session
   attempt must record where `libiap` stops.
5. **Fallbacks if the UDC model is deferred** (feasibility note §4b/4c):
   protocol-library bench (extracted `libiap.so`/NCM consumers in a Linux
   chroot), or a loopback simulator-pair validation of the measurement
   tooling.

### 3.2 Public phone-side simulators (from `notes/carplay-research-2026-11-28.md`)

| Project | Side | Credential need | Fit for this boundary |
|---|---|---|---|
| `sbuysse/orangecar` | phone/TX (pretends to be an iPhone), wired USB (role switch, iAP2, CDC-NCM, RTSP/AirPlay, H.264, HID) | **no MFi, no jailbreak**; accepts the car's certificate blindly | best harness candidate; end-to-end proven in a real Jaguar F-PACE; plugs in at S4 behind the UDC model (PH-0 vendoring/PH-1 protocol bench) |
| `vieiraricardo/carplay-rs` (`--simulate-iphone`) | RX + self-test | Apple certs (`identity.pk8`, `certificate.p7b`) or an MFi chip for a real session; **not included** | protocol reference for iAP2/NCM/usbmux/AirPlay; its self-test mode suits the S4 fallback bench |

Licence/red-line (unchanged): GPL-3.0 / Apache-2.0 vendoring decision is
owner-owned (wireless plan §6 PH-0); no Apple identity, no dongle
credentials, no MFi bypass.

### 3.3 What path (a) does NOT deliver

No real-phone session (needs MFi + a UDC model + owner iPhone, CP-OD6), no
wireless (no radio in the emulator), no widescreen native to the AL (it
knows only 7SD/7HD screen types; the separate T-CARPLAY-7 display-profile
shim adjusts the declared display props but is not a native wide type),
no "newer CarPlay" in the unit's own stack. It delivers: service ownership,
real app state, protocol-level receive-path coverage, and latency/PCAP
measurement evidence — measurement, never a fake screen.

---

## 4. Path (b) — real iPhone USB passthrough on macOS

### 4.1 What the installed build supports (measured, §1)

- `usb-host` **is** compiled in with the libusb Darwin backend
  (libusb-1.0.30, IOKit-linked). If the owner plugs an iPhone in, it would
  be addressable, e.g.:
  `qemu-system-arm -M sabrelite … -device usb-host,hostbus=<b>,hostaddr=<a>,vendorid=0x05ac,bus=usb-bus.0`
  (bus/addr from `system_profiler SPUSBDataType`; all these tokens fit the
  `NAC_QEMU_EXTRA` grammar, so it can be attempted only through the gate).
- `usb-redir` is **not** compiled in → the spice-usbredir route is closed
  on this build.
- Every downstream bus the guest has (`usb-bus.0..3`) belongs to a
  **host-mode** `usb-chipidea` model.

### 4.2 Constraints and why the verdict is "not feasible end-to-end"

1. **Role inversion — hard blocker.** CarPlay wired on this unit is
   gadget-mode: the NAC is the USB device (`g_ffs`/FunctionFS + NCM, role
   switch), the iPhone is the host that enumerates it. Passthrough with
   `usb-host` attaches a real device *to the guest's downstream bus*, i.e.
   the guest is the host and the iPhone a device. The guest's `g_ffs`/NCM
   stack is never engaged; nothing CarPlay-related executes. There is no
   QEMU UDC model to fix this today, and a UDC model alone still would not
   attach a *physical* iPhone — the Mac side would additionally need to
   present itself as a USB device toward the iPhone (a usbip-class
   gadget-proxy research project, not a config exercise).
2. **macOS device-access constraints — practical blockers, honestly
   untested here** (no iPhone attached during this session):
   `com.apple.usbmuxd` runs as the system manager of Apple devices and
   holds Apple-proprietary interfaces; libusb coexistence with usbmuxd on
   iOS devices is a known conflict source, and Apple-protected access
   classes on modern macOS can require explicit consent/entitlements.
   Under TCG, isochronous/isoc-buffered CarPlay video (`isobufs`/`isobsize`
   properties exist but nothing guarantees Darwin isochronous viability at
   CarPlay bitrates) is not realistic.
3. **MFi coprocessor — hard blocker, role-independent.** Even with a
   perfect transport, the guest's `libiap.so` needs its MFi coprocessor
   (I2C) to answer iAP2 authentication; the emulator has no coprocessor
   model, and bypassing MFi is out of scope by standing constraint.

### 4.3 Verdict

Real-iPhone passthrough into this QEMU cannot reach the CarPlay stack on
macOS, and no combination of flags changes that: the blocker is the missing
device-mode controller model plus the missing MFi coprocessor, not
permissions. The only useful `usb-host` passthrough on this Mac today is
**guest-host-mode** work (mass-storage, HID, serial — the extra-SD lane
already proves the pattern). Phone-side protocol work goes through path
(a) S4 instead. Keep the `usb-host` attempt as a documented non-goal; if
the owner wants a real-phone session ever, the honest route is the owner
bench (dongle in front of the real unit, CP-OD7/CP-OD8) — never the
emulator.

---

## 5. Next gated witness step (one step, no QEMU run made in this session)

**W-CARPLAY-S1 (P5a/D6 slice): stock-lane CarPlay service-ownership witness.**

Goal: observe, with shipped binaries only, whether
`com.ovip.carplay.CarPlayQtService` gains a live owner and which process
registers it, and capture `CarPlayApplication`'s own log at the availability
gate.

Shape (mirrors the mac1–mac3 procedure + the CWH marker discipline):

1. `NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<n> NAC_RT_SMP=1
   NAC_FULLOS_QUIET=1 sh tools/qemu_gate.sh python3 tools/stock_full_boot.py
   --with-display --timeout 600 --evidence evidence/carplay-service-owner-<date>-slot<n>/`
   — keep the existing `NAC_FULLOS_CARPLAY` direct-run diagnostic in
   `emulator-rt/guest/stock-overlay/report.sh` enabled (it is already the
   default-on background diagnostic).
2. In the same run, via the stock-lane `--diagnostics` `extra.cmd` loop
   (no chroot), run a read-only sweep and echo one marker per line:
   - `CPS1 DBUS_NAMES <names>` — full system-bus name list; does
     `com.ovip.carplay.CarPlayQtService` appear, with which owner pid;
   - `CPS1 PROC_MAPS <pid> libCarPlayQtService.so|libCarPlayDBusSvcAdaptorPlugin.so`
     — which live process has either library mapped;
   - `CPS1 UNIT state=<systemctl status of the unit, expect not-found>`
     and `CPS1 UNFOC <unfocussed.target reached?>`;
   - `CPS1 IAP_DEV <ls /dev + i2c dev presence>` — record the absence of the
     MFi coprocessor node for the record.
3. Acceptance for the slice: `owner=<pid>` on the bus name **or** a mapped
   `libCarPlayQtService.so` in a live process, plus the app's gate log line
   captured — each outcome labelled claim/no-claim per the standard rules
   (`snapshot=on`, rootfs sha256 before/after, no unit-pack edit without its
   own commit).
4. Only if the owner appears: next step is the S2 persistency fixture
   (emulator-side, real PCL interface) and the D6 "not connected" frame.

This step needs **no USB, no phone simulator, no MFi keys** and closes the
"find who provides the service" question that `evidence/carplay-stock-mac1`
left open; S4 (UDC model + orangecar) stays gated behind its PH-0
owner decision, unchanged from the wireless plan.

---

## 6. Consistency with prior decisions

- Does not contradict `notes/CARPLAY-FEASIBILITY-2026-11-27.md` (verdicts
  7a–7c unchanged); it adds today's measured QEMU/host facts and the staged
  S1–S3 minimum boundary.
- Sits beside (not on top of) `notes/carplay-wireless-harness-plan-2026-12-06.md`
  — different leg: that plan exercises the DIPO/Bonjour IP path; this plan's
  §3 exercises the service/UI and (later) wired-gadget path. PH numbering
  and licence red-lines stay theirs.
- Honesty flags unchanged: `vehicle_tested=false`, `installable=false`,
  `installability_verified=false`. No STATUS file edited (lead-owned).
