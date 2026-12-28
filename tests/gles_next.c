/* Next-library fixture. Distinct guest names catch host handle leakage. */
#include <assert.h>
#include <fcntl.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <unistd.h>
#include <string.h>
typedef unsigned U;
typedef void *E;
static float triangle[] = {0,0,1,0,0,1};
U draws, swaps, clears, buffer;
E eglCreateContext(E d,E cfg,E share,const int *attrs) { return (E)42; }
U eglMakeCurrent(E d,E draw,E read,E ctx) { return 1; }
#include "../emulator-rt/guest-src/nac_gles_present.h"
extern struct wl_egl_window *wl_egl_window_create(void *, int, int);
extern void wl_egl_window_destroy(struct wl_egl_window *);
int width = 2, height = 2, stride = 12, format, presented, window_width = 2;
unsigned char target[4224];
int offset = 16, drop_pool, drop_buffer, short_file, read_only, tracked;
static unsigned char *mapping;
static void wl_surface_attach(E surface, E proxy, int x, int y) {
    assert(proxy == &buffer);
    memcpy(target, mapping + 16, sizeof target);
    for (int i = 0; i < 16; ++i) assert(mapping[i] == 0xab);
}
U eglSwapBuffers(E d,E s) {
    ++swaps;
    struct wl_egl_window *win = wl_egl_window_create(s, window_width, height);
    char pool[] = "/tmp/nac-shm-XXXXXX";
    int fd = mkstemp(pool), size = sizeof target + 16;
    assert(fd >= 0);
    int source_fd = read_only ? open(pool, O_RDONLY) : fd;
    assert(source_fd >= 0 && !unlink(pool));
    assert(!ftruncate(fd, size));
    mapping = mmap(NULL, size, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    assert(mapping != MAP_FAILED);
    memset(mapping, 0xab, size);
    tracked = nac_wlegl_track_pool(pool, source_fd, size + short_file);
    if (read_only) close(source_fd);
    close(fd);
    nac_wlegl_track_buffer(pool, &buffer, offset, width, height, stride, format);
    if (drop_pool) nac_wlegl_drop_pool(pool);
    if (drop_buffer) nac_wlegl_drop_buffer(&buffer);
    presented = nac_wlegl_before_attach(win, s, s, &buffer);
    wl_surface_attach(s, &buffer, 0, 0);
    nac_wlegl_drop_buffer(&buffer);
    nac_wlegl_drop_pool(pool);
    munmap(mapping, size);
    wl_egl_window_destroy(win);
    return 1;
}
void glClearColor(float r,float g,float b,float a) {}
void glClear(U mask) { ++clears; }
U glCreateShader(U type) { return type == 0x8b31 ? 71 : 72; }
void glCompileShader(U id) {}
static const char *source(U id) {
    return id == 71 ? "attribute vec2 position; void main(){gl_Position=vec4(position,0.,1.);}"
                    : "precision mediump float; void main(){gl_FragColor=vec4(0.,1.,0.,1.);}";
}
void glGetShaderiv(U id,U key,int *v) { *v = key == 0x8b81 ? 1 : strlen(source(id)) + 1; }
void glGetShaderSource(U id,int n,int *len,char *s) {
    *len = strlen(source(id));
    assert(n > *len);
    memcpy(s, source(id), *len + 1);
}
void glAttachShader(U p,U s) {}
void glLinkProgram(U p) {}
void glUseProgram(U p) { assert(p == 81); }
void glGetVertexAttribiv(U i,U key,int *v) {
    *v = key == 0x889f ? buffer : key == 0x8622 ? 1 : key == 0x8623 ? 2 :
         key == 0x8625 ? 0x1406 : 0;
}
void glGetVertexAttribPointerv(U i,U key,void **p) { *p = triangle; }
void glDrawArrays(U mode,int first,int count) { ++draws; }
