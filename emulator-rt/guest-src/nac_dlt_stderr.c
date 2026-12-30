// SPDX-License-Identifier: GPL-3.0-or-later
// Diagnostic LD_PRELOAD for the DLT calls used by DigitalIPodOut and NmeCarPlay.
// One bounded message per thread. Never assume a guest DltContextData layout.
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

static _Thread_local char line[4096];
static _Thread_local size_t used;

static int append(const char *fmt, ...) {
    va_list ap;
    va_start(ap, fmt);
    size_t left = sizeof line - used;
    int n = vsnprintf(line + used, left, fmt, ap);
    va_end(ap);
    if (n < 0) return -1;
    used += (size_t)n < left ? (size_t)n : left - 1;
    return 0;
}

int dlt_register_app(const char *id, const char *desc) {
    (void)id; (void)desc;
    return 0;
}
int dlt_unregister_app(void) { return 0; }
int dlt_check_library_version(const char *major, const char *minor) {
    (void)major; (void)minor;
    return 0;
}
int dlt_register_context(void *ctx, const char *id, const char *desc) {
    (void)desc;
    if (ctx && id) {
        size_t n = 0;
        while (n < 4 && id[n]) ++n;
        memset(ctx, 0, 4);
        memcpy(ctx, id, n); // DltContext begins with contextID[4].
    }
    return 0;
}
int dlt_unregister_context(void *ctx) { (void)ctx; return 0; }
int dlt_user_log_write_start(void *ctx, void *data, int level) {
    (void)data;
    used = 0;
    append("[DLT %.4s %d]", ctx ? (const char *)ctx : "----", level);
    return 1;
}
int dlt_user_log_write_finish(void *data) {
    (void)data;
    for (size_t i = 0; i < used; ++i)
        if (line[i] == '\n' || line[i] == '\r') line[i] = ' ';
    fprintf(stderr, "%s\n", line);
    used = 0;
    line[0] = 0;
    return 0;
}
#define FIELD(name, type, fmt, expr) \
    int dlt_user_log_write_##name(void *data, type v) { \
        (void)data; return append(" " fmt, expr); \
    }
FIELD(string, const char *, "%s", v ? v : "(null)")
FIELD(bool, uint8_t, "%s", v ? "true" : "false")
FIELD(int, int, "%d", v)
FIELD(uint, unsigned, "%u", v)
FIELD(int8, int8_t, "%d", v)
FIELD(int16, int16_t, "%d", v)
FIELD(int32, int32_t, "%d", v)
FIELD(int64, int64_t, "%lld", (long long)v)
FIELD(uint8, uint8_t, "%u", (unsigned)v)
FIELD(uint16, uint16_t, "%u", (unsigned)v)
FIELD(uint32, uint32_t, "%u", v)
FIELD(uint64, uint64_t, "%llu", (unsigned long long)v)
FIELD(float32, float, "%g", v)
FIELD(float64, double, "%g", v)

int dlt_user_log_write_raw(void *data, const uint8_t *p, uint16_t size) {
    (void)data;
    if (!p && size) return -1;
    append(" 0x");
    for (unsigned i = 0; i < size && used < sizeof line - 1; ++i)
        append("%02x", (unsigned)p[i]);
    return 0;
}
int dlt_user_log_write_raw_formated(void *data, const uint8_t *p, uint16_t size, int format) {
    (void)format;
    return dlt_user_log_write_raw(data, p, size);
}
