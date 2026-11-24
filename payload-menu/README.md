# payload-menu — runtime-only tweaks menu for the PSA NAC (Wave 4, 44.07.33.32)

A root agent + WebSocket menu page that run **entirely in RAM** after the
lab-verified usbserial PL2303 exploit. Flip pre-made tweaks from the car's own
browser channel; **power-off reverts everything** (no NAND/UBIFS, no SWL, no
bootloader, no OCOTP writes — see *Safety invariants*).

```
 exploit (fake PL2303, 1st USB port)  -->  root shell
      |
      v
 run-menu.sh  (on the exploit stick)  -->  copies /etc/nac-payloads, /etc/nac-menu
      |                                    starts bin/nac_menu_agent (setsid &)
      v                                    writes URL_PSA (zone 0110) via pcl
 127.0.0.1:8765  WebSocket JSON-RPC  <-->  NAC QtWebKit browser page (menu.html)
 127.0.0.1:8766  line control (nc)   <-->  payload shell scripts (telecoding)
```

## Files

```
payload-menu/
├── agent/nac_menu_agent.c      single-file ARM32 agent (no libc headers, no deps)
├── payloads/
│   ├── *.json                  7 payload definitions (id/name/description/apply/revert/needsHmiRestart)
│   └── scripts/*.sh            idempotent apply|revert scripts (busybox sh)
├── menu/menu.html              ES5 menu page (QtWebKit 5.5 safe), NAC dark theme
├── build.sh                    zig cross-build + URL_PSA bootstrap + install tree
├── test_in_emulator.sh         boots tools/qemu_rt2.py-style RT emulator and drives the menu
├── test/emu_driver.py          console+WebSocket driver used by the test
└── build/                      (generated) nac_menu_agent, url_psa.txt, install/
```

## Build

From the repo root (recipe verified in notes/REALTIME-EMU.md; **never add
`-z now`** — it segfaults the firmware's eglibc 2.18 ld.so):

```sh
sh payload-menu/build.sh
```

which runs exactly:

```sh
export ZIG_CACHE_DIR=/tmp/zig-cache ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp
tools/zig/zig cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os \
  -fno-stack-protector -nostdlib -fno-unwind-tables \
  -fno-asynchronous-unwind-tables -fPIC -c \
  -o payload-menu/build/nac_menu_agent.o payload-menu/agent/nac_menu_agent.c
tools/zig/zig ld.lld -m armelf_linux_eabi --entry _start \
  --dynamic-linker /lib/ld-linux-armhf.so.3 --image-base 0x10000 \
  --allow-shlib-undefined \
  -o payload-menu/build/nac_menu_agent payload-menu/build/nac_menu_agent.o \
  firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/libc-2.18.so \
  firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/libdl-2.18.so
```

`build.sh` then verifies with pyelftools that **every undefined symbol of the
agent exists in the firmware's `libc-2.18.so`/`libdl-2.18.so`**, assembles
`build/install/`, and generates `build/url_psa.txt`.

Output:
- `build/nac_menu_agent` — ELF 32-bit LSB executable, ARM EABI5, interpreter
  `/lib/ld-linux-armhf.so.3` (verified: all symbols resolve; host-side WS
  logic test passed on an aarch64 build of the same source).
- `build/url_psa.txt` — the ≤100-byte `URL_PSA` bootstrap for zone 0110
  (currently 97 bytes):
  ```
  data:text/html,<svg/onload=new(WebSocket)('ws://127.1:8765').onmessage=function(x){eval(x.data)}>
  ```
  (`127.1` is the IPv4 shorthand for 127.0.0.1 — eglibc `getaddrinfo` resolves
  it. The agent also binds `:80` as an alias when free, so the
  `ws://127.0.0.1` variant in `build/url_psa.variants.txt` works too.)
  The agent **auto-pushes `menu.html` as the first WebSocket frame** after the
  handshake, and the bootstrap `eval()`s it — so the full page fits in the
  100-byte field regardless of size (morcibacsi pattern).
- `build/install/` — the tree to copy onto the exploit stick.

## Install / start after the exploit

1. Copy `payload-menu/build/install/` to the root of the FAT32 exploit stick
   (next to the exploit's own files), keeping the layout:
   `bin/nac_menu_agent`, `etc/…`, `run-menu.sh`, `url_psa.txt`.
2. The exploit payload (jcmfernandes/psa-nac-usbserial-overflow) runs a
   `sh -c` command as root via `call_usermodehelper`. Point it at:
   ```sh
   sh /media/<stick-label>/run-menu.sh
   ```
   or manually from the root shell / telnet payload:
   ```sh
   setsid /media/<stick-label>/bin/nac_menu_agent /media/<stick-label>/etc/nac-menu-agent.conf &
   ```
   `run-menu.sh` copies the payload defs to `/etc/nac-payloads`, the menu to
   `/etc/nac-menu/menu.html`, the config to `/etc/nac-menu-agent.conf`, starts
   the agent, and sets `URL_PSA` to the bootstrap via the ctrl socket.
3. Open **Connected Apps** in the NAC (or reboot the browser page once) — the
   HMI loads `URL_PSA`, the bootstrap connects to `ws://127.0.0.1:8765`, evals
   the pushed menu page, which renders the toggle list and calls
   `HMI.WebBrowser.show()` when available.

## Agent protocol

WebSocket text frames, JSON, on `127.0.0.1:8765` (plus alias `:80`):

| request | reply |
|---|---|
| (none — server pushes menu.html first) | page HTML |
| `{"op":"list"}` | `{"op":"list","url_write":N,"url_psa":"…","payloads":[{id,name,description,on,needsHmiRestart}]}` |
| `{"op":"toggle","id":"…"}` | `{"op":"toggle","ok":1,"id":"…","on":1,"rc":0,"output":"…"}` (runs apply or revert via `/bin/sh -c`, flips state only on rc=0) |
| `{"op":"page"}` | menu.html again |
| `{"op":"seturl","url":"…"}` / `{"op":"geturl"}` / `{"op":"restoreurl"}` | URL_PSA write/read/restore via pcl |
| `{"op":"setkey","app":"…","key":"…","hex":"01"}` / `{"op":"getkey",…}` | generic telecoding key write/read via pcl |
| `{"op":"ping"}` | `{"op":"pong"}` |

Line control on `127.0.0.1:8766` for shell scripts:
`ping` · `geturl` · `seturl <url>` · `restoreurl` · `setkey <app> <key> <hex>` · `getkey <app> <key>`.

State lives in `/run/nac-menu/state.json` (tmpfs — gone at power-off). The
agent itself only writes under `/run/nac-menu` and the telecoding store; it
**refuses to run any payload command containing** `/dev/mtd`, `mtdblock`,
`flash_otp`, `OCOTP`, `/dev/mmcblk`, `ubiattach`, `swl`, `bootloader`,
`/boot/`, `fastboot`, `of=/dev/` (logged as REFUSED).

## URL_PSA / telecoding store — the pinned-down answer

The OBD diag tools (PyPSADiag / arduino-psa-diag, NAC key `D91C`) write zones
over UDS (0x22/0x2E DIDs) into `DiagSvcPrdTelecoding`/`DiagCalibration`, which
call the shipped persistence library. Concretely (verified against
`usr/share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv` + decomp/):

| key | registry | size | persistence app (group) | meaning |
|---|---|---|---|---|
| `ERG_OVIP_URL_PSA` | `0x0100b281` | 100 | `ovip-core-ssw-diag-calibration` | zone 0110 `Calibration_Fct_INTERNET` URL_PSA; default `file:///usr/share/brw/local/index.html` (NUL/space padded) |
| `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000` | `0x010088b4` | 1 | `ovip-sys-conn-carplay` | zone 2108 `DZR` CarPlay feature activation (0x01 = on) |

The agent writes these **through the same library the diag tool uses** —
`dlopen("/usr/lib/libpersistence_client_library.so.7")`, then
`pclInitLibrary("ovip-core-ssw-diag-calibration", 1)` and
`pclKeyWriteData(0xff, "ERG_OVIP_URL_PSA", 0, 0, buf, 100)`
(signatures confirmed in `decomp/libCarPlayAL.c`, `decomp/swl-manager.c`).
The bytes land in the persistence store under `/Data/mnt-wt/<app>/…`
(SQLite via `ssw_pers_cache_svc`). So **no OBD tool is needed at runtime**;
if the pcl daemons are unreachable the config option `url_psa_enable=0`
disables it and the fallback is the OBD diag tool (backup first, restore
after — morcibacsi README). The agent backs up the current URL_PSA to
`/run/nac-menu/url_psa.backup` at startup; `restoreurl` puts it back.

Note: `/Data/mnt-wt` is the **data partition**, so telecoding/URL_PSA changes
persist across power-off by design (that's how the factory diag works). The
agent therefore only changes them on explicit `seturl`/`setkey`, always keeps
a backup, and the README checklist says to restore URL_PSA after browser tests.
All *payloads* (cfg keys, mounts, telnetd, splash) are RAM-only.

## Payloads (all idempotent, each with apply + revert)

| id | what it does | persistence |
|---|---|---|
| `aa-fullscreen` | writes `/home/root/cfg` (`readFromFile=true`, `screenWidth=1920`, `screenHeight=720`, margins 0, `videoDPI=240`, `videoResolution=1080p`, `autoconnect=true`) — read by `libAndroidAutoAppLogic.so` on phone plug-in | `/home/root/cfg` is the vendor config file (NAND, rw-remount like the stock exploit cfg payload); original backed up to `/run/nac-menu/aa-fullscreen.cfg.backup` and restored on revert |
| `carplay-fullscreen` | bind-mounts a modified `ScreenAreas.ini` (`[WHD] FULLSCREEN=@Rect(0 0 1920 720)`) over the stock file + restarts `HMIInternalApplication` (supervisor restarts it) | bind mount = RAM-only |
| `carplay-bt` | `setkey ovip-sys-conn-carplay ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000 01` via ctrl socket (telecoding 2108 DZR) | data partition (restore with `00`) |
| `unionfs-overlay` | runtime `mount -t unionfs -o dirs=/run/nac-menu/unionfs-upper=rw:/usr=ro unionfs /usr` — deliberately does **not** use `/etc/enable_unionfs.sh` (that rewrites `/sbin/init` on NAND) | RAM-only |
| `telnet-root` | `telnetd -p 23 -l /bin/sh` | process only |
| `splash-swap` | bind-mounts `/run/nac-menu/splash.fb.lzo` over `/usr/share/screens/screen3.fb.lzo` and shows it (`lzop -dc … > /dev/fb0`) | RAM-only |
| `reboot-test` | `sync; reboot -f` — the safe reboot-chain test (do once with someone watching, notes/PHASE2.md) | — |

## Emulator end-to-end test

```sh
sh payload-menu/test_in_emulator.sh            # agent + WS + cfg-toggle verification
sh payload-menu/test_in_emulator.sh --full-hmi # + boot the emulated HMI
/usr/bin/python3 tools/rt_viewer.py --port 15555 --scale 2   # then click in the viewer
```

The script builds the agent, stages `build/install/` over a host HTTP server,
boots QEMU sabrelite with the same images as `tools/qemu_rt2.py`
(`board-rt.dtb`, `rt.cpio.gz`, `rootfs-sd.img` with `snapshot=on`), drives the
serial console (`test/emu_driver.py`), wgets the agent into the guest over
slirp (`10.0.2.2:18000`), starts it, and from the host speaks WebSocket to
`127.0.0.1:18765` (hostfwd → guest :8765): expects the auto-pushed menu page,
`list` with all 7 payloads, `toggle aa-fullscreen` → asserts
`/home/root/cfg` in the guest now has `screenWidth=1920`, revert → asserts
restored, and checks `/run/nac-menu/state.json`. With `--full-hmi` it also
starts `rt-start.sh`; watch frames in `rt_viewer.py --port 15555` and click the
menu (or inject touch via QMP `input-send-event` on `/tmp/nac-test-qmp.sock`).
In the emulator the persistence daemons may not run, so `seturl` there is
informational; on the car it uses the pcl store above.

## On-car first-run procedure (from notes/PHASE2.md)

1. **reboot-test first**, with someone watching the unit — proves the boot
   chain is intact after the exploit (everything else is RAM-only).
2. Then non-rebooting payloads (`telnet-root`, `aa-fullscreen`, `carplay-bt`)
   while stationary; verify each in the menu UI.
3. Browser/menu tests: set URL_PSA via the agent, confirm the menu renders in
   Connected Apps, then **restore URL_PSA** (`{"op":"restoreurl"}` or OBD diag
   restore from your backup).
4. Never run the exploit while driving; prefer `cfg`/`telnet`-class payloads
   over rebooting ones on the road.

## Task checklist

- [x] agent build (zig → ARM32, symbols verified against firmware libs)
- [x] payload JSONs + idempotent scripts (7 toggles)
- [x] menu.html (ES5, ws-only, NAC-styled, `HMI.WebBrowser.show` guarded)
- [x] URL_PSA bootstrap ≤ 100 bytes (`build/url_psa.txt`, 97 B)
- [x] telecoding store path pinned: pcl keys `ERG_OVIP_URL_PSA` (app
      `ovip-core-ssw-diag-calibration`) and `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000`
      (app `ovip-sys-conn-carplay`) via `libpersistence_client_library.so.7`
      → `/Data/mnt-wt/<app>/…`
- [x] host-side WS/JSON functional test of the agent (aarch64 build)
- [x] emulator test script (`test_in_emulator.sh`) — boots RT emu, injects
      agent, toggles `aa-fullscreen`, verifies `/home/root/cfg` in guest
- [ ] run `test_in_emulator.sh` on this Mac (QEMU TCG; slow but automated)
- [ ] run `--full-hmi` + `rt_viewer.py` and click through the menu in the
      emulated HMI (human step)
- [ ] on-car: exploit → `run-menu.sh` → menu in Connected Apps → toggles →
      restore URL_PSA → power-off verify stock

## Emulator integration (interactive Settings page)

The on-car agent above is unchanged. For the QEMU emulator there is a separate,
self-contained interactive path: `./run-emu.sh` (or `./run-carousel.sh`) boots the
real firmware HMI and, on the factory **Settings** tile, opens a native-looking
`SETTINGS / PATCHES & PAYLOADS` page inside the HMI process. Rows apply/revert
**emulator-safe variants** of these payloads (`emulator-rt/guest/nac-payloads/scripts/`),
which avoid HMI restarts, reboots and `/usr` mounts that would kill the emulator
session. Automated witness: `./run-menu-test.sh` → `MENU WITNESS PASS`.
Full details: `notes/PAYLOAD-MENU-EMU.md`.

## Safety invariants

- RAM-only: payload state and files live in `/run`, `/tmp`, `/dev/shm`, bind
  mounts, or unionfs-on-tmpfs; **power-off = stock system** (except the two
  sanctioned persistent stores: `/home/root/cfg` and telecoding keys, both
  backed up and restorable).
- The agent never writes NAND/UBIFS, SWL, bootloader, OCOTP/fuses; it
  blacklists payload commands that would, and logs everything to
  `/run/nac-menu/agent.log` + stderr.
- No `-z now` in any guest binary (eglibc 2.18 ld.so segfault); no interposing
  `QOpenGLContext::swapBuffers` (crashes the HMI).
- Restore `URL_PSA` (zone 0110) after browser testing; back up telecoding
  before changing zone 2108.
