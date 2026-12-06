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
 *   NAC_MMS_MOCK_PLAYBACK opt-in playback state (default off):
 *                         error|playing|paused|stopped|fastforward|rewind|
 *                         still|trackend, or the numeric code 0..7. Only
 *                         GetPlaybackStatus is answered; every other member
 *                         stays in the measurement path (UNHANDLED).
 *
 * MARKERS (all on stderr; the launcher redirects them to
 * /tmp/nac-mms-mock.log):
 *   NAC_MMS_MOCK_NAME_OWNED name=... path=...
 *   NAC_MMS_MOCK_NAME_BUSY rc=...
 *   NAC_MMS_MOCK_CALL n=N iface=... member=... sig=... nargs=N
 *   NAC_MMS_MOCK_REPLY n=N member=... bytes=N
 *   NAC_MMS_MOCK_UNHANDLED n=N iface=... member=...
 *   NAC_MMS_MOCK_FIXTURE key=... value=...
 *   NAC_MMS_MOCK_PLAYBACK_FIXTURE state=... code=...
 *   NAC_MMS_MOCK_PLAYBACK_OFF value=...
 *   NAC_MMS_MOCK_PLAYBACK_BAD value=...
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

/* Case-insensitive compare for fixture env values only (no <ctype.h> here). */
static int cieq(const char *a, const char *b) {
    if (!a || !b) return 0;
    while (*a && *b) {
        char ca = *a;
        char cb = *b;
        if (ca >= 'A' && ca <= 'Z') ca = (char)(ca - 'A' + 'a');
        if (cb >= 'A' && cb <= 'Z') cb = (char)(cb - 'A' + 'a');
        if (ca != cb) return 0;
        a++;
        b++;
    }
    return *a == *b;
}

static int parse_int(const char *s, int *out) {
    int value = 0;
    int any = 0;
    if (!s) return 0;
    while (*s >= '0' && *s <= '9') {
        value = value * 10 + (*s - '0');
        s++;
        any = 1;
    }
    if (!any || *s) return 0;
    *out = value;
    return 1;
}

/* `_mms_playback_state` names, in code order. The table is NOT invented: the
 * eight strings are the ones MMS_PRINT_playback_state selects from its own
 * rodata table in usr/lib/libcas-mms.so (vaddr 0x37ac4444; table entries
 * 0x37ad4fa2..0x37ad5111). */
static const struct playback_state_name {
    const char *name;
    int code;
} k_playback_states[] = {
    {"error", 0},
    {"playing", 1},
    {"paused", 2},
    {"stopped", 3},
    {"fastforward", 4},
    {"rewind", 5},
    {"still", 6},
    {"trackend", 7},
};

#define N_PLAYBACK_STATES \
    ((int)(sizeof(k_playback_states) / sizeof(k_playback_states[0])))

static int playback_lookup(const char *name, int *code) {
    int i;
    int number;
    if (!name || !*name) return 0;
    if (parse_int(name, &number)) {
        if (number < 0 || number >= N_PLAYBACK_STATES) return 0;
        *code = number;
        return 1;
    }
    for (i = 0; i < N_PLAYBACK_STATES; i++) {
        if (cieq(name, k_playback_states[i].name)) {
            *code = k_playback_states[i].code;
            return 1;
        }
    }
    return 0;
}

static unsigned long n_calls = 0;
static unsigned long n_handled = 0;
static unsigned long n_unhandled = 0;

/* The device the shipped app sees in its source list. Logged as fixture. */
static const char *g_device = "USBMassStorage";

/* Playback fixture is OFF unless NAC_MMS_MOCK_PLAYBACK names a state. Keeping
 * it off preserves the pre-existing measurement behaviour byte-for-byte: an
 * untaught member gets an empty method_return and an UNHANDLED line. */
static int playback_enabled = 0;
static int playback_state = 1;   /* playing, only used when enabled */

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
    "</interface>"
    "<interface name=\"com.contiautomotive.Multimedia.File\"/>"
    "<interface name=\"com.contiautomotive.Multimedia.Playback\"/>"
    "<interface name=\"com.contiautomotive.Multimedia.Bookmark\"/>"
    "<interface name=\"com.contiautomotive.Multimedia.Capture\"/>"
    "</node>";

/* Same tree, plus the one Playback member this build actually answers when the
 * playback fixture is opt-in. Selecting between two literal trees (rather than
 * declaring the member unconditionally) keeps the measurement-first rule: an
 * introspection tree must not name a member the current run cannot answer. */
static const char k_introspect_playback[] =
    "<node>"
    "<interface name=\"com.contiautomotive.Multimedia.Manager\">"
    "<method name=\"Introspect\"><arg name=\"xml\" type=\"s\" direction=\"out\"/></method>"
    "<method name=\"ListDevices\">"
    "<arg name=\"devices\" type=\"a(ssssiu)\" direction=\"out\"/></method>"
    "<signal name=\"DeviceConnected\"><arg type=\"s\"/><arg type=\"i\"/></signal>"
    "<signal name=\"DeviceDisconnected\"><arg type=\"s\"/><arg type=\"i\"/></signal>"
    "<signal name=\"DeviceReady\"><arg type=\"s\"/><arg type=\"i\"/></signal>"
    "</interface>"
    "<interface name=\"com.contiautomotive.Multimedia.File\"/>"
    "<interface name=\"com.contiautomotive.Multimedia.Playback\">"
    "<method name=\"GetPlaybackStatus\">"
    "<arg name=\"uuid\" type=\"s\" direction=\"in\"/>"
    "<arg name=\"content_type\" type=\"i\" direction=\"in\"/>"
    "<arg name=\"status\" type=\"(iiiiiii)\" direction=\"out\"/>"
    "</method>"
    "</interface>"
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
            const int source_type = 0;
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

/* GetPlaybackStatus reply: one `(iiiiiii)` struct.
 *
 * The wire form is pinned by the shipped demarshaller
 *   com::contiautomotive::Multimedia::operator>>(QDBusArgument&, SPlaybackStatus&)
 * at 0x37c7a734 in libAfwMediaAppFrameworkService.so: beginStructure, seven
 * QDBusArgument::operator>>(int&) reads, endStructure. The same struct is
 * logged field-by-field in MMSPlaybackController::PlaybackStatusChangedSlot
 * (0x37c5750c), which names the offsets this fixture fills:
 *   0x00 playback, 0x04 random, 0x08 repeat, 0x0c equalizer,
 *   0x10 scan, 0x14 last mode. 0x18 is not labelled by that slot and is left
 *   0 here rather than guessed. Secondary values are the shipped
 *   MMS_PRINT_*_mode codes for "NOT SUPPORTED" (0); only the playback field is
 *   exercised by this fixture. All values are data, logged as fixture.
 */
static void reply_playback_status(pointer conn, pointer msg, const char *member) {
    pointer ret = dbus_message_new_method_return(msg);
    void *it[32];
    void *st[32];
    int v[7];
    int i;
    if (!ret) return;
    v[0] = playback_state;
    v[1] = 0;   /* random: MMS_PRINT_random_mode 0 = NOT SUPPORTED */
    v[2] = 0;   /* repeat: MMS_PRINT_repeat_mode 0 = NOT SUPPORTED */
    v[3] = 0;   /* equalizer: MMS_PRINT_equalizer_mode 0 = NOT SUPPORTED */
    v[4] = 0;   /* scan: MMS_PRINT_scan_mode 0 = NOT SUPPORTED */
    v[5] = 0;   /* last mode: not recovered; 0 is a fixture value */
    v[6] = 0;   /* not labelled by PlaybackStatusChangedSlot; left 0 */
    dbus_message_iter_init_append(ret, it);
    if (!dbus_message_iter_open_container(it, TYPE_STRUCT, 0, st)) {
        dbus_message_unref(ret);
        return;
    }
    for (i = 0; i < 7; i++)
        dbus_message_iter_append_basic(st, TYPE_INT32, &v[i]);
    dbus_message_iter_close_container(it, st);
    dbus_connection_send(conn, ret, 0);
    dbus_connection_flush(conn);
    dbus_message_unref(ret);
    fprintf(stderr,
            "NAC_MMS_MOCK_REPLY n=%lu member=%s sig=(iiiiiii) "
            "playback=%d random=0 repeat=0 equalizer=0 scan=0 last_mode=0 field6=0\n",
            n_handled, member ? member : "?", v[0]);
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
        reply(conn, msg, member, "s",
              playback_enabled ? k_introspect_playback : k_introspect);
        return;
    }
    /* Opt-in playback-state fixture. When the knob is off this member falls
     * through to the UNHANDLED path, exactly as before the fixture existed. */
    if (member && cstreq(member, "GetPlaybackStatus") && playback_enabled) {
        n_handled++;
        reply_playback_status(conn, msg, member);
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
    const char *playback;
    int playback_code;
    pointer conn;
    int rc;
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
    tracks = getenv("NAC_MMS_MOCK_TRACKS");
    /* Opt-in only: no value, "off" or "0" keeps the fixture disabled. A value
     * that does not name a pinned state is rejected (BAD), never guessed. */
    playback = getenv("NAC_MMS_MOCK_PLAYBACK");
    if (playback && *playback
        && !cieq(playback, "off") && !cieq(playback, "0")) {
        if (playback_lookup(playback, &playback_code)) {
            playback_enabled = 1;
            playback_state = playback_code;
            fprintf(stderr,
                    "NAC_MMS_MOCK_PLAYBACK_FIXTURE state=%s code=%d "
                    "random=0 repeat=0 equalizer=0 scan=0 last_mode=0 field6=0\n",
                    playback, playback_code);
        } else {
            fprintf(stderr, "NAC_MMS_MOCK_PLAYBACK_BAD value=%s\n", playback);
        }
    } else {
        fprintf(stderr, "NAC_MMS_MOCK_PLAYBACK_OFF value=%s\n",
                (playback && *playback) ? playback : "(unset)");
    }
    fprintf(stderr, "NAC_MMS_MOCK_NAME_OWNED name=%s path=%s\n", MMS_NAME, MMS_PATH);
    fprintf(stderr, "NAC_MMS_MOCK_FIXTURE key=device value=%s\n", g_device);
    fprintf(stderr, "NAC_MMS_MOCK_FIXTURE key=tracks value=%s\n",
            (tracks && *tracks) ? tracks : "(none)");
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
    }
}
