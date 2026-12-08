/* nac_wifi_mock.c - typed com.contiautomotive.WIFI.MgrService owner (G6).
 *
 * WHAT THIS IS
 *   The Internet tile's WiFi layer is NOT fed by the app's own
 *   com.ovip.hmi.internet.InternetDataService (that service is an EXPORT, see
 *   notes/re/internet-service-contract-2026-12-07.md §3; a second owner for it
 *   would collide with the app). The real input is:
 *
 *       InternetApplication (A1)                        (shipped Qt app)
 *         -> libAfwWifiFrameworkService.so (A8)         (QSF proxy, in-process)
 *         -> system bus  com.contiautomotive.WIFI.MgrService
 *            path         /com/contiautomotive/WIFI/WIFIObject
 *            iface        com.contiautomotive.WIFIManager
 *   On the car /usr/sbin/wifimgr owns that name; it needs the CSR/unifi1
 *   hardware and never owns the name in QEMU. This helper owns the SAME name
 *   and answers the members the shipped proxy calls, so the shipped chain above
 *   it runs unmodified and every pixel still comes from the shipped app.
 *
 * WHAT IT IS NOT
 *   It paints nothing, replaces no app, and is opt-in. It never fakes a member
 *   it has not been taught: the wire contract is read from the two shipped
 *   objects (notes/re/wifi-mgrservice-contract-2026-12-07.md), every entry
 *   below cites its evidence, and a call outside the learned set gets a real
 *   D-Bus error - never a timeout, never an invented payload.
 *
 * REPLIES (the CLIENT decides the shape, not the owner's marshallers)
 *   Enable/Disable/ScanEnable/ScanDisable/ApEnable/ApDisable and the P2p/write
 *   members: the client does setMetaTypes(0, ..) (A8 0xc704, 0xca90, 0xce18,
 *   0xd1a0, 0xd528, 0xd8b8) -> the reply must carry NO out args.
 *   GetStatus (A8 0xe360), GetApStatus (0xdbe8), ApGetTetherMode (0xdfa4),
 *   ApListSta (0xfaa4), GetVersion (0xeb40), ApReadConfig (0x11be4): each
 *   does setMetaTypes(1, &QVariant) -> exactly ONE out arg. The owner returns
 *   a GHashTable, so that arg is `a{sv}`.
 *   The old stub answered everything with an empty method_return; a client
 *   that asks for one argument cannot consume that, which is why the app
 *   stayed at its "unavailable" defaults. A bare `uint` would be a reply the
 *   shipped owner does not produce - that is not what this emits.
 *   ApWriteConfig's (uusuus) is remembered; a later ApReadConfig echoes it
 *   (contract §4) instead of inventing a config.
 *
 * SIGNALS
 *   Status(uint), ApStatus(uint), ApStaListChanged(uint), ApWpsStatus(uint),
 *   ApTetheringStateChanged(uint) - A8 binds them as
 *   `2Status(uint)`->`1sltStatus(quint32)` (.rodata 0x20c1c..0x20c88). The
 *   uint is a WIFI_DBUS_T_* event code, not a state enum: ENABLING=37,
 *   CLIENT_RDY=24, CLIENT_DISABLED=25, AP_INSERVICE=29, AP_DISABLED=30 (enum
 *   order in A8 .rodata 0x23f0d..0x24481; the *_CODE env knobs exist so a run
 *   can falsify that order instead of trusting it).
 *
 * MARKERS (stderr; the launcher tees them to /tmp/nac-wifi-mock.log and the
 * console). A runtime witness greps exactly these:
 *   NAC_WIFI_MOCK_NAME_OWNED name=... path=... iface=... members=N
 *   NAC_WIFI_MOCK_NAME_BUSY rc=...     (a real owner has it: stand down)
 *   NAC_WIFI_MOCK_CALL     n=N member=... sig=... args=... nargs=N
 *   NAC_WIFI_MOCK_REPLY    n=N member=... out=(none)|a{sv}
 *   NAC_WIFI_MOCK_SIGNAL   n=N name=... value=... why=...
 *   NAC_WIFI_MOCK_UNHANDLED n=N member=... sig=...
 *   NAC_WIFI_MOCK_DISABLED             (NAC_WIFI_MOCK != 1)
 *   NAC_WIFI_MOCK_NO_BUS               (no system bus: nothing is offered)
 *
 * ENV (all optional)
 *   NAC_WIFI_MOCK=1                  enable (default 0)
 *   NAC_WIFI_MOCK_VERBOSE=1          also log each dict key
 *   NAC_WIFI_MOCK_ENABLE_CODE=37     first Status after Enable
 *   NAC_WIFI_MOCK_READY_CODE=24      second Status after Enable / getStatus
 *   NAC_WIFI_MOCK_DISABLE_CODE=25    Status after Disable
 *   NAC_WIFI_MOCK_AP_CODE=29         ApStatus after ApEnable / GetApStatus
 *   NAC_WIFI_MOCK_AP_OFF_CODE=30     ApStatus after ApDisable
 *   NAC_WIFI_MOCK_PUSH=1             push Status(READY) once, ~1 s after start
 *
 * Build: emulator-rt/guest-src/build_wifi_mock.sh (zig arm-linux, -nostdlib,
 * linked against the guest libdbus-1.so.3 + libc.so.6, preloaded into a
 * sacrificial busybox sleep). Offline unit test: tests/test_wifi_mock.c.
 *
 * vehicle_tested=false, installable=false, installability_verified=false.
 */

#ifndef NAC_WIFI_MOCK_HOST_TEST
extern int fprintf(void *, const char *, ...);
extern char *getenv(const char *);
extern int strcmp(const char *, const char *);
#endif

typedef void *pointer;
typedef unsigned int u32;
#ifndef NAC_WIFI_MOCK_HOST_TEST
typedef struct _IO_FILE FILE;
extern FILE *stderr;
#endif

#ifdef NAC_WIFI_MOCK_HOST_TEST
/* Host test: stdio/string come from the test's own headers, and the D-Bus
 * externs below are replaced by tests/wifi_mock_hostdbus.h. Declaring them in
 * the guest's -nostdlib style here would clash with the host prototypes. */
#include "wifi_mock_hostdbus.h"
#else
/* libdbus-1.so.3 (dbus 1.8.13 on this image); the ABI is stable. */
extern pointer dbus_bus_get(int, void *);
extern int dbus_bus_request_name(pointer, const char *, unsigned int, void *);
extern void dbus_error_init(void *);
extern int dbus_error_is_set(const void *);
extern void dbus_error_free(void *);
extern int dbus_connection_read_write(pointer, int);
extern pointer dbus_connection_pop_message(pointer);
extern void dbus_connection_set_exit_on_disconnect(pointer, int);
extern int dbus_connection_send(pointer, pointer, u32 *);
extern void dbus_connection_flush(pointer);
extern pointer dbus_message_new_method_return(pointer);
extern pointer dbus_message_new_error(pointer, const char *, const char *);
extern pointer dbus_message_new_signal(const char *, const char *, const char *);
extern int dbus_message_get_type(pointer);
extern const char *dbus_message_get_interface(pointer);
extern const char *dbus_message_get_member(pointer);
extern const char *dbus_message_get_signature(pointer);
extern void dbus_message_unref(pointer);
extern int dbus_message_iter_init_append(pointer, void *);
extern int dbus_message_iter_init(pointer, void *);
extern int dbus_message_iter_recurse(void *, void *);
extern int dbus_message_iter_get_arg_type(void *);
extern void dbus_message_iter_get_basic(void *, void *);
extern int dbus_message_iter_next(void *);
extern int dbus_message_iter_open_container(void *, int, const char *, void *);
extern int dbus_message_iter_append_basic(void *, int, const void *);
extern int dbus_message_iter_close_container(void *, void *);
#endif /* NAC_WIFI_MOCK_HOST_TEST */

/* The shipped bus triple: /usr/sbin/wifimgr strings 0x15b8c / 0x15b28 /
 * 0x1500c (sha256 eb7d4b3a...). */
#define WIFI_NAME "com.contiautomotive.WIFI.MgrService"
#define WIFI_PATH "/com/contiautomotive/WIFI/WIFIObject"
#define WIFI_IFACE "com.contiautomotive.WIFIManager"

#define BUS_SYSTEM 1
#define MSG_METHOD_CALL 1
#define DBUS_REQUEST_NAME_REPLY_PRIMARY_OWNER 1

/* D-Bus type codes (the ASCII codes dbus-1 itself uses). */
#define T_STRING ((int)'s')
#define T_ARRAY ((int)'a')
#define T_VARIANT ((int)'v')
#define T_STRUCT ((int)'(')
#define T_DICT_ENTRY ((int)'e')
#define T_UINT32 ((int)'u')

/* -------------------------------------------------------------- utilities */
static int cstreq(const char *a, const char *b) {
    if (!a || !b) return 0;
    while (*a && *a == *b) { a++; b++; }
    return *a == *b;
}

static char *env_str(const char *name, const char *dflt) {
    char *v = getenv(name);
    if (v && *v) return v;
    return (char *)dflt;
}

/* Strict unsigned parse; anything but plain digits keeps the default. */
static u32 env_u32(const char *name, u32 dflt) {
    const char *v = env_str(name, 0);
    u32 n = 0;
    if (!v) return dflt;
    for (; *v; v++) {
        if (*v < '0' || *v > '9') return dflt;
        /* range-check BEFORE multiplying so a long digit string cannot wrap to
         * a small value and silently become a valid-looking event code */
        if (n > 6553u) return dflt;
        n = n * 10u + (u32)(*v - '0');
        if (n > 0xffffu) return dflt;
    }
    if (!*env_str(name, "")) return dflt;   /* empty string -> default */
    return n;
}

/* -------------------------------------------------------- member tables */
/* Request signatures are the owner's (flat table 0x1500c..0x158d4, printed
 * with tools/wifimgr_contract.py). `has_out` is the client-side fact. */
typedef struct {
    const char *member;
    const char *request;   /* expected in-signature, "" = no args */
    int has_out;           /* 1 -> one a{sv} argument */
} wifi_member;

static const wifi_member k_members[] = {
    { "Enable",                  "",        0 },
    { "Disable",                 "",        0 },
    { "GetStatus",               "",        1 },
    { "GetApStatus",             "",        1 },
    { "DiagnosticsRead",         "(sssuuu)", 1 },
    { "ApEnable",                "",        0 },
    { "ScanEnable",              "",        0 },
    { "ScanDisable",             "",        0 },
    { "ApDisable",               "",        0 },
    { "ApWriteConfig",           "(uusuus)", 0 },
    { "ApReadConfig",            "(uusuus)", 1 },
    { "ApListSta",               "a(sss)",   1 },
    { "ApWpsStart",              "",        0 },
    { "GetVersion",              "(sssuu)",  1 },
    { "ApSetTetherMode",         "",        0 },
    { "ApGetTetherMode",         "",        1 },
    { "P2pEnable",               "",        0 },
    { "P2pDisable",              "",        0 },
    { "P2pConnectCancel",        "",        0 },
    { "P2pConnect",              "",        0 },
    { "P2pFind",                 "",        0 },
    { "P2pEnablePersistentGroup", "",       0 },
    { "P2pGroupRemove",          "",        0 },
    { "P2pGroupAdd",             "",        0 },
    { "P2pGetPeers",             "(ssu)",    1 },
    { "P2pListen",               "",        0 },
    { "P2pProvDisc",             "",        0 },
    { "P2pStopFind",             "",        0 },
    { "P2pAuthorize",            "",        0 },
    { "GetP2pStatus",            "",        1 },
    { "P2pInvite",               "",        0 },
    { "P2pSetWfdIe",             "",        0 },
    { "P2pUnsetWfdIe",           "",        0 },
};

#define N_MEMBERS ((int)(sizeof(k_members) / sizeof(k_members[0])))

static const wifi_member *find_member(const char *member) {
    int i;
    if (!member) return 0;
    for (i = 0; i < N_MEMBERS; i++)
        if (cstreq(k_members[i].member, member)) return &k_members[i];
    return 0;
}

/* The marshalling half (shared with tests/test_wifi_mock.c). */
#include "wifi_mock_marshal.inc"

/* ------------------------------------------- ApWriteConfig -> ApReadConfig
 * The contract says ApReadConfig answers with the config last written
 * ("echo of the write, if any", notes/re/wifi-mgrservice-contract-2026-12-07.md
 * §4). The request is (uusuus); its strings live in the request message, which
 * is unref'd after this call, so they are copied into stable buffers. A
 * malformed request changes nothing (the static defaults stay). */
static char g_ap_s1[64];
static char g_ap_s2[128];

static void copy_bounded(char *dst, int cap, const char *src) {
    int i = 0;
    if (cap <= 0) return;
    if (src) {
        while (src[i] && i < cap - 1) { dst[i] = src[i]; i++; }
    }
    dst[i] = 0;
}

static int read_ap_config(pointer msg) {
    void *it[40], *st[40];
    u32 a = 0, b = 0, c = 0, d = 0;
    const char *s1 = 0, *s2 = 0;
    if (!dbus_message_iter_init(msg, it)) return 0;
    if (dbus_message_iter_get_arg_type(it) != T_STRUCT) return 0;
    dbus_message_iter_recurse(it, st);
    if (dbus_message_iter_get_arg_type(st) != T_UINT32) return 0;
    dbus_message_iter_get_basic(st, &a);
    if (!dbus_message_iter_next(st) ||
        dbus_message_iter_get_arg_type(st) != T_UINT32) return 0;
    dbus_message_iter_get_basic(st, &b);
    if (!dbus_message_iter_next(st) ||
        dbus_message_iter_get_arg_type(st) != T_STRING) return 0;
    dbus_message_iter_get_basic(st, &s1);
    if (!dbus_message_iter_next(st) ||
        dbus_message_iter_get_arg_type(st) != T_UINT32) return 0;
    dbus_message_iter_get_basic(st, &c);
    if (!dbus_message_iter_next(st) ||
        dbus_message_iter_get_arg_type(st) != T_UINT32) return 0;
    dbus_message_iter_get_basic(st, &d);
    if (!dbus_message_iter_next(st) ||
        dbus_message_iter_get_arg_type(st) != T_STRING) return 0;
    dbus_message_iter_get_basic(st, &s2);
    copy_bounded(g_ap_s1, (int)sizeof(g_ap_s1), s1);
    copy_bounded(g_ap_s2, (int)sizeof(g_ap_s2), s2);
    g_ap.a = a; g_ap.b = b; g_ap.c = c; g_ap.d = d;
    g_ap.s1 = g_ap_s1; g_ap.s2 = g_ap_s2;
    return 1;
}

/* ------------------------------------------------------------- log helpers */
static unsigned long n_calls, n_replies, n_signals, n_unhandled;

/* Both appenders take the remaining room (including the terminating NUL) and
 * write at most room-1 bytes. A non-positive room writes nothing: the caller
 * subtracts what it already used, and a mis-signed subtraction must never turn
 * into an out-of-bounds store on a log line. */
static int append_u32_str(char *buf, int room, u32 v) {
    char tmp[12];
    int n = 0, i;
    if (room <= 1) return 0;
    do { tmp[n++] = (char)('0' + (v % 10u)); v /= 10u; } while (v && n < 11);
    for (i = 0; i < n && i < room - 1; i++) buf[i] = tmp[n - 1 - i];
    return i;
}

static int append_str(char *buf, int room, const char *s) {
    int i = 0;
    if (!s) s = "-";
    if (room <= 1) return 0;
    while (*s && i < room - 1) buf[i++] = *s++;
    return i;
}

/* Log the request arguments so a witness knows what the app asked for
 * without a bus trace. Basic types only, bounded. */
static void log_args(const char *member, pointer msg) {
    void *it[40];
    char buf[192];
    const char *sig;
    int used = 0, n = 0;
    if (!member) return;
    sig = dbus_message_get_signature(msg);
    if (!dbus_message_iter_init(msg, it)) {
        fprintf(stderr, "NAC_WIFI_MOCK_CALL n=%lu member=%s sig=%s args=- nargs=0\n",
                n_calls, member, sig ? sig : "");
        return;
    }
    do {
        int t = dbus_message_iter_get_arg_type(it);
        if (t == T_STRING) {
            const char *s = 0;
            dbus_message_iter_get_basic(it, &s);
            used += append_str(buf + used, (int)sizeof(buf) - used, s);
        } else if (t == T_UINT32) {
            u32 v = 0;
            dbus_message_iter_get_basic(it, &v);
            used += append_u32_str(buf + used, (int)sizeof(buf) - used, v);
        } else {
            int room = (int)sizeof(buf) - used;
            if (room > 3) {
                buf[used++] = '<';
                buf[used++] = (char)t;
                buf[used++] = '>';
            }
        }
        n++;
        if (!dbus_message_iter_next(it)) break;
        if (used < (int)sizeof(buf) - 1) buf[used++] = ',';
    } while (n < 12);
    if (used > (int)sizeof(buf) - 1) used = (int)sizeof(buf) - 1;
    buf[used] = 0;
    fprintf(stderr, "NAC_WIFI_MOCK_CALL n=%lu member=%s sig=%s args=%s nargs=%d\n",
            n_calls, member, sig ? sig : "", used ? buf : "-", n);
}

/* ----------------------------------------------------------------- driver */

static int g_push_requested;

static void emit_signal(pointer conn, const char *name, u32 value,
                        const char *why) {
    pointer sig = dbus_message_new_signal(WIFI_PATH, WIFI_IFACE, name);
    void *it[40];
    if (!sig) return;
    dbus_message_iter_init_append(sig, it);
    nac_wifi_put_u32(it, value);
    dbus_connection_send(conn, sig, 0);
    dbus_connection_flush(conn);
    dbus_message_unref(sig);
    n_signals++;
    fprintf(stderr, "NAC_WIFI_MOCK_SIGNAL n=%lu name=%s value=%u why=%s\n",
            n_signals, name, value, why ? why : "-");
}

/* The fillers for the struct-valued answers live in wifi_mock_marshal.inc so
 * the host test exercises exactly the same code. */

static void log_keys(const char *member, const char *what) {
    if (g_verbose)
        fprintf(stderr, "NAC_WIFI_MOCK_KEYS member=%s keys=%s\n", member, what);
}

static void handle_call(pointer conn, pointer msg) {
    const char *member = dbus_message_get_member(msg);
    const wifi_member *m;
    pointer ret;

    n_calls++;
    if (member && cstreq(member, "Introspect")) {
        ret = dbus_message_new_method_return(msg);
        if (ret) {
            void *it[40];
            const char *xml = nac_wifi_introspect_xml();
            dbus_message_iter_init_append(ret, it);
            nac_wifi_put_str(it, xml);
            dbus_connection_send(conn, ret, 0);
            dbus_connection_flush(conn);
            dbus_message_unref(ret);
            n_replies++;
        }
        fprintf(stderr, "NAC_WIFI_MOCK_REPLY n=%lu member=Introspect out=s\n",
                n_replies);
        return;
    }
    if (!member || !(m = find_member(member))) {
        n_unhandled++;
        fprintf(stderr, "NAC_WIFI_MOCK_UNHANDLED n=%lu member=%s sig=%s\n",
                n_unhandled, member ? member : "?",
                dbus_message_get_signature(msg) ? dbus_message_get_signature(msg) : "");
        ret = dbus_message_new_error(msg,
                                     "org.freedesktop.DBus.Error.UnknownMethod",
                                     "not a learned com.contiautomotive.WIFIManager member");
        if (ret) {
            dbus_connection_send(conn, ret, 0);
            dbus_connection_flush(conn);
            dbus_message_unref(ret);
        }
        return;
    }
    log_args(member, msg);
    if (cstreq(member, "ApWriteConfig")) {
        /* Remember the config so the next ApReadConfig echoes it (contract §4). */
        read_ap_config(msg);
    }

    ret = dbus_message_new_method_return(msg);
    if (!ret) return;
    if (m->has_out) {
        if (cstreq(member, "GetVersion")) {
            nac_wifi_reply_dict(ret, fill_chip, member);
            log_keys(member, "version");
        } else if (cstreq(member, "ApReadConfig")) {
            nac_wifi_reply_dict(ret, fill_ap, member);
            log_keys(member, "wifi_ap_config_data");
        } else if (cstreq(member, "ApListSta")) {
            nac_wifi_reply_dict(ret, fill_sta, member);
            log_keys(member, "sta_list");
        } else if (cstreq(member, "DiagnosticsRead")) {
            nac_wifi_reply_dict(ret, fill_diag, member);
            log_keys(member, "source");
        } else {
            nac_wifi_reply_dict(ret, nac_wifi_fill_state, member);
            log_keys(member, "state");
        }
    } else {
        nac_wifi_reply_void();
    }
    dbus_connection_send(conn, ret, 0);
    dbus_connection_flush(conn);
    dbus_message_unref(ret);
    n_replies++;
    fprintf(stderr, "NAC_WIFI_MOCK_REPLY n=%lu member=%s out=%s\n", n_replies,
            member, m->has_out ? "a{sv}" : "(none)");

    /* The state cycle the app drives (contract note §3.2/§4). Signals go out
     * AFTER the reply, so the proxy's pending call sees the acks in order. */
    if (cstreq(member, "Enable")) {
        emit_signal(conn, "Status", g_code_enable, "Enable");
        emit_signal(conn, "Status", g_code_ready, "Enable");
    } else if (cstreq(member, "Disable")) {
        emit_signal(conn, "Status", g_code_disable, "Disable");
    } else if (cstreq(member, "ApEnable")) {
        emit_signal(conn, "ApStatus", g_code_ap, "ApEnable");
    } else if (cstreq(member, "ApDisable")) {
        emit_signal(conn, "ApStatus", g_code_ap_off, "ApDisable");
    } else if (cstreq(member, "GetStatus")) {
        /* A pull-only client still sees the steady state. */
        emit_signal(conn, "Status", g_code_ready, "GetStatus");
    } else if (cstreq(member, "GetApStatus")) {
        emit_signal(conn, "ApStatus", g_code_ap, "GetApStatus");
    }
}

__attribute__((constructor)) static void nac_wifi_mock_main(void) {
    unsigned char err[512];
    pointer conn;
    int rc;
    if (!cstreq(env_str("NAC_WIFI_MOCK", "0"), "1")) {
        fprintf(stderr, "NAC_WIFI_MOCK_DISABLED (set NAC_WIFI_MOCK=1)\n");
        return;
    }
    g_code_enable = env_u32("NAC_WIFI_MOCK_ENABLE_CODE", 37u);
    g_code_ready = env_u32("NAC_WIFI_MOCK_READY_CODE", 24u);
    g_code_disable = env_u32("NAC_WIFI_MOCK_DISABLE_CODE", 25u);
    g_code_ap = env_u32("NAC_WIFI_MOCK_AP_CODE", 29u);
    g_code_ap_off = env_u32("NAC_WIFI_MOCK_AP_OFF_CODE", 30u);
    g_verbose = cstreq(env_str("NAC_WIFI_MOCK_VERBOSE", "0"), "1");
    g_push_requested = cstreq(env_str("NAC_WIFI_MOCK_PUSH", "0"), "1");

    dbus_error_init(err);
    conn = dbus_bus_get(BUS_SYSTEM, err);
    if (!conn) {
        fprintf(stderr, "NAC_WIFI_MOCK_NO_BUS\n");
        return;
    }
    dbus_connection_set_exit_on_disconnect(conn, 0);
    rc = dbus_bus_request_name(conn, WIFI_NAME, 0, err);
    if (rc != DBUS_REQUEST_NAME_REPLY_PRIMARY_OWNER) {
        /* wifimgr (or another owner) has the name: never shadow it. */
        fprintf(stderr, "NAC_WIFI_MOCK_NAME_BUSY rc=%d\n", rc);
        if (dbus_error_is_set(err)) dbus_error_free(err);
        return;
    }
    fprintf(stderr,
            "NAC_WIFI_MOCK_NAME_OWNED name=%s path=%s iface=%s members=%d\n",
            WIFI_NAME, WIFI_PATH, WIFI_IFACE, N_MEMBERS);
    if (g_push_requested) {
        /* One push so a run can tell "pushed" from "only pulled": 10 x 100 ms
         * of read_write, then the steady-state Status. */
        int i;
        for (i = 0; i < 10; i++) {
            dbus_connection_read_write(conn, 100);
        }
        emit_signal(conn, "Status", g_code_ready, "push");
    }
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
