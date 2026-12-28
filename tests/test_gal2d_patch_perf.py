"""Compile the patch's actual rectangle kernels against an offline RAM model."""
import subprocess
import tempfile
import unittest
from pathlib import Path

PATCH = Path(__file__).resolve().parents[1] / "tools/patches/qemu-11.1.4-nac-gal2d.patch"

HOST = r"""
#include <assert.h>
#include <stdint.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
typedef uint64_t hwaddr;
typedef struct {
    uint32_t regs[16], pixels;
    uint8_t *gva_scratch;
    uint32_t gva_scratch_cap;
} NacGal2DState;
#define MiB (1u << 20)
static int alloc_calls, free_calls;
static void *test_malloc(size_t n)
{
    void *p = malloc(n);
    if (p) alloc_calls++;
    return p;
}
static void test_free(void *p)
{
    if (p) free_calls++;
    free(p);
}
#define g_try_malloc test_malloc
#define g_free test_free
static int current_cpu = 1, reads, fail_at, writes;
enum { BUFSZ = 65536 };
static uint8_t input[BUFSZ], output[BUFSZ];

static int cpu_memory_rw_debug(int cpu, hwaddr va, uint8_t *p, uint32_t n, bool wr)
{
    if (!cpu || wr || !n || va + n > sizeof(input)) return -1;
    assert(va / 4096 == (va + n - 1) / 4096);
    assert(va / 4096 == (unsigned)reads);
    if (++reads == fail_at) return -1;
    memcpy(p, input + va, n);
    return 0;
}
static void *nac_gal2d_map(hwaddr addr, hwaddr len, bool wr)
{
    if (!len || addr + len > sizeof(output)) return NULL;
    writes += wr;
    return (wr ? output : input) + addr;
}
#define nac_gal2d_unmap(p,n,w) ((void)0)
static uint32_t ldl_le_p(const uint8_t *p)
{
    return p[0] | p[1]<<8 | p[2]<<16 | (uint32_t)p[3]<<24;
}
static void stl_le_p(uint8_t *p, uint32_t v)
{
    for (int j = 0; j < 4; j++) p[j] = v >> (8*j);
}
"""

CHECKS = r"""
static uint32_t reference(uint32_t d, uint32_t s)
{
    unsigned a = s >> 24, v = 0xff000000u;
    if (!a) return d;
    for (int i = 0; i < 24; i += 8) {
        v |= ((((s >> i) & 255)*a + ((d >> i) & 255)*(255-a))/255) << i;
    }
    return v;
}

/* Every alpha 0..255 against every (src,dst) channel pair, via scalar and
 * SIMD row kernels, with deliberately unaligned buffers. */
static void test_blend_exhaustive(void)
{
    const unsigned pixels = 65536;
    uint8_t *src = malloc(pixels * 4 + 16);
    uint8_t *dst0 = malloc(pixels * 4 + 16);
    uint8_t *dst_s = malloc(pixels * 4 + 16);
    uint8_t *dst_v = malloc(pixels * 4 + 16);
    uint8_t *dst_r = malloc(pixels * 4 + 16);
    assert(src && dst0 && dst_s && dst_v && dst_r);
    memset(src, 0, pixels * 4 + 16);
    memset(dst0, 0, pixels * 4 + 16);
    memset(dst_s, 0, pixels * 4 + 16);
    memset(dst_v, 0, pixels * 4 + 16);
    memset(dst_r, 0, pixels * 4 + 16);
    memset(src + pixels * 4 + 4, 0xcc, 12);
    memset(dst0 + pixels * 4 + 4, 0xcc, 12);
    memset(dst_s + pixels * 4 + 4, 0xcc, 12);
    memset(dst_v + pixels * 4 + 4, 0xcc, 12);
    memset(dst_r + pixels * 4 + 4, 0xcc, 12);

    for (unsigned a = 0; a < 256; a++) {
        for (unsigned i = 0; i < pixels; i++) {
            unsigned sv = i & 255, dv = i >> 8;
            uint32_t s = (a << 24) |
                         ((((sv * 3) & 255)) << 16) |
                         (((sv ^ 0x5a) & 255) << 8) |
                         (sv & 255);
            uint32_t d = (((dv * 7) & 255) << 24) |
                         (((dv * 5) & 255) << 16) |
                         (((dv ^ 0x3c) & 255) << 8) |
                         (dv & 255);
            stl_le_p(src + 4 + 4 * i, s);
            stl_le_p(dst0 + 4 + 4 * i, d);
            stl_le_p(dst_r + 4 + 4 * i, reference(d, s));
        }
        memcpy(dst_s + 4, dst0 + 4, pixels * 4);
        memcpy(dst_v + 4, dst0 + 4, pixels * 4);
        nac_gal2d_blend_row_scalar(dst_s + 4, src + 4, pixels * 4);
        nac_gal2d_blend_row(dst_v + 4, src + 4, pixels * 4);
        assert(!memcmp(dst_s + 4, dst_r + 4, pixels * 4));
        assert(!memcmp(dst_v + 4, dst_r + 4, pixels * 4));
        /* Guard bytes around the unaligned target must stay untouched. */
        for (int g = 0; g < 4; g++) {
            assert(dst_v[g] == 0);
            assert(dst_v[4 + pixels * 4 + g] == 0xcc);
        }
    }

    /* Odd pixel counts and all start/end alignment combinations. */
    uint8_t a_buf[1024], b_buf[1024], ref_buf[1024];
    for (unsigned w = 1; w <= 67; w++) {
        for (unsigned so = 0; so < 4; so++) {
            for (unsigned dofs = 0; dofs < 4; dofs++) {
                size_t len = w * 4;
                for (size_t i = 0; i < sizeof(a_buf); i++) {
                    a_buf[i] = (uint8_t)(i * 73 + w * 11 + so);
                    b_buf[i] = (uint8_t)(i * 29 + dofs * 17);
                }
                for (size_t i = 0; i < len; i += 4) {
                    unsigned k = (unsigned)(i / 4 + 3 * w);
                    unsigned al = (k % 7 == 0) ? 0 :
                                  (k % 11 == 0) ? 255 : (k * 19) & 255;
                    a_buf[so + i + 3] = (uint8_t)al;
                }
                memcpy(ref_buf, b_buf, sizeof(b_buf));
                for (size_t i = 0; i < len; i += 4) {
                    uint32_t d = ldl_le_p(ref_buf + dofs + i);
                    uint32_t s = ldl_le_p(a_buf + so + i);
                    uint32_t out = reference(d, s);
                    stl_le_p(ref_buf + dofs + i, out);
                }
                uint8_t sbuf[1024], vbuf[1024];
                memcpy(sbuf, b_buf, sizeof(b_buf));
                memcpy(vbuf, b_buf, sizeof(b_buf));
                nac_gal2d_blend_row_scalar(sbuf + dofs, a_buf + so, len);
                nac_gal2d_blend_row(vbuf + dofs, a_buf + so, len);
                assert(!memcmp(sbuf, ref_buf, sizeof(sbuf)));
                assert(!memcmp(vbuf, ref_buf, sizeof(vbuf)));
            }
        }
    }

    /* Overlapping source/destination must keep the scalar forward order. */
    for (unsigned w = 1; w <= 33; w++) {
        for (int shift = -8; shift <= 8; shift += 4) {
            uint8_t o1[512], o2[512];
            size_t len = w * 4;
            for (size_t i = 0; i < sizeof(o1); i++) {
                o1[i] = (uint8_t)(i * 41 + 7);
            }
            for (size_t i = 0; i < len; i += 4) {
                o1[100 + i + 3] = (uint8_t)((i * 61 + 3) & 255);
            }
            memcpy(o2, o1, sizeof(o1));
            size_t src_off = 100;
            size_t dst_off = (size_t)((int)src_off + shift);
            nac_gal2d_blend_row_scalar(o1 + dst_off, o1 + src_off, len);
            nac_gal2d_blend_row(o2 + dst_off, o2 + src_off, len);
            assert(!memcmp(o1, o2, sizeof(o1)));
        }
    }
    free(src); free(dst0); free(dst_s); free(dst_v); free(dst_r);
}

/* Fill kernels across all widths/bpp/strides/alignment, checking padding. */
static void test_fill_exhaustive(void)
{
    uint8_t a[2048], b[2048], c[2048];
    const uint32_t color = 0xa1b2c3d4u;

    for (unsigned bpp = 1; bpp <= 4; bpp++) {
        for (unsigned w = 1; w <= 67; w++) {
            for (unsigned h = 1; h <= 4; h++) {
                for (unsigned off = 0; off < 4; off++) {
                    for (unsigned pad = 0; pad < 8; pad += 3) {
                        unsigned stride = w * bpp + pad;
                        for (unsigned i = 0; i < (unsigned)sizeof(a); i++) {
                            a[i] = b[i] = c[i] = (uint8_t)(i * 97);
                        }
                        nac_gal2d_fill_scalar(a + off, w, h, bpp, stride, color);
                        nac_gal2d_fill(b + off, w, h, bpp, stride, color);
                        /* Reference: byte-wise per row, padding untouched. */
                        for (unsigned y = 0; y < h; y++) {
                            for (unsigned j = 0; j < w * bpp; j++) {
                                c[off + y * stride + j] =
                                    (uint8_t)(color >> (8 * (j % bpp)));
                            }
                        }
                        assert(!memcmp(a, c, sizeof(c)));
                        assert(!memcmp(b, c, sizeof(c)));
                    }
                }
            }
        }
    }
}


/* Exact software reference for the VERSION 3 extended blend
 * (nac_gal_soft2d.c blend_word_argb / blit_band_argb[_scaled]). */
static uint32_t ref_blend_ex(uint32_t d, uint32_t src, unsigned opacity,
                             int src_opaque, int keep_top, int premult)
{
    int src_real_alpha = !src_opaque;
    int a, sr, sg, sb, r, g, b;

    if (!src_real_alpha && opacity == 255) {
        return keep_top ? src : (src | 0xff000000u);
    }
    a = src_real_alpha ? (int)(src >> 24) : 255;
    if (opacity != 255) a = a * (int)opacity / 255;
    if (a >= 255) return src | 0xff000000u;
    if (a <= 0) return d;
    r = (int)((d >> 16) & 0xff);
    g = (int)((d >> 8) & 0xff);
    b = (int)(d & 0xff);
    sr = (int)((src >> 16) & 0xff);
    sg = (int)((src >> 8) & 0xff);
    sb = (int)(src & 0xff);
    if (!premult) {
        r = (sr * a + r * (255 - a)) / 255;
        g = (sg * a + g * (255 - a)) / 255;
        b = (sb * a + b * (255 - a)) / 255;
    } else {
        if (opacity != 255) {
            sr = sr * (int)opacity / 255;
            sg = sg * (int)opacity / 255;
            sb = sb * (int)opacity / 255;
        }
        r = sr + (r * (255 - a)) / 255;
        g = sg + (g * (255 - a)) / 255;
        b = sb + (b * (255 - a)) / 255;
    }
    return 0xff000000u | ((uint32_t)r << 16) |
           ((uint32_t)g << 8) | (uint32_t)b;
}

/* Exhaust every opacity / source alpha / mode, then all channel byte pairs
 * for the representative opacities, plus the word-row kernels at every
 * alignment with guard bytes. */
static void test_blend_ext_exhaustive(void)
{
    static const uint32_t specials[] = {
        0x00000000u, 0xffffffffu, 0x00ff0000u, 0x0000ff00u,
        0x000000ffu, 0x80808080u, 0x7f7f7f7fu, 0x01fe7f80u,
        0xfe01fd02u, 0x00ffffffu, 0xffff0000u, 0x80000000u,
        0x01000000u, 0x00000001u, 0x12345678u, 0xdeadbeefu
    };
    unsigned op, mode, a, i, j;

    for (op = 0; op < 256; op++) {
        for (mode = 0; mode < 8; mode++) {
            int src_opaque = (int)(mode & 1u);
            int keep_top = (int)((mode >> 1) & 1u);
            int premult = (int)((mode >> 2) & 1u);
            for (a = 0; a < 256; a++) {
                uint32_t src = (a << 24) |
                    (((a * 73u + 11u) & 255u) << 16) |
                    (((a * 29u + 7u) & 255u) << 8) |
                    ((a * 131u + 3u) & 255u);
                for (i = 0; i < 4; i++) {
                    uint32_t d = ((0x40u + i * 0x30u) << 24) |
                        (((a * 17u + i * 0x55u) & 255u) << 16) |
                        (((a * 91u + i * 0x1du) & 255u) << 8) |
                        ((a * 53u + i * 0x77u) & 255u);
                    assert(nac_gal2d_blend_px_ex(d, src, op,
                                                 (uint32_t)src_opaque,
                                                 (uint32_t)keep_top,
                                                 (uint32_t)premult) ==
                           ref_blend_ex(d, src, op, src_opaque, keep_top,
                                        premult));
                }
            }
            for (i = 0; i < sizeof(specials) / sizeof(specials[0]); i++) {
                for (j = 0; j < sizeof(specials) / sizeof(specials[0]); j++) {
                    uint32_t sv = specials[i], dv = specials[j];
                    assert(nac_gal2d_blend_px_ex(dv, sv, op,
                                                 (uint32_t)src_opaque,
                                                 (uint32_t)keep_top,
                                                 (uint32_t)premult) ==
                           ref_blend_ex(dv, sv, op, src_opaque, keep_top,
                                        premult));
                }
            }
        }
    }

    {
        static const unsigned widths[] = { 1, 2, 3, 5, 8, 13, 17, 33 };
        static const unsigned ops[] = { 0, 1, 127, 128, 254, 255 };
        uint8_t src[1024], base[1024], a_s[1024], a_v[1024], exp[1024];
        for (mode = 0; mode < 8; mode++) {
            int src_opaque = (int)(mode & 1u);
            int keep_top = (int)((mode >> 1) & 1u);
            int premult = (int)((mode >> 2) & 1u);
            for (i = 0; i < sizeof(ops) / sizeof(ops[0]); i++) {
                unsigned opacity = ops[i];
                for (j = 0; j < sizeof(widths) / sizeof(widths[0]); j++) {
                    unsigned w = widths[j], so, dofs, x, k;
                    size_t len = (size_t)w * 4;
                    for (so = 0; so < 4; so += 3) {
                        for (dofs = 0; dofs < 4; dofs += 3) {
                            for (k = 0; k < sizeof(src); k++) {
                                src[k] = (uint8_t)(k * 73 + w * 11 + so);
                                base[k] = (uint8_t)(k * 29 + dofs * 17 +
                                                    mode * 7);
                            }
                            for (x = 0; x < w; x++) {
                                unsigned al = (x == 0) ? 0 :
                                    (x == 1) ? 255 :
                                    (unsigned)((x * 37 + so * 11) & 255);
                                src[so + x * 4 + 3] = (uint8_t)al;
                            }
                            memcpy(exp, base, sizeof(exp));
                            for (x = 0; x < w; x++) {
                                uint32_t sv = ldl_le_p(src + so + x * 4);
                                uint32_t dv = ldl_le_p(exp + dofs + x * 4);
                                stl_le_p(exp + dofs + x * 4,
                                         ref_blend_ex(dv, sv, opacity,
                                                      src_opaque, keep_top,
                                                      premult));
                            }
                            memcpy(a_s, base, sizeof(a_s));
                            memcpy(a_v, base, sizeof(a_v));
                            nac_gal2d_blend_row_ex_scalar(
                                a_s + dofs, src + so, (uint32_t)len,
                                opacity, (uint32_t)src_opaque,
                                (uint32_t)keep_top, (uint32_t)premult);
                            nac_gal2d_blend_row_ex(
                                a_v + dofs, src + so, (uint32_t)len,
                                opacity, (uint32_t)src_opaque,
                                (uint32_t)keep_top, (uint32_t)premult);
                            assert(!memcmp(a_s, exp, sizeof(exp)));
                            assert(!memcmp(a_v, exp, sizeof(exp)));
                        }
                    }
                }
            }
        }
    }
}

/* The incremental sampler walk must match the guest's exact floor((b+x)*s/d)
 * arithmetic for all small ratios plus a deterministic sweep of larger ones. */
static void test_srcwalk_exhaustive(void)
{
    uint32_t step, span, base, x;

    for (step = 1; step <= 80; step++) {
        for (span = 1; span <= 80; span++) {
            for (base = 0; base < span; base++) {
                struct nac_gal2d_srcwalk w;
                nac_gal2d_srcwalk_init(&w, step, span);
                nac_gal2d_srcwalk_row(&w, base);
                for (x = 0; x < 32; x++) {
                    uint32_t got = nac_gal2d_srcwalk_take(&w);
                    uint32_t exp = ((uint32_t)base + x) * step / span;
                    assert(got == exp);
                }
            }
        }
    }
    for (span = 1; span <= 512; span++) {
        for (step = 1; step <= 512; step += 7) {
            for (base = 0; base < span; base += 13) {
                struct nac_gal2d_srcwalk w;
                nac_gal2d_srcwalk_init(&w, step, span);
                nac_gal2d_srcwalk_row(&w, base);
                for (x = 0; x < 64; x++) {
                    uint32_t got = nac_gal2d_srcwalk_take(&w);
                    uint32_t exp = ((uint32_t)base + x) * step / span;
                    assert(got == exp);
                }
            }
        }
    }
}

static void fill_pattern(uint8_t *dst, size_t n, unsigned seed)
{
    for (size_t k = 0; k < n; k++) {
        dst[k] = (uint8_t)(k * 37 + (k >> 3) * 11 + seed * 13);
    }
}

/* Commands 4/5, unscaled 1:1, physical and GVA sources, all modes and
 * opacities, unaligned/padded layouts. */
static void test_ext_unscaled_exec(void)
{
    NacGal2DState state = {0};
    static uint8_t expected[sizeof(output)];
    static const unsigned widths[] = { 1, 2, 3, 7, 16, 37 };
    static const unsigned heights[] = { 1, 2, 3, 5 };
    static const unsigned ops[] = { 0, 1, 2, 127, 128, 254, 255 };
    unsigned case_no = 0;
    int ci, so, kt;

    for (ci = 0; ci < 2; ci++) {
        uint32_t cmd = ci ? CMD_BLIT_BLEND_PREMULT :
                            CMD_BLIT_BLEND_OPACITY;
        for (so = 0; so < 2; so++) {
            for (kt = 0; kt < 2; kt++) {
                for (size_t oi = 0; oi < sizeof(ops) / sizeof(ops[0]); oi++) {
                    unsigned opacity = ops[oi];
                    unsigned w = widths[(case_no + oi) % 6];
                    unsigned h = heights[(case_no / 3) % 4];
                    unsigned dstride = w * 4 + ((case_no * 3) % 7);
                    unsigned sstride = w * 4 + ((case_no * 5) % 9);
                    unsigned doff = case_no % 4;
                    unsigned soff = 4080u + (case_no % 13);
                    int gva = (int)(case_no & 1u);
                    uint32_t *r = state.regs;
                    unsigned x, y;
                    unsigned seed = case_no * 7 + 1;

                    for (y = 0; y < h; y++) {
                        for (x = 0; x < w; x++) {
                            uint32_t sv =
                                (((x * 37u + y * 53u + seed) & 255u) << 24) |
                                (((x * 73u + y * 29u + seed * 3u) & 255u) << 16) |
                                (((x * 19u + y * 97u + seed * 5u) & 255u) << 8) |
                                ((x * 211u + y * 43u + seed * 11u) & 255u);
                            stl_le_p(input + soff + y * sstride + x * 4, sv);
                        }
                    }
                    fill_pattern(output, sizeof(output), seed);
                    memcpy(expected, output, sizeof(output));
                    for (y = 0; y < h; y++) {
                        for (x = 0; x < w; x++) {
                            size_t sp = soff + y * sstride + x * 4;
                            size_t dp = doff + y * dstride + x * 4;
                            uint32_t sv = ldl_le_p(input + sp);
                            uint32_t dv = ldl_le_p(expected + dp);
                            stl_le_p(expected + dp,
                                     ref_blend_ex(dv, sv, opacity, so, kt,
                                                  ci));
                        }
                    }
                    memset(state.regs, 0, sizeof(state.regs));
                    r[R_WIDTH / 4] = w;
                    r[R_HEIGHT / 4] = h;
                    r[R_DST_ADDR / 4] = doff;
                    r[R_DST_STRIDE / 4] = dstride;
                    r[R_SRC_ADDR / 4] = soff;
                    r[R_SRC_STRIDE / 4] = sstride;
                    r[R_BPP / 4] = 4u;
                    r[R_SRC_ALPHA / 4] = opacity |
                        (so ? GAL2D_ALPHA_SRC_OPAQUE : 0u) |
                        (kt ? GAL2D_ALPHA_KEEP_TOP : 0u);
                    r[R_FLAGS / 4] = gva ? GAL2D_FLAG_SRC_GVA : 0u;
                    reads = writes = fail_at = 0;
                    assert(nac_gal2d_exec(&state, cmd) == ST_OK);
                    assert(state.pixels == w * h);
                    assert(writes == 1);
                    assert(gva ? reads > 0 : reads == 0);
                    assert(!memcmp(output, expected, sizeof(output)));
                    case_no++;
                }
            }
        }
    }
    test_free(state.gva_scratch);
}

struct scale_case {
    unsigned sw, sh, orig_w, orig_h, ox, oy, w, h;
};

/* Commands 4/5 with GAL2D_FLAG_SCALED: nearest-neighbour sampling must match
 * the guest's exact srcwalk math for 1:N, N:M and clipped/damaged rects. */
static void test_ext_scaled_exec(void)
{
    static const struct scale_case cases[] = {
        { 2, 2, 4, 3, 0, 0, 4, 3 },
        { 4, 4, 16, 16, 0, 0, 16, 16 },
        { 16, 16, 4, 4, 0, 0, 4, 4 },
        { 11, 9, 13, 11, 3, 2, 9, 8 },
        { 13, 11, 13, 11, 1, 1, 10, 9 },
        { 1, 1, 7, 5, 2, 1, 4, 3 },
        { 7, 3, 5, 9, 2, 3, 2, 5 },
        { 3, 5, 9, 2, 1, 0, 7, 2 },
        { 5, 7, 2, 13, 0, 2, 2, 10 },
        { 2, 3, 2, 3, 1, 1, 1, 2 }
    };
    NacGal2DState state = {0};
    static uint8_t expected[sizeof(output)];
    static const unsigned ops[] = { 0, 1, 127, 128, 254, 255 };
    unsigned case_no = 0;
    int ci, so, kt;

    for (ci = 0; ci < 2; ci++) {
        uint32_t cmd = ci ? CMD_BLIT_BLEND_PREMULT :
                            CMD_BLIT_BLEND_OPACITY;
        for (so = 0; so < 2; so++) {
            for (kt = 0; kt < 2; kt++) {
                for (size_t c = 0; c < sizeof(cases) / sizeof(cases[0]); c++) {
                    const struct scale_case *sc = &cases[c];
                    for (size_t oi = 0; oi < sizeof(ops) / sizeof(ops[0]); oi++) {
                        unsigned opacity = ops[oi];
                        unsigned dstride = sc->w * 4 + ((case_no * 3) % 7);
                        unsigned sstride = sc->sw * 4 + ((case_no * 5) % 9);
                        unsigned doff = case_no % 4;
                        unsigned soff = 4089u - (case_no % 5);
                        int gva = (int)(case_no & 1u);
                        uint32_t *r = state.regs;
                        unsigned x, y;
                        unsigned seed = case_no * 11 + 3;

                        for (y = 0; y < sc->sh; y++) {
                            for (x = 0; x < sc->sw; x++) {
                                uint32_t sv =
                                    (((x * 31u + y * 49u + seed) & 255u) << 24) |
                                    (((x * 67u + y * 23u + seed * 3u) & 255u) << 16) |
                                    (((x * 17u + y * 89u + seed * 5u) & 255u) << 8) |
                                    ((x * 193u + y * 41u + seed * 7u) & 255u);
                                stl_le_p(input + soff + y * sstride + x * 4,
                                         sv);
                            }
                        }
                        fill_pattern(output, sizeof(output), seed);
                        memcpy(expected, output, sizeof(output));
                        for (y = 0; y < sc->h; y++) {
                            unsigned sy =
                                ((sc->oy + y) * sc->sh) / sc->orig_h;
                            for (x = 0; x < sc->w; x++) {
                                unsigned sx =
                                    ((sc->ox + x) * sc->sw) / sc->orig_w;
                                size_t sp = soff + sy * sstride + sx * 4;
                                size_t dp = doff + y * dstride + x * 4;
                                uint32_t sv = ldl_le_p(input + sp);
                                uint32_t dv = ldl_le_p(expected + dp);
                                stl_le_p(expected + dp,
                                         ref_blend_ex(dv, sv, opacity, so, kt,
                                                      ci));
                            }
                        }
                        memset(state.regs, 0, sizeof(state.regs));
                        r[R_WIDTH / 4] = sc->w;
                        r[R_HEIGHT / 4] = sc->h;
                        r[R_DST_ADDR / 4] = doff;
                        r[R_DST_STRIDE / 4] = dstride;
                        r[R_SRC_ADDR / 4] = soff;
                        r[R_SRC_STRIDE / 4] = sstride;
                        r[R_FILL_COLOR / 4] =
                            sc->sw | (sc->sh << 16);
                        r[R_BPP / 4] = 4u | (sc->orig_w << 16);
                        r[R_SRC_ALPHA / 4] = opacity |
                            (so ? GAL2D_ALPHA_SRC_OPAQUE : 0u) |
                            (kt ? GAL2D_ALPHA_KEEP_TOP : 0u) |
                            (sc->orig_h << 16);
                        r[R_FLAGS / 4] =
                            (gva ? GAL2D_FLAG_SRC_GVA : 0u) |
                            (sc->ox << 1) | (sc->oy << 16) |
                            GAL2D_FLAG_SCALED;
                        reads = writes = fail_at = 0;
                        assert(nac_gal2d_exec(&state, cmd) == ST_OK);
                        assert(state.pixels == sc->w * sc->h);
                        assert(writes == 1);
                        assert(!memcmp(output, expected, sizeof(output)));
                        case_no++;
                    }
                }
            }
        }
    }
    test_free(state.gva_scratch);
}

/* Malformed VERSION 3 commands are refused before touching guest memory,
 * and a failed GVA snapshot leaves the destination untouched. */
static void test_ext_validation(void)
{
    NacGal2DState state = {0};
    static uint8_t expected[sizeof(output)];
    uint32_t *r = state.regs;

    fill_pattern(output, sizeof(output), 9);
    memcpy(expected, output, sizeof(output));

    /* Valid baseline: unscaled straight opacity blend. */
    memset(state.regs, 0, sizeof(state.regs));
    r[R_WIDTH / 4] = 4;
    r[R_HEIGHT / 4] = 2;
    r[R_DST_ADDR / 4] = 16;
    r[R_DST_STRIDE / 4] = 32;
    r[R_SRC_ADDR / 4] = 1024;
    r[R_SRC_STRIDE / 4] = 32;
    r[R_BPP / 4] = 4;
    r[R_SRC_ALPHA / 4] = 128;

    /* Reserved parameter bits. */
    r[R_BPP / 4] = 4 | (1u << 3);
    assert(nac_gal2d_exec(&state, CMD_BLIT_BLEND_OPACITY) == ST_EPARAM);
    r[R_BPP / 4] = 4;
    r[R_SRC_ALPHA / 4] = 128 | (1u << 10);
    assert(nac_gal2d_exec(&state, CMD_BLIT_BLEND_OPACITY) == ST_EPARAM);
    r[R_SRC_ALPHA / 4] = 128;
    r[R_FLAGS / 4] = 2u;
    assert(nac_gal2d_exec(&state, CMD_BLIT_BLEND_OPACITY) == ST_EPARAM);
    r[R_FLAGS / 4] = GAL2D_FLAG_SRC_GVA;
    reads = writes = fail_at = 0;
    assert(nac_gal2d_exec(&state, CMD_BLIT_BLEND_OPACITY) == ST_OK);
    r[R_FLAGS / 4] = 0;
    memcpy(output, expected, sizeof(output));
    assert(!memcmp(output, expected, sizeof(output)));

    /* Scaled geometry validation. */
    memset(state.regs, 0, sizeof(state.regs));
    r[R_WIDTH / 4] = 2;
    r[R_HEIGHT / 4] = 2;
    r[R_DST_ADDR / 4] = 16;
    r[R_DST_STRIDE / 4] = 8;
    r[R_SRC_ADDR / 4] = 1024;
    r[R_SRC_STRIDE / 4] = 8;
    r[R_FILL_COLOR / 4] = 2 | (2u << 16);
    r[R_BPP / 4] = 4u | (4u << 16);
    r[R_SRC_ALPHA / 4] = 128u | (4u << 16);
    r[R_FLAGS / 4] = GAL2D_FLAG_SCALED;
    assert(nac_gal2d_exec(&state, CMD_BLIT_BLEND_OPACITY) == ST_OK);
    memcpy(output, expected, sizeof(output));

    r[R_FILL_COLOR / 4] = (2u << 16);          /* sw == 0 */
    assert(nac_gal2d_exec(&state, CMD_BLIT_BLEND_OPACITY) == ST_EPARAM);
    r[R_FILL_COLOR / 4] = 2 | (2u << 16);
    r[R_FLAGS / 4] = GAL2D_FLAG_SCALED | (3u << 1); /* ox=3, ox+w > orig */
    assert(nac_gal2d_exec(&state, CMD_BLIT_BLEND_OPACITY) == ST_EPARAM);
    r[R_FLAGS / 4] = GAL2D_FLAG_SCALED | (4u << 1); /* ox >= orig_w */
    assert(nac_gal2d_exec(&state, CMD_BLIT_BLEND_OPACITY) == ST_EPARAM);
    r[R_FLAGS / 4] = GAL2D_FLAG_SCALED;
    r[R_BPP / 4] = 4u;                         /* orig_w == 0 */
    assert(nac_gal2d_exec(&state, CMD_BLIT_BLEND_OPACITY) == ST_EPARAM);
    r[R_BPP / 4] = 4u | (4u << 16);
    r[R_SRC_ALPHA / 4] = 128u;                 /* orig_h == 0 */
    assert(nac_gal2d_exec(&state, CMD_BLIT_BLEND_OPACITY) == ST_EPARAM);
    r[R_SRC_ALPHA / 4] = 128u | (4u << 16);

    /* Source span out of bounds and a failing GVA snapshot must not write. */
    r[R_SRC_ADDR / 4] = 65530u;                /* near end of input */
    assert(nac_gal2d_exec(&state, CMD_BLIT_BLEND_OPACITY) == ST_EBOUNDS);
    assert(!state.pixels && !memcmp(output, expected, sizeof(output)));
    r[R_SRC_ADDR / 4] = 0;
    r[R_FLAGS / 4] = GAL2D_FLAG_SCALED | GAL2D_FLAG_SRC_GVA;
    r[R_FILL_COLOR / 4] = 4 | (300u << 16);    /* 300*16 = 4800 bytes */
    r[R_BPP / 4] = 4u | (4u << 16);
    r[R_SRC_STRIDE / 4] = 16;
    r[R_SRC_ADDR / 4] = 4089;
    reads = writes = 0;
    fail_at = 2;                               /* second source page fails */
    assert(nac_gal2d_exec(&state, CMD_BLIT_BLEND_OPACITY) == ST_EBOUNDS);
    assert(reads == 2 && writes == 0 && !state.pixels);
    assert(!memcmp(output, expected, sizeof(output)));
    fail_at = 0;

    /* Old command 3 keeps its v2 ABI: SRC_ALPHA must be 255 and no extra
     * flags are accepted. */
    memset(state.regs, 0, sizeof(state.regs));
    r[R_WIDTH / 4] = 1;
    r[R_HEIGHT / 4] = 1;
    r[R_DST_ADDR / 4] = 16;
    r[R_DST_STRIDE / 4] = 4;
    r[R_SRC_ADDR / 4] = 1024;
    r[R_SRC_STRIDE / 4] = 4;
    r[R_BPP / 4] = 4;
    r[R_SRC_ALPHA / 4] = 254;
    assert(nac_gal2d_exec(&state, CMD_BLIT_BLEND) == ST_ENOTSUP);
    r[R_SRC_ALPHA / 4] = 255;
    r[R_FLAGS / 4] = 2u;
    assert(nac_gal2d_exec(&state, CMD_BLIT_BLEND) == ST_EPARAM);
    r[R_FLAGS / 4] = 0;
    stl_le_p(input + 1024, 0x80a1b2c3u);
    {
        uint32_t want = ref_blend_ex(ldl_le_p(output + 16), 0x80a1b2c3u,
                                     255, 0, 0, 0);
        assert(nac_gal2d_exec(&state, CMD_BLIT_BLEND) == ST_OK);
        assert(state.pixels == 1);
        assert(ldl_le_p(output + 16) == want);
    }
    test_free(state.gva_scratch);
}

static volatile uint32_t bench_sink;
static double now_sec(void)
{
    return (double)clock() / (double)CLOCKS_PER_SEC;
}

static void microbench(void)
{
    const uint32_t W = 1920, H = 720, bytes = W * H * 4;
    uint8_t *src = malloc(bytes);
    uint8_t *dst = malloc(bytes);
    double t0, ts_blend = 0, tv_blend = 0, ts_fill = 0, tv_fill = 0;
    assert(src && dst);
    for (uint32_t i = 0; i < bytes; i += 4) {
        uint32_t a = ((i / 4) * 37u) & 255;
        if (((i / 4) % 17) == 0) a = 0;
        else if (((i / 4) % 29) == 0) a = 255;
        src[i] = (uint8_t)i;
        src[i + 1] = (uint8_t)(i >> 8);
        src[i + 2] = 0x5a;
        src[i + 3] = (uint8_t)a;
        dst[i] = 0x11; dst[i + 1] = 0x22;
        dst[i + 2] = 0x33; dst[i + 3] = 0xff;
    }
    /* Warm up page faults / caches. */
    nac_gal2d_blend_row_scalar(dst, src, bytes);
    nac_gal2d_blend_row(dst, src, bytes);
    nac_gal2d_fill_scalar(dst, W, H, 4, W * 4, 0x10203040);
    nac_gal2d_fill(dst, W, H, 4, W * 4, 0x50607080);

    for (int r = 0; r < 3; r++) {
        t0 = now_sec();
        nac_gal2d_blend_row_scalar(dst, src, bytes);
        ts_blend += now_sec() - t0;
        t0 = now_sec();
        nac_gal2d_blend_row(dst, src, bytes);
        tv_blend += now_sec() - t0;
    }
    for (int r = 0; r < 10; r++) {
        t0 = now_sec();
        nac_gal2d_fill_scalar(dst, W, H, 4, W * 4, 0x10203040);
        ts_fill += now_sec() - t0;
        t0 = now_sec();
        nac_gal2d_fill(dst, W, H, 4, W * 4, 0x50607080);
        tv_fill += now_sec() - t0;
    }
    ts_blend /= 3; tv_blend /= 3; ts_fill /= 10; tv_fill /= 10;
    bench_sink = dst[0] + dst[bytes - 1];
    printf("GAL2D 1920x720 microbench: "
           "blend scalar %.1f MB/s (%.2f ms), simd %.1f MB/s (%.2f ms); "
           "fill scalar %.1f MB/s (%.2f ms), simd %.1f MB/s (%.2f ms)\n",
           (bytes / 1e6) / ts_blend, ts_blend * 1e3,
           (bytes / 1e6) / tv_blend, tv_blend * 1e3,
           (bytes / 1e6) / ts_fill, ts_fill * 1e3,
           (bytes / 1e6) / tv_fill, tv_fill * 1e3);
    fflush(stdout);
    free(src);
    free(dst);
}

int main(void)
{
    NacGal2DState state = {0};
    uint32_t *r = state.regs;
    uint8_t expected[sizeof(output)];

    test_blend_exhaustive();
    test_fill_exhaustive();

    /* Exhaust every channel pair and intermediate alpha, varying lanes. */
    for (unsigned a = 1; a < 255; a++) {
        for (unsigned i = 0; i < 65536; i++) {
            uint32_t s = (a<<24) | ((i & 255)*0x10101 ^ 0x55aa00);
            uint32_t d = (i>>8)*0x10101 ^ 0x8833ff;
            assert(nac_gal2d_blend_px(d,s) == reference(d,s));
        }
    }
    r[R_WIDTH/4] = 37;
    r[R_HEIGHT/4] = 3;
    r[R_DST_ADDR/4] = 1;
    r[R_DST_STRIDE/4] = 153;
    r[R_FILL_COLOR/4] = 0x1234abcd;
    for (unsigned n = 1; n <= 4; n++) {
        r[R_BPP/4] = n;
        memset(output, 0x53, sizeof(output));
        memcpy(expected, output, sizeof(output));
        for (int y = 0; y < 3; y++)
            for (unsigned j = 0; j < 37*n; j++)
                expected[1+y*153+j] = r[R_FILL_COLOR/4] >> (8*(j%n));
        assert(nac_gal2d_exec(&state, CMD_FILL) == ST_OK);
        assert(!memcmp(expected, output, sizeof(output)));
    }

    /* Unaligned, padded rows share pages and cross both boundaries. */
    r[R_SRC_ADDR/4] = 4089;
    r[R_SRC_STRIDE/4] = 160;
    r[R_DST_STRIDE/4] = 156;
    r[R_HEIGHT/4] = 32;
    r[R_SRC_ALPHA/4] = 255;
    for (int y = 0; y < 32; y++) {
        for (int x = 0; x < 37; x++) {
            unsigned a = x < 9 ? 0 : x < 21 || x == 36 ? 255 : x*y % 256;
            stl_le_p(input+4089+y*160+x*4, (a<<24) | (x*9113+y));
        }
    }
    for (int cmd = CMD_BLIT_COPY; cmd <= CMD_BLIT_BLEND; cmd++) {
        memset(output, 0x35, sizeof(output));
        memcpy(expected, output, sizeof(output));
        r[R_FLAGS/4] = GAL2D_FLAG_SRC_GVA;
        reads = writes = 0;
        fail_at = 3;
        assert(nac_gal2d_exec(&state, cmd) == ST_EBOUNDS);
        assert(reads == 3 && !writes && !state.pixels);
        assert(!memcmp(output, expected, sizeof(output)));
        /* A failed GVA read allocates scratch once, never frees it. */
        assert(alloc_calls == 1 && free_calls == 0);
        assert(state.gva_scratch && state.gva_scratch_cap >= 8192);
        for (int y = 0; y < 32; y++) {
            for (int x = 0; x < 37; x++) {
                uint8_t *p = expected+1+y*156+x*4;
                uint32_t s = ldl_le_p(input+4089+y*160+x*4);
                stl_le_p(p, cmd == CMD_BLIT_COPY ? s : reference(ldl_le_p(p),s));
            }
        }
        for (int gva = 1; gva >= 0; gva--) {
            r[R_FLAGS/4] = gva;
            memset(output, 0x35, sizeof(output));
            reads = writes = fail_at = 0;
            assert(nac_gal2d_exec(&state, cmd) == ST_OK);
            assert(reads == 3*gva && writes == 1 && state.pixels == 32*37);
            assert(!memcmp(output, expected, sizeof(output)));
            /* Reusable scratch: no fresh allocation/free per blit. */
            assert(alloc_calls == 1 && free_calls == 0);
        }
    }

    /* Growing the reusable scratch keeps its capacity and frees old buffer. */
    {
        uint8_t *before = state.gva_scratch;
        uint32_t before_cap = state.gva_scratch_cap;
        r[R_CMD/4] = 0;
        r[R_WIDTH/4] = 1000;
        r[R_HEIGHT/4] = 3;
        r[R_BPP/4] = 4;
        r[R_DST_ADDR/4] = 0;
        r[R_DST_STRIDE/4] = 4000;
        r[R_SRC_ADDR/4] = 0;
        r[R_SRC_STRIDE/4] = 4000;
        r[R_FLAGS/4] = GAL2D_FLAG_SRC_GVA;
        memset(input, 0x24, 12000);
        memset(output, 0x77, sizeof(output));
        reads = writes = fail_at = 0;
        assert(nac_gal2d_exec(&state, CMD_BLIT_COPY) == ST_OK);
        assert(state.pixels == 3000);
        assert(reads == 3 && writes == 1);
        assert(state.gva_scratch_cap >= 12000);
        assert(state.gva_scratch_cap > before_cap);
        assert(alloc_calls == 2 && free_calls == 1);
        assert(state.gva_scratch != before);
        assert(!memcmp(output, input, 12000));
        /* Next blit of the same size reuses the grown buffer. */
        reads = writes = fail_at = 0;
        assert(nac_gal2d_exec(&state, CMD_BLIT_COPY) == ST_OK);
        assert(alloc_calls == 2 && free_calls == 1);
        assert(state.gva_scratch != before);
    }

    reads = 0;
    assert(!nac_gal2d_gva_check(UINT32_MAX, 2));
    assert(!nac_gal2d_gva_check(0, NAC_GAL2D_GVA_LIMIT+1));
    assert(nac_gal2d_gva_check(0, 4096));
    assert(!reads);
    microbench();
    test_free(state.gva_scratch);
    state.gva_scratch = NULL;
    state.gva_scratch_cap = 0;
    assert(free_calls == 2);

    test_blend_ext_exhaustive();
    test_srcwalk_exhaustive();
    test_ext_unscaled_exec();
    test_ext_scaled_exec();
    test_ext_validation();
    return 0;
}
"""


class Gal2DHostTest(unittest.TestCase):
    def test_kernels(self):
        hunk = PATCH.read_text().split("+++ b/hw/misc/nac-gal2d.c\n")[1]
        lines = hunk.split("diff --git", 1)[0].splitlines()
        self.assertEqual(lines[0], f"@@ -0,0 +1,{len(lines)-1} @@")
        src = "\n".join(line[1:] for line in lines[1:])
        defines = src[src.index("#define R_MAGIC"):src.index("struct NacGal2DState")]
        kernels = src[src.index("static bool nac_gal2d_gva_read"):
                      src.index("static uint64_t nac_gal2d_read")]
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "gal2d"
            subprocess.run(["cc", "-std=c11", "-O2", "-fno-tree-vectorize",
                            "-Wall", "-Werror",
                            "-x", "c", "-", "-o", str(exe)], check=True,
                           input=HOST + defines + kernels + CHECKS, text=True)
            subprocess.run([str(exe)], check=True)


if __name__ == "__main__":
    unittest.main()
