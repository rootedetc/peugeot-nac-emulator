/* nac_afw_init.c - force the stock AFW extension plugin constructors to run in
 * the ApplicationFwkCore process, so the QtDBus metatypes they register exist
 * AND (critically) the real AEC database chain is built.
 *
 * Why: in the QEMU lane ApplicationFwkCore maps the AFW extension libs
 * (/usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so etc.) but their
 * qt_plugin_instance ctor chain never runs. Consequence 1: QMetaType::type
 * ("CallerReference") stays UnknownType and QDBusAdaptorConnector::relay fails
 * ("Cannot relay signal ... Type not registered with QtDBus ... CallerReference",
 * notes/RE-CALLERREF.md). Consequence 2 (the real blocker, notes/RE-REGDONE.md
 * §4): libDatabaseAccessManagement.so::CDatabaseAccessManager::
 * initializeDatabase()/generateAECTables() never run, aec.db.sqlite is never
 * created, CApplicationManager::onDatabaseReady(bool) never sets the ready flag
 * [this+0x1cc], and CallerReference::send() (libAEC @0x2320c -> @0x14e58)
 * never sends the delayed reply to the app's onRegisterApplication(ssss)
 * call. The app then watchdogs (~3 min) -> sltStopSession/deallocateBroker/
 * onUnregisterApplication and exits with code 0.
 *
 * Evidence from r12/r13/r14 console logs: the ONLY line this library ever
 * printed was "NAC_AFW_INIT loaded (deferred to exec)". The exec() hook NEVER
 * fired, i.e. ApplicationFwkCore does not call QCoreApplication::exec() (it
 * drives a QEventLoop / custom loop; libNacStreamBridge.so interposes
 * QCoreApplication::sendPostedEvents). `nm -D` confirmed libNacStreamBridge.so
 * does NOT define QCoreApplication::exec, so this is not symbol shadowing.
 *
 * Fix (this round): run the registration DIRECTLY in __attribute__((constructor))
 * as the primary trigger. QMetaType::registerNormalizedType /
 * QMetaType::registerNormalizedTypedef / qDBusRegisterMetaType do NOT require a
 * QCoreApplication instance; the old "must wait until exec()" assumption was
 * wrong. Keep QCoreApplication::exec(), QEventLoop::exec() and
 * QCoreApplication::processEvents() hooks as idempotent fallbacks. Everything
 * is gated by `registration_done` so it runs at most once per process.
 *
 * All 8 shipped extensions are loaded (verified: each exports
 * qt_plugin_instance). Order matters: PersistenceAccessManagement +
 * DatabaseAccessManagement FIRST, so their QObject instances exist when AEC's
 * IDatabaseAccessManagement dependency check and CDatabaseHandler::
 * onDatabasePathAvailable run. libqsqlite.so IS shipped at
 * /usr/lib/qt5/plugins/sqldrivers/libqsqlite.so, and libDatabaseAccessManagement
 * has a /tmp/aec.db.sqlite recovery path, so /tmp (tmpfs, writable) can host
 * the real AEC DB in the RAM-only lane -- no NAND/eMMC writes.
 *
 * Env (parsed by nac_afw_init_env.h, shared with the offline host test):
 *   NAC_AFW_INIT unset/""/1/default/on/yes/true
 *                                   enable and load the default library list
 *   NAC_AFW_INIT=0/off/no/false     disable registration; hooks pass through
 *   NAC_AFW_INIT="/a.so:/b.so"      custom list (absolute paths only)
 *   NAC_AFW_INIT=anything else      invalid: log and use the default list
 *   NAC_AFW_INIT_CTOR=0             skip the constructor path, use hooks only
 *   NAC_AFW_INIT_NOSKIP_INST=1      (default) call qt_plugin_instance at ctor
 *
 * Built -nostdlib against the guest's real libc/libdl (same pattern as
 * nac_dbus_call.c); never linked -z now. Diagnostic only: no guest rootfs
 * writes, no NAND/eMMC/SWL/bootloader/OCOTP changes.
 */
#include "nac_afw_init_env.h"

extern int fprintf(void *, const char *, ...);
extern char *getenv(const char *);
extern char *strchr(const char *, int);
extern void *dlopen(const char *, int);
extern void *dlsym(void *, const char *);
extern const char *dlerror(void);
extern int access(const char *, int);
typedef struct _IO_FILE FILE;
extern FILE *stderr;

#define RTLD_NOW    2
#define RTLD_NOLOAD 4
#define RTLD_GLOBAL 0x100
/* glibc armhf RTLD_NEXT is (void *)-1 (libc-2.18.so do_sym: `cmn r6,#1`).
 * -2 is NOT a sentinel: do_sym treats it as a `struct link_map *` and
 * _dl_lookup_symbol_x faults on `handle + 0x1d0` (ld-2.18.so+0x9eac,
 * fault 0x1ce). That value killed ApplicationFwkCore in the B8 probes;
 * see notes/re/b8-rtld-next-audit-2026-12-06.md. */
#define RTLD_NEXT   ((void *)-1l)

#define F_OK 0
#define W_OK 2

typedef int (*qmetatype_type_fn)(const char *);
typedef int (*qcore_exec_fn)(void);
typedef int (*qeventloop_exec_fn)(void *, int);
typedef void (*process_events_fn)(int);
typedef void (*process_events2_fn)(int, int);
/* QMetaObject::normalizedType(const char*) returns QByteArray by value.  The
 * class is non-trivial, so ARM EABI passes the caller's storage as a hidden
 * first argument (r0) and the type name in r1.  QMetaType::
 * registerNormalizedType(const QByteArray&, Destructor, Constructor, int,
 * QFlags<TypeFlag>, const QMetaObject*) is the public overload at
 * libQt5Core 0x35ea41f4; dlsym returns its vaddr, never a C++ thunk. */
typedef void *(*qnormalized_fn)(void *storage, const char *type);
typedef int (*qregister_callerref_fn)(const void *normalized_type,
                                      void (*destruct)(void *),
                                      void *(*construct)(void *, const void *),
                                      int size, int flags,
                                      const void *meta_object);

static unsigned long cstrlen(const char *s) { unsigned long n = 0; while (s[n]) n++; return n; }

static void cstrncpy(char *d, const char *s, unsigned long n)
{
    unsigned long i;
    for (i = 0; i < n && s[i]; i++) d[i] = s[i];
    if (i < n) d[i] = '\0';
}

static char *next_item(char **cursor)
{
    char *start = *cursor;
    char *sep;
    if (!start || !*start) return 0;
    sep = strchr(start, ':');
    if (sep) {
        *sep = '\0';
        *cursor = sep + 1;
    } else {
        *cursor = start + cstrlen(start);
    }
    return start;
}

/* All 8 shipped extensions. Dependency order: persistence -> database ->
 * AEC/ContentBroker -> rest. Verified present under
 * firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/
 * AppFwk/Core/private/Extensions/.
 */
static const char *DEFAULT_LIBS[] = {
    "/usr/lib/ovip/AppFwk/Core/private/Extensions/libPersistenceAccessManagement.so",
    "/usr/lib/ovip/AppFwk/Core/private/Extensions/libDatabaseAccessManagement.so",
    "/usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so",
    "/usr/lib/ovip/AppFwk/Core/private/Extensions/libContentBrokerManager.so",
    "/usr/lib/ovip/AppFwk/Core/private/Extensions/libAppExecControlBackendPlugin.so",
    "/usr/lib/ovip/AppFwk/Core/private/Extensions/libProfileManager.so",
    "/usr/lib/ovip/AppFwk/Core/private/Extensions/libResetManager.so",
    "/usr/lib/ovip/AppFwk/Core/private/Extensions/libSEMAppFwExtention.so",
    0
};

/* Granular qDBusRegisterMetaType helpers, exact exported .dynsym names.
 * Verified: libAEC.so -> registerApplicationControlServiceTypes @0x1f9fc,
 * registerApplicationManagementServiceTypes @0x1dfb8;
 * libContentBrokerManager.so -> registerContentBrokerMetaTypes @0x1501c,
 * registerControlServiceMetaTypes @0x14f44;
 * libProfileManager.so -> registerProfileMgmtMetaTypes;
 * libResetManager.so -> registerApplicationControlServiceTypes.
 * dlsym is attempted on every handle; missing symbols are silently skipped. */
static const char *REG_FNS[] = {
    "_Z38registerApplicationControlServiceTypesv",
    "_Z41registerApplicationManagementServiceTypesv",
    "_Z30registerContentBrokerMetaTypesv",
    "_Z31registerControlServiceMetaTypesv",
    "_Z28registerProfileMgmtMetaTypesv",
    0
};

static int registration_done;
static void *aec_handle;

static int ends_with(const char *s, const char *suffix)
{
    unsigned long ls, lf, i;
    if (!s || !suffix) return 0;
    ls = cstrlen(s);
    lf = cstrlen(suffix);
    if (lf > ls) return 0;
    for (i = 0; i < lf; i++)
        if (s[ls - lf + i] != suffix[i]) return 0;
    return 1;
}

static void *lookup_symbol(const char *name)
{
    void *p = dlsym((void *)0, name);
    if (!p && aec_handle) p = dlsym(aec_handle, name);
    return p;
}

/* The real AFW boot registers `CallerReference` as a QtDBus metatype from
 * libAEC's plugin ctor (notes/RE-CALLERREF.md §3).  In this lane the ctor
 * object exists but QMetaType::type("CallerReference") stays UnknownType, so
 * QtDBus refuses to relay CApplicationControlService::registerApplication and
 * the app never receives onRegistrationDone - it parks before its HMI/data
 * services exist (the black 2,560-px Internet frame in the prior run).  Run
 * the same registration the shipped ctor runs, with the shipped helper
 * symbols; this is a metatype registration only, no service and no pixels. */
static int register_caller_reference(void)
{
    qmetatype_type_fn qtype;
    qnormalized_fn norm;
    qregister_callerref_fn reg;
    void (*destruct)(void *);
    void *(*construct)(void *, const void *);
    const void *meta;
    unsigned char storage[32];
    int before, after, id, i;

    qtype = (qmetatype_type_fn)lookup_symbol("_ZN8QMetaType4typeEPKc");
    before = qtype ? qtype("CallerReference") : -1;
    if (before >= 0) {
        fprintf(stderr, "NAC_AFW_INIT_CALLERREF already=%d\n", before);
        return before;
    }
    if (!aec_handle) {
        fprintf(stderr, "NAC_AFW_INIT_CALLERREF missing=libAEC_handle\n");
        return -1;
    }
    norm = (qnormalized_fn)lookup_symbol("_ZN11QMetaObject14normalizedTypeEPKc");
    /* Exact exported overload (libQt5Core 0x35ea41f4):
     * registerNormalizedType(QByteArray const&, void(*)(void*),
     *   void*(*)(void*, void const*), int, QFlags, QMetaObject const*).
     * The similarly named PFS3_PKvE overload takes a one-argument
     * constructor and is not the shipped ctor's symbol. */
    reg = (qregister_callerref_fn)lookup_symbol(
        "_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvE"
        "i6QFlagsINS_8TypeFlagEEPK11QMetaObject");
    destruct = (void (*)(void *))dlsym(aec_handle,
        "_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperI15CallerReferenceLb1EE8DestructEPv");
    construct = (void *(*)(void *, const void *))dlsym(aec_handle,
        "_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperI15CallerReferenceLb1EE9ConstructEPvPKv");
    meta = (const void *)dlsym(aec_handle,
        "_ZN15CallerReference16staticMetaObjectE");
    if (!norm || !reg || !destruct || !construct || !meta) {
        fprintf(stderr,
                "NAC_AFW_INIT_CALLERREF missing norm=%d reg=%d destruct=%d "
                "construct=%d meta=%d\n",
                norm != 0, reg != 0, destruct != 0, construct != 0, meta != 0);
        return -1;
    }
    for (i = 0; i < (int)sizeof(storage); i++) storage[i] = 0;
    norm(storage, "CallerReference");
    id = reg(storage, destruct, construct, 0x18, 3, meta);
    after = qtype ? qtype("CallerReference") : -1;
    fprintf(stderr,
            "NAC_AFW_INIT_CALLERREF register=%d before=%d after=%d meta=%p\n",
            id, before, after, meta);
    return after;
}

static void init_one(const char *path, int idx, int total)
{
    void *h;
    void *(*inst)(void);
    qmetatype_type_fn qtype;
    int before, after;
    int r;
    const char *err;

    fprintf(stderr, "NAC_AFW_INIT_LIB i=%d/%d path=%s\n", idx, total, path);

    h = dlopen(path, RTLD_NOW | RTLD_GLOBAL | RTLD_NOLOAD);
    if (!h) h = dlopen(path, RTLD_NOW | RTLD_GLOBAL);
    if (!h) {
        err = dlerror();
        fprintf(stderr, "NAC_AFW_INIT_DLOPEN_FAIL i=%d err=%s\n",
                idx, err ? err : "(null)");
        return;
    }
    fprintf(stderr, "NAC_AFW_INIT_DLOPEN_OK i=%d handle=%p\n", idx, h);
    if (ends_with(path, "libAEC.so")) aec_handle = h;

    /* QMetaType::type("CallerReference") resolves in the global scope once a
     * Qt-linked plugin has been dlopen'ed. Safe before QCoreApplication. */
    qtype = (qmetatype_type_fn)dlsym((void *)0, "_ZN8QMetaType4typeEPKc");
    if (!qtype) qtype = (qmetatype_type_fn)dlsym(h, "_ZN8QMetaType4typeEPKc");
    before = qtype ? qtype("CallerReference") : -1;

    inst = (void *(*)(void))dlsym(h, "qt_plugin_instance");
    if (inst) {
        void *obj = inst();
        /* Loud, greppable marker: proves instantiation of every one of the 8. */
        fprintf(stderr, "NAC_AFW_INIT_INST i=%d/%d lib=%s inst=%p CallerReference %d -> %d\n",
                idx, total, path, obj, before,
                qtype ? qtype("CallerReference") : -1);
    } else {
        fprintf(stderr, "NAC_AFW_INIT_INST_MISSING i=%d err=%s\n",
                idx, "qt_plugin_instance not exported");
    }

    for (r = 0; REG_FNS[r]; r++) {
        void (*fn)(void) = (void (*)(void))dlsym(h, REG_FNS[r]);
        if (fn) {
            fn();
            fprintf(stderr, "NAC_AFW_INIT_REGTYPE i=%d fn=%s -> CallerReference=%d\n",
                    idx, REG_FNS[r], qtype ? qtype("CallerReference") : -1);
        }
    }

    after = qtype ? qtype("CallerReference") : -1;
    fprintf(stderr, "NAC_AFW_INIT_LIB_DONE i=%d/%d CallerReference=%d\n",
            idx, total, after);
}

static void run_registration(const char *trigger)
{
    const char *env;
    char buf[1024];
    char *cursor;
    char *item;
    int i;
    int mode;
    int total = 0;
    int tmp_writable;
    int db_present;

    if (registration_done) return;
    registration_done = 1;                 /* idempotent across ctor + hooks */

    env = getenv("NAC_AFW_INIT");
    mode = nac_afw_init_classify(env);
    if (mode == NAC_AFW_INIT_DISABLED) {
        fprintf(stderr, "NAC_AFW_INIT_DISABLED trigger=%s\n", trigger);
        return;
    }
    if (mode == NAC_AFW_INIT_INVALID) {
        /* A typo must not silently dlopen a bare token; loud fallback. */
        fprintf(stderr, "NAC_AFW_INIT_BAD_VALUE value=%s expected=0|1|default|/abs/path[:/abs/path] fallback=default\n",
                env);
        mode = NAC_AFW_INIT_DEFAULT;
    }

    fprintf(stderr, "NAC_AFW_INIT_BEGIN trigger=%s mode=%s\n", trigger,
            mode == NAC_AFW_INIT_CUSTOM ? "custom" : "default");

    if (mode == NAC_AFW_INIT_DEFAULT) {
        for (i = 0; DEFAULT_LIBS[i]; i++) total++;
        for (i = 0; DEFAULT_LIBS[i]; i++)
            init_one(DEFAULT_LIBS[i], i + 1, total);
    } else {
        /* custom colon-separated list; count the valid paths first so i/N is
         * meaningful, then load only absolute paths. */
        char tmp[1024];
        char *c2;
        cstrncpy(tmp, env, sizeof(tmp) - 1);
        tmp[sizeof(tmp) - 1] = '\0';
        c2 = tmp;
        while ((item = next_item(&c2)) != 0)
            if (nac_afw_init_item_is_abs_path(item)) total++;

        cstrncpy(buf, env, sizeof(buf) - 1);
        buf[sizeof(buf) - 1] = '\0';
        cursor = buf;
        i = 0;
        while ((item = next_item(&cursor)) != 0) {
            if (!nac_afw_init_item_is_abs_path(item)) {
                fprintf(stderr, "NAC_AFW_INIT_BAD_ITEM value=%s (not an absolute path)\n",
                        item);
                continue;
            }
            i++;
            init_one(item, i, total);
        }
    }

    /* The shipped ctor's CallerReference registration is the remaining
     * relay precondition for onRegisterApplication; verify it explicitly. */
    register_caller_reference();

    /* Proof markers for the native AEC DB path (RAM-only /tmp, no NAND). */
    tmp_writable = (access("/tmp", W_OK) == 0);
    db_present = (access("/tmp/aec.db.sqlite", F_OK) == 0);
    fprintf(stderr, "NAC_AFW_INIT_AEC_DB path=/tmp/aec.db.sqlite present=%d tmp_writable=%d\n",
            db_present, tmp_writable);
    fprintf(stderr, "NAC_AFW_INIT_END trigger=%s libs=%d\n", trigger, total);
}

/* ---- Fallback triggers (all idempotent; ctor is primary) ------------------ */

/* QCoreApplication::exec() - kept for compatibility, but note r12/r13/r14
 * proved this hook never fires in ApplicationFwkCore. */
int _ZN16QCoreApplication4execEv(void)
{
    static qcore_exec_fn real_exec;
    run_registration("QCoreApplication::exec");
    if (!real_exec)
        real_exec = (qcore_exec_fn)dlsym(RTLD_NEXT, "_ZN16QCoreApplication4execEv");
    if (!real_exec) return 0;
    return real_exec();
}

/* QEventLoop::exec(QFlags<ProcessEventsFlag>) - the loop ApplicationFwkCore
 * actually appears to drive. NOT hooked by libNacStreamBridge.so (verified). */
int _ZN10QEventLoop4execE6QFlagsINS_17ProcessEventsFlagEE(void *self, int flags)
{
    static qeventloop_exec_fn real_exec;
    run_registration("QEventLoop::exec");
    if (!real_exec)
        real_exec = (qeventloop_exec_fn)dlsym(RTLD_NEXT,
            "_ZN10QEventLoop4execE6QFlagsINS_17ProcessEventsFlagEE");
    if (!real_exec) return 0;
    return real_exec(self, flags);
}

/* QCoreApplication::processEvents(flags) and (flags, maxTime). Deliberately
 * NOT hooking sendPostedEvents: libNacStreamBridge.so already interposes that
 * symbol and a duplicate definition would be a preload-order conflict. */
void _ZN16QCoreApplication13processEventsE6QFlagsIN10QEventLoop17ProcessEventsFlagEE(int flags)
{
    static process_events_fn real_pe;
    run_registration("QCoreApplication::processEvents");
    if (!real_pe)
        real_pe = (process_events_fn)dlsym(RTLD_NEXT,
            "_ZN16QCoreApplication13processEventsE6QFlagsIN10QEventLoop17ProcessEventsFlagEE");
    if (real_pe) real_pe(flags);
}

void _ZN16QCoreApplication13processEventsE6QFlagsIN10QEventLoop17ProcessEventsFlagEEi(int flags, int maxtime)
{
    static process_events2_fn real_pe;
    run_registration("QCoreApplication::processEvents(flags,maxtime)");
    if (!real_pe)
        real_pe = (process_events2_fn)dlsym(RTLD_NEXT,
            "_ZN16QCoreApplication13processEventsE6QFlagsIN10QEventLoop17ProcessEventsFlagEEi");
    if (real_pe) real_pe(flags, maxtime);
}

/* NOTE: do NOT re-add a QMetaType::type(const char*) interposer. It killed
 * ApplicationFwkCore at startup in r11 (QMetaType::type is called during early
 * Qt static init, before dlsym(RTLD_NEXT) is safe). Registration is now ctor +
 * the four loop/exec hooks above only. */

__attribute__((constructor)) static void nac_afw_init_ctor(void)
{
    const char *skip = getenv("NAC_AFW_INIT_CTOR");

    fprintf(stderr, "NAC_AFW_INIT_CTOR_BEGIN\n");
    if (skip && skip[0] == '0') {
        fprintf(stderr, "NAC_AFW_INIT_CTOR_SKIPPED env=NAC_AFW_INIT_CTOR=0\n");
        return;
    }
    /* PRIMARY trigger. QMetaType / qDBusRegisterMetaType do not need a
     * QCoreApplication; the old "defer to exec()" assumption was wrong and is
     * the reason r12/r13/r14 only ever printed the "loaded" line. */
    run_registration("constructor");
    fprintf(stderr, "NAC_AFW_INIT_CTOR_END\n");
}
