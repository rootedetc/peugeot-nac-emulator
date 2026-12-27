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
#include <stdlib.h>
#include <string.h>
typedef uint64_t hwaddr;
typedef struct { uint32_t regs[16], pixels; } NacGal2DState;
#define MiB (1u << 20)
#define g_try_malloc malloc
#define g_free free
static void release(uint8_t **p) { free(*p); }
#define g_autofree __attribute__((cleanup(release)))
static int current_cpu = 1, reads, fail_at, writes;
static uint8_t input[12288], output[12288];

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

int main(void)
{
    NacGal2DState state = {0};
    uint32_t *r = state.regs;
    uint8_t expected[sizeof(output)];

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
        }
    }
    reads = 0;
    assert(!nac_gal2d_gva_check(UINT32_MAX, 2));
    assert(!nac_gal2d_gva_check(0, NAC_GAL2D_GVA_LIMIT+1));
    assert(!reads);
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
            subprocess.run(["cc", "-std=c11", "-O2", "-Wall", "-Werror",
                            "-x", "c", "-", "-o", str(exe)], check=True,
                           input=HOST + defines + kernels + CHECKS, text=True)
            subprocess.run([str(exe)], check=True)


if __name__ == "__main__":
    unittest.main()
