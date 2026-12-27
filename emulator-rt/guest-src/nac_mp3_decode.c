/*
 * nac-mp3-decode — decode an MP3 file to raw s16le stereo PCM on stdout.
 *
 * Runs inside the stock guest (ARM Cortex-A9, glibc hard-float userspace) and
 * is cross-compiled by build_mp3_decode.sh with the repo's pinned Zig.  The
 * native-audio overlay pipes the PCM into the guest's own pacat/PulseAudio
 * sink, so no host-side decoder or staging path is involved.
 *
 *   nac-mp3-decode --probe FILE   print "format=s16le rate=<hz> channels=<n>"
 *                                 for the first decodable frame, then exit
 *   nac-mp3-decode FILE           write interleaved s16le PCM to stdout
 *
 * Diagnostics go to stderr; stdout carries only PCM (or the probe line).
 * SPDX-License-Identifier: MIT
 */

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MINIMP3_IMPLEMENTATION
#include "minimp3.h"

#define NAC_INPUT_CHUNK (16 * 1024)

static void usage(const char *argv0)
{
    fprintf(stderr, "usage: %s [--probe] FILE\n", argv0);
}

static int decode_stream(FILE *in, FILE *out, int probe)
{
    static mp3dec_t dec;
    static short pcm[MINIMP3_MAX_SAMPLES_PER_FRAME];
    unsigned char *buf;
    size_t buf_size = 0;
    int eof = 0;
    int frames = 0;
    int rate = 0;
    int channels = 0;
    int rc = 1;

    buf = malloc(NAC_INPUT_CHUNK);
    if (!buf) {
        fprintf(stderr, "nac-mp3-decode: out of memory\n");
        return 1;
    }
    mp3dec_init(&dec);

    for (;;) {
        size_t offset = 0;

        if (!eof && buf_size < NAC_INPUT_CHUNK) {
            size_t got = fread(buf + buf_size, 1, NAC_INPUT_CHUNK - buf_size, in);
            buf_size += got;
            if (got == 0) {
                if (ferror(in)) {
                    fprintf(stderr, "nac-mp3-decode: read error\n");
                    goto done;
                }
                eof = 1;
            }
        }

        for (;;) {
            mp3dec_frame_info_t info;
            size_t avail = buf_size - offset;
            int samples;

            if (avail == 0)
                break;
            memset(&info, 0, sizeof(info));
            samples = mp3dec_decode_frame(&dec, buf + offset, (int)avail,
                                          pcm, &info);
            if (samples > 0) {
                size_t nsamples = (size_t)samples * (size_t)info.channels;

                rate = info.hz;
                channels = info.channels;
                if (probe) {
                    printf("format=s16le rate=%d channels=%d bitrate_kbps=%d\n",
                           info.hz, info.channels, info.bitrate_kbps);
                    rc = 0;
                    goto done;
                }
                if (out &&
                    fwrite(pcm, sizeof(short), nsamples, out) != nsamples) {
                    fprintf(stderr, "nac-mp3-decode: write error\n");
                    goto done;
                }
                frames++;
            }
            if (info.frame_bytes <= 0)
                break;   /* need more input before this frame can be parsed */
            offset += (size_t)info.frame_bytes;
            if (offset >= buf_size)
                break;
        }

        if (offset > 0) {
            memmove(buf, buf + offset, buf_size - offset);
            buf_size -= offset;
        }
        if (eof)
            break;
        if (offset == 0 && buf_size == NAC_INPUT_CHUNK) {
            fprintf(stderr, "nac-mp3-decode: input buffer stalled\n");
            goto done;
        }
    }

    if (frames == 0) {
        fprintf(stderr, "nac-mp3-decode: no MPEG audio frame decoded\n");
        goto done;
    }
    if (fflush(out) != 0) {
        fprintf(stderr, "nac-mp3-decode: write error\n");
        goto done;
    }
    fprintf(stderr, "NAC_MP3_DECODE frames=%d rate=%d channels=%d\n",
            frames, rate, channels);
    rc = 0;

done:
    free(buf);
    return rc;
}

int main(int argc, char **argv)
{
    const char *path = NULL;
    const char *argv0 = argv[0];
    int probe = 0;
    FILE *in;
    int rc;

    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--probe") == 0) {
            probe = 1;
        } else if (strcmp(argv[i], "-h") == 0 || strcmp(argv[i], "--help") == 0) {
            usage(argv0);
            return 0;
        } else if (argv[i][0] == '-' && argv[i][1] != '\0') {
            usage(argv0);
            return 2;
        } else if (path == NULL) {
            path = argv[i];
        } else {
            usage(argv0);
            return 2;
        }
    }
    if (path == NULL) {
        usage(argv0);
        return 2;
    }

    in = fopen(path, "rb");
    if (!in) {
        fprintf(stderr, "nac-mp3-decode: cannot open %s\n", path);
        return 1;
    }
    rc = decode_stream(in, probe ? NULL : stdout, probe);
    if (fclose(in) != 0 && rc == 0) {
        fprintf(stderr, "nac-mp3-decode: close error\n");
        rc = 1;
    }
    return rc;
}
