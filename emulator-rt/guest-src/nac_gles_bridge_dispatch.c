/* Diagnostic mirror. Mesa owns every guest handle, error and swap.
 * One ES2 context, one surface, one shader pair per attached thread. */
#define _GNU_SOURCE
#include "nac_gles_bridge_client.h"
#include "nac_gles_present.h"
#include <dlfcn.h>
#include <stdlib.h>
#include <errno.h>
#include <netinet/in.h>
#include <poll.h>
#include <unistd.h>
#include <fcntl.h>
#include <pthread.h>
#include <string.h>

typedef unsigned U;
typedef void *E;
static _Thread_local struct {
    struct ng_client client;
    E context, surface, swapping;
    U host, current, rgba[4];
    U shader[2], compiled[2], attached[2], program, linked;
} state;

/* Only launcher-created sockets belong to the mirror. */
static pthread_key_t stream_key;
static pthread_once_t stream_once = PTHREAD_ONCE_INIT;
static int key_ready;
static void close_stream(void *token) { close((int)(intptr_t)token - 1); }
static void make_key(void) { key_ready = !pthread_key_create(&stream_key, close_stream); }
static void retire(void)
{
    state.client.caps = 0;
    pthread_once(&stream_once, make_key);
    void *token = key_ready ? pthread_getspecific(stream_key) : NULL;
    if (token && !pthread_setspecific(stream_key, NULL)) close_stream(token);
}

/* The caller retains the stream and must detach before closing it. */
int ng_attach(int fd)
{
    retire();
    memset(&state, 0, sizeof state);
    return ng_start(&state.client, fd, NG_CORE | NG_RENDER);
}

static int bridge_enabled(void);

static void connect_mirror(void)
{
    const char *port = getenv("NAC_GLES_PORT");
    if (!bridge_enabled() || !port || strcmp(port, "49562")) return;
    struct sockaddr_in addr = {.sin_family = AF_INET, .sin_port = htons(49562),
                               .sin_addr.s_addr = htonl(0x0a000202)}; /* slirp */
    int fd = socket(AF_INET, SOCK_STREAM, 0);
    if (fd < 0) return;
    if (fcntl(fd, F_SETFD, FD_CLOEXEC) || fcntl(fd, F_SETFL, O_NONBLOCK)) goto fail;
    if (connect(fd, (struct sockaddr *)&addr, sizeof addr)) {
        struct pollfd p = {fd, POLLOUT, 0};
        int error = 0;
        socklen_t len = sizeof error;
        if (errno != EINPROGRESS || poll(&p, 1, 300) != 1 ||
            getsockopt(fd, SOL_SOCKET, SO_ERROR, &error, &len) || error) goto fail;
    }
    if (ng_attach(fd) && key_ready &&
        !pthread_setspecific(stream_key, (void *)(intptr_t)(fd + 1))) return;
    retire();
fail:
    close(fd);
}
static int active(void) { return state.client.caps && state.current; }

#define NEXT(fn) ((__typeof__(&fn))dlsym(RTLD_NEXT, #fn))
#define FORWARD(fn, ...) do { \
    __typeof__(&fn) next = NEXT(fn); \
    if (!next) { retire(); return; } \
    next(__VA_ARGS__); \
    if (!active()) return; \
} while (0)

E eglCreateContext(E display, E config, E share, const int *attrs)
{
    __typeof__(&eglCreateContext) next = NEXT(eglCreateContext);
    E ctx = next ? next(display, config, share, attrs) : NULL;
    if (ctx && !state.client.caps && !state.context && !share && attrs &&
        attrs[0] == 0x3098 && attrs[1] == 2 && attrs[2] == 0x3038)
        connect_mirror();
    if (!ctx || !state.client.caps) return ctx;
    if (state.context || share || !attrs || attrs[0] != 0x3098 ||
        attrs[1] != 2 || attrs[2] != 0x3038) {
        retire();
    } else if (ng_call(&state.client, NG_CREATE_CONTEXT, (U[]){2,0}, 2,
                       NULL, 0, &state.host)) state.context = ctx;
    else retire();
    return ctx;
}

U eglMakeCurrent(E display, E draw, E read, E ctx)
{
    __typeof__(&eglMakeCurrent) next = NEXT(eglMakeCurrent);
    U ok = next && next(display, draw, read, ctx);
    if (!ok || !state.client.caps) return ok;
    if (ctx && (ctx != state.context || !draw || draw != read ||
                (state.surface && draw != state.surface))) {
        retire();
        return ok;
    }
    if (ctx) state.surface = draw;
    state.current = !!ctx;
    U args[] = {ctx ? state.host : 0, !!ctx, !!ctx};
    if (!ng_call(&state.client, NG_MAKE_CURRENT, args, 3, NULL, 0, NULL)) retire();
    return ok;
}

U eglDestroyContext(E display, E ctx)
{
    __typeof__(&eglDestroyContext) next = NEXT(eglDestroyContext);
    U ok = next && next(display, ctx);
    if (ok && ctx == state.context) retire();
    return ok;
}

int ng_present_bgra(E surface, void *pixels, U width, U height, U stride,
                    size_t capacity)
{
    if (!active() || !surface || surface != state.swapping) return 0;
    state.swapping = NULL; /* consume this swap exactly once */
    const char *enabled = getenv("NAC_GLES_BRIDGE");
    if (!enabled || strcmp(enabled, "1") || !pixels || !width || !height ||
        width > NG_MAX_DIM || height > NG_MAX_DIM || stride < width*4 ||
        stride % 4 || (uint64_t)stride*height > capacity ||
        width*4*height > NG_MAX_PAYLOAD - NG_FRAME_PREFIX) return 0;

    /* A short receive can modify its destination before reporting EOF. */
    U row = width*4, bytes = row*height;
    unsigned char *frame = malloc(bytes);
    if (!frame) return 0;
    int ok = ng_swap_bgra(&state.client, 1, width, height, row, frame, bytes);
    if (ok)
        for (U y = 0; y < height; ++y)
            memcpy((unsigned char *)pixels + (size_t)y*stride, frame + y*row, row);
    if (!ok) retire();
    free(frame);
    return ok;
}

U eglSwapBuffers(E display, E surface)
{
    __typeof__(&eglSwapBuffers) next = NEXT(eglSwapBuffers);
    state.swapping = active() && surface == state.surface ? surface : NULL;
    U ok = next && next(display, surface);
    E uncaptured = state.swapping;
    state.swapping = NULL;
    const char *enabled = getenv("NAC_GLES_BRIDGE");
    if (ok && uncaptured && enabled && !strcmp(enabled, "1") &&
        !ng_call(&state.client, NG_SWAP, (U[]){1}, 1, NULL, 0, NULL)) retire();
    return ok;
}

void glClearColor(float r, float g, float b, float a)
{
    FORWARD(glClearColor, r,g,b,a);
    float v[] = {r,g,b,a};
    for (int i = 0; i < 4; ++i)
        state.rgba[i] = !(v[i] > 0) ? 0 : v[i] >= 1 ? 255 : (U)(v[i]*255 + .5f);
}

void glClear(U mask)
{
    FORWARD(glClear, mask);
    if (mask != 0x4000) { retire(); return; }
    if (!ng_call(&state.client, NG_CLEAR_RGBA8, state.rgba, 4, NULL, 0, NULL)) retire();
}

U glCreateShader(U type)
{
    __typeof__(&glCreateShader) next = NEXT(glCreateShader);
    U id = next ? next(type) : 0;
    if (active() && id) {
        int i = type == 0x8b30;
        if ((!i && type != 0x8b31) || state.shader[i]) retire();
        else state.shader[i] = id;
    }
    return id;
}

/* Query Mesa's copy, including concatenated strings and explicit lengths. */
void glCompileShader(U id)
{
    FORWARD(glCompileShader, id);
    int i = id == state.shader[1], n = 0, written = 0;
    void (*query)(U,U,int *) = dlsym(RTLD_NEXT, "glGetShaderiv");
    void (*source)(U,int,int *,char *) = dlsym(RTLD_NEXT, "glGetShaderSource");
    if (!id || id != state.shader[i] || !query || !source) { retire(); return; }
    query(id, 0x8b81, &n);
    if (!n) { retire(); return; }
    query(id, 0x8b88, &n);
    char *buf = n > 1 && (U)n <= NG_MAX_PAYLOAD ? malloc(n) : NULL;
    if (!buf) { retire(); return; }
    source(id, n, &written, buf);
    if (written <= 0 || written >= n) retire();
    else if (!ng_compile_shader(&state.client, i ? 0x8b30 : 0x8b31, buf, written,
                           &state.compiled[i])) retire();
    free(buf);
}

void glAttachShader(U program, U shader)
{
    FORWARD(glAttachShader, program, shader);
    int i = shader == state.shader[1];
    if (!shader || shader != state.shader[i] || !program ||
        (state.program && state.program != program)) { retire(); return; }
    state.program = program;
    state.attached[i] = shader;
}

void glLinkProgram(U program)
{
    FORWARD(glLinkProgram, program);
    if (program != state.program || !state.attached[0] || !state.attached[1] ||
        !state.compiled[0] || !state.compiled[1]) { retire(); return; }
    if (!ng_link_program(&state.client, state.compiled[0], state.compiled[1], &state.linked)) retire();
}

void glUseProgram(U program)
{
    FORWARD(glUseProgram, program);
    if (!state.linked || program != state.program) { retire(); return; }
    if (!ng_use_program(&state.client, state.linked)) retire();
}

/* Read live client arrays at draw time. Never dereference a VBO offset. */
void glDrawArrays(U mode, int first, int count)
{
    FORWARD(glDrawArrays, mode, first, count);
    void (*query)(U,U,int *) = dlsym(RTLD_NEXT, "glGetVertexAttribiv");
    void (*pointer)(U,U,void **) = dlsym(RTLD_NEXT, "glGetVertexAttribPointerv");
    void *xy = NULL;
    if (!query || !pointer || mode != 4 || first < 0 || count <= 0 ||
        (U)first + (U)count > NG_MAX_PAYLOAD / 8) { retire(); return; }
    const U keys[] = {0x889f, 0x8622, 0x8623, 0x8625, 0x8624};
    const int expected[] = {0, 1, 2, 0x1406, 0};
    for (int i = 0; i < 5; ++i) {
        int value = -1;
        query(0, keys[i], &value);
        if (value != expected[i] && !(i == 4 && value == 8)) { retire(); return; }
    }
    pointer(0, 0x8645, &xy);
    if (!xy) { retire(); return; }
    if (!ng_position2f(&state.client, (const float *)xy + 2*first, count) ||
        !ng_draw_triangles(&state.client, 0, count)) retire();
}

/* EGLSurface is opaque and distinct from both Wayland handles. */
static _Thread_local E native_window, window_surface;

static int bridge_enabled(void)
{
    const char *s = getenv("NAC_GLES_BRIDGE");
    return s && !strcmp(s, "1");
}

E eglCreateWindowSurface(E display, E config, E window, const int *attrs)
{
    __typeof__(&eglCreateWindowSurface) next = NEXT(eglCreateWindowSurface);
    E surface = next ? next(display, config, window, attrs) : NULL;
    if (surface && bridge_enabled()) {
        native_window = window;
        window_surface = surface;
    }
    return surface;
}

U eglDestroySurface(E display, E surface)
{
    __typeof__(&eglDestroySurface) next = NEXT(eglDestroySurface);
    U ok = next && next(display, surface);
    if (ok && surface == window_surface) native_window = window_surface = NULL;
    return ok;
}

/* The supplied libwayland-client.so.0.3.0 routes marshal, marshal_constructor
 * and marshal_array through this PLT entry. Leave all va_list decoding there.
 * Keep this interposer out of the default Wayland shim. */
struct wl_proxy *wl_proxy_marshal_array_constructor(struct wl_proxy *proxy,
    U op, union wl_argument *args, const struct wl_interface *interface)
{
    __typeof__(&wl_proxy_marshal_array_constructor) next =
        NEXT(wl_proxy_marshal_array_constructor);
    if (!next) return NULL;
    if (!bridge_enabled() || !proxy || op > 2)
        return next(proxy, op, args, interface);

    const char *(*get_class)(struct wl_proxy *) = dlsym(RTLD_NEXT, "wl_proxy_get_class");
    __typeof__(&nac_wlegl_request) request = dlsym(RTLD_DEFAULT, "nac_wlegl_request");
    if (!get_class || !request) return next(proxy, op, args, interface);
    const char *name = get_class(proxy);
    if (!interface)
        request(name, op, args, NULL, proxy, NULL,
                state.swapping == window_surface ? native_window : NULL, state.swapping);
    struct wl_proxy *result = next(proxy, op, args, interface);
    if (interface && result && !op) {
        const char *type;
        memcpy(&type, interface, sizeof type);
        if (type) request(name, op, args, type, proxy, result, NULL, NULL);
    }
    return result;
}
