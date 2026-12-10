/* nac_statusbar_crop.h — pure crop/placement geometry for status-bar surfaces
 * in the software compositor (nac_stream_bridge.c, NAC_RT_COMPOSE=1).
 *
 * Root cause (notes/re/sidebar-double-gear-2026-12-10.md): on the shared
 * 1920x720 pbuffer every QQuickWindow is captured FULL-width (comp_store), so
 * the right status bar (role 4, RWHDScreenUILogicZ5.qml — which renders its
 * settingsButton at viewport origin) was blitted by comp_recompose_and_send at
 * fw - srf->w == 0, i.e. over the LEFT sidebar next to the LW notification
 * icon: the owner's "double gear". The 320 px strip crop and the left/right
 * content detection already existed in the QImage grab path
 * (comp_store_qimage); this header pins the same rules as pure, host-testable
 * geometry so comp_store can crop a full-width status-bar snapshot to its real
 * 320 px strip BEFORE storing it — the existing `fw - srf->w` role-4 placement
 * then lands that strip on the right sidebar (x = fw - 320 .. fw) with no
 * second decision point, and narrow status bars keep the legacy placement.
 *
 * Rules (mirroring comp_store_qimage, fail-safe):
 *   - narrow surfaces (w <= NAC_RT_WHD_SIDEBAR) are never cropped; role 4
 *     keeps its right-anchored placement (fw - w), role 3 stays at x = 0 —
 *     byte-identical to the pre-fix behaviour;
 *   - wider surfaces are shared-pbuffer snapshots: keep the 320 px strip that
 *     actually holds the bar's non-black pixels (measured by
 *     nac_statusbar_count_visible + nac_statusbar_side_is_right, default
 *     left), place role 4 at fw - strip and role 3 at 0;
 *   - degenerate input (non-positive sizes, a surface wider than the frame,
 *     non-status-bar roles) returns 0: the caller falls back to the legacy
 *     full blit instead of guessing a crop.
 */
#ifndef NAC_STATUSBAR_CROP_H
#define NAC_STATUSBAR_CROP_H

/* The WHD sidebars are 320 px wide (ScreenAreas.ini [WHD]; NAC_RT_WHD_SIDEBAR
 * in nac_rt_resolution.h, which the bridge includes before this header — the
 * guard keeps this header standalone for the host harness). */
#ifndef NAC_RT_WHD_SIDEBAR
#define NAC_RT_WHD_SIDEBAR 320
#endif

/* comp_surfaces[].role values that are status bars (nac_stream_bridge.c). */
#define NAC_ROLE_BAR_LW 3
#define NAC_ROLE_BAR_RW 4

struct nac_statusbar_crop {
    int src_x;    /* first source column to keep */
    int src_w;    /* kept width, <= NAC_RT_WHD_SIDEBAR */
    int place_x;  /* destination column on the composed frame */
};

/* Count compositor-visible (non-black) pixels of one strip of an RGBA buffer
 * whose rows are `w` pixels apart (packed or not: the caller passes the row
 * pixel pitch of the buffer it hands over). Rows are sampled every row_step,
 * columns every col_step — the same sampling comp_store_qimage uses (8). Any
 * invalid argument is -1 (the caller then keeps the legacy uncropped store). */
static long nac_statusbar_count_visible(const unsigned char *rgba, int w, int h,
                                        int x0, int cw, int row_step, int col_step)
{
    long n = 0;
    int x, y;
    if (!rgba || w <= 0 || h <= 0 || x0 < 0 || cw <= 0 || x0 > w - cw ||
        row_step <= 0 || col_step <= 0)
        return -1;
    for (y = 0; y < h; y += row_step) {
        const unsigned char *row = rgba + (__SIZE_TYPE__)y * w * 4;
        for (x = 0; x < cw; x += col_step) {
            const unsigned char *p = row + (__SIZE_TYPE__)(x0 + x) * 4;
            if (p[0] || p[1] || p[2]) n++;
        }
    }
    return n;
}

/* comp_store_qimage's side rule: the right strip only wins when it is STRICTLY
 * richer in visible pixels; ties and empty strips keep the left/default strip
 * (both bars render at viewport origin on the shared pbuffer). */
static int nac_statusbar_side_is_right(long left_px, long right_px)
{
    return right_px > left_px;
}

/* Crop/placement for one stored status-bar surface of width `srf_w` on a
 * composed frame of width `fw`. Returns 1 and fills *out when a decision was
 * made; returns 0 when the caller must take the legacy path (full uncropped
 * blit, role 4 at fw - w, everything else at 0). */
static int nac_statusbar_crop_role(int role, int srf_w, int fw, int side_is_right,
                                   struct nac_statusbar_crop *out)
{
    int strip;
    if (!out || srf_w <= 0 || fw <= 0) return 0;
    if (role != NAC_ROLE_BAR_LW && role != NAC_ROLE_BAR_RW) return 0;
    if (srf_w <= NAC_RT_WHD_SIDEBAR) {
        /* Native narrow bar: never cropped, legacy placement (unchanged). */
        out->src_x = 0;
        out->src_w = srf_w;
        out->place_x = role == NAC_ROLE_BAR_RW ? fw - srf_w : 0;
        return 1;
    }
    if (srf_w > fw) return 0;   /* wider than the frame: not a snapshot we understand */
    strip = NAC_RT_WHD_SIDEBAR < fw ? NAC_RT_WHD_SIDEBAR : fw;
    out->src_x = side_is_right ? srf_w - strip : 0;
    out->src_w = strip;
    out->place_x = role == NAC_ROLE_BAR_RW ? fw - strip : 0;
    return 1;
}

#endif /* NAC_STATUSBAR_CROP_H */
