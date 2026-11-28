/* Opt-in ClientBroker diagnostic for the snapshot lane.
 * Build as a -nostdlib preload for the guest's busybox, against libdbus-1.
 * Keep one bus connection throughout the sequence; the methods are NoReply.
 * Follow them with an Introspect call on the same connection as a barrier.
 */
typedef void *Ptr;
typedef union { void *align; unsigned long long align64; char bytes[128]; } Iter;
extern char *getenv(const char *);
extern int strcmp(const char *, const char *);
extern int printf(const char *, ...);
extern int fflush(void *);
extern void _exit(int);
extern Ptr dbus_bus_get(int, Ptr);
extern const char *dbus_bus_get_unique_name(Ptr);
extern Ptr dbus_message_new_method_call(const char *, const char *, const char *, const char *);
extern void dbus_message_iter_init_append(Ptr, Iter *);
extern int dbus_message_iter_open_container(Iter *, int, const char *, Iter *);
extern int dbus_message_iter_close_container(Iter *, Iter *);
extern int dbus_message_iter_append_basic(Iter *, int, const void *);
extern void dbus_message_set_no_reply(Ptr, int);
extern int dbus_connection_send(Ptr, Ptr, unsigned int *);
extern Ptr dbus_connection_send_with_reply_and_block(Ptr, Ptr, int, Ptr);
extern const char *dbus_message_get_signature(Ptr);
extern void dbus_message_unref(Ptr);
extern void dbus_error_init(Ptr);
extern void dbus_error_free(Ptr);

/* Optional W1 client-side diagnostic. Interpose the stock lookup without
 * changing its descriptor, return value, or error state. On ARM Qt5,
 * interfaceName returns a one-word QString via a hidden result register.
 */
extern Ptr dlsym(Ptr, const char *);
typedef struct _IO_FILE FILE;
extern int fprintf(FILE *, const char *, ...);
extern FILE *stderr;
extern int getpid(void);
extern FILE *fopen(const char *, const char *);
extern char *fgets(char *, int, FILE *);
extern int fclose(FILE *);
extern char *strstr(const char *, const char *);
extern int snprintf(char *, __SIZE_TYPE__, const char *, ...);
extern long readlink(const char *, char *, __SIZE_TYPE__);

typedef struct { Ptr data; } QtString;
typedef struct {
    int ref, size, alloc;
    long offset;
} QtArrayData;

static int copy_name(const QtString *str, char *out, unsigned int cap)
{
    const QtArrayData *data = str->data;
    const unsigned short *chars;
    unsigned int n, i;
    n = data && data->size > 0 ? (unsigned int)data->size : 0;
    if (n >= cap) n = cap - 1;
    if (n) {
        chars = (const unsigned short *)((const char *)data + data->offset);
        for (i = 0; i < n; ++i) out[i] = chars[i] < 128 ? (char)chars[i] : '?';
    }
    out[n] = 0;
    return n != 0;
}

static int trace_name(const void *descriptor, const char *accessor,
                      char *out, unsigned int cap)
{
    void (*get_name)(QtString *, const void *) = dlsym((Ptr)-1, accessor);
    void (*destroy)(QtString *) = dlsym((Ptr)-1, "_ZN7QStringD1Ev");
    QtString str;
    int ok;
    if (!get_name || !destroy) return 0;
    get_name(&str, descriptor);
    ok = copy_name(&str, out, cap);
    destroy(&str);
    return ok;
}

static void dump_maps(void)
{
    /* Resolve crash pc/lr and the status-line group pointers offline: the HMI's
     * own /proc/self/maps is the only table that ties an address printed on the
     * serial console to a module. The stock exception handler's report has no
     * maps member, and ASLR makes addresses differ between boots, so print the
     * table once at process start on the serial channel (stderr, not the
     * journal). Opt-in: the shipped default behaviour is unchanged. */
    const char *on = getenv("NAC_HMI_MAPS");
    FILE *maps, *out;
    char line[512];
    int pid = getpid(), n = 0;
    if (!on || strcmp(on, "1")) return;
    /* The stock unit runs the app as stdOVIPuser and its stderr is not always
     * the serial console (the B4 runs show no HMI output at all, while the
     * known-good stock run does print the bridge line). Write the table to
     * /dev/console directly and fall back to stderr only if that is denied. */
    out = fopen("/dev/console", "w");
    if (!out) out = stderr;
    maps = fopen("/proc/self/maps", "r");
    if (!maps) {
        fprintf(out, "NAC_HMI_MAPS pid=%d state=unavailable\n", pid);
        if (out != stderr) fclose(out);
        return;
    }
    while (n < 400 && fgets(line, sizeof(line), maps)) {
        fprintf(out, "NAC_HMI_MAPS pid=%d %s", pid, line);
        n++;
    }
    fclose(maps);
    fprintf(out, "NAC_HMI_MAPS_END pid=%d count=%d channel=%s\n",
            pid, n, out == stderr ? "stderr" : "console");
    if (out != stderr) fclose(out);
}

static void trace_resources(const char *phase)
{
    FILE *maps = fopen("/proc/self/maps", "r");
    char line[512], fd_path[40];
    int i, pid = getpid();
    if (maps) {
        while (fgets(line, sizeof(line), maps)) {
            if (strstr(line, "libHmiAfwkService.so") ||
                strstr(line, "libQt5ServiceFramework.so") ||
                strstr(line, "libqsqlite.so"))
                fprintf(stderr, "NAC_HMI_QSF_MAP pid=%d phase=%s %s", pid, phase, line);
        }
        fclose(maps);
    }
    for (i = 0; i < 256; ++i) {
        long n;
        snprintf(fd_path, sizeof(fd_path), "/proc/self/fd/%d", i);
        n = readlink(fd_path, line, sizeof(line) - 1);
        if (n < 0) continue;
        line[n] = 0;
        if (strstr(line, "services.db") || strstr(line, "QtServiceFramework_"))
            fprintf(stderr, "NAC_HMI_QSF_DB pid=%d phase=%s fd=%d path=%s\n",
                    pid, phase, i, line);
    }
}

Ptr nac_trace_load(Ptr manager, const void *descriptor)
    __asm__("_ZN15QServiceManager13loadInterfaceERK27QServiceInterfaceDescriptor");
Ptr nac_trace_load(Ptr manager, const void *descriptor)
{
    Ptr (*lookup)(Ptr, const void *) =
        dlsym((Ptr)-1, "_ZN15QServiceManager13loadInterfaceERK27QServiceInterfaceDescriptor");
    int (*get_error)(Ptr);
    Ptr result;
    char name[192];
    int trace = getenv("NAC_HMI_TRACE_QSF") && descriptor &&
                trace_name(descriptor, "_ZNK27QServiceInterfaceDescriptor13interfaceNameEv",
                           name, sizeof(name));
    if (!lookup) {
        fprintf(stderr, "NAC_HMI_QSF original_lookup_missing\n");
        return 0;
    }
    if (trace) {
        fprintf(stderr, "NAC_HMI_QSF pid=%d begin iface=%s\n", getpid(), name);
        if (strstr(name, ".HmiAfwk.")) trace_resources("before");
    }
    result = lookup(manager, descriptor);
    if (trace) {
        get_error = dlsym((Ptr)-1, "_ZNK15QServiceManager5errorEv");
        fprintf(stderr, "NAC_HMI_QSF pid=%d end iface=%s object=%p error=%d\n",
                getpid(), name, result, get_error ? get_error(manager) : -1);
        if (strstr(name, ".HmiAfwk.")) trace_resources("after");
    }
    return result;
}

/* QList's result storage is supplied by the caller. Record the stock
 * descriptor count without retaining or modifying the returned list. */
typedef struct { int ref, alloc, begin, end; } QtListData;

static Ptr trace_find(QtListData **result, Ptr manager, const void *query,
                      const char *symbol, const char *accessor)
{
    void (*find)(QtListData **, Ptr, const void *) = dlsym((Ptr)-1, symbol);
    char name[192];
    int trace = 0;
    if (!find) {
        fprintf(stderr, "NAC_HMI_QSF original_find_missing symbol=%s\n", symbol);
        _exit(126);
    }
    if (getenv("NAC_HMI_TRACE_QSF") && query) {
        if (accessor)
            trace = trace_name(query, accessor, name, sizeof(name));
        else
            trace = copy_name(query, name, sizeof(name));
    }
    if (trace) fprintf(stderr, "NAC_HMI_QSF pid=%d find_begin query=%s\n", getpid(), name);
    find(result, manager, query);
    if (trace) fprintf(stderr, "NAC_HMI_QSF pid=%d find_end query=%s descriptors=%d\n",
                       getpid(), name, *result ? (*result)->end - (*result)->begin : -1);
    return result;
}

Ptr nac_trace_find_name(QtListData **result, Ptr manager, const void *query)
    __asm__("_ZNK15QServiceManager14findInterfacesERK7QString");
Ptr nac_trace_find_name(QtListData **result, Ptr manager, const void *query)
{
    return trace_find(result, manager, query, "_ZNK15QServiceManager14findInterfacesERK7QString", 0);
}

Ptr nac_trace_find_filter(QtListData **result, Ptr manager, const void *query)
    __asm__("_ZNK15QServiceManager14findInterfacesERK14QServiceFilter");
Ptr nac_trace_find_filter(QtListData **result, Ptr manager, const void *query)
{
    return trace_find(result, manager, query, "_ZNK15QServiceManager14findInterfacesERK14QServiceFilter",
                      "_ZNK14QServiceFilter13interfaceNameEv");
}

static int call(Ptr bus, const char *method, const char *id, int structure,
                const char *name, const char *base)
{
    Ptr m;
    Iter args, variant, record;
    int internal = 1;
    unsigned int serial;
    printf("NAC_HMI_REGISTER call=%s id=%s wire=%s name=%s base=%s\n",
           method, id ? id : "-", structure ? "(s)" : "s",
           name ? name : "-", base ? base : "-");
    m = dbus_message_new_method_call("org.ovip.uifwk", "/Public/Broker",
                                    "org.ovip.uifwk.clientbroker", method);
    if (!m) return 0;
    dbus_message_iter_init_append(m, &args);
    if (id && (!dbus_message_iter_open_container(&args, 'v', structure ? "(s)" : "s", &variant)
        || (structure && !dbus_message_iter_open_container(&variant, 'r', 0, &record))
        || !dbus_message_iter_append_basic(structure ? &record : &variant, 's', &id)
        || (structure && !dbus_message_iter_close_container(&variant, &record))
        || !dbus_message_iter_close_container(&args, &variant))) goto marshal;
    if (base && (!dbus_message_iter_append_basic(&args, 's', &name)
        || !dbus_message_iter_append_basic(&args, 's', &base)
        || !dbus_message_iter_append_basic(&args, 'b', &internal))) goto marshal;
    dbus_message_set_no_reply(m, 1);
    if (!dbus_connection_send(bus, m, &serial)) goto marshal;
    printf("NAC_HMI_REGISTER queued=%s serial=%u reply=not_requested\n", method, serial);
    dbus_message_unref(m);
    return 1;
marshal:
    dbus_message_unref(m);
    printf("NAC_HMI_REGISTER marshal_failed=%s\n", method);
    return 0;
}

static int barrier(Ptr bus)
{
    struct { const char *name, *message; unsigned char reserved[32]; } err;
    Ptr reply, m = dbus_message_new_method_call("org.ovip.uifwk", "/Public/Broker",
                            "org.freedesktop.DBus.Introspectable", "Introspect");
    if (!m) return 0;
    dbus_error_init(&err);
    reply = dbus_connection_send_with_reply_and_block(bus, m, 4000, &err);
    if (reply) {
        printf("NAC_HMI_REGISTER barrier_reply signature=%s\n", dbus_message_get_signature(reply));
        dbus_message_unref(reply);
    } else {
        printf("NAC_HMI_REGISTER barrier_error %s: %s\n",
               err.name ? err.name : "-", err.message ? err.message : "-");
    }
    dbus_error_free(&err);
    dbus_message_unref(m);
    return reply != 0;
}

__attribute__((constructor)) static void run(void)
{
    const char *base = getenv("NAC_HMI_REGISTER_BASE");
    const char *order = getenv("NAC_HMI_REGISTER_ORDER");
    const char *wire = getenv("NAC_HMI_REGISTER_WIRE");
    const char *id = getenv("NAC_HMI_REGISTER_ID");
    const char *name = "HmiSessionState";
    int before = order && !strcmp(order, "before");
    int structure = !wire || strcmp(wire, "string");
    Ptr bus;
    int ok = 0;
    dump_maps();
    if (!base) return;
    if (!id || !*id) id = "HMIInternalApplication";
    bus = dbus_bus_get(1, 0);
    if (!bus) {
        printf("NAC_HMI_REGISTER system_bus_unavailable\n");
        goto finish;
    }
    if (!strcmp(base, "self")) base = dbus_bus_get_unique_name(bus);
    if (!base) goto finish;
    ok = call(bus, "allocateBroker", id, structure, 0, 0);
    ok &= call(bus, "sltStartSession", id, structure, name, base);
    if (before) ok &= call(bus, "setHMIInternalAppId", id, structure, 0, 0);
    ok &= call(bus, "sltInitializationDone", id, structure, 0, 0);
    if (!before) ok &= call(bus, "setHMIInternalAppId", id, structure, 0, 0);
    ok &= call(bus, "sltLUCEnable", 0, structure, 0, 0);
    ok &= barrier(bus);
finish:
    fflush(0);
    _exit(ok ? 0 : 1);
}
