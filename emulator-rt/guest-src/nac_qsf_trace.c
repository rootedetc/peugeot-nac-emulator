/* Only log opens of service databases and requests to dlopen HmiAfwkService. */
extern void *dlsym(void *, const char *);
extern char *strstr(const char *, const char *);
extern int fprintf(void *, const char *, ...), *__errno_location(void);
extern void *stderr;

static void record(const char *api, const char *path, int result)
{
    if (path && (strstr(path, "QtServiceFramework") || strstr(path, "services.db")
                 || strstr(path, "HmiAfwkService"))) {
        int saved = *__errno_location();
        fprintf(stderr, "NAC_SOL_QSF %s path=%s result=%d errno=%d\n",
                api, path, result, result < 0 ? saved : 0);
        *__errno_location() = saved;
    }
}

#define NEXT ((void *)-1)
#define OPEN(name) \
int name(const char *path, int flags, ...) { \
    int (*real)(const char *, int, ...) = dlsym(NEXT, #name); \
    unsigned mode = 0; \
    if (flags & 0100) { \
        __builtin_va_list ap; \
        __builtin_va_start(ap, flags); \
        mode = __builtin_va_arg(ap, unsigned); \
        __builtin_va_end(ap); \
    } \
    int result = real(path, flags, mode); \
    record(#name, path, result); \
    return result; \
}
OPEN(open)
OPEN(open64)

void *dlopen(const char *path, int flags)
{
    void *(*real)(const char *, int) = dlsym(NEXT, "dlopen");
    void *result = real(path, flags);
    record("dlopen", path, result ? 1 : -1);
    return result;
}
