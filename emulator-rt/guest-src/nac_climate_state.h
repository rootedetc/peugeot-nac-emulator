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
#define NAC_CLIM_ORD_TEMP_FL_INC   254
#define NAC_CLIM_ORD_TEMP_FL_DEC   255
#define NAC_CLIM_ORD_TEMP_FR_INC   256
#define NAC_CLIM_ORD_AIRFLOW_INC   258
#define NAC_CLIM_ORD_AIRFLOW_LEVEL 261
#define NAC_CLIM_ORD_RECIRC        262
#define NAC_CLIM_ORD_MONO          264
#define NAC_CLIM_ORD_AC            265
#define NAC_CLIM_ORD_AUTO          266
#define NAC_CLIM_ORD_AC_MAX        267
#define NAC_CLIM_ORD_TEMP_FR_DEC   272
#define NAC_CLIM_ORD_AIRFLOW_DEC   275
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

#define NAC_CLIM_FAN_MAX   8
#define NAC_CLIM_FAN_AUTO  9
#define NAC_CLIM_TEMP_MIN  0
#define NAC_CLIM_TEMP_MAX  22

struct nac_climate_state {
    int ac;          /* maintained A/C compressor request */
    int ac_max;      /* A/C max */
    int auto_mode;   /* AUTO / automatic fan and distribution */
    int mono;        /* monozone */
    int recirc;      /* recirculation intake (FORCED_OPEN) */
    int climate_on;  /* climate system on/off */
    int fan;         /* SIG_ID_PULS_AV 0..8, 9 = auto */
    int temp_left;   /* front-left setpoint level 0..22 */
    int temp_right;  /* front-right setpoint level 0..22 */
};

struct nac_climate_signal {
    int id;
    int value;
};

static void nac_climate_init(struct nac_climate_state *state)
{
    state->ac = 0;
    state->ac_max = 0;
    state->auto_mode = 0;
    state->mono = 0;
    state->recirc = 0;
    state->climate_on = 1;
    state->fan = 2;
    state->temp_left = 10;
    state->temp_right = 10;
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
        state->auto_mode = !state->auto_mode;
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
        break;
    case NAC_CLIM_ORD_AIRFLOW_INC:
        if (!press) break;
        if (state->fan == NAC_CLIM_FAN_AUTO) state->fan = NAC_CLIM_FAN_MAX;
        else state->fan = nac_climate_clamp(state->fan + 1, 0, NAC_CLIM_FAN_MAX);
        state->auto_mode = 0;
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_FAN, state->fan);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_DIST_AVG, 1);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_DIST_AVD, 1);
        break;
    case NAC_CLIM_ORD_AIRFLOW_DEC:
        if (!press) break;
        state->fan = nac_climate_clamp(state->fan - 1, 0, NAC_CLIM_FAN_MAX);
        state->auto_mode = 0;
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_FAN, state->fan);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_DIST_AVG, 1);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_DIST_AVD, 1);
        break;
    case NAC_CLIM_ORD_AIRFLOW_LEVEL:
        if (value < 2 || value > NAC_CLIM_FAN_AUTO) break;
        state->fan = value;
        state->auto_mode = 0;
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_FAN, state->fan);
        break;
    case NAC_CLIM_ORD_TEMP_FL_INC:
        if (!press) break;
        state->temp_left = nac_climate_clamp(state->temp_left + 1,
                                             NAC_CLIM_TEMP_MIN,
                                             NAC_CLIM_TEMP_MAX);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_TEMP_FL,
                         state->temp_left);
        break;
    case NAC_CLIM_ORD_TEMP_FL_DEC:
        if (!press) break;
        state->temp_left = nac_climate_clamp(state->temp_left - 1,
                                             NAC_CLIM_TEMP_MIN,
                                             NAC_CLIM_TEMP_MAX);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_TEMP_FL,
                         state->temp_left);
        break;
    case NAC_CLIM_ORD_TEMP_FR_INC:
        if (!press) break;
        state->temp_right = nac_climate_clamp(state->temp_right + 1,
                                              NAC_CLIM_TEMP_MIN,
                                              NAC_CLIM_TEMP_MAX);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_TEMP_FR,
                         state->temp_right);
        break;
    case NAC_CLIM_ORD_TEMP_FR_DEC:
        if (!press) break;
        state->temp_right = nac_climate_clamp(state->temp_right - 1,
                                              NAC_CLIM_TEMP_MIN,
                                              NAC_CLIM_TEMP_MAX);
        nac_climate_emit(out, max_out, &n, NAC_CLIM_ST_TEMP_FR,
                         state->temp_right);
        break;
    default:
        break;
    }
    return n;
}

#endif /* NAC_CLIMATE_STATE_H */
