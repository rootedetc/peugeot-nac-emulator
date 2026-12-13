# W63 — Wayland touch/pointer input: why `usb-tablet` clicked nothing, and the seat-bound fix

- Date: 2026-12-13 · Lane: `rootedetc/w63-wayland-input` (W63-J)
- Method: **offline static RE** of the shipped 44.07.33.32 rootfs
  (ELF parsing + `objdump`-free ARM disassembly via `tools/armdis.py`) plus
  re-analysis of the committed/W62 runtime artifacts already on this host
  (`/tmp/w62-p0-mesa-slot3/`, `/tmp/w62-p0-mesa-diag-slot4/`). **No QEMU was
  run in this lane.**
- Honesty invariants: `vehicle_tested=false` · `installable=false` ·
  `installability_verified=false`. No firmware byte was written or edited; the
  fix is a RAM-only guest overlay.

## 1. Artifacts and SHA-256 (verified with `shasum -a 256`)

Base: `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/`.

| File (relative to base) | Size | SHA-256 |
|---|---:|---|
| `usr/bin/winston` (= `wayland-viv-compositor`) | 123,384 | `8aa49a085fd17a0d8fddc2f704ddf45a15df0d24e930a932d0b47d75f682eb27` |
| `usr/lib/libwayland-client.so.0.3.0` (Continental `WL_SEAT_FILTER` patch) | — | `a4cfc445da2fd0b6c0b1c13aac88dd1ab3558d64277fa08231b3703a005959d0` |
| `etc/wayland/compositor.conf` | 1,791 | `aa5e6e8c6e1b15c97c0e9d973ef0cebebf27fa603a735d67a657a5425c1d0690` |
| `usr/lib/udev/rules.d/60-persistent-touchscreen.rules` | — | input role symlinks (`input/localgestures0`, …) |
| `lib/modules/3.10.53…-rt56/kernel/oip/lvds_ts.ko` | 223,067 | `747bfa14d4cbb9e769d9201b2e92e3e2cb5fa14631a2584430219d393580bd13` |
| `etc/systemd/system.conf` (`DefaultEnvironment=… WL_SEAT_FILTER=1`) | — | every stock service inherits it |
| `usr/lib/systemd/systemd-udevd` | — | rule dirs `/etc/udev/rules.d`, `/run/udev/rules.d`, `/usr/lib/udev/rules.d` |
| `usr/bin/udevadm` | — | `control --reload`, `trigger --subsystem-match`, `settle` |

Runtime artifacts re-read (not re-produced here): `/tmp/w62-p0-mesa-slot3/`
(rendering `p0-genuine-compositing`, `input causal=false`,
`post_click_min_px=0`) and `/tmp/w62-p0-mesa-diag-slot4/console.log` (the
`seat #2 not in filter, ignoring` / `ignore-evdev: … /dev/input/keys0` lines).

## 2. The stock input path, proven from the shipped bytes

```
LVDS panel (real HW)
  └─ lvds_ts.ko  (strings: "description=LVDS Touch Screen Driver",
                  "Continental Local Gestures", "Continental Global Gestures",
                  "Continental Handwriting"; input_mt_init_slots /
                  input_mt_report_slot_state / input_mt_sync_frame)
       └─ /dev/input/eventN  ×3 virtual input devices   (MT touchscreens)
            └─ udev /usr/lib/udev/rules.d/60-persistent-touchscreen.rules
                 KERNEL=="event*", ATTRS{name}=="Continental Local Gestures",
                 SYMLINK+="input/localgestures0"      (+ globalgestures0,
                                                        handwriting0, keys0)
                 └─ winston (wayland-viv-compositor), devices only from
                    /etc/wayland/compositor.conf:
                      input[1] = /dev/input/localgestures0     → seat #1 (A)
                      input[2] = /dev/input/handwriting0       → seat #2 (B)
                      ignore-evdev = /dev/input/globalgestures0, /dev/input/keys0
                      plugin = ivi, viv-output, xkb, screenshooter, notify
                    └─ one wl_seat global per input group (version 3)
                         └─ libwayland-client Honour: honours WL_SEAT_FILTER
                              └─ Qt5 HMIInternalApplication (-platform wayland)
```

Key facts, each with the exact binary site:

1. **There is no hotplug path.** `compositor.conf` says
   `# MRNEVSgp#37955: udev plugin removed`; the plugin file
   `libwlxs-udev.so` still ships ("plugin for scanning and monitoring input
   devices with libudev", `ID_INPUT`, `ignoring input device %s`) but it is
   **not in the `plugin =` list**, so it is never `dlopen`ed. `libwlxs-tsdev.so`
   ("plugin for processing touchscreen devices with tslib", `tsdev = …`) is not
   in the list either, so the commented-out `# tsdev = /dev/input/event0` in the
   shipped config is inert. **Input devices therefore come only from the
   `input[N]` config keys.**
2. `input[N]` parsing: winston builds the key `input['1']` … `input['9']`
   (template at winston+0x01f6e8, digit written at buffer offset 6; loop
   counter `0x31..0x3b` at winston+0x00f94c..0x00f9a0), reads the value with
   `wlxs_config_get_string` and calls `wlxs_compositor_get_input_group` +
   `wlxs_compositor_add_ev_device` (winston+0x00fa10/0x00fa20). The second,
   callback-shaped handler at winston+0x00eb90 parses `input[<name>]` with
   `sscanf(…, "input[%m[^]]]", …)` (format string at winston+0x0202b8) and
   rejects anything else with `invalid input config: %s = %s`
   (winston+0x0202c8). **One device path per seat** — there is no list syntax.
3. `wlxs_compositor_get_input_group` (winston+0x00e784) creates a group on
   demand and `wlxs_input_group_init` (winston+0x0138d8) calls
   `wl_global_create(display, wl_seat_interface, 3, group, bind)`
   (winston+0x00e878) — **one `wl_seat` per input group, created in config
   order**. So `input[1]` is seat #1 and `input[2]` is seat #2. A seat exists
   even when its device is absent: that is why the slot-3/4 consoles advertise
   two seats while no device was ever added.
4. `ignore-evdev` (`wlxs_compositor_ignore_ev_device`, winston+0x00ec20) only
   builds a deny list by `stat()`-ing the listed paths — hence
   `ignore-evdev: Could not determine device number of /dev/input/keys0: No such
   file or directory` (winston+0x0202f0). The key exists because the "Continental Keys"
   device is absent on this unit; it is a **warning, not the input fault**.
5. **`seat #2 not in filter, ignoring` is client-side, not compositor-side.**
   The string lives in the shipped `usr/lib/libwayland-client.so.0.3.0`
   (file 0x87d4, VA 0x360f87d4) next to `WL_SEAT_FILTER` (file 0x87b8,
   VA 0x360f87b8): Continental patched the registry handler to bind only the
   seats listed in `WL_SEAT_FILTER`. `/etc/systemd/system.conf` sets
   `DefaultEnvironment=… WL_SEAT_FILTER=1`, so **every** stock service (hence
   the Qt HMI client) binds **seat #1 only**; the message is the honest refusal
   of seat #2 (seatB / handwriting). `/etc/default/oip-pi-dipo-service`
   documents the same contract from the vendor side
   (`WL_SEAT_FILTER=1` → only seatA visible, `=2` → seatB, `=1,2` → both).
6. The shipped UI reacts to **mouse**: `BaseButton` (libUiKit,
   `decomp/uikit_declarative.c`) is a `QQuickItem` subclass with
   `mousePressEvent` (decomp at `00033f20`) / `mouseReleaseEvent`
   (`00034510`) and `QQuickItem::setAcceptedMouseButtons(this, 3)`
   (`decomp/uikit_declarative.c:2968`, accepted buttons Left|Right);
   the carousel tile is `BaseButton` derived (`ButtonCarousel_DS.qml`), and 45
   shipped QML files use `MouseArea`. Qt Quick's touch→mouse synthesis covers
   the touch side, so **either** `wl_touch` (panel path) **or** `wl_pointer`
   (pointer device) can activate the stock UI. A pointer device is therefore a
   legitimate seat-1 role, not a downgrade.
7. Direct evdev readers in the HMI app exist but are unrelated to UI tapping:
   `MTDevReader(this, "/dev/input/globalgestures0")` +
   `sgnMultiFingerTap` (HMIInternalApplication.c:13395/13396) and
   `CStandByMode`'s `MTDevReader(this, "/dev/input/localgestures0")` with
   `hasExclusiveAccess()` (HMIInternalApplication.c:30388). They explain why the
   gesture devices must keep their shipped names and why they must not be
   hijacked by an alias.

## 3. Why the QEMU `usb-tablet` (`input3`) produced 0 click effect

Three independent, all-verified reasons — any one of them alone yields
`post_click_min_px = 0`:

| # | Cause | Evidence |
|---|---|---|
| 1 | **The compositor never opened it.** winston's only input source is `compositor.conf`, which names `/dev/input/localgestures0` and `handwriting0`. `/dev/input/event3` is in no `input[N]` key, the udev input plugin is not loaded and the tsdev plugin is not loaded. No device → no `wl_pointer`/`wl_touch` on any seat. | compositor.conf (`plugin =` list, `input[1..2]`), winston+0x00f900–0x00fa34, `libwlxs-udev.so`/`libwlxs-tsdev.so` not in the plugin list |
| 2 | **Even a seat-bound device must be seat #1.** Stock clients bind seat #1 only (`WL_SEAT_FILTER=1`); seat #2 is refused with the observed log line. So a device in group `input[2]` would be equally inert. | `/etc/systemd/system.conf`, libwayland-client 0x360f87b8/d4, slot-4 console |
| 3 | **The QMP click target is empty black field.** In both stock frames the rendered content occupies columns **0–251** and **1665–1919** only; (960,360) samples `(0,0,0)`. The centre UI/carousel is not composited in these runs (sidebars only), so there is nothing under the pointer to activate even if events arrived. | `pre-1.png` of slot 3 and slot 4 (column-run analysis, reproducible with `click_target_evidence`) |

Note on the gesture devices: under QEMU `lvds_ts.ko` does register the three
Continental input devices (`input: Continental Local Gestures as
/devices/virtual/input/input0`, …), so `/dev/input/localgestures0` exists and
winston's seat #1 device opens fine — it simply never carries an event, because
no LVDS touch data reaches the driver.

### QMP/coordinate audit (`tools/native_p0_witness.py`)

- `to_abs(px, extent) = round(px * 0x7FFF / (extent - 1))` is the correct
  usb-tablet mapping (QEMU's HID descriptor reports ABS_X/ABS_Y logical range
  0..0x7FFF): `to_abs(960,1920)=0x4008`, `to_abs(1919,1920)=0x7FFF`,
  `to_abs(360,720)=16406`. Round-trip `abs_to_px` returns the original pixel
  within ±1. **The scaling was never the problem.**
- `x=960, y=360` is *not* an interactive target in either stock frame (reason 3
  above). The witness now records the sampled pixel instead of assuming, and
  `--click-x/--click-y` remain the override.

## 4. The virtualization-boundary fix (implemented, RAM-only)

Boundary chosen: **the emulated HID device takes the seat-1 role the LVDS panel
proxy has on real hardware**, handed to the shipped compositor through its own
designed configuration surface. No host-side event injection, no shipped byte
edited, no firmware/NAND/eMMC/SWL write, nothing persisted (QEMU `snapshot=on`
plus tmpfs only — the stock rootfs is never written).

New files (`emulator-rt/guest/stock-overlay/gal-shim/`):

| File | Packed as | What it does |
|---|---|---|
| `nac-input-tablet.rules` | `nac-full/scripts/nac-input-tablet.rules` → `/run/nac-full/…` | udev rule mirroring the shipped persistent-touchscreen idiom: `ACTION=="add\|change", SUBSYSTEM=="input", KERNEL=="event*", ATTRS{name}=="QEMU USB Tablet", ENV{ID_INPUT}="1", ENV{ID_INPUT_MOUSE}="1", SYMLINK+="input/nac-tablet0"` — a **stable role node**, no fixed `eventN` index (the index is LVDS-dependent: `input3` with the gesture devices, `input0` without) |
| `nac-input-seat.sh` | `nac-full/scripts/nac-input-seat.sh` → `/run/nac-full/nac-input-seat.sh` (0755) | installs that rule into **`/run/udev/rules.d/`** (one of systemd-udevd's three rule dirs, tmpfs), `udevadm control --reload`, `udevadm trigger --subsystem-match=input`, `udevadm settle`; resolves the node (udev role node → sysfs `name` scan fallback → tmpfs symlink); generates `/run/nac-input/compositor.conf` = the **shipped** `compositor.conf` with only its `input[<seat>]` line(s) pointed at the role node (seat 1 by default, `NAC_INPUT_SEATS=1,2` is the documented hedge); **fails open** to a byte-identical copy if anything is unavailable; prints `NAC_INPUT_SEAT*` markers |
| `wayland-input.conf` | `nac-full/run/systemd/system/wayland.service.d/zz-nac-input.conf` | `Environment=WL_COMPOSITOR_CONFIG=/run/nac-input/compositor.conf` + `ExecStartPre=/bin/sh /run/nac-full/nac-input-seat.sh`. `WL_COMPOSITOR_CONFIG` is winston's own knob: `getenv` at winston+0x00cb58, default `/etc/wayland/compositor.conf` at winston+0x00ce58. The shipped `wayland.service.d/wayland-patch.conf` (`w`) sorts before `zz-nac-input.conf`, and both run before `ExecStart` |

Launcher: `run-native-qemu.sh` gains `NAC_STOCK_INPUT` (strict `0|1`,
`--stock-os` only, **opt-in, default `0`** — the verified gal-shim rendering
lane stays byte-identical until this lane has runtime evidence of its own, and
the launcher prints `NAC_STOCK_INPUT off=1 hint=…` when the shim lane runs
without it). When set to `1` it appends a **third** cpio after the packed
overlay and the gal cpio — later initramfs members win, and
`stage.sh` already copies `/nac-full/scripts/*` → `/run/nac-full/` (0755 for
`*.sh`) and merges `/nac-full/run/systemd/system/**` into the RAM unit tree.

**`gal.cpio.gz` packing hook: none required.** The launcher packs these three
files itself, exactly like the earlier `native.cpio.gz`, so
`tools/build_gal_shim_overlay.py` stays untouched. If the orchestrator prefers
to fold them into `gal.cpio.gz` later, the exact source → destination mapping is:

```
emulator-rt/guest/stock-overlay/gal-shim/nac-input-seat.sh
    → nac-full/scripts/nac-input-seat.sh                (mode 0755)
emulator-rt/guest/stock-overlay/gal-shim/nac-input-tablet.rules
    → nac-full/scripts/nac-input-tablet.rules           (mode 0644)
emulator-rt/guest/stock-overlay/gal-shim/wayland-input.conf
    → nac-full/run/systemd/system/wayland.service.d/zz-nac-input.conf (0644)
```

Expected console evidence of a healthy fix (per run):

```
NAC_INPUT_SEAT rules=installed path=/run/udev/rules.d/61-nac-input-tablet.rules
NAC_INPUT_SEAT node=/dev/input/nac-tablet0 source=udev
NAC_INPUT_SEAT seat=1 device=/dev/input/nac-tablet0 state=bound
NAC_INPUT_SEAT config=/run/nac-input/compositor.conf plugin=ok
NAC_INPUT_SEAT_LINE 30:input[1] = /dev/input/nac-tablet0
```

## 5. Witness changes (`tools/native_p0_witness.py`)

Nothing about the pass rule changed: **rendering `p0-genuine-compositing` AND
input `causal` AND verified cleanup**. What changed is that a zero delta can no
longer be reported without its cause:

- `click_target` — the sampled pixel under the click target from the first
  baseline frame (`on_content` true/false).
- `pointer_probe` — an **abs-move only** (no button) to (96,96) sampled against
  the same baseline. This is the direct discriminator between "the compositor
  never owned the device" and "the device is delivered but the shipped client
  did not react"; it also exercises the absolute-range mapping at two positions.
  It is evidence only, never a pass.
- `input.path_evidence` — `NAC_INPUT_SEAT*` markers + the client-side
  `seat #N not in filter, ignoring` lines + the compositor's `ignore-evdev:`
  warnings, parsed by `parse_input_path`.
- `input.reason` — explicit on every no-claim: `tablet-not-kernel-bound`,
  `click target sampled black/empty…`, `seat-binding evidence absent…`,
  `tablet is not a device of the client-visible seat`, or
  `seat-bound but no scanout change: no wl_pointer/wl_touch reaction…`.
- `click.rationale` no longer asserts `/dev/input/event0` (index is
  LVDS-dependent); it records the absolute values and points at
  `delivery_evidence.tablet_device_index`.

## 6. Offline test results

`python3 -m unittest tools.test_native_p0_witness -v` → **100 tests, OK** (65
pre-existing + 35 new W63 tests added to the same file). It executes the real guest helper against a throwaway tree and pins:
seat-1 binding with the shipped config as input, seat 2 left alone, the shipped
file untouched, the udev rule installed into the (tmpfs) rule dir, verbatim
fail-open when the tablet is missing, the `NAC_INPUT_SEATS` hedge, bad seat
tokens ignored, `input[1]` appended when absent, fallback when `fb =`/`plugin =`
are missing, write targets confined to `/run`/`/dev/console`, the rule/drop-in
shapes, the abs-roundtrip, the click/pointer event batches, the target-pixel
probe, the console path parse (against the verbatim slot-4 lines) and the
verdict/reason ladder; plus launcher wiring (`sh -n`, strict flag values,
`--stock-os` only, default = gal-shim lane, exactly three named members appended
after the packed overlay).

Regression: `python3 -m unittest tests.test_native_gal_shim -v` → **42 tests,
OK** (unchanged lane assembly, mask handling and display watch), including the
`--prepare-only` end-to-end assemblies. A manual
`NAC_ASSETS=… NAC_STOCK_GAL_SHIM=1 sh run-native-qemu.sh --stock-os
--prepare-only` round confirms the three members inside the produced archive
(`NAC_STOCK_INPUT_MEMBER …`) and the 49 MB `boot.img`.

## 7. Unknowns / the next discriminating run

1. **Caps → capability mapping (the one runtime unknown).** winston's evdev add
   path reads `EVIOCGNAME(0x81004506)`, `EVIOCGBIT(0, 0x20) = 0x80204520`,
   `EVIOCGBIT(EV_KEY, …) = 0x80614521` and `EVIOCGABS(ABS_X) = 0x80184540`
   (winston+0x123a4…0x12500) and calls `mtdev_open` only for MT devices
   (winston+0x125c8, then `mtdev_get_abs_minimum(53/54)` = ABS_MT_POSITION_X/Y).
   The pointer path (`pointer.c`, `pointer: %f, %f`) exists but the exact
   `caps` bit that selects pointer-vs-touch was not fully decoded. If the
   shipped code refuses a non-MT device in an `input[N]` seat, the next lever is
   a QEMU **multitouch** device model rather than `usb-tablet` — this is the
   first thing to check in the next gated run.
2. **Seat numbering** is inferred from `wl_global_create` ordering inside
   `wlxs_input_group_init` (one global per group, groups created in the ascending
   `input[1..9]` enumerator order) plus the vendor's own `WL_SEAT_FILTER=1 →
   seatA` documentation. `NAC_INPUT_SEATS=1,2` covers the reversed-ordering
   case in one run.
3. **Winston's ABS→pixel mapping**: `pointer: %f, %f` implies it normalises via
   the device's own absinfo; if it hardcodes a range instead, the cursor would
   land off-target. `pointer_probe` + a click on a rendered sidebar target would
   show exactly that.
4. Nothing here is a delivery claim. `input.causal` still requires a scanout
   change beyond the no-click animation floor. The next gated run is:

   ```
   NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> \
   NAC_STOCK_GAL_SHIM=1 NAC_STOCK_INPUT=1 sh tools/qemu_gate.sh \
       python3 tools/native_p0_witness.py --out evidence/p0-input-w63-slot<n> \
           --click-x 120 --click-y 150
   ```

   `--click-x/--click-y` should name a rendered target (the left sidebar band
   at x 0-251 / y 86-201 is lit; (960,360) is black), not the empty centre; the
   run's `click_target`, `pointer_probe` and `input.path_evidence` blocks then
   say whether the pointer reached winston.

`vehicle_tested=false` · `installable=false` · `installability_verified=false` ·
offline static analysis + offline tests, 0 QEMU runs in this lane.
