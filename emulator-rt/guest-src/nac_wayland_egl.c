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
extern long write(int fd, const void *buf, size_t count);
extern void *dlsym(void *handle, const char *name)
    __attribute__((weak));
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

static volatile int nac_wlegl_backend_state;

static void nac_wlegl_write(const char *text) {
    size_t n = 0;
    const char *p = text;
    while (*p++) {
        n++;
    }
    (void)write(2, text, n);
}

static int nac_wlegl_backend_is_safe(void) {
    int state = nac_wlegl_backend_state;
    if (state == 0) {
        if (__sync_bool_compare_and_swap(&nac_wlegl_backend_state, 0, 2)) {
            state = dlsym &&
                    dlsym(RTLD_DEFAULT, "fbGetDisplay") &&
                    !dlsym(RTLD_DEFAULT, "eglGetPlatformDisplayEXT")
                ? -1 : 1;
            nac_wlegl_backend_state = state;
            if (state < 0) {
                nac_wlegl_write(
                    "NAC_WLEGL_BACKEND mismatched reason=vivante-libegl-loaded\n");
            }
        } else {
            state = nac_wlegl_backend_state;
        }
    }
    while (state == 2) {
        state = nac_wlegl_backend_state;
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
    return win;
}

void wl_egl_window_destroy(struct wl_egl_window *egl_window) {
    if (!egl_window || !nac_wlegl_backend_is_safe()) {
        return;
    }
    if (egl_window->destroy_window_callback) {
        egl_window->destroy_window_callback(egl_window->private);
    }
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
