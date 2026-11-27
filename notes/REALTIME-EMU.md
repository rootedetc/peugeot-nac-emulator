# REALTIME-EMU — live emulated NAC UI on macOS (mouse-as-touch)
Date: 2026-11-22. Target: NAC Wave 4 `44.07.33.32_NAC-r0` (Continental OVIP, i.MX6 ARM32, kernel 3.10.53) in QEMU 11.1.3 (`-M sabrelite`) on this Mac. Goal: real-time emulated touchscreen UI with host mouse as touch, to test `patched/` UI patches live.

## Run the visible emulator

```sh
cd /Users/marko/Documents/peugeot
./run-emu.sh                                     # FULL interactive build: real firmware boot,
                                                 # Peugeot welcome -> factory carousel, live
                                                 # mouse-as-touch, Settings -> Patches & Payloads.
                                                 # DEFAULT DISPLAY: WHD 1920x720
./run-emu.sh 800 480                             # SD diagnostic (older 800x480 layout)
./run-emu.sh --scale 1                           # 1:1 window (default --scale is 2)
./run-carousel.sh                                # same thing (interactive target)
./run-whd-test.sh                                # WHD witness (WHD WITNESS PASS)
./run-menu-test.sh                               # automated end-to-end witness (MENU WITNESS PASS)
./run-nav-test.sh                                # native carousel navigation witness (NAV WITNESS PASS)
./run-payload-test.sh                            # AA-candidate payload lane witness (PAYLOAD WITNESS PASS)
./run-carousel-test.sh                           # older stock-activation witness (3 tiles, PASS/FAIL)
./run-visible-emu.sh                             # offline menu in firmware QtWebKit
./run-visible-emu.sh --mode probe                # EGL/GL colored-bar smoke test
NAC_RT_TRACE_HMI=1 NAC_RT_PEUGEOT_WELCOME=1 ./run-visible-emu.sh --mode hmi   # splash only
```

### Verified status (2026-11-22 final session, this Mac)

| Witness / fact | Result | Evidence |
|---|---|---|
| `./run-nav-test.sh` | **NAV WITNESS PASS** (4/4 GUI-thread deliveries, `applicationChanged 0->3`, no crash) | `/tmp/nav-test-oct.log`, `/tmp/nac-visible-av9ggkct/console.log:549-633` |
| `./run-whd-test.sh` | **WHD WITNESS PASS** (1920x720 pbuffer/presented surface, UiKit `category=WHD(2)`, carousel, scaled page, toggle/BACK) | `/tmp/w-whd3.log`, `/tmp/nac-visible-wjgm9wi8/console.log:482-553`, `/tmp/nac-whd-*.ppm` |
| `NAC_RT_W=800 NAC_RT_H=480 ./run-menu-test.sh` | **MENU WITNESS PASS** | `/tmp/w-menu2.log`, `/tmp/nac-visible-p5al546f/console.log` |
| `NAC_RT_W=800 NAC_RT_H=480 ./run-payload-test.sh` | **PAYLOAD WITNESS PASS (real)** — candidate bind + cfg + marker, then true in-guest revert (stock sha, `MOUNT=0`) | `/tmp/w-payload5.log`, `/tmp/nac-visible-vb4gh2ie/console.log:558-591` |
| `./run-carousel-test.sh` | **WITNESS PASS** (legacy stock-activation path, real AppKit window capture) | `/tmp/w-carousel2.log`, `/tmp/nac-visible-e7kb4x14/console.log`, `/tmp/nac-carousel-macos-window.png` |
| real-window compositor + real status bars | **implemented & runtime-verified**: real `Pixel_hd` art staged, stock `ScreenManager::requestShow` loads/attaches `LWHDScreenUILogicZ5_QMLTYPE_7`/`RWHDScreenUILogicZ5_QMLTYPE_33`, compositor places real windows at `[WHD]` geometry; click test `NAV_RESULT ok=1` + guest script apply/BACK PASS | `notes/REAL-COMPOSITOR.md`, `/tmp/t2e.log`, `/tmp/nac-visible-5eyxxc4e/console.log:404-585`, `/tmp/nac-visible-ox9mc3a0/console.log:563-574` |
| factory WHD sidebars | **unproven** — bars register; class-verified attach = `Image_QMLTYPE_0` (mismatch); no status-bar window renders | §"Sidebars" above, `NAC_RT_STATUSBAR_ATTACH_MISMATCH` |
| visible app switch after a tile activation | **not expected** — `ONOFF_0017_PleaseWait` appears, target app not running | `nac-exploit-lab (private)` §8.1 |

### Display geometry: WHD 1920x720 is the default

The emulator now boots the HMI at the car's real geometry. `ScreenAreas.ini`
defines four categories; WHD is the one with the two 320px sidebars:

| Category | Resolution | `FULLSCREEN` rect |
|---|---|---|
| SD | 800x480 | `@Rect(0 0 800 480)` |
| HD | 1280x768 | `@Rect(0 0 1280 768)` |
| HD9 | 1280x720 | `@Rect(0 0 1280 720)` |
| **WHD** | **1920x720** | `@Rect(320 0 1280 720)` (both status bars are `@Rect(320 0 1280 720)`) |

What follows `NAC_RT_W/H` (default **1920/720**): the EGL pbuffer
(`NAC_RT_PBUFFER_CREATED=1920x720`), the private Xvfb screen
(`${NAC_RT_W}x${NAC_RT_H}x24`), the streamed `NACF` frames (4.1 MB/frame, well
inside the viewer's 24 MB cap), the viewer window (`--scale 2` = half size by
default now), the bridge's script page and every witness's click mapping.

What does **not** need an override: the factory QML. `ScreenInfo::setResolution`
matches the QScreen size against `UiKitSettings::screenResolutions()`, whose
built-in table (`UiKitSettings::loadDefault`, decompiled) is **"SD" 800x480,
"HD" 1280x768, "WHD" 1920x720, "HD9" 1280x720**. The stored
`ScreenInfo::DisplayCategory` enum is **SD=0, HD=1, WHD=2, HD9=3** (the .rodata
literals `SD/HD/WHD/HD9` at file vaddrs `0x58b9c/0x58ba0/0x58ba4/0x58ba8` are
compared in that order; see `decomp/uikit_declarative.c`
`ScreenInfo::setResolution`, decomp addresses are +0x10000 because of the Ghidra
image base). A 1920x720 surface therefore selects **WHD(2)** *by itself* — an
earlier note in this file mislabelled the enum as `WHD(3)`/`HD9(2)`; that was a
bug in the trace helper's name table, fixed 2026-11-22 (§ below). There is no
environment variable for the category — `UIFwkTelecoding_*` appears in no
firmware binary or QML of this rootfs, so such an override would be dead code
(checked; not shipped). The bridge logs what Qt reports
(`NAC_RT_SCREEN_INFO ... geometry=1920x720`) and what UiKit resolved
(`NAC_RT_SCREENINFO category=WHD(2)`) so the selection is measured, not assumed.

`NAC_RT_SCREEN` (default `all`) controls **whether the two window surfaces this
HMI can create get equal sizes**. `all` keeps the pre-WHD single-geometry
behaviour and is the safe default; `primary`/`cluster` are an opt-in experiment
that gives non-primary surfaces `NAC_RT_CLUSTER_W/H` (1280x720). Do not flip it
without `NAC_RT_SCREENINFO` markers: the category is decided by whichever
`ScreenInfo` is constructed last.

### Boot plan D1 (display services)

`rt-start.sh` starts, in order: `DispMgrDaemon` → `DisplayConfigurationService`
(the stock `ovip-core-ssw-display-config.service`, skipped when
`/run/prohibit_service_start` exists) → waits for
`com.contiautomotive.DisplayManager` → `SurfaceManager`. Both waits are bounded
and **non-fatal**: a missing service logs `NAC_RT_DISPCFG_FAIL` /
`NAC_RT_DISPMGR_TIMEOUT` and the boot continues exactly as before, so the
existing witnesses cannot regress because of them. Opt out with
`NAC_RT_DISPCFG=0` / `NAC_RT_DISPMGR_WAIT=0`.

### Sidebars (milestone 2): registration observed, pixels NOT proven

Observation hooks emit `NAC_RT_STATUSBAR_REGISTER side=LW|RW
name=STATUSBAR_LEFT|RIGHT`, `NAC_RT_STATUSBAR_ATTACH side=... class=...
item=... window=...`, `NAC_RT_SCREENAREA zone=N ...` (from `ZoneManager::show`)
and `NAC_RT_SCREENINFO stage=... category=WHD(2) resolution=WxH` (read-only
`ScreenInfo` getters resolved through a `dlopen(..., RTLD_NOLOAD)` handle — no
local-scope symbol is interposed).

**Measured 2026-11-22/23:** at 1920x720 the two status bars do register
(`NAC_RT_STATUSBAR_REGISTER side=LW` / `side=RW`), but the attach hook now
verifies the attached item's real `QMetaObject` class and reports
`NAC_RT_STATUSBAR_ATTACH_MISMATCH side=LW class=Image_QMLTYPE_0` — i.e. the
first window attach after the registration is the welcome *image*, **not** the
`LWHDScreenUILogicZ5`/`RWHDScreenUILogicZ5` bar (an earlier version of this
hook printed `NAC_RT_STATUSBAR_ATTACH side=LW name=LWHDScreenUILogicZ5` there,
which was a false attribution; fixed). No separate status-bar window ever
renders in the diagnostic boot, and the streamed frame is one QQuickWindow's
surface snapshot (the diagnostic boot gives every window the full 1920x720
pbuffer), so **factory WHD sidebar pixels are not captured and milestone 2
stays unproven**. `run-whd-test.sh` prints the honest
`WHD WITNESS NOTE: ... factory WHD sidebar *pixels* remain unproven
(milestone 2)` and does not claim a sidebar. What *is* proven is the UiKit
category: `NAC_RT_SCREENINFO ... category=WHD(2)` (enum corrected — see the
display-geometry section above).

**Interactive script page (2026-11-22, `NAC_RT_PAYLOAD_MENU=1`):** `./run-emu.sh`
boots the real firmware HMI, shows the genuine Peugeot welcome and factory
`MenuPopup_GeneralMenuLogic` carousel, and accepts real host mouse clicks as
touches. Clicking the carousel's **bottom-left tile** (x 0..310, y 320..480 of
the SD 800x480 layout — x 0..744, y 480..720 at WHD 1920x720; labelled
"Climate" in this build — the emulated general menu has no dedicated Settings
tile) opens a native-looking
`SETTINGS / PATCHES & PAYLOADS` page rendered inside the HMI process; clicking a
row applies or reverts that guest script in the guest and the ON/OFF pill plus status
line update immediately; **BACK** returns to the factory carousel. Other tiles
show a hint. See `nac-exploit-lab (private)` for the architecture, why input is
handled on the stream thread, and the honest limitations.

**Reverse-engineering record:** every address, Qt/ARM ABI fact, the stock input
architecture (why raw QML mouse events never reach the tiles), the interposition
rules (including the local-scope `dlsym(RTLD_NEXT)` trap that silently broke the
stock chain), the uikit activation chain, the `applicationChanged` witness, and
the evidence index are in **`notes/NAC-CAROUSEL-INPUT-ABI.md`**. Read that file
before touching `nac_stream_bridge.c` or `nac_hmi_trace.h`.

Run one at a time. The runner builds the initrd with `tools/prepare_rt.py`, reserves a free `127.0.0.1` port **before** boot, starts `tools/qemu_rt3.py`, and opens the native macOS **NAC Viewer** (AppKit, compiled with Apple's `swiftc`). Close the window or press Ctrl-C to stop that VM. If Stage Manager groups it off to the left, select the NAC Viewer tile. `--tk` retains the legacy viewer for diagnostics only; Aqua Tk 8.5 decoded and saved the frame on this Mac but its actual window still painted white. `--skip-build` reuses the current initrd; `--scale 2` halves the display size; `--snapshot /tmp/nac.ppm` saves the latest successfully displayed frame without using macOS Screen Recording. The runner prints a fresh `/tmp/nac-visible-*` directory containing `console.log`, `qemu-stderr.log` and `qmp.sock`. `--console-commands` opts into the local `extra.cmd` diagnostic file in that directory; it is not needed for mouse input.

In **portal** mode, click the **Display** or **About** tab. Host mouse events travel back over the same socket as NACI and become Qt mouse events in the guest. This mode uses the firmware's own Qt 5.5/QtWebKit in QEMU to render the bundled offline menu. It does **not** start the vendor WebPortal service, use URL_PSA, or run vehicle guest scripts. **hmi** mode with the `run-emu.sh`/`run-carousel.sh` diagnostics now DOES show the real factory Peugeot welcome and the genuine clickable carousel (with the Settings/script page) — but it is still the diagnostic initramfs/chroot, not a stock-systemd boot; see `HANDOFF.md` and `nac-exploit-lab (private)`. **Probe** mode runs only the finite GL smoke test and holds its last bars after disconnect; the bars are not interactive.

The viewer distinguishes **No frame received** (booting/listener/transport) from **Black frame received** (the guest really sent a black image). It keeps the last complete frame even if the guest closes right after transmitting it, accepts reconnects, and sends input only to the connection that supplied the displayed frame. Do not put a separate `dump_multi.py` listener on the viewer port; use `--snapshot` instead. If an old QEMU from a previous launcher is still running, stop it before booting a new one. Probe and stock HMI can be slow under TCG; look at the printed console log instead of opening another console client.

**End-to-end witness (2026-11-22, this Mac):** probe mode reached `NAC_EGL_CAPTURE_STATE_OK` and completed swaps `0`–`7` with exit 0. The Tk viewer saved an 800×480 RGB frame with range 0–255. In portal mode, Tk displayed frame 0, then a test-generated Tk click at `(400,182)` exercised the normal viewer bindings. The guest logged `PORTAL_MOUSE=1,400,182` and `PORTAL_MOUSE=2,400,182`; frame 1 showed **Display selected** with 153,291 of 384,000 pixels changed (panel `#24554e` → `#304876`). This was a Tk event test, not a physical desktop click or macOS screen recording. Artifacts: `/tmp/nac-visible-portal-before.png`, `/tmp/nac-visible-portal-after.png`, and `/tmp/nac-visible-e326pbcq/console.log`. Separate viewer tests: `NAC_VIEWER_TEST_TK=1 /usr/bin/python3 tools/test_rt_viewer.py` (four passed).

**macOS window recheck:** `/usr/sbin/screencapture -x -o -l WINDOW_ID` showed the full-size Tk window white after the guest sent frame 0. Switching the default frontend to AppKit fixed that: a real WindowServer capture of the relaunched **NAC Viewer** showed the menu, including its tab labels and green Welcome panel, in the Stage Manager tile (`/tmp/nac-native-window-witness.png`). This capture is distinct from the PPM/GPU frame snapshots above.

### Stock-systemd lane (`./run-emu-stock.sh`) — boot plan S0-S3

A **separate, opt-in** entry boots the real firmware initramfs and the stock
initramfs init / systemd 204 as PID 1, and runs an observability sidecar next to
them. `./run-emu.sh`, `./run-carousel.sh`, the witnesses and
`tools/run_visible_emu.py` keep booting the diagnostic initramfs exactly as
before; nothing here changes their argv, guest entry or markers.

```sh
./run-emu-stock.sh                    # stock boot + sidecar + host viewer
./run-emu-stock.sh --serial-only      # no viewer: console/marker logging only
./run-emu-stock.sh --skip-build       # reuse emulator-rt/images/rt-stock.cpio.gz
NAC_STOCK_RUN_DIR=/tmp/nac-stock-XXXX ./run-emu-stock.sh --follow   # re-read
NAC_RT_GALCORE_POLICY=skip ./run-emu-stock.sh   # fast-fail the wayland units
/usr/bin/python3 tools/rt_stock_witness.py      # static witness, no QEMU
```

Direct equivalents (no viewer, console/markers only):

```sh
/usr/bin/python3 tools/qemu_rt3.py --stock-initrd --run-dir DIR     # serial-only lane
/usr/bin/python3 tools/qemu_rt3.py --stock-initrd --diagnostics     # + extra.cmd, NO chroot
/usr/bin/python3 tools/qemu_rt3.py --stock-initrd --serial-fifo DIR/console.fifo
/usr/bin/python3 tools/qemu_rt3.py --reattach --run-dir DIR         # re-read a finished boot
/usr/bin/python3 tools/qemu_rt3.py --stock-init                     # thin stock, no sidecar (historical)
```

`--stock-initrd` boots `rt-stock.cpio.gz` with the sidecar; `--shell-init` boots
the same image but overlays the S0 fallback shim `/nac-stock/init.sh` as `/init`
(it starts the sidecar on the console and `exec`s the firmware `/sbin/init`;
never the default). `--no-stock-sidecar` boots plain stock systemd with no
sidecar at all. `--sidecar-timeout` bounds the wait for
`NAC_STOCK_SIDECAR_READY` (default 1800 s).

**Image.** `emulator-rt/images/rt-stock.cpio.gz` is built by
`tools/prepare_rt.py` (`pack_stock_initrd()`): the firmware initramfs
`firmware/w4-44.07.33.32/emulator/images/earlyaudio-dynamic-emmc.cpio`
**byte-for-byte, its `TRAILER!!!` included** (`sha256
d92c6299c1651c1485c0d0911e1a22da97b8f534f37dbe8baac3c671b9772ea0`), followed by a
`/nac-stock/*` overlay. The trailer is **not cut** (the diagnostic lane's
`pack_initrd()` cuts it because it appends a full record stream; here the
firmware archive is used whole — its trailing padding is all NUL bytes and
unpacking it as a zero-size mode-0 member is what the kernel already does). The
overlay is written last-record-owns-`/init`, so `/nac-stock/init` (a one-liner
`exec /sbin/init`) replaces the firmware's `/init` symlink
(`/init -> /sbin/init-emmc`, an ash script whose tail is
`exec switch_root /mnt/root $INIT` with `INIT` defaulting to `/sbin/init`), while
`/sbin/init` and every other firmware path stay stock. Nothing under
`firmware/` is written.

**The boot, as recorded by the shipped logs** (`boot-full.log`, plus
`/tmp/nac-rt-zvgb5og7/console.log` from `tools/qemu_rt3.py --stock-init`):
`/usr/bin/early-init` is disassembled as `if (getpid() == 1) execl("/bin/systemd",
"/bin/systemd", NULL)` (`.text` 0x8794-0x89e4: fork, `getpid() == 1` → execl
`0x8c30`), so the init path is
`initramfs init -> switch_root -> /sbin/init -> /usr/bin/early-init -> /bin/systemd`
and needs no symlink rewrite or unit drop-in. Both
`firmware/w4-44.07.33.32/emulator/boot-full.log` and the QEMU console log
`/tmp/nac-rt-zvgb5og7/console.log` show exactly that hand-off
(`[early Audio] Switching root (init:/sbin/init)`, `systemd 204 running in system
mode`, `Set hostname to <imx6x-std>`) plus the two recorded boot facts below:

* **`/usr/bin/early-init.sh` is missing** in this image: early-init logs
  `EarlyInit:system failed 127` and `sh: /usr/bin/early-init.sh: not found`.
  Consequence: **`/usr/bin/early-init.sh` is what creates the real system
  bus**; `dbus.service`'s `ExecStart=poll-for-path 100 /tmp/system_bus.pid`
  therefore never completes (`dbus.service: Got notification message ... but
  reception is disabled` appears repeatedly, `Started D-Bus System Message Bus`
  never appears). So `org.freedesktop.DBus` does not answer in this lane and the
  stock units that need it (`ovip-core-ssw-display-config`, the HMI units) fall
  into `recovery@…` loops. The sidecar does not fake that bus: it starts its
  **own private system bus** and runs the HMI stack on it.
* **`/dev/galcore` never appears.** `wayland.service`'s drop-in runs
  `/usr/bin/poll-for-path 50 /dev/galcore` as `ExecStartPre` and the stock spot
  logs both `wayland.service operation timed out. Aborting with crashDump` and
  `ovip-core-ssw-window-manager.service operation timed out. Aborting with
  crashDump` ~110 s into the boot (`boot-full.log`): the watchdog aborts both
  units after the 50 s poll. That is the fast-fail policy target below.

**What the sidecar does** (`emulator-rt/guest/stock-sidecar.sh`, started by
`qemu_rt3.py` inside the guest, all stages bounded and non-fatal):

| stage | action | marker |
|---|---|---|
| 0 initrd | wait for the stock initramfs init's `Switching root (init:/sbin/init)` line (before it, the rootfs is not mounted in the namespace) | `NAC_STOCK_INITRD_HANDOFF`, `NAC_STOCK_SIDECAR_STAGE stage=initrd` |
| 1 private fs | tmpfs state dir `/tmp/nac-stock`; records the display order `DisplayConfigurationService DispMgrDaemon SurfaceManager` | `NAC_STOCK_TMPFS`, `NAC_STOCK_DISPLAY_ORDER` |
| 2 galcore | `NAC_RT_GALCORE_POLICY=skip` (opt-in; default `observe`): stop `wayland.service` and `ovip-core-ssw-window-manager.service` and give them `Restart=no` drop-ins in `/run/systemd/system/<unit>.d/` (tmpfs only; stock unit files are only read) | `NAC_STOCK_GALCORE_POLICY`, `NAC_STOCK_GALCORE_DROPIN`, `NAC_RT_GALCORE_POLICY=skip` |
| 3 catchup | `systemd-catchup.sh`: bounded, read-only `systemctl is-system-running` poll + per-unit `is-active` + the impossible paths | `NAC_STOCK_CATCHUP_BEGIN/STATE`, `NAC_STOCK_UNIT`, `NAC_STOCK_PATH`, `NAC_STOCK_SYSTEMD_RUNNING/DEGRADED` |
| 4 stack | `hmi-start.sh` (private system bus, `/var` `/Data` `/media` tmpfs), `software-display.sh` (Xvfb + Mesa softpipe), `DisplayConfigurationService` → `DispMgrDaemon` → wait for `com.contiautomotive.DisplayManager` → `SurfaceManager`; optionally NSM + master (`SIDECAR_STACK_MASTER=1`) | `NAC_STOCK_BUS_CATCHUP`, `NAC_STOCK_XVFB`, `NAC_STOCK_DISPLAY …` |
| — | opt-in NSM lifecycle stub (`SIDECAR_STUB_NSM=1`, **observation only**, never answers the bus) | `NAC_STOCK_NSM_STUB`, `NAC_STOCK_NSM_RETRY` |
| 5 HMI | the stock HMI binary on that Xvfb through `/nac/libNacStreamBridge.so` (exactly the default lane's transport) | `NAC_STOCK_HMI`, `NAC_STOCK_HMI_STREAM ok=1` |
| 6 | sidecar verdict | **`NAC_STOCK_SIDECAR_READY`**, **`NAC_STOCK_SUMMARY failed=<n> stages_complete=<n> galcore=<policy> stream_ok=<0|1> stock_graphics=impossible sidecar_pixels=1`** |

`failed=<n>` counts **sidecar stages/subsystems** that failed in this boot
(`NAC_STOCK_FAIL stage=… detail=…`), never stock systemd units — those are
reported by `NAC_STOCK_UNIT unit=… active=…` from the catch-up stage.

**The DisplayConfigurationService/DispMgr ordering.** systemd already encodes
the unit graph (`ovip-sys-hmi-uifwkmasterprocess`/`uifwksurfacemanager`
`Requires=` and `After=wayland.service`, window manager
`Before=shutdown.target`); what the plan's ordering adds is the runtime order
inside the sidecar: `DisplayConfigurationService` first, then `DispMgrDaemon`,
then the master's precondition `com.contiautomotive.DisplayManager`, then
`SurfaceManager` — the same order `rt-start.sh` uses for the diagnostic lane
(boot plan D1), with a bounded 45 s wait and no faked bus names.

**Recovery / serial-loss handling.** The sidecar logs nothing but markers to the
console and stays resident; every child runs in its own session so a lost serial
connection (e.g. the host stopping the session) does not restart the boot. The
run directory keeps `console.log`, and with `--serial-fifo` the console is also
written to a FIFO; `--reattach --run-dir DIR` re-reads the markers from that log
(hand-off, each stage, `NAC_STOCK_SUMMARY`) and prints
`STOCK WITNESS PASS|FAIL` without starting QEMU.

**Honest limits — read these before quoting the lane.**

1. **Stock graphics remain IMPOSSIBLE in QEMU.** `-M sabrelite` has no display
   device, `/dev/fb0` does not exist, the GPU driver in this rootfs is
   `galcore.ko` and it cannot create `/dev/galcore` without the Vivante hardware,
   the only wayland compositor is `wayland-viv-compositor`/`winston` (needs
   `/dev/galcore`), and there is no `weston` binary. The stock wayland HMI is
   therefore **not** running in this lane. Every pixel the viewer shows comes
   from the **sidecar's Xvfb + Mesa softpipe HMI** — the identical renderer and
   bridge the default diagnostic lane uses. Not a single pixel of this lane
   comes from the stock compositor path.
2. The lane's pixels therefore prove the *HMI binary + stream bridge* work after
   a stock systemd boot; they do not prove the stock compositor, `/dev/fb0`
   scanout, the WHD sidebars, or anything the vehicle's wayland stack adds.
3. The stock D-Bus system bus does not exist in this image
   (`/usr/bin/early-init.sh` missing), so most OVIP units sit in
   `recovery@…` loops. Starting them "properly" needs `early-init.sh`, which is
   not recoverable from this artifact set; the sidecar's private bus is a
   diagnostic substitute, not a fix of the stock boot.
4. `systemctl is-system-running` reports `degraded` (or never leaves `unknown`
   within the budget) in this lane because of those unit failures; the catch-up
   stage reports it instead of forcing it.
5. The NSM lifecycle registration step was never observed completing, and the
   exact repeated message was not captured (both shipped logs restart ~190-240 s
   after a reboot; `/tmp/nac-rt-zvgb5og7/console.log`'s last timestamp is 238 s,
   `boot-full.log` shows the same kernel trace on line 52). The stub only counts
   retries; it deliberately does not answer as the LUC — a wrong lifecycle reply
   makes NSM believe the vehicle-side start-up finished.
6. The sidecar does not start a second copy of the master process by default
   (`SIDECAR_STACK_MASTER=0`): NSM's lifecycle step cannot complete here, and the
   master then burns TCG seconds waiting for it. The very first HMI surface needs
   the master, so a first surface is only expected with that switch on.
7. The image's `/init` is replaced by the lane's one-liner. It is functionally
   equivalent to the firmware's `/init` chain (which ends in
   `exec switch_root /mnt/root /sbin/init`) but it is *our* file; the firmware
   initramfs is packed unmodified and all firmware paths remain stock.
8. Everything the sidecar changes lives in the disposable guest state: the SD
   rootfs is opened `snapshot=on` and read-only, `systemd` files are only read,
   the two drop-ins live in the guest's `/run` tmpfs, and no NAND/eMMC/SWL
   content, bootloader or OCOTP state is touched. `firmware/`, `patched/`,
   `repos/` is never written.
9. Wall-clock behaviour under TCG is not meaningful: the guest clock jumps
   between boots, so every wait in this lane counts attempts/ticks, not seconds.

**Verification status.** Three host-only gates exist and pass while the
emulator lock is held (no QEMU, no guest):

| gate | what it proves |
|---|---|
| `/usr/bin/python3 tools/rt_stock_witness.py` | firmware initramfs pin (`sha256 d92c6299…`) + real `TRAILER!!!`, the packed image is the firmware bytes followed by `/nac-stock/*` with `/nac-stock/init` last, shell rules under `sh`/`dash`/`bash`, `stock-sidecar.conf` sourcing, the opt-in switches and their defaults, the **diagnostic lane argv byte-identical** to the historical one, and that every marker in the table above is documented here |
| `/usr/bin/python3 tools/stock_sidecar_check.py` | runs the guest scripts in a sandbox with recording stubs for `systemctl`/`dbus-send`/`mount`/`dmesg`: every stage prints its marker, a failed step prints exactly one `NAC_STOCK_FAIL` and increments `NAC_STOCK_SUMMARY failed=`, `DisplayManager` is never faked when the name has no owner, `skip` writes the two `Restart=no` drop-ins and prints `NAC_RT_GALCORE_POLICY=skip`, the NSM stub makes **no bus calls**, `pack_stock_initrd()` is deterministic and does not touch the firmware image |
| `/usr/bin/python3 tools/test_qemu_rt3_stock.py` | host side: diagnostic argv/guest entry unchanged, stock argv keeps `-nic user` + `usb-tablet` + `snapshot=on`, `--diagnostics` never uses `chroot`, the marker parser passes a complete boot and fails an incomplete one, `--reattach` reads a stored `console.log` without QEMU, and the `--serial-fifo` helper refuses to clobber a file |

The runtime part — an actual `./run-emu-stock.sh` boot reaching
`NAC_STOCK_SIDECAR_READY` and `NAC_STOCK_SUMMARY` — has **not been run yet** (the
emulator lock was held while this was written). Run it once the lock is free and
check `console.log` for the markers in the table above.

### Stock boot versus the stock display
### Stock boot versus the stock display

- `/usr/bin/python3 tools/qemu_rt3.py --stock-init` boots the firmware initramfs and stock `/sbin/init`, using a disposable SD snapshot and serial logging only. In the fresh run at `/tmp/nac-rt-zvgb5og7/console.log`, `/usr/bin/early-init.sh` is missing from the reconstructed root image and stock **systemd 204 runs as PID 1**. The hardware-dependent startup is incomplete. The recorded stock boot log under `firmware/w4-44.07.33.32/emulator/boot-full.log` also shows the `/dev/galcore` compositor pre-start failure and resulting HMI unit dependency failures.
- `./run-visible-emu.sh --mode hmi --console-commands` uses the real firmware kernel and launches factory UI binaries manually under the diagnostic initramfs. On the fresh baseline run (`/tmp/nac-visible-0m4izehk/console.log`) the factory UI framework, ScreenManager and NSM own their private guest D-Bus names, but the expected DisplayManager bus name was absent. `/dev/fb0` and `/dev/galcore` were absent. The HMI delivered an exposed, GL-error-free `800×480` frame, but every RGB byte was zero.
- With `NAC_RT_TRACE_HMI=1`, the factory HMI registered its own stock screens and requested `ScreenUILogicZWelcome.qml` and `HMI_2121_BackgroundPanelLogic.qml` before the first swap (`/tmp/nac-visible-u13hwvi8/console.log:432–450`). The follow-up trace (`/tmp/nac-visible-_zhnp04v/console.log:443–454`) recorded a genuine QQuickItem attached to a QQuickWindow for **both** requests; zone admission returned the accepted results 0 (Welcome) and 1 (background). The captured stock frame remained all black; macOS window capture: `/tmp/nac-stock-zone-window.png`. Do not treat black output as proof of no screen requests or no attachments. Next distinguish the two factory windows at render time and check layer content and visibility before replacing any more services. The separately opt-in `NAC_RT_WELCOME_TEST=1` only calls the factory welcome method if the `applicationStarted` hook fires; it did not fire in that initial capture and no pulse was observed.

- Per-window tracing (`/tmp/nac-visible-22plv1t3/console.log:443–454`) showed the stock Welcome `Image` was visible but had zero width/height; the background was sized 800×480 and it alone rendered black. The live guest also confirmed `/opt/ui/WelcomeScreen/Welcome_Screen.png` was a dangling link into the GM universe, which is not in the generic HMI asset archive. The runner now stages that exact missing archive member. Restoring the target alone still left the provider's image at 0×0 (`/tmp/nac-visible-bek_oqkj/console.log:448–456`).
- Opt-in `NAC_RT_PEUGEOT_WELCOME=1` points only the stock Welcome Image source at the genuine 800×480 Peugeot artwork from `ui-pixel-wvga.tar.gz`; all changes live in the guest's disposable overlay. This grew the stock item to 800×480. The HMI rendered 13,983 nonblack pixels for the Welcome window, then rendered the entirely black background into the **same EGL surface** (`/tmp/nac-visible-sdhur7ul/console.log:440–452`). The opt-in witness now selects the Welcome window by its registered screen, so the background cannot overwrite its streamed frame. The follow-up run (`/tmp/nac-visible-huab7ml6/console.log:449–463`) streamed the stock Welcome output; the saved 800×480 frame had exactly 13,983 nonblack pixels, and the actual macOS ScreenCaptureKit capture showed the Peugeot logo (`/tmp/nac-factory-welcome-macos.png`). This is a single stock splash, not an interactive home screen or a substitute for the stock compositor. To run: `NAC_RT_PEUGEOT_WELCOME=1 NAC_RT_TRACE_HMI=1 ./run-visible-emu.sh --mode hmi`.

- **Experimental genuine factory carousel — mouse input verified (2026-11-22, final witness PASS):** `./run-carousel-test.sh` boots the real HMI, opens the stock `MenuPopup_GeneralMenuLogic.qml` (`HMI_2115`) with genuine Pixel-universe tile icons and background staged from `ui-pixel-wvga.tar.gz`, clicks three tiles with automated mouse-as-touch, and prints `WITNESS PASS`. Interactive launch: `./run-carousel.sh` (same guest, live mouse in the macOS viewer).
  - **The old crash is fixed and root-caused.** `handleMouseEvent` dereferences its `QWindow*` through `QtSharedPointer::getAndRef` *before* queueing (disassembly of this build at 0x3661cd80), so the previous input thread's cached attach-time `hmi_carousel_window` pointer segfaulted once the stock window churn destroyed it. The bridge now parses NACI packets on the socket thread only, queues them (spinlocked ring), and delivers on the **Qt GUI thread** inside `eglSwapBuffers` (`QSG_RENDER_LOOP=basic` swaps there), validating the cached window against `QGuiApplication::topLevelWindows()` first (the list iteration is taken from this build's own disassembled `topLevelWindows`: element range at `Data+8..Data+12`, array at `Data+16`; entries are only compared by address). Clicks on dead windows log `NAC_RT_INJECT_STALE`/`NAC_RT_INJECT_NO_WINDOW` and are dropped safely.
  - **Delivery is proven end-to-end.** Console evidence from the passing run (`/tmp/nac-visible-pnyvqlnb/console.log:484–493`): `NAC_RT_INJECT type=0/1/2 … via=carousel vis=1 exp=1` → `QGuiApplicationPrivate::processMouseEvent` → a real `QMouseEvent` constructed at local `(155,80)` with the press/release types → `QQuickWindowPrivate::deliverMouseEvent` → `deliverInitialMousePressEvent` → the stock `MenuPopup_GeneralMenuLogic_QMLTYPE_27` root accepts the press. Zero crashes across the whole matrix, including clicks after the window died.
  - **How the vehicle actually routes input (discovered by tracing):** the compiled `Screen` base class accepts and consumes raw window-level mouse events by design — the `BaseScreen` doc string in the UiKit plugin says exactly that ("A fullscreen MouseArea prevents any corresponding signals from reaching through the Screen"). In the car, touch reaches the HMI through the winston gesture layer and the `InputEvents` command channel (`CCarouselHandler::registerInputCommands`, `sltInputCommandReceived`), **not** QML mouse events. Qt item-level `QQuickWindow::sendEvent` was never even called for our injected presses.
  - **Click completion through the stock signal chain, verified end-to-end.** The delivered click drives `BaseScreen::setFocusIndex(tile)` + the exported stock `BaseButton::activate()` (the vehicle's rotary-knob activation). `activate()` itself starts the button's own ~50 ms activation `QTimer`; its timeout drives the stock slot `BaseButton::onActivationTimeout()`, which emits `released` (moc index 1) and `clicked` (moc index 2), and the QML `onClicked:` handler invokes `carouselHandler.applicationChanged(...)`. Final-witness evidence (`/tmp/nac-visible-lt6lwd0t/console.log:485–520`): `after_activate=1` → timer `remaining=0` → `QTimer::timeout` → signals `index=6` (pressedChanged), `index=1` (released), `index=2` (clicked) → `NAC_HMI_TRACE applicationChanged native body reached`. Every link is stock code; the bridge only triggers the exported `setFocusIndex`/`activate()` on the GUI thread after delivering the mouse events.
  - **The native witness is the slot's own debug literal:** `"void CCarouselHandler::applicationChanged(int)"` (link-time vaddr 0x37937230, no ASLR — the library maps at its link address), observed by interposing `QString::fromUtf8_helper`, which `libHMIInternalApplication` imports through the PLT. The body performs the master-client app-switch vtable call (Ghidra decompile at 0x3790d860: `switch(param_1)` mapping FMUX selector pairs, then a virtual call at `vtable+0x34` on the `HMIMasterClientLib` at `this+0x30`).
  - **Visible control change is input-driven and verified against controls:** delivered clicks change 68,492 pixels — the streamed carousel frame changes from the blank-tile state to the fully-styled 54,550-px carousel with the clicked Media tile filled with the real Pixel ambiance styling `(0,28,45)` and label text; zero-delivery control runs (no input reaching the carousel) show 0 pixels change. Evidence: `/tmp/nac-carousel-before.png` vs `/tmp/nac-carousel-press.png`, plus the ScreenCaptureKit capture of the actual AppKit viewer window `/tmp/nac-carousel-appkit-final.png` (the macOS window itself was verified, not only the RGB frame).
  - **A debugging lesson worth recording:** interposing members of the UiKit plugin (`BaseButton::setPressed/released/clicked`) with `dlsym(RTLD_NEXT)` pass-throughs is actively harmful — the QML engine dlopens `libdeclarative_uikitplugin` into the *local* scope, so `RTLD_NEXT` cannot find the real bodies and the hooks silently swallow the calls, deadening the whole stock press/click chain (the symptom was "activate() leaves pressed=0, timer fires but nothing emits"). Such hooks are removed; the UiKit API is resolved instead through a `dlopen(..., RTLD_LAZY|RTLD_NOLOAD)` handle for read-only calls.
  - **Honest limitations:** (1) This is the factory HMI inside the diagnostic initramfs/chroot, *not* a stock-systemd boot; the stock zone `~5s` auto-hide of the menu is denied under `NAC_RT_CAROUSEL_KEEP_OPEN=1` (a diagnostic hold; without it the window is destroyed by the stock state machine after ~5s and clicks land safely on the dead window), and the `ONOFF_0017_ModuleIsCharging` popup that missing power services raise is skipped under `NAC_RT_SUPPRESS_ONOFF=1` — both are opt-in guest-side diagnostics, not firmware modifications. (2) The raw window mouse press/release is consumed by the stock `BaseScreen` input gate exactly as a compositor event would be; the tile *selection* completes through the stock knob-equivalent activation API because the vehicle's `winston → InputEvents` gesture service does not exist in QEMU. (3) The stock `applicationChanged` app-switch was invoked and its master-client call made; the downstream master→HMI screen switch was not observed in the captured window (the master itself is the partially provisioned one from the diagnostic boot). (4) Tile *icon art* rendering through the ambiance image provider is unverified; the pressed-tile background styling is what the evidence shows.

The sections below are historical. Use the commands above instead of the older USB/chardev, fixed-port, and `qemu_rt2.py` examples.

Baseline that already works: `tools/qemu_drive.py` / `tools/qemu_fullboot.py` boot the real firmware headless on serial (`notes/EMULATION.md`, `firmware/w4-44.07.33.32/emulator/boot-full.log`). Images in `firmware/w4-44.07.33.32/emulator/images/` (zImage, kernel.config, board-headless.dtb, earlyaudio-dynamic-emmc.cpio, rootfs-sd.img).

---

## 1. Can QEMU sabrelite expose a usable display/input to the guest? — NO display; USB host + NIC yes

**QEMU-side (verified on this Mac, Homebrew QEMU 11.1.3 at `/opt/homebrew/bin/qemu-system-arm`):**

- `info qtree` on `-M sabrelite` shows: `designware-pcie-host` (PCIe), 4× `usb-chipidea` (ci_hdrc) at 0x02184000/0x02184200/0x02184400/0x02184600 with `usb-bus.0..3`, 4× `imx-usdhc` with `sd-bus`, `imx.enet` @0x02188000 with `lan9118-phy` (`phy-connected=true`), 5× `imx.serial` (ttymxc0–4), 2× `flexcan2`. **No display device of any kind.**
- `-device ramfb` on sabrelite → error `Parameter 'driver' expects a dynamic sysbus device type for the machine` (cannot even attach).
- `-device virtio-gpu-device` → `No 'virtio-bus' bus found` (sabrelite creates no virtio-mmio transport).
- PCI display devices (VGA/QXL/virtio-gpu-pci) are doubly dead: the machine's PCIe exists, but the guest kernel has **`CONFIG_PCI is not set`** (`emulator/images/kernel.config`), so no guest driver can ever use PCIe.

**Guest-kernel-side (verified in `emulator/images/kernel.config`):**

- `# CONFIG_VT is not set`, `# CONFIG_VGASTATE is not set` — no virtual console.
- Framebuffer: only `CONFIG_FB_MXS=y` (i.MX6 IPU) + `CONFIG_DRM=m`/`CONFIG_DRM_VIVANTE=m` (galcore). `# CONFIG_FB_SIMPLE is not set`, `# CONFIG_FB_VIRTUAL is not set`, no `DRM_SIMPLEDRM`, no `CONFIG_FB_GOLDFISH`. The IPU/GPU are exactly what QEMU does **not** emulate, and the headless DTB disables them anyway (`/soc/ipu@02400000`, `/soc/ipu@02800000`, `/soc/gpu@00130000`, `/ldb@020e0008` all `status=disabled`, `compatible=nac-emulator,unimplemented` — produced by `repos/psa_NAC-emulator/tools/dtb.py::headless()`; dumped from `images/board-headless.dtb`).
- `# CONFIG_VIRTIO_MMIO is not set` and no `CONFIG_VIRTIO*` at all → **virtio-serial / virtio-gpu / vsock are impossible** (`vhost-vsock-device` needs virtio-mmio; `# CONFIG_NET_9P is not set` kills 9p).

**Conclusion [VERIFIED]:** no QEMU-side display device can ever show this guest. `-display cocoa`/`screendump` read a QEMU display device that no guest fb sits behind — `emulator/emu-frames/` is empty in our tree, consistent with a black screen. **The UI must be captured guest-side and streamed to a host viewer.** QEMU *can* provide input (USB host) and a network channel (FEC), detailed in §3.

What sabrelite *does* give us for I/O [VERIFIED via qtree + attach tests]:

- **USB host**: 4 ci_hdrc controllers. DTB (`board-headless.dtb`) has `usb@02184000` (OTG, `otg-ignore-pin-id` → host mode), `usb@02184200`, `usb@02184600` `status=okay`; `usb@02184400` disabled (hsic). Bus map from qtree: `usb-bus.0`=0x02184000, `.1`=0x02184200, `.2`=0x02184400, `.3`=0x02184600 → use **bus .0/.1/.3**. `-device usb-tablet,bus=usb-bus.2` attached fine in qtree; for the guest use bus .1 or .3. Guest side: `CONFIG_USB_CHIPIDEA=y`, `CONFIG_USB_CHIPIDEA_HOST=y`; modules in rootfs `/lib/modules/3.10.53…-rt56/kernel/…`: `hid.ko`, `hid-generic.ko`, `usbhid.ko`, `evdev.ko`, `mousedev.ko`, `uinput.ko` (misc), `egalax_ts.ko`, `cdc-acm.ko`. Config: `CONFIG_USB_HID=m`, `CONFIG_INPUT_EVDEV=m`, `CONFIG_INPUT_UINPUT=m`, `CONFIG_INPUT_MOUSEDEV=m` (the task brief said `=y` — actual config is **`=m`**, module ships in rootfs; `MOUSEDEV_SCREEN_X/Y=1024/768`), `# CONFIG_USB_HIDDEV is not set`, `# CONFIG_HID_MULTITOUCH is not set`, `CONFIG_USB_ACM=m`, `CONFIG_DEVTMPFS=y`.
- **Ethernet**: `imx.enet` @0x02188000 exists in QEMU and `-netdev user,id=n0,hostfwd=tcp::PORT-:PORT -net nic,netdev=n0,model=imx.enet` attaches cleanly (`info network` shows `imx.enet.0 … type=nic,model=imx.enet` bound to n0). Guest side needs work: DTB node `/soc/aips-bus@02100000/ethernet@02188000` (`fsl,imx6q-fec`) is `status=disabled` **even in board-orig.dtb**, and `fec.ko` ships in the rootfs (`drivers/net/ethernet/freescale/fec.ko`, `CONFIG_FEC=m`, `CONFIG_PHYLIB=y`, `CONFIG_IP_PNP_DHCP=y`). So we make a `board-rt.dtb` enabling that node (+`fixed-link` if no phy-handle; QEMU reports `phy-connected=true`). Then guest: `insmod fec.ko; ifconfig eth0 10.0.2.15 netmask 255.255.255.0 up; route add default gw 10.0.2.2` and hostfwd gives host→guest TCP. [ASSUMED: fec probe with QEMU's lan9118-phy; fallback fixed-link in DTB]
- **Extra UARTs**: all 5 `serial@…` nodes `status=okay` in DTB → `-chardev socket,… -serial chardev:…` gives ttymxc1–4 as clean bidirectional host sockets. [VERIFIED DTB; ASSUMED throughput]

---

## 2. Guest-side rendering: stream frames from inside the guest (no /dev/fb0 exists)

**Rootfs facts [VERIFIED in `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/`]:**

- `usr/lib/qt5/plugins/platforms/`: `libqeglfs.so libqminimal.so libqminimalegl.so libqoffscreen.so libqwayland-egl.so libqwayland-generic.so` — **no `linuxfb`, no `xcb`, no `vnc` plugin**. (`-platform linuxfb` is therefore NOT an option; the brief's suggestion does not apply to this rootfs.)
- `usr/lib/qt5/plugins/egldeviceintegrations/`: only `libqeglfs-viv-integration.so`. EGL/GLES userland is Vivante-only (`usr/lib/libEGL.so.1`, `libGLESv2.so.2`, `libVIVANTE.so`); the GPU kernel driver is `galcore.ko` (its own `[init] load galcore` line in the stock initramfs init confirms it is the graphics one). **No Mesa/swrast/llvmpipe in the stock rootfs** → stock EGL is dead in QEMU (no `/dev/galcore`).
- Compositor: `/usr/bin/winston` (`wayland-viv-compositor` → winston symlink) + `usr/lib/libwlxs-viv-output.so`, configured by `etc/wayland/compositor.conf` (`fb = /dev/fb0`, input devices `/dev/input/localgestures0` etc.). Winston needs `/dev/galcore` → fails in QEMU ("failed to create wl_viv", `repos/psa_NAC-emulator/README.md`; our `boot-full.log` shows `poll-for-path 50 /dev/galcore` timeouts and `ovip-sys-hmi-uifwkmasterprocess` recovery crash-loops). **No `weston` binary** (only `weston-screenshooter`). So the stock compositor/wayland path cannot run; we run the HMI display app standalone, as psa_NAC-emulator does.
- HMI binaries present: `usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess`, `usr/bin/ovip/UIFramework/ZoneManagement/SurfaceManager`, `usr/bin/ovip/AppFwk/ApplicationFwkCore`, `usr/bin/ovip/HMIInternalApplication/HMIInternalApplication`, `usr/bin/NodeStateManager`, `usr/bin/dlt-daemon`, `usr/bin/WebBrowser`. Qt 5.5 libs incl. `libQt5Quick.so.5.5.0`, `libQt5Qml.so.5.5.0`. Generic evdev input plugins: `usr/lib/qt5/plugins/generic/libqevdev{mouse,touch,tablet,keyboard}plugin.so`.
- Screen geometry (`usr/share/ovip/ScreenManager/ScreenAreas.ini`): SD 800×480, HD 1280×768, HD9/WHD 1280×720 (WHD +320px sidebar). psa_NAC-emulator's verified render path used **800×480**; make WxH configurable, default 800×480.

**Proven rendering recipe to port [VERIFIED from `repos/psa_NAC-emulator`]:**

- `tools/render-packages.json` pins **58 Debian jessie/backports .debs** (Mesa 13.0.6 softpipe, Xvfb, xkb, libdrm, llvm 3.8, …) with SHA-256; `tools/prepare_render.py` extracts them into a guest overlay. `docs/VALIDATION.md` confirms: Mesa 13.0.6 loads against the firmware's original **glibc 2.18**, `EGL_PLATFORM=x11` + private **Xvfb :0 800x480x24 -nolisten tcp** (this Mesa build has no surfaceless platform), `LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=softpipe` → `GL_RENDERER=Gallium 0.4 on softpipe`, and Qt 5.5 `minimalegl` + `LD_PRELOAD=guest-src/egl_bridge.c` renders a verified 800×480 frame; the `eglSwapBuffers` hook captured the presented surface **byte-identical** to direct `glReadPixels`.
- `guest/hmi-display-start.sh` runs the native stack: private D-Bus, `dlt-daemon` (`WATCHDOG_USEC=20000000`), `NodeStateManager`, `AppFwkCore`, `UIFwkMasterProcess -platform offscreen`, `SurfaceManager`, then waits for `org.ovip.uifwk` on the bus and launches `HMIInternalApplication` with `QT_QPA_PLATFORM=minimalegl QSG_RENDER_LOOP=basic OVIP_UIFWK_WELCOME_ANIMATION=0 LD_PRELOAD=libNacEglBridge.so NAC_EGL_CAPTURE=/tmp/…ppm NAC_QT_NATIVE_INTERFACE_FALLBACK=1 -platform minimalegl`. Result: EGL surface created, frames captured (solid black so far — full QML needs more service stubs; that is the frontier we push on).
- `guest-src/egl_bridge.c` is the template for our streaming bridge: hooks `eglChooseConfig` (force PBUFFER bit), `eglCreateWindowSurface(NULL→pbuffer 800×480)`, `eglSwapBuffers` (state-preserving `glReadPixels` capture), and `QGuiApplication::platformNativeInterface` fallback (fixes fontconfig null deref under minimalegl).

**Transport for the stream (pick in order):**
1. **USB-serial chardev [recommended]**: `-chardev socket,id=stream0,path=/tmp/nac-stream.sock,server=on,wait=off -device usb-serial,chardev=stream0,bus=usb-bus.1` → guest `insmod cdc-acm.ko` → `/dev/ttyACM0`. Bulk/DMA path over the emulated ci_hdrc host — no DTB change needed, full-duplex, fast. [ASSUMED guest enumeration works; test in step 5]
2. **FEC + user-net + hostfwd**: needs `board-rt.dtb` (enable `ethernet@02188000`), `insmod fec.ko`, static 10.0.2.15; host viewer talks plain TCP to `127.0.0.1:hostfwd-port`. [VERIFIED QEMU attach; ASSUMED guest fec]
3. **Spare UART**: `-chardev socket,id=u1,… -serial chardev:u1` → `/dev/ttymxc1`. Byte-wise MMIO — fine for compressed frames + input packets (psa_NAC-emulator pushed ~1 MB gzip frames over ttymxc0 serial fine), not for raw 30 fps. [VERIFIED DTB nodes okay]

vsock/virtio-serial: impossible (§1). 

---

## 3. Input path: host mouse → guest touch

Options, simplest first:

- **A. QMP `input-send-event` → `usb-tablet` → kernel evdev [recommended primary]** — zero guest code. `-device usb-tablet,bus=usb-bus.1`; QMP verified on this Mac with `-display none`: `input-send-event` accepts `{"type":"abs","data":{"axis":"x","value":N}}` / `axis "y"` / `{"type":"btn","data":{"down":true,"button":"left"}}` (axis is a string; with `-S` you get "VM not running", with the VM running it routes to the HID device's input handler). Guest: `insmod hid hid-generic usbhid evdev mousedev` → `/dev/input/eventX` (+`/dev/input/mouseX`). usb-tablet advertises ABS_X/ABS_Y + BTN_TOUCH, i.e. it looks like a single-touch digitizer — the same class of device as the eGalax USB touchscreen (`TOUCHSCREEN_EGALAX=m`, `egalax_ts.ko`, `etc/default/tslib-egalax` TSLIB_TSDEVICE=/dev/input/touchscreen0). Qt's `libqevdevmouse/touchplugin.so` consumes `/dev/input/event*` on evdev-capable QPA platforms. Coordinate range: viewer scales 800×480 → the tablet's abs range (read it in-guest from the event device). [VERIFIED QMP side; ASSUMED end-to-end]
- **B. In-process injection via the LD_PRELOAD bridge (needed for `minimalegl`, which has no evdev input)**: the stream socket also carries host→guest input packets; the bridge (already inside the HMI process) reads them and calls `QWindowSystemInterface::handleMouseEvent` (dlsym the mangled symbol from `libQt5Gui`, same ABI style as `egl_bridge.c`'s vtable hook), resolving the window via `QGuiApplication::topLevelWindows()`. Mouse press/move/release drives QML `MouseArea`s — sufficient for UI patch testing. [ASSUMED — symbol-level, port of proven egl_bridge techniques]
- **C. Kernel-level uinput injection**: a tiny guest helper reads input packets from `/dev/ttyACM0` and writes them to `/dev/uinput` (`uinput.ko` ships; `CONFIG_INPUT_UINPUT=m`, `CONFIG_DEVTMPFS=y`) emitting EV_KEY/BTN_TOUCH + EV_ABS/ABS_X/ABS_Y — exactly what a compositor or evdev QPA would see. Fallback if A/B misbehave, and the right path if we later run a real compositor. [ASSUMED]

Recommendation: implement **A for kernel-path fidelity + B inside the bridge for the minimalegl HMI**; C as fallback. The stock HMI normally gets input via winston (`libwlxs-input-device.so`, `compositor.conf` `input[1]=/dev/input/localgestures0` …) — since winston can't run (§2), the input lands directly on the Qt app, which is what we want for patch testing.

---

## 4. Cross-compiling the ARM helper on this Mac

Verified on this Mac (Apple clang 21.0.0, Xcode CLT):

- `clang --target=armv7-linux-gnueabihf -mcpu=cortex-a9 -Os -fno-stack-protector -nostdlib -fno-unwind-tables -fno-asynchronous-unwind-tables -fPIC -c probe.c` → produces `ELF 32-bit LSB relocatable, ARM, EABI5` **[VERIFIED]**.
- **No ARM ELF linker is installed**: no `ld64.lld` in the Xcode toolchain, no homebrew llvm/binutils, `/usr/bin/gcc` is Mach-O only, `-fuse-ld=lld` is rejected. Fix: **`brew install arm-none-eabi-binutils`** (gives `arm-none-eabi-ld`; this is the same linker family psa_NAC-emulator pins as GNU binutils 2.47 in `tools/prepare_ui.py`/`build_guest.py`, with `--hash-style=both` required by the old loader). Alternative: `brew install llvm` → `ld.lld -flavor gnu --hash-style=both`.
- Firmware ABI to link against [VERIFIED in rootfs `/lib/`]: eglibc **2.18**, armhf: `ld-linux-armhf.so.3` (ELF 32-bit ARM EABI5 shared object), `libc-2.18.so`, `libdl-2.18.so`, `libm-2.18.so`, `libpthread-2.18.so`, `librt-2.18.so`; `usr/lib/libz.so.1.2.5` also present. Kernel 3.10 → target triple `arm-linux.3.10.0-gnueabihf.2.18` (as in `build_guest.py`).

Exact recipe (port of `repos/psa_NAC-emulator/tools/build_guest.py` + `guest-src/runtime.h`):

```sh
ROOTFS=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
# compile (no sysroot headers; declare libc funcs extern per guest-src/runtime.h)
clang --target=armv7-linux-gnueabihf -mcpu=cortex-a9 -Os -fno-stack-protector \
  -nostdlib -fno-unwind-tables -fno-asynchronous-unwind-tables -fPIC \
  -c guest-src/nac_stream_bridge.c -o build/nac_stream_bridge.o
# link shared bridge (LD_PRELOAD into HMI)
arm-none-eabi-ld --hash-style=both --allow-shlib-undefined -z now -s -shared \
  -o guest/nac/libNacStreamBridge.so build/nac_stream_bridge.o
# link standalone helper (custom _start from runtime.h: naked _start -> __libc_start_main,
# because eglibc 2.18's loader rejects modern crt startup objects)
arm-none-eabi-ld --hash-style=both --allow-shlib-undefined -z now -s \
  -e _start -Ttext-segment=0x10000 --dynamic-linker /lib/ld-linux-armhf.so.3 \
  -o guest/nac/nac-uinput build/nac_uinput.o \
  $ROOTFS/lib/libc-2.18.so $ROOTFS/lib/libdl-2.18.so
file guest/nac/nac-uinput   # expect: ELF 32-bit LSB executable, ARM, EABI5
```

Deliver into the guest by appending to a copy of the boot initramfs with the already-cross-platform `repos/psa_NAC-emulator/tools/pack_initrd.py` (pure-python newc packer; concatenates guest script onto `images/earlyaudio-dynamic-emmc.cpio` and gzips — the kernel accepts gzipped cpio), then boot with `-initrd images/rt.cpio.gz`. Guest-side, `tools/enter-guest.sh` shows the mount/chroot dance (rootfs on `/dev/mmcblk3` via QEMU `sd-bus` = usdhc4 @0x0219c000; `insmod` mmc modules first; feed serial char-by-char — UART FIFO drops fast input, see `tools/qemu_drive.py::send`).

---

## 5. Can UTM run this? — only as a launcher; it adds nothing for video/input

[VERIFIED] `/Applications/UTM.app` is installed. UTM wraps `qemu-system-*` and stores each VM as a `.utm` bundle whose `config.plist` carries a `QEMUArguments` array — you can hand-craft/import a bundle with arbitrary arguments (`-M sabrelite -kernel … -initrd … -drive … -netdev …`), so UTM *can* launch this exact VM, and recent UTM versions expose a serial terminal. But UTM's ARM templates use the `virt` machine precisely because it has a framebuffer (virtio-gpu/ramfb); its console display and mouse input are wired to a QEMU display device, and sabrelite has none (§1) — so in UTM the console window is black and clicks go nowhere. UTM also ships its own QEMU build, while all our verified boots use Homebrew QEMU 11.1.3. **Verdict: skip UTM for the real-time UI; run `qemu-system-arm` directly (as `tools/qemu_*.py` already do) and use the custom host viewer as the display.** UTM remains fine as a plain launcher/serial console if you craft the bundle, but it is not required.

---

## 6. Deliverable: architecture, command line, helper/viewer sketch, first-frame steps

### 6.1 Architecture (text diagram)

```
macOS host
┌──────────────────────────────────────────────────────────────────────┐
│ tools/rt_viewer.py  (/usr/bin/python3, tkinter 8.5 — VERIFIED present) │
│   - connects unix:/tmp/nac-stream.sock  (frames guest→host)          │
│   - renders P6/RLE frames in a tk window (PhotoImage supports PPM)   │
│   - mouse → input packets on same socket (path B)                     │
│          → OR via QMP unix:/tmp/nac-qmp.sock input-send-event (path A) │
└──────┬───────────────────────────────┬───────────────────────────────┘
       │ socket                        │ QMP
┌──────┴───────────────────────────────┴───────────────────────────────┐
│ qemu-system-arm -M sabrelite (Homebrew 11.1.3, -display none)          │
│  -serial chardev:console (shell)   -qmp unix:/tmp/nac-qmp.sock        │
│  -chardev socket stream0 + -device usb-serial,chardev=stream0,usb-bus.1│ ←── /dev/ttyACM0 (cdc-acm)
│  -device usb-tablet,bus=usb-bus.3  → usbhid→evdev /dev/input/eventX    │
│  [-netdev user,hostfwd… -net nic,model=imx.enet  → eth0 via fec.ko]    │
│  -drive sd-card rootfs-sd.img (snapshot=on)  -kernel/-dtb/-initrd      │
│                                                                        │
│  guest: initramfs → mount /dev/mmcblk3 → chroot rootfs → rt-start.sh  │
│    tmpfs /var /Data /media /run /dev/shm; private dbus; dlt; NSM;      │
│    AppFwkCore; UIFwkMasterProcess -platform offscreen; SurfaceManager; │
│    Xvfb :0 800x480x24 (Mesa 13.0.6 overlay, softpipe); then            │
│    HMIInternalApplication -platform minimalegl                        │
│      QT_QPA_PLATFORM=minimalegl  EGL_PLATFORM=x11 DISPLAY=:0          │
│      LIBGL_ALWAYS_SOFTWARE=1 GALLIUM_DRIVER=softpipe QSG_RENDER_LOOP=basic│
│      LD_PRELOAD=/tmp/nac/libNacStreamBridge.so  (port of egl_bridge.c) │
│        eglCreateWindowSurface(NULL)→pbuffer WxH (env NAC_STREAM_W/H)   │
│        eglSwapBuffers → glReadPixels → RLE → write "NACF…" to ttyACM0  │
│        reads "NACI…" packets → QWindowSystemInterface::handleMouseEvent │
└────────────────────────────────────────────────────────────────────────┘
```

### 6.2 Exact QEMU command line (macOS)

```sh
cd firmware/w4-44.07.33.32/emulator
qemu-system-arm -M sabrelite -accel tcg,thread=multi -smp 1 -m 1G \
  -device loader,addr=0x02098000,data=0x349,data-len=4 \
  -display none -monitor none \
  -qmp unix:/tmp/nac-qmp.sock,server=on,wait=off \
  -serial chardev:console \
  -chardev socket,id=console,path=/tmp/nac-console.sock,server=on,wait=off \
  -chardev socket,id=stream0,path=/tmp/nac-stream.sock,server=on,wait=off \
  -device usb-serial,chardev=stream0,bus=usb-bus.1 \
  -device usb-tablet,bus=usb-bus.3 \
  -netdev user,id=n0,hostfwd=tcp:127.0.0.1:18080-:8080 \
  -net nic,netdev=n0,model=imx.enet \
  -kernel images/zImage -dtb images/board-rt.dtb -initrd images/rt.cpio.gz \
  -append 'console=ttymxc0,115200 ignore_loglevel clk_ignore_unused nowatchdog root=/dev/mmcblk3 rootwait init=/bin/sh' \
  -drive file=images/rootfs-sd.img,if=none,id=nacroot,format=raw,snapshot=on \
  -device sd-card,drive=nacroot,bus=sd-bus
```

Notes: the `loader` @0x02098000=0x349 and `sd-bus`/`root=/dev/mmcblk3` are the already-verified bits from `tools/qemu_drive.py`. `board-rt.dtb` = `board-headless.dtb` + `ethernet@02188000` enabled (+`fixed-link=<1 1 1000 0 0>` if the fec probe needs it) — make it with `repos/psa_NAC-emulator/tools/dtb.py::modify()`. If FEC proves flaky, drop the two `-net…` lines and rely on usb-serial (no DTB change needed). Serial console is now a unix socket so a Python driver can own it; `tools/qemu_drive.py`'s char-by-char `send()` pacing still applies (UART FIFO drops fast input).

### 6.3 Guest helper sketch — `guest-src/nac_stream_bridge.c` (LD_PRELOAD into the HMI app)

Port of `repos/psa_NAC-emulator/guest-src/egl_bridge.c`, changing only the sink:

- `eglChooseConfig`: rewrite `EGL_SURFACE_TYPE` window bit → PBUFFER (as upstream bridge does).
- `eglCreateWindowSurface(display,cfg,window==NULL,attr)` → `eglCreatePbufferSurface` WxH from `NAC_STREAM_W/H` (default 800×480).
- `QGuiApplication::platformNativeInterface` fallback (copy verbatim from `egl_bridge.c` — fixes the fontconfig null deref under minimalegl).
- `eglSwapBuffers`: call real swap, then — throttled (every swap or ≥100 ms apart) — state-preserving `glReadPixels` (save/restore FBO, PACK_BUFFER, ROW_LENGTH/SKIP, UNPACK_ALIGNMENT exactly like `capture_surface()` in `egl_bridge.c`) → RLE-encode RGBA → write packet to the stream fd (opened from `NAC_STREAM_DEV`, default `/dev/ttyACM0`):
  - frame packet: `"NACF" u32 seq u32 w u32 h u32 fmt(0=RGBA,1=RGB565,2=RLE-RGBA) u32 raw_len u32 len` + payload data.
- input thread on the same fd: parse `"NACI" u32 type(1=move,2=press,3=release) i32 x i32 y` → `dlsym(RTLD_NEXT,"_ZN22QWindowSystemInterface17handleMouseEventEP7QWindowRK6QPointFRS2_8QFlagsIN2Qt11MouseButtonEE…")` (resolve the exact Qt 5.5 mangled signature from `usr/lib/libQt5Gui.so.5.5.0` at build time, same way `qt_render_probe.c` resolves Qt ABI symbols) → window from `QGuiApplication::topLevelWindows()` → synthesize press/move/release. Keep a second helper `nac-uinput` (Option C) that writes the same packets to `/dev/uinput` instead.

Boot-side guest script `guest/rt-start.sh` = merge of `guest/hmi-start.sh` + `guest/hmi-display-start.sh` + `guest/software-display.sh`: tmpfs mounts, unpack `readwrite-data.tar.gz` + `ui-app-data-resource.tar.gz` (decrypt with `openssl smime -decrypt -in SWL/…/1010110/NAC_B2/OVIP/readwrite-data.tar.gz -inkey repos/psa-nac-firmware-reverse-engineering/Firmware_Keys/WAVE4/44.07.33-32-r0.key`, exactly `prepare_ui.py:85-92`), private dbus, console-logger bind mount (`guest-src/console_logger.c`), `dlt-daemon` with `WATCHDOG_USEC=20000000`, start NSM/AppFwkCore/UIFwkMasterProcess(-platform offscreen)/SurfaceManager, wait for `org.ovip.uifwk` via `dbus-send … NameHasOwner`, disable the Internet group plugin (crashes without InternetDataService, per `hmi-display-start.sh`), start Xvfb, then launch `HMIInternalApplication` with the env above. `insmod cdc-acm usbhid hid hid-generic evdev mousedev` early so `/dev/ttyACM0` and `/dev/input/eventX` appear.

### 6.4 Host viewer sketch — `tools/rt_viewer.py` (run with `/usr/bin/python3`, tkinter 8.5 verified on this Mac; no pip needed)

```python
#!/usr/bin/env python3
# /usr/bin/python3 tools/rt_viewer.py --sock /tmp/nac-stream.sock --qmp /tmp/nac-qmp.sock --w 800 --h 480
import socket, struct, tkinter as tk, json, sys
# connect to unix socket; read frames: magic NACF, seq,w,h,fmt,raw_len,len,payload
# fmt 0: raw RGBA -> build P6 PPM (drop alpha) -> tk.PhotoImage(data=ppm)   (PhotoImage reads P6 natively)
# fmt 2: RLE-decode -> same
# mouse: <ButtonPress>/<Motion>/<ButtonRelease> -> send "NACI" packet on the socket (path B)
#        and/or QMP input-send-event abs x/y scaled to tablet range + btn left (path A)
```

(tkinter `PhotoImage` accepts P6 PPM directly — no PIL. If a TCP transport is preferred, use the hostfwd port 18080 with the same protocol.)

### 6.5 Step-by-step to the first rendered frame

1. `brew install arm-none-eabi-binutils` (linker; §4). Sanity: `arm-none-eabi-ld --version`.
2. Write `tools/prepare_rt.py` — a macOS port of `repos/psa_NAC-emulator/tools/prepare_render.py`: download the 58 pinned debs from `archive.debian.org` per `tools/render-packages.json` (urllib + SHA-256), extract ar/tar in pure Python (`data_archive()` logic), lay out the Mesa/Xvfb overlay under `guest/mesa/`, decrypt the two UI asset archives with the WAVE4 key, and pack everything with `tools/pack_initrd.py` onto `images/earlyaudio-dynamic-emmc.cpio` → `images/rt.cpio.gz`.
3. Write `guest-src/nac_stream_bridge.c` + `nac_uinput.c` (§6.3), compile+link per §4 → `guest/nac/libNacStreamBridge.so`, `guest/nac/nac-uinput`; re-pack `rt.cpio.gz`. Verify with `file` (ELF32 ARM EABI5).
4. Make `images/board-rt.dtb` from `board-headless.dtb` via `dtb.py::modify()` (enable `ethernet@02188000`; add `fixed-link` if fec probe fails).
5. Launch QEMU with the §6.2 command line. In the serial shell: `insmod` mmc modules happen via the stock initramfs; then mount `/dev/mmcblk3`, chroot (`tools/enter-guest.sh` pattern), and check: `insmod cdc-acm.ko` → `/dev/ttyACM0` exists [usb-serial enumerated]; `insmod usbhid.ko evdev.ko mousedev.ko` → `/dev/input/eventX` for the tablet; `insmod fec.ko` → `eth0`. If usb-serial doesn't enumerate on usb-bus.1, move it to bus .0/.3 (DTB-enabled controllers).
6. Run `rt-start.sh`; wait for `NAC_HMI_DISPLAY_LAUNCH` on serial (master on D-Bus).
7. Host: `/usr/bin/python3 tools/rt_viewer.py --sock /tmp/nac-stream.sock --qmp /tmp/nac-qmp.sock` → first frame in the window. Expect black/solid first (matches psa_NAC-emulator's current checkpoint) — the milestone is *streaming frames*, then real QML content as services get stubbed.
8. Input check: click in the viewer → verify a `/dev/input/eventX` event (`hexdump -C /dev/input/eventX`) and/or a QML reaction in the next frames. If QMP path: send `input-send-event` abs values scaled to the tablet range.
9. Patch loop: `cp images/rootfs-sd.img images/rootfs-rt.img`; boot with `snapshot=off` on the copy; drop `patched/usr__lib__ovip__AAuto__libAAutoHMILib.so.1.0.0` → `/usr/lib/ovip/AAuto/libAAutoHMILib.so.1.0.0` (and the HMIInternalApplication lib; names are path-encoded in `tools/apply_patch.py`), or edit QML under `media/datastore/ui/…` (Pixel universe, see `notes/PHASE2.md`); restart `HMIInternalApplication`; watch the change live in the viewer. Reversible alternative: the vendor overlay `etc/enable_unionfs.sh` (`notes/FINDINGS.md`).

### 6.6 Performance & honesty notes

- TCG + softpipe at 800×480 will be **slow (order 1–10 fps)**, not car-real-time; `QSG_RENDER_LOOP=basic`, `OVIP_UIFWK_WELCOME_ANIMATION=0`, and a smaller window (e.g. 640×360) help. Fine for UI patch verification; measure real perf on the car (`notes/EMULATION.md` known limits).
- psa_NAC-emulator's frontier: the native display app rendered a **solid black** surface; Qt Quick groups loaded up to text layout after disabling the Internet group plugin. Getting actual themed QML pixels live is the main remaining work — missing persistence keys, DateTimeService, zone shared memory stubs (`docs/VALIDATION.md` "Limits").
- Vehicle functions (CAN, audio, camera) cannot be validated in QEMU regardless.

---

## Verified vs assumed — summary

**Verified in this workspace (files/QEMU runs on 2026-11-22):** kernel.config contents (§1, all greps from `emulator/images/kernel.config`); QEMU 11.1.3 sabrelite qtree, ramfb/virtio-gpu rejection, usb-tablet attach, `imx.enet`+user-netdev attach, QMP `input-send-event` acceptance with `-display none`; DTB node statuses (usb/ethernet/uart/ipu) in `board-headless.dtb`/`board-orig.dtb`; rootfs Qt plugin list, Vivante-only EGL, winston+libwlxs-viv-output, HMI binary paths, ScreenAreas.ini, input modules present, eglibc 2.18 loader/libs, `libz.so.1.2.5`; Apple clang ARM32 compile; `/usr/bin/python3` tkinter 8.5; UTM.app present; all psa_NAC-emulator sources quoted above.

**Assumed / to be proven in steps 5–8:** guest enumeration of `usb-serial`→`/dev/ttyACM0` and `usb-tablet`→`/dev/input/eventX` on the emulated ci_hdrc; fec probe against QEMU's lan9118-phy (fixed-link fallback); usb-tablet abs coordinate range; `QWindowSystemInterface::handleMouseEvent` injection under minimalegl; throughput of each transport under TCG; first non-black HMI frame.

## Key references (all local)

- `notes/EMULATION.md`, `tools/qemu_drive.py`, `tools/qemu_fullboot.py`, `tools/qemu_prep.py`, `tools/apply_patch.py`, `notes/FINDINGS.md`, `notes/PHASE2.md`
- `firmware/w4-44.07.33.32/emulator/images/kernel.config`, `…/boot-full.log`, `emu-frames/` (empty)
- `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/` (qt5 plugins, ovip bins, modules, compositor.conf, ScreenAreas.ini)
- `repos/psa_NAC-emulator/`: `README.md`, `docs/VALIDATION.md`, `tools/{run,prepare,prepare_ui,prepare_render,build_guest,dtb,pack_initrd,frames}.py`, `tools/render-packages.json`, `guest/{hmi-start,hmi-display-start,software-display,render,enter-guest}.sh`, `guest-src/{runtime.h,egl_bridge.c,qt_render_probe.c,qt_probe.c,egl_probe.c,console_logger.c}`

## Stage-2 build log (2026-11-22, verified on this Mac)
- QEMU 11.1.3 sabrelite: `-device usb-serial,...,bus=usb-bus.1` FAILS (exit 1) — ci_hdrc root ports are high-speed only, QEMU usb-serial/usb-hub are full-speed ("speed mismatch" then hard exit). usb-tablet on bus=usb-bus.3 attaches OK. => frame/input channel = FEC ethernet + slirp (`-nic user,model=imx.enet`), NOT usb-serial. board-rt.dtb = board-headless.dtb + ethernet@02188000 status=okay, phy-mode=rgmii (dtc roundtrip).
- Serial console: use `-serial stdio` with subprocess pipes; reader must use os.read(fd) — BufferedReader.read(4096) stalls the log at 4096-byte boundaries. Unix chardev sockets get "stolen" if a second client connects — don't peek.
- initrd: base earlyaudio-dynamic-emmc.cpio ends with TRAILER!!! — kernel stops there; must cut it before appending the overlay. Base has NO /bin — add bin/busybox (from rootfs) + applet symlinks (newc S_IFLNK records work) so rdinit=/bin/sh works. Mount rootfs RW (QEMU snapshot=on makes it disposable) — start_software_display ln's xkbcomp into /usr/bin.
- enter-guest.sh: add wait loop for /dev/mmcblk* (card probe takes guest-seconds under TCG); file has no shebang — invoke via `/bin/sh /nac/enter-guest.sh`.
- Bridge build: `tools/zig/zig cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os -fno-stack-protector -nostdlib -fPIC -shared` (needs ZIG_CACHE_DIR/ZIG_GLOBAL_CACHE_DIR in /tmp under sandbox). All undefined syms verified present in firmware libc-2.18/libpthread-2.18/libdl-2.18. Interposed syms confirmed GLOBAL in the .so: eglSwapBuffers, _ZN14QOpenGLContext11swapBuffersEP8QSurface, _ZN15QGuiApplication23platformNativeInterfaceEv.
- Qt 5.5.0 input injection: dlsym RTLD_DEFAULT `_ZN22QWindowSystemInterface16handleMouseEventEP7QWindowRK7QPointFS4_6QFlagsIN2Qt11MouseButtonEES5_INS6_16KeyboardModifierEENS6_16MouseEventSourceE` = (QWindow*, const QPointF&, const QPointF&, MouseButtons, KeyboardModifiers, MouseEventSource); QPointF = 2 doubles passed by ref. Window captured via swapBuffers hook (QSurface* == QWindow*). Geometry comes from eglQuerySurface on the pbuffer => NAC_RT_W/H=1920x720 gives true WHD layout.
- Guest script: emulator-rt/guest (mesa 114 libs + Xvfb/xkbcomp/xkb tree, assets tars, libNacStreamBridge.so, scripts) packed by tools/prepare_rt.py into emulator-rt/images/rt.cpio.gz (~48MB). Launch: tools/qemu_rt2.py; viewer: /usr/bin/python3 tools/rt_viewer.py --port 5555 --scale 2.
- Protocol: guest->host "NACF" u32 seq u32 w u32 h u32 len + RGB24 top-down, per eglSwapBuffers; host->guest "NACI" u8 type(0 move/1 press/2 release) u32 x u32 y.
- Guest boot status: NAC_ROOTFS_OK, NAC_RT_NET_READY, NAC_RT_START_END all seen; waiting on org.ovip.uifwk D-Bus name before HMI launch (slow under TCG).

## BREAKTHROUGH (2026-11-22 ~04:30): live streaming works
- Root cause of all preload segfaults: **lld `-z now` (BIND_NOW) output crashes eglibc 2.18 ld.so during relocation processing** (in-guest A/B: -z now => SIGSEGV at "relocation processing", lazy => OK). Link with plain `zig ld.lld -m armelf_linux_eabi -shared --hash-style=both --allow-shlib-undefined` (NO -z now). Executables: ld.lld with `--dynamic-linker /lib/ld-linux-armhf.so.3 --entry _start` + firmware libc-2.18.so/libdl-2.18.so work (hello rc=42).
- Second root cause: **interposing `QOpenGLContext::swapBuffers` (even pass-through) crashes the HMI** in QSGGuiThreadRenderLoop::renderWindow -> swapBuffers -> QSurface::supportsOpenGL (bad d-ptr; libHMIUtils' own SIGSEGV handler printed the bt). The repo's egl_bridge.c (no swapBuffers hook, no constructor) works: NAC_EGL_SWAP_CAPTURE_OK seen.
- Working config: MINIMAL bridge (`-DNAC_RT_MINIMAL`: repo egl hooks + NACF frame streaming in eglSwapBuffers + input thread reading NACI on the same socket; window via focusWindow fallback) at 800x480: NAC_RT_HOOK_eglSwapBuffers + NAC_RT_STREAM_CONNECTED=10.0.2.2:5555, HMI alive, frames flowing to rt_viewer.py.
- Relaunch: `python3 tools/qemu_rt2.py` (bg), viewer `/usr/bin/python3 tools/rt_viewer.py --port 5555 --scale 2`; size via `NAC_RT_W=1920 NAC_RT_H=720 python3 tools/qemu_rt2.py`.

---

## Making UI content visible (2026-11-22) — HISTORICAL

> **Superseded.** The sections below describe the "HMI window is always black"
> phase and the WebPortal fallback that was never wired end-to-end. The genuine
> factory HMI now renders the Peugeot welcome and the clickable carousel, and a
> `SETTINGS / PATCHES & PAYLOADS` page is reachable from it. See the top of this
> file, `HANDOFF.md` and `nac-exploit-lab (private)`. Kept only as the
> capture/streaming investigation record.

### TL;DR

The frame **capture/streaming path is proven correct and stable**: the
`qt-render-probe` (firmware Qt 5.5 + Mesa softpipe, painting through the same
`libNacStreamBridge.so` eglSwapBuffers hook) streams **8/8 non-black frames at
both 800x480 and 1920x720** (`max=255` in every frame), and
`tools/rt_viewer.py` decodes and displays them in its window. The **real
HMIInternalApplication window stays 100% black at both resolutions even with
FBO-aware capture** — its scene graph renders an *empty scene*: no screen /
subsurface is ever assigned to its window in the headless setup (the
master/SurfaceManager zone pipeline expects the wayland compositor +
DisplayManager; see below). Root causes found and fixed along the way are
documented here; the remaining HMI-content gap and the WebPortal fallback are
at the end.

### What was verified this session (all on this Mac, QEMU 11.1.3 sabrelite TCG)

1. **Probe frame is colored through the bridge** (run 8/9/10, port 5557):
   `tools/dump_multi.py` (new: multi-connection NACF listener) recorded
   - 800x480: frames 0-7 all `min=0 max=255` (means 63-74, hue cycling per swap)
   - 1920x720: frames 0-7 all `min=0 max=255` (means 63-77)
   - evidence PPMs: `/tmp/nac-rt-evidence/rt5557_c1_f0..f7.ppm` (1920x720)
   - probe colors: darkBlue bg `(0,0,128)`, red `(255,0,0)`, green `(0,255,0)`,
     bar cycles red→cyan→... per swap (f0 has red bar, f3 has cyan bar)
2. **rt_viewer.py shows the frames**: run 10 with
   `/usr/bin/python3 tools/rt_viewer.py --port 5557 --scale 2` printed
   `frame 0..7 800x480 decoded, pixels min=0 max=255` (8 colored frames in the
   window), then the HMI connected and streamed black (`min=0 max=0`).
   (Also fixed a small `struct.error` in `send_input` for out-of-range coords,
   and rt_viewer now prints one line per decoded frame with pixel min/max.)
3. **HMI stays black — explicitly**: at 800x480 AND 1920x720, HMI frames are
   `min=max=0 mean=0.0` (e.g. `/tmp/nac-rt-evidence/rt5557_c2_f0.ppm`).
   Bridge diagnostics inside the HMI process (`NAC_RT_GLDIAG`) show
   `draw_fb=0 read_fb=0 exposed=1 renderer=Gallium 0.4 on softpipe`,
   `glerror_after_read=0x0` — i.e. the HMI window **is** exposed, QSG renders
   into FBO 0 (Qt 5.5 `QSGRenderer::renderScene(0)` → `bindDefault()`), our
   hook reads exactly that FBO before the real `eglSwapBuffers`, and there is
   no GL error. So the capture target is right; the *scene content* is empty.
4. **Env propagation is fine**: `/proc/<HMI pid>/environ` contains
   `QSG_RENDER_LOOP=basic`, `QT_QPA_PLATFORM=minimalegl`, `LD_PRELOAD=...`,
   `NAC_RT_STREAM=...` — the basic (gui-thread) render loop IS active.

### Root causes found & fixes applied (all under emulator-rt/ + tools/)

- **Crash on first real QSG render**: interposing
  `QOpenGLContext::swapBuffers` with a one-arg hook is wrong — the symbol is a
  member function `(this=QOpenGLContext*, QSurface*)`; the hook misread `this`
  as the surface and SIGSEGV'd inside `QSurface::supportsOpenGL` (bt:
  `QSGGuiThreadRenderLoop::renderWindow → QOpenGLContext::swapBuffers →
  QSurface::supportsOpenGL`). Fix: **removed the swapBuffers interposition
  entirely** (`nac_stream_bridge.c`); input injection uses the
  `QGuiApplication::focusWindow()` fallback. With this, the HMI no longer
  crashes (`NAC_RT_HMI_EXIT` was 139 before, now stays alive).
- **FBO-aware capture is now the default path** in `stream_frame()`: it reads
  `GL_DRAW_FRAMEBUFFER_BINDING` at swap entry and reads from that FBO when
  non-zero, else FBO 0 (`capture_fb`), restoring the caller's read-FBO and
  pixel-pack state afterwards. `NAC_RT_GLDIAG` lines (draw_fb/read_fb/exposed/
  renderer, first 3 swaps) are kept — they are the evidence in (3).
- **Missing `/opt/ui` assets**: `hmi-start.sh` only extracts `./var` from
  `readwrite-data.tar.gz`; the welcome image lives at `./opt/ui/WelcomeScreen/
  Welcome_Screen.png`. `rt-start.sh` now also extracts `./opt`
  (`NAC_RT_OPT_EXTRACT_RC=0`, file verified present in-guest).
- **Welcome animation**: `OVIP_UIFWK_WELCOME_ANIMATION=1` now set for the HMI
  launch in `rt-start.sh` (stock service sets 0; decompiled: unset/≥1 enables
  `openWelcomePanel` → `showSubsurface(..., "WelcomeSurface", ...)`).
- **Looping probe**: `guest-src/qt_render_probe.c` now reads
  `NAC_RT_W/H` (default 800x480) and paints+swaps `NAC_RT_SWAPS` times
  (default 8, bar hue cycles) so capture stability can be checked over ≥5
  frames; `tools/prepare_rt.py` builds it (`build_probe()`). Probe section of
  `rt-start.sh` uses `${NAC_RT_W:-800}` etc.
- **OVIPLogger console backend is OFF by default**: bind-mounting
  `/tmp/nac/logger` over the OEM backend dir made `UIFwkMasterProcess` never
  register `org.ovip.uifwk` (MASTER_TIMEOUT) in two runs. `prepare_rt.py`
  only packs `logger/libConsoleBackend.so` when `NAC_RT_LOGGER=1`, and the
  copied `hmi-start.sh` bind is conditional on `NAC_RT_LOGGER` in the guest
  env. Default = OEM backends stay (master works).
- `tools/qemu_rt3.py`: standalone launcher (own `/tmp/nac-rt3-*` logs/sockets,
  port from `NAC_RT_PORT`), richer DIAG (HMI `/proc` status, full D-Bus
  ListNames, `/ScreenManagerServer` introspection, service logs) plus an
  ad-hoc channel: write a shell one-liner to `/tmp/nac-rt3-extra.cmd` and it is
  sent into the guest chroot on the next cycle.
- `tools/dump_multi.py`: multi-connection NACF listener saving per-connection
  PPMs with min/max/mean/uniq stats.

### Why the HMI window is still black (documented, not fixed)

The HMI registers its screens (`HMI_2121` background panel, `WELCOME`, …) with
`org.ovip.uifwk.screenmanagerserver` (`/ScreenManagerServer`, methods
`requestShow(i shmId[, u token])`, `showSubsurface(i, s, i, i, i, i)`, …).
The master's black-panel logic (`[CBlackPanel]: evaluateDarkModeInput requests
(mBlackPanelInitialized, mRequestNSM, mRequestDisplayManager, …)`) gates
showing the main screen on NSM **and** `com.contiautomotive.DisplayManager`
(`DispMgrDaemon`, now started in `rt-start.sh`). In the real car the wayland
compositor (`wayland-viv-compositor`, needs `/dev/galcore` — absent in QEMU)
consumes the surfaces; headless, no screen is ever shown to the HMI window, so
the QML scene stays empty and every captured frame is the cleared (black)
buffer. `OVIP_UIFWK_WELCOME_ANIMATION=1` alone does not change this because
`openWelcomePanel` is only reached from `exitVisualOFF` when
`ScreenManager::isScreenShown()` is true.

### Fallback for real visible UI content: WebPortal

Per the original plan, the practical path to *recognizable* NAC UI content
headless is the WebPortal channel: `PortalBrowserApplication`
(`/usr/bin/ovip/WebBrowser/…`, `libWebPortalAL.so` reads `ERG_OVIP_URL_PSA` /
`URL_PSA`) renders a QtWebKit page into a page window; or drive
`HMI.WebBrowser.show(url)` with a `data:text/html` page with big colored divs.
Not wired end-to-end in this session — left as the documented next step; the
streaming/viewer/input pipeline above is proven and reusable for it.

### Exact repro commands

```sh
cd /Users/marko/Documents/peugeot
python3 tools/prepare_rt.py                      # builds bridge+probe, packs rt.cpio.gz
# terminal A — frame evidence (PPMs + stats):
python3 tools/dump_multi.py 5557 100 /tmp/rt5557 1800 &
# terminal B — boot (800x480 probe, HMI also launches and stays black):
NAC_RT_PROBE=1 NAC_RT_SWAPS=8 NAC_RT_W=800 NAC_RT_H=480 NAC_RT_PORT=5557 python3 tools/qemu_rt3.py
# or 1920x720: NAC_RT_W=1920 NAC_RT_H=720
# viewer window (macOS tkinter is native; no DISPLAY needed):
/usr/bin/python3 tools/rt_viewer.py --port 5557 --scale 2
# watch guest markers: /tmp/nac-rt3-console.log (NAC_RT_HMI_LAUNCH, NAC_PROBE_SWAP=n,
# NAC_RT_GLDIAG …); ad-hoc guest shell: echo "<cmd>" > /tmp/nac-rt3-extra.cmd
```

Expected: probe connection streams 8 frames with `max=255`; the HMI connection
streams `max=0` frames (black — see above). `run-emu.sh` still works for the
interactive 1920x720 viewer demo (probe off by default; set `NAC_RT_PROBE=1`).
