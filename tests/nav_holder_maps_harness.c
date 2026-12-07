/* Host-side regression harness for the guest maps reader (nav holder shim).
 *
 * Why: the 2026-12-06 nav-holder run 1 loaded the resolver but a single
 * read(fd, 64 KiB) only returned the first 4 KiB procfs page (58 lines); the
 * libNavKit.NDS.so mapping was beyond it, so the run was no-claim for the
 * binding, not for the REA chain. This harness includes the real guest source
 * (NAC_NAV_HOLDER_TEST swaps /proc/self/maps for a fixture path) and proves
 * the reader crosses page boundaries and that the load bias is recovered.
 *
 * Build/run (tests/test_nav_holder_run.py does this automatically):
 *   cc -DNAC_NAV_HOLDER_TEST -I emulator-rt/guest-src \
 *      tests/nav_holder_maps_harness.c -o /tmp/nav-holder-maps
 *   /tmp/nav-holder-maps <fixture.maps>
 *
 * Expected fixture: >4096 bytes of ordinary mappings, then
 *   <start>-<end> r-xp 00000000 .. /usr/lib/navkit/libNavKit.NDS.so
 * and the program prints bias=0x<start - 0x37970000>.
 */
extern int printf(const char *, ...);

#include "nac_nav_holder_bind.c"

int main(int argc, char **argv)
{
    ulong bias = 0;
    if (argc > 1) g_maps_path = argv[1];
    if (load_maps() != 0) {
        printf("read_failed\n");
        return 2;
    }
    printf("lines=%d bytes=%lu\n", g_nmaps, (unsigned long)g_map_bytes);
    if (!navkit_bias(&bias)) {
        printf("nav=0\n");
        return 3;
    }
    printf("bias=0x%lx\n", (unsigned long)bias);
    printf("addr bias=0x10000000 image=0x%lx get=0x%lx set=0x%lx "
           "holder=0x%lx vtable=0x%lx\n",
           (unsigned long)(0x10000000UL + NAVKIT_IMAGE_VA),
           (unsigned long)(0x10000000UL + NAVKIT_GET_VA),
           (unsigned long)(0x10000000UL + NAVKIT_SET_VA),
           (unsigned long)(0x10000000UL + NAVKIT_HOLDER_VA),
           (unsigned long)(0x10000000UL + NAVKIT_HOLDER_VTABLE_VA));
    /* the fixture shape the shim promises (notes/re/confstore-abi §6 Part 2) */
    printf("fixture size=0x%x mutex_off=0x%x mutex_end=0x%x v34=0x%x "
           "v3c=0x%x v44=0x%x\n", (unsigned)FX_SIZE, (unsigned)FX_MUTEX,
           (unsigned)FX_MUTEX_END, (unsigned)FX_V34W, (unsigned)FX_V3CW,
           (unsigned)FX_V44W);
    return 0;
}
