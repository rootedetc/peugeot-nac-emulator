/* nac_pcl_spy.c - opt-in diagnostic preload that logs the real PCL init result.
 *
 * Why: the -32 chain ("PCL not initialized" from pclLifecycleSet when the init
 * counter is 0) only shows the symptom. pclInitLibrary's own return code names
 * the failing step (invalid arg -0x3eb, IPC/PAS registration -0x24, shutdown-
 * client thread -0x23, mutex). GenKit's PCL DLT context registration fails in
 * this lane (no /tmp/dlt FIFO), so those DLT strings never surface; this
 * interposer logs the return code to stderr instead. Observes and forwards
 * only: the real pclInitLibrary always runs. Preloaded opt-in via
 * NAC_RT_STAT_SPY=1 next to libNacStatSpy.so (nav stack launches).
 */
extern int fprintf(void *, const char *, ...);
extern void *stderr;
extern void *dlsym(void *, const char *);

typedef int (*InitFn)(char *, int);

int pclInitLibrary(char *app, int shutdown_mode)
{
    static InitFn real;
    int rc;
    if (!real)
        real = (InitFn)dlsym((void *)-1, "pclInitLibrary");
    rc = real ? real(app, shutdown_mode) : -1;
    fprintf(stderr, "NAC_PCL_SPY pclInitLibrary app=%s shutdown=%d rc=%d (0x%x)\n",
            app ? app : "(null)", shutdown_mode, rc, (unsigned int)rc);
    return rc;
}
