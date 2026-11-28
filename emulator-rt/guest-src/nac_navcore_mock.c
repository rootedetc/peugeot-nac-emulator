/* nac_navcore_mock.c - data-only provider for org.genivi.navigationcore.*
 *
 * Why this exists: on the car, GenKit (unit genkit.service, /usr/bin/GenKit)
 * owns every org.genivi.navigationcore.* name.  In the emulator lane GenKit is
 * started by the W4 hook but never reaches the point where it requests the
 * names (notes/re/navigationcore-interfaces.md, B3), so NavigationApp aborts
 * with "org.genivi.navigationcore.MapMatchedPosition not provided" before the
 * nav screen is registered.  This provider owns the *same* names and exports
 * the *same* object paths with an empty/position-only method table, so the
 * shipped client's startup check passes.
 *
 * It provides DATA ONLY: no pixels, no map tiles, no GUIDANCE.  Every call it
 * receives is logged as NAC_NAVCORE_CALL so the runtime lane can see which
 * members NavigationApp actually invokes and extend the table with the exact
 * signatures observed (the shipped binaries are stripped; only name ownership
 * and the GENIVI v3 Session/MapMatchedPosition members below are known).
 *
 * Opt-in: NAC_NAVCORE_MOCK=1.  Run as a background guest process:
 *   NAC_NAVCORE_MOCK=1 LD_PRELOAD=/tmp/nac/libNacNavcoreMock.so /bin/busybox true &
 * or source emulator-rt/guest/services.d/41-navcore-mock.sh.
 *
 * Built -nostdlib against the guest libdbus-1.so.3/libc (glibc 2.18 ABI), the
 * same pattern as libNacMockVehicle.so / libNacRadioMock.so.  Never patched
 * into a shipped binary, never draws.
 */
extern int fprintf(void *, const char *, ...);
extern int printf(const char *, ...);
extern char *getenv(const char *);
extern int strcmp(const char *, const char *);
extern void _exit(int) __attribute__((noreturn));

typedef void *pointer;
typedef unsigned int u32;
typedef int i32;
typedef unsigned char u8;
typedef struct _IO_FILE FILE;
extern FILE *stderr;

extern pointer dbus_bus_get(int, pointer);
extern int dbus_bus_request_name(pointer, const char *, unsigned int, pointer);
extern int dbus_error_init(pointer);
extern int dbus_error_is_set(pointer);
extern void dbus_error_free(pointer);
extern int dbus_connection_read_write(pointer, int);
extern pointer dbus_connection_pop_message(pointer);
extern int dbus_connection_send(pointer, pointer, u32 *);
extern void dbus_connection_flush(pointer);
extern void dbus_message_unref(pointer);
extern pointer dbus_message_new_method_return(pointer);
extern pointer dbus_message_new_error(pointer, const char *, const char *);
extern int dbus_message_get_type(pointer);
extern const char *dbus_message_get_member(pointer);
extern const char *dbus_message_get_interface(pointer);
extern const char *dbus_message_get_path(pointer);
extern const char *dbus_message_get_sender(pointer);
extern int dbus_message_is_method_call(pointer, const char *, const char *);
extern int dbus_message_iter_init(pointer, void *);
extern int dbus_message_iter_get_arg_type(void *);
extern void dbus_message_iter_get_basic(void *, void *);
extern int dbus_message_iter_init_append(pointer, void *);
extern int dbus_message_iter_append_basic(void *, int, const void *);
extern int dbus_message_iter_open_container(void *, int, const char *, void *);
extern int dbus_message_iter_close_container(void *, void *);

#define BUS_SYSTEM 1
#define DBUS_TYPE_STRING 's'
#define DBUS_TYPE_UINT32 'u'
#define DBUS_TYPE_INT32 'i'
#define DBUS_TYPE_DOUBLE 'd'
#define DBUS_TYPE_VARIANT 'v'
#define DBUS_TYPE_ARRAY 'a'
#define MESSAGE_TYPE_METHOD_CALL 1

typedef union { void *align; unsigned long long a64; char bytes[160]; } Iter;

/* Interface table: name == object path suffix, one object per interface.
 * Names/paths verified in notes/re/navigationcore-interfaces.md (GenKit
 * strings) and pinned by tools/navcore_mock_spec.py. */
struct nav_iface {
    const char *name;   /* well-known bus name == interface name          */
    const char *path;   /* /org/genivi/navigationcore/<leaf>              */
    const char *xml;    /* introspection data                             */
};

static const char XML_SESSION[] =
    "<!DOCTYPE node PUBLIC \"-//freedesktop//DTD D-BUS Object Introspection 1.0//EN\""
    " \"http://www.freedesktop.org/standards/dbus/1.0/introspect.dtd\">"
    "<node><interface name=\"org.genivi.navigationcore.Session\">"
    "<method name=\"createSession\"><arg type=\"u\" direction=\"out\"/></method>"
    "<method name=\"destroySession\"><arg type=\"u\" direction=\"in\"/></method>"
    "<signal name=\"sessionDeleted\"><arg type=\"u\"/></signal>"
    "</interface></node>";

static const char XML_POSITION[] =
    "<!DOCTYPE node PUBLIC \"-//freedesktop//DTD D-BUS Object Introspection 1.0//EN\""
    " \"http://www.freedesktop.org/standards/dbus/1.0/introspect.dtd\">"
    "<node><interface name=\"org.genivi.navigationcore.MapMatchedPosition\">"
    "<method name=\"getPosition\"><arg type=\"u\" direction=\"in\"/>"
    "<arg type=\"i\" direction=\"out\"/><arg type=\"u\" direction=\"out\"/>"
    "<arg type=\"d\" direction=\"out\"/><arg type=\"d\" direction=\"out\"/>"
    "<arg type=\"d\" direction=\"out\"/><arg type=\"d\" direction=\"out\"/>"
    "<arg type=\"d\" direction=\"out\"/></method>"
    "</interface></node>";

static const char XML_GENERIC[] =
    "<!DOCTYPE node PUBLIC \"-//freedesktop//DTD D-BUS Object Introspection 1.0//EN\""
    " \"http://www.freedesktop.org/standards/dbus/1.0/introspect.dtd\">"
    "<node><interface name=\"%s\"/></node>";

static char xml_guidance[512];
static char xml_config[512];
static char xml_routing[512];
static char xml_input[512];

static struct nav_iface g_ifaces[6];

static pointer g_conn;
static u32 g_next_session = 1;
static int g_trace;

static void send_msg(pointer msg)
{
    if (!msg) return;
    dbus_connection_send(g_conn, msg, 0);
    dbus_connection_flush(g_conn);
    dbus_message_unref(msg);
}

static void reply_empty(pointer call)
{
    send_msg(dbus_message_new_method_return(call));
}

/* Empty a{qv}: the shipped CNavigationCoreSessionWrapper::GetAllSessions()
 * (and Routing GetAllRoutes) return TSessionsList, i.e. a D-Bus map<uint16,
 * variant>.  An empty method return makes the shipped client throw
 * InvalidSignature ("expected a{qv}"); an empty map is the correct data
 * answer for a lane with no sessions/routes yet. */
static void reply_empty_map(pointer call)
{
    pointer msg = dbus_message_new_method_return(call);
    Iter it, arr;
    if (!msg) return;
    dbus_message_iter_init_append(msg, &it);
    dbus_message_iter_open_container(&it, DBUS_TYPE_ARRAY, "{qv}", &arr);
    dbus_message_iter_close_container(&it, &arr);
    send_msg(msg);
}

/* GPS fixture: a fixed point (default: Peugeot Sochaux plant) so the shipped
 * client has plausible doubles.  Override with NAC_NAVCORE_LAT/LON. */
static double env_double(const char *name, double fallback)
{
    const char *v = getenv(name);
    double out = fallback;
    int neg = 0, seen = 0, scale = 1;
    if (!v || !*v) return fallback;
    out = 0;
    if (*v == '-') { neg = 1; ++v; }
    while (*v >= '0' && *v <= '9') { out = out * 10 + (*v - '0'); ++v; }
    if (*v == '.') {
        ++v;
        while (*v >= '0' && *v <= '9' && scale < 1000000) {
            out = out * 10 + (*v - '0'); scale *= 10; ++v; seen = 1;
        }
    }
    (void)seen;
    out /= scale;
    return neg ? -out : out;
}

static u32 read_u32_arg(pointer call)
{
    Iter it;
    u32 value = 0;
    if (dbus_message_iter_init(call, &it) &&
        dbus_message_iter_get_arg_type(&it) == DBUS_TYPE_UINT32)
        dbus_message_iter_get_basic(&it, &value);
    return value;
}

static void reply_position(pointer call)
{
    pointer msg = dbus_message_new_method_return(call);
    Iter it;
    i32 status = 0;            /* 0 = valid position */
    u32 timestamp = 0;
    double lat = env_double("NAC_NAVCORE_LAT", 47.5126);
    double lon = env_double("NAC_NAVCORE_LON", 6.7986);
    double alt = 320.0, heading = 0.0, speed = 0.0;
    if (!msg) return;
    dbus_message_iter_init_append(msg, &it);
    dbus_message_iter_append_basic(&it, DBUS_TYPE_INT32, &status);
    dbus_message_iter_append_basic(&it, DBUS_TYPE_UINT32, &timestamp);
    dbus_message_iter_append_basic(&it, DBUS_TYPE_DOUBLE, &lat);
    dbus_message_iter_append_basic(&it, DBUS_TYPE_DOUBLE, &lon);
    dbus_message_iter_append_basic(&it, DBUS_TYPE_DOUBLE, &alt);
    dbus_message_iter_append_basic(&it, DBUS_TYPE_DOUBLE, &heading);
    dbus_message_iter_append_basic(&it, DBUS_TYPE_DOUBLE, &speed);
    send_msg(msg);
}

static void handle_call(pointer call)
{
    const char *iface = dbus_message_get_interface(call);
    const char *member = dbus_message_get_member(call);
    const char *sender = dbus_message_get_sender(call);
    if (g_trace)
        fprintf(stderr, "NAC_NAVCORE_CALL iface=%s member=%s sender=%s\n",
                iface ? iface : "-", member ? member : "-",
                sender ? sender : "-");

    if (dbus_message_is_method_call(call, "org.freedesktop.DBus.Introspectable",
                                    "Introspect")) {
        int i;
        for (i = 0; i < 6; ++i) {
            if (g_ifaces[i].path &&
                strcmp(g_ifaces[i].path, dbus_message_get_path(call)) == 0) {
                pointer msg = dbus_message_new_method_return(call);
                Iter it;
                const char *xml = g_ifaces[i].xml;
                if (!msg) return;
                dbus_message_iter_init_append(msg, &it);
                dbus_message_iter_append_basic(&it, DBUS_TYPE_STRING, &xml);
                send_msg(msg);
                return;
            }
        }
        reply_empty(call);
        return;
    }
    if (!iface || !member) { reply_empty(call); return; }

    if (strcmp(iface, "org.genivi.navigationcore.Session") == 0 &&
        (strcmp(member, "createSession") == 0 ||
         strcmp(member, "CreateSession") == 0)) {
        pointer msg = dbus_message_new_method_return(call);
        Iter it;
        u32 handle = g_next_session++;
        if (!msg) return;
        dbus_message_iter_init_append(msg, &it);
        dbus_message_iter_append_basic(&it, DBUS_TYPE_UINT32, &handle);
        send_msg(msg);
        fprintf(stderr, "NAC_NAVCORE_SESSION handle=%u\n", handle);
        return;
    }
    if (strcmp(iface, "org.genivi.navigationcore.Session") == 0 &&
        (strcmp(member, "destroySession") == 0 ||
         strcmp(member, "DeleteSession") == 0)) {
        u32 handle = read_u32_arg(call);
        fprintf(stderr, "NAC_NAVCORE_SESSION_DESTROY handle=%u\n", handle);
        reply_empty(call);
        return;
    }
    /* The shipped plugin wraps the GENIVI v3 members in CamelCase
     * (CNavigationCoreSessionWrapper::sltGetAllSessions() returns TSessionsList
     * = a{qv}); the lowercase names are kept for the documented mock contract. */
    if (strcmp(iface, "org.genivi.navigationcore.Session") == 0 &&
        (strcmp(member, "GetAllSessions") == 0 ||
         strcmp(member, "getAllSessions") == 0)) {
        reply_empty_map(call);
        return;
    }
    if (strcmp(iface, "org.genivi.navigationcore.Routing") == 0 &&
        (strcmp(member, "GetAllRoutes") == 0 ||
         strcmp(member, "getAllRoutes") == 0)) {
        reply_empty_map(call);
        return;
    }
    if (strcmp(iface, "org.genivi.navigationcore.MapMatchedPosition") == 0 &&
        (strcmp(member, "GetAddress") == 0 ||
         strcmp(member, "getAddress") == 0)) {
        /* CNavigationCoreMapMatchedPositionWrapper::sltGetAddress(TUshortList)
         * returns an address map (wire a{qv}); an empty map is the data-only
         * answer while the lane has no geocoded address. */
        reply_empty_map(call);
        return;
    }
    if (strcmp(iface, "org.genivi.navigationcore.MapMatchedPosition") == 0 &&
        (strcmp(member, "getPosition") == 0 ||
         strcmp(member, "getMapMatchedPosition") == 0 ||
         strcmp(member, "GetPosition") == 0 ||
         strcmp(member, "GetMapMatchedPosition") == 0)) {
        reply_position(call);
        return;
    }
    /* Unknown member: empty reply (never an error) so the shipped client keeps
     * its session; the call is logged above for the runtime lane. */
    reply_empty(call);
}

__attribute__((constructor)) static void run(void)
{
    const char *on = getenv("NAC_NAVCORE_MOCK");
    int i;
    static const char *names[6] = {
        "org.genivi.navigationcore.Session",
        "org.genivi.navigationcore.MapMatchedPosition",
        "org.genivi.navigationcore.Guidance",
        "org.genivi.navigationcore.Configuration",
        "org.genivi.navigationcore.Routing",
        "org.genivi.navigationcore.LocationInput"
    };
    if (!on || (on[0] != '1' && on[0] != 'y' && on[0] != 'Y'))
        return;

    g_trace = getenv("NAC_NAVCORE_TRACE") != 0;

    g_ifaces[0].name = names[0]; g_ifaces[0].path = "/org/genivi/navigationcore/Session";
    g_ifaces[0].xml = XML_SESSION;
    g_ifaces[1].name = names[1]; g_ifaces[1].path = "/org/genivi/navigationcore/MapMatchedPosition";
    g_ifaces[1].xml = XML_POSITION;
    /* Remaining interfaces advertise an empty table.  The client checks name
     * ownership first; member calls are answered empty and logged. */
    for (i = 2; i < 6; ++i) {
        char *buf = i == 2 ? xml_guidance : i == 3 ? xml_config
                   : i == 4 ? xml_routing : xml_input;
        g_ifaces[i].name = names[i];
        g_ifaces[i].path = i == 2 ? "/org/genivi/navigationcore/Guidance"
                        : i == 3 ? "/org/genivi/navigationcore/Configuration"
                        : i == 4 ? "/org/genivi/navigationcore/Routing"
                                 : "/org/genivi/navigationcore/LocationInput";
        /* snprintf-style formatting is avoided: build the XML by hand. */
        {
            const char *pre = XML_GENERIC;
            char *o = buf;
            const char *s;
            while (*pre) {
                if (pre[0] == '%' && pre[1] == 's') {
                    for (s = names[i]; *s; ++s) *o++ = *s;
                    pre += 2;
                } else {
                    *o++ = *pre++;
                }
            }
            *o = '\0';
        }
        g_ifaces[i].xml = buf;
    }

    g_conn = dbus_bus_get(BUS_SYSTEM, 0);
    if (!g_conn) {
        fprintf(stderr, "NAC_NAVCORE_MOCK_NO_BUS\n");
        return;
    }
    for (i = 0; i < 6; ++i) {
        int rc;
        char errbuf[128];
        dbus_error_init(errbuf);
        rc = dbus_bus_request_name(g_conn, g_ifaces[i].name, 0, errbuf);
        if (dbus_error_is_set(errbuf)) {
            fprintf(stderr, "NAC_NAVCORE_NAME_FAIL name=%s rc=%d\n",
                    g_ifaces[i].name, rc);
            dbus_error_free(errbuf);
        } else {
            fprintf(stderr, "NAC_NAVCORE_NAME_OWNED name=%s rc=%d\n",
                    g_ifaces[i].name, rc);
        }
    }
    fprintf(stderr, "NAC_NAVCORE_MOCK_READY paths=6 trace=%d\n", g_trace);

    for (;;) {
        pointer msg;
        dbus_connection_read_write(g_conn, 200);
        while ((msg = dbus_connection_pop_message(g_conn)) != 0) {
            if (dbus_message_get_type(msg) == MESSAGE_TYPE_METHOD_CALL)
                handle_call(msg);
            dbus_message_unref(msg);
        }
    }
}
