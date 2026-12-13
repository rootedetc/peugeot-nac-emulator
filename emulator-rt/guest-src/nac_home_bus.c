/* Standalone system-bus observer. Only the bus daemon gets method calls.
 * Install a pre-dispatch filter before subscribing. Never touch the FIFO. */
#include <pthread.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#ifdef NAC_GUEST
/* Old stock ARM GLib 2.30 has shared libraries but no development headers. */
typedef void GDBusConnection, GDBusMessage, GVariant, *gpointer;
typedef int gboolean;
typedef struct { unsigned domain; int code; char *message; } GError;
#define G_BUS_TYPE_SYSTEM 1
#define G_DBUS_MESSAGE_TYPE_SIGNAL 4
extern void g_thread_init(void *), g_type_init(void);
extern long long g_get_monotonic_time(void);
extern GDBusConnection *g_bus_get_sync(int, void *, GError **);
extern void g_dbus_connection_set_exit_on_close(GDBusConnection *, int);
extern int g_dbus_connection_is_closed(GDBusConnection *);
extern unsigned g_dbus_connection_add_filter(GDBusConnection *,
    GDBusMessage *(*)(GDBusConnection *, GDBusMessage *, gboolean, gpointer),
    void *, void (*)(void *));
extern GVariant *g_dbus_connection_call_sync(GDBusConnection *, const char *,
    const char *, const char *, const char *, GVariant *, const void *, int,
    int, void *, GError **);
extern int g_dbus_message_get_message_type(GDBusMessage *);
extern const char *g_dbus_message_get_sender(GDBusMessage *),
    *g_dbus_message_get_member(GDBusMessage *), *g_dbus_message_get_path(GDBusMessage *),
    *g_dbus_message_get_interface(GDBusMessage *), *g_dbus_message_get_signature(GDBusMessage *);
extern GVariant *g_dbus_message_get_body(GDBusMessage *);
extern int g_dbus_is_unique_name(const char *);
extern GVariant *g_variant_new(const char *, ...);
extern const char *g_variant_get_type_string(GVariant *);
extern size_t g_variant_get_size(GVariant *);
extern void g_variant_get(GVariant *, const char *, ...), g_variant_unref(GVariant *);
extern char *g_variant_print(GVariant *, int);
extern void g_free(void *), g_error_free(GError *);
#else
#include <gio/gio.h>
#endif

#define DAEMON "org.freedesktop.DBus"
#define DBPATH "/org/freedesktop/DBus"
#define SERVICE "org.ovip.uifwk"
#define BROKER "org.ovip.uifwk.clientbroker"
#define PATH "/Public/Broker"
#define MEMBER "sgnInputCmdReceived"
#ifndef WATCH_MS
#define WATCH_MS 180000
#endif

static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;
static char owner[256];
static unsigned changes, signals, ignored;
static int armed;
static long long deadline;
static long long now_ms(void) { return g_get_monotonic_time() / 1000; }
static int eq(const char *x, const char *y) { return x && !strcmp(x,y); }

/* GDBus invokes incoming filters in wire order, before signal dispatch.
 * A daemon owner transition supersedes an in-flight GetNameOwner snapshot. */
static GDBusMessage *observe(GDBusConnection *c, GDBusMessage *m, gboolean incoming, gpointer unused)
{
    (void)c; (void)unused;
    if (!incoming || g_dbus_message_get_message_type(m) != G_DBUS_MESSAGE_TYPE_SIGNAL)
        return m;
    const char *sender = g_dbus_message_get_sender(m);
    const char *path = g_dbus_message_get_path(m);
    const char *iface = g_dbus_message_get_interface(m);
    const char *member = g_dbus_message_get_member(m);
    const char *sig = g_dbus_message_get_signature(m);
    GVariant *body = g_dbus_message_get_body(m);
    pthread_mutex_lock(&lock);
    long long t = now_ms();
    if (t >= deadline || !body) goto done;
    if (eq(sender,DAEMON) && eq(path,DBPATH) && eq(iface,DAEMON) &&
        eq(member,"NameOwnerChanged") && eq(sig,"sss")) {
        const char *name, *old, *next;
        g_variant_get(body, "(&s&s&s)", &name, &old, &next);
        if (!eq(name,SERVICE)) goto done;
        ++changes;
        snprintf(owner, sizeof owner, "%s", g_dbus_is_unique_name(next) ? next : "");
        if (changes <= 8)
            printf("NAC_HOME_BUS_OWNER t_ms=%lld owner=%s\n", t, *owner ? owner : "none");
    } else if (eq(path,PATH) && eq(iface,BROKER) && eq(member,MEMBER)) {
        if (!armed || !*owner || !eq(sender,owner) || !eq(sig,"vvv") ||
            g_variant_get_size(body) > 2048) {
            ++ignored;
        } else if (++signals <= 16) {
            char *text = g_variant_print(body, 1);
            printf("NAC_HOME_BUS_SIGNAL t_ms=%lld sender=%s sig=vvv body=%.480s truncated=%d\n",
                   t, sender, text, strlen(text)>480);
            g_free(text);
        }
    }
done:
    pthread_mutex_unlock(&lock);
    return m;
}

static GVariant *call(GDBusConnection *c, const char *method, const char *arg)
{
    GError *error = NULL;
    GVariant *result = g_dbus_connection_call_sync(c, DAEMON, DBPATH, DAEMON,
        method, g_variant_new("(s)", arg), NULL, 0, 2000, NULL, &error);
    if (error) g_error_free(error);
    return result;
}

int main(void)
{
#ifdef NAC_GUEST
    g_thread_init(NULL);
    g_type_init();
#endif
    setvbuf(stdout, NULL, _IONBF, 0);
    deadline = now_ms() + WATCH_MS;
    GDBusConnection *c = g_bus_get_sync(G_BUS_TYPE_SYSTEM, NULL, NULL);
    if (!c) { puts("NAC_HOME_BUS_ERROR=connect"); return 1; }
    g_dbus_connection_set_exit_on_close(c, 0);
    if (!g_dbus_connection_add_filter(c, observe, NULL, NULL)) return 1;
    const char *rules[] = {
        "type='signal',sender='" DAEMON "',path='" DBPATH "',interface='" DAEMON
        "',member='NameOwnerChanged',arg0='" SERVICE "'",
        "type='signal',sender='" SERVICE "',path='" PATH "',interface='" BROKER
        "',member='" MEMBER "'"
    };
    for (unsigned i=0; i<2; ++i) {
        GVariant *reply = call(c, "AddMatch", rules[i]);
        if (!reply || !eq(g_variant_get_type_string(reply),"()")) {
            printf("NAC_HOME_BUS_ERROR=match rule=%u\n", i);
            return 1;
        }
        g_variant_unref(reply);
    }
    GVariant *reply = call(c, "GetNameOwner", SERVICE);
    pthread_mutex_lock(&lock);
    if (!changes && reply && eq(g_variant_get_type_string(reply),"(s)")) {
        const char *name;
        g_variant_get(reply, "(&s)", &name);
        if (g_dbus_is_unique_name(name)) snprintf(owner,sizeof owner,"%s",name);
    }
    if (reply) g_variant_unref(reply);
    armed = 1;
    printf("NAC_HOME_BUS_ARMED t_ms=%lld deadline_ms=%lld owner=%s\n",
           now_ms(), deadline, *owner ? owner : "unverified");
    pthread_mutex_unlock(&lock);
    while (now_ms() < deadline && !g_dbus_connection_is_closed(c)) usleep(100000);
    int closed = g_dbus_connection_is_closed(c);
    pthread_mutex_lock(&lock);
    armed = 0;
    printf("NAC_HOME_BUS_END t_ms=%lld closed=%d signals=%u ignored=%u changes=%u overflow=%u\n",
           now_ms(), closed, signals, ignored, changes,
           signals>16 ? signals-16 : 0);
    pthread_mutex_unlock(&lock);
    return 0;
}
