# W63 — Mesa Wayland client stack: `libNacWaylandEgl` ABI + multi-client audit

**Safety:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Read-only audit: no QEMU was started, no
shipped byte, unit, QML or code file was changed, and the only writes are this
note plus `evidence/p0-native-lvds-2026-12-13/`. The two audited runs are the
`--stock-os` P0 lanes through `tools/qemu_gate.sh` with `snapshot=on` at
`5cbadd51` (rootfs `6c83c8b1…`, `sha_match=true`); their raw consoles stay in
`/tmp`. Companion evidence: `p0-mesa-wayland-slot3.json`,
`p0-mesa-wayland-diag-slot4.json` in that directory.

## 1. Audited artifacts

| File | SHA-256 |
|---|---|
| `emulator-rt/guest-src/nac_wayland_egl.c` | `71d5c9c399150b3ff323e51d82472f7dd39a49dd5668d199c62f267b193bda84` |
| `emulator-rt/guest-src/build_wayland_egl.sh` | `c1556e11afea047754959dcf26667dddb0411805bb04b9b28312803e2642701d` |
| `emulator-rt/guest/stock-overlay/gal-shim/gal-bind.sh` | audited at `5cbadd51` (staging block, lines 35–55) |
| `tools/build_gal_shim_overlay.py` | Mesa drop-in + `MESA_WAYLAND_CLIENT_UNITS` |
| guest Mesa (`emulator-rt/guest/mesa/lib`, `dri/`) | `libEGL.so.1.0.0`, `libGLESv2.so.2`, `libglapi`, `libgbm`, `dri/swrast_dri.so` — 13.0.6-1~bpo8+1 armhf |
| stock rootfs (`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root`) | `usr/lib/libEGL.so.1` (Vivante), `usr/lib/libwayland-*`, `lib/libstdc++.so.6`, Qt5 wayland plugins |

Built shim (rebuilt here from the same source with the same script, byte for
byte identical to what both runs recorded):
`bytes=5244`, `sha256=a71f20321a55f264da1b69121db46881cf18d926f369d441750e32717fd4bb89`.

## 2. ABI verdict — matches Mesa 13.0.6, verified three ways

| Claim | How it was checked | Result |
|---|---|---|
| Mesa 13.0.6 `libEGL.so.1` does **not** ship `wl_egl_window_*` | parsed `.dynsym` of `libEGL.so.1.0.0` | 0 defined, 0 undefined `wl_egl_window_*`; `DT_NEEDED` has 21 entries, **no** `libwayland-egl.so.1` → the caller must supply the struct |
| stock Qt plugins need exactly those four symbols | `.dynsym` + `.gnu.version` of `wayland-graphics-integration-client/libwayland-egl.so` and `platforms/libqwayland-egl.so` | both import `create/destroy/resize/get_attached_size` **unversioned**, `DT_NEEDED=libEGL.so.1` only (stock Vivante `libEGL.so.1` exports all four) → without the shim the Mesa lane dies at plugin load |
| the shim exports them compatibly | `.dynsym` of the rebuilt shim | 4 global `FUNC` exports, **unversioned** (satisfies the unversioned imports), `SONAME=libNacWaylandEgl.so`, `DT_NEEDED` = `libc.so.6` only, undefined = `calloc`/`free` |
| struct layout/size | recompiled the shipped source to ARM assembly and read the emitted offsets | `calloc(1, #40)`; `surface`@0, `width`@4, `height`@8, `dx`@12, `dy`@16 (`stmib r0,{r1,r2,r3,lr}`), `attached_width`@20, `attached_height`@24, `private`@28, `resize_callback`@32, `destroy_window_callback`@36 — the Mesa 13.0.6 field order, and the callbacks are called as `cb(window, private)` |
| no cross-process state | section table of the shim | only `.rel.plt`, **no `.rel.dyn`** → no writable globals; all state is caller-owned heap |
| stock Wayland libraries stay sufficient | `libEGL.so.1.0.0` imports 29 `wl_*` symbols; compared with the stock `libwayland-client.so.0`/`libwayland-server.so.0` that `gal-bind.sh` keeps | 0 missing (`libwayland-client` 0.3.0 / server 0.1.0 are the same 1.6.0 series the debs were built against) |
| staged C++ runtime does not downgrade | `GLIBCXX_*` in staged vs stock `libstdc++.so.6` | staged 3.4.20 ⊇ stock 3.4.19 — an upgrade, so stock-compiled plugins keep resolving |

Bottom line for **concurrent clients**: the shim is stateless and per-process
(`LD_PRELOAD`), every window is an independent 40-byte `calloc` owned by the
calling client, and nothing in it is shared with the compositor or another
client — so `HMIInternalApplication`, `HMISystemApplication`,
`UIFwkMasterProcess` (and any future app started from those units) cannot
interfere through it. The ABI surface is correct as shipped.

## 3. Edge cases and hardening recommendations

1. **`wl_egl_window_create` rejects `width<=0 || height<=0`** (c:42-44) whereas
   Mesa allocates unconditionally. A client that creates a 0x0 window (hidden
   window, app opened in background, not-yet-sized QQuickWindow) gets `NULL`
   and its EGL path fails. Ranked **medium** for Media/Settings/Phone/Nav.
   Fix: allocate anyway; keep only the `calloc` failure check.
2. **`wl_egl_window_resize` silently ignores `width<=0 || height<=0`** (c:67)
   where Mesa applies the values. Hide → `resize(0,0)` leaves a stale size, so
   the next `eglSwapBuffers` attaches a buffer at the old geometry. Ranked
   **low** (cosmetic mis-size, no corruption). Fix: match Mesa.
3. **`attached_width/attached_height` are only ever written by Mesa's libEGL**
   (c:32-33, 79-90). `get_attached_size` therefore returns 0x0 until the first
   attach — same as Mesa after create, but a client that drives a resize loop
   from it would spin. Not observed; verify with an in-guest wrapper before
   believing a future "surface too small" bug. Ranked **low / unverified**.
4. **The layout is the whole contract, and it is not described by any public
   header.** The shim hard-codes the ARM32 Mesa layout. If a process that
   preloads the shim ends up bound to the *stock Vivante* `libEGL.so.1`
   (absolute `dlopen`, or an `LD_LIBRARY_PATH` reset in a child), Vivante will
   read our Mesa-layout struct with its own layout (its `wl_egl_window_create`
   is 276 bytes of code, not a 40-byte calloc). Ranked **high severity / low
   likelihood**. Fix options: a constructor in the shim that resolves
   `eglQueryString(EGL_NO_DISPLAY, EGL_VERSION)` and prints one
   `NAC_WLEGL_BACKEND lib=… version=…` marker per process, or only stage the
   shim for units whose `libEGL.so.1` resolves to `/tmp/nac-mesa-client`.
5. **Denylist staging is fragile** (`gal-bind.sh`:41-47 links every
   `/tmp/nac/mesa/lib/*` except `libfreetype`, `libwayland-client`,
   `libwayland-server`). That pulls 106 symlinks including `libstdc++`,
   `libgcc_s`, `libGL`, `libLLVM-3.8`, `libX11`, `libpng12` into the three
   client units while the compositor keeps the stock C++ runtime. Safe today
   (see §2), but a future Mesa rebuild from an older distro would silently
   downgrade the runtime of exactly those units. Fix: switch to an allowlist
   (`libEGL`, `libGLESv2`, `libglapi`, `libgbm`, `libdrm*`, `dri/`).
6. **The drop-in covers only three units** (`MESA_WAYLAND_CLIENT_UNITS` in
   `tools/build_gal_shim_overlay.py`). Apps started by other units
   (`mms.service`, nav, settings, phone …) keep the stock EGL stack over an
   absent `/dev/galcore` while HMI children use Mesa/wl_shm — a mixed stack in
   one display. Fix: one shared env file (e.g.
   `/run/nac-full/mesa-wayland.env`) referenced by every client unit, or extend
   the tuple as each app unit is brought up.
7. **Two sonames, one inode** (`libwayland-egl.so.0` and `.so.1` both symlink
   `/tmp/nac/libNacWaylandEgl.so`, `gal-bind.sh`:50-51): glibc de-duplicates by
   device/inode, so a client asking for both gets one copy. Keep it a symlink —
   a future copy would create two instances (still harmless, but any future
   in-shim cache would split).
8. **Keep `--no-undefined` + libc-only `DT_NEEDED`.** It is what turns an
   accidental `libwayland-client`/GL dependency into a build failure instead of
   a half-working client.
9. **Client count vs host cost.** Each client gets its own softpipe context; on
   TCG (4 vCPU) the per-client frame cadence should be measured for each new
   unit added to point 6 before the count grows, otherwise "slower UI" will be
   mistaken for a rendering bug.
10. **Verify lazily, not by absence.** The diag lane sends the clients'
    `LD_DEBUG=bindings` to per-pid `/tmp/nac/gal-diag-ld.*` files that the run
    dir does not collect, and Qt/HMI output goes through DLT, so today a
    missing lazy symbol would be invisible. Add `LD_BIND_NOW=1` to the diag
    drop-in (cheap, diag-only) so an unresolved symbol aborts loudly at start,
    and copy those `/tmp/nac/gal-diag-ld.*` files into the run dir.

## 4. Console scan — `/tmp/w62-p0-mesa-diag-slot4/console.log` (read-only)

- **No runtime warning or error from Mesa, EGL, GLES, softpipe, GALLIUM,
  `wl_shm`, `libNacWaylandEgl` or the loader** anywhere in the 179 756-byte
  console: case-insensitive counts are `symbol lookup` 0, `undefined symbol` 0,
  `dlopen` 0, `libEGL` 0, `qwayland` 0, `wl_shm` 0, `GLES` 0, and every one of
  the `mesa|EGL|softpipe|GALLIUM` hits is a launcher/staging/witness marker row
  (`NAC_WAYLAND_EGL_BUILD`, `NAC_GAL_SHIM_CPIO`, the `zz-mesa-wayland.conf`
  staging rows, `NAC_GAL_BIND mesa_client=…`, the HMI unit `Environment` and
  `environ_preload` rows). That is true for the compositor and for all three
  HMI clients.
- The only display-shaped stderr artifacts are **7** `MXCFB_WAIT_FOR_VSYNC:
  Timer expired` lines, each paired with a kernel
  `mxsfb 2400000.lcdif: mxs wait for vsync timeout`. Slot 3 shows the same 7
  kernel lines and **0** userspace echoes — the difference is stderr mirroring,
  not behaviour, so these counts are not a repaint-rate measurement.
- `bluetooth.service` enters failed state 7x in both runs; it is in the
  witness's `KNOWN_FAILED_UNITS`, so "0 failed units" means "0 unexpected", not
  "nothing failed".
- Witness quirk worth a fix: `NAC_FULLOS_HMI_UNIT dropin_present=0` while
  `dropin_paths` lists `zz-mesa-wayland.conf` and `zz-nac-gal-diag.conf`; the
  `Environment` row proves the drop-in was applied, so the check is wrong, not
  the staging.
- Coverage limits: `LD_DEBUG` on the serial covers only pid 2194
  (`wayland-viv-compositor`) and small helpers (`/bin/sh`, `ls`, `chown`,
  `chmod`, `pidof`, `poll-for-path`); the three HMI clients' traces go to the
  uncollected `/tmp/nac` files (see §3.10). No `UISM Surf` / `zones.uifwk`
  records exist in these consoles, so per-client surface registration cannot be
  read from them either.

## 5. What this audit does not claim

It does not claim the three clients each present a surface, that the centre
carousel renders, or that input is delivered. The frames in the evidence are
byte-identical across pre/control/post windows, i.e. one static composite of
the left/right sidebars; centre UI and click causality stay open, and the
witness keeps `pass=false` for exactly that reason.
