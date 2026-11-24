/* nac_regreply.c - observe the real app's AFW onRegisterApplication(ssss) call
 * and, as a FALLBACK, forge the delayed method_return so CControlService::
 * onRegistrationFinished(appId, ctx) fires. Primary fix is now
 * nac_afw_init.c (native AEC DB -> real CallerReference::send()); this helper
 * is the diagnostic + belt-and-braces lane and is armed by rt-start.sh:
 *   NAC_REGREPLY_SECS=900 LD_PRELOAD=/tmp/nac/libNacRegReply.so \
 *       /bin/busybox sleep 1000 &
 *
 * WHY r13 NEVER PRINTED "REGREPLY SENT" (root cause of the helper itself):
 * The old MATCH_RULE had destination='com.ovip.afw.ApplicationExecutionControl'
 * but NO eavesdrop='true'. A UNICAST method_call is routed by dbus-daemon ONLY
 * to the connection owning that well-known name (bus/bus.c:
 * addressed_recipient = bus_service_get_primary_owners_connection(service);
 * bus/dispatch.c: bus_dispatch_matches). Match rules are applied only to
 * messages that would otherwise reach the connection, so a third-party helper
 * NEVER saw the call. `eavesdrop='true'` (dbus >= 1.5.6) makes the matchmaker
 * include eavesdroppers; the shipped session.conf permits it:
 *   etc/dbus-1/session.conf lines 29-36:
 *     <allow send_destination="*" eavesdrop="true"/>
 *     <allow eavesdrop="true"/>
 *     <allow own="*"/>
 *   (session.d/ is empty; system.d -> system.d.open/punch.conf also allows
 *    eavesdrop, but hmi-start.sh starts `dbus-daemon --session --fork
 *    --address=unix:path=/run/dbus/system_bus_socket` with NO --config-file,
 *    so session.conf is the ACTIVE config. system.conf's
 *    <deny send_type="method_call"/> does NOT apply.)
 *   `strings -a usr/bin/dbus-daemon` -> "libdbus 1.8.20",
 *   "eavesdrop='%s' is invalid, it should be 'true' or 'false'".
 *
 * VERIFIED REPLY BODY (see notes/RE-HANDSHAKE-FIX.md for the full derivation):
 *   stock signature = t((i)(i)ay)   (NOT y((i)(i)ay), NOT (y((i)(i)ay)))
 *   - first arg: ApplicationId. C++ mangling `Ey` = unsigned long long
 *     (CControlService::onRegistrationFinishedEy..., libAEC.so). The AFW builds
 *     it with QVariant::QVariant(unsigned long long) @0x231a8
 *     (ann.libAEC.onReg-0x23000-0x23300.asm:107) and QDBusMessage<<QVariant
 *     @0x231b8 -> D-Bus 't' (UINT64), not 'y' (BYTE). RE-REGDONE.md's
 *     "y((i)(i)ay)" conflates the Itanium 'y' with the D-Bus BYTE 'y'.
 *   - second arg: SApplicationContext = ((i)(i)ay), confirmed by
 *     operator<<(QDBusArgument&, SApplicationContext) @0x1f748 in
 *     dis.libAEC.full.asm: beginStructure, beginStructure, <<int,
 *     endStructure, beginStructure, <<int, endStructure, <<QByteArray,
 *     endStructure.
 *   - It is TWO top-level arguments, not one enclosing struct: the callback
 *     slot 1onRegistrationFinished(ApplicationId, SApplicationContext) has two
 *     parameters, so (y((i)(i)ay)) would fail QtDBus demarshalling.
 *   - appId must be != 0 (RE-REGDONE.md §1.1: appId==0 -> errorDetected(3)).
 *   - Both 't' and 'y' are accepted by QtDBus (QVariant::convert uchar/ulonglong
 *     -> unsigned long long), so NAC_REGREPLY_SIG=y|t is provided; default 't'
 *     matches what the AFW actually sends.
 *   - dbus_message_new_method_return() sets DESTINATION = the call's SENDER and
 *     REPLY_SERIAL = the call's serial; the bus daemon sets SENDER. QtDBus
 *     callWithCallback matches the reply by reply_serial on the app's own
 *     connection, so no extra destination/sender work is needed.
 *
 * DAEMON REPLY-TRACKING NUANCE (verified against the dbus-1.8 branch source):
 *   bus/bus.c bus_context_check_security_policy() calls
 *     bus_connections_expect_reply(..., will_get_reply=app,
 *                                  will_send_reply=AEC-owner, ...)
 *   and bus/connection.c bus_connections_check_reply() requires
 *     pending->will_send_reply == sending_reply (exact connection pointer).
 *   A third-party reply therefore makes check_reply() return FALSE, i.e.
 *   requested_reply=FALSE. HOWEVER check_reply() FALSE does not itself drop the
 *   message: it is only an input to bus_client_policy_check_can_send/receive.
 *   In bus/policy.c the allow rules are skipped for unrequested replies ONLY
 *   when `!rule->d.send.eavesdrop`; session.conf's allow rules explicitly carry
 *   eavesdrop="true", so they are NOT skipped and the forged method_return IS
 *   delivered on THIS session bus. (On system.conf it would be denied:
 *   <allow send_requested_reply="true" send_type="method_return"/>.)
 *   The pending reply is not unlinked, so a late org.freedesktop.DBus.Error.
 *   NoReply may be generated at reply_timeout; harmless after the app already
 *   consumed our reply. See REGREPLY_REPLY_TRACKING marker below.
 *
 * LAYER (b) - BecomeMonitor: org.freedesktop.DBus.Monitoring.BecomeMonitor is
 * spec rev 0.26 (2015-02-19) / dbus >= 1.9; the shipped 1.8.20 daemon has ZERO
 * "monitor" strings, so this is attempted but expected to fail with
 * org.freedesktop.DBus.Error.UnknownMethod. Monitors cannot send messages, so
 * the monitor connection is RECEIVE-ONLY; replies always go out on the normal
 * shared connection.
 *
 * LAYER (c) / best: if both bus-side layers fail, the robust alternatives are
 *   (i)  app-side LD_PRELOAD interposing dbus_connection_send_with_reply /
 *        ..._and_block inside MediaApp and completing the pending call locally
 *        (bypasses the daemon entirely), and
 *   (ii) making the AEC sqlite DB writable so the REAL AFW replies natively
 *        (nac_afw_init.c / another agent). Both are documented in
 *        notes/RE-HANDSHAKE-FIX.md; no code for them is in this file.
 *
 * Env:
 *   NAC_REGREPLY_SECS   (default 600) watch duration; <=0 disables the ctor
 *   NAC_REGREPLY_APPID  (default 1)   non-zero ApplicationId value
 *   NAC_REGREPLY_SIG    (default t)   't' (UINT64) or 'y' (BYTE)
 *   NAC_REGREPLY_SEND   (default 1)   set 0 for observe-only (no forged reply)
 *   NAC_REGREPLY_MONITOR (default 1)  set 0 to skip the BecomeMonitor attempt
 *
 * Built -nostdlib against the guest's real libdbus-1.so.3/libc (same pattern
 * as nac_dbus_call.c), NEVER -z now. Diagnostic only: no rootfs writes.
 */
extern int fprintf(void *, const char *, ...);
extern char *getenv(const char *);
extern long strtol(const char *, char **, int);
extern void _exit(int);
typedef struct _IO_FILE FILE;
extern FILE *stderr;
typedef unsigned char uint8_t;
typedef int int32_t;
typedef unsigned long long uint64_t;
typedef void *pointer;

/* real libdbus-1.so.3 (1.8.20) ABI */
extern pointer dbus_bus_get(int, void *);
extern pointer dbus_bus_get_private(int, void *);
extern int dbus_bus_request_name(pointer, const char *, unsigned int, void *);
extern void dbus_bus_add_match(pointer, const char *, void *);
extern void dbus_error_init(void *);
extern int dbus_error_is_set(const void *);
extern void dbus_error_free(void *);
extern int dbus_connection_read_write_dispatch(pointer, int);
/* libdbus 1.8: read_write_dispatch() CONSUMES queued messages (dispatch
 * removes them and drops unhandled ones), so pop_message() afterwards sees
 * nothing. Use read_write() (no dispatch) + pop_message() instead. */
extern int dbus_connection_read_write(pointer, int);
extern pointer dbus_connection_pop_message(pointer);
extern int dbus_message_get_type(pointer);
extern const char *dbus_message_get_member(pointer);
extern const char *dbus_message_get_destination(pointer);
extern const char *dbus_message_get_sender(pointer);
extern const char *dbus_message_get_signature(pointer);
extern const char *dbus_message_get_interface(pointer);
extern const char *dbus_message_get_error_name(pointer);
extern unsigned int dbus_message_get_serial(pointer);
extern pointer dbus_message_new_method_return(pointer);
extern pointer dbus_message_new_method_call(const char *, const char *, const char *, const char *);
extern void dbus_message_iter_init_append(pointer, void *);
extern int dbus_message_iter_append_basic(void *, int, const void *);
extern int dbus_message_iter_open_container(void *, int, const char *, void *);
extern int dbus_message_iter_close_container(void *, void *);
extern int dbus_connection_send(pointer, pointer, unsigned int *);
extern pointer dbus_connection_send_with_reply_and_block(pointer, pointer, int, void *);
extern void dbus_connection_flush(pointer);
extern void dbus_message_unref(pointer);

#define DBUS_BUS_SYSTEM 1
#define DBUS_MESSAGE_TYPE_METHOD_CALL 1
#define DBUS_MESSAGE_TYPE_METHOD_RETURN 2
#define DBUS_MESSAGE_TYPE_ERROR 3
#define DBUS_MESSAGE_TYPE_SIGNAL 4
#define DBUS_TYPE_BYTE   'y'
#define DBUS_TYPE_INT32  'i'
#define DBUS_TYPE_UINT64 't'
#define DBUS_TYPE_STRING 's'
#define DBUS_TYPE_STRUCT ((int)'r')
#define DBUS_TYPE_ARRAY  ((int)'a')

/* Oversized, pointer-aligned stand-in for libdbus' opaque DBusMessageIter and
 * DBusError. DBusMessageIter is ~48-64 bytes, DBusError ~16-32 bytes. */
typedef union { void *align[32]; unsigned char raw[256]; } nac_slot;
struct nac_error_head { const char *name; const char *message; };

/* NATIVE SERVICE (r17): r16 proved dbus-daemon 1.8.20 does NOT deliver unicast
 * METHOD_CALLs to eavesdroppers even with eavesdrop='true' (only the
 * NameAcquired signal arrived, seen=1 over 2700 ticks). So the helper now
 * OWNS com.ovip.afw.ApplicationExecutionControl itself and receives the call
 * as the addressed recipient. A reply sent from that connection satisfies
 * bus_connections_check_reply (sender == will_send_reply), so QtDBus accepts
 * it. No eavesdrop needed. */
static const char *MATCH_RULE =
    "type='method_call',"
    "interface='com.ovip.afw.ControlService.ControlServiceInterface',"
    "member='onRegisterApplication'";

/* Secondary, broader rule: still see the call if the destination header is
 * absent or spelled differently (QtDBus always sets it, but be robust). */
static const char *MATCH_RULE_BROAD =
    "type='method_call',"
    "member='onRegisterApplication'";

#define AEC_DEST "com.ovip.afw.ApplicationExecutionControl"
#define AEC_IFACE "com.ovip.afw.ControlService.ControlServiceInterface"
#define REG_MEMBER "onRegisterApplication"

static int cstreq(const char *a, const char *b)
{
    if (!a || !b) return 0;
    while (*a && *a == *b) { a++; b++; }
    return *a == *b;
}

static int is_target(pointer msg)
{
    if (!msg) return 0;
    if (dbus_message_get_type(msg) != DBUS_MESSAGE_TYPE_METHOD_CALL) return 0;
    if (!cstreq(dbus_message_get_member(msg), REG_MEMBER)) return 0;
    /* If an interface is present it must be the ControlService one. */
    {
        const char *iface = dbus_message_get_interface(msg);
        if (iface && !cstreq(iface, AEC_IFACE)) return 0;
    }
    return 1;
}

/* Append the verified stock reply body:
 *   t((i)(i)ay)  or  y((i)(i)ay)  (NAC_REGREPLY_SIG)
 * sig char selects the first argument's D-Bus type. The rest is one struct
 * containing two (i) structs and an empty ay.
 * NOTE: open_container/close_container MUST use SEPARATE DBusMessageIter
 * objects. The r13 code passed the SAME pointer as both parent and sub, which
 * clobbers the parent iterator state (a real bug that could also prevent any
 * reply from being built). */
static int append_reply_body(pointer ret, int sig, uint64_t appid)
{
    nac_slot it[3];
    int32_t zero = 0;
    uint8_t appid_y = (uint8_t)appid;
    uint64_t appid_t = appid;

    dbus_message_iter_init_append(ret, &it[0]);
    if (sig == DBUS_TYPE_BYTE) {
        if (!dbus_message_iter_append_basic(&it[0], DBUS_TYPE_BYTE, &appid_y)) return 0;
    } else {
        if (!dbus_message_iter_append_basic(&it[0], DBUS_TYPE_UINT64, &appid_t)) return 0;
    }

    /* SApplicationContext = ((i)(i)ay) */
    if (!dbus_message_iter_open_container(&it[0], DBUS_TYPE_STRUCT, 0, &it[1])) return 0;
    if (!dbus_message_iter_open_container(&it[1], DBUS_TYPE_STRUCT, 0, &it[2])) return 0;
    if (!dbus_message_iter_append_basic(&it[2], DBUS_TYPE_INT32, &zero)) return 0;
    if (!dbus_message_iter_close_container(&it[1], &it[2])) return 0;
    if (!dbus_message_iter_open_container(&it[1], DBUS_TYPE_STRUCT, 0, &it[2])) return 0;
    if (!dbus_message_iter_append_basic(&it[2], DBUS_TYPE_INT32, &zero)) return 0;
    if (!dbus_message_iter_close_container(&it[1], &it[2])) return 0;
    if (!dbus_message_iter_open_container(&it[1], DBUS_TYPE_ARRAY, "y", &it[2])) return 0;
    if (!dbus_message_iter_close_container(&it[1], &it[2])) return 0;
    if (!dbus_message_iter_close_container(&it[0], &it[1])) return 0;
    return 1;
}

static void log_message(const char *tag, pointer msg)
{
    const char *member = dbus_message_get_member(msg);
    const char *verbose = getenv("NAC_REGREPLY_LOG_ALL");
    /* The app/AFW clients poll getRegisteredApplications continuously while
     * the AEC debug service owns the name. In the combined lane that one line
     * floods the serial console and hides the HMI/app markers the witnesses
     * need. Suppress exactly that member unless NAC_REGREPLY_LOG_ALL=1;
     * REGREPLY SENT / REGREPLY_MATCH / REGREPLY_TICK are untouched. */
    if (cstreq(member, "getRegisteredApplications") &&
        !(verbose && verbose[0] == '1' && !verbose[1]))
        return;
    const char *sender = dbus_message_get_sender(msg);
    const char *dest = dbus_message_get_destination(msg);
    const char *sig = dbus_message_get_signature(msg);
    const char *iface = dbus_message_get_interface(msg);
    fprintf(stderr,
            "REGREPLY_MSG %s type=%d member=%s sender=%s dest=%s iface=%s sig=%s serial=%u\n",
            tag,
            dbus_message_get_type(msg),
            member ? member : "(null)",
            sender ? sender : "(null)",
            dest ? dest : "(null)",
            iface ? iface : "(null)",
            sig ? sig : "(null)",
            dbus_message_get_serial(msg));
}

/* Build and send a forged method_return on `send_conn` for `msg`. */
static void answer(pointer send_conn, pointer msg, int sig, uint64_t appid,
                   int *answered, int do_send)
{
    pointer ret = dbus_message_new_method_return(msg);
    const char *sender = dbus_message_get_sender(msg);
    unsigned int call_serial = dbus_message_get_serial(msg);

    fprintf(stderr, "REGREPLY_MATCH member=%s sender=%s dest=%s serial=%u sig=%c\n",
            REG_MEMBER, sender ? sender : "(null)",
            dbus_message_get_destination(msg) ? dbus_message_get_destination(msg) : "(null)",
            call_serial, sig);
    if (!ret) {
        fprintf(stderr, "REGREPLY_NEW_RETURN_FAILED serial=%u\n", call_serial);
        return;
    }
    if (!append_reply_body(ret, sig, appid)) {
        fprintf(stderr, "REGREPLY_APPEND_FAILED serial=%u\n", call_serial);
        dbus_message_unref(ret);
        return;
    }
    if (!do_send) {
        fprintf(stderr, "REGREPLY_OBSERVE_ONLY serial=%u (NAC_REGREPLY_SEND=0)\n",
                call_serial);
        dbus_message_unref(ret);
        return;
    }
    {
        unsigned int out_serial = 0;
        if (dbus_connection_send(send_conn, ret, &out_serial)) {
            dbus_connection_flush(send_conn);
            (*answered)++;
            fprintf(stderr,
                    "REGREPLY SENT to=%s reply_serial=%u out=%u sig=%c appid=%llu answered=%d\n",
                    sender ? sender : "?", call_serial, out_serial, sig,
                    appid, *answered);
        } else {
            fprintf(stderr, "REGREPLY_SEND_FAILED reply_serial=%u\n", call_serial);
        }
    }
    dbus_message_unref(ret);
}

/* LAYER (b): try org.freedesktop.DBus.Monitoring.BecomeMonitor on a PRIVATE
 * connection. Returns the monitor connection on success, 0 on failure. The
 * shipped 1.8.20 daemon does not implement the method, so failure is expected
 * and loudly reported (REGREPLY_MONITOR_FAIL). */
static pointer try_become_monitor(void)
{
    pointer conn;
    pointer msg, reply;
    nac_slot err, it[2];
    const char *rule = "type='method_call',eavesdrop='true',member='onRegisterApplication'";
    const char *ename;

    dbus_error_init(&err);
    conn = dbus_bus_get_private(DBUS_BUS_SYSTEM, &err);
    if (dbus_error_is_set(&err) || !conn) {
        ename = ((struct nac_error_head *)&err)->name;
        fprintf(stderr, "REGREPLY_MONITOR_PRIVATE_FAIL err=%s\n",
                ename ? ename : "(null)");
        dbus_error_free(&err);
        return 0;
    }
    dbus_error_free(&err);

    msg = dbus_message_new_method_call("org.freedesktop.DBus",
                                       "/org/freedesktop/DBus",
                                       "org.freedesktop.DBus.Monitoring",
                                       "BecomeMonitor");
    if (!msg) {
        fprintf(stderr, "REGREPLY_MONITOR_MSG_FAIL\n");
        return 0;
    }
    dbus_message_iter_init_append(msg, &it[0]);
    if (!dbus_message_iter_open_container(&it[0], DBUS_TYPE_ARRAY, "s", &it[1])) {
        dbus_message_unref(msg);
        return 0;
    }
    dbus_message_iter_append_basic(&it[1], DBUS_TYPE_STRING, &rule);
    dbus_message_iter_close_container(&it[0], &it[1]);

    dbus_error_init(&err);
    reply = dbus_connection_send_with_reply_and_block(conn, msg, 2000, &err);
    dbus_message_unref(msg);
    if (dbus_error_is_set(&err) || !reply) {
        ename = ((struct nac_error_head *)&err)->name;
        fprintf(stderr, "REGREPLY_MONITOR_FAIL err=%s (1.8.20 has no BecomeMonitor; "
                        "spec rev 0.26 / dbus >= 1.9)\n",
                ename ? ename : "(null)");
        dbus_error_free(&err);
        if (reply) dbus_message_unref(reply);
        return 0;
    }
    if (dbus_message_get_type(reply) == DBUS_MESSAGE_TYPE_ERROR) {
        fprintf(stderr, "REGREPLY_MONITOR_FAIL err=%s\n",
                dbus_message_get_error_name(reply) ?
                dbus_message_get_error_name(reply) : "(unknown)");
        dbus_message_unref(reply);
        return 0;
    }
    dbus_message_unref(reply);
    fprintf(stderr, "REGREPLY_MONITOR_OK (receive-only; replies via shared conn)\n");
    return conn;
}

__attribute__((constructor)) static void nac_regreply_ctor(void)
{
    const char *secs_env = getenv("NAC_REGREPLY_SECS");
    const char *appid_env = getenv("NAC_REGREPLY_APPID");
    const char *sig_env = getenv("NAC_REGREPLY_SIG");
    const char *send_env = getenv("NAC_REGREPLY_SEND");
    const char *mon_env = getenv("NAC_REGREPLY_MONITOR");
    /* r17: 900s (9000 ticks) expired mid-boot and released the AEC name ->
     * CControlService:onServiceUnregistered -> MediaApp quit. The debug
     * service must hold the name for the WHOLE emulation session. Default
     * 10 hours; set NAC_REGREPLY_SECS to override. */
    long secs = secs_env ? strtol(secs_env, 0, 10) : 36000;
    uint64_t appid = appid_env ? (uint64_t)strtol(appid_env, 0, 10) : 1;
    int sig = (sig_env && sig_env[0] == 'y') ? DBUS_TYPE_BYTE : DBUS_TYPE_UINT64;
    int do_send = !(send_env && send_env[0] == '0');
    int try_mon = !(mon_env && mon_env[0] == '0');
    pointer conn;
    pointer monitor_conn = 0;
    nac_slot err;
    const char *ename;
    long waited = 0;
    int answered = 0;
    int seen = 0;

    if (secs <= 0) return;
    if (appid == 0) appid = 1;   /* appId==0 means "registration failed" */

    dbus_error_init(&err);
    conn = dbus_bus_get(DBUS_BUS_SYSTEM, &err);
    if (dbus_error_is_set(&err) || !conn) {
        ename = ((struct nac_error_head *)&err)->name;
        fprintf(stderr, "REGREPLY_NO_BUS err=%s\n", ename ? ename : "(null)");
        dbus_error_free(&err);
        return;
    }
    dbus_error_free(&err);

    /* ---- OWN the AEC well-known name (native reply path) ------------------ */
    /* In the app/combined lanes hmi-start.sh does NOT start the real
     * ApplicationFwkCore (NAC_RT_AEC_DEBUG=1), so this name is free. Owning it
     * makes us the ADDRESSED RECIPIENT of MediaApp's onRegisterApplication;
     * the daemon then delivers the call to us and accepts our method_return. */
    {
        int rc;
        dbus_error_init(&err);
        rc = dbus_bus_request_name(conn, AEC_DEST, 0, &err);
        if (dbus_error_is_set(&err)) {
            ename = ((struct nac_error_head *)&err)->name;
            fprintf(stderr, "REGREPLY_NAME_FAIL err=%s\n", ename ? ename : "(null)");
            dbus_error_free(&err);
        } else if (rc == 1 || rc == 4) {
            fprintf(stderr, "REGREPLY_NAME_OWNED name=%s rc=%d\n", AEC_DEST, rc);
        } else {
            fprintf(stderr, "REGREPLY_NAME_NOT_PRIMARY name=%s rc=%d "
                    "(3=exists,2=in_queue -> real AFW still owns it)\n", AEC_DEST, rc);
        }
    }

    /* ---- LAYER (a): match rules (addressed to us, no eavesdrop) ---------- */
    dbus_error_init(&err);
    dbus_bus_add_match(conn, MATCH_RULE, &err);
    if (dbus_error_is_set(&err)) {
        ename = ((struct nac_error_head *)&err)->name;
        fprintf(stderr, "REGREPLY_NO_EAVESDROP rule=primary err=%s\n",
                ename ? ename : "(null)");
        dbus_error_free(&err);
    } else {
        fprintf(stderr, "REGREPLY_ADDRULE_OK rule=primary eavesdrop=true\n");
    }

    dbus_error_init(&err);
    dbus_bus_add_match(conn, MATCH_RULE_BROAD, &err);
    if (dbus_error_is_set(&err)) {
        ename = ((struct nac_error_head *)&err)->name;
        fprintf(stderr, "REGREPLY_ADDRULE_FAIL rule=broad err=%s\n",
                ename ? ename : "(null)");
        dbus_error_free(&err);
    } else {
        fprintf(stderr, "REGREPLY_ADDRULE_OK rule=broad eavesdrop=true\n");
    }
    dbus_connection_flush(conn);

    /* ---- LAYER (b): BecomeMonitor (expected unavailable on 1.8.20) ------ */
    if (try_mon) monitor_conn = try_become_monitor();

    fprintf(stderr,
            "REGREPLY_ARMED secs=%ld appid=%llu sig=%c native_owner=1 send=%d monitor=%s\n",
            secs, appid, sig, do_send, monitor_conn ? "OK" : "FAIL");
    fprintf(stderr,
            "REGREPLY_NATIVE_OWNER r16 proved eavesdrop does not deliver METHOD_CALL; "
            "we own com.ovip.afw.ApplicationExecutionControl so our reply is the "
            "addressed recipient's reply and the daemon accepts it\n");

    while (waited < secs * 10) {
        pointer msg;

        /* read_write() does NOT dispatch: messages stay in the incoming queue
         * for pop_message() below. Using read_write_dispatch() here silently
         * consumed every onRegisterApplication call (r13/r14/r15 printed
         * REGREPLY_ARMED but never REGREPLY SENT). */
        dbus_connection_read_write(conn, 100); /* 100 ms */
        if (monitor_conn)
            dbus_connection_read_write(monitor_conn, 0);
        waited++;
        if (waited == 10 || waited % 1000 == 0)
            fprintf(stderr, "REGREPLY_TICK ticks=%ld seen=%d answered=%d\n",
                    waited, seen, answered);

        while ((msg = dbus_connection_pop_message(conn)) != 0) {
            seen++;
            log_message("shared", msg);
            if (is_target(msg)) {
                answer(conn, msg, sig, appid, &answered, do_send);
            } else if (dbus_message_get_type(msg) == DBUS_MESSAGE_TYPE_METHOD_CALL
                       && do_send) {
                /* Any other method addressed to our owned name (e.g.
                 * onUnregisterApplication / getRegisteredApplications): reply
                 * with an empty method_return so the caller never blocks. */
                pointer ret = dbus_message_new_method_return(msg);
                if (ret) {
                    unsigned int out_serial = 0;
                    if (dbus_connection_send(conn, ret, &out_serial))
                        dbus_connection_flush(conn);
                    dbus_message_unref(ret);
                }
            }
            dbus_message_unref(msg);
        }
        if (monitor_conn) {
            while ((msg = dbus_connection_pop_message(monitor_conn)) != 0) {
                seen++;
                log_message("monitor", msg);
                if (is_target(msg))
                    answer(conn, msg, sig, appid, &answered, do_send);
                dbus_message_unref(msg);
            }
        }
    }
    fprintf(stderr, "REGREPLY_DONE answered=%d seen=%d waited_ticks=%ld\n",
            answered, seen, waited);
    dbus_connection_flush(conn);
    _exit(0);
}
