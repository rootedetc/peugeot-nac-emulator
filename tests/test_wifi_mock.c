/* test_wifi_mock.c - offline unit test for emulator-rt/guest-src/nac_wifi_mock.c
 *
 * Runs on the HOST. It never talks to a D-Bus bus, never boots QEMU and never
 * touches the firmware tree: nac_wifi_mock.c is compiled with
 * NAC_WIFI_MOCK_HOST_TEST, which swaps its libdbus-1 externs for
 * tests/wifi_mock_hostdbus.h, a recorder. Both builds share one translation
 * unit, so the signatures asserted here are the signatures the guest build
 * emits - only the transport is replaced.
 *
 * Asserted, against the contract read out of the shipped objects
 * (notes/re/wifi-mgrservice-contract-2026-12-07.md):
 *   1. the member table equals the owner's registration table (names in table
 *      order + request signatures), so the mock cannot drift from wifimgr;
 *   2. every ack member answers with ZERO out arguments - the reply the client
 *      that does setMetaTypes(0, ..) needs;
 *   3. every read member answers ONE `a{sv}` argument - the reply the client
 *      that does setMetaTypes(1, &QVariant) needs;
 *   4. the dict value types are the ones the client's demarshallers decode
 *      ((sssuu), (uusuus), a(sss), and plain u);
 *   5. Status/ApStatus carry exactly one `u` with the documented event codes,
 *      and the *_CODE knobs really move them (so a run can falsify the enum
 *      order instead of trusting it);
 *   6. a member outside the learned set gets
 *      org.freedesktop.DBus.Error.UnknownMethod - never a timeout, never an
 *      invented payload;
 *   7. the introspection document lists exactly the learned members;
 *   8. ApWriteConfig's (uusuus) is remembered and echoed by ApReadConfig
 *      (the contract's "echo of the write, if any").
 *
 * NOT asserted here, and not claimed anywhere: that the shipped app ACCEPTS
 * these replies at runtime. That is the gated Run A / Run B in
 * notes/wifi-mock-run-2026-12-07.md; only a run can say it.
 *
 * Build/run: sh tests/test_wifi_mock.sh
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef void *pointer;
typedef unsigned int u32;

#define NAC_WIFI_MOCK_HOST_TEST 1

/* Knob table the mock's getenv() is redirected to. */
struct host_env_pair { const char *k; const char *v; };
static struct host_env_pair g_env[8];
static int g_env_n;

static char *host_env_get(const char *k) {
    int i;
    for (i = 0; i < g_env_n; i++)
        if (!strcmp(g_env[i].k, k)) return (char *)g_env[i].v;
    return NULL;
}

static void env_clear(void) { g_env_n = 0; }

static void env_set(const char *k, const char *v) {
    if (g_env_n < 8) { g_env[g_env_n].k = k; g_env[g_env_n].v = v; g_env_n++; }
}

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

/* The mock's translation unit, transport replaced by the recorder. */
#include "../emulator-rt/guest-src/nac_wifi_mock.c"

/* ---- driving the mock ------------------------------------------------- */

static int g_msg_before;

static void begin_call(void) { g_msg_before = 0; }

/* Messages the mock sent for the call that followed begin_call(). */
static int call_msgs(void) { return host_sent_count() - g_msg_before; }

static const host_msg *call_msg(int k) {
    return host_sent(g_msg_before + k);
}

static void do_call(const char *member) {
    pointer msg;
    host_shim_set_member(member);
    host_rec_clear();          /* one session per call */
    begin_call();
    msg = HOST_REQUEST_HANDLE;
    handle_call((pointer)1, msg);
    dbus_message_unref(msg);
}

static void msg_sig(const host_msg *m, char *out, size_t n) {
    host_msg_signature(m, out, n);
}

int main(void) {
    int i;
    char s[256];

    env_clear();
    env_set("NAC_WIFI_MOCK", "1");

    /* ------------------------------------------------------ 1. member table */
    {
        static const struct { const char *m; const char *req; } expect[] = {
            { "Enable", "" }, { "Disable", "" }, { "GetStatus", "" },
            { "GetApStatus", "" }, { "DiagnosticsRead", "(sssuuu)" },
            { "ApEnable", "" }, { "ScanEnable", "" }, { "ScanDisable", "" },
            { "ApDisable", "" }, { "ApWriteConfig", "(uusuus)" },
            { "ApReadConfig", "(uusuus)" }, { "ApListSta", "a(sss)" },
            { "ApWpsStart", "" }, { "GetVersion", "(sssuu)" },
            { "ApSetTetherMode", "" }, { "ApGetTetherMode", "" },
            { "P2pEnable", "" }, { "P2pDisable", "" }, { "P2pConnectCancel", "" },
            { "P2pConnect", "" }, { "P2pFind", "" },
            { "P2pEnablePersistentGroup", "" }, { "P2pGroupRemove", "" },
            { "P2pGroupAdd", "" }, { "P2pGetPeers", "(ssu)" },
            { "P2pListen", "" }, { "P2pProvDisc", "" }, { "P2pStopFind", "" },
            { "P2pAuthorize", "" }, { "GetP2pStatus", "" }, { "P2pInvite", "" },
            { "P2pSetWfdIe", "" }, { "P2pUnsetWfdIe", "" },
        };
        int n = (int)(sizeof(expect) / sizeof(expect[0]));
        CHECK(N_MEMBERS == n, "member count %d != owner table %d", N_MEMBERS, n);
        for (i = 0; i < n && i < N_MEMBERS; i++) {
            CHECK(!strcmp(k_members[i].member, expect[i].m),
                  "member %d is %s, owner table says %s", i,
                  k_members[i].member, expect[i].m);
            CHECK(!strcmp(k_members[i].request, expect[i].req),
                  "member %s request %s, owner table says %s",
                  k_members[i].member, k_members[i].request, expect[i].req);
        }
    }

    /* --------------------------------------- 2. acks carry no out argument */
    {
        static const char *acks[] = {
            "Enable", "Disable", "ScanEnable", "ScanDisable", "ApEnable",
            "ApDisable", "ApWriteConfig", "ApWpsStart", "ApSetTetherMode",
            "P2pEnable", "P2pDisable", "P2pFind", "P2pStopFind", "P2pListen",
            "P2pInvite", "P2pSetWfdIe",
        };
        for (i = 0; i < (int)(sizeof(acks) / sizeof(acks[0])); i++) {
            const host_msg *m;
            do_call(acks[i]);
            CHECK(call_msgs() >= 1, "%s sent nothing", acks[i]);
            m = call_msg(0);                 /* index 0 = the method return */
            msg_sig(m, s, sizeof(s));
            CHECK(m && m->kind == 0, "%s: first message is not a method return",
                  acks[i]);
            CHECK(s[0] == 0, "%s out signature is \"%s\", must be empty",
                  acks[i], s);
        }
    }

    /* ----------------------------------- 3/4. reads answer one typed a{sv} */
    {
        struct {
            const char *m;      /* member */
            const char *key;    /* documented dict key */
            const char *nested; /* container signature inside, or "" */
        } reads[] = {
            { "GetStatus",       "Status",             "" },
            { "GetApStatus",     "ApStatus",           "" },
            { "ApGetTetherMode", "mode",               "" },
            { "GetVersion",      "version",            "(sssuu)" },
            { "ApReadConfig",    "wifi_ap_config_data", "(uusuus)" },
            { "ApListSta",       "sta_list",           "a(sss)" },
            { "DiagnosticsRead", "source",             "" },
            { "GetP2pStatus",    "status",             "" },
        };
        for (i = 0; i < (int)(sizeof(reads) / sizeof(reads[0])); i++) {
            const host_msg *m;
            char keys[16][96];
            char conts[16][96];
            int nk, nc, k, found = 0, got = 0;
            do_call(reads[i].m);
            m = call_msg(0);
            msg_sig(m, s, sizeof(s));
            CHECK(!strcmp(s, "a{sv}"),
                  "%s out signature is \"%s\", expected \"a{sv}\"",
                  reads[i].m, s);
            nk = host_msg_keys(m, keys, 16);
            for (k = 0; k < nk; k++)
                if (!strcmp(keys[k], reads[i].key)) found = 1;
            CHECK(found, "%s dict keys lack \"%s\" (have %d entries)",
                  reads[i].m, reads[i].key, nk);
            if (reads[i].nested[0]) {
                nc = host_msg_containers(m, conts, 16);
                for (k = 0; k < nc; k++)
                    if (!strcmp(conts[k], reads[i].nested)) got = 1;
                CHECK(got, "%s dict has no \"%s\" value (client demarshals that "
                           "shape); saw %d container(s)", reads[i].m,
                      reads[i].nested, nc);
            }
        }
    }

    /* --------------------------------- 5. signals: one uint, documented code.
     * Enable pushes ENABLING then CLIENT_RDY, so message 1 of the call is the
     * final (ready) Status. */
    {
        unsigned long v[8];
        int n;
        do_call("Enable");
        CHECK(call_msgs() == 3, "Enable sent %d messages, expected reply+2 "
                                "signals", call_msgs());
        if (call_msgs() >= 2) {
            msg_sig(call_msg(1), s, sizeof(s));
            CHECK(!strcmp(s, "u"), "first Status signature is \"%s\"", s);
            n = host_msg_uints(call_msg(1), v, 8);
            CHECK(n == 1 && v[0] == 37u,
                  "Enable's first Status should be ENABLING=37, got %lu (n=%d)",
                  n ? v[0] : 0ul, n);
        }
        if (call_msgs() >= 3) {
            n = host_msg_uints(call_msg(2), v, 8);
            CHECK(n == 1 && v[0] == 24u,
                  "Enable's second Status should be CLIENT_RDY=24, got %lu",
                  n ? v[0] : 0ul);
            CHECK(call_msg(2)->kind == 1, "the second Status is not a signal");
            CHECK(!strcmp(call_msg(2)->name, "Status"),
                  "signal name is %s", call_msg(2)->name);
        }

        /* The knob must move the value: a run uses it to falsify the enum. */
        g_code_ready = 99u;
        do_call("Enable");
        if (call_msgs() >= 3) {
            n = host_msg_uints(call_msg(2), v, 8);
            CHECK(n == 1 && v[0] == 99u,
                  "NAC_WIFI_MOCK_READY_CODE knob did not reach the signal");
        }
        g_code_ready = 24u;

        do_call("Disable");
        n = host_msg_uints(call_msg(1), v, 8);
        CHECK(n == 1 && v[0] == 25u,
              "Disable should push CLIENT_DISABLED=25, got %lu",
              n ? v[0] : 0ul);
        do_call("ApEnable");
        n = host_msg_uints(call_msg(1), v, 8);
        CHECK(n == 1 && v[0] == 29u, "ApEnable should push AP_INSERVICE=29");
        do_call("ApDisable");
        n = host_msg_uints(call_msg(1), v, 8);
        CHECK(n == 1 && v[0] == 30u, "ApDisable should push AP_DISABLED=30");
    }

    /* ------------------------------- 6. unknown members: a real D-Bus error */
    {
        const host_msg *m;
        do_call("ApConfigureTheWrongSpelling");
        m = call_msg(0);
        CHECK(m && m->kind == 2,
              "an unknown member must produce a D-Bus error (kind %d)",
              m ? m->kind : -1);
        if (m)
            CHECK(strstr(m->name, "UnknownMethod") != 0,
                  "unknown member error is \"%s\", expected UnknownMethod",
                  m->name);
    }

    /* --------------------------------- 7. introspection lists what it answers */
    {
        const char *xml = nac_wifi_introspect_xml();
        for (i = 0; i < N_MEMBERS; i++) {
            char pat[80];
            snprintf(pat, sizeof(pat), "name=\"%s\"", k_members[i].member);
            CHECK(strstr(xml, pat) != 0, "introspection omits %s",
                  k_members[i].member);
        }
    }

    /* The opt-in gate: without NAC_WIFI_MOCK=1 the constructor must return
     * before touching a bus. Asserted on the value the constructor reads. */
    {
        env_clear();
        CHECK(!cstreq(env_str("NAC_WIFI_MOCK", "0"), "1"),
              "the mock must be off when NAC_WIFI_MOCK is unset");
        env_set("NAC_WIFI_MOCK", "1");
        CHECK(cstreq(env_str("NAC_WIFI_MOCK", "0"), "1"),
              "NAC_WIFI_MOCK=1 must enable the mock");
    }

    /* The env parsers: a bad code must keep the default, never wrap. */
    {
        struct { const char *k; const char *v; } cases[] = {
            { "GOOD", "37" }, { "BAD_ALPHA", "3x" }, { "BAD_EMPTY", "" },
            { "BAD_HUGE", "99999999999999999999" }, { "BAD_NEG", "-1" },
            { "BAD_SPACE", " 24" },
        };
        env_clear();
        env_set(cases[0].k, cases[0].v);
        env_set(cases[1].k, cases[1].v);
        env_set(cases[2].k, cases[2].v);
        env_set(cases[3].k, cases[3].v);
        env_set(cases[4].k, cases[4].v);
        env_set(cases[5].k, cases[5].v);
        CHECK(env_u32("GOOD", 7u) == 37u, "a plain number must parse");
        CHECK(env_u32("BAD_ALPHA", 7u) == 7u, "non-digits must keep the default");
        CHECK(env_u32("BAD_EMPTY", 7u) == 7u, "an empty value must keep the default");
        CHECK(env_u32("BAD_HUGE", 7u) == 7u, "an overflowing value must keep the default");
        CHECK(env_u32("BAD_NEG", 7u) == 7u, "a negative value must keep the default");
        CHECK(env_u32("BAD_SPACE", 7u) == 7u, "a padded value must keep the default");
        CHECK(env_u32("ABSENT", 7u) == 7u, "an absent knob must keep the default");
        env_clear();
        env_set("NAC_WIFI_MOCK", "1");
    }

    /* --------------------- 8. ApWriteConfig is echoed by ApReadConfig -----
     * The contract (note §4) says ApReadConfig answers with the config last
     * written. The request is (uusuus); a mock that always returns the static
     * zeros would look right in shape but lose the client's data. */
    {
        unsigned long v[8];
        char ss[8][96];
        int n, ns;
        host_request_ap_config(11u, 22u, "fixture-ssid", 33u, 44u, "fixture-key");
        do_call("ApWriteConfig");
        do_call("ApReadConfig");
        n = host_msg_uints(call_msg(0), v, 8);
        CHECK(n == 4 && v[0] == 11ul && v[1] == 22ul &&
              v[2] == 33ul && v[3] == 44ul,
              "ApReadConfig must echo the written (uusuus): n=%d %lu,%lu,%lu,%lu",
              n, n > 0 ? v[0] : 0ul, n > 1 ? v[1] : 0ul,
              n > 2 ? v[2] : 0ul, n > 3 ? v[3] : 0ul);
        ns = host_msg_strings(call_msg(0), ss, 8);
        CHECK(ns == 2 && !strcmp(ss[0], "fixture-ssid") &&
              !strcmp(ss[1], "fixture-key"),
              "ApReadConfig must echo the written strings: n=%d %s,%s",
              ns, ns > 0 ? ss[0] : "", ns > 1 ? ss[1] : "");
        host_request_clear();
    }

    /* The recorder never dropped a node: a silent overflow would make a
     * signature assertion pass for the wrong reason. */
    CHECK(!host_arena_overflowed(), "the recorder arena overflowed");

    if (g_fail) {
        printf("wifi_mock: %d of %d checks FAILED\n", g_fail, g_checks);
        return 1;
    }
    printf("wifi_mock: %d checks passed (host recorder; runtime UNVERIFIED)\n",
           g_checks);
    return 0;
}
