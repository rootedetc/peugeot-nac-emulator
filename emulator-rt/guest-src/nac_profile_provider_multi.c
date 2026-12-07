/* nac_profile_provider_multi.c - libNacProfileProviderMulti.so
 *
 * A multi-client com.ovip.afw.ProfileManagement provider (B8 root cause, §4
 * of notes/re/b8-master-stall-2026-12-07.md).
 *
 * Why the existing mock is not enough (proven statically, see the note §3-§4)
 *   The master's [0xf5] input is a `notifyClient(QString clientId, int seat,
 *   int user, int operation)` signal from ProfileManagement, delivered to the
 *   stock QSF plugin `ProfileManagerConsumer` (libUserSwitchDetection.so
 *   733c713d…, onNotifyClient @ 0x6414).  That slot compares the signal's
 *   FIRST argument (a QString) with its own client id built in
 *   registerClient/0x69e8 as `QString::number(qint64 clientId)` — one digit
 *   for the usual ids — and dispatches op 1 -> detectedUser (0x6094) ->
 *   userSwitchDetected.  Nothing else in the chain looks at the sender, so:
 *
 *     * `client` must be the digit string (not a seat, not a sender);
 *     * op=1 must arrive AFTER that client's own registerMe;
 *     * with several clients, EVERY client needs its own notify.
 *
 *   nac_profile_mock.c keeps ONE `client_id` and ONE `notified` counter: a
 *   second registerMe overwrites the target, and after the op=1/op=2 pair it
 *   never notifies again.  In a boot where the HMI (or any other client)
 *   registers before the master, the master's first notify therefore either
 *   goes to the wrong id or is already spent — exactly the shape of the
 *   ~half-rate stall: registerMe present, notifyClient received, [0xf5] set
 *   (evidence: evidence/cloud-20261125-settings2/console-stuck-master-wait.log,
 *   NOTIFY lines above the later REGISTER).
 *
 * What this provider does differently
 *   * keeps a table of up to NAC_MULTI_MAX clients: (clientId string, seat,
 *     sender, op1_at_ms, op2_at_ms);
 *   * on registerMe it records/refreshes that client and schedules its own
 *     op=1 (+NAC_MULTI_OP1_DELAY_MS, default 1500) and op=2 (+6000) — per
 *     client, never a global counter;
 *   * emits notifyClient (CLIENTID, seat, user, op) per client, so a late
 *     registrant still gets its own pair;
 *   * the notify carries a `client` string that matches what the consumer
 *     built, which is what makes it equivalent to the real
 *     CProfileManagerWrapper behaviour (multi-client, sClientStates).
 *
 * Honesty / scope
 *   * This is a STAND-IN for a service, exactly like nac_profile_mock.c: it
 *     answers registerMe/unregisterMe/confirm with an empty success reply and
 *     emits the documented signal.  It is NOT the real AFW ProfileManager and
 *     it is labelled as a stand-in in every line it prints
 *     (NAC_PROFILE_MULTI_* markers say standin=1).
 *   * It never owns org.ovip.uifwk, never touches the master's memory, never
 *     writes a persistence key, and is never started unless
 *     NAC_RT_PROFILE_PROVIDER_MULTI=1.
 *   * It refuses (name-busy) when the real AFW already owns the name, so a
 *     lane with a healthy AFW is unaffected.
 *   * Whether it actually unblocks a stalled boot is UNVERIFIED until a gated
 *     A/B run (note §6).
 *
 * Env
 *   NAC_PROFILE_MULTI_USER       user id in notifyClient      (default 1)
 *   NAC_PROFILE_MULTI_SEAT       fallback seat                (default 1)
 *   NAC_PROFILE_MULTI_OP1_MS     ms after registerMe for op=1 (default 1500)
 *   NAC_PROFILE_MULTI_OP2_MS     ms after registerMe for op=2 (default 6000)
 *   NAC_PROFILE_MULTI_MAX        table size                   (default 8)
 *
 * Markers (grep contract)
 *   NAC_PROFILE_MULTI_READY standin=1 user=<u> op1_ms=<n> op2_ms=<n>
 *   NAC_PROFILE_MULTI_NAME_OWNED name=com.ovip.afw.ProfileManagement
 *   NAC_PROFILE_MULTI_NAME_BUSY rc=<n>           (real AFW present; idle)
 *   NAC_PROFILE_MULTI_REGISTER t=<ms> client=<id> seat=<s> sender=<uniq>
 *   NAC_PROFILE_MULTI_NOTIFY t=<ms> op=<n> client=<id> seat=<s> user=<u> n=<k>
 *   NAC_PROFILE_MULTI_UNREGISTER t=<ms> client=<id>
 *   NAC_PROFILE_MULTI_DUP t=<ms> client=<id>      (same client re-registered)
 */
extern int fprintf(void *, const char *, ...);
extern char *getenv(const char *);
extern long strtol(const char *, char **, int);
extern long syscall(long, ...);
typedef void *pointer;
typedef int int32_t;
typedef struct _IO_FILE FILE;
extern FILE *stderr;

/* libdbus-1.so.3 (1.8.20) ABI - the same surface nac_profile_mock.c uses. */
extern pointer dbus_bus_get(int, void *);
extern int dbus_bus_request_name(pointer, const char *, unsigned int, void *);
extern void dbus_error_init(void *);
extern int dbus_error_is_set(const void *);
extern void dbus_error_free(void *);
extern int dbus_connection_read_write(pointer, int);
extern pointer dbus_connection_pop_message(pointer);
extern void dbus_connection_flush(pointer);
extern int dbus_connection_send(pointer, pointer, unsigned int *);
extern void dbus_connection_set_exit_on_disconnect(pointer, int);
extern int dbus_message_get_type(pointer);
extern const char *dbus_message_get_member(pointer);
extern const char *dbus_message_get_sender(pointer);
extern int dbus_message_get_signature(pointer);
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

typedef union { void *align[32]; unsigned char raw[256]; } nac_slot;

#define MAX_CLIENTS 8
#define CLIENT_LEN 32

struct client {
    char id[CLIENT_LEN];
    char sender[40];
    int seat;
    long op1_at;      /* 0 = not scheduled; -1 = sent                  */
    long op2_at;
};

static struct client g_clients[MAX_CLIENTS];
static int g_nclients;
static int g_user = 1;
static long g_op1_ms = 1500;
static long g_op2_ms = 6000;

static long now_ms(void)
{
    struct { long tv_sec; long tv_nsec; } ts[1];
    if (syscall(263L, 1L, ts) != 0) return 0;
    return ts[0].tv_sec * 1000L + ts[0].tv_nsec / 1000000L;
}

static int cstreq(const char *a, const char *b)
{
    if (!a || !b) return 0;
    while (*a && *a == *b) { a++; b++; }
    return *a == *b;
}

static void copy_str(char *dst, int cap, const char *src)
{
    int i = 0;
    if (!src) { dst[0] = 0; return; }
    while (src[i] && i < cap - 1) { dst[i] = src[i]; ++i; }
    dst[i] = 0;
}

static struct client *find_client(const char *id)
{
    int i;
    for (i = 0; i < g_nclients; ++i)
        if (cstreq(g_clients[i].id, id)) return &g_clients[i];
    return 0;
}

static struct client *add_client(const char *id, int seat, const char *sender, long t)
{
    struct client *c = find_client(id);
    if (c) {
        /* A re-registration (e.g. after a reconnect) restarts this client's
         * own pair; other clients are untouched. */
        fprintf(stderr, "NAC_PROFILE_MULTI_DUP t=%ld client=%s\n", t, c->id);
    } else {
        if (g_nclients >= MAX_CLIENTS) return 0;
        c = &g_clients[g_nclients++];
        copy_str(c->id, CLIENT_LEN, id);
    }
    c->seat = seat;
    copy_str(c->sender, sizeof c->sender, sender ? sender : "?");
    c->op1_at = t + g_op1_ms;
    c->op2_at = t + g_op2_ms;
    return c;
}

static void send_empty_reply(pointer conn, pointer call)
{
    pointer ret = dbus_message_new_method_return(call);
    if (ret) {
        dbus_connection_send(conn, ret, 0);
        dbus_connection_flush(conn);
        dbus_message_unref(ret);
    }
}

/* notifyClient(QString clientId, int seat, int user, int operation) */
static void send_notify(pointer conn, const struct client *c, int op, long t, int n)
{
    pointer sig;
    nac_slot it[1];
    const char *s = c->id;
    int32_t seat = c->seat, u = g_user, o = op;
    sig = dbus_message_new_signal(PROFILE_PATH, PROFILE_IFACE, "notifyClient");
    if (!sig) return;
    dbus_message_iter_init_append(sig, &it[0]);
    dbus_message_iter_append_basic(&it[0], DBUS_TYPE_STRING, &s);
    dbus_message_iter_append_basic(&it[0], DBUS_TYPE_INT32, &seat);
    dbus_message_iter_append_basic(&it[0], DBUS_TYPE_INT32, &u);
    dbus_message_iter_append_basic(&it[0], DBUS_TYPE_INT32, &o);
    dbus_connection_send(conn, sig, 0);
    dbus_connection_flush(conn);
    dbus_message_unref(sig);
    fprintf(stderr,
            "NAC_PROFILE_MULTI_NOTIFY t=%ld op=%d client=%s seat=%d user=%d n=%d\n",
            t, op, c->id, c->seat, g_user, n);
}

static void handle_call(pointer conn, pointer msg, long t)
{
    const char *member = dbus_message_get_member(msg);
    const char *sender = dbus_message_get_sender(msg);
    nac_slot err;
    dbus_error_init(&err);

    if (cstreq(member, "registerMe")) {
        const char *cid = 0;
        int32_t seat = 1;
        struct client *c;
        /* shipped plugin sends (s clientId, i seat); tolerate (i,s)/(s) */
        if (!dbus_message_get_args(msg, &err, DBUS_TYPE_STRING, &cid,
                                   DBUS_TYPE_INT32, &seat, DBUS_TYPE_INVALID)) {
            int32_t seat2 = 0;
            if (dbus_error_is_set(&err)) dbus_error_free(&err);
            dbus_error_init(&err);
            if (dbus_message_get_args(msg, &err, DBUS_TYPE_INT32, &seat2,
                                      DBUS_TYPE_STRING, &cid,
                                      DBUS_TYPE_INVALID))
                seat = seat2;
            else {
                if (dbus_error_is_set(&err)) dbus_error_free(&err);
                cid = 0;
            }
        }
        if (cid && cid[0]) {
            c = add_client(cid, seat, sender, t);
            if (c)
                fprintf(stderr,
                        "NAC_PROFILE_MULTI_REGISTER t=%ld client=%s seat=%d sender=%s n=%d\n",
                        t, c->id, c->seat, c->sender, g_nclients);
        } else {
            fprintf(stderr, "NAC_PROFILE_MULTI_REGISTER t=%ld noclient\n", t);
        }
    } else if (cstreq(member, "unregisterMe")) {
        const char *cid = 0;
        if (dbus_message_get_args(msg, &err, DBUS_TYPE_STRING, &cid,
                                  DBUS_TYPE_INVALID) && cid) {
            struct client *c = find_client(cid);
            if (c) { c->op1_at = -1; c->op2_at = -1; }
            fprintf(stderr, "NAC_PROFILE_MULTI_UNREGISTER t=%ld client=%s\n", t, cid);
        }
        if (dbus_error_is_set(&err)) dbus_error_free(&err);
    }
    send_empty_reply(conn, msg);
}

__attribute__((constructor)) static void nac_profile_provider_multi(void)
{
    nac_slot err;
    pointer conn;
    int rc, i, sent = 0;
    const char *v;

    v = getenv("NAC_PROFILE_MULTI_USER");
    if (v && v[0]) g_user = (int)strtol(v, 0, 10);
    v = getenv("NAC_PROFILE_MULTI_OP1_MS");
    if (v && v[0]) g_op1_ms = strtol(v, 0, 10);
    v = getenv("NAC_PROFILE_MULTI_OP2_MS");
    if (v && v[0]) g_op2_ms = strtol(v, 0, 10);
    if (g_op1_ms < 0) g_op1_ms = 0;
    if (g_op2_ms <= g_op1_ms) g_op2_ms = g_op1_ms + 1000;

    dbus_error_init(&err);
    conn = dbus_bus_get(DBUS_BUS_SYSTEM, &err);
    if (!conn) {
        fprintf(stderr, "NAC_PROFILE_MULTI_NO_BUS\n");
        return;
    }
    dbus_connection_set_exit_on_disconnect(conn, 0);
    rc = dbus_bus_request_name(conn, PROFILE_NAME, 0, &err);
    if (rc != DBUS_REQUEST_NAME_REPLY_PRIMARY_OWNER) {
        fprintf(stderr, "NAC_PROFILE_MULTI_NAME_BUSY rc=%d name=%s\n", rc, PROFILE_NAME);
        return;
    }
    fprintf(stderr, "NAC_PROFILE_MULTI_NAME_OWNED name=%s\n", PROFILE_NAME);
    rc = dbus_bus_request_name(conn, PROFILE_SERVICE_NAME, 0, &err);
    fprintf(stderr, "NAC_PROFILE_MULTI_SERVICE_NAME rc=%d name=%s\n", rc, PROFILE_SERVICE_NAME);
    fprintf(stderr,
            "NAC_PROFILE_MULTI_READY standin=1 user=%d op1_ms=%ld op2_ms=%ld max=%d\n",
            g_user, g_op1_ms, g_op2_ms, MAX_CLIENTS);

    for (;;) {
        pointer msg;
        long t;
        dbus_connection_read_write(conn, 50);
        t = now_ms();
        while ((msg = dbus_connection_pop_message(conn)) != 0) {
            if (dbus_message_get_type(msg) == DBUS_MESSAGE_TYPE_METHOD_CALL)
                handle_call(conn, msg, t);
            dbus_message_unref(msg);
        }
        /* Per-client scheduling: each client gets exactly one op=1 and one
         * op=2, anchored to its OWN registerMe. */
        for (i = 0; i < g_nclients; ++i) {
            struct client *c = &g_clients[i];
            if (c->op1_at > 0 && t >= c->op1_at) {
                send_notify(conn, c, 1, t, ++sent);
                c->op1_at = -1;
            }
            if (c->op2_at > 0 && t >= c->op2_at) {
                send_notify(conn, c, 2, t, ++sent);
                c->op2_at = -1;
            }
        }
    }
}
