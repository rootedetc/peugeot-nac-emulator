/* Settings-only ARM PCL boundary. HMIUtils logs *path even on failure,
 * before the Settings caller can test the result. NULL also faults in
 * LogBuffer::operator<<(char*). No file or successful handle is fabricated. */
extern void *dlsym(void *, const char *);
extern int write(int, const void *, unsigned int);

typedef int (*create_fn)(unsigned int, const char *, unsigned int, unsigned int,
                         char **, unsigned int *);

int pclFileCreatePath(unsigned int db, const char *key, unsigned int user,
                      unsigned int seat, char **path, unsigned int *size)
{
    create_fn next = (create_fn)dlsym((void *)-1L, "pclFileCreatePath");
    int handle = next ? next(db, key, user, seat, path, size) : -1;
    if (handle < 0 && path) {
        static char empty[] = "";
        static const char marker[] = "NAC_SETTINGS_PCL_PATH failure guarded\n";
        *path = empty;
        if (size) *size = 0;
        write(2, marker, sizeof marker - 1);
    }
    return handle;
}
