/*
 * viv_surf.c — CPU stand-ins for the 15 gcoSURF_* symbols imported by
 * usr/lib/libwlxs-viv-output.so.
 *
 * Strategy: a gcoSURF handle is a pointer to a struct shim_surf allocated in
 * this shim's .bss/heap.  The plugin wraps CLIENT buffers into a gcoSURF via
 * gcoSURF_ConstructWrapper + gcoSURF_SetBuffer (or gcoSURF_Construct +
 * gcoSURF_MapUserSurface).  gcoSURF_SetBuffer receives BOTH a CPU logical
 * pointer (arg5 = [r5+0xe8]) and a GPU physical address (arg6 = [r5+0x10]).
 * The shim keeps the logical pointer and NEVER dereferences the physical one.
 *
 * The framebuffer surface is the one whose logical pointer falls inside
 * g_shadow_fb (wrapped by the plugin via wlxs_buffer_load with
 * [sp+0x10] = [r4+0x124] = mmap'd /dev/fb0 pointer).  g_2d.target points at
 * it so gco2D_Blit (viv_2d.c) knows where to write.
 *
 * All gceSTATUS returns are 0 (gcvSTATUS_OK).
 */
#include "viv_shim.h"
#include <stdint.h>
#include <string.h>

/* -nostdlib: declare libc allocation helpers (resolved from guest eglibc). */
extern void *calloc(size_t n, size_t sz);
extern void  free(void *p);

#define SURF_MAGIC 0x53555246u   /* "SURF" */
#define MAX_SURFS  256

static struct shim_surf *surf_table[MAX_SURFS];
static int surf_count;

static struct shim_surf *surf_alloc(void) {
    if (surf_count >= MAX_SURFS) return 0;
    struct shim_surf *s = (struct shim_surf *)calloc(1, sizeof(*s));
    if (!s) return 0;
    s->magic = SURF_MAGIC;
    s->refcount = 1;
    s->format = 211;                 /* default gceSURF_FORMAT, overridden later */
    surf_table[surf_count++] = s;
    return s;
}
static int surf_valid(gcoSURF h) {
    struct shim_surf *s = (struct shim_surf *)h;
    return (s && s->magic == SURF_MAGIC) ? 1 : 0;
}
/* exported to viv_2d.c for viv_shim_bind_source() */
int surf_valid_ext(gcoSURF h) { return surf_valid(h); }
static int surf_is_fb(struct shim_surf *s) {
    if (!g_shadow_fb || !s->logical) return 0;
    uintptr_t p = (uintptr_t)s->logical;
    uintptr_t b = (uintptr_t)g_shadow_fb;
    return (p >= b && p < b + VIV_FB_SMEM_LEN);
}

/* gcoSURF_Construct(Hal, W, H, Depth, Type, Format, Pool, gcoSURF *Surf)
 * Plugin call @0xd24c : (0, w, h, 1, 6, 211, 8, &surf)
 * Plugin call @0xe8e8 : (0, w, h, 1, 6, 211|212, 1, &surf)
 * 8 args confirmed by libGAL prologue @0x362665d4 (reads r0..r3 + stack
 * args 5/6/8 at [sp,#0x40/0x44/0x4c] after a 64-byte frame). */
gceSTATUS gcoSURF_Construct(gcoHAL Hal, gctUINT32 Width, gctUINT32 Height,
                             gctUINT32 Depth, gctUINT32 Type,
                             gctUINT32 Format, gctUINT32 Pool,
                             gcoSURF *Surf) {
    (void)Hal; (void)Depth; (void)Type; (void)Pool;
    if (!Surf) return 0;
    struct shim_surf *s = surf_alloc();
    if (!s) return 0;
    s->width = (int)Width; s->height = (int)Height;
    s->stride = (int)(Width * 4);
    s->format = (int)Format;
    s->aligned_w = s->width; s->aligned_h = s->height;
    s->aligned_stride = s->stride;
    *Surf = (gcoSURF)s;
    return 0;
}

/* gcoSURF_ConstructWrapper(Hal, gcoSURF *Surf)
 * Plugin call @0xff80 : (0, &wrapper->surf@r4+24).  2 args.
 * libGAL prologue @0x36261e18 allocates a 920-byte surface object; the shim
 * uses its smaller struct shim_surf instead. */
gceSTATUS gcoSURF_ConstructWrapper(gcoHAL Hal, gcoSURF *Surf) {
    (void)Hal;
    if (!Surf) return 0;
    struct shim_surf *s = surf_alloc();
    if (!s) return 0;
    *Surf = (gcoSURF)s;
    return 0;
}

/* gcoSURF_SetBuffer(surf, type=6, format, stride, logical, physical)
 * Plugin call @0x10068 : (surf, 6, r6=fmt, [r5+0x2c], [r5+0xe8], [r5+0x10]).
 * arg5 (stack[0]) = logical CPU pointer, arg6 (stack[4]) = physical.
 * THIS is where the CPU-readable client pixels enter the shim: for a wl_shm
 * client, [r5+0xe8] is the wl_shm_buffer_get_data() pointer. */
gceSTATUS gcoSURF_SetBuffer(gcoSURF Surf, gctUINT32 Type, gctUINT32 Format,
                             gctUINT32 Stride, gctPOINTER Logical,
                             gctUINT32 Physical, ...) {
    if (!surf_valid(Surf)) return 0;
    struct shim_surf *s = (struct shim_surf *)Surf;
    (void)Type;
    s->format  = (int)Format;
    s->stride  = (int)Stride;
    s->logical = Logical;
    s->physical = Physical;              /* recorded, NEVER dereferenced */
    s->is_fb   = surf_is_fb(s);
    if (s->is_fb) g_2d.target = s;        /* fb surface = default blit target */
    else           viv_shim_bind_source(Surf);  /* client surface = blit source */
    return 0;
}

/* gcoSURF_MapUserSurface(...) — plugin @0xd2f8 :
 *   (r0=[sp+0x1c]=surface?, r3=-1, r2=[sp+0x40], ...).  libGAL prologue
 *   @0x3625c2a0 reads r0,r1,r2,r3 + 2 stack args.  Generous superset. */
gceSTATUS gcoSURF_MapUserSurface(gcoSURF Surf, gctUINT32 a1, gctPOINTER UserPtr,
                                 gctUINT32 a3, gctUINT32 a4, gctUINT32 a5,
                                 ...) {
    (void)a1; (void)a3; (void)a4; (void)a5;
    if (!surf_valid(Surf)) return 0;
    struct shim_surf *s = (struct shim_surf *)Surf;
    s->logical = UserPtr;                /* wrap a user (CPU) memory pointer */
    s->is_fb = surf_is_fb(s);
    if (s->is_fb) g_2d.target = s;
    return 0;
}

/* gcoSURF_SetWindow(surf, x, y, w, h, ...) — plugin @0x10284.
 * libGAL prologue @0x3626233c reads r0..r3 + [sp,#0x30] (arg5). */
gceSTATUS gcoSURF_SetWindow(gcoSURF Surf, gctUINT32 x, gctUINT32 y,
                             gctUINT32 w, gctUINT32 h, gctUINT32 a5,
                             gctUINT32 a6, gctUINT32 a7, ...) {
    (void)a5; (void)a6; (void)a7;
    if (!surf_valid(Surf)) return 0;
    struct shim_surf *s = (struct shim_surf *)Surf;
    s->window.left = (int32_t)x; s->window.top = (int32_t)y;
    s->window.right = (int32_t)(x + w); s->window.bottom = (int32_t)(y + h);
    return 0;
}

/* gcoSURF_Lock(surf, phys?, &logical, ?, ...stack)
 * Plugin call @0x4508 : (r0=[obj+0x18], r1=sp+28, r2=sp+36, 0,0,0)
 * Plugin call @0x9164 : (surf, 0, sp+36, 0,0,0)
 * libGAL's gcoSURF_Lock @0x3625eb24 tail-calls gcoSURF_LockEx(s,r1,r2,r3,0).
 * The shim writes the CPU pointer into arg3 (r2) — the caller's out-param —
 * and, when possible, the stride into the following stack out-params. */
gceSTATUS gcoSURF_Lock(gcoSURF Surf, gctUINT32 *Physical,
                        gctPOINTER *Logical, gctUINT32 *Stride,
                        gctUINT32 *a4, gctUINT32 *a5, gctUINT32 *a6, ...) {
    if (!surf_valid(Surf)) return 0;
    struct shim_surf *s = (struct shim_surf *)Surf;
    if (Logical) *Logical = s->logical;      /* CPU-readable pointer */
    if (Physical) *Physical = s->physical;  /* opaque handle, not an address */
    if (Stride) *Stride = (gctUINT32)s->stride;
    if (a4) *a4 = (gctUINT32)s->height;
    if (a5) *a5 = 0;
    if (a6) *a6 = 0;
    /* The plugin has a pure-CPU memcpy fallback (@0xa480..0xa4ac) that writes
     * into this locked pointer row by row.  Returning the real anon-mmap shadow
     * here makes that path work without any GPU. */
    return 0;
}

/* gcoSURF_Unlock(surf, ...) — plugin @0x32e0 / 0x9300 / 0xa4b4.  No-op. */
gceSTATUS gcoSURF_Unlock(gcoSURF Surf, gctUINT32 a1, ...) {
    (void)Surf; (void)a1;
    return 0;
}

/* gcoSURF_GetSize(surf, *w, *h, *depth) — plugin @0xb14c :
 *   (surf, r4+36, r4+40, ...).  libGAL @0x3625c7e8 reads r0..r3. */
gceSTATUS gcoSURF_GetSize(gcoSURF Surf, gctUINT32 *Width, gctUINT32 *Height,
                           gctUINT32 *Depth, ...) {
    if (!surf_valid(Surf)) return 0;
    struct shim_surf *s = (struct shim_surf *)Surf;
    if (Width)  *Width  = (gctUINT32)s->width;
    if (Height) *Height = (gctUINT32)s->height;
    if (Depth)  *Depth  = 1;
    return 0;
}

/* gcoSURF_GetAlignedSize(surf, *w, *h, *stride) — libGAL @0x3625c86c. */
gceSTATUS gcoSURF_GetAlignedSize(gcoSURF Surf, gctUINT32 *Width,
                                  gctUINT32 *Height, gctUINT32 *Stride, ...) {
    if (!surf_valid(Surf)) return 0;
    struct shim_surf *s = (struct shim_surf *)Surf;
    if (Width)  *Width  = (gctUINT32)s->aligned_w;
    if (Height) *Height = (gctUINT32)s->aligned_h;
    if (Stride) *Stride = (gctUINT32)s->aligned_stride;
    return 0;
}

/* gcoSURF_GetFormat(surf, *format, *?) — libGAL @0x3625c9e4. */
gceSTATUS gcoSURF_GetFormat(gcoSURF Surf, gctUINT32 *Format, gctUINT32 *a2, ...) {
    if (!surf_valid(Surf)) return 0;
    struct shim_surf *s = (struct shim_surf *)Surf;
    if (Format) *Format = (gctUINT32)s->format;
    if (a2) *a2 = 0;
    return 0;
}

/* gcoSURF_QueryFormat(format, *info, ...) — plugin @0x2cf4 / 0x921c / 0x11ca8.
 * libGAL @0x36260034 dispatches into a large static helper (frame 0x3b0).
 * The plugin uses the result to decide whether NEED_CONVERSION is required.
 * Return plausible "format is supported, 32bpp, no conversion needed". */
gceSTATUS gcoSURF_QueryFormat(gctUINT32 Format, gctPOINTER Info,
                               gctUINT32 a2, gctUINT32 a3, ...) {
    (void)a2; (void)a3;
    volatile uint32_t *i = (volatile uint32_t *)Info;
    if (i) { i[0] = Format; i[1] = 32; i[2] = 4; i[3] = 0; }
    return 0;
}

/* gcoSURF_GetColorType(surf, *colortype) — libGAL @0x3626198c. */
gceSTATUS gcoSURF_GetColorType(gcoSURF Surf, gctUINT32 *ColorType, ...) {
    if (!surf_valid(Surf)) return 0;
    if (ColorType) *ColorType = (gctUINT32)((struct shim_surf *)Surf)->colortype;
    return 0;
}
/* gcoSURF_SetColorType(surf, colortype) — libGAL @0x3626195c: str r1,[r0,#0x160]. */
gceSTATUS gcoSURF_SetColorType(gcoSURF Surf, gctUINT32 ColorType, ...) {
    if (surf_valid(Surf)) ((struct shim_surf *)Surf)->colortype = (int)ColorType;
    return 0;
}
/* gcoSURF_GetTiling(surf, *tiling) — libGAL @0x3625cdc4. */
gceSTATUS gcoSURF_GetTiling(gcoSURF Surf, gctUINT32 *Tiling, ...) {
    if (!surf_valid(Surf)) return 0;
    if (Tiling) *Tiling = (gctUINT32)((struct shim_surf *)Surf)->tiling;
    return 0;
}

/* gcoSURF_ReferenceSurface(surf) — libGAL @0x3626266c increments refcount. */
gceSTATUS gcoSURF_ReferenceSurface(gcoSURF Surf, gctUINT32 a1, ...) {
    (void)a1;
    if (surf_valid(Surf)) ((struct shim_surf *)Surf)->refcount++;
    return 0;
}

/* gcoSURF_Destroy(surf) — libGAL @0x3625bf3c.  Free when refcount hits 0. */
gceSTATUS gcoSURF_Destroy(gcoSURF Surf, ...) {
    if (!surf_valid(Surf)) return 0;
    struct shim_surf *s = (struct shim_surf *)Surf;
    if (--s->refcount > 0) return 0;
    for (int i = 0; i < surf_count; i++)
        if (surf_table[i] == s) { surf_table[i] = 0; break; }
    s->magic = 0;
    free(s);
    return 0;
}

/* gcoSURF_CopyPixels(dst, src, ...) — plugin @0xd4d0.
 * libGAL prologue @0x36264544 (frame 0x9c) reads r0..r3 + many stack args.
 * CPU fallback: straight memcpy of min(stride*height) bytes with a nominal
 * format conversion folded in by viv_2d.c's blit helper.  Generous superset. */
gceSTATUS gcoSURF_CopyPixels(gcoSURF Dst, gcoSURF Src, gctUINT32 a2,
                              gctUINT32 a3, gctUINT32 a4, gctUINT32 a5,
                              gctUINT32 a6, gctUINT32 a7, ...) {
    (void)a2; (void)a3; (void)a4; (void)a5; (void)a6; (void)a7;
    if (!surf_valid(Dst) || !surf_valid(Src)) return 0;
    struct shim_surf *d = (struct shim_surf *)Dst;
    struct shim_surf *s = (struct shim_surf *)Src;
    if (d->logical && s->logical) {
        size_t n = (size_t)d->stride * (size_t)d->height;
        size_t m = (size_t)s->stride * (size_t)s->height;
        memcpy(d->logical, s->logical, n < m ? n : m);
    }
    return 0;
}
