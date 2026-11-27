> **Historical — superseded 2026-11-27.** Current goals: `GOALS.md`. Current status: `notes/STATUS-2026-11-27.md`. Doc map: `notes/INDEX.md`. Kept for evidence/context; do not plan from this file.

# PROJECT STATUS — NAC Wave 3/4 runtime script page (updated 2026-11-22)

**Read `HANDOFF.md` (workspace root) first** — it is the authoritative current
state, gotchas, file inventory and verification evidence. This file is the
high-level status summary.

## ✅ Current state: emulator goal complete

The emulator now boots fully (Peugeot welcome → factory carousel) **and** is
clickable with the host mouse: real clicks are streamed as NACI and injected as
genuine Qt touch/mouse events (`NAC_RT_INJECT ... via=carousel`). The root cause
of "gets to the menu but I can't click anything" was that input was delivered
**only from `eglSwapBuffers`** and the HMI stops swapping once the static menu
is idle; in `NAC_RT_PAYLOAD_MENU=1` mode clicks are handled and frames streamed
on the socket thread (see `nac-exploit-lab (private)`).

Clicking the factory carousel's **bottom-left tile** opens a native-looking
`SETTINGS / PATCHES & PAYLOADS` page inside the real HMI process; 7 rows
apply/revert emulator-safe scripts in the guest, with ON/OFF pills and a status
line; BACK returns to the carousel. One command: `./run-emu.sh`. Automated
verification: `./run-menu-test.sh` → `MENU WITNESS PASS` (exit 0). The older
`./run-carousel-test.sh` stock-activation witness still passes.

## ✅ Done and verified (full history)

- **Firmware fully reversed**: 44.07.33.32 SWL decrypted, UBIFS rootfs unpacked, 17 key libs decompiled (swl-manager, libswlprodext, libsecuUtils, sem_dm_server, libCarPlayAL, usbserial/pl2303, …).
- **Device-model milestone proven in lab**: kernel 3.10.53 missing upstream fix d979e9f9ecab → `usb_serial_probe()` stack overflow via fake PL2303 (26 bulk-IN endpoints, raw_gadget on a Pi) → `call_usermodehelper("/bin/sh")` → root. Repo: jcmfernandes/psa-nac-usbserial-overflow. Guest scripts ready: reboot-test, splash, sed passwd, telnet :23, cfg writer.
- **Signature chain proven**: SWL = S/MIME enveloped-only; HashList SHA-256 verified; leaked key decrypts only — **no signed custom firmware possible** (by design of the project: we don't need it).
- **Real-time UI emulation works on this Mac** (QEMU sabrelite + Mesa softpipe + minimalegl pbuffer, frames streamed over slirp TCP to a **native AppKit** viewer with mouse-as-touch). Gotchas in `notes/REALTIME-EMU.md` / `HANDOFF.md` (no `-z now`, no swapBuffers interposition, no usb-serial on HS ports, initrd TRAILER cut + busybox, rw rootfs mount, `os.read` serial reader).
- **The genuine factory UI is visible AND interactive**: the real `HMIInternalApplication` renders the factory Peugeot splash and the genuine `MenuPopup_GeneralMenuLogic` carousel (`HMI_2115`) with Pixel-universe assets. Mouse-as-touch clicks are delivered into the real carousel window; the older witness also drives the stock `BaseScreen`/`BaseButton` activation chain through to `CCarouselHandler::applicationChanged(int)`. Full technical record with addresses/ABI facts/evidence: `notes/NAC-CAROUSEL-INPUT-ABI.md`. This is the factory HMI under the diagnostic initramfs/chroot — **not** a stock-systemd boot.
- **Interactive script page (`NAC_RT_PAYLOAD_MENU=1`)**: socket-thread input, bridge-rendered SETTINGS page, 7 emulator-safe guest scripts, BACK, automated witness. `nac-exploit-lab (private)`.
- **Patch knowledge**: fullscreen AA/CarPlay via ScreenAreas.ini + `/home/root/cfg` keys (libAndroidAutoAppLogic) or Steprant .so swap (hash-verified in `patched/`); CarPlay-over-BT exists in firmware (conn_WLAN, telecoding 2108 DZR); browser channel URL_PSA (zone 0110, OBD diag, NAC key D91C) runs JS in NAC WebKit with WebPortal API.
- **On-car `payload-menu/` artifacts built and host-tested**: `nac_menu_agent` (zig → ARM32, undefined symbols verified against firmware libc/libdl), 7 guest-script JSONs + idempotent scripts, ES5 `menu.html`, 97-byte `URL_PSA` bootstrap, telecoding store pinned (`ERG_OVIP_URL_PSA`, `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000` via `libpersistence_client_library.so.7`). WS/JSON host functional test passed. `nac-exploit-lab (private)`, `payload-menu/README.md`.

## ⏳ What remains — ON-CAR / fidelity only (emulator side is done)

Concept (user-approved): after the device-model milestone reaches root on the car, deliver the
agent + menu page into the native UI. Everything lives in tmpfs/RAM — power-off
reverts everything. No NAND, no SWL, no bootloader writes, ever.

- [ ] Run `payload-menu/test_in_emulator.sh` (and `--full-hmi`) on this Mac — agent + WS + cfg-toggle verification in QEMU; the emulator integration above uses separate emulator-safe scripts, so this is still a useful check of the real agent.
- [ ] On a **bench** Wave 3/4 unit: passive UART boot log, dump SPI-NOR + NAND, `flash_otp_dump` after root, establish full recovery before any write.
- [ ] On the car (only after bench works): Pi + `nac_pwn.py reboot` (chain test, with someone watching) → `splash` → `sed`/`telnet`; run `run-menu.sh`; verify the menu in Connected Apps; toggle guest scripts; **restore URL_PSA**; power-off verify stock.
- [ ] Fidelity: simulate the real winston → `InputEvents` command channel; make the master→HMI app-switch visible; verify ambiance tile icon art; complete the stock-systemd boot; snapshot-based fast resume.

Historical planning sections (WebPortal `HMI.WebBrowser.show` menu, OBD
telecoding, unionfs overlay) are kept in `notes/EMULATION.md`,
`notes/PHASE2.md` and `nac-exploit-lab (private)`; they describe the on-car plan,
which was never executed.

## Safety invariants (unchanged)

No NAND/eMMC flashing, no unsigned SWL, no bootloader/OCOTP. Everything
runtime-only (tmpfs/unionfs/cfg/telecoding/browser). Power-off = clean stock
system. Test on a salvage bench unit first; never flash modified SWL; never run
it on a moving vehicle.
