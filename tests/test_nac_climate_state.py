#!/usr/bin/env python3
"""Offline checks for the stateful Climate mock feedback model.

The shipped ClimateApplication writes short command pulses to order signal ids
(ORD_CLIM_AIR_CONDITIONING 265 = 1 then 0) and reads maintained state from
separate registered status ids (SIG_ID_DMD_AC 641, SIG_ID_PULS_AV 650, ...).
`emulator-rt/guest-src/nac_climate_state.h` is the pure order -> state ->
status translation used by libNacMockVehicle.so. These tests compile the same
header for the host and exercise it without QEMU.
"""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADER = ROOT / 'emulator-rt/guest-src/nac_climate_state.h'
MOCK = ROOT / 'emulator-rt/guest-src/nac_mock_vehicle.c'
BUILD = ROOT / 'emulator-rt/guest-src/build_mock_vehicle.sh'

PROGRAM = r'''
#include <stdio.h>
#include "nac_climate_state.h"

static int fail(const char *what) { printf("FAIL %s\n", what); return 1; }

static int find(const struct nac_climate_signal *out, int n, int id, int *value)
{
    int i;
    for (i = 0; i < n; i++)
        if (out[i].id == id) { *value = out[i].value; return 1; }
    return 0;
}

int main(void)
{
    struct nac_climate_state s;
    struct nac_climate_signal out[4];
    int n, value;

    nac_climate_init(&s);
    if (s.zones != 1 || s.ac != 1 || s.auto_mode != 1 || s.fan != NAC_CLIM_FAN_AUTO ||
        s.temp_left != 11 || s.temp_right != 11)
        return fail("default 1-zone ac-on auto state");

    /* A/C starts ON: first pulse toggles off; release 0 does nothing; next pulse on. */
    n = nac_climate_apply_order(&s, NAC_CLIM_ORD_AC, 0, 1, 1, out, 4);
    if (n != 1 || !find(out, n, NAC_CLIM_ST_AC, &value) || value != 2)
        return fail("ac off status");
    n = nac_climate_apply_order(&s, NAC_CLIM_ORD_AC, 1, 1, 0, out, 4);
    if (n != 0 || s.ac) return fail("ac release");
    n = nac_climate_apply_order(&s, NAC_CLIM_ORD_AC, 0, 1, 1, out, 4);
    if (n != 1 || !find(out, n, NAC_CLIM_ST_AC, &value) || value != 0)
        return fail("ac on status");
    if (!s.ac) return fail("ac on state");

    /* A/C max and AUTO */
    n = nac_climate_apply_order(&s, NAC_CLIM_ORD_AC_MAX, 0, 1, 1, out, 4);
    if (n != 1 || !find(out, n, NAC_CLIM_ST_AC_MAX, &value) || value != 1)
        return fail("ac max on");
    n = nac_climate_apply_order(&s, NAC_CLIM_ORD_AUTO, 0, 1, 1, out, 4);
    if (n != 3 || s.fan != 0 || !find(out, n, NAC_CLIM_ST_DIST_AVG, &value) || value != 2)
        return fail("auto on");
    n = nac_climate_apply_order(&s, NAC_CLIM_ORD_AUTO, 0, 1, 1, out, 4);
    if (n != 3 || s.fan != 0 || !find(out, n, NAC_CLIM_ST_DIST_AVG, &value) || value != 2)
        return fail("auto remains on");
    s.fan = NAC_CLIM_FAN_MIN;

    /* Fan +/- and level. Live ClimateApi fanUp/fanDown write 257/258. */
    if (NAC_CLIM_ORD_AIRFLOW_INC != 257 || NAC_CLIM_ORD_AIRFLOW_DEC != 258)
        return fail("fan order ids");
    n = nac_climate_apply_order(&s, NAC_CLIM_ORD_AIRFLOW_INC, 0, 1, 1, out, 4);
    if (n != 3 || !find(out, n, NAC_CLIM_ST_FAN, &value) || value != 3)
        return fail("fan inc");
    n = nac_climate_apply_order(&s, NAC_CLIM_ORD_AIRFLOW_DEC, 0, 1, 1, out, 4);
    if (n != 3 || !find(out, n, NAC_CLIM_ST_FAN, &value) || value != 2)
        return fail("fan dec");
    n = nac_climate_apply_order(&s, NAC_CLIM_ORD_AIRFLOW_LEVEL, 0, 1, 9, out, 4);
    if (n != 1 || !find(out, n, NAC_CLIM_ST_FAN, &value) || value != 9)
        return fail("fan maximum level");
    if (NAC_CLIM_FAN_AUTO != 0 || NAC_CLIM_FAN_OFF != 1 ||
        NAC_CLIM_FAN_MIN != 2 || NAC_CLIM_FAN_MAX != 9) return fail("fan scale");
    s.fan = NAC_CLIM_FAN_AUTO;
    nac_climate_apply_order(&s, 258, 0, 1, 1, out, 4);
    if (s.fan != NAC_CLIM_FAN_MIN) return fail("auto to manual minimum");
    if (NAC_CLIM_ORD_TEMP_FL_INC != 253 || NAC_CLIM_ORD_TEMP_FL_DEC != 254 ||
        NAC_CLIM_ORD_TEMP_FR_INC != 255 || NAC_CLIM_ORD_TEMP_FR_DEC != 256 ||
        NAC_CLIM_ORD_AC_MAX != 270) return fail("temperature and AC max ids");

    s.fan = NAC_CLIM_FAN_MAX;
    nac_climate_apply_order(&s, 257, 0, 1, 1, out, 4);
    if (s.fan != NAC_CLIM_FAN_MAX) return fail("fan maximum clamp");
    nac_climate_apply_order(&s, 278, 0, 1, 1, out, 4);
    if (s.fan != NAC_CLIM_FAN_OFF) return fail("fan off");
    nac_climate_apply_order(&s, 278, 0, 1, 1, out, 4);
    if (s.fan != NAC_CLIM_FAN_MAX) return fail("fan restored");

    /* Vent distribution: ClimateApi head/body/feet send enums 3/4/5 -> 261/260/259. */
    n = nac_climate_apply_order(&s, NAC_CLIM_ORD_HEAD, 0, 1, 1, out, 4);
    if (n != 3 || !find(out, n, NAC_CLIM_ST_HEAD, &value) || value != 1)
        return fail("head on");
    n = nac_climate_apply_order(&s, NAC_CLIM_ORD_BODY, 0, 1, 1, out, 4);
    if (n != 3 || !find(out, n, NAC_CLIM_ST_BODY, &value) || value != 0)
        return fail("body off");
    n = nac_climate_apply_order(&s, NAC_CLIM_ORD_FEET, 0, 1, 1, out, 4);
    if (n != 3 || !find(out, n, NAC_CLIM_ST_FEET, &value) || value != 0)
        return fail("feet off");

    /* Recirculation: FORCED_OPEN=2 on, FORCED_CLOSED=3 off. */
    n = nac_climate_apply_order(&s, NAC_CLIM_ORD_RECIRC, 0, 1, 1, out, 4);
    if (n != 1 || !find(out, n, NAC_CLIM_ST_RECIRC, &value) || value != 2)
        return fail("recirc on");
    n = nac_climate_apply_order(&s, NAC_CLIM_ORD_RECIRC, 0, 1, 1, out, 4);
    if (n != 1 || !find(out, n, NAC_CLIM_ST_RECIRC, &value) || value != 3)
        return fail("recirc off");

    /* 1-zone: left temp change keeps right temp synchronized. */
    nac_climate_init_zones(&s, 1);
    n = nac_climate_apply_order(&s, NAC_CLIM_ORD_TEMP_FL_INC, 0, 1, 1, out, 4);
    if (n != 2 || !find(out, n, NAC_CLIM_ST_TEMP_FL, &value) || value != 12 ||
        !find(out, n, NAC_CLIM_ST_TEMP_FR, &value) || value != 12)
        return fail("1-zone temp sync inc");
    n = nac_climate_apply_order(&s, NAC_CLIM_ORD_TEMP_FL_DEC, 0, 1, 1, out, 4);
    if (n != 2 || s.temp_left != 11 || s.temp_right != 11)
        return fail("1-zone temp sync dec");

    /* 2-zone: left/right temp levels are independent and clamp to 0..22. */
    nac_climate_init_zones(&s, 2);
    n = nac_climate_apply_order(&s, NAC_CLIM_ORD_TEMP_FL_INC, 0, 1, 1, out, 4);
    if (n != 1 || !find(out, n, NAC_CLIM_ST_TEMP_FL, &value) || value != 12 ||
        s.temp_right != 11)
        return fail("2-zone temp left inc");
    n = nac_climate_apply_order(&s, NAC_CLIM_ORD_TEMP_FR_DEC, 0, 1, 1, out, 4);
    if (n != 1 || !find(out, n, NAC_CLIM_ST_TEMP_FR, &value) || value != 10 ||
        s.temp_left != 12)
        return fail("2-zone temp right dec");
    n = nac_climate_apply_order(&s, 254, 0, 1, 1, out, 4);
    if (!find(out, n, NAC_CLIM_ST_TEMP_FL, &value) || value != 11)
        return fail("2-zone temp left dec");
    n = nac_climate_apply_order(&s, 255, 0, 1, 1, out, 4);
    if (!find(out, n, NAC_CLIM_ST_TEMP_FR, &value) || value != 11)
        return fail("2-zone temp right inc");
    s.temp_left = NAC_CLIM_TEMP_MAX;
    n = nac_climate_apply_order(&s, NAC_CLIM_ORD_TEMP_FL_INC, 0, 1, 1, out, 4);
    if (!find(out, n, NAC_CLIM_ST_TEMP_FL, &value) || value != NAC_CLIM_TEMP_MAX)
        return fail("temp left clamp");

    /* Boot baseline must not fall through to DEFAULT=1's 10 for 641..656. */
    nac_climate_init(&s);
    {
        unsigned char b[4];
        if (nac_climate_encode(&s, NAC_CLIM_ST_AC, b, 4) != 1 || b[0] != 0)
            return fail("baseline ac on");
        if (nac_climate_encode(&s, NAC_CLIM_ST_FAN, b, 4) != 1 || b[0] != 0)
            return fail("baseline fan auto");
        if (nac_climate_encode(&s, NAC_CLIM_ST_TEMP_FL, b, 4) != 1 || b[0] != 11)
            return fail("baseline temp");
        if (nac_climate_encode(&s, NAC_CLIM_ST_BODY, b, 4) != 1 || b[0] != 1)
            return fail("baseline body");
        if (nac_climate_encode(&s, 600, b, 4) != 0)
            return fail("unknown climate id");
    }

    printf("OK\n");
    return 0;
}
'''


class ClimateStateHeader(unittest.TestCase):
    def test_header_matches_mock_wiring_contract(self):
        source = MOCK.read_text()
        self.assertIn('#include "nac_climate_state.h"', source)
        self.assertIn('NAC_MOCK_CLIMATE', source)
        self.assertIn('NAC_MOCK_CLIMATE_STATUS', source)
        self.assertIn('NAC_MOCK_VEHICLE_CLIMATE_STATE', source)
        self.assertIn('nac_climate_encode', source)
        build = BUILD.read_text()
        self.assertIn('NAC_MOCK_CLIMATE', build)
        self.assertIn('NAC_MOCK_CLIMATE_STATUS', build)

    def test_pure_state_machine(self):
        compiler = shutil.which('cc') or shutil.which('gcc')
        if compiler is None:
            self.skipTest('no host C compiler')
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / 'climate_state_test.c'
            exe = Path(tmp) / 'climate_state_test'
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
