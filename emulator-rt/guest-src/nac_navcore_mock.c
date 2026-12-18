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
 * It also owns the map-update service name com.tomtom.mapupdate.MapUpdate at
 * /com/tomtom/mapupdate (notes/re/nav-mapstatus-crash-2026-12-12.md): on the
 * car GenKit owns it; in the emulator lane GenKit never requests its names, so
 * the shipped QtSF client's IMapUpdateMapUpdate interface stays null and
 * CMapUpdateController::requestMapVisibilityStatus dereferences it (+0xc8) and
 * SIGSEGVs.  RequestMapVisibilityStatus replies with a bool (the value fed to
 * sltMapVisibilityStatus(bool)); every other member is answered empty and
 * logged as NAC_MAPUPDATE_CALL so the table can be extended from what
 * NavigationApp actually sends.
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
extern pointer dbus_message_new_signal(const char *, const char *, const char *);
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
#define DBUS_TYPE_BOOLEAN 'b'
#define MESSAGE_TYPE_METHOD_CALL 1

/* Map-update service (notes/re/nav-mapstatus-crash-2026-12-12.md §4):
 * bus name / object path / QtSF interface shipped in
 * MapUpdateService.xml + QtServiceFramework_5.5_system.db. */
#define MAPUPDATE_NAME "com.tomtom.mapupdate.MapUpdate"
#define MAPUPDATE_PATH "/com/tomtom/mapupdate"
#define MAPUPDATE_IFACE "com.tomtom.mapupdate.MapUpdate"
/* The QtSF-registered interface (com.genivi.afw.MapUpdate.MapUpdate); some
 * call sites address the proxy by that name instead of the bus name. */
#define MAPUPDATE_GENIVI_IFACE "com.genivi.afw.MapUpdate.MapUpdate"

typedef union { void *align; unsigned long long a64; char bytes[160]; } Iter;

/* Interface table: name == object path suffix for the GENIVI v3 services
 * (QSF convention); the map-update service breaks the convention deliberately
 * (shipped path is /com/tomtom/mapupdate, see
 * notes/re/nav-mapstatus-crash-2026-12-12.md). */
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

/* Map-update object introspection (notes/re/nav-mapstatus-crash-2026-12-12.md
 * section 4): the shipped QtSF registration exposes the interface
 * com.genivi.afw.MapUpdate.MapUpdate v1.1 over the D-Bus name
 * com.tomtom.mapupdate.MapUpdate.  Both names are advertised so either client
 * spelling introspects cleanly; RequestMapVisibilityStatus is the member the
 * crashing CMapUpdateController calls (reply feeds
 * CMapUpdateController::sltMapVisibilityStatus(bool)).  The sibling members
 * the controller calls elsewhere are advertised and answered empty. */
static const char XML_MAPUPDATE[] =
    "<!DOCTYPE node PUBLIC \"-//freedesktop//DTD D-BUS Object Introspection 1.0//EN\""
    " \"http://www.freedesktop.org/standards/dbus/1.0/introspect.dtd\">"
    "<node>"
    "<interface name=\"com.genivi.afw.MapUpdate.MapUpdate\">"
    "<method name=\"RequestMapVisibilityStatus\"><arg type=\"b\" direction=\"out\"/></method>"
    "<method name=\"RequestUpdatesList\"/>"
    "<method name=\"GetAvailableUpdates\"/>"
    "<method name=\"RequestRegionSelectionStatus\"/>"
    "<signal name=\"RegionSelectionStatus\"><arg type=\"b\"/></signal>"
    "<method name=\"RequestRegionSelectionDetails\"/>"
    "<method name=\"Install\"/>"
    "</interface>"
    "<interface name=\"com.tomtom.mapupdate.MapUpdate\">"
    "<method name=\"RequestMapVisibilityStatus\"><arg type=\"b\" direction=\"out\"/></method>"
    "<method name=\"RequestUpdatesList\"/>"
    "<method name=\"GetAvailableUpdates\"/>"
    "<method name=\"RequestRegionSelectionStatus\"/>"
    "<signal name=\"RegionSelectionStatus\"><arg type=\"b\"/></signal>"
    "<method name=\"RequestRegionSelectionDetails\"/>"
    "<method name=\"Install\"/>"
    "</interface>"
    "</node>";

static char xml_guidance[512];
static char xml_config[512];
static char xml_routing[512];
static char xml_input[512];

static struct nav_iface g_ifaces[7];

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

/* Map visibility fixture: RequestMapVisibilityStatus feeds the shipped
 * CMapUpdateController::sltMapVisibilityStatus(bool) slot, so the reply is a
 * single bool.  Default 1 (visible); override with NAC_MAPUPDATE_VISIBLE=0. */
static int mapupdate_visible(void)
{
    const char *v = getenv("NAC_MAPUPDATE_VISIBLE");
    return (v && v[0] == '0') ? 0 : 1;
}

static void reply_bool(pointer call, int value)
{
    pointer msg = dbus_message_new_method_return(call);
    Iter it;
    u32 b = value ? 1 : 0;
    if (!msg) return;
    dbus_message_iter_init_append(msg, &it);
    dbus_message_iter_append_basic(&it, DBUS_TYPE_BOOLEAN, &b);
    send_msg(msg);
}

/* The shipped watcher uses QDBusPendingReply<> and RegionSelectionStatus(bool).
 * A read-only dataset has no interactive update selection in progress.
 * Unknown mount state is not evidence for either signal value. */
extern FILE *fopen(const char *, const char *);
extern int fclose(FILE *);
extern int fgetc(FILE *);
extern char *fgets(char *, int, FILE *);
extern int sscanf(const char *, const char *, ...);

static int readonly_owner_map(const char *mounts, const char *root)
{
    FILE *fp = fopen(mounts, "r");
    char line[1024], path[256], mode[4];
    int ro = 0;
    if (!fp) return 0;
    while (fgets(line, sizeof line, fp)) {
        if (sscanf(line, "%*s %255s %*s %3[^, ]", path, mode) == 2 &&
            strcmp(path, "/media/nav/map") == 0)
            ro = strcmp(mode, "ro") == 0;
    }
    fclose(fp);
    if (!ro || !(fp = fopen(root, "rb"))) return 0;
    int present = fgetc(fp) >= 0;
    fclose(fp);
    return present;
}

static void region_selection_status(const char *iface)
{
    int ready = readonly_owner_map("/proc/mounts", "/media/nav/map/ROOT.NDS");
    fprintf(stderr, "NAC_MAPUPDATE_REGION readonly_root=%d\n", ready);
    if (!ready) return;
    pointer msg = dbus_message_new_signal(MAPUPDATE_PATH, iface, "RegionSelectionStatus");
    Iter it;
    u32 active = 0;
    if (!msg) return;
    dbus_message_iter_init_append(msg, &it);
    if (dbus_message_iter_append_basic(&it, DBUS_TYPE_BOOLEAN, &active))
        send_msg(msg);
    else
        dbus_message_unref(msg);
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
        for (i = 0; i < 7; ++i) {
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

    /* Map-update service (notes/re/nav-mapstatus-crash-2026-12-12.md): the
     * crashing CMapUpdateController::requestMapVisibilityStatus calls
     * RequestMapVisibilityStatus through the null IMapUpdateMapUpdate proxy;
     * with the name owned the call lands here and feeds
     * sltMapVisibilityStatus(bool).  Both interface spellings are matched
     * (bus name and QtSF-registered GENIVI name). */
    if (strcmp(iface, MAPUPDATE_IFACE) == 0 ||
        strcmp(iface, MAPUPDATE_GENIVI_IFACE) == 0) {
        if (g_trace)
            fprintf(stderr, "NAC_MAPUPDATE_CALL iface=%s member=%s sender=%s\n",
                    iface, member, sender ? sender : "-");
        if (strcmp(member, "RequestMapVisibilityStatus") == 0) {
            int vis = mapupdate_visible();
            reply_bool(call, vis);
            fprintf(stderr, "NAC_MAPUPDATE_VISIBILITY visible=%d\n", vis);
            return;
        }
        if (strcmp(member, "RequestRegionSelectionStatus") == 0) {
            reply_empty(call);
            region_selection_status(iface);
            return;
        }
        /* Siblings the controller calls elsewhere (RequestUpdatesList /
         * GetAvailableUpdates /
         * RequestRegionSelectionDetails / Install) and anything else: empty
         * reply (never an error), logged above for the runtime lane. */
        reply_empty(call);
        return;
    }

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
    static const char *names[7] = {
        "org.genivi.navigationcore.Session",
        "org.genivi.navigationcore.MapMatchedPosition",
        "org.genivi.navigationcore.Guidance",
        "org.genivi.navigationcore.Configuration",
        "org.genivi.navigationcore.Routing",
        "org.genivi.navigationcore.LocationInput",
        MAPUPDATE_NAME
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

    /* Map-update service: shipped path /com/tomtom/mapupdate (NOT the QSF
     * convention), interface per MapUpdateService.xml.  RequestMapVisibility-
     * Status is the member whose null proxy causes the +0xc8 SIGSEGV. */
    g_ifaces[6].name = MAPUPDATE_NAME;
    g_ifaces[6].path = MAPUPDATE_PATH;
    g_ifaces[6].xml = XML_MAPUPDATE;

    g_conn = dbus_bus_get(BUS_SYSTEM, 0);
    if (!g_conn) {
        fprintf(stderr, "NAC_NAVCORE_MOCK_NO_BUS\n");
        return;
    }
    for (i = 0; i < 7; ++i) {
        int rc;
        char errbuf[128];
        dbus_error_init(errbuf);
        rc = dbus_bus_request_name(g_conn, g_ifaces[i].name, 0, errbuf);
        if (dbus_error_is_set(errbuf)) {
            fprintf(stderr, "NAC_NAVCORE_NAME_FAIL name=%s rc=%d\n",
                    g_ifaces[i].name, rc);
            dbus_error_free(errbuf);
        } else if (i == 6) {
            fprintf(stderr, "NAC_MAPUPDATE_NAME_OWNED name=%s rc=%d\n",
                    g_ifaces[i].name, rc);
        } else {
            fprintf(stderr, "NAC_NAVCORE_NAME_OWNED name=%s rc=%d\n",
                    g_ifaces[i].name, rc);
        }
    }
    fprintf(stderr, "NAC_NAVCORE_MOCK_READY paths=7 trace=%d\n", g_trace);
    fprintf(stderr, "NAC_MAPUPDATE_MOCK_READY name=" MAPUPDATE_NAME
                    " path=" MAPUPDATE_PATH "\n");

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
