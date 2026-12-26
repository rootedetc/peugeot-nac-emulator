/* nac_nav_holder_bind.c - minimal RAM-only LD_PRELOAD shim for W4 NavKitApp.
 *
 * Scoped strictly to comm == "NavKitApp" and gated by NAC_NAV_HOLDER_BIND=1.
 * Zero edits to shipped firmware/QML/binary bytes, zero text-page writes,
 * zero mprotect calls, and zero fake map renders.
 *
 * Why this shim exists (notes/re/nav-location-store-2026-12-11.md,
 * notes/re/nav-post-fdwatch-2026-12-12.md, commit f7378d9e):
 *   1. The only shipped IConfidentialValueStore in W4 44.07.33.32 is
 *      CNullConfidentialValueStore (set=0 @ 0x3822740c, get=-1 @ 0x38227414).
 *      Because CActiveUserProfileManager cannot persist DeviceSpecificAESKey,
 *      NKEServiceHolder<IActiveUserProfileManager> (0x3ab47344) stays NULL.
 *      After NavKitApp prints "Press Ctrl-C or 'Q' to quit",
 *      NLocations::CLocationStorage (0x38f8b22c) dereferences NULL at
 *      0x38f8b2cc (`ldr lr, [r5]`).
 *      This shim binds a labelled, contract-faithful fixture (real
 *      pthread_mutex_t at +0x38, register-observer at +0x08, NULL elsewhere)
 *      exclusively through the shipped setter (0x37c74a50) when holder+4 is 0.
 *   2. Once CLocationStorage registers its observer, the next W4 stop is a
 *      NULL FDWatcher singleton (0x381ab2f0 -> 0x3823a168). When
 *      NAC_NAV_HOLDER_FDWATCH=1 (or NAC_RT_NAV_HOLDER_TRACE=fdwatch) is set,
 *      ensure_fdwatch() verifies 13 pinned opcodes and calls the shipped
 *      idempotent FDWatcher factory (0x381ac2d8, slot 0x3ab6997c).
 *
 * Pinned image: usr/lib/navkit/libNavKit.NDS.so
 *   SHA-256 ff996fbea0c7b42dcdf6fb3384eef885b2b69f5c130c6e42969ff762fad3950e
 *
 * vehicle_tested=false, installable=false, installability_verified=false.
 */

typedef unsigned char u8;
typedef unsigned int u32;
typedef unsigned long ulong;

extern int open(const char *, int, ...);
extern long read(int, void *, ulong);
extern long write(int, const void *, ulong);
extern int close(int);
extern int getpid(void);
extern char *getenv(const char *);
extern int pthread_create(ulong *, const void *, void *(*)(void *), void *);
extern int pthread_detach(ulong);
extern int usleep(unsigned int);
extern int vsnprintf(char *, ulong, const char *, __builtin_va_list);
extern int pthread_mutex_init(void *, const void *);
extern int pthread_mutex_lock(void *);
extern int pthread_mutex_unlock(void *);

#define O_RDONLY 0
#define O_WRONLY 1
#define O_CREAT  0100
#define O_APPEND 02000

#ifndef NAC_NAV_HOLDER_EXPECT_MUTEX
#define NAC_NAV_HOLDER_EXPECT_MUTEX 24
#endif

/* Pinned VAs in libNavKit.NDS.so (PT_LOAD #0: vaddr = 0x37970000 + fileoff). */
#define NAVKIT_IMAGE_VA         0x37970000UL
#define NAVKIT_HOLDER_VA        0x3ab47344UL
#define NAVKIT_HOLDER_GET_VA    0x37c7cab4UL
#define NAVKIT_HOLDER_VTABLE_VA 0x3a428cd0UL
#define NAVKIT_GET_VA           0x37c74a48UL
#define NAVKIT_SET_VA           0x37c74a50UL
#define NAVKIT_NULLSET_VA       0x3822740cUL
#define NAVKIT_NULLGET_VA       0x38227414UL
#define NAVKIT_OBS_CONSUMER_VA  0x38f8b22cUL
#define LOCATION_OBSERVER_VPTR  0x3a474454UL

/* Shipped idempotent FDWatcher factory (commit f7378d9e). */
#define FDWATCH_INIT 0x381ac2d8UL
#define FDWATCH_SLOT 0x3ab6997cUL

/* Pinned ARM32 instructions. */
#define ELF_MAGIC            0x464c457fu
#define ARM_LDR_R0_R0_4      0xe5900004u
#define ARM_STR_R1_R0_4      0xe5801004u
#define ARM_BX_LR            0xe12fff1eu
#define ARM_PUSH_R3_R4_R5_LR 0xe92d4038u
#define ARM_SET_WORD         0xe3a00000u
#define ARM_GET_WORD         0xe3e00000u
#define ARM_STR_R5_R4_40     0xe5845040u
#define ARM_STR_R3_R4_38     0xe5843038u
#define ARM_LDR_LR_R5        0xe595e000u

/* Labelled IActiveUserProfileManager stand-in fixture layout. */
#define FX_VPTR    0x00
#define FX_VPTR2   0x04
#define FX_REG     0x08
#define FX_V34W    0x34
#define FX_MUTEX   0x38
#define FX_SIZE    0x68

#define SLOT_BASE  0x00
#define SLOT_REG   0x08
#define SLOT_DTOR1 0x0c
#define SLOT_DTOR2 0x10

#define MAXMAPS 192

struct mapent {
    ulong start, end, off;
    char perms[5];
    int nav;
};

static struct mapent g_maps[MAXMAPS];
static int g_nmaps;
static ulong g_map_bytes;

static ulong g_bias, g_holder, g_get, g_set, g_fake, g_last_manager;
static int g_have_base, g_done, g_bound;
static int g_fdwatch, g_reg_logs, g_base_logs, g_dtor_calls;
static int g_log = -1;
static ulong g_fail_sig;

static u8 g_fixture[FX_SIZE] __attribute__((aligned(16)));
static void *g_fixture_vt[24] __attribute__((aligned(16)));

static int streq(const char *a, const char *b)
{
    if (!a || !b) return 0;
    while (*a && *b && *a == *b) { a++; b++; }
    return *a == 0 && *b == 0;
}

static void memzero(void *p, ulong n)
{
    u8 *b = (u8 *)p;
    ulong i;
    for (i = 0; i < n; i++) b[i] = 0;
}

static void emit(const char *buf, int n)
{
    if (n <= 0) return;
    /* Write to stderr (fd 2, captured by journald on navkit.service). */
    (void)write(2, buf, (ulong)n);
    if (g_log >= 0) (void)write(g_log, buf, (ulong)n);
}

static void emitf(const char *fmt, ...)
{
    char buf[512];
    int n;
    __builtin_va_list ap;
    __builtin_va_start(ap, fmt);
    n = vsnprintf(buf, sizeof buf, fmt, ap);
    __builtin_va_end(ap);
    if (n < 0) return;
    if (n >= (int)sizeof buf) n = (int)sizeof buf - 1;
    emit(buf, n);
}

static void fail(const char *step, const char *reason, ulong a, ulong b)
{
    ulong sig = (ulong)(unsigned char)step[0] ^ ((ulong)(unsigned char)reason[0] << 8)
                ^ (a << 1) ^ (b << 2);
    if (sig == g_fail_sig) return;
    g_fail_sig = sig;
    emitf("NAC_NAV_HOLDER FAIL step=%s reason=%s a=0x%lx b=0x%lx\n",
          step, reason, a, b);
}

static ulong parse_hex(const char **pp)
{
    const char *p = *pp;
    ulong v = 0;
    while (*p) {
        char c = *p;
        if (c >= '0' && c <= '9') v = (v << 4) | (ulong)(c - '0');
        else if (c >= 'a' && c <= 'f') v = (v << 4) | (ulong)(c - 'a' + 10);
        else if (c >= 'A' && c <= 'F') v = (v << 4) | (ulong)(c - 'A' + 10);
        else break;
        p++;
    }
    *pp = p;
    return v;
}

static int line_has(const char *p, const char *end, const char *needle)
{
    const char *q;
    for (q = p; q < end; q++) {
        const char *a = q, *b = needle;
        while (a < end && *b && *a == *b) { a++; b++; }
        if (*b == 0) return 1;
    }
    return 0;
}

static int load_maps(void)
{
    char buf[4096];
    char line[512];
    int fd, li = 0;
    long n, i;

    g_nmaps = 0;
    g_map_bytes = 0;
    fd = open("/proc/self/maps", O_RDONLY, 0);
    if (fd < 0) return -1;
    while ((n = read(fd, buf, sizeof buf)) > 0) {
        g_map_bytes += (ulong)n;
        for (i = 0; i < n; i++) {
            char c = buf[i];
            if (c == '\n') {
                if (g_nmaps < MAXMAPS && li > 0) {
                    const char *p = line;
                    const char *end = line + li;
                    ulong start = parse_hex(&p);
                    if (*p == '-') {
                        ulong eaddr, off;
                        int k;
                        p++;
                        eaddr = parse_hex(&p);
                        while (p < end && *p == ' ') p++;
                        for (k = 0; k < 4 && p < end; k++)
                            g_maps[g_nmaps].perms[k] = *p++;
                        g_maps[g_nmaps].perms[4] = 0;
                        while (p < end && *p == ' ') p++;
                        off = parse_hex(&p);
                        g_maps[g_nmaps].start = start;
                        g_maps[g_nmaps].end = eaddr;
                        g_maps[g_nmaps].off = off;
                        g_maps[g_nmaps].nav = line_has(p, end, "libNavKit.NDS.so");
                        g_nmaps++;
                    }
                }
                li = 0;
            } else if (li < (int)sizeof line - 1) {
                line[li++] = c;
            }
        }
    }
    close(fd);
    return 0;
}

static int in_map(ulong addr, ulong len, int need_x, int need_w)
{
    int i;
    if (addr + len < addr) return 0;
    for (i = 0; i < g_nmaps; i++) {
        const struct mapent *e = &g_maps[i];
        if (addr >= e->start && addr + len <= e->end) {
            if (need_x && e->perms[2] != 'x') return 0;
            if (need_w && e->perms[1] != 'w') return 0;
            return 1;
        }
    }
    return 0;
}

static u32 rd(ulong addr)
{
    return *(volatile u32 *)addr;
}

static int u32_ok(ulong addr, u32 value)
{
    return in_map(addr, 4, 0, 0) && rd(addr) == value;
}

static int navkit_bias(ulong *out)
{
    int i, have = 0;
    ulong bias = 0;
    static int logged;
    for (i = 0; i < g_nmaps; i++) {
        const struct mapent *e = &g_maps[i];
        ulong cand;
        if (!e->nav) continue;
        if (!logged) {
            emitf("NAC_NAV_HOLDER MAP start=0x%lx end=0x%lx off=0x%lx perms=%s\n",
                  e->start, e->end, e->off, e->perms);
        }
        /* Only PT_LOAD #0 (file offset 0, p_vaddr 0x37970000) gives the bias. */
        if (e->off != 0 || e->start < NAVKIT_IMAGE_VA) continue;
        cand = e->start - NAVKIT_IMAGE_VA;
        if (!have) {
            bias = cand;
            have = 1;
        } else if (bias != cand) {
            fail("bias", "two_offset0_bases", bias, cand);
            return 0;
        }
    }
    logged = 1;
    if (!have) return 0;
    *out = bias;
    return 1;
}

/* Verify all 13 pinned opcodes/literals before calling shipped FDWatcher init. */
static int fdwatch_image(ulong bias)
{
    static const u32 pins[][2] = {
        {FDWATCH_INIT, 0xe92d4038u}, {0x381ac2e4UL, 0xe5904010u},
        {0x381ac2f0UL, 0xe3a00f4eu}, /* new(312) */
        {0x381ac300UL, 0xebffff2eu}, /* ctor */
        {0x381ac30cUL, 0xe5845010u}, {0x381ac334UL, 0xeafffb9eu},
        {0x381ac344UL, (u32)(FDWATCH_SLOT - 0x10 - 0x381ac2e8UL)},
        {0x381ac348UL, (u32)(FDWATCH_SLOT - 0x10 - 0x381ac310UL)},
        {0x381ab33cUL, (u32)(FDWATCH_SLOT - 0x10 - 0x381ab2f4UL)},
        {0x381ab250UL, 0xe2800018u}, {0x381ab258UL, 0xeb023bb7u},
        {0x3823a150UL, 0xe2806038u}, {0x3823a164UL, 0xebe5c396u}
    };
    unsigned i;
    for (i = 0; i < sizeof pins / sizeof pins[0]; i++) {
        if (!u32_ok(bias + pins[i][0], pins[i][1])) return 0;
    }
    return 1;
}

static void ensure_fdwatch(void)
{
    ulong slot = g_bias + FDWATCH_SLOT;
    if (!in_map(slot, 4, 0, 1) || !fdwatch_image(g_bias)) {
        emitf("NAC_NAV_HOLDER FDWATCH refused=map_or_image\n");
        return;
    }
    if (rd(slot)) {
        emitf("NAC_NAV_HOLDER FDWATCH existing=0x%lx\n", (ulong)rd(slot));
        return;
    }
    emitf("NAC_NAV_HOLDER FDWATCH init slot=0x%lx\n", slot);
    ((void (*)(void))(g_bias + FDWATCH_INIT))();
    emitf("NAC_NAV_HOLDER FDWATCH after=0x%lx\n", (ulong)rd(slot));
}

static ulong slot_register(ulong self, ulong obs)
{
    const ulong top = (ulong)g_fixture;
    int n = ++g_reg_logs;
    if (self != top || !in_map(top, FX_SIZE, 0, 1) ||
        *(volatile u32 *)top != (u32)(ulong)g_fixture_vt) {
        emitf("NAC_NAV_HOLDER SLOT8 self=0x%lx r1=0x%lx stored=0x0 n=%d "
              "refused=not_our_block expected=0x%lx\n", self, obs, n, top);
        return 0;
    }
    *(volatile u32 *)(top + FX_REG) = (u32)obs;
    emitf("NAC_NAV_HOLDER SLOT8 self=0x%lx r1=0x%lx stored=0x%lx n=%d\n",
          self, obs, (ulong)*(volatile u32 *)(top + FX_REG), n);
    if (g_fdwatch && n == 1 && obs && !(obs & 3)) ensure_fdwatch();
    if (obs && !(obs & 3) && in_map(obs, 4, 0, 0)) {
        ulong vt = *(volatile u32 *)obs;
        emitf("NAC_NAV_HOLDER OBSERVER_PROBE obs=0x%lx w0=0x%lx mapped=1 "
              "match_location34=%d\n", obs, vt,
              vt == (u32)(g_bias + LOCATION_OBSERVER_VPTR));
    } else {
        emitf("NAC_NAV_HOLDER OBSERVER_PROBE obs=0x%lx unread=1\n", obs);
    }
    return 0;
}

static ulong slot_base(ulong self)
{
    emitf("NAC_NAV_HOLDER SLOT base self=0x%lx n=%d\n", self, ++g_base_logs);
    return 0;
}

static ulong slot_dtor(ulong self)
{
    g_dtor_calls++;
    emitf("NAC_NAV_HOLDER DTOR self=0x%lx kept=1\n", self);
    return self;
}

static int build_fixture(void)
{
    u8 *o = g_fixture;
    int rc, rt;

    memzero(o, sizeof g_fixture);
    memzero(g_fixture_vt, sizeof g_fixture_vt);
    /* Unimplemented slots remain NULL so stray calls fail loudly. */
    g_fixture_vt[SLOT_BASE / 4]  = (void *)(ulong)slot_base;
    g_fixture_vt[SLOT_REG / 4]   = (void *)(ulong)slot_register;
    g_fixture_vt[SLOT_DTOR1 / 4] = (void *)(ulong)slot_dtor;
    g_fixture_vt[SLOT_DTOR2 / 4] = (void *)(ulong)slot_dtor;

    /* Real 24-byte mutex at +0x38; nothing is written over +0x38..+0x4f. */
    rc = pthread_mutex_init(o + FX_MUTEX, 0);
    *(volatile u32 *)(o + FX_VPTR)  = (u32)(ulong)g_fixture_vt;
    *(volatile u32 *)(o + FX_VPTR2) = (u32)(ulong)g_fixture_vt;
    *(volatile u32 *)(o + FX_V34W)  = 0;

    if (rc != 0) {
        emitf("NAC_NAV_HOLDER FIXTURE obj=0x%lx vptr=0x%lx mutex_off=0x%x "
              "mutex_rc=%d mutex_roundtrip=-1 slot08_store=1\n",
              (ulong)o, (ulong)g_fixture_vt, (unsigned)FX_MUTEX, rc);
        fail("fixture", "mutex_init_failed", (ulong)rc, (ulong)o);
        return 0;
    }
    rt = pthread_mutex_lock(o + FX_MUTEX);
    if (rt == 0) rt = pthread_mutex_unlock(o + FX_MUTEX);
    emitf("NAC_NAV_HOLDER FIXTURE obj=0x%lx vptr=0x%lx mutex_off=0x%x "
          "mutex_size=%u mutex_rc=%d mutex_roundtrip=%d slot08_store=1\n",
          (ulong)o, (ulong)g_fixture_vt, (unsigned)FX_MUTEX,
          (unsigned)NAC_NAV_HOLDER_EXPECT_MUTEX, rc, rt);
    if (rt != 0) {
        fail("fixture", "mutex_not_usable", (ulong)rt, (ulong)o);
        return 0;
    }
    return 1;
}

static int resolve_and_bind(void)
{
    ulong bias = 0, image, hget, get, set, holder, vptr, mgr, after, got, fake;

    if (g_done) return g_bound;
    if (load_maps() != 0) {
        fail("maps", "read_failed", 0, 0);
        return 0;
    }
    if (!navkit_bias(&bias)) {
        fail("map", "libnavkit_mapping_missing", 0, 0);
        return 0;
    }
    image = bias + NAVKIT_IMAGE_VA;
    if (!in_map(image, 4, 0, 0) || rd(image) != ELF_MAGIC) {
        fail("elf", "image_magic_mismatch", bias, image);
        return 0;
    }
    hget = bias + NAVKIT_HOLDER_GET_VA;
    get  = bias + NAVKIT_GET_VA;
    set  = bias + NAVKIT_SET_VA;
    if (!u32_ok(set, ARM_STR_R1_R0_4) || !u32_ok(set + 4, ARM_BX_LR)) {
        fail("setter", "opcode_mismatch", bias, set);
        return 0;
    }
    if (!u32_ok(get, ARM_LDR_R0_R0_4) || !u32_ok(get + 4, ARM_BX_LR)) {
        fail("getter", "opcode_mismatch", bias, get);
        return 0;
    }
    if (!u32_ok(hget, ARM_PUSH_R3_R4_R5_LR) || !in_map(hget, 4, 1, 0)) {
        fail("holder_getter", "opcode_mismatch", bias, hget);
        return 0;
    }
    holder = ((ulong (*)(void))hget)();
    if (holder != bias + NAVKIT_HOLDER_VA || !in_map(holder, 8, 0, 1)) {
        fail("holder", "getter_return_mismatch", holder, bias + NAVKIT_HOLDER_VA);
        return 0;
    }
    vptr = rd(holder);
    if (vptr != bias + NAVKIT_HOLDER_VTABLE_VA ||
        !u32_ok(vptr, get) || !u32_ok(vptr + 4, set)) {
        fail("holder_vptr", "not_shipped_vtable", vptr, bias + NAVKIT_HOLDER_VTABLE_VA);
        return 0;
    }
    g_bias   = bias;
    g_holder = holder;
    g_get    = rd(vptr);
    g_set    = rd(vptr + 4);
    g_have_base = 1;
    emitf("NAC_NAV_HOLDER BASE bias=0x%lx image=0x%lx holder=0x%lx "
          "getter=0x%lx setter=0x%lx fdwatch=%d\n",
          bias, image, holder, g_get, g_set, g_fdwatch);
    {
        ulong ns = bias + NAVKIT_NULLSET_VA, ng = bias + NAVKIT_NULLGET_VA;
        int shipped = u32_ok(ns, ARM_SET_WORD) && u32_ok(ng, ARM_GET_WORD) &&
                      u32_ok(ns + 4, ARM_BX_LR) && u32_ok(ng + 4, ARM_BX_LR);
        emitf("NAC_NAV_HOLDER NULSTORE set=0x%08x get=0x%08x shipped=%d\n",
              in_map(ns, 4, 0, 0) ? rd(ns) : 0,
              in_map(ng, 4, 0, 0) ? rd(ng) : 0, shipped);
        if (!shipped) {
            fail("nullstore", "opcode_mismatch", ns, ng);
            return 0;
        }
    }
    if (!u32_ok(bias + NAVKIT_OBS_CONSUMER_VA + 0x7c, ARM_STR_R5_R4_40) ||
        !u32_ok(bias + NAVKIT_OBS_CONSUMER_VA + 0x9c, ARM_STR_R3_R4_38) ||
        !u32_ok(bias + NAVKIT_OBS_CONSUMER_VA + 0xa0, ARM_LDR_LR_R5)) {
        fail("consumer", "opcode_mismatch", bias + NAVKIT_OBS_CONSUMER_VA, 0);
        return 0;
    }
    mgr = ((ulong (*)(ulong))g_get)(holder);
    g_last_manager = mgr;
    if (mgr) {
        emitf("NAC_NAV_HOLDER MANAGER before=0x%lx state=real\n", mgr);
        g_done = 1;
        g_bound = 1;
        return 1;
    }
    emitf("NAC_NAV_HOLDER MANAGER before=0x0 state=null\n");
    if (!build_fixture()) return 0;
    fake = (ulong)g_fixture;
    ((void (*)(ulong, ulong))g_set)(holder, fake);
    after = rd(holder + 4);
    got = ((ulong (*)(ulong))g_get)(holder);
    emitf("NAC_NAV_HOLDER BIND via=shipped_setter holder=0x%lx fake=0x%lx "
          "after=0x%lx getter=0x%lx ok=%d\n", holder, fake, after, got,
          (after == fake && got == fake) ? 1 : 0);
    if (after != fake || got != fake) {
        fail("bind", "readback_mismatch", after, got);
        return 0;
    }
    g_fake = fake;
    g_done = 1;
    g_bound = 1;
    return 1;
}

static void *watch(void *arg)
{
    int i;
    (void)arg;
    for (i = 0; i < 600; i++) {
        if (!g_done) {
            resolve_and_bind();
            usleep(100000);
            continue;
        }
        if (g_have_base && g_holder && in_map(g_holder, 8, 0, 0) &&
            rd(g_holder) == (u32)(g_bias + NAVKIT_HOLDER_VTABLE_VA)) {
            ulong mgr = ((ulong (*)(ulong))g_get)(g_holder);
            if (mgr != g_last_manager) {
                const char *st = !mgr ? "null" : (mgr == g_fake ? "fake" : "other");
                emitf("NAC_NAV_HOLDER WATCH manager=0x%lx state=%s\n", mgr, st);
                g_last_manager = mgr;
            }
        }
        usleep(1000000);
    }
    return 0;
}

static void read_comm(char *out, ulong cap)
{
    int fd;
    long n;
    ulong i;
    out[0] = 0;
    fd = open("/proc/self/comm", O_RDONLY, 0);
    if (fd < 0) return;
    n = read(fd, out, cap - 1);
    close(fd);
    if (n <= 0) { out[0] = 0; return; }
    out[n] = 0;
    for (i = 0; out[i]; i++) {
        if (out[i] == '\n' || out[i] == ' ') { out[i] = 0; break; }
    }
}

__attribute__((constructor)) static void nac_nav_holder_init(void)
{
    const char *on = getenv("NAC_NAV_HOLDER_BIND");
    const char *fdw = getenv("NAC_NAV_HOLDER_FDWATCH");
    const char *sel = getenv("NAC_RT_NAV_HOLDER_TRACE");
    const char *log;
    char comm[32];
    ulong tid;

    if (!streq(on, "1")) return;
    read_comm(comm, sizeof comm);
    if (!streq(comm, "NavKitApp")) return;
    log = getenv("NAC_NAV_HOLDER_LOG");
    if (log && *log) g_log = open(log, O_WRONLY | O_CREAT | O_APPEND, 0644);
    g_fdwatch = streq(fdw, "1") || streq(sel, "fdwatch");
    emitf("NAC_NAV_HOLDER LOAD comm=%s pid=%d module=libNavKit.NDS.so fdwatch=%d\n",
          comm, (int)getpid(), g_fdwatch);
    resolve_and_bind();
    if (pthread_create(&tid, 0, watch, 0) == 0) {
        pthread_detach(tid);
    } else {
        emitf("NAC_NAV_HOLDER WATCH_INACTIVE reason=pthread_create_failed\n");
    }
}
