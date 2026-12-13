# W64 — Winston evdev capability classification, Qt5 touch/pointer handling, and the multitouch fix

- Date: 2026-12-13 · Lane: `rootedetc/w64-input-caps` (W64-O)
- Method: **offline static RE** of the shipped 44.07.33.32 rootfs
  (Ghidra 12.2 headless on the shipped ELFs, plus `tools/armdis.py` for
  spot checks) and **offline execution** of the delivered guest helper
  (host build, replay mode) and its shell scripts.
  **No QEMU was run in this lane.**
- Honesty invariants: `vehicle_tested=false` · `installable=false` ·
  `installability_verified=false`. No firmware/NAND/eMMC/SWL byte was written
  or edited; the fix is RAM-only guest tooling for the QEMU lane.
- Closes the one static unknown W63 left open
  (`notes/re/w63-wayland-input-2026-12-13.md` §7.1: "the exact `caps` bit that
  selects pointer-vs-touch was not fully decoded") and answers whether Qt5
  needs `wl_touch` or `wl_pointer`.
- Reproduce the decompilation: `tools/DecompileAt.java` (new here) with the
  `ghidra_decomp.sh` environment —
  `analyzeHeadless <proj> <name> -import <elf> -scriptPath <repo>/tools
   -postScript DecompileAt.java <out.c> <hex-va> …`

## 1. Artifacts and SHA-256 (`shasum -a 256`, read-only)

Base: `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/` (firmware
itself is gitignored; `FIRMWARE.md` records the public source).

| File (relative to base) | Size | SHA-256 |
|---|---:|---|
| `usr/bin/winston` (= `wayland-viv-compositor`) | 123,384 | `8aa49a085fd17a0d8fddc2f704ddf45a15df0d24e930a932d0b47d75f682eb27` |
| `usr/lib/libmtdev.so.1` (→ `libmtdev.so.1.0.0`) | 18,004 | `c459fab1e1ebddc40f8f2d95c0a1e4aa34095920ad903e4d94c429223f29187f` |
| `usr/lib/libQt5WaylandClient.so.5.5.0` | 709,252 | `caebb80b29fb857e52d363c9369e25ae3a5fe6d6a864bf5889356b3bd1990d1e` |
| `usr/lib/libQt5Quick.so.5.5.0` | 4,005,752 | `dddf8c6fdab816f23b1d139964aa7071d698d80369d8dcc2db7a74faca5753a5` |
| `lib/modules/3.10.53…-rt56/kernel/drivers/input/misc/uinput.ko` | 15,427 | `f73fd0cabaf2dbe473d0366d9b046d10dd35fad4080856134b18ae39f67d98d8` |
| `etc/wayland/compositor.conf` | 1,791 | `aa5e6e8c6e1b15c97c0e9d973ef0cebebf27fa603a735d67a657a5425c1d0690` |

Kernel configuration the emulator ships with the stock `zImage`:
`firmware/w4-44.07.33.32/emulator/images/kernel.config` (3,400 lines),
SHA-256 `095b8feeb7d84e8bacffbe8b289e09536c2e562357c14deea600f97b5bbc2d23`.

All VAs below are **file VAs of the shipped ELF** (winston is a PIE with
`PT_LOAD` at `0x8000`, so these are the addresses in the file's own address
space, i.e. `winston+0x…` as W63 wrote them).

## 2. The answer in one table

| Question | Proven answer |
|---|---|
| Does Winston open and accept QEMU's `usb-tablet` (`EV_ABS` `ABS_X/ABS_Y` + `EV_KEY` `BTN_LEFT/RIGHT/MIDDLE`, no `BTN_TOUCH`, no `ABS_MT_*`)? | **Yes.** Open + `EVIOCGNAME`/`EVIOCGBIT(0)` succeed, `mtdev_open` succeeds, the device is added with **`caps 0x4`**. |
| Pointer or touch? | **Touch only** (`WL_SEAT_CAPABILITY_TOUCH = 4`). Winston sets the pointer capability **only** for `EV_REL`. There is no code path from `EV_ABS` to `wl_pointer`. |
| Does it ever deliver a `wl_touch` event for it? | **No.** The TOUCH branch of the read callback consumes only `ABS_MT_SLOT`/`ABS_MT_POSITION_X`/`ABS_MT_POSITION_Y`/`ABS_MT_TRACKING_ID`; `ABS_X`/`ABS_Y`/`BTN_LEFT` are dropped there. ⇒ `post_click_min_px = 0`, exactly the W63 observation. |
| Is `mtdev`/`BTN_TOUCH`/MT-protocol A or B required? | Protocol **B** (`ABS_MT_SLOT` + `ABS_MT_TRACKING_ID` + `ABS_MT_POSITION_X/Y`) works directly. A legacy single-touch `ABS_X/ABS_Y` device is converted only if it also reports **`BTN_TOUCH` (0x14a)** or protocol-A `SYN_MT_REPORT` — the tablet reports neither. |
| Does the shipped Qt5 HMI need `wl_touch` or `wl_pointer`? | It creates **both** independently from `wl_seat::capabilities`. With the capability set Winston produces for this device (`TOUCH` only) it binds `wl_touch` and Qt Quick's `translateTouchToMouse` turns the touch point into the mouse press the shipped `BaseButton` expects. |
| Is a QEMU HID touchscreen model the cleanest fix? | **No** — the shipped kernel has `# CONFIG_HID_MULTITOUCH is not set` (kernel.config:2349), so a USB HID digitizer would land in `hid-generic` and never expose `ABS_MT_*` to the kernel. `CONFIG_INPUT_UINPUT=m` (line 1455) with `uinput.ko` in the rootfs is the only input-boundary device model this kernel supports. |

## 3. Winston: device open + capability classification

**`FUN_000123a4` @ `winston+0x123a4`, size 980** — the evdev add path called
from `wlxs_compositor_add_ev_device` (`winston+0xeabc`) for every
`input[N] = <path>` config value. Decompiled body (original variable names are
Ghidra's; comments are the decoded ioctl numbers):

```c
fstat(fd, &st);                                     /* -> dev->rdev (+0x10/+0x14) */
ioctl(fd, 0x81004506, name[256]);                   /* EVIOCGNAME(256)          */
ioctl(fd, 0x80204520, &caps);                       /* EVIOCGBIT(0, 0x20) = 256 EV-type bits */
v     = caps & 0xff;                                /* EV_SYN..EV_SND (bits 0..7) */
absb  = (int)v >> 3;                                /* bit0 == EV_ABS (type 3)   */

if (absb & 1) {                                     /* ---- EV_ABS present ---- */
    ioctl(fd, 0x80184540, &absinfo);                /* EVIOCGABS(ABS_X = 0)     */
    dev->x_min = absinfo.minimum;  dev->x_max = absinfo.maximum;   /* +0x28/+0x30 */
    ioctl(fd, 0x80184541, &absinfo);                /* EVIOCGABS(ABS_Y = 1)     */
    dev->y_min = absinfo.minimum;  dev->y_max = absinfo.maximum;   /* +0x2c/+0x34 */
    v = caps & 0xff; absb = (int)v >> 3;
}
if ((v >> 2) & 1)                                   /* EV_REL (type 2)          */
    dev->caps |= 1;                                 /* WL_SEAT_CAPABILITY_POINTER */
if (v & 2) {                                        /* EV_KEY (type 1)          */
    if ((((int)v >> 2) | absb) & 1) {               /*   with EV_REL or EV_ABS  */
        ioctl(fd, 0x80614521, keybits);             /*   EVIOCGBIT(EV_KEY, 0x100) */
        for (i = 0; i < 0x100; i++)                 /*   any bit in keys 0..255 */
            if (test_bit(i, keybits)) { dev->caps |= 2; break; }
    } else {
        dev->caps |= 2;                             /* keys only -> KEYBOARD    */
    }
}
if (absb & 1) {                                     /* ---- EV_ABS again ------ */
    mt = calloc(1, 0x1fc);  dev->mtdev = mt;        /* +0x5c                    */
    if (mt && mtdev_open(mt, fd, mt) == 0) {
        for (slot = 0; slot < 10; slot++)           /* mt+0x160, stride 0x10    */
            slot_state(slot) = 0xffffffff;          /* "free"                   */
        dev->x_min = mtdev_get_abs_minimum(mt, 0x35);   /* ABS_MT_POSITION_X    */
        dev->x_max = mtdev_get_abs_maximum(mt, 0x35);
        dev->y_min = mtdev_get_abs_minimum(mt, 0x36);   /* ABS_MT_POSITION_Y    */
        dev->y_max = mtdev_get_abs_maximum(mt, 0x36);
        log(2, "Set up device %s for multi touch", dev->path);
        dev->caps |= 4;                             /* WL_SEAT_CAPABILITY_TOUCH */
    } else {
        log(0, "Failed to setup multi touch device: %i");
        free(mt); dev->mtdev = NULL;                /* no caps bit at all      */
    }
}
wlxs_input_group_add(dev->group, dev);              /* -> FUN_00013598          */
wl_event_loop_add_fd(loop, fd, 1, FUN_00011e38, dev);
log(2, "evdev %s (%i:%i) added with caps 0x%x", dev->path, major, minor, dev->caps);
```

Bitmask summary, with the exact source-site expression:

| Winston `dev->caps` bit | Value | Condition in `FUN_000123a4` | String site |
|---|---:|---|---|
| pointer | `0x1` | `(evbits >> 2) & 1` ⇒ **`EV_REL` (2)** present | `evdev %s (%i:%i) added with caps 0x%x` @ `0x20ce0` |
| keyboard | `0x2` | `evbits & 2` (**`EV_KEY`**) and (no REL/ABS ⇒ set, else any of key bits `0..0xff` set) | `EVIOCGBIT(EV_KEY) (%s): %m` @ `0x20c78` |
| touch | `0x4` | `((int)((evbits & 0xff)) >> 3) & 1` (**`EV_ABS`**) **and** `mtdev_open() == 0` | `Set up device %s for multi touch` @ `0x20c94`, `Failed to setup multi touch device: %i` @ `0x20cb8` |
| abs ranges | — | `EVIOCGABS(0)` = `0x80184540`, `EVIOCGABS(1)` = `0x80184541`, then `ABS_MT_POSITION_X/Y` minima/maxima from mtdev | `EVIOCGABS(%i): %m` @ `0x20c64` |

Two consequences that matter beyond this device:

1. **`BTN_LEFT/ RIGHT/ MIDDLE` cannot make a device a keyboard.** They are
   `0x110..0x112`; the key-bit scan only covers bits `0..0xff`
   (`EVIOCGBIT(EV_KEY, 0x100)`).
2. **A relative mouse cannot be a touchscreen and an absolute device cannot be
   a pointer.** The classification is a pure function of `EVIOCGBIT(0)`, in
   that order, with no "both" case: an `EV_ABS` device never gets bit 1, so
   `usb-tablet`-shaped devices are structurally TOUCH.

### 3.1 The seat capability event (why the client sees `TOUCH` only)

**`FUN_00012d48` @ `winston+0x12d48`** aggregates `caps` over the group's
devices (OR). **`FUN_00013598` @ `winston+0x13598`, size 692** turns the
aggregate into Wayland objects and events:

```c
caps = aggregate(group);                            /* FUN_00012d48             */
if (caps & 1) { if (!group->pointer)  group->pointer  = create_pointer();  }   /* FUN_0001589c */
else          { if (group->pointer)   destroy_pointer(); }                      /* FUN_00015860 */
if (caps & 2) { if (!group->keyboard) group->keyboard = create_keyboard(); }    /* FUN_00015e90 */
else          { if (group->keyboard)  destroy_keyboard(); }                     /* FUN_00015edc */
if (caps & 4) { if (!group->touch)    group->touch    = create_touch();    }    /* FUN_000166b4 */
else          { if (group->touch)     destroy_touch(); }                        /* FUN_000166ec */
log(2, "updated caps %p: 0x%x (change: 0x%x)", group, caps, changed);           /* @0x20fd4 */
wl_resource_post_event(seat_resource, 0 /* wl_seat::capabilities */, caps);
```

`wl_seat_interface` is created at version 3 in `wlxs_input_group_init`
(`winston+0x138d8`) — W63 already proved the seat ordering (`input[1]` → seat 1).

## 4. Winston: the event read/dispatch callback

**`FUN_00011e38` @ `winston+0x11e38`, size 1364** — registered as the
`wl_event_loop` fd callback (`wl_event_loop_add_fd(loop, fd, 1, &FUN_00011e38,
dev)`), i.e. signature `(int fd, uint32_t mask, void *data)`. Its two branches
are the whole input story:

```c
if (dev->mtdev /* +0x5c */ != NULL) {                       /* ---- TOUCH ---- */
    while (mtdev_get(dev->mtdev, dev->fd, &ev, 1) > 0) {
        switch (ev.type) {
        case EV_SYN:                                        /* 0 */
            if (ev.code == SYN_REPORT) {                    /* 0 */
                for (slot = 0; slot < 10; slot++) queue_slot(dev, slot, ts);  /* FUN_00011a50 */
                wlxs_input_group_notify_touch_frame(group);
            }
            break;
        case EV_ABS:                                        /* 3 */
            switch (ev.code) {
            case 0x2f: /* ABS_MT_SLOT        */ dev->cur_slot = ev.value;      /*  < 10, else
                                            "slot %i exceeds limit of #%i, u can't touch this" @0x20bdc */
            case 0x35: /* ABS_MT_POSITION_X  */ slot->x = ev.value; slot->state |= 1;   /* "mt x: %i" */
            case 0x36: /* ABS_MT_POSITION_Y  */ slot->y = ev.value; slot->state |= 1;   /* "mt y: %i" */
            case 0x39: /* ABS_MT_TRACKING_ID */ if (id changed) { queue_slot(...); }
                                                slot->id = ev.value; slot->state |= 2;
            default:   /* ABS_X (0), ABS_Y (1), everything else: DROPPED */
            }
            break;
        /* NO EV_KEY case at all: BTN_LEFT/BTN_TOUCH are dropped in this branch */
        }
    }
} else {                                                   /* ---- no mtdev -- */
    read(fd, ev, 16);                                       /* one input_event */
    case EV_ABS: ABS_X -> pending_x  = value - dev->last_x;  ABS_Y -> pending_y = …;
    case EV_REL: REL_X -> pending_x += value;  REL_Y -> pending_y += value;
                 REL_WHEEL/REL_HWHEEL -> wlxs_input_group_notify_axis();
    case EV_KEY: if (pending_x || pending_y) notify_motion();
                 BTN_MOUSE.. -> wlxs_input_group_notify_button(group, ts, code, value);
                 other keys   -> wlxs_input_group_notify_key(group, ts, code, value);
}
```

So the **only** thing that can turn an absolute-position device into events is
the MT slot machine on the left. For QEMU's `usb-tablet`:

* `dev->mtdev != NULL` (see §5), so the right-hand branch is unreachable;
* the device reports `ABS_X`/`ABS_Y` (codes 0 and 1) and `BTN_LEFT` (`0x110`)
  — none of which the left branch handles;
* no `ABS_MT_*` axis ever changes, so `queue_slot` never has state to publish
  and `wl_touch` stays silent.

That is the complete, static explanation of
`post_click_min_px = 0` on `/tmp/w63-p0-input-fast-slot3`.

## 5. mtdev: why `mtdev_open` succeeds on a non-multitouch device

`libmtdev.so.1` (same file ships as `libmtdev.so.1.0.0`); strings/PLT confirm
`mtdev_open`, `mtdev_get`, `mtdev_get_abs_minimum/maximum` are the four entry
points winston uses.

| Function | VA | What it does (decoded) |
|---|---|---|
| `mtdev_open` | `0x36be2210` | `if (!dev || fd < 0) return -EINVAL;` then `mtdev_init(dev)` + `mtdev_configure(dev, fd)`; on failure `mtdev_close(dev)`. **No MT-capability precondition.** |
| `mtdev_init` | `0x36be208c` | `memset(dev, 0, 0x158)`; `calloc(1, 0x6640)` frame pool at `dev+0x154`; 32 slot entries `-1`. |
| `mtdev_configure` | `0x36be13c8` | `ioctl(fd, 0x80084523, absbits8)` = **`EVIOCGBIT(EV_ABS, 8)`** (64 ABS bits), then `mtdev_set_mt_event(dev, 0x2f)` = `ABS_MT_SLOT`, then the 12 MT codes `0x30..0x3b` (table `0x36be3360`); `dev->has_mt = has(0x35) && has(0x36)`; if `ABS_MT_POSITION_X/Y` are absent it maps **single-touch** `ABS_X` (0) / `ABS_Y` (1) and `ABS_PRESSURE` (0x18); then `if (dev->has_slot == 0) return 0;` else `mtdev_set_slots()`. **It returns 0 either way.** |
| `mtdev_put_event` | `0x36be20e8` | stages events; on `EV_SYN` with no `ABS_MT_SLOT` it runs the protocol-A/legacy converter `FUN_36be1828` (`0x36be1828`, 2128 B): MT codes `0x30..0x3b` and **`BTN_TOUCH` = `0x14a`** build contact state, `SYN_MT_REPORT` (code 2) ends a packet, everything else is copied through unchanged. |
| `mtdev_get` | `0x36be2468` | `poll()`/`read()` + `mtdev_put_event` + fetch up to *n* events. |

**Consequence:** for `usb-tablet` (`has_mt = 0`, `has_slot = 0`,
`BTN_TOUCH` absent) `mtdev_open` returns 0, Winston logs
`Set up device /dev/input/nac-tablet0 for multi touch` and sets `caps |= 4`.
mtdev then passes the `ABS_X`/`ABS_Y`/`BTN_LEFT` stream through *unmodified*,
and §4's dispatcher drops it. `BTN_TOUCH` is exactly the discriminator that a
legacy single-touch panel has and a QEMU tablet does not.

Also relevant: `mtdev_open` here takes `(dev, fd)` — Winston's third argument
(`mtdev_open(mt, fd, mt)`) is ignored by the shipped library, so no Continental
extension changes this.

## 6. Qt5: `wl_touch` **or** `wl_pointer` — it takes whichever the seat offers

**`QWaylandInputDevice::seat_capabilities(unsigned)` @
`libQt5WaylandClient.so.5.5.0:0x6333c`**, decompiled verbatim in structure:

```c
void QWaylandInputDevice::seat_capabilities(uint32_t caps) {
    this->caps = caps;                                     /* +0x1c               */
    if (!(caps & 2)) { if (keyboard) { delete keyboard; keyboard = 0; } }        /* WL_SEAT_CAPABILITY_KEYBOARD */
    else if (!keyboard) { keyboard = createKeyboard(this); init(wl_seat::get_keyboard()); }
    if (!(caps & 1)) { if (pointer) { delete pointer; pointer = 0; } }            /* WL_SEAT_CAPABILITY_POINTER  */
    else if (!pointer) { pointer = createPointer(this); init(wl_seat::get_pointer());
                         cursorSurface = display->createSurface(this); }
    if (!(caps & 4)) { if (touch) { delete touch; touch = 0; } return; }          /* WL_SEAT_CAPABILITY_TOUCH    */
    if (touch) return;
    touch = createTouch(this);
    init(wl_touch::get_touch());
    if (!touchDevice) {
        touchDevice = new QTouchDevice;
        touchDevice->setType(0 /* QTouchDevice::TouchScreen */);
        touchDevice->setCapabilities(1 /* QTouchDevice::Position */);
        QWindowSystemInterface::registerTouchDevice(touchDevice);
    }
}
```

* The three capabilities are handled **independently** — nothing requires a
  pointer, and no "mouse-only" fallback exists.
* For the capability word Winston produces for our device (`0x4`) Qt binds
  `wl_touch`, declares a `TouchScreen` device with the `Position` capability and
  delivers `QTouchEvent`s; `wl_pointer` is simply never created.

### 6.1 Why `wl_touch` is enough for a mouse-handler-only UI

* Shipped Qt Quick **has the touch→mouse translation**: 
  `QQuickWindowPrivate::translateTouchToMouse(QQuickItem*, QTouchEvent*)` @
  `libQt5Quick.so.5.5.0:0x36ec471c`, **2448 bytes** (next to
  `reallyDeliverTouchEvent` @ `0x36ec622c`, `deliverTouchPoints` @ `0x36ec5bec`,
  `translateTouchEvent` @ `0x36ebd95c`). The decompiled body walks the
  `QTouchEvent`'s point list, bails out when the point list is empty
  (`*(int*)(points+0xc) - *(int*)(points+8) < 1`), gates on the window's
  current touch-point id (`*(int*)(priv+0xf8) == -1` ⇒ no point is grabbed) and
  builds a mouse event from the first qualifying point. (No direct `BL` to it
  exists in `.text`: the reference is taken through a literal pool at
  `0x36ca8f48` / data word `0x37056fec`, i.e. an indirect call — stated as
  observed, not as a claimed caller.)
* The shipped UI is mouse-handler-only: in `decomp/uikit_declarative.c`
  `BaseButton::mousePressEvent` @ `0x33f20` / `mouseReleaseEvent` @ `0x34510`
  with `QQuickItem::setAcceptedMouseButtons(this, 3)` (line 2968) and **no
  `touchEvent` override / no `acceptTouchEvents` call anywhere in the file**.
* Independent cross-check: on real hardware the *only* pointer input is the
  LVDS panel, which `lvds_ts.ko` publishes as protocol-B MT touchscreens
  (`input_mt_init_slots` / `input_mt_report_slot_state` / `input_mt_sync_frame`,
  W63 §2) forwarded by Winston as `wl_touch`. The shipped carousel works on the
  car, therefore `wl_touch` alone drives `BaseButton`.

**Verdict:** Qt5 HMI does not require `wl_pointer`; `wl_touch` is the correct
and sufficient delivery path, and it is the only one Winston can produce for an
`EV_ABS` device.

## 7. The fix: a uinput multitouch touchscreen at the kernel input boundary

### 7.1 Why not a QEMU HID device

The shipped kernel cannot host a real multitouch HID device:

```
kernel.config:2349  # CONFIG_HID_MULTITOUCH is not set
kernel.config:1354  CONFIG_INPUT=m
kernel.config:1441  CONFIG_INPUT_MISC=y
kernel.config:1455  CONFIG_INPUT_UINPUT=m
kernel.config:948   CONFIG_DEVTMPFS=y
kernel.config:949   CONFIG_DEVTMPFS_MOUNT=y
```

A QEMU `usb-tablet`-style digitizer patch would enumerate through `hid-generic`
(`CONFIG_HID_GENERIC=m`, line 2315), which never exposes `ABS_MT_*` — Winston
would still classify it `EV_ABS` and the MT slot machine would still starve.
The other device-model route a QEMU patch could take, `virtio-input`, is not
built at all (`CONFIG_VIRTIO_INPUT` is absent from the config, so
`virtio_input.ko` cannot provide `ABS_MT_*` either), and it would in any case
need the events to come from the host, which this lane forbids. Building a new
QEMU device model would therefore *not* fix the click, only add an unverifiable
rebuild to the lane.
`CONFIG_INPUT_UINPUT=m` with a shipped `uinput.ko` (`modules.dep`:
`kernel/drivers/input/misc/uinput.ko: kernel/drivers/input/input-core.ko`) and
`DEVTMPFS_MOUNT=y` (so `/dev/uinput` appears by itself) is the input device
model this kernel *does* support, and it is exactly the shape the real panel
has.

### 7.2 What was implemented (all new files, RAM-only, opt-in)

| File | Role |
|---|---|
| `emulator-rt/guest-src/nac_mt_touch_bridge.c` | The bridge: reads the emulated HID pointer (`ABS_X`/`ABS_Y` + `BTN_LEFT`) and writes a **protocol-B MT touchscreen** to `/dev/uinput`: `EV_ABS` + `ABS_MT_SLOT`(0..9), `ABS_MT_TRACKING_ID`(-1..65535), `ABS_MT_POSITION_X/Y`(0..32767), `EV_KEY` + `BTN_TOUCH`, `BTN_TOOL_FINGER`, `INPUT_PROP_DIRECT`. Press ⇒ slot 0 + new tracking id + position + `BTN_TOUCH 1` + `SYN_REPORT`; drag ⇒ slot 0 + position + `SYN_REPORT`; release ⇒ slot 0 + `TRACKING_ID -1` + `BTN_TOUCH 0` + `SYN_REPORT`. `--replay <file>` prints the identical `SETUP`/`EMIT` stream instead of touching `/dev/uinput` (offline test hook). |
| `emulator-rt/guest-src/build_nac_mt_touch_bridge.sh` | ARM build (`zig cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os`, binds to the shipped `/lib/ld-linux-armhf.so.3` + `libc-2.18.so`) and an optional host build (`NAC_MT_HOST_OUT`) for the offline tests. Never writes into the tracked overlay tree by default (`emulator-rt/build/`). |
| `emulator-rt/guest/stock-overlay/gal-shim/nac-mt-touch.sh` | `wayland.service` `ExecStartPre`: installs `62-nac-mt-touch.rules` into `/run/udev/rules.d`, `udevadm control --reload`, `modprobe uinput` (wait ≤ `NAC_MT_WAIT` s for `/dev/uinput`), resolves the source node (env → sysfs name scan for `*Tablet*`), starts the bridge, waits for the role node, prints `NAC_MT_TOUCH*` markers. Fail-open: any missing piece ⇒ exit 0, no node, W63 behaviour untouched. |
| `emulator-rt/guest/stock-overlay/gal-shim/nac-mt-touch.rules` | `ACTION=="add\|change", SUBSYSTEM=="input", KERNEL=="event*", ATTRS{name}=="NAC MT Touch", ENV{ID_INPUT}="1", ENV{ID_INPUT_TOUCHSCREEN}="1", ENV{ID_INPUT_ABS}="1", SYMLINK+="input/nac-touch0"` — same idiom as the shipped `60-persistent-touchscreen.rules`. |
| `emulator-rt/guest/stock-overlay/gal-shim/nac-mt-touch.conf` | Staged as `wayland.service.d/zz-nac-0mt-touch.conf`; sorts **before** `zz-nac-input.conf`, so the node exists when the seat script runs. |
| `emulator-rt/guest/stock-overlay/gal-shim/nac-input-seat.sh` (edit) | Binds `/dev/input/nac-touch0` when it exists (`source=mt-bridge`), otherwise behaves exactly as W63 (`source=udev` tablet node). |
| `run-native-qemu.sh` (edit) | New opt-in `NAC_STOCK_MT_TOUCH=1` (strict `0|1`, `--stock-os` only, requires `NAC_STOCK_INPUT=1`). Builds the bridge into the temporary staging dir and appends 4 more members to the W63 third cpio (7 total, `members=7 mt_touch=1`). Default assembly is unchanged (`members=3`). |

Boundary argument: nothing is injected from the host; the events still travel
the real kernel path `HID (QEMU usb-tablet) → evdev → uinput → evdev → winston →
wl_touch → Qt5`. No shipped byte is replaced, nothing persists (`snapshot=on`
plus tmpfs only). It is a **device model of the touch panel**, i.e. the same
class of stand-in as the emulated USB devices in P1, not a host-side bypass and
not a rendering shim.

Expected console evidence of a healthy run (grep targets):

```
NAC_MT_TOUCH_BEGIN pid=…
NAC_MT_TOUCH rules=installed path=/run/udev/rules.d/62-nac-mt-touch.rules
NAC_MT_TOUCH uinput=modprobe-ok
NAC_MT_TOUCH uinput=present path=/dev/uinput waited=Ns
NAC_MT_TOUCH bridge=started pid=… source=/dev/input/nac-tablet0 name=NAC MT Touch
NAC_MT_TOUCH node=/dev/input/nac-touch0 source=udev
NAC_MT_TOUCH state=ready node=/dev/input/nac-touch0 bridge_pid=…
NAC_MT_TOUCH_DONE
NAC_INPUT_SEAT node=/dev/input/nac-touch0 source=mt-bridge role=/dev/input/nac-touch0
NAC_INPUT_SEAT seat=1 device=/dev/input/nac-touch0 state=bound
NAC_INPUT_SEAT_LINE 30:input[1] = /dev/input/nac-touch0
```

and in the compositor's own log the W63 line should now read
`evdev /dev/input/nac-touch0 (13:x) added with caps 0x4` followed by
`updated caps …: 0x4` for the seat (previously `0x4` with a device that never
sent anything).

## 8. Offline test results

```
python3 -m unittest tests.test_nac_mt_touch_bridge -v   -> 25 tests, OK
python3 -m unittest tools.test_native_p0_witness        -> 100 tests, OK   (W63 lane unaffected)
python3 -m unittest tests.test_native_gal_shim          -> 50 tests, OK    (gal-shim lane unaffected)
```

`tests/test_nac_mt_touch_bridge.py` builds the delivered C source for the host
and executes it, so these are behavioural assertions on the real code path:

* the device plan is the capability set Winston tests (`EV_ABS` + protocol-B MT
  axes + `BTN_TOUCH`, **no** `EV_REL`, **no** plain `ABS_X/ABS_Y` absorption);
* the exact protocol-B stream for the delivered fixture
  `tests/fixtures/nac_mt_touch_replay.txt` (press → drag → release, including
  the `TRACKING_ID -1` release packet);
* hover without a button emits nothing; duplicate press is not a second touch;
  release without press is ignored; each press gets a fresh tracking id;
* coordinate mapping `0..32767 → 0..1919 / 0..719` including both extent ends;
* bad arguments / missing device fail cleanly (exit 2 / 3);
* the guest script installs the udev rule, fails open without `uinput`, without
  a source device and without a bridge, and completes the ready path with a
  stubbed bridge that creates the role node;
* `nac-input-seat.sh` prefers the MT node and writes only the generated
  `/run` copy (shipped `compositor.conf` asserted unchanged), and keeps the W63
  behaviour when the MT node is absent;
* drop-in ordering (`zz-nac-0mt-touch.conf` < `zz-nac-input.conf`) and the
  launcher's strict flags/prerequisites, plus the unchanged default assembly.

Real-archive check (no QEMU):

```
NAC_ASSETS=… NAC_STOCK_GAL_SHIM=1 NAC_STOCK_INPUT=1 NAC_STOCK_MT_TOUCH=1 \
  sh run-native-qemu.sh --stock-os --prepare-only
  -> nac-mt-touch-bridge (arm) built: …/nac-mt-touch-bridge (38,220 bytes)
  -> NAC_STOCK_INPUT_MEMBER … (7 new members incl. zz-nac-0mt-touch.conf)
  -> NAC_STOCK_INPUT seat=1 role=/dev/input/nac-touch0 … members=7 mt_touch=1
```

## 9. What is still unverified (honest status)

1. **Runtime delivery is not proven.** Nothing here claims a click works in a
   live guest: the pass rule is still the witness's
   (`p0-genuine-compositing` + `input.causal`). The next gated run is

   ```
   NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> \
   NAC_STOCK_GAL_SHIM=1 NAC_STOCK_INPUT=1 NAC_STOCK_MT_TOUCH=1 \
     sh tools/qemu_gate.sh python3 tools/native_p0_witness.py \
         --out evidence/p0-input-w64-slot<n> --click-x 120 --click-y 150
   ```

   Read order: `NAC_MT_TOUCH*` markers, the compositor's
   `added with caps 0x4`, `NAC_INPUT_SEAT seat=1 device=/dev/input/nac-touch0`,
   then `input.pointer_probe`/`input.causal`. A rendered target is still
   necessary — the centre of both W63 stock frames samples black, so use the
   lit left band (x 0–251, y 86–201).
2. **`uinput.ko` loading is assumed, not observed.** The module ships and its
   dependency is `input-core.ko`, but this lane did not run a guest. If
   `modprobe` is a busybox applet without module support, the fallback
   `insmod /lib/modules/…/uinput.ko` path is the next thing to check (the
   script currently only reports `uinput=modprobe-failed err=…`).
3. **The `wl_touch` → `wl_pointer` question inside Qt's compositor-side grab
   logic** is not relevant here (Qt only needs one of them), but note
   `translateTouchToMouse`'s caller was not identified (indirect reference —
   §6.1); the behaviour is inferred from Qt 5.5's code shape plus the
   real-hardware argument in §6.1, not from a traced call.
4. **Multi-touch beyond one finger** is out of scope: the bridge emits a single
   slot-0 point (a mouse has one).

`vehicle_tested=false` · `installable=false` · `installability_verified=false` ·
offline static analysis + offline tests, 0 QEMU runs in this lane.
