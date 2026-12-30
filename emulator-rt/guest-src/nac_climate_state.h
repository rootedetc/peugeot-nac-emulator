// SPDX-License-Identifier: GPL-3.0-or-later
/* Climate signal scale and order IDs informed by DrumSlayers/psa-nac-emulator,
 * car/bsi.py (GPL-3.0-or-later). */
/* Pure Climate order -> maintained state -> status signal mapping.
 *
 * The shipped ClimateApplication writes short command pulses to order signal
 * ids (e.g. ORD_CLIM_AIR_CONDITIONING 265: 1 on press, 0 on release) and reads
 * the resulting state back from separate status ids registered with
 * ISensorServer.registerFor (e.g. SIG_ID_DMD_AC 641). The real vehicle (BSI /
 * FMUX) owns that translation; this emulator-side model stands in for it so
 * the stock UI can show a maintained A/C, fan, AUTO, recirculation and
 * temperature state instead of a lost command pulse.
 *
 * Signal ids are verified against the shipped 44.07.33.32 binaries:
 *   orders  : ClimateApplication CClimateAcFunctionLogic /
 *             CAirFlowFunctionLogic / CTemperatureFunctionLogic order maps
 *             (_INIT_6 airflow QMap: enum 0..5 -> 257,258,275,261,260,259;
 *             ClimateApiLowerLayerOvip::fanUp/fanDown/head/body/feet send
 *             those enums). AC remains 265 (observed setSignals).
 *   status  : the app's own registerFor list (24 ids, incl. 641..656)
 *   values  : EClimAcInfoStateForHmi (Auto_Comfort 0, Auto_Visibility 1,
 *             OFF 2 -> the API treats 0/1 as enabled and 2 as disabled),
 *             EClimAcMaxInfoStateForHmi (0/1), EAirRecyclingDisplayValues
 *             (FORCED_OPEN 2, FORCED_CLOSED 3) and SIG_ID_PULS_AV 0..9.
 *
 * No firmware bytes are involved; this is a mock vehicle input model.
 */
#ifndef NAC_CLIMATE_STATE_H
#define NAC_CLIMATE_STATE_H

/* Climate order signal ids written by the shipped ClimateApplication. */
#define NAC_CLIM_ORD_TEMP_FL_INC   253
#define NAC_CLIM_ORD_TEMP_FL_DEC   254
#define NAC_CLIM_ORD_TEMP_FR_INC   255
#define NAC_CLIM_ORD_AIRFLOW_INC   257
#define NAC_CLIM_ORD_AIRFLOW_DEC   258
#define NAC_CLIM_ORD_FEET          259
#define NAC_CLIM_ORD_BODY          260
#define NAC_CLIM_ORD_HEAD          261
#define NAC_CLIM_ORD_RECIRC        262
#define NAC_CLIM_ORD_MONO          264
#define NAC_CLIM_ORD_AC            265
#define NAC_CLIM_ORD_AUTO          266
#define NAC_CLIM_ORD_AC_MAX        270
#define NAC_CLIM_ORD_TEMP_FR_DEC   256
#define NAC_CLIM_ORD_AIRFLOW_LEVEL 275
#define NAC_CLIM_ORD_CLIMATE_ONOFF 278

/* Climate status signal ids read back by the shipped ClimateApplication. */
#define NAC_CLIM_ST_AC            641
#define NAC_CLIM_ST_AC_MAX        643
#define NAC_CLIM_ST_MONO          644
#define NAC_CLIM_ST_TEMP_FL       645
#define NAC_CLIM_ST_TEMP_FR       647
#define NAC_CLIM_ST_RECIRC        649
#define NAC_CLIM_ST_FAN           650
#define NAC_CLIM_ST_DIST_AVG      651
#define NAC_CLIM_ST_DIST_AVD      652
#define NAC_CLIM_ST_HEAD          653
#define NAC_CLIM_ST_BODY          654
#define NAC_CLIM_ST_FEET          655

#define NAC_CLIM_FAN_AUTO  0
#define NAC_CLIM_FAN_OFF   1
#define NAC_CLIM_FAN_MIN   2
#define NAC_CLIM_FAN_MAX   9
#define NAC_CLIM_TEMP_MIN  0
#define NAC_CLIM_TEMP_MAX  22

struct nac_climate_state {
    int zones;       /* 1 = mono-zone (default), 2 = bi-zone */
    int ac;          /* maintained A/C compressor request */
    int ac_max;      /* A/C max */
    int auto_mode;   /* AUTO / automatic fan and distribution */
    int mono;        /* monozone */
    int recirc;      /* recirculation intake (FORCED_OPEN) */
    int climate_on;  /* climate system on/off */
    int fan_before_off;
    int fan;         /* SIG_ID_PULS_AV: 0 auto, 1 off, 2..9 manual */
    int temp_left;   /* front-left setpoint level 0..22 */
    int temp_right;  /* front-right setpoint level 0..22 */
    int head;        /* front-left head distribution */
    int body;        /* front-left body/face distribution */
    int feet;        /* front-left feet distribution */
};

struct nac_climate_signal {
    int id;
    int value;
};

static void nac_climate_init_zones(struct nac_climate_state *state, int zones)
{
    state->zones = (zones == 2) ? 2 : 1;
    state->ac = 1;
    state->ac_max = 0;
    state->auto_mode = 1;
    state->mono = 0;
    state->recirc = 0;
    state->climate_on = 1;
    state->fan = NAC_CLIM_FAN_AUTO;
    state->fan_before_off = NAC_CLIM_FAN_AUTO;
    state->temp_left = 11;
    state->temp_right = 11;
    state->head = 0;
    state->body = 1;
    state->feet = 1;
}

static void nac_climate_init(struct nac_climate_state *state)
{
    nac_climate_init_zones(state, 1);
}

/* Baseline status bytes for getSignals/newSignalNotification before any
 * order write. DEFAULT=1 otherwise answers 10 for ids 600..699, which the
 * climate decoders reject. Returns byte count or 0 when id is not modelled. */
static int nac_climate_encode(const struct nac_climate_state *state, int id,
                              unsigned char *buf, int max)
{
    if (max < 1) return 0;
    switch (id) {
    case NAC_CLIM_ST_AC:
        buf[0] = (unsigned char)(state->ac ? 0 : 2);
        return 1;
    case NAC_CLIM_ST_AC_MAX:
        buf[0] = (unsigned char)(state->ac_max ? 1 : 0);
        return 1;
    case NAC_CLIM_ST_MONO:
        buf[0] = (unsigned char)(state->mono ? 1 : 0);
        return 1;
    case NAC_CLIM_ST_TEMP_FL:
        buf[0] = (unsigned char)state->temp_left;
        return 1;
    case NAC_CLIM_ST_TEMP_FR:
        buf[0] = (unsigned char)state->temp_right;
        return 1;
    case NAC_CLIM_ST_RECIRC:
        buf[0] = (unsigned char)(state->recirc ? 2 : 3);
        return 1;
    case NAC_CLIM_ST_FAN:
        buf[0] = (unsigned char)state->fan;
        return 1;
    case NAC_CLIM_ST_DIST_AVG:
    case NAC_CLIM_ST_DIST_AVD:
        buf[0] = (unsigned char)(state->auto_mode ? 2 : 1);
        return 1;
    case NAC_CLIM_ST_HEAD:
        buf[0] = (unsigned char)(state->head ? 1 : 0);
        return 1;
    case NAC_CLIM_ST_BODY:
        buf[0] = (unsigned char)(state->body ? 1 : 0);
        return 1;
    case NAC_CLIM_ST_FEET:
        buf[0] = (unsigned char)(state->feet ? 1 : 0);
        return 1;
    default:
        return 0;
    }
}

static int nac_climate_clamp(int value, int low, int high)
{
    if (value < low) return low;
    if (value > high) return high;
    return value;
}

static int nac_climate_is_press(int previous, int has_previous, int value)
{
    /* Orders are pulses: 1 on press, 0 on release. Act once on the rising
     * edge so a release never undoes the maintained state. */
    return value == 1 && (!has_previous || previous != 1);
}

static int nac_climate_emit(struct nac_climate_signal *out, int max_out,
                            int *count, int id, int value)
{
    if (*count >= max_out) return 0;
    out[*count].id = id;
    out[*count].value = value;
    (*count)++;
    return 1;
}

/* Apply one order write. Returns the number of status signals to publish in
 * out[0..n). out must have room for at least 4 entries. */
static int nac_climate_apply_order(struct nac_climate_state *state,
                                   int id, int previous, int has_previous,
                                   int value, struct nac_climate_signal *out,
                                   int max_out)
{
    int n = 0;
    int press = nac_climate_is_press(previous, has_previous, value);

    switch (id) {
    case NAC_CLIM_ORD_AC:
        if (!press) break;
        state->ac = !state->ac;
        /* 0..1 both map to airConditionEnabled=true in the stock API;
         * 2 is ST_CLIM_AIR_CONDITIONING_OFF. */
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_AC, state->ac ? 0 : 2);
        break;
    case NAC_CLIM_ORD_AC_MAX:
        if (!press) break;
        state->ac_max = !state->ac_max;
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_AC_MAX,
                         state->ac_max ? 1 : 0);
        break;
    case NAC_CLIM_ORD_AUTO:
        if (!press) break;
        state->auto_mode = 1;
        state->fan = NAC_CLIM_FAN_AUTO;
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_FAN, state->fan);
        /* AutomaticModeDisplayingLogic reads DISTRIBUTION_AVG/AVD: value 1
         * reports Inactive, a value >= 2 reports Active. */
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_DIST_AVG,
                         state->auto_mode ? 2 : 1);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_DIST_AVD,
                         state->auto_mode ? 2 : 1);
        break;
    case NAC_CLIM_ORD_RECIRC:
        if (!press) break;
        state->recirc = !state->recirc;
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_RECIRC,
                         state->recirc ? 2 : 3);
        break;
    case NAC_CLIM_ORD_MONO:
        if (!press) break;
        state->mono = !state->mono;
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_MONO,
                         state->mono ? 1 : 0);
        break;
    case NAC_CLIM_ORD_CLIMATE_ONOFF:
        if (!press) break;
        state->climate_on = !state->climate_on;
        if (!state->climate_on) {
            state->fan_before_off = state->fan;
            state->fan = NAC_CLIM_FAN_OFF;
        } else state->fan = state->fan_before_off;
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_FAN, state->fan);
        break;
    case NAC_CLIM_ORD_AIRFLOW_INC:
        if (!press) break;
        state->fan = nac_climate_clamp(
            (state->fan == NAC_CLIM_FAN_AUTO ? 3 : state->fan) + 1,
            NAC_CLIM_FAN_MIN, NAC_CLIM_FAN_MAX);
        state->auto_mode = 0;
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_FAN, state->fan);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_DIST_AVG, 1);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_DIST_AVD, 1);
        break;
    case NAC_CLIM_ORD_AIRFLOW_DEC:
        if (!press) break;
        state->fan = nac_climate_clamp(
            (state->fan == NAC_CLIM_FAN_AUTO ? 3 : state->fan) - 1,
            NAC_CLIM_FAN_MIN, NAC_CLIM_FAN_MAX);
        state->auto_mode = 0;
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_FAN, state->fan);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_DIST_AVG, 1);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_DIST_AVD, 1);
        break;
    case NAC_CLIM_ORD_AIRFLOW_LEVEL:
        if (value < NAC_CLIM_FAN_MIN || value > NAC_CLIM_FAN_MAX) break;
        state->fan = value;
        state->auto_mode = 0;
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_FAN, state->fan);
        break;
    case NAC_CLIM_ORD_HEAD:
        if (!press) break;
        state->head = !state->head;
        state->auto_mode = 0;
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_HEAD, state->head ? 1 : 0);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_DIST_AVG, 1);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_DIST_AVD, 1);
        break;
    case NAC_CLIM_ORD_BODY:
        if (!press) break;
        state->body = !state->body;
        state->auto_mode = 0;
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_BODY, state->body ? 1 : 0);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_DIST_AVG, 1);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_DIST_AVD, 1);
        break;
    case NAC_CLIM_ORD_FEET:
        if (!press) break;
        state->feet = !state->feet;
        state->auto_mode = 0;
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_FEET, state->feet ? 1 : 0);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_DIST_AVG, 1);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_DIST_AVD, 1);
        break;
    case NAC_CLIM_ORD_TEMP_FL_INC:
        if (!press) break;
        state->temp_left = nac_climate_clamp(state->temp_left + 1,
                                             NAC_CLIM_TEMP_MIN,
                                             NAC_CLIM_TEMP_MAX);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_TEMP_FL,
                         state->temp_left);
        if (state->zones == 1 || state->mono) {
            state->temp_right = state->temp_left;
            nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_TEMP_FR,
                             state->temp_right);
        }
        break;
    case NAC_CLIM_ORD_TEMP_FL_DEC:
        if (!press) break;
        state->temp_left = nac_climate_clamp(state->temp_left - 1,
                                             NAC_CLIM_TEMP_MIN,
                                             NAC_CLIM_TEMP_MAX);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_TEMP_FL,
                         state->temp_left);
        if (state->zones == 1 || state->mono) {
            state->temp_right = state->temp_left;
            nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_TEMP_FR,
                             state->temp_right);
        }
        break;
    case NAC_CLIM_ORD_TEMP_FR_INC:
        if (!press) break;
        state->temp_right = nac_climate_clamp(state->temp_right + 1,
                                              NAC_CLIM_TEMP_MIN,
                                              NAC_CLIM_TEMP_MAX);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_TEMP_FR,
                         state->temp_right);
        if (state->zones == 1) {
            state->temp_left = state->temp_right;
            nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_TEMP_FL,
                             state->temp_left);
        }
        break;
    case NAC_CLIM_ORD_TEMP_FR_DEC:
        if (!press) break;
        state->temp_right = nac_climate_clamp(state->temp_right - 1,
                                              NAC_CLIM_TEMP_MIN,
                                              NAC_CLIM_TEMP_MAX);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_TEMP_FR,
                         state->temp_right);
        if (state->zones == 1) {
            state->temp_left = state->temp_right;
            nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_TEMP_FL,
                             state->temp_left);
        }
        break;
    default:
        break;
    }
    return n;
}

#endif /* NAC_CLIMATE_STATE_H */
