/* test_phone_mock.c - host recorder test for nac_phone_mock.c.
 *
 * Compiles the same translation unit as the ARM guest build with
 * NAC_PHONE_MOCK_HOST_TEST, replacing libdbus-1 with tests/phone_mock_hostdbus.h
 * and asserting the shipped PhonePlugin_BT contract replies:
 *   Plugin.GetActivation/GetDeviceConnection/GetPhoneName/GetSupportedServices,
 *   Phone.GetBattery/GetSignalStrength/GetSubscriber, BasicCall.GetCalls,
 *   Properties.GetAll -> a{sv}, SetActivation(b)->(ii) + signals, unknown
 *   member -> org.freedesktop.DBus.Error.UnknownMethod, Introspect XML.
 * It never talks to a bus and never boots QEMU.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef void *pointer;
typedef unsigned int u32;
typedef unsigned int uint32_t;
typedef unsigned short uint16_t;

#define NAC_PHONE_MOCK_HOST_TEST 1

struct host_env_pair { const char *k; const char *v; };
static struct host_env_pair g_env[16];
static int g_env_n;

static char *host_env_get(const char *k) {
    int i;
    for (i = 0; i < g_env_n; i++)
        if (!strcmp(g_env[i].k, k)) return (char *)g_env[i].v;
    return NULL;
}

static void env_clear(void) { g_env_n = 0; }

static int g_fail;
static int g_checks;
#define CHECK(cond, ...) do { \
    g_checks++; \
    if (!(cond)) { \
        printf("FAIL %s:%d: ", __FILE__, __LINE__); \
        printf(__VA_ARGS__); \
        printf("\n"); \
        g_fail++; \
    } \
} while (0)

#include "../emulator-rt/guest-src/nac_phone_mock.c"

static void call(const char *iface, const char *member) {
    pointer msg = HOST_REQUEST_HANDLE;
    host_rec_clear();
    host_request_clear();
    host_shim_set_call(iface, member, PHONE_PATH);
    handle_call((pointer)1, msg);
    dbus_message_unref(msg);
}

static void call_bool(const char *iface, const char *member, int value) {
    pointer msg = HOST_REQUEST_HANDLE;
    host_rec_clear();
    host_request_bool(value);
    host_shim_set_call(iface, member, PHONE_PATH);
    handle_call((pointer)1, msg);
    dbus_message_unref(msg);
}

static void sig_of(const host_msg *m, char *out, size_t n) {
    host_msg_signature(m, out, n);
}

int main(void) {
    char s[256];
    unsigned long nums[16];
    char strings[16][96];
    int n, ns;

    env_clear();
    g_paired = 1;
    g_connection = 3;
    g_target_connection = 3;
    g_promoted = 1;
    g_name = "Fixture Phone";
    g_operator = "Fixture Mobile";
    g_battery_level = 3;
    g_signal_strength = 4;
    g_phone_type = 1;

    /* Plugin getters */
    call(IFACE_PLUGIN, "GetActivation");
    sig_of(host_sent(0), s, sizeof(s));
    CHECK(host_sent(0)->kind == 0 && !strcmp(s, "b"), "GetActivation sig=%s", s);
    n = host_msg_nums(host_sent(0), nums, 16);
    CHECK(n == 1 && nums[0] == 1, "GetActivation value=%lu", n ? nums[0] : 0ul);

    call(IFACE_PLUGIN, "GetDeviceConnection");
    sig_of(host_sent(0), s, sizeof(s));
    n = host_msg_nums(host_sent(0), nums, 16);
    CHECK(!strcmp(s, "i") && n == 1 && nums[0] == 3, "GetDeviceConnection %s %lu", s, n ? nums[0] : 0ul);

    /* Connect handshake: GetAll must not promote; the first
     * GetDeviceConnection answers 0, then the mock emits the 0→3 edge so
     * TelephonyService maps plugin 3 to parent 2 and fetches GetPhoneName.
     * A second getter returns 3 and does not re-announce. */
    g_paired = 1;
    g_connection = 0;
    g_target_connection = 3;
    g_promoted = 0;
    call("org.freedesktop.DBus.Properties", "GetAll");
    CHECK(g_promoted == 0 && g_connection == 0,
          "GetAll promoted early promoted=%d connection=%d",
          g_promoted, g_connection);
    call(IFACE_PLUGIN, "GetDeviceConnection");
    n = host_msg_nums(host_sent(0), nums, 16);
    CHECK(n == 1 && nums[0] == 0, "pre-promote GetDeviceConnection=%lu",
          n ? nums[0] : 0ul);
    CHECK(g_promoted == 1 && g_connection == 3,
          "GetDeviceConnection promote promoted=%d connection=%d",
          g_promoted, g_connection);
    CHECK(host_sent_count() >= 3, "promote sent %d msgs", host_sent_count());
    {
        int i, saw_edge = 0;
        for (i = 1; i < host_sent_count(); i++) {
            if (host_sent(i)->kind == 1
                && !strcmp(host_sent(i)->name, "DeviceConnectionChanged")) {
                n = host_msg_nums(host_sent(i), nums, 16);
                CHECK(n == 1 && nums[0] == 3, "connect edge value=%lu",
                      n ? nums[0] : 0ul);
                saw_edge = 1;
            }
        }
        CHECK(saw_edge, "missing DeviceConnectionChanged(3) after getter");
    }
    call(IFACE_PLUGIN, "GetDeviceConnection");
    n = host_msg_nums(host_sent(0), nums, 16);
    CHECK(n == 1 && nums[0] == 3, "post-promote GetDeviceConnection=%lu",
          n ? nums[0] : 0ul);
    CHECK(host_sent_count() == 1, "steady getter re-announced n=%d",
          host_sent_count());
    g_connection = 3;
    g_promoted = 1;

    call(IFACE_PLUGIN, "GetPhoneName");
    sig_of(host_sent(0), s, sizeof(s));
    ns = host_msg_strings(host_sent(0), strings, 16);
    CHECK(!strcmp(s, "s") && ns == 1 && !strcmp(strings[0], "Fixture Phone"),
          "GetPhoneName %s %s", s, ns ? strings[0] : "");

    call(IFACE_PLUGIN, "GetPhoneType");
    sig_of(host_sent(0), s, sizeof(s));
    n = host_msg_nums(host_sent(0), nums, 16);
    CHECK(!strcmp(s, "i") && n == 1 && nums[0] == 1, "GetPhoneType %s %lu", s, n ? nums[0] : 0ul);

    call(IFACE_PLUGIN, "GetSupportedServices");
    sig_of(host_sent(0), s, sizeof(s));
    n = host_msg_nums(host_sent(0), nums, 16);
    CHECK(!strcmp(s, "u") && n == 1 && nums[0] == 1, "GetSupportedServices %s %lu", s, n ? nums[0] : 0ul);

    /* Phone getters */
    call(IFACE_PHONE, "GetBattery");
    sig_of(host_sent(0), s, sizeof(s));
    n = host_msg_nums(host_sent(0), nums, 16);
    CHECK(!strcmp(s, "i") && n == 1 && nums[0] == 3, "GetBattery %s %lu", s, n ? nums[0] : 0ul);

    call(IFACE_PHONE, "GetSignalStrength");
    n = host_msg_nums(host_sent(0), nums, 16);
    CHECK(n == 1 && nums[0] == 4, "GetSignalStrength %lu", n ? nums[0] : 0ul);

    call(IFACE_PHONE, "GetCountryCode");
    sig_of(host_sent(0), s, sizeof(s));
    n = host_msg_nums(host_sent(0), nums, 16);
    CHECK(!strcmp(s, "q") && n == 1 && nums[0] == 0, "GetCountryCode %s %lu",
          s, n ? nums[0] : 0ul);

    g_battery_level = 5;
    g_signal_strength = 2;
    call(IFACE_PHONE, "GetBattery");
    n = host_msg_nums(host_sent(0), nums, 16);
    CHECK(n == 1 && nums[0] == 5, "GetBattery knob %lu", n ? nums[0] : 0ul);
    call(IFACE_PHONE, "GetSignalStrength");
    n = host_msg_nums(host_sent(0), nums, 16);
    CHECK(n == 1 && nums[0] == 2, "GetSignalStrength knob %lu", n ? nums[0] : 0ul);
    g_battery_level = 3;
    g_signal_strength = 4;

    call(IFACE_PHONE, "GetSubscriber");
    sig_of(host_sent(0), s, sizeof(s));
    ns = host_msg_strings(host_sent(0), strings, 16);
    n = host_msg_nums(host_sent(0), nums, 16);
    CHECK(!strcmp(s, "(is)") && ns == 1 && !strcmp(strings[0], "Fixture Phone") &&
          n == 1 && nums[0] == 0, "GetSubscriber %s %s", s, ns ? strings[0] : "");

    call(IFACE_PHONE, "GetOperatorName");
    ns = host_msg_strings(host_sent(0), strings, 16);
    CHECK(ns == 1 && !strcmp(strings[0], "Fixture Mobile"), "GetOperatorName");

    /* BasicCall.GetCalls -> q + a(qiii(si)b) */
    call(IFACE_BASICCALL, "GetCalls");
    sig_of(host_sent(0), s, sizeof(s));
    CHECK(!strcmp(s, "qa(qiii(si)b)"), "GetCalls sig=%s", s);

    /* Properties.GetAll is empty a{sv} (shipped interfaces have no properties) */
    call("org.freedesktop.DBus.Properties", "GetAll");
    sig_of(host_sent(0), s, sizeof(s));
    CHECK(host_sent(0)->kind == 0 && !strcmp(s, "a{sv}"),
          "GetAll sig=%s kind=%d", s, host_sent(0)->kind);

    /* SetActivation(b) -> (ii) and emits ActivationChanged/DeviceConnectionChanged */
    call_bool(IFACE_PLUGIN, "SetActivation", 0);
    CHECK(g_paired == 0, "SetActivation(false) left g_paired=%d", g_paired);
    sig_of(host_sent(0), s, sizeof(s));
    CHECK(host_sent(0)->kind == 0 && !strcmp(s, "(ii)"),
          "SetActivation reply sig=%s", s);
    CHECK(host_sent_count() >= 3, "SetActivation sent %d msgs", host_sent_count());
    if (host_sent_count() >= 3) {
        CHECK(host_sent(1)->kind == 1 && !strcmp(host_sent(1)->name, "ActivationChanged"),
              "signal1 %d %s", host_sent(1)->kind, host_sent(1)->name);
        CHECK(host_sent(2)->kind == 1 && !strcmp(host_sent(2)->name, "DeviceConnectionChanged"),
              "signal2 %d %s", host_sent(2)->kind, host_sent(2)->name);
    }
    call_bool(IFACE_PLUGIN, "SetActivation", 1);
    CHECK(g_paired == 1, "SetActivation(true) left g_paired=%d", g_paired);

    /* No-phone mode responses. The shipped BT plugin returns 0xff from
     * GetDeviceConnection while inactive (PhonePluginBtWrapper 0x2f054). */
    g_paired = 0;
    g_connection = 0;
    g_promoted = 0;
    call(IFACE_PLUGIN, "GetActivation");
    n = host_msg_nums(host_sent(0), nums, 16);
    CHECK(n == 1 && nums[0] == 0, "no-phone GetActivation=%lu", n ? nums[0] : 0ul);
    call(IFACE_PLUGIN, "GetDeviceConnection");
    n = host_msg_nums(host_sent(0), nums, 16);
    CHECK(n == 1 && nums[0] == 255, "no-phone GetDeviceConnection=%lu", n ? nums[0] : 0ul);
    call(IFACE_PLUGIN, "GetPhoneType");
    n = host_msg_nums(host_sent(0), nums, 16);
    CHECK(n == 1 && nums[0] == 1, "no-phone GetPhoneType still 1, got %lu",
          n ? nums[0] : 0ul);
    g_paired = 1;
    g_connection = 3;
    g_promoted = 1;

    /* Unknown member is a real D-Bus error */
    call(IFACE_PLUGIN, "NotAMember");
    CHECK(host_sent(0)->kind == 2 && strstr(host_sent(0)->name, "UnknownMethod"),
          "unknown kind=%d name=%s", host_sent(0)->kind, host_sent(0)->name);

    /* Introspection lists every declared interface */
    call(IFACE_PLUGIN, "Introspect");
    sig_of(host_sent(0), s, sizeof(s));
    ns = host_msg_strings(host_sent(0), strings, 16);
    CHECK(!strcmp(s, "s") && ns == 1, "Introspect reply %s", s);
    if (ns == 1) {
        /* The host recorder stores strings up to 96 bytes; the XML leading
         * interface is enough here, and the source contract test pins the
         * remaining interfaces. */
        CHECK(strstr(strings[0], IFACE_PLUGIN) != NULL, "Introspect lacks Plugin");
    }

    CHECK(!host_arena_overflowed(), "recorder arena overflowed");
    if (g_fail) {
        printf("phone_mock: %d of %d checks FAILED\n", g_fail, g_checks);
        return 1;
    }
    printf("phone_mock: %d checks passed (host recorder; runtime UNVERIFIED)\n",
           g_checks);
    return 0;
}
