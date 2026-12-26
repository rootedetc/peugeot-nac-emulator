/* nac_radio_mock.c — mock BRS radio middleware for the NAC QEMU lane.
 *
 * The shipped RadioApp loads libRadioServicesPlugin.so, whose CTunerImpl /
 * CTunerExtendedImpl / CTunerTMCImpl / CRadioHWImpl create QDBusAbstractInterface
 * proxies for the REAL Continental radio middleware (brsCore):
 *
 *   name   com.continental_corporation.DBus.radioservices.RadioMessageService
 *   path   /RadioServicesDBusServer
 *   iface  com.continental_corporation.DBus.RadioMessageInterface
 *   method radioCommand(ay)                    (NoReply)
 *   signal radioMessage(ay)                    (serialized status frames)
 *
 *   name   ...radioservices.HwModule   path /ModuleHwInfo
 *   name   ...radioservices.TMCService path /TMCDBusServer
 *
 * brsCore itself is the real hardware middleware (libav-i2c-d3-hs / libssw-i2c)
 * and cannot run without the tuner I2C device. This helper is a mock *service*
 * with the real names and wire format; it draws no pixels and patches nothing.
 * It is preloaded into a sacrificial busybox (same -nostdlib pattern as
 * libNacRegReply.so) and holds the names for the whole session.
 *
 * Wire format pinned from libRadioServicesPlugin.so
 * (SHA-256 10932e64d58807c35faa292ea10c1fd68ecf62a4abd64e79f7c3beea90275ab8):
 *   - QDataStream::setByteOrder(QDataStream::BigEndian) (0x2af1c, 0x2bd3c)
 *   - Status opcodes from CDBusSerializer::initDeserializeHash (0x29ae0) and
 *     initDeserializeHashExtended (0x2afa0) are req_op + 1:
 *       0x04 areaChanged                     0x06 availableBandStatus
 *       0x09 AMMixedMode                     0x0b bandRangeChanged
 *       0x0d tunerRDSModeStatus              0x0f tunerTunersCount
 *       0x11/0x13/0xaa tunerTuneInformation  0x17 tunerSearchIndication
 *       0x22 listBuildProgress               0x24 tunerStationListStatus
 *       0x25 tunerListInformation            0x30/0x33 announcementInfo
 *       0x43 tunerPresetListStatus           0x47 tunerPresetListInformation
 *       0x55 userConfigurationChanged        0x57 restoreToFactoryStatus
 *       0x61/0x62 tunerRadioTextStatus       0xa2/0xa3 tunerState
 *       0xac tunerTuneInformationStatus      (0xE1 0x05) diagQualityStatus
 *   - NameInfo (CDBusSerializer::nameDecode @ 0x247dc):
 *       u16 flags (BE), u8 utf8_len, utf8_len raw UTF-8 bytes
 *   - RT_DLSNameInfo (CDBusSerializer::decodeRadioTextName @ 0x24d7c):
 *       u16 utf8_len (BE), utf8_len raw UTF-8 bytes
 *   - RadioTuner::ITuner enums (staticMetaObject @ 0x53564):
 *       EBandStatus: BAND_MW_ST=1, BAND_LW_ST=2, BAND_FM_ST=3
 *       EBandCommand: BAND_MW_CMD=1, BAND_LW_CMD=2, BAND_FM_CMD=3
 *       EListType: LIST_AM=0, LIST_FM=1, LIST_DAB=2, LIST_PRESETS=3
 *       ETunerState: STATE_IDLE=0
 *       ERadioTextSource: RADIOTEXT_RDS=0, ERadioTextState: RT_STATE_AVAILABLE=2
 *       EAudioType: AUDIO_STEREO=1
 *   - FM frequency units: kHz (e.g. 104300 = 104.30 MHz), matching QML
 *     `station.frequencyOrChannel / 1000`.
 *
 * Env:
 *   NAC_MOCK_RADIO_SECS   default 36000; <=0 disables
 *   NAC_MOCK_RADIO_DATA   0 = handshake only (no status frames); default 1
 *   NAC_MOCK_RADIO_TRACE  1 = print every received request (default 1)
 */
#ifndef NAC_RADIO_MOCK_HOST_TEST
extern int fprintf(void *, const char *, ...);
extern char *getenv(const char *);
extern long strtol(const char *, char **, int);
extern void _exit(int);
extern void *memset(void *, int, unsigned long);
extern unsigned long strlen(const char *);
typedef struct _IO_FILE FILE;
extern FILE *stderr;
#endif

typedef unsigned char uint8_t;
typedef unsigned short uint16_t;
typedef unsigned int uint32_t;
typedef unsigned long long uint64_t;
typedef void *pointer;

#define DBUS_BUS_SYSTEM 1
#define DBUS_MESSAGE_TYPE_METHOD_CALL 1
#define DBUS_TYPE_STRING 's'
#define DBUS_TYPE_BYTE 'y'
#define DBUS_TYPE_ARRAY ((int)'a')

#define RADIO_NAME \
    "com.continental_corporation.DBus.radioservices.RadioMessageService"
#define RADIO_PATH "/RadioServicesDBusServer"
#define RADIO_IFACE "com.continental_corporation.DBus.RadioMessageInterface"
#define HW_NAME "com.continental_corporation.DBus.radioservices.HwModule"
#define HW_PATH "/ModuleHwInfo"
#define HW_IFACE "com.continental_corporation.DBus.RadioHwModule"
#define TMC_NAME "com.continental_corporation.DBus.radioservices.TMCService"
#define TMC_PATH "/TMCDBusServer"
#define TMC_IFACE "com.continental_corporation.DBus.TMCMessageInterface"
#define AUDIOSRC_NAME \
    "com.continental_corporation.DBus.radioservices.AudioSource"
#define LIFECYCLE_NAME \
    "com.continental_corporation.DBus.radioservices.LifeCycleConsumer"
#define MODLOADER_NAME \
    "com.continental_corporation.DBus.radioservices.ModuleLoader"
#define PROFMGR_NAME \
    "com.continental_corporation.DBus.radioservices.ProfileManagerConsumer"

#define BAND_FM_ST 3U
#define LIST_FM 1U
#define NUM_FM_STATIONS 6
#define FM_MIN_KHZ 87500UL
#define FM_MAX_KHZ 108000UL
#define FM_STEP_KHZ 100U
#define TUNE_FLAG_UID        0x00000001UL
#define TUNE_FLAG_FREQ       0x00000004UL
#define TUNE_FLAG_NAME       0x00000020UL
#define TUNE_FLAG_PTY        0x00000040UL
#define TUNE_FLAG_RDS        0x00000080UL
#define TUNE_FLAG_AUDIO_ANN  0x00000100UL
#define TUNE_FLAG_AUDIO_TYPE 0x00000200UL
#define TUNE_FLAG_PRESET_IDX 0x00004000UL
#define TUNE_FLAGS_BASE      (TUNE_FLAG_UID | TUNE_FLAG_FREQ | TUNE_FLAG_NAME | \
                              TUNE_FLAG_PTY | TUNE_FLAG_RDS | \
                              TUNE_FLAG_AUDIO_ANN | TUNE_FLAG_AUDIO_TYPE)

struct nac_fm_station {
    uint16_t uid;
    uint32_t freq_khz;
    uint32_t pi;
    uint8_t pty;
    uint8_t rds_status;
    const char *ps;
    const char *rt;
};

/* Realistic mock European/French FM presets (data-only, G8-compliant). */
static const struct nac_fm_station k_fm_stations[NUM_FM_STATIONS] = {
    { 1,  87800UL, 0xF201UL,  1, 1, "F.INTER",  "France Inter 87.8 MHz" },
    { 2, 100300UL, 0xF220UL, 10, 1, "NRJ",      "NRJ Hit Music Only" },
    { 3, 104300UL, 0xF211UL,  1, 1, "RTL",      "RTL 104.3 MHz" },
    { 4, 104700UL, 0xF213UL,  1, 1, "EUROPE 1", "Europe 1 104.7 MHz" },
    { 5, 105100UL, 0xF204UL, 10, 1, "FIP",      "FIP 105.1 MHz" },
    { 6, 105500UL, 0xF206UL,  1, 1, "F.INFO",   "France Info 105.5 MHz" },
};

static int g_cur_station = 0;
static uint32_t g_cur_freq_khz = 0;
static int g_cur_preset_idx = 0;
static int g_preset_uids[NUM_FM_STATIONS] = { 1, 2, 3, 4, 5, 6 };

static int put_u8(unsigned char *f, int o, int cap, unsigned int v)
{
    if (o < 0 || o + 1 > cap) return -1;
    f[o++] = (unsigned char)v;
    return o;
}

static int put_u16(unsigned char *f, int o, int cap, unsigned int v)
{
    if (o < 0 || o + 2 > cap) return -1;
    f[o++] = (unsigned char)(v >> 8);
    f[o++] = (unsigned char)v;
    return o;
}

static int put_u32(unsigned char *f, int o, int cap, unsigned long v)
{
    if (o < 0 || o + 4 > cap) return -1;
    f[o++] = (unsigned char)(v >> 24);
    f[o++] = (unsigned char)(v >> 16);
    f[o++] = (unsigned char)(v >> 8);
    f[o++] = (unsigned char)v;
    return o;
}

static int put_header(unsigned char *f, int cap, unsigned char hdr,
                      unsigned char status_op)
{
    int o = 0;
    o = put_u8(f, o, cap, hdr);
    o = put_u8(f, o, cap, status_op);
    o = put_u16(f, o, cap, 0);
    return o;
}

/* CDBusSerializer::nameDecode (0x247dc):
 *   u16 flags (BE), u8 len, len raw UTF-8 bytes. */
static int put_name_info(unsigned char *f, int o, int cap, const char *s)
{
    int n = 0, i;
    while (s && s[n]) n++;
    if (n > 255) n = 255;
    o = put_u16(f, o, cap, 0);
    o = put_u8(f, o, cap, (unsigned int)n);
    if (o < 0 || o + n > cap) return -1;
    for (i = 0; i < n; i++) f[o++] = (unsigned char)s[i];
    return o;
}

/* CDBusSerializer::decodeRadioTextName (0x24d7c):
 *   u16 len (BE), len raw UTF-8 bytes. */
static int put_rt_name(unsigned char *f, int o, int cap, const char *s)
{
    int n = 0, i;
    while (s && s[n]) n++;
    if (n > 255) n = 255;
    o = put_u16(f, o, cap, (unsigned int)n);
    if (o < 0 || o + n > cap) return -1;
    for (i = 0; i < n; i++) f[o++] = (unsigned char)s[i];
    return o;
}

static int station_index_for_uid(uint16_t uid)
{
    int i;
    for (i = 0; i < NUM_FM_STATIONS; i++) {
        if (k_fm_stations[i].uid == uid) return i;
    }
    return -1;
}

static int station_index_for_freq(uint32_t freq_khz)
{
    int i;
    for (i = 0; i < NUM_FM_STATIONS; i++) {
        if (k_fm_stations[i].freq_khz == freq_khz) return i;
    }
    return -1;
}

static int preset_slot_for_uid(uint16_t uid)
{
    int i;
    for (i = 0; i < NUM_FM_STATIONS; i++) {
        if (g_preset_uids[i] == (int)uid) return i;
    }
    return -1;
}

static void nac_radio_state_reset(void)
{
    int i;
    g_cur_station = 0;
    g_cur_freq_khz = 0;
    g_cur_preset_idx = 0;
    for (i = 0; i < NUM_FM_STATIONS; i++)
        g_preset_uids[i] = (int)k_fm_stations[i].uid;
}

static int build_tuner_state(unsigned char *f, int cap)
{
    int o = put_header(f, cap, 0xE0, 0xA2);
    o = put_u8(f, o, cap, 0); /* STATE_IDLE */
    return o;
}

static int build_area(unsigned char *f, int cap)
{
    int o = put_header(f, cap, 0xE0, 0x04);
    o = put_u8(f, o, cap, 0); /* AT_AREA_WEUR */
    o = put_u8(f, o, cap, 0); /* DT_AREA_EU */
    return o;
}

static int build_available_bands(unsigned char *f, int cap)
{
    int o = put_header(f, cap, 0xE0, 0x06);
    o = put_u16(f, o, cap, 0x0001); /* FM available */
    o = put_u8(f, o, cap, 0x00);    /* no DAB grid */
    return o;
}

static int build_band_range(unsigned char *f, int cap)
{
    int o = put_header(f, cap, 0xE0, 0x0B);
    o = put_u16(f, o, cap, 0x0001);      /* BAND_FM_CMD = 3 */
    o = put_u32(f, o, cap, FM_MIN_KHZ);  /* 87500 kHz */
    o = put_u32(f, o, cap, FM_MAX_KHZ);  /* 108000 kHz */
    o = put_u8(f, o, cap, FM_STEP_KHZ);  /* 100 kHz manual step */
    o = put_u8(f, o, cap, FM_STEP_KHZ);  /* 100 kHz auto step */
    return o;
}

static int build_rds_mode(unsigned char *f, int cap)
{
    int o = put_header(f, cap, 0xE0, 0x0D);
    o = put_u8(f, o, cap, 0x0A); /* bit 1 RDS + bit 3 RadioText available */
    return o;
}

static int build_tuners_count(unsigned char *f, int cap,
                              unsigned char tuner_type)
{
    int o = put_header(f, cap, 0xE0, 0x0F);
    o = put_u8(f, o, cap, tuner_type); /* 0 = AMFM, 1 = DAB */
    o = put_u8(f, o, cap, tuner_type == 0 ? 1 : 0);
    return o;
}

static int build_user_config(unsigned char *f, int cap)
{
    int o = put_header(f, cap, 0xE0, 0x55);
    o = put_u8(f, o, cap, 1);  /* AM/FM AF on */
    o = put_u8(f, o, cap, 0);  /* skipped byte */
    o = put_u16(f, o, cap, 0); /* ann mask */
    o = put_u8(f, o, cap, 0);  /* autoswitch */
    o = put_u8(f, o, cap, 0);  /* DAB AF */
    o = put_u16(f, o, cap, 1); /* RadioText enabled */
    return o;
}

/* CDBusSerializer::tunerTuneInformation (0x24f70), status ops 0x11/0x13/0xAA/0xAC. */
static int build_tune_info(unsigned char *f, int cap, unsigned char status_op)
{
    const struct nac_fm_station *st = &k_fm_stations[g_cur_station];
    uint32_t freq_khz = g_cur_freq_khz ? g_cur_freq_khz : st->freq_khz;
    unsigned long flags = TUNE_FLAGS_BASE;
    uint16_t preset_idx = 0;
    const char *ps = st->ps;
    int o;
    if (g_cur_preset_idx >= 0) {
        flags |= TUNE_FLAG_PRESET_IDX;
        preset_idx = (uint16_t)g_cur_preset_idx;
    }
    if (g_cur_freq_khz && station_index_for_freq(g_cur_freq_khz) < 0)
        ps = "";
    o = put_header(f, cap, 0xE0, status_op);
    o = put_u32(f, o, cap, flags);       /* update flags */
    o = put_u16(f, o, cap, st->uid);     /* 0x60: uid */
    o = put_u8(f, o, cap, BAND_FM_ST);   /* 0x55: BAND_FM_ST = 3 */
    o = put_u32(f, o, cap, freq_khz);    /* 0x70: frequency in kHz */
    o = put_u32(f, o, cap, st->pi);      /* 0x74: RDS PI code */
    o = put_u8(f, o, cap, 0);            /* 0x56: DAB byte */
    o = put_name_info(f, o, cap, ps);    /* 0x78: NameInfo #1 (station PS) */
    o = put_u8(f, o, cap, st->pty);      /* 0x57: PTY */
    o = put_u8(f, o, cap, 0);            /* 0x58 */
    o = put_u8(f, o, cap, st->rds_status); /* 0x59: RDS status */
    o = put_u8(f, o, cap, 0);            /* 0x5a #1: audio ann (flags & 0x100) */
    o = put_u8(f, o, cap, 1);            /* 0x5a #2: AUDIO_STEREO (flags & 0x200) */
    o = put_u8(f, o, cap, 80);           /* 0x5b: average signal quality */
    o = put_u8(f, o, cap, 0);            /* 0x5c */
    o = put_name_info(f, o, cap, "");    /* 0x80: NameInfo #2 */
    o = put_u16(f, o, cap, 0);           /* 0x62: ann support mask */
    o = put_u16(f, o, cap, preset_idx);  /* 0x64: 0-based preset index */
    o = put_name_info(f, o, cap, "");    /* 0x88: NameInfo #3 */
    o = put_u8(f, o, cap, 0);            /* 0x5d */
    o = put_u8(f, o, cap, 0);            /* 0x5e */
    o = put_u16(f, o, cap, 0);           /* 0x66 */
    o = put_u8(f, o, cap, 0);            /* 0x5f */
    o = put_u16(f, o, cap, 1);           /* 0x68: hasRadioText */
    o = put_u16(f, o, cap, 0);           /* 0x6a: tail */
    return o;
}

/* CDBusSerializer::deserializeListMessages (0x28d74) item encoding.
 * Note: NameInfo #2 (0xa8/0xac) is the station PS name read by
 * CStationStatusImpl; we write PS in both #1 and #2. */
static int put_list_item(unsigned char *f, int o, int cap,
                         uint16_t slot_index,
                         const struct nac_fm_station *st)
{
    o = put_u16(f, o, cap, slot_index);    /* 0x86: preset index */
    o = put_u16(f, o, cap, st->uid);       /* 0x88: uid */
    o = put_u8(f, o, cap, BAND_FM_ST);     /* 0x79: BAND_FM_ST = 3 */
    o = put_u32(f, o, cap, st->freq_khz);  /* 0x94: frequency in kHz */
    o = put_u32(f, o, cap, st->pi);        /* 0x98: RDS PI */
    o = put_u16(f, o, cap, 0);             /* 0x8a */
    o = put_u8(f, o, cap, 0);              /* 0x7a */
    o = put_name_info(f, o, cap, st->ps);  /* 0xa0: NameInfo #1 */
    o = put_name_info(f, o, cap, st->ps);  /* 0xa8: NameInfo #2 (used!) */
    o = put_u8(f, o, cap, st->pty);        /* 0x7b: PTY */
    o = put_u8(f, o, cap, 0);              /* 0x7c: ann support type */
    o = put_u8(f, o, cap, 0);              /* 0x7d */
    o = put_u16(f, o, cap, 0x0002);        /* 0x8c: rds flags (bit 1 = RDS) */
    o = put_u16(f, o, cap, 0);             /* 0x8e: ann mask */
    return o;
}

/* CDBusSerializer::tunerStationListStatus (0x2956c -> 0x28d74, op 0x24). */
static int build_station_list(unsigned char *f, int cap)
{
    int i, o = put_header(f, cap, 0xE0, 0x24);
    o = put_u8(f, o, cap, LIST_FM);                 /* list_type = LIST_FM */
    o = put_u16(f, o, cap, (uint16_t)g_cur_station); /* current station index */
    o = put_u16(f, o, cap, 0);                      /* skipped 2 bytes */
    o = put_u16(f, o, cap, NUM_FM_STATIONS);        /* item count */
    for (i = 0; i < NUM_FM_STATIONS; i++)
        o = put_list_item(f, o, cap, (uint16_t)i, &k_fm_stations[i]);
    return o;
}

/* CDBusSerializer::tunerListBuildProgessIndication (0x22d9c, op 0x22). */
static int build_list_progress(unsigned char *f, int cap)
{
    int o = put_header(f, cap, 0xE0, 0x22);
    o = put_u8(f, o, cap, 100);     /* 100% complete */
    o = put_u8(f, o, cap, LIST_FM); /* LIST_FM */
    return o;
}

/* CDBusSerializer::tunerListInformation (0x22e10, op 0x25). */
static int build_list_info(unsigned char *f, int cap)
{
    int o = put_header(f, cap, 0xE0, 0x25);
    o = put_u8(f, o, cap, LIST_FM);
    o = put_u16(f, o, cap, 0);
    o = put_u16(f, o, cap, NUM_FM_STATIONS - 1);
    o = put_u8(f, o, cap, NUM_FM_STATIONS);
    o = put_u8(f, o, cap, (unsigned int)g_cur_station);
    o = put_u8(f, o, cap, 0); /* not dirty */
    return o;
}

/* CDBusSerializer::tunerPresetListStatus (0x295b8 -> 0x28d74, op 0x43). */
static int build_preset_list(unsigned char *f, int cap)
{
    int i, o = put_header(f, cap, 0xE0, 0x43);
    o = put_u16(f, o, cap, 0);                 /* skipped 2 bytes */
    o = put_u16(f, o, cap, NUM_FM_STATIONS);   /* item count */
    o = put_u16(f, o, cap, 0);                 /* first index */
    o = put_u16(f, o, cap, NUM_FM_STATIONS - 1); /* last index */
    for (i = 0; i < NUM_FM_STATIONS; i++) {
        int si = station_index_for_uid((uint16_t)g_preset_uids[i]);
        if (si < 0) si = i;
        o = put_list_item(f, o, cap, (uint16_t)i, &k_fm_stations[si]);
    }
    return o;
}

/* CDBusSerializer::tunerPresetListInformation (0x2307c, op 0x47). */
static int build_preset_list_info(unsigned char *f, int cap)
{
    return put_header(f, cap, 0xE0, 0x47);
}

/* CDBusSerializer::tunerRadioTextStatus (0x29604, op 0x61). */
static int build_radio_text(unsigned char *f, int cap)
{
    const struct nac_fm_station *st = &k_fm_stations[g_cur_station];
    const char *rt = (g_cur_freq_khz && station_index_for_freq(g_cur_freq_khz) < 0)
        ? "" : st->rt;
    int o = put_header(f, cap, 0xE0, 0x61);
    o = put_u8(f, o, cap, 0);  /* RADIOTEXT_RDS */
    o = put_u8(f, o, cap, 2);  /* RT_STATE_AVAILABLE */
    o = put_rt_name(f, o, cap, rt);
    o = put_u16(f, o, cap, 0); /* skipped 2 bytes */
    o = put_u16(f, o, cap, 0); /* extra item count */
    return o;
}

static int build_diag_quality(unsigned char *f, int cap)
{
    int i;
    if (cap < 24) return -1;
    for (i = 0; i < 24; i++) f[i] = 0;
    f[0] = 0xE1;
    f[1] = 0x05; /* tunerDiagQualityStatus (0xD1 0x04 -> 0xE1 0x05) */
    return 24;
}

static uint16_t rd_u16_be(const unsigned char *p)
{
    return (uint16_t)(((unsigned int)p[0] << 8) | p[1]);
}

static uint32_t rd_u32_be(const unsigned char *p)
{
    return ((uint32_t)p[0] << 24) | ((uint32_t)p[1] << 16) |
           ((uint32_t)p[2] << 8) | (uint32_t)p[3];
}

/* Parse a serialized command header: optional 4-byte LE length prefix
 * followed by magic (0xD0/0xD1/0x50/0x10) and opcode. */
static int unwrap_command(const unsigned char *arg, int n,
                          unsigned char *hdr_out, unsigned char *op_out,
                          const unsigned char **payload_out, int *plen_out)
{
    const unsigned char *cmd;
    int clen = 0;
    if (!arg || n < 2) return 0;
    if (n >= 6 && (arg[4] == 0xD0 || arg[4] == 0xD1 ||
                   arg[4] == 0x50 || arg[4] == 0x10)) {
        cmd = arg + 4;
        clen = n - 4;
        if (arg[0] && ((int)arg[0] | ((int)arg[1] << 8)) <= clen)
            clen = (int)arg[0] | ((int)arg[1] << 8);
    } else if (arg[0] == 0xD0 || arg[0] == 0xD1 ||
               arg[0] == 0x50 || arg[0] == 0x10) {
        cmd = arg;
        clen = n;
    } else {
        return 0;
    }
    if (clen < 2) return 0;
    *hdr_out = cmd[0];
    *op_out = cmd[1];
    *payload_out = cmd + 2;
    *plen_out = clen - 2;
    return 1;
}

/* Build the matching status frame for one serialized radio command.
 *
 * radioCommand is annotated NoReply on brsCore, so unimplemented opcodes
 * return 0 (emit nothing) rather than fabricating 40 zero bytes that trigger
 * invalid deserialization or crashes in libRadioServicesPlugin.so / RadioApp.
 */
static int build_response(const unsigned char *arg, int n, unsigned char *f,
                          int cap)
{
    const unsigned char *payload = 0;
    int plen = 0;
    unsigned char op = 0, reqhdr = 0;

    if (!unwrap_command(arg, n, &reqhdr, &op, &payload, &plen))
        return 0;

    if (reqhdr != 0xD0) {
        /* Extended/AR/DR commands use status header req+0x10 and op+1:
         *   0xD1 0x04 -> 0xE1 0x05 (tunerDiagQualityStatus)
         * Do not fabricate 40 zero bytes for unimplemented extended ops. */
        if (reqhdr == 0xD1 && op == 0x04)
            return build_diag_quality(f, cap);
        return 0;
    }

    switch (op) {
    case 0x03:
        return build_area(f, cap);
    case 0x05:
        return build_available_bands(f, cap);
    case 0x08: {
        int o = put_header(f, cap, 0xE0, 0x09);
        return put_u8(f, o, cap, 0);
    }
    case 0x0A:
        return build_band_range(f, cap);
    case 0x0C:
        return build_rds_mode(f, cap);
    case 0x0E: {
        unsigned char ttype = 0;
        /* Live QDataStream frames carry a 2-byte BE length after (hdr, op),
         * e.g. d0 0e 00 01 01 for DAB; keep bare payload fallback for tests. */
        if (plen >= 3 && rd_u16_be(payload) == (uint16_t)(plen - 2))
            ttype = payload[2];
        else if (plen >= 1)
            ttype = payload[0];
        return build_tuners_count(f, cap, ttype);
    }
    case 0x10: /* switchBand -> tunerTuneInformation (0x11) */
        g_cur_freq_khz = 0;
        g_cur_preset_idx = preset_slot_for_uid(k_fm_stations[g_cur_station].uid);
        return build_tune_info(f, cap, 0x11);
    case 0x12: /* tuneFrequency(u32 freq_khz) -> tunerTuneInformation (0x13) */
        if (plen >= 4) {
            uint32_t freq = rd_u32_be(payload);
            int idx = station_index_for_freq(freq);
            if (idx >= 0) {
                g_cur_station = idx;
                g_cur_freq_khz = 0;
                g_cur_preset_idx = preset_slot_for_uid(k_fm_stations[idx].uid);
            } else if (freq >= FM_MIN_KHZ && freq <= FM_MAX_KHZ) {
                g_cur_freq_khz = freq;
                g_cur_preset_idx = -1;
            }
        }
        return build_tune_info(f, cap, 0x13);
    case 0x15: /* tuneUID(u16 uid, u8) -> tunerTuneInformation (0x13) */
        if (plen >= 2) {
            uint16_t uid = rd_u16_be(payload);
            int idx = station_index_for_uid(uid);
            if (idx >= 0) {
                g_cur_station = idx;
                g_cur_freq_khz = 0;
                g_cur_preset_idx = preset_slot_for_uid(uid);
            }
        }
        return build_tune_info(f, cap, 0x13);
    case 0x20: /* manageStationList: BUILD */
    case 0x21: /* manageStationList: CANCEL */
    case 0x23: /* manageStationList: QUERY */
        return build_station_list(f, cap);
    case 0x2F: /* announcement query -> no active announcement */
    case 0x32: /* announcement query -> no active announcement */
        /* Sending 40 zero bytes decodes as EBandStatus=0, ERDSStatus=0xFF
         * in CDBusSerializer::tunerAnnouncementInformation (0x248cc).
         * radioCommand is NoReply, so emit nothing when none is active. */
        return 0;
    case 0x40: /* managePresetList: RANGE_SELECT */
    case 0x42: /* managePresetList: GET */
        return build_preset_list(f, cap);
    case 0x41: /* serializeAndSendAutostoreConfiguration (0x27dc0):
                * no 0x42 entry exists in initDeserializeHash (0x29ae0) or
                * the extended/AR/DR maps (decodeAutostoreListBuildProgess
                * is 0x28). Emit nothing. */
        return 0;
    case 0x44: /* storePreset(u16 slot, u16 uid, ...) */
        if (plen >= 4) {
            uint16_t slot = rd_u16_be(payload);
            uint16_t uid = rd_u16_be(payload + 2);
            if (slot < NUM_FM_STATIONS && station_index_for_uid(uid) >= 0) {
                g_preset_uids[slot] = (int)uid;
                g_cur_preset_idx = (int)slot;
            }
        }
        return build_preset_list(f, cap);
    case 0x45: /* recallPreset(u16 slot, u8) */
        if (plen >= 2) {
            uint16_t slot = rd_u16_be(payload);
            if (slot < NUM_FM_STATIONS) {
                int si = station_index_for_uid((uint16_t)g_preset_uids[slot]);
                if (si >= 0) {
                    g_cur_station = si;
                    g_cur_freq_khz = 0;
                    g_cur_preset_idx = (int)slot;
                }
            }
        }
        return build_tune_info(f, cap, 0x13);
    case 0x54:
        return build_user_config(f, cap);
    case 0x60:
    case 0x61:
        return build_radio_text(f, cap);
    case 0xA1:
    case 0xA2:
        return build_tuner_state(f, cap);
    case 0xA9:
        return build_tune_info(f, cap, 0xAA);
    case 0xAB:
        return build_tune_info(f, cap, 0xAC);
    case 0xB0:
        return put_header(f, cap, 0xE0, 0xB0);
    default:
        /* radioCommand is NoReply; never emit bogus 40-byte zero frames for
         * unimplemented opcodes. */
        return 0;
    }
}

#define NAC_FOLLOWUP_LIST_PROGRESS 0x01
#define NAC_FOLLOWUP_LIST_INFO     0x02
#define NAC_FOLLOWUP_PRESET_INFO   0x04
#define NAC_FOLLOWUP_RADIO_TEXT    0x08
#define NAC_FOLLOWUP_INIT_FM       0x10

/* Decide follow-up status frames for one command.
 * - RadioApp's CStationListModule::sltListUpdated (0x83b08..0x83bf4) sends
 *   manageStationList(LIST_FM, 0x23) whenever 0xE0 0x25 arrives with count!=0.
 *   Emit 0x25 on 0x20 (BUILD) only.
 * - RadioApp's CPresetListModule::sltPresetListChanged (0x94efc..0x94f64)
 *   sends managePresetList(0x42) whenever 0xE0 0x47 arrives. Emit 0x47 on
 *   0x40 (RANGE_SELECT) and 0x44 (STORE) only, never on 0x42 (GET). */
static int nac_radio_followup_mask(unsigned char hdr, unsigned char op)
{
    if (hdr != 0xD0) return 0;
    if (op == 0x20)
        return NAC_FOLLOWUP_LIST_PROGRESS | NAC_FOLLOWUP_LIST_INFO;
    if (op == 0x23)
        return NAC_FOLLOWUP_LIST_PROGRESS;
    if (op == 0x40 || op == 0x44)
        return NAC_FOLLOWUP_PRESET_INFO;
    if (op == 0x12 || op == 0x15 || op == 0x45)
        return NAC_FOLLOWUP_RADIO_TEXT;
    if (op == 0xB0)
        return NAC_FOLLOWUP_INIT_FM;
    return 0;
}

/* Initial FM state frame order sent on first init (0xB0).
 * CRITICAL ordering: 0x13 -> 0x06 -> 0x0B.
 * - 0x13 (tunerTuneInformation with flags bit 0 + bit 2) MUST arrive before
 *   0x06 (availableBandsChanged): CManualTuningModule ctor (0x66d9c) leaves
 *   mCurrentBand=-1 and sltAvailableBandsChanged (0x665bc -> 0x66744) writes
 *   [NULL+0xc] at 0x78304 if 0x06 runs before 0x13 sets mCurrentBand=3.
 * - 0x06 (availableBandsChanged) MUST arrive before 0x0B (bandRangeChanged):
 *   SearchModule::sltAvailableBandsChanged (0x63600..0x63b50) populates
 *   SearchModule::mMap ([r4+0x38]) with BandIncrementor* nodes, and
 *   SearchModule::sltBandRangeChanged (0x6402c -> 0x640d0) calls
 *   BandIncrementor::setLimits(NULL, ...) -> SEGV at 0x781f4 [NULL+0xc] if
 *   0x0B arrives before 0x06 (proven on Slot 4 v5 via NAC_RADIO_CRASH_TRACE=1). */
static const unsigned char k_init_fm_ops[] = {
    0x0F, 0x13, 0x06, 0x0B, 0x0D, 0xA2, 0x43, 0x47, 0x22, 0x24, 0x25, 0x61
};

#ifndef NAC_RADIO_MOCK_HOST_TEST

/* real libdbus-1.so.3 (1.8.20) ABI */
extern pointer dbus_bus_get(int, void *);
extern int dbus_bus_request_name(pointer, const char *, unsigned int, void *);
extern void dbus_error_init(void *);
extern int dbus_error_is_set(const void *);
extern void dbus_error_free(void *);
extern int dbus_connection_read_write(pointer, int);
extern pointer dbus_connection_pop_message(pointer);
extern int dbus_message_get_type(pointer);
extern const char *dbus_message_get_member(pointer);
extern const char *dbus_message_get_interface(pointer);
extern const char *dbus_message_get_signature(pointer);
extern unsigned int dbus_message_get_serial(pointer);
extern pointer dbus_message_new_method_return(pointer);
extern pointer dbus_message_new_signal(const char *, const char *, const char *);
extern void dbus_message_iter_init_append(pointer, void *);
extern int dbus_message_iter_append_basic(void *, int, const void *);
extern int dbus_message_iter_open_container(void *, int, const char *, void *);
extern int dbus_message_iter_close_container(void *, void *);
extern int dbus_message_iter_get_arg_type(void *);
extern int dbus_message_iter_get_element_type(void *);
extern void dbus_message_iter_recurse(void *, void *);
extern void dbus_message_iter_get_fixed_array(void *, const void **, int *);
extern int dbus_message_iter_init(pointer, void *);
extern int dbus_connection_send(pointer, pointer, unsigned int *);
extern void dbus_connection_flush(pointer);
extern void dbus_message_unref(pointer);

typedef union { void *align[32]; unsigned char raw[256]; } nac_slot;
struct nac_error_head { const char *name; const char *message; };

static int cstreq(const char *a, const char *b)
{
    if (!a || !b) return 0;
    while (*a && *a == *b) { a++; b++; }
    return *a == *b;
}

static void hexdump(const char *tag, const unsigned char *p, int n)
{
    int i;
    char line[200];
    for (i = 0; i < n && i < 48; i++) {
        unsigned int v = p[i];
        const char *h = "0123456789abcdef";
        line[i * 2] = h[v >> 4];
        line[i * 2 + 1] = h[v & 15];
        if (i == 47) line[i * 2 + 2] = 0;
    }
    if (n == 0) line[0] = 0;
    line[(n < 48 ? n : 48) * 2] = 0;
    fprintf(stderr, "%s len=%d hex=%s\n", tag, n, line);
}

static void send_empty_return(pointer conn, pointer msg)
{
    pointer ret = dbus_message_new_method_return(msg);
    if (ret) {
        unsigned int out = 0;
        dbus_connection_send(conn, ret, &out);
        dbus_connection_flush(conn);
        dbus_message_unref(ret);
    }
}

/* brsCore's GDBus skeleton exports the status stream as the signal
 * `radioMessage(ay)` on RadioMessageInterface; `onStatusReceived` is only
 * the client-side C++ slot name connected to it. */
static void emit_status(pointer conn, const unsigned char *body, int len)
{
    pointer sig;
    nac_slot it[2];
    if (len <= 0) return;
    sig = dbus_message_new_signal(RADIO_PATH, RADIO_IFACE, "radioMessage");
    if (!sig) return;
    dbus_message_iter_init_append(sig, &it[0]);
    if (dbus_message_iter_open_container(&it[0], DBUS_TYPE_ARRAY, "y", &it[1])) {
        int i;
        for (i = 0; i < len; i++) {
            uint8_t b = body[i];
            dbus_message_iter_append_basic(&it[1], DBUS_TYPE_BYTE, &b);
        }
        dbus_message_iter_close_container(&it[0], &it[1]);
        {
            unsigned int out = 0;
            if (dbus_connection_send(conn, sig, &out)) {
                dbus_connection_flush(conn);
                fprintf(stderr, "NAC_MOCK_RADIO_TX frame_len=%d op=0x%02x\n",
                        len, len > 1 ? body[1] : 0);
            }
        }
    }
    dbus_message_unref(sig);
}

static int build_init_fm_frame(unsigned char op, unsigned char *buf, int cap)
{
    switch (op) {
    case 0x0F: return build_tuners_count(buf, cap, 0);
    case 0x13: return build_tune_info(buf, cap, 0x13);
    case 0x0B: return build_band_range(buf, cap);
    case 0x0D: return build_rds_mode(buf, cap);
    case 0xA2: return build_tuner_state(buf, cap);
    case 0x43: return build_preset_list(buf, cap);
    case 0x47: return build_preset_list_info(buf, cap);
    case 0x22: return build_list_progress(buf, cap);
    case 0x24: return build_station_list(buf, cap);
    case 0x25: return build_list_info(buf, cap);
    case 0x61: return build_radio_text(buf, cap);
    case 0x06: return build_available_bands(buf, cap);
    default: return 0;
    }
}

static void emit_initial_fm_state(pointer conn)
{
    unsigned char buf[512];
    int i, len;
    int count = (int)(sizeof(k_init_fm_ops) / sizeof(k_init_fm_ops[0]));
    for (i = 0; i < count; i++) {
        len = build_init_fm_frame(k_init_fm_ops[i], buf, sizeof(buf));
        if (len > 0) emit_status(conn, buf, len);
    }
    fprintf(stderr, "NAC_MOCK_RADIO_PRESETS count=%d active_uid=%u freq_khz=%lu ps=%s\n",
            NUM_FM_STATIONS, (unsigned int)k_fm_stations[g_cur_station].uid,
            (unsigned long)(g_cur_freq_khz ? g_cur_freq_khz : k_fm_stations[g_cur_station].freq_khz),
            k_fm_stations[g_cur_station].ps);
}

static int emit_command_followups(pointer conn, const unsigned char *arg, int n)
{
    unsigned char hdr = 0, op = 0;
    const unsigned char *payload = 0;
    int plen = 0;
    unsigned char buf[512];
    int len, mask;
    if (!unwrap_command(arg, n, &hdr, &op, &payload, &plen)) return 0;
    mask = nac_radio_followup_mask(hdr, op);
    if (mask & NAC_FOLLOWUP_LIST_PROGRESS) {
        len = build_list_progress(buf, sizeof(buf));
        if (len > 0) emit_status(conn, buf, len);
    }
    if (mask & NAC_FOLLOWUP_LIST_INFO) {
        len = build_list_info(buf, sizeof(buf));
        if (len > 0) emit_status(conn, buf, len);
    }
    if (mask & (NAC_FOLLOWUP_LIST_PROGRESS | NAC_FOLLOWUP_LIST_INFO))
        fprintf(stderr, "NAC_MOCK_RADIO_LIST kind=fm count=%d\n", NUM_FM_STATIONS);
    if (mask & NAC_FOLLOWUP_PRESET_INFO) {
        len = build_preset_list_info(buf, sizeof(buf));
        if (len > 0) emit_status(conn, buf, len);
        fprintf(stderr, "NAC_MOCK_RADIO_LIST kind=presets count=%d\n", NUM_FM_STATIONS);
    }
    if (mask & NAC_FOLLOWUP_RADIO_TEXT) {
        len = build_radio_text(buf, sizeof(buf));
        if (len > 0) emit_status(conn, buf, len);
        fprintf(stderr, "NAC_MOCK_RADIO_TUNE uid=%u freq_khz=%lu preset=%d ps=%s\n",
                (unsigned int)k_fm_stations[g_cur_station].uid,
                (unsigned long)(g_cur_freq_khz ? g_cur_freq_khz : k_fm_stations[g_cur_station].freq_khz),
                g_cur_preset_idx, k_fm_stations[g_cur_station].ps);
    }
    if (mask & NAC_FOLLOWUP_INIT_FM) {
        emit_initial_fm_state(conn);
        return 1;
    }
    return 0;
}

__attribute__((constructor)) static void nac_radio_mock_ctor(void)
{
    const char *secs_env = getenv("NAC_MOCK_RADIO_SECS");
    const char *data_env = getenv("NAC_MOCK_RADIO_DATA");
    const char *trace_env = getenv("NAC_MOCK_RADIO_TRACE");
    long secs = secs_env ? strtol(secs_env, 0, 10) : 36000;
    int with_data = !(data_env && data_env[0] == '0');
    int trace = !(trace_env && trace_env[0] == '0');
    pointer conn;
    nac_slot err;
    const char *ename;
    long ticks = 0;
    int seen = 0;
    int seeded = 0;

    if (secs <= 0) return;
    nac_radio_state_reset();
    dbus_error_init(&err);
    conn = dbus_bus_get(DBUS_BUS_SYSTEM, &err);
    if (dbus_error_is_set(&err) || !conn) {
        ename = ((struct nac_error_head *)&err)->name;
        fprintf(stderr, "NAC_MOCK_RADIO_NO_BUS err=%s\n", ename ? ename : "(null)");
        dbus_error_free(&err);
        return;
    }
    dbus_error_free(&err);

    {
        int rc;
        dbus_error_init(&err);
        rc = dbus_bus_request_name(conn, RADIO_NAME, 0, &err);
        if (dbus_error_is_set(&err)) {
            ename = ((struct nac_error_head *)&err)->name;
            fprintf(stderr, "NAC_MOCK_RADIO_NAME_FAIL name=%s err=%s\n",
                    RADIO_NAME, ename ? ename : "(null)");
            dbus_error_free(&err);
        } else {
            fprintf(stderr, "NAC_MOCK_RADIO_NAME_OWNED name=%s rc=%d\n", RADIO_NAME, rc);
        }
        dbus_error_init(&err);
        rc = dbus_bus_request_name(conn, HW_NAME, 0, &err);
        if (dbus_error_is_set(&err)) {
            dbus_error_free(&err);
        } else {
            fprintf(stderr, "NAC_MOCK_RADIO_NAME_OWNED name=%s rc=%d\n", HW_NAME, rc);
        }
        dbus_error_init(&err);
        rc = dbus_bus_request_name(conn, TMC_NAME, 0, &err);
        if (dbus_error_is_set(&err)) {
            dbus_error_free(&err);
        } else {
            fprintf(stderr, "NAC_MOCK_RADIO_NAME_OWNED name=%s rc=%d\n", TMC_NAME, rc);
        }
        {
            static const char *const extra_names[] = {
                AUDIOSRC_NAME, LIFECYCLE_NAME, MODLOADER_NAME, PROFMGR_NAME
            };
            int k;
            for (k = 0; k < 4; k++) {
                dbus_error_init(&err);
                rc = dbus_bus_request_name(conn, extra_names[k], 0, &err);
                if (dbus_error_is_set(&err)) {
                    ename = ((struct nac_error_head *)&err)->name;
                    fprintf(stderr, "NAC_MOCK_RADIO_NAME_FAIL name=%s err=%s\n",
                            extra_names[k], ename ? ename : "(null)");
                    dbus_error_free(&err);
                } else {
                    fprintf(stderr, "NAC_MOCK_RADIO_NAME_OWNED name=%s rc=%d\n",
                            extra_names[k], rc);
                }
            }
        }
    }
    fprintf(stderr, "NAC_MOCK_RADIO_SERVICE_READY name=%s path=%s data=%d presets=%d\n",
            RADIO_NAME, RADIO_PATH, with_data, NUM_FM_STATIONS);

    while (ticks < secs * 10) {
        pointer msg;
        dbus_connection_read_write(conn, 100);
        ticks++;
        if (ticks % 1000 == 0)
            fprintf(stderr, "NAC_MOCK_RADIO_TICK ticks=%ld seen=%d\n", ticks, seen);
        while ((msg = dbus_connection_pop_message(conn)) != 0) {
            seen++;
            if (dbus_message_get_type(msg) == DBUS_MESSAGE_TYPE_METHOD_CALL) {
                const char *member = dbus_message_get_member(msg);
                const char *iface = dbus_message_get_interface(msg);
                if (trace)
                    fprintf(stderr, "NAC_MOCK_RADIO_RX member=%s iface=%s sig=%s serial=%u\n",
                            member ? member : "(null)",
                            iface ? iface : "(null)",
                            dbus_message_get_signature(msg),
                            dbus_message_get_serial(msg));
                if (cstreq(member, "radioCommand") ||
                    cstreq(member, "radioMessage")) {
                    nac_slot it, sub;
                    int n = 0;
                    const unsigned char *arg = 0;
                    if (dbus_message_iter_init(msg, &it) &&
                        dbus_message_iter_get_arg_type(&it) == DBUS_TYPE_ARRAY &&
                        dbus_message_iter_get_element_type(&it) == DBUS_TYPE_BYTE) {
                        const void *p = 0;
                        dbus_message_iter_recurse(&it, &sub);
                        dbus_message_iter_get_fixed_array(&sub, &p, &n);
                        arg = (const unsigned char *)p;
                        if (p && n > 0)
                            hexdump("NAC_MOCK_RADIO_CMD", arg, n);
                        else
                            fprintf(stderr, "NAC_MOCK_RADIO_CMD empty\n");
                    }
                    {
                        unsigned char out[512];
                        int outlen = build_response(arg, n, out, sizeof(out));
                        /* brsCore's radioCommand is annotated NoReply; send
                         * status via the radioMessage(ay) signal only. */
                        if (outlen > 0)
                            emit_status(conn, out, outlen);
                        if (with_data && emit_command_followups(conn, arg, n))
                            seeded = 1;
                    }
                } else {
                    send_empty_return(conn, msg);
                }
            }
            dbus_message_unref(msg);
        }
        /* Push initial FM presets/station list/tuned station once after the
         * first client message, then refresh tunerState periodically. */
        if (with_data && seen >= 1 && !seeded) {
            emit_initial_fm_state(conn);
            seeded = 1;
        } else if (with_data && seen >= 1 && (ticks % 50) == 0) {
            unsigned char f[64];
            int len = build_tuner_state(f, sizeof(f));
            if (len > 0) emit_status(conn, f, len);
        }
    }
    fprintf(stderr, "NAC_MOCK_RADIO_DONE seen=%d ticks=%ld\n", seen, ticks);
    dbus_connection_flush(conn);
    _exit(0);
}

#endif /* !NAC_RADIO_MOCK_HOST_TEST */
