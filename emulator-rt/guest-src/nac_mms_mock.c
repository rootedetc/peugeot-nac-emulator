/* nac_mms_mock.c - content provider stand-in for /usr/bin/mms.
 *
 * WHAT THIS IS
 *   The Media tile is not fed by continental.services.MediaDataServiceInterface
 *   (that XML is the app's own proxy, busname == the app's MediaHMI name).
 *   The content path is:
 *       MediaApp -> libMediaAppLogic (IMediaServices)
 *                -> libAfwMediaAppFrameworkService (QSF proxy)
 *                -> D-Bus system bus, com.contiautomotive.Multimedia
 *                   /com/contiautomotive/Multimedia
 *                   .Manager .File .Playback .Bookmark .Capture
 *   The owner of that name on the car is /usr/bin/mms. This helper can own the
 *   same name and answer with fixture content, so the shipped chain above it
 *   runs unmodified and every pixel still comes from the shipped app.
 *
 * WHAT IT IS NOT
 *   Not a replacement for a working MMS. It requests the name only when the
 *   real MMS is absent and stands down with NAC_MMS_MOCK_NAME_BUSY otherwise.
 *   It never fakes a D-Bus reply it has not been taught; unmapped calls get an
 *   empty method_return and are logged, so the host can measure the contract.
 *
 * MEASUREMENT FIRST
 *   The first run is a recorder: every method call is logged with its interface,
 *   member, input signature and arg count. The reply table is grown only from
 *   members observed in evidence, never from guessed signatures.
 *
 * Fixture content (all logged as fixture, never presented as car data):
 *   NAC_MMS_MOCK_TRACKS="Title One|Title Two|Title Three"
 *   NAC_MMS_MOCK_DEVICE (default "USBMassStorage")
 *
 * Markers:
 *   NAC_MMS_MOCK_NAME_OWNED name=... pid=...
 *   NAC_MMS_MOCK_NAME_BUSY
 *   NAC_MMS_MOCK_CALL n=N iface=... member=... sig=... nargs=N
 *   NAC_MMS_MOCK_UNHANDLED n=N member=...
 *   NAC_MMS_MOCK_FIXTURE key=... value=...
 *
 * vehicle_tested=false, installable=false.
 */
extern int fprintf(void *, const char *, ...);
extern char *getenv(const char *);
extern void _exit(int);
extern int strcmp(const char *, const char *);

typedef void *pointer;
typedef unsigned int uint32_t;
typedef struct _IO_FILE FILE;
extern FILE *stderr;

/* libdbus-1.so.3 (dbus 1.8.13 on this image); ABI stable. */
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
extern int dbus_message_set_auto_start(pointer, int);
extern int dbus_message_get_type(pointer);
extern const char *dbus_message_get_interface(pointer);
extern const char *dbus_message_get_member(pointer);
extern const char *dbus_message_get_signature(pointer);
extern void dbus_message_unref(pointer);
extern void dbus_message_iter_init_append(pointer, void *);
extern int dbus_message_iter_open_container(void *, int, const char *, void *);
extern int dbus_message_iter_append_basic(void *, int, const void *);
extern int dbus_message_iter_close_container(void *, void *);
extern void dbus_message_iter_init_append(pointer, void *);

/* The name/path the shipped framework proxies to (see
 * libAfwMediaAppFrameworkService.so: "com.contiautomotive.Multimedia",
 * "/com/contiautomotive/Multimedia", Mms*Itf ctor QDBusConnection::systemBus()). */
#define MMS_NAME "com.contiautomotive.Multimedia"
#define MMS_PATH "/com/contiautomotive/Multimedia"

#define BUS_SYSTEM 1
#define MSG_METHOD_CALL 1
#define DBUS_REQUEST_NAME_REPLY_PRIMARY_OWNER 1
#define TYPE_STRING ((int)'s')
#define TYPE_ARRAY ((int)'a')
#define TYPE_VARIANT ((int)'v')

static int cstreq(const char *a, const char *b) {
    if (!a || !b) return 0;
    while (*a && *a == *b) { a++; b++; }
    return *a == *b;
}

static unsigned long n_calls = 0;
static unsigned long n_unhandled = 0;

/* Introspection: only the five interfaces the shipped framework names, with no
 * members. This keeps the object valid for clients that introspect without
 * claiming a member set the recorder has not yet measured. */
static const char k_introspect[] =
    "<node>"
    "<interface name=\"com.contiautomotive.Multimedia.Manager\"/>"
    "<interface name=\"com.contiautomotive.Multimedia.File\"/>"
    "<interface name=\"com.contiautomotive.Multimedia.Playback\"/>"
    "<interface name=\"com.contiautomotive.Multimedia.Bookmark\"/>"
    "<interface name=\"com.contiautomotive.Multimedia.Capture\"/>"
    "</node>";

static void reply_string(pointer conn, pointer msg, const char *sig, const char *s) {
    pointer ret = dbus_message_new_method_return(msg);
    void *it[32];
    if (!ret) return;
    dbus_message_iter_init_append(ret, it);
    if (sig && cstreq(sig, "s") && s) {
        const char *p = s;
        dbus_message_iter_append_basic(it, TYPE_STRING, &p);
    }
    dbus_connection_send(conn, ret, 0);
    dbus_connection_flush(conn);
    dbus_message_unref(ret);
}

static void handle_call(pointer conn, pointer msg) {
    const char *iface = dbus_message_get_interface(msg);
    const char *member = dbus_message_get_member(msg);
    const char *sig = dbus_message_get_signature(msg);
    n_calls++;
    fprintf(stderr, "NAC_MMS_MOCK_CALL n=%lu iface=%s member=%s sig=%s\n",
            n_calls, iface ? iface : "?", member ? member : "?", sig ? sig : "");

    if (member && cstreq(member, "Introspect")) {
        reply_string(conn, msg, "s", k_introspect);
        return;
    }
    /* Not yet mapped: empty method_return (valid reply, no invented payload). */
    n_unhandled++;
    fprintf(stderr, "NAC_MMS_MOCK_UNHANDLED n=%lu iface=%s member=%s\n",
            n_unhandled, iface ? iface : "?", member ? member : "?");
    reply_string(conn, msg, 0, 0);
}

__attribute__((constructor)) static void nac_mms_mock_main(void) {
    unsigned char err[256];
    const char *dev;
    pointer conn;
    int rc;
    (void)TYPE_ARRAY;
    (void)TYPE_VARIANT;
    (void)dbus_message_set_auto_start;
    dbus_error_init(err);
    conn = dbus_bus_get(BUS_SYSTEM, err);
    if (!conn) {
        fprintf(stderr, "NAC_MMS_MOCK_NO_BUS\n");
        return;
    }
    dbus_connection_set_exit_on_disconnect(conn, 0);
    rc = dbus_bus_request_name(conn, MMS_NAME, 0, err);
    if (rc != DBUS_REQUEST_NAME_REPLY_PRIMARY_OWNER) {
        fprintf(stderr, "NAC_MMS_MOCK_NAME_BUSY rc=%d\n", rc);
        if (dbus_error_is_set(err)) dbus_error_free(err);
        return;
    }
    fprintf(stderr, "NAC_MMS_MOCK_NAME_OWNED name=%s path=%s\n", MMS_NAME, MMS_PATH);
    dev = getenv("NAC_MMS_MOCK_DEVICE");
    if (!dev || !*dev) dev = "USBMassStorage";
    fprintf(stderr, "NAC_MMS_MOCK_FIXTURE key=device value=%s\n", dev);
    for (;;) {
        pointer msg;
        dbus_connection_read_write(conn, 100);
        while ((msg = dbus_connection_pop_message(conn)) != 0) {
            if (dbus_message_get_type(msg) == MSG_METHOD_CALL)
                handle_call(conn, msg);
            dbus_message_unref(msg);
        }
    }
}
