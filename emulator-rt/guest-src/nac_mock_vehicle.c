/* nac_mock_vehicle.c - mock vehicle/sensor provider for the NAC Wave 4 QEMU lane.
 *
 * This is NOT UI and NOT a patch: it owns the real D-Bus names the shipped
 * stack expects and speaks the shipped sensor-framework interface, so the real
 * CarInfo / UIFwkMasterProcess / Drive / Climate processes receive mock vehicle
 * values through their normal service path.
 *
 * Interfaces implemented (from the shipped binaries / QSF DB):
 *   system bus names : com.contiautomotive.sensor
 *                      com.contiautomotive.sensorserver
 *   objects          : /com/contiautomotive/sensor
 *                      /com/contiautomotive/sensorserver
 *   iface            : com.contiautomotive.sensor.ISensorServer
 *                      (getSignals/setSignals/getHistory/registerFor/
 *                       unRegisterFor/getSensorInfo/getSensorList/
 *                       getDrivingState/getCanVersion/getControllerList,
 *                       signals newSignalNotification/sensorStateChanged/
 *                       drivingStateChanged)
 *   iface            : com.contiautomotive.sensor.ISensorConnection
 *                      (getSockAddress/getGNSSSockAddress/getSNSSockAddress)
 *   peer bus         : unix:path=/tmp/nac-sensor-bus (DBusServer)
 *                      CarInfo and libAfwSensorFwService call getSockAddress and
 *                      then QDBusConnection::connectToPeer(); the peer server
 *                      serves registerFor + newSignalNotification.
 *
 * It also kicks the real CarInfo DateTime service (SetTime) so the HMI clock
 * has a valid, advancing wall clock even without an RTC/CAN date-time frame.
 *
 * Values are injected as shipped sensor signal ids:
 *   405 external temperature, raw BSI half-degree with +40 C offset
 *       (raw = C*2 + 80; the shipped CExtTemperature converts it with
 *        (raw - 80) * 5 = tenths C, so raw 117 == 18.5 C) -> master status line
 *   571..577 units/language/ambiance, 734..740 clock fields
 * A function-local signal table (below) is the single place to change values.
 *
 * Built -nostdlib as an LD_PRELOAD .so (same ABI pattern as libNacRegReply.so),
 * preloaded into /bin/busybox sleep; the constructor runs the server and never
 * returns. No guest file is modified. Env:
 *   NAC_MOCK_VEHICLE_SECS      lifetime (default 36000)
 *   NAC_MOCK_VEHICLE_SIGNALS   extra "id=value,id=v1.v2.v3" overrides
 *                              (one byte, or a multi-byte payload)
 *   NAC_MOCK_EXT_TEMP_RAW      raw byte for sensor 405 (default 185, the
 *                              historical value; the shipped master computes
 *                              (raw-80)*5 tenths, so 117 = 18.5 C and 185 =
 *                              52.5 C; 0..250 is valid, >250 = unavailable)
 *   NAC_MOCK_BSI_CLOCK         1 = pack the 5-byte BSI clock frame (ann_yy,
 *                              month, day, hour, minute) into the clock ids
 *   NAC_MOCK_BSI_CLOCK_IDS     ids that carry that frame (default
 *                              735,737,738,739,740 - CarInfo's own
 *                              SIG_ID_*_HORLOGE_REP names; a sweep overrides)
 *   NAC_MOCK_VEHICLE_TAGIDS    1 = every id a client registers gets the value
 *                              of its position in that registration (1..n), so
 *                              "Received signal <NAME> with value: k" in the
 *                              app log measures the id -> signal map
 *   NAC_MOCK_VEHICLE_CLOCK     0 disables CarInfo SetTime kick (default 1)
 *   NAC_MOCK_VEHICLE_POWERTRAIN auto|ice|bev|phev|hev (default auto)
 *   NAC_MOCK_VEHICLE_VERBOSE   1 logs every handled call (default 0)
 *   NAC_MOCK_CLOCK_OWNED_KICKS bounded SetTime re-kicks after CarInfo owns the
 *                              name (default 6; 0 disables)
 *   NAC_MOCK_CLOCK_OWNED_EVERY_MS spacing of those re-kicks (default 30000)
 *   NAC_MOCK_VEHICLE_SENSOR_RENAME  1 = ext-temp run7 knob R-a: once, AFTER the
 *                              real master owns org.ovip.uifwk, ReleaseName +
 *                              RequestName com.contiautomotive.sensor so the
 *                              master's ServiceWatcher sees one real
 *                              serviceRemoved+serviceAdded and re-emits
 *                              sgnInterfaceChanged (notes/re/
 *                              exttemp-master-sensorplane-2026-12-07.md §7).
 *                              Default 0 = never fires; the default path is
 *                              unchanged. The name is only re-requested when
 *                              the mock (or whichever owner exists) is the
 *                              current holder; a foreign owner is reported and
 *                              never touched.
 *   NAC_MOCK_VEHICLE_PEER_RELISTEN  1 = R-b secondary (default 0): unlink the
 *                              peer socket before dbus_server_listen and let a
 *                              second helper replace a dead one from the pid
 *                              file instead of giving up (see
 *                              peer_listen_and_ready()). Default 0 keeps the
 *                              historical single listen + PEER_LISTEN_FAIL.
 *   NAC_MOCK_VEHICLE_CLIMATE_STATE  0 disables the climate order -> maintained
 *                              state -> status feedback model (default 1).
 *                              Stateful updates are logged as
 *                              NAC_MOCK_CLIMATE / NAC_MOCK_CLIMATE_STATUS.
 *   NAC_MOCK_VEHICLE_DRIVE_STATE  0 disables the Drive telemetry and
 *                              Driving-functions order -> status model
 *                              (default 1). Baseline telemetry marker:
 *                              NAC_MOCK_VEHICLE_TELEMETRY; toggles:
 *                              NAC_MOCK_DRIVE / NAC_MOCK_DRIVE_STATUS.
 *
 * Markers: NAC_MOCK_VEHICLE_*, NAC_MOCK_STATUSLINE_* and
 * NAC_MOCK_CARINFO_SIGNAL* (watch on CarInfo's DateTime signals).
 */
extern int fprintf(void *, const char *, ...);
extern int printf(const char *, ...);
typedef struct _IO_FILE FILE;
extern FILE *stderr;
extern char *getenv(const char *);
extern void *memset(void *, int, unsigned int);
extern int strcmp(const char *, const char *);
extern int strcasecmp(const char *, const char *);
extern long strtol(const char *, char **, int);
extern long time(long *);
struct tm { int tm_sec, tm_min, tm_hour, tm_mday, tm_mon, tm_year, tm_wday, tm_yday, tm_isdst; long tm_gmtoff; const char *tm_zone; };
extern struct tm *localtime_r(const long *, struct tm *);
extern int poll(void *, unsigned long, int);
extern int close(int);
extern long syscall(long, ...);
extern void _exit(int);

typedef unsigned char uint8_t;
typedef unsigned short uint16_t;
typedef int int32_t;
typedef unsigned int uint32_t;
typedef long long int64_t;
typedef unsigned long long uint64_t;
typedef void *pointer;

#include "nac_climate_state.h"
#include "nac_drive_state.h"

/* ---- libdbus-1.so.3 (1.8.13) ABI, no headers in the cross sysroot --------- */
#define DBUS_BUS_SYSTEM 1
#define DBUS_MESSAGE_TYPE_METHOD_CALL 1
#define DBUS_MESSAGE_TYPE_METHOD_RETURN 2
#define DBUS_MESSAGE_TYPE_ERROR 3
#define DBUS_MESSAGE_TYPE_SIGNAL 4
#define DBUS_TYPE_BYTE ((int)'y')
#define DBUS_TYPE_BOOLEAN ((int)'b')
#define DBUS_TYPE_INT32 ((int)'i')
#define DBUS_TYPE_UINT16 ((int)'q')
#define DBUS_TYPE_UINT32 ((int)'u')
#define DBUS_TYPE_UINT64 ((int)'t')
#define DBUS_TYPE_INT64 ((int)'x')
#define DBUS_TYPE_STRING ((int)'s')
#define DBUS_TYPE_OBJECT_PATH ((int)'o')
#define DBUS_TYPE_STRUCT ((int)'r')
#define DBUS_TYPE_ARRAY ((int)'a')
#define DBUS_TYPE_VARIANT ((int)'v')
#define DBUS_WATCH_READABLE 1

extern pointer dbus_bus_get(int, void *);
extern int dbus_bus_request_name(pointer, const char *, unsigned int, void *);
extern int dbus_bus_release_name(pointer, const char *, void *);
extern pointer dbus_bus_get_unique_name(pointer);
extern void dbus_error_init(void *);
extern int dbus_error_is_set(const void *);
extern void dbus_error_free(void *);
extern int dbus_connection_read_write(pointer, int);
extern pointer dbus_connection_pop_message(pointer);
extern pointer dbus_connection_send_with_reply_and_block(pointer, pointer, int, void *);
extern int dbus_bus_name_has_owner(pointer, const char *, void *);
extern int dbus_message_set_no_reply(pointer, int);
extern int dbus_connection_send(pointer, pointer, uint32_t *);
extern void dbus_connection_flush(pointer);
extern void dbus_message_unref(pointer);
extern pointer dbus_message_new_method_return(pointer);
extern pointer dbus_message_new_method_call(const char *, const char *, const char *, const char *);
extern pointer dbus_message_new_signal(const char *, const char *, const char *);
extern void dbus_message_iter_init_append(pointer, void *);
extern int dbus_message_iter_init(pointer, void *);
extern int dbus_message_iter_append_basic(void *, int, const void *);
extern int dbus_message_iter_open_container(void *, int, const char *, void *);
extern int dbus_message_iter_close_container(void *, void *);
extern int dbus_message_iter_get_arg_type(void *);
extern void dbus_message_iter_recurse(void *, void *);
extern int dbus_message_iter_next(void *);
extern void dbus_message_iter_get_basic(void *, void *);
extern int dbus_message_get_type(pointer);
extern const char *dbus_message_get_member(pointer);
extern const char *dbus_message_get_interface(pointer);
extern const char *dbus_message_get_path(pointer);
extern const char *dbus_message_get_signature(pointer);
extern int dbus_connection_get_unix_fd(pointer, int *);
extern int dbus_connection_get_unix_process_id(pointer, unsigned int *);
extern pointer dbus_server_listen(const char *, void *);
extern void dbus_server_disconnect(pointer);
extern void dbus_server_unref(pointer);
extern const char *dbus_server_get_address(pointer);
extern int dbus_server_set_new_connection_function(pointer, void *, void *, void *);
extern int dbus_server_set_watch_functions(pointer, void *, void *, void *, void *, void *);
extern int dbus_watch_get_enabled(pointer);
extern int dbus_watch_get_unix_fd(pointer);
extern int dbus_watch_handle(pointer, unsigned int);
extern pointer dbus_connection_ref(pointer);
extern void dbus_connection_unref(pointer);
extern int dbus_connection_get_is_connected(pointer);
extern int dbus_connection_set_route_peer_messages(pointer, int);
extern int dbus_bus_add_match(pointer, const char *, void *);

/* Opaque DBusMessageIter is <= 64 bytes; DBusError <= 32 bytes. */
typedef union { void *align[32]; unsigned char raw[256]; } nac_slot;
struct nac_error_head { const char *name; const char *message; };

#define MAX_CONNS 16
#define MAX_IDS 1024
#define MAX_WATCHES 16
#define MAX_EXTRA 128
#define SENSOR_BUS_ADDR "unix:path=/tmp/nac-sensor-bus"
#define SENSOR_OBJECT "/com/contiautomotive/sensor"
#define SENSOR_SERVER_OBJECT "/com/contiautomotive/sensorserver"
#define SENSOR_IFACE "com.contiautomotive.sensor.ISensorServer"
#define SENSOR_CONN_IFACE "com.contiautomotive.sensor.ISensorConnection"
#define CARINFO_DEST "com.contiautomotive.carinfo"
#define CARINFO_DATETIME_PATH "/com/contiautomotive/carinfo/DateTime"
#define CARINFO_DATETIME_IFACE "com.contiautomotive.carinfo.DateTime"

/* Mock clock: fixed, advancing base (2026-11-24 09:41:00 local). */
#define CLOCK_BASE_EPOCH 1795513260L /* 2026-11-24 09:41:00 UTC */

/* Extra payload bytes for one id (NAC_MOCK_VEHICLE_SIGNALS "id=v1.v2.v3"):
 * a signal struct is (id, value, "ay"), i.e. it can carry a multi-byte frame,
 * and the shipped CarInfo asks for the clock as one nBSITimestamp frame. */
struct extra_sig { int id; unsigned char value; int len; unsigned char data[16]; };
/* A value a client wrote with setSignals: (id, value, bytes) exactly as the
 * shipped TSignalList entry carries it. Kept separate from the mock's own
 * table so the next getSignals/newSignalNotification shows the client's write
 * instead of dropping it. */
struct set_sig { int id; int value; int len; unsigned char data[16]; };
struct watch_slot { pointer watch; };
struct peer_conn {
    pointer conn;
    int used;
    int is_peer;
    /* Read-only observation identity (NAC_MOCK_VEHICLE_OBSERVE=1): slot is a
     * per-run serial (a reused g_conns[] entry never changes identity mid-run)
     * and pid is the peer's own process id, resolved lazily. */
    int slot;
    int pid;
    int obs_round;    /* notify rounds seen on this connection */
    int obs_version;  /* bumped on every registration-set change */
    int obs_logged;   /* obs_version last dumped to the console */
    unsigned char registered[MAX_IDS];
    int nreg;
};

static pointer g_sys_conn;
static pointer g_server;
static struct watch_slot g_watches[MAX_WATCHES];
static int g_nwatches;
static struct peer_conn g_conns[MAX_CONNS];
static struct extra_sig g_extra[MAX_EXTRA];
static struct set_sig g_set[MAX_EXTRA];
static int g_nset;
static int g_tagids;   /* NAC_MOCK_VEHICLE_TAGIDS=1 */
static int g_nextra;
/* Opt-in observability for the push channel (B3 push-vs-pull).
 *  NAC_MOCK_VEHICLE_LOG_SENDS=1   log every newSignalNotification: which
 *                                 connection, which id, which bytes.
 *  NAC_MOCK_VEHICLE_ECHO=id=v[,v...]
 *                                 after the clients register, push a value that
 *                                 is DIFFERENT from the steady-state one on the
 *                                 chosen ids, once (and again NAC_MOCK_VEHICLE_ECHO_EVERY_MS
 *                                 later if set). "id=next" steps the steady
 *                                 value by one. The push is the same
 *                                 newSignalNotification the mock always sends;
 *                                 nothing here invents a consumer.
 *  NAC_MOCK_VEHICLE_GETS=1        rate-limited log of getSignals calls (the
 *                                 pull path) with the requested/answered ids.
 *  NAC_MOCK_VEHICLE_OBSERVE=1     read-only peer-channel observation: per
 *                                 connection the peer pid, every registerFor/
 *                                 unRegisterFor id list in full (8 ids per
 *                                 line so the console cannot truncate it),
 *                                 and each logged notify round as TWO lines:
 *                                 NAC_SENSOR_NOTIFY (the id set selected for
 *                                 this round, emitted BEFORE the send) and
 *                                 NAC_SENSOR_NOTIFY_SENT (one per path, with
 *                                 the libdbus send result). A round without
 *                                 an rc=1 SENT line must be read as
 *                                 "selected, not queued". Log-only: no
 *                                 registration, payload, value or ordering
 *                                 changes; every existing marker keeps its
 *                                 bytes and its content. Markers:
 *                                 NAC_SENSOR_PEER_CONNECT / _REGISTER /
 *                                 _NOTIFY / _NOTIFY_SENT. */
struct echo_spec { int id; int value; int used; int sent; };
#define MAX_ECHO 8
static struct echo_spec g_echo[MAX_ECHO];
static int g_necho;
static int g_log_sends;
static int g_log_gets;
/* Read-only peer observation: the mock IS the sensor server, so this is the
 * only place a client's registerFor ids and the push rounds it received can be
 * recorded honestly (a D-Bus peer socket cannot be watched by a third client).
 * Log-only: no registration, payload, value or ordering changes. */
static int g_observe;
static int g_conn_seq;
static long long g_echo_every_ms;
static long long g_last_echo_ms;
static int echo_armed(int id);
static void echo_fire(void);
static void notify_all(void);
static int clock_notify_id(int id);   /* CarInfo DateTime ids, see 734..740 */
/* Opt-in: pack the BSI clock into the clock-registration payloads. The five
 * SIG_ID_{ANNEE,MOIS,JOUR,HEURE,MINUTE}_HORLOGE_REP ids are called out by
 * CarInfo's own log strings, so those are the default set; the packed payload
 * is the same 5 bytes the shipped SensorProxy reassembles (nBSITimestamp).
 * The default set is a hypothesis the run can override
 * (NAC_MOCK_BSI_CLOCK_IDS=a,b,c) - the console decides, not this table. */
static int g_bsi_clock;
static int g_bsi_clock_ids[] = { 735, 737, 738, 739, 740 };
static int g_bsi_clock_n;
static long long g_t0_ms;
static long long g_last_notify_ms;
static long long g_last_clock_ms;
/* CarInfo DateTime push pacing. The 2 s notify round pushes every registered
 * id, and the clock/format/display-type ids (734..740) are the ones the shipped
 * CarInfo turns into a clock write plus its SystemTimeUpdated /
 * TimeFormatUpdated / DisplayTypeUpdated signals. Pushing them every round made
 * the guest write the clock every 2 s: /tmp/nac-headed-best.log (2026-12-18)
 * carried 521 NAC_MOCK_CARINFO_SIGNAL lines and 192 kernel "Time has been
 * changed" prints in ~4 minutes on the 115200 console, which is pure TCG boot
 * cost. They are now pushed once when a client registers them and then every
 * NAC_MOCK_CLOCK_NOTIFY_EVERY_MS (default 45000 = 45 s) instead of every round.
 * 0 = historical behaviour (every notify round). */
static int g_clock_notify_every_ms = 45000;
static long long g_last_clock_notify_ms;
static int g_notify_with_clock = 1;   /* 1 = this round carries 734..740 */
static int g_clock_pace_logged;
static int g_clock_kicks;
/* Post-ownership re-kick: once CarInfo owns the name the HMI has to be able to
 * see a status pulse while its DateTime client is subscribed. */
static int g_carinfo_owned;
static long long g_owned_since_ms;
static long long g_last_owned_kick_ms;
static int g_owned_kicks;
static int g_owned_kick_every_ms = 30000;
static int g_owned_kick_max = 6;
/* Ext-temp run7 knob R-a (NAC_MOCK_VEHICLE_SENSOR_RENAME, default off). The
 * master's CSensorFwkProxy only registers its sensor ids inside
 * reconnectToService, which is reached only through the QSF client's
 * sgnInterfaceChanged. One real name flap of com.contiautomotive.sensor after
 * the master owns org.ovip.uifwk makes the master's ServiceWatcher see a
 * serviceRemoved+serviceAdded pair, which is the stock reason for that signal
 * (notes/re/exttemp-master-sensorplane-2026-12-07.md §7). Fires at most once
 * and only when the master is up and the name is held by this mock. */
static int g_sensor_rename;
static int g_master_owned;
static int g_master_owner_last = -1;
static long long g_master_owner_tick_ms;
static int g_sensor_rename_state;          /* 0 = armed, 1 = done, -1 = failed */
static long long g_sensor_rename_last_ms;
static int g_sensor_rename_attempts;
static int g_peer_relisten;
/* DBusError used by peer_listen_and_ready(); file-scope so both the first
 * listen and the opt-in relisten share one place. */
static nac_slot g_peer_err;
/* B3 date/time-status pulse. CarInfo publishes DateTimeStatusUpdated only when
 * its composite status changes, and the HMI's TimeGroup subscribes long after
 * the boot burst. Toggling one clock field through the shipped sensor plane
 * makes a real status transition *after* the client is connected: the
 * per-field validator maps 0x7f to 3 (invalid) and a normal 1..N value to 1,
 * so 3->1 publishes two real status emissions. Bounded and opt-in. */
static int g_pulse_every_ms;          /* 0 = off (default)                    */
static int g_pulse_len_ms = 6000;     /* how long 0x7f is pushed             */
static int g_pulse_max = 6;
static int g_pulse_first_ms = 60000;  /* first pulse after CarInfo owns      */
static int g_pulse_field_id = 737;    /* month: 1..12 validator, 0x7f invalid */
static int g_pulse_count;
static int g_pulse_invalid;
static long long g_pulse_next_ms;
static long long g_pulse_until_ms;
static long long g_last_broker_ms;
static int g_broker_enabled = 1;
static int g_broker_rounds;
static int g_broker_max_rounds = 1;
static int g_broker_gate_attempts;
static int g_broker_gate_last_state = -1;
static int g_broker_traffic_sent;
static int g_verbose;
static int g_clock_enabled = 1;
/* CarInfo's SetTime makes the kernel print "Time has been changed" for every
 * call. On a stock-lane boot that flood (thousands of lines) starves the HMI
 * start and the serial input. A single kick at boot is enough: the guest clock
 * then free-runs, and the HMI reads it from CarInfo. Raise the count only for
 * deliberate clock-behaviour tests. */
static int g_clock_kicks_max = 1;
/* Vehicle powertrain profile (tools/vehicle_profile.py). "auto" is the
 * historical neutral mock; "ice" is the owner's car: no EV/BEV/PHEV/HEV
 * powertrain is reported, so an EV-only consumer never gets an EV signal. */
static const char *g_powertrain = "auto";
static int powertrain_is_ev(void);

struct timespec { long tv_sec; long tv_nsec; };
extern int clock_gettime(int, struct timespec *);
#define CLOCK_MONOTONIC 1

static long long mono_ms(void)
{
    struct timespec ts;
    if (clock_gettime(CLOCK_MONOTONIC, &ts) != 0) return 0;
    return (long long)ts.tv_sec * 1000LL + ts.tv_nsec / 1000000L;
}

static long mock_epoch(void)
{
    long long elapsed = g_t0_ms ? (mono_ms() - g_t0_ms) : 0;
    if (elapsed < 0) elapsed = 0;
    return CLOCK_BASE_EPOCH + (long)(elapsed / 1000LL);
}

/* ---------------------------------------------------------------- helpers */
static int cstreq(const char *a, const char *b)
{
    if (!a || !b) return 0;
    while (*a && *a == *b) { a++; b++; }
    return *a == *b;
}

static int watch_add(void *watch, void *data)
{
    (void)data;
    if (g_nwatches < MAX_WATCHES) {
        g_watches[g_nwatches++].watch = watch;
        fprintf(stderr, "NAC_MOCK_VEHICLE_WATCH_ADD fd=%d\n",
                dbus_watch_get_unix_fd(watch));
    }
    return 1;
}

static void watch_remove(void *watch, void *data)
{
    int i;
    (void)data;
    for (i = 0; i < g_nwatches; i++) {
        if (g_watches[i].watch == watch) {
            g_watches[i] = g_watches[--g_nwatches];
            return;
        }
    }
}

static void watch_toggle(void *watch, void *data) { (void)watch; (void)data; }

/* ------------------------------------------------------------- signal data */
static int g_default_signals;
static int g_climate_enabled = 1;
static int g_climate_ready;
static struct nac_climate_state g_climate;

static int climate_zones_from_env(void)
{
    const char *z = getenv("NAC_CLIMATE_ZONES");
    return (z && z[0] == '2' && z[1] == '\0') ? 2 : 1;
}

static void init_climate_state(void)
{
    nac_climate_init_zones(&g_climate, climate_zones_from_env());
    g_climate_ready = 1;
}
static int g_drive_enabled = 1;
static int g_drive_ready;
static struct nac_drive_state g_drive;

/* The 5-byte BSI clock frame: year-since-2000, month, day, hour, minute. That
 * is the order CarInfo's own SIG_ID_{ANNEE,MOIS,JOUR,HEURE,MINUTE}_HORLOGE_REP
 * strings list, and the fields SensorProxy stores before comparing them with
 * the system time (nBSITimestamp, nSysTimestamp, nDelta). */
static int bsi_clock_frame(unsigned char *buf, int max)
{
    struct tm tm;
    long base = mock_epoch();
    localtime_r(&base, &tm);
    if (max < 5) return 0;
    buf[0] = (unsigned char)(tm.tm_year + 1900 - 2000);
    buf[1] = (unsigned char)(tm.tm_mon + 1);
    buf[2] = (unsigned char)tm.tm_mday;
    buf[3] = (unsigned char)tm.tm_hour;
    buf[4] = (unsigned char)tm.tm_min;
    return 5;
}

static int bsi_clock_id(int id)
{
    int i;
    for (i = 0; i < g_bsi_clock_n; i++)
        if (g_bsi_clock_ids[i] == id) return 1;
    return 0;
}

/* Sensor 405 raw byte. The shipped CSensorFwkProxy stores the byte unchanged
 * at +0x24; CExtTemperature::SM::get_DAT_LI_EXT_TEMP accepts <=250 and
 * do_STATE_EXT_TEMP_CELSIUS converts (raw - 0x50) * 5 to tenths degC, i.e.
 * raw = C*2 + 80. 117 is 18.5 C; 185 (the historical default) is 52.5 C.
 * The default stays 185 so an unchanged lane reproduces its old input; the
 * opt-in NAC_MOCK_EXT_TEMP_RAW=117 (or NAC_MOCK_VEHICLE_SIGNALS=405=117)
 * supplies the correct byte for the temperature observation. */
#define EXT_TEMP_RAW_DEFAULT 185
static int ext_temp_raw(void)
{
    const char *env = getenv("NAC_MOCK_EXT_TEMP_RAW");
    long v;
    if (!env || !env[0]) return EXT_TEMP_RAW_DEFAULT;
    v = strtol(env, 0, 10);
    if (v < 0) v = 0;
    if (v > 255) v = 255;
    return (int)v;
}

/* One byte per id (what every historical run saw). */
static int signal_value_ex(int id, unsigned char *buf, int max);
static unsigned char signal_value(int id)
{
    unsigned char b[16];
    int n = signal_value_ex(id, b, (int)sizeof(b));
    return n > 0 ? b[0] : 0;
}

/* Full payload for an id. Extras (NAC_MOCK_VEHICLE_SIGNALS) and client writes
 * win as before; NAC_MOCK_BSI_CLOCK packs the 5-byte clock frame into every id
 * of NAC_MOCK_BSI_CLOCK_IDS so the shipped reassembly has a whole frame. */
static int signal_value_ex(int id, unsigned char *buf, int max)
{
    static int clock_ready;
    int i;
    /* The B3 echo (NAC_MOCK_VEHICLE_ECHO) has to beat every other source: an
     * extra pinned by NAC_MOCK_VEHICLE_SIGNALS or a client's own setSignals
     * write would otherwise mask the changed value and the run could not tell
     * "pushed and delivered" from "pushed a value identical to before". */
    for (i = 0; i < g_necho; i++)
        if (g_echo[i].used && g_echo[i].sent && g_echo[i].id == id) {
            if (max < 1) return 0;
            buf[0] = (unsigned char)(g_echo[i].value & 0xff);
            return 1;
        }
    for (i = 0; i < g_nextra; i++)
        if (g_extra[i].id == id) {
            int n = g_extra[i].len > 0 ? g_extra[i].len : 1;
            int j;
            if (n > max) n = max;
            for (j = 0; j < n; j++)
                buf[j] = g_extra[i].len > 0 ? g_extra[i].data[j] : g_extra[i].value;
            return n;
        }
    /* a client's own write wins over the mock's generic defaults */
    for (i = 0; i < g_nset; i++)
        if (g_set[i].id == id && g_set[i].len > 0) {
            int n = g_set[i].len > max ? max : g_set[i].len;
            int j;
            for (j = 0; j < n; j++) buf[j] = g_set[i].data[j];
            return n;
        }
    /* B3 status pulse: 0x7f is the invalid sentinel CarInfo's per-field
     * validator maps to status 3. Explicit extras/echo/setSignals above still
     * win, and the pulse only touches one clock field id. */
    if (g_pulse_invalid && id == g_pulse_field_id) {
        if (max < 1) return 0;
        buf[0] = 0x7f;
        return 1;
    }
    if (g_bsi_clock && bsi_clock_id(id)) {
        int n = bsi_clock_frame(buf, max);
        if (n > 0) { clock_ready = 1; return n; }
    }
    if (max < 1) return 0;
    switch (id) {
    case 405: buf[0] = (unsigned char)ext_temp_raw(); return 1; /* see ext_temp_raw() */
    case 571: buf[0] = 0x1f; return 1; /* units/language availability bits         */
    case 572: buf[0] = 0; return 1;   /* vehicle language (0)                     */
    case 573: buf[0] = 0; return 1;   /* distance unit (km)                       */
    case 574: buf[0] = 0; return 1;   /* consumption unit                         */
    case 575: buf[0] = 0; return 1;   /* volume unit                              */
    case 576: buf[0] = 0; return 1;   /* temperature unit: 0 = Celsius            */
    case 577: buf[0] = 0; return 1;   /* ambiance level                           */
    case 474: buf[0] = 0; return 1;   /* back panel / dark mode                   */
    case 555: buf[0] = 0; return 1;   /* privacy mode config                      */
    case 668: buf[0] = 0; return 1;   /* privacy mode value                       */
    case 734: buf[0] = 0; return 1;   /* time format: 24h                         */
    case 735: case 737: case 738: case 739: case 740: {
        struct tm tm;
        long base = mock_epoch();
        localtime_r(&base, &tm);
        clock_ready = 1;
        switch (id) {
        case 735: buf[0] = (unsigned char)(tm.tm_year + 1900 - 2000); return 1;
        case 737: buf[0] = (unsigned char)(tm.tm_mon + 1); return 1;
        case 738: buf[0] = (unsigned char)tm.tm_mday; return 1;
        case 739: buf[0] = (unsigned char)tm.tm_hour; return 1;
        default:  buf[0] = (unsigned char)tm.tm_min; return 1;
        }
    }
    case 736: buf[0] = 0; return 1;   /* clock display type                       */
    default: break;
    }
    (void)clock_ready;
    if (g_drive_enabled) {
        int dn;
        if (!g_drive_ready) {
            nac_drive_init(&g_drive, !powertrain_is_ev());
            g_drive.exterior_temp_raw = ext_temp_raw();
            g_drive_ready = 1;
        }
        dn = nac_drive_encode(&g_drive, id, buf, max);
        if (dn > 0) return dn;
    }
    /* Drive demand ids stay idle even when DRIVE_STATE is off: DEFAULT=1
     * would otherwise answer 1 for 715/733 and DriveApplication would raise
     * EV_SET_LVV_DEMAND / EV_SET_XVV_DEMAND at boot. */
    if (id == NAC_DRV_SIG_DMD_PAGE_CONS_XVV || id == NAC_DRV_SIG_XVV_PROG_REQ) {
        buf[0] = 0;
        return 1;
    }
    if (g_climate_enabled) {
        int cn;
        if (!g_climate_ready) {
            init_climate_state();
        }
        cn = nac_climate_encode(&g_climate, id, buf, max);
        if (cn > 0) return cn;
    }
    if (g_default_signals) {
        /* Opt-in diagnostic default (NAC_MOCK_VEHICLE_DEFAULT=1): any
         * registered id the mock does not model returns a plausible byte.
         * Climate/vehicle screens then have data instead of zeros. The value
         * is a mock input, not a CAN contract; explicit NAC_MOCK_VEHICLE_SIGNALS extras win. */
        buf[0] = (id >= 600 && id < 700) ? 10 : 1;
        return 1;
    }
    return 0;
}
/* ------------------------------------------------------------- broker */
#define BROKER_DEST "org.ovip.uifwk"
#define BROKER_PATH "/Public/Broker"
#define BROKER_IFACE "org.ovip.uifwk.clientbroker"
#define HMI_APP_ID "HMIInternalApplication"
#define HMI_INT_SERVICE "com.ovip.uifwk.internalApplicationService"
#define HMI_INT_PATH "/com/ovip/uifwk/internalApplicationService"
#define HMI_INT_IFACE "com.ovip.uifwk.internalApplicationService"

static pointer broker_msg(const char *member)
{
    pointer msg = dbus_message_new_method_call(BROKER_DEST, BROKER_PATH,
                                               BROKER_IFACE, member);
    if (msg) dbus_message_set_no_reply(msg, 1);
    return msg;
}

static void broker_send(pointer msg)
{
    if (!msg) return;
    dbus_connection_send(g_sys_conn, msg, 0);
    dbus_connection_flush(g_sys_conn);
    dbus_message_unref(msg);
}

static void broker_v_s(const char *member, const char *value, const char *tag)
{
    pointer msg = broker_msg(member);
    nac_slot it, var;
    if (!msg) return;
    dbus_message_iter_init_append(msg, &it);
    if (dbus_message_iter_open_container(&it, DBUS_TYPE_VARIANT, "s", &var)) {
        dbus_message_iter_append_basic(&var, DBUS_TYPE_STRING, &value);
        dbus_message_iter_close_container(&it, &var);
    }
    broker_send(msg);
    fprintf(stderr, "NAC_MOCK_BROKER_%s\n", tag);
}

static void broker_start_session(void)
{
    pointer msg = broker_msg("sltStartSession");
    nac_slot it, var;
    const char *app = HMI_APP_ID;
    const char *name = "HmiSessionState";
    const char *base = "HmiSessionState";
    uint32_t is_internal = 1; /* dbus_bool_t */
    if (!msg) return;
    dbus_message_iter_init_append(msg, &it);
    if (dbus_message_iter_open_container(&it, DBUS_TYPE_VARIANT, "s", &var)) {
        dbus_message_iter_append_basic(&var, DBUS_TYPE_STRING, &app);
        dbus_message_iter_close_container(&it, &var);
    }
    dbus_message_iter_append_basic(&it, DBUS_TYPE_STRING, &name);
    dbus_message_iter_append_basic(&it, DBUS_TYPE_STRING, &base);
    dbus_message_iter_append_basic(&it, DBUS_TYPE_BOOLEAN, &is_internal);
    broker_send(msg);
    fprintf(stderr, "NAC_MOCK_BROKER_STARTSESSION name=HmiSessionState base=HmiSessionState\n");
}

static void broker_group(int group, const char *qml)
{
    pointer msg = broker_msg("sltAddStatusLineGroup");
    nac_slot it, var;
    const char *app = HMI_APP_ID;
    int32_t g = group;
    if (!msg) return;
    dbus_message_iter_init_append(msg, &it);
    if (dbus_message_iter_open_container(&it, DBUS_TYPE_VARIANT, "s", &var)) {
        dbus_message_iter_append_basic(&var, DBUS_TYPE_STRING, &app);
        dbus_message_iter_close_container(&it, &var);
    }
    dbus_message_iter_append_basic(&it, DBUS_TYPE_INT32, &g);
    dbus_message_iter_append_basic(&it, DBUS_TYPE_STRING, &qml);
    broker_send(msg);
    fprintf(stderr, "NAC_MOCK_BROKER_GROUP group=%d\n", group);
}

static void internal_group(int group)
{
    pointer msg = dbus_message_new_method_call(HMI_INT_SERVICE, HMI_INT_PATH,
                                               HMI_INT_IFACE,
                                               "sltAddStatusLineGroup");
    nac_slot it;
    int32_t g = group;
    if (!msg) return;
    dbus_message_set_no_reply(msg, 1);
    dbus_message_iter_init_append(msg, &it);
    dbus_message_iter_append_basic(&it, DBUS_TYPE_INT32, &g);
    broker_send(msg);
    fprintf(stderr, "NAC_MOCK_GROUP_INTERNAL group=%d\n", group);
}

/* Drive the stock ClientBroker registration for the HMI internal client and
 * re-deliver the time/temperature status-line groups.  The master only
 * publishes /com/ovip/afw/HmiAfwk/* after this internal-app registration
 * (notes/RE-STATUSLINE.md, notes/RE-HMIAFKW.md), so this is the visibility
 * link, not a UI substitute. */
static int name_has_owner(const char *name)
{
    pointer msg, ret;
    nac_slot err, it, data;
    const char *iface = "org.freedesktop.DBus";
    const char *path = "/org/freedesktop/DBus";
    const char *member = "NameHasOwner";
    int owned = 0;
    dbus_error_init(&err);
    msg = dbus_message_new_method_call(iface, path, iface, member);
    if (!msg) return 0;
    dbus_message_iter_init_append(msg, &it);
    dbus_message_iter_append_basic(&it, DBUS_TYPE_STRING, &name);
    ret = dbus_connection_send_with_reply_and_block(g_sys_conn, msg, 500, &err);
    dbus_message_unref(msg);
    if (ret) {
        if (dbus_message_get_type(ret) != DBUS_MESSAGE_TYPE_ERROR &&
            dbus_message_iter_init(ret, &data) &&
            dbus_message_iter_get_arg_type(&data) == DBUS_TYPE_BOOLEAN) {
            int32_t v = 0;
            dbus_message_iter_get_basic(&data, &v);
            owned = v != 0;
        }
        dbus_message_unref(ret);
    }
    if (dbus_error_is_set(&err)) dbus_error_free(&err);
    return owned;
}

/* ------------------------------------------------- ext-temp run7: sensor name */
/* Both knobs below are OFF by default. With them unset this file behaves
 * exactly as before: no ReleaseName/RequestName after startup, no unlink
 * before the peer listen, no new marker on the boot path. */

static int read_pid_file(const char *path);
static void new_peer_connection(pointer server, pointer conn, void *data);

/* Who owns com.contiautomotive.sensor right now? 1 = this mock's connection,
 * 0 = nobody, -1 = another connection. GetNameOwner returns an error when the
 * name is free (org.freedesktop.DBus.Error.NameHasNoOwner). */
static int sensor_name_owned_by_mock(void)
{
    pointer msg, ret;
    nac_slot err, it, data;
    const char *iface = "org.freedesktop.DBus";
    const char *path = "/org/freedesktop/DBus";
    const char *member = "GetNameOwner";
    const char *name = "com.contiautomotive.sensor";
    const char *mine = dbus_bus_get_unique_name(g_sys_conn);
    int owner = 0;
    dbus_error_init(&err);
    msg = dbus_message_new_method_call(iface, path, iface, member);
    if (!msg) return 0;
    dbus_message_iter_init_append(msg, &it);
    dbus_message_iter_append_basic(&it, DBUS_TYPE_STRING, &name);
    ret = dbus_connection_send_with_reply_and_block(g_sys_conn, msg, 2000, &err);
    dbus_message_unref(msg);
    if (ret) {
        if (dbus_message_get_type(ret) != DBUS_MESSAGE_TYPE_ERROR &&
            dbus_message_iter_init(ret, &data) &&
            dbus_message_iter_get_arg_type(&data) == DBUS_TYPE_STRING) {
            const char *o = 0;
            dbus_message_iter_get_basic(&data, &o);
            owner = (o && mine && cstreq(o, mine)) ? 1 : -1;
        }
        dbus_message_unref(ret);
    }
    if (dbus_error_is_set(&err)) dbus_error_free(&err);
    return owner;
}

/* A short pause between ReleaseName and RequestName. Both calls block on
 * their own reply, so ordering is already serialised; the gap exists so the
 * two bus events (NameOwnerChanged for the release, then for the acquire) are
 * distinct messages a watcher can act on in turn rather than a burst. Bounded
 * and small: it runs inside the main loop at most once per run. */
static void dither_ms(int ms)
{
    struct pollfd {
        int fd;
        short events;
        short revents;
    } fd;
    /* No nanosleep in the -nostdlib ABI list, so wait on the system-bus fd. */
    if (!dbus_connection_get_unix_fd(g_sys_conn, &fd.fd) || fd.fd < 0) return;
    fd.events = 1;
    fd.revents = 0;
    poll(&fd, 1, ms);
}

/* R-a: one name flap after the master owns org.ovip.uifwk. Called from the
 * main loop; every guard is a marker, and a foreign owner is never touched. */
static void sensor_rename_tick(long long now)
{
    int state, rc;
    const char *name = "com.contiautomotive.sensor";
    if (!g_sensor_rename || g_sensor_rename_state != 0) return;
    if (!g_master_owned) return;
    /* Bounded retries only: a name that another process owns at every
     * attempt is a lane problem, not something the mock should fight. */
    if (g_sensor_rename_attempts >= 3) {
        g_sensor_rename_state = -1;
        fprintf(stderr,
                "NAC_MOCK_VEHICLE_RENAME_FAIL reason=attempts_exhausted attempts=%d\n",
                g_sensor_rename_attempts);
        return;
    }
    if (g_sensor_rename_last_ms && now - g_sensor_rename_last_ms < 3000) return;
    g_sensor_rename_last_ms = now;
    state = sensor_name_owned_by_mock();
    if (state < 0) {
        g_sensor_rename_attempts++;
        fprintf(stderr, "NAC_MOCK_VEHICLE_RENAME_SKIP reason=owner_not_mock attempt=%d\n",
                g_sensor_rename_attempts);
        return;
    }
    if (state == 0) {
        g_sensor_rename_attempts++;
        fprintf(stderr, "NAC_MOCK_VEHICLE_RENAME_SKIP reason=no_owner attempt=%d\n",
                g_sensor_rename_attempts);
        return;
    }
    g_sensor_rename_attempts++;
    fprintf(stderr, "NAC_MOCK_VEHICLE_RENAME_BEGIN name=%s master=1 attempt=%d\n",
            name, g_sensor_rename_attempts);
    {
        nac_slot err;
        dbus_error_init(&err);
        rc = dbus_bus_release_name(g_sys_conn, name, &err);
        if (dbus_error_is_set(&err)) dbus_error_free(&err);
    }
    fprintf(stderr, "NAC_MOCK_VEHICLE_RENAME_RELEASE name=%s rc=%d\n", name, rc);
    dither_ms(400);
    {
        nac_slot err;
        dbus_error_init(&err);
        /* same flags as the ctor's first RequestName: no DO_NOT_QUEUE, no
         * REPLACE - the mock only ever takes a name nobody holds. */
        rc = dbus_bus_request_name(g_sys_conn, name, 0, &err);
        if (dbus_error_is_set(&err)) dbus_error_free(&err);
    }
    fprintf(stderr, "NAC_MOCK_VEHICLE_RENAME_REQUEST name=%s rc=%d\n", name, rc);
    if (rc != 1) {
        /* RequestName's only other stock answer for us is ALREADY_OWNER (4);
         * that means the ReleaseName did not take effect, which makes the
         * flap unobservable, so it counts as a failure for the accept rule. */
        g_sensor_rename_state = (rc == 4) ? 0 : -1;
        fprintf(stderr, "NAC_MOCK_VEHICLE_RENAME_FAIL reason=request_rc rc=%d\n", rc);
        return;
    }
    g_sensor_rename_state = 1;
    fprintf(stderr, "NAC_MOCK_VEHICLE_RENAME rc=1 name=%s once=1 after_master=1\n", name);
}

/* The master owns org.ovip.uifwk only after its init sequence; polling its
 * ownership from our own loop is the same shape as carinfo_owner_tick and
 * costs one NameHasOwner every 5 s. Logs the 0 -> 1 edge once. */
static void master_owner_tick(void)
{
    long long now = mono_ms();
    int owned;
    nac_slot err;
    if (!g_sensor_rename || !g_sys_conn) return;
    if (now - g_master_owner_tick_ms < 5000) return;
    g_master_owner_tick_ms = now;
    dbus_error_init(&err);
    owned = dbus_bus_name_has_owner(g_sys_conn, BROKER_DEST, &err);
    if (dbus_error_is_set(&err)) dbus_error_free(&err);
    if (owned == g_master_owner_last) return;
    g_master_owner_last = owned;
    g_master_owned = owned;
    fprintf(stderr, "NAC_MOCK_VEHICLE_MASTER_OWNER name=%s owned=%d\n",
            BROKER_DEST, owned);
}

/* R-b secondary (NAC_MOCK_VEHICLE_PEER_RELISTEN=1): the first listen stays
 * byte-for-byte the historical call; only a second helper (a respawn) unlinks
 * the stale socket and retries once, and only after checking the pid file of
 * the previous helper. A live previous helper is left strictly alone. */
static int peer_relisten_fallback(void)
{
    /* SENSOR_BUS_ADDR is "unix:path=/tmp/nac-sensor-bus"; the socket the
     * mock must unlink is the path part after the "unix:path=" prefix. */
    const char *pfx = "unix:path=";
    const char *path = &SENSOR_BUS_ADDR[(int)sizeof("unix:path=") - 1];
    const char *pidf = "/tmp/nac-mock-vehicle.pid";
    struct nac_error_head *eh = (struct nac_error_head *)&g_peer_err;
    int i, plen = (int)sizeof("unix:path=") - 1, ok = 1;
    int prev, alive, urc;
    extern int unlink(const char *);
    extern int getpid(void);
    extern int kill(int, int);
    for (i = 0; i < plen; i++)
        if (SENSOR_BUS_ADDR[i] != pfx[i]) ok = 0;
    if (!ok) path = SENSOR_BUS_ADDR;   /* defensive: never unlink a guessed path */
    prev = read_pid_file(pidf);
    alive = prev > 0 && prev != getpid() && kill(prev, 0) == 0;
    fprintf(stderr, "NAC_MOCK_VEHICLE_PEER_RELISTEN rc=0 err=%s prev_pid=%d alive=%d\n",
            eh->name ? eh->name : "(null)", prev, alive);
    if (alive) {
        fprintf(stderr,
                "NAC_MOCK_VEHICLE_PEER_RELISTEN_SKIP reason=previous_helper_alive pid=%d\n",
                prev);
        return 0;
    }
    urc = unlink(path);
    fprintf(stderr, "NAC_MOCK_VEHICLE_PEER_RELISTEN unlink=%s rc=%d\n", path, urc);
    dbus_error_init(&g_peer_err);
    g_server = dbus_server_listen(SENSOR_BUS_ADDR, &g_peer_err);
    fprintf(stderr, "NAC_MOCK_VEHICLE_PEER_RELISTEN rc=%d err=%s\n",
            g_server && !dbus_error_is_set(&g_peer_err) ? 1 : 0,
            dbus_error_is_set(&g_peer_err) && eh->name ? eh->name : "(null)");
    return g_server && !dbus_error_is_set(&g_peer_err);
}

static void peer_listen_and_ready(void)
{
    dbus_error_init(&g_peer_err);
    g_server = dbus_server_listen(SENSOR_BUS_ADDR, &g_peer_err);
    if ((!g_server || dbus_error_is_set(&g_peer_err)) && g_peer_relisten) {
        /* fall through to the historical failure marker when the retry fails */
        (void)peer_relisten_fallback();
    }
    if (!g_server || dbus_error_is_set(&g_peer_err)) {
        struct nac_error_head *peh = (struct nac_error_head *)&g_peer_err;
        fprintf(stderr, "NAC_MOCK_VEHICLE_PEER_LISTEN_FAIL err=%s\n",
                peh->name ? peh->name : "(null)");
        if (dbus_error_is_set(&g_peer_err)) dbus_error_free(&g_peer_err);
        return;
    }
    dbus_server_set_new_connection_function(g_server, (void *)new_peer_connection, 0, 0);
    dbus_server_set_watch_functions(g_server, (void *)watch_add, (void *)watch_remove,
                                    (void *)watch_toggle, 0, 0);
    fprintf(stderr, "NAC_MOCK_VEHICLE_PEER_READY addr=%s\n",
            dbus_server_get_address(g_server));
}

static int object_introspectable(const char *dest, const char *path)
{
    pointer msg, ret;
    nac_slot err;
    int ok = 0;
    dbus_error_init(&err);
    msg = dbus_message_new_method_call(dest, path,
                                       "org.freedesktop.DBus.Introspectable",
                                       "Introspect");
    if (!msg) return 0;
    ret = dbus_connection_send_with_reply_and_block(g_sys_conn, msg, 500, &err);
    dbus_message_unref(msg);
    if (ret) {
        if (dbus_message_get_type(ret) != DBUS_MESSAGE_TYPE_ERROR) ok = 1;
        dbus_message_unref(ret);
    }
    if (dbus_error_is_set(&err)) dbus_error_free(&err);
    return ok;
}

/* Gate: only send ClientBroker traffic after the real master owns its name,
 * serves /Public/Broker, and the HMI internal-application service is up.  The
 * HMI's own broker allocation must not be pre-empted by this mock. */
static int broker_gate(int *master, int *broker, int *hmi)
{
    *master = name_has_owner(BROKER_DEST);
    *broker = *master && object_introspectable(BROKER_DEST, BROKER_PATH);
    *hmi = name_has_owner(HMI_INT_SERVICE);
    return *master && *broker && *hmi;
}

static int read_pid_file(const char *path)
{
    int fd, n = 0, value = 0;
    char buf[32];
    extern int open(const char *, int, ...);
    extern int close(int);
    extern long read(int, void *, unsigned long);
    fd = open(path, 0);
    if (fd < 0) return 0;
    n = (int)read(fd, buf, sizeof(buf) - 1);
    close(fd);
    if (n <= 0) return 0;
    buf[n] = '\0';
    {
        int i = 0;
        while (buf[i] >= '0' && buf[i] <= '9') { value = value * 10 + (buf[i] - '0'); i++; }
    }
    return value;
}

static void kick_broker(void)
{
    const char *time_qml = "qrc:/InternalGroups/SETTINGS_0001_Group_TimeLogic_WHD.qml";
    const char *temp_qml = "qrc:/InternalGroups/SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml";
    int master_pid = read_pid_file("/tmp/nac-hmi-master.pid");
    g_broker_rounds++;
    g_broker_traffic_sent = 1;
    fprintf(stderr, "NAC_MOCK_BROKER_ROUND n=%d master_pid=%d\n",
            g_broker_rounds, master_pid);
    /* Internal-app broker sequence per RE-HMIAFKW §6:
     * allocate -> sltStartSession(..., HmiSessionState, b:1) ->
     * sltInitializationDone -> setHMIInternalAppId (key trigger) -> groups.
     * sltApplicationIdAvailable is intentionally not sent for the internal
     * app; it belongs to the AFW-registered application path. */
    broker_v_s("allocateBroker", HMI_APP_ID, "ALLOC");
    broker_start_session();
    broker_v_s("sltInitializationDone", HMI_APP_ID, "INITDONE");
    broker_v_s("setHMIInternalAppId", HMI_APP_ID, "SETID");
    broker_group(0, time_qml);
    broker_group(1, temp_qml);
    /* The stock 1-arg internal method is a deprecated log-only stub in this
     * build (disasm @0x3791ac54); still deliver once after HMI is up, but do
     * not rely on it for the QML path. */
    internal_group(0);
    internal_group(1);
    fprintf(stderr, "NAC_MOCK_BROKER_DONE n=%d master_pid=%d\n",
            g_broker_rounds, master_pid);
}

/* -------------------------------------------------------- D-Bus plumbing */
static int send_reply_empty(pointer conn, pointer call)
{
    pointer ret = dbus_message_new_method_return(call);
    if (!ret) return 0;
    if (!dbus_connection_send(conn, ret, 0)) { dbus_message_unref(ret); return 0; }
    dbus_connection_flush(conn);
    dbus_message_unref(ret);
    return 1;
}

static int send_reply_string(pointer conn, pointer call, const char *value)
{
    nac_slot it;
    pointer ret = dbus_message_new_method_return(call);
    if (!ret) return 0;
    dbus_message_iter_init_append(ret, &it);
    if (!dbus_message_iter_append_basic(&it, DBUS_TYPE_STRING, &value)) {
        dbus_message_unref(ret); return 0;
    }
    dbus_connection_send(conn, ret, 0);
    dbus_connection_flush(conn);
    dbus_message_unref(ret);
    return 1;
}

/* Append one (iiay) struct.  Values are 1-byte sensor payloads, which is the
 * shape every signal id in the shipped switch consumes (see notes/W2-*.md) -
 * except the packetised ones (the BSI clock frame CarInfo reassembles from
 * nBSITimestamp), which carry len bytes in `data`. */
static int append_signal_struct_n(nac_slot *iter, int id, int value,
                                  const unsigned char *data, int len)
{
    nac_slot st, arr;
    int32_t sid = id;
    uint8_t byte = (uint8_t)value;
    int i;
    if (len < 1) { len = 1; data = &byte; }
    if (!dbus_message_iter_open_container(iter, DBUS_TYPE_STRUCT, 0, &st)) return 0;
    if (!dbus_message_iter_append_basic(&st, DBUS_TYPE_INT32, &sid)) return 0;
    if (!dbus_message_iter_append_basic(&st, DBUS_TYPE_INT32, &value)) return 0;
    if (!dbus_message_iter_open_container(&st, DBUS_TYPE_ARRAY, "y", &arr)) return 0;
    for (i = 0; i < len; i++)
        if (!dbus_message_iter_append_basic(&arr, DBUS_TYPE_BYTE, &data[i])) return 0;
    if (!dbus_message_iter_close_container(&st, &arr)) return 0;
    if (!dbus_message_iter_close_container(iter, &st)) return 0;
    return 1;
}

/* Append the mock's current value for `id` (1 byte unless the source carries
 * a frame, e.g. NAC_MOCK_BSI_CLOCK). */
static int append_signal_current(nac_slot *iter, int id)
{
    unsigned char buf[16];
    int n = signal_value_ex(id, buf, (int)sizeof(buf));
    if (n < 1) n = 1;   /* keep the historical "registered id, zero byte" shape */
    return append_signal_struct_n(iter, id, n > 0 ? buf[0] : 0, buf, n);
}

static int append_struct_clock(nac_slot *iter)
{
    struct tm tm;
    nac_slot st;
    uint16_t year;
    uint8_t mon, day, hour, min, sec;
    long base = mock_epoch();
    localtime_r(&base, &tm);
    year = (uint16_t)(tm.tm_year + 1900);
    mon = (uint8_t)(tm.tm_mon + 1);
    day = (uint8_t)tm.tm_mday;
    hour = (uint8_t)tm.tm_hour;
    min = (uint8_t)tm.tm_min;
    sec = (uint8_t)tm.tm_sec;
    /* CarInfo's SetTime takes one bare struct argument, not a variant. Its own
     * GDBus reply to the old variant-wrapped append was
     * "Type of message, `(v)', does not match expected type `((qyyyyy))'",
     * measured in evidence/statusline-fleet-layout23 (layout23b). */
    if (!dbus_message_iter_open_container(iter, DBUS_TYPE_STRUCT, "(qyyyyy)", &st)) return 0;
    if (!dbus_message_iter_append_basic(&st, DBUS_TYPE_UINT16, &year)) return 0;
    if (!dbus_message_iter_append_basic(&st, DBUS_TYPE_BYTE, &mon)) return 0;
    if (!dbus_message_iter_append_basic(&st, DBUS_TYPE_BYTE, &day)) return 0;
    if (!dbus_message_iter_append_basic(&st, DBUS_TYPE_BYTE, &hour)) return 0;
    if (!dbus_message_iter_append_basic(&st, DBUS_TYPE_BYTE, &min)) return 0;
    if (!dbus_message_iter_append_basic(&st, DBUS_TYPE_BYTE, &sec)) return 0;
    if (!dbus_message_iter_close_container(iter, &st)) return 0;
    return 1;
}

/* Parse an incoming 'ai' into ids[]. Returns count. */
static int parse_int_array(pointer call, int *ids, int max)
{
    nac_slot it, sub;
    int n = 0;
    if (!dbus_message_iter_init(call, &it)) return 0;
    if (dbus_message_iter_get_arg_type(&it) != DBUS_TYPE_ARRAY) return 0;
    dbus_message_iter_recurse(&it, &sub);
    while (dbus_message_iter_get_arg_type(&sub) == DBUS_TYPE_INT32 && n < max) {
        int32_t v = 0;
        dbus_message_iter_get_basic(&sub, &v);
        ids[n++] = (int)v;
        if (!dbus_message_iter_next(&sub)) break;
    }
    return n;
}

/* Store one scalar signal so both getSignals and newSignalNotification return
 * it. Returns 1 when the stored value changed. */
static int store_scalar_signal(int id, int value)
{
    int i, slot = -1, changed;
    if (id < 0 || id >= MAX_IDS) return 0;
    for (i = 0; i < g_nset; i++)
        if (g_set[i].id == id) { slot = i; break; }
    if (slot < 0) {
        if (g_nset >= MAX_EXTRA) return 0;
        slot = g_nset++;
        g_set[slot].id = id;
        g_set[slot].value = 0;
        g_set[slot].len = 0;
    }
    changed = (g_set[slot].len != 1 ||
               g_set[slot].value != value ||
               g_set[slot].data[0] != (unsigned char)value);
    g_set[slot].value = value;
    g_set[slot].len = 1;
    g_set[slot].data[0] = (unsigned char)value;
    return changed;
}

/* Apply a ClimateApplication order write to the maintained climate state and
 * expose the resulting status signals on the same sensor plane the app
 * registered for. Counts any status change in changed_out so the caller's
 * notify_all() pushes the update back to the UI. */
static void climate_apply_order(int id, int had_previous, int previous,
                                int value, int *changed_out)
{
    struct nac_climate_signal out[4];
    int n, i;
    if (!g_climate_enabled) return;
    if (!g_climate_ready) {
        init_climate_state();
    }
    n = nac_climate_apply_order(&g_climate, id, previous, had_previous,
                                value, out, 4);
    if (n <= 0) return;
    for (i = 0; i < n; i++) {
        int changed = store_scalar_signal(out[i].id, out[i].value);
        if (changed && changed_out) (*changed_out)++;
        fprintf(stderr,
                "NAC_MOCK_CLIMATE_STATUS order=%d id=%d value=%d changed=%d\n",
                id, out[i].id, out[i].value, changed);
    }
    fprintf(stderr,
            "NAC_MOCK_CLIMATE order=%d value=%d ac=%d ac_max=%d auto=%d "
            "recirc=%d fan=%d temp_l=%d temp_r=%d\n",
            id, value, g_climate.ac, g_climate.ac_max, g_climate.auto_mode,
            g_climate.recirc, g_climate.fan, g_climate.temp_left,
            g_climate.temp_right);
}

/* Apply a Driving-function order write to the maintained push-LED state and
 * publish the matching status byte on the sensor plane. */
static void drive_apply_order(int id, int had_previous, int previous,
                              int value, int *changed_out)
{
    struct nac_drive_signal out[4];
    int n, i;
    (void)had_previous;
    (void)previous;
    if (!g_drive_enabled) return;
    if (!g_drive_ready) {
        nac_drive_init(&g_drive, !powertrain_is_ev());
        g_drive.exterior_temp_raw = ext_temp_raw();
        g_drive_ready = 1;
    }
    n = nac_drive_apply_order(&g_drive, id, value, out, 4);
    for (i = 0; i < n; i++) {
        int changed = store_scalar_signal(out[i].id, out[i].value);
        if (changed && changed_out) (*changed_out)++;
        fprintf(stderr,
                "NAC_MOCK_DRIVE_STATUS order=%d id=%d value=%d changed=%d\n",
                id, out[i].id, out[i].value, changed);
    }
    if (n > 0)
        fprintf(stderr, "NAC_MOCK_DRIVE order=%d value=%d changed=%d\n",
                id, value, n);
}

/* setSignals(TSignalList): the same (iiay) structs the server sends in
 * newSignalNotification. Storing them makes a write visible to the next
 * getSignals/newSignalNotification instead of being dropped; the reply stays
 * empty, exactly like the shipped server's void status. */
static int store_signal_list(pointer call, int peer_pid, int call_no, int *changed_out)
{
    nac_slot it, arr, st, sub;
    int n = 0, changed = 0;
    if (!dbus_message_iter_init(call, &it)) return 0;
    if (dbus_message_iter_get_arg_type(&it) != DBUS_TYPE_ARRAY) return 0;
    dbus_message_iter_recurse(&it, &arr);
    while (dbus_message_iter_get_arg_type(&arr) == DBUS_TYPE_STRUCT) {
        int32_t id = -1;
        int32_t value = 0;
        int len = 0, j, slot = -1, has_value = 0;
        int had_previous = 0, previous = 0;
        unsigned char bytes[16];
        dbus_message_iter_recurse(&arr, &st);
        if (dbus_message_iter_get_arg_type(&st) == DBUS_TYPE_INT32) {
            dbus_message_iter_get_basic(&st, &id);
            dbus_message_iter_next(&st);
        }
        if (dbus_message_iter_get_arg_type(&st) == DBUS_TYPE_INT32) {
            dbus_message_iter_get_basic(&st, &value);
            has_value = 1;
            dbus_message_iter_next(&st);
        }
        if (dbus_message_iter_get_arg_type(&st) == DBUS_TYPE_ARRAY) {
            unsigned char b = 0;
            dbus_message_iter_recurse(&st, &sub);
            while (dbus_message_iter_get_arg_type(&sub) == DBUS_TYPE_BYTE &&
                   len < (int)sizeof(bytes)) {
                dbus_message_iter_get_basic(&sub, &b);
                bytes[len++] = b;
                if (!dbus_message_iter_next(&sub)) break;
            }
        }
        if (id >= 0 && id < MAX_IDS) {
            for (j = 0; j < g_nset; j++)
                if (g_set[j].id == (int)id) { slot = j; break; }
            if (slot < 0 && g_nset < MAX_EXTRA) {
                slot = g_nset++;
                g_set[slot].id = (int)id;
                changed++;
            } else if (slot >= 0) {
                int diff = (has_value && g_set[slot].value != (int)value) ||
                           (g_set[slot].len != len);
                if (!diff) {
                    for (j = 0; j < len; j++)
                        if (g_set[slot].data[j] != bytes[j]) { diff = 1; break; }
                }
                if (diff) {
                    changed++;
                    /* Some Climate orders use the byte array even when the
                     * scalar is unchanged. Observe the stored bytes before
                     * replacing them, preserving absent vs zero. */
                    if (g_observe) {
                        int k;
                        for (k = 0; k < len || k < g_set[slot].len; k++) {
                            int before = k < g_set[slot].len ? g_set[slot].data[k] : -1;
                            int after = k < len ? bytes[k] : -1;
                            if (before != after)
                                fprintf(stderr, "NAC_MOCK_BYTE_CHANGE pid=%d call=%d id=%d index=%d old=%d new=%d\n",
                                        peer_pid, call_no, (int)id, k, before, after);
                        }
                    }
                    if (has_value && g_observe && g_set[slot].value != (int)value) {
                        fprintf(stderr, "NAC_MOCK_VALUE_CHANGE pid=%d call=%d id=%d old=%d new=%d\n",
                                peer_pid, call_no, (int)id, g_set[slot].value, (int)value);
                    }
                }
            }
            if (slot >= 0) {
                had_previous = g_set[slot].len > 0 || g_set[slot].value != 0;
                previous = g_set[slot].value;
                g_set[slot].value = (int)value;
                g_set[slot].len = len;
                for (j = 0; j < len; j++) g_set[slot].data[j] = bytes[j];
                climate_apply_order((int)id, had_previous, previous,
                                    has_value ? (int)value :
                                    (len > 0 ? (int)bytes[0] : 0),
                                    &changed);
                drive_apply_order((int)id, had_previous, previous,
                                  has_value ? (int)value :
                                  (len > 0 ? (int)bytes[0] : 0),
                                  &changed);
                n++;
            }
        }
        if (!dbus_message_iter_next(&arr)) break;
    }
    if (changed_out) *changed_out = changed;
    return n;
}

static struct peer_conn *conn_for(pointer conn)
{
    int i;
    for (i = 0; i < MAX_CONNS; i++)
        if (g_conns[i].used && g_conns[i].conn == conn) return &g_conns[i];
    return 0;
}

/* ---- read-only peer observation (NAC_MOCK_VEHICLE_OBSERVE=1) -------------
 * Ids are printed in SHORT chunks (8 per line). The guest console truncates
 * long lines: wave5-drive-run3c asked for 53 ids and the console kept only 24
 * (`NAC_MOCK_VEHICLE_REGISTER n=53 ... ids=346,...,758`), which is exactly the
 * evidence that was missing. Chunking keeps every id capturable. */
#define OBS_CHUNK 8

static int observe_pid(pointer conn)
{
    unsigned int pid = 0;
    if (!conn) return 0;
    if (!dbus_connection_get_unix_process_id(conn, &pid)) return 0;
    return (int)pid;
}

/* The new-connection callback can run before the peer finished authenticating,
 * when get_unix_process_id fails. Resolve lazily on first traffic and cache;
 * pid=0 means "unknown", never a guess. */
static void observe_ensure_pid(struct peer_conn *pc)
{
    if (!g_observe || !pc || pc->pid > 0) return;
    pc->pid = observe_pid(pc->conn);
}

/* One observation event, chunked. `suffix` carries the kind-specific fields
 * (on=, nreg_before=, nreg_after=, round=) so the reader can parse key=value
 * pairs position-free. */
static char *obs_put(char *o, const char *s)
{
    while (*s) *o++ = *s++;
    return o;
}

static char *obs_put_int(char *o, int v)
{
    char t[12];
    int m = 0;
    if (v <= 0) { *o++ = '0'; return o; }
    while (v > 0) { t[m++] = (char)('0' + v % 10); v /= 10; }
    while (m) *o++ = t[--m];
    return o;
}

static void observe_dump(const char *kind, struct peer_conn *pc, int n,
                         const int *ids, const char *suffix)
{
    int i, j, part = 1;
    int nparts = n > 0 ? (n + OBS_CHUNK - 1) / OBS_CHUNK : 1;
    if (n <= 0) {
        fprintf(stderr, "%s conn=%d pid=%d n=0%s part=1/1 ids=\n",
                kind, pc->slot, pc->pid, suffix);
        return;
    }
    for (i = 0; i < n; i += OBS_CHUNK) {
        fprintf(stderr, "%s conn=%d pid=%d n=%d%s part=%d/%d ids=",
                kind, pc->slot, pc->pid, n, suffix, part, nparts);
        for (j = i; j < i + OBS_CHUNK && j < n; j++)
            fprintf(stderr, "%s%d", j > i ? "," : "", ids[j]);
        fprintf(stderr, "\n");
        part++;
    }
}

static struct peer_conn *conn_add(pointer conn, int is_peer)
{
    int i;
    for (i = 0; i < MAX_CONNS; i++) {
        if (!g_conns[i].used) {
            memset(&g_conns[i], 0, sizeof(g_conns[i]));
            g_conns[i].used = 1;
            g_conns[i].conn = conn;
            g_conns[i].is_peer = is_peer;
            g_conns[i].slot = ++g_conn_seq;
            g_conns[i].pid = is_peer ? observe_pid(conn) : 0;
            dbus_connection_ref(conn);
            return &g_conns[i];
        }
    }
    return 0;
}

static void conn_remove(pointer conn)
{
    int i;
    for (i = 0; i < MAX_CONNS; i++) {
        if (g_conns[i].used && g_conns[i].conn == conn) {
            dbus_connection_unref(conn);
            g_conns[i].used = 0;
            return;
        }
    }
}

static void register_ids(struct peer_conn *pc, int *ids, int n, int on)
{
    int i;
    int nreg_before = pc ? pc->nreg : 0;
    int clock_new = 0;
    if (on && n > 0) {
        /* Which sensor ids a client asks for is the only way to see what the
         * shipped app expects (CarInfo's date/time set, the HMI clock). Print
         * one bounded line per registration call; values still come from the
         * signal table, nothing is guessed here. */
        int lim = n < 32 ? n : 32;
        fprintf(stderr, "NAC_MOCK_VEHICLE_REGISTER n=%d ids=", n);
        for (i = 0; i < lim; i++)
            fprintf(stderr, "%s%d", i ? "," : "", ids[i]);
        if (n > lim) fprintf(stderr, ",...");
        fprintf(stderr, "\n");
    }
    for (i = 0; i < n; i++) {
        int id = ids[i];
        if (id < 0 || id >= MAX_IDS) continue;
        /* A client that subscribes to the clock gets one push straight away
         * (the paced round would otherwise be up to 45 s late). Only a real
         * *new* subscription counts, so a repeated register of the same set
         * does not turn the pacing back into a 2 s flood. */
        if (on && !pc->registered[id] && clock_notify_id(id)) clock_new = 1;
        if (on && !pc->registered[id]) { pc->registered[id] = 1; pc->nreg++; }
        if (!on && pc->registered[id]) { pc->registered[id] = 0; pc->nreg--; }
        if (on && g_tagids) {
            /* Value tag = position in this registration call. The app logs
             * each received signal with its value, so the value identifies
             * the id without us guessing an enum. */
            int j, slot = -1;
            for (j = 0; j < g_nextra; j++)
                if (g_extra[j].id == id) { slot = j; break; }
            if (slot < 0 && g_nextra < MAX_EXTRA) {
                slot = g_nextra++;
                g_extra[slot].id = id;
            }
            if (slot >= 0)
                g_extra[slot].value = (unsigned char)((i + 1) & 0xff);
        }
    }
    fprintf(stderr, "NAC_MOCK_VEHICLE_REGISTER peer=%d on=%d n=%d total=%d ids=",
            pc->is_peer, on, n, pc->nreg);
    for (i = 0; i < n && i < 24; i++) fprintf(stderr, "%s%d", i ? "," : "", ids[i]);
    fprintf(stderr, "\n");
    if (pc && pc->nreg != nreg_before) pc->obs_version++;
    if (clock_new) g_last_clock_notify_ms = 0;   /* push 734..740 next round */
    if (g_observe && pc && n > 0) {
        /* nreg_* is the registered-set size around this call, so a reader can
         * tell a repeated registration (n=53, before==after) from real
         * subscription growth without inferring it from `total=`. */
        char suffix[96];
        char *o = suffix;
        observe_ensure_pid(pc);
        o = obs_put(o, " on=");
        o = obs_put_int(o, on ? 1 : 0);
        o = obs_put(o, " nreg_before=");
        o = obs_put_int(o, nreg_before);
        o = obs_put(o, " nreg_after=");
        o = obs_put_int(o, pc->nreg);
        *o = 0;
        observe_dump("NAC_SENSOR_REGISTER", pc, n, ids, suffix);
    }
    /* B3: the clients are now registered; push the changed value. Only on a
     * registration (not an unregistration) and only once per echoed id. */
    if (on)
        for (i = 0; i < n; i++)
            if (echo_armed(ids[i])) { echo_fire(); break; }
}

/* POSIX message queues backing libNavClientCommon NavMqWorker::run
 * (mq_open(queueName, O_RDONLY)). Kernel sys_mq_open takes the name without
 * the leading '/', while glibc mq_open expects the leading '/'. */
#define NAC_SYS_fchmod 94L
#define NAC_SYS_mq_open 274L
#define NAC_O_CREAT_RDWR 0x42
struct nac_mq_attr {
    long mq_flags;
    long mq_maxmsg;
    long mq_msgsize;
    long mq_curmsgs;
    long __pad[4];
};
static int g_nav_mq_init[2];

static const char *ensure_nav_mq(int is_gnss)
{
    int idx = is_gnss ? 1 : 0;
    const char *name = is_gnss ? "/nac-gnss-mq" : "/nac-sns-mq";
    if (!g_nav_mq_init[idx]) {
        g_nav_mq_init[idx] = 1;
#if defined(__arm__) && defined(__linux__)
        struct nac_mq_attr attr;
        int i;
        long fd;
        attr.mq_flags = 0;
        attr.mq_maxmsg = 10;
        attr.mq_msgsize = 256;
        attr.mq_curmsgs = 0;
        for (i = 0; i < 4; i++) attr.__pad[i] = 0;
        fd = syscall(NAC_SYS_mq_open, name + 1, NAC_O_CREAT_RDWR, 0644, &attr);
        if (fd >= 0) {
            (void)syscall(NAC_SYS_fchmod, fd, 0644);
            (void)close((int)fd);
        }
        fprintf(stderr, "NAC_MOCK_VEHICLE_NAV_MQ name=%s rc=%ld\n", name, fd);
#else
        fprintf(stderr, "NAC_MOCK_VEHICLE_NAV_MQ name=%s rc=0\n", name);
#endif
    }
    return name;
}

/* ------------------------------------------------------------- handlers */
static int handle_method(pointer conn, pointer msg)
{
    const char *iface = dbus_message_get_interface(msg);
    const char *member = dbus_message_get_member(msg);
    const char *path = dbus_message_get_path(msg);
    struct peer_conn *pc = conn_for(conn);
    int ids[256];
    int n;

    if (g_verbose)
        fprintf(stderr, "NAC_MOCK_VEHICLE_CALL conn=%s path=%s iface=%s member=%s\n",
                pc && pc->is_peer ? "peer" : "sys",
                path ? path : "?", iface ? iface : "?", member ? member : "?");

    if (!member) return 0;

    /* ---- ISensorConnection socket-address methods (system bus) --------- */
    if (cstreq(member, "getSockAddress")) {
        fprintf(stderr, "NAC_MOCK_VEHICLE_SOCKADDR addr=%s\n",
                dbus_server_get_address(g_server));
        return send_reply_string(conn, msg, dbus_server_get_address(g_server));
    }
    if (cstreq(member, "getGNSSSockAddress") || cstreq(member, "getSNSSockAddress")) {
        /* libNavClientCommon calls getGNSSSockAddress (3 'S') and
         * getSNSSockAddress (2 'S'), unpacking with "(@(ss))" -> "(ss)":
         * D-Bus wire signature MUST be (ss) directly (no variant wrapper). */
        int is_gnss = cstreq(member, "getGNSSSockAddress");
        const char *sock = g_server ? dbus_server_get_address(g_server) : "";
        const char *mq = ensure_nav_mq(is_gnss);
        nac_slot it, st;
        pointer ret = dbus_message_new_method_return(msg);
        if (!ret) return 0;
        fprintf(stderr, "NAC_MOCK_VEHICLE_NAV_SOCK kind=%s sock=%s mq=%s\n",
                is_gnss ? "gnss" : "sns", sock, mq);
        dbus_message_iter_init_append(ret, &it);
        if (!dbus_message_iter_open_container(&it, DBUS_TYPE_STRUCT, 0, &st) ||
            !dbus_message_iter_append_basic(&st, DBUS_TYPE_STRING, &sock) ||
            !dbus_message_iter_append_basic(&st, DBUS_TYPE_STRING, &mq) ||
            !dbus_message_iter_close_container(&it, &st)) {
            dbus_message_unref(ret);
            return 0;
        }
        dbus_connection_send(conn, ret, 0);
        dbus_connection_flush(conn);
        dbus_message_unref(ret);
        return 1;
    }

    /* ---- ISensorServer methods ---------------------------------------- */
    if (cstreq(member, "setSignals")) {
        static int set_calls;
        int changed = 0;
        observe_ensure_pid(pc);
        int written = store_signal_list(msg, pc ? pc->pid : 0, set_calls + 1, &changed);
        /* Always observable, but rate limited: the app writes continuously, so
         * log the first calls, every 50th, and any call that actually changed
         * stored state (new id or mutated value/bytes). */
        set_calls++;
        if (g_verbose || changed > 0 || set_calls <= 5 || set_calls % 50 == 0)
            fprintf(stderr,
                    "NAC_MOCK_VEHICLE_SET call=%d n=%d total=%d\n",
                    set_calls, written, g_nset);
        int rc = send_reply_empty(conn, msg);
        if (changed > 0) notify_all();
        return rc;
    }
    if (cstreq(member, "registerFor") || cstreq(member, "unRegisterFor")) {
        n = parse_int_array(msg, ids, 256);
        if (pc) register_ids(pc, ids, n, cstreq(member, "registerFor"));
        return send_reply_empty(conn, msg);
    }
    if (cstreq(member, "getSignals")) {
        nac_slot it, arr;
        pointer ret = dbus_message_new_method_return(msg);
        int i;
        static int get_calls;
        if (!ret) return 0;
        dbus_message_iter_init_append(ret, &it);
        if (!dbus_message_iter_open_container(&it, DBUS_TYPE_ARRAY, "(iiay)", &arr)) {
            dbus_message_unref(ret);
            return 0;
        }
        n = parse_int_array(msg, ids, 256);
        if (n > 0) {
            for (i = 0; i < n; i++)
                append_signal_current(&arr, ids[i]);
        } else if (pc) {
            for (i = 0; i < MAX_IDS; i++)
                if (pc->registered[i])
                    append_signal_current(&arr, i);
        }
        /* The pull path: a client that asks has to be distinguishable from a
         * client that only ever waits for a push. Bounded (first 3, then
         * every 100th) so a polling consumer cannot flood the console. */
        get_calls++;
        if (g_log_gets && (get_calls <= 3 || get_calls % 100 == 0)) {
            int lim = n > 0 ? (n < 16 ? n : 16) : 0;
            fprintf(stderr, "NAC_MOCK_VEHICLE_GETS call=%d peer=%d req=%d ids=",
                    get_calls, pc && pc->is_peer, n);
            if (lim == 0) fprintf(stderr, "(registered)");
            for (i = 0; i < lim; i++) fprintf(stderr, "%s%d", i ? "," : "", ids[i]);
            fprintf(stderr, "\n");
        }
        dbus_message_iter_close_container(&it, &arr);
        dbus_connection_send(conn, ret, 0);
        dbus_connection_flush(conn);
        dbus_message_unref(ret);
        return 1;
    }
    if (cstreq(member, "getHistory")) {
        nac_slot it, arr;
        pointer ret = dbus_message_new_method_return(msg);
        if (!ret) return 0;
        dbus_message_iter_init_append(ret, &it);
        dbus_message_iter_open_container(&it, DBUS_TYPE_ARRAY, "(iiay)", &arr);
        dbus_message_iter_close_container(&it, &arr);
        dbus_connection_send(conn, ret, 0);
        dbus_connection_flush(conn);
        dbus_message_unref(ret);
        return 1;
    }
    if (cstreq(member, "getSensorInfo")) {
        nac_slot it, st;
        int32_t a = 0, b = 0, c = 0, d = 0;
        uint16_t q = 0;
        int32_t e = 0;
        pointer ret = dbus_message_new_method_return(msg);
        if (!ret) return 0;
        dbus_message_iter_init_append(ret, &it);
        dbus_message_iter_open_container(&it, DBUS_TYPE_STRUCT, 0, &st);
        dbus_message_iter_append_basic(&st, DBUS_TYPE_INT32, &a);
        dbus_message_iter_append_basic(&st, DBUS_TYPE_INT32, &b);
        dbus_message_iter_append_basic(&st, DBUS_TYPE_INT32, &c);
        dbus_message_iter_append_basic(&st, DBUS_TYPE_INT32, &d);
        dbus_message_iter_append_basic(&st, DBUS_TYPE_UINT16, &q);
        dbus_message_iter_append_basic(&st, DBUS_TYPE_INT32, &e);
        dbus_message_iter_close_container(&it, &st);
        dbus_connection_send(conn, ret, 0);
        dbus_connection_flush(conn);
        dbus_message_unref(ret);
        return 1;
    }
    if (cstreq(member, "getSensorList") || cstreq(member, "getControllerList")) {
        nac_slot it, arr;
        pointer ret = dbus_message_new_method_return(msg);
        if (!ret) return 0;
        dbus_message_iter_init_append(ret, &it);
        dbus_message_iter_open_container(&it, DBUS_TYPE_ARRAY, "i", &arr);
        if (cstreq(member, "getSensorList")) {
            static const int32_t known[] = { 405, 571, 572, 573, 574, 575, 576,
                577, 734, 735, 736, 737, 738, 739, 740 };
            int i;
            for (i = 0; i < (int)(sizeof(known) / sizeof(known[0])); i++)
                dbus_message_iter_append_basic(&arr, DBUS_TYPE_INT32, &known[i]);
        }
        dbus_message_iter_close_container(&it, &arr);
        dbus_connection_send(conn, ret, 0);
        dbus_connection_flush(conn);
        dbus_message_unref(ret);
        return 1;
    }
    if (cstreq(member, "getDrivingState")) {
        nac_slot it;
        uint8_t state = (g_drive_ready && g_drive_enabled)
                            ? (uint8_t)(g_drive.ignition ? 1 : 0) : 1;
        pointer ret = dbus_message_new_method_return(msg);
        if (!ret) return 0;
        dbus_message_iter_init_append(ret, &it);
        dbus_message_iter_append_basic(&it, DBUS_TYPE_BYTE, &state);
        dbus_connection_send(conn, ret, 0);
        dbus_connection_flush(conn);
        dbus_message_unref(ret);
        return 1;
    }
    if (cstreq(member, "getCanVersion")) {
        nac_slot it;
        uint32_t v = 0x04350000u;
        pointer ret = dbus_message_new_method_return(msg);
        if (!ret) return 0;
        dbus_message_iter_init_append(ret, &it);
        dbus_message_iter_append_basic(&it, DBUS_TYPE_UINT32, &v);
        dbus_connection_send(conn, ret, 0);
        dbus_connection_flush(conn);
        dbus_message_unref(ret);
        return 1;
    }

    /* QtDBus introspection / properties are harmless empty replies. */
    if (cstreq(member, "GetAll") || cstreq(member, "Introspect"))
        return send_reply_empty(conn, msg);

    if (g_verbose)
        fprintf(stderr, "NAC_MOCK_VEHICLE_UNHANDLED member=%s\n", member);
    return send_reply_empty(conn, msg);
}

static void drain_conn(pointer conn)
{
    pointer msg;
    while ((msg = dbus_connection_pop_message(conn)) != 0) {
        if (dbus_message_get_type(msg) == DBUS_MESSAGE_TYPE_METHOD_CALL) {
            handle_method(conn, msg);
        } else if (dbus_message_get_type(msg) == DBUS_MESSAGE_TYPE_SIGNAL &&
                   g_sys_conn && conn == g_sys_conn) {
            /* Answered with presence only, never with a pass: whether CarInfo
             * emits SystemTimeUpdated/DateTimeStatusUpdated at all is the open
             * question behind the frozen TimeGroup status byte. */
            const char *iface = dbus_message_get_interface(msg);
            const char *member = dbus_message_get_member(msg);
            if (iface && member && cstreq(iface, CARINFO_DATETIME_IFACE)) {
                /* Bounded like the SET log: the HMI clock keeps these alive,
                 * and one line per signal flooded the UART (2026-12-12
                 * settings tour: TOUR_LOG round trips past 15 s and a
                 * shredded command echo that read as a crash line). Verbose
                 * logs all. */
                static int carinfo_sig_lines;
                carinfo_sig_lines++;
                if (g_verbose || carinfo_sig_lines <= 5
                    || carinfo_sig_lines % 50 == 0)
                    fprintf(stderr, "NAC_MOCK_CARINFO_SIGNAL member=%s path=%s sig=%s\n",
                            member, dbus_message_get_path(msg) ?
                                dbus_message_get_path(msg) : "-",
                            dbus_message_get_signature(msg) ?
                                dbus_message_get_signature(msg) : "");
            }
        }
        dbus_message_unref(msg);
    }
}

/* ----------------------------------------------------- B3 push-vs-pull probe */
/* Arm the echo: the first registered client holding an echoed id is the
 * "clients registered" the task asks for. The normal 2 s notify_all that
 * follows carries the changed value, so the push keeps being the mock's own
 * newSignalNotification path. */
static int echo_armed(int id)
{
    int i;
    for (i = 0; i < g_necho; i++)
        if (g_echo[i].used && !g_echo[i].sent && g_echo[i].id == id) return 1;
    return 0;
}

static void echo_fire(void)
{
    int i, any = 0, clients = 0;
    long long now = mono_ms();
    for (i = 0; i < MAX_CONNS; i++) if (g_conns[i].used) clients++;
    for (i = 0; i < g_necho; i++) {
        if (!g_echo[i].used || g_echo[i].sent) continue;
        g_echo[i].sent = 1;
        any = 1;
        fprintf(stderr, "NAC_MOCK_VEHICLE_ECHO_FIRE id=%d value=%d clients=%d\n",
                g_echo[i].id, g_echo[i].value & 0xff, clients);
    }
    if (!any) return;
    g_last_echo_ms = now;
    notify_all();
}

/* Is this one of the CarInfo DateTime ids (time format 734, clock frame
 * 735/737..740, clock display type 736)? Only those are paced. */
static int clock_notify_id(int id)
{
    return id == 734 || id == 736 ||
           (id >= 735 && id <= 740);
}

/* Send newSignalNotification to one connection for its registered ids.
 * Emits on both shipped object paths because the two client families use
 * /com/contiautomotive/sensor and /com/contiautomotive/sensorserver. */
static void notify_conn(pointer conn, struct peer_conn *pc)
{
    static const char *paths[2] = { SENSOR_OBJECT, SENSOR_SERVER_OBJECT };
    static int send_calls;
    int p, i;
    /* Read-only observation state for this round: `dump` selects the rounds
     * that are logged at all, and the id list is fixed BEFORE the first send
     * so the pre-send (selected) and post-send (queued) lines describe the
     * exact same set. */
    int obs_dump = 0;
    int obs_ids[MAX_IDS];
    int obs_n = 0;
    if (!pc || pc->nreg == 0) return;
    send_calls++;
    /* Observation: one line per notify round (not per id, not per path - both
     * paths carry the same set), the first round, every registration change,
     * and a 30-round (~60 s) heartbeat so a connection that never changes is
     * still visible as alive. Log-only; the pushed message is untouched. */
    if (g_observe) {
        char suffix[64];
        char *o = suffix;
        pc->obs_round++;
        obs_dump = (pc->obs_round == 1) || (pc->obs_version != pc->obs_logged) ||
                   (pc->obs_round % 30 == 0);
        if (obs_dump) {
            observe_ensure_pid(pc);
            for (i = 0; i < MAX_IDS; i++)
                if (pc->registered[i]) obs_ids[obs_n++] = i;
            o = obs_put(o, " round=");
            o = obs_put_int(o, pc->obs_round);
            o = obs_put(o, " nreg_after=");
            o = obs_put_int(o, pc->nreg);
            *o = 0;
            observe_dump("NAC_SENSOR_NOTIFY", pc, obs_n, obs_ids, suffix);
            pc->obs_logged = pc->obs_version;
        }
    }
    for (p = 0; p < 2; p++) {
        nac_slot it, arr;
        pointer sig = dbus_message_new_signal(paths[p], SENSOR_IFACE,
                                             "newSignalNotification");
        if (!sig) continue;
        dbus_message_iter_init_append(sig, &it);
        if (!dbus_message_iter_open_container(&it, DBUS_TYPE_ARRAY, "(iiay)", &arr)) {
            dbus_message_unref(sig);
            continue;
        }
        for (i = 0; i < MAX_IDS; i++) {
            if (!pc->registered[i]) continue;
            if (!g_notify_with_clock && clock_notify_id(i)) {
                if (!g_clock_pace_logged) {
                    g_clock_pace_logged = 1;
                    fprintf(stderr, "NAC_MOCK_CARINFO_PUSH_PACED every_ms=%d ids=734..740\n",
                            g_clock_notify_every_ms);
                }
                continue;
            }
            append_signal_current(&arr, i);
            /* The id list and its bytes are the only evidence that the push
             * left the mock at all; without them a silent consumer cannot be
             * told from a silent sender. Value-only, bounded (the first
             * batch of sends, then every 60th). */
            if (g_log_sends && (send_calls <= 3 || send_calls % 60 == 0)) {
                unsigned char b[16];
                int n = signal_value_ex(i, b, (int)sizeof(b));
                int j;
                fprintf(stderr, "NAC_MOCK_VEHICLE_SEND call=%d path=%s peer=%d id=%d sig=(iiay) len=%d bytes=",
                        send_calls, p ? "sensorserver" : "sensor", pc->is_peer, i, n);
                for (j = 0; j < n; j++)
                    fprintf(stderr, "%s%u", j ? "." : "", (unsigned)b[j]);
                fprintf(stderr, "\n");
            }
        }
        dbus_message_iter_close_container(&it, &arr);
        {
            /* Capture the send result: the NAC_SENSOR_NOTIFY line above is
             * emitted BEFORE the message leaves the mock (selection only), so
             * the queued/delivered distinction needs this post-send marker.
             * rc=1 means libdbus accepted the message for this connection;
             * rc=0 is logged as a failure so a reader can never count the ids
             * as queued off the selection line alone. Emitted only for the
             * rounds that got a NAC_SENSOR_NOTIFY line, so the two sets stay
             * pairable. Log-only. */
            int sret = dbus_connection_send(conn, sig, 0);
            dbus_connection_flush(conn);
            if (g_observe && obs_dump)
                fprintf(stderr, "NAC_SENSOR_NOTIFY_SENT conn=%d pid=%d round=%d path=%s rc=%d\n",
                        pc->slot, pc->pid, pc->obs_round,
                        p ? "sensorserver" : "sensor", sret ? 1 : 0);
            dbus_message_unref(sig);
        }
    }
}

static void notify_all(void)
{
    int i;
    for (i = 0; i < MAX_CONNS; i++)
        if (g_conns[i].used) notify_conn(g_conns[i].conn, &g_conns[i]);
}

/* Queue one of the CarInfo DateTime calls without waiting for a reply.
 *
 * kick_carinfo_clock() runs on the single-threaded com.contiautomotive.sensor
 * loop, and every dbus_connection_send_with_reply_and_block() there freezes
 * that whole server for the length of the timeout. Three of them at 8000 ms
 * meant an up-to-24 s stall: a DispMgrDaemon getSockAddress() that lands in
 * that window blows its stock 8000 ms budget, skips sd_notify("READY=1") and
 * leaves ovip-core-ssw-display-manager.service wedged in `activating`, which
 * blocks the entire HMI stack. None of these three calls has a reader for its
 * reply (the verbose markers are diagnostics), so fire and forget: the
 * message still reaches CarInfo, the sensor loop never blocks. */
static int kick_send_async(pointer msg)
{
    uint32_t serial = 0;
    int queued;
    dbus_message_set_no_reply(msg, 1);
    queued = dbus_connection_send(g_sys_conn, msg, &serial);
    dbus_connection_flush(g_sys_conn);
    return queued ? 1 : 0;
}

/* Call real CarInfo SetTime (variant struct (qyyyyy)). */
static void kick_carinfo_clock(void)
{
    pointer msg;
    nac_slot it;
    struct tm tm;
    long base = mock_epoch();
    struct peer_conn *pc = conn_for(g_sys_conn);
    (void)pc;
    localtime_r(&base, &tm);
    msg = dbus_message_new_method_call(CARINFO_DEST, CARINFO_DATETIME_PATH,
                                       CARINFO_DATETIME_IFACE, "SetTime");
    if (!msg) return;
    dbus_message_iter_init_append(msg, &it);
    if (append_struct_clock(&it)) {
        static int verbose = -1;
        if (verbose < 0) {
            const char *v = getenv("NAC_RT_MOCK_VERBOSE");
            verbose = (v && v[0] == '1' && !v[1]);
        }
        if (verbose) {
            /* NameHasOwner plus the SetTime reply separate 'CarInfo absent'
             * from 'CarInfo owns the name but does not answer'. */
            nac_slot nerr;
            int owned;
            dbus_error_init(&nerr);
            owned = dbus_bus_name_has_owner(g_sys_conn, CARINFO_DEST, &nerr);
            fprintf(stderr, "NAC_MOCK_STATUSLINE_CARINFO_NAME owner=%d\n", owned);
            if (dbus_error_is_set(&nerr)) dbus_error_free(&nerr);
        }
        {
            /* Non-blocking by contract: see kick_send_async(). ok=%d below is
             * "queued to libdbus", not "accepted by CarInfo" - an async send
             * has no reply to judge. */
            int queued = kick_send_async(msg);
            if (verbose) {
                fprintf(stderr,
                        "NAC_MOCK_STATUSLINE_CLOCK_SET y=%04d-%02d-%02d %02d:%02d:%02d ok=%d%s%s\n",
                        tm.tm_year + 1900, tm.tm_mon + 1, tm.tm_mday,
                        tm.tm_hour, tm.tm_min, tm.tm_sec, queued,
                        queued ? "" : " error=",
                        queued ? "" : "(not-queued)");
                if (!queued)
                    fprintf(stderr,
                            "NAC_MOCK_STATUSLINE_CLOCK_SET_MSG libdbus refused the async send\n");
                /* A successful SetTime says nothing about which signal CarInfo
                 * emitted; the marker stays so a run can still see the call was
                 * queued, now with an explicit no-reply label. */
                if (queued)
                    fprintf(stderr, "NAC_MOCK_STATUSLINE_CLOCK_SET_REPLY sig=async\n");
            }
        }
    }
    dbus_message_unref(msg);

    /* Ask the real service what status it now reports. Still a real call to the
     * shipped service (it is what makes the live DateTime client's status byte
     * available), but fire-and-forget: the reply is parsed by nobody and
     * waiting for it is exactly the stall described at kick_send_async(). */
    msg = dbus_message_new_method_call(CARINFO_DEST, CARINFO_DATETIME_PATH,
                                       CARINFO_DATETIME_IFACE, "GetDateTimeStatus");
    if (!msg) return;
    {
        int queued = kick_send_async(msg);
        static int verbose = -1;
        if (verbose < 0) {
            const char *v = getenv("NAC_RT_MOCK_VERBOSE");
            verbose = (v && v[0] == '1' && !v[1]);
        }
        if (verbose)
            fprintf(stderr, "NAC_MOCK_STATUSLINE_DATETIME_STATUS value=async sent=%d\n",
                    queued);
    }
    dbus_message_unref(msg);

    /* The DateTime widget only paints when the QSF client mirror received a
     * DateTimeStatusUpdated pulse (plugin TimeGroup::getTime reads the client
     * status byte at +0x45; with 0 it clears the availability byte at +0x44).
     * A live car pulses it on every date/time change. Ask CarInfo for the
     * status again after the SetTime attempt so the property-change path has a
     * reason to run; this stays a real call to the shipped service. */
    {
        static int verbose2 = -1;
        pointer m2;
        if (verbose2 < 0) {
            const char *v = getenv("NAC_RT_MOCK_VERBOSE");
            verbose2 = (v && v[0] == '1' && !v[1]);
        }
        m2 = dbus_message_new_method_call(CARINFO_DEST, CARINFO_DATETIME_PATH,
                                          CARINFO_DATETIME_IFACE, "CompleteDateTimeSettings");
        if (m2) {
            int queued = kick_send_async(m2);
            if (verbose2)
                fprintf(stderr, "NAC_MOCK_STATUSLINE_COMPLETE ok=%d%s%s\n",
                        queued, queued ? "" : " error=",
                        queued ? "" : "(not-queued)");
            dbus_message_unref(m2);
        }
    }
}

/* CarInfo owns com.contiautomotive.carinfo only later in the boot, and the
 * blind every-30 s kick stops mattering once the HMI is up (in practice only the
 * pre-switch_root kicks fired). Poll ownership from the main loop and kick once
 * on the 0 -> 1 transition, whatever the lifetime counters say. The check is
 * throttled and independent of the client dispatch volume, and every flip is
 * logged so a run can tell "asked too early" from "never asked". */
static int g_carinfo_owner_last = -1;
static long long g_owner_tick_ms;

static void carinfo_owner_tick(void)
{
    long long now = mono_ms();
    int owned;
    nac_slot err;
    if (!g_sys_conn) return;
    if (now - g_owner_tick_ms < 5000) return;
    g_owner_tick_ms = now;
    dbus_error_init(&err);
    owned = dbus_bus_name_has_owner(g_sys_conn, CARINFO_DEST, &err);
    if (dbus_error_is_set(&err)) dbus_error_free(&err);
    if (owned == g_carinfo_owner_last) return;
    fprintf(stderr, "NAC_MOCK_STATUSLINE_CARINFO_OWNER owner=%d prev=%d\n",
            owned, g_carinfo_owner_last);
    g_carinfo_owner_last = owned;
    g_carinfo_owned = owned;
    if (owned) {
        g_owned_since_ms = now;
        g_last_owned_kick_ms = now;
        g_owned_kicks = 0;
    }
    if (owned && g_clock_enabled) {
        /* One kick on arrival is enough for the *time value*: the guest clock
         * then free-runs and CarInfo keeps serving it. It is NOT enough for the
         * *status pulse* - the HMI's DateTime client subscribes later, so this
         * first SetTime lands before TimeGroup exists (layout24). The bounded
         * post-ownership re-kicks below cover the subscribe window. */
        kick_carinfo_clock();
        g_clock_kicks = g_clock_kicks_max;
    }
}

/* Re-kick SetTime while the HMI comes up. Every SetTime is a real call to the
 * shipped CarInfo and the only known trigger for SystemTimeUpdated. Bounded:
 * NAC_MOCK_CLOCK_OWNED_KICKS (default 6) x NAC_MOCK_CLOCK_OWNED_EVERY_MS
 * (default 30000), never before the first 180 s of ownership. */
static void carinfo_owned_kick_tick(void)
{
    long long now = mono_ms();
    if (!g_carinfo_owned || !g_clock_enabled) return;
    if (g_owned_kicks >= g_owned_kick_max) return;
    if (now - g_owned_since_ms < 180000) return;
    if (now - g_last_owned_kick_ms < g_owned_kick_every_ms) return;
    g_last_owned_kick_ms = now;
    g_owned_kicks++;
    fprintf(stderr, "NAC_MOCK_STATUSLINE_CLOCK_REKICK n=%d after_owner_s=%lld\n",
            g_owned_kicks, (now - g_owned_since_ms) / 1000);
    kick_carinfo_clock();
}

/* Drive one real DateTimeStatus transition per pulse window. The invalid phase
 * lasts g_pulse_len_ms (at least two notify rounds), then the steady valid
 * value is restored and the next pulse is scheduled. */
static void clock_status_pulse_tick(long long now)
{
    if (g_pulse_every_ms <= 0 || !g_carinfo_owned) return;
    if (g_pulse_count >= g_pulse_max && !g_pulse_invalid) return;
    if (!g_pulse_invalid) {
        if (g_pulse_next_ms == 0) g_pulse_next_ms = now + g_pulse_first_ms;
        if (now < g_pulse_next_ms) return;
        g_pulse_invalid = 1;
        g_pulse_until_ms = now + g_pulse_len_ms;
        g_pulse_count++;
        fprintf(stderr, "NAC_MOCK_CLOCK_STATUS_PULSE phase=invalid n=%d id=%d value=127\n",
                g_pulse_count, g_pulse_field_id);
        return;
    }
    if (now < g_pulse_until_ms) return;
    g_pulse_invalid = 0;
    g_pulse_next_ms = now + g_pulse_every_ms;
    fprintf(stderr, "NAC_MOCK_CLOCK_STATUS_PULSE phase=valid n=%d id=%d\n",
            g_pulse_count, g_pulse_field_id);
}

/* --------------------------------------------------------- peer server */
static void new_peer_connection(pointer server, pointer conn, void *data)
{
    (void)server; (void)data;
    dbus_connection_set_route_peer_messages(conn, 1);
    if (conn_add(conn, 1)) {
        struct peer_conn *pc = conn_for(conn);
        fprintf(stderr, "NAC_MOCK_VEHICLE_PEER_CONNECT\n");
        if (g_observe && pc)
            fprintf(stderr, "NAC_SENSOR_PEER_CONNECT conn=%d pid=%d\n",
                    pc->slot, pc->pid);
    }
}

/* --------------------------------------------------------------- ctor */
static int powertrain_is_ev(void)
{
    return !strcasecmp(g_powertrain, "bev") || !strcasecmp(g_powertrain, "phev") ||
           !strcasecmp(g_powertrain, "hev");
}

__attribute__((constructor)) static void nac_mock_vehicle_ctor(void)
{
    const char *secs_env = getenv("NAC_MOCK_VEHICLE_SECS");
    const char *clock_env = getenv("NAC_MOCK_VEHICLE_CLOCK");
    const char *broker_env = getenv("NAC_MOCK_BROKER");
    const char *rounds_env = getenv("NAC_MOCK_BROKER_ROUNDS");
    const char *verbose_env = getenv("NAC_MOCK_VEHICLE_VERBOSE");
    const char *extra_env = getenv("NAC_MOCK_VEHICLE_SIGNALS");
    const char *powertrain_env = getenv("NAC_MOCK_VEHICLE_POWERTRAIN");
    long secs = secs_env ? strtol(secs_env, 0, 10) : 36000;
    nac_slot err, it;
    const char *ename;
    long start;
    (void)it;
    if (secs <= 0) return;
    g_verbose = verbose_env && verbose_env[0] == '1';
    {
        const char *def_env = getenv("NAC_MOCK_VEHICLE_DEFAULT");
        g_default_signals = def_env && def_env[0] == '1';
    }
    {
        const char *clim_env = getenv("NAC_MOCK_VEHICLE_CLIMATE_STATE");
        g_climate_enabled = !(clim_env && clim_env[0] == '0');
    }
    {
        const char *drv_env = getenv("NAC_MOCK_VEHICLE_DRIVE_STATE");
        g_drive_enabled = !(drv_env && drv_env[0] == '0');
    }
    {
        const char *tag_env = getenv("NAC_MOCK_VEHICLE_TAGIDS");
        g_tagids = tag_env && tag_env[0] == '1';
    }
    {
        const char *obs_env = getenv("NAC_MOCK_VEHICLE_OBSERVE");
        g_observe = obs_env && obs_env[0] == '1';
    }
    if (clock_env && clock_env[0] == '0') g_clock_enabled = 0;
    {
        /* NAC_MOCK_VEHICLE_ECHO=id=v,id=v ... computed AFTER the extras load so
         * "id=next" can step whatever the steady-state value is. */
        const char *echo_env = getenv("NAC_MOCK_VEHICLE_ECHO");
        const char *ls = getenv("NAC_MOCK_VEHICLE_LOG_SENDS");
        const char *lg = getenv("NAC_MOCK_VEHICLE_GETS");
        const char *ev = getenv("NAC_MOCK_VEHICLE_ECHO_EVERY_MS");
        g_log_sends = ls && ls[0] == '1';
        g_log_gets = lg && lg[0] == '1';
        g_echo_every_ms = 0;
        if (ev && ev[0] >= '0' && ev[0] <= '9') g_echo_every_ms = strtol(ev, 0, 10);
        if (echo_env && echo_env[0]) {
            const char *p = echo_env;
            while (*p && g_necho < MAX_ECHO) {
                long id = strtol(p, (char **)&p, 10);
                long val;
                int next = 0;
                while (*p == ' ' || *p == ',') p++;
                if (*p == '=') p++;
                if (p[0] == 'n' && p[1] == 'e' && p[2] == 'x' && p[3] == 't') {
                    next = 1;
                    val = 0;
                    p += 4;
                } else {
                    val = strtol(p, (char **)&p, 10);
                }
                if (id > 0 && id < MAX_IDS) {
                    g_echo[g_necho].id = (int)id;
                    g_echo[g_necho].value = (int)(val & 0xff);
                    g_echo[g_necho].used = 1;
                    if (next) g_echo[g_necho].value = -1; /* resolved below */
                    g_necho++;
                }
                while (*p && *p != ',') p++;
                if (*p == ',') p++;
            }
        }
    }
    {
        const char *k = getenv("NAC_MOCK_VEHICLE_CLOCK_KICKS");
        if (k && k[0] >= '0' && k[0] <= '9') g_clock_kicks_max = (int)(k[0] - '0');
    }
    {
        /* DateTime push pacing (see g_clock_notify_every_ms). 0 restores the
         * historical every-round push; the guest default is 45 s. */
        const char *pn = getenv("NAC_MOCK_CLOCK_NOTIFY_EVERY_MS");
        if (pn && pn[0] >= '0' && pn[0] <= '9') {
            g_clock_notify_every_ms = (int)strtol(pn, 0, 10);
            if (g_clock_notify_every_ms < 0) g_clock_notify_every_ms = 0;
        }
    }
    {
        const char *k = getenv("NAC_MOCK_CLOCK_OWNED_KICKS");
        const char *e = getenv("NAC_MOCK_CLOCK_OWNED_EVERY_MS");
        if (k && k[0] >= '0' && k[0] <= '9') g_owned_kick_max = (int)strtol(k, 0, 10);
        if (e && e[0] >= '0' && e[0] <= '9') g_owned_kick_every_ms = (int)strtol(e, 0, 10);
    }
    {
        /* B3: bounded post-subscribe status transitions (see the globals). */
        const char *ms = getenv("NAC_MOCK_CLOCK_STATUS_PULSE_MS");
        const char *ev = getenv("NAC_MOCK_CLOCK_STATUS_PULSE_EVERY_MS");
        const char *mx = getenv("NAC_MOCK_CLOCK_STATUS_PULSE_MAX");
        const char *fi = getenv("NAC_MOCK_CLOCK_STATUS_PULSE_FIRST_MS");
        const char *fi_id = getenv("NAC_MOCK_CLOCK_STATUS_PULSE_ID");
        if (ms && ms[0] >= '0' && ms[0] <= '9') g_pulse_len_ms = (int)strtol(ms, 0, 10);
        if (ev && ev[0] >= '0' && ev[0] <= '9') g_pulse_every_ms = (int)strtol(ev, 0, 10);
        if (mx && mx[0] >= '0' && mx[0] <= '9') g_pulse_max = (int)strtol(mx, 0, 10);
        if (fi && fi[0] >= '0' && fi[0] <= '9') g_pulse_first_ms = (int)strtol(fi, 0, 10);
        if (fi_id && fi_id[0] >= '0' && fi_id[0] <= '9') g_pulse_field_id = (int)strtol(fi_id, 0, 10);
        if (g_pulse_len_ms < 4000) g_pulse_len_ms = 4000;
        if (g_pulse_max < 0) g_pulse_max = 0;
        if (g_pulse_max > 60) g_pulse_max = 60;
        if (g_pulse_every_ms > 0)
            fprintf(stderr, "NAC_MOCK_CLOCK_STATUS_PULSE armed every_ms=%d len_ms=%d "
                    "max=%d first_ms=%d id=%d\n", g_pulse_every_ms, g_pulse_len_ms,
                    g_pulse_max, g_pulse_first_ms, g_pulse_field_id);
    }
    {
        /* Ext-temp run7 knobs. Both default OFF: unset/empty/'0' keeps the
         * historical behaviour exactly (no post-start rename, single listen).
         * Any other value is reported and treated as off, so a typo cannot
         * silently turn an experiment on. */
        const char *rn = getenv("NAC_MOCK_VEHICLE_SENSOR_RENAME");
        const char *pr = getenv("NAC_MOCK_VEHICLE_PEER_RELISTEN");
        g_sensor_rename = rn && rn[0] == '1' && !rn[1];
        g_peer_relisten = pr && pr[0] == '1' && !pr[1];
        if (rn && rn[0] && !g_sensor_rename)
            fprintf(stderr, "NAC_MOCK_VEHICLE_SENSOR_RENAME_INVALID value=%s default=0\n", rn);
        if (pr && pr[0] && !g_peer_relisten)
            fprintf(stderr, "NAC_MOCK_VEHICLE_PEER_RELISTEN_INVALID value=%s default=0\n", pr);
        if (g_sensor_rename)
            fprintf(stderr,
                    "NAC_MOCK_VEHICLE_SENSOR_RENAME_ARMED name=com.contiautomotive.sensor "
                    "after_master=%s once=1\n", BROKER_DEST);
        if (g_peer_relisten)
            fprintf(stderr, "NAC_MOCK_VEHICLE_PEER_RELISTEN_ARMED addr=%s\n", SENSOR_BUS_ADDR);
    }
    if (broker_env && broker_env[0] == '0') g_broker_enabled = 0;
    if (rounds_env) g_broker_max_rounds = (int)strtol(rounds_env, 0, 10);
    if (powertrain_env && powertrain_env[0]) {
        if (!strcasecmp(powertrain_env, "ice") || !strcasecmp(powertrain_env, "bev") ||
            !strcasecmp(powertrain_env, "phev") || !strcasecmp(powertrain_env, "hev") ||
            !strcasecmp(powertrain_env, "auto"))
            g_powertrain = powertrain_env;
        else
            fprintf(stderr,
                    "NAC_MOCK_VEHICLE_POWERTRAIN_INVALID value=%s default=auto\n",
                    powertrain_env);
    }
    if (g_broker_max_rounds < 0) g_broker_max_rounds = 0;
    if (g_broker_max_rounds > 5) g_broker_max_rounds = 5;
    g_t0_ms = mono_ms();
    /* Baseline Drive/OBC telemetry and push-LED state (big-endian payloads). */
    nac_drive_init(&g_drive, !powertrain_is_ev());
    g_drive.exterior_temp_raw = ext_temp_raw();
    g_drive_ready = 1;
    init_climate_state();

    if (extra_env) {
        const char *p = extra_env;
        while (*p && g_nextra < MAX_EXTRA) {
            long id = strtol(p, (char **)&p, 10);
            long val;
            while (*p == ' ' || *p == ',') p++;
            if (*p == '=') p++;
            val = strtol(p, (char **)&p, 10);
            if (id > 0 && id < MAX_IDS) {
                g_extra[g_nextra].id = (int)id;
                g_extra[g_nextra].value = (unsigned char)(val & 0xff);
                g_extra[g_nextra].len = 0;
                /* "id=v1.v2.v3" carries a multi-byte payload (e.g. the BSI
                 * clock frame); "id=v1" stays the historical one byte. */
                if (*p == '.') {
                    int n = 1;
                    while (*p == '.' && n < (int)sizeof(g_extra[g_nextra].data)) {
                        long b;
                        p++;
                        b = strtol(p, (char **)&p, 10);
                        g_extra[g_nextra].data[n++] = (unsigned char)(b & 0xff);
                    }
                    g_extra[g_nextra].data[0] = (unsigned char)(val & 0xff);
                    g_extra[g_nextra].len = n;
                }
                g_nextra++;
                fprintf(stderr, "NAC_MOCK_VEHICLE_EXTRA id=%ld value=%ld len=%d\n",
                        id, val, g_extra[g_nextra - 1].len);
            }
            while (*p && *p != ',') p++;
            if (*p == ',') p++;
        }
    }
    {
        /* NAC_MOCK_BSI_CLOCK=1 packs the 5-byte BSI clock frame into the
         * clock-registration ids; the default id set is the one CarInfo's own
         * SIG_ID_{ANNEE,MOIS,JOUR,HEURE,MINUTE}_HORLOGE_REP names describe
         * and NAC_MOCK_BSI_CLOCK_IDS overrides it for a sweep. */
        const char *bs = getenv("NAC_MOCK_BSI_CLOCK");
        if (bs && bs[0] == '1') {
            g_bsi_clock = 1;
            g_bsi_clock_n = (int)(sizeof(g_bsi_clock_ids) / sizeof(g_bsi_clock_ids[0]));
            {
                const char *ids = getenv("NAC_MOCK_BSI_CLOCK_IDS");
                if (ids && ids[0]) {
                    int n = 0;
                    const char *p = ids;
                    while (*p && n < 16) {
                        long v = strtol(p, (char **)&p, 10);
                        if (v > 0 && v < MAX_IDS) g_bsi_clock_ids[n++] = (int)v;
                        while (*p == ' ' || *p == ',') p++;
                    }
                    if (n > 0) g_bsi_clock_n = n;
                }
            }
            {
                int i;
                fprintf(stderr, "NAC_MOCK_BSI_CLOCK n=%d ids=", g_bsi_clock_n);
                for (i = 0; i < g_bsi_clock_n; i++)
                    fprintf(stderr, "%s%d", i ? "," : "", g_bsi_clock_ids[i]);
                fprintf(stderr, " frame=ann_yy,mo,jour,heure,minute\n");
            }
        }
    }

    /* The clock frame is parsed first (bsi_clock_frame), then the extras. */

    /* Echo values resolved after BOTH tables: extras and the BSI clock frame
     * are already parsed, so "id=next" steps the real steady-state value. */
    {
        int i;
        for (i = 0; i < g_necho; i++) {
            if (g_echo[i].value < 0) {
                unsigned char b[16];
                int n = signal_value_ex(g_echo[i].id, b, (int)sizeof(b));
                g_echo[i].value = ((n > 0 ? b[0] : 0) + 1) & 0xff;
            }
            fprintf(stderr, "NAC_MOCK_VEHICLE_ECHO id=%d value=%d every_ms=%lld\n",
                    g_echo[i].id, g_echo[i].value, (long long)g_echo_every_ms);
        }
        /* Mirror into the extras table as well: a client's setSignals write
         * would otherwise keep returning the old value from getSignals while
         * the push carries the new one. */
        for (i = 0; i < g_necho; i++) {
            int j, slot = -1;
            if (!g_echo[i].used) continue;
            for (j = 0; j < g_nextra; j++)
                if (g_extra[j].id == g_echo[i].id) { slot = j; break; }
            if (slot < 0 && g_nextra < MAX_EXTRA) {
                slot = g_nextra++;
                g_extra[slot].id = g_echo[i].id;
            }
            if (slot >= 0) {
                g_extra[slot].value = (unsigned char)(g_echo[i].value & 0xff);
                g_extra[slot].len = 0;
            }
        }
    }

    /* Peer D-Bus server first: getSockAddress must return a live address.
     * With NAC_MOCK_VEHICLE_PEER_RELISTEN unset the body is exactly the
     * historical listen (same call, same failure marker). */
    peer_listen_and_ready();
    if (!g_server || dbus_error_is_set(&g_peer_err))
        return;

    dbus_error_init(&err);
    g_sys_conn = dbus_bus_get(DBUS_BUS_SYSTEM, &err);
    if (!g_sys_conn || dbus_error_is_set(&err)) {
        ename = ((struct nac_error_head *)&err)->name;
        fprintf(stderr, "NAC_MOCK_VEHICLE_NO_BUS err=%s\n", ename ? ename : "(null)");
        if (dbus_error_is_set(&err)) dbus_error_free(&err);
        return;
    }
    dbus_error_free(&err);
    conn_add(g_sys_conn, 0);

    /* Watch what CarInfo actually emits on its DateTime interface (no other
     * consumer subscribes indirectly). Failure is logged, never fatal: the
     * match is a diagnostic, the SetTime calls are the functional part. */
    dbus_error_init(&err);
    if (!dbus_bus_add_match(g_sys_conn,
            "type='signal',interface='com.contiautomotive.carinfo.DateTime'", &err)) {
        struct nac_error_head *mh = (struct nac_error_head *)&err;
        fprintf(stderr, "NAC_MOCK_CARINFO_SIGNAL_WATCH add_match_failed err=%s\n",
                mh->name ? mh->name : "(none)");
    } else {
        fprintf(stderr, "NAC_MOCK_CARINFO_SIGNAL_WATCH armed=1 iface=%s\n",
                CARINFO_DATETIME_IFACE);
    }
    if (dbus_error_is_set(&err)) dbus_error_free(&err);

    dbus_error_init(&err);
    if (dbus_bus_request_name(g_sys_conn, "com.contiautomotive.sensor", 0, &err) == 1) {
        fprintf(stderr, "NAC_MOCK_VEHICLE_NAME sensor rc=1\n");
    } else {
        fprintf(stderr, "NAC_MOCK_VEHICLE_NAME_FAIL name=com.contiautomotive.sensor\n");
    }
    if (dbus_error_is_set(&err)) dbus_error_free(&err);
    dbus_error_init(&err);
    if (dbus_bus_request_name(g_sys_conn, "com.contiautomotive.sensorserver", 0, &err) == 1) {
        fprintf(stderr, "NAC_MOCK_VEHICLE_NAME sensorserver rc=1\n");
    } else {
        fprintf(stderr, "NAC_MOCK_VEHICLE_NAME_FAIL name=com.contiautomotive.sensorserver\n");
    }
    if (dbus_error_is_set(&err)) dbus_error_free(&err);

    fprintf(stderr,
            "NAC_MOCK_VEHICLE_READY interfaces=ISensorServer,ISensorConnection "
            "names=com.contiautomotive.sensor,com.contiautomotive.sensorserver "
            "peer=%s\n", dbus_server_get_address(g_server));
    fprintf(stderr,
            "NAC_MOCK_VEHICLE_POWERTRAIN kind=%s ev=%s hybrid_present=%s "
            "electric_motor_present=%s source=%s\n",
            g_powertrain,
            cstreq(g_powertrain, "auto") ? "unknown" :
                (powertrain_is_ev() ? "1" : "0"),
            cstreq(g_powertrain, "auto") ? "unknown" :
                (powertrain_is_ev() ? "1" : "0"),
            cstreq(g_powertrain, "auto") ? "unknown" :
                (powertrain_is_ev() ? "1" : "0"),
            cstreq(g_powertrain, "auto") ? "default" : "NAC_RT_VEHICLE");
    fprintf(stderr,
            "NAC_MOCK_VEHICLE_VALUES powertrain:%s published=ext_temp:raw(id405),"
            "temp_unit:C(id576),clock:2026-11-24T09:41Z(ids735,737,738,739,740),"
            "driving_state:run intended=speed:0->60km/h,fuel:62%%,range:380km,"
            "odometer:42123km,coolant:90C,doors:closed,climate:21C\n",
            g_powertrain);
    {
        /* Effective value after NAC_MOCK_VEHICLE_SIGNALS overrides, so the
         * marker never claims a different byte than the one published. */
        int raw = (int)signal_value(405);
        int tenths = raw <= 0xfa ? (raw - 0x50) * 5 : -1;
        const char *source = "default";
        const char *raw_env = getenv("NAC_MOCK_EXT_TEMP_RAW");
        int i;
        for (i = 0; i < g_nextra; i++)
            if (g_extra[i].id == 405) source = "NAC_MOCK_VEHICLE_SIGNALS";
        /* Empty means unset (same rule as every other knob here, e.g.
         * SENSOR_RENAME's rn && rn[0]): 20-vehicle-status.sh forwards the
         * knob explicitly at the helper launch, so an unset caller arrives
         * as "" and must keep the "default" label, not claim the knob. */
        if (!cstreq(source, "NAC_MOCK_VEHICLE_SIGNALS") &&
            raw_env && raw_env[0])
            source = "NAC_MOCK_EXT_TEMP_RAW";
        fprintf(stderr,
                "NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=%d tenths=%d source=%s\n",
                raw, tenths, source);
    }
    fprintf(stderr,
            "NAC_MOCK_VEHICLE_TELEMETRY ignition=%d engine=%d prnd=%c "
            "speed_centi_kph=%d odometer_tenths_km=%d fuel_pct=%d range_km=%d "
            "ext_temp_raw=%d coolant_c=%d doors_closed=%d ice_mode=%d "
            "obc_inst_raw=%d obc_trip1=%d/%d/%d obc_trip2=%d/%d/%d "
            "stt=%02d:%02d valid=%d/%d\n",
            g_drive.ignition, g_drive.engine_running, g_drive.prnd,
            g_drive.speed_centi_kph, g_drive.odometer_tenths_km,
            g_drive.fuel_percent, g_drive.range_km, g_drive.exterior_temp_raw,
            g_drive.coolant_temp_c, g_drive.doors_closed, g_drive.ice_mode,
            g_drive.inst_consumption_raw, g_drive.trip1_cons_raw,
            g_drive.trip1_dist_km, g_drive.trip1_vit_kph,
            g_drive.trip2_cons_raw, g_drive.trip2_dist_km,
            g_drive.trip2_vit_kph, g_drive.stt_hours, g_drive.stt_minutes,
            g_drive.conso_valid, g_drive.auton_valid);

    start = mono_ms();
    g_last_clock_ms = 0;
    g_last_notify_ms = 0;
    kick_carinfo_clock();
    g_last_clock_ms = mono_ms();

    while ((mono_ms() - start) < (long long)secs * 1000LL) {
        struct pollfd {
            int fd;
            short events;
            short revents;
        } fds[64];
        int map[64];
        int nfds = 0, i, rc;
        long long now, elapsed;

        for (i = 0; i < g_nwatches && nfds < 64; i++) {
            if (!dbus_watch_get_enabled(g_watches[i].watch)) continue;
            fds[nfds].fd = dbus_watch_get_unix_fd(g_watches[i].watch);
            fds[nfds].events = 1; /* POLLIN */
            fds[nfds].revents = 0;
            map[nfds++] = -1 - i;
        }
        for (i = 0; i < MAX_CONNS; i++) {
            int fd = -1;
            if (!g_conns[i].used || nfds >= 64) continue;
            if (!dbus_connection_get_unix_fd(g_conns[i].conn, &fd) || fd < 0) continue;
            fds[nfds].fd = fd;
            fds[nfds].events = 1;
            fds[nfds].revents = 0;
            map[nfds++] = i;
        }
        rc = poll(fds, (unsigned long)nfds, 200);
        if (rc > 0) {
            for (i = 0; i < nfds; i++) {
                if (!fds[i].revents) continue;
                if (map[i] < 0) {
                    dbus_watch_handle(g_watches[-1 - map[i]].watch, DBUS_WATCH_READABLE);
                } else {
                    struct peer_conn *pc = &g_conns[map[i]];
                    dbus_connection_read_write(pc->conn, 0);
                    drain_conn(pc->conn);
                }
            }
        }
        /* pump system bus even when poll did not flag it (queued msgs) */
        dbus_connection_read_write(g_sys_conn, 0);
        drain_conn(g_sys_conn);
        /* Peer connections: dispatch unconditionally.  A peer fd may not be
         * reported by poll before the first auth/data exchange; this keeps
         * CarInfo/master registrations from being missed. */
        for (i = 0; i < MAX_CONNS; i++) {
            if (!g_conns[i].used || !g_conns[i].is_peer) continue;
            dbus_connection_read_write(g_conns[i].conn, 0);
            drain_conn(g_conns[i].conn);
        }

        now = mono_ms();
        carinfo_owner_tick();
        carinfo_owned_kick_tick();
        master_owner_tick();
        sensor_rename_tick(now);
        clock_status_pulse_tick(now);
        if (g_necho && (now - g_last_echo_ms) >= g_echo_every_ms) {
            int e, any = 0;
            for (e = 0; e < g_necho; e++)
                if (g_echo[e].used && !g_echo[e].sent) any = 1;
            if (any) echo_fire();
            else g_last_echo_ms = now;
        }
        elapsed = now - g_last_notify_ms;
        if (elapsed >= 2000) {
            /* CarInfo DateTime ids (734..740) are paced (see
             * g_clock_notify_every_ms): every 2 s they made the shipped CarInfo
             * rewrite the guest clock and re-emit its DateTime signals on the
             * 115200 console. */
            g_notify_with_clock = 1;
            if (g_clock_notify_every_ms > 0 &&
                now - g_last_clock_notify_ms < g_clock_notify_every_ms)
                g_notify_with_clock = 0;
            if (g_notify_with_clock) g_last_clock_notify_ms = now;
            notify_all();
            g_notify_with_clock = 1;
            g_last_notify_ms = now;
        }
        if (now - g_last_clock_ms >= 30000 &&
            g_clock_kicks < g_clock_kicks_max) {
            g_last_clock_ms = now;
            if (g_clock_enabled) { kick_carinfo_clock(); g_clock_kicks++; }
        }
        if (g_broker_enabled && g_broker_rounds < g_broker_max_rounds &&
            g_broker_gate_attempts < 40 && now - g_last_broker_ms >= 30000) {
            int m = 0, b = 0, h = 0;
            int state;
            g_last_broker_ms = now;
            g_broker_gate_attempts++;
            if (broker_gate(&m, &b, &h)) {
                kick_broker();
            } else {
                state = (m ? 1 : 0) | (b ? 2 : 0) | (h ? 4 : 0);
                if (state != g_broker_gate_last_state) {
                    fprintf(stderr,
                            "NAC_MOCK_BROKER_GATE master=%d broker=%d hmi=%d "
                            "attempt=%d traffic=0\n",
                            m, b, h, g_broker_gate_attempts);
                    g_broker_gate_last_state = state;
                }
                if (g_broker_gate_attempts >= 40)
                    fprintf(stderr, "NAC_MOCK_BROKER_GATE_GIVEUP\n");
            }
        }
    }
    fprintf(stderr, "NAC_MOCK_VEHICLE_DONE\n");
    dbus_server_disconnect(g_server);
}
