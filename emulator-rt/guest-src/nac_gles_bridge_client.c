#define _GNU_SOURCE
#include "nac_gles_bridge_client.h"
#include <errno.h>
#include <poll.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <time.h>
#include <unistd.h>

static int fallback(struct ng_client *c)
{
    c->caps = 0;
    c->fd = -1;
    return 0;
}

static int64_t millis(void)
{
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t)) return -1;
    return (int64_t)t.tv_sec * 1000 + t.tv_nsec / 1000000;
}

static int transfer(int fd, const unsigned char *src, unsigned char *dst,
                    uint32_t n, int64_t deadline)
{
    struct pollfd p = {fd, src ? POLLOUT : POLLIN, 0};
    while (n) {
        int64_t now = millis();
        if (now < 0 || now >= deadline) return 0;
        int ready = poll(&p, 1, (int)(deadline - now));
        if (ready < 0 && errno == EINTR) continue;
        if (ready <= 0 || !(p.revents & p.events)) return 0;
        ssize_t k = src ? send(fd, src, n, MSG_DONTWAIT | MSG_NOSIGNAL)
                        : recv(fd, dst, n, MSG_DONTWAIT);
        if (k < 0 && (errno == EINTR || errno == EAGAIN || errno == EWOULDBLOCK))
            continue;
        if (k <= 0) return 0;
        if (src) src += k;
        else dst += k;
        n -= (uint32_t)k;
    }
    return 1;
}

static void put(unsigned char *p, uint32_t x)
{
    for (unsigned i = 0; i < 4; ++i) p[i] = x >> (8*i);
}

static uint32_t get(const unsigned char *p)
{
    return p[0] | (uint32_t)p[1]<<8 | (uint32_t)p[2]<<16 | (uint32_t)p[3]<<24;
}

static int exchange(struct ng_client *c, uint32_t op, const uint32_t *a,
                    uint32_t count, const void *data, uint32_t n, uint32_t *out,
                    void *pixels, uint32_t frame_bytes)
{
    unsigned char head[20 + NG_MAX_ARGS*4], reply[28];
    int64_t start = millis();
    if (start < 0 || c->serial == UINT32_MAX || c->pid != getpid())
        return fallback(c);
    put(head, NG_MAGIC);
    put(head+4, NG_VERSION);
    put(head+8, op);
    put(head+12, ++c->serial);
    put(head+16, count*4+n);
    for (unsigned i = 0; i < count; ++i) put(head+20+4*i, a[i]);
    int64_t deadline = start + ((frame_bytes || n >= 65536) ? 15000 : 1000);
    if (!transfer(c->fd, head, NULL, 20+count*4, deadline) ||
        !transfer(c->fd, data, NULL, n, deadline) ||
        !transfer(c->fd, NULL, reply, sizeof reply, deadline) ||
        get(reply) != NG_MAGIC || get(reply+4) != NG_VERSION ||
        get(reply+8) != (op | NG_REPLY) || get(reply+12) != c->serial ||
        get(reply+20) != NG_OK)
        return fallback(c);
    uint32_t v = get(reply+24);
    if (op != NG_HELLO) {
        int creates = op == NG_CREATE_CONTEXT || op == NG_CREATE_SHADER ||
                      op == NG_CREATE_PROGRAM || op == NG_COMPILE_SHADER ||
                      op == NG_LINK_PROGRAM;
        if (!!v != creates) return fallback(c);
    }
    if (pixels) {
        unsigned char geometry[12];
        if (get(reply+16) != NG_FRAME_PREFIX + frame_bytes ||
            !transfer(c->fd, NULL, geometry, sizeof geometry, deadline) ||
            memcmp(geometry, head+24, sizeof geometry) ||
            !transfer(c->fd, NULL, pixels, frame_bytes, deadline))
            return fallback(c);
    } else if (get(reply+16) != 8) return fallback(c);
    if (out) *out = v;
    return 1;
}

int ng_start(struct ng_client *c, int fd, uint32_t required)
{
    const char *enabled = getenv("NAC_GLES_BRIDGE");
    if (!c) return 0;
    c->fd = fd;
    c->pid = getpid();
    c->serial = c->caps = 0;
    uint32_t backend = required & (NG_HARNESS | NG_RENDER);
    if (fd < 0 || !enabled || enabled[0] != '1' || enabled[1] ||
        !(required & NG_CORE) || (backend != NG_HARNESS && backend != NG_RENDER) ||
        (required & ~(NG_CORE | NG_UINT_INDICES | backend)))
        return fallback(c);
    uint32_t mask;
    if (!exchange(c, NG_HELLO, &required, 1, NULL, 0, &mask, NULL, 0) || mask != required)
        return fallback(c);
    c->caps = mask;
    return 1;
}

int ng_call(struct ng_client *c, uint32_t op, const uint32_t *a,
            uint32_t count, const void *data, uint32_t n, uint32_t *out)
{
    static const unsigned char words[] = {0,0,2,3,1,1,0,3,3,3,3,4,1,2,1,0};
    if (!c) return 0;
    if (op == NG_BATCH && (c->caps & NG_RENDER) && !count && data && n && n <= NG_MAX_PAYLOAD)
        return exchange(c, op, NULL, 0, data, n, NULL, NULL, 0);
    if (!c->caps || op < NG_CREATE_CONTEXT || op > NG_POSITION2F ||
        (op >= NG_COMPILE_SHADER && !(c->caps & NG_RENDER)) ||
        count != words[op] || (count && !a) || (n && !data) ||
        n > NG_MAX_PAYLOAD - count*4)
        return fallback(c);
    if (op == NG_COMPILE_SHADER) {
        if ((a[0] != 0x8b31 && a[0] != 0x8b30) || !n || memchr(data, 0, n))
            return fallback(c);
    } else if (op == NG_POSITION2F) {
        if (!n || n % 8) return fallback(c);
    } else if (op == NG_TEX_IMAGE) {
        if (!a[1] || !a[2] || a[1] > NG_MAX_DIM || a[2] > NG_MAX_DIM ||
            n != a[1]*a[2]*4) return fallback(c);
    } else if (op == NG_DRAW_ELEMENTS) {
        unsigned size = a[2] == 0x1401 ? 1 : a[2] == 0x1403 ? 2 :
                        a[2] == 0x1405 && (c->caps & NG_UINT_INDICES) ? 4 : 0;
        if (!size || (uint64_t)a[1]*size != n) return fallback(c);
    } else if (op != NG_BUFFER_DATA && n) return fallback(c);
    return exchange(c, op, a, count, data, n, out, NULL, 0);
}

int ng_swap_bgra(struct ng_client *c, uint32_t surface, uint32_t width,
                 uint32_t height, uint32_t stride, void *pixels, uint32_t capacity)
{
    if (!c) return 0;
    if (!(c->caps & NG_RENDER) || !surface || !pixels ||
        !width || width > NG_MAX_DIM || !height || height > NG_MAX_DIM ||
        stride != width*4 || (uint64_t)stride*height > NG_MAX_PAYLOAD - NG_FRAME_PREFIX ||
        capacity < stride*height)
        return fallback(c);
    uint32_t args[] = {surface, width, height, stride};
    return exchange(c, NG_SWAP, args, 4, NULL, 0, NULL, pixels, stride*height);
}

int ng_compile_shader(struct ng_client *c, uint32_t type, const char *source,
                      uint32_t bytes, uint32_t *shader)
{
    return ng_call(c, NG_COMPILE_SHADER, &type, 1, source, bytes, shader);
}

int ng_link_program(struct ng_client *c, uint32_t vertex, uint32_t fragment,
                    uint32_t *program)
{
    uint32_t args[] = {vertex, fragment};
    return ng_call(c, NG_LINK_PROGRAM, args, 2, NULL, 0, program);
}

int ng_use_program(struct ng_client *c, uint32_t program)
{
    return ng_call(c, NG_USE_PROGRAM, &program, 1, NULL, 0, NULL);
}

int ng_position2f(struct ng_client *c, const float *xy, uint32_t vertices)
{
    _Static_assert(sizeof(float) == 4 && __BYTE_ORDER__ == __ORDER_LITTLE_ENDIAN__,
                   "NGLS positions require little-endian float32");
    if (vertices > NG_MAX_PAYLOAD / 8) return c ? fallback(c) : 0;
    return ng_call(c, NG_POSITION2F, NULL, 0, xy, vertices * 8, NULL);
}

int ng_draw_triangles(struct ng_client *c, uint32_t first, uint32_t count)
{
    uint32_t args[] = {4, first, count};
    return ng_call(c, NG_DRAW_ARRAYS, args, 3, NULL, 0, NULL);
}
