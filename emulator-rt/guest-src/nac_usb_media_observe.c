/*
 * nac_usb_media_observe.c — read-only classifier for the stock USB MSC path.
 *
 * AUDIO_0009 binds AudioApi.audioSources.usb1.{available,enabled}. usb1 is
 * marked available at Audio HMI init; usb1.enabled follows
 * HMIBusinessModel source index 4, which Media CAudioSourceAdapter raises
 * only after MMS ListDevices reports a USB MSC device (type 0x402). The
 * emulator jukebox path registers type 0x201 INTERNAL / uuid "jukebox",
 * which never enables usb1.
 *
 * This helper never mounts, never starts a player, and never writes a DB.
 * It classifies:
 *   - /proc/mounts vfat rows under /media/<FS_UUID>
 *   - dbus-send ListDevices text (type 0x402 MSC vs 0x201 INTERNAL)
 *
 * Guest build: -nostdlib + raw _start + lazy ld.lld against shipped glibc
 * 2.18, same recipe as nac_jukebox_count.c. Host tests define
 * NAC_USB_MEDIA_HOST and compile with the host compiler.
 *
 * Usage:
 *   nac-usb-media-observe mounts <mounts-file>
 *   nac-usb-media-observe devices <listdevices-file>
 *   nac-usb-media-observe classify <mounts-file> <listdevices-file>
 */
#ifdef NAC_USB_MEDIA_HOST
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#else
typedef unsigned long size_t;
typedef long ssize_t;
typedef struct _IO_FILE FILE;
extern FILE *stdin;
extern FILE *stdout;
extern int printf(const char *, ...);
extern int fflush(FILE *);
extern FILE *fopen(const char *, const char *);
extern char *fgets(char *, int, FILE *);
extern int fclose(FILE *);
extern int strcmp(const char *, const char *);
extern int strncmp(const char *, const char *, size_t);
extern size_t strlen(const char *);
extern char *strstr(const char *, const char *);
extern char *strchr(const char *, int);
extern void *memcpy(void *, const void *, size_t);
extern int atoi(const char *);
extern int main(int, char **);
#endif

#define LINE_MAX_LEN 1024
#define TOKEN_MAX 256
#define DEVTYPE_INTERNAL 0x201
#define DEVTYPE_USB_CLASS 0x400
#define DEVTYPE_MSC 0x402
#define DEVTYPE_MMC 0x403

static int sscanf_mount(const char *line, char *dev, char *mp, char *fs);

static int starts_with(const char *s, const char *prefix)
{
    size_t n = strlen(prefix);
    return strncmp(s, prefix, n) == 0;
}

static int is_jukebox_mount(const char *mp)
{
    return strcmp(mp, "/media/datastore_rw/jukebox") == 0 ||
           strcmp(mp, "/media/nac-jukebox") == 0 ||
           strcmp(mp, "/media/jukebox") == 0;
}

static int is_stock_usb_mount(const char *mp)
{
    /* Stock 50-mount-usb.rules: /media/<ID_FS_UUID> or /media/usb-<dev>. */
    if (!starts_with(mp, "/media/"))
        return 0;
    if (is_jukebox_mount(mp))
        return 0;
    if (starts_with(mp, "/media/datastore") || starts_with(mp, "/media/nav"))
        return 0;
    /* Reject nested paths: stock UUID mounts are one component under /media. */
    if (strchr(mp + 7, '/'))
        return 0;
    return mp[7] != '\0';
}

static void uuid_from_mount(const char *mp, char *out, size_t out_len)
{
    const char *name = mp + 7;
    size_t n = strlen(name);
    if (n + 1 > out_len)
        n = out_len - 1;
    memcpy(out, name, n);
    out[n] = '\0';
}

static int classify_mounts(const char *path)
{
    FILE *fp = fopen(path, "r");
    char line[LINE_MAX_LEN];
    int found = 0;

    if (!fp) {
        printf("NAC_USB_MEDIA_MOUNT state=missing path=%s\n", path);
        return 1;
    }
    while (fgets(line, (int)sizeof line, fp)) {
        char dev[TOKEN_MAX], mp[TOKEN_MAX], fs[TOKEN_MAX];
        char uuid[TOKEN_MAX];
        if (sscanf_mount(line, dev, mp, fs) != 0)
            continue;
        if (strcmp(fs, "vfat") != 0)
            continue;
        if (!is_stock_usb_mount(mp)) {
            if (is_jukebox_mount(mp))
                printf("NAC_USB_MEDIA_MOUNT state=jukebox-alias device=%s mount=%s fs=%s\n",
                       dev, mp, fs);
            continue;
        }
        uuid_from_mount(mp, uuid, sizeof uuid);
        printf("NAC_USB_MEDIA_MOUNT state=stock-udev device=%s mount=%s uuid=%s fs=%s\n",
               dev, mp, uuid, fs);
        found = 1;
    }
    fclose(fp);
    if (!found) {
        printf("NAC_USB_MEDIA_MOUNT state=absent path=%s\n", path);
        return 1;
    }
    return 0;
}

/* Parse "dev mount fstype ..." without pulling sscanf into the guest build
 * more than needed. Host and guest both have sscanf via libc when hosted;
 * the guest -nostdlib build still links libc.so.6, so sscanf is available
 * there too. Declare it only for the freestanding guest path. */
#ifndef NAC_USB_MEDIA_HOST
extern int sscanf(const char *, const char *, ...);
#endif

static int sscanf_mount(const char *line, char *dev, char *mp, char *fs)
{
    if (sscanf(line, "%255s %255s %255s", dev, mp, fs) != 3)
        return -1;
    return 0;
}

static int parse_int_token(const char *line, int *out)
{
    const char *p = line;
    while (*p == ' ' || *p == '\t')
        p++;
    if (starts_with(p, "int32 "))
        p += 6;
    else if (starts_with(p, "uint32 "))
        p += 7;
    else
        return -1;
    *out = atoi(p);
    return 0;
}

static int parse_string_token(const char *line, char *out, size_t out_len)
{
    const char *p = line;
    const char *q;
    size_t n;
    while (*p == ' ' || *p == '\t')
        p++;
    if (!starts_with(p, "string "))
        return -1;
    p += 7;
    if (*p != '"')
        return -1;
    p++;
    q = strchr(p, '"');
    if (!q)
        return -1;
    n = (size_t)(q - p);
    if (n + 1 > out_len)
        n = out_len - 1;
    memcpy(out, p, n);
    out[n] = '\0';
    return 0;
}

static const char *type_name(int type_id)
{
    switch (type_id) {
    case DEVTYPE_INTERNAL:
        return "INTERNAL";
    case DEVTYPE_USB_CLASS:
        return "USB_CLASS";
    case DEVTYPE_MSC:
        return "MSC";
    case DEVTYPE_MMC:
        return "MMC";
    default:
        return "OTHER";
    }
}

static int classify_devices(const char *path)
{
    FILE *fp = fopen(path, "r");
    char line[LINE_MAX_LEN];
    char strings[4][TOKEN_MAX];
    int nstrings = 0;
    int type_id = -1;
    int in_struct = 0;
    int saw_msc = 0;
    int saw_internal = 0;
    int saw_any = 0;

    if (!fp) {
        printf("NAC_USB_MEDIA_LIST state=missing path=%s\n", path);
        return 1;
    }
    while (fgets(line, (int)sizeof line, fp)) {
        char text[TOKEN_MAX];
        int value;
        if (strstr(line, "NoDevicesConnected")) {
            printf("NAC_USB_MEDIA_LIST state=no-devices path=%s\n", path);
            fclose(fp);
            return 1;
        }
        if (strstr(line, "struct {")) {
            in_struct = 1;
            nstrings = 0;
            type_id = -1;
            continue;
        }
        if (!in_struct)
            continue;
        if (parse_string_token(line, text, sizeof text) == 0) {
            if (nstrings < 4) {
                memcpy(strings[nstrings], text, strlen(text) + 1);
                nstrings++;
            }
            continue;
        }
        if (type_id < 0 && parse_int_token(line, &value) == 0) {
            type_id = value;
            continue;
        }
        if (strchr(line, '}')) {
            const char *uuid = nstrings >= 2 ? strings[1] : "";
            const char *name = nstrings >= 1 ? strings[0] : "";
            printf("NAC_USB_MEDIA_DEVICE uuid=%s name=%s type=%s type_id=%d\n",
                   uuid, name, type_name(type_id), type_id);
            saw_any = 1;
            if (type_id == DEVTYPE_MSC)
                saw_msc = 1;
            if (type_id == DEVTYPE_INTERNAL)
                saw_internal = 1;
            in_struct = 0;
        }
    }
    fclose(fp);
    if (!saw_any) {
        printf("NAC_USB_MEDIA_LIST state=empty path=%s\n", path);
        return 1;
    }
    if (saw_msc) {
        printf("NAC_USB_MEDIA_LIST state=msc path=%s usb1_source=1\n", path);
        return 0;
    }
    if (saw_internal) {
        printf("NAC_USB_MEDIA_LIST state=jukebox-only path=%s usb1_source=0\n",
               path);
        return 1;
    }
    printf("NAC_USB_MEDIA_LIST state=no-msc path=%s usb1_source=0\n", path);
    return 1;
}

int main(int argc, char **argv)
{
    int rc;
    if (argc < 3) {
        printf("usage: nac-usb-media-observe mounts|devices|classify ...\n");
        return 2;
    }
    if (strcmp(argv[1], "mounts") == 0)
        rc = classify_mounts(argv[2]);
    else if (strcmp(argv[1], "devices") == 0)
        rc = classify_devices(argv[2]);
    else if (strcmp(argv[1], "classify") == 0) {
        int mount_rc;
        int list_rc;
        if (argc < 4) {
            printf("usage: nac-usb-media-observe classify <mounts> <listdevices>\n");
            return 2;
        }
        mount_rc = classify_mounts(argv[2]);
        list_rc = classify_devices(argv[3]);
        if (mount_rc == 0 && list_rc == 0) {
            printf("NAC_USB_MEDIA_READY usb1=1 reason=msc-listed\n");
            rc = 0;
        } else {
            printf("NAC_USB_MEDIA_READY usb1=0 reason=%s\n",
                   mount_rc ? "no-stock-usb-mount" : "no-msc-device");
            rc = 1;
        }
    } else {
        printf("usage: nac-usb-media-observe mounts|devices|classify ...\n");
        rc = 2;
    }
    fflush(stdout);
    return rc;
}

#ifndef NAC_USB_MEDIA_HOST
__asm__(
    ".arm\n"
    ".global _start\n"
    "_start:\n"
    "pop {r0}\n"
    "mov r1, sp\n"
    "bic sp, sp, #7\n"
    "8:\n"
    "adr r3, 8b\n"
    "ldr r12, =main-8b\n"
    "add r3, r3, r12\n"
    "blx r3\n"
    "mov r4, r0\n"
    "mov r0, #0\n"
    "bl fflush\n"
    "mov r0, r4\n"
    "mov r7, #248\n"
    "svc #0\n"
    ".ltorg\n");
#endif
