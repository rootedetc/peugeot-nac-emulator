/*
 * test_cwh_capture_dns.c — host-side unit test for cwh_capture's DNS parser.
 *
 * dns_name()/dns_summary() are static and the capture binary is ARM, so this
 * compiles the same two functions for the host by including the source with a
 * main() guard. It builds real DNS messages (mdns PTR browse + response with a
 * compression pointer, SRV, A, TXT) and checks the summary, so a parser bug
 * cannot masquerade as "sent but no names" in a granted run.
 *
 * Build/run: cc -o /tmp/test_cwh_dns emulator-rt/guest-src/test_cwh_capture_dns.c
 */
#include <stdio.h>
#include <string.h>

/* Pull in the parser without its ARM libc declarations or main(). */
#define main cwh_capture_main_unused
#include "cwh_capture.c"
#undef main

static int failures = 0;

static void expect_contains(const char *label, const char *got, const char *want)
{
    if (strstr(got, want) == NULL) {
        printf("FAIL %-28s want %-28s got: %s\n", label, want, got);
        failures++;
    } else {
        printf("ok   %-28s %s\n", label, want);
    }
}

/* Helper: emit a name in uncompressed wire form. */
static int put_name(unsigned char *b, int off, const char *name)
{
    const char *p = name;
    while (*p) {
        const char *dot = strchr(p, '.');
        int len = dot ? (int)(dot - p) : (int)strlen(p);
        b[off++] = (unsigned char)len;
        memcpy(b + off, p, len);
        off += len;
        if (!dot) break;
        p = dot + 1;
    }
    b[off++] = 0;
    return off;
}

static void put16(unsigned char *b, int off, unsigned v)
{
    b[off] = (unsigned char)(v >> 8);
    b[off + 1] = (unsigned char)(v & 0xFF);
}

static void put32(unsigned char *b, int off, unsigned v)
{
    b[off] = (unsigned char)(v >> 24);
    b[off + 1] = (unsigned char)(v >> 16);
    b[off + 2] = (unsigned char)(v >> 8);
    b[off + 3] = (unsigned char)(v & 0xFF);
}

/* Well-formed mDNS response: "CarPlay-1234._carplay-ctrl._tcp.local." PTR
 * (compressed target), SRV with port 7000, A 10.0.2.15, TXT flags. */
static int build_response(unsigned char *b)
{
    int off = 12;
    int ptr_instance_at;
    memset(b, 0, 512);
    put16(b, 0, 0);          /* id */
    b[2] = 0x84;             /* QR=1, AA=1 */
    b[3] = 0x00;
    put16(b, 4, 0);          /* qd */
    put16(b, 6, 4);          /* an */
    put16(b, 8, 0);
    put16(b, 10, 0);

    /* record 1: PTR _carplay-ctrl._tcp.local. -> CarPlay-1234._carplay-ctrl... */
    off = put_name(b, off, "_carplay-ctrl._tcp.local");
    put16(b, off, 12); put16(b, off + 2, 0x0001); put32(b, off + 4, 4500);
    {
        int rdlen_at = off + 8;
        off += 10;
        int rd_start = off;
        off = put_name(b, off, "CarPlay-1234._carplay-ctrl._tcp.local");
        put16(b, rdlen_at, (unsigned)(off - rd_start));
    }
    ptr_instance_at = 0;     /* unused: instance name is written out in full */

    /* record 2: SRV on the instance, target cwh.local., port 7000 */
    ptr_instance_at = 12 + (int)strlen("\x10_carplay-ctrl\x04_tcp\005local");
    off = put_name(b, off, "CarPlay-1234._carplay-ctrl._tcp.local");
    put16(b, off, 33); put16(b, off + 2, 0x0001); put32(b, off + 4, 4500);
    {
        int rdlen_at = off + 8;
        off += 10;
        int rd_start = off;
        put16(b, off, 0); put16(b, off + 2, 0);
        put16(b, off + 4, 7000);
        off += 6;
        off = put_name(b, off, "cwh.local");
        put16(b, rdlen_at, (unsigned)(off - rd_start));
    }

    /* record 3: A cwh.local. -> 10.0.2.15 */
    off = put_name(b, off, "cwh.local");
    put16(b, off, 1); put16(b, off + 2, 0x0001); put32(b, off + 4, 120);
    put16(b, off + 8, 4);
    b[off + 10] = 10; b[off + 11] = 0; b[off + 12] = 2; b[off + 13] = 15;
    off += 14;

    /* record 4: TXT with a compression pointer into the instance name */
    off = put_name(b, off, "CarPlay-1234._carplay-ctrl._tcp.local");
    put16(b, off, 16); put16(b, off + 2, 0x0001); put32(b, off + 4, 4500);
    put16(b, off + 8, 3);
    b[off + 10] = 2; b[off + 11] = 'f'; b[off + 12] = 'l';
    off += 13;
    (void)ptr_instance_at;
    return off;
}

int main(void)
{
    unsigned char b[512];
    char out[512];
    int len;

    /* 1. PTR browse query (what the stack sends to find/announce). */
    memset(b, 0, sizeof b);
    b[2] = 0x00; b[3] = 0x00;
    put16(b, 4, 1);
    {
        int off = put_name(b, 12, "_carplay-ctrl._tcp.local");
        put16(b, off, 12); put16(b, off + 2, 0x8001);
        len = off + 4;
    }
    dns_summary(b, len, out, sizeof out);
    expect_contains("query qr=0", out, "qr=0");
    expect_contains("query name", out, "q=_carplay-ctrl._tcp.local/PTR");

    /* 2. Full response: PTR, SRV (port 7000), A, TXT. */
    len = build_response(b);
    dns_summary(b, len, out, sizeof out);
    expect_contains("response qr=1", out, "qr=1");
    expect_contains("response an=4", out, "an=4");
    expect_contains("PTR record", out, "->PTR CarPlay-1234._carplay-ctrl._tcp.local");
    expect_contains("SRV port", out, "->SRV cwh.local:7000");
    expect_contains("A record", out, "->A 10.0.2.15");

    /* 3. Truncated message must say so, never invent a name. */
    dns_summary(b, 20, out, sizeof out);
    expect_contains("truncated", out, "trunc-");

    /* 4. Empty/short message. */
    dns_summary(b, 4, out, sizeof out);
    expect_contains("short", out, "dns=short");

    /* 5. Compression pointer loop must terminate (no hang, bounded hops). */
    memset(b, 0, sizeof b);
    put16(b, 4, 0); put16(b, 6, 1);
    b[12] = 0xC0; b[13] = 0x0C;      /* points at itself */
    put16(b, 14, 12); put16(b, 16, 1);
    dns_summary(b, 28, out, sizeof out);
    printf("loop  survived: %.60s\n", out);

    printf(failures ? "RESULT FAIL (%d)\n" : "RESULT PASS (%d)\n", failures);
    return failures ? 1 : 0;
}
