/* Pure stateful Drive / vehicle telemetry model for libNacMockVehicle.so.
 *
 * The shipped Drive app (DriveApplication + libDriveApi + libDiagnosisService,
 * 44.07.33.32) consumes vehicle telemetry through ISensorServer as raw byte
 * lists: multi-byte values are BIG-ENDIAN (retrieveSignalValue<T> reads byte 0
 * as the high byte) and each decoder validates a specific payload length.
 * The signal ids and grammars below were recovered from the shipped binaries:
 *
 *   id 368  speed                     2 bytes BE, 0.01 km/h units (6000 = 60.00)
 *   id 404  odometer                  3 bytes BE, 0.1 km units (421230 = 42123.0)
 *   id 487  fuel level                1 byte, 0..100 %
 *   id 755  autonomy/range            2 bytes BE, km (380)
 *   id 752  consumption valid         1 byte, nonzero = valid
 *   id 754  instant consumption       2 bytes BE, 0.1 L/100 units
 *   id 753  autonomy valid            1 byte, nonzero = valid
 *   id 811  trip 1 consumption        2 bytes BE, 0.1 L/100 units
 *   id 810  trip 1 distance           2 bytes BE, km
 *   id 809  trip 1 average speed      1 byte, km/h
 *   id 808  trip 2 consumption        2 bytes BE, 0.1 L/100 units
 *   id 807  trip 2 distance           2 bytes BE, km
 *   id 806  trip 2 average speed      1 byte, km/h
 *   id 812  Stop&Start stop time hour 1 byte
 *   id 813  Stop&Start stop time min  1 byte
 *   id 405  exterior temperature      raw byte, (raw - 80) * 0.5 C (handled in C)
 *   id 473  day/night                 1 byte
 *   id 346  battery autonomy          2 bytes BE, km (ICE: 0)
 *   id 744  battery level             1 byte, % (ICE: 0)
 *   id 715  SIG_ID_DMD_PAGE_CONS_XVV  1 byte, 0 = idle, 1 = stalk page demand
 *           (CLvvLogic::getCurrentLvvDmdStat / CRvvLogic::getCurrentRvvDmdStat;
 *           value 1 raises EV_SET_LVV_DEMAND and Drive shows DRIVE_0112)
 *   id 733  CXvvLogic program-request 1 byte, 0 = idle, 1 = EV_SET_XVV_DEMAND
 *
 * Driving-function push LEDs use separate order and status ids:
 *   order  = setSignals write emitted by the shipped PushLedLogic::writeToSensor
 *   status = signal registered by the shipped PushLedLogic for feedback
 * translateEnumValues() maps the raw status byte to OFF/ON per HMI enum:
 * group A (STT/LKA/PAS): raw 0 = OFF, raw 2 = ON (fixed);
 * group B (BSM/LPC/SBM/Ivtra/Rvv/...): raw 1 = OFF, raw 2 = ON;
 * ASR: raw 0 = OFF, raw 3 = ON.
 * Only verified pairs are listed; an order write with non-zero value selects
 * the ON state and zero selects OFF, publishing the status byte when it
 * changes.  No firmware bytes are involved: this is a mock vehicle input model.
 */
#ifndef NAC_DRIVE_STATE_H
#define NAC_DRIVE_STATE_H

/* Vehicle information / OBC sensor ids (DriveApplication afe6c07b...). */
#define NAC_DRV_SIG_EXT_TEMP       405
#define NAC_DRV_SIG_SPEED          368
#define NAC_DRV_SIG_ODOMETER       404
#define NAC_DRV_SIG_FUEL_LEVEL     487
#define NAC_DRV_SIG_RANGE          755
#define NAC_DRV_SIG_CONS_VALID     752
#define NAC_DRV_SIG_CONS_INST      754
#define NAC_DRV_SIG_AUTON_VALID    753
#define NAC_DRV_SIG_CONS_T1        811
#define NAC_DRV_SIG_DIST_T1        810
#define NAC_DRV_SIG_VIT_T1         809
#define NAC_DRV_SIG_CONS_T2        808
#define NAC_DRV_SIG_DIST_T2        807
#define NAC_DRV_SIG_VIT_T2         806
#define NAC_DRV_SIG_STT_HOUR       812
#define NAC_DRV_SIG_STT_MINUTE     813
#define NAC_DRV_SIG_DAY_NIGHT      473
#define NAC_DRV_SIG_BATT_AUTON     346
#define NAC_DRV_SIG_BATT_LEVEL     744
/* Stalk / page-demand ids. Idle is 0. NAC_MOCK_VEHICLE_DEFAULT=1 otherwise
 * answers 1 for these ids (they sit outside 600..699), which the shipped
 * DriveApplication treats as a live limiter/cruise/XVV page request. */
#define NAC_DRV_SIG_DMD_PAGE_CONS_XVV  715
#define NAC_DRV_SIG_XVV_PROG_REQ       733

/* Driving-function order -> status pairs (status byte values per HMI enum). */
#define NAC_DRV_PUSH_CITYPARK      0
#define NAC_DRV_PUSH_BSM           1
#define NAC_DRV_PUSH_STT           2
#define NAC_DRV_PUSH_DSG           3
#define NAC_DRV_PUSH_ARTIV         4
#define NAC_DRV_PUSH_LKA           5
#define NAC_DRV_PUSH_LPC           6
#define NAC_DRV_PUSH_PAS           7
#define NAC_DRV_PUSH_RVV           8
#define NAC_DRV_PUSH_SBM           9
#define NAC_DRV_PUSH_ASR           10
#define NAC_DRV_PUSH_COUNT         11

struct nac_drive_signal {
    int id;
    int value; /* raw status byte for push LED status updates */
};

/* Baseline vehicle / OBC state. */
struct nac_drive_state {
    int ignition;            /* 0 off, 1 run */
    int engine_running;      /* 0/1 */
    char prnd;               /* 'P' / 'R' / 'N' / 'D' */
    int speed_centi_kph;     /* 368: 0.01 km/h */
    int odometer_tenths_km;  /* 404: 0.1 km */
    int fuel_percent;        /* 487: 0..100 */
    int range_km;            /* 755: km */
    int exterior_temp_raw;   /* 405: (raw - 80) * 0.5 C */
    int coolant_temp_c;      /* 90 C (mock telemetry marker) */
    int doors_closed;        /* 1 = all doors closed */
    int ice_mode;            /* 1 = ICE (non-EV) profile */
    int day_night;           /* 473 */
    int stt_hours;           /* 812: 0..3 */
    int stt_minutes;         /* 813: 0..59 */
    int conso_valid;         /* 752: 1 = valid */
    int inst_consumption_raw;/* 754: 0.1 L/100 units */
    int auton_valid;         /* 753: 1 = valid */
    int trip1_cons_raw;      /* 811: 0.1 L/100 units */
    int trip1_dist_km;       /* 810: km */
    int trip1_vit_kph;       /* 809: km/h */
    int trip2_cons_raw;      /* 808: 0.1 L/100 units */
    int trip2_dist_km;       /* 807: km */
    int trip2_vit_kph;       /* 806: km/h */
    int batt_auton_km;       /* 346: km */
    int batt_level_pct;      /* 744: % */
    /* Stateful push LEDs. */
    int push_active[NAC_DRV_PUSH_COUNT];
};

struct nac_drive_push_def {
    int order_id;
    int status_id;
    int raw_off;
    int raw_on;
};

/* Order ids recovered from DriveApplication PushLedLogic::writeToSensor /
 * writeCityParkEvent; status ids recovered from the app's registerFor list.
 * (Check/other LEDs without a verified feedback status are not faked here.) */
static const struct nac_drive_push_def nac_drive_push_defs[NAC_DRV_PUSH_COUNT] = {
    /* CityPark: order 127, status 447 (raw ON/OFF per CityPark HMI enum) */
    { 127, 447, 0, 2 },
    /* BSM/SAM: order 118, status 624, group B raw OFF=1 ON=2 */
    { 118, 624, 1, 2 },
    /* STT: order 129, status 627, group A raw OFF=0 ON=2 */
    { 129, 627, 0, 2 },
    /* DSG/DSGI: order 128, status? (not in observed single-id list) */
    { 128, 0,   1, 2 },
    /* ARTIV/Ivtra: order 111, status 625, group B */
    { 111, 625, 1, 2 },
    /* LKA: order 223, status 628, group A */
    { 223, 628, 0, 2 },
    /* LPC/ULCA: order 119, status 622, group B */
    { 119, 622, 1, 2 },
    /* PAS/AAS: order 121, status 621, group A */
    { 121, 621, 0, 2 },
    /* RLVV/RVV: order 137, status 848, group B */
    { 137, 848, 1, 2 },
    /* SBM/CAFR SmartBeam: order 120, status 626, group B */
    { 120, 626, 1, 2 },
    /* ASR: order 236, status 833, ASR raw OFF=0 ON=3 */
    { 236, 833, 0, 3 },
};

static void nac_drive_init(struct nac_drive_state *s, int ice_mode)
{
    int i;
    s->ignition = 1;
    s->engine_running = 1;
    s->prnd = 'D';
    s->speed_centi_kph = 6000;      /* 60.00 km/h */
    s->odometer_tenths_km = 421230; /* 42123.0 km */
    s->fuel_percent = 62;
    s->range_km = 380;
    s->exterior_temp_raw = 121;     /* 20.5 C */
    s->coolant_temp_c = 90;
    s->doors_closed = 1;
    s->ice_mode = ice_mode ? 1 : 0;
    s->day_night = 1;
    s->stt_hours = 0;
    s->stt_minutes = 15;
    s->conso_valid = 1;
    s->inst_consumption_raw = 72;   /* 7.2 L/100 km */
    s->auton_valid = 1;
    s->trip1_cons_raw = 68;         /* 6.8 */
    s->trip1_dist_km = 128;
    s->trip1_vit_kph = 68;
    s->trip2_cons_raw = 64;         /* 6.4 */
    s->trip2_dist_km = 46;
    s->trip2_vit_kph = 64;
    s->batt_auton_km = 0;
    s->batt_level_pct = 0;
    for (i = 0; i < NAC_DRV_PUSH_COUNT; i++) s->push_active[i] = 0;
}

static int nac_drive_clamp(int v, int lo, int hi)
{
    if (v < lo) return lo;
    if (v > hi) return hi;
    return v;
}

static int nac_drive_emit(struct nac_drive_signal *out, int max_out,
                          int *n, int id, int value)
{
    if (*n >= max_out) return 0;
    out[*n].id = id;
    out[*n].value = value;
    (*n)++;
    return 1;
}

/* Encode a baseline sensor payload from the model.  Returns byte count or 0
 * when this id is not part of the model. */
static int nac_drive_encode(const struct nac_drive_state *s, int id,
                            unsigned char *buf, int max)
{
    int v;
    if (max < 1) return 0;
    switch (id) {
    case NAC_DRV_SIG_SPEED:
        v = nac_drive_clamp(s->speed_centi_kph, 0, 65535);
        if (max < 2) return 0;
        buf[0] = (unsigned char)((v >> 8) & 0xff);
        buf[1] = (unsigned char)(v & 0xff);
        return 2;
    case NAC_DRV_SIG_ODOMETER:
        v = nac_drive_clamp(s->odometer_tenths_km, 0, 0xffffff);
        if (max < 3) return 0;
        buf[0] = (unsigned char)((v >> 16) & 0xff);
        buf[1] = (unsigned char)((v >> 8) & 0xff);
        buf[2] = (unsigned char)(v & 0xff);
        return 3;
    case NAC_DRV_SIG_FUEL_LEVEL:
        buf[0] = (unsigned char)nac_drive_clamp(s->fuel_percent, 0, 100);
        return 1;
    case NAC_DRV_SIG_RANGE:
        v = nac_drive_clamp(s->range_km, 0, 65535);
        if (max < 2) return 0;
        buf[0] = (unsigned char)((v >> 8) & 0xff);
        buf[1] = (unsigned char)(v & 0xff);
        return 2;
    case NAC_DRV_SIG_CONS_VALID:
        buf[0] = (unsigned char)(s->conso_valid ? 1 : 0);
        return 1;
    case NAC_DRV_SIG_CONS_INST:
        v = nac_drive_clamp(s->inst_consumption_raw, 0, 65535);
        if (max < 2) return 0;
        buf[0] = (unsigned char)((v >> 8) & 0xff);
        buf[1] = (unsigned char)(v & 0xff);
        return 2;
    case NAC_DRV_SIG_AUTON_VALID:
        buf[0] = (unsigned char)(s->auton_valid ? 1 : 0);
        return 1;
    case NAC_DRV_SIG_CONS_T1:
        v = nac_drive_clamp(s->trip1_cons_raw, 0, 65535);
        if (max < 2) return 0;
        buf[0] = (unsigned char)((v >> 8) & 0xff);
        buf[1] = (unsigned char)(v & 0xff);
        return 2;
    case NAC_DRV_SIG_DIST_T1:
        v = nac_drive_clamp(s->trip1_dist_km, 0, 65535);
        if (max < 2) return 0;
        buf[0] = (unsigned char)((v >> 8) & 0xff);
        buf[1] = (unsigned char)(v & 0xff);
        return 2;
    case NAC_DRV_SIG_VIT_T1:
        buf[0] = (unsigned char)nac_drive_clamp(s->trip1_vit_kph, 0, 250);
        return 1;
    case NAC_DRV_SIG_CONS_T2:
        v = nac_drive_clamp(s->trip2_cons_raw, 0, 65535);
        if (max < 2) return 0;
        buf[0] = (unsigned char)((v >> 8) & 0xff);
        buf[1] = (unsigned char)(v & 0xff);
        return 2;
    case NAC_DRV_SIG_DIST_T2:
        v = nac_drive_clamp(s->trip2_dist_km, 0, 65535);
        if (max < 2) return 0;
        buf[0] = (unsigned char)((v >> 8) & 0xff);
        buf[1] = (unsigned char)(v & 0xff);
        return 2;
    case NAC_DRV_SIG_VIT_T2:
        buf[0] = (unsigned char)nac_drive_clamp(s->trip2_vit_kph, 0, 250);
        return 1;
    case NAC_DRV_SIG_STT_HOUR:
        buf[0] = (unsigned char)nac_drive_clamp(s->stt_hours, 0, 3);
        return 1;
    case NAC_DRV_SIG_STT_MINUTE:
        buf[0] = (unsigned char)nac_drive_clamp(s->stt_minutes, 0, 59);
        return 1;
    case NAC_DRV_SIG_DAY_NIGHT:
        buf[0] = (unsigned char)(s->day_night ? 1 : 0);
        return 1;
    case NAC_DRV_SIG_BATT_AUTON:
        v = nac_drive_clamp(s->batt_auton_km, 0, 65535);
        if (max < 2) return 0;
        buf[0] = (unsigned char)((v >> 8) & 0xff);
        buf[1] = (unsigned char)(v & 0xff);
        return 2;
    case NAC_DRV_SIG_BATT_LEVEL:
        buf[0] = (unsigned char)nac_drive_clamp(s->batt_level_pct, 0, 100);
        return 1;
    case NAC_DRV_SIG_DMD_PAGE_CONS_XVV:
    case NAC_DRV_SIG_XVV_PROG_REQ:
        /* Boot baseline: no stalk / page demand. */
        buf[0] = 0;
        return 1;
    default:
        break;
    }
    /* Initial push LED status values (raw OFF) until an order write changes
     * them; explicit extras/setSignals overrides still win in the caller. */
    {
        int i;
        for (i = 0; i < NAC_DRV_PUSH_COUNT; i++) {
            const struct nac_drive_push_def *d = &nac_drive_push_defs[i];
            if (d->status_id > 0 && d->status_id == id) {
                buf[0] = (unsigned char)(s->push_active[i] ? d->raw_on : d->raw_off);
                return 1;
            }
        }
    }
    return 0;
}

/* Apply one Driving-function order write.  Returns the number of status
 * signals to publish in out[0..n); an order write only emits when the
 * maintained ON/OFF state actually changes. */
static int nac_drive_apply_order(struct nac_drive_state *s, int id, int value,
                                 struct nac_drive_signal *out, int max_out)
{
    int i, n = 0;
    for (i = 0; i < NAC_DRV_PUSH_COUNT; i++) {
        const struct nac_drive_push_def *d = &nac_drive_push_defs[i];
        int active;
        if (d->order_id != id) continue;
        active = value ? 1 : 0;
        if (s->push_active[i] == active) return 0;
        s->push_active[i] = active;
        if (d->status_id > 0)
            nac_drive_emit(out, max_out, &n, d->status_id,
                           active ? d->raw_on : d->raw_off);
        return n;
    }
    return 0;
}

/* Geometry helper for tests / markers: current odometer in km * 1000. */
static int nac_drive_odometer_metres(const struct nac_drive_state *s)
{
    return s->odometer_tenths_km * 100;
}

#endif /* NAC_DRIVE_STATE_H */
