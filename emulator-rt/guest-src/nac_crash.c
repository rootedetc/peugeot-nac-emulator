/*
 * libNacCrash.so - tiny, always-built SIGSEGV/SIGABRT/SIGBUS reporter for the
 * real app processes in the diagnostic lane (and, on the explicit
 * NAC_RT_CRASH_PRELOAD=1 opt-in, the combined HMI for the HOME exit-139
 * PC/LR capture).
 *
 * The stream bridge also carries a crash reporter, but the shared
 * rt.cpio.gz is often rebuilt with NAC_RT_MINIMAL=1 (which compiles that
 * reporter out), and stock libGAL installs its own SIGSEGV handler later.
 * This helper therefore:
 *   - installs a reporter in the constructor,
 *   - re-installs it at eglCreateWindowSurface time (after libGAL/Qt have
 *     installed their handlers; it chains to the bridge's egl hook through
 *     RTLD_NEXT), and
 *   - prints the faulting PC/LR/SP, fault address, mapped library and - since
 *     2026-12-01 - WHO crashed and from where:
 *
 *   NAC_RT_CRASH sig=11 comm=<name> pid=<n> ppid=<n> tid=<n> pc=... lr=...
 *                 sp=... fp=... fault=...
 *   NAC_RT_CRASH pc_sym=... in /usr/lib/... | pc in ... (base ...)
 *   NAC_RT_CRASH_LR sym=... in ...
 *   NAC_RT_CRASH_STACK n=<i> fp=... pc=... : <sym> in <lib> | unmapped
 *
 * `comm=`/`pid=`/`ppid=` make a crash report attributable. Before 2026-12-01
 * the marker named no pid, so the ld.so SIGSEGV seen on the master stall could
 * not be tied to any process (evidence master-stall-2026-11-29/probe-a6/
 * NO-CLAIM.md, "which pid does the crash reporter name? None"). `tid=` (added
 * 2026-12-06 for the HOME exit-139 capture) answers GUI-vs-pool thread: on
 * Linux tid == pid is the main thread; otherwise it is a manager/worker thread.
 *
 * Observation only: no shipped file is touched; _exit(128+sig) after print.
 * Preload order: libNacCrash.so FIRST, then libNacStreamBridge.so, so the egl
 * hook chains crash -> bridge -> real.
 *
 * B8 helper: libNacCrashFork.so (guest-src/nac_crash_fork.c) interposes
 * fork/clone so a support process inherits a handler that knows where IT
 * lives; it is never a default preload.
 */
typedef unsigned long ulong;
typedef unsigned int uint;

extern int fprintf(void *, const char *, ...);
extern int snprintf(char *, ulong, const char *, ...);
extern ulong write(int, const void *, ulong);
extern int open(const char *, int, ...);
extern long read(int, void *, ulong);
extern int close(int);
extern void _exit(int);
extern char *getenv(const char *);
/* ARM EABI has no gettid() wrapper in this libc (glibc 2.18); __NR_gettid is
 * 224. The signal handler calls it only to name the faulting thread. */
extern long syscall(long, ...);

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

#ifndef O_RDONLY
#define O_RDONLY 0
#endif
#ifndef O_CLOEXEC
#define O_CLOEXEC 02000000
#endif

static char altstack[65536];
static int (*real_sigaction)(int, const struct sigaction_abi *, void *);
static int (*real_dladdr)(const void *, struct Dl_info *);

/* First whitespace-separated field of <path>, terminated. */
static void read_field(const char *path, char *out, ulong cap) {
    int fd; long n; ulong i;
    out[0] = 0;
    fd = open(path, O_RDONLY | O_CLOEXEC);
    if (fd < 0) return;
    n = read(fd, out, cap - 1);
    close(fd);
    if (n <= 0) { out[0] = 0; return; }
    out[n] = 0;
    for (i = 0; out[i]; ++i) {
        char c = out[i];
        if (c == '\n' || c == ' ' || c == '\t') { out[i] = 0; break; }
    }
}

/* Field <want> (1-based) of /proc/self/stat; comm may contain spaces. */
static void read_stat_field(int want, char *out, ulong cap) {
    char line[512];
    int fd = open("/proc/self/stat", O_RDONLY | O_CLOEXEC);
    long got;
    int f = 0, k, j = 0;
    out[0] = 0;
    if (fd < 0) return;
    got = read(fd, line, sizeof(line) - 1);
    close(fd);
    if (got <= 0) return;
    line[got] = 0;
    k = -1;
    if (want > 1) {
        /* Field 2 is parenthesized comm, which may contain spaces or ')'. */
        for (k = (int)got - 1; k >= 0 && line[k] != ')'; --k) {}
        if (k < 0 || want < 3) return;
        f = 1;
        for (++k; k < (int)got; ++k)
            if (line[k] == ' ' && ++f == want - 1) break;
    }
    if (f != want - 1) return;
    for (k = k + 1; k < (int)got && j < (int)cap - 1 && line[k] != ' ' &&
                    line[k] != '\n'; ++k)
        out[j++] = line[k];
    out[j] = 0;
}

static void install_handlers(void);

static void crash_handler(int sig, void *si, void *uc) {
    ulong *u = (ulong *)uc;
    ulong pc = u[23];   /* uc_mcontext.arm_pc  (offset 92) */
    ulong lr = u[22];   /* uc_mcontext.arm_lr  (offset 88) */
    ulong sp = u[21];   /* uc_mcontext.arm_sp  (offset 84) */
    ulong fa = u[25];   /* uc_mcontext.fault_address (offset 100) */
    ulong fp = u[19];   /* uc_mcontext.arm_fp  (offset 76) */
    struct Dl_info info;
    char buf[768];
    char comm[32], pid[16], ppid[16];
    const char *tag;
    long tid;
    int n, i;
    /* Preserve registers even if libc or the dynamic loader is the fault site.
     * ARM Linux ucontext has five header words, then trap/error/mask, r0..r15. */
    char raw[] = "NAC_CRASH_RAW pc=00000000 lr=00000000 sp=00000000 fp=00000000 fault=00000000\n";
    ulong values[] = {pc, lr, sp, fp, fa};
    int k = 0;
    for (i = 0; i < 5; ++i) {
        while (raw[k++] != '=') {}
        for (int shift = 28; shift >= 0; shift -= 4)
            raw[k++] = "0123456789abcdef"[(values[i] >> shift) & 15];
    }
    write(2, raw, sizeof(raw) - 1);
    (void)si;
    read_field("/proc/self/comm", comm, sizeof(comm));
    read_stat_field(1, pid, sizeof(pid));
    read_stat_field(4, ppid, sizeof(ppid));
    tid = syscall(224 /* __NR_gettid */);
    n = snprintf(buf, sizeof(buf),
                 "NAC_RT_CRASH sig=%d comm=%s pid=%s ppid=%s tid=%ld pc=%08lx "
                 "lr=%08lx sp=%08lx fp=%08lx fault=%08lx",
                 sig, comm[0] ? comm : "?", pid[0] ? pid : "?",
                 ppid[0] ? ppid : "?", tid, pc, lr, sp, fp, fa);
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
    /* Bounded frame-pointer walk. Each frame is bounds-checked against this
     * thread's stack and every pc goes through dladdr, so a wild chain prints
     * "unmapped" instead of following garbage. */
    if (n > 0) write(2, buf, (ulong)n);
    if (fp && fp > sp && fp < sp + 0x800000) {
        ulong cur = fp;
        for (i = 0; i < 12 && cur && cur > sp && cur < sp + 0x800000; ++i) {
            ulong *fr = (ulong *)cur;
            ulong ret = fr[1];
            ulong nx = fr[0];
            if (!ret) break;
            n = snprintf(buf, sizeof(buf), "NAC_RT_CRASH_STACK n=%d fp=%08lx pc=%08lx",
                         i, cur, ret - 4);
            if (n > 0 && real_dladdr && real_dladdr((void *)(ret - 4), &info)) {
                if (info.dli_sname)
                    n += snprintf(buf + n, sizeof(buf) - (ulong)n, " : %s+0x%lx in %s\n",
                                  info.dli_sname, (ret - 4) - (ulong)info.dli_saddr,
                                  info.dli_fname);
                else if (info.dli_fname)
                    n += snprintf(buf + n, sizeof(buf) - (ulong)n, " : in %s\n",
                                  info.dli_fname);
                else
                    n += snprintf(buf + n, sizeof(buf) - (ulong)n, " : unmapped\n");
            }
            if (n > 0) write(2, buf, (ulong)n);
            if (nx <= cur) break;
            cur = nx;
        }
    }
    tag = getenv("NAC_CRASH_TAG");
    if (tag && tag[0]) {
        n = snprintf(buf, sizeof(buf), "NAC_RT_CRASH_TAG tag=%s pid=%s\n", tag,
                     pid[0] ? pid : "?");
        if (n > 0) write(2, buf, (ulong)n);
    }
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

/* uifwk::utils::installBacktracer() is the HMI's own SIGSEGV handler install
 * (libHMIUtils 0x37552e54 -> Backtracer::getInstance 0x375531fc, singleton ctor
 * 0x37553128). Runtime run apps-run1 showed the stock framework frames
 * (libHMIUtils.so.1[0x37552ecc]/[0x375530cc]) instead of this report, so the
 * HMI calls it after the last eglCreateWindowSurface re-arm. Interpose the
 * entry point, run the stock install, then re-arm this reporter so the fault
 * PC/LR/tid is captured instead of the stock frame list. */
extern void nac_crash_install_backtracer(void);
void nac_crash_install_backtracer(void)
    __asm__("_ZN5uifwk5utils17installBacktracerEv");
void nac_crash_install_backtracer(void)
{
    static void (*real)(void);
    if (!real)
        real = (void (*)(void))dlsym(NEXT, "_ZN5uifwk5utils17installBacktracerEv");
    if (real) real();
    install_handlers();
}

__attribute__((constructor)) static void nac_crash_ctor(void) {
    struct stack_abi st;
    char comm[32];
    st.ss_sp = altstack;
    st.ss_flags = 0;
    st.ss_size = sizeof(altstack);
    sigaltstack(&st, 0);
    install_handlers();
    read_field("/proc/self/comm", comm, sizeof(comm));
    fprintf(stderr, "NAC_RT_CRASH_HANDLER_ARMED comm=%s\n", comm[0] ? comm : "?");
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

/* Diagnostic preload only. Observe the installed disposition at the real
 * swap boundary, before any input. Preserve maps outside signal context. */
static void nac_climate_crash_snapshot(void) {
    static int saved;
    struct sigaction_abi current;
    if (!real_sigaction || real_sigaction(11, 0, &current)) return;
    fprintf(stderr, "NAC_CLIMATE_SIGSEGV handler=%p ours=%d flags=%x tid=%ld\n",
            current.handler, current.handler == crash_handler, current.flags, syscall(224));
    /* The Climate library replaces the constructor's SIGSEGV disposition.
     * Only the diagnostic preload invokes this hook on the Climate lane. */
    if (current.handler != crash_handler) install_handlers();
    if (saved++) return;
    int fd = open("/proc/self/maps", O_RDONLY | O_CLOEXEC);
    if (fd < 0) return;
    char data[4096];
    long n;
    while ((n = read(fd, data, sizeof(data))) > 0) write(2, data, (ulong)n);
    close(fd);
}

/* Keep the opt-in fault observer independent of the bridge build. */
extern int strcmp(const char *, const char *);
unsigned eglSwapBuffers(void *display, void *surface) {
    static unsigned (*next_swap)(void *, void *);
    static int samples;
    if (!next_swap) next_swap = dlsym(NEXT, "eglSwapBuffers");
    if (samples < 3) {
        const char *unit = getenv("NAC_RT_APP_UNIT");
        if (unit && !strcmp(unit, "climate")) nac_climate_crash_snapshot();
        ++samples;
    }
    return next_swap ? next_swap(display, surface) : 0;
}
