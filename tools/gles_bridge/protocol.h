#ifndef NAC_GLES_PROTOCOL_H
#define NAC_GLES_PROTOCOL_H

/* Stream v1: little-endian u32 words, no native structs or pointers.
 * Header: magic, version, opcode, serial (starts at 1), payload bytes.
 * One outstanding request. Reply echoes serial and opcode | NG_REPLY,
 * payload [status, value]. Any failure ends the session. Value is the
 * negotiated mask, a new nonzero handle, or 0 for ordinary success. */
#define NG_MAGIC 0x534c474eu /* NGLS */
#define NG_VERSION 1u
#define NG_REPLY 0x80000000u
#define NG_MAX_PAYLOAD (16u * 1024u * 1024u)
#define NG_MAX_DIM 4096u
/* Extended RENDER SWAP request: surface, width, height, stride=4*width.
 * Success: status, zero, width, height, stride, then top-down packed BGRA8.
 * Errors and ordinary one-word SWAP retain the standard two-word reply. */
#define NG_FRAME_PREFIX 20u
#define NG_MAX_ARGS 5u

#define NG_CORE 1u
#define NG_UINT_INDICES 2u /* GL_OES_element_index_uint */
#define NG_HARNESS 4u      /* validation only, never presents */
#define NG_RENDER 8u       /* one host pbuffer; SWAP captures BGRA8 on host */
enum ng_status { NG_OK, NG_UNSUPPORTED, NG_INVALID, NG_BAD_STATE, NG_LIMIT };
enum ng_op {
    NG_HELLO = 1,         /* required mask including exactly one backend */
    NG_CREATE_CONTEXT = 2,/* GLES version (2), share context (0 in v1) */
    NG_MAKE_CURRENT = 3,  /* context, draw surface, read surface; zeros release */
    NG_SWAP = 4,          /* draw surface */
    NG_CREATE_SHADER = 5, /* shader type */
    NG_CREATE_PROGRAM = 6,/* empty */
    NG_DRAW_ARRAYS = 7,   /* mode, first, count */
    NG_DRAW_ELEMENTS = 8, /* mode, count, type + inline index bytes */
    NG_TEX_IMAGE = 9,     /* texture id, width, height + packed RGBA8 level 0 */
    NG_BUFFER_DATA = 10,  /* buffer id, target, usage + raw bytes */
    NG_CLEAR_RGBA8 = 11,  /* RENDER only: four u32 channels, each 0..255 */
    /* RENDER only. Shader and program handles are local to the stream. */
    NG_COMPILE_SHADER = 12, /* type + GLSL bytes without NUL -> shader */
    NG_LINK_PROGRAM = 13,   /* vertex shader, fragment shader -> program */
    NG_USE_PROGRAM = 14,    /* linked program */
    NG_POSITION2F = 15,    /* packed float32 xy pairs for attribute position at 0 */
    /* Optional RENDER extension. One ordinary reply to a nonempty sequence
     * of [command, inline bytes, schema words, inline data] without padding.
     * Command numbers are 1-based positions in schema.py. A v1 listener
     * without this extension returns NG_UNSUPPORTED and the guest retires. */
    NG_BATCH = 16
};
#endif
