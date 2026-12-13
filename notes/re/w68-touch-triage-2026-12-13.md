# W68 — Wave 67 touch/MT triage: bridge bound clean, scaling proven correct, click target had no widget, emits were unobservable

- Date: 2026-12-13 · Lane: `rootedetc/w68-touch-triage` (W68-X)
- Method: **read-only triage** of the Wave 67 gated artifacts
  (`/tmp/w67-p0-touch-slot3/`, `/tmp/w67-p0-touch-diag-slot4/`: `console.log`,
  `result.json`, PNGs), **offline disassembly** of the shipped
  `usr/bin/winston` (read-only; `tools/armdis.py` + `objdump`), and offline
  tests. **No QEMU was run in this lane** (host verified clean before and
  after: no `qemu` processes, no `/tmp/nac-qemu-gate*` locks).
- Honesty invariants: `vehicle_tested=false` · `installable=false` ·
  `installability_verified=false`. No firmware/NAND/eMMC/SWL byte was
  written or edited; all changes are RAM-only guest tooling + witness code
  in the owned files only.

## 1. Artifacts and SHA-256

| Item | SHA-256 / note |
|---|---|
| shipped `usr/bin/winston` (= `wayland-viv-compositor`) | `8aa49a085fd17a0d8fddc2f704ddf45a15df0d24e930a932d0b47d75f682eb27` (re-verified locally with `shasum -a 256`; matches W63/W64) |
| `/tmp/w67-p0-touch-slot3/result.json` | witness `837e2ce3…`, gate slot 3, `snapshot=on` observed in argv |
| `/tmp/w67-p0-touch-diag-slot4/result.json` | witness `837e2ce3…`, gate slot 4, `snapshot=on` observed in argv |

## 2. Did the static musl bridge run crash-free and bind seat=1?

**Yes — in both slots, identically.** Verbatim console evidence (Slot 4
line numbers shown; Slot 3 is the same shape):

```
nac-mt-touch-bridge (arm) built: …/nac-mt-touch-bridge (52168 bytes)
NAC_STOCK_INPUT seat=1 role=/dev/input/nac-touch0 … members=8 mt_touch=1
NAC_MT_TOUCH uinput=loaded loader=/sbin/insmod
NAC_MT_TOUCH uinput=present path=/dev/uinput waited=0s
NAC_MT_TOUCH source-resolved devnode=/dev/input/event3 via=sysfs waited=0s
NAC_MT_TOUCH bridge=started pid=2159 source=/dev/input/event3 name=NAC MT Touch
NAC_MT_TOUCH node=/dev/input/nac-touch0 source=udev waited=1s
NAC_MT_TOUCH_PROP DEVNAME=/dev/input/event4
NAC_MT_TOUCH_PROP ID_INPUT_TOUCHSCREEN=1
NAC_MT_TOUCH state=ready node=/dev/input/nac-touch0 bridge_pid=2159
NAC_INPUT_SEAT node=/dev/input/nac-touch0 source=mt-bridge role=/dev/input/nac-touch0
NAC_INPUT_SEAT seat=1 device=/dev/input/nac-touch0 state=bound
NAC_INPUT_SEAT_LINE 30:input[1] = /dev/input/nac-touch0
```

Crash-free proof (as far as the preserved artifacts allow): the uinput
device node appeared as `event4` with `ID_INPUT_TOUCHSCREEN=1` (impossible
without a successful `UI_DEV_CREATE`), the seat script bound it, and there
is **no** `bridge=exited` line, no segfault/core line, and
`NAC_FULLOS_FAILED_COUNT n=0` in either console. The script `wait`s on the
bridge and prints `bridge=exited` on death, so a mid-run crash would have
left that line (and a systemd restart). Caveat: the bridge's own stdio
(`device=created`, `map …`, any `write=FAILED`) goes to
`/run/nac-input/mt-bridge.log`, which is **not** dumped — zero of those
markers appear in either `console.log` (§5 fixes exactly this).

## 3. What did Winston log?

**Nothing about evdev input in either console.** Exact counts over both
`console.log` files: `added with caps` 0 · `Set up device` 0 ·
`mtdev_open` 0 · `updated caps` 0 · `mt x:`/`mt y:` 0 · `evdev /dev/…` 0.
Slot 4 has exactly two input-adjacent compositor/client lines:
`ignore-evdev: Could not determine device number of /dev/input/keys0…`
(line 1359) and `seat #2 not in filter, ignoring` ×2 (the healthy
`WL_SEAT_FILTER=1` refusal; Slot 3's truncated console lacks even those).
Slot 4 also carries the `libmtdev.so.1` LD_DEBUG loader block for pid 2562,
which proves winston linked mtdev — but whether it classified
`nac-touch0` as TOUCH (`caps 0x4`) in W67 is **not provable from the
preserved artifacts**: Winston's `wlxs_log` level-2 lines
(`evdev %s … added with caps 0x%x` @ `winston+0x20ce0`,
`Set up device %s for multi touch` @ `+0x20c94`) never reach
`console.log` on this lane. That is an observability hole on the shipped
side (not fixable by editing shipped bytes); §5 closes the bridge side
and the witness now records what can be proven instead of implying more.

## 4. Why did the Slot 4 click produce `post_click_min_px=0`?

Slot 4 facts (`result.json`): rendering `p0-genuine-compositing`,
`nonblack=335891` on every post-report frame, click `(109,142)`,
`click_target.on_content=true` (pixel `[1,29,48]`), `qmp_errors=[]`,
`pointer_probe.delta_px=0`, `input_causality.post_click_min_px=0`.

### 4a. The target is bare gradient, not a widget (measured on `pre-1.png`)

Slot 4's frame is **only** the left/right blue gradient sidebands
(columns 0–251 and 1665–1919 lit; centre 252–1664 pure black) with two
hairline accents — visually confirmed on the PNG: no icons, no buttons,
no clock, no temperature text anywhere. Measured on the 65×65 window at
`(109,142)`: non-black fraction **1.000**, largest adjacent-pixel step
**4/765**, sharp-edge (step > 60) density **0.00000**. So the single-pixel
`on_content=true` was technically true and semantically misleading: there
is nothing interactive under that pixel to activate, and even perfect
`wl_touch` delivery yields a zero scanout delta there. (The witness fix
in §5 records this distinction.)

### 4b. Coordinate range Winston expects — proven from disassembly

**Winston expects raw values in the device's own `ABS_MT_POSITION_X/Y`
range (from `EVIOCGABS` via mtdev) and normalizes them itself. The
bridge's `0..32767` choice is correct; emitting raw pixels `0..1919`
against a `32767` absmax would be wrong.** Proof, shipped
`winston` @ `8aa49a08…` (file VAs, `objdump -d`):

- `FUN_000123a4` (device add): `mtdev_get_abs_minimum(mt, 0x35)` @
  `0x125f4` → `str [dev,#0x28]` @ `0x125fc` (x_min);
  `mtdev_get_abs_maximum(mt, 0x35)` @ `0x12604` → `[dev,#0x30]` @
  `0x1260c` (x_max); minimum(0x36) @ `0x12614` → `[dev,#0x2c]` @
  `0x1261c` (y_min); maximum(0x36) @ `0x12624` → `[dev,#0x34]` @
  `0x12634` (y_max); then `caps |= 4` @ `0x1264c`.
- `FUN_00011980` (the normalizer, called by `queue_slot` FUN_00011a50
  @ `0x11aa8`/`0x11b44` and by the pointer path @ `0x11cf0`):
  loads `y_min=[r0,#0x2c]`, `y_max=[r0,#0x34]`, `x_min=[r0,#0x28]`,
  `x_max=[r0,#0x30]` (@ `0x11990`–`0x119b4`); computes
  `d20 = (y_raw − y_min)/(y_max − y_min)` (`vdiv.f64` @ `0x119cc`) and
  `d2 = (x_raw − x_min)/(x_max − x_min)` (@ `0x119d8`); then
  `x_out = dev[+64]·d2 + dev[+72]·d20 + dev[+80] + 0.5` (output
  transform; `y_out` symmetrically from `+68/+76/+84`), stored truncated
  to the caller's out-pointers (@ `0x11a00`, `0x11a3c`). No clamping, no
  hardcoded extent: the range comes entirely from the device.

So with the bridge's plan (`ABS_MT_POSITION_X/Y` absmin 0 absmax 32767,
source range read back via `EVIOCGABS(ABS_X/Y)` = `0..32767`, 1:1 map),
Winston's `(raw−0)/(32767−0) × output` lands exactly where QMP aimed:
Slot 4's abs `[1861, 6471]` for pixel `(109,142)` re-normalizes to
`(109,142)`. **No scaling, `EVIOCGABS`, or unit-ordering bug exists in
`nac_mt_touch_bridge.c`.**

Event ordering was also re-checked against `FUN_00011e38`: the
`ABS_MT_TRACKING_ID` handler (@ `0x11f7c`) calls `queue_slot` **before**
storing the new id and setting state bit 2 (@ `0x11fa8` bl → `0x11fb4`
str id → `0x11fb8` orr #2`), and `queue_slot`'s bit-2 branch
(@ `0x11b24`, `notify_touch` @ `0x11bb8`) therefore fires at the
following `SYN_REPORT` with the just-updated position. The bridge's
canonical press packet (`SLOT, TRACKING_ID, POSITION_X, POSITION_Y,
BTN_TOUCH, BTN_TOOL_FINGER, SYN_REPORT`) delivers the down at the
correct coordinates. **No translation-order bug either.**

### 4c. Did QMP reach the bridge and did it emit? — unproven by W67 artifacts

Honestly: **not provable either way from W67 evidence.** What is proven:
QMP accepted every batch (`qmp_errors=[]`), the tablet kernel-bound as
`event3`, and the bridge was alive reading `event3` at click time (§2).
What is missing: any per-press emit record — the bridge logged nothing
per press/release in guest mode, `mt-bridge.log` is never dumped, and
Winston's touch logs never reach the console (§3). Two independent
masking causes therefore coincide in W67: (i) the target had no widget
(§4a, certain), and (ii) emit delivery is unobservable in the artifacts
(§5 fixes this). The code-path proof says *if* the events reached the
bridge, the translation was correct (§4b); W67 cannot show the antecedent.

### Slot 3 (black, `0` px) context

Slot 3 bound seat=1 identically (§2) but every frame — pre, control,
probe, post, and diag-02..12 — is `nonblack=0`; rendering verdict
`frame-dimensions` (`frames_lit=false`) despite `wayland_active=true`,
winston pid 2512, DisplayManager owned, `NAC_FULLOS_FAILED_COUNT n=0`,
and `NAC_STOCK_FB … pan=0,0 virtual=1920,1440` **identical** to Slot 4.
The click `(1809,141)` sampled black (`on_content=false`). This is a
touch-independent nondeterministic rendering failure (processes healthy,
scanout never drawn), not an input result: nothing in either console
distinguishes Slot 3's failure further — `report.sh`/fb evidence is
byte-identical in shape, so the differentiator (compositor output race)
is not captured by the preserved artifacts. Do not read Slot 3 as touch
evidence in either direction.

## 5. Fixes implemented (owned files only)

1. **`nac_mt_touch_bridge.c` — bounded emit observability (no behavior
   change to translation).** Guest mode now: line-buffers stdout
   (`setvbuf(stdout, NULL, _IOLBF, 0)`) so `mt-bridge.log` is a live
   trace instead of a flush-at-exit buffer; mirrors the two setup lines
   (`device=created …`, `map src_x=… dst_x=…`) to `/dev/console`; and
   traces the first 5 presses and first 5 releases as
   `NAC_MT_TOUCH_EMIT press n=<k> tid=<id> src_x=<raw> src_y=<raw> mt_x=<mapped> mt_y=<mapped>`
   (release analogously) to stderr (→ `mt-bridge.log`) **and**
   `/dev/console`, then stays silent. Replay mode is untouched (its
   `EMIT` stdout lines remain the asserted stream; the guest mirror is
   guarded by `sink->fd >= 0`).
2. **`nac-mt-touch.sh` — surface the bridge log.** New `dump_bridge_log`
   prints the first 30 `mt-bridge.log` lines to the console prefixed
   `NAC_MT_TOUCH_LOG ` on bridge exit and on the fail-open path, so the
   setup+emit proof reaches a preserved `console.log` (the witness has
   no guest shell access during QMP; `report.sh` is another lane's file
   and was not touched).
3. **`tools/native_p0_witness.py` — honest target/probe evidence.**
   `click_target_evidence` now also records window statistics
   (`window_nonblack_frac`, `window_edge_frac` over ±32 px, edge = summed
   channel step > 60); `classify_input` gains a smooth-background reason
   (seat-bound + mostly-lit edge-free window ⇒ *"no interactive surface
   evidenced … delivery cannot be distinguished from no reaction"*)
   instead of misreading the Slot 4 gradient as a missing client
   reaction; `build_pointer_probe`'s no-change detail now states that
   silence is **expected** on a `wl_touch`-only seat (hover carries no
   touch point; the bridge emits only on press) and does not prove
   non-delivery. The pass rule is unchanged: only `causal` passes.
   `nac-input-seat.sh` needed no change (binding proven correct in §2).

## 6. Verification (offline; 0 QEMU runs)

```
sh -n nac-mt-touch.sh nac-input-seat.sh                       -> OK
python3 -m unittest tests/test_nac_mt_touch_bridge.py \
                    tools/test_native_p0_witness.py           -> 142 tests OK
  (34 bridge incl. 3 new W68 observability tests;
   108 witness incl. 4 new W68 window/probe tests)
NAC_MT_OUT=/tmp/w68-mt-test sh build_nac_mt_touch_bridge.sh   -> ARM musl static,
  stripped, 53168 bytes (file: ELF 32-bit LSB, statically linked);
  /tmp/w68-mt-test removed afterwards
pgrep -fl qemu / ls /tmp/nac-qemu-gate*                       -> clean, before & after
```

## 7. What the next gated run must show

1. `NAC_MT_TOUCH_EMIT press/release` lines on the **console** at click
   time (proves QMP → bridge → uinput emit with exact coordinates), plus
   `NAC_MT_TOUCH_LOG …` dump lines if the bridge exits.
2. A click on a **rendered interactive target** (carousel centre once the
   centre UI composites; the sidebar gradient at `(109,142)` can never
   discriminate delivery). With the window stats, a zero delta on the
   gradient now reads `smooth rendered background`, not missing reaction.
3. The pointer probe staying silent is **expected** on this touch seat
   and must not be counted against delivery.

`vehicle_tested=false` · `installable=false` · `installability_verified=false`
