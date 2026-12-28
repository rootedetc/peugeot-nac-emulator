/*
 * nac_gal_soft2d.c — software (CPU) drop-in replacement for the shipped
 * Vivante `libGAL.so`, implementing exactly the 32 `gco*` symbols that the
 * stock output plugin `usr/lib/libwlxs-viv-output.so` imports.
 *
 * Lane:    Wave 61 `zeron/fleet-w61-libgal` (2026-12-12).
 * Design:  Option B of notes/re/winston-fbdev-design-2026-12-12.md — keep
 *          winston, the stock plugin, DispMgrDaemon, SurfaceManager, both
 *          service files and compositor.conf byte-identical and replace the
 *          ground truth under the plugin: a software libGAL plus an openable
 *          `/dev/galcore` node staged by the guest RAM-only overlay.
 * RE base: notes/RE-VIV-SHIM.md + the decomp/viv-shim evidence files (W60), with the
 *          ABI anchors re-derived for THIS file on 2026-12-12 (see
 *          notes/STATUS-2026-12-12.md):
 *
 *   - The plugin imports exactly 32 `gco*` symbols (R_ARM_JUMP_SLOT, .rel.plt,
 *     56 `bl` call sites).  Every `gceSTATUS` return below is 0
 *     (gcvSTATUS_OK); the plugin treats 0 as success and logs otherwise.
 *   - `gco2D_Flush` in the shipped libGAL is literally `mov r0,#0; bx lr`
 *     (@0x36256720) — the no-op below matches stock exactly.
 *   - Version query: plugin `check_version` @0x3e90 memsets 320 bytes, sets
 *     buf[0]=38 and calls gcoOS_DeviceControl(0,0x7530,buf,320,buf,320)
 *     @0x3ed0, then compares the word at buf+0x20 against 5 (logs
 *     "viv-output was build against %i.%i.%i.%u").  This shim answers
 *     5.0.11.41671 (galcore.ko's version) in software and NEVER issues an
 *     ioctl on anything.
 *   - `gcoSURF_QueryFormat(format, &ptr)` stores a POINTER to a static
 *     100-byte format descriptor into *ptr (libGAL helper @0x362aa898 does
 *     `str r2,[r1]`); unsupported formats return 0xFFFFFFF3 (-13).  The 72
 *     descriptors are reconstructed at load time from a clean, documented
 *     scalar table (see the table section below — GOALS.md §4 bars
 *     firmware-derived binaries in git, so no firmware byte blob is
 *     embedded or committed; pointer words are rewritten to local copies).
 *     Confirmed descriptors: 102=INDEX8 (8bpp), 203..205/224/225 and
 *     300..302/313/314 = 16bpp, 210/303 = 24bpp, 211=X8R8G8B8,
 *     212=A8R8G8B8, 213=R8G8B8A8, 223=R8G8B8X8, 305/306 = 32bpp,
 *     304 = 48bpp.
 *   - The plugin's shm buffer constructor @0xe88c maps wl_shm format 0
 *     to GAL 212 (ARGB) and format 1 to GAL 211 (XRGB). The separate
 *     framebuffer wrapper @0xff20 chooses the format from fbdev bitfields.
 *   - Pixel path (Option B: no libc interposition, no shadow framebuffer):
 *     the plugin opens/mmaps the REAL /dev/fb0 itself and wraps it with
 *     gcoSURF_SetBuffer(surf, 6, fmt, stride, logical=fb_mmap,
 *     physical=smem_start); client wl_shm buffers arrive the same way with a
 *     CPU `logical` pointer.  The 2D calls below copy/blend CPU pixels
 *     straight into the fb mapping, so the plugin's own FBIOPAN_DISPLAY
 *     presents them and QEMU scanout shows the result.  No NACF bridge.
 *   - Target/source binding: gco2D_SetTarget receives the target's GPU
 *     address value ([buf+0x1c] @0x50fc); gco2D_SetGenericSource and
 *     gco2D_FilterBlitEx2 receive a pointer to the same address cell
 *     (arg2 = &buf[0x1c] @0x121bc/@0x6a60, dereferenced defensively).
 *     Addresses resolve against the surfaces' recorded physical addresses
 *     (SetBuffer arg6, double-buffer range).  CPU logical ranges are a
 *     last-resort fallback and never override a physical owner: a client
 *     bus address that happens to land inside an earlier Construct'd
 *     1920x720 XRGB calloc must still bind the client, otherwise the
 *     compositor copies that black XRGB surface over the ARGB FOND_trame
 *     background.  Falls back to the plugin's observed call order: the
 *     first SetBuffer'd surface is the fb (plugin init), later SetBuffer'd
 *     surfaces are blit sources.
 *
 * Build:   emulator-rt/guest-src/build_gal_soft2d.sh (zig cc, ARM
 *          arm-linux-gnueabihf, eglibc 2.18 guest, soname libGAL.so, linked
 *          against the guest's own libc.so.6; NEVER -z now — lld BIND_NOW
 *          segfaults eglibc 2.18's ld.so).
 * Install: built product only — `sh emulator-rt/guest-src/build_gal_soft2d.sh`
 *          produces `emulator-rt/guest/libGAL.so` (gitignored,
 *          NOT committed — GOALS.md §4 bars firmware-derived binaries in git,
 *          and the build must stay reproducible from the committed source).
 *          The runtime lane stages that product RAM-only so the compositor
 *          process resolves DT_NEEDED "libGAL.so" to it instead of the
 *          shipped one.  The shipped libGAL.so stays on disk untouched.
 *          `/dev/galcore` must exist as an openable node (null-clone) for
 *          the plugin's ExecStartPre poll-for-path and its own access() —
 *          this library never opens or ioctls it.
 *
 * Honesty: vehicle_tested=false · installable=false ·
 *          installability_verified=false.  Host-offline ABI/behaviour tests:
 *          tests/test_nac_gal_soft2d.{c,py}.  No firmware bytes are touched.
 */

/* ------------------------------------------------------------------------ */
/* Types (Vivante gceSTATUS/handles; ARM AAPCS — first 4 args in r0..r3).     */
/* Where the exact arity of a shipped symbol could not be pinned from the    */
/* stripped binaries, the prototype declares a superset and reads only the   */
/* positions it needs; a callee that reads fewer/more stack slots than the   */
/* caller supplied cannot corrupt the caller's frame (read-only).            */
/* ------------------------------------------------------------------------ */

typedef int       gceSTATUS;          /* gcvSTATUS_OK == 0 */
typedef void     *gcoSURF;
typedef void     *gco2D;
typedef void     *gcoHAL;
typedef void     *gcoOS;
typedef unsigned  gctUINT32;
typedef unsigned short gctUINT16;
typedef int       gctINT32;
/* 32-bit on the ARM target, pointer-wide on the 64-bit host test builds —
 * both match the extern libc prototypes below. */
typedef unsigned long gctSIZE_T;
typedef void     *gctPOINTER;
typedef unsigned long gal_uintptr;    /* pointer-width integer, both targets */

struct gcsRECT { gctINT32 left, top, right, bottom; };

#define GCVSTATUS_OK           0
#define GCVSTATUS_NOTSUPPORTED (-13)  /* mvn r0,#12 — libGAL's query-miss code */

/* gceSURF_FORMAT ids verified from libGAL's static descriptor table. */
#define GAL_FMT_INDEX8   102
#define GAL_FMT_X8R8G8B8 211
#define GAL_FMT_A8R8G8B8 212
#define GAL_FMT_R8G8B8A8 213
#define GAL_FMT_R8G8B8   210
#define GAL_FMT_B8G8R8   303
#define GAL_FMT_R5G6B5   209
#define GAL_FMT_B5G6R5   302

/* Host test builds include libc headers first (macOS makes memcpy/memset
 * macros); the guest build is -nostdlib.  Undefine macro versions so the
 * extern declarations below are the ones used everywhere. */
#ifdef memcpy
#undef memcpy
#endif
#ifdef memset
#undef memset
#endif

/* libc surface used by the shim (resolved from the guest's own eglibc at
 * load time; the built .so carries DT_NEEDED libc.so.6 from the link). */
extern void  *calloc(gctSIZE_T n, gctSIZE_T sz);
extern void   free(void *p);
extern void  *memcpy(void *d, const void *s, gctSIZE_T n);
extern void  *memset(void *s, int c, gctSIZE_T n);
extern int    strcmp(const char *a, const char *b);
extern char  *getenv(const char *name);
#ifdef NAC_GAL2D_HOST_TEST
/* 64-bit host libc ssize_t is long; matching it avoids clashing with the
 * <unistd.h> declaration when a harness includes system headers first. */
extern long   write(int fd, const void *buf, unsigned long n);
#else
extern int    write(int fd, const void *buf, unsigned long n);
#endif
/* Fork-safe engine lock (see eng_lock): the owner's PID distinguishes a
 * contended lock from one inherited across fork(). Both are plain libc calls
 * that touch no device; the shim still cannot open/ioctl/mmap anything. */
extern int    getpid(void);
extern int    sched_yield(void);

/* forward: format-descriptor lookup (defined in the table section below) */
static const unsigned char *fmt_desc_lookup(gctUINT32 Format);

/* ------------------------------------------------------------------------ */
/* Optional diagnostics: NAC_GAL_SOFT2D_TRACE=1 writes one short line per    */
/* construct/blit to stderr; NAC_GAL_SOFT2D_NOBLIT=1 makes blits no-ops      */
/* (crash isolation at runtime).  Both default off.                          */
/* ------------------------------------------------------------------------ */

static int g_trace = -1;
static int g_noblit = -1;

static void trace_once(const char *s) {
    unsigned n = 0;
    if (g_trace != 1) return;
    while (s[n]) n++;
    write(2, s, n);
}
static void trace_hex(const char *label, gctUINT32 v) {
    char buf[48];
    int i, p = 0;
    if (g_trace != 1) return;
    while (label[p] && p < 24) { buf[p] = label[p]; p++; }
    buf[p++] = '0'; buf[p++] = 'x';
    for (i = 7; i >= 0; i--) {
        int nib = (int)((v >> (i * 4)) & 0xfu);
        buf[p++] = (char)(nib < 10 ? '0' + nib : 'a' + nib - 10);
    }
    buf[p++] = '\n';
    write(2, buf, (unsigned)p);
}

/* Division by a runtime value without pulling in __aeabi_uidiv (the build is
 * -nostdlib and must not need compiler-rt).  Inputs here stay < 2^30. */
static gctUINT32 softdiv(gctUINT32 num, gctUINT32 den) {
    gctUINT32 rem = 0, q = 0;
    int i;
    if (!den) return 0;
    for (i = 31; i >= 0; i--) {
        rem = (rem << 1) | ((num >> i) & 1u);
        if (rem >= den) { rem -= den; q |= (1u << i); }
    }
    return q;
}

/* ------------------------------------------------------------------------ */
/* Surface registry — a gcoSURF handle is a pointer to a shim struct; the    */
/* plugin treats handles opaquely (it only passes them back).                */
/* ------------------------------------------------------------------------ */

#define SURF_MAGIC 0x53555246u   /* "SURF" */
#define MAX_SURFS  256
#define MAX_ALLOC  (32u * 1024u * 1024u)  /* cap a Construct()'s CPU buffer */

struct shim_surf {
    gctUINT32 magic;
    unsigned char *logical;    /* CPU pointer (wl_shm data / fb map / ours) */
    gctUINT32 physical;        /* GPU/bus address as handed in; NEVER deref */
    gctUINT32 phys_size;       /* reserved synthetic range (0 = real memory) */
    int w, h, stride;          /* stride in BYTES */
    int format;                /* gceSURF_FORMAT id */
    int bpp;                   /* bits per pixel (from the format table) */
    int aligned_w, aligned_h, aligned_stride;
    int tiling, colortype;
    int owned;                 /* logical was calloc'd by Construct() */
    int refcount;
    struct gcsRECT window;     /* from gcoSURF_SetWindow */
};

static struct shim_surf *s_tab[MAX_SURFS];
static int s_count;

static void eng_lock(void);
static void eng_unlock(void);

static struct shim_surf *surf_alloc(void) {
    struct shim_surf *s;
    int i, slot = -1;
    eng_lock();
    for (i = 0; i < s_count; i++) {
        if (!s_tab[i]) { slot = i; break; }
    }
    if (slot < 0 && s_count >= MAX_SURFS) {
        eng_unlock();
        return 0;
    }
    eng_unlock();
    s = (struct shim_surf *)calloc(1, sizeof(*s));
    if (!s) return 0;
    s->magic = SURF_MAGIC;
    s->refcount = 1;
    s->format = GAL_FMT_A8R8G8B8;
    s->bpp = 32;
    eng_lock();
    if (slot < 0 || s_tab[slot]) {
        slot = -1;
        for (i = 0; i < s_count; i++) {
            if (!s_tab[i]) { slot = i; break; }
        }
        if (slot < 0) {
            if (s_count >= MAX_SURFS) {
                eng_unlock();
                s->magic = 0;
                free(s);
                return 0;
            }
            slot = s_count++;
        }
    }
    s_tab[slot] = s;
    eng_unlock();
    return s;
}
static int surf_valid(gcoSURF h) {
    struct shim_surf *s = (struct shim_surf *)h;
    return (s && s->magic == SURF_MAGIC) ? 1 : 0;
}
static int fmt_bpp_of(int format) {
    const unsigned char *d = fmt_desc_lookup((gctUINT32)format);
    if (d) {
        gctUINT32 bits;                     /* +0x10 = bits per pixel */
        memcpy(&bits, d + 0x10, 4);
        return (int)bits;
    }
    return 32;
}

/* ------------------------------------------------------------------------ */
/* Synthetic GPU address space.  Stock galcore gives every surface a bus     */
/* address at allocation (gcoSURF_Construct) or user-memory mapping          */
/* (gcoSURF_MapUserSurface); the plugin's buffer-resolve helper @0x44c8      */
/* caches gcoSURF_Lock's PHYSICAL output into its address cell obj+0x1c      */
/* (0x460c: str r0,[r4,#0x1c], locked flag obj+0x20=1) and the whole 2D      */
/* pipeline — SetTarget, SetGenericSource, FilterBlitEx2 — addresses         */
/* surfaces through that cell.  A surface without an address therefore loses */
/* every composite (slot 3 white-producer root cause: Lock reported 0, the   */
/* plugin cached 0, Addresses[0]=0, source unmatched).  The shim models that */
/* space with a size-adaptive bump allocator at 0x60000000 — away from the   */
/* real fb bus address observed at runtime (mxsfb CMA at 0x45700000).        */
/* Each allocation reserves the surface's full addressing range (double-     */
/* buffered span + slack), so live ranges NEVER overlap: a 1920x720x4        */
/* surface spans ~5.3 MiB per page (11 MiB double-buffered) and the earlier  */
/* fixed 1 MiB step made the sixth-and-later surfaces' addresses resolve to  */
/* the wrong (earlier, range-covering) surface.  Freed blocks are reused     */
/* first-fit; exhaustion (bump past the ceiling) returns 0 = an address-less */
/* surface, which degrades gracefully to unbound-source no-op blits and      */
/* logical-range resolution — never to a wraparound alias.                   */
/* ------------------------------------------------------------------------ */
#define GAL_PHYS_BASE 0x60000000u
#define GAL_PHYS_CEIL 0xF0000000u   /* synthetic ceiling: 2.25 GiB of space */
#define GAL_PHYS_MIN  0x1000u       /* minimum block (page-sized) */

static struct gal_phys_block {
    gctUINT32 base, size;      /* reserved range, disjoint while used */
    int used;
} g_phys_map[MAX_SURFS];
static gctUINT32 g_phys_bump = GAL_PHYS_BASE;

/* Addressing range a surface needs: its double-buffered byte span plus
 * slack (the plugin pans the fb between two pages and may offset planes).
 * h can legitimately still be 0 right after SetBuffer — fall back to three
 * 720-line pages then, matching resolve_surface's h==0 view. */
static gctUINT32 gal_phys_range_size(const struct shim_surf *s) {
    gctUINT32 rows = (gctUINT32)(s->h > 0 ? s->h + s->h : 3 * 720);
    gctUINT32 size = (gctUINT32)s->stride * rows + 64u;
    return size > GAL_PHYS_MIN ? size : GAL_PHYS_MIN;
}

static gctUINT32 gal_phys_alloc(gctUINT32 size) {
    int i;
    if (!size || size > GAL_PHYS_CEIL - GAL_PHYS_BASE) return 0;
    /* reuse a freed block first-fit (whole block; freed blocks keep a
     * disjoint base by construction) */
    for (i = 0; i < MAX_SURFS; i++) {
        if (!g_phys_map[i].used && g_phys_map[i].size >= size) {
            g_phys_map[i].used = 1;
            return g_phys_map[i].base;
        }
    }
    /* bump a fresh 4 KiB-aligned block.  Skip past ANY recorded block that
     * would overlap (stale entries from a reset must not alias), refuse
     * (never wrap) on exhaustion. */
    {
        gctUINT32 base = (g_phys_bump + 0xFFFu) & ~0xFFFu;
        int moved = 1;
        while (moved) {
            moved = 0;
            if (base < GAL_PHYS_BASE || base > GAL_PHYS_CEIL ||
                size > GAL_PHYS_CEIL - base)
                return 0;
            for (i = 0; i < MAX_SURFS; i++) {
                gctUINT32 b = g_phys_map[i].base, e;
                if (!b || !g_phys_map[i].size) continue;
                e = b + g_phys_map[i].size;
                if (base < e && b < base + size) {
                    base = (e + 0xFFFu) & ~0xFFFu;   /* skip past it */
                    moved = 1;
                }
            }
        }
        for (i = 0; i < MAX_SURFS; i++) {
            if (!g_phys_map[i].used && !g_phys_map[i].base) {
                g_phys_map[i].base = base;
                g_phys_map[i].size = size;
                g_phys_map[i].used = 1;
                g_phys_bump = base + size;
                return base;
            }
        }
    }
    return 0;                              /* block table full */
}
static void gal_phys_free(gctUINT32 base) {
    int i;
    if (!base) return;
    for (i = 0; i < MAX_SURFS; i++) {
        if (g_phys_map[i].used && g_phys_map[i].base == base) {
            g_phys_map[i].used = 0;
            return;
        }
    }
}
/* Give the surface a resolvable address exactly when stock would have one:
 * a real bus address handed in wins (and releases any synthetic block),
 * otherwise a synthetic range is assigned once (stable across re-buffers so
 * a cached plugin cell stays valid). */
static void surf_bind_address(struct shim_surf *s, gctUINT32 physical) {
    if (physical && physical != 0xFFFFFFFFu) {
        if (s->physical && s->phys_size) gal_phys_free(s->physical);
        s->physical = physical;
        s->phys_size = 0;                  /* real memory: computed range */
    } else if (!s->physical) {
        s->phys_size = gal_phys_range_size(s);
        s->physical = gal_phys_alloc(s->phys_size);
        if (!s->physical) s->phys_size = 0; /* exhausted: address-less */
    }
}

/* ------------------------------------------------------------------------ */
/* 2D engine state — winston acquires exactly one engine via                 */
/* gcoHAL_Get2DEngine; the plugin drives it from the wayland event loop      */
/* (the vsync worker only ioctls).  A tiny spinlock still guards the         */
/* mutating paths so a racing thread cannot tear a blit.                     */
/* ------------------------------------------------------------------------ */

struct shim_2d {
    struct shim_surf *target;      /* blit destination (fb) — sticky        */
    struct shim_surf *source;      /* most recent source candidate          */
    gctUINT32 target_offset;       /* byte offset into target (fb page pan) */
    gctUINT32 source_offset;       /* byte offset into source               */
    gctUINT32 pending_target_addr; /* SetTarget address not yet resolved    */
    struct gcsRECT src_rect;       /* gco2D_SetSource                       */
    struct gcsRECT clip;           /* gco2D_SetClipping (dest space)        */
    int has_clip;
    int alpha_enable;
    int src_alpha_mode;            /* arg2 of EnableAlphaBlendAdvanced      */
    int src_global_alpha_mode;     /* arg4 of EnableAlphaBlendAdvanced      */
    int src_blend_factor;          /* arg6 */
    int dst_blend_factor;          /* arg7 */
    int pixel_multiply_mode;       /* source pixel multiply (0 off, 1 on)   */
    int generic_source;            /* SetGenericSource was called           */
    int gen_src_format, gen_src_w, gen_src_h;
    gctUINT32 src_global_color;    /* SetSourceGlobalColorAdvanced          */
    int src_global_color_set;
};

static struct shim_2d g_2d;        /* the singleton engine */
static volatile int g_lock;        /* 1 = held */
static volatile int g_lock_pid;    /* PID of the process that took it last */

/* Bounded spin before yielding; large enough that the ordinary short
 * contention (one blit in flight) never reaches a syscall. */
#define NAC_ENG_LOCK_SPINS 8192

/* Engine lock. Two properties this must keep, both observed at the
 * virtualization boundary on the stock UI lane:
 *
 *   1. Fork safety. winston/libwlxs-viv-output forks (crash reporter,
 *      wd_trigger, helper children) while a blit may be in flight from
 *      another thread. The child inherits g_lock == 1 and only the forking
 *      thread -- the holder does not exist there, so a plain spin never ends:
 *      every later blit in that child burns a CPU forever, the HMI stops
 *      committing buffers (Settings stuck on LOADING) and the compositor ends
 *      up painting its background only. Because the child's memory is private
 *      after fork(), it can safely reclaim the inherited lock: an owner PID
 *      that is not this process can only mean an inherited lock.
 *   2. No unbounded busy-wait between live threads. Contention is real (the
 *      compositor's own blits vs a client's), so a long hold must yield the
 *      CPU instead of starving the holder on the 1-2 cores TCG gives us.
 *      Ownership is never stolen from a live holder (that would tear a frame),
 *      only a dead one's. */
static void eng_lock(void) {
    int pid = getpid();
    int owner = g_lock_pid;
    int spins = 0;
    if (owner != pid) {
        if (owner == 0) {
            /* First use in this process: exactly one thread claims the slot. */
            (void)__sync_val_compare_and_swap(&g_lock_pid, 0, pid);
        } else {
            /* Inherited across fork(): the holder thread does not exist here
             * and our memory is private, so reclaim the lock. */
            g_lock_pid = pid;
            g_lock = 0;
        }
    }
    for (;;) {
        if (!__sync_lock_test_and_set(&g_lock, 1)) {
            return;
        }
        if (g_lock_pid != pid) {
            /* Only reachable through the inherited-across-fork path. */
            g_lock_pid = pid;
            g_lock = 0;
            continue;
        }
        if (++spins >= NAC_ENG_LOCK_SPINS) {
            spins = 0;
            (void)sched_yield();
        }
    }
}

static void eng_unlock(void) {
    __sync_lock_release(&g_lock);
}

/* ---- address → surface resolution (see header comment, runtime-verify) --- */
/* Three passes:
 *   1. exact physical base (the plugin's cached Lock cells);
 *   2. physical/synthetic range, tightest span (fb page pans, plane offsets);
 *   3. CPU logical range, only when no physical owner exists.
 * Mixing (2) and (3) in one first-match walk let an earlier Construct'd
 * 1920x720 XRGB calloc steal a later client offset whose bus address landed
 * inside that calloc, so FilterBlit copied the black XRGB surface instead of
 * the client's ARGB buffer.  Synthetic GPU space is never treated as a CPU
 * pointer.  Real addresses (phys_size == 0, e.g. the fb's smem_start) keep
 * their computed double-buffer span. */
static int surf_phys_range(const struct shim_surf *s, gctUINT32 *lo,
                           gctUINT32 *hi) {
    gctUINT32 rows;
    if (!s || !s->physical) return 0;
    *lo = s->physical;
    if (s->phys_size) {
        *hi = s->physical + s->phys_size;   /* reserved block */
    } else {
        /* real memory: cover the fb's double-buffer range (the
         * plugin pans between page 0 and page 1).  h can
         * legitimately still be 0 right after SetBuffer. */
        rows = (gctUINT32)(s->h > 0 ? s->h + s->h : 3 * 720);
        *hi = s->physical + (gctUINT32)s->stride * rows + 64u;
    }
    return *hi > *lo;
}

static struct shim_surf *resolve_surface(gctUINT32 addr) {
    int i;
    struct shim_surf *best = 0;
    gctUINT32 best_span = 0xffffffffu;
    if (!addr) return 0;
    for (i = 0; i < s_count; i++) {
        struct shim_surf *s = s_tab[i];
        if (!s || s->magic != SURF_MAGIC) continue;
        if (s->physical == addr) return s;
    }
    for (i = 0; i < s_count; i++) {
        struct shim_surf *s = s_tab[i];
        gctUINT32 lo, hi, span;
        if (!s || s->magic != SURF_MAGIC) continue;
        if (!surf_phys_range(s, &lo, &hi)) continue;
        if (addr > lo && addr < hi) {
            span = hi - lo;
            if (!best || span < best_span) {
                best = s;
                best_span = span;
            }
        }
    }
    if (best) return best;
    /* Synthetic 0x60000000-space addresses are shim GPU handles, never CPU
     * pointers.  Matching them against calloc/mmap ranges is the black-XRGB
     * steal above. */
    if (addr >= GAL_PHYS_BASE && addr < GAL_PHYS_CEIL) return 0;
    for (i = 0; i < s_count; i++) {
        struct shim_surf *s = s_tab[i];
        gctUINT32 lo, hi;
        if (!s || s->magic != SURF_MAGIC || !s->logical) continue;
        /* CPU pointer: in-bounds only, no slack (wl_shm pool buffers are
         * contiguous — slack would false-match the neighbour). */
        lo = (gctUINT32)(gal_uintptr)s->logical;
        hi = lo + (gctUINT32)s->stride * (gctUINT32)(s->h > 0 ? s->h : 1);
        if (addr >= lo && addr < hi) return s;
    }
    return 0;
}
static int rect_ok(const struct gcsRECT *r) {
    /* Same validation libGAL's FilterBlitEx2 prologue applies. */
    if (!r) return 0;
    if ((gctUINT32)r->left  >= (gctUINT32)r->right)  return 0;
    if ((gctUINT32)r->top   >= (gctUINT32)r->bottom) return 0;
    if ((gctUINT32)r->right > 32768u || (gctUINT32)r->bottom > 32768u) return 0;
    return 1;
}

/* ------------------------------------------------------------------------ */
/* Pixel conversion.  Sources/destinations are the formats the plugin can    */
/* pass (verified set above); anything else leaves the pixels untouched and  */
/* is reported once per blit via trace.  Vivante names components MSB→LSB,   */
/* so e.g. A8R8G8B8 (212) is byte3=A, byte2=R, byte1=G, byte0=B in memory.   */
/* ------------------------------------------------------------------------ */

struct rgba { int r, g, b, a; };

/* Unaligned pixel loads/stores without a libc call.  The guest build is
 * -nostdlib -fno-builtin (and carries no libc headers), so `memcpy(&v, p, 4)`
 * is NOT expanded inline there: it is a real PLT call into the guest's
 * eglibc per pixel, on a path that runs once per composited pixel.  These
 * helpers are plain byte operations, so the ARM target emits either one
 * unaligned ldr/str (cortex_a9 allows it) or four ldrb/strb — never a call.
 * Little endian, matching the descriptor/wire layout the formats document. */
static gctUINT32 load_u32(const unsigned char *p) {
    return (gctUINT32)p[0] | ((gctUINT32)p[1] << 8) |
           ((gctUINT32)p[2] << 16) | ((gctUINT32)p[3] << 24);
}

static void store_u32(unsigned char *p, gctUINT32 v) {
    p[0] = (unsigned char)v;
    p[1] = (unsigned char)(v >> 8);
    p[2] = (unsigned char)(v >> 16);
    p[3] = (unsigned char)(v >> 24);
}

/* True when [a, a+n) and [b, b+n) cannot overlap, so a span memcpy is a
 * byte-exact replacement for the per-pixel forward loop even if two surface
 * views alias the same memory.  Addresses are compared as integers because
 * the spans may come from different allocations. */
static int span_disjoint(const unsigned char *a, const unsigned char *b,
                         gctSIZE_T n) {
    gal_uintptr pa = (gal_uintptr)a, pb = (gal_uintptr)b;
    return pa + n <= pb || pb + n <= pa;
}

/* True when [a, a+na) and [b, b+nb) share any byte.  Used to keep the host
 * 2D offload off overlapping source/destination spans: the device copies
 * rows top-to-bottom with memcpy, which is not overlap-safe. */
static int spans_overlap(const unsigned char *a, gctSIZE_T na,
                         const unsigned char *b, gctSIZE_T nb) {
    gal_uintptr pa = (gal_uintptr)a, pb = (gal_uintptr)b;
    if (!na || !nb) return 0;
    return !(pa + na <= pb || pb + nb <= pa);
}

static gctUINT16 load_u16(const unsigned char *p) {
    return (gctUINT16)((gctUINT32)p[0] | ((gctUINT32)p[1] << 8));
}

static void store_u16(unsigned char *p, gctUINT16 v) {
    p[0] = (unsigned char)v;
    p[1] = (unsigned char)(v >> 8);
}

static int fetch_px(const struct shim_surf *s, int x, int y, struct rgba *o) {
    const unsigned char *p;
    gctUINT32 v;
    int c4 = 17, c5 = 255 / 31, c6 = 255 / 63;
    if (!s || !s->logical || x < 0 || y < 0) return 0;
    /* Bound the column to the registered view (W83 O4). A page offset is
     * always a whole number of rows (filter_view requires rows*stride ==
     * offset), so the column range stays valid while the row range moves;
     * that is why only x is bounded here. A wrapper surface records no size
     * (w == 0), and then there is nothing to bound against. */
    if (s->w > 0 && x >= s->w) return 0;
    switch (s->format) {
    case GAL_FMT_X8R8G8B8:                         /* 211: X,R,G,B          */
        v = load_u32(s->logical + (gctSIZE_T)y * s->stride + (gctSIZE_T)x * 4);
        o->r = (int)((v >> 16) & 0xff); o->g = (int)((v >> 8) & 0xff);
        o->b = (int)(v & 0xff);         o->a = 255;
        return 1;
    case GAL_FMT_A8R8G8B8:                         /* 212: A,R,G,B          */
        v = load_u32(s->logical + (gctSIZE_T)y * s->stride + (gctSIZE_T)x * 4);
        o->r = (int)((v >> 16) & 0xff); o->g = (int)((v >> 8) & 0xff);
        o->b = (int)(v & 0xff);         o->a = (int)((v >> 24) & 0xff);
        return 1;
    case GAL_FMT_R8G8B8A8:                         /* 213: b3=R b2=G b1=B b0=A */
        v = load_u32(s->logical + (gctSIZE_T)y * s->stride + (gctSIZE_T)x * 4);
        o->a = (int)(v & 0xff);         o->b = (int)((v >> 8) & 0xff);
        o->g = (int)((v >> 16) & 0xff); o->r = (int)((v >> 24) & 0xff);
        return 1;
    case 223:                                      /* R8G8B8X8: b3=R b2=G b1=B b0=X */
        v = load_u32(s->logical + (gctSIZE_T)y * s->stride + (gctSIZE_T)x * 4);
        o->r = (int)((v >> 24) & 0xff); o->g = (int)((v >> 16) & 0xff);
        o->b = (int)((v >> 8) & 0xff);  o->a = 255;
        return 1;
    case 305:                                      /* X8B8G8R8: b0=R        */
    case 306:                                      /* A8B8G8R8: b0=R b3=A   */
        v = load_u32(s->logical + (gctSIZE_T)y * s->stride + (gctSIZE_T)x * 4);
        o->r = (int)(v & 0xff);         o->g = (int)((v >> 8) & 0xff);
        o->b = (int)((v >> 16) & 0xff);
        o->a = (s->format == 306) ? (int)((v >> 24) & 0xff) : 255;
        return 1;
    case 315:                                      /* B8G8R8X8: b3=B        */
    case 316:                                      /* B8G8R8A8: b0=A b3=B   */
        v = load_u32(s->logical + (gctSIZE_T)y * s->stride + (gctSIZE_T)x * 4);
        o->b = (int)((v >> 24) & 0xff); o->g = (int)((v >> 16) & 0xff);
        o->r = (int)((v >> 8) & 0xff);
        o->a = (s->format == 316) ? (int)(v & 0xff) : 255;
        return 1;
    case GAL_FMT_R8G8B8:                           /* 210: 24bpp            */
    case GAL_FMT_B8G8R8:                           /* 303: 24bpp            */
        p = s->logical + (gctSIZE_T)y * s->stride + (gctSIZE_T)x * 3;
        if (s->format == GAL_FMT_R8G8B8) {         /* MSB R,G,B → b0=B b1=G b2=R */
            o->b = p[0]; o->g = p[1]; o->r = p[2];
        } else {                                   /* MSB B,G,R → b0=R b1=G b2=B */
            o->r = p[0]; o->g = p[1]; o->b = p[2];
        }
        o->a = 255;
        return 1;
    case 203: case 204: case 205:                  /* 444-class, RGB order  */
    case 206: case 207: case 208:                  /* 555/565-class, RGB    */
    case GAL_FMT_R5G6B5:                           /* 209                   */
    case 300: case 301:                            /* 444/555, BGR order    */
    case GAL_FMT_B5G6R5:                           /* 302                   */
    case 313: case 314: {                          /* 444/555, BGR order    */
        gctUINT16 t;
        t = load_u16(s->logical + (gctSIZE_T)y * s->stride + (gctSIZE_T)x * 2);
        switch (s->format) {
        case 209: o->r = (int)((t >> 11) & 31) * c5; o->g = (int)((t >> 5) & 63) * c6; o->b = (int)(t & 31) * c5; o->a = 255; break;
        case 302: o->b = (int)((t >> 11) & 31) * c5; o->g = (int)((t >> 5) & 63) * c6; o->r = (int)(t & 31) * c5; o->a = 255; break;
        case 203: o->r = (int)((t >> 8) & 15) * c4; o->g = (int)((t >> 4) & 15) * c4; o->b = (int)(t & 15) * c4; o->a = 255; break;
        case 204: o->a = (int)(t >> 12) * c4; o->r = (int)((t >> 8) & 15) * c4; o->g = (int)((t >> 4) & 15) * c4; o->b = (int)(t & 15) * c4; break;
        case 205: o->r = (int)(t >> 12) * c4; o->g = (int)((t >> 8) & 15) * c4; o->b = (int)((t >> 4) & 15) * c4; o->a = (int)(t & 15) * c4; break;
        case 206: o->r = (int)((t >> 10) & 31) * c5; o->g = (int)((t >> 5) & 31) * c5; o->b = (int)(t & 31) * c5; o->a = 255; break;
        case 207: o->a = ((t >> 15) & 1) ? 255 : 0; o->r = (int)((t >> 10) & 31) * c5; o->g = (int)((t >> 5) & 31) * c5; o->b = (int)(t & 31) * c5; break;
        case 208: o->r = (int)((t >> 11) & 31) * c5; o->g = (int)((t >> 6) & 31) * c5; o->b = (int)((t >> 1) & 31) * c5; o->a = (int)(t & 1) * 255; break;
        case 300: o->a = (int)(t >> 12) * c4; o->b = (int)((t >> 8) & 15) * c4; o->g = (int)((t >> 4) & 15) * c4; o->r = (int)(t & 15) * c4; break;
        case 301: o->a = ((t >> 15) & 1) ? 255 : 0; o->b = (int)((t >> 10) & 31) * c5; o->g = (int)((t >> 5) & 31) * c5; o->r = (int)(t & 31) * c5; break;
        case 313: o->b = (int)(t >> 12) * c4; o->g = (int)((t >> 8) & 15) * c4; o->r = (int)((t >> 4) & 15) * c4; o->a = (int)(t & 15) * c4; break;
        case 314: o->b = (int)((t >> 11) & 31) * c5; o->g = (int)((t >> 6) & 31) * c5; o->r = (int)((t >> 1) & 31) * c5; o->a = (int)(t & 1) * 255; break;
        default: return 0;
        }
        return 1;
    }
    case GAL_FMT_INDEX8:                           /* 102: palette unknown — grey */
        p = s->logical + (gctSIZE_T)y * s->stride + (gctSIZE_T)x;
        o->r = o->g = o->b = p[0]; o->a = 255;
        return 1;
    default:
        return 0;                                  /* 304 (48bpp) & friends */
    }
}

static void store_px(struct shim_surf *s, int x, int y, const struct rgba *i) {
    unsigned char *p;
    gctUINT32 v;
    if (!s || !s->logical || x < 0 || y < 0) return;
    /* Bound the column to the registered view (W83 O4): an over-wide
     * destination rectangle used to spill into the next row (the stride was
     * honoured, so it stayed inside the allocation). Defence in depth only:
     * the clip/damage window is unchanged, and a legitimate destination rect
     * is always inside w. Rows are deliberately NOT bounded: a page offset is
     * a whole number of rows and a page-1 view legitimately starts at row 0
     * of its own page. A wrapper surface records no size (w == 0), and then
     * there is nothing to bound against. */
    if (s->w > 0 && x >= s->w) return;
    switch (s->format) {
    case GAL_FMT_X8R8G8B8:
        v = 0xff000000u | ((gctUINT32)i->r << 16) | ((gctUINT32)i->g << 8) | (gctUINT32)i->b;
        store_u32(s->logical + (gctSIZE_T)y * s->stride + (gctSIZE_T)x * 4, v);
        return;
    case GAL_FMT_A8R8G8B8:
        v = ((gctUINT32)i->a << 24) | ((gctUINT32)i->r << 16) | ((gctUINT32)i->g << 8) | (gctUINT32)i->b;
        store_u32(s->logical + (gctSIZE_T)y * s->stride + (gctSIZE_T)x * 4, v);
        return;
    case GAL_FMT_R8G8B8A8:
        v = ((gctUINT32)i->r << 24) | ((gctUINT32)i->g << 16) | ((gctUINT32)i->b << 8) | (gctUINT32)i->a;
        store_u32(s->logical + (gctSIZE_T)y * s->stride + (gctSIZE_T)x * 4, v);
        return;
    case 223:
        v = ((gctUINT32)i->r << 24) | ((gctUINT32)i->g << 16) | ((gctUINT32)i->b << 8) | 0xffu;
        store_u32(s->logical + (gctSIZE_T)y * s->stride + (gctSIZE_T)x * 4, v);
        return;
    case 305:
        v = 0xff000000u | ((gctUINT32)i->b << 16) | ((gctUINT32)i->g << 8) | (gctUINT32)i->r;
        store_u32(s->logical + (gctSIZE_T)y * s->stride + (gctSIZE_T)x * 4, v);
        return;
    case 306:
        v = ((gctUINT32)i->a << 24) | ((gctUINT32)i->b << 16) | ((gctUINT32)i->g << 8) | (gctUINT32)i->r;
        store_u32(s->logical + (gctSIZE_T)y * s->stride + (gctSIZE_T)x * 4, v);
        return;
    case 315:
        v = ((gctUINT32)i->b << 24) | ((gctUINT32)i->g << 16) | ((gctUINT32)i->r << 8) | 0xffu;
        store_u32(s->logical + (gctSIZE_T)y * s->stride + (gctSIZE_T)x * 4, v);
        return;
    case 316:
        v = ((gctUINT32)i->b << 24) | ((gctUINT32)i->g << 16) | ((gctUINT32)i->r << 8) | (gctUINT32)i->a;
        store_u32(s->logical + (gctSIZE_T)y * s->stride + (gctSIZE_T)x * 4, v);
        return;
    case GAL_FMT_R8G8B8:
    case GAL_FMT_B8G8R8:
        p = s->logical + (gctSIZE_T)y * s->stride + (gctSIZE_T)x * 3;
        if (s->format == GAL_FMT_R8G8B8) {
            p[0] = (unsigned char)i->b; p[1] = (unsigned char)i->g; p[2] = (unsigned char)i->r;
        } else {
            p[0] = (unsigned char)i->r; p[1] = (unsigned char)i->g; p[2] = (unsigned char)i->b;
        }
        return;
    case 209: case 302: {
        gctUINT16 t;
        if (s->format == 209)
            t = (gctUINT16)((((gctUINT32)i->r / 8u) << 11) | (((gctUINT32)i->g / 4u) << 5) | ((gctUINT32)i->b / 8u));
        else
            t = (gctUINT16)((((gctUINT32)i->b / 8u) << 11) | (((gctUINT32)i->g / 4u) << 5) | ((gctUINT32)i->r / 8u));
        store_u16(s->logical + (gctSIZE_T)y * s->stride + (gctSIZE_T)x * 2, t);
        return;
    }
    case 203: case 204: case 205: case 300: case 313: {
        gctUINT16 t;
        int r4 = i->r / 17, g4 = i->g / 17, b4 = i->b / 17, a4 = i->a / 17;
        if (s->format == 203)      t = (gctUINT16)((r4 << 8) | (g4 << 4) | b4);
        else if (s->format == 204) t = (gctUINT16)((a4 << 12) | (r4 << 8) | (g4 << 4) | b4);
        else if (s->format == 205) t = (gctUINT16)((r4 << 12) | (g4 << 8) | (b4 << 4) | a4);
        else if (s->format == 300) t = (gctUINT16)((a4 << 12) | (b4 << 8) | (g4 << 4) | r4);
        else                       t = (gctUINT16)((b4 << 12) | (g4 << 8) | (r4 << 4) | a4);
        store_u16(s->logical + (gctSIZE_T)y * s->stride + (gctSIZE_T)x * 2, t);
        return;
    }
    default:
        return;   /* unsupported target format: leave bytes untouched */
    }
}

static void blend_px(struct shim_surf *dst, int x, int y, const struct rgba *s,
                     int opacity, int straight) {
    struct rgba d;
    int alpha = s->a * opacity / 255;
    if (!g_2d.alpha_enable || alpha == 255) {
        store_px(dst, x, y, s);
        return;
    }
    if (alpha == 0) return;
    if (!fetch_px(dst, x, y, &d)) return;
    if (!straight) {
        /* Source RGB already contains pixel alpha. Apply layer opacity once. */
        d.r = s->r * opacity / 255 + d.r * (255 - alpha) / 255;
        d.g = s->g * opacity / 255 + d.g * (255 - alpha) / 255;
        d.b = s->b * opacity / 255 + d.b * (255 - alpha) / 255;
    } else {
        d.r = (s->r * alpha + d.r * (255 - alpha)) / 255;
        d.g = (s->g * alpha + d.g * (255 - alpha)) / 255;
        d.b = (s->b * alpha + d.b * (255 - alpha)) / 255;
    }
    d.a = 255;
    store_px(dst, x, y, &d);
}

/* Trace only shim-owned, tightly packed WHD inputs. Count RGB before
 * clipping/blending, including transparent colour separately from visible
 * colour. Never scan externally mapped framebuffer or wrapper memory. */
static void trace_whd_input(const struct shim_surf *s) {
    gctUINT32 rgb = 0, centre = 0, visible = 0, pixel;
    int x, y;
    if (g_trace != 1 || !s->owned || !s->logical ||
        s->w != 1920 || s->h != 720 || s->stride != 7680 ||
        (s->format != GAL_FMT_X8R8G8B8 && s->format != GAL_FMT_A8R8G8B8)) return;
    for (y = 0; y < 720; ++y) {
        for (x = 0; x < 1920; ++x) {
            memcpy(&pixel, s->logical + y * 7680 + x * 4, 4);
            if (!(pixel & 0xffffffu)) continue;
            ++rgb;
            if (x < 320 || x >= 1600) continue;
            ++centre;
            if (s->format == GAL_FMT_X8R8G8B8 || (pixel >> 24)) ++visible;
        }
    }
    trace_hex("gal: whd-source=", s->physical);
    trace_hex("gal: whd-rgb=", rgb);
    trace_hex("gal: centre-rgb=", centre);
    trace_hex("gal: centre-alpha-rgb=", visible);
}

/* Count non-black source pixels in the source rectangle and report the
 * resolved destination rectangle.  This is intentionally CPU-only and
 * bounded to the registered surface: no fb0-wide scan, no inferred pixels,
 * and no host-drawn output.  It makes future traces distinguish an upstream
 * empty/black HMI surface from a downstream clip/blend fault. */
static gctUINT32 count_src_nonblack(const struct shim_surf *s,
                                     const struct gcsRECT *r) {
    gctUINT32 count = 0;
    int x, y;
    if (!s || !s->logical || !rect_ok(r) || s->bpp != 32) return 0;
    for (y = r->top; y < r->bottom && y < s->h; ++y) {
        if (y < 0) continue;
        for (x = r->left; x < r->right && x < s->w; ++x) {
            gctUINT32 pixel;
            struct rgba px;
            if (x < 0) continue;
            memcpy(&pixel, s->logical + (gctSIZE_T)y * s->stride +
                   (gctSIZE_T)x * 4, 4);
            if (pixel & 0x00ffffffu) {
                ++count;
            } else if (s->format == GAL_FMT_A8R8G8B8 &&
                       fetch_px(s, x, y, &px) && px.a && px.r) {
                ++count;
            }
        }
    }
    return count;
}

/* Damage-aware FilterBlitEx2 view validation. A bus reservation may
 * include synthetic padding or a guessed second page. Neither is evidence
 * of accessible memory. Require whole-row offsets and stay inside declared
 * surface storage. */
static int filter_view(struct shim_surf *v, gctUINT32 offset) {
    gctUINT32 rows;
    if (!v->logical || v->stride <= 0 || v->w <= 0 || v->h <= 0 ||
        v->w > 32768 || v->h > 32768 || v->bpp < 8 || v->bpp > 32 ||
        v->bpp % 8 || v->w * (v->bpp / 8) > v->stride ||
        (gctUINT32)v->stride > softdiv(MAX_ALLOC, (gctUINT32)v->h))
        return 0;
    rows = softdiv(offset, (gctUINT32)v->stride);
    if (rows >= (gctUINT32)v->h || rows * (gctUINT32)v->stride != offset)
        return 0;
    /* Both the CPU and the offload must address the same panned rows. */
    v->logical += offset;
    if (v->physical) v->physical += offset;
    v->h -= (int)rows;
    return 1;
}

static int intersect_rect(struct gcsRECT *r, const struct gcsRECT *limit) {
    if (r->left < limit->left) r->left = limit->left;
    if (r->top < limit->top) r->top = limit->top;
    if (r->right > limit->right) r->right = limit->right;
    if (r->bottom > limit->bottom) r->bottom = limit->bottom;
    return rect_ok(r);
}

/* ------------------------------------------------------------------ */
/* FilterBlitEx2 damage (DstSubRect) modes — NAC_GAL_FILTER_DAMAGE.    */
/* Applies only when DstSubRect is non-NULL; a NULL subrectangle keeps */
/* the legacy loose-view path and ordinary engine-clip semantics.     */
/*                                                                    */
/*   unset / "1"  WINDOW (default, generic): the translated damage    */
/*                rectangle forms a separate destination window,      */
/*                intersected only with DstRect and the destination   */
/*                surface/view bounds. The ordinary engine clip is    */
/*                NOT applied and no staleness is inferred from       */
/*                geometry. Source sampling keeps the original        */
/*                DstRect scaling.                                    */
/*   "strict"     STRICT: the same window additionally intersected    */
/*                with the engine clip; a disjoint clip yields zero   */
/*                writes. Control for the hardware question below.    */
/*   "0" / other  OFF (legacy): DstSubRect ignored entirely, loose    */
/*                views/fallback binding, ordinary clip applies.      */
/*                                                                    */
/* Basis: W85 executed the shipped software filter path (libGAL       */
/* @0x36288d64 via @0x36289b1c) under disjoint/partial/containing     */
/* ordinary clips: it neither read nor changed the engine-clip copies */
/* (engine+0x25b8, source-zero+0x434 rel. engine) and programmed the  */
/* translated damage into a separate window at engine+0x12a8, while   */
/* the ordinary clip path (@0x362a57a4) programs engine+0x1260.      */
/* Unverified: whether a previously programmed 0x1260 constrains the */
/* 0x12a8 window in real hardware rasterization. WINDOW is therefore  */
/* the software-verified default with explicit =0 (legacy) and        */
/* =strict opt-outs; a gated pixel-readback comparison across clip    */
/* states is the remaining witness (see evidence/w86-filter-generic). */
/* ------------------------------------------------------------------ */
enum filter_damage_mode {
    FILTER_DAMAGE_OFF = 0,
    FILTER_DAMAGE_WINDOW = 1,
    FILTER_DAMAGE_STRICT = 2
};

static int filter_damage_mode(const struct gcsRECT *sub) {
    const char *opt;
    if (!sub) return FILTER_DAMAGE_OFF;
    opt = getenv("NAC_GAL_FILTER_DAMAGE");
    if (!opt || !strcmp(opt, "1")) return FILTER_DAMAGE_WINDOW;
    if (!strcmp(opt, "strict")) return FILTER_DAMAGE_STRICT;
    return FILTER_DAMAGE_OFF;          /* "0" and unknown values: legacy */
}

/* Separate filter destination window (never the ordinary engine clip
 * unless strict): translated = DstRect origin + DstSubRect corners
 * (stock fallback @0x36289b1c adds left/top to both corners), then
 * intersect with DstRect and the destination view bounds
 * [0,w) x [0,h). Returns 0 (zero writes) when any intersection is
 * empty or either input rectangle is invalid. */
static int filter_window(const struct shim_surf *dst,
                         const struct gcsRECT *dst_rect,
                         const struct gcsRECT *sub_rect, int strict,
                         struct gcsRECT *out) {
    struct gcsRECT bounds = { 0, 0, dst->w, dst->h };
    struct gcsRECT win;
    /* Validate first: rect_ok bounds every coordinate to [0,32768], so
     * the translated sums below cannot overflow. */
    if (!rect_ok(dst_rect) || !rect_ok(sub_rect)) return 0;
    if (dst->w <= 0 || dst->h <= 0) return 0;
    win.left = dst_rect->left + sub_rect->left;
    win.top = dst_rect->top + sub_rect->top;
    win.right = dst_rect->left + sub_rect->right;
    win.bottom = dst_rect->top + sub_rect->bottom;
    if (!intersect_rect(&win, dst_rect)) return 0;
    if (!intersect_rect(&win, &bounds)) return 0;
    if (strict && g_2d.has_clip && !intersect_rect(&win, &g_2d.clip)) return 0;
    *out = win;
    return 1;
}

/* ------------------------------------------------------------------------ */
/* 1:1 compositing fast paths.                                              */
/*                                                                          */
/* The rectangle the stock pipeline spends its time in is UNSCALED: the      */
/* plugin composites the 1920x720 WHD surface 1:1 into the fb.  The generic  */
/* sampler loop at the bottom of blit_region() is exact for every format     */
/* and scale. Per-pixel format switches and software division are expensive  */
/* under emulation, especially on guest CPUs without a divide instruction.   */
/*                                                                          */
/* The paths below produce byte-identical output for the cases where that    */
/* cost is pure overhead:                                                   */
/*                                                                          */
/*   - unscaled: the sampler's softdiv((a*sw), orig_dw) is the identity, so  */
/*     the source/destination indices are plain offsets;                     */
/*   - A8R8G8B8 / X8R8G8B8 (the only 32-bit pair the plugin hands over):     */
/*     one 32-bit word per pixel, with the format switch resolved once per   */
/*     row instead of once per pixel; and                                    */
/*   - genuinely scaled rectangles: both axes are walked                    */
/*     incrementally (floor(a*sw/span) advances by sw/span plus a carry)     */
/*     instead of divided per pixel, with the same floor() result.           */
/* ------------------------------------------------------------------------ */

/* Incremental replacement for softdiv((base + x) * step, span): the exact
 * floor() the sampler loop computes, without one division per column.
 * q = step/span and r = step%span are fixed per blit; each column adds r to
 * the running remainder and q (+1 on carry) to the index, so the sequence is
 *   idx(x) = floor((base + x) * step / span)
 * for every x (0 <= base, base*step < 2^31 — dr/rect coordinates are bounded
 * by rect_ok()).  rem + r < 2*span, so one subtraction always suffices. */
struct srcwalk {
    gctUINT32 step, span, q, r, rem;
    int idx;
};

static void srcwalk_init(struct srcwalk *w, int step, int span) {
    w->step = (gctUINT32)step;
    w->span = (gctUINT32)span;
    w->q = softdiv(w->step, w->span);
    w->r = w->step - w->q * w->span;
    w->rem = 0;
    w->idx = 0;
}

static void srcwalk_row(struct srcwalk *w, int base) {
    gctUINT32 prod = (gctUINT32)base * w->step;
    w->idx = (int)softdiv(prod, w->span);
    w->rem = prod - (gctUINT32)w->idx * w->span;
}

/* Index for the current column, then advance one column. */
static int srcwalk_take(struct srcwalk *w) {
    int cur = w->idx;
    w->rem += w->r;
    w->idx += (int)w->q;
    if (w->rem >= w->span) { w->rem -= w->span; w->idx++; }
    return cur;
}

/* The two formats whose memory image is one 32-bit word in the same byte
 * order (b3 = A or X, b2 = R, b1 = G, b0 = B).  212 carries a real alpha
 * byte; 211 is opaque whatever its padding byte holds. */
static int gal_word_argb(int fmt) {
    return fmt == GAL_FMT_X8R8G8B8 || fmt == GAL_FMT_A8R8G8B8;
}

/* X8 padding and opaque A8 alpha both land in the high byte. Use aligned
 * word accesses on the little-endian guest, including buffers imported from
 * outside libGAL. Keep forward pixel order for overlapping surface views. */
static void copy_opaque_argb_row(unsigned char *dst, const unsigned char *src,
                                 int pixels) {
#if __BYTE_ORDER__ == __ORDER_LITTLE_ENDIAN__
    if ((((gal_uintptr)src | (gal_uintptr)dst) & 3u) == 0) {
        typedef gctUINT32 alias_word __attribute__((may_alias));
        const alias_word *in = (const alias_word *)src;
        alias_word *out = (alias_word *)dst;
        for (; pixels >= 4; pixels -= 4, in += 4, out += 4) {
            out[0] = in[0] | 0xff000000u;
            out[1] = in[1] | 0xff000000u;
            out[2] = in[2] | 0xff000000u;
            out[3] = in[3] | 0xff000000u;
        }
        for (; pixels > 0; --pixels)
            *out++ = *in++ | 0xff000000u;
        return;
    }
#endif
    for (; pixels > 0; --pixels, src += 4, dst += 4)
        store_u32(dst, load_u32(src) | 0xff000000u);
}

/* One source-over pixel of the A8R8G8B8/X8R8G8B8 pair.
 *
 * Arithmetic is blend_px() + store_px() with the format switches folded away:
 *   - an opaque composite (X8R8G8B8 source, or blending disabled) stores the
 *     source word with 0xff on top for an X8R8G8B8 destination (store_px)
 *     and, for an A8R8G8B8 destination, with the fetched alpha on top — which
 *     is the source's own byte when the source has one (keep_top) and 255
 *     when the source is X8R8G8B8;
 *   - alpha 0 leaves the destination untouched (blend_px returns early);
 *   - alpha 255 stores the source word, whose top byte is already 255;
 *   - otherwise straight / premultiplied source-over exactly as blend_px().
 * keep_top is only set for an A8R8G8B8 destination fed by an A8R8G8B8
 * source: every other combination writes 0xff in the top byte. */
static void blend_word_argb(int src_real_alpha, int keep_top, int straight,
                            int opacity,
                            const unsigned char *sp, unsigned char *dp) {
    gctUINT32 sv, dv, out;
    int a, r, g, b;
    sv = load_u32(sp);
    if (!src_real_alpha && opacity == 255) {
        store_u32(dp, keep_top ? sv : (sv | 0xff000000u));
        return;
    }
    a = src_real_alpha ? (int)(sv >> 24) : 255;
    if (opacity != 255) a = a * opacity / 255;
    if (a >= 255) {
        store_u32(dp, sv | 0xff000000u);      /* top byte is already 0xff */
        return;
    }
    if (a <= 0) return;
    dv = load_u32(dp);
    r = (int)((dv >> 16) & 0xff);
    g = (int)((dv >>  8) & 0xff);
    b = (int)(dv & 0xff);
    if (straight) {
        int sr = (int)((sv >> 16) & 0xff);
        int sg = (int)((sv >>  8) & 0xff);
        int sb = (int)(sv & 0xff);
        r = (sr * a + r * (255 - a)) / 255;
        g = (sg * a + g * (255 - a)) / 255;
        b = (sb * a + b * (255 - a)) / 255;
    } else {
        /* Match blend_px: truncate each premultiplied term separately. */
        int sr = (int)((sv >> 16) & 0xff);
        int sg = (int)((sv >>  8) & 0xff);
        int sb = (int)(sv & 0xff);
        if (opacity != 255) {
            sr = sr * opacity / 255;
            sg = sg * opacity / 255;
            sb = sb * opacity / 255;
        }
        r = sr + (r * (255 - a)) / 255;
        g = sg + (g * (255 - a)) / 255;
        b = sb + (b * (255 - a)) / 255;
    }
    out = 0xff000000u | ((gctUINT32)r << 16) |
          ((gctUINT32)g << 8) | (gctUINT32)b;
    store_u32(dp, out);
}

/* One 1:1 row band.  The caller has already proved the whole band is inside
 * both registered widths, so store_px()'s column clamp cannot fire here.
 * The per-pixel alpha/blend-mode switches are hoisted out of the loops: each
 * row runs one specialized loop with the same arithmetic as blend_px() /
 * store_px() (including the straight formula / 255 and the 255 - a inverse
 * factor).  The 1:1 compositor band is the hottest TCG loop, so avoiding the
 * per-pixel format branches there is worth the extra code. */
static void blit_band_argb(struct shim_surf *src, struct shim_surf *dst,
                           int sx0, int sy0, int dx0, int dy0, int dw, int dh,
                           int straight, int opacity) {
    int src_a8 = (src->format == GAL_FMT_A8R8G8B8);
    int src_alpha = src_a8 && g_2d.alpha_enable;
    int keep_top = src_a8 && (dst->format == GAL_FMT_A8R8G8B8);
    int x, y;
    /* During a layer fade opacity is 1..254 and alpha is enabled.
     * Avoid generic format dispatch for each source and destination pixel. */
    if (opacity != 255) {
        for (y = 0; y < dh; y++) {
            const unsigned char *sp = src->logical +
                (gctSIZE_T)(sy0 + y) * src->stride + (gctSIZE_T)sx0 * 4;
            unsigned char *dp = dst->logical +
                (gctSIZE_T)(dy0 + y) * dst->stride + (gctSIZE_T)dx0 * 4;
            for (x = 0; x < dw; x++, sp += 4, dp += 4)
                blend_word_argb(src_alpha, keep_top, straight, opacity, sp, dp);
        }
        return;
    }
    if (!src_alpha) {
        /* Opaque composite: copy every source word, forcing the top byte for
         * an X8R8G8B8 destination (and X8 sources), exactly store_px(). */
        for (y = 0; y < dh; y++) {
            const unsigned char *sp = src->logical +
                (gctSIZE_T)(sy0 + y) * src->stride + (gctSIZE_T)sx0 * 4;
            unsigned char *dp = dst->logical +
                (gctSIZE_T)(dy0 + y) * dst->stride + (gctSIZE_T)dx0 * 4;
            if (keep_top && src != dst &&
                span_disjoint(dp, sp, (gctSIZE_T)dw * 4)) {
                memcpy(dp, sp, (gctSIZE_T)dw * 4);
            } else if (keep_top) {
                for (x = 0; x < dw; x++, sp += 4, dp += 4)
                    store_u32(dp, load_u32(sp));
            } else {
                copy_opaque_argb_row(dp, sp, dw);
            }
        }
        return;
    }
    if (straight) {
        /* A8 source, straight source-over: alpha 0 leaves dst untouched,
         * alpha 255 stores source RGB with top 0xff, otherwise
         * (s * a + d * (255 - a)) / 255 with output alpha 255. */
        for (y = 0; y < dh; y++) {
            const unsigned char *sp = src->logical +
                (gctSIZE_T)(sy0 + y) * src->stride + (gctSIZE_T)sx0 * 4;
            unsigned char *dp = dst->logical +
                (gctSIZE_T)(dy0 + y) * dst->stride + (gctSIZE_T)dx0 * 4;
            for (x = 0; x < dw; x++, sp += 4, dp += 4) {
                gctUINT32 sv = load_u32(sp), dv, out;
                int a = (int)(sv >> 24), inv, r, g, b;
                if (a >= 255) {
                    store_u32(dp, sv | 0xff000000u);
                    continue;
                }
                if (a <= 0) continue;
                dv = load_u32(dp);
                inv = 255 - a;
                r = ((int)((sv >> 16) & 0xff) * a +
                     (int)((dv >> 16) & 0xff) * inv) / 255;
                g = ((int)((sv >>  8) & 0xff) * a +
                     (int)((dv >>  8) & 0xff) * inv) / 255;
                b = ((int)(sv & 0xff) * a +
                     (int)(dv & 0xff) * inv) / 255;
                out = 0xff000000u | ((gctUINT32)r << 16) |
                      ((gctUINT32)g << 8) | (gctUINT32)b;
                store_u32(dp, out);
            }
        }
    } else {
        /* Premultiplied source: out = s + d * (255 - a) / 255. */
        for (y = 0; y < dh; y++) {
            const unsigned char *sp = src->logical +
                (gctSIZE_T)(sy0 + y) * src->stride + (gctSIZE_T)sx0 * 4;
            unsigned char *dp = dst->logical +
                (gctSIZE_T)(dy0 + y) * dst->stride + (gctSIZE_T)dx0 * 4;
            for (x = 0; x < dw; x++, sp += 4, dp += 4) {
                gctUINT32 sv = load_u32(sp), dv, out;
                int a = (int)(sv >> 24), inv, r, g, b;
                if (a >= 255) {
                    store_u32(dp, sv | 0xff000000u);
                    continue;
                }
                if (a <= 0) continue;
                dv = load_u32(dp);
                inv = 255 - a;
                r = (int)((sv >> 16) & 0xff) +
                    ((int)((dv >> 16) & 0xff) * inv) / 255;
                g = (int)((sv >>  8) & 0xff) +
                    ((int)((dv >>  8) & 0xff) * inv) / 255;
                b = (int)(sv & 0xff) + ((int)(dv & 0xff) * inv) / 255;
                out = 0xff000000u | ((gctUINT32)r << 16) |
                      ((gctUINT32)g << 8) | (gctUINT32)b;
                store_u32(dp, out);
            }
        }
    }
}

/* The same word pipeline for a scaled (nearest-neighbour) band: the source
 * column comes from srcwalk, everything else is the 1:1 path. */
static void blit_band_argb_scaled(struct shim_surf *src, struct shim_surf *dst,
                                  const struct gcsRECT *sr, const struct gcsRECT *dr,
                                  int dw, int dh, int sw, int sh,
                                  int orig_dw, int orig_dh,
                                  const struct gcsRECT *dr_in, int straight, int opacity) {
    int src_a8 = (src->format == GAL_FMT_A8R8G8B8);
    int src_alpha = src_a8 && g_2d.alpha_enable;
    int keep_top = src_a8 && (dst->format == GAL_FMT_A8R8G8B8);
    struct srcwalk start, wy;
    int x, y;
    srcwalk_init(&start, sw, orig_dw);
    srcwalk_row(&start, dr->left - dr_in->left);
    srcwalk_init(&wy, sh, orig_dh);
    srcwalk_row(&wy, dr->top - dr_in->top);
    for (y = 0; y < dh; y++) {
        struct srcwalk wx = start;
        int sy = sr->top + srcwalk_take(&wy);
        const unsigned char *srow = src->logical +
            (gctSIZE_T)sy * src->stride + (gctSIZE_T)sr->left * 4;
        unsigned char *dp = dst->logical +
            (gctSIZE_T)(dr->top + y) * dst->stride + (gctSIZE_T)dr->left * 4;
        for (x = 0; x < dw; x++, dp += 4)
            blend_word_argb(src_alpha, keep_top, straight, opacity,
                            srow + (gctSIZE_T)srcwalk_take(&wx) * 4, dp);
    }
}

/* Blit one source rect into one destination rect (scaled, clipped, blended).
 * This is the whole 2D pipeline: the plugin records state with the setters
 * and executes with Blit/FilterBlitEx2, then presents with its own
 * FBIOPAN_DISPLAY on the real /dev/fb0. */
/* ------------------------------------------------------------------------ */
/* Optional host-side 2D offload ("nac-gal2d" MMIO window).                  */
/*                                                                          */
/* The rectangles below (solid fill, 1:1 same-format copy, straight /      */
/* premultiplied source-over with optional global opacity, and nearest-     */
/* neighbour scaled draws) are the whole cost of winston's compositing, and */
/* executing them pixel-by-pixel inside emulated ARMv7 TCG is the UI        */
/* bottleneck.  The emulator's `nac-gal2d` device (hw/misc/nac-gal2d.c,      */
/* added by tools/patches/qemu-11.1.4-nac-gal2d.patch, mapped at 0x0204c000  */
/* in the i.MX6 AIPS-1 hole) performs exactly these rectangles straight on   */
/* guest RAM at host speed.  VERSION 3 adds commands 4/5 (global opacity,   */
/* premultiplied source-over, scaled sampling); older devices cleanly fall  */
/* back to the software loop.                                               */
/*                                                                          */
/* This library never maps or opens anything: it consumes an ALREADY-MAPPED  */
/* 4 KiB window handed to it in the environment by the runtime lane          */
/* (NAC_GAL2D_MMIO=<hex guest virtual address of the mapping>), so the ABI    */
/* stays "no open/ioctl/mmap/close imports".  The first use probes MAGIC;    */
/* anything unexpected (no variable, bad hex, wrong magic, a command the     */
/* device refuses) permanently or per-blit falls back to the software loop    */
/* below, which then produces byte-identical pixels.                         */
/*                                                                          */
/* Offload preconditions (all checked every time):                          */
/*   - the window is mapped and answers MAGIC;                              */
/*   - the DESTINATION carries a REAL bus address the plugin handed in       */
/*     (phys_size == 0).  A synthetic 0x60000000-space address is a shim     */
/*     invention with no guest memory behind it; blitting "there" would      */
/*     paint nothing, so those surfaces keep the software path;              */
/*   - the SOURCE either carries a real bus address (phys_size == 0) or is a */
/*     wl_shm client surface (phys_size != 0: a logical mmap whose 4 KiB     */
/*     pages are NOT physically contiguous, so it has no bus address at all).*/
/*     For the latter the library uses the VERSION 2 GAL2D_FLAG_SRC_GVA      */
/*     path: it fault-touches one byte per 4 KiB source page (so winston's   */
/*     demand-paged PTEs are all present before the command) and hands the   */
/*     device the LOGICAL address, which the device translates page by page  */
/*     through the vCPU page tables.  This is the majority of real client    */
/*     traffic - with the physical-only rule, 100% of wl_shm blits stayed in */
/*     the software loop;                                                     */
/*   - the rectangle is inside both surfaces' registered width, with         */
/*     matching bytes per pixel (4 for blends; VERSION 3 also permits       */
/*     nearest-neighbour scaling with the exact srcwalk fixed-point math);  */
/*   - the device reports OK and the pixel count it painted.                 */
/* ------------------------------------------------------------------------ */

#define GAL2D_MAGIC   0x4e414732u          /* "NAG2" */
#define GAL2D_R_MAGIC       0x00u
#define GAL2D_R_VERSION     0x04u
#define GAL2D_R_CMD         0x08u
#define GAL2D_R_STATUS      0x0cu
#define GAL2D_R_PIXELS      0x10u
#define GAL2D_R_WIDTH       0x14u
#define GAL2D_R_HEIGHT      0x18u
#define GAL2D_R_DST_ADDR    0x1cu
#define GAL2D_R_DST_STRIDE  0x20u
#define GAL2D_R_SRC_ADDR    0x24u
#define GAL2D_R_SRC_STRIDE  0x28u
#define GAL2D_R_FILL_COLOR  0x2cu
#define GAL2D_R_SRC_ALPHA   0x30u
#define GAL2D_R_BPP         0x34u
#define GAL2D_R_FLAGS       0x38u          /* VERSION >= 2 */

/* R_FLAGS bits (VERSION 2).  Writing 0 keeps the VERSION 1 ABI exactly: an
 * older device never looks at 0x38, and this library only sets the flag when
 * it has read VERSION >= 2 from the window. */
#define GAL2D_FLAG_SRC_GVA   1u
#define GAL2D_VERSION_GVA    2u
/* VERSION 3 adds global-opacity / premultiplied blends and nearest-neighbour
 * scaled draws through commands 4/5.  It reuses the otherwise unused bits of
 * SRC_ALPHA/BPP/FILL_COLOR/FLAGS so the command/register ABI and the QEMU
 * device VMState stay byte-identical for the old commands 1..3. */
#define GAL2D_VERSION_EXT    3u
#define GAL2D_FLAG_SCALED    0x80000000u
#define GAL2D_ALPHA_SRC_OPAQUE 0x00000100u
#define GAL2D_ALPHA_KEEP_TOP   0x00000200u

#define GAL2D_PAGE_BYTES     4096u         /* guest page = source translate unit */

#define GAL2D_CMD_FILL        1u
#define GAL2D_CMD_BLIT_COPY   2u
#define GAL2D_CMD_BLIT_BLEND  3u
#define GAL2D_CMD_BLIT_BLEND_OPACITY 4u
#define GAL2D_CMD_BLIT_BLEND_PREMULT 5u

#define GAL2D_STATUS_OK       0u
#define GAL2D_STATUS_EPARAM   1u
#define GAL2D_STATUS_EBOUNDS  2u
#define GAL2D_STATUS_ENOTSUP  3u
#define GAL2D_R_BATCH         0x3cu
#define GAL2D_BATCH_MAGIC     0x42415431u
#define GAL2D_SLOTS           16u

/* BAT1: little-endian head/count followed by CMD + WIDTH through FLAGS.
 * One synchronous producer under eng_lock. No pointers survive a GAL call. */
struct gal2d_desc {
    gctUINT32 cmd, w, h, dst, dstride, src, sstride, color, alpha, bpp, flags;
};
struct gal2d_ring {
    gctUINT32 head, count;
    struct gal2d_desc slots[GAL2D_SLOTS];
};
static struct gal2d_ring g_ring;
static int g_batch_enabled;

/* The window address is a 32-bit guest value.  On a 64-bit host the cast is
 * exact only when the page really is below 4 GiB; a host test that cannot map
 * there (Darwin arm64 reserves the first 4 GiB) supplies the translation.
 * The guest build never defines NAC_GAL2D_HOST_TEST. */
#ifdef NAC_GAL2D_HOST_TEST
extern volatile gctUINT32 *nac_gal2d_host_window(gctUINT32 addr);
#else
#define nac_gal2d_host_window(addr) ((volatile gctUINT32 *)(gal_uintptr)(addr))
#endif

static volatile gctUINT32 *g_gal2d;      /* register window, or 0          */
static int g_gal2d_state = -1;           /* -1 unprobed, 0 absent, 1 usable */
static gctUINT32 g_gal2d_version;        /* R_VERSION read at probe time   */
static int g_gal2d_ext = -1;             /* -1 probe, 0 unsupported, 1 ok  */
static int g_gal2d_reported;

/* Shadow of the last value written to each parameter register.  The device
 * keeps register state across commands, so a rectangle that repeats a width,
 * stride, format or flag does not need to rewrite those MMIO words under TCG;
 * only a changed field is stored, and CMD is always written last to trigger
 * the command.  The status/pixels registers are never cached. */
static struct {
    gctUINT32 width, height, bpp;
    gctUINT32 dst_addr, dst_stride;
    gctUINT32 src_addr, src_stride;
    gctUINT32 src_alpha, flags, fill_color;
} g_gal2d_cregs;
static int g_gal2d_cache_valid;

/* Opt-in hit-rate telemetry: NAC_GAL2D_STATS=1.  Unset (the default) costs
 * one cached getenv on the first classified blit and then a single flag
 * test; no counters, no writes.  Live runs use the periodic line to see
 * which remaining rectangles still fall back to the TCG software loop. */
#define GAL2D_STATS_PERIOD  256u
#define GAL2D_STATS_MAXLOG  32u
static int g_gal2d_stats = -1;           /* -1 unprobed, 0 off, 1 on */
static gctUINT32 g_gal2d_st_hit, g_gal2d_st_copy, g_gal2d_st_blend;
static gctUINT32 g_gal2d_st_sw, g_gal2d_st_premult, g_gal2d_st_fmt;
static gctUINT32 g_gal2d_st_scale, g_gal2d_st_overlap, g_gal2d_st_gva;
static gctUINT32 g_gal2d_st_status, g_gal2d_st_cache, g_gal2d_st_dst;
static gctUINT32 g_gal2d_st_mmio, g_gal2d_st_ops, g_gal2d_st_logs;
static gctUINT32 g_gal2d_st_fmt_copy, g_gal2d_st_fmt_composite;
static gctUINT32 g_gal2d_st_formats[16];
static unsigned g_gal2d_st_format_count;
static unsigned g_gal2d_st_alpha_seen;
static int g_layer_alpha = -1;
/* Opt-in per-blit compositor diagnostic: NAC_GAL2D_LAYER_TRACE=1.  Default
 * off.  Live S1/W27/W25 logs never recorded Winston surface map/visibility
 * or per-layer source pixels, so this is the bounded offline-capable probe
 * for a black centre after requestShow. */
#define GAL2D_LAYER_TRACE_MAXLOG 1024u
static int g_layer_trace = -1;
static gctUINT32 g_layer_trace_logs;

static int gal2d_stats_on(void) {
    const char *env;
    if (g_gal2d_stats >= 0) return g_gal2d_stats;
    env = getenv("NAC_GAL2D_STATS");
    g_gal2d_stats = (env && env[0] == '1' && env[1] == '\0') ? 1 : 0;
    return g_gal2d_stats;
}

static void gal2d_stats_put_u32(char *buf, int *p, gctUINT32 v) {
    char tmp[10];
    int n = 0;
    if (!v) {
        buf[(*p)++] = '0';
        return;
    }
    while (v) {
        gctUINT32 q = softdiv(v, 10u);
        tmp[n++] = (char)('0' + (int)(v - q * 10u));
        v = q;
    }
    while (n) buf[(*p)++] = tmp[--n];
}

static void gal2d_stats_put_kv(char *buf, int *p, const char *key, gctUINT32 v) {
    while (*key) buf[(*p)++] = *key++;
    buf[(*p)++] = '=';
    gal2d_stats_put_u32(buf, p, v);
    buf[(*p)++] = ' ';
}

static void gal2d_stats_put_hex32(char *buf, int *p, gctUINT32 v) {
    static const char hex[] = "0123456789abcdef";
    int i, started = 0;
    buf[(*p)++] = '0';
    buf[(*p)++] = 'x';
    for (i = 28; i >= 0; i -= 4) {
        unsigned d = (unsigned)((v >> i) & 0xfu);
        if (d || started || i == 0) {
            buf[(*p)++] = hex[d];
            started = 1;
        }
    }
}

static void gal2d_stats_put_kv_hex(char *buf, int *p, const char *key,
                                  gctUINT32 v) {
    while (*key) buf[(*p)++] = *key++;
    buf[(*p)++] = '=';
    gal2d_stats_put_hex32(buf, p, v);
    buf[(*p)++] = ' ';
}

static void gal2d_stats_emit(void) {
    char buf[320];
    int p = 0;
    const char *hdr = "NAC_GAL2D_STATS ";
    if (g_gal2d_st_logs >= GAL2D_STATS_MAXLOG) return;
    while (*hdr) buf[p++] = *hdr++;
    gal2d_stats_put_kv(buf, &p, "hit", g_gal2d_st_hit);
    gal2d_stats_put_kv(buf, &p, "copy", g_gal2d_st_copy);
    gal2d_stats_put_kv(buf, &p, "blend", g_gal2d_st_blend);
    gal2d_stats_put_kv(buf, &p, "sw", g_gal2d_st_sw);
    gal2d_stats_put_kv(buf, &p, "premult", g_gal2d_st_premult);
    gal2d_stats_put_kv(buf, &p, "format-conv", g_gal2d_st_fmt);
    gal2d_stats_put_kv(buf, &p, "scale", g_gal2d_st_scale);
    gal2d_stats_put_kv(buf, &p, "overlap", g_gal2d_st_overlap);
    gal2d_stats_put_kv(buf, &p, "gva-miss", g_gal2d_st_gva);
    gal2d_stats_put_kv(buf, &p, "status-err", g_gal2d_st_status);
    gal2d_stats_put_kv(buf, &p, "dst-miss", g_gal2d_st_dst);
    gal2d_stats_put_kv(buf, &p, "mmio-absent", g_gal2d_st_mmio);
    gal2d_stats_put_kv(buf, &p, "mmio-cache-skip", g_gal2d_st_cache);
    gal2d_stats_put_kv(buf, &p, "format-copy", g_gal2d_st_fmt_copy);
    gal2d_stats_put_kv(buf, &p, "format-composite", g_gal2d_st_fmt_composite);
    buf[p - 1] = '\n';
    write(2, buf, (unsigned)p);
    g_gal2d_st_logs++;
}

static void gal2d_stats_tick(void) {
    if (!gal2d_stats_on()) return;
    g_gal2d_st_ops++;
    if (g_gal2d_st_ops == 1u ||
        (g_gal2d_st_ops % GAL2D_STATS_PERIOD) == 0u)
        gal2d_stats_emit();
}

static void gal2d_stats_hit(gctUINT32 cmd) {
    if (!gal2d_stats_on()) return;
    g_gal2d_st_hit++;
    if (cmd == GAL2D_CMD_BLIT_BLEND ||
        cmd == GAL2D_CMD_BLIT_BLEND_OPACITY ||
        cmd == GAL2D_CMD_BLIT_BLEND_PREMULT) g_gal2d_st_blend++;
    else g_gal2d_st_copy++;
    gal2d_stats_tick();
}

static void gal2d_stats_miss(gctUINT32 *bucket) {
    if (!gal2d_stats_on()) return;
    g_gal2d_st_sw++;
    if (bucket) (*bucket)++;
    gal2d_stats_tick();
}

/* Also emit each observed format pair once per path. The historical total
 * counts both composite fallback and readback copies. */
static void gal2d_stats_format(const struct shim_surf *src,
                               const struct shim_surf *dst, int copy_pixels) {
    gctUINT32 key = ((gctUINT32)src->format << 17) |
                    ((gctUINT32)dst->format << 1) | (gctUINT32)copy_pixels;
    unsigned i;
    char buf[192];
    int p = 0;
    const char *hdr = copy_pixels ? "NAC_GAL2D_FORMAT path=copy-pixels " :
                                    "NAC_GAL2D_FORMAT path=composite ";
    if (copy_pixels) g_gal2d_st_fmt_copy++;
    else g_gal2d_st_fmt_composite++;
    gal2d_stats_miss(&g_gal2d_st_fmt);
    for (i = 0; i < g_gal2d_st_format_count; i++) {
        if (g_gal2d_st_formats[i] == key) return;
    }
    if (i == sizeof(g_gal2d_st_formats) / sizeof(g_gal2d_st_formats[0])) return;
    g_gal2d_st_formats[g_gal2d_st_format_count++] = key;
    while (*hdr) buf[p++] = *hdr++;
    gal2d_stats_put_kv(buf, &p, "src", src->format);
    gal2d_stats_put_kv(buf, &p, "dst", dst->format);
    gal2d_stats_put_kv(buf, &p, "src-stride", src->stride);
    gal2d_stats_put_kv(buf, &p, "dst-stride", dst->stride);
    buf[p - 1] = '\n';
    write(2, buf, (unsigned)p);
}

static void gal2d_stats_layer_alpha(int opacity, int straight) {
    unsigned kind = 1u << ((opacity == 0 ? 0 : opacity == 255 ? 2 : 1) * 2 +
                           !straight);
    const char *hdr = "NAC_GAL2D_LAYER_ALPHA ";
    char buf[80];
    int p = 0;
    if (!gal2d_stats_on() || (g_gal2d_st_alpha_seen & kind)) return;
    g_gal2d_st_alpha_seen |= kind;
    while (*hdr) buf[p++] = *hdr++;
    gal2d_stats_put_kv(buf, &p, "opacity", opacity);
    gal2d_stats_put_kv(buf, &p, "premultiplied", !straight);
    buf[p - 1] = '\n';
    write(2, buf, (unsigned)p);
}

static int gal2d_layer_trace_on(void) {
    const char *env;
    if (g_layer_trace >= 0) return g_layer_trace;
    env = getenv("NAC_GAL2D_LAYER_TRACE");
    g_layer_trace = (env && env[0] == '1' && env[1] == '\0') ? 1 : 0;
    return g_layer_trace;
}

/* Sparse RGB occupancy of a rectangle.  A black centre after requestShow is
 * either an empty/unmapped source, a skipped blit, or a dest that never
 * received those pixels; src_nz/dst_nz distinguish those cases. */
static gctUINT32 gal2d_layer_nz(const struct shim_surf *s, int x0, int y0,
                               int w, int h) {
    int x, y, step_x, step_y;
    gctUINT32 nz = 0;
    struct rgba px;
    if (!s || !s->logical || w <= 0 || h <= 0) return 0;
    step_x = w > 16 ? w / 16 : 1;
    step_y = h > 16 ? h / 16 : 1;
    for (y = 0; y < h; y += step_y) {
        for (x = 0; x < w; x += step_x) {
            if (!fetch_px(s, x0 + x, y0 + y, &px)) continue;
            if (px.r | px.g | px.b) nz++;
        }
    }
    return nz;
}

static void gal2d_layer_trace(const struct shim_surf *src,
                              const struct shim_surf *dst,
                              const struct gcsRECT *sr, const struct gcsRECT *dr,
                              int opacity, int skip) {
    char buf[384];
    int p = 0;
    const char *hdr = "NAC_GAL2D_LAYER ";
    int sw, sh, dw, dh;
    if (!gal2d_layer_trace_on() || g_layer_trace_logs >= GAL2D_LAYER_TRACE_MAXLOG)
        return;
    if (!src || !dst || !sr || !dr) return;
    sw = sr->right - sr->left;
    sh = sr->bottom - sr->top;
    dw = dr->right - dr->left;
    dh = dr->bottom - dr->top;
    while (*hdr) buf[p++] = *hdr++;
    gal2d_stats_put_kv(buf, &p, "src", (gctUINT32)src->format);
    gal2d_stats_put_kv(buf, &p, "dst", (gctUINT32)dst->format);
    gal2d_stats_put_kv(buf, &p, "sw", (gctUINT32)sw);
    gal2d_stats_put_kv(buf, &p, "sh", (gctUINT32)sh);
    gal2d_stats_put_kv(buf, &p, "dx", (gctUINT32)dr->left);
    gal2d_stats_put_kv(buf, &p, "dy", (gctUINT32)dr->top);
    gal2d_stats_put_kv(buf, &p, "dw", (gctUINT32)dw);
    gal2d_stats_put_kv(buf, &p, "dh", (gctUINT32)dh);
    gal2d_stats_put_kv(buf, &p, "opacity", (gctUINT32)opacity);
    gal2d_stats_put_kv(buf, &p, "alpha", (gctUINT32)g_2d.alpha_enable);
    gal2d_stats_put_kv(buf, &p, "src_nz",
                       gal2d_layer_nz(src, sr->left, sr->top, sw, sh));
    gal2d_stats_put_kv(buf, &p, "dst_nz",
                       gal2d_layer_nz(dst, dr->left, dr->top, dw, dh));
    gal2d_stats_put_kv(buf, &p, "dst_fb",
                       (dst->physical && !dst->phys_size) ? 1u : 0u);
    gal2d_stats_put_kv(buf, &p, "skip", (gctUINT32)skip);
    gal2d_stats_put_kv_hex(buf, &p, "src_phys", src->physical);
    gal2d_stats_put_kv_hex(buf, &p, "dst_phys", dst->physical);
    gal2d_stats_put_kv(buf, &p, "src_syn", src->phys_size ? 1u : 0u);
    gal2d_stats_put_kv(buf, &p, "dst_syn", dst->phys_size ? 1u : 0u);
    gal2d_stats_put_kv(buf, &p, "src_w", (gctUINT32)src->w);
    gal2d_stats_put_kv(buf, &p, "src_h", (gctUINT32)src->h);
    gal2d_stats_put_kv(buf, &p, "src_own", src->owned ? 1u : 0u);
    buf[p - 1] = '\n';
    write(2, buf, (unsigned)p);
    g_layer_trace_logs++;
}

/* Winston's source-over setup (viv-output @0x12964, @0x12a1c, @0x12ad8)
 * uses the ONE/INVERSED factors (1/3), global ON or SCALE (1/2), and
 * explicitly requests source RGB premultiplication when the buffer is
 * straight. Its no-alpha path (@0x120b8) uses a different factor pair. */
static int stock_layer_alpha(int *straight) {
    int opacity;
    if (!g_2d.alpha_enable || !g_2d.src_global_color_set ||
        g_2d.src_blend_factor != 1 || g_2d.dst_blend_factor != 3 ||
        (g_2d.src_global_alpha_mode != 1 && g_2d.src_global_alpha_mode != 2))
        return 255;
    if (g_layer_alpha == -1) {
        const char *option = getenv("NAC_GAL_LAYER_ALPHA");
        g_layer_alpha = option && option[0] == '1' && option[1] == '\0';
    }
    if (!g_layer_alpha) return 255;
    *straight = g_2d.pixel_multiply_mode == 1;
    opacity = (int)(g_2d.src_global_color >> 24);
    if (opacity != 255 || !*straight)
        gal2d_stats_layer_alpha(opacity, *straight);
    return opacity;
}

/* Hex parser for the environment value (no strtoul import). */
static int gal2d_parse_hex(const char *s, gctUINT32 *out) {
    gctUINT32 v = 0;
    int digits = 0;
    if (!s) return 0;
    if (s[0] == '0' && (s[1] == 'x' || s[1] == 'X')) s += 2;
    while (*s) {
        int c = (int)*s++, d;
        if (c >= '0' && c <= '9') d = c - '0';
        else if (c >= 'a' && c <= 'f') d = c - 'a' + 10;
        else if (c >= 'A' && c <= 'F') d = c - 'A' + 10;
        else return 0;
        if (++digits > 8) return 0;
        v = (v << 4) | (gctUINT32)d;
    }
    if (!digits) return 0;
    *out = v;
    return 1;
}

/* Once per process: resolve the window and check MAGIC.  A miss disables the
 * offload for the process lifetime (the software loop stays authoritative). */
static int gal2d_usable(void) {
    const char *env;
    gctUINT32 addr = 0;
    if (g_gal2d_state >= 0) return g_gal2d_state;
    g_gal2d_state = 0;
    env = getenv("NAC_GAL2D_MMIO");
    if (!env || !gal2d_parse_hex(env, &addr) || addr < 0x1000u) return 0;
    g_gal2d = nac_gal2d_host_window(addr);
    if (g_gal2d[GAL2D_R_MAGIC / 4] != GAL2D_MAGIC) {
        g_gal2d = 0;
        return 0;
    }
    g_gal2d_version = g_gal2d[GAL2D_R_VERSION / 4];
    if (g_gal2d_version >= GAL2D_VERSION_GVA)
        trace_once("gal: gal2d v2 gva source\n");
    g_gal2d_cache_valid = 0;
    env = getenv("NAC_GAL2D_BATCH");
    g_batch_enabled = env && env[0] == '1' && !env[1] &&
        g_gal2d_version >= GAL2D_VERSION_GVA &&
        g_gal2d[GAL2D_R_BATCH / 4] == GAL2D_BATCH_MAGIC;
    g_gal2d_state = 1;
    trace_once("gal: gal2d offload active\n");
    return 1;
}

/* Fault in every 4 KiB page of a wl_shm client buffer before the device is
 * asked to read it.  The device translates source addresses through the vCPU
 * page tables, which only see PTEs the guest has already populated; winston's
 * wl_shm mappings are demand-paged, so a fresh buffer can have holes that the
 * device would (correctly) refuse with ERR_BOUNDS even though every byte the
 * rectangle touches is valid guest memory.  One byte per page is enough, and
 * it is a plain load - this library still imports no device syscall. */
static void gal2d_touch_pages(const unsigned char *base, gctUINT32 span) {
    volatile const unsigned char *p = base;
    gctUINT32 off = 0;
    while (off < span) {
        gctUINT32 step = GAL2D_PAGE_BYTES -
            ((gal_uintptr)(p + off) & (GAL2D_PAGE_BYTES - 1));
        (void)p[off];
        if (span - off <= step) break;
        off += step;
    }
}

/* Emit the witness only after synchronous completion. */
static void gal2d_completed(gctUINT32 cmd) {
    if (!g_gal2d_reported) {
        const char *report = getenv("NAC_GAL2D_WITNESS");
        static const char marker[] = "NAC_GAL2D_BLIT status=ok\n";
        g_gal2d_reported = 1;
        if (report && report[0] == '1' && report[1] == '\0')
            write(2, marker, sizeof(marker) - 1);
    }
    trace_once("gal: gal2d blit\n");
    gal2d_stats_hit(cmd);
}

static int gal2d_submit(struct gal2d_ring *q) {
    gctUINT32 i, status;
    if (!q->count || q->count > GAL2D_SLOTS || q->head >= GAL2D_SLOTS)
        return 0;
    __sync_synchronize();
    g_gal2d[GAL2D_R_BATCH / 4] = (gctUINT32)(gal_uintptr)q;
    status = g_gal2d[GAL2D_R_STATUS / 4];
    __sync_synchronize();
    if (status != GAL2D_STATUS_OK) return 0;
    for (i = 0; i < q->count; i++)
        gal2d_completed(q->slots[(q->head + i) % GAL2D_SLOTS].cmd);
    q->head = (q->head + q->count) % GAL2D_SLOTS;
    return 1;
}

/* Extended blend parameters: the packed register fields for VERSION 3
 * commands 4/5 plus the 1:1 defaults used by the original commands 1..3. */
struct gal2d_blit_opts {
    int sw, sh;             /* source rectangle extent (0 = w/h)          */
    int orig_dw, orig_dh;   /* original destination rect (0 = w/h)        */
    int ox, oy;             /* clip/damage offset into destination rect   */
    int opacity;            /* global source alpha 0..255                 */
    int src_opaque;         /* source X8 / opaque regardless of high byte */
    int keep_top;           /* preserve source high byte on opaque copy   */
    int scaled;             /* nearest-neighbour sampling (FLAGS scaled)  */
};

/* With a queue, success means staged only. Otherwise the command has
 * completed and both status and pixel count have been checked. */
static int gal2d_blit_ex(const struct shim_surf *src,
                         const struct shim_surf *dst,
                         int sx, int sy, int dx, int dy, int w, int h,
                         gctUINT32 cmd, const struct gal2d_blit_opts *opt,
                         struct gal2d_ring *q) {
    unsigned long long saddr, daddr;
    int bpp_bytes, src_gva = 0;
    int scaled = (opt && opt->scaled) ? 1 : 0;
    int sw = scaled && opt ? opt->sw : w;
    int sh = scaled && opt ? opt->sh : h;
    gctUINT32 status, pixels, span;
    gctUINT32 color_reg = 0u, alpha_reg = 255u, bpp_reg, flags_reg;

    if (!gal2d_usable()) {
        gal2d_stats_miss(&g_gal2d_st_mmio);
        return 0;
    }
    /* VERSION >= 3 devices advertise the extended commands.  Against an
     * older device, probe once with the command code itself: an old device
     * rejects cmd 4/5 with STATUS=1/3 before painting, so the first refusal
     * pins g_gal2d_ext=0 and every later blit stays on the software path. */
    if (cmd >= GAL2D_CMD_BLIT_BLEND_OPACITY &&
        g_gal2d_version < GAL2D_VERSION_EXT && g_gal2d_ext == 0)
        return 0;
    if (!src || !dst || !src->logical || !dst->logical) {
        gal2d_stats_miss(0);
        return 0;
    }
    /* Destination must be real bus memory: phys_size != 0 is the synthetic
     * shim space (nothing exists there) or a client surface, which the device
     * cannot write through its page tables. */
    if (!dst->physical || dst->phys_size) {
        gal2d_stats_miss(&g_gal2d_st_dst);
        return 0;
    }
    /* Source: a real bus address, or - VERSION 2 - the LOGICAL address of a
     * wl_shm client surface, which the device translates through the vCPU
     * page tables (see gal2d_touch_pages). */
    if (!src->physical || src->phys_size) {
        if (g_gal2d_version < GAL2D_VERSION_GVA) {
            gal2d_stats_miss(&g_gal2d_st_gva);
            return 0;
        }
        src_gva = 1;
    }
    if (sx < 0 || sy < 0 || dx < 0 || dy < 0 || w <= 0 || h <= 0 ||
        sw <= 0 || sh <= 0) {
        gal2d_stats_miss(0);
        return 0;
    }
    if (src->stride <= 0 || dst->stride <= 0) {
        gal2d_stats_miss(0);
        return 0;
    }
    if (src->w > 0 && sx + sw > src->w) {
        gal2d_stats_miss(0);
        return 0;
    }
    if (dst->w > 0 && dx + w > dst->w) {
        gal2d_stats_miss(0);
        return 0;
    }
    bpp_bytes = dst->bpp / 8;
    if (bpp_bytes < 1 || bpp_bytes > 4 || src->bpp != dst->bpp) {
        gal2d_stats_miss(&g_gal2d_st_fmt);
        return 0;
    }
    if ((cmd == GAL2D_CMD_BLIT_BLEND ||
         cmd >= GAL2D_CMD_BLIT_BLEND_OPACITY) && bpp_bytes != 4) {
        gal2d_stats_miss(&g_gal2d_st_fmt);
        return 0;
    }
    bpp_reg = (gctUINT32)bpp_bytes;
    if (cmd >= GAL2D_CMD_BLIT_BLEND_OPACITY) {
        if (!opt || opt->opacity < 0 || opt->opacity > 255) {
            gal2d_stats_miss(0);
            return 0;
        }
        if (!scaled && (sw != w || sh != h)) {
            gal2d_stats_miss(0);
            return 0;
        }
        alpha_reg = (gctUINT32)opt->opacity |
            (opt->src_opaque ? GAL2D_ALPHA_SRC_OPAQUE : 0u) |
            (opt->keep_top ? GAL2D_ALPHA_KEEP_TOP : 0u);
        flags_reg = src_gva ? GAL2D_FLAG_SRC_GVA : 0u;
        if (scaled) {
            if (sw > 16384 || sh > 16384 ||
                opt->orig_dw <= 0 || opt->orig_dh <= 0 ||
                opt->orig_dw > 0xffff || opt->orig_dh > 0xffff ||
                opt->ox < 0 || opt->oy < 0 ||
                opt->ox > 0x7fff || opt->oy > 0x7fff ||
                opt->ox + w > opt->orig_dw ||
                opt->oy + h > opt->orig_dh) {
                gal2d_stats_miss(0);
                return 0;
            }
            color_reg = (gctUINT32)sw | ((gctUINT32)sh << 16);
            alpha_reg |= (gctUINT32)opt->orig_dh << 16;
            bpp_reg |= (gctUINT32)opt->orig_dw << 16;
            flags_reg |= ((gctUINT32)opt->ox << 1) |
                         ((gctUINT32)opt->oy << 16) |
                         GAL2D_FLAG_SCALED;
        }
    } else {
        flags_reg = src_gva ? GAL2D_FLAG_SRC_GVA : 0u;
    }
    if (src_gva) {
        saddr = (unsigned long long)(gal_uintptr)src->logical
                + (unsigned long long)sy * (unsigned long long)src->stride
                + (unsigned long long)sx * (unsigned long long)bpp_bytes;
    } else {
        saddr = (unsigned long long)src->physical
                + (unsigned long long)sy * (unsigned long long)src->stride
                + (unsigned long long)sx * (unsigned long long)bpp_bytes;
    }
    daddr = (unsigned long long)dst->physical
            + (unsigned long long)dy * (unsigned long long)dst->stride
            + (unsigned long long)dx * (unsigned long long)bpp_bytes;
    /* The registers are 32-bit, so the device only ever sees the low half.
     * A GVA source is a real host pointer on a 64-bit host test and the
     * harness translates its low 32 bits back; every physical source must
     * still fit, or the truncated address could name unrelated memory. */
#ifdef NAC_GAL2D_HOST_TEST
    if ((!src_gva && saddr > 0xFFFFFFFFull) || daddr > 0xFFFFFFFFull) {
        gal2d_stats_miss(0);
        return 0;
    }
#else
    if (saddr > 0xFFFFFFFFull || daddr > 0xFFFFFFFFull) {
        gal2d_stats_miss(0);
        return 0;
    }
#endif
    if (w > 16384 || h > 16384 || sw > 16384 || sh > 16384 ||
        (unsigned long long)(sh - 1) * src->stride +
            (unsigned long long)sw * bpp_bytes >
            0x100000000ull - (gctUINT32)saddr ||
        (unsigned long long)(h - 1) * dst->stride + w * bpp_bytes >
            0x100000000ull - daddr) {
        gal2d_stats_miss(0);
        return 0;
    }
    if (scaled) {
        span = (gctUINT32)((unsigned long long)(sh - 1) *
                           (unsigned long long)src->stride +
                           (unsigned long long)sw *
                           (unsigned long long)bpp_bytes);
        if (span < (gctUINT32)(sw * bpp_bytes)) {
            gal2d_stats_miss(0);
            return 0;   /* overflow */
        }
    } else {
        span = (gctUINT32)((unsigned long long)(h - 1) *
                           (unsigned long long)src->stride +
                           (unsigned long long)w * (unsigned long long)bpp_bytes);
        if (span < (gctUINT32)(w * bpp_bytes)) {
            gal2d_stats_miss(0);
            return 0;   /* overflow */
        }
    }
    /* Device copy is a forward row memcpy.  Overlapping source/destination
     * spans stay on the software path so a same-surface blit cannot tear. */
    {
        gctUINT32 dspan = (gctUINT32)((unsigned long long)(h - 1) *
                                      (unsigned long long)dst->stride +
                                      (unsigned long long)w *
                                      (unsigned long long)bpp_bytes);
        const unsigned char *sbase = src->logical +
            (gctSIZE_T)sy * (gctSIZE_T)src->stride +
            (gctSIZE_T)sx * (gctSIZE_T)bpp_bytes;
        const unsigned char *dbase = dst->logical +
            (gctSIZE_T)dy * (gctSIZE_T)dst->stride +
            (gctSIZE_T)dx * (gctSIZE_T)bpp_bytes;
        if (dspan < (gctUINT32)(w * bpp_bytes) ||
            spans_overlap(sbase, span, dbase, dspan)) {
            gal2d_stats_miss(&g_gal2d_st_overlap);
            return 0;
        }
    }
    if (q && (q->count >= GAL2D_SLOTS || q->head >= GAL2D_SLOTS)) return 0;
    if (q && src_gva) {
        /* BAT1 snapshots all virtual sources before painting. Preserve
         * sequential semantics for a read following an overlapping write. */
        gctUINT32 i;
        for (i = 0; i < q->count; i++) {
            const struct gal2d_desc *prior =
                &q->slots[(q->head + i) % GAL2D_SLOTS];
            gctUINT32 bytes = (prior->h - 1) * prior->dstride +
                              prior->w * (prior->bpp & 7u);
            if (spans_overlap((const unsigned char *)(gal_uintptr)saddr, span,
                              dst->logical + (prior->dst - dst->physical), bytes))
                return 0;
        }
    }
    if (src_gva)
        gal2d_touch_pages((const unsigned char *)(gal_uintptr)saddr, span);

    if (q) {
        gctUINT32 slot;
        slot = (q->head + q->count) % GAL2D_SLOTS;
        q->slots[slot] = (struct gal2d_desc){
            cmd, w, h, daddr, dst->stride, saddr, src->stride,
            color_reg, alpha_reg, bpp_reg, flags_reg
        };
        q->count++;
        return 1;
    }

    /* Account for unchanged registers once per command, including refusals. */
    gctUINT32 skipped = 0;
    if (!g_gal2d_cache_valid || g_gal2d_cregs.width != (gctUINT32)w) {
        g_gal2d[GAL2D_R_WIDTH / 4]      = (gctUINT32)w;
        g_gal2d_cregs.width = (gctUINT32)w;
    } else {
        skipped++;
    }
    if (!g_gal2d_cache_valid || g_gal2d_cregs.height != (gctUINT32)h) {
        g_gal2d[GAL2D_R_HEIGHT / 4]     = (gctUINT32)h;
        g_gal2d_cregs.height = (gctUINT32)h;
    } else {
        skipped++;
    }
    if (!g_gal2d_cache_valid || g_gal2d_cregs.bpp != bpp_reg) {
        g_gal2d[GAL2D_R_BPP / 4]        = bpp_reg;
        g_gal2d_cregs.bpp = bpp_reg;
    } else {
        skipped++;
    }
    if (!g_gal2d_cache_valid || g_gal2d_cregs.dst_addr != (gctUINT32)daddr) {
        g_gal2d[GAL2D_R_DST_ADDR / 4]   = (gctUINT32)daddr;
        g_gal2d_cregs.dst_addr = (gctUINT32)daddr;
    } else {
        skipped++;
    }
    if (!g_gal2d_cache_valid ||
        g_gal2d_cregs.dst_stride != (gctUINT32)dst->stride) {
        g_gal2d[GAL2D_R_DST_STRIDE / 4] = (gctUINT32)dst->stride;
        g_gal2d_cregs.dst_stride = (gctUINT32)dst->stride;
    } else {
        skipped++;
    }
    if (!g_gal2d_cache_valid || g_gal2d_cregs.src_addr != (gctUINT32)saddr) {
        g_gal2d[GAL2D_R_SRC_ADDR / 4]   = (gctUINT32)saddr;
        g_gal2d_cregs.src_addr = (gctUINT32)saddr;
    } else {
        skipped++;
    }
    if (!g_gal2d_cache_valid ||
        g_gal2d_cregs.src_stride != (gctUINT32)src->stride) {
        g_gal2d[GAL2D_R_SRC_STRIDE / 4] = (gctUINT32)src->stride;
        g_gal2d_cregs.src_stride = (gctUINT32)src->stride;
    } else {
        skipped++;
    }
    if (scaled) {
        if (!g_gal2d_cache_valid ||
            g_gal2d_cregs.fill_color != color_reg) {
            g_gal2d[GAL2D_R_FILL_COLOR / 4] = color_reg;
            g_gal2d_cregs.fill_color = color_reg;
        } else {
            skipped++;
        }
    }
    if (!g_gal2d_cache_valid || g_gal2d_cregs.src_alpha != alpha_reg) {
        g_gal2d[GAL2D_R_SRC_ALPHA / 4]  = alpha_reg;
        g_gal2d_cregs.src_alpha = alpha_reg;
    } else {
        skipped++;
    }
    if (!g_gal2d_cache_valid || g_gal2d_cregs.flags != flags_reg) {
        if (g_gal2d_version >= GAL2D_VERSION_GVA)
        g_gal2d[GAL2D_R_FLAGS / 4]  = src_gva ? GAL2D_FLAG_SRC_GVA : 0u;
        if (flags_reg & ~GAL2D_FLAG_SRC_GVA)
            g_gal2d[GAL2D_R_FLAGS / 4] = flags_reg;
        g_gal2d_cregs.flags = flags_reg;
    } else {
        skipped++;
    }
    if (skipped && gal2d_stats_on())
        g_gal2d_st_cache += skipped;
    g_gal2d_cache_valid = 1;
    g_gal2d[GAL2D_R_CMD / 4]        = cmd;    /* triggers the device      */
    status = g_gal2d[GAL2D_R_STATUS / 4];
    pixels = g_gal2d[GAL2D_R_PIXELS / 4];
    if (status != GAL2D_STATUS_OK || pixels != (gctUINT32)(w * h)) {
        if (cmd >= GAL2D_CMD_BLIT_BLEND_OPACITY &&
            g_gal2d_version < GAL2D_VERSION_EXT &&
            (status == GAL2D_STATUS_EPARAM ||
             status == GAL2D_STATUS_ENOTSUP))
            g_gal2d_ext = 0;   /* older device: stay in software */
        trace_once("gal: gal2d refused, software path\n");
        gal2d_stats_miss(&g_gal2d_st_status);
        return 0;
    }
    if (cmd >= GAL2D_CMD_BLIT_BLEND_OPACITY)
        g_gal2d_ext = 1;
    gal2d_completed(cmd);
    return 1;
}

static int gal2d_blit(const struct shim_surf *src, const struct shim_surf *dst,
                      int sx, int sy, int dx, int dy, int w, int h,
                      gctUINT32 cmd, struct gal2d_ring *q) {
    struct gal2d_blit_opts opt;
    opt.sw = w;
    opt.sh = h;
    opt.orig_dw = w;
    opt.orig_dh = h;
    opt.ox = 0;
    opt.oy = 0;
    opt.opacity = 255;
    opt.src_opaque = 0;
    opt.keep_top = 0;
    opt.scaled = 0;
    return gal2d_blit_ex(src, dst, sx, sy, dx, dy, w, h, cmd, &opt, q);
}

static void blit_region(struct shim_surf *src, struct shim_surf *dst,
                        const struct gcsRECT *sr_in, const struct gcsRECT *dr_in,
                        const struct gcsRECT *damage, int damage_mode,
                        struct gal2d_ring *q) {
    struct gcsRECT sr = *sr_in, dr = *dr_in;
    int sw, sh, orig_dw, orig_dh, dw, dh, x, y;
    int straight = g_2d.src_alpha_mode != 2;
    int opacity;
    if (!src || !dst || !src->logical || !dst->logical) return;
    if (!rect_ok(&sr) || !rect_ok(&dr)) return;
    trace_whd_input(src);
    orig_dw = dr.right - dr.left; orig_dh = dr.bottom - dr.top;
    if (damage && damage_mode != FILTER_DAMAGE_OFF) {
        /* Separate filter window (see filter_window): source sampling
         * below still uses the ORIGINAL dr_in extent (orig_dw/orig_dh),
         * never renormalized to this window. */
        if (!filter_window(dst, dr_in, damage,
                           damage_mode == FILTER_DAMAGE_STRICT, &dr))
            return;
        trace_once("gal: filter damage bounded\n");
        trace_hex("gal: damage x0=", dr.left);
        trace_hex("gal: damage y0=", dr.top);
        trace_hex("gal: damage x1=", dr.right);
        trace_hex("gal: damage y1=", dr.bottom);
    } else if (g_2d.has_clip && !intersect_rect(&dr, &g_2d.clip)) return;
    sw = sr.right - sr.left; sh = sr.bottom - sr.top;
    dw = dr.right - dr.left; dh = dr.bottom - dr.top;
    opacity = stock_layer_alpha(&straight);
    if (opacity == 0) {
        gal2d_layer_trace(src, dst, &sr, &dr, opacity, 1);
        return;    /* Hidden layer must leave scanout intact. */
    }
    gal2d_layer_trace(src, dst, &sr, &dr, opacity, 0);
    /* Unscaled (SrcRect extent == the caller's destination extent): the
     * sampler's softdiv((a*sw), orig_dw) below is then the identity, so the
     * band collapses to plain offsets and the whole-rect fast paths apply.
     * A damage window or clip may still shrink dw/dh; dr.left/top only ever
     * move right/down from dr_in, so the offsets stay non-negative. */
    if (sw == orig_dw && sh == orig_dh) {
        int bpp_bytes = (src->bpp % 8 == 0) ? src->bpp / 8 : 0;
        int sx0 = sr.left + (dr.left - dr_in->left);
        int sy0 = sr.top  + (dr.top  - dr_in->top);
        /* fetch_px()/store_px() only clamp the column, and only when the view
         * records a width.  Both in bounds ⇒ the word path below cannot be
         * asked for a pixel either the sampler or the clamp would reject. */
        int in_bounds = (src->w <= 0 || sx0 + dw <= src->w) &&
                        (dst->w <= 0 || dr.left + dw <= dst->w);
        /* fast path: 1:1, same format, no alpha, no scaling → row memcpy */
        if (!g_2d.alpha_enable && bpp_bytes &&
            src->format == dst->format && src->bpp == dst->bpp) {
            int rowb = dw * bpp_bytes;
            /* host-side rectangle copy when the emulator's 2D device is up and
             * both surfaces live in real guest memory (see gal2d_blit) */
            if (gal2d_blit(src, dst, sx0, sy0, dr.left, dr.top, dw, dh,
                           GAL2D_CMD_BLIT_COPY, q))
                return;
            if (q) return; /* preparation cannot paint in software */
            /* gal2d_blit already classified the miss when stats are on. */
            /* Full-width rows with no horizontal offset are one contiguous
             * span in both surfaces: a single memcpy replaces the per-row
             * loop.  Any gap (stride wider than the row, or an x offset)
             * would make the copy overwrite pixels outside the rectangle. */
            if (sx0 == 0 && dr.left == 0 && rowb == src->stride &&
                src->stride == dst->stride &&
                span_disjoint(dst->logical + (gctSIZE_T)dr.top * dst->stride,
                              src->logical + (gctSIZE_T)sy0 * src->stride,
                              (gctSIZE_T)dh * (gctSIZE_T)rowb)) {
                memcpy(dst->logical + (gctSIZE_T)dr.top * dst->stride,
                       src->logical + (gctSIZE_T)sy0 * src->stride,
                       (gctSIZE_T)dh * (gctSIZE_T)rowb);
            } else {
                for (y = 0; y < dh; y++) {
                    memcpy(dst->logical + (gctSIZE_T)(dr.top + y) * dst->stride + (gctSIZE_T)dr.left * bpp_bytes,
                           src->logical + (gctSIZE_T)(sy0 + y) * src->stride + (gctSIZE_T)sx0 * bpp_bytes,
                           (gctSIZE_T)rowb);
                }
            }
            return;
        }
        /* host-side straight source-over for the unscaled case the pixel loop
         * below would blend: an A8R8G8B8 source with a real alpha byte into an
         * A8R8G8B8 or X8R8G8B8 destination.  Both destinations take the same
         * 0xff000000 | rgb output from the straight blend (X8 just discards
         * alpha), while an X8R8G8B8 source is opaque regardless of its padding
         * byte, which the device would read as alpha.  VERSION 3 also offloads
         * global opacity, premultiplied blending and X8 sources through the
         * extended commands (the old BLIT_COPY/BLEND commands stay unchanged
         * for older devices). */
        int device_blend = g_2d.alpha_enable && opacity == 255 && straight &&
            src->format == GAL_FMT_A8R8G8B8 && gal_word_argb(dst->format);
        /* Opaque X8R8G8B8 -> A8R8G8B8 onto a real framebuffer.  LCDIF
         * scanout (imx6ul_lcdif_draw_line_xrgb8888) reads only RGB; GAL2D
         * BLIT_BLEND writes dest RGB and forces dest alpha to 255 without
         * using the previous dest alpha.  On older devices BLIT_COPY matches
         * the visible result of the software path; VERSION 3 uses the exact
         * extended opaque copy that also forces the top byte to 0xff. */
        int device_copy_xrgb = opacity == 255 && bpp_bytes == 4 && in_bounds &&
            src->format == GAL_FMT_X8R8G8B8 &&
            dst->format == GAL_FMT_A8R8G8B8;
        int word_blit = bpp_bytes == 4 && in_bounds &&
            gal_word_argb(src->format) && gal_word_argb(dst->format);
        if (device_blend &&
            gal2d_blit(src, dst, sx0, sy0, dr.left, dr.top, dw, dh,
                       GAL2D_CMD_BLIT_BLEND, q))
            return;
        if (word_blit && !device_blend) {
            struct gal2d_blit_opts eopt;
            int src_a8 = src->format == GAL_FMT_A8R8G8B8;
            gctUINT32 ext_cmd = straight ? GAL2D_CMD_BLIT_BLEND_OPACITY
                                         : GAL2D_CMD_BLIT_BLEND_PREMULT;
            eopt.sw = dw;
            eopt.sh = dh;
            eopt.orig_dw = dw;
            eopt.orig_dh = dh;
            eopt.ox = 0;
            eopt.oy = 0;
            eopt.opacity = opacity;
            eopt.src_opaque = !(src_a8 && g_2d.alpha_enable);
            eopt.keep_top = src_a8 &&
                dst->format == GAL_FMT_A8R8G8B8 && !g_2d.alpha_enable;
            eopt.scaled = 0;
            if (gal2d_blit_ex(src, dst, sx0, sy0, dr.left, dr.top, dw, dh,
                              ext_cmd, &eopt, q))
                return;
        }
        if (device_copy_xrgb &&
            gal2d_blit(src, dst, sx0, sy0, dr.left, dr.top, dw, dh,
                       GAL2D_CMD_BLIT_COPY, q))
            return;
        if (q) return; /* preparation cannot paint in software */
        if (!device_blend && !device_copy_xrgb && gal2d_stats_on()) {
            if (opacity != 255)
                gal2d_stats_miss(0);  /* Layer alpha requires software blend. */
            else if (g_2d.alpha_enable && !straight)
                gal2d_stats_miss(&g_gal2d_st_premult);
            else
                gal2d_stats_format(src, dst, 0);
        } else if (device_copy_xrgb && gal2d_stats_on()) {
            /* COPY was attempted and refused; keep the software conversion
             * visible in the format-composite counter. */
            gal2d_stats_format(src, dst, 0);
        }
        /* 32-bit ARGB/BGRX word band: covers the opaque A8↔X8 conversions and
         * the straight/premultiplied source-over the pixel loop would run,
         * one 32-bit word per pixel. */
        if (bpp_bytes == 4 && in_bounds &&
            gal_word_argb(src->format) && gal_word_argb(dst->format)) {
            blit_band_argb(src, dst, sx0, sy0, dr.left, dr.top, dw, dh,
                           straight, opacity);
            return;
        }
        /* 1:1 but not a word format: the same fetch/blend pipeline with the
         * source index hoisted out of the softdiv() it would always win. */
        if (in_bounds) {
            for (y = 0; y < dh; y++) {
                for (x = 0; x < dw; x++) {
                    struct rgba px;
                    if (!fetch_px(src, sx0 + x, sy0 + y, &px))
                        return;                 /* unsupported format */
                    blend_px(dst, dr.left + x, dr.top + y, &px,
                             opacity, straight);
                }
            }
            return;
        }
    }
    if (sw != orig_dw || sh != orig_dh) {
        int sbpp = (src->bpp % 8 == 0) ? src->bpp / 8 : 0;
        if (sbpp == 4 && dst->bpp == src->bpp &&
            gal_word_argb(src->format) && gal_word_argb(dst->format)) {
            int maxsx = sr.left +
                (int)softdiv((gctUINT32)((dr.left + dw - 1 - dr_in->left) * sw),
                             (gctUINT32)orig_dw);
            int maxsy = sr.top +
                (int)softdiv((gctUINT32)((dr.top + dh - 1 - dr_in->top) * sh),
                             (gctUINT32)orig_dh);
            int ox = dr.left - dr_in->left;
            int oy = dr.top - dr_in->top;
            if ((src->w <= 0 || maxsx < src->w) &&
                (src->h <= 0 || maxsy < src->h) &&
                (dst->w <= 0 || dr.left + dw <= dst->w) &&
                sw <= 16384 && sh <= 16384 &&
                orig_dw <= 32768 && orig_dh <= 32768 &&
                ox >= 0 && oy >= 0 && ox <= 0x7fff && oy <= 0x7fff) {
                struct gal2d_blit_opts eopt;
                int src_a8 = src->format == GAL_FMT_A8R8G8B8;
                int src_opaque = !(src_a8 && g_2d.alpha_enable);
                gctUINT32 ext_cmd =
                    (straight || (src_opaque && opacity == 255)) ?
                    GAL2D_CMD_BLIT_BLEND_OPACITY :
                    GAL2D_CMD_BLIT_BLEND_PREMULT;
                eopt.sw = sw;
                eopt.sh = sh;
                eopt.orig_dw = orig_dw;
                eopt.orig_dh = orig_dh;
                eopt.ox = ox;
                eopt.oy = oy;
                eopt.opacity = opacity;
                eopt.src_opaque = src_opaque;
                eopt.keep_top = src_a8 &&
                    dst->format == GAL_FMT_A8R8G8B8 && !g_2d.alpha_enable;
                eopt.scaled = 1;
                if (gal2d_blit_ex(src, dst, sr.left, sr.top, dr.left, dr.top,
                                  dw, dh, ext_cmd, &eopt, q))
                    return;
            }
        }
    }
    if (q) return; /* preparation cannot paint in software */
    /* Scaled: walk both axes incrementally. The clipped horizontal start
     * is identical for every row, so compute its quotient/remainder once. */
    gal2d_stats_miss(&g_gal2d_st_scale);
    if (gal_word_argb(src->format) && gal_word_argb(dst->format)) {
        /* 32-bit word pipeline for A8R8G8B8/X8R8G8B8: same bound rule as the
         * 1:1 band, expressed through the sampler's own indices.  Sampled
         * columns are bounded by sr (validated above), so only the sampled
         * column extent needs the registered-width check. */
        int maxsx = sr.left +
            (int)softdiv((gctUINT32)((dr.left + dw - 1 - dr_in->left) * sw),
                         (gctUINT32)orig_dw);
        if ((src->w <= 0 || maxsx < src->w) &&
            (dst->w <= 0 || dr.left + dw <= dst->w)) {
            blit_band_argb_scaled(src, dst, &sr, &dr, dw, dh, sw, sh,
                                   orig_dw, orig_dh, dr_in, straight, opacity);
            return;
        }
    }
    {
        struct srcwalk start, wy;
        srcwalk_init(&start, sw, orig_dw);
        srcwalk_row(&start, dr.left - dr_in->left);
        srcwalk_init(&wy, sh, orig_dh);
        srcwalk_row(&wy, dr.top - dr_in->top);
        for (y = 0; y < dh; y++) {
            struct srcwalk wx = start;
            int sy = sr.top + srcwalk_take(&wy);
            for (x = 0; x < dw; x++) {
                int sx = sr.left + srcwalk_take(&wx);
                struct rgba px;
                if (!fetch_px(src, sx, sy, &px)) return;   /* unsupported format */
                blend_px(dst, dr.left + x, dr.top + y, &px, opacity, straight);
            }
        }
    }
}

/* fill_region was REMOVED 2026-12-13 (white-producer fix, slot 3
 * /tmp/w61-lvds-default-slot3): a Blit with no bound source is NOT a stock
 * pattern — both of the plugin's SetSourceGlobalColorAdvanced call sites
 * (@0x11ff4, @0x12a1c, colour 0xffffffff = mvn r1,#0) sit inside composite
 * passes that always bind a real source via SetGenericSource (the white
 * global colour multiplies the source = identity).  The shim must never
 * fabricate pixels (GOALS.md D8): a no-source Blit now no-ops with a trace
 * line instead of filling. */

/* ------------------------------------------------------------------------
 * gceSURF_FORMAT descriptor table — CLEAN DOCUMENTED REPRESENTATION.
 *
 * The shipped libGAL keeps a static table of 72 format descriptors
 * (lookup helper @0x362aa898, table base @0x3631635c; groups 100..102,
 * 200..225, 300..325, 400..416 with 3/26/26/17 entries, 100 bytes each).
 * GOALS.md §4 bars firmware-derived binaries in git, so NO firmware byte
 * blob is embedded here: every field is carried as a NAMED, documented
 * scalar (the same category of RE fact as the symbol/format-id lists in
 * notes/RE-VIV-SHIM.md) and the 100-byte descriptors are RECONSTRUCTED
 * into a writable table at load time, with the pointer words rewritten
 * to local copies.  tools/extract_gal_fmt_table.py --verify re-checks
 * every scalar against the read-only firmware table offline;
 * NAC_GAL_FMT_EXACT_HEADER=<path> compiles a build-time-generated
 * (gitignored) byte-exact table instead when the runtime lane wants
 * byte parity with the shipped descriptors.
 *
 * Documented descriptor layout (all offsets verified):
 *   +0x00 const char *name   — pointer, rewritten to a local copy
 *   +0x04 gctUINT32 format id
 *   +0x08 flags (4500 colour, 4502 index, 4507 compressed-class)
 *   +0x0c index/palette bits (8 or 9 where palettised, else 0/1)
 *   +0x10 bits per pixel                      <- used by fmt_bpp_of
 *   +0x14 1, or 4 on some compressed/planar-class entries
 *   +0x18 1 (4 on the 40x class)   +0x1c bits (repeat)   +0x20 1 (2 on 40x)
 *   +0x24..+0x2f zero
 *   +0x30 component A as u16le (bit offset, bit size), then R
 *   +0x34 components G, B
 *   +0x38 zero
 *   +0x3c duplicate of the +0x30 block (differs only for the
 *         duplicate-letter names G8R8G8B8/R8G8B8G8)
 *   +0x44 zero
 *   +0x48 equivalent base-format id (alias; 0xffffffff = none)
 *   +0x4c class scalar (verified; no derived rule; unused by the shim)
 *   +0x50 pointer to shared sub-table A — rewritten to a local copy
 *   +0x54 alias-id-class scalar (verified)   +0x58 scalar (verified)
 *   +0x5c pointer to sub-table (A, or B for 305/306) — rewritten locally
 *   +0x60 scalar (verified, 0 or 1); +0x64.. belongs to the next entry
 *
 * Component values: where the name is a plain [ARGBX]<n> chain, the
 * canonical A,R,G,B slots (X stored in the A slot, duplicate-letter
 * names in name order) are derivable and match the shipped values; the
 * remaining entries carry the verified scalars verbatim.
 *------------------------------------------------------------------------*/

#ifndef NAC_GAL_FMT_EXACT_HEADER

static const char g_fmtname_100[] = "INDEX1";
static const char g_fmtname_101[] = "INDEX4";
static const char g_fmtname_102[] = "INDEX8";
static const char g_fmtname_200[] = "A2R2G2B2";
static const char g_fmtname_201[] = "R3G3B2";
static const char g_fmtname_202[] = "A8R3G3B2";
static const char g_fmtname_203[] = "X4R4G4B4";
static const char g_fmtname_204[] = "A4R4G4B4";
static const char g_fmtname_205[] = "R4G4B4A4";
static const char g_fmtname_206[] = "X1R5G5B5";
static const char g_fmtname_207[] = "A1R5G5B5";
static const char g_fmtname_208[] = "R5G5B5A1";
static const char g_fmtname_209[] = "R5G6B5";
static const char g_fmtname_210[] = "R8G8B8";
static const char g_fmtname_211[] = "X8R8G8B8";
static const char g_fmtname_212[] = "A8R8G8B8";
static const char g_fmtname_213[] = "R8G8B8A8";
static const char g_fmtname_214[] = "G8R8G8B8";
static const char g_fmtname_215[] = "R8G8B8G8";
static const char g_fmtname_216[] = "X2R10G10B10";
static const char g_fmtname_217[] = "A2R10G10B10";
static const char g_fmtname_218[] = "X12R12G12B12";
static const char g_fmtname_219[] = "A12R12G12B12";
static const char g_fmtname_220[] = "X16R16G16B16";
static const char g_fmtname_221[] = "A16R16G16B16";
static const char g_fmtname_222[] = "A32R32G32B32";
static const char g_fmtname_223[] = "R8G8B8X8";
static const char g_fmtname_224[] = "R5G5B5X1";
static const char g_fmtname_225[] = "R4G4B4X4";
static const char g_fmtname_300[] = "A4B4G4R4";
static const char g_fmtname_301[] = "A1B5G5R5";
static const char g_fmtname_302[] = "B5G6R5";
static const char g_fmtname_303[] = "B8G8R8";
static const char g_fmtname_304[] = "B16G16R16";
static const char g_fmtname_305[] = "X8B8G8R8";
static const char g_fmtname_306[] = "A8B8G8R8";
static const char g_fmtname_307[] = "A2B10G10R10";
static const char g_fmtname_308[] = "X16B16G16R16";
static const char g_fmtname_309[] = "A16B16G16R16";
static const char g_fmtname_310[] = "B32G32R32";
static const char g_fmtname_311[] = "X32B32G32R32";
static const char g_fmtname_312[] = "A32B32G32R32";
static const char g_fmtname_313[] = "B4G4R4A4";
static const char g_fmtname_314[] = "B5G5R5A1";
static const char g_fmtname_315[] = "B8G8R8X8";
static const char g_fmtname_316[] = "B8G8R8A8";
static const char g_fmtname_317[] = "X4B4G4R4";
static const char g_fmtname_318[] = "X1B5G5R5";
static const char g_fmtname_319[] = "B4G4R4X4";
static const char g_fmtname_320[] = "B5G5R5X1";
static const char g_fmtname_321[] = "X2B10G10R10";
static const char g_fmtname_322[] = "B8G8R8_SNORM";
static const char g_fmtname_323[] = "X8B8G8R8_SNORM";
static const char g_fmtname_324[] = "A8B8G8R8_SNORM";
static const char g_fmtname_325[] = "A8B12G12R12_2_A8R8G8B8";
static const char g_fmtname_400[] = "DXT1";
static const char g_fmtname_401[] = "DXT2";
static const char g_fmtname_402[] = "DXT3";
static const char g_fmtname_403[] = "DXT4";
static const char g_fmtname_404[] = "DXT5";
static const char g_fmtname_405[] = "CXV8U8";
static const char g_fmtname_406[] = "ETC1";
static const char g_fmtname_407[] = "R11_EAC";
static const char g_fmtname_408[] = "SIGNED_R11_EAC";
static const char g_fmtname_409[] = "RG11_EAC";
static const char g_fmtname_410[] = "SIGNED_RG11_EAC";
static const char g_fmtname_411[] = "RGB8_ETC2";
static const char g_fmtname_412[] = "SRGB8_ETC2";
static const char g_fmtname_413[] = "RGB8_PUNCHTHROUGH_ALPHA1_ETC2";
static const char g_fmtname_414[] = "SRGB8_PUNCHTHROUGH_ALPHA1_ETC2";
static const char g_fmtname_415[] = "RGBA8_ETC2_EAC";
static const char g_fmtname_416[] = "SRGB8_ALPHA8_ETC2_EAC";

/* shared +0x50/+0x5c sub-table targets (16 bytes = 4 u32 scalars): */
static const unsigned char g_fmtsub_A[16] = { 0x00, 0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x02, 0x00, 0x00, 0x00, 0x03, 0x00, 0x00, 0x00 };
static const unsigned char g_fmtsub_B[16] = { 0x02, 0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x03, 0x00, 0x00, 0x00 };

/* one row per format; field order matches the layout comment above */
static const struct gal_fmt_scalar {
    gctUINT32 format;    /* +0x04 */
    gctUINT32 sub_b;     /* +0x5c selector: 1 = sub-table B (305/306) */
    gctUINT32 bits;      /* +0x10 */
    gctUINT32 flags;     /* +0x08 */
    gctUINT32 idx_bits;  /* +0x0c */
    gctUINT32 x14;       /* +0x14 */
    gctUINT32 x18;       /* +0x18 */
    gctUINT32 x1c;       /* +0x1c (bits repeat) */
    gctUINT32 x20;       /* +0x20 */
    gctUINT32 x24;       /* +0x24 (verified; 1 only on 325) */
    gctUINT32 comp_ar;   /* +0x30: A,R as u16le (offset,size) pairs */
    gctUINT32 comp_gb;   /* +0x34: G,B */
    gctUINT32 dup_ar;    /* +0x3c */
    gctUINT32 dup_gb;    /* +0x40 */
    gctUINT32 tail_id;   /* +0x48 alias or 0xffffffff */
    gctUINT32 tail_cls;  /* +0x4c */
    gctUINT32 x54;       /* +0x54 (alias-id-class scalar, verified) */
    gctUINT32 x58;       /* +0x58 (verified; 0xffffffff = none) */
    gctUINT32 x60;       /* +0x60 */
    const char *name;
} g_fmtscalar[] = {
    { 100u, 0u, 1u, 4502u, 8u, 1u, 1u, 1u, 1u, 0u, 256u, 0u, 256u, 0u, 0xFFFFFFFFu, 0xFFFFFFFFu, 102u, 0xFFFFFFFFu, 0u, g_fmtname_100 },
    { 101u, 0u, 4u, 4502u, 8u, 1u, 1u, 4u, 1u, 0u, 1024u, 0u, 1024u, 0u, 0xFFFFFFFFu, 0xFFFFFFFFu, 102u, 0xFFFFFFFFu, 0u, g_fmtname_101 },
    { 102u, 0u, 8u, 4502u, 8u, 1u, 1u, 8u, 1u, 0u, 2048u, 0u, 2048u, 0u, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0u, g_fmtname_102 },
    { 200u, 0u, 8u, 4500u, 0u, 1u, 1u, 8u, 1u, 0u, 33817094u, 33554946u, 33817094u, 33554946u, 0xFFFFFFFFu, 0xFFFFFFFFu, 204u, 0xFFFFFFFFu, 0u, g_fmtname_200 },
    { 201u, 0u, 8u, 4500u, 0u, 1u, 1u, 8u, 1u, 0u, 50659328u, 33555202u, 50659328u, 33555202u, 0xFFFFFFFFu, 0xFFFFFFFFu, 209u, 0xFFFFFFFFu, 0u, g_fmtname_201 },
    { 202u, 0u, 16u, 4500u, 0u, 1u, 1u, 16u, 1u, 0u, 50661384u, 33555202u, 50661384u, 33555202u, 0xFFFFFFFFu, 0xFFFFFFFFu, 212u, 0xFFFFFFFFu, 0u, g_fmtname_202 },
    { 203u, 0u, 16u, 4500u, 0u, 1u, 1u, 16u, 1u, 0u, 67666956u, 67109892u, 67666956u, 67109892u, 203u, 0u, 203u, 6u, 1u, g_fmtname_203 },
    { 204u, 0u, 16u, 4500u, 0u, 1u, 1u, 16u, 1u, 0u, 67634188u, 67109892u, 67634188u, 67109892u, 204u, 1u, 204u, 5u, 1u, g_fmtname_204 },
    { 205u, 0u, 16u, 4500u, 0u, 1u, 1u, 16u, 1u, 0u, 67896320u, 67372040u, 67896320u, 67372040u, 204u, 0xFFFFFFFFu, 204u, 0xFFFFFFFFu, 0u, g_fmtname_205 },
    { 206u, 0u, 16u, 4500u, 0u, 1u, 1u, 16u, 1u, 0u, 84574479u, 83887365u, 84574479u, 83887365u, 206u, 2u, 206u, 13u, 1u, g_fmtname_206 },
    { 207u, 0u, 16u, 4500u, 0u, 1u, 1u, 16u, 1u, 0u, 84541711u, 83887365u, 84541711u, 83887365u, 207u, 3u, 207u, 12u, 1u, g_fmtname_207 },
    { 208u, 0u, 16u, 4500u, 0u, 1u, 1u, 16u, 1u, 0u, 84607232u, 83952902u, 84607232u, 83952902u, 207u, 0xFFFFFFFFu, 207u, 0xFFFFFFFFu, 0u, g_fmtname_208 },
    { 209u, 0u, 16u, 4500u, 0u, 1u, 1u, 16u, 1u, 0u, 84606976u, 83887621u, 84606976u, 83887621u, 209u, 4u, 209u, 11u, 1u, g_fmtname_209 },
    { 210u, 0u, 24u, 4500u, 0u, 1u, 1u, 24u, 1u, 0u, 135266304u, 134219784u, 135266304u, 134219784u, 211u, 0xFFFFFFFFu, 211u, 0xFFFFFFFFu, 0u, g_fmtname_210 },
    { 211u, 0u, 32u, 4500u, 0u, 1u, 1u, 32u, 1u, 0u, 135301144u, 134219784u, 135301144u, 134219784u, 211u, 5u, 211u, 8u, 1u, g_fmtname_211 },
    { 212u, 0u, 32u, 4500u, 0u, 1u, 1u, 32u, 1u, 0u, 135268376u, 134219784u, 135268376u, 134219784u, 212u, 6u, 212u, 7u, 1u, g_fmtname_212 },
    { 213u, 0u, 32u, 4500u, 0u, 1u, 1u, 32u, 1u, 0u, 135792640u, 134744080u, 135792640u, 134744080u, 212u, 0xFFFFFFFFu, 212u, 0xFFFFFFFFu, 0u, g_fmtname_213 },
    { 214u, 0u, 32u, 4500u, 0u, 1u, 1u, 32u, 1u, 0u, 135266304u, 134219784u, 135266304u, 134219800u, 211u, 0xFFFFFFFFu, 211u, 0xFFFFFFFFu, 0u, g_fmtname_214 },
    { 215u, 0u, 32u, 4500u, 0u, 1u, 1u, 32u, 1u, 0u, 135266304u, 134219784u, 135266304u, 134219800u, 211u, 0xFFFFFFFFu, 211u, 0xFFFFFFFFu, 0u, g_fmtname_215 },
    { 216u, 0u, 32u, 4500u, 0u, 1u, 1u, 32u, 1u, 0u, 169116190u, 167774730u, 169116190u, 167774730u, 211u, 0xFFFFFFFFu, 211u, 0xFFFFFFFFu, 0u, g_fmtname_216 },
    { 217u, 0u, 32u, 4500u, 0u, 1u, 1u, 32u, 1u, 0u, 169083422u, 167774730u, 169083422u, 167774730u, 212u, 0xFFFFFFFFu, 212u, 0xFFFFFFFFu, 0u, g_fmtname_217 },
    { 218u, 0u, 48u, 4500u, 0u, 1u, 1u, 48u, 1u, 0u, 202935332u, 201329676u, 202935332u, 201329676u, 211u, 0xFFFFFFFFu, 211u, 0xFFFFFFFFu, 0u, g_fmtname_218 },
    { 219u, 0u, 48u, 4500u, 0u, 1u, 1u, 48u, 1u, 0u, 202902564u, 201329676u, 202902564u, 201329676u, 212u, 0xFFFFFFFFu, 212u, 0xFFFFFFFFu, 0u, g_fmtname_219 },
    { 220u, 0u, 64u, 4500u, 0u, 1u, 1u, 64u, 1u, 0u, 270569520u, 268439568u, 270569520u, 268439568u, 211u, 0xFFFFFFFFu, 211u, 0xFFFFFFFFu, 0u, g_fmtname_220 },
    { 221u, 0u, 64u, 4500u, 0u, 1u, 1u, 64u, 1u, 0u, 270536752u, 268439568u, 270536752u, 268439568u, 212u, 0xFFFFFFFFu, 212u, 0xFFFFFFFFu, 0u, g_fmtname_221 },
    { 222u, 0u, 128u, 4500u, 0u, 1u, 1u, 128u, 1u, 0u, 541073504u, 536879136u, 541073504u, 536879136u, 212u, 0xFFFFFFFFu, 212u, 0xFFFFFFFFu, 0u, g_fmtname_222 },
    { 223u, 0u, 32u, 4500u, 0u, 1u, 1u, 32u, 1u, 0u, 135825408u, 134744080u, 135825408u, 134744080u, 211u, 0xFFFFFFFFu, 211u, 0xFFFFFFFFu, 0u, g_fmtname_223 },
    { 224u, 0u, 16u, 4500u, 0u, 1u, 1u, 16u, 1u, 0u, 84640000u, 83952902u, 84640000u, 83952902u, 207u, 0xFFFFFFFFu, 207u, 0xFFFFFFFFu, 0u, g_fmtname_224 },
    { 225u, 0u, 16u, 4500u, 0u, 1u, 1u, 16u, 1u, 0u, 67929088u, 67372040u, 67929088u, 67372040u, 204u, 0xFFFFFFFFu, 204u, 0xFFFFFFFFu, 0u, g_fmtname_225 },
    { 300u, 0u, 16u, 4500u, 0u, 1u, 1u, 16u, 1u, 0u, 67109900u, 67634180u, 67109900u, 67634180u, 204u, 0xFFFFFFFFu, 204u, 0xFFFFFFFFu, 0u, g_fmtname_300 },
    { 301u, 0u, 16u, 4500u, 0u, 1u, 1u, 16u, 1u, 0u, 83886351u, 84542725u, 83886351u, 84542725u, 207u, 0xFFFFFFFFu, 207u, 0xFFFFFFFFu, 0u, g_fmtname_301 },
    { 302u, 0u, 16u, 4500u, 0u, 1u, 1u, 16u, 1u, 0u, 83886080u, 84608517u, 83886080u, 84608517u, 209u, 0xFFFFFFFFu, 209u, 0xFFFFFFFFu, 0u, g_fmtname_302 },
    { 303u, 0u, 24u, 4500u, 0u, 1u, 1u, 24u, 1u, 0u, 134217728u, 135268360u, 134217728u, 135268360u, 211u, 0xFFFFFFFFu, 211u, 0xFFFFFFFFu, 0u, g_fmtname_303 },
    { 304u, 0u, 48u, 4500u, 0u, 1u, 1u, 48u, 1u, 0u, 268435456u, 270536720u, 268435456u, 270536720u, 211u, 0xFFFFFFFFu, 211u, 0xFFFFFFFFu, 0u, g_fmtname_304 },
    { 305u, 1u, 32u, 4500u, 0u, 1u, 1u, 32u, 1u, 0u, 134252568u, 135268360u, 134252568u, 135268360u, 211u, 0xFFFFFFFFu, 211u, 8u, 1u, g_fmtname_305 },
    { 306u, 1u, 32u, 4500u, 0u, 1u, 1u, 32u, 1u, 0u, 134219800u, 135268360u, 134219800u, 135268360u, 212u, 0xFFFFFFFFu, 212u, 7u, 1u, g_fmtname_306 },
    { 307u, 0u, 32u, 4500u, 0u, 1u, 1u, 32u, 1u, 0u, 167772702u, 169085450u, 167772702u, 169085450u, 212u, 0xFFFFFFFFu, 212u, 0xFFFFFFFFu, 0u, g_fmtname_307 },
    { 308u, 0u, 64u, 4500u, 0u, 1u, 1u, 64u, 1u, 0u, 268472368u, 270536720u, 268472368u, 270536720u, 211u, 0xFFFFFFFFu, 211u, 0xFFFFFFFFu, 0u, g_fmtname_308 },
    { 309u, 0u, 64u, 4500u, 0u, 1u, 1u, 64u, 1u, 0u, 268439600u, 270536720u, 268439600u, 270536720u, 212u, 0xFFFFFFFFu, 212u, 0xFFFFFFFFu, 0u, g_fmtname_309 },
    { 310u, 0u, 96u, 4500u, 0u, 1u, 1u, 96u, 1u, 0u, 536870912u, 541073440u, 536870912u, 541073440u, 211u, 0xFFFFFFFFu, 211u, 0xFFFFFFFFu, 0u, g_fmtname_310 },
    { 311u, 0u, 128u, 4500u, 0u, 1u, 1u, 128u, 1u, 0u, 536911968u, 541073440u, 536911968u, 541073440u, 211u, 0xFFFFFFFFu, 211u, 0xFFFFFFFFu, 0u, g_fmtname_311 },
    { 312u, 0u, 128u, 4500u, 0u, 1u, 1u, 128u, 1u, 0u, 536879200u, 541073440u, 536879200u, 541073440u, 212u, 0xFFFFFFFFu, 212u, 0xFFFFFFFFu, 0u, g_fmtname_312 },
    { 313u, 0u, 16u, 4500u, 0u, 1u, 1u, 16u, 1u, 0u, 67372032u, 67896328u, 67372032u, 67896328u, 204u, 0xFFFFFFFFu, 204u, 0xFFFFFFFFu, 0u, g_fmtname_313 },
    { 314u, 0u, 16u, 4500u, 0u, 1u, 1u, 16u, 1u, 0u, 83951872u, 84608262u, 83951872u, 84608262u, 207u, 0xFFFFFFFFu, 207u, 0xFFFFFFFFu, 0u, g_fmtname_314 },
    { 315u, 0u, 32u, 4500u, 0u, 1u, 1u, 32u, 1u, 0u, 134776832u, 135792656u, 134776832u, 135792656u, 211u, 0xFFFFFFFFu, 211u, 0xFFFFFFFFu, 0u, g_fmtname_315 },
    { 316u, 0u, 32u, 4500u, 0u, 1u, 1u, 32u, 1u, 0u, 134744064u, 135792656u, 134744064u, 135792656u, 212u, 0xFFFFFFFFu, 212u, 0xFFFFFFFFu, 0u, g_fmtname_316 },
    { 317u, 0u, 16u, 4500u, 0u, 1u, 1u, 16u, 1u, 0u, 67142668u, 67634180u, 67142668u, 67634180u, 203u, 0xFFFFFFFFu, 203u, 0xFFFFFFFFu, 0u, g_fmtname_317 },
    { 318u, 0u, 16u, 4500u, 0u, 1u, 1u, 16u, 1u, 0u, 83919119u, 84542725u, 83919119u, 84542725u, 206u, 0xFFFFFFFFu, 206u, 0xFFFFFFFFu, 0u, g_fmtname_318 },
    { 319u, 0u, 16u, 4500u, 0u, 1u, 1u, 16u, 1u, 0u, 67404800u, 67896328u, 67404800u, 67896328u, 203u, 0xFFFFFFFFu, 203u, 0xFFFFFFFFu, 0u, g_fmtname_319 },
    { 320u, 0u, 16u, 4500u, 0u, 1u, 1u, 16u, 1u, 0u, 83984640u, 84608262u, 83984640u, 84608262u, 206u, 0xFFFFFFFFu, 206u, 0xFFFFFFFFu, 0u, g_fmtname_320 },
    { 321u, 0u, 32u, 4500u, 0u, 1u, 1u, 32u, 1u, 0u, 167805470u, 169085450u, 167805470u, 169085450u, 321u, 0xFFFFFFFFu, 321u, 0xFFFFFFFFu, 0u, g_fmtname_321 },
    { 322u, 0u, 24u, 4500u, 1u, 1u, 1u, 24u, 1u, 0u, 134217728u, 135268360u, 134217728u, 135268360u, 0xFFFFFFFFu, 0xFFFFFFFFu, 305u, 0xFFFFFFFFu, 0u, g_fmtname_322 },
    { 323u, 0u, 32u, 4500u, 1u, 1u, 1u, 32u, 1u, 0u, 134252568u, 135268360u, 134252568u, 135268360u, 0xFFFFFFFFu, 0xFFFFFFFFu, 305u, 0xFFFFFFFFu, 0u, g_fmtname_323 },
    { 324u, 0u, 32u, 4500u, 1u, 1u, 1u, 32u, 1u, 0u, 134219800u, 135268360u, 134219800u, 135268360u, 0xFFFFFFFFu, 0xFFFFFFFFu, 306u, 0xFFFFFFFFu, 0u, g_fmtname_324 },
    { 325u, 0u, 64u, 4500u, 0u, 1u, 1u, 64u, 2u, 1u, 201328688u, 203426828u, 201328688u, 203426828u, 325u, 6u, 325u, 7u, 1u, g_fmtname_325 },
    { 400u, 0u, 4u, 4507u, 0u, 4u, 4u, 64u, 1u, 0u, 0u, 0u, 0u, 0u, 0xFFFFFFFFu, 0xFFFFFFFFu, 207u, 0xFFFFFFFFu, 0u, g_fmtname_400 },
    { 401u, 0u, 8u, 4507u, 0u, 4u, 4u, 64u, 1u, 0u, 0u, 0u, 0u, 0u, 0xFFFFFFFFu, 0xFFFFFFFFu, 212u, 0xFFFFFFFFu, 0u, g_fmtname_401 },
    { 402u, 0u, 8u, 4507u, 0u, 4u, 4u, 128u, 1u, 0u, 0u, 0u, 0u, 0u, 0xFFFFFFFFu, 0xFFFFFFFFu, 212u, 0xFFFFFFFFu, 0u, g_fmtname_402 },
    { 403u, 0u, 8u, 4507u, 0u, 4u, 4u, 128u, 1u, 0u, 0u, 0u, 0u, 0u, 0xFFFFFFFFu, 0xFFFFFFFFu, 212u, 0xFFFFFFFFu, 0u, g_fmtname_403 },
    { 404u, 0u, 8u, 4507u, 0u, 4u, 4u, 128u, 1u, 0u, 0u, 0u, 0u, 0u, 0xFFFFFFFFu, 0xFFFFFFFFu, 212u, 0xFFFFFFFFu, 0u, g_fmtname_404 },
    { 405u, 0u, 16u, 4507u, 0u, 1u, 1u, 16u, 1u, 0u, 0u, 0u, 0u, 0u, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu, 0u, g_fmtname_405 },
    { 406u, 0u, 4u, 4507u, 0u, 4u, 4u, 64u, 1u, 0u, 0u, 0u, 0u, 0u, 0xFFFFFFFFu, 0xFFFFFFFFu, 211u, 0xFFFFFFFFu, 0u, g_fmtname_406 },
    { 407u, 0u, 4u, 4507u, 0u, 4u, 4u, 64u, 1u, 0u, 0u, 0u, 0u, 0u, 0xFFFFFFFFu, 0xFFFFFFFFu, 407u, 12288u, 0u, g_fmtname_407 },
    { 408u, 0u, 4u, 4507u, 1u, 4u, 4u, 64u, 1u, 0u, 0u, 0u, 0u, 0u, 0xFFFFFFFFu, 0xFFFFFFFFu, 408u, 53248u, 0u, g_fmtname_408 },
    { 409u, 0u, 8u, 4507u, 0u, 4u, 4u, 128u, 1u, 0u, 0u, 0u, 0u, 0u, 0xFFFFFFFFu, 0xFFFFFFFFu, 409u, 16384u, 0u, g_fmtname_409 },
    { 410u, 0u, 8u, 4507u, 1u, 4u, 4u, 128u, 1u, 0u, 0u, 0u, 0u, 0u, 0xFFFFFFFFu, 0xFFFFFFFFu, 410u, 20480u, 0u, g_fmtname_410 },
    { 411u, 0u, 4u, 4507u, 0u, 4u, 4u, 64u, 1u, 0u, 0u, 0u, 0u, 0u, 0xFFFFFFFFu, 0xFFFFFFFFu, 411u, 0u, 1u, g_fmtname_411 },
    { 412u, 0u, 4u, 4507u, 9u, 4u, 4u, 64u, 1u, 0u, 0u, 0u, 0u, 0u, 0xFFFFFFFFu, 0xFFFFFFFFu, 412u, 262144u, 0u, g_fmtname_412 },
    { 413u, 0u, 4u, 4507u, 0u, 4u, 4u, 64u, 1u, 0u, 0u, 0u, 0u, 0u, 0xFFFFFFFFu, 0xFFFFFFFFu, 413u, 4096u, 1u, g_fmtname_413 },
    { 414u, 0u, 4u, 4507u, 9u, 4u, 4u, 64u, 1u, 0u, 0u, 0u, 0u, 0u, 0xFFFFFFFFu, 0xFFFFFFFFu, 414u, 266240u, 0u, g_fmtname_414 },
    { 415u, 0u, 8u, 4507u, 0u, 4u, 4u, 128u, 1u, 0u, 0u, 0u, 0u, 0u, 0xFFFFFFFFu, 0xFFFFFFFFu, 415u, 8192u, 1u, g_fmtname_415 },
    { 416u, 0u, 8u, 4507u, 9u, 4u, 4u, 128u, 1u, 0u, 0u, 0u, 0u, 0u, 0xFFFFFFFFu, 0xFFFFFFFFu, 416u, 270336u, 0u, g_fmtname_416 },
};

#define GAL_FMT_DESC_COUNT (sizeof(g_fmtscalar) / sizeof(g_fmtscalar[0]))

#else /* NAC_GAL_FMT_EXACT_HEADER */
/* The build-time-generated (gitignored) exact header defines:
 *   g_fmtdesc_exact[][100] — verbatim descriptor bytes, pointer words
 *   zeroed; g_fmtmeta_exact[] — {format, name, sub_b}; and
 *   GAL_FMT_DESC_COUNT.  See tools/extract_gal_fmt_table.py. */
#include NAC_GAL_FMT_EXACT_HEADER
#endif

static unsigned char g_fmtdesc[GAL_FMT_DESC_COUNT][100] __attribute__((aligned(4)));
static struct gal_fmt_meta {
    gctUINT32            format;
    const char          *name;
    const unsigned char *sub_b;
} g_fmtmeta[GAL_FMT_DESC_COUNT];

static void __attribute__((constructor)) fmt_desc_init(void) {
    gctUINT32 i;
    for (i = 0; i < GAL_FMT_DESC_COUNT; i++) {
#ifdef NAC_GAL_FMT_EXACT_HEADER
        memcpy(g_fmtdesc[i], g_fmtdesc_exact[i], 100);
        g_fmtmeta[i].format = g_fmtmeta_exact[i].format;
        g_fmtmeta[i].name   = g_fmtmeta_exact[i].name;
        g_fmtmeta[i].sub_b  = g_fmtmeta_exact[i].sub_b;
#else
        const struct gal_fmt_scalar *m = &g_fmtscalar[i];
        g_fmtmeta[i].format = m->format;
        g_fmtmeta[i].name   = m->name;
        g_fmtmeta[i].sub_b  = m->sub_b ? g_fmtsub_B : g_fmtsub_A;
        memcpy(g_fmtdesc[i] + 0x04, &m->format, 4);
        memcpy(g_fmtdesc[i] + 0x08, &m->flags, 4);
        memcpy(g_fmtdesc[i] + 0x0c, &m->idx_bits, 4);
        memcpy(g_fmtdesc[i] + 0x10, &m->bits, 4);
        memcpy(g_fmtdesc[i] + 0x14, &m->x14, 4);
        memcpy(g_fmtdesc[i] + 0x18, &m->x18, 4);
        memcpy(g_fmtdesc[i] + 0x1c, &m->x1c, 4);
        memcpy(g_fmtdesc[i] + 0x20, &m->x20, 4);
        memcpy(g_fmtdesc[i] + 0x24, &m->x24, 4);
        memcpy(g_fmtdesc[i] + 0x30, &m->comp_ar, 4);
        memcpy(g_fmtdesc[i] + 0x34, &m->comp_gb, 4);
        memcpy(g_fmtdesc[i] + 0x3c, &m->dup_ar, 4);
        memcpy(g_fmtdesc[i] + 0x40, &m->dup_gb, 4);
        memcpy(g_fmtdesc[i] + 0x48, &m->tail_id, 4);
        memcpy(g_fmtdesc[i] + 0x4c, &m->tail_cls, 4);
            memcpy(g_fmtdesc[i] + 0x54, &m->x54, 4);
            memcpy(g_fmtdesc[i] + 0x58, &m->x58, 4);
            memcpy(g_fmtdesc[i] + 0x60, &m->x60, 4);
#endif
        /* Store the local addresses as ARM ABI words. Taking the address
         * of an array and copying its first four bytes copies the contents,
         * so explicitly convert each pointer before writing the field. */
        const unsigned char *sub_a =
#ifdef NAC_GAL_FMT_EXACT_HEADER
            gal_fmtsub_exact_A;
#else
            g_fmtsub_A;
#endif
        gctUINT32 name_addr = (gctUINT32)(gal_uintptr)g_fmtmeta[i].name;
        gctUINT32 sub_a_addr = (gctUINT32)(gal_uintptr)sub_a;
        gctUINT32 sub_b_addr = (gctUINT32)(gal_uintptr)g_fmtmeta[i].sub_b;
        memcpy(g_fmtdesc[i] + 0x00, &name_addr, 4);
        memcpy(g_fmtdesc[i] + 0x50, &sub_a_addr, 4);
        memcpy(g_fmtdesc[i] + 0x5c, &sub_b_addr, 4);
    }
}

/* Same lookup as the shipped libGAL helper @0x362aa898: group by
 * format/100 (counts 3/26/26/17), then the entry whose +0x04 word is
 * the format.  Returns 0 for unsupported formats (callers then return
 * GCVSTATUS_NOTSUPPORTED = -13, matching libGAL's mvn r0,#12). */
static const unsigned char *fmt_desc_lookup(gctUINT32 Format) {
    gctUINT32 grp, idx;
    int base = 0, count = 0, i;
    if (Format >= 100u && Format < 200u)      { grp = 1; }
    else if (Format >= 200u && Format < 300u) { grp = 2; }
    else if (Format >= 300u && Format < 400u) { grp = 3; }
    else if (Format >= 400u && Format < 500u) { grp = 4; }
    else return 0;
    idx = Format - grp * 100u;
    {
        static const int gcount[5] = { 0, 3, 26, 26, 17 };
        static const int gbase[5]  = { 0, 0, 3, 29, 55 };
        base = gbase[grp]; count = gcount[grp];
    }
    if (idx >= (gctUINT32)count) return 0;
    for (i = 0; i < count; i++) {
        gctUINT32 id;
        memcpy(&id, g_fmtdesc[base + i] + 4, 4);
        if (id == Format) return g_fmtdesc[base + i];
    }
    return 0;
}

/* ------------------------------------------------------------------------ */
/* The 32 exported gco* symbols (the plugin's complete import surface).      */
/* ------------------------------------------------------------------------ */

/* --- gcoHAL / gcoOS (4) --------------------------------------------------- */

/* gcoHAL_Get2DEngine @0x16160: libGAL writes the engine handle to arg2
 * (`str r4,[r5]` @0x36251628+). */
gceSTATUS gcoHAL_Get2DEngine(gcoHAL Hal, gco2D *Engine) {
    (void)Hal;
    if (Engine) *Engine = (gco2D)&g_2d;
    return GCVSTATUS_OK;
}

/* gcoHAL_Commit(Hal=0, async=1) @0x4b20: the CPU blit already happened
 * synchronously inside Blit/FilterBlitEx2; presentation is the plugin's own
 * FBIOPAN_DISPLAY on the real /dev/fb0.  Nothing to submit. */
gceSTATUS gcoHAL_Commit(gcoHAL Hal, gctUINT32 Async, ...) {
    (void)Hal; (void)Async;
    return GCVSTATUS_OK;
}

/* Plugin @0x160c4 passes a display cookie/handle and one pointer cell.
 * Stock libGAL @0x362fc818 stores the wl_global returned by its Vivante
 * protocol registration. Winston's output plugin discards that local
 * cell. The software wl_shm path supplies no Vivante protocol global.
 */
gceSTATUS gcoOS_InitLocalDisplayInfo(const void *Display, void **Info) {
    (void)Display;
    if (Info) *Info = 0;
    return GCVSTATUS_OK;
}

/* gcoOS_DeviceControl(Os=0, cmd=0x7530, in,320, out,320) @0x3ed0: the plugin
 * sends HAL sub-command 38 (version info) and compares out+0x20 with 5.
 * Answered entirely in software — this library NEVER opens /dev/galcore and
 * NEVER issues an ioctl on anything (structural guarantee, checked by
 * tests/test_nac_gal_soft2d.py from the built ELF's undefined imports). */
gceSTATUS gcoOS_DeviceControl(gcoOS Os, gctUINT32 IoControlCode,
                              gctPOINTER InputBuffer, gctSIZE_T InputBufferSize,
                              gctPOINTER OutputBuffer, gctSIZE_T OutputBufferSize,
                              ...) {
    volatile gctUINT32 *b;
    gctUINT32 cmd;
    (void)Os; (void)InputBufferSize;
    if (IoControlCode != 0x7530u && IoControlCode != 0x7531u) return GCVSTATUS_OK;
    if (!OutputBuffer || OutputBufferSize < 0x30) return GCVSTATUS_OK;
    b = (volatile gctUINT32 *)(void *)OutputBuffer;
    cmd = InputBuffer ? ((volatile gctUINT32 *)(const void *)InputBuffer)[0] : 0u;
    if (cmd == 38u) {                 /* HAL version-info query */
        b[0x20 / 4] = 5u;             /* ChipMajor — the plugin compares == 5 */
        b[0x24 / 4] = 0u;             /* ChipMinor */
        b[0x28 / 4] = 11u;            /* ChipPatch */
        b[0x2c / 4] = 41671u;         /* ChipBuild (5.0.11.p8.41671) */
    } else {
        b[0x20 / 4] = 0u;             /* other sub-commands: zeroed status */
    }
    return GCVSTATUS_OK;
}

/* --- gcoSURF (17) ---------------------------------------------------------- */

/* Construct @0xd24c: (0,w,h,1,6,211,8,&surf); @0xe8e8: (0,w,h,1,6,211|212,1,&surf) */
gceSTATUS gcoSURF_Construct(gcoHAL Hal, gctUINT32 Width, gctUINT32 Height,
                            gctUINT32 Depth, gctUINT32 Type, gctUINT32 Format,
                            gctUINT32 Pool, gcoSURF *Surf) {
    struct shim_surf *s;
    (void)Hal; (void)Depth; (void)Type; (void)Pool;
    if (!Surf) return GCVSTATUS_OK;
    s = surf_alloc();
    if (!s) return GCVSTATUS_OK;
    s->w = (int)Width; s->h = (int)Height;
    s->format = (int)Format;
    s->bpp = fmt_bpp_of((int)Format);
    s->stride = (int)((gctUINT32)Width * ((gctUINT32)s->bpp / 8u));
    s->aligned_w = s->w; s->aligned_h = s->h; s->aligned_stride = s->stride;
    /* Allocate a CPU backing so the plugin's own Lock+memcpy path and any
     * blit touching this surface has real bytes, and give the surface its
     * stock bus address (the plugin caches Lock's physical output into its
     * address cell obj+0x1c — helper @0x44c8 — and addresses every 2D call
     * through it; without it the composite loses its source).  The fb
     * surface overrides both via SetBuffer. */
    if ((gctUINT32)s->stride * (gctUINT32)s->h <= MAX_ALLOC && s->w && s->h) {
        s->logical = (unsigned char *)calloc((gctSIZE_T)s->stride, (gctSIZE_T)s->h);
        s->owned = s->logical ? 1 : 0;
    }
    if (s->logical) surf_bind_address(s, 0);
    *Surf = (gcoSURF)s;
    if (g_trace == -1)
        g_trace = getenv("NAC_GAL_SOFT2D_TRACE") ? 1 : 0;
    trace_once("gal: construct\n");
    trace_hex("gal:   w=", (gctUINT32)s->w);
    trace_hex("gal:   h=", (gctUINT32)s->h);
    trace_hex("gal:   phys=", s->physical);
    return GCVSTATUS_OK;
}

/* ConstructWrapper @0xff80: (0, &wrapper->surf) — creates the surface the
 * plugin then binds with SetBuffer. */
gceSTATUS gcoSURF_ConstructWrapper(gcoHAL Hal, gcoSURF *Surf) {
    struct shim_surf *s;
    (void)Hal;
    if (!Surf) return GCVSTATUS_OK;
    s = surf_alloc();
    if (!s) return GCVSTATUS_OK;
    *Surf = (gcoSURF)s;
    return GCVSTATUS_OK;
}

/* SetBuffer @0x10068: (surf, 6, fmt, stride, logical=[buf+0xe8], physical=[buf+0x10]).
 * THE pixel hand-off: `logical` is the CPU pointer of the wl_shm buffer or
 * the mmap'd /dev/fb0; `physical` is recorded for address resolution only
 * and is NEVER dereferenced. */
gceSTATUS gcoSURF_SetBuffer(gcoSURF Surf, gctUINT32 Type, gctUINT32 Format,
                            gctUINT32 Stride, gctPOINTER Logical,
                            gctUINT32 Physical, ...) {
    struct shim_surf *s = (struct shim_surf *)Surf;
    (void)Type;
    if (!surf_valid(Surf)) return GCVSTATUS_OK;
    s->format = (int)Format;
    s->bpp = fmt_bpp_of((int)Format);
    s->stride = (int)Stride;
    if (s->owned && s->logical) { free(s->logical); s->owned = 0; }
    s->logical = (unsigned char *)Logical;
    /* Stock invariant: every surface with pixels has a bus address (real
     * smem_start/GPU handle when the caller supplies one, synthetic
     * otherwise) so Lock can report it and the plugin's address cell stays
     * resolvable.  A previously assigned synthetic address is kept stable
     * when the caller passes 0 again. */
    surf_bind_address(s, Physical);
    if (!s->w && Stride) {
        s->w = (int)softdiv((gctUINT32)Stride * 8u, (gctUINT32)(s->bpp ? s->bpp : 32u));
    }
    if (s->w && !s->aligned_w) s->aligned_w = s->w;
    if (s->stride && !s->aligned_stride) s->aligned_stride = s->stride;
    eng_lock();
    if (g_2d.pending_target_addr && Physical &&
        resolve_surface(g_2d.pending_target_addr) == s) {
        g_2d.target = s;                       /* deferred target bind */
        g_2d.target_offset = (g_2d.pending_target_addr > s->physical)
            ? (g_2d.pending_target_addr - s->physical) : 0;
        g_2d.pending_target_addr = 0;
    } else if (!g_2d.target && Logical) {
        g_2d.target = s;                       /* first SetBuffer = fb (init order) */
        g_2d.target_offset = 0;
    } else if (Logical) {
        g_2d.source = s;                       /* later buffers = blit sources */
        g_2d.source_offset = 0;
    }
    eng_unlock();
    if (g_trace == -1)
        g_trace = getenv("NAC_GAL_SOFT2D_TRACE") ? 1 : 0;
    trace_once("gal: setbuffer\n");
    trace_hex("gal:   fmt=", Format);
    trace_hex("gal:   stride=", Stride);
    return GCVSTATUS_OK;
}

/* MapUserSurface @0xd2f8: (surf, ?, userPtr, -1, ...) — wrap caller memory.
 * Stock galcore maps the user memory and gives the surface its bus address;
 * Physical == -1 (0xFFFFFFFF) means "map it" — the shim assigns a synthetic
 * address (kept stable if the surface already has one). */
gceSTATUS gcoSURF_MapUserSurface(gcoSURF Surf, gctUINT32 Assembler,
                                 gctPOINTER Memory, gctUINT32 Physical) {
    struct shim_surf *s = (struct shim_surf *)Surf;
    (void)Assembler;
    if (!surf_valid(Surf)) return GCVSTATUS_OK;
    if (s->owned && s->logical) { free(s->logical); s->owned = 0; }
    s->logical = (unsigned char *)Memory;
    surf_bind_address(s, Physical);
    eng_lock();
    if (Physical != 0xFFFFFFFFu && resolve_surface(Physical) == s) {
        g_2d.target = s;
        g_2d.target_offset = 0;
    } else if (Memory) {
        g_2d.source = s;
        g_2d.source_offset = 0;
    }
    eng_unlock();
    if (g_trace == -1)
        g_trace = getenv("NAC_GAL_SOFT2D_TRACE") ? 1 : 0;
    trace_once("gal: mapusersurface\n");
    trace_hex("gal:   phys=", s->physical);
    return GCVSTATUS_OK;
}

/* SetWindow @0x10284: (surf, x, y, w, h, ...) */
gceSTATUS gcoSURF_SetWindow(gcoSURF Surf, gctUINT32 X, gctUINT32 Y,
                            gctUINT32 W, gctUINT32 H) {
    struct shim_surf *s = (struct shim_surf *)Surf;
    if (!surf_valid(Surf)) return GCVSTATUS_OK;
    s->window.left = (int)X; s->window.top = (int)Y;
    s->window.right = (int)(X + W); s->window.bottom = (int)(Y + H);
    if (W && !s->w) s->w = (int)W;
    if (H && !s->h) s->h = (int)H;
    if (s->w && !s->aligned_w) s->aligned_w = s->w;
    if (s->h && !s->aligned_h) s->aligned_h = s->h;
    if (s->stride && !s->aligned_stride) s->aligned_stride = s->stride;
    return GCVSTATUS_OK;
}

/* The shipped Lock clears r3 before tail-calling LockEx. Only r0-r2
 * are arguments. At viv-output +0x104f8, r3 is scratch, never an output
 * pointer. The CPU memcpy fallback obtains its logical address via r2. */
/* Sample the mapped 32-bit surface at the CPU access boundary. A change
 * between Lock and Unlock can expose a stock direct write outside the shim. */
static void trace_cpu_surface(const char *event, gcoSURF Surf) {
    struct shim_surf *s = (struct shim_surf *)Surf;
    gctUINT32 pixel;
    if (g_trace != 1 || !surf_valid(Surf) || !s->physical ||
        s->physical == 0xffffffffu || !s->logical || s->stride < 4 || s->bpp != 32)
        return;
    memcpy(&pixel, s->logical, sizeof(pixel));
    trace_once(event);
    trace_hex("gal:   dst-phys=", s->physical);
    trace_hex("gal:   pixel0=", pixel);
}

gceSTATUS gcoSURF_Lock(gcoSURF Surf, gctUINT32 *Physical, gctPOINTER *Logical) {
    struct shim_surf *s = (struct shim_surf *)Surf;
    if (!surf_valid(Surf)) return GCVSTATUS_OK;
    if (Logical) *Logical = (gctPOINTER)s->logical;
    if (Physical) *Physical = s->physical;
    if (Logical) trace_cpu_surface("gal: cpu-lock\n", Surf);
    return GCVSTATUS_OK;
}

gceSTATUS gcoSURF_Unlock(gcoSURF Surf, gctUINT32 a1, ...) {
    (void)a1;
    trace_cpu_surface("gal: cpu-unlock\n", Surf);
    return GCVSTATUS_OK;
}

gceSTATUS gcoSURF_GetSize(gcoSURF Surf, gctUINT32 *Width, gctUINT32 *Height,
                          gctUINT32 *Depth, ...) {
    struct shim_surf *s = (struct shim_surf *)Surf;
    if (!surf_valid(Surf)) return GCVSTATUS_OK;
    if (Width)  *Width  = (gctUINT32)s->w;
    if (Height) *Height = (gctUINT32)s->h;
    if (Depth)  *Depth  = 1u;
    return GCVSTATUS_OK;
}

gceSTATUS gcoSURF_GetAlignedSize(gcoSURF Surf, gctUINT32 *Width,
                                 gctUINT32 *Height, gctUINT32 *Stride, ...) {
    struct shim_surf *s = (struct shim_surf *)Surf;
    if (!surf_valid(Surf)) return GCVSTATUS_OK;
    if (Width)  *Width  = (gctUINT32)s->aligned_w;
    if (Height) *Height = (gctUINT32)s->aligned_h;
    if (Stride) *Stride = (gctUINT32)s->aligned_stride;
    return GCVSTATUS_OK;
}

gceSTATUS gcoSURF_GetFormat(gcoSURF Surf, gctUINT32 *Type, gctUINT32 *Format) {
    struct shim_surf *s = (struct shim_surf *)Surf;
    if (!surf_valid(Surf)) return GCVSTATUS_OK;
    if (Type) *Type = 6u;  /* surface type supplied by the stock caller */
    if (Format) *Format = (gctUINT32)s->format;
    return GCVSTATUS_OK;
}

/* QueryFormat: stores a POINTER to the static 100-byte descriptor
 * (reconstructed from the clean scalar table — layout-identical to the
 * shipped libGAL's entries; pointer words rewritten to local copies).
 * Unsupported formats return -13 like libGAL. */
gceSTATUS gcoSURF_QueryFormat(gctUINT32 Format, const unsigned char **Info) {
    const unsigned char *d;
    d = fmt_desc_lookup(Format);
    if (!d) return GCVSTATUS_NOTSUPPORTED;
    if (Info) *Info = d;
    return GCVSTATUS_OK;
}

gceSTATUS gcoSURF_GetColorType(gcoSURF Surf, gctUINT32 *ColorType, ...) {
    if (!surf_valid(Surf)) return GCVSTATUS_OK;
    if (ColorType) *ColorType = (gctUINT32)((struct shim_surf *)Surf)->colortype;
    return GCVSTATUS_OK;
}

gceSTATUS gcoSURF_SetColorType(gcoSURF Surf, gctUINT32 ColorType, ...) {
    if (surf_valid(Surf)) ((struct shim_surf *)Surf)->colortype = (int)ColorType;
    return GCVSTATUS_OK;
}

gceSTATUS gcoSURF_GetTiling(gcoSURF Surf, gctUINT32 *Tiling, ...) {
    if (!surf_valid(Surf)) return GCVSTATUS_OK;
    if (Tiling) *Tiling = (gctUINT32)((struct shim_surf *)Surf)->tiling;
    return GCVSTATUS_OK;
}

gceSTATUS gcoSURF_ReferenceSurface(gcoSURF Surf) {
    if (surf_valid(Surf)) ((struct shim_surf *)Surf)->refcount++;
    return GCVSTATUS_OK;
}

gceSTATUS gcoSURF_Destroy(gcoSURF Surf, ...) {
    struct shim_surf *s = (struct shim_surf *)Surf;
    int i;
    eng_lock();
    /* Check registry membership before reading the handle: a second destroy
     * may receive an already freed pointer. */
    for (i = 0; i < s_count; i++) if (s_tab[i] == s && s) break;
    if (i == s_count) { eng_unlock(); return GCVSTATUS_OK; }
    if (--s->refcount > 0) { eng_unlock(); return GCVSTATUS_OK; }
    if (g_2d.target == s) { g_2d.target = 0; g_2d.target_offset = 0; }
    if (g_2d.source == s) { g_2d.source = 0; g_2d.source_offset = 0; }
    s_tab[i] = 0;
    if (s->phys_size) gal_phys_free(s->physical);   /* recycle the range */
    eng_unlock();
    if (s->owned && s->logical) free(s->logical);
    s->magic = 0;
    free(s);
    return GCVSTATUS_OK;
}

/* Plugin @0xd4d0 copies from the existing surface (r0) to a temporary
 * surface (r1) wrapping the readback buffer. Stock libGAL @0x362647e4
 * and @0x36264804 place the source and destination origins in its CPU
 * blit descriptor. A negative height selects vertically flipped output.
 */
gceSTATUS gcoSURF_CopyPixels(gcoSURF Src, gcoSURF Dst,
                             gctINT32 SrcX, gctINT32 SrcY,
                             gctINT32 DstX, gctINT32 DstY,
                             gctINT32 Width, gctINT32 Height) {
    struct shim_surf *s = (struct shim_surf *)Src;
    struct shim_surf *d = (struct shim_surf *)Dst;
    int x, y, h;
    if (!surf_valid(Src) || !surf_valid(Dst) || !s->logical || !d->logical)
        return GCVSTATUS_OK;
    if (SrcX < 0 || SrcY < 0 || DstX < 0 || DstY < 0 ||
        SrcX >= s->w || SrcY >= s->h || DstX >= d->w || DstY >= d->h ||
        Width <= 0 || Height == (-2147483647 - 1))
        return GCVSTATUS_OK;
    h = Height < 0 ? -Height : Height;
    if (Width > s->w - SrcX) Width = s->w - SrcX;
    if (Width > d->w - DstX) Width = d->w - DstX;
    if (h > s->h - SrcY) h = s->h - SrcY;
    if (h > d->h - DstY) h = d->h - DstY;
    /* Unflipped same-format copies can ride the host 2D device when both
     * surfaces carry real addresses.  A negative height is a vertical flip
     * the device cannot express; format conversion stays on the word path
     * because the device copy is a raw byte move (X8 padding would not be
     * forced to 0xff). */
    if (Height > 0 && s->format == d->format && s->bpp == d->bpp) {
        eng_lock();
        if (gal2d_blit(s, d, SrcX, SrcY, DstX, DstY, Width, h,
                       GAL2D_CMD_BLIT_COPY, 0)) {
            eng_unlock();
            return GCVSTATUS_OK;
        }
        eng_unlock();
    } else if (gal2d_stats_on()) {
        eng_lock();
        if (Height < 0)
            gal2d_stats_miss(&g_gal2d_st_scale);
        else
            gal2d_stats_format(s, d, 1);
        eng_unlock();
    }
    /* Fast path: both sides are the 32-bit A8R8G8B8/X8R8G8B8 word pair, so
     * fetch_px()+store_px() collapse into one word move per pixel with the
     * same conventions as store_px(): an X8R8G8B8 destination takes 0xff in
     * its padding byte, an A8R8G8B8 destination fed by an A8R8G8B8 source
     * keeps the fetched alpha byte (i.e. a byte-exact copy).  This is the
     * plugin's readback path (@0xd4d0), which wraps the readback target as
     * a temporary XRGB surface and copies from the existing GAL buffer. */
    if (gal_word_argb(s->format) && gal_word_argb(d->format) &&
        (s->w <= 0 || SrcX + Width <= s->w) &&
        (d->w <= 0 || DstX + Width <= d->w)) {
        int keep_top = (s->format == GAL_FMT_A8R8G8B8) &&
                       (d->format == GAL_FMT_A8R8G8B8);
        /* A8R8G8B8 -> A8R8G8B8 is a byte-exact copy, so a row is one
         * memcpy (and the whole surface is one memcpy when the rows are
         * contiguous and unflipped).  X8 destinations still force 0xff in
         * the padding byte per word. */
        if (keep_top && s != d) {
            gctSIZE_T rowb = (gctSIZE_T)Width * 4;
            if (Height > 0 && SrcX == 0 && DstX == 0 &&
                (int)rowb == s->stride && s->stride == d->stride &&
                span_disjoint(d->logical + (gctSIZE_T)DstY * d->stride,
                              s->logical + (gctSIZE_T)SrcY * s->stride,
                              (gctSIZE_T)h * (gctSIZE_T)rowb)) {
                memcpy(d->logical + (gctSIZE_T)DstY * d->stride,
                       s->logical + (gctSIZE_T)SrcY * s->stride,
                       (gctSIZE_T)h * (gctSIZE_T)rowb);
                return GCVSTATUS_OK;
            }
            for (y = 0; y < h; y++) {
                int dy = DstY + (Height < 0 ? h - 1 - y : y);
                const unsigned char *sp = s->logical +
                    (gctSIZE_T)(SrcY + y) * s->stride +
                    (gctSIZE_T)SrcX * 4;
                unsigned char *dp = d->logical +
                    (gctSIZE_T)dy * d->stride + (gctSIZE_T)DstX * 4;
                if (span_disjoint(dp, sp, rowb)) {
                    memcpy(dp, sp, rowb);
                } else {
                    for (x = 0; x < Width; x++, sp += 4, dp += 4)
                        store_u32(dp, load_u32(sp));
                }
            }
            return GCVSTATUS_OK;
        }
        for (y = 0; y < h; y++) {
            int dy = DstY + (Height < 0 ? h - 1 - y : y);
            const unsigned char *sp = s->logical +
                (gctSIZE_T)(SrcY + y) * s->stride + (gctSIZE_T)SrcX * 4;
            unsigned char *dp = d->logical +
                (gctSIZE_T)dy * d->stride + (gctSIZE_T)DstX * 4;
            if (keep_top) {
                for (x = 0; x < Width; x++, sp += 4, dp += 4)
                    store_u32(dp, load_u32(sp));
            } else {
                copy_opaque_argb_row(dp, sp, Width);
            }
        }
        return GCVSTATUS_OK;
    }
    for (y = 0; y < h; y++) {
        int dy = DstY + (Height < 0 ? h - 1 - y : y);
        for (x = 0; x < Width; x++) {
            struct rgba px;
            if (fetch_px(s, SrcX + x, SrcY + y, &px))
                store_px(d, DstX + x, dy, &px);
        }
    }
    return GCVSTATUS_OK;
}

/* --- gco2D (11) ------------------------------------------------------------ */

/* SetTarget @0x50fc passes (engine, address, byteStride, rotation, width).
 * The registry already has the stride from SetBuffer. If the address is
 * not registered yet, SetBuffer can resolve the deferred binding.
 */
gceSTATUS gco2D_SetTarget(gco2D Engine, gctUINT32 Address, gctUINT32 Stride,
                          gctUINT32 Rotation, gctUINT32 Width) {
    struct shim_surf *t;
    (void)Engine; (void)Stride; (void)Rotation; (void)Width;
    eng_lock();
    t = resolve_surface(Address);
    if (t) {
        g_2d.target = t;
        g_2d.target_offset = (t->physical && Address > t->physical)
            ? (Address - t->physical) : 0;
        g_2d.pending_target_addr = 0;
    } else {
        g_2d.pending_target_addr = Address;
    }
    eng_unlock();
    if (g_trace == -1)
        g_trace = getenv("NAC_GAL_SOFT2D_TRACE") ? 1 : 0;
    trace_once("gal: settarget\n");
    trace_hex("gal:   addr=", Address);
    return GCVSTATUS_OK;
}

/* SetSource @0x5804/0x77fc: (engine, &gcsRECT) — the source rectangle; the
 * SOURCE SURFACE is bound via SetGenericSource/SetBuffer (state machine). */
gceSTATUS gco2D_SetSource(gco2D Engine, const struct gcsRECT *SrcRect, ...) {
    (void)Engine;
    if (SrcRect && rect_ok(SrcRect)) g_2d.src_rect = *SrcRect;
    return GCVSTATUS_OK;
}

gceSTATUS gco2D_SetClipping(gco2D Engine, const struct gcsRECT *Clip, ...) {
    (void)Engine;
    if (Clip && rect_ok(Clip)) { g_2d.clip = *Clip; g_2d.has_clip = 1; }
    else                       g_2d.has_clip = 0;
    return GCVSTATUS_OK;
}

/* Plugin @0x121bc and stock libGAL @0x36256fb0 use ten arguments.
 * The plane addresses and count arrive in r1 and r2 respectively.
 */
gceSTATUS gco2D_SetGenericSource(gco2D Engine,
                                const gctUINT32 *Addresses, gctUINT32 Count,
                                const gctUINT32 *Strides, gctUINT32 StrideCount,
                                gctUINT32 Tiling, gctUINT32 Format,
                                gctUINT32 Rotation, gctUINT32 Width,
                                gctUINT32 Height) {
    struct shim_surf *s;
    gctUINT32 address = Addresses && Count ? Addresses[0] : 0;
    (void)Engine; (void)Strides; (void)StrideCount; (void)Tiling; (void)Rotation;
    eng_lock();
    g_2d.generic_source = 1;
    g_2d.gen_src_format = (int)Format;
    g_2d.gen_src_w = (int)Width;
    g_2d.gen_src_h = (int)Height;
    s = resolve_surface(address);
    if (s) {
        g_2d.source = s;
        g_2d.source_offset = (s->physical && address > s->physical)
            ? (address - s->physical) : 0;
    }
    eng_unlock();
    if (g_trace == -1)
        g_trace = getenv("NAC_GAL_SOFT2D_TRACE") ? 1 : 0;
    trace_once("gal: setgenericsource\n");
    trace_hex("gal:   fmt=", Format);
    trace_hex("gal:   src-addr=", address);
    trace_once(s ? "gal:   source matched\n" : "gal:   source unmatched\n");
    return GCVSTATUS_OK;
}

/* EnableAlphaBlendAdvanced @0x120b8/0x12964: pixel alpha modes, global
 * alpha modes and blend factors (libGAL @0x36256438). Surface colortype
 * and source pixel multiplication determine premultiplication separately. */
gceSTATUS gco2D_EnableAlphaBlendAdvanced(gco2D Engine, gctUINT32 SrcPixelAlpha,
                                         gctUINT32 DstPixelAlpha,
                                         gctUINT32 SrcGlobalAlphaMode,
                                         gctUINT32 DstGlobalAlphaMode,
                                         gctUINT32 SrcBlendFactor,
                                         gctUINT32 DstBlendFactor) {
    (void)Engine; (void)DstPixelAlpha; (void)DstGlobalAlphaMode;
    g_2d.alpha_enable = 1;
    g_2d.src_alpha_mode = (int)SrcPixelAlpha;
    g_2d.src_global_alpha_mode = (int)SrcGlobalAlphaMode;
    g_2d.src_blend_factor = (int)SrcBlendFactor;
    g_2d.dst_blend_factor = (int)DstBlendFactor;
    return GCVSTATUS_OK;
}

gceSTATUS gco2D_DisableAlphaBlend(gco2D Engine) {
    (void)Engine;
    g_2d.alpha_enable = 0;
    return GCVSTATUS_OK;
}

/* libGAL @0x36256d6c stores r1-r3 and one stack argument. Winston's
 * source-over setup uses source global multiply=1 and destination modes=0. */
gceSTATUS gco2D_SetPixelMultiplyModeAdvanced(gco2D Engine, gctUINT32 SrcPixel,
                                             gctUINT32 DstPixel,
                                             gctUINT32 SrcGlobal,
                                             gctUINT32 DstDemultiply) {
    (void)Engine; (void)DstPixel; (void)SrcGlobal; (void)DstDemultiply;
    g_2d.pixel_multiply_mode = (int)SrcPixel;
    return GCVSTATUS_OK;
}

gceSTATUS gco2D_SetSourceGlobalColorAdvanced(gco2D Engine, gctUINT32 Color) {
    (void)Engine;
    g_2d.src_global_color = Color;
    g_2d.src_global_color_set = 1;
    return GCVSTATUS_OK;
}

/* Blit @0x58fc/0x78f0: (engine, 1, &destRects, 204=SRCCOPY, 204, srcFmt).
 * Dest rects in dest space; the source rect comes from gco2D_SetSource.
 * With no bound source, Blit is a traced no-op (never a fabricated fill).
 * Only ROP 0xCC is honoured (the only value the plugin passes — anything
 * else is on the omitted list). */
gceSTATUS gco2D_Blit(gco2D Engine, gctUINT32 NumRects, const struct gcsRECT *Rects,
                     gctUINT32 Rop, gctUINT32 a4, gctUINT32 a5) {
    struct shim_surf *src, *dst;
    gctUINT32 i;
    (void)Engine; (void)Rop; (void)a4; (void)a5;
    if (g_noblit == -1) {
        g_noblit = getenv("NAC_GAL_SOFT2D_NOBLIT") ? 1 : 0;
        if (g_trace == -1) g_trace = getenv("NAC_GAL_SOFT2D_TRACE") ? 1 : 0;
    }
    if (g_noblit) return GCVSTATUS_OK;
    eng_lock();
    dst = g_2d.target;
    src = g_2d.source;
    if (dst && src) {
        struct shim_surf src_view = *src, dst_view = *dst;
        if (src_view.logical && g_2d.source_offset)
            src_view.logical += g_2d.source_offset;
        if (dst_view.logical && g_2d.target_offset)
            dst_view.logical += g_2d.target_offset;
        /* the page-pan offset is a byte offset into the same memory: keep
         * the view's bus address in step so the host 2D offload addresses
         * the same pixels (gal2d_blit) */
        if (src_view.physical && g_2d.source_offset)
            src_view.physical += g_2d.source_offset;
        if (dst_view.physical && g_2d.target_offset)
            dst_view.physical += g_2d.target_offset;
        /* An oversized or unsupported list uses the original synchronous path.
         * Prepare without painting. If any entry needs software or the
         * doorbell refuses the batch, replay the whole list in order. */
        int batch = Rects && NumRects > 1 && NumRects <= GAL2D_SLOTS &&
                    gal2d_usable() && g_batch_enabled;
        int fixed = rect_ok(&g_2d.src_rect);
        if (batch) {
            g_ring.count = 0;
            for (i = 0; i < NumRects; i++) {
                blit_region(&src_view, &dst_view,
                            fixed ? &g_2d.src_rect : &Rects[i], &Rects[i],
                            0, FILTER_DAMAGE_OFF, &g_ring);
                if (g_ring.count != i + 1) break;
            }
            batch = i == NumRects && gal2d_submit(&g_ring);
            g_ring.count = 0;
        }
        if (!batch) {
            for (i = 0; i < NumRects && Rects; i++) {
                if (!rect_ok(&Rects[i])) continue;
                blit_region(&src_view, &dst_view,
                            fixed ? &g_2d.src_rect : &Rects[i], &Rects[i],
                            0, FILTER_DAMAGE_OFF, 0);
            }
        }
    } else if (dst && !src) {
        /* unbound source: no pixels, no fill — visible failure only
         * (white-producer fix; a fabricated fill is a D8 violation) */
        trace_once("gal: blit skipped no-source\n");
        eng_unlock();
        return GCVSTATUS_OK;
    }
    eng_unlock();
    trace_once("gal: blit\n");
    return GCVSTATUS_OK;
}

/* Plugin @0x6a60 and stock libGAL @0x36255c90 use 22 arguments.
 * The source address array arrives in r1, the destination array at
 * [sp+0x1c], and the source/destination rectangles at [sp+0x18/0x40].
 * DstSubRect (arg22) is the relative damage rectangle: see the
 * filter_damage_mode/filter_window block above for the exact generic
 * semantics and the NAC_GAL_FILTER_DAMAGE flag matrix. A NULL
 * DstSubRect preserves the pre-existing behaviour unchanged.
 */
gceSTATUS gco2D_FilterBlitEx2(gco2D Engine,
                             const gctUINT32 *SrcAddresses, gctUINT32 SrcCount,
                             const gctUINT32 *SrcStrides, gctUINT32 SrcStrideCount,
                             gctUINT32 SrcTiling, gctUINT32 SrcFormat,
                             gctUINT32 SrcRotation, gctUINT32 SrcWidth,
                             gctUINT32 SrcHeight, const struct gcsRECT *SrcRect,
                             const gctUINT32 *DstAddresses, gctUINT32 DstCount,
                             const gctUINT32 *DstStrides, gctUINT32 DstStrideCount,
                             gctUINT32 DstTiling, gctUINT32 DstFormat,
                             gctUINT32 DstRotation, gctUINT32 DstWidth,
                             gctUINT32 DstHeight, const struct gcsRECT *DstRect,
                             const struct gcsRECT *DstSubRect) {
    struct shim_surf *src, *dst;
    struct gcsRECT sr, dr;
    (void)Engine; (void)SrcStrides; (void)SrcStrideCount; (void)SrcTiling;
    (void)SrcFormat; (void)SrcRotation; (void)SrcWidth; (void)SrcHeight;
    (void)DstStrides; (void)DstStrideCount; (void)DstTiling; (void)DstFormat;
    int damage_mode = filter_damage_mode(DstSubRect);
    int compare = damage_mode != FILTER_DAMAGE_OFF;
    (void)DstRotation; (void)DstWidth; (void)DstHeight;
    if (g_noblit == -1) {
        g_noblit = getenv("NAC_GAL_SOFT2D_NOBLIT") ? 1 : 0;
        if (g_trace == -1) g_trace = getenv("NAC_GAL_SOFT2D_TRACE") ? 1 : 0;
    }
    if (g_noblit) return GCVSTATUS_OK;
    eng_lock();
    gctUINT32 src_off = 0, dst_off = 0;
    src = SrcAddresses && SrcCount ? resolve_surface(SrcAddresses[0]) : 0;
    if (src && src->physical && SrcAddresses[0] > src->physical)
        src_off = SrcAddresses[0] - src->physical;
    if (!compare && !src) { src = g_2d.source; src_off = g_2d.source_offset; }
    dst = DstAddresses && DstCount ? resolve_surface(DstAddresses[0]) : 0;
    if (dst && dst->physical && DstAddresses[0] > dst->physical)
        dst_off = DstAddresses[0] - dst->physical;
    if (!compare && !dst) { dst = g_2d.target; dst_off = g_2d.target_offset; }
    if (src && dst) {
        struct shim_surf src_view = *src, dst_view = *dst;
        if (compare) {
            if (!rect_ok(SrcRect) || !rect_ok(DstRect) || !rect_ok(DstSubRect) ||
                !src->physical || !dst->physical ||
                SrcAddresses[0] < src->physical || DstAddresses[0] < dst->physical ||
                !filter_view(&src_view, src_off) || !filter_view(&dst_view, dst_off) ||
                SrcRect->right > src_view.w || SrcRect->bottom > src_view.h) {
                trace_once("gal: filter damage invalid view\n");
                trace_hex("gal: source rows=", src->h);
                trace_hex("gal: target rows=", dst->h);
                eng_unlock();
                return GCVSTATUS_OK;
            }
        } else {
            if (src_view.logical && src_off) src_view.logical += src_off;
            if (dst_view.logical && dst_off) dst_view.logical += dst_off;
            if (src_view.physical && src_off) src_view.physical += src_off;
            if (dst_view.physical && dst_off) dst_view.physical += dst_off;
        }
        if (rect_ok(SrcRect)) sr = *SrcRect; else sr = g_2d.src_rect;
        if (rect_ok(DstRect)) dr = *DstRect;
        else {
            int sw = rect_ok(&sr) ? sr.right - sr.left : src->w;
            int sh = rect_ok(&sr) ? sr.bottom - sr.top : src->h;
            dr.left = 0; dr.top = 0; dr.right = sw; dr.bottom = sh;
        }
        if (rect_ok(&sr) && rect_ok(&dr))
            blit_region(&src_view, &dst_view, &sr, &dr,
                        compare ? DstSubRect : 0, damage_mode, 0);
        if (g_trace == 1) {
            trace_once("gal: filterblit\n");
            trace_hex("gal:   src-phys=", src->physical);
            trace_hex("gal:   src-nonblack=", count_src_nonblack(src, &sr));
            trace_hex("gal:   dst-rect-left=", (gctUINT32)dr.left);
            trace_hex("gal:   dst-rect-top=", (gctUINT32)dr.top);
            trace_hex("gal:   dst-rect-right=", (gctUINT32)dr.right);
            trace_hex("gal:   dst-rect-bottom=", (gctUINT32)dr.bottom);
        }
    }
    eng_unlock();
    trace_once("gal: filterblit\n");
    return GCVSTATUS_OK;
}

/* Flush @0x2760: the shipped libGAL's gco2D_Flush @0x36256720 is literally
 * `mov r0,#0; bx lr` — an exact no-op.  Matching stock behaviour. */
gceSTATUS gco2D_Flush(gco2D Engine, ...) {
    (void)Engine;
    return GCVSTATUS_OK;
}

/* ------------------------------------------------------------------------ */
/* Test-only helper (the single non-gco export; used by                      */
/* tests/test_nac_gal_soft2d.c to isolate engine state between cases).       */
/* ------------------------------------------------------------------------ */
void nac_gal_soft2d_test_reset(void) {
    int i;
    eng_lock();
    for (i = 0; i < s_count; i++) {
        struct shim_surf *s = s_tab[i];
        if (!s) continue;
        if (s->owned && s->logical) free(s->logical);
        s->magic = 0;
        free(s);
        s_tab[i] = 0;
    }
    s_count = 0;
    for (i = 0; i < MAX_SURFS; i++) {
        g_phys_map[i].base = 0;
        g_phys_map[i].size = 0;
        g_phys_map[i].used = 0;
    }
    g_phys_bump = GAL_PHYS_BASE;
    memset(&g_2d, 0, sizeof(g_2d));
    /* re-probe the optional host 2D window on the next blit, so a test (or a
     * process that changed NAC_GAL2D_MMIO) starts from a clean slate */
    g_gal2d = 0;
    g_gal2d_state = -1;
    g_ring.head = g_ring.count = 0;
    g_batch_enabled = 0;
    g_gal2d_ext = -1;
    g_gal2d_cache_valid = 0;
    memset(&g_gal2d_cregs, 0, sizeof(g_gal2d_cregs));
    g_gal2d_stats = -1;
    g_gal2d_st_hit = g_gal2d_st_copy = g_gal2d_st_blend = 0;
    g_gal2d_st_sw = g_gal2d_st_premult = g_gal2d_st_fmt = 0;
    g_gal2d_st_scale = g_gal2d_st_overlap = g_gal2d_st_gva = 0;
    g_gal2d_st_status = g_gal2d_st_cache = g_gal2d_st_dst = 0;
    g_gal2d_st_mmio = g_gal2d_st_ops = g_gal2d_st_logs = 0;
    g_gal2d_st_fmt_copy = g_gal2d_st_fmt_composite = 0;
    g_gal2d_st_format_count = g_gal2d_st_alpha_seen = 0;
    g_layer_alpha = -1;
    g_layer_trace = -1;
    g_layer_trace_logs = 0;
    eng_unlock();
}
