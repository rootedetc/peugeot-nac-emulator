/* nac_stat_spy.c - opt-in diagnostic preload that logs stat/fopen paths.
 *
 * Why: the persistence client library (PCL) decides whether an application's
 * Persistence RCT is available by stat()ing a templated path (see
 * libpersistence_client_library check_if_rct_exists_for_app). The exact
 * template is built from format strings that are awkward to recover
 * statically, so this spy records the real paths the shipped binaries ask for.
 * That identifies exactly which RCT/factory files must be provided as a data
 * fixture for PCL to initialise in this emulator (the factory partition data
 * is not part of the shipped artifacts).
 *
 * Observes and forwards only: every call reaches the real libc function.
 * Preloaded selectively (NAC_RT_STAT_SPY=1) into the master/NSM.
 */
extern int fprintf(void *, const char *, ...);
extern void *stderr;
extern void *dlsym(void *, const char *);
extern char *getenv(const char *);
extern char *strstr(const char *, const char *);

typedef int (*StatFn)(int, const char *, void *);
typedef void *(*FopenFn)(const char *, const char *);
typedef int (*OpenFn)(const char *, int, int);

static StatFn real_xstat;
static StatFn real_xstat64;
static FopenFn real_fopen;
static OpenFn real_open;
static OpenFn real_open64;
extern int *__errno_location(void);

static int wanted(const char *path)
{
    if (!path) return 0;
    if (getenv("NAC_STAT_SPY_ALL")) return 1;
    /* Narrow media mode: the tile app polls its persistence resource table
     * every few ms, which floods the app log. With this switch only the
     * in-process CAS path (/var/lib/mms/<device>.db) is logged. */
    if (getenv("NAC_STAT_SPY_MEDIA"))
        return strstr(path, "/var/lib/mms") || strstr(path, "jukebox");
    if (strstr(path, "mnt-wt")) return 1;
    if (strstr(path, "mnt-rd")) return 1;
    if (strstr(path, "mnt-c")) return 1;
    if (strstr(path, "rct")) return 1;
    if (strstr(path, "RCT")) return 1;
    if (strstr(path, "persist")) return 1;
    if (strstr(path, "node/")) return 1;
    if (strstr(path, "user/")) return 1;
    if (strstr(path, "defaultData")) return 1;
    if (strstr(path, "configurableDefaultData")) return 1;
    if (strstr(path, "resource-table")) return 1;
    if (strstr(path, "/Data")) return 1;
    /* Media in-process CAS: the shipped libcas-mms opens
     * /var/lib/mms/<device>.db; log the real path/rc without flooding the
     * app log (opt-in observational preload only). */
    if (strstr(path, "/var/lib/mms")) return 1;
    if (strstr(path, "jukebox")) return 1;
    return 0;
}

int __xstat(int ver, const char *path, void *buf)
{
    if (!real_xstat)
        real_xstat = (StatFn)dlsym((void *)-1, "__xstat");
    if (wanted(path))
        fprintf(stderr, "NAC_STAT_SPY __xstat path=%s\n", path);
    if (!real_xstat) return -1;
    return real_xstat(ver, path, buf);
}

int __xstat64(int ver, const char *path, void *buf)
{
    if (!real_xstat64)
        real_xstat64 = (StatFn)dlsym((void *)-1, "__xstat64");
    if (wanted(path))
        fprintf(stderr, "NAC_STAT_SPY __xstat64 path=%s\n", path);
    if (!real_xstat64) return -1;
    return real_xstat64(ver, path, buf);
}

int open(const char *path, int flags, int mode)
{
    int rc;
    if (!real_open)
        real_open = (OpenFn)dlsym((void *)-1, "open");
    if (!real_open) return -1;
    rc = real_open(path, flags, mode);
    if (wanted(path))
        fprintf(stderr, "NAC_STAT_SPY open path=%s flags=%d rc=%d errno=%d\n",
                path, flags, rc, rc < 0 ? *__errno_location() : 0);
    return rc;
}

int open64(const char *path, int flags, int mode)
{
    int rc;
    if (!real_open64)
        real_open64 = (OpenFn)dlsym((void *)-1, "open64");
    if (!real_open64) return -1;
    rc = real_open64(path, flags, mode);
    if (wanted(path))
        fprintf(stderr, "NAC_STAT_SPY open64 path=%s flags=%d rc=%d errno=%d\n",
                path, flags, rc, rc < 0 ? *__errno_location() : 0);
    return rc;
}

void *fopen(const char *path, const char *mode)
{
    if (!real_fopen)
        real_fopen = (FopenFn)dlsym((void *)-1, "fopen");
    if (wanted(path))
        fprintf(stderr, "NAC_STAT_SPY fopen path=%s mode=%s\n",
                path, mode ? mode : "?");
    if (!real_fopen) return 0;
    return real_fopen(path, mode);
}
