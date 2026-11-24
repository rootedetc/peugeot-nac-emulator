/*
 * viv_2d.c — CPU stand-ins for the 12 gco2D_* symbols imported by
 * usr/lib/libwlxs-viv-output.so.
 *
 * The real plugin composites client surfaces onto /dev/fb0 with the Vivante
 * 2D engine: gco2D_SetSource / SetTarget / SetClipping / SetGenericSource /
 * alpha-blend setters record engine state, then gco2D_Blit or
 * gco2D_FilterBlitEx2 executes the blit, gco2D_Flush + gcoHAL_Commit submit it.
 *
 * This shim records that state in g_2d and implements the blit as a CPU copy:
 *   source  = g_2d.source->logical  (a wl_shm_buffer_get_data() pointer for
 *            shm clients, or the CPU pointer passed to gcoSURF_SetBuffer)
 *   target  = g_2d.target->logical  (the mmap'd /dev/fb0 shadow == g_shadow_fb)
 * Format conversion + alpha blend are done per pixel in shim_cpu_blit().
 *
 * gco2D_Flush is a genuine no-op in this libGAL build: @0x36256720 is literally
 * "mov r0,#0; bx lr" — so our no-op matches the stock library exactly.
 *
 * All gceSTATUS returns are 0 (gcvSTATUS_OK).
 */
#include "viv_shim.h"
#include <stdint.h>
#include <string.h>

extern void *memcpy(void *d, const void *s, size_t n);
extern void *memset(void *s, int c, size_t n);

#define ENGINE_OK(g) ((g) == (gco2D)&g_2d)

/* -------------------------------------------------------------------------- */
/* Helpers: per-pixel conversion + blend                                      */
/* -------------------------------------------------------------------------- */
/* Supported source formats observed in the plugin's format switch
 * (@0xff30..0x10044): 210/211/212/300/313/0x12f/0x139 (gceSURF_FORMAT enums).
 * In practice the Qt wl_shm client is WL_SHM_FORMAT_ARGB8888 / XRGB8888, which
 * is byte-identical to our 32bpp shadow, so the fast path is a memcpy.
 * RGB565 (16bpp) clients are expanded to XRGB8888. */
static inline uint32_t rgb565_to_xrgb(uint16_t p) {
    uint32_t r = (p >> 11) & 0x1f, g = (p >> 5) & 0x3f, b = p & 0x1f;
    return 0xff000000u | ((r * 255 / 31) << 16) | ((g * 255 / 63) << 8) | (b * 255 / 31);
}
static inline uint32_t blend_src_over(uint32_t dst, uint32_t src) {
    uint32_t a = src >> 24;
    if (a == 0xff) return src;
    if (a == 0)    return dst;
    uint32_t ia = 255 - a;
    uint32_t dr = (dst >> 16) & 0xff, dg = (dst >> 8) & 0xff, db = dst & 0xff;
    uint32_t sr = (src >> 16) & 0xff, sg = (src >> 8) & 0xff, sb = src & 0xff;
    return 0xff000000u
         | (((sr*a + dr*ia)/255) << 16)
         | (((sg*a + dg*ia)/255) << 8)
         | ((sb*a + db*ia)/255);
}

/* CPU blit of one gcsRECT from src surface to dst (fb shadow) surface.
 * rects are {left,top,right,bottom}.  Stride is in BYTES for both surfaces. */
static void shim_cpu_blit(struct shim_surf *src, struct shim_surf *dst,
                          const gcsRECT *sr, const gcsRECT *dr) {
    if (!src || !dst || !src->logical || !dst->logical) return;
    int w = sr->right - sr->left, h = sr->bottom - sr->top;
    int dw = dr->right - dr->left, dh = dr->bottom - dr->top;
    if (w <= 0 || h <= 0) { w = src->width; h = src->height; }
    if (dw <= 0 || dh <= 0) { dw = w; dh = h; }
    if (w > dw) w = dw;
    if (h > dh) h = dh;
    if (w > src->width || h > src->height) return;

    int src_bpp = (src->format == 300 || src->format == 313) ? 2 : 4; /* RGB565-ish */
    for (int y = 0; y < h; y++) {
        const uint8_t *sp = (const uint8_t *)src->logical
                          + (size_t)(sr->top + y) * (size_t)src->stride
                          + (size_t)sr->left * (size_t)src_bpp;
        uint8_t *dp = (uint8_t *)dst->logical
                    + (size_t)(dr->top + y) * (size_t)dst->stride
                    + (size_t)dr->left * 4;
        for (int x = 0; x < w; x++) {
            uint32_t px;
            if (src_bpp == 2) {
                uint16_t p; memcpy(&p, sp + x*2, 2);
                px = rgb565_to_xrgb(p);
            } else {
                memcpy(&px, sp + x*4, 4);
            }
            uint32_t *out = (uint32_t *)(dp + x*4);
            if (g_2d.alpha_enable) *out = blend_src_over(*out, px);
            else                    *out = px;
        }
    }
}

/* -------------------------------------------------------------------------- */
/* State setters                                                              */
/* -------------------------------------------------------------------------- */

/* gco2D_SetSource(engine, &rect) — plugin @0x5804 / 0x77fc.
 * libGAL @0x362545ec reads r1 as a gcsRECT* (`ldm`-style validation of 4
 * coordinates against 65536).  Record the source rect; source SURFACE is
 * selected separately via gcoSURF_Set2DSource / gco2D_SetGenericSource. */
gceSTATUS gco2D_SetSource(gco2D Engine, const gcsRECT *SrcRect,
                           gctUINT32 a2, gctUINT32 a3, ...) {
    (void)a2; (void)a3;
    if (!ENGINE_OK(Engine)) return 0;
    if (SrcRect) {
        g_2d.src_rect = *SrcRect;
        g_2d.dst_rect = *SrcRect;     /* default 1:1 */
    }
    return 0;
}

/* gco2D_SetTarget(engine, a1, a2, rotation, ...) — plugin @0x50fc :
 *   (r0=engine, r1=[buf+0x1c], r2=[buf+0x2c], r3=0, [sp]=0).
 * libGAL @0x362548f0 forwards to gco2D_SetTargetEx.  The target SURFACE is
 * already tagged as g_2d.target by gcoSURF_SetBuffer/MapUserSurface when its
 * logical pointer lands inside g_shadow_fb. */
gceSTATUS gco2D_SetTarget(gco2D Engine, gctUINT32 a1, gctUINT32 a2,
                           gctUINT32 rotation, gctUINT32 a4, gctUINT32 a5, ...) {
    (void)a1; (void)a2; (void)rotation; (void)a4; (void)a5;
    if (!ENGINE_OK(Engine)) return 0;
    /* g_2d.target is set by gcoSURF_SetBuffer / gcoSURF_MapUserSurface when a
     * surface's logical pointer falls inside g_shadow_fb.  If it is still NULL
     * here the CPU blit simply no-ops and gco2D_Flush streams a black frame —
     * a benign, diagnosable state (see notes §experiment plan). */
    return 0;
}

/* gco2D_SetClipping(engine, &rect) — libGAL @0x36254760 : ldm r1,{r0-r3}. */
gceSTATUS gco2D_SetClipping(gco2D Engine, const gcsRECT *Clip, ...) {
    if (!ENGINE_OK(Engine)) return 0;
    if (Clip) { g_2d.clip = *Clip; g_2d.has_clip = 1; }
    else       g_2d.has_clip = 0;
    return 0;
}

/* gco2D_SetGenericSource(engine, ...) — plugin @0x121bc.
 * libGAL @0x36256fb0 reads r0..r3 + [sp,#0x48] (arg5).  Generous superset.
 * Used for Vivante "generic" (non-gcoSURF) sources; record the flag. */
gceSTATUS gco2D_SetGenericSource(gco2D Engine, gctUINT32 a1, gctUINT32 a2,
                                  gctUINT32 a3, gctUINT32 a4, gctUINT32 a5,
                                  gctUINT32 a6, gctUINT32 a7, ...) {
    (void)a1;(void)a2;(void)a3;(void)a4;(void)a5;(void)a6;(void)a7;
    if (ENGINE_OK(Engine)) g_2d.generic_source = 1;
    return 0;
}

/* gco2D_EnableAlphaBlendAdvanced(engine, ...) — libGAL @0x36256438 reads
 * r0,r1,r2 + stack args at [sp,#0x20/0x24/0x28].  Generous superset. */
gceSTATUS gco2D_EnableAlphaBlendAdvanced(gco2D Engine, gctUINT32 a1,
        gctUINT32 a2, gctUINT32 a3, gctUINT32 a4, gctUINT32 a5,
        gctUINT32 a6, gctUINT32 a7, gctUINT32 a8, gctUINT32 a9, ...) {
    (void)a1;(void)a2;(void)a3;(void)a4;(void)a5;(void)a6;(void)a7;(void)a8;(void)a9;
    if (ENGINE_OK(Engine)) g_2d.alpha_enable = 1;
    return 0;
}
/* gco2D_DisableAlphaBlend(engine) — libGAL @0x36256604. */
gceSTATUS gco2D_DisableAlphaBlend(gco2D Engine, gctUINT32 a1, ...) {
    (void)a1;
    if (ENGINE_OK(Engine)) g_2d.alpha_enable = 0;
    return 0;
}
/* gco2D_SetPixelMultiplyModeAdvanced — libGAL @0x36256d6c reads r0..r3 +
 * [sp,#0x30] (arg5).  Plugin calls @0x755c / 0x11f44 / 0x12344 / 0x12ad8. */
gceSTATUS gco2D_SetPixelMultiplyModeAdvanced(gco2D Engine, gctUINT32 a1,
        gctUINT32 a2, gctUINT32 a3, gctUINT32 a4, gctUINT32 a5,
        gctUINT32 a6, gctUINT32 a7, gctUINT32 a8, gctUINT32 a9, ...) {
    (void)a2;(void)a3;(void)a4;(void)a5;(void)a6;(void)a7;(void)a8;(void)a9;
    if (ENGINE_OK(Engine)) g_2d.pixel_multiply_mode = (int)a1;
    return 0;
}
/* gco2D_SetSourceGlobalColorAdvanced — libGAL @0x36256c8c reads r0,r1(+stack). */
gceSTATUS gco2D_SetSourceGlobalColorAdvanced(gco2D Engine, gctUINT32 color,
        gctUINT32 a2, gctUINT32 a3, gctUINT32 a4, gctUINT32 a5, ...) {
    (void)a2;(void)a3;(void)a4;(void)a5;
    if (ENGINE_OK(Engine)) g_2d.src_global_color = (int)color;
    return 0;
}

/* -------------------------------------------------------------------------- */
/* Blit execution                                                            */
/* -------------------------------------------------------------------------- */

/* gco2D_Blit(engine, numRects, &rects, rop, ...) — plugin @0x58fc / 0x78f0:
 *   (r0=engine, r1=1, r2=&rect, r3=204(0xCC), [sp]=204, [sp+4]=surfaceVal).
 * The rect array holds gcsRECT entries.  THIS is where client pixels land in
 * the shadow framebuffer. */
gceSTATUS gco2D_Blit(gco2D Engine, gctUINT32 numRects, const gcsRECT *Rects,
                      gctUINT32 rop, gctUINT32 a4, gctUINT32 a5,
                      gctUINT32 a6, gctUINT32 a7, ...) {
    (void)rop;(void)a4;(void)a5;(void)a6;(void)a7;
    if (!ENGINE_OK(Engine)) return 0;
    struct shim_surf *src = g_2d.source;
    struct shim_surf *dst = g_2d.target;
    if (!dst) return 0;                       /* fb surface not tagged yet */
    if (!src) {                               /* nothing attached: leave fb as-is */
        return 0;
    }
    for (gctUINT32 i = 0; i < numRects; i++) {
        gcsRECT sr = Rects ? Rects[i] : g_2d.src_rect;
        gcsRECT dr = g_2d.dst_rect;
        if (g_2d.has_clip) {
            if (sr.left   < g_2d.clip.left)   sr.left   = g_2d.clip.left;
            if (sr.top    < g_2d.clip.top)    sr.top    = g_2d.clip.top;
            if (sr.right  > g_2d.clip.right)  sr.right  = g_2d.clip.right;
            if (sr.bottom > g_2d.clip.bottom) sr.bottom = g_2d.clip.bottom;
        }
        shim_cpu_blit(src, dst, &sr, &dr);
    }
    return 0;
}

/* gco2D_FilterBlitEx2(engine, ...) — plugin @0x6a60.
 * libGAL @0x36255c90 has a 0x2c-byte frame + reads stack args up to
 * [sp,#0x90], i.e. a large stretched-blit parameter block.  We implement a
 * nearest-neighbour scaled CPU blit using the recorded src/dst rects; the
 * generous superset signature absorbs the extra args. */
gceSTATUS gco2D_FilterBlitEx2(gco2D Engine,
        gctUINT32 a1, gctUINT32 a2, gctUINT32 a3, gctUINT32 a4,
        gctUINT32 a5, gctUINT32 a6, gctUINT32 a7, gctUINT32 a8,
        gctUINT32 a9, gctUINT32 a10, gctUINT32 a11, gctUINT32 a12,
        gctUINT32 a13, gctUINT32 a14, ...) {
    (void)a1;(void)a2;(void)a3;(void)a4;(void)a5;(void)a6;(void)a7;(void)a8;
    (void)a9;(void)a10;(void)a11;(void)a12;(void)a13;(void)a14;
    if (!ENGINE_OK(Engine)) return 0;
    struct shim_surf *src = g_2d.source, *dst = g_2d.target;
    if (!src || !dst || !src->logical || !dst->logical) return 0;
    gcsRECT sr = g_2d.src_rect, dr = g_2d.dst_rect;
    int sw = sr.right - sr.left, sh = sr.bottom - sr.top;
    int dw = dr.right - dr.left, dh = dr.bottom - dr.top;
    if (sw <= 0 || sh <= 0 || dw <= 0 || dh <= 0) return 0;
    for (int y = 0; y < dh; y++) {
        int sy = sr.top + (y * sh / dh);
        for (int x = 0; x < dw; x++) {
            int sx = sr.left + (x * sw / dw);
            if (sx < 0 || sy < 0 || sx >= src->width || sy >= src->height) continue;
            uint32_t px = 0;
            const uint8_t *sp = (const uint8_t *)src->logical
                              + (size_t)sy * src->stride + (size_t)sx * 4;
            memcpy(&px, sp, 4);
            uint8_t *dp = (uint8_t *)dst->logical
                        + (size_t)(dr.top + y) * dst->stride
                        + (size_t)(dr.left + x) * 4;
            uint32_t *out = (uint32_t *)dp;
            *out = g_2d.alpha_enable ? blend_src_over(*out, px) : px;
        }
    }
    return 0;
}

/* gco2D_Flush(engine) — plugin @0x2760.  Real libGAL @0x36256720 is
 * literally "mov r0,#0; bx lr".  No-op returning success. */
gceSTATUS gco2D_Flush(gco2D Engine, ...) {
    (void)Engine;
    return 0;
}

/* -------------------------------------------------------------------------- */
/* Source binding                                                             */
/* -------------------------------------------------------------------------- */
/* The real plugin binds the client surface to the 2D engine through
 * gcoSURF_Set2DSource / gcoSURF_SetWindow (libGAL exports gcoSURF_Set2DSource
 * @0x3625e250 but the plugin does NOT import it — it is reached indirectly).
 * Because our shim cannot see that internal libGAL call, it must bind the
 * source explicitly.  Two options, both described in notes/RE-VIV-SHIM.md:
 *   (1) export a helper viv_shim_bind_source() and call it from a tiny
 *       LD_PRELOAD hook on wlxs_output_create_buffer, OR
 *   (2) dlsym(RTLD_DEFAULT,"wl_shm_buffer_get_data") and, when the plugin
 *       calls gcoSURF_SetBuffer with a non-NULL logical pointer, set
 *       g_2d.source to that surface.  Option (2) is implemented below. */
gceSTATUS viv_shim_bind_source(gcoSURF Surf);   /* public helper */

/* viv_surf.c calls this from gcoSURF_SetBuffer for non-fb surfaces. */
gceSTATUS viv_shim_bind_source(gcoSURF Surf) {
    extern int surf_valid_ext(gcoSURF h);       /* defined in viv_surf.c */
    if (!surf_valid_ext(Surf)) return 0;
    struct shim_surf *s = (struct shim_surf *)Surf;
    if (!s->is_fb && s->logical) g_2d.source = s;
    return 0;
}
