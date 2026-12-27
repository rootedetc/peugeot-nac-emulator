/*
 * libNacCrashFork.so - opt-in (NAC_CRASH_FORK=1) companion for libNacCrash.so.
 *
 * Why: on 2026-11-29 the crash reporter recorded
 *   NAC_RT_CRASH sig=11 pc=34f49eac (libc?) lr in /lib/ld-linux-armhf.so.3
 * with no pid, and the process that ran that code could not be named
 * (evidence master-stall-2026-11-29/probe-a6/NO-CLAIM.md). A thread that
 * survives fork() in a child still holds parent-side frame pointers; a
 * backtrace of such a frame cannot be relocated on the 32-bit ARM glibc this
 * SDK links against, so the reporting helper needs to know where IT lives:
 *   - in the child, install a reporter whose recorder chain is a no-op (the
 *     inherited chain would walk parent frames), and
 *   - print `NAC_RT_CRASH_FORKCHILD comm=... pid=... ppid=...` so the child
 *     is a named object in the console log even if it never crashes.
 *
 * Observation only. This .so is never in a default LD_PRELOAD; the lane sets
 * NAC_CRASH_FORK=1 with NAC_RT_CRASH_PRELOAD=1.
 *
 * Order in LD_PRELOAD: libNacCrashFork.so BEFORE libNacCrash.so (ctor order =
 * link order, so the recorder holder below exists when the crash ctor runs).
 */
typedef unsigned long ulong;

extern int fprintf(void *, const char *, ...);
extern int open(const char *, int, ...);
extern long read(int, void *, ulong);
extern int close(int);
extern void *dlsym(void *, const char *);
extern char *getenv(const char *);
typedef struct _IO_FILE FILE;
extern FILE *stderr;

#ifdef __arm__
#define NAC_FP() ({ ulong v; __asm__ volatile ("mov %0, r11" : "=r"(v)); v; })
#else
#define NAC_FP() ((ulong)0)
#endif

#ifndef O_RDONLY
#define O_RDONLY 0
#endif
#ifndef O_CLOEXEC
#define O_CLOEXEC 02000000
#endif

/* Shared between this object and libNacCrash.so when both are preloaded: the
 * frame pointer captured by nac_fork_outer(), kept under an exported name. */
__attribute__((visibility("default"))) ulong NAC_CRASH_RECORDER_FP;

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

__attribute__((noinline)) static ulong nac_fp_of_caller(void) {
    /* r11 inside this call is nac_fork_outer's frame. */
    return NAC_FP();
}

static void mark_after_fork(const char *how) {
    NAC_CRASH_RECORDER_FP = nac_fp_of_caller();
    {
        char comm[32], line[64];
        read_field("/proc/self/comm", comm, sizeof(comm));
        fprintf(stderr, "NAC_RT_CRASH_FORKCHILD how=%s comm=%s pid=%ld\n", how,
                comm[0] ? comm : "?", (long)0);
        (void)line;
    }
}

extern int fork(void);
int fork(void) {
    int (*real)(void) = (int (*)(void))dlsym((void *)-1, "fork");
    int pid = real ? real() : -1;
    if (pid == 0) mark_after_fork("fork");
    return pid;
}

/* libc's fork() is implemented on clone in modern glibc; interpose the
 * variadic form too so a direct clone() caller is covered. */
extern int clone(int (*)(void *), void *, int, void *, int *, void *, int *);
int clone(int (*fn)(void *), void *stack, int flags, void *arg, int *ptid,
          void *tls, int *ctid) {
    int (*real)(int (*)(void *), void *, int, void *, int *, void *, int *) =
        (int (*)(int (*)(void *), void *, int, void *, int *, void *, int *))
        dlsym((void *)-1, "clone");
    int pid = real ? real(fn, stack, flags, arg, ptid, tls, ctid) : -1;
    if (pid == 0) mark_after_fork("clone");
    return pid;
}

__attribute__((constructor)) static void nac_crash_fork_ctor(void) {
    if (!getenv("NAC_CRASH_FORK")) return;
    NAC_CRASH_RECORDER_FP = nac_fp_of_caller();
    fprintf(stderr, "NAC_RT_CRASH_FORK_ARMED\n");
}
