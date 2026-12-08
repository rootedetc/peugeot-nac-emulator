/* test_profile_mock_det.c - HOST-ONLY offline simulation of the single-client
 * ProfileManagement stub's registerMe/notifyClient edge machine.
 *
 * Why this file exists (notes/b8-det-2026-12-08.md §2-§3)
 *   The stub is constructor-only and talks to the guest system bus, so the one
 *   question the B8 A/B asks - "is notifyClient(op=1) delivered exactly once
 *   AFTER the master's registerMe, whatever the order and however late?" -
 *   cannot be answered by reading source. This harness makes it executable:
 *
 *   * it #includes the REAL nac_profile_mock.c, so the functions under test are
 *     the shipped ones (a copy would drift silently);
 *   * every dbus_* entry point is a recorder: notifyClient signals are captured
 *     as (tick, client, seat, user, op, payload order), registerMe goes through
 *     the stub's own handle_call()/handle_register()/send_empty_reply() chain;
 *   * the loop is stepped one simulated 100 ms tick at a time (`sim_tick()` is
 *     one iteration of the stub's `while (1)` body: read_write(100), ++ticks,
 *     then the schedule for this mode), so a registerMe can be placed at ANY
 *     tick - including later than the old hard-coded 1.5 s - and the notify's
 *     latency is measured in ticks.
 *
 *   The constructor is NOT run in TESTING builds of the stub (bus names off
 *   guest; see NAC_PROFILE_MOCK_TESTING). The state it would initialise is set
 *   by sim_init_det(), which performs the same env -> knob reads.
 *
 * Output: one JSON object per line on stdout ({"case", "ok", "why", ...}).
 * The stub's own markers are NOT trace-only: they go to stderr through the
 * real fprintf (the file has to #include the stub before any macro could
 * shadow it), so `2>/dev/null` is what isolates the JSON. They are useful as
 * a trace; the verdicts never parse them.
 *
 * Build and run: python3 -m unittest tests.test_profile_mock_det
 * (host cc only; no guest toolchain, no QEMU, no bus).
 */
#include <stdio.h>
#define NAC_PROFILE_MOCK_TESTING 1
#include "nac_profile_mock.c"

#include <stdarg.h>

/* ------------------------------------------------------------- recorder */
#define SIM_MAX_NOTIFY 64
struct sim_notify {
    int tick;
    char client[64];
    int op;
    int seat;
    int user;
    int order_ok;                  /* (s,i,i,i) as the plugin expects */
};

static struct sim_notify g_notify[SIM_MAX_NOTIFY];
static int g_nnotify;
static int g_tick;
static int g_nreply;               /* empty method returns the stub sent */
static int g_nsignal;              /* signals the stub sent */
static int g_stock_notified;       /* the control schedule's own `notified` */

/* one notifyClient under construction (reset by dbus_message_new_signal) */
static int g_append_stage;         /* 0 = need string, 1 = seat, 2 = user, 3 = op */
static char g_append_client[64];
static int g_append_seat;
static int g_append_user;

/* source of the next registerMe arguments */
static const char *g_reg_client = "1";
static int g_reg_seat;
static int g_reg_args_mode;        /* 0 = (s,i), 1 = (i,s), 2 = (s) */

/* ------------------------------------------------------------- env */
#define SIM_MAX_ENV 8
static const char *g_env_keys[SIM_MAX_ENV];
static const char *g_env_vals[SIM_MAX_ENV];
static int g_nenv;

char *getenv(const char *name) {
    int i;
    for (i = 0; i < g_nenv; ++i)
        if (!strcmp(g_env_keys[i], name))
            return (char *)g_env_vals[i];
    return NULL;
}
static void sim_env(const char *k, const char *v) {
    if (g_nenv >= SIM_MAX_ENV) return;
    g_env_keys[g_nenv] = k;
    g_env_vals[g_nenv] = v;
    ++g_nenv;
}

/* ------------------------------------------------------------- dbus fakes */
static int g_err_set;
static int g_conn;

void *dbus_bus_get(int bus, void *err) { (void)bus; (void)err; return &g_conn; }
int dbus_bus_request_name(void *c, const char *n, unsigned int f, void *e) {
    (void)c; (void)n; (void)f; (void)e;
    return DBUS_REQUEST_NAME_REPLY_PRIMARY_OWNER;
}
void dbus_error_init(void *e) { (void)e; g_err_set = 0; }
int dbus_error_is_set(const void *e) { (void)e; return g_err_set; }
void dbus_error_free(void *e) { (void)e; g_err_set = 0; }
int dbus_connection_read_write(void *c, int t) { (void)c; (void)t; return 1; }
void *dbus_connection_pop_message(void *c) { (void)c; return NULL; }
void dbus_connection_flush(void *c) { (void)c; }
int dbus_connection_send(void *c, void *m, unsigned int *s) {
    (void)c; (void)s;
    if (!m) return 1;
    if (!strcmp((const char *)m, "reply"))
        ++g_nreply;
    else
        ++g_nsignal;
    return 1;
}
void dbus_connection_unref(void *c) { (void)c; }
void dbus_connection_set_exit_on_disconnect(void *c, int x) { (void)c; (void)x; }
int dbus_message_get_type(void *m) { (void)m; return DBUS_MESSAGE_TYPE_METHOD_CALL; }
const char *dbus_message_get_member(void *m) { return (const char *)m; }
void *dbus_message_new_method_return(void *call) { (void)call; return (void *)"reply"; }
void *dbus_message_new_signal(const char *p, const char *i, const char *m) {
    (void)p; (void)i;
    g_append_stage = 0;
    g_append_client[0] = 0;
    g_append_seat = 0;
    g_append_user = 0;
    return (void *)m;
}
void dbus_message_iter_init_append(void *m, void *it) { (void)m; (void)it; }
int dbus_message_iter_append_basic(void *it, int type, const void *value) {
    (void)it;
    if (type == DBUS_TYPE_STRING && g_append_stage == 0) {
        const char *s = *(const char *const *)value;
        int i = 0;
        if (s) while (s[i] && i < 63) { g_append_client[i] = s[i]; ++i; }
        g_append_client[i] = 0;
        g_append_stage = 1;
    } else if (type == DBUS_TYPE_INT32) {
        int v = *(const int32_t *)value;
        if (g_append_stage == 1) { g_append_seat = v; g_append_stage = 2; }
        else if (g_append_stage == 2) { g_append_user = v; g_append_stage = 3; }
        else if (g_append_stage == 3 && g_nnotify < SIM_MAX_NOTIFY) {
            struct sim_notify *n = &g_notify[g_nnotify++];
            n->tick = g_tick;
            n->op = v;
            n->seat = g_append_seat;
            n->user = g_append_user;
            n->order_ok = 1;
            {
                int i = 0;
                while (g_append_client[i] && i < 63) {
                    n->client[i] = g_append_client[i];
                    ++i;
                }
                n->client[i] = 0;
            }
            g_append_stage = 0;
        }
    }
    return 1;
}
void dbus_message_unref(void *m) { (void)m; }

int dbus_message_get_args(void *m, void *err, int first, ...) {
    va_list ap;
    int first_type = first;
    const char **sp = 0;
    int32_t *ip = 0;
    int match;
    (void)m; (void)err;
    va_start(ap, first);
    while (first != DBUS_TYPE_INVALID) {
        if (first == DBUS_TYPE_STRING) sp = va_arg(ap, const char **);
        else if (first == DBUS_TYPE_INT32) ip = va_arg(ap, int32_t *);
        first = va_arg(ap, int);
    }
    va_end(ap);
    /* the stub asks (s,i) first, then (i,s) as its fallback */
    match = (g_reg_args_mode == 0 && first_type == DBUS_TYPE_STRING) ||
            (g_reg_args_mode == 1 && first_type == DBUS_TYPE_INT32) ||
            (g_reg_args_mode == 2 && first_type == DBUS_TYPE_STRING);
    if (!match) { g_err_set = 1; return 0; }
    if (sp && g_reg_client) *sp = g_reg_client;
    if (ip && g_reg_args_mode != 2) *ip = g_reg_seat;
    return 1;
}

void _exit(int code) { (void)code; }
long syscall(long n, ...) { (void)n; return 0; }

/* ------------------------------------------------------------- driver */
static void sim_reset(void) {
    g_nnotify = 0;
    g_tick = 0;
    g_nreply = 0;
    g_nsignal = 0;
    g_stock_notified = 0;
    g_append_stage = 0;
    g_append_client[0] = 0;
    g_append_seat = 0;
    g_append_user = 0;
    g_nenv = 0;
    det = 0;
    det_nop = 0;
    det_nnotify1 = 0;
    det_nnotify2 = 0;
    det_reg_ticks = 0;
    det_op1_ticks = 15;
    det_op2_ticks = 45;
    det_op1_due = 0;
    det_op2_due = 0;
    det_nwait = 0;
    have_client = 0;
    client_id[0] = 0;
    client_seat = 0;
}

/* The constructor's knob block, run in the same order the constructor runs it
 * (env -> det -> delays), without the part that owns bus names. */
static void sim_init_det(const char *det_env, const char *op1, const char *op2) {
    const char *v;
    if (det_env) sim_env("NAC_PROFILE_DET", det_env);
    if (op1) sim_env("NAC_PROFILE_MOCK_OP1_TICKS", op1);
    if (op2) sim_env("NAC_PROFILE_MOCK_OP2_TICKS", op2);
    v = getenv("NAC_PROFILE_DET");
    det = (v && v[0] == '1' && v[1] == '\0') ? 1 : 0;
    if (!det) return;
    v = getenv("NAC_PROFILE_MOCK_OP1_TICKS");
    if (v && v[0]) det_op1_ticks = strtol(v, 0, 10);
    v = getenv("NAC_PROFILE_MOCK_OP2_TICKS");
    if (v && v[0]) det_op2_ticks = strtol(v, 0, 10);
    if (det_op1_ticks < 0) det_op1_ticks = 0;
    if (det_op2_ticks <= det_op1_ticks) det_op2_ticks = det_op1_ticks + 1;
}

/* One registerMe exactly as the bus delivers it. */
static void sim_register(int mode, const char *client, int seat) {
    g_reg_args_mode = mode;
    g_reg_client = client;
    g_reg_seat = seat;
    handle_call(&g_conn, (void *)"registerMe", g_tick, 1);
}

/* One iteration of the stub's loop body. */
static void sim_tick(void) {
    dbus_connection_read_write(&g_conn, 100);
    ++g_tick;
    if (det)
        tick_det(&g_conn, g_tick, 1);
    else
        tick_stock(&g_conn, g_tick, 1, &g_stock_notified);
}

static int count_op(int op) {
    int i, n = 0;
    for (i = 0; i < g_nnotify; ++i)
        if (g_notify[i].op == op) ++n;
    return n;
}

static int first_tick_of(int op) {
    int i;
    for (i = 0; i < g_nnotify; ++i)
        if (g_notify[i].op == op) return g_notify[i].tick;
    return -1;
}

static int all_client_is(const char *id) {
    int i;
    if (!g_nnotify) return 0;
    for (i = 0; i < g_nnotify; ++i)
        if (strcmp(g_notify[i].client, id)) return 0;
    return 1;
}

/* ------------------------------------------------------------- report */
static void report(const char *name, int ok, const char *why) {
    int i;
    printf("{\"case\": \"%s\", \"ok\": %d, \"why\": \"%s\", \"ticks\": %d, "
           "\"replies\": %d, \"signals\": %d, \"notify\": [",
           name, ok, why, g_tick, g_nreply, g_nsignal);
    for (i = 0; i < g_nnotify; ++i)
        printf("%s{\"t\": %d, \"client\": \"%s\", \"seat\": %d, \"user\": %d, "
               "\"op\": %d}", i ? ", " : "", g_notify[i].tick,
               g_notify[i].client, g_notify[i].seat, g_notify[i].user,
               g_notify[i].op);
    printf("]}\n");
}

/* ONE case = one recorder window. run_case() resets the state, runs the case,
 * reports ONE verdict, and fails the case if the notifyClient count differs
 * from what the case declared (an under-declared count is how the op=1 resend
 * and the "promoted client only got op=2" bugs were caught). */
static int g_section_emits;
static int g_expected_cursor = -1;

typedef int (*case_check)(void);

struct sim_case {
    const char *name;
    const char *why;
    const char *det, *op1, *op2;   /* env */
    int expect;                    /* notifyClient signals this case must see */
    case_check check;              /* extra predicates, 1 = pass            */
    void (*run)(void);             /* the scripted sequence                 */
};

static void run_case(const struct sim_case *c) {
    int ok;
    sim_reset();
    c->run();
    g_section_emits += g_nnotify;
    ok = (g_nnotify == c->expect) && (!c->check || c->check());
    report(c->name, ok, c->why);
}

static void expect_emits(int n) { g_expected_cursor = n; }

/* --------------------------------------------------------------- cases */
/* control: the 2026-12 default. `ticks` is a loop counter, so a client that
 * registers after ~1.5 s passes both gates at once and gets op=1 then op=2 on
 * the next two ticks. */
static void run_control_late(void) {
    int t;
    sim_init_det(0, 0, 0);
    for (t = 0; t < 60; ++t) sim_tick();
    sim_register(0, "1", 0);
    sim_tick();
    sim_tick();
}
static int check_control_late(void) {
    return first_tick_of(1) == 61 && first_tick_of(2) == 62;   /* register at 60 */
}

/* control: an early client still gets the historical tick-15/45 pair. */
static void run_control_early(void) {
    int t;
    sim_init_det(0, 0, 0);
    sim_register(0, "1", 0);
    for (t = 0; t < 46; ++t) sim_tick();
}
static int check_control_early(void) {
    return first_tick_of(1) == 15 && first_tick_of(2) == 45;
}

/* det: registerMe at tick 30, op=1 at +15, op=2 at +45, once each. */
static void run_det_master_first(void) {
    int t;
    sim_init_det("1", 0, 0);
    for (t = 0; t < 30; ++t) sim_tick();
    sim_register(0, "1", 3);
    for (t = 0; t < 46; ++t) sim_tick();
}
static int check_det_master_first(void) {
    return count_op(1) == 1 && count_op(2) == 1 && first_tick_of(1) == 45 &&
           first_tick_of(2) == 75 && g_notify[0].seat == 3 &&
           all_client_is("1");
}

/* det: no client for 90 ticks, then a late registerMe. The pair is anchored to
 * THAT registration (the old timer would have fired at ticks 16/46). */
static void run_det_reg_emits_nothing(void) {
    int t;
    sim_init_det("1", 0, 0);
    for (t = 0; t < 30; ++t) sim_tick();
    sim_register(0, "1", 3);
}
static void run_det_late(void) {
    int t;
    sim_init_det("1", 0, 0);
    for (t = 0; t < 90; ++t) sim_tick();
    sim_register(0, "1", 1);
    for (t = 0; t < 45; ++t) sim_tick();
}
static int check_det_late(void) {
    return first_tick_of(1) == 105 && first_tick_of(2) == 135 &&
           count_op(1) == 1;
}
/* ... and nothing is replayed later (the old stub never re-armed) */
static void run_det_no_replay(void) {
    int t;
    sim_init_det("1", 0, 0);
    sim_register(0, "1", 1);
    for (t = 0; t < 400; ++t) sim_tick();
}

/* det: a re-registration of the SAME id re-arms exactly one more pair. */
static void run_det_reregister_stage1(void) {
    int t;
    sim_init_det("1", 0, 0);
    sim_register(0, "1", 1);
    for (t = 0; t < 50; ++t) sim_tick();
    sim_register(0, "1", 1);      /* retry / reconnect: no immediate emit */
}
static int check_det_reregister_stage1(void) {
    return count_op(1) == 1 && count_op(2) == 1;
}
static void run_det_reregister_stage2(void) {
    int t;
    sim_init_det("1", 0, 0);
    sim_register(0, "1", 1);
    for (t = 0; t < 50; ++t) sim_tick();
    sim_register(0, "1", 1);
    for (t = 0; t < 50; ++t) sim_tick();
    sim_register(0, "1", 1);      /* a DOUBLE registerMe in one tick ... */
    sim_register(0, "1", 1);      /* ... must still arm ONE pair        */
    for (t = 0; t < 50; ++t) sim_tick();
}
static int check_det_reregister_stage2(void) {
    return count_op(1) == 3 && count_op(2) == 3;
}

/* det: another id arrives while the target's pair is pending: answered, not
 * adopted, then served AFTER the target (single client at a time). */
static void run_det_busy(void) {
    int t;
    sim_init_det("1", 0, 0);
    sim_register(0, "1", 1);
    sim_register(0, "2", 2);
    for (t = 0; t < 50; ++t) sim_tick();
}
static int check_det_busy(void) {
    return g_nreply == 2 && count_op(1) == 2 && count_op(2) == 2 &&
           !strcmp(g_notify[0].client, "1") && !strcmp(g_notify[1].client, "1") &&
           !strcmp(g_notify[2].client, "2") && !strcmp(g_notify[3].client, "2");
}

/* det: payload shape and parser tolerance. */
static void run_det_payload(void) {
    int t;
    sim_init_det("1", 0, 0);
    sim_register(0, "7", 2);
    for (t = 0; t < 50; ++t) sim_tick();
}
static int check_det_payload(void) {
    return g_notify[0].order_ok && g_notify[0].seat == 2 &&
           g_notify[0].user == 1 && !strcmp(g_notify[0].client, "7");
}
static void run_det_ints_first(void) {
    int t;
    sim_init_det("1", 0, 0);
    sim_register(1, "9", 4);
    for (t = 0; t < 50; ++t) sim_tick();
}
static int check_det_ints_first(void) {
    return !strcmp(g_notify[0].client, "9") && g_notify[0].seat == 4;
}
static void run_det_empty_id(void) {
    int t;
    sim_init_det("1", 0, 0);
    sim_register(2, "", 1);
    for (t = 0; t < 50; ++t) sim_tick();
}
static void run_det_off(void) {
    int t;
    sim_init_det(0, "2", "3");
    for (t = 0; t < 200; ++t) sim_tick();
}
static void run_det_op1_zero(void) {
    sim_init_det("1", "0", "0");
    sim_register(0, "1", 1);
    sim_tick();
}
static int check_det_op1_zero(void) {
    return first_tick_of(1) == 1 && first_tick_of(2) == 1;  /* both on tick 1 */
}

/* --------------------------------------------------------------- suites */
static void sec_control(void) {
    static const struct sim_case cs[] = {
        {"control_master_registers_late",
         "stock: a late registrant gets op=1 then op=2 on the next ticks (the "
         "1.5 s/4.5 s gates expired while no client existed); the pair is "
         "loop-anchored, not register-anchored",
         0, 0, 0, 2, check_control_late, run_control_late},
        {"control_early_register_anchor_is_loop",
         "stock: an early registrant gets the historical tick-15/45 pair",
         0, 0, 0, 2, check_control_early, run_control_early},
    };
    unsigned i;
    for (i = 0; i < sizeof(cs) / sizeof(cs[0]); ++i) run_case(&cs[i]);
    expect_emits(4);
}

static void sec_order(void) {
    static const struct sim_case cs[] = {
        {"det_register_emits_nothing",
         "NAC_PROFILE_DET=1: registerMe alone emits no notifyClient",
         "1", 0, 0, 0, 0, run_det_reg_emits_nothing},
        {"det_master_first_order",
         "op=1 exactly register+15 ticks, op=2 register+45, once each, to the "
         "registering id",
         "1", 0, 0, 2, check_det_master_first, run_det_master_first},
        {"det_mock_first_late_register",
         "90 ticks without a client then registerMe: op=1 at +15 (105), op=2 at "
         "+45 (135) - never anchored to the mock's start",
         "1", 0, 0, 2, check_det_late, run_det_late},
        {"det_no_replay_without_reregister",
         "400 ticks after one registration: still exactly one pair",
         "1", 0, 0, 2, 0, run_det_no_replay},
    };
    unsigned i;
    for (i = 0; i < sizeof(cs) / sizeof(cs[0]); ++i) run_case(&cs[i]);
    expect_emits(6);
}

static void sec_idempotence(void) {
    static const struct sim_case cs[] = {
        {"det_reregister_is_idempotent",
         "a re-registration of the same id emits nothing by itself",
         "1", 0, 0, 2, check_det_reregister_stage1, run_det_reregister_stage1},
        {"det_reregister_one_more_pair",
         "re-register then a double registerMe in one tick: one pair per "
         "registration, never a duplicate",
         "1", 0, 0, 6, check_det_reregister_stage2, run_det_reregister_stage2},
    };
    unsigned i;
    for (i = 0; i < sizeof(cs) / sizeof(cs[0]); ++i) run_case(&cs[i]);
    expect_emits(8);
}

static void sec_busy(void) {
    static const struct sim_case cs[] = {
        {"det_second_client_deferred",
         "a second id while the target is pending: both registerMe answered, "
         "target keeps its id, the other is served after it (single-client)",
         "1", 0, 0, 4, check_det_busy, run_det_busy},
    };
    run_case(&cs[0]);
    expect_emits(4);
}

static void sec_guards(void) {
    static const struct sim_case cs[] = {
        {"det_payload_shape",
         "notifyClient(s client, i seat, i user=1, i op)",
         "1", 0, 0, 2, check_det_payload, run_det_payload},
        {"det_ints_then_string_tolerated",
         "(i,s) registration accepted like the stock parser",
         "1", 0, 0, 2, check_det_ints_first, run_det_ints_first},
        {"det_empty_client_ignored",
         "empty client id: nothing latched, nothing emitted",
         "1", 0, 0, 0, 0, run_det_empty_id},
        {"det_off_without_client_is_noop",
         "knob 0 with det-only env set: the det schedule is never stepped",
         0, "2", "3", 0, 0, run_det_off},
        {"det_op1_zero_immediate",
         "op1_ticks=0 -> op=1 on the next tick; op2 clamped to op1+1 (same tick)",
         "1", "0", "0", 2, check_det_op1_zero, run_det_op1_zero},
    };
    unsigned i;
    for (i = 0; i < sizeof(cs) / sizeof(cs[0]); ++i) run_case(&cs[i]);
    expect_emits(6);
}

int main(void) {
    static const struct { const char *name; void (*fn)(void); } sections[] = {
        {"control", sec_control}, {"order", sec_order},
        {"idempotence", sec_idempotence}, {"busy", sec_busy},
        {"guards", sec_guards},
    };
    unsigned i, n = sizeof(sections) / sizeof(sections[0]);
    int all = 1;
    for (i = 0; i < n; ++i) {
        g_section_emits = 0;
        g_expected_cursor = -1;
        sections[i].fn();
        if (g_expected_cursor < 0) {
            printf("{\"case\": \"section_%s_missing_expectation\", \"ok\": 0, "
                   "\"why\": \"section did not call expect_emits\"}\n",
                   sections[i].name);
            all = 0;
        } else if (g_section_emits != g_expected_cursor) {
            printf("{\"case\": \"section_%s_count\", \"ok\": 0, \"seen\": %d, "
                   "\"expected\": %d, \"why\": \"section emits != expect_emits\"}\n",
                   sections[i].name, g_section_emits, g_expected_cursor);
            all = 0;
        }
        printf("{\"case\": \"section_%s_done\", \"ok\": 1, \"emits\": %d}\n",
               sections[i].name, g_section_emits);
    }
    printf("{\"case\": \"emit_tally\", \"ok\": %d, \"sections\": %u, "
           "\"why\": \"every section emitted exactly what its cases declared\"}\n",
           all, n);
    return 0;
}
