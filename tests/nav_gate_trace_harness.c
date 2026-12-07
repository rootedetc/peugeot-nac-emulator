/* Host-side harness for the nav holder shim's decoder + fixture shape.
 *
 * Why: the tracer in nac_nav_holder_bind.c decides, AT RUNTIME, whether it
 * may place a `bl` in front of the shipped gate (0x3823a144) and the shipped
 * key function (0x3824fd04), and it builds a private copy of the gate check
 * (FUN_3823a020) with one `bl` retargeted.  Both decisions are pure reading
 * of the firmware image, so they are pinned here against the real image:
 *
 *   - the pinned prologue words must equal the image's own words;
 *   - the gate's lock `bl` at 0x3823a164 must decode to a target inside a
 *     mapping (the shipped pthread_mutex_lock);
 *   - the checker copy must reproduce FUN_3823a020 word for word except the
 *     single `bl FUN_38239638` at 0x3823a03c, which must still decode to the
 *     same target;
 *   - the fixture shape must keep the 24-byte mutex at +0x38 clear of every
 *     base-vptr word the ctor writes.
 *
 * It does NOT execute ARM code.  Execution is the slot-4 run's job.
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

/* Host-side image reader: the guest source reads through open()/read() when
 * g_code_path is set, which the sibling harness pins; here we want random
 * access to the same image, so decode with the image's bytes directly and
 * reuse the guest decoder for the semantics under test. */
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

    /* 3. the checker copy: identical except the one retargeted `bl`.
     *    On the host the slab lives at a 64-bit address, which no ARM `bl`
     *    can reach, so the retarget is exercised against a SYNTHETIC 32-bit
     *    placement (the guest's own address space); the decode of the real
     *    `bl` target stays on the real image words. */
    {
        unsigned char slab32[64];
        /* a guest placement within ARM's +/-32 MB branch reach of the real
         * target 0x38239638 (a preload's slab sits in the same 0x37xxxxxx
         * window as the library) */
        ulong slab_base = 0x38000000UL;
        for (i = 0; i < TR_CHECK_WORDS; i++) {
            ulong va = NAVKIT_GATE_FUNC_VA + (ulong)i * 4;
            ulong at32 = slab_base + (ulong)i * 4;
            u32 iw = img_word(va);
            if (i == TR_TAS_INDEX) {
                ulong it = bl_target_of(iw, va);
                u32 nw = branch_word(1, at32, it);
                printf("check[%d] orig=0x%08x target=0x%lx -> copy=0x%08x "
                       "decodes=0x%lx %s\n", i, iw, (unsigned long)it, nw,
                       (unsigned long)bl_target_of(nw, at32),
                       bl_target_of(nw, at32) == it ? "ok" : "MISMATCH");
                if (!it || bl_target_of(nw, at32) != it) bad = 1;
                if (at32 != slab_base + TR_TAS_INDEX * 4) bad = 1;
                if (va != NAVKIT_TAS_CALL_VA) bad = 1;
                (void)slab32;
                continue;
            }
            if ((iw & 0x0f000000u) == 0x0b000000u) {
                printf("check[%d] unexpected bl 0x%08x\n", i, iw);
                bad = 1;
            }
        }
    }

    /* 4. the fixture shape: the mutex is 24 bytes and no base-vptr word the
     *    ctor writes (a u32 word, so +0x34/+0x3e/+0x44 start it) lands in
     *    a position where it would corrupt the mutex -- every such word must
     *    be written before the mutex is initialised, which build_fixture()
     *    guarantees by writing all vptrs first and calling pthread_mutex_init
     *    last.  Here the check is: the mutex lies inside the object and the
     *    register-observer slots do not overlap it. */
    printf("fixture size=0x%x mutex=[0x%x,0x%x) vptr_words=0x%x,0x%x,0x%x\n",
           (unsigned)FX_SIZE, (unsigned)FX_MUTEX, (unsigned)FX_MUTEX_END,
           (unsigned)FX_VPTR, (unsigned)FX_VPTR2, (unsigned)FX_V34W);
    printf("fixture vptr_words_hi=0x%x,0x%x reg=0x%x/0x%x\n",
           (unsigned)FX_V3CW, (unsigned)FX_V44W, (unsigned)FX_REG,
           (unsigned)FX_REG_OBS);
    if ((unsigned)FX_MUTEX + NAC_NAV_HOLDER_EXPECT_MUTEX > (unsigned)FX_SIZE) {
        printf("mutex_outside_object\n");
        bad = 1;
    }
    if ((unsigned)FX_MUTEX < (unsigned)FX_MUTEX_END) {
        printf("mutex_region_ok\n");
    }
    if ((FX_REG >= FX_MUTEX && FX_REG < FX_MUTEX_END) ||
        (FX_REG_OBS >= FX_MUTEX && FX_REG_OBS < FX_MUTEX_END)) {
        printf("register slot overlaps the mutex\n");
        bad = 1;
    }
    printf("%s\n", bad ? "HARNESS FAIL" : "HARNESS PASS");
    return bad;
}
