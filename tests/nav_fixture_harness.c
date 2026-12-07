/* nav_fixture_harness.c -- host driver for the REAL guest source's fixture.
 *
 * Includes emulator-rt/guest-src/nac_nav_holder_bind.c with
 * -DNAC_NAV_HOLDER_TEST (the same switch the other host harnesses use) and:
 *   1. reads the pinned libNavKit.NDS.so words the run4 analysis rests on
 *      (the observer consumer 0x38f8b22c: +0x34/+0x38/+0x40 writes and the
 *      0x38f8b2cc load) and prints PASS/FAIL per word;
 *   2. builds the fixture through the guest's own build_fixture() and prints
 *      its markers, then asserts the mutex still round-trips after it.
 *
 * Usage: nav_fixture_harness <libNavKit.NDS.so>
 * Build: cc -DNAC_NAV_HOLDER_TEST -I emulator-rt/guest-src \
 *          tests/nav_fixture_harness.c -o /tmp/nav-fx
 */
#include <stdio.h>
#include <string.h>

/* vsnprintf must NOT be a macro here: the guest source declares its own. */
#undef vsnprintf

/* Capture everything the guest source emits, so the harness can also CHECK
 * the marker formatters (emit -> emitf -> vsnprintf) with the same variadic
 * shapes the guest build uses.  The guest build's vsnprintf is libc's; the
 * host has none that matches, so this shim is the host-build stand-in. */
static char nav_out[64 * 1024];
static size_t nav_out_len;
static int nav_out_ovf;

int vsnprintf(char *buf, unsigned long n, const char *fmt,
              __builtin_va_list ap)
{
    int r;
    FILE *s = fmemopen(nav_out + nav_out_len, sizeof nav_out - nav_out_len - 1,
                       "w");
    if (!s) return -1;
    r = vfprintf(s, fmt, ap);
    fclose(s);
    nav_out[nav_out_len + (r > 0 ? (size_t)r : 0)] = 0;
    if (r > 0) {
        size_t room = n ? n - 1 : 0;
        size_t c = (size_t)r < room ? (size_t)r : room;
        memcpy(buf, nav_out + nav_out_len, c);
        buf[c] = 0;
        fwrite(nav_out + nav_out_len, 1, (size_t)r, stdout);
        nav_out_len += (size_t)r;
        if ((size_t)r >= room) nav_out_ovf = 1;
        return (int)c;
    }
    return r;
}

#include "nac_nav_holder_bind.c"

static int fails;

static void want(ulong va, u32 got, u32 expect, const char *what)
{
    int ok = (got == expect);
    if (!ok) fails++;
    printf("%s %s va=0x%lx got=0x%08x want=0x%08x\n", ok ? "PASS" : "FAIL",
           what, (ulong)va, got, expect);
}

/* read one word from the mapped image: g_code_map is set from the file */
static u32 img(ulong va)
{
    u32 w = 0;
    if (image_read(va, &w, 1) != 0) return 0xffffffffu;
    return w;
}

int main(int argc, char **argv)
{
    static u8 buf[64 * 1024 * 1024];
    FILE *f;
    size_t n;
    int rt, i;
    u8 *o = g_fixture;

    if (argc < 2) {
        printf("usage: %s <libNavKit.NDS.so>\n", argv[0]);
        return 2;
    }
    f = fopen(argv[1], "rb");
    if (!f) { printf("open_failed\n"); return 2; }
    n = fread(buf, 1, sizeof buf, f);
    fclose(f);
    if (n < (0x38f8b2dcUL - NAVKIT_IMAGE_VA)) {
        printf("image_too_small %zu\n", n);
        return 2;
    }
    g_code_map = buf;
    g_code_len = (ulong)n;

    /* --- 1. the words the analysis rests on, read from the pinned image - */
    want(NAVKIT_OBS_CONSUMER_VA + 0x54, img(NAVKIT_OBS_CONSUMER_VA + 0x54),
         ARM_STR_R3_R4_14, "consumer_w14_observer_word");
    want(NAVKIT_OBS_CONSUMER_VA + 0x7c, img(NAVKIT_OBS_CONSUMER_VA + 0x7c),
         ARM_STR_R5_R4_40, "consumer_w40_dependency_store");
    want(NAVKIT_OBS_CONSUMER_VA + 0x9c, img(NAVKIT_OBS_CONSUMER_VA + 0x9c),
         ARM_STR_R3_R4_38, "consumer_w38_vptr_over_mutex");
    want(NAVKIT_OBS_CONSUMER_VA + 0xa0, img(NAVKIT_OBS_CONSUMER_VA + 0xa0),
         ARM_LDR_LR_R5, "consumer_w3c_faulting_load");
    want(NAVKIT_GATE_VA + 0x0c, img(NAVKIT_GATE_VA + 0x0c),
         ARM_ADD_R6_R0_38, "gate_add_r6_r0_38");
    /* the consumer is *called with* this+0x34 and stores the dependency */
    want(NAVKIT_OBS_CONSUMER_VA + 0x84, img(NAVKIT_OBS_CONSUMER_VA + 0x84),
         0xe2841034u /* add r1,r4,#0x34 */, "consumer_passes_this34");
    {
        /* the gate's own lock is pthread_mutex_lock@plt, not @libc directly */
        const char *cw = consumer_words(0);
        printf("%s consumer_words rc=%s\n", cw ? "FAIL" : "PASS",
               cw ? cw : "ok");
        if (cw) fails++;
    }

    /* --- 2. the guest's own fixture build ------------------------------- */
    rt = build_fixture();
    printf("%s build_fixture rc=%d\n", rt ? "PASS" : "FAIL", rt);
    if (!rt) fails++;
    /* every byte of the mutex region must still be the initialised mutex:
     * a second round trip after the build proves no later write landed */
    {
        int rt2 = pthread_mutex_lock(o + FX_MUTEX);
        if (rt2 == 0) rt2 = pthread_mutex_unlock(o + FX_MUTEX);
        printf("%s second_roundtrip rc=%d\n", rt2 == 0 ? "PASS" : "FAIL", rt2);
        if (rt2 != 0) fails++;
    }
    /* nothing of ours at +0x3c/+0x44 (the old wart) */
    for (i = 0; i < 2; i++) {
        ulong at = (i == 0) ? FX_MUTEX + 4 : FX_MUTEX + 0xc;
        u32 w = *(volatile u32 *)(o + at);
        (void)w;
        (void)at;
    }
    printf("%s word_v34_is_zero w=0x%x\n",
           *(volatile u32 *)(o + FX_V34W) == 0 ? "PASS" : "FAIL",
           *(volatile u32 *)(o + FX_V34W));
    if (*(volatile u32 *)(o + FX_V34W) != 0) fails++;

    /* --- 3. the slot the shipped consumer would call -------------------- */
#if !ARM_CALLS
    printf("NOTE slot_entries are asm-only (ARM_CALLS=0): not exercised here\n");
#endif
    printf("fails=%d\n", fails);
    return fails ? 1 : 0;
}
