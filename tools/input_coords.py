"""Deterministic pointer -> guest-frame coordinate mapping for host viewers.

The viewer window is a *display* of a guest frame.  The display may be a
different size than the frame and, when its aspect ratio differs, the frame is
letterboxed (aspect-preserving "contain").  A mouse position must be converted
back to the guest frame pixel the operator actually pointed at.

All arithmetic here is integer/rational: no floating point, no platform
rounding, no randomness.  Coordinates are view-local integers with the origin
at the top-left (AppKit flipped view / Tk canvas / browser CSS pixels).

Two regions exist for an aspect-preserving fit:

    view (vw x vh)
    +--------------------------------+
    |            top bar             |
    +-------------+------------------+
    |  left bar   |   frame content  |  right bar
    +-------------+------------------+
    |           bottom bar           |
    +--------------------------------+

A press inside a bar is *not* a guest click and must be rejected by the
caller.  Moves during a held drag are still mapped to the nearest edge pixel,
so a drag that leaves the content does not jump back to (0, 0).

The content rectangle uses the largest integer rectangle that fits the view
with the frame's aspect ratio.  When the dimensions do not divide exactly the
extra pixel goes to the bottom/right bar (``(vw - cw) // 2`` and
``floor`` for the content size), matching the display code in
``tools/rt_viewer_mac.swift``.
"""

MODES = ("contain", "stretch")


def _positive_int(name, value):
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError("%s must be an int, got %r" % (name, value))
    if value <= 0:
        raise ValueError("%s must be positive, got %r" % (name, value))
    return value


def content_rect(view_width, view_height, frame_width, frame_height):
    """Return the integer ``(x, y, width, height)`` of an aspect-fit frame.

    ``contain``: the frame is scaled down (or up) as far as needed to fit the
    view while keeping its aspect ratio; unused space is black bars.
    ``stretch`` mode does not use this helper.
    """
    vw = _positive_int("view_width", view_width)
    vh = _positive_int("view_height", view_height)
    fw = _positive_int("frame_width", frame_width)
    fh = _positive_int("frame_height", frame_height)

    # scale_w <= scale_h  <=>  vw/fw <= vh/fh  <=>  vw*fh <= vh*fw
    if vw * fh <= vh * fw:
        cw = vw
        ch = max(1, cw * fh // fw)
    else:
        ch = vh
        cw = max(1, ch * fw // fh)
    return ((vw - cw) // 2, (vh - ch) // 2, cw, ch)


def map_pointer(x, y, view_width, view_height, frame_width, frame_height,
                mode="contain"):
    """Map one view-local pointer position to a frame pixel.

    Returns ``(frame_x, frame_y, inside)`` where ``inside`` is False when the
    pointer is outside the frame content (a letterbox bar) or outside the view.
    ``frame_x``/``frame_y`` are always clamped into the frame, so a caller that
    is tracking a held drag can send the nearest-edge coordinate.

    Corner-based nearest-pixel rule (the same rule the compositor uses):

        frame_x = floor((x - content_x) * frame_width / content_width)

    This is exact for identity mapping and never depends on float rounding.
    """
    vw = _positive_int("view_width", view_width)
    vh = _positive_int("view_height", view_height)
    fw = _positive_int("frame_width", frame_width)
    fh = _positive_int("frame_height", frame_height)
    if mode not in MODES:
        raise ValueError("mode must be one of %s, got %r" % (MODES, mode))
    if not isinstance(x, int) or isinstance(x, bool):
        raise TypeError("x must be an int, got %r" % (x,))
    if not isinstance(y, int) or isinstance(y, bool):
        raise TypeError("y must be an int, got %r" % (y,))

    if mode == "stretch":
        cx, cy, cw, ch = 0, 0, vw, vh
        inside = 0 <= x < vw and 0 <= y < vh
    else:
        cx, cy, cw, ch = content_rect(vw, vh, fw, fh)
        inside = cx <= x < cx + cw and cy <= y < cy + ch

    gx = (x - cx) * fw // cw
    gy = (y - cy) * fh // ch
    if gx < 0:
        gx = 0
    elif gx >= fw:
        gx = fw - 1
    if gy < 0:
        gy = 0
    elif gy >= fh:
        gy = fh - 1
    return gx, gy, inside
