/* nav_wart_mutation.c -- reproduce run3's `mutex_roundtrip=22` as a MODEL.
 *
 * The guest object is a 0x68-byte block whose pthread_mutex_t lives at +0x38
 * (glibc 2.18, 24 bytes).  nav run3's build_fixture() did:
 *     pthread_mutex_init(this+0x38, 0)
 *     this+0x34 = this+0x3e = this+0x44 = vptr      <-- 0x3c/0x44 inside it
 *     lock(this+0x38); unlock(...)                 <-- answered 22
 *
 * A HOST glibc cannot be made to answer 22 this way (its mutex is 64 bytes and
 * ignores most of them, and some corruptions HANG instead), so this program
 * models the 24-byte guest mutex: a mutex whose __kind word (offset 12, i.e.
 * object+0x44) was overwritten by a pointer is no longer an initialised
 * mutex, and glibc 2.18's pthread_mutex_lock answers EINVAL (22) for it.
 *
 * Everything the model is based on is printed, so nobody has to take the
 * claim on faith: the words of the 24-byte region before and after the old
 * build, and the size of THIS host's pthread_mutex_t.
 *
 * This is NOT evidence about the guest.  Run3's number is read back from
 * evidence/nav-2026-12-07/run3/console-final.log; the fixed layout is proven
 * with the host's REAL pthread_mutex (test_nav_run4_prep).
 */
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#define FX_SIZE 0x68
#define FX_MUTEX 0x38
#define FX_MUTEX_LEN 24      /* guest glibc 2.18 */
#define VPTR 0x76f20df0u     /* run3's fixture vptr=0x76f20df0 */

static void guest_mutex_init(unsigned char *m)
{
    memset(m, 0, FX_MUTEX_LEN);
}

/* glibc 2.18's mutex has __kind in mutex offset 12 (object+0x44) and
 * __nusers +4 (object+0x40).  A word that is none of the kinds glibc accepts
 * is EINVAL; that is the model's stand-in for pthread_mutex_lock's check. */
static int guest_mutex_roundtrip(const unsigned char *m)
{
    uint32_t kind;
    memcpy(&kind, m + 12, 4);
    if (kind == 0 || kind == 1 || kind == 2 || (kind & ~0x7fu) == 0) return 0;
    return 22; /* EINVAL */
}

static uint32_t w32(const unsigned char *o, unsigned off)
{
    uint32_t v;
    memcpy(&v, o + off, 4);
    return v;
}

static void dump(const char *tag, const unsigned char *m)
{
    int i;
    printf("%s", tag);
    for (i = 0; i < FX_MUTEX_LEN; i += 4) printf(" %08x", w32(m, i));
    printf("\n");
}

int main(void)
{
    static unsigned char oldo[FX_SIZE];
    static unsigned char newo[FX_SIZE];

    /* ---- run3's order: init, then the "vptr" words at +0x34/+0x3e/+0x44 -- */
    memset(oldo, 0, sizeof oldo);
    guest_mutex_init(oldo + FX_MUTEX);
    dump("old_mutex_before=", oldo + FX_MUTEX);
    *(volatile uint32_t *)(oldo + 0x34) = VPTR;   /* FX_V34W  */
    *(volatile uint32_t *)(oldo + 0x3e) = VPTR;   /* FX_V3CW: hi of +0x3c */
    *(volatile uint32_t *)(oldo + 0x44) = VPTR;   /* FX_V44W */
    dump("old_mutex_after=", oldo + FX_MUTEX);

    /* ---- run4's order: nothing of ours inside +0x38..+0x4f ------------- */
    memset(newo, 0, sizeof newo);
    guest_mutex_init(newo + FX_MUTEX);
    *(volatile uint32_t *)(newo + 0x00) = VPTR;
    *(volatile uint32_t *)(newo + 0x04) = VPTR;
    *(volatile uint32_t *)(newo + 0x34) = 0;      /* observer not registered */
    dump("new_mutex_after=", newo + FX_MUTEX);

    printf("off=0x%x old_roundtrip=%d new_roundtrip=%d kind_after=%u "
           "w44_after=0x%x w34=0x%x host_sizeof_mutex=%u\n", FX_MUTEX,
           guest_mutex_roundtrip(oldo + FX_MUTEX),
           guest_mutex_roundtrip(newo + FX_MUTEX),
           w32(oldo, FX_MUTEX + 12), w32(oldo, 0x44), w32(newo, 0x34),
           (unsigned)sizeof(pthread_mutex_t));
    return 0;
}
