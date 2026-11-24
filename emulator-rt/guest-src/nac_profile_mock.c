/*
 * libNacProfileMock.so - minimal stand-in for the AFW ProfileManagement
 * service that the shipped UserSwitchDetection QSF plugin talks to.
 *
 * Why this exists (evidence: notes/RE-HMIAFKW.md, notes/REAL-APPS.md):
 *  - The master (/usr/bin/ovip/UIFwkMasterProcess) initializes only from
 *    HMIMaster::onUserChangeDetected(), i.e. after its ApplicationLifecycle
 *    receives a user-switch event.
 *  - In the diagnostic lane the real ApplicationFwkCore (libAEC) is replaced by
 *    the documented debug registration reply service, so the AFW extension
 *    that owns com.ovip.afw.ProfileManagement is not running. The shipped
 *    QSF plugin libUserSwitchDetection.so loads inside the master and calls
 *    registerMe() on com.ovip.afw.ProfileManagement, which then has no owner.
 *  - This helper owns that exact bus name/path/interface and delivers the
 *    stock notifyClient() signal (clientId, seat, user, operation) to the
 *    registered client. The plugin then emits its normal userSwitchDetected()
 *    local signal; the master's own lifecycle code does the rest.
 *
 * It is a data/service mock only: it implements the documented AFW D-Bus
 * surface the plugin calls (registerMe/unregisterMe/stopped/confirm), answers
 * every method with an empty reply, and emits notifyClient signals with
 * operation 1 (detected) and 2 (synchronized) for seat 1 / user 1.
 *
 * Build: -nostdlib shared object linked against the guest's real
 * libdbus-1.so.3 + libc (same ABI pattern as libNacRegReply.so). Preloaded into
 * a sacrificial `busybox sleep`; the constructor owns the name and loops.
 *
 * Env:
 *   NAC_PROFILE_MOCK_USER (default 1)  human user id in notifyClient
 *   NAC_PROFILE_MOCK_SEAT (default 1)  fallback seat when registerMe omits it
 */
extern int fprintf(void *, const char *, ...);
extern int strcmp(const char *, const char *);
extern char *getenv(const char *);
extern long strtol(const char *, char **, int);
extern void _exit(int);

typedef void *pointer;
typedef int int32_t;
typedef unsigned int uint32_t;
typedef struct _IO_FILE FILE;
extern FILE *stderr;

/* libdbus-1.so.3 (1.8.20) ABI */
extern pointer dbus_bus_get(int, void *);
extern int dbus_bus_request_name(pointer, const char *, unsigned int, void *);
extern void dbus_error_init(void *);
extern int dbus_error_is_set(const void *);
extern void dbus_error_free(void *);
extern int dbus_connection_read_write(pointer, int);
extern pointer dbus_connection_pop_message(pointer);
extern void dbus_connection_flush(pointer);
extern int dbus_connection_send(pointer, pointer, unsigned int *);
extern void dbus_connection_unref(pointer);
extern void dbus_connection_set_exit_on_disconnect(pointer, int);
extern int dbus_message_get_type(pointer);
extern const char *dbus_message_get_member(pointer);
extern pointer dbus_message_new_method_return(pointer);
extern pointer dbus_message_new_signal(const char *, const char *, const char *);
extern int dbus_message_get_args(pointer, void *, int, ...);
extern void dbus_message_iter_init_append(pointer, void *);
extern int dbus_message_iter_append_basic(void *, int, const void *);
extern void dbus_message_unref(pointer);

#define DBUS_BUS_SYSTEM 1
#define DBUS_MESSAGE_TYPE_METHOD_CALL 1
#define DBUS_TYPE_STRING ((int)'s')
#define DBUS_TYPE_INT32 ((int)'i')
#define DBUS_TYPE_INVALID 0
#define DBUS_REQUEST_NAME_REPLY_PRIMARY_OWNER 1

#define PROFILE_NAME "com.ovip.afw.ProfileManagement"
#define PROFILE_SERVICE_NAME "com.ovip.afw.ProfileManagementService"
#define PROFILE_PATH "/com/ovip/afw/ProfileManagement/ProfileManagementService"
#define PROFILE_IFACE \
    "com.ovip.afw.ProfileManagement.ProfileManagementService.ProfileManagementServiceInterface"

/* Oversized, pointer-aligned stand-in for libdbus' opaque iterator/error. */
typedef union { void *align[32]; unsigned char raw[256]; } nac_slot;

static char client_id[128];
static int client_seat;
static int have_client;

static int cstreq(const char *a, const char *b) {
    if (!a || !b) return 0;
    while (*a && *a == *b) { a++; b++; }
    return *a == *b;
}

static void send_empty_reply(pointer conn, pointer call) {
    pointer ret = dbus_message_new_method_return(call);
    if (ret) {
        dbus_connection_send(conn, ret, 0);
        dbus_connection_flush(conn);
        dbus_message_unref(ret);
    }
}

/* notifyClient(QString clientId, int seat, int user, int operation) */
static void send_notify(pointer conn, int operation, int user) {
    pointer sig;
    nac_slot it[1];
    const char *s = client_id;
    int32_t seat = client_seat;
    int32_t u = user;
    int32_t op = operation;
    if (!have_client || !conn) return;
    sig = dbus_message_new_signal(PROFILE_PATH, PROFILE_IFACE, "notifyClient");
    if (!sig) return;
    dbus_message_iter_init_append(sig, &it[0]);
    dbus_message_iter_append_basic(&it[0], DBUS_TYPE_STRING, &s);
    dbus_message_iter_append_basic(&it[0], DBUS_TYPE_INT32, &seat);
    dbus_message_iter_append_basic(&it[0], DBUS_TYPE_INT32, &u);
    dbus_message_iter_append_basic(&it[0], DBUS_TYPE_INT32, &op);
    dbus_connection_send(conn, sig, 0);
    dbus_connection_flush(conn);
    dbus_message_unref(sig);
}

static void handle_call(pointer conn, pointer msg) {
    const char *member = dbus_message_get_member(msg);
    if (cstreq(member, "registerMe")) {
        nac_slot err;
        const char *cid = 0;
        int32_t seat = client_seat;
        dbus_error_init(&err);
        /* The shipped plugin sends (s clientId, i seat); tolerate (i,s)/(s). */
        if (!dbus_message_get_args(msg, &err, DBUS_TYPE_STRING, &cid,
                                   DBUS_TYPE_INT32, &seat, DBUS_TYPE_INVALID)) {
            if (dbus_error_is_set(&err)) dbus_error_free(&err);
            dbus_error_init(&err);
            {
                int32_t seat2 = client_seat;
                if (dbus_message_get_args(msg, &err, DBUS_TYPE_INT32, &seat2,
                                          DBUS_TYPE_STRING, &cid,
                                          DBUS_TYPE_INVALID)) {
                    seat = seat2;
                } else {
                    if (dbus_error_is_set(&err)) dbus_error_free(&err);
                    cid = 0;
                }
            }
        }
        if (cid && cid[0]) {
            int i = 0;
            while (cid[i] && i < (int)sizeof(client_id) - 1) {
                client_id[i] = cid[i];
                ++i;
            }
            client_id[i] = 0;
            client_seat = seat;
            have_client = 1;
            fprintf(stderr, "NAC_MOCK_PROFILE_REGISTER client=%s seat=%d\n",
                    client_id, client_seat);
        } else {
            fprintf(stderr, "NAC_MOCK_PROFILE_REGISTER noclient seat=%d\n", seat);
        }
    }
    send_empty_reply(conn, msg);
}

__attribute__((constructor)) static void nac_profile_mock_main(void) {
    nac_slot err;
    pointer conn;
    int rc;
    long ticks = 0;
    int notified = 0;
    int user = 1;

    {
        const char *v = getenv("NAC_PROFILE_MOCK_USER");
        if (v && v[0]) user = (int)strtol(v, 0, 10);
        v = getenv("NAC_PROFILE_MOCK_SEAT");
        client_seat = (v && v[0]) ? (int)strtol(v, 0, 10) : 1;
        if (client_seat <= 0) client_seat = 1;
    }
    dbus_error_init(&err);
    conn = dbus_bus_get(DBUS_BUS_SYSTEM, &err);
    if (!conn) {
        fprintf(stderr, "NAC_MOCK_PROFILE_NO_BUS\n");
        return;
    }
    dbus_connection_set_exit_on_disconnect(conn, 0);
    rc = dbus_bus_request_name(conn, PROFILE_NAME, 0, &err);
    if (rc != DBUS_REQUEST_NAME_REPLY_PRIMARY_OWNER) {
        /* The real AFW (or another mock) owns the name: stay out of the way. */
        fprintf(stderr, "NAC_MOCK_PROFILE_NAME_BUSY rc=%d\n", rc);
        return;
    }
    fprintf(stderr, "NAC_MOCK_PROFILE_NAME_OWNED name=%s\n", PROFILE_NAME);
    /* Sibling alias used by libProfileManagementService.so for onSetUser /
     * onUnsetUser (the QSF ProfileManagementService client plugin). */
    rc = dbus_bus_request_name(conn, PROFILE_SERVICE_NAME, 0, &err);
    fprintf(stderr, "NAC_MOCK_PROFILE_SERVICE_NAME rc=%d name=%s\n",
            rc, PROFILE_SERVICE_NAME);

    while (1) {
        pointer msg;
        dbus_connection_read_write(conn, 100);
        ++ticks;
        while ((msg = dbus_connection_pop_message(conn)) != 0) {
            if (dbus_message_get_type(msg) == DBUS_MESSAGE_TYPE_METHOD_CALL)
                handle_call(conn, msg);
            dbus_message_unref(msg);
        }
        if (have_client && notified == 0 && ticks >= 15) {
            /* ~1.5 s after registerMe: user detected for the seat. */
            send_notify(conn, 1, user);
            fprintf(stderr, "NAC_MOCK_PROFILE_NOTIFY op=1 client=%s seat=%d user=%d\n",
                    client_id, client_seat, user);
            notified = 1;
        } else if (have_client && notified == 1 && ticks >= 45) {
            /* ~4.5 s after registration: synchronized state. */
            send_notify(conn, 2, user);
            fprintf(stderr, "NAC_MOCK_PROFILE_NOTIFY op=2 client=%s seat=%d user=%d\n",
                    client_id, client_seat, user);
            notified = 2;
        }
    }
}
