#!/usr/bin/env python3
"""Pure-Python WHD multi-stream compositor and name/port helpers for the NAC
real-time viewer.

This module has **no sockets, no Tk and no third-party dependencies**. It only
turns raw RGB24 ``(width, height, pixels)`` triples into one 1920x720 WHD
frame. ``rt_viewer.ViewerServer`` owns all I/O and calls :func:`compose`.

Geometry (notes/NAC-CAROUSEL-INPUT-ABI.md, notes/EMULATION.md and the guest
bridge ``nac_stream_bridge.c``):

* WHD display = 1920x720.
* Content area = x in [320,1600), i.e. 1280x720.
* Left sidebar = x in [0,320); right sidebar = x in [1600,1920).

Deterministic scaling
---------------------
A stream whose frame is not 1920x720 is rescaled to the target with
**nearest-neighbour, corner-based integer mapping**::

    sx = min(src_w - 1, dx * src_w // dst_w)
    sy = min(src_h - 1, dy * src_h // dst_h)

No aspect ratio is preserved (independent x/y stretch); no filtering, no
randomness, no external library. Pillow is *not* required: the scaler uses
``operator.itemgetter`` so the per-row gather runs in C (~30 ms for a full
800x480 -> 1920x720 rescale). Frames already at the target size are returned
verbatim (zero cost, which is the normal WHD case).

For the centre region a focused app frame is interpreted as follows, so both
stream conventions work without configuration:

* 1280x720 (content-local) -> pasted verbatim into x=[320,1600).
* 1920x720 (full WHD frame) -> its own content columns [320,1600) are cropped.
* anything else -> nearest-neighbour rescaled to exactly 1280x720.
"""

from functools import lru_cache
from operator import itemgetter
import os

WHD_WIDTH = 1920
WHD_HEIGHT = 720
CONTENT_X0 = 320
CONTENT_X1 = 1600
CONTENT_WIDTH = CONTENT_X1 - CONTENT_X0  # 1280

BASE_PORT = 5555
DEFAULT_PORTS = (5555, 5556, 5557)
VIEW_MODES = ("composite", "replace")
CLICK_TRANSFORMS = ("subtract320", "none")


# --------------------------------------------------------------------------
# Stream naming / port / env helpers
# --------------------------------------------------------------------------

def default_stream_name(port, index=0):
    """Convention: 5555 -> 'hmi', 5556 -> 'app0', 5557 -> 'app1', ...

    Ports in the NAC convention range (5555..5571) get a port-derived name.
    Anything else -- notably the ephemeral port 0 used by the self-tests and
    arbitrary port ranges -- falls back to an index-based name (index 0 ->
    'hmi', index 1 -> 'app0', ...), which keeps names stable and always gives
    a sidebar source. A single-port legacy server always names its one stream
    ``hmi`` regardless of the port (see ViewerServer).
    """
    if port == BASE_PORT:
        return "hmi"
    if BASE_PORT < port <= BASE_PORT + 16:
        return "app%d" % (port - BASE_PORT - 1)
    return "hmi" if index == 0 else "app%d" % (index - 1)


def parse_ports(text):
    """Parse a port list/range string into a list of ints.

    Accepted: ``"5555,5556,5557"``, ``"5555-5557"``, ``"5555:5557"``,
    ``"5555 5556 5557"``, ``"[5555,5556]"``, or a single ``"5555"``.
    Ranges are inclusive at both ends. Duplicates are rejected.
    """
    if text is None:
        return None
    cleaned = str(text).strip().strip("[]()")
    if not cleaned:
        return None
    tokens = [t for t in cleaned.replace(",", " ").replace(":", "-").split() if t]
    ports = []
    for token in tokens:
        if "-" in token:
            a, b = token.split("-", 1)
            lo, hi = int(a), int(b)
            if hi < lo:
                raise ValueError("port range end is before start: %r" % token)
            ports.extend(range(lo, hi + 1))
        else:
            ports.append(int(token))
    for p in ports:
        if not 0 <= p <= 65535:
            raise ValueError("port out of 0..65535: %d" % p)
    # Port 0 means "OS picks a free port"; several 0s are legitimate. Concrete
    # duplicates would bind the same listener twice and are rejected.
    concrete = [p for p in ports if p != 0]
    if len(set(concrete)) != len(concrete):
        raise ValueError("duplicate ports in %r" % text)
    return ports


def expand_port_range(spec):
    """Expand ``port_range`` into a list of ports.

    * ``(start, stop)`` / ``[start, stop]`` -> inclusive integer range.
    * ``"5555-5557"`` (or any :func:`parse_ports` string) -> list.
    * ``int n`` -> the first ``n`` consecutive ports from 5555.
    * a ``range``/list/tuple of ints -> list of those ints.
    """
    if spec is None:
        return None
    if isinstance(spec, str):
        return parse_ports(spec)
    if isinstance(spec, range):
        return list(spec)
    if isinstance(spec, int):
        if spec < 1:
            raise ValueError("port_range count must be >= 1")
        return list(range(BASE_PORT, BASE_PORT + spec))
    if isinstance(spec, (list, tuple)):
        if len(spec) == 2 and all(isinstance(v, int) for v in spec):
            return list(range(spec[0], spec[1] + 1))
        return list(spec)
    raise TypeError("unsupported port_range: %r" % (spec,))


def parse_name_map(text):
    """Parse ``NAC_RT_STREAM_NAMES`` -> ``{port: name}``.

    Example: ``"5555=hmi,5556=media,5557=nav"``. Duplicate *names* are
    rejected (two ports cannot both be the sidebar source).
    """
    names = {}
    if not text:
        return names
    for item in str(text).split(","):
        item = item.strip()
        if not item:
            continue
        if "=" not in item:
            raise ValueError("NAC_RT_STREAM_NAMES entry needs port=name: %r" % item)
        port_text, name = item.split("=", 1)
        port = int(port_text.strip())
        name = name.strip()
        if not 0 <= port <= 65535 or not name:
            raise ValueError("bad NAC_RT_STREAM_NAMES entry: %r" % item)
        names[port] = name
    if len(set(names.values())) != len(names):
        raise ValueError("duplicate stream names in NAC_RT_STREAM_NAMES")
    return names


def env_name_map():
    return parse_name_map(os.environ.get("NAC_RT_STREAM_NAMES"))


def env_ports():
    """Optional ``NAC_RT_STREAM_PORTS`` list (only when set and non-empty)."""
    return parse_ports(os.environ.get("NAC_RT_STREAM_PORTS"))


def combined_default_ports(env=None, hmi_override=None):
    """Default listener ports for ``NAC_RT_MODE=combined`` (no --ports given).

    Mirrors the guest combined lane in ``emulator-rt/guest/rt-start.sh`` and
    ``notes/BOOT-LANE.md`` exactly::

        hmi      = NAC_RT_HMI_PORT | NAC_RT_PORT | 5555
        app_base = NAC_RT_APP_PORT_BASE | hmi+1
        app n    = app_base + n - 1,  n = 1..len(NAC_RT_APPS) (default 1 app)

    So the default result is ``[5555, 5556]`` (HMI + one MediaApp), and with
    ``NAC_RT_APPS=a,b`` it is ``[5555, 5556, 5557]``. ``hmi_override`` lets the
    caller supply an explicit ``--port`` value as the HMI port.
    """
    source = dict(os.environ if env is None else env)

    def _port(name, default):
        try:
            value = int(source.get(name, ""))
        except (TypeError, ValueError):
            return default
        return value if 1 <= value <= 65535 else default

    if hmi_override is not None and 1 <= int(hmi_override) <= 65535:
        hmi = int(hmi_override)
    else:
        hmi = _port("NAC_RT_HMI_PORT", None)
        if hmi is None:
            hmi = _port("NAC_RT_PORT", None)
        if hmi is None:
            hmi = BASE_PORT
    base = _port("NAC_RT_APP_PORT_BASE", hmi + 1)
    apps = [a for a in (source.get("NAC_RT_APPS") or "").split(",") if a.strip()]
    n_apps = len(apps) or 1
    ports = [hmi] + [base + i for i in range(n_apps)]
    if any(not 1 <= p <= 65535 for p in ports) or len(set(ports)) != len(ports):
        raise ValueError("combined default ports invalid: %r" % (ports,))
    return ports


def combined_app_count(env=None):
    """Number of app processes the guest combined lane will launch."""
    source = dict(os.environ if env is None else env)
    apps = [a for a in (source.get("NAC_RT_APPS") or "").split(",") if a.strip()]
    if len(apps) == 1 and apps[0].strip().lower() in ("auto", "ondemand"):
        # Tile-router lane: no app starts at boot, but every app stream
        # (ports 5556..5561) must still have a listener before boot.
        return 6
    return len(apps) or 1


def env_view_mode():
    mode = (os.environ.get("NAC_RT_VIEW_MODE") or "composite").strip().lower()
    if mode not in VIEW_MODES:
        raise ValueError("NAC_RT_VIEW_MODE must be one of %s" % (VIEW_MODES,))
    return mode


def env_click_transform():
    value = (os.environ.get("NAC_RT_CLICK_TRANSFORM") or "subtract320").strip().lower()
    if value in ("none", "off", "identity", "0", "false"):
        return "none"
    if value in ("subtract320", "subtract", "offset", "content", "320", "default"):
        return "subtract320"
    raise ValueError("NAC_RT_CLICK_TRANSFORM must be 'subtract320' or 'none'")


def zone_for_x(x):
    """Return 'left', 'content' or 'right' for a WHD frame-space x."""
    if x < CONTENT_X0:
        return "left"
    if x >= CONTENT_X1:
        return "right"
    return "content"


def transform_click_x(x, transform="subtract320"):
    """Apply the centre-click x transform (px -> content-local lx)."""
    if zone_for_x(x) == "content" and transform == "subtract320":
        return x - CONTENT_X0
    return x


# --------------------------------------------------------------------------
# Deterministic RGB24 scaling / cropping / compositing
# --------------------------------------------------------------------------

@lru_cache(maxsize=64)
def _row_getter(src_w, dst_w):
    """Cached itemgetter that gathers one destination row from a source row."""
    offsets = []
    for dx in range(dst_w):
        base = min(src_w - 1, dx * src_w // dst_w) * 3
        offsets.extend((base, base + 1, base + 2))
    return itemgetter(*offsets)


def nearest_scale(pixels, src_w, src_h, dst_w, dst_h):
    """Rescale RGB24 ``pixels`` to exactly ``(dst_w, dst_h)``.

    Corner-based nearest neighbour (see module docstring). Identity when the
    source is already the target size. ``pixels`` must be ``src_w*src_h*3``
    bytes; no validation beyond the identity fast path is performed.
    """
    if (src_w, src_h) == (dst_w, dst_h):
        return pixels
    if dst_w <= 0 or dst_h <= 0 or src_w <= 0 or src_h <= 0:
        raise ValueError("frame dimensions must be positive")
    getter = _row_getter(src_w, dst_w)
    src_stride = src_w * 3
    rows = []
    for dy in range(dst_h):
        sy = min(src_h - 1, dy * src_h // dst_h)
        src_row = pixels[sy * src_stride:(sy + 1) * src_stride]
        rows.append(bytes(getter(src_row)))
    return b"".join(rows)


def crop(pixels, src_w, src_h, x0, y0, x1, y1):
    """Crop the inclusive-exclusive rect ``[x0,x1) x [y0,y1)`` to RGB24."""
    x0 = max(0, min(src_w, x0))
    x1 = max(0, min(src_w, x1))
    y0 = max(0, min(src_h, y0))
    y1 = max(0, min(src_h, y1))
    if x1 <= x0 or y1 <= y0:
        return b""
    if (x0, y0, x1, y1) == (0, 0, src_w, src_h):
        return pixels
    stride = src_w * 3
    rows = []
    for y in range(y0, y1):
        rows.append(pixels[y * stride + x0 * 3:y * stride + x1 * 3])
    return b"".join(rows)


def normalize(triple, dst_w, dst_h):
    """``(w,h,pixels)`` or ``None`` -> ``(dst_w,dst_h,pixels)`` or ``None``."""
    if triple is None:
        return None
    w, h, pixels = triple
    return (dst_w, dst_h, nearest_scale(pixels, w, h, dst_w, dst_h))


def center_region(triple):
    """Return 1280x720 RGB24 bytes for the focused app's centre content.

    See the module docstring for the 1280x720 / 1920x720 / other rules.

    Real-app evidence (evidence/r18/app-live.png): the stock app binary renders
    its 1280x720 content at the LEFT EDGE of its 1920x720 pbuffer (MediaApp:
    OPTIONS at x~110, SOURCES at x~1165, content ends at x=1279). In the car
    the winston compositor places that zone surface at x=320; here the host
    viewer supplies that placement. So a full-frame app stream is cropped
    0..1280 and placed at [320,1600), NOT cropped 320..1600.
    """
    if triple is None:
        return None
    w, h, pixels = triple
    if (w, h) == (WHD_WIDTH, WHD_HEIGHT):
        # Full-frame app stream: its own content starts at x=0 (see above).
        return crop(pixels, w, h, 0, 0, CONTENT_WIDTH, WHD_HEIGHT)
    return nearest_scale(pixels, w, h, CONTENT_WIDTH, WHD_HEIGHT)


def compose(hmi, center, view_mode="composite"):
    """Build one 1920x720 WHD frame.

    Parameters
    ----------
    hmi : ``(w,h,pixels)`` or ``None``
        The full-screen HMI stream. Supplies both sidebars and (when there is
        no focused app) the centre.
    center : ``(w,h,pixels)`` or ``None``
        The focused app stream. ``None`` means "no focused app: use hmi for
        the centre too".
    view_mode : ``"composite"`` (default) or ``"replace"``
        ``composite`` -> sidebars from hmi, centre from ``center`` (or hmi).
        ``replace``  -> the focused app's *whole* 1920x720 frame (or hmi if
        there is no focused app), with no sidebar compositing.

    Returns ``(1920, 720, pixels)`` or ``None`` when there is no source frame
    at all. Missing regions are black (zero bytes).
    """
    if view_mode not in VIEW_MODES:
        raise ValueError("view_mode must be one of %s" % (VIEW_MODES,))

    if view_mode == "replace":
        source = normalize(center, WHD_WIDTH, WHD_HEIGHT)
        if source is None:
            source = normalize(hmi, WHD_WIDTH, WHD_HEIGHT)
        if source is None:
            return None
        return (WHD_WIDTH, WHD_HEIGHT, source[2])

    hmi_full = normalize(hmi, WHD_WIDTH, WHD_HEIGHT)
    if hmi_full is None:
        if center is None:
            return None
        hmi_full = (WHD_WIDTH, WHD_HEIGHT, bytes(WHD_WIDTH * WHD_HEIGHT * 3))
    out = bytearray(hmi_full[2])  # sidebars + hmi centre already in place

    app_center = center_region(center)
    if app_center is not None:
        stride = WHD_WIDTH * 3
        centre_stride = CONTENT_WIDTH * 3
        for y in range(WHD_HEIGHT):
            row = y * stride
            out[row + CONTENT_X0 * 3:row + CONTENT_X1 * 3] = \
                app_center[y * centre_stride:(y + 1) * centre_stride]
    return (WHD_WIDTH, WHD_HEIGHT, bytes(out))


# --------------------------------------------------------------------------
# Pure-Python self-test (no QEMU, no guest, no .so, no network beyond loopback)
# --------------------------------------------------------------------------

def run_self_test(verbose=True):
    """Feed synthetic NACF frames through ViewerServer and assert everything.

    Run directly::

        python3 tools/nac_multistream.py

    or::

        python3 -c "import sys; sys.path.insert(0,'tools'); \\
            from nac_multistream import run_self_test; run_self_test()"

    Uses real loopback sockets and the real NACF/NACI wire structs, but never
    starts QEMU. Returns the number of assertions passed.
    """
    # Lazy import: rt_viewer imports this module, so importing it at module
    # scope would be circular. By call time rt_viewer is either already loaded
    # or loads cleanly against the fully-initialised compositor module.
    import select
    import socket
    import tempfile
    import time
    from pathlib import Path

    from rt_viewer import FRAME_HEADER, INPUT_PACKET, ViewerServer, save_ppm, save_png

    RED = b"\xff\x00\x00"
    GREEN = b"\x00\xff\x00"
    BLUE = b"\x00\x00\xff"
    YELLOW = b"\xff\xff\x00"
    checks = []

    def check(condition, message):
        if not condition:
            raise AssertionError("SELF-TEST FAIL: " + message)
        checks.append(message)
        if verbose:
            print("PASS " + message, flush=True)

    def solid(colour, w, h, zones=()):
        px = bytearray(colour * (w * h))
        for x0, x1, c in zones:
            for y in range(h):
                row = y * w * 3
                px[row + x0 * 3:row + x1 * 3] = c * (x1 - x0)
        return bytes(px)

    def pixel(frame, x, y):
        i = (y * frame.width + x) * 3
        return bytes(frame.pixels[i:i + 3])

    def packet(seq, w, h, pixels):
        return FRAME_HEADER.pack(b"NACF", seq, w, h, len(pixels)) + pixels

    def wait_for(server, predicate, timeout=3.0):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            server.poll()
            if predicate():
                return
            time.sleep(0.004)
        raise AssertionError("SELF-TEST FAIL: timed out: " + server.status())

    def read_naci(sock, count, timeout=1.5):
        got = b""
        deadline = time.monotonic() + timeout
        while len(got) < count * INPUT_PACKET.size and time.monotonic() < deadline:
            readable, _, _ = select.select([sock], [], [], 0.05)
            if readable:
                try:
                    chunk = sock.recv(4096)
                except (BlockingIOError, OSError):
                    chunk = b""
                if not chunk:
                    break
                got += chunk
        check(len(got) == count * INPUT_PACKET.size,
              "received exactly %d NACI record(s) (%d bytes)" % (count, len(got)))
        return list(INPUT_PACKET.iter_unpack(got))

    def assert_idle(sock, label):
        readable, _, _ = select.select([sock], [], [], 0.06)
        check(not readable, "%s received no input" % label)

    HMI = solid(RED, WHD_WIDTH, WHD_HEIGHT, [(CONTENT_X0, CONTENT_X1, BLUE)])
    APP = solid(GREEN, WHD_WIDTH, WHD_HEIGHT)
    # Real app pbuffers are 1920x720 but their 1280x720 content starts at x=0
    # (evidence/r18/app-live.png). The BLUE strip at [320,1920) makes a wrong
    # 320..1600 crop visible: WHD 400 must come from app x=80 (GREEN), not
    # app x=400 (BLUE).
    APP_LEFT = solid(GREEN, WHD_WIDTH, WHD_HEIGHT, [(CONTENT_X0, WHD_WIDTH, BLUE)])

    def make_multi(**kwargs):
        """Two streams on ephemeral ports, named hmi + app0."""
        kw = dict(ports=[0, 0], names=["hmi", "app0"])
        kw.update(kwargs)
        server = ViewerServer(**kw)
        ports = server.stream_ports
        peers = {}
        try:
            for name in ("hmi", "app0"):
                s = socket.create_connection(("127.0.0.1", ports[name]), timeout=2)
                s.settimeout(2.0)
                peers[name] = s
            return server, peers
        except BaseException:
            for s in peers.values():
                s.close()
            server.close()
            raise

    def feed(server, peers, frames):
        # A 1920x720 RGB24 frame is 4.1 MB: send in chunks and let the server
        # drain between them, exactly as the real viewer's poll loop does.
        server.poll()  # accept every listener first
        for name, (seq, w, h, px) in frames.items():
            blob = memoryview(packet(seq, w, h, px))
            sock = peers[name]
            for off in range(0, len(blob), 256 * 1024):
                sock.sendall(blob[off:off + 256 * 1024])
                server.poll()
        wait_for(server, lambda: all(server.stream_frames.get(n) is not None
                                     for n in frames))

    # ---- 1. compositing: sidebars from hmi, centre from focused app --------
    server, peers = make_multi()
    try:
        feed(server, peers, {"hmi": (1, WHD_WIDTH, WHD_HEIGHT, HMI),
                             "app0": (2, WHD_WIDTH, WHD_HEIGHT, APP_LEFT)})
        check(server.multi and server.streams == ["hmi", "app0"],
              "multi-stream server bound two named listeners")
        check(set(server.stream_frames) == {"hmi", "app0"}
              and server.stream_frames["hmi"].width == WHD_WIDTH,
              "stream_frames exposes both raw frames")
        server.set_focus("app0")
        f = server.latest_frame
        check(f is server.composited_frame and (f.width, f.height) == (WHD_WIDTH, WHD_HEIGHT),
              "latest_frame == composited_frame == 1920x720 WHD")
        check(hasattr(f, "pixels") and hasattr(f, "width") and hasattr(f, "height"),
              "composited frame has .pixels/.width/.height")
        check(pixel(f, 10, 100) == RED, "left sidebar [0,320) comes from hmi (RED)")
        check(pixel(f, 1700, 100) == RED, "right sidebar [1600,1920) comes from hmi (RED)")
        check(pixel(f, 400, 300) == GREEN, "centre [320,1600) comes from focused app (GREEN)")
        check(pixel(f, 330, 300) == GREEN,
              "full-frame app cropped from x=0 (WHD 330 == app x=10 GREEN, "
              "not the BLUE strip at app x>=320)")
        check(server.focus == "app0", "server.focus tracks set_focus('app0')")

        server.set_stream_enabled("app0", False)
        check(pixel(server.latest_frame, 400, 300) == BLUE,
              "disabled app falls back to hmi centre (BLUE)")
        server.set_stream_enabled("app0", True)
        check(pixel(server.latest_frame, 400, 300) == GREEN,
              "re-enabled app restores centre (GREEN)")

        # ---- 2. click routing + NACI wire format --------------------------
        check(server.queue_input(1, 400, 300), "queue_input accepted a centre click")
        server.poll()
        rec = read_naci(peers["app0"], 1)[0]
        check(rec[0] == b"NACI" and rec[1] == 1 and rec[2] == 80 and rec[3] == 300,
              "click (400,300) routes to app0 with lx=80, ly=300, NACI unchanged: %r" % (rec,))
        assert_idle(peers["hmi"], "hmi stream")

        check(server.queue_input(1, 100, 200), "queue_input accepted a sidebar click")
        server.poll()
        rec = read_naci(peers["hmi"], 1)[0]
        check(rec[0] == b"NACI" and rec[1] == 1 and rec[2] == 100 and rec[3] == 200,
              "click (100,200) routes to hmi with coordinates unchanged: %r" % (rec,))
        assert_idle(peers["app0"], "app0 stream")

        check(server.queue_click_burst(400, 300, gap_ms=10.0),
              "queue_click_burst accepted a centre click")
        recs = read_naci(peers["app0"], 3)
        check([r[1] for r in recs] == [0, 1, 2] and all(r[2] == 80 and r[3] == 300 for r in recs),
              "burst keeps 3 packets in move/press/release order at lx=80: %r" % (recs,))

        check(server.queue_click_stream("app0", 80, 300, event=2),
              "queue_click_stream accepted an explicit-target event")
        server.poll()
        rec = read_naci(peers["app0"], 1)[0]
        check(rec[1] == 2 and rec[2] == 80 and rec[3] == 300,
              "queue_click_stream sends verbatim stream-local coordinates: %r" % (rec,))
        check(server.queue_click_burst_stream("app0", 80, 300, gap_ms=10.0),
              "queue_click_burst_stream accepted a targeted burst")
        recs = read_naci(peers["app0"], 3)
        check([r[1] for r in recs] == [0, 1, 2] and all(r[2] == 80 for r in recs),
              "targeted burst preserves move/press/release ordering")

        # ---- 3. one stream's disconnect does not kill the others ----------
        peers["app0"].close()
        wait_for(server, lambda: server.stream_frames["hmi"] is not None and server.connected,
                 timeout=2.0)
        check(server.stream_frames["hmi"] is not None and server.connected
              and (server.latest_frame.width, server.latest_frame.height) == (WHD_WIDTH, WHD_HEIGHT),
              "app0 disconnect leaves hmi connected and composite alive")

        # ---- 4. evidence helpers -----------------------------------------
        with tempfile.TemporaryDirectory(prefix="nac-multistream-selftest-") as tmp:
            ppm = Path(tmp) / "composite.ppm"
            png = Path(tmp) / "composite.png"
            server.save_ppm(ppm)
            server.save_png(png)
            check(ppm.read_bytes().startswith(b"P6\n1920 720\n255\n"),
                  "server.save_ppm dumps the composited frame")
            check(png.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"),
                  "server.save_png writes a valid PNG signature")
            manifest = server.dump_stream_frames(Path(tmp) / "evidence")
            check("hmi" in manifest and "app0" in manifest and "_composite" in manifest,
                  "dump_stream_frames captures every raw stream plus the composite")
            check((Path(tmp) / "evidence" / "manifest.json").exists(),
                  "dump_stream_frames writes manifest.json")
    finally:
        for s in peers.values():
            try:
                s.close()
            except OSError:
                pass
        server.close()

    # ---- 5. NAC_RT_CLICK_TRANSFORM=none -----------------------------------
    server, peers = make_multi(click_transform="none")
    try:
        feed(server, peers, {"hmi": (1, WHD_WIDTH, WHD_HEIGHT, HMI),
                             "app0": (2, WHD_WIDTH, WHD_HEIGHT, APP)})
        server.set_focus("app0")
        server.queue_input(1, 400, 300)
        server.poll()
        rec = read_naci(peers["app0"], 1)[0]
        check(rec[2] == 400 and rec[3] == 300,
              "NAC_RT_CLICK_TRANSFORM=none keeps centre x=400 (no -320): %r" % (rec,))
    finally:
        for s in peers.values():
            s.close()
        server.close()

    # ---- 6. NAC_RT_VIEW_MODE=replace --------------------------------------
    server, peers = make_multi(view_mode="replace")
    try:
        feed(server, peers, {"hmi": (1, WHD_WIDTH, WHD_HEIGHT, HMI),
                             "app0": (2, WHD_WIDTH, WHD_HEIGHT, APP)})
        server.set_focus("app0")
        f = server.latest_frame
        check((f.width, f.height) == (WHD_WIDTH, WHD_HEIGHT)
              and pixel(f, 10, 100) == GREEN and pixel(f, 1700, 100) == GREEN
              and pixel(f, 400, 300) == GREEN,
              "replace mode shows the focused app's full 1920x720 frame")
    finally:
        for s in peers.values():
            s.close()
        server.close()

    # ---- 7. deterministic nearest-neighbour scaling -----------------------
    server, peers = make_multi()
    try:
        hmi_small = solid(RED, 800, 480)
        app_content = solid(YELLOW, 1280, 720)
        feed(server, peers, {"hmi": (1, 800, 480, hmi_small),
                             "app0": (2, 1280, 720, app_content)})
        server.set_focus("app0")
        f = server.latest_frame
        check((f.width, f.height) == (WHD_WIDTH, WHD_HEIGHT),
              "non-WHD hmi (800x480) rescaled into a 1920x720 composite")
        check(pixel(f, 10, 100) == RED, "scaled hmi sidebars stay RED")
        check(pixel(f, 400, 300) == YELLOW, "1280x720 content-local app pasted into centre")
    finally:
        for s in peers.values():
            s.close()
        server.close()

    # ---- 8. backwards compatibility: single-port legacy mode --------------
    server = ViewerServer(0)
    small = bytes(range(45))
    peer = None
    try:
        peer = socket.create_connection(("127.0.0.1", server.port), timeout=2)
        peer.settimeout(0.3)
        peer.sendall(packet(7, 5, 3, small))
        wait_for(server, lambda: server.latest_frame is not None)
        f = server.latest_frame
        check(not server.multi, "single-port --port alias stays single-stream")
        check((f.width, f.height, f.sequence) == (5, 3, 7) and f.pixels == small,
              "single-port latest_frame is the raw 5x3 frame, unchanged")
        check(f is server.composited_frame and server.stream_frames["hmi"] is f,
              "single-port composited_frame/stream_frames['hmi'] alias latest_frame")
        check(server.queue_input(1, 2, 1, scale=2), "single-port queue_input accepted")
        server.poll()
        rec = read_naci(peer, 1)[0]
        check(rec[0] == b"NACI" and rec[1] == 1 and rec[2] == 4 and rec[3] == 2,
              "single-port queue_input keeps original map_input semantics (4,2): %r" % (rec,))
        check(server.queue_click_burst(1, 1, gap_ms=10.0),
              "single-port queue_click_burst accepted")
        recs = read_naci(peer, 3)
        check([r[1] for r in recs] == [0, 1, 2] and all(r[2] == 1 and r[3] == 1 for r in recs),
              "single-port burst keeps 3 ordered packets unchanged: %r" % (recs,))
    finally:
        if peer is not None:
            peer.close()
        server.close()

    # ---- 9. helper functions are importable standalone --------------------
    check(save_ppm.__name__ == "save_ppm" and save_png.__name__ == "save_png",
          "module-level save_ppm/save_png helpers present")
    check(zone_for_x(319) == "left" and zone_for_x(320) == "content"
          and zone_for_x(1599) == "content" and zone_for_x(1600) == "right",
          "WHD zone boundaries [0,320)/[320,1600)/[1600,1920) are exact")

    if verbose:
        print("\nMULTISTREAM SELF-TEST PASS: %d assertions, 0 QEMU, 0 guest .so, "
              "synthetic NACF frames only" % len(checks), flush=True)
    return len(checks)


if __name__ == "__main__":
    run_self_test()
