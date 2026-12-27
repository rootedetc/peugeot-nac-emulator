// SPDX-License-Identifier: GPL-3.0-or-later
/* Adapted from DrumSlayers/psa-nac-emulator system/src/vucshim.c. */
#include <errno.h>
#include <time.h>

int oslib_TaskMilliSleep(int ms)
{
    if (ms < 0)
        return 23;
    struct timespec t = { ms / 1000, ms % 1000 * 1000000L };
    if (!ms)
        t.tv_nsec = 40000000;
    while (nanosleep(&t, &t) && errno == EINTR)
        ;
    return 0;
}
