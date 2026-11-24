/*
 * libNacCrash.so - tiny, always-built SIGSEGV/SIGABRT/SIGBUS reporter for the
 * real app processes in the diagnostic lane.
 *
 * The stream bridge also carries a crash reporter, but the shared
 * rt.cpio.gz is often rebuilt with NAC_RT_MINIMAL=1 (which compiles that
 * reporter out), and stock libGAL installs its own SIGSEGV handler later.
 * This helper therefore:
 *   - installs a reporter in the constructor,
 *   - re-installs it at eglCreateWindowSurface time (after libGAL/Qt have
 *     installed their handlers; it chains to the bridge's egl hook through
 *     RTLD_NEXT), and
 *   - prints the faulting PC/LR/SP, fault address and mapped library.
 *
 *   NAC_RT_CRASH sig=11 pc=... lr=... sp=... fault=...
 *   NAC_RT_CRASH pc_sym=... in /usr/lib/...
 *
 * Observation only: no shipped file is touched; _exit(128+sig) after print.
 * Preload order: libNacCrash.so FIRST, then libNacStreamBridge.so, so the egl
 * hook chains crash -> bridge -> real.
 */
typedef unsigned long ulong;
typedef unsigned int uint;

extern int fprintf(void *, const char *, ...);
extern int snprintf(char *, ulong, const char *, ...);
extern ulong write(int, const void *, ulong);
extern void _exit(int);

struct Dl_info { const char *dli_fname; void *dli_fbase; const char *dli_sname; void *dli_saddr; };
extern int dladdr(const void *, struct Dl_info *);

typedef struct _IO_FILE FILE;
extern FILE *stderr;

struct sigaction_abi {
    void *handler;
    ulong mask[32];
    int flags;
    void *restorer;
};
struct stack_abi { void *ss_sp; int ss_flags; ulong ss_size; };
extern int sigaltstack(const struct stack_abi *, void *);
extern void *dlsym(void *, const char *);
#define NEXT ((void *)-1)

static char altstack[65536];
static int (*real_sigaction)(int, const struct sigaction_abi *, void *);
static int (*real_dladdr)(const void *, struct Dl_info *);

static void crash_handler(int sig, void *si, void *uc) {
    ulong *u = (ulong *)uc;
    ulong pc = u[23];   /* uc_mcontext.arm_pc  (offset 92) */
    ulong lr = u[22];   /* uc_mcontext.arm_lr  (offset 88) */
    ulong sp = u[21];   /* uc_mcontext.arm_sp  (offset 84) */
    ulong fa = u[25];   /* uc_mcontext.fault_address (offset 100) */
    struct Dl_info info;
    char buf[640];
    int n;
    (void)si;
    n = snprintf(buf, sizeof(buf),
                 "NAC_RT_CRASH sig=%d pc=%08lx lr=%08lx sp=%08lx fault=%08lx",
                 sig, pc, lr, sp, fa);
    if (n > 0 && real_dladdr && real_dladdr((void *)pc, &info)) {
        if (info.dli_sname)
            n += snprintf(buf + n, sizeof(buf) - (ulong)n, " pc_sym=%s+0x%lx in %s\n",
                          info.dli_sname, pc - (ulong)info.dli_saddr, info.dli_fname);
        else if (info.dli_fname)
            n += snprintf(buf + n, sizeof(buf) - (ulong)n, " pc in %s (base %p)\n",
                          info.dli_fname, info.dli_fbase);
    } else if (n > 0) {
        n += snprintf(buf + n, sizeof(buf) - (ulong)n, " pc_sym=unknown\n");
    }
    if (n > 0 && real_dladdr && real_dladdr((void *)lr, &info)) {
        if (info.dli_sname)
            n += snprintf(buf + n, sizeof(buf) - (ulong)n,
                          "NAC_RT_CRASH_LR sym=%s+0x%lx in %s\n",
                          info.dli_sname, lr - (ulong)info.dli_saddr, info.dli_fname);
        else if (info.dli_fname)
            n += snprintf(buf + n, sizeof(buf) - (ulong)n,
                          "NAC_RT_CRASH_LR in %s (base %p)\n",
                          info.dli_fname, info.dli_fbase);
    }
    if (n > 0) write(2, buf, (ulong)n);
    _exit(128 + sig);
}

static void install_handlers(void) {
    struct sigaction_abi sa;
    int i;
    if (!real_sigaction) real_sigaction = (int (*)(int, const struct sigaction_abi *, void *))
        dlsym(NEXT, "sigaction");
    if (!real_dladdr) real_dladdr = (int (*)(const void *, struct Dl_info *))dlsym(NEXT, "dladdr");
    if (!real_sigaction) return;
    sa.handler = crash_handler;
    for (i = 0; i < 32; ++i) sa.mask[i] = 0;
    sa.flags = 4 /* SA_SIGINFO */ | 0x08000000 /* SA_ONSTACK */;
    sa.restorer = 0;
    real_sigaction(11 /* SIGSEGV */, &sa, 0);
    real_sigaction(6 /* SIGABRT */, &sa, 0);
    real_sigaction(7 /* SIGBUS */, &sa, 0);
}

__attribute__((constructor)) static void nac_crash_ctor(void) {
    struct stack_abi st;
    st.ss_sp = altstack;
    st.ss_flags = 0;
    st.ss_size = sizeof(altstack);
    sigaltstack(&st, 0);
    install_handlers();
    fprintf(stderr, "NAC_RT_CRASH_HANDLER_ARMED\n");
}

/* Chain to the bridge's/real eglCreateWindowSurface, then re-install the
 * reporter (libGAL installs its handler between app start and the first
 * surface). Signature: EGLSurface eglCreateWindowSurface(EGLDisplay,
 * EGLConfig, EGLNativeWindowType, const EGLint *). */
extern unsigned eglCreateWindowSurface(void *, void *, void *, const int *);
unsigned eglCreateWindowSurface(void *dpy, void *cfg, void *win, const int *attribs) {
    static unsigned (*real)(void *, void *, void *, const int *);
    unsigned surface;
    if (!real) real = (unsigned (*)(void *, void *, void *, const int *))
        dlsym(NEXT, "eglCreateWindowSurface");
    surface = real ? real(dpy, cfg, win, attribs) : 0;
    install_handlers();
    return surface;
}
