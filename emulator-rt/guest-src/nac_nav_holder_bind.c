/* nac_nav_holder_bind.c - resolve the LIVE libNavKit.NDS.so base and the
 * IActiveUserProfileManager holder at runtime, then bind a CONTRACT-FAITHFUL,
 * LABELLED stand-in fixture through the shipped setter; optionally trace the
 * nav gate at 0x3823a144 and the key function at 0x3824fd04.
 *
 * WHY (rewritten 2026-12-07 for notes/re/confstore-abi-2026-12-07.md)
 * --------------------------------------------------------------------
 * The earlier fixture was one `return 0` stub in all 24 vtable words and a
 * calloc'd object with no mutex.  The ABI note shows that is structurally
 * wrong in two independent ways:
 *
 *   1. `CActiveUserProfileManager` ctor (0x3819d50c) calls slot +0x08 on the
 *      object it gets back (0x3819d6b8).  +0x08 is REGISTER-OBSERVER: it must
 *      STORE r1, not answer a question.  An all-zero stub silently drops the
 *      observer.
 *   2. `0x3823a168` is `cmp r0,#0` IMMEDIATELY AFTER a normal
 *      `pthread_mutex_lock(this+0x38)`.  The body 0x3823a144..0x3823a2f4
 *      only uses this+0x00/0x08/0x10/0x18/0x1c/0x38/0x54/0x58, so a fault
 *      whose backtrace frame is 0x3823a168 happened INSIDE
 *      pthread_mutex_lock: the object in the `this` role had no valid
 *      pthread_mutex_t at +0x38.  No return-value tuning can fix that.
 *
 * So the fixture is laid out exactly per the note's §6 Part 2:
 *
 *   +0x00 / +0x04          fixture vptr (two base vptrs)
 *   +0x08                 REGISTER OBSERVER: store r1 in the object, ret 0
 *   +0x0c / +0x10          dtor thunks: return, never free self
 *   +0x18..+0x30           null, so a stray virtual call NPEs loudly
 *   +0x34                  byte word 0 of the observer sub-object: NULL until
 *                          the first registration, then self+0x08 (a pointer
 *                          INTO self -- never dereferenced here)
 *   +0x38                  a REAL pthread_mutex_init'd mutex (24 bytes,
 *                          glibc 2.18, pinned by the build), ends at +0x50
 *   +0x38..+0x4f           OVERLAP by construction: the shipped observer
 *                          consumer 0x38f8b22c writes its THIRD base vptr at
 *                          this+0x38 (0x38f8b2c8 `str r3,[r4,#0x38]`), i.e.
 *                          over the mutex's bytes 12..16.  So there is no
 *                          "correct vptrs AND usable mutex" layout, and the
 *                          old build (which wrote that word itself and then
 *                          asserted lock/unlock == 0) refused with
 *                          mutex_roundtrip=22 = EINVAL, POSIX's "not an
 *                          initialised mutex".  The mutex is the load-bearing
 *                          one (0x3823a168 is a pthread_mutex_lock fault), so
 *                          nothing here writes +0x38/+0x3c/+0x44 any more and
 *                          the write shape +0x34/+0x38 is logged as a
 *                          PREDICTION for the gated run, never asserted.
 *   +0x50..+0x67           zero
 *
 * It is deliberately NOT a store and NOT a service: this file never touches
 * IConfidentialValueStore.
 *
 * !!! LABELLING RULE (binding, from notes/re/confstore-abi-2026-12-07.md) !!!
 * With the SHIPPED Null store, `get rc=-1` and `fd04_rc=0` is STOCK
 * behaviour, and a `get rc=16` / `fd04_rc=1` run is a FABRICATED stand-in
 * (for example the store fixture of `zeron/orch-nav-confstore`) whose
 * evidence lines must say so.  This file supplies no store: it reports the
 * store's answers when it traces them (`NAC_NAV_PERS_STORE`) and never turns
 * one into a pass.
 *
 * WHAT IT OBSERVES (the gate)
 * --------------------------
 *   * Before binding: the shipped manager holder is read; a non-null manager
 *     is logged `MANAGER state=real` and nothing is bound.
 *   * After binding: every value the shipped getter returns is logged as
 *     `real` / `fake` / `null`, so `NAC_NAV_HOLDER MANAGER state=real` is
 *     unambiguous; `MANAGER_DETAIL` classifies the object by its vptr.
 *   * The fixture's slots are counted, and the ones it does not ABI-implement
 *     stay null so an unexpected virtual call NPEs instead of answering 0.
 *   * TRACE (opt-in): the FIRST WORD of the gate site and/or of the key
 *     function is redirected to a private trampoline.  That is a
 *     redirection, NOT a shipped-byte edit: the word is kept in RAM, the page
 *     written is this process's private copy, and the word is restored on
 *     unload (logged `TRACE_BYE ... restored=N`).  The gate tracer logs
 *     `NAC_NAV_PERS_GATE site=0x3823a144 this=.. this_vt=.. reg=.. vt=..`
 *     (note §6 #5), the lock's own rc (or `rc=skip` when the shipped guard
 *     word is 0, i.e. the body would not have locked), and after running the
 *     real FUN_3823a020 through a private copy,
 *     `NAC_NAV_PERS_GATE site=0x3823a178 this=.. rc=.. first=1` (§6 #4).  The
 *     key-function tracer re-enters 0x3824fd04 at +4 and logs its verdict
 *     (`NAC_NAV_PERS_KEY fd04_rc=..`, §6 #3).  Nothing is placed unless the
 *     shipped prologue matches the pinned words, the gate's own lock `bl`
 *     resolves, and the checker copy is clean; anything else refuses and the
 *     run stays observation-only (fail-closed).  The decoder and the two
 *     tracer paths are pinned offline against the firmware's own instruction
 *     stream (tests/nav_gate_trace_harness.c).
 *
 * OPT-IN (host switch travels the tile diag-env file)
 *   NAC_RT_NAV_HOLDER_BIND=1    launcher preloads this .so into NavKitApp
 *   NAC_RT_NAV_HOLDER_TRACE=pers|fd04|both|off   launcher -> trace switches
 *   NAC_NAV_HOLDER_BIND=1       this object's own gate
 *   NAC_NAV_HOLDER_MODE=bind|observe             (default bind)
 *   NAC_NAV_HOLDER_COMMS=NavKitApp               comma list; others skipped
 *   NAC_NAV_HOLDER_LOG=/tmp/nav-holder.log
 *   NAC_NAV_HOLDER_TRACE_PERS=1                  gate-site trace
 *   NAC_NAV_HOLDER_TRACE_FD04=1                  key-function trace
 *
 * MARKERS (stderr + /dev/console + optional log; parsed by the evidence note)
 *   NAC_NAV_HOLDER LOAD comm=.. pid=.. mode=..
 *   NAC_NAV_HOLDER SKIP comm=.. reason=comm_not_listed list=..
 *   NAC_NAV_HOLDER MAP start=.. end=.. off=.. perms=..
 *   NAC_NAV_HOLDER MISS step=map lines=.. bytes=..
 *   NAC_NAV_HOLDER BASE bias=.. image=.. holder=.. getter=.. setter=.. ...
 *   NAC_NAV_HOLDER NULSTORE set=.. set4=.. get=.. get4=.. shipped=1|0
 *   NAC_NAV_HOLDER SHAPE size=.. mutex_off=.. mutex_size=.. in_object=1
 *   NAC_NAV_HOLDER SHAPE_GUESS ext_ctor=0x38f8b22c vptr_off=0x38 mutex=0x38
 *                      clone=0 vptr_word=0x0 zeroes_mutex=1 dtor_thunk=0x0
 *                      probe=rc lexical=0x4c (a PREDICTION about how the
 *                      shipped observer consumer writes, not a measurement)
 *   NAC_NAV_HOLDER FIXTURE obj=.. vptr=.. mutex_off=.. mutex_rc=..
 *                      mutex_roundtrip=.. slot08_store=1
 *   NAC_NAV_HOLDER FIXTURE_SELFTEST reg_stored=.. multi_vptr=.. end=1
 *   NAC_NAV_HOLDER OBSERVER obj=.. registered=0|1 consumer=.. slot08_store=1
 *                      (registered=1 = the shipped consumer called slot +0x08)
 *   NAC_NAV_HOLDER OBSERVER_PROBE obs=.. w0=.. region=.. mapped=..
 *   NAC_NAV_HOLDER OBSERVER_PROBE obs_vptr=.. match_self34=0|1
 *   NAC_NAV_HOLDER MANAGER before=.. state=real|null
 *   NAC_NAV_HOLDER MANAGER state=real            (the goal marker)
 *   NAC_NAV_HOLDER MANAGER_DETAIL mgr=.. vptr=.. class=..
 *   NAC_NAV_HOLDER BIND via=shipped_setter holder=.. fake=.. after=..
 *                      getter=.. ok=1|0
 *   NAC_NAV_HOLDER OBSERVE_ONLY action=none
 *   NAC_NAV_HOLDER WATCH manager=.. state=real|fake|null src=..
 *   NAC_NAV_HOLDER SLOT8 self=.. r1=.. stored=.. n=..
 *   NAC_NAV_HOLDER SLOT base self=.. n=..
 *   NAC_NAV_HOLDER DTOR self=.. kept=1
 *   NAC_NAV_HOLDER TRACE pers=<armed|off|refused> fd04=<...> reason=..
 *   NAC_NAV_HOLDER TRACE_BYE pers_calls=.. fd04_calls=.. restored=N
 *   NAC_NAV_HOLDER TRACE WARN site=gate ret_off=.. action=refused
 *   NAC_NAV_HOLDER FAIL step=.. reason=.. a=.. b=..
 *   NAC_NAV_PERS_GATE site=.. this=.. this_vt=.. reg=.. vt=.. call=..
 *   NAC_NAV_PERS_GATE this_bad=1 reason=not_module_object vptr=.. this=..
 *   NAC_NAV_PERS_GATE site=0x3823a178 this=.. rc=.. first=1
 *   NAC_NAV_PERS_GATE lock rc=.. guard=0|1
 *   NAC_NAV_PERS_STORE get key=.. len=.. rc=..
 *   NAC_NAV_PERS_STORE set key=.. len=.. rc=..
 *   NAC_NAV_PERS_KEY fd04_rc=.. this=.. out=..
 *
 * Build: emulator-rt/guest-src/build_nav_holder_bind.sh (zig; guest glibc 2.18
 * ABI; refuses unwind tables / libstdc++, checks the 24-byte mutex slot and
 * the marker strings).  All symbols are hidden so preloading it cannot
 * interpose on libc or the shipped PLT resolution.
 *
 * SAFETY: vehicle_tested=false, installable=false,
 * installability_verified=false.  Emulator-side, opt-in, documented; no
 * firmware/NAND/eMMC/SWL byte is written.
 */
typedef unsigned int u32;
typedef unsigned long ulong;
typedef unsigned char u8;

extern int open(const char *, int, ...);
extern long read(int, void *, ulong);
extern long write(int, const void *, ulong);
extern int close(int);
extern int getpid(void);
extern int mprotect(void *, ulong, int);
extern char *getenv(const char *);
extern int pthread_create(ulong *, const void *, void *(*)(void *), void *);
extern int pthread_detach(ulong);
extern int usleep(unsigned int);
extern int vsnprintf(char *, ulong, const char *, __builtin_va_list);
extern int pthread_mutex_init(void *, const void *);
extern int pthread_mutex_lock(void *);
extern int pthread_mutex_unlock(void *);

/* No <fcntl.h> in the guest build (freestanding); host harnesses include
 * the real headers, so these are only defined when absent there. */
#ifndef O_RDONLY
#define O_RDONLY 0
#endif
#ifndef O_WRONLY
#define O_WRONLY 1
#endif
#ifndef O_CREAT
#define O_CREAT 0100
#endif
#ifndef O_APPEND
#define O_APPEND 02000
#endif
#define BUF 512

#ifndef PROT_READ
#define PROT_READ 0x1
#endif
#ifndef PROT_WRITE
#define PROT_WRITE 0x2
#endif
#ifndef PROT_EXEC
#define PROT_EXEC 0x4
#endif

#if defined(__arm__)
/* The guest build (arm-linux-gnueabihf).  The hand-written slot entries need
 * it; host harnesses compile the C side with ARM_CALLS == 0. */
#define ARM_CALLS 1
#else
#define ARM_CALLS 0
#endif

/* The guest size of pthread_mutex_t as the layout assumes it.  The build
 * passes -DNAC_NAV_HOLDER_EXPECT_MUTEX=24 and this file refuses to compile if
 * the header disagrees. */
#ifndef NAC_NAV_HOLDER_EXPECT_MUTEX
#define NAC_NAV_HOLDER_EXPECT_MUTEX 24
#endif

/* Shipped-byte facts (libNavKit.NDS.so sha256 ff996fbe...):
 *   image VA 0x37970000, holder 0x3ab47344, holder getter 0x37c7cab4,
 *   holder vtable 0x3a428cd0, get 0x37c74a48, set 0x37c74a50. */
#define NAVKIT_IMAGE_VA 0x37970000UL
#define NAVKIT_HOLDER_VA 0x3ab47344UL
#define NAVKIT_HOLDER_GET_VA 0x37c7cab4UL
#define NAVKIT_HOLDER_VTABLE_VA 0x3a428cd0UL
#define NAVKIT_GET_VA 0x37c74a48UL
#define NAVKIT_SET_VA 0x37c74a50UL

/* Who CONSUMES a registered IActiveUserProfileManagerObserver.
 *
 * 0x38f8b330 is the factory that resolves the holder and passes the manager
 * to NLocations::CLocationStorage's ctor (0x38f8b22c):
 *   38f8b33c bl 0x37c7cab4   ; &holder
 *   38f8b340 ldr r3,[r0]     ; holder->vptr (0x3a428cd0)
 *   38f8b344 ldr r1,[r3]     ; slot 0 = 0x37c74a48
 *   38f8b348 blx r1          ; manager = holder->word0()   <- the fixture
 *   38f8b354 bl 0x38f8b22c   ; CLocationStorage(this, manager)
 * 0x3823b4d4 (also at 0x38f8b338) is only the __cxa_guard-protected accessor
 * of the module's global holder: it is NOT a service and it never inits or
 * clears the profile manager.  The path from the holder to any work on the
 * manager goes through this ctor, so its writes are what the fixture must
 * survive (RE-derived 2026-12-07, nav run4 prep). */
#define NAVKIT_OBS_CONSUMER_VA 0x38f8b22cUL  /* NLocations::CLocationStorage ctor */
#define NAVKIT_OBS_CALLER_VA 0x38f8b330UL    /* the factory that passes `dep`    */

/* notes/re/confstore-abi-2026-12-07.md §2/§3: the gate and the key function. */
#define NAVKIT_GATE_VA 0x3823a144UL       /* body 0x3823a144..0x3823a2f4 */
#define NAVKIT_GATE_END_VA 0x3823a2f4UL
#define NAVKIT_GATE_CALL_VA 0x3823a174UL  /* bl FUN_3823a020            */
#define NAVKIT_GATE_LOCK_VA 0x3823a164UL  /* bl pthread_mutex_lock@plt  */
#define NAVKIT_GATE_CMP_VA 0x3823a168UL   /* cmp r0,#0 (reported fault) */
#define NAVKIT_GATE_CHECK_VA 0x3823a178UL /* cmp r0,#0 (note §6 #4)     */

/* Object offsets, re-derived from the pinned image (§3 of the run note).
 *
 *   NAVKIT_GATE_MUTEX_OFF  0x3823a150 `add r6,r0,#56`: the object the gate
 *                          body locks (0x3823a160) and unlocks (0x3823a214),
 *                          and the one its second lock pair uses
 *                          (0x3823a264..0x3823a29c).
 *   NAVKIT_CTOR_MUTEX_OFF  0x3819d574 `str r1,[r6],#52` with r6 = this+0x38,
 *                          immediately followed by the member constructor
 *                          `add r9,r4,#60` at 0x3819d584: the ctor builds its
 *                          mutex member at +0x38 too.
 *
 * Both are 0x38.  The board carried "measured 0x40 vs ABI +0x38" as a
 * discrepancy; 0x40 was only ever this shim's own FX_MUTEX constant echoed in
 * its SHAPE line, and the run that would have measured live never armed
 * (TRACE pers=refused reason=tas_range). */
#define NAVKIT_GATE_MUTEX_OFF 0x38
#define NAVKIT_CTOR_MUTEX_OFF 0x38
#define GATE_GUARD_OFF 0x18                /* FUN_3823a020's flag base+4 */

#define NAVKIT_FD04_VA 0x3824fd04UL       /* body ..0x3824fe08          */
#define NAVKIT_FD04_END_VA 0x3824fe08UL
#define NAVKIT_FD04_GET_CALL_VA 0x3824fd98UL /* blx store get (+0x14)   */
#define NAVKIT_FD04_CMP_VA 0x3824fd9cUL      /* cmp r0,#16              */
#define NAVKIT_GATE_FUNC_VA 0x3823a020UL     /* FUN_3823a020 (the check) */
#define NAVKIT_GATE_FUNC_END_VA 0x3823a054UL
#define NAVKIT_TAS_CALL_VA 0x3823a03cUL      /* word #7 of the body      */
#define TR_CHECK_WORDS 14                    /* 0x3823a020..0x3823a058   */
/* the checker's copy index: (0x3823a03c - 0x3823a020) / 4 = 7 (the
 * first word is at the function's own address, so array index 7 is
 * 0x3823a03c -- the off-by-one a §2 read tempts is 0x3823a020-base). */
#define TR_TAS_INDEX 7
#define NAVKIT_NULLSET_VA 0x3822740cUL    /* CNull...::set -> 0         */
#define NAVKIT_NULLGET_VA 0x38227414UL    /* CNull...::get -> -1        */

/* Shipped instruction words used as a base check before any call. */
#define ARM_LDR_R0_R0_4 0xe5900004u /* get: ldr r0,[r0,#4]        */
#define ARM_STR_R1_R0_4 0xe5801004u /* set: str r1,[r0,#4]        */
#define ARM_BX_LR 0xe12fff1eu
#define ARM_PUSH_R3_R4_R5_LR 0xe92d4038u /* holder getter prologue */
#define ARM_SET_WORD 0xe3a00000u         /* mov r0,#0              */
#define ARM_GET_WORD 0xe3e00000u         /* mvn r0,#0              */
#define ARM_BL_OP 0x0b000000u            /* bl: cond 1110, link 1   */
#define ARM_NOP 0xe320f000u
#define ARM_LDRPC_IP 0xe59fc000u         /* ldr ip,[pc,#0]         */
#define ARM_BX_IP 0xe12fff1cu            /* bx  ip                 */
/* FN_3823a020's own words (the gate check).  These are what make the tracer's
 * own answer meaningful, so they are pinned and checked before the trace is
 * placed: `rc != 0` means "acquired the flag and the object reported",
 * `rc == 0` means either "flag already set" or "poll timed out". */
#define ARM_LDRBNE_R0_SP 0x15dd0000u     /* ldrbne r0,[sp]         0x3823a044 */
#define ARM_EORNE_R0_1 0x12200001u       /* eorne  r0,r0,#1        0x3823a048 */
#define ARM_ADD_SP_SP_12 0xe28dd00cu     /* add  sp,sp,#12         0x3823a04c */
#define ARM_LDR_PC_SP_POST 0xe49df004u   /* ldr  pc,[sp],#4        0x3823a050 */
#define ARM_CMP_R0_0 0xe3500000u         /* cmp  r0,#0             0x3823a178 */
#define ARM_ADD_R6_R0_38 0xe2806038u     /* add  r6,r0,#56         0x3823a150 */
/* The shipped observer consumer 0x38f8b22c's writes (read-only image words;
 * builder pins them, tests re-read them from the pinned library): */
#define ARM_STR_R3_R4_4 0xe5843004u      /* str r3,[r4,#4]         0x38f8b274 */
#define ARM_STR_R3_R4_14 0xe5843014u     /* str r3,[r4,#0x14]      0x38f8b280 */
#define ARM_STR_R5_R4_40 0xe5845040u     /* str r5,[r4,#0x40]      0x38f8b2a8 */
#define ARM_STR_R3_R4_38 0xe5843038u     /* str r3,[r4,#0x38]      0x38f8b2c8 */
#define ARM_LDR_LR_R5 0xe595e000u        /* ldr lr,[r5]            0x38f8b2cc */
#define ARM_B_IMM(off) (0xea000000u | ((u32)((long)(off) >> 2) & 0x00ffffffu))

#define ARM_BL_IMM(off) (0xeb000000u | ((u32)((long)(off) >> 2) & 0x00ffffffu))
#define ELF_MAGIC 0x464c457fu

/* Fixture object layout (bytes).
 *
 * THE ONE THING TO KNOW: the shipped observer consumer writes its third base
 * vptr at this+0x38 (0x38f8b2c8 `str r3,[r4,#0x38]`), which is exactly where
 * the gate locks (0x3823a150 `add r6,r0,#56`).  The object therefore cannot
 * have BOTH a correct +0x38 vptr word and a usable mutex at +0x38 -- see the
 * 0x38f8b22c walk in SHAPE_GUESS.  nav run3's fixture wrote that word and
 * then tested lock/unlock, got 22 (EINVAL), and refused to bind at all, so
 * the holder stayed null.  nav run4 keeps the mutex (the 0x3823a168 fault is
 * a lock fault; the vptr-word reading is the observation the run is for) and
 * asserts NOTHING about a +0x38 write it does itself. */
#define FX_VPTR    0x00
#define FX_VPTR2   0x04
#define FX_REG     0x08            /* register-observer: store r1 here   */
#define FX_REG_OBS 0x0c            /* copy written only when +0x0c is not a
                                    * slot word (guest: slot_dtor) so the
                                    * log can still show r1              */
#define FX_V34W    0x34            /* byte vptr word (self+0x08 once the
                                    * shipped consumer runs 0x38f8b280
                                    * `str r3,[r4,#0x14]`) -- NULL until
                                    * slot_registration has been called   */
#define FX_MUTEX   0x38            /* real pthread_mutex_t (24 bytes): the
                                    * MEASURED offset -- the ctor builds its
                                    * member at +0x38 (0x3819d574
                                    * `str r1,[r6],#0x34` with r6 = this+0x38,
                                    * then 0x3819d584 `add sb,r4,#0x3c`) and
                                    * the gate body locks/unlocks this+0x38
                                    * (0x3823a150 `add r6,r0,#56`, unlock
                                    * 0x3823a214, second pair 0x3823a264..
                                    * 0x3823a29c).  nav-holder-run2 logged
                                    * mutex_off=0x40 because THIS constant said
                                    * 0x40; it was never an observed object
                                    * offset.  See note §3 / §11.        */
#define FX_MUTEX_END 0x50          /* +0x38 + 24 bytes */
/* written by the shipped consumer, never by this fixture (logged only) */
#define FX_CONS_V34 0x14           /* `str r3,[r4,#0x14]` @0x38f8b280     */
#define FX_CONS_V40 0x40           /* dependency word @0x38f8b2a8         */
#define FX_CONS_V38 0x38           /* `str r3,[r4,#0x38]` @0x38f8b2c8     */
#define FX_CONS_V00 0x00           /* `str ip,[r4]`       @0x38f8b2c0     */
#define FX_CONS_V44B 0x44          /* (consumer only: strb #0 @0x38f8b2a0) */

#define FX_SIZE    0x68
#define FX_REGION  0x70            /* read-only copy used for classing   */

#define SLOT_BASE   0x00            /* +0x00/+0x04/+0x34/+0x3c/+0x44     */
#define SLOT_REG    0x08            /* register-observer                  */
#define SLOT_DTOR1  0x0c            /* dtor thunk (bx lr)                 */
#define SLOT_DTOR2  0x10            /* dtor thunk (bx lr)                 */

typedef char fx_mutex_size_check[(NAC_NAV_HOLDER_EXPECT_MUTEX == 24) ? 1 : -1];

#define MAXMAPS 160
struct mapent {
    ulong start, end, off;
    char perms[5];
    int nav;
};

static struct mapent g_maps[MAXMAPS];
static int g_nmaps;
static ulong g_map_bytes;

#ifdef NAC_NAV_HOLDER_TEST
/* Host-test hooks (tests/nav_holder_maps_harness.c,
 * tests/nav_gate_trace_harness.c): read a fixture maps file and a fixture
 * code image instead of the live process, so both are pinned offline. */
static const char *g_maps_path = "/proc/self/maps";
static const char *g_code_path;
/* an alternative image source for the harnesses that map the image themselves:
 * image_read() then indexes this copy, so every branch target it re-enters is
 * read from the SAME bytes the harness prints (0 = use g_code_path / live). */
static const u8 *g_code_map;
static ulong g_code_len;
#define MAPS_PATH g_maps_path
#else
#define MAPS_PATH "/proc/self/maps"
#endif

static ulong g_bias, g_holder, g_get, g_set, g_fake, g_last_manager;
static int g_have_base, g_done, g_bound, g_mode_bind = 1, g_words;
static int g_log = -1;
static ulong g_fail_sig;
static int g_reg_logs, g_base_logs, g_dtor_calls;
/* nav run4: registration + observer read-out (see build_fixture / slot_).
 * `unused` only for the host harness builds, which compile the ARM slot
 * entries out (ARM_CALLS == 0). */
static int g_obs_registered __attribute__((unused));
static int g_obs_probe_done __attribute__((unused));
static int g_slotreg_calls __attribute__((unused));
static int g_mutex_roundtrip __attribute__((unused));
static ulong g_obs_owner __attribute__((unused));
static ulong g_obs_frozen_v34 __attribute__((unused));

/* The pinned first two words of each traced site (notes §2): a different
 * guest build refuses the trace instead of patching an unknown prologue. */
static const u32 GATE_HEAD[2] = {0xe92d41f0u, 0xe1a04000u}; /* push; mov r4,r0 */
static const u32 FD04_HEAD[2] = {0xe92d41f0u, 0xe1a05000u}; /* push; mov r5,r0 */
static int g_trace_pers, g_trace_fd04;

/* The stand-in object and its vtable (defined with the fixture below; the
 * pointer is declared here so the classing helpers can name it). */
static u8 g_fixture[FX_SIZE] __attribute__((aligned(16)));
static void *g_fixture_vt[24] __attribute__((aligned(16)));
/* the observer object lives at the fixture's +0x34: its word 0 is the
 * registration entry, every other word stays NULL (loud) */
static void *g_observer_vt[8] __attribute__((aligned(16)));
static u8 g_fixture_copy[FX_REGION] __attribute__((aligned(4)));
/* the self-test's observer stand-in: a static, zeroed buffer, never written */
static u32 g_self_observer[8];

static const char *region_name(ulong addr);
static const char *mutex_err_name(int rc);

static int streq(const char *a, const char *b)
{
    if (!a || !b) return 0;
    while (*a && *a == *b) { a++; b++; }
    return *a == *b;
}

static int env_on(const char *name)
{
    const char *v = getenv(name);
    return v && v[0] == '1';
}

static void memzero(void *p, ulong n)
{
    unsigned char *b = (unsigned char *)p;
    ulong i;
    for (i = 0; i < n; i++) b[i] = 0;
}

static void emit(const char *buf, int n)
{
    int con;
    if (n <= 0) return;
    if (g_log >= 0) {
        long w = write(g_log, buf, (ulong)n);
        (void)w;
    }
    {
        long w = write(2, buf, (ulong)n);
        (void)w;
    }
    con = open("/dev/console", O_WRONLY, 0);
    if (con >= 0) {
        long w = write(con, buf, (ulong)n);
        (void)w;
        close(con);
    }
}

static void emitf(const char *fmt, ...)
{
    char buf[BUF];
    __builtin_va_list ap;
    int n;
    __builtin_va_start(ap, fmt);
    n = vsnprintf(buf, sizeof buf, fmt, ap);
    __builtin_va_end(ap);
    emit(buf, n);
}

/* Log a failure stage only when the (stage, a, b) tuple changes: a poll that
 * keeps failing must not flood the serial line. */
static void fail(const char *step, const char *reason, ulong a, ulong b)
{
    ulong sig = a ^ (b + 0x9e3779b9UL);
    const char *p = step;
    while (*p) sig = (sig << 5) - sig + (unsigned char)*p++;
    if (sig == g_fail_sig) return;
    g_fail_sig = sig;
    emitf("NAC_NAV_HOLDER FAIL step=%s reason=%s a=0x%lx b=0x%lx\n",
          step, reason, a, b);
}

static ulong parse_hex(const char **pp)
{
    ulong v = 0;
    const char *s = *pp;
    for (;;) {
        char c = *s;
        unsigned d;
        if (c >= '0' && c <= '9') d = (unsigned)(c - '0');
        else if (c >= 'a' && c <= 'f') d = (unsigned)(c - 'a' + 10);
        else if (c >= 'A' && c <= 'F') d = (unsigned)(c - 'A' + 10);
        else break;
        v = (v << 4) | d;
        s++;
    }
    *pp = s;
    return v;
}

static int line_has(const char *p, const char *end, const char *needle)
{
    const char *a;
    for (a = p; a < end; a++) {
        const char *x = a, *y = needle;
        while (x < end && *y && *x == *y) { x++; y++; }
        if (!*y) return 1;
    }
    return 0;
}

static int load_maps(void)
{
    static char buf[131072];
    ulong total = 0;
    int fd;
    char *p;
    g_nmaps = 0;
    fd = open(MAPS_PATH, O_RDONLY, 0);
    if (fd < 0) return -1;
    /* /proc/self/maps is a seq_file: Linux 3.10 returns at most one 4 KiB
     * page per read() (2026-12-06 run 1: a single read saw 58 lines and the
     * libNavKit mapping was beyond it). Read to EOF. */
    for (;;) {
        long n;
        if (total >= sizeof buf - 1) break;
        n = read(fd, buf + total, (ulong)(sizeof buf - 1 - total));
        if (n < 0) { close(fd); return -1; }
        if (n == 0) break;
        total += (ulong)n;
    }
    close(fd);
    if (total == 0) return -1;
    buf[total] = 0;
    g_map_bytes = total;
    p = buf;
    while (p && *p && g_nmaps < MAXMAPS) {
        char *nl = p;
        struct mapent *e;
        const char *q;
        while (*nl && *nl != '\n') nl++;
        e = &g_maps[g_nmaps];
        memzero(e, sizeof *e);
        q = p;
        e->start = parse_hex(&q);
        if (*q != '-') goto next;
        q++;
        e->end = parse_hex(&q);
        if (*q != ' ' || q + 5 > nl) goto next;
        q++;
        e->perms[0] = q[0];
        e->perms[1] = q[1];
        e->perms[2] = q[2];
        e->perms[3] = q[3];
        e->perms[4] = 0;
        q += 4;
        if (*q == ' ') q++;
        e->off = parse_hex(&q);
        e->nav = line_has(p, nl, "libNavKit.NDS.so");
        g_nmaps++;
next:
        p = (*nl == '\n') ? nl + 1 : 0;
    }
    return 0;
}

static int in_map(ulong addr, ulong len, int need_x, int need_w)
{
    int i;
    if (addr + len < addr) return 0;
    for (i = 0; i < g_nmaps; i++) {
        const struct mapent *e = &g_maps[i];
        if (addr < e->start || addr + len > e->end) continue;
        if (e->perms[0] != 'r') continue;
        if (need_x && e->perms[2] != 'x') continue;
        if (need_w && e->perms[1] != 'w') continue;
        return 1;
    }
    return 0;
}

static const struct mapent *map_of(ulong addr)
{
    int i;
    for (i = 0; i < g_nmaps; i++) {
        const struct mapent *e = &g_maps[i];
        if (addr >= e->start && addr < e->end) return e;
    }
    return 0;
}

/* Note §6 #5 asks whether `this` is a shipped object or a fixture/heap block
 * ("this` must be a shipped object: its vptr must match a libNavKit data
 * address").  "shipped" = inside a libNavKit.NDS.so mapping; heap/stack are
 * the conventional NPC ranges. */
static const char *region_name(ulong addr)
{
    const struct mapent *e = map_of(addr);
    if (!e) return "unmapped";
    if (e->nav) return "shipped";
    if (addr >= 0x70000000UL && addr < 0x7f000000UL) return "heap";
    if (addr >= 0xbe000000UL && addr < 0xc0000000UL) return "stack";
    return "other";
}

static const char *vptr_class(ulong obj)
{
    ulong vt;
    if (!obj || !in_map(obj, 4, 0, 0)) return "null";
    vt = *(volatile u32 *)obj;
    if (vt == (u32)(ulong)g_fixture_vt) return "fixture";
    if (in_map(vt, 4, 0, 0)) {
        const struct mapent *e = map_of(vt);
        if (e && e->nav) return "shipped";
        return "heap";
    }
    return "null";
}

static int u32_ok(ulong addr, u32 value)
{
    return in_map(addr, 4, 0, 0) && *(volatile u32 *)addr == value;
}

static u32 rd(ulong addr)
{
    if (!in_map(addr, 4, 0, 0)) return 0xffffffffu;
    return *(volatile u32 *)addr;
}

static int navkit_bias(ulong *out)
{
    int i, have = 0;
    ulong bias = 0;
    static int logged;
    for (i = 0; i < g_nmaps; i++) {
        const struct mapent *e = &g_maps[i];
        ulong link, cand;
        if (!e->nav) continue;
        if (!logged) {
            emitf("NAC_NAV_HOLDER MAP start=0x%lx end=0x%lx off=0x%lx "
                  "perms=%s\n", e->start, e->end, e->off, e->perms);
        }
        /* Only the file-offset-0 mapping of PT_LOAD #0 gives the image base:
         * its p_vaddr is 0x37970000. The RW segment's p_vaddr - p_offset is
         * 0x37978000, so a "one constant for every mapping" rule reports a
         * false 0x8000 disagreement (run 2, 2026-12-06). */
        if (e->off != 0) continue;
        link = NAVKIT_IMAGE_VA;
        if (e->start < link) continue;
        cand = e->start - link;
        if (!have) {
            bias = cand;
            have = 1;
        } else if (bias != cand) {
            fail("bias", "two_offset0_bases", bias, cand);
            return 0;
        }
    }
    logged = 1;
    if (!have) return 0;
    *out = bias;
    return 1;
}
/* ====================================================================== */
/* The labelled IActiveUserProfileManager stand-in (note §6 Part 2).      */
/* An object SHAPE plus a log -- not a service, not a store.              */
/*                                                                        */
/* Entries that must see their own arguments are hand-written assembly:   */
/* a C stub whose parameters are never read loses them at -Os, so each    */
/* reads r0/r1 from the real registers itself.                            */
/* ====================================================================== */

/* +0x08: REGISTER OBSERVER.  A setter, not a query (note §2.2/§5):
 * 0x3819d6b8 calls it with r1 = the observer and never tests r0.
 *
 * One consumer hands the fixture a REAL observer object: 0x38f8b22c stores
 * the dependency at this+0x40 and passes this+0x34 to it (0x38f8b2b0/b2d4),
 * so slot +0x08 sees r0 = self+0x34 and r1 = the observer.  The store must
 * therefore also land at the TOP of the object -- that is the word the vptr
 * read-out needs (it points at self+0x08, i.e. the dtor thunk).  It points
 * INTO self, so it is never dereferenced here. */
static void slot_register(void)
{
#if ARM_CALLS
    ulong self, obs, top, frozen;
    __asm__ volatile("mov %0, r0\n\tmov %1, r1" : "=r"(self), "=r"(obs));
    /* the asm frame consumed (=r) registers: 32 bytes, past a 0x68 object */
    top = self & ~0x7fUL;
    /* r0 may be a base sub-object of the fixture, but never of anything
     * outside its own block: refuse the write when r0 is clearly not a
     * fixture block we can write, instead of faulting inside the shipped
     * call.  (run3's self-test passed the object ITSELF as r0, so the store
     * landed at object+0x08 -- a nested pointer, not the observer.) */
    if (!top) {
        emitf("NAC_NAV_HOLDER SLOT8 self=0x0 r1=0x%lx stored=0x0 "
              "n=%d refused=null_self\n", obs, ++g_reg_logs);
        __asm__ volatile("mov r0, #0\n\tbx lr");
    }
    {
        ulong c0;
        int wr;
        if (!in_map(top, FX_SIZE, 0, 0)) {
            emitf("NAC_NAV_HOLDER SLOT8 self=0x%lx r1=0x%lx stored=0x0 n=%d "
                  "refused=not_our_block w0=0 writable=0 mapped=0\n", self, obs,
                  ++g_reg_logs);
            __asm__ volatile("mov r0, #0\n\tbx lr");
        }
        c0 = *(volatile u32 *)top;
        wr = in_map(top, FX_SIZE, 0, 1);
        if (!wr || c0 != (u32)(ulong)g_fixture_vt) {
            emitf("NAC_NAV_HOLDER SLOT8 self=0x%lx r1=0x%lx stored=0x0 n=%d "
                  "refused=not_our_block w0=0x%lx writable=%d\n", self, obs,
                  ++g_reg_logs, c0, wr);
            __asm__ volatile("mov r0, #0\n\tbx lr");
        }
    }
    /* r0 may be a base sub-object (self+0x34/+0x38): the store belongs to
     * the object that owns +0x08, i.e. the top of THIS block. */
    g_obs_registered = 1;
    if (!g_obs_owner) g_obs_owner = self;
    *(volatile u32 *)(top + FX_REG) = (u32)obs;
    /* read the registered observer's offset-0 word once: the shipped
     * consumer reads it at 0x38f8b2cc (`ldr lr,[r5]`), so the console
     * should say whether that address is even mapped. */
    if (!g_obs_probe_done) {
        g_obs_probe_done = 1;
        if (!obs) {
            emitf("NAC_NAV_HOLDER OBSERVER_PROBE obs=0x0 mapped=0 "
                  "note=null_observer\n");
        } else if (!in_map(obs, 4, 0, 0)) {
            emitf("NAC_NAV_HOLDER OBSERVER_PROBE obs=0x%lx mapped=0 "
                  "region=%s\n", obs, region_name(obs));
        } else {
            frozen = (ulong)*(volatile u32 *)obs;
            emitf("NAC_NAV_HOLDER OBSERVER_PROBE obs=0x%lx w0=0x%lx region=%s "
                  "mapped=1\n", obs, frozen, region_name(obs));
            if (g_obs_frozen_v34) {
                if (frozen == g_obs_frozen_v34)
                    emitf("NAC_NAV_HOLDER OBSERVER_PROBE obs_vptr=0x%lx "
                          "match_self34=1\n", frozen);
                else
                    emitf("NAC_NAV_HOLDER OBSERVER_PROBE obs_vptr=0x%lx "
                          "match_self34=0 self34=0x%lx\n", frozen,
                          g_obs_frozen_v34);
            }
        }
    }
    g_reg_logs++;
    emitf("NAC_NAV_HOLDER SLOT8 self=0x%lx r1=0x%lx stored=0x%lx n=%d\n",
          self, obs, (ulong)*(volatile u32 *)(top + FX_REG), g_reg_logs);
    __asm__ volatile("mov r0, #0\n\tbx lr");
#endif
}

/* +0x00 of the (stored) observer: what 0x38f8b22c's `ldr lr,[r5]` would
 * read, and whether it is the top-plus-0x34 word the write shape predicts. */
static void slot_registration(void)
{
#if ARM_CALLS
    ulong self;
    __asm__ volatile("mov %0, r0" : "=r"(self));
    g_slotreg_calls++;
    emitf("NAC_NAV_HOLDER OBSERVER obj=0x%lx slot=d0 self34=0x%lx n=%d\n",
          self, self ? *(volatile u32 *)(self + FX_V34W) : 0UL,
          g_slotreg_calls);
    /* answer with /this/ so the caller's r1 (= self+0x08) survives a
     * `this = this->slot()+0x34` computation; the shipped consumer does not
     * branch here, so this is log-only */
    __asm__ volatile("bx lr");
#endif
}

/* +0x00 / +0x04 / +0x34 / +0x3c / +0x44 when present: base vptr words all
 * point at this one vtable, so this entry serves each base.  It answers 0 (a
 * null manager handle) and says so. */
static void slot_base(void)
{
#if ARM_CALLS
    ulong self;
    __asm__ volatile("mov %0, r0" : "=r"(self));
    g_base_logs++;
    emitf("NAC_NAV_HOLDER SLOT base self=0x%lx n=%d\n", self, g_base_logs);
    __asm__ volatile("mov r0, #0\n\tbx lr");
#endif
}

/* +0x0c / +0x10: destructor thunks.  Return r0 unchanged and NEVER free the
 * object, so a later `delete` cannot corrupt the heap (note §6). */
static void slot_dtor(void)
{
#if ARM_CALLS
    ulong self;
    __asm__ volatile("mov %0, r0" : "=r"(self));
    *(volatile u32 *)(self + FX_REG_OBS) = *(volatile u32 *)(self + FX_REG);
    g_dtor_calls++;
    emitf("NAC_NAV_HOLDER DTOR self=0x%lx kept=1\n", self);
    __asm__ volatile("bx lr");
#endif
}

static void *fixture_vtable(void)
{
    memzero(g_fixture_vt, sizeof g_fixture_vt);
    /* Every word starts NULL: a stray virtual call through a slot this
     * fixture does not implement NPEs loudly instead of quietly answering 0
     * -- the defect that made the old all-zero stub look serviceable. */
    g_fixture_vt[SLOT_BASE / 4] = (void *)(ulong)slot_base;
    g_fixture_vt[SLOT_REG / 4] = (void *)(ulong)slot_register;
    g_fixture_vt[SLOT_DTOR1 / 4] = (void *)(ulong)slot_dtor;
    g_fixture_vt[SLOT_DTOR2 / 4] = (void *)(ulong)slot_dtor;
    return g_fixture_vt;
}

/* The vtable the fixture's observer object (+0x38) gets: word 0 is the
 * registration entry, every other word stays NULL (loud). */
static void *observer_vtable(void)
{
    g_observer_vt[0] = (void *)(ulong)slot_registration;
    return g_observer_vt;
}

static int build_fixture(void)
{
    u8 *o = g_fixture;
    int rc, rt = 0;

    memzero(o, sizeof g_fixture);
    (void)fixture_vtable();
    /* A REAL mutex at FX_MUTEX = the MEASURED +0x38 -- the 0x3823a168 fault
     * is pthread_mutex_lock on a bad mutex address, so the mutex (not a
     * return value) is the load-bearing word.  NOTHING is written at
     * +0x38..+0x4f after the init: run3 wrote the +0x3c/+0x44 words over the
     * initialised mutex and the round trip came back 22 (EINVAL).  The four
     * words the shipped consumer (0x38f8b22c) writes -- +0x00, +0x14,
     * +0x38, +0x40 -- are reported as a SHAPE_GUESS prediction instead. */
    rc = pthread_mutex_init(o + FX_MUTEX, 0);
    *(volatile u32 *)(o + FX_VPTR) = (u32)(ulong)g_fixture_vt;
    *(volatile u32 *)(o + FX_VPTR2) = (u32)(ulong)g_fixture_vt;
    /* +0x34 is the observer object's first byte (consumer writes it at
     * 0x38f8b280 once registration runs).  NULL until then, and nulling it
     * BEFORE any lazy mutation keeps it loud on a stray call. */
    *(volatile u32 *)(o + FX_V34W) = 0;

    emitf("NAC_NAV_HOLDER SHAPE size=0x%x mutex_off=0x%x mutex_size=0x%x "
          "ctor_mutex_off=0x38 abi_mutex_off=0x38 in_object=1\n",
          (unsigned)sizeof g_fixture, (unsigned)FX_MUTEX,
          (unsigned)NAC_NAV_HOLDER_EXPECT_MUTEX);
    {
        /* What the shipped consumer will do to this object -- read from the
         * pinned image, printed as a PREDICTION (never asserted). */
        const u32 v0 = ARM_STR_R3_R4_14;     /* 0x38f8b280: the +0x34 word */
        const u32 v38 = ARM_STR_R3_R4_38;    /* 0x38f8b2c8: over the mutex  */
        emitf("NAC_NAV_HOLDER SHAPE_GUESS ext_ctor=0x%lx vptr_off=0x%x "
              "mutex=0x%x clone=0 vptr_word=0x%08x zeroes_mutex=1 "
              "dtor_thunk=0x%08x probe=0x%08x lexical=0x%x\n",
              NAVKIT_OBS_CONSUMER_VA, (unsigned)FX_MUTEX, (unsigned)FX_MUTEX,
              v38, v0, v38, (unsigned)FX_MUTEX);
    }
    if (rc != 0) {
        emitf("NAC_NAV_HOLDER FIXTURE obj=0x%lx vptr=0x%lx mutex_off=0x%x "
              "mutex_rc=%d errno_name=%s mutex_roundtrip=-1 slot08_store=1\n",
              (ulong)o, (ulong)g_fixture_vt, (unsigned)FX_MUTEX, rc,
              mutex_err_name(rc));
        fail("fixture", "mutex_init_failed", (ulong)rc, (ulong)o);
        return 0;
    }
    /* Self-check the mutex is usable before it is ever described as such:
     * a lock/unlock round trip on this very object, AFTER every write this
     * fixture makes (that ordering is what run3 got wrong). */
    g_obs_frozen_v34 = *(volatile u32 *)(o + FX_V34W);
    rt = pthread_mutex_lock(o + FX_MUTEX);
    if (rt == 0) rt = pthread_mutex_unlock(o + FX_MUTEX);
    g_mutex_roundtrip = rt;
    emitf("NAC_NAV_HOLDER FIXTURE obj=0x%lx vptr=0x%lx mutex_off=0x%x "
          "mutex_rc=%d mutex_roundtrip=%d errno_name=%s slot08_store=1\n",
          (ulong)o, (ulong)g_fixture_vt, (unsigned)FX_MUTEX, rc, rt,
          mutex_err_name(rt));
    if (rt != 0) {
        fail("fixture", "mutex_not_usable", (ulong)rt, (ulong)o);
        return 0;
    }
    {
        ulong i;
        for (i = 0; i < FX_REGION && i < sizeof g_fixture; i++)
            g_fixture_copy[i] = o[i];
    }
    return 1;
}

#if ARM_CALLS
/* The trampoline is assembly (it must enter with the site's own registers);
 * see the `.text` block at the end of this file. */
extern void nac_holder_trace_enter(void);
#else
#define nac_holder_trace_enter ((void (*)(void))0)
#endif
/* ====================================================================== */

#define TR_GATE 0
#define TR_FD04 1
#define TR_NS 2

#define TR_ESTABLISHED 0
#define TR_REFUSED 1
#define TR_OFF 2

static struct trace_rec {
    int armed;
    ulong va;
    u32 orig0;
} g_tr[TR_NS];

/* The two live site addresses the assembly trampoline dispatches on.
 * NOT static: nac_nav_holder_trace.S references them through .word
 * g_tr_gate_va(GOT), which needs a link-time definition in this module.
 * -fvisibility=hidden keeps them out of .dynsym (no libc interposition);
 * the build script's nm -D check still passes.  (2026-12-07 lead fix:
 * static made the GOT slot undefined at load -> NavKitApp died with
 * "symbol lookup error: libNacNavHolderBind.so: undefined symbol:
 * g_tr_gate_va" and the bind never engaged, nav-holder-run1 no-claim.) */
ulong g_tr_gate_va, g_tr_fd04_va;

static int g_tr_state = TR_OFF;
static const char *g_tr_reason = "switch_off";
/* checker copy: FUN_3823a020 .. 0x3823a058 (14 words) */
static u32 g_check_copy[16] __attribute__((aligned(64)));
/* the gate's own lock target (0x3823a164's `bl`) */
static ulong g_gate_lock_va;

static int g_gate_calls, g_fd04_calls;
static int g_check_seen, g_check_rc;

static ulong bl_target_of(u32 word, ulong at)
{
    signed int imm;
    if ((word & 0x0f000000u) != 0x0b000000u) return 0;
    imm = (signed int)(word << 8) >> 6;
    return at + 8 + (ulong)(long)imm;
}

static int page_rwx(ulong addr, ulong len)
{
    ulong lo = addr & ~0xfffUL;
    ulong hi = (addr + len + 0xfffUL) & ~0xfffUL;
    return mprotect((void *)lo, hi - lo, PROT_READ | PROT_WRITE | PROT_EXEC);
}

/* Read n words of a site: host tests from the fixture image, guest from the
 * live text.  0 on success. */
static int image_read(ulong va, u32 *out, int n)
{
    int i;
#ifdef NAC_NAV_HOLDER_TEST
    if (g_code_map) {
        ulong off;
        if (va < NAVKIT_IMAGE_VA) return -1;
        off = va - NAVKIT_IMAGE_VA;
        if (off + (ulong)n * 4 > g_code_len) return -1;
        for (i = 0; i < n; i++) {
            const u8 *b = g_code_map + off + (ulong)i * 4;
            out[i] = (u32)b[0] | ((u32)b[1] << 8) | ((u32)b[2] << 16) |
                     ((u32)b[3] << 24);
        }
        return 0;
    }
    if (g_code_path) {
        int fd = open(g_code_path, O_RDONLY, 0);
        if (fd < 0) return -1;
        for (i = 0; i < n; i++) {
            u8 b[4];
            if (read(fd, b, 4) != 4) { close(fd); return -1; }
            out[i] = (u32)b[0] | ((u32)b[1] << 8) | ((u32)b[2] << 16) |
                     ((u32)b[3] << 24);
        }
        close(fd);
        return 0;
    }
#endif
    if (!in_map(va, (ulong)n * 4, 1, 0)) return -1;
    for (i = 0; i < n; i++) out[i] = ((const u32 *)va)[i];
    return 0;
}

/* b/bl from `at` to `target`, or 0 when the displacement does not fit. */
static u32 branch_word(int link, ulong at, ulong target)
{
    long long rel = (long long)target - (long long)(at + 8);
    /* ARM A32 b/bl: signed 24-bit word offset, i.e. +/-2^25 bytes. */
    if (rel >= 0x02000000LL || rel < -0x02000000LL) return 0;
    return (link ? 0xeb000000u : 0xea000000u) |
           ((u32)(rel >> 2) & 0x00ffffffu);
}

/* Pin the words that make FUN_3823a020's answer mean what the tracer reports:
 * `ldrbne r0,[sp]` / `eorne r0,r0,#1` (the answer is `old_flag ^ 1` when the
 * test-and-set acquired the flag), the body's single return, the compare the
 * tracer reports on at 0x3823a178, and the gate's own lock object at this+0x38.
 *
 * WHY THE SPAN OF THE OLD COPY IS STILL CHECKED.  The copy is tried first
 * because it runs the real check with the real lock held.  On the guest it
 * cannot be placed: the copy lives in this preload, the loader maps preloads
 * far outside the +/-32 MB an A32 `bl` reaches, so `build_check_copy` refuses
 * with `tas_range` (nav-holder-run2, and the measured 0x76ee5000 base makes the
 * span ~973 MiB).  This check runs BEFORE that attempt so a refused run still
 * says whether the words were the ones the tracer assumes.  0 on success. */
static const char *check_body(ulong bias)
{
    u32 w[3];

    if (image_read(bias + NAVKIT_GATE_FUNC_VA + 0x24, w, 3) != 0)
        return "check_unmapped";
    if (w[0] != ARM_LDRBNE_R0_SP || w[1] != ARM_EORNE_R0_1)
        return "check_answer_shape";
    if (image_read(bias + NAVKIT_GATE_FUNC_VA + 0x2c, w, 2) != 0)
        return "check_unmapped";
    if (w[0] != ARM_ADD_SP_SP_12 || w[1] != ARM_LDR_PC_SP_POST)
        return "check_return_shape";
    if (image_read(bias + NAVKIT_GATE_CHECK_VA, w, 1) != 0 ||
        w[0] != ARM_CMP_R0_0)
        return "check_cmp_mismatch";
    if (image_read(bias + NAVKIT_GATE_VA + 0x0c, w, 1) != 0 ||
        w[0] != ARM_ADD_R6_R0_38)
        return "gate_mutex_off_mismatch";
    return 0;
}

/* Copy FUN_3823a020 into the checker slab, keeping its single `bl
 * FUN_38239638` pointed at the real test-and-set.  0 on success.
 *
 * This is the path nav-holder-run2 refused (`tas_range`): the copy sits in this
 * preload, tens of MB outside the +/-32 MB an A32 `bl` reaches, so the one
 * retargeted branch cannot be encoded.  It is kept, not deleted: if the host
 * ever maps a preload inside the library's reach the copy runs the check with
 * the real lock held, which is strictly better than a re-entry. */
static const char *build_check_copy(ulong bias)
{
    ulong src = bias + NAVKIT_GATE_FUNC_VA;
    int i;

    if (!in_map(src, TR_CHECK_WORDS * 4, 1, 0)) return "check_unmapped";
    memzero(g_check_copy, sizeof g_check_copy);
    for (i = 0; i < TR_CHECK_WORDS; i++) {
        u32 w = ((const u32 *)src)[i];
        ulong at = src + (ulong)i * 4;
        if (i == TR_TAS_INDEX) {
            ulong t = bl_target_of(w, at);
            u32 nw;
            if (at != bias + NAVKIT_TAS_CALL_VA) return "tas_index_mismatch";
            if (!t || !in_map(t, 4, 1, 0)) return "tas_unresolved";
            nw = branch_word(1, (ulong)&g_check_copy[i], t);
            if (!nw) return "tas_range";
            g_check_copy[i] = nw;
            continue;
        }
        if ((w & 0x0f000000u) == 0x0b000000u) return "check_extra_bl";
        g_check_copy[i] = w;
    }
    if (page_rwx((ulong)g_check_copy, TR_CHECK_WORDS * 4) != 0)
        return "check_not_writable";
    return 0;
}

/* Why the shipped observer consumer is the site that matters for run4.
 * 0x38f8b22c is NLocations::CLocationStorage's constructor; it receives the
 * bound IActiveUserProfileManagerObserver as `dep` and does, in order:
 *   38f8b274 str r3,[r4,#0x04]  (zeroes member #1)
 *   38f8b27c..28c str r3,[r4,#0x10..0x24]
 *   38f8b280 str r3,[r4,#0x14]  <- writes the word at this+0x34+0 (its
 *                                  THIRD base vptr; `this+0x34` is the
 *                                  IActiveUserProfileManagerObserver sub-
 *                                  object it passes to the manager below)
 *   38f8b2a8 str r5,[r4,#0x40]  (stores the dependency)
 *   38f8b2b0 add r1,r4,#0x34
 *   38f8b2c0 str ip,[r4]        (primary vptr)
 *   38f8b2c4 str r2,[r4,#0x34]
 *   38f8b2c8 str r3,[r4,#0x38]  <- THE CONFLICT: 0x3823a150 locks this+0x38
 *   38f8b2cc ldr lr,[r5] ; 38f8b2d0 ldr ip,[lr,#8] ; 38f8b2d4 blx ip
 *                                  dep->vtable[2](dep, this+0x34)
 * and only then restores its own vptrs.  0x3823b4d4 (also bl'd at
 * 0x38f8b338) is just the __cxa_guard-protected accessor of the module-wide
 * holder: it neither initialises nor clears the profile manager.
 *
 * The fixture writes NOTHING at +0x38/+0x3c/+0x44, so if +0x38 is ever
 * `ldr`-ed as a vptr the guest faults there -- loudly, which is the point.
 * 0 on success. */
static const char *consumer_words(ulong bias)
{
    u32 w34, w38, w38b, w40;
    ulong base = bias + NAVKIT_OBS_CONSUMER_VA;

    /* The words this check reads are the ones that decided the run3 SIGSEGV
     * (faulting PC 0x38f8b2cc).  base = the ctor entry 0x38f8b22c, so
     *   +0x54 = 0x38f8b280 str r3,[r4,#0x14]   (observer-object word)
     *   +0x9c = 0x38f8b2c8 str r3,[r4,#0x38]   (the vptr word AT the mutex)
     *   +0xa0 = 0x38f8b2cc ldr lr,[r5]         (the faulting load)
     *   +0x7c = 0x38f8b2a8 str r5,[r4,#0x40]   (dependency store) */
    if (image_read(base + 0x54, &w34, 1) != 0 ||
        image_read(base + 0x9c, &w38, 1) != 0 ||
        image_read(base + 0xa0, &w38b, 1) != 0 ||
        image_read(base + 0x7c, &w40, 1) != 0) {
        emitf("NAC_NAV_HOLDER CONSUMER va=0x%lx read=unmapped\n", base);
        return "unmapped";
    }
    emitf("NAC_NAV_HOLDER CONSUMER va=0x%lx caller=0x%lx w14=0x%08x "
          "w38=0x%08x w3c=0x%08x w40=0x%08x v38_pinned=%d\n", base,
          bias + NAVKIT_OBS_CALLER_VA, w34, w38, w38b, w40,
          (w38 == ARM_STR_R3_R4_38 && w38b == ARM_LDR_LR_R5 &&
           w40 == ARM_STR_R5_R4_40 && w34 == ARM_STR_R3_R4_14) ? 1 : 0);
    /* the vptr word at the mutex offset ... */
    if (w38 != ARM_STR_R3_R4_38) return "v38_word_mismatch";
    /* ... is followed by the dependency dereference the SIGSEGV named */
    if (w38b != ARM_LDR_LR_R5) return "v38_deref_mismatch";
    if (w40 != ARM_STR_R5_R4_40) return "dep_word_mismatch";
    if (w34 != ARM_STR_R3_R4_14) return "v34_word_mismatch";
    return 0;
}

static void trace_restore(void);

/* Install both site traces.  Called once, at bind time. */
static void trace_install(ulong bias)
{
    ulong sites[TR_NS];
    const char *why = 0;
    int i;

    sites[TR_GATE] = bias + NAVKIT_GATE_VA;
    sites[TR_FD04] = bias + NAVKIT_FD04_VA;
    if (!g_trace_pers && !g_trace_fd04) return;   /* state stays TR_OFF */
    for (i = 0; i < TR_NS; i++) {
        u32 head[2];
        const u32 *want = (i == TR_GATE) ? GATE_HEAD : FD04_HEAD;
        if (image_read(sites[i], head, 2) != 0) { why = "site_unmapped"; break; }
        if (head[0] != want[0] || head[1] != want[1]) {
            why = "prologue_mismatch";
            break;
        }
    }
    if (!why) {
        u32 lw;
        ulong at = bias + NAVKIT_GATE_LOCK_VA;
        if (image_read(at, &lw, 1) != 0) {
            why = "lock_site_unmapped";
        } else {
            g_gate_lock_va = bl_target_of(lw, at);
            if (!g_gate_lock_va) why = "lock_unresolved";
        }
    }
    if (!why) why = check_body(bias);
    if (!why) why = build_check_copy(bias);
    if (why) emitf("NAC_NAV_HOLDER TRACE_WARN site=gate reason=%s "
                   "action=refused\n", why);
    if (!why) {
        for (i = 0; i < TR_NS; i++) {
            ulong va = sites[i];
            u32 w;
            g_tr[i].va = va;
            g_tr[i].armed = 0;
            if (page_rwx(va, 4) != 0) { why = "site_not_writable"; break; }
            g_tr[i].orig0 = *(volatile u32 *)va;
            w = branch_word(1, va, (ulong)nac_holder_trace_enter);
            if (!w) { why = "tracer_range"; break; }
            *(volatile u32 *)va = w;
            if (*(volatile u32 *)va != w) { why = "site_readback"; break; }
            g_tr[i].armed = 1;
        }
    }
    if (why) {
        g_tr_state = TR_REFUSED;
        g_tr_reason = why;
        trace_restore();
        return;
    }
    g_tr_gate_va = g_tr[TR_GATE].va;
    g_tr_fd04_va = g_tr[TR_FD04].va;
    g_tr_state = TR_ESTABLISHED;
    g_tr_reason = "ok";
}

static void trace_restore(void)
{
    int i, n = 0;
    for (i = 0; i < TR_NS; i++) {
        if (!g_tr[i].armed) continue;
        g_tr[i].armed = 0;
        if (page_rwx(g_tr[i].va, 4) == 0) {
            *(volatile u32 *)g_tr[i].va = g_tr[i].orig0;
            n++;
        }
    }
    g_tr_gate_va = 0;
    g_tr_fd04_va = 0;
    if (g_tr_state == TR_ESTABLISHED) {
        emitf("NAC_NAV_HOLDER TRACE_BYE pers_calls=%d fd04_calls=%d "
              "restored=%d\n", g_gate_calls, g_fd04_calls, n);
    }
}

/* Probe a mutex object: a real lock/unlock round trip.  -1000 = unmapped. */
static int mutex_roundtrip(ulong mutex)
{
    int rt;
    if (!in_map(mutex, 16, 0, 0)) return -1000;
    rt = pthread_mutex_lock((void *)mutex);
    if (rt == 0) rt = pthread_mutex_unlock((void *)mutex);
    return rt;
}

/* POSIX pthread mutex error numbers, spelled out so a console line is
 * readable without a header: run3's `mutex_roundtrip=22` was EINVAL, which
 * means "the bytes at that address are not an initialised mutex". */
static const char *mutex_err_name(int rc)
{
    switch (rc) {
    case 0: return "0";
    case 1: return "EPERM";
    case 11: return "EAGAIN";
    case 16: return "EBUSY";
    case 22: return "EINVAL";
    case 35: return "EDEADLK";
    case -1000: return "unmapped";
    default: return "other";
    }
}

/* ---- the gate tracer: does the body's real work, returns its value ------ */

ulong nac_holder_trace_gate_body(ulong self)
{
    ulong vptr = (self && in_map(self, 4, 0, 0))
                 ? (ulong)*(volatile u32 *)self : 0UL;
    ulong guard, rc;
    long lrc;

    g_gate_calls++;
    emitf("NAC_NAV_PERS_GATE site=0x%lx this=0x%lx this_vt=0x%lx reg=%s "
          "vt=%s call=%d\n", g_tr[TR_GATE].va, self, vptr, region_name(self),
          vptr_class(self), g_gate_calls);
    if (!streq(vptr_class(self), "shipped")) {
        emitf("NAC_NAV_PERS_GATE this_bad=1 reason=not_module_object "
              "vptr=0x%lx this=0x%lx\n", vptr, self);
    }
    /* 0x3823a14c add r3,pc,r3 / 0x3823a154 ldr r7,[r3,r2]: the PAL chunk
     * pointer comes from the CALLER's r3 (an incoming PAL object), not from
     * `this`, so it cannot be re-derived here.  The guard is reported only
     * when `this` is the PAL object itself (guard at this+0x18); otherwise
     * it is reported as unknown and the lock is NOT taken (the shipped body
     * would have skipped it), which keeps this conservative.
     *
     * WHY THIS SITE CANNOT SEE THE MANAGER: run4's hypothesis is that the
     * shipped observer consumer (0x38f8b22c) writes its third base vptr at
     * `this+0x38` -- the very offset this body locks.  A message object with
     * a live mutex at +0x38 and a vptr word at +0x38 are the same bytes, so
     * the 0x3823a144 body is not the thing that runs on a bound manager; the
     * trace refusal (tas_range) only means the console gets no gate lines. */
    guard = (self && in_map(self + 0x18, 4, 0, 0))
            ? (ulong)*(volatile u32 *)(self + 0x18) : 0UL;
    if (guard) {
        lrc = (long)((int (*)(void *))g_gate_lock_va)((void *)(self + FX_MUTEX));
        emitf("NAC_NAV_PERS_GATE lock rc=%ld guard=1 this=0x%lx mutex=0x%lx "
              "errno_name=%s\n", lrc, self, self + FX_MUTEX,
              mutex_err_name((int)lrc));
        if (lrc != 0) {
            emitf("NAC_NAV_PERS_GATE this_bad=%d reason=lock_failed this=0x%lx "
                  "mutex=0x%lx rc=%ld\n",
                  streq(vptr_class(self), "shipped") ? 0 : 1, self,
                  self + FX_MUTEX, lrc);
            return (ulong)lrc;   /* 0x3823a168 compares this value */
        }
    } else {
        int mrt = mutex_roundtrip(self + FX_MUTEX);
        emitf("NAC_NAV_PERS_GATE lock rc=skip guard=0 this=0x%lx "
              "mutex_roundtrip=%d errno_name=%s\n", self, mrt,
              mutex_err_name(mrt));
    }
    rc = g_check_copy[0] ? ((ulong (*)(ulong))(ulong)g_check_copy)(self)
                         : ((ulong (*)(ulong))(g_bias +
                                               NAVKIT_GATE_FUNC_VA))(self);
    if (!g_check_seen) {
        g_check_seen = 1;
        g_check_rc = (int)(long)rc;
        emitf("NAC_NAV_PERS_GATE site=0x%lx this=0x%lx rc=%ld first=1\n",
              g_bias + NAVKIT_GATE_CHECK_VA, self, (long)rc);
    } else {
        emitf("NAC_NAV_PERS_GATE site=0x%lx this=0x%lx rc=%ld first=0\n",
              g_bias + NAVKIT_GATE_CHECK_VA, self, (long)rc);
    }
    return rc;
}

/* ---- the key-function tracer: re-enters the body at +4 ------------------ */

ulong nac_holder_trace_fd04_body(ulong arg)
{
    ulong (*body)(ulong) = (ulong (*)(ulong))(g_tr[TR_FD04].va + 4);
    ulong rc;

    g_fd04_calls++;
    emitf("NAC_NAV_PERS_GATE site=0x%lx this=0x%lx step=key_func\n",
          g_tr[TR_FD04].va, arg);
    rc = body(arg);          /* 0x3824fd08 mov r5,r0 takes r0 as it is */
    emitf("NAC_NAV_PERS_KEY fd04_rc=%ld out=0x%lx\n", (long)rc, 0UL);
    return rc;
}


/* The A32 trampoline lives in nac_nav_holder_trace.S (see the .text block
 * there); this file only knows its two C entry points. */
/* ====================================================================== */
/* Binding                                                                 */
/* ====================================================================== */

static int resolve_and_bind(void)
{
    ulong bias = 0, image, hget, get, set, holder, vptr, mgr, after, fake;

    if (g_done) return g_bound;
    if (load_maps() != 0) {
        fail("maps", "read_failed", 0, 0);
        return 0;
    }
    if (!navkit_bias(&bias)) {
        static int miss_logged;
        if (!miss_logged) {
            miss_logged = 1;
            emitf("NAC_NAV_HOLDER MISS step=map lines=%d bytes=0x%lx\n",
                  g_nmaps, g_map_bytes);
        }
        fail("map", "libnavkit_mapping_missing", 0, 0);
        return 0;
    }
    image = bias + NAVKIT_IMAGE_VA;
    if (!in_map(image, 4, 0, 0) || *(volatile u32 *)image != ELF_MAGIC) {
        fail("elf", "image_magic_mismatch", bias, image);
        return 0;
    }
    hget = bias + NAVKIT_HOLDER_GET_VA;
    get = bias + NAVKIT_GET_VA;
    set = bias + NAVKIT_SET_VA;
    if (!u32_ok(set, ARM_STR_R1_R0_4) || !u32_ok(set + 4, ARM_BX_LR)) {
        if (!g_words) {
            g_words = 1;
            emitf("NAC_NAV_HOLDER WORDS set=0x%08x set4=0x%08x\n",
                  rd(set), rd(set + 4));
        }
        fail("setter", "opcode_mismatch", bias, set);
        return 0;
    }
    if (!u32_ok(get, ARM_LDR_R0_R0_4) || !u32_ok(get + 4, ARM_BX_LR)) {
        if (!g_words) {
            g_words = 1;
            emitf("NAC_NAV_HOLDER WORDS get=0x%08x get4=0x%08x\n",
                  rd(get), rd(get + 4));
        }
        fail("getter", "opcode_mismatch", bias, get);
        return 0;
    }
    if (!u32_ok(hget, ARM_PUSH_R3_R4_R5_LR)) {
        if (!g_words) {
            g_words = 1;
            emitf("NAC_NAV_HOLDER WORDS hget=0x%08x\n", rd(hget));
        }
        fail("holder_getter", "opcode_mismatch", bias, hget);
        return 0;
    }
    if (!in_map(hget, 4, 1, 0)) {
        fail("holder_getter", "unmapped", bias, hget);
        return 0;
    }
    holder = ((ulong (*)(void))hget)();
    if (holder != bias + NAVKIT_HOLDER_VA) {
        fail("holder_address", "getter_return_mismatch", holder,
             bias + NAVKIT_HOLDER_VA);
        return 0;
    }
    if (!in_map(holder, 8, 0, 1)) {
        fail("holder", "page_unmapped", bias, holder);
        return 0;
    }
    vptr = *(volatile u32 *)holder;
    if (vptr != bias + NAVKIT_HOLDER_VTABLE_VA) {
        fail("holder_vptr", "not_shipped_vtable", vptr,
             bias + NAVKIT_HOLDER_VTABLE_VA);
        return 0;
    }
    if (!u32_ok(vptr, get) || !u32_ok(vptr + 4, set)) {
        fail("holder_vtable", "slot_mismatch", vptr, get);
        return 0;
    }
    g_bias = bias;
    g_holder = holder;
    g_get = *(volatile u32 *)vptr;
    g_set = *(volatile u32 *)(vptr + 4);
    g_have_base = 1;
    emitf("NAC_NAV_HOLDER BASE bias=0x%lx image=0x%lx holder=0x%lx "
          "getter=0x%lx setter=0x%lx map_lines=%d map_bytes=0x%lx\n",
          bias, image, holder, g_get, g_set, g_nmaps, g_map_bytes);
    {
        /* The Null store is the documented stock provider; reporting its two
         * words is how a run proves it is NOT looking at a fabricated one. */
        ulong ns = bias + NAVKIT_NULLSET_VA, ng = bias + NAVKIT_NULLGET_VA;
        int shipped = u32_ok(ns, ARM_SET_WORD) && u32_ok(ng, ARM_GET_WORD) &&
                      u32_ok(ns + 4, ARM_BX_LR) && u32_ok(ng + 4, ARM_BX_LR);
        emitf("NAC_NAV_HOLDER NULSTORE set=0x%08x set4=0x%08x get=0x%08x "
              "get4=0x%08x shipped=%d\n", rd(ns), rd(ns + 4), rd(ng),
              rd(ng + 4), shipped);
        if (!shipped) fail("nullstore", "opcode_mismatch", ns, ng);
    }
    /* the trace is installed before the manager is looked at, so a call it
     * makes during construction is already observable */
    trace_install(bias);
    emitf("NAC_NAV_HOLDER TRACE pers=%s fd04=%s reason=%s\n",
          g_trace_pers ? (g_tr_state == TR_ESTABLISHED ? "armed" : "refused")
                       : "off",
          g_trace_fd04 ? (g_tr_state == TR_ESTABLISHED ? "armed" : "refused")
                       : "off",
          g_tr_reason);
    /* nav run4: the shipped OBSERVER CONSUMER is the site that decides
     * whether a bound manager is usable (0x38f8b22c writes this+0x38, the
     * same offset the gate locks).  Report its words as read, so the next
     * read-out of this run is tied to the pinned image, not to a memory. */
    {
        const char *cwhy = consumer_words(bias);
        if (cwhy) fail("consumer", cwhy, bias + NAVKIT_OBS_CONSUMER_VA, 0);
    }
    mgr = ((ulong (*)(ulong))g_get)(holder);
    g_last_manager = mgr;
    if (mgr) {
        emitf("NAC_NAV_HOLDER MANAGER before=0x%lx state=real\n", mgr);
        emitf("NAC_NAV_HOLDER MANAGER state=real\n");
        emitf("NAC_NAV_HOLDER MANAGER_DETAIL mgr=0x%lx vptr=0x%lx class=%s\n",
              mgr, rd(mgr), vptr_class(mgr));
        g_done = 1;
        g_bound = 1;
        return 1;
    }
    emitf("NAC_NAV_HOLDER MANAGER before=0x0 state=null\n");
    if (!g_mode_bind) {
        emitf("NAC_NAV_HOLDER OBSERVE_ONLY action=none\n");
        g_done = 1;
        return 0;
    }
    if (!build_fixture()) {
        fail("fixture", "build_failed", 0, 0);
        return 0;
    }
    fake = (ulong)g_fixture;
    /* The shipped setter must make the shipped getter return the fixture: a
     * one-word readback is not proof (the confstore runs showed a holder
     * replaced right after the bind). */
    ((void (*)(ulong, ulong))g_set)(holder, fake);
    after = *(volatile u32 *)(holder + 4);
    {
        ulong got = ((ulong (*)(ulong))g_get)(holder);
        emitf("NAC_NAV_HOLDER BIND via=shipped_setter holder=0x%lx fake=0x%lx "
              "after=0x%lx getter=0x%lx ok=%d\n", holder, fake, after, got,
              (after == fake && got == fake) ? 1 : 0);
        if (after != fake || got != fake) {
            fail("bind", "readback_mismatch", after, got);
            return 0;
        }
    }
    g_fake = fake;
    /* Exercise the fixture's own slots through their vtable entries once, so
     * the console shows what the stand-in does before shipped code uses it.
     * The observer is the fixture's own +0x34 word here (the same relative
     * position the shipped consumer computes), and it is a static zeroed
     * buffer, so nothing is ever written to an address we do not own. */
#if ARM_CALLS
    g_reg_logs = 0;
    g_base_logs = 0;
    ((void (*)(ulong, ulong))g_fixture_vt[SLOT_REG / 4])(fake + FX_V34W,
                                                         (ulong)&g_self_observer);
    (void)((ulong (*)(ulong))g_fixture_vt[SLOT_BASE / 4])(fake);
    emitf("NAC_NAV_HOLDER FIXTURE_SELFTEST reg_stored=0x%lx multi_vptr=%d "
          "dtor_calls=%d end=1\n", (ulong)*(volatile u32 *)(fake + FX_REG),
          (g_mutex_roundtrip == 0 &&
           *(volatile u32 *)(fake + FX_V34W) == 0) ? 1 : 0, g_dtor_calls);
    /* make the shipped-registration arm readable even if the app never
     * reaches the consumer: say once, out loud, which arm this boot took */
    emitf("NAC_NAV_HOLDER OBSERVER obj=0x%lx registered=%d consumer=0x%lx "
          "slot08_store=1 end=1\n", fake, g_obs_registered, 
          g_bias + NAVKIT_OBS_CONSUMER_VA);
#endif
    g_done = 1;
    g_bound = 1;
    return 1;
}

static void manager_state(ulong mgr, const char *tag)
{
    const char *state;
    if (!mgr) state = "null";
    else if (mgr == g_fake) state = "fake";
    else if (streq(vptr_class(mgr), "shipped")) state = "real";
    else state = "other";
    emitf("NAC_NAV_HOLDER WATCH manager=0x%lx state=%s src=%s\n", mgr, state,
          tag);
    if (streq(state, "real")) emitf("NAC_NAV_HOLDER MANAGER state=real\n");
    g_last_manager = mgr;
}

static void *watch(void *arg)
{
    int i;
    (void)arg;
    for (i = 0; i < 900; i++) {
        if (!g_done) {
            resolve_and_bind();
        } else if (g_have_base && g_holder && in_map(g_holder, 8, 0, 0) &&
                   *(volatile u32 *)g_holder ==
                       (u32)(g_bias + NAVKIT_HOLDER_VTABLE_VA)) {
            ulong mgr = ((ulong (*)(ulong))g_get)(g_holder);
            if (mgr != g_last_manager) manager_state(mgr, "watch");
        }
        usleep(1000000);
    }
    return 0;
}

static void read_comm(char *out, ulong cap)
{
    int fd;
    long n;
    ulong i;
    out[0] = 0;
    fd = open("/proc/self/comm", O_RDONLY, 0);
    if (fd < 0) return;
    n = read(fd, out, cap - 1);
    close(fd);
    if (n <= 0) { out[0] = 0; return; }
    out[n] = 0;
    for (i = 0; out[i]; i++) {
        if (out[i] == '\n' || out[i] == ' ') { out[i] = 0; break; }
    }
}

static int comm_listed(const char *list, const char *comm)
{
    const char *p = list;
    while (p && *p) {
        const char *q = p;
        ulong n, i;
        int ok = 1;
        while (*q && *q != ',') q++;
        n = (ulong)(q - p);
        for (i = 0; i < n; i++) {
            if (p[i] != comm[i]) { ok = 0; break; }
        }
        if (ok && comm[n] == 0) return 1;
        p = (*q == ',') ? q + 1 : q;
    }
    return 0;
}

/* Host tests call this directly (no constructor, no threads). */
int nac_holder_resolve_and_bind(void)
{
    load_maps();
    return resolve_and_bind();
}

__attribute__((destructor)) static void fini(void)
{
    if (g_tr_state == TR_ESTABLISHED) trace_restore();
}

__attribute__((constructor)) static void init(void)
{
    const char *on = getenv("NAC_NAV_HOLDER_BIND");
    const char *log;
    const char *mode;
    const char *comms;
    const char *sel;
    char comm[32];
    ulong tid;

    if (!streq(on, "1")) return;
    log = getenv("NAC_NAV_HOLDER_LOG");
    if (log && *log) g_log = open(log, O_WRONLY | O_CREAT | O_APPEND, 0644);
    mode = getenv("NAC_NAV_HOLDER_MODE");
    if (mode && mode[0] == 'o') g_mode_bind = 0;
    /* trace switches: the launcher's single NAC_RT_NAV_HOLDER_TRACE selector
     * sets both; the two detailed names override it per site. */
    sel = getenv("NAC_RT_NAV_HOLDER_TRACE");
    if (sel && (streq(sel, "pers") || streq(sel, "both"))) g_trace_pers = 1;
    if (sel && (streq(sel, "fd04") || streq(sel, "both"))) g_trace_fd04 = 1;
    if (env_on("NAC_NAV_HOLDER_TRACE_PERS")) g_trace_pers = 1;
    if (env_on("NAC_NAV_HOLDER_TRACE_FD04")) g_trace_fd04 = 1;
    read_comm(comm, sizeof comm);
    comms = getenv("NAC_NAV_HOLDER_COMMS");
    if (!comms || !*comms) comms = "NavKitApp";
    if (!comm_listed(comms, comm)) {
        emitf("NAC_NAV_HOLDER SKIP comm=%s reason=comm_not_listed list=%s\n",
              comm[0] ? comm : "?", comms);
        return;
    }
    emitf("NAC_NAV_HOLDER LOAD comm=%s pid=%d mode=%s module=libNavKit.NDS.so "
          "trace_pers=%d trace_fd04=%d\n", comm[0] ? comm : "?", (int)getpid(),
          g_mode_bind ? "bind" : "observe", g_trace_pers, g_trace_fd04);
    resolve_and_bind();
    if (pthread_create(&tid, 0, watch, 0) == 0) {
        pthread_detach(tid);
    } else {
        emitf("NAC_NAV_HOLDER WATCH_INACTIVE reason=pthread_create_failed\n");
    }
}
