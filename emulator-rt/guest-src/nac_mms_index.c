/*
 * nac_mms_index.c - opt-in observer for the shipped MMS jukebox indexer.
 *
 * Why: the stock-writer branch (notes/re/media-stockwriter-2026-12-07.md)
 * runs the shipped local-store indexer /usr/bin/media-player (argv[0]
 * jukebox-player) so that IT writes /var/lib/mms/jukebox.db from
 * /media/datastore_rw/jukebox.  The Media app only reads rows, so the only
 * honest proof that "the rows came from the real writer" is an observation of
 * the writer's own DB and directory activity - not a DB file that some other
 * process could have produced.
 *
 * This preload observes and forwards.  It never creates, redirects, rewrites
 * or substitutes a database, and it never defines a CAS row function.  Every
 * interposed call reaches the real libc function with the original arguments.
 *
 * Watched surface (all below the indexer, none of it a rendering path):
 *   MMS_DB_open_database  - which DB the indexer opens (accept-line partner)
 *   open / open64         - creates/writes of any DB under the mms_rw_dir,
 *                           with the failing errno named (r2, after run r1)
 *   opendir               - the jukebox tree walk (root + first level), with
 *                           the real result and errno (r2, after run r1)
 *   stat/stat64/lstat     - the path probes the writer makes before it opens
 *                           (r2: was the tree root / the db file reachable?)
 *   unlink                - deleted content (diff_dbs removed rows)
 *
 * The jukebox DB the shipped writer produces is a normal SQLite file, so the
 * row count is NOT read here: the witness reads it with an offline
 * `SELECT COUNT(*) ... WHERE class & 0x100` copy (tools/media_stockwriter_readout.py)
 * once the guest confirms the writer finished.  Interposing the row readers
 * would fake the interface this lane exists to prove.
 *
 * Markers (stderr + /dev/console, same dual-logger as nac_stat_spy.c):
 *   NAC_MMS_INDEX_WALK event=open n=<n> path=<dir>
 *   NAC_MMS_INDEX_WALK event=result n=<n> path=<dir> ok=<0|1> rc=<r> errno=<e>
 *   NAC_MMS_INDEX_DB event=open|create n=<n> path=<db> flags=<o> rc=<r>
 *   NAC_MMS_INDEX_DB event=done n=<n> rc=<r> errno=<e>      (open result)
 *   NAC_MMS_INDEX_PATH event=stat|stat64|lstat|xstat|xstat64|lxstat|lxstat64
 *                       kind=root|db|dbdir|other path=<p> rc=<r> errno=<e>
 *   NAC_MMS_INDEX_CHECK event=dbdir path=<dir> exists=<0|1> errno=<e>
 *   NAC_MMS_INDEX_UNLINK path=<p> rc=<r>
 *   NAC_MMS_INDEX_NO_REAL sym=<name>
 *
 * Two lines per DB/opendir call: the attempt (rc=-1, no errno) and the result
 * (rc=<real>, errno=<real>).  Run r1's consoles showed the attempt line twice
 * with no result line, which read like a failure; r2 always prints the result
 * line, so "the writer's open failed" and "the writer's open was not observed"
 * can never be confused again.
 *
 * errno is captured with __errno_location() immediately after the real call
 * (the logger's own write() could clobber it); it is only trusted when the
 * real function has been resolved, so a called-through dlsym failure is never
 * reported as the writer's errno.
 *
 * Env:
 *   NAC_MMS_INDEX_LOG=0        disable console copy (log only), default on
 *   NAC_MMS_INDEX_ROOT=<path>  watched tree, default /media/datastore_rw/jukebox
 *   NAC_MMS_INDEX_DBDIR=<path> watched DB dir, default /var/lib/mms
 *
 * Build: emulator-rt/guest-src/build_mms_index.sh (-nostdlib, guest libc/libdl).
 * The pure formatter nac_mms_index_format() is also compiled natively by
 * tests/test_media_stockwriter.py so the marker text cannot drift.
 */
extern void *dlsym(void *, const char *);
extern char *getenv(const char *);
extern char *strstr(const char *, const char *);
extern unsigned long strlen(const char *);
extern int snprintf(char *, unsigned long, const char *, ...);
extern long write(int, const void *, unsigned long);
extern int open(const char *, int, ...);
extern int *__errno_location(void);

#define RTLD_NEXT ((void *)-1L)
#define BUF 640

typedef int (*cas_open_fn)(const char *, void **);
typedef void *(*opendir_fn)(const char *);
typedef int (*open_fn)(const char *, int, int);
typedef int (*unlink_fn)(const char *);
/* struct stat is opaque here: this observer only ever needs the RETURN value
 * and errno of a probe, never a field.  A 512-byte scratch area is larger than
 * the guest's `struct stat` (arm32 glibc 2.18: 88 bytes), and the scratch is
 * word-aligned so the callee sees a legal object. */
typedef int (*stat_fn)(const char *, void *);
/* glibc 2.18 arm32 headers route stat()/lstat() through these versioned
 * entry points (media-player imports __xstat@GLIBC_2.4 and __lxstat@GLIBC_2.4;
 * a plain `stat` is NOT in libc's dynamic symbol table for this rootfs), so the
 * observer interposes both spellings.  ver is always _STAT_VER (3) here. */
typedef int (*xstat_fn)(int, const char *, void *);

static cas_open_fn real_cas_open;
static opendir_fn real_opendir;
static open_fn real_open;
static open_fn real_open64;
static unlink_fn real_unlink;
static stat_fn real_stat;
static stat_fn real_stat64;
static stat_fn real_lstat;
static xstat_fn real_xstat;
static xstat_fn real_xstat64;
static xstat_fn real_lxstat;
static xstat_fn real_lxstat64;

#define STAT_VER 3
static unsigned long index_n;
static unsigned long path_n;

static const char kRootDefault[] = "/media/datastore_rw/jukebox";
static const char kDbDirDefault[] = "/var/lib/mms";

static int err_num(void)
{
    int *e = __errno_location();
    return e ? *e : 0;
}

/* The pure part: format one marker line.  No libc state, no globals, so a host
 * build can link it and assert the exact bytes the guest prints.
 * kind is e.g. "WALK", "DB", "UNLINK"; fields is the already-built "k=v k=v".
 * Returns the byte count written (0 on bad arguments or a too-small buffer). */
int nac_mms_index_format(char *buf, unsigned long cap, const char *kind,
                         const char *fields)
{
    int n;
    if (!buf || cap < 2 || !kind)
        return 0;
    n = snprintf(buf, cap, "NAC_MMS_INDEX_%s %s\n", kind, fields ? fields : "");
    return n > 0 ? (unsigned long)n < cap ? n : (int)cap - 1 : 0;
}

/* stderr (the indexer log) and /dev/console (serial witness console).  The
 * console fd is opened once with the REAL open, so this function cannot
 * recurse into its own open() interposer. */
static void emit(const char *b, int n)
{
    static int con = -2;
    const char *off;
    if (n <= 0)
        return;
    if (n >= BUF)
        n = BUF - 1;
    (void)write(2, b, (unsigned long)n);
    off = getenv("NAC_MMS_INDEX_LOG");
    if (off && off[0] == '0')
        return;
    if (con == -2) {
        if (!real_open)
            real_open = (open_fn)dlsym(RTLD_NEXT, "open");
        con = real_open ? real_open("/dev/console", 1, 0) : -1;
    }
    if (con >= 0)
        (void)write(con, b, (unsigned long)n);
}

static const char *root_dir(void)
{
    const char *r = getenv("NAC_MMS_INDEX_ROOT");
    return (r && r[0]) ? r : kRootDefault;
}

static const char *db_dir(void)
{
    const char *r = getenv("NAC_MMS_INDEX_DBDIR");
    return (r && r[0]) ? r : kDbDirDefault;
}

/* Where the writer expects its DB.  A DB open with ENOENT/EACCES is almost
 * always "the directory is not there / not writable", not a database problem,
 * so the observer answers that question directly instead of leaving the next
 * run to guess (this is exactly run r1's `create rc=-1`). */
static void report_dbdir(void)
{
    char line[BUF];
    char fields[BUF];
    char scratch[512];
    int rc = -1;
    int e = 0;
    const char *d = db_dir();

    if (real_stat)
        rc = real_stat(d, scratch);
    e = (rc != 0) ? err_num() : 0;
    snprintf(fields, sizeof fields, "event=dbdir path=%s exists=%d errno=%d",
             d, rc == 0 ? 1 : 0, e);
    emit(line, nac_mms_index_format(line, sizeof line, "CHECK", fields));
}

/* The DB the indexer opens, e.g. /var/lib/mms/jukebox.db.  Interpose the CAS
 * entry point so the accept-line partner is recorded even if the writer opens
 * the file before any libc open is visible to this preload. */
int MMS_DB_open_database(const char *path, void **ppDb)
{
    char line[BUF];
    char fields[BUF];
    int rc;
    int e;

    if (!real_cas_open)
        real_cas_open = (cas_open_fn)dlsym(RTLD_NEXT, "MMS_DB_open_database");
    if (!real_cas_open) {
        emit(line, nac_mms_index_format(line, sizeof line, "NO_REAL",
                                        "sym=MMS_DB_open_database"));
        return 7;
    }
    index_n++;
    snprintf(fields, sizeof fields, "event=open n=%lu path=%s",
             index_n, path ? path : "(null)");
    emit(line, nac_mms_index_format(line, sizeof line, "DB", fields));
    rc = real_cas_open(path, ppDb);
    e = (rc != 0) ? err_num() : 0;
    if (rc != 0)
        report_dbdir();
    snprintf(fields, sizeof fields, "event=done n=%lu rc=%d errno=%d",
             index_n, rc, e);
    emit(line, nac_mms_index_format(line, sizeof line, "DB", fields));
    return rc;
}

void *opendir(const char *path)
{
    char line[BUF];
    char fields[BUF];
    void *rc;
    unsigned long n = 0;
    int watching;

    if (!real_opendir)
        real_opendir = (opendir_fn)dlsym(RTLD_NEXT, "opendir");
    if (!real_opendir) {
        emit(line, nac_mms_index_format(line, sizeof line, "NO_REAL",
                                        "sym=opendir"));
        return 0;
    }
    watching = (path && strstr(path, root_dir())) ? 1 : 0;
    if (watching) {
        n = ++index_n;
        snprintf(fields, sizeof fields, "event=open n=%lu path=%s", n, path);
        emit(line, nac_mms_index_format(line, sizeof line, "WALK", fields));
    }
    rc = real_opendir(path);
    if (watching) {
        /* The walk root is the first thing to check when no rows appear: a
         * NULL here with errno=2 (ENOENT) means the fixture was not visible in
         * THIS process's namespace, not that the writer skipped it. */
        int e = rc ? 0 : err_num();
        snprintf(fields, sizeof fields,
                 "event=result n=%lu path=%s ok=%d rc=%d errno=%d",
                 n, path, rc ? 1 : 0, rc ? 0 : -1, e);
        emit(line, nac_mms_index_format(line, sizeof line, "WALK", fields));
    }
    return rc;
}

/* libc open: log creates/writes of the watched DB directory.  This is the
 * bytes-on-disk witness.  The result line always carries errno, so run r1's
 * "create rc=-1" (which turned out to have no result line at all) is
 * unambiguously either a real failure or simply not an observation. */
static int watch_open(const char *path, int flags, int mode, open_fn fn)
{
    char buf[BUF];
    const char *kind;
    int rc;
    int e;

    if (!path || !fn)
        return -1;
    if (!strstr(path, db_dir()) || !strstr(path, ".db"))
        return fn(path, flags, mode);
    kind = (flags & 0100 /* O_CREAT */) ? "create" : "open";
    index_n++;
    snprintf(buf, sizeof buf,
             "NAC_MMS_INDEX_DB event=%s n=%lu path=%s flags=%d rc=-1\n",
             kind, index_n, path, flags);
    emit(buf, (int)strlen(buf));
    rc = fn(path, flags, mode);
    e = (rc < 0) ? err_num() : 0;
    snprintf(buf, sizeof buf,
             "NAC_MMS_INDEX_DB event=done n=%lu where=%s path=%s "
             "flags=%d rc=%d errno=%d\n",
             index_n, kind, path, flags, rc, e);
    emit(buf, (int)strlen(buf));
    return rc;
}

int open(const char *path, int flags, ...)
{
    /* Variadic signature is required to interpose; the indexer only ever calls
     * open(path, flags) or open(path, flags, mode) with O_CREAT, and Linux
     * ignores a mode when O_CREAT is absent. */
    int mode = 0;
    if (flags & 0100) {
        __builtin_va_list ap;
        __builtin_va_start(ap, flags);
        mode = __builtin_va_arg(ap, int);
        __builtin_va_end(ap);
    }
    if (!real_open)
        real_open = (open_fn)dlsym(RTLD_NEXT, "open");
    return watch_open(path, flags, mode, real_open);
}

int open64(const char *path, int flags, ...)
{
    int mode = 0;
    if (flags & 0100) {
        __builtin_va_list ap;
        __builtin_va_start(ap, flags);
        mode = __builtin_va_arg(ap, int);
        __builtin_va_end(ap);
    }
    if (!real_open64)
        real_open64 = (open_fn)dlsym(RTLD_NEXT, "open64");
    return watch_open(path, flags, mode, real_open64);
}

int unlink(const char *path)
{
    char buf[BUF];
    int rc;
    if (!real_unlink)
        real_unlink = (unlink_fn)dlsym(RTLD_NEXT, "unlink");
    if (!real_unlink)
        return -1;
    rc = real_unlink(path);
    if (path && strstr(path, db_dir())) {
        snprintf(buf, sizeof buf, "NAC_MMS_INDEX_UNLINK path=%s rc=%d errno=%d\n",
                 path, rc, rc ? err_num() : 0);
        emit(buf, (int)strlen(buf));
    }
    return rc;
}

/* Path probes.  The writer decides whether to index / whether to keep its DB
 * from stat() results, so an ENOENT here explains a silent early exit that no
 * open() marker can show.  kind= is the classifier's handle: root = the
 * watched tree, dbdir = mms_rw_dir itself, db = the device DB, other =
 * anything else only when it is inside one of the two watched paths. */
static const char *probe_kind(const char *path)
{
    const char *r = root_dir();
    const char *d = db_dir();
    if (!path)
        return "";
    if (r && r[0] && strstr(path, r))
        return "root";
    if (d && d[0] && path[0] == d[0]) {
        unsigned long n = strlen(d);
        unsigned long i;
        int same = 1;
        for (i = 0; i < n; i++) {
            if (path[i] != d[i]) {
                same = 0;
                break;
            }
        }
        if (same) {
            const char *rest = path + n;
            if (rest[0] == '\0')
                return "dbdir";
            if (strstr(rest, ".db"))
                return "db";
            return "other";
        }
    }
    return "";
}

static int xprobe(const char *fn_name, xstat_fn fn, int ver, const char *path)
{
    char line[BUF];
    char fields[BUF];
    char scratch[512];
    const char *kind;
    int rc;
    int e;

    if (!fn)
        return -1;
    kind = path ? probe_kind(path) : "";
    if (!*kind)
        return fn(ver, path, scratch);
    path_n++;
    rc = fn(ver, path, scratch);
    e = (rc != 0) ? err_num() : 0;
    snprintf(fields, sizeof fields,
             "event=%s n=%lu kind=%s path=%s rc=%d errno=%d",
             fn_name, path_n, kind, path, rc, e);
    emit(line, nac_mms_index_format(line, sizeof line, "PATH", fields));
    return rc;
}

static int probe(const char *fn_name, stat_fn fn, const char *path)
{
    char line[BUF];
    char fields[BUF];
    char scratch[512];
    const char *kind;
    int rc;
    int e;

    if (!fn)
        return -1;
    kind = path ? probe_kind(path) : "";
    if (!*kind)
        return fn(path, scratch);
    path_n++;
    rc = fn(path, scratch);
    e = (rc != 0) ? err_num() : 0;
    snprintf(fields, sizeof fields,
             "event=%s n=%lu kind=%s path=%s rc=%d errno=%d",
             fn_name, path_n, kind, path, rc, e);
    emit(line, nac_mms_index_format(line, sizeof line, "PATH", fields));
    return rc;
}

int stat(const char *path, void *buf)
{
    if (!real_stat)
        real_stat = (stat_fn)dlsym(RTLD_NEXT, "stat");
    if (!real_stat) {
        char line[BUF];
        emit(line, nac_mms_index_format(line, sizeof line, "NO_REAL",
                                             "sym=stat"));
        return -1;
    }
    return probe("stat", real_stat, path);
}

int stat64(const char *path, void *buf)
{
    if (!real_stat64)
        real_stat64 = (stat_fn)dlsym(RTLD_NEXT, "stat64");
    if (!real_stat64) {
        char line[BUF];
        emit(line, nac_mms_index_format(line, sizeof line, "NO_REAL",
                                              "sym=stat64"));
        return -1;
    }
    return probe("stat64", real_stat64, path);
}

int lstat(const char *path, void *buf)
{
    if (!real_lstat)
        real_lstat = (stat_fn)dlsym(RTLD_NEXT, "lstat");
    if (!real_lstat) {
        char line[BUF];
        emit(line, nac_mms_index_format(line, sizeof line, "NO_REAL",
                                              "sym=lstat"));
        return -1;
    }
    return probe("lstat", real_lstat, path);
}

int __xstat(int ver, const char *path, void *buf)
{
    if (!real_xstat)
        real_xstat = (xstat_fn)dlsym(RTLD_NEXT, "__xstat");
    if (!real_xstat) {
        char line[BUF];
        emit(line, nac_mms_index_format(line, sizeof line, "NO_REAL",
                                        "sym=__xstat"));
        return -1;
    }
    return xprobe("xstat", real_xstat, ver ? ver : STAT_VER, path);
}

int __xstat64(int ver, const char *path, void *buf)
{
    if (!real_xstat64)
        real_xstat64 = (xstat_fn)dlsym(RTLD_NEXT, "__xstat64");
    if (!real_xstat64)
        return __xstat(ver, path, buf);
    return xprobe("xstat64", real_xstat64, ver ? ver : STAT_VER, path);
}

int __lxstat(int ver, const char *path, void *buf)
{
    if (!real_lxstat)
        real_lxstat = (xstat_fn)dlsym(RTLD_NEXT, "__lxstat");
    if (!real_lxstat) {
        char line[BUF];
        emit(line, nac_mms_index_format(line, sizeof line, "NO_REAL",
                                        "sym=__lxstat"));
        return -1;
    }
    return xprobe("lxstat", real_lxstat, ver ? ver : STAT_VER, path);
}

int __lxstat64(int ver, const char *path, void *buf)
{
    if (!real_lxstat64)
        real_lxstat64 = (xstat_fn)dlsym(RTLD_NEXT, "__lxstat64");
    if (!real_lxstat64)
        return __lxstat(ver, path, buf);
    return xprobe("lxstat64", real_lxstat64, ver ? ver : STAT_VER, path);
}
