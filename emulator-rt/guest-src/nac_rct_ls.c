/*
 * nac_rct_ls.c - read-only lister for a PCL resource-table (RCT) SQLite file.
 *
 * Why: the profile-name lane (and the older -32 chain) hinge on ONE question
 * the guest could not answer before: is the key a ROW of the RCT the
 * persistence client actually opens for this application? The library resolves
 * that file at runtime (get_db_context -> persistence administrator for the
 * unit), and `sqlite3` is not in the guest rootfs, so this helper parses the
 * file directly, with the documented layout only:
 *
 *   header (100 B)      "SQLite format 3\0"; page size at offset 16.
 *   page 1              100-byte header + the sqlite_master b-tree root
 *                       (sqlite_master's root page is ALWAYS 1, i.e. page 1
 *                       itself; its header starts 100 bytes into the file and
 *                       carries leaf type 0x0d with 1-byte cell pointers).
 *                       sqlite_master rows are 5 columns:
 *                       type, name, tbl_name, rootpage, sql.
 *   b-tree traversal    page types 0x05 interior (n cells, each a 4-byte child
 *                       page + separator key, rightmost child at header+8) and
 *                       0x0d leaf (n cell pointers at 8..).
 *   table leaf cell     varint payload-len, varint rowid, record.
 *   record              varint header-len, serial types, then values:
 *                       serial 0 NULL, 1..6 ints (1,2,3,4,6,8 bytes),
 *                       7 float(8), 8 int 0, 9 int 1, >=13 text/blob
 *                       of (n-13)/2 bytes.
 *
 * For every table whose SQL declares the persistence stack's LocalDB shape
 * (ResourceID TEXT PRIMARY KEY, DataSize INTEGER, Data BLOB - perscommon
 * executes exactly "CREATE TABLE IF NOT EXISTS LocalDB (ResourceID TEXT
 * PRIMARY KEY, DataSize INTEGER, Data BLOB)") it walks that table's tree and
 * reports each row, then answers the requested keys:
 *
 *   NAC_RCT_LS_MASTER name=<t> root=<page>   (from sqlite_master)
 *   NAC_RCT_LS file=<path> table=<t> root=<page> rows=<n> truncated=<0|1>
 *   NAC_RCT_LS_ROW id=<resource> size=<DataSize> blob=<blob bytes>
 *   NAC_RCT_LS_KEY id=<resource> found=1|0 size=.. blob=.. maxsize=.. policy=..
 *   NAC_RCT_LS_KEY id=<resource> found=0
 *
 * `found` is RCT membership only - it never claims a PCL result.
 *
 * Read-only: opens the file read-only, never writes, never allocates a DB.
 * Usage: nac-rct-ls <rct-file> [key ...]
 * vehicle_tested=false, installable=false.
 */
extern int open(const char *, int);
extern int read(int, void *, unsigned int);
extern int close(int);
extern int lseek(int, int, int);
extern int fprintf(void *, const char *, ...);
extern void *stderr;

#define MAXTEXT 160
#define MAXROWS 256
#define MAXTABLES 8
#define WALK_MAX 4000
#define WALK_DEPTH 8

typedef struct {
    char *p;
    int len;
} Blob;

static unsigned char pagebuf[65536];
static unsigned char pagebuf2[65536];

static int tables_roots[MAXTABLES];
static char tables_sql[MAXTABLES][MAXTEXT];
static char tables_name[MAXTABLES][MAXTEXT];
static int ntables;

/* LocalDB rows, as (id, DataSize, Data) copies out of the page they live in */
static char rows_id[MAXROWS][MAXTEXT];
static int rows_size[MAXROWS];
static unsigned char rows_blob[MAXROWS][256];
static int rows_blob_len[MAXROWS];
static int nrows;
static int rows_truncated;

/* BSS is not guaranteed zeroed for a loader that enters the first function
 * (there is no crt to run, so the ELF entry must be a real entry point that
 * libc can take over). Everything is therefore initialised explicitly; the
 * analysis state lives in one small struct so this is one memset. */
static void clear_graph(void)
{
    int i;
    ntables = 0;
    nrows = 0;
    rows_truncated = 0;
    for (i = 0; i < MAXTABLES; i++) {
        tables_roots[i] = 0;
        tables_name[i][0] = 0;
        tables_sql[i][0] = 0;
    }
    for (i = 0; i < MAXROWS; i++) {
        rows_id[i][0] = 0;
        rows_size[i] = 0;
        rows_blob_len[i] = 0;
    }
}

static unsigned int get4(const unsigned char *p)
{
    return ((unsigned int)p[0] << 24) | ((unsigned int)p[1] << 16) |
           ((unsigned int)p[2] << 8) | (unsigned int)p[3];
}

static unsigned int get2(const unsigned char *p)
{
    return ((unsigned int)p[0] << 8) | (unsigned int)p[1];
}

static unsigned int varint(const unsigned char *p, unsigned int *len)
{
    unsigned int v = 0;
    unsigned int i;
    for (i = 0; i < 9; i++) {
        if (i == 8) {
            v = (v << 8) | p[i];
            *len = 9;
            return v;
        }
        v = (v << 7) | (unsigned int)(p[i] & 0x7f);
        if (!(p[i] & 0x80)) {
            *len = i + 1;
            return v;
        }
    }
    *len = 9;
    return v;
}

static int streq(const char *a, const char *b)
{
    while (*a && *a == *b) {
        a++;
        b++;
    }
    return (unsigned char)*a == (unsigned char)*b;
}

static int contains(const char *hay, const char *needle)
{
    const char *h;
    for (h = hay; *h; h++) {
        const char *a = h;
        const char *b = needle;
        while (*a && *b && *a == *b) {
            a++;
            b++;
        }
        if (!*b) return 1;
    }
    return 0;
}

/* Read exactly `want` bytes at offset `off`: a text read() would stop at the
 * first NUL inside a SQLite page. */
static int read_at(int fd, unsigned char *dst, int want, int off)
{
    int got = 0;
    if (lseek(fd, off, 0) < 0) return -1;
    while (got < want) {
        int r = read(fd, dst + got, (unsigned int)(want - got));
        if (r <= 0) return got;
        got += r;
    }
    return got;
}

static void copy_text(const unsigned char *p, int n, char *dst, int cap)
{
    int i;
    if (n > cap - 1) n = cap - 1;
    if (n < 0) n = 0;
    for (i = 0; i < n; i++) dst[i] = (char)p[i];
    dst[n] = 0;
}

/* One record -> up to `dim` (type, pointer, length) values. */
static int record_values(const unsigned char *rec, int reclen, Blob *out, int dim)
{
    unsigned int hl, l, i;
    const unsigned char *hdrs;
    const unsigned char *body;
    int serial[16];
    int nserial = 0;
    const unsigned char *p;
    int k;

    if (reclen <= 0) return -1;
    hl = varint(rec, &l);
    if (hl < l || (int)hl > reclen) return -1;
    hdrs = rec + l;
    body = rec + hl;
    p = hdrs;
    while (p < body && nserial < 16) {
        unsigned int v = varint(p, &l);
        serial[nserial++] = (int)v;
        p += l;
    }
    for (k = 0; k < nserial && k < dim; k++) {
        int t = serial[k];
        int bytes;
        if (t == 0) bytes = 0;
        else if (t >= 1 && t <= 4) bytes = t;
        else if (t == 5) bytes = 6;
        else if (t == 6 || t == 7) bytes = 8;
        else if (t == 8 || t == 9) bytes = 0;
        else if (t >= 12) bytes = (t - 12) / 2;
        else bytes = 0;
        if (body + bytes > rec + reclen) return -1;
        out[k].p = (char *)body;
        out[k].len = t >= 13 ? bytes : -t;   /* negative = integer/NULL marker */
        if (t >= 1 && t <= 4 && bytes <= 4) {
            /* not needed as a value; keep the raw pointer only */
        }
        body += bytes;
    }
    return nserial;
}

static int blob_int(const Blob *b)
{
    const unsigned char *p = (const unsigned char *)b->p;
    int n = -b->len;
    unsigned int v = 0;
    int i;
    for (i = 0; i < n && i < 4; i++) v = (v << 8) | p[i];
    return (int)v;
}

/* Walk one b-tree (table or index) and hand every table leaf row to `on_row`. */
typedef void (*RowFn)(const unsigned char *rec, int reclen);

static int walk(int fd, int pageno, int pagesize, int depth, int *budget,
                RowFn on_row)
{
    unsigned char *page = pagebuf2;
    int type;
    int ncells, i;
    if (depth > WALK_DEPTH || pageno < 1 || *budget <= 0) return -1;
    if (read_at(fd, page, pagesize, (pageno - 1) * pagesize) != pagesize) return -1;
    type = page[0];
    if (type == 0x05) {
        ncells = (int)get2(page + 3);
        for (i = 0; i < ncells; i++) {
            /* interior cell pointer array starts after the 12-byte header */
            int off = (int)get2(page + 12 + 2 * i);
            if (off <= 0 || off + 4 > pagesize) return -1;
            if (walk(fd, (int)get4(page + off), pagesize, depth + 1, budget, on_row) != 0)
                return -1;
        }
        return walk(fd, (int)get4(page + 8), pagesize, depth + 1, budget, on_row);
    }
    if (type != 0x0d) {
        /* 0x0a/0x02 = index leaf/interior: no table rows here */
        if (depth == 0 && (type == 0x0a || type == 0x02)) return 0;
        return depth == 0 ? -1 : 0;
    }
    ncells = (int)get2(page + 3);
    for (i = 0; i < ncells && *budget > 0; i++) {
        int off = (int)get2(page + 8 + 2 * i);
        unsigned int l, rl, payload;
        const unsigned char *cell;
        if (off <= 0 || off >= pagesize) return -1;
        cell = page + off;
        payload = varint(cell, &l);
        if (payload == 0) return -1;
        cell += l;
        (void)varint(cell, &rl);                 /* rowid */
        cell += rl;
        /* A row that spills to overflow pages is skipped rather than misread:
         * an RCT key row (212-byte definition + short id) never does. */
        if (cell < page + off || payload > (unsigned int)(pagesize - (cell - page))) {
            (*budget)--;
            continue;
        }
        if (on_row) on_row(cell, (int)payload);
        (*budget)--;
    }
    return 0;
}

static void localdb_row(const unsigned char *rec, int reclen)
{
    Blob v[4];
    int n = record_values(rec, reclen, v, 4);
    int i;
    if (n < 3) return;
    if (nrows >= MAXROWS) {
        rows_truncated = 1;
        return;
    }
    if (v[0].len < 0) return;                    /* ResourceID must be TEXT */
    copy_text((const unsigned char *)v[0].p, v[0].len, rows_id[nrows], MAXTEXT);
    rows_size[nrows] = v[1].len >= 0 ? -1 : blob_int(&v[1]);
    rows_blob_len[nrows] = v[2].len >= 0 ? v[2].len : 0;
    if (rows_blob_len[nrows] > (int)sizeof(rows_blob[0]))
        rows_blob_len[nrows] = (int)sizeof(rows_blob[0]);
    for (i = 0; i < rows_blob_len[nrows]; i++) rows_blob[nrows][i] = (unsigned char)v[2].p[i];
    nrows++;
}

/* max_size is an UNSIGNED int at offset 16 of PersistenceConfigurationKey_s
 * (tools/make_rct_fixture.py packs "<iiiii", so a 4096 here is 0x00001000 but
 * a large declared size would print negative as int). */
static unsigned int _cfg_size(const unsigned char *b, int len, int off)
{
    if (len < off + 4) return 0u;
    return get4(b + off);
}

/* Schema scan: the sqlite_master records in page 1.
 *
 * In every fixture RCT the page-1 header's "first free block" field holds the
 * freeblock START (0x0ff8 = the cell pointer array of 2 entries, start 0, at
 * 0x0ff8+2*...), so the pointer array bytes land inside freeblock content
 * instead of being a clean 8-byte header. sqlite3 follows the freeblock chain;
 * this helper only needs the table roots, so it scans the schema area of page
 * 1 record-by-record and accepts the offsets that decode to a complete
 * sqlite_master row. A master tree that yields NO row is reported as such
 * (`master_type`) and never guessed. */
static int scan_master(unsigned char *page, int pagesize)
{
    int pos;
    for (pos = 8; pos < pagesize - 8; pos++) {
        Blob v[5];
        int n;
        if (ntables >= MAXTABLES) return 0;
        n = record_values(page + pos, pagesize - pos, v, 5);
        if (n < 5) continue;
        if (v[0].len != 5 || v[0].p[0] != 't') continue;      /* "table" */
        if (v[1].len <= 0 || v[1].len >= MAXTEXT) continue;
        if (v[3].len >= 0) continue;                          /* rootpage int */
        if (v[4].len <= 0) continue;                          /* sql text */
        if (blob_int(&v[3]) < 1) continue;
        copy_text((const unsigned char *)v[1].p, v[1].len, tables_name[ntables], MAXTEXT);
        copy_text((const unsigned char *)v[4].p, v[4].len, tables_sql[ntables], MAXTEXT);
        tables_roots[ntables] = blob_int(&v[3]);
        fprintf(stderr, "NAC_RCT_LS_MASTER name=%s root=%d\n",
                tables_name[ntables], tables_roots[ntables]);
        ntables++;
    }
    return ntables;
}

int main(int argc, char **argv)
{
    int fd;
    int pagesize;
    int budget;
    int kv;
    int i, t;

    clear_graph();   /* no crt: never trust zeroed BSS */
    if (argc < 2) {
        fprintf(stderr, "NAC_RCT_LS_USAGE nac-rct-ls <file> [key ...]\n");
        return 2;
    }
    fd = open(argv[1], 0);
    if (fd < 0) {
        fprintf(stderr, "NAC_RCT_LS file=%s open=FAIL\n", argv[1]);
        return 1;
    }
    if (read_at(fd, pagebuf, 100, 0) != 100 ||
        !(pagebuf[0] == 'S' && pagebuf[1] == 'Q' && pagebuf[2] == 'L' &&
          pagebuf[3] == 'i')) {
        close(fd);
        fprintf(stderr, "NAC_RCT_LS file=%s not_sqlite=1\n", argv[1]);
        return 1;
    }
    pagesize = (int)get2(pagebuf + 16);
    if (pagesize == 1) pagesize = 65536;
    if (pagesize < 512 || pagesize > (int)sizeof(pagebuf)) {
        close(fd);
        fprintf(stderr, "NAC_RCT_LS file=%s pagesize=%d bad_layout=1\n",
                argv[1], pagesize);
        return 1;
    }
    /* page 1: 100 header bytes + the schema b-tree */
    if (read_at(fd, pagebuf, pagesize, 0) != pagesize) {
        close(fd);
        fprintf(stderr, "NAC_RCT_LS file=%s page1=FAIL\n", argv[1]);
        return 1;
    }
    if (scan_master(pagebuf, pagesize) == 0) {
        close(fd);
        fprintf(stderr, "NAC_RCT_LS file=%s master_type=0x%02x master=UNPARSED\n",
                argv[1], pagebuf[100]);
        return 1;
    }
    for (t = 0; t < ntables; t++) {
        if (!contains(tables_name[t], "LocalDB") &&
            !(contains(tables_sql[t], "ResourceID") && contains(tables_sql[t], "DataSize")))
            continue;
        budget = WALK_MAX;
        nrows = 0;
        rows_truncated = 0;
        if (walk(fd, tables_roots[t], pagesize, 0, &budget, localdb_row) != 0) {
            close(fd);
            fprintf(stderr, "NAC_RCT_LS file=%s table=%s walk=FAIL\n",
                    argv[1], tables_name[t]);
            return 1;
        }
        fprintf(stderr, "NAC_RCT_LS file=%s table=%s root=%d rows=%d truncated=%d\n",
                argv[1], tables_name[t], tables_roots[t], nrows, rows_truncated);
        for (i = 0; i < nrows && i < 24; i++)
            fprintf(stderr, "NAC_RCT_LS_ROW id=%s size=%d blob=%d\n",
                    rows_id[i], rows_size[i], rows_blob_len[i]);
        for (kv = 2; kv < argc; kv++) {
            int found = 0;
            for (i = 0; i < nrows; i++) {
                if (streq(rows_id[i], argv[kv])) {
                    fprintf(stderr,
                            "NAC_RCT_LS_KEY id=%s found=1 size=%d blob=%d maxsize=%u policy=%d storage=%d type=%d permission=%d\n",
                            argv[kv], rows_size[i], rows_blob_len[i],
                            _cfg_size(&rows_blob[i][0], rows_blob_len[i], 16),
                            rows_blob_len[i] >= 4 ? (int)get4(rows_blob[i]) : -1,
                            rows_blob_len[i] >= 8 ? (int)get4(rows_blob[i] + 4) : -1,
                            rows_blob_len[i] >= 12 ? (int)get4(rows_blob[i] + 8) : -1,
                            rows_blob_len[i] >= 16 ? (int)get4(rows_blob[i] + 12) : -1);
                    found = 1;
                }
            }
            if (!found) fprintf(stderr, "NAC_RCT_LS_KEY id=%s found=0\n", argv[kv]);
        }
    }
    close(fd);
    return 0;
}
