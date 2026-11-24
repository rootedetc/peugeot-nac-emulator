/*
 * viv_shim.c — LD_PRELOAD interposition layer for the NAC Wave 4 Vivante shim.
 *
 * Loaded into usr/bin/winston.  Interposes the libc entry points the output
 * plugin (usr/lib/libwlxs-viv-output.so) uses to talk to /dev/fb0 and
 * /dev/galcore, plus the two gcoOS_* / gcoHAL_* entry points that must return
 * plausible success without touching real hardware.
 *
 * THE TWO OTHER gco* FAMILIES LIVE IN:
 *   viv_surf.c — all gcoSURF_* (surface construct / lock / blit source tracking)
 *   viv_2d.c   — all gco2D_*  (state + CPU blit into the shadow framebuffer)
 *
 * Build (PROTOTYPE ONLY — do not run in this read-only task):
 *   see build.sh.  -nostdlib -shared, resolved against guest eglibc 2.18,
 *   NEVER -z now (lld BIND_NOW segfaults eglibc 2.18 ld.so).
 *
 * Everything in this file is a DESIGN.  No hardware is opened, no ioctl is
 * forwarded for the two fake fds, no QEMU is launched, no binary is modified.
 */
#include "viv_shim.h"
#include <stdarg.h>
#include <stdint.h>
#include <string.h>

/* -------------------------------------------------------------------------- */
/* Minimal libc / libdl declarations.  The shim is -nostdlib: these symbols    */
/* resolve at load time from the process's already-loaded eglibc 2.18 / libdl. */
/* -------------------------------------------------------------------------- */
#define RTLD_NEXT ((void *)-1L)
extern void *dlsym(void *handle, const char *symbol);
extern int   snprintf(char *s, size_t n, const char *fmt, ...);
extern void *memset(void *s, int c, size_t n);
extern void *memcpy(void *d, const void *s, size_t n);
extern char *getenv(const char *name);
extern int   strcmp(const char *a, const char *b);
/* errno is NOT used: we always return success for fake fds. */

/* Linux/ARM syscall constants we must answer (guest eglibc 2.18 headers). */
#define O_RDONLY  0
#define O_RDWR    2
#define PROT_READ     1
#define PROT_WRITE    2
#define MAP_SHARED    1
#define MAP_PRIVATE   2
#define MAP_ANONYMOUS 0x20
#define F_OK 0
#define R_OK 4
#define W_OK 2

/* Linux fb structs (32-bit ARM; sizes verified from plugin stack frames). */
struct fb_bitfield { uint32_t offset, length, msb_right; };
struct fb_var_screeninfo {          /* 160 bytes = 0xa0 */
    uint32_t xres, yres, xres_virtual, yres_virtual, xoffset, yoffset;
    uint32_t bits_per_pixel, grayscale;
    struct fb_bitfield red, green, blue, transp;
    uint32_t nonstd, activate, height, width, accel_flags;
    uint32_t pixclock, left_margin, right_margin, upper_margin, lower_margin;
    uint32_t hsync_len, vsync_len, sync, vmode, rotate, colorspace, reserved[4];
};
struct fb_fix_screeninfo {          /* 68 bytes = 0x44 */
    char id[16];
    uint32_t smem_start;            /* physical (we report 0) */
    uint32_t smem_len;              /* VIV_FB_SMEM_LEN */
    uint32_t type, type_aux, visual;
    uint16_t xpanstep, ypanstep, ywrapstep;
    uint32_t line_length;           /* VIV_FB_STRIDE */
    uint32_t mmio_start, mmio_len, accel, capabilities, reserved[2];
};

/* -------------------------------------------------------------------------- */
/* Global shim state                                                          */
/* -------------------------------------------------------------------------- */
void *g_shadow_fb;                  /* real anonymous mmap, VIV_FB_SMEM_LEN */
int   g_fb0_fd     = -1;
int   g_galcore_fd = -1;
struct shim_2d g_2d;
unsigned g_frame_seq;

/* A real fd backing each fake device, obtained by opening /dev/null through
 * RTLD_NEXT.  Using a genuine fd means close()/fstat() from unrelated code
 * stay harmless; our interposed ioctl/mmap detect the fd number and divert. */
static int backing_fd_galcore = -1;
static int backing_fd_fb0     = -1;

/* Forward declarations of the variadic libc functions we interpose. */
static int  (*real_open_fn)(const char *, int, ...);
static int  (*real_open64_fn)(const char *, int, ...);
static int  (*real_ioctl_fn)(int, unsigned long, ...);
static void *(*real_mmap_fn)(void *, size_t, int, int, int, long);
static int  (*real_munmap_fn)(void *, size_t);
static int  (*real_close_fn)(int);
static int  (*real_access_fn)(const char *, int);

void *shim_resolve(const char *name) {
    if (!real_open_fn) {
        real_open_fn    = (int(*)(const char*,int,...))dlsym(RTLD_NEXT, "open");
        real_open64_fn  = (int(*)(const char*,int,...))dlsym(RTLD_NEXT, "open64");
        real_ioctl_fn   = (int(*)(int,unsigned long,...))dlsym(RTLD_NEXT, "ioctl");
        real_mmap_fn    = (void*(*)(void*,size_t,int,int,int,long))dlsym(RTLD_NEXT, "mmap");
        real_munmap_fn  = (int(*)(void*,size_t))dlsym(RTLD_NEXT, "munmap");
        real_close_fn   = (int(*)(int))dlsym(RTLD_NEXT, "close");
        real_access_fn  = (int(*)(const char*,int))dlsym(RTLD_NEXT, "access");
    }
    (void)name;
    return (void*)real_open_fn;      /* convenience; individual fns used below */
}

static int is_galcore_path(const char *p) {
    if (!p) return 0;
    return (strcmp(p, "/dev/galcore") == 0 ||
            strcmp(p, "/dev/graphics/galcore") == 0);
}
static int is_fb0_path(const char *p) {
    if (!p) return 0;
    /* conf: fb = /dev/fb0 ; libGAL also probes /dev/fb%d / /dev/graphics/fb%d */
    return (strcmp(p, "/dev/fb0") == 0 ||
            strcmp(p, "/dev/graphics/fb0") == 0 ||
            strcmp(p, "/dev/fb1") == 0 ||
            strcmp(p, "/dev/graphics/fb1") == 0);
}

/* -------------------------------------------------------------------------- */
/* (a) /dev/galcore: fake fd, success ioctls, never touch hardware.           */
/*     The plugin ALSO calls access("/dev/galcore", R_OK|W_OK=6) at 0x1609c   */
/*     during wlxs_viv_output_plugin_init — interpose access() too.           */
/* -------------------------------------------------------------------------- */

/* open / open64 — variadic because callers pass a 3rd mode arg. */
int open(const char *path, int flags, ...) {
    va_list ap; va_start(ap, flags);
    int mode = va_arg(ap, int);
    va_end(ap);
    shim_resolve(0);
    if (is_galcore_path(path)) {
        if (backing_fd_galcore < 0)
            backing_fd_galcore = real_open_fn("/dev/null", O_RDWR, 0);
        g_galcore_fd = backing_fd_galcore;
        return g_galcore_fd;                 /* fake fd == real /dev/null fd */
    }
    if (is_fb0_path(path)) {
        if (backing_fd_fb0 < 0)
            backing_fd_fb0 = real_open_fn("/dev/null", O_RDWR, 0);
        g_fb0_fd = backing_fd_fb0;
        return g_fb0_fd;
    }
    return real_open_fn(path, flags, mode);
}
int open64(const char *path, int flags, ...) {
    va_list ap; va_start(ap, flags);
    int mode = va_arg(ap, int);
    va_end(ap);
    shim_resolve(0);
    if (is_galcore_path(path) || is_fb0_path(path))
        return open(path, flags, mode);     /* reuse fake-fd logic */
    if (real_open64_fn) return real_open64_fn(path, flags, mode);
    return real_open_fn(path, flags, mode);
}

int access(const char *path, int mode) {
    shim_resolve(0);
    if (is_galcore_path(path)) return 0;    /* pretend R_OK|W_OK succeeds */
    if (is_fb0_path(path))     return 0;
    return real_access_fn ? real_access_fn(path, mode) : -1;
}

int close(int fd) {
    shim_resolve(0);
    if (fd == g_galcore_fd && fd >= 0) {
        int r = real_close_fn(fd);
        backing_fd_galcore = -1; g_galcore_fd = -1;
        return r;
    }
    if (fd == g_fb0_fd && fd >= 0) {
        int r = real_close_fn(fd);
        backing_fd_fb0 = -1; g_fb0_fd = -1;
        return r;
    }
    return real_close_fn(fd);
}

/* ioctl — the core of the deception. */
int ioctl(int fd, unsigned long request, ...) {
    va_list ap; va_start(ap, request);
    void *argp = va_arg(ap, void *);
    va_end(ap);
    shim_resolve(0);

    /* ---- /dev/fb0 ------------------------------------------------------ */
    if (fd == g_fb0_fd && fd >= 0) {
        switch (request) {
        case FBIOGET_VSCREENINFO: {          /* 0x4600, arg=struct fb_var_screeninfo* */
            struct fb_var_screeninfo *v = (struct fb_var_screeninfo *)argp;
            memset(v, 0, sizeof(*v));
            v->xres = VIV_FB_W; v->yres = VIV_FB_H;
            v->xres_virtual = VIV_FB_W; v->yres_virtual = VIV_FB_H * VIV_FB_PAGES;
            v->xoffset = 0; v->yoffset = 0;
            v->bits_per_pixel = VIV_FB_BPP * 8;   /* 32 */
            v->red.offset=16; v->red.length=8;    v->red.msb_right=0;
            v->green.offset=8; v->green.length=8; v->green.msb_right=0;
            v->blue.offset=0; v->blue.length=8;   v->blue.msb_right=0;
            v->transp.offset=24; v->transp.length=8; v->transp.msb_right=0;
            v->activate = 0x10;                    /* FB_ACTIVATE_FORCE-ish */
            v->height = 160; v->width = 90;         /* compositor.conf output-0-geometry */
            return 0;
        }
        case FBIOPUT_VSCREENINFO:                  /* 0x4601 */
            return 0;                              /* accept silently */
        case FBIOGET_FSCREENINFO: {                 /* 0x4602, arg=struct fb_fix_screeninfo* */
            struct fb_fix_screeninfo *f = (struct fb_fix_screeninfo *)argp;
            memset(f, 0, sizeof(*f));
            memcpy(f->id, "viv_shim_fb0", 12);
            f->smem_start  = 0;                     /* never a real physical address */
            f->smem_len    = VIV_FB_SMEM_LEN;        /* plugin mmap()s exactly this */
            f->type        = 0;                     /* FB_TYPE_PACKED_PIXELS */
            f->visual      = 2;                     /* FB_VISUAL_TRUECOLOR */
            f->line_length = VIV_FB_STRIDE;
            f->ypanstep    = 1;
            return 0;
        }
        case FBIOPAN_DISPLAY: {                      /* 0x4606: page flip */
            struct fb_var_screeninfo *v = (struct fb_var_screeninfo *)argp;
            uint32_t yoff = v ? v->yoffset : 0;
            if (yoff >= VIV_FB_H) yoff = VIV_FB_H; /* clamp to page 1 */
            /* Stream the just-presented page. Front/back polarity is a runtime
             * unknown (see notes §unknowns); try yoffset page first, then 0. */
            if (g_shadow_fb)
                nacf_send_frame((const char *)g_shadow_fb + yoff * VIV_FB_STRIDE,
                                VIV_FB_W, VIV_FB_H, VIV_FB_STRIDE, 0,
                                g_frame_seq++);
            return 0;
        }
        case FBIOBLANK:                             /* 0x4611, arg=int */
            return 0;                              /* unblank: no-op */
        case MXCFB_WAIT_FOR_VSYNC:                  /* 0x40044620 */
            return 0;                              /* return immediately; do NOT deadlock
                                                      the plugin's vsync_worker barrier */
        default:
            return 0;                              /* unknown fb ioctl: benign success */
        }
    }

    /* ---- /dev/galcore -------------------------------------------------- */
    if (fd == g_galcore_fd && fd >= 0) {
        /* gcoOS_DeviceControl normally issues ioctl(fd,0x7530,&wrapper32).
         * Our own gcoOS_DeviceControl (below) never calls ioctl, but libGAL's
         * internal callers might.  Answer 0x7530/0x7531 with a success payload
         * and NEVER dereference a GPU address. */
        if (request == GCIOCTL_HAL_INTERFACE || request == GCIOCTL_HAL_ALT) {
            gcsHAL_IOCTL_WRAPPER *w = (gcsHAL_IOCTL_WRAPPER *)argp;
            if (w && w->outPtr) {
                /* The kernel copies a 328-byte gcsHAL_INTERFACE body.  Write a
                 * plausible version response at body+0x20..0x2c (the four words
                 * the plugin's version-check reads at buf+0x20..0x2c). */
                volatile uint32_t *body = (volatile uint32_t *)(uintptr_t)w->outPtr;
                if (w->outSize >= 0x30) {
                    body[0x20/4] = 5;        /* major  (plugin compares == 5) */
                    body[0x24/4] = 0;        /* minor  */
                    body[0x28/4] = 11;       /* patch  */
                    body[0x2c/4] = 41671;    /* build  (5.0.11.p8.41671) */
                }
            }
            return 0;                          /* ioctl success */
        }
        return 0;                              /* any other galcore ioctl: no-op */
    }

    /* ---- real fds: forward --------------------------------------------- */
    if (real_ioctl_fn) return real_ioctl_fn(fd, request, argp);
    return 0;
}

/* (b) /dev/fb0 shadow framebuffer: return a REAL anonymous mmap pointer. */
void *mmap(void *addr, size_t length, int prot, int flags, int fd, long offset) {
    shim_resolve(0);
    if (fd == g_fb0_fd && fd >= 0) {
        if (!g_shadow_fb) {
            /* Real mmap so the plugin's later munmap() is legal. */
            g_shadow_fb = real_mmap_fn(NULL, VIV_FB_SMEM_LEN,
                                       PROT_READ|PROT_WRITE,
                                       MAP_PRIVATE|MAP_ANONYMOUS, -1, 0);
            if (g_shadow_fb != (void *)-1)
                memset(g_shadow_fb, 0, VIV_FB_SMEM_LEN);
        }
        /* Return base + offset (normally 0). Caller-allocated shadow fb. */
        return (g_shadow_fb == (void *)-1) ? (void *)-1
             : (void *)((char *)g_shadow_fb + (uint32_t)offset);
    }
    if (fd == g_galcore_fd && fd >= 0) {
        /* galcore VMEM / command-buffer mmap: anonymous memory, no hardware. */
        return real_mmap_fn(NULL, length, prot,
                            MAP_PRIVATE|MAP_ANONYMOUS, -1, 0);
    }
    return real_mmap_fn(addr, length, prot, flags, fd, offset);
}

int munmap(void *addr, size_t length) {
    shim_resolve(0);
    /* The plugin munmap()s the fb shadow at fini; it is a real anon mmap, so
     * the real munmap is correct.  Do the same for galcore anon mappings. */
    return real_munmap_fn(addr, length);
}

/* -------------------------------------------------------------------------- */
/* gcoHAL_* / gcoOS_* — return fake success, no hardware.                     */
/* -------------------------------------------------------------------------- */

/* gcoHAL_Commit(Hal=0, async=1) — plugin @0x4b20.  Real libGAL would submit
 * the 2D command buffer via ioctl(0x7530).  We already did the CPU blit inside
 * gco2D_Blit, so just push the frame. */
gceSTATUS gcoHAL_Commit(gcoHAL Hal, gctUINT32 async) {
    (void)Hal; (void)async;
    if (g_shadow_fb)
        nacf_send_frame(g_shadow_fb, VIV_FB_W, VIV_FB_H,
                        VIV_FB_STRIDE, 0, g_frame_seq++);
    return 0;
}

/* gcoHAL_Get2DEngine(Hal, &engine) — plugin @0x16160; libGAL writes the
 * engine pointer to arg2 (`str r4,[r5]`).  We hand back &g_2d. */
gceSTATUS gcoHAL_Get2DEngine(gcoHAL Hal, gco2D *Engine) {
    (void)Hal;
    if (Engine) *Engine = (gco2D)&g_2d;
    return 0;
}

/* gcoOS_DeviceControl(Os=0, cmd=0x7530, inBuf, inSize, outBuf, outSize)
 * — plugin @0x3ed0 builds a 320-byte gcsHAL_INTERFACE, memset 0, sets
 * word0 = 38 (HAL version query), then calls this.  libGAL's real body does
 * ioctl(fd, r6=cmd, &wrapper32) with a 10000x EINTR retry (movw r4,#0x2710).
 * We answer the version query directly and NEVER issue the ioctl. */
gceSTATUS gcoOS_DeviceControl(gcoOS Os, gctUINT32 IoControlCode,
                              gctPOINTER InputBuffer, gctSIZE_T InputBufferSize,
                              gctPOINTER OutputBuffer, gctSIZE_T OutputBufferSize,
                              ...) {
    (void)Os;
    if (IoControlCode != GCIOCTL_HAL_INTERFACE &&
        IoControlCode != GCIOCTL_HAL_ALT)
        return 0;
    if (!OutputBuffer || OutputBufferSize < 0x30) return 0;
    volatile uint32_t *b = (volatile uint32_t *)OutputBuffer;
    uint32_t cmd = InputBuffer ? ((volatile uint32_t *)InputBuffer)[0] : 0;
    if (cmd == 38) {                     /* gcvHAL_VERSION_INFO (inferred) */
        b[0x20/4] = 5; b[0x24/4] = 0; b[0x28/4] = 11; b[0x2c/4] = 41671;
    } else {
        /* Other HAL sub-commands (0,1,7,12,13,37,38,40 seen in galcore.ko):
         * return success with a zeroed status word.  Never parse GPU command
         * buffers, never dereference physical addresses. */
        b[0x20/4] = 0;
    }
    return 0;
}

/* gcoOS_InitLocalDisplayInfo(&display, &info) — plugin @0x160c4.  The plugin
 * preloads *(uint32_t*)arg0 = 0x31415926 (libGAL prologue checks that magic)
 * and calls this right after access("/dev/galcore",6).  Fill geometry. */
gceSTATUS gcoOS_InitLocalDisplayInfo(gctPOINTER Display, gctPOINTER Info) {
    volatile uint32_t *d = (volatile uint32_t *)Display;
    if (d) d[0] = 0x31415926;            /* keep the cookie the plugin expects */
    volatile uint32_t *i = (volatile uint32_t *)Info;
    if (i) { i[0] = VIV_FB_W; i[1] = VIV_FB_H; }
    return 0;
}
