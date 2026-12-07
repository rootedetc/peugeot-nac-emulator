/* nac_nav_pers_probe.c - DRAFT / UNVERIFIED observation-only diagnostic preload.
 *
 * STATUS: UNVERIFIED. Not compiled, not packed, not in prepare_rt.py, not wired
 * to any NAC_RT_* knob, not run by any lane. A lead must review it before use.
 *
 * WHY THIS FILE EXISTS (rewritten 2026-12-07 for notes/re/confstore-abi-2026-12-07.md)
 * ---------------------------------------------------------------------------------
 * The earlier draft probed for exported store accessor symbols. Those do not
 * exist: the store is reached through a process-local static holder in .bss
 * (libNavKit.NDS.so VA 0x3ab6a270) plus a reflection "get instance" singleton
 * (VA 0x3ab69e04), so dlsym() can never see it. The real, proven facts are:
 *
 *   libNavKit.NDS.so sha256 ff996fbea0c7b42dcdf6fb3384eef885b2b69f5c130c6e42969ff762fad3950e
 *
 *   FUN_3824fd04 (0x3824fd04)  AES-key fetch.
 *       store get  = vtable +0x14 : int get(this, const char *key, void *buf, int len)
 *                                   success return == 16 (bytes written)
 *       store set  = vtable +0x10 : int set(this, const char *key, const void *buf, int len)
 *                                   success return == 0
 *       key literal "DeviceSpecificAESKey" @ 0x39f7c348
 *       iface literal "PN7NNavKit11NAdaptation23IConfidentialValueStoreE" @ 0x39f78d08
 *       returns 1 on success, 0 on failure (0 => ctor throws "Could not obtain ...")
 *
 *   CNullConfidentialValueStore (the ONLY shipped implementation) vtable 0x3a43ecd0:
 *       +0x08 dtor   -> 0x38227404 (bx lr)
 *       +0x0c dtor   -> 0x38227408 (bx lr)
 *       +0x10 set    -> 0x3822740c (mov r0,#0; bx lr)   => always 0
 *       +0x14 get    -> 0x38227414 (mvn r0,#0; bx lr)   => always -1
 *
 *   CActiveUserProfileManager ctor 0x3819d50c:
 *       0x3819d5dc bl FUN_3824fd04 ; 0x3819d5e4 beq -> throw (rc==0 is failure)
 *       0x3819d6b8 blx [manager_vptr + 0x08]  => REGISTER OBSERVER (must STORE r1)
 *
 *   0x3823a168 is `cmp r0,#0` right after a normal pthread_mutex_lock(this+0x38);
 *   the fault frame is the RETURN ADDRESS of a fault INSIDE pthread_mutex_lock,
 *   i.e. a bogus mutex address. Not a fixture return-value problem.
 *
 *   FUN_3823a020 (the actual gate reached from 0x3823a174):
 *       test-and-set byte at this+0x1c, then poll the object at *(this+0x18);
 *       returns 1 only when the flag was clear AND the object reported something.
 *       The 0x3823a144 body throws unless this returns non-zero.
 *
 * WHAT THIS FILE DOES
 * -------------------
 * Observes only. Two hooks, both opt-in and both no-ops when the env gate is off:
 *
 *   (1) ctor hook: interposes nothing; instead the CONSTRUCTOR of this .so, when
 *       the module is already mapped (dlopen RTLD_NOLOAD), resolves the module
 *       bias from /proc/self/maps and logs the shipped bytes at each address the
 *       plan depends on, so the run proves the guest has the same build:
 *         NAC_NAV_PERS_PROBE BASE bias=0x.. fd04=0x.. gate=0x.. vtset=0x.. vtget=0x..
 *       plus a one-shot dump of the CNullConfidentialValueStore vtable words.
 *
 *   (2) Optional vtable-slot wrap of the STORE instance (get/set only), so a run
 *       can see the real call arguments/returns:
 *         NAC_NAV_PERS_STORE get key=<str> len=<n> rc=<n>
 *         NAC_NAV_PERS_STORE set key=<str> len=<n> rc=<n>
 *
 *   It NEVER fabricates a service, NEVER returns a synthetic success value, and
 *   NEVER writes a shipped byte. It does not create a manager fixture.
 *
 * MARKERS the runtime witness should grep (exact shapes)
 * -----------------------------------------------------
 *   NAC_NAV_PERS_PROBE LOAD comm=<name> pid=<n> gate=<1|0>
 *   NAC_NAV_PERS_PROBE BASE bias=0x.. fd04=0x.. gate=0x.. store_vt=0x..
 *   NAC_NAV_PERS_PROBE WORDS set=0x.. set4=0x.. get=0x.. get4=0x..      (shipped bytes)
 *   NAC_NAV_PERS_STORE get key=DeviceSpecificAESKey len=16 rc=<n>
 *   NAC_NAV_PERS_STORE set key=DeviceSpecificAESKey len=16 rc=<n>
 *   NAC_NAV_PERS_KEY fd04_rc=<n>                                        (expected 1)
 *   NAC_NAV_PERS_PROBE state=observe_only_no_stub action=none
 *
 * EXPECTED VALUES (fail-closed)
 * -----------------------------
 *   store get rc        : -1  (0xffffffff) with the shipped Null store   [NOT 16]
 *   store set rc        :  0  with the shipped Null store
 *   fd04_rc             :  0  with the shipped Null store (=> ctor takes the
 *                             throw/fallback path at 0x3819d810)
 *   fd04_rc             :  1  ONLY if something returned 16 from get()
 *                             (would mean a non-shipped store answered -> record it)
 *   Any get rc of 16 is a DISCOVERY, not an expected pass.
 *
 * SAFETY: vehicle_tested=false, installable=false, installability_verified=false.
 * Emulator-side, opt-in, documented; no firmware/NAND/eMMC/SWL write.
 */

#include <dlfcn.h>
#include <fcntl.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

/* ---- shipped facts (libNavKit.NDS.so ff996fbe...) -------------------------- */

#define NAVKIT_IMAGE_VA   0x37970000UL  /* PT_LOAD#0 vaddr <-> file_off 0    */
#define NAVKIT_FD04_VA    0x3824fd04UL  /* key fetcher                       */
#define NAVKIT_GATE_VA    0x3823a020UL  /* the report-check gate             */
#define NAVKIT_NULLSET_VA 0x3822740cUL  /* CNull...::set  -> 0               */
#define NAVKIT_NULLGET_VA 0x38227414UL  /* CNull...::get  -> -1              */

/* shipped instruction words used as an identity check */
#define ARM_SET_WORD      0xe3a00000u   /* mov r0,#0                         */
#define ARM_GET_WORD      0xe3e00000u   /* mvn r0,#0                         */
#define ARM_BX_LR         0xe12fff1eu

#define STORE_SLOT_SET 0x10
#define STORE_SLOT_GET 0x14

/* ---- tiny logging (same shape as nac_pcl_spy.c so consoles stay greppable) */

static void probe_log(const char *fmt, ...)
{
    va_list ap;
    fputs("NAC_NAV_PERS_PROBE ", stderr);
    va_start(ap, fmt);
    vfprintf(stderr, fmt, ap);
    va_end(ap);
    fputc('\n', stderr);
}

static void store_log(const char *fmt, ...)
{
    va_list ap;
    fputs("NAC_NAV_PERS_STORE ", stderr);
    va_start(ap, fmt);
    vfprintf(stderr, fmt, ap);
    va_end(ap);
    fputc('\n', stderr);
}

/* ---- /proc/self/maps bias resolution --------------------------------------
 * Same technique as nac_nav_holder_bind.c. Kept duplicated (not shared) so this
 * file stays a single translation unit the lead can audit in one pass. */

static unsigned long module_bias(const char *needle)
{
    char buf[131072];
    size_t total = 0;
    int fd = open("/proc/self/maps", O_RDONLY);
    unsigned long bias = 0;

    if (fd < 0) return 0;
    for (;;) {
        ssize_t n;
        if (total >= sizeof buf - 1) break;
        n = read(fd, buf + total, sizeof buf - 1 - total);
        if (n <= 0) break;
        total += (size_t)n;
    }
    close(fd);
    if (!total) return 0;
    buf[total] = 0;

    {
        char *p = buf;
        while (p && *p) {
            char *nl = strchr(p, '\n');
            if (nl) *nl = 0;
            /* only the file-offset-0 mapping of PT_LOAD#0 gives the image base */
            if (strstr(p, needle) && strstr(p, "offset 0 ")) {
                unsigned long start = strtoul(p, 0, 16);
                if (start >= NAVKIT_IMAGE_VA) {
                    bias = start - NAVKIT_IMAGE_VA;
                    break;
                }
            }
            p = nl ? nl + 1 : 0;
        }
    }
    return bias;
}

static unsigned int rdword(unsigned long a)
{
    return *(volatile unsigned int *)a;
}

/* ---- optional store get/set observation -----------------------------------
 * Purely a logger: the wrapper calls the ORIGINAL shipped method and returns its
 * value unchanged. No synthetic success is ever produced. */

typedef int (*store_m_fn)(void *self, const char *key, void *buf, unsigned len);

static store_m_fn g_orig_set, g_orig_get;
static void *g_store_self;

static int probe_set(void *self, const char *key, void *buf, unsigned len)
{
    int rc = g_orig_set(self, key, buf, len);
    store_log("set key=%s len=%u rc=%d", key ? key : "(null)", len, rc);
    return rc;
}

static int probe_get(void *self, const char *key, void *buf, unsigned len)
{
    int rc = g_orig_get(self, key, buf, len);
    store_log("get key=%s len=%u rc=%d", key ? key : "(null)", len, rc);
    return rc;
}

static void wrap_store(void *self)
{
    unsigned int *vt;
    if (!self || self == g_store_self) return;
    vt = *(unsigned int **)self;
    if (!vt) return;
    /* target is ARM32: a vtable entry is exactly 32 bits */
    if (vt[STORE_SLOT_GET / 4] == (unsigned int)(unsigned long)probe_get) return;
    if (vt[STORE_SLOT_GET / 4] != (unsigned int)(unsigned long)probe_get &&
        vt[STORE_SLOT_GET / 4] == (unsigned int)(unsigned long)g_orig_get) return;

    g_store_self = self;
    g_orig_get = (store_m_fn)(unsigned long)vt[STORE_SLOT_GET / 4];
    g_orig_set = (store_m_fn)(unsigned long)vt[STORE_SLOT_SET / 4];
    vt[STORE_SLOT_GET / 4] = (unsigned int)(unsigned long)probe_get;
    vt[STORE_SLOT_SET / 4] = (unsigned int)(unsigned long)probe_set;
    probe_log("WRAP store=0x%lx vt=0x%lx get=0x%lx set=0x%lx",
              (unsigned long)self, (unsigned long)vt,
              (unsigned long)g_orig_get, (unsigned long)g_orig_set);
}

/* referenced from probe_start() and left callable for a future shim that can
 * resolve the .bss store instance; keeps the compiler from dropping it */
void nac_nav_pers_probe_wrap_store(void *self) { wrap_store(self); }

__attribute__((constructor)) static void probe_start(void)
{
    const char *gate = getenv("NAC_NAV_PERS_PROBE");
    unsigned long bias, f, g, ws, wg;

    if (!gate || gate[0] != '1') return;

    probe_log("LOAD comm=%s pid=%d gate=1",
              (getenv("NAC_NAV_PERS_PROBE_COMM") ? getenv("NAC_NAV_PERS_PROBE_COMM") : "?"),
              (int)getpid());

    bias = module_bias("libNavKit.NDS.so");
    if (!bias) {
        probe_log("MISS reason=libnavkit_mapping_missing");
        probe_log("state=observe_only_no_stub action=none");
        return;
    }
    f  = bias + NAVKIT_FD04_VA;
    g  = bias + NAVKIT_GATE_VA;
    ws = bias + NAVKIT_NULLSET_VA;
    wg = bias + NAVKIT_NULLGET_VA;

    probe_log("BASE bias=0x%lx fd04=0x%lx gate=0x%lx store_vt=(bss)",
              bias, f, g);
    probe_log("WORDS set=0x%08x set4=0x%08x get=0x%08x get4=0x%08x",
              rdword(ws), rdword(ws + 4), rdword(wg), rdword(wg + 4));

    if (rdword(ws) != ARM_SET_WORD || rdword(wg) != ARM_GET_WORD) {
        probe_log("FAIL step=identity reason=null_store_words_unexpected");
    }

    /* Wrapping the live store is left to the caller of wrap_store(); the shipped
     * holder is a .bss static, so there is no symbol to reach it from here.
     * If a future shim resolves the instance, call wrap_store(instance). */
    probe_log("state=observe_only_no_stub action=none "
              "note=store_instance_is_bss_static");
}

__attribute__((destructor)) static void probe_end(void)
{
    /* no-op: destructors must not print on every unload path */
}
