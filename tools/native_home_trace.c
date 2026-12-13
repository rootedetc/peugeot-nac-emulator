/* QEMU 11.1.4 ARM system plugin. Read-only callbacks on stock instructions.
 * Never log addresses, command buffers or arbitrary guest data. */
#include <qemu-plugin.h>
#include <stdio.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>

QEMU_PLUGIN_EXPORT int qemu_plugin_version = QEMU_PLUGIN_VERSION;
_Static_assert(QEMU_PLUGIN_VERSION == 7, "requires QEMU plugin API 7");

enum site { BEFORE, LIBC_TLS, PTHREAD_TLS, RETURNED, COMMAND, HOTKEY, GUARD,
            FILTER, EMIT, RESULT, DONE, COUNT };
static const struct { uint32_t pc, word; } sites[COUNT] = {
    [BEFORE]      = {0x3776e97c,0xebffba09}, /* bl read@plt */
    [LIBC_TLS]    = {0x3504abb8,0xe242cd13}, /* after mrc TPIDRURO -> r2 */
    [PTHREAD_TLS] = {0x350ee760,0xe242cd13},
    [RETURNED]    = {0x3776e980,0xe3500003},
    [COMMAND]     = {0x37771d60,0xe59f3038},
    [HOTKEY]      = {0x377711ac,0xe3500000},
    [GUARD]       = {0x37771544,0xe3500000},
    [FILTER]      = {0x3777170c,0xebffa6f8},
    [EMIT]        = {0x37770e58,0xebffac28},
    [RESULT]      = {0x37771710,0xe5948010},
    [DONE]        = {0x3776e9d8,0xe5940008}
};
enum reg { R0, R1, R2, R6, SP, LR, NREG };
typedef struct {
    struct qemu_plugin_register *reg[NREG];
    GByteArray *buf;
} Cpu;
static Cpu cpus[4];
static GMutex lock;
static FILE *logfile;
static gint active, stopped;
static gint64 deadline;
static unsigned sequence;
static struct {
    uint32_t sp, fd, pid, tid;
    uint64_t physical;
    enum site phase;
    int disabled, guard, emitted;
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
static bool ram(uint32_t addr, uint64_t *pa)
{
    return addr >= 0x10000 && addr < 0xc0000000 &&
           qemu_plugin_translate_vaddr(addr, pa) &&
           *pa >= 0x10000000 && *pa < 0x50000000;
}

static bool load(Cpu *cpu, uint32_t addr, void *dest, unsigned n)
{
    uint64_t pa;
    if (!ram(addr,&pa) || (addr & 4095) + n > 4096) return false;
    g_byte_array_set_size(cpu->buf, 0);
    if (!qemu_plugin_read_memory_vaddr(addr,cpu->buf,n) || cpu->buf->len != n)
        return false;
    memcpy(dest,cpu->buf->data,n);
    return true;
}

static void stop(const char *reason)
{
    g_atomic_int_set(&stopped,1);
    fprintf(logfile,"stop reason=%s\n",reason);
}

static void execute(unsigned cpu_id, void *data)
{
    enum site site = GPOINTER_TO_UINT(data);
    if (g_atomic_int_get(&stopped) || (site != BEFORE && !g_atomic_int_get(&active)))
        return;
    if (cpu_id >= G_N_ELEMENTS(cpus)) return;
    Cpu *cpu = &cpus[cpu_id];
    uint32_t sp, r0, r1, r2, lr, fd;
    uint64_t physical;
    static const unsigned char expected[] = {15,1,36,5,1};
    unsigned char frame[5];
    g_mutex_lock(&lock);
    if (g_atomic_int_get(&stopped)) goto out;
    gint64 now = g_get_monotonic_time();
    if (now >= deadline) { stop("deadline"); goto out; }
    if (!reg(cpu,SP,&sp)) { stop("sp"); goto out; }
    if (site == BEFORE) {
        if (sequence >= 8) { stop("limit"); goto out; }
        if (g_atomic_int_get(&active) && now < call.expires) {
            stop("overlap"); goto out;
        }
        if (!reg(cpu,R0,&r0) || !reg(cpu,R1,&r1) || !reg(cpu,R2,&r2) ||
            !reg(cpu,R6,&fd) || r0 != fd || fd > 65535 || r1 != sp+36 ||
            r2 != 5 || !ram(sp,&physical)) { stop("read_abi"); goto out; }
        memset(&call,0,sizeof call);
        call.sp=sp; call.physical=physical; call.fd=fd;
        /* A blocking read may start well before the first HOME write. */
        call.expires=now+180000000; call.disabled=-1;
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
                     site==EMIT ? 232 : 0;
    if (sp+depth != call.sp || !ram(call.sp,&physical) || physical!=call.physical)
        goto out;
    if (!reg(cpu,R0,&r0)) goto incomplete;
    switch (site) {
    case RETURNED:
        if ((call.phase!=LIBC_TLS && call.phase!=PTHREAD_TLS) || r0!=5 ||
            !reg(cpu,R6,&fd) || fd!=call.fd || !load(cpu,sp+36,frame,5) ||
            memcmp(frame,expected,5)) goto incomplete;
        call.expires=now+10000000;
        fprintf(logfile,"home seq=%u pid=%u tid=%u fd=%u count=5\n",
                sequence,call.pid,call.tid,fd);
        break;
    case COMMAND:
        if (call.phase!=RETURNED || !reg(cpu,LR,&lr) || lr!=sites[DONE].pc ||
            !reg(cpu,R1,&r1) || r1!=sp+16 || !load(cpu,r1,frame,5) ||
            memcmp(frame,expected,5)) goto incomplete;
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
        if (call.phase!=GUARD || !call.guard || !reg(cpu,R1,&r1) || r1!=5 ||
            !reg(cpu,R2,&r2) || r2!=1 || !reg(cpu,R6,&fd) || fd!=call.sp+16)
            goto incomplete;
        break;
    case EMIT:
        if (call.phase!=FILTER) goto incomplete;
        call.emitted=1;
        goto out;
    case RESULT:
        if (call.phase!=FILTER || r0>1 || r0!=(unsigned)call.emitted) goto incomplete;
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

static void translate(struct qemu_plugin_tb *tb, void *unused)
{
    (void)unused;
    if (g_atomic_int_get(&stopped)) return;
    uint64_t start=qemu_plugin_tb_vaddr(tb);
    /* Include a preceding page for a TB crossing a page boundary. */
    if (!(start>=0x35049000 && start<=0x3504abb8) &&
        !(start>=0x350ed000 && start<=0x350ee760) &&
        !(start>=0x3776d000 && start<=0x37771d60)) return;
    size_t n=qemu_plugin_tb_n_insns(tb);
    for (size_t i=0;i<n;i++) {
        struct qemu_plugin_insn *insn=qemu_plugin_tb_get_insn(tb,i);
        uint64_t pc=qemu_plugin_insn_vaddr(insn);
        for (unsigned j=0;j<COUNT;j++) {
            if (pc!=sites[j].pc) continue;
            uint32_t word=0;
            if (qemu_plugin_insn_size(insn)!=4 ||
                qemu_plugin_insn_data(insn,&word,4)!=4 || word!=sites[j].word) {
                g_mutex_lock(&lock);
                stop("opcode");
                g_mutex_unlock(&lock);
                return;
            }
            qemu_plugin_register_vcpu_insn_exec_cb(insn,execute,QEMU_PLUGIN_CB_R_REGS,
                                                   GUINT_TO_POINTER(j));
        }
    }
}

static void init_cpu(unsigned id, void *unused)
{
    (void)unused;
    static const char *names[NREG]={"r0","r1","r2","r6","sp","lr"};
    if (id >= G_N_ELEMENTS(cpus)) return;
    GArray *list=qemu_plugin_get_registers();
    Cpu *cpu=&cpus[id];
    cpu->buf=g_byte_array_new();
    for (unsigned i=0;i<list->len;i++) {
        qemu_plugin_reg_descriptor d=g_array_index(list,qemu_plugin_reg_descriptor,i);
        for (unsigned j=0;j<NREG;j++)
            if (!g_ascii_strcasecmp(d.name,names[j]) || (j==SP && !strcmp(d.name,"r13"))
                || (j==LR && !strcmp(d.name,"r14"))) cpu->reg[j]=d.handle;
    }
    g_array_free(list,TRUE);
    for (unsigned j=0;j<NREG;j++) if (!cpu->reg[j]) {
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
    int fd=open(argv[0]+4,O_CREAT|O_EXCL|O_WRONLY,0600);
    if (fd<0 || !(logfile=fdopen(fd,"w"))) return -1;
    setvbuf(logfile,NULL,_IONBF,0);
    deadline=g_get_monotonic_time()+420000000;
    fprintf(logfile,"armed api=7\n");
    qemu_plugin_register_vcpu_init_cb(id,init_cpu,NULL);
    qemu_plugin_register_vcpu_tb_trans_cb(id,translate,NULL);
    return 0;
}
