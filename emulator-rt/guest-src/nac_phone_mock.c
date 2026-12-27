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
 *   NAC_PHONE_MOCK_BATTERY            GetBattery / BatteryChanged (0..5,
 *                                     default 3; PhoneApi BatteryLevel_0..5)
 *   NAC_PHONE_MOCK_SIGNAL             GetSignalStrength (0..5, default 4;
 *                                     PhoneApi SignalStrength_0..5)
 *   NAC_PHONE_MOCK_PHONE_TYPE         GetPhoneType (default 1; the shipped
 *                                     PhonePluginBtWrapper GetPhoneType
 *                                     handler always completes with 1)
 *   NAC_PHONE_MOCK_COUNTRY            GetCountryCode uint16 (default 0)
 *
 * STATE/SWEEP ENV (the enum values are NOT proven static - see §2/§8 of
 * notes/re/phone-telephony-contract-2026-12-07.md, so they are measured)
 *   NAC_PHONE_MOCK_DEVICE_CONNECTION  target i reported by GetDeviceConnection
 *                                     and DeviceConnectionChanged (default 3).
 *                                     PhonePluginBtWrapper stores 3 at
 *                                     +0x40 on PhoneReady (0x35108) and maps
 *                                     BT status 1 to 3 (table 0x3d69c).
 *                                     TelephonyService then remaps plugin
 *                                     values {0,1,2,3} -> {0,1,255,2}
 *                                     (0x9f820) and runs
 *                                     UpdatePluginManagerData / GetPhoneName
 *                                     only on a transition to mapped 2.
 *                                     PhoneApiLowerLayerOvip::
 *                                     sltDeviceConnectionStatusChanged @
 *                                     libphoneapi 0x37df5354 treats the
 *                                     parent/Qt enum 2 as connected.
 *                                     Reporting plugin 2 made TS store 255,
 *                                     skip GetPhoneName, and leave
 *                                     GetPhoneDeviceList name empty.
 *                                     The shipped BT plugin returns 0xff
 *                                     from GetDeviceConnection while
 *                                     inactive (PhonePluginBtWrapper
 *                                     0x2f054). Paired mode starts at 0 and
 *                                     promotes to the target only after
 *                                     GetDeviceConnection has been answered
 *                                     with 0, so TelephonyService observes a
 *                                     real 0→3 DeviceConnectionChanged edge
 *                                     and then fetches GetPhoneName.
 *                                     Promoting on the first GetAll made the
 *                                     later getter already return the
 *                                     connected value, and TelephonyService
 *                                     skipped setup ("same with the current
 *                                     one").
 *   NAC_PHONE_MOCK_TYPE_SWEEP         comma list, e.g. "0,1,2": after
 *                                     TelephonyService owns its name the
 *                                     helper re-announces
 *                                     DeviceConnectionChanged(connection)
 *                                     once per value and keeps the last one.
 *                                     Empty = no sweep (random-effects-free
 *                                     default: exactly one value).
 *   NAC_PHONE_MOCK_ACTIVATION         initial activation bool (default: 1 in
 *                                     paired, 0 in no-phone)
 *   NAC_PHONE_MOCK_PHONES             comma list of keys the ORIGINAL plugin
 *                                     form carries, e.g.
 *                                     "com.contiautomotive.PhonePlugin_BT"
 *                                     (default: empty). Answered as the
 *                                     GetPhones() -> a(si) provider method.
 *
 * Markers in the shipped PLUGIN form (never drawn): GestureModeChanged(b)
 * - what happens to the parent DeviceConnectionChanged(si) is measured in the
 * master log, not claimed here.  The mock is the plugin, not the parent
 * (notes/re/ phone-telephony-contract-2026-12-07.md §3).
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
 *   NAC_PHONE_MOCK_SIGNAL_METHOD_PRESENT iface=... member=... (a method with
 *     the signal's name exists on the same interface; that is the
 *     method/signal name clash the sweep plan is about)
 *   NAC_PHONE_MOCK_SET_ACTIVATION active=<0|1>   <- proves the parent forward
 *   NAC_PHONE_MOCK_UNKNOWN_CALLBACKS n=N iface=... member=...
 *   NAC_PHONE_MOCK_REANNOUNCE reason=owned|sweep value=<i> ...   (<- state)
 *   NAC_PHONE_MOCK_SWEEP_STEP value=<i> of=<n>
 *   NAC_PHONE_MOCK_SWEEP_DONE value=<i>
 *   NAC_PHONE_MOCK_DEVICE_LEAVE value=<i>   (ungraceful disconnect)
 *
 * vehicle_tested=false, installable=false.
 */
#ifndef NAC_PHONE_MOCK_HOST_TEST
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


#else
/* Host test: the same translation unit, transport replaced by a recorder. */
#include "phone_mock_hostdbus.h"
#endif
/* Re-announce is event-driven: a DeviceConnectionChanged edge after the
 * parent has sampled GetDeviceConnection, plus SetActivation. A 1 Hz
 * re-announce of the same value storms GetPhoneType/GetDeviceConnection
 * and TelephonyService then skips GetPhoneName (note §5.3). */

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

/* Run state shared by the constructor, the method handler and the loop. */
static int k_sweep[16];
static int g_sweep_n = 0;
static int g_sweep_i = 0;
static const char *g_phones = "";

/* Small bounded parsers: every value comes from an env knob the launcher sets,
 * so a malformed value must degrade to the shipped default instead of
 * inventing state.  No strtol here (the guest libc is only used through
 * declared symbols in this -nostdlib build). */
static int atoi_bounded(const char *p, int fallback, int lo, int hi) {
    int v = 0;
    int digits = 0;
    if (!p || !*p) return fallback;
    for (; *p; p++) {
        if (*p < '0' || *p > '9') return fallback;
        v = v * 10 + (*p - '0');
        if (++digits > 4) return fallback;
    }
    if (digits == 0 || v < lo || v > hi) return fallback;
    return v;
}

/* NAC_PHONE_MOCK_TYPE_SWEEP="0,1,2" -> values[]; returns the count (<=16). */
static int parse_list(const char *p, int *out, int cap) {
    int n = 0;
    int v = 0;
    int digits = 0;
    if (!p) return 0;
    for (;; p++) {
        if (*p >= '0' && *p <= '9') {
            v = v * 10 + (*p - '0');
            if (++digits > 3) return 0;
            continue;
        }
        if (*p == ',' || *p == 0) {
            if (digits > 0 && n < cap) out[n++] = v;
            v = 0;
            digits = 0;
            if (*p == 0) break;
            continue;
        }
        if (*p != ' ') return 0;   /* malformed: whole list refused */
    }
    return n;
}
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

/* Plugin GetDeviceConnection is not the parent/Qt enum.
 * PhonePluginBtWrapper connected value is 3 (PhoneReady 0x35108, BT
 * status map 0x3d69c). TelephonyService remaps plugin {0,1,2,3} to
 * {0,1,255,2} at 0x9f820; only mapped 2 triggers GetPhoneName.
 * libAfwPhoneFrameworkService translateDbusToQtEPhoneDeviceConnection
 * 0x3fa34 is identity on the parent value, and PhoneApi treats Qt
 * connection 2 as connected (libphoneapi 0x37df5354). The shipped BT
 * plugin returns 0xff from GetDeviceConnection while inactive
 * (PhonePluginBtWrapper 0x2f054) and always completes GetPhoneType with 1
 * (0x2f3d0). TS_Service bit 1 is the voice service. */
static const int k_device_connection_connected = 3;
static const int k_device_connection_inactive = 255;
/* Target GetDeviceConnection / DeviceConnectionChanged value once paired. */
static int g_target_connection = 3;
static int g_connection = 0;
static int g_promoted = 0;
/* GetPhoneType; shipped wrapper always answers 1. */
static int g_phone_type = 1;
static int g_battery_level = 3;
static int g_signal_strength = 4;
static uint16_t g_country_code = 0;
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

static void reply_uint16(pointer conn, pointer msg, const char *member,
                         uint16_t v) {
    pointer ret = dbus_message_new_method_return(msg);
    void *it[32];
    if (!ret) return;
    dbus_message_iter_init_append(ret, it);
    dbus_message_iter_append_basic(it, TYPE_UINT16, &v);
    send_and_free(conn, ret, member, "uint16");
}

static int reported_connection(void) {
    if (!g_paired) return k_device_connection_inactive;
    return g_connection;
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

/* GetPhones() -> a(si): one bounded struct per comma-separated key.  An
 * empty NAC_PHONE_MOCK_PHONES answers a valid EMPTY array, which is what a
 * plugin with no handset in its list says; it never invents a key. */
static void reply_string_array_pairs(pointer conn, pointer msg,
                                     const char *member, const char *keys,
                                     int active) {
    pointer ret = dbus_message_new_method_return(msg);
    void *it[32];
    void *ar[32];
    if (!ret) return;
    dbus_message_iter_init_append(ret, it);
    if (dbus_message_iter_open_container(it, TYPE_ARRAY, "(si)", ar)) {
        const char *p = keys;
        int n = 0;
        while (p && *p && n < 8) {
            char buf[128];
            int len = 0;
            const char *c = p;
            void *st[32];
            while (*c && *c != ',' && len < (int)sizeof(buf) - 1)
                buf[len++] = *c++;
            buf[len] = 0;
            if (dbus_message_iter_open_container(ar, TYPE_STRUCT, 0, st)) {
                const char *kp = buf;
                int type = active ? g_phone_type : 0;
                dbus_message_iter_append_basic(st, TYPE_STRING, &kp);
                dbus_message_iter_append_basic(st, TYPE_INT32, &type);
                dbus_message_iter_close_container(ar, st);
            }
            n++;
            p = (*c == ',') ? c + 1 : c;
        }
    }
    dbus_message_iter_close_container(it, ar);
    send_and_free(conn, ret, member, "a(si)");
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

static void announce_plugin_state(pointer conn, const char *reason, int value);

/* Paired connect edge: leave the disconnected value until TelephonyService
 * has sampled GetDeviceConnection, then raise DeviceConnectionChanged to
 * the target. TelephonyService 0x62814 / 0x52e58 run connect setup
 * (including GetPhoneName at 0x31c44) only on a transition TO mapped 2
 * (plugin value 3). A repeated DeviceConnectionChanged of the same mapped
 * value logs "the notified device connection status is the same with the
 * current one" and skips GetPhoneName. PhoneApi then never sets
 * connectedPhone, and PHONE_0004SkinLogic.qml keeps
 * PHONE_0004DisconnectedContentArea ("No phone connected."). */
static void promote_paired_connection(pointer conn) {
    if (!g_paired || g_promoted) return;
    if (g_connection == g_target_connection) {
        g_promoted = 1;
        return;
    }
    g_connection = g_target_connection;
    g_promoted = 1;
    fprintf(stderr, "NAC_PHONE_MOCK_PROMOTE connection=%d activation=%d\n",
            g_connection, g_paired);
    announce_plugin_state(conn, "connect", g_connection);
}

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
        if (!g_paired) {
            g_promoted = 0;
            g_connection = 0;
        }
        fprintf(stderr,
                "NAC_PHONE_MOCK_SET_ACTIVATION active=%d\n", g_paired);
        reply_error_pair(conn, msg, member);
        emit_signal_int(conn, IFACE_PLUGIN, "ActivationChanged", g_paired);
        if (g_paired)
            promote_paired_connection(conn);
        emit_signal_int(conn, IFACE_PLUGIN, "DeviceConnectionChanged",
                        reported_connection());
        return;
    }
    if (cstreq(member, "GetDeviceConnection")) {
        n_handled++;
        /* Answer with the current value first.  In paired mode that is 0
         * until this getter has been sampled; the 0→3 signal follows so
         * TelephonyService's OnDeviceConnectionChanged sees a real edge
         * that maps to parent connected=2. */
        reply_int(conn, msg, member, reported_connection());
        if (g_paired && !g_promoted)
            promote_paired_connection(conn);
        return;
    }
    if (cstreq(member, "GetPhoneType")) {
        n_handled++;
        /* Shipped PhonePluginBtWrapper GetPhoneType always completes with 1. */
        reply_int(conn, msg, member, g_phone_type);
        return;
    }
    /* GetPhones() -> a(si): the plugin's own list of handsets it carries.
     * Only answered for the keys NAC_PHONE_MOCK_PHONES names; empty (a valid
     * empty array) otherwise.  Pinned by the note's key-space discussion
     * (note §1) and measured, not assumed. */
    if (cstreq(member, "GetPhones")) {
        n_handled++;
        reply_string_array_pairs(conn, msg, member, g_phones, g_paired);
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
        reply_int(conn, msg, member, g_paired ? g_battery_level : 0);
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
        reply_int(conn, msg, member, g_paired ? g_signal_strength : 0);
        return;
    }
    if (cstreq(member, "GetOperatorName")) {
        n_handled++;
        reply_string(conn, msg, member, g_operator);
        return;
    }
    if (cstreq(member, "GetCountryCode")) {
        n_handled++;
        reply_uint16(conn, msg, member, g_country_code);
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

static void announce_plugin_state(pointer conn, const char *reason, int value) {
    fprintf(stderr, "NAC_PHONE_MOCK_REANNOUNCE reason=%s "
            "value=%d activation=%d sweep_left=%d\n",
            reason ? reason : "state", value, g_paired,
            (g_sweep_n > g_sweep_i) ? g_sweep_n - g_sweep_i : 0);
    emit_signal_int(conn, IFACE_PLUGIN, "ActivationChanged",
                    g_paired ? 1 : 0);
    emit_signal_int(conn, IFACE_PLUGIN, "DeviceConnectionChanged", value);
    emit_signal_uint(conn, IFACE_PLUGIN, "SupportedServicesChanged",
                     g_paired ? k_supported_services_voice : 0);
    if (g_paired) {
        emit_signal_int(conn, IFACE_PHONE, "BatteryChanged",
                        g_battery_level);
        emit_signal_int(conn, IFACE_PHONE, "SignalStrengthChanged",
                        g_signal_strength);
        emit_signal_int(conn, IFACE_PHONE, "ServiceAvailabilityChanged",
                        k_service_availability);
        emit_signal_string(conn, IFACE_PHONE, "OperatorNameChanged",
                           g_operator);
        emit_signal_string(conn, IFACE_PLUGIN, "MacAddressChanged", g_mac);
    }
}

#ifndef NAC_PHONE_MOCK_HOST_TEST
__attribute__((constructor))
#endif
static void nac_phone_mock_main(void) {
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
    /* Target connection is the enum under measurement, bounded 0..255
     * (the shipped inactive GetDeviceConnection value is 255). Paired mode
     * starts disconnected (0) and promotes to the target on the first
     * client call so TelephonyService observes an edge. */
    g_target_connection = atoi_bounded(
        getenv("NAC_PHONE_MOCK_DEVICE_CONNECTION"),
        g_paired ? k_device_connection_connected : 0, 0, 255);
    g_connection = 0;
    g_promoted = 0;
    g_phone_type = atoi_bounded(getenv("NAC_PHONE_MOCK_PHONE_TYPE"), 1, 0, 255);
    g_battery_level = atoi_bounded(getenv("NAC_PHONE_MOCK_BATTERY"), 3, 0, 5);
    g_signal_strength = atoi_bounded(getenv("NAC_PHONE_MOCK_SIGNAL"), 4, 0, 5);
    g_country_code = (uint16_t)atoi_bounded(
        getenv("NAC_PHONE_MOCK_COUNTRY"), 0, 0, 9999);
    v = getenv("NAC_PHONE_MOCK_ACTIVATION");
    if (v && *v) g_paired = atoi_bounded(v, g_paired, 0, 1);
    g_sweep_n = parse_list(getenv("NAC_PHONE_MOCK_TYPE_SWEEP"), k_sweep,
                           (int)(sizeof(k_sweep) / sizeof(k_sweep[0])));
    v = getenv("NAC_PHONE_MOCK_PHONES");
    if (v && *v) g_phones = v;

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
    fprintf(stderr, "NAC_PHONE_MOCK_PLAN device_connection=%d activation=%d "
            "type_sweep_n=%d\n", g_target_connection, g_paired, g_sweep_n);
    {
        int i;
        for (i = 0; i < g_sweep_n; i++)
            fprintf(stderr, "NAC_PHONE_MOCK_PLAN_SWEEP step=%d value=%d\n",
                    i, k_sweep[i]);
    }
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
            g_target_connection);
    fprintf(stderr, "NAC_PHONE_MOCK_FIXTURE key=activation value=%d\n",
            g_paired);
    fprintf(stderr, "NAC_PHONE_MOCK_FIXTURE key=phone_type value=%d\n",
            g_phone_type);
    fprintf(stderr, "NAC_PHONE_MOCK_FIXTURE key=battery value=%d\n",
            g_battery_level);
    fprintf(stderr, "NAC_PHONE_MOCK_FIXTURE key=signal value=%d\n",
            g_signal_strength);
    fprintf(stderr, "NAC_PHONE_MOCK_FIXTURE key=country value=%u\n",
            (unsigned)g_country_code);
    fprintf(stderr, "NAC_PHONE_MOCK_FIXTURE key=supported_services value=%u\n",
            g_paired ? k_supported_services_voice : 0);
    /* The shipped PhonePlugin interfaces carry no GDBusPropertyInfo entries
     * (tools/phone_service_contract.py parses both binaries), so an empty
     * Properties.GetAll is correct; state is exchanged by these methods and
     * signals.  Keep the count visible so a future contract change is
     * distinguishable from an unimplemented property. */
    fprintf(stderr, "NAC_PHONE_MOCK_PROPERTIES count=0\n");
    /* The stand-in emits the PLUGIN form of every signal (note §3): the
     * parent's (si) DeviceConnectionChanged is TelephonyService's own
     * re-emit, never this provider's.  Recorded so a later reader cannot
     * mistake a mock burst for the parent signal. */
    fprintf(stderr, "NAC_PHONE_MOCK_FORM member=DeviceConnectionChanged "
            "iface=%s sig=(i) parent_sig=(si) reemit=parent\n",
            IFACE_PLUGIN);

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
        /* Optional bounded sweep only.  Steady-state re-announce of an
         * unchanged DeviceConnectionChanged value is forbidden: it storms
         * the parent with GetPhoneType/GetDeviceConnection and does not
         * re-run connect setup.  Sweep steps are real state transitions. */
        if (g_paired && g_promoted && g_sweep_n > 0 && g_sweep_i <= g_sweep_n
            && tick % 5 == 0) {
            int value;
            if (g_sweep_i < g_sweep_n) {
                value = k_sweep[g_sweep_i];
                fprintf(stderr, "NAC_PHONE_MOCK_SWEEP_STEP value=%d "
                        "of=%d\n", value, g_sweep_n);
            } else {
                value = k_sweep[g_sweep_n - 1];
                fprintf(stderr, "NAC_PHONE_MOCK_SWEEP_DONE value=%d\n",
                        value);
            }
            g_connection = value;
            announce_plugin_state(conn, "sweep", value);
            if (g_sweep_i < g_sweep_n) g_sweep_i++;
            else g_sweep_i = g_sweep_n + 1; /* stop after DONE */
        }
    }
}
