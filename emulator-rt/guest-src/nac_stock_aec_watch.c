/* Passive stock AEC observer: Hello and AddMatch go only to the bus daemon. */
#define _GNU_SOURCE
#include <inttypes.h>
#include <signal.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <time.h>
#include <unistd.h>

/* Stable libdbus-1 ABI, as used by the guest's other clients. The stock
 * runtime has libdbus-1.so.3 but the cross-build has no libdbus headers. */
typedef struct DBusConnection DBusConnection;
typedef struct DBusMessage DBusMessage;
typedef struct {
    const char *name, *message;
    unsigned int dummy1:1, dummy2:1, dummy3:1, dummy4:1, dummy5:1;
    void *padding1;
} DBusError;
extern void dbus_error_free(DBusError *);
extern DBusConnection *dbus_bus_get_private(int, DBusError *);
extern const char *dbus_bus_get_unique_name(DBusConnection *);
extern void dbus_connection_set_exit_on_disconnect(DBusConnection *, int);
extern DBusMessage *dbus_connection_send_with_reply_and_block(DBusConnection *, DBusMessage *, int, DBusError *);
extern int dbus_connection_read_write(DBusConnection *, int);
extern DBusMessage *dbus_connection_pop_message(DBusConnection *);
extern void dbus_connection_close(DBusConnection *), dbus_connection_unref(DBusConnection *);
extern DBusMessage *dbus_message_new_method_call(const char *, const char *, const char *, const char *);
extern int dbus_message_append_args(DBusMessage *, int, ...), dbus_message_get_args(DBusMessage *, DBusError *, int, ...);
extern int dbus_message_get_type(DBusMessage *), dbus_message_has_signature(DBusMessage *, const char *);
extern int dbus_message_is_signal(DBusMessage *, const char *, const char *);
extern int dbus_message_has_path(DBusMessage *, const char *), dbus_message_has_sender(DBusMessage *, const char *);
extern const char *dbus_message_get_sender(DBusMessage *), *dbus_message_get_destination(DBusMessage *);
extern void dbus_message_unref(DBusMessage *);

#define DBUS_BUS_SYSTEM 1
#define DBUS_MESSAGE_TYPE_METHOD_RETURN 2
#define DBUS_TYPE_INVALID 0
#define DBUS_TYPE_STRING 's'
#define DBUS_TYPE_UINT64 't'
#define DAEMON "org.freedesktop.DBus"
#define SERVICE "com.ovip.afw.ApplicationExecutionControl"
#define PATH "/com/ovip/afw/ApplicationExecutionControl/ControlService"
#define IFACE "com.ovip.afw.ControlService.ControlServiceInterface"
#define MEMBER "availableUpdatesForApplication"
#define PREFIX "NAC_STOCK_AEC_WATCH_"
#define MAX_ROWS 16
#define STARTUP_SECONDS 4
#ifndef WATCH_MS
#define WATCH_MS 330000
#endif

static int64_t uptime_ms(void)
{
    struct timespec now;
    if (clock_gettime(CLOCK_MONOTONIC, &now) != 0) {
        perror(PREFIX "ERROR clock_gettime");
        exit(1);
    }
    return (int64_t)now.tv_sec * 1000 + now.tv_nsec / 1000000;
}

static void startup_timeout(int sig)
{
    (void)sig;
    static const char error[] = PREFIX "ERROR stage=startup-timeout\n";
    (void)write(STDERR_FILENO, error, sizeof(error) - 1);
    _exit(1);
}

static int subscribe(DBusConnection *bus, int64_t deadline, DBusError *error)
{
    static const char *const match = "type='signal',sender='" SERVICE "',path='" PATH
        "',interface='" IFACE "',member='" MEMBER "'";
    DBusMessage *request = dbus_message_new_method_call(DAEMON, "/org/freedesktop/DBus",
                                                       DAEMON, "AddMatch");
    if (!request) return 0;
    int remaining = deadline - uptime_ms();
    DBusMessage *reply = NULL;
    if (remaining > 0 && dbus_message_append_args(request, DBUS_TYPE_STRING, &match, DBUS_TYPE_INVALID))
        reply = dbus_connection_send_with_reply_and_block(bus, request, remaining, error);
    dbus_message_unref(request);
    if (!reply) return 0;
    int accepted = dbus_message_get_type(reply) == DBUS_MESSAGE_TYPE_METHOD_RETURN &&
        dbus_message_has_sender(reply, DAEMON) && dbus_message_has_signature(reply, "");
    dbus_message_unref(reply);
    return accepted;
}

/* systemd v204 accepts this datagram from the service's long-lived main PID.
 * A separate systemd-notify process can exit before v204 attributes its PID. */
static int notify_ready(void)
{
    const char *endpoint = getenv("NOTIFY_SOCKET");
    struct sockaddr_un address = { .sun_family = AF_UNIX };
    if (!endpoint || (*endpoint != '/' && *endpoint != '@')) return 0;
    size_t length = strlen(endpoint);
    if (length >= sizeof(address.sun_path)) return 0;
    memcpy(address.sun_path, endpoint, length + 1);
    if (*endpoint == '@') address.sun_path[0] = '\0';
    socklen_t size = offsetof(struct sockaddr_un, sun_path) + length + (*endpoint == '/');
    int fd = socket(AF_UNIX, SOCK_DGRAM | SOCK_NONBLOCK | SOCK_CLOEXEC, 0);
    if (fd < 0) return 0;
    static const char ready[] = "READY=1";
    ssize_t sent = sendto(fd, ready, sizeof(ready) - 1, MSG_NOSIGNAL,
                          (const struct sockaddr *)&address, size);
    close(fd);
    return sent == sizeof(ready) - 1;
}

static void capture(DBusConnection *bus, FILE *log, int64_t deadline)
{
    uint64_t signals = 0;
    const char *reason = "deadline";
    for (;;) {
        int64_t now = uptime_ms();
        if (now >= deadline) break;
        DBusMessage *message = dbus_connection_pop_message(bus);
        if (!message) {
            if (dbus_connection_read_write(bus, (int)(deadline - now))) continue;
            reason = "disconnect";
            break;
        }
        const char *sender = dbus_message_get_sender(message);
        uint64_t app_id;
        /* The daemon's single match rule checks ownership at delivery. A
         * directed message can arrive without a match; never count it. */
        if (sender && *sender == ':' && !dbus_message_get_destination(message) &&
            dbus_message_is_signal(message, IFACE, MEMBER) && dbus_message_has_path(message, PATH) &&
            dbus_message_has_signature(message, "t") &&
            dbus_message_get_args(message, NULL, DBUS_TYPE_UINT64, &app_id, DBUS_TYPE_INVALID)) {
            if (++signals <= MAX_ROWS)
                fprintf(log, PREFIX "SIGNAL uptime_ms=%" PRId64 " sender=%s app_id=%" PRIu64 "\n",
                        now, sender, app_id);
        }
        dbus_message_unref(message);
    }
    fprintf(log, PREFIX "END uptime_ms=%" PRId64 " signals=%" PRIu64 " overflow=%" PRIu64 " reason=%s\n",
            uptime_ms(), signals, signals > MAX_ROWS ? signals - MAX_ROWS : 0, reason);
}

int main(int argc, char **argv)
{
    if (argc > 2) return 2;
    int64_t deadline = uptime_ms() + STARTUP_SECONDS * 1000;
    struct sigaction timeout = { .sa_handler = startup_timeout };
    sigemptyset(&timeout.sa_mask);
    if (sigaction(SIGALRM, &timeout, NULL) != 0) return 1;
    alarm(STARTUP_SECONDS);

    FILE *log = argc == 2 ? fopen(argv[1], "w") : stdout;
    if (!log) {
        perror(PREFIX "ERROR stage=open-log");
        return 1;
    }
    setvbuf(log, NULL, _IOLBF, 0);
    DBusError error = {0};
    const char *stage = "connect";
    DBusConnection *bus = dbus_bus_get_private(DBUS_BUS_SYSTEM, &error);
    if (!bus) goto failed;
    dbus_connection_set_exit_on_disconnect(bus, 0);
    stage = "AddMatch";
    if (!subscribe(bus, deadline, &error)) goto failed;
    stage = "notify";
    int64_t ready = uptime_ms();
    if (ready >= deadline || !notify_ready()) goto failed;
    alarm(0);

    fprintf(log, PREFIX "READY uptime_ms=%" PRId64 " unique=%s\n",
            ready, dbus_bus_get_unique_name(bus));
    capture(bus, log, ready + WATCH_MS);
    dbus_connection_close(bus);
    dbus_connection_unref(bus);
    return fclose(log) == 0 ? 0 : 1;

failed:
    fprintf(stderr, PREFIX "ERROR stage=%s error=%s\n", stage, error.name ? error.name : "unavailable");
    dbus_error_free(&error);
    return 1;
}
