/* nac_pcl_spy.c - opt-in diagnostic preload that logs the real PCL init path.
 *
 * Why: the -32 chain ("PCL not initialized" from pclLifecycleSet when the init
 * counter is 0) only shows the symptom. GenKit's PCL DLT context registration
 * fails in this lane (no /tmp/dlt FIFO), so pclInitLibrary's own DLT strings
 * never surface. This interposer logs return codes to stderr instead:
 *   pclInitLibrary         - the overall rc (-0x24 = IPC/PAS registration failed)
 *   persIpcRegisterToPAS   - exported by libpers_common.so.2, rc names the step
 *   g_bus_get_sync         - NULL => the PCL D-Bus thread could not connect
 *   g_dbus_proxy_new_sync  - NULL + name/path => PersAdmin proxy creation failed
 * Observes and forwards only: every real function always runs. Preloaded
 * opt-in via NAC_RT_STAT_SPY=1 next to libNacStatSpy.so (nav stack launches).
 */
extern int fprintf(void *, const char *, ...);
extern void *stderr;
extern void *dlsym(void *, const char *);

typedef int (*InitFn)(char *, int);
typedef int (*RegFn)(int *, char *, int, int);
typedef void *(*BusFn)(int, void *, void **);
typedef void *(*ProxyFn)(void *, int, const char *, const char *, const char *,
                         void *, void **);
typedef char *(*AddrFn)(int, void *, void **);
typedef void *(*ConnFn)(const char *, int, void *, void *, void **);
typedef unsigned int (*OwnFn)(int, const char *, int, void *, void *, void *, void *);
typedef void *(*CallSyncFn)(void *, const char *, void *, int, int, void *, void **);
typedef const char *(*ProxyNameFn)(void *);
typedef const char *(*ProxyIfaceFn)(void *);

int pclInitLibrary(char *app, int shutdown_mode)
{
    static InitFn real;
    int rc;
    if (!real)
        real = (InitFn)dlsym((void *)-1, "pclInitLibrary");
    rc = real ? real(app, shutdown_mode) : -1;
    fprintf(stderr, "NAC_PCL_SPY pclInitLibrary app=%s shutdown=%d rc=%d (0x%x)\n",
            app ? app : "(null)", shutdown_mode, rc, (unsigned int)rc);
    return rc;
}

int persIpcRegisterToPAS(int *cb, char *app, int a, int b)
{
    static RegFn real;
    int rc;
    if (!real)
        real = (RegFn)dlsym((void *)-1, "persIpcRegisterToPAS");
    rc = real ? real(cb, app, a, b) : -1;
    fprintf(stderr, "NAC_PCL_SPY persIpcRegisterToPAS app=%s rc=%d (0x%x)\n",
            app ? app : "(null)", rc, (unsigned int)rc);
    return rc;
}

void *g_bus_get_sync(int bus_type, void *cancellable, void **error)
{
    static BusFn real;
    void *rc;
    if (!real)
        real = (BusFn)dlsym((void *)-1, "g_bus_get_sync");
    rc = real ? real(bus_type, cancellable, error) : 0;
    fprintf(stderr, "NAC_PCL_SPY g_bus_get_sync type=%d conn=%p\n", bus_type, rc);
    return rc;
}

void *g_dbus_proxy_new_sync(void *conn, int flags, const char *name,
                            const char *path, const char *iface,
                            void *cancellable, void **error)
{
    static ProxyFn real;
    void *rc;
    if (!real)
        real = (ProxyFn)dlsym((void *)-1, "g_dbus_proxy_new_sync");
    rc = real ? real(conn, flags, name, path, iface, cancellable, error) : 0;
    fprintf(stderr, "NAC_PCL_SPY g_dbus_proxy_new_sync name=%s path=%s proxy=%p\n",
            name ? name : "?", path ? path : "?", rc);
    return rc;
}

char *g_dbus_address_get_for_bus_sync(int bus_type, void *cancellable, void **error)
{
    static AddrFn real;
    char *rc;
    if (!real)
        real = (AddrFn)dlsym((void *)-1, "g_dbus_address_get_for_bus_sync");
    rc = real ? real(bus_type, cancellable, error) : 0;
    fprintf(stderr, "NAC_PCL_SPY g_dbus_address_get_for_bus_sync type=%d addr=%s\n",
            bus_type, rc ? rc : "(null)");
    return rc;
}

void *g_dbus_connection_new_for_address_sync(const char *addr, int flags,
                                             void *observer, void *cancellable,
                                             void **error)
{
    static ConnFn real;
    void *rc;
    if (!real)
        real = (ConnFn)dlsym((void *)-1, "g_dbus_connection_new_for_address_sync");
    rc = real ? real(addr, flags, observer, cancellable, error) : 0;
    fprintf(stderr, "NAC_PCL_SPY g_dbus_connection_new_for_address_sync addr=%s flags=%d conn=%p\n",
            addr ? addr : "(null)", flags, rc);
    return rc;
}

unsigned int g_bus_own_name(int bus_type, const char *name, int flags,
                            void *acquired, void *lost, void *data, void *destroy)
{
    static OwnFn real;
    unsigned int rc;
    if (!real)
        real = (OwnFn)dlsym((void *)-1, "g_bus_own_name");
    rc = real ? real(bus_type, name, flags, acquired, lost, data, destroy) : 0;
    fprintf(stderr, "NAC_PCL_SPY g_bus_own_name type=%d name=%s id=%u\n",
            bus_type, name ? name : "(null)", rc);
    return rc;
}

void *g_dbus_proxy_call_sync(void *proxy, const char *member, void *params,
                             int flags, int timeout, void *cancellable, void **error)
{
    static CallSyncFn real;
    static ProxyNameFn pname;
    static ProxyIfaceFn piface;
    void *rc;
    if (!real) {
        real = (CallSyncFn)dlsym((void *)-1, "g_dbus_proxy_call_sync");
        pname = (ProxyNameFn)dlsym((void *)-1, "g_dbus_proxy_get_name");
        piface = (ProxyIfaceFn)dlsym((void *)-1, "g_dbus_proxy_get_interface_name");
    }
    rc = real ? real(proxy, member, params, flags, timeout, cancellable, error) : 0;
    fprintf(stderr, "NAC_PCL_SPY g_dbus_proxy_call_sync dest=%s iface=%s member=%s ok=%p\n",
            pname ? (pname(proxy) ? pname(proxy) : "?") : "?",
            piface ? (piface(proxy) ? piface(proxy) : "?") : "?",
            member ? member : "?", rc);
    return rc;
}
