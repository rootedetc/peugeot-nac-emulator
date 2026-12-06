/* nac_mms_mock.c - data-only content provider standing in for /usr/bin/mms.
 *
 * WHAT THIS IS
 *   The Media tile is NOT fed by continental.services.MediaDataServiceInterface
 *   (that XML describes the app's own proxy: busname == MediaApp's own
 *   com.ovip.interHMI.Communication.MediaHMI). The real content path is:
 *
 *       MediaApp -> libMediaAppLogic            (shipped Qt app)
 *                -> libAfwMediaAppFrameworkService (QSF proxy, IMediaServices)
 *                -> system bus  com.contiautomotive.Multimedia
 *                   path         /com/contiautomotive/Multimedia
 *                   ifaces       .Manager .File .Playback .Tracklist
 *                                .Bookmark .Capture
 *   On the car /usr/bin/mms owns that name. This helper owns the SAME name and
 *   answers the members the shipped framework calls, so the shipped chain above
 *   it runs unmodified and every pixel still comes from the shipped app.
 *
 * WHAT IT IS NOT
 *   Not a replacement for a working MMS, and it paints nothing. It requests the
 *   name only when MMS is absent; if the real mms already owns it the helper
 *   logs NAC_MMS_MOCK_NAME_BUSY and exits. It never fakes a member it has not
 *   been taught: unmapped calls get an empty method_return and are logged as
 *   NAC_MMS_MOCK_UNHANDLED, which is exactly the measurement that tells us
 *   which member the app wanted next.
 *
 * MEASUREMENT-FIRST RULE
 *   The reply table grows only from members observed in evidence. Each entry
 *   below is annotated with the binary that pins it (libAfwMediaAppFramework-
 *   Service.so for the proxy side; /usr/bin/mms for the provider side).
 *   Nothing here invents a signature.
 *
 * FIXTURE CONTENT (data-only; every value is logged as fixture, never as
 * car data). The values describe the SHIPPED UI's own strings:
 *   NAC_MMS_MOCK_DEVICE   device name shown in the source list
 *                         (default "USBMassStorage")
 *   NAC_MMS_MOCK_TRACKS   '|'-separated titles, e.g. "Alpha|Bravo"
 *   NAC_MMS_MOCK_ALBUM    album name for the fixture list
 *   NAC_MMS_MOCK_ARTIST   artist name for the fixture list
 *
 * MARKERS (all on stderr; the launcher redirects them to
 * /tmp/nac-mms-mock.log):
 *   NAC_MMS_MOCK_NAME_OWNED name=... path=...
 *   NAC_MMS_MOCK_NAME_BUSY rc=...
 *   NAC_MMS_MOCK_CALL n=N iface=... member=... sig=... nargs=N
 *   NAC_MMS_MOCK_REPLY n=N member=... bytes=N
 *   NAC_MMS_MOCK_UNHANDLED n=N iface=... member=...
 *   NAC_MMS_MOCK_FIXTURE key=... value=...
 *   NAC_MMS_MOCK_DONE calls=N handled=N unhandled=N
 *
 * vehicle_tested=false, installable=false.
 */
extern int fprintf(void *, const char *, ...);
extern char *getenv(const char *);
extern int strcmp(const char *, const char *);

typedef void *pointer;
typedef unsigned int uint32_t;
typedef struct _IO_FILE FILE;
extern FILE *stderr;

/* libdbus-1.so.3 (dbus 1.8.13 on this image); the ABI is stable. */
extern pointer dbus_bus_get(int, void *);
extern int dbus_bus_request_name(pointer, const char *, unsigned int, void *);
extern void dbus_error_init(void *);
extern int dbus_error_is_set(const void *);
extern void dbus_error_free(void *);
extern int dbus_connection_read_write(pointer, int);
extern pointer dbus_connection_pop_message(pointer);
extern void dbus_connection_set_exit_on_disconnect(pointer, int);
extern int dbus_connection_send(pointer, pointer, uint32_t *);
extern void dbus_connection_flush(pointer);
extern pointer dbus_message_new_method_return(pointer);
extern pointer dbus_message_new_signal(const char *, const char *, const char *);
extern int dbus_message_get_type(pointer);
extern const char *dbus_message_get_interface(pointer);
extern const char *dbus_message_get_member(pointer);
extern const char *dbus_message_get_signature(pointer);
extern void dbus_message_unref(pointer);
extern void dbus_message_iter_init_append(pointer, void *);
extern int dbus_message_iter_open_container(void *, int, const char *, void *);
extern int dbus_message_iter_append_basic(void *, int, const void *);
extern int dbus_message_iter_close_container(void *, void *);

/* The name/path the shipped framework proxies to:
 * libAfwMediaAppFrameworkService.so carries "com.contiautomotive.Multimedia",
 * "/com/contiautomotive/Multimedia" and the Mms*Itf constructors on
 * QDBusConnection::systemBus(). */
#define MMS_NAME "com.contiautomotive.Multimedia"
#define MMS_PATH "/com/contiautomotive/Multimedia"
#define MMS_MANAGER "com.contiautomotive.Multimedia.Manager"

#define BUS_SYSTEM 1
#define MSG_METHOD_CALL 1
#define DBUS_REQUEST_NAME_REPLY_PRIMARY_OWNER 1
#define TYPE_STRING ((int)'s')
#define TYPE_ARRAY ((int)'a')
#define TYPE_VARIANT ((int)'v')
#define TYPE_INT32 ((int)'i')
#define TYPE_UINT32 ((int)'u')
#define TYPE_STRUCT ((int)'(')

static int cstreq(const char *a, const char *b) {
    if (!a || !b) return 0;
    while (*a && *a == *b) { a++; b++; }
    return *a == *b;
}

static unsigned long n_calls = 0;
static unsigned long n_handled = 0;
static unsigned long n_unhandled = 0;

/* The device the shipped app sees in its source list. Logged as fixture. */
static const char *g_device = "USBMassStorage";

/* Fixture SDevice type.  The app filters ListDevices entries through
 * CMMSManagerAdapter::isDeviceMediaCompatibleAndEnabledByCoding (accepted
 * _mms_device_type values: 0x203..0x205, 0x401, 0x402, 0x405, 0x406, 0x801).
 * Type 0 is rejected before the source list is built, which is why the first
 * media2 run saw ListDevices replies but no selected source and no CAS open.
 * 0x801 maps to MediaTypes.DeviceType_USB_MTP in ServiceAdapter::
 * convertMediaType, i.e. a local USB media source the stock source screen can
 * select.  It is still a fixture value, not car truth. */
static int g_type = 0x801;

static int parse_type(const char *s)
{
    int v = 0;
    int base = 10;
    int digits = 0;
    if (!s || !*s) return g_type;
    if (s[0] == '0' && (s[1] == 'x' || s[1] == 'X')) {
        base = 16;
        s += 2;
    }
    for (; *s; s++) {
        int d;
        if (*s >= '0' && *s <= '9') d = *s - '0';
        else if (base == 16 && *s >= 'a' && *s <= 'f') d = *s - 'a' + 10;
        else if (base == 16 && *s >= 'A' && *s <= 'F') d = *s - 'A' + 10;
        else break;
        v = v * base + d;
        digits++;
    }
    return digits ? v : g_type;
}

/* Introspection: the interfaces the shipped proxy names, WITH the members
 * this helper actually answers. A member only appears here after its reply
 * was implemented below; Introspect itself is answered as well. Keeping the
 * tree honest matters because the shipped framework introspects the object
 * before it builds its Tracklist proxy. */
static const char k_introspect[] =
    "<node>"
    "<interface name=\"com.contiautomotive.Multimedia.Manager\">"
    "<method name=\"Introspect\"><arg name=\"xml\" type=\"s\" direction=\"out\"/></method>"
    "<method name=\"ListDevices\">"
    "<arg name=\"devices\" type=\"a(ssssiu)\" direction=\"out\"/></method>"
    "<signal name=\"DeviceConnected\"><arg type=\"s\"/><arg type=\"i\"/></signal>"
    "<signal name=\"DeviceDisconnected\"><arg type=\"s\"/><arg type=\"i\"/></signal>"
    "<signal name=\"DeviceReady\"><arg type=\"s\"/><arg type=\"i\"/></signal>"
    "<signal name=\"ActiveDeviceChanged\"><arg type=\"s\"/><arg type=\"i\"/><arg type=\"s\"/><arg type=\"s\"/></signal>"
    "</interface>"
    "<interface name=\"com.contiautomotive.Multimedia.File\"/>"
    "<interface name=\"com.contiautomotive.Multimedia.Playback\"/>"
    "<interface name=\"com.contiautomotive.Multimedia.Bookmark\"/>"
    "<interface name=\"com.contiautomotive.Multimedia.Capture\"/>"
    "</node>";

/* Send a method_return. If sig is "s" and s is non-NULL the reply carries one
 * string; otherwise the reply is an empty method_return (a valid D-Bus answer
 * and the honest "no data yet" for a member we have not been taught). */
static void reply(pointer conn, pointer msg, const char *member, const char *sig,
                  const char *s) {
    pointer ret = dbus_message_new_method_return(msg);
    void *it[32];
    if (!ret) return;
    if (sig && cstreq(sig, "s") && s) {
        const char *p = s;
        dbus_message_iter_init_append(ret, it);
        /* A single basic arg can be appended without opening a container. */
        dbus_message_iter_append_basic(it, TYPE_STRING, &p);
    }
    dbus_connection_send(conn, ret, 0);
    dbus_connection_flush(conn);
    dbus_message_unref(ret);
    fprintf(stderr, "NAC_MMS_MOCK_REPLY n=%lu member=%s\n",
            n_handled, member ? member : "?");
}

/* ListDevices reply: `a(ssssiu)` = array of SDevice.
 *
 * SDevice's D-Bus form is pinned by the shipped demarshaller
 *   com::contiautomotive::Multimedia::operator>>(QDBusArgument&, SDevice&)
 * at 0x37c7af60 in libAfwMediaAppFrameworkService.so: four QString reads, one
 * int, one uint. Emitting anything else (an `as` of names, say) would make the
 * shipped proxy misparse the reply, so the struct is spelled out here.
 * The four strings are fixture values and are logged as such.
 */
static void reply_device_array(pointer conn, pointer msg, const char *member,
                               const char *const *names, int n) {
    pointer ret = dbus_message_new_method_return(msg);
    void *it[32];
    void *ar[32];
    int i;
    if (!ret) return;
    dbus_message_iter_init_append(ret, it);
    if (dbus_message_iter_open_container(it, TYPE_ARRAY, "(ssssiu)", ar)) {
        for (i = 0; i < n; i++) {
            void *st[32];
            const char *name = names[i];
            /* The stock reply repeats the device name in the four string
             * slots for a MSC/Jukebox source; the last two are the source
             * type and the device flag, both 0 for a local read-only source. */
            const int source_type = g_type;
            const unsigned int flags = 0;
            if (!dbus_message_iter_open_container(ar, TYPE_STRUCT, 0, st)) continue;
            dbus_message_iter_append_basic(st, TYPE_STRING, &name);
            dbus_message_iter_append_basic(st, TYPE_STRING, &name);
            dbus_message_iter_append_basic(st, TYPE_STRING, &name);
            dbus_message_iter_append_basic(st, TYPE_STRING, &name);
            dbus_message_iter_append_basic(st, TYPE_INT32, &source_type);
            dbus_message_iter_append_basic(st, TYPE_UINT32, &flags);
            dbus_message_iter_close_container(ar, st);
        }
        dbus_message_iter_close_container(it, ar);
    }
    dbus_connection_send(conn, ret, 0);
    dbus_connection_flush(conn);
    dbus_message_unref(ret);
    fprintf(stderr, "NAC_MMS_MOCK_REPLY n=%lu member=%s devices=%d sig=a(ssssiu)\n",
            n_handled, member ? member : "?", n);
}

/* Fixture device signals (opt-in NAC_MMS_MOCK_ACTIVE_DEVICE=1).
 *
 * The shipped framework subscribes to the provider's own Manager signals
 * (IMMSManager/MmsManagerItf: DeviceConnected, DeviceReady,
 * ActiveDeviceChanged); a provider that only answers ListDevices leaves the
 * Media app with no active source until the user opens the source screen.
 * These are DATA signals announcing the same fixture device the ListDevices
 * reply already describes -- never a reply to a request and never a screen.
 * The app must still open the real CAS DB; the row pixels come from the
 * shipped reader.
 *
 * Signatures are pinned by the shipped C++ signal declarations:
 *   DeviceConnected/DeviceReady(const QString, int)          -> (s i)
 *   ActiveDeviceChanged(const QString, int, const QString,
 *                       const QString)                       -> (s i s s)
 */
static void emit_device_si(pointer conn, const char *member) {
    pointer msg = dbus_message_new_signal(MMS_PATH, MMS_MANAGER, member);
    void *it[32];
    const char *name = g_device;
    int type = g_type;
    if (!msg) return;
    dbus_message_iter_init_append(msg, it);
    dbus_message_iter_append_basic(it, TYPE_STRING, &name);
    dbus_message_iter_append_basic(it, TYPE_INT32, &type);
    dbus_connection_send(conn, msg, 0);
    dbus_connection_flush(conn);
    dbus_message_unref(msg);
    fprintf(stderr, "NAC_MMS_MOCK_SIGNAL member=%s device=%s type=%d\n",
            member, g_device, type);
}

static void emit_active_device(pointer conn) {
    pointer msg = dbus_message_new_signal(MMS_PATH, MMS_MANAGER,
                                          "ActiveDeviceChanged");
    void *it[32];
    const char *name = g_device;
    const char *uuid = g_device;
    const char *path = "/media/datastore_rw/jukebox";
    int type = g_type;
    if (!msg) return;
    dbus_message_iter_init_append(msg, it);
    dbus_message_iter_append_basic(it, TYPE_STRING, &name);
    dbus_message_iter_append_basic(it, TYPE_INT32, &type);
    dbus_message_iter_append_basic(it, TYPE_STRING, &uuid);
    dbus_message_iter_append_basic(it, TYPE_STRING, &path);
    dbus_connection_send(conn, msg, 0);
    dbus_connection_flush(conn);
    dbus_message_unref(msg);
    fprintf(stderr,
            "NAC_MMS_MOCK_SIGNAL member=ActiveDeviceChanged device=%s type=%d "
            "uuid=%s path=%s\n", g_device, type, uuid, path);
}

static void handle_call(pointer conn, pointer msg) {
    const char *iface = dbus_message_get_interface(msg);
    const char *member = dbus_message_get_member(msg);
    const char *sig = dbus_message_get_signature(msg);
    n_calls++;
    fprintf(stderr, "NAC_MMS_MOCK_CALL n=%lu iface=%s member=%s sig=%s\n",
            n_calls, iface ? iface : "?", member ? member : "?", sig ? sig : "");

    if (member && cstreq(member, "Introspect")) {
        n_handled++;
        reply(conn, msg, member, "s", k_introspect);
        return;
    }
    /* ListDevices: the shipped app shows one source row per device. The stock
     * provider answers an array of device names; the fixture is the single
     * USBMassStorage source and is logged as fixture. */
    if (member && cstreq(member, "ListDevices")) {
        const char *list[1];
        list[0] = g_device;
        n_handled++;
        fprintf(stderr, "NAC_MMS_MOCK_FIXTURE key=device value=%s\n", g_device);
        reply_device_array(conn, msg, member, list, 1);
        return;
    }
    /* Anything else is measured, not guessed. An empty method_return is a real
     * D-Bus reply; the framework then reports "not available" to the app. */
    n_unhandled++;
    fprintf(stderr, "NAC_MMS_MOCK_UNHANDLED n=%lu iface=%s member=%s\n",
            n_unhandled, iface ? iface : "?", member ? member : "?");
    reply(conn, msg, member, 0, 0);
}

__attribute__((constructor)) static void nac_mms_mock_main(void) {
    unsigned char err[256];
    const char *dev;
    const char *tracks;
    const char *active;
    pointer conn;
    int rc;
    int tick = 0;
    int emitted = 0;
    int emit_active;
    (void)TYPE_VARIANT;
    dbus_error_init(err);
    conn = dbus_bus_get(BUS_SYSTEM, err);
    if (!conn) {
        fprintf(stderr, "NAC_MMS_MOCK_NO_BUS\n");
        return;
    }
    dbus_connection_set_exit_on_disconnect(conn, 0);
    rc = dbus_bus_request_name(conn, MMS_NAME, 0, err);
    if (rc != DBUS_REQUEST_NAME_REPLY_PRIMARY_OWNER) {
        /* The real mms owns the name: stand down (never shadow a working MMS). */
        fprintf(stderr, "NAC_MMS_MOCK_NAME_BUSY rc=%d\n", rc);
        if (dbus_error_is_set(err)) dbus_error_free(err);
        return;
    }
    dev = getenv("NAC_MMS_MOCK_DEVICE");
    if (dev && *dev) g_device = dev;
    g_type = parse_type(getenv("NAC_MMS_MOCK_DEVICE_TYPE"));
    tracks = getenv("NAC_MMS_MOCK_TRACKS");
    active = getenv("NAC_MMS_MOCK_ACTIVE_DEVICE");
    emit_active = (active && active[0] == '1' && active[1] == '\0') ? 1 : 0;
    fprintf(stderr, "NAC_MMS_MOCK_NAME_OWNED name=%s path=%s\n", MMS_NAME, MMS_PATH);
    fprintf(stderr, "NAC_MMS_MOCK_FIXTURE key=device value=%s\n", g_device);
    fprintf(stderr, "NAC_MMS_MOCK_FIXTURE key=device_type value=0x%x\n", g_type);
    fprintf(stderr, "NAC_MMS_MOCK_FIXTURE key=tracks value=%s\n",
            (tracks && *tracks) ? tracks : "(none)");
    fprintf(stderr, "NAC_MMS_MOCK_FIXTURE key=active_device value=%d\n",
            emit_active);
    for (;;) {
        pointer msg;
        /* 100 ms poll keeps the loop responsive without spinning the guest
         * CPU: the app asks the provider once at start-up. */
        dbus_connection_read_write(conn, 100);
        while ((msg = dbus_connection_pop_message(conn)) != 0) {
            if (dbus_message_get_type(msg) == MSG_METHOD_CALL)
                handle_call(conn, msg);
            dbus_message_unref(msg);
        }
        /* Announce the fixture source to a subscriber that attached after
         * the provider started.  Repeats are harmless: the same device is
         * announced, and only the shipped app decides what to do with it. */
        tick++;
        if (emit_active && tick >= 40 && (tick - 40) % 50 == 0 &&
            emitted < 120) {
            emitted++;
            emit_device_si(conn, "DeviceConnected");
            emit_device_si(conn, "DeviceReady");
            emit_active_device(conn);
        }
    }
}
