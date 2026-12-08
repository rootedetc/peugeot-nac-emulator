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
 * ---------------------------------------------------------------------------
 * B8 deterministic single-client delivery (2026-12-08, notes/b8-det-2026-12-08.md)
 * ---------------------------------------------------------------------------
 * Why the 2026-12 build could silently deliver nothing (stub flaw):
 *
 *   1. NOTIFY IS UNCONDITIONAL, REGISTRATION IS NOT.
 *      `ticks` is a loop counter incremented once per read_write(100 ms), so it
 *      is "100 ms since the mock started", NOT "100 ms since registerMe".
 *      The op=1 guard was `notified == 0 && ticks >= 15` (and op=2
 *      `ticks >= 45`). A master that registers later than ~1.5 s (it is a
 *      multi-second Qt start) therefore already satisfies BOTH guards on the
 *      very next tick: that is the evidence shape `REGISTER` immediately
 *      followed by op=1 and op=2 in the same dump.
 *   2. ONE, ALREADY-SPENT PAIR. `notified` never goes back to 0: once the pair
 *      was sent, every later client (a retry, a second process, a master that
 *      restarted) got nothing, forever.
 *   3. ONE SHARED TARGET. `client_id` is overwritten by every registerMe, so a
 *      concurrent registrant silently retargets the notify; the master's
 *      ProfileManagerConsumer drops a foreign id (libUserSwitchDetection.so
 *      onNotifyClient @ 0x6454, note §2.3 step 4).
 *
 * With NAC_RT_PROFILE_DET=1 (opt-in; the default is the 2026-12 behaviour above,
 * byte-for-byte in timing) the delivery becomes deterministic while staying
 * SINGLE-CLIENT:
 *
 *   * first admitted registerMe latches a TARGET and an ORDER stamp;
 *   * the op=1 pair is anchored to THAT registerMe (ticks_at_register + delay),
 *     so it can never be early and never depends on how late the master
 *     registers; it is sent exactly once per registration (a re-registration
 *     re-arms it - idempotent, still one client at a time);
 *   * a registerMe from the SAME client id (a retry / reconnect) is recognised
 *     and never double-registers;
 *   * a registerMe from a DIFFERENT id while the target is pending is neither
 *     adopted nor allowed to block the target; it is answered, logged as
 *     `NAC_PROFILE_MOCK_SKIPPED`, and that id gets its pair once the target's
 *     pair has been delivered (`NAC_PROFILE_MOCK_PROMOTE`) - no client starves.
 *
 * Env:
 *   NAC_PROFILE_MOCK_USER       (default 1)   human user id in notifyClient
 *   NAC_PROFILE_MOCK_SEAT       (default 1)   fallback seat when registerMe omits it
 *   NAC_PROFILE_DET             (default 0)   1 = deterministic delivery above
 *   NAC_PROFILE_MOCK_OP1_TICKS  (default 15)  op=1 delay after registerMe, 100 ms units
 *   NAC_PROFILE_MOCK_OP2_TICKS  (default 45)  op=2 delay after registerMe, 100 ms units
 *
 * Markers (grep contract; every line POSITIONAL so nothing is inferred):
 *   NAC_PROFILE_MOCK_EDGES nop=<k> register=<n> notify1=<n> notify2=<n>
 *   NAC_PROFILE_MOCK_REGISTER det=<0|1> n=<k> client=<id> seat=<s> order=before_notify
 *   NAC_PROFILE_MOCK_SKIPPED n=<k> client=<id> target=<id> reason=single_client_busy
 *   NAC_PROFILE_MOCK_PROMOTE n=<k> client=<id> reason=target_complete
 *   NAC_PROFILE_MOCK_NOTIFY op=<n> det=<0|1> n=<k> client=<id> seat=<s> user=<u> since_register=<ticks>
 *
 * Host build / link: emulator-rt/guest-src/build_profile_mock.sh.
 * Offline simulation: emulator-rt/guest-src/test_profile_mock_det.c.
 */
#ifndef NAC_PROFILE_MOCK_TESTING
/* The offline simulation (test_profile_mock_det.c) includes this file next to
 * a real <stdio.h>: there the host prototypes are the correct ones, and the
 * host harness defines sim_ctor_guard() (an empty no-op) because off the guest
 * a constructor would take bus names and never return. */
extern int fprintf(void *, const char *, ...);
#endif
extern int strcmp(const char *, const char *);
extern char *getenv(const char *);
extern long strtol(const char *, char **, int);
extern void _exit(int);
extern long syscall(long, ...);

typedef void *pointer;
typedef int int32_t;
typedef unsigned int uint32_t;
#ifndef NAC_PROFILE_MOCK_TESTING
typedef struct _IO_FILE FILE;
#endif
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

/* ---- deterministic-delivery state (NAC_PROFILE_DET=1 only) --------------- */
#define DET_CLIENT_LEN 128
#define DET_MAX_WAIT 4
static int det;                    /* knob, read once in the constructor      */
static int det_nop;                /* op=1 pairs started (one per registerMe) */
static int det_nnotify1;           /* op=1 signals actually emitted           */
static int det_nnotify2;           /* op=2 signals actually emitted           */
static long det_reg_ticks;         /* ticks at the target's registerMe        */
static long det_op1_ticks = 15;    /* delay in 100 ms ticks, read from env    */
static long det_op2_ticks = 45;
static int det_op1_due;            /* 1 = pending, 2 = sent for this target   */
static int det_op2_due;
static char det_wait[DET_MAX_WAIT][DET_CLIENT_LEN];
static int det_wait_seat[DET_MAX_WAIT];
static int det_nwait;

static int cstreq(const char *a, const char *b) {
    if (!a || !b) return 0;
    while (*a && *a == *b) { a++; b++; }
    return *a == *b;
}

static void copy_str(char *dst, int cap, const char *src) {
    int i = 0;
    if (!src) { dst[0] = 0; return; }
    while (src[i] && i < cap - 1) { dst[i] = src[i]; ++i; }
    dst[i] = 0;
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
static int send_notify(pointer conn, const char *id, int seat, int operation,
                       int user) {
    pointer sig;
    nac_slot it[1];
    const char *s = id;
    int32_t s_seat = seat;
    int32_t u = user;
    int32_t op = operation;
    if (!id || !id[0] || !conn) return 0;
    sig = dbus_message_new_signal(PROFILE_PATH, PROFILE_IFACE, "notifyClient");
    if (!sig) return 0;
    dbus_message_iter_init_append(sig, &it[0]);
    dbus_message_iter_append_basic(&it[0], DBUS_TYPE_STRING, &s);
    dbus_message_iter_append_basic(&it[0], DBUS_TYPE_INT32, &s_seat);
    dbus_message_iter_append_basic(&it[0], DBUS_TYPE_INT32, &u);
    dbus_message_iter_append_basic(&it[0], DBUS_TYPE_INT32, &op);
    dbus_connection_send(conn, sig, 0);
    dbus_connection_flush(conn);
    dbus_message_unref(sig);
    return 1;
}

/* The single edge counter: every line that moves an edge prints the totals, so
 * the console alone proves "registerMe happened BEFORE notifyClient op=1"
 * (it is the same process's own record, not a cross-process timestamp). */
static void print_edges(void) {
    fprintf(stderr,
            "NAC_PROFILE_MOCK_EDGES control=0 nop=%d register=%d notify1=%d "
            "notify2=%d target=%s\n",
            det_nop, det_nop, det_nnotify1, det_nnotify2,
            have_client ? client_id : "-");
}

static void det_promote(void) {
    if (!det || det_nwait == 0) return;
    copy_str(client_id, (int)sizeof(client_id), det_wait[0]);
    client_seat = det_wait_seat[0];
    {
        int i;
        for (i = 1; i < det_nwait; ++i) {
            copy_str(det_wait[i - 1], DET_CLIENT_LEN, det_wait[i]);
            det_wait_seat[i - 1] = det_wait_seat[i];
        }
        --det_nwait;
    }
    have_client = 1;
    det_op1_due = 1;
    det_op2_due = 1;
    fprintf(stderr,
            "NAC_PROFILE_MOCK_PROMOTE n=%d client=%s reason=target_complete\n",
            ++det_nop, client_id);
    print_edges();
}

static void handle_register(pointer conn, pointer msg, long ticks) {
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
    if (!cid || !cid[0]) {
        if (det)
            fprintf(stderr, "NAC_PROFILE_MOCK_REGISTER noclient n=%d seat=%d\n",
                    det_nop, seat);
        else
            fprintf(stderr, "NAC_MOCK_PROFILE_REGISTER noclient seat=%d\n", seat);
        return;
    }
    if (!det) {
        /* 2026-12 behaviour, unchanged (default lane). */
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
        return;
    }

    if (have_client && det_op1_due && cstreq(cid, client_id)) {
        /* Same client's re-registration (retry / reconnect): re-arm THIS
         * target's pair. Idempotent - exactly one client, one pair. */
        client_seat = seat;
        det_reg_ticks = ticks;
        det_op1_due = 1;
        det_op2_due = 1;
        fprintf(stderr,
                "NAC_PROFILE_MOCK_REGISTER det=1 n=%d client=%s seat=%d "
                "order=before_notify dup=1\n", det_nop, client_id, client_seat);
        print_edges();
        return;
    }
    if (have_client && !cstreq(cid, client_id)) {
        int i;
        for (i = 0; i < det_nwait; ++i)
            if (cstreq(det_wait[i], cid)) break;
        if (i == det_nwait && det_nwait < DET_MAX_WAIT) {
            copy_str(det_wait[det_nwait], DET_CLIENT_LEN, cid);
            det_wait_seat[det_nwait] = seat;
            ++det_nwait;
        }
        fprintf(stderr,
                "NAC_PROFILE_MOCK_SKIPPED n=%d client=%s target=%s "
                "reason=single_client_busy\n", det_nop, cid, client_id);
        return;
    }
    /* first admission: latch the target and anchor the pair to THIS tick */
    copy_str(client_id, (int)sizeof(client_id), cid);
    client_seat = seat;
    have_client = 1;
    det_reg_ticks = ticks;
    det_op1_due = 1;
    det_op2_due = 1;
    fprintf(stderr,
            "NAC_PROFILE_MOCK_REGISTER det=1 n=%d client=%s seat=%d "
            "order=before_notify\n", ++det_nop, client_id, client_seat);
    print_edges();
}

static void handle_call(pointer conn, pointer msg, long ticks, int user) {
    const char *member = dbus_message_get_member(msg);
    if (cstreq(member, "registerMe"))
        handle_register(conn, msg, ticks);
    send_empty_reply(conn, msg);
}

/* 2026-12 behaviour: pair anchored to the loop counter (kept for the control
 * arm, and for the default lane, exactly as before). */
static void tick_stock(pointer conn, long ticks, int user, int *notified) {
    if (have_client && *notified == 0 && ticks >= 15) {
        /* ~1.5 s after the mock started: user detected for the seat. */
        send_notify(conn, client_id, client_seat, 1, user);
        fprintf(stderr, "NAC_MOCK_PROFILE_NOTIFY op=1 client=%s seat=%d user=%d\n",
                client_id, client_seat, user);
        *notified = 1;
    } else if (have_client && *notified == 1 && ticks >= 45) {
        /* ~4.5 s after the mock started: synchronized state. */
        send_notify(conn, client_id, client_seat, 2, user);
        fprintf(stderr, "NAC_MOCK_PROFILE_NOTIFY op=2 client=%s seat=%d user=%d\n",
                client_id, client_seat, user);
        *notified = 2;
    }
}

/* Deterministic delivery: the pair is anchored to the target's own registerMe
 * and is emitted exactly once per registration, never earlier. */
static void tick_det(pointer conn, long ticks, int user) {
    long since;
    if (!have_client || (!det_op1_due && !det_op2_due)) return;
    since = ticks - det_reg_ticks;
    /* op=1 exactly once per registration: det_op1_due is 1 while pending and 2
     * after it was sent (`!det_op1_due` alone would re-send every tick). */
    if (det_op1_due == 1 && since >= det_op1_ticks) {
        send_notify(conn, client_id, client_seat, 1, user);
        ++det_nnotify1;
        fprintf(stderr,
                "NAC_PROFILE_MOCK_NOTIFY op=1 det=1 n=%d client=%s seat=%d "
                "user=%d since_register=%ld\n",
                det_nop, client_id, client_seat, user, since);
        print_edges();
        det_op1_due = 2;
    }
    if (det_op2_due && since >= det_op2_ticks) {
        send_notify(conn, client_id, client_seat, 2, user);
        ++det_nnotify2;
        fprintf(stderr,
                "NAC_PROFILE_MOCK_NOTIFY op=2 det=1 n=%d client=%s seat=%d "
                "user=%d since_register=%ld\n",
                det_nop, client_id, client_seat, user, since);
        print_edges();
        /* The pair is complete. Clear BOTH pending flags BEFORE promoting: the
         * latched client's `since_register` stays >= both delays, and a promoted
         * client's pair is re-armed by det_promote() itself. (Resetting after
         * the promotion wiped the new target's op=1 and sent only its op=2 -
         * caught by the offline simulation, commit note b8-det.) */
        det_op1_due = 0;
        det_op2_due = 0;
        det_promote();
    }
}

#ifdef NAC_PROFILE_MOCK_TESTING
/* the harness neuters the constructor: it never owns a name off-guest */
__attribute__((constructor)) static void nac_profile_mock_ctor_inert(void) { }
static void port_ctor_entry(void)
#else
__attribute__((constructor)) static void nac_profile_mock_main(void)
#endif
{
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
        v = getenv("NAC_PROFILE_DET");
        det = (v && v[0] == '1' && v[1] == '\0') ? 1 : 0;
        if (det) {
            v = getenv("NAC_PROFILE_MOCK_OP1_TICKS");
            if (v && v[0]) det_op1_ticks = strtol(v, 0, 10);
            v = getenv("NAC_PROFILE_MOCK_OP2_TICKS");
            if (v && v[0]) det_op2_ticks = strtol(v, 0, 10);
            if (det_op1_ticks < 0) det_op1_ticks = 0;
            if (det_op2_ticks <= det_op1_ticks)
                det_op2_ticks = det_op1_ticks + 1;
        }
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
    if (det) {
        fprintf(stderr,
                "NAC_PROFILE_MOCK_READY det=1 single_client=1 user=%d "
                "op1_ticks=%ld op2_ticks=%ld\n",
                user, det_op1_ticks, det_op2_ticks);
        print_edges();
    }

    while (1) {
        pointer msg;
        dbus_connection_read_write(conn, 100);
        ++ticks;
        while ((msg = dbus_connection_pop_message(conn)) != 0) {
            if (dbus_message_get_type(msg) == DBUS_MESSAGE_TYPE_METHOD_CALL)
                handle_call(conn, msg, ticks, user);
            dbus_message_unref(msg);
        }
        if (det)
            tick_det(conn, ticks, user);
        else
            tick_stock(conn, ticks, user, &notified);
    }
}
