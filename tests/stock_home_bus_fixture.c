/* Private GDBus peer acting only as a test bus. No host system-bus access. */
#include <gio/gio.h>
#include <stdio.h>
#include <string.h>

static int matches;
static void send_msg(GDBusConnection *c, GDBusMessage *m, const char *from, GVariant *body)
{
    g_dbus_message_set_sender(m, from);
    g_dbus_message_set_body(m, body);
    g_assert(g_dbus_connection_send_message(c,m,0,NULL,NULL));
    g_object_unref(m);
}
static void signal_cmd(GDBusConnection *c, const char *from, int cmd)
{
    GDBusMessage *s = g_dbus_message_new_signal("/Public/Broker",
        "org.ovip.uifwk.clientbroker", "sgnInputCmdReceived");
    send_msg(c,s,from,g_variant_new("(vvv)",g_variant_new("(s)","HMIInternalApplication"),
        g_variant_new("(iii)",cmd,0,178),g_variant_new("(y)",1)));
}
static void replace(GDBusConnection *c, const char *from)
{
    send_msg(c,g_dbus_message_new_signal("/org/freedesktop/DBus","org.freedesktop.DBus",
        "NameOwnerChanged"),from,g_variant_new("(sss)","org.ovip.uifwk",":1.7",":1.8"));
}
static gboolean burst(gpointer data)
{
    GDBusConnection *c=data;
    signal_cmd(c,":1.8",111);
    replace(c,":1.6");
    signal_cmd(c,":1.7",32);
    replace(c,"org.freedesktop.DBus");
    signal_cmd(c,":1.7",222);
    signal_cmd(c,":1.8",33);
    for (int i=0;i<20;i++) signal_cmd(c,":1.8",44);
    return FALSE;
}
static GDBusMessage *respond(GDBusConnection *c, GDBusMessage *m, gboolean incoming, gpointer user)
{
    (void)user;
    if (!incoming || g_dbus_message_get_message_type(m)!=G_DBUS_MESSAGE_TYPE_METHOD_CALL) return m;
    const char *method=g_dbus_message_get_member(m);
    const char *daemon="org.freedesktop.DBus";
    g_assert_cmpstr(g_dbus_message_get_destination(m),==,daemon);
    GDBusMessage *reply=g_dbus_message_new_method_reply(m);
    if (!strcmp(method,"Hello")) send_msg(c,reply,daemon,g_variant_new("(s)",":1.9"));
    else if (!strcmp(method,"AddMatch")) {
        const char *rule;
        g_variant_get(g_dbus_message_get_body(m),"(&s)",&rule);
        g_assert(strstr(rule,matches ? "member='sgnInputCmdReceived'" : "member='NameOwnerChanged'"));
        g_assert(strstr(rule,matches ? "sender='org.ovip.uifwk'" : "arg0='org.ovip.uifwk'"));
        ++matches;
        send_msg(c,reply,daemon,g_variant_new("()"));
    } else {
        g_assert_cmpstr(method,==,"GetNameOwner");
        g_assert_cmpint(matches,==,2);
        if (g_getenv("FIXTURE_NO_OWNER")) {
            g_object_unref(reply);
            reply=g_dbus_message_new_method_error_literal(m,
                "org.freedesktop.DBus.Error.NameHasNoOwner","no owner");
            send_msg(c,reply,daemon,g_variant_new("(s)","no owner"));
        } else send_msg(c,reply,daemon,g_variant_new("(s)",":1.7"));
        g_timeout_add(100,burst,c);
    }
    g_object_unref(m);
    return NULL;
}
static gboolean attach(GDBusServer *server,GDBusConnection *c,gpointer user)
{
    (void)server; (void)user;
    g_object_ref(c);
    g_dbus_connection_add_filter(c,respond,NULL,NULL);
    return TRUE;
}
int main(int argc, char **argv)
{
    g_assert_cmpint(argc,==,2);
    char *guid=g_dbus_generate_guid();
    GDBusServer *s=g_dbus_server_new_sync(argv[1],0,guid,NULL,NULL,NULL);
    g_assert(s);
    g_signal_connect(s,"new-connection",G_CALLBACK(attach),NULL);
    g_dbus_server_start(s);
    puts(g_dbus_server_get_client_address(s));
    fflush(stdout);
    g_main_loop_run(g_main_loop_new(NULL,FALSE));
}
