/* Private-bus publisher used only by test_stock_aec_watch.py. */
#include <gio/gio.h>

#define SERVICE "com.ovip.afw.ApplicationExecutionControl"
#define PATH "/com/ovip/afw/ApplicationExecutionControl/ControlService"
#define IFACE "com.ovip.afw.ControlService.ControlServiceInterface"
#define MEMBER "availableUpdatesForApplication"

static GDBusConnection *connect_bus(const char *address)
{
    GError *error = NULL;
    GDBusConnection *bus = g_dbus_connection_new_for_address_sync(address,
        G_DBUS_CONNECTION_FLAGS_AUTHENTICATION_CLIENT |
        G_DBUS_CONNECTION_FLAGS_MESSAGE_BUS_CONNECTION, NULL, NULL, &error);
    if (!bus) g_error("connect: %s", error->message);
    return bus;
}

static void emit(GDBusConnection *bus, const char *destination, const char *path,
                 const char *iface, const char *member, GVariant *body)
{
    GError *error = NULL;
    if (!g_dbus_connection_emit_signal(bus, destination, path, iface, member, body, &error) ||
        !g_dbus_connection_flush_sync(bus, NULL, &error))
        g_error("emit: %s", error->message);
}

int main(int argc, char **argv)
{
    if (argc != 3) return 2;
    GDBusConnection *owner = connect_bus(argv[1]);
    GDBusConnection *other = connect_bus(argv[1]);
    GError *error = NULL;
    GVariant *reply = g_dbus_connection_call_sync(owner, "org.freedesktop.DBus",
        "/org/freedesktop/DBus", "org.freedesktop.DBus", "RequestName",
        g_variant_new("(su)", SERVICE, 0u), G_VARIANT_TYPE("(u)"),
        G_DBUS_CALL_FLAGS_NONE, 1000, NULL, &error);
    if (!reply) g_error("RequestName: %s", error->message);
    guint result;
    g_variant_get(reply, "(u)", &result);
    g_variant_unref(reply);
    if (result != 1) g_error("fixture did not become the owner");

    emit(other, NULL, PATH, IFACE, MEMBER, g_variant_new("(t)", (guint64)1));
    emit(owner, NULL, "/wrong", IFACE, MEMBER, g_variant_new("(t)", (guint64)2));
    emit(owner, NULL, PATH, "test.Wrong", MEMBER, g_variant_new("(t)", (guint64)3));
    emit(owner, NULL, PATH, IFACE, "wrongMember", g_variant_new("(t)", (guint64)4));
    emit(owner, argv[2], PATH, IFACE, MEMBER, g_variant_new("(t)", (guint64)5));
    emit(owner, NULL, PATH, IFACE, MEMBER, g_variant_new("(u)", 6u));
    for (guint64 id = 100; id < 120; ++id)
        emit(owner, NULL, PATH, IFACE, MEMBER, g_variant_new("(t)", id));
    g_object_unref(other);
    g_object_unref(owner);
    return 0;
}
