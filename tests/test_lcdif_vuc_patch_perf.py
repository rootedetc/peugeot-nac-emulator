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

    def test_vuc_tx_capture_is_env_gated_and_vmstate_free(self):
        vuc = patched_lines(VUC)
        self.assertIn('NAC_VUC_TX_CAPTURE_PATH', vuc)
        self.assertIn('vuc_tx_capture_path', vuc)
        self.assertIn('static void vuc_capture_tx', vuc)
        self.assertIn('O_WRONLY | O_APPEND | O_CREAT | O_NONBLOCK', vuc)
        self.assertIn('if (s->vuc_tx_capture_path && capture_count < 64) {', vuc)
        self.assertIn('vuc_capture_tx(s, tx + captures[c].offset', vuc)
        self.assertIn('!s->vuc_tx_capture_path', vuc)
        # The TX capture path must stay host-only: no migration state added.
        # Capture is deferred to commit (after the RX capacity check) so a
        # retry after RX shortage never duplicates capture lines.
        utc = VUC.read_text()
        self.assertNotIn('vuc_tx_capture', utc.split('VMSTATE_', 1)[1]
                         .split('static const VMStateDescription vmstate_imx_spi ', 1)[0])
        clock = vuc[vuc.index('static void vuc_clock'):vuc.index('static bool vuc_push_rx')]
        # Capture targets are recorded during parsing, applied at commit
        self.assertIn('captures[capture_count].offset = i;', clock)
        rx_check = clock.index('fifo32_num_free(&s->rx_fifo) < rx_words')
        commit = clock.index('COMMIT:')
        capture_call = clock.index('vuc_capture_tx(s, tx + captures[c].offset')
        self.assertLess(rx_check, commit, 'RX check must precede commit')
        self.assertLess(commit, capture_call, 'capture applied at commit')

    @unittest.skipUnless(shutil.which('cc'), 'requires a C compiler')
    def test_vuc_tx_capture_appends_hex_only_when_configured(self):
        vuc = patched_lines(VUC)
        capture = vuc[vuc.index('static void vuc_capture_tx'):
                      vuc.index('/* External master for the Continental ECSPI1 slave.')]
        source = r'''
#include <assert.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#define qemu_log(...) ((void)0)
typedef struct { const char *vuc_tx_capture_path; } IMXSPIState;
''' + capture + r'''
static char *slurp(const char *path) {
    static char buf[1024];
    FILE *f = fopen(path, "r");
    assert(f);
    size_t n = fread(buf, 1, sizeof(buf) - 1, f);
    fclose(f);
    buf[n] = 0;
    return buf;
}
int main(void) {
    const uint8_t sync[] = { 0xaa, 0xaa, 0x60, 0x00, 0x60 };
    const uint8_t data[] = { 0xaa, 0xaa, 0x01, 0x03, 0x01, 0x02, 0x02, 0x03 };
    IMXSPIState off = { .vuc_tx_capture_path = NULL };
    IMXSPIState empty = { .vuc_tx_capture_path = "" };
    IMXSPIState on = { .vuc_tx_capture_path = "out.hex" };
    vuc_capture_tx(&off, sync, sizeof(sync));
    vuc_capture_tx(&empty, sync, sizeof(sync));
    assert(access("out.hex", F_OK) != 0);
    vuc_capture_tx(&on, sync, sizeof(sync));
    vuc_capture_tx(&on, data, sizeof(data));
    vuc_capture_tx(&on, sync, 4);
    assert(!strcmp(slurp("out.hex"),
                   "aaaa600060\naaaa010301020203\n"));
    return 0;
}
'''
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(['cc', '-std=gnu11', '-Wall', '-Werror', '-x', 'c',
                            '-', '-o', 'check'], cwd=tmp, input=source, text=True, check=True)
            subprocess.run(['./check'], cwd=tmp, check=True)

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
#define vuc_push_rx(s, data, size) (assert((data)[0] == 0xaa), presses++, true)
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
