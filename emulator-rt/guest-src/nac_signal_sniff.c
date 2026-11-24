/* nac_signal_sniff.c - tiny system-bus signal logger for the stock lane.
 *
 * Adds a match for signals from org.ovip.uifwk and prints the member +
 * signature + scalar/string arguments for a bounded time. Diagnostic only;
 * it never sends anything. Preloaded into busybox, constructor runs and exits.
 *
 * Env: NAC_SNIFF_SECS (default 30), NAC_SNIFF_MATCH (default sender).
 */
typedef void *Ptr;
typedef union { void *align; unsigned long long align64; char bytes[128]; } Iter;
extern char *getenv(const char *);
extern int atoi(const char *);
extern int printf(const char *, ...);
extern void _exit(int);

extern Ptr dbus_bus_get(int, Ptr);
extern int dbus_bus_add_match(Ptr, const char *, Ptr);
extern void dbus_connection_flush(Ptr);
extern int dbus_connection_read_write_dispatch(Ptr, int);
extern Ptr dbus_connection_pop_message(Ptr);
extern void dbus_message_unref(Ptr);
extern const char *dbus_message_get_member(Ptr);
extern const char *dbus_message_get_interface(Ptr);
extern const char *dbus_message_get_path(Ptr);
extern const char *dbus_message_get_signature(Ptr);
extern int dbus_message_iter_init(Ptr, Iter *);
extern int dbus_message_iter_get_arg_type(Iter *);
extern void dbus_message_iter_get_basic(Iter *, void *);
extern int dbus_message_iter_next(Iter *);
extern int dbus_message_iter_recurse(Iter *, Iter *);

static void dump_iter(Iter *it, int depth)
{
    int type;
    int n = 0;
    while ((type = dbus_message_iter_get_arg_type(it)) != 0) {
        if (type == 's' || type == 'o' || type == 'g') {
            const char *s = 0;
            dbus_message_iter_get_basic(it, &s);
            printf(" arg%d=s:%s", n, s ? s : "-");
        } else if (type == 'i' || type == 'u' || type == 'y' || type == 'b') {
            unsigned int v = 0;
            dbus_message_iter_get_basic(it, &v);
            printf(" arg%d=%c:%u", n, (char)type, v);
        } else if ((type == 'v' || type == 'r' || type == 'a') && depth < 3) {
            Iter sub;
            dbus_message_iter_recurse(it, &sub);
            printf(" arg%d=%c(", n, (char)type);
            dump_iter(&sub, depth + 1);
            printf(")");
        } else {
            printf(" arg%d=%c", n, (char)type);
        }
        n++;
        if (!dbus_message_iter_next(it)) break;
    }
}

__attribute__((constructor)) static void run(void)
{
    const char *secs_s = getenv("NAC_SNIFF_SECS");
    const char *match = getenv("NAC_SNIFF_MATCH");
    int secs = secs_s ? atoi(secs_s) : 30;
    int i;
    Ptr bus;
    if (!match || !*match) match = "type='signal',sender='org.ovip.uifwk'";
    bus = dbus_bus_get(1, 0); /* DBUS_BUS_SYSTEM */
    if (!bus) {
        printf("NAC_SNIFF state=no_bus\n");
        _exit(1);
    }
    dbus_bus_add_match(bus, match, 0);
    dbus_connection_flush(bus);
    printf("NAC_SNIFF state=armed secs=%d match=%s\n", secs, match);
    for (i = 0; i < secs * 2; ++i) {
        Ptr msg;
        dbus_connection_read_write_dispatch(bus, 500);
        while ((msg = dbus_connection_pop_message(bus)) != 0) {
            const char *member = dbus_message_get_member(msg);
            const char *iface = dbus_message_get_interface(msg);
            const char *path = dbus_message_get_path(msg);
            const char *sig = dbus_message_get_signature(msg);
            Iter it;
            printf("NAC_SNIFF_SIGNAL iface=%s member=%s path=%s sig=%s",
                   iface ? iface : "-", member ? member : "-",
                   path ? path : "-", sig ? sig : "-");
            if (dbus_message_iter_init(msg, &it)) dump_iter(&it, 0);
            printf("\n");
            dbus_message_unref(msg);
        }
    }
    printf("NAC_SNIFF state=done\n");
    _exit(0);
}
