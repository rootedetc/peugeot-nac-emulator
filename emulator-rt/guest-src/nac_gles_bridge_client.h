#ifndef NAC_GLES_BRIDGE_CLIENT_H
#define NAC_GLES_BRIDGE_CLIENT_H
#include <stdint.h>
#include "../../tools/gles_bridge/protocol.h"

/* Caller owns a dedicated connected stream socket, one thread per session.
 * Zero return means retire socket and use softpipe. No automatic replay. */
struct ng_client {
    int fd;
    int pid;
    uint32_t serial, caps;
};
/* Optional dispatch library only. Attach before context creation, -1 detaches. */
int ng_attach(int fd);
int ng_start(struct ng_client *, int fd, uint32_t required);
int ng_call(struct ng_client *, uint32_t op, const uint32_t *args,
            uint32_t nargs, const void *data, uint32_t bytes, uint32_t *value);
/* RENDER only. Destination is valid only on success (may be partial on EOF). */
int ng_swap_bgra(struct ng_client *, uint32_t surface, uint32_t width,
                 uint32_t height, uint32_t stride, void *pixels, uint32_t capacity);
/* RENDER helpers. Source excludes the terminator. */
int ng_compile_shader(struct ng_client *, uint32_t type, const char *source,
                      uint32_t bytes, uint32_t *shader);
int ng_link_program(struct ng_client *, uint32_t vertex, uint32_t fragment,
                    uint32_t *program);
int ng_use_program(struct ng_client *, uint32_t program);
int ng_position2f(struct ng_client *, const float *xy, uint32_t vertices);
int ng_draw_triangles(struct ng_client *, uint32_t first, uint32_t count);
#endif
