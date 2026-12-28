"""Compile the patch's actual UDC, using RAM and a manual fd event loop."""
from pathlib import Path
import subprocess
import tempfile
import unittest


PRELUDE = r"""
#include <assert.h>
#include <errno.h>
#include <fcntl.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/un.h>
#include <unistd.h>
#define BIT(n) (1u << (n))
#define MIN(a,b) ((a)<(b)?(a):(b))
#define USBINTR_MASK 63
#define MEMTXATTRS_UNSPECIFIED 0
#define container_of(p,t,m) ((t *)((char *)(p)-offsetof(t,m)))
#define g_new0(t,n) ((t *)calloc(n,sizeof(t)))
#define g_free free
#define g_strdup strdup
#define g_getenv getenv
#define error_report(...) fprintf(stderr, __VA_ARGS__)
#define qemu_socket socket
#define qemu_set_cloexec(fd) ((void)0)
static unsigned registrations, removals;
#define qemu_add_exit_notifier(n) (++registrations)
#define qemu_remove_exit_notifier(n) (++removals)
#define qemu_set_irq(p,v) (*(p)=(v))
typedef struct Notifier { void (*notify)(struct Notifier *,void *); } Notifier;
typedef struct {
    bool nac_otg;
    unsigned nac_usbmode, usbsts, usbintr;
    int *irq;
    uint8_t *as;
    struct NacUDC *nac;
} EHCIState;
static bool qemu_set_blocking(int fd, bool block, void *err) {
    return fcntl(fd,F_SETFL,block ? 0 : O_NONBLOCK)==0;
}
typedef void (*Handler)(void *);
static Handler rd[1024], wr[1024];
static void qemu_set_fd_handler(int fd,Handler r,Handler w,void *s) {
    assert(fd>=0 && fd<1024);
    rd[fd]=r; wr[fd]=w;
}
static uint8_t ram[0x30000];
static int dma_memory_read(uint8_t *as,uint32_t a,void *p,size_t n,int attrs) {
    if ((uint64_t)a+n>sizeof(ram)) return 1;
    memcpy(p,as+a,n); return 0;
}
static int dma_memory_write(uint8_t *as,uint32_t a,const void *p,size_t n,int attrs) {
    if ((uint64_t)a+n>sizeof(ram)) return 1;
    memcpy(as+a,p,n); return 0;
}
static unsigned lduw_le_p(const uint8_t *p) { return p[0]|(p[1]<<8); }
static uint32_t ldl_le_p(const uint8_t *p) {
    return lduw_le_p(p)|((uint32_t)lduw_le_p(p+2)<<16);
}
static void stw_le_p(uint8_t *p,unsigned v) { p[0]=v; p[1]=v>>8; }
static void stl_le_p(uint8_t *p,uint32_t v) { stw_le_p(p,v); stw_le_p(p+2,v>>16); }
"""

HARNESS = r"""
static int irq, host;
static EHCIState dev={.irq=&irq,.as=ram};
#define R(off) nac_read(&dev,off)
#define W(off,val) nac_write(&dev,off,val)
static void request(unsigned type,unsigned ep,const void *data,unsigned len) {
    uint8_t h[12]={'N','U','D','C'};
    int fd=dev.nac->client;
    stw_le_p(h+4,type); stw_le_p(h+6,ep); stl_le_p(h+8,len);
    assert(write(host,h,5)==5); rd[fd](&dev);
    assert(dev.nac->used==5);
    assert(write(host,h+5,7)==7); rd[fd](&dev);
    if (len && data) {
        assert(write(host,data,len)==len);
        while (dev.nac->used) rd[fd](&dev);
    }
}
static void reply(unsigned type,unsigned ep,const void *data,unsigned len) {
    uint8_t h[12], buf[65536];
    assert(recv(host,h,12,MSG_WAITALL)==12);
    assert(!memcmp(h,"NUDC",4) && lduw_le_p(h+4)==type);
    assert(lduw_le_p(h+6)==ep && ldl_le_p(h+8)==len);
    if (len) {
        unsigned got=0;
        while (got<len) {
            ssize_t n=recv(host,buf+got,len-got,0);
            assert(n>0);
            got+=n;
            int fd=dev.nac->client;
            if (wr[fd]) wr[fd](&dev);
        }
        assert(!memcmp(buf,data,len));
    }
}
static void done(unsigned ep,int status) {
    uint8_t b[4]; stl_le_p(b,status); reply(6,ep,b,4);
}
static void queue(unsigned i,unsigned n,unsigned buf) {
    unsigned td=0x2000+32*i;
    stl_le_p(ram+0x1008+64*i,td);
    stl_le_p(ram+td,1);
    stl_le_p(ram+td+4,(n<<16)|0x8080);
    stl_le_p(ram+td+8,buf);
    stl_le_p(ram+td+12,0x6000);
}
int main(void) {
    struct sockaddr_un sa={.sun_family=AF_UNIX};
    uint8_t setup[8]={0x80,6,0,1,0,0,8,0}, max[4]={8}, state[8]={1,0,0,0,2};
    strcpy(sa.sun_path,"udc.sock");
    setenv("NAC_CHIPIDEA_SOCK",sa.sun_path,1);
    W(0x1a8,2); assert(!R(0x1a8));
    dev.nac_otg=true;
    nac_reset(&dev);
    assert(R(0x1a4)==0x1100);
    W(0x1a8,3);
    host=socket(AF_UNIX,SOCK_STREAM,0);
    assert(connect(host,(struct sockaddr *)&sa,sizeof(sa))==0);
    rd[dev.nac->server](&dev);
    NacUDC *u=dev.nac;
    int server=u->server, client=u->client;
    char *path=u->path;
    unsigned ie=BIT(24)|BIT(27)|BIT(28);
    assert(!irq && (R(0x1a4)&0x1900)==0x900);
    assert((R(0x1a4)&0x90000)==0x90000);
    W(0x1a4,BIT(24)|BIT(27));
    assert(irq && nac_otg_irq(u));
    W(0x1a4,ie|BIT(16));
    assert(irq && !(R(0x1a4)&BIT(16)) && (R(0x1a4)&ie)==ie);
    u->otg |= 0x007f0000;
    W(0x1a4,0x7f7fff55);
    assert(!irq && R(0x1a4)==0x7f000955);
    W(0x1a8,2); W(0x140,1); W(0x1c4,0x800080);
    u->used=3; u->queued=8; u->sent=2;
    W(0x140,2);
    assert(!R(0x140) && !R(0x1a8) && !u->ctrl[1]);
    assert(u->used==3 && u->queued==8 && u->sent==2);
    u->used=u->queued=u->sent=0;
    nac_reset(&dev);
    assert(dev.nac==u && u->server==server && u->client==client);
    assert(u->path==path && !access(path,F_OK) && rd[server] && rd[client]);
    assert(registrations==1 && !removals && R(0x1a4)==0x90900);
    W(0x1a4,ie); assert(irq);
    W(0x1a4,ie|BIT(16)); assert(irq);
    W(0x1a4,ie|BIT(19)); assert(!irq);
    W(0x1a4,0x190000); assert(!irq);
    request(1,0,NULL,0); done(0,-19);
    W(0x1a8,2); assert(R(0x1c0)==0x00800080);
    W(0x140,0x6001); assert(R(0x140)==0x6001);
    W(0x140,1); W(0x148,0x147); W(0x158,0x17ff);
    assert(R(0x158)==0x1000 && R(0x184)==0x08000005);
    request(8,0,NULL,0); reply(7,0,state,8);
    W(0x154,0xab000000); W(0x144,0x147);
    request(1,0,NULL,0); done(0,0);
    assert(irq && R(0x144)==0x44 && !R(0x154));
    W(0x144,0x44); assert(!irq);
    request(2,0,setup,8); done(0,0);
    assert(!memcmp(ram+0x1028,setup,8) && R(0x1ac)==1 && irq);
    W(0x1ac,1); W(0x144,1); assert(!irq && !R(0x1ac));

    request(4,0x80,max,4);
    assert(dev.nac->req[1].pending);
    queue(1,8,0x3ffc);
    memcpy(ram+0x3ffc,"abcd",4); memcpy(ram+0x6000,"efgh",4);
    W(0x1b0,BIT(16)); reply(5,0x80,"abcdefgh",8);
    assert(!R(0x154) && irq && R(0x1bc)==BIT(16));
    assert(ldl_le_p(ram+0x2024)==0x8000 && ldl_le_p(ram+0x104c)==0x8000);
    W(0x1bc,BIT(16)); assert(!R(0x1bc));
    queue(0,0,0); W(0x1b0,1); request(3,0,NULL,0); done(0,0);
    assert(R(0x1bc)==1 && !R(0x1b8));
    /* SET_ADDRESS and SET_CONFIGURATION each finish with EP0 IN ZLP. */
    uint8_t address[8]={0,5,5}, configure[8]={0,9,1}, zero[4]={0};
    for (unsigned j=0;j<2;j++) {
        uint8_t *packet=j ? configure : address;
        W(0x1bc,1); W(0x144,1);
        request(2,0,packet,8); done(0,0);
        assert(!memcmp(ram+0x1028,packet,8) && R(0x1ac)==1 && irq);
        W(0x1ac,1); W(0x144,1);
        if (!j) W(0x154,0x0b000000);
        queue(1,0,0); W(0x1b0,BIT(16));
        request(4,0x80,zero,4); reply(5,0x80,NULL,0);
        assert(R(0x154)==0x0a000000 && irq && R(0x1bc)==BIT(16));
        W(0x1bc,BIT(16)); W(0x144,1);
    }
    request(3,1,"bulk",4); assert(dev.nac->req[2].pending);
    queue(2,8,0x7ffe); W(0x1b0,2); done(1,0);
    assert(!memcmp(ram+0x7ffe,"bu",2) && !memcmp(ram+0x6000,"lk",2));
    assert(ldl_le_p(ram+0x2044)==0x48000);
    memcpy(ram+0x6000,"efgh",4);
    queue(3,4,0x3ffc); queue(5,4,0x6000);
    stl_le_p(ram+0x2060,0x20be); stl_le_p(ram+0x2064,0x40080);
    W(0x1b0,BIT(17)); request(4,0x81,max,4); reply(5,0x81,"abcdefgh",8);
    W(0x1c4,0x10001); request(4,0x81,max,4); done(0x81,-32);
    request(3,1,NULL,0); done(1,-32);
    W(0x1b0,4); assert(R(0x1b8)==4); W(0x1b4,4); assert(!R(0x1b8));
    queue(5,0,0); W(0x1b0,BIT(18)); request(4,0x82,max,4);
    reply(5,0x82,NULL,0);
    /* Four dTDs, each using all five pages, with socket backpressure. */
    int small=4096;
    assert(!setsockopt(dev.nac->client,SOL_SOCKET,SO_SNDBUF,&small,sizeof(small)));
    for (unsigned j=0;j<65536;j++) ram[0x10001+j]=j;
    stl_le_p(ram+0x1008+64*7,0x3000);
    for (unsigned j=0;j<4;j++) {
        uint8_t *td=ram+0x3000+32*j;
        stl_le_p(td,j==3 ? 1 : 0x3020+32*j);
        stl_le_p(td+4,0x40000080|(j==3 ? 0x8000 : 0));
        for (unsigned k=0;k<5;k++)
            stl_le_p(td+8+4*k,0x10001+0x4000*j+4096*k);
    }
    stl_le_p(max,65536); W(0x1b0,BIT(19)); request(4,0x83,max,4);
    reply(5,0x83,ram+0x10001,65536);
    assert(!dev.nac->queued && !R(0x1b8));
    /* Reject the 65th descriptor without touching its token. */
    stl_le_p(ram+0x1008+64*9,0x4000);
    for (unsigned j=0;j<65;j++) {
        stl_le_p(ram+0x4000+32*j,0x4020+32*j);
        stl_le_p(ram+0x4004+32*j,0x10080);
    }
    W(0x1b0,BIT(20)); request(4,0x84,max,4); done(0x84,-32);
    assert(ldl_le_p(ram+0x4804)==0x10080 && (R(0x144)&2));
    request(3,0,NULL,65537); assert(dev.nac->client==-1);
    assert((R(0x1a4)&0x1900)==0x1100 && !(R(0x184)&5));
    close(host);
    W(0x140,2); assert(!R(0x1a8) && !irq && !R(0x140));
    assert(dev.nac->server>=0);
    nac_destroy(&dev); assert(removals==1); assert(access(sa.sun_path,F_OK)<0);
}
"""


class ChipIdeaTests(unittest.TestCase):
    def test_controller(self):
        patch = (Path(__file__).resolve().parents[1] /
                 'tools/patches/qemu-11.1.4-chipidea-otg.patch').read_text()
        self.assertIn('i == 0 && !g_strcmp0(g_getenv("NAC_CHIPIDEA_OTG"), "1")', patch)
        self.assertIn('CHIPIDEA_USBx_DCCPARAMS_HC | BIT(7) | 8', patch)
        section = patch.split('+++ b/hw/usb/chipidea-udc.inc\n')[1].split('diff --git')[0]
        code = '\n'.join(line[1:] for line in section.splitlines()
                         if line.startswith('+') and not line.startswith('+#include'))
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / 'controller'
            subprocess.run(['cc', '-Wall', '-Werror', '-x', 'c', '-', '-o', exe],
                           input=PRELUDE + code + HARNESS, text=True, check=True)
            subprocess.run([exe], cwd=tmp, timeout=10, check=True)
