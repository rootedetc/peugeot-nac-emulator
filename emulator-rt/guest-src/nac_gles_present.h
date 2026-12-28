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
#endif
