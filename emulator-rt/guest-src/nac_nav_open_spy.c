/* nac_nav_open_spy.c - opt-in syscall-boundary spy for the nav NDS question.
 *
 * WHY  (board §7.11b, notes/re/nds-crash-2026-12-06.md §7)
 *   NavKitApp dies with rc=139 inside libNavKit.NDS.so at +0x38f8b2cc even with
 *   the real NDS dataset staged read-only at /media/nav/map.  The open question
 *   is at the syscall boundary, not in the app log:
 *     Q1 did open/openat("/media/nav/map/ROOT.NDS") happen, and what came back
 *        (ENOENT vs an open error vs a successful open, and were bytes read)?
 *     Q2 what does the in-process NRemoting registry slot 0 hold for
 *        ILocationStorage at that moment (pinned address window, see below)?
 *     Q3 is /run/navkit created at all - the guest harness answers that from
 *        ss/ls, so this spy only has to not disturb it.
 *
 *   The SD rootfs has no strace/ltrace (proved offline with
 *   tools/nav_rootfs_probe.py: /usr/bin/strace absent), so the observation is
 *   an LD_PRELOAD interposer.  It observes and forwards: every call reaches the
 *   real libc function.  It never draws, never sends a D-Bus message and never
 *   writes outside its own log file.
 *
 * OPT-IN
 *   NAC_NAV_OPEN_SPY=1        enable; the launcher only preloads this .so when
 *                             NAC_RT_NAV_OPEN_SPY=1, so default boots are
 *                             byte-identical in behaviour
 *   NAC_NAV_SPY_LOG=<path>    log file (default /tmp/nav-open-spy.log)
 *   NAC_NAV_OPEN_ALL=1        log every open, not only /media/nav + *.NDS
 *   NAC_NAV_SPY_REGISTRY=1    dump the registry window on tracked opens
 *   NAC_NAV_SPY_READLOG=<0-9> reads logged per tracked fd (default 3)
 *
 * MARKERS (parsed by tools/nav_strace_readout.py; keep the format stable)
 *   NAV_SPY_LOAD pid=<n> log=<path>
 *   NAV_SPY_OPEN kind=<fn> path=<p> flags=<hex> rc=<n> errno=<n> errno_name=<s> fd=<n>
 *   NAV_SPY_ROOT path=/media/nav/map/ROOT.NDS result=ok|enoent|error errno=<n> fd=<n>
 *   NAV_SPY_READ fd=<n> kind=read|pread64 bytes=<n> total=<n>
 *   NAV_SPY_STAT kind=<fn> path=<p>
 *   NAV_SPY_REG phase=<p> base=<hex> storage=<hex> obj=<hex> w0..w3=<hex>
 *   NAV_SPY_REG phase=<p> state=unavailable reason=<r>
 *
 * REGISTRY WINDOW (pinned to libNavKit.NDS.so
 *   sha256 ff996fbea0c7b42dcdf6fb3384eef885b2b69f5c130c6e42969ff762fad3950e)
 *   The crash ctor is reached from 0x38f8b330: a Meyers-singleton getter at
 *   0x37c7cab4 returns a static storage word; the caller loads *(storage), then
 *   **(storage), and calls that as slot 0.  Offline reading of that file gives
 *   storage VA 0x3ab47344, object pointer 0x3a427cd0, and first word
 *   0x37c739dc.  WHICH word is the registered ILocationStorage instance is not
 *   proven statically - that is exactly Q2 - so this spy dumps a four-word
 *   window at up to four tracked opens and the reviewer compares them: a word
 *   that stays 0 across every phase means nothing was bound on that path.
 *
 * Build: emulator-rt/guest-src/build_nav_open_spy.sh (zig, -nostdlib, glibc
 * 2.18 ABI, same pattern as nac_stat_spy.c / nac_navcore_mock.c).
 */
extern int snprintf(char *, unsigned, const char *, ...);
extern int vsnprintf(char *, unsigned, const char *, __builtin_va_list);
extern long write(int, const void *, unsigned long);
extern long read(int, void *, unsigned long);
extern long long pread64(int, void *, unsigned long, long long);
extern long lseek(int, long, int);
extern int open(const char *, int, ...);
extern int close(int);
extern int getpid(void);
extern void *dlsym(void *, const char *);
extern char *getenv(const char *);
extern int *__errno_location(void);

typedef unsigned long ulong;
typedef unsigned int uint;

typedef int (*OpenFn)(const char *, int, ...);
typedef int (*OpenAtFn)(int, const char *, int, ...);
typedef void *(*FopenFn)(const char *, const char *);
typedef long (*ReadFn)(int, void *, ulong);
typedef long long (*PreadFn)(int, void *, ulong, long long);
typedef int (*StatFn)(int, const char *, void *);

static OpenFn real_open;
static OpenFn real_open64;
static OpenAtFn real_openat;
static OpenAtFn real_openat64;
static FopenFn real_fopen;
static FopenFn real_fopen64;
static ReadFn real_read;
static PreadFn real_pread64;
static StatFn real_xstat;
static StatFn real_xstat64;

static int g_enabled = -1;      /* -1 unknown, 0 off, 1 on */
static int g_log = -1;          /* log fd */
static int g_all;               /* log every open */
static int g_registry;          /* dump the registry window */
static int g_open_events;       /* tracked open counter (registry phases) */
static int g_readlog = 3;       /* reads logged per tracked fd */

#define TRACK_MAX 16
static int g_track_fd[TRACK_MAX];
static int g_track_kind[TRACK_MAX];   /* 0 empty, 1 ROOT.NDS, 2 other map file */
static int g_track_logged[TRACK_MAX];
static long g_track_bytes[TRACK_MAX];

#define SPY_ROOT_NDS "/media/nav/map/ROOT.NDS"
#define RTLD_NEXT ((void *)-1)
#define O_RDONLY 0
#define O_WRONLY 1
#define O_CREAT 0100
#define O_APPEND 02000
#define SEEK_SET 0

/* ---- tiny libc floor (this build has no headers) ------------------------- */
static int streq(const char *a, const char *b)
{
    if (!a || !b) return 0;
    while (*a && *a == *b) { a++; b++; }
    return *a == *b;
}

static int starts(const char *s, const char *prefix)
{
    if (!s || !prefix) return 0;
    while (*prefix) {
        if (*s != *prefix) return 0;
        s++; prefix++;
    }
    return 1;
}

static int ends(const char *s, const char *suffix)
{
    ulong ls, lf;
    if (!s || !suffix) return 0;
    for (ls = 0; s[ls]; ls++) { }
    for (lf = 0; suffix[lf]; lf++) { }
    if (!lf || ls < lf) return 0;
    return streq(s + (ls - lf), suffix);
}

static int contains(const char *s, const char *needle)
{
    if (!s || !needle) return 0;
    if (!*needle) return 1;
    for (; *s; s++)
        if (starts(s, needle)) return 1;
    return 0;
}

static const char *errno_name(int err)
{
    switch (err) {
    case 1: return "EPERM";   case 2: return "ENOENT";
    case 5: return "EIO";     case 12: return "ENOMEM";
    case 13: return "EACCES"; case 20: return "ENOTDIR";
    case 21: return "EISDIR"; case 22: return "EINVAL";
    case 24: return "EMFILE"; case 36: return "ENAMETOOLONG";
    case 40: return "ELOOP";
    default: return "?";
    }
}

/* ---- internal i/o through the real functions (never re-enter ourselves) -- */
static void resolve(void)
{
    if (!real_open) real_open = (OpenFn)dlsym(RTLD_NEXT, "open");
    if (!real_open64) real_open64 = (OpenFn)dlsym(RTLD_NEXT, "open64");
    if (!real_openat) real_openat = (OpenAtFn)dlsym(RTLD_NEXT, "openat");
    if (!real_openat64) real_openat64 = (OpenAtFn)dlsym(RTLD_NEXT, "openat64");
    if (!real_fopen) real_fopen = (FopenFn)dlsym(RTLD_NEXT, "fopen");
    if (!real_fopen64) real_fopen64 = (FopenFn)dlsym(RTLD_NEXT, "fopen64");
    if (!real_read) real_read = (ReadFn)dlsym(RTLD_NEXT, "read");
    if (!real_pread64) real_pread64 = (PreadFn)dlsym(RTLD_NEXT, "pread64");
    if (!real_xstat) real_xstat = (StatFn)dlsym(RTLD_NEXT, "__xstat");
    if (!real_xstat64) real_xstat64 = (StatFn)dlsym(RTLD_NEXT, "__xstat64");
}

static void emitf(const char *fmt, ...)
{
    char buf[512];
    __builtin_va_list ap;
    int n;
    if (g_log < 0) return;
    __builtin_va_start(ap, fmt);
    n = vsnprintf(buf, sizeof buf, fmt, ap);
    __builtin_va_end(ap);
    if (n > 0) {
        long w = write(g_log, buf, (ulong)n);
        (void)w;
    }
}

static int spy_on(void)
{
    const char *v;
    if (g_enabled >= 0) return g_enabled;
    v = getenv("NAC_NAV_OPEN_SPY");
    g_enabled = (v && v[0] == '1' && !v[1]) ? 1 : 0;
    if (!g_enabled) return 0;
    v = getenv("NAC_NAV_OPEN_ALL");
    g_all = (v && v[0] == '1') ? 1 : 0;
    v = getenv("NAC_NAV_SPY_REGISTRY");
    g_registry = (v && v[0] == '1') ? 1 : 0;
    v = getenv("NAC_NAV_SPY_READLOG");
    if (v && v[0] >= '0' && v[0] <= '9') g_readlog = v[0] - '0';
    v = getenv("NAC_NAV_SPY_LOG");
    if (!v || !*v) v = "/tmp/nav-open-spy.log";
    resolve();
    if (real_open) g_log = real_open(v, O_WRONLY | O_CREAT | O_APPEND, 0644);
    emitf("NAV_SPY_LOAD pid=%d log=%s\n", getpid(), v);
    return 1;
}

static int tracked(const char *path)
{
    if (!path) return 0;
    if (g_all) return 1;
    if (starts(path, "/media/nav")) return 1;
    if (starts(path, "/mnt/owner-nav")) return 1;
    if (ends(path, ".NDS") || ends(path, ".NKS") || ends(path, ".NUS")) return 1;
    return 0;
}

static void track_fd(int fd, const char *path)
{
    int i;
    if (fd < 0) return;
    for (i = 0; i < TRACK_MAX; i++)
        if (g_track_fd[i] == fd) g_track_kind[i] = 0;
    for (i = 0; i < TRACK_MAX; i++) {
        if (!g_track_kind[i]) {
            g_track_fd[i] = fd;
            g_track_kind[i] = ends(path, "ROOT.NDS") ? 1 : 2;
            g_track_logged[i] = 0;
            g_track_bytes[i] = 0;
            return;
        }
    }
}

/* ---- registry window ----------------------------------------------------- */
/* vaddr = 0x37970000 + file_offset for libNavKit.NDS.so; the module base comes
 * from /proc/self/maps so a rebased load still resolves. */
#define NAVKIT_LINK_BASE 0x37970000UL
#define NAVKIT_STORAGE   0x3ab47344UL

static ulong parse_hex(const char **pp)
{
    ulong v = 0;
    const char *p = *pp;
    for (;;) {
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

/* Base of the libNavKit.NDS.so mapping that starts at file offset 0. */
static ulong navkit_base(void)
{
    static char maps[65536];
    long n;
    int fd;
    char *line;
    ulong base = 0;
    if (!real_open) return 0;
    fd = real_open("/proc/self/maps", O_RDONLY, 0);
    if (fd < 0) return 0;
    n = real_read(fd, maps, sizeof maps - 1);
    close(fd);
    if (n <= 0) return 0;
    maps[n] = 0;
    line = maps;
    while (line && *line) {
        char *nl = line;
        while (*nl && *nl != '\n') nl++;
        if (contains(line, "libNavKit.NDS.so")) {
            /* "start-end perms offset dev inode path" */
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

static ulong read_mem_word(int fd, ulong addr)
{
    unsigned char buf[4];
    if (lseek(fd, (long)addr, SEEK_SET) < 0) return 0;
    if (real_read(fd, buf, 4) != 4) return 0;
    return (ulong)buf[0] | ((ulong)buf[1] << 8) | ((ulong)buf[2] << 16)
         | ((ulong)buf[3] << 24);
}

static void registry_dump(const char *phase)
{
    int fd;
    ulong base, storage, obj = 0, w0 = 0, w1 = 0, w2 = 0, w3 = 0;
    if (!g_registry) return;
    base = navkit_base();
    if (!base) {
        emitf("NAV_SPY_REG phase=%s state=unavailable reason=no_navkit_mapping\n",
              phase);
        return;
    }
    storage = base + (NAVKIT_STORAGE - NAVKIT_LINK_BASE);
    if (!real_open) resolve();
    fd = real_open("/proc/self/mem", O_RDONLY, 0);
    if (fd < 0) {
        emitf("NAV_SPY_REG phase=%s state=unavailable reason=no_proc_mem\n", phase);
        return;
    }
    obj = read_mem_word(fd, storage);
    if (obj >= base && obj < base + 0x4000000UL) {
        w0 = read_mem_word(fd, obj);
        w1 = read_mem_word(fd, obj + 4);
        w2 = read_mem_word(fd, obj + 8);
        w3 = read_mem_word(fd, obj + 12);
    }
    close(fd);
    emitf("NAV_SPY_REG phase=%s base=0x%x storage=0x%x obj=0x%x "
          "w0=0x%x w1=0x%x w2=0x%x w3=0x%x\n",
          phase, (uint)base, (uint)storage, (uint)obj, (uint)w0, (uint)w1,
          (uint)w2, (uint)w3);
}

/* ---- wrappers ------------------------------------------------------------ */
static void note_open(const char *kind, const char *path, int flags, int rc,
                      int fd)
{
    char phase[24];
    int err;
    if (!spy_on() || !tracked(path)) return;
    err = rc < 0 ? *__errno_location() : 0;
    g_open_events++;
    emitf("NAV_SPY_OPEN kind=%s path=%s flags=0x%x rc=%d errno=%d errno_name=%s fd=%d\n",
          kind, path, (uint)flags, rc, err, errno_name(err), rc >= 0 ? fd : -1);
    if (ends(path, "ROOT.NDS")) {
        emitf("NAV_SPY_ROOT path=%s result=%s errno=%d fd=%d\n", SPY_ROOT_NDS,
              rc >= 0 ? "ok" : (err == 2 ? "enoent" : "error"), err,
              rc >= 0 ? fd : -1);
    }
    if (rc >= 0) track_fd(fd, path);
    if (g_open_events <= 4) {
        snprintf(phase, sizeof phase, "open#%d", g_open_events);
        registry_dump(phase);
    }
}

int open(const char *path, int flags, ...)
{
    int rc, mode = 0;
    __builtin_va_list ap;
    resolve();
    if (!real_open) return -1;
    __builtin_va_start(ap, flags);
    if (flags & O_CREAT) mode = __builtin_va_arg(ap, int);
    __builtin_va_end(ap);
    rc = real_open(path, flags, mode);
    note_open("open", path, flags, rc, rc);
    return rc;
}

int open64(const char *path, int flags, ...)
{
    int rc, mode = 0;
    __builtin_va_list ap;
    resolve();
    if (!real_open64) return -1;
    __builtin_va_start(ap, flags);
    if (flags & O_CREAT) mode = __builtin_va_arg(ap, int);
    __builtin_va_end(ap);
    rc = real_open64(path, flags, mode);
    note_open("open64", path, flags, rc, rc);
    return rc;
}

int openat(int dirfd, const char *path, int flags, ...)
{
    int rc, mode = 0;
    __builtin_va_list ap;
    resolve();
    if (!real_openat) return -1;
    __builtin_va_start(ap, flags);
    if (flags & O_CREAT) mode = __builtin_va_arg(ap, int);
    __builtin_va_end(ap);
    rc = real_openat(dirfd, path, flags, mode);
    note_open("openat", path, flags, rc, rc);
    return rc;
}

int openat64(int dirfd, const char *path, int flags, ...)
{
    int rc, mode = 0;
    __builtin_va_list ap;
    resolve();
    if (!real_openat64) return -1;
    __builtin_va_start(ap, flags);
    if (flags & O_CREAT) mode = __builtin_va_arg(ap, int);
    __builtin_va_end(ap);
    rc = real_openat64(dirfd, path, flags, mode);
    note_open("openat64", path, flags, rc, rc);
    return rc;
}

/* glibc fortified entry points (the app is not built with _FORTIFY; the guest
 * libc and Qt are, so covering them costs nothing). */
int __open_2(const char *path, int flags)
{
    int rc;
    resolve();
    if (!real_open) return -1;
    rc = real_open(path, flags, 0);
    note_open("__open_2", path, flags, rc, rc);
    return rc;
}

int __openat_2(int dirfd, const char *path, int flags)
{
    int rc;
    resolve();
    if (!real_openat) return -1;
    rc = real_openat(dirfd, path, flags, 0);
    note_open("__openat_2", path, flags, rc, rc);
    return rc;
}

void *fopen(const char *path, const char *mode)
{
    void *fp;
    resolve();
    if (!real_fopen) return 0;
    fp = real_fopen(path, mode);
    note_open("fopen", path, 0, fp ? 0 : -1, -1);
    return fp;
}

void *fopen64(const char *path, const char *mode)
{
    void *fp;
    resolve();
    if (!real_fopen64) real_fopen64 = real_fopen;
    if (!real_fopen64) return 0;
    fp = real_fopen64(path, mode);
    note_open("fopen64", path, 0, fp ? 0 : -1, -1);
    return fp;
}

static void note_read(const char *kind, int fd, long got)
{
    int i;
    for (i = 0; i < TRACK_MAX; i++) {
        if (g_track_kind[i] && g_track_fd[i] == fd) {
            g_track_bytes[i] += got;
            if (g_track_logged[i] < g_readlog) {
                g_track_logged[i]++;
                emitf("NAV_SPY_READ fd=%d kind=%s bytes=%d total=%d\n", fd,
                      kind, (int)got, (int)g_track_bytes[i]);
            }
            return;
        }
    }
}

long read(int fd, void *buf, ulong n)
{
    long got;
    resolve();
    if (!real_read) return -1;
    got = real_read(fd, buf, n);
    if (spy_on() && got > 0) note_read("read", fd, got);
    return got;
}

long long pread64(int fd, void *buf, ulong n, long long off)
{
    long long got;
    resolve();
    if (!real_pread64) return -1;
    got = real_pread64(fd, buf, n, off);
    if (spy_on() && got > 0) note_read("pread64", fd, (long)got);
    return got;
}

int __xstat(int ver, const char *path, void *buf)
{
    resolve();
    if (!real_xstat) return -1;
    if (spy_on() && tracked(path))
        emitf("NAV_SPY_STAT kind=__xstat path=%s\n", path);
    return real_xstat(ver, path, buf);
}

int __xstat64(int ver, const char *path, void *buf)
{
    resolve();
    if (!real_xstat64) return -1;
    if (spy_on() && tracked(path))
        emitf("NAV_SPY_STAT kind=__xstat64 path=%s\n", path);
    return real_xstat64(ver, path, buf);
}

__attribute__((constructor)) static void spy_init(void)
{
    spy_on();
}
