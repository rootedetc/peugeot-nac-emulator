> **Historical — superseded 2026-11-27.** Current goals: `GOALS.md`. Current status: `notes/STATUS-2026-11-27.md`. Doc map: `notes/INDEX.md`. Kept for evidence/context; do not plan from this file.

# HANDOFF PROMPT — paste this to another AI model

> **Current state (2026-11-22 late session): the emulator goal is COMPLETE as
> far as safely possible.** The real HMI renders at the car's WHD 1920x720
> geometry (UiKit `category=WHD(2)`), is clickable, has a payload page, and
> factory carousel tiles now run the genuine stock navigation chain on the Qt
> GUI thread. What remains unproven is documented (factory WHD sidebar
> *pixels*, the visible app switch, on-car deployment). Full details:
> **`HANDOFF.md`** at the workspace root (read it first),
> `nac-exploit-lab (private)`, `nac-exploit-lab (private)`,
> `notes/REALTIME-EMU.md`, `notes/NAC-CAROUSEL-INPUT-ABI.md`.

```
CONTEXT: Peugeot 208 NAC Wave 3 HW / Wave 4 SW 44.07.33.32_NAC-r0 reverse-
engineering + emulation project on macOS. Workspace:
/Users/marko/Documents/peugeot (only this dir + /tmp writable).

READ FIRST: HANDOFF.md (authoritative current state + gotchas + file index),
then nac-exploit-lab (private) and nac-exploit-lab (private).

GOAL (achieved in the emulator, do not re-derive):
  1. the real firmware boots fully: kernel + rootfs -> genuine Peugeot welcome
     -> factory MenuPopup_GeneralMenuLogic carousel at WHD 1920x720;
  2. carousel tiles (Media / Navigation / Phone / Apps / Drive) run the genuine
     stock GUI-thread navigation: setFocusIndex + activateCurrentFocusItem ->
     BaseButton::activate -> its QTimer -> released/clicked -> QML onClicked ->
     CCarouselHandler::applicationChanged;
  3. the bottom-left tile opens SETTINGS / PATCHES & PAYLOADS (9 rows, EMU-ONLY
     candidates included) and toggles really run guest scripts;
  4. host mouse clicks in the emulator window are emulated as touches, and
     clicks work minutes after boot (idle HMI).

ONE-COMMAND RUN / PROOF (each boots one QEMU; run them one at a time):
  cd /Users/marko/Documents/peugeot
  ./run-emu.sh                  # interactive, WHD default (TCG boot several min)
  ./run-emu.sh 800 480          # SD diagnostic
  ./run-nav-test.sh             # -> "NAV WITNESS PASS", exit 0
  ./run-whd-test.sh             # -> "WHD WITNESS PASS", exit 0 (category=WHD)
  ./run-menu-test.sh            # -> "MENU WITNESS PASS", exit 0
  ./run-payload-test.sh         # -> "PAYLOAD WITNESS PASS (real)", exit 0
  ./run-carousel-test.sh        # older witness, must still print "WITNESS PASS"
  /usr/bin/python3 tools/test_viewer_input.py   # fast host-input regression
  NAC_RT_MINIMAL=1 /usr/bin/python3 tools/prepare_rt.py   # rebuild initrd only

KEY FIXES ALREADY MADE (do not re-diagnose):
  a) clicks were only delivered from eglSwapBuffers, and the factory HMI stops
     swapping when idle -> socket thread acts on menu/nav requests immediately;
     raw Qt mouse injection stays GUI-thread/validated-window only.
  b) native tile navigation had no GUI-thread tick while the scene was idle.
     Fix: the NACI socket thread posts a stock QWindow::requestUpdate() on the
     validated carousel window; the GUI thread renders one frame, swaps, and
     eglSwapBuffers drains the nav slot (NAC_MENU_NAV_WAKE). Never use
     QTimer::singleShot(ms, 0, slot) - it crashed QTimerInfoList::activateTimers
     (NAC_RT_HMI_EXIT=139). The sendPostedEvents hook is a worker-thread
     fallback only (NAC_MENU_NAV_NOT_GUI_THREAD).
  c) the 1920x720 display is genuinely WHD. The trace helper used to label the
     enum wrong: UiKit DisplayCategory is SD=0, HD=1, WHD=2, HD9=3 (decoded from
     libdeclarative_uikitplugin; loadDefault: SD 800x480, HD 1280x768,
     WHD 1920x720, HD9 1280x720). So the marker now reads category=WHD(2).
  d) 4.1 MB frames: guest send timeout is 3 s and one reconnect+resend retry is
     made; host witnesses memoise the 1.4 M-pixel scan or the TCP poll starves.

WHERE TO CLICK (SD 800x480 source coords; mapped by x*W/800, y*H/480):
  carousel bottom-left tile (x 0..310, y 320..480, e.g. 155,400) -> payload page;
  other carousel tiles -> stock navigation (Media/Nav/Phone/Apps/Drive);
  payload rows y = 78 + i*38 (9 rows, height 34) -> apply/revert;
  BACK x >= w-120, y 14..50 (e.g. 740,30) -> carousel.
  At the default WHD 1920x720: bottom-left tile x 0..744, y 480..720; rows start
  y=117 pitch 66 height 60; BACK x >= 1632, y 21..75.
  NOTE: this firmware labels the bottom-left tile "Climate"; the emulated
  general menu has NO dedicated Settings tile. The payload page IS the
  SETTINGS section.

HONEST LIMITS (never overclaim):
  - factory WHD sidebar PIXELS are unproven: the status bars register
    (NAC_RT_STATUSBAR_REGISTER LW/RW) but the class-verified attach is
    Image_QMLTYPE_0 (NAC_RT_STATUSBAR_ATTACH_MISMATCH), no status-bar window
    renders, and the stream is one window's surface. Do not draw fake sidebars.
  - a tile activation does not show the Media/Phone screen: applicationChanged
    runs, ONOFF_0017_PleaseWait appears, then nothing (no target app process).
  - the payload page is rendered by our bridge (bitmap font) inside the real HMI
    process; it is not the vehicle's settings QML plugin.
  - no AA/CarPlay frame is expected (no phone/decoder/USB session); the payload
    lane proves verification/bind/cfg/marker/revert only.
  - all offsets are pinned to 44.07.33.32; nothing here is vehicle-tested
    (vehicle_tested=false, installable=false).

HARD-WON GOTCHAS (see HANDOFF.md section 6 for the full list):
  - never link guest binaries with -z now (eglibc 2.18 ld.so segfault);
  - never interpose QOpenGLContext::swapBuffers (2-arg member, crashes HMI);
  - initrd TRAILER!!! must be cut; add busybox + applets; enter-guest.sh has
    no shebang and must wait for /dev/mmcblk*;
  - no usb-serial on sabrelite HS ports -> FEC ethernet + slirp;
  - serial reader must use os.read(fd); one QEMU at a time (lock file);
  - native AppKit viewer, not Tk (Tk paints white); Stage Manager may group it;
  - UiKit plugin is dlopened LOCAL scope: RTLD_NEXT hooks silently swallow the
    stock chain; resolve via dlopen(RTLD_NOLOAD);
  - handleMouseEvent derefs its QWindow before queueing -> validate against
    topLevelWindows() (Data+8/+12/+16, address-only compare) on every use;
  - stock BaseButton::activate() must run on the GUI thread (QTimer);
  - payload scripts run inside the HMI's chroot, but /proc/mounts reports the
    namespace path (/mnt/root/...) -> mount checks must match the suffix;
  - TCG is slow (minutes per boot); don't run two QEMU instances.

IF YOU ARE ASKED TO EXTEND IT, the open items are fidelity only
(HANDOFF.md section 9): factory WHD sidebar composition or completed status-line
services; visible app switch; simulate the real winston -> InputEvents touch
channel; ambiance tile icon art; stock-systemd boot completeness; snapshot-based
fast resume. On-car deployment (payload-menu/ agent via the USB-serial root
exploit) is still future work and must be bench-tested first.
Safety invariants: NO NAND/eMMC flashing, NO unsigned SWL, NO bootloader/OCOTP
writes; everything runtime-only and power-off reversible.
```
