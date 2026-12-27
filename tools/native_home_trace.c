/* QEMU 11.1.4 ARM system plugin. Read-only callbacks on stock instructions.
 * Never log addresses, command buffers or arbitrary guest data.
 * OUTBOUND and ENTER only report that two stock instructions ran, so a run
 * that never forwards a numeric row still shows which side stopped first. */
#include <qemu-plugin.h>
#include <stdio.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>

QEMU_PLUGIN_EXPORT int qemu_plugin_version = QEMU_PLUGIN_VERSION;
_Static_assert(QEMU_PLUGIN_VERSION == 7, "requires QEMU plugin API 7");

enum site { BEFORE, LIBC_TLS, PTHREAD_TLS, RETURNED, COMMAND, HOTKEY, GUARD,
            FILTER, LIST, PRED, RET, EMIT, NEXT, LENGTH, FINISH, RESULT, DONE,
            FIRST, SECOND, LOOKUP, AVAILABLE, DIRECT, REPLAY, PROVIDER,
            BROKER, MASTER, APPEND, APPENDED, REMOVE, REMOVED, OUTBOUND, ENTER, DIRECT_RET, REPLAY_RET,
            STARTED, PAUSED, USER_ON, VISUAL_OFF, HANDLER, GATE, RETURN_PATH, PASS_GATE, SHOW_CALL, RUNUP,
            COUNT, LUC_TIMEOUT=COUNT, FALLBACK_SHOW, LAUNCHER_SHOW, LUC_FROM_TIMEOUT, LUC_FROM_ALIVE, LUC_FROM_ZONES,
            TOTAL_SITES };
static const struct { uint32_t pc, word; } sites[TOTAL_SITES] = {
    [LUC_TIMEOUT] = {0x377648c4,0xe59f3250},
    [FALLBACK_SHOW] = {0x3776416c,0xebffdfed},
    [LAUNCHER_SHOW] = {0x3775f504,0xebfff307},
    [LUC_FROM_TIMEOUT] = {0x377649d0,0xebffda35},
    [LUC_FROM_ALIVE] = {0x3776462c,0xebffdb1e},
    [LUC_FROM_ZONES] = {0x3776487c,0xebffda8a},
    [STARTED] = {0x3790619c,0xe59f3128},
    [PAUSED] = {0x37906064,0xe59f3120},
    [USER_ON] = {0x3790d2f0,0xe59f3120},
    [VISUAL_OFF] = {0x3790d1b8,0xe59f3120},
    [HANDLER] = {0x3790ca04,0xe59f35e8},
    [GATE] = {0x3790cb4c,0x1a00001c},
    [RETURN_PATH] = {0x3790cb50,0xe59d3000},
    [PASS_GATE] = {0x3790cbc4,0xe1a00009},
    [SHOW_CALL] = {0x3790cdc4,0xebffb036},
    [RUNUP] = {0x37906a64,0xe59f322c},
    [DIRECT_RET]  = {0x375f83dc,0xe59d5004},
    [REPLAY_RET]  = {0x375fb7ec,0xe5974008},
    [FIRST]       = {0x3790de78,0xebffac2a},
    [SECOND]      = {0x3790de88,0xebffac26},
    [LOOKUP]      = {0x375f8288,0xe250a000},
    [AVAILABLE]   = {0x375fb6b4,0xe2506000},
    [DIRECT]      = {0x375f83d8,0xe12fff3a},
    [REPLAY]      = {0x375fb7e8,0xe12fff33},
    [PROVIDER]    = {0x376f64f0,0xe92d4ff0},
    [BROKER]      = {0x3778b478,0xe12fff39},
    [MASTER]      = {0x37770190,0xe59fc3ec},
    [APPEND]      = {0x3777037c,0xebffb107},
    [APPENDED]    = {0x37770380,0xe1a01008},
    [REMOVE]      = {0x377709fc,0xe2890018},
    [REMOVED]     = {0x37770a4c,0xe2544001},
    /* uifwk::CommandManagerImpl::registerInputCommand() NoReply send. */
    [OUTBOUND]    = {0x376f6b98,0xebffa8cd},
    /* ClientBroker::sltRegisterInputCommand() entry, before decoding rows. */
    [ENTER]       = {0x3778b12c,0xe92d4ff0},
    [BEFORE]      = {0x3776e97c,0xebffba09}, /* bl read@plt */
    [LIBC_TLS]    = {0x3504abb8,0xe242cd13}, /* after mrc TPIDRURO -> r2 */
    [PTHREAD_TLS] = {0x350ee760,0xe242cd13},
    [RETURNED]    = {0x3776e980,0xe3500003},
    [COMMAND]     = {0x37771d60,0xe59f3038},
    [HOTKEY]      = {0x377711ac,0xe3500000},
    [GUARD]       = {0x37771544,0xe3500000},
    [FILTER]      = {0x3777170c,0xebffa6f8},
    [LIST]        = {0x37770b64,0xe3580000},
    [PRED]        = {0x37770fbc,0xe12fff38},
    [RET]         = {0x37770fc0,0xe3500000},
    [NEXT]        = {0x37770e80,0xe594700c},
    [LENGTH]      = {0x37770e94,0xe1550008},
    [FINISH]      = {0x37771100,0xe59d502c},
    [EMIT]        = {0x37770e58,0xebffac28},
    [RESULT]      = {0x37771710,0xe5948010},
    [DONE]        = {0x3776e9d8,0xe5940008}
};
enum reg { R0, R1, R2, R6, R5, R7, R8, R3, R4, R9, SP, LR, LIVE_PC, NREG };
typedef struct {
    struct qemu_plugin_register *reg[NREG];
    GByteArray *buf;
} Cpu;
static Cpu cpus[4];
static GMutex lock;
static FILE *logfile;
static gint active, stopped;
static gint64 deadline;
static unsigned sequence, homes;
static bool carousel_round_trips;
/* Pinned acceptInput entries. Identify the virtual target, never infer it
 * from the iteration order. Index order also defines the summary columns. */
static const struct { uint32_t pc, word; } predicates[] = {
    {0x3776e5c0,0xe59f3064}, {0x3776e1d0,0xe59f311c},
    {0x37773780,0xe59f304c}, {0x3777ded0,0xe59f3334},
    {0x377862dc,0xe59f305c}
};
typedef struct {
    bool started, pending, ended, veto, sent, check_length;
    unsigned count, row, ordinal, target, seen, kind, totals[2][6];
    uint32_t ptr, input[7], output[3];
} Scan;
static struct {
    uint32_t sp, fd, pid, tid;
    uint64_t physical;
    enum site phase;
    unsigned char home_channel;
    int disabled, guard, emitted;
    Scan scan;
    gint64 expires;
} call;

static bool reg(Cpu *cpu, enum reg index, uint32_t *value)
{
    g_byte_array_set_size(cpu->buf, 0);
    if (!cpu->reg[index] || !qemu_plugin_read_register(cpu->reg[index], cpu->buf)
        || cpu->buf->len != 4) return false;
    memcpy(value, cpu->buf->data, 4);
    return true;
}

/* i.MX6 RAM only. Do not query device memory or cross a page boundary. */
static uint64_t ram_end = 0x50000000;
static uint64_t guest_ram_end(const char *mem)
{
    return !g_strcmp0(mem, "2G") ? 0x90000000 : 0x50000000;
}

static bool ram(uint32_t addr, uint64_t *pa)
{
    return addr >= 0x10000 && addr < 0xc0000000 &&
           qemu_plugin_translate_vaddr(addr, pa) &&
           *pa >= 0x10000000 && *pa < ram_end;
}

static bool load_page(Cpu *cpu, uint32_t addr, void *dest, unsigned n)
{
    uint64_t pa;
    if (!ram(addr,&pa) || (addr & 4095) + n > 4096) return false;
    g_byte_array_set_size(cpu->buf, 0);
    if (!qemu_plugin_read_memory_vaddr(addr,cpu->buf,n) || cpu->buf->len != n)
        return false;
    memcpy(dest,cpu->buf->data,n);
    return true;
}

/* Heap objects may straddle pages. Validate each mapping separately. */
static bool load(Cpu *cpu, uint32_t addr, void *dest, unsigned n)
{
    unsigned left=4096-(addr&4095);
    if (n<=left) return load_page(cpu,addr,dest,n);
    return load_page(cpu,addr,dest,left) &&
           load_page(cpu,addr+left,(unsigned char *)dest+left,n-left);
}

/* Only numeric HOME signatures leave row events here; the slot-entry marker
 * and the provider send line are keyed to a signature already recorded.
 * Never follow the display-context list, inspect D-Bus traffic or write guest
 * memory. */
static struct {
    unsigned hits, records, requested, pending, erase, entries, provided;
    uint32_t caller_sp, caller_lr, lookup_sp;
    uint64_t lookup_slot;
    unsigned ready;
    uint64_t caller_slot;
    bool entered, sent;
    uint64_t client, manager, frame, erase_frame;
    uint32_t iface, input, output;
    bool closed, failed;
} life;

/* Stock HMI apps share libHMIInternalApplication and may register the same
 * numeric rows from another client. Track the first client only, and ignore
 * later clients instead of calling them a gap: attribution needs exactly one
 * carousel sequence. A full table fails closed. */
#define FOREIGN_MAX 8
static struct { uint64_t obj; } foreign_clients[FOREIGN_MAX];
static struct { uint32_t iface; } foreign_ifaces[FOREIGN_MAX];
static unsigned foreign_client_count, foreign_iface_count;

static bool foreign_obj(uint64_t physical)
{
    for (unsigned i=0;i<foreign_client_count;i++)
        if (foreign_clients[i].obj==physical) return true;
    return false;
}

static bool note_foreign_obj(uint64_t physical)
{
    if (foreign_obj(physical)) return true;
    if (foreign_client_count>=FOREIGN_MAX) return false;
    foreign_clients[foreign_client_count++].obj=physical;
    return true;
}

static bool foreign_face(uint32_t iface)
{
    for (unsigned i=0;i<foreign_iface_count;i++)
        if (foreign_ifaces[i].iface==iface) return true;
    return false;
}

/* Only meaningful once the tracked interface is known; otherwise a real
 * provider could be mislabelled and its dispatch dropped. */
static void note_foreign_face(uint32_t iface)
{
    if (!iface || !life.iface || iface==life.iface || foreign_face(iface) ||
        foreign_iface_count>=FOREIGN_MAX) return;
    foreign_ifaces[foreign_iface_count++].iface=iface;
}

static unsigned signature(const uint32_t *in, const uint32_t *out)
{
    if (in[0]==15 && !in[1] && in[2]==36 && in[3]==5 && !in[4] && !out[1]) {
        if (in[6]==1 && out[0]==32 && out[2]==178) return 1;
        if (!in[6] && out[0]==2 && out[2]==9773) return 2;
    }
    return 0;
}

static bool record(unsigned kind, const char *event)
{
    if (++life.records>64) return false;
    fprintf(logfile,"reg %u %u %s\n",life.records,kind,event);
    return true;
}

static bool same_manager(uint32_t addr)
{
    uint64_t physical;
    if (!ram(addr,&physical) || (life.manager && life.manager!=physical)) return false;
    life.manager=physical;
    return true;
}

static bool registration(Cpu *cpu, enum site site, uint32_t sp)
{
    uint32_t a,b,self,in[7],out[3],client,lr;
    uint64_t physical;
    if (++life.hits>8192 || !reg(cpu,R0,&self)) return false;
    /* The master's broker slot is reported as a marker, never a row event:
     * the QDBusVariants are not decoded yet, so it cannot be attributed to a
     * numeric row. Four entries show that the slot runs without flooding. */
    if (site==ENTER) {
        if (life.entries<4) fprintf(logfile,"entry broker=%u\n",++life.entries);
        return true;
    }
    /* The two BLX sites preserve SP. The pinned prologue saves nine
     * registers then allocates 436 bytes. LR is at entry SP-4. Use the
     * physical stack slot across CPU migration, never a vCPU as a TID. */
    if (site==DIRECT_RET || site==REPLAY_RET || site==OUTBOUND) {
        if (!life.provided) return true;
        if (!ram(life.caller_sp-4,&physical) || physical!=life.caller_slot)
            return false;
        if (site!=OUTBOUND) {
            if (sp!=life.caller_sp || sites[site].pc!=life.caller_lr) return false;
            life.provided=0;
            life.entered=false;
            return true;
        }
        if (!life.entered || sp!=life.caller_sp-472 ||
            !load(cpu,sp+468,&lr,4) || lr!=life.caller_lr) return false;
        life.entered=false;
        life.sent=true;
        return record(life.provided,"outbound");
    }
    if (life.provided && (site==REPLAY || site==DIRECT ||
                          (site==PROVIDER && (life.entered || life.sent)))) return false;
    if (site==AVAILABLE) {
        if (!life.requested) return true;
        if (!reg(cpu,R7,&client) || !ram(client,&physical)) return false;
        if (physical!=life.client) return true;
        life.iface=self;
        return record(0,self ? "available" : "unavailable");
    }
    if (site==APPENDED || site==REMOVED) {
        unsigned *pending=site==APPENDED ? &life.pending : &life.erase;
        if (!*pending) return true;
        if (!ram(sp,&physical) ||
            physical!=(site==APPENDED ? life.frame : life.erase_frame)) return false;
        bool ok=record(*pending,site==APPENDED ? "appended" : "removed");
        *pending=0;
        return ok;
    }
    if (site==REMOVE) {
        if (!reg(cpu,R9,&a) || !a) return false;
        a+=4;
        b=a+28;
    } else if (site==APPEND) {
        if (!reg(cpu,R1,&a)) return false;
        a+=4;
        b=a+28;
    } else if (site==BROKER || site==MASTER) {
        if (!reg(cpu,R2,&a) || !reg(cpu,R3,&b)) return false;
    } else if (site==LOOKUP) {
        if (!reg(cpu,R4,&a) || !reg(cpu,R5,&b)) return false;
    } else if (!reg(cpu,R1,&a) || !reg(cpu,R2,&b)) return false;
    if ((a&3) || (b&3) || !load(cpu,a,in,sizeof in) || !load(cpu,b,out,sizeof out))
        return false;
    unsigned kind=signature(in,out);
    if (!kind) return site!=FIRST && site!=SECOND && !(site==PROVIDER && life.provided);
    switch (site) {
    case FIRST: case SECOND:
        if (!ram(self,&physical)) return false;
        if (life.client && physical!=life.client)
            return note_foreign_obj(physical);
        if (kind!=(site==FIRST ? 1u : 2u)) return false;
        /* The tracked client may register again after a restart. */
        if (kind==1 && life.requested==2) life.requested=0;
        if (life.requested+1!=kind) return false;
        life.client=physical;
        life.requested=kind;
        life.input=a; life.output=b;
        return record(kind,"request");
    case LOOKUP:
        /* 36 bytes pushed plus 276 bytes locals, saved LR at sp+308. */
        if (!reg(cpu,R7,&client) || !ram(client,&physical)) return false;
        if (life.client && physical!=life.client) {
            note_foreign_face(self);
            return true;
        }
        if (life.requested!=kind || a!=life.input || b!=life.output ||
            physical!=life.client ||
            !load(cpu,sp+308,&lr,4) || lr!=sites[kind==1 ? FIRST : SECOND].pc+4)
            return false;
        if (self && !ram(sp+308,&life.lookup_slot)) return false;
        life.lookup_sp=sp;
        life.ready=self ? kind : 0;
        life.iface=self;
        return record(kind,self ? "ready" : "deferred");
    case REPLAY: case DIRECT:
        if (foreign_face(self)) return true;
        if (!self || self!=life.iface) return false;
        if (site==DIRECT) {
            /* 0x375f82f4 may repurpose r7 as sp+20 after LOOKUP. Bind
             * DIRECT to that validated frame and its original arguments. */
            if (life.ready!=kind || life.lookup_sp!=sp || a!=life.input || b!=life.output ||
                !ram(sp+308,&physical) || physical!=life.lookup_slot ||
                !load(cpu,sp+308,&lr,4) || lr!=sites[kind==1 ? FIRST : SECOND].pc+4)
                return false;
            life.ready=0;
        } else {
            if (!reg(cpu,R7,&client) || !ram(client,&physical)) return false;
            if (life.client && physical!=life.client) {
                note_foreign_face(self);
                return true;
            }
            if (physical!=life.client) return false;
        }
        if (sp<472 || !ram(sp-4,&life.caller_slot)) return false;
        life.sent=false;
        life.caller_sp=sp;
        life.caller_lr=sites[site].pc+4;
        life.provided=kind;
        return record(kind,site==REPLAY ? "replay" : "direct");
    case PROVIDER:
        if (foreign_face(self)) return true;
        if (life.provided!=kind || !reg(cpu,LR,&lr) || lr!=life.caller_lr ||
            sp!=life.caller_sp || !ram(sp-4,&physical) || physical!=life.caller_slot ||
            !self || self!=life.iface) return false;
        life.entered=true;
        return record(kind,"provider");
    case BROKER:
        return record(kind,"broker");
    case MASTER:
        if (!same_manager(self)) return false;
        return record(kind,"master");
    case APPEND:
        if (life.pending || !same_manager(self-12) || !ram(sp,&life.frame)) return false;
        life.pending=kind;
        return true;
    case REMOVE:
        /* Observe the row before its destructor, then QListData::remove return. */
        if (life.erase || !reg(cpu,R5,&self) || !same_manager(self) ||
            !ram(sp,&life.erase_frame)) return false;
        life.erase=kind;
        return true;
    default: return false;
    }
}

static void gap(void)
{
    if (!life.failed) fputs("reg-gap\n",logfile);
    life.failed=true;
}

/* Each registered row must end in exactly one veto or one emission.
 * A truncated, changing or unsupported walk cannot establish absence. */
static bool observe_row(Cpu *cpu, enum site site, uint32_t result)
{
    Scan *s=&call.scan;
    uint32_t index, ordinal, target, a, b, word, in[7], out[3];
    if (site==LIST) {
        if (s->started || !reg(cpu,R8,&s->count) || s->count>512) return false;
        s->started=true;
        return true;
    }
    if (!s->started || s->ended) return false;
    if (s->check_length) {
        if (site!=LENGTH || !reg(cpu,R5,&index) || index!=s->row ||
            !reg(cpu,R8,&word) || word!=s->count) return false;
        s->check_length=false;
        return true;
    }
    if (site==FINISH) {
        s->ended=true;
        return !s->pending && s->row==s->count;
    }
    if (s->row>=s->count || !reg(cpu,R5,&index) || index!=s->row) return false;
    if (site==NEXT) {
        if (s->pending || (!s->veto && !s->sent)) return false;
        if (s->kind) s->totals[s->kind-1][s->sent ? 5 : s->target]++;
        s->row++;
        s->check_length=true;
        s->ordinal=s->seen=s->kind=0;
        s->veto=s->sent=false;
        return true;
    }
    if (s->veto || s->sent) return false;
    if (site==EMIT) {
        if (s->pending || s->seen!=31 || !reg(cpu,R2,&b) || b!=s->ptr+28)
            return false;
        s->sent=true;
        call.emitted=1;
        return true;
    }
    if (!reg(cpu,R7,&ordinal) || !reg(cpu,R8,&target)) return false;
    if (site==RET) {
        if (!s->pending || ordinal!=s->ordinal || target!=predicates[s->target].pc ||
            result>1) return false;
        s->pending=false;
        s->veto=!result;
        return true;
    }
    if (site!=PRED || s->pending || ordinal!=s->ordinal+1 || ordinal>5 ||
        !reg(cpu,R1,&a) || !reg(cpu,R2,&b) || (a&3) || b!=a+28 ||
        !load(cpu,a,in,sizeof in) || !load(cpu,b,out,sizeof out)) return false;
    unsigned k=0;
    while (k<5 && predicates[k].pc!=target) k++;
    if (k==5 || (s->seen & (1u<<k)) || !load(cpu,target,&word,4) ||
        word!=predicates[k].word) return false;
    if (!s->ordinal) {
        memcpy(s->input,in,sizeof in);
        memcpy(s->output,out,sizeof out);
        s->ptr=a;
        /* Match both numeric carousel signatures from stock registration.
         * The display-context list pointer is compared, never followed. */
        s->kind=signature(in,out);
    } else if (a!=s->ptr || memcmp(s->input,in,sizeof in) ||
               memcmp(s->output,out,sizeof out)) return false;
    s->target=k;
    s->seen |= 1u<<k;
    s->ordinal=ordinal;
    s->pending=true;
    return true;
}

static void stop(const char *reason)
{
    g_atomic_int_set(&stopped,1);
    fprintf(logfile,"stop reason=%s\n",reason);
}

/* Both stock ELF executable segments start at 0x37720000. Identify
 * code contents, not a PID or an ELF pathname. Tags describe translated
 * instructions only. Revalidate the executing mapping on every hit. */
enum { SCREEN_TAG=64, INVALID_TAG=128 };
_Static_assert(TOTAL_SITES<64, "site tag overlap");
static unsigned mapping_hits, mapping_seen;
static unsigned instruction_tag(unsigned site, size_t size, uint32_t word)
{
    if (size==4 && word==sites[site].word) return 0;
    if (size==4 && ((site==ENTER && word==0xe3c40001) ||
                    (site==BROKER && word==0xe59d3040))) return SCREEN_TAG;
    return INVALID_TAG;
}

static bool verified_code(Cpu *cpu, unsigned site, unsigned tag)
{
    static const char *const hashes[] = {
        "fc0294aea3d631ab88f89951bc3703e9fb4e63e3549a4bdb0712f5d1a3e11f95",
        "87482ae6d2b0b0d9f2fb840e5319e07988dc37b59b2e728176d17e2c113b6838"
    };
    static const char *const internal[] = {
        [0x6] = "60e962889c0122e6aea7b87b07c9ff311ef49f60ee661ef6bb67ce1b2b4fea93",
        [0xc] = "46bf99e6f679730e0ae430f4867be679ed7808735158e950a4d71cbcda8cfa59",
        [0xd] = "add0b3e383cfb22b763642027dd6a2cfa3c3db7071dcf23a732321a1e8b6f872",
    };
    uint32_t pc=sites[site].pc, base=pc&~4095u, word;
    uint64_t before, after, at;
    unsigned char page[4096];
    if (++mapping_hits>8192 || tag==INVALID_TAG || !ram(base,&before) ||
        (before&4095) || !load_page(cpu,base,page,sizeof page) ||
        !ram(pc,&at) || at!=before+(pc-base) ||
        !ram(base,&after) || after!=before) goto fail;
    memcpy(&word,page+(pc-base),4);
    if (instruction_tag(site,4,word)!=tag) goto fail;
    unsigned screen=tag==SCREEN_TAG;
    char *digest=g_compute_checksum_for_data(G_CHECKSUM_SHA256,page,sizeof page);
    bool carousel=site>=STARTED || site==FIRST;
    static const char *const master_panel[] = {
        [0xf] = "d7b9f25bda8827e966f97bf334233a0ca2c3f431d21744cdc2f2fab39d3c9a7a",
        [0x4] = "f3b88ceeec0993ee90d329ed0c97aa45d9819192f324cf06458e2327225806fb",
    };
    const char *expected=site>=LUC_TIMEOUT ? master_panel[(pc>>12)&15] :
                         carousel ? internal[(pc>>12)&15] : hashes[screen];
    bool ok=expected && digest && !strcmp(digest,expected);
    g_free(digest);
    if (!ok) goto fail;
    if (carousel) return true;
    unsigned bit=1u<<((site==ENTER)*2+screen);
    if (!(mapping_seen&bit)) {
        mapping_seen|=bit;
        fprintf(logfile,"mapping site=%u code=%s\n",site,screen?"screen":"master");
    }
    return !screen;
fail:
    fprintf(logfile,"mapping site=%u code=unknown\n",site);
    stop("mapping");
    return false;
}

static void execute(unsigned cpu_id, void *data)
{
    unsigned token=GPOINTER_TO_UINT(data);
    enum site site = token & 63;
    if (g_atomic_int_get(&stopped) || (site < FIRST && site != BEFORE && !g_atomic_int_get(&active)))
        return;
    if (cpu_id >= G_N_ELEMENTS(cpus)) return;
    Cpu *cpu = &cpus[cpu_id];
    uint32_t sp, r0, r1, r2, lr, fd;
    uint64_t physical;
    static const unsigned char home_payload[] = {1,36,5,1};
    unsigned char frame[5];
    g_mutex_lock(&lock);
    if (g_atomic_int_get(&stopped)) goto out;
    gint64 now = g_get_monotonic_time();
    if (now >= deadline) { stop("deadline"); goto out; }
    if ((site==ENTER || site==BROKER || site==FIRST || site>=STARTED) &&
        !verified_code(cpu,site,token&~63u)) goto out;
    /* Serialized with HOME returns. Registration may close before delivery.
     * RETURN_PATH is a shared epilogue, only meaningful after GATE. */
    if (site>=LUC_TIMEOUT) {
        static const char *const panel[TOTAL_SITES] = {
            [LUC_TIMEOUT]="luc_timeout",
            [FALLBACK_SHOW]="fallback_show",
            [LAUNCHER_SHOW]="launcher_show",
            [LUC_FROM_TIMEOUT]="luc_from_timeout",
            [LUC_FROM_ALIVE]="luc_from_alive",
            [LUC_FROM_ZONES]="luc_from_zones",
        };
        uint32_t arg;
        fprintf(logfile,"master_panel event=%s homes=%u us=%" G_GINT64_FORMAT,
                panel[site],homes,now);
        if ((site==FALLBACK_SHOW || site==LAUNCHER_SHOW) && reg(cpu,R1,&arg))
            fprintf(logfile," panel=%u",arg);
        fputc('\n',logfile);
        goto out;
    }
    if (site==FIRST || site>=STARTED) {
        static const char *const names[COUNT] = {
            [FIRST]="registration",
            [STARTED]="started",
            [PAUSED]="paused",
            [USER_ON]="user_on",
            [VISUAL_OFF]="visual_off",
            [HANDLER]="handler",
            [GATE]="gate",
            [RETURN_PATH]="return_path",
            [PASS_GATE]="pass_gate",
            [SHOW_CALL]="show_call",
            [RUNUP]="runup",
        };
        fprintf(logfile,"carousel event=%s homes=%u cpu=%u\n",names[site],homes,cpu_id);
        if (site!=FIRST) goto out;
    }
    if (!reg(cpu,SP,&sp)) { stop("sp"); goto out; }
    if (site>=FIRST) {
        if (!life.closed && !life.failed && !registration(cpu,site,sp)) {
            fprintf(logfile,"gap-site site=%u\n",(unsigned)site);
            gap();
        }
        goto out;
    }
    if (site == BEFORE) {
        if (!carousel_round_trips && homes>=2) goto out;
        if (sequence >= (carousel_round_trips ? 32u : 8u)) { stop("limit"); goto out; }
        if (g_atomic_int_get(&active) && now < call.expires) {
            stop("overlap"); goto out;
        }
        if (!reg(cpu,R0,&r0) || !reg(cpu,R1,&r1) || !reg(cpu,R2,&r2) ||
            !reg(cpu,R6,&fd) || r0 != fd || fd > 65535 || r1 != sp+36 ||
            r2 != 5 || !ram(sp,&physical)) { stop("read_abi"); goto out; }
        memset(&call,0,sizeof call);
        call.sp=sp; call.physical=physical; call.fd=fd;
        /* A blocking read may start well before the first HOME write. */
        call.expires=deadline; call.disabled=-1;
        fprintf(logfile,"begin seq=%u fd=%u\n",++sequence,fd);
        g_atomic_int_set(&active,1);
        goto out;
    }
    if (!g_atomic_int_get(&active)) goto out;
    if (now >= call.expires) goto incomplete;
    if (site == LIBC_TLS || site == PTHREAD_TLS) {
        /* The cancellation wrapper pushed r7 then {r0-r3,lr}. Verify the
         * exact calling frame before using glibc's cached getpid fields. */
        if (sp+24 != call.sp || call.phase != BEFORE ||
            !reg(cpu,LR,&lr) || lr != (site==LIBC_TLS ? 0x3502f9a4 : 0x350eee84))
            goto out;
        uint32_t saved[5], ids[2], mrc;
        if (!ram(call.sp,&physical) || physical != call.physical) goto out;
        if (!load(cpu,sp,saved,sizeof saved) || saved[0]!=call.fd ||
            saved[1]!=call.sp+36 || saved[2]!=5 || saved[4]!=sites[RETURNED].pc ||
            !load(cpu,sites[site].pc-4,&mrc,4) || mrc!=0xee1d2f70 ||
            !reg(cpu,R2,&r2) || r2<0x10458 ||
            !load(cpu,r2-0x458,ids,sizeof ids) || !ids[0] || !ids[1] ||
            ids[0]>4194304 || ids[1]>4194304) goto incomplete;
        call.tid=ids[0]; call.pid=ids[1]; call.phase=site;
        goto out;
    }
    /* The wrapper tail-calls triggerCommand. Its frame is 36+52 bytes,
     * triggerFilters adds 36+108. Match the same stack across migration. */
    unsigned depth = (site==HOTKEY || site==GUARD || site==FILTER || site==RESULT) ? 88 :
                     (site>=LIST && site<=FINISH) ? 232 : 0;
    if (sp+depth != call.sp || !ram(call.sp,&physical) || physical!=call.physical)
        goto out;
    if (!reg(cpu,R0,&r0)) goto incomplete;
    switch (site) {
    case RETURNED:
        if ((call.phase!=LIBC_TLS && call.phase!=PTHREAD_TLS) || r0!=5 ||
            !reg(cpu,R6,&fd) || fd!=call.fd || !load(cpu,sp+36,frame,5) ||
            (frame[0]!=15 && frame[0]!=5) ||
            memcmp(frame+1,home_payload,4)) goto incomplete;
        /* Legacy retry uses channel 15, ECSPI1 VUC uses channel 5. */
        call.home_channel=frame[0];
        homes++;
        call.expires=now+10000000;
        fprintf(logfile,"home seq=%u pid=%u tid=%u fd=%u count=5\n",
                sequence,call.pid,call.tid,fd);
        break;
    case COMMAND:
        if (call.phase!=RETURNED || !reg(cpu,LR,&lr) || lr!=sites[DONE].pc ||
            !reg(cpu,R1,&r1) || r1!=sp+16 || !load(cpu,r1,frame,5) ||
            frame[0]!=call.home_channel || memcmp(frame+1,home_payload,4)) goto incomplete;
        fprintf(logfile,"consumer seq=%u\n",sequence);
        break;
    case HOTKEY:
        if (call.phase!=COMMAND || r0>1) goto incomplete;
        call.disabled=r0;
        fprintf(logfile,"hotkey seq=%u disabled=%u\n",sequence,r0);
        break;
    case GUARD:
        if (call.phase!=HOTKEY || call.disabled!=0 || r0>1) goto incomplete;
        call.guard=r0;
        fprintf(logfile,"guard seq=%u allowed=%u\n",sequence,r0);
        break;
    case FILTER:
        /* Registration evidence has a two-HOME schema. Keep later
         * round-trip observations out of that registration ledger. */
        if (!carousel_round_trips || homes<=2) {
            if (life.pending || life.erase || life.provided || !same_manager(r0)) gap();
            if (!life.failed && !record(0,homes==1 ? "home1" : "home2")) gap();
            if (homes==2) life.closed=true;
        }
        if (call.phase!=GUARD || !call.guard || !reg(cpu,R1,&r1) || r1!=5 ||
            !reg(cpu,R2,&r2) || r2!=1 || !reg(cpu,R6,&fd) || fd!=call.sp+16)
            goto incomplete;
        break;
    case LIST: case PRED: case RET: case EMIT: case NEXT: case LENGTH: case FINISH:
        if (call.phase!=FILTER || !observe_row(cpu,site,r0)) goto incomplete;
        goto out;
    case RESULT:
        if (call.phase!=FILTER || !call.scan.ended || r0>1 || r0!=(unsigned)call.emitted) goto incomplete;
        fprintf(logfile,"scan seq=%u rows=%u",sequence,call.scan.count);
        for (unsigned i=0;i<2;i++)
            for (unsigned j=0;j<6;j++) fprintf(logfile," %u",call.scan.totals[i][j]);
        fputc('\n',logfile);
        fprintf(logfile,"filter seq=%u accepted=%u\n",sequence,r0);
        break;
    case DONE:
        if (call.phase==HOTKEY && call.disabled==1)
            fprintf(logfile,"blocked seq=%u\n",sequence);
        else if (call.phase==GUARD && !call.guard)
            fprintf(logfile,"guard_blocked seq=%u\n",sequence);
        else if (call.phase!=RESULT) goto incomplete;
        fprintf(logfile,"done seq=%u\n",sequence);
        g_atomic_int_set(&active,0);
        goto out;
    default: goto incomplete;
    }
    call.phase=site;
    goto out;
incomplete:
    fprintf(logfile,"incomplete seq=%u site=%u phase=%u\n",sequence,site,call.phase);
    g_atomic_int_set(&active,0);
out:
    g_mutex_unlock(&lock);
}


static bool aec_enabled, panel_enabled;
static const struct { unsigned off, word; const char *name, *hash; } aec_sites[]={
    {0x7b60,0xe92d43f0,"register","e87ee0ad2dec4d77abcefc8797cdc9852216c60202702ada7d524b8d75cf0a63"},
    {0xad8c,0xebffeb5d,"dispatch","116323d4e632653f105cf727bb825869c4dafb203017b25aeb155dda22e803be"},
    {0x6e80,0xe92d4ff0,"reply","9437eb8c7aa476003bcc18de0d2a20e69951837aaf779d3a258055960c3b48a2"},
    {0x6fec,0xebfffb64,"forward","9437eb8c7aa476003bcc18de0d2a20e69951837aaf779d3a258055960c3b48a2"},
    {0x6a08,0xe92d4ff0,"update","9437eb8c7aa476003bcc18de0d2a20e69951837aaf779d3a258055960c3b48a2"},
    {0x6cec,0xebfffbd3,"system","9437eb8c7aa476003bcc18de0d2a20e69951837aaf779d3a258055960c3b48a2"},
    {0x67d8,0xe1510004,"compare","9437eb8c7aa476003bcc18de0d2a20e69951837aaf779d3a258055960c3b48a2"},
    {0x68a8,0xebfffbe5,"start","9437eb8c7aa476003bcc18de0d2a20e69951837aaf779d3a258055960c3b48a2"},
    {0x68c0,0xebfffc54,"pause","9437eb8c7aa476003bcc18de0d2a20e69951837aaf779d3a258055960c3b48a2"},
    {0x505c,0xebfff82c,"started_call","c2b9d350b7da350b77ed1adece82c57193e9a966f6f1bb5d7898fe0f2cc33817"},
    {0x533c,0xebfff7cb,"paused_call","c2b9d350b7da350b77ed1adece82c57193e9a966f6f1bb5d7898fe0f2cc33817"},
    {0x558c,0xebfff67d,"lifecycle_call","c2b9d350b7da350b77ed1adece82c57193e9a966f6f1bb5d7898fe0f2cc33817"},
    {0x9c30,0xe3500000,"loaded","af8263e5b291289e5adbe9ffa46b6340406bf94765ee16c8588d9b8e6366a900"},
    {0x9c88,0xe12fff38,"metadata_call","af8263e5b291289e5adbe9ffa46b6340406bf94765ee16c8588d9b8e6366a900"},
    {0x7268,0xe59f3274,"error","e87ee0ad2dec4d77abcefc8797cdc9852216c60202702ada7d524b8d75cf0a63"},
    {0x7e40,0xe92d47f0,"constructor","e87ee0ad2dec4d77abcefc8797cdc9852216c60202702ada7d524b8d75cf0a63"},
    {0x3828,0xe3a0b000,"entry","7674937942f8e54385cb66bb58e7903b0898fddab585c10be937324810ab1194"},
    {0xde78,0xebffac2a,"carousel_control","add0b3e383cfb22b763642027dd6a2cfa3c3db7071dcf23a732321a1e8b6f872"},
    {0x5b10,0xe5bcf8f0,"plt_load","6bad5ec40c25240ec81b65840501dc84cd30ff40914c275142c6c463f4433c05"},
    {0xad90,0xeaffffc8,"continuation","116323d4e632653f105cf727bb825869c4dafb203017b25aeb155dda22e803be"},
    {0x6f4c,0x1a00005e,"id_branch","9437eb8c7aa476003bcc18de0d2a20e69951837aaf779d3a258055960c3b48a2"},
    {0x6fa8,0xebfffa9d,"id_error","9437eb8c7aa476003bcc18de0d2a20e69951837aaf779d3a258055960c3b48a2"},
    {0x70cc,0xe59d2010,"id_valid","e87ee0ad2dec4d77abcefc8797cdc9852216c60202702ada7d524b8d75cf0a63"},
    {0x7044,0xe8bd8ff0,"reply_pop","e87ee0ad2dec4d77abcefc8797cdc9852216c60202702ada7d524b8d75cf0a63"},
    {0xacb8,0xe59d0014,"cleanup","116323d4e632653f105cf727bb825869c4dafb203017b25aeb155dda22e803be"},
    {0x6fb8,0xebfffac3,"available","9437eb8c7aa476003bcc18de0d2a20e69951837aaf779d3a258055960c3b48a2"},
    {0x6eb4,0xe59d6888,"context","9437eb8c7aa476003bcc18de0d2a20e69951837aaf779d3a258055960c3b48a2"},
    {0x6a68,0xe3500000,"system_key","9437eb8c7aa476003bcc18de0d2a20e69951837aaf779d3a258055960c3b48a2"},
    {0x35e6c,0xe92d4030,"backend_session","6d32155a52356647df7a0550f3aa18e1e12e5c72adc1cc5d3ca28fb41dea1aba"},
    {0x27f6c,0xe59f3218,"policy_session","5f40816756bc6e784601223e04004de00f810c8bee91a90c014454db037f6be9"},
    {0x38118,0xe92d4030,"policy_change","ff291f86609886e112e529a2f93b90b4af1a9045b997eb001c8997406678dc64"},
    {0x21fc8,0xe92d4ff0,"manager_change","e1a259d181cb85a0a6ddd41454bddac50424ab224be32d2efcd28f80ce2e1427"},
    {0x36600,0xe59fc054,"manager_available","4269dc59a260e68a2bb0eb0677252c157c354d17c517809fea90aaf34a5025e7"},
    {0x34220,0xe59fc054,"service_available","253319947c9465e7f7823b865b4ab2e6156e10f4640c8117555aede3c66df2e8"},
    {0x1dcbc,0xe92d4ff0,"service_get","306162c48f6215fa000182564ca6e5d2376ae522ed35a8d670f32d6ff08e909b"},
    {0x22454,0xe92d4ff0,"manager_get","9b728e0c4d2a7a4ea3fcfda3a3c5ceef0caad21eba6f3820399bc82c6d8820cf"},
    {0x27d30,0xebffa802,"startup_change","5f40816756bc6e784601223e04004de00f810c8bee91a90c014454db037f6be9"},
    {0x231a4,0xe1a00009,"registration_pack","442c73d3e5a2ea4138fe1b15b94306c979f873fbe3028a90ddf6fa23e7923f0a"},
    {0x2320c,0xebffbea6,"registration_send","442c73d3e5a2ea4138fe1b15b94306c979f873fbe3028a90ddf6fa23e7923f0a"},
    {0x22024,0xe3530000,"manager_ready","9b728e0c4d2a7a4ea3fcfda3a3c5ceef0caad21eba6f3820399bc82c6d8820cf"},
    {0xb4d4,0xe92d43f0,"lc_nsm","4569a1304845f1dc50da1ede6c005ff5faf243ac6a6d4d335f0004cdbdc20e0c"},
    {0xb174,0xe92d47f0,"lc_register","4569a1304845f1dc50da1ede6c005ff5faf243ac6a6d4d335f0004cdbdc20e0c"},
    {0xc778,0xe59f3128,"lc_registered","bea72203128dcef07764b44b2acb88ca8613cc693beb454ff0fcc41523a47afb"},
    {0xc480,0xe92d47f0,"lc_get","bea72203128dcef07764b44b2acb88ca8613cc693beb454ff0fcc41523a47afb"},
    {0x9e60,0xe59fc384,"lc_received","09336189319db81f68b1ed04f9ae7be8d9ad578cc18a1925b08d3225e05f3c99"},
    {0x9998,0xe59fc438,"lc_changed","09336189319db81f68b1ed04f9ae7be8d9ad578cc18a1925b08d3225e05f3c99"},
    {0x990c,0xe59f307c,"lc_convert","09336189319db81f68b1ed04f9ae7be8d9ad578cc18a1925b08d3225e05f3c99"},
    {0x118a8,0xe92d4030,"lc_signal","2431e518e4050f381a96243e620f546894208133a09ba2ff708292e6ef74a855"},
    {0xae14,0xe92d47f0,"lc_client","c00c48c6e5653cd3bbd84d538a1f5d2120df35441ee097db4e573948567a4291"},
    {0xba38,0xe59f32cc,"lc_service","4569a1304845f1dc50da1ede6c005ff5faf243ac6a6d4d335f0004cdbdc20e0c"},
    {0x1141c,0xe92d0070,"sem_update","b97529a1d9df9ff701e51c0f0bb0b19a4b33c3ec2a81fab0f8b3dd9be232a2d9"},
    {0x114b4,0xe92d40f0,"session_write","b97529a1d9df9ff701e51c0f0bb0b19a4b33c3ec2a81fab0f8b3dd9be232a2d9"},
    {0x11538,0xe59f01d0,"product_pack","b97529a1d9df9ff701e51c0f0bb0b19a4b33c3ec2a81fab0f8b3dd9be232a2d9"},
    {0x11564,0xebffe95b,"nsm_set","b97529a1d9df9ff701e51c0f0bb0b19a4b33c3ec2a81fab0f8b3dd9be232a2d9"},
    {0x11568,0xe3500001,"nsm_result","b97529a1d9df9ff701e51c0f0bb0b19a4b33c3ec2a81fab0f8b3dd9be232a2d9"},
    {0x14db0,0xe5942008,"rtp_open","65b6d8c7254a5113ffa7a39e4906a788f61f1cba4b2a3523d6cd1ca150823381"},
    {0x14f24,0xebffdb87,"rtp_read","65b6d8c7254a5113ffa7a39e4906a788f61f1cba4b2a3523d6cd1ca150823381"},
    {0x14f28,0xe5942008,"rtp_return","65b6d8c7254a5113ffa7a39e4906a788f61f1cba4b2a3523d6cd1ca150823381"},
    {0x15ca0,0xebffd63c,"onuser_event","f61b538e63ed8b4ab51614f9e999ee30b6ac9e788f7d4d72d16b22edda11c190"},
    {0xdb60,0xe92d4010,"onuser_entry","0a55da1a0932d41406cca0098c6614b6b2db3686fc4cf0990f1574f296959f9c"},
    {0x12618,0xe59f3074,"onuser_dispatch","e637d04e890c5ba3290d2067e6934e9dca977d6343b2d11a2b99ff4e5ed78ef4"},
    {0x17414,0xe5849204,"session_init","4e2500703c18baeacf61c4f962ce42647fccaf7ab992c7bd20589f1eb9e53b61"},
    {0x13a74,0xebffe368,"rtp_write","116597fd9c635a3453e8e1acdb9b6dc79c69f3619c205f9754933fa94f435923"},
    {0x13a78,0xe5943008,"rtp_written","116597fd9c635a3453e8e1acdb9b6dc79c69f3619c205f9754933fa94f435923"},
};
_Static_assert(G_N_ELEMENTS(aec_sites)<=64,"tag overflow");
static bool life_page(Cpu *cpu,uint32_t base,const char *hash)
{
    uint64_t pa,pb;
    /* The main executable starts below the generic data reader's floor. */
    if ((base&4095) || base<0x8000 || base>=0xc0000000 ||
        !qemu_plugin_translate_vaddr(base,&pa) || (pa&4095) || pa<0x10000000 || pa>=ram_end)
        return false;
    g_byte_array_set_size(cpu->buf,0);
    if (!qemu_plugin_read_memory_vaddr(base,cpu->buf,4096) || cpu->buf->len!=4096 ||
        !qemu_plugin_translate_vaddr(base,&pb) || pa!=pb) return false;
    char *d=g_compute_checksum_for_data(G_CHECKSUM_SHA256,cpu->buf->data,4096);
    bool ok=d && !strcmp(d,hash);
    g_free(d);
    return ok;
}
/* A translated block may carry another mapping's VA. Derive a candidate
 * independently from the ARM return chain, then recheck the code pages.
 * After pop, SP-4 is only residual stack data, never proof on its own. */
static bool aec_return_page(Cpu *cpu,unsigned j,uint32_t *page)
{
    uint32_t sp,ret,off=0xad90;
    if(!reg(cpu,SP,&sp)) return false;
    switch(j){
    case 1: off=0xad7c; /* previous QByteArray BL */
        /* fall through */
    case 18: case 2:
        if(!reg(cpu,LR,&ret)) return false;
        break;
    case 3: case 20: case 21: case 22: case 25: case 26:
        if(!load(cpu,sp+0x884,&ret,4)) return false;
        break;
    case 23:
        if(!load(cpu,sp+32,&ret,4)) return false;
        break;
    case 19: case 24:
        if(!load(cpu,sp-4,&ret,4)) return false;
        break;
    case 5: case 27:
        /* update pushes 9 words then reserves 2096+12 bytes.
         * Saved LR is at SP+2140, returning to registration +0x6ff0. */
        off=0x6ff0;
        if(sp>UINT32_MAX-0x85f || !load(cpu,sp+0x85c,&ret,4)) return false;
        break;
    case 4:
        off=0x6ff0;
        if(!reg(cpu,LR,&ret)) return false;
        break;
    default: return false;
    }
    uint32_t bias=ret-off;
    if((bias&4095) || bias<0x10000 || bias>=0xbffe0000 ||
       !life_page(cpu,bias+0xa000,aec_sites[1].hash) ||
       !life_page(cpu,bias+0x6000,aec_sites[2].hash)) return false;
    *page=bias+(aec_sites[j].off&~4095u);
    return true;
}

/* No cross-event latch. The fixed ET_EXEC text must be present in this
 * address space. Shared code additionally needs an independent return
 * chain. A second valid but different mapping is ambiguous. */
static bool internal_image(Cpu *cpu, unsigned j, unsigned base,
                           bool translated_ok, bool chain_ok, unsigned chain)
{
    if (j>=9 && j<=11) {
        if (!translated_ok || base!=0xd000) return false;
    } else if (j==16) {
        if (!translated_ok || base!=0xb000) return false;
    } else if (!chain_ok || chain!=base) return false;
    return life_page(cpu,0xb000,aec_sites[16].hash) &&
           life_page(cpu,0xc000,"b4ffa193b134c8cedc86f6705fc71bf92508c888524acb6648bcca86aab334e9") &&
           life_page(cpu,0xd000,aec_sites[11].hash) &&
           life_page(cpu,base,aec_sites[j].hash);
}

static void life_hit(unsigned id,void *data)
{
    unsigned long v=GPOINTER_TO_SIZE(data);
    unsigned j=v&63,base=v&~4095UL;
    if(id>=G_N_ELEMENTS(cpus)) return;
    Cpu *cpu=&cpus[id];
    g_mutex_lock(&lock);
    unsigned translated=base;
    bool matched=life_page(cpu,base,aec_sites[j].hash);
    /* Shared TBs can execute at another mapping. QEMU may report the
     * block start at an interior instruction. Recover the site using the
     * translation delta, then require a live page digest in either case. */
    if(j>=28){
        uint32_t pc=0,arg,state;
        bool live=cpu->reg[LIVE_PC] && reg(cpu,LIVE_PC,&pc);
        uint32_t delta=(uint64_t)v>>32;
        if(live && (pc&4095)!=(aec_sites[j].off&4095)) pc+=delta;
        live=live && (pc&4095)==(aec_sites[j].off&4095);
        bool verified=live && life_page(cpu,pc&~4095u,aec_sites[j].hash);
        if(!verified){
            static unsigned misses[G_N_ELEMENTS(aec_sites)];
            unsigned n=++misses[j];
            if(!(n&(n-1))) fprintf(logfile,"aec_reject site=%s count=%u pc=%08x translated_match=%u\n",
                                    aec_sites[j].name,n,pc,matched);
            g_mutex_unlock(&lock);
            return;
        }
        fprintf(logfile,"aec_producer event=%s us=%" G_GINT64_FORMAT
                " homes=%u cpu=%u pc=%08x verified=%u translated_match=%u",
                aec_sites[j].name,g_get_monotonic_time(),homes,id,pc,verified,matched);
        if(j>=50){
            uint32_t r0,r1,lr;
            if(reg(cpu,R0,&r0) && reg(cpu,R1,&r1) && reg(cpu,LR,&lr))
                fprintf(logfile," r0=%u r1=%u lr=%08x bias=%08x",r0,r1,lr,pc-aec_sites[j].off);
            if(j>=52 && j<=54 && reg(cpu,R7,&arg)) fprintf(logfile," value=%u",arg);
        }
        if(j==62 && reg(cpu,R2,&arg)){
            uint8_t boot[6];
            uint32_t ptr;
            fprintf(logfile," length=%u",arg);
            if(verified && matched && arg==sizeof boot && reg(cpu,R1,&ptr) &&
               load(cpu,ptr,boot,sizeof boot)){
                fputs(" payload=",logfile);
                for(unsigned i=0;i<sizeof boot;i++) fprintf(logfile,"%02x",boot[i]);
            }
        }
        if(j==61 && reg(cpu,R8,&arg) && reg(cpu,R9,&state))
            fprintf(logfile," name_ptr=%08x initial=%u",arg,state);
        if((j<=31 || j==36) && reg(cpu,R1,&arg)){
            if(j!=31) fprintf(logfile," enum=%u",arg);
            else if(load(cpu,arg,&state,4)) fprintf(logfile," enum=%u",state);
        }
        uint32_t sp,lo,hi;
        if((j==42 || j==44 || j==46 || j==47) && reg(cpu,R1,&arg))
            fprintf(logfile," arg1=%u",arg);
        if((j==44 || j==45) && reg(cpu,R2,&arg)) fprintf(logfile," arg2=%u",arg);
        if(j==45 && reg(cpu,R3,&arg)) fprintf(logfile," arg3=%u",arg);
        if(j==39 && reg(cpu,R3,&arg)) fprintf(logfile," ready_byte=%u",arg);
        if((j==37 || j==38) && reg(cpu,SP,&sp)){
            fprintf(logfile," frame=%08x",sp);
            if(load(cpu,sp+0x74,&state,4)) fprintf(logfile," context0=%u",state);
            if(j==37 && reg(cpu,R2,&lo) && reg(cpu,R3,&hi))
                fprintf(logfile," id=%08x%08x",hi,lo);
        }
        fprintf(logfile,"\n");
        fflush(logfile);
        g_mutex_unlock(&lock);
        return;
    }
    bool translated_ok=matched;
    uint32_t chain=0;
    bool chain_ok=aec_return_page(cpu,j,&chain);
    if(!matched && chain_ok) {
        base=chain;
        matched=life_page(cpu,base,aec_sites[j].hash);
    }
    if(matched){
        /* Report page identity only. A mapping does not identify a PID. */
        bool hmi=life_page(cpu,0xb000,aec_sites[16].hash);
        bool calls=life_page(cpu,0xd000,aec_sites[11].hash);
        fprintf(logfile,"aec_sites event=%s hmi=%u calls=%u homes=%u",aec_sites[j].name,hmi,calls,homes);
        fprintf(logfile," image=%s",
                hmi && calls && internal_image(cpu,j,base,translated_ok,chain_ok,chain)
                ? "internal" : "unknown");
        fprintf(logfile," us=%" G_GINT64_FORMAT,g_get_monotonic_time());
        if(base!=translated) fprintf(logfile," candidate=return_chain translated=%08x",translated);
        if (j<=8 || j==14 || j==15) {
            uint32_t bias=base-(aec_sites[j].off&~4095u);
            fprintf(logfile," control_pages=%u%u%u",
                    life_page(cpu,bias+0x6000,aec_sites[2].hash),
                    life_page(cpu,bias+0x7000,aec_sites[0].hash),
                    life_page(cpu,bias+0xa000,aec_sites[1].hash));
        }
        uint32_t a,b;
        if(j<=8 || j>=18){
            uint32_t bias=base-(aec_sites[j].off&~4095u),sp,lr,got,ctx,lo,hi,self;
            fprintf(logfile," bias=%08x cpu=%u",bias,id);
            if(load(cpu,bias+0x16400,&got,4)) fprintf(logfile," got=%08x",got);
            if(reg(cpu,LR,&lr)) fprintf(logfile," lr=%08x",lr);
            if(reg(cpu,SP,&sp)){
                fprintf(logfile," sp=%08x",sp);
                /* AAPCS: this, alignment hole, uint64, indirect context. */
                if((j==1 || j==2 || j==18) && reg(cpu,R0,&self) &&
                   reg(cpu,R2,&lo) && reg(cpu,R3,&hi) && load(cpu,sp,&ctx,4))
                    fprintf(logfile," self=%08x id=%08x%08x ctx=%08x",self,hi,lo,ctx);
                if(j==23 && load(cpu,sp+32,&lr,4)) fprintf(logfile," resume=%08x",lr);
                if((j==3 || j==20 || j==26) && load(cpu,sp+0x884,&lr,4))
                    fprintf(logfile," saved=%08x",lr);
            }
        }
        if(j==2 && reg(cpu,SP,&a) && load(cpu,a,&b,4) && load(cpu,b,&a,4))
            fprintf(logfile," context0=%u",a);
        if((j==3 || j==4) && reg(cpu,R1,&a) && load(cpu,a,&b,4))
            fprintf(logfile," context0=%u",b);
        if(j==27 && reg(cpu,R0,&a)) fprintf(logfile," key_equal=%u",a==0);
        if(j==5 && reg(cpu,R1,&a)) fprintf(logfile," state=%u",a);
        if(j==6 && reg(cpu,R1,&a) && reg(cpu,R4,&b)) fprintf(logfile," prior=%u state=%u",a,b);
        if(j==12 && reg(cpu,R0,&a)) fprintf(logfile," loaded=%u",!!a);
        fprintf(logfile,"\n");
        fflush(logfile);
    } else {
        static unsigned rejected[G_N_ELEMENTS(aec_sites)];
        unsigned n=++rejected[j];
        if(!(n&(n-1))) fprintf(logfile,"aec_reject site=%s count=%u base=%08x\n",
                               aec_sites[j].name,n,translated);
    }
    g_mutex_unlock(&lock);
}

/* A translated block may carry another mapping's VA (see life_hit's
 * translated_match). A mismatched instruction word at a pinned site therefore
 * identifies a different mapping, not a broken observer: skip that callback
 * and keep tracing. Every registered hit still revalidates its page hash and
 * opcode at execution, so a wrong mapping can never be attributed. */
static bool opcode_skip(unsigned site, unsigned tag)
{
    return tag && site!=ENTER && site!=BROKER;
}

static void translate(struct qemu_plugin_tb *tb, void *unused)
{
    (void)unused;
    if (g_atomic_int_get(&stopped)) return;
    uint64_t start=qemu_plugin_tb_vaddr(tb);
    if (aec_enabled && start>=0x8000 && start<0xc0000000) {
        for(size_t i=0;i<qemu_plugin_tb_n_insns(tb);i++){
            struct qemu_plugin_insn *insn=qemu_plugin_tb_get_insn(tb,i);
            uint32_t pc=qemu_plugin_insn_vaddr(insn),word;
            for(unsigned j=0;j<G_N_ELEMENTS(aec_sites);j++){
                if ((pc&4095)!=(aec_sites[j].off&4095) || qemu_plugin_insn_size(insn)!=4 ||
                    qemu_plugin_insn_data(insn,&word,4)!=4 || word!=aec_sites[j].word) continue;
                qemu_plugin_register_vcpu_insn_exec_cb(insn,life_hit,QEMU_PLUGIN_CB_R_REGS,
                    GSIZE_TO_POINTER(((pc-start)<<32)|(pc&~4095u)|j));
            }
        }
    }
    /* Include a preceding page for a TB crossing a page boundary. */
    if (!(start>=0x35049000 && start<=0x3504abb8) &&
        !(start>=0x350ed000 && start<=0x350ee760) &&
        !(start>=0x375f7000 && start<=0x375fb7ec) &&
        !(start>=0x376f5000 && start<=0x376f6b98) &&
        !(panel_enabled && start>=0x3775e000 && start<=0x377649d0) &&
        !(start>=0x3778a000 && start<=0x3778b478) &&
        !(start>=0x37905000 && start<=0x37906a64) &&
        !(start>=0x3790b000 && start<=0x3790de88) &&
        !(start>=0x3776d000 && start<=0x37771d60)) return;
    size_t n=qemu_plugin_tb_n_insns(tb);
    for (size_t i=0;i<n;i++) {
        struct qemu_plugin_insn *insn=qemu_plugin_tb_get_insn(tb,i);
        uint64_t pc=qemu_plugin_insn_vaddr(insn);
        for (unsigned j=0;j<TOTAL_SITES;j++) {
            if (pc!=sites[j].pc) continue;
            uint32_t word=0;
            size_t size=qemu_plugin_insn_size(insn);
            if (size==4 && qemu_plugin_insn_data(insn,&word,4)!=4) size=0;
            unsigned tag=instruction_tag(j,size,word);
            if (j>=LUC_TIMEOUT && (tag || !panel_enabled)) continue;
            if (opcode_skip(j,tag)) {
                static unsigned rejected[TOTAL_SITES];
                g_mutex_lock(&lock);
                unsigned n=++rejected[j];
                if (!(n&(n-1)))
                    fprintf(logfile,"opcode_reject site=%u count=%u\n",j,n);
                g_mutex_unlock(&lock);
                continue;
            }
            qemu_plugin_register_vcpu_insn_exec_cb(insn,execute,QEMU_PLUGIN_CB_R_REGS,
                                                   GUINT_TO_POINTER(j|tag));
        }
    }
}

static void init_cpu(unsigned id, void *unused)
{
    (void)unused;
    static const char *names[NREG]={"r0","r1","r2","r6","r5","r7","r8","r3","r4","r9","sp","lr","pc"};
    if (id >= G_N_ELEMENTS(cpus)) return;
    GArray *list=qemu_plugin_get_registers();
    Cpu *cpu=&cpus[id];
    cpu->buf=g_byte_array_new();
    for (unsigned i=0;i<list->len;i++) {
        qemu_plugin_reg_descriptor d=g_array_index(list,qemu_plugin_reg_descriptor,i);
        for (unsigned j=0;j<NREG;j++)
            if (!g_ascii_strcasecmp(d.name,names[j]) || (j==SP && !strcmp(d.name,"r13"))
                || (j==LIVE_PC && !strcmp(d.name,"r15")) || (j==LR && !strcmp(d.name,"r14"))) cpu->reg[j]=d.handle;
    }
    g_array_free(list,TRUE);
    for (unsigned j=0;j<NREG;j++) if (j!=LIVE_PC && !cpu->reg[j]) {
        g_mutex_lock(&lock); stop("registers"); g_mutex_unlock(&lock);
        break;
    }
}

QEMU_PLUGIN_EXPORT int qemu_plugin_install(qemu_plugin_id_t id, const qemu_info_t *info,
                                           int argc, char **argv)
{
    if (!info->system_emulation || strcmp(info->target_name,"arm") ||
        info->version.cur!=7 || info->system.max_vcpus!=4 ||
        argc!=1 || !g_str_has_prefix(argv[0],"out=")) return -1;
    ram_end = guest_ram_end(g_getenv("NAC_HOME_TRACE_MEM"));
    int fd=open(argv[0]+4,O_CREAT|O_EXCL|O_WRONLY,0600);
    if (fd<0 || !(logfile=fdopen(fd,"w"))) return -1;
    setvbuf(logfile,NULL,_IONBF,0);
    carousel_round_trips=!g_strcmp0(g_getenv("NAC_HOME_TRACE_CAROUSEL_ROUND_TRIPS"),"1");
    aec_enabled=!g_strcmp0(g_getenv("NAC_STOCK_AEC_TRACE"),"1");
    panel_enabled=aec_enabled && !g_strcmp0(g_getenv("NAC_NATIVE_VUC_SYNC"),"1");
    /* A full stock boot reaches the report near 520 s; keep observing well
     * past the 2400 s probe limit so a post-report inspection cannot end the
     * trace before the HMI menu lifecycle runs. */
    deadline=g_get_monotonic_time()+(gint64)2400*G_USEC_PER_SEC;
    fprintf(logfile,"armed api=7 sites=%u\n",(unsigned)COUNT);
    if (panel_enabled) fprintf(logfile,"master_panel_armed sites=%u\n",(unsigned)(TOTAL_SITES-COUNT));
    if (aec_enabled) fprintf(logfile,"aec_armed sites=%u\n",(unsigned)G_N_ELEMENTS(aec_sites));
    qemu_plugin_register_vcpu_init_cb(id,init_cpu,NULL);
    qemu_plugin_register_vcpu_tb_trans_cb(id,translate,NULL);
    return 0;
}
