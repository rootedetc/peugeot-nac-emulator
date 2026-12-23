/* nac_qscreen_probe.c - diagnostic LD_PRELOAD observer for the Qt5 screen list.
 *
 * Records what QGuiApplication::screens() returns and what QScreen pointer
 * QScreen::availableSize() receives, before calling the real implementation.
 * Diagnostic only (NAC_STOCK_GAL_DIAG=1); no app behaviour is changed.
 */
extern void *dlsym(void *, const char *);
extern long write(int, const void *, unsigned long);

#ifndef RTLD_NEXT
#define RTLD_NEXT ((void *)-1L)
#endif

static void put_hex(char *buf, int *p, unsigned long v) {
    int i;
    buf[(*p)++] = '0';
    buf[(*p)++] = 'x';
    for (i = 7; i >= 0; --i)
        buf[(*p)++] = "0123456789abcdef"[(v >> (i * 4)) & 0xf];
}

static void emit(const char *label, unsigned long a, unsigned long b,
                 unsigned long c, unsigned long d) {
    char buf[160];
    int p = 0;
    while (*label && p < 24) buf[p++] = *label++;
    put_hex(buf, &p, a);
    buf[p++] = ' ';
    put_hex(buf, &p, b);
    buf[p++] = ' ';
    put_hex(buf, &p, c);
    buf[p++] = ' ';
    put_hex(buf, &p, d);
    buf[p++] = '\n';
    write(2, buf, (unsigned long)p);
}

void nac_probe_screens(void *out) __asm__("_ZN15QGuiApplication7screensEv");
void nac_probe_screens(void *out) {
    void (*real)(void *) = (void (*)(void *))
        dlsym(RTLD_NEXT, "_ZN15QGuiApplication7screensEv");
    unsigned long d = 0, ref = 0, begin = 0, end = 0, first = 0;
    if (real) real(out);
    if (out) {
        d = *(unsigned long *)out;
        if (d) {
            ref = *(unsigned long *)(d + 0);
            begin = *(unsigned long *)(d + 8);
            end = *(unsigned long *)(d + 12);
            if (end > begin && end - begin < 64)
                first = *(unsigned long *)(d + 16 + begin * 4);
        }
    }
    emit("NAC_QSCREEN_SCREENS d=", d, ref, end - begin, first);
    if (begin != end) {
        emit("NAC_QSCREEN_SCREENS_BEGIN end=", begin, end, first,
             first ? *(unsigned long *)(first + 4) : 0);
    }
}

void nac_probe_available_size(void *out, void *self)
    __asm__("_ZNK7QScreen13availableSizeEv");
void nac_probe_available_size(void *out, void *self) {
    void (*real)(void *, void *) = (void (*)(void *, void *))
        dlsym(RTLD_NEXT, "_ZNK7QScreen13availableSizeEv");
    unsigned long dptr = self ? *(unsigned long *)((char *)self + 4) : 0;
    emit("NAC_QSCREEN_AVAILABLE self=", (unsigned long)self, dptr,
         dptr ? *(unsigned long *)(dptr + 8) : 0, (unsigned long)out);
    if (real) real(out, self);
}
