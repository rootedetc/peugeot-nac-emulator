/* nac_statusline_force.c - keep the stock StatusLineApi group visibility true.
 *
 * The stock status bar QML binds GroupLoader.visibility to
 * StatusLineApi.isTimeGroupVisible / isTemperatureGroupVisible. Under the
 * QEMU lane the status-line manager is not driven by the real winston screen
 * manager, so those properties stay false and the stock group QML (clock,
 * outside temperature) never loads even though its data providers are live.
 *
 * This diagnostic preload starts a small thread after the HMI is up, resolves
 * the real stock InternalAppApi singleton/slots, and calls the two visibility
 * slots. It does not draw anything and does not alter stock files.
 *
 * Build: -nostdlib shared object against the guest libc/libdl/libpthread,
 * preloaded into HMIInternalApplication.
 */
typedef unsigned long size_t;
extern int printf(const char *, ...);
extern void *dlopen(const char *, int);
extern void *dlsym(void *, const char *);
extern char *dlerror(void);
extern int pthread_create(unsigned long *, const void *, void *(*)(void *), void *);
extern int usleep(unsigned int);
extern void _exit(int);
extern char *getenv(const char *);
extern long atol(const char *);

#define RTLD_NOW 2
#define RTLD_GLOBAL 0x100

static void force_once(void)
{
    static void *lib;
    static void *(*api_instance)(void);
    static void *(*get_api)(void);
    static void (*time_vis)(void *, int);
    static void (*temp_vis)(void *, int);
    void *api;

    static int logged;
    if (!lib) {
        lib = dlopen("/usr/lib/ovip/HMIInternal/InternalAppApi/libInternalAppApi.so.1.0.0",
                     RTLD_NOW | RTLD_GLOBAL);
        if (!lib) lib = dlopen("libInternalAppApi.so.1", RTLD_NOW | RTLD_GLOBAL);
        if (!lib) {
            printf("NAC_RT_STATUSLINE_FORCE state=no_lib err=%s\n",
                   dlerror() ? dlerror() : "-");
            return;
        }
        api_instance = dlsym(lib, "_ZN14InternalAppApi8instanceEv");
        get_api = dlsym(lib, "_ZN14InternalAppApi16getStatusLineApiEv");
        time_vis = dlsym(lib, "_ZN13StatusLineApi19sltTimeGroupVisibleEb");
        temp_vis = dlsym(lib, "_ZN13StatusLineApi26sltTemperatureGroupVisibleEb");
        if (!lib) return;
    }
    if (!get_api) return;
    if (api_instance) api_instance();
    api = get_api();
    if (!api) return;
    if (time_vis) time_vis(api, 1);
    if (temp_vis) temp_vis(api, 1);
    if (!logged) {
        printf("NAC_RT_STATUSLINE_FORCE api=%p time=%d temp=%d\n",
               api, time_vis != 0, temp_vis != 0);
        logged = 1;
    }
}

static void *force_thread(void *unused)
{
    /* NAC_STATUSLINE_FORCE_SECS overrides the 90 s default so slow (TCG)
     * boots keep re-asserting visibility long after the QML status bar and
     * the API singleton come up. Upper bound only; default unchanged. */
    const char *env = getenv("NAC_STATUSLINE_FORCE_SECS");
    long secs = env ? atol(env) : 90;
    long i;
    (void)unused;
    if (secs <= 0) secs = 90;
    usleep(5000000); /* let the QML status bar and API singleton come up */
    for (i = 0; i < secs; ++i) {
        force_once();
        usleep(1000000);
    }
    return 0;
}

__attribute__((constructor)) static void run(void)
{
    unsigned long tid = 0;
    if (pthread_create(&tid, 0, force_thread, 0) != 0)
        printf("NAC_RT_STATUSLINE_FORCE state=no_thread\n");
}
