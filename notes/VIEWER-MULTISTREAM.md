# Viewer multi-stream compositor — WHD 1920x720 (2026-11-23)

Host-side only. Extends `tools/rt_viewer.py` (`ViewerServer`) and
`tools/run_visible_emu.py`; adds the dependency-free compositor module
`tools/nac_multistream.py`. **The guest side is untouched**: NACF frames and
NACI records remain byte-for-byte identical (`emulator-rt/guest-src/nac_stream_bridge.c`
— read, not modified). No QEMU was run for this work; everything below was
verified with pure-Python synthetic NACF frames on loopback sockets.

## 1. Wire format (confirmed from the guest bridge, unchanged)

* **NACF frame**: ASCII `"NACF"`, then 4 little-endian u32 — `seq`, `width`,
  `height`, `len` — then `len` bytes of RGB24, row-major, top-down.
  Python: `FRAME_HEADER = struct.Struct("<4sIIII")` (20-byte header).
  Guest: `nac_stream_bridge.c:360-389` writes `hdr[0..3]` as native u32 on a
  little-endian ARM and the 4-byte magic.
* **NACI input**: ASCII `"NACI"`, then u8 `type` (0=move, 1=press, 2=release),
  u32 `x`, u32 `y`, all little-endian = **13 bytes**.
  Python: `INPUT_PACKET = struct.Struct("<4sBII")`. Guest parser:
  `nac_stream_bridge.c:2093-2118` reads `buf[pos+4]=type`, `buf[pos+5..8]=x`,
  `buf[pos+9..12]=y`. **The NACI wire format is not changed in any mode.**
* Guest connects to `10.0.2.2:<port>` via `NAC_RT_STREAM`
  (default `10.0.2.2:5555`); `rt-start.sh` builds it from `NAC_RT_PORT`.

## 2. Ports and stream names

`ViewerServer` now accepts **one listener per port**. Constructors:

```python
ViewerServer(port=5555)                       # legacy single-port alias
ViewerServer(ports=[5555, 5556, 5557])        # combined run
ViewerServer(port_range=(5555, 5557))         # inclusive -> [5555,5556,5557]
ViewerServer(port_range="5555-5557")          # same
ViewerServer(port_range=3)                    # [5555,5556,5557] (count from 5555)
ViewerServer(ports=[0, 0, 0], names=["hmi", "app0", "app1"])  # ephemeral ports
```

`port=0` still selects a free OS port; several `0`s are allowed (each listener
gets its own ephemeral port). Concrete duplicate ports are rejected.

**Name convention** (`nac_multistream.default_stream_name`):

| port | name |
|------|------|
| 5555 | `hmi` |
| 5556 | `app0` |
| 5557 | `app1` |
| 5558 | `app2` |
| ... | `appN` (`N = port - 5556`) |

Ports outside the convention range (including ephemeral ports) fall back to
index-based names: first listener `hmi`, then `app0`, `app1`, ... In multi
mode with no explicit name map the first listener is always promoted to
`hmi` so a sidebar source always exists. A **single-port** server always
names its one stream `hmi`.

Override with `NAC_RT_STREAM_NAMES` (or `--stream-names` / the `names=`
argument). Format: `port=name` comma list, e.g.

```
NAC_RT_STREAM_NAMES="5555=hmi,5556=media,5557=nav"
```

`names=` may also be a dict `{port: name}` or a list aligned with `ports`
(the list form is what works with ephemeral port 0). Duplicate names are
rejected. `server.streams` (list), `server.stream_ports` (`name -> port`)
and `server.multi` expose the configuration.

## 3. Compositing rules (default `NAC_RT_VIEW_MODE=composite`)

WHD display is **1920x720**. Content area `x in [320,1600)` (1280x720);
left sidebar `[0,320)`, right sidebar `[1600,1920)`.

* Left + right sidebars: pixels from the stream named **`hmi`** (so the real
  stock status-bar art / clock / temperature stays visible). If no stream is
  literally named `hmi`, the first listener is used instead.
* Center `[320,1600)`: pixels from the **focused app stream** when one exists,
  is enabled and has a frame; otherwise from `hmi`.
* Output is always a `Frame(sequence, 1920, 720, pixels)` object, available as
  both `server.composited_frame` and `server.latest_frame`. Raw per-stream
  frames are in `server.stream_frames` (`name -> Frame | None`).
* Missing streams leave their regions black. A stream's held last frame
  survives that stream's disconnect (same "Last frame" semantics as the
  original viewer); **one stream's disconnect/error never kills the others** —
  each listener stays bound and is isolated in `poll()`.

### Deterministic scale/crop

A stream whose raw frame is not 1920x720 is rescaled to its target with
**nearest-neighbour, corner-based integer mapping**, no aspect preservation,
no filtering, no randomness, no external library:

```
sx = min(src_w - 1, dx * src_w // dst_w)
sy = min(src_h - 1, dy * src_h // dst_h)
```

* `hmi` is normalized to **1920x720** (full WHD).
* The focused app's **centre** content is normalized to **1280x720**:
  * `1280x720` (content-local app) -> pasted verbatim, no scaling.
  * `1920x720` (full-frame app) -> its own `[0,1280)` columns are cropped
    and placed at `[320,1600)`. Derived from the real app frame: the stock
    binary draws its 1280x720 content at the left edge of its 1920x720
    pbuffer (`evidence/r18/app-live.png`: OPTIONS x~110, SOURCES x~1165);
    in the car winston places that zone surface at x=320.
  * anything else -> nearest-neighbour rescaled to exactly 1280x720.
* Frames already at the target size are returned verbatim (zero cost, the
  normal WHD case). A full 800x480 -> 1920x720 rescale takes ~30 ms in pure
  Python (`operator.itemgetter` row gather); it is only paid for non-WHD frames.

### `NAC_RT_VIEW_MODE=replace`

Instead of compositing, the focused app's **whole** frame is normalized to
1920x720 and shown full-screen (no sidebar compositing). Falls back to the
`hmi` frame when there is no focused app/frame. Useful until the sidebars are
confirmed working against real guests. Default is `composite`.

## 4. Focus and enable API

```python
server.focus                      # str | None (None => centre falls back to hmi)
server.set_focus(name)            # set/clear focus; unknown name == no focus (lenient)
server.set_stream_enabled(name, bool)  # False: no composite contribution, no clicks
```

Disabled streams still accept and parse frames (so the guest socket never
backs up) and remain visible in `stream_frames` for evidence. `set_focus` and
`set_stream_enabled` rebuild the composite immediately.

## 5. Input routing

The **NACI wire format is unchanged**. Two levels of API:

### High level — WHD-space clicks (used by the existing witnesses)

```python
server.queue_input(event, x, y, scale=1)       # one NACI record
server.queue_click_burst(x, y, gap_ms=35.0)    # move+press+release, paced
```

In **multi-stream mode** `(x,y)` is a pixel of the composited 1920x720 frame
(or the displayed subsampled frame when `scale > 1`; it is first mapped via
`map_input(x, y, 1920, 720, scale)`):

| px | target | coordinates |
|----|--------|-------------|
| `px < 320` or `px >= 1600` | `hmi` | unchanged (`px`, `py`) |
| `320 <= px < 1600`, focused app exists | app | `lx = px - 320`, `ly = py` (default) |
| `320 <= px < 1600`, no focused app | `hmi` | unchanged (`px`, `py`) |

The routed coordinates are then clamped to the target stream's **own raw
frame** dimensions with `map_input(..., scale=1)`. So a click at `(400,300)`
with focus on `app0` becomes NACI `type, x=80, y=300` on the app socket.

`NAC_RT_CLICK_TRANSFORM` controls the centre transform:

* `subtract320` (**default**): `lx = px - 320`. Use this when app streams are
  **1280x720 content-local** (the normal combined-run assumption).
* `none`: `lx = px` unchanged. Use this when the app stream itself emits a
  **full 1920x720 frame** (its own sidebars), so WHD coordinates already match
  the app's frame space.

This is documented/configurable rather than auto-detected from the app frame
width, because both conventions are legal and the transform must be stable.

`queue_click_burst` semantics are **preserved verbatim**: 3 packets in
`move(0) -> press(1) -> release(2)` order, each flushed on its own poll with
`gap_ms` pacing (so the guest's 16-byte NACI ring sees three separate
reads), the `MAX_QUEUED_INPUT` guard, the `frame_generation == generation`
guard, and the "drop the input half but keep the connection" OSError path.
A re-entrant lock now serialises `poll()`/`queue_*` calls from a helper thread.

### Low level — explicit stream

```python
server.queue_click_stream(name, x, y, *, event=1, scale=1)      # ONE record
server.queue_click_burst_stream(name, x, y, gap_ms=35.0)        # full burst
```

Bypasses WHD zone routing entirely: `x,y` are already in that stream's own
frame space (no `-320`). Raises `KeyError` for an unknown stream name.

### Display resize / letterbox mapping (host side, 2026-12-06)

The AppKit viewer window is resizable and keeps the frame's aspect ratio
("contain"): unused view space is a black bar, never a stretched image. The
same integer content rectangle is the single source of truth for drawing and
for pointer mapping, so a resize cannot shift a click.

The AppKit → Python pipe uses a host-internal `NACV` record
(`VIEW_INPUT_PACKET = "<4sBIIIIII"`): `kind`, view-local `x,y`, view size, and
the displayed frame size. `rt_viewer_mac.run_native_viewer` maps it with
`tools/input_coords.map_pointer` and only then queues the unchanged 13-byte
guest `NACI` record. A legacy already-mapped `NACI` record from an older
viewer binary is still accepted.

Mapping is integer/rational, corner based, and has no float rounding:

```
cx, cy, cw, ch = content_rect(view_w, view_h, frame_w, frame_h)
frame_x = floor((view_x - cx) * frame_w / cw)      # clamped to [0, frame_w)
frame_y = floor((view_y - cy) * frame_h / ch)      # clamped to [0, frame_h)
```

Rules:
* a press outside the content rectangle (letterbox bar) is **not** sent;
* a held drag keeps sending its clamped edge pixel, so release after dragging
  out cannot jump to the origin;
* a move in a bar without a held button is ignored;
* geometry is carried per event, so a resize during a drag maps later moves and
  the release against the new geometry;
* view/frame dimensions must be positive; a corrupt `NACV` record is dropped
  rather than taking the viewer down.

Tests (no QEMU, no guest):

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*input*.py'
/usr/bin/python3 tools/test_viewer_input.py     # real AppKit window, ~10 s
```

`tools/test_viewer_input.py` builds the real viewer, feeds one 400x240 NACF
frame, resizes the window to identity / pillarbox / letterbox and synthesizes
real NSWindow mouseDown/mouseUp events. Observed 2026-12-06 on the owner Mac:
6 mapped NACI records in each case, 2 bar clicks rejected in each letterboxed
case. Exact frame-edge points at the window's own resize border belong to the
window manager and are covered by the unit tests instead.

## 6. Backwards compatibility (mandatory, verified)

* `ViewerServer(port=5555)` / `--port 5555` / `--port 0` creates exactly one
  listener named `hmi`. `server.port` is still the bound port.
* In single-port mode the compositor is an **identity pass**:
  `latest_frame == composited_frame == stream_frames["hmi"] == the raw frame`,
  at whatever size the guest sends (a 5x3 synthetic frame stays 5x3). This is
  what makes `test_rt_viewer.py` pass unchanged.
* **WHD zone routing is OFF in single-port mode** — `queue_input` /
  `queue_click_burst` send to the one guest with coordinates transformed only
  by the original `map_input(x, y, frame.width, frame.height, scale)`.
  Existing witnesses (`rt_click_witness.py`, `rt_stock_witness.py`,
  `whd_witness.py`, `shell_witness.py`, `nav_witness.py`, `payload_witness.py`,
  `menu_witness.py`, `restart_witness.py`, `/tmp/app_r13.py`) keep working:
  `server.latest_frame`, `server.queue_input`, `server.queue_click_burst`,
  `--port`, `--snapshot`, `--skip-build`, `--mode`, `--scale`, the
  `run_visible_emu.run_native_viewer` monkeypatch target, and
  `NAC_RT_PORT` in the launcher env are all preserved.
* `run_viewer()` and `run_native_viewer()` (`rt_viewer_mac.py`) keep reading
  `server.latest_frame` and packing it as a normal NACF frame; in multi mode
  that frame is the 1920x720 composite.

Verified:

```
$ PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tools -p test_rt_viewer.py
Ran 4 tests ... OK (skipped=1)
```
(also under `/usr/bin/python3` 3.9.6), plus a simulated witness launch that
monkeypatches `run_native_viewer` / `subprocess.Popen` and asserts the legacy
single-port argv still yields `streams == ['hmi']`, `multi == False` and
`NAC_RT_PORT == str(server.port)`.

## 7. Evidence helpers

```python
save_ppm(frame, path)          # unchanged module-level helper (atomic P6 PPM)
save_png(frame, path)          # NEW atomic PNG; Pillow fast path, pure-zlib fallback
server.save_ppm(path)          # dump the composited frame
server.save_png(path)          # dump the composited frame
server.dump_stream_frames(dir) # one .ppm + .png per raw stream, plus
                               # composite.ppm/.png and manifest.json
```

`save_png` uses Pillow when importable (verified on both `python3` 3.15 and
`/usr/bin/python3` 3.9.6) and otherwise the pure `zlib`+`struct` encoder from
`tools/ppm_to_png.py`, so no third-party module is required. Both paths were
verified to produce identical, decodable RGB PNGs.

## 8. Environment variables

| variable | meaning | default |
|----------|---------|---------|
| `NAC_RT_STREAM_PORTS` | comma/range list of host listener ports; **setting this alone enables a combined run** (e.g. `5555,5556,5557` or `5555-5557`). With `--mode combined` it is **optional** — see §9 | unset = single port |
| `NAC_RT_STREAM_NAMES` | `port=name` map, e.g. `5555=hmi,5556=media,5557=nav` | port convention |
| `NAC_RT_VIEW_MODE` | `composite` (default) or `replace` | `composite` |
| `NAC_RT_CLICK_TRANSFORM` | `subtract320` (default) or `none` | `subtract320` |
| `NAC_RT_MODE` | guest boot lane; **`combined`** is the new multi-process lane (see §9) | `portal` |
| `NAC_RT_PORTS` | set by `run_visible_emu.py` for the launcher: comma list of bound ports | informational |
| `NAC_RT_PORT` | **guest-side**, forwarded by `qemu_rt3.py`; `rt-start.sh` builds `NAC_RT_STREAM=10.0.2.2:$NAC_RT_PORT`; in combined mode it is the HMI/base port | `5555` |
| `NAC_RT_HMI_PORT` | guest-side HMI stream port (combined); set by `run_visible_emu.py` to the first bound port | `$NAC_RT_PORT` → `5555` |
| `NAC_RT_APP_PORT_BASE` | guest-side first app stream port (combined); set by `run_visible_emu.py` to the second bound port | `hmi_port+1` → `5556` |
| `NAC_RT_APPS` | guest-side comma-separated real app binaries (combined); **count must equal `len(NAC_RT_PORTS)-1`** | `/usr/bin/ovip/Media/MediaApp` (1 app) |
| `NAC_RT_STREAM` | guest-side bridge target `10.0.2.2:<port>` | `10.0.2.2:5555` |

CLI equivalents: `--ports`, `--port-range`, `--stream-names`, `--view-mode`,
`--click-transform`, `--focus` (initial focus) on both `rt_viewer.py` and
`run_visible_emu.py`; `--port` remains the single-port alias. `--mode combined`
is accepted by `run_visible_emu.py` and `qemu_rt3.py` (the latter was patched
at 22:10 to accept `combined` and to forward `APPS`, `HMI_PORT`,
`APP_PORT_BASE`, `REGREPLY*` into the guest).

## 9. How the lead should launch a combined run (`NAC_RT_MODE=combined`)

The guest combined lane lives in `emulator-rt/guest/rt-start.sh` (owned by the
`startup` agent; documented in `notes/BOOT-LANE.md`). It runs the stock WHD
HMI **and** one real app process per `NAC_RT_APPS` entry, concurrently, each
with its own `NAC_RT_STREAM` port:

```
HMI port      = ${NAC_RT_HMI_PORT:-${NAC_RT_PORT:-5555}}          -> 5555
app port base = ${NAC_RT_APP_PORT_BASE:-$(hmi_port+1)}            -> 5556
app #n        = app_base + n - 1   (n = 1..len(NAC_RT_APPS))       -> 5556, 5557, ...
```

**This matches the viewer's convention exactly**: 5555 -> `hmi`, 5556 ->
`app0`, 5557 -> `app1`, and `DEFAULT_PORTS=(5555,5556,5557)`. There is **no
numbering mismatch**. `NAC_RT_PORTS` is the host-provided comma list of bound
ports; the invariant is `len(NAC_RT_APPS) == len(NAC_RT_PORTS) - 1`.

### Simplest launch — no env var required

`--mode combined` with no `--ports` now **auto-derives** the guest lane's fixed
ports (`nac_multistream.combined_default_ports()`), so `NAC_RT_STREAM_PORTS`
is optional:

```sh
cd /Users/marko/Documents/peugeot
./run-visible-emu.sh --mode combined --scale 2 --skip-build
# -> binds 127.0.0.1:5555 (hmi) + 5556 (app0), 1 default MediaApp
```

With two apps, just export `NAC_RT_APPS` and the viewer binds three ports:

```sh
NAC_RT_APPS=/usr/bin/ovip/Media/MediaApp,/usr/bin/ovip/Radio/RadioApp \
  ./run-visible-emu.sh --mode combined --scale 2 --skip-build
# -> binds 5555 (hmi), 5556 (app0), 5557 (app1)
```

`run_visible_emu.py` prints a stderr **note** (not an error) if
`len(NAC_RT_APPS)` does not equal the number of app listeners.

### Explicit ports / names (the `notes/BOOT-LANE.md` invocation)

```sh
NAC_RT_APPS=/usr/bin/ovip/Media/MediaApp,/usr/bin/ovip/Radio/RadioApp \
  ./tools/run_visible_emu.py --mode combined --ports 5555-5557 \
    --stream-names 5555=hmi,5556=media,5557=radio \
    --scale 2 --snapshot /tmp/nac-combined.ppm --skip-build
```

Equivalent env-only form (`NAC_RT_STREAM_PORTS` is the exact var to set if you
want explicit control without a CLI flag):

```sh
NAC_RT_STREAM_PORTS=5555-5557 NAC_RT_APPS=a,b \
  NAC_RT_STREAM_NAMES="5555=hmi,5556=media,5557=radio" \
  ./run-visible-emu.sh --mode combined --scale 2 --skip-build
```

`--port-range 5555-5557` is also accepted. `run_visible_emu.py` prints the
bound ports and stream names, and puts these in the launcher env:

* `NAC_RT_MODE=combined`
* `NAC_RT_PORT=<first bound port>` (primary/HMI base; backwards-compatible)
* `NAC_RT_PORTS=<comma list of all bound ports>`
* `NAC_RT_HMI_PORT=<first bound port>` and
  `NAC_RT_APP_PORT_BASE=<second bound port>` (combined mode only)
* `NAC_RT_STREAM_NAMES`, `NAC_RT_VIEW_MODE`, `NAC_RT_CLICK_TRANSFORM` when set
* everything already in `os.environ` (including `NAC_RT_APPS`)

`tools/qemu_rt3.py` (patched at 22:10 by another agent) now accepts
`combined` in its `NAC_RT_MODE` validation and forwards `APPS`, `HMI_PORT`,
`APP_PORT_BASE`, `REGREPLY*` into the guest via `guest_entry_command()`.
Before that patch it rejected the mode — if you see
`NAC_RT_MODE must be portal, probe, hmi, app, or combined`, re-check that
file's whitelist/validation.

### Runtime automation

From a witness, switch focus with `server.set_focus("media")`, capture
evidence with `server.dump_stream_frames("/tmp/evidence")`, and send
WHD-space clicks with `server.queue_input(1, 400, 300)` (routed to the
focused app at `lx=80`). Until the sidebars are confirmed against real
guests, use `NAC_RT_VIEW_MODE=replace` to see one app's full frame.

## 10. Pure-Python self-test (no QEMU)

The self-test is `run_self_test()` in `tools/nac_multistream.py`. It builds
synthetic 1920x720 NACF frames with distinctive colours (hmi: RED sidebars /
BLUE centre, app: GREEN), feeds them over real loopback sockets through
`ViewerServer`, and asserts compositing, click routing, disconnect isolation,
evidence helpers, replace mode, scaling, `NAC_RT_CLICK_TRANSFORM=none`, and
single-port legacy behaviour.

Command:

```sh
cd /Users/marko/Documents/peugeot && PYTHONDONTWRITEBYTECODE=1 python3 tools/nac_multistream.py
```

or the `-c` form:

```sh
cd /Users/marko/Documents/peugeot && PYTHONDONTWRITEBYTECODE=1 python3 -c \
  "import sys; sys.path.insert(0,'tools'); from nac_multistream import run_self_test; run_self_test()"
```

Passing output (49 assertions, also passes under `/usr/bin/python3` 3.9.6):

```
PASS multi-stream server bound two named listeners
PASS stream_frames exposes both raw frames
PASS latest_frame == composited_frame == 1920x720 WHD
PASS composited frame has .pixels/.width/.height
PASS left sidebar [0,320) comes from hmi (RED)
PASS right sidebar [1600,1920) comes from hmi (RED)
PASS centre [320,1600) comes from focused app (GREEN)
PASS server.focus tracks set_focus('app0')
PASS disabled app falls back to hmi centre (BLUE)
PASS re-enabled app restores centre (GREEN)
PASS queue_input accepted a centre click
PASS received exactly 1 NACI record(s) (13 bytes)
PASS click (400,300) routes to app0 with lx=80, ly=300, NACI unchanged: (b'NACI', 1, 80, 300)
PASS hmi stream received no input
PASS queue_input accepted a sidebar click
PASS received exactly 1 NACI record(s) (13 bytes)
PASS click (100,200) routes to hmi with coordinates unchanged: (b'NACI', 1, 100, 200)
PASS app0 stream received no input
PASS queue_click_burst accepted a centre click
PASS received exactly 3 NACI record(s) (39 bytes)
PASS burst keeps 3 packets in move/press/release order at lx=80: [(b'NACI', 0, 80, 300), (b'NACI', 1, 80, 300), (b'NACI', 2, 80, 300)]
PASS queue_click_stream accepted an explicit-target event
PASS received exactly 1 NACI record(s) (13 bytes)
PASS queue_click_stream sends verbatim stream-local coordinates: (b'NACI', 2, 80, 300)
PASS queue_click_burst_stream accepted a targeted burst
PASS received exactly 3 NACI record(s) (39 bytes)
PASS targeted burst preserves move/press/release ordering
PASS app0 disconnect leaves hmi connected and composite alive
PASS server.save_ppm dumps the composited frame
PASS server.save_png writes a valid PNG signature
PASS dump_stream_frames captures every raw stream plus the composite
PASS dump_stream_frames writes manifest.json
PASS received exactly 1 NACI record(s) (13 bytes)
PASS NAC_RT_CLICK_TRANSFORM=none keeps centre x=400 (no -320): (b'NACI', 1, 400, 300)
PASS replace mode shows the focused app's full 1920x720 frame
PASS non-WHD hmi (800x480) rescaled into a 1920x720 composite
PASS scaled hmi sidebars stay RED
PASS 1280x720 content-local app pasted into centre
PASS single-port --port alias stays single-stream
PASS single-port latest_frame is the raw 5x3 frame, unchanged
PASS single-port composited_frame/stream_frames['hmi'] alias latest_frame
PASS single-port queue_input accepted
PASS received exactly 1 NACI record(s) (13 bytes)
PASS single-port queue_input keeps original map_input semantics (4,2): (b'NACI', 1, 4, 2)
PASS single-port queue_click_burst accepted
PASS received exactly 3 NACI record(s) (39 bytes)
PASS single-port burst keeps 3 ordered packets unchanged: [(b'NACI', 0, 1, 1), (b'NACI', 1, 1, 1), (b'NACI', 2, 1, 1)]
PASS module-level save_ppm/save_png helpers present
PASS WHD zone boundaries [0,320)/[320,1600)/[1600,1920) are exact

MULTISTREAM SELF-TEST PASS: 49 assertions, 0 QEMU, 0 guest .so, synthetic NACF frames only
```

## 11. Honest limitations / not verified without QEMU

* **No QEMU run.** No real guest binary, no `libNacStreamBridge.so`, no
  `prepare_rt.py` and no `.so` build were executed (explicitly out of scope).
  All verification is host-side pure Python with synthetic NACF frames.
* Whether the real HMI frame actually contains sidebar art at `x<320` /
  `x>=1600`, and whether real app processes emit 1280x720 content-local or
  1920x720 full frames, is **unverified**. That determines whether
  `NAC_RT_CLICK_TRANSFORM` should be `subtract320` or `none` and whether the
  `compose` crop rule is right; `replace` mode exists as a fallback.
* Guest-side per-process `NAC_RT_STREAM` assignment is now implemented by the
  `startup` agent in `emulator-rt/guest/rt-start.sh` (`combined)` branch) and
  `tools/qemu_rt3.py` was patched to forward the new env names — both are
  **outside this task's write scope** and were not edited here. The port
  contract was verified by reading those files (§9), but no live guest has
  connected yet; a combined run will show black sidebars/centre until the
  guests actually connect to 5555/5556/....
* The Tk/AppKit frontends were not exercised with a live multi-stream guest;
  `run_viewer`/`run_native_viewer` were verified to consume
  `server.latest_frame` as a normal `Frame`, and the launch flow was verified
  with a simulated (monkeypatched) witness, but not with a real desktop window.
* `itemgetter`-based scaling is deterministic but stretches aspect ratio
  (documented). Frames larger than 4096 px or >24 MB are still rejected by
  the unchanged `FrameParser` limits.

## 12. Combined-lane integration verification (host side, still no QEMU)

Simulated `run_visible_emu.main()` with `subprocess.Popen`,
`run_native_viewer` and `run_viewer` monkeypatched (so no QEMU / no swiftc /
no Tk window). All passed:

```
combined_default_ports({})                         -> [5555, 5556]
combined_default_ports({'NAC_RT_APPS':'a,b'})     -> [5555, 5556, 5557]
combined_default_ports({'NAC_RT_PORT':'6000',
                        'NAC_RT_APPS':'a,b'})      -> [6000, 6001, 6002]
combined_default_ports({'NAC_RT_HMI_PORT':'7000',
   'NAC_RT_APP_PORT_BASE':'8000','NAC_RT_APPS':'a,b,c'}) -> [7000,8000,8001,8002]

--mode combined (no --ports):  streams=['hmi','app0'] ports=5555,5556
  NAC_RT_MODE=combined NAC_RT_PORT=5555 NAC_RT_PORTS=5555,5556
  NAC_RT_HMI_PORT=5555 NAC_RT_APP_PORT_BASE=5556
NAC_RT_APPS=a,b + --mode combined (no --ports):
  streams=['hmi','app0','app1'] ports=5555,5556,5557
BOOT-LANE.md invocation (--ports 5555-5557 --stream-names 5555=hmi,5556=media,5557=radio):
  streams=['hmi','media','radio'] ports=5555,5556,5557
NAC_RT_MODE=combined env default (no --mode flag): accepted, 2 listeners
legacy --mode hmi: single port, streams=['hmi'] (unchanged)
ALL COMBINED-MODE CHECKS PASS
```

The 49-assertion compositor self-test and the 4 `test_rt_viewer.py` unit tests
also still pass after these changes, under both `python3` 3.15 and
`/usr/bin/python3` 3.9.6.
