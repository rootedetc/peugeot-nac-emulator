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
#ifndef RTLD_NEXT
#define RTLD_NEXT ((void *)-1)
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

static int nac_wlegl_mesa_backend = 1;

static void nac_wlegl_write(const char *text) {
    size_t n = 0;
    const char *p = text;
    while (*p++) {
        n++;
    }
    (void)write(2, text, n);
}

static int nac_wlegl_text_has_mesa(const char *text) {
    if (!text) {
        return 0;
    }
    while (*text) {
        if ((*text == 'M' || *text == 'm') &&
            (text[1] == 'e' || text[1] == 'E') &&
            (text[2] == 's' || text[2] == 'S') &&
            (text[3] == 'a' || text[3] == 'A')) {
            return 1;
        }
        text++;
    }
    return 0;
}

__attribute__((constructor))
static void nac_wlegl_check_backend(void) {
#ifndef NAC_WLEGL_HOST_SMOKE
    const char *(*egl_query_string)(void *dpy, int name);
    const char *vendor = 0;
    const char *version = 0;

    egl_query_string = (const char *(*)(void *, int))
        dlsym(RTLD_NEXT, "eglQueryString");
    if (!egl_query_string) {
        nac_wlegl_mesa_backend = 0;
        nac_wlegl_write("NAC_WLEGL_BACKEND mismatched reason=eglQueryString-unresolved\n");
        return;
    }
    vendor = egl_query_string((void *)0, 0x3053);
    version = egl_query_string((void *)0, 0x3054);
    if (!nac_wlegl_text_has_mesa(vendor) &&
        !nac_wlegl_text_has_mesa(version)) {
        nac_wlegl_mesa_backend = 0;
        nac_wlegl_write("NAC_WLEGL_BACKEND mismatched reason=non-mesa-libegl vendor/version\n");
    } else {
        nac_wlegl_write("NAC_WLEGL_BACKEND mesa=1\n");
    }
#endif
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
    if (!nac_wlegl_mesa_backend) {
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
    if (!egl_window || !nac_wlegl_mesa_backend) {
        return;
    }
    if (egl_window->destroy_window_callback) {
        egl_window->destroy_window_callback(egl_window->private);
    }
    free(egl_window);
}

void wl_egl_window_resize(struct wl_egl_window *egl_window,
                          int width, int height, int dx, int dy) {
    if (!egl_window || !nac_wlegl_mesa_backend) {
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
    if (!egl_window || !nac_wlegl_mesa_backend) {
        return;
    }
    if (width) {
        *width = egl_window->attached_width;
    }
    if (height) {
        *height = egl_window->attached_height;
    }
}
