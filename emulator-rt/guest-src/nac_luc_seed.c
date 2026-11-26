/* nac_luc_seed.c - persist a Last User Context through the STOCK NSC API.
 *
 * Why this exists: on a cold emulator rootfs the NSC's LUC persistence file
 * (/var/lib/node-startup-controller/last-user-conext, LUC_PATH) does not exist,
 * so the stock luc-starter logs "Failed to read the last user context" and
 * never issues systemd StartUnit for any LUC component. In production that
 * file is written by the HMI master calling the NSC's
 * BeginLUCRegistration()/RegisterWithLUC(a{ias})/FinishLUCRegistration()
 * handshake. This helper makes exactly those three stock D-Bus calls (same
 * destination/path/interface/signatures) with one LUC entry, which makes the
 * real NSC write the real persistence file through its own code path.
 *
 * It does not fake any reply and it does not write firmware/persistence bytes
 * itself: the NSC service does the write after this stock registration
 * sequence. Diagnostic lane only, opt-in via NAC_RT_SEED_LUC=1.
 *
 * Built -nostdlib against the guest libdbus-1.so.3/libc and preloaded into
 * busybox; the constructor performs the sequence and returns.
 */
extern int printf(const char *, ...);
extern char *getenv(const char *);
extern int usleep(unsigned int);

typedef void *Ptr;
typedef unsigned int U32;
typedef union { void *align; unsigned long long a64; char bytes[160]; } Iter;

extern Ptr dbus_bus_get(int, Ptr);
extern Ptr dbus_message_new_method_call(const char *, const char *,
                                        const char *, const char *);
extern int dbus_message_iter_init_append(Ptr, Iter *);
extern int dbus_message_iter_open_container(Iter *, int, const char *, Iter *);
extern int dbus_message_iter_close_container(Iter *, Iter *);
extern int dbus_message_iter_append_basic(Iter *, int, const void *);
extern int dbus_connection_send(Ptr, Ptr, U32 *);
extern void dbus_connection_flush(Ptr);
extern void dbus_message_unref(Ptr);

#define BUS_SYSTEM 1
#define TYPE_STRING 's'
#define TYPE_INT32 'i'
#define TYPE_ARRAY 'a'
#define TYPE_DICT_ENTRY 'e'

#define NSC_NAME "org.genivi.NodeStartupController1"
#define NSC_PATH "/org/genivi/NodeStartupController1/NodeStartupController"
#define NSC_IFACE "org.genivi.NodeStartupController1.NodeStartupController"

static Ptr g_conn;

static int send_empty_call(const char *member)
{
    Ptr msg = dbus_message_new_method_call(NSC_NAME, NSC_PATH, NSC_IFACE, member);
    if (!msg) {
        printf("NAC_LUC_SEED_FAIL member=%s reason=new_method_call\n", member);
        return 0;
    }
    if (!dbus_connection_send(g_conn, msg, 0)) {
        printf("NAC_LUC_SEED_FAIL member=%s reason=send\n", member);
        dbus_message_unref(msg);
        return 0;
    }
    dbus_connection_flush(g_conn);
    dbus_message_unref(msg);
    printf("NAC_LUC_SEED_CALL member=%s\n", member);
    usleep(300000);
    return 1;
}

/* RegisterWithLUC(a{ias}) with exactly one entry: {0: [unit]} */
static int send_register(const char *unit)
{
    Ptr msg = dbus_message_new_method_call(NSC_NAME, NSC_PATH, NSC_IFACE,
                                           "RegisterWithLUC");
    Iter it, arr, entry, strs;
    int key = 0;
    if (!msg) {
        printf("NAC_LUC_SEED_FAIL member=RegisterWithLUC reason=new_method_call\n");
        return 0;
    }
    if (!dbus_message_iter_init_append(msg, &it)) {
        dbus_message_unref(msg);
        return 0;
    }
    if (!dbus_message_iter_open_container(&it, TYPE_ARRAY, "{ias}", &arr)) {
        printf("NAC_LUC_SEED_FAIL member=RegisterWithLUC reason=open_dict\n");
        dbus_message_unref(msg);
        return 0;
    }
    dbus_message_iter_open_container(&arr, TYPE_DICT_ENTRY, 0, &entry);
    dbus_message_iter_append_basic(&entry, TYPE_INT32, &key);
    dbus_message_iter_open_container(&entry, TYPE_ARRAY, "s", &strs);
    dbus_message_iter_append_basic(&strs, TYPE_STRING, &unit);
    dbus_message_iter_close_container(&entry, &strs);
    dbus_message_iter_close_container(&arr, &entry);
    dbus_message_iter_close_container(&it, &arr);
    if (!dbus_connection_send(g_conn, msg, 0)) {
        printf("NAC_LUC_SEED_FAIL member=RegisterWithLUC reason=send\n");
        dbus_message_unref(msg);
        return 0;
    }
    dbus_connection_flush(g_conn);
    dbus_message_unref(msg);
    printf("NAC_LUC_SEED_CALL member=RegisterWithLUC unit=%s\n", unit);
    usleep(300000);
    return 1;
}

__attribute__((constructor)) static void run(void)
{
    const char *unit = getenv("NAC_LUC_SEED_UNIT");
    if (!unit || !*unit)
        unit = "luc@ovip-sys-conn-internet-app.service";
    printf("NAC_LUC_SEED_BEGIN unit=%s\n", unit);
    g_conn = dbus_bus_get(BUS_SYSTEM, 0);
    if (!g_conn) {
        printf("NAC_LUC_SEED_FAIL state=no_bus\n");
        return;
    }
    if (!send_empty_call("BeginLUCRegistration"))
        return;
    if (!send_register(unit))
        return;
    if (!send_empty_call("FinishLUCRegistration"))
        return;
    printf("NAC_LUC_SEED_DONE unit=%s\n", unit);
}
