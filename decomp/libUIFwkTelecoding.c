// decompiled from: libUIFwkTelecoding.so.1.0.0 arch=ARM/little/32/v8
//==== _init @ 0001352c size=12

int _init(EVP_PKEY_CTX *ctx)

{
  int iVar1;
  
  iVar1 = FUN_00013d18();
  return iVar1;
}



//==== entry @ 00013ab0 size=88

void processEntry entry(int *param_1)

{
  int iVar1;
  int iVar2;
  
  iVar1 = __stack_chk_guard;
  iVar2 = (int)param_1 + *(int *)(*param_1 + -0xc);
  std::ios::clear(iVar2,*(uint *)(iVar2 + 0x14) | 1);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== _INIT_1 @ 00013b10 size=460

void _INIT_1(void)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  QString::QString((QString *)&DAT_00027ee4,"/opt/ui/UIFwkTelecoding/hmi-telecoding.ini");
  __aeabi_atexit(&DAT_00027ee4,QString::~QString,&DAT_00027ed4);
  QString::QString((QString *)&DAT_00027ee8,"/opt/ui/UIFwkTelecoding");
  __aeabi_atexit(&DAT_00027ee8,QString::~QString,&DAT_00027ed4);
  QString::QString((QString *)&DAT_00027eec,"UIFwkResize");
  __aeabi_atexit(&DAT_00027eec,QString::~QString,&DAT_00027ed4);
  QString::QString((QString *)&DAT_00027ef0,"ResizableSurfaces");
  __aeabi_atexit(&DAT_00027ef0,QString::~QString,&DAT_00027ed4);
  QString::QString((QString *)&DAT_00027ef4,"Offset");
  __aeabi_atexit(&DAT_00027ef4,QString::~QString,&DAT_00027ed4);
  QString::QString((QString *)&DAT_00027ef8,"WidthScale");
  __aeabi_atexit(&DAT_00027ef8,QString::~QString,&DAT_00027ed4);
  QString::QString((QString *)&DAT_00027efc,"HeightScale");
  __aeabi_atexit(&DAT_00027efc,QString::~QString,&DAT_00027ed4);
  QString::QString((QString *)&DAT_00027f00,"VisibleArea");
  __aeabi_atexit(&DAT_00027f00,QString::~QString,&DAT_00027ed4);
  QString::QString((QString *)&DAT_00027f04,"SurfaceSize");
  __aeabi_atexit(&DAT_00027f04,QString::~QString,&DAT_00027ed4);
  QString::QString((QString *)&DAT_00027f08,"*.surfaces.zones.uifwk.ovip,SystemKeyboard");
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  __aeabi_atexit(&DAT_00027f08,QString::~QString,&DAT_00027ed4);
  return;
}



//==== FUN_00013d18 @ 00013d18 size=40

/* WARNING: Removing unreachable block (ram,0x00013d2c) */

void FUN_00013d18(void)

{
  __gmon_start__();
  return;
}



//==== FUN_00013d3c @ 00013d3c size=68

/* WARNING: Removing unreachable block (ram,0x00013d68) */
/* WARNING: Removing unreachable block (ram,0x00013d74) */
/* WARNING: Removing unreachable block (ram,0x00013d78) */

void FUN_00013d3c(void)

{
  return;
}



//==== _FINI_0 @ 00013dec size=84

void _FINI_0(void)

{
  if (_edata == '\0') {
    __cxa_finalize(DAT_00027ed4);
    FUN_00013d3c();
    _edata = 1;
    return;
  }
  return;
}



//==== _INIT_0 @ 00013e54 size=136

/* WARNING: Removing unreachable block (ram,0x00013dc0) */
/* WARNING: Removing unreachable block (ram,0x00013dcc) */
/* WARNING: Removing unreachable block (ram,0x00013dd0) */

void _INIT_0(void)

{
  if (DAT_00027a38 != 0) {
    _Jv_RegisterClasses();
  }
  return;
}



//==== FUN_00013ea0 @ 00013ea0 size=132

void FUN_00013ea0(Data *param_1)

{
  int iVar1;
  Data *pDVar2;
  int iVar3;
  
  iVar1 = __stack_chk_guard;
  iVar3 = *(int *)(param_1 + 8);
  pDVar2 = param_1 + (*(int *)(param_1 + 0xc) + 4) * 4;
  while (param_1 + (iVar3 + 4) * 4 != pDVar2) {
    pDVar2 = pDVar2 + -4;
    operator_delete(*(void **)pDVar2);
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  QListData::dispose(param_1);
  return;
}



//==== FUN_00013f20 @ 00013f20 size=120

void FUN_00013f20(Data *param_1)

{
  int iVar1;
  Data *pDVar2;
  int iVar3;
  
  iVar1 = __stack_chk_guard;
  iVar3 = *(int *)(param_1 + 8);
  pDVar2 = param_1 + (*(int *)(param_1 + 0xc) + 4) * 4;
  while (param_1 + (iVar3 + 4) * 4 != pDVar2) {
    pDVar2 = pDVar2 + -4;
    operator_delete(*(void **)pDVar2);
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  QListData::dispose(param_1);
  return;
}



//==== FUN_00013fa0 @ 00013fa0 size=132

void FUN_00013fa0(undefined4 *param_1)

{
  bool bVar1;
  int iVar2;
  int *piVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  piVar3 = (int *)*param_1;
  if (*piVar3 != 0) {
    if (*piVar3 == -1) goto LAB_00013fd8;
    do {
      iVar4 = *piVar3;
      bVar1 = (bool)hasExclusiveAccess(piVar3);
    } while (!bVar1);
    *piVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00013fd8;
    piVar3 = (int *)*param_1;
  }
  FUN_00013ea0(piVar3);
LAB_00013fd8:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== FUN_0001402c @ 0001402c size=132

void FUN_0001402c(undefined4 *param_1)

{
  bool bVar1;
  int iVar2;
  int *piVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  piVar3 = (int *)*param_1;
  if (*piVar3 != 0) {
    if (*piVar3 == -1) goto LAB_00014064;
    do {
      iVar4 = *piVar3;
      bVar1 = (bool)hasExclusiveAccess(piVar3);
    } while (!bVar1);
    *piVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00014064;
    piVar3 = (int *)*param_1;
  }
  FUN_00013f20(piVar3);
LAB_00014064:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== convert_errorCode @ 000140b8 size=104

/* WARNING: Removing unreachable block (ram,0x0001411c) */
/* UIFwkTelecoding::convert_errorCode(int) */

void UIFwkTelecoding::convert_errorCode(int param_1)

{
  return;
}



//==== read_ERG_OVIP_E3W_BTEL_DAT_DG_CARLINE_002 @ 00014128 size=5336

/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x00015044 */
/* WARNING: Removing unreachable block (ram,0x0001578c) */
/* WARNING: Removing unreachable block (ram,0x00015518) */
/* WARNING: Removing unreachable block (ram,0x000156dc) */
/* WARNING: Removing unreachable block (ram,0x000153bc) */
/* WARNING: Removing unreachable block (ram,0x000156b0) */
/* WARNING: Removing unreachable block (ram,0x000157fc) */
/* WARNING: Removing unreachable block (ram,0x000154b8) */
/* WARNING: Removing unreachable block (ram,0x000157e8) */
/* WARNING: Removing unreachable block (ram,0x000157d4) */
/* WARNING: Removing unreachable block (ram,0x000157c0) */
/* WARNING: Removing unreachable block (ram,0x0001560c) */
/* WARNING: Removing unreachable block (ram,0x000155f8) */
/* WARNING: Removing unreachable block (ram,0x000157a0) */
/* WARNING: Removing unreachable block (ram,0x000156c4) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* WARNING: Restarted to delay deadcode elimination for space: register */
/* UIFwkTelecoding::read_ERG_OVIP_E3W_BTEL_DAT_DG_CARLINE_002() */

void UIFwkTelecoding::read_ERG_OVIP_E3W_BTEL_DAT_DG_CARLINE_002(void)

{
  bool bVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined4 uVar5;
  uint uVar6;
  allocator *paVar7;
  ostream *poVar8;
  LogBuffer *pLVar9;
  int iVar10;
  allocator *paVar11;
  code *pcVar12;
  string *psVar13;
  code *pcVar14;
  int *piVar15;
  char *pcVar16;
  int iVar17;
  int iVar18;
  LogBuffer *local_214;
  locale *local_204;
  undefined4 **local_1fc;
  stringstream *local_1f4;
  QString *local_1e0;
  QArrayData *local_1cc;
  char *local_1c8;
  undefined4 *local_1c4;
  undefined4 *local_1c0;
  char *local_1bc;
  code *local_1b8 [2];
  code *local_1b0 [3];
  uint local_1a4 [5];
  locale alStack_190 [4];
  undefined4 local_18c;
  undefined4 *local_188;
  code *local_184 [18];
  char acStack_13c [8];
  undefined4 auStack_134 [8];
  undefined4 local_114;
  undefined1 local_110;
  undefined1 local_10f;
  undefined4 local_10c;
  undefined4 local_108;
  undefined4 local_104;
  undefined4 local_100;
  LogBuffer aLStack_fc [204];
  byte local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  iVar4 = pclKeyReadData(0,"ERG_OVIP_E3W_BTEL_DAT_DG_CARLINE_002",0,0);
  if (iVar4 < 0) {
    uVar5 = logger::qtlogging::QLogger::getInstance();
    local_1cc = (QArrayData *)QString::fromAscii_helper("UITc",4);
    logger::qtlogging::QLogger::log(aLStack_fc,uVar5,&local_1cc,2);
    local_1c8 = (char *)&QMapDataBase::shared_null;
    std::ios_base::ios_base((ios_base *)local_184);
    pcVar14 = _operator<<;
    local_110 = 0;
    local_184[0] = QObject::childEvent;
    local_114 = 0;
    local_10f = 0;
    local_10c = 0;
    local_108 = 0;
    local_104 = 0;
    local_100 = 0;
    local_1b8[0] = _operator<<;
    *(undefined4 *)((int)local_1b8 + *(int *)(_operator<< + -0xc)) = _createNode;
    local_1b8[1] = (code *)0x0;
    std::ios::init((streambuf *)((int)local_1b8 + *(int *)(pcVar14 + -0xc)));
    local_1b0[0] = _strcmp;
    iVar10 = *(int *)(_strcmp + -0xc);
    *(undefined4 *)((ostream *)local_1b0 + iVar10) = _clear;
    std::ios::init((streambuf *)((ostream *)local_1b0 + iVar10));
    *(undefined4 *)((int)local_1b8 + *(int *)(___gxx_personality_v0 + -0xc)) = _swap;
    local_1b8[0] = std::ios_base::~ios_base;
    local_184[0] = logger::LogBuffer::~LogBuffer;
    local_1b0[0] = QObject::disconnectNotify;
    local_1b0[2] = (code *)0x0;
    local_1b0[1] = std::ostream::_M_insert<unsigned_long>;
    local_1a4[0] = 0;
    local_1a4[1] = 0;
    local_1a4[2] = 0;
    local_1a4[3] = 0;
    local_1a4[4] = 0;
    std::locale::locale(alStack_190);
    local_188 = &QMapDataBase::shared_null;
    local_18c = 0x18;
    local_1b0[1] = strlen;
    std::ios::init((streambuf *)local_184);
    std::__ostream_insert<char,std::char_traits<char>>((ostream *)local_1b0,"0x",2);
    iVar10 = *(int *)(local_1b0[0] + -0xc);
    if (acStack_13c[iVar10 + 1] == '\0') {
      piVar15 = *(int **)((int)auStack_134 + iVar10);
      if (piVar15 == (int *)0x0) {
        std::__throw_bad_cast();
        goto LAB_000152d0;
      }
      if ((char)piVar15[7] == '\0') {
        std::ctype<char>::_M_widen_init();
        (**(code **)(*piVar15 + 0x18))(piVar15,0x20);
      }
      acStack_13c[iVar10] = (char)iVar10;
      acStack_13c[iVar10 + 1] = '\x01';
    }
    acStack_13c[iVar10] = '0';
    *(undefined4 *)((int)local_1b0 + *(int *)(local_1b0[0] + -0xc) + 8) = 8;
    uVar6 = *(uint *)((int)local_1a4 + *(int *)(local_1b0[0] + -0xc)) & 0xffffffb5;
    *(uint *)((int)local_1a4 + *(int *)(local_1b0[0] + -0xc)) = uVar6 | 8;
    pthread_self();
    std::ostream::_M_insert<unsigned_long>((ulong)local_1b0);
    local_1c4 = &QMapDataBase::shared_null;
    if (local_1a4[3] == 0) {
      std::string::assign((string *)&local_1c4);
    }
    else if (local_1a4[1] < local_1a4[3]) {
      local_1bc = std::string::_S_construct<char*>(uVar6,local_1a4[3],&local_1c0,0);
      std::string::swap((string *)&local_1c4);
      paVar7 = (allocator *)(local_1bc + -0xc);
      if (paVar7 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        piVar15 = (int *)(local_1bc + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar10 = *piVar15;
          bVar1 = (bool)hasExclusiveAccess(piVar15);
        } while (!bVar1);
        *piVar15 = iVar10 + -1;
LAB_00015650:
        DataMemoryBarrier(0xf);
        if (iVar10 < 1) {
          std::string::_Rep::_M_destroy(paVar7);
        }
      }
    }
    else {
      local_1bc = std::string::_S_construct<char*>(uVar6,local_1a4[1],&local_1c0,0);
      std::string::swap((string *)&local_1c4);
      paVar7 = (allocator *)(local_1bc + -0xc);
      if (paVar7 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        piVar15 = (int *)(local_1bc + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar10 = *piVar15;
          bVar1 = (bool)hasExclusiveAccess(piVar15);
        } while (!bVar1);
        *piVar15 = iVar10 + -1;
        goto LAB_00015650;
      }
    }
    local_1fc = &local_1c4;
    std::string::swap((string *)&local_1c8);
    if ((allocator *)(local_1c4 + -3) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar15 = local_1c4 + -1;
      DataMemoryBarrier(0xf);
      do {
        iVar10 = *piVar15;
        bVar1 = (bool)hasExclusiveAccess(piVar15);
      } while (!bVar1);
      *piVar15 = iVar10 + -1;
      DataMemoryBarrier(0xf);
      if (iVar10 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_1c4 + -3));
      }
    }
    local_1b8[0] = std::ios_base::~ios_base;
    local_184[0] = logger::LogBuffer::~LogBuffer;
    local_1b0[0] = QObject::disconnectNotify;
    local_1b0[1] = strlen;
    if ((allocator *)(local_188 + -3) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar15 = local_188 + -1;
      DataMemoryBarrier(0xf);
      do {
        iVar10 = *piVar15;
        bVar1 = (bool)hasExclusiveAccess(piVar15);
      } while (!bVar1);
      *piVar15 = iVar10 + -1;
      DataMemoryBarrier(0xf);
      if (iVar10 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_188 + -3));
      }
    }
    local_1b0[1] = std::ostream::_M_insert<unsigned_long>;
    std::locale::~locale(alStack_190);
    uVar3 = _swap;
    uVar2 = _clear;
    pcVar12 = _strcmp;
    uVar5 = _createNode;
    pcVar14 = _operator<<;
    iVar10 = ___gxx_personality_v0;
    iVar18 = *(int *)(_strcmp + -0xc);
    iVar17 = *(int *)(_operator<< + -0xc);
    *(undefined4 *)((int)local_1b8 + *(int *)(___gxx_personality_v0 + -0xc)) = _swap;
    local_1b0[0] = pcVar12;
    *(undefined4 *)((int)local_1b0 + iVar18) = uVar2;
    local_1b8[0] = pcVar14;
    *(undefined4 *)((int)local_1b8 + iVar17) = uVar5;
    local_1b8[1] = (code *)0x0;
    local_184[0] = QObject::childEvent;
    std::ios_base::~ios_base((ios_base *)local_184);
    std::ios_base::ios_base((ios_base *)local_184);
    local_110 = 0;
    local_114 = 0;
    local_10c = 0;
    local_108 = 0;
    local_104 = 0;
    local_100 = 0;
    local_1b8[0] = pcVar14;
    local_184[0] = QObject::childEvent;
    local_10f = local_110;
    *(undefined4 *)((int)local_1b8 + *(int *)(pcVar14 + -0xc)) = uVar5;
    local_1b8[1] = (code *)0x0;
    std::ios::init((streambuf *)((int)local_1b8 + *(int *)(pcVar14 + -0xc)));
    iVar17 = *(int *)(pcVar12 + -0xc);
    local_1b0[0] = pcVar12;
    *(undefined4 *)((ostream *)local_1b0 + iVar17) = uVar2;
    std::ios::init((streambuf *)((ostream *)local_1b0 + iVar17));
    *(undefined4 *)((int)local_1b8 + *(int *)(iVar10 + -0xc)) = uVar3;
    local_184[0] = logger::LogBuffer::~LogBuffer;
    local_1b0[1] = std::ostream::_M_insert<unsigned_long>;
    local_1b0[2] = (code *)0x0;
    local_1a4[0] = 0;
    local_1a4[1] = 0;
    local_1a4[2] = 0;
    local_1a4[3] = 0;
    local_1a4[4] = 0;
    local_1b8[0] = std::ios_base::~ios_base;
    local_1b0[0] = QObject::disconnectNotify;
    std::locale::locale(alStack_190);
    local_1b0[1] = strlen;
    local_18c = 0x18;
    local_188 = &QMapDataBase::shared_null;
    std::ios::init((streambuf *)local_184);
    std::__ostream_insert<char,std::char_traits<char>>((ostream *)local_1b0,"tid: ",5);
    poVar8 = std::__ostream_insert<char,std::char_traits<char>>
                       ((ostream *)local_1b0,local_1c8,*(int *)(local_1c8 + -0xc));
    std::__ostream_insert<char,std::char_traits<char>>(poVar8,":",1);
    local_1c0 = &QMapDataBase::shared_null;
    if (local_1a4[3] == 0) {
      std::string::assign((string *)&local_1c0);
    }
    else if (local_1a4[1] < local_1a4[3]) {
      local_1bc = std::string::_S_construct<char*>(poVar8,local_1a4[3],local_1fc,0);
      std::string::swap((string *)&local_1c0);
      paVar7 = (allocator *)(local_1bc + -0xc);
      if (paVar7 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        piVar15 = (int *)(local_1bc + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar10 = *piVar15;
          bVar1 = (bool)hasExclusiveAccess(piVar15);
        } while (!bVar1);
        *piVar15 = iVar10 + -1;
LAB_000154fc:
        DataMemoryBarrier(0xf);
        if (iVar10 < 1) {
          std::string::_Rep::_M_destroy(paVar7);
        }
      }
    }
    else {
      local_1bc = std::string::_S_construct<char*>(poVar8,local_1a4[1],local_1fc,0);
      std::string::swap((string *)&local_1c0);
      paVar7 = (allocator *)(local_1bc + -0xc);
      if (paVar7 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        piVar15 = (int *)(local_1bc + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar10 = *piVar15;
          bVar1 = (bool)hasExclusiveAccess(piVar15);
        } while (!bVar1);
        *piVar15 = iVar10 + -1;
        goto LAB_000154fc;
      }
    }
    logger::LogBuffer::operator<<(aLStack_fc,(string *)&local_1c0);
    if ((allocator *)(local_1c0 + -3) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar15 = local_1c0 + -1;
      DataMemoryBarrier(0xf);
      do {
        iVar10 = *piVar15;
        bVar1 = (bool)hasExclusiveAccess(piVar15);
      } while (!bVar1);
      *piVar15 = iVar10 + -1;
      DataMemoryBarrier(0xf);
      if (iVar10 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_1c0 + -3));
      }
    }
    local_1b8[0] = std::ios_base::~ios_base;
    local_184[0] = logger::LogBuffer::~LogBuffer;
    local_1b0[1] = strlen;
    local_1b0[0] = QObject::disconnectNotify;
    if ((allocator *)(local_188 + -3) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar15 = local_188 + -1;
      DataMemoryBarrier(0xf);
      do {
        iVar10 = *piVar15;
        bVar1 = (bool)hasExclusiveAccess(piVar15);
      } while (!bVar1);
      *piVar15 = iVar10 + -1;
      DataMemoryBarrier(0xf);
      if (iVar10 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_188 + -3));
      }
    }
    local_1b0[1] = std::ostream::_M_insert<unsigned_long>;
    std::locale::~locale(alStack_190);
    uVar2 = _clear;
    uVar5 = _createNode;
    pcVar14 = _strcmp;
    pcVar12 = _operator<<;
    iVar10 = *(int *)(_strcmp + -0xc);
    iVar17 = *(int *)(_operator<< + -0xc);
    *(undefined4 *)((int)local_1b8 + *(int *)(___gxx_personality_v0 + -0xc)) = _swap;
    local_1b0[0] = pcVar14;
    *(undefined4 *)((int)local_1b0 + iVar10) = uVar2;
    local_1b8[0] = pcVar12;
    *(undefined4 *)((int)local_1b8 + iVar17) = uVar5;
    local_1b8[1] = (code *)0x0;
    local_184[0] = QObject::childEvent;
    std::ios_base::~ios_base((ios_base *)local_184);
    pLVar9 = (LogBuffer *)
             logger::LogBuffer::operator<<(aLStack_fc,"UIFwkTelecoding::Presistency read error !");
    logger::LogBuffer::operator<<(pLVar9,iVar4);
    if ((allocator *)(local_1c8 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar15 = (int *)(local_1c8 + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar4 = *piVar15;
        bVar1 = (bool)hasExclusiveAccess(piVar15);
      } while (!bVar1);
      *piVar15 = iVar4 + -1;
      DataMemoryBarrier(0xf);
      if (iVar4 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_1c8 + -0xc));
      }
    }
    logger::LogBuffer::~LogBuffer(aLStack_fc);
    if (*(int *)local_1cc == 0) {
LAB_00014f90:
      QArrayData::deallocate(local_1cc,2,4);
    }
    else if (*(int *)local_1cc != -1) {
      do {
        iVar4 = *(int *)local_1cc;
        bVar1 = (bool)hasExclusiveAccess(local_1cc);
      } while (!bVar1);
      *(int *)local_1cc = iVar4 + -1;
      if (iVar4 + -1 == 0) goto LAB_00014f90;
    }
    uVar5 = 1;
    goto LAB_000147e8;
  }
  DAT_00027ed8 = (uint)local_30;
  uVar5 = logger::qtlogging::QLogger::getInstance();
  local_1cc = (QArrayData *)QString::fromAscii_helper("UITc",4);
  logger::qtlogging::QLogger::log(aLStack_fc,uVar5,&local_1cc,4);
  local_1c8 = (char *)&QMapDataBase::shared_null;
  std::ios_base::ios_base((ios_base *)local_184);
  pcVar14 = _operator<<;
  local_184[0] = QObject::childEvent;
  local_110 = 0;
  local_114 = 0;
  local_10f = 0;
  local_10c = 0;
  local_108 = 0;
  local_104 = 0;
  local_100 = 0;
  local_1b8[0] = _operator<<;
  *(undefined4 *)((int)local_1b8 + *(int *)(_operator<< + -0xc)) = _createNode;
  local_1b8[1] = (code *)0x0;
  std::ios::init((streambuf *)((int)local_1b8 + *(int *)(pcVar14 + -0xc)));
  local_1b0[0] = _strcmp;
  iVar4 = *(int *)(_strcmp + -0xc);
  *(undefined4 *)((ostream *)local_1b0 + iVar4) = _clear;
  std::ios::init((streambuf *)((ostream *)local_1b0 + iVar4));
  *(undefined4 *)((int)local_1b8 + *(int *)(___gxx_personality_v0 + -0xc)) = _swap;
  pcVar16 = &std::stringstream::vtable;
  local_1b8[0] = std::ios_base::~ios_base;
  local_1b0[0] = QObject::disconnectNotify;
  local_184[0] = logger::LogBuffer::~LogBuffer;
  local_1b0[2] = (code *)0x0;
  local_1b0[1] = std::ostream::_M_insert<unsigned_long>;
  local_1a4[0] = 0;
  local_1a4[1] = 0;
  local_1a4[2] = 0;
  local_1a4[3] = 0;
  local_1a4[4] = 0;
  std::locale::locale(alStack_190);
  local_188 = &QMapDataBase::shared_null;
  local_18c = 0x18;
  local_1b0[1] = strlen;
  std::ios::init((streambuf *)local_184);
  std::__ostream_insert<char,std::char_traits<char>>((ostream *)local_1b0,"0x",2);
  iVar4 = *(int *)(local_1b0[0] + -0xc);
  if (acStack_13c[iVar4 + 1] == '\0') {
    piVar15 = *(int **)((int)auStack_134 + iVar4);
    if (piVar15 != (int *)0x0) {
      if ((char)piVar15[7] == '\0') {
        std::ctype<char>::_M_widen_init();
        (**(code **)(*piVar15 + 0x18))(piVar15,0x20);
      }
      acStack_13c[iVar4] = (char)iVar4;
      acStack_13c[iVar4 + 1] = '\x01';
      goto LAB_00014398;
    }
    std::__throw_bad_cast();
LAB_000152d0:
    local_1e0 = (QString *)&local_1cc;
    local_1f4 = (stringstream *)local_1b8;
    local_214 = aLStack_fc;
    psVar13 = (string *)local_1b0;
    std::stringstream::~stringstream(local_1f4);
    pcVar16 = local_1c8;
    std::string::_Rep::_M_dispose((allocator *)(local_1c8 + -0xc));
    logger::LogBuffer::~LogBuffer(local_214);
    QString::~QString(local_1e0);
    paVar7 = (allocator *)__cxa_end_cleanup();
LAB_000152fc:
    paVar11 = paVar7 + 8;
    DataMemoryBarrier(0xf);
    do {
      iVar4 = *(int *)paVar11;
      bVar1 = (bool)hasExclusiveAccess(paVar11);
    } while (!bVar1);
    *(int *)paVar11 = iVar4 + -1;
LAB_00014938:
    DataMemoryBarrier(0xf);
    if (iVar4 < 1) {
      std::string::_Rep::_M_destroy(paVar7);
    }
  }
  else {
LAB_00014398:
    acStack_13c[iVar4] = '0';
    *(undefined4 *)((int)local_1b0 + *(int *)(local_1b0[0] + -0xc) + 8) = 8;
    uVar6 = *(uint *)((int)local_1a4 + *(int *)(local_1b0[0] + -0xc));
    *(uint *)((int)local_1a4 + *(int *)(local_1b0[0] + -0xc)) = uVar6 & 0xffffffb5 | 8;
    pthread_self();
    std::ostream::_M_insert<unsigned_long>((ulong)local_1b0);
    local_1c4 = &QMapDataBase::shared_null;
    if (local_1a4[3] == 0) {
      std::string::assign((string *)&local_1c4);
    }
    else if (local_1a4[1] < local_1a4[3]) {
      local_1bc = std::string::_S_construct<char*>(uVar6,local_1a4[3],&local_1c0,0);
      std::string::swap((string *)&local_1c4);
      paVar7 = (allocator *)(local_1bc + -0xc);
      if (paVar7 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        piVar15 = (int *)(local_1bc + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar4 = *piVar15;
          bVar1 = (bool)hasExclusiveAccess(piVar15);
        } while (!bVar1);
        *piVar15 = iVar4 + -1;
        goto LAB_0001486c;
      }
    }
    else {
      local_1bc = std::string::_S_construct<char*>(uVar6,local_1a4[1],&local_1c0,0);
      std::string::swap((string *)&local_1c4);
      paVar7 = (allocator *)(local_1bc + -0xc);
      if (paVar7 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        piVar15 = (int *)(local_1bc + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar4 = *piVar15;
          bVar1 = (bool)hasExclusiveAccess(piVar15);
        } while (!bVar1);
        *piVar15 = iVar4 + -1;
LAB_0001486c:
        DataMemoryBarrier(0xf);
        if (iVar4 < 1) {
          std::string::_Rep::_M_destroy(paVar7);
        }
      }
    }
    local_1fc = &local_1c4;
    std::string::swap((string *)&local_1c8);
    if ((allocator *)(local_1c4 + -3) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar15 = local_1c4 + -1;
      DataMemoryBarrier(0xf);
      do {
        iVar4 = *piVar15;
        bVar1 = (bool)hasExclusiveAccess(piVar15);
      } while (!bVar1);
      *piVar15 = iVar4 + -1;
      DataMemoryBarrier(0xf);
      if (iVar4 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_1c4 + -3));
      }
    }
    local_1b8[0] = std::ios_base::~ios_base;
    local_184[0] = logger::LogBuffer::~LogBuffer;
    local_1b0[0] = QObject::disconnectNotify;
    local_1b0[1] = strlen;
    if ((allocator *)(local_188 + -3) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar15 = local_188 + -1;
      DataMemoryBarrier(0xf);
      do {
        iVar4 = *piVar15;
        bVar1 = (bool)hasExclusiveAccess(piVar15);
      } while (!bVar1);
      *piVar15 = iVar4 + -1;
      DataMemoryBarrier(0xf);
      if (iVar4 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_188 + -3));
      }
    }
    local_1b0[1] = std::ostream::_M_insert<unsigned_long>;
    std::locale::~locale(alStack_190);
    uVar3 = _swap;
    uVar2 = _clear;
    pcVar12 = _strcmp;
    uVar5 = _createNode;
    pcVar14 = _operator<<;
    iVar4 = ___gxx_personality_v0;
    iVar17 = *(int *)(_strcmp + -0xc);
    iVar10 = *(int *)(_operator<< + -0xc);
    *(undefined4 *)((int)local_1b8 + *(int *)(___gxx_personality_v0 + -0xc)) = _swap;
    local_1b0[0] = pcVar12;
    *(undefined4 *)((int)local_1b0 + iVar17) = uVar2;
    local_1b8[0] = pcVar14;
    *(undefined4 *)((int)local_1b8 + iVar10) = uVar5;
    local_1b8[1] = (code *)0x0;
    local_184[0] = QObject::childEvent;
    std::ios_base::~ios_base((ios_base *)local_184);
    std::ios_base::ios_base((ios_base *)local_184);
    local_110 = 0;
    local_114 = 0;
    local_10c = 0;
    local_108 = 0;
    local_104 = 0;
    local_100 = 0;
    local_1b8[0] = pcVar14;
    local_184[0] = QObject::childEvent;
    local_10f = local_110;
    *(undefined4 *)((int)local_1b8 + *(int *)(pcVar14 + -0xc)) = uVar5;
    local_1b8[1] = (code *)0x0;
    std::ios::init((streambuf *)((int)local_1b8 + *(int *)(pcVar14 + -0xc)));
    iVar10 = *(int *)(pcVar12 + -0xc);
    local_1b0[0] = pcVar12;
    *(undefined4 *)((ostream *)local_1b0 + iVar10) = uVar2;
    std::ios::init((streambuf *)((ostream *)local_1b0 + iVar10));
    *(undefined4 *)((int)local_1b8 + *(int *)(iVar4 + -0xc)) = uVar3;
    local_184[0] = logger::LogBuffer::~LogBuffer;
    local_1b0[1] = std::ostream::_M_insert<unsigned_long>;
    local_1b0[2] = (code *)0x0;
    local_1a4[0] = 0;
    local_1a4[1] = 0;
    local_1a4[2] = 0;
    local_1a4[3] = 0;
    local_1a4[4] = 0;
    local_1b8[0] = std::ios_base::~ios_base;
    local_1b0[0] = QObject::disconnectNotify;
    std::locale::locale(alStack_190);
    local_1b0[1] = strlen;
    local_18c = 0x18;
    local_188 = &QMapDataBase::shared_null;
    std::ios::init((streambuf *)local_184);
    std::__ostream_insert<char,std::char_traits<char>>((ostream *)local_1b0,"tid: ",5);
    poVar8 = std::__ostream_insert<char,std::char_traits<char>>
                       ((ostream *)local_1b0,local_1c8,*(int *)(local_1c8 + -0xc));
    std::__ostream_insert<char,std::char_traits<char>>(poVar8,":",1);
    local_1c0 = &QMapDataBase::shared_null;
    if (local_1a4[3] == 0) {
      psVar13 = (string *)&local_1c0;
      std::string::assign(psVar13);
    }
    else if (local_1a4[1] < local_1a4[3]) {
      local_1bc = std::string::_S_construct<char*>(poVar8,local_1a4[3],local_1fc,0);
      psVar13 = (string *)&local_1c0;
      std::string::swap(psVar13);
      paVar7 = (allocator *)(local_1bc + -0xc);
      if (paVar7 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) goto LAB_000152fc;
    }
    else {
      local_1bc = std::string::_S_construct<char*>(poVar8,local_1a4[1],local_1fc,0);
      psVar13 = (string *)&local_1c0;
      std::string::swap(psVar13);
      paVar7 = (allocator *)(local_1bc + -0xc);
      if (paVar7 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        piVar15 = (int *)(local_1bc + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar4 = *piVar15;
          bVar1 = (bool)hasExclusiveAccess(piVar15);
        } while (!bVar1);
        *piVar15 = iVar4 + -1;
        goto LAB_00014938;
      }
    }
  }
  local_204 = alStack_190;
  local_214 = aLStack_fc;
  logger::LogBuffer::operator<<(local_214,psVar13);
  if ((allocator *)(local_1c0 + -3) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    piVar15 = local_1c0 + -1;
    DataMemoryBarrier(0xf);
    do {
      iVar4 = *piVar15;
      bVar1 = (bool)hasExclusiveAccess(piVar15);
    } while (!bVar1);
    *piVar15 = iVar4 + -1;
    DataMemoryBarrier(0xf);
    if (iVar4 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_1c0 + -3));
    }
  }
  local_1b8[0] = (code *)(pcVar16 + 0xc);
  local_184[0] = (code *)(pcVar16 + 0x34);
  local_1b0[1] = strlen;
  local_1b0[0] = (code *)(pcVar16 + 0x20);
  if ((allocator *)(local_188 + -3) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    piVar15 = local_188 + -1;
    DataMemoryBarrier(0xf);
    do {
      iVar4 = *piVar15;
      bVar1 = (bool)hasExclusiveAccess(piVar15);
    } while (!bVar1);
    *piVar15 = iVar4 + -1;
    DataMemoryBarrier(0xf);
    if (iVar4 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_188 + -3));
    }
  }
  local_1b0[1] = std::ostream::_M_insert<unsigned_long>;
  std::locale::~locale(local_204);
  uVar2 = _clear;
  uVar5 = _createNode;
  pcVar14 = _strcmp;
  pcVar12 = _operator<<;
  iVar4 = *(int *)(_strcmp + -0xc);
  iVar10 = *(int *)(_operator<< + -0xc);
  *(undefined4 *)((int)local_1b8 + *(int *)(___gxx_personality_v0 + -0xc)) = _swap;
  local_1b0[0] = pcVar14;
  *(undefined4 *)((int)local_1b0 + iVar4) = uVar2;
  local_1b8[0] = pcVar12;
  *(undefined4 *)((int)local_1b8 + iVar10) = uVar5;
  local_1b8[1] = (code *)0x0;
  local_184[0] = QObject::childEvent;
  std::ios_base::~ios_base((ios_base *)local_184);
  pLVar9 = (LogBuffer *)
           logger::LogBuffer::operator<<
                     (local_214,"UIFwkTelecoding::read_ERG_OVIP_E3W_BTEL_DAT_DG_CARLINE_002(): ");
  logger::LogBuffer::operator<<(pLVar9,DAT_00027ed8);
  if ((allocator *)(local_1c8 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    piVar15 = (int *)(local_1c8 + -4);
    DataMemoryBarrier(0xf);
    do {
      iVar4 = *piVar15;
      bVar1 = (bool)hasExclusiveAccess(piVar15);
    } while (!bVar1);
    *piVar15 = iVar4 + -1;
    DataMemoryBarrier(0xf);
    if (iVar4 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_1c8 + -0xc));
    }
  }
  logger::LogBuffer::~LogBuffer(local_214);
  if (*(int *)local_1cc == 0) {
LAB_000147d8:
    QArrayData::deallocate(local_1cc,2,4);
  }
  else if (*(int *)local_1cc != -1) {
    do {
      iVar4 = *(int *)local_1cc;
      bVar1 = (bool)hasExclusiveAccess(local_1cc);
    } while (!bVar1);
    *(int *)local_1cc = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_000147d8;
  }
  uVar5 = 0;
LAB_000147e8:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar5);
  }
  return;
}



//==== read_ERG_OVIP_DME_BTEL_DAT_DG_BRAND_CFG_000 @ 00015810 size=5340

/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x00016730 */
/* WARNING: Removing unreachable block (ram,0x00016e78) */
/* WARNING: Removing unreachable block (ram,0x00016c04) */
/* WARNING: Removing unreachable block (ram,0x00016dc8) */
/* WARNING: Removing unreachable block (ram,0x00016aa8) */
/* WARNING: Removing unreachable block (ram,0x00016d9c) */
/* WARNING: Removing unreachable block (ram,0x00016ee8) */
/* WARNING: Removing unreachable block (ram,0x00016ba4) */
/* WARNING: Removing unreachable block (ram,0x00016ed4) */
/* WARNING: Removing unreachable block (ram,0x00016ec0) */
/* WARNING: Removing unreachable block (ram,0x00016eac) */
/* WARNING: Removing unreachable block (ram,0x00016cf8) */
/* WARNING: Removing unreachable block (ram,0x00016ce4) */
/* WARNING: Removing unreachable block (ram,0x00016e8c) */
/* WARNING: Removing unreachable block (ram,0x00016db0) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* WARNING: Restarted to delay deadcode elimination for space: register */
/* UIFwkTelecoding::read_ERG_OVIP_DME_BTEL_DAT_DG_BRAND_CFG_000() */

void UIFwkTelecoding::read_ERG_OVIP_DME_BTEL_DAT_DG_BRAND_CFG_000(void)

{
  bool bVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  undefined4 uVar5;
  uint uVar6;
  allocator *paVar7;
  ostream *poVar8;
  LogBuffer *pLVar9;
  int iVar10;
  allocator *paVar11;
  code *pcVar12;
  string *psVar13;
  code *pcVar14;
  ios_base *piVar15;
  int *piVar16;
  int iVar17;
  int iVar18;
  LogBuffer *local_214;
  locale *local_204;
  undefined4 **local_1fc;
  stringstream *local_1f4;
  QString *local_1e0;
  QArrayData *local_1cc;
  ios_base *local_1c8;
  undefined4 *local_1c4;
  undefined4 *local_1c0;
  char *local_1bc;
  code *local_1b8 [2];
  code *local_1b0 [3];
  uint local_1a4 [5];
  locale alStack_190 [4];
  undefined4 local_18c;
  undefined4 *local_188;
  code *local_184 [18];
  char acStack_13c [8];
  undefined4 auStack_134 [8];
  undefined4 local_114;
  undefined1 local_110;
  undefined1 local_10f;
  undefined4 local_10c;
  undefined4 local_108;
  undefined4 local_104;
  undefined4 local_100;
  LogBuffer aLStack_fc [204];
  byte local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  iVar4 = pclKeyReadData(0,"ERG_OVIP_DME_BTEL_DAT_DG_BRAND_CFG_000",0,0);
  if (iVar4 < 0) {
    uVar5 = logger::qtlogging::QLogger::getInstance();
    local_1cc = (QArrayData *)QString::fromAscii_helper("UITc",4);
    logger::qtlogging::QLogger::log(aLStack_fc,uVar5,&local_1cc,2);
    local_1c8 = (ios_base *)&QMapDataBase::shared_null;
    std::ios_base::ios_base((ios_base *)local_184);
    pcVar14 = _operator<<;
    local_110 = 0;
    local_184[0] = QObject::childEvent;
    local_114 = 0;
    local_10f = 0;
    local_10c = 0;
    local_108 = 0;
    local_104 = 0;
    local_100 = 0;
    local_1b8[0] = _operator<<;
    *(undefined4 *)((int)local_1b8 + *(int *)(_operator<< + -0xc)) = _createNode;
    local_1b8[1] = (code *)0x0;
    std::ios::init((streambuf *)((int)local_1b8 + *(int *)(pcVar14 + -0xc)));
    local_1b0[0] = _strcmp;
    iVar10 = *(int *)(_strcmp + -0xc);
    *(undefined4 *)((ostream *)local_1b0 + iVar10) = _clear;
    std::ios::init((streambuf *)((ostream *)local_1b0 + iVar10));
    *(undefined4 *)((int)local_1b8 + *(int *)(___gxx_personality_v0 + -0xc)) = _swap;
    local_1b8[0] = std::ios_base::~ios_base;
    local_184[0] = logger::LogBuffer::~LogBuffer;
    local_1b0[0] = QObject::disconnectNotify;
    local_1b0[2] = (code *)0x0;
    local_1b0[1] = std::ostream::_M_insert<unsigned_long>;
    local_1a4[0] = 0;
    local_1a4[1] = 0;
    local_1a4[2] = 0;
    local_1a4[3] = 0;
    local_1a4[4] = 0;
    std::locale::locale(alStack_190);
    local_188 = &QMapDataBase::shared_null;
    local_18c = 0x18;
    local_1b0[1] = strlen;
    std::ios::init((streambuf *)local_184);
    std::__ostream_insert<char,std::char_traits<char>>((ostream *)local_1b0,"0x",2);
    iVar10 = *(int *)(local_1b0[0] + -0xc);
    if (acStack_13c[iVar10 + 1] == '\0') {
      piVar16 = *(int **)((int)auStack_134 + iVar10);
      if (piVar16 == (int *)0x0) {
        std::__throw_bad_cast();
        goto LAB_000169bc;
      }
      if ((char)piVar16[7] == '\0') {
        std::ctype<char>::_M_widen_init();
        (**(code **)(*piVar16 + 0x18))(piVar16,0x20);
      }
      acStack_13c[iVar10] = (char)iVar10;
      acStack_13c[iVar10 + 1] = '\x01';
    }
    acStack_13c[iVar10] = '0';
    *(undefined4 *)((int)local_1b0 + *(int *)(local_1b0[0] + -0xc) + 8) = 8;
    uVar6 = *(uint *)((int)local_1b0 + *(int *)(local_1b0[0] + -0xc) + 0xc) & 0xffffffb5;
    *(uint *)((int)local_1b0 + *(int *)(local_1b0[0] + -0xc) + 0xc) = uVar6 | 8;
    pthread_self();
    std::ostream::_M_insert<unsigned_long>((ulong)local_1b0);
    local_1c4 = &QMapDataBase::shared_null;
    if (local_1a4[3] == 0) {
      std::string::assign((string *)&local_1c4);
    }
    else if (local_1a4[1] < local_1a4[3]) {
      local_1bc = std::string::_S_construct<char*>(uVar6,local_1a4[3],&local_1c0,0);
      std::string::swap((string *)&local_1c4);
      paVar7 = (allocator *)(local_1bc + -0xc);
      if (paVar7 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        piVar16 = (int *)(local_1bc + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar10 = *piVar16;
          bVar1 = (bool)hasExclusiveAccess(piVar16);
        } while (!bVar1);
        *piVar16 = iVar10 + -1;
LAB_00016d3c:
        DataMemoryBarrier(0xf);
        if (iVar10 < 1) {
          std::string::_Rep::_M_destroy(paVar7);
        }
      }
    }
    else {
      local_1bc = std::string::_S_construct<char*>(uVar6,local_1a4[1],&local_1c0,0);
      std::string::swap((string *)&local_1c4);
      paVar7 = (allocator *)(local_1bc + -0xc);
      if (paVar7 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        piVar16 = (int *)(local_1bc + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar10 = *piVar16;
          bVar1 = (bool)hasExclusiveAccess(piVar16);
        } while (!bVar1);
        *piVar16 = iVar10 + -1;
        goto LAB_00016d3c;
      }
    }
    local_1fc = &local_1c4;
    std::string::swap((string *)&local_1c8);
    if ((allocator *)(local_1c4 + -3) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar16 = local_1c4 + -1;
      DataMemoryBarrier(0xf);
      do {
        iVar10 = *piVar16;
        bVar1 = (bool)hasExclusiveAccess(piVar16);
      } while (!bVar1);
      *piVar16 = iVar10 + -1;
      DataMemoryBarrier(0xf);
      if (iVar10 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_1c4 + -3));
      }
    }
    local_1b8[0] = std::ios_base::~ios_base;
    local_184[0] = logger::LogBuffer::~LogBuffer;
    local_1b0[0] = QObject::disconnectNotify;
    local_1b0[1] = strlen;
    if ((allocator *)(local_188 + -3) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar16 = local_188 + -1;
      DataMemoryBarrier(0xf);
      do {
        iVar10 = *piVar16;
        bVar1 = (bool)hasExclusiveAccess(piVar16);
      } while (!bVar1);
      *piVar16 = iVar10 + -1;
      DataMemoryBarrier(0xf);
      if (iVar10 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_188 + -3));
      }
    }
    local_1b0[1] = std::ostream::_M_insert<unsigned_long>;
    std::locale::~locale(alStack_190);
    uVar3 = _swap;
    uVar2 = _clear;
    pcVar12 = _strcmp;
    uVar5 = _createNode;
    pcVar14 = _operator<<;
    iVar10 = ___gxx_personality_v0;
    iVar18 = *(int *)(_strcmp + -0xc);
    iVar17 = *(int *)(_operator<< + -0xc);
    *(undefined4 *)((int)local_1b8 + *(int *)(___gxx_personality_v0 + -0xc)) = _swap;
    local_1b0[0] = pcVar12;
    *(undefined4 *)((int)local_1b0 + iVar18) = uVar2;
    local_1b8[0] = pcVar14;
    *(undefined4 *)((int)local_1b8 + iVar17) = uVar5;
    local_1b8[1] = (code *)0x0;
    local_184[0] = QObject::childEvent;
    std::ios_base::~ios_base((ios_base *)local_184);
    std::ios_base::ios_base((ios_base *)local_184);
    local_110 = 0;
    local_114 = 0;
    local_10c = 0;
    local_108 = 0;
    local_104 = 0;
    local_100 = 0;
    local_1b8[0] = pcVar14;
    local_184[0] = QObject::childEvent;
    local_10f = local_110;
    *(undefined4 *)((int)local_1b8 + *(int *)(pcVar14 + -0xc)) = uVar5;
    local_1b8[1] = (code *)0x0;
    std::ios::init((streambuf *)((int)local_1b8 + *(int *)(pcVar14 + -0xc)));
    iVar17 = *(int *)(pcVar12 + -0xc);
    local_1b0[0] = pcVar12;
    *(undefined4 *)((ostream *)local_1b0 + iVar17) = uVar2;
    std::ios::init((streambuf *)((ostream *)local_1b0 + iVar17));
    *(undefined4 *)((int)local_1b8 + *(int *)(iVar10 + -0xc)) = uVar3;
    local_184[0] = logger::LogBuffer::~LogBuffer;
    local_1b0[1] = std::ostream::_M_insert<unsigned_long>;
    local_1b0[2] = (code *)0x0;
    local_1a4[0] = 0;
    local_1a4[1] = 0;
    local_1a4[2] = 0;
    local_1a4[3] = 0;
    local_1a4[4] = 0;
    local_1b8[0] = std::ios_base::~ios_base;
    local_1b0[0] = QObject::disconnectNotify;
    std::locale::locale(alStack_190);
    local_1b0[1] = strlen;
    local_18c = 0x18;
    local_188 = &QMapDataBase::shared_null;
    std::ios::init((streambuf *)local_184);
    std::__ostream_insert<char,std::char_traits<char>>((ostream *)local_1b0,"tid: ",5);
    poVar8 = std::__ostream_insert<char,std::char_traits<char>>
                       ((ostream *)local_1b0,(char *)local_1c8,*(int *)(local_1c8 + -0xc));
    std::__ostream_insert<char,std::char_traits<char>>(poVar8,":",1);
    local_1c0 = &QMapDataBase::shared_null;
    if (local_1a4[3] == 0) {
      std::string::assign((string *)&local_1c0);
    }
    else if (local_1a4[1] < local_1a4[3]) {
      local_1bc = std::string::_S_construct<char*>(poVar8,local_1a4[3],local_1fc,0);
      std::string::swap((string *)&local_1c0);
      paVar7 = (allocator *)(local_1bc + -0xc);
      if (paVar7 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        piVar16 = (int *)(local_1bc + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar10 = *piVar16;
          bVar1 = (bool)hasExclusiveAccess(piVar16);
        } while (!bVar1);
        *piVar16 = iVar10 + -1;
LAB_00016be8:
        DataMemoryBarrier(0xf);
        if (iVar10 < 1) {
          std::string::_Rep::_M_destroy(paVar7);
        }
      }
    }
    else {
      local_1bc = std::string::_S_construct<char*>(poVar8,local_1a4[1],local_1fc,0);
      std::string::swap((string *)&local_1c0);
      paVar7 = (allocator *)(local_1bc + -0xc);
      if (paVar7 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        piVar16 = (int *)(local_1bc + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar10 = *piVar16;
          bVar1 = (bool)hasExclusiveAccess(piVar16);
        } while (!bVar1);
        *piVar16 = iVar10 + -1;
        goto LAB_00016be8;
      }
    }
    logger::LogBuffer::operator<<(aLStack_fc,(string *)&local_1c0);
    if ((allocator *)(local_1c0 + -3) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar16 = local_1c0 + -1;
      DataMemoryBarrier(0xf);
      do {
        iVar10 = *piVar16;
        bVar1 = (bool)hasExclusiveAccess(piVar16);
      } while (!bVar1);
      *piVar16 = iVar10 + -1;
      DataMemoryBarrier(0xf);
      if (iVar10 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_1c0 + -3));
      }
    }
    local_1b8[0] = std::ios_base::~ios_base;
    local_184[0] = logger::LogBuffer::~LogBuffer;
    local_1b0[1] = strlen;
    local_1b0[0] = QObject::disconnectNotify;
    if ((allocator *)(local_188 + -3) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar16 = local_188 + -1;
      DataMemoryBarrier(0xf);
      do {
        iVar10 = *piVar16;
        bVar1 = (bool)hasExclusiveAccess(piVar16);
      } while (!bVar1);
      *piVar16 = iVar10 + -1;
      DataMemoryBarrier(0xf);
      if (iVar10 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_188 + -3));
      }
    }
    local_1b0[1] = std::ostream::_M_insert<unsigned_long>;
    std::locale::~locale(alStack_190);
    uVar2 = _clear;
    uVar5 = _createNode;
    pcVar14 = _strcmp;
    pcVar12 = _operator<<;
    iVar10 = *(int *)(_strcmp + -0xc);
    iVar17 = *(int *)(_operator<< + -0xc);
    *(undefined4 *)((int)local_1b8 + *(int *)(___gxx_personality_v0 + -0xc)) = _swap;
    local_1b0[0] = pcVar14;
    *(undefined4 *)((int)local_1b0 + iVar10) = uVar2;
    local_1b8[0] = pcVar12;
    *(undefined4 *)((int)local_1b8 + iVar17) = uVar5;
    local_1b8[1] = (code *)0x0;
    local_184[0] = QObject::childEvent;
    std::ios_base::~ios_base((ios_base *)local_184);
    pLVar9 = (LogBuffer *)
             logger::LogBuffer::operator<<(aLStack_fc,"UIFwkTelecoding::Presistency read error !");
    logger::LogBuffer::operator<<(pLVar9,iVar4);
    if ((allocator *)(local_1c8 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar15 = local_1c8 + -4;
      DataMemoryBarrier(0xf);
      do {
        iVar4 = *(int *)piVar15;
        bVar1 = (bool)hasExclusiveAccess(piVar15);
      } while (!bVar1);
      *(int *)piVar15 = iVar4 + -1;
      DataMemoryBarrier(0xf);
      if (iVar4 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_1c8 + -0xc));
      }
    }
    logger::LogBuffer::~LogBuffer(aLStack_fc);
    if (*(int *)local_1cc == 0) {
LAB_0001667c:
      QArrayData::deallocate(local_1cc,2,4);
    }
    else if (*(int *)local_1cc != -1) {
      do {
        iVar4 = *(int *)local_1cc;
        bVar1 = (bool)hasExclusiveAccess(local_1cc);
      } while (!bVar1);
      *(int *)local_1cc = iVar4 + -1;
      if (iVar4 + -1 == 0) goto LAB_0001667c;
    }
    uVar5 = 1;
    goto LAB_00015ed4;
  }
  DAT_00027edc = (uint)local_30;
  uVar5 = logger::qtlogging::QLogger::getInstance();
  local_1cc = (QArrayData *)QString::fromAscii_helper("UITc",4);
  logger::qtlogging::QLogger::log(aLStack_fc,uVar5,&local_1cc,4);
  piVar15 = (ios_base *)local_184;
  local_1c8 = (ios_base *)&QMapDataBase::shared_null;
  std::ios_base::ios_base(piVar15);
  pcVar14 = _operator<<;
  local_184[0] = QObject::childEvent;
  local_110 = 0;
  local_114 = 0;
  local_10f = 0;
  local_10c = 0;
  local_108 = 0;
  local_104 = 0;
  local_100 = 0;
  local_1b8[0] = _operator<<;
  *(undefined4 *)((int)local_1b8 + *(int *)(_operator<< + -0xc)) = _createNode;
  local_1b8[1] = (code *)0x0;
  std::ios::init((streambuf *)((int)local_1b8 + *(int *)(pcVar14 + -0xc)));
  local_1b0[0] = _strcmp;
  iVar4 = *(int *)(_strcmp + -0xc);
  *(undefined4 *)((ostream *)local_1b0 + iVar4) = _clear;
  std::ios::init((streambuf *)((ostream *)local_1b0 + iVar4));
  *(undefined4 *)((int)local_1b8 + *(int *)(___gxx_personality_v0 + -0xc)) = _swap;
  local_1b8[0] = std::ios_base::~ios_base;
  local_1b0[0] = QObject::disconnectNotify;
  local_184[0] = logger::LogBuffer::~LogBuffer;
  local_1b0[2] = (code *)0x0;
  local_1b0[1] = std::ostream::_M_insert<unsigned_long>;
  local_1a4[0] = 0;
  local_1a4[1] = 0;
  local_1a4[2] = 0;
  local_1a4[3] = 0;
  local_1a4[4] = 0;
  std::locale::locale(alStack_190);
  local_188 = &QMapDataBase::shared_null;
  local_18c = 0x18;
  local_1b0[1] = strlen;
  std::ios::init((streambuf *)piVar15);
  std::__ostream_insert<char,std::char_traits<char>>((ostream *)local_1b0,"0x",2);
  iVar4 = *(int *)(local_1b0[0] + -0xc);
  if (acStack_13c[iVar4 + 1] == '\0') {
    piVar16 = *(int **)((int)auStack_134 + iVar4);
    if (piVar16 != (int *)0x0) {
      if ((char)piVar16[7] == '\0') {
        std::ctype<char>::_M_widen_init();
        (**(code **)(*piVar16 + 0x18))(piVar16,0x20);
      }
      acStack_13c[iVar4] = (char)iVar4;
      acStack_13c[iVar4 + 1] = '\x01';
      goto LAB_00015a80;
    }
    std::__throw_bad_cast();
LAB_000169bc:
    local_1e0 = (QString *)&local_1cc;
    local_1f4 = (stringstream *)local_1b8;
    local_214 = aLStack_fc;
    psVar13 = (string *)local_1b0;
    std::stringstream::~stringstream(local_1f4);
    piVar15 = local_1c8;
    std::string::_Rep::_M_dispose((allocator *)(local_1c8 + -0xc));
    logger::LogBuffer::~LogBuffer(local_214);
    QString::~QString(local_1e0);
    paVar7 = (allocator *)__cxa_end_cleanup();
LAB_000169e8:
    paVar11 = paVar7 + 8;
    DataMemoryBarrier(0xf);
    do {
      iVar4 = *(int *)paVar11;
      bVar1 = (bool)hasExclusiveAccess(paVar11);
    } while (!bVar1);
    *(int *)paVar11 = iVar4 + -1;
LAB_00016024:
    DataMemoryBarrier(0xf);
    if (iVar4 < 1) {
      std::string::_Rep::_M_destroy(paVar7);
    }
  }
  else {
LAB_00015a80:
    acStack_13c[iVar4] = '0';
    *(undefined4 *)((int)local_1b0 + *(int *)(local_1b0[0] + -0xc) + 8) = 8;
    uVar6 = *(uint *)((int)local_1b0 + *(int *)(local_1b0[0] + -0xc) + 0xc);
    *(uint *)((int)local_1b0 + *(int *)(local_1b0[0] + -0xc) + 0xc) = uVar6 & 0xffffffb5 | 8;
    pthread_self();
    std::ostream::_M_insert<unsigned_long>((ulong)local_1b0);
    local_1c4 = &QMapDataBase::shared_null;
    if (local_1a4[3] == 0) {
      std::string::assign((string *)&local_1c4);
    }
    else if (local_1a4[1] < local_1a4[3]) {
      local_1bc = std::string::_S_construct<char*>(uVar6,local_1a4[3],&local_1c0,0);
      std::string::swap((string *)&local_1c4);
      paVar7 = (allocator *)(local_1bc + -0xc);
      if (paVar7 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        piVar16 = (int *)(local_1bc + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar4 = *piVar16;
          bVar1 = (bool)hasExclusiveAccess(piVar16);
        } while (!bVar1);
        *piVar16 = iVar4 + -1;
        goto LAB_00015f58;
      }
    }
    else {
      local_1bc = std::string::_S_construct<char*>(uVar6,local_1a4[1],&local_1c0,0);
      std::string::swap((string *)&local_1c4);
      paVar7 = (allocator *)(local_1bc + -0xc);
      if (paVar7 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        piVar16 = (int *)(local_1bc + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar4 = *piVar16;
          bVar1 = (bool)hasExclusiveAccess(piVar16);
        } while (!bVar1);
        *piVar16 = iVar4 + -1;
LAB_00015f58:
        DataMemoryBarrier(0xf);
        if (iVar4 < 1) {
          std::string::_Rep::_M_destroy(paVar7);
        }
      }
    }
    local_1fc = &local_1c4;
    std::string::swap((string *)&local_1c8);
    if ((allocator *)(local_1c4 + -3) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar16 = local_1c4 + -1;
      DataMemoryBarrier(0xf);
      do {
        iVar4 = *piVar16;
        bVar1 = (bool)hasExclusiveAccess(piVar16);
      } while (!bVar1);
      *piVar16 = iVar4 + -1;
      DataMemoryBarrier(0xf);
      if (iVar4 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_1c4 + -3));
      }
    }
    local_1b8[0] = std::ios_base::~ios_base;
    local_184[0] = logger::LogBuffer::~LogBuffer;
    local_1b0[0] = QObject::disconnectNotify;
    local_1b0[1] = strlen;
    if ((allocator *)(local_188 + -3) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar16 = local_188 + -1;
      DataMemoryBarrier(0xf);
      do {
        iVar4 = *piVar16;
        bVar1 = (bool)hasExclusiveAccess(piVar16);
      } while (!bVar1);
      *piVar16 = iVar4 + -1;
      DataMemoryBarrier(0xf);
      if (iVar4 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_188 + -3));
      }
    }
    local_1b0[1] = std::ostream::_M_insert<unsigned_long>;
    std::locale::~locale(alStack_190);
    uVar3 = _swap;
    uVar2 = _clear;
    pcVar12 = _strcmp;
    uVar5 = _createNode;
    pcVar14 = _operator<<;
    iVar4 = ___gxx_personality_v0;
    iVar17 = *(int *)(_strcmp + -0xc);
    iVar10 = *(int *)(_operator<< + -0xc);
    *(undefined4 *)((int)local_1b8 + *(int *)(___gxx_personality_v0 + -0xc)) = _swap;
    local_1b0[0] = pcVar12;
    *(undefined4 *)((int)local_1b0 + iVar17) = uVar2;
    local_1b8[0] = pcVar14;
    *(undefined4 *)((int)local_1b8 + iVar10) = uVar5;
    local_1b8[1] = (code *)0x0;
    local_184[0] = QObject::childEvent;
    std::ios_base::~ios_base(piVar15);
    std::ios_base::ios_base(piVar15);
    local_110 = 0;
    local_114 = 0;
    local_10c = 0;
    local_108 = 0;
    local_104 = 0;
    local_100 = 0;
    local_1b8[0] = pcVar14;
    local_184[0] = QObject::childEvent;
    local_10f = local_110;
    *(undefined4 *)((int)local_1b8 + *(int *)(pcVar14 + -0xc)) = uVar5;
    local_1b8[1] = (code *)0x0;
    std::ios::init((streambuf *)((int)local_1b8 + *(int *)(pcVar14 + -0xc)));
    iVar10 = *(int *)(pcVar12 + -0xc);
    local_1b0[0] = pcVar12;
    *(undefined4 *)((ostream *)local_1b0 + iVar10) = uVar2;
    std::ios::init((streambuf *)((ostream *)local_1b0 + iVar10));
    *(undefined4 *)((int)local_1b8 + *(int *)(iVar4 + -0xc)) = uVar3;
    local_184[0] = logger::LogBuffer::~LogBuffer;
    local_1b0[1] = std::ostream::_M_insert<unsigned_long>;
    local_1b0[2] = (code *)0x0;
    local_1a4[0] = 0;
    local_1a4[1] = 0;
    local_1a4[2] = 0;
    local_1a4[3] = 0;
    local_1a4[4] = 0;
    local_1b8[0] = std::ios_base::~ios_base;
    local_1b0[0] = QObject::disconnectNotify;
    std::locale::locale(alStack_190);
    local_1b0[1] = strlen;
    local_18c = 0x18;
    local_188 = &QMapDataBase::shared_null;
    std::ios::init((streambuf *)piVar15);
    std::__ostream_insert<char,std::char_traits<char>>((ostream *)local_1b0,"tid: ",5);
    poVar8 = std::__ostream_insert<char,std::char_traits<char>>
                       ((ostream *)local_1b0,(char *)local_1c8,*(int *)(local_1c8 + -0xc));
    std::__ostream_insert<char,std::char_traits<char>>(poVar8,":",1);
    local_1c0 = &QMapDataBase::shared_null;
    if (local_1a4[3] == 0) {
      psVar13 = (string *)&local_1c0;
      std::string::assign(psVar13);
    }
    else if (local_1a4[1] < local_1a4[3]) {
      local_1bc = std::string::_S_construct<char*>(poVar8,local_1a4[3],local_1fc,0);
      psVar13 = (string *)&local_1c0;
      std::string::swap(psVar13);
      paVar7 = (allocator *)(local_1bc + -0xc);
      if (paVar7 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) goto LAB_000169e8;
    }
    else {
      local_1bc = std::string::_S_construct<char*>(poVar8,local_1a4[1],local_1fc,0);
      psVar13 = (string *)&local_1c0;
      std::string::swap(psVar13);
      paVar7 = (allocator *)(local_1bc + -0xc);
      if (paVar7 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        piVar16 = (int *)(local_1bc + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar4 = *piVar16;
          bVar1 = (bool)hasExclusiveAccess(piVar16);
        } while (!bVar1);
        *piVar16 = iVar4 + -1;
        goto LAB_00016024;
      }
    }
  }
  local_204 = alStack_190;
  local_214 = aLStack_fc;
  logger::LogBuffer::operator<<(local_214,psVar13);
  if ((allocator *)(local_1c0 + -3) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    piVar16 = local_1c0 + -1;
    DataMemoryBarrier(0xf);
    do {
      iVar4 = *piVar16;
      bVar1 = (bool)hasExclusiveAccess(piVar16);
    } while (!bVar1);
    *piVar16 = iVar4 + -1;
    DataMemoryBarrier(0xf);
    if (iVar4 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_1c0 + -3));
    }
  }
  local_1b8[0] = std::ios_base::~ios_base;
  local_184[0] = logger::LogBuffer::~LogBuffer;
  local_1b0[1] = strlen;
  local_1b0[0] = QObject::disconnectNotify;
  if ((allocator *)(local_188 + -3) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    piVar16 = local_188 + -1;
    DataMemoryBarrier(0xf);
    do {
      iVar4 = *piVar16;
      bVar1 = (bool)hasExclusiveAccess(piVar16);
    } while (!bVar1);
    *piVar16 = iVar4 + -1;
    DataMemoryBarrier(0xf);
    if (iVar4 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_188 + -3));
    }
  }
  local_1b0[1] = std::ostream::_M_insert<unsigned_long>;
  std::locale::~locale(local_204);
  uVar2 = _clear;
  uVar5 = _createNode;
  pcVar14 = _strcmp;
  pcVar12 = _operator<<;
  iVar4 = *(int *)(_strcmp + -0xc);
  iVar10 = *(int *)(_operator<< + -0xc);
  *(undefined4 *)((int)local_1b8 + *(int *)(___gxx_personality_v0 + -0xc)) = _swap;
  local_1b0[0] = pcVar14;
  *(undefined4 *)((int)local_1b0 + iVar4) = uVar2;
  local_1b8[0] = pcVar12;
  *(undefined4 *)((int)local_1b8 + iVar10) = uVar5;
  local_1b8[1] = (code *)0x0;
  local_184[0] = QObject::childEvent;
  std::ios_base::~ios_base(piVar15);
  pLVar9 = (LogBuffer *)
           logger::LogBuffer::operator<<
                     (local_214,"UIFwkTelecoding::read_ERG_OVIP_DME_BTEL_DAT_DG_BRAND_CFG_000(): ");
  logger::LogBuffer::operator<<(pLVar9,DAT_00027edc);
  if ((allocator *)(local_1c8 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    piVar15 = local_1c8 + -4;
    DataMemoryBarrier(0xf);
    do {
      iVar4 = *(int *)piVar15;
      bVar1 = (bool)hasExclusiveAccess(piVar15);
    } while (!bVar1);
    *(int *)piVar15 = iVar4 + -1;
    DataMemoryBarrier(0xf);
    if (iVar4 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_1c8 + -0xc));
    }
  }
  logger::LogBuffer::~LogBuffer(local_214);
  if (*(int *)local_1cc == 0) {
LAB_00015ec4:
    QArrayData::deallocate(local_1cc,2,4);
  }
  else if (*(int *)local_1cc != -1) {
    do {
      iVar4 = *(int *)local_1cc;
      bVar1 = (bool)hasExclusiveAccess(local_1cc);
    } while (!bVar1);
    *(int *)local_1cc = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_00015ec4;
  }
  uVar5 = 0;
LAB_00015ed4:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar5);
  }
  return;
}



//==== write_cfg @ 00016efc size=9172

/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x0001845c */
/* WARNING: Removing unreachable block (ram,0x000196a8) */
/* WARNING: Removing unreachable block (ram,0x000197e4) */
/* WARNING: Removing unreachable block (ram,0x00019764) */
/* WARNING: Removing unreachable block (ram,0x000197d0) */
/* WARNING: Removing unreachable block (ram,0x0001973c) */
/* WARNING: Removing unreachable block (ram,0x00019714) */
/* WARNING: Removing unreachable block (ram,0x00019750) */
/* WARNING: Removing unreachable block (ram,0x00019694) */
/* WARNING: Removing unreachable block (ram,0x00019728) */
/* WARNING: Removing unreachable block (ram,0x000197a0) */
/* WARNING: Removing unreachable block (ram,0x000192f0) */
/* WARNING: Removing unreachable block (ram,0x0001978c) */
/* WARNING: Removing unreachable block (ram,0x00019778) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* WARNING: Restarted to delay deadcode elimination for space: register */
/* UIFwkTelecoding::write_cfg(QMap<QString, double> const&, QRect const&) */

void UIFwkTelecoding::write_cfg(QMap *param_1,QRect *param_2)

{
  bool bVar1;
  undefined4 uVar2;
  ostream *poVar3;
  allocator *paVar4;
  LogBuffer *pLVar5;
  QString *pQVar6;
  QTextStream *pQVar7;
  int iVar8;
  undefined4 extraout_r1;
  undefined4 extraout_r1_00;
  code *pcVar9;
  int *piVar10;
  code *pcVar11;
  QArrayData *pQVar12;
  int iVar13;
  undefined4 uVar14;
  double dVar15;
  longlong lVar16;
  allocator aaStack_318 [8];
  allocator aaStack_310 [4];
  int local_30c;
  QArrayData *local_308;
  QArrayData *local_304;
  QArrayData *local_300;
  QArrayData *local_2fc;
  QArrayData *local_2f8;
  QArrayData *local_2f4;
  QArrayData *local_2f0;
  QArrayData *local_2ec;
  QArrayData *local_2e8;
  QArrayData *local_2e4;
  int local_2e0;
  QArrayData *local_2dc;
  QArrayData *local_2d8;
  QArrayData *local_2d4;
  QArrayData *local_2d0;
  QArrayData *local_2cc;
  QArrayData *local_2c8;
  QArrayData *local_2c4;
  QArrayData *local_2c0;
  QArrayData *local_2bc;
  QArrayData *local_2b8;
  QArrayData *local_2b4;
  QArrayData *local_2b0;
  QArrayData *local_2ac;
  QArrayData *local_2a8;
  QArrayData *local_2a4;
  QArrayData *local_2a0 [2];
  QArrayData *local_298 [2];
  LogBuffer aLStack_290 [204];
  code *local_1c4 [2];
  code *local_1bc [4];
  uint local_1ac;
  undefined4 local_1a8;
  uint local_1a4;
  undefined4 local_1a0;
  locale alStack_19c [4];
  undefined4 local_198;
  undefined4 *local_194;
  code *local_190 [28];
  undefined4 local_120;
  undefined1 local_11c;
  undefined1 local_11b;
  undefined4 local_118;
  undefined4 local_114;
  undefined4 local_110;
  undefined4 local_10c;
  LogBuffer aLStack_f8 [204];
  int local_2c;
  
  local_2c = __stack_chk_guard;
  uVar2 = logger::qtlogging::QLogger::getInstance();
  local_2a8 = (QArrayData *)QString::fromAscii_helper("UITc",4);
  logger::qtlogging::QLogger::log(aLStack_f8,uVar2,&local_2a8,4);
  thread_id::thread_id((thread_id *)&local_2a4);
  std::ios_base::ios_base((ios_base *)local_190);
  pcVar9 = _operator<<;
  local_11c = 0;
  local_120 = 0;
  local_190[0] = QObject::childEvent;
  local_11b = 0;
  local_118 = 0;
  local_114 = 0;
  local_110 = 0;
  local_10c = 0;
  local_1c4[0] = _operator<<;
  *(undefined4 *)((int)local_1c4 + *(int *)(_operator<< + -0xc)) = _createNode;
  local_1c4[1] = (code *)0x0;
  std::ios::init((streambuf *)((int)local_1c4 + *(int *)(pcVar9 + -0xc)));
  local_1bc[0] = _strcmp;
  iVar13 = *(int *)(_strcmp + -0xc);
  *(undefined4 *)((ostream *)local_1bc + iVar13) = _clear;
  std::ios::init((streambuf *)((ostream *)local_1bc + iVar13));
  *(undefined4 *)((int)local_1c4 + *(int *)(___gxx_personality_v0 + -0xc)) = _swap;
  local_190[0] = logger::LogBuffer::~LogBuffer;
  local_1c4[0] = std::ios_base::~ios_base;
  local_1bc[0] = QObject::disconnectNotify;
  local_1bc[2] = (code *)0x0;
  local_1bc[1] = std::ostream::_M_insert<unsigned_long>;
  local_1bc[3] = (code *)0x0;
  local_1ac = 0;
  local_1a8 = 0;
  local_1a4 = 0;
  local_1a0 = 0;
  std::locale::locale(alStack_19c);
  local_198 = 0x18;
  local_1bc[1] = strlen;
  local_194 = &QMapDataBase::shared_null;
  std::ios::init((streambuf *)local_190);
  std::__ostream_insert<char,std::char_traits<char>>((ostream *)local_1bc,"tid: ",5);
  poVar3 = std::__ostream_insert<char,std::char_traits<char>>
                     ((ostream *)local_1bc,(char *)local_2a4,*(int *)(local_2a4 + -0xc));
  std::__ostream_insert<char,std::char_traits<char>>(poVar3,":",1);
  local_2a0[0] = (QArrayData *)&QMapDataBase::shared_null;
  if (local_1a4 == 0) {
    std::string::assign((string *)local_2a0);
  }
  else if (local_1ac < local_1a4) {
    local_298[0] = (QArrayData *)std::string::_S_construct<char*>(poVar3,local_1a4,&local_2ac,0);
    std::string::swap((string *)local_2a0);
    paVar4 = (allocator *)(local_298[0] + -0xc);
    if (paVar4 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      pQVar12 = local_298[0] + -4;
      DataMemoryBarrier(0xf);
      do {
        iVar13 = *(int *)pQVar12;
        bVar1 = (bool)hasExclusiveAccess(pQVar12);
      } while (!bVar1);
      *(int *)pQVar12 = iVar13 + -1;
      goto LAB_000184b4;
    }
  }
  else {
    local_298[0] = (QArrayData *)std::string::_S_construct<char*>(poVar3,local_1ac,&local_2ac,0);
    std::string::swap((string *)local_2a0);
    paVar4 = (allocator *)(local_298[0] + -0xc);
    if (paVar4 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      pQVar12 = local_298[0] + -4;
      DataMemoryBarrier(0xf);
      do {
        iVar13 = *(int *)pQVar12;
        bVar1 = (bool)hasExclusiveAccess(pQVar12);
      } while (!bVar1);
      *(int *)pQVar12 = iVar13 + -1;
LAB_000184b4:
      DataMemoryBarrier(0xf);
      if (iVar13 < 1) {
        std::string::_Rep::_M_destroy(paVar4);
      }
    }
  }
  logger::LogBuffer::operator<<(aLStack_f8,(string *)local_2a0);
  if ((allocator *)((int)local_2a0[0] + -0xc) !=
      (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    piVar10 = (int *)((int)local_2a0[0] + -4);
    DataMemoryBarrier(0xf);
    do {
      iVar13 = *piVar10;
      bVar1 = (bool)hasExclusiveAccess(piVar10);
    } while (!bVar1);
    *piVar10 = iVar13 + -1;
    DataMemoryBarrier(0xf);
    if (iVar13 < 1) {
      std::string::_Rep::_M_destroy((allocator *)((int)local_2a0[0] + -0xc));
    }
  }
  local_1c4[0] = std::ios_base::~ios_base;
  local_190[0] = logger::LogBuffer::~LogBuffer;
  local_1bc[1] = strlen;
  local_1bc[0] = QObject::disconnectNotify;
  if ((allocator *)(local_194 + -3) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    piVar10 = local_194 + -1;
    DataMemoryBarrier(0xf);
    do {
      iVar13 = *piVar10;
      bVar1 = (bool)hasExclusiveAccess(piVar10);
    } while (!bVar1);
    *piVar10 = iVar13 + -1;
    DataMemoryBarrier(0xf);
    if (iVar13 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_194 + -3));
    }
  }
  local_1bc[1] = std::ostream::_M_insert<unsigned_long>;
  std::locale::~locale(alStack_19c);
  pcVar9 = _strcmp;
  pcVar11 = _operator<<;
  iVar13 = *(int *)(_strcmp + -0xc);
  iVar8 = *(int *)(_operator<< + -0xc);
  *(undefined4 *)((int)local_1c4 + *(int *)(___gxx_personality_v0 + -0xc)) = _swap;
  uVar2 = _createNode;
  local_1bc[0] = pcVar9;
  *(undefined4 *)((int)local_1bc + iVar13) = _clear;
  local_1c4[0] = pcVar11;
  *(undefined4 *)((int)local_1c4 + iVar8) = uVar2;
  local_1c4[1] = (code *)0x0;
  local_190[0] = QObject::childEvent;
  std::ios_base::~ios_base((ios_base *)local_190);
  logger::LogBuffer::operator<<
            (aLStack_f8,
             "void UIFwkTelecoding::write_cfg(const QMap<QString, double>&, const QRect&)");
  if ((allocator *)(local_2a4 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    pQVar12 = local_2a4 + -4;
    DataMemoryBarrier(0xf);
    do {
      iVar13 = *(int *)pQVar12;
      bVar1 = (bool)hasExclusiveAccess(pQVar12);
    } while (!bVar1);
    *(int *)pQVar12 = iVar13 + -1;
    DataMemoryBarrier(0xf);
    if (iVar13 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_2a4 + -0xc));
    }
  }
  logger::LogBuffer::~LogBuffer(aLStack_f8);
  if (*(int *)local_2a8 == 0) {
LAB_00017274:
    QArrayData::deallocate(local_2a8,2,4);
  }
  else if (*(int *)local_2a8 != -1) {
    do {
      iVar13 = *(int *)local_2a8;
      bVar1 = (bool)hasExclusiveAccess(local_2a8);
    } while (!bVar1);
    *(int *)local_2a8 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00017274;
  }
  local_2a0[0] = (QArrayData *)&QArrayData::shared_null;
  QDir::QDir((QDir *)local_298,(QString *)local_2a0);
  iVar13 = QDir::remove((QString *)local_298);
  QDir::~QDir((QDir *)local_298);
  if (*(int *)local_2a0[0] == 0) {
LAB_000172c8:
    QArrayData::deallocate(local_2a0[0],2,4);
  }
  else if (*(int *)local_2a0[0] != -1) {
    do {
      iVar8 = *(int *)local_2a0[0];
      bVar1 = (bool)hasExclusiveAccess(local_2a0[0]);
    } while (!bVar1);
    *(int *)local_2a0[0] = iVar8 + -1;
    if (iVar8 + -1 == 0) goto LAB_000172c8;
  }
  if (iVar13 == 0) {
    uVar2 = logger::qtlogging::QLogger::getInstance();
    local_2a0[0] = (QArrayData *)QString::fromAscii_helper("UITc",4);
    logger::qtlogging::QLogger::log(aLStack_f8,uVar2,(string *)local_2a0,4);
    thread_id::thread_id((thread_id *)local_298);
    pLVar5 = (LogBuffer *)operator<<(aLStack_f8,(thread_id *)local_298);
    pLVar5 = (LogBuffer *)
             logger::LogBuffer::operator<<
                       (pLVar5,
                        "void UIFwkTelecoding::write_cfg(const QMap<QString, double>&, const QRect&)"
                       );
    logger::LogBuffer::operator<<
              (pLVar5,
               "UIFwkTelecoding was not removed. Either it does not exist or it is a directory");
    paVar4 = (allocator *)(local_298[0] + -0xc);
    if (paVar4 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      pQVar12 = local_298[0] + -4;
      DataMemoryBarrier(0xf);
      do {
        iVar13 = *(int *)pQVar12;
        bVar1 = (bool)hasExclusiveAccess(pQVar12);
      } while (!bVar1);
      *(int *)pQVar12 = iVar13 + -1;
      goto LAB_0001875c;
    }
  }
  else {
    uVar2 = logger::qtlogging::QLogger::getInstance();
    local_2a0[0] = (QArrayData *)QString::fromAscii_helper("UITc",4);
    logger::qtlogging::QLogger::log(aLStack_f8,uVar2,(string *)local_2a0,4);
    thread_id::thread_id((thread_id *)local_298);
    pLVar5 = (LogBuffer *)operator<<(aLStack_f8,(thread_id *)local_298);
    pLVar5 = (LogBuffer *)
             logger::LogBuffer::operator<<
                       (pLVar5,
                        "void UIFwkTelecoding::write_cfg(const QMap<QString, double>&, const QRect&)"
                       );
    logger::LogBuffer::operator<<(pLVar5,"UIFwkTelecoding was a file and it was removed");
    paVar4 = (allocator *)(local_298[0] + -0xc);
    if (paVar4 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      pQVar12 = local_298[0] + -4;
      DataMemoryBarrier(0xf);
      do {
        iVar13 = *(int *)pQVar12;
        bVar1 = (bool)hasExclusiveAccess(pQVar12);
      } while (!bVar1);
      *(int *)pQVar12 = iVar13 + -1;
LAB_0001875c:
      DataMemoryBarrier(0xf);
      if (iVar13 < 1) {
        std::string::_Rep::_M_destroy(paVar4);
      }
    }
  }
  logger::LogBuffer::~LogBuffer(aLStack_f8);
  if (*(int *)local_2a0[0] == 0) {
LAB_00017360:
    QArrayData::deallocate(local_2a0[0],2,4);
  }
  else if (*(int *)local_2a0[0] != -1) {
    do {
      iVar13 = *(int *)local_2a0[0];
      bVar1 = (bool)hasExclusiveAccess(local_2a0[0]);
    } while (!bVar1);
    *(int *)local_2a0[0] = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00017360;
  }
  local_2a0[0] = (QArrayData *)&QArrayData::shared_null;
  QDir::QDir((QDir *)local_298,(QString *)local_2a0);
  iVar13 = QDir::mkpath((QString *)local_298);
  QDir::~QDir((QDir *)local_298);
  if (*(int *)local_2a0[0] == 0) {
LAB_000173ac:
    QArrayData::deallocate(local_2a0[0],2,4);
  }
  else if (*(int *)local_2a0[0] != -1) {
    do {
      iVar8 = *(int *)local_2a0[0];
      bVar1 = (bool)hasExclusiveAccess(local_2a0[0]);
    } while (!bVar1);
    *(int *)local_2a0[0] = iVar8 + -1;
    if (iVar8 + -1 == 0) goto LAB_000173ac;
  }
  if (iVar13 == 0) {
    uVar2 = logger::qtlogging::QLogger::getInstance();
    local_2a0[0] = (QArrayData *)QString::fromAscii_helper("UITc",4);
    logger::qtlogging::QLogger::log(aLStack_f8,uVar2,(string *)local_2a0,2);
    thread_id::thread_id((thread_id *)local_298);
    pLVar5 = (LogBuffer *)operator<<(aLStack_f8,(thread_id *)local_298);
    pLVar5 = (LogBuffer *)
             logger::LogBuffer::operator<<
                       (pLVar5,
                        "void UIFwkTelecoding::write_cfg(const QMap<QString, double>&, const QRect&)"
                       );
    logger::LogBuffer::operator<<(pLVar5,"Directory could not be created");
    paVar4 = (allocator *)(local_298[0] + -0xc);
    if (paVar4 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      pQVar12 = local_298[0] + -4;
      DataMemoryBarrier(0xf);
      do {
        iVar13 = *(int *)pQVar12;
        bVar1 = (bool)hasExclusiveAccess(pQVar12);
      } while (!bVar1);
      *(int *)pQVar12 = iVar13 + -1;
LAB_00018e48:
      DataMemoryBarrier(0xf);
      if (iVar13 < 1) {
        std::string::_Rep::_M_destroy(paVar4);
      }
    }
LAB_000185ec:
    logger::LogBuffer::~LogBuffer(aLStack_f8);
    if (*(int *)local_2a0[0] == 0) {
LAB_00018604:
      QArrayData::deallocate(local_2a0[0],2,4);
    }
    else if (*(int *)local_2a0[0] != -1) {
      do {
        iVar13 = *(int *)local_2a0[0];
        bVar1 = (bool)hasExclusiveAccess(local_2a0[0]);
      } while (!bVar1);
      *(int *)local_2a0[0] = iVar13 + -1;
      if (iVar13 + -1 == 0) goto LAB_00018604;
    }
  }
  else {
    uVar2 = logger::qtlogging::QLogger::getInstance();
    local_2a0[0] = (QArrayData *)QString::fromAscii_helper("UITc",4);
    logger::qtlogging::QLogger::log(aLStack_f8,uVar2,(string *)local_2a0,4);
    thread_id::thread_id((thread_id *)local_298);
    pLVar5 = (LogBuffer *)operator<<(aLStack_f8,(thread_id *)local_298);
    pLVar5 = (LogBuffer *)
             logger::LogBuffer::operator<<
                       (pLVar5,
                        "void UIFwkTelecoding::write_cfg(const QMap<QString, double>&, const QRect&)"
                       );
    logger::LogBuffer::operator<<(pLVar5,"Directory is there ");
    if ((allocator *)(local_298[0] + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage)
    {
      pQVar12 = local_298[0] + -4;
      DataMemoryBarrier(0xf);
      do {
        iVar13 = *(int *)pQVar12;
        bVar1 = (bool)hasExclusiveAccess(pQVar12);
      } while (!bVar1);
      *(int *)pQVar12 = iVar13 + -1;
      DataMemoryBarrier(0xf);
      if (iVar13 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_298[0] + -0xc));
      }
    }
    logger::LogBuffer::~LogBuffer(aLStack_f8);
    if (*(int *)local_2a0[0] == 0) {
LAB_00017444:
      QArrayData::deallocate(local_2a0[0],2,4);
    }
    else if (*(int *)local_2a0[0] != -1) {
      do {
        iVar13 = *(int *)local_2a0[0];
        bVar1 = (bool)hasExclusiveAccess(local_2a0[0]);
      } while (!bVar1);
      *(int *)local_2a0[0] = iVar13 + -1;
      if (iVar13 + -1 == 0) goto LAB_00017444;
    }
    QString::toUtf8_helper((QString *)local_298);
    std::string::string((string *)local_2a0,(char *)(local_298[0] + *(int *)(local_298[0] + 0xc)),
                        *(uint *)(local_298[0] + 4),(allocator *)&local_2a4);
    if (*(int *)local_298[0] == 0) {
LAB_00017490:
      QArrayData::deallocate(local_298[0],1,4);
    }
    else if (*(int *)local_298[0] != -1) {
      do {
        iVar13 = *(int *)local_298[0];
        bVar1 = (bool)hasExclusiveAccess(local_298[0]);
      } while (!bVar1);
      *(int *)local_298[0] = iVar13 + -1;
      if (iVar13 + -1 == 0) goto LAB_00017490;
    }
    iVar13 = open((char *)local_2a0[0],0);
    if ((allocator *)(local_2a0[0] + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage)
    {
      pQVar12 = local_2a0[0] + -4;
      DataMemoryBarrier(0xf);
      do {
        iVar8 = *(int *)pQVar12;
        bVar1 = (bool)hasExclusiveAccess(pQVar12);
      } while (!bVar1);
      *(int *)pQVar12 = iVar8 + -1;
      DataMemoryBarrier(0xf);
      if (iVar8 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_2a0[0] + -0xc));
      }
    }
    if (iVar13 == -1) {
      uVar2 = logger::qtlogging::QLogger::getInstance();
      local_2a0[0] = (QArrayData *)QString::fromAscii_helper("UITc",4);
      logger::qtlogging::QLogger::log(aLStack_f8,uVar2,(string *)local_2a0,2);
      thread_id::thread_id((thread_id *)local_298);
      pLVar5 = (LogBuffer *)operator<<(aLStack_f8,(thread_id *)local_298);
      logger::LogBuffer::operator<<(pLVar5,"Directory could not be opened to be synced");
      paVar4 = (allocator *)(local_298[0] + -0xc);
      if (paVar4 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        pQVar12 = local_298[0] + -4;
        DataMemoryBarrier(0xf);
        do {
          iVar13 = *(int *)pQVar12;
          bVar1 = (bool)hasExclusiveAccess(pQVar12);
        } while (!bVar1);
        *(int *)pQVar12 = iVar13 + -1;
        goto LAB_00018e48;
      }
      goto LAB_000185ec;
    }
    fsync(iVar13);
    close(iVar13);
  }
  QFile::QFile((QFile *)local_2a0,(QString *)&DAT_00027ee4);
  iVar13 = QFile::open((string *)local_2a0,3);
  if (iVar13 == 0) {
    uVar2 = logger::qtlogging::QLogger::getInstance();
    local_2a4 = (QArrayData *)QString::fromAscii_helper("UITc",4);
    logger::qtlogging::QLogger::log(aLStack_f8,uVar2,&local_2a4,2);
    thread_id::thread_id((thread_id *)local_298);
    pLVar5 = (LogBuffer *)operator<<(aLStack_f8,(thread_id *)local_298);
    pLVar5 = (LogBuffer *)
             logger::LogBuffer::operator<<
                       (pLVar5,
                        "void UIFwkTelecoding::write_cfg(const QMap<QString, double>&, const QRect&)"
                       );
    logger::LogBuffer::operator<<(pLVar5,"Error writing cfg file !");
    if ((allocator *)(local_298[0] + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage)
    {
      pQVar12 = local_298[0] + -4;
      DataMemoryBarrier(0xf);
      do {
        iVar13 = *(int *)pQVar12;
        bVar1 = (bool)hasExclusiveAccess(pQVar12);
      } while (!bVar1);
      *(int *)pQVar12 = iVar13 + -1;
      DataMemoryBarrier(0xf);
      if (iVar13 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_298[0] + -0xc));
      }
    }
    logger::LogBuffer::~LogBuffer(aLStack_f8);
    if (*(int *)local_2a4 != 0) {
      if (*(int *)local_2a4 == -1) goto LAB_0001855c;
      do {
        iVar13 = *(int *)local_2a4;
        bVar1 = (bool)hasExclusiveAccess(local_2a4);
      } while (!bVar1);
      *(int *)local_2a4 = iVar13 + -1;
      if (iVar13 + -1 != 0) goto LAB_0001855c;
    }
    QArrayData::deallocate(local_2a4,2,4);
    goto LAB_0001855c;
  }
  QTextStream::QTextStream((QTextStream *)local_298,(QIODevice *)local_2a0);
  lVar16 = QFile::size();
  if (lVar16 != 0) {
    uVar2 = logger::qtlogging::QLogger::getInstance();
    local_2a4 = (QArrayData *)QString::fromAscii_helper("UITc",4);
    logger::qtlogging::QLogger::log(aLStack_290,uVar2,&local_2a4,4);
    thread_id::thread_id((thread_id *)&local_30c);
    pLVar5 = (LogBuffer *)operator<<(aLStack_290,(thread_id *)&local_30c);
    pLVar5 = (LogBuffer *)
             logger::LogBuffer::operator<<
                       (pLVar5,
                        "void UIFwkTelecoding::write_cfg(const QMap<QString, double>&, const QRect&)"
                       );
    QTextStream::readAll();
    QString::toUtf8_helper((QString *)&local_2c8);
    std::string::string((string *)&local_2cc,(char *)(local_2c8 + *(int *)(local_2c8 + 0xc)),
                        *(uint *)(local_2c8 + 4),aaStack_318);
    if (*(int *)local_2c8 == 0) {
LAB_00018b6c:
      QArrayData::deallocate(local_2c8,1,4);
    }
    else if (*(int *)local_2c8 != -1) {
      do {
        iVar13 = *(int *)local_2c8;
        bVar1 = (bool)hasExclusiveAccess(local_2c8);
      } while (!bVar1);
      *(int *)local_2c8 = iVar13 + -1;
      if (iVar13 + -1 == 0) goto LAB_00018b6c;
    }
    logger::LogBuffer::operator<<(pLVar5,(string *)&local_2cc);
    if ((allocator *)(local_2cc + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      pQVar12 = local_2cc + -4;
      DataMemoryBarrier(0xf);
      do {
        iVar13 = *(int *)pQVar12;
        bVar1 = (bool)hasExclusiveAccess(pQVar12);
      } while (!bVar1);
      *(int *)pQVar12 = iVar13 + -1;
      DataMemoryBarrier(0xf);
      if (iVar13 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_2cc + -0xc));
      }
    }
    if (*(int *)local_308 == 0) {
LAB_00017614:
      QArrayData::deallocate(local_308,2,4);
    }
    else if (*(int *)local_308 != -1) {
      do {
        iVar13 = *(int *)local_308;
        bVar1 = (bool)hasExclusiveAccess(local_308);
      } while (!bVar1);
      *(int *)local_308 = iVar13 + -1;
      if (iVar13 + -1 == 0) goto LAB_00017614;
    }
    if ((allocator *)(local_30c + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar10 = (int *)(local_30c + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar13 = *piVar10;
        bVar1 = (bool)hasExclusiveAccess(piVar10);
      } while (!bVar1);
      *piVar10 = iVar13 + -1;
      DataMemoryBarrier(0xf);
      if (iVar13 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_30c + -0xc));
      }
    }
    logger::LogBuffer::~LogBuffer(aLStack_290);
    if (*(int *)local_2a4 == 0) {
LAB_00017648:
      QArrayData::deallocate(local_2a4,2,4);
      uVar2 = extraout_r1_00;
    }
    else {
      uVar2 = extraout_r1;
      if (*(int *)local_2a4 != -1) {
        do {
          iVar13 = *(int *)local_2a4;
          bVar1 = (bool)hasExclusiveAccess(local_2a4);
        } while (!bVar1);
        *(int *)local_2a4 = iVar13 + -1;
        if (iVar13 + -1 == 0) goto LAB_00017648;
      }
    }
    QFile::resize(CONCAT44(uVar2,(string *)local_2a0));
    QTextStream::reset();
  }
  local_2cc = (QArrayData *)QString::fromAscii_helper("[",1);
  pQVar6 = (QString *)QString::append((QString *)&local_2cc);
  QString::fromUtf8_helper((char *)&local_2c4,0x1eba4);
  pQVar6 = (QString *)QString::append(pQVar6);
  if (*(int *)local_2c4 == 0) {
LAB_000176d8:
    QArrayData::deallocate(local_2c4,2,4);
  }
  else if (*(int *)local_2c4 != -1) {
    do {
      iVar13 = *(int *)local_2c4;
      bVar1 = (bool)hasExclusiveAccess(local_2c4);
    } while (!bVar1);
    *(int *)local_2c4 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_000176d8;
  }
  pQVar7 = (QTextStream *)QTextStream::operator<<((QTextStream *)local_298,pQVar6);
  pQVar7 = (QTextStream *)endl(pQVar7);
  local_2c8 = DAT_00027ef0;
  if (1 < *(int *)DAT_00027ef0 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(DAT_00027ef0);
    } while (!bVar1);
    *(int *)DAT_00027ef0 = *(int *)DAT_00027ef0 + 1;
  }
  QString::fromUtf8_helper((char *)&local_2c0,0x1eba8);
  uVar2 = QString::append((QString *)&local_2c8);
  if (*(int *)local_2c0 == 0) {
LAB_00017778:
    QArrayData::deallocate(local_2c0,2,4);
  }
  else if (*(int *)local_2c0 != -1) {
    do {
      iVar13 = *(int *)local_2c0;
      bVar1 = (bool)hasExclusiveAccess(local_2c0);
    } while (!bVar1);
    *(int *)local_2c0 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00017778;
  }
  QString::arg(&local_304,uVar2,&DAT_00027f08,0);
  pQVar7 = (QTextStream *)QTextStream::operator<<(pQVar7,(QString *)&local_304);
  pQVar7 = (QTextStream *)endl(pQVar7);
  local_2c4 = DAT_00027ef4;
  if (1 < *(int *)DAT_00027ef4 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(DAT_00027ef4);
    } while (!bVar1);
    *(int *)DAT_00027ef4 = *(int *)DAT_00027ef4 + 1;
  }
  QString::fromUtf8_helper((char *)&local_2bc,0x1ebb0);
  uVar2 = QString::append((QString *)&local_2c4);
  if (*(int *)local_2bc == 0) {
LAB_00017830:
    QArrayData::deallocate(local_2bc,2,4);
  }
  else if (*(int *)local_2bc != -1) {
    do {
      iVar13 = *(int *)local_2bc;
      bVar1 = (bool)hasExclusiveAccess(local_2bc);
    } while (!bVar1);
    *(int *)local_2bc = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00017830;
  }
  local_2c0 = (QArrayData *)QString::fromAscii_helper("x",1);
  iVar13 = QMapData<QString,double>::findNode
                     (*(QMapData<QString,double> **)param_1,(QString *)&local_2c0);
  if (iVar13 == 0) {
    uVar14 = 0;
  }
  else {
    uVar14 = (undefined4)*(undefined8 *)(iVar13 + 0x10);
  }
  QString::arg(uVar14,&local_300,uVar2,0,0x67);
  local_2bc = (QArrayData *)QString::fromAscii_helper("y",1);
  iVar13 = QMapData<QString,double>::findNode
                     (*(QMapData<QString,double> **)param_1,(QString *)&local_2bc);
  if (iVar13 == 0) {
    uVar2 = 0;
  }
  else {
    uVar2 = (undefined4)*(undefined8 *)(iVar13 + 0x10);
  }
  QString::arg(uVar2,(QString *)&local_2fc,&local_300,0,0x67);
  pQVar7 = (QTextStream *)QTextStream::operator<<(pQVar7,(QString *)&local_2fc);
  pQVar7 = (QTextStream *)endl(pQVar7);
  local_2b0 = DAT_00027ef8;
  if (1 < *(int *)DAT_00027ef8 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(DAT_00027ef8);
    } while (!bVar1);
    *(int *)DAT_00027ef8 = *(int *)DAT_00027ef8 + 1;
  }
  QString::fromUtf8_helper((char *)&local_2b8,0x1ebc8);
  uVar2 = QString::append((QString *)&local_2b0);
  if (*(int *)local_2b8 == 0) {
LAB_00017984:
    QArrayData::deallocate(local_2b8,2,4);
  }
  else if (*(int *)local_2b8 != -1) {
    do {
      iVar13 = *(int *)local_2b8;
      bVar1 = (bool)hasExclusiveAccess(local_2b8);
    } while (!bVar1);
    *(int *)local_2b8 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00017984;
  }
  local_2ac = (QArrayData *)QString::fromAscii_helper("w",1);
  iVar13 = QMapData<QString,double>::findNode
                     (*(QMapData<QString,double> **)param_1,(QString *)&local_2ac);
  if (iVar13 == 0) {
    uVar14 = 0;
  }
  else {
    uVar14 = (undefined4)*(undefined8 *)(iVar13 + 0x10);
  }
  QString::arg(uVar14,(QString *)&local_2f8,uVar2,0,0x67);
  pQVar7 = (QTextStream *)QTextStream::operator<<(pQVar7,(QString *)&local_2f8);
  pQVar7 = (QTextStream *)endl(pQVar7);
  local_2a8 = DAT_00027efc;
  if (1 < *(int *)DAT_00027efc + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(DAT_00027efc);
    } while (!bVar1);
    *(int *)DAT_00027efc = *(int *)DAT_00027efc + 1;
  }
  QString::fromUtf8_helper((char *)&local_2b4,0x1ebc8);
  uVar2 = QString::append((QString *)&local_2a8);
  if (*(int *)local_2b4 == 0) {
LAB_00017a74:
    QArrayData::deallocate(local_2b4,2,4);
  }
  else if (*(int *)local_2b4 != -1) {
    do {
      iVar13 = *(int *)local_2b4;
      bVar1 = (bool)hasExclusiveAccess(local_2b4);
    } while (!bVar1);
    *(int *)local_2b4 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00017a74;
  }
  local_2a4 = (QArrayData *)QString::fromAscii_helper("h",1);
  iVar13 = QMapData<QString,double>::findNode
                     (*(QMapData<QString,double> **)param_1,(QString *)&local_2a4);
  if (iVar13 == 0) {
    uVar14 = 0;
  }
  else {
    uVar14 = (undefined4)*(undefined8 *)(iVar13 + 0x10);
  }
  QString::arg(uVar14,(QString *)&local_2f4,uVar2,0,0x67);
  pQVar7 = (QTextStream *)QTextStream::operator<<(pQVar7,(QString *)&local_2f4);
  endl(pQVar7);
  if (*(int *)local_2f4 == 0) {
LAB_00017af8:
    QArrayData::deallocate(local_2f4,2,4);
  }
  else if (*(int *)local_2f4 != -1) {
    do {
      iVar13 = *(int *)local_2f4;
      bVar1 = (bool)hasExclusiveAccess(local_2f4);
    } while (!bVar1);
    *(int *)local_2f4 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00017af8;
  }
  if (*(int *)local_2a4 == 0) {
LAB_00017b14:
    QArrayData::deallocate(local_2a4,2,4);
  }
  else if (*(int *)local_2a4 != -1) {
    do {
      iVar13 = *(int *)local_2a4;
      bVar1 = (bool)hasExclusiveAccess(local_2a4);
    } while (!bVar1);
    *(int *)local_2a4 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00017b14;
  }
  if (*(int *)local_2a8 == 0) {
LAB_00017b30:
    QArrayData::deallocate(local_2a8,2,4);
  }
  else if (*(int *)local_2a8 != -1) {
    do {
      iVar13 = *(int *)local_2a8;
      bVar1 = (bool)hasExclusiveAccess(local_2a8);
    } while (!bVar1);
    *(int *)local_2a8 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00017b30;
  }
  if (*(int *)local_2f8 == 0) {
LAB_00017b4c:
    QArrayData::deallocate(local_2f8,2,4);
  }
  else if (*(int *)local_2f8 != -1) {
    do {
      iVar13 = *(int *)local_2f8;
      bVar1 = (bool)hasExclusiveAccess(local_2f8);
    } while (!bVar1);
    *(int *)local_2f8 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00017b4c;
  }
  if (*(int *)local_2ac == 0) {
LAB_00017b68:
    QArrayData::deallocate(local_2ac,2,4);
  }
  else if (*(int *)local_2ac != -1) {
    do {
      iVar13 = *(int *)local_2ac;
      bVar1 = (bool)hasExclusiveAccess(local_2ac);
    } while (!bVar1);
    *(int *)local_2ac = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00017b68;
  }
  if (*(int *)local_2b0 == 0) {
LAB_00017b84:
    QArrayData::deallocate(local_2b0,2,4);
  }
  else if (*(int *)local_2b0 != -1) {
    do {
      iVar13 = *(int *)local_2b0;
      bVar1 = (bool)hasExclusiveAccess(local_2b0);
    } while (!bVar1);
    *(int *)local_2b0 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00017b84;
  }
  if (*(int *)local_2fc == 0) {
LAB_00017ba0:
    QArrayData::deallocate(local_2fc,2,4);
  }
  else if (*(int *)local_2fc != -1) {
    do {
      iVar13 = *(int *)local_2fc;
      bVar1 = (bool)hasExclusiveAccess(local_2fc);
    } while (!bVar1);
    *(int *)local_2fc = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00017ba0;
  }
  if (*(int *)local_2bc == 0) {
LAB_00017bbc:
    QArrayData::deallocate(local_2bc,2,4);
  }
  else if (*(int *)local_2bc != -1) {
    do {
      iVar13 = *(int *)local_2bc;
      bVar1 = (bool)hasExclusiveAccess(local_2bc);
    } while (!bVar1);
    *(int *)local_2bc = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00017bbc;
  }
  if (*(int *)local_300 == 0) {
LAB_00017bd8:
    QArrayData::deallocate(local_300,2,4);
  }
  else if (*(int *)local_300 != -1) {
    do {
      iVar13 = *(int *)local_300;
      bVar1 = (bool)hasExclusiveAccess(local_300);
    } while (!bVar1);
    *(int *)local_300 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00017bd8;
  }
  if (*(int *)local_2c0 == 0) {
LAB_00017bf4:
    QArrayData::deallocate(local_2c0,2,4);
  }
  else if (*(int *)local_2c0 != -1) {
    do {
      iVar13 = *(int *)local_2c0;
      bVar1 = (bool)hasExclusiveAccess(local_2c0);
    } while (!bVar1);
    *(int *)local_2c0 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00017bf4;
  }
  if (*(int *)local_2c4 == 0) {
LAB_00017c10:
    QArrayData::deallocate(local_2c4,2,4);
  }
  else if (*(int *)local_2c4 != -1) {
    do {
      iVar13 = *(int *)local_2c4;
      bVar1 = (bool)hasExclusiveAccess(local_2c4);
    } while (!bVar1);
    *(int *)local_2c4 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00017c10;
  }
  if (*(int *)local_304 == 0) {
LAB_00017c2c:
    QArrayData::deallocate(local_304,2,4);
  }
  else if (*(int *)local_304 != -1) {
    do {
      iVar13 = *(int *)local_304;
      bVar1 = (bool)hasExclusiveAccess(local_304);
    } while (!bVar1);
    *(int *)local_304 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00017c2c;
  }
  if (*(int *)local_2c8 == 0) {
LAB_00017d14:
    QArrayData::deallocate(local_2c8,2,4);
  }
  else if (*(int *)local_2c8 != -1) {
    do {
      iVar13 = *(int *)local_2c8;
      bVar1 = (bool)hasExclusiveAccess(local_2c8);
    } while (!bVar1);
    *(int *)local_2c8 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00017d14;
  }
  if (*(int *)local_2cc == 0) {
LAB_00017d30:
    QArrayData::deallocate(local_2cc,2,4);
  }
  else if (*(int *)local_2cc != -1) {
    do {
      iVar13 = *(int *)local_2cc;
      bVar1 = (bool)hasExclusiveAccess(local_2cc);
    } while (!bVar1);
    *(int *)local_2cc = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00017d30;
  }
  if ((((*(int *)param_2 != 0) || (*(int *)(param_2 + 8) != -1)) || (*(int *)(param_2 + 4) != 0)) ||
     (*(int *)(param_2 + 0xc) != -1)) {
    local_2a4 = DAT_00027f00;
    if (1 < *(int *)DAT_00027f00 + 1U) {
      do {
        bVar1 = (bool)hasExclusiveAccess(DAT_00027f00);
      } while (!bVar1);
      *(int *)DAT_00027f00 = *(int *)DAT_00027f00 + 1;
    }
    QString::fromUtf8_helper((char *)&local_2b0,0x1ebd4);
    uVar2 = QString::append((QString *)&local_2a4);
    if (*(int *)local_2b0 == 0) {
LAB_00018b80:
      QArrayData::deallocate(local_2b0,2,4);
    }
    else if (*(int *)local_2b0 != -1) {
      do {
        iVar13 = *(int *)local_2b0;
        bVar1 = (bool)hasExclusiveAccess(local_2b0);
      } while (!bVar1);
      *(int *)local_2b0 = iVar13 + -1;
      if (iVar13 + -1 == 0) goto LAB_00018b80;
    }
    QString::arg(&local_2f0,uVar2,*(int *)param_2,*(int *)param_2 >> 0x1f);
    QString::arg(&local_2ec,&local_2f0,*(int *)(param_2 + 4),*(int *)(param_2 + 4) >> 0x1f);
    iVar13 = (*(int *)(param_2 + 8) - *(int *)param_2) + 1;
    QString::arg(&local_2e8,&local_2ec,iVar13,iVar13 >> 0x1f);
    iVar13 = (*(int *)(param_2 + 0xc) - *(int *)(param_2 + 4)) + 1;
    QString::arg((QString *)&local_2e4,&local_2e8,iVar13,iVar13 >> 0x1f);
    pQVar7 = (QTextStream *)QTextStream::operator<<((QTextStream *)local_298,(QString *)&local_2e4);
    endl(pQVar7);
    if (*(int *)local_2e4 == 0) {
LAB_00017ee0:
      QArrayData::deallocate(local_2e4,2,4);
    }
    else if (*(int *)local_2e4 != -1) {
      do {
        iVar13 = *(int *)local_2e4;
        bVar1 = (bool)hasExclusiveAccess(local_2e4);
      } while (!bVar1);
      *(int *)local_2e4 = iVar13 + -1;
      if (iVar13 + -1 == 0) goto LAB_00017ee0;
    }
    if (*(int *)local_2e8 == 0) {
LAB_00017efc:
      QArrayData::deallocate(local_2e8,2,4);
    }
    else if (*(int *)local_2e8 != -1) {
      do {
        iVar13 = *(int *)local_2e8;
        bVar1 = (bool)hasExclusiveAccess(local_2e8);
      } while (!bVar1);
      *(int *)local_2e8 = iVar13 + -1;
      if (iVar13 + -1 == 0) goto LAB_00017efc;
    }
    if (*(int *)local_2ec == 0) {
LAB_00017f18:
      QArrayData::deallocate(local_2ec,2,4);
    }
    else if (*(int *)local_2ec != -1) {
      do {
        iVar13 = *(int *)local_2ec;
        bVar1 = (bool)hasExclusiveAccess(local_2ec);
      } while (!bVar1);
      *(int *)local_2ec = iVar13 + -1;
      if (iVar13 + -1 == 0) goto LAB_00017f18;
    }
    if (*(int *)local_2f0 == 0) {
LAB_00017f34:
      QArrayData::deallocate(local_2f0,2,4);
    }
    else if (*(int *)local_2f0 != -1) {
      do {
        iVar13 = *(int *)local_2f0;
        bVar1 = (bool)hasExclusiveAccess(local_2f0);
      } while (!bVar1);
      *(int *)local_2f0 = iVar13 + -1;
      if (iVar13 + -1 == 0) goto LAB_00017f34;
    }
    if (*(int *)local_2a4 == 0) {
LAB_00017f50:
      QArrayData::deallocate(local_2a4,2,4);
    }
    else if (*(int *)local_2a4 != -1) {
      do {
        iVar13 = *(int *)local_2a4;
        bVar1 = (bool)hasExclusiveAccess(local_2a4);
      } while (!bVar1);
      *(int *)local_2a4 = iVar13 + -1;
      if (iVar13 + -1 == 0) goto LAB_00017f50;
    }
  }
  uVar2 = logger::qtlogging::QLogger::getInstance();
  local_2c4 = (QArrayData *)QString::fromAscii_helper("UITc",4);
  logger::qtlogging::QLogger::log(local_1c4,uVar2,&local_2c4,4);
  thread_id::thread_id((thread_id *)&local_2e0);
  pLVar5 = (LogBuffer *)operator<<((LogBuffer *)local_1c4,(thread_id *)&local_2e0);
  pLVar5 = (LogBuffer *)
           logger::LogBuffer::operator<<
                     (pLVar5,
                      "void UIFwkTelecoding::write_cfg(const QMap<QString, double>&, const QRect&)")
  ;
  pLVar5 = (LogBuffer *)logger::LogBuffer::operator<<(pLVar5,"Offsets to write: x:");
  local_2c0 = (QArrayData *)QString::fromAscii_helper("x",1);
  iVar13 = QMapData<QString,double>::findNode
                     (*(QMapData<QString,double> **)param_1,(QString *)&local_2c0);
  if (iVar13 == 0) {
    dVar15 = 0.0;
  }
  else {
    dVar15 = *(double *)(iVar13 + 0x10);
  }
  pLVar5 = (LogBuffer *)logger::LogBuffer::operator<<(pLVar5,dVar15);
  pLVar5 = (LogBuffer *)logger::LogBuffer::operator<<(pLVar5,",y: ");
  local_2bc = (QArrayData *)QString::fromAscii_helper("y",1);
  iVar13 = QMapData<QString,double>::findNode
                     (*(QMapData<QString,double> **)param_1,(QString *)&local_2bc);
  if (iVar13 == 0) {
    dVar15 = 0.0;
  }
  else {
    dVar15 = *(double *)(iVar13 + 0x10);
  }
  pLVar5 = (LogBuffer *)logger::LogBuffer::operator<<(pLVar5,dVar15);
  pLVar5 = (LogBuffer *)logger::LogBuffer::operator<<(pLVar5,",width scale factor: ");
  local_2b8 = (QArrayData *)QString::fromAscii_helper("w",1);
  iVar13 = QMapData<QString,double>::findNode
                     (*(QMapData<QString,double> **)param_1,(QString *)&local_2b8);
  if (iVar13 == 0) {
    dVar15 = 0.0;
  }
  else {
    dVar15 = *(double *)(iVar13 + 0x10);
  }
  pLVar5 = (LogBuffer *)logger::LogBuffer::operator<<(pLVar5,dVar15);
  pLVar5 = (LogBuffer *)logger::LogBuffer::operator<<(pLVar5,",height scale factor:");
  local_2b4 = (QArrayData *)QString::fromAscii_helper("h",1);
  iVar13 = QMapData<QString,double>::findNode
                     (*(QMapData<QString,double> **)param_1,(QString *)&local_2b4);
  if (iVar13 == 0) {
    dVar15 = 0.0;
  }
  else {
    dVar15 = *(double *)(iVar13 + 0x10);
  }
  pLVar5 = (LogBuffer *)logger::LogBuffer::operator<<(pLVar5,dVar15);
  local_2b0 = DAT_00027f00;
  if (1 < *(int *)DAT_00027f00 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(DAT_00027f00);
    } while (!bVar1);
    *(int *)DAT_00027f00 = *(int *)DAT_00027f00 + 1;
  }
  QString::fromUtf8_helper((char *)&local_2ac,0x1ebd4);
  uVar2 = QString::append((QString *)&local_2b0);
  if (*(int *)local_2ac == 0) {
LAB_0001813c:
    QArrayData::deallocate(local_2ac,2,4);
  }
  else if (*(int *)local_2ac != -1) {
    do {
      iVar13 = *(int *)local_2ac;
      bVar1 = (bool)hasExclusiveAccess(local_2ac);
    } while (!bVar1);
    *(int *)local_2ac = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_0001813c;
  }
  QString::arg(&local_2dc,uVar2,*(int *)param_2,*(int *)param_2 >> 0x1f);
  QString::arg(&local_2d8,&local_2dc,*(int *)(param_2 + 4),*(int *)(param_2 + 4) >> 0x1f);
  iVar13 = (*(int *)(param_2 + 8) - *(int *)param_2) + 1;
  QString::arg(&local_2d4,&local_2d8,iVar13,iVar13 >> 0x1f);
  iVar13 = (*(int *)(param_2 + 0xc) - *(int *)(param_2 + 4)) + 1;
  QString::arg(&local_2d0,&local_2d4,iVar13,iVar13 >> 0x1f);
  QString::toUtf8_helper((QString *)&local_2a4);
  std::string::string((string *)&local_2a8,(char *)(local_2a4 + *(int *)(local_2a4 + 0xc)),
                      *(uint *)(local_2a4 + 4),aaStack_310);
  if (*(int *)local_2a4 == 0) {
LAB_0001825c:
    QArrayData::deallocate(local_2a4,1,4);
  }
  else if (*(int *)local_2a4 != -1) {
    do {
      iVar13 = *(int *)local_2a4;
      bVar1 = (bool)hasExclusiveAccess(local_2a4);
    } while (!bVar1);
    *(int *)local_2a4 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_0001825c;
  }
  logger::LogBuffer::operator<<(pLVar5,(string *)&local_2a8);
  if ((allocator *)(local_2a8 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    pQVar12 = local_2a8 + -4;
    DataMemoryBarrier(0xf);
    do {
      iVar13 = *(int *)pQVar12;
      bVar1 = (bool)hasExclusiveAccess(pQVar12);
    } while (!bVar1);
    *(int *)pQVar12 = iVar13 + -1;
    DataMemoryBarrier(0xf);
    if (iVar13 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_2a8 + -0xc));
    }
  }
  if (*(int *)local_2d0 == 0) {
LAB_00018294:
    QArrayData::deallocate(local_2d0,2,4);
  }
  else if (*(int *)local_2d0 != -1) {
    do {
      iVar13 = *(int *)local_2d0;
      bVar1 = (bool)hasExclusiveAccess(local_2d0);
    } while (!bVar1);
    *(int *)local_2d0 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00018294;
  }
  if (*(int *)local_2d4 == 0) {
LAB_000182b0:
    QArrayData::deallocate(local_2d4,2,4);
  }
  else if (*(int *)local_2d4 != -1) {
    do {
      iVar13 = *(int *)local_2d4;
      bVar1 = (bool)hasExclusiveAccess(local_2d4);
    } while (!bVar1);
    *(int *)local_2d4 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_000182b0;
  }
  if (*(int *)local_2d8 == 0) {
LAB_000182cc:
    QArrayData::deallocate(local_2d8,2,4);
  }
  else if (*(int *)local_2d8 != -1) {
    do {
      iVar13 = *(int *)local_2d8;
      bVar1 = (bool)hasExclusiveAccess(local_2d8);
    } while (!bVar1);
    *(int *)local_2d8 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_000182cc;
  }
  if (*(int *)local_2dc == 0) {
LAB_000182e8:
    QArrayData::deallocate(local_2dc,2,4);
  }
  else if (*(int *)local_2dc != -1) {
    do {
      iVar13 = *(int *)local_2dc;
      bVar1 = (bool)hasExclusiveAccess(local_2dc);
    } while (!bVar1);
    *(int *)local_2dc = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_000182e8;
  }
  if (*(int *)local_2b0 == 0) {
LAB_00018304:
    QArrayData::deallocate(local_2b0,2,4);
  }
  else if (*(int *)local_2b0 != -1) {
    do {
      iVar13 = *(int *)local_2b0;
      bVar1 = (bool)hasExclusiveAccess(local_2b0);
    } while (!bVar1);
    *(int *)local_2b0 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00018304;
  }
  if (*(int *)local_2b4 == 0) {
LAB_00018320:
    QArrayData::deallocate(local_2b4,2,4);
  }
  else if (*(int *)local_2b4 != -1) {
    do {
      iVar13 = *(int *)local_2b4;
      bVar1 = (bool)hasExclusiveAccess(local_2b4);
    } while (!bVar1);
    *(int *)local_2b4 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00018320;
  }
  if (*(int *)local_2b8 == 0) {
LAB_0001833c:
    QArrayData::deallocate(local_2b8,2,4);
  }
  else if (*(int *)local_2b8 != -1) {
    do {
      iVar13 = *(int *)local_2b8;
      bVar1 = (bool)hasExclusiveAccess(local_2b8);
    } while (!bVar1);
    *(int *)local_2b8 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_0001833c;
  }
  if (*(int *)local_2bc == 0) {
LAB_00018358:
    QArrayData::deallocate(local_2bc,2,4);
  }
  else if (*(int *)local_2bc != -1) {
    do {
      iVar13 = *(int *)local_2bc;
      bVar1 = (bool)hasExclusiveAccess(local_2bc);
    } while (!bVar1);
    *(int *)local_2bc = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00018358;
  }
  if (*(int *)local_2c0 == 0) {
LAB_00018374:
    QArrayData::deallocate(local_2c0,2,4);
  }
  else if (*(int *)local_2c0 != -1) {
    do {
      iVar13 = *(int *)local_2c0;
      bVar1 = (bool)hasExclusiveAccess(local_2c0);
    } while (!bVar1);
    *(int *)local_2c0 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00018374;
  }
  if ((allocator *)(local_2e0 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    piVar10 = (int *)(local_2e0 + -4);
    DataMemoryBarrier(0xf);
    do {
      iVar13 = *piVar10;
      bVar1 = (bool)hasExclusiveAccess(piVar10);
    } while (!bVar1);
    *piVar10 = iVar13 + -1;
    DataMemoryBarrier(0xf);
    if (iVar13 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_2e0 + -0xc));
    }
  }
  logger::LogBuffer::~LogBuffer((LogBuffer *)local_1c4);
  if (*(int *)local_2c4 == 0) {
LAB_00018408:
    QArrayData::deallocate(local_2c4,2,4);
  }
  else if (*(int *)local_2c4 != -1) {
    do {
      iVar13 = *(int *)local_2c4;
      bVar1 = (bool)hasExclusiveAccess(local_2c4);
    } while (!bVar1);
    *(int *)local_2c4 = iVar13 + -1;
    if (iVar13 + -1 == 0) goto LAB_00018408;
  }
  QTextStream::flush();
  QFileDevice::flush();
  iVar13 = QFileDevice::handle();
  fsync(iVar13);
  QFileDevice::close();
  QTextStream::~QTextStream((QTextStream *)local_298);
LAB_0001855c:
  QFile::~QFile((QFile *)local_2a0);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== InstallCodingData @ 000197fc size=10080

/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x0001a178 */
/* WARNING: Restarted to delay deadcode elimination for space: register */

void InstallCodingData(int param_1,int param_2)

{
  bool bVar1;
  int iVar2;
  undefined4 uVar3;
  LogBuffer *pLVar4;
  allocator *paVar5;
  ostream *poVar6;
  undefined4 *puVar7;
  QMapData<QString,double> *pQVar8;
  undefined4 *puVar9;
  _Rb_tree_node *extraout_r1;
  _Rb_tree_node *p_Var10;
  int *piVar11;
  undefined4 uVar12;
  locale *plVar13;
  _Rb_tree_node *p_Var14;
  _Rb_tree_node *p_Var15;
  undefined *puVar16;
  QArrayData *pQVar17;
  _Rb_tree_node *p_Var18;
  undefined *puVar19;
  undefined *puVar20;
  _Rb_tree_node *p_Var21;
  QArrayData *pQVar22;
  ostream *poVar23;
  QArrayData *pQVar24;
  undefined *puVar25;
  undefined *puVar26;
  QArrayData *pQVar27;
  _Rb_tree_node *p_Var28;
  char *__s1;
  int iVar29;
  QArrayData *pQVar30;
  QMapData<QString,double> *pQVar31;
  QMapData<QString,double> *pQVar32;
  locale *plVar33;
  undefined *puVar34;
  allocator *paVar35;
  undefined **ppuVar36;
  int iVar37;
  undefined *puVar38;
  uint uVar39;
  _Rb_tree_node *local_770;
  QArrayData **local_76c;
  stringstream *local_768;
  QString *local_74c;
  int local_720;
  uint local_718;
  int local_6f0;
  int local_6ec;
  allocator *local_6e8;
  QMapData<QString,double> *local_6e4;
  QString aQStack_6e0 [4];
  int local_6dc;
  QString aQStack_6d8 [4];
  QString aQStack_6d4 [4];
  QString aQStack_6d0 [4];
  QString aQStack_6cc [4];
  QArrayData *local_6c8;
  QArrayData *local_6c4;
  int local_6c0;
  int local_6bc;
  int local_6b8;
  locale **local_6b4;
  locale **local_6b0;
  allocator *local_6ac;
  allocator *local_6a8;
  QArrayData *local_6a4;
  int local_6a0;
  QArrayData *local_69c;
  locale *local_698;
  _Rb_tree<char_const*,std::pair<char_const*const,int(*)()>,std::_Select1st<std::pair<char_const*const,int(*)()>>,std::less<char_const*>,std::allocator<std::pair<char_const*const,int(*)()>>>
  a_Stack_694 [4];
  undefined4 local_690;
  _Rb_tree_node *local_68c;
  _Rb_tree_node *local_688;
  _Rb_tree_node *local_684;
  undefined4 local_680;
  undefined *local_67c;
  undefined4 local_678;
  undefined *local_674 [4];
  uint local_664;
  undefined4 local_660;
  uint local_65c;
  undefined4 local_658;
  locale alStack_654 [4];
  undefined4 local_650;
  allocator *local_64c;
  undefined *local_648 [28];
  undefined4 local_5d8;
  undefined1 local_5d4;
  undefined1 local_5d3;
  undefined4 local_5d0;
  undefined4 local_5cc;
  undefined4 local_5c8;
  undefined4 local_5c4;
  LogBuffer aLStack_5c0 [204];
  LogBuffer aLStack_4f4 [204];
  LogBuffer aLStack_428 [204];
  LogBuffer aLStack_35c [204];
  LogBuffer aLStack_290 [204];
  LogBuffer aLStack_1c4 [204];
  undefined *local_f8 [2];
  undefined *local_f0 [3];
  uint local_e4 [5];
  locale alStack_d0 [4];
  undefined4 local_cc;
  allocator *local_c8;
  undefined *local_c4 [18];
  char acStack_7c [8];
  int aiStack_74 [8];
  undefined4 local_54;
  undefined1 local_50;
  undefined1 local_4f;
  undefined4 local_4c;
  undefined4 local_48;
  undefined4 local_44;
  undefined4 local_40;
  int local_2c;
  
  p_Var18 = (_Rb_tree_node *)&local_688;
  ppuVar36 = &__DT_PLTGOT;
  local_688 = (_Rb_tree_node *)&local_690;
  local_2c = __stack_chk_guard;
  local_698 = (locale *)0x1e98c;
  local_690 = 0;
  local_68c = (_Rb_tree_node *)0x0;
  local_680 = 0;
  local_6b4 = &local_698;
  local_684 = local_688;
  iVar2 = std::
          _Rb_tree<char_const*,std::pair<char_const*const,int(*)()>,std::_Select1st<std::pair<char_const*const,int(*)()>>,std::less<char_const*>,std::allocator<std::pair<char_const*const,int(*)()>>>
          ::
          _M_emplace_hint_unique<std::piecewise_construct_t_const&,std::tuple<char_const*&&>,std::tuple<>>
                    (a_Stack_694,local_688,&DAT_0001e850,&local_6b4);
  p_Var15 = (_Rb_tree_node *)&local_690;
  *(code **)(iVar2 + 0x14) = UIFwkTelecoding::read_ERG_OVIP_DME_BTEL_DAT_DG_BRAND_CFG_000;
  local_698 = (locale *)0x1e8f0;
  p_Var10 = local_68c;
  if (local_68c == (_Rb_tree_node *)0x0) goto LAB_0001a6dc;
  do {
    if (&UNK_0001e8ef < *(undefined **)(p_Var10 + 0x10)) {
      p_Var28 = *(_Rb_tree_node **)(p_Var10 + 8);
      p_Var15 = p_Var10;
    }
    else {
      p_Var28 = *(_Rb_tree_node **)(p_Var10 + 0xc);
    }
    p_Var10 = p_Var28;
  } while (p_Var28 != (_Rb_tree_node *)0x0);
  if (p_Var15 == (_Rb_tree_node *)&local_690) goto LAB_0001a6dc;
  if ("ERG_OVIP_E3W_BTEL_DAT_DG_CARLINE_002" < *(char **)(p_Var15 + 0x10)) goto LAB_0001a6dc;
  while (*(undefined **)(p_Var15 + 0x14) = ppuVar36[0x87], param_1 != 0) {
    uVar3 = logger::qtlogging::QLogger::getInstance();
    local_698 = (locale *)QString::fromAscii_helper("UITc",4);
    logger::qtlogging::QLogger::log(aLStack_4f4,uVar3,&local_698,4);
    thread_id::thread_id((thread_id *)&local_6ec);
    pLVar4 = (LogBuffer *)operator<<(aLStack_4f4,(thread_id *)&local_6ec);
    logger::LogBuffer::operator<<(pLVar4,"UIFwkTelecoding::InstallCodingData::pResourceIDs != NULL")
    ;
    paVar35 = (allocator *)ppuVar36[0x77];
    if ((allocator *)(local_6ec + -0xc) != paVar35) {
      piVar11 = (int *)(local_6ec + -4);
      if (ppuVar36[0x82] == (undefined *)0x0) {
        iVar2 = *(int *)(local_6ec + -4);
        *(int *)(local_6ec + -4) = iVar2 + -1;
      }
      else {
        DataMemoryBarrier(0xf);
        do {
          iVar2 = *piVar11;
          bVar1 = (bool)hasExclusiveAccess(piVar11);
        } while (!bVar1);
        *piVar11 = iVar2 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar2 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_6ec + -0xc));
      }
    }
    logger::LogBuffer::~LogBuffer(aLStack_4f4);
    if (*(int *)local_698 == 0) {
LAB_000199b4:
      QArrayData::deallocate((QArrayData *)local_698,2,4);
    }
    else if (*(int *)local_698 != -1) {
      do {
        iVar2 = *(int *)local_698;
        bVar1 = (bool)hasExclusiveAccess(local_698);
      } while (!bVar1);
      *(int *)local_698 = iVar2 + -1;
      if (iVar2 + -1 == 0) goto LAB_000199b4;
    }
    if (param_2 == 0) goto LAB_0001b858;
    p_Var15 = p_Var18 + -8;
    local_720 = 0;
    local_718 = 0;
    while (local_770 = local_688, local_688 == p_Var15) {
LAB_0001a290:
      local_720 = local_720 + 1;
      if (local_720 == param_2) goto LAB_0001a2a8;
    }
LAB_00019a88:
    uVar3 = logger::qtlogging::QLogger::getInstance();
    local_69c = (QArrayData *)QString::fromAscii_helper("UITc",4);
    local_74c = (QString *)&local_69c;
    logger::qtlogging::QLogger::log(aLStack_428,uVar3,local_74c,4);
    local_768 = (stringstream *)local_f8;
    local_6e8 = paVar35 + 0xc;
    std::ios_base::ios_base((ios_base *)local_c4);
    puVar25 = ppuVar36[0x76];
    local_50 = 0;
    local_54 = 0;
    local_c4[0] = puVar25 + 8;
    local_4f = 0;
    local_4c = 0;
    local_48 = 0;
    local_44 = 0;
    local_40 = 0;
    puVar16 = ppuVar36[0x88];
    puVar19 = *(undefined **)(puVar16 + 8);
    local_f8[0] = puVar19;
    *(undefined4 *)((int)local_f8 + *(int *)(puVar19 + -0xc)) = *(undefined4 *)(puVar16 + 0xc);
    local_f8[1] = (undefined *)0x0;
    std::ios::init((streambuf *)(local_768 + *(int *)(puVar19 + -0xc)));
    local_f0[0] = *(undefined **)(puVar16 + 0x10);
    iVar2 = *(int *)(local_f0[0] + -0xc);
    poVar23 = (ostream *)local_f0;
    *(undefined4 *)(poVar23 + iVar2) = *(undefined4 *)(puVar16 + 0x14);
    std::ios::init((streambuf *)(poVar23 + iVar2));
    plVar33 = alStack_d0;
    *(undefined4 *)((int)local_f8 + *(int *)(*(int *)(puVar16 + 4) + -0xc)) =
         *(undefined4 *)(puVar16 + 0x18);
    puVar20 = ppuVar36[0x7a];
    local_f8[0] = puVar20 + 0xc;
    local_f0[0] = puVar20 + 0x20;
    local_c4[0] = puVar20 + 0x34;
    puVar38 = ppuVar36[0x7d];
    local_f0[2] = (undefined *)0x0;
    local_f0[1] = puVar38 + 8;
    local_e4[0] = 0;
    local_e4[1] = 0;
    local_e4[2] = 0;
    local_e4[3] = 0;
    local_e4[4] = 0;
    std::locale::locale(plVar33);
    puVar19 = ppuVar36[0x86];
    local_c8 = paVar35 + 0xc;
    local_cc = 0x18;
    local_f0[1] = puVar19 + 8;
    std::ios::init((streambuf *)local_c4);
    std::__ostream_insert<char,std::char_traits<char>>(poVar23,"0x",2);
    iVar2 = *(int *)(local_f0[0] + -0xc);
    if (acStack_7c[iVar2 + 1] == '\0') {
      piVar11 = *(int **)((int)aiStack_74 + iVar2);
      if (piVar11 != (int *)0x0) {
        if ((char)piVar11[7] == '\0') {
          std::ctype<char>::_M_widen_init();
          (**(code **)(*piVar11 + 0x18))(piVar11,0x20);
        }
        acStack_7c[iVar2] = (char)iVar2;
        acStack_7c[iVar2 + 1] = '\x01';
        goto LAB_00019c88;
      }
      paVar5 = (allocator *)std::__throw_bad_cast();
LAB_0001b190:
      plVar13 = plVar33 + -4;
      if (ppuVar36[0x82] == (undefined *)0x0) {
LAB_0001c29c:
        iVar2 = *(int *)(plVar33 + -4);
        *(int *)(plVar33 + -4) = iVar2 + -1;
      }
      else {
        DataMemoryBarrier(0xf);
        do {
          iVar2 = *(int *)plVar13;
          bVar1 = (bool)hasExclusiveAccess(plVar13);
        } while (!bVar1);
        *(int *)plVar13 = iVar2 + -1;
LAB_0001a14c:
        DataMemoryBarrier(0xf);
      }
      if (iVar2 < 1) {
        std::string::_Rep::_M_destroy(paVar5);
      }
    }
    else {
LAB_00019c88:
      acStack_7c[iVar2] = '0';
      *(undefined4 *)((int)local_f0 + *(int *)(local_f0[0] + -0xc) + 8) = 8;
      *(uint *)((int)local_f0 + *(int *)(local_f0[0] + -0xc) + 0xc) =
           *(uint *)((int)local_f0 + *(int *)(local_f0[0] + -0xc) + 0xc) & 0xffffffb5 | 8;
      pthread_self();
      std::ostream::_M_insert<unsigned_long>((ulong)poVar23);
      local_6ac = paVar35 + 0xc;
      if (local_e4[3] == 0) {
        std::string::assign((string *)&local_6ac);
      }
      else if (local_e4[1] < local_e4[3]) {
        local_698 = (locale *)std::string::_S_construct<char*>(iVar2,local_e4[3],&local_6a0,0);
        std::string::swap((string *)&local_6ac);
        paVar5 = (allocator *)(local_698 + -0xc);
        if (paVar5 != paVar35) {
          plVar13 = local_698 + -4;
          if (ppuVar36[0x82] == (undefined *)0x0) goto LAB_0001c2b0;
          DataMemoryBarrier(0xf);
          do {
            iVar2 = *(int *)plVar13;
            bVar1 = (bool)hasExclusiveAccess(plVar13);
          } while (!bVar1);
          *(int *)plVar13 = iVar2 + -1;
LAB_0001a1d0:
          DataMemoryBarrier(0xf);
          goto LAB_0001a1d4;
        }
      }
      else {
        local_698 = (locale *)std::string::_S_construct<char*>(iVar2,local_e4[1],&local_6a0,0);
        std::string::swap((string *)&local_6ac);
        paVar5 = (allocator *)(local_698 + -0xc);
        if (paVar5 != paVar35) {
          plVar13 = local_698 + -4;
          if (ppuVar36[0x82] != (undefined *)0x0) {
            DataMemoryBarrier(0xf);
            do {
              iVar2 = *(int *)plVar13;
              bVar1 = (bool)hasExclusiveAccess(plVar13);
            } while (!bVar1);
            *(int *)plVar13 = iVar2 + -1;
            goto LAB_0001a1d0;
          }
LAB_0001c2b0:
          iVar2 = *(int *)(local_698 + -4);
          *(int *)(local_698 + -4) = iVar2 + -1;
LAB_0001a1d4:
          if (iVar2 < 1) {
            std::string::_Rep::_M_destroy(paVar5);
          }
        }
      }
      std::string::swap((string *)&local_6e8);
      if (local_6ac + -0xc != paVar35) {
        paVar5 = local_6ac + -4;
        if (ppuVar36[0x82] == (undefined *)0x0) {
          iVar2 = *(int *)(local_6ac + -4);
          *(int *)(local_6ac + -4) = iVar2 + -1;
        }
        else {
          DataMemoryBarrier(0xf);
          do {
            iVar2 = *(int *)paVar5;
            bVar1 = (bool)hasExclusiveAccess(paVar5);
          } while (!bVar1);
          *(int *)paVar5 = iVar2 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar2 < 1) {
          std::string::_Rep::_M_destroy(local_6ac + -0xc);
        }
      }
      local_f8[0] = puVar20 + 0xc;
      local_c4[0] = puVar20 + 0x34;
      local_f0[0] = puVar20 + 0x20;
      local_f0[1] = puVar19 + 8;
      if (local_c8 + -0xc != paVar35) {
        paVar5 = local_c8 + -4;
        if (ppuVar36[0x82] == (undefined *)0x0) {
          iVar2 = *(int *)(local_c8 + -4);
          *(int *)(local_c8 + -4) = iVar2 + -1;
        }
        else {
          DataMemoryBarrier(0xf);
          do {
            iVar2 = *(int *)paVar5;
            bVar1 = (bool)hasExclusiveAccess(paVar5);
          } while (!bVar1);
          *(int *)paVar5 = iVar2 + -1;
          DataMemoryBarrier(0xf);
        }
        if (iVar2 < 1) {
          std::string::_Rep::_M_destroy(local_c8 + -0xc);
        }
      }
      local_f0[1] = puVar38 + 8;
      std::locale::~locale(plVar33);
      puVar26 = *(undefined **)(puVar16 + 8);
      local_768 = *(stringstream **)(puVar16 + 0x18);
      iVar29 = *(int *)(puVar16 + 4);
      puVar34 = *(undefined **)(puVar16 + 0x10);
      iVar37 = *(int *)(puVar34 + -0xc);
      iVar2 = *(int *)(puVar26 + -0xc);
      uVar12 = *(undefined4 *)(puVar16 + 0x14);
      poVar23 = (ostream *)&local_678;
      uVar3 = *(undefined4 *)(puVar16 + 0xc);
      *(stringstream **)((int)local_f8 + *(int *)(iVar29 + -0xc)) = local_768;
      local_f0[0] = puVar34;
      *(undefined4 *)((int)local_f0 + iVar37) = uVar12;
      local_f8[0] = puVar26;
      *(undefined4 *)((int)local_f8 + iVar2) = uVar3;
      local_f8[1] = (undefined *)0x0;
      local_c4[0] = puVar25 + 8;
      std::ios_base::~ios_base((ios_base *)local_c4);
      std::ios_base::ios_base((ios_base *)local_648);
      local_5d4 = 0;
      local_5d8 = 0;
      local_5d0 = 0;
      local_5cc = 0;
      local_5c8 = 0;
      local_5c4 = 0;
      local_67c = puVar26;
      local_648[0] = puVar25 + 8;
      local_5d3 = local_5d4;
      *(undefined4 *)((int)local_674 + *(int *)(puVar26 + -0xc) + -8) = uVar3;
      local_678 = 0;
      std::ios::init((streambuf *)((int)local_674 + *(int *)(puVar26 + -0xc) + -8));
      iVar2 = *(int *)(puVar34 + -0xc);
      local_674[0] = puVar34;
      *(undefined4 *)((int)local_674 + iVar2) = uVar12;
      std::ios::init((streambuf *)((int)local_674 + iVar2));
      *(stringstream **)((int)local_674 + *(int *)(iVar29 + -0xc) + -8) = local_768;
      local_648[0] = puVar20 + 0x34;
      local_674[0] = puVar20 + 0x20;
      local_674[1] = puVar38 + 8;
      local_674[2] = (undefined *)0x0;
      local_674[3] = (undefined *)0x0;
      local_664 = 0;
      local_660 = 0;
      local_65c = 0;
      local_658 = 0;
      local_67c = puVar20 + 0xc;
      std::locale::locale(alStack_654);
      local_674[1] = puVar19 + 8;
      local_650 = 0x18;
      local_64c = paVar35 + 0xc;
      std::ios::init((streambuf *)local_648);
      std::__ostream_insert<char,std::char_traits<char>>((ostream *)local_674,"tid: ",5);
      poVar6 = std::__ostream_insert<char,std::char_traits<char>>
                         ((ostream *)local_674,(char *)local_6e8,*(int *)(local_6e8 + -0xc));
      std::__ostream_insert<char,std::char_traits<char>>(poVar6,":",1);
      local_6a8 = paVar35 + 0xc;
      if (local_65c == 0) {
        std::string::assign((string *)&local_6a8);
      }
      else if (local_664 < local_65c) {
        local_698 = (locale *)std::string::_S_construct<char*>(poVar6,local_65c,&local_6a0,0);
        std::string::swap((string *)&local_6a8);
        paVar5 = (allocator *)(local_698 + -0xc);
        plVar33 = local_698;
        if (paVar5 != paVar35) goto LAB_0001b190;
      }
      else {
        local_698 = (locale *)std::string::_S_construct<char*>(poVar6,local_664,&local_6a0,0);
        std::string::swap((string *)&local_6a8);
        paVar5 = (allocator *)(local_698 + -0xc);
        if (paVar5 != paVar35) {
          plVar13 = local_698 + -4;
          plVar33 = local_698;
          if (ppuVar36[0x82] == (undefined *)0x0) goto LAB_0001c29c;
          DataMemoryBarrier(0xf);
          do {
            iVar2 = *(int *)plVar13;
            bVar1 = (bool)hasExclusiveAccess(plVar13);
          } while (!bVar1);
          *(int *)plVar13 = iVar2 + -1;
          goto LAB_0001a14c;
        }
      }
    }
    logger::LogBuffer::operator<<(aLStack_428,(string *)&local_6a8);
    if (local_6a8 + -0xc != paVar35) {
      paVar5 = local_6a8 + -4;
      if (ppuVar36[0x82] == (undefined *)0x0) {
        iVar2 = *(int *)(local_6a8 + -4);
        *(int *)(local_6a8 + -4) = iVar2 + -1;
      }
      else {
        DataMemoryBarrier(0xf);
        do {
          iVar2 = *(int *)paVar5;
          bVar1 = (bool)hasExclusiveAccess(paVar5);
        } while (!bVar1);
        *(int *)paVar5 = iVar2 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar2 < 1) {
        std::string::_Rep::_M_destroy(local_6a8 + -0xc);
      }
    }
    local_67c = puVar20 + 0xc;
    local_648[0] = puVar20 + 0x34;
    local_674[1] = puVar19 + 8;
    local_674[0] = puVar20 + 0x20;
    if (local_64c + -0xc != paVar35) {
      paVar5 = local_64c + -4;
      if (ppuVar36[0x82] == (undefined *)0x0) {
        iVar2 = *(int *)(local_64c + -4);
        *(int *)(local_64c + -4) = iVar2 + -1;
      }
      else {
        DataMemoryBarrier(0xf);
        do {
          iVar2 = *(int *)paVar5;
          bVar1 = (bool)hasExclusiveAccess(paVar5);
        } while (!bVar1);
        *(int *)paVar5 = iVar2 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar2 < 1) {
        std::string::_Rep::_M_destroy(local_64c + -0xc);
      }
    }
    local_674[1] = puVar38 + 8;
    std::locale::~locale((locale *)(poVar23 + 0x24));
    puVar20 = *(undefined **)(puVar16 + 0x10);
    puVar19 = *(undefined **)(puVar16 + 8);
    iVar2 = *(int *)(puVar20 + -0xc);
    iVar29 = *(int *)(puVar19 + -0xc);
    *(undefined4 *)((int)local_674 + *(int *)(*(int *)(puVar16 + 4) + -0xc) + -8) =
         *(undefined4 *)(puVar16 + 0x18);
    uVar3 = *(undefined4 *)(puVar16 + 0xc);
    local_674[0] = puVar20;
    *(undefined4 *)((int)local_674 + iVar2) = *(undefined4 *)(puVar16 + 0x14);
    local_67c = puVar19;
    *(undefined4 *)((int)local_674 + iVar29 + -8) = uVar3;
    local_678 = 0;
    local_648[0] = puVar25 + 8;
    std::ios_base::~ios_base((ios_base *)(poVar23 + 0x30));
    pLVar4 = (LogBuffer *)
             logger::LogBuffer::operator<<
                       (aLStack_428,"UIFwkTelecoding::InstallCodingData checking function : ");
    logger::LogBuffer::operator<<(pLVar4,*(char **)(local_770 + 0x10));
    if (local_6e8 + -0xc != paVar35) {
      paVar5 = local_6e8 + -4;
      if (ppuVar36[0x82] == (undefined *)0x0) {
        iVar2 = *(int *)(local_6e8 + -4);
        *(int *)(local_6e8 + -4) = iVar2 + -1;
      }
      else {
        DataMemoryBarrier(0xf);
        do {
          iVar2 = *(int *)paVar5;
          bVar1 = (bool)hasExclusiveAccess(paVar5);
        } while (!bVar1);
        *(int *)paVar5 = iVar2 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar2 < 1) {
        std::string::_Rep::_M_destroy(local_6e8 + -0xc);
      }
    }
    logger::LogBuffer::~LogBuffer(aLStack_428);
    if (*(int *)local_69c == 0) {
LAB_00019a40:
      QArrayData::deallocate(local_69c,2,4);
    }
    else if (*(int *)local_69c != -1) {
      do {
        iVar2 = *(int *)local_69c;
        bVar1 = (bool)hasExclusiveAccess(local_69c);
      } while (!bVar1);
      *(int *)local_69c = iVar2 + -1;
      if (iVar2 + -1 == 0) goto LAB_00019a40;
    }
    __s1 = *(char **)(local_770 + 0x10);
    iVar2 = strcmp(__s1,*(char **)(param_1 + local_720 * 4));
    p_Var18 = local_68c;
    if (iVar2 != 0) goto code_r0x00019a70;
    if (local_68c != (_Rb_tree_node *)0x0) {
      p_Var28 = local_68c;
      p_Var10 = p_Var15;
      do {
        if (*(char **)(p_Var28 + 0x10) < __s1) {
          p_Var21 = *(_Rb_tree_node **)(p_Var28 + 0xc);
        }
        else {
          p_Var21 = *(_Rb_tree_node **)(p_Var28 + 8);
          p_Var10 = p_Var28;
        }
        p_Var28 = p_Var21;
      } while (p_Var21 != (_Rb_tree_node *)0x0);
      if ((p_Var10 != p_Var15) && (*(char **)(p_Var10 + 0x10) <= __s1)) {
        uVar39 = (**(code **)(p_Var10 + 0x14))();
        local_718 = local_718 | uVar39;
        goto LAB_0001a290;
      }
    }
    ppuVar36 = (undefined **)0x4688;
    std::__throw_out_of_range("map::at");
    p_Var15 = extraout_r1;
LAB_0001a6dc:
    local_6b0 = &local_698;
    p_Var15 = (_Rb_tree_node *)
              std::
              _Rb_tree<char_const*,std::pair<char_const*const,int(*)()>,std::_Select1st<std::pair<char_const*const,int(*)()>>,std::less<char_const*>,std::allocator<std::pair<char_const*const,int(*)()>>>
              ::
              _M_emplace_hint_unique<std::piecewise_construct_t_const&,std::tuple<char_const*&&>,std::tuple<>>
                        (a_Stack_694,p_Var15,&DAT_0001e850,&local_6b0);
  }
  uVar3 = logger::qtlogging::QLogger::getInstance();
  local_698 = (locale *)QString::fromAscii_helper("UITc",4);
  logger::qtlogging::QLogger::log(aLStack_5c0,uVar3,&local_698,4);
  thread_id::thread_id((thread_id *)&local_6f0);
  pLVar4 = (LogBuffer *)operator<<(aLStack_5c0,(thread_id *)&local_6f0);
  logger::LogBuffer::operator<<(pLVar4,"UIFwkTelecoding::InstallCodingData::pResourceIDs == NULL");
  paVar35 = (allocator *)ppuVar36[0x77];
  if ((allocator *)(local_6f0 + -0xc) != paVar35) {
    piVar11 = (int *)(local_6f0 + -4);
    if (ppuVar36[0x82] == (undefined *)0x0) {
      iVar2 = *(int *)(local_6f0 + -4);
      *(int *)(local_6f0 + -4) = iVar2 + -1;
    }
    else {
      DataMemoryBarrier(0xf);
      do {
        iVar2 = *piVar11;
        bVar1 = (bool)hasExclusiveAccess(piVar11);
      } while (!bVar1);
      *piVar11 = iVar2 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar2 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_6f0 + -0xc));
    }
  }
  logger::LogBuffer::~LogBuffer(aLStack_5c0);
  if (*(int *)local_698 == 0) {
LAB_0001b204:
    QArrayData::deallocate((QArrayData *)local_698,2,4);
  }
  else if (*(int *)local_698 != -1) {
    do {
      iVar2 = *(int *)local_698;
      bVar1 = (bool)hasExclusiveAccess(local_698);
    } while (!bVar1);
    *(int *)local_698 = iVar2 + -1;
    if (iVar2 + -1 == 0) goto LAB_0001b204;
  }
  if (local_688 == p_Var18 + -8) {
LAB_0001b858:
    local_718 = 0;
  }
  else {
    local_718 = 0;
    p_Var15 = local_688;
    do {
      p_Var10 = local_68c;
      if (local_68c == (_Rb_tree_node *)0x0) {
LAB_0001b214:
        std::__throw_out_of_range("map::at");
        do {
          std::
          _Rb_tree<char_const*,std::pair<char_const*const,int(*)()>,std::_Select1st<std::pair<char_const*const,int(*)()>>,std::less<char_const*>,std::allocator<std::pair<char_const*const,int(*)()>>>
          ::_M_erase(a_Stack_694,p_Var10);
          __cxa_end_cleanup();
          std::stringstream::~stringstream(local_768);
          std::string::_Rep::_M_dispose(local_6e8 + -0xc);
          logger::LogBuffer::~LogBuffer(aLStack_428);
          QString::~QString(local_74c);
          p_Var10 = local_68c;
        } while( true );
      }
      p_Var28 = p_Var18 + -8;
      p_Var21 = local_68c;
      do {
        if (*(uint *)(p_Var21 + 0x10) < *(uint *)(p_Var15 + 0x10)) {
          p_Var14 = *(_Rb_tree_node **)(p_Var21 + 0xc);
        }
        else {
          p_Var14 = *(_Rb_tree_node **)(p_Var21 + 8);
          p_Var28 = p_Var21;
        }
        p_Var21 = p_Var14;
      } while (p_Var14 != (_Rb_tree_node *)0x0);
      if ((p_Var28 == p_Var18 + -8) || (*(uint *)(p_Var15 + 0x10) < *(uint *)(p_Var28 + 0x10)))
      goto LAB_0001b214;
      uVar39 = (**(code **)(p_Var28 + 0x14))();
      local_718 = local_718 | uVar39;
      p_Var15 = (_Rb_tree_node *)std::_Rb_tree_increment((_Rb_tree_node_base *)p_Var15);
    } while (p_Var15 != p_Var18 + -8);
  }
LAB_0001a2a8:
  local_6e4 = (QMapData<QString,double> *)ppuVar36[0x79];
  if ((DAT_00027edc == -1) || (DAT_00027ed8 == -1)) {
    uVar3 = logger::qtlogging::QLogger::getInstance();
    local_698 = (locale *)QString::fromAscii_helper("UITc",4);
    logger::qtlogging::QLogger::log(aLStack_1c4,uVar3,&local_698,4);
    thread_id::thread_id((thread_id *)&local_6bc);
    pLVar4 = (LogBuffer *)operator<<(aLStack_1c4,(thread_id *)&local_6bc);
    pLVar4 = (LogBuffer *)
             logger::LogBuffer::operator<<
                       (pLVar4,"sint_t InstallCodingData(const str_t**, uint32_t)");
    logger::LogBuffer::operator<<(pLVar4,"NOTHING will be set");
    if ((allocator *)(local_6bc + -0xc) != paVar35) {
      piVar11 = (int *)(local_6bc + -4);
      if (ppuVar36[0x82] == (undefined *)0x0) {
        iVar2 = *(int *)(local_6bc + -4);
        *(int *)(local_6bc + -4) = iVar2 + -1;
      }
      else {
        DataMemoryBarrier(0xf);
        do {
          iVar2 = *piVar11;
          bVar1 = (bool)hasExclusiveAccess(piVar11);
        } while (!bVar1);
        *piVar11 = iVar2 + -1;
        DataMemoryBarrier(0xf);
      }
      if (iVar2 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_6bc + -0xc));
      }
    }
    logger::LogBuffer::~LogBuffer(aLStack_1c4);
    if (*(int *)local_698 == 0) {
LAB_0001aa98:
      QArrayData::deallocate((QArrayData *)local_698,2,4);
    }
    else if (*(int *)local_698 != -1) {
      do {
        iVar2 = *(int *)local_698;
        bVar1 = (bool)hasExclusiveAccess(local_698);
      } while (!bVar1);
      *(int *)local_698 = iVar2 + -1;
      if (iVar2 + -1 == 0) goto LAB_0001aa98;
    }
  }
  else {
    if ((DAT_00027edc == 2) && (DAT_00027ed8 - 3U < 2)) {
      uVar3 = logger::qtlogging::QLogger::getInstance();
      QString::QString(aQStack_6e0,"UITc");
      logger::qtlogging::QLogger::log(aLStack_35c,uVar3,aQStack_6e0,4);
      thread_id::thread_id((thread_id *)&local_6dc);
      pLVar4 = (LogBuffer *)operator<<(aLStack_35c,(thread_id *)&local_6dc);
      pLVar4 = (LogBuffer *)
               logger::LogBuffer::operator<<
                         (pLVar4,"sint_t InstallCodingData(const str_t**, uint32_t)");
      logger::LogBuffer::operator<<(pLVar4,"DS3 carline offset setting ");
      std::string::_Rep::_M_dispose((allocator *)(local_6dc + -0xc));
      logger::LogBuffer::~LogBuffer(aLStack_35c);
      QString::~QString(aQStack_6e0);
      QString::QString(aQStack_6d8,"x");
      puVar7 = (undefined4 *)
               QMap<QString,double>::operator[]((QMap<QString,double> *)&local_6e4,aQStack_6d8);
      *puVar7 = 0;
      puVar7[1] = 0;
      QString::~QString(aQStack_6d8);
      QString::QString(aQStack_6d4,"y");
      puVar7 = (undefined4 *)
               QMap<QString,double>::operator[]((QMap<QString,double> *)&local_6e4,aQStack_6d4);
      *puVar7 = 0;
      puVar7[1] = 0x40260000;
      QString::~QString(aQStack_6d4);
      QString::QString(aQStack_6d0,"w");
      puVar7 = (undefined4 *)
               QMap<QString,double>::operator[]((QMap<QString,double> *)&local_6e4,aQStack_6d0);
      *puVar7 = 0;
      puVar7[1] = 0x3ff00000;
      QString::~QString(aQStack_6d0);
      QString::QString(aQStack_6cc,"h");
      puVar7 = (undefined4 *)
               QMap<QString,double>::operator[]((QMap<QString,double> *)&local_6e4,aQStack_6cc);
      *puVar7 = 0xaaaaaaab;
      puVar7[1] = 0x3feeaaaa;
      QString::~QString(aQStack_6cc);
      UIFwkTelecoding::write_cfg((QMap *)&local_6e4,(QRect *)&DAT_0001e888);
      goto LAB_0001aaa4;
    }
    pQVar27 = (QArrayData *)ppuVar36[0x7e];
    local_6a4 = pQVar27;
    if (*(uint *)pQVar27 < 2) {
      puVar7 = (undefined4 *)QListData::append();
      puVar9 = operator_new(4);
      *puVar9 = 1;
      *puVar7 = puVar9;
    }
    else {
      uVar39 = *(uint *)(pQVar27 + 8);
      local_6a0 = 0x7fffffff;
      piVar11 = (int *)QListData::detach_grow((int *)&local_6a4,(int)&local_6a0);
      iVar2 = local_6a0 * 4;
      pQVar30 = local_6a4 + (*(uint *)(local_6a4 + 8) + 4) * 4;
      if (pQVar30 != pQVar30 + iVar2) {
        pQVar22 = pQVar27 + (uVar39 + 4) * 4 + -4;
        pQVar24 = pQVar30;
        do {
          puVar7 = operator_new(4);
          pQVar22 = pQVar22 + 4;
          *puVar7 = **(undefined4 **)pQVar22;
          pQVar17 = pQVar24 + 4;
          *(undefined4 **)pQVar24 = puVar7;
          pQVar24 = pQVar17;
        } while (pQVar30 + iVar2 != pQVar17);
        iVar2 = local_6a0 << 2;
        pQVar30 = local_6a4 + (*(uint *)(local_6a4 + 8) + 4) * 4;
      }
      pQVar24 = local_6a4 + (*(uint *)(local_6a4 + 0xc) + 4) * 4;
      if (pQVar30 + (local_6a0 + 1) * 4 != pQVar24) {
        pQVar22 = pQVar27 + iVar2 + (uVar39 + 4) * 4 + -4;
        pQVar30 = pQVar30 + (local_6a0 + 1) * 4;
        do {
          puVar7 = operator_new(4);
          pQVar22 = pQVar22 + 4;
          *puVar7 = **(undefined4 **)pQVar22;
          pQVar17 = pQVar30 + 4;
          *(undefined4 **)pQVar30 = puVar7;
          pQVar30 = pQVar17;
        } while (pQVar24 != pQVar17);
      }
      if (*piVar11 == 0) {
LAB_0001a3ec:
        FUN_00013ea0(piVar11);
      }
      else if (*piVar11 != -1) {
        do {
          iVar2 = *piVar11;
          bVar1 = (bool)hasExclusiveAccess(piVar11);
        } while (!bVar1);
        *piVar11 = iVar2 + -1;
        if (iVar2 + -1 == 0) goto LAB_0001a3ec;
      }
      iVar2 = local_6a0;
      pQVar30 = local_6a4;
      uVar39 = *(uint *)(local_6a4 + 8);
      puVar7 = operator_new(4);
      *puVar7 = 1;
      *(undefined4 **)(pQVar30 + iVar2 * 4 + (uVar39 + 4) * 4) = puVar7;
    }
    local_770 = (_Rb_tree_node *)&local_6a4;
    local_6c8 = local_6a4;
    if (*(uint *)local_6a4 == 0) {
      QListData::detach((int)&local_6c8);
      pQVar30 = local_6c8 + (*(uint *)(local_6c8 + 0xc) + 4) * 4;
      if (local_6c8 + (*(uint *)(local_6c8 + 8) + 4) * 4 != pQVar30) {
        pQVar22 = local_6a4 + (*(uint *)(local_6a4 + 8) + 4) * 4 + -4;
        pQVar24 = local_6c8 + (*(uint *)(local_6c8 + 8) + 4) * 4;
        do {
          puVar7 = operator_new(4);
          pQVar22 = pQVar22 + 4;
          *puVar7 = **(undefined4 **)pQVar22;
          pQVar17 = pQVar24 + 4;
          *(undefined4 **)pQVar24 = puVar7;
          pQVar24 = pQVar17;
        } while (pQVar30 != pQVar17);
      }
    }
    else if (*(uint *)local_6a4 != 0xffffffff) {
      do {
        bVar1 = (bool)hasExclusiveAccess(local_6a4);
      } while (!bVar1);
      *(uint *)local_6a4 = *(uint *)local_6a4 + 1;
    }
    FUN_00013fa0(local_770);
    if (local_6c8 + (*(uint *)(local_6c8 + 0xc) + 4) * 4 !=
        local_6c8 + (*(uint *)(local_6c8 + 8) + 4) * 4) {
      pQVar30 = local_6c8 + (*(uint *)(local_6c8 + 8) + 4) * 4;
      if (DAT_00027edc == **(int **)(local_6c8 + (*(uint *)(local_6c8 + 8) + 4) * 4)) {
LAB_0001ad7c:
        local_69c = pQVar27;
        if (*(uint *)pQVar27 < 2) {
          puVar7 = (undefined4 *)QListData::append();
          puVar9 = operator_new(4);
          *puVar9 = 0x16;
          *puVar7 = puVar9;
        }
        else {
          uVar39 = *(uint *)(pQVar27 + 8);
          local_698 = (locale *)0x7fffffff;
          piVar11 = (int *)QListData::detach_grow((int *)&local_69c,(int)&local_698);
          iVar2 = (int)local_698 * 4;
          pQVar30 = local_69c + (*(uint *)(local_69c + 8) + 4) * 4;
          if (pQVar30 != pQVar30 + iVar2) {
            pQVar22 = pQVar27 + (uVar39 + 4) * 4 + -4;
            pQVar24 = pQVar30;
            do {
              puVar7 = operator_new(4);
              pQVar22 = pQVar22 + 4;
              *puVar7 = **(undefined4 **)pQVar22;
              pQVar17 = pQVar24 + 4;
              *(undefined4 **)pQVar24 = puVar7;
              pQVar24 = pQVar17;
            } while (pQVar30 + iVar2 != pQVar17);
            iVar2 = (int)local_698 << 2;
            pQVar30 = local_69c + (*(uint *)(local_69c + 8) + 4) * 4;
          }
          pQVar24 = local_69c + (*(uint *)(local_69c + 0xc) + 4) * 4;
          if (pQVar30 + (int)(local_698 + 1) * 4 != pQVar24) {
            pQVar27 = pQVar27 + iVar2 + (uVar39 + 4) * 4 + -4;
            pQVar30 = pQVar30 + (int)(local_698 + 1) * 4;
            do {
              puVar7 = operator_new(4);
              pQVar27 = pQVar27 + 4;
              *puVar7 = **(undefined4 **)pQVar27;
              pQVar22 = pQVar30 + 4;
              *(undefined4 **)pQVar30 = puVar7;
              pQVar30 = pQVar22;
            } while (pQVar24 != pQVar22);
          }
          if (*piVar11 == 0) {
LAB_0001ae84:
            FUN_00013f20(piVar11);
          }
          else if (*piVar11 != -1) {
            do {
              iVar2 = *piVar11;
              bVar1 = (bool)hasExclusiveAccess(piVar11);
            } while (!bVar1);
            *piVar11 = iVar2 + -1;
            if (iVar2 + -1 == 0) goto LAB_0001ae84;
          }
          plVar33 = local_698;
          pQVar27 = local_69c;
          uVar39 = *(uint *)(local_69c + 8);
          puVar7 = operator_new(4);
          *puVar7 = 0x16;
          *(undefined4 **)(pQVar27 + (int)plVar33 * 4 + (uVar39 + 4) * 4) = puVar7;
        }
        local_74c = (QString *)&local_69c;
        local_6c4 = local_69c;
        if (*(uint *)local_69c == 0) {
          QListData::detach((int)&local_6c4);
          pQVar27 = local_6c4 + (*(uint *)(local_6c4 + 0xc) + 4) * 4;
          if (local_6c4 + (*(uint *)(local_6c4 + 8) + 4) * 4 != pQVar27) {
            pQVar24 = local_69c + (*(uint *)(local_69c + 8) + 4) * 4 + -4;
            pQVar30 = local_6c4 + (*(uint *)(local_6c4 + 8) + 4) * 4;
            do {
              puVar7 = operator_new(4);
              pQVar24 = pQVar24 + 4;
              *puVar7 = **(undefined4 **)pQVar24;
              pQVar22 = pQVar30 + 4;
              *(undefined4 **)pQVar30 = puVar7;
              pQVar30 = pQVar22;
            } while (pQVar27 != pQVar22);
          }
        }
        else if (*(uint *)local_69c != 0xffffffff) {
          do {
            bVar1 = (bool)hasExclusiveAccess(local_69c);
          } while (!bVar1);
          *(uint *)local_69c = *(uint *)local_69c + 1;
        }
        local_76c = &local_6c4;
        FUN_0001402c(local_74c);
        if (local_6c4 + (*(uint *)(local_6c4 + 0xc) + 4) * 4 !=
            local_6c4 + (*(uint *)(local_6c4 + 8) + 4) * 4) {
          iVar2 = **(int **)(local_6c4 + (*(uint *)(local_6c4 + 8) + 4) * 4);
          pQVar27 = local_6c4 + (*(uint *)(local_6c4 + 8) + 4) * 4;
          while (DAT_00027ed8 != iVar2) {
            if (local_6c4 + (*(uint *)(local_6c4 + 0xc) + 4) * 4 == pQVar27 + 4) goto LAB_0001af48;
            iVar2 = **(int **)(pQVar27 + 4);
            pQVar27 = pQVar27 + 4;
          }
          FUN_0001402c(local_76c);
          FUN_00013fa0(&local_6c8);
          uVar3 = logger::qtlogging::QLogger::getInstance();
          local_69c = (QArrayData *)QString::fromAscii_helper("UITc",4);
          logger::qtlogging::QLogger::log(aLStack_290,uVar3,local_74c,4);
          thread_id::thread_id((thread_id *)&local_6c0);
          pLVar4 = (LogBuffer *)operator<<(aLStack_290,(thread_id *)&local_6c0);
          pLVar4 = (LogBuffer *)
                   logger::LogBuffer::operator<<
                             (pLVar4,"sint_t InstallCodingData(const str_t**, uint32_t)");
          logger::LogBuffer::operator<<(pLVar4,"9HD carline offset setting ");
          if ((allocator *)(local_6c0 + -0xc) != paVar35) {
            piVar11 = (int *)(local_6c0 + -4);
            if (ppuVar36[0x82] == (undefined *)0x0) {
              iVar2 = *(int *)(local_6c0 + -4);
              *(int *)(local_6c0 + -4) = iVar2 + -1;
            }
            else {
              DataMemoryBarrier(0xf);
              do {
                iVar2 = *piVar11;
                bVar1 = (bool)hasExclusiveAccess(piVar11);
              } while (!bVar1);
              *piVar11 = iVar2 + -1;
              DataMemoryBarrier(0xf);
            }
            if (iVar2 < 1) {
              std::string::_Rep::_M_destroy((allocator *)(local_6c0 + -0xc));
            }
          }
          logger::LogBuffer::~LogBuffer(aLStack_290);
          QString::~QString(local_74c);
          local_69c = (QArrayData *)QString::fromAscii_helper("x",1);
          if (1 < *(uint *)local_6e4) {
            QMap<QString,double>::detach_helper((QMap<QString,double> *)&local_6e4);
          }
          iVar2 = QMapData<QString,double>::findNode(local_6e4,local_74c);
          if (iVar2 == 0) {
            if (1 < *(uint *)local_6e4) {
              QMap<QString,double>::detach_helper((QMap<QString,double> *)&local_6e4);
            }
            pQVar31 = local_6e4 + 8;
            if (*(QMapData<QString,double> **)(local_6e4 + 0xc) != (QMapData<QString,double> *)0x0)
            {
              pQVar32 = (QMapData<QString,double> *)0x0;
              pQVar31 = *(QMapData<QString,double> **)(local_6e4 + 0xc);
              while( true ) {
                iVar2 = operator<((QString *)(pQVar31 + 0xc),local_74c);
                if (iVar2 == 0) {
                  pQVar8 = *(QMapData<QString,double> **)(pQVar31 + 4);
                  pQVar32 = pQVar31;
                }
                else {
                  pQVar8 = *(QMapData<QString,double> **)(pQVar31 + 8);
                }
                if (pQVar8 == (QMapData<QString,double> *)0x0) break;
                pQVar31 = pQVar8;
              }
              if ((pQVar32 != (QMapData<QString,double> *)0x0) &&
                 (iVar2 = operator<(local_74c,(QString *)(pQVar32 + 0xc)), iVar2 == 0)) {
                pQVar31 = pQVar32 + 0x10;
                *(uint *)pQVar31 = 0;
                *(uint *)(pQVar32 + 0x14) = 0;
                goto LAB_0001b3ec;
              }
            }
            iVar2 = QMapDataBase::createNode
                              ((int)local_6e4,0x18,(QMapNodeBase *)0x8,SUB41(pQVar31,0));
            if ((iVar2 != -0xc) &&
               (iVar29 = *(int *)local_69c, *(QArrayData **)(iVar2 + 0xc) = local_69c,
               1 < iVar29 + 1U)) {
              do {
                bVar1 = (bool)hasExclusiveAccess(local_69c);
              } while (!bVar1);
              *(int *)local_69c = *(int *)local_69c + 1;
            }
            pQVar31 = (QMapData<QString,double> *)(iVar2 + 0x10);
            if (pQVar31 != (QMapData<QString,double> *)0x0) {
              *(undefined4 *)(iVar2 + 0x10) = 0;
              *(undefined4 *)(iVar2 + 0x14) = 0;
            }
          }
          else {
            pQVar31 = (QMapData<QString,double> *)(iVar2 + 0x10);
          }
LAB_0001b3ec:
          *(uint *)pQVar31 = 0;
          *(uint *)(pQVar31 + 4) = 0;
          if (*(int *)local_69c == 0) {
LAB_0001b5a4:
            QArrayData::deallocate(local_69c,2,4);
          }
          else if (*(int *)local_69c != -1) {
            do {
              iVar2 = *(int *)local_69c;
              bVar1 = (bool)hasExclusiveAccess(local_69c);
            } while (!bVar1);
            *(int *)local_69c = iVar2 + -1;
            if (iVar2 + -1 == 0) goto LAB_0001b5a4;
          }
          local_69c = (QArrayData *)QString::fromAscii_helper("y",1);
          if (1 < *(uint *)local_6e4) {
            QMap<QString,double>::detach_helper((QMap<QString,double> *)&local_6e4);
          }
          iVar2 = QMapData<QString,double>::findNode(local_6e4,local_74c);
          if (iVar2 == 0) {
            if (1 < *(uint *)local_6e4) {
              QMap<QString,double>::detach_helper((QMap<QString,double> *)&local_6e4);
            }
            pQVar31 = local_6e4 + 8;
            if (*(QMapData<QString,double> **)(local_6e4 + 0xc) != (QMapData<QString,double> *)0x0)
            {
              pQVar32 = (QMapData<QString,double> *)0x0;
              pQVar31 = *(QMapData<QString,double> **)(local_6e4 + 0xc);
              while( true ) {
                iVar2 = operator<((QString *)(pQVar31 + 0xc),local_74c);
                if (iVar2 == 0) {
                  pQVar8 = *(QMapData<QString,double> **)(pQVar31 + 4);
                  pQVar32 = pQVar31;
                }
                else {
                  pQVar8 = *(QMapData<QString,double> **)(pQVar31 + 8);
                }
                if (pQVar8 == (QMapData<QString,double> *)0x0) break;
                pQVar31 = pQVar8;
              }
              if ((pQVar32 != (QMapData<QString,double> *)0x0) &&
                 (iVar2 = operator<(local_74c,(QString *)(pQVar32 + 0xc)), iVar2 == 0)) {
                pQVar31 = pQVar32 + 0x10;
                *(uint *)pQVar31 = 0;
                *(uint *)(pQVar32 + 0x14) = 0;
                goto LAB_0001b474;
              }
            }
            iVar2 = QMapDataBase::createNode
                              ((int)local_6e4,0x18,(QMapNodeBase *)0x8,SUB41(pQVar31,0));
            if ((iVar2 != -0xc) &&
               (iVar29 = *(int *)local_69c, *(QArrayData **)(iVar2 + 0xc) = local_69c,
               1 < iVar29 + 1U)) {
              do {
                bVar1 = (bool)hasExclusiveAccess(local_69c);
              } while (!bVar1);
              *(int *)local_69c = *(int *)local_69c + 1;
            }
            pQVar31 = (QMapData<QString,double> *)(iVar2 + 0x10);
            if (pQVar31 != (QMapData<QString,double> *)0x0) {
              *(undefined4 *)(iVar2 + 0x10) = 0;
              *(undefined4 *)(iVar2 + 0x14) = 0;
            }
          }
          else {
            pQVar31 = (QMapData<QString,double> *)(iVar2 + 0x10);
          }
LAB_0001b474:
          *(uint *)pQVar31 = 0;
          *(uint *)(pQVar31 + 4) = 0;
          QString::~QString(local_74c);
          local_69c = (QArrayData *)QString::fromAscii_helper("w",1);
          if (1 < *(uint *)local_6e4) {
            QMap<QString,double>::detach_helper((QMap<QString,double> *)&local_6e4);
          }
          iVar2 = QMapData<QString,double>::findNode(local_6e4,local_74c);
          if (iVar2 == 0) {
            if (1 < *(uint *)local_6e4) {
              QMap<QString,double>::detach_helper((QMap<QString,double> *)&local_6e4);
            }
            pQVar31 = local_6e4 + 8;
            if (*(QMapData<QString,double> **)(local_6e4 + 0xc) != (QMapData<QString,double> *)0x0)
            {
              pQVar32 = (QMapData<QString,double> *)0x0;
              pQVar31 = *(QMapData<QString,double> **)(local_6e4 + 0xc);
              while( true ) {
                iVar2 = operator<((QString *)(pQVar31 + 0xc),local_74c);
                if (iVar2 == 0) {
                  pQVar8 = *(QMapData<QString,double> **)(pQVar31 + 4);
                  pQVar32 = pQVar31;
                }
                else {
                  pQVar8 = *(QMapData<QString,double> **)(pQVar31 + 8);
                }
                if (pQVar8 == (QMapData<QString,double> *)0x0) break;
                pQVar31 = pQVar8;
              }
              if ((pQVar32 != (QMapData<QString,double> *)0x0) &&
                 (iVar2 = operator<(local_74c,(QString *)(pQVar32 + 0xc)), iVar2 == 0)) {
                pQVar31 = pQVar32 + 0x10;
                *(uint *)pQVar31 = 0;
                *(uint *)(pQVar32 + 0x14) = 0;
                goto LAB_0001b4d0;
              }
            }
            iVar2 = QMapDataBase::createNode
                              ((int)local_6e4,0x18,(QMapNodeBase *)0x8,SUB41(pQVar31,0));
            if ((iVar2 != -0xc) &&
               (iVar29 = *(int *)local_69c, *(QArrayData **)(iVar2 + 0xc) = local_69c,
               1 < iVar29 + 1U)) {
              do {
                bVar1 = (bool)hasExclusiveAccess(local_69c);
              } while (!bVar1);
              *(int *)local_69c = *(int *)local_69c + 1;
            }
            pQVar31 = (QMapData<QString,double> *)(iVar2 + 0x10);
            if (pQVar31 != (QMapData<QString,double> *)0x0) {
              *(undefined4 *)(iVar2 + 0x10) = 0;
              *(undefined4 *)(iVar2 + 0x14) = 0;
            }
          }
          else {
            pQVar31 = (QMapData<QString,double> *)(iVar2 + 0x10);
          }
LAB_0001b4d0:
          iVar2 = *(int *)local_69c;
          *(uint *)pQVar31 = 0;
          *(uint *)(pQVar31 + 4) = 0x3ff00000;
          if (iVar2 == 0) {
LAB_0001b590:
            QArrayData::deallocate(local_69c,2,4);
          }
          else if (iVar2 != -1) {
            do {
              iVar2 = *(int *)local_69c;
              bVar1 = (bool)hasExclusiveAccess(local_69c);
            } while (!bVar1);
            *(int *)local_69c = iVar2 + -1;
            if (iVar2 + -1 == 0) goto LAB_0001b590;
          }
          local_69c = (QArrayData *)QString::fromAscii_helper("h",1);
          if (1 < *(uint *)local_6e4) {
            QMap<QString,double>::detach_helper((QMap<QString,double> *)&local_6e4);
          }
          iVar2 = QMapData<QString,double>::findNode(local_6e4,local_74c);
          if (iVar2 == 0) {
            if (1 < *(uint *)local_6e4) {
              QMap<QString,double>::detach_helper((QMap<QString,double> *)&local_6e4);
            }
            pQVar31 = local_6e4 + 8;
            if (*(QMapData<QString,double> **)(local_6e4 + 0xc) != (QMapData<QString,double> *)0x0)
            {
              pQVar32 = (QMapData<QString,double> *)0x0;
              pQVar31 = *(QMapData<QString,double> **)(local_6e4 + 0xc);
              while( true ) {
                iVar2 = operator<((QString *)(pQVar31 + 0xc),local_74c);
                if (iVar2 == 0) {
                  pQVar8 = *(QMapData<QString,double> **)(pQVar31 + 4);
                  pQVar32 = pQVar31;
                }
                else {
                  pQVar8 = *(QMapData<QString,double> **)(pQVar31 + 8);
                }
                if (pQVar8 == (QMapData<QString,double> *)0x0) break;
                pQVar31 = pQVar8;
              }
              if ((pQVar32 != (QMapData<QString,double> *)0x0) &&
                 (iVar2 = operator<(local_74c,(QString *)(pQVar32 + 0xc)), iVar2 == 0)) {
                pQVar31 = pQVar32 + 0x10;
                *(uint *)pQVar31 = 0;
                *(uint *)(pQVar32 + 0x14) = 0;
                goto LAB_0001b55c;
              }
            }
            iVar2 = QMapDataBase::createNode
                              ((int)local_6e4,0x18,(QMapNodeBase *)0x8,SUB41(pQVar31,0));
            if ((iVar2 != -0xc) &&
               (uVar39 = *(uint *)local_69c, *(QArrayData **)(iVar2 + 0xc) = local_69c,
               1 < uVar39 + 1)) {
              do {
                bVar1 = (bool)hasExclusiveAccess(local_69c);
              } while (!bVar1);
              *(uint *)local_69c = *(uint *)local_69c + 1;
            }
            pQVar31 = (QMapData<QString,double> *)(iVar2 + 0x10);
            if (pQVar31 != (QMapData<QString,double> *)0x0) {
              *(undefined4 *)(iVar2 + 0x10) = 0;
              *(undefined4 *)(iVar2 + 0x14) = 0;
            }
          }
          else {
            pQVar31 = (QMapData<QString,double> *)(iVar2 + 0x10);
          }
LAB_0001b55c:
          *(uint *)pQVar31 = 0;
          *(uint *)(pQVar31 + 4) = 0x3fee0000;
          QString::~QString(local_74c);
          UIFwkTelecoding::write_cfg((QMap *)&local_6e4,(QRect *)&DAT_0001e898);
          goto LAB_0001aaa4;
        }
LAB_0001af48:
        FUN_0001402c(local_76c);
      }
      else {
        for (; local_6c8 + (*(uint *)(local_6c8 + 0xc) + 4) * 4 != pQVar30 + 4;
            pQVar30 = pQVar30 + 4) {
          if (DAT_00027edc == **(int **)(pQVar30 + 4)) goto LAB_0001ad7c;
        }
      }
    }
    FUN_00013fa0(&local_6c8);
    local_69c = (QArrayData *)QString::fromAscii_helper("x",1);
    if (1 < *(uint *)local_6e4) {
      QMap<QString,double>::detach_helper((QMap<QString,double> *)&local_6e4);
    }
    iVar2 = QMapData<QString,double>::findNode(local_6e4,(QString *)&local_69c);
    if (iVar2 == 0) {
      if (1 < *(uint *)local_6e4) {
        QMap<QString,double>::detach_helper((QMap<QString,double> *)&local_6e4);
      }
      pQVar31 = local_6e4 + 8;
      if (*(QMapData<QString,double> **)(local_6e4 + 0xc) != (QMapData<QString,double> *)0x0) {
        pQVar32 = (QMapData<QString,double> *)0x0;
        pQVar31 = *(QMapData<QString,double> **)(local_6e4 + 0xc);
        while( true ) {
          iVar2 = operator<((QString *)(pQVar31 + 0xc),(QString *)&local_69c);
          if (iVar2 == 0) {
            pQVar8 = *(QMapData<QString,double> **)(pQVar31 + 4);
            pQVar32 = pQVar31;
          }
          else {
            pQVar8 = *(QMapData<QString,double> **)(pQVar31 + 8);
          }
          if (pQVar8 == (QMapData<QString,double> *)0x0) break;
          pQVar31 = pQVar8;
        }
        if ((pQVar32 != (QMapData<QString,double> *)0x0) &&
           (iVar2 = operator<((QString *)&local_69c,(QString *)(pQVar32 + 0xc)), iVar2 == 0)) {
          pQVar31 = pQVar32 + 0x10;
          *(uint *)pQVar31 = 0;
          *(uint *)(pQVar32 + 0x14) = 0;
          goto LAB_0001a530;
        }
      }
      iVar2 = QMapDataBase::createNode((int)local_6e4,0x18,(QMapNodeBase *)0x8,SUB41(pQVar31,0));
      if ((iVar2 != -0xc) &&
         (iVar29 = *(int *)local_69c, *(QArrayData **)(iVar2 + 0xc) = local_69c, 1 < iVar29 + 1U)) {
        do {
          bVar1 = (bool)hasExclusiveAccess(local_69c);
        } while (!bVar1);
        *(int *)local_69c = *(int *)local_69c + 1;
      }
      pQVar31 = (QMapData<QString,double> *)(iVar2 + 0x10);
      if (pQVar31 != (QMapData<QString,double> *)0x0) {
        *(undefined4 *)(iVar2 + 0x10) = 0;
        *(undefined4 *)(iVar2 + 0x14) = 0;
      }
    }
    else {
      pQVar31 = (QMapData<QString,double> *)(iVar2 + 0x10);
    }
LAB_0001a530:
    *(uint *)pQVar31 = 0;
    *(uint *)(pQVar31 + 4) = 0;
    if (*(int *)local_69c == 0) {
LAB_0001b240:
      QArrayData::deallocate(local_69c,2,4);
    }
    else if (*(int *)local_69c != -1) {
      do {
        iVar2 = *(int *)local_69c;
        bVar1 = (bool)hasExclusiveAccess(local_69c);
      } while (!bVar1);
      *(int *)local_69c = iVar2 + -1;
      if (iVar2 + -1 == 0) goto LAB_0001b240;
    }
    local_69c = (QArrayData *)QString::fromAscii_helper("y",1);
    if (1 < *(uint *)local_6e4) {
      QMap<QString,double>::detach_helper((QMap<QString,double> *)&local_6e4);
    }
    iVar2 = QMapData<QString,double>::findNode(local_6e4,(QString *)&local_69c);
    if (iVar2 == 0) {
      if (1 < *(uint *)local_6e4) {
        QMap<QString,double>::detach_helper((QMap<QString,double> *)&local_6e4);
      }
      pQVar31 = local_6e4 + 8;
      if (*(QMapData<QString,double> **)(local_6e4 + 0xc) != (QMapData<QString,double> *)0x0) {
        pQVar32 = (QMapData<QString,double> *)0x0;
        pQVar31 = *(QMapData<QString,double> **)(local_6e4 + 0xc);
        while( true ) {
          iVar2 = operator<((QString *)(pQVar31 + 0xc),(QString *)&local_69c);
          if (iVar2 == 0) {
            pQVar8 = *(QMapData<QString,double> **)(pQVar31 + 4);
            pQVar32 = pQVar31;
          }
          else {
            pQVar8 = *(QMapData<QString,double> **)(pQVar31 + 8);
          }
          if (pQVar8 == (QMapData<QString,double> *)0x0) break;
          pQVar31 = pQVar8;
        }
        if ((pQVar32 != (QMapData<QString,double> *)0x0) &&
           (iVar2 = operator<((QString *)&local_69c,(QString *)(pQVar32 + 0xc)), iVar2 == 0)) {
          pQVar31 = pQVar32 + 0x10;
          *(uint *)pQVar31 = 0;
          *(uint *)(pQVar32 + 0x14) = 0;
          goto LAB_0001a5b8;
        }
      }
      iVar2 = QMapDataBase::createNode((int)local_6e4,0x18,(QMapNodeBase *)0x8,SUB41(pQVar31,0));
      if ((iVar2 != -0xc) &&
         (iVar29 = *(int *)local_69c, *(QArrayData **)(iVar2 + 0xc) = local_69c, 1 < iVar29 + 1U)) {
        do {
          bVar1 = (bool)hasExclusiveAccess(local_69c);
        } while (!bVar1);
        *(int *)local_69c = *(int *)local_69c + 1;
      }
      pQVar31 = (QMapData<QString,double> *)(iVar2 + 0x10);
      if (pQVar31 != (QMapData<QString,double> *)0x0) {
        *(undefined4 *)(iVar2 + 0x10) = 0;
        *(undefined4 *)(iVar2 + 0x14) = 0;
      }
    }
    else {
      pQVar31 = (QMapData<QString,double> *)(iVar2 + 0x10);
    }
LAB_0001a5b8:
    *(uint *)pQVar31 = 0;
    *(uint *)(pQVar31 + 4) = 0;
    QString::~QString((QString *)&local_69c);
    local_69c = (QArrayData *)QString::fromAscii_helper("w",1);
    if (1 < *(uint *)local_6e4) {
      QMap<QString,double>::detach_helper((QMap<QString,double> *)&local_6e4);
    }
    iVar2 = QMapData<QString,double>::findNode(local_6e4,(QString *)&local_69c);
    if (iVar2 == 0) {
      if (1 < *(uint *)local_6e4) {
        QMap<QString,double>::detach_helper((QMap<QString,double> *)&local_6e4);
      }
      pQVar31 = local_6e4 + 8;
      if (*(QMapData<QString,double> **)(local_6e4 + 0xc) != (QMapData<QString,double> *)0x0) {
        pQVar32 = (QMapData<QString,double> *)0x0;
        pQVar31 = *(QMapData<QString,double> **)(local_6e4 + 0xc);
        while( true ) {
          iVar2 = operator<((QString *)(pQVar31 + 0xc),(QString *)&local_69c);
          if (iVar2 == 0) {
            pQVar8 = *(QMapData<QString,double> **)(pQVar31 + 4);
            pQVar32 = pQVar31;
          }
          else {
            pQVar8 = *(QMapData<QString,double> **)(pQVar31 + 8);
          }
          if (pQVar8 == (QMapData<QString,double> *)0x0) break;
          pQVar31 = pQVar8;
        }
        if ((pQVar32 != (QMapData<QString,double> *)0x0) &&
           (iVar2 = operator<((QString *)&local_69c,(QString *)(pQVar32 + 0xc)), iVar2 == 0)) {
          pQVar31 = pQVar32 + 0x10;
          *(uint *)pQVar31 = 0;
          *(uint *)(pQVar32 + 0x14) = 0;
          goto LAB_0001a614;
        }
      }
      iVar2 = QMapDataBase::createNode((int)local_6e4,0x18,(QMapNodeBase *)0x8,SUB41(pQVar31,0));
      if ((iVar2 != -0xc) &&
         (iVar29 = *(int *)local_69c, *(QArrayData **)(iVar2 + 0xc) = local_69c, 1 < iVar29 + 1U)) {
        do {
          bVar1 = (bool)hasExclusiveAccess(local_69c);
        } while (!bVar1);
        *(int *)local_69c = *(int *)local_69c + 1;
      }
      pQVar31 = (QMapData<QString,double> *)(iVar2 + 0x10);
      if (pQVar31 != (QMapData<QString,double> *)0x0) {
        *(undefined4 *)(iVar2 + 0x10) = 0;
        *(undefined4 *)(iVar2 + 0x14) = 0;
      }
    }
    else {
      pQVar31 = (QMapData<QString,double> *)(iVar2 + 0x10);
    }
LAB_0001a614:
    *(uint *)pQVar31 = 0;
    *(uint *)(pQVar31 + 4) = 0x3ff00000;
    QString::~QString((QString *)&local_69c);
    local_69c = (QArrayData *)QString::fromAscii_helper("h",1);
    if (1 < *(uint *)local_6e4) {
      QMap<QString,double>::detach_helper((QMap<QString,double> *)&local_6e4);
    }
    iVar2 = QMapData<QString,double>::findNode(local_6e4,(QString *)&local_69c);
    if (iVar2 == 0) {
      if (1 < *(uint *)local_6e4) {
        QMap<QString,double>::detach_helper((QMap<QString,double> *)&local_6e4);
      }
      pQVar31 = local_6e4 + 8;
      if (*(QMapData<QString,double> **)(local_6e4 + 0xc) != (QMapData<QString,double> *)0x0) {
        pQVar32 = (QMapData<QString,double> *)0x0;
        pQVar31 = *(QMapData<QString,double> **)(local_6e4 + 0xc);
        while( true ) {
          iVar2 = operator<((QString *)(pQVar31 + 0xc),(QString *)&local_69c);
          if (iVar2 == 0) {
            pQVar8 = *(QMapData<QString,double> **)(pQVar31 + 4);
            pQVar32 = pQVar31;
          }
          else {
            pQVar8 = *(QMapData<QString,double> **)(pQVar31 + 8);
          }
          if (pQVar8 == (QMapData<QString,double> *)0x0) break;
          pQVar31 = pQVar8;
        }
        if ((pQVar32 != (QMapData<QString,double> *)0x0) &&
           (iVar2 = operator<((QString *)&local_69c,(QString *)(pQVar32 + 0xc)), iVar2 == 0)) {
          pQVar31 = pQVar32 + 0x10;
          *(uint *)pQVar31 = 0;
          *(uint *)(pQVar32 + 0x14) = 0;
          goto LAB_0001a674;
        }
      }
      iVar2 = QMapDataBase::createNode((int)local_6e4,0x18,(QMapNodeBase *)0x8,SUB41(pQVar31,0));
      if ((iVar2 != -0xc) &&
         (iVar29 = *(int *)local_69c, *(QArrayData **)(iVar2 + 0xc) = local_69c, 1 < iVar29 + 1U)) {
        do {
          bVar1 = (bool)hasExclusiveAccess(local_69c);
        } while (!bVar1);
        *(int *)local_69c = *(int *)local_69c + 1;
      }
      pQVar31 = (QMapData<QString,double> *)(iVar2 + 0x10);
      if (pQVar31 != (QMapData<QString,double> *)0x0) {
        *(undefined4 *)(iVar2 + 0x10) = 0;
        *(undefined4 *)(iVar2 + 0x14) = 0;
      }
    }
    else {
      pQVar31 = (QMapData<QString,double> *)(iVar2 + 0x10);
    }
LAB_0001a674:
    iVar2 = *(int *)local_69c;
    *(uint *)pQVar31 = 0;
    *(uint *)(pQVar31 + 4) = 0x3ff00000;
    if (iVar2 == 0) {
LAB_0001b22c:
      QArrayData::deallocate(local_69c,2,4);
    }
    else if (iVar2 != -1) {
      do {
        iVar2 = *(int *)local_69c;
        bVar1 = (bool)hasExclusiveAccess(local_69c);
      } while (!bVar1);
      *(int *)local_69c = iVar2 + -1;
      if (iVar2 + -1 == 0) goto LAB_0001b22c;
    }
    UIFwkTelecoding::write_cfg((QMap *)&local_6e4,(QRect *)&DAT_0001e8a8);
  }
LAB_0001aaa4:
  uVar3 = logger::qtlogging::QLogger::getInstance();
  local_69c = (QArrayData *)QString::fromAscii_helper("UITc",4);
  logger::qtlogging::QLogger::log((LogBuffer *)local_f8,uVar3,&local_69c,4);
  thread_id::thread_id((thread_id *)&local_6b8);
  pLVar4 = (LogBuffer *)operator<<((LogBuffer *)local_f8,(thread_id *)&local_6b8);
  pLVar4 = (LogBuffer *)
           logger::LogBuffer::operator<<(pLVar4,"sint_t InstallCodingData(const str_t**, uint32_t)")
  ;
  logger::LogBuffer::operator<<(pLVar4,"Before returning");
  if ((allocator *)(local_6b8 + -0xc) != paVar35) {
    piVar11 = (int *)(local_6b8 + -4);
    if (ppuVar36[0x82] == (undefined *)0x0) {
      iVar2 = *(int *)(local_6b8 + -4);
      *(int *)(local_6b8 + -4) = iVar2 + -1;
    }
    else {
      DataMemoryBarrier(0xf);
      do {
        iVar2 = *piVar11;
        bVar1 = (bool)hasExclusiveAccess(piVar11);
      } while (!bVar1);
      *piVar11 = iVar2 + -1;
      DataMemoryBarrier(0xf);
    }
    if (iVar2 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_6b8 + -0xc));
    }
  }
  logger::LogBuffer::~LogBuffer((LogBuffer *)local_f8);
  if (*(int *)local_69c == 0) {
LAB_0001ab4c:
    QArrayData::deallocate(local_69c,2,4);
  }
  else if (*(int *)local_69c != -1) {
    do {
      iVar2 = *(int *)local_69c;
      bVar1 = (bool)hasExclusiveAccess(local_69c);
    } while (!bVar1);
    *(int *)local_69c = iVar2 + -1;
    if (iVar2 + -1 == 0) goto LAB_0001ab4c;
  }
  uVar3 = UIFwkTelecoding::convert_errorCode(local_718);
  pQVar31 = local_6e4;
  if (*(int *)local_6e4 != 0) {
    if (*(int *)local_6e4 == -1) goto LAB_0001aba0;
    do {
      iVar2 = *(int *)local_6e4;
      bVar1 = (bool)hasExclusiveAccess(local_6e4);
    } while (!bVar1);
    *(int *)local_6e4 = iVar2 + -1;
    if (iVar2 + -1 != 0) goto LAB_0001aba0;
  }
  if (*(QMapNode<QString,double> **)(local_6e4 + 0xc) != (QMapNode<QString,double> *)0x0) {
    QMapNode<QString,double>::destroySubTree(*(QMapNode<QString,double> **)(local_6e4 + 0xc));
    QMapDataBase::freeTree((QMapNodeBase *)pQVar31,*(int *)(pQVar31 + 0xc));
  }
  QMapDataBase::freeData((QMapDataBase *)pQVar31);
LAB_0001aba0:
  std::
  _Rb_tree<char_const*,std::pair<char_const*const,int(*)()>,std::_Select1st<std::pair<char_const*const,int(*)()>>,std::less<char_const*>,std::allocator<std::pair<char_const*const,int(*)()>>>
  ::_M_erase(a_Stack_694,local_68c);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar3);
  }
  return;
code_r0x00019a70:
  local_770 = (_Rb_tree_node *)std::_Rb_tree_increment((_Rb_tree_node_base *)local_770);
  if (local_770 == p_Var15) goto LAB_0001a290;
  goto LAB_00019a88;
}



//==== ~QString @ 0001c690 size=140

/* QString::~QString() */

void __thiscall QString::~QString(QString *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)this;
  if (*(int *)pQVar3 != 0) {
    if (*(int *)pQVar3 == -1) goto LAB_0001c6d0;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0001c6d0;
    pQVar3 = *(QArrayData **)this;
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0001c6d0:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~stringbuf @ 0001c724 size=220

/* WARNING: Removing unreachable block (ram,0x0001c7ec) */
/* std::stringbuf::~stringbuf() */

void __thiscall std::stringbuf::~stringbuf(stringbuf *this)

{
  bool bVar1;
  int iVar2;
  allocator *paVar3;
  int *piVar4;
  int iVar5;
  
  iVar2 = __stack_chk_guard;
  paVar3 = (allocator *)(*(int *)(this + 0x24) + -0xc);
  *(code **)this = strlen;
  if (paVar3 != (allocator *)&string::_Rep::_S_empty_rep_storage) {
    piVar4 = (int *)(*(int *)(this + 0x24) + -4);
    DataMemoryBarrier(0xf);
    do {
      iVar5 = *piVar4;
      bVar1 = (bool)hasExclusiveAccess(piVar4);
    } while (!bVar1);
    *piVar4 = iVar5 + -1;
    DataMemoryBarrier(0xf);
    if (iVar5 < 1) {
      std::string::_Rep::_M_destroy(paVar3);
    }
  }
  *(code **)this = std::ostream::_M_insert<unsigned_long>;
  std::locale::~locale((locale *)(this + 0x1c));
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~stringbuf @ 0001c818 size=228

/* WARNING: Removing unreachable block (ram,0x0001c8e8) */
/* std::stringbuf::~stringbuf() */

void __thiscall std::stringbuf::~stringbuf(stringbuf *this)

{
  bool bVar1;
  int iVar2;
  allocator *paVar3;
  int *piVar4;
  int iVar5;
  
  iVar2 = __stack_chk_guard;
  paVar3 = (allocator *)(*(int *)(this + 0x24) + -0xc);
  *(code **)this = strlen;
  if (paVar3 != (allocator *)&string::_Rep::_S_empty_rep_storage) {
    piVar4 = (int *)(*(int *)(this + 0x24) + -4);
    DataMemoryBarrier(0xf);
    do {
      iVar5 = *piVar4;
      bVar1 = (bool)hasExclusiveAccess(piVar4);
    } while (!bVar1);
    *piVar4 = iVar5 + -1;
    DataMemoryBarrier(0xf);
    if (iVar5 < 1) {
      std::string::_Rep::_M_destroy(paVar3);
    }
  }
  *(code **)this = std::ostream::_M_insert<unsigned_long>;
  std::locale::~locale((locale *)(this + 0x1c));
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~QByteArray @ 0001c914 size=140

/* QByteArray::~QByteArray() */

void __thiscall QByteArray::~QByteArray(QByteArray *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)this;
  if (*(int *)pQVar3 != 0) {
    if (*(int *)pQVar3 == -1) goto LAB_0001c954;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0001c954;
    pQVar3 = *(QArrayData **)this;
  }
  QArrayData::deallocate(pQVar3,1,4);
LAB_0001c954:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== QString @ 0001c9a8 size=108

/* QString::QString(char const*) */

void __thiscall QString::QString(QString *this,char *param_1)

{
  int iVar1;
  size_t sVar2;
  undefined4 uVar3;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    sVar2 = 0xffffffff;
  }
  else {
    sVar2 = strlen(param_1);
  }
  uVar3 = ::QString::fromAscii_helper(param_1,sVar2);
  *(undefined4 *)this = uVar3;
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== _M_erase @ 0001ca1c size=112

/* std::_Rb_tree<char const*, std::pair<char const* const, int (*)()>,
   std::_Select1st<std::pair<char const* const, int (*)()> >, std::less<char const*>,
   std::allocator<std::pair<char const* const, int (*)()> >
   >::_M_erase(std::_Rb_tree_node<std::pair<char const* const, int (*)()> >*) */

void __thiscall
std::
_Rb_tree<char_const*,std::pair<char_const*const,int(*)()>,std::_Select1st<std::pair<char_const*const,int(*)()>>,std::less<char_const*>,std::allocator<std::pair<char_const*const,int(*)()>>>
::_M_erase(_Rb_tree<char_const*,std::pair<char_const*const,int(*)()>,std::_Select1st<std::pair<char_const*const,int(*)()>>,std::less<char_const*>,std::allocator<std::pair<char_const*const,int(*)()>>>
           *this,_Rb_tree_node *param_1)

{
  int iVar1;
  _Rb_tree_node *p_Var2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 != (_Rb_tree_node *)0x0) {
    while( true ) {
      _M_erase(this,*(_Rb_tree_node **)(param_1 + 0xc));
      p_Var2 = *(_Rb_tree_node **)(param_1 + 8);
      operator_delete(param_1);
      if (p_Var2 == (_Rb_tree_node *)0x0) break;
      param_1 = p_Var2;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== findNode @ 0001ca94 size=164

/* QMapData<QString, double>::findNode(QString const&) const */

void __thiscall QMapData<QString,double>::findNode(QMapData<QString,double> *this,QString *param_1)

{
  int iVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  
  iVar1 = __stack_chk_guard;
  iVar4 = *(int *)(this + 0xc);
  if (iVar4 != 0) {
    iVar3 = iVar4;
    iVar4 = 0;
    do {
      iVar2 = operator<((QString *)(iVar3 + 0xc),param_1);
      if (iVar2 == 0) {
        iVar2 = *(int *)(iVar3 + 4);
        iVar4 = iVar3;
      }
      else {
        iVar2 = *(int *)(iVar3 + 8);
      }
      iVar3 = iVar2;
    } while (iVar2 != 0);
    if ((iVar4 == 0) || (iVar3 = operator<(param_1,(QString *)(iVar4 + 0xc)), iVar3 != 0)) {
      iVar4 = 0;
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar4);
  }
  return;
}



//==== destroySubTree @ 0001cb40 size=168

/* QMapNode<QString, double>::destroySubTree() */

void __thiscall QMapNode<QString,double>::destroySubTree(QMapNode<QString,double> *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  do {
    pQVar3 = *(QArrayData **)(this + 0xc);
    if (*(int *)pQVar3 == 0) {
LAB_0001cb68:
      QArrayData::deallocate(pQVar3,2,4);
    }
    else if (*(int *)pQVar3 != -1) {
      do {
        iVar4 = *(int *)pQVar3;
        bVar1 = (bool)hasExclusiveAccess(pQVar3);
      } while (!bVar1);
      *(int *)pQVar3 = iVar4 + -1;
      if (iVar4 + -1 == 0) {
        pQVar3 = *(QArrayData **)(this + 0xc);
        goto LAB_0001cb68;
      }
    }
    if (*(QMapNode<QString,double> **)(this + 4) != (QMapNode<QString,double> *)0x0) {
      destroySubTree(*(QMapNode<QString,double> **)(this + 4));
    }
    this = *(QMapNode<QString,double> **)(this + 8);
    if (this == (QMapNode<QString,double> *)0x0) {
      if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
        __stack_chk_fail();
      }
      return;
    }
  } while( true );
}



//==== ~QMap @ 0001cbf0 size=168

/* QMap<QString, double>::~QMap() */

void __thiscall QMap<QString,double>::~QMap(QMap<QString,double> *this)

{
  bool bVar1;
  int iVar2;
  QMapNodeBase *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QMapNodeBase **)this;
  if (*(int *)pQVar3 != 0) {
    if (*(int *)pQVar3 == -1) goto LAB_0001cc4c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0001cc4c;
    pQVar3 = *(QMapNodeBase **)this;
  }
  if (*(QMapNode<QString,double> **)(pQVar3 + 0xc) != (QMapNode<QString,double> *)0x0) {
    QMapNode<QString,double>::destroySubTree(*(QMapNode<QString,double> **)(pQVar3 + 0xc));
    QMapDataBase::freeTree(pQVar3,*(int *)(pQVar3 + 0xc));
  }
  QMapDataBase::freeData((QMapDataBase *)pQVar3);
LAB_0001cc4c:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== _M_get_insert_unique_pos @ 0001cca0 size=224

/* std::_Rb_tree<char const*, std::pair<char const* const, int (*)()>,
   std::_Select1st<std::pair<char const* const, int (*)()> >, std::less<char const*>,
   std::allocator<std::pair<char const* const, int (*)()> > >::_M_get_insert_unique_pos(char const*
   const&) */

void std::
     _Rb_tree<char_const*,std::pair<char_const*const,int(*)()>,std::_Select1st<std::pair<char_const*const,int(*)()>>,std::less<char_const*>,std::allocator<std::pair<char_const*const,int(*)()>>>
     ::_M_get_insert_unique_pos(char **param_1)

{
  int iVar1;
  int in_r1;
  uint *in_r2;
  _Rb_tree_node_base *p_Var2;
  uint uVar3;
  _Rb_tree_node_base *p_Var4;
  uint uVar5;
  
  iVar1 = __stack_chk_guard;
  if (*(_Rb_tree_node_base **)(in_r1 + 8) == (_Rb_tree_node_base *)0x0) {
    p_Var4 = (_Rb_tree_node_base *)(in_r1 + 4);
LAB_0001cd48:
    if (*(_Rb_tree_node_base **)(in_r1 + 0xc) == p_Var4) {
      param_1[1] = (char *)p_Var4;
      *param_1 = (char *)0x0;
      goto LAB_0001cd2c;
    }
    p_Var2 = (_Rb_tree_node_base *)std::_Rb_tree_decrement(p_Var4);
    uVar5 = *in_r2;
    uVar3 = *(uint *)(p_Var2 + 0x10);
  }
  else {
    uVar5 = *in_r2;
    p_Var4 = *(_Rb_tree_node_base **)(in_r1 + 8);
    while( true ) {
      uVar3 = *(uint *)(p_Var4 + 0x10);
      if (uVar5 < uVar3) {
        p_Var2 = *(_Rb_tree_node_base **)(p_Var4 + 8);
      }
      else {
        p_Var2 = *(_Rb_tree_node_base **)(p_Var4 + 0xc);
      }
      if (p_Var2 == (_Rb_tree_node_base *)0x0) break;
      p_Var4 = p_Var2;
    }
    if (uVar5 < uVar3) goto LAB_0001cd48;
    p_Var2 = p_Var4;
  }
  if (uVar3 < uVar5) {
    param_1[1] = (char *)p_Var4;
    *param_1 = (char *)0x0;
  }
  else {
    *param_1 = (char *)p_Var2;
    param_1[1] = (char *)0x0;
  }
LAB_0001cd2c:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== _M_emplace_hint_unique<std::piecewise_construct_t_const&,std::tuple<char_const*&&>,std::tuple<>> @ 0001cd88 size=432

/* std::_Rb_tree_iterator<std::pair<char const* const, int (*)()> > std::_Rb_tree<char const*,
   std::pair<char const* const, int (*)()>, std::_Select1st<std::pair<char const* const, int (*)()>
   >, std::less<char const*>, std::allocator<std::pair<char const* const, int (*)()> >
   >::_M_emplace_hint_unique<std::piecewise_construct_t const&, std::tuple<char const*&&>,
   std::tuple<> >(std::_Rb_tree_const_iterator<std::pair<char const* const, int (*)()> >,
   std::piecewise_construct_t const&, std::tuple<char const*&&>&&, std::tuple<>&&) */

void std::
     _Rb_tree<char_const*,std::pair<char_const*const,int(*)()>,std::_Select1st<std::pair<char_const*const,int(*)()>>,std::less<char_const*>,std::allocator<std::pair<char_const*const,int(*)()>>>
     ::
     _M_emplace_hint_unique<std::piecewise_construct_t_const&,std::tuple<char_const*&&>,std::tuple<>>
               (int param_1,_Rb_tree_node_base *param_2,undefined4 param_3,undefined4 *param_4)

{
  bool bVar1;
  _Rb_tree_node_base *p_Var2;
  _Rb_tree_node_base *p_Var3;
  _Rb_tree_node_base *p_Var4;
  _Rb_tree_node_base *p_Var5;
  uint uVar6;
  undefined4 uVar7;
  uint uVar8;
  _Rb_tree_node_base *p_Stack_34;
  _Rb_tree_node_base *p_Stack_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  p_Var2 = operator_new(0x18);
  if (p_Var2 != (_Rb_tree_node_base *)0x0) {
    param_4 = (undefined4 *)*param_4;
    *(undefined4 *)(p_Var2 + 4) = 0;
    *(undefined4 *)(p_Var2 + 8) = 0;
    *(undefined4 *)(p_Var2 + 0xc) = 0;
    uVar7 = *param_4;
    *(undefined4 *)p_Var2 = 0;
    *(undefined4 *)(p_Var2 + 0x14) = 0;
    *(undefined4 *)(p_Var2 + 0x10) = uVar7;
  }
  p_Var5 = (_Rb_tree_node_base *)(param_1 + 4);
  if (p_Var5 == param_2) {
    if ((*(int *)(param_1 + 0x14) == 0) ||
       (p_Var3 = *(_Rb_tree_node_base **)(param_1 + 0x10),
       *(uint *)(p_Var2 + 0x10) <= *(uint *)(p_Var3 + 0x10))) {
LAB_0001cee0:
      _M_get_insert_unique_pos((char **)&p_Stack_34);
      param_2 = p_Stack_30;
      if (p_Stack_30 == (_Rb_tree_node_base *)0x0) {
        param_2 = p_Stack_34;
LAB_0001cf00:
        operator_delete(p_Var2);
        goto LAB_0001ce64;
      }
      goto LAB_0001ce38;
    }
LAB_0001cf10:
    param_2 = p_Var3;
LAB_0001cf14:
    if (p_Var5 == param_2) {
LAB_0001ce40:
      bVar1 = true;
    }
    else {
      bVar1 = *(uint *)(p_Var2 + 0x10) < *(uint *)(param_2 + 0x10);
    }
  }
  else {
    uVar6 = *(uint *)(p_Var2 + 0x10);
    uVar8 = *(uint *)(param_2 + 0x10);
    if (uVar6 < uVar8) {
      p_Var4 = param_2;
      if (*(_Rb_tree_node_base **)(param_1 + 0xc) != param_2) {
        p_Var3 = (_Rb_tree_node_base *)std::_Rb_tree_decrement(param_2);
        if (uVar6 <= *(uint *)(p_Var3 + 0x10)) goto LAB_0001cee0;
        p_Var4 = param_2;
        if (*(int *)(p_Var3 + 0xc) == 0) goto LAB_0001cf10;
      }
LAB_0001ce34:
      p_Stack_34 = p_Var4;
      param_2 = p_Stack_34;
LAB_0001ce38:
      if (p_Stack_34 == (_Rb_tree_node_base *)0x0) goto LAB_0001cf14;
      goto LAB_0001ce40;
    }
    if (uVar6 == uVar8) goto LAB_0001cf00;
    p_Var3 = *(_Rb_tree_node_base **)(param_1 + 0x10);
    if (p_Var3 == param_2) goto LAB_0001cf10;
    p_Var4 = (_Rb_tree_node_base *)std::_Rb_tree_increment(param_2);
    if (*(uint *)(p_Var4 + 0x10) <= uVar6) goto LAB_0001cee0;
    if (*(int *)(param_2 + 0xc) != 0) goto LAB_0001ce34;
    bVar1 = uVar6 < uVar8;
  }
  std::_Rb_tree_insert_and_rebalance(bVar1,p_Var2,param_2,p_Var5);
  *(int *)(param_1 + 0x14) = *(int *)(param_1 + 0x14) + 1;
  param_2 = p_Var2;
LAB_0001ce64:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_2);
  }
  return;
}



//==== copy @ 0001cf40 size=280

/* QMapNode<QString, double>::copy(QMapData<QString, double>*) const */

void __thiscall QMapNode<QString,double>::copy(QMapNode<QString,double> *this,QMapData *param_1)

{
  bool bVar1;
  int iVar2;
  uint *puVar3;
  int iVar4;
  QMapNode<QString,double> *this_00;
  uint *puVar5;
  int *piVar6;
  uint uVar7;
  
  iVar2 = __stack_chk_guard;
  puVar3 = (uint *)QMapDataBase::createNode((int)param_1,0x18,(QMapNodeBase *)0x8,false);
  if (puVar3 != (uint *)0xfffffff4) {
    piVar6 = *(int **)(this + 0xc);
    iVar4 = *piVar6;
    puVar3[3] = (uint)piVar6;
    if (1 < iVar4 + 1U) {
      do {
        bVar1 = (bool)hasExclusiveAccess(piVar6);
      } while (!bVar1);
      *piVar6 = *piVar6 + 1;
    }
  }
  this_00 = *(QMapNode<QString,double> **)(this + 4);
  if (puVar3 != (uint *)0xfffffff0) {
    uVar7 = *(uint *)(this + 0x14);
    puVar3[4] = *(uint *)(this + 0x10);
    puVar3[5] = uVar7;
  }
  if ((*(uint *)this & 1) == 0) {
    uVar7 = *puVar3 & 0xfffffffe;
  }
  else {
    uVar7 = *puVar3 | 1;
  }
  *puVar3 = uVar7;
  if (this_00 == (QMapNode<QString,double> *)0x0) {
    puVar3[1] = 0;
  }
  else {
    puVar5 = (uint *)copy(this_00,param_1);
    uVar7 = *puVar5;
    puVar3[1] = (uint)puVar5;
    *puVar5 = (uint)puVar3 | uVar7 & 3;
  }
  if (*(QMapNode<QString,double> **)(this + 8) == (QMapNode<QString,double> *)0x0) {
    puVar3[2] = 0;
  }
  else {
    puVar5 = (uint *)copy(*(QMapNode<QString,double> **)(this + 8),param_1);
    uVar7 = *puVar5;
    puVar3[2] = (uint)puVar5;
    *puVar5 = (uint)puVar3 | uVar7 & 3;
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(puVar3);
  }
  return;
}



//==== detach_helper @ 0001d060 size=244

/* QMap<QString, double>::detach_helper() */

void __thiscall QMap<QString,double>::detach_helper(QMap<QString,double> *this)

{
  bool bVar1;
  int iVar2;
  QMapData *pQVar3;
  uint *puVar4;
  int iVar5;
  uint uVar6;
  QMapNodeBase *pQVar7;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = (QMapData *)QMapDataBase::createData();
  pQVar7 = *(QMapNodeBase **)this;
  if (*(QMapNode<QString,double> **)(pQVar7 + 0xc) != (QMapNode<QString,double> *)0x0) {
    puVar4 = (uint *)QMapNode<QString,double>::copy
                               (*(QMapNode<QString,double> **)(pQVar7 + 0xc),pQVar3);
    pQVar7 = *(QMapNodeBase **)this;
    uVar6 = *puVar4;
    *(uint **)(pQVar3 + 0xc) = puVar4;
    *puVar4 = uVar6 & 3 | (uint)(pQVar3 + 8);
  }
  if (*(int *)pQVar7 != 0) {
    if (*(int *)pQVar7 == -1) goto LAB_0001d0f4;
    do {
      iVar5 = *(int *)pQVar7;
      bVar1 = (bool)hasExclusiveAccess(pQVar7);
    } while (!bVar1);
    *(int *)pQVar7 = iVar5 + -1;
    if (iVar5 + -1 != 0) goto LAB_0001d0f4;
    pQVar7 = *(QMapNodeBase **)this;
  }
  if (*(QMapNode<QString,double> **)(pQVar7 + 0xc) != (QMapNode<QString,double> *)0x0) {
    QMapNode<QString,double>::destroySubTree(*(QMapNode<QString,double> **)(pQVar7 + 0xc));
    QMapDataBase::freeTree(pQVar7,*(int *)(pQVar7 + 0xc));
  }
  QMapDataBase::freeData((QMapDataBase *)pQVar7);
LAB_0001d0f4:
  *(QMapData **)this = pQVar3;
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  QMapDataBase::recalcMostLeftNode();
  return;
}



//==== operator[] @ 0001d150 size=372

/* QMap<QString, double>::operator[](QString const&) */

void __thiscall QMap<QString,double>::operator[](QMap<QString,double> *this,QString *param_1)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  uint *puVar4;
  QMapData<QString,double> *this_00;
  int *piVar5;
  uint *puVar6;
  int iVar7;
  uint *puVar8;
  
  iVar2 = __stack_chk_guard;
  this_00 = *(QMapData<QString,double> **)this;
  if (1 < *(uint *)this_00) {
    detach_helper(this);
    this_00 = *(QMapData<QString,double> **)this;
  }
  iVar3 = QMapData<QString,double>::findNode(this_00,param_1);
  if (iVar3 == 0) {
    puVar4 = *(uint **)this;
    if (1 < *puVar4) {
      detach_helper(this);
      puVar4 = *(uint **)this;
    }
    if ((uint *)puVar4[3] == (uint *)0x0) {
      puVar6 = puVar4 + 2;
    }
    else {
      puVar8 = (uint *)0x0;
      puVar6 = (uint *)puVar4[3];
      while( true ) {
        iVar3 = operator<((QString *)(puVar6 + 3),param_1);
        if (iVar3 == 0) {
          puVar4 = (uint *)puVar6[1];
          puVar8 = puVar6;
        }
        else {
          puVar4 = (uint *)puVar6[2];
        }
        if (puVar4 == (uint *)0x0) break;
        puVar6 = puVar4;
      }
      if ((puVar8 != (uint *)0x0) &&
         (iVar3 = operator<(param_1,(QString *)(puVar8 + 3)), iVar3 == 0)) {
        puVar4 = puVar8 + 4;
        *puVar4 = 0;
        puVar8[5] = 0;
        goto LAB_0001d1a8;
      }
      puVar4 = *(uint **)this;
    }
    iVar3 = QMapDataBase::createNode((int)puVar4,0x18,(QMapNodeBase *)0x8,SUB41(puVar6,0));
    if (iVar3 != -0xc) {
      piVar5 = *(int **)param_1;
      iVar7 = *piVar5;
      *(int **)(iVar3 + 0xc) = piVar5;
      if (1 < iVar7 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(piVar5);
        } while (!bVar1);
        *piVar5 = *piVar5 + 1;
      }
    }
    puVar4 = (uint *)(iVar3 + 0x10);
    if (puVar4 != (uint *)0x0) {
      *(undefined4 *)(iVar3 + 0x10) = 0;
      *(undefined4 *)(iVar3 + 0x14) = 0;
    }
  }
  else {
    puVar4 = (uint *)(iVar3 + 0x10);
  }
LAB_0001d1a8:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(puVar4);
  }
  return;
}



//==== _S_construct<char*> @ 0001d2cc size=232

/* char* std::string::_S_construct<char*>(char*, char*, std::allocator<char> const&,
   std::forward_iterator_tag) */

char * std::string::_S_construct<char*>(undefined1 *param_1,undefined1 *param_2,allocator *param_3)

{
  int iVar1;
  uint *puVar2;
  uint *__dest;
  size_t __n;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == param_2) {
    __dest = &QMapDataBase::shared_null;
  }
  else {
    if (param_1 == (undefined1 *)0x0) {
      if (param_2 != (undefined1 *)0x0) {
        std::__throw_logic_error("basic_string::_S_construct null not valid");
        goto LAB_0001d3b0;
      }
      puVar2 = (uint *)std::string::_Rep::_S_create(0,0,param_3);
      __dest = puVar2 + 3;
      __n = 0;
LAB_0001d374:
      __dest = memcpy(__dest,param_1,__n);
    }
    else {
      __n = (int)param_2 - (int)param_1;
      puVar2 = (uint *)std::string::_Rep::_S_create(__n,0,param_3);
      __dest = puVar2 + 3;
      if (__n != 1) goto LAB_0001d374;
      *(undefined1 *)(puVar2 + 3) = *param_1;
    }
    if (puVar2 != &_Rep::_S_empty_rep_storage) {
      *puVar2 = __n;
      puVar2[2] = 0;
      *(char *)((int)__dest + __n) = '\0';
    }
  }
  if (iVar1 == __stack_chk_guard) {
    return (char *)__dest;
  }
LAB_0001d3b0:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail();
}



//==== thread_id @ 0001d3c4 size=1352

/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x0001d744 */
/* WARNING: Removing unreachable block (ram,0x0001d91c) */
/* WARNING: Removing unreachable block (ram,0x0001d908) */
/* WARNING: Removing unreachable block (ram,0x0001d994) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* WARNING: Restarted to delay deadcode elimination for space: register */
/* thread_id::thread_id() */

void __thiscall thread_id::thread_id(thread_id *this)

{
  bool bVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  uint uVar4;
  allocator *paVar5;
  code *pcVar6;
  allocator *paVar7;
  int iVar8;
  code *pcVar9;
  int iVar10;
  int *piVar11;
  undefined1 auStack_f4 [4];
  undefined4 *local_f0;
  char *local_ec;
  code *local_e8 [2];
  code *local_e0 [3];
  uint local_d4 [5];
  locale alStack_c0 [4];
  undefined4 local_bc;
  undefined4 *local_b8;
  code *local_b4 [18];
  char acStack_6c [8];
  undefined4 auStack_64 [8];
  undefined4 local_44;
  undefined1 local_40;
  undefined1 local_3f;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  undefined4 local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  *(undefined4 **)this = &QMapDataBase::shared_null;
  std::ios_base::ios_base((ios_base *)local_b4);
  pcVar6 = _operator<<;
  local_40 = 0;
  local_44 = 0;
  local_b4[0] = QObject::childEvent;
  local_3f = 0;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  local_30 = 0;
  local_e8[0] = _operator<<;
  *(undefined4 *)((int)local_e8 + *(int *)(_operator<< + -0xc)) = _createNode;
  local_e8[1] = (code *)0x0;
  std::ios::init((streambuf *)((int)local_e8 + *(int *)(pcVar6 + -0xc)));
  local_e0[0] = _strcmp;
  iVar8 = *(int *)(_strcmp + -0xc);
  *(undefined4 *)((ostream *)local_e0 + iVar8) = _clear;
  std::ios::init((streambuf *)((ostream *)local_e0 + iVar8));
  *(undefined4 *)((int)local_e8 + *(int *)(___gxx_personality_v0 + -0xc)) = _swap;
  local_e8[0] = std::ios_base::~ios_base;
  local_b4[0] = logger::LogBuffer::~LogBuffer;
  local_e0[0] = QObject::disconnectNotify;
  local_e0[2] = (code *)0x0;
  local_e0[1] = std::ostream::_M_insert<unsigned_long>;
  local_d4[0] = 0;
  local_d4[1] = 0;
  local_d4[2] = 0;
  local_d4[3] = 0;
  local_d4[4] = 0;
  std::locale::locale(alStack_c0);
  local_bc = 0x18;
  local_e0[1] = strlen;
  local_b8 = &QMapDataBase::shared_null;
  std::ios::init((streambuf *)local_b4);
  std::__ostream_insert<char,std::char_traits<char>>((ostream *)local_e0,"0x",2);
  iVar8 = *(int *)(local_e0[0] + -0xc);
  if (acStack_6c[iVar8 + 1] == '\0') {
    piVar11 = *(int **)((int)auStack_64 + iVar8);
    if (piVar11 != (int *)0x0) {
      if ((char)piVar11[7] == '\0') {
        std::ctype<char>::_M_widen_init();
        (**(code **)(*piVar11 + 0x18))(piVar11,0x20);
      }
      acStack_6c[iVar8] = (char)iVar8;
      acStack_6c[iVar8 + 1] = '\x01';
      goto LAB_0001d5a8;
    }
    std::__throw_bad_cast();
    std::stringstream::~stringstream((stringstream *)local_e8);
    std::string::_Rep::_M_dispose((allocator *)(*(int *)this + -0xc));
    paVar5 = (allocator *)__cxa_end_cleanup();
LAB_0001d8a0:
    paVar7 = paVar5 + 8;
    DataMemoryBarrier(0xf);
    do {
      iVar8 = *(int *)paVar7;
      bVar1 = (bool)hasExclusiveAccess(paVar7);
    } while (!bVar1);
    *(int *)paVar7 = iVar8 + -1;
  }
  else {
LAB_0001d5a8:
    acStack_6c[iVar8] = '0';
    *(undefined4 *)((int)local_e0 + *(int *)(local_e0[0] + -0xc) + 8) = 8;
    uVar4 = *(uint *)((int)local_e0 + *(int *)(local_e0[0] + -0xc) + 0xc) & 0xffffffb5;
    *(uint *)((int)local_e0 + *(int *)(local_e0[0] + -0xc) + 0xc) = uVar4 | 8;
    pthread_self();
    std::ostream::_M_insert<unsigned_long>((ulong)local_e0);
    local_f0 = &QMapDataBase::shared_null;
    if (local_d4[3] == 0) {
      std::string::assign((string *)&local_f0);
      goto LAB_0001d648;
    }
    if (local_d4[3] <= local_d4[1]) {
      local_ec = std::string::_S_construct<char*>(uVar4,local_d4[1],auStack_f4,0);
      std::string::swap((string *)&local_f0);
      paVar5 = (allocator *)(local_ec + -0xc);
      if (paVar5 == (allocator *)&std::string::_Rep::_S_empty_rep_storage) goto LAB_0001d648;
      goto LAB_0001d8a0;
    }
    local_ec = std::string::_S_construct<char*>(uVar4,local_d4[3],auStack_f4,0);
    std::string::swap((string *)&local_f0);
    paVar5 = (allocator *)(local_ec + -0xc);
    if (paVar5 == (allocator *)&std::string::_Rep::_S_empty_rep_storage) goto LAB_0001d648;
    piVar11 = (int *)(local_ec + -4);
    DataMemoryBarrier(0xf);
    do {
      iVar8 = *piVar11;
      bVar1 = (bool)hasExclusiveAccess(piVar11);
    } while (!bVar1);
    *piVar11 = iVar8 + -1;
  }
  DataMemoryBarrier(0xf);
  if (iVar8 < 1) {
    std::string::_Rep::_M_destroy(paVar5);
  }
LAB_0001d648:
  std::string::swap((string *)this);
  if ((allocator *)(local_f0 + -3) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    piVar11 = local_f0 + -1;
    DataMemoryBarrier(0xf);
    do {
      iVar8 = *piVar11;
      bVar1 = (bool)hasExclusiveAccess(piVar11);
    } while (!bVar1);
    *piVar11 = iVar8 + -1;
    DataMemoryBarrier(0xf);
    if (iVar8 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_f0 + -3));
    }
  }
  local_e8[0] = std::ios_base::~ios_base;
  local_e0[1] = strlen;
  local_b4[0] = logger::LogBuffer::~LogBuffer;
  local_e0[0] = QObject::disconnectNotify;
  if ((allocator *)(local_b8 + -3) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    piVar11 = local_b8 + -1;
    DataMemoryBarrier(0xf);
    do {
      iVar8 = *piVar11;
      bVar1 = (bool)hasExclusiveAccess(piVar11);
    } while (!bVar1);
    *piVar11 = iVar8 + -1;
    DataMemoryBarrier(0xf);
    if (iVar8 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_b8 + -3));
    }
  }
  local_e0[1] = std::ostream::_M_insert<unsigned_long>;
  std::locale::~locale(alStack_c0);
  uVar3 = _clear;
  uVar2 = _createNode;
  pcVar6 = _strcmp;
  pcVar9 = _operator<<;
  iVar10 = *(int *)(_strcmp + -0xc);
  iVar8 = *(int *)(_operator<< + -0xc);
  *(undefined4 *)((int)local_e8 + *(int *)(___gxx_personality_v0 + -0xc)) = _swap;
  local_e0[0] = pcVar6;
  *(undefined4 *)((int)local_e0 + iVar10) = uVar3;
  local_e8[0] = pcVar9;
  *(undefined4 *)((int)local_e8 + iVar8) = uVar2;
  local_e8[1] = (code *)0x0;
  local_b4[0] = QObject::childEvent;
  std::ios_base::~ios_base((ios_base *)local_b4);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== operator<< @ 0001d9d0 size=1168

/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x0001dce4 */
/* WARNING: Removing unreachable block (ram,0x0001de4c) */
/* WARNING: Removing unreachable block (ram,0x0001de38) */
/* WARNING: Removing unreachable block (ram,0x0001de24) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* WARNING: Restarted to delay deadcode elimination for space: register */
/* TEMPNAMEPLACEHOLDERVALUE(logger::LogBuffer&, thread_id const&) */

void operator<<(LogBuffer *param_1,thread_id *param_2)

{
  bool bVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  ostream *poVar4;
  allocator *paVar5;
  code *pcVar6;
  int *piVar7;
  int iVar8;
  code *pcVar9;
  int iVar10;
  undefined1 auStack_f4 [4];
  undefined4 *local_f0;
  char *local_ec;
  code *local_e8 [2];
  code *local_e0 [4];
  uint local_d0;
  undefined4 local_cc;
  uint local_c8;
  undefined4 local_c4;
  locale alStack_c0 [4];
  undefined4 local_bc;
  undefined4 *local_b8;
  code *local_b4 [28];
  undefined4 local_44;
  undefined1 local_40;
  undefined1 local_3f;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  undefined4 local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  std::ios_base::ios_base((ios_base *)local_b4);
  pcVar6 = _operator<<;
  local_40 = 0;
  local_44 = 0;
  local_b4[0] = QObject::childEvent;
  local_3f = 0;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  local_30 = 0;
  local_e8[0] = _operator<<;
  *(undefined4 *)((int)local_e8 + *(int *)(_operator<< + -0xc)) = _createNode;
  local_e8[1] = (code *)0x0;
  std::ios::init((streambuf *)((int)local_e8 + *(int *)(pcVar6 + -0xc)));
  local_e0[0] = _strcmp;
  iVar8 = *(int *)(_strcmp + -0xc);
  *(undefined4 *)((ostream *)local_e0 + iVar8) = _clear;
  std::ios::init((streambuf *)((ostream *)local_e0 + iVar8));
  *(undefined4 *)((int)local_e8 + *(int *)(___gxx_personality_v0 + -0xc)) = _swap;
  local_e0[0] = QObject::disconnectNotify;
  local_e8[0] = std::ios_base::~ios_base;
  local_b4[0] = logger::LogBuffer::~LogBuffer;
  local_e0[2] = (code *)0x0;
  local_e0[1] = std::ostream::_M_insert<unsigned_long>;
  local_e0[3] = (code *)0x0;
  local_d0 = 0;
  local_cc = 0;
  local_c8 = 0;
  local_c4 = 0;
  std::locale::locale(alStack_c0);
  local_bc = 0x18;
  local_e0[1] = strlen;
  local_b8 = &QMapDataBase::shared_null;
  std::ios::init((streambuf *)local_b4);
  std::__ostream_insert<char,std::char_traits<char>>((ostream *)local_e0,"tid: ",5);
  poVar4 = std::__ostream_insert<char,std::char_traits<char>>
                     ((ostream *)local_e0,*(char **)param_2,*(int *)(*(char **)param_2 + -0xc));
  std::__ostream_insert<char,std::char_traits<char>>(poVar4,":",1);
  local_f0 = &QMapDataBase::shared_null;
  if (local_c8 == 0) {
    std::string::assign((string *)&local_f0);
  }
  else {
    if (local_d0 < local_c8) {
      local_ec = std::string::_S_construct<char*>(poVar4,local_c8,auStack_f4,0);
      std::string::swap((string *)&local_f0);
      paVar5 = (allocator *)(local_ec + -0xc);
      if (paVar5 == (allocator *)&std::string::_Rep::_S_empty_rep_storage) goto LAB_0001dbe8;
      piVar7 = (int *)(local_ec + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar8 = *piVar7;
        bVar1 = (bool)hasExclusiveAccess(piVar7);
      } while (!bVar1);
      *piVar7 = iVar8 + -1;
    }
    else {
      local_ec = std::string::_S_construct<char*>(poVar4,local_d0,auStack_f4,0);
      std::string::swap((string *)&local_f0);
      paVar5 = (allocator *)(local_ec + -0xc);
      if (paVar5 == (allocator *)&std::string::_Rep::_S_empty_rep_storage) goto LAB_0001dbe8;
      piVar7 = (int *)(local_ec + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar8 = *piVar7;
        bVar1 = (bool)hasExclusiveAccess(piVar7);
      } while (!bVar1);
      *piVar7 = iVar8 + -1;
    }
    DataMemoryBarrier(0xf);
    if (iVar8 < 1) {
      std::string::_Rep::_M_destroy(paVar5);
    }
  }
LAB_0001dbe8:
  logger::LogBuffer::operator<<(param_1,(string *)&local_f0);
  if ((allocator *)(local_f0 + -3) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    piVar7 = local_f0 + -1;
    DataMemoryBarrier(0xf);
    do {
      iVar8 = *piVar7;
      bVar1 = (bool)hasExclusiveAccess(piVar7);
    } while (!bVar1);
    *piVar7 = iVar8 + -1;
    DataMemoryBarrier(0xf);
    if (iVar8 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_f0 + -3));
    }
  }
  local_e8[0] = std::ios_base::~ios_base;
  local_e0[1] = strlen;
  local_b4[0] = logger::LogBuffer::~LogBuffer;
  local_e0[0] = QObject::disconnectNotify;
  if ((allocator *)(local_b8 + -3) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    piVar7 = local_b8 + -1;
    DataMemoryBarrier(0xf);
    do {
      iVar8 = *piVar7;
      bVar1 = (bool)hasExclusiveAccess(piVar7);
    } while (!bVar1);
    *piVar7 = iVar8 + -1;
    DataMemoryBarrier(0xf);
    if (iVar8 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_b8 + -3));
    }
  }
  local_e0[1] = std::ostream::_M_insert<unsigned_long>;
  std::locale::~locale(alStack_c0);
  uVar3 = _clear;
  uVar2 = _createNode;
  pcVar6 = _strcmp;
  pcVar9 = _operator<<;
  iVar10 = *(int *)(_strcmp + -0xc);
  iVar8 = *(int *)(_operator<< + -0xc);
  *(undefined4 *)((int)local_e8 + *(int *)(___gxx_personality_v0 + -0xc)) = _swap;
  local_e0[0] = pcVar6;
  *(undefined4 *)((int)local_e0 + iVar10) = uVar3;
  local_e8[0] = pcVar9;
  *(undefined4 *)((int)local_e8 + iVar8) = uVar2;
  local_e8[1] = (code *)0x0;
  local_b4[0] = QObject::childEvent;
  std::ios_base::~ios_base((ios_base *)local_b4);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== metaObject @ 0001df2c size=112

/* WARNING: Removing unreachable block (ram,0x0001df98) */
/* IServiceManager::metaObject() const */

void __thiscall IServiceManager::metaObject(IServiceManager *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== serviceAdded @ 0001dfa8 size=104

/* IServiceManager::serviceAdded(QString const&, QService::Scope) */

void __thiscall
IServiceManager::serviceAdded(IServiceManager *this,undefined4 param_1,undefined4 param_3)

{
  undefined4 local_24;
  void *local_20;
  undefined4 local_1c;
  undefined4 *local_18;
  int local_14;
  
  local_20 = (void *)0x0;
  local_18 = &local_24;
  local_14 = __stack_chk_guard;
  local_24 = param_3;
  local_1c = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,&local_20);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== serviceRemoved @ 0001e01c size=104

/* IServiceManager::serviceRemoved(QString const&, QService::Scope) */

void __thiscall
IServiceManager::serviceRemoved(IServiceManager *this,undefined4 param_1,undefined4 param_3)

{
  undefined4 local_24;
  void *local_20;
  undefined4 local_1c;
  undefined4 *local_18;
  int local_14;
  
  local_20 = (void *)0x0;
  local_18 = &local_24;
  local_14 = __stack_chk_guard;
  local_24 = param_3;
  local_1c = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,1,&local_20);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_static_metacall @ 0001e090 size=276

/* IServiceManager::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void IServiceManager::qt_static_metacall
               (QObject *param_1,int param_2,int param_3,undefined4 *param_4)

{
  int iVar1;
  undefined4 *puVar2;
  code *pcVar3;
  undefined4 uStack_24;
  void *pvStack_20;
  undefined4 uStack_1c;
  undefined4 *puStack_18;
  int local_14;
  
  iVar1 = __stack_chk_guard;
  local_14 = __stack_chk_guard;
  if (param_2 == 0) {
    if (param_3 == 0) {
      uStack_1c = param_4[1];
      uStack_24 = *(undefined4 *)param_4[2];
      pvStack_20 = (void *)0x0;
      puStack_18 = &uStack_24;
      QMetaObject::activate(param_1,(QMetaObject *)&staticMetaObject,0,&pvStack_20);
      if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
        __stack_chk_fail();
      }
      return;
    }
    if (param_3 == 1) {
      uStack_1c = param_4[1];
      uStack_24 = *(undefined4 *)param_4[2];
      pvStack_20 = (void *)0x0;
      puStack_18 = &uStack_24;
      QMetaObject::activate(param_1,(QMetaObject *)&staticMetaObject,1,&pvStack_20);
      if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
        __stack_chk_fail();
      }
      return;
    }
  }
  else if (param_2 == 10) {
    puVar2 = (undefined4 *)param_4[1];
    param_4 = (undefined4 *)*param_4;
    pcVar3 = (code *)*puVar2;
    if (pcVar3 == serviceAdded) {
      if (puVar2[1] != 0) goto LAB_0001e0f4;
      *param_4 = 0;
      pcVar3 = (code *)*puVar2;
    }
    if ((pcVar3 == serviceRemoved) && (puVar2[1] == 0)) {
      *param_4 = 1;
    }
  }
LAB_0001e0f4:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 0001e19c size=160

/* IServiceManager::qt_metacast(char const*) */

void __thiscall IServiceManager::qt_metacast(IServiceManager *this,char *param_1)

{
  int iVar1;
  IServiceManager *pIVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (IServiceManager *)0x0;
  }
  else {
    pIVar2 = (IServiceManager *)strcmp(param_1,"IServiceManager");
    if (pIVar2 != (IServiceManager *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_0001e22c;
    }
  }
  pIVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0001e22c:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pIVar2);
}



//==== qt_metacall @ 0001e23c size=160

/* IServiceManager::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
IServiceManager::qt_metacall
          (IServiceManager *this,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  int iVar2;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    if (param_2 == 0) {
      if (iVar2 < 2) {
        qt_static_metacall(this,0,iVar2,param_4);
      }
    }
    else {
      if (param_2 != 0xc) goto LAB_0001e288;
      if (iVar2 < 2) {
        *(undefined4 *)*param_4 = 0xffffffff;
      }
    }
    iVar2 = iVar2 + -2;
  }
LAB_0001e288:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~IServiceManager @ 0001e2e4 size=88

/* IServiceManager::~IServiceManager() */

void __thiscall IServiceManager::~IServiceManager(IServiceManager *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_00027a58;
  QObject::~QObject((QObject *)this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~IServiceManager @ 0001e348 size=96

/* IServiceManager::~IServiceManager() */

void __thiscall IServiceManager::~IServiceManager(IServiceManager *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_00027a58;
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 0001e3b4 size=124

/* WARNING: Removing unreachable block (ram,0x0001e420) */
/* IServiceWatch::metaObject() const */

void __thiscall IServiceWatch::metaObject(IServiceWatch *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== serviceStarted @ 0001e430 size=80

/* WARNING: Removing unreachable block (ram,0x0001e47c) */
/* IServiceWatch::serviceStarted() */

void __thiscall IServiceWatch::serviceStarted(IServiceWatch *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,(void **)0x0);
  return;
}



//==== serviceStopped @ 0001e48c size=80

/* WARNING: Removing unreachable block (ram,0x0001e4d8) */
/* IServiceWatch::serviceStopped() */

void __thiscall IServiceWatch::serviceStopped(IServiceWatch *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,1,(void **)0x0);
  return;
}



//==== qt_static_metacall @ 0001e4e8 size=260

/* WARNING: Removing unreachable block (ram,0x0001e4d8) */
/* WARNING: Removing unreachable block (ram,0x0001e47c) */
/* IServiceWatch::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void IServiceWatch::qt_static_metacall(QObject *param_1,int param_2,int param_3,undefined4 *param_4)

{
  int iVar1;
  undefined4 *puVar2;
  code *pcVar3;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == 0) {
    if (param_3 == 0) {
      QMetaObject::activate(param_1,(QMetaObject *)&staticMetaObject,0,(void **)0x0);
      return;
    }
    if (param_3 == 1) {
      QMetaObject::activate(param_1,(QMetaObject *)&staticMetaObject,1,(void **)0x0);
      return;
    }
  }
  else if (param_2 == 10) {
    puVar2 = (undefined4 *)param_4[1];
    param_4 = (undefined4 *)*param_4;
    pcVar3 = (code *)*puVar2;
    if (pcVar3 == serviceStarted) {
      if (puVar2[1] != 0) goto LAB_0001e544;
      *param_4 = 0;
      pcVar3 = (code *)*puVar2;
    }
    if ((pcVar3 == serviceStopped) && (puVar2[1] == 0)) {
      *param_4 = 1;
    }
  }
LAB_0001e544:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 0001e5e4 size=148

/* IServiceWatch::qt_metacast(char const*) */

void __thiscall IServiceWatch::qt_metacast(IServiceWatch *this,char *param_1)

{
  int iVar1;
  IServiceWatch *pIVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (IServiceWatch *)0x0;
  }
  else {
    pIVar2 = (IServiceWatch *)strcmp(param_1,"IServiceWatch");
    if (pIVar2 != (IServiceWatch *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_0001e674;
    }
  }
  pIVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0001e674:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pIVar2);
}



//==== qt_metacall @ 0001e684 size=160

/* IServiceWatch::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
IServiceWatch::qt_metacall(IServiceWatch *this,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  int iVar2;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    if (param_2 == 0) {
      if (iVar2 < 2) {
        qt_static_metacall(this,0,iVar2,param_4);
      }
    }
    else {
      if (param_2 != 0xc) goto LAB_0001e6d0;
      if (iVar2 < 2) {
        *(undefined4 *)*param_4 = 0xffffffff;
      }
    }
    iVar2 = iVar2 + -2;
  }
LAB_0001e6d0:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~IServiceWatch @ 0001e72c size=88

/* IServiceWatch::~IServiceWatch() */

void __thiscall IServiceWatch::~IServiceWatch(IServiceWatch *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_00027ac8;
  QObject::~QObject((QObject *)this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~IServiceWatch @ 0001e790 size=96

/* IServiceWatch::~IServiceWatch() */

void __thiscall IServiceWatch::~IServiceWatch(IServiceWatch *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_00027ac8;
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== _fini @ 0001e7fc size=8

void _fini(void)

{
  return;
}



