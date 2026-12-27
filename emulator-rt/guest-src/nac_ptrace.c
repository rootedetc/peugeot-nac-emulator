/* ARM EABI Linux guest crash observer. No host or guest headers needed. */
extern int fork(void), execve(const char *, char *const[], char *const[]);
extern void _exit(int) __attribute__((noreturn));
extern int waitpid(int, int *, int), kill(int, int), *__errno_location(void);
extern long ptrace(int, ...);
extern char *getenv(const char *);
extern void *fopen(const char *, const char *);
extern int fclose(void *), fprintf(void *, const char *, ...);
extern char *fgets(char *, int, void *);
extern int snprintf(char *, unsigned, const char *, ...);
extern int sscanf(const char *, const char *, ...);
extern void *stderr;

enum {
    TRACEME = 0, CONT = 7, GETREGS = 12,
    SETOPTIONS = 0x4200, GETSIGINFO = 0x4202,
    TRACECLONE = 8, TRACEEXEC = 16, EXITKILL = 0x100000,
    WALL = 0x40000000,
};

static long trace(int req, int pid, unsigned data)
{
    return ptrace(req, pid, (void *)0, (void *)data);
}

static void report(int pid)
{
    unsigned regs[18], info[32];
    char file[64], line[4096], pc_map[1024] = "-", lr_map[1024] = "-";
    unsigned pc, lr, pc_off = 0, lr_off = 0;
    void *maps;

    if (ptrace(GETREGS, pid, (void *)0, regs) < 0) {
        fprintf(stderr, "NAC_PTRACE_ERROR GETREGS tid=%d errno=%d\n",
                pid, *__errno_location());
        return;
    }
    pc = regs[15] & ~1u;
    lr = regs[14] & ~1u;
    snprintf(file, sizeof file, "/proc/%d/maps", pid);
    maps = fopen(file, "r");
    if (maps) {
        int dump = getenv("NAC_PTRACE_MAPS") != (void *)0;
        while (fgets(line, sizeof line, maps)) {
            unsigned lo, hi, off;
            int path_at = 0;
            if (dump)
                fprintf(stderr, "NAC_PTRACE_MAP tid=%d %s", pid, line);
            if (sscanf(line, "%x-%x %*s %x %*s %*s %n",
                       &lo, &hi, &off, &path_at) != 3 || !path_at)
                continue;
            char *path = line + path_at, *p = path;
            while (*p && *p != '\n') ++p;
            *p = 0;
            if (pc >= lo && pc < hi) {
                pc_off = pc - lo + off;
                snprintf(pc_map, sizeof pc_map, "%s", *path ? path : "[anonymous]");
            }
            if (lr >= lo && lr < hi) {
                lr_off = lr - lo + off;
                snprintf(lr_map, sizeof lr_map, "%s", *path ? path : "[anonymous]");
            }
        }
        fclose(maps);
    }
    char fault[32] = "unknown";
    /* ARM siginfo_t: si_signo, si_errno, si_code, then si_addr for faults. */
    if (ptrace(GETSIGINFO, pid, (void *)0, info) == 0 && (int)info[2] > 0)
        snprintf(fault, sizeof fault, "0x%08x", info[3]);
    fprintf(stderr, "NAC_PTRACE_CRASH pc=0x%08x lr=0x%08x sp=0x%08x fault=%s "
            "pc_map=%s+0x%x lr_map=%s+0x%x tid=%d\n",
            regs[15], regs[14], regs[13], fault, pc_map, pc_off, lr_map, lr_off, pid);
    fprintf(stderr, "NAC_PTRACE_REGS r0=%08x r1=%08x r2=%08x r3=%08x "
            "r4=%08x r5=%08x r6=%08x r7=%08x r8=%08x r9=%08x "
            "r10=%08x r11=%08x r12=%08x cpsr=%08x\n",
            regs[0], regs[1], regs[2], regs[3], regs[4], regs[5], regs[6],
            regs[7], regs[8], regs[9], regs[10], regs[11], regs[12], regs[16]);
}

int nac_main(int argc, char **argv, char **envp)
{
    int root, pid, status, rc = 125, stopping = 0;
    if (argc < 2) {
        fprintf(stderr, "usage: nac_ptrace /path/to/app [args...]\n");
        return 2;
    }
    root = fork();
    if (root < 0) {
        fprintf(stderr, "NAC_PTRACE_ERROR fork errno=%d\n", *__errno_location());
        return 125;
    }
    if (!root) {
        if (trace(TRACEME, 0, 0) < 0) {
            fprintf(stderr, "NAC_PTRACE_ERROR TRACEME errno=%d\n", *__errno_location());
            _exit(125);
        }
        execve(argv[1], argv + 1, envp);
        fprintf(stderr, "NAC_PTRACE_ERROR exec %s errno=%d\n", argv[1], *__errno_location());
        _exit(127);
    }
    for (;;) {
        pid = waitpid(root, &status, 0);
        if (pid >= 0 || *__errno_location() != 4) break;
    }
    if (pid < 0) goto failed;
    if ((status & 0xff) != 0x7f)
        return (status & 127) ? 128 + (status & 127) : status >> 8;
    if (trace(SETOPTIONS, root, TRACECLONE | TRACEEXEC | EXITKILL) < 0) {
        /* EXITKILL was added in 3.8, but some vendor kernels omit it. */
        if (trace(SETOPTIONS, root, TRACECLONE | TRACEEXEC) < 0) goto failed;
        fprintf(stderr, "NAC_PTRACE_WARNING EXITKILL unavailable\n");
    }
    fprintf(stderr, "NAC_PTRACE_START pid=%d app=%s\n", root, argv[1]);
    if (trace(CONT, root, 0) < 0) goto failed;
    for (;;) {
        pid = waitpid(-1, &status, WALL);
        if (pid < 0) {
            if (*__errno_location() == 4) continue;
            if (*__errno_location() == 10) return rc;
            goto failed;
        }
        if ((status & 0xff) != 0x7f) {
            if (pid == root && !stopping)
                rc = (status & 127) ? 128 + (status & 127) : status >> 8;
            continue;
        }
        int sig = (status >> 8) & 255;
        if (sig == 11 && !stopping) {
            report(pid);
            if (getenv("NAC_PTRACE_STOP_ON_CRASH")) {
                /* Opt-in: report only the first fault, then terminate. */
                stopping = 1;
                rc = 139;
                kill(root, 9);
            }
        }
        /* Suppress ptrace events and the synthetic newborn thread SIGSTOP. */
        if ((status >> 16) || sig == 19) sig = 0;
        if (trace(CONT, pid, stopping ? 0 : sig) < 0 &&
            *__errno_location() != 3) goto failed;
    }
failed:
    fprintf(stderr, "NAC_PTRACE_ERROR wait/continue pid=%d errno=%d\n",
            root, *__errno_location());
    kill(root, 9);
    return 125;
}

/* Bypass host CRT. Call the stock glibc initializer with the kernel stack. */
__asm__(
    ".arm\n"
    ".global _start\n"
    "_start:\n"
    "mov r4, r0\n"
    "pop {r1}\n"
    "mov r2, sp\n"
    "bic sp, sp, #7\n"
    "mov r3, #0\n"
    "sub sp, sp, #16\n"
    "str r3, [sp]\n"
    "str r4, [sp, #4]\n"
    "str r2, [sp, #8]\n"
    "ldr r0, =nac_main\n"
    "bl __libc_start_main\n"
    "udf #0\n");
