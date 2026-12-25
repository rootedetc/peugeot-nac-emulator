/* nac_radio_mock.c — mock BRS radio middleware for the NAC QEMU lane.
 *
 * The shipped RadioApp loads libRadioServicesPlugin.so, whose CTunerImpl /
 * CTunerExtendedImpl / CTunerTMCImpl / CRadioHWImpl create QDBusAbstractInterface
 * proxies for the REAL Continental radio middleware (brsCore):
 *
 *   name   com.continental_corporation.DBus.radioservices.RadioMessageService
 *   path   /RadioServicesDBusServer
 *   iface  com.continental_corporation.DBus.RadioMessageInterface
 *   method radioMessage(ay)                    (Block; returns ay)
 *   signal onStatusReceived(ay)                (serialized status frames)
 *
 *   name   ...radioservices.HwModule   path /ModuleHwInfo
 *   name   ...radioservices.TMCService path /TMCDBusServer
 *
 * brsCore itself is the real hardware middleware (libav-i2c-d3-hs / libssw-i2c)
 * and cannot run without the tuner I2C device. This helper is a mock *service*
 * with the real names and wire format; it draws no pixels and patches nothing.
 * It is preloaded into a sacrificial busybox (same -nostdlib pattern as
 * libNacRegReply.so) and holds the names for the whole session.
 *
 * Env:
 *   NAC_MOCK_RADIO_SECS   default 36000; <=0 disables
 *   NAC_MOCK_RADIO_DATA   0 = handshake only (no status frames); default 1
 *   NAC_MOCK_RADIO_TRACE  1 = print every received request (default 1)
 */
extern int fprintf(void *, const char *, ...);
extern char *getenv(const char *);
extern long strtol(const char *, char **, int);
extern void _exit(int);
extern void *memset(void *, int, unsigned long);
extern unsigned long strlen(const char *);
typedef struct _IO_FILE FILE;
extern FILE *stderr;
typedef unsigned char uint8_t;
typedef unsigned short uint16_t;
typedef unsigned int uint32_t;
typedef unsigned long long uint64_t;
typedef void *pointer;

/* real libdbus-1.so.3 (1.8.20) ABI */
extern pointer dbus_bus_get(int, void *);
extern int dbus_bus_request_name(pointer, const char *, unsigned int, void *);
extern void dbus_bus_add_match(pointer, const char *, void *);
extern void dbus_error_init(void *);
extern int dbus_error_is_set(const void *);
extern void dbus_error_free(void *);
extern int dbus_connection_read_write(pointer, int);
extern pointer dbus_connection_pop_message(pointer);
extern int dbus_message_get_type(pointer);
extern const char *dbus_message_get_member(pointer);
extern const char *dbus_message_get_interface(pointer);
extern const char *dbus_message_get_signature(pointer);
extern unsigned int dbus_message_get_serial(pointer);
extern pointer dbus_message_new_method_return(pointer);
extern pointer dbus_message_new_signal(const char *, const char *, const char *);
extern void dbus_message_iter_init_append(pointer, void *);
extern int dbus_message_iter_append_basic(void *, int, const void *);
extern int dbus_message_iter_open_container(void *, int, const char *, void *);
extern int dbus_message_iter_close_container(void *, void *);
extern int dbus_message_iter_get_arg_type(void *);
extern void dbus_message_iter_get_fixed_array(void *, const void **, int *);
extern int dbus_message_iter_init(pointer, void *);
extern int dbus_connection_send(pointer, pointer, unsigned int *);
extern void dbus_connection_flush(pointer);
extern void dbus_message_unref(pointer);

#define DBUS_BUS_SYSTEM 1
#define DBUS_MESSAGE_TYPE_METHOD_CALL 1
#define DBUS_TYPE_STRING 's'
#define DBUS_TYPE_BYTE 'y'
#define DBUS_TYPE_ARRAY ((int)'a')

typedef union { void *align[32]; unsigned char raw[256]; } nac_slot;
struct nac_error_head { const char *name; const char *message; };

#define RADIO_NAME \
    "com.continental_corporation.DBus.radioservices.RadioMessageService"
#define RADIO_PATH "/RadioServicesDBusServer"
#define RADIO_IFACE "com.continental_corporation.DBus.RadioMessageInterface"
#define HW_NAME "com.continental_corporation.DBus.radioservices.HwModule"
#define HW_PATH "/ModuleHwInfo"
#define HW_IFACE "com.continental_corporation.DBus.RadioHwModule"
#define TMC_NAME "com.continental_corporation.DBus.radioservices.TMCService"
#define TMC_PATH "/TMCDBusServer"
#define TMC_IFACE "com.continental_corporation.DBus.TMCMessageInterface"
#define AUDIOSRC_NAME \
    "com.continental_corporation.DBus.radioservices.AudioSource"
#define LIFECYCLE_NAME \
    "com.continental_corporation.DBus.radioservices.LifeCycleConsumer"
#define MODLOADER_NAME \
    "com.continental_corporation.DBus.radioservices.ModuleLoader"
#define PROFMGR_NAME \
    "com.continental_corporation.DBus.radioservices.ProfileManagerConsumer"

static int cstreq(const char *a, const char *b)
{
    if (!a || !b) return 0;
    while (*a && *a == *b) { a++; b++; }
    return *a == *b;
}

static void hexdump(const char *tag, const unsigned char *p, int n)
{
    int i;
    char line[200];
    for (i = 0; i < n && i < 48; i++) {
        unsigned int v = p[i];
        const char *h = "0123456789abcdef";
        line[i * 2] = h[v >> 4];
        line[i * 2 + 1] = h[v & 15];
        if (i == 47) line[i * 2 + 2] = 0;
    }
    if (n == 0) line[0] = 0;
    line[(n < 48 ? n : 48) * 2] = 0;
    fprintf(stderr, "%s len=%d hex=%s\n", tag, n, line);
}

static void send_empty_return(pointer conn, pointer msg)
{
    pointer ret = dbus_message_new_method_return(msg);
    if (ret) {
        unsigned int out = 0;
        dbus_connection_send(conn, ret, &out);
        dbus_connection_flush(conn);
        dbus_message_unref(ret);
    }
}

/* radioCommand/radioMessage are declared as returning ay. QtDBus reports an
 * "Unexpected reply signature" (and the client retries) if the return body is
 * absent, so always append an array of bytes. */
static void send_ay_return(pointer conn, pointer msg,
                           const unsigned char *data, int len)
{
    pointer ret = dbus_message_new_method_return(msg);
    nac_slot it[2];
    int i;
    if (!ret) return;
    dbus_message_iter_init_append(ret, &it[0]);
    if (dbus_message_iter_open_container(&it[0], DBUS_TYPE_ARRAY, "y", &it[1])) {
        for (i = 0; i < len; i++) {
            uint8_t b = data[i];
            dbus_message_iter_append_basic(&it[1], DBUS_TYPE_BYTE, &b);
        }
        dbus_message_iter_close_container(&it[0], &it[1]);
        {
            unsigned int out = 0;
            if (dbus_connection_send(conn, ret, &out))
                dbus_connection_flush(conn);
        }
    }
    dbus_message_unref(ret);
}

/* Serialized BRS status frame: 0xE0, opcode, 2-byte (version/length), payload.
 * The exact field layouts are derived from CDBusSerializer::tunerTuneInformation
 * etc. in libRadioServicesPlugin.so; see notes/W3-RADIO-AUDIO.md. */
static void emit_status(pointer conn, const unsigned char *body, int len)
{
    /* brsCore's GDBus skeleton exports the status stream as the signal
     * `radioMessage(ay)` on RadioMessageInterface; `onStatusReceived` is only
     * the client-side C++ slot name connected to it. */
    pointer sig = dbus_message_new_signal(RADIO_PATH, RADIO_IFACE,
                                          "radioMessage");
    nac_slot it[2];
    if (!sig) return;
    dbus_message_iter_init_append(sig, &it[0]);
    if (dbus_message_iter_open_container(&it[0], DBUS_TYPE_ARRAY, "y", &it[1])) {
        int i;
        for (i = 0; i < len; i++) {
            uint8_t b = body[i];
            dbus_message_iter_append_basic(&it[1], DBUS_TYPE_BYTE, &b);
        }
        dbus_message_iter_close_container(&it[0], &it[1]);
        {
            unsigned int out = 0;
            if (dbus_connection_send(conn, sig, &out)) {
                dbus_connection_flush(conn);
                fprintf(stderr, "NAC_MOCK_RADIO_TX frame_len=%d op=0x%02x\n",
                        len, len > 1 ? body[1] : 0);
            }
        }
    }
    dbus_message_unref(sig);
}

static int put_u8(unsigned char *f, int o, unsigned int v)
{ f[o++] = (unsigned char)v; return o; }
static int put_u16(unsigned char *f, int o, unsigned int v)
{ f[o++] = (unsigned char)(v >> 8); f[o++] = (unsigned char)v; return o; }
static int put_u32(unsigned char *f, int o, unsigned long v)
{ f[o++] = (unsigned char)(v >> 24); f[o++] = (unsigned char)(v >> 16);
  f[o++] = (unsigned char)(v >> 8); f[o++] = (unsigned char)v; return o; }
static int put_qstring(unsigned char *f, int o, const char *s)
{
    int n = 0, i;
    while (s && s[n]) n++;
    o = put_u32(f, o, (unsigned long)n);
    for (i = 0; i < n; i++) o = put_u16(f, o, (unsigned char)s[i]);
    return o;
}

/* tunerTuneInformation (0x12/0x10/0xA9) field order follows
 * CDBusSerializer::tunerTuneInformation's QDataStream reads.  QStrings are
 * serialized as a 32-bit UTF-16 length + UTF-16BE code units. */
static int build_tune_info(unsigned char *f, int cap)
{
    int o = 4;
    if (cap < 120) return 0;
    o = put_u32(f, o, 0x00004000UL); /* frequency-valid flag */
    o = put_u16(f, o, 0);            /* 0x60 */
    o = put_u8(f, o, 1);             /* 0x55 EBandStatus: FM */
    o = put_u32(f, o, 0);            /* 0x70 */
    o = put_u32(f, o, 0);            /* 0x74 */
    o = put_u8(f, o, 0);             /* 0x56 */
    o = put_u16(f, o, 0);            /* 0x78 */
    o = put_u8(f, o, 0);             /* 0x7a */
    o = put_qstring(f, o, "RTL");    /* first program/station name */
    o = put_u8(f, o, 0);             /* 0x57 */
    o = put_u8(f, o, 0);             /* 0x58 */
    o = put_u8(f, o, 0);             /* 0x59 */
    o = put_u8(f, o, 0);             /* 0x5a */
    o = put_u8(f, o, 0);             /* 0x5b */
    o = put_u8(f, o, 0);             /* 0x5c */
    o = put_u16(f, o, 0);            /* 0x80 */
    o = put_u8(f, o, 0);             /* 0x82 */
    o = put_qstring(f, o, "");       /* second string */
    o = put_u16(f, o, 0);            /* 0x62 */
    o = put_u16(f, o, 8760);         /* 0x64: 87.60 MHz in 10 kHz units */
    o = put_u16(f, o, 0);            /* 0x88 */
    o = put_u8(f, o, 0);             /* 0x8a */
    o = put_qstring(f, o, "");       /* third string */
    o = put_u8(f, o, 0);             /* 0x5d */
    o = put_u8(f, o, 0);             /* 0x5e */
    o = put_u16(f, o, 0);            /* 0x66 */
    o = put_u8(f, o, 0);             /* 0x5f */
    o = put_u16(f, o, 0);            /* 0x68 */
    o = put_u16(f, o, 0);            /* 0x6a */
    o = put_u16(f, o, 0);            /* tail */
    return o;
}

/* Build the matching status frame for one serialized radio command.  The
 * command is a QDataStream blob prefixed by a 32-bit little-endian length:
 *   06 00 00 00 d0 b0 00 02 02 0e
 * The 0xD0 is CDBusSerializer::createHeader's magic; the opcode follows it.
 * Only status frames (0xE0) are parsed by CTunerImpl::onStatusReceived. */
static int build_response(const unsigned char *arg, int n, unsigned char *f,
                          int cap)
{
    const unsigned char *cmd;
    int clen = 0, i;
    unsigned char op, resp, reqhdr;
    if (!arg || n < 2) return 0;
    if (n >= 6 && (arg[4] == 0xD0 || arg[4] == 0xD1 ||
                   arg[4] == 0x50 || arg[4] == 0x10)) {
        cmd = arg + 4;
        clen = n - 4;
        /* Trust the little-endian length only when sane. */
        if (arg[0] && (arg[0] | (arg[1] << 8)) <= clen)
            clen = arg[0] | (arg[1] << 8);
    } else if (arg[0] == 0xD0 || arg[0] == 0xD1 ||
               arg[0] == 0x50 || arg[0] == 0x10) {
        cmd = arg;
        clen = n;
    } else {
        return 0;
    }
    if (clen < 2) return 0;
    reqhdr = cmd[0];
    op = cmd[1];
    if (reqhdr != 0xD0) {
        /* Extended/AR/DR commands use their own status header, exactly
         * request+0x10: 0xD1->0xE1, 0x50->0x60, 0x10->0x20. */
        if (cap < 40) return 0;
        for (i = 0; i < cap; i++) f[i] = 0;
        f[0] = (unsigned char)(reqhdr + 0x10);
        f[1] = op;
        return 40;
    }
    resp = (unsigned char)(op + 1);
    if (op == 0xA1) resp = 0xA2;      /* tuner state */
    else if (op == 0xAB) resp = 0xAB;  /* tune information status */
    else if (op == 0x12 || op == 0x10 || op == 0xA9) resp = 0x12;
    else if (op == 0x60 || op == 0x61) resp = 0x60;
    else if (op == 0xB0) resp = 0xB0;  /* interface version status */
    else if (op == 0x23 || op == 0x42 || op == 0x0E || op == 0x05 ||
             op == 0x0A || op == 0x16 || op == 0x32 || op == 0x54 ||
             op == 0x08 || op == 0x03) resp = op;
    if (cap < 40) return 0;
    for (i = 0; i < cap; i++) f[i] = 0;
    f[0] = 0xE0;
    f[1] = resp;
    f[2] = 0;
    f[3] = 0;
    if (op == 0x0E) { f[4] = 1; f[5] = 0; }   /* one tuner */
    else if (op == 0x05) {
        /* 16-bit availability mask with bit 0x20, then a band byte: bit 2
         * selects the analog band group and bit 1 selects FM. */
        f[4] = 0x00; f[5] = 0x20; f[6] = 0x03;
    } else if (resp == 0xA2) { f[4] = 0x02; } /* tuner ready */
    else if (op == 0x0A) {
        /* tunerTuneConfBandRangeChanged: band command 0x0001 (FM), then
         * min=87500, max=108000 kHz, manual step 1, automatic step 1. */
        f[4] = 0x00; f[5] = 0x01;
        f[6] = 0x00; f[7] = 0x01; f[8] = 0x55; f[9] = 0xcc;
        f[10] = 0x00; f[11] = 0x01; f[12] = 0xa5; f[13] = 0xe0;
        f[14] = 0x01; f[15] = 0x01;
    } else if (resp == 0x12) {
        int o = build_tune_info(f, cap);
        f[0] = 0xE0; f[1] = 0x12; f[2] = 0; f[3] = 0;
        return o;
    }
    return 40;
}

__attribute__((constructor)) static void nac_radio_mock_ctor(void)
{
    const char *secs_env = getenv("NAC_MOCK_RADIO_SECS");
    const char *data_env = getenv("NAC_MOCK_RADIO_DATA");
    const char *trace_env = getenv("NAC_MOCK_RADIO_TRACE");
    long secs = secs_env ? strtol(secs_env, 0, 10) : 36000;
    int with_data = !(data_env && data_env[0] == '0');
    int trace = !(trace_env && trace_env[0] == '0');
    pointer conn;
    nac_slot err;
    const char *ename;
    long ticks = 0;
    int seen = 0;

    if (secs <= 0) return;
    dbus_error_init(&err);
    conn = dbus_bus_get(DBUS_BUS_SYSTEM, &err);
    if (dbus_error_is_set(&err) || !conn) {
        ename = ((struct nac_error_head *)&err)->name;
        fprintf(stderr, "NAC_MOCK_RADIO_NO_BUS err=%s\n", ename ? ename : "(null)");
        dbus_error_free(&err);
        return;
    }
    dbus_error_free(&err);

    {
        int rc;
        dbus_error_init(&err);
        rc = dbus_bus_request_name(conn, RADIO_NAME, 0, &err);
        if (dbus_error_is_set(&err)) {
            ename = ((struct nac_error_head *)&err)->name;
            fprintf(stderr, "NAC_MOCK_RADIO_NAME_FAIL name=%s err=%s\n",
                    RADIO_NAME, ename ? ename : "(null)");
            dbus_error_free(&err);
        } else {
            fprintf(stderr, "NAC_MOCK_RADIO_NAME_OWNED name=%s rc=%d\n", RADIO_NAME, rc);
        }
        dbus_error_init(&err);
        rc = dbus_bus_request_name(conn, HW_NAME, 0, &err);
        if (dbus_error_is_set(&err)) {
            dbus_error_free(&err);
        } else {
            fprintf(stderr, "NAC_MOCK_RADIO_NAME_OWNED name=%s rc=%d\n", HW_NAME, rc);
        }
        dbus_error_init(&err);
        rc = dbus_bus_request_name(conn, TMC_NAME, 0, &err);
        if (dbus_error_is_set(&err)) {
            dbus_error_free(&err);
        } else {
            fprintf(stderr, "NAC_MOCK_RADIO_NAME_OWNED name=%s rc=%d\n", TMC_NAME, rc);
        }
        {
            static const char *const extra_names[] = {
                AUDIOSRC_NAME, LIFECYCLE_NAME, MODLOADER_NAME, PROFMGR_NAME
            };
            int k;
            for (k = 0; k < 4; k++) {
                dbus_error_init(&err);
                rc = dbus_bus_request_name(conn, extra_names[k], 0, &err);
                if (dbus_error_is_set(&err)) {
                    ename = ((struct nac_error_head *)&err)->name;
                    fprintf(stderr, "NAC_MOCK_RADIO_NAME_FAIL name=%s err=%s\n",
                            extra_names[k], ename ? ename : "(null)");
                    dbus_error_free(&err);
                } else {
                    fprintf(stderr, "NAC_MOCK_RADIO_NAME_OWNED name=%s rc=%d\n",
                            extra_names[k], rc);
                }
            }
        }
    }
    fprintf(stderr, "NAC_MOCK_RADIO_SERVICE_READY name=%s path=%s data=%d\n",
            RADIO_NAME, RADIO_PATH, with_data);

    while (ticks < secs * 10) {
        pointer msg;
        dbus_connection_read_write(conn, 100);
        ticks++;
        if (ticks % 1000 == 0)
            fprintf(stderr, "NAC_MOCK_RADIO_TICK ticks=%ld seen=%d\n", ticks, seen);
        while ((msg = dbus_connection_pop_message(conn)) != 0) {
            seen++;
            if (dbus_message_get_type(msg) == DBUS_MESSAGE_TYPE_METHOD_CALL) {
                const char *member = dbus_message_get_member(msg);
                const char *iface = dbus_message_get_interface(msg);
                if (trace)
                    fprintf(stderr, "NAC_MOCK_RADIO_RX member=%s iface=%s sig=%s serial=%u\n",
                            member ? member : "(null)",
                            iface ? iface : "(null)",
                            dbus_message_get_signature(msg),
                            dbus_message_get_serial(msg));
                if (cstreq(member, "radioCommand") ||
                    cstreq(member, "radioMessage")) {
                    nac_slot it;
                    int n = 0;
                    const unsigned char *arg = 0;
                    if (dbus_message_iter_init(msg, &it) &&
                        dbus_message_iter_get_arg_type(&it) == DBUS_TYPE_ARRAY) {
                        const void *p = 0;
                        dbus_message_iter_get_fixed_array(&it, &p, &n);
                        arg = (const unsigned char *)p;
                        if (p && n > 0)
                            hexdump("NAC_MOCK_RADIO_CMD", arg, n);
                        else
                            fprintf(stderr, "NAC_MOCK_RADIO_CMD empty\n");
                    }
                    /* The client uses a Blocking radioCommand; brsCore replies
                     * with the serialized command result (ay). The
                     * asynchronous state updates arrive as onStatusReceived
                     * signals. */
                    {
                        unsigned char out[160];
                        int outlen = build_response(arg, n, out, sizeof(out));
                        /* brsCore's radioCommand is annotated
                         * org.freedesktop.DBus.Method.NoReply; the real server
                         * sends no method_return. The state is delivered as the
                         * radioMessage(ay) signal. */
                        if (outlen > 0)
                            emit_status(conn, out, outlen);
                    }
                } else {
                    send_empty_return(conn, msg);
                }
            }
            dbus_message_unref(msg);
        }
        /* Periodic status burst once the app has started talking to us.
         * 0xE0 = status header; 0xA2 = tunerState. CDBusSerializer::tunerState
         * consumes one state byte (2 is remapped to 0 internally). 0xAB is
         * tunerTuneInformationStatus, a short command acknowledgement. More
         * frames (band/tune/list) are added after the field layout is
         * confirmed from a request trace. */
        if (with_data && seen >= 1 && (ticks % 50) == 0) {
            unsigned char f[8];
            f[0] = 0xE0; f[1] = 0xA2; f[2] = 0x00; f[3] = 0x00; f[4] = 0x02;
            emit_status(conn, f, 5);
            f[0] = 0xE0; f[1] = 0xAB; f[2] = 0x00; f[3] = 0x00;
            f[4] = 0x00; f[5] = 0x00;
            emit_status(conn, f, 6);
        }
    }
    fprintf(stderr, "NAC_MOCK_RADIO_DONE seen=%d ticks=%ld\n", seen, ticks);
    dbus_connection_flush(conn);
    _exit(0);
}
