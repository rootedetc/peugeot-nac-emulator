/* nac_systemd_shim.c - minimal org.freedesktop.systemd1.Manager shim.
 *
 * The firmware's real `systemd --user` segfaults on this 3.10 kernel, so the
 * stock Node Startup Controller's StartUnit calls fail before it can drive NSM
 * to LUC registration (which is what makes the master show apps). This helper
 * owns the systemd1 bus name and answers the handful of Manager methods NSC
 * uses; StartUnit on a `luc@<instance>.service` really executes
 * /lib/systemd/system/cgroups/luc-client.sh <instance> (the stock unit body).
 *
 * Beyond the first version (which answered Manager methods and had NSC stall
 * right after Manager.Subscribe), this one also:
 *   - emits JobRemoved(u id, o job, s unit, s result="done") after StartUnit;
 *   - registers a stable unit object path per unit name and answers
 *     org.freedesktop.DBus.Properties GetAll/Get with LoadState="loaded",
 *     ActiveState="active", SubState="running", UnitFileState="enabled";
 *   - emits org.freedesktop.DBus.Properties.PropertiesChanged on the unit path
 *     after StartUnit (NSC listens for it per its binary strings);
 *   - answers Manager ListUnits/ListUnitFiles (empty lists), GetUnitFileState,
 *     Subscribe/Unsubscribe, Introspectable.Introspect and Peer.Ping;
 *   - v3: after NSC subscribes, synthesises the real-systemd start of the three
 *     startup targets (focussed.target, unfocussed.target, lazy.target) with
 *     JobRemoved + an "active" unit object, which is what the NSC
 *     target_startup_monitor turns into NSM node states
 *     LUC_RUNNING(3)/FULLY_RUNNING(4)/FULLY_OPERATIONAL(5). In the real OS
 *     systemd starts those targets; no real systemd runs in this lane.
 *   - logs every method call (member, path, interface) to stderr.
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
extern unsigned long strlen(const char *);
extern int strncmp(const char *, const char *, unsigned long);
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
extern int dbus_connection_register_fallback(Ptr, const char *, const void *, Ptr);
extern Ptr dbus_message_new_method_return(Ptr);
extern Ptr dbus_message_new_error(Ptr, const char *, const char *);
extern Ptr dbus_message_new_signal(const char *, const char *, const char *);
extern int dbus_message_get_type(Ptr);
extern int dbus_message_iter_init(Ptr, Iter *);
extern int dbus_message_iter_init_append(Ptr, Iter *);
extern int dbus_message_iter_get_arg_type(Iter *);
extern void dbus_message_iter_get_basic(Iter *, void *);
extern int dbus_message_iter_next(Iter *);
extern int dbus_message_iter_append_basic(Iter *, int, const void *);
extern int dbus_message_iter_open_container(Iter *, int, const char *, Iter *);
extern int dbus_message_iter_close_container(Iter *, Iter *);
extern int dbus_connection_send(Ptr, Ptr, U32 *);
extern void dbus_connection_flush(Ptr);
extern void dbus_message_unref(Ptr);
extern const char *dbus_message_get_interface(Ptr);
extern const char *dbus_message_get_member(Ptr);
extern const char *dbus_message_get_path(Ptr);

#define BUS_SYSTEM 1
#define MSG_METHOD_CALL 1
#define TYPE_STRING 's'
#define TYPE_OBJPATH 'o'
#define TYPE_UINT32 'u'
#define TYPE_ARRAY 'a'
#define TYPE_DICT_ENTRY 'e'
#define TYPE_VARIANT 'v'

typedef struct {
    void *unregister_function;
    void *message_function;
    void *pad1, *pad2, *pad3, *pad4;
    void *user_data;
} VTable;

static Ptr g_conn;
static int g_job;
/* v3 target synthesis scheduler: driven from the dispatch loop itself. Do NOT
 * emit D-Bus traffic from a second thread: libdbus in this guest is not thread
 * initialised, and a cross-thread send/flush can abort the whole shim (the v3
 * first attempt died right after its first synthesized JobRemoved and the
 * systemd1 name went unowned). */
static long g_sub_at;
static int g_target_step;
static long g_last_alive;

extern long time(long *);
extern int pthread_create(unsigned long *, const void *, void *(*)(void *), void *);

static const char *g_prop_keys[] = {
    "LoadState", "ActiveState", "SubState", "UnitFileState",
};
static const char *g_prop_vals[] = {
    "loaded", "active", "running", "enabled",
};
static const char *g_mgr_keys[] = { "Version", "SystemState" };
static const char *g_mgr_vals[] = { "243", "running" };

static const char INTROSPECTION_XML[] =
    "<!DOCTYPE node PUBLIC \"-//freedesktop//DTD D-BUS Object Introspection 1.0//EN\"\n"
    "\"http://www.freedesktop.org/standards/dbus/1.0/introspect.dtd\">\n"
    "<node>\n"
    "  <interface name=\"org.freedesktop.DBus.Introspectable\">\n"
    "    <method name=\"Introspect\">\n"
    "      <arg name=\"data\" direction=\"out\" type=\"s\"/>\n"
    "    </method>\n"
    "  </interface>\n"
    "  <interface name=\"org.freedesktop.DBus.Peer\">\n"
    "    <method name=\"Ping\"/>\n"
    "  </interface>\n"
    "  <interface name=\"org.freedesktop.DBus.Properties\">\n"
    "    <method name=\"Get\"><arg direction=\"out\" type=\"v\"/></method>\n"
    "    <method name=\"GetAll\"><arg direction=\"out\" type=\"a{sv}\"/></method>\n"
    "  </interface>\n"
    "  <interface name=\"org.freedesktop.systemd1.Manager\">\n"
    "    <method name=\"Subscribe\"/>\n"
    "    <method name=\"Unsubscribe\"/>\n"
    "    <method name=\"GetUnit\"><arg direction=\"out\" type=\"o\"/></method>\n"
    "    <method name=\"LoadUnit\"><arg direction=\"out\" type=\"o\"/></method>\n"
    "    <method name=\"StartUnit\"><arg direction=\"out\" type=\"o\"/></method>\n"
    "    <method name=\"StopUnit\"><arg direction=\"out\" type=\"o\"/></method>\n"
    "    <method name=\"RestartUnit\"><arg direction=\"out\" type=\"o\"/></method>\n"
    "    <method name=\"GetUnitFileState\"><arg direction=\"out\" type=\"s\"/></method>\n"
    "    <signal name=\"JobRemoved\">\n"
    "      <arg type=\"u\"/><arg type=\"o\"/><arg type=\"s\"/><arg type=\"s\"/>\n"
    "    </signal>\n"
    "  </interface>\n"
    "  <node name=\"job\"/>\n"
    "  <node name=\"unit\"/>\n"
    "</node>\n";

static int reply_empty(Ptr msg)
{
    Ptr r = dbus_message_new_method_return(msg);
    if (!r) return 0;
    dbus_connection_send(g_conn, r, 0);
    dbus_connection_flush(g_conn);
    dbus_message_unref(r);
    return 1;
}

static int reply_error(Ptr msg, const char *name, const char *text)
{
    Ptr r = dbus_message_new_error(msg, name, text);
    if (!r) return 0;
    dbus_connection_send(g_conn, r, 0);
    dbus_connection_flush(g_conn);
    dbus_message_unref(r);
    return 1;
}

static int reply_basic(Ptr msg, int type, const char *value)
{
    Ptr r = dbus_message_new_method_return(msg);
    Iter it;
    if (!r) return 0;
    if (!dbus_message_iter_init_append(r, &it)) return 0;
    dbus_message_iter_append_basic(&it, type, &value);
    dbus_connection_send(g_conn, r, 0);
    dbus_connection_flush(g_conn);
    dbus_message_unref(r);
    return 1;
}

static int reply_get(Ptr msg, const char *value)
{
    Ptr r = dbus_message_new_method_return(msg);
    Iter it, var;
    if (!r) return 0;
    if (!dbus_message_iter_init_append(r, &it)) return 0;
    dbus_message_iter_open_container(&it, TYPE_VARIANT, "s", &var);
    dbus_message_iter_append_basic(&var, TYPE_STRING, &value);
    dbus_message_iter_close_container(&it, &var);
    dbus_connection_send(g_conn, r, 0);
    dbus_connection_flush(g_conn);
    dbus_message_unref(r);
    return 1;
}

/* Append a{sv} from a flat string table into the given container. NSC expects
 * at least LoadState/ActiveState/SubState (unit objects) and these are all
 * plain string properties in this shim. */
static void append_dict(Iter *parent, const char **keys, const char **vals, int n)
{
    Iter array;
    int i;
    if (!dbus_message_iter_open_container(parent, TYPE_ARRAY, "{sv}", &array))
        return;
    for (i = 0; i < n; ++i) {
        Iter entry, var;
        dbus_message_iter_open_container(&array, TYPE_DICT_ENTRY, 0, &entry);
        dbus_message_iter_append_basic(&entry, TYPE_STRING, &keys[i]);
        dbus_message_iter_open_container(&entry, TYPE_VARIANT, "s", &var);
        dbus_message_iter_append_basic(&var, TYPE_STRING, &vals[i]);
        dbus_message_iter_close_container(&entry, &var);
        dbus_message_iter_close_container(&array, &entry);
    }
    dbus_message_iter_close_container(parent, &array);
}

static int prop_count(void)
{
    return (int)(sizeof(g_prop_keys) / sizeof(g_prop_keys[0]));
}

static int reply_get_all(Ptr msg, int unit_object)
{
    Ptr r = dbus_message_new_method_return(msg);
    Iter it;
    if (!r) return 0;
    if (!dbus_message_iter_init_append(r, &it)) return 0;
    if (unit_object)
        append_dict(&it, g_prop_keys, g_prop_vals, prop_count());
    else
        append_dict(&it, g_mgr_keys, g_mgr_vals, 2);
    dbus_connection_send(g_conn, r, 0);
    dbus_connection_flush(g_conn);
    dbus_message_unref(r);
    return 1;
}

static int reply_introspect(Ptr msg)
{
    Ptr r = dbus_message_new_method_return(msg);
    Iter it;
    const char *xml = INTROSPECTION_XML;
    if (!r) return 0;
    if (!dbus_message_iter_init_append(r, &it)) return 0;
    dbus_message_iter_append_basic(&it, TYPE_STRING, &xml);
    dbus_connection_send(g_conn, r, 0);
    dbus_connection_flush(g_conn);
    dbus_message_unref(r);
    return 1;
}

static int reply_list_units(Ptr msg)
{
    /* Signature a(ssssssouso): an empty unit list is valid. */
    Ptr r = dbus_message_new_method_return(msg);
    Iter it, array;
    if (!r) return 0;
    if (!dbus_message_iter_init_append(r, &it)) return 0;
    dbus_message_iter_open_container(&it, TYPE_ARRAY, "(ssssssouso)", &array);
    dbus_message_iter_close_container(&it, &array);
    dbus_connection_send(g_conn, r, 0);
    dbus_connection_flush(g_conn);
    dbus_message_unref(r);
    return 1;
}

/* Generic empty array reply with an explicit element signature: the caller
 * must match the method's declared out signature or QtDBus reports a reply
 * signature mismatch (ListJobs is a(usssoo), ListUnits a(ssssssouso)). */
static int reply_empty_array_sig(Ptr msg, const char *contained)
{
    Ptr r = dbus_message_new_method_return(msg);
    Iter it, array;
    if (!r) return 0;
    if (!dbus_message_iter_init_append(r, &it)) { dbus_message_unref(r); return 0; }
    if (!dbus_message_iter_open_container(&it, TYPE_ARRAY, contained, &array)) {
        dbus_message_unref(r); return 0;
    }
    dbus_message_iter_close_container(&it, &array);
    dbus_connection_send(g_conn, r, 0);
    dbus_connection_flush(g_conn);
    dbus_message_unref(r);
    return 1;
}

static int reply_list_unit_files(Ptr msg)
{
    /* Signature a(ss): an empty list is valid. */
    Ptr r = dbus_message_new_method_return(msg);
    Iter it, array;
    if (!r) return 0;
    if (!dbus_message_iter_init_append(r, &it)) return 0;
    dbus_message_iter_open_container(&it, TYPE_ARRAY, "(ss)", &array);
    dbus_message_iter_close_container(&it, &array);
    dbus_connection_send(g_conn, r, 0);
    dbus_connection_flush(g_conn);
    dbus_message_unref(r);
    return 1;
}

/* Stable per-unit object path. D-Bus object path elements may contain ONLY
 * [A-Za-z0-9_] - a unit name like "focussed.target" must NOT be copied
 * verbatim: the bus daemon treats a message with an invalid object path as a
 * protocol violation and disconnects the sender (the v3 shim died and lost
 * the systemd1 name right after emitting its first unit signal). Escape every
 * other byte systemd-style as _xx hex; the escaping is injective and the NSC
 * only ever uses the path we returned. */
static void unit_path(const char *unit, char *out, unsigned long n)
{
    static const char hexd[] = "0123456789abcdef";
    unsigned long o;
    const char *p;
    snprintf(out, n, "/org/freedesktop/systemd1/unit/");
    o = strlen(out);
    for (p = unit; *p && o + 4 < n; ++p) {
        unsigned char c = (unsigned char)*p;
        if ((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') ||
            (c >= '0' && c <= '9') || c == '_') {
            out[o++] = (char)c;
        } else {
            out[o++] = '_';
            out[o++] = hexd[(c >> 4) & 0xf];
            out[o++] = hexd[c & 0xf];
        }
    }
    out[o] = 0;
}

static void emit_job_removed(const char *unit, const char *jobpath)
{
    Ptr sig = dbus_message_new_signal("/org/freedesktop/systemd1",
                                     "org.freedesktop.systemd1.Manager",
                                     "JobRemoved");
    Iter it;
    const char *result = "done";
    if (!sig) return;
    if (dbus_message_iter_init_append(sig, &it)) {
        U32 id = (U32)g_job;
        dbus_message_iter_append_basic(&it, TYPE_UINT32, &id);
        dbus_message_iter_append_basic(&it, TYPE_OBJPATH, &jobpath);
        dbus_message_iter_append_basic(&it, TYPE_STRING, &unit);
        dbus_message_iter_append_basic(&it, TYPE_STRING, &result);
        dbus_connection_send(g_conn, sig, 0);
        dbus_connection_flush(g_conn);
        printf("NAC_SYSTEMD_SHIM signal JobRemoved id=%u unit=%s result=done\n",
               id, unit ? unit : "?");
    }
    dbus_message_unref(sig);
}

static void emit_properties_changed(const char *opath)
{
    Ptr sig = dbus_message_new_signal(opath, "org.freedesktop.DBus.Properties",
                                      "PropertiesChanged");
    Iter it, inval;
    const char *iface = "org.freedesktop.systemd1.Unit";
    if (!sig) return;
    if (dbus_message_iter_init_append(sig, &it)) {
        dbus_message_iter_append_basic(&it, TYPE_STRING, &iface);
        append_dict(&it, g_prop_keys, g_prop_vals, prop_count());
        dbus_message_iter_open_container(&it, TYPE_ARRAY, "s", &inval);
        dbus_message_iter_close_container(&it, &inval);
        dbus_connection_send(g_conn, sig, 0);
        dbus_connection_flush(g_conn);
        printf("NAC_SYSTEMD_SHIM signal PropertiesChanged path=%s\n", opath);
    }
    dbus_message_unref(sig);
}

/* v3: synthesise the real-systemd target startup. The NSC's
 * target_startup_monitor maps a JobRemoved for these units to an NSM node
 * state; the real systemd starts them (and emits JobRemoved) at boot, our
 * shim replaces systemd, so it must emit the same signals after the NSC has
 * subscribed (before that the proxy has no match rule and would miss them). */
static void emit_target_started(const char *unit)
{
    char upath[128];
    char jobpath[128];
    ++g_job;
    snprintf(jobpath, sizeof(jobpath), "/org/freedesktop/systemd1/job/%d", g_job);
    unit_path(unit, upath, sizeof(upath));
    printf("NAC_SYSTEMD_SHIM target_start unit=%s job=%s path=%s\n",
           unit, jobpath, upath);
    emit_properties_changed(upath);
    emit_job_removed(unit, jobpath);
}

/* Called from the dispatch loop, never from a worker thread. Emits each
 * target three times (2 s apart, 9 events over 18 s): GDBus installs its match
 * rule asynchronously when the NSC's manager proxy is created, and duplicates
 * are harmless (JobRemoved -> GetUnit -> SetNodeState is idempotent). */
static void target_synth_poll(void)
{
    static const char *targets[3] = {
        "focussed.target", "unfocussed.target", "lazy.target",
    };
    long now;
    if (!g_sub_at) return;
    now = time(0);
    if (now - g_sub_at < 2 * (g_target_step + 1)) return;
    if (g_target_step >= 9) {
        g_sub_at = 0;
        printf("NAC_SYSTEMD_SHIM target_synth_done\n");
        return;
    }
    emit_target_started(targets[g_target_step % 3]);
    ++g_target_step;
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
        /* Detach: StartUnit must answer immediately, not block the bus loop. */
        snprintf(cmd, sizeof(cmd),
                 "/bin/sh -c '/lib/systemd/system/cgroups/luc-client.sh %s >/tmp/nac-luc-client-%s.log 2>&1 &'", inst, inst);
        system(cmd);
        return;
    }
    if (strstr(unit, "luc-manager.service")) {
        printf("NAC_SYSTEMD_SHIM start luc-manager\n");
        system("/bin/sh -c '/lib/systemd/system/cgroups/luc-manager.sh >/tmp/nac-luc-manager-shim.log 2>&1 &'");
        return;
    }
    printf("NAC_SYSTEMD_SHIM start unit=%s (no local body)\n", unit);
}

static int is_unit_object(const char *path)
{
    return path && !strncmp(path, "/org/freedesktop/systemd1/unit/", 31) && path[31];
}

static void read_first_string(Ptr msg, const char **out)
{
    Iter it;
    *out = 0;
    if (dbus_message_iter_init(msg, &it) &&
        dbus_message_iter_get_arg_type(&it) == TYPE_STRING)
        dbus_message_iter_get_basic(&it, out);
}

static int on_message(Ptr conn, Ptr msg, Ptr user_data)
{
    const char *iface = dbus_message_get_interface(msg);
    const char *member = dbus_message_get_member(msg);
    const char *path = dbus_message_get_path(msg);
    char objs[128];
    (void)conn; (void)user_data;
    if (!member) return 0;
    if (dbus_message_get_type(msg) != MSG_METHOD_CALL) return 0;
    if (!iface) iface = "";
    printf("NAC_SYSTEMD_SHIM msg iface=%s member=%s path=%s\n",
           iface, member, path ? path : "?");

    if (strstr(iface, "systemd1.Manager")) {
        if (!strcmp(member, "StartUnit") || !strcmp(member, "StartUnitReplace") ||
            !strcmp(member, "StopUnit") || !strcmp(member, "RestartUnit") ||
            !strcmp(member, "TryRestartUnit") || !strcmp(member, "ReloadUnit") ||
            !strcmp(member, "ReloadOrRestartUnit")) {
            const char *unit = 0;
            read_first_string(msg, &unit);
            printf("NAC_SYSTEMD_SHIM %s unit=%s\n", member, unit ? unit : "?");
            if (!strcmp(member, "StartUnit") || !strcmp(member, "StartUnitReplace") ||
                !strcmp(member, "RestartUnit") || !strcmp(member, "ReloadOrRestartUnit"))
                run_unit(unit);
            ++g_job;
            snprintf(objs, sizeof(objs), "/org/freedesktop/systemd1/job/%d", g_job);
            reply_basic(msg, TYPE_OBJPATH, objs);
            if (unit)
                emit_job_removed(unit, objs);
            if (unit) {
                char upath[128];
                unit_path(unit, upath, sizeof(upath));
                emit_properties_changed(upath);
            }
            return 1;
        }
        if (!strcmp(member, "GetUnit") || !strcmp(member, "LoadUnit")) {
            const char *unit = 0;
            read_first_string(msg, &unit);
            printf("NAC_SYSTEMD_SHIM lookup unit=%s\n", unit ? unit : "?");
            if (!unit) unit = "unit";
            unit_path(unit, objs, sizeof(objs));
            reply_basic(msg, TYPE_OBJPATH, objs);
            return 1;
        }
        if (!strcmp(member, "GetUnitByPID")) {
            reply_basic(msg, TYPE_OBJPATH, "/org/freedesktop/systemd1/unit/shim");
            return 1;
        }
        if (!strcmp(member, "GetUnitFileState")) {
            reply_basic(msg, TYPE_STRING, "enabled");
            return 1;
        }
        if (!strcmp(member, "ListUnits") || !strcmp(member, "ListUnitsByNames") ||
            !strcmp(member, "ListUnitsByPatterns") || !strcmp(member, "ListJobs")) {
            printf("NAC_SYSTEMD_SHIM empty list member=%s\n", member);
            if (!strcmp(member, "ListJobs"))
                reply_empty_array_sig(msg, "usssoo");
            else
                reply_list_units(msg);
            return 1;
        }
        if (!strcmp(member, "ListUnitFiles") || !strcmp(member, "ListUnitFilesByPatterns")) {
            reply_list_unit_files(msg);
            return 1;
        }
        if (!strcmp(member, "Subscribe") || !strcmp(member, "Unsubscribe") ||
            !strcmp(member, "ClearJobs") || !strcmp(member, "Reload") ||
            !strcmp(member, "Reexecute") || !strcmp(member, "EnableUnitFiles") ||
            !strcmp(member, "DisableUnitFiles") || !strcmp(member, "ResetFailed")) {
            printf("NAC_SYSTEMD_SHIM ok member=%s\n", member);
            if (!strcmp(member, "Subscribe")) {
                /* Re-arm on every Subscribe: a restarted NSC (LUC seed
                 * cycle) creates fresh manager proxies and must see the
                 * target startup again so its monitor can raise the NSM
                 * node state after the restart. */
                g_sub_at = time(0);
                g_target_step = 0;
                printf("NAC_SYSTEMD_SHIM target_synth_scheduled uptime=%ld\n",
                       g_sub_at);
            }
            if (!strcmp(member, "EnableUnitFiles") || !strcmp(member, "DisableUnitFiles"))
                reply_list_unit_files(msg);
            else
                reply_empty(msg);
            return 1;
        }
        printf("NAC_SYSTEMD_SHIM unhandled Manager member=%s\n", member);
        reply_empty(msg);
        return 1;
    }

    if (strstr(iface, "org.freedesktop.DBus.Properties")) {
        int unit_obj = is_unit_object(path);
        printf("NAC_SYSTEMD_SHIM props member=%s path=%s unit_object=%d\n",
               member, path ? path : "?", unit_obj);
        if (!strcmp(member, "GetAll")) {
            reply_get_all(msg, unit_obj);
        } else if (!strcmp(member, "Get")) {
            const char *prop = 0;
            Iter it;
            if (dbus_message_iter_init(msg, &it)) {
                if (dbus_message_iter_next(&it) &&
                    dbus_message_iter_get_arg_type(&it) == TYPE_STRING)
                    dbus_message_iter_get_basic(&it, &prop);
            }
            printf("NAC_SYSTEMD_SHIM get prop=%s\n", prop ? prop : "?");
            if (prop) {
                int i, n = prop_count();
                for (i = 0; i < n; ++i)
                    if (!strcmp(prop, g_prop_keys[i])) {
                        reply_get(msg, g_prop_vals[i]);
                        return 1;
                    }
            }
            reply_error(msg, "org.freedesktop.DBus.Error.InvalidArgs",
                        "No such property");
        } else {
            reply_empty(msg);
        }
        return 1;
    }

    if (strstr(iface, "org.freedesktop.DBus.Introspectable")) {
        reply_introspect(msg);
        return 1;
    }
    if (strstr(iface, "org.freedesktop.DBus.Peer")) {
        reply_empty(msg);
        return 1;
    }

    printf("NAC_SYSTEMD_SHIM unhandled iface=%s member=%s path=%s\n",
           iface, member, path ? path : "?");
    return 0;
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
    /* Exact handler for the Manager path; fallback (subtree) for unit/job
     * object paths. The fallback must live on a *parent* path: libdbus
     * rejects a second registration on an already-handled node, and a name
     * owner without a dispatch loop stalls every systemd1 caller. */
    if (!dbus_connection_register_object_path(g_conn, "/org/freedesktop/systemd1", &vt, 0)) {
        printf("NAC_SYSTEMD_SHIM register_manager_failed\n");
        return 0;
    }
    if (!dbus_connection_register_fallback(g_conn, "/org/freedesktop", &vt, 0)) {
        /* Unit/job paths would go unanswered; the Manager handler above is
         * still functional, so keep dispatching either way. */
        printf("NAC_SYSTEMD_SHIM register_fallback_failed (continuing)\n");
    }
    printf("NAC_SYSTEMD_SHIM ready\n");
    /* Yield every pass: a dispatch call that returns immediately (queue
     * misbehaviour under heavy guest load) must not spin-park a vCPU and
     * trigger kernel RCU stalls (seen as rcu_preempt stalls on SMP=4 boots).
     * Keepalive every ~30 s proves whether the shim process stays alive.
     */
    for (;;) {
        long now;
        dbus_connection_read_write_dispatch(g_conn, 100);
        target_synth_poll();
        now = time(0);
        if (now != g_last_alive && now % 30 == 0) {
            g_last_alive = now;
            printf("NAC_SYSTEMD_SHIM alive t=%ld\n", now);
        }
        usleep(20000);
    }
    return 0;
}

__attribute__((constructor)) static void run(void)
{
    unsigned long tid;
    if (!getenv("NAC_SYSTEMD_SHIM")) return;
    printf("NAC_SYSTEMD_SHIM starting\n");
    pthread_create(&tid, 0, shim_thread, 0);
}
