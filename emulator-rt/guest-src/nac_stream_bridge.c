/* nac_stream_bridge.c — LD_PRELOAD bridge for real-time NAC HMI emulation.
 *
 * - minimalegl's null native window -> Mesa pbuffer of NAC_RT_W x NAC_RT_H (default 1920x720),
 *   so QMinimalEglScreen::geometry() reports the real WHD size via eglQuerySurface.
 * - eglSwapBuffers: glReadPixels the frame about to be presented and stream it to
 *   NAC_RT_STREAM (default 10.0.2.2:5555) as a NACF packet: "NACF" u32 seq u32 w u32 h u32 len + RGB24 top-down.
 * - a reader thread parses NACI packets from the same socket ("NACI" u8 type u32 x u32 y;
 *   type 0=move 1=press 2=release of the left button) and only queues them.
 *   Delivery happens on the Qt GUI thread (QSG_RENDER_LOOP=basic swaps here) through
 *   QWindowSystemInterface::handleMouseEvent. The cached carousel window is validated
 *   against QGuiApplication::topLevelWindows() before every use: handleMouseEvent
 *   dereferences the QWindow via QtSharedPointer::getAndRef before queueing, so a
 *   stale attach-time pointer segfaults (verified: /tmp/nac-visible-d08dkjn2
 *   console.log:497-504). Entries of the returned QList are only compared by
 *   address, never dereferenced, so a layout misread can only reject a candidate.
 * - QPlatformNativeInterface fallback, ported from psa_NAC-emulator's egl_bridge.c
 *   (fontconfig dereferences the QPA native interface; minimalegl returns null).
 * Build: zig cc -target arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os
 *        -fno-stack-protector -nostdlib -fPIC -shared -o libNacStreamBridge.so nac_stream_bridge.c
 */
extern void *dlsym(void *, const char *);
extern void *dlopen(const char *, int);
extern char *getenv(const char *);
extern int atoi(const char *);
extern void *calloc(__SIZE_TYPE__, __SIZE_TYPE__);
extern void *malloc(__SIZE_TYPE__);
extern void free(void *);
extern int strncmp(const char *, const char *, __SIZE_TYPE__);
extern int strcmp(const char *, const char *);
extern char *strstr(const char *, const char *);
extern __SIZE_TYPE__ strlen(const char *);
extern void *memcpy(void *, const void *, __SIZE_TYPE__);
extern void *memset(void *, int, __SIZE_TYPE__);
typedef struct _IO_FILE FILE;
extern FILE *stderr;
extern int fprintf(FILE *, const char *, ...);
extern int snprintf(char *, __SIZE_TYPE__, const char *, ...);
/* Interactive payload menu (runs in the HMI process, guest-side). */
extern int system(const char *);
extern int access(const char *, int);
extern FILE *fopen(const char *, const char *);
extern char *fgets(char *, int, FILE *);
extern int fclose(FILE *);
extern int pthread_create(unsigned long *, const void *, void *(*)(void *), void *);
extern int usleep(unsigned long);
extern int socket(int, int, int);
extern int bind(int, const void *, unsigned int);
extern int listen(int, int);
extern int accept(int, void *, void *);
extern int connect(int, const void *, unsigned int);
extern int send(int, const void *, __SIZE_TYPE__, int);
extern int recv(int, void *, __SIZE_TYPE__, int);
extern int close(int);
extern int setsockopt(int, int, int, const void *, unsigned int);
extern unsigned int inet_addr(const char *);
extern unsigned short htons(unsigned short);
extern long write(int, const void *, __SIZE_TYPE__);
extern void _exit(int);
struct Dl_info { const char *dli_fname; void *dli_fbase; const char *dli_sname; void *dli_saddr; };
extern int dladdr(const void *, struct Dl_info *);
struct sigaction_glibc { void *handler; unsigned long mask[32]; int flags; void *restorer; };
struct timespec_glibc { long tv_sec; long tv_nsec; };
extern int sigaction(int, const struct sigaction_glibc *, void *);
struct stack_t_glibc { void *ss_sp; int ss_flags; __SIZE_TYPE__ ss_size; };
extern int sigaltstack(const struct stack_t_glibc *, void *);

#ifndef NAC_RT_MINIMAL
/* crash reporter: print signal, pc and dladdr symbol to stderr */
static void crash_handler(int sig, void *si, void *uc) {
    (void)si;
    unsigned long *u = (unsigned long *)uc;
    unsigned long pc = u[23];        /* uc_mcontext.arm_pc  (offset 92) */
    unsigned long lr = u[22];        /* uc_mcontext.arm_lr  (offset 88) */
    unsigned long sp = u[21];        /* uc_mcontext.arm_sp  (offset 84) */
    unsigned long fa = u[25];        /* uc_mcontext.fault_address (offset 100) */
    struct Dl_info info;
    char buf[640];
    int n = snprintf(buf, sizeof(buf),
                     "NAC_RT_CRASH sig=%d pc=%08lx lr=%08lx sp=%08lx fault=%08lx",
                     sig, pc, lr, sp, fa);
    if (n > 0 && dladdr((void *)pc, &info)) {
        if (info.dli_sname)
            n += snprintf(buf + n, sizeof(buf) - n, " pc_sym=%s+0x%lx in %s\n", info.dli_sname,
                          pc - (unsigned long)info.dli_saddr, info.dli_fname);
        else if (info.dli_fname)
            n += snprintf(buf + n, sizeof(buf) - n, " pc in %s (base %p)\n", info.dli_fname, info.dli_fbase);
    } else {
        n += snprintf(buf + n, sizeof(buf) - n, " pc_sym=unknown\n");
    }
    if (n > 0 && dladdr((void *)lr, &info)) {
        if (info.dli_sname)
            n += snprintf(buf + n, sizeof(buf) - n, "NAC_RT_CRASH_LR sym=%s+0x%lx in %s\n",
                          info.dli_sname, lr - (unsigned long)info.dli_saddr, info.dli_fname);
        else if (info.dli_fname)
            n += snprintf(buf + n, sizeof(buf) - n, "NAC_RT_CRASH_LR in %s (base %p)\n",
                          info.dli_fname, info.dli_fbase);
    }
    if (n > 0) write(2, buf, (unsigned)n);
    _exit(128 + sig);
}

__attribute__((constructor)) static void init_crash_handler(void) {
    fprintf(stderr, "NAC_RT_BRIDGE_LOADED\n");
    static char altstack[65536];
    struct stack_t_glibc st;
    st.ss_sp = altstack; st.ss_flags = 0; st.ss_size = sizeof(altstack);
    sigaltstack(&st, 0);
    struct sigaction_glibc sa;
    sa.handler = crash_handler;
    for (int i = 0; i < 32; i++) sa.mask[i] = 0;
    sa.flags = 4 /* SA_SIGINFO */ | 0x08000000 /* SA_ONSTACK */;
    sa.restorer = 0;
    sigaction(11 /* SIGSEGV */, &sa, 0);
    sigaction(6 /* SIGABRT */, &sa, 0);
    sigaction(7 /* SIGBUS */, &sa, 0);
}
#endif

#define NEXT ((void *)-1)
static int env_flag(const char *name);
static void hmi_statusbar_rw_pos(void *item, void *window, const char *cls);
#include "nac_hmi_trace.h"
#include "nac_rt_resolution.h"
#include "nac_menu_font.h"
#include "nac_hit_probe.h"
#include "nac_climate_window.h"
#include "nac_statusbar_crop.h"
#define NONE 0x3038
#define AF_INET 2
#define SOCK_STREAM 1
#define MSG_NOSIGNAL 0x4000
#define SOL_SOCKET 1
#define SO_SNDTIMEO 21
#define SO_RCVTIMEO 20
#define SO_KEEPALIVE 9
#define IPPROTO_TCP 6
#define TCP_KEEPIDLE 4
#define TCP_KEEPINTVL 5
#define TCP_KEEPCNT 6
struct in_addr { unsigned int s_addr; };
struct sockaddr_in { unsigned short sin_family; unsigned short sin_port; struct in_addr sin_addr; char sin_zero[8]; };
struct timeval { long tv_sec; long tv_usec; };

static const char *HANDLE_MOUSE =
    "_ZN22QWindowSystemInterface16handleMouseEventEP7QWindowRK7QPointFS4_"
    "6QFlagsIN2Qt11MouseButtonEES5_INS6_16KeyboardModifierEENS6_16MouseEventSourceE";
static const char *SWAP_BUFFERS_SYM = "_ZN14QOpenGLContext11swapBuffersEP8QSurface";
static const char *FOCUS_WINDOW_SYM = "_ZN15QGuiApplication11focusWindowEv";

/* ---- QPlatformNativeInterface fallback (from psa_NAC-emulator egl_bridge.c) ---- */
static void *native_interface_storage[16];
static void *native_interface_fallback;
static int native_interface_once;

static void initialize_native_interface(void) {
    void (*construct_qobject)(void *, void *) = dlsym(NEXT, "_ZN7QObjectC1EPS_");
    void **vtable = dlsym(NEXT, "_ZTV24QPlatformNativeInterface");
    void *screen_resource = dlsym(NEXT, "_ZN24QPlatformNativeInterface23nativeResourceForScreenERK10QByteArrayP7QScreen");
    if (!construct_qobject || !vtable || !screen_resource || vtable[2 + 14] != screen_resource)
        return;
    construct_qobject(native_interface_storage, (void *)0);
    native_interface_storage[0] = vtable + 2;
    native_interface_fallback = native_interface_storage;
    fprintf(stderr, "NAC_QT_NATIVE_INTERFACE_FALLBACK\n");
}

void *_ZN15QGuiApplication23platformNativeInterfaceEv(void) {
    void *(*native_interface)(void) = dlsym(NEXT, "_ZN15QGuiApplication23platformNativeInterfaceEv");
    void *result = native_interface ? native_interface() : (void *)0;
    if (!result && getenv("NAC_QT_NATIVE_INTERFACE_FALLBACK")) {
        int (*once)(int *, void (*)(void)) = dlsym(NEXT, "pthread_once");
        if (once) once(&native_interface_once, initialize_native_interface);
        result = native_interface_fallback;
    }
    return result;
}

/* ---- EGL adaptations ---- */
unsigned eglChooseConfig(void *display, const int *attributes, void **configs,
                         int size, int *count) {
    unsigned (*choose)(void *, const int *, void **, int, int *) =
        dlsym(NEXT, "eglChooseConfig");
    int adapted[257];
    int n = 0;
    if (!choose) return 0;
    if (attributes) {
        while (attributes[n] != NONE) {
            if (n >= 254) return 0;
            adapted[n] = attributes[n];
            adapted[n + 1] = attributes[n + 1];
            if (adapted[n] == 0x3033 && (adapted[n + 1] & 4))
                adapted[n + 1] = (adapted[n + 1] & ~4) | 1;
            n += 2;
        }
        adapted[n] = NONE;
    }
    return choose(display, attributes ? adapted : attributes, configs, size, count);
}

/* Default geometry, env overrides and the per-logical-screen split live in
 * nac_rt_resolution.h (shared with the menu renderer below). */
static int rt_width(void) { return rt_primary_width(); }
static int rt_height(void) { return rt_primary_height(); }

/* A shared minimalegl pbuffer need not have a distinct role-4 swap.
 * Restore the shipped RW root's WHD coordinate in Qt before rendering.
 * A separate 320-wide window uses local coordinates and must stay local.
 * Use only live attach arguments, never the cached sidebar pointers. */
static void hmi_statusbar_rw_pos(void *item, void *window, const char *cls)
{
    static const char root[] = "RWHDScreenUILogicZ5";
    int rect[4];
    if (!item || !window || !cls || strncmp(cls, root, sizeof(root) - 1)) return;
    const char *suffix = cls + sizeof(root) - 1;
    if (*suffix && strncmp(suffix, "_QML", 4)) return;
    if (!hmi_window_rect(window, rect) || rect[0] || rect[1] ||
        rect[2] != NAC_RT_WHD_W || rect[3] != NAC_RT_WHD_H) return;
    void (*set_x)(void *, double) = dlsym((void *)0, "_ZN10QQuickItem4setXEd");
    if (!set_x) {
        fprintf(stderr, "NAC_RT_STATUSBAR_RW_POS_MISSING item=%p\n", item);
        return;
    }
    double (*get_x)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem1xEv");
    const double x = NAC_RT_WHD_W - NAC_RT_WHD_SIDEBAR;
    double before = get_x ? get_x(item) : -1.0;
    if (before != x) set_x(item, x);
    fprintf(stderr, "NAC_RT_STATUSBAR_RW_POS item=%p x=%.0f before=%.0f observed=%.0f window=%p\n",
            item, x, before, get_x ? get_x(item) : -1.0, window);
}

static int surface_created;      /* surfaces created so far (ordinal source) */
static int last_swap_geometry;   /* w<<16|h of the geometry NAC_RT_SCREEN_INFO described */
static int screen_debug_cached = -1;

/* Screen debug markers are on by default when the HMI trace is enabled. */
static int screen_debug_enabled(void) {
    if (screen_debug_cached < 0) {
        const char *v = getenv("NAC_RT_SCREEN_DEBUG");
        if (v && v[0] >= '0' && v[0] <= '9' && !v[1]) screen_debug_cached = v[0] != '0';
        else screen_debug_cached = hmi_trace_enabled() ? 1 : 0;
    }
    return screen_debug_cached;
}

/* QScreen::geometry()/availableGeometry() return QRectByValue by sret on
 * ARM32; the members are (x, y, width, height) as four ints.
 * QList<QScreen*> uses the layout already pinned for topLevelWindows() (Data at
 * the object, element range at Data+8..+12, array at Data+16); QScreen entries
 * are only passed back to Qt, never dereferenced here. */
static int qscreen_rect(void *screen, int available, int out[4]) {
    void *(*geometry)(void *, void *) = dlsym((void *)0, "_ZN7QScreen8geometryEv");
    void *(*available_geometry)(void *, void *) =
        dlsym((void *)0, "_ZNK7QScreen17availableGeometryEv");
    void *(*fn)(void *, void *) = available ? available_geometry : geometry;
    if (!fn || !screen) return 0;
    int rect[4] = {0, 0, 0, 0};
    fn(rect, screen);
    if (rect[2] <= 0 || rect[3] <= 0 || rect[2] > 16384 || rect[3] > 16384) return 0;
    out[0] = rect[0]; out[1] = rect[1]; out[2] = rect[2]; out[3] = rect[3];
    return 1;
}

static void log_screen_info_once(int w, int h) {
    int geometry = (w << 16) | h;
    if (!screen_debug_enabled() || geometry == last_swap_geometry) return;
    last_swap_geometry = geometry;
    void (*screens)(void *) = dlsym((void *)0, "_ZN15QGuiApplication7screensEv");
    if (!screens) { fprintf(stderr, "NAC_RT_SCREEN_INFO_UNAVAILABLE\n"); return; }
    void *storage[2] = {0, 0};
    screens(storage);
    char *data = (char *)((void **)storage)[0];
    int begin = 0, end = 0;
    if (data) {
        begin = *(int *)(data + 8);
        end = *(int *)(data + 12);
        if (begin < 0 || end < begin || end - begin > 64) begin = end = 0;
    }
    char *array = data ? data + 16 : 0;
    int logged = 0;
    for (int i = begin; i < end && logged < 8; ++i) {
        void *screen = *(void **)(array + (__SIZE_TYPE__)i * sizeof(void *));
        int g[4], a[4];
        if (!qscreen_rect(screen, 0, g)) continue;
        if (!qscreen_rect(screen, 1, a)) { a[0] = g[0]; a[1] = g[1]; a[2] = g[2]; a[3] = g[3]; }
        fprintf(stderr,
                "NAC_RT_SCREEN_INFO screen=%d geometry=%dx%d available=%dx%d "
                "pos=%d,%d available_pos=%d,%d\n",
                logged, g[2], g[3], a[2], a[3], g[0], g[1], a[0], a[1]);
        logged++;
    }
    if (!logged) fprintf(stderr, "NAC_RT_SCREEN_INFO screens=0 swap=%dx%d\n", w, h);
}

void *eglCreateWindowSurface(void *display, void *config, void *window, const int *attributes) {
    (void)attributes;
    if (window) return (void *)0; /* only minimalegl's absent native window is supported */
    static int entered;
    if (!entered) { entered = 1; fprintf(stderr, "NAC_RT_HOOK_eglCreateWindowSurface\n"); }
    void *(*create)(void *, void *, const int *) = dlsym(NEXT, "eglCreatePbufferSurface");
    if (!create) { fprintf(stderr, "NAC_RT_NO_PBUFFER_SYM\n"); return (void *)0; }
    int w = 0, h = 0;
    rt_surface_size(surface_created, &w, &h);
    surface_created++;
    const int size[] = {0x3057, w, 0x3056, h, NONE};
    fprintf(stderr, "NAC_RT_PBUFFER_CALL=%dx%d screen=%d\n", w, h, surface_created - 1);
    void *surface = create(display, config, size);
    if (surface) fprintf(stderr, "NAC_RT_PBUFFER_CREATED=%dx%d screen=%d\n", w, h, surface_created - 1);
    else fprintf(stderr, "NAC_RT_PBUFFER_FAILED\n");
    return surface;
}

/* ---- frame streaming + input injection ---- */
static int stream_sock = -1;
static unsigned int frame_seq;
static int buttons_state; /* Qt::MouseButton bit mask, left = 1 */
static int stream_w, stream_h;
/* Instant-boot capture barrier (review 7b015b5, "park the connection"):
 * a savevm with a live stream socket captures a fd whose restored slirp
 * connection never delivers a FIN, so recv() sees EAGAIN forever and the idle
 * HMI (no swap -> no send) never reconnects. With NAC_RT_STREAM_PARK=1 the
 * presence of /tmp/nac/stream-park parks the bridge: the socket is closed, no
 * reconnect/send happens, and the cached real frame is retained. The host
 * removes the marker after the restore; the bridge then reconnects by itself
 * and re-sends the cached frame. */
static volatile int stream_parked;
static int stream_park_wanted;
/* TCP connects THIS process issued (see the stale-fd verdict in input_thread) */
static volatile int stream_own_connects;
/* Bounded connect retry accounting (see stream_connect): attempts since the
 * last success, used for the log cadence and the caller's backoff. */
static int connect_fail_streak;
static const char *const stream_park_path = "/tmp/nac/stream-park";
/* A parked snapshot has ONE host -> guest release channel that does not need
 * input: the network. After -loadvm the restored UART delivers nothing
 * (resume-1 2026-11-29: 0 bytes in 8 minutes), so the marker file can never
 * be removed from outside through the console. While parked, the input
 * thread waits in a small single-connection accept loop on a dedicated probe
 * listener (NAC_RT_STREAM_PARK_PORT, default = the stream port + 100) and
 * unparks on either
 *   - one byte 0x01 (the host serial-ACK probe; any other byte keeps it
 *     parked), or
 *   - NAC_RT_STREAM_PARK_AUTO_S seconds of guest CLOCK_MONOTONIC time spent
 *     parked (the bridge-internal release timer; unset/0 = never), or
 *   - the marker file disappearing (the old mailbox path, still valid while
 *     the console does work).
 * Both non-file releases print their own marker so the evidence can tell
 * which one fired. The listener is a plain socket()+accept() allocated AFTER
 * the park, i.e. never a descriptor restored by loadvm. */
#define PARK_PROBE_BYTE 1
#define PARK_AUTO_DEFAULT_S 60
static int stream_park_listen = -1;       /* live only while parked */
static int stream_park_port_cached;       /* resolved probe port, 0 = not yet */
static int stream_park_auto_cached = -1;  /* resolved auto-release seconds */
static volatile int stream_park_release_reason;  /* 0 none, 1 probe, 2 timer */
static const char *const stream_park_release_marker = "NAC_RT_STREAM_PARK_RELEASE";

static int stream_connect(void) {
    const char *spec = getenv("NAC_RT_STREAM");
    char host[64] = "10.0.2.2";
    int port = 5555;
    if (spec && *spec) {
        const char *colon = 0;
        __SIZE_TYPE__ i;
        for (i = 0; spec[i]; i++) if (spec[i] == ':') colon = spec + i;
        if (colon && colon != spec) {
            __SIZE_TYPE__ n = colon - spec;
            if (n > sizeof(host) - 1) n = sizeof(host) - 1;
            memcpy(host, spec, n); host[n] = 0;
        }
        if (colon && colon[1]) port = atoi(colon + 1);
    }
    struct sockaddr_in addr;
    addr.sin_family = AF_INET;
    addr.sin_port = htons((unsigned short)port);
    addr.sin_addr.s_addr = inet_addr(host);
    int s = socket(AF_INET, SOCK_STREAM, 0);
    if (s < 0) return -1;
    /* A 1920x720 RGB24 frame is 4.1 MB. Under TCG the host viewer can be busy
     * for a moment (witness frame scans etc.), so the send must tolerate a
     * short stall instead of tearing the connection down after 300 ms. */
    struct timeval tv; tv.tv_sec = 3; tv.tv_usec = 0;
    setsockopt(s, SOL_SOCKET, SO_SNDTIMEO, &tv, sizeof(tv));
    /* Instant-boot liveness (review 7b015b5 P0#2): after a QEMU loadvm the
     * guest TCP state is rewound, so the fd can point at a connection whose
     * host peer is gone with no FIN ever arriving. A blocked recv() would then
     * sleep forever on the idle carousel (no eglSwapBuffers -> no send path).
     * Bound it independently of application data: recv wakes every second
     * (SO_RCVTIMEO) and TCP keepalive (1 s idle, 1 s interval, 2 probes)
     * declares the dead peer within ~3 s, after which recv returns an error
     * and the existing reconnect path re-sends the cached frame. */
    tv.tv_sec = 1; tv.tv_usec = 0;
    setsockopt(s, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
    int one = 1;
    setsockopt(s, SOL_SOCKET, SO_KEEPALIVE, &one, sizeof(one));
    setsockopt(s, IPPROTO_TCP, TCP_KEEPIDLE, &one, sizeof(one));
    setsockopt(s, IPPROTO_TCP, TCP_KEEPINTVL, &one, sizeof(one));
    { int two = 2; setsockopt(s, IPPROTO_TCP, TCP_KEEPCNT, &two, sizeof(two)); }
    if (connect(s, &addr, sizeof(addr)) != 0) {
        extern int *__errno_location(void);
        int e = *__errno_location();
        const char *why = "errno";
        switch (e) {
        case 111: why = "ECONNREFUSED"; break;   /* listener not up yet */
        case 110: why = "ETIMEDOUT"; break;
        case 101: why = "ENETUNREACH"; break;
        case 113: why = "EHOSTUNREACH"; break;
        case 2:   why = "ENOENT"; break;
        case 104: why = "ECONNRESET"; break;
        }
        ++connect_fail_streak;
        /* Bounded logging (a 4-minute TCG retry can loop hundreds of times):
         * every attempt for the first 10, then every 10th. */
        if (connect_fail_streak <= 10 || connect_fail_streak % 10 == 0)
            fprintf(stderr,
                    "NAC_BRIDGE_CONNECT attempt=%d rc=-1 errno=%d reason=%s "
                    "target=%s:%d\n",
                    connect_fail_streak, e, why, host, port);
        close(s); return -1;
    }
    fprintf(stderr,
            "NAC_BRIDGE_CONNECT attempt=%d rc=0 target=%s:%d\n",
            connect_fail_streak + 1, host, port);
    connect_fail_streak = 0;
    if (stream_own_connects < 32767) ++stream_own_connects;
    fprintf(stderr, "NAC_RT_STREAM_CONNECTED=%s:%d\n", host, port);
    return s;
}

static int send_all(int s, const void *buf, __SIZE_TYPE__ len) {
    const char *p = buf;
    while (len > 0) {
        int n = send(s, p, len, MSG_NOSIGNAL);
        if (n <= 0) return -1;
        p += n; len -= (unsigned int)n;
    }
    return 0;
}

/* ---------------------------------------------------------------------------
 * Interactive payload menu ("Settings" section), rendered entirely inside the
 * HMI process. Frames are painted into an RGB24 buffer with the bundled 5x7
 * bitmap font and streamed over the SAME NACF socket as the factory carousel.
 * Handling clicks here (on the socket thread) is deliberate: the factory HMI
 * stops calling eglSwapBuffers once the scene is idle, so input queued for the
 * GUI thread would otherwise never be delivered. QWindowSystemInterface::
 * handleMouseEvent is designed to be callable from an input thread, so real
 * host clicks are still injected as genuine Qt touch/mouse events.
 * ------------------------------------------------------------------------- */
/* Rows 8 and 9 are the opt-in S3 lane: the byte-reproducible Android Auto
 * fullscreen research candidate (bind-mounted in the guest) and the supervised
 * HMI-restart request. Both are EMU-ONLY harnesses, not vehicle procedures;
 * the labels say so, and hmi-restart.sh refuses unless the supervisor was
 * started with NAC_RT_PAYLOAD_RESTART=1. */
#ifdef NAC_BRIDGE_DIAG_MENU
#define NAC_PAYLOADS 9
static const char *payload_ids[NAC_PAYLOADS] = {
    "aa-fullscreen", "carplay-fullscreen", "carplay-bt", "unionfs-overlay",
    "telnet-root", "splash-swap", "reboot-test",
    "aa-fullscreen-real", "hmi-restart"
};
static const char *payload_labels[NAC_PAYLOADS] = {
    "ANDROID AUTO FULLSCREEN", "CARPLAY FULLSCREEN", "CARPLAY OVER BLUETOOTH",
    "RUNTIME UNIONFS OVERLAY", "ROOT TELNETD :23", "SPLASH SCREEN SWAP",
    "REBOOT CHAIN TEST", "AA REAL CANDIDATE *EMU ONLY", "HMI RESTART *EMU ONLY S3"
};
#endif /* NAC_BRIDGE_DIAG_MENU */
static volatile int stream_spin;
#ifdef NAC_BRIDGE_DIAG_MENU
static volatile int screen_mode;      /* 0 = factory carousel, 1 = payload menu */
#endif
#ifdef NAC_BRIDGE_DIAG_MENU
/* menu_button: NAC_RT_PAYLOAD_MENU=2 -> the payload page owns a small
 * bottom-left carousel button instead of taking over the whole Settings tile,
 * so every factory tile stays a normal carousel tile. */
static int menu_button;
#endif
static int interactive_mode;          /* NAC_RT_PAYLOAD_MENU=1 or 2 */
#ifdef NAC_BRIDGE_DIAG_MENU
static int menu_level;                /* 1 = Settings tile opens the page, 2 = page owns a button */
#endif
/* Native tile navigation (NAC_RT_NAVIGATE=1): carousel tile clicks go through
 * the stock focus/activate channel on the Qt GUI thread instead of the
 * carousel hint overlay. Off by default, so without the variable the
 * interactive build behaves exactly as before. */
static int nav_mode;                  /* NAC_RT_NAVIGATE=1 */
static int nav_tick_ms;               /* NAC_RT_NAV_TICK_MS (GUI-side burst pacing, default 60) */
static int nav_ttl_ms;                /* NAC_RT_NAV_TTL_MS  (request lifetime, default 1500) */
#ifdef NAC_BRIDGE_DIAG_MENU
static char menu_status[96] = "SELECT A PATCH TO TOGGLE";
#endif
static unsigned char *cached_frame;   /* last factory frame, RGB24 */
static int cached_w, cached_h;
#ifdef NAC_BRIDGE_DIAG_MENU
static int pending_press, pending_x, pending_y;
#endif

static void stream_lock(void) {
    while (__sync_lock_test_and_set(&stream_spin, 1))
        while (stream_spin) { }
}
static void stream_unlock(void) { __sync_lock_release(&stream_spin); }

#ifdef NAC_NATIVE_FB
#include "nac_native_fb.h"
#endif

/* Caller holds stream_lock. */
static void send_frame_packet(const unsigned char *rgb, int w, int h) {
#ifdef NAC_NATIVE_FB
    native_present(rgb, w, h);
    return;
#endif
    if (stream_parked) return;  /* capture barrier: never revive the socket */
    if (rgb && w > 0 && h > 0) { stream_w = w; stream_h = h; }
    if (stream_sock < 0) stream_sock = stream_connect();
    if (stream_sock < 0) return;
    __SIZE_TYPE__ payload = (__SIZE_TYPE__)w * h * 3;
    unsigned int hdr[4];
    hdr[0] = frame_seq++;
    hdr[1] = (unsigned)w;
    hdr[2] = (unsigned)h;
    hdr[3] = (unsigned)payload;
    char magic[4] = {'N', 'A', 'C', 'F'};
    /* One reconnect retry: a frame that fails mid-send cannot be resumed, but a
     * fresh connection re-sends the whole packet. The host discards the partial
     * old-connection parser when it accepts the new socket, so no torn frame can
     * reach the viewer. This keeps the idle HMI from losing its last render (the
     * scene may never swap again, so a lost frame would never be re-sent). */
    for (int attempt = 0; attempt < 2; ++attempt) {
        if (send_all(stream_sock, magic, 4) == 0 &&
            send_all(stream_sock, hdr, sizeof(hdr)) == 0 &&
            send_all(stream_sock, rgb, payload) == 0) {
            return;
        }
        close(stream_sock); stream_sock = -1;
        fprintf(stderr, "NAC_RT_STREAM_LOST attempt=%d\n", attempt);
        if (attempt == 0 && !stream_parked) {
            stream_sock = stream_connect();
            if (stream_sock < 0) return;
        }
    }
}

static void cache_frame(const unsigned char *rgb, int w, int h) {
    stream_lock();
    if (!cached_frame || cached_w != w || cached_h != h) {
        free(cached_frame);
        cached_frame = malloc((__SIZE_TYPE__)w * h * 3);
        cached_w = w; cached_h = h;
    }
    if (cached_frame) memcpy(cached_frame, rgb, (__SIZE_TYPE__)w * h * 3);
    stream_unlock();
}

#ifdef NAC_BRIDGE_DIAG_MENU
static void menu_rect(unsigned char *rgb, int w, int h, int x, int y, int rw, int rh,
                      unsigned char r, unsigned char g, unsigned char b) {
    if (x < 0) { rw += x; x = 0; }
    if (y < 0) { rh += y; y = 0; }
    if (x + rw > w) rw = w - x;
    if (y + rh > h) rh = h - y;
    for (int yy = y; yy < y + rh; ++yy) {
        unsigned char *p = rgb + ((__SIZE_TYPE__)yy * w + x) * 3;
        for (int xx = 0; xx < rw; ++xx) { p[0] = r; p[1] = g; p[2] = b; p += 3; }
    }
}

static void menu_text(unsigned char *rgb, int w, int h, int x, int y, const char *s,
                      int scale, unsigned char r, unsigned char g, unsigned char b) {
    int cx = x;
    for (; *s; ++s) {
        unsigned char c = (unsigned char)*s;
        if (c >= 128) c = ' ';
        const unsigned char *glyph = nac_menu_font[c];
        for (int row = 0; row < 7; ++row)
            for (int col = 0; col < 5; ++col)
                if (glyph[row] & (1u << col))
                    menu_rect(rgb, w, h, cx + col * scale, y + row * scale,
                              scale, scale, r, g, b);
        cx += 6 * scale;
    }
}

/* Filled right-pointing triangle (the "more" affordance of the payload page when
 * the factory Settings tile must stay a normal carousel tile). */
static void menu_triangle(unsigned char *rgb, int w, int h, int x, int y, int size,
                          unsigned char r, unsigned char g, unsigned char b) {
    for (int row = 0; row < size; ++row) {
        int span = size / 2 - (row < size / 2 ? row : size - 1 - row);   /* widest mid */
        menu_rect(rgb, w, h, x, y + row, span < 1 ? 1 : span, 1, r, g, b);
    }
}

static int payload_is_on(const char *id) {
    char path[128];
    snprintf(path, sizeof(path), "/run/nac-menu/%s.on", id);
    return access(path, 0) == 0;
}

/* Each payload script writes a short human-readable result line here. */
static void payload_status(const char *id, char *buf, int size) {
    char path[128];
    buf[0] = 0;
    snprintf(path, sizeof(path), "/run/nac-menu/%s.status", id);
    FILE *f = fopen(path, "r");
    if (!f) return;
    if (fgets(buf, size, f)) {
        unsigned int n = (unsigned int)strlen(buf);
        while (n && (buf[n - 1] == '\n' || buf[n - 1] == '\r')) buf[--n] = 0;
    }
    fclose(f);
}
#endif /* NAC_BRIDGE_DIAG_MENU */

/* ---- SD-relative menu geometry (one definition for painters AND hit tests) ----
 * The page was authored on the SD 800x480 layout. Every length is expressed in
 * that space and scaled by the frame size, so the same numbers drive both what
 * is drawn and what is clickable:
 *   x lengths  -> px_scale(v) = v * w / 800
 *   row pitch /
 *   vertical   -> py_scale(v) = v * h / 480
 * Text growth is capped by the smaller of the two so a very wide/short or a
 * very tall/narrow frame cannot overflow the layout. */
static int carousel_tile_at(int x, int y, int cw, int ch);  /* with the nav driver */

/* Content-relative scaling. Everything that paints or hit-tests a page is
 * expressed on the SD 800x480 design grid and scaled by the *content
 * rectangle*, not by the streamed frame: in WHD-shell mode the frame is
 * 1920x720 while the factory content area is only 1280x720 (centred at x=320),
 * so scaling by the frame would over-size every page and mis-place every click.
 * The no-argument wrappers keep the non-shell paths byte-identical. */
static int px_scale_for(int w, int v) { return v * w / NAC_RT_SD_W; }
static int py_scale_for(int h, int v) { return v * h / NAC_RT_SD_H; }
#ifdef NAC_BRIDGE_DIAG_MENU
static int px_scale(int v) { return px_scale_for(rt_width(), v); }
static int py_scale(int v) { return py_scale_for(rt_height(), v); }
#endif

/* Text cells. `menu_text()` draws a 5x7 glyph with `scale`-sized pixels and
 * advances 6*scale per character, so scale 1 = 6x8 px and scale 2 = 12x16 px.
 * The original SD page used scale 1 for the footer hint and scale 2 for every
 * label. Both helpers reproduce those exact values at 800x480 and then follow
 * the smaller frame axis, so text cannot outgrow a very wide/short frame. */
#ifdef NAC_BRIDGE_DIAG_MENU
static int text_unit_for(int w, int h) {   /* small text: SD uses scale 1 */
    int unit = py_scale_for(h, 1);
    int by_width = px_scale_for(w, 1);
    if (unit > by_width) unit = by_width;
    if (unit < 1) unit = 1;
    if (unit > 4) unit = 4;
    return unit;
}
static int text_scale_unit_for(int w, int h) {   /* labels: SD uses scale 2 */
    int scale = px_scale_for(w, 2);
    int by_height = py_scale_for(h, 2);
    if (scale > by_height) scale = by_height;
    return scale < 2 ? 2 : scale;
}
static int text_unit(void) { return text_unit_for(rt_width(), rt_height()); }
static int text_scale_unit(void) { return text_scale_unit_for(rt_width(), rt_height()); }

struct menu_geometry {
    int header_h, title_x, title_y_big, title_y_small, back_x, back_y, back_w, back_h;
    int row_x, row_x2, row_y0, row_pitch, row_h, label_dx, label_dy, pill_x, pill_w, pill_h, pill_dy;
    int label_scale;   /* row-label text scale (see the label-fit block) */
    int status_y, status_h, footer_y, overlay_h, overlay_y, overlay_text_y;
    /* NAC_RT_PAYLOAD_MENU=2: the payload page owns a 44x44 blue triangle in the
     * carousel's bottom-left tile instead of the whole tile. Geometry is in
     * the same SD space as everything else. */
    int carousel_button_x, carousel_button_y, carousel_button_size;
};
static struct menu_geometry menu_geometry(int w, int h) {
    struct menu_geometry g;
    int unit = text_unit_for(w, h);
    int big = text_scale_unit_for(w, h);
    int margin = px_scale_for(w, 24);
    /* SD reference: header 0..64 with a 2px rule, SETTINGS at y8, title at y34,
     * BACK at (w-120,14) 96x36, rows from y78 with 44 pitch / 40 height,
     * status bar at y(w h)-56 height 34, footer baseline h-18, hint bar 44. */
    g.header_h = py_scale_for(h, 64);
    if (g.header_h > h / 6) g.header_h = h / 6;
    g.title_x = margin;
    g.title_y_big = py_scale_for(h, 8);
    /* second title line clears a full big glyph cell (7*big) plus a gap */
    g.title_y_small = g.title_y_big + 7 * big + py_scale_for(h, 12);
    g.back_w = px_scale_for(w, 96);
    g.back_h = py_scale_for(h, 36);
    g.back_x = w - px_scale_for(w, 120);
    g.back_y = py_scale_for(h, 14);
    g.row_x = margin;
    g.row_x2 = w - px_scale_for(w, 24);
    g.row_y0 = py_scale_for(h, 78);
    /* All NAC_PAYLOADS rows must fit above the status bar whatever the size. */
    int row_budget = (h - py_scale_for(h, 56)) - g.row_y0;   /* status bar starts at h-56 */
    if (row_budget < NAC_PAYLOADS * 2 * unit) row_budget = NAC_PAYLOADS * 2 * unit;
    g.row_pitch = py_scale_for(h, 44);
    if (g.row_pitch > row_budget / NAC_PAYLOADS) g.row_pitch = row_budget / NAC_PAYLOADS;
    if (g.row_pitch < 2 * unit) g.row_pitch = 2 * unit;
    g.row_h = g.row_pitch - py_scale_for(h, 4);
    if (g.row_h < big + 2) g.row_h = big + 2;
    g.label_dx = px_scale_for(w, 40) - g.row_x;
    g.label_dy = (g.row_h - 7 * big) / 2;
    if (g.label_dy < 0) g.label_dy = 0;
    g.pill_w = px_scale_for(w, 88);
    g.pill_x = w - px_scale_for(w, 120);
    /* Vertical inset scales with the row height (6/40 on the SD layout), never
     * with the frame width, or the pill collapses on wide frames. */
    g.pill_h = g.row_h - g.row_h * 12 / 40;
    if (g.pill_h < big + 2) g.pill_h = g.row_h;
    g.pill_dy = (g.row_h - g.pill_h) / 2;
    /* Longest row label ("8  AA REAL CANDIDATE *EMU ONLY", 30 cells) must end
     * before the pill; screen widths where even the stock labels overflow the
     * pill also reduce the label scale here, instead of letting text run under
     * the pill or past the row. Both hit tests and painters use this value. */
    {
        int longest = 30;
        int label_w = longest * 6 * big;
        int room = (g.pill_x - px_scale_for(w, 8)) - (g.row_x + g.label_dx);
        while (label_w > room && big > 1) {
            --big;
            label_w = longest * 6 * big;
        }
        if (big < 2) big = 2;          /* menu_text() never draws smaller */
        g.label_scale = big;
    }
    g.status_h = py_scale_for(h, 34);
    g.status_y = h - py_scale_for(h, 56);
    g.footer_y = h - py_scale_for(h, 18);
    g.overlay_h = py_scale_for(h, 44);
    g.overlay_y = h - g.overlay_h;
    g.overlay_text_y = g.overlay_y + py_scale_for(h, 12);   /* 44 - 32 on SD */
    g.carousel_button_size = px_scale_for(w, 44);
    g.carousel_button_x = px_scale_for(w, 12);
    g.carousel_button_y = h - py_scale_for(h, 12) - g.carousel_button_size;
    return g;
}
static int menu_row_top(const struct menu_geometry *g, int index) {
    return g->row_y0 + index * g->row_pitch;
}
#endif /* NAC_BRIDGE_DIAG_MENU */

/* ---------------------------------------------------------------------------
 * WHD shell composition (NAC_RT_WHDSHELL=1, set by run-carousel.sh)
 *
 * The diagnostic display has no compositor: every QQuickWindow renders into the
 * one 1920x720 pbuffer at the origin, so the factory 1280x720 content sits in
 * the top-left corner and the car's two 320 px status sidebars never appear.
 * This mode recreates the *geometry* the car's winston compositor would give
 * (content centred at x=320 between two 320 px bars) and paints the strips in
 * the bridge. The sidebars are EMULATOR chrome (clock + explicit "EMU SHELL /
 * NO VEHICLE DATA" labels); they are NOT the factory LWHDScreenUILogicZ5 /
 * RWHDScreenUILogicZ5 status bars, which still cannot run in this boot (see
 * NAC_RT_STATUSBAR_* - registration only, attach class mismatch).
 *
 * Pages (payload + the per-tile emulator pages) are rendered on the CONTENT
 * rectangle and then composited, so the same SD-relative geometry code drives
 * WHD and SD. Clicks are converted to content-local coordinates before any hit
 * test (this also fixes the old WHD bug where the right carousel column landed
 * in the dead zone because the map was scaled by the full frame).
 * ------------------------------------------------------------------------- */
#ifdef NAC_BRIDGE_DIAG_MENU
static int shell_mode;                 /* env NAC_RT_WHDSHELL */
#endif
static int compose_mode;               /* env NAC_RT_COMPOSE: real-window compositor */
static int statbar_show_mode;          /* env NAC_RT_STATUSBAR_SHOW: show the
                                        * REAL registered status-bar screens via
                                        * the stock ScreenManager */
#ifdef NAC_BRIDGE_DIAG_MENU
static int shell_logged;               /* one-shot NAC_RT_WHDSHELL marker */
static int app_page = -1;              /* screen_mode==2 page (0..5) */
static const char *app_ids[6] = {
    "music", "phone", "navigation", "applications", "climate", "vehicle"
};
static const char *app_titles[6] = {
    "MUSIC", "PHONE", "NAVIGATION", "APPLICATIONS", "CLIMATE", "VEHICLE"
};
#endif /* NAC_BRIDGE_DIAG_MENU */

#ifdef NAC_BRIDGE_DIAG_MENU
/* Frame-space rectangle that carries the factory content. */
static void layout_for_frame(int fw, int fh, int *x0, int *y0, int *cw, int *ch) {
    *x0 = 0; *y0 = 0; *cw = fw; *ch = fh;
    if ((!shell_mode && !compose_mode) || fw <= 0 || fh <= 0) return;
    int iw = hmi_carousel_item_w, ih = hmi_carousel_item_h;
    if (iw < 64 || ih < 64 || iw > fw || ih > fh || (iw == fw && ih == fh)) return;
    *x0 = (fw - iw) / 2;
    *y0 = (fh - ih) / 2;
    *cw = iw; *ch = ih;
}

/* Size the bridge pages are authored for (content rectangle). */
static int ui_content_size(int *w, int *h) {
    int fw = rt_width(), fh = rt_height();
    int x0, y0, cw, ch;
    if (compose_mode) { *w = fw; *h = fh; return fw > 0 && fh > 0; }
    layout_for_frame(fw, fh, &x0, &y0, &cw, &ch);
    if (cw <= 0 || ch <= 0 || cw > 4096 || ch > 2160) return 0;
    *w = cw; *h = ch;
    return 1;
}

static void shell_text_centered(unsigned char *rgb, int w, int h, int box_x, int box_w,
                                int y, const char *text, int scale,
                                unsigned char r, unsigned char g, unsigned char b) {
    int tw = (int)strlen(text) * 6 * scale;
    int x = box_x + (box_w - tw) / 2;
    if (x < box_x + 2) x = box_x + 2;
    menu_text(rgb, w, h, x, y, text, scale, r, g, b);
}

/* Guest wall clock for the left sidebar (host RTC under QEMU). */
static void shell_clock(char out[8], char date[16]) {
    struct tm_glibc {
        int sec, min, hour, mday, mon, year, wday, yday, isdst;
        long gmtoff; const char *zone;
    };
    extern long time(long *);
    extern struct tm_glibc *localtime(const long *);
    out[0] = 0; date[0] = 0;
    long now = time(0);
    struct tm_glibc *tm = localtime(&now);
    if (!tm) return;
    snprintf(out, 8, "%02d:%02d", tm->hour, tm->min);
    snprintf(date, 16, "%02d.%02d.%04d", tm->mday, tm->mon + 1, tm->year + 1900);
}

static void shell_sidebars(unsigned char *rgb, int w, int h, int x0, int y0, int cw, int ch) {
    int rx = x0 + cw;
    int leftw = x0, rightw = w - rx;
    int s = leftw / 8;
    char clk[8], date[16];
    menu_rect(rgb, w, h, 0, 0, leftw, h, 0x08, 0x10, 0x1c);
    menu_rect(rgb, w, h, rx, 0, rightw, h, 0x08, 0x10, 0x1c);
    menu_rect(rgb, w, h, x0 - 2, 0, 2, h, 0x00, 0x1c, 0x2d);
    menu_rect(rgb, w, h, rx, 0, 2, h, 0x00, 0x1c, 0x2d);
    if (s < 3) s = 3;
    if (s > 7) s = 7;
    shell_clock(clk, date);
    shell_text_centered(rgb, w, h, 0, leftw, h * 4 / 100, "NAC", 2, 0x8e, 0x9d, 0xb4);
    if (clk[0])
        shell_text_centered(rgb, w, h, 0, leftw, y0 + h * 16 / 100, clk, s, 0xf5, 0xf6, 0xf9);
    if (date[0])
        shell_text_centered(rgb, w, h, 0, leftw, y0 + h * 16 / 100 + 7 * s + 14,
                            date, 2, 0x77, 0xd5, 0xbd);
    shell_text_centered(rgb, w, h, 0, leftw, h * 46 / 100, "EMU", 3, 0xae, 0xbb, 0xd1);
    shell_text_centered(rgb, w, h, 0, leftw, h * 46 / 100 + 7 * 3 + 12, "SHELL", 2,
                        0x5a, 0x6a, 0x80);
    shell_text_centered(rgb, w, h, 0, leftw, h - 20, "NO VEHICLE", 1, 0x5a, 0x6a, 0x80);
    /* right bar */
    shell_text_centered(rgb, w, h, rx, rightw, h * 4 / 100, "NAC", 2, 0x8e, 0x9d, 0xb4);
    shell_text_centered(rgb, w, h, rx, rightw, y0 + h * 24 / 100, "WHD", 4, 0xae, 0xbb, 0xd1);
    shell_text_centered(rgb, w, h, rx, rightw, y0 + h * 24 / 100 + 7 * 4 + 14,
                        "1920X720", 2, 0x77, 0xd5, 0xbd);
    shell_text_centered(rgb, w, h, rx, rightw, h * 52 / 100, "EMU", 3, 0xae, 0xbb, 0xd1);
    shell_text_centered(rgb, w, h, rx, rightw, h * 52 / 100 + 7 * 3 + 12, "SHELL", 2,
                        0x5a, 0x6a, 0x80);
    shell_text_centered(rgb, w, h, rx, rightw, h - 20, "NO VEHICLE", 1, 0x5a, 0x6a, 0x80);
    (void)y0; (void)ch;
}
#endif /* NAC_BRIDGE_DIAG_MENU */

/* ---- software compositor for the REAL HMI windows (NAC_RT_COMPOSE=1) ------
 * The stock HMI creates its WHD screen as several full-screen QQuickWindows
 * (background panel, carousel popup, the two real 320x720 status-bar screens,
 * welcome). The car's winston compositor is the piece that stacks those
 * surfaces at their stock zone geometry, and it cannot run under QEMU (no
 * /dev/galcore). This keeps the last real RGBA surface of every window and
 * recomposes the 1920x720 frame the same way:
 *   - every window is a full-screen surface; only its non-black pixels are
 *     visible over the windows below (the QML draws its content on the dark
 *     frame; black is what the vehicular compositor leaves transparent),
 *   - the factory content window (1280x720 item) is placed at the stock WHD
 *     content origin x=320 from ScreenAreas.ini [WHD] (FULLSCREEN=320 0 1280
 *     720),
 *   - the real status-bar windows arrive as full-width shared-pbuffer
 *     snapshots whose QML draws at viewport origin; comp_store crops each to
 *     its real 320 px strip (nac_statusbar_crop.h), so the LW bar composites
 *     at x=0 and the RW bar at x=1600 (fw - srf->w with the cropped strip).
 * Every pixel therefore comes from the real HMI; nothing is drawn here.
 * ------------------------------------------------------------------------- */
#define COMP_MAX 8
struct comp_surface {
    void *win;
    int role;                 /* 0 background, 1 welcome, 2 carousel, 3 LW bar, 4 RW bar, 5 popup */
    int has;
    int w, h;
    unsigned char *rgba;      /* last full-surface RGBA, bottom-up is not used (see store) */
};
static struct comp_surface comp_surfaces[COMP_MAX];
static int comp_surface_count;
static unsigned char *comp_canvas;    /* composed RGB24 (top-down) */
static int comp_canvas_w, comp_canvas_h;
static unsigned int comp_frames;

static int comp_role_of(void *window) {
    if (window && window == hmi_carousel_window) return 2;
    if (window && window == hmi_welcome_window) return 1;
    if (window && window == hmi_sidebar_lw_window) return 3;
    if (window && window == hmi_sidebar_rw_window) return 4;
    if (window && window == hmi_popup_window) return 5;
    return 0;   /* background / unknown popup */
}

static struct comp_surface *comp_surface_for(void *window) {
    if (!window) return 0;
    for (int i = 0; i < comp_surface_count; ++i)
        if (comp_surfaces[i].win == window) return &comp_surfaces[i];
    if (comp_surface_count >= COMP_MAX) return 0;
    struct comp_surface *srf = &comp_surfaces[comp_surface_count++];
    memset(srf, 0, sizeof(*srf));
    srf->win = window;
    srf->role = comp_role_of(window);
    return srf;
}

/* Store one rendered window surface (pixels are RGBA bottom-up from
 * glReadPixels; convert once to top-down RGBA). Black pixels are the
 * compositor-transparent ones (see header comment). Full-width role-3/4
 * surfaces (shared-pbuffer snapshots) are cropped to their real 320 px strip
 * before storage (nac_statusbar_crop.h): the role-4 strip then lands on the
 * right sidebar via the existing `fw - srf->w` placement below instead of at
 * x = 0 over the LW bar (the "double gear" of
 * notes/re/sidebar-double-gear-2026-12-10.md). */
static int comp_store(void *window, const unsigned char *rgba, int w, int h) {
    struct comp_surface *srf = comp_surface_for(window);
    struct nac_statusbar_crop crop;
    int store_w = w, store_x = 0;
    static int crop_logged;
    if (!srf || w <= 0 || h <= 0 || w > 4096 || h > 2160) return 0;
    if ((srf->role == NAC_ROLE_BAR_LW || srf->role == NAC_ROLE_BAR_RW) &&
        w > NAC_RT_WHD_SIDEBAR) {
        long left = nac_statusbar_count_visible(rgba, w, h, 0,
                                                NAC_RT_WHD_SIDEBAR, 8, 2);
        long right = nac_statusbar_count_visible(rgba, w, h,
                                                 w - NAC_RT_WHD_SIDEBAR,
                                                 NAC_RT_WHD_SIDEBAR, 8, 2);
        if (left >= 0 && right >= 0 &&
            nac_statusbar_crop_role(srf->role, w, rt_width(),
                                    nac_statusbar_side_is_right(left, right),
                                    &crop)) {
            store_w = crop.src_w; store_x = crop.src_x;
            if (crop_logged < 4) {
                crop_logged++;
                fprintf(stderr,
                        "NAC_RT_STATUSBAR_CROP role=%s window=%p snapshot=%dx%d "
                        "strip=%dx%d@%d place_x=%d side=%s\n",
                        srf->role == NAC_ROLE_BAR_RW ? "RW" : "LW", window, w, h,
                        crop.src_w, h, crop.src_x, crop.place_x,
                        crop.src_x ? "right" : "left");
            }
        }
    }
    /* Wave 12 diagnostic (first 8 calls only, no env knob): which fn/role/w/h
     * and post-crop dst_x actually store each window, so one gated run shows
     * where the RW bar (double-gear) pixels come from. */
    static unsigned comp_trace_store;
    if (comp_trace_store < 8) {
        comp_trace_store++;
        fprintf(stderr,
                "NAC_RT_COMP_TRACE fn=store role=%d w=%d h=%d dst_x=%d\n",
                srf->role, w, h, store_x);
    }
    if (!srf->rgba || srf->w != store_w || srf->h != h) {
        free(srf->rgba);
        srf->rgba = malloc((__SIZE_TYPE__)store_w * h * 4);
        if (!srf->rgba) { srf->w = srf->h = 0; srf->has = 0; return 0; }
        srf->w = store_w; srf->h = h;
    }
    for (int y = 0; y < h; ++y)
        memcpy(srf->rgba + (__SIZE_TYPE__)y * store_w * 4,
               rgba + (__SIZE_TYPE__)(h - 1 - y) * w * 4 + (__SIZE_TYPE__)store_x * 4,
               (__SIZE_TYPE__)store_w * 4);
    srf->has = 1;
    if (srf->role == 2) {
        /* The carousel is now the visible screen: drop stale surfaces of the
         * screens that preceded it (welcome). Without this the welcome logo
         * shows through the carousel's black gaps forever. */
        for (int i = 0; i < comp_surface_count; ++i) {
            if (comp_surfaces[i].win != window && comp_surfaces[i].role == 1 &&
                comp_surfaces[i].has) {
                comp_surfaces[i].has = 0;
                fprintf(stderr, "NAC_RT_COMPOSE_DROP role=welcome window=%p\n",
                        comp_surfaces[i].win);
            }
        }
    }
    return 1;
}

static void comp_blit(struct comp_surface *srf, unsigned char *dst, int cw, int ch,
                      int place_x, int place_y) {
    if (!srf->has || !srf->rgba) return;
    for (int y = 0; y < srf->h; ++y) {
        int dy = place_y + y;
        if (dy < 0 || dy >= ch) continue;
        const unsigned char *src = srf->rgba + (__SIZE_TYPE__)y * srf->w * 4;
        unsigned char *drow = dst + (__SIZE_TYPE__)dy * cw * 3;
        for (int x = 0; x < srf->w; ++x) {
            int dx = place_x + x;
            if (dx < 0 || dx >= cw) continue;
            const unsigned char *p = src + (__SIZE_TYPE__)x * 4;
            if (!p[0] && !p[1] && !p[2]) continue;   /* compositor-transparent */
            unsigned char *d = drow + (__SIZE_TYPE__)dx * 3;
            d[0] = p[0]; d[1] = p[1]; d[2] = p[2];
        }
    }
}

/* Per-sidebar capture at the window's own size. The compositor already holds a
 * full-surface RGBA image per grabbed QQuickWindow, so the status bars can be
 * streamed as their own frames instead of only inside the composited 1920-wide
 * surface (where the stock scene's content offset can hide them). Opt-in. */
static int sidebar_frames_enabled(void)
{
    const char *v = getenv("NAC_RT_SIDEBAR_FRAMES");
    return v && v[0] == '1';
}

static void send_sidebar_frames(void)
{
    static unsigned int sent;
    const int limit = 8;
    if (!sidebar_frames_enabled() || sent >= limit) return;
    for (int i = 0; i < comp_surface_count && sent < limit; ++i) {
        struct comp_surface *srf = &comp_surfaces[i];
        const char *side = 0;
        unsigned char *canvas;
        if (!srf->has || !srf->rgba || srf->w <= 0 || srf->h <= 0) continue;
        if (srf->role == 3) side = "LW";
        else if (srf->role == 4) side = "RW";
        else continue;
        canvas = malloc((__SIZE_TYPE__)srf->w * srf->h * 3);
        if (!canvas) continue;
        for (int y = 0; y < srf->h; ++y) {
            const unsigned char *src = srf->rgba + (__SIZE_TYPE__)y * srf->w * 4;
            unsigned char *drow = canvas + (__SIZE_TYPE__)y * srf->w * 3;
            for (int x = 0; x < srf->w; ++x) {
                const unsigned char *p = src + (__SIZE_TYPE__)x * 4;
                drow[x * 3 + 0] = p[0];
                drow[x * 3 + 1] = p[1];
                drow[x * 3 + 2] = p[2];
            }
        }
        stream_lock();
        fprintf(stderr, "NAC_RT_STATUSBAR_SIDEFRAME side=%s window=%p size=%dx%d seq=%u importance=8\n",
                side, srf->win, srf->w, srf->h, frame_seq);
        send_frame_packet(canvas, srf->w, srf->h);
        stream_unlock();
        free(canvas);
        sent++;
    }
}

/* Recompose the frame from the stored real surfaces and stream it. GUI thread
 * (swap) only; takes the stream lock itself. */
static void comp_recompose_and_send(int fw, int fh) {
    if (!comp_canvas || comp_canvas_w != fw || comp_canvas_h != fh) {
        free(comp_canvas);
        comp_canvas = malloc((__SIZE_TYPE__)fw * fh * 3);
        comp_canvas_w = fw; comp_canvas_h = fh;
        if (!comp_canvas) return;
    }
    memset(comp_canvas, 0, (__SIZE_TYPE__)fw * fh * 3);
    int content_w = hmi_carousel_item_w, content_h = hmi_carousel_item_h;
    int content_x = (content_w > 0 && content_w <= fw) ? (fw - content_w) / 2 : 0;
    /* compositing order: background, welcome, carousel, status bars, popups */
    for (int role = 0; role <= 5; ++role) {
        for (int i = 0; i < comp_surface_count; ++i) {
            struct comp_surface *srf = &comp_surfaces[i];
            if (!srf->has || srf->role != role) continue;
            if (role == 2 && srf->win != hmi_whd_shared_window && content_w > 0 && content_h > 0)
                comp_blit(srf, comp_canvas, fw, fh, content_x, 0);
            else if (role == 4 && srf->w > 0 && srf->w <= fw)
                comp_blit(srf, comp_canvas, fw, fh, fw - srf->w, 0);
            else
                comp_blit(srf, comp_canvas, fw, fh, 0, 0);
        }
    }
    /* Same Wave 12 diagnostic (first 8 calls): the RW strip placement the
     * recompositor actually uses this call, even when no crop fired. */
    static unsigned comp_trace_recompose;
    if (comp_trace_recompose < 8) {
        struct comp_surface *rw = 0;
        for (int i = 0; i < comp_surface_count; ++i)
            if (comp_surfaces[i].role == 4 && comp_surfaces[i].has) {
                rw = &comp_surfaces[i];
                break;
            }
        comp_trace_recompose++;
        fprintf(stderr,
                "NAC_RT_COMP_TRACE fn=recompose role=%d w=%d h=%d dst_x=%d\n",
                rw ? 4 : 0, rw ? rw->w : 0, rw ? rw->h : 0,
                rw ? fw - rw->w : -1);
    }
    cache_frame(comp_canvas, fw, fh);
#ifdef NAC_BRIDGE_DIAG_MENU
    if (screen_mode == 0) {
        stream_lock();
        send_frame_packet(comp_canvas, fw, fh);
        stream_unlock();
    }
#else
    stream_lock();
    if (hmi_whd_shared_window && hmi_last_rendered == hmi_whd_shared_window &&
        hmi_sidebar_lw_item && hmi_sidebar_rw_item) {
        /* The status line's data (a pulled clock/temperature) arrives a few
         * seconds after the sidebars attach, so the first post-attach swap is
         * usually still empty. Keep marking later swaps (a bounded, sparse
         * sample) so the host witness can choose a frame that actually has
         * the labels; the group dump stays on the first few swaps only. */
        static unsigned int witnessed_swaps;
        unsigned int n = witnessed_swaps++;
        if (n < 8 || (n % 30 == 0 && n < 400)) {
            if (n < 8) {
                hmi_dump_group_loaders(hmi_sidebar_lw_item);
                hmi_dump_group_loaders(hmi_sidebar_rw_item);
            }
            fprintf(stderr, "NAC_RT_STATUSBAR_FRAME seq=%u window=%p size=%dx%d swap=%u\n",
                    frame_seq, hmi_whd_shared_window, fw, fh, n);
        }
    }
    send_frame_packet(comp_canvas, fw, fh);
    stream_unlock();
    send_sidebar_frames();
#endif
    if ((++comp_frames % 30) == 1)
        fprintf(stderr, "NAC_RT_COMPOSE_FRAME n=%u surfaces=%d content=%dx%d@%d,0\n",
                comp_frames, comp_surface_count, content_w, content_h, content_x);
}

/* Real QImage pixels from a secondary QQuickWindow (QQuickWindow::grabWindow)
 * are top-down ARGB32; store them as the compositor's bottom-up RGBA surface.
 * Black/zero pixels stay compositor-transparent. See nac_hmi_trace.h. */
static int comp_store_qimage(void *window, const unsigned char *topdown,
                             int w, int h, int bpl) {
    struct comp_surface *srf = comp_surface_for(window);
    int role, x0 = 0, cw = w;
    if (!srf || !topdown || w <= 0 || h <= 0 || w > 4096 || h > 2160 || bpl < w * 4)
        return 0;
    role = srf->role;
    if (role == 3 || role == 4) {
        /* The status-bar QML item (320 px) is attached as the window content
         * item and renders at x=0 in its 1920-wide QQuickWindow; crop the bar
         * so the compositor can place it on the correct side. If the item was
         * positioned on the right instead, crop from the right. */
        int left_px = 0, right_px = 0;
        cw = w >= 320 ? 320 : w;
        for (int y = 0; y < h; y += 8) {
            const unsigned char *src = topdown + (__SIZE_TYPE__)y * bpl;
            for (int x = 0; x < cw; ++x) {
                if (src[x * 4] || src[x * 4 + 1] || src[x * 4 + 2]) left_px++;
                if (src[(w - cw + x) * 4] || src[(w - cw + x) * 4 + 1] ||
                    src[(w - cw + x) * 4 + 2]) right_px++;
            }
        }
        if (right_px > left_px) x0 = w - cw;
    }
    /* Same Wave 12 diagnostic (first 8 calls): the role and post-crop dst_x
     * the QImage path stores. */
    static unsigned comp_trace_qimage;
    if (comp_trace_qimage < 8) {
        comp_trace_qimage++;
        fprintf(stderr,
                "NAC_RT_COMP_TRACE fn=qimage role=%d w=%d h=%d dst_x=%d\n",
                role, w, h, x0);
    }
    if (!srf->rgba || srf->w != cw || srf->h != h) {
        free(srf->rgba);
        srf->rgba = malloc((__SIZE_TYPE__)cw * h * 4);
        if (!srf->rgba) { srf->w = srf->h = 0; srf->has = 0; return 0; }
        srf->w = cw; srf->h = h;
    }
    for (int y = 0; y < h; ++y) {
        const unsigned char *src = topdown + (__SIZE_TYPE__)y * bpl + (__SIZE_TYPE__)x0 * 4;
        unsigned char *dst = srf->rgba + (__SIZE_TYPE__)y * cw * 4;
        for (int x = 0; x < cw; ++x) {
            unsigned char b = src[x * 4], g = src[x * 4 + 1], r = src[x * 4 + 2];
            unsigned char a = src[x * 4 + 3];
            if (!a || (!r && !g && !b)) {
                dst[x * 4] = dst[x * 4 + 1] = dst[x * 4 + 2] = dst[x * 4 + 3] = 0;
            } else {
                dst[x * 4] = r; dst[x * 4 + 1] = g; dst[x * 4 + 2] = b;
                dst[x * 4 + 3] = 255;
            }
        }
    }
    srf->has = 1;
    return 1;
}

/* GUI thread: after a sidebar grab, recompose immediately; the main swap that
 * would normally compose may not happen again while the scene is idle. */
static void comp_flush_after_grab(void) {
    if (!compose_mode) return;
    comp_recompose_and_send(rt_width(), rt_height());
}

#ifdef NAC_BRIDGE_DIAG_MENU
/* Send a CONTENT-sized frame, composited into the WHD shell when needed. */
static void present_content(const unsigned char *content, int cw, int ch) {
    int fw = rt_width(), fh = rt_height();
    int x0, y0, lcw, lch;
    layout_for_frame(fw, fh, &x0, &y0, &lcw, &lch);
    int plain = !shell_mode || (x0 == 0 && y0 == 0 && lcw == fw && lch == fh) ||
                cw != lcw || ch != lch;
    unsigned char *rgb = 0;
    if (!plain) {
        rgb = malloc((__SIZE_TYPE__)fw * fh * 3);
        if (rgb) {
            menu_rect(rgb, fw, fh, 0, 0, fw, fh, 0x05, 0x0b, 0x12);
            for (int y = 0; y < ch; ++y)
                memcpy(rgb + ((__SIZE_TYPE__)(y + y0) * fw + x0) * 3,
                       content + (__SIZE_TYPE__)y * cw * 3, (__SIZE_TYPE__)cw * 3);
            shell_sidebars(rgb, fw, fh, x0, y0, cw, ch);
            if (!shell_logged) {
                shell_logged = 1;
                fprintf(stderr, "NAC_RT_WHDSHELL=1 frame=%dx%d content=%dx%d origin=%d,%d "
                        "note=emulator-rendered-sidebars factory_statusbars=unproven\n",
                        fw, fh, cw, ch, x0, y0);
            }
        }
    }
    stream_lock();
    if (rgb) send_frame_packet(rgb, fw, fh);
    else send_frame_packet(content, cw, ch);
    stream_unlock();
    free(rgb);
}
#endif /* NAC_BRIDGE_DIAG_MENU */

/* Send a full factory frame (content is at the frame origin in the pbuffer).
 * Without NAC_BRIDGE_DIAG_MENU this is a straight pass-through of the real
 * frame; the shell/placement variant is diagnostic-only. */
static void present_factory(const unsigned char *frame, int fw, int fh) {
#ifdef NAC_BRIDGE_DIAG_MENU
    int x0, y0, cw, ch;
    layout_for_frame(fw, fh, &x0, &y0, &cw, &ch);
    if (!shell_mode || (x0 == 0 && y0 == 0 && cw == fw && ch == fh) ||
        cw > fw || ch > fh) {
        stream_lock();
        send_frame_packet(frame, fw, fh);
        stream_unlock();
        return;
    }
    unsigned char *content = malloc((__SIZE_TYPE__)cw * ch * 3);
    if (!content) {
        stream_lock();
        send_frame_packet(frame, fw, fh);
        stream_unlock();
        return;
    }
    for (int y = 0; y < ch; ++y)
        memcpy(content + (__SIZE_TYPE__)y * cw * 3,
               frame + (__SIZE_TYPE__)y * fw * 3, (__SIZE_TYPE__)cw * 3);
    present_content(content, cw, ch);
    free(content);
#else
    stream_lock();
    unsigned int seq = frame_seq;
    send_frame_packet(frame, fw, fh);
    const char *tour = getenv("NAC_RT_SCREEN_TOUR");
    if (tour && *tour == '1' && stream_sock >= 0 && frame_seq != seq)
        fprintf(stderr, "NAC_TOUR_GL_FRAME seq=%u\n", seq);
    stream_unlock();
#endif
}

#ifdef NAC_BRIDGE_DIAG_MENU
/* One visible page per carousel tile: the user can always see that the click
 * did something. The real Media/Phone/etc processes are not part of this
 * diagnostic boot, so the page says so explicitly and shows the stock
 * applicationChanged counter (proves the genuine activation ran). */
static void render_app_page(void) {
    int w, h;
    if (!ui_content_size(&w, &h)) return;
    if (app_page < 0 || app_page >= 6) return;
    unsigned char *rgb = malloc((__SIZE_TYPE__)w * h * 3);
    if (!rgb) return;
    struct menu_geometry g = menu_geometry(w, h);
    const int unit = text_unit_for(w, h);
    const int title_big = text_scale_unit_for(w, h);
    const int margin = px_scale_for(w, 24);
    char line[128];
    int y;
    menu_rect(rgb, w, h, 0, 0, w, h, 0x0d, 0x1b, 0x2a);
    menu_rect(rgb, w, h, 0, 0, w, g.header_h, 0x16, 0x26, 0x3d);
    menu_rect(rgb, w, h, 0, g.header_h - 2, w, 2, 0x77, 0xd5, 0xbd);
    menu_text(rgb, w, h, g.title_x, g.title_y_big, "EMULATOR PAGE",
              title_big, 0xae, 0xbb, 0xd1);
    menu_text(rgb, w, h, g.title_x, g.title_y_small, app_titles[app_page],
              title_big, 0xff, 0xff, 0xff);
    menu_rect(rgb, w, h, g.back_x, g.back_y, g.back_w, g.back_h, 0x2b, 0x3d, 0x57);
    menu_text(rgb, w, h, g.back_x + px_scale_for(w, 18),
              g.back_y + (g.back_h - 7 * title_big) / 2, "BACK", title_big,
              0xff, 0xff, 0xff);
    y = g.row_y0;
    int step = 8 * unit + 10;
    menu_text(rgb, w, h, margin, y, "STOCK CAROUSEL ACTIVATION WAS SENT TO THE MASTER.",
              unit, 0x7f, 0xe0, 0xb0);
    y += step;
    snprintf(line, sizeof(line), "CAROUSEL HANDLER APPLICATIONCHANGED COUNT: %u",
             hmi_application_changed_count);
    menu_text(rgb, w, h, margin, y, line, unit, 0xae, 0xbb, 0xd1);
    y += step * 2;
    menu_text(rgb, w, h, margin, y, "THE REAL APPLICATION PROCESS IS NOT PART OF THIS",
              unit, 0x8e, 0x9d, 0xb4);
    y += step;
    menu_text(rgb, w, h, margin, y, "DIAGNOSTIC BOOT, SO THIS EMULATOR PAGE REPRESENTS IT.",
              unit, 0x8e, 0x9d, 0xb4);
    y += step * 2;
    menu_text(rgb, w, h, margin, y, "BACK RETURNS TO THE FACTORY CAROUSEL.",
              unit, 0xf5, 0xf6, 0xf9);
    menu_rect(rgb, w, h, margin, g.status_y, w - 2 * margin, g.status_h, 0x10, 0x1c, 0x2c);
    snprintf(line, sizeof(line), "OPEN  %s  (EMULATOR PAGE)", app_titles[app_page]);
    menu_text(rgb, w, h, margin + px_scale_for(w, 12),
              g.status_y + (g.status_h - 7 * unit) / 2, line, unit, 0x7f, 0xe0, 0xb0);
    menu_text(rgb, w, h, margin, g.footer_y, "EMULATOR PAGE - NOT A VEHICLE SCREEN",
              unit, 0x8e, 0x9d, 0xb4);
    present_content(rgb, w, h);
    free(rgb);
    fprintf(stderr, "NAC_MENU_APP id=%s open=1 page=%d\n", app_ids[app_page], app_page);
}

static void stream_cached(const char *overlay) {
    int fw = rt_width(), fh = rt_height();
    int x0, y0, cw, ch;
    layout_for_frame(fw, fh, &x0, &y0, &cw, &ch);
    if (!cached_frame || cached_w <= 0 || cached_h <= 0) return;
    if (compose_mode) {
        /* cached_frame is the last composed REAL frame: restore it 1:1. */
        int w = fw, h = fh;
        unsigned char *rgb = malloc((__SIZE_TYPE__)w * h * 3);
        if (!rgb) return;
        memset(rgb, 0, (__SIZE_TYPE__)w * h * 3);
        stream_lock();
        int rows = cached_h < h ? cached_h : h;
        int cols = cached_w < w ? cached_w : w;
        for (int y = 0; y < rows; ++y)
            memcpy(rgb + (__SIZE_TYPE__)y * w * 3,
                   cached_frame + (__SIZE_TYPE__)y * cached_w * 3, (__SIZE_TYPE__)cols * 3);
        stream_unlock();
        if (overlay && *overlay) {
            struct menu_geometry g = menu_geometry(w, h);
            menu_rect(rgb, w, h, 0, g.overlay_y, w, g.overlay_h, 0x10, 0x1c, 0x2c);
            menu_text(rgb, w, h, px_scale_for(w, 16), g.overlay_text_y, overlay,
                      text_scale_unit_for(w, h), 0x7f, 0xe0, 0xb0);
        }
        present_content(rgb, w, h);
        free(rgb);
        return;
    }
    int w = cw, h = ch;
    unsigned char *rgb = malloc((__SIZE_TYPE__)w * h * 3);
    if (!rgb) return;
    /* Crop the factory content (it was captured at the pbuffer origin). */
    memset(rgb, 0, (__SIZE_TYPE__)w * h * 3);
    stream_lock();
    int rows = cached_h < h ? cached_h : h;
    int cols = cached_w < w ? cached_w : w;
    for (int y = 0; y < rows; ++y)
        memcpy(rgb + (__SIZE_TYPE__)y * w * 3, cached_frame + (__SIZE_TYPE__)y * cached_w * 3,
               (__SIZE_TYPE__)cols * 3);
    stream_unlock();
    if (menu_button) {
        struct menu_geometry g = menu_geometry(w, h);
        int s = g.carousel_button_size;
        menu_rect(rgb, w, h, g.carousel_button_x, g.carousel_button_y, s, s, 0x0a, 0x14, 0x20);
        menu_rect(rgb, w, h, g.carousel_button_x + 1, g.carousel_button_y + 1, s - 2, 1, 0x77, 0xd5, 0xbd);
        menu_rect(rgb, w, h, g.carousel_button_x + 1, g.carousel_button_y + s - 2, s - 2, 1, 0x77, 0xd5, 0xbd);
        menu_rect(rgb, w, h, g.carousel_button_x + 1, g.carousel_button_y + 1, 1, s - 2, 0x77, 0xd5, 0xbd);
        menu_rect(rgb, w, h, g.carousel_button_x + s - 2, g.carousel_button_y + 1, 1, s - 2, 0x77, 0xd5, 0xbd);
        menu_triangle(rgb, w, h, g.carousel_button_x + s / 4, g.carousel_button_y + s / 4,
                      s / 2, 0xae, 0xbb, 0xd1);
    }
    if (overlay && *overlay) {
        struct menu_geometry g = menu_geometry(w, h);
        menu_rect(rgb, w, h, 0, g.overlay_y, w, g.overlay_h, 0x10, 0x1c, 0x2c);
        menu_text(rgb, w, h, px_scale_for(w, 16), g.overlay_text_y, overlay,
                  text_scale_unit_for(w, h), 0x7f, 0xe0, 0xb0);
    }
    present_content(rgb, w, h);
    free(rgb);
}

static void render_menu(void) {
    int w, h;
    if (!ui_content_size(&w, &h)) return;
    unsigned char *rgb = malloc((__SIZE_TYPE__)w * h * 3);
    if (!rgb) return;
    struct menu_geometry g = menu_geometry(w, h);
    const int unit = text_unit_for(w, h), title_big = text_scale_unit_for(w, h);
    const int big = g.label_scale > 0 ? g.label_scale : title_big;
    const int margin = px_scale_for(w, 24);
    menu_rect(rgb, w, h, 0, 0, w, h, 0x0d, 0x1b, 0x2a);
    menu_rect(rgb, w, h, 0, 0, w, g.header_h, 0x16, 0x26, 0x3d);
    menu_rect(rgb, w, h, 0, g.header_h - 2, w, 2, 0x77, 0xd5, 0xbd);
    menu_text(rgb, w, h, g.title_x, g.title_y_big, "SETTINGS", title_big, 0xae, 0xbb, 0xd1);
    menu_text(rgb, w, h, g.title_x, g.title_y_small, "PATCHES & PAYLOADS", title_big,
              0xff, 0xff, 0xff);
    menu_rect(rgb, w, h, g.back_x, g.back_y, g.back_w, g.back_h, 0x2b, 0x3d, 0x57);
    menu_text(rgb, w, h, g.back_x + px_scale_for(w, 18),
              g.back_y + (g.back_h - 7 * title_big) / 2,
              "BACK", title_big, 0xff, 0xff, 0xff);
    for (int i = 0; i < NAC_PAYLOADS; ++i) {
        int y = menu_row_top(&g, i);
        int on = payload_is_on(payload_ids[i]);
        menu_rect(rgb, w, h, g.row_x, y, g.row_x2 - g.row_x, g.row_h,
                  i % 2 ? 0x14 : 0x18, 0x25, 0x38);
        menu_rect(rgb, w, h, g.row_x, y, px_scale_for(w, 4), g.row_h, 0x77, 0xd5, 0xbd);
        char line[96];
        snprintf(line, sizeof(line), "%d  %s", i + 1, payload_labels[i]);
        menu_text(rgb, w, h, g.row_x + g.label_dx, y + g.label_dy, line, big,
                  0xf5, 0xf6, 0xf9);
        menu_rect(rgb, w, h, g.pill_x, y + g.pill_dy, g.pill_w, g.pill_h,
                  on ? 0x1b : 0x33, on ? 0x7f : 0x3a, on ? 0x5a : 0x44);
        menu_text(rgb, w, h, g.pill_x + px_scale_for(w, 22),
                  y + g.pill_dy + (g.pill_h - 7 * big) / 2, on ? "ON" : "OFF", big,
                  0xff, 0xff, 0xff);
    }
    menu_rect(rgb, w, h, margin, g.status_y, w - 2 * margin, g.status_h,
              0x10, 0x1c, 0x2c);
    menu_text(rgb, w, h, margin + px_scale_for(w, 12),
              g.status_y + (g.status_h - 7 * big) / 2,
              menu_status, big, 0x7f, 0xe0, 0xb0);
    menu_text(rgb, w, h, margin, g.footer_y,
              menu_button ? "TOUCH A ROW TO TOGGLE  /  BACK -> CAROUSEL"
                          : "TOUCH A ROW TO TOGGLE  /  RUNTIME STATE IN /RUN", unit,
              0x8e, 0x9d, 0xb4);
    present_content(rgb, w, h);
    free(rgb);
    fprintf(stderr, "NAC_MENU_FRAME mode=%d status=%s unit=%d pitch=%d\n",
            screen_mode, menu_status, unit, g.row_pitch);
}
/* ---- native tile navigation: forward declarations (implemented after the
 * menu renderer, before stream_frame; menu_action publishes requests). ---- */
static void nav_request(int tile, int px, int py);
static void nav_wake_gui(void);

static void menu_action(int type, unsigned int x, unsigned int y) {
    if (!interactive_mode) return;
    if (type == 1) { pending_press = 1; pending_x = (int)x; pending_y = (int)y; return; }
    if (type != 2 || !pending_press) return;
    pending_press = 0;
    int fw = rt_width(), fh = rt_height();
    int x0, y0, cw, ch;
    layout_for_frame(fw, fh, &x0, &y0, &cw, &ch);
    if (cw <= 0 || ch <= 0 || fw <= 0 || fh <= 0) return;
    int px = pending_x, py = pending_y;      /* frame (viewer) coordinates */
    /* Page space: the payload/app pages are drawn at the same size they are
     * hit-tested (full frame in compose/normal mode, content rect in the
     * opt-in drawn-shell mode). */
    int uw = fw, uh = fh;
    ui_content_size(&uw, &uh);
    int ux = px, uy = py;
    if (!compose_mode && shell_mode) { ux = px - x0; uy = py - y0; }
    struct menu_geometry g = menu_geometry(uw, uh);
    if (screen_mode == 1) {
        if (ux < 0 || ux >= uw || uy < 0 || uy >= uh) return;
        if (ux >= g.back_x && ux <= g.back_x + g.back_w &&
            uy >= g.back_y && uy <= g.back_y + g.back_h) {
            screen_mode = 0;
            snprintf(menu_status, sizeof(menu_status), "BACK TO CAROUSEL");
            fprintf(stderr, "NAC_MENU_BACK x=%d y=%d\n", px, py);
            stream_cached(0);
            return;
        }
        for (int i = 0; i < NAC_PAYLOADS; ++i) {
            int y0r = menu_row_top(&g, i);
            if (ux >= g.row_x && ux <= g.row_x2 && uy >= y0r && uy < y0r + g.row_h) {
                int on = payload_is_on(payload_ids[i]);
                char cmd[256], detail[96];
                snprintf(cmd, sizeof(cmd),
                         "/bin/sh /etc/nac-payloads/scripts/%s.sh %s >/dev/null 2>&1",
                         payload_ids[i], on ? "revert" : "apply");
                int rc = system(cmd);
                payload_status(payload_ids[i], detail, sizeof(detail));
                if (detail[0])
                    snprintf(menu_status, sizeof(menu_status), "%s  %s",
                             on ? "REVERTED" : "APPLIED", detail);
                else
                    snprintf(menu_status, sizeof(menu_status), "%s  %s (RC=%d)",
                             on ? "REVERTED" : "APPLIED", payload_labels[i], rc);
                fprintf(stderr, "NAC_MENU_TOGGLE id=%s action=%s rc=%d status=%s\n",
                        payload_ids[i], on ? "revert" : "apply", rc, menu_status);
                render_menu();
                return;
            }
        }
        return;
    }
    if (screen_mode == 2) {
        if (ux < 0 || ux >= uw || uy < 0 || uy >= uh) return;
        if (ux >= g.back_x && ux <= g.back_x + g.back_w &&
            uy >= g.back_y && uy <= g.back_y + g.back_h) {
            int page = app_page;
            app_page = -1;
            screen_mode = 0;
            if (page >= 0) {
                fprintf(stderr, "NAC_MENU_APP_BACK id=%s\n", app_ids[page]);
                fprintf(stderr, "NAC_MENU_BACK x=%d y=%d\n", px, py);
            }
            stream_cached(0);
            return;
        }
        return;
    }
    /* Factory carousel: hit tests are in CONTENT coordinates. At WHD the
     * content is 1280x720 at x=320 (ScreenAreas.ini [WHD]); scaling by the full
     * 1920 frame used to send the right column into the dead zone. */
    int lx = px - x0, ly = py - y0;
    int inside = lx >= 0 && lx < cw && ly >= 0 && ly < ch;
    if (!inside) {
        fprintf(stderr, "NAC_MENU_HINT x=%d y=%d outside=content\n", px, py);
        return;
    }
    if (menu_button && !compose_mode) {
        if (lx >= g.carousel_button_x && lx < g.carousel_button_x + g.carousel_button_size &&
            ly >= g.carousel_button_y && ly < g.carousel_button_y + g.carousel_button_size) {
            screen_mode = 1;
            snprintf(menu_status, sizeof(menu_status), "SELECT A PATCH TO TOGGLE");
            fprintf(stderr, "NAC_MENU_OPEN x=%d y=%d button=%d\n", px, py,
                    g.carousel_button_size);
            render_menu();
            return;
        }
    }
    int tile_x = px_scale_for(cw, 310);
    int tile_y = ch * 320 / NAC_RT_SD_H;
    if (!menu_button && ly >= tile_y && lx < tile_x) {
        screen_mode = 1;
        snprintf(menu_status, sizeof(menu_status), "SELECT A PATCH TO TOGGLE");
        fprintf(stderr, "NAC_MENU_OPEN x=%d y=%d tile=%dx%d\n", px, py, tile_x, tile_y);
        render_menu();
    } else if (nav_mode) {
        int tile = carousel_tile_at(lx, ly, cw, ch);
        if (tile >= 0) {
            nav_request(tile, lx, ly);
            nav_wake_gui();
            if (shell_mode && tile != 4 && tile < 6) {
                app_page = tile;
                screen_mode = 2;
                render_app_page();
            } else if (!cached_frame) {
                stream_cached("NAVIGATION REQUESTED");
            }
        } else {
            stream_cached("TOUCH A CAROUSEL TILE");
            fprintf(stderr, "NAC_MENU_NAV_DEAD x=%d y=%d\n", px, py);
        }
    } else {
        stream_cached("TOUCH THE BOTTOM-LEFT TILE FOR PATCHES");
        fprintf(stderr, "NAC_MENU_HINT x=%d y=%d\n", px, py);
    }
}
#endif /* NAC_BRIDGE_DIAG_MENU */

/* Received-time clock: CLOCK_MONOTONIC when the C library resolves it (the
 * guest glibc 2.18 does), else the process CPU clock, which only makes the
 * nav cooldown shorter - never a stall (every use is iteration-bounded). */
static __SIZE_TYPE__ nac_now_ms(void) {
    static int (*get_time)(int, struct timespec_glibc *);
    static int clock_id = -1;   /* -1 unresolved, else the id that worked */
    struct timespec_glibc ts;
    if (clock_id < 0) {
        clock_id = 0;
        get_time = dlsym((void *)0, "clock_gettime");
        if (get_time && get_time(1 /* CLOCK_MONOTONIC */, &ts) == 0) clock_id = 1;
        else if (get_time && get_time(2 /* CLOCK_PROCESS_CPUTIME_ID */, &ts) == 0) clock_id = 2;
    }
    if (!get_time || clock_id == 0 || get_time(clock_id, &ts) != 0) return 0;
    return (__SIZE_TYPE__)ts.tv_sec * 1000u + (__SIZE_TYPE__)(ts.tv_nsec / 1000000);
}

/* ---------------------------------------------------------------------------
 * Native tile navigation: carousel click -> stock BaseScreen/BaseButton path.
 *
 * The factory compiled Screen (MenuPopup_GeneralMenuLogic) consumes raw QML
 * mouse events at the root by design, and the vehicle routes touch through
 * winston -> InputEvents, which does not exist under QEMU. The stock, non-touch
 * completion is the rotary-knob path:
 *     BaseScreen::setFocusIndex(i) -> BaseScreen::activateCurrentFocusItem()
 *     -> BaseButton::activate() -> the button's own ~50 ms QTimer
 *     -> onActivationTimeout() -> released/clicked -> QML onClicked
 *     -> CCarouselHandler::applicationChanged(i) -> master-client app switch.
 * Every step needs the Qt GUI thread (timers, focus, signal emission), so the
 * NACI socket thread never calls it: it publishes a request into a newest-wins
 * slot and returns. The GUI thread drains the slot from
 *   - eglSwapBuffers (QSG_RENDER_LOOP=basic renders on the GUI thread),
 *   - an interposed QCoreApplication::sendPostedEvents (the factory HMI's own
 *     event-loop heartbeat, pass-through via dlsym(RTLD_NEXT)),
 *   - a QTimer::singleShot arm for the "HMI renders nothing any more" case:
 *     the first request wakes the GUI thread once, and while a delivered tile
 *     can still be on screen the arm re-arms itself so late QML property
 *     cascades still see the witness pointer only while it is alive.
 *
 * Slot ownership: socket thread writes the slot (nav_index/nav_seq/payload/
 * timestamp), GUI thread writes nav_taken_seq + the delivered/failed counters.
 * Both sides touch it only under queue_lock with short, allocation-free
 * critical sections, so a socket always gets the lock back promptly even while
 * the GUI thread sits inside Qt.
 * ------------------------------------------------------------------------- */
static volatile int nav_index = -1;       /* newest requested tile (-1 = none) */
static volatile unsigned int nav_seq;     /* requests published so far */
static volatile unsigned int nav_taken_seq;
static volatile int nav_px_for_delivery, nav_py_for_delivery;  /* with the slot */
static volatile int nav_created_mono;     /* CLOCK_MONOTONIC ms at publish (TTL) */
static volatile unsigned int nav_delivered, nav_failed;
static unsigned int nav_last_index;       /* last tile that activated */
static __SIZE_TYPE__ nav_last_mono;       /* last delivery (cooldown) */
static int nav_gui_login;                 /* the first GUI-thread pass is pending */
/* The Qt GUI thread, learned on the first eglSwapBuffers (QSG_RENDER_LOOP=basic
 * swaps there). The nav driver refuses every other thread: the activation API
 * starts a QTimer and touches QML focus, so it must never run on the socket
 * thread even if some Qt caller reaches the sendPostedEvents hook from there. */
static void *nav_gui_thread;
static int nav_arm_live;                  /* arm timer currently running */
static __SIZE_TYPE__ nav_last_wake_mono;  /* last QWindow::requestUpdate wake */
static unsigned int nav_wake_count;       /* wakeups posted (diagnostic) */
static int statbar_requested;             /* real status bars requested once */
static int nav_woke_once;                 /* at least one wake posted */
static void *nav_release_button;          /* tile of the last delivery, detached later */
static int nav_release_pending;
#ifdef NAC_BRIDGE_DIAG_MENU
static char nav_hint_line[96];            /* failure text painted on the carousel */
#endif

#define NAC_NAV_DEFAULT_TICK_MS 60
#define NAC_NAV_DEFAULT_TTL_MS 1500

/* The input queue spinlock (defined with the input ring below) is reused as the
 * nav slot lock: short, allocation-free critical sections on both sides. */
static void queue_lock(void);
static void queue_unlock(void);
static void deliver_nav_requests(void);
static int nav_arm_pending(void);
static void nav_arm(void);
static int window_in_top_level_list(void *win);

static int env_flag(const char *name) {
    const char *v = getenv(name);
    return v && v[0] == '1' && !v[1];
}

static int env_millis(const char *name, int fallback) {
    const char *v = getenv(name);
    int value = 0;
    if (!v || !*v) return fallback;
    for (; *v; ++v) {
        if (*v < '0' || *v > '9') return fallback;
        value = value * 10 + (*v - '0');
        if (value > 60000) return fallback;
    }
    if (value <= 0) return fallback;
    return value;
}

/* Called once on the GUI thread (first eglSwapBuffers). interactive_mode is
 * tested first, so the non-interactive witnesses are unchanged. */
static void nav_init(void) {
    if (!interactive_mode || !env_flag("NAC_RT_NAVIGATE")) return;
    /* NAC_RT_PAYLOAD_MENU=2: the payload page gets its own carousel button so
     * the factory Settings/Climate tile keeps its normal meaning. Clicking the
     * page button opens it again and BACK returns like before. */
#ifdef NAC_BRIDGE_DIAG_MENU
    menu_button = menu_level >= 2;
#endif
    nav_mode = 1;
    nav_tick_ms = env_millis("NAC_RT_NAV_TICK_MS", NAC_NAV_DEFAULT_TICK_MS);
    nav_ttl_ms = env_millis("NAC_RT_NAV_TTL_MS", NAC_NAV_DEFAULT_TTL_MS);
    if (nav_tick_ms < 10) nav_tick_ms = 10;
    if (nav_tick_ms > 1000) nav_tick_ms = 1000;
    if (nav_ttl_ms < 100) nav_ttl_ms = 100;
    if (nav_ttl_ms > 15000) nav_ttl_ms = 15000;
    if (nav_ttl_ms <= nav_tick_ms) nav_ttl_ms = nav_tick_ms * 2;
#ifdef NAC_BRIDGE_DIAG_MENU
    fprintf(stderr, "NAC_MENU_NAV_ENABLED tick_ms=%d ttl_ms=%d payload_menu=%d%s\n",
            nav_tick_ms, nav_ttl_ms, menu_level,
            menu_button ? " (carousel button owns the page)" : " (bottom-left tile owns the page)");
#else
    fprintf(stderr, "NAC_MENU_NAV_ENABLED tick_ms=%d ttl_ms=%d payload_menu=0 note=diag-menu-not-compiled\n",
            nav_tick_ms, nav_ttl_ms);
#endif
}

/* Publish a tile request (socket thread). Newest wins. */
static void nav_request(int tile, int px, int py) {
    unsigned int seq;
    queue_lock();
    nav_index = tile;
    nav_px_for_delivery = px;
    nav_py_for_delivery = py;
    nav_created_mono = (int)nac_now_ms();
    seq = ++nav_seq;
    queue_unlock();
    fprintf(stderr, "NAC_MENU_NAV_REQUEST tile=%d seq=%u px=%d py=%d\n", tile, seq, px, py);
}

/* Blocking QTimer::singleShot(ms, receiver, slot) on the GUI thread. The
 * fire-time check keeps the bound tight under TCG (Qt timers have ~5% slack,
 * and a coarse re-arm would leave requests in the slot for a long time). */
#ifdef NAC_BRIDGE_DIAG_MENU
static int nav_ui_wait_ms(int total_ms) {
    void (*start_timer)(void *, int) = dlsym((void *)0, "_ZN6QTimer5startEi");
    void *(*timer_ctor)(void *, void *) = dlsym((void *)0, "_ZN6QTimerC1EP7QObject");
    __SIZE_TYPE__ began = nac_now_ms();
    if (!start_timer || !timer_ctor) { usleep((unsigned)total_ms * 1000); return 0; }
    unsigned char storage[160];   /* QTimer = QObject object + timer fields */
    timer_ctor(storage, (void *)0);
    start_timer(storage, total_ms < 1 ? 1 : total_ms);
    int spins = 0;
    for (;;) {
        if (nac_now_ms() - began >= (__SIZE_TYPE__)total_ms || ++spins > 40000000) return 1;
    }
}

/* One line on the cached carousel frame: no navigation failure is ever silent. */
static void nav_hint(const char *line, int hold_ms) {
    if (!line || !*line) return;
    int fw = rt_width(), fh = rt_height();
    int x0, y0, cw, ch;
    layout_for_frame(fw, fh, &x0, &y0, &cw, &ch);
    if (compose_mode) { cw = fw; ch = fh; }
    if (cw <= 0 || ch <= 0 || cw > 4096 || ch > 2160) return;
    int w = cw, h = ch;
    unsigned char *rgb = malloc((__SIZE_TYPE__)w * h * 3);
    if (!rgb) return;
    memset(rgb, 0, (__SIZE_TYPE__)w * h * 3);
    stream_lock();
    if (cached_frame && cached_w > 0 && cached_h > 0) {
        int rows = cached_h < h ? cached_h : h;
        int cols = cached_w < w ? cached_w : w;
        for (int y = 0; y < rows; ++y)
            memcpy(rgb + (__SIZE_TYPE__)y * w * 3,
                   cached_frame + (__SIZE_TYPE__)y * cached_w * 3, (__SIZE_TYPE__)cols * 3);
    } else {
        menu_rect(rgb, w, h, 0, 0, w, h, 0x0d, 0x1b, 0x2a);   /* studio backdrop */
    }
    stream_unlock();
    struct menu_geometry g = menu_geometry(w, h);
    menu_rect(rgb, w, h, 0, g.overlay_y, w, g.overlay_h, 0x10, 0x1c, 0x2c);
    menu_text(rgb, w, h, px_scale_for(w, 16), g.overlay_text_y, line,
              text_scale_unit_for(w, h), 0x7f, 0xe0, 0xb0);
    present_content(rgb, w, h);
    free(rgb);
    if (hold_ms > 0) nav_ui_wait_ms(hold_ms);   /* let the viewer show it */
}
#endif /* NAC_BRIDGE_DIAG_MENU */

/* The carousel tile map, exactly as the stock non-interactive witness uses it:
 * SD 800x480 layout of MenuPopup_GeneralMenuLogic.qml
 *   left  column x 0..310  -> Media y 0..160, Nav 160..320, Settings 320..480
 *   right column x 490..800 -> Phone y 0..160, Internet 160..320, Drive 320..480
 * mapped onto the live frame; indexes match focusableItems[]
 * [Media, Phone, Nav, Internet, Settings, Drive]. */
static int carousel_tile_at(int x, int y, int cw, int ch) {
    const int left2 = px_scale_for(cw, 310), right1 = px_scale_for(cw, 490);
    const int row2 = ch * 160 / NAC_RT_SD_H;
    const int row3 = ch * 320 / NAC_RT_SD_H;
    if (x < left2 && y < row2) return 0;    /* Media */
    if (x >= right1 && y < row2) return 1;  /* Phone */
    if (x < left2 && y < row3) return 2;    /* Navigation */
    if (x >= right1 && y < row3) return 3;  /* Internet/Apps */
    if (x < left2) return 4;                /* Settings/Climate (bottom-left) */
    if (x >= right1) return 5;              /* Drive */
    return -1;
}

/* Stock focus + activate for one tile. GUI thread only.
 * Returns 1 when the tile activated (the stock applicationChanged body ran). */
static int nav_activate_tile(int tile, const char **why) {
    *why = 0;
    if (!hmi_carousel_item) { *why = "no_screen"; return 0; }
    if (hmi_carousel_hidden) { *why = "hidden"; return 0; }
    /* The QML engine dlopens the UiKit plugin into the LOCAL scope: resolve it
     * only through an explicit RTLD_NOLOAD handle (never RTLD_NEXT), and only
     * call it from the GUI thread. */
    void *uikit = hmi_uikit_handle();
    if (!uikit) { *why = "no_api"; return 0; }
    void (*set_focus)(void *, int) = dlsym(uikit, "_ZN10BaseScreen13setFocusIndexEi");
    int (*count)(void *) = dlsym(uikit, "_ZNK10BaseScreen19focusableItemsCountEv");
    void *(*item_at)(void *, int) = dlsym(uikit, "_ZNK10BaseScreen13focusableItemEi");
    void (*button_activate)(void *) = dlsym(uikit, "_ZN10BaseButton8activateEv");
    void (*activate_focus)(void *) = dlsym(uikit, "_ZN10BaseScreen24activateCurrentFocusItemEv");
    if (!set_focus || !count || !item_at || (!activate_focus && !button_activate)) {
        *why = "no_api";
        return 0;
    }
    int total = count(hmi_carousel_item);
    if (total <= 0 || tile < 0 || tile >= total) {
        fprintf(stderr, "NAC_MENU_NAV_NO_TILE tile=%d count=%d\n", tile, total);
        *why = "no_tile";
        return 0;
    }
    void *item = item_at(hmi_carousel_item, tile);
    if (!item) {
        fprintf(stderr, "NAC_MENU_NAV_NO_ITEM tile=%d\n", tile);
        *why = "no_tile";
        return 0;
    }
    /* Window-level delivery only reaches a tile that is visible, enabled,
     * attached to the carousel window and inside it. Unknown does not filter,
     * a definite "no" refuses (the point is never to activate what a click
     * could not have hit). */
    int shown = hmi_item_inside_window(item, (double)nav_px_for_delivery,
                                       (double)nav_py_for_delivery);
    if (shown == 0) {
        fprintf(stderr, "NAC_MENU_NAV_NOT_SHOWN tile=%d item=%p\n", tile, item);
        *why = "not_shown";
        return 0;
    }
    unsigned int before = hmi_application_changed_count;
    hmi_witness_button = item;   /* the QTimer/activate hooks filter on this tile */
    void *(*item_meta)(void *) = dlsym((void *)0, "_ZNK7QObject10metaObjectEv");
    const char *(*class_name)(const void *) = dlsym((void *)0, "_ZNK11QMetaObject9classNameEv");
    void *(*item_window)(void *) = dlsym((void *)0, "_ZNK10QQuickItem6windowEv");
    const char *cls = "?";
    if (item_meta && class_name) {
        const void *meta = item_meta(item);
        const char *name = meta ? class_name(meta) : 0;
        cls = name ? name : "?";
    }
    fprintf(stderr, "NAC_HMI_TRACE activate tile=%d count=%d item=%p class=%s window=%p\n",
            tile, total, item, cls, item_window ? item_window(item) : 0);
    set_focus(hmi_carousel_item, tile);
    if (activate_focus) {
        /* Stock knob-equivalent completion: focusableItem(focus) -> BaseButton
         * cast -> activate(), i.e. exactly what the rotary knob press runs. */
        activate_focus(hmi_carousel_item);
    } else if (button_activate) {
        button_activate(item);
    }
    int (*is_pressed)(void *) = dlsym(uikit, "_ZNK10BaseButton9isPressedEv");
    int (*remaining_time)(void *) = dlsym((void *)0, "_ZNK6QTimer13remainingTimeEv");
    if (is_pressed && remaining_time)
        fprintf(stderr, "NAC_QT_PRESSED_STATE pressed=%d timer_remaining=%d\n",
                is_pressed(item), remaining_time((char *)item + 0x70));
    hmi_timer_probe_pending = 1;
    /* Do NOT busy-wait for applicationChanged here: we are inside a GUI-thread
     * callback and the activation QTimer only fires after this call returns.
     * The witness observes the counter growing later; treat the stock API call
     * itself as the delivered result. */
    fprintf(stderr, "NAC_MENU_NAV_ACTIVATE_CALLED tile=%d item=%p application_changed=%u\n",
            tile, item, hmi_application_changed_count);
    return 1;
}

/* GUI-thread cooldown: never two tile activations back to back. Waits at most
 * one tick; the busy loop is bounded and only a guard. */
static int nav_gate(void) {
    if (!nav_delivered) return 1;   /* nothing activated yet: no cooldown */
    __SIZE_TYPE__ began = nac_now_ms();
    for (;;) {
        __SIZE_TYPE__ now = nac_now_ms();
        if (now - nav_last_mono >= (__SIZE_TYPE__)nav_tick_ms || now - began >= 250) {
            nav_last_mono = now;
            return 1;
        }
    }
}

/* Detach the tile of the previous delivery so late QML cascades (pressedChanged
 * while the screen closes) cannot feed the witness hooks a destroyed item. The
 * log line of the just-delivered pass is released one GUI pass later. */
static void nav_release_previous(void) {
    if (!nav_release_pending) return;
    nav_release_pending = 0;
    if (hmi_witness_button == nav_release_button) hmi_witness_button = 0;
    nav_release_button = 0;
}

/* Re-arm immediately (0 ms) while a request is still pending, so a burst is
 * drained one activation per tick instead of one per long TTL half.
 * DISABLED: QTimer::singleShot(ms, 0, "1nav_arm_tick()") with a null receiver
 * crashed the HMI in QTimerInfoList::activateTimers during run-nav-test
 * (NAC_RT_HMI_EXIT=139). Delivery relies on eglSwapBuffers/sendPostedEvents. */
static void arm_soon(int delay_ms) {
    (void)delay_ms;
    nav_arm_live = 0;
}

/* GUI-thread timer slot used by nav_arm(). QTimer::singleShot with a string
 * slot dispatches through the meta-object system (arguments bound as strings
 * and converted for an int parameter), so no QObject/QSlotObject ABI is
 * needed:
 *   1 nav_arm_tick()  -> deliver at most one request, then re-arm while work
 *                        remains pending or a delivered tile may be on screen.
 */
/* QTimer slot target; __attribute__((used)) keeps it out of dead-code
 * elimination (it is only referenced through Qt's meta-object lookup). */
__attribute__((used)) void nav_timer_slot(int mode) {
    if (!nav_mode) return;
    if (mode == 1) {
        nav_arm_live = 0;
        deliver_nav_requests();
        if (nav_arm_pending()) arm_soon(0);
    }
}

/* Is a request still waiting for the GUI thread? */
static int nav_arm_pending(void) {
    int pending;
    queue_lock();
    pending = (int)nav_seq != (int)nav_taken_seq;
    queue_unlock();
    return pending;
}

/* Arm the GUI-side singleShot chain (GUI thread only) and keep it alive while
 * a request is still pending, so the request is always either delivered or
 * resolved as NAC_MENU_NAV_STALE instead of sitting in the slot untouched.
 * Called from the first request of a burst (it may be before the GUI thread
 * ever swaps) and from the timer slot itself. */
static void nav_arm(void) {
    /* DISABLED: QTimer::singleShot(..., 0, "1nav_arm_tick()") with a null
     * receiver crashed the HMI in QTimerInfoList::activateTimers during
     * run-nav-test (NAC_RT_HMI_EXIT=139). Do not arm it; delivery is driven by
     * eglSwapBuffers / sendPostedEvents instead. */
    static int warned;
    if (!warned) {
        warned = 1;
        fprintf(stderr, "NAC_MENU_NAV_NO_TIMER (QTimer::singleShot arm disabled after "
                "activateTimers crash; delivery relies on swap/sendPostedEvents)\n");
    }
    nav_arm_live = 0;
}

/* First request of a burst: wake the GUI thread with a *stock* present request.
 *
 * The factory HMI stops swapping seconds after the carousel appears, and the
 * exported sendPostedEvents() hook is only reached from worker threads in this
 * build (the GUI event loop uses a private dispatcher entry), so neither tick
 * exists while the scene is idle. The socket thread therefore asks the live
 * carousel QWindow to render once:
 *
 *     QWindow::requestUpdate()  ->  posts QEvent::UpdateRequest (thread-safe)
 *     -> GUI thread delivers it -> QSG_RENDER_LOOP=basic renders + swaps
 *     -> our eglSwapBuffers hook -> deliver_nav_requests() on the GUI thread.
 *
 * This is the same GUI-thread moment the non-interactive carousel witness has
 * always used for its activation (proven crash-free), and it involves no
 * QTimer::singleShot with a null receiver (that crashed the HMI in
 * QTimerInfoList::activateTimers - see nav_arm) and no Qt widget work on the
 * socket thread. requestUpdate() is rate-limited to one wake per NAV_TICK_MS
 * so a click burst cannot flood the posted-event queue. */
static void nav_wake_gui(void) {
    static int wake_reported;
    static const char *last_reason;
    if (!nav_mode) return;
    __SIZE_TYPE__ now = nac_now_ms();
    if (nav_woke_once && now - nav_last_wake_mono < (__SIZE_TYPE__)nav_tick_ms) return;
    void *win = hmi_carousel_window;
    const char *why = 0;
    if (!win) {
        /* Same validated source the input path falls back to. */
        void *(*focus_window)(void) = dlsym((void *)0, FOCUS_WINDOW_SYM);
        if (focus_window) win = focus_window();
        if (!win) why = "no_window";
    }
    if (win && !window_in_top_level_list(win)) { win = 0; why = "stale_window"; }
    if (!win) {
        /* The cached carousel window can be stale after a stock app switch
         * (HMI_2115 is re-created). Ask Qt for the current focus window - the
         * same validated source the input path uses - before giving up. */
        void *(*focus_window)(void) = dlsym((void *)0, FOCUS_WINDOW_SYM);
        if (focus_window) {
            void *fw = focus_window();
            if (fw && window_in_top_level_list(fw)) { win = fw; why = 0; }
        }
    }
    if (!win) {
        /* Last resort: any live compositor window. A presented frame of any
         * stock window is a GUI-thread pass, which drains the nav slot. */
        for (int i = 0; i < comp_surface_count; ++i) {
            void *cw = comp_surfaces[i].win;
            if (cw && window_in_top_level_list(cw)) { win = cw; why = 0; break; }
        }
    }
    if (!win && !why) why = "no_window";
    void *(*request_update)(void *) = 0;
    if (!win) {
        /* fall through to the report below */
    } else {
        request_update = dlsym((void *)0, "_ZN7QWindow13requestUpdateEv");
        if (!request_update) why = "no_api";
    }
    if (!win || !request_update) {
        if (!wake_reported || last_reason != why) {
            wake_reported = 1;
            last_reason = why;
            fprintf(stderr, "NAC_MENU_NAV_NO_WAKE reason=%s\n", why ? why : "unknown");
        }
        return;
    }
    nav_woke_once = 1;
    nav_last_wake_mono = now;
    nav_wake_count++;
    fprintf(stderr, "NAC_MENU_NAV_WAKE seq=%u window=%p via=requestUpdate n=%u\n",
            nav_seq, win, nav_wake_count);
    /* Only posts an UpdateRequest; never renders or touches QML from here. */
    request_update(win);
}

/* GUI thread: consume at most one pending navigation request per call. */
static void deliver_nav_requests(void) {
    static int reentered;
    int px, py, seq, tile;
    if (!nav_mode) return;
    if (nav_gui_thread) {
        void *(*current_thread)(void) = dlsym((void *)0, "_ZN7QThread13currentThreadEv");
        if (current_thread && current_thread() != nav_gui_thread) {
            static int other_thread_logged;
            if (!other_thread_logged) {
                other_thread_logged = 1;
                fprintf(stderr, "NAC_MENU_NAV_NOT_GUI_THREAD (refusing to navigate off the GUI thread)\n");
            }
            return;
        }
    }
    if (reentered) return;
    if (!nav_gate()) return;                 /* one delivery per tick window */
    nav_release_previous();
    queue_lock();
    seq = (int)nav_seq;
    if (!seq || seq == (int)nav_taken_seq) { queue_unlock(); return; }
    nav_taken_seq = (unsigned)seq;
    tile = nav_index;
    px = nav_px_for_delivery;
    py = nav_py_for_delivery;
    queue_unlock();
    if (nav_gui_login) {
        nav_gui_login = 0;
        fprintf(stderr, "NAC_MENU_NAV_LOGIN seq=%d (first GUI-thread pass, coalesced)\n", seq);
    }
    if (tile < 0 || tile > 5) {
        fprintf(stderr, "NAC_MENU_NAV_RESULT seq=%d tile=%d ok=0 why=bad_tile\n", seq, tile);
        nav_failed++;
        return;
    }
    __SIZE_TYPE__ age = (__SIZE_TYPE__)((int)nac_now_ms() - nav_created_mono);
    if (age > (__SIZE_TYPE__)nav_ttl_ms) {
        fprintf(stderr, "NAC_MENU_NAV_STALE seq=%d tile=%d age_ms=%d ttl_ms=%d\n",
                seq, tile, (int)age, nav_ttl_ms);
        nav_failed++;
        /* Under TCG the first GUI pass can take seconds; keep the chain alive
         * for any newer click instead of letting the HMI go idle with a
         * pending request. */
        if (nav_arm_pending()) nav_wake_gui();
        return;
    }
    fprintf(stderr, "NAC_MENU_NAV_DELIVER seq=%d tile=%d px=%d py=%d age_ms=%d\n",
            seq, tile, px, py, (int)age);
    const char *why = 0;
    reentered = 1;
    int ok = nav_activate_tile(tile, &why);
    reentered = 0;
    if (ok) {
        nav_delivered++;
        nav_last_index = (unsigned)tile;
        nav_release_button = hmi_witness_button;
        nav_release_pending = 1;
        fprintf(stderr, "NAC_MENU_NAV_RESULT seq=%d tile=%d ok=1 application_changed=%u\n",
                seq, tile, hmi_application_changed_count);
        return;
    }
    nav_failed++;
    /* A refused/failed activation must not leave the hooks pointing at a tile
     * that was never activated. */
    nav_release_button = hmi_witness_button;
    nav_release_pending = 1;
    fprintf(stderr, "NAC_MENU_NAV_RESULT seq=%d tile=%d ok=0 why=%s\n",
            seq, tile, why ? why : "fail");
#ifdef NAC_BRIDGE_DIAG_MENU
    if (!strncmp(why ? why : "", "no_screen", 10)) {
        snprintf(nav_hint_line, sizeof(nav_hint_line),
                 "NAVIGATION: NO LIVE CAROUSEL SCREEN (BOTTOM-LEFT TILE = PATCHES)");
    } else if (!strncmp(why ? why : "", "hidden", 7)) {
        snprintf(nav_hint_line, sizeof(nav_hint_line),
                 "NAVIGATION: CAROUSEL NOT SHOWN (BOTTOM-LEFT TILE = PATCHES)");
    } else if (!strncmp(why ? why : "", "not_shown", 10)) {
        snprintf(nav_hint_line, sizeof(nav_hint_line), "NAVIGATION: TILE %d IS OFF SCREEN", tile);
    } else if (!strncmp(why ? why : "", "no_api", 7)) {
        fprintf(stderr, "NAC_MENU_NAV_NO_API uikit=%s\n",
                hmi_uikit_handle() ? "symbols_missing" : "plugin_not_loaded");
        snprintf(nav_hint_line, sizeof(nav_hint_line), "NAVIGATION: UIKIT API UNAVAILABLE");
    } else {
        snprintf(nav_hint_line, sizeof(nav_hint_line), "NAVIGATION: TILE DID NOT ACTIVATE");
    }
    fprintf(stderr, "NAC_MENU_NAV_FAIL tile=%d why=%s\n", tile, why ? why : "fail");
    /* A visible app/payload page must not be repainted by a navigation-hint
     * frame: the failure is already in the log and the user is looking at the
     * page they opened. Only the carousel itself gets the on-screen hint. */
    if (screen_mode == 0) {
        nav_hint(nav_hint_line, 350);
    } else {
        fprintf(stderr, "NAC_MENU_NAV_HINT_PAGE mode=%d skipped=1\n", screen_mode);
    }
#else
    fprintf(stderr, "NAC_MENU_NAV_FAIL tile=%d why=%s note=diag-hint-not-compiled\n",
            tile, why ? why : "fail");
#endif
}

static void stream_frame(void *display, void *surface) {
    unsigned (*query)(void *, void *, int, int *) = dlsym(NEXT, "eglQuerySurface");
    void *(*current_surface)(int) = dlsym(NEXT, "eglGetCurrentSurface");
    void (*read_pixels)(int, int, int, int, unsigned, unsigned, void *) = dlsym(NEXT, "glReadPixels");
    void (*get_integer)(unsigned, int *) = dlsym(NEXT, "glGetIntegerv");
    void (*bind_framebuffer)(unsigned, unsigned) = dlsym(NEXT, "glBindFramebuffer");
    void (*bind_buffer)(unsigned, unsigned) = dlsym(NEXT, "glBindBuffer");
    void (*pixel_store)(unsigned, int) = dlsym(NEXT, "glPixelStorei");
    const unsigned char *(*get_string)(unsigned) = dlsym(NEXT, "glGetString");
    unsigned (*get_error)(void) = dlsym(NEXT, "glGetError");
    if (!query || !current_surface || !read_pixels || !get_integer || !bind_framebuffer ||
        !bind_buffer || !pixel_store || !get_string) return;
    if (current_surface(0x3059) != surface) return; /* only the surface being presented */
    int w = 0, h = 0;
    if (!query(display, surface, 0x3057, &w) || !query(display, surface, 0x3056, &h)) return;
    if (w <= 0 || h <= 0 || w > 4096 || h > 2160) return;
    /* One-shot (and on-change) QScreen geometry dump: proves what Qt reports to
     * the factory QML for this surface. Address-only iteration, read-only. */
    log_screen_info_once(w, h);
    /* The carousel item's own size is the factory content rectangle (1280x720
     * at WHD); the WHD shell needs it to centre the content and scale clicks. */
    hmi_refresh_item_size();
    const unsigned char *version = get_string(0x1f02);
    if (!version || strncmp((const char *)version, "OpenGL ES ", 10) != 0) return;
    int es3 = version[10] >= '3' && version[10] <= '9';
    unsigned char *pixels = calloc((__SIZE_TYPE__)w * h, 4);
    if (!pixels) return;
    int framebuffer = 0, alignment = 4, pack_buffer = 0, row_length = 0, skip_rows = 0, skip_pixels = 0;
    unsigned read_target = es3 ? 0x8ca8 : 0x8d40;
    /* diagnostics: which framebuffer does the scene graph leave bound at swap time? */
    static int diag_done;
    int draw_fb = 0, read_fb = 0;
    get_integer(0x8ca6, &draw_fb);          /* GL_DRAW_FRAMEBUFFER_BINDING (ES3) / GL_FRAMEBUFFER_BINDING */
    if (es3) get_integer(0x8caa, &read_fb);  /* GL_READ_FRAMEBUFFER_BINDING */
    if (diag_done < 3) {
        const unsigned char *renderer = get_string(0x1f01);
        void *(*focus_window)(void) = dlsym((void *)0, FOCUS_WINDOW_SYM);
        int exposed = -1;
        if (focus_window) {
            void *win = focus_window();
            if (win) {
                unsigned char (*is_exposed)(void *) = dlsym((void *)0, "_ZNK7QWindow9isExposedEv");
                if (is_exposed) exposed = is_exposed(win);
            }
        }
        fprintf(stderr, "NAC_RT_GLDIAG swap#%d draw_fb=%u read_fb=%u exposed=%d renderer=%s\n",
                diag_done, (unsigned)draw_fb, (unsigned)read_fb, exposed,
                renderer ? (const char *)renderer : "?");
        diag_done++;
    }
    framebuffer = read_fb ? read_fb : draw_fb;
    /* if the scene graph rendered into a non-default FBO, read from it; else from FBO 0 */
    unsigned capture_fb = (draw_fb != 0) ? (unsigned)draw_fb : 0;
    bind_framebuffer(read_target, capture_fb);
    get_integer(0x0d05, &alignment);
    pixel_store(0x0d05, 4);
    if (es3) {
        get_integer(0x88ed, &pack_buffer);
        bind_buffer(0x88eb, 0);
        get_integer(0x0d02, &row_length); get_integer(0x0d03, &skip_rows); get_integer(0x0d04, &skip_pixels);
        pixel_store(0x0d02, 0); pixel_store(0x0d03, 0); pixel_store(0x0d04, 0);
    }
    read_pixels(0, 0, w, h, 0x1908, 0x1401, pixels); /* GL_RGBA / GL_UNSIGNED_BYTE */
    void *rendered_window = hmi_last_rendered;
    if (compose_mode) {
        /* Real-window compositor: store this surface, recompose and stream.
         * Every pixel is the stock HMI's own; this only supplies the window
         * stacking the missing winston compositor would do. */
        comp_store(rendered_window, pixels, w, h);
        comp_recompose_and_send(w, h);
        trace_swap(surface, pixels, w, h);
        free(pixels);
        return;
    }
    int capture_this_window = hmi_carousel_test_enabled() ?
        ((hmi_carousel_window && hmi_last_rendered == hmi_carousel_window) ||
         (!hmi_carousel_window && hmi_welcome_window && hmi_last_rendered == hmi_welcome_window)) :
        (!hmi_welcome_capture_enabled() || (hmi_welcome_window && hmi_last_rendered == hmi_welcome_window));
    trace_swap(surface, pixels, w, h);
    hmi_last_rendered = 0;
    if (get_error && diag_done <= 4) {
        fprintf(stderr, "NAC_RT_GLDIAG glerror_after_read=0x%x capture_fb=%u\n", get_error(), capture_fb);
    }
    if (es3) {
        bind_buffer(0x88eb, (unsigned)pack_buffer);
        pixel_store(0x0d02, row_length); pixel_store(0x0d03, skip_rows); pixel_store(0x0d04, skip_pixels);
    }
    pixel_store(0x0d05, alignment);
    bind_framebuffer(read_target, (unsigned)framebuffer);
    if (!capture_this_window) {
        /* One-shot proof of the capture gate. An app child that inherits the
         * HMI's NAC_RT_CAROUSEL_TEST/NAC_RT_PEUGEOT_WELCOME=1 takes the
         * carousel/welcome branch with both windows NULL and drops every
         * frame before send_frame_packet()/stream_connect(). */
        static int capture_skip_logged;
        if (!capture_skip_logged) {
            capture_skip_logged = 1;
            fprintf(stderr,
                    "NAC_RT_CAPTURE_SKIP carousel_test=%d welcome=%d carousel=%p "
                    "welcome_w=%p rendered=%p\n",
                    hmi_carousel_test_enabled(), hmi_welcome_capture_enabled(),
                    hmi_carousel_window, hmi_welcome_window, hmi_last_rendered);
        }
        free(pixels);
        return;
    }

    __SIZE_TYPE__ payload = (__SIZE_TYPE__)w * h * 3;
    unsigned char *rgb = malloc(payload);
    if (rgb) {
        /* glReadPixels is bottom-up; emit top-down RGB24 */
        for (int y = h - 1; y >= 0; y--) {
            unsigned char *src = pixels + (__SIZE_TYPE__)y * w * 4;
            unsigned char *dst = rgb + (__SIZE_TYPE__)(h - 1 - y) * w * 3;
            for (int x = 0; x < w; x++) {
                dst[x * 3] = src[x * 4];
                dst[x * 3 + 1] = src[x * 4 + 1];
                dst[x * 3 + 2] = src[x * 4 + 2];
            }
        }
        cache_frame(rgb, w, h);
        /* While a payload/app page is up, the factory frame must not overwrite
         * it. Clicks are handled (and frames streamed) on the socket thread,
         * which stays live even when the HMI stops swapping. present_factory()
         * composites the WHD shell (content centred, sidebars drawn) and takes
         * the stream lock itself. */
#ifdef NAC_BRIDGE_DIAG_MENU
        if (screen_mode == 0) present_factory(rgb, w, h);
#else
        present_factory(rgb, w, h);
#endif
        free(rgb);
    }
    free(pixels);
}

/* ---- queued input: parsed on the socket thread, delivered on the GUI thread ----
 * handleMouseEvent dereferences its QWindow (QtSharedPointer::getAndRef) before
 * queueing, so injection must never use an unvalidated cached pointer, and the
 * pointer must be resolved where destruction cannot interleave. */
struct nac_input_event { unsigned char type; unsigned int x, y; };
#define NAC_INPUT_QUEUE 64
static struct nac_input_event input_queue[NAC_INPUT_QUEUE];
static volatile unsigned int input_head, input_tail; /* monotonic counters */
static volatile int input_spin;
static int input_thread_started;
static int x11_thread_started;

static void queue_lock(void) {
    while (__sync_lock_test_and_set(&input_spin, 1))
        while (input_spin) { }
}
static void queue_unlock(void) { __sync_lock_release(&input_spin); }

static void enqueue_input(int type, unsigned int x, unsigned int y) {
    queue_lock();
    if (input_tail - input_head >= NAC_INPUT_QUEUE) {
        if (type == 0) { queue_unlock(); return; } /* moves are droppable */
        input_head++; /* drop the oldest slot for a state-changing event */
    }
    struct nac_input_event *slot = &input_queue[input_tail % NAC_INPUT_QUEUE];
    slot->type = (unsigned char)type;
    slot->x = x;
    slot->y = y;
    input_tail++;
    queue_unlock();
}

/* Qt 5.5 ARM32 QList as iterated by this build's own code (disassembled
 * _ZN15QGuiApplication15topLevelWindowsEv): Data* at the QList object, with
 * the element index range in Data+8..Data+12 (begin/end, element units) and
 * the array at Data+16. Entries are only compared by address. */
/* One topLevelWindows() dump, address-only. The old ACTIVE layout of this
 * build (disassembled _ZN15QGuiApplication15topLevelWindowsEv) is
 * QList { Data* at +0; element range begin/end at Data+8/+12 (element units);
 * array at Data+16 }. If the entries found there make no sense, the dump also
 * prints the other candidate layout - the Qt 5.3+/5.5 QList<T*> where the
 * object is { Data* d; void** begin; void** end; } so the element range is
 * begin=*(Data+8), end=*(Data+12) *as pointers into a void* array whose first
 * element is at *(void**)(Data+16)* - so one layout mistake can be seen
 * immediately instead of being mistaken for a dead window. */
static int window_in_top_level_list(void *win) {
    void (*top_windows)(void *) = dlsym((void *)0, "_ZN15QGuiApplication15topLevelWindowsEv");
    if (!top_windows || !win) return 0;
    void *storage[2] = {0, 0};
    top_windows(storage);
    char *data = (char *)((void **)storage)[0];
    if (!data) return 0;
    int begin = *(int *)(data + 8);
    int end = *(int *)(data + 12);
    if (begin < 0 || end < begin || end - begin > 4096) {
        fprintf(stderr, "NAC_RT_TOPLIST_ODD data=%p begin=%d end=%d want=%p\n", data, begin, end, win);
        return 0;
    }
    char *array = data + 16;
    int found = 0;
    for (int i = begin; i < end; ++i)
        if (*(void **)(array + (__SIZE_TYPE__)i * sizeof(void *)) == win) { found = 1; break; }
    static int dumped;
    if (!dumped) {
        dumped = 1;
        fprintf(stderr, "NAC_RT_TOPLIST data=%p begin=%d end=%d want=%p found=%d\n",
                data, begin, end, win, found);
        for (int i = begin; i < end && i < begin + 16; ++i) {
            void *entry = *(void **)(array + (__SIZE_TYPE__)i * sizeof(void *));
            fprintf(stderr, "NAC_RT_TOPLIST entry[%d]=%p%s\n", i, entry,
                    entry == win ? " <-WANT" : "");
        }
        /* Both candidate readings of the same Data are dumped once, so a
         * layout surprise is visible instead of silently "no window":
         *   A (active, from the disassembled topLevelWindows): begin/end are
         *     *element indexes* into the void* array at Data+16.
         *   B (QList<T*> as two pointers): Data+8 is a void** into Data and
         *     Data+12 is the end pointer. */
        fprintf(stderr, "NAC_RT_TOPLIST_LAYOUT A(index) d8=%d d12=%d array=%p "
                "B(as pointers) d8=%p d12=%p\n",
                *(int *)(data + 8), *(int *)(data + 12), (void *)(data + 16),
                *(void **)(data + 8), *(void **)(data + 12));
    }
    return found;
}

/* Guard used by both injection paths: validate against the address-only
 * topLevelWindows() list, else fall back to a freshly queried focusWindow().
 * A cached carousel window that is no longer in the list is reported as
 * "not found for injection" (the old NAC_RT_INJECT_STALE marker text is kept
 * for compatibility with existing witnesses).
 *
 * gui_thread=1 (inside eglSwapBuffers / the sendPostedEvents tick): if both
 * checks above fail, deliver to hmi_last_rendered - the window the render
 * loop set at QQuickWindow::afterRendering and is presenting right now, so
 * the pointer is alive by construction (the stale-pointer risk the
 * topLevelWindows guard exists for does not apply to it). Slot 8 wave 47
 * (evidence/nav-mapupdate-2026-12-12-slot8): the shipped WHD shell's
 * topLevelWindows() held only the background window and focusWindow() was
 * NULL, so the nav tile tap was dropped (NAC_RT_INJECT_NO_WINDOW x3), the
 * master never opened NavigationApp, the correctly-hidden app never swapped,
 * and the witness timed out and killed it. On the socket thread (gui_thread=0)
 * no such liveness argument exists, so that mode keeps the old behaviour.
 *
 * Wave 50 Slot 8 rerun: the fallback still missed because hmi_last_rendered is
 * consumed (cleared) by the capture path at every swap, so on an idle shell it
 * reads NULL. The GUI-thread fallback therefore also consults the
 * never-cleared injection mirror set by afterRendering
 * (hmi_inject_window), bounded by NAC_RT_INJECT_RENDERED_TTL_MS. */
static void *live_input_window(int gui_thread, const char **via) {
    void *win = 0;
    const char *how = "focus";
    if (hmi_carousel_test_enabled() && hmi_carousel_window) {
        if (window_in_top_level_list(hmi_carousel_window)) {
            win = hmi_carousel_window;
            how = "carousel";
        } else {
            static int stale_logged;
            if (!stale_logged) {
                stale_logged = 1;
                fprintf(stderr,
                        "NAC_RT_INJECT_STALE carousel window not found for injection "
                        "(address-only topLevelWindows check); using focusWindow()\n");
            }
        }
    }
    if (!win) {
        void *(*focus_window)(void) = dlsym((void *)0, FOCUS_WINDOW_SYM);
        win = focus_window ? focus_window() : 0;
        if (win) {
            /* Report where it came from without claiming it is the carousel. */
            how = "focus";
        }
    }
    if (!win && gui_thread) {
        win = hmi_last_rendered;
        if (!win) {
            /* stream_frame already consumed hmi_last_rendered (idle shell:
             * no swap since the last frame). Use the never-cleared mirror;
             * the freshness window bounds how stale the pointer can be. */
            const char *ttl_env = getenv("NAC_RT_INJECT_RENDERED_TTL_MS");
            int ttl = ttl_env ? atoi(ttl_env) : 30000;
            if (hmi_inject_window && ttl > 0 &&
                (int)(nac_now_ms() - hmi_inject_render_ms) <= ttl)
                win = hmi_inject_window;
        }
        if (win) {
            how = "rendered";
            static int fallback_logged;
            if (!fallback_logged) {
                fallback_logged = 1;
                fprintf(stderr,
                        "NAC_RT_INJECT_LASTRENDERED win=%p carousel=%p "
                        "(topLevelWindows miss + null focus; delivering to the "
                        "window being presented)\n", win, hmi_carousel_window);
            }
        }
    }
    if (via) *via = how;
    return win;
}

static unsigned int injected_moves;

/* ---- opt-in GUI-thread hit probe (NAC_RT_HIT_PROBE=1) ---------------------
 * Settings press/release reached the exposed Qt focus window at app-local
 * (112, 670) without opening SETTINGS_0006SkinLogic.qml (evidence/
 * settings-tour-timeout15-2026-12-10-slot1). This passive observer answers
 * WHAT the shipped scene graph has under that point: a contentItem ->
 * childAt walk on the GUI thread, read-only, one log line per delivered
 * release, zero behavioural change when the variable is unset.
 *
 * All Qt access is dlsym(RTLD_DEFAULT) with fail-closed fallbacks (-1 / "-"):
 * a missing symbol skips that datum, never crashes. Coordinates are carried
 * into the child frame with QQuickItem::x()/y(), so an item under a
 * scale/rotation transform can report a neighbouring item; the class, name
 * and depth of the deepest plain-geometry child are still the diagnosis.
 * className is read through the object's OWN vtable (slot 0 = the virtual
 * metaObject) so real class names come out; the dlsym'd QObject::metaObject
 * symbol is only the fallback (called directly it would report "QObject" for
 * every item - the same symbol the item-tree dump above resolves).
 * GUI thread only: the call site is inside deliver_input_events(1), never the
 * NACI socket thread. */
static int hit_probe_cached = -1;
static int hit_probe_enabled(void) {
    if (hit_probe_cached < 0)
        hit_probe_cached = nac_hit_probe_enabled(getenv("NAC_RT_HIT_PROBE"));
    return hit_probe_cached;
}

/* Recursive childItems() diagnostic walk (GUI thread only, NAC_RT_HIT_PROBE=1).
 * QQuickItem::childAt() stops at the first (topmost) visible sibling whose
 * bounding box contains (x, y) — e.g. a full-screen transparent overlay or
 * empty container — and skips 0x0 unclipped containers. Walking childItems()
 * in reverse order (matching Qt Quick's paint/hit order) reveals every item
 * whose bounding box contains (wx, wy), along with its class, objectName,
 * scene rect, z, visible, enabled, clip, and acceptedMouseButtons. */
struct hit_tree_ctx {
    void (*child_items)(void *, const void *);
    int (*is_visible)(const void *);
    int (*is_enabled)(const void *);
    int (*is_clip)(const void *);
    int (*accepted_buttons)(const void *);
    double (*pos_x)(const void *);
    double (*pos_y)(const void *);
    double (*width)(const void *);
    double (*height)(const void *);
    double (*z_val)(const void *);
    const char *(*class_name)(const void *);
    void (*object_name)(void *, const void *);
    void (*dispose_qstr)(void *);
    void *(*meta_object)(const void *);
    void *(*meta_cast)(void *, void *);
    void *btn_meta;
    double wx, wy;
    int logged;
    int max_log;
    void *best_item;
    int best_depth;
    int best_rank;
};

static void hit_item_meta(const struct hit_tree_ctx *ctx, void *item,
                          const char **out_cls, char *out_name, int name_cap) {
    *out_cls = "-";
    out_name[0] = 0;
    if (!item) return;
    void **vptr = *(void ***)item;
    void *(*meta_virtual)(const void *) = vptr ? (void *(*)(const void *))vptr[0] : 0;
    void *meta = meta_virtual ? meta_virtual(item) : 0;
    if (!meta && ctx->meta_object) meta = ctx->meta_object(item);
    if (meta && ctx->class_name) {
        const char *c = ctx->class_name(meta);
        if (c && c[0]) *out_cls = c;
    }
    if (ctx->object_name && ctx->dispose_qstr) {
        hmi_qstring qn = {0};
        ctx->object_name(&qn, item);
        if (qn.d) {
            hmi_qstring_copy(&qn, out_name, name_cap);
            ctx->dispose_qstr(&qn);
        }
    }
}

static void hit_probe_walk_tree(struct hit_tree_ctx *ctx, void *item,
                                int depth, double sx, double sy) {
    if (!item || depth > NAC_HIT_PROBE_MAX_DEPTH) return;
    int vis = ctx->is_visible ? ctx->is_visible(item) : -1;
    int en = ctx->is_enabled ? ctx->is_enabled(item) : -1;
    int clp = ctx->is_clip ? ctx->is_clip(item) : -1;
    int amb = ctx->accepted_buttons ? ctx->accepted_buttons(item) : -1;
    double ix = ctx->pos_x ? ctx->pos_x(item) : 0.0;
    double iy = ctx->pos_y ? ctx->pos_y(item) : 0.0;
    double iw = ctx->width ? ctx->width(item) : 0.0;
    double ih = ctx->height ? ctx->height(item) : 0.0;
    double iz = ctx->z_val ? ctx->z_val(item) : 0.0;
    double nsx = sx + ix;
    double nsy = sy + iy;
    int inside = nac_hit_rect_contains(ctx->wx, ctx->wy, nsx, nsy, iw, ih);
    if (vis == 0) return;
    int is_btn = (inside && ctx->btn_meta && ctx->meta_cast &&
                  ctx->meta_cast(ctx->btn_meta, item) != 0);
    int rank = nac_hit_pick_rank(inside, vis, en, amb, is_btn);
    if (rank > ctx->best_rank ||
        (rank == ctx->best_rank && rank > 0 && rank < 3 && depth > ctx->best_depth)) {
        ctx->best_item = item;
        ctx->best_depth = depth;
        ctx->best_rank = rank;
    }
    if ((inside || depth <= 2) && ctx->logged < ctx->max_log) {
        const char *cls = "-";
        char name[64];
        hit_item_meta(ctx, item, &cls, name, sizeof(name));
        fprintf(stderr,
                "NAC_HIT_TREE d=%d ptr=%p cls=%s name=%s rect=%.0f,%.0f,%.0fx%.0f "
                "z=%.1f vis=%d en=%d clip=%d amb=%d in=%d\n",
                depth, item, cls, name[0] ? name : "-",
                nsx, nsy, iw, ih, iz, vis, en, clp, amb, inside);
        ctx->logged++;
    }
    if (clp == 1 && !inside) return;
    if (!ctx->child_items) return;
    void *storage[2] = {0, 0};
    ctx->child_items(storage, item);
    char *data = (char *)((void **)storage)[0];
    if (!data) return;
    int begin = *(int *)(data + 8);
    int end = *(int *)(data + 12);
    if (begin < 0 || end < begin || end - begin > 1024) return;
    char *array = data + 16;
    for (int i = end - 1; i >= begin; --i) {
        void *ch = *(void **)(array + (__SIZE_TYPE__)i * sizeof(void *));
        if (ch) hit_probe_walk_tree(ctx, ch, depth + 1, nsx, nsy);
    }
}

static void hit_probe_log(void *win, double wx, double wy) {
    void *(*content_item)(const void *) = dlsym((void *)0, "_ZNK12QQuickWindow11contentItemEv");
    int (*is_visible)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem9isVisibleEv");
    int (*is_enabled)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem9isEnabledEv");
    double (*pos_x)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem1xEv");
    double (*pos_y)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem1yEv");
    const char *(*class_name)(const void *) = dlsym((void *)0, "_ZNK11QMetaObject9classNameEv");
    void (*dispose)(void *) = dlsym((void *)0, "_ZN7QStringD1Ev");
    void (*object_name)(void *, const void *) = dlsym((void *)0, "_ZNK7QObject10objectNameEv");
    void *(*meta_object)(const void *) = dlsym((void *)0, "_ZNK7QObject10metaObjectEv");
    static void *kit;
    if (!kit) kit = dlopen("/usr/lib/qt5/qml/UiKit/libdeclarative_uikitplugin.so.1.0.0", 1 | 4);
    const char *cls = 0;
    int vis = -1, en = -1, depth = -1;
    void *root = win && content_item ? content_item(win) : 0;
    void *item = root;
    char objname[64];
    char line[256];
    int n;

    objname[0] = 0;
    if (root) {
        struct hit_tree_ctx ctx;
        ctx.child_items = dlsym((void *)0, "_ZNK10QQuickItem10childItemsEv");
        ctx.is_visible = is_visible;
        ctx.is_enabled = is_enabled;
        ctx.is_clip = dlsym((void *)0, "_ZNK10QQuickItem4clipEv");
        ctx.accepted_buttons = dlsym((void *)0, "_ZNK10QQuickItem20acceptedMouseButtonsEv");
        ctx.pos_x = pos_x;
        ctx.pos_y = pos_y;
        ctx.width = dlsym((void *)0, "_ZNK10QQuickItem5widthEv");
        ctx.height = dlsym((void *)0, "_ZNK10QQuickItem6heightEv");
        ctx.z_val = dlsym((void *)0, "_ZNK10QQuickItem1zEv");
        ctx.class_name = class_name;
        ctx.object_name = object_name;
        ctx.dispose_qstr = dispose;
        ctx.meta_object = meta_object;
        ctx.meta_cast = dlsym((void *)0, "_ZNK11QMetaObject4castEP7QObject");
        ctx.btn_meta = kit ? dlsym(kit, "_ZN10BaseButton16staticMetaObjectE") : 0;
        ctx.wx = wx;
        ctx.wy = wy;
        ctx.logged = 0;
        ctx.max_log = 32;
        ctx.best_item = 0;
        ctx.best_depth = -1;
        ctx.best_rank = 0;
        hit_probe_walk_tree(&ctx, root, 0, 0.0, 0.0);
        if (ctx.best_item) {
            item = ctx.best_item;
            depth = ctx.best_depth;
        } else {
            depth = 0;
        }
        hit_item_meta(&ctx, item, &cls, objname, sizeof(objname));
        if (is_visible) vis = is_visible(item);
        if (is_enabled) en = is_enabled(item);
    }
    n = nac_hit_probe_format(line, sizeof(line), (long)wx, (long)wy, depth,
                             cls, objname, vis, en);
    if (n > 0) fprintf(stderr, "%s\n", line);
}

/* Deferred hit probe (Wave 14 Slot 1 gap): in interactive mode the NACI
 * socket thread calls deliver_input_events(0), where hit_probe_log() must
 * never run (all of its Qt access is GUI-thread only). A release delivered
 * there latches its coordinates into this struct instead — data stores
 * first, volatile flag last, zero Qt calls on the socket thread — and the
 * next eglSwapBuffers (GUI thread, the point where deliver_input_events(1)
 * runs) drains it: clear the flag, then log. Single producer / single
 * consumer with a volatile handoff, the same idiom as the input queue. */
static struct {
    volatile int pending;
    void *win;
    double x, y;
} hit_probe_deferred;

/* Settings-only knob input. Keep the passive probe independent. Never
 * dispatch a second mouse click or request a screen by name. */
static int settings_tour_enabled(void) {
    const char *unit = getenv("NAC_RT_APP_UNIT");
    return unit && !strcmp(unit, "settings") &&
        nac_hit_probe_enabled(getenv("NAC_RT_SETTINGS_TOUR")) &&
        nac_hit_probe_enabled(getenv("NAC_RT_SCREEN_TOUR"));
}

static int qt_gui_thread(void) {
    void **app = dlsym((void *)0, "_ZN16QCoreApplication4selfE");
    void *(*current)(void) = dlsym((void *)0, "_ZN7QThread13currentThreadEv");
    void *(*owner)(void *) = dlsym((void *)0, "_ZNK7QObject6threadEv");
    return app && *app && current && owner && current() == owner(*app);
}

/* The settings/media tours spell this same GUI-thread ownership check
 * settings_gui_thread (Wave 3F renamed it when sharing the stock activation
 * channel). Keep that name as an alias so the Climate guard (qt_gui_thread)
 * and the Media guard (settings_gui_thread) each read as their own lane wrote
 * them; single implementation, identical semantics. */
static int settings_gui_thread(void) { return qt_gui_thread(); }

/* Media-only knob input (Wave 3F, 2026-12-18). Same stock channel as the
 * settings tour: the shipped BaseScreen consumes raw window mouse input by
 * design (run1 + w88-media-cas-slot5: delivered NACI clicks left every
 * capture byte-identical), so the vehicle drives an app screen through the
 * focus/activate channel -- here the stock UiKit BaseButton::activate() on
 * the item under the delivered point, exactly what the settings tour does
 * for the Settings app. Opt-in via NAC_RT_MEDIA_TOUR=1 with
 * NAC_RT_APP_UNIT=media; off means the byte-identical raw-mouse path. */
static int media_tour_enabled(void) {
    const char *unit = getenv("NAC_RT_APP_UNIT");
    return unit && !strcmp(unit, "media") &&
        nac_hit_probe_enabled(getenv("NAC_RT_MEDIA_TOUR"));
}

/* Shared stock activation walk: topmost visible+enabled UiKit BaseButton
 * under (x,y) in window coordinates, walking childItems() in reverse paint
 * order (never shallow childAt(), which stops on an empty depth-2 overlay).
 * Returns 1 activated, 0 no button under the point, -1 API unavailable.
 * GUI thread only. */
static int stock_button_activate(void *win, double x, double y) {
    static void *kit;
    if (!kit) kit = dlopen("/usr/lib/qt5/qml/UiKit/libdeclarative_uikitplugin.so.1.0.0", 1 | 4);
    void *meta = kit ? dlsym(kit, "_ZN10BaseButton16staticMetaObjectE") : 0;
    void (*activate)(void *) = kit ? dlsym(kit, "_ZN10BaseButton8activateEv") : 0;
    void *(*cast)(void *, void *) = dlsym((void *)0, "_ZNK11QMetaObject4castEP7QObject");
    void *(*content)(void *) = dlsym((void *)0, "_ZNK12QQuickWindow11contentItemEv");
    void (*child_items)(void *, const void *) = dlsym((void *)0, "_ZNK10QQuickItem10childItemsEv");
    double (*px)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem1xEv");
    double (*py)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem1yEv");
    double (*pw)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem5widthEv");
    double (*ph)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem6heightEv");
    int (*visible)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem9isVisibleEv");
    int (*enabled)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem9isEnabledEv");
    int (*clip)(const void *) = dlsym((void *)0, "_ZNK10QQuickItem4clipEv");
    if (!meta || !activate || !cast || !content || !child_items ||
        !px || !py || !pw || !ph || !visible || !enabled)
        return -1;
    void *root = content(win);
    if (!root) return 0;
    struct hit_tree_ctx ctx;
    memset(&ctx, 0, sizeof(ctx));
    ctx.child_items = child_items;
    ctx.is_visible = visible;
    ctx.is_enabled = enabled;
    ctx.is_clip = clip;
    ctx.pos_x = px;
    ctx.pos_y = py;
    ctx.width = pw;
    ctx.height = ph;
    ctx.meta_cast = cast;
    ctx.btn_meta = meta;
    ctx.wx = x;
    ctx.wy = y;
    ctx.max_log = 0; /* silent walk; hit_probe_log handles logging */
    ctx.best_depth = -1;
    hit_probe_walk_tree(&ctx, root, 0, 0.0, 0.0);
    if (ctx.best_rank == 3 && ctx.best_item) {
        activate(ctx.best_item);
        return 1;
    }
    return 0;
}

/* gui_thread=1 when called from eglSwapBuffers (Qt GUI thread); 0 when called
 * from the NACI socket thread in interactive mode. The stock activation API
 * starts a QTimer and must only be driven from the GUI thread. */
static void deliver_input_events(int gui_thread) {
    void (*handle_mouse)(void *, const void *, const void *, int, int, int) =
        dlsym((void *)0 /* RTLD_DEFAULT */, HANDLE_MOUSE);
    int settings = settings_tour_enabled();
    const char *unit = getenv("NAC_RT_APP_UNIT");
    int climate = unit && !strcmp(unit, "climate");
    int media = media_tour_enabled();
    if (climate) {
        /* sendPostedEvents also runs on worker event loops. Even a queue
         * initially empty can receive a packet before the dequeue below. */
        if (input_head == input_tail || !gui_thread || !qt_gui_thread()) return;
        if (hit_probe_enabled())
            fprintf(stderr, "NAC_CLIMATE_INPUT_GUI verified=1 mirror=%p age_ms=%u\n",
                    hmi_inject_window, (unsigned)(nac_now_ms() - hmi_inject_render_ms));
    }
    if (settings && (input_head == input_tail || !gui_thread || !qt_gui_thread())) return;
    if (media && (input_head == input_tail || !gui_thread || !settings_gui_thread())) return;
    if (!handle_mouse && !settings && !media) return;
    if (hmi_timer_probe_pending && hmi_witness_button) {
        hmi_timer_probe_pending = 0;
        int (*remaining_time)(void *) = dlsym((void *)0, "_ZNK6QTimer13remainingTimeEv");
        if (remaining_time)
            fprintf(stderr, "NAC_QT_TIMER_PROBE next_pass remaining=%d\n",
                    remaining_time((char *)hmi_witness_button + 0x70));
        void *uikit = dlopen("/usr/lib/qt5/qml/UiKit/libdeclarative_uikitplugin.so.1.0.0", 1 /*RTLD_LAZY*/ | 4 /*RTLD_NOLOAD*/);
        int (*is_pressed)(void *) = uikit ? dlsym(uikit, "_ZNK10BaseButton9isPressedEv") : 0;
        if (is_pressed)
            fprintf(stderr, "NAC_QT_PRESSED_STATE next_pass=%d\n", is_pressed(hmi_witness_button));
    }
    _Bool (*visible)(void *) = dlsym((void *)0, "_ZNK7QWindow9isVisibleEv");
    _Bool (*exposed)(void *) = dlsym((void *)0, "_ZNK7QWindow9isExposedEv");
    for (;;) {
        queue_lock();
        if (input_head == input_tail) { queue_unlock(); return; }
        struct nac_input_event e = input_queue[input_head % NAC_INPUT_QUEUE];
        input_head++;
        queue_unlock();
        /* Validate the cached carousel window against topLevelWindows() before
         * every use (address-only comparison, never dereferenced). The returned
         * QList holds a ref to its Data, so this read is safe from either thread;
         * a stale pointer can only produce a false negative. This is the guard
         * that fixed the original getAndRef SIGSEGV. */
        const char *via = "focus";
        void *win;
        if (climate) {
            /* The raw Climate stream can show the secondary QQuickWindow
             * while focus remains on the primary. Do not send a burst to a
             * different screen, or trust an age bound for pointer liveness. */
            win = hmi_inject_window;
            via = "rendered";
            if (!climate_window_live(win, window_in_top_level_list, visible, exposed))
                win = 0;
        } else {
            win = live_input_window(gui_thread, &via);
        }
        if (!win) {
            if (hit_probe_enabled())
                fprintf(stderr, "NAC_INPUT_MISS gui=%d mirror=%p age_ms=%u\n",
                        gui_thread, hmi_inject_window, (unsigned)(nac_now_ms() - hmi_inject_render_ms));
            fprintf(stderr, "NAC_RT_INJECT_NO_WINDOW type=%u\n", e.type);
            continue;
        }
        if (settings || media) {
            if (e.type == 2) {
                if (hit_probe_enabled()) hit_probe_log(win, e.x, e.y);
                int rc = stock_button_activate(win, e.x, e.y);
                fprintf(stderr, "%s x=%u y=%u result=%d\n",
                        media ? "NAC_MEDIA_ACTIVATE" : "NAC_SETTINGS_ACTIVATE",
                        e.x, e.y, rc);
            }
            continue;
        }
        /* update the delivered mask only when the event actually goes out */
        if (e.type == 1) buttons_state |= 1;        /* Qt::LeftButton */
        else if (e.type == 2) buttons_state &= ~1;
        if (e.type != 0 || injected_moves < 8) {
            if (e.type == 0) injected_moves++;
            fprintf(stderr, "NAC_RT_INJECT type=%u x=%u y=%u win=%p via=%s buttons=%d vis=%d exp=%d\n",
                    e.type, e.x, e.y, win, via, buttons_state,
                    visible ? visible(win) : -1, exposed ? exposed(win) : -1);
        }
        double local[2] = {(double)e.x, (double)e.y};
        handle_mouse(win, local, local, buttons_state, 0 /*NoModifier*/, 0 /*MouseEventNotSynthesized*/);
        /* A release can synchronously close the screen. Do not query
         * its QML tree through a window invalidated by that same event. */
        if (climate && e.type == 2 && hit_probe_enabled() &&
            !climate_window_live(win, window_in_top_level_list, visible, exposed))
            continue;
        /* Opt-in passive hit observer (NAC_RT_HIT_PROBE=1, see hit_probe_log):
         * one read-only line per delivered release. On the GUI thread log
         * directly; on the socket thread latch only (see hit_probe_deferred). */
        if (e.type == 2 && hit_probe_enabled()) {
            if (gui_thread)
                hit_probe_log(win, (double)e.x, (double)e.y);
            else {
                hit_probe_deferred.win = win;
                hit_probe_deferred.x = (double)e.x;
                hit_probe_deferred.y = (double)e.y;
                hit_probe_deferred.pending = 1;
            }
        }
        /* Stock activation completion (carousel witness only): the BaseScreen
         * base class consumes raw window mouse input by design, so the vehicle
         * drives tiles through the focus/activate channel (the rotary-knob
         * path), not QML mouse events. Complete each delivered click with that
         * same stock API on the GUI thread. NAC_RT_NAVIGATE=1 does not use this
         * path (see deliver_nav_requests: same API, but driven by the bridge's
         * own request slot, cooldown and validation). */
        if (gui_thread && e.type == 2 && !nav_mode && hmi_carousel_test_enabled() &&
            win == hmi_carousel_window && hmi_carousel_item) {
            int index = carousel_tile_at((int)e.x, (int)e.y, rt_width(), rt_height());
            if (index >= 0) {
                /* The QML engine dlopens the UiKit plugin into the local scope,
                 * so resolve its BaseScreen/BaseButton API through an explicit
                 * RTLD_NOLOAD handle. */
                void *uikit = hmi_uikit_handle();
                void (*set_focus)(void *, int) = uikit ? dlsym(uikit, "_ZN10BaseScreen13setFocusIndexEi") : 0;
                int (*count)(void *) = uikit ? dlsym(uikit, "_ZNK10BaseScreen19focusableItemsCountEv") : 0;
                void *(*item_at)(void *, int) = uikit ? dlsym(uikit, "_ZNK10BaseScreen13focusableItemEi") : 0;
                void (*button_activate)(void *) = uikit ? dlsym(uikit, "_ZN10BaseButton8activateEv") : 0;
                int total = count ? count(hmi_carousel_item) : -1;
                void *tile = item_at ? item_at(hmi_carousel_item, index) : 0;
                fprintf(stderr, "NAC_HMI_TRACE activate tile=%d count=%d item=%p\n", index, total, tile);
                if (set_focus) set_focus(hmi_carousel_item, index);
                if (button_activate && tile) {
                    hmi_witness_button = tile; /* the signal/timer hooks filter on this */
                    int (*is_pressed)(void *) = uikit ? dlsym(uikit, "_ZNK10BaseButton9isPressedEv") : 0;
                    int (*remaining_time)(void *) = dlsym((void *)0, "_ZNK6QTimer13remainingTimeEv");
                    if (is_pressed)
                        fprintf(stderr, "NAC_QT_PRESSED_STATE before_activate=%d\n", is_pressed(tile));
                    fprintf(stderr, "NAC_HMI_TRACE BaseButton::activate tile=%d\n", index);
                    button_activate(tile);
                    if (is_pressed)
                        fprintf(stderr, "NAC_QT_PRESSED_STATE after_activate=%d\n", is_pressed(tile));
                    if (remaining_time)
                        fprintf(stderr, "NAC_QT_TIMER_PROBE after_activate remaining=%d\n",
                                remaining_time((char *)tile + 0x70));
                    hmi_timer_probe_pending = 1;
                    /* The genuine chain does the rest by itself: activate()
                     * starts the button's own ~50ms activation QTimer, whose
                     * timeout drives onActivationTimeout -> released + clicked
                     * -> the QML onClicked handler -> the stock
                     * CCarouselHandler::applicationChanged(int) body. Do not
                     * call those slots directly here. */
                }
            }
        }
    }
}

/* ---- event-loop heartbeat -------------------------------------------------
 * The factory HMI runs the basic QQuick render loop and calls
 * QCoreApplication::sendPostedEvents(QObject*, int) from its own event loop;
 * interposing it (pass-through via dlsym(RTLD_NEXT), resolved lazily and only
 * used when non-null) gives the nav driver a GUI-thread tick that exists even
 * when the scene renders nothing. Verified exported by libQt5Core 5.5.0
 * (_ZN16QCoreApplication16sendPostedEventsEP7QObjecti). */
void _ZN16QCoreApplication16sendPostedEventsEP7QObjecti(void *receiver, int type) {
    static void *(*real)(void *, int);
    if (!real) real = dlsym(NEXT, "_ZN16QCoreApplication16sendPostedEventsEP7QObjecti");
    /* Call the real dispatcher FIRST: running nav delivery before it re-entered
     * the timer/event machinery and correlated with the post-activation crash in
     * QTimerInfoList::activateTimers observed in run-nav-test. */
    if (real) real(receiver, type);
    if (nav_mode) deliver_nav_requests();
    /* Queued NACI input also gets a GUI-thread delivery point here. The stock
     * app QML is static once shown (no further eglSwapBuffers), so swap-only
     * delivery would leave clicks inside a real app screen queued forever.
     * sendPostedEvents is called by the same GUI thread/event loop as the swap
     * path; the reentrancy guard protects the nested Qt dispatches. Input is
     * only delivered when the queue is non-empty (deliver_input_events is a
     * no-op otherwise), so idle behaviour is unchanged. */
    if (!interactive_mode) {
        static int delivering;
        if (!delivering) {
            delivering = 1;
            deliver_input_events(1);
            delivering = 0;
        }
    }
    /* A safe GUI-thread grab point for the status-bar QQuickWindows is kept
     * only for the old separate-window experiment. In shared-window mode the
     * bars are reparented into the carousel scene and grabWindow() is both
     * unnecessary and fatal (QOpenGLContext::makeCurrent abort), so the tick
     * below only asks the carousel window to repaint. */
    if (hmi_shared_statusbar_mode()) {
        static unsigned int shared_ticks;
        if ((++shared_ticks % 20) == 0) hmi_statusbar_shared_tick();
    } else if (getenv("NAC_RT_GRAB_STATUSLINE")) {
        hmi_grab_statusbars();
    }
}

/* ---- D-Bus call tracing (NAC_RT_DBUS_TRACE=1) -----------------------------
 * Real apps block in the AFW/NSM lifecycle handshake; this hook logs the exact
 * QDBusMessage method calls each real process creates so the waiting call can
 * be identified (diagnostic only, pass-through). QDBusMessage is returned by
 * sret (8-byte object on ARM32) and the four arguments are const QString&. */
static int dbus_trace_enabled(void) {
    const char *v = getenv("NAC_RT_DBUS_TRACE");
    return v && v[0] == '1' && !v[1];
}
void *_ZN12QDBusMessage16createMethodCallERK7QStringS2_S2_S2_(
    void *out, const void *service, const void *path, const void *iface, const void *method) {
    static void *(*real)(void *, const void *, const void *, const void *, const void *);
    if (!real) real = dlsym(NEXT, "_ZN12QDBusMessage16createMethodCallERK7QStringS2_S2_S2_");
    char svc[72] = {0}, pth[72] = {0}, ifc[72] = {0}, mth[72] = {0};
    if (dbus_trace_enabled()) {
        hmi_trace_label(service, svc);
        hmi_trace_label(path, pth);
        hmi_trace_label(iface, ifc);
        hmi_trace_label(method, mth);
        fprintf(stderr, "NAC_DBUS_CALL svc=%s path=%s iface=%s method=%s\n", svc, pth, ifc, mth);
    }
    if (real) return real(out, service, path, iface, method);
    return 0;
}

/* socket reader thread: NACI packets only; the GUI thread owns the fd */
static void *input_thread(void *arg);

__attribute__((constructor)) static void init_stream_thread(void) {
    /* Start the stream thread at library load, not from the first
     * eglSwapBuffers. Before apps-m10 the thread (and therefore connect())
     * only existed after the app's first swap, so "no stream connect" could
     * only ever mean "no swap" and a late router listener had nothing to
     * retry. Opt out with NAC_RT_NO_INPUT; the swap hook keeps its own
     * idempotent start for the cases where the env was set later. */
    extern char *getenv(const char *);
    unsigned long tid;
    if (getenv("NAC_RT_STREAM") && !getenv("NAC_RT_NO_INPUT")
            && !input_thread_started) {
        if (pthread_create(&tid, 0, input_thread, 0) == 0)
            input_thread_started = 1;
    }
}

/* Probe port: explicit NAC_RT_STREAM_PARK_PORT, else the stream port + 100.
 * Parsed from the NAC_RT_STREAM spec exactly like stream_connect() does. */
static int stream_spec_port(void) {
    const char *spec = getenv("NAC_RT_STREAM");
    const char *colon = 0;
    __SIZE_TYPE__ i;
    if (spec && *spec) {
        for (i = 0; spec[i]; i++) if (spec[i] == ':') colon = spec + i;
        if (colon && colon[1]) return atoi(colon + 1);
    }
    return 5555;
}

static int park_probe_port(void) {
    if (stream_park_port_cached > 0) return stream_park_port_cached;
    {
        int port = 0;
        const char *v = getenv("NAC_RT_STREAM_PARK_PORT");
        if (v && *v) port = atoi(v);
        if (port <= 0) {
            port = stream_spec_port() + 100;
            if (port < 1024 || port > 65535) port = 5655;
        }
        if (port < 1024 || port > 65535) port = 5655;
        stream_park_port_cached = port;
    }
    return stream_park_port_cached;
}

/* Bridge-internal release timer: seconds of guest monotonic time spent parked
 * before the bridge unparks on its own. Explicit env wins; otherwise a capture
 * that switched the park on (NAC_RT_STREAM_PARK=1) gets PARK_AUTO_DEFAULT_S,
 * so a snapshot can never be handed out in a permanently silent state. 0 (or
 * a negative value) disables the timer. */
static int park_auto_seconds(void) {
    if (stream_park_auto_cached >= 0) return stream_park_auto_cached;
    {
        const char *v = getenv("NAC_RT_STREAM_PARK_AUTO_S");
        int s = -1;
        if (v && *v) s = atoi(v);
        if (s < 0) s = stream_park_wanted ? PARK_AUTO_DEFAULT_S : 0;
        stream_park_auto_cached = s;
        if (s > 0)
            fprintf(stderr, "NAC_RT_STREAM_PARK_AUTO_ENABLED seconds=%d\n", s);
    }
    return stream_park_auto_cached;
}

static long park_monotonic_ms(void) {
    struct timespec_glibc ts;
    extern int clock_gettime(int, struct timespec_glibc *);
    if (clock_gettime(1 /* CLOCK_MONOTONIC */, &ts) != 0) return 0;
    return ts.tv_sec * 1000L + ts.tv_nsec / 1000000L;
}

static void park_listen_close(void) {
    if (stream_park_listen >= 0) {
        close(stream_park_listen);
        stream_park_listen = -1;
    }
}

/* Open the probe listener ONCE per parked window. Failure is reported and
 * leaves the marker-file release as the only path (fail visible, not silent). */
static int park_listen_open(void) {
    int port = park_probe_port();
    unsigned int addr = inet_addr("0.0.0.0");
    int s = socket(AF_INET, SOCK_STREAM, 0);
    struct sockaddr_in sa;
    if (s < 0) { fprintf(stderr, "NAC_RT_STREAM_PARK_LISTEN rc=-1 reason=socket\n"); return -1; }
    memset(&sa, 0, sizeof(sa));
    sa.sin_family = AF_INET;
    sa.sin_port = htons((unsigned short)port);
    sa.sin_addr.s_addr = addr;
    { int one = 1; setsockopt(s, SOL_SOCKET, 2 /* SO_REUSEADDR */, &one, sizeof(one)); }
    if (bind(s, &sa, sizeof(sa)) != 0) {
        extern int *__errno_location(void);
        fprintf(stderr, "NAC_RT_STREAM_PARK_LISTEN rc=-1 port=%d reason=bind errno=%d\n",
                port, *__errno_location());
        close(s); return -1;
    }
    if (listen(s, 1) != 0) {
        fprintf(stderr, "NAC_RT_STREAM_PARK_LISTEN rc=-1 port=%d reason=listen\n", port);
        close(s); return -1;
    }
    {   /* The listener never blocks: recv() on the accepted client gives up
         * immediately and the loop's own usleep() paces the window. */
        struct timeval tv; tv.tv_sec = 0; tv.tv_usec = 0;
        setsockopt(s, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof(tv));
    }
    stream_park_listen = s;
    fprintf(stderr, "NAC_RT_STREAM_PARK_LISTEN rc=0 port=%d\n", port);
    return s;
}

/* One parked-window step: returns 1 when the park must be released.
 * probe: any inbound byte(s); 0x01 = the host serial-ACK probe.
 * timer: park_auto_seconds() of guest monotonic time spent in this window.
 * file:  the marker vanished (the console/mailbox path worked after all). */
static int park_window_step(long t_park_ms) {
    int release = 0;
    if (stream_park_listen < 0) park_listen_open();
    if (stream_park_listen >= 0) {
        int c = accept(stream_park_listen, (void *)0, (void *)0);
        if (c < 0) {
            /* A restored descriptor can be dead: -loadvm rewinds the guest's
             * socket state, exactly like the stream fd this park exists for.
             * Close it so the next window step opens a FRESH listener
             * (EAGAIN/EWOULDBLOCK is the benign "no client yet" case). */
            extern int *__errno_location(void);
            int e = *__errno_location();
            if (e != 11 && e != 4 /* EAGAIN/EWOULDBLOCK, EINTR */) {
                fprintf(stderr, "NAC_RT_STREAM_PARK_LISTEN_RESTORE errno=%d "
                                "(reopening on the next step)\n", e);
                park_listen_close();
            }
        } else if (c >= 0) {
            unsigned char got[4];
            int n = (int)recv(c, got, sizeof(got), 0);
            close(c);
            if (n > 0 && got[0] == PARK_PROBE_BYTE) {
                release = 1;
                stream_park_release_reason = 1;
                fprintf(stderr, "%s reason=probe byte=%d\n",
                        stream_park_release_marker, (int)got[0]);
            } else {
                /* Anything else (a probe that says 0x00, a stray client that
                 * connects and sends nothing) is NOT a release. */
                fprintf(stderr, "NAC_RT_STREAM_PARK_PROBE_IGNORED bytes=%d\n", n);
            }
        }
    }
    if (!release) {
        int auto_s = park_auto_seconds();
        if (auto_s > 0 && t_park_ms > 0 && park_monotonic_ms() - t_park_ms >= (long)auto_s * 1000L) {
            release = 1;
            stream_park_release_reason = 2;
            fprintf(stderr, "%s reason=timer seconds=%d\n",
                    stream_park_release_marker, auto_s);
        }
    }
    if (!release && access(stream_park_path, 0) != 0) {
        /* Marker removed by the mailbox path while we were waiting. */
        release = 1;
        stream_park_release_reason = 0;
    }
    if (release && stream_park_release_reason != 0) {
        /* A probe-byte or timer release must be PERMANENT. The marker file is
         * the park latch: the input loop re-enters the park branch whenever
         * the file exists, so leaving it behind re-parks the bridge on the
         * very next iteration and the reconnect branch is never reached
         * (resume-1 2026-11-29: probe accepted on attempt 2, 0 console bytes,
         * no frame -- the restored UART cannot remove the file). The
         * CLI-inband release unlinks here too (stream_cli); the file-vanish
         * release (reason 0) needs no unlink. */
        extern int unlink(const char *);
        unlink(stream_park_path);
    }
    return release;
}

/* ---- in-band release over the stream channel (2026-12-01) ------------------
 * The restored UART is dead (resume-1 2026-11-29: 0 console bytes in 8 min),
 * so every park/release marker the bridge prints is unobservable after a
 * -loadvm. The stream socket is the ONE channel the host controls on both
 * sides: the bridge connects to the host viewer (stream port), the host writes
 * into the same socket. That write direction is a control channel for this
 * lane only: a record "NACR" + action byte, answered in-band by the bridge, so
 * the host can (a) learn whether the park is CURRENTLY latched and made
 * observable (CLI `attempt`) and (b) release the park without any guest input
 * (CLI `release` after its probe port stopped answering). Guest input (NACI)
 * is unchanged; a record that is not NACR is parsed exactly as before.
 *
 * Deliberately in-band and NOT counted as a frame: the host never invents
 * pixels, it only reads the bridge's own state over a channel that survives
 * loadvm. */
#define STREAM_CLI_MAGIC "NACR"
#define STREAM_CLI_ATTEMPT 1   /* is the park latched + probe listener bound? */
#define STREAM_CLI_RELEASE 2   /* release the park (falls back to the marker) */
#define STREAM_CLI_DIRECT 3    /* chain-kill attribution: no input thread */
#define STREAM_CLI_STATUS 4    /* state readback only */
#define STREAM_CLI_MAX 4       /* bounded: a foreign client must not queue */
static volatile int stream_cli_attempts;   /* CLI records seen this process */
static volatile int stream_cli_releases;   /* CLI releases honoured */
static volatile int stream_release_watch;  /* input thread alive at loadvm */

/* TCP_INFO (Linux struct tcp_info prefix on armhf 3.10, ABI stable first 8
 * unsigned bytes: state, ca_state, retransmits, probes, backoff, options,
 * wscale bits, flags). The link state is the only thing the host cannot see
 * from the outside, and it is what distinguishes "the restored fd is dead but
 * still bound to my 4-tuple" from "the host is not connected at all". */
struct nac_tcp_info_head {
    unsigned char state, ca_state, retransmits, probes, backoff, options, wscale, flags;
};
#define IPPROTO_IP 0
#define TCP_INFO 11

static int stream_link_state(void) {
    extern int getsockopt(int, int, int, void *, unsigned int *);
    int s = stream_sock;
    struct nac_tcp_info_head ti;
    unsigned int len = sizeof(ti);
    int rc;
    if (s < 0) return -1;
    memset(&ti, 0, sizeof(ti));
    rc = getsockopt(s, IPPROTO_IP, TCP_INFO, &ti, &len);
    if (rc != 0) return -2;
    return (int)ti.state;
}

/* Caller holds stream_lock. One CLI record in, one CLI answer out. */
static void stream_cli(int action) {
    char out[128];
    int n;
    int s = stream_sock;
    int st = stream_link_state();
    int want = 0;
    if (action == STREAM_CLI_ATTEMPT || action == STREAM_CLI_STATUS)
        want = 1;
    n = 0;
    out[n++] = 'N'; out[n++] = 'A'; out[n++] = 'C'; out[n++] = 'R';
    out[n++] = (char)(action & 0xff);
    out[n++] = (char)(want ? stream_parked : (stream_parked ? 2 : 0));
    out[n++] = (char)(stream_park_wanted ? 1 : 0);
    out[n++] = (char)(stream_park_listen >= 0 ? 1 : 0);
    out[n++] = (char)(stream_own_connects > 255 ? 255 : stream_own_connects);
    out[n++] = (char)(stream_cli_attempts > 255 ? 255 : stream_cli_attempts);
    out[n++] = (char)(stream_cli_releases > 255 ? 255 : stream_cli_releases);
    out[n++] = (char)(stream_release_watch > 255 ? 255 : stream_release_watch);
    out[n++] = (char)(stream_sock < 0 ? 0xff : (st & 0xff));
    out[n++] = 0;   /* reserved: keeps the answer 14 bytes, wire-stable */
    if (s < 0) { stream_sock = stream_connect(); s = stream_sock; }
    if (s < 0) return;
    if (send_all(s, out, (__SIZE_TYPE__)n) != 0) {
        close(s);
        stream_sock = -1;
        fprintf(stderr, "NAC_RT_STREAM_CLI_LOST action=%d\n", action);
        return;
    }
    if (want) {
        ++stream_cli_attempts;
        fprintf(stderr, "NAC_RT_STREAM_CLI action=attempt parked=%d "
                        "listen=%d park_wanted=%d link=%d own=%d bin=%d\n",
                (int)stream_parked, (int)(stream_park_listen >= 0),
                (int)stream_park_wanted, st, (int)stream_own_connects,
                (int)(stream_sock >= 0));
        return;
    }
    if (action == STREAM_CLI_RELEASE) {
        if (stream_parked) {
            ++stream_cli_releases;
            park_listen_close();
            stream_parked = 0;   /* caller holds stream_lock (CLI dispatch) */
            stream_park_release_reason = 3;   /* probe-out (see the marker) */
            if (access(stream_park_path, 0) == 0) {   /* keep the guest filesystem clean */
                extern int unlink(const char *);
                unlink(stream_park_path);
            }
            fprintf(stderr, "%s reason=cli-inband bytes=%d\n",
                    stream_park_release_marker, n);
        }
        return;
    }
    fprintf(stderr, "NAC_RT_STREAM_CLI action=%d release_watch=%d\n",
            action, (int)stream_release_watch);
}

/* Session liveness ping for the host viewer: "NACP" + pid, once a second on the
 * SAME socket. It tells the live host (a) that a guest process is still
 * feeding this connection and (b) which pid it is, so a fresh process after
 * -loadvm is identifiable in the host's evidence. The bridge is a preload with
 * no constructors, so the thread starts from the same entry points the input
 * thread uses. */
#define SESSION_PING_US 1000000L
static volatile int ping_thread_started;
static void *ping_thread(void *arg) {
    (void)arg;
    for (;;) {
        if (stream_sock >= 0 && !stream_parked) {
            char p[8];
            int pid;
            extern int getpid(void);
            p[0] = 'N'; p[1] = 'A'; p[2] = 'C'; p[3] = 'P';
            pid = getpid();
            p[4] = (char)(pid & 0xff);
            p[5] = (char)((pid >> 8) & 0xff);
            p[6] = (char)((pid >> 16) & 0xff);
            p[7] = (char)((pid >> 24) & 0xff);
            stream_lock();
            if (stream_sock >= 0 && !stream_parked
                    && send_all(stream_sock, p, sizeof(p)) != 0)
                fprintf(stderr, "NAC_RT_STREAM_PING_LOST pid=%d\n", pid);
            stream_unlock();
        }
        usleep(SESSION_PING_US);
    }
    return 0;
}

static void *input_thread(void *arg) {
#ifdef NAC_NATIVE_FB
    return native_tablet();
#endif
    (void)arg;
    unsigned char buf[16];
    __SIZE_TYPE__ have = 0;
    long t_park_ms = 0;
    /* Post-restore fd polarity (2026-12-01). The fd to the PRE-load host (the
     * create run's viewer) is captured state: after a fresh-process -loadvm
     * that peer is gone and nothing ever arrives on it, so a blocking recv()
     * there returns EAGAIN forever. A LIVE link to THIS process's host viewer
     * always carries the session PING ('N','A','C','P') within SESSION_PING_S,
     * and it can also be named directly: a TCP connection to us cannot exist
     * before this process called connect(), so `own` (connect successes seen
     * in this process) at loadvm time, or only in-band CLI traffic on this fd,
     * proves the fd belongs to the pre-load host. */
    int stale = 0;          /* fd rewound onto the pre-load host */
    int car_seen = 0;       /* this fd carried an in-band CLI record */
    int own_at_start = -1;  /* own connect count when the first fd is judged */
    long t_verdict_ms = 0;  /* 0 = waiting for the liveness verdict */
    {
        extern int getpid(void);
        fprintf(stderr, "NAC_RT_STREAM_INPUT_START pid=%d watch=%d own=%d\n",
                getpid(), (int)stream_release_watch, (int)stream_own_connects);
    }
    own_at_start = stream_own_connects;
    stream_release_watch = 1;   /* from here on the park window always runs */
    {   /* capture-barrier knob, read once (never forwarded as a guest env) */
        const char *p = getenv("NAC_RT_STREAM_PARK");
        stream_park_wanted = (p && *p && *p != '0');
        if (stream_park_wanted) {
            fprintf(stderr, "NAC_RT_STREAM_PARK_ENABLED path=%s\n", stream_park_path);
            (void)park_auto_seconds();
        }
    }
    while (1) {
        if ((stream_park_wanted || stream_release_watch)
                && (stream_parked || access(stream_park_path, 0) == 0)) {
            if (!stream_parked) {
                stream_lock();
                if (stream_sock >= 0) {
                    extern int shutdown(int, int);
                    shutdown(stream_sock, 2);
                    close(stream_sock);
                    stream_sock = -1;
                }
                stream_parked = 1;
                stream_unlock();
                fprintf(stderr, "NAC_RT_STREAM_PARKED path=%s\n", stream_park_path);
                t_park_ms = park_monotonic_ms();
                stream_park_release_reason = 0;
                park_listen_open();   /* BEFORE the block: savevm may come now */
            }
            if (park_window_step(t_park_ms)) {
                park_listen_close();
                stream_lock();
                stream_parked = 0;
                stream_unlock();
                if (stream_park_release_reason == 0)
                    fprintf(stderr, "NAC_RT_STREAM_UNPARKED path=%s\n", stream_park_path);
                else
                    fprintf(stderr, "NAC_RT_STREAM_UNPARKED reason=%s\n",
                            stream_park_release_reason == 1 ? "probe" :
                            (stream_park_release_reason == 3 ? "probe-out" : "timer"));
                t_park_ms = 0;
            } else {
                usleep(200000);
            }
            continue;
        }
        if (stream_parked) {
            stream_parked = 0;
            fprintf(stderr, "NAC_RT_STREAM_UNPARKED path=%s\n", stream_park_path);
        }
        int sock = stream_sock;
        if (sock < 0) {
            /* The HMI stops swapping once the scene is idle, so the compose
             * path may never call send_frame_packet() again after a link flap
             * (slirp carrier loss under TCG); establish the stream from here
             * and re-send the cached frame so the host keeps the last real
             * render. send_frame_packet() requires the caller to hold
             * stream_lock. */
            stream_lock();
            if (stream_sock < 0) stream_sock = stream_connect();
            sock = stream_sock;
            if (sock >= 0 && cached_frame)
                send_frame_packet(cached_frame, cached_w, cached_h);
            stream_unlock();
            if (sock < 0) {
                /* Exponential backoff 200 ms .. 2 s: the router listener may be
                 * starting, so early attempts are cheap and later ones do not
                 * hammer a slirp that is still coming up. */
                int shift = connect_fail_streak;
                unsigned long ms = 200;
                if (shift > 4) shift = 4;
                ms <<= shift;
                if (ms > 2000) ms = 2000;
                usleep((unsigned int)(ms * 1000));
            } else {
                usleep(500000);
            }
            continue;
        }
        long t_recv = park_monotonic_ms();
        int n = recv(sock, buf + have, sizeof(buf) - have, 0);
        long quiet = park_monotonic_ms() - t_recv;
        if (n < 0) {
            extern int *__errno_location(void);
            int e = *__errno_location();
            /* SO_RCVTIMEO (set in stream_connect) makes an IDLE but healthy
             * connection return EAGAIN every second; that is only a wake-up so
             * the loop can re-check stream_sock, never a disconnect. Anything
             * else (ETIMEDOUT from keepalive on a rewound/restored connection,
             * ECONNRESET, EPIPE, ...) is a real death. */
            if (e == 11 /* EAGAIN == EWOULDBLOCK on Linux */) {
                continue;  /* idle wake-up, connection still alive */
            }
            have = 0;
            fprintf(stderr, "NAC_RT_STREAM_DEAD errno=%d (recv)\n", e);
            /* The host viewer drops an idle stream (socket error / flush
             * error), or a loadvm rewound this fd onto a dead peer. The GUI
             * thread may never send again while the scene is idle, so the
             * death must be detected here: reset the fd so the sock<0 branch
             * reconnects and re-sends the cached frame. shutdown() instead of
             * close(2): the GUI thread owns the fd and must not see it reused;
             * shutdown just makes its sends fail. */
            stream_lock();
            if (stream_sock == sock) {
                extern int shutdown(int, int);
                shutdown(sock, 2);
                stream_sock = -1;
            }
            stream_unlock();
            usleep(500000);
            continue;
        }
        if (n == 0) {
            have = 0;
            /* EOF: peer closed (host restore barrier or viewer exit). Same
             * reset path as a socket error. */
            fprintf(stderr, "NAC_RT_STREAM_EOF (recv)\n");
            stream_lock();
            if (stream_sock == sock) {
                extern int shutdown(int, int);
                shutdown(sock, 2);
                stream_sock = -1;
            }
            stream_unlock();
            usleep(500000);
            continue;
        }
        if (!car_seen && buf[0] == 'N' && buf[1] == 'A' && buf[2] == 'C' &&
            buf[3] == 'R')
            car_seen = 1;
        /* Liveness verdict on a restored fd (see the header of this thread):
         * only the SESSION PING proves a live link to a host that exists now.
         * Nothing proves death faster than the pid switch: after a
         * fresh-process -loadvm this process issued no connect yet and CLIs
         * arrive from the host's control socket on some fd. A stale fd is
         * replaced by a REAL connect() to the host the guest is configured
         * for, i.e. the same path a cold boot takes. quiet is this read's
         * timing: the restored stream fd has SO_RCVTIMEO=1 s (the 1 s idle
         * wake-up), the host's control socket does not, so an overlong read
         * is itself evidence that this fd is not our stream. */
        if (t_verdict_ms == 0) {
            if (buf[0] == 'N' && buf[1] == 'A' && buf[2] == 'C' && buf[3] == 'P') {
                t_verdict_ms = park_monotonic_ms();
                stale = 0;
            } else if (car_seen || stream_own_connects == own_at_start || quiet > 1500) {
                stale = 1;
                fprintf(stderr,
                        "NAC_RT_STREAM_POLL_STALE fd=%d own=%d own_at_start=%d "
                        "cli=%d quiet=%ld first_byte=%d\n",
                        sock, (int)stream_own_connects, own_at_start,
                        car_seen, quiet, (int)buf[0]);
            } else {
                t_verdict_ms = park_monotonic_ms();
            }
        } else if (!car_seen && stream_own_connects == own_at_start
                   && park_monotonic_ms() - t_verdict_ms > 2000) {
            stale = 1;
            fprintf(stderr, "NAC_RT_STREAM_POLL_SILENT fd=%d\n", sock);
        }
        if (stale) {
            stream_lock();
            if (stream_sock == sock) {
                extern int shutdown(int, int);
                shutdown(sock, 2);
                stream_sock = stream_connect();   /* ours: own_connects++ */
            }
            stream_unlock();
            have = 0;
            car_seen = 0;
            stale = 0;
            t_verdict_ms = 0;
            own_at_start = stream_own_connects;
            usleep(500000);
            continue;
        }
        /* parse complete records: "NACR" u8 action (in-band control, 6 bytes
         * including the answer's own action byte) or the NACI packets
         * "NACI" u8 type u32 x u32 y (guest input, 13 bytes). */
        have += (unsigned int)n;
        __SIZE_TYPE__ pos = 0;
        while (have - pos >= 6 && buf[pos] == 'N' && buf[pos + 1] == 'A' &&
               buf[pos + 2] == 'C' && buf[pos + 3] == 'R') {
            int action = (int)buf[pos + 4];
            pos += 6;
            stream_lock();
            stream_cli(action);
            if (action == STREAM_CLI_RELEASE && stream_sock >= 0 && cached_frame) {
                /* The park is gone: re-send the cached real frame on the
                 * connection this CLI arrived on (the ordinary path below
                 * keeps its own copy of the socket). */
                send_frame_packet(cached_frame, cached_w, cached_h);
            }
            stream_unlock();
        }
        while (have - pos >= 13 && buf[pos] == 'N' && buf[pos + 1] == 'A' &&
               buf[pos + 2] == 'C' && buf[pos + 3] == 'I') {
            unsigned int type = buf[pos + 4];
            unsigned int x = (unsigned)buf[pos + 5] | ((unsigned)buf[pos + 6] << 8) |
                             ((unsigned)buf[pos + 7] << 16) | ((unsigned)buf[pos + 8] << 24);
            unsigned int y = (unsigned)buf[pos + 9] | ((unsigned)buf[pos + 10] << 8) |
                             ((unsigned)buf[pos + 11] << 16) | ((unsigned)buf[pos + 12] << 24);
            if (type <= 2) {
                static int naci_logged;
                if (!naci_logged) {
                    naci_logged = 1;
                    fprintf(stderr, "NAC_RT_NACI_RX type=%u x=%u y=%u\n", type, x, y);
                }
                enqueue_input((int)type, x, y);
                /* Interactive mode: act on the click here, but DO NOT deliver a
                 * raw Qt mouse event from the socket thread. On this Qt 5.5/ARM
                 * build a delivered press into the live carousel crashed the
                 * HMI in QTimerInfoList::activateTimers (NAC_RT_HMI_EXIT=139)
                 * during run-nav-test. The bridge handles menu/nav actions
                 * itself; raw injection stays for the non-interactive witness
                 * (delivered on the GUI thread from eglSwapBuffers). */
#ifdef NAC_BRIDGE_DIAG_MENU
                menu_action((int)type, x, y);
#endif
            }
            pos += 13;
        }
        if (pos > 0) { memcpy(buf, buf + pos, have - pos); have -= pos; }
        if (have == sizeof(buf)) have = 0; /* garbage guard */
    }
    return 0;
}

/* Opt-in Xvfb root streaming: libNacX11Grab.so writes the composed X root as
 * /tmp/nac-x11.rgb; send it on the NACF stream so the viewer sees the real
 * X11 display (main window + status-bar windows) instead of the single EGL
 * surface. Diagnostic only; bounded number of sends. */
static void *x11_stream_thread(void *arg) {
    extern int open(const char *, int, ...);
    extern long read(int, void *, unsigned long);
    int w = 1920, h = 720, sends = 0;
    unsigned char *buf;
    const char *e;
    (void)arg;
    e = getenv("NAC_RT_W"); if (e && *e) w = atoi(e);
    e = getenv("NAC_RT_H"); if (e && *e) h = atoi(e);
    if (w <= 0 || h <= 0 || w > 4096 || h > 2160) return 0;
    buf = (unsigned char *)malloc((__SIZE_TYPE__)w * h * 3);
    if (!buf) return 0;
    for (;;) {
        int fd;
        long got = 0, need = (long)w * h * 3;
        usleep(500000);
        if (sends >= 10) { usleep(5000000); continue; }
        if (stream_sock < 0) continue;
        fd = open("/tmp/nac-x11.rgb", 0);
        if (fd < 0) continue;
        while (got < need) {
            long n = read(fd, buf + got, (unsigned long)(need - got));
            if (n <= 0) break;
            got += n;
        }
        close(fd);
        if (got == need) {
            stream_lock();
            send_frame_packet(buf, w, h);
            stream_unlock();
            if (!sends)
                fprintf(stderr, "NAC_RT_X11_STREAM_FRAME size=%dx%d src=/tmp/nac-x11.rgb\n", w, h);
            ++sends;
            usleep(2000000);
        }
    }
    return 0;
}

unsigned eglSwapBuffers(void *display, void *surface) {
    unsigned (*swap)(void *, void *) = dlsym(NEXT, "eglSwapBuffers");
    static int swap_entered;
    static unsigned swap_count;
    if (!swap_entered) {
        swap_entered = 1;
#ifdef NAC_BRIDGE_DIAG_MENU
        const char *v = getenv("NAC_RT_PAYLOAD_MENU");
        menu_level = 0;
        if (v && v[0] >= '1' && v[0] <= '9' && !v[1]) menu_level = v[0] - '0';
        interactive_mode = menu_level > 0;
        /* WHD shell: composite the 1920x720 car geometry + draw sidebars and
         * per-tile emulator pages. Opt-in (run-carousel.sh sets it) so every
         * existing witness keeps its pre-shell frames byte-for-byte. */
        shell_mode = interactive_mode && env_flag("NAC_RT_WHDSHELL");
#else
        /* The payload menu and the WHD shell are research tooling, not part of
         * the 1:1 bridge. They are compiled out by default; an env request is
         * logged once and ignored so a stale launcher cannot silently expect a
         * page that this artifact cannot draw. */
        interactive_mode = 0;
        if (getenv("NAC_RT_PAYLOAD_MENU") || env_flag("NAC_RT_WHDSHELL")) {
            fprintf(stderr, "NAC_DIAG_MENU_UNAVAILABLE feature=payload-menu|whdshell "
                            "note=build_with_NAC_BRIDGE_DIAG_MENU reason=not_compiled_in\n");
        }
#endif
        /* COMPOSE and STATUSBAR_SHOW are real-window composition modes, not
         * payload-menu features. The r20 combined lane needs them with the
         * payload menu OFF so tile clicks keep the raw stock mouse path
         * (interactive mode acts on the socket thread and only drives the
         * nav/payload slots). Every existing lane that sets PAYLOAD_MENU keeps
         * its exact previous behaviour (interactive_mode=1). */
        statbar_show_mode = env_flag("NAC_RT_STATUSBAR_SHOW");
        compose_mode = env_flag("NAC_RT_COMPOSE");
        if (env_flag("NAC_RT_X11_STREAM")) compose_mode = 0; /* X root frame wins */
#ifdef NAC_BRIDGE_DIAG_MENU
        if (compose_mode && shell_mode) shell_mode = 0;   /* real bars win */
#endif
        if (statbar_show_mode)
            fprintf(stderr, "NAC_RT_STATUSBAR_SHOW_REQUESTED=1\n");
        if (compose_mode)
            fprintf(stderr, "NAC_RT_COMPOSE=1 note=software-compositor-real-windows\n");
#ifdef NAC_BRIDGE_DIAG_MENU
        if (interactive_mode)
            fprintf(stderr, "NAC_PAYLOAD_MENU_ENABLED level=%d%s\n", menu_level,
                    menu_level >= 2 ? " (page owns a carousel button)" : "");
        if (shell_mode) fprintf(stderr, "NAC_RT_WHDSHELL_REQUEST=1\n");
#endif
        /* The sabrelite RTC starts at 1970; use the host epoch passed by the
         * launcher so the shell clock and guest log times are meaningful.
         * CLOCK_MONOTONIC (nav pacing) is unaffected by a wall-clock step. */
        {
            const char *epoch = getenv("NAC_RT_EPOCH");
            long seconds = epoch ? (long)atoi(epoch) : 0;
            if (seconds > 1000000000L) {
                struct timeval_glibc { long tv_sec; long tv_usec; };
                int (*settimeofday_fn)(const void *, const void *) =
                    dlsym((void *)0, "settimeofday");
                struct timeval_glibc tv;
                tv.tv_sec = seconds;
                tv.tv_usec = 0;
                if (settimeofday_fn) {
                    settimeofday_fn(&tv, (const void *)0);
                    fprintf(stderr, "NAC_RT_GUEST_EPOCH=%ld\n", seconds);
                }
            }
        }
        nav_init();
        {
            void *(*current_thread)(void) = dlsym((void *)0, "_ZN7QThread13currentThreadEv");
            if (current_thread) nav_gui_thread = current_thread();
        }
        /* A request published before this first swap (e.g. a click during the
         * login) is coalesced into this very pass instead of expiring. */
        if (nav_mode && nav_arm_pending()) nav_gui_login = 1;
        fprintf(stderr, "NAC_RT_HOOK_eglSwapBuffers\n");
    }
    if (!getenv("NAC_RT_NO_INPUT") && !input_thread_started) {
        unsigned long tid;
        if (pthread_create(&tid, 0, input_thread, 0) == 0) input_thread_started = 1;
    }
    if (!ping_thread_started && getenv("NAC_RT_STREAM")
            && !getenv("NAC_RT_NO_INPUT")) {
        unsigned long tid;
        if (pthread_create(&tid, 0, ping_thread, 0) == 0) ping_thread_started = 1;
    }
    if (!x11_thread_started && env_flag("NAC_RT_X11_STREAM")) {
        unsigned long tid;
        if (pthread_create(&tid, 0, x11_stream_thread, 0) == 0) {
            x11_thread_started = 1;
            fprintf(stderr, "NAC_RT_X11_STREAM_STARTED\n");
        }
    }
    /* QSG_RENDER_LOOP=basic renders on the Qt GUI thread, so every swap is a
     * GUI-thread moment; deliver queued input with live window pointers here.
     * In interactive mode the socket thread delivers immediately instead,
     * because the HMI stops swapping once the menu is idle. */
    if (!interactive_mode) deliver_input_events(1);
    /* Deferred hit probe drain (GUI thread): a release latched by the socket
     * thread above is logged here, at the first swap after it. Interactive
     * mode never reaches the deliver_input_events(1) call above, so this is
     * the drain point for that path. */
    if (hit_probe_deferred.pending) {
        hit_probe_deferred.pending = 0;
        hit_probe_log(hit_probe_deferred.win, hit_probe_deferred.x,
                      hit_probe_deferred.y);
    }
    /* Native tile navigation runs on this GUI thread (it starts timers and
     * emits signals); before the frame so its 5 s stream window counts from
     * after the activation. */
    if (nav_mode) deliver_nav_requests();
    stream_frame(display, surface);
    if (++swap_count % 100 == 0) fprintf(stderr, "NAC_RT_SWAPS=%u\n", swap_count);
    unsigned swap_result = swap ? swap(display, surface) : 0;
    /* Real WHD status bars: after the factory carousel has rendered once, ask
     * the stock uifwk ScreenManager to show the REAL registered
     * STATUSBAR_LEFT/RIGHT screens (the same requestShow the stock
     * CStatusLineManager::showWHDStatusBar() issues). Done after the swap, on
     * the GUI thread; no pixels are invented by the bridge. */
    if (statbar_show_mode && !statbar_requested && hmi_carousel_window && swap_count >= 1) {
        statbar_requested = 1;
        hmi_show_real_statusbars();
    }
    /* NOTE: do not call grabWindow() from inside eglSwapBuffers. It re-enters
     * the Qt renderer on the shared minimalegl surface and crashed the stock
     * HMIInternalApplication (crash.HMIInternalAppl, 2026-11-26). The status
     * bar grab stays on the afterRendering path only. */
    return swap_result;
}

/* NOTE: do NOT interpose QOpenGLContext::swapBuffers here. The real symbol is a
 * member function (this, QSurface*); a one-arg hook misreads the QOpenGLContext*
 * as the QSurface* and crashes inside QSurface::supportsOpenGL when
 * QSGGuiThreadRenderLoop::renderWindow swaps a real scene (verified 2026-11-22:
 * SIGSEGV bt libHMIUtils -> QSurface::supportsOpenGL <- QOpenGLContext::swapBuffers
 * <- QSGGuiThreadRenderLoop::renderWindow). Input uses the focusWindow() fallback. */
