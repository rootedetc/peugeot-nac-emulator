/* nac_gal2d_map.c --- process-local window for the host-accelerated 2D blitter.
 *
 * The QEMU side of this lane is `nac-gal2d` (hw/misc/nac-gal2d.c from
 * tools/patches/qemu-11.1.4-nac-gal2d.patch), a 4 KiB MMIO page at guest
 * physical 0x0204c000 whose first register reads MAGIC 0x4e414732 ("NAG2").
 * The software libGAL shim (nac_gal_soft2d.c) executes 1920x720 solid fills,
 * 1:1 copies and 1:1 source-over blends on that device instead of in TCG, but
 * it deliberately imports NO device syscalls: it consumes an ALREADY MAPPED
 * window named by the environment variable NAC_GAL2D_MMIO
 * (tests/test_nac_gal_soft2d.py pins that ABI with its forbidden-undefined
 * set).
 *
 * This tiny library is the "someone else" that owns the mapping. It is
 * preloaded into exactly one process, the stock compositor
 * (`wayland.service`, drop-in wayland.service.d/zz-gal-shim.conf packed by
 * tools/build_gal_shim_overlay.py). Its ELF constructor runs in winston's OWN
 * address space before libGAL's first blit, so:
 *
 *   1. resolve the window: /dev/uioN first (the DT node
 *      `nac_gal2d@0204c000 { compatible = "generic-uio"; }` in
 *      tools/native-lcdif.dtsi, bound by uio_of_genirq and chowned
 *      root:video 0660 by the root-only gal-bind.sh step — the only way
 *      User=graphic can reach the page: /dev/mem is 0640 root:kmem on
 *      the shipped image, so an O_RDWR open there fails with EACCES), then
 *      /dev/mem as the fallback for a lane without the overlay,
 *   2. open + mmap one 4 KiB page MAP_SHARED (uio maps mem[0] at offset 0;
 *      /dev/mem maps 0x0204c000; ARM /dev/mem maps a non-RAM pfn uncached:
 *      arch/arm/mm/mmap.c phys_mem_access_prot),
 *   3. verify *(volatile uint32_t *)p == 0x4e414732 — the mapping is KEPT
 *      because libGAL then writes the register window through it,
 *   4. close(fd) — the mapping outlives the descriptor,
 *   5. setenv("NAC_GAL2D_MMIO", "0x<vaddr>") for libGAL's lazy probe.
 *
 * Every failure path (no uio device and no /dev/mem, no MMIO page, wrong/no
 * MAGIC, an NAC_GAL2D_MMIO already exported by the runtime lane) is SILENT
 * and leaves the process exactly as it was: libGAL then finds no window and
 * runs its byte-identical software loop. That is what keeps an unpatched
 * QEMU, a lane without the overlay, or a guest kernel refusing /dev/mem MMIO
 * working identically — the offload is an accelerator, never a requirement.
 *
 * The guest target has no sysroot headers (see build_gal2d_map.sh and the
 * other guest-src helpers), so the guest ABI is declared by hand with the ARM
 * eglibc 2.18 syscall values. `NAC_GAL2D_HOST_TEST` uses the real host
 * headers instead, which is what the offline unit test builds
 * (tests/test_nac_gal2d_map.py).
 *
 * Testability hooks (documented, offline test only):
 *   NAC_GAL2D_MAP_DEV     open this device instead of the discovered window
 *                         (a temp file in tests, so no device access is
 *                         needed) and skip UIO discovery entirely,
 *   NAC_GAL2D_MAP_OFFSET  hex physical offset instead of 0x0204c000 (ignored
 *                         for a UIO window: /dev/uioN page 0 IS the register
 *                         page),
 *   NAC_GAL2D_MAP_TRACE=1 one line on stderr per probe (lane debugging),
 *   NAC_GAL2D_UIO_PATH    the path file gal-bind.sh writes (default
 *                         /run/nac-gal2d-uio),
 *   NAC_GAL2D_UIO_CLASS   the uio class directory scanned when that file is
 *                         absent (default /sys/class/uio),
 *   NAC_GAL2D_UIO_INDEX   the highest uioN index the class scan tries
 *                         (default 7),
 *   NAC_GAL2D_UIO_DEV_DIR the directory holding the uioN character devices
 *                         (default /dev/; a temp dir in tests),
 *   nac_gal2d_map_init()  the constructor body, exported for direct calls,
 *   nac_gal2d_mapped_window()  the mapped address (0 when unmapped).
 *
 * No firmware byte is read or written; the window is device registers only.
 * Offline-only build. vehicle_tested=false, installable=false.
 */
#ifdef NAC_GAL2D_HOST_TEST
#include <fcntl.h>
#include <stdint.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <unistd.h>
typedef uint32_t nac_u32;
typedef unsigned long nac_ulong;
#define NAC_SIZE_T   size_t
#define NAC_OFF_T    off_t
#define NAC_PROT_READ   PROT_READ
#define NAC_PROT_WRITE  PROT_WRITE
#define NAC_MAP_SHARED  MAP_SHARED
#define NAC_O_RDWR      O_RDWR
#define NAC_O_RDONLY    O_RDONLY
#define NAC_O_SYNC      O_SYNC
#define NAC_O_CLOEXEC   O_CLOEXEC
#else
typedef unsigned int nac_u32;
typedef unsigned long nac_ulong;
#define NAC_SIZE_T   unsigned long
#define NAC_OFF_T    long
extern int open(const char *, int, ...);
extern int close(int);
extern void *mmap(void *, NAC_SIZE_T, int, int, int, NAC_OFF_T);
extern int munmap(void *, NAC_SIZE_T);
extern char *getenv(const char *);
extern int setenv(const char *, const char *, int);
extern long read(int, void *, NAC_SIZE_T);
extern long write(int, const void *, NAC_SIZE_T);
#define NAC_PROT_READ   0x1
#define NAC_PROT_WRITE  0x2
#define NAC_MAP_SHARED  0x01
#define NAC_O_RDWR      0x0002      /* ARM eglibc fcntl.h */
#define NAC_O_RDONLY    0x0000
#define NAC_O_SYNC      0x101000    /* __O_SYNC | O_DSYNC */
#define NAC_O_CLOEXEC   0x80000
#ifndef MAP_FAILED
#define MAP_FAILED      ((void *)-1)
#endif
#endif

#define NAC_GAL2D_MAGIC      0x4e414732u   /* "NAG2", register 0x00 */
#define NAC_GAL2D_PHYS       0x0204c000ul  /* i.MX6 AIPS-1 hole (QEMU) */
#define NAC_GAL2D_PAGE       4096ul        /* one device register page */
#define NAC_GAL2D_REG_MAGIC  0x00ul
#define NAC_GAL2D_UIO_PATH   "/run/nac-gal2d-uio"   /* gal-bind.sh writes it */
#define NAC_GAL2D_UIO_CLASS  "/sys/class/uio"
#define NAC_GAL2D_UIO_NAME   "nac_gal2d"            /* DT node name       */
#define NAC_GAL2D_UIO_MAX    7

static volatile nac_u32 *g_window;         /* kept mapped for libGAL */

/* Hex parser for the test override (no strtoul dependency). */
static int parse_hex(const char *s, nac_ulong *out) {
    nac_ulong v = 0;
    int digits = 0;
    if (!s || !*s) return 0;
    if (s[0] == '0' && (s[1] == 'x' || s[1] == 'X')) s += 2;
    while (*s) {
        int c = (int)(unsigned char)*s++, d;
        if (c >= '0' && c <= '9') d = c - '0';
        else if (c >= 'a' && c <= 'f') d = c - 'a' + 10;
        else if (c >= 'A' && c <= 'F') d = c - 'A' + 10;
        else return 0;
        if (++digits > 8) return 0;
        v = (v << 4) | (nac_ulong)d;
    }
    if (!digits) return 0;
    *out = v;
    return 1;
}

static void trace(const char *msg) {
    const char *flag = getenv("NAC_GAL2D_MAP_TRACE");
    nac_ulong len = 0;
    if (!flag || !*flag) return;
    while (msg[len]) len++;
    if (len) (void)!write(2, msg, (NAC_SIZE_T)len);
}

/* The window this process exposes to libGAL (0 when the offload is absent). */
nac_ulong nac_gal2d_mapped_window(void) { return (nac_ulong)g_window; }

/* Read one small file into BUF (NUL terminated), returning its length or -1.
 * Deliberately no stdio: the guest build is -nostdlib and must not gain a
 * printf/scanf dependency. */
static int read_small_file(const char *path, char *buf, int len) {
    int fd, n = 0;
    if (len <= 1) return -1;
    fd = open(path, NAC_O_RDONLY | NAC_O_CLOEXEC);
    if (fd < 0) return -1;
    while (n < len - 1) {
        long got = read(fd, buf + n, (NAC_SIZE_T)(len - 1 - n));
        if (got <= 0) break;
        n += (int)got;
    }
    close(fd);
    buf[n] = '\0';
    while (n > 0 && (buf[n - 1] == '\n' || buf[n - 1] == '\r' ||
                     buf[n - 1] == ' ' || buf[n - 1] == '\t')) {
        buf[--n] = '\0';
    }
    return n;
}

static int str_eq(const char *a, const char *b) {
    while (*a && *a == *b) { a++; b++; }
    return *a == *b;
}

static int uio_limit(void) {
    const char *env = getenv("NAC_GAL2D_UIO_INDEX");
    nac_ulong v = 0;
    if (!env || !parse_hex(env, &v) || v > 99) return NAC_GAL2D_UIO_MAX;
    return (int)v;
}

/* "/dev/" (or the NAC_GAL2D_UIO_DEV_DIR override) as a plain string. */
static const char *uio_dev_dir(void) {
    const char *env = getenv("NAC_GAL2D_UIO_DEV_DIR");
    return (env && *env) ? env : "/dev/";
}

/* Resolve the UIO character device that backs the nac_gal2d window.
 *
 * gal-bind.sh (root, Before=wayland.service) loads uio_of_genirq for the
 * `compatible = "generic-uio"` DT node, finds the uio whose name is
 * nac_gal2d, chowns it root:video 0660 and records it in
 * /run/nac-gal2d-uio. The class-directory scan is the fallback for a lane
 * where the path file is absent but the node still enumerated. Returns 1 and
 * fills DEV with "/dev/uioN" when found. */
static int uio_device(char *dev, int len) {
    const char *path_file, *class_dir;
    char line[128];
    int i, limit, n;

    path_file = getenv("NAC_GAL2D_UIO_PATH");
    if (!path_file || !*path_file) path_file = NAC_GAL2D_UIO_PATH;
    n = read_small_file(path_file, line, (int)sizeof(line));
    if (n > 1 && line[0] == '/') {
        for (i = 0; i < n && i < len - 1; i++) dev[i] = line[i];
        dev[i] = '\0';
        return 1;
    }

    class_dir = getenv("NAC_GAL2D_UIO_CLASS");
    if (!class_dir || !*class_dir) class_dir = NAC_GAL2D_UIO_CLASS;
    limit = uio_limit();
    for (i = 0; i <= limit; i++) {
        char path[128];
        int j = 0, k;
        const char *p = class_dir;
        while (*p && j < (int)sizeof(path) - 16) path[j++] = *p++;
        path[j++] = '/';
        path[j++] = 'u';
        path[j++] = 'i';
        path[j++] = 'o';
        if (i >= 10) path[j++] = (char)('0' + i / 10);
        path[j++] = (char)('0' + i % 10);
        path[j++] = '/'; path[j++] = 'n'; path[j++] = 'a';
        path[j++] = 'm'; path[j++] = 'e'; path[j] = '\0';
        if (read_small_file(path, line, (int)sizeof(line)) <= 0) continue;
        if (!str_eq(line, NAC_GAL2D_UIO_NAME)) continue;
        /* "<dev-dir>uioN" (dev_dir defaults to "/dev/") */
        k = 0;
        p = uio_dev_dir();
        while (*p && k < len - 6) dev[k++] = *p++;
        if (k < len - 4) { dev[k++] = 'u'; dev[k++] = 'i'; dev[k++] = 'o'; }
        if (i >= 10) { if (k < len - 1) dev[k++] = (char)('0' + i / 10); }
        if (k < len - 1) dev[k++] = (char)('0' + i % 10);
        dev[k] = '\0';
        return 1;
    }
    return 0;
}

/* Map, verify and export the blitter window. Returns 1 when libGAL will find
 * a usable window in NAC_GAL2D_MMIO, 0 otherwise (never fails the process). */
int nac_gal2d_map_init(void) {
    static const char hexdigits[] = "0123456789abcdef";
    const char *dev, *env;
    nac_ulong offset = NAC_GAL2D_PHYS, addr;
    char value[11];
    char uio[128];
    void *page;
    int fd, i;

    if (g_window) return 1;                 /* idempotent */
    env = getenv("NAC_GAL2D_MMIO");
    if (env && *env) return 1;              /* runtime lane already mapped it */
    env = getenv("NAC_GAL2D_MAP_OFFSET");
    if (env && !parse_hex(env, &offset)) return 0;

    /* A UIO window is preferred: /dev/uioN is a per-device node the lane can
     * grant to group video, while /dev/mem is 0640 root:kmem and an O_RDWR
     * open there from wayland.service (User=graphic) fails with EACCES.  For
     * UIO, page 0 of the node IS register page 0, so the /dev/mem physical
     * offset does not apply.  NAC_GAL2D_MAP_DEV (offline tests, explicit
     * operational override) skips discovery and keeps the offset semantics. */
    dev = getenv("NAC_GAL2D_MAP_DEV");
    if (dev && *dev) {
        trace("NAC_GAL2D_MAP source=dev-override\n");
    } else if (uio_device(uio, (int)sizeof(uio))) {
        dev = uio;
        offset = 0;
        trace("NAC_GAL2D_MAP source=uio\n");
    } else {
        dev = "/dev/mem";
        trace("NAC_GAL2D_MAP source=dev-mem\n");
    }
    fd = open(dev, NAC_O_RDWR | NAC_O_SYNC | NAC_O_CLOEXEC);
    if (fd < 0) {
        trace("NAC_GAL2D_MAP state=absent reason=open\n");
        return 0;
    }
    page = mmap(0, NAC_GAL2D_PAGE, NAC_PROT_READ | NAC_PROT_WRITE,
                NAC_MAP_SHARED, fd, (NAC_OFF_T)offset);
    if (page == MAP_FAILED) {
        close(fd);
        trace("NAC_GAL2D_MAP state=absent reason=mmap\n");
        return 0;
    }
    /* The page answers MAGIC only when the QEMU patch is applied; a wrong or
     * zero read means "no blitter here", so drop the mapping and stay silent. */
    if (*(volatile nac_u32 *)((char *)page + NAC_GAL2D_REG_MAGIC)
            != (nac_u32)NAC_GAL2D_MAGIC) {
        munmap(page, NAC_GAL2D_PAGE);
        close(fd);
        trace("NAC_GAL2D_MAP state=absent reason=magic\n");
        return 0;
    }
    close(fd);

    addr = (nac_ulong)page;                 /* 32-bit guest: vaddr fits */
    value[0] = '0';
    value[1] = 'x';
    for (i = 0; i < 8; i++) {
        value[2 + i] = hexdigits[(addr >> (28 - 4 * i)) & 0xf];
    }
    value[10] = '\0';
    if (setenv("NAC_GAL2D_MMIO", value, 1) != 0) {
        munmap(page, NAC_GAL2D_PAGE);
        trace("NAC_GAL2D_MAP state=absent reason=setenv\n");
        return 0;
    }
    g_window = (volatile nac_u32 *)page;
    trace("NAC_GAL2D_MAP state=mapped\n");
    return 1;
}

/* Preloaded into wayland.service: this runs before main() and before libGAL's
 * first lazy blit, in the very address space libGAL will read from, so no
 * exec/execve hop (which would discard the mapping) is involved. */
__attribute__((constructor)) static void nac_gal2d_map_ctor(void) {
    (void)nac_gal2d_map_init();
}
