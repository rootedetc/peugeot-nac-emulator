/* nac_shm_show.c - read the UIFwk screen registry and call the stock master show.
 *
 * Why this exists (notes/SIX-TILE-SHOW-PATHS.md §4.4): Navigation and Internet
 * have no shipped domain show method.  Their only stock show path is the
 * master's ScreenManager:
 *
 *   org.ovip.uifwk /ScreenManagerServer
 *   org.ovip.uifwk.screenmanagerserver.requestShow(int32 sharedMemoryId)
 *
 * The sharedMemoryId is the slot index in the QSharedMemory segment keyed
 * "shm.screens.uifwk.ovip".  This helper attaches to that segment (or discovers
 * it through /proc/sysvipc/shm), finds the slot whose registered screen name
 * matches a pattern, and sends requestShow(id) with libdbus.
 *
 * Layout verified from the shipped ARM32 library
 *   usr/lib/ovip/UIFramework/ScreenManager/libHmiScreenManager.so.1.0.0
 * (see notes/W4-NAV-INTERNET.md for the exact addresses/disassembly):
 *
 *   QSharedMemory::create(0x0ccba0) in ScreenManagerSharedData::ctor
 *   ScreenManagerSharedData::SharedData::ctor: 1000 x RegisteredScreenData
 *   (728 bytes) at offset 0, then 20 x SubsurfaceList (5528 bytes) at 728000.
 *   ScreenManagerSharedData::addNewScreen returns the slot index = SharedMemoryId.
 *
 *   slot + 0     : uint8 in-use flag (set to 1 by addInformation)
 *   slot + 1     : char[64]  QCoreApplication::applicationName()
 *   slot + 65    : char[128] QCoreApplication::applicationDirPath()
 *   slot + 193   : char[128] QML object name (registerScreen's QString arg;
 *                  ScreenManagerSharedData::getQmlObjectName reads this field)
 *   slot + 324   : ScreenInformationData (404 bytes)
 *                  +0 int zone, +4 int flags,
 *                  +8 char[256] screen/QML path,
 *                  +264 char[64], +328 char[64],
 *                  +392 int, +396 int, +400 bool
 *
 * Build pattern (same as libNacDbusCall.so/libNacRegReply.so): a -nostdlib
 * shared object linked against the guest's real libdbus-1.so.3 and libc,
 * preloaded into busybox.  The constructor does the work and exits; zig-linked
 * executables are not safe on this eglibc 2.18 image.
 *
 * Environment:
 *   NAC_SHMSHOW_ACTION       dump (default) | show | hide
 *   NAC_SHMSHOW_NAME         case-insensitive substring/exact screen pattern
 *   NAC_SHMSHOW_EXACT        "1" -> only an exact (case-insensitive) match
 *   NAC_SHMSHOW_PREFER       optional extra substring used to break ties
 *   NAC_SHMSHOW_APP          optional exact application-name filter
 *   NAC_SHMSHOW_ID           direct SharedMemoryId (skips the shm lookup)
 *   NAC_SHMSHOW_WAIT_SECS    poll the registry until a match appears (default 0)
 *   NAC_SHMSHOW_ALL          "1" -> print every occupied slot (capped)
 *   NAC_SHMSHOW_MAX_SLOTS    cap printed slots (default 200)
 *   NAC_SHMSHOW_KEYFILE      override the Qt native-key file path
 *
 * Markers (stderr, unbuffered):
 *   NAC_SHMSHOW_SHM keyfile=... shmid=... bytes=...
 *   NAC_SHMSHOW_SLOT id=.. app=.. path=.. qmlobj=.. qml=.. s1=.. s2=..
 *   NAC_SHMSHOW_MATCH id=.. field=.. value=..
 *   NAC_SHMSHOW_SHOW id=.. name=.. via=requestShow
 *   NAC_SHMSHOW_NO_MATCH name=.. slots=..
 *
 * Diagnostic only: the target rootfs is never modified; all writes are D-Bus
 * method calls to the running master.
 */
extern int fprintf(void *, const char *, ...);
extern int snprintf(char *, unsigned long, const char *, ...);
extern int sscanf(const char *, const char *, ...);
extern char *getenv(const char *);
extern int strcmp(const char *, const char *);
extern int strncmp(const char *, const char *, unsigned long);
extern char *strstr(const char *, const char *);
extern unsigned long strlen(const char *);
extern unsigned long strtoul(const char *, char **, int);
extern long strtol(const char *, char **, int);
extern void *memset(void *, int, unsigned long);
extern int open(const char *, int, ...);
extern long read(int, void *, unsigned long);
extern int close(int);
extern int access(const char *, int);
extern void _exit(int);
extern unsigned int sleep(unsigned int);
typedef struct _IO_FILE FILE;
extern FILE *fopen(const char *, const char *);
extern char *fgets(char *, int, FILE *);
extern int fclose(FILE *);
extern FILE *stderr;

typedef unsigned int uint32_t;
typedef int int32_t;
typedef unsigned char uint8_t;
typedef void *pointer;

/* libdbus-1.so.3 (dbus 1.8) ABI used by nac_dbus_call.c as well. */
extern pointer dbus_bus_get(int, void *);
extern pointer dbus_message_new_method_call(const char *, const char *, const char *, const char *);
extern void dbus_message_iter_init_append(pointer, void *);
extern int dbus_message_iter_append_basic(void *, int, const void *);
extern int dbus_message_set_no_reply(pointer, int);
extern int dbus_connection_send(pointer, pointer, uint32_t *);
extern void dbus_connection_flush(pointer);
extern void dbus_message_unref(pointer);

/* POSIX SysV shared memory. */
extern int ftok(const char *, int);
extern int shmget(int, unsigned long, int);
extern void *shmat(int, const void *, int);

#define BUS_SYSTEM 1
#define TYPE_INT32 'i'

#define SLOT_STRIDE 728
#define SLOT_COUNT 1000
#define SHM_BYTES 0xccba0u          /* 838560, from QSharedMemory::create */
#define OFF_APP_NAME 1
#define LEN_APP_NAME 64
#define OFF_APP_PATH 65
#define LEN_APP_PATH 128
#define OFF_QML_OBJ 193
#define LEN_QML_OBJ 128
#define OFF_INFO 324
#define OFF_INFO_QML (OFF_INFO + 8)
#define LEN_INFO_QML 256
#define OFF_INFO_S1 (OFF_INFO + 264)
#define LEN_INFO_S1 64
#define OFF_INFO_S2 (OFF_INFO + 328)
#define LEN_INFO_S2 64
/* Qt -> /tmp/qipc_sharedmemory_<sanitized key><sha1(key utf8) hex>
 * key = "shm.screens.uifwk.ovip"; sanitized = "shmscreensuifwkovip". */
#define NATIVE_KEY_BASE "/tmp/qipc_sharedmemory_shmscreensuifwkovip"
#define NATIVE_KEY_SHA1 "b4424ae3307651d0fc9d5072130063d22ed0d111"

static int lower(int c)
{
    return (c >= 'A' && c <= 'Z') ? c + ('a' - 'A') : c;
}

static int ci_equal(const char *a, const char *b)
{
    if (!a || !b) return 0;
    while (*a && *b) {
        if (lower((unsigned char)*a) != lower((unsigned char)*b)) return 0;
        a++; b++;
    }
    return *a == 0 && *b == 0;
}

static int ci_contains(const char *hay, const char *needle)
{
    if (!hay || !needle || !*needle) return 0;
    for (; *hay; hay++) {
        const char *h = hay;
        const char *n = needle;
        while (*h && *n && lower((unsigned char)*h) == lower((unsigned char)*n)) {
            h++; n++;
        }
        if (!*n) return 1;
    }
    return 0;
}

static int ci_starts(const char *hay, const char *needle)
{
    if (!hay || !needle) return 0;
    while (*needle) {
        if (!*hay || lower((unsigned char)*hay) != lower((unsigned char)*needle)) return 0;
        hay++; needle++;
    }
    return 1;
}

static void copy_field(char *dst, int cap, const unsigned char *src, int len)
{
    int n = 0;
    while (n < len && n < cap - 1) {
        unsigned char c = src[n];
        if (!c) break;
        if (c < 0x20 || c > 0x7e) c = '?';
        dst[n] = (char)c;
        n++;
    }
    dst[n] = 0;
}

/* --------------------------------------------------------------- shm open -- */

/* Scan /proc/sysvipc/shm for the 838560-byte UIFwk registry segment. */
static int shmid_from_proc(unsigned long *size_out)
{
    FILE *f = fopen("/proc/sysvipc/shm", "r");
    char line[512];
    if (!f) return -1;
    /* Header: key shmid perms size cpid lpid nattch uid gid ... */
    while (fgets(line, (int)sizeof(line), f)) {
        unsigned long size = 0;
        int shmid = -1;
        if (sscanf(line, "%*s %d %*s %lu", &shmid, &size) == 2
                && size == (unsigned long)SHM_BYTES
                && shmid >= 0) {
            if (size_out) *size_out = size;
            fclose(f);
            return shmid;
        }
    }
    fclose(f);
    return -1;
}

static const char *keyfile_candidate(void)
{
    static char path[256];
    const char *env = getenv("NAC_SHMSHOW_KEYFILE");
    const char *tmp = getenv("TMPDIR");
    if (env && *env) return env;
    if (tmp && *tmp && strcmp(tmp, "/tmp") != 0) {
        snprintf(path, sizeof(path), "%s/qipc_sharedmemory_shmscreensuifwkovip%s",
                 tmp, NATIVE_KEY_SHA1);
        if (access(path, 0) == 0) return path;
    }
    /* Qt appends the sha1 hex without a separator (makePlatformSafeKey). */
    snprintf(path, sizeof(path), NATIVE_KEY_BASE "%s", NATIVE_KEY_SHA1);
    if (access(path, 0) == 0) return path;
    return 0;
}

static void *attach_registry(int *shmid_out, const char **keyfile_out, unsigned long *size_out)
{
    const char *keyfile = keyfile_candidate();
    int shmid = -1;

    /* 1) native Qt key file -> ftok -> shmget (the stock path). */
    if (keyfile) {
        int key = ftok(keyfile, 'Q');
        if (key != -1) shmid = shmget(key, 0, 0);
    }
    /* 2) discovery through /proc/sysvipc/shm (ftok path may differ). */
    if (shmid < 0) {
        unsigned long sz = 0;
        shmid = shmid_from_proc(&sz);
        if (shmid >= 0 && size_out) *size_out = sz;
    }
    if (shmid < 0) {
        fprintf(stderr, "NAC_SHMSHOW_SHM_FAIL keyfile=%s reason=no_segment\n",
                keyfile ? keyfile : "(none)");
        return 0;
    }
    {
        void *addr = shmat(shmid, 0, 0);
        if (addr == (void *)-1 || addr == 0) {
            fprintf(stderr, "NAC_SHMSHOW_SHM_FAIL shmid=%d reason=shmat\n", shmid);
            return 0;
        }
        if (shmid_out) *shmid_out = shmid;
        if (keyfile_out) *keyfile_out = keyfile ? keyfile : "(proc)";
        return addr;
    }
}

/* ------------------------------------------------------------- D-Bus show -- */

static int show_id(int id, int hide)
{
    const char *method = hide ? "requestHide" : "requestShow";
    pointer conn = dbus_bus_get(BUS_SYSTEM, 0);
    pointer msg;
    char iterbuf[128];
    int32_t value = (int32_t)id;
    uint32_t serial = 0;

    if (!conn) {
        fprintf(stderr, "NAC_SHMSHOW_SHOW_FAIL id=%d reason=no_system_bus\n", id);
        return 0;
    }
    msg = dbus_message_new_method_call("org.ovip.uifwk", "/ScreenManagerServer",
                                       "org.ovip.uifwk.screenmanagerserver", method);
    if (!msg) {
        fprintf(stderr, "NAC_SHMSHOW_SHOW_FAIL id=%d reason=message\n", id);
        return 0;
    }
    memset(iterbuf, 0, sizeof(iterbuf));
    dbus_message_iter_init_append(msg, iterbuf);
    if (!dbus_message_iter_append_basic(iterbuf, TYPE_INT32, &value)) {
        fprintf(stderr, "NAC_SHMSHOW_SHOW_FAIL id=%d reason=append\n", id);
        dbus_message_unref(msg);
        return 0;
    }
    dbus_message_set_no_reply(msg, 1);
    if (!dbus_connection_send(conn, msg, &serial)) {
        fprintf(stderr, "NAC_SHMSHOW_SHOW_FAIL id=%d reason=send\n", id);
        dbus_message_unref(msg);
        return 0;
    }
    dbus_connection_flush(conn);
    fprintf(stderr, "NAC_SHMSHOW_%s id=%d via=%s\n",
            hide ? "HIDE" : "SHOW", id, method);
    dbus_message_unref(msg);
    return 1;
}

/* ------------------------------------------------------------- slot scan --- */

struct match {
    int id;
    int score;
    char field[12];
    char value[160];
};

static int score_field(const char *value, const char *name, const char *prefer,
                       int weight, int exact_only)
{
    int score = 0;
    if (!value || !*value || !name || !*name) return 0;
    if (ci_equal(value, name)) score += 100 * weight;
    else if (ci_starts(value, name)) score += 40 * weight;
    else if (ci_contains(value, name)) score += 15 * weight;
    else return 0;
    if (exact_only && !ci_equal(value, name)) return 0;
    if (prefer && *prefer && ci_contains(value, prefer)) score += 20;
    return score;
}

static void consider(struct match *best, int id, const char *field,
                     const char *value, int weight, const char *name,
                     const char *prefer, int exact_only)
{
    int score = score_field(value, name, prefer, weight, exact_only);
    if (score <= 0) return;
    fprintf(stderr, "NAC_SHMSHOW_MATCH id=%d field=%s value=%s\n", id, field, value);
    if (score > best->score || (score == best->score && id < best->id)) {
        best->id = id;
        best->score = score;
        snprintf(best->field, sizeof(best->field), "%s", field);
        snprintf(best->value, sizeof(best->value), "%s", value);
    }
}

static void scan_slots(const unsigned char *base, const char *name,
                       const char *prefer, const char *app_filter,
                       int exact_only, int print_all, int max_print,
                       int *occupied_out, struct match *best)
{
    int id;
    int occupied = 0;
    int printed = 0;
    for (id = 0; id < SLOT_COUNT; id++) {
        const unsigned char *slot = base + (unsigned long)id * SLOT_STRIDE;
        char app[LEN_APP_NAME + 1];
        char path[LEN_APP_PATH + 1];
        char qmlobj[LEN_QML_OBJ + 1];
        char qml[LEN_INFO_QML + 1];
        char s1[LEN_INFO_S1 + 1];
        char s2[LEN_INFO_S2 + 1];

        if (!slot[0]) continue;
        copy_field(app, (int)sizeof(app), slot + OFF_APP_NAME, LEN_APP_NAME);
        copy_field(path, (int)sizeof(path), slot + OFF_APP_PATH, LEN_APP_PATH);
        copy_field(qmlobj, (int)sizeof(qmlobj), slot + OFF_QML_OBJ, LEN_QML_OBJ);
        copy_field(qml, (int)sizeof(qml), slot + OFF_INFO_QML, LEN_INFO_QML);
        copy_field(s1, (int)sizeof(s1), slot + OFF_INFO_S1, LEN_INFO_S1);
        copy_field(s2, (int)sizeof(s2), slot + OFF_INFO_S2, LEN_INFO_S2);
        occupied++;

        if (app_filter && *app_filter && !ci_equal(app, app_filter)) continue;

        if (print_all && printed < max_print) {
            fprintf(stderr, "NAC_SHMSHOW_SLOT id=%d app=%s path=%s qmlobj=%s\n",
                    id, app, path, qmlobj);
            printed++;
        }
        if ((!name || !*name) && app_filter && *app_filter) {
            /* App-only lookup: the caller does not know a screen name yet.
             * Rank a plausible main screen first, then the lowest slot id. */
            int score = 1;
            if (ci_contains(qmlobj, "main")) score += 10;
            if (ci_contains(qmlobj, "0001")) score += 5;
            if (ci_contains(qmlobj, "0005")) score += 5;
            fprintf(stderr, "NAC_SHMSHOW_MATCH id=%d field=app-only value=%s\n",
                    id, qmlobj);
            if (score > best->score || (score == best->score && id < best->id)) {
                best->id = id;
                best->score = score;
                snprintf(best->field, sizeof(best->field), "app-only");
                snprintf(best->value, sizeof(best->value), "%s", qmlobj);
            }
        }
        if (name && *name) {
            consider(best, id, "app", app, 1, name, prefer, exact_only);
            consider(best, id, "qmlobj", qmlobj, 6, name, prefer, exact_only);
            consider(best, id, "qml", qml, 5, name, prefer, exact_only);
            consider(best, id, "s1", s1, 2, name, prefer, exact_only);
            consider(best, id, "s2", s2, 2, name, prefer, exact_only);
        }
    }
    if (occupied_out) *occupied_out = occupied;
}

__attribute__((constructor)) static void nac_shm_show_ctor(void)
{
    const char *action = getenv("NAC_SHMSHOW_ACTION");
    const char *name = getenv("NAC_SHMSHOW_NAME");
    const char *prefer = getenv("NAC_SHMSHOW_PREFER");
    const char *app_filter = getenv("NAC_SHMSHOW_APP");
    const char *id_env = getenv("NAC_SHMSHOW_ID");
    const char *exact_env = getenv("NAC_SHMSHOW_EXACT");
    const char *all_env = getenv("NAC_SHMSHOW_ALL");
    const char *wait_env = getenv("NAC_SHMSHOW_WAIT_SECS");
    const char *max_env = getenv("NAC_SHMSHOW_MAX_SLOTS");
    int hide = action && strcmp(action, "hide") == 0;
    int do_show = action && (strcmp(action, "show") == 0 || hide);
    int exact_only = exact_env && strcmp(exact_env, "1") == 0;
    int print_all = all_env && strcmp(all_env, "1") == 0;
    int max_print = max_env ? (int)strtol(max_env, 0, 10) : 200;
    int wait_secs = wait_env ? (int)strtol(wait_env, 0, 10) : 0;
    int direct_id = id_env && *id_env ? (int)strtol(id_env, 0, 10) : -1;
    int shmid = -1;
    unsigned long seg_size = 0;
    const char *keyfile = 0;
    unsigned char *base;
    struct match best;
    int occupied = 0;

    if (!action) action = "dump";
    if (max_print <= 0) max_print = 200;
    if (wait_secs < 0) wait_secs = 0;

    memset(&best, 0, sizeof(best));
    best.id = -1;

    if (direct_id >= 0) {
        fprintf(stderr, "NAC_SHMSHOW_DIRECT id=%d\n", direct_id);
        if (do_show) show_id(direct_id, hide);
        else fprintf(stderr, "NAC_SHMSHOW_MATCH id=%d field=direct value=(id)\n", direct_id);
        _exit(0);
    }

    base = (unsigned char *)attach_registry(&shmid, &keyfile, &seg_size);
    if (!base) _exit(2);
    fprintf(stderr, "NAC_SHMSHOW_SHM keyfile=%s shmid=%d bytes=%lu slots=%d stride=%d\n",
            keyfile, shmid, seg_size ? seg_size : (unsigned long)SHM_BYTES,
            SLOT_COUNT, SLOT_STRIDE);

    for (;;) {
        best.id = -1;
        best.score = 0;
        occupied = 0;
        scan_slots(base, name, prefer, app_filter, exact_only,
                   print_all, max_print, &occupied, &best);
        if (!name || !*name || best.id >= 0) break;
        if (wait_secs <= 0) break;
        fprintf(stderr, "NAC_SHMSHOW_WAIT name=%s slots=%d left=%ds\n",
                name, occupied, wait_secs);
        sleep(2);
        wait_secs -= 2;
    }

    if (best.id >= 0) {
        fprintf(stderr, "NAC_SHMSHOW_BEST id=%d field=%s value=%s score=%d\n",
                best.id, best.field, best.value, best.score);
        if (do_show) show_id(best.id, hide);
    } else if (name && *name) {
        fprintf(stderr, "NAC_SHMSHOW_NO_MATCH name=%s slots=%d\n", name, occupied);
    }
    fprintf(stderr, "NAC_SHMSHOW_END slots=%d action=%s\n", occupied, action);
    {
        int lookup = (name && *name) || (app_filter && *app_filter);
        _exit((lookup && best.id < 0) ? 3 : 0);
    }
}
