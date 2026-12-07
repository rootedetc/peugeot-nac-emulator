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
 *   open / open64         - creates/writes of any DB under the mms_rw_dir
 *   opendir               - the jukebox tree walk (root + first level)
 *   unlink                - deleted content (diff_dbs removed rows)
 *
 * The jukebox DB the shipped writer produces is a normal SQLite file, so the
 * row count is NOT read here: the witness reads it with an offline
 * `SELECT COUNT(*) ... WHERE class & 0x100` copy (tools/media_stockwriter_readout.py)
 * once the guest confirms the writer finished.  Interposing the row readers
 * would fake the interface this lane exists to prove.
 *
 * Markers (stderr + /dev/console, same dual-logger as nac_stat_spy.c):
 *   NAC_MMS_INDEX_WALK event=open|readdir n=<n> path=<dir>
 *   NAC_MMS_INDEX_DB event=open|create|write n=<n> path=<db> flags=<o> rc=<r>
 *   NAC_MMS_INDEX_UNLINK path=<p> rc=<r>
 *   NAC_MMS_INDEX_NO_REAL sym=<name>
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

#define RTLD_NEXT ((void *)-1L)
#define BUF 640

typedef int (*cas_open_fn)(const char *, void **);
typedef void *(*opendir_fn)(const char *);
typedef int (*open_fn)(const char *, int, int);
typedef int (*unlink_fn)(const char *);

static cas_open_fn real_cas_open;
static opendir_fn real_opendir;
static open_fn real_open;
static open_fn real_open64;
static unlink_fn real_unlink;
static unsigned long index_n;

static const char kRootDefault[] = "/media/datastore_rw/jukebox";
static const char kDbDirDefault[] = "/var/lib/mms";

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

/* The DB the indexer opens, e.g. /var/lib/mms/jukebox.db.  Interpose the CAS
 * entry point so the accept-line partner is recorded even if the writer opens
 * the file before any libc open is visible to this preload. */
int MMS_DB_open_database(const char *path, void **ppDb)
{
    char line[BUF];
    char fields[BUF];
    int rc;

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
    snprintf(fields, sizeof fields, "event=done n=%lu rc=%d", index_n, rc);
    emit(line, nac_mms_index_format(line, sizeof line, "DB", fields));
    return rc;
}

void *opendir(const char *path)
{
    char line[BUF];
    char fields[BUF];

    if (!real_opendir)
        real_opendir = (opendir_fn)dlsym(RTLD_NEXT, "opendir");
    if (!real_opendir)
        return 0;
    if (path && strstr(path, root_dir())) {
        index_n++;
        snprintf(fields, sizeof fields, "event=open n=%lu path=%s", index_n, path);
        emit(line, nac_mms_index_format(line, sizeof line, "WALK", fields));
    }
    return real_opendir(path);
}

/* libc open: log creates/writes of the watched DB directory.  This is the
 * bytes-on-disk witness; the classifier requires at least one create|write. */
static int watch_open(const char *path, int flags, int mode, open_fn fn)
{
    char buf[BUF];
    const char *kind;
    int rc;
    int is_db;

    if (!path || !fn)
        return -1;
    is_db = strstr(path, db_dir()) != 0 && strstr(path, ".db") != 0;
    if (!is_db)
        return fn(path, flags, mode);
    kind = (flags & 0100 /* O_CREAT */) ? "create" : "open";
    index_n++;
    snprintf(buf, sizeof buf, "NAC_MMS_INDEX_DB event=%s n=%lu path=%s flags=%d rc=-1\n",
             kind, index_n, path, flags);
    emit(buf, (int)strlen(buf));
    rc = fn(path, flags, mode);
    snprintf(buf, sizeof buf, "NAC_MMS_INDEX_DB event=%s n=%lu path=%s flags=%d rc=%d\n",
             kind, index_n, path, flags, rc);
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
        snprintf(buf, sizeof buf, "NAC_MMS_INDEX_UNLINK path=%s rc=%d\n", path, rc);
        emit(buf, (int)strlen(buf));
    }
    return rc;
}
