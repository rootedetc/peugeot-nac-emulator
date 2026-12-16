/*
 * nac_cas_seed.c - opt-in observer for the shipped Media CAS reader.
 *
 * Why: the Media app's library rows are read IN-PROCESS.  MediaApp loads
 * libAfwMediaAppFrameworkService.so as a QSF plugin; that plugin imports
 * MMS_DB_open_database() from libcas-mms.so and opens
 * <mms_rw_dir>/<device>.db (normally /var/lib/mms/<device>.db).  The static RE
 * (notes/re/media-mock-contract-2026-12-07.md §3) says no code path in this
 * image calls MMSCasController::openDb, so the open is the OPEN DISCRIMINATOR:
 * if the observer never prints open_req, the fixture on disk can never become
 * rows, whatever it contains.
 *
 * This preload observes and forwards.  It logs the exact path the shipped code
 * asks for, the return code and the clean-metadata mode, and nothing else.  It
 * deliberately does NOT redirect the open: the discriminator run must record
 * the path the SHIPPED reader really requested, so a redirect would hide the
 * only fact the run exists to capture.  A redirect switch is kept on the
 * struct for a later, explicitly separate, rows experiment.
 *
 * It never defines a row/browse function: the rows are produced by the real
 * libcas-mms.so reading the real SQLite fixture.  Interposing the per-row
 * readers would fake the shipped interface and prove nothing.
 *
 * Markers go to stderr (the app log) AND /dev/console (the serial witness
 * console), so an observation survives a witness that only tails the last
 * lines of a log -- the same dual-logger pattern as nac_stat_spy.c.
 *
 * Env:
 *   NAC_RT_CAS_SEED_DB   when set, the open is forwarded to this fixture path
 *                        instead of the requested path (OFF by default; the
 *                        discriminator run leaves it unset so `open_req=` names
 *                        what the app really asked for).  mms_settings.db is
 *                        never redirected.
 *
 * Markers (one line each, `n=` counts the observer's own calls so a witness
 * can prove freshness instead of scraping an interleaved UART):
 *   NAC_CAS_SEED open_req=/var/lib/mms/<id>.db                  <- accept line
 *   NAC_CAS_SEED open_done n=<n> path=<path> rc=<int> clean=<0|1|-1> effective=<path> redirect=<0|1>
 *   NAC_CAS_SEED_NO_REAL sym=MMS_DB_open_database
 *
 * Build: emulator-rt/guest-src/build_cas_seed.sh (-nostdlib, guest libc/libdl).
 * The pure helpers nac_cas_format_open_req(), nac_cas_resolve_target() and
 * nac_cas_format_open_done() are also compiled natively by
 * tests/test_media_open_trigger.py, so the marker bytes are unit-tested offline.
 */
extern void *dlsym(void *, const char *);
extern char *getenv(const char *);
extern char *strrchr(const char *, int);
extern int strcmp(const char *, const char *);
extern unsigned long strlen(const char *);
extern int snprintf(char *, unsigned long, const char *, ...);
extern long write(int, const void *, unsigned long);
extern int open(const char *, int);

/* The pure part of the observer: format the accept line.  No libc state, no
 * globals, so a host build can link this one symbol and check the exact text
 * the guest would print.  Returns the byte count written (0 on a null path). */
static const char kNacCasOpenReqPrefix[] = "NAC_CAS_SEED open_req=";

int nac_cas_format_open_req(char *buf, unsigned long cap, const char *path)
{
    int n;
    if (!buf || cap < 2)
        return 0;
    if (!path) {
        n = snprintf(buf, cap, "%s(null)\n", kNacCasOpenReqPrefix);
    } else if (!path[0]) {
        n = snprintf(buf, cap, "%s(empty)\n", kNacCasOpenReqPrefix);
    } else {
        n = snprintf(buf, cap, "%s%s\n", kNacCasOpenReqPrefix, path);
    }
    return n > 0 ? n : 0;
}

static const char *nac_cas_label_path(const char *path)
{
    if (!path)
        return "(null)";
    if (!path[0])
        return "(empty)";
    return path;
}

/* Pure redirect decision: redirect only when seed is non-empty, differs from
 * the requested path, and the target is not mms_settings.db. */
const char *nac_cas_resolve_target(const char *path, const char *seed,
                                   int *redirect_out)
{
    const char *base = path;
    const char *slash = path ? strrchr(path, '/') : 0;
    int redirect = 0;

    if (slash)
        base = slash + 1;
    if (seed && seed[0] && path && base &&
        strcmp(base, "mms_settings.db") != 0 && strcmp(path, seed) != 0)
        redirect = 1;
    if (redirect_out)
        *redirect_out = redirect;
    return redirect ? seed : path;
}

/* Pure completion formatter: always records both the requested path and the
 * effective path passed to real_open(), plus an explicit redirect=0|1 flag. */
int nac_cas_format_open_done(char *buf, unsigned long cap, unsigned long n_call,
                             const char *path, const char *effective,
                             int redirect, int rc, int clean)
{
    int n;
    if (!buf || cap < 2)
        return 0;
    n = snprintf(buf, cap,
                 "NAC_CAS_SEED open_done n=%lu path=%s rc=%d clean=%d "
                 "effective=%s redirect=%d\n",
                 n_call, nac_cas_label_path(path), rc, clean,
                 nac_cas_label_path(effective), redirect ? 1 : 0);
    return n > 0 ? n : 0;
}

#define RTLD_NEXT ((void *)-1L)
#define BUF 640

typedef int (*cas_open_fn)(const char *, void **);
typedef int (*cas_clean_fn)(void *);

static cas_open_fn real_open;
static cas_clean_fn real_clean;
static unsigned long cas_n;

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
    const char *effective;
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

    cas_n++;
    /* The accept line, from the same formatter the offline test pins. */
    n = nac_cas_format_open_req(buf, sizeof buf, path);
    emit(buf, n);

    /* Opt-in redirect (a LATER rows experiment, not this discriminator). */
    seed = getenv("NAC_RT_CAS_SEED_DB");
    effective = nac_cas_resolve_target(path, seed, &redirect);

    rc = real_open(effective, ppDb);
    if (real_clean && ppDb && *ppDb)
        clean = real_clean(*ppDb);
    n = nac_cas_format_open_done(buf, sizeof buf, cas_n, path, effective,
                                 redirect, rc, clean);
    emit(buf, n);
    return rc;
}
