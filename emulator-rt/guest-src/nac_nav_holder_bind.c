/* nac_nav_holder_bind.c - resolve the LIVE libNavKit.NDS.so base and
 * IActiveUserProfileManager holder at runtime, then bind a labelled fixture
 * through the shipped setter.
 *
 * WHY (merged REA verdict notes/re/nds-rc139-profile-dependency-2026-12-06.md)
 *   libNavKit.NDS.so+0x38f8b2cc dereferences r5, the dependency argument of
 *   NLocations::CLocationStorage's constructor. r5 is
 *   NKEServiceHolder<IActiveUserProfileManager>::get(), i.e. [holder+4] with
 *   holder = 0x3ab47344 at the link base. No provider ever writes it because
 *   the shipped CActiveUserProfileManager aborts in its constructor when the
 *   16-byte DeviceSpecificAESKey cannot be persisted through the null
 *   IConfidentialValueStore.
 *
 *   The previous test-double assumed the link VAs were the runtime VAs and was
 *   never bound (run 6: mincore refused; holder vptr mismatch).  This build
 *   resolves the module load bias from /proc/self/maps, validates the mapped
 *   bytes against the shipped opcodes, calls the shipped holder getter, and
 *   only then calls the shipped setter with a labelled fixture object.  A
 *   mismatched base refuses to bind instead of calling an unrelated pointer.
 *
 *   It is a DIAGNOSTIC FIXTURE, not the fix: it bypasses the profile/key
 *   contract to test the causal chain (the 0x38f8b2cc fault must disappear).
 *   It is never the default and no shipped firmware/QML/binary byte is edited.
 *
 * OPT-IN (host switch travels the tile diag-env file)
 *   NAC_RT_NAV_HOLDER_BIND=1   launcher preloads this .so into NavKitApp/GenKit
 *   NAC_NAV_HOLDER_BIND=1      this object's own gate
 *   NAC_NAV_HOLDER_MODE=bind|observe   (default bind)
 *   NAC_NAV_HOLDER_COMMS=NavKitApp     comma list; others are skipped
 *   NAC_NAV_HOLDER_LOG=/tmp/nav-holder.log
 *
 * MARKERS (stderr + /dev/console + optional log; parsed by the evidence note)
 *   NAC_NAV_HOLDER LOAD comm=<name> pid=<n> mode=<bind|observe>
 *   NAC_NAV_HOLDER SKIP comm=<name> reason=comm_not_listed list=<list>
 *   NAC_NAV_HOLDER MAP start=0x.. end=0x.. off=0x.. perms=<s>
 *   NAC_NAV_HOLDER MISS step=map lines=<n> bytes=0x<n>
 *   NAC_NAV_HOLDER BASE bias=0x.. image=0x.. holder=0x.. getter=0x..
 *                      setter=0x.. map_lines=<n> map_bytes=0x<n>
 *   NAC_NAV_HOLDER MANAGER before=0x.. state=real|null
 *   NAC_NAV_HOLDER BIND via=shipped_setter holder=0x.. fake=0x.. after=0x..
 *                      ok=1|0
 *   NAC_NAV_HOLDER WATCH manager=0x.. state=real|fake|null
 *   NAC_NAV_HOLDER OBSERVE_ONLY action=none
 *   NAC_NAV_HOLDER FAIL step=<name> reason=<text> a=0x.. b=0x..
 *   NAC_NAV_HOLDER WORDS set=0x.. set4=0x.. (failure diagnostic)
 *
 * Build: emulator-rt/guest-src/build_nav_holder_bind.sh (zig, guest glibc
 * 2.18 ABI; the build refuses unwind tables / libstdc++).
 */
typedef unsigned int u32;
typedef unsigned long ulong;

extern int open(const char *, int, ...);
extern long read(int, void *, ulong);
extern int close(int);
extern long write(int, const void *, ulong);
extern int vsnprintf(char *, ulong, const char *, __builtin_va_list);
extern char *getenv(const char *);
extern int pthread_create(ulong *, const void *, void *(*)(void *), void *);
extern int pthread_detach(ulong);
extern int usleep(unsigned int);
extern void *calloc(ulong, ulong);

#define O_RDONLY 0
#define O_WRONLY 1
#define O_CREAT 0100
#define O_APPEND 02000
#define BUF 384

/* Shipped-byte facts (libNavKit.NDS.so sha256 ff996fbe...):
 *   image VA 0x37970000, holder 0x3ab47344, holder getter 0x37c7cab4,
 *   holder vtable 0x3a428cd0, get 0x37c74a48, set 0x37c74a50.
 * These are link VAs; runtime address = load bias + link VA. */
#define NAVKIT_IMAGE_VA 0x37970000UL
#define NAVKIT_HOLDER_VA 0x3ab47344UL
#define NAVKIT_HOLDER_GET_VA 0x37c7cab4UL
#define NAVKIT_HOLDER_VTABLE_VA 0x3a428cd0UL
#define NAVKIT_GET_VA 0x37c74a48UL
#define NAVKIT_SET_VA 0x37c74a50UL

/* Shipped instruction words used as a base check before any call. */
#define ARM_LDR_R0_R0_4 0xe5900004u /* get: ldr r0,[r0,#4]  */
#define ARM_STR_R1_R0_4 0xe5801004u /* set: str r1,[r0,#4]  */
#define ARM_BX_LR 0xe12fff1eu
#define ARM_PUSH_R3_R4_R5_LR 0xe92d4038u /* holder getter prologue */
#define ELF_MAGIC 0x464c457fu

#define MAXMAPS 160
struct mapent {
    ulong start, end, off;
    char perms[5];
    int nav;
};

static struct mapent g_maps[MAXMAPS];
static int g_nmaps;
static ulong g_map_bytes;

#ifdef NAC_NAV_HOLDER_TEST
/* Host-test hook (tests/nav_holder_maps_harness.c): read a fixture maps file
 * instead of the live process so the multi-page reader is pinned offline. */
static const char *g_maps_path = "/proc/self/maps";
#define MAPS_PATH g_maps_path
#else
#define MAPS_PATH "/proc/self/maps"
#endif

static ulong g_bias, g_holder, g_get, g_set, g_fake, g_last_manager;
static int g_have_base, g_done, g_bound, g_mode_bind = 1, g_words;
static int g_log = -1;
static ulong g_fail_sig;

static int streq(const char *a, const char *b)
{
    if (!a || !b) return 0;
    while (*a && *a == *b) { a++; b++; }
    return *a == *b;
}

static void memzero(void *p, ulong n)
{
    unsigned char *b = (unsigned char *)p;
    ulong i;
    for (i = 0; i < n; i++) b[i] = 0;
}

static void emit(const char *buf, int n)
{
    int con;
    if (n <= 0) return;
    if (g_log >= 0) {
        long w = write(g_log, buf, (ulong)n);
        (void)w;
    }
    {
        long w = write(2, buf, (ulong)n);
        (void)w;
    }
    con = open("/dev/console", O_WRONLY, 0);
    if (con >= 0) {
        long w = write(con, buf, (ulong)n);
        (void)w;
        close(con);
    }
}

static void emitf(const char *fmt, ...)
{
    char buf[BUF];
    __builtin_va_list ap;
    int n;
    __builtin_va_start(ap, fmt);
    n = vsnprintf(buf, sizeof buf, fmt, ap);
    __builtin_va_end(ap);
    emit(buf, n);
}

/* Log a failure stage only when the (stage, a, b) tuple changes: a poll that
 * keeps failing must not flood the serial line. */
static void fail(const char *step, const char *reason, ulong a, ulong b)
{
    ulong sig = a ^ (b + 0x9e3779b9UL);
    const char *p = step;
    while (*p) sig = (sig << 5) - sig + (unsigned char)*p++;
    if (sig == g_fail_sig) return;
    g_fail_sig = sig;
    emitf("NAC_NAV_HOLDER FAIL step=%s reason=%s a=0x%lx b=0x%lx\n",
          step, reason, a, b);
}

static ulong parse_hex(const char **pp)
{
    ulong v = 0;
    const char *s = *pp;
    for (;;) {
        char c = *s;
        unsigned d;
        if (c >= '0' && c <= '9') d = (unsigned)(c - '0');
        else if (c >= 'a' && c <= 'f') d = (unsigned)(c - 'a' + 10);
        else if (c >= 'A' && c <= 'F') d = (unsigned)(c - 'A' + 10);
        else break;
        v = (v << 4) | d;
        s++;
    }
    *pp = s;
    return v;
}

static int line_has(const char *p, const char *end, const char *needle)
{
    const char *a;
    for (a = p; a < end; a++) {
        const char *x = a, *y = needle;
        while (x < end && *y && *x == *y) { x++; y++; }
        if (!*y) return 1;
    }
    return 0;
}

static int load_maps(void)
{
    static char buf[131072];
    ulong total = 0;
    int fd;
    char *p;
    g_nmaps = 0;
    fd = open(MAPS_PATH, O_RDONLY, 0);
    if (fd < 0) return -1;
    /* /proc/self/maps is a seq_file: Linux 3.10 returns at most one 4 KiB
     * page per read() (2026-12-06 run 1: a single read saw 58 lines and the
     * libNavKit mapping was beyond it). Read to EOF. */
    for (;;) {
        long n;
        if (total >= sizeof buf - 1) break;
        n = read(fd, buf + total, (ulong)(sizeof buf - 1 - total));
        if (n < 0) { close(fd); return -1; }
        if (n == 0) break;
        total += (ulong)n;
    }
    close(fd);
    if (total == 0) return -1;
    buf[total] = 0;
    g_map_bytes = total;
    p = buf;
    while (p && *p && g_nmaps < MAXMAPS) {
        char *nl = p;
        struct mapent *e;
        const char *q;
        while (*nl && *nl != '\n') nl++;
        e = &g_maps[g_nmaps];
        memzero(e, sizeof *e);
        q = p;
        e->start = parse_hex(&q);
        if (*q != '-') goto next;
        q++;
        e->end = parse_hex(&q);
        if (*q != ' ' || q + 5 > nl) goto next;
        q++;
        e->perms[0] = q[0];
        e->perms[1] = q[1];
        e->perms[2] = q[2];
        e->perms[3] = q[3];
        e->perms[4] = 0;
        q += 4;
        if (*q == ' ') q++;
        e->off = parse_hex(&q);
        e->nav = line_has(p, nl, "libNavKit.NDS.so");
        g_nmaps++;
next:
        p = (*nl == '\n') ? nl + 1 : 0;
    }
    return 0;
}

static int in_map(ulong addr, ulong len, int need_x, int need_w)
{
    int i;
    if (addr + len < addr) return 0;
    for (i = 0; i < g_nmaps; i++) {
        const struct mapent *e = &g_maps[i];
        if (addr < e->start || addr + len > e->end) continue;
        if (e->perms[0] != 'r') continue;
        if (need_x && e->perms[2] != 'x') continue;
        if (need_w && e->perms[1] != 'w') continue;
        return 1;
    }
    return 0;
}

static int u32_ok(ulong addr, u32 value)
{
    return in_map(addr, 4, 0, 0) && *(volatile u32 *)addr == value;
}

static u32 rd(ulong addr)
{
    if (!in_map(addr, 4, 0, 0)) return 0xffffffffu;
    return *(volatile u32 *)addr;
}

static int navkit_bias(ulong *out)
{
    int i, have = 0;
    ulong bias = 0;
    static int logged;
    for (i = 0; i < g_nmaps; i++) {
        const struct mapent *e = &g_maps[i];
        ulong link, cand;
        if (!e->nav) continue;
        if (!logged) {
            emitf("NAC_NAV_HOLDER MAP start=0x%lx end=0x%lx off=0x%lx "
                  "perms=%s\n", e->start, e->end, e->off, e->perms);
        }
        /* Only the file-offset-0 mapping of PT_LOAD #0 gives the image base:
         * its p_vaddr is 0x37970000. The RW segment's p_vaddr - p_offset is
         * 0x37978000, so a "one constant for every mapping" rule reports a
         * false 0x8000 disagreement (run 2, 2026-12-06). */
        if (e->off != 0) continue;
        link = NAVKIT_IMAGE_VA;
        if (e->start < link) continue;
        cand = e->start - link;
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

/* Labelled fixture IActiveUserProfileManager.  The constructor only registers
 * the observer subobject through virtual slot +8; every slot returns 0 so the
 * fixture can never look like a live profile.  The object is calloc'd (not in
 * .bss) so a later delete cannot free a static page. */
static int fixture_stub(void *self)
{
    (void)self;
    return 0;
}

static void *fixture_vt[24];

static int resolve_and_bind(void)
{
    ulong bias = 0, image, hget, get, set, holder, vptr, mgr, after;

    if (g_done) return g_bound;
    if (load_maps() != 0) {
        fail("maps", "read_failed", 0, 0);
        return 0;
    }
    if (!navkit_bias(&bias)) {
        static int miss_logged;
        if (!miss_logged) {
            miss_logged = 1;
            emitf("NAC_NAV_HOLDER MISS step=map lines=%d bytes=0x%lx\n",
                  g_nmaps, g_map_bytes);
        }
        fail("map", "libnavkit_mapping_missing", 0, 0);
        return 0;
    }
    image = bias + NAVKIT_IMAGE_VA;
    if (!in_map(image, 4, 0, 0) || *(volatile u32 *)image != ELF_MAGIC) {
        fail("elf", "image_magic_mismatch", bias, image);
        return 0;
    }
    hget = bias + NAVKIT_HOLDER_GET_VA;
    get = bias + NAVKIT_GET_VA;
    set = bias + NAVKIT_SET_VA;
    if (!u32_ok(set, ARM_STR_R1_R0_4) || !u32_ok(set + 4, ARM_BX_LR)) {
        if (!g_words) {
            g_words = 1;
            emitf("NAC_NAV_HOLDER WORDS set=0x%08x set4=0x%08x\n",
                  rd(set), rd(set + 4));
        }
        fail("setter", "opcode_mismatch", bias, set);
        return 0;
    }
    if (!u32_ok(get, ARM_LDR_R0_R0_4) || !u32_ok(get + 4, ARM_BX_LR)) {
        if (!g_words) {
            g_words = 1;
            emitf("NAC_NAV_HOLDER WORDS get=0x%08x get4=0x%08x\n",
                  rd(get), rd(get + 4));
        }
        fail("getter", "opcode_mismatch", bias, get);
        return 0;
    }
    if (!u32_ok(hget, ARM_PUSH_R3_R4_R5_LR)) {
        if (!g_words) {
            g_words = 1;
            emitf("NAC_NAV_HOLDER WORDS hget=0x%08x\n", rd(hget));
        }
        fail("holder_getter", "opcode_mismatch", bias, hget);
        return 0;
    }
    if (!in_map(hget, 4, 1, 0)) {
        fail("holder_getter", "unmapped", bias, hget);
        return 0;
    }
    holder = ((ulong (*)(void))hget)();
    if (holder != bias + NAVKIT_HOLDER_VA) {
        fail("holder_address", "getter_return_mismatch", holder,
             bias + NAVKIT_HOLDER_VA);
        return 0;
    }
    if (!in_map(holder, 8, 0, 1)) {
        fail("holder", "page_unmapped", bias, holder);
        return 0;
    }
    vptr = *(volatile u32 *)holder;
    if (vptr != bias + NAVKIT_HOLDER_VTABLE_VA) {
        fail("holder_vptr", "not_shipped_vtable", vptr,
             bias + NAVKIT_HOLDER_VTABLE_VA);
        return 0;
    }
    if (!u32_ok(vptr, get) || !u32_ok(vptr + 4, set)) {
        fail("holder_vtable", "slot_mismatch", vptr, get);
        return 0;
    }
    g_bias = bias;
    g_holder = holder;
    g_get = *(volatile u32 *)vptr;
    g_set = *(volatile u32 *)(vptr + 4);
    g_have_base = 1;
    emitf("NAC_NAV_HOLDER BASE bias=0x%lx image=0x%lx holder=0x%lx "
          "getter=0x%lx setter=0x%lx map_lines=%d map_bytes=0x%lx\n",
          bias, image, holder, g_get, g_set, g_nmaps, g_map_bytes);
    mgr = ((ulong (*)(ulong))g_get)(holder);
    g_last_manager = mgr;
    emitf("NAC_NAV_HOLDER MANAGER before=0x%lx state=%s\n", mgr,
          mgr ? "real" : "null");
    if (mgr) {
        g_done = 1;
        g_bound = 1;
        return 1;
    }
    if (!g_mode_bind) {
        emitf("NAC_NAV_HOLDER OBSERVE_ONLY action=none\n");
        g_done = 1;
        return 0;
    }
    g_fake = (ulong)calloc(1, 256);
    if (!g_fake) {
        fail("fixture", "calloc_failed", 0, 0);
        return 0;
    }
    {
        int i;
        for (i = 0; i < 24; i++) fixture_vt[i] = (void *)fixture_stub;
    }
    *(volatile u32 *)g_fake = (u32)(ulong)fixture_vt;
    ((void (*)(ulong, ulong))g_set)(holder, g_fake);
    after = *(volatile u32 *)(holder + 4);
    emitf("NAC_NAV_HOLDER BIND via=shipped_setter holder=0x%lx fake=0x%lx "
          "after=0x%lx ok=%d\n", holder, g_fake, after,
          after == g_fake ? 1 : 0);
    if (after != g_fake) {
        fail("bind", "readback_mismatch", after, g_fake);
        return 0;
    }
    g_done = 1;
    g_bound = 1;
    return 1;
}

static void *watch(void *arg)
{
    int i;
    (void)arg;
    for (i = 0; i < 900; i++) {
        if (!g_done) {
            resolve_and_bind();
        } else if (g_have_base && g_holder) {
            if (in_map(g_holder, 8, 0, 0) &&
                *(volatile u32 *)g_holder == g_bias + NAVKIT_HOLDER_VTABLE_VA) {
                ulong mgr = ((ulong (*)(ulong))g_get)(g_holder);
                if (mgr != g_last_manager) {
                    const char *state = "other";
                    if (mgr == g_fake) state = "fake";
                    else if (mgr) state = "real";
                    else state = "null";
                    emitf("NAC_NAV_HOLDER WATCH manager=0x%lx state=%s\n",
                          mgr, state);
                    g_last_manager = mgr;
                }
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

static int comm_listed(const char *list, const char *comm)
{
    const char *p = list;
    while (p && *p) {
        const char *q = p;
        ulong n, i;
        int ok = 1;
        while (*q && *q != ',') q++;
        n = (ulong)(q - p);
        for (i = 0; i < n; i++) {
            if (p[i] != comm[i]) { ok = 0; break; }
        }
        if (ok && comm[n] == 0) return 1;
        p = (*q == ',') ? q + 1 : q;
    }
    return 0;
}

__attribute__((constructor)) static void init(void)
{
    const char *on = getenv("NAC_NAV_HOLDER_BIND");
    const char *log;
    const char *mode;
    const char *comms;
    char comm[32];
    ulong tid;

    if (!streq(on, "1")) return;
    log = getenv("NAC_NAV_HOLDER_LOG");
    if (log && *log) g_log = open(log, O_WRONLY | O_CREAT | O_APPEND, 0644);
    mode = getenv("NAC_NAV_HOLDER_MODE");
    if (mode && mode[0] == 'o') g_mode_bind = 0;
    read_comm(comm, sizeof comm);
    comms = getenv("NAC_NAV_HOLDER_COMMS");
    if (!comms || !*comms) comms = "NavKitApp";
    if (!comm_listed(comms, comm)) {
        emitf("NAC_NAV_HOLDER SKIP comm=%s reason=comm_not_listed list=%s\n",
              comm[0] ? comm : "?", comms);
        return;
    }
    emitf("NAC_NAV_HOLDER LOAD comm=%s mode=%s module=libNavKit.NDS.so\n",
          comm[0] ? comm : "?", g_mode_bind ? "bind" : "observe");
    resolve_and_bind();
    if (pthread_create(&tid, 0, watch, 0) == 0) {
        pthread_detach(tid);
    } else {
        emitf("NAC_NAV_HOLDER WATCH_INACTIVE reason=pthread_create_failed\n");
    }
}
