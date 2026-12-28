"""Offline checks for QEMU timer and host input patches. No QEMU build needed."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

PATCHES = Path(__file__).resolve().parents[1] / 'tools' / 'patches'
LCD = PATCHES / 'qemu-11.1.4-lcdif-vsync.patch'
VUC = PATCHES / 'qemu-vuc-sync.patch'


def patched_lines(path):
    return '\n'.join(line[1:] for line in path.read_text().splitlines()
                     if line.startswith((' ', '+')))


class PatchPerformance(unittest.TestCase):
    def test_patch_format(self):
        for path in (LCD, VUC):
            with self.subTest(path=path):
                subprocess.run(['git', 'apply', '--numstat', str(path)],
                               check=True, stdout=subprocess.PIPE)

    def test_clocks_and_locking(self):
        lcd = patched_lines(LCD)
        self.assertIn('s->frame_deadline_ns = timer_expire_time_ns(s->frame_timer)', lcd)
        self.assertEqual(lcd.count('imx6ul_lcdif_frame_tick(s);'), 1)
        vuc = patched_lines(VUC)
        self.assertIn('timer_mod(s->vuc_clock, qemu_clock_get_ms(QEMU_CLOCK_VIRTUAL) + 1)', vuc)
        for timer in ('home', 'inject'):
            self.assertIn(f'timer_mod(s->vuc_{timer}_poll, '
                          'qemu_clock_get_ms(QEMU_CLOCK_REALTIME) + 15)', vuc)
        # Both callbacks and both initial realize arms share the 15 ms tick.
        self.assertEqual(
            vuc.count('qemu_clock_get_ms(QEMU_CLOCK_REALTIME) + 15'), 4)
        self.assertNotIn('qemu_clock_get_ms(QEMU_CLOCK_REALTIME) + 100', vuc)
        poll = vuc.split('static void vuc_inject_poll')[1]
        operations = ['stat(s->vuc_inject_path, &st) || !st.st_size',
                      'open(s->vuc_inject_path, O_RDWR)', 'flock(fd, LOCK_EX | LOCK_NB)',
                      'read(fd, buf', 'ftruncate(fd', 'flock(fd, LOCK_UN)']
        positions = [poll.index(op) for op in operations]
        self.assertEqual(positions, sorted(positions))

    @unittest.skipUnless(shutil.which('cc'), 'requires a C compiler')
    def test_deadlines_and_home_reads(self):
        lcd = patched_lines(LCD)
        schedule = lcd[lcd.index('static void imx6ul_lcdif_schedule_frame'):
                       lcd.index('static void imx6ul_lcdif_maybe_schedule_frame')]
        vuc = patched_lines(VUC)
        home = vuc[vuc.index('static void vuc_home_poll'):
                   vuc.index('/* Validate one complete')]
        fields = vuc[vuc.index('    bool vuc_sync;'):vuc.index('    int16_t burst_length;')]
        source = r'''
#include <assert.h>
#include <stdint.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/stat.h>
typedef int QEMUTimer;
typedef struct { int64_t frame_deadline_ns; } IMX6ULLCDIFState;
typedef struct {
''' + fields + r'''
} IMXSPIState;
static int64_t fake_now, armed;
static int reads, presses;
#define FRAME_PERIOD_NS 16000000ULL
#define qemu_clock_get_ns(clock) fake_now
#define qemu_clock_get_ms(clock) 0
#define timer_mod(timer, expiry) (armed = (expiry))
#define imx_spi_is_enabled(s) true
#define imx_spi_channel_is_master(s) false
#define vuc_push_rx(s, data, size) do { assert((data)[0] == 0xaa); presses++; } while (0)
#define qemu_log(...) ((void)0)
static void write_count(const char *count) {
    FILE *f = fopen("count", "w");
    assert(f);
    fputs(count, f);
    fclose(f);
}
#define fopen(path, mode) (reads++, fopen(path, mode))
''' + schedule + home + r'''
int main(void) {
    IMX6ULLCDIFState panel = { .frame_deadline_ns = 123 };
    IMXSPIState spi = { .vuc_home_trigger_path = "count" };
    fake_now = 123;
    imx6ul_lcdif_schedule_frame(&panel);
    assert(armed == 16000123);
    fake_now = armed + 3000000;
    imx6ul_lcdif_schedule_frame(&panel);
    assert(armed == 32000123);
    fake_now = armed + 100000 * FRAME_PERIOD_NS;
    imx6ul_lcdif_schedule_frame(&panel);
    assert(armed == fake_now + FRAME_PERIOD_NS);
    fake_now = armed + 4 * FRAME_PERIOD_NS + 1;
    imx6ul_lcdif_schedule_frame(&panel);
    assert(armed == fake_now + FRAME_PERIOD_NS - 1);

    vuc_home_poll(&spi);
    assert(armed == 15);
    write_count("");
    vuc_home_poll(&spi);
    assert(!reads && !presses);
    write_count("3");
    for (int i = 1; i <= 3; i++) {
        vuc_home_poll(&spi);
        assert(presses == i);
    }
    for (int i = 0; i < 10; i++) {
        vuc_home_poll(&spi);
    }
    assert(reads == 4 && presses == 3);
    write_count("4");
    vuc_home_poll(&spi);
    assert(presses == 4);
    vuc_home_poll(&spi);
    write_count("05");
    vuc_home_poll(&spi);
    assert(presses == 5);
    vuc_home_poll(&spi);
    write_count("06");
    /* Simulate a filesystem where the rewrite has identical metadata. */
    assert(stat("count", &spi.vuc_home_stat) == 0);
    for (int i = 0; i < 10; i++) {
        vuc_home_poll(&spi);
    }
    assert(presses == 6);
    return 0;
}
'''
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(['cc', '-std=gnu11', '-Wall', '-Werror', '-x', 'c',
                            '-', '-o', 'check'], cwd=tmp, input=source, text=True, check=True)
            subprocess.run(['./check'], cwd=tmp, check=True)
