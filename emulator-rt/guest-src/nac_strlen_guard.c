/* Guard against a low/invalid C string passed to strlen by the stock OVIP
 * logger. Settings/Drive crash at libc strlen(pc=libc+0x79e00) from
 * libOvipLogger with fault address 0x1. Returning 0 for pointers below a page
 * makes the logger print an empty field instead of faulting; valid strings are
 * measured normally. Diagnostic interposition only. */
typedef unsigned long size_t;
size_t strlen(const char *s)
{
    size_t n = 0;
    if (!s || (unsigned long)s < 4096UL) return 0;
    while (s[n]) n++;
    return n;
}
