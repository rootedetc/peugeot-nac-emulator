/*
 * viv_shim.h — common types for the NAC Wave 4 Vivante/GAL CPU shim.
 *
 * Firmware : w4-44.07.33.32 (rootfs-nand/ubifs-root), ARM i.MX6, Qt 5.5.0,
 *            Wayland compositor usr/bin/winston (= wayland-viv-compositor).
 * Target   : LD_PRELOAD into usr/bin/winston ONLY.  READ-ONLY DESIGN PROTOTYPE.
 *
 * This header declares the ABI shapes reconstructed from disassembly of
 *   usr/lib/libwlxs-viv-output.so   (the only output plugin, 32 gco* imports)
 *   usr/lib/libGAL.so               (the real gco* implementation, 761 exports)
 *   usr/bin/winston                 (compositor core, wlxs_* exports)
 *   lib/modules/.../galcore.ko      (drv_ioctl @0x7a60, 0x7530/0x7531 only)
 * See notes/RE-VIV-SHIM.md for the evidence tables.
 *
 * Vivante gceSTATUS is a 32-bit int; gcvSTATUS_OK == 0.  All gco* functions in
 * this shim return 0 (success).  Handles (gcoSURF/gco2D/gcoHAL/gcoOS) are
 * opaque pointers; the shim uses its own structs behind them.
 *
 * ARM AAPCS: first 4 args in r0..r3, remaining args on the stack.  Where the
 * exact arity could not be pinned down from stripped code, the prototype below
 * declares a SUPERSET of the observed args (extra stack args are read as
 * garbage and ignored).  This is safe: a callee that reads fewer/more stack
 * slots than the caller supplied cannot corrupt the caller's frame.
 */
#ifndef VIV_SHIM_H
#define VIV_SHIM_H

#include <stdint.h>
#include <stddef.h>

/* ---- Vivante status / handles ------------------------------------------- */
typedef int      gceSTATUS;          /* gcvSTATUS_OK = 0 */
typedef void *   gcoSURF;
typedef void *   gco2D;
typedef void *   gcoHAL;
typedef void *   gcoOS;
typedef uint32_t gctUINT32;
typedef int32_t  gctINT32;
typedef size_t   gctSIZE_T;
typedef void *   gctPOINTER;

/* gcsRECT — 4 x int32 (left, top, right, bottom) or (x, y, width, height).
 * gco2D_SetSource / gco2D_SetClipping / gco2D_Blit take pointers to these. */
typedef struct gcsRECT {
    int32_t left, top, right, bottom;
} gcsRECT;

/* ---- Frame geometry (verified from the plugin's fbdev init @0x1860c) ------
 * The plugin reads struct fb_var_screeninfo at output+0x80 and
 * struct fb_fix_screeninfo at output+0x3c.  It REQUIRES yres_virtual >=
 * 2*yres (double buffering) — see 0x18668..0x18688 — so report 1440. */
#define VIV_FB_W            1920
#define VIV_FB_H             720
#define VIV_FB_BPP             4      /* XRGB8888 / ARGB8888 (see caveat re RGB565) */
#define VIV_FB_STRIDE   (VIV_FB_W * VIV_FB_BPP)              /* 7680 */
#define VIV_FB_PAGES           2
#define VIV_FB_SMEM_LEN (VIV_FB_STRIDE * VIV_FB_H * VIV_FB_PAGES) /* 11,059,200 */

/* ---- ioctl numbers (verified, see notes/RE-VIV-SHIM.md §ioctl) ----------- */
#define FBIOGET_VSCREENINFO   0x4600
#define FBIOPUT_VSCREENINFO   0x4601
#define FBIOGET_FSCREENINFO   0x4602
#define FBIOPAN_DISPLAY       0x4606
#define FBIOBLANK             0x4611
#define MXCFB_WAIT_FOR_VSYNC  0x40044620
#define GCIOCTL_HAL_INTERFACE 0x7530   /* gcsHAL_INTERFACE submit */
#define GCIOCTL_HAL_ALT       0x7531   /* accepted by galcore.ko, no producer here */

/* The 32-byte ioctl wrapper libGAL builds in gcoOS_DeviceControl before
 * ioctl(fd, 0x7530, &wrapper) — 8 words: {inPtr,0,inSize,0,outPtr,0,outSize,0}.
 * galcore.ko's drv_ioctl copy_from_user's this 32-byte header and then
 * requires inSize == outSize == 328 (the gcsHAL_INTERFACE body). */
typedef struct gcsHAL_IOCTL_WRAPPER {
    uint32_t inPtr,  inPtrHi;
    uint32_t inSize, inSizeHi;
    uint32_t outPtr, outPtrHi;
    uint32_t outSize, outSizeHi;
} gcsHAL_IOCTL_WRAPPER;

/* ---- Shared shim state (defined in viv_shim.c) --------------------------- */
struct shim_surf {
    uint32_t magic;                 /* 0x53555246 "SURF" */
    void    *logical;               /* CPU pointer (wl_shm data or fb shadow) */
    uint32_t physical;              /* GPU physical address / handle — NEVER dereferenced */
    int      width, height, stride;
    int      format;                /* gceSURF_FORMAT value, e.g. 211/212/300 */
    int      aligned_w, aligned_h, aligned_stride;
    int      tiling;
    int      colortype;
    int      is_fb;                 /* 1 = wraps mmap'd /dev/fb0 shadow */
    int      refcount;
    gcsRECT  window;                /* from gcoSURF_SetWindow */
};

struct shim_2d {
    uint32_t magic;                 /* 0x32444743 "2DGC" */
    struct shim_surf *target;      /* current blit target (fb surface) */
    struct shim_surf *source;      /* current blit source (client surface) */
    gcsRECT  src_rect;
    gcsRECT  dst_rect;
    gcsRECT  clip;
    int      has_clip;
    int      alpha_enable;
    int      src_global_color;
    int      pixel_multiply_mode;
    int      generic_source;
};

extern void  *g_shadow_fb;          /* VIV_FB_SMEM_LEN bytes, real anon mmap */
extern int    g_fb0_fd;             /* fake /dev/fb0 fd */
extern int    g_galcore_fd;         /* fake /dev/galcore fd */
extern struct shim_2d g_2d;        /* single 2D engine (winston uses one) */
extern unsigned g_frame_seq;

/* ---- interposed libc (defined in viv_shim.c) ----------------------------- */
int      real_open(const char *path, int flags, ...);  /* helper, RTLD_NEXT */
void *   shim_resolve(const char *name);

/* ---- NACF streaming (viv_nacf.c; described, not reimplemented) ---------- */
int      nacf_send_frame(const void *rgb, uint32_t w, uint32_t h,
                         uint32_t stride, uint32_t fmt, unsigned seq);

/* ---- source binding helper (viv_2d.c, called from viv_surf.c) ----------- */
gceSTATUS viv_shim_bind_source(gcoSURF Surf);

#endif /* VIV_SHIM_H */
