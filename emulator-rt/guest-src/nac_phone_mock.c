/* nac_phone_mock.c - data-only stand-in for the shipped Bluetooth phone plugin.
 *
 * WHAT THIS IS
 *   The phone tile already reaches the real "no phone connected" screen:
 *   nac-tile-apps.sh starts hfc + TelephonyService, then the shipped
 *   PhoneApplication renders PHONE_0004.  It never starts the shipped BT
 *   plugin (/usr/bin/PhonePluginBtWrapper), so TelephonyService has no plugin
 *   to aggregate and every run is a no-phone run.
 *
 *   This helper owns the *plugin* bus name instead of the wrapper:
 *
 *       PhoneApplication (shipped)
 *         -> libAfwPhoneFrameworkService (QSF proxies)
 *         -> com.contiautomotive.TelephonyService /TSObject (shipped)
 *         -> com.contiautomotive.PhonePlugin_BT /PPObject (this helper)
 *
 *   The contract is not guessed: the GDBus metadata in /usr/bin/TelephonyService
 *   (client view) and /usr/bin/PhonePluginBtWrapper (provider view) names every
 *   method/signal/argument, and tools/phone_service_contract.py re-parses it
 *   from the staged firmware.  The shipped interfaces have no GDBus properties,
 *   so the empty Properties.GetAll answer is correct; activation is carried by
 *   SetActivation(b)->(ii) and ActivationChanged(i).  The helper only answers
 *   members it was taught and logs every call, including unknown ones, so the
 *   next runtime observation measures the missing member instead of guessing it.
 *
 * WHAT IT IS NOT
 *   It does not replace PhoneApplication, TelephonyService or hfc.  It paints
 *   nothing, reads no PCL, and never runs another binary.  It stands down with
 *   NAC_PHONE_MOCK_NAME_BUSY if a real plugin already owns the name.
 *
 * MODES
 *   NAC_PHONE_MOCK_MODE=paired   one connected fixture device (default here;
 *                                the launcher only starts this helper when
 *                                NAC_TILE_PHONE_MODE is paired)
 *   NAC_PHONE_MOCK_MODE=no-phone inactive plugin, empty device set
 *
 * FIXTURE ENV (all data-only, logged as fixture, never as car data)
 *   NAC_PHONE_MOCK_NAME, _MODEL, _MANUFACTURER, _SW_VERSION, _IMEI,
 *   _OPERATOR, _MAC
 *
 * MARKERS (stderr; the launcher redirects them to /tmp/nac-phone-mock.log)
 *   NAC_PHONE_MOCK_NAME_OWNED name=... path=...
 *   NAC_PHONE_MOCK_NAME_BUSY rc=...
 *   NAC_PHONE_MOCK_MODE mode=...
 *   NAC_PHONE_MOCK_FIXTURE key=... value=...
 *   NAC_PHONE_MOCK_CALL n=N iface=... member=... sig=...
 *   NAC_PHONE_MOCK_REPLY n=N member=... kind=...
 *   NAC_PHONE_MOCK_UNHANDLED n=N iface=... member=...
 *   NAC_PHONE_MOCK_SIGNAL iface=... member=... value=...
 *
 * vehicle_tested=false, installable=false.
 */
extern int fprintf(void *, const char *, ...);
extern char *getenv(const char *);
extern int strcmp(const char *, const char *);

typedef void *pointer;
typedef unsigned int uint32_t;
typedef unsigned short uint16_t;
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
extern pointer dbus_message_new_error(pointer, const char *, const char *);
extern pointer dbus_message_new_signal(const char *, const char *, const char *);
extern int dbus_message_get_type(pointer);
extern const char *dbus_message_get_interface(pointer);
extern const char *dbus_message_get_member(pointer);
extern const char *dbus_message_get_signature(pointer);
extern const char *dbus_message_get_path(pointer);
extern void dbus_message_unref(pointer);
extern int dbus_message_iter_init(pointer, void *);
extern int dbus_message_iter_get_arg_type(void *);
extern void dbus_message_iter_get_basic(void *, void *);
extern void dbus_message_iter_init_append(pointer, void *);
extern int dbus_message_iter_open_container(void *, int, const char *, void *);
extern int dbus_message_iter_append_basic(void *, int, const void *);
extern int dbus_message_iter_close_container(void *, void *);

/* The plugin boundary TelephonyService's CDbusPluginLoader proxies to.  Both
 * literals are in /usr/bin/TelephonyService and /usr/bin/PhonePluginBtWrapper;
 * tools/phone_service_contract.py pins them. */
#define PHONE_NAME "com.contiautomotive.PhonePlugin_BT"
#define PHONE_PATH "/com/contiautomotive/PhonePlugin_BT/PPObject"
#define IFACE_PLUGIN "com.contiautomotive.PhonePlugin.Plugin"
#define IFACE_PHONE "com.contiautomotive.PhonePlugin.Phone"
#define IFACE_AUDIO "com.contiautomotive.PhonePlugin.Audio"
#define IFACE_BASICCALL "com.contiautomotive.PhonePlugin.BasicCall"
#define IFACE_THREEWAY "com.contiautomotive.PhonePlugin.ThreeWayCall"
#define IFACE_APPLE "com.contiautomotive.PhonePlugin.Apple"

#define BUS_SYSTEM 1
#define MSG_METHOD_CALL 1
#define DBUS_REQUEST_NAME_REPLY_PRIMARY_OWNER 1
#define TYPE_BOOL ((int)'b')
#define TYPE_BYTE ((int)'y')
#define TYPE_STRING ((int)'s')
#define TYPE_UINT16 ((int)'q')
#define TYPE_UINT32 ((int)'u')
#define TYPE_INT32 ((int)'i')
#define TYPE_ARRAY ((int)'a')
#define TYPE_STRUCT ((int)'(')
#define TYPE_VARIANT ((int)'v')

static int cstreq(const char *a, const char *b) {
    if (!a || !b) return 0;
    while (*a && *a == *b) { a++; b++; }
    return *a == *b;
}

static unsigned long n_calls = 0;
static unsigned long n_handled = 0;
static unsigned long n_unhandled = 0;

/* Paired fixture values.  Every value is a fixture, never car data. */
static const char *g_name = "NAC Phone Fixture";
static const char *g_model = "NAC Phone Fixture";
static const char *g_manufacturer = "OpenCode";
static const char *g_sw_version = "1.0-fixture";
static const char *g_imei = "000000000000000";
static const char *g_operator = "Fixture";
static const char *g_mac = "00:11:22:33:44:55";
static int g_paired = 1;

/* Numeric enums are pinned by the shipped translateDbusToQt* functions:
 * EPhoneDeviceConnection 2 is the branch that enables the devices-available
 * state in libphoneapi.so; TS_Service bit 1 is the voice service.  The runtime
 * observation confirms the values against a real frame. */
static const int k_device_connection_connected = 2;
static const int k_phone_type_bt = 1;
static const int k_battery_level = 3;
static const int k_signal_strength = 4;
static const int k_service_availability = 2;
static const uint32_t k_supported_services_voice = 1;

/* Introspection: only members handle_call answers below.  A member appears
 * here only after its reply is implemented; that keeps the tree honest for
 * the shipped clients that introspect before proxying. */
static const char k_introspect[] =
    "<node>"
    "<interface name=\"com.contiautomotive.PhonePlugin.Plugin\">"
    "<method name=\"SetActivation\">"
    "<arg direction=\"in\" type=\"b\" name=\"active\"/>"
    "<arg direction=\"out\" type=\"(ii)\" name=\"error\"/></method>"
    "<method name=\"GetActivation\">"
    "<arg direction=\"out\" type=\"b\" name=\"active\"/></method>"
    "<method name=\"GetDeviceConnection\">"
    "<arg direction=\"out\" type=\"i\" name=\"devConnected\"/></method>"
    "<method name=\"GetPhoneType\">"
    "<arg direction=\"out\" type=\"i\" name=\"type\"/></method>"
    "<method name=\"GetPhoneName\">"
    "<arg direction=\"out\" type=\"s\" name=\"name\"/></method>"
    "<method name=\"GetSupportedServices\">"
    "<arg direction=\"out\" type=\"u\" name=\"suppServices\"/></method>"
    "<method name=\"GetLastUnsolicitedError\">"
    "<arg direction=\"out\" type=\"i\" name=\"extResp\"/></method>"
    "<method name=\"GetMacAddress\">"
    "<arg direction=\"out\" type=\"s\" name=\"macAddress\"/></method>"
    "<signal name=\"DeviceConnectionChanged\">"
    "<arg type=\"i\" name=\"deviceConnected\"/></signal>"
    "<signal name=\"SupportedServicesChanged\">"
    "<arg type=\"u\" name=\"services\"/></signal>"
    "<signal name=\"ActivationChanged\">"
    "<arg type=\"i\" name=\"active\"/></signal>"
    "<signal name=\"MacAddressChanged\">"
    "<arg type=\"s\" name=\"macAddress\"/></signal>"
    "</interface>"
    "<interface name=\"com.contiautomotive.PhonePlugin.Phone\">"
    "<method name=\"GetBattery\">"
    "<arg direction=\"out\" type=\"i\" name=\"batteryLevel\"/></method>"
    "<method name=\"GetSubscriber\">"
    "<arg direction=\"out\" type=\"(is)\" name=\"subscriber\"/></method>"
    "<method name=\"GetModel\">"
    "<arg direction=\"out\" type=\"s\" name=\"model\"/></method>"
    "<method name=\"GetIMEI\">"
    "<arg direction=\"out\" type=\"s\" name=\"phoneIMEI\"/></method>"
    "<method name=\"GetManufacturer\">"
    "<arg direction=\"out\" type=\"s\" name=\"manufacter\"/></method>"
    "<method name=\"GetSWVersion\">"
    "<arg direction=\"out\" type=\"s\" name=\"swVersion\"/></method>"
    "<method name=\"GetServiceAvailability\">"
    "<arg direction=\"out\" type=\"i\" name=\"serviceAvailable\"/></method>"
    "<method name=\"GetRoamingStatus\">"
    "<arg direction=\"out\" type=\"i\" name=\"roaming\"/></method>"
    "<method name=\"GetSignalStrength\">"
    "<arg direction=\"out\" type=\"i\" name=\"signalStrength\"/></method>"
    "<method name=\"GetOperatorName\">"
    "<arg direction=\"out\" type=\"s\" name=\"operatorName\"/></method>"
    "<method name=\"GetCountryCode\">"
    "<arg direction=\"out\" type=\"q\" name=\"countryCode\"/></method>"
    "<method name=\"SetVoiceRecognition\">"
    "<arg direction=\"in\" type=\"b\" name=\"activate\"/>"
    "<arg direction=\"out\" type=\"(ii)\" name=\"result\"/></method>"
    "<signal name=\"BatteryChanged\">"
    "<arg type=\"i\" name=\"battery\"/></signal>"
    "<signal name=\"SubscriberChanged\">"
    "<arg type=\"(is)\" name=\"subscriber\"/></signal>"
    "<signal name=\"ServiceAvailabilityChanged\">"
    "<arg type=\"i\" name=\"serviceAvailability\"/></signal>"
    "<signal name=\"RoamingStatusChanged\">"
    "<arg type=\"i\" name=\"roaming\"/></signal>"
    "<signal name=\"SignalStrengthChanged\">"
    "<arg type=\"i\" name=\"signalStrength\"/></signal>"
    "<signal name=\"OperatorNameChanged\">"
    "<arg type=\"s\" name=\"operatorName\"/></signal>"
    "<signal name=\"CountryCodeChanged\">"
    "<arg type=\"u\" name=\"countryCode\"/></signal>"
    "<signal name=\"VoiceRecognitionActive\">"
    "<arg type=\"b\" name=\"activate\"/></signal>"
    "</interface>"
    "<interface name=\"com.contiautomotive.PhonePlugin.Audio\">"
    "<method name=\"SetMicroGain\"><arg direction=\"in\" type=\"(uuuu)\" "
    "name=\"gain\"/><arg direction=\"out\" type=\"(ii)\" "
    "name=\"result\"/></method>"
    "<method name=\"SetSpeakerGain\"><arg direction=\"in\" type=\"(uuuu)\" "
    "name=\"gain\"/><arg direction=\"out\" type=\"(ii)\" "
    "name=\"result\"/></method>"
    "<method name=\"SetECNREnabled\"><arg direction=\"in\" type=\"i\" "
    "name=\"enabled\"/><arg direction=\"out\" type=\"(ii)\" "
    "name=\"result\"/></method>"
    "<method name=\"SetHandsfreeActive\"><arg direction=\"in\" type=\"i\" "
    "name=\"status\"/><arg direction=\"out\" type=\"(ii)\" "
    "name=\"result\"/></method>"
    "<method name=\"GetMircroGain\">"
    "<arg direction=\"out\" type=\"(uuuu)\" name=\"gain\"/></method>"
    "<method name=\"GetSpeakerGain\">"
    "<arg direction=\"out\" type=\"(uuuu)\" name=\"gain\"/></method>"
    "<method name=\"GetECNREnabled\">"
    "<arg direction=\"out\" type=\"i\" name=\"enabled\"/></method>"
    "<method name=\"GetHandsfreeActive\">"
    "<arg direction=\"out\" type=\"i\" name=\"enabled\"/>"
    "<arg direction=\"out\" type=\"i\" name=\"sampleRate\"/></method>"
    "<method name=\"SetAudioActive\"><arg direction=\"in\" type=\"b\" "
    "name=\"active\"/><arg direction=\"out\" type=\"(ii)\" "
    "name=\"result\"/></method>"
    "<signal name=\"MicroGainChanged\"><arg type=\"(uuuu)\" "
    "name=\"gain\"/></signal>"
    "<signal name=\"SpeakerGainChanged\"><arg type=\"(uuuu)\" "
    "name=\"gain\"/></signal>"
    "<signal name=\"ECNREnabledChanged\"><arg type=\"i\" "
    "name=\"enabled\"/></signal>"
    "<signal name=\"HandsfreeActive\"><arg type=\"i\" name=\"status\"/>"
    "<arg type=\"i\" name=\"sampleRate\"/></signal>"
    "<signal name=\"AudioActiveChanged\"><arg type=\"b\" "
    "name=\"active\"/></signal>"
    "<signal name=\"SampleRateSelected\"/>"
    "</interface>"
    "<interface name=\"com.contiautomotive.PhonePlugin.BasicCall\">"
    "<method name=\"Dial\"><arg direction=\"in\" type=\"s\" "
    "name=\"number\"/><arg direction=\"out\" type=\"(ii)\" "
    "name=\"result\"/></method>"
    "<method name=\"MemDial\"><arg direction=\"in\" type=\"s\" "
    "name=\"memId\"/><arg direction=\"out\" type=\"(ii)\" "
    "name=\"result\"/></method>"
    "<method name=\"Redial\"><arg direction=\"out\" type=\"(ii)\" "
    "name=\"result\"/></method>"
    "<method name=\"AnswerIncomingCall\"><arg direction=\"in\" type=\"b\" "
    "name=\"accept\"/><arg direction=\"out\" type=\"(ii)\" "
    "name=\"result\"/></method>"
    "<method name=\"ReleaseActiveCall\"><arg direction=\"out\" type=\"(ii)\" "
    "name=\"result\"/></method>"
    "<method name=\"SendDtmf\"><arg direction=\"in\" type=\"y\" "
    "name=\"dtmfChar\"/><arg direction=\"out\" type=\"b\" "
    "name=\"result\"/></method>"
    "<method name=\"GetCalls\">"
    "<arg direction=\"out\" type=\"q\" name=\"callCount\"/>"
    "<arg direction=\"out\" type=\"a(qiii(si)b)\" "
    "name=\"callList\"/></method>"
    "<method name=\"GetRingState\"><arg direction=\"out\" type=\"i\" "
    "name=\"ringState\"/></method>"
    "<method name=\"SetCallWaitingEnabled\"><arg direction=\"in\" type=\"b\" "
    "name=\"enabled\"/><arg direction=\"out\" type=\"(ii)\" "
    "name=\"result\"/></method>"
    "<method name=\"GetCallWaitingEnabled\"><arg direction=\"out\" type=\"i\" "
    "name=\"enabled\"/></method>"
    "<signal name=\"CallsChanged\"><arg type=\"q\" name=\"callCount\"/>"
    "<arg type=\"a(qiii(si)b)\" name=\"calls\"/></signal>"
    "<signal name=\"CallWaitingEnabledChanged\"><arg type=\"i\" "
    "name=\"enabled\"/></signal>"
    "<signal name=\"RingStateChanged\"><arg type=\"i\" "
    "name=\"ringType\"/></signal>"
    "</interface>"
    "<interface name=\"com.contiautomotive.PhonePlugin.ThreeWayCall\">"
    "<method name=\"ReleaseSpecificCall\"><arg direction=\"in\" type=\"q\" "
    "name=\"callId\"/><arg direction=\"out\" type=\"(ii)\" "
    "name=\"result\"/></method>"
    "<method name=\"ReleaseConference\"><arg direction=\"out\" type=\"(ii)\" "
    "name=\"result\"/></method>"
    "<method name=\"ReleaseAllCalls\"><arg direction=\"out\" type=\"(ii)\" "
    "name=\"result\"/></method>"
    "<method name=\"Swap\"><arg direction=\"out\" type=\"(ii)\" "
    "name=\"result\"/></method>"
    "<method name=\"Join\"><arg direction=\"out\" type=\"(ii)\" "
    "name=\"result\"/></method>"
    "<method name=\"PrivateConsultation\"><arg direction=\"in\" type=\"q\" "
    "name=\"callID\"/><arg direction=\"out\" type=\"(ii)\" "
    "name=\"result\"/></method>"
    "<method name=\"ExplicitCallTransfer\"><arg direction=\"out\" "
    "type=\"(ii)\" name=\"result\"/></method>"
    "</interface>"
    "<interface name=\"com.contiautomotive.PhonePlugin.Apple\">"
    "<method name=\"GetSiriStatus\"><arg direction=\"out\" type=\"i\" "
    "name=\"siriStatus\"/></method>"
    "<method name=\"EnableSiriEyesFree\"><arg direction=\"in\" type=\"b\" "
    "name=\"enable\"/><arg direction=\"out\" type=\"(ii)\" "
    "name=\"result\"/></method>"
    "<signal name=\"SiriStatusChanged\"><arg type=\"i\" "
    "name=\"siriStatus\"/></signal>"
    "</interface>"
    "</node>";

static void send_and_free(pointer conn, pointer msg, const char *member,
                          const char *kind) {
    dbus_connection_send(conn, msg, 0);
    dbus_connection_flush(conn);
    dbus_message_unref(msg);
    fprintf(stderr, "NAC_PHONE_MOCK_REPLY n=%lu member=%s kind=%s\n",
            n_handled, member ? member : "?", kind ? kind : "?");
}

static void reply_string(pointer conn, pointer msg, const char *member,
                         const char *value) {
    pointer ret = dbus_message_new_method_return(msg);
    void *it[32];
    const char *p = value ? value : "";
    if (!ret) return;
    dbus_message_iter_init_append(ret, it);
    dbus_message_iter_append_basic(it, TYPE_STRING, &p);
    send_and_free(conn, ret, member, "string");
}

static void reply_int(pointer conn, pointer msg, const char *member, int v) {
    pointer ret = dbus_message_new_method_return(msg);
    void *it[32];
    if (!ret) return;
    dbus_message_iter_init_append(ret, it);
    dbus_message_iter_append_basic(it, TYPE_INT32, &v);
    send_and_free(conn, ret, member, "int");
}

static void reply_uint(pointer conn, pointer msg, const char *member,
                       uint32_t v) {
    pointer ret = dbus_message_new_method_return(msg);
    void *it[32];
    if (!ret) return;
    dbus_message_iter_init_append(ret, it);
    dbus_message_iter_append_basic(it, TYPE_UINT32, &v);
    send_and_free(conn, ret, member, "uint");
}

static void reply_bool(pointer conn, pointer msg, const char *member, int v) {
    pointer ret = dbus_message_new_method_return(msg);
    void *it[32];
    if (!ret) return;
    dbus_message_iter_init_append(ret, it);
    dbus_message_iter_append_basic(it, TYPE_BOOL, &v);
    send_and_free(conn, ret, member, "bool");
}

static void reply_empty(pointer conn, pointer msg, const char *member) {
    pointer ret = dbus_message_new_method_return(msg);
    if (!ret) return;
    send_and_free(conn, ret, member, "empty");
}

/* Plugin and Phone setters return a (ii) request-error pair; 0,0 is the
 * shipped "accepted" shape for the fixture. */
static void reply_error_pair(pointer conn, pointer msg, const char *member) {
    pointer ret = dbus_message_new_method_return(msg);
    void *it[32];
    void *st[32];
    int a = 0;
    int b = 0;
    if (!ret) return;
    dbus_message_iter_init_append(ret, it);
    dbus_message_iter_open_container(it, TYPE_STRUCT, 0, st);
    dbus_message_iter_append_basic(st, TYPE_INT32, &a);
    dbus_message_iter_append_basic(st, TYPE_INT32, &b);
    dbus_message_iter_close_container(it, st);
    send_and_free(conn, ret, member, "(ii)");
}

/* Phone.GetSubscriber -> (is) */
static void reply_subscriber(pointer conn, pointer msg, const char *member) {
    pointer ret = dbus_message_new_method_return(msg);
    void *it[32];
    void *st[32];
    int kind = 0;
    const char *name = g_name;
    if (!ret) return;
    dbus_message_iter_init_append(ret, it);
    dbus_message_iter_open_container(it, TYPE_STRUCT, 0, st);
    dbus_message_iter_append_basic(st, TYPE_INT32, &kind);
    dbus_message_iter_append_basic(st, TYPE_STRING, &name);
    dbus_message_iter_close_container(it, st);
    send_and_free(conn, ret, member, "(is)");
}

/* Audio gain -> (uuuu) */
static void reply_gain(pointer conn, pointer msg, const char *member) {
    pointer ret = dbus_message_new_method_return(msg);
    void *it[32];
    void *st[32];
    uint32_t zero = 0;
    if (!ret) return;
    dbus_message_iter_init_append(ret, it);
    dbus_message_iter_open_container(it, TYPE_STRUCT, 0, st);
    dbus_message_iter_append_basic(st, TYPE_UINT32, &zero);
    dbus_message_iter_append_basic(st, TYPE_UINT32, &zero);
    dbus_message_iter_append_basic(st, TYPE_UINT32, &zero);
    dbus_message_iter_append_basic(st, TYPE_UINT32, &zero);
    dbus_message_iter_close_container(it, st);
    send_and_free(conn, ret, member, "(uuuu)");
}

/* BasicCall.GetCalls -> q + a(qiii(si)b); the paired fixture has no calls. */
static void reply_empty_calls(pointer conn, pointer msg, const char *member) {
    pointer ret = dbus_message_new_method_return(msg);
    void *it[32];
    void *ar[32];
    uint16_t count = 0;
    if (!ret) return;
    dbus_message_iter_init_append(ret, it);
    dbus_message_iter_append_basic(it, TYPE_UINT16, &count);
    dbus_message_iter_open_container(it, TYPE_ARRAY, "(qiii(si)b)", ar);
    dbus_message_iter_close_container(it, ar);
    send_and_free(conn, ret, member, "q+a(qiii(si)b)");
}

/* org.freedesktop.DBus.Properties.GetAll -> a{sv}.
 *
 * GDBus proxy construction fetches all properties of every proxied interface;
 * without this member the proxy is never created and TelephonyService never
 * asks the plugin's own getters (app-phone run8/9 logged six GetAll calls and
 * zero aggregation). The fixture has no writable properties, so a valid empty
 * dictionary is the honest answer; all state is exposed by the interface
 * methods/signals the mock already implements. */
static void reply_empty_props(pointer conn, pointer msg, const char *member) {
    pointer ret = dbus_message_new_method_return(msg);
    void *it[32];
    void *ar[32];
    if (!ret) return;
    dbus_message_iter_init_append(ret, it);
    if (dbus_message_iter_open_container(it, TYPE_ARRAY, "{sv}", ar))
        dbus_message_iter_close_container(it, ar);
    send_and_free(conn, ret, member, "a{sv}");
}

/* Audio.GetHandsfreeActive -> ii */
static void reply_two_ints(pointer conn, pointer msg, const char *member) {
    pointer ret = dbus_message_new_method_return(msg);
    void *it[32];
    int a = 0;
    int b = 0;
    if (!ret) return;
    dbus_message_iter_init_append(ret, it);
    dbus_message_iter_append_basic(it, TYPE_INT32, &a);
    dbus_message_iter_append_basic(it, TYPE_INT32, &b);
    send_and_free(conn, ret, member, "ii");
}

static void emit_signal_int(pointer conn, const char *iface, const char *member,
                            int value);
static void emit_signal_uint(pointer conn, const char *iface,
                             const char *member, uint32_t value);
static void emit_signal_string(pointer conn, const char *iface,
                               const char *member, const char *value);

static void reply_unknown(pointer conn, pointer msg, const char *iface,
                          const char *member) {
    pointer err = dbus_message_new_error(
        msg, "org.freedesktop.DBus.Error.UnknownMethod",
        "nac phone mock: member not taught");
    n_unhandled++;
    fprintf(stderr, "NAC_PHONE_MOCK_UNHANDLED n=%lu iface=%s member=%s\n",
            n_unhandled, iface ? iface : "?", member ? member : "?");
    if (err) {
        dbus_connection_send(conn, err, 0);
        dbus_connection_flush(conn);
        dbus_message_unref(err);
    }
}

static void handle_call(pointer conn, pointer msg) {
    const char *iface = dbus_message_get_interface(msg);
    const char *member = dbus_message_get_member(msg);
    const char *sig = dbus_message_get_signature(msg);
    const char *path = dbus_message_get_path(msg);
    n_calls++;
    fprintf(stderr, "NAC_PHONE_MOCK_CALL n=%lu iface=%s member=%s sig=%s "
            "path=%s\n", n_calls, iface ? iface : "?", member ? member : "?",
            sig ? sig : "", path ? path : "?");

    if (!member) return;

    if (cstreq(member, "Introspect")) {
        n_handled++;
        reply_string(conn, msg, member, k_introspect);
        return;
    }
    if (cstreq(member, "Ping")) {
        n_handled++;
        reply_empty(conn, msg, member);
        return;
    }
    if (cstreq(member, "GetAll") && iface
        && cstreq(iface, "org.freedesktop.DBus.Properties")) {
        n_handled++;
        reply_empty_props(conn, msg, member);
        return;
    }

    /* Plugin interface: activation + connection is what makes TelephonyService
     * aggregate this plugin into its PhoneDeviceList. */
    if (cstreq(member, "GetActivation")) {
        n_handled++;
        reply_bool(conn, msg, member, g_paired ? 1 : 0);
        return;
    }
    if (cstreq(member, "SetActivation")) {
        /* The shipped contract is SetActivation(b) -> (ii).  Reading the
         * boolean is the difference between the run10/11 no-op and the real
         * provider: TelephonyService's PluginManager.SetActivation(true) is
         * forwarded here, and the app's aggregate only leaves the
         * disconnected branch once the plugin state changes and the shipped
         * ActivationChanged(int) signal is emitted. */
        void *it[32];
        int active = 0;
        n_handled++;
        if (dbus_message_iter_init(msg, it)
            && dbus_message_iter_get_arg_type(it) == TYPE_BOOL) {
            dbus_message_iter_get_basic(it, &active);
        }
        g_paired = active ? 1 : 0;
        fprintf(stderr,
                "NAC_PHONE_MOCK_SET_ACTIVATION active=%d\n", g_paired);
        reply_error_pair(conn, msg, member);
        emit_signal_int(conn, IFACE_PLUGIN, "ActivationChanged", g_paired);
        emit_signal_int(conn, IFACE_PLUGIN, "DeviceConnectionChanged",
                        g_paired ? k_device_connection_connected : 0);
        return;
    }
    if (cstreq(member, "GetDeviceConnection")) {
        n_handled++;
        reply_int(conn, msg, member,
                  g_paired ? k_device_connection_connected : 0);
        return;
    }
    if (cstreq(member, "GetPhoneType")) {
        n_handled++;
        reply_int(conn, msg, member, g_paired ? k_phone_type_bt : 0);
        return;
    }
    if (cstreq(member, "GetPhoneName")) {
        n_handled++;
        reply_string(conn, msg, member, g_name);
        return;
    }
    if (cstreq(member, "GetSupportedServices")) {
        n_handled++;
        reply_uint(conn, msg, member,
                   g_paired ? k_supported_services_voice : 0);
        return;
    }
    if (cstreq(member, "GetLastUnsolicitedError")) {
        n_handled++;
        reply_int(conn, msg, member, 0);
        return;
    }
    if (cstreq(member, "GetMacAddress")) {
        n_handled++;
        reply_string(conn, msg, member, g_mac);
        return;
    }

    /* Phone interface: the connected-screen details. */
    if (cstreq(member, "GetBattery")) {
        n_handled++;
        reply_int(conn, msg, member, g_paired ? k_battery_level : 0);
        return;
    }
    if (cstreq(member, "GetSubscriber")) {
        n_handled++;
        reply_subscriber(conn, msg, member);
        return;
    }
    if (cstreq(member, "GetModel")) {
        n_handled++;
        reply_string(conn, msg, member, g_model);
        return;
    }
    if (cstreq(member, "GetIMEI")) {
        n_handled++;
        reply_string(conn, msg, member, g_imei);
        return;
    }
    if (cstreq(member, "GetManufacturer")) {
        n_handled++;
        reply_string(conn, msg, member, g_manufacturer);
        return;
    }
    if (cstreq(member, "GetSWVersion")) {
        n_handled++;
        reply_string(conn, msg, member, g_sw_version);
        return;
    }
    if (cstreq(member, "GetServiceAvailability")) {
        n_handled++;
        reply_int(conn, msg, member, g_paired ? k_service_availability : 0);
        return;
    }
    if (cstreq(member, "GetRoamingStatus")) {
        n_handled++;
        reply_int(conn, msg, member, 0);
        return;
    }
    if (cstreq(member, "GetSignalStrength")) {
        n_handled++;
        reply_int(conn, msg, member, g_paired ? k_signal_strength : 0);
        return;
    }
    if (cstreq(member, "GetOperatorName")) {
        n_handled++;
        reply_string(conn, msg, member, g_operator);
        return;
    }
    if (cstreq(member, "GetCountryCode")) {
        n_handled++;
        reply_uint(conn, msg, member, 0);
        return;
    }
    if (cstreq(member, "SetVoiceRecognition")) {
        n_handled++;
        reply_error_pair(conn, msg, member);
        return;
    }

    /* Audio interface. */
    if (cstreq(member, "GetMircroGain") || cstreq(member, "GetSpeakerGain")) {
        n_handled++;
        reply_gain(conn, msg, member);
        return;
    }
    if (cstreq(member, "GetECNREnabled")) {
        n_handled++;
        reply_int(conn, msg, member, 0);
        return;
    }
    if (cstreq(member, "GetHandsfreeActive")) {
        n_handled++;
        reply_two_ints(conn, msg, member);
        return;
    }
    if (cstreq(member, "SetMicroGain") || cstreq(member, "SetSpeakerGain")
        || cstreq(member, "SetECNREnabled")
        || cstreq(member, "SetHandsfreeActive")
        || cstreq(member, "SetAudioActive")) {
        n_handled++;
        reply_error_pair(conn, msg, member);
        return;
    }

    /* BasicCall interface.  The fixture has no calls, so the call list is
     * empty and dial/answer actions are accepted no-ops. */
    if (cstreq(member, "GetCalls")) {
        n_handled++;
        reply_empty_calls(conn, msg, member);
        return;
    }
    if (cstreq(member, "GetRingState")
        || cstreq(member, "GetCallWaitingEnabled")) {
        n_handled++;
        reply_int(conn, msg, member, 0);
        return;
    }
    if (cstreq(member, "SendDtmf")) {
        n_handled++;
        reply_bool(conn, msg, member, 1);
        return;
    }
    if (cstreq(member, "Dial") || cstreq(member, "MemDial")
        || cstreq(member, "Redial")
        || cstreq(member, "AnswerIncomingCall")
        || cstreq(member, "ReleaseActiveCall")
        || cstreq(member, "SetCallWaitingEnabled")) {
        n_handled++;
        reply_error_pair(conn, msg, member);
        return;
    }

    /* ThreeWayCall interface. */
    if (cstreq(member, "ReleaseSpecificCall")
        || cstreq(member, "ReleaseConference")
        || cstreq(member, "ReleaseAllCalls")
        || cstreq(member, "Swap")
        || cstreq(member, "Join")
        || cstreq(member, "PrivateConsultation")
        || cstreq(member, "ExplicitCallTransfer")) {
        n_handled++;
        reply_error_pair(conn, msg, member);
        return;
    }

    /* Apple interface. */
    if (cstreq(member, "GetSiriStatus")) {
        n_handled++;
        reply_int(conn, msg, member, 0);
        return;
    }
    if (cstreq(member, "EnableSiriEyesFree")) {
        n_handled++;
        reply_error_pair(conn, msg, member);
        return;
    }

    reply_unknown(conn, msg, iface, member);
}

static void emit_signal_int(pointer conn, const char *iface, const char *member,
                            int value) {
    pointer sig = dbus_message_new_signal(PHONE_PATH, iface, member);
    void *it[32];
    if (!sig) return;
    dbus_message_iter_init_append(sig, it);
    dbus_message_iter_append_basic(it, TYPE_INT32, &value);
    dbus_connection_send(conn, sig, 0);
    dbus_connection_flush(conn);
    dbus_message_unref(sig);
    fprintf(stderr, "NAC_PHONE_MOCK_SIGNAL iface=%s member=%s value=%d\n",
            iface, member, value);
}

static void emit_signal_uint(pointer conn, const char *iface,
                             const char *member, uint32_t value) {
    pointer sig = dbus_message_new_signal(PHONE_PATH, iface, member);
    void *it[32];
    if (!sig) return;
    dbus_message_iter_init_append(sig, it);
    dbus_message_iter_append_basic(it, TYPE_UINT32, &value);
    dbus_connection_send(conn, sig, 0);
    dbus_connection_flush(conn);
    dbus_message_unref(sig);
    fprintf(stderr, "NAC_PHONE_MOCK_SIGNAL iface=%s member=%s value=%u\n",
            iface, member, value);
}

static void emit_signal_string(pointer conn, const char *iface,
                               const char *member, const char *value) {
    pointer sig = dbus_message_new_signal(PHONE_PATH, iface, member);
    void *it[32];
    const char *p = value ? value : "";
    if (!sig) return;
    dbus_message_iter_init_append(sig, it);
    dbus_message_iter_append_basic(it, TYPE_STRING, &p);
    dbus_connection_send(conn, sig, 0);
    dbus_connection_flush(conn);
    dbus_message_unref(sig);
    fprintf(stderr, "NAC_PHONE_MOCK_SIGNAL iface=%s member=%s value=%s\n",
            iface, member, p);
}

__attribute__((constructor)) static void nac_phone_mock_main(void) {
    unsigned char err[256];
    const char *mode;
    const char *v;
    pointer conn;
    int rc;
    unsigned long tick = 0;
    (void)TYPE_BYTE;

    mode = getenv("NAC_PHONE_MOCK_MODE");
    if (!mode || !*mode) mode = "paired";
    g_paired = cstreq(mode, "paired") ? 1 : 0;

    v = getenv("NAC_PHONE_MOCK_NAME"); if (v && *v) g_name = v;
    v = getenv("NAC_PHONE_MOCK_MODEL"); if (v && *v) g_model = v;
    v = getenv("NAC_PHONE_MOCK_MANUFACTURER"); if (v && *v) g_manufacturer = v;
    v = getenv("NAC_PHONE_MOCK_SW_VERSION"); if (v && *v) g_sw_version = v;
    v = getenv("NAC_PHONE_MOCK_IMEI"); if (v && *v) g_imei = v;
    v = getenv("NAC_PHONE_MOCK_OPERATOR"); if (v && *v) g_operator = v;
    v = getenv("NAC_PHONE_MOCK_MAC"); if (v && *v) g_mac = v;

    dbus_error_init(err);
    conn = dbus_bus_get(BUS_SYSTEM, err);
    if (!conn) {
        fprintf(stderr, "NAC_PHONE_MOCK_NO_BUS\n");
        return;
    }
    dbus_connection_set_exit_on_disconnect(conn, 0);
    rc = dbus_bus_request_name(conn, PHONE_NAME, 0, err);
    if (rc != DBUS_REQUEST_NAME_REPLY_PRIMARY_OWNER) {
        fprintf(stderr, "NAC_PHONE_MOCK_NAME_BUSY rc=%d\n", rc);
        if (dbus_error_is_set(err)) dbus_error_free(err);
        return;
    }
    fprintf(stderr, "NAC_PHONE_MOCK_NAME_OWNED name=%s path=%s\n", PHONE_NAME,
            PHONE_PATH);
    fprintf(stderr, "NAC_PHONE_MOCK_MODE mode=%s\n", mode);
    fprintf(stderr, "NAC_PHONE_MOCK_FIXTURE key=name value=%s\n", g_name);
    fprintf(stderr, "NAC_PHONE_MOCK_FIXTURE key=model value=%s\n", g_model);
    fprintf(stderr, "NAC_PHONE_MOCK_FIXTURE key=manufacturer value=%s\n",
            g_manufacturer);
    fprintf(stderr, "NAC_PHONE_MOCK_FIXTURE key=sw_version value=%s\n",
            g_sw_version);
    fprintf(stderr, "NAC_PHONE_MOCK_FIXTURE key=imei value=%s\n", g_imei);
    fprintf(stderr, "NAC_PHONE_MOCK_FIXTURE key=operator value=%s\n",
            g_operator);
    fprintf(stderr, "NAC_PHONE_MOCK_FIXTURE key=mac value=%s\n", g_mac);
    fprintf(stderr, "NAC_PHONE_MOCK_FIXTURE key=device_connection value=%d\n",
            g_paired ? k_device_connection_connected : 0);
    fprintf(stderr, "NAC_PHONE_MOCK_FIXTURE key=supported_services value=%u\n",
            g_paired ? k_supported_services_voice : 0);
    /* The shipped PhonePlugin interfaces carry no GDBusPropertyInfo entries
     * (tools/phone_service_contract.py parses both binaries), so an empty
     * Properties.GetAll is correct; state is exchanged by these methods and
     * signals.  Keep the count visible so a future contract change is
     * distinguishable from an unimplemented property. */
    fprintf(stderr, "NAC_PHONE_MOCK_PROPERTIES count=0\n");

    for (;;) {
        pointer msg;
        /* 200 ms poll keeps the loop responsive without spinning the guest
         * CPU.  The first TelephonyService scan and the app's startup both
         * happen in this window. */
        dbus_connection_read_write(conn, 200);
        while ((msg = dbus_connection_pop_message(conn)) != 0) {
            if (dbus_message_get_type(msg) == MSG_METHOD_CALL)
                handle_call(conn, msg);
            dbus_message_unref(msg);
        }
        tick++;
        /* Re-announce state after TelephonyService and the app connect.  This
         * is a data signal, never a rendered frame. */
        if (tick == 10 || tick == 30 || tick == 60) {
            emit_signal_int(conn, IFACE_PLUGIN, "ActivationChanged",
                            g_paired ? 1 : 0);
            emit_signal_int(conn, IFACE_PLUGIN, "DeviceConnectionChanged",
                            g_paired ? k_device_connection_connected : 0);
            emit_signal_uint(conn, IFACE_PLUGIN, "SupportedServicesChanged",
                             g_paired ? k_supported_services_voice : 0);
            if (tick == 10)
                emit_signal_string(conn, IFACE_PLUGIN, "MacAddressChanged",
                                   g_mac);
        }
    }
}
