/*
 * test_nac_gal_soft2d.c — offline host behaviour tests for
 * emulator-rt/guest-src/nac_gal_soft2d.c (the 32-symbol software libGAL).
 *
 * The shim source is #included directly (it has no header by design — the
 * ABI is the 32 exported gco* symbols).  Compiled NATIVELY by
 * tests/test_nac_gal_soft2d.py; the same source is separately cross-built
 * for ARM by emulator-rt/guest-src/build_gal_soft2d.sh and ABI-checked
 * from its ELF.  No QEMU, no firmware bytes, no device access.
 *
 * The plugin call sequences below replicate the verified stock call sites in
 * decomp/viv-shim/gco_callsites_full.txt (create_buffer @0xff20, blit
 * @0x58fc, scaled blit @0x6a60, version query @0x3ed0).
 *
 * vehicle_tested=false · installable=false · installability_verified=false
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* No <unistd.h>: the shim declares its own libc prototypes (write returns
 * int), which conflicts with the host header. <sys/wait.h> gives waitpid()
 * and the W* macros without pulling unistd in; declare the rest here. */
#include <sys/wait.h>
extern pid_t fork(void);
extern int pipe(int *);
extern long read(int, void *, unsigned long);
extern int close(int);
extern void _exit(int);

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
/* 1. HAL version query — plugin check_version @0x3e90..0x3ed0         */
/* ------------------------------------------------------------------ */
static void test_version_query(void) {
    unsigned char buf[320];
    gceSTATUS rc;
    nac_gal_soft2d_test_reset();
    memset(buf, 0, sizeof(buf));
    ((gctUINT32 *)(void *)buf)[0] = 38;                 /* HAL version info */
    rc = gcoOS_DeviceControl(0, 0x7530, buf, 320, buf, 320);
    CHECK(rc == 0);
    CHECK(((gctUINT32 *)(void *)buf)[0x20 / 4] == 5);   /* plugin compares == 5 */
    CHECK(((gctUINT32 *)(void *)buf)[0x24 / 4] == 0);
    CHECK(((gctUINT32 *)(void *)buf)[0x28 / 4] == 11);
    CHECK(((gctUINT32 *)(void *)buf)[0x2c / 4] == 41671);

    /* a different HAL sub-command: success, zeroed status word */
    memset(buf, 0xAA, sizeof(buf));
    ((gctUINT32 *)(void *)buf)[0] = 7;
    rc = gcoOS_DeviceControl(0, 0x7530, buf, 320, buf, 320);
    CHECK(rc == 0);
    CHECK(((gctUINT32 *)(void *)buf)[0x20 / 4] == 0);
}

/* ------------------------------------------------------------------ */
/* 2. InitLocalDisplayInfo — one pointer cell followed by the cookie.  */
/* ------------------------------------------------------------------ */
static void test_init_local_display_info(void) {
    struct {
        void *info;
        gctUINT32 display[2];
    } frame = { 0, { 0x31415926u, 42 } };
    CHECK(gcoOS_InitLocalDisplayInfo(frame.display, &frame.info) == 0);
    CHECK(frame.info == 0);
    CHECK(frame.display[0] == 0x31415926u);
    CHECK(frame.display[1] == 42);
}

/* ------------------------------------------------------------------ */
/* 3. Engine acquisition — gcoHAL_Get2DEngine @0x16160                 */
/* ------------------------------------------------------------------ */
static void test_get_2d_engine(void) {
    gco2D e1 = 0, e2 = 0;
    nac_gal_soft2d_test_reset();
    CHECK(gcoHAL_Get2DEngine(0, &e1) == 0);
    CHECK(e1 != 0);
    CHECK(gcoHAL_Get2DEngine(0, &e2) == 0);
    CHECK(e1 == e2);                                    /* singleton */
}

/* ------------------------------------------------------------------ */
/* 4. QueryFormat — returns a POINTER to the static descriptor;        */
/*    descriptor +0x04 = format id, +0x10 = bits per pixel (values     */
/*    recovered from libGAL's own table); -13 for unsupported.         */
/* ------------------------------------------------------------------ */
static void test_query_format(void) {
    const unsigned char *d = 0;
    gctUINT32 id = 0, bits = 0;
    nac_gal_soft2d_test_reset();
    CHECK(gcoSURF_QueryFormat(212, &d) == 0);
    CHECK(d != 0);
    memcpy(&id, d + 4, 4);   CHECK(id == 212);
    memcpy(&bits, d + 0x10, 4); CHECK(bits == 32);
    /* ARM descriptors carry 32-bit pointers, even on a 64-bit test host. */
    for (unsigned i = 0; i < GAL_FMT_DESC_COUNT; i++) {
        const unsigned offsets[] = {0, 0x50, 0x5c};
        const void *ptrs[] = {
            g_fmtmeta[i].name, g_fmtsub_A, g_fmtmeta[i].sub_b,
        };
        CHECK(gcoSURF_QueryFormat(g_fmtmeta[i].format, &d) == 0);
        CHECK(d == g_fmtdesc[i]);
        for (unsigned j = 0; j < sizeof(offsets) / sizeof(offsets[0]); j++) {
            gctUINT32 stored;
            memcpy(&stored, d + offsets[j], 4);
            CHECK(stored == (gctUINT32)(gal_uintptr)ptrs[j]);
        }
    }

    CHECK(gcoSURF_QueryFormat(211, &d) == 0);
    memcpy(&bits, d + 0x10, 4); CHECK(bits == 32);       /* X8R8G8B8 */
    CHECK(gcoSURF_QueryFormat(210, &d) == 0);
    memcpy(&bits, d + 0x10, 4); CHECK(bits == 24);       /* R8G8B8 */
    CHECK(gcoSURF_QueryFormat(300, &d) == 0);
    memcpy(&bits, d + 0x10, 4); CHECK(bits == 16);       /* A4B4G4R4 */
    CHECK(gcoSURF_QueryFormat(313, &d) == 0);
    memcpy(&bits, d + 0x10, 4); CHECK(bits == 16);       /* B4G4R4A4 */
    CHECK(gcoSURF_QueryFormat(102, &d) == 0);
    memcpy(&bits, d + 0x10, 4); CHECK(bits == 8);        /* INDEX8 */
    CHECK(gcoSURF_QueryFormat(316, &d) == 0);
    memcpy(&bits, d + 0x10, 4); CHECK(bits == 32);       /* B8G8R8A8 */
    CHECK(gcoSURF_QueryFormat(9999, &d) == -13);   /* mvn r0,#12 */
}

/* ------------------------------------------------------------------ */
/* 5. SurfaceConstruct + metadata round-trip (Construct @0xd24c shape) */
/* ------------------------------------------------------------------ */
static void test_surface_metadata(void) {
    gcoSURF s = 0;
    gctUINT32 w = 0, h = 0, dep = 0, fmt = 0, stride = 0, tiling = 0, ct = 77;
    gctPOINTER logical = 0;
    nac_gal_soft2d_test_reset();
    CHECK(gcoSURF_Construct(0, 100, 50, 1, 6, 212, 8, &s) == 0);
    CHECK(s != 0);
    CHECK(gcoSURF_GetSize(s, &w, &h, &dep) == 0);
    CHECK(w == 100 && h == 50 && dep == 1);
    CHECK(gcoSURF_GetAlignedSize(s, &w, &h, &stride) == 0);
    CHECK(w == 100 && h == 50 && stride == 400);         /* 100px * 4B */
    gctUINT32 type = 0;
    CHECK(gcoSURF_GetFormat(s, &type, &fmt) == 0);
    CHECK(type == 6);
    fmt = 0;
    CHECK(gcoSURF_GetFormat(s, 0, &fmt) == 0);
    CHECK(fmt == 212);
    CHECK(gcoSURF_GetTiling(s, &tiling) == 0);
    CHECK(tiling == 0);
    CHECK(gcoSURF_SetColorType(s, 5) == 0);
    CHECK(gcoSURF_GetColorType(s, &ct) == 0);
    CHECK(ct == 5);
    /* Lock returns the CPU pointer (plugin's memcpy fallback relies on it)
     * and a resolvable stock-style bus address (white-producer fix: the
     * plugin caches it into obj+0x1c via helper @0x44c8) */
    { gctUINT32 phys = 1;
      CHECK(gcoSURF_Lock(s, &phys, &logical) == 0);
      CHECK(logical != 0);
      CHECK(phys != 0 && phys != 0xFFFFFFFFu); }
    CHECK(gcoSURF_Unlock(s, 0) == 0);
    CHECK(gcoSURF_Destroy(s) == 0);
    /* double destroy of the same handle: refcount already freed — the shim
     * must NOT crash (plugin fini order tolerance) */
    CHECK(gcoSURF_Destroy(s) == 0);
}

/* Reference/destroy refcounting */
static void test_reference_surface(void) {
    gcoSURF s = 0;
    gctUINT32 w = 0;
    nac_gal_soft2d_test_reset();
    CHECK(gcoSURF_Construct(0, 8, 8, 1, 6, 211, 1, &s) == 0);
    CHECK(gcoSURF_ReferenceSurface(s) == 0);
    CHECK(gcoSURF_Destroy(s) == 0);          /* refcount 2 -> 1, still alive */
    CHECK(gcoSURF_GetSize(s, &w, 0, 0) == 0);
    CHECK(w == 8);
    CHECK(gcoSURF_Destroy(s) == 0);          /* 1 -> 0, freed */
}

/* ConstructWrapper (create_buffer @0xff80 shape) + SetWindow */
static void test_construct_wrapper(void) {
    gcoSURF s = 0;
    gctUINT32 w = 0, h = 0;
    nac_gal_soft2d_test_reset();
    CHECK(gcoSURF_ConstructWrapper(0, &s) == 0);
    CHECK(s != 0);
    CHECK(gcoSURF_SetWindow(s, 4, 6, 100, 50) == 0);
    CHECK(gcoSURF_GetSize(s, &w, &h, 0) == 0);
    CHECK(w == 100 && h == 50);              /* SetWindow seeds geometry */
    CHECK(gcoSURF_Destroy(s) == 0);
}

/* ------------------------------------------------------------------ */
/* 6. THE pixel path — replicate the plugin's create_buffer + blit:    */
/*    target fb surface via SetBuffer(physical=smem), client source    */
/*    via ConstructWrapper+SetBuffer(CPU pointer), opaque copy.        */
/* ------------------------------------------------------------------ */
static void test_opaque_blit_to_fb(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    unsigned char *fbmem, *srcmem;
    gctUINT32 i;
    struct gcsRECT src_rect = { 0, 0, 64, 32 };
    struct gcsRECT dst_rect = { 8, 4, 72, 36 };
    const int FBS = 1920 * 4;                /* fb stride, plugin's fbdev init */
    nac_gal_soft2d_test_reset();
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);

    /* fb: Construct(0,1920,720,1,6,211,8,&fb) then SetBuffer wraps the mmap */
    CHECK(gcoSURF_Construct(0, 1920, 720, 1, 6, 211, 8, &fb) == 0);
    fbmem = calloc((size_t)FBS, 1440);
    CHECK(fbmem != 0);
    memset(fbmem, 0x11, (size_t)FBS * 1440);
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, FBS, fbmem, 0x40000000u) == 0);

    /* W61 slot 3: viv-output +0x104f8 supplies no fourth argument. */
    CHECK(gcoSURF_SetBuffer(fb, 6, 0xd4, 0x1e00, fbmem, 0x40000000u) == 0);
    CHECK(gcoSURF_Lock(fb, 0, 0) == 0);
    CHECK(gcoSURF_Unlock(fb, 0) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, FBS, fbmem, 0x40000000u) == 0);

    /* client: ConstructWrapper + SetBuffer with the wl_shm CPU pointer */
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    srcmem = calloc((size_t)64 * 4, 32);
    CHECK(srcmem != 0);
    for (i = 0; i < 64u * 32u; i++) {
        unsigned char *px = srcmem + i * 4;
        px[0] = (unsigned char)i;            /* B */
        px[1] = (unsigned char)(i * 3);      /* G */
        px[2] = (unsigned char)(i * 7);      /* R */
        px[3] = 0xff;                        /* A — 212 is A8R8G8B8 */
    }
    CHECK(gcoSURF_SetBuffer(client, 6, 212, 64 * 4, srcmem, 0) == 0);

    /* plugin blit sequence: SetSource(@0x5804) then Blit(@0x58fc, ROP 0xCC) */
    CHECK(gco2D_SetSource(eng, &src_rect) == 0);
    CHECK(gco2D_Blit(eng, 1, &dst_rect, 204, 204, 212) == 0);

    /* dest pixels at (8..71, 4..35) equal source pixels; fb base untouched */
    { int x, y;
      for (y = 0; y < 32; y++) {
          for (x = 0; x < 64; x++) {
              unsigned char *d = fbmem + (size_t)(4 + y) * FBS + (size_t)(8 + x) * 4;
              unsigned char *s = srcmem + (size_t)y * 64 * 4 + (size_t)x * 4;
              if (memcmp(d, s, 4) != 0) {
                  printf("FAIL pixel (%d,%d): dst=%02x%02x%02x%02x src=%02x%02x%02x%02x\n",
                         x, y, d[0], d[1], d[2], d[3], s[0], s[1], s[2], s[3]);
                  failures++; checks++;
                  return;
              }
          }
      }
      checks++;
    }
    /* outside the dest rect the fb keeps its 0x11 fill */
    CHECK((unsigned char)fbmem[0] == 0x11);
    CHECK((unsigned char)fbmem[(size_t)3 * FBS + 100] == 0x11);
    free(fbmem);
    free(srcmem);
}

/* ------------------------------------------------------------------ */
/* 7. Alpha blend — EnableAlphaBlendAdvanced(@0x120b8, 7 args) then    */
/*    Blit; straight mode (the plugin's declared mode per the design   */
/*    note) must compute out = (s*a + d*(255-a))/255.                  */
/* ------------------------------------------------------------------ */
static void test_alpha_blend(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    unsigned char *fbmem, *srcmem;
    struct gcsRECT rect = { 0, 0, 4, 1 };
    nac_gal_soft2d_test_reset();
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, 64, 8, 1, 6, 211, 8, &fb) == 0);
    fbmem = calloc((size_t)64 * 4, 8);
    CHECK(fbmem != 0);
    /* dest = pure red */
    { gctUINT32 i; for (i = 0; i < 64u * 8u; i++) {
          unsigned char *px = fbmem + i * 4;
          px[0] = 0; px[1] = 0; px[2] = 0xff; px[3] = 0xff; } }
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, 64 * 4, fbmem, 0x50000000u) == 0);

    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    srcmem = calloc((size_t)4 * 4, 1);
    CHECK(srcmem != 0);
    { /* source: blue with alpha 128 (straight semantics) */
      unsigned char *px = srcmem;
      px[0] = 0xff; px[1] = 0; px[2] = 0; px[3] = 128; }
    CHECK(gcoSURF_SetBuffer(client, 6, 212, 4 * 4, srcmem, 0) == 0);

    CHECK(gco2D_SetSource(eng, &rect) == 0);
    CHECK(gco2D_EnableAlphaBlendAdvanced(eng, 1, 0, 0, 0, 255, 255) == 0);
    CHECK(gco2D_Blit(eng, 1, &rect, 204, 204, 212) == 0);

    { unsigned char *d = fbmem;
      int er = (0 * 128 + 255 * 127) / 255;   /* 127 */
      int eg = 0;
      int eb = (255 * 128 + 0 * 127) / 255;   /* 128 */
      CHECK(d[0] == (unsigned char)eb);
      CHECK(d[1] == (unsigned char)eg);
      CHECK(d[2] == (unsigned char)er);
      CHECK(d[3] == 0xff); }

    /* DisableAlphaBlend → plain copy again */
    CHECK(gco2D_DisableAlphaBlend(eng) == 0);
    CHECK(gco2D_Blit(eng, 1, &rect, 204, 204, 212) == 0);
    CHECK(fbmem[0] == 0xff && fbmem[2] == 0x00);
    free(fbmem);
    free(srcmem);
}

/* ------------------------------------------------------------------ */
/* 8. Clipping — gco2D_SetClipping(@0x5718) restricts the DEST area.   */
/* ------------------------------------------------------------------ */
static void test_clipping(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    unsigned char *fbmem, *srcmem;
    struct gcsRECT rect = { 0, 0, 8, 8 };
    struct gcsRECT clip = { 2, 2, 6, 6 };
    int x, y;
    nac_gal_soft2d_test_reset();
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, 32, 32, 1, 6, 211, 8, &fb) == 0);
    fbmem = calloc((size_t)32 * 4, 32);
    CHECK(fbmem != 0);
    memset(fbmem, 0, (size_t)32 * 4 * 32);
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, 32 * 4, fbmem, 0x60000000u) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    srcmem = calloc((size_t)8 * 4, 8);
    CHECK(srcmem != 0);
    memset(srcmem, 0xAB, (size_t)8 * 4 * 8);
    CHECK(gcoSURF_SetBuffer(client, 6, 212, 8 * 4, srcmem, 0) == 0);
    CHECK(gco2D_SetSource(eng, &rect) == 0);
    CHECK(gco2D_SetClipping(eng, &clip) == 0);
    CHECK(gco2D_Blit(eng, 1, &rect, 204, 204, 212) == 0);
    /* inside the clip: blitted */
    CHECK(fbmem[(size_t)2 * 32 * 4 + 2 * 4] == 0xAB);
    CHECK(fbmem[(size_t)5 * 32 * 4 + 5 * 4] == 0xAB);
    /* outside the clip: untouched */
    CHECK(fbmem[1 * 32 * 4 + 1 * 4] == 0x00);
    CHECK(fbmem[6 * 32 * 4 + 6 * 4] == 0x00);
    CHECK(fbmem[0] == 0x00);
    (void)x; (void)y;
    free(fbmem);
    free(srcmem);
}

/* ------------------------------------------------------------------ */
/* 9. Scaled blit — gco2D_FilterBlitEx2(@0x6a60) with the verified     */
/*    anchored positions: arg2 = &src address cell, arg7 = src format, */
/*    arg9/10 = src w/h, arg11 = src rect*, arg12 = &dst address cell, */
/*    arg17 = dst format, arg21 = dst rect*.  Nearest-neighbour.       */
/* ------------------------------------------------------------------ */
static void test_filter_blit_scaled(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    unsigned char *fbmem, *srcmem;
    gctUINT32 srcaddr = 0x70001000u, dstaddr = 0x70010000u;
    struct gcsRECT src_rect = { 0, 0, 10, 10 };
    struct gcsRECT dst_rect = { 0, 0, 20, 20 };
    nac_gal_soft2d_test_reset();
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, 64, 64, 1, 6, 211, 8, &fb) == 0);
    fbmem = calloc((size_t)64 * 4, 64);
    CHECK(fbmem != 0);
    memset(fbmem, 0, (size_t)64 * 4 * 64);
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, 64 * 4, fbmem, dstaddr) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    srcmem = calloc((size_t)10 * 4, 10);
    CHECK(srcmem != 0);
    { int x, y;
      for (y = 0; y < 10; y++)
          for (x = 0; x < 10; x++) {
              unsigned char *px = srcmem + (size_t)y * 40 + (size_t)x * 4;
              px[0] = 0; px[1] = 0; px[2] = (unsigned char)(x * 25); px[3] = 0xff; } }
    CHECK(gcoSURF_SetBuffer(client, 6, 212, 40, srcmem, srcaddr) == 0);

    /* Require both address arrays to work independently of bound state. */
    g_2d.source = 0;
    g_2d.target = 0;
    const gctUINT32 src_stride = 40, dst_stride = 256;
    CHECK(gco2D_FilterBlitEx2(eng,
                            &srcaddr, 1, &src_stride, 1, 0, 212, 0, 10, 10,
                            &src_rect,
                            &dstaddr, 1, &dst_stride, 1, 0, 211, 0, 64, 64,
                            &dst_rect, 0) == 0);

    /* dst(15,15) ← src(7,7); dst(0,0) ← src(0,0) */
    { unsigned char *d = fbmem + (size_t)15 * 64 * 4 + 15 * 4;
      unsigned char *s = srcmem + (size_t)7 * 40 + 7 * 4;
      CHECK(d[2] == s[2]); }
    { unsigned char *d = fbmem;
      unsigned char *s = srcmem;
      CHECK(d[2] == s[2]); }
    free(fbmem);
    free(srcmem);
}

/* ------------------------------------------------------------------ */
/* 10. SetTarget address binding — @0x50fc passes the fb's GPU address */
/* ------------------------------------------------------------------ */
static void test_set_target_binding(int deferred) {
    gcoSURF fb = 0, client = 0, other = 0;
    gco2D eng = 0;
    unsigned char *fbmem, *srcmem;
    unsigned char fallback[8 * 8 * 4] = {0};
    const gctUINT32 fbaddr = 0x40000000u, fb_stride = 1920 * 4;
    const unsigned char untouched[sizeof(fallback)] = {0};
    struct gcsRECT rect = { 0, 0, 4, 4 };
    nac_gal_soft2d_test_reset();
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);

    /* Bind a different surface first so automatic target selection
     * cannot mask a failed SetTarget. The stock call uses byte stride. */
    CHECK(gcoSURF_ConstructWrapper(0, &other) == 0);
    CHECK(gcoSURF_SetBuffer(other, 6, 212, 32, fallback, 0) == 0);
    if (deferred)
        CHECK(gco2D_SetTarget(eng, fbaddr, fb_stride, 0, 0) == 0);

    /* Cover both an already registered address and a deferred binding
     * completed by SetBuffer. */
    CHECK(gcoSURF_Construct(0, 1920, 720, 1, 6, 211, 8, &fb) == 0);
    fbmem = calloc((size_t)1920 * 4, 1440);
    CHECK(fbmem != 0);
    memset(fbmem, 0, (size_t)1920 * 4 * 1440);
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, fb_stride, fbmem, fbaddr) == 0);
    if (!deferred)
        CHECK(gco2D_SetTarget(eng, fbaddr, fb_stride, 0, 0) == 0);

    /* client buffer (physical + CPU pointer); the plugin's SetGenericSource
     * address-cell binding must select IT as the blit source */
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    srcmem = calloc((size_t)4 * 4, 4);
    CHECK(srcmem != 0);
    memset(srcmem, 0x77, (size_t)4 * 4 * 4);
    CHECK(gcoSURF_SetBuffer(client, 6, 212, 16, srcmem, 0x70001000u) == 0);
    { const gctUINT32 srcaddr = 0x70001000u, src_stride = 16;
      g_2d.source = 0;
      CHECK(gco2D_SetGenericSource(eng, &srcaddr, 1, &src_stride, 1,
                                   0, 212, 0, 4, 4) == 0); }

    /* The selected framebuffer receives the blit, preserving both inputs. */
    CHECK(gco2D_Blit(eng, 1, &rect, 204, 204, 212) == 0);
    { int hit = 0; size_t i;
      for (i = 0; i < (size_t)4 * 4 * 4; i++) if (srcmem[i] != 0x77) hit = 1;
      CHECK(hit == 0);                              /* client untouched */
      CHECK(fbmem[(size_t)3 * 1920 * 4 + 3 * 4] == 0x77); }  /* fb got pixels */
    CHECK(memcmp(fallback, untouched, sizeof(fallback)) == 0);
    free(fbmem);
    free(srcmem);
}

/* ------------------------------------------------------------------ */
/* 11. No-source Blit — SetSourceGlobalColorAdvanced is recorded-only: */
/*     a Blit with no bound source must NOT fabricate pixels (D8).     */
/*     Stock evidence: both plugin callsites (@0x11ff4/@0x12a1c, white */
/*     = mvn r1,#0) sit inside composite passes that always bind a     */
/*     real source via SetGenericSource (white multiply = identity);   */
/*     the plugin imports no gco2D_Clear.                              */
/* ------------------------------------------------------------------ */
static void test_global_color_fill(void) {
    gcoSURF fb = 0;
    gco2D eng = 0;
    unsigned char *fbmem;
    struct gcsRECT rect = { 1, 1, 5, 3 };
    nac_gal_soft2d_test_reset();
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, 16, 16, 1, 6, 211, 8, &fb) == 0);
    fbmem = calloc((size_t)16 * 4, 16);
    CHECK(fbmem != 0);
    memset(fbmem, 0x42, (size_t)16 * 4 * 16);
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, 64, fbmem, 0) == 0);
    CHECK(gco2D_SetSourceGlobalColorAdvanced(eng, 0x0000FF00u) == 0);
    /* no source bound: the blit must leave every pixel untouched */
    CHECK(gco2D_Blit(eng, 1, &rect, 204, 204, 0) == 0);
    { size_t i; int changed = 0;
      for (i = 0; i < (size_t)16 * 4 * 16; i++)
          if (fbmem[i] != 0x42) changed = 1;
      CHECK(changed == 0); }
    free(fbmem);
}

/* REGRESSION (white producer, slot 3 /tmp/w61-lvds-default-slot3): replay
 * the plugin's stock buffer-resolve flow — helper @0x44c8 Locks the
 * Construct'd source surface and caches Lock's PHYSICAL output into its
 * address cell obj+0x1c (@0x460c), then SetGenericSource addresses the
 * source through that cell.  The shim must give every Construct'd surface a
 * resolvable address (stock: galcore allocation), so the composite binds the
 * real surface and copies its actual bytes — no fabricated white fill. */
static void test_unresolved_source_white_fill(void) {
    const gctUINT32 fb_phys = 0x45700000u, stride = 16;
    gctUINT32 source_phys = 1, frame[16];
    gcoSURF fb = 0, source = 0;
    gco2D engine = 0;
    gctPOINTER cpu = 0;
    struct gcsRECT rect = {0, 0, 4, 4};
    nac_gal_soft2d_test_reset();
    memset(frame, 0xEE, sizeof(frame));
    CHECK(gcoHAL_Get2DEngine(0, &engine) == 0);
    CHECK(gcoSURF_Construct(0, 4, 4, 1, 6, 212, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 212, stride, frame, fb_phys) == 0);
    /* the Construct'd source: stock gives it a bus address at allocation */
    CHECK(gcoSURF_Construct(0, 4, 4, 1, 6, 211, 1, &source) == 0);
    CHECK(gcoSURF_Lock(source, &source_phys, &cpu) == 0);
    CHECK(source_phys != 0);                        /* resolvable (was 0) */
    CHECK(source_phys != 0xFFFFFFFFu);
    CHECK(source_phys != fb_phys);                  /* synthetic space */
    CHECK(cpu != 0);                                /* real backing bytes */
    /* the plugin's composite pass, exactly as traced at runtime */
    CHECK(gco2D_SetTarget(engine, fb_phys, stride, 0, 0) == 0);
    CHECK(gco2D_SetSourceGlobalColorAdvanced(engine, 0xffffffffu) == 0);
    CHECK(gco2D_EnableAlphaBlendAdvanced(engine, 0, 0, 1, 0, 1, 0) == 0);
    CHECK(gco2D_SetGenericSource(engine, &source_phys, 1, &stride, 1,
                                 0, 211, 0, 4, 4) == 0);
    CHECK(g_2d.source != 0);                        /* source matched now */
    CHECK(gco2D_SetClipping(engine, &rect) == 0);
    CHECK(gco2D_SetSource(engine, &rect) == 0);
    CHECK(gcoSURF_Lock(fb, 0, &cpu) == 0);
    CHECK(gco2D_Blit(engine, 1, &rect, 204, 204, 212) == 0);
    CHECK(gcoSURF_Unlock(fb, 0) == 0);
    /* the source is a freshly allocated X8R8G8B8 surface: its real bytes
     * (opaque black — X treated as opaque) are composited; the framebuffer
     * must NOT turn white and must not stay 0xEE untouched either */
    for (unsigned i = 0; i < sizeof(frame) / sizeof(frame[0]); i++) {
        CHECK(frame[i] != 0xffffffffu);                 /* no white producer */
        CHECK((frame[i] & 0x00ffffffu) == 0u);          /* black pixels */
        CHECK((frame[i] >> 24) == 0xffu);               /* opaque (X8 source) */
    }
}

/* ------------------------------------------------------------------ */
/* 12. CopyPixels @0xd4d0 and MapUserSurface @0xd2f8                   */
/* ------------------------------------------------------------------ */
static void test_copy_pixels_and_map_user(void) {
    gcoSURF a = 0, b = 0;
    unsigned char *amem, *bmem;
    gctPOINTER locked = 0;
    gctUINT32 i, stride = 0;
    nac_gal_soft2d_test_reset();
    CHECK(gcoSURF_Construct(0, 16, 16, 1, 6, 212, 1, &a) == 0);
    CHECK(gcoSURF_Construct(0, 16, 16, 1, 6, 212, 1, &b) == 0);
    amem = calloc((size_t)16 * 4, 16);
    bmem = calloc((size_t)16 * 4, 16);
    CHECK(amem != 0 && bmem != 0);
    for (i = 0; i < 16u * 16u * 4u; i += 4) {
        amem[i] = (unsigned char)i; amem[i + 1] = (unsigned char)(i >> 3);
        amem[i + 2] = (unsigned char)(i >> 5); amem[i + 3] = 0xff;
    }
    CHECK(gcoSURF_SetBuffer(a, 6, 212, 64, amem, 0) == 0);
    CHECK(gcoSURF_SetBuffer(b, 6, 212, 64, bmem, 0) == 0);
    CHECK(gcoSURF_MapUserSurface(b, 0, bmem, 0xFFFFFFFFu) == 0);
    CHECK(gcoSURF_CopyPixels(a, b, 2, 1, 0, 0, 5, 2) == 0);
    CHECK(memcmp(amem + 64 + 8, bmem, 20) == 0);
    CHECK(memcmp(amem + 128 + 8, bmem + 64, 20) == 0);
    CHECK(bmem[20] == 0);
    CHECK(bmem[128] == 0);
    CHECK(gcoSURF_CopyPixels(a, b, 2, 1, 0, 3, 5, -2) == 0);
    CHECK(memcmp(amem + 128 + 8, bmem + 192, 20) == 0);
    CHECK(memcmp(amem + 64 + 8, bmem + 256, 20) == 0);

    /* MapUserSurface wraps caller memory; Physical==-1 ("map it") must
     * leave the surface with a resolvable stock-style bus address */
    CHECK(gcoSURF_MapUserSurface(b, 0, amem, 0xFFFFFFFFu) == 0);
    { gctUINT32 phys = 0;
      CHECK(gcoSURF_Lock(b, &phys, &locked) == 0);
      CHECK(locked == (gctPOINTER)amem);
      CHECK(phys != 0 && phys != 0xFFFFFFFFu); }
    CHECK(gcoSURF_GetAlignedSize(b, 0, 0, &stride) == 0);
    CHECK(stride == 64);
    free(amem);
    free(bmem);
}

/* ------------------------------------------------------------------ */
/* 13. RGB565-class sources — the plugin's 16bpp paths (300/209/302)   */
/* ------------------------------------------------------------------ */
static void test_16bpp_source(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    unsigned char *fbmem;
    unsigned short *srcmem;
    struct gcsRECT rect = { 0, 0, 2, 1 };
    nac_gal_soft2d_test_reset();
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, 4, 4, 1, 6, 211, 8, &fb) == 0);
    fbmem = calloc((size_t)16, 4);
    CHECK(fbmem != 0);
    memset(fbmem, 0, 16);
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, 16, fbmem, 0) == 0);

    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    srcmem = calloc((size_t)4, 2);
    CHECK(srcmem != 0);
    /* format 300 = A4B4G4R4: pixel {A=15,B=4,G=8,R=12} = 0xF48C */
    srcmem[0] = 0xF48Cu;
    srcmem[1] = 0x0000u;
    CHECK(gcoSURF_SetBuffer(client, 6, 300, 4, srcmem, 0) == 0);
    CHECK(gco2D_SetSource(eng, &rect) == 0);
    CHECK(gco2D_Blit(eng, 1, &rect, 204, 204, 300) == 0);
    /* r = 12*17 = 204, g = 8*17 = 136, b = 4*17 = 68, a ignored (X8R8G8B8) */
    CHECK(fbmem[0] == 68);
    CHECK(fbmem[1] == 136);
    CHECK(fbmem[2] == 204);
    free(fbmem);
    free(srcmem);
}

/* ------------------------------------------------------------------ */
/* 14. NOBLIT kill switch (runtime crash-isolation aid)                */
/* ------------------------------------------------------------------ */
static void test_noblit_switch(void) {
    gcoSURF fb = 0;
    gco2D eng = 0;
    unsigned char *fbmem;
    struct gcsRECT rect = { 0, 0, 2, 2 };
    nac_gal_soft2d_test_reset();
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, 8, 8, 1, 6, 211, 8, &fb) == 0);
    fbmem = calloc((size_t)32, 8);
    CHECK(fbmem != 0);
    memset(fbmem, 0x42, (size_t)32 * 8);
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, 32, fbmem, 0) == 0);
    if (putenv("NAC_GAL_SOFT2D_NOBLIT=1") != 0) { CHECK(0); }
    g_noblit = -1;                                /* re-arm detection */
    CHECK(gco2D_Blit(eng, 1, &rect, 204, 204, 0) == 0);
    CHECK((unsigned char)fbmem[0] == 0x42);      /* untouched */
    /* full cleanup: an EMPTY value would still be a non-NULL getenv hit
     * and silently disable every later blit in the process */
    if (unsetenv("NAC_GAL_SOFT2D_NOBLIT") != 0) { CHECK(0); }
    g_noblit = -1;                                /* re-arm detection */
    free(fbmem);
}

/* ------------------------------------------------------------------ */
/* 15. gco2D_Flush is a no-op returning success (stock @0x36256720)    */
/* ------------------------------------------------------------------ */
static void test_flush_noop(void) {
    CHECK(gco2D_Flush((gco2D)&g_2d) == 0);
}

/* ------------------------------------------------------------------ */
/* 16. Synthetic address space — non-overlap, page offsets, reuse,     */
/*     exhaustion.  The white-producer fix's 1 MiB step UNDER-lapped   */
/*     fb-sized surfaces (1920x720x4 = ~5.3 MiB/page, ~11 MiB          */
/*     double-buffered): the sixth-and-later surfaces' addresses      */
/*     resolved to the wrong (earliest range-covering) surface.       */
/* ------------------------------------------------------------------ */
static void test_phys_nonoverlap_regression(void) {
    gcoSURF a = 0, b = 0, c = 0;
    gco2D eng = 0;
    gctUINT32 pa = 1, pb = 1, pc = 1;
    gctPOINTER cpu = 0;
    nac_gal_soft2d_test_reset();
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    /* three fb-sized (1920x720, X8R8G8B8) Construct'd surfaces */
    CHECK(gcoSURF_Construct(0, 1920, 720, 1, 6, 211, 8, &a) == 0);
    CHECK(gcoSURF_Construct(0, 1920, 720, 1, 6, 211, 8, &b) == 0);
    CHECK(gcoSURF_Construct(0, 1920, 720, 1, 6, 211, 8, &c) == 0);
    CHECK(gcoSURF_Lock(a, &pa, &cpu) == 0);
    CHECK(gcoSURF_Lock(b, &pb, &cpu) == 0);
    CHECK(gcoSURF_Lock(c, &pc, &cpu) == 0);
    CHECK(pa && pb && pc);
    { gctUINT32 *pixels = cpu;
      pixels[319] = 1;
      pixels[320] = 1;
      pixels[1599] = 0xff000001u;
      pixels[1600] = 1;
      trace_whd_input((struct shim_surf *)c);
      ((struct shim_surf *)c)->format = GAL_FMT_A8R8G8B8;
      trace_whd_input((struct shim_surf *)c);
      CHECK(pixels[320] == 1); }
    /* the regression: with the old 1 MiB step, b's and c's addresses sat
     * inside a's double-buffer range and resolved to a */
    { gctUINT32 span = 1920u * 4u * 720u;      /* one page */
      CHECK(pb >= pa + span);                  /* beyond page 0 */
      CHECK(pc >= pb + span);
      CHECK(resolve_surface(pb) == (struct shim_surf *)b);
      CHECK(resolve_surface(pc) == (struct shim_surf *)c); }
    /* page-1 offset addressing still stays within the owning surface */
    { gctUINT32 page1_a = pa + 1920u * 4u * 720u;
      CHECK(resolve_surface(page1_a) == (struct shim_surf *)a);
      CHECK(resolve_surface(page1_a) != (struct shim_surf *)b); }
    /* exact cell values always beat any covering range */
    CHECK(resolve_surface(pb) == (struct shim_surf *)b);
}

static void test_phys_reuse_after_destroy(void) {
    gcoSURF a = 0, b = 0;
    gctUINT32 pa = 1, pb = 1;
    gctPOINTER cpu = 0;
    nac_gal_soft2d_test_reset();
    CHECK(gcoSURF_Construct(0, 1920, 720, 1, 6, 211, 8, &a) == 0);
    CHECK(gcoSURF_Lock(a, &pa, &cpu) == 0);
    CHECK(pa != 0);
    CHECK(gcoSURF_Destroy(a) == 0);            /* frees the block */
    CHECK(gcoSURF_Construct(0, 1920, 720, 1, 6, 211, 8, &b) == 0);
    CHECK(gcoSURF_Lock(b, &pb, &cpu) == 0);
    CHECK(pb == pa);                           /* first-fit reuse */
}

static void test_phys_exhaustion_no_wrap(void) {
    gcoSURF a = 0, b = 0;
    gctUINT32 pa = 1, pb = 1;
    gctPOINTER cpu = 0;
    struct shim_surf *sa;
    nac_gal_soft2d_test_reset();
    CHECK(gcoSURF_Construct(0, 16, 16, 1, 6, 211, 8, &a) == 0);
    CHECK(gcoSURF_Lock(a, &pa, &cpu) == 0);
    CHECK(pa != 0);
    /* drive the bump pointer to the ceiling: the next allocation must
     * fail cleanly (address 0), never wrap and alias live ranges */
    g_phys_bump = GAL_PHYS_CEIL;
    CHECK(gcoSURF_Construct(0, 16, 16, 1, 6, 211, 8, &b) == 0);
    CHECK(gcoSURF_Lock(b, &pb, &cpu) == 0);
    CHECK(pb == 0);                            /* no wraparound alias */
    sa = (struct shim_surf *)b;
    CHECK(sa->phys_size == 0);
    /* the address-less surface still works through the real backing:
     * it can be bound as a source by recency and blitted */
    { gcoSURF fb = 0; unsigned char *fbmem; struct gcsRECT rect = {0,0,2,2};
      gctUINT32 fbphys = 0x45700000u;
      CHECK(gcoSURF_Construct(0, 4, 4, 1, 6, 212, 8, &fb) == 0);
      fbmem = calloc((size_t)16, 4);
      CHECK(fbmem != 0);
      memset(fbmem, 0, 16);
      CHECK(gcoSURF_SetBuffer(fb, 6, 212, 16, fbmem, fbphys) == 0);
      g_2d.source = (struct shim_surf *)b;     /* recency binding path */
      CHECK(gco2D_SetTarget(0, fbphys, 16, 0, 0) == 0);
      CHECK(gco2D_Blit(0, 1, &rect, 204, 204, 212) == 0);
      { /* real composited bytes: opaque black (B,G,R=0, A=0xff) */
        CHECK(fbmem[0] == 0 && fbmem[1] == 0 && fbmem[2] == 0);
        CHECK(fbmem[3] == 0xff); }
      free(fbmem); }
    (void)sa;
}

static void test_resolve_exact_beats_range(void) {
    gcoSURF big = 0, real = 0;
    gctUINT32 pbig = 1, preal;
    gctPOINTER cpu = 0;
    nac_gal_soft2d_test_reset();
    /* a large synthetic-ranged surface ... */
    CHECK(gcoSURF_Construct(0, 1920, 720, 1, 6, 211, 8, &big) == 0);
    CHECK(gcoSURF_Lock(big, &pbig, &cpu) == 0);
    CHECK(pbig != 0);
    /* ... and a surface whose REAL address lands inside big's range
     * (possible when the guest hands out bus addresses in the same
     * region): exact match must win over the covering range */
    preal = pbig + 0x1000u;
    { unsigned char *mem = calloc((size_t)16, 4);
      CHECK(mem != 0);
      CHECK(gcoSURF_ConstructWrapper(0, &real) == 0);
      CHECK(gcoSURF_SetBuffer(real, 6, 212, 16, mem, preal) == 0);
      CHECK(resolve_surface(preal) == (struct shim_surf *)real);
      CHECK(resolve_surface(pbig) == (struct shim_surf *)big);
      free(mem); }
}

/* ------------------------------------------------------------------ */
/* 16b. A client bus address (and offsets into it) must not bind an    */
/*     earlier Construct'd 1920x720 XRGB calloc whose CPU mapping     */
/*     happens to cover that address.  That steal copies the black    */
/*     XRGB surface over the ARGB FOND_trame background.              */
/* ------------------------------------------------------------------ */
static void test_resolve_client_not_stolen_by_xrgb_logical(void) {
    gcoSURF black = 0, client = 0, fb = 0;
    gco2D eng = 0;
    gctUINT32 pblack = 0, pclient, fbphys = 0x45700000u;
    gctPOINTER cpu = 0;
    unsigned char *mem, *fbmem;
    struct shim_surf *sb, *sc;
    struct gcsRECT rect = { 0, 0, 4, 1 };
    int i;
    nac_gal_soft2d_test_reset();
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, 1920, 720, 1, 6, 211, 8, &black) == 0);
    CHECK(gcoSURF_Lock(black, &pblack, &cpu) == 0);
    sb = (struct shim_surf *)black;
    CHECK(sb->logical != 0);
    CHECK(sb->owned == 1);
    CHECK(sb->format == GAL_FMT_X8R8G8B8);
    /* Offset into the black surface's CPU mapping, not its synthetic base. */
    pclient = (gctUINT32)(gal_uintptr)sb->logical + 16u;
    CHECK(pclient != pblack);
    mem = calloc(64, 4);
    CHECK(mem != 0);
    if (!mem) return;
    for (i = 0; i < 64; i++) {
        mem[i * 4 + 0] = 0x20;          /* B */
        mem[i * 4 + 1] = 0x40;          /* G */
        mem[i * 4 + 2] = 0x80;          /* R */
        mem[i * 4 + 3] = 0xff;          /* A */
    }
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, 212, 64 * 4, mem, pclient) == 0);
    CHECK(gcoSURF_SetWindow(client, 0, 0, 64, 1) == 0);
    sc = (struct shim_surf *)client;
    CHECK(resolve_surface(pclient) == sc);
    CHECK(resolve_surface(pclient + 4u) == sc);
    CHECK(resolve_surface(pclient + 4u) != sb);
    CHECK(resolve_surface(pblack) == sb);

    /* FilterBlit of the client offset must paint the client ARGB pixels,
     * not the black XRGB calloc. */
    CHECK(gcoSURF_ConstructWrapper(0, &fb) == 0);
    fbmem = calloc((size_t)16, 4);
    CHECK(fbmem != 0);
    if (!fbmem) { free(mem); return; }
    memset(fbmem, 0x11, 16 * 4);
    CHECK(gcoSURF_SetBuffer(fb, 6, 212, 16, fbmem, fbphys) == 0);
    CHECK(gcoSURF_SetWindow(fb, 0, 0, 4, 1) == 0);
    {
        gctUINT32 src_addr = pclient; /* exact base still owns the client */
        gctUINT32 src_stride = 64 * 4;
        gctUINT32 dst_addr = fbphys;
        gctUINT32 dst_stride = 16;
        CHECK(gco2D_SetGenericSource(eng, &src_addr, 1, &src_stride, 1,
                                     0, 212, 0, 4, 1) == 0);
        CHECK(gco2D_FilterBlitEx2(eng, &src_addr, 1, &src_stride, 1, 0, 212, 0,
                                  4, 1, &rect, &dst_addr, 1, &dst_stride, 1, 0,
                                  212, 0, 4, 1, &rect, 0) == 0);
    }
    CHECK(fbmem[0] == 0x20 && fbmem[1] == 0x40 && fbmem[2] == 0x80);

    /* Offset addressing into the client must still see the client, not the
     * black XRGB surface whose CPU range covers pclient+4. */
    memset(fbmem, 0x11, 16 * 4);
    {
        gctUINT32 src_addr = pclient + 4u;
        gctUINT32 src_stride = 64 * 4;
        gctUINT32 dst_addr = fbphys;
        gctUINT32 dst_stride = 16;
        struct gcsRECT one = { 0, 0, 1, 1 };
        /* After the resolver binds the client, FilterBlit applies
         * src_off = addr - physical, so this samples pixel 1. */
        CHECK(gco2D_FilterBlitEx2(eng, &src_addr, 1, &src_stride, 1, 0, 212, 0,
                                  4, 1, &one, &dst_addr, 1, &dst_stride, 1, 0,
                                  212, 0, 4, 1, &one, 0) == 0);
    }
    CHECK(fbmem[0] == 0x20 && fbmem[1] == 0x40 && fbmem[2] == 0x80);
    CHECK(!(fbmem[0] == 0 && fbmem[1] == 0 && fbmem[2] == 0));
    free(fbmem);
    free(mem);
}

/* Synthetic GPU handles must not be interpreted as CPU pointers even when
 * they numerically fall inside a live calloc mapping. */
static void test_resolve_synthetic_ignores_logical_overlap(void) {
    gcoSURF black = 0;
    gctUINT32 pblack = 0, fake;
    gctPOINTER cpu = 0;
    struct shim_surf *sb;
    nac_gal_soft2d_test_reset();
    CHECK(gcoSURF_Construct(0, 1920, 720, 1, 6, 211, 8, &black) == 0);
    CHECK(gcoSURF_Lock(black, &pblack, &cpu) == 0);
    sb = (struct shim_surf *)black;
    fake = pblack + 64u;                 /* inside the synthetic reservation */
    CHECK(resolve_surface(pblack) == sb);
    CHECK(resolve_surface(fake) == sb);  /* physical range, not a CPU steal */
    /* An address inside synthetic space that no surface owns stays unbound
     * rather than matching a calloc whose truncated pointer equals it. */
    CHECK(resolve_surface(GAL_PHYS_CEIL - 0x1000u) == 0);
}

/* ------------------------------------------------------------------ */
/* 17. Surface registry slot reuse beyond MAX_SURFS (256)              */
/* ------------------------------------------------------------------ */
static void test_surf_table_reuse_beyond_max(void) {
    int i;
    nac_gal_soft2d_test_reset();
    for (i = 0; i < MAX_SURFS + 32; i++) {
        gcoSURF s = 0;
        gctUINT32 phys = 0;
        gctPOINTER cpu = 0;
        CHECK(gcoSURF_Construct(0, 8, 8, 1, 6, 212, 1, &s) == 0);
        CHECK(s != 0);
        CHECK(gcoSURF_Lock(s, &phys, &cpu) == 0);
        CHECK(phys != 0);
        CHECK(gcoSURF_Destroy(s) == 0);
    }
}

/* ------------------------------------------------------------------ */
/* 18. Clipped blit preserves unclipped source-to-dest mapping         */
/* ------------------------------------------------------------------ */
static void test_clip_preserves_src_mapping(void) {
    gcoSURF fb = 0, src = 0;
    gco2D eng = 0;
    gctUINT32 fbmem[16], srcmem[16];
    struct gcsRECT full = { 0, 0, 4, 4 };
    struct gcsRECT clip = { 2, 2, 4, 4 };
    int x, y;
    nac_gal_soft2d_test_reset();
    memset(fbmem, 0, sizeof(fbmem));
    for (y = 0; y < 4; y++)
        for (x = 0; x < 4; x++)
            srcmem[y * 4 + x] = 0xFF000000u | ((gctUINT32)y << 16) | ((gctUINT32)x << 8) | 0x55u;
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 212, 16, fbmem, 0x45700000u) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &src) == 0);
    CHECK(gcoSURF_SetBuffer(src, 6, 212, 16, srcmem, 0) == 0);
    CHECK(gco2D_SetClipping(eng, &clip) == 0);
    CHECK(gco2D_SetSource(eng, &full) == 0);
    CHECK(gco2D_Blit(eng, 1, &full, 204, 204, 212) == 0);
    /* Outside clip must stay 0; inside clip must match src(x,y), not src(0,0) */
    CHECK(fbmem[0] == 0u);
    CHECK(fbmem[2 * 4 + 2] == srcmem[2 * 4 + 2]);
    CHECK(fbmem[3 * 4 + 3] == srcmem[3 * 4 + 3]);
    /* Repeat with alpha blend enabled (general path) */
    memset(fbmem, 0, sizeof(fbmem));
    CHECK(gco2D_EnableAlphaBlendAdvanced(eng, 0, 0, 0, 0, 0, 0) == 0);
    CHECK(gco2D_Blit(eng, 1, &full, 204, 204, 212) == 0);
    CHECK(fbmem[0] == 0u);
    CHECK(fbmem[2 * 4 + 2] == srcmem[2 * 4 + 2]);
    CHECK(fbmem[3 * 4 + 3] == srcmem[3 * 4 + 3]);
}

/* ------------------------------------------------------------------ */
/* 19. SetWindow populates h and aligned_* after SetBuffer sets w      */
/* ------------------------------------------------------------------ */
static void test_setwindow_sets_height_after_setbuffer(void) {
    gcoSURF s = 0, dst = 0;
    gctUINT32 smem[32], dmem[32];
    gctUINT32 w = 0, h = 0, aw = 0, ah = 0, astride = 0;
    nac_gal_soft2d_test_reset();
    memset(smem, 0xAB, sizeof(smem));
    memset(dmem, 0, sizeof(dmem));
    CHECK(gcoSURF_ConstructWrapper(0, &s) == 0);
    CHECK(gcoSURF_SetBuffer(s, 6, 212, 16, smem, 0) == 0);
    CHECK(gcoSURF_SetWindow(s, 0, 0, 4, 8) == 0);
    CHECK(gcoSURF_GetSize(s, &w, &h, 0) == 0);
    CHECK(w == 4u && h == 8u);
    CHECK(gcoSURF_GetAlignedSize(s, &aw, &ah, &astride) == 0);
    CHECK(aw == 4u && ah == 8u && astride == 16u);
    CHECK(gcoSURF_ConstructWrapper(0, &dst) == 0);
    CHECK(gcoSURF_SetBuffer(dst, 6, 212, 16, dmem, 0) == 0);
    CHECK(gcoSURF_SetWindow(dst, 0, 0, 4, 8) == 0);
    CHECK(gcoSURF_CopyPixels(s, dst, 0, 0, 0, 0, 4, 2) == 0);
    CHECK(dmem[0] == 0xABABABABu && dmem[7] == 0xABABABABu && dmem[8] == 0u);
}

/* ------------------------------------------------------------------ */
/* 25. Double-buffered fb page-1 offset (pan=0,720 regression)         */
/*     When Winston composites into page 1 (smem_start + page_bytes),  */
/*     both gco2D_SetTarget+Blit and gco2D_FilterBlitEx2 must write    */
/*     at logical + (addr - physical), leaving page 0 untouched.       */
/* ------------------------------------------------------------------ */
static void test_double_buffer_page1_offset(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    const gctUINT32 fb_w = 16, fb_h = 8, fb_stride = 16 * 4;
    const gctUINT32 page_bytes = fb_stride * fb_h;
    const gctUINT32 fb_phys = 0x40000000u;
    const gctUINT32 page1_phys = fb_phys + page_bytes;
    const gctUINT32 src_phys = 0x70001000u, src_stride = 4 * 4;
    unsigned char *fbmem, *srcmem;
    struct gcsRECT rect = { 0, 0, 4, 4 };
    nac_gal_soft2d_test_reset();
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, fb_w, fb_h, 1, 6, 211, 8, &fb) == 0);
    fbmem = calloc(2, page_bytes);
    CHECK(fbmem != 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, fb_stride, fbmem, fb_phys) == 0);

    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    srcmem = calloc(1, 4 * 4 * 4);
    CHECK(srcmem != 0);
    memset(srcmem, 0x5A, 4 * 4 * 4);
    CHECK(gcoSURF_SetBuffer(client, 6, 212, src_stride, srcmem, src_phys) == 0);

    /* Path A: gco2D_SetTarget(page1) + gco2D_Blit */
    CHECK(gco2D_SetTarget(eng, page1_phys, fb_stride, 0, fb_w) == 0);
    CHECK(gco2D_SetGenericSource(eng, &src_phys, 1, &src_stride, 1,
                                 0, 212, 0, 4, 4) == 0);
    CHECK(gco2D_Blit(eng, 1, &rect, 204, 204, 212) == 0);
    CHECK(fbmem[0] == 0x00);                         /* page 0 untouched */
    CHECK(fbmem[page_bytes] == 0x5A);                /* page 1 written */
    CHECK(fbmem[page_bytes + 3 * fb_stride + 3 * 4] == 0x5A);

    /* Path B: gco2D_FilterBlitEx2 with DstAddresses[0] = page1 */
    memset(fbmem, 0, 2 * page_bytes);
    memset(srcmem, 0x3C, 4 * 4 * 4);
    g_2d.target = 0;
    g_2d.target_offset = 0;
    CHECK(gco2D_FilterBlitEx2(eng,
                              &src_phys, 1, &src_stride, 1, 0, 212, 0, 4, 4,
                              &rect,
                              &page1_phys, 1, &fb_stride, 1, 0, 211, 0,
                              fb_w, fb_h, &rect, 0) == 0);
    CHECK(fbmem[0] == 0x00);                         /* page 0 untouched */
    CHECK(fbmem[page_bytes] == 0x3C);                /* page 1 written */
    CHECK(fbmem[page_bytes + 3 * fb_stride + 3 * 4] == 0x3C);

    free(fbmem);
    free(srcmem);
}

/* ------------------------------------------------------------------ */
/* 26. FilterBlitEx2 damage (DstSubRect) — generic separate window.   */
/*     Fixture: 4x2 source (stride 4px) into a 12x16 allocation      */
/*     viewed at 14px stride (padded), nonuniform pixels so any      */
/*     renormalization to the damage rectangle is caught, including  */
/*     on the 1:1 memcpy path.  The 16-row allocation allows a page-1 */
/*     view offset while retaining an 8-row destination view.        */
/*     Modes (NAC_GAL_FILTER_DAMAGE): unset/"1" = WINDOW (separate    */
/*     filter window, engine clip not applied), "strict" = window    */
/*     intersected with the engine clip, "0"/unknown = legacy        */
/*     (damage ignored, ordinary clip). NULL subrect = legacy path   */
/*     in every mode.  See nac_gal_soft2d.c filter_window().         */
/* ------------------------------------------------------------------ */
static gcoSURF fd_src, fd_dst;
static gco2D fd_eng;
static gctUINT32 fd_pixels[8], fd_storage[226];
static gctUINT32 fd_sa, fd_da, fd_ss, fd_ds;
#define FD_GUARD 0xababababu

static void fd_setup(int dst_height) {
    int i;
    nac_gal_soft2d_test_reset();
    fd_eng = 0; fd_src = 0; fd_dst = 0;
    fd_sa = 0x70001000u; fd_da = 0x40000000u; fd_ss = 16; fd_ds = 56;
    CHECK(gcoHAL_Get2DEngine(0, &fd_eng) == 0);
    CHECK(gcoSURF_Construct(0, 12, dst_height, 1, 6, 212, 8, &fd_dst) == 0);
    CHECK(gcoSURF_SetBuffer(fd_dst, 6, 212, fd_ds, fd_storage + 1, fd_da) == 0);
    CHECK(gcoSURF_Construct(0, 4, 2, 1, 6, 212, 8, &fd_src) == 0);
    CHECK(gcoSURF_SetBuffer(fd_src, 6, 212, fd_ss, fd_pixels, fd_sa) == 0);
    for (i = 0; i < 8; i++) fd_pixels[i] = 0xff000001u + (gctUINT32)i;
}
static void fd_guard(void) { memset(fd_storage, 0xab, sizeof(fd_storage)); }
static void fd_filter(struct gcsRECT sr, struct gcsRECT dr,
                      const struct gcsRECT *sub) {
    CHECK(gco2D_FilterBlitEx2(fd_eng, &fd_sa, 1, &fd_ss, 1, 0, 212, 0, 4, 2,
                              &sr, &fd_da, 1, &fd_ds, 1, 0, 212, 0, 12, 8,
                              &dr, sub) == 0);
}
/* fb = fd_storage+1 at 14px stride. Check both 8-row pages; inside win,
 * the pixel the original source/destination mapping selects is expected. */
static void fd_expect_view(struct gcsRECT sr, struct gcsRECT dr,
                           struct gcsRECT win, int src_row_offset,
                           int dst_row_offset) {
    int x, y;
    for (y = 0; y < 16; y++) for (x = 0; x < 14; x++) {
        int view_y = y - dst_row_offset;
        gctUINT32 want = FD_GUARD;
        if (x >= win.left && x < win.right &&
            view_y >= win.top && view_y < win.bottom) {
            int sx = sr.left + (x - dr.left) *
                     (sr.right - sr.left) / (dr.right - dr.left);
            int sy = src_row_offset + sr.top + (view_y - dr.top) *
                     (sr.bottom - sr.top) / (dr.bottom - dr.top);
            want = fd_pixels[sy * 4 + sx];
        }
        CHECK(fd_storage[1 + y * 14 + x] == want);
    }
    CHECK(fd_storage[0] == FD_GUARD && fd_storage[225] == FD_GUARD);
}
static void fd_expect(struct gcsRECT dr, struct gcsRECT win) {
    fd_expect_view((struct gcsRECT){0,0,4,2}, dr, win, 0, 0);
}
static void fd_mode(const char *v) {
    if (v) CHECK(setenv("NAC_GAL_FILTER_DAMAGE", v, 1) == 0);
    else   CHECK(unsetenv("NAC_GAL_FILTER_DAMAGE") == 0);
}
static void fd_clip(struct gcsRECT c) { CHECK(gco2D_SetClipping(fd_eng, &c) == 0); }

static void test_filter_damage(void) {
    struct gcsRECT sr = {0,0,4,2};
    struct gcsRECT dr = {2,0,10,4};            /* scaled 8x4 */
    struct gcsRECT sub = {2,1,6,4};            /* window {4,1,8,4} */
    struct gcsRECT win = {4,1,8,4};
    struct gcsRECT empty = {0,0,0,0};
    struct gcsRECT full_dr = {2,0,10,4};
    fd_mode(0);
    fd_setup(8);

    /* Default (unset) = WINDOW: a disjoint engine clip does not limit
     * the separate filter window. */
    fd_clip((struct gcsRECT){0,0,2,4});
    fd_guard(); fd_filter(sr, dr, &sub); fd_expect(dr, win);

    /* WINDOW ("1"): partial and containing clips are likewise not
     * applied to explicit-damage FilterBlitEx2 (W85); geometry is
     * never used to infer clip staleness. */
    fd_mode("1");
    fd_clip((struct gcsRECT){5,2,9,4});
    fd_guard(); fd_filter(sr, dr, &sub); fd_expect(dr, win);
    fd_clip((struct gcsRECT){0,0,12,8});
    fd_guard(); fd_filter(sr, dr, &sub); fd_expect(dr, win);

    /* WINDOW, vertical page-style disjointness: dest on the next page
     * row band, clip covering only the previous band. */
    { struct gcsRECT dr1 = {2,4,10,8}, win1 = {4,5,8,8};
      fd_clip((struct gcsRECT){0,0,12,4});
      fd_guard(); fd_filter(sr, dr1, &sub); fd_expect(dr1, win1); }

    /* STRICT: window intersected with the engine clip. */
    fd_mode("strict");
    fd_clip((struct gcsRECT){0,0,4,8});        /* right edge touches win.left */
    fd_guard(); fd_filter(sr, dr, &sub); fd_expect(dr, empty);
    fd_clip((struct gcsRECT){8,0,12,8});       /* left edge touches win.right */
    fd_guard(); fd_filter(sr, dr, &sub); fd_expect(dr, empty);
    fd_clip((struct gcsRECT){0,0,12,1});       /* bottom edge touches win.top */
    fd_guard(); fd_filter(sr, dr, &sub); fd_expect(dr, empty);
    fd_clip((struct gcsRECT){0,4,12,8});       /* top edge touches win.bottom */
    fd_guard(); fd_filter(sr, dr, &sub); fd_expect(dr, empty);
    fd_clip((struct gcsRECT){5,2,9,4});        /* partial overlap */
    fd_guard(); fd_filter(sr, dr, &sub);
    fd_expect(dr, (struct gcsRECT){5,2,8,4});
    fd_clip((struct gcsRECT){0,0,12,8});       /* containing */
    fd_guard(); fd_filter(sr, dr, &sub); fd_expect(dr, win);
    fd_clip((struct gcsRECT){0,0,12,1});       /* disjoint above window */
    fd_guard(); fd_filter(sr, dr, &sub); fd_expect(dr, empty);

    /* Scaled strict damage on page 1 with the source starting at row 1.
     * The clipped window remains sampled against the original dr mapping:
     * destination x=5 maps to source x=1, not damage-relative x=0. */
    { struct gcsRECT sr1 = {0,0,4,1};
      fd_setup(16);
      fd_mode("strict");
      fd_sa += fd_ss;
      fd_da += 8 * fd_ds;
      fd_clip((struct gcsRECT){5,2,8,4});
      fd_guard();
      fd_filter(sr1, dr, &sub);
      fd_expect_view(sr1, dr, (struct gcsRECT){5,2,8,4}, 1, 8);
      CHECK(fd_storage[1 + 10 * 14 + 5] == fd_pixels[5]);
      CHECK(fd_storage[1 + 10 * 14 + 6] == fd_pixels[6]);
      CHECK(fd_storage[1 + 10 * 14 + 7] == fd_pixels[6]);
      CHECK(fd_storage[1 + 11 * 14 + 5] == fd_pixels[5]);
      CHECK(fd_storage[1 + 11 * 14 + 6] == fd_pixels[6]);
      CHECK(fd_storage[1 + 11 * 14 + 7] == fd_pixels[6]);
      fd_setup(8);
      fd_mode("strict"); }

    /* Explicit disjoint damage: zero writes in WINDOW and STRICT. */
    fd_mode("1");
    fd_clip((struct gcsRECT){0,0,12,8});
    fd_guard();
    fd_filter(sr, dr, &(struct gcsRECT){8,0,12,4});   /* left == dr.right */
    fd_expect(dr, empty);
    fd_guard();
    fd_filter(sr, dr, &(struct gcsRECT){0,4,4,8});    /* top == dr.bottom */
    fd_expect(dr, empty);
    fd_mode("strict");
    fd_guard();
    fd_filter(sr, dr, &(struct gcsRECT){8,0,12,4});
    fd_expect(dr, empty);

    /* Partial-edge damage on the unscaled 1:1 (memcpy) path. */
    fd_mode(0);
    fd_clip((struct gcsRECT){0,0,12,8});
    { struct gcsRECT d = {2,1,6,3};
      fd_guard(); fd_filter(sr, d, &(struct gcsRECT){1,0,4,2});
      fd_expect(d, (struct gcsRECT){3,1,6,3});        /* left trim */
      fd_guard(); fd_filter(sr, d, &(struct gcsRECT){0,1,4,2});
      fd_expect(d, (struct gcsRECT){2,2,6,3});        /* top trim */
      fd_guard(); fd_filter(sr, d, &(struct gcsRECT){0,0,2,2});
      fd_expect(d, (struct gcsRECT){2,1,4,3});        /* right trim */
      fd_guard(); fd_filter(sr, d, &(struct gcsRECT){0,0,4,1});
      fd_expect(d, (struct gcsRECT){2,1,6,2});        /* bottom trim */
      fd_guard(); fd_filter(sr, d, &(struct gcsRECT){0,0,4,2});
      fd_expect(d, d);                                /* full */ }

    /* Downscaled damage still samples through the original scaling:
     * dst x=1 of a 2-wide dest maps to src x=2, not src x=1. */
    { struct gcsRECT d = {0,0,2,1};
      fd_guard(); fd_filter(sr, d, &(struct gcsRECT){1,0,2,1});
      fd_expect(d, (struct gcsRECT){1,0,2,1}); }

    /* Oversize damage is clamped to DstRect (then to the view). */
    fd_guard(); fd_filter(sr, dr, &(struct gcsRECT){6,2,20,20});
    fd_expect(dr, (struct gcsRECT){8,2,10,4});

    /* Legacy "0" and unknown values: damage ignored entirely, the
     * ordinary engine clip applies on the loose-view path. */
    fd_mode("0");
    fd_clip((struct gcsRECT){0,0,2,4});        /* edge-disjoint clip */
    fd_guard(); fd_filter(sr, dr, &sub); fd_expect(dr, empty);
    fd_clip((struct gcsRECT){0,0,12,8});       /* containing: full dr */
    fd_guard(); fd_filter(sr, dr, &sub); fd_expect(dr, full_dr);
    fd_clip((struct gcsRECT){5,2,9,4});        /* partial ordinary clip */
    fd_guard(); fd_filter(sr, dr, &sub);
    fd_expect(dr, (struct gcsRECT){5,2,9,4});
    fd_mode("bogus");
    fd_clip((struct gcsRECT){0,0,12,8});
    fd_guard(); fd_filter(sr, dr, &sub); fd_expect(dr, full_dr);

    /* NULL DstSubRect is unchanged in every mode: ordinary engine
     * clip strictly applies, damage machinery is not engaged. */
    { const char *modes[] = {0, "1", "strict", "0"};
      unsigned m;
      for (m = 0; m < sizeof(modes) / sizeof(modes[0]); m++) {
          fd_mode(modes[m]);
          fd_clip((struct gcsRECT){5,2,9,4});
          fd_guard(); fd_filter(sr, dr, 0);
          fd_expect(dr, (struct gcsRECT){5,2,9,4});
          fd_clip((struct gcsRECT){0,0,2,4});
          fd_guard(); fd_filter(sr, dr, 0);
          fd_expect(dr, empty);
      } }
    fd_mode(0);
    CHECK(gco2D_SetClipping(fd_eng, 0) == 0);  /* no clip: full dr */
    fd_guard(); fd_filter(sr, dr, 0); fd_expect(dr, full_dr);

    /* A subsequent ordinary Blit still sees the original clip. */
    fd_guard();
    fd_clip((struct gcsRECT){0,0,2,4});
    CHECK(gco2D_SetTarget(fd_eng, fd_da, fd_ds, 0, 12) == 0);
    CHECK(gco2D_SetGenericSource(fd_eng, &fd_sa, 1, &fd_ss, 1, 0, 212, 0, 4, 2) == 0);
    CHECK(gco2D_SetSource(fd_eng, &sr) == 0);
    CHECK(gco2D_Blit(fd_eng, 1, &sr, 204, 204, 212) == 0);
    CHECK(fd_storage[1 + 1] == fd_pixels[1] && fd_storage[1 + 2] == FD_GUARD);

    /* View/allocation rejection under WINDOW: bad offsets and
     * out-of-view source rects reject the whole call (zero writes),
     * and unresolved addresses do NOT fall back to bound surfaces. */
    fd_mode("1");
    fd_clip((struct gcsRECT){0,0,12,8});
    { gctUINT32 save = fd_da; int x;
      fd_da = save + 4;                        /* not whole-row */
      fd_guard(); fd_filter(sr, dr, &sub); fd_expect(dr, empty);
      fd_da = save + 8 * fd_ds;                /* offset past last row */
      fd_guard(); fd_filter(sr, dr, &sub); fd_expect(dr, empty);
      fd_da = save;
      /* Offset into the final row: window clamped to the 1-row view
       * and to the surface right edge; oversize damage included. */
      fd_da = save + 7 * fd_ds;
      fd_guard();
      fd_filter(sr, (struct gcsRECT){10,0,14,2},
                &(struct gcsRECT){1,0,9,3});
      for (x = 0; x < 114; x++)
          CHECK(fd_storage[x] == (x == 1 + 7 * 14 + 11 ? fd_pixels[1] : FD_GUARD));
      fd_da = save; }
    { gctUINT32 save = fd_sa;
      fd_sa = save + 4;                        /* not whole-row */
      fd_guard(); fd_filter(sr, dr, &sub); fd_expect(dr, empty);
      fd_sa = save; }
    fd_guard();                                /* src rect beyond view */
    fd_filter((struct gcsRECT){0,0,5,2}, dr, &sub); fd_expect(dr, empty);
    { gctUINT32 save = fd_da;
      fd_da = 0x12345000u;                     /* unresolved: no fallback */
      fd_guard(); fd_filter(sr, dr, &sub); fd_expect(dr, empty);
      fd_da = save; }
    { gctUINT32 save = fd_sa;
      fd_sa = 0x12345000u;
      fd_guard(); fd_filter(sr, dr, &sub); fd_expect(dr, empty);
      fd_sa = save; }
    /* Valid whole-row source offset: row 1 becomes the 1-row view. */
    { gctUINT32 save = fd_sa; int x;
      fd_sa = save + fd_ss;
      fd_guard();
      fd_filter((struct gcsRECT){0,0,4,1}, (struct gcsRECT){2,0,6,1},
                &(struct gcsRECT){0,0,4,1});
      for (x = 0; x < 114; x++)
          CHECK(fd_storage[x] == ((x >= 1 + 2 && x < 1 + 6)
                 ? fd_pixels[4 + (x - 1 - 2)] : FD_GUARD));
      fd_sa = save; }

    /* Legacy "0" keeps its fallback binding for unresolved addresses:
     * damage ignored, bound target/source used, ordinary clip. */
    fd_mode("0");
    fd_clip((struct gcsRECT){0,0,12,8});
    { gctUINT32 save = fd_da;
      fd_da = 0x12345000u;
      fd_guard(); fd_filter(sr, dr, &sub); fd_expect(dr, full_dr);
      fd_da = save; }

    /* Invalid damage rectangles reject the call under WINDOW. */
    fd_mode("1");
    fd_clip((struct gcsRECT){0,0,12,8});
    fd_guard();
    fd_filter(sr, dr, &(struct gcsRECT){1,0,1,4});   /* empty: right==left */
    fd_expect(dr, empty);
    fd_guard();
    fd_filter(sr, dr, &(struct gcsRECT){0,0,32769,4});
    fd_expect(dr, empty);
    fd_guard();
    fd_filter(sr, dr, &(struct gcsRECT){-1,0,4,2});
    fd_expect(dr, empty);

    fd_mode(0);
    nac_gal_soft2d_test_reset();
}

/* Clip / store / page-offset analysis additions (Wave 83 follow-up).  */
/*                                                                     */
/* Two kinds of assertion below, labelled per test:                    */
/*   CONTRACT — behaviour the verified stock call sites or the W83     */
/*     centre trace support: the clip restricts destination writes in  */
/*     its own coordinate space, it never shifts or rescales the       */
/*     source, and a page offset (address or rect) writes only the     */
/*     addressed page.                                                 */
/*   CHARACTERIZATION — pins the CURRENT shim behaviour where the      */
/*     stock semantics are unproven (empty/invalid clip, surface       */
/*     write bounds, >2-page pans).  These are deliberate tripwires:   */
/*     changing them requires a separate verified decision, not a      */
/*     silent edit.  No fix is assumed here.                           */
/* ------------------------------------------------------------------ */

static void fill_src_8888(unsigned char *m, int stride, int w, int h) {
    int x, y;
    for (y = 0; y < h; y++)
        for (x = 0; x < w; x++) {
            unsigned char *p = m + (size_t)y * stride + (size_t)x * 4;
            p[0] = (unsigned char)(x * 7);          /* B */
            p[1] = (unsigned char)(y * 5);          /* G */
            p[2] = (unsigned char)(x * 3 + y);      /* R */
            p[3] = 0xff;                            /* A */
        }
}

/* X8R8G8B8 destination byte triple vs the A8R8G8B8 source pixel. */
static int px_eq_211(const unsigned char *d, const unsigned char *s) {
    return d[0] == s[0] && d[1] == s[1] && d[2] == s[2] && d[3] == 0xff;
}

static int fb_nonzero(const unsigned char *m, size_t n) {
    size_t i;
    for (i = 0; i < n; i++) if (m[i]) return 1;
    return 0;
}

/* ------------------------------------------------------------------ */
/* 26. CONTRACT: clip intersects the destination on each edge without  */
/*     shifting or resampling the source.  The clip is applied in      */
/*     destination space; a clipped pixel at (x,y) must come from      */
/*     source (x,y), never from src(0,0) or a squeezed copy.           */
/* ------------------------------------------------------------------ */
static void test_clip_edge_intersections(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    unsigned char fbmem[8 * 8 * 4], srcmem[8 * 8 * 4];
    struct gcsRECT full = { 0, 0, 8, 8 };
    const int st = 8 * 4;
    nac_gal_soft2d_test_reset();
    fill_src_8888(srcmem, st, 8, 8);
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, st, fbmem, 0x40000000u) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, 212, st, srcmem, 0x70001000u) == 0);
    CHECK(gco2D_SetSource(eng, &full) == 0);

    /* right-edge clip: only x >= 5 is written, pixels keep their x */
    { struct gcsRECT clip = { 5, 0, 8, 8 };
      memset(fbmem, 0, sizeof(fbmem));
      CHECK(gco2D_SetClipping(eng, &clip) == 0);
      CHECK(gco2D_Blit(eng, 1, &full, 204, 204, 212) == 0);
      CHECK(!fb_nonzero(fbmem + (size_t)4 * st, 5 * 4));      /* x 0..4 row 4 */
      CHECK(px_eq_211(fbmem + (size_t)4 * st + 5 * 4, srcmem + (size_t)4 * st + 5 * 4));
      CHECK(px_eq_211(fbmem + (size_t)0 * st + 5 * 4, srcmem + 5 * 4));
      CHECK(px_eq_211(fbmem + (size_t)7 * st + 7 * 4, srcmem + (size_t)7 * st + 7 * 4)); }

    /* top-edge clip: only y >= 3 is written */
    { struct gcsRECT clip = { 0, 3, 8, 8 };
      memset(fbmem, 0, sizeof(fbmem));
      CHECK(gco2D_SetClipping(eng, &clip) == 0);
      CHECK(gco2D_Blit(eng, 1, &full, 204, 204, 212) == 0);
      CHECK(!fb_nonzero(fbmem + (size_t)2 * st, st));        /* row 2 */
      CHECK(px_eq_211(fbmem + (size_t)3 * st + 0 * 4, srcmem + (size_t)3 * st));
      CHECK(px_eq_211(fbmem + (size_t)7 * st + 6 * 4, srcmem + (size_t)7 * st + 6 * 4)); }

    /* clip fully inside the destination: every edge clips */
    { struct gcsRECT clip = { 2, 2, 6, 6 };
      memset(fbmem, 0, sizeof(fbmem));
      CHECK(gco2D_SetClipping(eng, &clip) == 0);
      CHECK(gco2D_Blit(eng, 1, &full, 204, 204, 212) == 0);
      CHECK(!fb_nonzero(fbmem, st));                          /* row 0 */
      CHECK(!fb_nonzero(fbmem + (size_t)7 * st, st));        /* row 7 */
      CHECK(px_eq_211(fbmem + (size_t)2 * st + 2 * 4, srcmem + (size_t)2 * st + 2 * 4));
      CHECK(px_eq_211(fbmem + (size_t)5 * st + 5 * 4, srcmem + (size_t)5 * st + 5 * 4));
      CHECK(px_eq_211(fbmem + (size_t)5 * st + 2 * 4, srcmem + (size_t)5 * st + 2 * 4)); }

    /* clip equal to the destination: full copy */
    { memset(fbmem, 0, sizeof(fbmem));
      CHECK(gco2D_SetClipping(eng, &full) == 0);
      CHECK(gco2D_Blit(eng, 1, &full, 204, 204, 212) == 0);
      CHECK(memcmp(fbmem, srcmem, sizeof(fbmem)) == 0);       /* X and A both 0xff */
      CHECK(px_eq_211(fbmem, srcmem));
      CHECK(px_eq_211(fbmem + sizeof(fbmem) - 4, srcmem + sizeof(srcmem) - 4)); }

    /* disjoint clip: nothing is written */
    { struct gcsRECT clip = { 8, 0, 16, 8 };
      memset(fbmem, 0, sizeof(fbmem));
      CHECK(gco2D_SetClipping(eng, &clip) == 0);
      CHECK(gco2D_Blit(eng, 1, &full, 204, 204, 212) == 0);
      CHECK(!fb_nonzero(fbmem, sizeof(fbmem))); }
}

/* ------------------------------------------------------------------ */
/* 27. CONTRACT: in the scaled path (FilterBlitEx2 nearest-neighbour)   */
/*     a clip cuts the destination but does not re-stretch the source. */
/*     Destination (x,y) still samples src(x*sw/orig_dw, ...) using    */
/*     the ORIGINAL destination rectangle.                             */
/* ------------------------------------------------------------------ */
static void test_clip_scaled_mapping(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    const int W = 32, st = W * 4;
    unsigned char *fbmem = calloc(1, (size_t)st * W);
    unsigned char *srcmem = calloc(1, 10 * 40);
    struct gcsRECT sr = { 0, 0, 10, 10 };
    struct gcsRECT dr = { 0, 0, 20, 20 };
    struct gcsRECT clip = { 4, 4, 20, 20 };
    int x, y;
    nac_gal_soft2d_test_reset();
    CHECK(fbmem != 0 && srcmem != 0);
    if (!fbmem || !srcmem) { free(fbmem); free(srcmem); return; }
    for (y = 0; y < 10; y++)
        for (x = 0; x < 10; x++)
            srcmem[(size_t)y * 40 + (size_t)x * 4 + 2] = (unsigned char)(x * 20 + y);
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, W, W, 1, 6, 211, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, st, fbmem, 0x40000000u) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, 212, 40, srcmem, 0x70001000u) == 0);
    CHECK(gco2D_SetSource(eng, &sr) == 0);
    CHECK(gco2D_SetClipping(eng, &clip) == 0);
    CHECK(gco2D_Blit(eng, 1, &dr, 204, 204, 212) == 0);
    /* clipped-away rows/columns stay untouched */
    CHECK(!fb_nonzero(fbmem, (size_t)3 * st));
    CHECK(fbmem[(size_t)3 * st + 10 * 4] == 0 && fbmem[(size_t)4 * st + 3 * 4] == 0);
    /* (4,4) -> src(2,2); (19,19) -> src(9,9): no shift, no re-stretch */
    CHECK(fbmem[(size_t)4 * st + 4 * 4 + 2] == srcmem[(size_t)2 * 40 + 2 * 4 + 2]);
    CHECK(fbmem[(size_t)19 * st + 19 * 4 + 2] == srcmem[(size_t)9 * 40 + 9 * 4 + 2]);
    CHECK(fbmem[(size_t)5 * st + 5 * 4 + 2] == srcmem[(size_t)2 * 40 + 2 * 4 + 2]);
    free(fbmem);
    free(srcmem);
}

/* ------------------------------------------------------------------ */
/* 28. W83 CANDIDATE (characterization of the mechanism, not a cause): */
/*     clip coordinates and destination-rect coordinates must use the  */
/*     same page space.  A page-local clip {0,0,W,H} plus an absolute  */
/*     destination rect {0,H,W,2H} intersects to empty, so page 1      */
/*     stays black.  The W83 trace measured exactly that symptom with   */
/*     zero source/destination byte offsets and dst_top=720, but did    */
/*     NOT log the clip state, so this test does not claim the cause.   */
/*     The same page-1 destination written as an ADDRESS offset with a */
/*     page-local rect, or with an absolute clip, does store pixels.    */
/* ------------------------------------------------------------------ */
static void test_clip_page_space_mismatch(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    const int W = 8, H = 4, st = W * 4, page = W * 4 * 4;
    unsigned char *fbmem = calloc(1, (size_t)page * 2);
    unsigned char *srcmem = calloc(1, (size_t)W * H * 4);
    struct gcsRECT sr = { 0, 0, W, H };
    struct gcsRECT page_clip = { 0, 0, W, H };
    struct gcsRECT abs_clip = { 0, H, W, 2 * H };
    struct gcsRECT page_rect = { 0, 0, W, H };
    struct gcsRECT abs_rect = { 0, H, W, 2 * H };
    nac_gal_soft2d_test_reset();
    CHECK(fbmem != 0 && srcmem != 0);
    if (!fbmem || !srcmem) { free(fbmem); free(srcmem); return; }
    memset(srcmem, 0x5A, (size_t)W * H * 4);     /* opaque grey */
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, W, H, 1, 6, 211, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, st, fbmem, 0x40000000u) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, 212, 32, srcmem, 0x70001000u) == 0);
    CHECK(gco2D_SetSource(eng, &sr) == 0);

    /* (a) page-local clip + absolute rect: empty intersection, no store */
    memset(fbmem, 0, (size_t)page * 2);
    CHECK(gco2D_SetTarget(eng, 0x40000000u, st, 0, W) == 0);
    CHECK(gco2D_SetClipping(eng, &page_clip) == 0);
    CHECK(gco2D_Blit(eng, 1, &abs_rect, 204, 204, 212) == 0);
    CHECK(g_2d.target == (struct shim_surf *)fb);      /* target did resolve */
    CHECK(g_2d.target_offset == 0u);                   /* no address offset */
    CHECK(!fb_nonzero(fbmem, (size_t)page * 2));       /* nothing written */

    /* (b) same page-1 destination via address offset + page-local rect */
    memset(fbmem, 0, (size_t)page * 2);
    CHECK(gco2D_SetTarget(eng, 0x40000000u + (gctUINT32)page, st, 0, W) == 0);
    CHECK(gco2D_SetClipping(eng, &page_clip) == 0);
    CHECK(gco2D_Blit(eng, 1, &page_rect, 204, 204, 212) == 0);
    CHECK(fbmem[0] == 0x00);                            /* page 0 untouched */
    CHECK(fbmem[page] == 0x5A);                         /* page 1 written */
    CHECK(g_2d.target_offset == (gctUINT32)page);

    /* (c) absolute clip + absolute rect: page 1 written */
    memset(fbmem, 0, (size_t)page * 2);
    CHECK(gco2D_SetTarget(eng, 0x40000000u, st, 0, W) == 0);
    CHECK(gco2D_SetClipping(eng, &abs_clip) == 0);
    CHECK(gco2D_Blit(eng, 1, &abs_rect, 204, 204, 212) == 0);
    CHECK(fbmem[0] == 0x00);
    CHECK(fbmem[page] == 0x5A);
    free(fbmem);
    free(srcmem);
}

/* ------------------------------------------------------------------ */
/* 29. CHARACTERIZATION: the clip is engine state and is NOT reset by  */
/*     FilterBlitEx2 (matching a hardware clip register that persists  */
/*     until changed).  A page-local clip set by an earlier Blit        */
/*     therefore suppresses a later FilterBlitEx2 whose destination     */
/*     uses absolute page coordinates.  This is the concrete mechanism  */
/*     the W83 note asked to check; it is not asserted as the cause.    */
/* ------------------------------------------------------------------ */
static void test_clip_sticky_across_paths(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    const int W = 8, H = 4, st = W * 4, page = W * 4 * 4;
    unsigned char *fbmem = calloc(1, (size_t)page * 2);
    unsigned char *srcmem = calloc(1, (size_t)W * H * 4);
    struct gcsRECT sr = { 0, 0, W, H };
    struct gcsRECT page_clip = { 0, 0, W, H };
    struct gcsRECT page_rect = { 0, 0, W, H };
    struct gcsRECT abs_rect = { 0, H, W, 2 * H };
    struct gcsRECT abs_clip = { 0, H, W, 2 * H };
    gctUINT32 srcaddr = 0x70001000u, dstaddr = 0x40000000u;
    gctUINT32 ss = 32, ds = (gctUINT32)st;
    nac_gal_soft2d_test_reset();
    CHECK(fbmem != 0 && srcmem != 0);
    if (!fbmem || !srcmem) { free(fbmem); free(srcmem); return; }
    memset(srcmem, 0x33, (size_t)W * H * 4);
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, W, H, 1, 6, 211, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, st, fbmem, dstaddr) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, 212, 32, srcmem, srcaddr) == 0);

    /* a normal Blit establishes a page-local clip (the plugin's Blit
     * helper builds its clip from the same dest rect it blits) */
    CHECK(gco2D_SetClipping(eng, &page_clip) == 0);
    CHECK(gco2D_SetSource(eng, &sr) == 0);
    CHECK(gco2D_Blit(eng, 1, &page_rect, 204, 204, 212) == 0);
    CHECK(fbmem[0] == 0x33);
    CHECK(g_2d.has_clip == 1);

    /* FilterBlitEx2 leaves the clip untouched and the absolute rect is
     * clipped away: page 1 stays untouched */
    memset(fbmem, 0, (size_t)page * 2);
    CHECK(gco2D_FilterBlitEx2(eng,
                              &srcaddr, 1, &ss, 1, 0, 212, 0, W, H, &sr,
                              &dstaddr, 1, &ds, 1, 0, 211, 0, W, H,
                              &abs_rect, 0) == 0);
    CHECK(g_2d.has_clip == 1);                       /* neither set nor cleared */
    CHECK(!fb_nonzero(fbmem, (size_t)page * 2));

    /* the same call after an absolute clip stores page 1 */
    CHECK(gco2D_SetClipping(eng, &abs_clip) == 0);
    CHECK(gco2D_FilterBlitEx2(eng,
                              &srcaddr, 1, &ss, 1, 0, 212, 0, W, H, &sr,
                              &dstaddr, 1, &ds, 1, 0, 211, 0, W, H,
                              &abs_rect, 0) == 0);
    CHECK(fbmem[0] == 0x00);
    CHECK(fbmem[page] == 0x33);
    free(fbmem);
    free(srcmem);
}

/* ------------------------------------------------------------------ */
/* 30. CHARACTERIZATION: an empty, inverted, negative or oversized     */
/*     clip clears clipping entirely (has_clip=0) instead of making    */
/*     the blit draw nothing.  Stock galcore's empty-clip semantics    */
/*     are unverified; this test pins the current over-draw risk.      */
/* ------------------------------------------------------------------ */
static void test_clip_invalid_disables_clipping(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    unsigned char fbmem[64], srcmem[64];
    struct gcsRECT rect = { 0, 0, 4, 4 };
    struct gcsRECT empty = { 2, 2, 2, 3 };           /* zero width */
    struct gcsRECT inverted = { 4, 0, 2, 4 };        /* left > right */
    struct gcsRECT negative = { -1, 0, 4, 4 };
    struct gcsRECT oversized = { 0, 0, 40000, 4 };   /* > 32768 */
    nac_gal_soft2d_test_reset();
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, 16, fbmem, 0x40000000u) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    memset(srcmem, 0xAB, sizeof(srcmem));
    CHECK(gcoSURF_SetBuffer(client, 6, 212, 16, srcmem, 0x70001000u) == 0);
    CHECK(gco2D_SetSource(eng, &rect) == 0);

    { const struct gcsRECT *bad[4];
      int i;
      bad[0] = &empty; bad[1] = &inverted; bad[2] = &negative; bad[3] = &oversized;
      for (i = 0; i < 4; i++) {
          memset(fbmem, 0, sizeof(fbmem));
          CHECK(gco2D_SetClipping(eng, bad[i]) == 0);
          CHECK(g_2d.has_clip == 0);                 /* clip ignored */
          CHECK(gco2D_Blit(eng, 1, &rect, 204, 204, 212) == 0);
          CHECK(fbmem[0] == 0xAB);                   /* unclipped draw */
          CHECK(fbmem[3 * 16 + 3 * 4] == 0xAB);
      } }
    /* NULL clears clipping as well */
    memset(fbmem, 0, sizeof(fbmem));
    CHECK(gco2D_SetClipping(eng, 0) == 0);
    CHECK(g_2d.has_clip == 0);
    CHECK(gco2D_Blit(eng, 1, &rect, 204, 204, 212) == 0);
    CHECK(fbmem[0] == 0xAB);
}

/* ------------------------------------------------------------------ */
/* 31. CONTRACT: one clip applies to every rectangle in a multi-rect   */
/*     Blit; a rectangle entirely outside the clip writes nothing and  */
/*     an overlapping one writes only its intersection.                */
/* ------------------------------------------------------------------ */
static void test_clip_multi_rect(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    const int W = 16, st = W * 4;
    unsigned char fbmem[16 * 8 * 4], srcmem[4 * 4 * 4];
    struct gcsRECT sr = { 0, 0, 4, 4 };
    struct gcsRECT rects[2] = { { 0, 0, 4, 4 }, { 8, 0, 12, 4 } };
    struct gcsRECT clip = { 6, 0, 16, 8 };
    nac_gal_soft2d_test_reset();
    memset(fbmem, 0, sizeof(fbmem));
    memset(srcmem, 0x66, sizeof(srcmem));
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, st, fbmem, 0x40000000u) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, 212, 16, srcmem, 0x70001000u) == 0);
    CHECK(gco2D_SetSource(eng, &sr) == 0);
    CHECK(gco2D_SetClipping(eng, &clip) == 0);
    CHECK(gco2D_Blit(eng, 2, rects, 204, 204, 212) == 0);
    CHECK(fbmem[0] == 0x00);                        /* rect 0 clipped away */
    CHECK(fbmem[3 * (size_t)st + 3 * 4] == 0x00);
    CHECK(fbmem[8 * 4] == 0x66);                    /* rect 1 written */
    CHECK(fbmem[3 * (size_t)st + 11 * 4] == 0x66);
    CHECK(fbmem[12 * 4] == 0x00);                   /* right of rect 1 */
}

/* ------------------------------------------------------------------ */
/* 32. CONTRACT: a destination rectangle wider than the surface is     */
/*     clamped to the surface's columns instead of spilling into the   */
/*     next row.  This started as the W83 CHARACTERIZATION of the      */
/*     missing clamp ("if a surface clamp lands, update this test      */
/*     deliberately"); the column bound in store_px/fetch_px is that   */
/*     decision, so the assertion is inverted on purpose.  Rows are    */
/*     deliberately not bounded: a page offset is a whole number of    */
/*     rows and a page-1 view legitimately starts at row 0 of its own  */
/*     page.                                                           */
/* ------------------------------------------------------------------ */
static void test_store_write_bounds_are_clamped(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    const int W = 4, H = 4, st = W * 4;
    unsigned char *guard = calloc(1, (size_t)st * (H + 2));
    unsigned char srcmem[8 * 4];
    struct gcsRECT rect = { 0, 0, 8, 1 };           /* 2x the surface width */
    gctUINT32 w = 0, h = 0;
    nac_gal_soft2d_test_reset();
    CHECK(guard != 0);
    if (!guard) return;
    memset(srcmem, 0x7E, sizeof(srcmem));
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, W, H, 1, 6, 211, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, st, guard, 0x40000000u) == 0);
    CHECK(gcoSURF_GetSize(fb, &w, &h, 0) == 0);
    CHECK(w == (gctUINT32)W && h == (gctUINT32)H);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, 212, 32, srcmem, 0x70001000u) == 0);
    CHECK(gco2D_SetSource(eng, &rect) == 0);
    CHECK(gco2D_Blit(eng, 1, &rect, 204, 204, 212) == 0);
    /* row 0's four columns are written ... */
    CHECK(guard[0] == 0x7E && guard[3] == 0xFF);
    /* ... and rect pixels 4..7 are dropped instead of spilling into row 1's
     * first 16 bytes (they read 0x7E before the column clamp) */
    CHECK(guard[st] == 0x00 && guard[st + 2] == 0x00 && guard[st + 3] == 0x00);
    /* the guard row after the surface is untouched */
    CHECK(guard[(size_t)2 * st] == 0x00);
    free(guard);
}

/* ------------------------------------------------------------------ */
/* 38. Unscaled 32-bit "word band" — the TCG fast path for the calls   */
/*     the stock pipeline actually makes (1:1 A8R8G8B8/X8R8G8B8).     */
/*     These four cases pin store_px()'s conventions:                  */
/*       - X8R8G8B8 destination: top byte 0xff whatever the source     */
/*         alpha/padding byte held;                                    */
/*       - A8R8G8B8 destination with blending DISABLED: the source     */
/*         alpha byte is carried through (store_px writes the fetched  */
/*         alpha, it does not invent 0xff);                            */
/*       - straight source-over for a mid alpha, alpha 0 untouched;    */
/*       - premultiplied mode adds the source channel unscaled.         */
/*     Each case rebuilds the surfaces: two surfaces must never share   */
/*     a bus address, or resolve_surface() would bind the first one.    */
/* ------------------------------------------------------------------ */

/* Seeds an A8R8G8B8 source whose bytes are unique per pixel, so a wrong
 * byte order or a stale alpha shows up as an exact equality failure. */
static void seed_word_src(unsigned char *srcmem, int n) {
    int i;
    for (i = 0; i < n; i++) {
        unsigned char *p = srcmem + (size_t)i * 4;
        p[0] = (unsigned char)(0x10 + i);        /* B */
        p[1] = (unsigned char)(0x40 + i);        /* G */
        p[2] = (unsigned char)(0x80 + i);        /* R */
        p[3] = (unsigned char)(i * 0x40);        /* A */
    }
}

static void test_word_band_x8_target(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    const int W = 4, H = 2, st = W * 4;
    unsigned char *fbmem = calloc((size_t)st, (size_t)H);
    unsigned char *srcmem = calloc((size_t)st, (size_t)H);
    struct gcsRECT rect = { 0, 0, W, H };
    int i;
    nac_gal_soft2d_test_reset();
    CHECK(fbmem != 0 && srcmem != 0);
    if (!fbmem || !srcmem) { free(fbmem); free(srcmem); return; }
    seed_word_src(srcmem, W * H);
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, W, H, 1, 6, 211, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, st, fbmem, 0x40000000u) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, 212, st, srcmem, 0) == 0);
    CHECK(gco2D_DisableAlphaBlend(eng) == 0);
    CHECK(gco2D_SetSource(eng, &rect) == 0);
    memset(fbmem, 0x5a, (size_t)st * H);
    CHECK(gco2D_Blit(eng, 1, &rect, 204, 204, 212) == 0);
    for (i = 0; i < W * H; i++) {
        unsigned char *d = fbmem + (size_t)i * 4;
        unsigned char *s = srcmem + (size_t)i * 4;
        CHECK(d[0] == s[0] && d[1] == s[1] && d[2] == s[2]);   /* RGB */
        CHECK(d[3] == 0xff);                                   /* X byte */
    }
    free(fbmem);
    free(srcmem);
}

static void test_word_band_a8_target_opaque(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    const int W = 4, H = 2, st = W * 4;
    unsigned char *fbmem = calloc((size_t)st, (size_t)H);
    unsigned char *srcmem = calloc((size_t)st, (size_t)H);
    struct gcsRECT rect = { 0, 0, W, H };
    nac_gal_soft2d_test_reset();
    CHECK(fbmem != 0 && srcmem != 0);
    if (!fbmem || !srcmem) { free(fbmem); free(srcmem); return; }
    seed_word_src(srcmem, W * H);
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, W, H, 1, 6, 212, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 212, st, fbmem, 0x40000000u) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, 212, st, srcmem, 0) == 0);
    CHECK(gco2D_DisableAlphaBlend(eng) == 0);
    CHECK(gco2D_SetSource(eng, &rect) == 0);
    memset(fbmem, 0x5a, (size_t)st * H);
    CHECK(gco2D_Blit(eng, 1, &rect, 204, 204, 212) == 0);
    /* blending off: the A8R8G8B8 target keeps the source's alpha byte */
    CHECK(memcmp(fbmem, srcmem, (size_t)st * H) == 0);
    free(fbmem);
    free(srcmem);
}

static void test_word_band_straight_blend(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    const int W = 4, H = 2, st = W * 4;
    unsigned char *fbmem = calloc((size_t)st, (size_t)H);
    unsigned char *srcmem = calloc((size_t)st, (size_t)H);
    struct gcsRECT rect = { 0, 0, W, H };
    int i;
    nac_gal_soft2d_test_reset();
    CHECK(fbmem != 0 && srcmem != 0);
    if (!fbmem || !srcmem) { free(fbmem); free(srcmem); return; }
    seed_word_src(srcmem, W * H);
    srcmem[3] = 0x00;          /* pixel 0: fully transparent */
    srcmem[1 * 4 + 3] = 0x40;  /* pixel 1: mid alpha            */
    srcmem[2 * 4 + 3] = 0xff;  /* pixel 2: opaque               */
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, W, H, 1, 6, 211, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, st, fbmem, 0x40000000u) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, 212, st, srcmem, 0) == 0);
    CHECK(gco2D_EnableAlphaBlendAdvanced(eng, 1, 0, 0, 0, 255, 255) == 0);
    CHECK(gco2D_SetSource(eng, &rect) == 0);
    memset(fbmem, 0x20, (size_t)st * H);       /* dst = 0x202020 */
    CHECK(gco2D_Blit(eng, 1, &rect, 204, 204, 212) == 0);
    /* alpha 0: destination untouched */
    CHECK(fbmem[0] == 0x20 && fbmem[1] == 0x20 && fbmem[2] == 0x20 &&
          fbmem[3] == 0x20);
    /* alpha 0x40: out = (s*64 + d*191)/255 per channel, top byte 0xff */
    CHECK(fbmem[6] == (unsigned char)((srcmem[6] * 64 + 0x20 * 191) / 255));
    CHECK(fbmem[5] == (unsigned char)((srcmem[5] * 64 + 0x20 * 191) / 255));
    CHECK(fbmem[4] == (unsigned char)((srcmem[4] * 64 + 0x20 * 191) / 255));
    CHECK(fbmem[7] == 0xff);
    /* alpha 255: source word, top byte 0xff */
    CHECK(fbmem[8] == srcmem[8] && fbmem[9] == srcmem[9] &&
          fbmem[10] == srcmem[10] && fbmem[11] == 0xff);
    /* a further mid-alpha pixel (seeded 0xc0) also lands opaque */
    CHECK(fbmem[3 * 4 + 3] == 0xff);
    (void)i;
    free(fbmem);
    free(srcmem);
}

static void test_word_band_premultiplied(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    const int W = 2, H = 1, st = W * 4;
    unsigned char *fbmem = calloc((size_t)st, (size_t)H);
    unsigned char *srcmem = calloc((size_t)st, (size_t)H);
    struct gcsRECT rect = { 0, 0, W, H };
    nac_gal_soft2d_test_reset();
    CHECK(fbmem != 0 && srcmem != 0);
    if (!fbmem || !srcmem) { free(fbmem); free(srcmem); return; }
    /* premultiplied source pixel: r = 0x60 already scaled by a = 0x40 */
    srcmem[0] = 0x00; srcmem[1] = 0x00; srcmem[2] = 0x60; srcmem[3] = 0x40;
    srcmem[4] = 0x00; srcmem[5] = 0x00; srcmem[6] = 0x60; srcmem[7] = 0x40;
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, W, H, 1, 6, 211, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, st, fbmem, 0x40000000u) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, 212, st, srcmem, 0) == 0);
    /* pixel-alpha mode 2 = premultiplied (blend_px's non-straight branch) */
    CHECK(gco2D_EnableAlphaBlendAdvanced(eng, 2, 0, 0, 0, 255, 255) == 0);
    CHECK(gco2D_SetSource(eng, &rect) == 0);
    memset(fbmem, 0x20, (size_t)st * H);
    CHECK(gco2D_Blit(eng, 1, &rect, 204, 204, 212) == 0);
    /* out = s + d*(255-a)/255, source NOT multiplied again */
    CHECK(fbmem[2] == (unsigned char)(0x60 + (0x20 * (255 - 0x40)) / 255));
    CHECK(fbmem[1] == (unsigned char)((0x20 * (255 - 0x40)) / 255));
    CHECK(fbmem[0] == (unsigned char)((0x20 * (255 - 0x40)) / 255));
    CHECK(fbmem[3] == 0xff);
    free(fbmem);
    free(srcmem);
}

/* ------------------------------------------------------------------ */
/* 39. Scaled source sampling — the sampler walks the column index     */
/*     incrementally (floor(x*sw/dw) without one division per pixel).  */
/*     Pins the nearest-neighbour mapping: 4 source columns into 7      */
/*     destination columns is 0,0,1,1,2,2,3 (never 0,1,2,3,... backwards). */
/* ------------------------------------------------------------------ */
static void test_scaled_index_walk(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    const int SW = 4, DW = 7, SH = 2, DH = 3;
    const int sst = SW * 4, dst_stride = DW * 4;
    unsigned char *fbmem = calloc(1, (size_t)dst_stride * DH);
    unsigned char *srcmem = calloc(1, (size_t)sst * SH);
    struct gcsRECT sr = { 0, 0, SW, SH };
    struct gcsRECT dr = { 0, 0, DW, DH };
    int x, y;
    nac_gal_soft2d_test_reset();
    CHECK(fbmem != 0 && srcmem != 0);
    if (!fbmem || !srcmem) { free(fbmem); free(srcmem); return; }
    for (y = 0; y < SH; y++)
        for (x = 0; x < SW; x++)
            srcmem[(size_t)y * sst + (size_t)x * 4 + 2] = (unsigned char)(0x10 * (x + 1));
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, DW, DH, 1, 6, 211, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, dst_stride, fbmem, 0x40000000u) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, 212, sst, srcmem, 0) == 0);
    CHECK(gco2D_DisableAlphaBlend(eng) == 0);
    CHECK(gco2D_SetSource(eng, &sr) == 0);
    CHECK(gco2D_Blit(eng, 1, &dr, 204, 204, 212) == 0);
    { static const int sx_of[7] = { 0, 0, 1, 1, 2, 2, 3 };
      int i;
      for (y = 0; y < DH; y++)
          for (i = 0; i < DW; i++)
              CHECK(fbmem[(size_t)y * dst_stride + (size_t)i * 4 + 2] ==
                    (unsigned char)(0x10 * (sx_of[i] + 1))); }
    /* the same rows all come from the vertical walk: 2 rows into 3 is 0,0,1 */
    CHECK(fbmem[2] == 0x10 && fbmem[(size_t)dst_stride + 2] == 0x10);
    CHECK(fbmem[(size_t)2 * dst_stride + 2] == 0x10 &&
          fbmem[(size_t)2 * dst_stride + 3 * 4 + 2] == 0x20);
    free(fbmem);
    free(srcmem);
}

/* ------------------------------------------------------------------ */
/* 40. CopyPixels word path — the plugin's per-buffer wl_shm import    */
/*     (@0xd4d0).  The word loop must reproduce fetch_px+store_px:     */
/*     A8R8G8B8 -> A8R8G8B8 is a byte-exact copy, X8R8G8B8 target      */
/*     gets 0xff in the padding byte, and a negative height flips the  */
/*     rows exactly as the generic loop does.                          */
/* ------------------------------------------------------------------ */
static void test_opaque_argb_row_alignment_and_aliasing(void) {
    gctUINT32 actual_words[32], expected_words[32];
    unsigned char *actual = (unsigned char *)actual_words;
    unsigned char *expected = (unsigned char *)expected_words;
    const int offsets[][2] = {{0, 64}, {0, 4}, {4, 0}, {1, 2}, {1, 65}};
    const int widths[] = {1, 4, 7};
    for (size_t pair = 0; pair < sizeof(offsets) / sizeof(offsets[0]); ++pair) {
        int src = offsets[pair][0], dst = offsets[pair][1];
        for (size_t w = 0; w < sizeof(widths) / sizeof(widths[0]); ++w) {
            for (size_t i = 0; i < sizeof(actual_words); ++i)
                expected[i] = actual[i] = (unsigned char)(13 * i + 7);
            for (int x = 0; x < widths[w]; ++x) {
                gctUINT32 pixel = load_u32(expected + src + 4 * x);
                store_u32(expected + dst + 4 * x, pixel | 0xff000000u);
            }
            copy_opaque_argb_row(actual + dst, actual + src, widths[w]);
            CHECK(memcmp(actual, expected, sizeof(actual_words)) == 0);
        }
    }
}

static void test_copy_pixels_word_path(void) {
    gcoSURF src = 0, dst = 0;
    const int W = 4, H = 3, st = W * 4;
    unsigned char *smem = calloc((size_t)st, (size_t)H);
    unsigned char *dmem = calloc((size_t)st, (size_t)H);
    nac_gal_soft2d_test_reset();
    CHECK(smem != 0 && dmem != 0);
    if (!smem || !dmem) { free(smem); free(dmem); return; }
    seed_word_src(smem, W * H);
    /* A8R8G8B8 -> A8R8G8B8: byte-exact */
    CHECK(gcoSURF_Construct(0, W, H, 1, 6, 212, 8, &src) == 0);
    CHECK(gcoSURF_SetBuffer(src, 6, 212, st, smem, 0x70000000u) == 0);
    CHECK(gcoSURF_Construct(0, W, H, 1, 6, 212, 8, &dst) == 0);
    CHECK(gcoSURF_SetBuffer(dst, 6, 212, st, dmem, 0x40000000u) == 0);
    memset(dmem, 0x5a, (size_t)st * H);
    CHECK(gcoSURF_CopyPixels(src, dst, 1, 0, 1, 0, W - 1, H) == 0);
    { int y;
      for (y = 0; y < H; y++) {
          /* column 0 is outside the copied span and keeps the fill */
          CHECK(dmem[(size_t)y * st] == 0x5a);
          CHECK(memcmp(dmem + (size_t)y * st + 4,
                       smem + (size_t)y * st + 4, (size_t)(W - 1) * 4) == 0);
      } }

    /* A8R8G8B8 -> X8R8G8B8: RGB bytes copied, padding byte forced 0xff */
    CHECK(gcoSURF_Construct(0, W, H, 1, 6, 211, 8, &dst) == 0);
    CHECK(gcoSURF_SetBuffer(dst, 6, 211, st, dmem, 0x40000000u) == 0);
    memset(dmem, 0x00, (size_t)st * H);
    CHECK(gcoSURF_CopyPixels(src, dst, 0, 0, 0, 0, W, H) == 0);
    { int i;
      for (i = 0; i < W * H; i++) {
          unsigned char *d = dmem + (size_t)i * 4;
          unsigned char *s = smem + (size_t)i * 4;
          CHECK(d[0] == s[0] && d[1] == s[1] && d[2] == s[2]);
          CHECK(d[3] == 0xff);
      } }

    /* negative height flips rows: dst row 0 takes src row h-1 */
    CHECK(gcoSURF_Construct(0, W, H, 1, 6, 212, 8, &dst) == 0);
    CHECK(gcoSURF_SetBuffer(dst, 6, 212, st, dmem, 0x40000000u) == 0);
    memset(dmem, 0x00, (size_t)st * H);
    CHECK(gcoSURF_CopyPixels(src, dst, 0, 0, 0, 0, W, -H) == 0);
    CHECK(memcmp(dmem, smem + (size_t)(H - 1) * st, (size_t)st) == 0);
    CHECK(memcmp(dmem + (size_t)(H - 1) * st, smem, (size_t)st) == 0);

    /* A8R8G8B8 -> A8R8G8B8 with a stride wider than the row: each row is a
     * byte-exact copy of Width words and the padding bytes stay untouched. */
    {
        const int W2 = 3, H2 = 2, st2 = 16;
        unsigned char *s2 = calloc((size_t)st2, (size_t)H2);
        unsigned char *d2 = calloc((size_t)st2, (size_t)H2);
        gcoSURF src2 = 0, dst2 = 0;
        int y;
        CHECK(s2 != 0 && d2 != 0);
        if (s2 && d2) {
            memset(s2, 0x33, (size_t)st2 * H2);
            memset(d2, 0x5a, (size_t)st2 * H2);
            CHECK(gcoSURF_Construct(0, W2, H2, 1, 6, 212, 8, &src2) == 0);
            CHECK(gcoSURF_SetBuffer(src2, 6, 212, st2, s2, 0x71000000u) == 0);
            CHECK(gcoSURF_Construct(0, W2, H2, 1, 6, 212, 8, &dst2) == 0);
            CHECK(gcoSURF_SetBuffer(dst2, 6, 212, st2, d2, 0x41000000u) == 0);
            CHECK(gcoSURF_CopyPixels(src2, dst2, 0, 0, 0, 0, W2, H2) == 0);
            for (y = 0; y < H2; y++) {
                CHECK(memcmp(d2 + (size_t)y * st2, s2 + (size_t)y * st2,
                             (size_t)W2 * 4) == 0);
                CHECK(d2[(size_t)y * st2 + W2 * 4] == 0x5a);
            }
        }
        free(s2);
        free(d2);
    }

    /* Positive-height contiguous full-width copy uses the single-span
     * fast path and is byte-identical. */
    {
        const int W3 = 2, H3 = 3, st3 = W3 * 4;
        unsigned char *s3 = calloc((size_t)st3, (size_t)H3);
        unsigned char *d3 = calloc((size_t)st3, (size_t)H3);
        gcoSURF src3 = 0, dst3 = 0;
        CHECK(s3 != 0 && d3 != 0);
        if (s3 && d3) {
            seed_word_src(s3, W3 * H3);
            memset(d3, 0x5a, (size_t)st3 * H3);
            CHECK(gcoSURF_Construct(0, W3, H3, 1, 6, 212, 8, &src3) == 0);
            CHECK(gcoSURF_SetBuffer(src3, 6, 212, st3, s3, 0x72000000u) == 0);
            CHECK(gcoSURF_Construct(0, W3, H3, 1, 6, 212, 8, &dst3) == 0);
            CHECK(gcoSURF_SetBuffer(dst3, 6, 212, st3, d3, 0x42000000u) == 0);
            CHECK(gcoSURF_CopyPixels(src3, dst3, 0, 0, 0, 0, W3, H3) == 0);
            CHECK(memcmp(d3, s3, (size_t)st3 * H3) == 0);
        }
        free(s3);
        free(d3);
    }
    free(smem);
    free(dmem);
}

/* ------------------------------------------------------------------ */
/* 33. CHARACTERIZATION: real-memory resolver coverage is the          */
/*     double-buffered span plus a 64-byte slack, so a page-2 base     */
/*     still resolves but page 2 + 64 and page 3 do not.  A SetTarget  */
/*     for an unresolvable page leaves the PREVIOUS target bound with  */
/*     offset 0, so a following Blit silently writes that old page.    */
/*     Stock yres_virtual is documented as >= 2 pages; the exact page  */
/*     count is unverified, so this pins current behaviour, it does    */
/*     not assert correct >2-page panning.                             */
/* ------------------------------------------------------------------ */
static void test_page_resolution_and_pending_target(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    const int W = 8, H = 4, st = W * 4, page = W * 4 * 4;
    unsigned char *fbmem = calloc(1, (size_t)page * 3);
    unsigned char *srcmem = calloc(1, (size_t)W * H * 4);
    struct gcsRECT sr = { 0, 0, W, H };
    struct gcsRECT dr = { 0, 0, W, H };
    nac_gal_soft2d_test_reset();
    CHECK(fbmem != 0 && srcmem != 0);
    if (!fbmem || !srcmem) { free(fbmem); free(srcmem); return; }
    memset(srcmem, 0x77, (size_t)W * H * 4);
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, W, H, 1, 6, 211, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, st, fbmem, 0x40000000u) == 0);
    CHECK(gcoSURF_ConstructWrapper(0, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, 212, 32, srcmem, 0x70001000u) == 0);
    CHECK(resolve_surface(0x40000000u) == (struct shim_surf *)fb);
    CHECK(resolve_surface(0x40000000u + (gctUINT32)page) == (struct shim_surf *)fb);
    CHECK(resolve_surface(0x40000000u + (gctUINT32)page * 2) == (struct shim_surf *)fb);
    CHECK(resolve_surface(0x40000000u + (gctUINT32)page * 2 + 64u) == 0);
    CHECK(resolve_surface(0x40000000u + (gctUINT32)page * 3) == 0);

    /* an unresolvable page target is left pending; the old target stays */
    CHECK(g_2d.target == (struct shim_surf *)fb);
    CHECK(g_2d.target_offset == 0u);
    CHECK(gco2D_SetTarget(eng, 0x40000000u + (gctUINT32)page * 3, st, 0, W) == 0);
    CHECK(g_2d.pending_target_addr == 0x40000000u + (gctUINT32)page * 3);
    CHECK(g_2d.target == (struct shim_surf *)fb);
    CHECK(g_2d.target_offset == 0u);
    CHECK(gco2D_SetSource(eng, &sr) == 0);
    CHECK(gco2D_Blit(eng, 1, &dr, 204, 204, 212) == 0);
    CHECK(fbmem[0] == 0x77);                        /* wrote page 0 */
    CHECK(!fb_nonzero(fbmem + page, (size_t)page * 2));
    free(fbmem);
    free(srcmem);
}

/* ------------------------------------------------------------------ */
/* 34. CONTRACT (reconciliation with W86 `filter_window()`): a        */
/*     NON-NULL DstSubRect switches FilterBlitEx2 to the separate      */
/*     damage window, which by default does NOT consult the engine     */
/*     clip (NAC_GAL_FILTER_DAMAGE unset/"1"), does intersect it in    */
/*     "strict", and falls back to ordinary clip semantics for "0".    */
/*     So W83's sticky-clip finding (test 29) constrains the           */
/*     DstSubRect==NULL path only; it must not be read as "an engine   */
/*     clip always suppresses a scaled filter blit".                   */
/* ------------------------------------------------------------------ */
static void test_filter_damage_clip_matrix(void) {
    gcoSURF fb = 0, client = 0;
    gco2D eng = 0;
    const int W = 8, H = 16, st = W * 4, page = W * 4 * 8;
    unsigned char *fbmem = calloc(1, (size_t)st * H);
    unsigned char *srcmem = calloc(1, (size_t)st * H);
    struct gcsRECT sr = { 0, 0, W, 8 };
    struct gcsRECT dr = { 0, 0, W, 8 };         /* page-local target rect */
    struct gcsRECT sub = { 0, 0, W, 8 };        /* full damage window */
    struct gcsRECT far_clip = { 0, 8, W, 16 };  /* valid clip, disjoint */
    gctUINT32 srcaddr = 0x70001000u, page1 = 0x40000000u + (gctUINT32)page;
    gctUINT32 ss = (gctUINT32)st, ds = (gctUINT32)st;
    nac_gal_soft2d_test_reset();
    CHECK(fbmem != 0 && srcmem != 0);
    if (!fbmem || !srcmem) { free(fbmem); free(srcmem); return; }
    memset(srcmem, 0x33, (size_t)st * H);
    CHECK(gcoHAL_Get2DEngine(0, &eng) == 0);
    CHECK(gcoSURF_Construct(0, W, H, 1, 6, 211, 8, &fb) == 0);
    CHECK(gcoSURF_SetBuffer(fb, 6, 211, st, fbmem, 0x40000000u) == 0);
    /* The source must be a CONSTRUCTED surface: the damage-window path
     * validates the source view (`filter_view` needs h > 0), unlike the
     * legacy path a wrapper surface is enough for (test 29). */
    CHECK(gcoSURF_Construct(0, W, H, 1, 6, 212, 8, &client) == 0);
    CHECK(gcoSURF_SetBuffer(client, 6, 212, st, srcmem, srcaddr) == 0);

    /* a stale clip from an earlier page-local pass: valid, disjoint from
     * the page-1 window the filter blit is about to write */
    CHECK(gco2D_SetClipping(eng, &far_clip) == 0);
    CHECK(g_2d.has_clip == 1);

    /* default WINDOW: the separate window ignores the engine clip */
    { CHECK(unsetenv("NAC_GAL_FILTER_DAMAGE") == 0);
      memset(fbmem, 0, (size_t)st * H);
      CHECK(gco2D_FilterBlitEx2(eng, &srcaddr, 1, &ss, 1, 0, 212, 0, W, 8,
                                &sr, &page1, 1, &ds, 1, 0, 211, 0, W, 8,
                                &dr, &sub) == 0);
      CHECK(fbmem[0] == 0x00);                  /* page 0 untouched */
      CHECK(fbmem[page] == 0x33);               /* page 1 written */
      CHECK(g_2d.has_clip == 1); }              /* clip neither set nor cleared */

    /* "strict": the same window additionally intersects the engine clip */
    { CHECK(setenv("NAC_GAL_FILTER_DAMAGE", "strict", 1) == 0);
      memset(fbmem, 0, (size_t)st * H);
      CHECK(gco2D_FilterBlitEx2(eng, &srcaddr, 1, &ss, 1, 0, 212, 0, W, 8,
                                &sr, &page1, 1, &ds, 1, 0, 211, 0, W, 8,
                                &dr, &sub) == 0);
      CHECK(!fb_nonzero(fbmem, (size_t)st * H)); }

    /* "0" (legacy opt-out): DstSubRect ignored, ordinary clip applies */
    { CHECK(setenv("NAC_GAL_FILTER_DAMAGE", "0", 1) == 0);
      memset(fbmem, 0, (size_t)st * H);
      CHECK(gco2D_FilterBlitEx2(eng, &srcaddr, 1, &ss, 1, 0, 212, 0, W, 8,
                                &sr, &page1, 1, &ds, 1, 0, 211, 0, W, 8,
                                &dr, &sub) == 0);
      CHECK(!fb_nonzero(fbmem, (size_t)st * H)); }

    /* NULL DstSubRect: always the legacy path, whatever the mode is */
    { memset(fbmem, 0, (size_t)st * H);
      CHECK(gco2D_FilterBlitEx2(eng, &srcaddr, 1, &ss, 1, 0, 212, 0, W, 8,
                                &sr, &page1, 1, &ds, 1, 0, 211, 0, W, 8,
                                &dr, 0) == 0);
      CHECK(!fb_nonzero(fbmem, (size_t)st * H)); }

    CHECK(unsetenv("NAC_GAL_FILTER_DAMAGE") == 0);
    free(fbmem);
    free(srcmem);
}

/* ------------------------------------------------------------------ */
/* 37. Engine lock: a lock inherited across fork() is reclaimed, and a   */
/*     live contention does not starve the holder.                     */
/*                                                                     */
/*     winston's output plugin forks (crash reporter, wd_trigger,      */
/*     helper children) while a blit can be in flight on another       */
/*     thread. The child inherits g_lock == 1 with only the forking    */
/*     thread alive, so a plain spin never ends: the child's next blit */
/*     burns a CPU forever, the HMI stops committing buffers (Settings */
/*     stays on LOADING, D-Bus NoReply) and the stock compositor ends  */
/*     up painting its background only.                                */
/* ------------------------------------------------------------------ */
static void test_engine_lock_fork_safety(void) {
    int fds[2];
    pid_t pid;
    int status = 0;
    char byte = 0;

    CHECK(pipe(fds) == 0);
    /* Simulate a parent thread holding the lock: pid is not ours. */
    g_lock = 1;
    g_lock_pid = (int)getpid() + 4242;
    pid = fork();
    CHECK(pid >= 0);
    if (pid == 0) {
        /* The child has the forking thread only; eng_lock must not spin. */
        close(fds[0]);
        eng_lock();
        eng_unlock();
        (void)!write(fds[1], "1", 1);
        _exit(0);
    }
    close(fds[1]);
    CHECK(read(fds[0], &byte, 1) == 1);
    CHECK(byte == '1');
    close(fds[0]);
    CHECK(waitpid(pid, &status, 0) == pid);
    CHECK(WIFEXITED(status));
    CHECK(WEXITSTATUS(status) == 0);
    /* The parent's lock is untouched by the child (private memory). */
    CHECK(g_lock == 1);

    /* Normal path after the fork: this process owns and reuses the lock. */
    g_lock = 0;
    g_lock_pid = 0;
    eng_lock();
    CHECK(g_lock == 1);
    eng_unlock();
    CHECK(g_lock == 0);
    eng_lock();
    eng_unlock();
    CHECK(g_lock_pid == (int)getpid());
}

int main(int argc, char **argv) {
    /* argv[1] == "filter" runs only test_filter_damage(), so the new
     * damage cases can be exercised isolated under ASan/UBSan (the
     * full suite has a pre-existing double-destroy UAF at baseline). */
    if (argc > 1 && !strcmp(argv[1], "filter")) {
        test_filter_damage();
        printf("nac_gal_soft2d filter: %d checks, %d failures\n", checks, failures);
        return failures ? 1 : 0;
    }
    test_filter_damage();
    test_version_query();
    test_init_local_display_info();
    test_get_2d_engine();
    test_query_format();
    test_surface_metadata();
    test_reference_surface();
    test_construct_wrapper();
    test_opaque_blit_to_fb();
    test_alpha_blend();
    test_clipping();
    test_filter_blit_scaled();
    test_set_target_binding(0);
    test_set_target_binding(1);
    test_global_color_fill();
    test_unresolved_source_white_fill();
    test_copy_pixels_and_map_user();
    test_16bpp_source();
    test_noblit_switch();
    test_flush_noop();
    test_phys_nonoverlap_regression();
    test_phys_reuse_after_destroy();
    test_phys_exhaustion_no_wrap();
    test_resolve_exact_beats_range();
    test_resolve_client_not_stolen_by_xrgb_logical();
    test_resolve_synthetic_ignores_logical_overlap();
    test_surf_table_reuse_beyond_max();
    test_clip_preserves_src_mapping();
    test_setwindow_sets_height_after_setbuffer();
    test_double_buffer_page1_offset();
    test_clip_edge_intersections();
    test_clip_scaled_mapping();
    test_clip_page_space_mismatch();
    test_clip_sticky_across_paths();
    test_clip_invalid_disables_clipping();
    test_clip_multi_rect();
    test_store_write_bounds_are_clamped();
    test_word_band_x8_target();
    test_word_band_a8_target_opaque();
    test_word_band_straight_blend();
    test_word_band_premultiplied();
    test_scaled_index_walk();
    test_opaque_argb_row_alignment_and_aliasing();
    test_copy_pixels_word_path();
    test_page_resolution_and_pending_target();
    test_filter_damage_clip_matrix();
    test_engine_lock_fork_safety();

    printf("nac_gal_soft2d: %d checks, %d failures\n", checks, failures);
    return failures ? 1 : 0;
}
