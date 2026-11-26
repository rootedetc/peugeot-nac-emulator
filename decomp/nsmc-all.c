// decompiled from: libNodeStateMachine.so arch=ARM/little/32/v8
//==== _init @ 0001b404 size=12

int _init(EVP_PKEY_CTX *ctx)

{
  int iVar1;
  
  iVar1 = FUN_0001ce70();
  return iVar1;
}



//==== entry @ 0001cdec size=124

void processEntry entry(undefined4 param_1)

{
  int iVar1;
  uint in_r1;
  undefined1 auStack_828 [2088];
  
  if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,param_1);
    dlt_user_log_write_int32(auStack_828,(in_r1 & 0xffff) >> 8);
    dlt_user_log_write_finish(auStack_828);
  }
  return;
}



//==== FUN_0001ce70 @ 0001ce70 size=40

/* WARNING: Removing unreachable block (ram,0x0001ce84) */

void FUN_0001ce70(void)

{
  __gmon_start__();
  return;
}



//==== FUN_0001ce94 @ 0001ce94 size=68

/* WARNING: Removing unreachable block (ram,0x0001cec0) */
/* WARNING: Removing unreachable block (ram,0x0001cecc) */
/* WARNING: Removing unreachable block (ram,0x0001ced0) */

void FUN_0001ce94(void)

{
  return;
}



//==== _FINI_0 @ 0001cf44 size=84

void _FINI_0(void)

{
  if (DAT_0003ff50 == '\0') {
    __cxa_finalize(DAT_0003fecc);
    FUN_0001ce94();
    DAT_0003ff50 = 1;
    return;
  }
  return;
}



//==== _INIT_0 @ 0001cfac size=136

/* WARNING: Removing unreachable block (ram,0x0001cf18) */
/* WARNING: Removing unreachable block (ram,0x0001cf24) */
/* WARNING: Removing unreachable block (ram,0x0001cf28) */

void _INIT_0(void)

{
  if (DAT_0003f27c != 0) {
    _Jv_RegisterClasses();
  }
  return;
}



//==== LCInstance_OMInitializer_Cleanup @ 0001cff4 size=4

void LCInstance_OMInitializer_Cleanup(void)

{
  return;
}



//==== LCInstance_initRelations @ 0001cff8 size=36

void LCInstance_initRelations(void)

{
  undefined4 uVar1;
  undefined4 in_r3;
  
  uVar1 = RiCMainTask();
  LifecycleManagerT_Init(itsLifecycleManagerT,uVar1,0x95c,in_r3);
  return;
}



//==== LCInstance_startBehavior @ 0001d024 size=32

uint LCInstance_startBehavior(void)

{
  uint uVar1;
  
  uVar1 = LifecycleManagerT_startBehavior(itsLifecycleManagerT);
  return uVar1 & 1;
}



//==== LCInstance_OMInitializer_Init @ 0001d04c size=16

void LCInstance_OMInitializer_Init(void)

{
  LCInstance_initRelations();
  LCInstance_startBehavior();
  return;
}



//==== fullOperational_ev_Init @ 0001d05c size=48

void fullOperational_ev_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4b1,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_fullOperational_ev;
  return;
}



//==== RiC_Destroy_fullOperational_ev @ 0001d098 size=28

void RiC_Destroy_fullOperational_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    fullOperational_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_fullOperational_ev @ 0001d0b4 size=32

void * RiC_Create_fullOperational_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    fullOperational_ev_Init();
  }
  return pvVar1;
}



//==== fullOpTimer_ev_Init @ 0001d0d4 size=48

void fullOpTimer_ev_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4b2,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_fullOpTimer_ev;
  return;
}



//==== RiC_Destroy_fullOpTimer_ev @ 0001d110 size=28

void RiC_Destroy_fullOpTimer_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    fullOpTimer_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_fullOpTimer_ev @ 0001d12c size=32

void * RiC_Create_fullOpTimer_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    fullOpTimer_ev_Init();
  }
  return pvVar1;
}



//==== HmiNotReadyForDisplay_ev_Init @ 0001d14c size=48

void HmiNotReadyForDisplay_ev_Init
               (int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4b3,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_HmiNotReadyForDisplay_ev;
  return;
}



//==== RiC_Destroy_HmiNotReadyForDisplay_ev @ 0001d188 size=28

void RiC_Destroy_HmiNotReadyForDisplay_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    HmiNotReadyForDisplay_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_HmiNotReadyForDisplay_ev @ 0001d1a4 size=32

void * RiC_Create_HmiNotReadyForDisplay_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    HmiNotReadyForDisplay_ev_Init();
  }
  return pvVar1;
}



//==== HmiTimeOut_ev_Init @ 0001d1c4 size=48

void HmiTimeOut_ev_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4b4,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_HmiTimeOut_ev;
  return;
}



//==== RiC_Destroy_HmiTimeOut_ev @ 0001d200 size=28

void RiC_Destroy_HmiTimeOut_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    HmiTimeOut_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_HmiTimeOut_ev @ 0001d21c size=32

void * RiC_Create_HmiTimeOut_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    HmiTimeOut_ev_Init();
  }
  return pvVar1;
}



//==== OnUser_ev_Init @ 0001d23c size=48

void OnUser_ev_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4b5,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_OnUser_ev;
  return;
}



//==== RiC_Destroy_OnUser_ev @ 0001d278 size=28

void RiC_Destroy_OnUser_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    OnUser_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_OnUser_ev @ 0001d294 size=32

void * RiC_Create_OnUser_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    OnUser_ev_Init();
  }
  return pvVar1;
}



//==== shutdown_ev_Init @ 0001d2b4 size=48

void shutdown_ev_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4b6,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_shutdown_ev;
  return;
}



//==== RiC_Destroy_shutdown_ev @ 0001d2f0 size=28

void RiC_Destroy_shutdown_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    shutdown_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_shutdown_ev @ 0001d30c size=32

void * RiC_Create_shutdown_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    shutdown_ev_Init();
  }
  return pvVar1;
}



//==== shutdownDone_ev_Init @ 0001d32c size=48

void shutdownDone_ev_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4b7,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_shutdownDone_ev;
  return;
}



//==== RiC_Destroy_shutdownDone_ev @ 0001d368 size=28

void RiC_Destroy_shutdownDone_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    shutdownDone_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_shutdownDone_ev @ 0001d384 size=32

void * RiC_Create_shutdownDone_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    shutdownDone_ev_Init();
  }
  return pvVar1;
}



//==== softwareloadAppEnd_ev_Init @ 0001d3a4 size=48

void softwareloadAppEnd_ev_Init
               (int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4b8,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_softwareloadAppEnd_ev;
  return;
}



//==== RiC_Destroy_softwareloadAppEnd_ev @ 0001d3e0 size=28

void RiC_Destroy_softwareloadAppEnd_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    softwareloadAppEnd_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_softwareloadAppEnd_ev @ 0001d3fc size=32

void * RiC_Create_softwareloadAppEnd_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    softwareloadAppEnd_ev_Init();
  }
  return pvVar1;
}



//==== softwareLoading_ev_Init @ 0001d41c size=48

void softwareLoading_ev_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4b9,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_softwareLoading_ev;
  return;
}



//==== RiC_Destroy_softwareLoading_ev @ 0001d458 size=28

void RiC_Destroy_softwareLoading_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    softwareLoading_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_softwareLoading_ev @ 0001d474 size=32

void * RiC_Create_softwareLoading_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    softwareLoading_ev_Init();
  }
  return pvVar1;
}



//==== visualOff_ev_Init @ 0001d494 size=48

void visualOff_ev_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4ba,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_visualOff_ev;
  return;
}



//==== RiC_Destroy_visualOff_ev @ 0001d4d0 size=28

void RiC_Destroy_visualOff_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    visualOff_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_visualOff_ev @ 0001d4ec size=32

void * RiC_Create_visualOff_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    visualOff_ev_Init();
  }
  return pvVar1;
}



//==== HmiReadyForDisplay_ev_Init @ 0001d50c size=48

void HmiReadyForDisplay_ev_Init
               (int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4bb,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_HmiReadyForDisplay_ev;
  return;
}



//==== RiC_Destroy_HmiReadyForDisplay_ev @ 0001d548 size=28

void RiC_Destroy_HmiReadyForDisplay_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    HmiReadyForDisplay_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_HmiReadyForDisplay_ev @ 0001d564 size=32

void * RiC_Create_HmiReadyForDisplay_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    HmiReadyForDisplay_ev_Init();
  }
  return pvVar1;
}



//==== AppInOnUser_ev_Init @ 0001d584 size=48

void AppInOnUser_ev_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4bc,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_AppInOnUser_ev;
  return;
}



//==== RiC_Destroy_AppInOnUser_ev @ 0001d5c0 size=28

void RiC_Destroy_AppInOnUser_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    AppInOnUser_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_AppInOnUser_ev @ 0001d5dc size=32

void * RiC_Create_AppInOnUser_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    AppInOnUser_ev_Init();
  }
  return pvVar1;
}



//==== AppInVisualOff_ev_Init @ 0001d5fc size=48

void AppInVisualOff_ev_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4bd,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_AppInVisualOff_ev;
  return;
}



//==== RiC_Destroy_AppInVisualOff_ev @ 0001d638 size=28

void RiC_Destroy_AppInVisualOff_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    AppInVisualOff_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_AppInVisualOff_ev @ 0001d654 size=32

void * RiC_Create_AppInVisualOff_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    AppInVisualOff_ev_Init();
  }
  return pvVar1;
}



//==== AppTimeOut_ev_Init @ 0001d674 size=48

void AppTimeOut_ev_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4be,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_AppTimeOut_ev;
  return;
}



//==== RiC_Destroy_AppTimeOut_ev @ 0001d6b0 size=28

void RiC_Destroy_AppTimeOut_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    AppTimeOut_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_AppTimeOut_ev @ 0001d6cc size=32

void * RiC_Create_AppTimeOut_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    AppTimeOut_ev_Init();
  }
  return pvVar1;
}



//==== appOpTimer_ev_Init @ 0001d6ec size=48

void appOpTimer_ev_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4bf,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_appOpTimer_ev;
  return;
}



//==== RiC_Destroy_appOpTimer_ev @ 0001d728 size=28

void RiC_Destroy_appOpTimer_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    appOpTimer_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_appOpTimer_ev @ 0001d744 size=32

void * RiC_Create_appOpTimer_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    appOpTimer_ev_Init();
  }
  return pvVar1;
}



//==== AppInShutdown_ev_Init @ 0001d764 size=48

void AppInShutdown_ev_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4c0,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_AppInShutdown_ev;
  return;
}



//==== RiC_Destroy_AppInShutdown_ev @ 0001d7a0 size=28

void RiC_Destroy_AppInShutdown_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    AppInShutdown_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_AppInShutdown_ev @ 0001d7bc size=32

void * RiC_Create_AppInShutdown_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    AppInShutdown_ev_Init();
  }
  return pvVar1;
}



//==== phoneOn_ev_Init @ 0001d7dc size=48

void phoneOn_ev_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4c1,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_phoneOn_ev;
  return;
}



//==== RiC_Destroy_phoneOn_ev @ 0001d818 size=40

void RiC_Destroy_phoneOn_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    phoneOn_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_phoneOn_ev @ 0001d834 size=32

void * RiC_Create_phoneOn_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    phoneOn_ev_Init();
  }
  return pvVar1;
}



//==== phoneOff_ev_Init @ 0001d854 size=48

void phoneOff_ev_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4c2,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_phoneOff_ev;
  return;
}



//==== RiC_Destroy_phoneOff_ev @ 0001d890 size=28

void RiC_Destroy_phoneOff_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    phoneOff_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_phoneOff_ev @ 0001d8ac size=32

void * RiC_Create_phoneOff_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    phoneOff_ev_Init();
  }
  return pvVar1;
}



//==== sendHmiPopupReady_ev_Init @ 0001d8cc size=48

void sendHmiPopupReady_ev_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4c3,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_sendHmiPopupReady_ev;
  return;
}



//==== RiC_Destroy_sendHmiPopupReady_ev @ 0001d908 size=28

void RiC_Destroy_sendHmiPopupReady_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    sendHmiPopupReady_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_sendHmiPopupReady_ev @ 0001d924 size=32

void * RiC_Create_sendHmiPopupReady_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    sendHmiPopupReady_ev_Init();
  }
  return pvVar1;
}



//==== LUCStored_ev_Init @ 0001d944 size=48

void LUCStored_ev_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4c4,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_LUCStored_ev;
  return;
}



//==== RiC_Destroy_LUCStored_ev @ 0001d980 size=28

void RiC_Destroy_LUCStored_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    LUCStored_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_LUCStored_ev @ 0001d99c size=32

void * RiC_Create_LUCStored_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    LUCStored_ev_Init();
  }
  return pvVar1;
}



//==== registeredWithLUC_ev_Init @ 0001d9bc size=48

void registeredWithLUC_ev_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4c5,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_registeredWithLUC_ev;
  return;
}



//==== RiC_Destroy_registeredWithLUC_ev @ 0001d9f8 size=28

void RiC_Destroy_registeredWithLUC_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    registeredWithLUC_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_registeredWithLUC_ev @ 0001da14 size=32

void * RiC_Create_registeredWithLUC_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    registeredWithLUC_ev_Init();
  }
  return pvVar1;
}



//==== stateNotified_ev_Init @ 0001da34 size=48

void stateNotified_ev_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4c6,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_stateNotified_ev;
  return;
}



//==== RiC_Destroy_stateNotified_ev @ 0001da70 size=28

void RiC_Destroy_stateNotified_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    stateNotified_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_stateNotified_ev @ 0001da8c size=32

void * RiC_Create_stateNotified_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    stateNotified_ev_Init();
  }
  return pvVar1;
}



//==== NsmInShutdown_ev_Init @ 0001daac size=48

void NsmInShutdown_ev_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x4c7,0,param_4,param_4);
  *(code **)(param_1 + 4) = RiC_Destroy_NsmInShutdown_ev;
  return;
}



//==== RiC_Destroy_NsmInShutdown_ev @ 0001dae8 size=28

void RiC_Destroy_NsmInShutdown_ev(void *param_1)

{
  if (param_1 != (void *)0x0) {
    NsmInShutdown_ev_Cleanup();
  }
  free(param_1);
  return;
}



//==== RiC_Create_NsmInShutdown_ev @ 0001db04 size=32

void * RiC_Create_NsmInShutdown_ev(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    NsmInShutdown_ev_Init();
  }
  return pvVar1;
}



//==== LifecycleManagerT_Destroy @ 0001db44 size=28

void LifecycleManagerT_Destroy(void *param_1)

{
  if (param_1 != (void *)0x0) {
    LifecycleManagerT_Cleanup();
  }
  free(param_1);
  return;
}



//==== FUN_0001db60 @ 0001db60 size=96

void FUN_0001db60(int param_1)

{
  int iVar1;
  undefined1 auStack_828 [2076];
  
  *(undefined4 *)(param_1 + 0x4c) = 0xc;
  iVar1 = LcGetAppManagerState();
  if (iVar1 != 1) {
    iVar1 = LcGetAppManagerState();
    if (iVar1 == 0) {
      LcDispatchOnUser();
      *(undefined4 *)(param_1 + 0x58) = 0xe;
      *(undefined4 *)(param_1 + 0x48) = 0xe;
      LcActionWhenOnUserIsReached();
      return;
    }
    return;
  }
  *(undefined4 *)(param_1 + 0x58) = 0xd;
  *(undefined4 *)(param_1 + 0x48) = 0xd;
  if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"LC StM: startAppTODispOnUser() ");
    dlt_user_log_write_finish(auStack_828);
  }
  LcSEMUpdateParameter(0,"Current State SYNC USER ON");
  if (((DAT_0003ffac != 0) || (DAT_0003ffac = g_timeout_source_new(10000), DAT_0003ffac != 0)) &&
     (LcGMLTreadContext != 0)) {
    g_source_set_callback(DAT_0003ffac,0x1fff0,DAT_0003ffac,0);
    iVar1 = g_source_is_destroyed(DAT_0003ffac);
    if (iVar1 == 1) {
      if (myDltLcContext._8_4_ == 0) goto LAB_00022918;
      if (('\x01' < *(char *)myDltLcContext._8_4_) &&
         (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2), 0 < iVar1)) {
        dlt_user_log_write_string
                  (auStack_828,"LC StM: NSM timerAppManagerAck source already destroyed ");
        dlt_user_log_write_finish(auStack_828);
      }
    }
    else {
      iVar1 = g_source_attach(DAT_0003ffac,LcGMLTreadContext);
      if (iVar1 != 0) goto LAB_00022918;
    }
  }
  if (((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"LC StM: NSM LC_TimeOutAppManaAck timer start error ");
    dlt_user_log_write_finish(auStack_828);
  }
LAB_00022918:
  FUN_000214b4(0,0x20);
  return;
}



//==== FUN_0001dbb4 @ 0001dbb4 size=84

void FUN_0001dbb4(int param_1)

{
  int iVar1;
  
  *(undefined4 *)(param_1 + 0x4c) = 2;
  iVar1 = LcGetAppManagerState();
  if (iVar1 == 0) {
    LcDispatchVisualOff();
    *(undefined4 *)(param_1 + 0x50) = 4;
    *(undefined4 *)(param_1 + 0x48) = 4;
    LcActionWhenVisualOffIsReached();
    return;
  }
  iVar1 = LcGetAppManagerState();
  if (iVar1 == 1) {
    *(undefined4 *)(param_1 + 0x50) = 3;
    *(undefined4 *)(param_1 + 0x48) = 3;
    LcStartAppTOutDispatchVisualOff();
    return;
  }
  return;
}



//==== LifecycleManagerT_Init @ 0001dc5c size=72

void LifecycleManagerT_Init(int param_1,undefined4 param_2)

{
  RiCReactive_init(param_1,param_1,param_2,&DAT_0003f390);
  RiCReactive_setActive(param_1,0);
  *(undefined4 *)(param_1 + 0x44) = 0;
  *(undefined4 *)(param_1 + 0x48) = 0;
  *(undefined4 *)(param_1 + 0x4c) = 0;
  *(undefined4 *)(param_1 + 0x50) = 0;
  *(undefined4 *)(param_1 + 0x54) = 0;
  *(undefined4 *)(param_1 + 0x58) = 0;
  return;
}



//==== LifecycleManagerT_getSyncMarker @ 0001dca8 size=12

undefined1 LifecycleManagerT_getSyncMarker(int param_1,int param_2)

{
  return *(undefined1 *)(param_1 + param_2 + 0x40);
}



//==== LifecycleManagerT_Create @ 0001dcb4 size=52

void * LifecycleManagerT_Create(undefined4 param_1)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x5c);
  if (pvVar1 != (void *)0x0) {
    LifecycleManagerT_Init(pvVar1,param_1);
  }
  RiCReactive_setshouldDelete(pvVar1,1);
  return pvVar1;
}



//==== LifecycleManagerT_AppShutdownTO_ev @ 0001dcec size=52

void LifecycleManagerT_AppShutdownTO_ev(undefined4 param_1)

{
  undefined1 auStack_24 [24];
  
  RiCEvent_init(auStack_24,31000,0);
  RiCReactive_takeTrigger(param_1,auStack_24);
  return;
}



//==== LifecycleManagerT_rootState_IN @ 0001dd20 size=8

undefined4 LifecycleManagerT_rootState_IN(void)

{
  return 1;
}



//==== LifecycleManagerT_Global_IN @ 0001dd28 size=20

bool LifecycleManagerT_Global_IN(int param_1)

{
  return *(int *)(param_1 + 0x44) == 1;
}



//==== LifecycleManagerT_Global_takeEvent @ 0001dd3c size=160

undefined4 LifecycleManagerT_Global_takeEvent(undefined4 param_1,undefined4 param_2)

{
  switch(param_2) {
  case 0x4b3:
    LcSwitchOffDisplay();
    return 1;
  case 0x4b4:
    break;
  case 0x4b5:
    break;
  case 0x4b6:
    break;
  case 0x4b7:
    break;
  case 0x4b8:
    break;
  case 0x4b9:
    break;
  case 0x4ba:
    break;
  case 0x4bb:
    LcSwitchOnDisplay();
    return 1;
  case 0x4bc:
    break;
  case 0x4bd:
    break;
  case 0x4be:
    break;
  case 0x4bf:
    break;
  case 0x4c0:
    break;
  case 0x4c1:
    LcPhoneOn();
    return 1;
  case 0x4c2:
    LcPhoneOff();
    return 1;
  case 0x4c3:
    LcSendNecHmiReady();
    return 1;
  }
  return 0;
}



//==== LifecycleManagerT_visualOff_IN @ 0001dddc size=20

bool LifecycleManagerT_visualOff_IN(int param_1)

{
  return *(int *)(param_1 + 0x4c) == 2;
}



//==== LifecycleManagerT_SyncVisualOff_IN @ 0001ddf4 size=20

bool LifecycleManagerT_SyncVisualOff_IN(int param_1)

{
  return *(int *)(param_1 + 0x50) == 3;
}



//==== LifecycleManagerT_InVisualOff_IN @ 0001de08 size=20

bool LifecycleManagerT_InVisualOff_IN(int param_1)

{
  return *(int *)(param_1 + 0x50) == 4;
}



//==== LifecycleManagerT_SoftwareLoading_IN @ 0001de1c size=20

bool LifecycleManagerT_SoftwareLoading_IN(int param_1)

{
  return *(int *)(param_1 + 0x4c) == 5;
}



//==== LifecycleManagerT_shutdown_IN @ 0001de30 size=20

bool LifecycleManagerT_shutdown_IN(int param_1)

{
  return *(int *)(param_1 + 0x4c) == 6;
}



//==== LifecycleManagerT_shutdown_exit @ 0001de44 size=12

void LifecycleManagerT_shutdown_exit(int param_1)

{
  *(undefined4 *)(param_1 + 0x54) = 0;
  return;
}



//==== LifecycleManagerT_Global_exit @ 0001de50 size=72

void LifecycleManagerT_Global_exit(int param_1)

{
  int iVar1;
  
  iVar1 = *(int *)(param_1 + 0x4c);
  if (iVar1 == 6) {
    LifecycleManagerT_shutdown_exit();
  }
  else if (iVar1 == 0xc) {
    *(undefined4 *)(param_1 + 0x58) = 0;
  }
  else if (iVar1 == 2) {
    *(undefined4 *)(param_1 + 0x50) = 0;
  }
  *(undefined4 *)(param_1 + 0x4c) = 0;
  return;
}



//==== LifecycleManagerT_syncFullOperationalSD_IN @ 0001de9c size=20

bool LifecycleManagerT_syncFullOperationalSD_IN(int param_1)

{
  return *(int *)(param_1 + 0x54) == 7;
}



//==== LifecycleManagerT_storeLUC_IN @ 0001deb0 size=20

bool LifecycleManagerT_storeLUC_IN(int param_1)

{
  return *(int *)(param_1 + 0x54) == 8;
}



//==== LifecycleManagerT_startShutdown_IN @ 0001dec4 size=20

bool LifecycleManagerT_startShutdown_IN(int param_1)

{
  return *(int *)(param_1 + 0x54) == 9;
}



//==== LifecycleManagerT_finishShutdown_IN @ 0001ded8 size=20

bool LifecycleManagerT_finishShutdown_IN(int param_1)

{
  return *(int *)(param_1 + 0x54) == 10;
}



//==== LifecycleManagerT_AppShutdown_IN @ 0001deec size=20

bool LifecycleManagerT_AppShutdown_IN(int param_1)

{
  return *(int *)(param_1 + 0x54) == 0xb;
}



//==== LifecycleManagerT_OnUser_IN @ 0001df00 size=20

bool LifecycleManagerT_OnUser_IN(int param_1)

{
  return *(int *)(param_1 + 0x4c) == 0xc;
}



//==== LifecycleManagerT_SyncOnUser_IN @ 0001e230 size=20

bool LifecycleManagerT_SyncOnUser_IN(int param_1)

{
  return *(int *)(param_1 + 0x58) == 0xd;
}



//==== LifecycleManagerT_InOnUser_IN @ 0001e244 size=20

bool LifecycleManagerT_InOnUser_IN(int param_1)

{
  return *(int *)(param_1 + 0x58) == 0xe;
}



//==== LifecycleManagerT_defaultState_IN @ 0001e258 size=20

bool LifecycleManagerT_defaultState_IN(int param_1)

{
  return *(int *)(param_1 + 0x4c) == 0xf;
}



//==== LifecycleManagerT_bootSwld_IN @ 0001e26c size=20

bool LifecycleManagerT_bootSwld_IN(int param_1)

{
  return *(int *)(param_1 + 0x4c) == 0x10;
}



//==== NSMC_Init @ 0001e280 size=16

void NSMC_Init(void)

{
  LCInstance_initRelations();
  LCInstance_startBehavior();
  return;
}



//==== FUN_0001e2b8 @ 0001e2b8 size=224

void FUN_0001e2b8(undefined4 *param_1)

{
  undefined4 uVar1;
  
  uVar1 = g_dbus_method_invocation_get_type();
  g_signal_new("handle-begin-lucregistration",*param_1,2,8,&g_signal_accumulator_true_handled,0,
               &g_cclosure_marshal_generic,0x14,1,uVar1);
  g_signal_new("handle-register-with-luc",*param_1,2,0x10,&g_signal_accumulator_true_handled,0,
               &g_cclosure_marshal_generic,0x14,2,uVar1,0x54);
  g_signal_new("handle-finish-lucregistration",*param_1,2,0xc,&g_signal_accumulator_true_handled,0,
               &g_cclosure_marshal_generic,0x14,1,uVar1);
  return;
}



//==== FUN_0001e3b0 @ 0001e3b0 size=128

void FUN_0001e3b0(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_0003ff54 = g_type_class_peek_parent();
  g_type_class_add_private(param_1,4);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_0001ee08;
  *(undefined **)(iVar1 + 0x10) = &DAT_0001e294;
  *(undefined **)(iVar1 + 0xc) = &DAT_0001e298;
  uVar2 = g_dbus_proxy_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(undefined **)(iVar1 + 0x48) = &DAT_0001e5c0;
  *(code **)(iVar1 + 0x44) = FUN_0001ecb4;
  return;
}



//==== FUN_0001e464 @ 0001e464 size=128

void FUN_0001e464(undefined4 param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  DAT_0003ff58 = g_type_class_peek_parent();
  g_type_class_add_private(param_1,0x14);
  iVar1 = g_type_check_class_cast(param_1,0x50);
  *(code **)(iVar1 + 0x18) = FUN_0001f848;
  uVar2 = g_dbus_interface_skeleton_get_type();
  iVar1 = g_type_check_class_cast(param_1,uVar2);
  *(undefined1 **)(iVar1 + 0x44) = &LAB_0001e510;
  *(undefined4 *)(iVar1 + 0x4c) = 0x1f800;
  *(undefined **)(iVar1 + 0x50) = &DAT_0001e2b0;
  *(undefined1 **)(iVar1 + 0x48) = &LAB_0001e2a0;
  return;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_interface_info @ 0001e4fc size=16

undefined * org_genivi_node_startup_controller1_node_startup_controller_interface_info(void)

{
  return &DAT_0003f2ac;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_override_properties @ 0001e514 size=8

int org_genivi_node_startup_controller1_node_startup_controller_override_properties
              (undefined4 param_1,int param_2)

{
  return param_2 + -1;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_get_type @ 0001e51c size=148

int org_genivi_node_startup_controller1_node_startup_controller_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  
  DataMemoryBarrier(0xf);
  if (DAT_0003ff5c == 0) {
    iVar1 = g_once_init_enter(&DAT_0003ff5c);
    if (iVar1 != 0) {
      uVar2 = g_intern_static_string("OrgGeniviNodeStartupController1NodeStartupController");
      uVar2 = g_type_register_static_simple(8,uVar2,0x14,FUN_0001e2b8,0,0,0);
      g_type_interface_add_prerequisite(uVar2,0x50);
      g_once_init_leave(&DAT_0003ff5c,uVar2);
    }
  }
  return DAT_0003ff5c;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_call_begin_lucregistration @ 0001e6f4 size=108

void org_genivi_node_startup_controller1_node_startup_controller_call_begin_lucregistration
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new("()");
  g_dbus_proxy_call(uVar1,"BeginLUCRegistration",uVar2,0,0xffffffff,param_2,param_3,param_4);
  return;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_call_begin_lucregistration_finish @ 0001e768 size=84

bool org_genivi_node_startup_controller1_node_startup_controller_call_begin_lucregistration_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_2,param_3);
  if (iVar2 != 0) {
    g_variant_get(iVar2,"()");
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_call_begin_lucregistration_sync @ 0001e7c0 size=136

bool org_genivi_node_startup_controller1_node_startup_controller_call_begin_lucregistration_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new("()");
  iVar3 = g_dbus_proxy_call_sync(uVar1,"BeginLUCRegistration",uVar2,0,0xffffffff,param_2,param_3);
  if (iVar3 != 0) {
    g_variant_get(iVar3,"()");
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_call_register_with_luc @ 0001e850 size=116

void org_genivi_node_startup_controller1_node_startup_controller_call_register_with_luc
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new("(@a{ias})",param_2);
  g_dbus_proxy_call(uVar1,"RegisterWithLUC",uVar2,0,0xffffffff,param_3,param_4,param_5);
  return;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_call_register_with_luc_finish @ 0001e8cc size=84

bool org_genivi_node_startup_controller1_node_startup_controller_call_register_with_luc_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_2,param_3);
  if (iVar2 != 0) {
    g_variant_get(iVar2,"()");
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_call_register_with_luc_sync @ 0001e924 size=144

bool org_genivi_node_startup_controller1_node_startup_controller_call_register_with_luc_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new("(@a{ias})",param_2);
  iVar3 = g_dbus_proxy_call_sync(uVar1,"RegisterWithLUC",uVar2,0,0xffffffff,param_3,param_4);
  if (iVar3 != 0) {
    g_variant_get(iVar3,"()");
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_call_finish_lucregistration @ 0001e9c0 size=108

void org_genivi_node_startup_controller1_node_startup_controller_call_finish_lucregistration
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new("()");
  g_dbus_proxy_call(uVar1,"FinishLUCRegistration",uVar2,0,0xffffffff,param_2,param_3,param_4);
  return;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_call_finish_lucregistration_finish @ 0001ea34 size=84

bool org_genivi_node_startup_controller1_node_startup_controller_call_finish_lucregistration_finish
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  iVar2 = g_dbus_proxy_call_finish(uVar1,param_2,param_3);
  if (iVar2 != 0) {
    g_variant_get(iVar2,"()");
    g_variant_unref(iVar2);
  }
  return iVar2 != 0;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_call_finish_lucregistration_sync @ 0001ea8c size=136

bool org_genivi_node_startup_controller1_node_startup_controller_call_finish_lucregistration_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = g_variant_new("()");
  iVar3 = g_dbus_proxy_call_sync(uVar1,"FinishLUCRegistration",uVar2,0,0xffffffff,param_2,param_3);
  if (iVar3 != 0) {
    g_variant_get(iVar3,"()");
    g_variant_unref(iVar3);
  }
  return iVar3 != 0;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_complete_begin_lucregistration @ 0001eb1c size=48

void org_genivi_node_startup_controller1_node_startup_controller_complete_begin_lucregistration
               (undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new("()");
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_complete_register_with_luc @ 0001eb44 size=36

void org_genivi_node_startup_controller1_node_startup_controller_complete_register_with_luc
               (undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new("()");
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_complete_finish_lucregistration @ 0001eb6c size=36

void org_genivi_node_startup_controller1_node_startup_controller_complete_finish_lucregistration
               (undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  
  uVar1 = g_variant_new("()");
  g_dbus_method_invocation_return_value(param_2,uVar1);
  return;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_proxy_get_type @ 0001eb94 size=196

int org_genivi_node_startup_controller1_node_startup_controller_proxy_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined *local_1c;
  int local_18;
  int local_14;
  
  DataMemoryBarrier(0xf);
  iVar4 = DAT_0003ff60;
  if (DAT_0003ff60 == 0) {
    iVar1 = g_once_init_enter(&DAT_0003ff60);
    if (iVar1 != 0) {
      uVar2 = g_dbus_proxy_get_type();
      uVar3 = g_intern_static_string("OrgGeniviNodeStartupController1NodeStartupControllerProxy");
      uVar2 = g_type_register_static_simple(uVar2,uVar3,0xcc,FUN_0001e3b0,0x14,FUN_0001ec70,0);
      local_1c = &DAT_0001e29c;
      local_18 = iVar4;
      local_14 = iVar4;
      uVar3 = org_genivi_node_startup_controller1_node_startup_controller_get_type();
      g_type_add_interface_static(uVar2,uVar3,&local_1c);
      g_once_init_leave(&DAT_0003ff60,uVar2);
    }
  }
  return DAT_0003ff60;
}



//==== FUN_0001ec70 @ 0001ec70 size=68

void FUN_0001ec70(int param_1)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = org_genivi_node_startup_controller1_node_startup_controller_proxy_get_type();
  uVar1 = g_type_instance_get_private(param_1,uVar1);
  *(undefined4 *)(param_1 + 0x10) = uVar1;
  uVar1 = g_dbus_proxy_get_type();
  uVar1 = g_type_check_instance_cast(param_1,uVar1);
  uVar2 = org_genivi_node_startup_controller1_node_startup_controller_interface_info();
  g_dbus_proxy_set_interface_info(uVar1,uVar2);
  return;
}



//==== FUN_0001ecb4 @ 0001ecb4 size=324

void FUN_0001ecb4(undefined4 param_1,undefined4 param_2,int *param_3)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined4 uVar4;
  undefined4 local_28;
  undefined4 local_24;
  
  uVar1 = org_genivi_node_startup_controller1_node_startup_controller_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_variant_get(param_2,"a{sv}",&local_24);
  while (iVar3 = g_variant_iter_next(local_24,"{&sv}",&local_28,0), iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_0003f2ac,local_28);
    uVar4 = *(undefined4 *)(iVar2 + 0x10);
    uVar1 = g_quark_try_string(local_28);
    g_datalist_id_set_data_full(uVar4,uVar1,0,0);
    if (iVar3 != 0) {
      uVar1 = g_type_check_instance_cast(iVar2,0x50);
      g_object_notify(uVar1,*(undefined4 *)(iVar3 + 0x14));
    }
  }
  g_variant_iter_free(local_24);
  iVar3 = *param_3;
  while (iVar3 != 0) {
    iVar3 = g_dbus_interface_info_lookup_property(&DAT_0003f2ac);
    uVar4 = *(undefined4 *)(iVar2 + 0x10);
    uVar1 = g_quark_try_string(*param_3);
    g_datalist_id_set_data_full(uVar4,uVar1,0,0);
    if (iVar3 != 0) {
      uVar1 = g_type_check_instance_cast(iVar2,0x50);
      g_object_notify(uVar1,*(undefined4 *)(iVar3 + 0x14));
    }
    iVar3 = param_3[1];
    param_3 = param_3 + 1;
  }
  return;
}



//==== FUN_0001ee08 @ 0001ee08 size=68

void FUN_0001ee08(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = org_genivi_node_startup_controller1_node_startup_controller_proxy_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_datalist_clear(*(undefined4 *)(iVar2 + 0x10));
  iVar2 = g_type_check_class_cast(DAT_0003ff54,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_proxy_new @ 0001ee50 size=156

void org_genivi_node_startup_controller1_node_startup_controller_proxy_new
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  uVar1 = org_genivi_node_startup_controller1_node_startup_controller_proxy_get_type();
  g_async_initable_new_async
            (uVar1,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-connection",
             param_1,"g-object-path",param_4,"g-interface-name",
             "org.genivi.NodeStartupController1.NodeStartupController",0);
  return;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_proxy_new_finish @ 0001ef04 size=96

undefined4
org_genivi_node_startup_controller1_node_startup_controller_proxy_new_finish
          (undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_async_result_get_source_object();
  uVar2 = g_async_initable_get_type();
  uVar2 = g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_async_initable_new_finish(uVar2,param_1,param_2);
  g_object_unref(uVar1);
  if (iVar3 == 0) {
    return 0;
  }
  uVar1 = org_genivi_node_startup_controller1_node_startup_controller_get_type();
  uVar1 = g_type_check_instance_cast(iVar3,uVar1);
  return uVar1;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_proxy_new_sync @ 0001ef64 size=176

void org_genivi_node_startup_controller1_node_startup_controller_proxy_new_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = org_genivi_node_startup_controller1_node_startup_controller_proxy_get_type();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-connection",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "org.genivi.NodeStartupController1.NodeStartupController",0);
  if (iVar2 == 0) {
    return;
  }
  uVar1 = org_genivi_node_startup_controller1_node_startup_controller_get_type();
  g_type_check_instance_cast(iVar2,uVar1);
  return;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_proxy_new_for_bus @ 0001f02c size=156

void org_genivi_node_startup_controller1_node_startup_controller_proxy_new_for_bus
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  uVar1 = org_genivi_node_startup_controller1_node_startup_controller_proxy_get_type();
  g_async_initable_new_async
            (uVar1,0,param_5,param_6,param_7,"g-flags",param_2,"g-name",param_3,"g-bus-type",param_1
             ,"g-object-path",param_4,"g-interface-name",
             "org.genivi.NodeStartupController1.NodeStartupController",0);
  return;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_proxy_new_for_bus_finish @ 0001f0e0 size=96

undefined4
org_genivi_node_startup_controller1_node_startup_controller_proxy_new_for_bus_finish
          (undefined4 param_1,undefined4 param_2)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  
  uVar1 = g_async_result_get_source_object();
  uVar2 = g_async_initable_get_type();
  uVar2 = g_type_check_instance_cast(uVar1,uVar2);
  iVar3 = g_async_initable_new_finish(uVar2,param_1,param_2);
  g_object_unref(uVar1);
  if (iVar3 == 0) {
    return 0;
  }
  uVar1 = org_genivi_node_startup_controller1_node_startup_controller_get_type();
  uVar1 = g_type_check_instance_cast(iVar3,uVar1);
  return uVar1;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_proxy_new_for_bus_sync @ 0001f140 size=176

void org_genivi_node_startup_controller1_node_startup_controller_proxy_new_for_bus_sync
               (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined4 param_6)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = org_genivi_node_startup_controller1_node_startup_controller_proxy_get_type();
  iVar2 = g_initable_new(uVar1,param_5,param_6,"g-flags",param_2,"g-name",param_3,"g-bus-type",
                         param_1,"g-object-path",param_4,"g-interface-name",
                         "org.genivi.NodeStartupController1.NodeStartupController",0);
  if (iVar2 == 0) {
    return;
  }
  uVar1 = org_genivi_node_startup_controller1_node_startup_controller_get_type();
  g_type_check_instance_cast(iVar2,uVar1);
  return;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_skeleton_get_type @ 0001f208 size=196

int org_genivi_node_startup_controller1_node_startup_controller_skeleton_get_type(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined *local_1c;
  int local_18;
  int local_14;
  
  DataMemoryBarrier(0xf);
  iVar4 = DAT_0003ff64;
  if (DAT_0003ff64 == 0) {
    iVar1 = g_once_init_enter(&DAT_0003ff64);
    if (iVar1 != 0) {
      uVar2 = g_dbus_interface_skeleton_get_type();
      uVar3 = g_intern_static_string("OrgGeniviNodeStartupController1NodeStartupControllerSkeleton")
      ;
      uVar2 = g_type_register_static_simple(uVar2,uVar3,0x98,FUN_0001e464,0x14,FUN_0001f2e4,0);
      local_1c = &DAT_0001e2b4;
      local_18 = iVar4;
      local_14 = iVar4;
      uVar3 = org_genivi_node_startup_controller1_node_startup_controller_get_type();
      g_type_add_interface_static(uVar2,uVar3,&local_1c);
      g_once_init_leave(&DAT_0003ff64,uVar2);
    }
  }
  return DAT_0003ff64;
}



//==== FUN_0001f2e4 @ 0001f2e4 size=80

void FUN_0001f2e4(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = org_genivi_node_startup_controller1_node_startup_controller_skeleton_get_type();
  iVar2 = g_type_instance_get_private(param_1,uVar1);
  *(int *)(param_1 + 0x10) = iVar2;
  uVar1 = (*g_thread_functions_for_glib_use)();
  iVar3 = *(int *)(param_1 + 0x10);
  *(undefined4 *)(iVar2 + 0x10) = uVar1;
  uVar1 = g_main_context_get_thread_default();
  *(undefined4 *)(iVar3 + 0xc) = uVar1;
  return;
}



//==== FUN_0001f33c @ 0001f33c size=276

char * FUN_0001f33c(void)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  char *pcVar5;
  undefined4 in_stack_00000000;
  undefined4 in_stack_00000004;
  undefined4 in_stack_00000008;
  undefined4 in_stack_0000000c;
  undefined4 local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  undefined4 local_20;
  undefined4 local_1c;
  
  uVar1 = org_genivi_node_startup_controller1_node_startup_controller_skeleton_get_type();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_0000000c,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_0003f2ac,in_stack_00000000);
  if (iVar3 == 0) {
    pcVar5 = "info != NULL";
    g_assertion_message_expr
              (0,"../src/generated/NodeStartupController/NodeStartupController.c",0x4b8,
               "_org_genivi_node_startup_controller1_node_startup_controller_skeleton_handle_set_property"
               ,"info != NULL");
  }
  else {
    iVar4 = g_object_class_find_property(*puVar2,*(undefined4 *)(iVar3 + 0x14));
    pcVar5 = (char *)0x0;
    if (iVar4 != 0) {
      if (*(int *)(iVar3 + 0x18) == 0) {
        g_dbus_gvariant_to_gvalue(in_stack_00000004,&local_30);
      }
      else {
        g_value_set_variant(&local_30,in_stack_00000004);
      }
      uVar1 = g_type_check_instance_cast(puVar2,0x50);
      g_object_set_property(uVar1,*(undefined4 *)(iVar3 + 0x14),&local_30);
      g_value_unset(&local_30);
      return (char *)0x1;
    }
  }
  uVar1 = g_dbus_error_quark();
  g_set_error(in_stack_00000008,uVar1,0x10,"No property with name %s",in_stack_00000000);
  return pcVar5;
}



//==== FUN_0001f464 @ 0001f464 size=276

char * FUN_0001f464(void)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  char *pcVar5;
  undefined4 in_stack_00000000;
  undefined4 in_stack_00000004;
  undefined4 in_stack_00000008;
  undefined4 local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  undefined4 local_20;
  undefined4 local_1c;
  
  uVar1 = org_genivi_node_startup_controller1_node_startup_controller_skeleton_get_type();
  puVar2 = (undefined4 *)g_type_check_instance_cast(in_stack_00000008,uVar1);
  local_30 = 0;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  iVar3 = g_dbus_interface_info_lookup_property(&DAT_0003f2ac,in_stack_00000000);
  if (iVar3 == 0) {
    in_stack_00000000 = 0x12764;
    pcVar5 = "info != NULL";
    g_assertion_message_expr
              (0,"../src/generated/NodeStartupController/NodeStartupController.c",0x496,
               "_org_genivi_node_startup_controller1_node_startup_controller_skeleton_handle_get_property"
               ,"info != NULL");
  }
  else {
    iVar4 = g_object_class_find_property(*puVar2,*(undefined4 *)(iVar3 + 0x14));
    pcVar5 = (char *)0x0;
    if (iVar4 != 0) {
      g_value_init(&local_30,*(undefined4 *)(iVar4 + 0xc));
      uVar1 = g_type_check_instance_cast(puVar2,0x50);
      g_object_get_property(uVar1,*(undefined4 *)(iVar3 + 0x14),&local_30);
      uVar1 = g_variant_type_checked_(*(undefined4 *)(iVar3 + 8));
      pcVar5 = (char *)g_dbus_gvalue_to_gvariant(&local_30,uVar1);
      g_value_unset(&local_30);
      return pcVar5;
    }
  }
  uVar1 = g_dbus_error_quark();
  g_set_error(in_stack_00000004,uVar1,0x10,"No property with name %s",in_stack_00000000);
  return pcVar5;
}



//==== FUN_0001f58c @ 0001f58c size=628

void FUN_0001f58c(void)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  undefined4 uVar5;
  int iVar6;
  undefined4 in_r3;
  int iVar7;
  int iVar8;
  undefined4 in_stack_00000000;
  undefined4 in_stack_00000004;
  undefined4 in_stack_00000008;
  undefined4 in_stack_0000000c;
  undefined1 auStack_d8 [64];
  undefined4 uStack_98;
  undefined4 uStack_94;
  char *local_90;
  undefined4 local_8c;
  undefined4 local_84;
  undefined4 local_80;
  undefined4 local_7c;
  undefined4 local_78;
  undefined4 local_74;
  undefined4 local_70;
  undefined4 local_6c;
  undefined1 auStack_68 [68];
  
  local_84 = in_r3;
  uVar1 = org_genivi_node_startup_controller1_node_startup_controller_skeleton_get_type();
  uVar1 = g_type_check_instance_cast(in_stack_0000000c,uVar1);
  local_80 = 0;
  local_7c = 0;
  local_78 = 0;
  local_74 = 0;
  local_70 = 0;
  local_6c = 0;
  iVar2 = g_dbus_method_invocation_get_method_info(in_stack_00000008);
  if (iVar2 == 0) {
    local_90 = "info != NULL";
    uVar1 = g_assertion_message_expr
                      (0,"../src/generated/NodeStartupController/NodeStartupController.c",0x45b,
                       "_org_genivi_node_startup_controller1_node_startup_controller_skeleton_handle_method_call"
                      );
    uStack_94 = 0x1f7f0;
    uStack_98 = in_stack_0000000c;
    uVar5 = org_genivi_node_startup_controller1_node_startup_controller_skeleton_get_type();
    g_type_check_instance_cast(uVar1,uVar5);
    uVar1 = g_variant_type_checked_("a{sv}");
    g_variant_builder_init(auStack_d8,uVar1);
    g_variant_builder_end(auStack_d8);
    return;
  }
  iVar3 = g_variant_n_children(in_stack_00000004);
  if (*(int *)(iVar2 + 0x18) == 0) {
    iVar3 = iVar3 + 2;
    iVar8 = 2;
  }
  else {
    iVar8 = 3;
    iVar3 = iVar3 + 3;
  }
  iVar4 = g_malloc0_n(iVar3,0x18);
  uVar5 = org_genivi_node_startup_controller1_node_startup_controller_get_type();
  g_value_init(iVar4,uVar5);
  g_value_set_object(iVar4,uVar1);
  uVar1 = g_dbus_method_invocation_get_type();
  g_value_init(iVar4 + 0x18,uVar1);
  g_value_set_object(iVar4 + 0x18,in_stack_00000008);
  if (*(int *)(iVar2 + 0x18) == 0) {
    iVar7 = 2;
  }
  else {
    uVar1 = g_unix_fd_list_get_type();
    iVar7 = 3;
    g_value_init(iVar4 + 0x30,uVar1);
    g_dbus_method_invocation_get_message(in_stack_00000008);
    uVar1 = g_dbus_message_get_unix_fd_list();
    g_value_set_object(iVar4 + 0x30,uVar1);
  }
  g_variant_iter_init(auStack_68,in_stack_00000004);
  iVar8 = (iVar7 - iVar8) * 4;
  iVar7 = iVar4 + iVar7 * 0x18;
  while (iVar6 = g_variant_iter_next_value(auStack_68), iVar6 != 0) {
    if (*(int *)(*(int *)(*(int *)(iVar2 + 8) + iVar8) + 0x10) == 0) {
      g_dbus_gvariant_to_gvalue(iVar6,iVar7);
    }
    else {
      g_value_init(iVar7,0x54);
      g_value_set_variant(iVar7,iVar6);
    }
    iVar7 = iVar7 + 0x18;
    g_variant_unref(iVar6);
    iVar8 = iVar8 + 4;
  }
  uVar1 = g_signal_lookup(*(undefined4 *)(iVar2 + 0x14),uVar5);
  g_value_init(&local_80,0x14);
  g_signal_emitv(iVar4,uVar1,0,&local_80);
  iVar2 = g_value_get_boolean(&local_80);
  if (iVar2 == 0) {
    uVar1 = g_dbus_error_quark();
    local_90 = (char *)in_stack_00000000;
    local_8c = local_84;
    g_dbus_method_invocation_return_error
              (in_stack_00000008,uVar1,0x13,"Method %s is not implemented on interface %s");
  }
  g_value_unset(&local_80);
  if (iVar3 != 0) {
    iVar8 = 0;
    iVar2 = iVar4;
    do {
      iVar8 = iVar8 + 1;
      g_value_unset(iVar2);
      iVar2 = iVar2 + 0x18;
    } while (iVar8 != iVar3);
  }
  g_free(iVar4);
  return;
}



//==== FUN_0001f800 @ 0001f800 size=68

void FUN_0001f800(undefined4 param_1)

{
  undefined4 uVar1;
  undefined1 auStack_48 [64];
  
  uVar1 = org_genivi_node_startup_controller1_node_startup_controller_skeleton_get_type();
  g_type_check_instance_cast(param_1,uVar1);
  uVar1 = g_variant_type_checked_("a{sv}");
  g_variant_builder_init(auStack_48,uVar1);
  g_variant_builder_end(auStack_48);
  return;
}



//==== FUN_0001f848 @ 0001f848 size=168

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0001f848(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  uVar1 = org_genivi_node_startup_controller1_node_startup_controller_skeleton_get_type();
  iVar2 = g_type_check_instance_cast(param_1,uVar1);
  g_list_free_full(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 4),&LAB_0001e448);
  iVar3 = *(int *)(iVar2 + 0x10);
  if (*(int *)(iVar3 + 8) != 0) {
    g_source_destroy();
    iVar3 = *(int *)(iVar2 + 0x10);
  }
  g_main_context_unref(*(undefined4 *)(iVar3 + 0xc));
  if (g_threads_got_initialized != 0) {
    (*_g_object_unref)(*(undefined4 *)(*(int *)(iVar2 + 0x10) + 0x10));
  }
  iVar2 = g_type_check_class_cast(DAT_0003ff58,0x50);
  (**(code **)(iVar2 + 0x18))(param_1);
  return;
}



//==== org_genivi_node_startup_controller1_node_startup_controller_skeleton_new @ 0001f904 size=40

void org_genivi_node_startup_controller1_node_startup_controller_skeleton_new(void)

{
  undefined4 uVar1;
  undefined4 uVar2;
  
  uVar1 = org_genivi_node_startup_controller1_node_startup_controller_skeleton_get_type();
  uVar1 = g_object_new(uVar1,0);
  uVar2 = org_genivi_node_startup_controller1_node_startup_controller_get_type();
  g_type_check_instance_cast(uVar1,uVar2);
  return;
}



//==== FUN_0001f92c @ 0001f92c size=404

void FUN_0001f92c(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  undefined1 auStack_830 [2076];
  
  uVar1 = 0x54c4;
  if (param_1 != 4) {
    uVar1 = 0x2db4;
  }
  DAT_0003ff68 = g_timeout_source_new(uVar1);
  if ((DAT_0003ff68 == 0) || (LcGMLTreadContext == 0)) {
    if ((myDltLcContext._8_4_ != 0) &&
       (('\x01' < *(char *)myDltLcContext._8_4_ &&
        (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_830,2), 0 < iVar2)))) {
      dlt_user_log_write_string(auStack_830,"LC : timerFastShutdown start error ");
      dlt_user_log_write_finish(auStack_830);
      return;
    }
  }
  else {
    g_source_set_callback(DAT_0003ff68,FUN_00026f90,param_1,0);
    iVar2 = g_source_is_destroyed(DAT_0003ff68);
    if (iVar2 == 1) {
      if (((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) &&
         (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_830,2), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_830,"LC : timerFastShutdown source already destroyed ");
        dlt_user_log_write_finish(auStack_830);
        return;
      }
    }
    else {
      iVar2 = g_source_attach(DAT_0003ff68,LcGMLTreadContext);
      if (iVar2 == 0) {
        if (((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) &&
           (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_830,2), 0 < iVar2)) {
          dlt_user_log_write_string
                    (auStack_830,
                     "LC : timerFastShutdown source was not attached to  LcGMLTreadContext");
          dlt_user_log_write_finish(auStack_830);
        }
      }
    }
  }
  return;
}



//==== FUN_0001fae0 @ 0001fae0 size=368

undefined4 FUN_0001fae0(int param_1)

{
  int iVar1;
  undefined4 uVar2;
  undefined1 auStack_828 [2072];
  
  if (LC_TIMEOUTNSMSHUTDOWN < 0x65) {
    if (((myDltLcContext._8_4_ != 0) && ('\x02' < *(char *)myDltLcContext._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,3), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"LC: LcShutdownTimerCb: Shutdown time expired ");
      dlt_user_log_write_finish(auStack_828);
    }
    pthread_mutex_lock((pthread_mutex_t *)lcTimerSourceMutex);
    if (param_1 != 0) {
      g_source_destroy(param_1);
      g_source_unref(param_1);
    }
    uVar2 = 0;
    pthread_mutex_unlock((pthread_mutex_t *)lcTimerSourceMutex);
  }
  else {
    uVar2 = 1;
    LC_TIMEOUTNSMSHUTDOWN = LC_TIMEOUTNSMSHUTDOWN - 100;
  }
  if (DAT_0003ff6c != 1) {
    LC_TIMEOUT30S_SHUTDOWN = LC_TIMEOUT30S_SHUTDOWN + -100;
    if (LC_TIMEOUT30S_SHUTDOWN < 1) {
      if (((myDltLcContext._8_4_ != 0) && ('\x02' < *(char *)myDltLcContext._8_4_)) &&
         (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,3), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_828,"LC: LcShutdownTimerCb: 30s Shutdown time expired ");
        dlt_user_log_write_finish(auStack_828);
      }
      DAT_0003ff6c = 1;
      return uVar2;
    }
  }
  return uVar2;
}



//==== FUN_0001fdc0 @ 0001fdc0 size=196

undefined4 FUN_0001fdc0(undefined4 param_1)

{
  int iVar1;
  undefined1 auStack_828 [2072];
  
  if (((myDltLcContext._8_4_ != 0) && ('\x02' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,3), 0 < iVar1)) {
    dlt_user_log_write_string
              (auStack_828,"LC: LcTimeOutRemountScriptCb: Remount timeout reached for state");
    dlt_user_log_write_uint32(auStack_828,param_1);
    dlt_user_log_write_finish(auStack_828);
  }
  pthread_mutex_lock((pthread_mutex_t *)lcTimerSourceMutex);
  if (DAT_0003ff74 != 0) {
    g_source_destroy();
    g_source_unref(DAT_0003ff74);
    DAT_0003ff74 = 0;
  }
  pthread_mutex_unlock((pthread_mutex_t *)lcTimerSourceMutex);
  return 0;
}



//==== FUN_0001fe98 @ 0001fe98 size=320

undefined4 FUN_0001fe98(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  pthread_t pVar3;
  undefined1 auStack_830 [2076];
  
  if (((myDltLcContext._8_4_ != 0) && ('\x02' < *(char *)myDltLcContext._8_4_)) &&
     (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_830,3), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_830,"LC: LcTimeOutAppShutdown called from thread : ");
    pVar3 = pthread_self();
    dlt_user_log_write_uint32(auStack_830,pVar3);
    dlt_user_log_write_finish(auStack_830);
  }
  RiC_Create_AppInShutdown_ev();
  uVar1 = RiCReactive_getEvent();
  iVar2 = RiCReactive_gen(itsLifecycleManagerT,uVar1,0);
  if (((iVar2 == 0) && (myDltLcContext._8_4_ != 0)) &&
     (('\x01' < *(char *)myDltLcContext._8_4_ &&
      (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_830,2), 0 < iVar2)))) {
    dlt_user_log_write_string(auStack_830,"LC: LcTimeOutAppShutdown not used by StM ");
    uVar1 = RiCReactive_getState(itsLifecycleManagerT);
    dlt_user_log_write_int32(auStack_830,uVar1);
    dlt_user_log_write_finish(auStack_830);
  }
  pthread_mutex_lock((pthread_mutex_t *)lcTimerSourceMutex);
  if (param_1 != 0) {
    g_source_destroy(param_1);
    g_source_unref(param_1);
  }
  pthread_mutex_unlock((pthread_mutex_t *)lcTimerSourceMutex);
  return 0;
}



//==== FUN_0001fff0 @ 0001fff0 size=184

undefined4 FUN_0001fff0(int param_1)

{
  int iVar1;
  pthread_t pVar2;
  undefined1 auStack_828 [2072];
  
  if (((myDltLcContext._8_4_ != 0) && ('\x02' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,3), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"LC: LcTimeOutAppManagerAck called from thread : ");
    pVar2 = pthread_self();
    dlt_user_log_write_uint32(auStack_828,pVar2);
    dlt_user_log_write_finish(auStack_828);
  }
  pthread_mutex_lock((pthread_mutex_t *)lcTimerSourceMutex);
  if (param_1 != 0) {
    g_source_destroy(param_1);
    g_source_unref(param_1);
  }
  pthread_mutex_unlock((pthread_mutex_t *)lcTimerSourceMutex);
  return 0;
}



//==== FUN_000200b8 @ 000200b8 size=324

undefined4 FUN_000200b8(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  pthread_t pVar3;
  undefined1 auStack_830 [2076];
  
  if (((myDltLcContext._8_4_ != 0) && ('\x02' < *(char *)myDltLcContext._8_4_)) &&
     (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_830,3), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_830,"LC: LcTimeOutNSMShutdownCb called from thread : ");
    pVar3 = pthread_self();
    dlt_user_log_write_uint32(auStack_830,pVar3);
    dlt_user_log_write_finish(auStack_830);
  }
  RiC_Create_NsmInShutdown_ev();
  uVar1 = RiCReactive_getEvent();
  iVar2 = RiCReactive_gen(itsLifecycleManagerT,uVar1,0);
  if (((iVar2 == 0) && (myDltLcContext._8_4_ != 0)) &&
     (('\x02' < *(char *)myDltLcContext._8_4_ &&
      (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_830,3), 0 < iVar2)))) {
    dlt_user_log_write_string(auStack_830,"LC: NsmInShutdown_ev not used by StM ");
    uVar1 = RiCReactive_getState(itsLifecycleManagerT);
    dlt_user_log_write_int32(auStack_830,uVar1);
    dlt_user_log_write_finish(auStack_830);
  }
  pthread_mutex_lock((pthread_mutex_t *)lcTimerSourceMutex);
  if (param_1 != 0) {
    g_source_destroy(param_1);
    g_source_unref(param_1);
  }
  pthread_mutex_unlock((pthread_mutex_t *)lcTimerSourceMutex);
  return 0;
}



//==== FUN_00020214 @ 00020214 size=320

undefined4 FUN_00020214(int param_1)

{
  undefined4 uVar1;
  int iVar2;
  pthread_t pVar3;
  undefined1 auStack_830 [2076];
  
  if (((myDltLcContext._8_4_ != 0) && ('\x02' < *(char *)myDltLcContext._8_4_)) &&
     (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_830,3), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_830,"LC: LcTimeOutFullOp called from thread : ");
    pVar3 = pthread_self();
    dlt_user_log_write_uint32(auStack_830,pVar3);
    dlt_user_log_write_finish(auStack_830);
  }
  RiC_Create_fullOperational_ev();
  uVar1 = RiCReactive_getEvent();
  iVar2 = RiCReactive_gen(itsLifecycleManagerT,uVar1,0);
  if (((iVar2 == 0) && (myDltLcContext._8_4_ != 0)) &&
     (('\x01' < *(char *)myDltLcContext._8_4_ &&
      (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_830,2), 0 < iVar2)))) {
    dlt_user_log_write_string(auStack_830,"LC: LcTimeOutFullOp not used by StM ");
    uVar1 = RiCReactive_getState(itsLifecycleManagerT);
    dlt_user_log_write_int32(auStack_830,uVar1);
    dlt_user_log_write_finish(auStack_830);
  }
  pthread_mutex_lock((pthread_mutex_t *)lcTimerSourceMutex);
  if (param_1 != 0) {
    g_source_destroy(param_1);
    g_source_unref(param_1);
  }
  pthread_mutex_unlock((pthread_mutex_t *)lcTimerSourceMutex);
  return 0;
}



//==== FUN_00020410 @ 00020410 size=268

undefined4 FUN_00020410(void)

{
  undefined4 uVar1;
  int iVar2;
  pthread_t pVar3;
  undefined1 auStack_828 [2072];
  
  if (((myDltLcContext._8_4_ != 0) && ('\x02' < *(char *)myDltLcContext._8_4_)) &&
     (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_828,3), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_828,"LC: LcTimeOutLUCStore called from thread : ");
    pVar3 = pthread_self();
    dlt_user_log_write_uint32(auStack_828,pVar3);
    dlt_user_log_write_finish(auStack_828);
  }
  RiC_Create_LUCStored_ev();
  uVar1 = RiCReactive_getEvent();
  iVar2 = RiCReactive_gen(itsLifecycleManagerT,uVar1,0);
  if (((iVar2 == 0) && (myDltLcContext._8_4_ != 0)) &&
     (('\x01' < *(char *)myDltLcContext._8_4_ &&
      (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_828,2), 0 < iVar2)))) {
    dlt_user_log_write_string(auStack_828,"LC: LcStoreLUC event not used by StM ");
    uVar1 = RiCReactive_getState(itsLifecycleManagerT);
    dlt_user_log_write_int32(auStack_828,uVar1);
    dlt_user_log_write_finish(auStack_828);
  }
  return 0;
}



//==== FUN_00020530 @ 00020530 size=528

undefined4 FUN_00020530(undefined4 param_1)

{
  undefined4 uVar1;
  int iVar2;
  undefined1 auStack_830 [2076];
  
  pthread_mutex_lock((pthread_mutex_t *)lcTimerSourceMutex);
  if (DAT_0003ff7c != 0) {
    g_source_destroy();
    g_source_unref(DAT_0003ff7c);
    DAT_0003ff7c = 0;
  }
  pthread_mutex_unlock((pthread_mutex_t *)lcTimerSourceMutex);
  LcSetNotifySubState(6);
  if (((myDltLcContext._8_4_ != 0) && ('\x02' < *(char *)myDltLcContext._8_4_)) &&
     (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_830,3), 0 < iVar2)) {
    dlt_user_log_write_string
              (auStack_830,"LC: LcTimeOutNotifyStateCb: Timeout reached for sub-state: ");
    dlt_user_log_write_uint32(auStack_830,param_1);
    dlt_user_log_write_finish(auStack_830);
  }
  switch(param_1) {
  case 0:
    break;
  case 1:
    break;
  case 2:
    break;
  case 3:
    goto LAB_000205d4;
  case 4:
    goto LAB_000205d4;
  case 5:
LAB_000205d4:
    if (myDltLcContext._8_4_ == 0) {
      return 0;
    }
    if (*(char *)myDltLcContext._8_4_ < '\x02') {
      return 0;
    }
    iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
    if (iVar2 < 1) {
      return 0;
    }
    dlt_user_log_write_string(auStack_830,"LC: UMOUNT script timed out");
    dlt_user_log_write_finish(auStack_830);
    return 0;
  default:
    if (myDltLcContext._8_4_ == 0) {
      return 0;
    }
    if (*(char *)myDltLcContext._8_4_ < '\x02') {
      return 0;
    }
    iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
    if (iVar2 < 1) {
      return 0;
    }
    dlt_user_log_write_string
              (auStack_830,
               "LC: LcTimeOutNotifyStateCb incorrect Shutdown State passed through user_data");
    dlt_user_log_write_finish(auStack_830);
    return 0;
  }
  RiC_Create_stateNotified_ev();
  uVar1 = RiCReactive_getEvent();
  iVar2 = RiCReactive_gen(itsLifecycleManagerT,uVar1,0);
  if (((iVar2 == 0) && (myDltLcContext._8_4_ != 0)) &&
     (('\x01' < *(char *)myDltLcContext._8_4_ &&
      (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_830,2), 0 < iVar2)))) {
    dlt_user_log_write_string
              (auStack_830,"LC: LcTimeOutNotifyStateCb: stateNotified_ev event not used by StM ");
    uVar1 = RiCReactive_getState(itsLifecycleManagerT);
    dlt_user_log_write_int32(auStack_830,uVar1);
    dlt_user_log_write_finish(auStack_830);
  }
  return 0;
}



//==== FUN_00020764 @ 00020764 size=972

undefined4 FUN_00020764(void)

{
  int iVar1;
  int iVar2;
  undefined1 auStack_840 [2076];
  
  iVar1 = LcGetCurrentAppModeState();
  if (iVar1 == 4) {
    if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar1)) {
      dlt_user_log_write_string
                (auStack_840,
                 "LC: LcThread_StoreSwlPhase1Time: Storing time into /opt/time_swl_phase1");
      dlt_user_log_write_finish(auStack_840);
    }
    iVar1 = system("/bin/date -u +\"%Y%m%d%H%M\" > /opt/time_swl_phase1");
    if (-1 < iVar1) {
      return 0;
    }
    if (myDltLcContext._8_4_ == 0) {
      return 0;
    }
    if (*(char *)myDltLcContext._8_4_ < '\x02') {
      return 0;
    }
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_840,2);
    if (iVar1 < 1) {
      return 0;
    }
    dlt_user_log_write_string
              (auStack_840,"LC: LcThread_StoreSwlPhase1Time: Storing time script was not executed");
    dlt_user_log_write_finish(auStack_840);
    return 0;
  }
  if (iVar1 != 5) {
    return 0;
  }
  while (iVar1 = open("/opt/time_swl_phase1",2), iVar1 == -1) {
    if (((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_840,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_840,"LC: Error opening SWLR Time file");
      dlt_user_log_write_finish(auStack_840);
    }
    sleep(2);
  }
  if (((myDltLcContext._8_4_ == 0) || (*(char *)myDltLcContext._8_4_ < '\x04')) ||
     (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), iVar2 < 1)) {
    iVar1 = close(iVar1);
  }
  else {
    dlt_user_log_write_string(auStack_840,"LC: SWLR Time file exists");
    dlt_user_log_write_finish(auStack_840);
    iVar1 = close(iVar1);
  }
  if (iVar1 < 0) {
    if (((char *)myDltLcContext._8_4_ == (char *)0x0) || (*(char *)myDltLcContext._8_4_ < '\x02'))
    goto LAB_000207fc;
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_840,2);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_840,"LC: Error closing SWLR Time file");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar1)) {
    dlt_user_log_write_string
              (auStack_840,"LC: LcThread_StoreSwlPhase1Time: Restoring time from SWL Phase1");
    dlt_user_log_write_finish(auStack_840);
  }
LAB_000207fc:
  iVar1 = system("/bin/date --set=`cat /opt/time_swl_phase1`");
  if (((iVar1 < 0) && (myDltLcContext._8_4_ != 0)) &&
     (('\x01' < *(char *)myDltLcContext._8_4_ &&
      (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_840,2), 0 < iVar1)))) {
    dlt_user_log_write_string
              (auStack_840,"LC: LcThread_StoreSwlPhase1Time: Restoring time script was not executed"
              );
    dlt_user_log_write_finish(auStack_840);
  }
  while( true ) {
    if (DAT_0003ff80 != '\0') {
      return 0;
    }
    if (DAT_0003ff84 != 0) break;
    if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar1)) {
      dlt_user_log_write_string
                (auStack_840,
                 "LC: LcThread_StoreSwlPhase1Time: Storing time into /opt/time_swl_phase1");
      dlt_user_log_write_finish(auStack_840);
    }
    iVar1 = system("/bin/date -u +\"%Y%m%d%H%M\" > /opt/time_swl_phase1");
    if ((((iVar1 < 0) && (myDltLcContext._8_4_ != 0)) && ('\x01' < *(char *)myDltLcContext._8_4_))
       && (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_840,2), 0 < iVar1)) {
      dlt_user_log_write_string
                (auStack_840,"LC: LcThread_StoreSwlPhase1Time: Storing time script was not executed"
                );
      dlt_user_log_write_finish(auStack_840);
    }
    sleep(0x3c);
  }
  DAT_0003ff80 = 1;
  return 0;
}



//==== FUN_00020bf0 @ 00020bf0 size=192

void FUN_00020bf0(int param_1)

{
  int iVar1;
  undefined1 auStack_820 [2072];
  
  if ((param_1 + 1U < 6) && ((1 << (param_1 + 1U & 0xff) & 0x27U) != 0)) {
    DAT_0003fed0 = param_1;
  }
  if (myDltLcContext._8_4_ == 0) {
    return;
  }
  if (*(char *)myDltLcContext._8_4_ < '\x03') {
    return;
  }
  iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_820,3);
  if (0 < iVar1) {
    dlt_user_log_write_string(auStack_820,"LC: lastLvdsCommand set to:  ");
    dlt_user_log_write_int32(auStack_820,DAT_0003fed0);
    dlt_user_log_write_finish(auStack_820);
  }
  return;
}



//==== FUN_00020e50 @ 00020e50 size=196

void FUN_00020e50(void)

{
  undefined4 uVar1;
  int iVar2;
  undefined1 auStack_828 [2080];
  
  RiC_Create_LUCStored_ev();
  uVar1 = RiCReactive_getEvent();
  iVar2 = RiCReactive_gen(itsLifecycleManagerT,uVar1,0);
  if (iVar2 != 0) {
    return;
  }
  if (myDltLcContext._8_4_ == 0) {
    return;
  }
  if (*(char *)myDltLcContext._8_4_ < '\x02') {
    return;
  }
  iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_828,2);
  if (0 < iVar2) {
    dlt_user_log_write_string(auStack_828,"LC: LcStoreLUC one event not used by StM ");
    uVar1 = RiCReactive_getState(itsLifecycleManagerT);
    dlt_user_log_write_int32(auStack_828,uVar1);
    dlt_user_log_write_finish(auStack_828);
  }
  return;
}



//==== FUN_0002111c @ 0002111c size=416

void FUN_0002111c(undefined4 param_1,undefined4 param_2,int param_3,int param_4)

{
  int iVar1;
  int iVar2;
  pthread_t pVar3;
  undefined4 uVar4;
  char *pcVar5;
  int iVar6;
  char *in_r12;
  undefined1 local_834 [4];
  undefined1 auStack_830 [2072];
  
  iVar6 = *(int *)(param_4 + 0x21128 + param_3);
  if ((*(char **)(iVar6 + 8) != in_r12) && ('\x03' < **(char **)(iVar6 + 8))) {
    iVar1 = dlt_user_log_write_start(iVar6,auStack_830,4);
    if (0 < iVar1) {
      dlt_user_log_write_string
                (auStack_830,"LC: nsc_finish_lucregistration_cb called from thread : ");
      pVar3 = pthread_self();
      dlt_user_log_write_uint32(auStack_830,pVar3);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  iVar1 = org_genivi_node_startup_controller1_node_startup_controller_call_finish_lucregistration_finish
                    (param_1,param_2,local_834);
  if (in_r12 != (char *)0x0) {
    if ((*(char **)(iVar6 + 8) != (char *)0x0) && ('\x01' < **(char **)(iVar6 + 8))) {
      iVar2 = dlt_user_log_write_start(iVar6,auStack_830,2);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_830,"LC: nsc_call_finish_lucregistration_cb : errcd");
        uVar4 = 0;
        if (in_r12 != (char *)0x0) {
          uVar4 = *(undefined4 *)(in_r12 + 4);
        }
        dlt_user_log_write_int(auStack_830,uVar4);
        if (in_r12 == (char *)0x0) {
          pcVar5 = "(null)";
        }
        else {
          pcVar5 = *(char **)(in_r12 + 8);
        }
        dlt_user_log_write_string(auStack_830,pcVar5);
        dlt_user_log_write_finish(auStack_830);
      }
    }
    g_clear_error(local_834);
  }
  if (((iVar1 != 0) && (*(char **)(iVar6 + 8) != (char *)0x0)) && ('\x03' < **(char **)(iVar6 + 8)))
  {
    iVar6 = dlt_user_log_write_start(iVar6,auStack_830,4);
    if (0 < iVar6) {
      dlt_user_log_write_string
                (auStack_830,
                 "LC: nsc_call_finish_lucregistration_cb : finish LUC registration [ OK ]");
      dlt_user_log_write_finish(auStack_830);
      FUN_00020e50();
      return;
    }
  }
  FUN_00020e50();
  return;
}



//==== LcInitRtpCom @ 00021344 size=196

undefined4 LcInitRtpCom(void)

{
  int iVar1;
  undefined4 uVar2;
  pthread_t local_82c;
  undefined1 auStack_828 [2076];
  
  local_82c = 0;
  iVar1 = pthread_create(&local_82c,(pthread_attr_t *)0x0,FUN_00024b5c,(void *)0x0);
  if (iVar1 == 0) {
    uVar2 = 1;
  }
  else {
    if (myDltLcContext._8_4_ != 0) {
      if (*(char *)myDltLcContext._8_4_ < '\x02') {
        return 0;
      }
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_828,"LC: Thread create failed: ");
        dlt_user_log_write_int32(auStack_828,local_82c);
        dlt_user_log_write_string(auStack_828,"!!");
        dlt_user_log_write_finish(auStack_828);
      }
    }
    uVar2 = 0;
  }
  return uVar2;
}



//==== LcSEMUpdateParameter @ 0002141c size=248

void LcSEMUpdateParameter(uint param_1,int param_2)

{
  int iVar1;
  bool bVar2;
  undefined1 auStack_828 [2076];
  
  bVar2 = DAT_0003ff78 != 0;
  (&DAT_0003fef4)[param_1 * 2] = param_2;
  if (bVar2) {
    if (param_2 != 0 && param_1 < 8) {
      SEM_SetParameterData((&DAT_0003fef0)[param_1 * 2]);
      return;
    }
    if ((myDltLcContext._8_4_ != 0) && ('\x02' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,3);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_828,"LC: LcSEMUpdateParameter input parameters out of range");
        dlt_user_log_write_uint32(auStack_828,param_1);
        dlt_user_log_write_finish(auStack_828);
      }
      return;
    }
  }
  return;
}



//==== FUN_000214b4 @ 000214b4 size=596

void FUN_000214b4(undefined4 param_1,uint param_2)

{
  int iVar1;
  int iVar2;
  char *pcVar3;
  char local_a38 [4];
  char acStack_a34 [4];
  char acStack_a30 [4];
  uint local_a2c;
  undefined3 local_a28;
  char cStack_a25;
  undefined1 local_a24;
  char local_938 [4];
  char acStack_934 [4];
  char acStack_930 [4];
  char acStack_92c [4];
  undefined1 local_928;
  undefined4 local_838;
  uint local_834;
  undefined1 auStack_830 [2076];
  
  memset(local_a38,0,0x208);
  local_838 = 1;
  local_938[0] = 'N';
  local_938[1] = 'o';
  local_938[2] = 'd';
  local_938[3] = 'e';
  acStack_934[0] = 'S';
  acStack_934[1] = 't';
  acStack_934[2] = 'a';
  acStack_934[3] = 't';
  acStack_930[0] = 'e';
  acStack_930[1] = 'M';
  acStack_930[2] = 'a';
  acStack_930[3] = 'c';
  acStack_92c[0] = 'h';
  acStack_92c[1] = 'i';
  acStack_92c[2] = 'n';
  acStack_92c[3] = 'e';
  local_928 = 0;
  switch(param_1) {
  case 0:
    pcVar3 = "ProductLcSession";
    goto LAB_00021540;
  case 1:
    local_a38[0] = 'P';
    local_a38[1] = 'o';
    local_a38[2] = 'p';
    local_a38[3] = 'u';
    acStack_a34[0] = 'p';
    acStack_a34[1] = 'L';
    acStack_a34[2] = 'c';
    acStack_a34[3] = 'S';
    acStack_a30[0] = 'e';
    acStack_a30[1] = 's';
    acStack_a30[2] = 's';
    acStack_a30[3] = 'i';
    local_a2c = CONCAT13(local_a2c._3_1_,0x6e6f);
    local_834 = param_2;
    snprintf(&DAT_0003ff90,0x10,"%s0x%02x","New popup:",param_2);
    LcSEMUpdateParameter(6,&DAT_0003ff90);
    break;
  case 2:
    pcVar3 = "DiagnosisSession";
LAB_00021540:
    local_a38 = *(char (*) [4])pcVar3;
    acStack_a34 = *(char (*) [4])(pcVar3 + 4);
    acStack_a30 = *(char (*) [4])(pcVar3 + 8);
    local_a2c = *(uint *)(pcVar3 + 0xc);
    local_a28._0_1_ = (char)*(undefined4 *)(pcVar3 + 0x10);
    local_834 = param_2;
    break;
  case 3:
    local_a38[0] = 'F';
    local_a38[1] = 'M';
    local_a38[2] = 'U';
    local_a38[3] = 'X';
    acStack_a34[0] = 'C';
    acStack_a34[1] = 'o';
    acStack_a34[2] = 'm';
    acStack_a34[3] = 'S';
    acStack_a30[0] = 't';
    acStack_a30[1] = 'a';
    acStack_a30[2] = 't';
    acStack_a30[3] = 'e';
    local_a2c = local_a2c & 0xffffff00;
    local_834 = param_2;
    break;
  case 4:
    local_a38[0] = 'H';
    local_a38[1] = 'D';
    local_a38[2] = 'C';
    local_a38[3] = 'C';
    acStack_a34[0] = 'o';
    acStack_a34[1] = 'm';
    acStack_a34[2] = 'S';
    acStack_a34[3] = 't';
    acStack_a30[0] = 'a';
    acStack_a30[1] = 't';
    acStack_a30[2] = 'e';
    acStack_a30[3] = '\0';
    local_834 = param_2;
    break;
  case 5:
    local_a38[0] = 'L';
    local_a38[1] = 'U';
    local_a38[2] = 'C';
    local_a38[3] = 'R';
    acStack_a34[0] = 'e';
    acStack_a34[1] = 'g';
    acStack_a34[2] = 'i';
    acStack_a34[3] = 's';
    acStack_a30[0] = 't';
    acStack_a30[1] = 'e';
    acStack_a30[2] = 'r';
    acStack_a30[3] = 'S';
    local_a2c._0_1_ = 'e';
    local_a2c._1_1_ = 's';
    local_a2c._2_1_ = 's';
    local_a2c._3_1_ = 'i';
    local_a28._0_1_ = 'o';
    local_a28._1_1_ = 'n';
    local_a28._2_1_ = '\0';
    local_834 = param_2;
    break;
  case 6:
    break;
  case 7:
    local_a38[0] = 'D';
    local_a38[1] = 'i';
    local_a38[2] = 'a';
    local_a38[3] = 'g';
    acStack_a34[0] = 'n';
    acStack_a34[1] = 'o';
    acStack_a34[2] = 's';
    acStack_a34[3] = 'i';
    acStack_a30[0] = 's';
    acStack_a30[1] = 'S';
    acStack_a30[2] = 'e';
    acStack_a30[3] = 's';
    local_a2c._0_1_ = 's';
    local_a2c._1_1_ = 'i';
    local_a2c._2_1_ = 'o';
    local_a2c._3_1_ = 'n';
    local_a28._0_1_ = 'T';
    local_a28._1_1_ = 'y';
    local_a28._2_1_ = 'p';
    cStack_a25 = 'e';
    local_a24 = 0;
    local_834 = param_2;
    break;
  case 8:
    local_a38[0] = 'M';
    local_a38[1] = 'M';
    local_a38[2] = 'C';
    local_a38[3] = 'W';
    acStack_a34[0] = 'r';
    acStack_a34[1] = 'i';
    acStack_a34[2] = 't';
    acStack_a34[3] = 'e';
    acStack_a30[0] = 'A';
    acStack_a30[1] = 'c';
    acStack_a30[2] = 'c';
    acStack_a30[3] = 'e';
    local_a2c = CONCAT13(local_a2c._3_1_,0x7373);
    local_834 = param_2;
  }
  iVar1 = NsmSetData(3,local_a38,0x208);
  if (((iVar1 != 1) && (myDltLcContext._8_4_ != 0)) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
    iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_830,"LC: Error ");
      dlt_user_log_write_string(auStack_830,local_a38);
      dlt_user_log_write_int32(auStack_830,iVar1);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  return;
}



//==== FUN_00021744 @ 00021744 size=1120

undefined4 FUN_00021744(void)

{
  int iVar1;
  int iVar2;
  undefined1 auStack_840 [2076];
  
  do {
    if (DAT_0003ffa0 == 0) {
      return 0;
    }
    iVar1 = LcGetcurrentRemountScript();
    if (iVar1 != DAT_0003fed4) {
      if (iVar1 == 0) {
        if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
          iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4);
          if (0 < iVar2) {
            dlt_user_log_write_string
                      (auStack_840,"LC: LcRemountRORWThread: Remounting RW the filesystem on eMMC");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        iVar2 = system("/usr/bin/ovip-ssw-remount-eMMC.sh RORW");
        if (((iVar2 < 0) && (myDltLcContext._8_4_ != 0)) && ('\x01' < *(char *)myDltLcContext._8_4_)
           ) {
          iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,2);
          if (0 < iVar2) {
            dlt_user_log_write_string
                      (auStack_840,"LC: LcRemountRORWThread: Remount RW script was not executed");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        FUN_000214b4(8,2);
        if ((myDltLcContext._8_4_ == 0) || (*(char *)myDltLcContext._8_4_ < '\x04'))
        goto LAB_0002182c;
        iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4);
        if (iVar2 < 1) goto LAB_0002182c;
        dlt_user_log_write_string
                  (auStack_840,"LC: LcRemountRORWThread: Remounted RW the filesystem on eMMC");
        dlt_user_log_write_finish(auStack_840);
        iVar2 = LcGetcurrentRemountScript();
        if (iVar2 == 0) goto LAB_00021910;
LAB_00021838:
        if ((myDltLcContext._8_4_ != 0) && ('\x02' < *(char *)myDltLcContext._8_4_)) {
          iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,3);
          if (0 < iVar2) {
            dlt_user_log_write_string
                      (auStack_840,
                       "LC: LcRemountRORWThread: Remount script terminated after timeout");
            dlt_user_log_write_uint32(auStack_840,iVar1);
            dlt_user_log_write_finish(auStack_840);
          }
        }
      }
      else {
        if (iVar1 == 1) {
          if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
            iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4);
            if (0 < iVar2) {
              dlt_user_log_write_string
                        (auStack_840,"LC: LcRemountRORWThread: Remounting RO the filesystem on eMMC"
                        );
              dlt_user_log_write_finish(auStack_840);
            }
          }
          iVar2 = system("/usr/bin/ovip-ssw-remount-eMMC.sh RWRO");
          if (((iVar2 < 0) && (myDltLcContext._8_4_ != 0)) &&
             ('\x01' < *(char *)myDltLcContext._8_4_)) {
            iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,2);
            if (0 < iVar2) {
              dlt_user_log_write_string
                        (auStack_840,"LC: LcRemountRORWThread: Remount RO script was not executed");
              dlt_user_log_write_finish(auStack_840);
            }
          }
          FUN_000214b4(8,1);
          if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
            iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4);
            if (0 < iVar2) {
              dlt_user_log_write_string
                        (auStack_840,"LC: LcRemountRORWThread: Remounted RO the filesystem on eMMC")
              ;
              dlt_user_log_write_finish(auStack_840);
            }
          }
          DAT_0003ffa0 = 0;
        }
        else if ((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
          iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,2);
          if (0 < iVar2) {
            dlt_user_log_write_string
                      (auStack_840,"LC: LcRemountRORWThread incorrect Remount Script");
            dlt_user_log_write_finish(auStack_840);
          }
        }
LAB_0002182c:
        iVar2 = LcGetcurrentRemountScript();
        if (iVar2 != iVar1) goto LAB_00021838;
LAB_00021910:
        if (DAT_0003ff74 == 0) goto LAB_00021838;
        if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
          iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4);
          if (0 < iVar2) {
            dlt_user_log_write_string
                      (auStack_840,
                       "LC: LcTimeOutRemountScriptCb: Stopping timer for remount script ");
            dlt_user_log_write_uint32(auStack_840,iVar1);
            dlt_user_log_write_finish(auStack_840);
          }
        }
        pthread_mutex_lock((pthread_mutex_t *)lcTimerSourceMutex);
        if (DAT_0003ff74 != 0) {
          g_source_destroy();
          g_source_unref(DAT_0003ff74);
          DAT_0003ff74 = 0;
        }
        pthread_mutex_unlock((pthread_mutex_t *)lcTimerSourceMutex);
      }
      DAT_0003fed4 = iVar1;
    }
    if (DAT_0003ffa0 == 0) {
      return 0;
    }
    usleep(100000);
  } while( true );
}



//==== LcInitMutexes @ 00021bf8 size=752

undefined4 LcInitMutexes(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined1 auStack_828 [2072];
  
  iVar1 = pthread_condattr_init((pthread_condattr_t *)&lcStateMachineCondAttr);
  if (iVar1 == 0) {
    uVar2 = 1;
  }
  else {
    uVar2 = 0;
    if (myDltLcContext._8_4_ != 0) {
      if (('\x01' < *(char *)myDltLcContext._8_4_) &&
         (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2), 0 < iVar1)) {
        dlt_user_log_write_string
                  (auStack_828,
                   "LC: LcInitMutexes() Failed to init state machine condition attribute ");
        dlt_user_log_write_finish(auStack_828);
      }
      uVar2 = 0;
    }
  }
  iVar1 = pthread_condattr_setclock((pthread_condattr_t *)&lcStateMachineCondAttr,1);
  if (iVar1 != 0) {
    uVar2 = 0;
    if (myDltLcContext._8_4_ != 0) {
      if (('\x01' < *(char *)myDltLcContext._8_4_) &&
         (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2), 0 < iVar1)) {
        dlt_user_log_write_string
                  (auStack_828,
                   "LC: LcInitMutexes() Failed to set clock for state machine condition attribute");
        dlt_user_log_write_finish(auStack_828);
      }
      uVar2 = 0;
    }
  }
  iVar1 = pthread_cond_init((pthread_cond_t *)lcStateMachineCond,
                            (pthread_condattr_t *)&lcStateMachineCondAttr);
  if (iVar1 != 0) {
    uVar2 = 0;
    if (myDltLcContext._8_4_ != 0) {
      if (('\x01' < *(char *)myDltLcContext._8_4_) &&
         (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2), 0 < iVar1)) {
        dlt_user_log_write_string
                  (auStack_828,"LC: LcInitMutexes() Failed to create state machine condition");
        dlt_user_log_write_finish(auStack_828);
      }
      uVar2 = 0;
    }
  }
  iVar1 = pthread_mutex_init((pthread_mutex_t *)lcStateMachineMutex,(pthread_mutexattr_t *)0x0);
  if (iVar1 != 0) {
    uVar2 = 0;
    if (myDltLcContext._8_4_ != 0) {
      if (('\x01' < *(char *)myDltLcContext._8_4_) &&
         (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2), 0 < iVar1)) {
        dlt_user_log_write_string
                  (auStack_828,"LC: LcInitMutexes() Failed to create state machine mutex");
        dlt_user_log_write_finish(auStack_828);
      }
      uVar2 = 0;
    }
  }
  iVar1 = pthread_mutex_init((pthread_mutex_t *)lcTimerSourceMutex,(pthread_mutexattr_t *)0x0);
  if (iVar1 != 0) {
    uVar2 = 0;
    if (myDltLcContext._8_4_ != 0) {
      if (('\x01' < *(char *)myDltLcContext._8_4_) &&
         (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2), 0 < iVar1)) {
        dlt_user_log_write_string
                  (auStack_828,"LC: LcInitMutexes() Failed to create timer source mutex");
        dlt_user_log_write_finish(auStack_828);
      }
      uVar2 = 0;
    }
  }
  iVar1 = initStoreDataMutex();
  if (iVar1 != 1) {
    uVar2 = 0;
    if (myDltLcContext._8_4_ != 0) {
      if (('\x01' < *(char *)myDltLcContext._8_4_) &&
         (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2), 0 < iVar1)) {
        dlt_user_log_write_string
                  (auStack_828,"LC: LcInitMutexes() Failed to create Swl Postponed Actions mutex");
        dlt_user_log_write_finish(auStack_828);
      }
      uVar2 = 0;
    }
  }
  iVar1 = pthread_mutex_init((pthread_mutex_t *)lcLvdsMutex,(pthread_mutexattr_t *)0x0);
  if (iVar1 != 0) {
    uVar2 = 0;
    if (myDltLcContext._8_4_ != 0) {
      if (('\x01' < *(char *)myDltLcContext._8_4_) &&
         (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2), 0 < iVar1)) {
        dlt_user_log_write_string
                  (auStack_828,"LC: LcInitMutexes() Failed to create lvds operations mutex");
        dlt_user_log_write_finish(auStack_828);
      }
      uVar2 = 0;
    }
  }
  return uVar2;
}



//==== LcAskAppShutdown @ 00021f20 size=740

void LcAskAppShutdown(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined1 auStack_828 [2072];
  
  iVar1 = LcGetCurrentAppModeState();
  if (iVar1 != 4) {
    RiC_Create_AppInShutdown_ev();
    uVar2 = RiCReactive_getEvent();
    iVar1 = RiCReactive_gen(itsLifecycleManagerT,uVar2,0);
    if ((((iVar1 == 0) && (myDltLcContext._8_4_ != 0)) && ('\x01' < *(char *)myDltLcContext._8_4_))
       && (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"LC: LcAskAppShutdown one event not used by StM ");
      uVar2 = RiCReactive_getState(itsLifecycleManagerT);
      dlt_user_log_write_int32(auStack_828,uVar2);
      dlt_user_log_write_finish(auStack_828);
    }
    goto LAB_00021fcc;
  }
  LcSEMUpdateParameter(0,"Current State APP SHUTDOWN");
  if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"LC StM: askAppShutdown() ");
    dlt_user_log_write_finish(auStack_828);
  }
  if (DAT_0003ffa4 == 0) {
    DAT_0003ffa4 = g_timeout_source_new(5000);
LAB_000220d4:
    if (DAT_0003ffa4 != 0) goto LAB_00022040;
LAB_000220dc:
    if (myDltLcContext._8_4_ == 0) goto LAB_00021fcc;
    if (('\x01' < *(char *)myDltLcContext._8_4_) &&
       (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_828,"LC StM: NSM timerAppShutdown source creation error ");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  else {
    if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_828,"LC : timerAppShutdown already created ");
        dlt_user_log_write_finish(auStack_828);
      }
      goto LAB_000220d4;
    }
LAB_00022040:
    if (LcGMLTreadContext == 0) goto LAB_000220dc;
    g_source_set_callback(DAT_0003ffa4,FUN_0001fe98,DAT_0003ffa4,0);
    iVar1 = g_source_is_destroyed(DAT_0003ffa4);
    if (iVar1 == 1) {
      if (myDltLcContext._8_4_ == 0) goto LAB_00021fcc;
      if (('\x01' < *(char *)myDltLcContext._8_4_) &&
         (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_828,"LC StM: NSM timerAppShutdown already destroyed ");
        dlt_user_log_write_finish(auStack_828);
      }
    }
    else {
      iVar1 = g_source_attach(DAT_0003ffa4,LcGMLTreadContext);
      if (iVar1 != 0) goto LAB_00021fcc;
    }
  }
  if (((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"LC StM: NSM LcAskAppShutdown timer start error ");
    dlt_user_log_write_finish(auStack_828);
  }
LAB_00021fcc:
  FUN_000214b4(0,0x10);
  return;
}



//==== LcAskNSMForShutdown @ 00022240 size=660

void LcAskNSMForShutdown(void)

{
  int iVar1;
  int iVar2;
  undefined1 local_834 [4];
  undefined1 auStack_830 [2076];
  
  if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_830,"LC StM: askNSMForShutdown() ");
      dlt_user_log_write_finish(auStack_830);
    }
    if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4), 0 < iVar1)) {
      dlt_user_log_write_string
                (auStack_830,"LC StM: LcAskNSMForShutdown - time remaining for NSM shutdown");
      dlt_user_log_write_uint32(auStack_830,LC_TIMEOUTNSMSHUTDOWN);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  if (((DAT_0003ffa8 != 0) ||
      (DAT_0003ffa8 = g_timeout_source_new(LC_TIMEOUTNSMSHUTDOWN), DAT_0003ffa8 != 0)) &&
     (LcGMLTreadContext != 0)) {
    g_source_set_callback(DAT_0003ffa8,FUN_000200b8,DAT_0003ffa8,0);
    iVar1 = g_source_is_destroyed(DAT_0003ffa8);
    if (iVar1 == 1) {
      if (myDltLcContext._8_4_ == 0) goto LAB_000222ec;
      if ('\x01' < *(char *)myDltLcContext._8_4_) {
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
        if (0 < iVar1) {
          dlt_user_log_write_string
                    (auStack_830,"LC StM: NSM timerNSMShutdown source already destroyed");
          dlt_user_log_write_finish(auStack_830);
        }
      }
    }
    else {
      iVar1 = g_source_attach(DAT_0003ffa8,LcGMLTreadContext);
      if (iVar1 != 0) goto LAB_000222ec;
    }
  }
  if ((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_830,"LC StM: NSM LC_TIMEOUTNSMSHUTDOWN timer start error ");
      dlt_user_log_write_finish(auStack_830);
    }
  }
LAB_000222ec:
  LcSEMUpdateParameter(0,"Current State NSM SHUTDOWN");
  iVar1 = NsmSetData(1,local_834,4);
  if (((iVar1 != 1) && (myDltLcContext._8_4_ != 0)) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
    iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_830,"LC Stm: NSM NsmSetData return error: ");
      dlt_user_log_write_int32(auStack_830,iVar1);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  return;
}



//==== LcDispatchSoftwareLoading @ 00022508 size=124

void LcDispatchSoftwareLoading(void)

{
  int iVar1;
  undefined1 auStack_820 [2072];
  
  if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_820,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_820,"LC StM: dispatchSoftwareLoading() ");
    dlt_user_log_write_finish(auStack_820);
  }
  FUN_000214b4(0,0x50);
  return;
}



//==== LcDispatchVisualOff @ 00022590 size=124

void LcDispatchVisualOff(void)

{
  int iVar1;
  undefined1 auStack_820 [2072];
  
  if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_820,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_820,"LC StM: dispatchVisualOff() ");
    dlt_user_log_write_finish(auStack_820);
  }
  FUN_000214b4(0,0x30);
  return;
}



//==== LcDispatchOnUser @ 00022618 size=124

void LcDispatchOnUser(void)

{
  int iVar1;
  undefined1 auStack_820 [2072];
  
  if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_820,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_820,"LC StM: dispatchOnUser() ");
    dlt_user_log_write_finish(auStack_820);
  }
  FUN_000214b4(0,0x20);
  return;
}



//==== LcStartAppTOutDispatchVisualOff @ 000226a0 size=420

void LcStartAppTOutDispatchVisualOff(void)

{
  int iVar1;
  undefined1 auStack_828 [2072];
  
  if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"LC StM: startAppTODispVisualOff() ");
    dlt_user_log_write_finish(auStack_828);
  }
  LcSEMUpdateParameter(0,"Current State SYNC VISUAL OFF");
  if (((DAT_0003ffac != 0) || (DAT_0003ffac = g_timeout_source_new(10000), DAT_0003ffac != 0)) &&
     (LcGMLTreadContext != 0)) {
    g_source_set_callback(DAT_0003ffac,0x1fff0,DAT_0003ffac,0);
    iVar1 = g_source_is_destroyed(DAT_0003ffac);
    if (iVar1 == 1) {
      if (myDltLcContext._8_4_ == 0) goto LAB_0002274c;
      if (('\x01' < *(char *)myDltLcContext._8_4_) &&
         (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2), 0 < iVar1)) {
        dlt_user_log_write_string
                  (auStack_828,"LC StM: NSM timerAppManagerAck source already destroyed ");
        dlt_user_log_write_finish(auStack_828);
      }
    }
    else {
      iVar1 = g_source_attach(DAT_0003ffac,LcGMLTreadContext);
      if (iVar1 != 0) goto LAB_0002274c;
    }
  }
  if (((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"LC StM: NSM LC_TimeOutAppManaAck timer start error ");
    dlt_user_log_write_finish(auStack_828);
  }
LAB_0002274c:
  FUN_000214b4(0,0x30);
  return;
}



//==== LcStartAppTOutDispatchOnUser @ 0002286c size=420

void LcStartAppTOutDispatchOnUser(void)

{
  int iVar1;
  undefined1 auStack_828 [2072];
  
  if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"LC StM: startAppTODispOnUser() ");
    dlt_user_log_write_finish(auStack_828);
  }
  LcSEMUpdateParameter(0,"Current State SYNC USER ON");
  if (((DAT_0003ffac != 0) || (DAT_0003ffac = g_timeout_source_new(10000), DAT_0003ffac != 0)) &&
     (LcGMLTreadContext != 0)) {
    g_source_set_callback(DAT_0003ffac,0x1fff0,DAT_0003ffac,0);
    iVar1 = g_source_is_destroyed(DAT_0003ffac);
    if (iVar1 == 1) {
      if (myDltLcContext._8_4_ == 0) goto LAB_00022918;
      if (('\x01' < *(char *)myDltLcContext._8_4_) &&
         (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2), 0 < iVar1)) {
        dlt_user_log_write_string
                  (auStack_828,"LC StM: NSM timerAppManagerAck source already destroyed ");
        dlt_user_log_write_finish(auStack_828);
      }
    }
    else {
      iVar1 = g_source_attach(DAT_0003ffac,LcGMLTreadContext);
      if (iVar1 != 0) goto LAB_00022918;
    }
  }
  if (((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"LC StM: NSM LC_TimeOutAppManaAck timer start error ");
    dlt_user_log_write_finish(auStack_828);
  }
LAB_00022918:
  FUN_000214b4(0,0x20);
  return;
}



//==== LcStartFullOpTimeOut @ 00022a38 size=420

void LcStartFullOpTimeOut(void)

{
  int iVar1;
  undefined1 auStack_828 [2072];
  
  if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"LC StM: startFullOpTimeOut() ");
    dlt_user_log_write_finish(auStack_828);
  }
  LcSEMUpdateParameter(0,"Current State SYNC SHUTDOWN");
  if (((DAT_0003ffb0 != 0) || (DAT_0003ffb0 = g_timeout_source_new(70000), DAT_0003ffb0 != 0)) &&
     (LcGMLTreadContext != 0)) {
    g_source_set_callback(DAT_0003ffb0,FUN_00020214,DAT_0003ffb0,0);
    iVar1 = g_source_is_destroyed(DAT_0003ffb0);
    if (iVar1 == 1) {
      if (myDltLcContext._8_4_ == 0) {
        return;
      }
      if (('\x01' < *(char *)myDltLcContext._8_4_) &&
         (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_828,"LC StM: NSM timerFullOp source already destroyed ");
        dlt_user_log_write_finish(auStack_828);
      }
    }
    else {
      iVar1 = g_source_attach(DAT_0003ffb0,LcGMLTreadContext);
      if (iVar1 != 0) {
        return;
      }
    }
  }
  if (((myDltLcContext._8_4_ == 0) || (*(char *)myDltLcContext._8_4_ < '\x02')) ||
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2), iVar1 < 1)) {
    return;
  }
  dlt_user_log_write_string(auStack_828,"LC StM: NSM LcTimeOutFullOp timer start error ");
  dlt_user_log_write_finish(auStack_828);
  return;
}



//==== LcInitialState @ 00022c04 size=304

void LcInitialState(void)

{
  int iVar1;
  undefined1 auStack_828 [2072];
  
  if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_828,"LC StM: LcInitializationDone()");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  pthread_mutex_lock((pthread_mutex_t *)lcStateMachineMutex);
  LcStateMachineStarted = 1;
  pthread_cond_signal((pthread_cond_t *)lcStateMachineCond);
  pthread_mutex_unlock((pthread_mutex_t *)lcStateMachineMutex);
  if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,4);
    if (0 < iVar1) {
      dlt_user_log_write_string
                (auStack_828,"LC StM: LcInitializationDone() signaled thread and released mutex");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  g_bus_watch_name(1,"com.contiautomotive.ssw.sem",0,&LAB_00020c54,&LAB_0002036c,0,0);
  return;
}



//==== LcStoreLUC @ 00022d5c size=1364

void LcStoreLUC(void)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  char *pcVar4;
  int local_834;
  undefined1 auStack_830 [2076];
  
  iVar1 = LcGetCurrentAppModeState();
  if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
    iVar3 = dlt_user_log_write_start(myDltLcContext,auStack_830,4);
    if (0 < iVar3) {
      dlt_user_log_write_string(auStack_830,"LC: LcStoreLUC");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  if (iVar1 == 4) {
    if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"LC: LcStartLUCTimer ");
        dlt_user_log_write_finish(auStack_830);
      }
    }
    if (((DAT_0003ffb4 == 0) && (DAT_0003ffb4 = g_timeout_source_new(1000), DAT_0003ffb4 == 0)) ||
       (LcGMLTreadContext == 0)) {
      if ((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_830,"LC : LUC Store timer start error ");
          dlt_user_log_write_finish(auStack_830);
        }
      }
    }
    else {
      g_source_set_callback(DAT_0003ffb4,FUN_00020410,0,0);
      iVar1 = g_source_is_destroyed(DAT_0003ffb4);
      if (iVar1 == 1) {
        if ((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
          iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_830,"LC : timerLUCStore source already destroyed ");
            dlt_user_log_write_finish(auStack_830);
          }
        }
      }
      else {
        iVar1 = g_source_attach(DAT_0003ffb4,LcGMLTreadContext);
        if (iVar1 != 0) {
          local_834 = 0;
          if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
            iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_830,"nsc_begin_lucregistration ");
              dlt_user_log_write_finish(auStack_830);
            }
          }
          if (DAT_0003ff88 != 0) {
            return;
          }
          uVar2 = g_dbus_address_get_for_bus_sync(1,0,&local_834);
          if (local_834 != 0) {
            if ((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
              iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
              if (0 < iVar1) {
                dlt_user_log_write_string
                          (auStack_830,"nsc_call_begin_lucregistration - get DBus address errcd");
                if (local_834 == 0) {
                  uVar2 = 0;
                }
                else {
                  uVar2 = *(undefined4 *)(local_834 + 4);
                }
                dlt_user_log_write_int(auStack_830,uVar2);
                if (local_834 == 0) {
                  pcVar4 = "(null)";
                }
                else {
                  pcVar4 = *(char **)(local_834 + 8);
                }
                dlt_user_log_write_string(auStack_830,pcVar4);
                dlt_user_log_write_finish(auStack_830);
              }
            }
            g_clear_error(&local_834);
            FUN_00020e50();
            return;
          }
          DAT_0003ff88 = g_dbus_connection_new_for_address_sync(uVar2,9,0,0,&local_834);
          if (local_834 != 0) {
            if ((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
              iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
              if (0 < iVar1) {
                dlt_user_log_write_string
                          (auStack_830,"nsc_call_begin_lucregistration - get DBus connection errcd")
                ;
                if (local_834 == 0) {
                  uVar2 = 0;
                }
                else {
                  uVar2 = *(undefined4 *)(local_834 + 4);
                }
                dlt_user_log_write_int(auStack_830,uVar2);
                if (local_834 == 0) {
                  pcVar4 = "(null)";
                }
                else {
                  pcVar4 = *(char **)(local_834 + 8);
                }
                dlt_user_log_write_string(auStack_830,pcVar4);
                dlt_user_log_write_finish(auStack_830);
              }
            }
            g_clear_error(&local_834);
            FUN_00020e50();
          }
          if (DAT_0003ff88 == 0) {
            return;
          }
          if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
            iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4);
            if (0 < iVar1) {
              dlt_user_log_write_string(auStack_830,"dbus connection obtained ");
              dlt_user_log_write_finish(auStack_830);
            }
          }
          if (DAT_0003ff8c == 0) {
            org_genivi_node_startup_controller1_node_startup_controller_proxy_new
                      (DAT_0003ff88,0,"org.genivi.NodeStartupController1",
                       "/org/genivi/NodeStartupController1/NodeStartupController",0,&LAB_00020eb4,0)
            ;
            return;
          }
          return;
        }
      }
    }
    FUN_00020e50();
    if ((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"LC : timerLUCStore source attach error ");
        dlt_user_log_write_finish(auStack_830);
      }
    }
  }
  else {
    RiC_Create_LUCStored_ev();
    uVar2 = RiCReactive_getEvent();
    iVar1 = RiCReactive_gen(itsLifecycleManagerT,uVar2,0);
    if (((iVar1 == 0) && (myDltLcContext._8_4_ != 0)) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"LC: LcStoreLUC event not used by StM ");
        uVar2 = RiCReactive_getState(itsLifecycleManagerT);
        dlt_user_log_write_int32(auStack_830,uVar2);
        dlt_user_log_write_finish(auStack_830);
      }
    }
  }
  return;
}



//==== LcCheckRegisterLUCStatus @ 00023314 size=292

void LcCheckRegisterLUCStatus(void)

{
  int iVar1;
  int iVar2;
  int iVar3;
  undefined1 auStack_830 [2076];
  
  iVar1 = LcGetAudioLUCSessionState();
  iVar2 = LcGetForegroundLUCSessionState();
  if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
     (iVar3 = dlt_user_log_write_start(myDltLcContext,auStack_830,4), 0 < iVar3)) {
    dlt_user_log_write_string(auStack_830,"LC: LcCheckRegisterLUCStatus ");
    dlt_user_log_write_finish(auStack_830);
  }
  if ((iVar1 != 0 && iVar2 != 0) && (DAT_0003fed8 != '\0')) {
    if ((myDltLcContext._8_4_ != 0) &&
       (('\x03' < *(char *)myDltLcContext._8_4_ &&
        (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4), 0 < iVar1)))) {
      dlt_user_log_write_string
                (auStack_830,"LC: LcCheckRegisterLUCStatus call nsc_finish_lucregistration ");
      dlt_user_log_write_finish(auStack_830);
    }
    org_genivi_node_startup_controller1_node_startup_controller_call_finish_lucregistration
              (DAT_0003ff8c,0,&DAT_00021110,0);
    DAT_0003fed8 = '\0';
  }
  return;
}



//==== LcRegisterSession @ 00023458 size=472

int LcRegisterSession(undefined4 param_1,undefined4 param_2)

{
  int iVar1;
  int iVar2;
  char local_a38 [4];
  char acStack_a34 [4];
  char acStack_a30 [4];
  uint local_a2c;
  undefined3 local_a28;
  char cStack_a25;
  uint local_a24;
  char local_938 [4];
  char acStack_934 [4];
  char acStack_930 [4];
  char acStack_92c [4];
  undefined1 local_928;
  undefined4 local_838;
  undefined4 local_834;
  undefined1 auStack_830 [2072];
  
  memset(local_a38,0,0x208);
  local_838 = 1;
  local_938[0] = 'N';
  local_938[1] = 'o';
  local_938[2] = 'd';
  local_938[3] = 'e';
  acStack_934[0] = 'S';
  acStack_934[1] = 't';
  acStack_934[2] = 'a';
  acStack_934[3] = 't';
  acStack_930[0] = 'e';
  acStack_930[1] = 'M';
  acStack_930[2] = 'a';
  acStack_930[3] = 'c';
  acStack_92c[0] = 'h';
  acStack_92c[1] = 'i';
  acStack_92c[2] = 'n';
  acStack_92c[3] = 'e';
  local_928 = 0;
  switch(param_1) {
  case 3:
    local_a38[0] = 'F';
    local_a38[1] = 'M';
    local_a38[2] = 'U';
    local_a38[3] = 'X';
    acStack_a34[0] = 'C';
    acStack_a34[1] = 'o';
    acStack_a34[2] = 'm';
    acStack_a34[3] = 'S';
    acStack_a30[0] = 't';
    acStack_a30[1] = 'a';
    acStack_a30[2] = 't';
    acStack_a30[3] = 'e';
    local_a2c = local_a2c & 0xffffff00;
    local_834 = param_2;
    break;
  case 4:
    local_a38[0] = 'H';
    local_a38[1] = 'D';
    local_a38[2] = 'C';
    local_a38[3] = 'C';
    acStack_a34[0] = 'o';
    acStack_a34[1] = 'm';
    acStack_a34[2] = 'S';
    acStack_a34[3] = 't';
    acStack_a30[0] = 'a';
    acStack_a30[1] = 't';
    acStack_a30[2] = 'e';
    acStack_a30[3] = '\0';
    local_834 = param_2;
    break;
  case 5:
    local_a38[0] = 'L';
    local_a38[1] = 'U';
    local_a38[2] = 'C';
    local_a38[3] = 'R';
    acStack_a34[0] = 'e';
    acStack_a34[1] = 'g';
    acStack_a34[2] = 'i';
    acStack_a34[3] = 's';
    acStack_a30[0] = 't';
    acStack_a30[1] = 'e';
    acStack_a30[2] = 'r';
    acStack_a30[3] = 'S';
    local_a2c._0_1_ = 'e';
    local_a2c._1_1_ = 's';
    local_a2c._2_1_ = 's';
    local_a2c._3_1_ = 'i';
    local_a28._0_1_ = 'o';
    local_a28._1_1_ = 'n';
    local_a28._2_1_ = '\0';
    local_834 = param_2;
    break;
  case 6:
    local_a38[0] = 'S';
    local_a38[1] = 'y';
    local_a38[2] = 's';
    local_a38[3] = 't';
    acStack_a34[0] = 'e';
    acStack_a34[1] = 'm';
    acStack_a34[2] = 'F';
    acStack_a34[3] = 'a';
    acStack_a30[0] = 'i';
    acStack_a30[1] = 'l';
    acStack_a30[2] = 'u';
    acStack_a30[3] = 'r';
    local_a2c._0_1_ = 'e';
    local_a2c._1_1_ = 'S';
    local_a2c._2_1_ = 'p';
    local_a2c._3_1_ = 'y';
    local_a28._0_1_ = 'S';
    local_a28._1_1_ = 'e';
    local_a28._2_1_ = 's';
    cStack_a25 = 's';
    local_a24._0_1_ = 'i';
    local_a24._1_1_ = 'o';
    local_a24._2_1_ = 'n';
    local_a24._3_1_ = '\0';
    local_834 = param_2;
    break;
  case 7:
    local_a38[0] = 'D';
    local_a38[1] = 'i';
    local_a38[2] = 'a';
    local_a38[3] = 'g';
    acStack_a34[0] = 'n';
    acStack_a34[1] = 'o';
    acStack_a34[2] = 's';
    acStack_a34[3] = 'i';
    acStack_a30[0] = 's';
    acStack_a30[1] = 'S';
    acStack_a30[2] = 'e';
    acStack_a30[3] = 's';
    local_a2c._0_1_ = 's';
    local_a2c._1_1_ = 'i';
    local_a2c._2_1_ = 'o';
    local_a2c._3_1_ = 'n';
    local_a28._0_1_ = 'T';
    local_a28._1_1_ = 'y';
    local_a28._2_1_ = 'p';
    cStack_a25 = 'e';
    local_a24 = local_a24 & 0xffffff00;
    local_834 = param_2;
    break;
  case 8:
    local_a38[0] = 'M';
    local_a38[1] = 'M';
    local_a38[2] = 'C';
    local_a38[3] = 'W';
    acStack_a34[0] = 'r';
    acStack_a34[1] = 'i';
    acStack_a34[2] = 't';
    acStack_a34[3] = 'e';
    acStack_a30[0] = 'A';
    acStack_a30[1] = 'c';
    acStack_a30[2] = 'c';
    acStack_a30[3] = 'e';
    local_a2c = CONCAT13(local_a2c._3_1_,0x7373);
    local_834 = param_2;
  }
  iVar1 = NsmSetData(7,local_a38,0x208);
  if (((iVar1 != 1) && (myDltLcContext._8_4_ != 0)) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
    iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_830,"LC: Error ");
      dlt_user_log_write_string(auStack_830,local_a38);
      dlt_user_log_write_int32(auStack_830,iVar1);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  return iVar1;
}



//==== LcSendMessageToNec @ 0002388c size=764

void LcSendMessageToNec(void *param_1,size_t param_2)

{
  int iVar1;
  uint uVar2;
  undefined1 auStack_830 [2076];
  
  if (DAT_0003ffb8 == '\0') {
    iVar1 = pthread_mutex_init((pthread_mutex_t *)&DAT_0003ffbc,(pthread_mutexattr_t *)0x0);
    if (iVar1 == 0) {
      DAT_0003ffb8 = '\x01';
    }
    else if (((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) &&
            (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string
                (auStack_830,"LC: LcSendMessageToNec() Failed to init SendRtpSyncMutex ");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  if (((param_1 == (void *)0x0) || (DAT_0003fedc == -1)) || (0xfa < (param_2 - 1 & 0xff))) {
    if (((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string
                (auStack_830,"LC: LcSendMessageToNec() invalid params or RTP fd. buf:");
      dlt_user_log_write_int32(auStack_830,param_1);
      dlt_user_log_write_string(auStack_830," len:");
      dlt_user_log_write_uint8(auStack_830,param_2);
      dlt_user_log_write_string(auStack_830," RTP fd:");
      dlt_user_log_write_int32(auStack_830,DAT_0003fedc);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  else {
    iVar1 = pthread_mutex_lock((pthread_mutex_t *)&DAT_0003ffbc);
    if (iVar1 == 0) {
      uVar2 = write(DAT_0003fedc,param_1,param_2);
      if ((uVar2 & 0xff) == param_2) {
        if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
           (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_830,"LC: Message sent to VUC: 0x");
          dlt_user_log_write_raw(auStack_830,param_1,param_2);
          dlt_user_log_write_finish(auStack_830);
        }
      }
      else if (((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) &&
              (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_830,"LC: send on RTP NOT OK");
        dlt_user_log_write_finish(auStack_830);
      }
      iVar1 = pthread_mutex_unlock((pthread_mutex_t *)&DAT_0003ffbc);
      if (((iVar1 != 0) && (myDltLcContext._8_4_ != 0)) &&
         (('\x01' < *(char *)myDltLcContext._8_4_ &&
          (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2), 0 < iVar1)))) {
        dlt_user_log_write_string(auStack_830,"LC: LcSendMessageToNec() pthread_mutex_unlock Error")
        ;
        dlt_user_log_write_finish(auStack_830);
      }
    }
    else if (((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) &&
            (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"LC: LcSendMessageToNec() pthread_mutex_lock Error");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  return;
}



//==== LcActionWhenSWLIsReached @ 00023ffc size=172

void LcActionWhenSWLIsReached(void)

{
  int iVar1;
  undefined1 auStack_820 [2];
  undefined1 local_81e;
  
  if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_820,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_820,"LC StM: actionWhenSoftwareLoadingIsReached() ");
    dlt_user_log_write_finish(auStack_820);
  }
  LcSEMUpdateParameter(0,"Current State SOFTWARE LOADING");
  memcpy(auStack_820,&DAT_00031da8,3);
  local_81e = 0x30;
  LcSendMessageToNec(auStack_820,3);
  return;
}



//==== LcSendNecShutdownAck @ 000240bc size=308

void LcSendNecShutdownAck(void)

{
  int iVar1;
  undefined1 auStack_828 [2];
  undefined1 local_826;
  
  pthread_mutex_lock((pthread_mutex_t *)lcTimerSourceMutex);
  if (DAT_0003ff84 != 0) {
    g_source_destroy();
    g_source_unref(DAT_0003ff84);
    DAT_0003ff84 = 0;
  }
  pthread_mutex_unlock((pthread_mutex_t *)lcTimerSourceMutex);
  if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_828,"LC StM: sendNecShutdownAck()");
    dlt_user_log_write_finish(auStack_828);
  }
  memcpy(auStack_828,&DAT_00031da8,3);
  local_826 = 1;
  LcSendMessageToNec(auStack_828,3);
  if (((myDltLcContext._8_4_ == 0) || (*(char *)myDltLcContext._8_4_ < '\x04')) ||
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,4), iVar1 < 1)) {
    return;
  }
  dlt_user_log_write_string(auStack_828,"LC: STATE: Shutdown completed");
  dlt_user_log_write_finish(auStack_828);
  return;
}



//==== LcPhoneOn @ 0002420c size=152

void LcPhoneOn(void)

{
  int iVar1;
  undefined1 auStack_82c [4];
  undefined1 auStack_828 [2072];
  
  memcpy(auStack_82c,&DAT_00031dac,3);
  if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_828,"LC StM: LcPhoneOn() ");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  LcSendMessageToNec(auStack_82c,3);
  return;
}



//==== LcSendNecHmiReady @ 000242b4 size=152

void LcSendNecHmiReady(void)

{
  int iVar1;
  undefined1 auStack_82c [4];
  undefined1 auStack_828 [2072];
  
  memcpy(auStack_82c,&DAT_00031db0,3);
  if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_828,"LC StM: LcHmiReady to receive popups ");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  LcSendMessageToNec(auStack_82c,3);
  return;
}



//==== LcPhoneOff @ 0002435c size=152

void LcPhoneOff(void)

{
  int iVar1;
  undefined1 auStack_82c [4];
  undefined1 auStack_828 [2072];
  
  memcpy(auStack_82c,&DAT_00031db4,3);
  if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_828,"LC StM: LcPhoneOff() ");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  LcSendMessageToNec(auStack_82c,3);
  return;
}



//==== OpenLVDS_Driver @ 00024404 size=328

undefined4 OpenLVDS_Driver(void)

{
  int iVar1;
  int *piVar2;
  undefined4 uVar3;
  undefined1 auStack_830 [2076];
  
  pthread_mutex_lock((pthread_mutex_t *)lcLvdsMutex);
  if (DAT_0003fee0 == -1) {
    DAT_0003fee0 = open("/dev/lvds_ts",2);
    if (DAT_0003fee0 == -1) {
      uVar3 = 0;
      if (myDltLcContext._8_4_ != 0) {
        if (('\x01' < *(char *)myDltLcContext._8_4_) &&
           (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2), 0 < iVar1)) {
          dlt_user_log_write_string(auStack_830,"LC: OpenLVDS_Driver() Failed to open ");
          dlt_user_log_write_string(auStack_830,"/dev/lvds_ts");
          dlt_user_log_write_string(auStack_830," errno = ");
          piVar2 = __errno_location();
          dlt_user_log_write_int32(auStack_830,*piVar2);
          dlt_user_log_write_finish(auStack_830);
        }
        uVar3 = 0;
      }
      goto LAB_00024440;
    }
    if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_830,"LC: OpenLVDS_Driver() success ");
      dlt_user_log_write_string(auStack_830,"/dev/lvds_ts");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  uVar3 = 1;
LAB_00024440:
  pthread_mutex_unlock((pthread_mutex_t *)lcLvdsMutex);
  return uVar3;
}



//==== SendLVDS_Command @ 0002456c size=1156

void SendLVDS_Command(undefined4 param_1)

{
  int iVar1;
  int *piVar2;
  char *pcVar3;
  undefined1 auStack_830 [2072];
  
  iVar1 = OpenLVDS_Driver();
  pthread_mutex_lock((pthread_mutex_t *)lcLvdsMutex);
  if (iVar1 == 1) {
    if (DAT_0003fed0 != -1) {
      FUN_00020bf0(0xffffffff);
    }
    pthread_mutex_lock((pthread_mutex_t *)lcTimerSourceMutex);
    if (DAT_0003fffc != 0) {
      g_source_destroy();
      g_source_unref(DAT_0003fffc);
      DAT_0003fffc = 0;
      if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
         (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_830,"LC: timerLvdsPolling destroyed");
        dlt_user_log_write_finish(auStack_830);
      }
    }
    pthread_mutex_unlock((pthread_mutex_t *)lcTimerSourceMutex);
    switch(param_1) {
    case 0:
      if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
         (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_830,"LC StM: switchOffDisplay()");
        dlt_user_log_write_finish(auStack_830);
      }
      iVar1 = ioctl(DAT_0003fee0,0x40047401,2);
      if ((((iVar1 != -1) || (myDltLcContext._8_4_ == 0)) ||
          (*(char *)myDltLcContext._8_4_ < '\x02')) ||
         (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2), iVar1 < 1))
      goto LAB_000245ac;
      pcVar3 = "LC: Failed to switchOffDisplay via LVDS driver, errno = ";
      break;
    case 1:
      if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
         (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_830,"LC StM: switchOnDisplay()");
        dlt_user_log_write_finish(auStack_830);
      }
      iVar1 = ioctl(DAT_0003fee0,0x40047401,1);
      if (((iVar1 != -1) || (myDltLcContext._8_4_ == 0)) ||
         ((*(char *)myDltLcContext._8_4_ < '\x02' ||
          (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2), iVar1 < 1))))
      goto LAB_000245ac;
      pcVar3 = "LC: Failed to switchOnDisplay via LVDS driver, errno = ";
      break;
    case 2:
      iVar1 = ioctl(DAT_0003fee0,0x4004740f,2);
      if (((iVar1 != -1) || (myDltLcContext._8_4_ == 0)) ||
         ((*(char *)myDltLcContext._8_4_ < '\x02' ||
          (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2), iVar1 < 1))))
      goto LAB_000245ac;
      pcVar3 = "LC: Failed to send SupplyDegraded_On via LVDS driver, errno = ";
      break;
    case 3:
      iVar1 = ioctl(DAT_0003fee0,0x4004740f,1);
      if (((iVar1 != -1) || (myDltLcContext._8_4_ == 0)) ||
         ((*(char *)myDltLcContext._8_4_ < '\x02' ||
          (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2), iVar1 < 1))))
      goto LAB_000245ac;
      pcVar3 = "LC: Failed to send SupplyDegraded_Off via LVDS driver, errno = ";
      break;
    case 4:
      if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
         (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_830,"LC: Shutting down display");
        dlt_user_log_write_finish(auStack_830);
      }
      iVar1 = ioctl(DAT_0003fee0,0x40047415,0);
      if ((((iVar1 != -1) || (myDltLcContext._8_4_ == 0)) ||
          (*(char *)myDltLcContext._8_4_ < '\x02')) ||
         (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2), iVar1 < 1))
      goto LAB_000245ac;
      pcVar3 = "LC: Failed to send ShutdownDisplay via LVDS driver, errno = ";
      break;
    default:
      if (((myDltLcContext._8_4_ != 0) && ('\x02' < *(char *)myDltLcContext._8_4_)) &&
         (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,3), 0 < iVar1)) {
        dlt_user_log_write_string(auStack_830,"LC StM: Unknown LVDS command");
        dlt_user_log_write_finish(auStack_830);
      }
      goto LAB_000245ac;
    }
    dlt_user_log_write_string(auStack_830,pcVar3);
    piVar2 = __errno_location();
    dlt_user_log_write_int32(auStack_830,*piVar2);
    dlt_user_log_write_finish(auStack_830);
  }
  else {
    FUN_00020bf0(param_1);
  }
LAB_000245ac:
  pthread_mutex_unlock((pthread_mutex_t *)lcLvdsMutex);
  return;
}



//==== FUN_00024b5c @ 00024b5c size=5496

void FUN_00024b5c(void)

{
  byte bVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  undefined4 uVar5;
  char *pcVar6;
  byte local_a38;
  undefined1 local_a37;
  byte local_a36 [250];
  pthread_t local_93c [63];
  undefined1 auStack_840 [2076];
  
  memset(&local_a38,0,0xfb);
  local_a38 = 0xc1;
  if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
    iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_840,"LC: thread_Lc_Reception starts");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  iVar2 = LcRegisterSession(3,1);
  if ((((iVar2 != 1) && (myDltLcContext._8_4_ != 0)) && ('\x01' < *(char *)myDltLcContext._8_4_)) &&
     (iVar3 = dlt_user_log_write_start(myDltLcContext,auStack_840,2), 0 < iVar3)) {
    dlt_user_log_write_string
              (auStack_840,
               "LC: Error received from NsmSetData FMUXComLostState NsmDataType_RegisterSession : ")
    ;
    dlt_user_log_write_int32(auStack_840,iVar2);
    dlt_user_log_write_finish(auStack_840);
  }
  iVar2 = LcRegisterSession(4,1);
  if (((iVar2 != 1) && (myDltLcContext._8_4_ != 0)) &&
     (('\x01' < *(char *)myDltLcContext._8_4_ &&
      (iVar3 = dlt_user_log_write_start(myDltLcContext,auStack_840,2), 0 < iVar3)))) {
    dlt_user_log_write_string
              (auStack_840,
               "LC: Error received from NsmSetData HDCComLostState NsmDataType_RegisterSession : ");
    dlt_user_log_write_int32(auStack_840,iVar2);
    dlt_user_log_write_finish(auStack_840);
  }
  iVar2 = LcRegisterSession(7,0x10);
  if (((iVar2 != 1) && (myDltLcContext._8_4_ != 0)) &&
     (('\x01' < *(char *)myDltLcContext._8_4_ &&
      (iVar3 = dlt_user_log_write_start(myDltLcContext,auStack_840,2), 0 < iVar3)))) {
    dlt_user_log_write_string
              (auStack_840,
               "LC: Error received from NsmSetData DiagnosisSessionType NsmDataType_RegisterSession : "
              );
    dlt_user_log_write_int32(auStack_840,iVar2);
    dlt_user_log_write_finish(auStack_840);
  }
  iVar2 = LcRegisterSession(8,1);
  if (iVar2 == 1) {
LAB_00024d60:
    if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_840,"LC: Open RTP /dev/vuc_sys");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  else if ((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
    iVar3 = dlt_user_log_write_start(myDltLcContext,auStack_840,2);
    if (0 < iVar3) {
      dlt_user_log_write_string
                (auStack_840,
                 "LC: Error received from NsmSetData MMCWriteAccess NsmDataType_RegisterSession : ")
      ;
      dlt_user_log_write_int32(auStack_840,iVar2);
      dlt_user_log_write_finish(auStack_840);
    }
    goto LAB_00024d60;
  }
  do {
    DAT_0003fedc = open("/dev/vuc_sys",2);
    if (DAT_0003fedc == -1) {
      if (((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) &&
         (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,2), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_840,"LC: Error opening RTP");
        dlt_user_log_write_finish(auStack_840);
      }
      usleep(250000);
    }
    else {
      if ((myDltLcContext._8_4_ == 0) || (*(char *)myDltLcContext._8_4_ < '\x04')) break;
      iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_840,"LC: opened RTP device. descriptor:");
        dlt_user_log_write_int32(auStack_840,DAT_0003fedc);
        dlt_user_log_write_finish(auStack_840);
      }
    }
  } while (DAT_0003fedc == -1);
  memset(local_93c,0,0xfb);
  local_93c[0] = CONCAT31(local_93c[0]._1_3_,0xc1);
  LcSendMessageToNec(local_93c,6);
  if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
     (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_840,"KPI_Perf_03 Boot of the MMP");
    dlt_user_log_write_finish(auStack_840);
  }
  iVar2 = OpenLVDS_Driver();
  if (iVar2 == 0) {
    DAT_0003fffc = g_timeout_source_new(1000);
    if ((DAT_0003fffc == 0) || (LcGMLTreadContext == 0)) {
      if (myDltLcContext._8_4_ != 0) {
        if (('\x01' < *(char *)myDltLcContext._8_4_) &&
           (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,2), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_840,"LC: lvds polling source creation error ");
          dlt_user_log_write_finish(auStack_840);
        }
        goto LAB_00026108;
      }
    }
    else {
      g_source_set_callback(DAT_0003fffc,&LAB_00024a44,0,0);
      iVar2 = g_source_is_destroyed(DAT_0003fffc);
      if (iVar2 == 1) {
        if (myDltLcContext._8_4_ != 0) {
          if (('\x02' < *(char *)myDltLcContext._8_4_) &&
             (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,3), 0 < iVar2)) {
            dlt_user_log_write_string(auStack_840,"LC: LcLvdsDriverPolling already destroyed ");
            dlt_user_log_write_finish(auStack_840);
          }
          goto LAB_00026108;
        }
      }
      else {
        iVar2 = g_source_attach(DAT_0003fffc,LcGMLTreadContext);
        if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
           (iVar3 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar3)) {
          dlt_user_log_write_string
                    (auStack_840,"LC: timerLvdsPolling started in LcGMLTreadContext thread");
          dlt_user_log_write_finish(auStack_840);
        }
        if (iVar2 == 0) {
LAB_00026108:
          if (((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) &&
             (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,2), 0 < iVar2)) {
            dlt_user_log_write_string(auStack_840,"LC : lvds polling timer start error ");
            dlt_user_log_write_finish(auStack_840);
          }
        }
      }
    }
  }
  iVar2 = g_timeout_source_new(1000);
  if ((iVar2 == 0) || (LcGMLTreadContext == 0)) {
    if (myDltLcContext._8_4_ == 0) goto LAB_00024f18;
    if (('\x01' < *(char *)myDltLcContext._8_4_) &&
       (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,2), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_840,"LC : temperature polling source creation error ");
      dlt_user_log_write_finish(auStack_840);
    }
  }
  else {
    g_source_set_callback(iVar2,&DAT_00023bc4,0,0);
    iVar3 = g_source_is_destroyed(iVar2);
    if (iVar3 == 1) {
      if (myDltLcContext._8_4_ == 0) goto LAB_00024f18;
      if (('\x01' < *(char *)myDltLcContext._8_4_) &&
         (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,2), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_840,"LC : timerTempPolling already destroyed ");
        dlt_user_log_write_finish(auStack_840);
      }
    }
    else {
      iVar2 = g_source_attach(iVar2,LcGMLTreadContext);
      if (iVar2 != 0) goto LAB_00024f18;
    }
  }
  if (((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) &&
     (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,2), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_840,"LC : temperature polling timer start error ");
    dlt_user_log_write_finish(auStack_840);
  }
LAB_00024f18:
  do {
    do {
      while (uVar4 = read(DAT_0003fedc,&local_a38,0xfb), uVar4 == 0xffffffff) {
        if (((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) &&
           (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,2), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_840,"LC: RTP read driver error");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
         (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_840,"LC: RTP frame received");
        dlt_user_log_write_raw(auStack_840,&local_a38,uVar4 & 0xffff);
        dlt_user_log_write_finish(auStack_840);
      }
    } while ((int)uVar4 < 1);
    if ((((local_a38 & 0x3f) != 1) && (myDltLcContext._8_4_ != 0)) &&
       (('\x01' < *(char *)myDltLcContext._8_4_ &&
        (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,2), 0 < iVar2)))) {
      dlt_user_log_write_string(auStack_840,"LC: RTP wrong ID received");
      dlt_user_log_write_finish(auStack_840);
    }
  } while (uVar4 == 1);
  switch(local_a37) {
  case 2:
    if (uVar4 != 2) {
      if (local_a36[0] == 2) {
        if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
           (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_840,"LC: LC_USERON_MODE rec RTP ");
          dlt_user_log_write_finish(auStack_840);
        }
        LcSEMUpdateParameter(5,"Product State USER ON");
        RiC_Create_OnUser_ev();
        uVar5 = RiCReactive_getEvent();
        iVar2 = RiCReactive_gen(itsLifecycleManagerT,uVar5,0);
        if (((iVar2 == 0) && (myDltLcContext._8_4_ != 0)) &&
           ('\x01' < *(char *)myDltLcContext._8_4_)) {
          iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,2);
          if (0 < iVar2) {
            pcVar6 = "LC: LC_USERON_MODE not used by StM ";
            goto LAB_0002524c;
          }
          goto LAB_0002526c;
        }
        goto LAB_00024f18;
      }
      if (local_a36[0] < 3) {
        if (local_a36[0] != 1) goto LAB_00024f18;
        SendLVDS_Command(4);
        if (((DAT_0003ff84 == 0) && (DAT_0003ff84 = g_timeout_source_new(100), DAT_0003ff84 == 0))
           || (LcGMLTreadContext == 0)) {
LAB_00025d94:
          if ((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
            iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,2);
            if (0 < iVar2) {
              dlt_user_log_write_string(auStack_840,"LC StM: LcShutdownTimer timer start error ");
              dlt_user_log_write_finish(auStack_840);
            }
LAB_00025a0c:
            if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
               (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar2)) {
              dlt_user_log_write_string(auStack_840,"LC: LC_SHUTDOWN_MODE rec RTP ");
              dlt_user_log_write_finish(auStack_840);
            }
          }
        }
        else {
          g_source_set_callback(DAT_0003ff84,FUN_0001fae0,DAT_0003ff84,0);
          iVar2 = g_source_is_destroyed(DAT_0003ff84);
          if (iVar2 != 1) {
            iVar2 = g_source_attach(DAT_0003ff84,LcGMLTreadContext);
            if (iVar2 == 0) goto LAB_00025d94;
            goto LAB_00025a0c;
          }
          if (myDltLcContext._8_4_ != 0) {
            if (('\x01' < *(char *)myDltLcContext._8_4_) &&
               (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,2), 0 < iVar2)) {
              dlt_user_log_write_string
                        (auStack_840,"LC StM: timerShutdown source already destroyed ");
              dlt_user_log_write_finish(auStack_840);
            }
            goto LAB_00025d94;
          }
        }
        LcSEMUpdateParameter(5,"Product State SHUTDOWN");
        RiC_Create_shutdown_ev();
        uVar5 = RiCReactive_getEvent();
        iVar2 = RiCReactive_gen(itsLifecycleManagerT,uVar5,0);
        if (((iVar2 != 0) || (myDltLcContext._8_4_ == 0)) ||
           (*(char *)myDltLcContext._8_4_ < '\x02')) goto LAB_00024f18;
        iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,2);
        if (0 < iVar2) {
          pcVar6 = "LC: LC_SHUTDOWN_MODE not used by StM ";
          goto LAB_0002524c;
        }
      }
      else if (local_a36[0] == 3) {
        if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
           (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_840,"LC: LC_VISUALOFF_MODE rec RTP");
          dlt_user_log_write_finish(auStack_840);
        }
        LcSEMUpdateParameter(5,"Product State VISUAL OFF");
        RiC_Create_visualOff_ev();
        uVar5 = RiCReactive_getEvent();
        iVar2 = RiCReactive_gen(itsLifecycleManagerT,uVar5,0);
        if (((iVar2 != 0) || (myDltLcContext._8_4_ == 0)) ||
           (*(char *)myDltLcContext._8_4_ < '\x02')) goto LAB_00024f18;
        iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,2);
        if (0 < iVar2) {
          pcVar6 = "LC: LC_VISUALOFF_MODE not used by StM ";
          goto LAB_0002524c;
        }
      }
      else {
        if (local_a36[0] != 0x30) goto LAB_00024f18;
        if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
           (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_840,"LC: LC_SWLD_MODE rec RTP ");
          dlt_user_log_write_finish(auStack_840);
        }
        LcSEMUpdateParameter(5,"Product State SOFTWARE LOADING");
        RiC_Create_softwareLoading_ev();
        uVar5 = RiCReactive_getEvent();
        iVar2 = RiCReactive_gen(itsLifecycleManagerT,uVar5,0);
        if (((iVar2 != 0) || (myDltLcContext._8_4_ == 0)) ||
           (*(char *)myDltLcContext._8_4_ < '\x02')) goto LAB_00024f18;
        iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,2);
        if (0 < iVar2) {
          pcVar6 = "LC: LC_SWLD_MODE not used by StM ";
LAB_0002524c:
          dlt_user_log_write_string(auStack_840,pcVar6);
          uVar5 = RiCReactive_getState(itsLifecycleManagerT);
          dlt_user_log_write_int32(auStack_840,uVar5);
          dlt_user_log_write_finish(auStack_840);
        }
      }
LAB_0002526c:
      if (((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) &&
         (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,2), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_840,"LC: new LC mode error:");
        dlt_user_log_write_int32(auStack_840,0);
        dlt_user_log_write_finish(auStack_840);
      }
    }
    goto LAB_00024f18;
  case 3:
    break;
  case 4:
    if (uVar4 != 2) {
      switch(local_a36[0] & 0x38) {
      case 0:
        FUN_000214b4(2,2);
        DAT_00040000 = '\x01';
        FUN_000214b4(7,0x40);
        if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
           (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_840,"LC: LC_DIAGNOSIS_DIAG_M3 received RTP");
          dlt_user_log_write_finish(auStack_840);
        }
        break;
      case 8:
        FUN_000214b4(7,0x10);
        if (DAT_00040000 != '\0') {
          FUN_000214b4(2,1);
          DAT_00040000 = '\0';
        }
        if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
           (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_840,"LC: LC_DIAGNOSIS_DEFAULT_SESSION received RTP");
          dlt_user_log_write_finish(auStack_840);
        }
        break;
      case 0x10:
        FUN_000214b4(2,2);
        DAT_00040000 = '\x01';
        FUN_000214b4(7,0x20);
        if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
           (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_840,"LC: LC_DIAGNOSIS_PROGRAM_SESSION received RTP");
          dlt_user_log_write_finish(auStack_840);
        }
        break;
      case 0x18:
        FUN_000214b4(2,2);
        DAT_00040000 = '\x01';
        FUN_000214b4(7,0x30);
        if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
           (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_840,"LC: LC_DIAGNOSIS_EXTENDED_SESSION received RTP");
          dlt_user_log_write_finish(auStack_840);
        }
        break;
      default:
        if (((myDltLcContext._8_4_ != 0) && ('\x02' < *(char *)myDltLcContext._8_4_)) &&
           (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,3), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_840,"LC: Unknown Diagnosis Session Type message");
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
    goto LAB_00024f18;
  case 5:
    break;
  case 6:
    break;
  case 7:
    SendLVDS_Command(4);
    iVar2 = LcRegisterSession(6,2);
    if (((iVar2 != 1) && (myDltLcContext._8_4_ != 0)) &&
       (('\x01' < *(char *)myDltLcContext._8_4_ &&
        (iVar3 = dlt_user_log_write_start(myDltLcContext,auStack_840,2), 0 < iVar3)))) {
      dlt_user_log_write_string
                (auStack_840,"LC: Register SystemFailureSpySession : Error received : ");
      dlt_user_log_write_int32(auStack_840,iVar2);
      dlt_user_log_write_finish(auStack_840);
    }
    FUN_0001f92c(4);
    local_93c[0] = 8;
    LcSetEmergencyDownState(1);
    iVar2 = NsmSetData(1,local_93c,4);
    if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
       (iVar3 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar3)) {
      dlt_user_log_write_string(auStack_840,"LC: EMERGENCY DOWN:");
      dlt_user_log_write_finish(auStack_840);
    }
    if (((iVar2 != 1) && (myDltLcContext._8_4_ != 0)) &&
       (('\x01' < *(char *)myDltLcContext._8_4_ &&
        (iVar3 = dlt_user_log_write_start(myDltLcContext,auStack_840,2), 0 < iVar3)))) {
      dlt_user_log_write_string(auStack_840,"LC: NSM NsmSetData return error:");
      dlt_user_log_write_int32(auStack_840,iVar2);
      dlt_user_log_write_finish(auStack_840);
    }
    goto LAB_00024f18;
  case 8:
    break;
  case 9:
    break;
  case 10:
    break;
  case 0xb:
    if (uVar4 != 2) {
      if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
         (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_840,"LC: popup message received: 0x");
        dlt_user_log_write_raw(auStack_840,local_a36,1);
        dlt_user_log_write_finish(auStack_840);
      }
      if (((local_a36[0] == 0x81) || (local_a36[0] == 0x86)) &&
         (local_93c[0] = 0, DAT_0003ff70 != 1)) {
        DAT_0003ff70 = 1;
        iVar2 = pthread_create(local_93c,(pthread_attr_t *)0x0,(__start_routine *)&LAB_0001fc74,
                               (void *)0x0);
        if (iVar2 == 0) {
          if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
             (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar2)) {
            dlt_user_log_write_string
                      (auStack_840,
                       "LC: LcExecuteBoostSSWHMIScript: LcThread_boostSSWHMI thread created ");
            dlt_user_log_write_finish(auStack_840);
          }
        }
        else {
          DAT_0003ff70 = 0;
          if (((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) &&
             (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,2), 0 < iVar2)) {
            dlt_user_log_write_string
                      (auStack_840,
                       "LC: LcExecuteBoostSSWHMIScript: Thread LcThread_boostSSWHMI create failed: "
                      );
            dlt_user_log_write_int32(auStack_840,&LAB_0001fc74);
            dlt_user_log_write_string(auStack_840,"!!");
            dlt_user_log_write_finish(auStack_840);
          }
        }
      }
      FUN_000214b4(1,local_a36[0]);
    }
    goto LAB_00024f18;
  case 0xc:
    break;
  case 0xd:
    break;
  case 0xe:
    break;
  case 0xf:
    break;
  case 0x10:
    if (uVar4 != 2) {
      if (((myDltLcContext._8_4_ != 0) && ('\x02' < *(char *)myDltLcContext._8_4_)) &&
         (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,3), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_840,"LC: Received new Keyboard COM Lost message : 0x");
        dlt_user_log_write_raw(auStack_840,&local_a38,1);
        dlt_user_log_write_finish(auStack_840);
      }
      bVar1 = local_a36[0];
      if ((local_a36[0] & 1) == 0) {
        FUN_000214b4(3,1);
        if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
           (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_840,"LC: Setting FMUXComLostState to LcFMUXComOK");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      else {
        FUN_000214b4(3,2);
        if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
           (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_840,"LC: Setting FMUXComLostState to LcFMUXComLost");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      if ((bVar1 & 6) == 0) {
        FUN_000214b4(4,1);
        if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
           (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_840,"LC: Setting HDCComLostState to LcHDCComOK");
          dlt_user_log_write_finish(auStack_840);
        }
      }
      else {
        FUN_000214b4(4,2);
        if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
           (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar2)) {
          dlt_user_log_write_string(auStack_840,"LC: Setting HDCComLostState to LcHDCComLost");
          dlt_user_log_write_finish(auStack_840);
        }
      }
    }
    goto LAB_00024f18;
  case 0x11:
    goto LAB_00025008;
  }
  if (((myDltLcContext._8_4_ != 0) && ('\x02' < *(char *)myDltLcContext._8_4_)) &&
     (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_840,3), 0 < iVar2)) {
    dlt_user_log_write_string(auStack_840,"LC: RTP unknown message");
    dlt_user_log_write_finish(auStack_840);
  }
  goto LAB_00024f18;
LAB_00025008:
  SendLVDS_Command(4);
  FUN_0001f92c(5);
  local_93c[0] = 8;
  iVar2 = NsmSetData(1,local_93c,4);
  if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
     (iVar3 = dlt_user_log_write_start(myDltLcContext,auStack_840,4), 0 < iVar3)) {
    dlt_user_log_write_string(auStack_840,"LC: FAST SHUTDOWN:");
    dlt_user_log_write_finish(auStack_840);
  }
  if (((iVar2 != 1) && (myDltLcContext._8_4_ != 0)) &&
     (('\x01' < *(char *)myDltLcContext._8_4_ &&
      (iVar3 = dlt_user_log_write_start(myDltLcContext,auStack_840,2), 0 < iVar3)))) {
    dlt_user_log_write_string(auStack_840,"LC: NSM NsmSetData return error:");
    dlt_user_log_write_int32(auStack_840,iVar2);
    dlt_user_log_write_finish(auStack_840);
  }
  LcSetEmergencyDownStWithoutSpy(1);
  goto LAB_00024f18;
}



//==== LcSwitchOffDisplay @ 00026250 size=8

void LcSwitchOffDisplay(void)

{
  SendLVDS_Command(0);
  return;
}



//==== LcActionWhenVisualOffIsReached @ 00026258 size=336

void LcActionWhenVisualOffIsReached(void)

{
  int iVar1;
  undefined1 auStack_830 [2];
  undefined1 local_82e;
  
  if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_830,"LC StM: actionWhenVisualOffIsReached() ");
    dlt_user_log_write_finish(auStack_830);
  }
  pthread_mutex_lock((pthread_mutex_t *)lcTimerSourceMutex);
  if (DAT_0003ffac != 0) {
    g_source_destroy();
    g_source_unref(DAT_0003ffac);
    DAT_0003ffac = 0;
  }
  pthread_mutex_unlock((pthread_mutex_t *)lcTimerSourceMutex);
  iVar1 = LcGetCurrentHmiState();
  if (iVar1 == 1) {
    LcSwitchOffDisplay();
  }
  memcpy(auStack_830,&DAT_00031da8,3);
  local_82e = 3;
  LcSendMessageToNec(auStack_830,3);
  if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4), 0 < iVar1)) {
    dlt_user_log_write_string
              (auStack_830,
               "LC StM: LcActionWhenVisualOffIsReached - LcTimeOutAppManagerAck stopped ");
    dlt_user_log_write_finish(auStack_830);
  }
  LcSEMUpdateParameter(0,"Current State VISUAL OFF");
  return;
}



//==== LcSwitchOnDisplay @ 000263c8 size=8

void LcSwitchOnDisplay(void)

{
  SendLVDS_Command(1);
  return;
}



//==== LcActionWhenOnUserIsReached @ 000263d0 size=336

void LcActionWhenOnUserIsReached(void)

{
  int iVar1;
  undefined1 auStack_830 [2];
  undefined1 local_82e;
  
  if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_830,"LC StM: actionWhenOnUserIsReached() ");
    dlt_user_log_write_finish(auStack_830);
  }
  pthread_mutex_lock((pthread_mutex_t *)lcTimerSourceMutex);
  if (DAT_0003ffac != 0) {
    g_source_destroy();
    g_source_unref(DAT_0003ffac);
    DAT_0003ffac = 0;
  }
  pthread_mutex_unlock((pthread_mutex_t *)lcTimerSourceMutex);
  iVar1 = LcGetCurrentHmiState();
  if (iVar1 == 1) {
    LcSwitchOnDisplay();
  }
  memcpy(auStack_830,&DAT_00031da8,3);
  local_82e = 2;
  LcSendMessageToNec(auStack_830,3);
  if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4), 0 < iVar1)) {
    dlt_user_log_write_string
              (auStack_830,"LC StM: LcActionWhenOnUserIsReached - LcTimeOutAppManagerAck stopped ");
    dlt_user_log_write_finish(auStack_830);
  }
  LcSEMUpdateParameter(0,"Current State USER ON");
  return;
}



//==== WaitStateMachineToStart @ 00026540 size=780

undefined4 WaitStateMachineToStart(void)

{
  int iVar1;
  undefined4 uVar2;
  timespec local_838;
  undefined1 auStack_830 [2072];
  
  local_838.tv_sec = 0;
  local_838.tv_nsec = 0;
  clock_gettime(1,&local_838);
  local_838.tv_sec = local_838.tv_sec + 5;
  if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_830,"LC: WaitStateMachineToStart");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  pthread_mutex_lock((pthread_mutex_t *)lcStateMachineMutex);
  if (LcStateMachineStarted == 0) {
    iVar1 = pthread_cond_timedwait
                      ((pthread_cond_t *)lcStateMachineCond,(pthread_mutex_t *)lcStateMachineMutex,
                       &local_838);
    if (iVar1 != 0) {
      if (myDltLcContext._8_4_ == 0) {
        uVar2 = 0;
      }
      else {
        uVar2 = 0;
        if ('\x01' < *(char *)myDltLcContext._8_4_) {
          iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_830,"LC: WaitStateMachineToStart timeout or error");
            dlt_user_log_write_finish(auStack_830);
          }
          uVar2 = 0;
        }
      }
      goto LAB_000265dc;
    }
    if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"LC: WaitStateMachineToStart started");
        dlt_user_log_write_finish(auStack_830);
      }
    }
  }
  else if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_830,"LC: WaitStateMachineToStart already started");
      dlt_user_log_write_finish(auStack_830);
    }
    uVar2 = 1;
    goto LAB_000265dc;
  }
  uVar2 = 1;
LAB_000265dc:
  pthread_mutex_unlock((pthread_mutex_t *)lcStateMachineMutex);
  iVar1 = pthread_condattr_destroy((pthread_condattr_t *)&lcStateMachineCondAttr);
  if (((iVar1 != 0) && (myDltLcContext._8_4_ != 0)) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
    if (0 < iVar1) {
      dlt_user_log_write_string
                (auStack_830,"LC: LcReleaseStateMachineSyncResources error cleaning condition attr")
      ;
      dlt_user_log_write_finish(auStack_830);
    }
  }
  iVar1 = pthread_cond_destroy((pthread_cond_t *)lcStateMachineCond);
  if (((iVar1 != 0) && (myDltLcContext._8_4_ != 0)) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
    if (0 < iVar1) {
      dlt_user_log_write_string
                (auStack_830,"LC: LcReleaseStateMachineSyncResources error cleaning condition");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  iVar1 = pthread_mutex_destroy((pthread_mutex_t *)lcStateMachineMutex);
  if (((iVar1 != 0) && (myDltLcContext._8_4_ != 0)) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
    if (0 < iVar1) {
      dlt_user_log_write_string
                (auStack_830,"LC: LcReleaseStateMachineSyncResources error cleaning mutex");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  return uVar2;
}



//==== LcNotifyState @ 00026880 size=1692

void LcNotifyState(undefined4 param_1)

{
  int iVar1;
  pthread_t local_83c;
  undefined1 auStack_838 [2072];
  
  if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_838,"LC: LcNotifyState reached sub-state ");
      dlt_user_log_write_uint32(auStack_838,param_1);
      dlt_user_log_write_finish(auStack_838);
    }
  }
  switch(param_1) {
  case 0:
    pthread_mutex_lock((pthread_mutex_t *)lcTimerSourceMutex);
    if (DAT_0003ffb0 != 0) {
      g_source_destroy();
      g_source_unref(DAT_0003ffb0);
      DAT_0003ffb0 = 0;
    }
    pthread_mutex_unlock((pthread_mutex_t *)lcTimerSourceMutex);
    if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_838,"LC LcStopTimersNotifyState - LcTimeOutFullOp stopped ");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    break;
  case 1:
    pthread_mutex_lock((pthread_mutex_t *)lcTimerSourceMutex);
    if (DAT_0003ffb4 != 0) {
      g_source_destroy();
      g_source_unref(DAT_0003ffb4);
      DAT_0003ffb4 = 0;
    }
    pthread_mutex_unlock((pthread_mutex_t *)lcTimerSourceMutex);
    if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_838,"LC: LcStopTimersNotifyState - timerLUCStore stopped ");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    break;
  case 2:
    iVar1 = LcGetCurrentAppModeState();
    if (iVar1 == 4) {
      pthread_mutex_lock((pthread_mutex_t *)lcTimerSourceMutex);
      if (DAT_0003ffa4 != 0) {
        g_source_destroy();
        g_source_unref(DAT_0003ffa4);
        DAT_0003ffa4 = 0;
      }
      pthread_mutex_unlock((pthread_mutex_t *)lcTimerSourceMutex);
      if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
        if (0 < iVar1) {
          dlt_user_log_write_string
                    (auStack_838,"LC: LcStopTimersNotifyState - LcTimeOutAppShutdown stopped ");
          dlt_user_log_write_finish(auStack_838);
        }
      }
    }
    break;
  case 3:
    pthread_mutex_lock((pthread_mutex_t *)lcTimerSourceMutex);
    if (DAT_0003ffa8 != 0) {
      g_source_destroy();
      g_source_unref(DAT_0003ffa8);
      DAT_0003ffa8 = 0;
    }
    pthread_mutex_unlock((pthread_mutex_t *)lcTimerSourceMutex);
    if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_838,"LC: LcStopTimersNotifyState - LcTimeOutNSMShutdown stopped ");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    break;
  default:
    if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_838,
                   "LC: LcStopTimersNotifyState Shutdown Sub-State does not require a timer to be stopped"
                  );
        dlt_user_log_write_finish(auStack_838);
      }
    }
  }
  if (DAT_0003fee4 == '\x01') {
    local_83c = 0;
    iVar1 = pthread_create(&local_83c,(pthread_attr_t *)0x0,(__start_routine *)&LAB_000274c4,
                           (void *)0x0);
    if (((iVar1 != 0) && (myDltLcContext._8_4_ != 0)) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"LC: Thread create failed: ");
        dlt_user_log_write_int32(auStack_838,local_83c);
        dlt_user_log_write_string(auStack_838,"!!");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    DAT_0003fee4 = '\0';
  }
  switch(param_1) {
  case 0:
    break;
  case 1:
    break;
  case 2:
    break;
  case 3:
    if (DAT_00040001 != '\x01') {
      SEM_DeinitLib();
      DAT_00040001 = '\x01';
    }
    iVar1 = LC_TIMEOUTNSMSHUTDOWN + 0x26ac;
    goto LAB_00026b1c;
  case 4:
    goto LAB_00026b94;
  case 5:
LAB_00026b94:
    if (DAT_00040001 != '\x01') {
      SEM_DeinitLib();
      iVar1 = 300;
      DAT_00040001 = '\x01';
      goto LAB_00026b1c;
    }
    break;
  default:
    if ((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"LC: LcNotifyState Shutdown Sub-State Invalid");
        dlt_user_log_write_finish(auStack_838);
      }
    }
  }
  iVar1 = 300;
LAB_00026b1c:
  pthread_mutex_lock((pthread_mutex_t *)lcTimerSourceMutex);
  if (DAT_0003ff7c == 0) {
    DAT_0003ff7c = g_timeout_source_new(iVar1);
    if ((DAT_0003ff7c == 0) || (LcGMLTreadContext == 0)) {
      if ((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_838,"LC : Notify State timer start error ");
          dlt_user_log_write_finish(auStack_838);
        }
      }
    }
    else {
      g_source_set_callback(DAT_0003ff7c,FUN_00020530,param_1,0);
      iVar1 = g_source_is_destroyed(DAT_0003ff7c);
      if (iVar1 == 1) {
        if ((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
          iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,2);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_838,"LC : timerNotifyState source already destroyed ")
            ;
            dlt_user_log_write_finish(auStack_838);
          }
        }
      }
      else {
        iVar1 = g_source_attach(DAT_0003ff7c,LcGMLTreadContext);
        if (iVar1 == 0) {
          if ((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
            iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,2);
            if (0 < iVar1) {
              dlt_user_log_write_string
                        (auStack_838,
                         "LC : timerNotifyState source was not attached to  LcGMLTreadContext");
              dlt_user_log_write_finish(auStack_838);
            }
          }
        }
        else {
          LcSetNotifySubState(param_1);
        }
      }
    }
  }
  else if ((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,2);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_838,"LC : timerNotifyState source NOT NULL ");
      dlt_user_log_write_finish(auStack_838);
    }
  }
  pthread_mutex_unlock((pthread_mutex_t *)lcTimerSourceMutex);
  return;
}



//==== FUN_00026f90 @ 00026f90 size=192

undefined4 FUN_00026f90(undefined4 param_1)

{
  int iVar1;
  undefined1 auStack_830 [2076];
  
  pthread_mutex_lock((pthread_mutex_t *)lcTimerSourceMutex);
  if (DAT_0003ff68 != 0) {
    g_source_destroy();
    g_source_unref(DAT_0003ff68);
    DAT_0003ff68 = 0;
  }
  pthread_mutex_unlock((pthread_mutex_t *)lcTimerSourceMutex);
  if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_830,"LC: LcFasthutdownTimerCb: Fast Shutdown timeout reached")
    ;
    dlt_user_log_write_finish(auStack_830);
  }
  LcNotifyState(param_1);
  return 0;
}



//==== LcExecuteSDScript @ 00027064 size=1040

void LcExecuteSDScript(int param_1)

{
  int iVar1;
  void *pvVar2;
  int iVar3;
  undefined1 auStack_834 [4];
  undefined1 auStack_830 [2072];
  
  if (DAT_0003ff68 == 0) {
    if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"LC: NSM Shutdown received after timeout");
        dlt_user_log_write_finish(auStack_830);
      }
    }
  }
  else {
    pthread_mutex_lock((pthread_mutex_t *)lcTimerSourceMutex);
    if (DAT_0003ff68 != 0) {
      g_source_destroy();
      g_source_unref(DAT_0003ff68);
      DAT_0003ff68 = 0;
    }
    pthread_mutex_unlock((pthread_mutex_t *)lcTimerSourceMutex);
    if (param_1 == 4) {
      if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_830,"LC: LcExecuteSDScript: Executing :");
          dlt_user_log_write_string(auStack_830,"/usr/bin/ovip-sys-shutdown.sh EMERGENCY");
          dlt_user_log_write_finish(auStack_830);
        }
      }
      iVar1 = system("/usr/bin/ovip-sys-shutdown.sh EMERGENCY");
      if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
        iVar3 = dlt_user_log_write_start(myDltLcContext,auStack_830,4);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_830,"LC: Script ");
          dlt_user_log_write_string(auStack_830,"/usr/bin/ovip-sys-shutdown.sh EMERGENCY");
          dlt_user_log_write_string(auStack_830," finished with status: ");
          dlt_user_log_write_int32(auStack_830,iVar1);
          dlt_user_log_write_finish(auStack_830);
        }
      }
      pvVar2 = memcpy(auStack_834,&DAT_00031db8,2);
      LcSendMessageToNec(pvVar2,2);
      if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_830,"LC: STATE: FastShutdown completed");
          dlt_user_log_write_finish(auStack_830);
        }
      }
      LcSetEmergencyDownState(0);
    }
    else if (param_1 == 5) {
      if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_830,"LC: LcExecuteSDScript: Executing :");
          dlt_user_log_write_string(auStack_830,"/usr/bin/ovip-sys-shutdown.sh FASTSHUTDOWN");
          dlt_user_log_write_finish(auStack_830);
        }
      }
      iVar1 = system("/usr/bin/ovip-sys-shutdown.sh FASTSHUTDOWN");
      if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
        iVar3 = dlt_user_log_write_start(myDltLcContext,auStack_830,4);
        if (0 < iVar3) {
          dlt_user_log_write_string(auStack_830,"LC: Script ");
          dlt_user_log_write_string(auStack_830,"/usr/bin/ovip-sys-shutdown.sh FASTSHUTDOWN");
          dlt_user_log_write_string(auStack_830," finished with status: ");
          dlt_user_log_write_int32(auStack_830,iVar1);
          dlt_user_log_write_finish(auStack_830);
        }
      }
      pvVar2 = memcpy(auStack_834,&DAT_00031dbc,2);
      LcSendMessageToNec(pvVar2,2);
      if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_830,"LC: STATE: FastShutdown Without SPY completed");
          dlt_user_log_write_finish(auStack_830);
        }
      }
      LcSetEmergencyDownStWithoutSpy(0);
    }
    if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"LC: LcExecuteSDScript: Script execution finished");
        dlt_user_log_write_finish(auStack_830);
        return;
      }
    }
  }
  return;
}



//==== LcExecuteRemountScript @ 00027ee4 size=752

void LcExecuteRemountScript(undefined4 param_1)

{
  int iVar1;
  pthread_t local_834;
  undefined1 auStack_830 [2076];
  
  local_834 = 0;
  if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_830,"LC: LcExecuteRemountScript: Executing script: ");
      dlt_user_log_write_uint32(auStack_830,param_1);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  LcSetcurrentRemountScript(param_1);
  DAT_0003ff74 = g_timeout_source_new(1000);
  if ((DAT_0003ff74 == 0) || (LcGMLTreadContext == 0)) {
    if ((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"LC : timerRemountScript start error ");
        dlt_user_log_write_finish(auStack_830);
      }
    }
  }
  else {
    g_source_set_callback(DAT_0003ff74,FUN_0001fdc0,param_1,0);
    iVar1 = g_source_is_destroyed(DAT_0003ff74);
    if (iVar1 == 1) {
      if ((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_830,"LC : timerRemountScript source already destroyed ")
          ;
          dlt_user_log_write_finish(auStack_830);
        }
      }
    }
    else {
      iVar1 = g_source_attach(DAT_0003ff74,LcGMLTreadContext);
      if (((iVar1 == 0) && (myDltLcContext._8_4_ != 0)) && ('\x01' < *(char *)myDltLcContext._8_4_))
      {
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
        if (0 < iVar1) {
          dlt_user_log_write_string
                    (auStack_830,
                     "LC : timerRemountScript source was not attached to  LcGMLTreadContext");
          dlt_user_log_write_finish(auStack_830);
        }
      }
    }
  }
  if (DAT_0003ffa0 != 1) {
    DAT_0003ffa0 = 1;
    iVar1 = pthread_create(&local_834,(pthread_attr_t *)0x0,FUN_00021744,(void *)0x0);
    if (iVar1 == 0) {
      if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4);
        if (0 < iVar1) {
          dlt_user_log_write_string
                    (auStack_830,"LC: LcExecuteRemountScript: LcRemountRORWThread thread created ");
          dlt_user_log_write_finish(auStack_830);
        }
      }
    }
    else {
      if ((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
        if (0 < iVar1) {
          dlt_user_log_write_string
                    (auStack_830,
                     "LC: LcExecuteRemountScript: Thread LcRemountThread create failed: ");
          dlt_user_log_write_int32(auStack_830,local_834);
          dlt_user_log_write_string(auStack_830,"!!");
          dlt_user_log_write_finish(auStack_830);
        }
      }
      DAT_0003ffa0 = 0;
    }
  }
  return;
}



//==== LcExecuteSWLRTimeScript @ 00028210 size=248

void LcExecuteSWLRTimeScript(void)

{
  int iVar1;
  pthread_t local_824;
  undefined1 auStack_820 [2072];
  
  local_824 = 0;
  iVar1 = pthread_create(&local_824,(pthread_attr_t *)0x0,FUN_00020764,(void *)0x0);
  if (iVar1 == 0) {
    if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_820,4);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_820,"LC: LcExecuteSWLRTimeScript: LcStoreTimeThread thread created ");
        dlt_user_log_write_finish(auStack_820);
      }
    }
  }
  else if ((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_820,2);
    if (0 < iVar1) {
      dlt_user_log_write_string
                (auStack_820,"LC: LcExecuteRemountScript: Thread LcStoreTimeThread create failed: ")
      ;
      dlt_user_log_write_int32(auStack_820,local_824);
      dlt_user_log_write_string(auStack_820,"!!");
      dlt_user_log_write_finish(auStack_820);
    }
  }
  return;
}



//==== LcBootSwld @ 00028320 size=180

void LcBootSwld(void)

{
  int iVar1;
  undefined1 auStack_820 [2];
  undefined1 local_81e;
  
  if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_820,4), 0 < iVar1)) {
    dlt_user_log_write_string(auStack_820,"LC StM: LcBootSwld()");
    dlt_user_log_write_finish(auStack_820);
  }
  FUN_000214b4(0,0x50);
  memcpy(auStack_820,&DAT_00031da8,3);
  local_81e = 0x30;
  LcSendMessageToNec(auStack_820,3);
  LcSetCurrentAppModeState(5);
  LcExecuteSWLRTimeScript();
  return;
}



//==== FUN_000283e4 @ 000283e4 size=628

undefined4 FUN_000283e4(void)

{
  int iVar1;
  pthread_t pVar2;
  pthread_t local_834;
  undefined1 auStack_830 [2072];
  
  if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_830,"LC: GMainloop Thread started; thread id: ");
      pVar2 = pthread_self();
      dlt_user_log_write_uint32(auStack_830,pVar2);
      dlt_user_log_write_finish(auStack_830);
    }
  }
  LcGMLTreadContext = g_main_context_new();
  if (LcGMLTreadContext != 0) {
    g_main_context_push_thread_default();
    nsmcMainLoop = g_main_loop_new(LcGMLTreadContext,0);
  }
  iVar1 = pthread_create(&local_834,(pthread_attr_t *)0x0,FUN_00028680,(void *)0x0);
  if (iVar1 == 0) {
LAB_000284d8:
    if (nsmcMainLoop == 0) {
      if (myDltLcContext._8_4_ == 0) {
        return 0;
      }
      if (*(char *)myDltLcContext._8_4_ < '\x02') {
        return 0;
      }
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
      if (iVar1 < 1) {
        return 0;
      }
      dlt_user_log_write_string(auStack_830,"LC: Unable to create GMainloop");
      dlt_user_log_write_finish(auStack_830);
      return 0;
    }
    if (myDltLcContext._8_4_ == 0) goto LAB_000284f8;
  }
  else {
    if (myDltLcContext._8_4_ == 0) {
      if (nsmcMainLoop == 0) {
        return 0;
      }
      goto LAB_000284f8;
    }
    if ('\x01' < *(char *)myDltLcContext._8_4_) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_830,"LC: LcSTMThread error");
        dlt_user_log_write_finish(auStack_830);
      }
      goto LAB_000284d8;
    }
    if (nsmcMainLoop == 0) {
      return 0;
    }
  }
  if ('\x03' < *(char *)myDltLcContext._8_4_) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_830,"LC: GMainloop Thread context set; new main loop");
      dlt_user_log_write_finish(auStack_830);
    }
  }
LAB_000284f8:
  g_main_loop_run(nsmcMainLoop);
  if ((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_830,2);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_830,"LC: GMainloop stopped");
      dlt_user_log_write_finish(auStack_830);
    }
  }
  g_main_loop_unref(nsmcMainLoop);
  if (LcGMLTreadContext != 0) {
    g_main_context_unref();
  }
  return 0;
}



//==== FUN_00028680 @ 00028680 size=396

undefined4 FUN_00028680(void)

{
  int iVar1;
  undefined1 auStack_828 [2072];
  
  if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_828,"LC: thread_StateMachine starts");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  if (LcGMLTreadContext != 0) {
    if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_828,"LC: Context for STM Thread set");
        dlt_user_log_write_finish(auStack_828);
      }
    }
    g_main_context_push_thread_default(LcGMLTreadContext);
  }
  iVar1 = RiCOXFInit(0,0,0,"localhost",0,0,1);
  if (iVar1 != 1) {
    return 0;
  }
  LCInstance_initRelations();
  iVar1 = LCInstance_startBehavior();
  if (((iVar1 != 1) && (myDltLcContext._8_4_ != 0)) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_828,"LC: LcThread_StateMachine start Stm Error");
      dlt_user_log_write_finish(auStack_828);
    }
  }
  RiCOXFStart(0);
  return 0;
}



//==== FUN_00028828 @ 00028828 size=916

void FUN_00028828(uint param_1)

{
  undefined4 uVar1;
  int iVar2;
  undefined1 auStack_830 [2076];
  
  if ((param_1 & 0xfffffff) == 2) {
    if ((param_1 & 0xf0000000) == 0) {
      DAT_00040094 = 1;
    }
    else {
      DAT_00040090 = 1;
    }
    if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_830,4), 0 < iVar2)) {
      dlt_user_log_write_string
                (auStack_830,"LC: StM setf ( PhoneSession , OnstarPhoneSession ) flag values: ");
      dlt_user_log_write_int32(auStack_830,DAT_00040094);
      dlt_user_log_write_string(auStack_830,&DAT_00034efc);
      dlt_user_log_write_int32(auStack_830,DAT_00040090);
      dlt_user_log_write_finish(auStack_830);
    }
    if (DAT_00040090 + DAT_00040094 == 1) {
      if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
         (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_830,4), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_830,"LC: phone on on STM");
        dlt_user_log_write_finish(auStack_830);
      }
      RiC_Create_phoneOn_ev();
      uVar1 = RiCReactive_getEvent();
      iVar2 = RiCReactive_gen(itsLifecycleManagerT,uVar1,0);
      if (((iVar2 == 0) && (myDltLcContext._8_4_ != 0)) &&
         (('\x02' < *(char *)myDltLcContext._8_4_ &&
          (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_830,3), 0 < iVar2)))) {
        dlt_user_log_write_string(auStack_830,"LC: phoneOn not used by StM ");
        uVar1 = RiCReactive_getState(itsLifecycleManagerT);
        dlt_user_log_write_int32(auStack_830,uVar1);
        dlt_user_log_write_finish(auStack_830);
      }
      LcSEMUpdateParameter(3,"Phone State ON");
      return;
    }
  }
  else {
    if ((param_1 & 0xf0000000) == 0) {
      DAT_00040094 = 0;
    }
    else {
      DAT_00040090 = 0;
    }
    if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_830,4), 0 < iVar2)) {
      dlt_user_log_write_string
                (auStack_830,"LC: StM unsetf ( PhoneSession , OnstarPhoneSession ) counter values: "
                );
      dlt_user_log_write_int32(auStack_830,DAT_00040094);
      dlt_user_log_write_string(auStack_830,&DAT_00034efc);
      dlt_user_log_write_int32(auStack_830,DAT_00040090);
      dlt_user_log_write_finish(auStack_830);
    }
    if ((DAT_00040094 == 0) && (DAT_00040090 == 0)) {
      if ((myDltLcContext._8_4_ != 0) &&
         (('\x03' < *(char *)myDltLcContext._8_4_ &&
          (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_830,4), 0 < iVar2)))) {
        dlt_user_log_write_string(auStack_830,"LC: phone off on STM");
        dlt_user_log_write_finish(auStack_830);
      }
      RiC_Create_phoneOff_ev();
      uVar1 = RiCReactive_getEvent();
      iVar2 = RiCReactive_gen(itsLifecycleManagerT,uVar1,0);
      if ((((iVar2 == 0) && (myDltLcContext._8_4_ != 0)) && ('\x02' < *(char *)myDltLcContext._8_4_)
          ) && (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_830,3), 0 < iVar2)) {
        dlt_user_log_write_string(auStack_830,"LC: phoneOff not used by StM ");
        uVar1 = RiCReactive_getState(itsLifecycleManagerT);
        dlt_user_log_write_int32(auStack_830,uVar1);
        dlt_user_log_write_finish(auStack_830);
      }
      LcSEMUpdateParameter(3,"Phone State OFF");
    }
  }
  return;
}



//==== FUN_00028c10 @ 00028c10 size=456

undefined4 FUN_00028c10(void)

{
  int iVar1;
  timespec local_830;
  undefined1 auStack_828 [2076];
  
  local_830.tv_sec = 0;
  local_830.tv_nsec = 0;
  iVar1 = clock_gettime(1,&local_830);
  if (iVar1 == 0) {
    local_830.tv_sec = local_830.tv_sec + 0x28;
    iVar1 = clock_nanosleep(1,1,&local_830,(timespec *)0x0);
    if (((iVar1 != 0) && (myDltLcContext._8_4_ != 0)) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_828,"LC: Postpone stop Lifesign timer failed");
        dlt_user_log_write_finish(auStack_828);
      }
    }
  }
  iVar1 = LcGetSwlUnInterruptInProgress();
  if (iVar1 == 1) {
    if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,4);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_828,
                   "LC: SwlSession is in FIRMWARE state - Node Restart due to ApplicationFailure disabled"
                  );
        dlt_user_log_write_finish(auStack_828);
      }
    }
  }
  else {
    iVar1 = oip_ssw_watchdog_disable();
    if (iVar1 == 0) {
      if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_828,"Stop Lifesign completed");
          dlt_user_log_write_finish(auStack_828);
        }
      }
    }
    else if ((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_828,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_828,"Stop Lifesign could not be requested");
        dlt_user_log_write_finish(auStack_828);
      }
    }
  }
  return 0;
}



//==== NsmcInit @ 00028df0 size=480

uint NsmcInit(void)

{
  uint uVar1;
  int iVar2;
  pthread_t local_82c;
  undefined1 auStack_828 [2076];
  
  local_82c = 0;
  dlt_register_context(myDltLcContext,&DAT_00035084,"LcManager lifecycle");
  if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
    iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_828,4);
    if (0 < iVar2) {
      dlt_user_log_write_string(auStack_828,"LC: DLT trace LC started  \n");
      dlt_user_log_write_finish(auStack_828);
    }
    if (((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) &&
       (iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_828,4), 0 < iVar2)) {
      dlt_user_log_write_string(auStack_828,"LC: LC state machine started by NSM");
      dlt_user_log_write_finish(auStack_828);
      uVar1 = LcInitMutexes();
      goto joined_r0x00028ee4;
    }
  }
  uVar1 = LcInitMutexes();
joined_r0x00028ee4:
  if (uVar1 == 1) {
    iVar2 = pthread_create(&local_82c,(pthread_attr_t *)0x0,FUN_000283e4,(void *)0x0);
    if (iVar2 != 0) {
      if (myDltLcContext._8_4_ == 0) {
        return 0;
      }
      if ('\x01' < *(char *)myDltLcContext._8_4_) {
        iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_828,2);
        if (0 < iVar2) {
          dlt_user_log_write_string(auStack_828,"LC: LcGMLThread error");
          dlt_user_log_write_finish(auStack_828);
        }
      }
      return 0;
    }
    if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
      iVar2 = dlt_user_log_write_start(myDltLcContext,auStack_828,4);
      if (0 < iVar2) {
        dlt_user_log_write_string(auStack_828,"LC: LcGMLThread created");
        dlt_user_log_write_finish(auStack_828);
      }
    }
    uVar1 = WaitStateMachineToStart();
    if (uVar1 == 1) {
      uVar1 = LcInitRtpCom();
      return uVar1 & 0xff;
    }
  }
  return uVar1 & 0xff;
}



//==== NsmcLucRequired @ 00028ff4 size=128

undefined4 NsmcLucRequired(void)

{
  int iVar1;
  undefined1 auStack_820 [2072];
  
  if (((myDltLcContext._8_4_ == 0) || (*(char *)myDltLcContext._8_4_ < '\x04')) ||
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_820,4), iVar1 < 1)) {
    return 1;
  }
  dlt_user_log_write_string(auStack_820,"LC: LC NSM ask LUC");
  dlt_user_log_write_finish(auStack_820);
  return 1;
}



//==== NsmcRequestNodeRestart @ 00029080 size=1680

undefined4 NsmcRequestNodeRestart(undefined4 param_1,undefined4 param_2)

{
  int iVar1;
  char *pcVar2;
  int iVar3;
  char cVar4;
  undefined1 *puVar5;
  char *pcVar6;
  undefined1 *unaff_r10;
  undefined1 auStack_844 [2];
  char local_842;
  pthread_t apStack_840 [2];
  undefined1 auStack_838 [8];
  undefined1 auStack_830 [2064];
  
  memcpy(auStack_844,&DAT_00034d88,3);
  iVar1 = LcGetNextAppModeState();
  if (iVar1 == 0) {
    iVar1 = LcGetCurrentAppModeState();
    pcVar2 = (char *)0x0;
    if (myDltLcContext._8_4_ != 0) {
      if ('\x03' < *(char *)myDltLcContext._8_4_) {
        unaff_r10 = auStack_838;
        iVar3 = dlt_user_log_write_start(myDltLcContext,unaff_r10,4);
        if (0 < iVar3) {
          dlt_user_log_write_string
                    (unaff_r10,"LC: Next AppMode not set during LC - Preserving Current AppMode: ");
          dlt_user_log_write_int32(unaff_r10,iVar1);
          dlt_user_log_write_finish(unaff_r10);
        }
        goto LAB_000290cc;
      }
      goto LAB_000290e4;
    }
  }
  else {
LAB_000290cc:
    pcVar2 = (char *)0x0;
    if (myDltLcContext._8_4_ != 0) {
      if ('\x03' < *(char *)myDltLcContext._8_4_) {
        unaff_r10 = auStack_838;
        iVar3 = dlt_user_log_write_start(myDltLcContext,unaff_r10,4);
        if (0 < iVar3) {
          dlt_user_log_write_string(unaff_r10,"LC: NsmcRequestNodeRestart reason:");
          dlt_user_log_write_int32(unaff_r10,param_1);
          dlt_user_log_write_string(unaff_r10," type: ");
          dlt_user_log_write_uint32(unaff_r10,param_2);
          dlt_user_log_write_string(unaff_r10," NSM application mode: ");
          dlt_user_log_write_int32(unaff_r10,iVar1);
          dlt_user_log_write_finish(unaff_r10);
        }
      }
LAB_000290e4:
      pcVar2 = (char *)myDltLcContext._8_4_;
    }
  }
  switch(param_1) {
  case 1:
    cVar4 = '\0';
    pcVar6 = "Application Failure";
    goto LAB_00029114;
  case 2:
    cVar4 = '\x01';
    pcVar6 = "Diagnosis";
    goto LAB_00029114;
  case 3:
    break;
  case 4:
    break;
  default:
    if (pcVar2 == (char *)0x0) {
      return 0;
    }
    if (*pcVar2 < '\x02') {
      return 0;
    }
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,2);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_838,"LC: NsmcRequestNodeRestart invalid restart reason: ");
      dlt_user_log_write_int32(auStack_838,param_1);
      dlt_user_log_write_finish(auStack_838);
    }
    goto LAB_00029488;
  }
  if (iVar1 == 4) {
    cVar4 = '\x03';
    pcVar6 = "Restart in Normal mode";
  }
  else {
    if (iVar1 != 5) {
      if ((pcVar2 != (char *)0x0) && ('\x01' < *pcVar2)) {
        iVar3 = dlt_user_log_write_start(myDltLcContext,auStack_838,2);
        if (0 < iVar3) {
          dlt_user_log_write_string
                    (auStack_838,"LC: NsmcRequestNodeRestart : applicationMode cannot be handled: ")
          ;
          dlt_user_log_write_int32(auStack_838,iVar1);
          dlt_user_log_write_finish(auStack_838);
        }
LAB_00029488:
        if (((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) &&
           (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,2), 0 < iVar1)) {
          dlt_user_log_write_string
                    (auStack_838,"LC: NsmcRequestNodeRestart system restart could not be requested")
          ;
          dlt_user_log_write_finish(auStack_838);
        }
      }
      return 0;
    }
    pcVar6 = "Restart in SWL mode";
    cVar4 = '\x02';
  }
LAB_00029114:
  if ((pcVar2 != (char *)0x0) && ('\x03' < *pcVar2)) {
    unaff_r10 = auStack_838;
    iVar1 = dlt_user_log_write_start(myDltLcContext,unaff_r10,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(unaff_r10,"LC: system restart requested -param : ");
      dlt_user_log_write_uint8(unaff_r10,cVar4);
      dlt_user_log_write_string(unaff_r10," reason: ");
      dlt_user_log_write_string(unaff_r10,pcVar6);
      dlt_user_log_write_finish(unaff_r10);
    }
  }
  if (cVar4 != '\0') {
    local_842 = cVar4;
    LcSendMessageToNec(auStack_844,3);
    iVar1 = LcGetCurrentAppModeState();
    if (cVar4 == '\x02' && iVar1 != 5) {
      LcExecuteSWLRTimeScript();
    }
    return 1;
  }
  if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
    unaff_r10 = auStack_838;
    iVar1 = dlt_user_log_write_start(myDltLcContext,unaff_r10,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(unaff_r10,"LC: Application failure ");
      dlt_user_log_write_finish(unaff_r10);
    }
  }
  iVar1 = LcGetSwlUnInterruptInProgress();
  if (iVar1 == 1) {
    if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_838,
                   "LC: SwlSession is in FIRMWARE state - Node Restart due to ApplicationFailure disabled"
                  );
        dlt_user_log_write_finish(auStack_838);
      }
    }
  }
  else if (DAT_00040098 == '\0') {
    if (myDltLcContext._8_4_ == 0) {
      unaff_r10 = auStack_830;
    }
    apStack_840[1] = 7;
    if ((myDltLcContext._8_4_ != 0) &&
       (unaff_r10 = auStack_830, '\x03' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
      if (0 < iVar1) {
        dlt_user_log_write_string
                  (auStack_838,"LC Stm: Notifying NSM with NsmNodeState_ShutdownDelay");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    iVar1 = NsmSetData(1,unaff_r10 + -0xc,4);
    if (((iVar1 != 1) && (myDltLcContext._8_4_ != 0)) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
      puVar5 = unaff_r10 + -8;
      iVar3 = dlt_user_log_write_start(myDltLcContext,puVar5,2);
      if (0 < iVar3) {
        dlt_user_log_write_string(puVar5,"LC Stm: NSM NsmSetData return error: ");
        dlt_user_log_write_int32(puVar5,iVar1);
        dlt_user_log_write_finish(puVar5);
      }
    }
    iVar1 = pthread_create(apStack_840,(pthread_attr_t *)0x0,FUN_00028c10,(void *)0x0);
    if (iVar1 == 0) {
      DAT_00040098 = '\x01';
      if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
        puVar5 = unaff_r10 + -8;
        iVar1 = dlt_user_log_write_start(myDltLcContext,puVar5,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(puVar5,"LC: Postpone stop Lifesign thread created");
          dlt_user_log_write_finish(puVar5);
        }
      }
    }
    else {
      if ((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) {
        puVar5 = unaff_r10 + -8;
        iVar1 = dlt_user_log_write_start(myDltLcContext,puVar5,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(puVar5,"LC: Failed to create Postpone stop Lifesign thread");
          dlt_user_log_write_finish(puVar5);
        }
      }
      iVar1 = oip_ssw_watchdog_disable();
      if (((iVar1 != 0) && (myDltLcContext._8_4_ != 0)) && ('\x01' < *(char *)myDltLcContext._8_4_))
      {
        puVar5 = unaff_r10 + -8;
        iVar1 = dlt_user_log_write_start(myDltLcContext,puVar5,2);
        if (0 < iVar1) {
          dlt_user_log_write_string(puVar5,"Stop Lifesign could not be requested");
          dlt_user_log_write_finish(puVar5);
        }
      }
    }
  }
  else if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_838,"LC: Postpone stop Lifesign thread already created");
      dlt_user_log_write_finish(auStack_838);
    }
  }
  LcGetCurrentAppModeState();
  return 1;
}



//==== NsmcSetData @ 0002977c size=5008

undefined4 NsmcSetData(int param_1,byte *param_2,int param_3)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  char *pcVar4;
  uint uVar5;
  undefined1 *puVar6;
  undefined1 auStack_a48 [2];
  undefined1 local_a46;
  undefined1 auStack_a44 [2];
  undefined1 local_a42;
  undefined1 auStack_a40 [516];
  uint local_83c;
  undefined1 auStack_838 [2076];
  
  if (param_2 == (byte *)0x0) {
    return 5;
  }
  if (param_1 == 1) {
    if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"LC: node state : ");
        dlt_user_log_write_int32(auStack_838,*param_2);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    if (param_3 == 4) {
      iVar1 = (uint)param_2[2] * 0x10000 + (uint)param_2[3] * 0x1000000 + (uint)*param_2 +
              (uint)param_2[1] * 0x100;
      if (iVar1 == 5) {
        if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
          iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_838,"LC: FULLY OPERATIONAL from rec NSM");
            dlt_user_log_write_finish(auStack_838);
          }
        }
        LcSetFullyOpperationalState(1);
        RiC_Create_fullOperational_ev();
        uVar2 = RiCReactive_getEvent();
        iVar1 = RiCReactive_gen(itsLifecycleManagerT,uVar2,0);
        if (iVar1 != 0) {
          return 1;
        }
        if (myDltLcContext._8_4_ == 0) {
          return 1;
        }
        if (*(char *)myDltLcContext._8_4_ < '\x03') {
          return 1;
        }
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,3);
        if (iVar1 < 1) {
          return 1;
        }
        dlt_user_log_write_string(auStack_838,"LC: shutdown finished not used by StM ");
        uVar2 = RiCReactive_getState(itsLifecycleManagerT);
        dlt_user_log_write_int32(auStack_838,uVar2);
        dlt_user_log_write_finish(auStack_838);
        return 1;
      }
      if (iVar1 != 10) {
        if (myDltLcContext._8_4_ == 0) {
          return 1;
        }
        if (*(char *)myDltLcContext._8_4_ < '\x03') {
          return 1;
        }
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,3);
        if (iVar1 < 1) {
          return 1;
        }
        dlt_user_log_write_string(auStack_838,"LC: Unknown new mode state from  NSM");
        dlt_user_log_write_finish(auStack_838);
        return 1;
      }
      iVar1 = LcGetEmergencyDownStWithoutSpy();
      if (iVar1 != 0) {
        LcNotifyState(5);
        return 1;
      }
      iVar1 = LcGetEmergencyDownState();
      if (iVar1 != 0) {
        LcNotifyState(4);
        return 1;
      }
      if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_838,"LC: NsmNodeState_Shutdown received from NSM");
          dlt_user_log_write_finish(auStack_838);
        }
      }
      RiC_Create_NsmInShutdown_ev();
      uVar2 = RiCReactive_getEvent();
      iVar1 = RiCReactive_gen(itsLifecycleManagerT,uVar2,0);
      if (iVar1 != 0) {
        return 1;
      }
      if (myDltLcContext._8_4_ == 0) {
        return 1;
      }
      if (*(char *)myDltLcContext._8_4_ < '\x03') {
        return 1;
      }
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,3);
      if (iVar1 < 1) {
        return 1;
      }
      pcVar4 = "LC: NsmInShutdown_ev not used by StM ";
LAB_00029f90:
      dlt_user_log_write_string(auStack_838,pcVar4);
      uVar2 = RiCReactive_getState(itsLifecycleManagerT);
      dlt_user_log_write_int32(auStack_838,uVar2);
      dlt_user_log_write_finish(auStack_838);
      return 1;
    }
    if (myDltLcContext._8_4_ == 0) {
      return 5;
    }
    if (*(char *)myDltLcContext._8_4_ < '\x02') {
      return 5;
    }
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,2);
    if (iVar1 < 1) {
      return 5;
    }
    pcVar4 = "LC: length send by NSM is not right: ";
LAB_00029938:
    dlt_user_log_write_string(auStack_838,pcVar4);
    dlt_user_log_write_int32(auStack_838,param_3);
    dlt_user_log_write_finish(auStack_838);
    return 5;
  }
  if (param_1 == 0) {
    if (param_3 != 4) {
      if (myDltLcContext._8_4_ == 0) {
        return 5;
      }
      if (*(char *)myDltLcContext._8_4_ < '\x02') {
        return 5;
      }
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,2);
      if (iVar1 < 1) {
        return 5;
      }
      pcVar4 = "LC: AppMode length send by NSM is not right:";
      goto LAB_00029938;
    }
    uVar5 = (uint)param_2[2] * 0x10000 + (uint)param_2[3] * 0x1000000 + (uint)*param_2 +
            (uint)param_2[1] * 0x100;
    LcSetNextAppModeState(uVar5);
    if (myDltLcContext._8_4_ == 0) {
      return 1;
    }
    if (*(char *)myDltLcContext._8_4_ < '\x04') {
      return 1;
    }
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
    if (iVar1 < 1) {
      return 1;
    }
    pcVar4 = "LC: NSM next application mode:";
    goto LAB_00029bc4;
  }
  if (param_1 != 3) {
    if (myDltLcContext._8_4_ == 0) {
      return 5;
    }
    if (*(char *)myDltLcContext._8_4_ < '\x02') {
      return 5;
    }
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,2);
    if (iVar1 < 1) {
      return 5;
    }
    dlt_user_log_write_string(auStack_838,"LC: NsmcSetData invalid NSM data type");
    dlt_user_log_write_finish(auStack_838);
    return 5;
  }
  memset(auStack_a40,0,0x208);
  if (param_3 != 0x208) {
    if (myDltLcContext._8_4_ == 0) {
      return 5;
    }
    if (*(char *)myDltLcContext._8_4_ < '\x02') {
      return 5;
    }
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,2);
    if (iVar1 < 1) {
      return 5;
    }
    dlt_user_log_write_string(auStack_838,"LC: NsmcSetData length send by NSM is not right");
    dlt_user_log_write_finish(auStack_838);
    return 5;
  }
  memcpy(auStack_a40,param_2,0x208);
  puVar6 = myDltLcContext;
  if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
    if (0 < iVar1) {
      dlt_user_log_write_string(auStack_838,"LC: NsmcSetData in Session  \n");
      dlt_user_log_write_string(auStack_838,auStack_a40);
      dlt_user_log_write_finish(auStack_838);
    }
  }
  iVar1 = g_strcmp0(auStack_a40,"HmiSessionState");
  if (iVar1 == 0) {
    if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"LC: session Hmi event");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    LcSetCurrentHmiState(local_83c & 0xffff);
    if (local_83c == 3) {
      if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_838,"LC: HmiReadyForDisplay STM");
          dlt_user_log_write_finish(auStack_838);
        }
      }
      RiC_Create_HmiReadyForDisplay_ev();
      uVar2 = RiCReactive_getEvent();
      iVar1 = RiCReactive_gen(itsLifecycleManagerT,uVar2,0);
      if (((iVar1 == 0) && (myDltLcContext._8_4_ != 0)) && ('\x02' < *(char *)myDltLcContext._8_4_))
      {
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,3);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_838,"LC: HmiReadyForDisplay not used by StM ");
          uVar2 = RiCReactive_getState(itsLifecycleManagerT);
          dlt_user_log_write_int32(auStack_838,uVar2);
          dlt_user_log_write_finish(auStack_838);
        }
      }
      LcSEMUpdateParameter(1,"HMI State READY");
      return 1;
    }
    if (local_83c == 2) {
      if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_838,"LC: HmiNotReadyForDisplay STM");
          dlt_user_log_write_finish(auStack_838);
        }
      }
      RiC_Create_HmiNotReadyForDisplay_ev();
      uVar2 = RiCReactive_getEvent();
      iVar1 = RiCReactive_gen(itsLifecycleManagerT,uVar2,0);
      if (((iVar1 == 0) && (myDltLcContext._8_4_ != 0)) && ('\x02' < *(char *)myDltLcContext._8_4_))
      {
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,3);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_838,"LC: HmiNotReadyForDisplay not used by StM ");
          uVar2 = RiCReactive_getState(itsLifecycleManagerT);
          dlt_user_log_write_int32(auStack_838,uVar2);
          dlt_user_log_write_finish(auStack_838);
        }
      }
      LcSEMUpdateParameter(1,"HMI State NOT READY");
      return 1;
    }
    if (local_83c == 1) {
      if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_838,"LC: hmi session is in state HmiNotStarted STM");
          dlt_user_log_write_finish(auStack_838);
        }
      }
      LcSEMUpdateParameter(1,"HMI State NOT STARTED");
      return 1;
    }
    if (myDltLcContext._8_4_ == 0) {
      return 1;
    }
    if (*(char *)myDltLcContext._8_4_ < '\x02') {
      return 1;
    }
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,2);
    if (iVar1 < 1) {
      return 1;
    }
    dlt_user_log_write_string(auStack_838,"LC: NsmcSetData() Hmi event Error !!!");
    dlt_user_log_write_finish(auStack_838);
    return 1;
  }
  iVar1 = g_strcmp0(auStack_a40,"AppSessionState");
  if (iVar1 != 0) {
    iVar1 = g_strcmp0(auStack_a40,"PhoneSession");
    if (iVar1 == 0) {
      FUN_00028828(local_83c);
      return 1;
    }
    iVar1 = g_strcmp0(auStack_a40,"OnstarPhoneSession");
    if (iVar1 == 0) {
      FUN_00028828(local_83c | 0xf0000000);
      return 1;
    }
    iVar1 = g_strcmp0(auStack_a40,"PlatformSupplySession");
    if (iVar1 == 0) {
      if (local_83c == 2) {
        if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
          iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_838,"LC: Vlow in progress");
            dlt_user_log_write_finish(auStack_838);
          }
        }
        LcSEMUpdateParameter(4,"Vlow in progress");
        SendLVDS_Command(2);
        return 1;
      }
      if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
        if (0 < iVar1) {
          dlt_user_log_write_string(auStack_838,"LC: Vlow NOT in progress");
          dlt_user_log_write_finish(auStack_838);
        }
      }
      LcSEMUpdateParameter(4,"Vlow not in progress");
      SendLVDS_Command(3);
      return 1;
    }
    iVar1 = g_strcmp0(auStack_a40,"SwlSession");
    if (iVar1 != 0) {
      iVar1 = g_strcmp0(auStack_a40,"PopupLcSession");
      if (iVar1 == 0) {
        if (local_83c != 0xff) {
          return 1;
        }
        if (DAT_0003ff30 != '\x01') {
          return 1;
        }
        if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
          iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_838,"LC: HMIReady to receive popup requests");
            dlt_user_log_write_finish(auStack_838);
          }
        }
        RiC_Create_sendHmiPopupReady_ev();
        uVar2 = RiCReactive_getEvent();
        iVar1 = RiCReactive_gen(itsLifecycleManagerT,uVar2,0);
        if (((iVar1 == 0) && (myDltLcContext._8_4_ != 0)) &&
           ('\x02' < *(char *)myDltLcContext._8_4_)) {
          iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,3);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_838,"LC: HMIReady to receive popup not used by StM ");
            uVar2 = RiCReactive_getState(itsLifecycleManagerT);
            dlt_user_log_write_int32(auStack_838,uVar2);
            dlt_user_log_write_finish(auStack_838);
          }
        }
        DAT_0003ff30 = 0;
        return 1;
      }
      iVar1 = g_strcmp0(auStack_a40,"AudioLUCRegisterSession");
      if (iVar1 == 0) {
        if (local_83c != 2) {
          LcSetAudioLUCSessionState();
          return 1;
        }
        if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
          iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_838,"LC: Audio LUC stored");
            dlt_user_log_write_finish(auStack_838);
          }
        }
        LcSetAudioLUCSessionState(1);
        RiC_Create_registeredWithLUC_ev();
        uVar2 = RiCReactive_getEvent();
        iVar1 = RiCReactive_gen(itsLifecycleManagerT,uVar2,0);
        if (iVar1 != 0) {
          return 1;
        }
        if (myDltLcContext._8_4_ == 0) {
          return 1;
        }
        if (*(char *)myDltLcContext._8_4_ < '\x03') {
          return 1;
        }
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,3);
        if (iVar1 < 1) {
          return 1;
        }
        pcVar4 = "LC: registerWithLUC Audio LUC not used by StM ";
      }
      else {
        iVar1 = g_strcmp0(auStack_a40,"ForegroundLUCRegisterSession");
        if (iVar1 != 0) {
          iVar1 = g_strcmp0(auStack_a40,"NodeSystemMemorySession");
          if (iVar1 != 0) {
            if (myDltLcContext._8_4_ == 0) {
              return 1;
            }
            if (*(char *)myDltLcContext._8_4_ < '\x03') {
              return 1;
            }
            iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,3);
            if (iVar1 < 1) {
              return 1;
            }
            dlt_user_log_write_string(auStack_838,"LC: unused session change received in LC");
            dlt_user_log_write_finish(auStack_838);
            return 1;
          }
          if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
            iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
            if (0 < iVar1) {
              dlt_user_log_write_string
                        (auStack_838,
                         "LC:LcScNodeSystemMemorySessionState session Node System Memory event");
              dlt_user_log_write_finish(auStack_838);
            }
          }
          if (local_83c == 5) {
            iVar1 = system("/usr/bin/top -bn 1 | /usr/bin/logger ");
            if (iVar1 != 0) {
              entry("LC:LcScNodeSystemMemorySessionState dump top failed ");
            }
            iVar1 = system("/bin/cat /proc/meminfo > /tmp/crash_reports/meminfo_dump");
            if (iVar1 != 0) {
              entry("LC:LcScNodeSystemMemorySessionState dump meminfo failed ");
            }
            iVar1 = system("/bin/cat /proc/vmstat > /tmp/crash_reports/vmstat_dump");
            if (iVar1 != 0) {
              entry("LC:LcScNodeSystemMemorySessionState dump vmstat failed ");
            }
            if ((*(char **)(puVar6 + 8) != (char *)0x0) && ('\x03' < **(char **)(puVar6 + 8))) {
              iVar1 = dlt_user_log_write_start(puVar6,auStack_838,4);
              if (0 < iVar1) {
                dlt_user_log_write_string
                          (auStack_838,
                           "LC:LcScNodeSystemMemorySessionState  Node System Memory reached hard cap...request restart"
                          );
                dlt_user_log_write_finish(auStack_838);
              }
            }
            NsmcRequestNodeRestart(1,2);
            return 1;
          }
          if (myDltLcContext._8_4_ == 0) {
            return 1;
          }
          if (*(char *)myDltLcContext._8_4_ < '\x02') {
            return 1;
          }
          iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,2);
          if (iVar1 < 1) {
            return 1;
          }
          dlt_user_log_write_string(auStack_838,"LC:LcScNodeSystemMemorySessionState ignored");
          dlt_user_log_write_finish(auStack_838);
          return 1;
        }
        if (local_83c != 2) {
          LcSetForegroundLUCSessionState(0);
          return 1;
        }
        if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
          iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_838,"LC: Foregorund LUC stored");
            dlt_user_log_write_finish(auStack_838);
          }
        }
        LcSetForegroundLUCSessionState(1);
        RiC_Create_registeredWithLUC_ev();
        uVar2 = RiCReactive_getEvent();
        iVar1 = RiCReactive_gen(itsLifecycleManagerT,uVar2,0);
        if (iVar1 != 0) {
          return 1;
        }
        if (myDltLcContext._8_4_ == 0) {
          return 1;
        }
        if (*(char *)myDltLcContext._8_4_ < '\x03') {
          return 1;
        }
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,3);
        if (iVar1 < 1) {
          return 1;
        }
        pcVar4 = "LC: registerWithLUC Foreground LUC not used by StM ";
      }
      goto LAB_00029f90;
    }
    iVar1 = LcGetCurrentAppModeState();
    memcpy(auStack_a48,&DAT_00034d8c,3);
    memcpy(auStack_a44,&DAT_00034d90,3);
    if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
      iVar3 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
      if (0 < iVar3) {
        dlt_user_log_write_string(auStack_838,"LC: NsmInterface() Received new SwlSessionState ");
        dlt_user_log_write_int32(auStack_838,local_83c);
        dlt_user_log_write_finish(auStack_838);
      }
    }
    iVar3 = LcGetSwlSecurityInProgress();
    if (iVar3 != 0) {
      if (local_83c == 6) goto LAB_0002a4b8;
      if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
        iVar3 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
        if (0 < iVar3) {
          dlt_user_log_write_string
                    (auStack_838,"LC: LcScSwlSessionState() SWLD Security update is canceled");
          dlt_user_log_write_finish(auStack_838);
        }
      }
      local_a42 = 5;
      LcSendMessageToNec(auStack_a44,3);
      LcSetSwlSecurityInProgress(0);
    }
    if (local_83c == 2) {
      if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
        iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
        if (0 < iVar1) {
          dlt_user_log_write_string
                    (auStack_838,
                     "LC: LcScSwlSessionState () inform VuC of SWLD Start of critical section");
          dlt_user_log_write_finish(auStack_838);
        }
      }
      LcSendMessageToNec(auStack_a48,3);
      LcSetSwlUnInterruptInProgress(1);
      return 1;
    }
LAB_0002a4b8:
    iVar3 = LcGetSwlUnInterruptInProgress();
    if (iVar3 == 1) {
      if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
        iVar3 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
        if (0 < iVar3) {
          dlt_user_log_write_string
                    (auStack_838,"LC: LcScSwlSessionState() SWLD exited uninterruptible state");
          dlt_user_log_write_finish(auStack_838);
        }
      }
      local_a46 = 0;
      LcSendMessageToNec(auStack_a48,3);
      LcSetSwlUnInterruptInProgress(0);
    }
    if (iVar1 == 4) {
      if (local_83c == 4) {
        LcSetSwlDataInProgress(1);
        LcExecuteRemountScript(0);
        return 1;
      }
      if (local_83c == 1) {
        iVar1 = LcGetSwlDataInProgress();
        if (iVar1 == 1) {
          LcSetSwlDataInProgress(0);
          LcExecuteRemountScript(1);
          return 1;
        }
        return 1;
      }
    }
    if (local_83c != 6) {
      return 1;
    }
    LcSendMessageToNec(auStack_a44,3);
    LcSetSwlSecurityInProgress(1);
    if (myDltLcContext._8_4_ == 0) {
      return 1;
    }
    if (*(char *)myDltLcContext._8_4_ < '\x04') {
      return 1;
    }
    iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
    if (iVar1 < 1) {
      return 1;
    }
    dlt_user_log_write_string
              (auStack_838,"LC: LcScSwlSessionState() SWLD Security update in progess");
    dlt_user_log_write_finish(auStack_838);
    return 1;
  }
  iVar1 = LcGetAppManagerState();
  if (iVar1 == 0) {
    if ((myDltLcContext._8_4_ != 0) && ('\x03' < *(char *)myDltLcContext._8_4_)) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"LC: appMgrStarted");
        dlt_user_log_write_finish(auStack_838);
      }
    }
    LcSetAppManagerState(1);
LAB_00029b84:
    if (myDltLcContext._8_4_ == 0) {
      return 1;
    }
  }
  else {
    if (local_83c == 0x20) {
      RiC_Create_AppInOnUser_ev();
    }
    else if (local_83c == 0x30) {
      RiC_Create_AppInVisualOff_ev();
    }
    else {
      if (local_83c != 0x10) {
        if (((local_83c != 0x50) && (myDltLcContext._8_4_ != 0)) &&
           ('\x02' < *(char *)myDltLcContext._8_4_)) {
          iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,3);
          if (0 < iVar1) {
            dlt_user_log_write_string(auStack_838,"LC: unknown mode return by AppFmk !!!");
            dlt_user_log_write_finish(auStack_838);
          }
        }
        goto LAB_00029b84;
      }
      RiC_Create_AppInShutdown_ev();
    }
    uVar2 = RiCReactive_getEvent();
    iVar1 = RiCReactive_gen(itsLifecycleManagerT,uVar2,0);
    if (iVar1 != 0) goto LAB_00029b84;
    if (myDltLcContext._8_4_ == 0) {
      return 1;
    }
    if ('\x01' < *(char *)myDltLcContext._8_4_) {
      iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,2);
      if (0 < iVar1) {
        dlt_user_log_write_string(auStack_838,"LC: LcHandleAppFmkAck one event not used by StM ");
        uVar2 = RiCReactive_getState(itsLifecycleManagerT);
        dlt_user_log_write_int32(auStack_838,uVar2);
        dlt_user_log_write_finish(auStack_838);
      }
      goto LAB_00029b84;
    }
  }
  if (*(char *)myDltLcContext._8_4_ < '\x04') {
    return 1;
  }
  iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_838,4);
  if (iVar1 < 1) {
    return 1;
  }
  pcVar4 = "LC: NsmInterface new app state  \n";
  uVar5 = local_83c;
LAB_00029bc4:
  dlt_user_log_write_string(auStack_838,pcVar4);
  dlt_user_log_write_int32(auStack_838,uVar5);
  dlt_user_log_write_finish(auStack_838);
  return 1;
}



//==== NsmcGetInterfaceVersion @ 0002ac18 size=128

undefined4 NsmcGetInterfaceVersion(void)

{
  int iVar1;
  undefined1 auStack_820 [2072];
  
  if (((myDltLcContext._8_4_ == 0) || (*(char *)myDltLcContext._8_4_ < '\x04')) ||
     (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_820,4), iVar1 < 1)) {
    return 0x1040000;
  }
  dlt_user_log_write_string(auStack_820,"LC: NsmcGetInterfaceVersion called ");
  dlt_user_log_write_finish(auStack_820);
  return 0x1040000;
}



//==== LcSetEmergencyDownState @ 0002aca4 size=56

void LcSetEmergencyDownState(undefined1 param_1)

{
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  DAT_0004009c = param_1;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return;
}



//==== LcGetEmergencyDownState @ 0002ace8 size=60

undefined1 LcGetEmergencyDownState(void)

{
  undefined1 uVar1;
  
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  uVar1 = DAT_0004009c;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return uVar1;
}



//==== LcSetEmergencyDownStWithoutSpy @ 0002ad30 size=56

void LcSetEmergencyDownStWithoutSpy(undefined1 param_1)

{
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  DAT_0004009d = param_1;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return;
}



//==== LcGetEmergencyDownStWithoutSpy @ 0002ad74 size=60

undefined1 LcGetEmergencyDownStWithoutSpy(void)

{
  undefined1 uVar1;
  
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  uVar1 = DAT_0004009d;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return uVar1;
}



//==== LcSetAppManagerState @ 0002adbc size=96

void LcSetAppManagerState(int param_1)

{
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  DAT_0004009e = (undefined1)param_1;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  if (param_1 == 1) {
    LcSEMUpdateParameter(2,"AppManager STARTED");
    return;
  }
  LcSEMUpdateParameter(2,"AppManager STOPPED");
  return;
}



//==== LcGetAppManagerState @ 0002ae30 size=60

undefined1 LcGetAppManagerState(void)

{
  undefined1 uVar1;
  
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  uVar1 = DAT_0004009e;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return uVar1;
}



//==== LcSetFullyOpperationalState @ 0002ae78 size=56

void LcSetFullyOpperationalState(undefined1 param_1)

{
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  DAT_0004009f = param_1;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return;
}



//==== LcGetFullyOpperationalState @ 0002aebc size=60

undefined1 LcGetFullyOpperationalState(void)

{
  undefined1 uVar1;
  
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  uVar1 = DAT_0004009f;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return uVar1;
}



//==== LcSetCurrentHmiState @ 0002af04 size=56

void LcSetCurrentHmiState(undefined2 param_1)

{
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  DAT_0003ff34 = param_1;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return;
}



//==== LcGetCurrentHmiState @ 0002af48 size=60

undefined2 LcGetCurrentHmiState(void)

{
  undefined2 uVar1;
  
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  uVar1 = DAT_0003ff34;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return uVar1;
}



//==== LcSetNextAppModeState @ 0002af90 size=56

void LcSetNextAppModeState(undefined4 param_1)

{
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  DAT_000400a0 = param_1;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return;
}



//==== LcGetNextAppModeState @ 0002afd4 size=56

undefined4 LcGetNextAppModeState(void)

{
  undefined4 uVar1;
  
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  uVar1 = DAT_000400a0;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return uVar1;
}



//==== LcSetCurrentAppModeState @ 0002b018 size=56

void LcSetCurrentAppModeState(undefined4 param_1)

{
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  DAT_0003ff38 = param_1;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return;
}



//==== LcGetCurrentAppModeState @ 0002b05c size=56

undefined4 LcGetCurrentAppModeState(void)

{
  undefined4 uVar1;
  
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  uVar1 = DAT_0003ff38;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return uVar1;
}



//==== LcGetSwlUnInterruptInProgress @ 0002b0a0 size=60

undefined1 LcGetSwlUnInterruptInProgress(void)

{
  undefined1 uVar1;
  
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  uVar1 = DAT_000400a4;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return uVar1;
}



//==== LcSetSwlUnInterruptInProgress @ 0002b0e8 size=56

void LcSetSwlUnInterruptInProgress(undefined1 param_1)

{
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  DAT_000400a4 = param_1;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return;
}



//==== LcGetSwlDataInProgress @ 0002b12c size=60

undefined1 LcGetSwlDataInProgress(void)

{
  undefined1 uVar1;
  
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  uVar1 = DAT_000400a5;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return uVar1;
}



//==== LcSetSwlDataInProgress @ 0002b174 size=56

void LcSetSwlDataInProgress(undefined1 param_1)

{
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  DAT_000400a5 = param_1;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return;
}



//==== LcGetSwlSecurityInProgress @ 0002b1b8 size=60

undefined1 LcGetSwlSecurityInProgress(void)

{
  undefined1 uVar1;
  
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  uVar1 = DAT_000400a6;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return uVar1;
}



//==== LcSetSwlSecurityInProgress @ 0002b200 size=56

void LcSetSwlSecurityInProgress(undefined1 param_1)

{
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  DAT_000400a6 = param_1;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return;
}



//==== initStoreDataMutex @ 0002b244 size=140

undefined4 initStoreDataMutex(void)

{
  int iVar1;
  undefined4 uVar2;
  undefined1 auStack_820 [2072];
  
  iVar1 = pthread_mutex_init((pthread_mutex_t *)storeDataMutex,(pthread_mutexattr_t *)0x0);
  if (iVar1 == 0) {
    uVar2 = 1;
  }
  else {
    if (((myDltLcContext._8_4_ != 0) && ('\x01' < *(char *)myDltLcContext._8_4_)) &&
       (iVar1 = dlt_user_log_write_start(myDltLcContext,auStack_820,2), 0 < iVar1)) {
      dlt_user_log_write_string(auStack_820,"LC: Cannot initialize mutex");
      dlt_user_log_write_finish(auStack_820);
    }
    uVar2 = 0;
  }
  return uVar2;
}



//==== LcSetAudioLUCSessionState @ 0002b2e0 size=56

void LcSetAudioLUCSessionState(undefined1 param_1)

{
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  DAT_000400a7 = param_1;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return;
}



//==== LcGetAudioLUCSessionState @ 0002b324 size=60

undefined1 LcGetAudioLUCSessionState(void)

{
  undefined1 uVar1;
  
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  uVar1 = DAT_000400a7;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return uVar1;
}



//==== LcSetForegroundLUCSessionState @ 0002b36c size=56

void LcSetForegroundLUCSessionState(undefined1 param_1)

{
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  DAT_000400a8 = param_1;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return;
}



//==== LcGetForegroundLUCSessionState @ 0002b3b0 size=60

undefined1 LcGetForegroundLUCSessionState(void)

{
  undefined1 uVar1;
  
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  uVar1 = DAT_000400a8;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return uVar1;
}



//==== LcSetNotifySubState @ 0002b3f8 size=56

void LcSetNotifySubState(undefined4 param_1)

{
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  DAT_0003ff3c = param_1;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return;
}



//==== LcGetNotifySubState @ 0002b43c size=56

undefined4 LcGetNotifySubState(void)

{
  undefined4 uVar1;
  
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  uVar1 = DAT_0003ff3c;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return uVar1;
}



//==== LcSetcurrentRemountScript @ 0002b480 size=56

void LcSetcurrentRemountScript(undefined4 param_1)

{
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  DAT_0003ff40 = param_1;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return;
}



//==== LcGetcurrentRemountScript @ 0002b4c4 size=56

undefined4 LcGetcurrentRemountScript(void)

{
  undefined4 uVar1;
  
  pthread_mutex_lock((pthread_mutex_t *)storeDataMutex);
  uVar1 = DAT_0003ff40;
  pthread_mutex_unlock((pthread_mutex_t *)storeDataMutex);
  return uVar1;
}



//==== RiCTimeout_getMemPoolNextChunk @ 0002b508 size=12

undefined4 RiCTimeout_getMemPoolNextChunk(int param_1)

{
  undefined4 uVar1;
  
  uVar1 = 0;
  if (param_1 != 0) {
    uVar1 = *(undefined4 *)(param_1 + 0x14);
  }
  return uVar1;
}



//==== RiCTimeout_setMemPoolNextChunk @ 0002b514 size=12

void RiCTimeout_setMemPoolNextChunk(int param_1,undefined4 param_2)

{
  if (param_1 != 0) {
    *(undefined4 *)(param_1 + 0x14) = param_2;
  }
  return;
}



//==== RiCTimeout_RiCMemoryPoolIsEmpty @ 0002b520 size=12

void RiCTimeout_RiCMemoryPoolIsEmpty(void)

{
  RiCNotifyToError("RiCTimeout - Memory pool is empty.");
  return;
}



//==== RiCTimeout_myRiCMemoryAllocator @ 0002b530 size=124

undefined * RiCTimeout_myRiCMemoryAllocator(void)

{
  if (DAT_000400ac == '\0') {
    DAT_000400ac = '\x01';
    RiCMemoryAllocator_init
              (&DAT_000400b0,&DAT_000400f8,0x2c,0,0,1,RiCTimeout_getMemPoolNextChunk,
               RiCTimeout_setMemPoolNextChunk,RiCTimeout_RiCMemoryPoolIsEmpty);
  }
  return &DAT_000400b0;
}



//==== RiCTimeout_MemPoolSetIncrement @ 0002b5c4 size=36

void RiCTimeout_MemPoolSetIncrement(undefined4 param_1)

{
  int iVar1;
  
  iVar1 = RiCTimeout_myRiCMemoryAllocator();
  if (iVar1 != 0) {
    *(undefined4 *)(iVar1 + 0x3c) = param_1;
  }
  return;
}



//==== RiCTimeout_CallMemPoolIsEmpty @ 0002b5dc size=36

void RiCTimeout_CallMemPoolIsEmpty(undefined1 param_1)

{
  int iVar1;
  
  iVar1 = RiCTimeout_myRiCMemoryAllocator();
  if (iVar1 != 0) {
    *(undefined1 *)(iVar1 + 0x45) = param_1;
  }
  return;
}



//==== RiCTimeout_SetMemoryAllocator @ 0002b5f4 size=40

void RiCTimeout_SetMemoryAllocator(int param_1)

{
  int iVar1;
  
  if (param_1 == 0) {
    return;
  }
  iVar1 = RiCTimeout_myRiCMemoryAllocator();
  if (iVar1 != 0) {
    *(int *)(iVar1 + 0x28) = param_1;
  }
  return;
}



//==== RiCEvent_init @ 0002b610 size=48

bool RiCEvent_init(undefined4 *param_1,undefined2 param_2,undefined4 param_3)

{
  if (param_1 != (undefined4 *)0x0) {
    *param_1 = param_3;
    *(undefined2 *)(param_1 + 4) = param_2;
    *(undefined1 *)(param_1 + 2) = 1;
    param_1[1] = 0;
    *(undefined1 *)((int)param_1 + 9) = 0;
    param_1[3] = 0;
  }
  return param_1 != (undefined4 *)0x0;
}



//==== RiCEvent_cleanup @ 0002b640 size=24

void RiCEvent_cleanup(undefined4 *param_1)

{
  if (param_1 != (undefined4 *)0x0) {
    *(undefined2 *)(param_1 + 4) = 0xffff;
    *param_1 = 0;
  }
  return;
}



//==== RiCEvent_create @ 0002b658 size=48

void * RiCEvent_create(undefined4 param_1,undefined4 param_2)

{
  void *pvVar1;
  
  pvVar1 = RiCGetMemory(0x14);
  if (pvVar1 != (void *)0x0) {
    RiCEvent_init(pvVar1,param_1,param_2);
  }
  return pvVar1;
}



//==== RiCEvent_destroy @ 0002b688 size=28

void RiCEvent_destroy(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCEvent_cleanup();
  RiCReturnMemory(param_1);
  return;
}



//==== RiCEvent_getDestination @ 0002b6a4 size=12

undefined4 RiCEvent_getDestination(undefined4 *param_1)

{
  undefined4 uVar1;
  
  uVar1 = 0;
  if (param_1 != (undefined4 *)0x0) {
    uVar1 = *param_1;
  }
  return uVar1;
}



//==== RiCEvent_setlId @ 0002b6b0 size=12

void RiCEvent_setlId(int param_1,undefined2 param_2)

{
  if (param_1 != 0) {
    *(undefined2 *)(param_1 + 0x10) = param_2;
  }
  return;
}



//==== RiCEvent_getlId @ 0002b6bc size=20

int RiCEvent_getlId(int param_1)

{
  short sVar1;
  
  if (param_1 == 0) {
    sVar1 = -3;
  }
  else {
    sVar1 = *(short *)(param_1 + 0x10);
  }
  return (int)sVar1;
}



//==== RiCEvent_isTimeout @ 0002b6d0 size=28

bool RiCEvent_isTimeout(int param_1)

{
  if (param_1 == 0) {
    return false;
  }
  return *(short *)(param_1 + 0x10) == -2;
}



//==== RiCEvent_isCancelledTimeout @ 0002b6ec size=28

bool RiCEvent_isCancelledTimeout(int param_1)

{
  if (param_1 == 0) {
    return false;
  }
  return *(short *)(param_1 + 0x10) == -3;
}



//==== RiCEvent_isRealEvent @ 0002b708 size=28

bool RiCEvent_isRealEvent(int param_1)

{
  if (param_1 == 0) {
    return false;
  }
  return -3 < *(short *)(param_1 + 0x10);
}



//==== RiCEvent_isDeleteAfterConsume @ 0002b724 size=12

undefined1 RiCEvent_isDeleteAfterConsume(int param_1)

{
  undefined1 uVar1;
  
  uVar1 = 0;
  if (param_1 != 0) {
    uVar1 = *(undefined1 *)(param_1 + 8);
  }
  return uVar1;
}



//==== RiCEvent_setDeleteAfterConsume @ 0002b730 size=12

void RiCEvent_setDeleteAfterConsume(int param_1,undefined1 param_2)

{
  if (param_1 != 0) {
    *(undefined1 *)(param_1 + 8) = param_2;
  }
  return;
}



//==== RiCEvent_isFrameworkEvent @ 0002b73c size=12

undefined1 RiCEvent_isFrameworkEvent(int param_1)

{
  undefined1 uVar1;
  
  uVar1 = 0;
  if (param_1 != 0) {
    uVar1 = *(undefined1 *)(param_1 + 9);
  }
  return uVar1;
}



//==== RiCEvent_setFrameworkEvent @ 0002b748 size=12

void RiCEvent_setFrameworkEvent(int param_1,undefined1 param_2)

{
  if (param_1 != 0) {
    *(undefined1 *)(param_1 + 9) = param_2;
  }
  return;
}



//==== RiCEvent_isPort @ 0002b754 size=28

bool RiCEvent_isPort(int param_1,int param_2)

{
  if (param_1 == 0) {
    return false;
  }
  return *(int *)(param_1 + 0xc) == param_2;
}



//==== RiCTimeout_init @ 0002b770 size=92

undefined4
RiCTimeout_init(int param_1,undefined2 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5)

{
  undefined4 uVar1;
  
  if (param_1 == 0) {
    return 0;
  }
  uVar1 = RiCEvent_init(param_1,0xfffffffe,param_3,param_4,param_4);
  *(undefined2 *)(param_1 + 0x28) = param_2;
  *(undefined4 *)(param_1 + 0x18) = param_4;
  *(code **)(param_1 + 4) = RiC_Destroy_RiCTimeout;
  *(undefined4 *)(param_1 + 0x20) = param_5;
  *(undefined4 *)(param_1 + 0x1c) = 0;
  *(undefined4 *)(param_1 + 0x24) = 0;
  *(undefined4 *)(param_1 + 0x14) = 0;
  return uVar1;
}



//==== RiCTimeout_cleanup @ 0002b7d4 size=56

void RiCTimeout_cleanup(int param_1)

{
  undefined4 uVar1;
  
  if (param_1 == 0) {
    return;
  }
  uVar1 = RiCTimerManager_getSystemTimer();
  RiCTimerManager_softUnschedTm(uVar1,param_1);
  RiCEvent_cleanup(param_1);
  *(undefined2 *)(param_1 + 0x28) = 0;
  *(undefined4 *)(param_1 + 0x18) = 0;
  *(undefined4 *)(param_1 + 0x1c) = 0;
  *(undefined4 *)(param_1 + 0x14) = 0;
  return;
}



//==== RiC_Destroy_RiCTimeout @ 0002b80c size=48

void RiC_Destroy_RiCTimeout(int param_1)

{
  int iVar1;
  undefined4 extraout_r3;
  
  if (param_1 == 0) {
    return;
  }
  RiCTimeout_cleanup();
  iVar1 = RiCTimeout_myRiCMemoryAllocator();
  if (iVar1 == 0 || param_1 == 0) {
    return;
  }
  if (*(int *)(iVar1 + 0x38) != 0x2c) {
    RiCReturnMemory(param_1,param_1,0x2c,extraout_r3);
    return;
  }
  if (*(char *)(iVar1 + 0x44) != '\0') {
    RiCMonitor_lock(iVar1);
  }
  (**(code **)(iVar1 + 0x30))(param_1,*(undefined4 *)(iVar1 + 0x24));
  *(int *)(iVar1 + 0x24) = param_1;
  if (*(char *)(iVar1 + 0x44) == '\0') {
    return;
  }
  RiCMonitor_free(iVar1);
  return;
}



//==== RiCTimeout_create @ 0002b830 size=76

int RiCTimeout_create(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = RiCTimeout_myRiCMemoryAllocator();
  iVar2 = RiCMemoryAllocator_getMemory(uVar1,0x2c);
  if (iVar2 != 0) {
    RiCTimeout_init(iVar2,param_1,param_2,param_3,param_4);
  }
  return iVar2;
}



//==== RiCTimeout_destroy @ 0002b87c size=36

void RiCTimeout_destroy(int param_1)

{
  int iVar1;
  undefined4 extraout_r3;
  
  if (param_1 == 0) {
    return;
  }
  RiCTimeout_cleanup();
  iVar1 = RiCTimeout_myRiCMemoryAllocator();
  if (iVar1 == 0 || param_1 == 0) {
    return;
  }
  if (*(int *)(iVar1 + 0x38) != 0x2c) {
    RiCReturnMemory(param_1,param_1,0x2c,extraout_r3);
    return;
  }
  if (*(char *)(iVar1 + 0x44) != '\0') {
    RiCMonitor_lock(iVar1);
  }
  (**(code **)(iVar1 + 0x30))(param_1,*(undefined4 *)(iVar1 + 0x24));
  *(int *)(iVar1 + 0x24) = param_1;
  if (*(char *)(iVar1 + 0x44) == '\0') {
    return;
  }
  RiCMonitor_free(iVar1);
  return;
}



//==== RiCTimeout_getTimeoutId @ 0002b8a0 size=16

int RiCTimeout_getTimeoutId(int param_1)

{
  short sVar1;
  
  sVar1 = 0;
  if (param_1 != 0) {
    sVar1 = *(short *)(param_1 + 0x28);
  }
  return (int)sVar1;
}



//==== RiCTimeout_getDelay @ 0002b8b0 size=12

undefined4 RiCTimeout_getDelay(int param_1)

{
  undefined4 uVar1;
  
  uVar1 = 0;
  if (param_1 != 0) {
    uVar1 = *(undefined4 *)(param_1 + 0x18);
  }
  return uVar1;
}



//==== RiCTimeout_getDueTime @ 0002b8bc size=12

undefined4 RiCTimeout_getDueTime(int param_1)

{
  undefined4 uVar1;
  
  uVar1 = 0;
  if (param_1 != 0) {
    uVar1 = *(undefined4 *)(param_1 + 0x1c);
  }
  return uVar1;
}



//==== RiCTimeout_setDueTime @ 0002b8c8 size=12

void RiCTimeout_setDueTime(int param_1,undefined4 param_2)

{
  if (param_1 != 0) {
    *(undefined4 *)(param_1 + 0x1c) = param_2;
  }
  return;
}



//==== RiCTimeout_setTimeoutId @ 0002b8d4 size=12

void RiCTimeout_setTimeoutId(int param_1,undefined2 param_2)

{
  if (param_1 != 0) {
    *(undefined2 *)(param_1 + 0x28) = param_2;
  }
  return;
}



//==== RiCTimeout_setDelay @ 0002b8e0 size=12

void RiCTimeout_setDelay(int param_1,undefined4 param_2)

{
  if (param_1 != 0) {
    *(undefined4 *)(param_1 + 0x18) = param_2;
  }
  return;
}



//==== RiCTimeout_setRelativeDueTime @ 0002b8ec size=20

void RiCTimeout_setRelativeDueTime(int param_1,int param_2)

{
  if (param_1 != 0) {
    *(int *)(param_1 + 0x1c) = param_2 + *(int *)(param_1 + 0x18);
  }
  return;
}



//==== RiCTimeout_isNotDelay @ 0002b900 size=32

bool RiCTimeout_isNotDelay(int param_1)

{
  if (param_1 == 0) {
    return true;
  }
  return *(short *)(param_1 + 0x28) != -1;
}



//==== RiCTimeout_compare @ 0002b920 size=44

int RiCTimeout_compare(int param_1,int param_2)

{
  int iVar1;
  
  if (param_1 == 0) {
    iVar1 = 0;
    if (param_2 != 0) {
      iVar1 = -1;
    }
    return iVar1;
  }
  if (param_2 == 0) {
    iVar1 = 1;
  }
  else {
    iVar1 = *(int *)(param_1 + 0x1c) - *(int *)(param_2 + 0x1c);
  }
  return iVar1;
}



//==== RiCTimeout_equals @ 0002b94c size=112

uint RiCTimeout_equals(int *param_1,int *param_2)

{
  uint uVar1;
  
  if (param_1 == (int *)0x0) {
    uVar1 = 1 - (int)param_2;
    if ((int *)0x1 < param_2) {
      uVar1 = 0;
    }
    return uVar1;
  }
  if (param_2 == (int *)0x0) {
    return 0;
  }
  if (((short)param_1[10] == (short)param_2[10]) || ((short)param_1[10] == -4)) {
    return (uint)(*param_1 == *param_2);
  }
  return (uint)((short)param_2[10] == -4 && *param_1 == *param_2);
}



//==== RiCStartBehaviorEvent_init @ 0002b9bc size=60

undefined4 RiCStartBehaviorEvent_init(int param_1,undefined4 param_2)

{
  int iVar1;
  
  if ((param_1 == 0) || (iVar1 = RiCEvent_init(param_1,0xfffffffb,param_2), iVar1 == 0)) {
    return 0;
  }
  RiCEvent_setDeleteAfterConsume(param_1,0);
  return 1;
}



//==== RiCStartBehaviorEvent_cleanup @ 0002b9f8 size=12

void RiCStartBehaviorEvent_cleanup(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCEvent_cleanup();
  return;
}



//==== RiCEvent_c_cleanup @ 0002ba04 size=44

void RiCEvent_c_cleanup(void)

{
  if (DAT_000400ac == '\x01') {
    RiCMemoryAllocator_cleanup(&DAT_000400b0);
    DAT_000400ac = 0;
    return;
  }
  return;
}



//==== RiCOXF_setDefaultActiveObject @ 0002ba34 size=40

bool RiCOXF_setDefaultActiveObject(undefined4 param_1,undefined4 param_2)

{
  bool bVar1;
  
  bVar1 = DAT_00040108 == 0;
  if (bVar1) {
    DAT_00040108 = 1;
    DAT_0004010c = param_1;
    DAT_00040110 = param_2;
  }
  return bVar1;
}



//==== RiCOXF_getDefaultActiveObject @ 0002ba60 size=16

undefined4 RiCOXF_getDefaultActiveObject(void)

{
  return DAT_0004010c;
}



//==== RiCOXF_getDefaultActivStartTask @ 0002ba74 size=16

undefined4 RiCOXF_getDefaultActivStartTask(void)

{
  return DAT_00040110;
}



//==== RiCOXFStart @ 0002ba88 size=60

int RiCOXFStart(int param_1)

{
  code *pcVar1;
  undefined4 uVar2;
  int iVar3;
  void *__dest;
  
  pcVar1 = (code *)RiCOXF_getDefaultActivStartTask();
  if (pcVar1 != (code *)0x0) {
    uVar2 = RiCOXF_getDefaultActiveObject();
    iVar3 = (*pcVar1)(uVar2,param_1);
    return iVar3;
  }
  iVar3 = RiCMainTask();
  if (iVar3 != 0) {
    if (param_1 == 0) {
      if (RiCTask_frmThreadAffinities._12_4_ != 0) {
        RiCTask_assignCoreId();
      }
      RiCTask_execute(iVar3);
    }
    else {
      __dest = RiCGetMemory(0xac);
      if (__dest != (void *)0x0) {
        memcpy(__dest,(void *)(iVar3 + 0x20),0xac);
        RiCOSTask_init((void *)(iVar3 + 0x20),FUN_0002cf90,iVar3,"",0xc000);
        RiCOSTask_destroy(__dest);
        if (RiCTask_frmThreadAffinities._12_4_ != 0) {
          RiCTask_assignCoreId(iVar3);
        }
        RiCTask_start(iVar3);
        return iVar3;
      }
    }
  }
  return iVar3;
}



//==== RiCOXF_setTickTimerFactory @ 0002bab8 size=44

bool RiCOXF_setTickTimerFactory(undefined4 param_1,undefined4 param_2)

{
  bool bVar1;
  
  bVar1 = DAT_0004011c == 0;
  if (bVar1) {
    DAT_0004011c = 1;
    DAT_00040114 = param_1;
    DAT_00040118 = param_2;
  }
  return bVar1;
}



//==== RiCOXFInit @ 0002bae8 size=120

uint RiCOXFInit(void)

{
  undefined4 uVar1;
  uint uVar2;
  int iVar3;
  uint uVar4;
  undefined4 in_stack_00000000;
  undefined4 in_stack_00000004;
  undefined1 in_stack_00000008;
  
  RiCOutput_Init();
  RiCOXF_setDefaultActiveObject(0,0);
  RiCOXF_setTickTimerFactory(0,0);
  uVar1 = RiCTimerManager_getSystemTimer();
  uVar2 = RiCTimerManager_init(uVar1,in_stack_00000000,in_stack_00000004,in_stack_00000008);
  uVar2 = uVar2 & 1;
  uVar1 = RiCMainTask();
  iVar3 = RiCOXF_getDefaultActiveObject();
  if (iVar3 == 0) {
    uVar4 = RiCTask_init(uVar1,1);
    uVar2 = uVar4 & uVar2;
  }
  RiCOSOXFInitEpilog();
  return uVar2;
}



//==== RiCOXF_getTickTimerCreate @ 0002bb60 size=16

undefined4 RiCOXF_getTickTimerCreate(void)

{
  return DAT_00040114;
}



//==== RiCOXF_getTickTimerDestroy @ 0002bb74 size=16

undefined4 RiCOXF_getTickTimerDestroy(void)

{
  return DAT_00040118;
}



//==== ricRealloc @ 0002bb88 size=20

void ricRealloc(void *param_1,undefined4 param_2,size_t param_3)

{
  realloc(param_1,param_3);
  return;
}



//==== RiCReturnMemory @ 0002bb94 size=4

void RiCReturnMemory(void *param_1)

{
  free(param_1);
  return;
}



//==== RiCOXF_pre71Settings @ 0002bb98 size=20

void RiCOXF_pre71Settings(void)

{
  RiCReactive_setSupportDirectDel(1);
  return;
}



//==== RiCOXF_cleanup @ 0002bba0 size=48

void RiCOXF_cleanup(void)

{
  DAT_00040108 = 0;
  DAT_0004011c = 0;
  DAT_0004010c = 0;
  DAT_00040110 = 0;
  DAT_00040114 = 0;
  DAT_00040118 = 0;
  DAT_00040120 = 0;
  DAT_00040124 = 0;
  return;
}



//==== oxf_cleanup @ 0002bbd4 size=40

void oxf_cleanup(void)

{
  RiCOXF_cleanup();
  RiCReactive_c_cleanup();
  RiCOutput_cleanup();
  RiCEvent_c_cleanup();
  if (DAT_000404dc == '\x01') {
    RiCHandleCloser_Cleanup(&DAT_000403a0);
    DAT_000404dc = 0;
    return;
  }
  return;
}



//==== RiCOXF_notifyEvent @ 0002bbf0 size=32

void RiCOXF_notifyEvent(void)

{
  if (DAT_00040120 == (code *)0x0) {
    return;
  }
  (*DAT_00040120)();
  return;
}



//==== RiCOXF_notifyIdle @ 0002bc14 size=32

void RiCOXF_notifyIdle(void)

{
  if (DAT_00040124 == (code *)0x0) {
    return;
  }
  (*DAT_00040124)();
  return;
}



//==== RiCOXF_setNotifyEventCbk @ 0002bc38 size=16

void RiCOXF_setNotifyEventCbk(undefined4 param_1)

{
  DAT_00040120 = param_1;
  return;
}



//==== RiCOXF_setNotifyIdleCbk @ 0002bc4c size=16

void RiCOXF_setNotifyIdleCbk(undefined4 param_1)

{
  DAT_00040124 = param_1;
  return;
}



//==== RiCReactive_getEvent @ 0002bc60 size=4

void RiCReactive_getEvent(void)

{
  return;
}



//==== RiCReactive_cancelEvents @ 0002bc64 size=28

void RiCReactive_cancelEvents(int param_1)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  int iVar4;
  undefined1 auStack_28 [4];
  undefined1 auStack_24 [12];
  
  if (param_1 == 0) {
    return;
  }
  iVar1 = *(int *)(param_1 + 0x20);
  if (iVar1 != 0) {
    uVar2 = RiCTimerManager_getSystemTimer();
    RiCTimerManager_unschedTm(uVar2,0xfffffffc,param_1);
    iVar3 = RiCReactive_supportDirectDel();
    if (iVar3 == 1) {
      RiCList_Init(auStack_24);
      RiCOSMessageQueue_getMessageLst(iVar1 + 0xcc,auStack_24);
      iVar3 = RiCList_first(auStack_24,auStack_28);
      while (iVar3 != 0) {
        iVar4 = RiCEvent_getDestination(iVar3);
        if (param_1 == iVar4) {
          RiCTask_cancelEvent(iVar1,iVar3);
        }
        iVar3 = RiCList_next(auStack_24,auStack_28);
      }
      RiCList_Cleanup(auStack_24);
      return;
    }
  }
  return;
}



//==== RiCReactive_incarnateTimeout @ 0002bc74 size=16

void RiCReactive_incarnateTimeout(undefined4 param_1,undefined4 param_2)

{
  RiCTimeout_create(param_2,param_1);
  return;
}



//==== RiCReactive_discarnateTimeout @ 0002bc84 size=24

void RiCReactive_discarnateTimeout(int param_1,int param_2)

{
  if (param_1 == 0) {
    return;
  }
  if (param_2 == 0) {
    return;
  }
  RiCTimeout_destroy(param_2);
  return;
}



//==== RiCReactive_popNullConfig @ 0002bc9c size=20

void RiCReactive_popNullConfig(int param_1)

{
  if (param_1 != 0) {
    *(int *)(param_1 + 0x2c) = *(int *)(param_1 + 0x2c) + -1;
  }
  return;
}



//==== RiCReactive_pushNullConfig @ 0002bcb0 size=20

void RiCReactive_pushNullConfig(int param_1)

{
  if (param_1 != 0) {
    *(int *)(param_1 + 0x2c) = *(int *)(param_1 + 0x2c) + 1;
  }
  return;
}



//==== RiCReactive_terminate @ 0002bcc4 size=40

void RiCReactive_terminate(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  *(uint *)(param_1 + 0x2c) = *(uint *)(param_1 + 0x2c) | 0x10000;
  if (*(undefined1 **)(param_1 + 0x3c) != (undefined1 *)0x0) {
    **(undefined1 **)(param_1 + 0x3c) = 1;
  }
  return;
}



//==== RiCReactive_getTask @ 0002bcec size=12

undefined4 RiCReactive_getTask(int param_1)

{
  undefined4 uVar1;
  
  uVar1 = 0;
  if (param_1 != 0) {
    uVar1 = *(undefined4 *)(param_1 + 0x20);
  }
  return uVar1;
}



//==== RiCReactive_setTask @ 0002bcf8 size=48

void RiCReactive_setTask(int param_1,int param_2,undefined1 param_3)

{
  undefined4 uVar1;
  
  if (param_1 == 0) {
    return;
  }
  if (*(int *)(param_1 + 0x20) != param_2) {
    *(undefined1 *)(param_1 + 0x35) = param_3;
    *(int *)(param_1 + 0x20) = param_2;
  }
  if (param_2 == 0) {
    uVar1 = RiCMainTask();
    *(undefined4 *)(param_1 + 0x20) = uVar1;
    return;
  }
  return;
}



//==== RiCReactive_init @ 0002bd28 size=148

undefined4
RiCReactive_init(undefined4 *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  if (param_1 == (undefined4 *)0x0) {
    return 0;
  }
  RiCStartBehaviorEvent_init(param_1 + 2,param_1,param_3,param_4,param_4);
  param_1[7] = param_2;
  RiCReactive_setTask(param_1,param_3,0);
  *param_1 = param_4;
  param_1[9] = 0;
  param_1[10] = 0;
  param_1[0xb] = 0;
  *(undefined1 *)(param_1 + 0xd) = 0;
  *(undefined1 *)((int)param_1 + 0x35) = 0;
  *(undefined1 *)((int)param_1 + 0x36) = 0;
  *(undefined1 *)((int)param_1 + 0x37) = 0;
  param_1[0xf] = 0;
  param_1[0xc] = 100;
  DAT_0003ff44 = 4;
  IRiCReactive_Init(param_1 + 1,&DAT_0003ff44);
  return 1;
}



//==== RiCReactive_create @ 0002bdc0 size=56

void * RiCReactive_create(undefined4 param_1,undefined4 param_2,undefined4 param_3,
                         undefined4 param_4)

{
  void *pvVar1;
  
  pvVar1 = RiCGetMemory(0x40);
  if (pvVar1 != (void *)0x0) {
    RiCReactive_init(pvVar1,param_1,param_2,param_3,param_4);
  }
  return pvVar1;
}



//==== RiCReactive_isActive @ 0002bdf8 size=12

undefined1 RiCReactive_isActive(int param_1)

{
  undefined1 uVar1;
  
  uVar1 = 0;
  if (param_1 != 0) {
    uVar1 = *(undefined1 *)(param_1 + 0x35);
  }
  return uVar1;
}



//==== RiCReactive_isBusy @ 0002be04 size=12

undefined1 RiCReactive_isBusy(int param_1)

{
  undefined1 uVar1;
  
  uVar1 = 0;
  if (param_1 != 0) {
    uVar1 = *(undefined1 *)(param_1 + 0x34);
  }
  return uVar1;
}



//==== RiCReactive_doBusy @ 0002be10 size=16

void RiCReactive_doBusy(int param_1)

{
  if (param_1 != 0) {
    *(undefined1 *)(param_1 + 0x34) = 1;
  }
  return;
}



//==== RiCReactive_undoBusy @ 0002be20 size=16

void RiCReactive_undoBusy(int param_1)

{
  if (param_1 != 0) {
    *(undefined1 *)(param_1 + 0x34) = 0;
  }
  return;
}



//==== RiCReactive_isFrameworkInstance @ 0002be30 size=12

undefined1 RiCReactive_isFrameworkInstance(int param_1)

{
  undefined1 uVar1;
  
  uVar1 = 0;
  if (param_1 != 0) {
    uVar1 = *(undefined1 *)(param_1 + 0x37);
  }
  return uVar1;
}



//==== RiCReactive_setFRMworkInstance @ 0002be3c size=12

void RiCReactive_setFRMworkInstance(int param_1,undefined1 param_2)

{
  if (param_1 != 0) {
    *(undefined1 *)(param_1 + 0x37) = param_2;
  }
  return;
}



//==== RiCReactive_setToGuardReactive @ 0002be48 size=28

void RiCReactive_setToGuardReactive(int param_1,byte param_2)

{
  if (param_1 == 0) {
    return;
  }
  *(byte *)(param_1 + 0x36) = param_2 | *(byte *)(param_1 + 0x36);
  RiCTask_setToGuardTask(*(undefined4 *)(param_1 + 0x20));
  return;
}



//==== RiCReactive_setInCleanup @ 0002be64 size=20

void RiCReactive_setInCleanup(int param_1)

{
  if (param_1 != 0) {
    *(uint *)(param_1 + 0x2c) = *(uint *)(param_1 + 0x2c) | 0x20000;
  }
  return;
}



//==== RiCReactive_cleanup @ 0002be78 size=64

void RiCReactive_cleanup(int param_1)

{
  int iVar1;
  
  if (param_1 == 0) {
    return;
  }
  RiCReactive_setInCleanup();
  iVar1 = RiCTaskIsEndOfProcess();
  if (iVar1 == 0) {
    RiCReactive_cancelEvents(param_1);
  }
  if (*(char *)(param_1 + 0x36) == '\0') {
    return;
  }
  RiCTask_free(*(undefined4 *)(param_1 + 0x20));
  return;
}



//==== RiCReactive_destroy @ 0002beb8 size=28

void RiCReactive_destroy(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCReactive_cleanup();
  RiCReturnMemory(param_1);
  return;
}



//==== RiCReactive_shouldDelete @ 0002bed4 size=16

uint RiCReactive_shouldDelete(int param_1)

{
  uint uVar1;
  
  uVar1 = 0;
  if (param_1 != 0) {
    uVar1 = (*(uint *)(param_1 + 0x2c) & 0x7ffff) >> 0x12;
  }
  return uVar1;
}



//==== RiCReactive_setshouldDelete @ 0002bee4 size=32

void RiCReactive_setshouldDelete(int param_1,int param_2)

{
  uint uVar1;
  
  if (param_1 == 0) {
    return;
  }
  if (param_2 == 0) {
    uVar1 = *(uint *)(param_1 + 0x2c) & 0xfffbffff;
  }
  else {
    uVar1 = *(uint *)(param_1 + 0x2c) | 0x40000;
  }
  *(uint *)(param_1 + 0x2c) = uVar1;
  return;
}



//==== RiCReactive_setShouldTerminate @ 0002bf04 size=64

void RiCReactive_setShouldTerminate(int param_1,int param_2)

{
  if (param_1 == 0) {
    return;
  }
  if (param_2 == 0) {
    *(uint *)(param_1 + 0x2c) = *(uint *)(param_1 + 0x2c) & 0xfffeffff;
    return;
  }
  *(uint *)(param_1 + 0x2c) = *(uint *)(param_1 + 0x2c) | 0x10000;
  if (*(undefined1 **)(param_1 + 0x3c) != (undefined1 *)0x0) {
    **(undefined1 **)(param_1 + 0x3c) = 1;
  }
  return;
}



//==== RiCReactive_setActive @ 0002bf44 size=12

void RiCReactive_setActive(int param_1,undefined1 param_2)

{
  if (param_1 != 0) {
    *(undefined1 *)(param_1 + 0x35) = param_2;
  }
  return;
}



//==== RiCReactive_setEventGuard @ 0002bf50 size=12

void RiCReactive_setEventGuard(int param_1,undefined4 param_2)

{
  if (param_1 != 0) {
    *(undefined4 *)(param_1 + 0x28) = param_2;
  }
  return;
}



//==== RiCReactive_getEventGuard @ 0002bf5c size=12

undefined4 RiCReactive_getEventGuard(int param_1)

{
  undefined4 uVar1;
  
  uVar1 = 0;
  if (param_1 != 0) {
    uVar1 = *(undefined4 *)(param_1 + 0x28);
  }
  return uVar1;
}



//==== RiCReactive_isInCleanup @ 0002bf68 size=16

uint RiCReactive_isInCleanup(int param_1)

{
  uint uVar1;
  
  uVar1 = 0;
  if (param_1 != 0) {
    uVar1 = (*(uint *)(param_1 + 0x2c) & 0x3ffff) >> 0x11;
  }
  return uVar1;
}



//==== FUN_0002bf78 @ 0002bf78 size=304

undefined4 FUN_0002bf78(int *param_1)

{
  bool bVar1;
  int iVar2;
  uint uVar3;
  uint uVar4;
  uint uVar5;
  int iVar6;
  int iVar7;
  code *pcVar8;
  int iVar9;
  undefined1 auStack_3c [24];
  
  if (param_1 != (int *)0x0) {
    RiCEvent_init(auStack_3c,0xffffffff,param_1);
    uVar5 = param_1[0xb];
    iVar6 = param_1[9];
    param_1[9] = (int)auStack_3c;
    iVar7 = 0;
    if ((uVar5 & 0xffff) != 0) {
      iVar9 = 1;
      do {
        iVar7 = iVar9;
        iVar9 = param_1[7];
        if ((undefined4 *)*param_1 == (undefined4 *)0x0) {
          if (iVar7 <= param_1[0xc]) {
LAB_0002c02c:
            param_1[9] = iVar6;
            RiCEvent_cleanup(auStack_3c);
            return 1;
          }
          bVar1 = true;
          uVar3 = 0;
        }
        else {
          pcVar8 = *(code **)*param_1;
          if (param_1[0xc] < iVar7) {
            uVar3 = 0;
            bVar1 = true;
          }
          else {
            if (pcVar8 == (code *)0x0) goto LAB_0002c02c;
            iVar2 = RiCReactive_isInCleanup(param_1);
            if (iVar2 == 0) {
              uVar4 = (*pcVar8)(iVar9,0xffffffff);
              uVar5 = param_1[0xb];
              uVar3 = 1 - uVar4;
              if (1 < uVar4) {
                uVar3 = 0;
              }
              bVar1 = false;
            }
            else {
              uVar3 = 1;
              bVar1 = false;
              uVar5 = param_1[0xb];
            }
          }
        }
      } while (((uVar5 & 0xffff) != 0) && (iVar9 = iVar7 + 1, (uVar3 & 0xff) == 0 && !bVar1));
    }
    param_1[9] = iVar6;
    RiCEvent_cleanup(auStack_3c);
    if (param_1[0xc] < iVar7) {
      param_1[0xb] = (uint)*(ushort *)((int)param_1 + 0x2e) << 0x10;
      return 0;
    }
  }
  return 1;
}



//==== RiCReactive_consumeEvent @ 0002c0a8 size=252

undefined4 RiCReactive_consumeEvent(undefined4 *param_1,int param_2)

{
  int iVar1;
  uint uVar2;
  undefined4 uVar3;
  code *pcVar4;
  
  if (param_2 == 0 || param_1 == (undefined4 *)0x0) {
    return 0;
  }
  iVar1 = RiCReactive_isInCleanup();
  if (iVar1 != 0) {
    return 2;
  }
  pcVar4 = *(code **)*param_1;
  if (pcVar4 == (code *)0x0) {
    return 0;
  }
  uVar2 = param_1[0xb];
  if ((uVar2 & 0x80000) == 0) {
    return 0;
  }
  if ((uVar2 & 0x100000) != 0) {
    param_1[0xb] = uVar2 & 0xffefffff;
    RiCReactive_doBusy(param_1);
    iVar1 = FUN_0002bf78(param_1);
    if (iVar1 == 0) goto LAB_0002c190;
    RiCReactive_undoBusy(param_1);
  }
  if (*(short *)(param_2 + 0x10) == -5) {
    return 0;
  }
  iVar1 = RiCReactive_isBusy(param_1);
  if (iVar1 != 0) {
    return 0;
  }
  RiCReactive_doBusy(param_1);
  param_1[9] = param_2;
  uVar3 = (*pcVar4)(param_1[7],(int)*(short *)(param_2 + 0x10));
  if ((*(short *)(param_1 + 0xb) == 0) || (iVar1 = FUN_0002bf78(param_1), iVar1 != 0)) {
    param_1[9] = 0;
    RiCReactive_undoBusy(param_1);
    return uVar3;
  }
LAB_0002c190:
  RiCNotifyToError("ERROR: Infinite Loop of null transitions found.");
  return 0;
}



//==== RiCReactive_takeTrigger @ 0002c1a8 size=240

int RiCReactive_takeTrigger(int *param_1,undefined4 param_2)

{
  int iVar1;
  int iVar2;
  uint uVar3;
  code *pcVar4;
  
  if (param_1 == (int *)0x0) {
    iVar1 = 0;
  }
  else {
    if (((param_1[0xb] & 0x10000U) != 0) && (iVar1 = RiCReactive_shouldDelete(), iVar1 == 0)) {
      return 1;
    }
    if ((*param_1 == 0) || (pcVar4 = *(code **)(*param_1 + 0x10), pcVar4 == (code *)0x0)) {
      iVar1 = RiCReactive_consumeEvent(param_1,param_2);
      uVar3 = param_1[0xb];
    }
    else {
      iVar1 = (*pcVar4)(param_1,param_2);
      uVar3 = param_1[0xb];
    }
    if (((uVar3 & 0x10000) == 0) || (iVar2 = RiCReactive_shouldDelete(param_1), iVar2 == 0)) {
      if (((iVar1 == 0) && (*param_1 != 0)) &&
         (pcVar4 = *(code **)(*param_1 + 0x18), pcVar4 != (code *)0x0)) {
        (*pcVar4)(param_1,param_2);
      }
    }
    else if ((*param_1 != 0) && (pcVar4 = *(code **)(*param_1 + 0xc), pcVar4 != (code *)0x0)) {
      (*pcVar4)(param_1[7]);
    }
  }
  return iVar1;
}



//==== RiCReactive_gen @ 0002c298 size=84

bool RiCReactive_gen(int param_1,int *param_2,undefined4 param_3)

{
  int iVar1;
  
  if (((param_1 == 0) || (param_2 == (int *)0x0)) ||
     ((iVar1 = RiCReactive_isInCleanup(), iVar1 == 1 && ((short)param_2[4] != -6)))) {
    return false;
  }
  *param_2 = param_1;
  iVar1 = *(int *)(param_1 + 0x20);
  if (iVar1 == 0) {
    return false;
  }
  RiCOXF_notifyEvent();
  iVar1 = RiCOSMessageQueue_put(iVar1 + 0xcc,param_2,param_3);
  return iVar1 == 1;
}



//==== RiCReactive_DelayedDestroy @ 0002c2f0 size=104

void RiCReactive_DelayedDestroy
               (int *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  code *pcVar2;
  
  if (param_1 == (int *)0x0) {
    return;
  }
  iVar1 = RiCEvent_create(0xfffffffa,param_1);
  if ((*param_1 == 0) || (pcVar2 = *(code **)(*param_1 + 0x1c), pcVar2 == (code *)0x0)) {
    RiCReactive_cleanup(param_1);
    if (iVar1 == 0) {
      return;
    }
  }
  else {
    (*pcVar2)();
    if (iVar1 == 0) {
      return;
    }
  }
  RiCReactive_gen(param_1,iVar1,0,param_4);
  return;
}



//==== RiCReactive_startBehavior @ 0002c358 size=172

int RiCReactive_startBehavior(int *param_1)

{
  int iVar1;
  code *pcVar2;
  uint uVar3;
  byte local_9;
  
  local_9 = 0;
  if (param_1 == (int *)0x0) {
    return 0;
  }
  iVar1 = 0;
  if (*param_1 != 0) {
    if ((param_1[0xb] & 0x80000U) == 0) {
      pcVar2 = *(code **)(*param_1 + 4);
      uVar3 = param_1[0xb] | 0x80000;
      param_1[0xb] = uVar3;
      param_1[0xf] = (int)&local_9;
      if (pcVar2 != (code *)0x0) {
        (*pcVar2)(param_1[7]);
        uVar3 = param_1[0xb];
      }
      if ((uVar3 & 0xffff) != 0) {
        param_1[0xb] = uVar3 | 0x100000;
        RiCReactive_gen(param_1,param_1 + 2,0);
      }
      iVar1 = 1 - (uint)local_9;
      if (1 < local_9) {
        iVar1 = 0;
      }
    }
    else {
      iVar1 = 1;
    }
    param_1[0xf] = 0;
  }
  return iVar1;
}



//==== RiCReactive_genBySender @ 0002c404 size=76

bool RiCReactive_genBySender(int param_1,int *param_2)

{
  int iVar1;
  
  if ((param_1 == 0 || param_2 == (int *)0x0) || (iVar1 = RiCReactive_isInCleanup(), iVar1 != 0)) {
    return false;
  }
  *param_2 = param_1;
  iVar1 = *(int *)(param_1 + 0x20);
  if (iVar1 == 0) {
    return false;
  }
  RiCOXF_notifyEvent();
  iVar1 = RiCOSMessageQueue_put(iVar1 + 0xcc,param_2,0);
  return iVar1 == 1;
}



//==== RiCReactive_getState @ 0002c444 size=12

undefined4 RiCReactive_getState(int param_1)

{
  undefined4 uVar1;
  
  uVar1 = 0;
  if (param_1 != 0) {
    uVar1 = *(undefined4 *)(param_1 + 0x2c);
  }
  return uVar1;
}



//==== RiCReactive_setState @ 0002c450 size=12

void RiCReactive_setState(int param_1,undefined4 param_2)

{
  if (param_1 != 0) {
    *(undefined4 *)(param_1 + 0x2c) = param_2;
  }
  return;
}



//==== RiCReactive_setSupportDirectDel @ 0002c45c size=16

void RiCReactive_setSupportDirectDel(undefined1 param_1)

{
  DAT_00040128 = param_1;
  return;
}



//==== RiCReactive_supportDirectDel @ 0002c470 size=16

undefined1 RiCReactive_supportDirectDel(void)

{
  return DAT_00040128;
}



//==== RiCReactive_takeEvent @ 0002c484 size=308

int RiCReactive_takeEvent(int *param_1,int param_2)

{
  int iVar1;
  code *pcVar2;
  
  if (param_1 == (int *)0x0) {
    iVar1 = 0;
  }
  else {
    iVar1 = RiCReactive_isInCleanup();
    if (iVar1 == 0) {
      if (((param_1[0xb] & 0x10000U) == 0) ||
         (iVar1 = RiCReactive_shouldDelete(param_1), iVar1 != 0)) {
        if (param_1[10] != 0) {
          RiCMonitor_lock();
        }
        if ((*param_1 == 0) || (pcVar2 = *(code **)(*param_1 + 0x10), pcVar2 == (code *)0x0)) {
          iVar1 = RiCReactive_consumeEvent(param_1,param_2);
        }
        else {
          iVar1 = (*pcVar2)();
        }
        if (((iVar1 == 0) && (*param_1 != 0)) &&
           (pcVar2 = *(code **)(*param_1 + 0x14), pcVar2 != (code *)0x0)) {
          (*pcVar2)(param_1,param_2);
        }
        if (param_1[10] != 0) {
          RiCMonitor_free();
        }
        if ((param_1[0xb] & 0x10000U) != 0) {
          iVar1 = 3;
        }
      }
      else {
        iVar1 = 1;
      }
    }
    else {
      iVar1 = RiCReactive_supportDirectDel();
      if (((iVar1 != 0) || (param_2 == 0)) || (*(short *)(param_2 + 0x10) != -6)) {
        return 2;
      }
      iVar1 = 2;
      if ((*param_1 == 0) || (pcVar2 = *(code **)(*param_1 + 0x20), pcVar2 == (code *)0x0)) {
        RiCReturnMemory(param_1);
      }
      else {
        (*pcVar2)();
      }
    }
  }
  return iVar1;
}



//==== RiCReactive_c_cleanup @ 0002c5b8 size=20

void RiCReactive_c_cleanup(void)

{
  DAT_00040128 = 0;
  return;
}



//==== FUN_0002c5d0 @ 0002c5d0 size=84

void FUN_0002c5d0(undefined4 param_1)

{
  if (DAT_0004016c == '\0') {
    RiCOSMutex_lock(&DAT_00040138);
  }
  RiCList_remove(&DAT_0004012c,param_1);
  if (DAT_0004016c == '\0') {
    RiCOSMutex_free(&DAT_00040138);
    return;
  }
  return;
}



//==== FUN_0002c62c @ 0002c62c size=292

byte FUN_0002c62c(int param_1,int param_2,undefined4 param_3,undefined4 param_4,undefined4 param_5,
                 undefined1 param_6,undefined4 param_7)

{
  char cVar1;
  byte bVar2;
  byte bVar3;
  int iVar4;
  pthread_t pVar5;
  
  bVar2 = RiCMonitor_init();
  cVar1 = DAT_00040170;
  if (DAT_00040170 == '\0') {
    DAT_00040158 = DAT_00040170;
    RiCList_Init(&DAT_0004012c);
    RiCOSMutex_init(&DAT_00040138);
    RiCMap_Init(&DAT_0004015c,0);
    DAT_0004016c = cVar1;
    DAT_00040170 = '\x01';
  }
  RiCOSMutex_lock(&DAT_00040138);
  iVar4 = RiCList_find(&DAT_0004012c,param_1);
  if (iVar4 == 0) {
    RiCList_addTail(&DAT_0004012c,param_1);
  }
  RiCOSMutex_free(&DAT_00040138);
  *(undefined4 *)(param_1 + 0xec) = 0;
  *(undefined1 *)(param_1 + 0xe8) = 0;
  *(undefined1 *)(param_1 + 0xe9) = 1;
  if (param_2 == 0) {
    bVar3 = RiCOSTask_init(param_1 + 0x20,FUN_0002cf90,param_1,param_3,param_4);
    bVar2 = bVar3 & bVar2;
  }
  else {
    pVar5 = RiCOSTask_getCurrentTaskHandle();
    RiCOSTask_wrap(param_1 + 0x20,pVar5);
  }
  bVar3 = RiCOSMessageQueue_init(param_1 + 0xcc,param_6,param_5);
  *(undefined4 *)(param_1 + 0xe0) = param_7;
  return bVar2 & bVar3;
}



//==== RiCTask_addToCoreList @ 0002c760 size=36

void RiCTask_addToCoreList(undefined4 param_1,undefined4 param_2)

{
  RiCMap_add(&DAT_0004015c,param_1,param_2);
  return;
}



//==== RiCTask_assignCoreId @ 0002c77c size=124

void RiCTask_assignCoreId(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  long __pid;
  cpu_set_t cStack_90;
  undefined4 local_10;
  
  local_10 = param_4;
  iVar1 = RiCTimerManager_getSystemTimer();
  if ((iVar1 != 0) && (*(char *)(iVar1 + 0xf8) != '\x01')) {
    if (*(int *)(param_1 + 0xec) != 0) {
      return;
    }
    iVar1 = RiCMap_getKey(&DAT_0004015c,param_2);
    if (iVar1 == 0) {
      iVar1 = RiCCore_Create(param_2);
    }
    *(int *)(param_1 + 0xec) = iVar1;
    return;
  }
  FUN_0002ecb8(param_2,&cStack_90,*(int *)(param_1 + 0xec),local_10);
  if (*(char *)(param_1 + 200) == '\0') {
    memcpy((void *)(param_1 + 0x48),&cStack_90,0x80);
    *(undefined1 *)(param_1 + 200) = 1;
  }
  else {
    __pid = syscall(0xe0);
    iVar1 = sched_setaffinity(__pid,0x80,&cStack_90);
    if ((iVar1 == -1) && (DAT_00040500 == 0)) {
      FUN_0002ed30("sched_setaffinity","RiCOSTask_setAffinity");
    }
  }
  return;
}



//==== RiCTask_init @ 0002c7f0 size=84

void RiCTask_init(int param_1,undefined4 param_2,undefined4 param_3)

{
  if (param_1 != 0) {
    FUN_0002c62c(param_1,param_2,0,0xc000,100,1,param_3);
  }
  return;
}



//==== RiCTask_MCinit @ 0002c850 size=148

undefined4
RiCTask_MCinit(int param_1,int param_2,undefined4 param_3,undefined4 param_4,undefined4 param_5)

{
  undefined4 uVar1;
  
  if (param_1 == 0) {
    uVar1 = 0;
  }
  else {
    uVar1 = FUN_0002c62c(param_1,param_4,0,0xc000,100,1,param_5);
    if (param_2 != 0) {
      RiCTask_assignCoreId(param_1,param_2);
      RiCOSTask_setPwrState(param_1 + 0x20,param_3);
      return uVar1;
    }
  }
  return uVar1;
}



//==== RiCTask_create @ 0002c8f0 size=48

void * RiCTask_create(undefined4 param_1,undefined4 param_2)

{
  void *pvVar1;
  
  pvVar1 = RiCGetMemory(0xf0);
  if (pvVar1 != (void *)0x0) {
    RiCTask_init(pvVar1,param_1,param_2);
  }
  return pvVar1;
}



//==== RiCTask_destroyEvent @ 0002c920 size=64

void RiCTask_destroyEvent(int param_1)

{
  int iVar1;
  
  iVar1 = RiCEvent_isDeleteAfterConsume();
  if (iVar1 == 0) {
    return;
  }
  if (*(code **)(param_1 + 4) != (code *)0x0) {
    (**(code **)(param_1 + 4))();
    return;
  }
  if (param_1 == 0) {
    return;
  }
  RiCEvent_cleanup();
  RiCReturnMemory(param_1);
  return;
}



//==== RiCTask_setPriority @ 0002c954 size=28

int RiCTask_setPriority(int param_1,sched_param param_2)

{
  pthread_t *ppVar1;
  uint uVar2;
  int iVar3;
  int iStack_18;
  sched_param sStack_14;
  
  if (param_1 == 0) {
    return 0;
  }
  ppVar1 = (pthread_t *)(param_1 + 0x20);
  if (ppVar1 == (pthread_t *)0x0) {
    iVar3 = 0;
  }
  else {
    pthread_getschedparam(*ppVar1,&iStack_18,&sStack_14);
    sStack_14.__sched_priority = param_2.__sched_priority;
    uVar2 = pthread_setschedparam(*ppVar1,iStack_18,&sStack_14);
    if ((uVar2 != 0) && (DAT_00040500 == 0)) {
      FUN_0002ed30("pthread_setschedparam","RiCOSTask_setPriority");
    }
    iVar3 = 1 - uVar2;
    if (1 < uVar2) {
      iVar3 = 0;
    }
  }
  return iVar3;
}



//==== RiCTask_Init @ 0002c964 size=88

undefined4
RiCTask_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,undefined4 param_5
            ,undefined1 param_6,undefined4 param_7)

{
  undefined4 uVar1;
  
  if (param_1 == 0) {
    uVar1 = 0;
  }
  else {
    uVar1 = FUN_0002c62c(param_1,0,param_2,param_4,param_5,param_6,param_7);
    RiCTask_setPriority(param_1,param_3);
  }
  return uVar1;
}



//==== RiCTask_Create @ 0002c9bc size=88

void * RiCTask_Create(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                     undefined1 param_5,undefined4 param_6)

{
  void *pvVar1;
  
  pvVar1 = RiCGetMemory(0xf0);
  if (pvVar1 != (void *)0x0) {
    RiCTask_Init(pvVar1,param_1,param_2,param_3,param_4,param_5,param_6);
  }
  return pvVar1;
}



//==== RiCTask_MCInit @ 0002ca14 size=132

undefined4
RiCTask_MCInit(int param_1,int param_2,undefined4 param_3,undefined4 param_4,undefined4 param_5,
              undefined4 param_6,undefined4 param_7,undefined1 param_8,undefined4 param_9)

{
  undefined4 uVar1;
  
  if (param_1 == 0) {
    uVar1 = 0;
  }
  else {
    uVar1 = FUN_0002c62c(param_1,0,param_4,param_6,param_7,param_8,param_9);
    if (param_2 != 0) {
      RiCTask_assignCoreId(param_1,param_2);
      RiCOSTask_setPwrState(param_1 + 0x20,param_3);
    }
    RiCTask_setPriority(param_1,param_5);
  }
  return uVar1;
}



//==== RiCTask_MCCreate @ 0002ca98 size=104

void * RiCTask_MCCreate(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                       undefined4 param_5,undefined4 param_6,undefined1 param_7,undefined4 param_8)

{
  void *pvVar1;
  
  pvVar1 = RiCGetMemory(0xf0);
  if (pvVar1 != (void *)0x0) {
    RiCTask_MCInit(pvVar1,param_1,param_2,param_3,param_4,param_5,param_6,param_7,param_8);
  }
  return pvVar1;
}



//==== RiCTask_suspend @ 0002cb00 size=28

undefined4 RiCTask_suspend(int param_1)

{
  if (param_1 == 0) {
    return 0;
  }
  if ((pthread_t *)(param_1 + 0x20) == (pthread_t *)0x0) {
    return 0;
  }
  pthread_kill(*(pthread_t *)(param_1 + 0x20),10);
  return 1;
}



//==== RiCTask_resume @ 0002cb10 size=16

void RiCTask_resume(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCOSTask_resume(param_1 + 0x20);
  return;
}



//==== RiCTask_start @ 0002cb20 size=28

undefined4 RiCTask_start(int param_1)

{
  if (param_1 == 0) {
    return 0;
  }
  if (param_1 == -0x20) {
    return 0;
  }
  if (*(char *)(param_1 + 0x40) == '\0') {
    RiCOSTask_resume();
    return 1;
  }
  RiCOSEventFlag_signal(param_1 + 0x30);
  return 1;
}



//==== RiCTask_getOSTask @ 0002cb30 size=12

int RiCTask_getOSTask(int param_1)

{
  if (param_1 != 0) {
    param_1 = param_1 + 0x20;
  }
  return param_1;
}



//==== RiCTask_getOSHandle @ 0002cb3c size=16

void RiCTask_getOSHandle(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCOSTask_getOSHandle(param_1 + 0x20);
  return;
}



//==== NotifyAnimQueueEvent @ 0002cb4c size=4

void NotifyAnimQueueEvent(void)

{
  return;
}



//==== RiCTask_queueEvent @ 0002cb50 size=64

bool RiCTask_queueEvent(int param_1,undefined4 param_2,undefined4 param_3)

{
  int iVar1;
  
  if (param_1 == 0) {
    return false;
  }
  RiCOXF_notifyEvent();
  iVar1 = RiCOSMessageQueue_put(param_1 + 0xcc,param_2,param_3);
  return iVar1 == 1;
}



//==== RiCTask_cancelEvent @ 0002cb90 size=20

void RiCTask_cancelEvent(int param_1,undefined4 param_2)

{
  if (param_1 == 0) {
    return;
  }
  RiCEvent_setlId(param_2,0xfffffffd);
  return;
}



//==== RiCTask_cancelEvents @ 0002cba4 size=168

void RiCTask_cancelEvents(int param_1,int param_2)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  undefined1 auStack_28 [4];
  undefined1 auStack_24 [12];
  
  if (param_1 != 0) {
    uVar1 = RiCTimerManager_getSystemTimer();
    RiCTimerManager_unschedTm(uVar1,0xfffffffc,param_2);
    iVar2 = RiCReactive_supportDirectDel();
    if (iVar2 == 1) {
      RiCList_Init(auStack_24);
      RiCOSMessageQueue_getMessageLst(param_1 + 0xcc,auStack_24);
      iVar2 = RiCList_first(auStack_24,auStack_28);
      while (iVar2 != 0) {
        iVar3 = RiCEvent_getDestination(iVar2);
        if (param_2 == iVar3) {
          RiCTask_cancelEvent(param_1,iVar2);
        }
        iVar2 = RiCList_next(auStack_24,auStack_28);
      }
      RiCList_Cleanup(auStack_24);
      return;
    }
  }
  return;
}



//==== RiCTask_schedTm @ 0002cc4c size=64

void RiCTask_schedTm(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
                    undefined4 param_5)

{
  int iVar1;
  undefined4 uVar2;
  
  if (param_1 == 0) {
    return;
  }
  iVar1 = RiCTimeout_create(param_3,param_4,param_2,param_5);
  if (iVar1 == 0) {
    return;
  }
  uVar2 = RiCTimerManager_getSystemTimer();
  RiCTimerManager_set(uVar2,iVar1);
  return;
}



//==== RiCTask_unschedTm @ 0002cc8c size=40

void RiCTask_unschedTm(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 uVar1;
  
  if (param_1 == 0) {
    return;
  }
  uVar1 = RiCTimerManager_getSystemTimer();
  RiCTimerManager_unschedTm(uVar1,param_2,param_3,param_4);
  return;
}



//==== RiCTask_getTaskEndClbk @ 0002ccb4 size=16

void RiCTask_getTaskEndClbk(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCOSTask_getTaskEndClbk(param_1 + 0x20);
  return;
}



//==== RiCTask_setToGuardTask @ 0002ccc4 size=20

void RiCTask_setToGuardTask(int param_1,byte param_2)

{
  if (param_1 != 0) {
    *(byte *)(param_1 + 0xe8) = param_2 | *(byte *)(param_1 + 0xe8);
  }
  return;
}



//==== RiCTask_setEndOsTaskInCleanup @ 0002ccd8 size=28

bool RiCTask_setEndOsTaskInCleanup(int param_1,undefined1 param_2)

{
  if (param_1 == 0) {
    return false;
  }
  if (param_1 != -0x20) {
    *(undefined1 *)(param_1 + 0x44) = param_2;
  }
  return param_1 != -0x20;
}



//==== RiCTask_free @ 0002cce8 size=12

void RiCTask_free(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCMonitor_free();
  return;
}



//==== RiCTask_cleanup @ 0002ccf4 size=148

void RiCTask_cleanup(int param_1)

{
  int iVar1;
  int iVar2;
  
  if (param_1 == 0) {
    return;
  }
  if (*(char *)(param_1 + 0xe9) == '\0') {
    return;
  }
  iVar2 = param_1 + 0x20;
  iVar1 = RiCOSTask_exeOnMyTask(iVar2);
  FUN_0002c5d0(param_1);
  if (iVar1 == 0) {
    RiCTask_setEndOsTaskInCleanup(param_1,1);
    RiCOSTask_cleanup(iVar2);
  }
  RiCOSMessageQueue_cleanup(param_1 + 0xcc);
  if (*(char *)(param_1 + 0xe8) != '\0') {
    RiCTask_free(param_1);
  }
  *(undefined4 *)(param_1 + 0xe0) = 0;
  RiCMonitor_cleanup(param_1);
  if (iVar1 == 0) {
    return;
  }
  RiCOSTask_cleanup(iVar2);
  return;
}



//==== RiCTask_destroy @ 0002cd88 size=40

void RiCTask_destroy(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  if (*(char *)(param_1 + 0xe9) == '\0') {
    return;
  }
  RiCTask_cleanup();
  RiCReturnMemory(param_1);
  return;
}



//==== RiCTask_lock @ 0002cdb0 size=12

void RiCTask_lock(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCMonitor_lock();
  return;
}



//==== RiCTask_execute @ 0002cdbc size=468

int * RiCTask_execute(int param_1)

{
  bool bVar1;
  bool bVar2;
  int iVar3;
  int iVar4;
  pthread_t pVar5;
  pthread_t pVar6;
  code *pcVar7;
  int iVar8;
  int *piVar9;
  int *piVar10;
  
  if (param_1 == 0) {
    return (int *)0x0;
  }
  iVar8 = param_1 + 0xcc;
  piVar9 = (int *)0x0;
  do {
    RiCTimerManager_incNonIdleThreadCounter();
    bVar1 = false;
    piVar10 = piVar9;
LAB_0002cdd8:
    piVar9 = piVar10;
    if (*(char *)(param_1 + 0xe8) != '\0') goto LAB_0002ceac;
    while (iVar3 = RiCOSMessageQueue_get(iVar8), piVar10 = piVar9, iVar3 != 0) {
      while( true ) {
        piVar9 = (int *)RiCEvent_getDestination();
        iVar4 = RiCEvent_getlId(iVar3);
        if (iVar4 == -3) {
          RiCTask_destroyEvent(iVar3);
          goto LAB_0002cdd8;
        }
        iVar4 = RiCReactive_takeEvent(piVar9,iVar3);
        RiCTask_destroyEvent(iVar3);
        if (iVar4 != 3) goto LAB_0002cdd8;
        pVar5 = RiCOSTask_getCurrentTaskHandle();
        RiCTask_getOSTask(param_1);
        pVar6 = RiCOSTask_getOSHandle();
        iVar3 = RiCReactive_isActive(piVar9);
        if ((iVar3 == 0) || (pVar5 != pVar6)) {
          iVar3 = RiCReactive_shouldDelete(piVar9);
          if (iVar3 == 0) {
            RiCReactive_setShouldTerminate(piVar9,1);
            bVar2 = true;
            piVar9 = piVar10;
          }
          else {
            iVar3 = RiCReactive_supportDirectDel();
            if (iVar3 == 1) {
              if (((piVar9 == (int *)0x0) || (*piVar9 == 0)) ||
                 (pcVar7 = *(code **)(*piVar9 + 0xc), pcVar7 == (code *)0x0)) {
                bVar2 = true;
                RiCReactive_destroy(piVar9);
                piVar9 = piVar10;
              }
              else {
                (*pcVar7)(piVar9[7]);
                bVar2 = true;
                piVar9 = piVar10;
              }
            }
            else {
              bVar2 = true;
              RiCReactive_DelayedDestroy(piVar9);
              piVar9 = piVar10;
            }
          }
        }
        else {
          bVar2 = false;
          bVar1 = true;
        }
        iVar3 = RiCOSMessageQueue_isEmpty(iVar8);
        if (iVar3 != 0) {
          bVar2 = false;
        }
        if (*(char *)(param_1 + 0xe8) != '\0') {
          RiCTask_free(param_1);
        }
        if (!bVar2) goto LAB_0002ced0;
        if (*(char *)(param_1 + 0xe8) == '\0') break;
LAB_0002ceac:
        RiCTask_lock(param_1);
        iVar3 = RiCOSMessageQueue_get(iVar8);
        piVar10 = piVar9;
        if (iVar3 == 0) goto LAB_0002cec4;
      }
    }
LAB_0002cec4:
    if (*(char *)(param_1 + 0xe8) == '\0') {
LAB_0002ced0:
      if (bVar1) {
        return piVar9;
      }
    }
    else {
      RiCTask_free(param_1);
      if (bVar1) {
        return piVar9;
      }
    }
    RiCOXF_notifyIdle();
    RiCTimerManager_decNonIdleThreadCounter();
    RiCOSMessageQueue_pend(iVar8);
  } while( true );
}



//==== FUN_0002cf90 @ 0002cf90 size=248

undefined4 FUN_0002cf90(int param_1)

{
  int *piVar1;
  int iVar2;
  code *pcVar3;
  undefined4 uVar4;
  code *local_18;
  undefined4 *local_14;
  
  if (param_1 == 0) {
    return 0;
  }
  local_14 = (undefined4 *)0x0;
  if ((*(undefined4 **)(param_1 + 0xe0) == (undefined4 *)0x0) ||
     (pcVar3 = (code *)**(undefined4 **)(param_1 + 0xe0), pcVar3 == (code *)0x0)) {
    piVar1 = (int *)RiCTask_execute(param_1);
  }
  else {
    piVar1 = (int *)(*pcVar3)();
  }
  RiCTask_getTaskEndClbk(param_1,&local_18,&local_14,1);
  uVar4 = *local_14;
  RiCTask_setEndOsTaskInCleanup(param_1,0);
  if (piVar1 == (int *)0x0) {
    RiCTask_cleanup(param_1);
  }
  else {
    iVar2 = RiCReactive_shouldDelete(piVar1);
    if (iVar2 == 0) {
      RiCReactive_setShouldTerminate(piVar1,1);
      RiCTask_cleanup(param_1);
    }
    else if ((*piVar1 != 0) && (pcVar3 = *(code **)(*piVar1 + 0xc), pcVar3 != (code *)0x0)) {
      (*pcVar3)(piVar1[7]);
    }
  }
  if (local_18 != (code *)0x0) {
    (*local_18)(uVar4);
  }
  return 1;
}



//==== RiCTaskIsEndOfProcess @ 0002d088 size=16

undefined1 RiCTaskIsEndOfProcess(void)

{
  return DAT_00040158;
}



//==== RiCMainTask @ 0002d09c size=68

undefined * RiCMainTask(void)

{
  undefined *puVar1;
  
  puVar1 = (undefined *)RiCOXF_getDefaultActiveObject();
  if (puVar1 == (undefined *)0x0) {
    if (DAT_00040264 == '\0') {
      DAT_00040264 = '\x01';
      RiCOXF_setDefaultActiveObject();
      puVar1 = &DAT_00040174;
    }
    else {
      puVar1 = &DAT_00040174;
    }
  }
  return puVar1;
}



//==== RiCTask_cleanupAllTasks @ 0002d0e4 size=228

int RiCTask_cleanupAllTasks(void)

{
  pthread_t pVar1;
  int iVar2;
  int iVar3;
  pthread_t pVar4;
  int iVar5;
  int iVar6;
  undefined1 auStack_1c [4];
  
  DAT_00040158 = 1;
  pVar1 = RiCOSTask_getCurrentTaskHandle();
  iVar5 = 0;
  while (iVar6 = iVar5, iVar2 = RiCList_first(&DAT_0004012c,auStack_1c), iVar2 != 0) {
    FUN_0002c5d0();
    iVar3 = RiCMainTask();
    iVar5 = iVar6;
    if ((iVar2 != iVar3) && (pVar4 = RiCTask_getOSHandle(iVar2), iVar5 = iVar2, pVar4 != pVar1)) {
      RiCTask_cleanup(iVar2);
      iVar5 = iVar6;
    }
  }
  RiCList_Cleanup(&DAT_0004012c);
  iVar5 = 0;
  while (iVar2 = RiCMap_getCount(&DAT_0004015c), 0 < iVar2) {
    iVar2 = RiCMap_getKey(&DAT_0004015c,iVar5);
    if (iVar2 != 0) {
      RiCCore_Destroy();
      RiCMap_removeKey(&DAT_0004015c,iVar5);
    }
    iVar5 = iVar5 + 1;
  }
  RiCMap_Cleanup();
  DAT_0004016c = 1;
  RiCOSMutex_cleanup(&DAT_00040138);
  DAT_00040170 = 0;
  DAT_00040264 = 0;
  return iVar6;
}



//==== RiCMainTask_start @ 0002d1cc size=224

int RiCMainTask_start(int param_1)

{
  int iVar1;
  void *__dest;
  
  iVar1 = RiCMainTask();
  if (iVar1 != 0) {
    if (param_1 == 0) {
      if (RiCTask_frmThreadAffinities._12_4_ != 0) {
        RiCTask_assignCoreId();
      }
      RiCTask_execute(iVar1);
    }
    else {
      __dest = RiCGetMemory(0xac);
      if (__dest != (void *)0x0) {
        memcpy(__dest,(void *)(iVar1 + 0x20),0xac);
        RiCOSTask_init((void *)(iVar1 + 0x20),FUN_0002cf90,iVar1,"",0xc000);
        RiCOSTask_destroy(__dest);
        if (RiCTask_frmThreadAffinities._12_4_ != 0) {
          RiCTask_assignCoreId(iVar1);
        }
        RiCTask_start(iVar1);
        return iVar1;
      }
    }
  }
  return iVar1;
}



//==== RiCOXFDelay @ 0002d2c0 size=28

void RiCOXFDelay(undefined4 param_1)

{
  undefined1 auStack_20 [28];
  
  RiCDelay_init(auStack_20,param_1);
  return;
}



//==== RiCCurrentTask @ 0002d2dc size=180

int RiCCurrentTask(void)

{
  pthread_t pVar1;
  int iVar2;
  pthread_t pVar3;
  int iVar4;
  bool bVar5;
  undefined4 local_24 [2];
  
  pVar1 = RiCOSTask_getCurrentTaskHandle();
  local_24[0] = 0;
  RiCOSMutex_lock(&DAT_00040138);
  iVar2 = RiCList_first(&DAT_0004012c,local_24);
  if (iVar2 == 0) {
    iVar4 = iVar2;
  }
  else {
    do {
      pVar3 = RiCOSTask_getOSHandle(iVar2 + 0x20);
      iVar4 = 0;
      if (pVar1 == pVar3) {
        iVar4 = iVar2;
      }
      bVar5 = iVar2 == 0;
      iVar2 = RiCList_next(&DAT_0004012c,local_24);
    } while (iVar2 != 0 && (pVar1 != pVar3 || bVar5));
  }
  RiCOSMutex_free(&DAT_00040138);
  return iVar4;
}



//==== FUN_0002d3b0 @ 0002d3b0 size=112

bool FUN_0002d3b0(int param_1,int param_2)

{
  int iVar1;
  int iVar2;
  
  if (param_2 == 0) {
    return false;
  }
  iVar2 = *(int *)(param_2 + 0x24);
  if (iVar2 == 0) {
    return false;
  }
  if (*(short *)(iVar2 + 0x10) == -2) {
    iVar1 = RiCTimeout_getTimeoutId(iVar2);
    iVar2 = RiCEvent_getDestination(iVar2);
    if (param_2 == iVar2) {
      return param_1 == -4 || iVar1 == param_1;
    }
  }
  return false;
}



//==== FUN_0002d420 @ 0002d420 size=144

int FUN_0002d420(int param_1,int param_2,int param_3,uint *param_4)

{
  uint uVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  int iVar5;
  
  if (param_1 == 0) {
    iVar5 = 0;
  }
  else {
    uVar4 = 0;
    iVar5 = 0;
    while ((uVar1 = RiCCollection_getCount(param_1 + 0xbc), uVar4 < uVar1 && (iVar5 == 0))) {
      iVar2 = RiCCollection_getAt(param_1 + 0xbc,uVar4);
      iVar3 = RiCEvent_getDestination();
      if ((param_3 == iVar3) &&
         ((iVar3 = RiCTimeout_getTimeoutId(iVar2), iVar3 == param_2 || (param_2 == -4)))) {
        *param_4 = uVar4;
        iVar5 = iVar2;
      }
      uVar4 = uVar4 + 1;
    }
  }
  return iVar5;
}



//==== FUN_0002d4b0 @ 0002d4b0 size=52

void FUN_0002d4b0(int param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  if (param_1 == 0) {
    return;
  }
  iVar1 = RiCHeap_isEmpty(param_1 + 0xac);
  if (iVar1 == 0) {
    RiCHeap_top(param_1 + 0xac);
    uVar2 = RiCTimeout_getDueTime();
    *(undefined4 *)(param_1 + 0xf4) = uVar2;
    return;
  }
  return;
}



//==== RiCDelay_cleanup @ 0002d4e4 size=28

void RiCDelay_cleanup(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCOSEventFlag_cleanup();
  *(undefined1 *)(param_1 + 0x14) = 0;
  return;
}



//==== RiCDelay_destroy @ 0002d500 size=28

void RiCDelay_destroy(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCDelay_cleanup();
  RiCReturnMemory(param_1);
  return;
}



//==== RiCDelay_wakeup @ 0002d51c size=24

void RiCDelay_wakeup(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  if (*(char *)(param_1 + 0x14) == '\0') {
    return;
  }
  RiCOSEventFlag_signal();
  return;
}



//==== RiCTimerManager_init @ 0002d534 size=348

byte RiCTimerManager_init(int param_1,int param_2,int param_3,undefined1 param_4)

{
  byte bVar1;
  byte bVar2;
  byte bVar3;
  int iVar4;
  code *pcVar5;
  undefined4 uVar6;
  
  if (param_1 == 0) {
    return 0;
  }
  if (param_3 == 0) {
    param_3 = 100;
  }
  bVar1 = RiCOSMutex_init(param_1 + 0xcc);
  if (param_2 == 0) {
    param_2 = 100;
  }
  bVar2 = RiCHeap_Init(param_1 + 0xac,param_3,&LAB_0002d398);
  bVar3 = RiCCollection_Init(param_1 + 0xbc,param_3);
  bVar3 = bVar2 & bVar1 & bVar3;
  if (bVar3 == 1) {
    RiCTimeout_MemPoolSetIncrement(param_3);
    RiCTimeout_CallMemPoolIsEmpty(0);
    iVar4 = RiCTimeout_create(0,0,0,0);
    if (iVar4 != 0) {
      RiC_Destroy_RiCTimeout();
    }
    RiCTimeout_CallMemPoolIsEmpty(1);
    RiCTimeout_MemPoolSetIncrement(0);
  }
  *(int *)(param_1 + 0xf0) = param_2;
  *(undefined1 *)(param_1 + 0xf8) = param_4;
  *(undefined4 *)(param_1 + 0xf4) = 0;
  *(undefined1 *)(param_1 + 0xf9) = 0;
  iVar4 = RiCOXF_getTickTimerCreate();
  if (iVar4 == 0) {
    *(undefined4 *)(param_1 + 0xec) = 0;
    bVar1 = RiCOSTimer_init(param_1,*(undefined4 *)(param_1 + 0xf0),RiCTimerManager_cbkBridge,
                            param_1);
    bVar1 = bVar1 & bVar3;
    if (RiCTask_frmThreadAffinities._16_4_ != 0) {
      RiCOSTimer_setAffinity(param_1);
    }
  }
  else {
    pcVar5 = (code *)RiCOXF_getTickTimerCreate();
    bVar1 = bVar3 & 1;
    uVar6 = (*pcVar5)(*(undefined4 *)(param_1 + 0xf0),RiCTimerManager_cbkBridge,param_1);
    *(undefined4 *)(param_1 + 0xec) = uVar6;
  }
  RiCOSMutex_init(param_1 + 0xfc);
  *(undefined4 *)(param_1 + 0x11c) = 0;
  return bVar1;
}



//==== RiCTimerManager_cleanup @ 0002d6a0 size=84

void RiCTimerManager_cleanup(int param_1)

{
  code *pcVar1;
  
  if (param_1 == 0) {
    return;
  }
  if (*(int *)(param_1 + 0xec) == 0) {
    RiCOSTimer_cleanup();
  }
  else {
    pcVar1 = (code *)RiCOXF_getTickTimerDestroy();
    (*pcVar1)(*(undefined4 *)(param_1 + 0xec));
  }
  RiCOSMutex_cleanup(param_1 + 0xcc);
  RiCHeap_Cleanup(param_1 + 0xac);
  RiCCollection_Cleanup(param_1 + 0xbc);
  RiCOSMutex_cleanup(param_1 + 0xfc);
  return;
}



//==== RiCTimerManager_create @ 0002d6f4 size=56

void * RiCTimerManager_create
                 (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  void *pvVar1;
  
  pvVar1 = RiCGetMemory(0x120);
  if (pvVar1 != (void *)0x0) {
    RiCTimerManager_init(pvVar1,param_1,param_2,param_3,param_4);
  }
  return pvVar1;
}



//==== RiCTimerManager_destroy @ 0002d72c size=28

void RiCTimerManager_destroy(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCTimerManager_cleanup();
  RiCReturnMemory(param_1);
  return;
}



//==== RiCTimerManager_getSystemTimer @ 0002d748 size=12

undefined * RiCTimerManager_getSystemTimer(void)

{
  return &DAT_00040280;
}



//==== RiCTimerManager_set @ 0002d758 size=64

void RiCTimerManager_set(int param_1,undefined4 param_2)

{
  if (param_1 == 0) {
    return;
  }
  RiCOSMutex_lock(param_1 + 0xcc);
  RiCTimeout_setRelativeDueTime(param_2,*(undefined4 *)(param_1 + 0xf4));
  RiCHeap_add(param_1 + 0xac,param_2);
  RiCOSMutex_free(param_1 + 0xcc);
  return;
}



//==== RiCTimerManager_unschedTm @ 0002d798 size=584

void RiCTimerManager_unschedTm(int param_1,int param_2,int param_3)

{
  int iVar1;
  uint uVar2;
  undefined4 local_50;
  undefined1 auStack_4c [44];
  
  if (param_1 == 0 || param_3 == 0) {
    return;
  }
  RiCOSMutex_lock(param_1 + 0xcc);
  if (param_2 == -4) {
    iVar1 = FUN_0002d3b0(0xfffffffc,param_3);
    if (iVar1 != 0) {
      iVar1 = FUN_0002d420(param_1,0xfffffffc,param_3,&local_50);
      if (iVar1 != 0) {
        RiCEvent_setlId(iVar1,0xfffffffd);
      }
      RiCCollection_removeAt(param_1 + 0xbc,local_50);
    }
    RiCTimeout_init(auStack_4c,0xfffffffc,param_3,0,0);
    for (uVar2 = 1; uVar2 <= *(uint *)(param_1 + 0xb8); uVar2 = uVar2 + 1) {
      while (iVar1 = RiCTimeout_equals(*(undefined4 *)(*(int *)(param_1 + 0xac) + uVar2 * 4),
                                       auStack_4c), iVar1 != 0) {
        RiCHeap_remove(param_1 + 0xac,*(undefined4 *)(*(int *)(param_1 + 0xac) + uVar2 * 4));
        RiCTimeout_destroy();
        if (*(uint *)(param_1 + 0xb8) < uVar2) goto LAB_0002d928;
      }
    }
LAB_0002d928:
    RiCTimeout_cleanup(auStack_4c);
    iVar1 = FUN_0002d420(param_1,0xfffffffc,param_3,&local_50);
    if (iVar1 != 0) {
      do {
        RiCEvent_setlId(iVar1,0xfffffffd);
        RiCCollection_removeAt(param_1 + 0xbc,local_50);
        iVar1 = FUN_0002d420(param_1,0xfffffffc,param_3,&local_50);
      } while (iVar1 != 0);
    }
    goto LAB_0002d894;
  }
  iVar1 = FUN_0002d3b0(param_2,param_3);
  if (iVar1 == 0) {
    RiCTimeout_init(auStack_4c,param_2,param_3,0,0);
    for (uVar2 = 1; uVar2 <= *(uint *)(param_1 + 0xb8); uVar2 = uVar2 + 1) {
      iVar1 = RiCTimeout_equals(*(undefined4 *)(*(int *)(param_1 + 0xac) + uVar2 * 4),auStack_4c);
      if ((iVar1 != 0) && (iVar1 = *(int *)(*(int *)(param_1 + 0xac) + uVar2 * 4), iVar1 != 0))
      goto LAB_0002d840;
    }
    iVar1 = 0;
LAB_0002d840:
    RiCTimeout_cleanup(auStack_4c);
    iVar1 = RiCHeap_remove(param_1 + 0xac,iVar1);
    if (iVar1 != 0) {
      RiCTimeout_destroy();
      goto LAB_0002d894;
    }
    iVar1 = FUN_0002d420(param_1,param_2,param_3,&local_50);
    if (iVar1 == 0) goto LAB_0002d894;
LAB_0002d880:
    RiCEvent_setlId(iVar1,0xfffffffd);
  }
  else {
    iVar1 = FUN_0002d420(param_1,param_2,param_3,&local_50);
    if (iVar1 != 0) goto LAB_0002d880;
  }
  RiCCollection_removeAt(param_1 + 0xbc,local_50);
LAB_0002d894:
  RiCOSMutex_free(param_1 + 0xcc);
  return;
}



//==== RiCTimerManager_softUnschedTm @ 0002d9e0 size=52

void RiCTimerManager_softUnschedTm(int param_1,undefined4 param_2)

{
  if (param_1 == 0) {
    return;
  }
  RiCOSMutex_lock(param_1 + 0xcc);
  RiCCollection_remove(param_1 + 0xbc,param_2);
  RiCOSMutex_free(param_1 + 0xcc);
  return;
}



//==== RiCTimerManager_getElapsedTime @ 0002da14 size=12

undefined4 RiCTimerManager_getElapsedTime(int param_1)

{
  undefined4 uVar1;
  
  uVar1 = 0;
  if (param_1 != 0) {
    uVar1 = *(undefined4 *)(param_1 + 0xf4);
  }
  return uVar1;
}



//==== RiCTimerManager_setElapsedTime @ 0002da20 size=48

void RiCTimerManager_setElapsedTime(int param_1,uint param_2)

{
  if (param_1 == 0) {
    return;
  }
  RiCOSMutex_lock(param_1 + 0xcc);
  *(uint *)(param_1 + 0xf4) = param_2 & 0x7fffffff;
  RiCOSMutex_free(param_1 + 0xcc);
  return;
}



//==== RiCTimerManager_action @ 0002da50 size=96

uint RiCTimerManager_action(int param_1,undefined4 param_2)

{
  int iVar1;
  uint uVar2;
  
  if (param_1 == 0) {
    return 0;
  }
  iVar1 = RiCTimeout_isNotDelay(param_2);
  if (iVar1 == 0) {
    RiCEvent_getDestination(param_2);
    RiCDelay_wakeup();
    uVar2 = RiCTimeout_destroy(param_2);
    return uVar2;
  }
  iVar1 = RiCEvent_getDestination(param_2);
  if (iVar1 == 0) {
    return 0;
  }
  iVar1 = RiCReactive_getTask();
  if (iVar1 == 0) {
    return 0;
  }
  if (iVar1 == 0) {
    return 0;
  }
  RiCOXF_notifyEvent();
  iVar1 = RiCOSMessageQueue_put(iVar1 + 0xcc,param_2,0);
  return (uint)(iVar1 == 1);
}



//==== RiCTimerManager_goNextAndPost @ 0002dbd4 size=52

void RiCTimerManager_goNextAndPost(int param_1)

{
  bool bVar1;
  int iVar2;
  uint uVar3;
  uint uVar4;
  int iVar5;
  undefined4 *puVar6;
  undefined4 uVar7;
  int iVar8;
  
  if (param_1 == 0) {
    return;
  }
  RiCOSMutex_lock(param_1 + 0xcc);
  FUN_0002d4b0(param_1);
  RiCOSMutex_free(param_1 + 0xcc);
  if (param_1 == 0) {
    return;
  }
  iVar8 = param_1 + 0xcc;
  iVar5 = param_1 + 0xac;
  RiCOSMutex_lock(iVar8);
  do {
    bVar1 = false;
    do {
      iVar2 = RiCHeap_isEmpty(iVar5);
      if ((iVar2 != 0) || (bVar1)) {
        uVar3 = *(uint *)(param_1 + 0xf4);
        if (-1 < (int)uVar3) {
          RiCOSMutex_free(iVar8);
          return;
        }
        puVar6 = *(undefined4 **)(param_1 + 0xac);
        if ((puVar6 != (undefined4 *)0x0) && (*(int *)(param_1 + 0xb8) != 0)) {
          uVar3 = 1;
          do {
            puVar6 = puVar6 + 1;
            uVar7 = *puVar6;
            uVar3 = uVar3 + 1;
            uVar4 = RiCTimeout_getDueTime(uVar7);
            RiCTimeout_setDueTime(uVar7,uVar4 & 0x7fffffff);
          } while (uVar3 <= *(uint *)(param_1 + 0xb8));
          uVar3 = *(uint *)(param_1 + 0xf4);
        }
        *(uint *)(param_1 + 0xf4) = uVar3 & 0x7fffffff;
        RiCOSMutex_free(iVar8);
        return;
      }
      uVar7 = RiCHeap_top(iVar5);
      iVar2 = RiCHeap_isEmpty(iVar5);
      bVar1 = true;
    } while ((iVar2 != 0) ||
            (uVar4 = *(uint *)(param_1 + 0xf4), uVar3 = RiCTimeout_getDueTime(uVar7), uVar4 < uVar3)
            );
    iVar2 = RiCTimeout_isNotDelay(uVar7);
    RiCTimerManager_action(param_1,uVar7);
    RiCHeap_trim(iVar5);
    if (iVar2 != 0) {
      RiCCollection_add(param_1 + 0xbc,uVar7);
    }
  } while( true );
}



//==== RiCTimerManager_cbkBridge @ 0002dc08 size=124

void RiCTimerManager_cbkBridge(int param_1)

{
  bool bVar1;
  int iVar2;
  uint uVar3;
  uint uVar4;
  int iVar5;
  undefined4 *puVar6;
  undefined4 uVar7;
  int iVar8;
  
  if (param_1 == 0) {
    return;
  }
  RiCOSMutex_lock(param_1 + 0xcc);
  if (*(char *)(param_1 + 0xf8) == '\0') {
    RiCOSMutex_lock(&DAT_0004037c);
    iVar5 = DAT_0004039c;
    RiCOSMutex_free(&DAT_0004037c);
    if (iVar5 == 0) {
      FUN_0002d4b0(param_1);
    }
  }
  else {
    *(int *)(param_1 + 0xf4) = *(int *)(param_1 + 0xf4) + *(int *)(param_1 + 0xf0);
  }
  RiCOSMutex_free(param_1 + 0xcc);
  if (param_1 == 0) {
    return;
  }
  iVar8 = param_1 + 0xcc;
  iVar5 = param_1 + 0xac;
  RiCOSMutex_lock(iVar8);
  do {
    bVar1 = false;
    do {
      iVar2 = RiCHeap_isEmpty(iVar5);
      if ((iVar2 != 0) || (bVar1)) {
        uVar3 = *(uint *)(param_1 + 0xf4);
        if (-1 < (int)uVar3) {
          RiCOSMutex_free(iVar8);
          return;
        }
        puVar6 = *(undefined4 **)(param_1 + 0xac);
        if ((puVar6 != (undefined4 *)0x0) && (*(int *)(param_1 + 0xb8) != 0)) {
          uVar3 = 1;
          do {
            puVar6 = puVar6 + 1;
            uVar7 = *puVar6;
            uVar3 = uVar3 + 1;
            uVar4 = RiCTimeout_getDueTime(uVar7);
            RiCTimeout_setDueTime(uVar7,uVar4 & 0x7fffffff);
          } while (uVar3 <= *(uint *)(param_1 + 0xb8));
          uVar3 = *(uint *)(param_1 + 0xf4);
        }
        *(uint *)(param_1 + 0xf4) = uVar3 & 0x7fffffff;
        RiCOSMutex_free(iVar8);
        return;
      }
      uVar7 = RiCHeap_top(iVar5);
      iVar2 = RiCHeap_isEmpty(iVar5);
      bVar1 = true;
    } while ((iVar2 != 0) ||
            (uVar4 = *(uint *)(param_1 + 0xf4), uVar3 = RiCTimeout_getDueTime(uVar7), uVar4 < uVar3)
            );
    iVar2 = RiCTimeout_isNotDelay(uVar7);
    RiCTimerManager_action(param_1,uVar7);
    RiCHeap_trim(iVar5);
    if (iVar2 != 0) {
      RiCCollection_add(param_1 + 0xbc,uVar7);
    }
  } while( true );
}



//==== RiCTimerManager_incNonIdleThreadCounter @ 0002dc88 size=60

void RiCTimerManager_incNonIdleThreadCounter(void)

{
  int iVar1;
  undefined4 in_r3;
  
  if (DAT_00040378 == '\0') {
    RiCOSMutex_lock(&DAT_0004037c);
    iVar1 = DAT_0004039c;
    DAT_0004039c = DAT_0004039c + 1;
    RiCOSMutex_free(&DAT_0004037c,iVar1,DAT_0004039c,in_r3);
    return;
  }
  return;
}



//==== RiCTimerManager_decNonIdleThreadCounter @ 0002dcc8 size=68

void RiCTimerManager_decNonIdleThreadCounter(void)

{
  if (DAT_00040378 != '\0') {
    return;
  }
  RiCOSMutex_lock(&DAT_0004037c);
  if (0 < DAT_0004039c) {
    DAT_0004039c = DAT_0004039c + -1;
  }
  RiCOSMutex_free(&DAT_0004037c);
  return;
}



//==== RiCDelay_init @ 0002dd14 size=136

undefined4 RiCDelay_init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  
  if ((param_1 == 0) ||
     (iVar1 = RiCTimeout_create(0xffffffff,param_1,param_2,0,param_4), iVar1 == 0)) {
    return 0;
  }
  RiCTimerManager_set(&DAT_00040280);
  RiCTimerManager_decNonIdleThreadCounter();
  uVar2 = RiCOSEventFlag_init(param_1);
  RiCOSEventFlag_reset(param_1);
  *(undefined1 *)(param_1 + 0x14) = 1;
  RiCOSEventFlag_wait(param_1,0xffffffff);
  RiCTimerManager_incNonIdleThreadCounter();
  RiCOSEventFlag_cleanup(param_1);
  *(undefined1 *)(param_1 + 0x14) = 0;
  return uVar2;
}



//==== RiCDelay_create @ 0002dda0 size=40

void * RiCDelay_create(undefined4 param_1)

{
  void *pvVar1;
  
  pvVar1 = RiCGetMemory(0x18);
  if (pvVar1 != (void *)0x0) {
    RiCDelay_init(pvVar1,param_1);
  }
  return pvVar1;
}



//==== consumeTime @ 0002ddc8 size=120

void consumeTime(undefined4 param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  undefined1 auStack_24 [20];
  undefined4 uStack_10;
  
  if (DAT_00040378 != '\0') {
    return;
  }
  uStack_10 = param_4;
  if ((param_2 == 0) && (param_2 = RiCMainTask(), param_2 == 0)) {
    return;
  }
  iVar1 = *(int *)(param_2 + 0xec);
  if (iVar1 == 0) {
    RiCTask_assignCoreId(param_2,0);
    iVar1 = *(int *)(param_2 + 0xec);
    if (iVar1 == 0) {
      return;
    }
  }
  RiCOSEventFlag_init(auStack_24);
  if (iVar1 != 0) {
    RiC_Create_evGetBusy(param_1,auStack_24);
    uVar2 = RiCReactive_getEvent();
    RiCReactive_gen(iVar1 + 0xf0,uVar2,0);
  }
  iVar1 = RiCTimerManager_getSystemTimer();
  if ((iVar1 == 0) || (*(char *)(iVar1 + 0xf8) != '\0')) {
    RiCOSEventFlag_wait(auStack_24,0xffffffff);
    RiCOSEventFlag_cleanup(auStack_24);
    return;
  }
  RiCTimerManager_decNonIdleThreadCounter();
  RiCOSEventFlag_wait(auStack_24,0xffffffff);
  RiCTimerManager_incNonIdleThreadCounter();
  RiCOSEventFlag_cleanup(auStack_24);
  return;
}



//==== RiCTimerManager_cbkBridgeWithTime @ 0002de38 size=308

void RiCTimerManager_cbkBridgeWithTime(int param_1,undefined4 param_2)

{
  bool bVar1;
  int iVar2;
  uint uVar3;
  uint uVar4;
  int iVar5;
  undefined4 *puVar6;
  undefined4 uVar7;
  int iVar8;
  
  if (param_1 == 0) {
    return;
  }
  *(undefined4 *)(param_1 + 0xf4) = param_2;
  if (param_1 == 0) {
    return;
  }
  iVar8 = param_1 + 0xcc;
  iVar5 = param_1 + 0xac;
  RiCOSMutex_lock(iVar8);
  do {
    bVar1 = false;
    do {
      iVar2 = RiCHeap_isEmpty(iVar5);
      if ((iVar2 != 0) || (bVar1)) {
        uVar3 = *(uint *)(param_1 + 0xf4);
        if (-1 < (int)uVar3) {
          RiCOSMutex_free(iVar8);
          return;
        }
        puVar6 = *(undefined4 **)(param_1 + 0xac);
        if ((puVar6 != (undefined4 *)0x0) && (*(int *)(param_1 + 0xb8) != 0)) {
          uVar3 = 1;
          do {
            puVar6 = puVar6 + 1;
            uVar7 = *puVar6;
            uVar3 = uVar3 + 1;
            uVar4 = RiCTimeout_getDueTime(uVar7);
            RiCTimeout_setDueTime(uVar7,uVar4 & 0x7fffffff);
          } while (uVar3 <= *(uint *)(param_1 + 0xb8));
          uVar3 = *(uint *)(param_1 + 0xf4);
        }
        *(uint *)(param_1 + 0xf4) = uVar3 & 0x7fffffff;
        RiCOSMutex_free(iVar8);
        return;
      }
      uVar7 = RiCHeap_top(iVar5);
      iVar2 = RiCHeap_isEmpty(iVar5);
      bVar1 = true;
    } while ((iVar2 != 0) ||
            (uVar4 = *(uint *)(param_1 + 0xf4), uVar3 = RiCTimeout_getDueTime(uVar7), uVar4 < uVar3)
            );
    iVar2 = RiCTimeout_isNotDelay(uVar7);
    RiCTimerManager_action(param_1,uVar7);
    RiCHeap_trim(iVar5);
    if (iVar2 != 0) {
      RiCCollection_add(param_1 + 0xbc,uVar7);
    }
  } while( true );
}



//==== RiCCloseHandleEvent_Init @ 0002dea8 size=64

void RiCCloseHandleEvent_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  if (param_1 == 0) {
    return;
  }
  *(code **)(param_1 + 4) = RiC_Destroy_RiCCloseHandleEvent;
  RiCEvent_init(param_1,1,0,&__DT_PLTGOT,param_4);
  *(undefined4 *)(param_1 + 0x14) = param_2;
  *(undefined2 *)(param_1 + 0x10) = 1;
  return;
}



//==== RiC_Destroy_RiCCloseHandleEvent @ 0002def4 size=24

void RiC_Destroy_RiCCloseHandleEvent(undefined4 param_1)

{
  RiCCloseHandleEvent_Cleanup();
  RiCReturnMemory(param_1);
  return;
}



//==== RiC_Create_RiCCloseHandleEvent @ 0002df0c size=36

void * RiC_Create_RiCCloseHandleEvent(undefined4 param_1)

{
  void *pvVar1;
  
  pvVar1 = RiCGetMemory(0x18);
  RiCCloseHandleEvent_Init(pvVar1,param_1);
  return pvVar1;
}



//==== RiCHandleCloser_Init @ 0002df30 size=176

void RiCHandleCloser_Init(int param_1)

{
  RiCTask_Init(param_1,"_omCloseHandle",0,0xc000,100,1,0);
  RiCReactive_init(param_1 + 0xf0,param_1,param_1,&DAT_0003f3b4);
  RiCTask_setToGuardTask(param_1,1);
  *(undefined4 *)(param_1 + 0x134) = 0;
  *(undefined4 *)(param_1 + 0x138) = 0;
  if (RiCTask_frmThreadAffinities._8_4_ == 0) {
    return;
  }
  RiCTask_assignCoreId(param_1);
  return;
}



//==== RiCHandleCloser_Instance @ 0002dffc size=76

undefined * RiCHandleCloser_Instance(int param_1)

{
  if (DAT_000404dc != '\0') {
    return &DAT_000403a0;
  }
  if (param_1 == 0) {
    return (undefined *)0x0;
  }
  RiCHandleCloser_Init(&DAT_000403a0);
  DAT_000404d0 = param_1;
  DAT_000404dc = 1;
  return &DAT_000403a0;
}



//==== RiCHandleCloser_genCloseEvent @ 0002e04c size=48

void RiCHandleCloser_genCloseEvent(void)

{
  undefined4 uVar1;
  int iVar2;
  
  uVar1 = RiC_Create_RiCCloseHandleEvent();
  RiCEvent_setFrameworkEvent(uVar1,1);
  iVar2 = RiCHandleCloser_Instance(0);
  RiCReactive_gen(iVar2 + 0xf0,uVar1,0);
  return;
}



//==== RiCHandleCloser_Cleanup @ 0002e07c size=52

void RiCHandleCloser_Cleanup(undefined *param_1)

{
  if (param_1 == (undefined *)0x0) {
    return;
  }
  RiCReactive_cleanup(param_1 + 0xf0);
  RiCTask_cleanup(param_1);
  if (param_1 == &DAT_000403a0) {
    DAT_000404dc = 0;
  }
  return;
}



//==== RiCHandleCloser_startBehavior @ 0002e0b4 size=40

int RiCHandleCloser_startBehavior(int param_1)

{
  int iVar1;
  
  iVar1 = RiCReactive_startBehavior(param_1 + 0xf0);
  if (iVar1 != 0) {
    RiCTask_start(param_1);
  }
  return iVar1;
}



//==== RiCHdlCls_cleanup @ 0002e0dc size=44

void RiCHdlCls_cleanup(void)

{
  if (DAT_000404dc == '\x01') {
    RiCHandleCloser_Cleanup(&DAT_000403a0);
    DAT_000404dc = 0;
    return;
  }
  return;
}



//==== RiCMemoryAllocator_cleanup @ 0002e10c size=12

void RiCMemoryAllocator_cleanup(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCMonitor_cleanup();
  return;
}



//==== RiCMemoryAllocator_returnMemory @ 0002e118 size=124

void RiCMemoryAllocator_returnMemory(int param_1,int param_2,int param_3,undefined4 param_4)

{
  if (param_1 == 0 || param_2 == 0) {
    return;
  }
  if ((param_3 != 0) && (*(int *)(param_1 + 0x38) != param_3)) {
    RiCReturnMemory(param_2,param_2,param_3,param_4);
    return;
  }
  if (*(char *)(param_1 + 0x44) != '\0') {
    RiCMonitor_lock(param_1);
  }
  (**(code **)(param_1 + 0x30))(param_2,*(undefined4 *)(param_1 + 0x24));
  *(int *)(param_1 + 0x24) = param_2;
  if (*(char *)(param_1 + 0x44) == '\0') {
    return;
  }
  RiCMonitor_free(param_1);
  return;
}



//==== RiCMemoryAllocator_allocPool @ 0002e194 size=52

void * RiCMemoryAllocator_allocPool(int param_1,int param_2,size_t param_3)

{
  void *pvVar1;
  
  if (param_1 != 0) {
    if (*(size_t *)(param_1 + 0x38) != param_3) {
      pvVar1 = RiCGetMemory(param_3);
      return pvVar1;
    }
    if (param_2 != 0) {
      pvVar1 = RiCGetMemory(*(size_t *)(param_1 + 0x38) * param_2);
      return pvVar1;
    }
  }
  return (void *)0x0;
}



//==== RiCMemoryAllocator_initiatePool @ 0002e1c8 size=136

undefined4 RiCMemoryAllocator_initiatePool(int param_1,int param_2,int param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  
  if (param_1 == 0) {
    return 0;
  }
  if (param_2 == 0 || param_3 == 0) {
    *(undefined4 *)(param_1 + 0x24) = 0;
    return 0;
  }
  iVar2 = 0;
  param_3 = param_3 + -1;
  if (param_3 != 0) {
    do {
      iVar1 = *(int *)(param_1 + 0x38) * iVar2;
      iVar2 = iVar2 + 1;
      (**(code **)(param_1 + 0x30))(param_2 + iVar1,param_2 + iVar1 + *(int *)(param_1 + 0x38));
    } while (iVar2 != param_3);
  }
  (**(code **)(param_1 + 0x30))
            (*(int *)(param_1 + 0x38) * param_3 + param_2,0,*(int *)(param_1 + 0x38),
             *(code **)(param_1 + 0x30),param_4);
  *(int *)(param_1 + 0x24) = param_2;
  return 1;
}



//==== RiCMemoryAllocator_init @ 0002e250 size=156

void RiCMemoryAllocator_init
               (int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4,
               undefined4 param_5,undefined1 param_6,undefined4 param_7,undefined4 param_8,
               undefined4 param_9)

{
  int iVar1;
  
  if (param_1 == 0) {
    return;
  }
  *(undefined4 *)(param_1 + 0x20) = param_2;
  *(undefined4 *)(param_1 + 0x38) = param_3;
  *(undefined4 *)(param_1 + 0x40) = param_4;
  *(undefined4 *)(param_1 + 0x3c) = param_5;
  *(undefined1 *)(param_1 + 0x44) = param_6;
  *(undefined4 *)(param_1 + 0x2c) = param_7;
  *(undefined4 *)(param_1 + 0x30) = param_8;
  *(undefined4 *)(param_1 + 0x34) = param_9;
  *(undefined1 *)(param_1 + 0x45) = 1;
  *(undefined4 *)(param_1 + 0x28) = 0;
  iVar1 = RiCMonitor_init();
  if (iVar1 == 0) {
    return;
  }
  if (*(char *)(param_1 + 0x44) != '\0') {
    RiCMonitor_lock(param_1);
  }
  RiCMemoryAllocator_initiatePool
            (param_1,*(undefined4 *)(param_1 + 0x20),*(undefined4 *)(param_1 + 0x40));
  if (*(char *)(param_1 + 0x44) == '\0') {
    return;
  }
  RiCMonitor_free(param_1);
  return;
}



//==== RiCMemoryAllocator_getMemory @ 0002e2ec size=244

int RiCMemoryAllocator_getMemory(int param_1,int param_2)

{
  undefined4 uVar1;
  int iVar2;
  
  if (param_1 == 0) {
    return 0;
  }
  if (param_2 == 0) {
    if (*(char *)(param_1 + 0x44) == '\0') goto LAB_0002e30c;
LAB_0002e360:
    RiCMonitor_lock(param_1);
    iVar2 = *(int *)(param_1 + 0x24);
  }
  else {
    if (*(int *)(param_1 + 0x38) != param_2) {
      return 0;
    }
    if (*(char *)(param_1 + 0x44) != '\0') goto LAB_0002e360;
LAB_0002e30c:
    iVar2 = *(int *)(param_1 + 0x24);
  }
  if (iVar2 == 0) {
    if (*(char *)(param_1 + 0x45) != '\0') {
      (**(code **)(param_1 + 0x34))();
    }
    if (*(code **)(param_1 + 0x28) == (code *)0x0) {
      uVar1 = RiCMemoryAllocator_allocPool
                        (param_1,*(undefined4 *)(param_1 + 0x3c),*(undefined4 *)(param_1 + 0x38));
    }
    else {
      uVar1 = (**(code **)(param_1 + 0x28))(*(undefined4 *)(param_1 + 0x3c));
    }
    RiCMemoryAllocator_initiatePool(param_1,uVar1,*(undefined4 *)(param_1 + 0x3c));
    iVar2 = *(int *)(param_1 + 0x24);
    if (iVar2 == 0) goto LAB_0002e328;
  }
  uVar1 = (**(code **)(param_1 + 0x2c))(iVar2);
  *(undefined4 *)(param_1 + 0x24) = uVar1;
LAB_0002e328:
  if (*(char *)(param_1 + 0x44) != '\0') {
    RiCMonitor_free(param_1);
  }
  return iVar2;
}



//==== RiCMemoryAllocator_setIncrNum @ 0002e3e0 size=12

void RiCMemoryAllocator_setIncrNum(int param_1,undefined4 param_2)

{
  if (param_1 != 0) {
    *(undefined4 *)(param_1 + 0x3c) = param_2;
  }
  return;
}



//==== RiCMemoryAllocator_callIsEmpty @ 0002e3ec size=12

void RiCMemoryAllocator_callIsEmpty(int param_1,undefined1 param_2)

{
  if (param_1 != 0) {
    *(undefined1 *)(param_1 + 0x45) = param_2;
  }
  return;
}



//==== RiCMemoryAllocator_setAllocator @ 0002e3f8 size=12

void RiCMemoryAllocator_setAllocator(int param_1,undefined4 param_2)

{
  if (param_1 != 0) {
    *(undefined4 *)(param_1 + 0x28) = param_2;
  }
  return;
}



//==== RiCMonitor_init @ 0002e404 size=12

void RiCMonitor_init(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCOSMutex_init();
  return;
}



//==== RiCMonitor_cleanup @ 0002e410 size=12

void RiCMonitor_cleanup(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCOSMutex_cleanup();
  return;
}



//==== RiCMonitor_destroy @ 0002e420 size=24

void RiCMonitor_destroy(void *param_1)

{
  if (param_1 == (void *)0x0) {
    return;
  }
  if (param_1 == (void *)0x0) {
    return;
  }
  RiCOSMutex_cleanup();
  free(param_1);
  return;
}



//==== RiCMonitor_lock @ 0002e42c size=12

void RiCMonitor_lock(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCOSMutex_lock();
  return;
}



//==== RiCMonitor_free @ 0002e438 size=32

undefined4 RiCMonitor_free(int param_1)

{
  if (param_1 == 0) {
    return 0;
  }
  RiCOSMutex_free();
  return 1;
}



//==== RiCOutput_Init @ 0002e458 size=12

void RiCOutput_Init(void)

{
  RiCOSMutex_init(&DAT_000404e0);
  return;
}



//==== RiCNotifyToError @ 0002e468 size=84

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void RiCNotifyToError(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCOSMutex_lock(&DAT_000404e0);
  fprintf(_stderr,"%s\n",param_1);
  fflush(_stderr);
  RiCOSMutex_free(&DAT_000404e0);
  return;
}



//==== RiCNotifyToOutput @ 0002e4cc size=84

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void RiCNotifyToOutput(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCOSMutex_lock(&DAT_000404e0);
  fprintf(_stdout,"%s\n",param_1);
  fflush(_stdout);
  RiCOSMutex_free(&DAT_000404e0);
  return;
}



//==== RiCOutput_cleanup @ 0002e530 size=12

void RiCOutput_cleanup(void)

{
  RiCOSMutex_cleanup(&DAT_000404e0);
  return;
}



//==== IRiCReactive_Init @ 0002e540 size=8

void IRiCReactive_Init(undefined4 *param_1,undefined4 param_2)

{
  *param_1 = param_2;
  return;
}



//==== IRiCReactive_gen @ 0002e548 size=68

undefined4 IRiCReactive_gen(int *param_1)

{
  undefined4 uVar1;
  int *piVar2;
  
  if (param_1 == (int *)0x0) {
    return 0;
  }
  piVar2 = (int *)*param_1;
  if (piVar2 == (int *)0x0) {
    return 0;
  }
  if ((code *)piVar2[1] == (code *)0x0) {
    return 0;
  }
  uVar1 = (*(code *)piVar2[1])((int)param_1 - *piVar2);
  return uVar1;
}



//==== RiCCore_Cleanup @ 0002e5a4 size=28

void RiCCore_Cleanup(int param_1)

{
  RiCReactive_cleanup(param_1 + 0xf0);
  RiCTask_cleanup(param_1);
  return;
}



//==== RiCCore_Destroy @ 0002e5c0 size=28

void RiCCore_Destroy(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCCore_Cleanup();
  RiCReturnMemory(param_1);
  return;
}



//==== evGetBusy_Init @ 0002e5dc size=64

void evGetBusy_Init(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  RiCEvent_init(param_1,0x48a9,0,param_4,param_4);
  *(undefined4 *)(param_1 + 0x14) = param_2;
  *(undefined4 *)(param_1 + 0x18) = param_3;
  *(code **)(param_1 + 4) = RiC_Destroy_evGetBusy;
  return;
}



//==== RiC_Destroy_evGetBusy @ 0002e628 size=28

void RiC_Destroy_evGetBusy(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  evGetBusy_Cleanup();
  RiCReturnMemory(param_1);
  return;
}



//==== RiC_Create_evGetBusy @ 0002e644 size=48

void * RiC_Create_evGetBusy(undefined4 param_1,undefined4 param_2)

{
  void *pvVar1;
  
  pvVar1 = RiCGetMemory(0x1c);
  if (pvVar1 != (void *)0x0) {
    evGetBusy_Init(pvVar1,param_1,param_2);
  }
  return pvVar1;
}



//==== RiCCore_ElapsedTime @ 0002e674 size=32

int RiCCore_ElapsedTime(int param_1)

{
  int iVar1;
  int iVar2;
  
  RiCTimerManager_getSystemTimer();
  iVar1 = RiCTimerManager_getElapsedTime();
  iVar2 = *(int *)(param_1 + 0x138);
  *(int *)(param_1 + 0x138) = iVar1;
  return iVar1 - iVar2;
}



//==== RiCCore_consumeTime @ 0002e694 size=156

void RiCCore_consumeTime(int param_1,undefined4 param_2)

{
  undefined4 uVar1;
  int iVar2;
  undefined1 auStack_24 [20];
  
  RiCOSEventFlag_init(auStack_24);
  if (param_1 != 0) {
    RiC_Create_evGetBusy(param_2,auStack_24);
    uVar1 = RiCReactive_getEvent();
    RiCReactive_gen(param_1 + 0xf0,uVar1,0);
  }
  iVar2 = RiCTimerManager_getSystemTimer();
  if ((iVar2 == 0) || (*(char *)(iVar2 + 0xf8) != '\0')) {
    RiCOSEventFlag_wait(auStack_24,0xffffffff);
    RiCOSEventFlag_cleanup(auStack_24);
    return;
  }
  RiCTimerManager_decNonIdleThreadCounter();
  RiCOSEventFlag_wait(auStack_24,0xffffffff);
  RiCTimerManager_incNonIdleThreadCounter();
  RiCOSEventFlag_cleanup(auStack_24);
  return;
}



//==== RiCCore_startBehavior @ 0002e730 size=52

int RiCCore_startBehavior(int param_1)

{
  int iVar1;
  
  iVar1 = RiCReactive_startBehavior(param_1 + 0xf0);
  if (iVar1 == 1) {
    RiCTask_start(param_1);
    return 1;
  }
  return iVar1;
}



//==== RiCCore_Init @ 0002e768 size=196

int RiCCore_Init(int param_1,undefined4 param_2)

{
  int iVar1;
  
  *(undefined4 *)(param_1 + 0x130) = 0;
  *(undefined4 *)(param_1 + 0x134) = 0;
  RiCTask_Init(param_1,"OMCore",0,0xc000,100,0,0);
  RiCReactive_init(param_1 + 0xf0,param_1,param_1,&DAT_0003f3d8);
  RiCReactive_setActive(param_1 + 0xf0,1);
  TimeReqList_Init(param_1 + 0x13c);
  *(undefined4 *)(param_1 + 0x148) = 0;
  *(undefined4 *)(param_1 + 0x130) = param_2;
  *(undefined4 *)(param_1 + 0x134) = 0;
  RiCTask_addToCoreList(param_2,param_1);
  iVar1 = RiCReactive_startBehavior(param_1 + 0xf0);
  if (iVar1 == 1) {
    RiCTask_start(param_1);
    return 1;
  }
  return iVar1;
}



//==== RiCCore_Create @ 0002e838 size=52

void * RiCCore_Create(undefined4 param_1)

{
  void *pvVar1;
  
  pvVar1 = RiCGetMemory(0x14c);
  if (pvVar1 != (void *)0x0) {
    RiCCore_Init(pvVar1,param_1);
    RiCReactive_setshouldDelete((int)pvVar1 + 0xf0,1);
  }
  return pvVar1;
}



//==== TimeReqList_GetStep @ 0002e870 size=136

int TimeReqList_GetStep(undefined4 param_1)

{
  int iVar1;
  uint uVar2;
  undefined1 auStack_14 [4];
  
  uVar2 = 0xffffffff;
  iVar1 = RiCList_isEmpty();
  if (iVar1 != 0) {
    return -1;
  }
  iVar1 = RiCList_first(param_1,auStack_14);
  while (iVar1 != 0) {
    if (*(uint *)(iVar1 + 4) <= uVar2) {
      uVar2 = *(uint *)(iVar1 + 4);
    }
    iVar1 = RiCList_next(param_1,auStack_14);
  }
  iVar1 = RiCList_getCount(param_1);
  return iVar1 * uVar2;
}



//==== TimeReqList_IsEmpty @ 0002e900 size=24

bool TimeReqList_IsEmpty(void)

{
  int iVar1;
  
  iVar1 = RiCList_isEmpty();
  return iVar1 == 1;
}



//==== TimeReqList_Create @ 0002e918 size=32

void * TimeReqList_Create(void)

{
  void *pvVar1;
  
  pvVar1 = RiCGetMemory(0xc);
  if (pvVar1 != (void *)0x0) {
    TimeReqList_Init();
  }
  return pvVar1;
}



//==== TimeReqList_Destroy @ 0002e938 size=28

void TimeReqList_Destroy(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  TimeReqList_Cleanup();
  RiCReturnMemory(param_1);
  return;
}



//==== TimeReq_Init @ 0002e954 size=8

void TimeReq_Init(undefined4 *param_1,undefined4 param_2,undefined4 param_3)

{
  *param_1 = param_2;
  param_1[1] = param_3;
  return;
}



//==== TimeReq_Cleanup @ 0002e95c size=4

void TimeReq_Cleanup(void)

{
  return;
}



//==== TimeReq_Create @ 0002e960 size=48

void * TimeReq_Create(undefined4 param_1,undefined4 param_2)

{
  void *pvVar1;
  
  pvVar1 = RiCGetMemory(8);
  if (pvVar1 != (void *)0x0) {
    TimeReq_Init(pvVar1,param_1,param_2);
  }
  return pvVar1;
}



//==== TimeReqList_add @ 0002e990 size=36

void TimeReqList_add(undefined4 param_1,undefined4 param_2,undefined4 param_3)

{
  undefined4 uVar1;
  
  uVar1 = TimeReq_Create(param_2,param_3);
  RiCList_addTail(param_1,uVar1);
  return;
}



//==== TimeReq_Destroy @ 0002e9b4 size=28

void TimeReq_Destroy(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  TimeReq_Cleanup();
  RiCReturnMemory(param_1);
  return;
}



//==== TimeReqList_Reduce @ 0002e9d0 size=236

void TimeReqList_Reduce(undefined4 param_1,undefined4 param_2)

{
  int iVar1;
  int iVar2;
  undefined4 *puVar3;
  undefined4 uVar4;
  int iVar5;
  uint in_fpscr;
  double dVar6;
  undefined1 auStack_38 [4];
  undefined1 auStack_34 [16];
  
  iVar1 = RiCList_first(param_1,auStack_38);
  RiCList_Init(auStack_34);
  while (iVar1 != 0) {
    iVar5 = *(int *)(iVar1 + 4);
    uVar4 = RiCList_getCount(param_1);
    iVar2 = __aeabi_uidiv(param_2,uVar4);
    iVar5 = iVar5 - iVar2;
    *(int *)(iVar1 + 4) = iVar5;
    dVar6 = (double)VectorUnsignedToFloat(iVar5,(byte)(in_fpscr >> 0x16) & 3);
    in_fpscr = in_fpscr & 0xfffffff;
    if (dVar6 < 0.5) {
      RiCList_addTail(auStack_34,iVar1);
    }
    iVar1 = RiCList_next(param_1,auStack_38);
  }
  puVar3 = (undefined4 *)RiCList_first(auStack_34,auStack_38);
  while (puVar3 != (undefined4 *)0x0) {
    uVar4 = *puVar3;
    RiCList_remove(param_1,puVar3);
    TimeReq_Destroy(puVar3);
    puVar3 = (undefined4 *)RiCList_next(auStack_34,auStack_38);
    RiCOSEventFlag_signal(uVar4);
  }
  return;
}



//==== FUN_0002eabc @ 0002eabc size=504

undefined4 FUN_0002eabc(int param_1,int param_2)

{
  undefined4 uVar1;
  undefined4 uVar2;
  int iVar3;
  int iVar4;
  int iVar5;
  
  iVar3 = *(int *)(param_1 + 0x148);
  iVar4 = *(int *)(param_1 + 0x114);
  if (iVar3 == 2) {
    if (param_2 == 0x48a9) {
      TimeReqList_add(param_1 + 0x13c,*(undefined4 *)(iVar4 + 0x18),*(undefined4 *)(iVar4 + 0x14));
      RiCTimerManager_getSystemTimer();
      uVar1 = RiCTimerManager_getElapsedTime();
      *(undefined4 *)(param_1 + 0x148) = 3;
      *(undefined4 *)(param_1 + 0x138) = uVar1;
      uVar1 = TimeReqList_GetStep(param_1 + 0x13c);
      uVar2 = *(undefined4 *)(param_1 + 0x110);
LAB_0002ebd4:
      RiCTask_schedTm(uVar2,uVar1,1,param_1 + 0xf0,0);
      return 1;
    }
  }
  else if (iVar3 == 3) {
    if (param_2 == -2) {
      iVar3 = RiCTimeout_getTimeoutId(iVar4);
      if (iVar3 == 1) {
        RiCTask_unschedTm(*(undefined4 *)(param_1 + 0x110),1,param_1 + 0xf0);
        iVar3 = RiCCore_ElapsedTime(param_1);
        *(int *)(param_1 + 0x134) = *(int *)(param_1 + 0x134) + iVar3;
        TimeReqList_Reduce(param_1 + 0x13c,iVar3);
        RiCReactive_pushNullConfig(param_1 + 0xf0);
        *(undefined4 *)(param_1 + 0x148) = 1;
        return 1;
      }
    }
    else if (param_2 == 0x48a9) {
      iVar5 = param_1 + 0x13c;
      RiCTask_unschedTm(*(undefined4 *)(param_1 + 0x110),1,param_1 + 0xf0);
      iVar3 = RiCCore_ElapsedTime(param_1);
      *(int *)(param_1 + 0x134) = *(int *)(param_1 + 0x134) + iVar3;
      TimeReqList_Reduce(iVar5,iVar3);
      TimeReqList_add(iVar5,*(undefined4 *)(iVar4 + 0x18),*(undefined4 *)(iVar4 + 0x14));
      *(undefined4 *)(param_1 + 0x148) = 3;
      uVar1 = TimeReqList_GetStep(iVar5);
      uVar2 = *(undefined4 *)(param_1 + 0x110);
      goto LAB_0002ebd4;
    }
  }
  else if ((iVar3 == 1) && (param_2 == -1)) {
    iVar4 = param_1 + 0x13c;
    iVar3 = TimeReqList_IsEmpty(iVar4);
    if (iVar3 != 0) {
      RiCReactive_popNullConfig(param_1 + 0xf0);
      *(undefined4 *)(param_1 + 0x148) = 2;
      return 1;
    }
    iVar3 = TimeReqList_IsEmpty(iVar4);
    if (iVar3 == 0) {
      RiCReactive_popNullConfig(param_1 + 0xf0);
      *(undefined4 *)(param_1 + 0x148) = 3;
      uVar1 = TimeReqList_GetStep(iVar4);
      RiCTask_schedTm(*(undefined4 *)(param_1 + 0x110),uVar1,1,param_1 + 0xf0,0);
      return 1;
    }
  }
  return 0;
}



//==== User2handler @ 0002ecb4 size=4

void User2handler(void)

{
  return;
}



//==== FUN_0002ecb8 @ 0002ecb8 size=76

void FUN_0002ecb8(uint param_1,uint *param_2)

{
  uint uVar1;
  uint uVar2;
  
  memset(param_2,0,0x80);
  uVar2 = 0;
  do {
    uVar1 = param_1 & 1;
    param_1 = param_1 >> 1;
    if (uVar1 != 0) {
      *param_2 = *param_2 | 1 << (uVar2 & 0xff);
    }
    uVar2 = uVar2 + 1;
  } while (uVar2 != 0x20);
  return;
}



//==== RiCOSTask_endOtherTask @ 0002ed04 size=16

undefined4 RiCOSTask_endOtherTask(pthread_t param_1)

{
  pthread_cancel(param_1);
  return 1;
}



//==== User1handler @ 0002ed14 size=20

void User1handler(void)

{
  __xpg_sigpause(0xc);
  return;
}



//==== RiCOSTask_endMyTask @ 0002ed1c size=16

void RiCOSTask_endMyTask(void)

{
                    /* WARNING: Subroutine does not return */
  pthread_exit(&DAT_00035d30);
}



//==== FUN_0002ed30 @ 0002ed30 size=72

void FUN_0002ed30(char *param_1,char *param_2)

{
  uint *puVar1;
  char acStack_110 [260];
  
  puVar1 = (uint *)__errno_location();
  sprintf(acStack_110,"Call to %s inside routine %s failed, Error=0x%x\n",param_1,param_2,*puVar1);
  RiCNotifyToError(acStack_110);
  return;
}



//==== RiCOSTimer_waitThread @ 0002ed7c size=112

void RiCOSTimer_waitThread(undefined4 *param_1)

{
  timespec local_18;
  
  local_18.tv_sec = (uint)param_1[2] / 1000;
  local_18.tv_nsec = ((uint)param_1[2] % 1000) * 1000000;
  do {
    nanosleep(&local_18,(timespec *)0x0);
    (*(code *)*param_1)(param_1[4]);
  } while (DAT_00040500 == 0);
  return;
}



//==== bridge @ 0002edf0 size=76

undefined4 bridge(int param_1)

{
  long __pid;
  
  if (*(char *)(param_1 + 0xa8) == '\x01') {
    __pid = syscall(0xe0);
    sched_setaffinity(__pid,0x80,(cpu_set_t *)(param_1 + 0x28));
  }
  *(undefined1 *)(param_1 + 0xa8) = 1;
  pthread_setcanceltype(1,(int *)0x0);
  RiCOSTimer_waitThread(param_1);
  return 0;
}



//==== RiCOSOXFEndProlog @ 0002ee40 size=4

void RiCOSOXFEndProlog(void)

{
  return;
}



//==== delayCurrentThread @ 0002ee44 size=92

void delayCurrentThread(uint param_1)

{
  timespec local_10;
  
  if (param_1 == 0) {
    sched_yield();
    return;
  }
  local_10.tv_sec = param_1 / 1000;
  local_10.tv_nsec = (param_1 % 1000) * 1000000;
  nanosleep(&local_10,(timespec *)0x0);
  return;
}



//==== RiCOSEndApplication @ 0002eea0 size=160

void RiCOSEndApplication(int param_1)

{
  int iVar1;
  undefined1 auStack_74 [4];
  msqid_ds mStack_70;
  
  iVar1 = RiCTimerManager_getSystemTimer();
  DAT_00040500 = 1;
  delayCurrentThread(*(int *)(iVar1 + 0xf0) << 1);
  RiCTask_cleanupAllTasks();
  RiCTimerManager_getSystemTimer();
  RiCTimerManager_cleanup();
  iVar1 = RiCList_first(DAT_00040504,auStack_74);
  if (iVar1 != 0) {
    do {
      msgctl(iVar1,2,&mStack_70);
      msgctl(iVar1,0,&mStack_70);
      iVar1 = RiCList_next(DAT_00040504,auStack_74);
    } while (iVar1 != 0);
  }
  RiCList_removeAll(DAT_00040504);
                    /* WARNING: Subroutine does not return */
  exit(param_1);
}



//==== RiCOSMessageQueue_Mq_id @ 0002ef4c size=28

void RiCOSMessageQueue_Mq_id(int param_1)

{
  int iVar1;
  
  iVar1 = DAT_00040508 + 1;
  *(int *)(param_1 + 0x10) = DAT_00040508;
  DAT_00040508 = iVar1;
  return;
}



//==== RiCOSMessageQueue_init @ 0002ef6c size=324

undefined4 RiCOSMessageQueue_init(int *param_1,undefined4 param_2,int param_3)

{
  int iVar1;
  int __msqid;
  msqid_ds mStack_70;
  
  if (param_1 == (int *)0x0) {
    return 0;
  }
  param_1[3] = 1;
  iVar1 = DAT_00040508;
  param_1[2] = 0;
  *param_1 = -1;
  do {
    if (20000 < iVar1) {
      if (DAT_00040500 == 0) {
        FUN_0002ed30("msgget","RiCOSMessageQueue_init");
      }
      __msqid = *param_1;
      break;
    }
    RiCOSMessageQueue_Mq_id(param_1);
    __msqid = msgget(param_1[4],0x7b6);
    *param_1 = __msqid;
    iVar1 = DAT_00040508;
  } while (__msqid == -1);
  msgctl(__msqid,2,&mStack_70);
  if (DAT_00040504 == (undefined *)0x0) {
    DAT_00040504 = &DAT_0004050c;
    RiCList_Init();
  }
  RiCList_addTail(&DAT_0004050c,*param_1);
  if (param_3 < 0) {
    mStack_70.msg_qbytes = 400;
  }
  else {
    mStack_70.msg_qbytes = param_3 << 2;
  }
  msgctl(*param_1,1,&mStack_70);
  signal(2,Exit_Handler);
  return 1;
}



//==== RiCOSMessageQueue_cleanup @ 0002f0d4 size=72

void RiCOSMessageQueue_cleanup(int *param_1)

{
  msqid_ds mStack_68;
  
  if ((param_1 != (int *)0x0) && (*param_1 != 0)) {
    msgctl(*param_1,2,&mStack_68);
    msgctl(*param_1,0,&mStack_68);
    *param_1 = 0;
  }
  return;
}



//==== RiCOSMessageQueue_getOsHandle @ 0002f11c size=8

undefined4 RiCOSMessageQueue_getOsHandle(undefined4 *param_1)

{
  return *param_1;
}



//==== RiCOSMessageQueue_create @ 0002f124 size=44

void * RiCOSMessageQueue_create(undefined4 param_1,undefined4 param_2)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  RiCOSMessageQueue_init(pvVar1,param_1,param_2);
  return pvVar1;
}



//==== RiCOSMessageQueue_destroy @ 0002f150 size=28

void RiCOSMessageQueue_destroy(void *param_1)

{
  if (param_1 == (void *)0x0) {
    return;
  }
  RiCOSMessageQueue_cleanup();
  free(param_1);
  return;
}



//==== RiCOSMessageQueue_isEmpty @ 0002f16c size=72

int RiCOSMessageQueue_isEmpty(int *param_1)

{
  int iVar1;
  msqid_ds mStack_60;
  
  msgctl(*param_1,2,&mStack_60);
  if (param_1[3] != 1) {
    return 0;
  }
  iVar1 = 1 - mStack_60.msg_qnum;
  if (1 < mStack_60.msg_qnum) {
    iVar1 = 0;
  }
  return iVar1;
}



//==== RiCOSMessageQueue_get @ 0002f1b4 size=108

int RiCOSMessageQueue_get(int *param_1)

{
  int iVar1;
  ssize_t sVar2;
  undefined1 auStack_10 [4];
  int local_c;
  
  if (param_1[3] == 0) {
    iVar1 = param_1[2];
    param_1[3] = 1;
  }
  else {
    iVar1 = RiCOSMessageQueue_isEmpty();
    if (iVar1 == 0) {
      sVar2 = msgrcv(*param_1,auStack_10,4,0,0x1800);
      if (sVar2 != -1) {
        return local_c;
      }
    }
    iVar1 = 0;
  }
  return iVar1;
}



//==== RiCOSMessageQueue_put @ 0002f220 size=64

bool RiCOSMessageQueue_put(int *param_1,undefined4 param_2,int param_3)

{
  int iVar1;
  undefined4 local_10;
  undefined4 local_c;
  
  if (param_3 == 0) {
    iVar1 = 0;
  }
  else {
    iVar1 = 0x800;
  }
  local_10 = 0x2a;
  local_c = param_2;
  iVar1 = msgsnd(*param_1,&local_10,4,iVar1);
  return iVar1 != -1;
}



//==== RiCOSMessageQueue_pend @ 0002f260 size=136

undefined4 RiCOSMessageQueue_pend(int *param_1)

{
  int iVar1;
  ssize_t sVar2;
  int local_10;
  int local_c;
  
  if ((param_1 != (int *)0x0) && (iVar1 = RiCOSMessageQueue_isEmpty(), iVar1 != 0)) {
    sVar2 = msgrcv(*param_1,&local_10,4,0,0x1000);
    if (sVar2 != -1) {
      param_1[3] = 0;
      param_1[1] = local_10;
      param_1[2] = local_c;
      return 1;
    }
    param_1[1] = 0;
    param_1[2] = 0;
    param_1[3] = 1;
  }
  return 0;
}



//==== RiCOSMessageQueue_getMessageLst @ 0002f2e8 size=152

undefined4 RiCOSMessageQueue_getMessageLst(int *param_1,undefined4 param_2)

{
  undefined4 uVar1;
  msgqnum_t mVar2;
  msqid_ds mStack_70;
  
  if (param_1 == (int *)0x0) {
    uVar1 = 0;
  }
  else {
    RiCList_removeAll(param_2);
    msgctl(*param_1,2,&mStack_70);
    if (0 < (int)mStack_70.msg_qnum) {
      mVar2 = 0;
      do {
        mVar2 = mVar2 + 1;
        uVar1 = RiCOSMessageQueue_get(param_1);
        RiCList_addTail(param_2,uVar1);
      } while (mStack_70.msg_qnum != mVar2);
      do {
        mVar2 = mStack_70.msg_qnum - 1;
        uVar1 = RiCList_getAt(param_2,mVar2);
        RiCOSMessageQueue_put(param_1,uVar1,0);
        mStack_70.msg_qnum = mVar2;
      } while (mVar2 != 0);
    }
    uVar1 = 1;
  }
  return uVar1;
}



//==== RiCOSMessageQueue_isFull @ 0002f380 size=84

bool RiCOSMessageQueue_isFull(int *param_1)

{
  int iVar1;
  msqid_ds mStack_60;
  
  if ((param_1 == (int *)0x0) || (iVar1 = RiCOSMessageQueue_isEmpty(), iVar1 != 0)) {
    return false;
  }
  msgctl(*param_1,2,&mStack_60);
  return mStack_60.msg_qbytes <= mStack_60.__msg_cbytes;
}



//==== RiCOSEventFlag_init @ 0002f3d4 size=52

bool RiCOSEventFlag_init(sem_t *param_1)

{
  int iVar1;
  
  if (param_1 == (sem_t *)0x0) {
    return false;
  }
  iVar1 = sem_init(param_1,0,0);
  param_1[1].__size[0] = iVar1 != -1;
  return iVar1 != -1;
}



//==== RiCOSEventFlag_signal @ 0002f408 size=36

int RiCOSEventFlag_signal(sem_t *param_1)

{
  uint uVar1;
  int iVar2;
  
  if (param_1 == (sem_t *)0x0) {
    return 0;
  }
  uVar1 = sem_post(param_1);
  iVar2 = 1 - uVar1;
  if (1 < uVar1) {
    iVar2 = 0;
  }
  return iVar2;
}



//==== RiCOSEventFlag_reset @ 0002f42c size=36

int RiCOSEventFlag_reset(sem_t *param_1)

{
  uint uVar1;
  int iVar2;
  
  if (param_1 == (sem_t *)0x0) {
    return 0;
  }
  uVar1 = sem_trywait(param_1);
  iVar2 = 1 - uVar1;
  if (1 < uVar1) {
    iVar2 = 0;
  }
  return iVar2;
}



//==== RiCOSEventFlag_wait @ 0002f450 size=172

undefined4 RiCOSEventFlag_wait(sem_t *param_1,int param_2)

{
  int iVar1;
  int iVar2;
  timespec local_20;
  
  if (param_1 == (sem_t *)0x0) {
    return 0;
  }
  if (param_2 == -1) {
    sem_wait(param_1);
    return 1;
  }
  iVar1 = sem_trywait(param_1);
  if (iVar1 != 0) {
    local_20.tv_sec = 0;
    local_20.tv_nsec = 10000000;
    if (1 < param_2 / 10) {
      iVar1 = 1;
      do {
        nanosleep(&local_20,(timespec *)0x0);
        iVar2 = sem_trywait(param_1);
        iVar1 = iVar1 + 1;
        if (iVar2 == 0) {
          return 1;
        }
      } while (iVar1 != param_2 / 10);
    }
  }
  return 1;
}



//==== RiCOSEventFlag_cleanup @ 0002f4fc size=68

void RiCOSEventFlag_cleanup(sem_t *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  
  if (param_1 == (sem_t *)0x0) {
    return;
  }
  iVar1 = sem_destroy(param_1);
  if (iVar1 == 0) {
    return;
  }
  if (DAT_00040500 == 0) {
    FUN_0002ed30("sem_destroy","RiCOSEventFlag_cleanup",0x686c,param_4);
    return;
  }
  return;
}



//==== FUN_0002f54c @ 0002f54c size=120

void FUN_0002f54c(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  long __pid;
  int iVar1;
  
  iVar1 = param_1 + 0x10;
  if ((iVar1 != 0) && (*(char *)(param_1 + 0x20) != '\0')) {
    RiCOSEventFlag_wait(iVar1,0xffffffff,param_3,*(char *)(param_1 + 0x20),param_4);
    RiCOSEventFlag_cleanup(iVar1);
  }
  if (*(char *)(param_1 + 0xa8) == '\x01') {
    __pid = syscall(0xe0);
    sched_setaffinity(__pid,0x80,(cpu_set_t *)(param_1 + 0x28));
  }
  else {
    *(undefined1 *)(param_1 + 0xa8) = 1;
  }
  pthread_setcanceltype(1,(int *)0x0);
  (**(code **)(param_1 + 8))(*(undefined4 *)(param_1 + 0xc));
  return;
}



//==== RiCOSEventFlag_create @ 0002f5c4 size=32

void * RiCOSEventFlag_create(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  if (pvVar1 != (void *)0x0) {
    RiCOSEventFlag_init();
  }
  return pvVar1;
}



//==== RiCOSEventFlag_destroy @ 0002f5e4 size=28

void RiCOSEventFlag_destroy(void *param_1)

{
  if (param_1 == (void *)0x0) {
    return;
  }
  RiCOSEventFlag_cleanup();
  free(param_1);
  return;
}



//==== RiCOSEventFlag_getHandle @ 0002f600 size=4

void RiCOSEventFlag_getHandle(void)

{
  return;
}



//==== RiCOSEventFlag_getOsHandle @ 0002f604 size=4

void RiCOSEventFlag_getOsHandle(void)

{
  return;
}



//==== RiCOSMutex_init @ 0002f608 size=108

int RiCOSMutex_init(undefined4 *param_1)

{
  uint uVar1;
  int iVar2;
  
  if (param_1 == (undefined4 *)0x0) {
    return 0;
  }
  *param_1 = 0;
  param_1[1] = 0;
  uVar1 = pthread_mutex_init((pthread_mutex_t *)(param_1 + 2),(pthread_mutexattr_t *)0x0);
  if ((uVar1 != 0) && (DAT_00040500 == 0)) {
    FUN_0002ed30("pthread_mutex_init","RiCOSMutex_init");
  }
  iVar2 = 1 - uVar1;
  if (1 < uVar1) {
    iVar2 = 0;
  }
  return iVar2;
}



//==== RiCOSMutex_cleanup @ 0002f680 size=84

void RiCOSMutex_cleanup(int param_1)

{
  int iVar1;
  
  if (param_1 == 0) {
    return;
  }
  iVar1 = pthread_mutex_destroy((pthread_mutex_t *)(param_1 + 8));
  if ((iVar1 != 0) && (DAT_00040500 == 0)) {
    FUN_0002ed30("pthread_mutex_destroy","RiCOSMutex_cleanup");
  }
  *(undefined4 *)(param_1 + 4) = 0;
  return;
}



//==== RiCOSMutex_create @ 0002f6e0 size=28

void * RiCOSMutex_create(void)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x20);
  RiCOSMutex_init();
  return pvVar1;
}



//==== RiCOSMutex_destroy @ 0002f6fc size=28

void RiCOSMutex_destroy(void *param_1)

{
  if (param_1 == (void *)0x0) {
    return;
  }
  RiCOSMutex_cleanup();
  free(param_1);
  return;
}



//==== RiCOSMutex_getHandle @ 0002f718 size=8

int RiCOSMutex_getHandle(int param_1)

{
  return param_1 + 8;
}



//==== RiCOSMutex_getOsHandle @ 0002f720 size=8

int RiCOSMutex_getOsHandle(int param_1)

{
  return param_1 + 8;
}



//==== RiCOSTimer_setAffinity @ 0002f728 size=56

void RiCOSTimer_setAffinity(int param_1,undefined4 param_2)

{
  undefined1 auStack_90 [132];
  
  FUN_0002ecb8(param_2,auStack_90);
  memcpy((void *)(param_1 + 0x28),auStack_90,0x80);
  *(undefined1 *)(param_1 + 0xa8) = 1;
  return;
}



//==== RiCOSTimer_init @ 0002f760 size=252

undefined4 RiCOSTimer_init(undefined4 *param_1,undefined4 param_2,undefined4 param_3,int param_4)

{
  int iVar1;
  pthread_attr_t pStack_3c;
  
  if (param_1 != (undefined4 *)0x0) {
    *param_1 = param_3;
    param_1[4] = param_4;
    param_1[2] = param_2;
    param_1[3] = 0;
    if (*(char *)(param_4 + 0xf8) == '\0') {
      param_1[2] = 5;
      pthread_attr_init(&pStack_3c);
      pthread_attr_setstacksize(&pStack_3c,0xc000);
      pthread_attr_setdetachstate(&pStack_3c,1);
    }
    else {
      pthread_attr_init(&pStack_3c);
      pthread_attr_setstacksize(&pStack_3c,0xc000);
      pthread_attr_setdetachstate(&pStack_3c,1);
    }
    pthread_attr_setinheritsched(&pStack_3c,0);
    iVar1 = pthread_create(param_1 + 1,&pStack_3c,bridge,param_1);
    if (iVar1 == 0) {
      return 1;
    }
    if (DAT_00040500 == 0) {
      FUN_0002ed30("pthread_create","RiCOSTimer_init");
    }
  }
  return 0;
}



//==== RiCOSTimer_cleanup @ 0002f870 size=64

void RiCOSTimer_cleanup(int param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  
  iVar1 = pthread_cancel(*(pthread_t *)(param_1 + 4));
  if (iVar1 == 0) {
    return;
  }
  if (DAT_00040500 == 0) {
    FUN_0002ed30("pthread_kill","RiCOSTimer_cleanup",26000,param_4);
    return;
  }
  return;
}



//==== RiCOSTimer_create @ 0002f8bc size=52

void * RiCOSTimer_create(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4
                        )

{
  void *pvVar1;
  
  pvVar1 = malloc(0xac);
  RiCOSTimer_init(pvVar1,param_1,param_2,param_3,param_4);
  return pvVar1;
}



//==== RiCOSTimer_destroy @ 0002f8f0 size=28

void RiCOSTimer_destroy(void *param_1)

{
  if (param_1 == (void *)0x0) {
    return;
  }
  RiCOSTimer_cleanup();
  free(param_1);
  return;
}



//==== RiCOSTimer_getOsHandle @ 0002f90c size=8

undefined4 RiCOSTimer_getOsHandle(int param_1)

{
  return *(undefined4 *)(param_1 + 4);
}



//==== RiCOSTask_setEndOSTaskInCleanup @ 0002f914 size=16

bool RiCOSTask_setEndOSTaskInCleanup(int param_1,undefined1 param_2)

{
  if (param_1 != 0) {
    *(undefined1 *)(param_1 + 0x24) = param_2;
  }
  return param_1 != 0;
}



//==== RiCOSTask_getOSHandle @ 0002f924 size=12

undefined4 RiCOSTask_getOSHandle(undefined4 *param_1)

{
  undefined4 uVar1;
  
  uVar1 = 0;
  if (param_1 != (undefined4 *)0x0) {
    uVar1 = *param_1;
  }
  return uVar1;
}



//==== RiCOSMutex_lock @ 0002f934 size=80

undefined4 RiCOSMutex_lock(int *param_1)

{
  pthread_t pVar1;
  
  if (param_1 == (int *)0x0) {
    return 0;
  }
  pVar1 = RiCOSTask_getCurrentTaskHandle();
  if (param_1[1] == pVar1) {
    *param_1 = *param_1 + 1;
    return 1;
  }
  pthread_mutex_lock((pthread_mutex_t *)(param_1 + 2));
  param_1[1] = pVar1;
  return 1;
}



//==== RiCOSMutex_free @ 0002f984 size=92

undefined4 RiCOSMutex_free(int *param_1)

{
  pthread_t pVar1;
  
  if (param_1 == (int *)0x0) {
    return 0;
  }
  pVar1 = RiCOSTask_getCurrentTaskHandle();
  if (param_1[1] != pVar1) {
    return 1;
  }
  if (*param_1 == 0) {
    param_1[1] = 0;
    pthread_mutex_unlock((pthread_mutex_t *)(param_1 + 2));
    return 1;
  }
  *param_1 = *param_1 + -1;
  return 1;
}



//==== RiCOSTask_init @ 0002f9e0 size=260

undefined4
RiCOSTask_init(pthread_t *param_1,pthread_t param_2,pthread_t param_3,undefined4 param_4,
              size_t param_5)

{
  int iVar1;
  undefined4 uVar2;
  pthread_attr_t pStack_44;
  
  if (param_1 == (pthread_t *)0x0) {
    uVar2 = 0;
  }
  else {
    param_1[1] = 0;
    *(undefined1 *)(param_1 + 9) = 1;
    RiCOSEventFlag_init(param_1 + 4);
    RiCOSEventFlag_reset(param_1 + 4);
    param_1[2] = param_2;
    *(undefined1 *)(param_1 + 0x2a) = 0;
    param_1[3] = param_3;
    signal(10,User1handler);
    signal(0xc,User2handler);
    pthread_attr_init(&pStack_44);
    pthread_attr_setstacksize(&pStack_44,param_5);
    pthread_attr_setdetachstate(&pStack_44,1);
    pthread_attr_setinheritsched(&pStack_44,0);
    iVar1 = pthread_create(param_1,&pStack_44,FUN_0002f54c,param_1);
    if ((iVar1 != 0) && (DAT_00040500 == 0)) {
      FUN_0002ed30("pthread_create","RiCOSTask_init");
      return 1;
    }
    uVar2 = 1;
  }
  return uVar2;
}



//==== RiCOSTask_wrap @ 0002fb00 size=52

undefined4 RiCOSTask_wrap(undefined4 *param_1,undefined4 param_2)

{
  *(undefined1 *)(param_1 + 9) = 1;
  RiCOSEventFlag_cleanup(param_1 + 4);
  *param_1 = param_2;
  param_1[1] = 1;
  *(undefined1 *)(param_1 + 0x2a) = 0;
  return 1;
}



//==== RiCOSTask_create @ 0002fb34 size=68

void * RiCOSTask_create(undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  void *pvVar1;
  
  pvVar1 = malloc(0xac);
  RiCOSTask_init(pvVar1,param_1,param_2,param_3,param_4);
  return pvVar1;
}



//==== RiCOSTask_setPriority @ 0002fb78 size=132

int RiCOSTask_setPriority(pthread_t *param_1,sched_param param_2)

{
  uint uVar1;
  int iVar2;
  int local_18;
  sched_param local_14;
  
  if (param_1 == (pthread_t *)0x0) {
    iVar2 = 0;
  }
  else {
    pthread_getschedparam(*param_1,&local_18,&local_14);
    local_14.__sched_priority = param_2.__sched_priority;
    uVar1 = pthread_setschedparam(*param_1,local_18,&local_14);
    if ((uVar1 != 0) && (DAT_00040500 == 0)) {
      FUN_0002ed30("pthread_setschedparam","RiCOSTask_setPriority");
    }
    iVar2 = 1 - uVar1;
    if (1 < uVar1) {
      iVar2 = 0;
    }
  }
  return iVar2;
}



//==== RiCOSTask_exeOnMyTask @ 0002fc08 size=52

bool RiCOSTask_exeOnMyTask(int param_1)

{
  pthread_t pVar1;
  pthread_t pVar2;
  
  if (param_1 == 0) {
    return false;
  }
  pVar1 = RiCOSTask_getCurrentTaskHandle();
  pVar2 = RiCOSTask_getOSHandle(param_1);
  return pVar1 == pVar2;
}



//==== RiCOSTask_getTaskEndClbk @ 0002fc3c size=96

undefined4 RiCOSTask_getTaskEndClbk(int param_1,undefined4 *param_2,int *param_3,int param_4)

{
  if (param_1 == 0) {
    return 0;
  }
  if (param_4 == 0) {
    *param_2 = RiCOSTask_endOtherTask;
    *param_3 = param_1;
    return 1;
  }
  *param_2 = RiCOSTask_endMyTask;
  *param_3 = param_1;
  return 1;
}



//==== RiCOSTask_cleanup @ 0002fca8 size=120

void RiCOSTask_cleanup(int param_1)

{
  undefined4 uVar1;
  code *pcVar2;
  code *local_18;
  code *local_14 [2];
  
  if ((param_1 != 0) && (pcVar2 = *(code **)(param_1 + 4), pcVar2 == (code *)0x0)) {
    RiCOSEventFlag_cleanup(param_1 + 0x10);
    if (*(char *)(param_1 + 0x24) != '\0') {
      local_18 = pcVar2;
      local_14[0] = pcVar2;
      uVar1 = RiCOSTask_exeOnMyTask(param_1);
      RiCOSTask_getTaskEndClbk(param_1,&local_18,local_14,uVar1);
      if (local_18 != (code *)0x0) {
        (*local_18)(*(undefined4 *)local_14[0]);
      }
    }
  }
  return;
}



//==== RiCOSTask_destroy @ 0002fd20 size=28

void RiCOSTask_destroy(void *param_1)

{
  if (param_1 == (void *)0x0) {
    return;
  }
  RiCOSTask_cleanup();
  free(param_1);
  return;
}



//==== RiCOSTask_suspend @ 0002fd3c size=32

undefined4 RiCOSTask_suspend(pthread_t *param_1)

{
  if (param_1 == (pthread_t *)0x0) {
    return 0;
  }
  pthread_kill(*param_1,10);
  return 1;
}



//==== RiCOSTask_resume @ 0002fd5c size=32

undefined4 RiCOSTask_resume(pthread_t *param_1)

{
  if (param_1 == (pthread_t *)0x0) {
    return 0;
  }
  pthread_kill(*param_1,0xc);
  return 1;
}



//==== RiCOSTask_start @ 0002fd7c size=60

undefined4 RiCOSTask_start(int param_1)

{
  if (param_1 == 0) {
    return 0;
  }
  if (*(char *)(param_1 + 0x20) == '\0') {
    RiCOSTask_resume();
    return 1;
  }
  RiCOSEventFlag_signal(param_1 + 0x10);
  return 1;
}



//==== RiCOSTask_setAffinity @ 0002fdb8 size=140

void RiCOSTask_setAffinity(int param_1,undefined4 param_2)

{
  long __pid;
  int iVar1;
  cpu_set_t cStack_90;
  
  FUN_0002ecb8(param_2,&cStack_90);
  if (*(char *)(param_1 + 0xa8) == '\0') {
    memcpy((void *)(param_1 + 0x28),&cStack_90,0x80);
    *(undefined1 *)(param_1 + 0xa8) = 1;
  }
  else {
    __pid = syscall(0xe0);
    iVar1 = sched_setaffinity(__pid,0x80,&cStack_90);
    if ((iVar1 == -1) && (DAT_00040500 == 0)) {
      FUN_0002ed30("sched_setaffinity","RiCOSTask_setAffinity");
    }
  }
  return;
}



//==== RiCOSTask_getAffinity @ 0002fe50 size=160

uint RiCOSTask_getAffinity(void)

{
  uint uVar1;
  long __pid;
  int iVar2;
  uint uVar3;
  uint uVar4;
  uint uVar5;
  cpu_set_t local_90;
  
  __pid = syscall(0xe0);
  memset(&local_90,0,0x80);
  iVar2 = sched_getaffinity(__pid,4,&local_90);
  if (iVar2 == -1) {
    if (DAT_00040500 == 0) {
      FUN_0002ed30("sched_getaffinity","RiCOSTask_getCoreID");
      uVar3 = 0;
    }
    else {
      uVar3 = 0;
    }
  }
  else {
    uVar5 = 0;
    uVar3 = 0;
    uVar4 = 1;
    do {
      uVar1 = uVar5 & 0xff;
      uVar5 = uVar5 + 1;
      if ((local_90.__bits[0] >> uVar1 & 1) != 0) {
        uVar3 = uVar3 | uVar4;
      }
      uVar4 = uVar4 << 1;
    } while (uVar5 != 0x20);
  }
  return uVar3;
}



//==== RiCOSTask_setPwrState @ 0002fefc size=4

void RiCOSTask_setPwrState(void)

{
  return;
}



//==== RiCOSTask_getPwrState @ 0002ff00 size=8

undefined4 RiCOSTask_getPwrState(void)

{
  return 0;
}



//==== RiCOSSemaphore_init @ 0002ff08 size=92

char RiCOSSemaphore_init(sem_t *param_1,int param_2,uint param_3)

{
  int iVar1;
  
  if (param_1 == (sem_t *)0x0) {
    return '\0';
  }
  iVar1 = sem_init(param_1,param_2,param_3);
  param_1[1].__size[0] = iVar1 == 0;
  if (iVar1 == 0) {
    return '\x01';
  }
  if (DAT_00040500 == 0) {
    FUN_0002ed30("sem_init","RiCOSSemaphore_init");
    return param_1[1].__size[0];
  }
  return '\0';
}



//==== RiCOSSemaphore_cleanup @ 0002ff70 size=68

void RiCOSSemaphore_cleanup(sem_t *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  
  if (param_1 == (sem_t *)0x0) {
    return;
  }
  iVar1 = sem_destroy(param_1);
  if (iVar1 == 0) {
    return;
  }
  if (DAT_00040500 == 0) {
    FUN_0002ed30("sem_destroy","RiCOSSemaphore_cleanup",0x5df8,param_4);
    return;
  }
  return;
}



//==== RiCOSSemaphore_getOsHandle @ 0002ffc0 size=4

void RiCOSSemaphore_getOsHandle(void)

{
  return;
}



//==== RiCOSSemaphore_create @ 0002ffc4 size=68

void * RiCOSSemaphore_create
                 (undefined4 param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  void *pvVar1;
  
  pvVar1 = malloc(0x14);
  RiCOSSemaphore_init(pvVar1,param_1,param_2,param_3,param_4);
  return pvVar1;
}



//==== RiCOSSemaphore_destroy @ 00030008 size=28

void RiCOSSemaphore_destroy(void *param_1)

{
  if (param_1 == (void *)0x0) {
    return;
  }
  RiCOSSemaphore_cleanup();
  free(param_1);
  return;
}



//==== RiCOSSemaphore_signal @ 00030024 size=44

undefined4 RiCOSSemaphore_signal(sem_t *param_1)

{
  if ((param_1 == (sem_t *)0x0) || (param_1[1].__size[0] == '\0')) {
    return 0;
  }
  sem_post(param_1);
  return 1;
}



//==== RiCOSSemaphore_wait @ 00030050 size=64

int RiCOSSemaphore_wait(sem_t *param_1,int param_2)

{
  uint uVar1;
  int iVar2;
  
  if ((param_1 == (sem_t *)0x0) || (param_1[1].__size[0] == '\0')) {
    return 0;
  }
  if (param_2 == 0) {
    uVar1 = sem_trywait(param_1);
  }
  else {
    uVar1 = sem_wait(param_1);
  }
  iVar2 = 1 - uVar1;
  if (1 < uVar1) {
    iVar2 = 0;
  }
  return iVar2;
}



//==== RiCCollection_Init @ 00030090 size=96

int RiCCollection_Init(undefined4 *param_1,int param_2)

{
  int iVar1;
  void *pvVar2;
  uint uVar3;
  
  if (param_1 == (undefined4 *)0x0) {
    return 0;
  }
  param_1[1] = param_2;
  param_1[2] = 0;
  *(undefined1 *)(param_1 + 3) = 0;
  *param_1 = 0;
  uVar3 = 0;
  if (param_2 != 0) {
    pvVar2 = RiCGetMemory(param_2 << 2);
    *param_1 = pvVar2;
    if (pvVar2 != (void *)0x0) {
      return 1;
    }
    uVar3 = param_1[1];
  }
  iVar1 = 1 - uVar3;
  if (1 < uVar3) {
    iVar1 = 0;
  }
  return iVar1;
}



//==== RiCCollection_Cleanup @ 000300f0 size=56

void RiCCollection_Cleanup(int *param_1)

{
  if (param_1 == (int *)0x0) {
    return;
  }
  param_1[1] = 0;
  param_1[2] = 0;
  *(undefined1 *)(param_1 + 3) = 0;
  if (*param_1 != 0) {
    RiCReturnMemory();
  }
  *param_1 = 0;
  return;
}



//==== RiCCollection_Destroy @ 00030128 size=28

void RiCCollection_Destroy(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCCollection_Cleanup();
  RiCReturnMemory(param_1);
  return;
}



//==== RiCCollection_Create @ 00030144 size=64

void * RiCCollection_Create(undefined4 param_1)

{
  void *pvVar1;
  int iVar2;
  
  pvVar1 = RiCGetMemory(0x10);
  if ((pvVar1 != (void *)0x0) && (iVar2 = RiCCollection_Init(pvVar1,param_1), iVar2 == 0)) {
    RiCCollection_Destroy(pvVar1);
    pvVar1 = (void *)0x0;
  }
  return pvVar1;
}



//==== RiCCollection_add @ 00030184 size=116

uint RiCCollection_add(int *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  uint uVar2;
  uint uVar3;
  
  if (param_1 != (int *)0x0) {
    uVar2 = param_1[1];
    uVar3 = param_1[2];
    if (uVar3 < uVar2) {
      iVar1 = *param_1;
LAB_000301b8:
      param_1[2] = uVar3 + 1;
      *(undefined4 *)(iVar1 + uVar3 * 4) = param_2;
      return uVar3;
    }
    if ((char)param_1[3] == '\0') {
      param_1[1] = uVar2 + 0x14;
      iVar1 = ricRealloc(*param_1,uVar2,(uVar2 + 0x14) * 4,0,param_4);
      *param_1 = iVar1;
      if (iVar1 != 0) {
        uVar3 = param_1[2];
        goto LAB_000301b8;
      }
    }
  }
  return 0xffffffff;
}



//==== RiCCollection_remove @ 000301f8 size=80

void RiCCollection_remove(int *param_1,int param_2)

{
  uint uVar1;
  uint uVar2;
  int iVar3;
  
  if ((param_1 != (int *)0x0) && (uVar1 = param_1[2], uVar1 != 0)) {
    uVar2 = 0;
    do {
      iVar3 = *param_1;
      if (*(int *)(iVar3 + uVar2 * 4) == param_2) {
        uVar1 = uVar1 - 1;
        param_1[2] = uVar1;
        *(undefined4 *)(iVar3 + uVar2 * 4) = *(undefined4 *)(iVar3 + uVar1 * 4);
      }
      else {
        uVar1 = param_1[2];
      }
      uVar2 = uVar2 + 1;
    } while (uVar2 < uVar1);
  }
  return;
}



//==== RiCCollection_removeAt @ 00030248 size=40

void RiCCollection_removeAt(int *param_1,uint param_2)

{
  int iVar1;
  
  if (param_1 == (int *)0x0) {
    return;
  }
  if (param_2 < (uint)param_1[2]) {
    iVar1 = param_1[2] - 1;
    param_1[2] = iVar1;
    *(undefined4 *)(*param_1 + param_2 * 4) = *(undefined4 *)(*param_1 + iVar1 * 4);
  }
  return;
}



//==== RiCCollection_removeAll @ 00030270 size=16

void RiCCollection_removeAll(int param_1)

{
  if (param_1 != 0) {
    *(undefined4 *)(param_1 + 8) = 0;
  }
  return;
}



//==== RiCCollection_find @ 00030280 size=80

int RiCCollection_find(int *param_1,int param_2)

{
  bool bVar1;
  int iVar2;
  int *piVar3;
  uint uVar4;
  
  if ((param_1 != (int *)0x0) && (param_1[2] != 0)) {
    iVar2 = 0;
    piVar3 = (int *)(*param_1 + -4);
    uVar4 = 1;
    do {
      piVar3 = piVar3 + 1;
      if (*piVar3 == param_2) {
        return iVar2;
      }
      iVar2 = iVar2 + 1;
      bVar1 = uVar4 < (uint)param_1[2];
      uVar4 = uVar4 + 1;
    } while (bVar1);
  }
  return -1;
}



//==== RiCCollection_getAt @ 000302d0 size=32

undefined4 RiCCollection_getAt(int *param_1,uint param_2)

{
  undefined4 uVar1;
  
  if (param_1 == (int *)0x0) {
    return 0;
  }
  if (param_2 < (uint)param_1[2]) {
    uVar1 = *(undefined4 *)(*param_1 + param_2 * 4);
  }
  else {
    uVar1 = 0;
  }
  return uVar1;
}



//==== RiCCollection_setAt @ 000302f0 size=68

uint RiCCollection_setAt(int *param_1,undefined4 param_2,uint param_3)

{
  uint uVar1;
  
  if (param_1 == (int *)0x0) {
    return 0;
  }
  if (param_3 < (uint)param_1[2]) {
    *(undefined4 *)(*param_1 + param_3 * 4) = param_2;
    return param_3;
  }
  uVar1 = RiCCollection_add();
  return uVar1;
}



//==== RiCCollection_getCount @ 00030334 size=12

undefined4 RiCCollection_getCount(int param_1)

{
  undefined4 uVar1;
  
  uVar1 = 0;
  if (param_1 != 0) {
    uVar1 = *(undefined4 *)(param_1 + 8);
  }
  return uVar1;
}



//==== RiCCollection_setFixedSize @ 00030340 size=12

void RiCCollection_setFixedSize(int param_1,undefined1 param_2)

{
  if (param_1 != 0) {
    *(undefined1 *)(param_1 + 0xc) = param_2;
  }
  return;
}



//==== RiCCollection_first @ 0003034c size=60

undefined4 RiCCollection_first(int *param_1,undefined4 *param_2)

{
  if (((param_1 == (int *)0x0 || param_2 == (undefined4 *)0x0) || (*param_2 = 0, param_1[2] == 0))
     || ((undefined4 *)*param_1 == (undefined4 *)0x0)) {
    return 0;
  }
  return *(undefined4 *)*param_1;
}



//==== RiCCollection_next @ 00030388 size=64

undefined4 RiCCollection_next(int *param_1,uint *param_2)

{
  uint uVar1;
  int iVar2;
  uint uVar3;
  
  if ((param_1 != (int *)0x0 && param_2 != (uint *)0x0) && (iVar2 = *param_1, iVar2 != 0)) {
    uVar1 = param_1[2];
    uVar3 = *param_2 + 1;
    *param_2 = uVar3;
    if (uVar3 < uVar1) {
      return *(undefined4 *)(iVar2 + uVar3 * 4);
    }
  }
  return 0;
}



//==== RiCCollection_get @ 000303c8 size=44

undefined4 RiCCollection_get(int *param_1,uint param_2)

{
  undefined4 uVar1;
  
  if (param_1 == (int *)0x0) {
    return 0;
  }
  if ((uint)param_1[2] <= param_2) {
    return 0;
  }
  uVar1 = 0;
  if (*param_1 != 0) {
    uVar1 = *(undefined4 *)(*param_1 + param_2 * 4);
  }
  return uVar1;
}



//==== RiCCollection_isDone @ 000303f4 size=48

bool RiCCollection_isDone(int *param_1,uint param_2)

{
  if ((param_1 == (int *)0x0) || (*param_1 == 0)) {
    return true;
  }
  return (uint)param_1[2] <= param_2;
}



//==== FUN_00030434 @ 00030434 size=192

void FUN_00030434(int *param_1,undefined4 param_2,uint param_3)

{
  int iVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  uint uVar5;
  
  while( true ) {
    uVar5 = param_3 * 2;
    if ((uint)param_1[3] < uVar5) {
      *(undefined4 *)(*param_1 + param_3 * 4) = param_2;
      return;
    }
    uVar4 = uVar5 + 1;
    iVar3 = param_3 << 3;
    if (uVar5 == param_1[3]) break;
    iVar1 = (*(code *)param_1[1])
                      (*(undefined4 *)(*param_1 + param_3 * 8),*(undefined4 *)(*param_1 + uVar4 * 4)
                      );
    if (iVar1 != 0) {
      uVar5 = uVar4;
      iVar3 = uVar4 * 4;
    }
    iVar2 = (*(code *)param_1[1])(param_2,*(undefined4 *)(*param_1 + iVar3));
    iVar1 = *param_1;
    if (iVar2 == 0) goto LAB_000304b8;
    *(undefined4 *)(iVar1 + param_3 * 4) = *(undefined4 *)(iVar1 + iVar3);
    param_3 = uVar5;
  }
  iVar3 = (*(code *)param_1[1])(param_2,*(undefined4 *)(*param_1 + param_3 * 8));
  iVar1 = *param_1;
  if (iVar3 != 0) {
    *(undefined4 *)(iVar1 + param_3 * 4) = *(undefined4 *)(iVar1 + param_3 * 8);
    *(undefined4 *)(*param_1 + param_3 * 8) = param_2;
    return;
  }
LAB_000304b8:
  *(undefined4 *)(iVar1 + param_3 * 4) = param_2;
  return;
}



//==== FUN_000304f4 @ 000304f4 size=88

void FUN_000304f4(int *param_1,undefined4 *param_2,undefined4 param_3,uint param_4)

{
  uint uVar1;
  int iVar2;
  int iVar3;
  
  while (uVar1 = param_4 >> 1, uVar1 != 0) {
    iVar2 = (*(code *)*param_2)(*(undefined4 *)(*param_1 + uVar1 * 4),param_3);
    iVar3 = *param_1;
    if (iVar2 == 0) goto LAB_00030514;
    *(undefined4 *)(iVar3 + param_4 * 4) = *(undefined4 *)(iVar3 + uVar1 * 4);
    param_4 = uVar1;
  }
  iVar3 = *param_1;
LAB_00030514:
  *(undefined4 *)(iVar3 + param_4 * 4) = param_3;
  return;
}



//==== RiCHeap_Init @ 0003054c size=124

bool RiCHeap_Init(undefined4 *param_1,int param_2,int param_3)

{
  undefined4 *puVar1;
  
  if (param_1 == (undefined4 *)0x0) {
    return false;
  }
  param_2 = param_2 + 1;
  param_1[1] = param_3;
  param_1[2] = param_2;
  param_1[3] = 0;
  if (param_3 == 0) {
    param_1[1] = &LAB_00030424;
  }
  if (param_2 == 0) {
    return true;
  }
  puVar1 = RiCGetMemory(param_2 * 4);
  *param_1 = puVar1;
  if (puVar1 == (undefined4 *)0x0) {
    param_1[2] = 0;
  }
  else {
    *puVar1 = 0;
  }
  return puVar1 != (undefined4 *)0x0;
}



//==== RiCHeap_Cleanup @ 000305cc size=52

void RiCHeap_Cleanup(int *param_1)

{
  if (param_1 == (int *)0x0) {
    return;
  }
  param_1[3] = 0;
  param_1[2] = 0;
  param_1[1] = 0;
  if (*param_1 == 0) {
    return;
  }
  RiCReturnMemory();
  *param_1 = 0;
  return;
}



//==== RiCHeap_Create @ 00030600 size=48

void * RiCHeap_Create(undefined4 param_1,undefined4 param_2)

{
  void *pvVar1;
  
  pvVar1 = RiCGetMemory(0x10);
  if (pvVar1 != (void *)0x0) {
    RiCHeap_Init(pvVar1,param_1,param_2);
  }
  return pvVar1;
}



//==== RiCHeap_Destroy @ 00030630 size=28

void RiCHeap_Destroy(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCHeap_Cleanup();
  RiCReturnMemory(param_1);
  return;
}



//==== RiCHeap_add @ 0003064c size=112

undefined4 RiCHeap_add(int *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  uint uVar2;
  uint uVar3;
  
  if (param_1 == (int *)0x0) {
    return 0;
  }
  uVar2 = param_1[2];
  uVar3 = param_1[3] + 1;
  if (uVar2 <= uVar3) {
    param_1[2] = uVar2 + 0x14;
    iVar1 = ricRealloc(*param_1,uVar2,(uVar2 + 0x14) * 4,uVar3,param_4);
    *param_1 = iVar1;
    if (iVar1 == 0) {
      return 0;
    }
    uVar3 = param_1[3] + 1;
  }
  param_1[3] = uVar3;
  FUN_000304f4(param_1,param_1 + 1,param_2);
  return 1;
}



//==== RiCHeap_find @ 000306bc size=112

uint RiCHeap_find(int *param_1,int param_2)

{
  uint uVar1;
  uint uVar2;
  uint uVar3;
  
  if ((param_1 == (int *)0x0) || (uVar3 = param_1[3], uVar3 == 0)) {
    return 0xffffffff;
  }
  param_1 = (int *)*param_1;
  uVar1 = 1;
  do {
    param_1 = param_1 + 1;
    uVar2 = uVar1 + 1;
    if (*param_1 == param_2) {
      if (uVar3 < uVar2) {
        return uVar1;
      }
      if (uVar1 != 0xffffffff) {
        return uVar1;
      }
    }
    else if (uVar3 < uVar2) {
      return 0xffffffff;
    }
    uVar1 = uVar2;
  } while( true );
}



//==== RiCHeap_remove @ 00030734 size=168

undefined4 RiCHeap_remove(int *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  uint uVar1;
  undefined4 uVar2;
  int iVar3;
  undefined4 uVar4;
  undefined4 uVar5;
  int iVar6;
  
  if ((param_1 == (int *)0x0) || (uVar1 = RiCHeap_find(), uVar1 == 0xffffffff)) {
    return 0;
  }
  iVar6 = *param_1;
  iVar3 = param_1[3];
  uVar5 = *(undefined4 *)(iVar6 + uVar1 * 4);
  uVar4 = *(undefined4 *)(iVar6 + iVar3 * 4);
  uVar2 = *(undefined4 *)(iVar6 + (uVar1 >> 1) * 4);
  param_1[3] = iVar3 + -1;
  iVar3 = (*(code *)param_1[1])(uVar4,uVar2,iVar3,uVar1 >> 1,param_4);
  if ((iVar3 == 0) && (uVar1 != 1)) {
    FUN_000304f4(param_1,param_1 + 1,uVar4,uVar1);
    return uVar5;
  }
  FUN_00030434(param_1,uVar4,uVar1);
  return uVar5;
}



//==== RiCHeap_top @ 000307e4 size=32

undefined4 RiCHeap_top(int *param_1)

{
  undefined4 uVar1;
  
  if (param_1 == (int *)0x0) {
    return 0;
  }
  if (param_1[3] == 0) {
    uVar1 = 0;
  }
  else {
    uVar1 = *(undefined4 *)(*param_1 + 4);
  }
  return uVar1;
}



//==== RiCHeap_trim @ 00030804 size=100

undefined4 RiCHeap_trim(int *param_1)

{
  undefined4 uVar1;
  int iVar2;
  int iVar3;
  
  if (param_1 == (int *)0x0) {
    uVar1 = 0;
  }
  else if (param_1[3] == 0) {
    uVar1 = 0;
  }
  else {
    uVar1 = RiCHeap_top();
    iVar3 = param_1[3];
    iVar2 = iVar3 + -1;
    param_1[3] = iVar2;
    if (iVar2 != 0) {
      FUN_00030434(param_1,*(undefined4 *)(*param_1 + iVar3 * 4),1);
      return uVar1;
    }
  }
  return uVar1;
}



//==== RiCHeap_isEmpty @ 00030868 size=32

int RiCHeap_isEmpty(int param_1)

{
  int iVar1;
  
  if (param_1 == 0) {
    return 1;
  }
  iVar1 = 1 - *(uint *)(param_1 + 0xc);
  if (1 < *(uint *)(param_1 + 0xc)) {
    iVar1 = 0;
  }
  return iVar1;
}



//==== RiCList_Init @ 00030888 size=32

bool RiCList_Init(undefined4 *param_1)

{
  if (param_1 != (undefined4 *)0x0) {
    *param_1 = 0;
    param_1[1] = 0;
    param_1[2] = 0;
  }
  return param_1 != (undefined4 *)0x0;
}



//==== RiCList_Create @ 000308a8 size=32

void * RiCList_Create(void)

{
  void *pvVar1;
  
  pvVar1 = RiCGetMemory(0xc);
  if (pvVar1 != (void *)0x0) {
    RiCList_Init();
  }
  return pvVar1;
}



//==== RiCList_addHead @ 000308c8 size=96

undefined4 RiCList_addHead(int *param_1,int param_2)

{
  int *piVar1;
  int iVar2;
  int iVar3;
  
  if ((param_1 == (int *)0x0) || (piVar1 = RiCGetMemory(8), piVar1 == (int *)0x0)) {
    return 0;
  }
  iVar3 = *param_1;
  iVar2 = param_1[2];
  *piVar1 = 0;
  piVar1[1] = param_2;
  if (iVar3 == 0) {
    *param_1 = (int)piVar1;
    param_1[1] = (int)piVar1;
  }
  else {
    *piVar1 = iVar3;
    *param_1 = (int)piVar1;
  }
  param_1[2] = iVar2 + 1;
  return 1;
}



//==== RiCList_addTail @ 00030928 size=92

undefined4 RiCList_addTail(undefined4 *param_1,undefined4 param_2)

{
  undefined4 *puVar1;
  int iVar2;
  undefined4 *puVar3;
  
  if ((param_1 == (undefined4 *)0x0) || (puVar1 = RiCGetMemory(8), puVar1 == (undefined4 *)0x0)) {
    return 0;
  }
  puVar3 = (undefined4 *)param_1[1];
  iVar2 = param_1[2];
  puVar1[1] = param_2;
  *puVar1 = 0;
  if (puVar3 == (undefined4 *)0x0) {
    *param_1 = puVar1;
  }
  else {
    *puVar3 = puVar1;
  }
  param_1[1] = puVar1;
  param_1[2] = iVar2 + 1;
  return 1;
}



//==== RiCList_addAt @ 00030984 size=192

int RiCList_addAt(undefined4 *param_1,int param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 *puVar2;
  undefined4 uVar3;
  undefined4 *puVar4;
  bool bVar5;
  
  if (param_1 != (undefined4 *)0x0) {
    if (param_2 < 1) {
      iVar1 = RiCList_addHead(param_1,param_3,param_3,param_4,param_4);
      if (iVar1 == 0) {
        iVar1 = -1;
      }
      else {
        iVar1 = 0;
      }
      return iVar1;
    }
    if (param_2 < (int)param_1[2]) {
      iVar1 = param_2 + -1;
      puVar4 = (undefined4 *)*param_1;
      while (bVar5 = iVar1 != 0, iVar1 = iVar1 + -1, bVar5) {
        if (puVar4 != (undefined4 *)0x0) {
          puVar4 = (undefined4 *)*puVar4;
        }
      }
      puVar2 = RiCGetMemory(8);
      if (puVar2 != (undefined4 *)0x0) {
        uVar3 = 0;
        *puVar2 = 0;
        if (puVar4 != (undefined4 *)0x0) {
          uVar3 = *puVar4;
        }
        iVar1 = param_1[2];
        puVar2[1] = param_3;
        if (puVar4 != (undefined4 *)0x0) {
          *puVar2 = uVar3;
          *puVar4 = puVar2;
        }
        param_1[2] = iVar1 + 1;
        return param_2;
      }
    }
    else {
      iVar1 = RiCList_addTail(param_1,param_3);
      if (iVar1 != 0) {
        return param_1[2] + -1;
      }
    }
  }
  return -1;
}



//==== RiCList_getHead @ 00030a44 size=24

undefined4 RiCList_getHead(int *param_1)

{
  undefined4 uVar1;
  
  if (param_1 == (int *)0x0) {
    return 0;
  }
  uVar1 = 0;
  if (*param_1 != 0) {
    uVar1 = *(undefined4 *)(*param_1 + 4);
  }
  return uVar1;
}



//==== RiCList_getTail @ 00030a5c size=24

undefined4 RiCList_getTail(int param_1)

{
  undefined4 uVar1;
  
  if (param_1 == 0) {
    return 0;
  }
  uVar1 = 0;
  if (*(int *)(param_1 + 4) != 0) {
    uVar1 = *(undefined4 *)(*(int *)(param_1 + 4) + 4);
  }
  return uVar1;
}



//==== RiCList_getAt @ 00030a74 size=96

int RiCList_getAt(int *param_1,int param_2)

{
  int iVar1;
  
  if (param_1 == (int *)0x0) {
    return 0;
  }
  if ((param_2 < 0) || (param_1[2] <= param_2)) {
    return 0;
  }
  param_1 = (int *)*param_1;
  if (param_1 == (int *)0x0) {
    return 0;
  }
  if (0 < param_2) {
    do {
      param_1 = (int *)*param_1;
      param_2 = param_2 + -1;
      iVar1 = 0;
      if (param_1 != (int *)0x0) {
        iVar1 = param_2;
      }
    } while ((param_1 != (int *)0x0 && param_2 != 0) && -1 < iVar1);
    if (param_1 == (int *)0x0) {
      return 0;
    }
  }
  return param_1[1];
}



//==== RiCList_remove @ 00030ad4 size=216

void RiCList_remove(int *param_1,int param_2)

{
  bool bVar1;
  byte bVar2;
  int *piVar3;
  int iVar4;
  int *piVar5;
  int *piVar6;
  
  if (param_1 == (int *)0x0) {
    return;
  }
  piVar6 = (int *)*param_1;
  if (piVar6 == (int *)0x0) {
    return;
  }
  if (piVar6[1] == param_2) {
    iVar4 = *piVar6;
    *param_1 = iVar4;
    if (piVar6 == (int *)param_1[1]) {
      param_1[1] = iVar4;
    }
    *piVar6 = 0;
    piVar6[1] = 0;
    RiCReturnMemory(piVar6);
    param_1[2] = param_1[2] + -1;
    return;
  }
  bVar2 = 0;
  piVar3 = (int *)*piVar6;
  while( true ) {
    piVar5 = piVar3;
    bVar1 = (bool)(bVar2 ^ 1);
    bVar2 = 0;
    if (piVar5 == (int *)0x0) {
      bVar1 = false;
    }
    if (!bVar1) break;
    if (piVar5[1] == param_2) {
      *piVar6 = *piVar5;
      if (*piVar5 == 0) {
        param_1[1] = (int)piVar6;
      }
      *piVar5 = 0;
      piVar5[1] = 0;
      RiCReturnMemory(piVar5);
      bVar2 = 1;
      param_1[2] = param_1[2] + -1;
      piVar3 = piVar5;
    }
    else {
      piVar3 = (int *)*piVar5;
      piVar6 = piVar5;
    }
  }
  return;
}



//==== RiCList_removeAll @ 00030bac size=92

void RiCList_removeAll(undefined4 *param_1)

{
  undefined4 *puVar1;
  
  if (param_1 == (undefined4 *)0x0) {
    return;
  }
  puVar1 = (undefined4 *)*param_1;
  while (puVar1 != (undefined4 *)0x0) {
    *param_1 = *puVar1;
    *puVar1 = 0;
    puVar1[1] = 0;
    RiCReturnMemory(puVar1);
    puVar1 = (undefined4 *)*param_1;
    param_1[2] = param_1[2] + -1;
  }
  *param_1 = 0;
  param_1[1] = 0;
  return;
}



//==== RiCList_Cleanup @ 00030c08 size=12

void RiCList_Cleanup(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCList_removeAll();
  return;
}



//==== RiCList_Destroy @ 00030c14 size=28

void RiCList_Destroy(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCList_Cleanup();
  RiCReturnMemory(param_1);
  return;
}



//==== RiCList_find @ 00030c30 size=64

void RiCList_find(uint *param_1,uint param_2)

{
  uint uVar1;
  uint *puVar2;
  
  if (param_1 == (uint *)0x0) {
    return;
  }
  param_1 = (uint *)*param_1;
  do {
    uVar1 = 0;
    puVar2 = param_1;
    if (param_1 != (uint *)0x0) {
      puVar2 = (uint *)0x1;
    }
    do {
      if (((uVar1 ^ 1) & (uint)puVar2) == 0) {
        return;
      }
      uVar1 = 1;
    } while (param_2 == param_1[1]);
    param_1 = (uint *)*param_1;
  } while( true );
}



//==== RiCList_isEmpty @ 00030c70 size=32

int RiCList_isEmpty(uint *param_1)

{
  int iVar1;
  
  if (param_1 == (uint *)0x0) {
    return 1;
  }
  iVar1 = 1 - *param_1;
  if (1 < *param_1) {
    iVar1 = 0;
  }
  return iVar1;
}



//==== RiCList_removeHead @ 00030c90 size=160

undefined4 RiCList_removeHead(undefined4 *param_1)

{
  int iVar1;
  undefined4 *puVar2;
  
  if ((param_1 == (undefined4 *)0x0) || (iVar1 = RiCList_isEmpty(), iVar1 != 0)) {
    return 0;
  }
  puVar2 = (undefined4 *)*param_1;
  if (puVar2 == (undefined4 *)param_1[1]) {
    if (puVar2 != (undefined4 *)0x0) {
      *puVar2 = 0;
      puVar2[1] = 0;
      RiCReturnMemory(puVar2);
    }
    *param_1 = 0;
    param_1[1] = 0;
    param_1[2] = param_1[2] + -1;
    return 1;
  }
  if (puVar2 == (undefined4 *)0x0) {
    *param_1 = 0;
  }
  else {
    *param_1 = *puVar2;
    *puVar2 = 0;
    puVar2[1] = 0;
    RiCReturnMemory(puVar2);
  }
  param_1[2] = param_1[2] + -1;
  return 1;
}



//==== RiCList_removeAt @ 00030d30 size=216

undefined4 RiCList_removeAt(undefined4 *param_1,int param_2)

{
  undefined4 uVar1;
  undefined4 *puVar2;
  int iVar3;
  undefined4 *puVar4;
  bool bVar5;
  
  iVar3 = param_1[2];
  puVar4 = (undefined4 *)*param_1;
  if ((iVar3 <= param_2) || (param_2 < 0)) {
    return 0;
  }
  if (param_2 == 0) {
    if ((param_1 == (undefined4 *)0x0) || (iVar3 = RiCList_isEmpty(), iVar3 != 0)) {
      return 0;
    }
    puVar4 = (undefined4 *)*param_1;
    if (puVar4 == (undefined4 *)param_1[1]) {
      if (puVar4 != (undefined4 *)0x0) {
        *puVar4 = 0;
        puVar4[1] = 0;
        RiCReturnMemory(puVar4);
      }
      *param_1 = 0;
      param_1[1] = 0;
      param_1[2] = param_1[2] + -1;
      return 1;
    }
    if (puVar4 == (undefined4 *)0x0) {
      *param_1 = 0;
    }
    else {
      *param_1 = *puVar4;
      *puVar4 = 0;
      puVar4[1] = 0;
      RiCReturnMemory(puVar4);
    }
    param_1[2] = param_1[2] + -1;
    return 1;
  }
  bVar5 = true;
  while (param_2 = param_2 + -1, param_2 != 0) {
    while( true ) {
      if (!bVar5) {
        return 0;
      }
      if (puVar4 == (undefined4 *)0x0) break;
      puVar4 = (undefined4 *)*puVar4;
      bVar5 = puVar4 != (undefined4 *)0x0;
      param_2 = param_2 + -1;
      if (param_2 == 0) goto LAB_00030d88;
    }
    bVar5 = false;
  }
LAB_00030d88:
  if (!bVar5) {
    return 0;
  }
  if (puVar4 == (undefined4 *)0x0) {
    puVar2 = (undefined4 *)0x0;
  }
  else {
    puVar2 = (undefined4 *)*puVar4;
  }
  if ((undefined4 *)param_1[1] == puVar2) {
    param_1[1] = puVar4;
  }
  if (puVar2 == (undefined4 *)0x0) {
    uVar1 = 0;
  }
  else {
    uVar1 = *puVar2;
  }
  if (puVar4 != (undefined4 *)0x0) {
    *puVar4 = uVar1;
  }
  if (puVar2 != (undefined4 *)0x0) {
    *puVar2 = 0;
    puVar2[1] = 0;
    RiCReturnMemory(puVar2);
    iVar3 = param_1[2];
  }
  param_1[2] = iVar3 + -1;
  return 1;
}



//==== RiCList_removeTail @ 00030dfc size=64

undefined4 RiCList_removeTail(undefined4 *param_1)

{
  undefined4 uVar1;
  int iVar2;
  undefined4 *puVar3;
  int iVar4;
  undefined4 *puVar5;
  bool bVar6;
  
  if ((param_1 == (undefined4 *)0x0) || (iVar2 = RiCList_isEmpty(), iVar2 != 0)) {
    return 0;
  }
  iVar2 = param_1[2] + -1;
  iVar4 = param_1[2];
  puVar5 = (undefined4 *)*param_1;
  if ((iVar4 <= iVar2) || (iVar2 < 0)) {
    return 0;
  }
  if (iVar2 == 0) {
    if ((param_1 == (undefined4 *)0x0) || (iVar2 = RiCList_isEmpty(), iVar2 != 0)) {
      return 0;
    }
    puVar5 = (undefined4 *)*param_1;
    if (puVar5 == (undefined4 *)param_1[1]) {
      if (puVar5 != (undefined4 *)0x0) {
        *puVar5 = 0;
        puVar5[1] = 0;
        RiCReturnMemory(puVar5);
      }
      *param_1 = 0;
      param_1[1] = 0;
      param_1[2] = param_1[2] + -1;
      return 1;
    }
    if (puVar5 == (undefined4 *)0x0) {
      *param_1 = 0;
    }
    else {
      *param_1 = *puVar5;
      *puVar5 = 0;
      puVar5[1] = 0;
      RiCReturnMemory(puVar5);
    }
    param_1[2] = param_1[2] + -1;
    return 1;
  }
  bVar6 = true;
  while (iVar2 = iVar2 + -1, iVar2 != 0) {
    while( true ) {
      if (!bVar6) {
        return 0;
      }
      if (puVar5 == (undefined4 *)0x0) break;
      puVar5 = (undefined4 *)*puVar5;
      bVar6 = puVar5 != (undefined4 *)0x0;
      iVar2 = iVar2 + -1;
      if (iVar2 == 0) goto LAB_00030d88;
    }
    bVar6 = false;
  }
LAB_00030d88:
  if (!bVar6) {
    return 0;
  }
  if (puVar5 == (undefined4 *)0x0) {
    puVar3 = (undefined4 *)0x0;
  }
  else {
    puVar3 = (undefined4 *)*puVar5;
  }
  if ((undefined4 *)param_1[1] == puVar3) {
    param_1[1] = puVar5;
  }
  if (puVar3 == (undefined4 *)0x0) {
    uVar1 = 0;
  }
  else {
    uVar1 = *puVar3;
  }
  if (puVar5 != (undefined4 *)0x0) {
    *puVar5 = uVar1;
  }
  if (puVar3 != (undefined4 *)0x0) {
    *puVar3 = 0;
    puVar3[1] = 0;
    RiCReturnMemory(puVar3);
    iVar4 = param_1[2];
  }
  param_1[2] = iVar4 + -1;
  return 1;
}



//==== RiCList_getCount @ 00030e30 size=12

undefined4 RiCList_getCount(int param_1)

{
  undefined4 uVar1;
  
  uVar1 = 0;
  if (param_1 != 0) {
    uVar1 = *(undefined4 *)(param_1 + 8);
  }
  return uVar1;
}



//==== RiCList_first @ 00030e3c size=48

undefined4 RiCList_first(int *param_1,int *param_2)

{
  if (param_1 != (int *)0x0 && param_2 != (int *)0x0) {
    *param_2 = *param_1;
    if (*param_1 != 0) {
      return *(undefined4 *)(*param_1 + 4);
    }
  }
  return 0;
}



//==== RiCList_next @ 00030e6c size=68

undefined4 RiCList_next(int param_1,int *param_2)

{
  int iVar1;
  
  if (param_1 != 0 && param_2 != (int *)0x0) {
    if ((int *)*param_2 == (int *)0x0) {
      *param_2 = 0;
      return 0;
    }
    iVar1 = *(int *)*param_2;
    *param_2 = iVar1;
    if (iVar1 != 0) {
      return *(undefined4 *)(iVar1 + 4);
    }
  }
  return 0;
}



//==== RiCList_get @ 00030eb0 size=24

undefined4 RiCList_get(int param_1,int param_2)

{
  undefined4 uVar1;
  
  if (param_1 == 0) {
    return 0;
  }
  if (param_2 == 0) {
    uVar1 = 0;
  }
  else {
    uVar1 = *(undefined4 *)(param_2 + 4);
  }
  return uVar1;
}



//==== RiCList_isDone @ 00030ec8 size=52

int RiCList_isDone(int param_1,int param_2)

{
  int iVar1;
  
  if (((param_1 == 0) || (*(int *)(param_1 + 4) == 0)) || (param_2 == 0)) {
    return 1;
  }
  iVar1 = 1 - *(uint *)(param_2 + 4);
  if (1 < *(uint *)(param_2 + 4)) {
    iVar1 = 0;
  }
  return iVar1;
}



//==== FUN_00030f0c @ 00030f0c size=92

int FUN_00030f0c(int *param_1,int param_2)

{
  int iVar1;
  int iVar2;
  int *piVar3;
  
  if (param_1 != (int *)0x0) {
    iVar2 = *param_1;
    while (param_1[1] != iVar2) {
      if (*(int *)(iVar2 + 0x10) == param_2) {
        return iVar2;
      }
      iVar1 = (*(code *)param_1[3])(param_2);
      piVar3 = (int *)(iVar2 + 4);
      iVar2 = *(int *)(iVar2 + 8);
      if (iVar1 == 0) {
        iVar2 = *piVar3;
      }
    }
  }
  return 0;
}



//==== FUN_00030f68 @ 00030f68 size=40

int FUN_00030f68(int param_1,int param_2)

{
  if (*(int *)(param_1 + 4) != param_2) {
    while (*(int *)(param_1 + 4) != *(int *)(param_2 + 4)) {
      param_2 = *(int *)(param_2 + 4);
    }
  }
  return param_2;
}



//==== FUN_00030f90 @ 00030f90 size=144

int * FUN_00030f90(int param_1,int *param_2)

{
  int *piVar1;
  int *piVar2;
  int *piVar3;
  bool bVar4;
  
  piVar1 = param_2;
  if ((param_1 != 0 && param_2 != (int *)0x0) &&
     (piVar2 = *(int **)(param_1 + 4), piVar2 != param_2)) {
    if (piVar2 == (int *)param_2[2]) {
      piVar3 = (int *)*param_2;
      if ((piVar3 == (int *)0x0) || (piVar2 == piVar3)) {
LAB_00031010:
        piVar1 = piVar2;
      }
      else if (param_2 == (int *)piVar3[2]) {
        do {
          piVar1 = (int *)*piVar3;
          if (piVar1 == (int *)0x0) goto LAB_00031010;
        } while ((piVar2 != piVar1) && (bVar4 = (int *)piVar1[2] == piVar3, piVar3 = piVar1, bVar4))
        ;
      }
      else {
        piVar1 = piVar3;
      }
    }
    else {
      piVar1 = (int *)0x0;
      if ((int *)param_2[2] != (int *)0x0) {
        piVar1 = (int *)FUN_00030f68();
        return piVar1;
      }
    }
  }
  return piVar1;
}



//==== FUN_00031020 @ 00031020 size=80

void FUN_00031020(undefined4 *param_1,int *param_2,int *param_3)

{
  int *piVar1;
  int *piVar2;
  int iVar3;
  
  piVar1 = (int *)param_3[1];
  piVar2 = (int *)piVar1[2];
  param_3[1] = (int)piVar2;
  if (piVar2 != param_2) {
    *piVar2 = (int)param_3;
  }
  if (piVar1 != param_2) {
    *piVar1 = *param_3;
  }
  iVar3 = *param_3;
  if (iVar3 == 0) {
    *param_1 = piVar1;
  }
  else if (param_3 == *(int **)(iVar3 + 8)) {
    *(int **)(iVar3 + 8) = piVar1;
  }
  else {
    *(int **)(iVar3 + 4) = piVar1;
  }
  piVar1[2] = (int)param_3;
  if (param_3 != param_2) {
    *param_3 = (int)piVar1;
  }
  return;
}



//==== FUN_00031070 @ 00031070 size=80

void FUN_00031070(undefined4 *param_1,int *param_2,int *param_3)

{
  int *piVar1;
  int *piVar2;
  int iVar3;
  
  piVar1 = (int *)param_3[2];
  piVar2 = (int *)piVar1[1];
  param_3[2] = (int)piVar2;
  if (piVar2 != param_2) {
    *piVar2 = (int)param_3;
  }
  if (piVar1 != param_2) {
    *piVar1 = *param_3;
  }
  iVar3 = *param_3;
  if (iVar3 == 0) {
    *param_1 = piVar1;
  }
  else if (param_3 == *(int **)(iVar3 + 4)) {
    *(int **)(iVar3 + 4) = piVar1;
  }
  else {
    *(int **)(iVar3 + 8) = piVar1;
  }
  piVar1[1] = (int)param_3;
  if (param_3 != param_2) {
    *param_3 = (int)piVar1;
  }
  return;
}



//==== FUN_000310c0 @ 000310c0 size=628

undefined4 FUN_000310c0(undefined4 *param_1,int *param_2)

{
  int *piVar1;
  int *piVar2;
  undefined4 uVar3;
  int *piVar4;
  int *piVar5;
  int *piVar6;
  int iVar7;
  
  piVar6 = (int *)param_2[1];
  piVar4 = (int *)param_1[1];
  if (piVar6 == piVar4) {
    piVar1 = param_2;
  }
  else {
    piVar1 = (int *)param_2[2];
    piVar5 = param_2;
    if (piVar4 == (int *)param_2[2]) goto LAB_00031100;
    while( true ) {
      if (piVar4 == (int *)piVar1[1]) break;
      piVar1 = (int *)piVar1[1];
    }
  }
  piVar6 = (int *)piVar1[2];
  piVar5 = piVar1;
LAB_00031100:
  if (piVar6 == (int *)0x0) {
    return 0;
  }
  *piVar6 = *piVar5;
  iVar7 = *piVar5;
  if (iVar7 == 0) {
    *param_1 = piVar6;
  }
  else {
    piVar4 = *(int **)(iVar7 + 4);
    if (piVar5 == piVar4) {
      *(int **)(iVar7 + 4) = piVar6;
    }
    else {
      *(int **)(iVar7 + 8) = piVar6;
    }
  }
  if (param_2 != piVar5) {
    piVar4 = (int *)piVar5[4];
    param_2[5] = piVar5[5];
  }
  iVar7 = piVar5[3];
  if (param_2 != piVar5) {
    param_2[4] = (int)piVar4;
  }
  if (iVar7 == 0) {
    piVar4 = (int *)*param_1;
LAB_00031174:
    piVar1 = piVar6;
    if (piVar6 != piVar4) {
      while( true ) {
        piVar1 = piVar6;
        if (piVar6[3] != 0) goto LAB_000311d8;
        piVar1 = (int *)*piVar6;
        piVar4 = (int *)piVar1[1];
        if (piVar6 == piVar4) {
          piVar4 = (int *)piVar1[2];
          if (piVar4[3] == 1) {
            piVar4[3] = 0;
            piVar1[3] = 1;
            FUN_00031070(param_1,param_1[1],piVar1);
            piVar1 = (int *)*piVar6;
            piVar4 = (int *)piVar1[2];
          }
          iVar7 = piVar4[2];
          if (*(int *)(piVar4[1] + 0xc) == 0) {
            if (*(int *)(iVar7 + 0xc) == 0) goto LAB_000311c4;
          }
          else if (*(int *)(iVar7 + 0xc) == 0) {
            *(undefined4 *)(piVar4[1] + 0xc) = 0;
            piVar4[3] = 1;
            FUN_00031020(param_1,param_1[1],piVar4);
            piVar1 = (int *)*piVar6;
            piVar4 = (int *)piVar1[2];
            iVar7 = piVar4[2];
          }
          uVar3 = param_1[1];
          piVar4[3] = piVar1[3];
          piVar1[3] = 0;
          *(undefined4 *)(iVar7 + 0xc) = 0;
          FUN_00031070(param_1,uVar3,piVar1);
          piVar4 = (int *)*param_1;
          piVar6 = piVar4;
          goto LAB_00031174;
        }
        if (piVar4[3] == 1) {
          piVar4[3] = 0;
          piVar1[3] = 1;
          FUN_00031020(param_1,param_1[1],piVar1);
          piVar1 = (int *)*piVar6;
          piVar4 = (int *)piVar1[1];
        }
        iVar7 = piVar4[1];
        if (*(int *)(piVar4[2] + 0xc) != 0) break;
        if (*(int *)(iVar7 + 0xc) != 0) goto LAB_000311e8;
LAB_000311c4:
        piVar2 = (int *)*param_1;
        piVar4[3] = 1;
        piVar6 = piVar1;
        if (piVar1 == piVar2) goto LAB_000311d8;
      }
      if (*(int *)(iVar7 + 0xc) == 0) {
        *(undefined4 *)(piVar4[2] + 0xc) = 0;
        piVar4[3] = 1;
        FUN_00031070(param_1,param_1[1],piVar4);
        piVar1 = (int *)*piVar6;
        piVar4 = (int *)piVar1[1];
        iVar7 = piVar4[1];
      }
LAB_000311e8:
      uVar3 = param_1[1];
      piVar4[3] = piVar1[3];
      piVar1[3] = 0;
      *(undefined4 *)(iVar7 + 0xc) = 0;
      FUN_00031020(param_1,uVar3,piVar1);
      piVar4 = (int *)*param_1;
      piVar6 = piVar4;
      goto LAB_00031174;
    }
LAB_000311d8:
    piVar1[3] = 0;
  }
  RiCReturnMemory(piVar5);
  param_1[2] = param_1[2] + -1;
  return 1;
}



//==== RiCMap_Init @ 00031334 size=132

undefined4 RiCMap_Init(undefined4 *param_1,int param_2)

{
  undefined4 *puVar1;
  
  if (param_1 == (undefined4 *)0x0) {
    return 0;
  }
  if (param_2 != 0) {
    param_1[3] = param_2;
  }
  param_1[2] = 0;
  if (param_2 == 0) {
    param_1[3] = &LAB_00030efc;
  }
  puVar1 = RiCGetMemory(0x18);
  if (puVar1 == (undefined4 *)0x0) {
    param_1[1] = 0;
    *param_1 = 0;
    return 0;
  }
  puVar1[1] = puVar1;
  puVar1[2] = puVar1;
  *puVar1 = 0;
  puVar1[3] = 0;
  puVar1[4] = 0;
  puVar1[5] = 0;
  param_1[1] = puVar1;
  *param_1 = puVar1;
  return 1;
}



//==== RiCMap_isEmpty @ 000313bc size=32

int RiCMap_isEmpty(int param_1)

{
  int iVar1;
  
  if (param_1 == 0) {
    return 1;
  }
  iVar1 = 1 - *(uint *)(param_1 + 8);
  if (1 < *(uint *)(param_1 + 8)) {
    iVar1 = 0;
  }
  return iVar1;
}



//==== RiCMap_getCount @ 000313dc size=12

undefined4 RiCMap_getCount(int param_1)

{
  undefined4 uVar1;
  
  uVar1 = 0;
  if (param_1 != 0) {
    uVar1 = *(undefined4 *)(param_1 + 8);
  }
  return uVar1;
}



//==== RiCMap_add @ 000313e8 size=504

undefined4 RiCMap_add(int *param_1,int param_2,int param_3)

{
  int iVar1;
  int *piVar2;
  int iVar3;
  int *piVar4;
  int iVar5;
  int *piVar6;
  int iVar7;
  int *piVar8;
  int *piVar9;
  
  if (param_1 != (int *)0x0) {
    iVar3 = *param_1;
    iVar7 = 0;
    while (iVar5 = iVar3, param_1[1] != iVar5) {
      if (*(int *)(iVar5 + 0x10) == param_2) {
        return 0;
      }
      iVar1 = (*(code *)param_1[3])(param_2);
      iVar3 = *(int *)(iVar5 + 8);
      iVar7 = iVar5;
      if (iVar1 == 0) {
        iVar3 = *(int *)(iVar5 + 4);
      }
    }
    piVar2 = RiCGetMemory(0x18);
    if (piVar2 != (int *)0x0) {
      iVar3 = param_1[1];
      *piVar2 = iVar7;
      piVar2[4] = param_2;
      piVar2[1] = iVar3;
      piVar2[2] = iVar3;
      piVar2[5] = param_3;
      piVar2[3] = 1;
      if (iVar7 == 0) {
        *param_1 = (int)piVar2;
        piVar4 = piVar2;
      }
      else {
        iVar3 = (*(code *)param_1[3])(param_2,*(undefined4 *)(iVar7 + 0x10));
        if (iVar3 == 0) {
          piVar4 = (int *)*param_1;
          *(int **)(iVar7 + 4) = piVar2;
        }
        else {
          *(int **)(iVar7 + 8) = piVar2;
          piVar4 = (int *)*param_1;
        }
      }
LAB_000314a8:
      do {
        piVar8 = piVar2;
        if (piVar4 == piVar2) {
LAB_00031510:
          iVar3 = param_1[2];
          piVar4[3] = 0;
          param_1[2] = iVar3 + 1;
          return 1;
        }
        while( true ) {
          piVar6 = (int *)*piVar8;
          if (piVar6[3] != 1) goto LAB_00031510;
          piVar2 = (int *)*piVar6;
          piVar9 = (int *)piVar2[1];
          if (piVar6 == piVar9) {
            iVar3 = piVar2[2];
            if (*(int *)(iVar3 + 0xc) == 1) {
              piVar6[3] = 0;
              *(undefined4 *)(iVar3 + 0xc) = 0;
              piVar2[3] = 1;
            }
            else {
              if ((int *)piVar6[2] == piVar8) {
                FUN_00031070(param_1,param_1[1],piVar6);
                piVar4 = (int *)*piVar6;
                piVar2 = (int *)*piVar4;
              }
              else {
                piVar4 = piVar6;
                piVar6 = piVar8;
              }
              piVar4[3] = 0;
              piVar2[3] = 1;
              FUN_00031020(param_1,param_1[1],piVar2);
              piVar4 = (int *)*param_1;
              piVar2 = piVar6;
            }
            goto LAB_000314a8;
          }
          if (piVar9[3] == 1) break;
          if (piVar8 == (int *)piVar6[1]) {
            FUN_00031020(param_1,param_1[1],piVar6);
            piVar4 = (int *)*piVar6;
            piVar2 = (int *)*piVar4;
          }
          else {
            piVar4 = piVar6;
            piVar6 = piVar8;
          }
          piVar4[3] = 0;
          iVar3 = param_1[1];
          piVar2[3] = 1;
          FUN_00031070(param_1,iVar3,piVar2);
          piVar4 = (int *)*param_1;
          piVar8 = piVar6;
          if (piVar4 == piVar6) goto LAB_00031510;
        }
        piVar6[3] = 0;
        piVar9[3] = 0;
        piVar2[3] = 1;
      } while( true );
    }
  }
  return 0;
}



//==== RiCMap_removeKey @ 000315e0 size=44

undefined4 RiCMap_removeKey(int param_1)

{
  int iVar1;
  undefined4 uVar2;
  
  if ((param_1 == 0) || (iVar1 = FUN_00030f0c(), iVar1 == 0)) {
    return 0;
  }
  uVar2 = FUN_000310c0(param_1);
  return uVar2;
}



//==== RiCMap_remove @ 0003160c size=132

undefined4 RiCMap_remove(int *param_1,int param_2)

{
  int iVar1;
  undefined4 uVar2;
  int iVar3;
  int iVar4;
  
  if ((((param_1 != (int *)0x0) && (*param_1 != 0)) && (iVar1 = FUN_00030f68(), iVar1 != 0)) &&
     (iVar4 = param_1[1], iVar1 != iVar4)) {
    iVar3 = *(int *)(iVar1 + 0x14);
    while( true ) {
      if (iVar3 == param_2) {
        uVar2 = FUN_000310c0(param_1,iVar1);
        return uVar2;
      }
      iVar1 = FUN_00030f90(param_1,iVar1);
      if (iVar1 == iVar4) break;
      iVar3 = *(int *)(iVar1 + 0x14);
    }
  }
  return 0;
}



//==== RiCMap_removeAll @ 00031690 size=48

void RiCMap_removeAll(int *param_1)

{
  if (param_1 == (int *)0x0) {
    return;
  }
  do {
    do {
      if (*param_1 == param_1[1]) {
        return;
      }
    } while (*param_1 == 0);
    FUN_000310c0(param_1);
  } while( true );
}



//==== RiCMap_Cleanup @ 000316c0 size=52

void RiCMap_Cleanup(undefined4 *param_1)

{
  if (param_1 == (undefined4 *)0x0) {
    return;
  }
  RiCMap_removeAll();
  param_1[3] = 0;
  *param_1 = 0;
  if (param_1[1] == 0) {
    return;
  }
  RiCReturnMemory();
  param_1[1] = 0;
  return;
}



//==== RiCMap_Destroy @ 000316f4 size=28

void RiCMap_Destroy(int param_1)

{
  if (param_1 == 0) {
    return;
  }
  RiCMap_Cleanup();
  RiCReturnMemory(param_1);
  return;
}



//==== RiCMap_Create @ 00031710 size=64

void * RiCMap_Create(undefined4 param_1)

{
  void *pvVar1;
  int iVar2;
  
  pvVar1 = RiCGetMemory(0x10);
  if ((pvVar1 != (void *)0x0) && (iVar2 = RiCMap_Init(pvVar1,param_1), iVar2 == 0)) {
    RiCMap_Destroy(pvVar1);
    pvVar1 = (void *)0x0;
  }
  return pvVar1;
}



//==== RiCMap_getKey @ 00031750 size=40

undefined4 RiCMap_getKey(int param_1)

{
  int iVar1;
  
  if ((param_1 == 0) || (iVar1 = FUN_00030f0c(), iVar1 == 0)) {
    return 0;
  }
  return *(undefined4 *)(iVar1 + 0x14);
}



//==== RiCMap_getAt @ 00031778 size=132

undefined4 RiCMap_getAt(int *param_1,int param_2)

{
  int iVar1;
  int iVar2;
  int iVar3;
  
  if (param_1 == (int *)0x0) {
    return 0;
  }
  if (*param_1 == 0) {
    return 0;
  }
  iVar1 = FUN_00030f68();
  if (iVar1 == 0) {
    return 0;
  }
  iVar3 = param_1[1];
  if ((iVar1 != iVar3) && (0 < param_2)) {
    iVar2 = 0;
    do {
      iVar1 = FUN_00030f90(param_1,iVar1);
      iVar2 = iVar2 + 1;
      if (iVar1 == iVar3) break;
    } while (iVar2 != param_2);
    if (iVar1 == 0) {
      return 0;
    }
  }
  return *(undefined4 *)(iVar1 + 0x14);
}



//==== RiCMap_lookUp @ 000317fc size=64

bool RiCMap_lookUp(int param_1,undefined4 param_2,undefined4 *param_3)

{
  int iVar1;
  
  if (param_1 == 0 || param_3 == (undefined4 *)0x0) {
    return false;
  }
  iVar1 = FUN_00030f0c();
  if (iVar1 == 0) {
    *param_3 = 0;
  }
  else {
    *param_3 = *(undefined4 *)(iVar1 + 0x14);
  }
  return iVar1 != 0;
}



//==== RiCMap_find @ 0003183c size=100

undefined4 RiCMap_find(int *param_1,int param_2)

{
  int iVar1;
  int iVar2;
  
  if (((param_1 != (int *)0x0) && (*param_1 != 0)) && (iVar1 = FUN_00030f68(), iVar1 != 0)) {
    iVar2 = param_1[1];
    for (; iVar1 != iVar2; iVar1 = FUN_00030f90(param_1,iVar1)) {
      if (*(int *)(iVar1 + 0x14) == param_2) {
        return 1;
      }
    }
  }
  return 0;
}



//==== RiCMap_first @ 000318a0 size=92

undefined4 RiCMap_first(int *param_1,int *param_2)

{
  int iVar1;
  
  if (param_1 == (int *)0x0 || param_2 == (int *)0x0) {
    return 0;
  }
  if ((*param_1 == 0) || (iVar1 = FUN_00030f68(), iVar1 == 0)) {
    *param_2 = param_1[1];
    return 0;
  }
  *param_2 = iVar1;
  return *(undefined4 *)(iVar1 + 0x14);
}



//==== RiCMap_next @ 000318fc size=72

undefined4 RiCMap_next(int param_1,int *param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  
  if (param_1 == 0 || param_2 == (int *)0x0) {
    return 0;
  }
  iVar1 = FUN_00030f90(param_1,*param_2,param_3,1,param_4);
  if (iVar1 == 0) {
    *param_2 = *(int *)(param_1 + 4);
    uVar2 = 0;
  }
  else {
    *param_2 = iVar1;
    uVar2 = *(undefined4 *)(iVar1 + 0x14);
  }
  return uVar2;
}



//==== RiCMap_get @ 00031944 size=24

undefined4 RiCMap_get(int param_1,int param_2)

{
  undefined4 uVar1;
  
  if (param_1 == 0 || param_2 == 0) {
    uVar1 = 0;
  }
  else {
    uVar1 = *(undefined4 *)(param_2 + 0x14);
  }
  return uVar1;
}



//==== RiCMap_isDone @ 0003195c size=40

bool RiCMap_isDone(int param_1,int param_2)

{
  if (param_1 == 0 || param_2 == 0) {
    return true;
  }
  return *(int *)(param_1 + 4) == param_2;
}



//==== _fini @ 00031984 size=8

void _fini(void)

{
  return;
}



