/* Host-only register and memory fixtures. No QEMU instance or device. */
#include "../tools/native_home_trace.c"
#include <assert.h>

#define STACK 0x70100800
#define THREAD 0x70200800
static uint32_t regs[NREG];
static uint32_t saved[] = {22, STACK+36, 5, 0, 0x3776e980};
static uint32_t ids[] = {92, 91};
static uint8_t bytes[] = {15, 1, 36, 5, 1};
#define LINE 0x70500100
static uint32_t input[7]={15,0,36,5,0,123,1}, output[3]={32,0,178};
static bool bad_opcode;
static uint32_t caller, saved_lr;
static uint8_t code[4096];
static uint8_t image_pages[5][4096];
static int mode;
static unsigned translations;
#define CLIENT 0x70502000
#define MANAGER 0x70503000
#define IFACE 0x70504000
static uint32_t mrc = 0xee1d2f70;

bool qemu_plugin_read_register(struct qemu_plugin_register *h, GByteArray *buf)
{
    g_byte_array_append(buf,(void *)h,4);
    return true;
}
bool qemu_plugin_translate_vaddr(uint64_t a, uint64_t *p)
{
    *p=0x10000000+(a&0xfffff);
    if (a==0x3778b000 && ++translations>=3 && mode==55) *p+=4096;
    if (a==STACK-4 && mode==49 && life.entered) *p+=4096;
    return true;
}
bool qemu_plugin_read_memory_vaddr(uint64_t a,GByteArray *buf,size_t n)
{
    if ((mode==90 || mode==91) && a==STACK+0x85c && n==4) {
        uint32_t saved=mode==90 ? 0x106ff0 : 0x106ff4;
        g_byte_array_append(buf,(void *)&saved,n);
        return true;
    }
    if ((mode==90 || mode==91) && n==4096 && (a==0x206000 || a==0x10a000 || a==0x106000 || (a>=0xb000 && a<=0xd000))) {
        g_byte_array_append(buf,image_pages[a==0x10a000 ? 4 : (a==0x106000 || a==0x206000) ? 3 : (a-0xb000)/4096],n);
        return true;
    }
    for (unsigned i=0;i<5;i++) {
        if (a==predicates[i].pc && n==4) {
            uint32_t word=predicates[i].word+bad_opcode;
            g_byte_array_append(buf,(void *)&word,n);
            return true;
        }
    }
    if ((a==0x3778b000 || a==0x37906000 || a==0x3790c000 || a==0x3790d000) && n==sizeof code && mode!=56)
        g_byte_array_append(buf,code,n);
    else if (a==STACK-4 && n==4) g_byte_array_append(buf,(void *)&saved_lr,n);
    else if (a==STACK+308 && n==4) g_byte_array_append(buf,(void *)&caller,n);
    else if (a==LINE && n==sizeof input) g_byte_array_append(buf,(void *)input,n);
    else if (a==LINE+28 && n==sizeof output) g_byte_array_append(buf,(void *)output,n);
    else if (a==STACK-24 && n==sizeof saved) g_byte_array_append(buf,(void *)saved,n);
    else if (a==THREAD-0x458 && n==8) g_byte_array_append(buf,(void *)ids,n);
    else if ((a==STACK+36 || a==STACK+16) && n==5) g_byte_array_append(buf,bytes,n);
    else if ((a==0x3504abb4 || a==0x350ee75c) && n==4) g_byte_array_append(buf,(void *)&mrc,n);
    else return false;
    return true;
}
static void step(enum site s, unsigned depth, unsigned r0)
{
    regs[SP]=STACK-depth;
    regs[R0]=r0;
    /* Lifecycle-only cases isolate registration from the mapping checks.
     * Modes 50–59 and 70+ exercise execution with supplied pages. */
    if ((mode<50 && (s==ENTER || s==BROKER)) || s==FIRST) {
        if (!life.failed && !registration(&cpus[0],s,regs[SP])) gap();
    } else execute(0,GUINT_TO_POINTER(s));
}
int main(int argc, char **argv)
{
    assert(argc==2);
    mode=atoi(argv[1]);
    logfile=stdout;
    printf("armed api=7 sites=%u\n",(unsigned)COUNT);
    deadline=g_get_monotonic_time()+1000000;
    cpus[0].buf=g_byte_array_new();
    for (unsigned j=0;j<NREG;j++) cpus[0].reg[j]=(void *)&regs[j];
    if (mode==90 || mode==91) {
        assert(fread(image_pages,1,sizeof image_pages,stdin)==sizeof image_pages);
        regs[LR]=0x10ad90;
        life_hit(0,GSIZE_TO_POINTER(mode==90 ? 0x106002 : 0x206002));
        regs[SP]=STACK;
        regs[R0]=mode-90;
        regs[R1]=2;
        life_hit(0,GSIZE_TO_POINTER(0x106000 | 27));
        life_hit(0,GSIZE_TO_POINTER(0x106000 | 5));
        return 0;
    }
    if (mode>=70 && mode<100) {
        assert(fread(code,1,sizeof code,stdin)==sizeof code);
        enum site site=mode==80 ? FIRST : STARTED+mode-70;
        assert(site<COUNT);
        uint32_t word;
        memcpy(&word,code+(sites[site].pc&4095),4);
        homes=1;
        life.closed=true;
        execute(0,GUINT_TO_POINTER(site|instruction_tag(site,4,word)));
        return 0;
    }
    if (mode==58) {
        /* Translation-time mismatch policy: a pinned site whose word does not
         * match is skipped, except ENTER/BROKER, whose alternate stock words
         * stay registered as the screen mapping. */
        for (unsigned s=0;s<COUNT;s++) {
            unsigned good=instruction_tag(s,4,sites[s].word);
            unsigned bad=instruction_tag(s,4,sites[s].word^1);
            printf("mismatch site=%u good_skip=%u bad_tag=%u bad_skip=%u\n",
                   s,opcode_skip(s,good),bad,opcode_skip(s,bad));
        }
        unsigned tag=instruction_tag(ENTER,4,0xe3c40001);
        printf("alternate enter tag=%u skip=%u\n",tag,opcode_skip(ENTER,tag));
        tag=instruction_tag(BROKER,4,0xe59d3040);
        printf("alternate broker tag=%u skip=%u\n",tag,opcode_skip(BROKER,tag));
        return 0;
    }
    if (mode>=50 && mode<60) {
        assert(fread(code,1,sizeof code,stdin)==sizeof code);
        if (mode==53) code[17]^=1;
        regs[SP]=STACK;
        for (unsigned i=0;i<2;i++) {
            enum site site=i ? BROKER : ENTER;
            uint32_t word;
            memcpy(&word,code+(sites[site].pc&4095),4);
            unsigned tag=instruction_tag(site,mode==54 ? 2 : 4,word);
            if (mode==52) tag^=SCREEN_TAG;
            if (mode==57) life.failed=true;
            execute(0,GUINT_TO_POINTER(site|tag));
        }
        return 0;
    }
    if (mode>=40) {
        /* Modes 100/101 replay the mode-46 path after a second, unrelated
         * HMI client registers the same numeric rows: 100 = FIRST only,
         * 101 = both kinds. The tracked sequence must still be attributed.
         * Mode 102 re-registers the tracked client's own rows. */
        bool foreign = mode>=100 && mode<=101;
        bool re_register = mode==102;
        unsigned foreign_kinds = mode==101 ? 2u : 1u;
        if (mode>=100) mode=46;
        for (unsigned i=0;i<2;i++) {
            enum site source=i ? SECOND : FIRST;
            input[6]=!i; output[0]=i ? 2 : 32; output[2]=i ? 9773 : 178;
            regs[R1]=regs[R4]=LINE;
            regs[R2]=regs[R5]=LINE+28;
            regs[R7]=CLIENT;
            caller=sites[source].pc+4+(mode==44);
            step(source,0,CLIENT);
            step(LOOKUP,0,mode>=60 ? IFACE : 0);
            if (mode>=60) {
                regs[R7]=STACK+20;
                if (mode==61) caller++;
                step(DIRECT,mode==62 ? 8 : 0,IFACE);
                saved_lr=regs[LR]=sites[DIRECT].pc+4;
                step(PROVIDER,0,IFACE);
                step(OUTBOUND,472,0);
                if (mode==63) step(OUTBOUND,472,0);
                step(mode==64 ? REPLAY_RET : DIRECT_RET,0,0);
            }
        }
        if (foreign) {
            for (unsigned i=0;i<foreign_kinds;i++) {
                input[6]=!i; output[0]=i ? 2 : 32; output[2]=i ? 9773 : 178;
                regs[R1]=LINE; regs[R2]=LINE+28;
                step(i ? SECOND : FIRST,0,0x70506000);
            }
        }
        if (re_register) {
            for (unsigned i=0;i<2;i++) {
                input[6]=!i; output[0]=i ? 2 : 32; output[2]=i ? 9773 : 178;
                regs[R1]=LINE; regs[R2]=LINE+28;
                step(i ? SECOND : FIRST,0,CLIENT);
            }
        }
        if (mode!=40 && mode<60) step(AVAILABLE,0,IFACE);
        if (mode==45 || mode==46) step(ENTER,0,0);
        if (mode>=42 && mode<60) for (unsigned i=0;i<2;i++) {
            input[6]=!i; output[0]=i ? 2 : 32; output[2]=i ? 9773 : 178;
            regs[R1]=LINE; regs[R2]=LINE+28;
            step(REPLAY,0,IFACE);
            regs[LR]=sites[REPLAY].pc+4;
            step(PROVIDER,0,IFACE);
            saved_lr=regs[LR]+(mode==47);
            if (mode!=42) step(OUTBOUND,mode==48 ? 468 : 472,0);
            step(REPLAY_RET,0,0);
            if (mode==42) {
                step(OUTBOUND,472,0);
                continue;
            }
            if (mode==45) continue;
            regs[R2]=LINE; regs[R3]=LINE+28;
            step(BROKER,0,CLIENT);
            step(MASTER,0,MANAGER);
            regs[R1]=LINE-4;
            step(APPEND,0,MANAGER+12);
            step(APPENDED,0,0);
            regs[R9]=LINE-4; regs[R5]=MANAGER;
            step(REMOVE,0,0);
            step(REMOVED,0,0);
        }
        mode=12;
    }
    regs[R6]=22;
    regs[R1]=STACK+36;
    regs[R2]=5;
    if (mode==27) homes=2;
    if (mode==9) deadline=0;
    if (mode==10) sequence=8;
    step(BEFORE,0,22);
    if (mode==11) step(BEFORE,0,22);
    regs[R2]=THREAD;
    regs[LR]=mode==1 ? 0x350eee84 : 0x3502f9a4;
    if (mode==4) saved[4]++;
    if (mode==5) bytes[4]=0;
    if (mode==6) ids[1]=0;
    step(mode==1 ? PTHREAD_TLS : LIBC_TLS,24,0);
    if (mode==28 || mode==29) bytes[0]=5;
    step(RETURNED,0,mode==7 ? 4 : 5);
    regs[LR]=sites[DONE].pc;
    regs[R1]=STACK+16;
    if (mode==29) bytes[0]=15;
    step(COMMAND,0,0);
    step(HOTKEY,88,mode==2);
    if (mode!=2) step(GUARD,88,mode!=3);
    if (mode!=2 && mode!=3) {
        regs[R1]=5; regs[R2]=1; regs[R6]=STACK+16;
        step(FILTER,88,MANAGER);
        regs[R8]=mode==12 ? 0 : mode==14 ? 513 : mode==15 ? 2 : 1;
        step(LIST,232,0);
        bad_opcode=mode==16;
        if (mode==13) output[2]++;
        if (mode==21) input[2]++;
        if (mode==22) input[6]=0;
        for (unsigned row=0; row<(mode==12 ? 0u : mode==15 ? 2u : 1u); row++) {
            regs[R5]=row;
            if (row) { input[6]=0; output[0]=2; output[2]=9773; }
            for (unsigned k=0;k<5;k++) {
                regs[R7]=k+1;
                regs[R8]=predicates[k].pc;
                regs[R1]=LINE;
                regs[R2]=LINE+28;
                if (mode==17 && k==1) input[1]++;
                if (mode==18) regs[R7]++;
                if (mode==23) regs[R2]++;
                step(PRED,232,0);
                if (mode==19) regs[R8]++;
                bool pass=mode==1 || k<(row ? 1u : mode>=30 ? (unsigned)mode-30 : 3u);
                if (mode!=20) step(RET,232,pass);
                if (!pass) break;
            }
            if (mode==1) step(EMIT,232,0);
            if (mode!=24) step(NEXT,232,0);
            regs[R5]++;
            regs[R8]=(mode==15 || mode==26) ? 2 : 1;
            step(LENGTH,232,0);
        }
        if (mode!=25) step(FINISH,232,0);
        step(RESULT,88,mode==1 || mode==8);
    }
    step(DONE,0,0);
    return 0;
}
