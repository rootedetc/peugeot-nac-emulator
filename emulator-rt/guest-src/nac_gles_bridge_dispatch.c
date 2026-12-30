/* Diagnostic mirror. Mesa owns every guest handle, error and swap.
 * One ES2 context and one surface per attached thread. Legacy streams
 * retain the original one-program protocol. */
#define _GNU_SOURCE
#include "nac_gles_bridge_client.h"
#include "nac_gles_present.h"
#include <dlfcn.h>
#include <stdlib.h>
#include <stdio.h>
#include <errno.h>
#include <time.h>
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
    U batched, host, current, rgba[4];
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
    const char *mode = getenv("NAC_GLES_BATCH");
    state.batched = mode && !strcmp(mode, "1");
    return ng_start(&state.client, fd, NG_CORE | NG_RENDER);
}

static int bridge_enabled(void);
static void trace(const char *event);

static uint64_t now_ms(void)
{
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return (uint64_t)t.tv_sec * 1000 + t.tv_nsec / 1000000;
}

static void net_state(void)
{
    const char *paths[] = {"/sys/class/net/eth0/operstate", "/proc/net/route", "/proc/net/dev"};
    for (U i=0; i<3; ++i) {
        FILE *f = fopen(paths[i], "r");
        if (!f) { trace(paths[i]); continue; }
        char line[256], msg[320];
        while (fgets(line,sizeof line,f)) {
            if (i==2 && !strstr(line,"eth0")) continue;
            line[strcspn(line,"\n")] = 0;
            snprintf(msg,sizeof msg,"%s %s",paths[i],line);
            trace(msg);
        }
        fclose(f);
    }
}

static void connect_mirror(void)
{
    const char *port = getenv("NAC_GLES_PORT");
    if (!bridge_enabled() || !port || strcmp(port, "49562")) return;
    struct sockaddr_in addr = {.sin_family = AF_INET, .sin_port = htons(49562),
                               .sin_addr.s_addr = htonl(0x0a000202)}; /* slirp */
    for (int attempt=1; attempt<=3; ++attempt) {
        if (attempt>1) usleep(100000 * (attempt-1));
        uint64_t start = now_ms();
        int fd = socket(AF_INET, SOCK_STREAM, 0);
        struct pollfd p = {fd, POLLOUT, 0};
        int rc=-2, so=-1, err=0;
        socklen_t len = sizeof so;
        if (fd<0 || fcntl(fd,F_SETFD,FD_CLOEXEC) || fcntl(fd,F_SETFL,O_NONBLOCK))
            err=errno;
        else if (connect(fd,(struct sockaddr *)&addr,sizeof addr)) {
            if (errno != EINPROGRESS) err=errno;
            else {
                rc=poll(&p,1,2500);
                if (rc<0) err=errno;
                if (getsockopt(fd,SOL_SOCKET,SO_ERROR,&so,&len)) err=errno;
                else if (!err) err=so ? so : !rc ? ETIMEDOUT :
                    (p.revents & POLLOUT) ? 0 : ECONNABORTED;
            }
        }
        char reason[180];
        snprintf(reason,sizeof reason,"%s attempt=%d errno=%d poll=%d revents=%#x SO_ERROR=%d elapsed_ms=%ld",
                 err ? "connect-failed" : "connected",attempt,err,rc,p.revents,so,(long)(now_ms()-start));
        trace(reason);
        if (!err) {
            if (ng_attach(fd) && key_ready &&
                !pthread_setspecific(stream_key,(void *)(intptr_t)(fd+1))) {
                state.batched=1;
                trace("handshake");
                return;
            }
            trace("attach-failed");
            retire();
        }
        if (fd>=0) close(fd);
        if (attempt==1) net_state();
    }
}
static int active(void) { return state.client.caps && state.current; }

#define NEXT(fn) ((__typeof__(&fn))dlsym(RTLD_NEXT, #fn))
#define FORWARD(fn, ...) do { \
    __typeof__(&fn) next = NEXT(fn); \
    if (!next) { retire(); return; } \
    replay_draw(); count_call(__func__); next(__VA_ARGS__); \
    if (!active()) return; \
} while (0)

static _Thread_local U unpack=4, vbo, ibo;
static _Thread_local struct {
    unsigned char *data, *prefetched;
    U size, capacity, calls, gaps, draws, frames, presented;
    U elements, uploads, uniforms, pointers, clears, skipped, fallbacks;
} batch;

static void trace(const char *event)
{
    if (!bridge_enabled()) return;
    int fd = open("/dev/console", O_WRONLY|O_NONBLOCK|O_CLOEXEC);
    dprintf(fd < 0 ? 2 : fd, "NGLS pid=%d %s frames=%u calls=%u draws=%u unsupported=%u active=%d presented=%u elements=%u uploads=%u uniforms=%u pointers=%u clears=%u skipped=%u fallbacks=%u\n",
            getpid(), event, batch.frames, batch.calls, batch.draws, batch.gaps,
            !!active(), batch.presented, batch.elements, batch.uploads,
            batch.uniforms, batch.pointers, batch.clears, batch.skipped, batch.fallbacks);
    if (fd >= 0) close(fd);
}

static int trace_calls(void);
static void count_call(const char *name)
{
    ++batch.calls;
    if (!strncmp(name, "glDraw", 6)) ++batch.draws;
    if (!strcmp(name, "glDrawElements")) ++batch.elements;
    if (!strncmp(name, "glTex", 5) && strstr(name,"Image")) ++batch.uploads;
    if (!strncmp(name, "glUniform", 9)) ++batch.uniforms;
    if (!strcmp(name, "glVertexAttribPointer")) ++batch.pointers;
    if (!strcmp(name, "glClear")) ++batch.clears;
    if (trace_calls() || batch.calls == 1 || !(batch.calls & (batch.calls-1))) trace(name);
}

static void unsupported(const char *name)
{
    ++batch.gaps;
    char event[96];
    snprintf(event,sizeof event,"unsupported-op=%s",name);
    trace(event);
    retire();
}

static U bits(float f) { U v; memcpy(&v,&f,4); return v; }

static uint64_t texture_bytes(int w, int h, U fmt, U type)
{
    U n = fmt == 0x1908 || fmt == 0x80e1 ? 4 : fmt == 0x1907 ? 3 :
          fmt == 0x190a ? 2 : fmt == 0x1906 || fmt == 0x1909 ? 1 : 0;
    if (type == 0x8363 || type == 0x8033 || type == 0x8034) n = 2;
    else if (type != 0x1401) n = 0;
    if (!n || (U)w > NG_MAX_DIM || (U)h > NG_MAX_DIM ||
        !unpack || unpack > 8 || (unpack & (unpack-1))) return UINT64_MAX;
    U row = w*n;
    return h ? ((row+unpack-1)&~(unpack-1))*(h-1)+row : 0;
}

static void drain(void)
{
    if (batch.size && active() &&
        !ng_call(&state.client, NG_BATCH, NULL, 0, batch.data, batch.size, NULL))
        unsupported("batch rejected");
    batch.size = 0;
}

static void record(U cmd, const U *args, U count, const void *data, uint64_t bytes)
{
    U header[] = {cmd, (U)bytes};
    U prefix = 8+count*4;
    if (bytes > NG_MAX_PAYLOAD-prefix || (bytes && !data)) {
        unsupported("payload"); return;
    }
    U n = prefix+(U)bytes;
    if (batch.size > NG_MAX_PAYLOAD-n) drain();
    if (!active()) return;
    if (batch.size+n > batch.capacity) {
        U cap = batch.size+n+4096;
        void *p = realloc(batch.data, cap);
        if (!p) { unsupported("allocation"); return; }
        batch.data=p;
        batch.capacity=cap;
    }
    unsigned char *dst=batch.data+batch.size;
    memcpy(dst,header,8);
    memcpy(dst+8,args,count*4);
    if (bytes) memcpy(dst+prefix,data,bytes);
    batch.size+=n;
}

static void replay_draw(void);
#include "ng_commands.h"
static int trace_calls(void) { return NG_TRACE_CALLS; }

/* A Wayland attach may be rejected after Mesa has already swapped. Keep a
 * valid Mesa buffer even then. Defer only the last buffer-backed color draw,
 * replaying it before any state change or read. Solid bands can replace
 * that draw with bounded Mesa clears, without a second shader pass. */
static _Thread_local struct {
    U mode, type;
    int first, count;
    const void *offset;
    void (*arrays)(U,int,int);
    void (*elements)(U,int,U,const void *);
} pending;

static void replay_draw(void)
{
    if (pending.elements || pending.arrays) ++batch.fallbacks;
    if (pending.elements)
        pending.elements(pending.mode,pending.count,pending.type,pending.offset);
    if (pending.arrays)
        pending.arrays(pending.mode,pending.first,pending.count);
    pending.elements = NULL;
    pending.arrays = NULL;
}

static int eligible(void)
{
    if (!active() || !state.batched || batch.gaps || !vbo) return 0;
    const char *opt = getenv("NAC_GLES_SKIP_SOFTPIPE");
    if (!(opt ? !strcmp(opt,"1") : NG_SKIP_DEFAULT)) return 0;
    void (*query)(U,int *) = dlsym(RTLD_NEXT,"glGetIntegerv");
    unsigned char (*enabled)(U) = dlsym(RTLD_NEXT,"glIsEnabled");
    if (!query || !enabled || enabled(0xb71) || enabled(0xb90) || enabled(0xc11)) return 0;
    int fbo = -1, mask[4] = {0};
    query(0x8ca6,&fbo);
    query(0xc23,mask);
    return !fbo && mask[0] && mask[1] && mask[2] && mask[3];
}

static int replace_draw(E display, E surface)
{
    if (!pending.arrays && !pending.elements) return 0;
    if (!active() || surface != state.surface) return 0;
    U (*query)(E,E,int,int *) = dlsym(RTLD_NEXT,"eglQuerySurface");
    void (*get)(U,float *) = dlsym(RTLD_NEXT,"glGetFloatv");
    void (*color)(float,float,float,float) = dlsym(RTLD_NEXT,"glClearColor");
    void (*clear)(U) = dlsym(RTLD_NEXT,"glClear");
    int w=0,h=0;
    if (!query || !get || !color || !clear ||
        !query(display,surface,0x3057,&w) || !query(display,surface,0x3056,&h) ||
        w != 1920 || h != 720) return 0;
    U *frame = malloc(w*h*4);
    if (!frame) return 0;
    int ok = ng_swap_bgra(&state.client,1,w,h,w*4,frame,w*h*4);
    if (!ok) {
        free(frame);
        unsupported("prefetch");
        return 0;
    }
    /* Validate the entire frame before changing Mesa. Coalesce identical
     * scanlines into a bounded number of solid horizontal rectangles. */
    int starts[33]={0}, bands=1;
    for (int y=0; ok && y<h; ++y) {
        U *row=frame+y*w;
        if (y && row[0]!=row[-w]) {
            if (bands==32) { ok=0; break; }
            starts[bands++]=y;
        }
        for (int x=1; x<w; ++x)
            if (row[x]!=row[0]) { ok=0; break; }
    }
    starts[bands]=h;
    void (*scissor)(int,int,int,int)=dlsym(RTLD_NEXT,"glScissor");
    void (*enable)(U)=dlsym(RTLD_NEXT,"glEnable");
    void (*disable)(U)=dlsym(RTLD_NEXT,"glDisable");
    void (*query_box)(U,int *)=dlsym(RTLD_NEXT,"glGetIntegerv");
    if (bands>1 && (!scissor || !enable || !disable || !query_box)) ok=0;
    if (ok) {
        float old[4];
        int box[4];
        get(0xc22,old);
        if (bands>1) {
            query_box(0xc10,box);
            enable(0xc11);
        }
        for (int i=0; i<bands; ++i) {
            unsigned char *p=(unsigned char *)(frame+starts[i]*w);
            if (bands>1) scissor(0,h-starts[i+1],w,starts[i+1]-starts[i]);
            color(p[2]/255.f,p[1]/255.f,p[0]/255.f,p[3]/255.f);
            clear(0x4000);
        }
        if (bands>1) {
            scissor(box[0],box[1],box[2],box[3]);
            disable(0xc11);
        }
        color(old[0],old[1],old[2],old[3]);
        pending.elements = NULL;
        pending.arrays = NULL;
        ++batch.skipped;
    }
    if (ok) free(frame);
    else batch.prefetched = (unsigned char *)frame;
    return ok;
}

int glGetUniformLocation(U program, const char *name)
{
    __typeof__(&glGetUniformLocation) next = NEXT(glGetUniformLocation);
    int location = next ? next(program,name) : -1;
    count_call(__func__);
    if (active() && location >= 0)
        record(CMD_GetUniformLocation,(U[]){program,(U)location,0},3,name,strlen(name)+1);
    return location;
}

int glGetAttribLocation(U program, const char *name)
{
    __typeof__(&glGetAttribLocation) next = NEXT(glGetAttribLocation);
    int location = next ? next(program,name) : -1;
    count_call(__func__);
    if (active() && location >= 0)
        record(CMD_GetAttribLocation,(U[]){program,(U)location,0},3,name,strlen(name)+1);
    return location;
}

void glReadPixels(int x,int y,int w,int h,U format,U type,void *pixels)
{
    drain();
    FORWARD(glReadPixels,x,y,w,h,format,type,pixels);
}

E eglCreateContext(E display, E config, E share, const int *attrs)
{
    __typeof__(&eglCreateContext) next = NEXT(eglCreateContext);
    E ctx = next ? next(display, config, share, attrs) : NULL;
    if (!ctx) return ctx;
    int major=1;
    if (attrs)
        for (const int *p=attrs; *p!=0x3038; p+=2)
            if (p[0]==0x3098) major=p[1];
    if (!batch.calls) trace(share ? "shared" : major == 2 ? "ES2" : "non-ES2");
    if (!state.client.caps && !state.context && !share && major == 2)
        connect_mirror();
    if (!state.client.caps) return ctx;
    if (state.context || share || major != 2) {
        unsupported("context");
    } else if (ng_call(&state.client, NG_CREATE_CONTEXT, (U[]){2,0}, 2,
                       NULL, 0, &state.host)) state.context = ctx;
    else retire();
    return ctx;
}

U eglMakeCurrent(E display, E draw, E read, E ctx)
{
    __typeof__(&eglMakeCurrent) next = NEXT(eglMakeCurrent);
    replay_draw();
    drain();
    U ok = next && next(display, draw, read, ctx);
    if (ok && ctx && !state.client.caps && !batch.gaps)
        unsupported("unmirrored-context");
    if (!ok || !state.client.caps) return ok;
    if (ctx && (ctx != state.context || !draw || draw != read ||
                (state.surface && draw != state.surface))) {
        unsupported("context-switch");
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
    replay_draw();
    U ok = next && next(display, ctx);
    if (ok && ctx == state.context) {
        unpack = 4; vbo = ibo = 0;
        retire();
        free(batch.data);
        memset(&batch, 0, sizeof batch);
        state.context = NULL;
    }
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
    int cached = batch.prefetched != NULL;
    if (cached && (width != 1920 || height != 720)) return 0;
    unsigned char *frame = cached ? batch.prefetched : malloc(bytes);
    if (!frame) return 0;
    int ok = cached || ng_swap_bgra(&state.client, 1, width, height, row, frame, bytes);
    if (ok && row == stride) memcpy(pixels, frame, bytes);
    else if (ok)
        for (U y = 0; y < height; ++y)
            memcpy((unsigned char *)pixels + (size_t)y*stride, frame + y*row, row);
    if (!ok) retire();
    if (ok) {
        ++batch.presented;
        if (trace_calls() || !(batch.presented & (batch.presented-1))) {
            U i=4;
            while (i<bytes && !memcmp(frame,frame+i,4)) i+=4;
            trace(i<bytes ? "present nonuniform=1" : "present nonuniform=0");
        }
    }
    if (!cached) free(frame);
    return ok;
}

U eglSwapBuffers(E display, E surface)
{
    __typeof__(&eglSwapBuffers) next = NEXT(eglSwapBuffers);
    drain();
    int replaced = replace_draw(display,surface);
    replay_draw();
    ++batch.frames;
    if (!(batch.frames & (batch.frames-1))) trace("swap");
    state.swapping = !replaced && active() && surface == state.surface ? surface : NULL;
    U ok = next && next(display, surface);
    E uncaptured = state.swapping;
    state.swapping = NULL;
    const char *enabled = getenv("NAC_GLES_BRIDGE");
    if (ok && uncaptured && !batch.prefetched && enabled && !strcmp(enabled, "1") &&
        !ng_call(&state.client, NG_SWAP, (U[]){1}, 1, NULL, 0, NULL)) retire();
    free(batch.prefetched);
    batch.prefetched = NULL;
    return ok;
}

void glClearColor(float r, float g, float b, float a)
{
    FORWARD(glClearColor, r,g,b,a);
    if (state.batched) { record(CMD_ClearColor,(U[]){bits(r),bits(g),bits(b),bits(a)},4,NULL,0); return; }
    float v[] = {r,g,b,a};
    for (int i = 0; i < 4; ++i)
        state.rgba[i] = !(v[i] > 0) ? 0 : v[i] >= 1 ? 255 : (U)(v[i]*255 + .5f);
}

void glClear(U mask)
{
    FORWARD(glClear, mask);
    if (state.batched) { record(CMD_Clear,(U[]){mask},1,NULL,0); return; }
    if (mask != 0x4000) { retire(); return; }
    if (!ng_call(&state.client, NG_CLEAR_RGBA8, state.rgba, 4, NULL, 0, NULL)) retire();
}

U glCreateShader(U type)
{
    __typeof__(&glCreateShader) next = NEXT(glCreateShader);
    U id = next ? next(type) : 0;
    count_call(__func__);
    if (active() && id && state.batched) record(CMD_CreateShader,(U[]){id,type},2,NULL,0);
    else if (active() && id) {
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
    if (!id || (!state.batched && id != state.shader[i]) || !query || !source) { retire(); return; }
    query(id, 0x8b81, &n);
    if (!n) { retire(); return; }
    query(id, 0x8b88, &n);
    char *buf = n > 1 && (U)n <= NG_MAX_PAYLOAD ? malloc(n) : NULL;
    if (!buf) { retire(); return; }
    source(id, n, &written, buf);
    if (written <= 0 || written >= n) retire();
    else if (state.batched) record(CMD_CompileShader,(U[]){id,0},2,buf,written);
    else if (!ng_compile_shader(&state.client, i ? 0x8b30 : 0x8b31, buf, written,
                           &state.compiled[i])) retire();
    free(buf);
}

void glAttachShader(U program, U shader)
{
    FORWARD(glAttachShader, program, shader);
    if (state.batched) { record(CMD_AttachShader,(U[]){program,shader},2,NULL,0); return; }
    int i = shader == state.shader[1];
    if (!shader || shader != state.shader[i] || !program ||
        (state.program && state.program != program)) { retire(); return; }
    state.program = program;
    state.attached[i] = shader;
}

void glLinkProgram(U program)
{
    FORWARD(glLinkProgram, program);
    if (state.batched) { record(CMD_LinkProgram,(U[]){program},1,NULL,0); return; }
    if (program != state.program || !state.attached[0] || !state.attached[1] ||
        !state.compiled[0] || !state.compiled[1]) { retire(); return; }
    if (!ng_link_program(&state.client, state.compiled[0], state.compiled[1], &state.linked)) retire();
}

void glUseProgram(U program)
{
    FORWARD(glUseProgram, program);
    if (state.batched) { record(CMD_UseProgram,(U[]){program},1,NULL,0); return; }
    if (!state.linked || program != state.program) { retire(); return; }
    if (!ng_use_program(&state.client, state.linked)) retire();
}

/* Read live client arrays at draw time. Never dereference a VBO offset. */
void glDrawArrays(U mode, int first, int count)
{
    replay_draw();
    if (eligible() && first >= 0 && count > 0 && mode <= 6) {
        pending.arrays = NEXT(glDrawArrays);
        if (pending.arrays) {
            count_call(__func__);
            pending.mode=mode; pending.first=first; pending.count=count;
            record(CMD_DrawArrays,(U[]){mode,first,count},3,NULL,0);
            return;
        }
    }
    FORWARD(glDrawArrays, mode, first, count);
    if (state.batched) { record(CMD_DrawArrays,(U[]){mode,first,count},3,NULL,0); return; }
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

void glDrawElements(U mode, int count, U type, const void *offset)
{
    replay_draw();
    if (ibo && eligible() && mode <= 6 && count > 0 && (type == 0x1401 || type == 0x1403))
        pending.elements = NEXT(glDrawElements);
    if (pending.elements) {
        count_call(__func__);
        pending.mode=mode; pending.count=count; pending.type=type; pending.offset=offset;
    } else {
        FORWARD(glDrawElements,mode,count,type,offset);
    }
    if (!ibo) {
        U size = type == 0x1401 ? 1 : type == 0x1403 ? 2 : 0;
        if (!size || count < 0) { unsupported(__func__); return; }
        record(CMD_InlineElements,(U[]){mode,count,type,0},4,offset,(uint64_t)count*size);
        return;
    }
    record(CMD_DrawElements,(U[]){mode,count,type,(U)(uintptr_t)offset},4,NULL,0);
}

/* Qt resolves GLES functions dynamically as well as through the PLT. */
/* Filter before truncation, including EGL's count-only enumeration. */
typedef U (*Choose)(E,const int *,E *,int,int *);
typedef U (*Configs)(E,E *,int,int *);
static U configs8(E d, const int *attrs, E *out, int size, int *count,
                  Choose choose, Configs configs)
{
    U (*query)(E,E,int,int *) = dlsym(RTLD_NEXT,"eglGetConfigAttrib");
    if (!bridge_enabled() || !count || (out && size<0) || !query)
        return choose ? choose(d,attrs,out,size,count) : configs(d,out,size,count);
    int n=0;
    U ok=choose ? choose(d,attrs,NULL,0,&n) : configs(d,NULL,0,&n);
    if (!ok || n<=0) { *count=0; return ok; }
    E *all=calloc(n,sizeof *all);
    if (!all) return 0;
    ok=choose ? choose(d,attrs,all,n,&n) : configs(d,all,n,&n);
    int used=0;
    for (int i=0; ok && i<n && (!out || used<size); ++i) {
        int attr;
        for (attr=0x3021; attr<=0x3024; ++attr) {
            int bits;
            if (!query(d,all[i],attr,&bits) || bits>8) break;
        }
        if (attr<=0x3024) continue;
        if (out) out[used]=all[i];
        ++used;
    }
    free(all);
    *count=used;
    return ok;
}

U eglGetConfigs(E d,E *out,int size,int *count)
{
    Configs next=NEXT(eglGetConfigs);
    return next && configs8(d,NULL,out,size,count,NULL,next);
}

U eglChooseConfig(E d,const int *attrs,E *out,int size,int *count)
{
    Choose next=NEXT(eglChooseConfig);
    return next && configs8(d,attrs,out,size,count,next,NULL);
}

E eglGetProcAddress(const char *name)
{
    __typeof__(&eglGetProcAddress) next = NEXT(eglGetProcAddress);
    E original = next ? next(name) : NULL;
    if (!original || !name || !bridge_enabled()) return original;
#define LOOKUP(fn) if (!strcmp(name, #fn)) return (E)&fn;
    LOOKUP(eglChooseConfig)
    LOOKUP(eglGetConfigs)
    NG_LOOKUP(LOOKUP)
#undef LOOKUP
    return original;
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
    /* Qt probes a 1x1 surface before creating its actual window. */
    if (ok && surface == state.surface && !batch.calls) state.surface = NULL;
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
