/* wifi_mock_hostdbus.h - recording stand-in for the libdbus-1 API surface used
 * by emulator-rt/guest-src/nac_wifi_mock.c, for the HOST unit test only
 * (tests/test_wifi_mock.c compiles with NAC_WIFI_MOCK_HOST_TEST).
 *
 * Model
 * -----
 * A recorded message is a tree. Every node is ONE argument; `sig` holds that
 * argument's complete D-Bus signature, spelled the way dbus-1 spells it:
 *
 *   append_basic(u)            -> "u"
 *   open_container(array,"{sv}") -> "a{sv}"      (element type supplied)
 *   open_container(struct,-)   -> "(" + children + ")"
 *   open_container(dict_entry) -> "{" + children + "}"
 *
 * so `host_msg_signature()` is simply the concatenation of the top-level
 * arguments' signatures - which is what a client compares against its
 * QDBusPendingReply metadata. The element type of an array and the members of
 * a struct are never duplicated into the parent.
 *
 * It never talks to a bus: the test asserts the reply the guest build WOULD
 * send, from the same translation unit, with only the transport replaced.
 */
#ifndef NAC_PHONE_MOCK_HOSTDBUS_H
#define NAC_PHONE_MOCK_HOSTDBUS_H

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* The mock reads its knobs through getenv(); under the host test that name is
 * redirected to the test's own table so no real environment is consulted. */
#define getenv host_env_get

#define HOST_ARENA_NODES 8192
#define HOST_MAX_MSGS 16

typedef void *pointer;
typedef unsigned int u32;
typedef unsigned int uint32_t;
typedef unsigned short uint16_t;

typedef struct host_node host_node;
struct host_node {
    char sig[192];       /* this argument's full signature */
    char arg_type;       /* 's','u','i','b','q','a','(', 'e', ... */
    char key[96];        /* string value / DICT_ENTRY key */
    unsigned long uval;  /* numeric value (u/i/b/q) */
    host_node *child;
    host_node *next;
};

typedef struct {
    int kind;            /* 0 = method_return, 1 = signal, 2 = error */
    char name[96];       /* signal / error name */
    host_node *root;     /* the argument list */
} host_msg;

static host_node g_arena[HOST_ARENA_NODES];
static int g_arena_used, g_arena_overflow;
static host_msg g_msgs[HOST_MAX_MSGS];
static int g_msg_n;

/* A request handle is opaque; it must never be recorded as a message. */
#define HOST_REQUEST_HANDLE ((pointer)0x5251)

static void host_rec_clear(void) {
    g_arena_used = 0;
    g_arena_overflow = 0;
    g_msg_n = 0;
    memset(g_arena, 0, sizeof(g_arena));
    memset(g_msgs, 0, sizeof(g_msgs));
}

static host_node *host_alloc(void) {
    if (g_arena_used >= HOST_ARENA_NODES) {
        g_arena_overflow++;
        fprintf(stderr, "host recorder: arena exhausted\n");
        exit(91);
    }
    return &g_arena[g_arena_used++];
}

static host_node *host_new_child(host_node *parent) {
    host_node *n = host_alloc();
    host_node *p;
    if (!parent->child) {
        parent->child = n;
        return n;
    }
    for (p = parent->child; p->next; p = p->next) { }
    p->next = n;
    return n;
}

static host_msg *host_new_msg(int kind, const char *name) {
    host_msg *m;
    if (g_msg_n >= HOST_MAX_MSGS) {
        fprintf(stderr, "host recorder: >%d messages in one call\n",
                HOST_MAX_MSGS);
        exit(90);
    }
    m = &g_msgs[g_msg_n++];
    m->kind = kind;
    snprintf(m->name, sizeof(m->name), "%s", name ? name : "");
    m->root = host_alloc();
    return m;
}

/* ---- the libdbus-1 surface the mock uses ------------------------------ */

static pointer dbus_bus_get(int bus, void *err) { (void)bus; (void)err; return (pointer)1; }
static int dbus_bus_request_name(pointer c, const char *n, unsigned int f, void *e) {
    (void)c; (void)n; (void)f; (void)e;
    return 1; /* DBUS_REQUEST_NAME_REPLY_PRIMARY_OWNER */
}
/* The member the mock should see on the call it is answering. */
static const char *g_msg_member = "";

static void dbus_error_init(void *e) { (void)e; }
static int dbus_error_is_set(const void *e) { (void)e; return 0; }
static void dbus_error_free(void *e) { (void)e; }
static int dbus_connection_read_write(pointer c, int ms) { (void)c; (void)ms; return 0; }
static pointer dbus_connection_pop_message(pointer c) { (void)c; return 0; }
static void dbus_connection_set_exit_on_disconnect(pointer c, int v) { (void)c; (void)v; }
static int dbus_connection_send(pointer c, pointer m, u32 *s) { (void)c; (void)m; (void)s; return 1; }
static void dbus_connection_flush(pointer c) { (void)c; }
static int dbus_message_get_type(pointer m) { (void)m; return 1; }
static const char *g_msg_iface = "";
static const char *g_msg_path = "/com/contiautomotive/PhonePlugin_BT/PPObject";
static void host_shim_set_member(const char *m) { g_msg_member = m ? m : ""; }
static void host_shim_set_call(const char *iface, const char *member, const char *path)
{
    g_msg_iface = iface ? iface : "";
    g_msg_member = member ? member : "";
    g_msg_path = path ? path : "";
}
static const char *dbus_message_get_interface(pointer m) { (void)m; return g_msg_iface; }
static const char *dbus_message_get_member(pointer m) { (void)m; return g_msg_member; }
static const char *dbus_message_get_signature(pointer m) { (void)m; return ""; }
static const char *dbus_message_get_path(pointer m) { (void)m; return g_msg_path; }
static void dbus_message_unref(pointer m) { (void)m; }

static pointer dbus_message_new_method_return(pointer m) {
    (void)m;
    return (pointer)host_new_msg(0, "")->root;
}

static pointer dbus_message_new_error(pointer m, const char *name, const char *txt) {
    (void)m; (void)txt;
    return (pointer)host_new_msg(2, name)->root;
}

static pointer dbus_message_new_signal(const char *path, const char *iface,
                                       const char *name) {
    (void)path; (void)iface;
    return (pointer)host_new_msg(1, name)->root;
}

/* An iterator is a one-element array holding the node it is positioned at;
 * the mock declares `void *it[40]`, so there is room. */
static int dbus_message_iter_init_append(pointer m, void *it) {
    ((host_node **)it)[0] = (host_node *)m;
    return 1;
}

/* ---- request arguments (the mock parses ApWriteConfig's (uusuus)) ----
 * Separate from the reply arena: host_rec_clear() resets only replies, so a
 * request built once is still there when the mock reads it during the call. */
#define HOST_REQ_NODES 64
static host_node g_req_nodes[HOST_REQ_NODES];
static int g_req_used;
static host_node g_req_root;
static int g_req_active;

static void host_request_clear(void) {
    memset(g_req_nodes, 0, sizeof(g_req_nodes));
    memset(&g_req_root, 0, sizeof(g_req_root));
    g_req_used = 0;
    g_req_active = 0;
}

static host_node *host_req_child(host_node *parent) {
    host_node *n, *p;
    if (g_req_used >= HOST_REQ_NODES) {
        fprintf(stderr, "host request: arena exhausted\n");
        exit(92);
    }
    n = &g_req_nodes[g_req_used++];
    if (!parent->child) { parent->child = n; return n; }
    for (p = parent->child; p->next; p = p->next) { }
    p->next = n;
    return n;
}

static host_node *host_req_basic(host_node *parent, char type) {
    host_node *n = host_req_child(parent);
    n->arg_type = type;
    snprintf(n->sig, sizeof(n->sig), "%c", type);
    return n;
}

/* Build the one request shape the typed mock parses: ApWriteConfig. */
static void host_request_ap_config(unsigned long a, unsigned long b,
                                   const char *s1, unsigned long c,
                                   unsigned long d, const char *s2) {
    host_node *st, *f;
    host_request_clear();
    g_req_active = 1;
    st = host_req_child(&g_req_root);
    st->arg_type = '(';
    snprintf(st->sig, sizeof(st->sig), "(uusuus)");
    f = host_req_basic(st, 'u'); f->uval = a;
    f = host_req_basic(st, 'u'); f->uval = b;
    f = host_req_basic(st, 's');
    snprintf(f->key, sizeof(f->key), "%s", s1 ? s1 : "");
    f = host_req_basic(st, 'u'); f->uval = c;
    f = host_req_basic(st, 'u'); f->uval = d;
    f = host_req_basic(st, 's');
    snprintf(f->key, sizeof(f->key), "%s", s2 ? s2 : "");
}

/* Build a one-bool request message (SetActivation). */
static void host_request_bool(int value) {
    host_node *f;
    host_request_clear();
    g_req_active = 1;
    f = host_req_child(&g_req_root);
    f->arg_type = 'b';
    snprintf(f->sig, sizeof(f->sig), "b");
    f->uval = value ? 1u : 0u;
}

static int dbus_message_iter_init(pointer m, void *it) {
    (void)m;
    if (!g_req_active || !g_req_root.child) return 0;
    ((host_node **)it)[0] = g_req_root.child;
    return 1;
}
static int dbus_message_iter_get_arg_type(void *it) {
    host_node *n = ((host_node **)it)[0];
    return n ? (int)(unsigned char)n->arg_type : 0;
}
static void dbus_message_iter_get_basic(void *it, void *v) {
    host_node *n = ((host_node **)it)[0];
    if (!n || !v) return;
    if (n->arg_type == 'u') *(u32 *)v = (u32)n->uval;
    else if (n->arg_type == 'i') *(int *)v = (int)n->uval;
    else if (n->arg_type == 'b') *(int *)v = n->uval ? 1 : 0;
    else if (n->arg_type == 'q') *(uint16_t *)v = (uint16_t)n->uval;
    else if (n->arg_type == 's') *(const char **)v = n->key;
}
static int dbus_message_iter_next(void *it) {
    host_node *n = ((host_node **)it)[0];
    if (!n || !n->next) return 0;
    ((host_node **)it)[0] = n->next;
    return 1;
}
static int dbus_message_iter_recurse(void *it, void *sub) {
    host_node *n = ((host_node **)it)[0];
    if (!n || !n->child) return 0;
    ((host_node **)sub)[0] = n->child;
    return 1;
}

static int dbus_message_iter_open_container(void *it, int type, const char *sig,
                                           void *sub) {
    host_node *parent = ((host_node **)it)[0];
    host_node *n;
    const char *contents;
    if (!parent) return 0;
    n = host_new_child(parent);
    n->arg_type = (char)type;
    contents = sig ? sig : "";
    switch ((char)type) {
    case 'a':
        /* dbus-1 passes the ELEMENT type: the argument is 'a' + element. */
        snprintf(n->sig, sizeof(n->sig), "a%s", contents);
        break;
    case '(':
    case 'e':
    case '{':
        /* contents are drawn by the children; the node spells delimiters when
         * the container closes (host_close_sig). */
        n->sig[0] = (char)type;
        n->sig[1] = 0;
        break;
    default:
        snprintf(n->sig, sizeof(n->sig), "%s", contents);
        break;
    }
    ((host_node **)sub)[0] = n;
    return 1;
}

static void host_close_sig(host_node *n) {
    const host_node *c;
    size_t used = strlen(n->sig);
    if (n->arg_type != '(' && n->arg_type != 'e' && n->arg_type != '{') return;
    for (c = n->child; c; c = c->next) {
        size_t l = strlen(c->sig);
        if (used + l + 2 >= sizeof(n->sig)) break;
        memcpy(n->sig + used, c->sig, l);
        used += l;
        n->sig[used] = 0;
    }
    if (used + 2 < sizeof(n->sig)) {
        n->sig[used++] = (n->arg_type == '(') ? ')' : '}';
        n->sig[used] = 0;
    }
}

static int dbus_message_iter_close_container(void *it, void *sub) {
    host_node *n = ((host_node **)sub)[0];
    (void)it;
    if (n) host_close_sig(n);
    return 1;
}

static int dbus_message_iter_append_basic(void *it, int type, const void *v) {
    host_node *parent = ((host_node **)it)[0];
    host_node *n;
    if (!parent) return 0;
    n = host_new_child(parent);
    n->arg_type = (char)type;
    snprintf(n->sig, sizeof(n->sig), "%c", (char)type);
    if (type == 'u' && v) {
        n->uval = (unsigned long)*(const u32 *)v;
    } else if (type == 'i' && v) {
        n->uval = (unsigned long)(*(const int *)v);
    } else if (type == 'q' && v) {
        n->uval = (unsigned long)*(const uint16_t *)v;
    } else if (type == 's' && v) {
        snprintf(n->key, sizeof(n->key), "%s", *(const char *const *)v);
        /* the first string inside a DICT_ENTRY is its key */
        if (parent->arg_type == 'e' && !parent->key[0])
            snprintf(parent->key, sizeof(parent->key), "%s", n->key);
    } else if (type == 'b' && v) {
        n->uval = *(const int *)v ? 1 : 0;
    }
    return 1;
}

/* ---- accessors used by the test -------------------------------------- */

static int host_sent_count(void) { return g_msg_n; }
static const host_msg *host_sent(int k) {
    return (k >= 0 && k < g_msg_n) ? &g_msgs[k] : 0;
}

static void host_msg_signature(const host_msg *m, char *out, size_t n) {
    const host_node *arg;
    size_t used = 0;
    out[0] = 0;
    if (!m || !m->root) return;
    for (arg = m->root->child; arg; arg = arg->next) {
        size_t l = strlen(arg->sig);
        if (used + l + 1 >= n) break;
        memcpy(out + used, arg->sig, l);
        used += l;
        out[used] = 0;
    }
}

static void host_walk_u(const host_node *n, unsigned long *out, int *k, int max) {
    for (; n; n = n->next) {
        if (n->arg_type == 'u' && *k < max) out[(*k)++] = n->uval;
        if (n->child) host_walk_u(n->child, out, k, max);
    }
}

static void host_walk_k(const host_node *n, char (*out)[96], int *k, int max) {
    for (; n; n = n->next) {
        if (n->arg_type == 'e' && *k < max) {
            snprintf(out[*k], 96, "%s", n->key);
            (*k)++;
        }
        if (n->child) host_walk_k(n->child, out, k, max);
    }
}

/* Every non-basic argument signature, depth first. 'e' (a dict entry inside an
 * array) is skipped: its key/value shape lives in its children. */
static void host_walk_c(const host_node *n, char (*out)[96], int *k, int max) {
    for (; n; n = n->next) {
        if (n->arg_type && n->arg_type != 's' && n->arg_type != 'u' &&
            n->arg_type != 'b' && n->arg_type != 'e' && *k < max) {
            snprintf(out[*k], 96, "%s", n->sig);
            (*k)++;
        }
        if (n->child) host_walk_c(n->child, out, k, max);
    }
}

static int host_msg_uints(const host_msg *m, unsigned long *v, int max) {
    int k = 0;
    if (m && m->root) host_walk_u(m->root->child, v, &k, max);
    return k;
}

static void host_walk_num(const host_node *n, unsigned long *out, int *k, int max) {
    for (; n; n = n->next) {
        if ((n->arg_type == 'u' || n->arg_type == 'i' ||
             n->arg_type == 'b' || n->arg_type == 'q') && *k < max)
            out[(*k)++] = n->uval;
        if (n->child) host_walk_num(n->child, out, k, max);
    }
}

static int host_msg_nums(const host_msg *m, unsigned long *v, int max) {
    int k = 0;
    if (m && m->root) host_walk_num(m->root->child, v, &k, max);
    return k;
}

static int host_msg_keys(const host_msg *m, char (*out)[96], int max) {
    int k = 0;
    if (m && m->root) host_walk_k(m->root->child, out, &k, max);
    return k;
}

/* Basic strings, depth first, skipping dict-entry keys (a key is the first
 * child of 'e'; the value follows it). */
static void host_walk_s(const host_node *n, char (*out)[96], int *k, int max) {
    for (; n; n = n->next) {
        if (n->arg_type == 'e') {
            const host_node *v = n->child;
            if (v) v = v->next;
            host_walk_s(v, out, k, max);
            continue;
        }
        if (n->arg_type == 's' && *k < max) {
            snprintf(out[*k], 96, "%s", n->key);
            (*k)++;
        }
        if (n->child) host_walk_s(n->child, out, k, max);
    }
}

static int host_msg_strings(const host_msg *m, char (*out)[96], int max) {
    int k = 0;
    if (m && m->root) host_walk_s(m->root->child, out, &k, max);
    return k;
}

static int host_msg_containers(const host_msg *m, char (*out)[96], int max) {
    int k = 0;
    if (m && m->root) host_walk_c(m->root->child, out, &k, max);
    return k;
}

static int host_arena_overflowed(void) { return g_arena_overflow; }

#endif /* NAC_PHONE_MOCK_HOSTDBUS_H */
