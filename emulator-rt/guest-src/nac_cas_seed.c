/*
 * nac_cas_seed.c - opt-in observer/redirect for the shipped Media CAS reader.
 *
 * Why: the Media app's library rows are read IN-PROCESS.  MediaApp loads
 * libAfwMediaAppFrameworkService.so as a QSF plugin; that plugin imports
 * MMS_DB_open_database() from libcas-mms.so and opens
 * <mms_rw_dir>/<device>.db (normally /var/lib/mms/<device>.db).  The emulator
 * has no factory media DB, so the shipped reader opens nothing (or an empty
 * file) and the list page stays empty.
 *
 * This preload does two things and nothing else:
 *   1. logs the exact path the shipped code asks for  -> answers the open
 *      question "which device id, and does the open happen at launch?".
 *   2. when NAC_RT_CAS_SEED_DB is set, forwards the open to the data-only
 *      fixture DB staged by services.d/50-media-cas-fixture.sh.
 * It never defines a row/browse function: the rows are produced by the real
 * libcas-mms.so reading the real SQLite fixture.  Interposing the per-row
 * readers would fake the shipped interface and prove nothing; that is
 * deliberately not done.
 *
 * The settings DB (basename mms_settings.db, schema version 2) is never
 * redirected.
 *
 * Markers go to stderr (the app log) AND /dev/console (the serial witness
 * console), so the observation survives a witness that only tails the last
 * lines of the app log -- the same dual-logger pattern as nac_runup_hold.c.
 *
 * Env:
 *   NAC_RT_CAS_SEED_DB   fixture path the open is redirected to (unset = log only)
 *
 * Markers:
 *   NAC_CAS_SEED open_req=<path> redirect=<path|none> seed=<path|(unset)>
 *   NAC_CAS_SEED open_rc=<int> clean=<0|1|-1>
 *   NAC_CAS_SEED_NO_REAL sym=MMS_DB_open_database
 *
 * Build: emulator-rt/guest-src/build_cas_seed.sh (-nostdlib, guest libc/libdl).
 */
extern void *dlsym(void *, const char *);
extern char *getenv(const char *);
extern char *strrchr(const char *, int);
extern int strcmp(const char *, const char *);
extern int snprintf(char *, unsigned long, const char *, ...);
extern long write(int, const void *, unsigned long);
extern int open(const char *, int);

#define RTLD_NEXT ((void *)-1L)
#define BUF 640

typedef int (*cas_open_fn)(const char *, void **);
typedef int (*cas_clean_fn)(void *);

static cas_open_fn real_open;
static cas_clean_fn real_clean;

/* stderr (the app log) and /dev/console (serial).  The console fd is opened
 * lazily; a denial only costs the console copy, never the open itself. */
static void emit(const char *b, int n)
{
    static int con = -2;
    if (n <= 0)
        return;
    if (n >= BUF)
        n = BUF - 1;   /* snprintf truncated; never write past the buffer */
    (void)write(2, b, (unsigned long)n);
    if (con == -2)
        con = open("/dev/console", 1 /* O_WRONLY */);
    if (con >= 0)
        (void)write(con, b, (unsigned long)n);
}

static int resolve(void)
{
    if (!real_open)
        real_open = (cas_open_fn)dlsym(RTLD_NEXT, "MMS_DB_open_database");
    if (!real_clean)
        real_clean = (cas_clean_fn)dlsym(RTLD_NEXT,
                                         "MMS_DB_is_using_clean_metadata_ex");
    return real_open != 0;
}

int MMS_DB_open_database(const char *path, void **ppDb)
{
    const char *seed;
    const char *base = path;
    const char *slash;
    int redirect = 0;
    int rc;
    int clean = -1;
    int n;
    char buf[BUF];

    if (!resolve()) {
        n = snprintf(buf, sizeof buf,
                     "NAC_CAS_SEED_NO_REAL sym=MMS_DB_open_database\n");
        emit(buf, n);
        return 7;   /* the shipped function's own null-handle error */
    }

    seed = getenv("NAC_RT_CAS_SEED_DB");
    slash = path ? strrchr(path, '/') : 0;
    if (slash)
        base = slash + 1;

    if (seed && seed[0] && path &&
        strcmp(base, "mms_settings.db") != 0 && strcmp(path, seed) != 0)
        redirect = 1;

    n = snprintf(buf, sizeof buf,
                 "NAC_CAS_SEED open_req=%s redirect=%s seed=%s\n",
                 path ? path : "(null)", redirect ? seed : "none",
                 (seed && seed[0]) ? seed : "(unset)");
    emit(buf, n);

    rc = real_open(redirect ? seed : path, ppDb);
    if (real_clean && ppDb && *ppDb)
        clean = real_clean(*ppDb);
    n = snprintf(buf, sizeof buf, "NAC_CAS_SEED open_rc=%d clean=%d\n",
                 rc, clean);
    emit(buf, n);
    return rc;
}
