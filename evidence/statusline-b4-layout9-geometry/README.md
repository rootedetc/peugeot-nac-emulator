# B4 layout9 — geometry answers where the status line went

## The shared scene is offset by the content item, not by the carousel

```
NAC_RT_STATUSBAR_SHARED_LAYOUT window=0x1692130 carousel_x=320 \
  carousel_pos=320,0 carousel_size=1280x720 \
  content_pos=-320,0 content_size=1920x720
```

The carousel really is at x=320, but its parent content item sits at **x=-320**,
so in surface coordinates the carousel renders at 0..1280. That is exactly what
the frames show (Music label ending near x=300), and it also puts a left sidebar
child at x=0 at surface -320 (clipped off screen) and a right sidebar child at
x=1600 at surface 1280.

## Row geometry

```
LW depth=2 index=0 item_pos=25,0  in_frame=1  size=190x85  item_z=0
RW depth=1 index=0 item_pos=50,-5 in_frame=0  size=320x85  item_z=0
```

`item_z=0` and `item_window=(nil)` in these rows: they were dumped before the
reparent ran, unlike the 8f run. The RW row is at y=-5, i.e. its top edge is
above the surface.

## Frames

`frame-1920x720-seq5-seq5.png` is the first frame that paints the sidebars:
the right band shows the sidebar's dark panels and cyan separators at x≈1600,
the left band shows the carousel tiles that leaked into it. There is **no text**:
no clock, no temperature. The harness selected seq1 (empty) because its matcher
picked the first candidate rather than the last.

## Next

Place the rows in content coordinates: `item_x = target_surface_x - content_x`
(surface 0 and 1600, content offset -320 → item x 320 and 1920), and clamp y to
`>= 0`. Alternatively reset the content item's x to 0 when taking the shared
layout, which puts the carousel back at 320..1600 and leaves the sidebars at
their factory 0/1600.
