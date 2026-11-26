/* nac_systemd_shim.c - minimal org.freedesktop.systemd1.Manager shim.
 *
 * The firmware's real `systemd --user` segfaults on this 3.10 kernel, so the
 * stock Node Startup Controller's StartUnit calls fail before it can drive NSM
 * to LUC registration (which is what makes the master show apps). This helper
 * owns the systemd1 bus name and answers the handful of Manager methods NSC
 * uses; StartUnit on a `luc@<instance>.service` really executes
 * /lib/systemd/system/cgroups/luc-client.sh <instance> (the stock unit body).
 *
 * Diagnostic lane only: it never edits units and logs every request.
 * Built -nostdlib against the guest libdbus-1.so.3/libc and preloaded into
 * busybox; a constructor starts the message loop.
 */
extern int printf(const char *, ...);
/* Redirect this diagnostic to stderr: stdout to a log file is block-buffered
 * and a long-lived shim would never flush it. */
#define printf(...) fprintf(stderr, __VA_ARGS__)
extern int fprintf(void *, const char *, ...);
extern void *stderr;
extern char *getenv(const char *);
extern int strcmp(const char *, const char *);
extern char *strstr(const char *, const char *);
extern char *strncpy(char *, const char *, unsigned long);
extern int snprintf(char *, unsigned long, const char *, ...);
extern int system(const char *);
extern void _exit(int);
extern int usleep(unsigned int);

typedef void *Ptr;
typedef unsigned int U32;
typedef union { void *align; unsigned long long a64; char bytes[128]; } Iter;

extern Ptr dbus_bus_get(int, Ptr);
extern int dbus_bus_request_name(Ptr, const char *, unsigned int, Ptr);
extern int dbus_connection_read_write_dispatch(Ptr, int);
extern int dbus_connection_register_object_path(Ptr, const char *, const void *, Ptr);
extern Ptr dbus_message_new_method_return(Ptr);
extern int dbus_message_iter_init(Ptr, Iter *);
extern int dbus_message_iter_init_append(Ptr, Iter *);
extern int dbus_message_iter_get_arg_type(Iter *);
extern void dbus_message_iter_get_basic(Iter *, void *);
extern int dbus_message_iter_next(Iter *);
extern int dbus_message_iter_append_basic(Iter *, int, const void *);
extern int dbus_connection_send(Ptr, Ptr, U32 *);
extern void dbus_connection_flush(Ptr);
extern void dbus_message_unref(Ptr);
extern const char *dbus_message_get_interface(Ptr);
extern const char *dbus_message_get_member(Ptr);
extern const char *dbus_message_get_path(Ptr);

#define BUS_SYSTEM 1
#define TYPE_STRING 's'
#define TYPE_OBJPATH 'o'
#define TYPE_UINT32 'u'

typedef struct {
    void *unregister_function;
    void *message_function;
    void *pad1, *pad2, *pad3, *pad4;
    void *user_data;
} VTable;

static Ptr g_conn;
static int g_job;

static int reply_basic(Ptr msg, int type, const char *value)
{
    Ptr r = dbus_message_new_method_return(msg);
    Iter it;
    if (!r) return 0;
    if (dbus_message_iter_init_append(r, &it))
        dbus_message_iter_append_basic(&it, type, &value);
    else if (type == TYPE_STRING || type == TYPE_OBJPATH)
        dbus_message_iter_append_basic(&it, type, &value);
    dbus_connection_send(g_conn, r, 0);
    dbus_connection_flush(g_conn);
    dbus_message_unref(r);
    return 1;
}

static int reply_empty(Ptr msg)
{
    Ptr r = dbus_message_new_method_return(msg);
    if (!r) return 0;
    dbus_connection_send(g_conn, r, 0);
    dbus_connection_flush(g_conn);
    dbus_message_unref(r);
    return 1;
}

static void run_unit(const char *unit)
{
    char cmd[512];
    const char *at, *dot;
    if (!unit) return;
    at = strstr(unit, "luc@");
    if (at) {
        char inst[128];
        unsigned long n;
        at += 4;
        dot = strstr(at, ".service");
        n = dot ? (unsigned long)(dot - at) : 0;
        if (n == 0 || n >= sizeof(inst)) return;
        strncpy(inst, at, n);
        inst[n] = 0;
        printf("NAC_SYSTEMD_SHIM start luc instance=%s\n", inst);
        snprintf(cmd, sizeof(cmd), "/lib/systemd/system/cgroups/luc-client.sh %s >/tmp/nac-luc-client-%s.log 2>&1", inst, inst);
        system(cmd);
        return;
    }
    if (strstr(unit, "luc-manager.service")) {
        printf("NAC_SYSTEMD_SHIM start luc-manager\n");
        system("/lib/systemd/system/cgroups/luc-manager.sh >/tmp/nac-luc-manager-shim.log 2>&1 &");
        return;
    }
    printf("NAC_SYSTEMD_SHIM start unit=%s (no local body)\n", unit);
}

static int on_message(Ptr conn, Ptr msg, Ptr user_data)
{
    const char *iface = dbus_message_get_interface(msg);
    const char *member = dbus_message_get_member(msg);
    const char *path = dbus_message_get_path(msg);
    char objs[64];
    Iter it;
    (void)conn; (void)user_data;
    if (!member) return 0;
    if (!iface || !strstr(iface, "systemd1.Manager")) {
        if (iface && strstr(iface, "org.freedesktop.DBus.Properties")) {
            printf("NAC_SYSTEMD_SHIM props member=%s path=%s\n", member, path ? path : "?");
            reply_empty(msg);
            return 1;
        }
        return 0;
    }
    printf("NAC_SYSTEMD_SHIM call member=%s\n", member);
    if (!strcmp(member, "StartUnit") || !strcmp(member, "StartUnitReplace") ||
        !strcmp(member, "StopUnit") || !strcmp(member, "RestartUnit") ||
        !strcmp(member, "TryRestartUnit") || !strcmp(member, "ReloadUnit")) {
        const char *unit = 0;
        dbus_message_iter_init(msg, &it);
        if (dbus_message_iter_get_arg_type(&it) == TYPE_STRING)
            dbus_message_iter_get_basic(&it, &unit);
        if (!strcmp(member, "StartUnit") || !strcmp(member, "StartUnitReplace"))
            run_unit(unit);
        ++g_job;
        snprintf(objs, sizeof(objs), "/org/freedesktop/systemd1/job/%d", g_job);
        reply_basic(msg, TYPE_OBJPATH, objs);
        return 1;
    }
    if (!strcmp(member, "GetUnit") || !strcmp(member, "LoadUnit") ||
        !strcmp(member, "GetUnitByPID")) {
        const char *unit = "unit";
        dbus_message_iter_init(msg, &it);
        if (dbus_message_iter_get_arg_type(&it) == TYPE_STRING)
            dbus_message_iter_get_basic(&it, &unit);
        printf("NAC_SYSTEMD_SHIM lookup unit=%s\n", unit ? unit : "?");
        snprintf(objs, sizeof(objs), "/org/freedesktop/systemd1/unit/shim_%d", ++g_job);
        reply_basic(msg, TYPE_OBJPATH, objs);
        return 1;
    }
    if (!strcmp(member, "GetUnitFileState")) {
        reply_basic(msg, TYPE_STRING, "enabled");
        return 1;
    }
    printf("NAC_SYSTEMD_SHIM unhandled member=%s\n", member);
    reply_empty(msg);
    return 1;
}

static void *shim_thread(void *arg)
{
    static const VTable vt = { 0, (void *)on_message, 0, 0, 0, 0, 0 };
    (void)arg;
    g_conn = dbus_bus_get(BUS_SYSTEM, 0);
    if (!g_conn) {
        printf("NAC_SYSTEMD_SHIM state=no_bus\n");
        return 0;
    }
    {
        int rc = dbus_bus_request_name(g_conn, "org.freedesktop.systemd1", 4, 0);
        printf("NAC_SYSTEMD_SHIM name_rc=%d\n", rc);
        if (rc < 0) return 0;
    }
    if (!dbus_connection_register_object_path(g_conn, "/org/freedesktop/systemd1", &vt, 0)) {
        printf("NAC_SYSTEMD_SHIM register_failed\n");
        return 0;
    }
    printf("NAC_SYSTEMD_SHIM ready\n");
    for (;;) dbus_connection_read_write_dispatch(g_conn, 100);
    return 0;
}

extern int pthread_create(unsigned long *, const void *, void *(*)(void *), void *);

__attribute__((constructor)) static void run(void)
{
    unsigned long tid;
    if (!getenv("NAC_SYSTEMD_SHIM")) return;
    printf("NAC_SYSTEMD_SHIM starting\n");
    pthread_create(&tid, 0, shim_thread, 0);
}
