/* Observe the emulator FIFO keeper's inherited fd. Never open, read, poll
 * or change flags on the FIFO. Inotify reports access, not PID or length. */
#include <errno.h>
#include <poll.h>
#include <stdio.h>
#include <sys/ioctl.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>
#ifdef __linux__
#include <sys/inotify.h>
#endif

enum { keeper = 9 };

static long long millis(void)
{
    struct timespec ts;
    if (clock_gettime(CLOCK_MONOTONIC, &ts)) return -1;
    return (long long)ts.tv_sec * 1000 + ts.tv_nsec / 1000000;
}

static int same_fifo(const char *path)
{
    struct stat a, b;
    return !fstat(keeper, &a) && S_ISFIFO(a.st_mode) && !lstat(path, &b)
        && a.st_dev == b.st_dev && a.st_ino == b.st_ino;
}

int main(int argc, char **argv)
{
    const char *path = argc == 2 ? argv[1] : "/dev/vuc_key";
    int notify = -1;
    if (!same_fifo(path)) {
        puts("NAC_VUC_WATCH_SKIP=identity");
        return 1;
    }
#ifdef __linux__
    notify = inotify_init1(IN_NONBLOCK | IN_CLOEXEC);
    if (notify >= 0 && inotify_add_watch(notify, path,
            IN_ACCESS | IN_MODIFY | IN_DELETE_SELF | IN_MOVE_SELF) < 0) {
        close(notify);
        notify = -1;
    }
#endif
    printf("NAC_VUC_WATCH_START inotify=%d fd=9\n", notify >= 0);
    long long start = millis(), last = -1;
    int previous = -1, rows = 0;
    struct pollfd events = { .fd = notify, .events = POLLIN };
    while (rows < 64) {
        long long now = millis();
        if (start < 0 || now < start || now - start >= 360000) break;
        unsigned accessed = 0, modified = 0;
#ifdef __linux__
        if (events.revents & POLLIN) {
            /* Only consume metadata from the separate inotify descriptor. */
            struct inotify_event batch[16];
            if (notify == keeper || notify < 0) return 1;
            ssize_t n = read(notify, batch, sizeof batch);
            if (n <= 0) {
                puts("NAC_VUC_WATCH_ERROR=events");
                return 1;
            }
            for (ssize_t i = 0; i < n; ) {
                struct inotify_event *e = (void *)((char *)batch + i);
                if (e->mask & (IN_Q_OVERFLOW | IN_IGNORED | IN_DELETE_SELF | IN_MOVE_SELF)) {
                    puts("NAC_VUC_WATCH_ERROR=event_loss");
                    return 1;
                }
                accessed |= !!(e->mask & IN_ACCESS);
                modified |= !!(e->mask & IN_MODIFY);
                i += sizeof *e + e->len;
            }
        }
#endif
        int queued = -1;
        if (!same_fifo(path) || ioctl(keeper, FIONREAD, &queued) < 0 || queued < 0) {
            puts("NAC_VUC_WATCH_ERROR=identity_or_ioctl");
            return 1;
        }
        if (queued != previous || accessed || modified || now - last >= 10000) {
            printf("NAC_VUC_QUEUE t_ms=%lld bytes=%d access=%u modify=%u\n",
                   now, queued, accessed, modified);
            fflush(stdout);
            last = now;
            previous = queued;
            rows++;
        }
        if (poll(&events, 1, 250) < 0 || (events.revents & (POLLERR | POLLHUP | POLLNVAL))) {
            puts("NAC_VUC_WATCH_ERROR=poll");
            return 1;
        }
    }
    printf("NAC_VUC_WATCH_END rows=%d\n", rows);
    return 0;
}
