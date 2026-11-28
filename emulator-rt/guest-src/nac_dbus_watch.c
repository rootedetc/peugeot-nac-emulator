/* nac_dbus_watch.c - passive diagnostic D-Bus signal listener for the guest.
 *
 * The LANE is opaque at two points: whether the master's ClientBroker really
 * emits sgnShowMainScreen, and what NSM signals it publishes while the LUC
 * sessions change. dbus-monitor is not in this image, so this helper adds a
 * match rule for the interesting interfaces and logs each signal (member +
 * the first few string/int/object-path arguments) to stderr.
 *
 * It only *listens*: no method calls, no replies, no state change.
 * Built -nostdlib against the guest libdbus-1.so.3/libc and preloaded into
 * busybox; the constructor starts the loop for NAC_DBUS_WATCH_SECS seconds.
 */
extern int printf(const char *, ...);
extern char *getenv(const char *);
extern int strcmp(const char *, const char *);
extern char *strstr(const char *, const char *);
extern long strtol(const char *, char **, int);
extern int usleep(unsigned int);

typedef void *Ptr;
typedef unsigned int U32;
typedef union { void *align; unsigned long long a64; char bytes[160]; } Iter;

extern Ptr dbus_bus_get(int, Ptr);
extern int dbus_bus_add_match(Ptr, const char *, Ptr);
extern int fflush(void *);
extern int setvbuf(void *, char *, int, unsigned long);
extern void *stdout;
extern int dbus_connection_read_write_dispatch(Ptr, int);
extern Ptr dbus_connection_add_filter(Ptr, void *, Ptr, Ptr);
extern int dbus_message_get_type(Ptr);
#define MSG_SIGNAL 4
#define MSG_METHOD_CALL 1
extern const char *dbus_message_get_interface(Ptr);
extern const char *dbus_message_get_member(Ptr);
extern const char *dbus_message_get_path(Ptr);
extern int dbus_message_iter_init(Ptr, Iter *);
extern int dbus_message_iter_get_arg_type(Iter *);
extern void dbus_message_iter_get_basic(Iter *, void *);
extern int dbus_message_iter_next(Iter *);
extern void dbus_message_iter_recurse(Iter *, Iter *);

#define BUS_SYSTEM 1
#define TYPE_STRING 's'
#define TYPE_OBJPATH 'o'
#define TYPE_UINT32 'u'
#define TYPE_INT32 'i'
#define TYPE_VARIANT 'v'
#define TYPE_STRUCT '('

static Ptr g_conn;

/* ClientBroker client ids travel as `v` (QDBusVariant) - the HMI calls
 * allocateBroker/sltStartSession/sltRegisterInputCommand with a variant that
 * wraps the ClientId string. Log one level into a variant (and, for the input
 * line, the struct members) or the id stays invisible and a HOME command can
 * never be matched to the registered client. */
static void print_value(Iter *it, int depth)
{
    int t = dbus_message_iter_get_arg_type(it);
    if (t == TYPE_STRING) {
        const char *s = 0;
        dbus_message_iter_get_basic(it, &s);
        printf("s'%s'", s ? s : "");
    } else if (t == TYPE_OBJPATH) {
        const char *s = 0;
        dbus_message_iter_get_basic(it, &s);
        printf("o'%s'", s ? s : "");
    } else if (t == TYPE_UINT32) {
        U32 v = 0;
        dbus_message_iter_get_basic(it, &v);
        printf("u%u", v);
    } else if (t == TYPE_INT32) {
        int v = 0;
        dbus_message_iter_get_basic(it, &v);
        printf("i%d", v);
    } else if ((t == TYPE_VARIANT || t == TYPE_STRUCT) && depth < 3) {
        Iter sub;
        int n = 0;
        printf("%c", t);
        dbus_message_iter_recurse(it, &sub);
        printf(t == TYPE_VARIANT ? "[" : "(");
        do {
            if (n) printf(",");
            print_value(&sub, depth + 1);
            ++n;
        } while (n < 6 && dbus_message_iter_next(&sub));
        printf(t == TYPE_VARIANT ? "]" : ")");
    } else {
        printf("<type%c>", t ? t : '?');
    }
}

static void log_args(Ptr msg)
{
    Iter it;
    int n = 0;
    if (!dbus_message_iter_init(msg, &it)) return;
    do {
        printf(" arg%d=", n);
        print_value(&it, 0);
        ++n;
        if (n >= 4) break;
    } while (dbus_message_iter_next(&it));
}

static int matches(const char *iface, const char *member)
{
    (void)member;
    if (!iface) return 0;
    if (strstr(iface, "clientbroker")) return 1;
    if (strstr(iface, "LifeCycleConsumer")) return 1;
    if (strstr(iface, "NodeStateManager.Consumer")) return 1;
    if (strstr(iface, "NodeStateManager.LifecycleControl")) return 1;
    if (strstr(iface, "HmiAfwk")) return 1;
    if (strstr(iface, "LUCInterface")) return 1;
    /* B2 observables: the ScreenManager server surface (requestShow(i[,u]),
     * requestHide(i), sgnShowing/sgnHiding/sgnShowResult/sgnHideResult,
     * sgnFocusGained/sgnFocusLost) - see notes/re/display-config-contract.md */
    if (strstr(iface, "screenmanagerserver")) return 1;
    /* T-NAV-1 observables: PAS registration (pclInitLibrary ->
     * persIpcRegisterToPAS -> org.genivi.persistence.admin D-Bus calls) */
    if (strstr(iface, "persistence.admin")) return 1;
    return 0;
}

/* libdbus filter: called for every incoming message before dispatch. We log
 * the LUC-relevant signals and always return NOT_YET_HANDLED so the normal
 * dispatch path is untouched. */
static int watch_filter(Ptr conn, Ptr msg, Ptr user_data)
{
    const char *iface, *member, *path;
    int mtype;
    (void)conn; (void)user_data;
    mtype = dbus_message_get_type(msg);
    if (mtype != MSG_SIGNAL && mtype != MSG_METHOD_CALL) return 0;
    iface = dbus_message_get_interface(msg);
    member = dbus_message_get_member(msg);
    path = dbus_message_get_path(msg);
    if (!matches(iface, member)) return 0;
    printf("NAC_DBUS_%s iface=%s member=%s path=%s",
           mtype == MSG_SIGNAL ? "SIGNAL" : "CALL",
           iface ? iface : "?", member ? member : "?", path ? path : "?");
    log_args(msg);
    printf("\n");
    fflush(stdout);   /* the witness reads this log mid-run; keep it unbuffered */
    return 0;
}

__attribute__((constructor)) static void run(void)
{
    long secs;
    const char *env = getenv("NAC_DBUS_WATCH_SECS");
    secs = env ? strtol(env, 0, 10) : 0;
    if (secs <= 0) secs = 300;
    setvbuf(stdout, 0, 2 /*_IONBF*/, 0);
    printf("NAC_DBUS_WATCH begin secs=%ld\n", secs);
    g_conn = dbus_bus_get(BUS_SYSTEM, 0);
    if (!g_conn) {
        printf("NAC_DBUS_WATCH state=no_bus\n");
        return;
    }
    /* broad matches; the log filter below keeps only the LUC-relevant ones */
    dbus_bus_add_match(g_conn,
        "type='signal',interface='org.ovip.uifwk.clientbroker'", 0);
    /* Method calls too: allocateBroker/sltStartSession/sltRegisterInputCommand
     * carry the ClientId and the registered input/output lines, which is what a
     * HOME command has to match. Root may eavesdrop; the filter only logs. */
    dbus_bus_add_match(g_conn,
        "type='method_call',interface='org.ovip.uifwk.clientbroker'", 0);
    dbus_bus_add_match(g_conn,
        "type='signal',interface='org.genivi.NodeStateManager.LifeCycleConsumer'", 0);
    dbus_bus_add_match(g_conn,
        "type='signal',interface='org.genivi.NodeStateManager.Consumer'", 0);
    dbus_bus_add_match(g_conn,
        "type='signal',interface='org.genivi.NodeStateManager.LifecycleControl'", 0);
    dbus_bus_add_match(g_conn,
        "type='signal',interface='org.ovip.uifwk.screenmanagerserver'", 0);
    dbus_bus_add_match(g_conn,
        "type='method_call',interface='org.ovip.uifwk.screenmanagerserver'", 0);
    dbus_bus_add_match(g_conn,
        "type='signal',interface='org.genivi.persistence.admin'", 0);
    dbus_bus_add_match(g_conn,
        "type='method_call',interface='org.genivi.persistence.admin'", 0);
    dbus_connection_add_filter(g_conn, (void *)watch_filter, 0, 0);
    printf("NAC_DBUS_WATCH match_rules_added filter=on\n");
    {
        long n = 0;
        while (n < secs * 10) {
            dbus_connection_read_write_dispatch(g_conn, 200);
            ++n;
        }
    }
    printf("NAC_DBUS_WATCH end\n");
}
