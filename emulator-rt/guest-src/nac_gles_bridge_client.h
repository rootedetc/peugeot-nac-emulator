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
int ng_start(struct ng_client *, int fd, uint32_t required);
int ng_call(struct ng_client *, uint32_t op, const uint32_t *args,
            uint32_t nargs, const void *data, uint32_t bytes, uint32_t *value);
#endif
