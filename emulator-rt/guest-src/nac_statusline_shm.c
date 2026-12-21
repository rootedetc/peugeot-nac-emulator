/* nac_statusline_shm.c - read/write the stock StatusLineSharedMemory segment.
 *
 * The stock status-line group delivery path ends in
 * StatusLineSharedMemory::setGroupPath(ClientId, group, qmlPath), a 3213-byte
 * QSharedMemory segment keyed "shared.statusline.internalapp.syshmi.ovip".
 * The class stores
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
 *   NAC_STATUSLINE_MODE=read|write-keyed|settings-write
 *   NAC_STATUSLINE_OWNER=<client id>             (default HMIInternalApplication)
 *   NAC_STATUSLINE_TIME=<qrc path> / NAC_STATUSLINE_TEMP=<qrc path>
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/shm.h>
#include <unistd.h>

#define SEG_SIZE 3213
#define REC 357
#define PATH_OFF 0
#define OWNER_OFF 256
#define FLAG_OFF 356
/* Qt's native key file is /tmp/qipc_sharedmemory_<safe key><sha1(key)>.
 * shmctl reports the requested size, not the page-rounded mapping length. */
#define KEYFILE "/tmp/qipc_sharedmemory_sharedstatuslineinternalappsyshmiovip" \
                "945fe084c9e4b2074503d7fb5c096f1bdd086214"
#define SETTINGS_KEYFILE "/tmp/qipc_sharedmemory_sharedhmicommonsyshmiovip" \
                         "7c15d0dc6a4931bcbf4b1f7fa15bd4799f61772c"

static int find_shmid_path(const char *keyfile, size_t expected_size)
{
    key_t key = ftok(keyfile, 'Q');
    struct shmid_ds info;
    int shmid;

    /* Never scan arbitrary segments: empty watchdog records also looked
     * like empty status-line strings, so a fallback write corrupted DistriDog. */
    if (key == (key_t)-1) return -1;
    shmid = shmget(key, 0, 0);
    if (shmid < 0 || shmctl(shmid, IPC_STAT, &info) != 0 ||
        info.shm_segsz != expected_size) return -1;
    return shmid;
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
    int g, write;

    if (!mode) mode = "read";
    if (!owner || !*owner) owner = "HMIInternalApplication";
    write = !strcmp(mode, "write-keyed") || !strcmp(mode, "write");

    if (!strcmp(mode, "settings-write")) {
        int sid = find_shmid_path(SETTINGS_KEYFILE, 1428);
        char *sb;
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
            int temp = 185;   /* non-vcar fallback, in tenths of a degree */
            const char *sensor = getenv("NAC_MOCK_EXT_TEMP_RAW");
            int raw;
            char tail;
            if (sensor && sscanf(sensor, "%3d%c", &raw, &tail) == 1 &&
                raw >= 0 && raw <= 250)
                temp = (raw - 80) * 5;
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

    shmid = find_shmid_path(KEYFILE, SEG_SIZE);
    if (shmid < 0) {
        printf("NAC_STATUSLINE_SHM state=unavailable size=%d keyfile=%s\n", SEG_SIZE,
               access(KEYFILE, F_OK) == 0 ? "present" : "absent");
        _exit(1);
    }
    base = (char *)shmat(shmid, 0, write ? 0 : SHM_RDONLY);
    if (base == (char *)-1 || !base) {
        printf("NAC_STATUSLINE_SHM state=shmat_failed shmid=%d\n", shmid);
        _exit(1);
    }

    printf("NAC_STATUSLINE_SHM state=attached shmid=%d bytes=%d mode=%s\n",
           shmid, SEG_SIZE, mode);
    if (write) {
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
