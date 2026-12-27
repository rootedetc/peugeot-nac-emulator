/*
 * nac_jukebox_count.c - read-only row counter for the shipped MMS jukebox DB.
 *
 * The stock rootfs ships no sqlite3 CLI, but it does ship libsqlite3.so.0
 * (libcas-mms.so links it). Resolve the API via dlopen at runtime so the build
 * does not need the proprietary rootfs library and the observer never writes
 * the database: SQLITE_OPEN_READONLY plus a SQLite-magic precheck.
 *
 * Guest build: -nostdlib + raw _start + lazy ld.lld linking against the
 * shipped glibc 2.18 (the same recipe as cwh_capture). A zig-cc BIND_NOW
 * executable segfaults in this guest's ld.so. The same source also builds on
 * the host (NAC_JUKEBOX_HOST) for offline unit tests.
 *
 * Output (stdout):
 *   rows=<class 0x100 count> total=<all basic_track_data rows> class=0x100
 *   source=db path=<db>
 *   track=<id> class=0x<hex> filename=<name>     (bounded, NAC_JUKEBOX_TRACK_LIST)
 * On failure:
 *   rows=no-data class=0x100 source=db path=<db> reason=<code>
 */
#ifdef NAC_JUKEBOX_HOST
#include <dlfcn.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#else
typedef unsigned long size_t;
typedef long ssize_t;
typedef struct _IO_FILE FILE;
extern FILE *stdout;
extern int open(const char *, int, ...);
extern ssize_t read(int, void *, size_t);
extern int close(int);
extern int printf(const char *, ...);
extern int snprintf(char *, size_t, const char *, ...);
extern int fflush(FILE *);
extern char *getenv(const char *);
extern int strcmp(const char *, const char *);
extern int memcmp(const void *, const void *, size_t);
extern void *dlopen(const char *, int);
extern void *dlsym(void *, const char *);
extern int dlclose(void *);
extern int main(int, char **);
#endif

#define SQLITE_OPEN_READONLY 0x00000001
#define RTLD_NOW_FLAG 2
#ifndef O_RDONLY
#define O_RDONLY 0
#endif
#define SQLITE_MAGIC "SQLite format 3"

typedef struct sqlite3 sqlite3;
typedef struct sqlite3_stmt sqlite3_stmt;
typedef int (*open_v2_fn)(const char *, sqlite3 **, int, const char *);
typedef int (*close_fn)(sqlite3 *);
typedef int (*prepare_v2_fn)(sqlite3 *, const char *, int, sqlite3_stmt **,
                             const char **);
typedef int (*step_fn)(sqlite3_stmt *);
typedef long long (*column_int64_fn)(sqlite3_stmt *, int);
typedef const unsigned char *(*column_text_fn)(sqlite3_stmt *, int);
typedef int (*finalize_fn)(sqlite3_stmt *);

static int db_is_sqlite(const char *path)
{
    unsigned char magic[16];
    int fd = open(path, O_RDONLY);
    if (fd < 0)
        return -1;
    ssize_t n = read(fd, magic, sizeof(magic));
    close(fd);
    if (n != (ssize_t)sizeof(magic))
        return 0;
    return memcmp(magic, SQLITE_MAGIC, sizeof(magic) - 1) == 0 ? 1 : 0;
}

static int query_count(sqlite3 *db, prepare_v2_fn prepare_v2, step_fn step,
                       column_int64_fn column_int64, finalize_fn finalize,
                       const char *sql, long long *out)
{
    sqlite3_stmt *stmt = 0;
    if (prepare_v2(db, sql, -1, &stmt, 0) != 0 || stmt == 0)
        return -1;
    if (step(stmt) != 100) { /* SQLITE_ROW */
        finalize(stmt);
        return -1;
    }
    *out = column_int64(stmt, 0);
    finalize(stmt);
    return 0;
}

static void list_tracks(sqlite3 *db, prepare_v2_fn prepare_v2, step_fn step,
                        column_int64_fn column_int64, column_text_fn column_text,
                        finalize_fn finalize, int limit)
{
    char sql[192];
    sqlite3_stmt *stmt = 0;
    int n = 0;
    if (limit < 1)
        limit = 1;
    if (limit > 64)
        limit = 64;
    snprintf(sql, sizeof sql,
             "SELECT track_id,class,COALESCE(filename,'') FROM basic_track_data "
             "ORDER BY track_id LIMIT %d", limit);
    if (prepare_v2(db, sql, -1, &stmt, 0) != 0 || stmt == 0)
        return;
    while (step(stmt) == 100) { /* SQLITE_ROW */
        long long id = column_int64(stmt, 0);
        long long cls = column_int64(stmt, 1);
        const unsigned char *name = column_text(stmt, 2);
        printf("track=%lld class=0x%llx filename=%s\n", id, cls,
               name ? (const char *)name : "");
        if (++n >= limit)
            break;
    }
    finalize(stmt);
}

static int parse_int(const char *s, int fallback)
{
    int v = 0, i = 0;
    if (!s || !*s)
        return fallback;
    for (; s[i]; i++) {
        if (s[i] < '0' || s[i] > '9')
            return fallback;
        v = v * 10 + (s[i] - '0');
        if (v > 64)
            return 64;
    }
    return v;
}

int main(int argc, char **argv)
{
    const char *lib = getenv("NAC_SQLITE3_LIB");
    const char *db_path = 0;
    int list_limit = parse_int(getenv("NAC_JUKEBOX_TRACK_LIST"), 8);
    int i;
    for (i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--lib") == 0 && i + 1 < argc) {
            lib = argv[++i];
        } else if (strcmp(argv[i], "--list") == 0 && i + 1 < argc) {
            list_limit = parse_int(argv[++i], list_limit);
        } else if (argv[i][0] != '-') {
            db_path = argv[i];
        }
    }
    if (!lib || !*lib)
        lib = "/usr/lib/libsqlite3.so.0";
    if (!db_path) {
        printf("usage: %s [--lib PATH] [--list N] <jukebox.db>\n", argv[0]);
        return 2;
    }

    int magic = db_is_sqlite(db_path);
    if (magic < 0) {
        printf("rows=no-data class=0x100 source=db path=%s reason=open-failed\n",
               db_path);
        return 1;
    }
    if (magic == 0) {
        printf("rows=no-data class=0x100 source=db path=%s reason=not-sqlite\n",
               db_path);
        return 1;
    }

    void *handle = dlopen(lib, RTLD_NOW_FLAG);
    if (!handle) {
        printf("rows=no-data class=0x100 source=db path=%s reason=no-sqlite-lib\n",
               db_path);
        return 1;
    }
    open_v2_fn open_v2 = (open_v2_fn)dlsym(handle, "sqlite3_open_v2");
    close_fn close_db = (close_fn)dlsym(handle, "sqlite3_close");
    prepare_v2_fn prepare_v2 =
        (prepare_v2_fn)dlsym(handle, "sqlite3_prepare_v2");
    step_fn step = (step_fn)dlsym(handle, "sqlite3_step");
    column_int64_fn column_int64 =
        (column_int64_fn)dlsym(handle, "sqlite3_column_int64");
    column_text_fn column_text =
        (column_text_fn)dlsym(handle, "sqlite3_column_text");
    finalize_fn finalize = (finalize_fn)dlsym(handle, "sqlite3_finalize");
    if (!open_v2 || !close_db || !prepare_v2 || !step || !column_int64 ||
        !column_text || !finalize) {
        dlclose(handle);
        printf("rows=no-data class=0x100 source=db path=%s reason=no-symbol\n",
               db_path);
        return 1;
    }

    sqlite3 *db = 0;
    if (open_v2(db_path, &db, SQLITE_OPEN_READONLY, 0) != 0 || db == 0) {
        if (db && close_db)
            close_db(db);
        dlclose(handle);
        printf("rows=no-data class=0x100 source=db path=%s reason=open-failed\n",
               db_path);
        return 1;
    }

    long long total = 0;
    long long rows = 0;
    int rc_total = query_count(db, prepare_v2, step, column_int64, finalize,
                               "SELECT COUNT(*) FROM basic_track_data", &total);
    int rc_rows = rc_total;
    if (rc_total == 0)
        rc_rows = query_count(
            db, prepare_v2, step, column_int64, finalize,
            "SELECT COUNT(*) FROM basic_track_data WHERE (class & 256) != 0",
            &rows);

    if (rc_rows != 0) {
        close_db(db);
        dlclose(handle);
        printf("rows=no-data class=0x100 source=db path=%s reason=%s\n", db_path,
               rc_total ? "no-track-table" : "query-failed");
        return 1;
    }
    printf("rows=%lld total=%lld class=0x100 source=db path=%s\n", rows, total,
           db_path);
    list_tracks(db, prepare_v2, step, column_int64, column_text, finalize,
                list_limit);
    close_db(db);
    dlclose(handle);
    return 0;
}

#ifndef NAC_JUKEBOX_HOST
/*
 * Same raw-entry recipe as cwh_capture.c: this guest's ld.so faults before
 * __libc_start_main, so read argc/argv from the kernel stack, call main
 * through a PC-relative address, flush stdio, then leave through exit_group.
 */
__asm__(
    ".arm\n"
    ".global _start\n"
    "_start:\n"
    "pop {r0}\n"             /* argc = [sp] */
    "mov r1, sp\n"           /* argv = sp+4 */
    "bic sp, sp, #7\n"       /* AAPCS 8-byte stack alignment */
    "8:\n"
    "adr r3, 8b\n"
    "ldr r12, =main-8b\n"
    "add r3, r3, r12\n"
    "blx r3\n"
    "mov r4, r0\n"
    "mov r0, #0\n"
    "bl fflush\n"            /* printf is fully buffered when stdout is a pipe */
    "mov r0, r4\n"
    "mov r7, #248\n"         /* __NR_exit_group */
    "svc #0\n"
    ".ltorg\n");
#endif
