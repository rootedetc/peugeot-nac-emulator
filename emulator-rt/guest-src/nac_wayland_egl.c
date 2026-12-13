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

struct wl_egl_window *wl_egl_window_create(struct wl_surface *surface,
                                           int width, int height) {
    struct wl_egl_window *win;
    if (width <= 0 || height <= 0) {
        return NULL;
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
    if (!egl_window) {
        return;
    }
    if (egl_window->destroy_window_callback) {
        egl_window->destroy_window_callback(egl_window->private);
    }
    free(egl_window);
}

void wl_egl_window_resize(struct wl_egl_window *egl_window,
                          int width, int height, int dx, int dy) {
    if (!egl_window || width <= 0 || height <= 0) {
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
    if (!egl_window) {
        return;
    }
    if (width) {
        *width = egl_window->attached_width;
    }
    if (height) {
        *height = egl_window->attached_height;
    }
}
