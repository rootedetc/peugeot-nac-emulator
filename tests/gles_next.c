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
struct wl_interface { const char *name; };
struct wl_proxy { const struct wl_interface *iface; };
static const struct wl_interface shm_i = {"wl_shm"}, pool_i = {"wl_shm_pool"},
    buffer_i = {"wl_buffer"}, surface_i = {"wl_surface"}, other_i = {"other"};
static struct wl_proxy shm = {&shm_i}, pool_proxy = {&pool_i},
    buf = {&buffer_i}, dest = {&surface_i}, other = {&other_i};
int lookups, forwards, invalidate;
static struct wl_egl_window *native;
struct wl_egl_window *make_window(void) {
    return native = wl_egl_window_create((void *)&dest, 2, 2);
}
E eglCreateWindowSurface(E d, E config, E window, const int *attrs) {
    assert(window == native);
    return (E)9;
}
U eglDestroySurface(E d, E surface) {
    wl_egl_window_destroy(native);
    return 1;
}
const char *wl_proxy_get_class(struct wl_proxy *p) {
    ++lookups;
    return p->iface->name;
}
struct wl_proxy *wl_proxy_marshal_array_constructor(struct wl_proxy *p, U op,
    union wl_argument *args, const struct wl_interface *type) {
    ++forwards;
    if (type == &pool_i) return &pool_proxy;
    if (type == &buffer_i) return &buf;
    if (p == &dest && op == 1) {
        assert(args[0].o == &buf);
        memcpy(target, mapping + 16, sizeof target);
        presented = target[0] != 0xab;
    }
    return NULL;
}
__typeof__(&wl_proxy_marshal_array_constructor) marshal;
static U proxy_swap(void) {
    char path[] = "/tmp/nac-proxy-XXXXXX";
    int fd = mkstemp(path), size = sizeof target + 16;
    assert(fd >= 0 && !unlink(path) && !ftruncate(fd, size));
    mapping = mmap(NULL, size, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    assert(mapping != MAP_FAILED);
    memset(mapping, 0xab, size);
    union wl_argument create[] = {{.o=NULL},{.h=fd},{.i=size}};
    union wl_argument pixels[] = {{.o=NULL},{.i=16},{.i=2},{.i=2},{.i=12},{.u=0}};
    union wl_argument attach[] = {{.o=&buf},{.i=0},{.i=0}};
    assert(marshal(&shm, 0, create, &pool_i) == &pool_proxy);
    close(fd);
    assert(marshal(&pool_proxy, 0, pixels, &buffer_i) == &buf);
    marshal(&other, 1, NULL, NULL);
    marshal(&pool_proxy, 99, NULL, NULL);
    if (invalidate == 1) marshal(&pool_proxy, 2, &create[2], NULL);
    if (invalidate == 2) marshal(&pool_proxy, 1, NULL, NULL);
    if (invalidate == 3) marshal(&buf, 0, NULL, NULL);
    marshal(&dest, 1, attach, NULL);
    marshal(&buf, 0, NULL, NULL);
    marshal(&pool_proxy, 1, NULL, NULL);
    munmap(mapping, size);
    return 1;
}
U eglSwapBuffers(E d,E s) {
    ++swaps;
    if (marshal) return proxy_swap();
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

/* State queried by the optional final-draw replacement path. */
void glBindBuffer(U target, U id) { buffer = id; }
void glGetIntegerv(U key, int *out) {
    if (key == 0x8ca6) *out = 0;
    else {
        assert(key == 0xc23 || key == 0xc10);
        for (int i=0; i<4; ++i) out[i] = 1;
    }
}
unsigned char glIsEnabled(U key) { return 0; }
U eglQuerySurface(E display, E surface, int key, int *out) {
    *out = key == 0x3057 ? 1920 : 720;
    return 1;
}
void glGetFloatv(U key, float *out) {
    assert(key == 0xc22);
    memset(out, 0, 4*sizeof(float));
}
void glHint(U target, U mode) {}

void glEnable(U key) { assert(key==0xc11); }
void glDisable(U key) { assert(key==0xc11); }
void glScissor(int x,int y,int w,int h) {
    static int step;
    if (step==0) assert(x==0 && y==480 && w==1920 && h==240);
    if (step==1) assert(x==0 && y==0 && w==1920 && h==480);
    if (step==2) assert(x==1 && y==1 && w==1 && h==1);
    ++step;
}
U eglGetConfigs(E d,E *out,int size,int *count) {
    *count=!out || size>=2 ? 2 : size;
    for (int i=0; out && i<*count; ++i) out[i]=(E)(uintptr_t)(i+1);
    return 1;
}
U eglChooseConfig(E d,const int *attrs,E *out,int size,int *count) {
    return eglGetConfigs(d,out,size,count);
}
U eglGetConfigAttrib(E d,E cfg,int attr,int *bits) {
    *bits=cfg==(E)1 && attr==0x3024 ? 10 : 8;
    return 1;
}
