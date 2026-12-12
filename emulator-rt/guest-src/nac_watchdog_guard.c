/*
 * libNacWatchdogGuard.so - opt-in (NAC_RT_WATCHDOG_GUARD=1) LD_PRELOAD guard
 * against cross-process watchdog kills, plus an opt-in
 * (NAC_RT_TIMEOUT_SCALE) integer multiplier for the resolved
 * ScreenInformation::setTimeout / DistriDog::start hooks.
 *
 * Why (UPSTREAM-WATCH 2026-12-12 §1.2, mxtpasontop/psa_NAC-emulator): the
 * stock DistriDog watchdog in libZoneManagement kills peer processes with
 * SIGKILL/SIGTERM/SIGABRT when a LUC start looks wedged; under TCG a slow
 * boot looks wedged and the kill lands mid-app-load, which is unrecoverable
 * for the HMI master. The guard refuses those cross-process kills with
 * EPERM (kill() of self and every other signal still pass through).
 *
 * Honest label: this is a kill()-call interposer, not a firmware patch. The
 * mangled ScreenInformation::setTimeout / DistriDog::start interposers only
 * rescale their integer argument when NAC_RT_TIMEOUT_SCALE is an integer > 1;
 * with the default (unset or 1) they resolve the real symbol and forward
 * unchanged, so the shim is a no-op for timeouts unless asked.
 *
 * Markers (stderr of the preloaded process, bounded at 64 lines):
 *   NAC_WATCHDOG_GUARD armed=1 scale=N
 *   NAC_WATCHDOG_GUARD_REFUSED pid=... sig=...
 */
#define RTLD_NEXT ((void *)-1l)

extern void *dlsym(void *, const char *);
extern char *getenv(const char *);
extern long strtol(const char *, char **, int);
extern int getpid(void);
extern long write(int, const void *, unsigned long);
extern int snprintf(char *, unsigned long, const char *, ...);
extern long syscall(long, ...);

#define SIGKILL_N 9
#define SIGABRT_N 6
#define SIGTERM_N 15
#define EPERM_N 13

/* errno access: glibc (guest) uses __errno_location(); the host functional
 * test compiles the same source on Darwin, where errno lives in __error(). */
#if defined(__APPLE__) && defined(__MACH__)
extern int *__error(void);
#define nac_errno_loc() (__error())
#else
extern int *__errno_location(void);
#define nac_errno_loc() (__errno_location())
#endif

#define GUARD_MAX_REFUSED_LOGS 64

static int refused_lines;   /* bounded log counter */

static int guard_enabled(void)
{
    static int cached = -1;
    if (cached < 0) {
        const char *e = getenv("NAC_RT_WATCHDOG_GUARD");
        cached = (e && e[0] == '1' && e[1] == '\0') ? 1 : 0;
    }
    return cached;
}

static int timeout_scale(void)
{
    static int cached = -1;
    if (cached < 0) {
        const char *e = getenv("NAC_RT_TIMEOUT_SCALE");
        long v = e ? strtol(e, 0, 10) : 1;
        if (v < 1) v = 1;
        if (v > 1000) v = 1000;
        cached = (int)v;
    }
    return cached;
}

static void emit(const char *b, int n)
{
    if (n <= 0) return;
    (void)write(2, b, (unsigned long)n);
}

/* Refuse cross-process watchdog kills. pid == getpid() (a process killing
 * itself) and every other signal still go to the real kill().
 *
 * The real kill is resolved lazily (only on the forward path) and guarded
 * against dlsym(RTLD_NEXT, "kill") returning this interposer itself (that is
 * what dyld does under a flat namespace); the fallback is the raw syscall.
 * kill is __NR_kill 37 on ARM EABI Linux and SYS_kill 37 on Darwin. */
int kill(int pid, int sig)
{
    if (guard_enabled() && pid != getpid() &&
        (sig == SIGKILL_N || sig == SIGABRT_N || sig == SIGTERM_N)) {
        if (refused_lines < GUARD_MAX_REFUSED_LOGS) {
            char b[96];
            int n = snprintf(b, sizeof b,
                             "NAC_WATCHDOG_GUARD_REFUSED pid=%d sig=%d\n",
                             pid, sig);
            emit(b, n);
            refused_lines++;
        }
        if (nac_errno_loc())
            *nac_errno_loc() = EPERM_N;
        return -1;
    }
    {
        int (*real)(int, int) = (int (*)(int, int))dlsym(RTLD_NEXT, "kill");
        if (real && real != (int (*)(int, int))kill)
            return real(pid, sig);
        return (int)syscall(37L, (long)pid, (long)sig);
    }
}

/* Opt-in timeout scaling: scale the first integer argument of the resolved
 * ScreenInformation::setTimeout / DistriDog::start symbols. With the default
 * NAC_RT_TIMEOUT_SCALE (unset or 1) these forward unchanged. If the real
 * symbol cannot be resolved the call is dropped with a one-line marker
 * (fail closed: no guessed argument, no guessed signature). */
static void scale_forward1(const char *sym, void *self, int ms)
{
    void (*real)(void *, int) =
        (void (*)(void *, int))dlsym(RTLD_NEXT, sym);
    if (!real) {
        char b[128];
        int n = snprintf(b, sizeof b,
                         "NAC_WATCHDOG_GUARD missing_symbol %s\n", sym);
        emit(b, n);
        return;
    }
    {
        long scaled = (long)ms * (long)timeout_scale();
        if (scaled > 2147483647L) scaled = 2147483647L;
        if (scaled < 0) scaled = 0;
        real(self, (int)scaled);
    }
}

void nac_guard_ScreenInformation_setTimeout(void *self, int ms)
    __asm__("_ZN18ScreenInformation9setTimeoutEi");
void nac_guard_ScreenInformation_setTimeout(void *self, int ms)
{
    scale_forward1("_ZN18ScreenInformation9setTimeoutEi", self, ms);
}

void nac_guard_DistriDog_start(void *self, int ms)
    __asm__("_ZN9DistriDog5startEi");
void nac_guard_DistriDog_start(void *self, int ms)
{
    scale_forward1("_ZN9DistriDog5startEi", self, ms);
}

void nac_guard_DistriDog_start0(void *self)
    __asm__("_ZN9DistriDog5startEv");
void nac_guard_DistriDog_start0(void *self)
{
    /* No integer argument to scale: forward unchanged, once, with a marker. */
    void (*real)(void *) = (void (*)(void *))dlsym(RTLD_NEXT,
                                                   "_ZN9DistriDog5startEv");
    char b[96];
    int n = snprintf(b, sizeof b, "NAC_WATCHDOG_GUARD start0 self=%p\n", self);
    emit(b, n);
    if (real) real(self);
}

__attribute__((constructor)) static void nac_watchdog_guard_ctor(void)
{
    if (!guard_enabled()) return;
    {
        char b[96];
        int n = snprintf(b, sizeof b, "NAC_WATCHDOG_GUARD armed=1 scale=%d\n",
                         timeout_scale());
        emit(b, n);
    }
}
