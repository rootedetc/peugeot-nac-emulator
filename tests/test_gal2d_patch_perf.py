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
    assert(cpu && !wr && n && va + n <= sizeof(input));
    assert(va / 4096 == (va + n - 1) / 4096);
    assert(va / 4096 == (unsigned)reads);
    if (++reads == fail_at) return -1;
    memcpy(p, input + va, n);
    return 0;
}
static void *nac_gal2d_map(hwaddr addr, hwaddr len, bool wr)
{
    assert(addr + len <= sizeof(output));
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
