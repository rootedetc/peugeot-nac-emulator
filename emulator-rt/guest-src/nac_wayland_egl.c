/*
 * nac_wayland_egl.c — Minimal Mesa 13.0.6 ABI libwayland-egl client shim.
 *
 * Stock NAC Qt5 Wayland EGL plugins (libqwayland-egl.so and
 * wayland-graphics-integration-client/libwayland-egl.so) import the four
 * wl_egl_window_* entry points without a DT_NEEDED for libwayland-egl.so.1
 * (stock Vivante libEGL.so.1 exported them directly). Mesa 13.0.6's
 * libEGL.so.1.0.0 expects the caller to supply a Mesa-layout struct
 * wl_egl_window via libwayland-egl.so.1.
 *
 * This virtualization-boundary helper provides those four symbols with the
 * exact Mesa 13.0.6 struct wl_egl_window layout so unmodified stock Qt5
 * Wayland/EGL clients render via Mesa softpipe (swrast) over wl_shm into
 * unmodified Winston (wayland-viv-compositor) -> /dev/fb0.
 *
 * No firmware bytes touched. vehicle_tested=false, installable=false.
 */
#include <stddef.h>
extern void *calloc(size_t nmemb, size_t size);
extern void free(void *ptr);
#include <unistd.h>
extern void *dlsym(void *handle, const char *name)
    __attribute__((weak));
#ifdef __APPLE__
#include <dlfcn.h>
#endif
#ifndef RTLD_DEFAULT
#define RTLD_DEFAULT ((void *)0)
#endif

struct wl_surface;

/* Exact Mesa 13.0.6 src/egl/wayland/wayland-egl/wayland-egl-priv.h layout */
struct wl_egl_window {
    struct wl_surface *surface;
    int width;
    int height;
    int dx;
    int dy;
    int attached_width;
    int attached_height;
    void *private;
    void (*resize_callback)(struct wl_egl_window *, void *);
    void (*destroy_window_callback)(void *);
};

/* The server cannot see native window creation or a failed EGL bind.
 * attached_* is Mesa's bookkeeping, not evidence of a displayed frame. */
extern char *getenv(const char *);
extern int snprintf(char *, size_t, const char *, ...);

static void trace_window(const char *event, const struct wl_egl_window *win) {
    const char *enabled = getenv("NAC_WLEGL_TRACE");
    if (!enabled || enabled[0] != '1' || enabled[1]) return;
    char line[192];
    int n = snprintf(line, sizeof(line),
                     "NAC_WLEGL pid=%d event=%s window=%p size=%dx%d attached=%dx%d\n",
                     getpid(), event, (void *)win, win->width, win->height,
                     win->attached_width, win->attached_height);
    if (n > 0 && (size_t)n < sizeof(line)) (void)write(2, line, (size_t)n);
}

/* Backend resolution state: 0 = unresolved, 1 = Mesa (safe), -1 = the stock
 * Vivante libEGL is loaded (this shim must not build Mesa-layout windows).
 *
 * W93 lifecycle fix (2026-12-18): there is NO "resolution in progress" state
 * and NO wait for one. The previous form published 2 (resolving) with a CAS,
 * let one thread decide, and spun `while (state == 2)` in every other caller.
 * That spin is a permanent wedge in a forked child: this library is
 * LD_PRELOADed into the stock HMI clients, those clients fork (crash
 * reporters, wd_trigger, helper children), and a child only ever contains the
 * forking thread. A fork taken while the parent was between the CAS and the
 * final store leaves the child with state == 2 and no decider, so the child's
 * main thread spins forever inside wl_egl_window_create()/resize() -- it never
 * returns to the Qt event loop, the client never commits another buffer (the
 * Settings module stays on LOADING, its D-Bus object answers NoReply) and the
 * compositor is left painting only its background.
 *
 * The answer is a pure function of the loaded images, so every thread and
 * every forked child can simply compute it: wait-free, fork-safe, and no
 * cross-thread hand-off at all. A stale/foreign "resolving" value (2) left by
 * an older library instance is treated exactly like 0. */
static volatile int nac_wlegl_backend_state;
static volatile int nac_wlegl_backend_warned;

static void nac_wlegl_write(const char *text) {
    size_t n = 0;
    const char *p = text;
    while (*p++) {
        n++;
    }
    (void)write(2, text, n);
}

/* Idempotent, reentrant: dlsym() is thread-safe and the answer only depends on
 * which EGL/GAL images are loaded, so no caller ever has to wait for another. */
static int nac_wlegl_resolve_backend(void) {
    return dlsym &&
           dlsym(RTLD_DEFAULT, "fbGetDisplay") &&
           !dlsym(RTLD_DEFAULT, "eglGetPlatformDisplayEXT")
        ? -1 : 1;
}

static int nac_wlegl_backend_is_safe(void) {
    int state = nac_wlegl_backend_state;
    if (state == 1) {
        return 1;
    }
    if (state < 0) {
        return 0;
    }
    /* 0, or a stale in-progress 2 inherited across fork: resolve here. */
    state = nac_wlegl_resolve_backend();
    nac_wlegl_backend_state = state;
    if (state < 0 &&
        __sync_bool_compare_and_swap(&nac_wlegl_backend_warned, 0, 1)) {
        nac_wlegl_write(
            "NAC_WLEGL_BACKEND mismatched reason=vivante-libegl-loaded\n");
    }
    return state > 0;
}

#ifdef NAC_WLEGL_ARM32_LAYOUT
_Static_assert(sizeof(struct wl_egl_window) == 40,
               "Mesa 13.0.6 wl_egl_window ARM ABI must be 40 bytes");
_Static_assert(__builtin_offsetof(struct wl_egl_window, resize_callback) == 32,
               "resize_callback must remain at offset 32");
_Static_assert(__builtin_offsetof(struct wl_egl_window, destroy_window_callback) == 36,
               "destroy_window_callback must remain at offset 36");
#endif

static int tracking(void);
/* Validate opaque EGL native handles before reading Mesa window fields. */
static __thread struct wl_egl_window *windows[16];

struct wl_egl_window *wl_egl_window_create(struct wl_surface *surface,
                                           int width, int height) {
    struct wl_egl_window *win;
    if (!nac_wlegl_backend_is_safe()) {
        return 0;
    }
    win = (struct wl_egl_window *)calloc(1, sizeof(*win));
    if (!win) {
        return NULL;
    }
    win->surface = surface;
    win->width = width;
    win->height = height;
    if (tracking())
        for (int i = 0; i < 16; ++i)
            if (!windows[i]) { windows[i] = win; break; }
    trace_window("create", win);
    return win;
}

void wl_egl_window_destroy(struct wl_egl_window *egl_window) {
    if (!egl_window || !nac_wlegl_backend_is_safe()) {
        return;
    }
    trace_window("destroy", egl_window);
    if (egl_window->destroy_window_callback) {
        egl_window->destroy_window_callback(egl_window->private);
    }
    if (tracking())
        for (int i = 0; i < 16; ++i)
            if (windows[i] == egl_window) windows[i] = NULL;
    free(egl_window);
}

void wl_egl_window_resize(struct wl_egl_window *egl_window,
                          int width, int height, int dx, int dy) {
    if (!egl_window || !nac_wlegl_backend_is_safe()) {
        return;
    }
    egl_window->width = width;
    egl_window->height = height;
    egl_window->dx = dx;
    egl_window->dy = dy;
    trace_window("resize", egl_window);
    if (egl_window->resize_callback) {
        egl_window->resize_callback(egl_window, egl_window->private);
    }
}

void wl_egl_window_get_attached_size(struct wl_egl_window *egl_window,
                                     int *width, int *height) {
    if (!egl_window || !nac_wlegl_backend_is_safe()) {
        return;
    }
    if (width) {
        *width = egl_window->attached_width;
    }
    if (height) {
        *height = egl_window->attached_height;
    }
}

#include "nac_gles_present.h"

int nac_wlegl_present(struct wl_egl_window *win, void *surface, void *pixels,
                      int width, int height, int stride, unsigned format,
                      size_t capacity)
{
    const char *enabled = getenv("NAC_GLES_BRIDGE");
    if (!enabled || enabled[0] != '1' || enabled[1] || !dlsym ||
        !nac_wlegl_backend_is_safe() || !win || !win->surface ||
        width <= 0 || height <= 0 || stride <= 0 ||
        width != win->width || height != win->height ||
        format > 1) /* ARGB8888 or XRGB8888 on little-endian ARM */
        return 0;
    __typeof__(&ng_present_bgra) present = dlsym(RTLD_DEFAULT, "ng_present_bgra");
    return present && present(surface, pixels, width, height, stride, capacity);
}

#include <sys/mman.h>
#include <sys/stat.h>
#include <fcntl.h>
#ifdef NAC_WLEGL_ARM32_LAYOUT
/* eglibc 2.18 exports the ARM Linux stat ABI through __fxstat. */
extern int __fxstat(int, int, struct stat *);
#define fstat(fd, st) __fxstat(3, fd, st)
#endif

/* The presenter owns one tracker per rendering thread. Never infer buffer
 * ownership from fd numbers (Mesa can close and reuse them immediately). */
struct tracked_pool {
    void *proxy;
    unsigned char *map;
    size_t size;
    int fd;
};
struct tracked_buffer {
    void *proxy;
    struct tracked_pool *pool;
    int offset, width, height, stride;
    unsigned format;
};
static __thread struct tracked_pool pools[8];
static __thread struct tracked_buffer buffers[32];

static int tracking(void)
{
    const char *s = getenv("NAC_GLES_BRIDGE");
    return s && s[0] == '1' && !s[1];
}

static int backed(int fd, size_t size)
{
    struct stat st;
    return !fstat(fd, &st) && S_ISREG(st.st_mode) && st.st_size >= (long)size;
}

/* wl_shm_pool.destroy releases the proxy, not the buffers it created.
 * Keep the duplicated fd and mapping until the last buffer is destroyed. */
static void release_unused(struct tracked_pool *p)
{
    if (!p || p->proxy || !p->map) return;
    for (struct tracked_buffer *b=buffers; b<buffers+32; ++b)
        if (b->proxy && b->pool==p) return;
    munmap(p->map,p->size);
    close(p->fd);
    p->map=NULL;
}

void nac_wlegl_drop_pool(void *proxy)
{
    if (!proxy) return;
    for (struct tracked_pool *p = pools; p < pools + 8; ++p) {
        if (p->proxy != proxy) continue;
        for (struct tracked_buffer *b = buffers; b < buffers + 32; ++b)
            if (b->pool == p) b->proxy = NULL;
        p->proxy = NULL;
        release_unused(p);
    }
}

int nac_wlegl_track_pool(void *proxy, int fd, int size)
{
    nac_wlegl_drop_pool(proxy);
    if (!tracking() || !proxy || size <= 0 || size > 16777216 || !backed(fd, size))
        return 0;
    for (struct tracked_pool *p = pools; p < pools + 8; ++p) {
        if (p->map) continue;
        int copy = fcntl(fd, F_DUPFD_CLOEXEC, 0);
        if (copy < 0) return 0;
        void *map = mmap(NULL, size, PROT_READ | PROT_WRITE, MAP_SHARED, copy, 0);
        if (map == MAP_FAILED) {
            close(copy);
            return 0;
        }
        *p = (struct tracked_pool){proxy, map, size, copy};
        return 1;
    }
    return 0;
}

void nac_wlegl_drop_buffer(void *proxy)
{
    for (struct tracked_buffer *b = buffers; b < buffers + 32; ++b)
        if (proxy && b->proxy == proxy) {
            b->proxy = NULL;
            release_unused(b->pool);
            b->pool = NULL;
        }
}

int nac_wlegl_track_buffer(void *pool, void *proxy, int offset, int width,
                           int height, int stride, unsigned format)
{
    nac_wlegl_drop_buffer(proxy);
    if (!tracking() || !pool || !proxy || offset < 0 || offset % 4 ||
        width <= 0 || width > 4096 || height <= 0 || height > 4096 ||
        stride < width * 4 || stride % 4 || format > 1) return 0;
    for (struct tracked_pool *p = pools; p < pools + 8; ++p) {
        if (p->proxy != pool || (size_t)offset > p->size ||
            (unsigned long long)height * stride > p->size - offset) continue;
        for (struct tracked_buffer *b = buffers; b < buffers + 32; ++b) {
            if (b->proxy) continue;
            *b = (struct tracked_buffer){proxy, p, offset, width, height, stride, format};
            return 1;
        }
    }
    return 0;
}

int nac_wlegl_before_attach(struct wl_egl_window *win, void *surface,
                            struct wl_surface *dest, void *proxy)
{
    if (!tracking() || !win || win->surface != dest || !proxy) return 0;
    for (struct tracked_buffer *b = buffers; b < buffers + 32; ++b) {
        if (b->proxy != proxy) continue;
        struct tracked_pool *p = b->pool;
        if (!backed(p->fd, p->size)) return 0;
        return nac_wlegl_present(win, surface, p->map + b->offset, b->width,
            b->height, b->stride, b->format, p->size - b->offset);
    }
    return 0;
}

#include <string.h>

/* Constructors run after successful allocation. All other requests run
 * before forwarding, while the proxy and the released pixels are ours. */
void nac_wlegl_request(const char *name, unsigned op, union wl_argument *a,
                       const char *type, void *proxy, void *result,
                       void *window, void *surface)
{
    if (!tracking() || !name || !proxy) return;
    if (type) {
        if (op || !a || !result) return;
        /* Both signatures begin with a new_id slot (nhi / niiiiu). */
        if (!strcmp(name, "wl_shm") && !strcmp(type, "wl_shm_pool"))
            nac_wlegl_track_pool(result, a[1].h, a[2].i);
        else if (!strcmp(name, "wl_shm_pool") && !strcmp(type, "wl_buffer"))
            nac_wlegl_track_buffer(proxy, result, a[1].i, a[2].i,
                                   a[3].i, a[4].i, a[5].u);
    } else if (!strcmp(name, "wl_shm_pool") && op == 1) {
        for (struct tracked_pool *p=pools; p<pools+8; ++p)
            if (p->proxy==proxy) {
                p->proxy=NULL;
                release_unused(p);
            }
    } else if (!strcmp(name, "wl_shm_pool") && op == 2) {
        nac_wlegl_drop_pool(proxy); /* resizing invalidates mapping */
    } else if (!strcmp(name, "wl_buffer") && op == 0) {
        nac_wlegl_drop_buffer(proxy);
    } else if (!strcmp(name, "wl_surface") && op == 1 && a && window && surface) {
        for (int i = 0; i < 16; ++i)
            if (windows[i] == window) {
                nac_wlegl_before_attach(window, surface, proxy, a[0].o);
                break;
            }
    }
}
