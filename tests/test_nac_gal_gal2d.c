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
 * harness registers surfaces with a 32-bit physical address that is also
 * a real host pointer (MAP_32BIT), i.e. the identity mapping a
 * physically-addressed device sees.  That is exactly how the real
 * plugin hands the framebuffer over (gcoSURF_SetBuffer arg6 =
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
 *   4. the premultiplied alpha mode is never offloaded (blend_px's
 *      premultiplied arithmetic has no device equivalent).
 *
 * Compiled and run natively by tests/test_nac_gal_gal2d.py.
 * vehicle_tested=false · installable=false · installability_verified=false
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <signal.h>
#include <ucontext.h>
#include <sys/mman.h>
#ifndef _GNU_SOURCE
#define _GNU_SOURCE 1
#endif
#ifndef REG_EFL
#define REG_EFL 17     /* x86_64 glibc gregs[] index of EFLAGS */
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
static int dlast_status;                 /* status of the last command   */

struct dev_surf { uint32_t pa, size; unsigned char *host; };
static struct dev_surf dmap[4];
static int dmap_n;

static uint32_t dw_get(uint32_t off) {
    uint32_t v;
    memcpy(&v, dwin + off, 4);
    return v;
}
static void dw_set(uint32_t off, uint32_t v) {
    memcpy(dwin + off, &v, 4);
}

/* Translate the guest physical address the library wrote back to host
 * memory (identity mapping is what the harness registered). */
static unsigned char *dev_translate(uint32_t pa, uint32_t len) {
    int i;
    for (i = 0; i < dmap_n; i++) {
        if (pa >= dmap[i].pa && (uint64_t)pa + len <= (uint64_t)dmap[i].pa + dmap[i].size) {
            return dmap[i].host + (pa - dmap[i].pa);
        }
    }
    return 0;
}

static uint32_t dev_blend_px(uint32_t d, uint32_t src) {
    uint32_t a = (src >> 24) & 0xff, r, g, b;
    if (a == 0) return d;
    if (a >= 255) return (src & 0x00ffffffu) | 0xff000000u;
    r = (((src >> 16) & 0xff) * a + ((d >> 16) & 0xff) * (255 - a)) / 255;
    g = (((src >> 8) & 0xff) * a + ((d >> 8) & 0xff) * (255 - a)) / 255;
    b = ((src & 0xff) * a + (d & 0xff) * (255 - a)) / 255;
    return 0xff000000u | (r << 16) | (g << 8) | b;
}

/* Same span rule as nac_gal2d_span(), then the command itself. */
static uint32_t dev_exec(uint32_t cmd) {
    uint32_t w = dw_get(0x14), h = dw_get(0x18), bpp = dw_get(0x34);
    uint32_t dst = dw_get(0x1c), dstride = dw_get(0x20);
    uint32_t src = dw_get(0x24), sstride = dw_get(0x28), color = dw_get(0x2c);
    uint32_t row_bytes = w * bpp, y, x;
    uint64_t dspan, sspan;
    unsigned char *dbase, *sbase;

    if (!w || !h || bpp < 1 || bpp > 4 || row_bytes / bpp != w) return 1;
    /* For this fixture, registered physical and virtual addresses are
     * identity-mapped. Check the flag separately for the v2 client. */
    CHECK(dw_get(0x38) == (dw_get(0x04) == 2 ? 1u : 0u));
    if ((cmd == 3 && bpp != 4) || dw_get(0x30) != 255) return 3;
    if (dstride < row_bytes) return 1;
    dspan = (uint64_t)(h - 1) * dstride + row_bytes;
    sspan = dspan;
    if (cmd != 1) {
        if (sstride < row_bytes) return 1;
        sspan = (uint64_t)(h - 1) * sstride + row_bytes;
        sbase = dev_translate(src, (uint32_t)sspan);
        if (!sbase) return 2;
    } else {
        sbase = 0;
    }
    dbase = dev_translate(dst, (uint32_t)dspan);
    if (!dbase) return 2;
    for (y = 0; y < h; y++) {
        unsigned char *drow = dbase + (size_t)y * dstride;
        unsigned char *srow = sbase ? sbase + (size_t)y * sstride : 0;
        if (cmd == 1) {
            unsigned char px[4];
            px[0] = color & 0xff; px[1] = (color >> 8) & 0xff;
            px[2] = (color >> 16) & 0xff; px[3] = (color >> 24) & 0xff;
            for (x = 0; x < w; x++) memcpy(drow + (size_t)x * bpp, px, bpp);
        } else if (cmd == 2) {
            memcpy(drow, srow, row_bytes);
        } else {
            for (x = 0; x < w; x++) {
                uint32_t d, s;
                memcpy(&d, drow + (size_t)x * 4, 4);
                memcpy(&s, srow + (size_t)x * 4, 4);
                d = dev_blend_px(d, s);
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

static void on_segv(int sig, siginfo_t *si, void *uc_) {
    ucontext_t *uc = (ucontext_t *)uc_;
    uintptr_t a = (uintptr_t)si->si_addr;
    (void)sig;
    if (dactive && a >= (uintptr_t)dwin && a < (uintptr_t)dwin + DWIN_SIZE) {
        dev_protect(PROT_READ | PROT_WRITE);
        /* trap right after the retried instruction so dev_sync() can see
         * the value the library stored */
        uc->uc_mcontext.gregs[REG_EFL] |= 0x100;
        return;
    }
    signal(SIGSEGV, SIG_DFL);
    raise(SIGSEGV);
}

static void on_trap(int sig, siginfo_t *si, void *uc_) {
    ucontext_t *uc = (ucontext_t *)uc_;
    (void)sig; (void)si;
    dev_sync();
    dev_protect(PROT_NONE);
    uc->uc_mcontext.gregs[REG_EFL] &= ~0x100;
}

#define CW 64
#define CH 32

static int dev_install(char *envbuf, size_t envlen) {
    struct sigaction sa;
    memset(&sa, 0, sizeof(sa));
    sa.sa_sigaction = on_segv;
    sa.sa_flags = SA_SIGINFO;
    sigaction(SIGSEGV, &sa, 0);
    sa.sa_sigaction = on_trap;
    sigaction(SIGTRAP, &sa, 0);
    dwin = mmap(0, DWIN_SIZE, PROT_READ | PROT_WRITE,
                MAP_PRIVATE | MAP_ANONYMOUS | MAP_32BIT, -1, 0);
    if (dwin == MAP_FAILED) {
        dwin = 0;
        return 0;
    }
    dactive = 1;
    dw_set(0x00, 0x4e414732u);           /* MAGIC "NAG2" */
    dw_set(0x04, 1);                     /* VERSION */
    dw_set(0x30, 255);                   /* SRC_ALPHA */
    memcpy(dshadow, dwin, sizeof(dshadow));
    dev_protect(PROT_NONE);
    snprintf(envbuf, envlen, "0x%lx", (unsigned long)(uintptr_t)dwin);
    return 1;
}

/* rewrite a register while the window is (temporarily) writable */
static void dev_poke(uint32_t off, uint32_t v) {
    dev_protect(PROT_READ | PROT_WRITE);
    dw_set(off, v);
    memcpy(dshadow, dwin, sizeof(dshadow));
    dev_protect(PROT_NONE);
}

static void dev_remove(void) {
    if (dwin) {
        dactive = 0;
        munmap(dwin, DWIN_SIZE);
        dwin = 0;
    }
    dcmds = 0;
    dlast_status = 0;
    dmap_n = 0;
}

/* 32-bit-addressable scratch, so physical == host pointer (identity map). */
static unsigned char *dev_alloc(uint32_t size) {
    unsigned char *p = mmap(0, size, PROT_READ | PROT_WRITE,
                            MAP_PRIVATE | MAP_ANONYMOUS | MAP_32BIT, -1, 0);
    if (p == MAP_FAILED) return 0;
    memset(p, 0, size);
    return p;
}

static void dev_register(uint32_t pa, uint32_t size, unsigned char *host) {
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
static void run_case(int blend, int dev, int format, int pan, struct case_out *out) {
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
        if (client_gva) dev_poke(0x04, 2);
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
    CHECK(gcoSURF_Construct(0, pan ? CW : CW + 16, CH + 8, 1, 6, format, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, format, CSTRIDE, out->fb,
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
                                 format, 0, CW, CH, &dstrect, &rect) == 0);
    } else {
        CHECK(gco2D_Blit(eng, 1, &dstrect, 204, 204, format) == 0);
    }
}

/* The framebuffer must be BYTE-IDENTICAL with and without the device. */
static void compare_case(const char *name, int blend, int dev, int expect_cmds,
                         int format, int pan) {
    struct case_out off, soft;
    int same, cmds;
    static unsigned char snapshot[(size_t)CSTRIDE * (CH + 8)];

    run_case(blend, dev, format, pan, &off);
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

    run_case(blend, DEV_NONE, format, pan, &soft);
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

int main(void) {
    /* 1 + 2. opaque copy and straight alpha blend offload, byte-identical */
    compare_case("copy", 0, DEV_OK, 1, 212, 0);
    compare_case("alpha", 1, DEV_OK, 1, 212, 0);
    compare_case("xrgb-zero-padding", 1, DEV_OK, 0, 211, 0);
    compare_case("panned-damage", 0, DEV_OK, 1, 212, 1);

    /* 3. premultiplied mode has no device equivalent: never offloaded */
    compare_case("premultiplied", 2, DEV_OK, 0, 212, 0);

    /* 4. wrong MAGIC → silent automatic fallback */
    compare_case("bad-magic", 0, DEV_BADMAGIC, 0, 212, 0);

    /* 5. device refuses the rectangle (ERR_BOUNDS) → fallback, no tearing */
    compare_case("refused", 0, DEV_REFUSE, 1, 212, 0);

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
