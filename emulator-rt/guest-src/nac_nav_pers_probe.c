/* nac_nav_pers_probe.c - DRAFT / UNVERIFIED diagnostic preload (never built, packed or run).
 *
 * WHY THIS EXISTS
 * ---------------
 * notes/re/nav-cpersistence-32-2026-12-07.md §6 shows that the nav blocker is
 * NOT "CPersistence error -32" (that is PCL's "not initialized" status, emitted
 * by GenKit) but the IConfidentialValueStore / IActiveUserProfileManager
 * contract in libNavKit.NDS.so:
 *
 *   FUN_3824fd04 (0x3824fd04)  fetches the 16-byte DeviceSpecificAESKey from the
 *                              store: slot +0x14 get(...) must return exactly 16,
 *                              slot +0x10 set(...) must return 0; it never throws.
 *   0x3823a168                 is reached only when a *stand-in* is force-bound
 *                              into the manager holder; the previous fixture
 *                              returned 0 from every slot, and this site raises
 *                              an exception right after the lock it takes.
 *
 * We do not yet know (U1 in the note) which slot is called with which arguments
 * and what a "success" return is. This preload therefore *observes only*: it
 * interposes the exported store/manager functions IF the library exports them,
 * logs call index + arguments + return value, and always forwards to the real
 * implementation. It never fabricates a service and never writes shipped bytes.
 *
 * STATUS: UNVERIFIED. Not compiled into emulator-rt/guest/, not in
 * prepare_rt.py, not wired to any NAC_RT_* knob, not referenced by any lane.
 * A lead must (a) confirm the symbol list below against the shipped library
 * (`nm -D --defined-only libNavKit.NDS.so` inside the guest, or readelf on the
 * extracted copy), (b) build it with the guest toolchain like the neighbouring
 * build_*.sh scripts, (c) add the knob to tools/qemu_rt3.py's NAC_RT_* whitelist
 * and to emulator-rt/guest/nac-tile-diag-env.sh, and only then run it.
 *
 * If the store API is not exported as a symbol (very likely: the holder is a
 * static in .bss reached through NKEServiceHolder<T>::get()), then the correct
 * instrument is the existing maps-resolving shim (nac_nav_holder_bind.c) with
 * an added per-slot log in its fixture_stub, not this file. Keep that in mind:
 * this file is the cheaper hypothesis, the holder-bind change is the fallback.
 *
 * SAFETY: vehicle_tested=false, installable=false, installability_verified=false.
 * Emulator-side, opt-in, documented; no firmware/NAND/eMMC/SWL write.
 */

#include <dlfcn.h>
#include <stdarg.h>
#include <stdio.h>

/* ---- tiny logging (same shape as nac_pcl_spy.c so consoles stay greppable) ---- */

static int g_logged;

static void probe_log(const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    fputs("NAC_NAV_PERS_PROBE ", stderr);
    vfprintf(stderr, fmt, ap);
    fputc('\n', stderr);
    va_end(ap);
    g_logged = 1;
}

/* ---- observed API surface ---------------------------------------------------
 *
 * These signatures are the ones implied by the decompiled/disassembled call
 * sites in the note (§2, §3) and MUST be re-verified against the shipped
 * headers or symbol table before this file is trusted:
 *
 *   store->vtable[+0x14] : int get (void *self, const char *key, void *buf, unsigned len)
 *   store->vtable[+0x10] : int set (void *self, const char *key, const void *buf, unsigned len)
 *   store->vtable[+0x0c] : int remove(void *self, const char *key)
 *
 * The vtable is per-instance; we cannot wrap it from a symbol interposer unless
 * the accessor is exported. The exported accessors we *hope* for are the
 * reflection-registry lookups used by FUN_3824fd04 at 0x3823b4d4 / 0x382288f8.
 * Probe them, and just report what is present.
 */

typedef void *(*get_instance_fn)(const char *mangled_iface);

static const char *k_store_iface = "PN7NNavKit11NAdaptation23IConfidentialValueStoreE";
static const char *k_key = "DeviceSpecificAESKey";

/* The two candidate accessor names. Plausible only; the probe reports whether
 * either resolves, which is itself the first useful fact for U1. */
static const char *k_store_accessors[] = {
    "_ZN13NKEServiceHolderIN7NNavKit11NAdaptation23IConfidentialValueStoreEE3getEv",
    "_ZN13NKEServiceHolderIN7NNavKit11NAdaptation23IConfidentialValueStoreEE3setEPS2_",
};

__attribute__((constructor)) static void probe_start(void)
{
    unsigned i;
    void *self = dlopen("libNavKit.NDS.so", RTLD_NOLOAD | RTLD_NOW);

    probe_log("load self=%p store_iface=%s key=%s", self, k_store_iface, k_key);
    for (i = 0; i < sizeof(k_store_accessors) / sizeof(k_store_accessors[0]); i++) {
        void *p = self ? dlsym(self, k_store_accessors[i]) : NULL;
        probe_log("symbol %s -> %p", k_store_accessors[i], p);
    }
    /* Next step once a slot is recovered: wrap the per-instance vtable entry
     * (replace the word at store+slot with a logging trampoline that calls the
     * saved original), and print
     *   slot, key, len, return value
     * for both the key fetch and the observer-registration call that currently
     * faults at 0x3823a168. Do not ship a stand-in that returns 0 for every
     * slot: nav-holder-run4 shows it drives the exception path. */
    probe_log("state=observe_only_no_stub action=none");
}

__attribute__((destructor)) static void probe_end(void)
{
    probe_log("end logged=%d", g_logged);
}
