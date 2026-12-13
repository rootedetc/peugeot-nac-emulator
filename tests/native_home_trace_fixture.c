/* Host-only register and memory fixtures. No QEMU instance or device. */
#include "../tools/native_home_trace.c"
#include <assert.h>

#define STACK 0x70100800
#define THREAD 0x70200800
static uint32_t regs[NREG];
static uint32_t saved[] = {22, STACK+36, 5, 0, 0x3776e980};
static uint32_t ids[] = {92, 91};
static uint8_t bytes[] = {15, 1, 36, 5, 1};
static uint32_t mrc = 0xee1d2f70;

bool qemu_plugin_read_register(struct qemu_plugin_register *h, GByteArray *buf)
{
    g_byte_array_append(buf,(void *)h,4);
    return true;
}
bool qemu_plugin_translate_vaddr(uint64_t a, uint64_t *p)
{
    *p=0x10000000+(a&0xfffff);
    return true;
}
bool qemu_plugin_read_memory_vaddr(uint64_t a,GByteArray *buf,size_t n)
{
    if (a==STACK-24 && n==sizeof saved) g_byte_array_append(buf,(void *)saved,n);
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
    execute(0,GUINT_TO_POINTER(s));
}
int main(int argc, char **argv)
{
    assert(argc==2);
    int mode=atoi(argv[1]);
    logfile=stdout;
    puts("armed api=7");
    deadline=g_get_monotonic_time()+1000000;
    cpus[0].buf=g_byte_array_new();
    for (unsigned j=0;j<NREG;j++) cpus[0].reg[j]=(void *)&regs[j];
    regs[R6]=22;
    regs[R1]=STACK+36;
    regs[R2]=5;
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
    step(RETURNED,0,mode==7 ? 4 : 5);
    regs[LR]=sites[DONE].pc;
    regs[R1]=STACK+16;
    step(COMMAND,0,0);
    step(HOTKEY,88,mode==2);
    if (mode!=2) step(GUARD,88,mode!=3);
    if (mode!=2 && mode!=3) {
        regs[R1]=5; regs[R2]=1; regs[R6]=STACK+16;
        step(FILTER,88,0);
        if (mode==1) step(EMIT,232,0);
        step(RESULT,88,mode==1 || mode==8);
    }
    step(DONE,0,0);
    return 0;
}
