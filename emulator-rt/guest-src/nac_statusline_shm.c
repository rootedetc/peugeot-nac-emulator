/* nac_statusline_shm.c - read/write the stock StatusLineSharedMemory segment.
 *
 * The stock status-line group delivery path ends in
 * StatusLineSharedMemory::setGroupPath(ClientId, group, qmlPath), a 3213-byte
 * QSharedMemory segment keyed "shared.hmicommon.syshmi.ovip". The class stores
 * nine fixed 357-byte records:
 *
 *   +0                    char path[256]
 *   +256                  char owner[100]
 *   +356                  used/flag byte
 *
 * (getGroupPath reads 357*group + base; setGroupPath truncates the path to 255
 * chars and the ClientId to 99 chars.) This helper is diagnostic only: it
 * reports the real records and, in write mode, writes the same path/owner a
 * broker signal would have written. No stock file is touched.
 *
 * Build: -nostdlib shared object against the guest libc, preloaded into
 * busybox; the constructor runs and exits. Env:
 *   NAC_STATUSLINE_MODE=read|write
 *   NAC_STATUSLINE_OWNER=<client id>             (default HMIInternalApplication)
 *   NAC_STATUSLINE_TIME=<qrc path> / NAC_STATUSLINE_TEMP=<qrc path>
 */
typedef unsigned long size_t;
typedef struct _IO_FILE FILE;
extern FILE *fopen(const char *, const char *);
extern char *fgets(char *, int, FILE *);
extern int fclose(FILE *);
extern int sscanf(const char *, const char *, ...);
extern int snprintf(char *, size_t, const char *, ...);
extern int printf(const char *, ...);
extern char *getenv(const char *);
extern int strcmp(const char *, const char *);
extern size_t strlen(const char *);
extern void *memset(void *, int, size_t);
extern int access(const char *, int);
extern int ftok(const char *, int);
extern void _exit(int);

extern int shmget(int, size_t, int);
extern void *shmat(int, const void *, int);
extern int shmdt(const void *);

#define SEG_SIZE 3213
#define REC 357
#define PATH_OFF 0
#define OWNER_OFF 256
#define FLAG_OFF 356
/* Qt's native key file is /tmp/qipc_sharedmemory_<safe key><sha1(key)>: the
 * key has its non-alphanumeric bytes removed and the SHA-1 hex appended (this
 * matches the screens segment keyfile logged by the mock net helper). The
 * kernel segment size is page-rounded (4096), not the 3213 bytes requested. */
#define KEYFILE "/tmp/qipc_sharedmemory_sharedstatuslineinternalappsyshmiovip" \
                "945fe084c9e4b2074503d7fb5c096f1bdd086214"
#define SETTINGS_KEYFILE "/tmp/qipc_sharedmemory_sharedhmicommonsyshmiovip" \
                         "7c15d0dc6a4931bcbf4b1f7fa15bd4799f61772c"

static int plausible(const char *base, int g)
{
    const char *rec = base + REC * g;
    const char *path = rec + PATH_OFF;
    const char *own = rec + OWNER_OFF;
    int i;
    for (i = 0; i < 255 && path[i]; ++i)
        if ((unsigned char)path[i] < 0x20 || (unsigned char)path[i] > 0x7e) return 0;
    for (i = 0; i < 99 && own[i]; ++i)
        if ((unsigned char)own[i] < 0x20 || (unsigned char)own[i] > 0x7e) return 0;
    return 1;
}

static int find_shmid_path(const char *keyfile)
{
    int key;
    if (access(keyfile, 0) != 0) return -1;
    key = ftok(keyfile, 'Q');
    if (key == -1) return -1;
    return shmget(key, 0, 0);
}

/* The settings segment is created by the HMI's QSharedMemory before the Qt
 * key file is necessarily visible; the keyfile-only lookup made the early
 * broker seed fail for 30 s in run6. Scan /proc/sysvipc/shm for the 1428-byte
 * SettingsSharedMemory segment and accept it when the two ints this helper
 * writes (offset 1392/1396) are plausible. Read-only checks; no stock file. */
static int find_settings_shmid(void)
{
    FILE *f = fopen("/proc/sysvipc/shm", "r");
    char line[512];
    int found = -1;
    if (!f) return -1;
    while (fgets(line, sizeof(line), f)) {
        int shmid = -1;
        unsigned long size = 0;
        if (sscanf(line, "%*s %d %*s %lu", &shmid, &size) == 2 &&
            size >= 1428 && size <= 8192 && shmid >= 0) {
            char *base = (char *)shmat(shmid, 0, 0);
            if (base != (char *)-1 && base) {
                int avail = *(int *)(base + 1392);
                int temp = *(int *)(base + 1396);
                shmdt(base);
                if (avail >= -1 && avail <= 2 && temp >= -1000 && temp <= 1000) {
                    found = shmid;
                    break;
                }
            } else if (base == (char *)-1) {
                continue;
            }
        }
    }
    fclose(f);
    return found;
}

static int find_shmid(int allow_scan)
{
    FILE *f;
    char line[512];
    int found = -1;
    int key;

    if (access(KEYFILE, 0) == 0) {
        key = ftok(KEYFILE, 'Q');
        if (key != -1) {
            found = shmget(key, 0, 0);
            if (found >= 0) return found;
        }
    }
    if (!allow_scan) return -1;
    f = fopen("/proc/sysvipc/shm", "r");
    if (!f) return -1;
    while (fgets(line, sizeof(line), f)) {
        int shmid = -1;
        unsigned long size = 0;
        if (sscanf(line, "%*s %d %*s %lu", &shmid, &size) == 2 &&
            size >= SEG_SIZE && size <= 8192 && shmid >= 0) {
            char *base = (char *)shmat(shmid, 0, 0);
            if (base != (char *)-1 && base && plausible(base, 0) &&
                plausible(base, 1)) {
                shmdt(base);
                found = shmid;
                break;
            }
            if (base != (char *)-1 && base) shmdt(base);
        }
    }
    fclose(f);
    return found;
}

static void copy_max(char *dst, const char *src, size_t cap)
{
    size_t i = 0;
    if (!src) { dst[0] = 0; return; }
    while (src[i] && i < cap) { dst[i] = src[i]; i++; }
    dst[i] = 0;
}

static void write_group(char *base, int group, const char *owner, const char *path)
{
    char *rec = base + REC * group;
    memset(rec, 0, REC);
    copy_max(rec + PATH_OFF, path, 255);
    copy_max(rec + OWNER_OFF, owner, 99);
    rec[FLAG_OFF] = 0;  /* stock ctor starts at 1 (empty); setGroupPath clears it */
}

__attribute__((constructor)) static void run(void)
{
    const char *mode = getenv("NAC_STATUSLINE_MODE");
    const char *owner = getenv("NAC_STATUSLINE_OWNER");
    const char *time_qml = getenv("NAC_STATUSLINE_TIME");
    const char *temp_qml = getenv("NAC_STATUSLINE_TEMP");
    int shmid;
    char *base;
    int g;

    if (!mode) mode = "read";
    if (!owner || !*owner) owner = "HMIInternalApplication";

    if (!strcmp(mode, "settings-write")) {
        int sid = find_shmid_path(SETTINGS_KEYFILE);
        char *sb;
        if (sid < 0) sid = find_settings_shmid();
        if (sid < 0) {
            printf("NAC_SETTINGS_SHM state=absent keyfile=absent size=1428\n");
            _exit(1);
        }
        sb = (char *)shmat(sid, 0, 0);
        if (sb == (char *)-1 || !sb) {
            printf("NAC_SETTINGS_SHM state=shmat_failed shmid=%d\n", sid);
            _exit(1);
        }
        {
            int avail = 2;    /* MyEnum::ExtTempAvailability::AVAILABLE */
            int temp = 185;   /* 18.5 degC in tenths */
            int old_avail = *(int *)(sb + 1392);
            int old_temp = *(int *)(sb + 1396);
            *(int *)(sb + 1392) = avail;
            *(int *)(sb + 1396) = temp;
            printf("NAC_SETTINGS_SHM state=write shmid=%d avail=%d temp=%d old_avail=%d old_temp=%d\n",
                   sid, avail, temp, old_avail, old_temp);
        }
        shmdt(sb);
        _exit(0);
    }

    /* Write mode must also fall back to the /proc/sysvipc/shm scan: the HMI's
     * QSharedMemory segment exists but its Qt key file may be absent (or
     * named differently than KEYFILE), and a keyfile-only lookup then reports
     * state=absent and the write never lands (seen in m5-20261125-005452). */
    shmid = find_shmid(1);
    if (shmid < 0) {
        printf("NAC_STATUSLINE_SHM state=absent size=%d keyfile=%s\n", SEG_SIZE,
               access(KEYFILE, 0) == 0 ? "present" : "absent");
        _exit(1);
    }
    base = (char *)shmat(shmid, 0, 0);
    if (base == (char *)-1 || !base) {
        printf("NAC_STATUSLINE_SHM state=shmat_failed shmid=%d\n", shmid);
        _exit(1);
    }

    printf("NAC_STATUSLINE_SHM state=attached shmid=%d bytes=%d mode=%s\n",
           shmid, SEG_SIZE, mode);
    if (!strcmp(mode, "write")) {
        if (time_qml && *time_qml) write_group(base, 0, owner, time_qml);
        if (temp_qml && *temp_qml) write_group(base, 1, owner, temp_qml);
        printf("NAC_STATUSLINE_SHM write owner=%s time=%s temp=%s\n",
               owner, time_qml ? time_qml : "-", temp_qml ? temp_qml : "-");
    }

    for (g = 0; g <= 8; ++g) {
        char *rec = base + REC * g;
        char *path = rec + PATH_OFF;
        char *own = rec + OWNER_OFF;
        printf("NAC_STATUSLINE_SHM group=%d flag=%d owner=\"%.99s\" path=\"%.255s\"\n",
               g, (unsigned char)rec[FLAG_OFF], own, path);
    }
    shmdt(base);
    _exit(0);
}
