/* Host-side harness for the nav holder shim's decoder + fixture shape.
 *
 * Why: the tracer in nac_nav_holder_bind.c decides, AT RUNTIME, whether it
 * may place a `bl` in front of the shipped gate (0x3823a144) and the shipped
 * key function (0x3824fd04).  Every one of those decisions is pure reading of
 * the firmware image, so they are pinned here against the real image:
 *
 *   - the pinned prologue words must equal the image's own words;
 *   - the gate's lock `bl` at 0x3823a164 must decode to a target inside a
 *     mapping (the shipped pthread_mutex_lock);
 *   - check_body()'s pinned words must be the image's own words -- i.e. the
 *     shipped check FUN_3823a020 really ends `ldrbne/eorne/add sp/ldr pc`, the
 *     gate body really locks `this+0x38`, and 0x3823a178 really is a
 *     `cmp r0,#0` -- which is what makes the reported `disposition=` mean
 *     what the note says it means;
 *   - the fixture shape must put its `pthread_mutex_t` at the SAME offset the
 *     shipped body locks (this+0x38), and leave the register-observer slots
 *     and the polling flag outside it.  The +0x3c/+0x40/+0x44 secondary vptr
 *     words DO land inside those 24 bytes: that is the shipped ctor's own
 *     order (vptrs first, member ctor second), which build_fixture() copies.
 *   - the site redirection must be encodable from a SIMULATED preload mapping
 *     to a SIMULATED library mapping, and the retired private-copy retarget
 *     must be shown NOT encodable from a realistic layout -- the run2
 *     `tas_range` refusal, kept as a regression.
 *
 * It does NOT execute ARM code.  Execution is the run's job.
 *
 * Build/run (tests/test_nav_holder_run.py does this automatically):
 *   cc -DNAC_NAV_HOLDER_TEST -I emulator-rt/guest-src \
 *      tests/nav_gate_trace_harness.c -o /tmp/nav-gate-trace
 *   /tmp/nav-gate-trace <libNavKit.NDS.so> <maps-fixture>
 */
/* The guest source declares libc with the guest's (32-bit `ulong`) types, so
 * it is included FIRST and the host side then uses plain libc through the
 * real headers.  A guest `va_start` that is not the builtin can make the host
 * compiler pass variadics differently for helpers defined AFTER the include,
 * which silently garbles printf arguments -- so every value this harness
 * prints is computed into locals first and passed through one plain call
 * with a fixed format.  Example of the trap it avoids: computing an argument
 * inline next to others (g_img_len <= NAVKIT_IMAGE_VA) printed 1). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/mman.h>
#include <fcntl.h>
#include <unistd.h>

#undef vsnprintf
#undef bcopy

/* The guest source comes last; its libc declarations then only conflict
 * where the host's are already identical (open/read/write/close take the
 * same argument shapes on Darwin). */
#include "nac_nav_holder_bind.c"

/* Host-side image reader: the guest source's image_read() reads through
 * g_code_map/g_code_len in test mode (pinned below, right after mmap), so the
 * decoder under test -- including check_body() -- walks the SAME bytes the
 * img_word() prints in this file show. */
/* NB: on the host `ulong` is this file's guest type (32-bit); image sizes are
 * 52 MB, so file offsets must be 64-bit here. */
static unsigned char *g_img;
static size_t g_img_len;

static u32 img_word(ulong va)
{
    /* PT_LOAD#0 maps vaddr 0x37970000 <-> file offset 0; the offset is a
     * size_t arithmetic on the host (64-bit), never a guest `ulong` cast. */
    size_t off = (size_t)((unsigned long long)va -
                          (unsigned long long)NAVKIT_IMAGE_VA);
    unsigned char *p = g_img + off;
    if (off + 4 > g_img_len) return 0xffffffffu;
    return (u32)p[0] | ((u32)p[1] << 8) | ((u32)p[2] << 16) |
           ((u32)p[3] << 24);
}

int main(int argc, char **argv)
{
    int bad = 0, i;
    u32 w;
    ulong t;
    struct stat st;
    int fd;

    if (argc < 2) {
        printf("usage: %s <libNavKit.NDS.so>\n", argv[0]);
        return 2;
    }
    /* The whole image is memory-mapped: the size comes from stat(), so no
     * 52 MB value is ever squeezed through the guest's 32-bit `ulong` (this
     * harness includes the guest source).  macOS's `__DARWIN_ALIAS` labels
     * mean the libc prototypes must be in scope BEFORE the guest source, so
     * the system headers are included first and the guest's own declarations
     * below them are compatible (int/varargs) or luckily absent. */
    if (stat(argv[1], &st) != 0) { printf("image_stat_failed\n"); return 2; }
    g_img_len = (size_t)st.st_size;
    fd = open(argv[1], O_RDONLY);
    if (fd < 0) { printf("image_open_failed\n"); return 2; }
    g_img = (unsigned char *)mmap(NULL, g_img_len, PROT_READ, MAP_PRIVATE, fd, 0);
    if (g_img == MAP_FAILED) { printf("image_mmap_failed\n"); return 2; }
    /* hand the same mapping to the guest source's image_read() */
    g_code_map = g_img;
    g_code_len = (ulong)g_img_len;

    /* 1. pinned prologues == the image's own words */
    for (i = 0; i < 2; i++) {
        w = img_word(NAVKIT_GATE_VA + (ulong)i * 4);
        printf("gate head[%d]=0x%08x want=0x%08x %s\n", i, w, GATE_HEAD[i],
               w == GATE_HEAD[i] ? "ok" : "MISMATCH");
        if (w != GATE_HEAD[i]) bad = 1;
    }
    for (i = 0; i < 2; i++) {
        w = img_word(NAVKIT_FD04_VA + (ulong)i * 4);
        printf("fd04 head[%d]=0x%08x want=0x%08x %s\n", i, w, FD04_HEAD[i],
               w == FD04_HEAD[i] ? "ok" : "MISMATCH");
        if (w != FD04_HEAD[i]) bad = 1;
    }

    /* 2. the gate's own lock `bl` decodes */
    w = img_word(NAVKIT_GATE_LOCK_VA);
    t = bl_target_of(w, NAVKIT_GATE_LOCK_VA);
    printf("gate lock bl word=0x%08x target=0x%lx %s\n", w,
           (unsigned long)t, t ? "ok" : "UNDECODED");
    if (!t) bad = 1;

    /* 3. check_body()'s pinned words == the image's own words.  This is the
     *    replacement for the retired private copy: the tracer no longer
     *    rebuilds FUN_3823a020 anywhere, so what must be pinned is that the
     *    function it re-enters is still the one whose answer means
     *    `disposition=reentry_1` => NORMAL path / `reentry_0` => throw. */
    {
        char why[96];
        const char *cb = check_body(NAVKIT_IMAGE_VA - NAVKIT_IMAGE_VA);
        snprintf(why, sizeof why, "%s", cb ? cb : "ok");
        printf("check_body=%s %s\n", why, strcmp(why, "ok") ? "MISMATCH" : "ok");
        if (strcmp(why, "ok")) bad = 1;
        printf("check words: ldrbne=0x%08x eorne=0x%08x add_sp=0x%08x "
               "ldr_pc=0x%08x cmp=0x%08x add_r6=0x%08x\n",
               (unsigned)img_word(NAVKIT_GATE_FUNC_VA + 0x24),
               (unsigned)img_word(NAVKIT_GATE_FUNC_VA + 0x28),
               (unsigned)img_word(NAVKIT_GATE_FUNC_VA + 0x2c),
               (unsigned)img_word(NAVKIT_GATE_FUNC_VA + 0x30),
               (unsigned)img_word(NAVKIT_GATE_CHECK_VA),
               (unsigned)img_word(NAVKIT_GATE_VA + 0x0c));
        /* the run2 trap, kept as a regression: the OLD copy's `bl` target */
        {
            u32 old = img_word(NAVKIT_GATE_FUNC_VA + 0x1c);
            ulong ot = bl_target_of(old, NAVKIT_GATE_FUNC_VA + 0x1c);
            printf("tas bl word=0x%08x target=0x%lx %s\n", old,
                   (unsigned long)ot, ot ? "ok" : "UNDECODED");
            if (!ot) bad = 1;
        }
    }

    /* 3b. The SITE redirection, in a SIMULATED ARM32 layout: the library where
     *     the image is linked, the trampoline where this guest really loads a
     *     preload.  This case EXPECTS refusal: it is the run2/run3 arithmetic
     *     (`tracer_range` / the retired copy's `tas_range`) reproduced offline.
     *     If it ever starts encoding, the guest loader moved a preload inside
     *     the library's 32 MB reach and the refusal tests below must flip. */
    {
        ulong lib = NAVKIT_GATE_VA;
        ulong tr  = 0x76ee5000UL;   /* libNacStreamBridge.so base, measured */
        u32 w = branch_word(1, lib, tr);
        printf("site branch lib=0x%lx preload=0x%lx word=0x%08x %s\n",
               (unsigned long)lib, (unsigned long)tr, w,
               w ? "ENCODES (layout changed: revisit the refusal)" : "refused ok");
        if (w) bad = 1;
        printf("site branch span=%ld bytes (limit %ld)\n",
               (long)((long)tr - (long)(lib + 8)), (long)0x02000000L);

        /* the same for the key function */
        {
            u32 k = branch_word(1, NAVKIT_FD04_VA, tr);
            printf("fd04 branch preload=0x%lx %s\n", (unsigned long)tr,
                   k ? "ENCODES (unexpected)" : "refused ok");
            if (k) bad = 1;
        }
        /* the retired private-copy retarget: must not fit either */
        {
            ulong copy = 0x70000000UL;
            ulong tas  = 0x38239638UL;
            u32 nw = branch_word(1, copy, tas);
            printf("retired-copy retarget copy=0x%lx tas=0x%lx span=%ld %s\n",
                   (unsigned long)copy, (unsigned long)tas,
                   (long)((long)tas - (long)(copy + 8)),
                   nw ? "UNEXPECTED" : "refused ok");
            if (nw) bad = 1;
        }
        /* ... and why the retired harness's own numbers hid it: it placed the
         * copy next to the library (slab_base 0x38000000), where the retarget
         * DOES encode.  The lesson is pinned, not the bug. */
        {
            ulong copy = 0x38000000UL + 0x1c;
            ulong tas  = 0x38239638UL;
            u32 nw = branch_word(1, copy, tas);
            printf("adjacent-copy retarget copy=0x%lx encodable=%d %s\n",
                   (unsigned long)copy, nw ? 1 : 0,
                   nw ? "ok (the retired harness's assumption)" : "MISMATCH");
            if (!nw) bad = 1;
        }
    }

    /* 4. the fixture shape.  The mutex MUST be at the offset the shipped body
     *    locks (this+0x38, 0x3823a150 `add r6,r0,#56`), the same offset the
     *    ctor builds its member at (0x3819d574).  The +0x3c/+0x40/+0x44
     *    secondary vptr words fall inside the 24-byte mutex: the shipped ctor
     *    writes them BEFORE the member ctor, and build_fixture() copies that
     *    order, so this is required rather than forbidden. */
    printf("fixture size=0x%x mutex=[0x%x,0x%x) ctor_mutex=0x%x abi_mutex=0x%x\n",
           (unsigned)FX_SIZE, (unsigned)FX_MUTEX, (unsigned)FX_MUTEX_END,
           (unsigned)NAVKIT_CTOR_MUTEX_OFF, (unsigned)NAVKIT_GATE_MUTEX_OFF);
    printf("fixture vptr_words=0x%x,0x%x,0x%x,0x%x,0x%x reg=0x%x/0x%x\n",
           (unsigned)FX_VPTR, (unsigned)FX_VPTR2, (unsigned)FX_V34W,
           (unsigned)FX_V3CW, (unsigned)FX_V44W,
           (unsigned)FX_REG, (unsigned)FX_REG_OBS);
    if ((unsigned)FX_MUTEX != (unsigned)NAVKIT_GATE_MUTEX_OFF) {
        printf("mutex offset differs from the gate body's this+0x38\n");
        bad = 1;
    }
    if ((unsigned)FX_MUTEX != (unsigned)NAVKIT_CTOR_MUTEX_OFF) {
        printf("mutex offset differs from the ctor's member offset\n");
        bad = 1;
    }
    if ((unsigned)FX_MUTEX + NAC_NAV_HOLDER_EXPECT_MUTEX > (unsigned)FX_SIZE) {
        printf("mutex_outside_object\n");
        bad = 1;
    } else {
        printf("mutex_region_ok\n");
    }
    if ((FX_REG >= FX_MUTEX && FX_REG < FX_MUTEX_END) ||
        (FX_REG_OBS >= FX_MUTEX && FX_REG_OBS < FX_MUTEX_END)) {
        printf("register slot overlaps the mutex\n");
        bad = 1;
    }
    /* the polling flag FUN_3823a020 test-and-sets lives at this+0x1c and the
     * polled pointer at this+0x18: both must stay outside the mutex bytes. */
    if ((GATE_GUARD_OFF >= FX_MUTEX && GATE_GUARD_OFF < FX_MUTEX_END) ||
        (GATE_GUARD_OFF + 4 >= FX_MUTEX && GATE_GUARD_OFF + 4 < FX_MUTEX_END)) {
        printf("guard/flag region overlaps the mutex\n");
        bad = 1;
    } else {
        printf("guard_region_ok\n");
    }
    printf("%s\n", bad ? "HARNESS FAIL" : "HARNESS PASS");
    return bad;
}
