#ifndef NAC_GLES_PRESENT_H
#define NAC_GLES_PRESENT_H
#include <stddef.h>
struct wl_egl_window;
/* Called synchronously inside Mesa swap, after softpipe fills a released
 * wl_shm buffer and before attach. Zero leaves all destination bytes intact. */
int nac_wlegl_present(struct wl_egl_window *, void *surface, void *pixels,
                      int width, int height, int stride, unsigned format,
                      size_t capacity);
int ng_present_bgra(void *surface, void *pixels, unsigned width, unsigned height,
                    unsigned stride, size_t capacity);
struct wl_surface;
/* Same-thread lifecycle. Drop on resize, unmap or destruction, including
 * before thread exit. Call before_attach only for a released buffer. */
int nac_wlegl_track_pool(void *pool, int fd, int size);
void nac_wlegl_drop_pool(void *pool);
int nac_wlegl_track_buffer(void *pool, void *buffer, int offset, int width,
                           int height, int stride, unsigned format);
void nac_wlegl_drop_buffer(void *buffer);
int nac_wlegl_before_attach(struct wl_egl_window *, void *egl_surface,
                            struct wl_surface *dest, void *buffer);
/* Wayland 1.3 client ABI. Only the public interface name prefix is needed. */
struct wl_interface;
struct wl_proxy;
union wl_argument { int i, h; unsigned u; void *o; };
void nac_wlegl_request(const char *class_name, unsigned opcode,
                       union wl_argument *args, const char *result_class,
                       void *proxy, void *result, void *window, void *surface);
#endif
