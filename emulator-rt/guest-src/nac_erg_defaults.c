// SPDX-License-Identifier: GPL-3.0-or-later
/* Registry default fallback adapted from DrumSlayers/psa-nac-emulator,
 * cluster-media/erg/pcl_erg.c (GPL-3.0-or-later).
 * Real PCL values always take precedence; no persistence writes are made.
 * Build as an LD_PRELOAD library and provide the registry in the guest.
 * NAC_ERG_REGISTRY may override the factory path for testing/deployment.
 */
#define _GNU_SOURCE
/* Guest builds use the shipped glibc ABI without a target sysroot. */
typedef __SIZE_TYPE__ size_t;
typedef struct nac_file FILE;
extern FILE *fopen(const char *, const char *);
extern int fclose(FILE *);
extern char *fgets(char *, int, FILE *);
extern int feof(FILE *);
extern int fgetc(FILE *);
extern char *getenv(const char *);
extern size_t strlen(const char *);
extern char *strchr(const char *, int);
extern char *strstr(const char *, const char *);
extern int strncmp(const char *, const char *, size_t);
extern void *dlsym(void *, const char *);
#define EOF (-1)
#define RTLD_NEXT ((void *)-1L)

#define REGISTRY_PATH "/usr/share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv"

static int hex_digit(unsigned char c)
{
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

/* Returns the full length; copies up to cap bytes. Reject malformed records. */
static int registry_default(const char *name, unsigned char *buf, int cap)
{
    const char *path = getenv("NAC_ERG_REGISTRY");
    char line[16384];
    FILE *f;
    int result = -1;
    size_t len;
    if (!name || cap < 0 || (cap && !buf)) return -1;
    len = strlen(name);
    if (!len || strchr(name, ';') || strchr(name, '\n')) return -1;
    f = fopen(path && *path ? path : REGISTRY_PATH, "r");
    if (!f) return -1;
    while (fgets(line, sizeof line, f)) {
        char *data, *end;
        size_t n, i;
        int valid = 1;
        /* Skip incomplete lines instead of treating a continuation as a row. */
        if (!strchr(line, '\n') && !feof(f)) {
            int c; while ((c = fgetc(f)) != '\n' && c != EOF) {}
            continue;
        }
        if (strncmp(line, "1;", 2) || strlen(line) < len + 3 ||
            strncmp(line + 2, name, len) || line[2 + len] != ';') continue;
        data = strstr(line + 2 + len, "\"data\":\"");
        if (!data || !(end = strchr(data += 8, '"'))) break;
        n = (size_t)(end - data);
        if (!n || (n & 1)) break;
        for (i = 0; i < n; i++) if (hex_digit((unsigned char)data[i]) < 0) valid = 0;
        if (!valid) break;
        n /= 2;
        for (i = 0; i < n && i < (size_t)cap; i++)
            buf[i] = (unsigned char)((hex_digit(data[2*i]) << 4) | hex_digit(data[2*i+1]));
        result = (int)n;
        break;
    }
    fclose(f);
    return result;
}

#ifndef NAC_ERG_DEFAULTS_NO_PRELOAD
int pclKeyReadData(unsigned db, const char *name, unsigned user, unsigned seat,
                   void *buf, unsigned size)
{
    typedef int (*read_fn)(unsigned, const char *, unsigned, unsigned, void *, unsigned);
    read_fn real = (read_fn)dlsym(RTLD_NEXT, "pclKeyReadData");
    int n = real ? real(db, name, user, seat, buf, size) : -1;
    int fallback;
    if (n >= 0 || !size || size > 2147483647U) return n;
    fallback = registry_default(name, buf, (int)size);
    return fallback < 0 ? n : (fallback < (int)size ? fallback : (int)size);
}

int pclKeyGetSize(unsigned db, const char *name, unsigned user, unsigned seat)
{
    typedef int (*size_fn)(unsigned, const char *, unsigned, unsigned);
    size_fn real = (size_fn)dlsym(RTLD_NEXT, "pclKeyGetSize");
    int n = real ? real(db, name, user, seat) : -1;
    int fallback;
    if (n >= 0) return n;
    fallback = registry_default(name, 0, 0);
    return fallback < 0 ? n : fallback;
}
#endif
