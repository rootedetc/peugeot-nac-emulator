/* Opt-in output guard for the shipped persistence getFilePath trap.
 *
 * Why: CPersistence::CKey::getFilePath(char**, unsigned int*, int*) is read by
 * its callers as "always fills all three out-slots". The shipped Settings path
 * (notes/UPSTREAM-WATCH-2026-12-12.md §1.2) leaves some of them uninitialised
 * on its early-return paths, so the caller consumes stale stack bytes: on this
 * firmware that surfaced as a Settings crash from uninitialised char* output
 * buffers. This shim zeroes every out-slot before forwarding to the real
 * implementation, so a partially-filling implementation degrades to a
 * deterministic empty answer instead of stale data.
 *
 * Forward-only: the real implementation still runs and its return value is
 * passed through unchanged; only uninitialised output is cleaned up. Nothing
 * is preloaded unless the run opts in (NAC_RT_CKEY_GUARD=1), and with the gate
 * off the interposer is a pure pass-through.
 *
 * Marker: NAC_CKEY_GUARD (bounded: first hit, then one line per 4096).
 */
extern void *dlsym(void *, const char *);
extern char *getenv(const char *);
extern int fprintf(void *, const char *, ...);
extern void *stderr;

/* glibc armhf RTLD_NEXT is (void *)-1 (libc-2.18.so do_sym: `cmn r6,#1`),
 * same handle the B8 audit pinned for nac_afw_init.c. */
#define RTLD_NEXT ((void *)-1l)

int _ZN12CPersistence4CKey11getFilePathEPPcPjPi(char **path, unsigned int *size,
                                                int *handle);

static unsigned int ckey_hits;

static int ckey_gate_on(void)
{
    static int gate = -1;
    if (gate < 0) {
        const char *env = getenv("NAC_RT_CKEY_GUARD");
        gate = (env && env[0] == '1');
    }
    return gate;
}

int _ZN12CPersistence4CKey11getFilePathEPPcPjPi(char **path, unsigned int *size,
                                                int *handle)
{
    if (ckey_gate_on()) {
        if (path) *path = (char *)0;
        if (size) *size = 0;
        if (handle) *handle = -1;
        ckey_hits++;
        if (ckey_hits == 1 || (ckey_hits % 4096U) == 0)
            fprintf(stderr, "NAC_CKEY_GUARD hits=%u\n", ckey_hits);
    }
    {
        typedef int (*getFilePathFn)(char **, unsigned int *, int *);
        static getFilePathFn real;
        if (!real)
            real = (getFilePathFn)dlsym((void *)-1l,
                                        "_ZN12CPersistence4CKey11getFilePathEPPcPjPi");
        if (!real) return 0;
        return real(path, size, handle);
    }
}
