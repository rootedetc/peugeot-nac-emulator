/* nac_nav_conf_store.c - labelled test-double IConfidentialValueStore preload.
 *
 * WHY (REA verdict 2026-12-06, notes/re/nds-rc139-profile-dependency-2026-12-06.md)
 *   libNavKit.NDS.so+0x38f8b2cc dereferences the null
 *   IActiveUserProfileManager holder.  The shipped
 *   CActiveUserProfileManager ctor obtains the 16-byte DeviceSpecificAESKey
 *   through IConfidentialValueStore; with the null store (get=-1, set=0) it
 *   throws, never registers, and NLocations::CLocationStorage later dies.
 *
 *   The stock path (real pers_admin_svc + PAS/PCL + the shipped
 *   CFileValueStore registration) was observed on 2026-12-06: PCL init rc=0
 *   for navkit and genkit, CPersistence initialized, and the same
 *   0x38f8b2cc SIGSEGV still occurred.  This preload is the labelled
 *   TEST-DOUBLE alternative from the verdict: a fixture store that answers
 *   exactly 16 bytes for "DeviceSpecificAESKey", bound through the shipped
 *   holder setter (0x37c74a50) before the profile manager resolves it.
 *
 *   It is NOT the fix and NOT a shipped byte: no firmware/QML/binary was
 *   edited.  The key is a fixed benign fixture; the marker says so.
 *
 * OPT-IN
 *   NAC_NAV_CONF_STORE=1    the launcher preloads this .so into NavKitApp
 *   NAC_NAV_CONF_STORE_LOG  log path (default /tmp/nav-conf-store.log)
 *
 * MARKERS (stderr + /dev/console, parsed by the evidence note)
 *   NAC_NAV_CONF_STORE LOAD test_double=1 fixture=DeviceSpecificAESKey key_bytes=16
 *   NAC_NAV_CONF_STORE WAIT base=0
 *   NAC_NAV_CONF_STORE READY base=0x... holder=0x... setter=0x...
 *   NAC_NAV_CONF_STORE HOLDER before=0x... after=0x... set=ok|failed
 *   NAC_NAV_CONF_STORE GET key=DeviceSpecificAESKey n=16 rc=16
 *   NAC_NAV_CONF_STORE SET key=DeviceSpecificAESKey n=16 rc=16
 *   NAC_NAV_CONF_STORE INACTIVE reason=no_libnavkit_mapping
 *
 * Build: tools/prepare_rt.py build_nav_conf_store() (zig, -nostdlib, guest
 * glibc 2.18, same ABI recipe as the other guest preloads).  The build fails
 * if the binary carries unwind tables or libstdc++.
 */
extern int open(const char *, int, ...);
extern long read(int, void *, unsigned long);
extern int close(int);
extern long write(int, const void *, unsigned long);
extern int snprintf(char *, unsigned long, const char *, ...);
extern char *getenv(const char *);
extern int pthread_create(unsigned long *, const void *,
                          void *(*)(void *), void *);
extern int pthread_detach(unsigned long);
extern int usleep(unsigned int);
extern int dl_iterate_phdr(int (*)(void *, unsigned long), void *);
extern int mincore(void *addr, unsigned long length, unsigned char *vec);

typedef struct {
    unsigned int dlpi_addr;
    const char *dlpi_name;
    const void *dlpi_phdr;
    unsigned short dlpi_phnum;
} DlPhdrInfo;

#define O_RDONLY 0
#define BUF 320

typedef unsigned long ulong;

/* Shipped-byte facts (libNavKit.NDS.so sha256 ff996fbe...):
 *   link base 0x37970000, holder 0x3ab47344, setter 0x37c74a50.
 * The module is prelinked/non-PIE; the base is read from /proc/self/maps so
 * the same code also works if the loader ever places it elsewhere. */
#define NAVKIT_LINK_BASE 0x37970000UL
#define NAVKIT_HOLDER    0x3ab47344UL
#define NAVKIT_SETTER    0x37c74a50UL
#define NAVKIT_HOLDER_VPTR 0x3a428cd0UL

/* Fixture key: 16 ASCII bytes, labelled, not a vehicle key. */
static const char fixture_key[] = "NACFIXTUREKEY001";

static int g_log = -2;
static ulong g_base;

typedef void (*SetFn)(unsigned int holder, void *store);

static int streq(const char *a, const char *b)
{
    if (!a || !b) return 0;
    while (*a && *a == *b) { a++; b++; }
    return *a == *b;
}

static int contains(const char *s, const char *needle)
{
    if (!s || !needle || !*needle) return 0;
    for (; *s; s++) {
        const char *a = s;
        const char *b = needle;
        while (*a && *b && *a == *b) { a++; b++; }
        if (!*b) return 1;
    }
    return 0;
}

static ulong parse_hex(const char **p)
{
    ulong v = 0;
    const char *s = *p;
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
    *p = s;
    return v;
}

static void emit(const char *buf, int n)
{
    int con;
    if (g_log < 0) g_log = 2;
    if (n > 0) {
        long w = write(g_log, buf, (unsigned long)n);
        (void)w;
    }
    con = open("/dev/console", 1, 0);
    if (con >= 0) {
        long w = write(con, buf, (unsigned long)n);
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
    n = snprintf(buf, sizeof buf, fmt, ap);
    __builtin_va_end(ap);
    emit(buf, n);
}

/* First libNavKit.NDS.so mapping with file offset 0. */
static ulong navkit_base(void)
{
    static char maps[65536];
    long n;
    int fd;
    char *line;
    ulong base = 0;
    fd = open("/proc/self/maps", O_RDONLY, 0);
    if (fd < 0) return 0;
    n = read(fd, maps, sizeof maps - 1);
    close(fd);
    if (n <= 0) return 0;
    maps[n] = 0;
    line = maps;
    while (line && *line) {
        char *nl = line;
        while (*nl && *nl != '\n') nl++;
        if (contains(line, "libNavKit.NDS.so")) {
            char *tok[6];
            int t = 0;
            char *p = line;
            while (t < 6 && p < nl) {
                while (p < nl && *p == ' ') p++;
                if (p >= nl) break;
                tok[t++] = p;
                while (p < nl && *p != ' ') p++;
                if (p < nl) *p++ = 0;
            }
            if (t >= 3) {
                const char *q = tok[0];
                ulong start = parse_hex(&q);
                const char *o = tok[2];
                ulong off = parse_hex(&o);
                if (off == 0) return start;
                if (!base) base = start;
            }
        }
        line = (*nl == '\n') ? nl + 1 : 0;
    }
    return base;
}

/* IConfidentialValueStore vtable.  The shipped null store's slots are
 * +0x0c remove, +0x10 set, +0x14 get; the first three slots are left inert
 * (they are not on the key path). */
static void noop(void *self) { (void)self; }

static int fake_remove(void *self, const char *key)
{
    (void)self; (void)key;
    return 0;
}

static int fake_set(void *self, const char *key, const void *buf,
                    unsigned int n)
{
    (void)self;
    if (streq(key, "DeviceSpecificAESKey") && n == 16) {
        (void)buf;
        emitf("NAC_NAV_CONF_STORE SET key=DeviceSpecificAESKey n=16 rc=16\n");
        return 16;
    }
    return 0;
}

static int fake_get(void *self, const char *key, void *buf, unsigned int n)
{
    unsigned int i;
    (void)self;
    if (streq(key, "DeviceSpecificAESKey") && n >= 16) {
        for (i = 0; i < 16; i++) ((unsigned char *)buf)[i] = fixture_key[i];
        emitf("NAC_NAV_CONF_STORE GET key=DeviceSpecificAESKey n=16 rc=16\n");
        return 16;
    }
    return -1;
}

static void *fake_vtable[6] = {
    (void *)noop, (void *)noop, (void *)noop,
    (void *)fake_remove, (void *)fake_set, (void *)fake_get
};

static struct {
    void **vtable;
} fake_store = { fake_vtable };

/* dl_iterate_phdr is the reliable way to get the module's load bias without
 * parsing /proc: the callback is invoked for every loaded object, and
 * dlpi_addr is the load bias (0 for the prelinked module).  Runtime base =
 * bias + link base, so the existing holder/setter arithmetic stays valid. */
static int phdr_cb(void *info_ptr, unsigned long size)
{
    DlPhdrInfo *info = (DlPhdrInfo *)info_ptr;
    (void)size;
    if (info->dlpi_name && contains(info->dlpi_name, "libNavKit.NDS.so")) {
        g_base = (ulong)info->dlpi_addr + NAVKIT_LINK_BASE;
        return 1;
    }
    return 0;
}

static void *worker(void *arg)
{
    SetFn set_fn;
    unsigned int holder;
    unsigned int before, after;
    unsigned int vptr;
    unsigned char vec;
    int logged_wait = 0;
    int logged_ready = 0;
    int logged_vptr = 0;
    (void)arg;

    for (;;) {
        /* The module is prelinked and its runtime PC in the crash evidence is
         * exactly 0x38f8b2cc, so the link VAs are the runtime VAs.  Do not
         * guess a base from dladdr/dl_iterate_phdr (run 4 proved that can
         * return an unrelated object).  Check that the holder page is mapped
         * and that the holder vptr is the shipped 0x3a428cd0 before touching
         * anything. */
        if (mincore((void *)0x3ab47000UL, 4096, &vec) != 0) {
            if (!logged_wait) {
                logged_wait = 1;
                emitf("NAC_NAV_CONF_STORE WAIT base=0 reason=holder_page_unmapped\n");
            }
            usleep(500000);
            continue;
        }
        vptr = *(volatile unsigned int *)NAVKIT_HOLDER;
        if (vptr != NAVKIT_HOLDER_VPTR) {
            if (!logged_vptr) {
                logged_vptr = 1;
                emitf("NAC_NAV_CONF_STORE WAIT holder_vptr=0x%x expected=0x%x\n",
                      vptr, (unsigned int)NAVKIT_HOLDER_VPTR);
            }
            usleep(500000);
            continue;
        }
        g_base = NAVKIT_LINK_BASE;
        holder = (unsigned int)NAVKIT_HOLDER;
        set_fn = (SetFn)NAVKIT_SETTER;
        if (!logged_ready) {
            logged_ready = 1;
            emitf("NAC_NAV_CONF_STORE READY base=0x%x holder=0x%x setter=0x%x "
                  "holder_vptr=0x%x test_double=1\n",
                  (unsigned int)g_base, holder, (unsigned int)set_fn, vptr);
        }
        before = *(volatile unsigned int *)(holder + 4);
        set_fn(holder, (void *)&fake_store);
        after = *(volatile unsigned int *)(holder + 4);
        emitf("NAC_NAV_CONF_STORE HOLDER before=0x%x after=0x%x store=0x%x set=%s\n",
              before, after, (unsigned int)&fake_store,
              after == (unsigned int)&fake_store ? "ok" : "failed");
        usleep(500000);
    }
    return 0;
}

__attribute__((constructor)) static void init(void)
{
    const char *on = getenv("NAC_NAV_CONF_STORE");
    const char *log;
    unsigned long tid;
    if (!on || !(on[0] == '1' && !on[1])) return;
    log = getenv("NAC_NAV_CONF_STORE_LOG");
    if (log && *log) g_log = open(log, 1 | 0100 | 02000, 0644);
    emitf("NAC_NAV_CONF_STORE LOAD test_double=1 fixture=DeviceSpecificAESKey key_bytes=16\n");
    if (pthread_create(&tid, 0, worker, 0) == 0) {
        pthread_detach(tid);
    } else {
        emitf("NAC_NAV_CONF_STORE INACTIVE reason=pthread_create_failed\n");
    }
}
