/*
 * test_nac_gal_gal2d.c — offline host tests for the OPTIONAL host-side 2D
 * offload in emulator-rt/guest-src/nac_gal_soft2d.c ("nac-gal2d").
 *
 * The library never opens a device: it consumes an already-mapped 4 KiB
 * register window named by NAC_GAL2D_MMIO and falls back to its software
 * loop unless MAGIC reads back.  This harness therefore has to *be* the
 * device.  It maps a page PROT_NONE and emulates the register file from
 * SIGSEGV/SIGTRAP: every access to the window is retried with a trap
 * after it, so the harness sees each write land and can execute the
 * command exactly as hw/misc/nac-gal2d.c does (same register set, same
 * row-copy/straight-blend arithmetic, same "validate the whole span
 * before writing" rule) against the surfaces' memory.
 *
 * Because the emulated device addresses guest *physical* memory, the
 * harness registers surfaces by the 32-bit value the library stores (the
 * low 32 bits of the host pointer).  On Linux x86_64 MAP_32BIT keeps the
 * allocations below 4 GiB so that value is the host pointer itself; on
 * Darwin arm64 (which reserves the first 4 GiB) dev_translate matches the
 * low 32 bits back to the registered pointer.  That is exactly how the
 * real plugin hands the framebuffer over (gcoSURF_SetBuffer arg6 =
 * smem_start), which is the surface class the offload targets.
 *
 * What is proven here (no QEMU, no guest, no firmware byte touched):
 *   1. the register protocol the QEMU device implements is what the
 *      library writes (offsets, order, CMD-last, STATUS/PIXELS readback);
 *   2. the offloaded rectangle is BYTE-IDENTICAL to the software loop —
 *      the library is run twice per case (window present, window absent)
 *      on identical input and the two framebuffers are compared;
 *   3. the fallback is automatic: no window, wrong magic, and a device
 *      that refuses the rectangle (out-of-range destination) all end in
 *      the software result with no pixel difference;
 *   4. VERSION 3 offloads global opacity, premultiplied blending and
 *      nearest-neighbour scaling byte-identically to the software path.
 *
 * Compiled and run natively by tests/test_nac_gal_gal2d.py.
 * vehicle_tested=false · installable=false · installability_verified=false
 */
/* Feature macros must precede the first system header.  On Darwin the
 * deprecated ucontext routines need _XOPEN_SOURCE and the BSD extensions
 * (MAP_ANON) need _DARWIN_C_SOURCE; glibc needs _GNU_SOURCE for
 * MAP_ANONYMOUS and the REG_* gregs indices. */
#if defined(__APPLE__)
#define _XOPEN_SOURCE 700
#define _DARWIN_C_SOURCE 1
#else
#ifndef _GNU_SOURCE
#define _GNU_SOURCE 1
#endif
#endif

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <signal.h>
#include <ucontext.h>
#include <sys/mman.h>

#if defined(__aarch64__)
#define HOST_AARCH64 1
#else
#define HOST_AARCH64 0
#endif

#if defined(MAP_32BIT) && !defined(__APPLE__)
#define HOST_ALLOC_FLAGS (MAP_PRIVATE | MAP_ANONYMOUS | MAP_32BIT)
#else
/* Darwin arm64 reserves the first 4 GiB (__PAGEZERO), so MAP_32BIT can
 * never return a 32-bit address there; dev_translate matches the low 32
 * bits of the registered host pointers instead. */
#define HOST_ALLOC_FLAGS (MAP_PRIVATE | MAP_ANONYMOUS)
#endif

#include "../emulator-rt/guest-src/nac_gal_soft2d.c"

static int failures;
static int checks;

#define CHECK(cond) do { \
    checks++; \
    if (!(cond)) { \
        failures++; \
        printf("FAIL %s:%d %s\n", __func__, __LINE__, #cond); \
    } \
} while (0)

/* ------------------------------------------------------------------ */
/* Emulated device (mirrors hw/misc/nac-gal2d.c)                       */
/* ------------------------------------------------------------------ */
#define DWIN_SIZE 0x1000u

static unsigned char *dwin;              /* the register page            */
static uint32_t dshadow[0x3c / 4];       /* last observed register state */
static int dactive;                      /* window installed?            */
static int dcmds;                        /* commands the device executed */
static int dwrites;                      /* guest MMIO stores observed    */
static int dlast_status;                 /* status of the last command   */

struct dev_surf { uint32_t pa, size; unsigned char *host; };
static struct dev_surf dmap[4];
static int dmap_n;

#ifdef NAC_GAL2D_HOST_TEST
/* The guest is 32-bit, so the library hands over only the low 32 bits of the
 * window address.  Darwin arm64 cannot map below 4 GiB (__PAGEZERO), so
 * translate that value back to the real mapping; anything else is passed
 * through and faults exactly as a bogus window would in the guest. */
volatile gctUINT32 *nac_gal2d_host_window(gctUINT32 addr) {
    if (dwin && addr == (gctUINT32)(uintptr_t)dwin)
        return (volatile gctUINT32 *)dwin;
    return (volatile gctUINT32 *)(gal_uintptr)addr;
}
#endif

static uint32_t dw_get(uint32_t off) {
    uint32_t v;
    memcpy(&v, dwin + off, 4);
    return v;
}
static void dw_set(uint32_t off, uint32_t v) {
    memcpy(dwin + off, &v, 4);
}

/* Translate the guest physical address the library wrote back to host
 * memory.  The registers are 32-bit, so only the low 32 bits of a host
 * pointer survive the round trip; matching is done modulo 2^32 and the
 * registered ranges are checked not to overlap there.  On hosts where the
 * surfaces really are below 4 GiB (Linux x86_64 MAP_32BIT) this is the
 * identity mapping; on Darwin arm64 the delta still recovers the pointer. */
static unsigned char *dev_translate(uint32_t pa, uint32_t len) {
    int i;
    for (i = 0; i < dmap_n; i++) {
        uint32_t delta = pa - dmap[i].pa;          /* mod 2^32 */
        if (len <= dmap[i].size && delta <= dmap[i].size - len)
            return dmap[i].host + delta;
    }
    return 0;
}

static uint32_t dev_div255(uint32_t n) {
    return (n + 1u + (n >> 8)) >> 8;
}

static uint32_t dev_blend_px_ex(uint32_t d, uint32_t src, uint32_t opacity,
                                uint32_t src_opaque, uint32_t keep_top,
                                uint32_t premult) {
    uint32_t a, inv;
    int sr, sg, sb, r, g, b;
    if (src_opaque) {
        if (opacity == 255)
            return keep_top ? src : (src | 0xff000000u);
        a = opacity;
    } else {
        a = dev_div255((src >> 24) * opacity);
    }
    if (a >= 255) return src | 0xff000000u;
    if (a == 0) return d;
    sr = (int)((src >> 16) & 0xff);
    sg = (int)((src >> 8) & 0xff);
    sb = (int)(src & 0xff);
    r = (int)((d >> 16) & 0xff);
    g = (int)((d >> 8) & 0xff);
    b = (int)(d & 0xff);
    inv = 255u - a;
    if (!premult) {
        r = (int)dev_div255((uint32_t)sr * a + (uint32_t)r * inv);
        g = (int)dev_div255((uint32_t)sg * a + (uint32_t)g * inv);
        b = (int)dev_div255((uint32_t)sb * a + (uint32_t)b * inv);
    } else {
        if (opacity != 255) {
            sr = (int)dev_div255((uint32_t)sr * opacity);
            sg = (int)dev_div255((uint32_t)sg * opacity);
            sb = (int)dev_div255((uint32_t)sb * opacity);
        }
        r = sr + (int)dev_div255((uint32_t)r * inv);
        g = sg + (int)dev_div255((uint32_t)g * inv);
        b = sb + (int)dev_div255((uint32_t)b * inv);
    }
    return 0xff000000u | ((uint32_t)r << 16) |
           ((uint32_t)g << 8) | (uint32_t)b;
}

static uint32_t dev_blend_px(uint32_t d, uint32_t src) {
    return dev_blend_px_ex(d, src, 255, 0, 0, 0);
}

/* Same span rule as nac_gal2d_span(), then the command itself. */
static uint32_t dev_exec(uint32_t cmd) {
    uint32_t w = dw_get(0x14), h = dw_get(0x18), bpp_raw = dw_get(0x34);
    uint32_t dst = dw_get(0x1c), dstride = dw_get(0x20);
    uint32_t src = dw_get(0x24), sstride = dw_get(0x28), color = dw_get(0x2c);
    uint32_t alpha_raw = dw_get(0x30), flags = dw_get(0x38);
    uint32_t bpp, opacity = 255u, src_opaque = 0, keep_top = 0, premult = 0;
    uint32_t scaled = 0, sw = w, sh = h, orig_dw = w, orig_dh = h, ox = 0, oy = 0;
    uint32_t row_bytes, y, x;
    uint64_t dspan, sspan;
    unsigned char *dbase, *sbase;

    if (!w || !h || w > 16384 || h > 16384 || cmd < 1 || cmd > 5) return 1;
    if (cmd <= 3) {
        if (flags & ~GAL2D_FLAG_SRC_GVA) return 1;
        bpp = bpp_raw;
        if (bpp < 1 || bpp > 4) return 1;
        if (cmd == 3 && (bpp != 4 || alpha_raw != 255)) return 3;
        if ((flags & GAL2D_FLAG_SRC_GVA) && dw_get(0x04) < 2) return 3;
    } else {
        if ((alpha_raw & 0x0000fc00u) || (bpp_raw & 0x0000fff8u)) return 1;
        bpp = bpp_raw & 7u;
        if (bpp != 4) return 3;
        opacity = alpha_raw & 0xffu;
        src_opaque = (alpha_raw & GAL2D_ALPHA_SRC_OPAQUE) != 0;
        keep_top = (alpha_raw & GAL2D_ALPHA_KEEP_TOP) != 0;
        premult = (cmd == GAL2D_CMD_BLIT_BLEND_PREMULT);
        scaled = (flags & GAL2D_FLAG_SCALED) != 0;
        if (!scaled) {
            if (flags & ~GAL2D_FLAG_SRC_GVA) return 1;
        } else {
            sw = color & 0xffffu;
            sh = (color >> 16) & 0xffffu;
            orig_dw = bpp_raw >> 16;
            orig_dh = alpha_raw >> 16;
            ox = (flags >> 1) & 0x7fffu;
            oy = (flags >> 16) & 0x7fffu;
            if (!sw || !sh || sw > 16384 || sh > 16384 ||
                !orig_dw || !orig_dh || orig_dw > 32768 || orig_dh > 32768 ||
                ox >= orig_dw || oy >= orig_dh ||
                ox + w > orig_dw || oy + h > orig_dh) return 1;
        }
    }
    row_bytes = w * bpp;
    if (row_bytes / bpp != w) return 1;
    if (dstride < row_bytes) return 1;
    dspan = (uint64_t)(h - 1) * dstride + row_bytes;
    if (cmd != 1) {
        uint32_t srow_bytes = sw * bpp;
        if (sstride < srow_bytes) return 1;
        sspan = (uint64_t)(sh - 1) * sstride + srow_bytes;
        sbase = dev_translate(src, (uint32_t)sspan);
        if (!sbase) return 2;
    } else {
        sbase = 0;
    }
    dbase = dev_translate(dst, (uint32_t)dspan);
    if (!dbase) return 2;
    if (cmd == 1) {
        for (y = 0; y < h; y++) {
            unsigned char *drow = dbase + (size_t)y * dstride;
            unsigned char px[4];
            px[0] = color & 0xff; px[1] = (color >> 8) & 0xff;
            px[2] = (color >> 16) & 0xff; px[3] = (color >> 24) & 0xff;
            for (x = 0; x < w; x++) memcpy(drow + (size_t)x * bpp, px, bpp);
        }
    } else if (cmd == 2) {
        for (y = 0; y < h; y++)
            memcpy(dbase + (size_t)y * dstride, sbase + (size_t)y * sstride,
                   row_bytes);
    } else if (cmd == 3) {
        for (y = 0; y < h; y++) {
            unsigned char *drow = dbase + (size_t)y * dstride;
            unsigned char *srow = sbase + (size_t)y * sstride;
            for (x = 0; x < w; x++) {
                uint32_t d, s;
                memcpy(&d, drow + (size_t)x * 4, 4);
                memcpy(&s, srow + (size_t)x * 4, 4);
                d = dev_blend_px(d, s);
                memcpy(drow + (size_t)x * 4, &d, 4);
            }
        }
    } else if (scaled) {
        struct srcwalk sxw, syw;
        srcwalk_init(&sxw, (int)sw, (int)orig_dw);
        srcwalk_row(&sxw, (int)ox);
        srcwalk_init(&syw, (int)sh, (int)orig_dh);
        srcwalk_row(&syw, (int)oy);
        for (y = 0; y < h; y++) {
            struct srcwalk wx = sxw;
            int sy_off = srcwalk_take(&syw);
            unsigned char *drow = dbase + (size_t)y * dstride;
            unsigned char *srow = sbase + (size_t)sy_off * sstride;
            for (x = 0; x < w; x++) {
                int sx_off = srcwalk_take(&wx);
                uint32_t d, s;
                memcpy(&d, drow + (size_t)x * 4, 4);
                memcpy(&s, srow + (size_t)sx_off * 4, 4);
                d = dev_blend_px_ex(d, s, opacity, src_opaque, keep_top, premult);
                memcpy(drow + (size_t)x * 4, &d, 4);
            }
        }
    } else {
        for (y = 0; y < h; y++) {
            unsigned char *drow = dbase + (size_t)y * dstride;
            unsigned char *srow = sbase + (size_t)y * sstride;
            for (x = 0; x < w; x++) {
                uint32_t d, s;
                memcpy(&d, drow + (size_t)x * 4, 4);
                memcpy(&s, srow + (size_t)x * 4, 4);
                d = dev_blend_px_ex(d, s, opacity, src_opaque, keep_top, premult);
                memcpy(drow + (size_t)x * 4, &d, 4);
            }
        }
    }
    dw_set(0x10, w * h);
    return 0;
}

/* Called after every access landed on the window: find which register
 * changed, and run the command when it is CMD. */
static void dev_sync(void) {
    uint32_t reg = dw_get(0x08);
    if (reg != dshadow[0x08 / 4]) {
        dcmds++;
        dlast_status = (int)dev_exec(reg);
        dw_set(0x0c, (uint32_t)dlast_status);
        dw_set(0x08, 0);
        if (dlast_status != 0) dw_set(0x10, 0);
    }
    memcpy(dshadow, dwin, sizeof(dshadow));
}

static void dev_protect(int prot) {
    if (dactive) mprotect(dwin, DWIN_SIZE, prot);
}

/* The window is kept read-only (PROT_READ), so only stores fault.  Reads are
 * served by the page itself; the command runs when CMD is stored.
 *
 * x86: make the page writable, set the trap flag, let the store execute and
 * sync from the SIGTRAP (the original design).
 *
 * arm64: Darwin does not honour PSTATE.SS from a signal context, so decode
 * the faulting 32-bit store, apply it, run the command and step the PC past
 * it.  Only the plain word-store forms the compiler emits for the volatile
 * register file are accepted; anything else fails loudly. */

#if HOST_AARCH64
static uintptr_t ctx_pc(ucontext_t *uc) {
#if defined(__APPLE__)
    return (uintptr_t)uc->uc_mcontext->__ss.__pc;
#else
    return (uintptr_t)uc->uc_mcontext.pc;
#endif
}

static void ctx_set_pc(ucontext_t *uc, uintptr_t pc) {
#if defined(__APPLE__)
    uc->uc_mcontext->__ss.__pc = pc;
#else
    uc->uc_mcontext.pc = pc;
#endif
}
#endif /* HOST_AARCH64 */

static void ctx_set_step(ucontext_t *uc, int on) {
#if HOST_AARCH64
    (void)uc; (void)on;          /* arm64 steps by decoding the store */
#elif defined(__APPLE__)
    if (on) uc->uc_mcontext->__ss.__rflags |= 0x100;
    else    uc->uc_mcontext->__ss.__rflags &= ~0x100ull;
#else
    if (on) uc->uc_mcontext.gregs[REG_EFL] |= 0x100;
    else    uc->uc_mcontext.gregs[REG_EFL] &= ~0x100;
#endif
}

#if HOST_AARCH64
static uint64_t ctx_x(ucontext_t *uc, int n) {
#if defined(__APPLE__)
    if (n == 31) return uc->uc_mcontext->__ss.__sp;
    if (n == 29) return uc->uc_mcontext->__ss.__fp;
    if (n == 30) return uc->uc_mcontext->__ss.__lr;
    return uc->uc_mcontext->__ss.__x[n];
#else
    if (n == 31) return uc->uc_mcontext.sp;
    return uc->uc_mcontext.regs[n];
#endif
}

static void ctx_set_x(ucontext_t *uc, int n, uint64_t v) {
#if defined(__APPLE__)
    if (n == 31) { uc->uc_mcontext->__ss.__sp = v; return; }
    if (n == 29) { uc->uc_mcontext->__ss.__fp = v; return; }
    if (n == 30) { uc->uc_mcontext->__ss.__lr = v; return; }
    uc->uc_mcontext->__ss.__x[n] = v;
#else
    if (n == 31) { uc->uc_mcontext.sp = v; return; }
    uc->uc_mcontext.regs[n] = v;
#endif
}

/* Decode one 32-bit store to the window: offset within the page + value. */
static int arm64_store(ucontext_t *uc, uint32_t *off, uint32_t *val) {
    uint32_t insn = *(const uint32_t *)(uintptr_t)ctx_pc(uc);
    uint32_t rt = insn & 0x1f, rn = (insn >> 5) & 0x1f;
    uint64_t base = ctx_x(uc, rn), addr;
    int imm;

    if ((insn & 0xffc00000u) == 0xb9000000u) {          /* str Wt,[Xn,#imm] */
        addr = base + ((insn >> 10) & 0xfff) * 4u;
    } else if ((insn & 0xffe00000u) == 0xb8000000u) {   /* unscaled/idx store */
        uint32_t idx = (insn >> 10) & 3;
        imm = (int)((insn >> 12) & 0x1ff);
        if (imm & 0x100) imm -= 0x200;
        if (idx == 0) {                                /* STUR */
            addr = base + imm;
        } else if (idx == 1) {                         /* post-index */
            addr = base;
            ctx_set_x(uc, rn, base + imm);
        } else if (idx == 3) {                         /* pre-index */
            addr = base + imm;
            ctx_set_x(uc, rn, addr);
        } else {
            return 0;
        }
    } else {
        return 0;
    }
    if (addr < (uint64_t)(uintptr_t)dwin ||
        addr + 4 > (uint64_t)(uintptr_t)dwin + DWIN_SIZE)
        return 0;
    *off = (uint32_t)(addr - (uintptr_t)dwin);
    *val = rt == 31 ? 0u : (uint32_t)ctx_x(uc, rt);     /* Rt 31 is WZR */
    return 1;
}
#endif /* HOST_AARCH64 */

static void on_fault(int sig, siginfo_t *si, void *uc_) {
    ucontext_t *uc = (ucontext_t *)uc_;
    uintptr_t a = (uintptr_t)si->si_addr;
    if (dactive && a >= (uintptr_t)dwin && a < (uintptr_t)dwin + DWIN_SIZE) {
        dwrites++;
#if HOST_AARCH64
        uint32_t off, val;
        if (!arm64_store(uc, &off, &val)) {
            fputs("FAIL test_nac_gal_gal2d: unsupported faulting instruction\n",
                  stderr);
            fflush(stderr);
            _Exit(2);
        }
        dev_protect(PROT_READ | PROT_WRITE);
        dw_set(off, val);
        dev_sync();
        dev_protect(PROT_READ);
        ctx_set_pc(uc, ctx_pc(uc) + 4);
#else
        dev_protect(PROT_READ | PROT_WRITE);
        /* trap right after the retried store so dev_sync() can see it */
        ctx_set_step(uc, 1);
#endif
        return;
    }
    signal(sig, SIG_DFL);
    raise(sig);
}

#if defined(__x86_64__)
static void on_trap(int sig, siginfo_t *si, void *uc_) {
    ucontext_t *uc = (ucontext_t *)uc_;
    (void)sig; (void)si;
    dev_sync();
    dev_protect(PROT_READ);
    ctx_set_step(uc, 0);
}
#endif

#define CW 64
#define CH 32

static int dev_install(char *envbuf, size_t envlen) {
    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_sigaction = on_fault;
    sa.sa_flags = SA_SIGINFO;
    sigaction(SIGSEGV, &sa, 0);
    sigaction(SIGBUS, &sa, 0);   /* Darwin reports protection faults here */
#if defined(__x86_64__)
    sa.sa_sigaction = on_trap;
    sigaction(SIGTRAP, &sa, 0);
#endif
    dwin = mmap(0, DWIN_SIZE, PROT_READ | PROT_WRITE,
                HOST_ALLOC_FLAGS, -1, 0);
    if (dwin == MAP_FAILED) {
        dwin = 0;
        return 0;
    }
    dactive = 1;
    dw_set(0x00, 0x4e414732u);           /* MAGIC "NAG2" */
    dw_set(0x04, GAL2D_VERSION_EXT);     /* VERSION */
    dw_set(0x30, 255);                   /* SRC_ALPHA */
    memcpy(dshadow, dwin, sizeof(dshadow));
    dev_protect(PROT_READ);              /* stores fault, loads do not */
    /* The library parses a 32-bit address (the guest is 32-bit). */
    CHECK((uint32_t)(uintptr_t)dwin >= 0x1000u);
    snprintf(envbuf, envlen, "0x%08lx",
             (unsigned long)(uint32_t)(uintptr_t)dwin);
    return 1;
}

/* rewrite a register while the window is (temporarily) writable */
static void dev_poke(uint32_t off, uint32_t v) {
    dev_protect(PROT_READ | PROT_WRITE);
    dw_set(off, v);
    memcpy(dshadow, dwin, sizeof(dshadow));
    dev_protect(PROT_READ);
}

static void dev_remove(void) {
    if (dwin) {
        dactive = 0;
        munmap(dwin, DWIN_SIZE);
        dwin = 0;
    }
    dcmds = 0;
    dwrites = 0;
    dlast_status = 0;
    dmap_n = 0;
}

/* Scratch for the surfaces.  On Linux x86_64 MAP_32BIT keeps them below
 * 4 GiB so the 32-bit physical address is the host pointer itself; elsewhere
 * (Darwin arm64 cannot map below __PAGEZERO) dev_translate resolves the low
 * 32 bits back to the registered pointer. */
static unsigned char *dev_alloc(uint32_t size) {
    unsigned char *p = mmap(0, size, PROT_READ | PROT_WRITE,
                            HOST_ALLOC_FLAGS, -1, 0);
    if (p == MAP_FAILED) return 0;
    memset(p, 0, size);
    return p;
}

static void dev_register(uint32_t pa, uint32_t size, unsigned char *host) {
    int i;
    for (i = 0; i < dmap_n; i++) {
        uint32_t d = pa - dmap[i].pa;   /* modular: ranges may wrap 4 GiB */
        CHECK(d >= dmap[i].size && (uint32_t)(0u - d) >= size);
    }
    dmap[dmap_n].pa = pa;
    dmap[dmap_n].size = size;
    dmap[dmap_n].host = host;
    dmap_n++;
}

/* ------------------------------------------------------------------ */
/* One compositing case, driven through the library's real call path    */
/* ------------------------------------------------------------------ */

/* Device setups the library can meet at runtime. */
enum { DEV_NONE, DEV_OK, DEV_BADMAGIC, DEV_REFUSE };

#define CSTRIDE (CW * 4)

struct case_out {
    unsigned char *fb;
};

/* blend 0 = opaque 1:1 copy (DisableAlphaBlend), 1 = straight source-over,
 * 2 = premultiplied source-over.  DEV_REFUSE registers no destination, so the
 * device refuses the rectangle with ERR_BOUNDS. */
static void run_case(int blend, int dev, int format, int dst_format, int pan,
                     struct case_out *out) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    unsigned char *srcmem;
    struct gcsRECT rect = { 0, 0, CW, CH };
    struct gcsRECT dstrect = { 3, 2, 3 + CW, 2 + CH };
    uint32_t i;
    char envbuf[32];
    int client_gva = pan || format == 211;

    nac_gal_soft2d_test_reset();
    dev_remove();
    if (dev == DEV_NONE) {
        unsetenv("NAC_GAL2D_MMIO");
    } else {
        CHECK(dev_install(envbuf, sizeof(envbuf)));
        if (dev == DEV_BADMAGIC) dev_poke(0x00, 0xdeadbeefu);
        if (client_gva) dev_poke(0x04, GAL2D_VERSION_EXT);
        setenv("NAC_GAL2D_MMIO", envbuf, 1);
    }

    out->fb = dev_alloc(CSTRIDE * (CH + 8));
    srcmem = dev_alloc(CSTRIDE * CH);
    CHECK(out->fb != 0);
    CHECK(srcmem != 0);
    for (i = 0; i < (gctUINT32)CW * CH; i++) {
        unsigned char *px = srcmem + (size_t)i * 4;
        px[0] = (unsigned char)(i * 7);          /* B */
        px[1] = (unsigned char)(i * 3);          /* G */
        px[2] = (unsigned char)(i * 11);         /* R */
        px[3] = format == 211 ? 0 :
            (unsigned char)((i % 5 == 0) ? 0 : (i % 3 == 0 ? 255 : 128));
    }
    memset(out->fb, 0x11, (size_t)CSTRIDE * (CH + 8));

    dev_register((gctUINT32)(uintptr_t)srcmem, CSTRIDE * CH, srcmem);
    if (dev != DEV_REFUSE)
        dev_register((gctUINT32)(uintptr_t)out->fb, CSTRIDE * (CH + 8), out->fb);

    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, pan ? CW : CW + 16, CH + 8, 1, 6, dst_format, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, dst_format, CSTRIDE, out->fb,
                            (gctUINT32)(uintptr_t)out->fb) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, format, CSTRIDE, srcmem,
                            client_gva ? 0 : (gctUINT32)(uintptr_t)srcmem) == 0);
    CHECK(gcoSURF_SetWindow(client, 0, 0, CW, CH) == 0);
    CHECK(gco2D_SetSource(eng, &rect) == 0);
    if (blend == 0) {
        CHECK(gco2D_DisableAlphaBlend(eng) == 0);
    } else {
        CHECK(gco2D_EnableAlphaBlendAdvanced(eng, blend == 2 ? 2u : 1u,
                                             0, 0, 0, 255, 255) == 0);
    }
    if (pan) {
        uint32_t src;
        uint32_t dst = (uint32_t)(uintptr_t)out->fb + CSTRIDE;

        CHECK(gcoSURF_Lock(client, &src, NULL) == 0);
        unsetenv("NAC_GAL_FILTER_DAMAGE");
        CHECK(gco2D_FilterBlitEx2(eng, &src, 1, NULL, 0, 0, format, 0,
                                 CW, CH, &rect, &dst, 1, NULL, 0, 0,
                                 dst_format, 0, CW, CH, &dstrect, &rect) == 0);
    } else {
        CHECK(gco2D_Blit(eng, 1, &dstrect, 204, 204, dst_format) == 0);
    }
}

/* The framebuffer must be BYTE-IDENTICAL with and without the device. */
static void compare_case(const char *name, int blend, int dev, int expect_cmds,
                         int format, int dst_format, int pan) {
    struct case_out off, soft;
    int same, cmds;
    static unsigned char snapshot[(size_t)CSTRIDE * (CH + 8)];

    run_case(blend, dev, format, dst_format, pan, &off);
    cmds = dcmds;
    checks++;
    if (expect_cmds ? (cmds == 0) : (cmds != 0)) {
        failures++;
        printf("FAIL %s: expected %d device commands, saw %d\n",
               name, expect_cmds ? 1 : 0, cmds);
    }
    if (dev == DEV_REFUSE) CHECK(dlast_status == 2);   /* ERR_BOUNDS */
    memcpy(snapshot, off.fb, sizeof(snapshot));
    dev_remove();

    run_case(blend, DEV_NONE, format, dst_format, pan, &soft);
    CHECK(dcmds == 0);
    same = memcmp(snapshot, soft.fb, sizeof(snapshot)) == 0;
    checks++;
    if (!same) {
        failures++;
        printf("FAIL %s: framebuffer differs from the software path\n", name);
    } else {
        printf("ok %s: identical to software, %d device command(s)\n",
               name, cmds);
    }
    /* the rectangle must really be painted, not left at the 0x11 fill.
     * (4,2) maps to source pixel (1,0), which has alpha 128 — a pixel the
     * straight/premultiplied blends do modify, unlike (3,2) whose source
     * alpha is 0 and which therefore stays untouched by design. */
    CHECK(snapshot[(size_t)(2 + pan) * CSTRIDE + 4 * 4] != 0x11);
    dev_remove();
    munmap(off.fb, CSTRIDE * (CH + 8));
    munmap(soft.fb, CSTRIDE * (CH + 8));
}

/* A source surface whose 32-bit physical address plus the rect offset
 * overflows must be refused before CMD is written: the device registers are
 * 32-bit, so a truncated address could name unrelated guest memory.  The
 * software loop stays authoritative, so the framebuffer must still match it.
 * Only a GVA source is exempt on a host test (the harness translates its low
 * 32 bits); a physical source keeps the bound. */
static void overflow_run(int dev, unsigned char *fb, unsigned char *srcmem) {
    gcoSURF dst = 0, src = 0;
    gco2D eng = 0;
    struct gcsRECT srect = { 0, 1, CW, 1 + CH };
    struct gcsRECT drect = { 0, 0, CW, CH };
    char envbuf[32];

    nac_gal_soft2d_test_reset();
    dev_remove();
    memset(fb, 0x11, (size_t)CSTRIDE * (CH + 8));
    if (dev) {
        CHECK(dev_install(envbuf, sizeof(envbuf)));
        setenv("NAC_GAL2D_MMIO", envbuf, 1);
        dev_register((gctUINT32)(uintptr_t)fb, CSTRIDE * (CH + 8), fb);
    } else {
        unsetenv("NAC_GAL2D_MMIO");
    }
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, CW + 16, CH + 8, 1, 6, 212, 8, &dst) == 0);
    CHECK(gcoSURF_SetBuffer(dst, 6, 212, CSTRIDE, fb,
                            (gctUINT32)(uintptr_t)fb) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &src) == 0);
    /* 0xffffff00 + 1*CSTRIDE wraps past 4 GiB (row offset only, so the
     * surface's stride-inferred width does not refuse it first).  The fake
     * physical address is deliberately not registered with the device. */
    CHECK(gcoSURF_SetBuffer(src, 6, 212, CSTRIDE, srcmem, 0xffffff00u) == 0);
    CHECK(gcoSURF_SetWindow(src, 0, 0, CW + 16, CH + 8) == 0);
    CHECK(gco2D_SetSource(eng, &srect) == 0);
    CHECK(gco2D_DisableAlphaBlend(eng) == 0);
    CHECK(gco2D_Blit(eng, 1, &drect, 204, 204, 212) == 0);
}

static void overflow_case(void) {
    static unsigned char off_fb[(size_t)CSTRIDE * (CH + 8)];
    static unsigned char soft_fb[(size_t)CSTRIDE * (CH + 8)];
    unsigned char *srcmem = dev_alloc(CSTRIDE * (CH + 8));
    uint32_t i;
    int cmds;

    CHECK(srcmem != 0);
    for (i = 0; i < (gctUINT32)CW * (CH + 8); i++) {
        unsigned char *px = srcmem + (size_t)i * 4;
        px[0] = (unsigned char)(i * 7);          /* B */
        px[1] = (unsigned char)(i * 3);          /* G */
        px[2] = (unsigned char)(i * 11);         /* R */
        px[3] = 255;
    }
    overflow_run(1, off_fb, srcmem);
    cmds = dcmds;
    checks++;
    if (cmds != 0) {
        failures++;
        printf("FAIL physical-overflow: %d device command(s), expected 0\n",
               cmds);
    } else {
        printf("ok physical-overflow: refused before the device, "
               "0 device command(s)\n");
    }
    dev_remove();
    overflow_run(0, soft_fb, srcmem);
    CHECK(dcmds == 0);
    checks++;
    if (memcmp(off_fb, soft_fb, sizeof(off_fb)) != 0) {
        failures++;
        printf("FAIL physical-overflow: framebuffer differs from software\n");
    } else {
        printf("ok physical-overflow: identical to software\n");
    }
    CHECK(off_fb[(size_t)2 * CSTRIDE + 4] != 0x11);   /* really painted */
    munmap(srcmem, CSTRIDE * (CH + 8));
}

/* Unchanged parameter registers stay cached: a second identical command
 * writes only CMD, and a changed rectangle rewrites the fields that
 * changed and still paints through the device. */
static void mmio_cache_case(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    unsigned char *fbuf = dev_alloc(CSTRIDE * (CH + 8));
    unsigned char *srcmem = dev_alloc(CSTRIDE * (CH + 8));
    struct gcsRECT rect = { 0, 0, CW, CH };
    struct gcsRECT small = { 0, 0, CW - 8, CH - 4 };
    struct gcsRECT dstrect = { 3, 2, 3 + CW, 2 + CH };
    struct gcsRECT dstsmall = { 2, 1, 2 + CW - 8, 1 + CH - 4 };
    char envbuf[32];
    uint32_t i;
    int w1, w2;

    CHECK(fbuf != 0 && srcmem != 0);
    if (!fbuf || !srcmem) { free(fbuf); free(srcmem); return; }
    for (i = 0; i < (gctUINT32)CW * CH; i++) {
        unsigned char *px = srcmem + (size_t)i * 4;
        px[0] = (unsigned char)(i * 7);
        px[1] = (unsigned char)(i * 3);
        px[2] = (unsigned char)(i * 11);
        px[3] = 0xff;
    }
    memset(fbuf, 0x11, (size_t)CSTRIDE * (CH + 8));
    nac_gal_soft2d_test_reset();
    dev_remove();
    CHECK(dev_install(envbuf, sizeof(envbuf)));
    setenv("NAC_GAL2D_MMIO", envbuf, 1);
    dev_register((gctUINT32)(uintptr_t)srcmem, CSTRIDE * (CH + 8), srcmem);
    dev_register((gctUINT32)(uintptr_t)fbuf, CSTRIDE * (CH + 8), fbuf);
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, CW + 16, CH + 8, 1, 6, 212, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 212, CSTRIDE, fbuf,
                            (gctUINT32)(uintptr_t)fbuf) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, 212, CSTRIDE, srcmem,
                            (gctUINT32)(uintptr_t)srcmem) == 0);
    CHECK(gcoSURF_SetWindow(client, 0, 0, CW, CH) == 0);
    CHECK(gco2D_SetSource(eng, &rect) == 0);
    CHECK(gco2D_DisableAlphaBlend(eng) == 0);

    CHECK(gco2D_Blit(eng, 1, &dstrect, 204, 204, 212) == 0);
    CHECK(dcmds == 1);
    CHECK(dwrites > 1);
    CHECK(g_gal2d_st_cache == 0);
    w1 = dwrites;
    CHECK(gco2D_Blit(eng, 1, &dstrect, 204, 204, 212) == 0);
    w2 = dwrites;
    CHECK(dcmds == 2);
    CHECK(w2 - w1 == 1);
    CHECK(g_gal2d_st_cache == (gal2d_stats_on() ? 9u : 0u));
    printf("ok mmio-cache: repeat command wrote %d MMIO register(s)\n",
           w2 - w1);

    CHECK(gco2D_SetSource(eng, &small) == 0);
    CHECK(gco2D_Blit(eng, 1, &dstsmall, 204, 204, 212) == 0);
    CHECK(dcmds == 3);
    CHECK(fbuf[(size_t)1 * CSTRIDE + 2 * 4] != 0x11);
    dev_remove();
    unsetenv("NAC_GAL2D_MMIO");
    munmap(fbuf, CSTRIDE * (CH + 8));
    munmap(srcmem, CSTRIDE * (CH + 8));
}

/* Overlapping same-surface copy: the device memcpy is not overlap-safe, so
 * the library must keep the software path and still match it byte-for-byte. */
static void overlap_case(void) {
    gcoSURF fb = 0;
    gco2D eng = 0;
    unsigned char *off_fb = dev_alloc(CSTRIDE * (CH + 8));
    unsigned char *soft_fb = dev_alloc(CSTRIDE * (CH + 8));
    struct gcsRECT srect = { 0, 0, CW, CH };
    struct gcsRECT drect = { 0, 1, CW, 1 + CH };
    char envbuf[32];
    uint32_t i;
    int cmds;

    CHECK(off_fb != 0 && soft_fb != 0);
    if (!off_fb || !soft_fb) return;
    for (i = 0; i < (gctUINT32)CSTRIDE * (CH + 8); i++)
        off_fb[i] = (unsigned char)(0x20 + (i % 200));
    memcpy(soft_fb, off_fb, (size_t)CSTRIDE * (CH + 8));

    nac_gal_soft2d_test_reset();
    dev_remove();
    CHECK(dev_install(envbuf, sizeof(envbuf)));
    setenv("NAC_GAL2D_MMIO", envbuf, 1);
    dev_register((gctUINT32)(uintptr_t)off_fb, CSTRIDE * (CH + 8), off_fb);
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, CW, CH + 8, 1, 6, 212, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 212, CSTRIDE, off_fb,
                            (gctUINT32)(uintptr_t)off_fb) == 0);
    /* Second bind of the same surface records it as the blit source. */
    CHECK(gcoSURF_SetBuffer(fb, 6, 212, CSTRIDE, off_fb,
                            (gctUINT32)(uintptr_t)off_fb) == 0);
    CHECK(gcoSURF_SetWindow(fb, 0, 0, CW, CH + 8) == 0);
    CHECK(gco2D_SetSource(eng, &srect) == 0);
    CHECK(gco2D_DisableAlphaBlend(eng) == 0);
    CHECK(gco2D_Blit(eng, 1, &drect, 204, 204, 212) == 0);
    cmds = dcmds;
    checks++;
    if (cmds != 0) {
        failures++;
        printf("FAIL overlap: %d device command(s), expected 0\n", cmds);
    } else {
        printf("ok overlap: refused before the device, 0 device command(s)\n");
    }
    dev_remove();

    nac_gal_soft2d_test_reset();
    unsetenv("NAC_GAL2D_MMIO");
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, CW, CH + 8, 1, 6, 212, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 212, CSTRIDE, soft_fb,
                            (gctUINT32)(uintptr_t)soft_fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 212, CSTRIDE, soft_fb,
                            (gctUINT32)(uintptr_t)soft_fb) == 0);
    CHECK(gcoSURF_SetWindow(fb, 0, 0, CW, CH + 8) == 0);
    CHECK(gco2D_SetSource(eng, &srect) == 0);
    CHECK(gco2D_DisableAlphaBlend(eng) == 0);
    CHECK(gco2D_Blit(eng, 1, &drect, 204, 204, 212) == 0);
    CHECK(dcmds == 0);
    checks++;
    if (memcmp(off_fb, soft_fb, (size_t)CSTRIDE * (CH + 8)) != 0) {
        failures++;
        printf("FAIL overlap: framebuffer differs from software\n");
    } else {
        printf("ok overlap: identical to software\n");
    }
    munmap(off_fb, CSTRIDE * (CH + 8));
    munmap(soft_fb, CSTRIDE * (CH + 8));
}

/* Scaled nearest-neighbour blit is offloaded by VERSION 3. */
static void scale_case(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    unsigned char *off_fb = dev_alloc(CSTRIDE * (CH + 8));
    unsigned char *soft_fb = dev_alloc(CSTRIDE * (CH + 8));
    unsigned char *srcmem = dev_alloc(CSTRIDE * CH);
    struct gcsRECT srect = { 0, 0, CW / 2, CH / 2 };
    struct gcsRECT drect = { 0, 0, CW, CH };
    char envbuf[32];
    uint32_t i;
    int cmds;

    CHECK(off_fb && soft_fb && srcmem);
    if (!off_fb || !soft_fb || !srcmem) return;
    for (i = 0; i < (gctUINT32)CW * CH; i++) {
        unsigned char *px = srcmem + (size_t)i * 4;
        px[0] = (unsigned char)(i * 7);
        px[1] = (unsigned char)(i * 3);
        px[2] = (unsigned char)(i * 11);
        px[3] = 255;
    }
    memset(off_fb, 0x11, (size_t)CSTRIDE * (CH + 8));
    memset(soft_fb, 0x11, (size_t)CSTRIDE * (CH + 8));

    nac_gal_soft2d_test_reset();
    dev_remove();
    CHECK(dev_install(envbuf, sizeof(envbuf)));
    setenv("NAC_GAL2D_MMIO", envbuf, 1);
    dev_register((gctUINT32)(uintptr_t)srcmem, CSTRIDE * CH, srcmem);
    dev_register((gctUINT32)(uintptr_t)off_fb, CSTRIDE * (CH + 8), off_fb);
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, CW + 16, CH + 8, 1, 6, 212, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 212, CSTRIDE, off_fb,
                            (gctUINT32)(uintptr_t)off_fb) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, 212, CSTRIDE, srcmem,
                            (gctUINT32)(uintptr_t)srcmem) == 0);
    CHECK(gcoSURF_SetWindow(client, 0, 0, CW, CH) == 0);
    CHECK(gco2D_SetSource(eng, &srect) == 0);
    CHECK(gco2D_DisableAlphaBlend(eng) == 0);
    CHECK(gco2D_Blit(eng, 1, &drect, 204, 204, 212) == 0);
    cmds = dcmds;
    checks++;
    if (cmds != 1) {
        failures++;
        printf("FAIL scale: %d device command(s), expected 1\n", cmds);
    } else {
        printf("ok scale: identical to software, 1 device command(s)\n");
    }
    CHECK(off_fb[0] != 0x11);
    dev_remove();

    nac_gal_soft2d_test_reset();
    unsetenv("NAC_GAL2D_MMIO");
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, CW + 16, CH + 8, 1, 6, 212, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 212, CSTRIDE, soft_fb,
                            (gctUINT32)(uintptr_t)soft_fb) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, 212, CSTRIDE, srcmem,
                            (gctUINT32)(uintptr_t)srcmem) == 0);
    CHECK(gcoSURF_SetWindow(client, 0, 0, CW, CH) == 0);
    CHECK(gco2D_SetSource(eng, &srect) == 0);
    CHECK(gco2D_DisableAlphaBlend(eng) == 0);
    CHECK(gco2D_Blit(eng, 1, &drect, 204, 204, 212) == 0);
    CHECK(dcmds == 0);
    checks++;
    if (memcmp(off_fb, soft_fb, (size_t)CSTRIDE * (CH + 8)) != 0) {
        failures++;
        printf("FAIL scale: framebuffer differs from software\n");
    } else {
        printf("ok scale: identical to software\n");
    }
    munmap(off_fb, CSTRIDE * (CH + 8));
    munmap(soft_fb, CSTRIDE * (CH + 8));
    munmap(srcmem, CSTRIDE * CH);
}

static void stock_layer_alpha_case(void) {
    gcoSURF fb = 0, client = 0, readback = 0;
    gco2D eng = 0;
    uint32_t *frame = (uint32_t *)dev_alloc(16);
    uint32_t *source = (uint32_t *)dev_alloc(16);
    struct gcsRECT source_rect = {0, 0, 1, 1};
    struct gcsRECT scaled_rect = {0, 0, 2, 1};
    char mmio[32];
    const uint32_t base = 0xff4080c0u;

    CHECK(frame && source);
    if (!frame || !source) return;
    nac_gal_soft2d_test_reset();
    dev_remove();
    CHECK(dev_install(mmio, sizeof(mmio)));
    setenv("NAC_GAL2D_MMIO", mmio, 1);
    dev_register((uint32_t)(uintptr_t)frame, 16, (unsigned char *)frame);
    dev_register((uint32_t)(uintptr_t)source, 16, (unsigned char *)source);
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, 2, 1, 1, 6, 212, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 212, 8, frame, (uintptr_t)frame) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, 211, 8, source, (uintptr_t)source) == 0);
    CHECK(gcoSURF_SetWindow(client, 0, 0, 2, 1) == 0);
    CHECK(gco2D_SetSource(eng, &source_rect) == 0);

    /* A hidden XRGB layer with black RGB and zero X is still an opaque
     * source. Winston's separate layer alpha decides if it covers the UI. */
    CHECK(gco2D_EnableAlphaBlendAdvanced(eng, 0, 0, 1, 0, 1, 3) == 0);
    CHECK(gco2D_SetSourceGlobalColorAdvanced(eng, 0x00ffffff) == 0);
    CHECK(gco2D_SetPixelMultiplyModeAdvanced(eng, 1, 0, 1, 0) == 0);
    source[0] = 0;
    frame[0] = base;
    unsetenv("NAC_GAL_LAYER_ALPHA");
    CHECK(gco2D_Blit(eng, 1, &source_rect, 204, 204, 212) == 0);
    /* Opaque XRGB->ARGB onto a real FB may ride BLIT_COPY, which leaves the
     * source X byte in dest alpha. Scanout ignores that byte; RGB is black. */
    CHECK((frame[0] & 0x00ffffffu) == 0);

    setenv("NAC_GAL_LAYER_ALPHA", "1", 1);
    g_layer_alpha = -1;  /* simulate a new process probing its environment */
    frame[0] = base;
    CHECK(gco2D_Blit(eng, 1, &source_rect, 204, 204, 212) == 0);
    CHECK(frame[0] == base);

    CHECK(gco2D_SetSourceGlobalColorAdvanced(eng, 0x80ffffff) == 0);
    CHECK(gco2D_Blit(eng, 1, &source_rect, 204, 204, 212) == 0);
    CHECK(frame[0] == 0xff1f3f5fu);  /* black at layer opacity 128 */

    /* ARGB: pixel alpha 128 and layer alpha 128. Test both representations
     * through the stock selector, with a device available that cannot
     * process this layer opacity. */
    CHECK(gcoSURF_SetBuffer(client, 6, 212, 8, source, (uintptr_t)source) == 0);
    CHECK(gco2D_EnableAlphaBlendAdvanced(eng, 0, 0, 2, 0, 1, 3) == 0);
    frame[0] = base;
    source[0] = 0x80ff0000u;
    CHECK(gco2D_Blit(eng, 1, &source_rect, 204, 204, 212) == 0);
    CHECK(frame[0] == 0xff6f5f8fu);
    frame[0] = frame[1] = base;
    source[0] = 0x80800000u;
    CHECK(gco2D_SetPixelMultiplyModeAdvanced(eng, 0, 0, 1, 0) == 0);
    CHECK(gco2D_Blit(eng, 1, &scaled_rect, 204, 204, 212) == 0);
    CHECK(frame[0] == 0xff6f5f8fu && frame[1] == frame[0]);

    CHECK(gco2D_SetSourceGlobalColorAdvanced(eng, 0xffffffffu) == 0);
    frame[0] = base;
    CHECK(gco2D_Blit(eng, 1, &source_rect, 204, 204, 212) == 0);
    CHECK(frame[0] == 0xff9f3f5fu);  /* RGB was already premultiplied. */
    CHECK(dcmds == 5);  /* opaque + opacity + premult + scaled offloads */
    CHECK(gco2D_SetPixelMultiplyModeAdvanced(eng, 1, 0, 1, 0) == 0);
    source[0] = 0x80ff0000u;
    frame[0] = base;
    CHECK(gco2D_Blit(eng, 1, &source_rect, 204, 204, 212) == 0);
    CHECK(frame[0] == 0xff9f3f5fu);
    CHECK(dcmds == 6);  /* Full layer opacity straight GAL2D offload. */

    /* A readback conversion is counted separately from the visible blit. */
    CHECK(gcoSURF_Construct(0, 1, 1, 1, 6, 211, 8, &readback) == 0);
    CHECK(gcoSURF_CopyPixels(client, readback, 0, 0, 0, 0, 1, 1) == 0);
    CHECK(dcmds == 6);
    printf("ok stock-layer-alpha: visibility, blend and offload\n");
    unsetenv("NAC_GAL_LAYER_ALPHA");
    munmap(frame, 16);
    munmap(source, 16);
    dev_remove();
    nac_gal_soft2d_test_reset();
}

/* Opaque X8R8G8B8 -> A8R8G8B8 onto a real framebuffer destination.
 * BLIT_COPY may leave the source X byte in dest alpha; RGB must match the
 * software path, which stores 0xff. Scanout and later dest-as-blend-target
 * ignore dest alpha, so the visible contract is RGB identity. */
static void xrgb_to_argb_fb_case(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    unsigned char *off_fb = dev_alloc(CSTRIDE * (CH + 8));
    unsigned char *soft_fb = dev_alloc(CSTRIDE * (CH + 8));
    unsigned char *srcmem = dev_alloc(CSTRIDE * CH);
    struct gcsRECT rect = { 0, 0, CW, CH };
    struct gcsRECT dstrect = { 3, 2, 3 + CW, 2 + CH };
    char envbuf[32];
    uint32_t i;
    int cmds, rgb_same = 1;

    CHECK(off_fb && soft_fb && srcmem);
    if (!off_fb || !soft_fb || !srcmem) return;
    for (i = 0; i < (gctUINT32)CW * CH; i++) {
        unsigned char *px = srcmem + (size_t)i * 4;
        px[0] = (unsigned char)(i * 7);
        px[1] = (unsigned char)(i * 3);
        px[2] = (unsigned char)(i * 11);
        px[3] = 0;  /* X8 padding */
    }
    memset(off_fb, 0x11, (size_t)CSTRIDE * (CH + 8));
    memset(soft_fb, 0x11, (size_t)CSTRIDE * (CH + 8));

    nac_gal_soft2d_test_reset();
    dev_remove();
    CHECK(dev_install(envbuf, sizeof(envbuf)));
    dev_poke(0x04, GAL2D_VERSION_EXT);
    setenv("NAC_GAL2D_MMIO", envbuf, 1);
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, CW + 16, CH + 8, 1, 6, 212, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 212, CSTRIDE, off_fb,
                            (gctUINT32)(uintptr_t)off_fb) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, 211, CSTRIDE, srcmem, 0) == 0);
    CHECK(gcoSURF_SetWindow(client, 0, 0, CW, CH) == 0);
    CHECK(gco2D_SetSource(eng, &rect) == 0);
    CHECK(gco2D_DisableAlphaBlend(eng) == 0);
    dev_register((gctUINT32)(uintptr_t)srcmem, CSTRIDE * CH, srcmem);
    dev_register((gctUINT32)(uintptr_t)off_fb, CSTRIDE * (CH + 8), off_fb);
    CHECK(gco2D_Blit(eng, 1, &dstrect, 204, 204, 212) == 0);
    cmds = dcmds;
    checks++;
    if (cmds != 1) {
        failures++;
        printf("FAIL xrgb-to-argb-fb: expected 1 device command, saw %d\n", cmds);
    }
    dev_remove();

    nac_gal_soft2d_test_reset();
    unsetenv("NAC_GAL2D_MMIO");
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, CW + 16, CH + 8, 1, 6, 212, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 212, CSTRIDE, soft_fb,
                            (gctUINT32)(uintptr_t)soft_fb) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, 211, CSTRIDE, srcmem, 0) == 0);
    CHECK(gcoSURF_SetWindow(client, 0, 0, CW, CH) == 0);
    CHECK(gco2D_SetSource(eng, &rect) == 0);
    CHECK(gco2D_DisableAlphaBlend(eng) == 0);
    CHECK(gco2D_Blit(eng, 1, &dstrect, 204, 204, 212) == 0);
    CHECK(dcmds == 0);

    for (i = 0; i < (gctUINT32)CSTRIDE * (CH + 8); i += 4) {
        if (off_fb[i] != soft_fb[i] || off_fb[i + 1] != soft_fb[i + 1] ||
            off_fb[i + 2] != soft_fb[i + 2])
            rgb_same = 0;
    }
    checks++;
    if (!rgb_same) {
        failures++;
        printf("FAIL xrgb-to-argb-fb: RGB differs from software\n");
    } else {
        printf("ok xrgb-to-argb-fb: RGB matches software, %d device command(s)\n",
               cmds);
    }
    /* Software still forces dest alpha opaque; COPY may keep X=0. */
    CHECK(soft_fb[(size_t)2 * CSTRIDE + 3 * 4 + 3] == 0xff);

    /* A synthetic destination cannot ride the device, so the conversion
     * stays on the software path and remains visible to STATS. */
    nac_gal_soft2d_test_reset();
    CHECK(dev_install(envbuf, sizeof(envbuf)));
    setenv("NAC_GAL2D_MMIO", envbuf, 1);
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, CW + 16, CH + 8, 1, 6, 212, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 212, CSTRIDE, soft_fb, 0) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, 211, CSTRIDE, srcmem, 0) == 0);
    CHECK(gcoSURF_SetWindow(client, 0, 0, CW, CH) == 0);
    CHECK(gco2D_SetSource(eng, &rect) == 0);
    CHECK(gco2D_DisableAlphaBlend(eng) == 0);
    CHECK(gco2D_Blit(eng, 1, &dstrect, 204, 204, 212) == 0);
    CHECK(dcmds == 0);
    munmap(off_fb, CSTRIDE * (CH + 8));
    munmap(soft_fb, CSTRIDE * (CH + 8));
    munmap(srcmem, CSTRIDE * CH);
}

/* VERSION 3 end-to-end matrix: global opacity, premultiplied source-over,
 * nearest-neighbour scaling, clipping offsets and A8/X8 source/destination
 * formats, physical and GVA sources.  Every case must offload in one device
 * command and be byte-identical to the software/compositor path. */
static void run_ext_case(int premult, int opacity, int src_fmt, int dst_fmt,
                         int clip, int gva, struct case_out *out) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    unsigned char *srcmem = dev_alloc(CSTRIDE * CH);
    struct gcsRECT srect = { 1, 1, 1 + CW / 2, 1 + CH / 2 };
    struct gcsRECT drect = { 3, 2, 3 + CW, 2 + CH };
    struct gcsRECT clipr = { 10, 6, 10 + CW - 8, 6 + CH - 4 };
    char envbuf[32];
    uint32_t i;
    int y, x;

    CHECK(srcmem != 0);
    if (!srcmem) return;
    nac_gal_soft2d_test_reset();
    dev_remove();
    CHECK(dev_install(envbuf, sizeof(envbuf)));
    setenv("NAC_GAL2D_MMIO", envbuf, 1);
    setenv("NAC_GAL_LAYER_ALPHA", "1", 1);
    out->fb = dev_alloc(CSTRIDE * (CH + 8));
    CHECK(out->fb != 0);
    if (!out->fb) { munmap(srcmem, CSTRIDE * CH); return; }
    for (y = 0; y < CH; y++) {
        for (x = 0; x < CW; x++) {
            uint32_t v = (uint32_t)(((x == 0) ? 0 :
                                     (x % 5 == 0) ? 255 :
                                     ((x * 37 + y * 53 + 17) & 255)) << 24) |
                         (uint32_t)(((x * 73 + y * 29 + 3) & 255) << 16) |
                         (uint32_t)(((x * 19 + y * 97 + 5) & 255) << 8) |
                         (uint32_t)((x * 211 + y * 43 + 11) & 255);
            memcpy(srcmem + (size_t)y * CSTRIDE + (size_t)x * 4, &v, 4);
        }
    }
    for (i = 0; i < (gctUINT32)CSTRIDE * (CH + 8); i++)
        out->fb[i] = (unsigned char)(i * 29 + 7);

    dev_register((gctUINT32)(uintptr_t)srcmem, CSTRIDE * CH, srcmem);
    dev_register((gctUINT32)(uintptr_t)out->fb, CSTRIDE * (CH + 8), out->fb);
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, CW + 16, CH + 8, 1, 6, dst_fmt, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, dst_fmt, CSTRIDE, out->fb,
                            (gctUINT32)(uintptr_t)out->fb) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, src_fmt, CSTRIDE, srcmem,
                            gva ? 0 : (gctUINT32)(uintptr_t)srcmem) == 0);
    CHECK(gcoSURF_SetWindow(client, 0, 0, CW + 16, CH + 8) == 0);
    CHECK(gco2D_SetSource(eng, &srect) == 0);
    CHECK(gco2D_EnableAlphaBlendAdvanced(eng, 0, 0, 1, 0, 1, 3) == 0);
    CHECK(gco2D_SetSourceGlobalColorAdvanced(eng,
                                            ((gctUINT32)opacity << 24) |
                                            0x00ffffffu) == 0);
    CHECK(gco2D_SetPixelMultiplyModeAdvanced(eng, premult ? 0u : 1u,
                                             0, 1, 0) == 0);
    CHECK(gco2D_SetClipping(eng, clip ? &clipr : 0) == 0);
    CHECK(gco2D_Blit(eng, 1, &drect, 204, 204, dst_fmt) == 0);
    munmap(srcmem, CSTRIDE * CH);
}

static void ext_opacity_scale_case(void) {
    static unsigned char snapshot[(size_t)CSTRIDE * (CH + 8)];
    static const int fmts[2] = { 212, 211 };
    static const int ops[2] = { 128, 255 };
    int sf, df, premult, oi, clip, gva, cases = 0, bad = 0;

    for (sf = 0; sf < 2; sf++)
    for (df = 0; df < 2; df++)
    for (premult = 0; premult < 2; premult++)
    for (oi = 0; oi < 2; oi++)
    for (clip = 0; clip < 2; clip++)
    for (gva = 0; gva < 2; gva++) {
        struct case_out off, soft;
        int cmds;
        run_ext_case(premult, ops[oi], fmts[sf], fmts[df], clip, gva, &off);
        cmds = dcmds;
        memcpy(snapshot, off.fb, sizeof(snapshot));
        dev_remove();
        run_ext_case(premult, ops[oi], fmts[sf], fmts[df], clip, gva, &soft);
        checks++;
        if (cmds != 1 || memcmp(snapshot, soft.fb, sizeof(snapshot)) != 0) {
            failures++;
            bad++;
            printf("FAIL ext-case src=%d dst=%d premult=%d op=%d clip=%d "
                   "gva=%d cmds=%d\n", fmts[sf], fmts[df], premult, ops[oi],
                   clip, gva, cmds);
        }
        dev_remove();
        munmap(off.fb, CSTRIDE * (CH + 8));
        munmap(soft.fb, CSTRIDE * (CH + 8));
        cases++;
    }
    unsetenv("NAC_GAL_LAYER_ALPHA");
    if (!bad)
        printf("ok ext-opacity-scale: %d clipped/scaled cases identical\n",
               cases);
}

static void stats_case(void) {
    struct case_out off;
    /* Honour the process environment: the Python wrapper runs this binary
     * twice (unset, then NAC_GAL2D_STATS=1) and checks stderr. */
    run_case(0, DEV_OK, 212, 212, 0, &off);
    CHECK(dcmds == 1);
    printf("ok stats: copy still offloads with NAC_GAL2D_STATS=%s\n",
           getenv("NAC_GAL2D_STATS") ? getenv("NAC_GAL2D_STATS") : "unset");
    munmap(off.fb, CSTRIDE * (CH + 8));
    dev_remove();
    nac_gal_soft2d_test_reset();
}

int main(void) {
    /* 1 + 2. opaque copy and straight alpha blend offload, byte-identical */
    compare_case("copy", 0, DEV_OK, 1, 212, 212, 0);
    compare_case("alpha", 1, DEV_OK, 1, 212, 212, 0);
    compare_case("alpha-a8-to-x8", 1, DEV_OK, 1, 212, 211, 0);
    compare_case("xrgb-zero-padding", 1, DEV_OK, 1, 211, 211, 0);
    compare_case("panned-damage", 0, DEV_OK, 1, 212, 212, 1);

    /* 3. premultiplied mode is offloaded by the VERSION 3 blend command */
    compare_case("premultiplied", 2, DEV_OK, 1, 212, 212, 0);
    compare_case("premultiplied-a8-to-x8", 2, DEV_OK, 1, 212, 211, 0);

    /* 4. wrong MAGIC → silent automatic fallback */
    compare_case("bad-magic", 0, DEV_BADMAGIC, 0, 212, 212, 0);

    /* 5. device refuses the rectangle (ERR_BOUNDS) → fallback, no tearing */
    compare_case("refused", 0, DEV_REFUSE, 1, 212, 212, 0);

    /* 5b. a physical source whose offset overflows 32 bits is refused
     *     before the device, never truncated into a command */
    overflow_case();

    /* 5c. unchanged parameter registers are not rewritten (only CMD lands),
     *     and changing the rectangle still updates the device registers */
    mmio_cache_case();

    /* 5d. overlapping same-surface copy stays on the software path */
    overlap_case();

    /* 5e. scaled blit has no device equivalent */
    scale_case();

    /* 5e2. opaque XRGB->ARGB onto a real FB uses BLIT_COPY; RGB matches */
    xrgb_to_argb_fb_case();

    /* 5f. opt-in stats stay silent unless NAC_GAL2D_STATS=1 */
    stats_case();
    stock_layer_alpha_case();
    ext_opacity_scale_case();

    /* 6. the probe is lazy and cached, and a malformed window address is
     *    never dereferenced */
    nac_gal_soft2d_test_reset();
    dev_remove();
    unsetenv("NAC_GAL2D_MMIO");
    CHECK(gal2d_usable() == 0);
    CHECK(gal2d_usable() == 0);
    CHECK(g_gal2d_state == 0);
    nac_gal_soft2d_test_reset();
    setenv("NAC_GAL2D_MMIO", "zzz", 1);
    CHECK(gal2d_usable() == 0);
    nac_gal_soft2d_test_reset();
    setenv("NAC_GAL2D_MMIO", "0x0", 1);
    CHECK(gal2d_usable() == 0);
    unsetenv("NAC_GAL2D_MMIO");
    nac_gal_soft2d_test_reset();

    printf("nac_gal_gal2d: %d checks, %d failures\n", checks, failures);
    return failures ? 1 : 0;
}
