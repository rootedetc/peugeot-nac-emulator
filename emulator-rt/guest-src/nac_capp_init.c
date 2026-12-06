/* nac_capp_init.c - observation-only preload for the shipped CarPlay app's
 * init gate (B6 / P5a). It never changes behaviour: every interposed call
 * forwards to the real libc/PCL entry point.
 *
 * Why: `CCarPlayAppLogicMain::onStartApplication()` calls
 * `CCarPlayDiagnosis::isCarPlayAvailable()`, whose inputs are (a) the SSW
 * feature cap queried for the literal "DIPO" and, only if that is 1, (b) the
 * first raw byte of the PCL key `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000`
 * (decomp/libCarPlayAL.c @37d8630c / @37d852a8; note
 * notes/re/carplay-init-gate-2026-12-06.md). The shipped binary prints both
 * values itself via qDebug; this shim adds the two measurements that the log
 * cannot give:
 *
 *   - the exact bytes the PCL layer returns for that key, including the
 *     pclInitLibrary return code (the ctor's namespace is
 *     "ovip-sys-conn-carplay"), and the same read done independently in a
 *     sacrificial process before/after the app runs;
 *   - which .qml files the process really opens (the QML entry question), by
 *     logging open/open64/fopen/fopen64 of .qml paths, deduped and bounded.
 *
 * Env:
 *   NAC_CAPP_TRACE=1          log pclInitLibrary/pclKeyGetSize/pclKeyReadData
 *   NAC_CAPP_OPEN_TRACE=1     log .qml opens (implies nothing else)
 *   NAC_CAPP_PCL_READ_KEY=K   constructor performs ONE read-only PCL read of K
 *   NAC_CAPP_PCL_APP=A        PCL app namespace for that read (default
 *                             ovip-sys-conn-carplay, the AL ctor's own)
 *
 * Markers (all bounded, one line each):
 *   NAC_CAPP_PCL_INIT app=<a> rc=<n>
 *   NAC_CAPP_PCL_SIZE key=<k> rc=<n>
 *   NAC_CAPP_PCL_READ key=<k> len=<n> rc=<n> first=<d> hex=<hh..>
 *   NAC_CAPP_OPEN_QML path=<p> rc=<n>
 *
 * Read-only: no key is ever written by this file, no shipped byte is touched.
 */
extern int fprintf(void *, const char *, ...);
extern void *stderr;
extern void *dlsym(void *, const char *);
extern char *getenv(const char *);
extern char *strstr(const char *, const char *);
extern int strcmp(const char *, const char *);
extern unsigned long strlen(const char *);

typedef int (*PclInitFn)(const char *, int);
typedef int (*PclSizeFn)(unsigned int, const char *, unsigned int, unsigned int);
typedef int (*PclReadFn)(unsigned int, const char *, unsigned int, unsigned int,
                         void *, unsigned int);
typedef int (*OpenFn)(const char *, int, int);
typedef void *(*FopenFn)(const char *, const char *);

#define RTLD_NEXT ((void *)-1L)

static PclInitFn real_pcl_init;
static PclSizeFn real_pcl_size;
static PclReadFn real_pcl_read;
static OpenFn real_open;
static OpenFn real_open64;
static FopenFn real_fopen;
static FopenFn real_fopen64;

static int trace_on(void)
{
    const char *v = getenv("NAC_CAPP_TRACE");
    return v && v[0] == '1';
}

static int open_trace_on(void)
{
    const char *v = getenv("NAC_CAPP_OPEN_TRACE");
    return v && v[0] == '1';
}

/* Bounded dedupe of .qml paths: the same entry file is opened repeatedly by
 * Qt's import scanner and the log must stay short enough for the serial
 * console. 24 distinct paths is more than any single app init opens. */
#define QML_SEEN_MAX 24
#define QML_PATH_MAX 192
static char qml_seen[QML_SEEN_MAX][QML_PATH_MAX];
static int qml_seen_n;

static int qml_new(const char *path)
{
    int i;
    if (strlen(path) >= QML_PATH_MAX) return 0;
    for (i = 0; i < qml_seen_n; i++)
        if (strcmp(qml_seen[i], path) == 0) return 0;
    if (qml_seen_n >= QML_SEEN_MAX) return 0;
    {
        int j = 0;
        while (path[j] && j < QML_PATH_MAX - 1) {
            qml_seen[qml_seen_n][j] = path[j];
            j++;
        }
        qml_seen[qml_seen_n][j] = 0;
    }
    qml_seen_n++;
    return 1;
}

static void note_qml(const char *path, int rc)
{
    if (!path || !strstr(path, ".qml")) return;
    if (!qml_new(path)) return;
    fprintf(stderr, "NAC_CAPP_OPEN_QML path=%s rc=%d\n", path, rc);
}

static void log_hex(const char *key, const unsigned char *buf, int n, int rc)
{
    char hex[33];
    static const char d[] = "0123456789abcdef";
    int i, m = n < 16 ? n : 16;
    if (m < 0) m = 0;
    for (i = 0; i < m; i++) {
        hex[i * 2] = d[buf[i] >> 4];
        hex[i * 2 + 1] = d[buf[i] & 0x0f];
    }
    hex[m * 2] = 0;
    fprintf(stderr, "NAC_CAPP_PCL_READ key=%s len=%d rc=%d first=%d hex=%s\n",
            key, n, rc, m > 0 ? (int)buf[0] : -1, hex);
}

__attribute__((constructor)) static void nac_capp_init_main(void)
{
    const char *key = getenv("NAC_CAPP_PCL_READ_KEY");
    const char *app = getenv("NAC_CAPP_PCL_APP");
    unsigned char buf[32];
    int size, rc;

    if (!key || !key[0]) return;
    if (!app || !app[0]) app = "ovip-sys-conn-carplay";
    if (!real_pcl_init) real_pcl_init = (PclInitFn)dlsym(RTLD_NEXT, "pclInitLibrary");
    if (!real_pcl_size) real_pcl_size = (PclSizeFn)dlsym(RTLD_NEXT, "pclKeyGetSize");
    if (!real_pcl_read) real_pcl_read = (PclReadFn)dlsym(RTLD_NEXT, "pclKeyReadData");
    if (!real_pcl_init || !real_pcl_size || !real_pcl_read) {
        fprintf(stderr, "NAC_CAPP_PCL_UNAVAILABLE key=%s init=%d size=%d read=%d\n",
                key, real_pcl_init != 0, real_pcl_size != 0, real_pcl_read != 0);
        return;
    }
    rc = real_pcl_init(app, 0);
    fprintf(stderr, "NAC_CAPP_PCL_INIT app=%s rc=%d\n", app, rc);
    if (rc < 0) return;
    size = real_pcl_size(0, key, 0, 0);
    fprintf(stderr, "NAC_CAPP_PCL_SIZE key=%s rc=%d\n", key, size);
    if (size < 1) return;
    if (size > (int)sizeof(buf)) size = (int)sizeof(buf);
    rc = real_pcl_read(0, key, 0, 0, buf, (unsigned int)size);
    if (rc < 0) {
        fprintf(stderr, "NAC_CAPP_PCL_READ_FAIL key=%s rc=%d\n", key, rc);
        return;
    }
    log_hex(key, buf, rc, rc);
}

/* ---- PCL interposers (the app's own calls; forward only) ----------------- */
int pclInitLibrary(const char *app_name, int shutdown_mode)
{
    int rc;
    if (!real_pcl_init) real_pcl_init = (PclInitFn)dlsym(RTLD_NEXT, "pclInitLibrary");
    if (!real_pcl_init) return -1;
    rc = real_pcl_init(app_name, shutdown_mode);
    if (trace_on())
        fprintf(stderr, "NAC_CAPP_PCL_INIT app=%s rc=%d\n",
                app_name ? app_name : "?", rc);
    return rc;
}

int pclKeyGetSize(unsigned int db, const char *key, unsigned int a, unsigned int b)
{
    int rc;
    if (!real_pcl_size) real_pcl_size = (PclSizeFn)dlsym(RTLD_NEXT, "pclKeyGetSize");
    if (!real_pcl_size) return -1;
    rc = real_pcl_size(db, key, a, b);
    if (trace_on())
        fprintf(stderr, "NAC_CAPP_PCL_SIZE key=%s rc=%d\n", key ? key : "?", rc);
    return rc;
}

int pclKeyReadData(unsigned int db, const char *key, unsigned int a,
                   unsigned int b, void *data, unsigned int len)
{
    int rc;
    if (!real_pcl_read) real_pcl_read = (PclReadFn)dlsym(RTLD_NEXT, "pclKeyReadData");
    if (!real_pcl_read) return -1;
    rc = real_pcl_read(db, key, a, b, data, len);
    if (trace_on() && key)
        log_hex(key, (const unsigned char *)data, rc > 0 ? rc : 0, rc);
    return rc;
}

/* ---- QML open trace ------------------------------------------------------ */
int open(const char *path, int flags, int mode)
{
    int rc;
    if (!real_open) real_open = (OpenFn)dlsym(RTLD_NEXT, "open");
    if (!real_open) return -1;
    rc = real_open(path, flags, mode);
    if (open_trace_on()) note_qml(path, rc);
    return rc;
}

int open64(const char *path, int flags, int mode)
{
    int rc;
    if (!real_open64) real_open64 = (OpenFn)dlsym(RTLD_NEXT, "open64");
    if (!real_open64) return -1;
    rc = real_open64(path, flags, mode);
    if (open_trace_on()) note_qml(path, rc);
    return rc;
}

void *fopen(const char *path, const char *mode)
{
    void *rc;
    if (!real_fopen) real_fopen = (FopenFn)dlsym(RTLD_NEXT, "fopen");
    if (!real_fopen) return 0;
    rc = real_fopen(path, mode);
    if (open_trace_on()) note_qml(path, rc != 0);
    return rc;
}

void *fopen64(const char *path, const char *mode)
{
    void *rc;
    if (!real_fopen64) real_fopen64 = (FopenFn)dlsym(RTLD_NEXT, "fopen64");
    if (!real_fopen64) return 0;
    rc = real_fopen64(path, mode);
    if (open_trace_on()) note_qml(path, rc != 0);
    return rc;
}
