#!/usr/bin/env python3
"""Offline checks for the stateful Driving telemetry / push-LED mock model.

DriveApplication reads vehicle telemetry from ISensorServer with big-endian
payloads (speed 368, odometer 404, fuel 487, range 755, OBC 752..813) and
Driving-function push LEDs use separate order/status signal ids.  This test
compiles emulator-rt/guest-src/nac_drive_state.h on the host and exercises the
same pure model that libNacMockVehicle.so embeds.
"""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADER = ROOT / 'emulator-rt/guest-src/nac_drive_state.h'
MOCK = ROOT / 'emulator-rt/guest-src/nac_mock_vehicle.c'
BUILD = ROOT / 'emulator-rt/guest-src/build_mock_vehicle.sh'

PROGRAM = r'''
#include <stdio.h>
#include "nac_drive_state.h"

static int fail(const char *what) { printf("FAIL %s\n", what); return 1; }

static int be(const unsigned char *b, int n)
{
    int v = 0, i;
    for (i = 0; i < n; i++) v = (v << 8) | b[i];
    return v;
}

static int find(const struct nac_drive_signal *out, int n, int id, int *value)
{
    int i;
    for (i = 0; i < n; i++)
        if (out[i].id == id) { *value = out[i].value; return 1; }
    return 0;
}

int main(void)
{
    struct nac_drive_state s;
    struct nac_drive_signal out[4];
    unsigned char b[8];
    int n, value;

    nac_drive_init(&s, 1);
    if (!s.ignition || !s.engine_running || s.prnd != 'D') return fail("baseline engine");
    if (!s.ice_mode || s.coolant_temp_c != 90 || !s.doors_closed) return fail("baseline ICE");
    if (s.fuel_percent != 62 || s.range_km != 380) return fail("baseline fuel/range");

    n = nac_drive_encode(&s, NAC_DRV_SIG_SPEED, b, 8);
    if (n != 2 || be(b, n) != 6000) return fail("speed BE 0.01 km/h");
    n = nac_drive_encode(&s, NAC_DRV_SIG_ODOMETER, b, 8);
    if (n != 3 || be(b, n) != 421230) return fail("odometer BE 0.1 km");
    n = nac_drive_encode(&s, NAC_DRV_SIG_FUEL_LEVEL, b, 8);
    if (n != 1 || b[0] != 62) return fail("fuel level");
    n = nac_drive_encode(&s, NAC_DRV_SIG_RANGE, b, 8);
    if (n != 2 || be(b, n) != 380) return fail("range BE");
    n = nac_drive_encode(&s, NAC_DRV_SIG_CONS_VALID, b, 8);
    if (n != 1 || b[0] != 1) return fail("conso valid");
    n = nac_drive_encode(&s, NAC_DRV_SIG_CONS_INST, b, 8);
    if (n != 2 || be(b, n) != 72) return fail("conso inst BE");
    n = nac_drive_encode(&s, NAC_DRV_SIG_AUTON_VALID, b, 8);
    if (n != 1 || b[0] != 1) return fail("autonomy valid");
    n = nac_drive_encode(&s, NAC_DRV_SIG_CONS_T1, b, 8);
    if (n != 2 || be(b, n) != 68) return fail("trip1 conso");
    n = nac_drive_encode(&s, NAC_DRV_SIG_DIST_T1, b, 8);
    if (n != 2 || be(b, n) != 128) return fail("trip1 distance");
    n = nac_drive_encode(&s, NAC_DRV_SIG_VIT_T1, b, 8);
    if (n != 1 || b[0] != 68) return fail("trip1 speed 1 byte");
    n = nac_drive_encode(&s, NAC_DRV_SIG_CONS_T2, b, 8);
    if (n != 2 || be(b, n) != 64) return fail("trip2 conso");
    n = nac_drive_encode(&s, NAC_DRV_SIG_DIST_T2, b, 8);
    if (n != 2 || be(b, n) != 46) return fail("trip2 distance");
    n = nac_drive_encode(&s, NAC_DRV_SIG_VIT_T2, b, 8);
    if (n != 1 || b[0] != 64) return fail("trip2 speed 1 byte");
    n = nac_drive_encode(&s, NAC_DRV_SIG_STT_HOUR, b, 8);
    if (n != 1 || b[0] != 0) return fail("stt hours");
    n = nac_drive_encode(&s, NAC_DRV_SIG_STT_MINUTE, b, 8);
    if (n != 1 || b[0] != 15) return fail("stt minutes");

    /* DRIVE_0112 / XVV page demand must boot idle. DEFAULT=1 answers 1 for
     * ids outside 600..699; CLvvLogic treats 715==1 as EV_SET_LVV_DEMAND. */
    n = nac_drive_encode(&s, NAC_DRV_SIG_DMD_PAGE_CONS_XVV, b, 8);
    if (n != 1 || b[0] != 0) return fail("xvv page demand idle");
    n = nac_drive_encode(&s, NAC_DRV_SIG_XVV_PROG_REQ, b, 8);
    if (n != 1 || b[0] != 0) return fail("xvv prog request idle");
    n = nac_drive_encode(&s, 715, b, 8);
    if (n != 1 || b[0] != 0) return fail("demand id 715 idle");
    n = nac_drive_encode(&s, 733, b, 8);
    if (n != 1 || b[0] != 0) return fail("demand id 733 idle");

    /* STT: order 129 -> status 627; raw OFF=0, ON=2 (group A enum). */
    n = nac_drive_encode(&s, 627, b, 8);
    if (n != 1 || b[0] != 0) return fail("stt initial off status");
    n = nac_drive_apply_order(&s, 129, 1, out, 4);
    if (n != 1 || !find(out, n, 627, &value) || value != 2) return fail("stt on");
    n = nac_drive_apply_order(&s, 129, 1, out, 4);
    if (n != 0) return fail("stt idempotent");
    n = nac_drive_apply_order(&s, 129, 0, out, 4);
    if (n != 1 || !find(out, n, 627, &value) || value != 0) return fail("stt off");

    /* BSM: order 118 -> status 624; group B raw OFF=1, ON=2. */
    n = nac_drive_apply_order(&s, 118, 1, out, 4);
    if (n != 1 || !find(out, n, 624, &value) || value != 2) return fail("bsm on");
    n = nac_drive_apply_order(&s, 118, 0, out, 4);
    if (n != 1 || !find(out, n, 624, &value) || value != 1) return fail("bsm off");

    /* ASR: order 236 -> status 833; raw OFF=0, ON=3. */
    n = nac_drive_apply_order(&s, 236, 1, out, 4);
    if (n != 1 || !find(out, n, 833, &value) || value != 3) return fail("asr on");
    n = nac_drive_apply_order(&s, 236, 0, out, 4);
    if (n != 1 || !find(out, n, 833, &value) || value != 0) return fail("asr off");

    /* CityPark: order 127 -> status 447; group A OFF=0 ON=2. */
    n = nac_drive_apply_order(&s, 127, 1, out, 4);
    if (n != 1 || !find(out, n, 447, &value) || value != 2) return fail("citypark on");

    if (nac_drive_encode(&s, 0, b, 8) != 0) return fail("zero is not a status id");

    /* Unknown order is ignored; EV profile clears ice_mode. */
    n = nac_drive_apply_order(&s, 9999, 1, out, 4);
    if (n != 0) return fail("unknown order");
    nac_drive_init(&s, 0);
    if (s.ice_mode) return fail("ev profile");

    printf("OK\n");
    return 0;
}
'''


class DriveStateHeader(unittest.TestCase):
    def test_header_matches_mock_wiring_contract(self):
        source = MOCK.read_text()
        self.assertIn('#include "nac_drive_state.h"', source)
        self.assertIn('NAC_MOCK_DRIVE', source)
        self.assertIn('NAC_MOCK_DRIVE_STATUS', source)
        self.assertIn('NAC_MOCK_VEHICLE_TELEMETRY', source)
        self.assertIn('NAC_MOCK_VEHICLE_DRIVE_STATE', source)
        self.assertIn('NAC_DRV_SIG_DMD_PAGE_CONS_XVV', source)
        self.assertIn('NAC_DRV_SIG_XVV_PROG_REQ', source)
        header = HEADER.read_text()
        self.assertIn('#define NAC_DRV_SIG_DMD_PAGE_CONS_XVV  715', header)
        self.assertIn('#define NAC_DRV_SIG_XVV_PROG_REQ       733', header)
        build = BUILD.read_text()
        self.assertIn('NAC_MOCK_DRIVE', build)
        self.assertIn('NAC_MOCK_DRIVE_STATUS', build)
        self.assertIn('NAC_MOCK_VEHICLE_TELEMETRY', build)

    def test_pure_state_machine(self):
        compiler = shutil.which('cc') or shutil.which('gcc')
        if compiler is None:
            self.skipTest('no host C compiler')
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / 'drive_state_test.c'
            exe = Path(tmp) / 'drive_state_test'
            src.write_text(PROGRAM)
            build = subprocess.run(
                [compiler, '-std=c99', '-Wall', '-Wextra', '-I',
                 str(HEADER.parent), str(src), '-o', str(exe)],
                capture_output=True, text=True)
            self.assertEqual(build.returncode, 0, build.stderr)
            run = subprocess.run([str(exe)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertIn('OK', run.stdout)


if __name__ == '__main__':
    unittest.main()
