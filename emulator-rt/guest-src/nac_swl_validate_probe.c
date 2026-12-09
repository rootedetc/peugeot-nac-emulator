/* nac_swl_validate_probe.c - opt-in guest helper for the P2 SWL verifier question.
 *
 * WHY  (notes/re/swl-verifier-2026-12-07.md §6.3, §7 option A, §10 U2/U7/U3)
 *   The stock SWL update verifier lives behind `SwlProdValidateMedia(mediaPath)`
 *   in /usr/lib/libswlprodext.so (sha256 545d7574...). Statically we know the
 *   whole call graph and every failure branch, but not WHICH branch the official
 *   package hits first: the on-target PSA RootCA is provably absent from the SD
 *   image (§4.3) and the official MediaVersion.ini content does not match its
 *   own detached digest (§5). U7 ("which §6.3 row fires first") is exactly the
 *   question one runtime call answers, and it also settles U2 (is the secure
 *   time key populated, i.e. does F3 short-circuit before CMS?) and sharpens U3
 *   (1.0.2k vs 4.1.1 divergence at the CMS content step).
 *
 * WHAT THIS HELPER IS, AND IS NOT
 *   It is a DRIVER, not verifier code: it dlopen()s the SHIPPED library, dlsym()s
 *   the SHIPPED export and calls it ONCE with a path we hand it. It never writes
 *   a firmware/SWL byte (the package tree is mounted read-only by the run
 *   script), never patches anything, and its own output is prefixed
 *   `NAC_SWL_`/`pExt`-wrapped so stock text and helper text can never be
 *   confused in a readout. Its numeric return is HELPER output, not a stock exit
 *   code (§6.4: the stock verifier has no exit-code oracle).
 *
 *   The shipped library's own one-line verdicts (`MediaHeader verification
 *   status = %d`, `CN (expected:%s) validation status=%d`) go through
 *   SwlProdPrintOnUART(), which is printf() + fflush() on THIS process's stdout.
 *   The detailed branch lines (`SWL:PDXT: ...`, `[SecuIF] ...`) are DLT user
 *   macros whose packet writers SpmLogPlibEtc / LogCtx may be NULL until the
 *   service layer calls dlsOpenDLT(); they can therefore be dropped. The helper
 *   reports both facts separately instead of pretending one implies the other.
 *
 * OPT-IN
 *   NAC_SWL_VALIDATE_PROBE=1     enable; the run script refuses NAC_RT_MODE=any
 *                                unless this is set and the .so was packed.
 *   NAC_SWL_MEDIA_PATH=<dir>     the SWL package directory. Default
 *                                /media/swl-pkg/001315031692686757.
 *   NAC_SWL_CALLS=<1..3>         how many times to call the verifier (default 1;
 *                                a second call is only ever a control for
 *                                one-shot init effects, and is reported as such).
 *   NAC_SWL_DLT_PROBE=0          skip the optional dlopen("libdlt.so") attempt.
 *
 * MARKERS (parsed by tools/swl_validate_readout.py; keep the format stable)
 *   NAC_SWL_HELPER_BUILD_END file=<p> note=<n>   (last line: stdout is held
 *                                                until here, so the shipped
 *                                                text sits in its own block)
 *   NAC_SWL_HELPER_LOAD pid=<n> media=<path> calls=<n> lib=<p> libabi=<a>
 *   NAC_SWL_HELPER_FILE path=<p> video=readable|not-readable
 *   NAC_SWL_HELPER_DLT state=opened|not-open|skipped reason=<text>
 *   NAC_SWL_HELPER_DLOPEN path=<p> ok=1|0 err=<text>
 *   NAC_SWL_HELPER_DLSYM name=<s> ok=1|0 err=<text>
 *   NAC_SWL_HELPER_CALL_BEGIN index=<n>
 *   NAC_SWL_HELPER_CALL index=<n> rc=<n> rc_hex=0x<..> ok=<1|0>
 *   NAC_SWL_HELPER_EXIT calls_done=<n> any_ok=<1|0> vehicle_tested=false installable=false
 *
 * Build: emulator-rt/guest-src/build_swl_validate_probe.sh (zig, -nostdlib,
 * glibc 2.18 ABI, same pattern as nac_mms_mock.c / nac_nav_open_spy.c).
 * The shipped library itself is never linked: it is only ever dlopen()ed at
 * run time, so a missing firmware tree still builds this helper.
 */
extern long write(int, const void *, unsigned long);
extern int printf(const char *, ...);

/* SwlCtx stand-in (retry4d). libswlprodext.so has an undefined data symbol
 * `SwlCtx` that only the swl-manager EXECUTABLE defines: 20 bytes, the DLT
 * context it registers with dlt_register_context(SwlCtx, ..., "SwLoading
 * context") (decomp/swl-manager.c:66). Every reference to it in the shipped
 * library is `dlt_user_log_write_start(&SwlCtx, ...)` (decomp/libswlprodext.c)
 * -- it is the logging context, never verifier state. A standalone driver has
 * no daemon to inherit it from, so without this definition dlopen(RTLD_NOW)
 * fails with "undefined symbol: SwlCtx" before SwlProdValidateMedia runs.
 * The object is zeroed (an unregistered context): DLT detail lines stay
 * invisible exactly as they already are in this helper, and the verifier's
 * own logic is untouched. Its size must stay 20 to match the stock object. */
__attribute__((visibility("default"))) unsigned char SwlCtx[20];
extern void *stdout;
extern int snprintf(char *, unsigned long, const char *, ...);
extern int fflush(void *);
extern void *dlopen(const char *, int);
extern void *dlsym(void *, const char *);
extern char *dlerror(void);
extern int getpid(void);
extern char *getenv(const char *);
extern int access(const char *, int);
extern void exit(int);

#define RTLD_NOW 2
#define RTLD_GLOBAL 0x100
#define NULL ((void *)0)

int main(int argc, char **argv);

/* Startup for a -nostdlib executable on the guest glibc 2.18 (same shape as
 * emulator-rt/guest-src/runtime.h, kept local so this file stays self-contained
 * for the host syntax check). The ARM dynamic loader lands on _start with the
 * stack holding argc, argv...; __libc_start_main then runs main(). */
extern void __libc_start_main(int (*)(int, char **), int, char **, void *,
                              void *, void *, void *) __attribute__((noreturn));
__attribute__((used, noreturn)) void nac_swl_start(long *stack) {
    __libc_start_main(main, (int)stack[0], (char **)(stack + 1),
                      NULL, NULL, NULL, stack);
}
__attribute__((naked, noreturn)) void _start(void) {
    __asm__ volatile("mov r0, sp\n" "b nac_swl_start\n");
}

#define DEFAULT_LIB "/usr/lib/libswlprodext.so"
#define DEFAULT_MEDIA "/media/swl-pkg/001315031692686757"
/* An S/MIME signed MediaVersion the stock verifier definitely reads: used only
 * for the F0 pre-flight check (can we even open what we are about to point the
 * verifier at?) so a mount/layout mistake is caught before the call. */
#define MEDIA_VERSION_REL "/MediaHeader/MediaVersion.ini"

typedef unsigned int (*ValidateFn)(const char *);


static const char *env_or(const char *name, const char *fallback)
{
    char *v = getenv(name);
    return (v != NULL && v[0] != 0) ? v : fallback;
}

static int env_int(const char *name, int fallback, int lo, int hi)
{
    char *v = getenv(name);
    int n = 0;
    if (v == NULL || v[0] == 0) {
        return fallback;
    }
    while (*v >= '0' && *v <= '9') {
        n = n * 10 + (*v - '0');
        if (n > hi) {
            return fallback;
        }
        v++;
    }
    if (*v != 0 || n < lo) {
        return fallback;
    }
    return n;
}

int main(int argc, char **argv)
{
    const char *lib = DEFAULT_LIB;
    const char *media;
    char version_path[512];
    void *handle;
    void *sym;
    ValidateFn validate;
    int calls;
    int i;
    int done = 0;
    int any_ok = 0;
    (void)argc;
    (void)argv;

    if (getenv("NAC_SWL_VALIDATE_PROBE") == NULL ||
        getenv("NAC_SWL_VALIDATE_PROBE")[0] != '1') {
        printf("NAC_SWL_PROBE_DISABLED probe=0 action=skip "
               "(set NAC_SWL_VALIDATE_PROBE=1)\n");
        fflush(stdout);
        return 3;   /* exit 3: not enabled, also used for a missing dependency */
    }

    media = env_or("NAC_SWL_MEDIA_PATH", DEFAULT_MEDIA);
    calls = env_int("NAC_SWL_CALLS", 1, 1, 3);
    snprintf(version_path, sizeof version_path, "%s%s", media, MEDIA_VERSION_REL);

    printf("NAC_SWL_HELPER_LOAD pid=%d media=%s calls=%d lib=%s libabi=glibc2.18\n",
           getpid(), media, calls, lib);
    printf("NAC_SWL_HELPER_FILE path=%s video=%s\n", version_path,
           access(version_path, 0) == 0 ? "readable" : "not-readable");
    fflush(stdout);

    /* OPTIONAL, EXPLICITLY UNPROVEN: try to make the DLT detail lines visible.
     * The detailed branch lines (SWL:PDXT / [SecuIF]) are dlt_user_log_write_*
     * macros: each one writes into the caller's packet buffer and no-ops (or
     * depends on global state the service plane normally sets) when the daemon
     * connection is not open. In libswlprodext the DLT connection belongs to
     * the process that owns it (swl-manager registers it at its own startup);
     * this helper's library .init only calls __gmon_start__, so the state is
     * whatever libdlt defaults to inside OUR process.
     * dlsOpenDLT() is a best-effort attempt to initialise that client. It is
     * NOT proven to turn the packet macros on (UNVERIFIED until a run shows the
     * SWL:PDXT lines), and the helper never treats its success as a verdict.
     * Its ONLY role is to keep "line absent because nobody opened DLT" from
     * being read as "branch not reached". */
    if (env_or("NAC_SWL_DLT_PROBE", "1")[0] != '0') {
        void *dlt = dlopen("libdlt.so.2", RTLD_NOW | RTLD_GLOBAL);
        if (dlt == NULL) {
            dlt = dlopen("libdlt.so", RTLD_NOW | RTLD_GLOBAL);
        }
        if (dlt == NULL) {
            char *e = dlerror();
            printf("NAC_SWL_HELPER_DLT state=not-open reason=dlopen-dlt-failed\n");
            (void)e;
        } else {
            typedef int (*DltOpenFn)(void);
            DltOpenFn dlt_open = (DltOpenFn)dlsym(dlt, "dlsOpenDLT");
            int registered = 0;
            if (dlsym(dlt, "dlt_register_app") != NULL &&
                dlsym(dlt, "dlt_register_context_ll_ts") != NULL) {
                registered = 1;
            }
            if (dlt_open == NULL) {
                printf("NAC_SWL_HELPER_DLT state=not-open reason=dlsOpenDLT-absent "
                       "lib=libdlt.osymregistered=%d\n", registered);
            } else {
                int rc = dlt_open();
                printf("NAC_SWL_HELPER_DLT state=opened reason=dlsOpenDLT rc=%d "
                       "lib=libdlt.osymregistered=%d proven=0\n", rc, registered);
            }
        }
        fflush(stdout);
    } else {
        printf("NAC_SWL_HELPER_DLT state=skipped reason=NAC_SWL_DLT_PROBE=0\n");
    }

    handle = dlopen(lib, RTLD_NOW | RTLD_GLOBAL);
    if (handle == NULL) {
        char *e = dlerror();
        printf("NAC_SWL_HELPER_DLOPEN path=%s ok=0 err=%s\n", lib, e ? e : "unknown");
        fflush(stdout);
        return 3;
    }
    printf("NAC_SWL_HELPER_DLOPEN path=%s ok=1 err=none\n", lib);
    fflush(stdout);

    sym = dlsym(handle, "SwlProdValidateMedia");
    if (sym == NULL) {
        char *e = dlerror();
        printf("NAC_SWL_HELPER_DLSYM name=SwlProdValidateMedia ok=0 err=%s\n",
               e ? e : "unknown");
        fflush(stdout);
        return 3;
    }
    printf("NAC_SWL_HELPER_DLSYM name=SwlProdValidateMedia ok=1 err=none\n");
    fflush(stdout);

    /* The export takes `char *`; the C prototype here is const for our own
     * call sites only, never for the shipped code. */
    validate = (ValidateFn)sym;

    for (i = 1; i <= calls; i++) {
        unsigned int rc;
        printf("NAC_SWL_HELPER_CALL_BEGIN index=%d\n", i);
        fflush(stdout);
        rc = validate(media);
        done++;
        any_ok = any_ok || (rc == 1u);
        printf("NAC_SWL_HELPER_CALL index=%d rc=%u rc_hex=0x%08x ok=%d\n",
               i, rc, rc, rc == 1u ? 1 : 0);
        fflush(stdout);
    }

    printf("NAC_SWL_HELPER_EXIT calls_done=%d any_ok=%d vehicle_tested=false "
           "installable=false installability_verified=false\n",
           done, any_ok);
    /* stdout is deliberately held (block buffered, this process never calls
     * setvbuf) so the shipped verifier's own printf output - the
     * `pExt:`-wrapped SwlProdPrintOnUART verdict lines - reaches the console in
     * ONE block, immediately after this marker. The readout can then slice the
     * stock block out of the log by this line instead of guessing where stock
     * text ends and helper text begins. */
    printf("NAC_SWL_HELPER_BUILD_END file=%s note=stdout-held-until-exit\n",
           version_path);
    fflush(stdout);
    return any_ok ? 0 : 1;
}
