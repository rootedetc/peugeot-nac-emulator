"""Run the real guest producer and patched QEMU consumer against offline RAM."""
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / "tools/patches/qemu-11.1.4-nac-gal2d.patch"
GUEST = ROOT / "emulator-rt/guest-src/nac_gal_soft2d.c"

HOST = r"""
#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#define NAC_GAL2D_HOST_TEST
#define MiB (1u << 20)
#define g_try_malloc malloc
#define g_free free
typedef uint64_t hwaddr;
typedef struct {
    uint32_t regs[16], status, pixels;
    uint8_t *gva_scratch;
    uint32_t gva_scratch_cap;
} NacGal2DState;
#define NAC_GAL2D(p) ((NacGal2DState *)(p))
static uint8_t ram[32768];
static int current_cpu = 1, maps, bells, singles, completions;
static uint32_t fault, window[16];
static NacGal2DState device;
static uint32_t ldl_le_p(const uint8_t *p) {
    uint32_t v; memcpy(&v, p, 4); return v;
}
static void stl_le_p(uint8_t *p, uint32_t v) { memcpy(p, &v, 4); }
static int cpu_memory_rw_debug(int cpu, hwaddr va, uint8_t *p, uint32_t n, bool wr) {
    assert(cpu && !wr && n && va / 4096 == (va+n-1) / 4096);
    if (va == fault || va+n > sizeof(ram)) return -1;
    memcpy(p, ram+va, n);
    return 0;
}
static void *nac_gal2d_map(hwaddr addr, hwaddr len, bool wr) {
    if (addr+len > sizeof(ram)) return NULL;
    maps++;
    return ram+addr;
}
static void nac_gal2d_unmap(void *p, hwaddr n, bool wr) { assert(maps-- > 0); }
static void submit(uint32_t off);
"""

CHECKS = r"""
#define BASE 4092u
_Static_assert(sizeof(g_ring) == 8 + BATCH_SLOTS * BATCH_WORDS * 4, "wire size");
volatile unsigned *nac_gal2d_host_window(unsigned addr) { return window; }
static void submit(uint32_t off) {
    uint32_t value = window[off/4];
    if (off == R_BATCH) {
        assert(value == (uint32_t)(uintptr_t)&g_ring);
        memcpy(ram+BASE, &g_ring, sizeof(g_ring));
        value = BASE;
        bells++;
    } else {
        singles++;
        memcpy(device.regs, window, sizeof(window));
    }
    nac_gal2d_write(&device, off, value, 4);
    window[R_STATUS/4] = nac_gal2d_read(&device, R_STATUS, 4);
    window[R_PIXELS/4] = device.pixels;
    assert(!maps);
}
static void run(int n) {
    struct gcsRECT rects[17];
    for (int i=0; i<n; i++) rects[i] = (struct gcsRECT){i,0,i+1,1};
    bells = singles = completions = 0;
    memset(ram+512, 0, 68);
    gco2D_Blit(0,n,rects,0,0,0);
    assert(!memcmp(ram+128,ram+512,n*4));
    assert(completions == bells + singles && g_ring.count == 0);
}
static void reject(uint32_t va) {
    memcpy(ram+BASE, &g_ring, sizeof(g_ring));
    nac_gal2d_write(&device,R_BATCH,va,4);
    assert(device.status && !device.pixels && !maps);
    assert(ldl_le_p(ram+512) == 0x12345678);
}
int main(void) {
    struct shim_surf src = {.logical=ram+128,.physical=128,.w=17,.h=1,
        .stride=68,.format=GAL_FMT_A8R8G8B8,.bpp=32};
    struct shim_surf dst = src;
    dst.logical=ram+512; dst.physical=512;
    g_2d.source=&src; g_2d.target=&dst;
    memset(ram+128, 0xad, 68);
    window[R_MAGIC/4]=GAL2D_MAGIC;
    window[R_VERSION/4]=2;
    setenv("NAC_GAL2D_MMIO","1000",1);
    setenv("NAC_GAL2D_BATCH","1",1);
    run(3); assert(!bells && singles==3); /* v2 without BAT1 */
    window[R_BATCH/4]=nac_gal2d_read(&device,R_BATCH,4);
    g_gal2d_state=-1;
    run(15); assert(bells==1 && !singles && g_ring.head==15);
    run(3); assert(bells==1 && !singles && g_ring.head==2 && device.pixels==3);
    run(16); assert(bells==1 && !singles && g_ring.head==2);
    run(17); assert(!bells && singles==17);
    run(1); assert(!bells && singles==1);
    fault=4096; /* second page of queue fails, retry legacy commands */
    run(3); assert(bells==1 && singles==3 && g_ring.head==2);
    /* A rejected batch must never blend the first rectangle twice. */
    g_2d.alpha_enable=1;
    stl_le_p(ram+128,0x80ff0000);
    stl_le_p(ram+512,0xff000000);
    struct gcsRECT pair[]={{0,0,1,1},{1,0,2,1}};
    gco2D_Blit(0,2,pair,0,0,0);
    assert(bells==2 && singles==5 && ldl_le_p(ram+512)==0xff800000);
    g_2d.alpha_enable=0;
    fault=0;
    setenv("NAC_GAL2D_BATCH","0",1);
    g_gal2d_state=-1;
    run(2); assert(!bells && singles==2);

    stl_le_p(ram+512,0x12345678);
    g_ring.head=15; g_ring.count=2;
    g_ring.slots[15]=(struct gal2d_desc){CMD_FILL,1,1,512,4,0,0,0xffabcdef,255,4,0};
    struct gal2d_desc *last=&g_ring.slots[0];
    *last=(struct gal2d_desc){CMD_BLIT_BLEND,1,1,516,4,8192,4,0,255,4,1};
    fault=8192; reject(BASE); fault=0;
    stl_le_p(ram+8192,0x80ff0000);
    stl_le_p(ram+516,0xff000000);
    nac_gal2d_write(&device,R_BATCH,BASE,4);
    assert(!device.status && device.pixels==2 && !maps);
    assert(ldl_le_p(ram+516)==0xff800000);
    stl_le_p(ram+512,0x12345678);
    last->dst=sizeof(ram)-1; reject(BASE);
    last->dst=UINT32_MAX; reject(BASE);
    last->dst=516; last->flags=2; reject(BASE);
    last->flags=0; last->w=0; reject(BASE);
    last->w=1; last->cmd=99; reject(BASE);
    last->cmd=CMD_BLIT_COPY; last->src=512;
    reject(BASE+1); reject(UINT32_MAX-3);
    g_ring.count=0; reject(BASE);
    g_ring.count=17; reject(BASE);
    g_ring.count=2; g_ring.head=16; reject(BASE);
    g_ring.head=15;
    memcpy(ram+BASE,&g_ring,sizeof(g_ring));
    nac_gal2d_write(&device,R_BATCH,BASE,4);
    assert(!device.status && device.pixels==2 && !maps);
    assert(ldl_le_p(ram+516)==0xffabcdef); /* ordered fill -> copy */

    /*
     * Two GVA snapshots in one batch share the device scratch.  The first
     * is small (forces an initial 4 KiB allocation), the second grows the
     * buffer to 8 KiB (the first staged snapshot must be copied, not lost),
     * and the first op overwrites the second op's GVA source in RAM after
     * both snapshots are taken: painting must use the submit-time snapshot.
     */
    {
        uint8_t exp0[2048], exp1[6000];
        for (unsigned i = 0; i < sizeof(exp0); i++)
            exp0[i] = (uint8_t)(i * 13 + 5);
        for (unsigned i = 0; i < sizeof(exp1); i++)
            exp1[i] = (uint8_t)(i * 31 + 7);
        memcpy(ram + 1024, exp0, sizeof(exp0));
        memcpy(ram + 8192, exp1, sizeof(exp1));
        memset(ram + 16384, 0xee, sizeof(exp1));
        g_ring.head = 0;
        g_ring.count = 2;
        g_ring.slots[0] = (struct gal2d_desc){
            CMD_BLIT_COPY, 512, 1, 8192, 2048, 1024, 2048,
            0, 255, 4, GAL2D_FLAG_SRC_GVA };
        g_ring.slots[1] = (struct gal2d_desc){
            CMD_BLIT_COPY, 1500, 1, 16384, 6000, 8192, 6000,
            0, 255, 4, GAL2D_FLAG_SRC_GVA };
        memcpy(ram + BASE, &g_ring, sizeof(g_ring));
        nac_gal2d_write(&device, R_BATCH, BASE, 4);
        assert(!device.status && device.pixels == 512 + 1500 && !maps);
        assert(device.gva_scratch && device.gva_scratch_cap >= 8048);
        assert(!memcmp(ram + 8192, exp0, sizeof(exp0)));
        assert(!memcmp(ram + 16384, exp1, sizeof(exp1)));
        /* Same batch again reuses the grown scratch buffer. */
        memcpy(ram + 1024, exp0, sizeof(exp0));
        memcpy(ram + 8192, exp1, sizeof(exp1));
        memset(ram + 16384, 0xee, sizeof(exp1));
        memcpy(ram + BASE, &g_ring, sizeof(g_ring));
        uint32_t cap = device.gva_scratch_cap;
        uint8_t *ptr = device.gva_scratch;
        nac_gal2d_write(&device, R_BATCH, BASE, 4);
        assert(!device.status && device.pixels == 512 + 1500 && !maps);
        assert(device.gva_scratch == ptr && device.gva_scratch_cap == cap);
        assert(!memcmp(ram + 8192, exp0, sizeof(exp0)));
        assert(!memcmp(ram + 16384, exp1, sizeof(exp1)));
    }
    return 0;
}
"""


class BatchTest(unittest.TestCase):
    def test_guest_device(self):
        hunk = PATCH.read_text().split("+++ b/hw/misc/nac-gal2d.c\n")[1]
        src = "\n".join(line[1:] for line in hunk.split("diff --git")[0].splitlines()[1:])
        device = (src[src.index("#define NAC_GAL2D_MAGIC"):src.index("struct NacGal2DState")]
                  + src[src.index("static void nac_gal2d_set_status"):src.index("/* Map one run")]
                  + src[src.index("static bool nac_gal2d_gva_read"):src.index("static const MemoryRegionOps")])
        # Trap only the volatile trigger stores and count completion loads.
        guest = GUEST.read_text()
        for reg in ("CMD", "BATCH"):
            store = next(line for line in guest.splitlines()
                         if "==" not in line and line.strip().startswith(f"g_gal2d[GAL2D_R_{reg} / 4]"))
            guest = guest.replace(store, store + f"\n    submit(R_{reg});")
        guest = guest.replace("status = g_gal2d[GAL2D_R_STATUS / 4];",
                              "completions++; status = g_gal2d[GAL2D_R_STATUS / 4];")
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / "batch"
            subprocess.run(["cc", "-std=gnu11", "-O2", "-Wall", "-Werror",
                            "-x", "c", "-", "-o", str(exe)], check=True,
                           input=HOST + device + guest + CHECKS, text=True)
            subprocess.run([str(exe)], check=True)


if __name__ == "__main__":
    unittest.main()
