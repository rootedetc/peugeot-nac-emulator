/* nac_wifi_mock.c - minimal com.contiautomotive.WIFI.MgrService owner.
 *
 * InternetApplication's CWifi/CWifiAppLogicMain calls
 * QDBusConnectionInterface::isServiceRegistered("com.contiautomotive.WIFI.MgrService")
 * before it creates its HMI objects. The shipped wifimgr needs the CSR/unifi1
 * hardware and exits/never owns the name in QEMU, so InternetApplication logs
 * "Error creating CWifiAppLogicMain, returned NULL" and never registers a
 * screen in shm.screens.uifwk.ovip.
 *
 * This helper owns the exact service name and object path used by the app,
 * answers every method call with an empty method_return (the app treats the
 * data as unavailable), and leaves the interface valid. It is a service/data
 * stand-in only; every pixel still comes from the shipped InternetApplication.
 *
 * Build like libNacDbusCall/libNacProfileMock:
 *   -nostdlib -fPIC .so linked against the guest libdbus-1.so.3 + libc,
 *   preloaded into a sacrificial busybox sleep.
 *
 * Markers: NAC_MOCK_WIFI_NAME_OWNED, NAC_MOCK_WIFI_NAME_BUSY,
 *          NAC_MOCK_WIFI_CALL member=...
 */
extern int fprintf(void *, const char *, ...);
extern void _exit(int);
typedef void *pointer;
typedef struct _IO_FILE FILE;
extern FILE *stderr;

extern pointer dbus_bus_get(int, void *);
extern int dbus_bus_request_name(pointer, const char *, unsigned int, void *);
extern void dbus_error_init(void *);
extern int dbus_error_is_set(const void *);
extern void dbus_error_free(void *);
extern int dbus_connection_read_write(pointer, int);
extern pointer dbus_connection_pop_message(pointer);
extern void dbus_connection_set_exit_on_disconnect(pointer, int);
extern int dbus_connection_send(pointer, pointer, unsigned int *);
extern void dbus_connection_flush(pointer);
extern pointer dbus_message_new_method_return(pointer);
extern int dbus_message_get_type(pointer);
extern const char *dbus_message_get_member(pointer);
extern void dbus_message_unref(pointer);

#define DBUS_BUS_SYSTEM 1
#define DBUS_MESSAGE_TYPE_METHOD_CALL 1
#define DBUS_REQUEST_NAME_REPLY_PRIMARY_OWNER 1

#define WIFI_NAME "com.contiautomotive.WIFI.MgrService"
#define WIFI_PATH "/WifiManager"
#define WIFI_IFACE "com.contiautomotive.WIFIManager"

typedef union { void *align[32]; unsigned char raw[256]; } nac_slot;

static int cstreq(const char *a, const char *b) {
    if (!a || !b) return 0;
    while (*a && *a == *b) { a++; b++; }
    return *a == *b;
}

static void handle_call(pointer conn, pointer msg) {
    const char *member = dbus_message_get_member(msg);
    pointer ret;
    if (member && cstreq(member, "Introspect")) {
        /* Empty method_return is enough for the app's service-availability
         * check; avoiding an XML string keeps this helper tiny. */
    }
    if (member) {
        fprintf(stderr, "NAC_MOCK_WIFI_CALL member=%s\n", member);
    }
    ret = dbus_message_new_method_return(msg);
    if (ret) {
        dbus_connection_send(conn, ret, 0);
        dbus_connection_flush(conn);
        dbus_message_unref(ret);
    }
}

__attribute__((constructor)) static void nac_wifi_mock_main(void) {
    nac_slot err;
    pointer conn;
    int rc;
    (void)WIFI_PATH;
    (void)WIFI_IFACE;
    dbus_error_init(&err);
    conn = dbus_bus_get(DBUS_BUS_SYSTEM, &err);
    if (!conn) {
        fprintf(stderr, "NAC_MOCK_WIFI_NO_BUS\n");
        return;
    }
    dbus_connection_set_exit_on_disconnect(conn, 0);
    rc = dbus_bus_request_name(conn, WIFI_NAME, 0, &err);
    if (rc != DBUS_REQUEST_NAME_REPLY_PRIMARY_OWNER) {
        fprintf(stderr, "NAC_MOCK_WIFI_NAME_BUSY rc=%d\n", rc);
        if (dbus_error_is_set(&err)) dbus_error_free(&err);
        return;
    }
    fprintf(stderr, "NAC_MOCK_WIFI_NAME_OWNED name=%s\n", WIFI_NAME);
    for (;;) {
        pointer msg;
        dbus_connection_read_write(conn, 100);
        while ((msg = dbus_connection_pop_message(conn)) != 0) {
            if (dbus_message_get_type(msg) == DBUS_MESSAGE_TYPE_METHOD_CALL)
                handle_call(conn, msg);
            dbus_message_unref(msg);
        }
    }
}
