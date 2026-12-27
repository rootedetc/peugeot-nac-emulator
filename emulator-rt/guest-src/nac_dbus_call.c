/* nac_dbus_call.c - tiny generic D-Bus method sender for the diagnostic guest.
 *
 * Why this exists: the firmware image ships dbus 1.8 tools, and dbus-send
 * cannot express VARIANT arguments. The stock UIFwk ClientBroker API takes
 * `v` (variant) application ids, so the HMI/master can only be driven through
 * a real libdbus client.
 *
 * Built as a -nostdlib shared object linked against the guest's real
 * libdbus-1.so.3 and preloaded into an existing guest program (busybox). A
 * zig-linked executable segfaults on this eglibc 2.18 image, so the bridge
 * pattern is reused: the constructor performs one call described by
 *   NAC_DBUS_CALL="dest|path|interface.method|spec|spec|..."
 * and exits the host program. Specs: v:<sig>:<value> puts one basic type into a
 * variant; <sig>:<value> appends a plain basic type. sig chars: s i u t x b y o.
 * Diagnostic only; the target is never modified.
 */
extern int fprintf(void *, const char *, ...);
extern int printf(const char *, ...);
extern char *getenv(const char *);
extern char *strchr(const char *, int);
extern char *strrchr(const char *, int);
extern char *strncpy(char *, const char *, unsigned long);
extern int strcmp(const char *, const char *);
extern void *memset(void *, int, unsigned long);
extern long strtol(const char *, char **, int);
extern unsigned long strtoul(const char *, char **, int);
extern unsigned long long strtoull(const char *, char **, int);
extern void _exit(int);
typedef struct _IO_FILE FILE;
extern FILE *stderr;
typedef unsigned int uint32_t;
typedef unsigned long long uint64_t;
typedef int int32_t;
typedef unsigned char uint8_t;
typedef void *pointer;

/* Real libdbus-1.so.3 (dbus 1.8.13) prototypes; the cross sysroot has no
 * headers, but this ABI is stable and the .so records the NEEDED library. */
extern pointer dbus_bus_get(int, void *);
extern pointer dbus_message_new_method_call(const char *, const char *, const char *, const char *);
extern void dbus_message_iter_init_append(pointer, void *);
extern int dbus_message_iter_open_container(void *, int, const char *, void *);
extern int dbus_message_iter_append_basic(void *, int, const void *);
extern int dbus_message_iter_close_container(void *, void *);
extern int dbus_message_set_no_reply(pointer, int);
extern int dbus_connection_send(pointer, pointer, uint32_t *);
extern void dbus_connection_flush(pointer);
extern void dbus_message_unref(pointer);
extern int dbus_message_get_type(pointer);
extern void dbus_error_init(void *);
extern pointer dbus_connection_send_with_reply_and_block(pointer, pointer, int, void *);
extern int fflush(void *);

/* Real DBusError layout (dbus 1.8, stable ABI). */
typedef struct {
    const char *name;
    const char *message;
    unsigned int dummy1:1, dummy2:1, dummy3:1, dummy4:1, dummy5:1;
    void *padding1;
} DBusError;

#define TYPE_STRING 's'
#define TYPE_INT32 'i'
#define TYPE_UINT32 'u'
#define TYPE_UINT64 't'
#define TYPE_INT64 'x'
#define TYPE_BOOLEAN 'b'
#define TYPE_BYTE 'y'
#define TYPE_OBJPATH 'o'
#define TYPE_VARIANT 'v'
#define TYPE_STRUCT 'r'
#define BUS_SYSTEM 1

static int append_one(void *iter, const char *sig, const char *value)
{
    int type = (int)(unsigned char)sig[0];
    if (type == TYPE_STRING || type == TYPE_OBJPATH) {
        const char *s = value;
        return dbus_message_iter_append_basic(iter, type, &s);
    }
    if (type == TYPE_INT32) {
        int32_t v = (int32_t)strtol(value, 0, 10);
        return dbus_message_iter_append_basic(iter, type, &v);
    }
    if (type == TYPE_UINT32) {
        uint32_t v = (uint32_t)strtoul(value, 0, 10);
        return dbus_message_iter_append_basic(iter, type, &v);
    }
    if (type == TYPE_BYTE) {
        uint8_t v = (uint8_t)strtoul(value, 0, 10);
        return dbus_message_iter_append_basic(iter, type, &v);
    }
    if (type == TYPE_UINT64 || type == TYPE_INT64) {
        uint64_t v = (uint64_t)strtoull(value, 0, 10);
        return dbus_message_iter_append_basic(iter, type, &v);
    }
    if (type == TYPE_BOOLEAN) {
        uint32_t v = (uint32_t)(strcmp(value, "0") != 0 && strcmp(value, "false") != 0);
        return dbus_message_iter_append_basic(iter, type, &v);
    }
    fprintf(stderr, "nac-dbus-call: unsupported type '%c'\n", type);
    return 0;
}

static char *split_field(char **cursor)
{
    char *start = *cursor;
    char *sep;
    if (!start) return 0;
    sep = strchr(start, '|');
    if (sep) {
        *sep = '\0';
        *cursor = sep + 1;
    } else {
        *cursor = 0;
    }
    return start;
}

__attribute__((constructor)) static void nac_dbus_call_ctor(void)
{
    char buf[1024];
    char interface[256];
    char iterbuf[128];
    char subbuf[128];
    const char *all = getenv("NAC_DBUS_CALL");
    if (!all) return;
    strncpy(buf, all, sizeof(buf) - 1);
    buf[sizeof(buf) - 1] = '\0';
    char *cursor = buf;

    char *dest = split_field(&cursor);
    char *path = split_field(&cursor);
    char *method = split_field(&cursor);
    if (!dest || !path || !method) {
        fprintf(stderr, "nac-dbus-call: NAC_DBUS_CALL incomplete\n");
        _exit(1);
    }
    const char *dot = strrchr(method, '.');
    if (!dot || (unsigned long)(dot - method) >= sizeof(interface)) {
        fprintf(stderr, "nac-dbus-call: interface.method required\n");
        _exit(1);
    }
    {
        unsigned long n = (unsigned long)(dot - method);
        for (unsigned long i = 0; i < n; i++) interface[i] = method[i];
        interface[n] = '\0';
    }
    pointer conn = dbus_bus_get(BUS_SYSTEM, 0);
    if (!conn) {
        fprintf(stderr, "nac-dbus-call: system bus connect failed\n");
        _exit(1);
    }
    pointer msg = dbus_message_new_method_call(dest, path, interface, dot + 1);
    if (!msg) { fprintf(stderr, "nac-dbus-call: message failed\n"); _exit(1); }
    memset(iterbuf, 0, sizeof(iterbuf));
    dbus_message_iter_init_append(msg, iterbuf);
    char *spec;
    while ((spec = split_field(&cursor)) != 0) {
        const char *c1 = strchr(spec, ':');
        if (!c1) { fprintf(stderr, "nac-dbus-call: bad spec\n"); _exit(1); }
        if (spec[0] == 'V' && (unsigned long)(c1 - spec) == 1) {
            /* V:<string> = variant containing the ClientId wire form (s):
             * a structure with one QString (ClientIdentification::ClientId). */
            memset(subbuf, 0, sizeof(subbuf));
            if (!dbus_message_iter_open_container(iterbuf, TYPE_VARIANT, "(s)", subbuf)) _exit(1);
            {
                union { void *align[8]; unsigned char raw[128]; } structbuf;
                const char *val = c1 + 1;
                if (val[0] == 's' && val[1] == ':') val += 2; /* accept V:s:<value> too */
                memset(&structbuf, 0, sizeof(structbuf));
                if (!dbus_message_iter_open_container(subbuf, TYPE_STRUCT, 0, &structbuf)) _exit(1);
                if (!append_one(&structbuf, "s", val)) _exit(1);
                if (!dbus_message_iter_close_container(subbuf, &structbuf)) _exit(1);
            }
            if (!dbus_message_iter_close_container(iterbuf, subbuf)) _exit(1);
        } else if ((unsigned long)(c1 - spec) == 1 && spec[0] == TYPE_VARIANT) {
            const char *c2 = strchr(c1 + 1, ':');
            if (!c2 || (unsigned long)(c2 - c1 - 1) != 1) { _exit(1); }
            char sig[2] = { c1[1], 0 };
            memset(subbuf, 0, sizeof(subbuf));
            if (!dbus_message_iter_open_container(iterbuf, TYPE_VARIANT, sig, subbuf)) _exit(1);
            if (!append_one(subbuf, sig, c2 + 1)) _exit(1);
            if (!dbus_message_iter_close_container(iterbuf, subbuf)) _exit(1);
        } else {
            char sig[2] = { spec[0], 0 };
            if (!append_one(iterbuf, sig, c1 + 1)) _exit(1);
        }
    }
    uint32_t serial = 0;
    const char *wait_s = getenv("NAC_DBUS_CALL_WAIT_MS");
    int wait_ms = wait_s ? (int)strtol(wait_s, 0, 10) : 0;
    if (wait_ms > 0) {
        /* Opt-in reply wait (NAC_DBUS_CALL_WAIT_MS>0): block for the method
         * return / error and print it, so the caller can log the real D-Bus
         * result (ok vs ServiceUnknown etc.) instead of a blind send. */
        DBusError err;
        pointer reply;
        dbus_error_init(&err);
        reply = dbus_connection_send_with_reply_and_block(conn, msg, wait_ms, &err);
        if (!reply) {
            printf("REPLY error=%s msg=%s\n",
                   err.name ? err.name : "org.freedesktop.DBus.Error.Failed",
                   err.message ? err.message : "");
        } else {
            printf("REPLY ok type=%d\n", dbus_message_get_type(reply));
            dbus_message_unref(reply);
        }
        dbus_message_unref(msg);
        fflush(0);   /* stdout is pipe-buffered under command substitution */
        _exit(0);
    }
    dbus_message_set_no_reply(msg, 1);
    if (!dbus_connection_send(conn, msg, &serial)) {
        fprintf(stderr, "nac-dbus-call: send failed\n");
        _exit(1);
    }
    dbus_connection_flush(conn);
    printf("SENT %s.%s %s\n", interface, dot + 1, dest);
    dbus_message_unref(msg);
    fflush(0);
    _exit(0);
}
