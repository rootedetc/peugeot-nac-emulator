/* nac_profile_provider.c — guest-side stand-in service for the nav engine's
 * user-profile dependency (`ActiveUserProfileManager`).
 *
 * Why: see nac_profile_provider.h.  Short form: NavigationApp's shipped
 * IActiveUserProfileManager stub (libNavKit.NDS.so) answers its addObserver
 * call by throwing _ZNK10QIODevice4readEv when it cannot reach a provider; the
 * engine has no exception tables and never unwinds, so the process dies (rc=134
 * "terminate called after throwing", rc=139 on the same fault PC).  Every
 * NavigationApp death recorded so far carried that stderr line.
 *
 * This helper is a data-only provider: it speaks the small ASCII protocol in
 * nac_profile_provider.h over one AF_UNIX stream socket and nothing else.  It
 * draws nothing, touches no shipped file, and is invisible unless the service
 * hook starts it (NAC_RT_PROFILE_PROVIDER=1).
 *
 * Build: -nostdlib shared object linked against the guest's real libc (same
 * ABI pattern as libNacNavcoreMock.so / libNacProfileMock.so).
 *
 * Env:
 *   NAC_PROFILE_PROVIDER_SOCK  endpoint (default per the header)
 *   NAC_PROFILE_PROVIDER_TRACE 1 = log every request/reply
 *
 * Markers (the gate preflight asserts these):
 *   NAC_PROFILE_PROVIDER_READY path=<sock> id=<id> name=<name> exc=
 *   NAC_PROFILE_PROVIDER_REQUEST req=<name> client=<client>
 *   NAC_PROFILE_PROVIDER_REPLY req=<name> status=<s> bytes=<n>
 *   NAC_PROFILE_PROVIDER_ERROR stage=<stage> errno=<n>
 *   NAC_PROFILE_PROVIDER_SOCK_BUSY path=<sock> errno=<n>
 *   exc=none means "this library carries no C++ exception frames at all"; it is
 *   the observable that distinguishes this provider from the throwing stub.
 */
#include "nac_profile_provider.h"

/* guest glibc ABI (eefunction pointers only; -nostdlib keeps the size small) */
typedef unsigned int u32;
typedef unsigned short u16;
typedef unsigned char u8;
typedef unsigned long size_t;
typedef long ssize;

extern char *getenv(const char *);
extern long strtol(const char *, char **, int);
extern int fprintf(void *, const char *, ...);
extern int snprintf(char *, size_t, const char *, ...);
extern int strcmp(const char *, const char *);
extern size_t strlen(const char *);
extern void _exit(int);
extern char *strerror(int);
extern int *__errno_location(void);
extern void *memset(void *, int, size_t);
extern void *memcpy(void *, const void *, size_t);
extern char *strncpy(char *, const char *, size_t);

/* syscalls via the guest glibc wrappers */
extern int socket(int, int, int);
extern int bind(int, const void *, u32);
extern int listen(int, int);
extern int accept(int, void *, u32 *);
extern int close(int);
extern ssize read(int, void *, size_t);
extern ssize write(int, const void *, size_t);
extern int unlink(const char *);
extern int mkdir(const char *, u32);
extern int chmod(const char *, u32);

typedef struct _IO_FILE FILE;
extern FILE *stderr;

#define AF_UNIX 1
#define SOCK_STREAM 1
#define ENOENT 2
#define EADDRINUSE 98

struct sockaddr_un {
    u16 sun_family;
    char sun_path[108];
};

static char rx[512];
static char tx[512];
static char sock_path[108];

static int streq(const char *a, const char *b) { return strcmp(a, b) == 0; }

/* Split the first field of rx into name (bounded). Returns 1 if rx non-empty. */
static int first_field(char *name, size_t cap) {
    size_t i = 0;
    if (!rx[0]) return 0;
    while (rx[i] && rx[i] != ';' && i < cap - 1) {
        name[i] = rx[i];
        ++i;
    }
    name[i] = 0;
    return 1;
}

/* Extract the client field (after the first ';') into client (bounded). */
static void second_field(char *client, size_t cap) {
    size_t i = 0, j = 0;
    while (rx[i] && rx[i] != ';') ++i;
    if (rx[i] == ';') ++i;
    while (rx[i] && rx[i] != ';' && j < cap - 1) client[j++] = rx[i++];
    client[j] = 0;
    if (!client[0]) {
        strncpy(client, NAC_PROFILE_PROVIDER_CLIENT, cap - 1);
        client[cap - 1] = 0;
    }
}

static ssize send_all(int fd, const char *buf, ssize n) {
    ssize done = 0;
    while (done < n) {
        ssize w = write(fd, buf + done, (size_t)(n - done));
        if (w <= 0) {
            if (w < 0 && *__errno_location() == 4) continue; /* EINTR */
            return -1;
        }
        done += w;
    }
    return done;
}

static void log_err(const char *stage) {
    fprintf(stderr, "%s stage=%s errno=%d\n", NAC_PROFILE_MARK_ERROR, stage,
            *__errno_location());
}

/* A -nostdlib shared object has no CRT, so the linker's entry (`-e`) is never
 * sufficient: the dynamic loader jumps to `_start`, and without one the helper
 * exits instantly with no output — the first nav run's silent no-start.
 * This is the repo's proven idiom (emulator-rt/guest-src/nac_ptrace.c): hand
 * the kernel stack to the stock glibc initializer with our main. */
int nac_provider_main(void);

__asm__(
    ".arm\n"
    ".global _start\n"
    "_start:\n"
    "mov r4, r0\n"          /* argc */
    "pop {r1}\n"            /* argv */
    "mov r2, sp\n"          /* envp */
    "bic sp, sp, #7\n"
    "mov r3, #0\n"
    "sub sp, sp, #16\n"
    "str r3, [sp]\n"
    "str r4, [sp, #4]\n"
    "str r2, [sp, #8]\n"
    /* Address of the entry thunk, PIC-safe: the .so cannot carry an R_ARM_ABS32
     * to a local function (nor may we use the GOT, which the initializer has
     * not filled yet at this first call), so resolve it as target + (here -
     * here): both terms are PC-relative and the assembler folds them into one
     * R_ARM_RELATIVE slot. */
    "1:\n"
    "adr r0, 1b\n"
    "ldr r1, =nac_provider_main-1b\n"
    "add r0, r0, r1\n"
    "bl __libc_start_main\n"
    "udf #0\n"
    ".ltorg\n");

int nac_provider_main(void) {
    struct sockaddr_un sa;
    const char *env;
    int srv, rc;
    long id = 0;

    env = getenv("NAC_PROFILE_PROVIDER_SOCK");
    if (env && env[0]) {
        strncpy(sock_path, env, sizeof(sock_path) - 1);
        sock_path[sizeof(sock_path) - 1] = 0;
    } else {
        strncpy(sock_path, NAC_PROFILE_PROVIDER_DEFAULT_SOCK,
                sizeof(sock_path) - 1);
        sock_path[sizeof(sock_path) - 1] = 0;
    }
    env = getenv("NAC_PROFILE_PROVIDER_ID");
    if (env && env[0]) id = strtol(env, 0, 10);

    /* The directory is owned by the navkit reflection transport; create it
     * only if absent (never overwrite an existing one). */
    {
        char dir[108];
        size_t i = strlen(sock_path);
        while (i > 0 && sock_path[i] != '/') --i;
        if (i > 0 && i < sizeof(dir)) {
            memcpy(dir, sock_path, i);
            dir[i] = 0;
            if (mkdir(dir, 0755) < 0 && *__errno_location() != 17) {
                /* 17 = EEXIST; anything else is worth a line, not a stop */
                log_err("mkdir");
            }
        }
    }
    unlink(sock_path); /* stale socket from a previous run; ours by name */

    srv = socket(AF_UNIX, SOCK_STREAM, 0);
    if (srv < 0) { log_err("socket"); _exit(3); }
    memset(&sa, 0, sizeof(sa));
    sa.sun_family = AF_UNIX;
    strncpy(sa.sun_path, sock_path, sizeof(sa.sun_path) - 1);
    if (bind(srv, &sa, sizeof(sa)) < 0) {
        int e = *__errno_location();
        if (e == EADDRINUSE) {
            fprintf(stderr, "%s path=%s errno=%d\n",
                    NAC_PROFILE_MARK_BUSY, sock_path, e);
        } else {
            log_err("bind");
        }
        _exit(4);
    }
    if (listen(srv, 8) < 0) { log_err("listen"); _exit(5); }
    chmod(sock_path, 0666);

    fprintf(stderr, "%s path=%s id=%ld name=%s exc=none\n",
            NAC_PROFILE_MARK_READY, sock_path, id, NAC_PROFILE_PROVIDER_NAME);
    /* Identity on the ready line, so the witness can assert *what* was served
     * from the same line it asserts the socket on. */
    fprintf(stderr, "%s service=%s client=%s\n", NAC_PROFILE_MARK_READY,
            NAC_PROFILE_PROVIDER_SERVICE, NAC_PROFILE_PROVIDER_CLIENT_REGEX);

    for (;;) {
        int c;
        ssize n;
        char name[64], client[64];
        int trace;

        c = accept(srv, 0, 0);
        if (c < 0) {
            if (*__errno_location() == 4) continue;
            log_err("accept");
            continue; /* keep serving: one bad accept must not kill the service */
        }
        n = read(c, rx, sizeof(rx) - 1);
        if (n < 0) {
            if (*__errno_location() == 4) { close(c); continue; }
            log_err("read");
            close(c);
            continue;
        }
        rx[n] = 0;
        /* tolerate a trailing newline */
        while (n > 0 && (rx[n - 1] == '\n' || rx[n - 1] == '\r')) rx[--n] = 0;
        if (!first_field(name, sizeof(name))) { close(c); continue; }
        second_field(client, sizeof(client));
        trace = (getenv("NAC_PROFILE_PROVIDER_TRACE") || (char *)0) &&
                getenv("NAC_PROFILE_PROVIDER_TRACE")[0] == '1';
        if (trace)
            fprintf(stderr, "%s req=%s client=%s\n",
                    NAC_PROFILE_MARK_REQUEST, name, client);

        if (streq(name, NAC_PROFILE_REQ_ACTIVE)) {
            snprintf(tx, sizeof(tx), "%s;%s;%s;%s;\n",
                     NAC_PROFILE_R_STATUS, NAC_PROFILE_R_ACTIVE,
                     NAC_PROFILE_PROVIDER_ID, NAC_PROFILE_PROVIDER_NAME);
            rc = (int)strlen(tx);
        } else if (streq(name, NAC_PROFILE_REQ_PROFILES)) {
            snprintf(tx, sizeof(tx), "2;;%s,%s,%s;\n",
                     NAC_PROFILE_PROVIDER_ID, NAC_PROFILE_PROVIDER_NAME,
                     NAC_PROFILE_R_ACTIVE);
            rc = (int)strlen(tx);
        } else {
            snprintf(tx, sizeof(tx), "%s;%s;\n", NAC_PROFILE_R_UNKNOWN, name);
            rc = (int)strlen(tx);
        }
        if (send_all(c, tx, rc) < 0) log_err("write");
        if (trace)
            fprintf(stderr, "%s req=%s status=%c bytes=%d\n",
                    NAC_PROFILE_MARK_REPLY, name, tx[0], rc);
        close(c);
    }
    return 0;
}
