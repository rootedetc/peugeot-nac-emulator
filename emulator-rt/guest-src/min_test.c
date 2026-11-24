typedef struct _IO_FILE FILE;
extern FILE *stderr;
extern int fprintf(FILE *, const char *, ...);
__attribute__((constructor)) static void c(void) { fprintf(stderr, "MIN_PRELOAD_OK\n"); }
