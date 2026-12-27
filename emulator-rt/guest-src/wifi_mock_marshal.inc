/* wifi_mock_marshal.inc - pure marshalling for nac_wifi_mock.c.
 *
 * Included by both the guest build (real libdbus-1) and the host unit test
 * (tests/test_wifi_mock.c, recording shim in tests/wifi_mock_hostdbus.h), so
 * the signatures the test asserts are exactly the ones the guest emits.
 *
 * Nothing here touches the connection, the bus or the console: it only draws
 * the D-Bus type tree of one reply, which is the part that has to be right.
 * The contract behind it is notes/re/wifi-mgrservice-contract-2026-12-07.md.
 *
 * Reply shapes (client-side evidence in that note, §2):
 *   no out   -> method_return with no arguments (Enable, Disable, Scan*,
 *               ApEnable/ApDisable, the P2p* family and the write acks)
 *   a{sv}    -> method_return with ONE dict<string, variant> argument
 *               (GetStatus, GetApStatus, ApGetTetherMode, ApListSta,
 *                GetVersion, ApReadConfig, DiagnosticsRead, P2pGetPeers,
 *                GetP2pStatus)
 * The dict VALUES are either the scalars the client can read directly or the
 * exact struct/array types its demarshallers decode:
 *   (sssuu)  _SWifiChipInformation       A8 0x15f80
 *   (sss)    SWifiMgrStaRecord          A8 0x15d78
 *   a(sss)   QList<SWifiMgrStaRecord>   A8 0x19520
 *   (uusuus) _SWifiMgrApConfig          A8 0x16214
 */

#ifndef NAC_WIFI_MARSHAL_INC
#define NAC_WIFI_MARSHAL_INC

/* ---- type codes used by the shared marshalling half (the driver defines
 * T_STRING/T_ARRAY/T_UINT32 because it also parses requests) -------------- */
#ifndef T_VARIANT
#define T_VARIANT ((int)'v')
#endif
#ifndef T_STRUCT
#define T_STRUCT ((int)'(')
#endif
#ifndef T_DICT_ENTRY
#define T_DICT_ENTRY ((int)'e')
#endif

/* ---- configuration travelling with the marshalled reply ---------------- */
static u32 g_code_enable = 37u;
static u32 g_code_ready = 24u;
static u32 g_code_disable = 25u;
static u32 g_code_ap = 29u;
static u32 g_code_ap_off = 30u;
static int g_verbose;

/* ---- small append helpers ---------------------------------------------- */

static int nac_wifi_put_str(void *it, const char *s) {
    const char *p = s ? s : "";
    return dbus_message_iter_append_basic(it, T_STRING, &p);
}

static int nac_wifi_put_u32(void *it, u32 v) {
    u32 x = v;
    return dbus_message_iter_append_basic(it, T_UINT32, &x);
}

/* dict entry "<key>": open a DICT_ENTRY, write the key, open a variant whose
 * payload is drawn by cb(variant_iter), close both. Returns 1 on success. */
typedef int (*nac_draw_fn)(void *variant_iter);

static int nac_wifi_put_entry(void *dict, const char *key, const char *sig,
                              nac_draw_fn cb) {
    void *entry[40];
    void *variant[40];
    int ok;
    if (!dbus_message_iter_open_container(dict, T_DICT_ENTRY, 0, entry)) return 0;
    nac_wifi_put_str(entry, key);
    ok = dbus_message_iter_open_container(entry, T_VARIANT, sig, variant);
    if (ok) {
        ok = cb(variant);
        dbus_message_iter_close_container(entry, variant);
    }
    dbus_message_iter_close_container(dict, entry);
    return ok;
}

/* ---- scalar drawers ---------------------------------------------------- */

static u32 g_scratch_u32;
static const char *g_scratch_str;

static int draw_u32(void *v) { return nac_wifi_put_u32(v, g_scratch_u32); }

static int draw_str(void *v) { return nac_wifi_put_str(v, g_scratch_str); }

static int entry_u32(void *dict, const char *key, u32 value) {
    g_scratch_u32 = value;
    return nac_wifi_put_entry(dict, key, "u", draw_u32);
}

static int entry_str(void *dict, const char *key, const char *value) {
    g_scratch_str = value;
    return nac_wifi_put_entry(dict, key, "s", draw_str);
}

/* ---- struct drawers ---------------------------------------------------- */

/* (sssuu) = _SWifiChipInformation: three strings, two uints (A8 0x15f80). */
typedef struct {
    const char *a, *b, *c;
    u32 x, y;
} chip_info;

static chip_info g_chip;

static int draw_chip(void *v) {
    void *st[40];
    if (!dbus_message_iter_open_container(v, T_STRUCT, 0, st)) return 0;
    nac_wifi_put_str(st, g_chip.a);
    nac_wifi_put_str(st, g_chip.b);
    nac_wifi_put_str(st, g_chip.c);
    nac_wifi_put_u32(st, g_chip.x);
    nac_wifi_put_u32(st, g_chip.y);
    dbus_message_iter_close_container(v, st);
    return 1;
}

static int entry_chip(void *dict, const char *key, const char *a,
                      const char *b, const char *c, u32 x, u32 y) {
    g_chip.a = a; g_chip.b = b; g_chip.c = c; g_chip.x = x; g_chip.y = y;
    return nac_wifi_put_entry(dict, key, "(sssuu)", draw_chip);
}

/* (uusuus) = _SWifiMgrApConfig (A8 0x16214): u,u,s,u,u,s. */
typedef struct {
    u32 a, b;
    const char *s1;
    u32 c, d;
    const char *s2;
} ap_config;

/* Default AP identity is a fixture label, never a vehicle SSID. A later
 * ApWriteConfig overwrites these fields (contract §4). */
static ap_config g_ap = { 1, 6, "NAC-FIXTURE", 1, 0, "nac-fixture" };

static int draw_ap_config(void *v) {
    void *st[40];
    if (!dbus_message_iter_open_container(v, T_STRUCT, 0, st)) return 0;
    nac_wifi_put_u32(st, g_ap.a);
    nac_wifi_put_u32(st, g_ap.b);
    nac_wifi_put_str(st, g_ap.s1);
    nac_wifi_put_u32(st, g_ap.c);
    nac_wifi_put_u32(st, g_ap.d);
    nac_wifi_put_str(st, g_ap.s2);
    dbus_message_iter_close_container(v, st);
    return 1;
}

static int entry_ap_config(void *dict, const char *key) {
    return nac_wifi_put_entry(dict, key, "(uusuus)", draw_ap_config);
}

/* a(sss) = QList<SWifiMgrStaRecord> (A8 0x15d78 + 0x19520). The fixture is
 * the one station the AP would report: an empty array is also legal, but a
 * listed client exercises the record demarshaller. */
static int draw_sta_list(void *v) {
    void *ar[40];
    void *st[40];
    if (!dbus_message_iter_open_container(v, T_ARRAY, "(sss)", ar)) return 0;
    if (dbus_message_iter_open_container(ar, T_STRUCT, 0, st)) {
        nac_wifi_put_str(st, "fixture-sta");
        nac_wifi_put_str(st, "00:00:00:00:00:00");
        nac_wifi_put_str(st, "fixture-host");
        dbus_message_iter_close_container(ar, st);
    }
    dbus_message_iter_close_container(v, ar);
    return 1;
}

static int entry_sta_list(void *dict, const char *key) {
    return nac_wifi_put_entry(dict, key, "a(sss)", draw_sta_list);
}

/* ---- introspection --------------------------------------------------------
 * A plain node listing exactly what this helper answers. The shipped proxy
 * uses QDBusAbstractInterface (name-based calls), not generated proxy classes,
 * so this document is for humans and bus tools - but it must not claim more
 * than the member table, which the host test asserts. */
static const char *nac_wifi_introspect_xml(void) {
    return
    "<node>"
    "<interface name=\"" WIFI_IFACE "\">"
    "<method name=\"Enable\"/><method name=\"Disable\"/>"
    "<method name=\"GetStatus\"><arg type=\"a{sv}\" direction=\"out\"/></method>"
    "<method name=\"GetApStatus\"><arg type=\"a{sv}\" direction=\"out\"/></method>"
    "<method name=\"DiagnosticsRead\">"
      "<arg name=\"config_data\" type=\"(sssuuu)\" direction=\"in\"/>"
      "<arg type=\"a{sv}\" direction=\"out\"/></method>"
    "<method name=\"ApEnable\"/><method name=\"ScanEnable\"/>"
    "<method name=\"ScanDisable\"/><method name=\"ApDisable\"/>"
    "<method name=\"ApWriteConfig\">"
      "<arg name=\"wifi_ap_config_data\" type=\"(uusuus)\" direction=\"in\"/></method>"
    "<method name=\"ApReadConfig\"><arg type=\"(uusuus)\" direction=\"in\"/>"
      "<arg type=\"a{sv}\" direction=\"out\"/></method>"
    "<method name=\"ApListSta\"><arg type=\"a{sv}\" direction=\"out\"/></method>"
    "<method name=\"ApWpsStart\"/><method name=\"GetVersion\">"
      "<arg name=\"versioninfo\" type=\"(sssuu)\" direction=\"in\"/>"
      "<arg type=\"a{sv}\" direction=\"out\"/></method>"
    "<method name=\"ApSetTetherMode\"/><method name=\"ApGetTetherMode\">"
      "<arg type=\"a{sv}\" direction=\"out\"/></method>"
    "<method name=\"P2pEnable\"/><method name=\"P2pDisable\"/>"
    "<method name=\"P2pConnectCancel\"/><method name=\"P2pConnect\"/>"
    "<method name=\"P2pFind\"/><method name=\"P2pEnablePersistentGroup\"/>"
    "<method name=\"P2pGroupRemove\"/><method name=\"P2pGroupAdd\"/>"
    "<method name=\"P2pGetPeers\"><arg type=\"(ssu)\" direction=\"in\"/>"
      "<arg type=\"a{sv}\" direction=\"out\"/></method>"
    "<method name=\"P2pListen\"/><method name=\"P2pProvDisc\"/>"
    "<method name=\"P2pStopFind\"/><method name=\"P2pAuthorize\"/>"
    "<method name=\"GetP2pStatus\"><arg type=\"a{sv}\" direction=\"out\"/></method>"
    "<method name=\"P2pInvite\"/><method name=\"P2pSetWfdIe\"/>"
    "<method name=\"P2pUnsetWfdIe\"/>"
    "<signal name=\"Status\"><arg type=\"u\"/></signal>"
    "<signal name=\"ApStatus\"><arg type=\"u\"/></signal>"
    "<signal name=\"ApStaListChanged\"><arg type=\"u\"/></signal>"
    "<signal name=\"ApWpsStatus\"><arg type=\"u\"/></signal>"
    "<signal name=\"ApTetheringStateChanged\"><arg type=\"u\"/></signal>"
    "</interface>"
    "</node>";
}

/* ---- whole replies ----------------------------------------------------- */

/* A `no args` reply: nothing to append, the message is already a valid
 * method_return. Kept as a function so the intent is explicit at call sites
 * and so the host test can assert "zero arguments were appended". */
static int nac_wifi_reply_void(void) { return 1; }

/* The state a pull-only client is told about, per member. The values are the
 * same event codes the signals carry, so the two paths agree; anything not
 * listed gets a named, clearly-labelled dict instead of an invented payload. */
static void nac_wifi_fill_state(void *dict, const char *member) {
    if (cstreq(member, "GetStatus")) {
        /* CLIENT_RDY=24 is the Slot-5 witness invariant. Extra keys are
         * ignored by the shipped QVariant decode, which reads Status. */
        entry_u32(dict, "Status", g_code_ready);
    } else if (cstreq(member, "GetApStatus")) {
        entry_u32(dict, "ApStatus", g_code_ap);
    } else if (cstreq(member, "ApGetTetherMode")) {
        entry_u32(dict, "mode", 0u);
    } else if (cstreq(member, "GetP2pStatus")) {
        entry_u32(dict, "status", 0u);
    } else {
        entry_str(dict, "source", "nac_wifi_mock");
    }
}

/* One `a{sv}` argument whose entries come from fill(dict). */
static int nac_wifi_reply_dict(pointer ret, void (*fill)(void *, const char *),
                               const char *what) {
    void *it[40];
    void *dict[40];
    if (!dbus_message_iter_init_append(ret, it)) return 0;
    if (!dbus_message_iter_open_container(it, T_ARRAY, "{sv}", dict)) return 0;
    fill(dict, what);
    dbus_message_iter_close_container(it, dict);
    return 1;
}

/* Per-member fillers for the struct-valued answers. A thin layer over the
 * `entry_*` helpers above so the driver reads as one table. */
static void fill_chip(void *dict, const char *what) {
    (void)what;
    entry_chip(dict, "version", "nac-wifi-mock", "unifi1", "fixture", 1u, 0u);
}

static void fill_ap(void *dict, const char *what) {
    (void)what;
    entry_ap_config(dict, "wifi_ap_config_data");
}

static void fill_sta(void *dict, const char *what) {
    (void)what;
    entry_sta_list(dict, "sta_list");
}

static void fill_diag(void *dict, const char *what) {
    (void)what;
    entry_str(dict, "source", "nac_wifi_mock");
}

#endif /* NAC_WIFI_MARSHAL_INC */
