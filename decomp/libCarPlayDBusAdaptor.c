// decompiled from: libCarPlayDBusSvcAdaptorPlugin.so arch=ARM/little/32/v8
//==== _init @ 00013d04 size=12

int _init(EVP_PKEY_CTX *ctx)

{
  int iVar1;
  
  iVar1 = FUN_00014180();
  return iVar1;
}



//==== entry @ 00014120 size=88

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



//==== FUN_00014180 @ 00014180 size=40

/* WARNING: Removing unreachable block (ram,0x00014194) */

void FUN_00014180(void)

{
  __gmon_start__();
  return;
}



//==== FUN_000141a4 @ 000141a4 size=68

/* WARNING: Removing unreachable block (ram,0x000141d0) */
/* WARNING: Removing unreachable block (ram,0x000141dc) */
/* WARNING: Removing unreachable block (ram,0x000141e0) */

void FUN_000141a4(void)

{
  return;
}



//==== _FINI_0 @ 00014254 size=84

void _FINI_0(void)

{
  if (_edata == '\0') {
    __cxa_finalize(DAT_000245dc);
    FUN_000141a4();
    _edata = 1;
    return;
  }
  return;
}



//==== _INIT_0 @ 000142bc size=136

/* WARNING: Removing unreachable block (ram,0x00014228) */
/* WARNING: Removing unreachable block (ram,0x00014234) */
/* WARNING: Removing unreachable block (ram,0x00014238) */

void _INIT_0(void)

{
  if (DAT_00024008 != 0) {
    _Jv_RegisterClasses();
  }
  return;
}



//==== ~CarPlayDataServiceAdaptor @ 00014304 size=88

/* CarPlayDataServiceAdaptor::~CarPlayDataServiceAdaptor() */

void __thiscall
CarPlayDataServiceAdaptor::~CarPlayDataServiceAdaptor(CarPlayDataServiceAdaptor *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_00024048;
  QDBusAbstractAdaptor::~QDBusAbstractAdaptor((QDBusAbstractAdaptor *)this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~CarPlayDataServiceAdaptor @ 00014368 size=80

/* CarPlayDataServiceAdaptor::~CarPlayDataServiceAdaptor() */

void __thiscall
CarPlayDataServiceAdaptor::~CarPlayDataServiceAdaptor(CarPlayDataServiceAdaptor *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  ~CarPlayDataServiceAdaptor(this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== CarPlayDataServiceAdaptor @ 000143c0 size=100

/* CarPlayDataServiceAdaptor::CarPlayDataServiceAdaptor(ICarPlayDBusServer*) */

void __thiscall
CarPlayDataServiceAdaptor::CarPlayDataServiceAdaptor
          (CarPlayDataServiceAdaptor *this,ICarPlayDBusServer *param_1)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  QDBusAbstractAdaptor::QDBusAbstractAdaptor((QDBusAbstractAdaptor *)this,(QObject *)param_1);
  *(undefined ***)this = &PTR_metaObject_00024048;
  QDBusAbstractAdaptor::setAutoRelaySignals(SUB41(this,0));
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== requestShowCPGpsQuestionConnErrorScreen @ 0001443c size=80

/* CarPlayDataServiceAdaptor::requestShowCPGpsQuestionConnErrorScreen() */

void __thiscall
CarPlayDataServiceAdaptor::requestShowCPGpsQuestionConnErrorScreen(CarPlayDataServiceAdaptor *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  (**(code **)(**(int **)(*(int *)(this + 4) + 8) + 0x38))();
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== requestShowCPHighImportantPopUp @ 00014494 size=80

/* CarPlayDataServiceAdaptor::requestShowCPHighImportantPopUp() */

void __thiscall
CarPlayDataServiceAdaptor::requestShowCPHighImportantPopUp(CarPlayDataServiceAdaptor *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  (**(code **)(**(int **)(*(int *)(this + 4) + 8) + 0x3c))();
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== requestShowCPMainScreen @ 000144ec size=80

/* CarPlayDataServiceAdaptor::requestShowCPMainScreen() */

void __thiscall CarPlayDataServiceAdaptor::requestShowCPMainScreen(CarPlayDataServiceAdaptor *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  (**(code **)(**(int **)(*(int *)(this + 4) + 8) + 0x30))();
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== requestShowCPPhoneScreen @ 00014544 size=80

/* CarPlayDataServiceAdaptor::requestShowCPPhoneScreen() */

void __thiscall CarPlayDataServiceAdaptor::requestShowCPPhoneScreen(CarPlayDataServiceAdaptor *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  (**(code **)(**(int **)(*(int *)(this + 4) + 8) + 0x34))();
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== requestUpdateInformation @ 0001459c size=80

/* CarPlayDataServiceAdaptor::requestUpdateInformation() */

void __thiscall CarPlayDataServiceAdaptor::requestUpdateInformation(CarPlayDataServiceAdaptor *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  (**(code **)(**(int **)(*(int *)(this + 4) + 8) + 0x40))();
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== CarPlayHmiServiceAdaptorPlugin @ 000145f4 size=100

/* CarPlayHmiServiceAdaptorPlugin::CarPlayHmiServiceAdaptorPlugin() */

void __thiscall
CarPlayHmiServiceAdaptorPlugin::CarPlayHmiServiceAdaptorPlugin(CarPlayHmiServiceAdaptorPlugin *this)

{
  int iVar1;
  bool bVar2;
  
  iVar1 = __stack_chk_guard;
  QObject::QObject((QObject *)this,(QObject *)0x0);
  bVar2 = iVar1 != __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_000240b8;
  *(undefined ***)(this + 8) = &PTR__CarPlayHmiServiceAdaptorPlugin_000240f4;
  if (bVar2) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== createAdaptor @ 00014664 size=12356

/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x000169ec */
/* WARNING: Removing unreachable block (ram,0x000179c8) */
/* WARNING: Removing unreachable block (ram,0x000177b8) */
/* WARNING: Removing unreachable block (ram,0x000178ec) */
/* WARNING: Removing unreachable block (ram,0x000177cc) */
/* WARNING: Removing unreachable block (ram,0x00017950) */
/* WARNING: Removing unreachable block (ram,0x0001777c) */
/* WARNING: Removing unreachable block (ram,0x000175b4) */
/* WARNING: Removing unreachable block (ram,0x000175dc) */
/* WARNING: Removing unreachable block (ram,0x000175c8) */
/* WARNING: Removing unreachable block (ram,0x00017564) */
/* WARNING: Removing unreachable block (ram,0x00017578) */
/* WARNING: Removing unreachable block (ram,0x000175a0) */
/* WARNING: Removing unreachable block (ram,0x0001793c) */
/* WARNING: Removing unreachable block (ram,0x00017928) */
/* WARNING: Removing unreachable block (ram,0x00017978) */
/* WARNING: Removing unreachable block (ram,0x00017914) */
/* WARNING: Removing unreachable block (ram,0x000179a0) */
/* WARNING: Removing unreachable block (ram,0x00017790) */
/* WARNING: Removing unreachable block (ram,0x0001758c) */
/* WARNING: Removing unreachable block (ram,0x00017808) */
/* WARNING: Removing unreachable block (ram,0x000177f4) */
/* WARNING: Removing unreachable block (ram,0x000179b4) */
/* WARNING: Removing unreachable block (ram,0x00017964) */
/* WARNING: Removing unreachable block (ram,0x000177a4) */
/* WARNING: Removing unreachable block (ram,0x000175f0) */
/* WARNING: Removing unreachable block (ram,0x000177e0) */
/* WARNING: Removing unreachable block (ram,0x00017604) */
/* WARNING: Removing unreachable block (ram,0x000178d8) */
/* WARNING: Removing unreachable block (ram,0x000178c4) */
/* WARNING: Removing unreachable block (ram,0x00017900) */
/* WARNING: Removing unreachable block (ram,0x0001798c) */
/* WARNING: Removing unreachable block (ram,0x000179dc) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* WARNING: Restarted to delay deadcode elimination for space: register */
/* CarPlayHmiServiceAdaptorPlugin::createAdaptor(QObject*) */

void __thiscall
CarPlayHmiServiceAdaptorPlugin::createAdaptor(CarPlayHmiServiceAdaptorPlugin *this,QObject *param_1)

{
  bool bVar1;
  int iVar2;
  undefined4 uVar3;
  uint uVar4;
  allocator *paVar5;
  ostream *poVar6;
  LogBuffer *pLVar7;
  pthread_t pVar8;
  ICarPlayDBusServer *pIVar9;
  CarPlayDataServiceAdaptor *this_00;
  int iVar10;
  undefined4 uVar11;
  undefined4 uVar12;
  QArrayData *pQVar13;
  allocator *paVar14;
  char *pcVar15;
  code *pcVar16;
  int *piVar17;
  code *pcVar18;
  locale *this_01;
  ios_base *this_02;
  int iVar19;
  undefined *puVar20;
  int iVar21;
  locale *local_89c;
  string *local_890;
  stringstream *local_878;
  string *local_874;
  string *local_870;
  string *local_86c;
  string *local_868;
  ostream aoStack_838 [16];
  undefined auStack_828 [20];
  QString aQStack_814 [4];
  char *local_810;
  char *local_80c;
  char *local_808;
  char *local_804;
  char *local_800;
  undefined *local_7fc;
  undefined *local_7f8;
  undefined *local_7f4;
  undefined *local_7f0;
  undefined *local_7ec;
  undefined *local_7e8;
  QArrayData *local_7e4;
  undefined *local_7e0;
  QArrayData *local_7dc;
  QArrayData *local_7d8;
  code *local_7d4 [2];
  code *local_7cc [4];
  uint local_7bc;
  undefined4 local_7b8;
  uint local_7b4;
  undefined4 local_7b0;
  locale alStack_7ac [4];
  undefined4 local_7a8;
  undefined *local_7a4;
  code *local_7a0 [28];
  undefined4 local_730;
  undefined1 local_72c;
  undefined1 local_72b;
  undefined4 local_728;
  undefined4 local_724;
  undefined4 local_720;
  undefined4 local_71c;
  code *local_718 [2];
  code *local_710 [4];
  uint local_700;
  undefined4 local_6fc;
  uint local_6f8;
  undefined4 local_6f4;
  locale alStack_6f0 [4];
  undefined4 local_6ec;
  undefined *local_6e8;
  code *local_6e4 [28];
  undefined4 local_674;
  undefined1 local_670;
  undefined1 local_66f;
  undefined4 local_66c;
  undefined4 local_668;
  undefined4 local_664;
  undefined4 local_660;
  code *local_65c [2];
  code *local_654 [4];
  uint local_644;
  undefined4 local_640;
  uint local_63c;
  undefined4 local_638;
  locale alStack_634 [4];
  undefined4 local_630;
  undefined *local_62c;
  code *local_628 [28];
  undefined4 local_5b8;
  undefined1 local_5b4;
  undefined1 local_5b3;
  undefined4 local_5b0;
  undefined4 local_5ac;
  undefined4 local_5a8;
  undefined4 local_5a4;
  code *local_5a0 [2];
  code *local_598 [4];
  uint local_588;
  undefined4 local_584;
  uint local_580;
  undefined4 local_57c;
  locale alStack_578 [4];
  undefined4 local_574;
  undefined *local_570;
  code *local_56c [28];
  undefined4 local_4fc;
  undefined1 local_4f8;
  undefined1 local_4f7;
  undefined4 local_4f4;
  undefined4 local_4f0;
  undefined4 local_4ec;
  undefined4 local_4e8;
  code *local_4e4 [2];
  code *local_4dc [4];
  uint local_4cc;
  undefined4 local_4c8;
  uint local_4c4;
  undefined4 local_4c0;
  locale alStack_4bc [4];
  undefined4 local_4b8;
  undefined *local_4b4;
  code *local_4b0 [28];
  undefined4 local_440;
  undefined1 local_43c;
  undefined1 local_43b;
  undefined4 local_438;
  undefined4 local_434;
  undefined4 local_430;
  undefined4 local_42c;
  LogBuffer aLStack_428 [204];
  LogBuffer aLStack_35c [204];
  LogBuffer aLStack_290 [204];
  code *local_1c4 [2];
  code *local_1bc [3];
  uint local_1b0 [5];
  locale alStack_19c [4];
  undefined4 local_198;
  undefined *local_194;
  code *local_190 [18];
  char acStack_148 [8];
  undefined4 auStack_140 [8];
  undefined4 local_120;
  undefined1 local_11c;
  undefined1 local_11b;
  undefined4 local_118;
  undefined4 local_114;
  undefined4 local_110;
  undefined4 local_10c;
  code *local_f8 [2];
  code *local_f0 [3];
  uint local_e4 [5];
  locale alStack_d0 [4];
  undefined4 local_cc;
  undefined *local_c8;
  code *local_c4 [18];
  char acStack_7c [8];
  undefined4 auStack_74 [8];
  undefined4 local_54;
  undefined1 local_50;
  undefined1 local_4f;
  undefined4 local_4c;
  undefined4 local_48;
  undefined4 local_44;
  undefined4 local_40;
  int local_2c;
  
  local_890 = (string *)&local_808;
  local_2c = __stack_chk_guard;
  QDBusConnection::systemBus();
  local_7d8 = (QArrayData *)QString::fromAscii_helper("/com/ovip/carplay/CarPlayQtService",0x22);
  iVar2 = QDBusConnection::registerObject(aQStack_814,&local_7d8,param_1,1);
  if (*(int *)local_7d8 == 0) {
LAB_000146ec:
    QArrayData::deallocate(local_7d8,2,4);
  }
  else if (*(int *)local_7d8 != -1) {
    do {
      iVar19 = *(int *)local_7d8;
      bVar1 = (bool)hasExclusiveAccess(local_7d8);
    } while (!bVar1);
    *(int *)local_7d8 = iVar19 + -1;
    if (iVar19 + -1 == 0) goto LAB_000146ec;
  }
  if (iVar2 == 0) {
    uVar3 = logger::qtlogging::QLogger::getInstance();
    local_7dc = (QArrayData *)QString::fromAscii_helper("DBSV",4);
    logger::qtlogging::QLogger::log(aLStack_35c,uVar3,&local_7dc,3);
    local_80c = &std::stringstream::vtable;
    std::ios_base::ios_base((ios_base *)local_c4);
    pcVar18 = _strcmp;
    local_50 = 0;
    local_54 = 0;
    local_c4[0] = QObject::childEvent;
    local_4f = 0;
    local_4c = 0;
    local_48 = 0;
    local_44 = 0;
    local_40 = 0;
    pcVar15 = &std::stringstream::VTT;
    local_f8[0] = _strcmp;
    *(undefined4 *)((int)local_f8 + *(int *)(_strcmp + -0xc)) = _clear;
    local_f8[1] = (code *)0x0;
    std::ios::init((streambuf *)((stringstream *)local_f8 + *(int *)(pcVar18 + -0xc)));
    local_f0[0] = _swap;
    iVar19 = *(int *)(_swap + -0xc);
    this_01 = (locale *)local_f0;
    *(undefined4 *)(this_01 + iVar19) = __QObject;
    std::ios::init((streambuf *)(this_01 + iVar19));
    *(undefined4 *)((int)local_f8 + *(int *)(___gxx_personality_v0 + -0xc)) =
         __cxxabiv1::__vmi_class_type_info::vtable;
    puVar20 = &std::stringstream::vtable;
    local_f0[0] = logger::qtlogging::QLogger::getInstance;
    local_f8[0] = std::ios_base::~ios_base;
    local_c4[0] = (code *)&std::streambuf::vtable;
    local_f0[2] = (code *)0x0;
    local_f0[1] = QObject::customEvent;
    local_e4[0] = 0;
    local_e4[1] = 0;
    local_e4[2] = 0;
    local_e4[3] = 0;
    local_e4[4] = 0;
    std::locale::locale(alStack_d0);
    local_c8 = &std::stringstream::vtable;
    local_cc = 0x18;
    local_f0[1] = std::stringstream::~stringstream;
    std::ios::init((streambuf *)local_c4);
    std::__ostream_insert<char,std::char_traits<char>>((ostream *)this_01,"0x",2);
    iVar19 = *(int *)(local_f0[0] + -0xc);
    if (acStack_7c[iVar19 + 1] == '\0') {
      piVar17 = *(int **)((int)auStack_74 + iVar19);
      if (piVar17 == (int *)0x0) {
        std::__throw_bad_cast();
        std::stringstream::~stringstream((stringstream *)local_f8);
        std::string::_Rep::_M_dispose((allocator *)(local_80c + -0xc));
        logger::LogBuffer::~LogBuffer(aLStack_35c);
        goto LAB_00017480;
      }
      if ((char)piVar17[7] == '\0') {
        std::ctype<char>::_M_widen_init();
        (**(code **)(*piVar17 + 0x18))(piVar17,0x20);
      }
      acStack_7c[iVar19] = (char)iVar19;
      acStack_7c[iVar19 + 1] = '\x01';
    }
    acStack_7c[iVar19] = '0';
    *(undefined4 *)((int)local_f0 + *(int *)(local_f0[0] + -0xc) + 8) = 8;
    uVar4 = *(uint *)((int)local_f0 + *(int *)(local_f0[0] + -0xc) + 0xc) & 0xffffffb5;
    *(uint *)((int)local_f0 + *(int *)(local_f0[0] + -0xc) + 0xc) = uVar4 | 8;
    pthread_self();
    std::ostream::_M_insert<unsigned_long>((ulong)this_01);
    local_7f4 = &std::stringstream::vtable;
    if (local_e4[3] == 0) {
      std::string::assign((string *)&local_7f4);
    }
    else if (local_e4[1] < local_e4[3]) {
      local_7d8 = (QArrayData *)std::string::_S_construct<char*>(uVar4,local_e4[3],&local_7e0,0);
      std::string::swap((string *)&local_7f4);
      paVar5 = (allocator *)(local_7d8 + -0xc);
      if (paVar5 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        pQVar13 = local_7d8 + -4;
        DataMemoryBarrier(0xf);
        do {
          iVar19 = *(int *)pQVar13;
          bVar1 = (bool)hasExclusiveAccess(pQVar13);
        } while (!bVar1);
        *(int *)pQVar13 = iVar19 + -1;
LAB_00016a4c:
        DataMemoryBarrier(0xf);
        if (iVar19 < 1) {
          std::string::_Rep::_M_destroy(paVar5);
        }
      }
    }
    else {
      local_7d8 = (QArrayData *)std::string::_S_construct<char*>(uVar4,local_e4[1],&local_7e0,0);
      std::string::swap((string *)&local_7f4);
      paVar5 = (allocator *)(local_7d8 + -0xc);
      if (paVar5 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        pQVar13 = local_7d8 + -4;
        DataMemoryBarrier(0xf);
        do {
          iVar19 = *(int *)pQVar13;
          bVar1 = (bool)hasExclusiveAccess(pQVar13);
        } while (!bVar1);
        *(int *)pQVar13 = iVar19 + -1;
        goto LAB_00016a4c;
      }
    }
    std::string::swap((string *)&local_80c);
    if ((allocator *)(local_7f4 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar17 = (int *)(local_7f4 + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar19 = *piVar17;
        bVar1 = (bool)hasExclusiveAccess(piVar17);
      } while (!bVar1);
      *piVar17 = iVar19 + -1;
      DataMemoryBarrier(0xf);
      if (iVar19 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_7f4 + -0xc));
      }
    }
    local_f8[0] = std::ios_base::~ios_base;
    local_c4[0] = (code *)&std::streambuf::vtable;
    local_f0[0] = logger::qtlogging::QLogger::getInstance;
    local_f0[1] = std::stringstream::~stringstream;
    if ((allocator *)(local_c8 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar17 = (int *)(local_c8 + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar19 = *piVar17;
        bVar1 = (bool)hasExclusiveAccess(piVar17);
      } while (!bVar1);
      *piVar17 = iVar19 + -1;
      DataMemoryBarrier(0xf);
      if (iVar19 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_c8 + -0xc));
      }
    }
    local_89c = alStack_d0;
    local_f0[1] = QObject::customEvent;
    std::locale::~locale(local_89c);
    uVar12 = __cxxabiv1::__vmi_class_type_info::vtable;
    uVar11 = __QObject;
    pcVar16 = _swap;
    uVar3 = _clear;
    pcVar18 = _strcmp;
    iVar19 = ___gxx_personality_v0;
    iVar21 = *(int *)(_swap + -0xc);
    iVar10 = *(int *)(_strcmp + -0xc);
    *(undefined4 *)((int)local_f8 + *(int *)(___gxx_personality_v0 + -0xc)) =
         __cxxabiv1::__vmi_class_type_info::vtable;
    local_f0[0] = pcVar16;
    *(undefined4 *)((int)local_f0 + iVar21) = uVar11;
    local_f8[0] = pcVar18;
    *(undefined4 *)((int)local_f8 + iVar10) = uVar3;
    local_f8[1] = (code *)0x0;
    local_c4[0] = QObject::childEvent;
    std::ios_base::~ios_base((ios_base *)local_c4);
    std::ios_base::ios_base((ios_base *)local_6e4);
    local_670 = 0;
    local_674 = 0;
    local_66c = 0;
    local_668 = 0;
    local_664 = 0;
    local_660 = 0;
    local_718[0] = pcVar18;
    local_6e4[0] = QObject::childEvent;
    local_66f = local_670;
    *(undefined4 *)((int)local_718 + *(int *)(pcVar18 + -0xc)) = uVar3;
    local_718[1] = (code *)0x0;
    std::ios::init((streambuf *)((int)local_718 + *(int *)(pcVar18 + -0xc)));
    iVar10 = *(int *)(pcVar16 + -0xc);
    local_710[0] = pcVar16;
    *(undefined4 *)((int)local_710 + iVar10) = uVar11;
    std::ios::init((streambuf *)((int)local_710 + iVar10));
    *(undefined4 *)((int)local_718 + *(int *)(iVar19 + -0xc)) = uVar12;
    local_710[1] = QObject::customEvent;
    local_710[2] = (code *)0x0;
    local_710[3] = (code *)0x0;
    local_700 = 0;
    local_6fc = 0;
    local_6f8 = 0;
    local_6f4 = 0;
    local_718[0] = std::ios_base::~ios_base;
    local_710[0] = logger::qtlogging::QLogger::getInstance;
    local_6e4[0] = (code *)&std::streambuf::vtable;
    std::locale::locale(alStack_6f0);
    local_710[1] = std::stringstream::~stringstream;
    local_6e8 = &std::stringstream::vtable;
    local_6ec = 0x18;
    std::ios::init((streambuf *)local_6e4);
    std::__ostream_insert<char,std::char_traits<char>>((ostream *)local_710,"tid: ",5);
    poVar6 = std::__ostream_insert<char,std::char_traits<char>>
                       ((ostream *)local_710,local_80c,*(int *)(local_80c + -0xc));
    std::__ostream_insert<char,std::char_traits<char>>(poVar6,":",1);
    local_7f0 = &std::stringstream::vtable;
    if (local_6f8 == 0) {
      std::string::assign((string *)&local_7f0);
    }
    else if (local_700 < local_6f8) {
      local_7d8 = (QArrayData *)std::string::_S_construct<char*>(poVar6,local_6f8,&local_7e0,0);
      std::string::swap((string *)&local_7f0);
      paVar5 = (allocator *)(local_7d8 + -0xc);
      if (paVar5 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        pQVar13 = local_7d8 + -4;
        DataMemoryBarrier(0xf);
        do {
          iVar19 = *(int *)pQVar13;
          bVar1 = (bool)hasExclusiveAccess(pQVar13);
        } while (!bVar1);
        *(int *)pQVar13 = iVar19 + -1;
LAB_000169c8:
        DataMemoryBarrier(0xf);
        if (iVar19 < 1) {
          std::string::_Rep::_M_destroy(paVar5);
        }
      }
    }
    else {
      local_7d8 = (QArrayData *)std::string::_S_construct<char*>(poVar6,local_700,&local_7e0,0);
      std::string::swap((string *)&local_7f0);
      paVar5 = (allocator *)(local_7d8 + -0xc);
      if (paVar5 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        pQVar13 = local_7d8 + -4;
        DataMemoryBarrier(0xf);
        do {
          iVar19 = *(int *)pQVar13;
          bVar1 = (bool)hasExclusiveAccess(pQVar13);
        } while (!bVar1);
        *(int *)pQVar13 = iVar19 + -1;
        goto LAB_000169c8;
      }
    }
    logger::LogBuffer::operator<<(aLStack_35c,(string *)&local_7f0);
    if ((allocator *)(local_7f0 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar17 = (int *)(local_7f0 + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar19 = *piVar17;
        bVar1 = (bool)hasExclusiveAccess(piVar17);
      } while (!bVar1);
      *piVar17 = iVar19 + -1;
      DataMemoryBarrier(0xf);
      if (iVar19 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_7f0 + -0xc));
      }
    }
    local_718[0] = std::ios_base::~ios_base;
    local_6e4[0] = (code *)&std::streambuf::vtable;
    local_710[0] = logger::qtlogging::QLogger::getInstance;
    local_710[1] = std::stringstream::~stringstream;
    if ((allocator *)(local_6e8 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar17 = (int *)(local_6e8 + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar19 = *piVar17;
        bVar1 = (bool)hasExclusiveAccess(piVar17);
      } while (!bVar1);
      *piVar17 = iVar19 + -1;
      DataMemoryBarrier(0xf);
      if (iVar19 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_6e8 + -0xc));
      }
    }
    local_710[1] = QObject::customEvent;
    std::locale::~locale(alStack_6f0);
    pcVar18 = _swap;
    pcVar16 = _strcmp;
    iVar10 = *(int *)(_swap + -0xc);
    iVar19 = *(int *)(_strcmp + -0xc);
    *(undefined4 *)((int)local_718 + *(int *)(___gxx_personality_v0 + -0xc)) =
         __cxxabiv1::__vmi_class_type_info::vtable;
    uVar3 = _clear;
    local_710[0] = pcVar18;
    *(undefined4 *)((int)local_710 + iVar10) = __QObject;
    local_718[0] = pcVar16;
    *(undefined4 *)((int)local_718 + iVar19) = uVar3;
    local_6e4[0] = QObject::childEvent;
    local_718[1] = (code *)0x0;
    std::ios_base::~ios_base((ios_base *)local_6e4);
    pLVar7 = (LogBuffer *)
             logger::LogBuffer::operator<<
                       (aLStack_35c,
                        "virtual QObject* CarPlayHmiServiceAdaptorPlugin::createAdaptor(QObject*)");
    pLVar7 = (LogBuffer *)
             logger::LogBuffer::operator<<(pLVar7,"Failed to register Object over systemBus ");
    logger::LogBuffer::operator<<(pLVar7,"/com/ovip/carplay/CarPlayQtService");
    if ((allocator *)(local_80c + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar17 = (int *)(local_80c + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar19 = *piVar17;
        bVar1 = (bool)hasExclusiveAccess(piVar17);
      } while (!bVar1);
      *piVar17 = iVar19 + -1;
      DataMemoryBarrier(0xf);
      if (iVar19 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_80c + -0xc));
      }
    }
    pLVar7 = aLStack_35c;
LAB_00014d80:
    puVar20 = &std::stringstream::vtable;
    pcVar15 = &std::stringstream::VTT;
    local_86c = (string *)&local_7dc;
    local_878 = (stringstream *)local_f8;
    local_89c = alStack_d0;
    this_01 = (locale *)local_f0;
    logger::LogBuffer::~LogBuffer(pLVar7);
    if (*(int *)local_7dc == 0) {
LAB_00014d94:
      QArrayData::deallocate(local_7dc,2,4);
    }
    else if (*(int *)local_7dc != -1) {
      do {
        iVar19 = *(int *)local_7dc;
        bVar1 = (bool)hasExclusiveAccess(local_7dc);
      } while (!bVar1);
      *(int *)local_7dc = iVar19 + -1;
      if (iVar19 + -1 == 0) goto LAB_00014d94;
    }
    local_7d8 = (QArrayData *)QString::fromAscii_helper("com.ovip.carplay.CarPlayQtService",0x21);
    iVar19 = QDBusConnection::registerService(aQStack_814);
    if (*(int *)local_7d8 == 0) {
LAB_00014dd4:
      QArrayData::deallocate(local_7d8,2,4);
    }
    else if (*(int *)local_7d8 != -1) {
      do {
        iVar10 = *(int *)local_7d8;
        bVar1 = (bool)hasExclusiveAccess(local_7d8);
      } while (!bVar1);
      *(int *)local_7d8 = iVar10 + -1;
      if (iVar10 + -1 == 0) goto LAB_00014dd4;
    }
    if (iVar19 == 0) {
      uVar3 = logger::qtlogging::QLogger::getInstance();
      local_7dc = (QArrayData *)QString::fromAscii_helper("DBSV",4);
      logger::qtlogging::QLogger::log((LogBuffer *)local_1c4,uVar3,local_86c,3);
      thread_id::thread_id((thread_id *)&local_804);
      std::ios_base::ios_base((ios_base *)local_56c);
      pcVar18 = _strcmp;
      local_5a0[0] = _strcmp;
      local_4f8 = 0;
      local_4fc = 0;
      local_56c[0] = QObject::childEvent;
      local_4f7 = 0;
      local_4f4 = 0;
      local_4f0 = 0;
      local_4ec = 0;
      local_4e8 = 0;
      *(undefined4 *)((int)local_5a0 + *(int *)(_strcmp + -0xc)) = _clear;
      local_5a0[1] = (code *)0x0;
      std::ios::init((streambuf *)((int)local_5a0 + *(int *)(pcVar18 + -0xc)));
      local_598[0] = _swap;
      iVar2 = *(int *)(_swap + -0xc);
      *(undefined4 *)((ostream *)local_598 + iVar2) = __QObject;
      std::ios::init((streambuf *)((ostream *)local_598 + iVar2));
      *(undefined4 *)((int)local_5a0 + *(int *)(___gxx_personality_v0 + -0xc)) =
           __cxxabiv1::__vmi_class_type_info::vtable;
      local_598[0] = logger::qtlogging::QLogger::getInstance;
      local_598[1] = QObject::customEvent;
      local_598[2] = (code *)0x0;
      local_598[3] = (code *)0x0;
      local_588 = 0;
      local_584 = 0;
      local_580 = 0;
      local_57c = 0;
      local_5a0[0] = std::ios_base::~ios_base;
      local_56c[0] = (code *)&std::streambuf::vtable;
      std::locale::locale(alStack_578);
      local_570 = &std::stringstream::vtable;
      local_598[1] = std::stringstream::~stringstream;
      local_574 = 0x18;
      std::ios::init((streambuf *)local_56c);
      std::__ostream_insert<char,std::char_traits<char>>((ostream *)local_598,"tid: ",5);
      poVar6 = std::__ostream_insert<char,std::char_traits<char>>
                         ((ostream *)local_598,local_804,*(int *)(local_804 + -0xc));
      std::__ostream_insert<char,std::char_traits<char>>(poVar6,":",1);
      local_7e4 = (QArrayData *)&std::stringstream::vtable;
      if (local_580 == 0) {
        std::string::assign((string *)&local_7e4);
      }
      else if (local_588 < local_580) {
        local_7d8 = (QArrayData *)std::string::_S_construct<char*>(poVar6,local_580,&local_7e0,0);
        std::string::swap((string *)&local_7e4);
        paVar5 = (allocator *)(local_7d8 + -0xc);
        if (paVar5 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
          pQVar13 = local_7d8 + -4;
          DataMemoryBarrier(0xf);
          do {
            iVar2 = *(int *)pQVar13;
            bVar1 = (bool)hasExclusiveAccess(pQVar13);
          } while (!bVar1);
          *(int *)pQVar13 = iVar2 + -1;
LAB_0001684c:
          DataMemoryBarrier(0xf);
          if (iVar2 < 1) {
            std::string::_Rep::_M_destroy(paVar5);
          }
        }
      }
      else {
        local_7d8 = (QArrayData *)std::string::_S_construct<char*>(poVar6,local_588,&local_7e0,0);
        std::string::swap((string *)&local_7e4);
        paVar5 = (allocator *)(local_7d8 + -0xc);
        if (paVar5 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
          pQVar13 = local_7d8 + -4;
          DataMemoryBarrier(0xf);
          do {
            iVar2 = *(int *)pQVar13;
            bVar1 = (bool)hasExclusiveAccess(pQVar13);
          } while (!bVar1);
          *(int *)pQVar13 = iVar2 + -1;
          goto LAB_0001684c;
        }
      }
      local_870 = (string *)&local_7e4;
      logger::LogBuffer::operator<<((LogBuffer *)local_1c4,local_870);
      if ((allocator *)(local_7e4 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage)
      {
        pQVar13 = local_7e4 + -4;
        DataMemoryBarrier(0xf);
        do {
          iVar2 = *(int *)pQVar13;
          bVar1 = (bool)hasExclusiveAccess(pQVar13);
        } while (!bVar1);
        *(int *)pQVar13 = iVar2 + -1;
        DataMemoryBarrier(0xf);
        if (iVar2 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_7e4 + -0xc));
        }
      }
      local_5a0[0] = std::ios_base::~ios_base;
      local_56c[0] = (code *)&std::streambuf::vtable;
      local_598[1] = std::stringstream::~stringstream;
      local_598[0] = logger::qtlogging::QLogger::getInstance;
      if ((allocator *)(local_570 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage)
      {
        piVar17 = (int *)(local_570 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar2 = *piVar17;
          bVar1 = (bool)hasExclusiveAccess(piVar17);
        } while (!bVar1);
        *piVar17 = iVar2 + -1;
        DataMemoryBarrier(0xf);
        if (iVar2 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_570 + -0xc));
        }
      }
      local_598[1] = QObject::customEvent;
      std::locale::~locale(alStack_578);
      uVar11 = __QObject;
      uVar3 = _clear;
      pcVar18 = _swap;
      pcVar16 = _strcmp;
      iVar19 = *(int *)(_swap + -0xc);
      iVar2 = *(int *)(_strcmp + -0xc);
      *(undefined4 *)((int)local_5a0 + *(int *)(___gxx_personality_v0 + -0xc)) =
           __cxxabiv1::__vmi_class_type_info::vtable;
      local_598[0] = pcVar18;
      *(undefined4 *)((int)local_598 + iVar19) = uVar11;
      local_5a0[0] = pcVar16;
      *(undefined4 *)((int)local_5a0 + iVar2) = uVar3;
      local_5a0[1] = (code *)0x0;
      local_56c[0] = QObject::childEvent;
      std::ios_base::~ios_base((ios_base *)local_56c);
      pLVar7 = (LogBuffer *)
               logger::LogBuffer::operator<<
                         ((LogBuffer *)local_1c4,
                          "virtual QObject* CarPlayHmiServiceAdaptorPlugin::createAdaptor(QObject*)"
                         );
      pLVar7 = (LogBuffer *)
               logger::LogBuffer::operator<<(pLVar7,"Failed to register Service over systemBus ");
      logger::LogBuffer::operator<<(pLVar7,"com.ovip.carplay.CarPlayQtService");
      if ((allocator *)(local_804 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage)
      {
        piVar17 = (int *)(local_804 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar2 = *piVar17;
          bVar1 = (bool)hasExclusiveAccess(piVar17);
        } while (!bVar1);
        *piVar17 = iVar2 + -1;
        DataMemoryBarrier(0xf);
        if (iVar2 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_804 + -0xc));
        }
      }
      logger::LogBuffer::~LogBuffer((LogBuffer *)local_1c4);
      if (*(int *)local_7dc == 0) {
LAB_000164d8:
        QArrayData::deallocate(local_7dc,2,4);
      }
      else if (*(int *)local_7dc != -1) {
        do {
          iVar2 = *(int *)local_7dc;
          bVar1 = (bool)hasExclusiveAccess(local_7dc);
        } while (!bVar1);
        *(int *)local_7dc = iVar2 + -1;
        if (iVar2 + -1 == 0) goto LAB_000164d8;
      }
    }
    else {
      uVar3 = logger::qtlogging::QLogger::getInstance();
      local_7dc = (QArrayData *)QString::fromAscii_helper("DBSV",4);
      logger::qtlogging::QLogger::log(aLStack_290,uVar3,local_86c,4);
      local_808 = &std::stringstream::vtable;
      std::ios_base::ios_base((ios_base *)local_c4);
      pcVar18 = _strcmp;
      local_f8[0] = _strcmp;
      local_50 = 0;
      local_54 = 0;
      local_c4[0] = QObject::childEvent;
      local_4f = 0;
      local_4c = 0;
      local_48 = 0;
      local_44 = 0;
      local_40 = 0;
      *(undefined4 *)((int)local_f8 + *(int *)(_strcmp + -0xc)) = _clear;
      local_f8[1] = (code *)0x0;
      std::ios::init((streambuf *)(local_878 + *(int *)(pcVar18 + -0xc)));
      local_f0[0] = _swap;
      iVar19 = *(int *)(_swap + -0xc);
      *(undefined4 *)(this_01 + iVar19) = __QObject;
      std::ios::init((streambuf *)(this_01 + iVar19));
      *(undefined4 *)((int)local_f8 + *(int *)(___gxx_personality_v0 + -0xc)) =
           __cxxabiv1::__vmi_class_type_info::vtable;
      local_f0[0] = logger::qtlogging::QLogger::getInstance;
      local_f0[1] = QObject::customEvent;
      local_f0[2] = (code *)0x0;
      local_e4[0] = 0;
      local_e4[1] = 0;
      local_e4[2] = 0;
      local_e4[3] = 0;
      local_e4[4] = 0;
      local_f8[0] = std::ios_base::~ios_base;
      local_c4[0] = (code *)&std::streambuf::vtable;
      std::locale::locale(local_89c);
      local_f0[1] = std::stringstream::~stringstream;
      local_cc = 0x18;
      local_c8 = &std::stringstream::vtable;
      std::ios::init((streambuf *)local_c4);
      std::__ostream_insert<char,std::char_traits<char>>((ostream *)this_01,"0x",2);
      iVar19 = *(int *)(local_f0[0] + -0xc);
      if (acStack_7c[iVar19 + 1] == '\0') {
        piVar17 = *(int **)((int)auStack_74 + iVar19);
        if (piVar17 == (int *)0x0) {
          std::__throw_bad_cast();
          puVar20 = auStack_828;
          std::stringstream::~stringstream(local_878);
          std::string::_Rep::_M_dispose((allocator *)(local_808 + -0xc));
          logger::LogBuffer::~LogBuffer(aLStack_290);
          goto LAB_00017480;
        }
        if ((char)piVar17[7] == '\0') {
          std::ctype<char>::_M_widen_init();
          (**(code **)(*piVar17 + 0x18))(piVar17,0x20);
        }
        acStack_7c[iVar19] = (char)iVar19;
        acStack_7c[iVar19 + 1] = '\x01';
      }
      acStack_7c[iVar19] = '0';
      *(undefined4 *)((int)local_f0 + *(int *)(local_f0[0] + -0xc) + 8) = 8;
      *(uint *)((int)local_f0 + *(int *)(local_f0[0] + -0xc) + 0xc) =
           *(uint *)((int)local_f0 + *(int *)(local_f0[0] + -0xc) + 0xc) & 0xffffffb5 | 8;
      pVar8 = pthread_self();
      std::ostream::_M_insert<unsigned_long>((ulong)this_01);
      local_7ec = &std::stringstream::vtable;
      if (local_e4[3] == 0) {
        std::string::assign((string *)&local_7ec);
      }
      else if (local_e4[1] < local_e4[3]) {
        local_7d8 = (QArrayData *)std::string::_S_construct<char*>(pVar8,local_e4[3],&local_7e0,0);
        std::string::swap((string *)&local_7ec);
        paVar5 = (allocator *)(local_7d8 + -0xc);
        if (paVar5 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
          pQVar13 = local_7d8 + -4;
          DataMemoryBarrier(0xf);
          do {
            iVar19 = *(int *)pQVar13;
            bVar1 = (bool)hasExclusiveAccess(pQVar13);
          } while (!bVar1);
          *(int *)pQVar13 = iVar19 + -1;
LAB_000167cc:
          DataMemoryBarrier(0xf);
          if (iVar19 < 1) {
            std::string::_Rep::_M_destroy(paVar5);
          }
        }
      }
      else {
        local_7d8 = (QArrayData *)std::string::_S_construct<char*>(pVar8,local_e4[1],&local_7e0,0);
        std::string::swap((string *)&local_7ec);
        paVar5 = (allocator *)(local_7d8 + -0xc);
        if (paVar5 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
          pQVar13 = local_7d8 + -4;
          DataMemoryBarrier(0xf);
          do {
            iVar19 = *(int *)pQVar13;
            bVar1 = (bool)hasExclusiveAccess(pQVar13);
          } while (!bVar1);
          *(int *)pQVar13 = iVar19 + -1;
          goto LAB_000167cc;
        }
      }
      local_874 = (string *)&local_7e8;
      std::string::swap((string *)&local_808);
      if ((allocator *)(local_7ec + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage)
      {
        piVar17 = (int *)(local_7ec + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar19 = *piVar17;
          bVar1 = (bool)hasExclusiveAccess(piVar17);
        } while (!bVar1);
        *piVar17 = iVar19 + -1;
        DataMemoryBarrier(0xf);
        if (iVar19 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_7ec + -0xc));
        }
      }
      local_f8[0] = std::ios_base::~ios_base;
      local_c4[0] = (code *)&std::streambuf::vtable;
      local_f0[0] = logger::qtlogging::QLogger::getInstance;
      local_f0[1] = std::stringstream::~stringstream;
      if ((allocator *)(local_c8 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        piVar17 = (int *)(local_c8 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar19 = *piVar17;
          bVar1 = (bool)hasExclusiveAccess(piVar17);
        } while (!bVar1);
        *piVar17 = iVar19 + -1;
        DataMemoryBarrier(0xf);
        if (iVar19 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_c8 + -0xc));
        }
      }
      local_f0[1] = QObject::customEvent;
      std::locale::~locale(local_89c);
      uVar12 = __cxxabiv1::__vmi_class_type_info::vtable;
      uVar11 = __QObject;
      pcVar16 = _swap;
      uVar3 = _clear;
      pcVar18 = _strcmp;
      iVar19 = ___gxx_personality_v0;
      iVar21 = *(int *)(_swap + -0xc);
      iVar10 = *(int *)(_strcmp + -0xc);
      *(undefined4 *)((int)local_f8 + *(int *)(___gxx_personality_v0 + -0xc)) =
           __cxxabiv1::__vmi_class_type_info::vtable;
      local_f0[0] = pcVar16;
      *(undefined4 *)((int)local_f0 + iVar21) = uVar11;
      local_f8[0] = pcVar18;
      *(undefined4 *)((int)local_f8 + iVar10) = uVar3;
      local_f8[1] = (code *)0x0;
      local_c4[0] = QObject::childEvent;
      std::ios_base::~ios_base((ios_base *)local_c4);
      std::ios_base::ios_base((ios_base *)local_628);
      local_5b4 = 0;
      local_5b8 = 0;
      local_5b0 = 0;
      local_5ac = 0;
      local_5a8 = 0;
      local_5a4 = 0;
      local_65c[0] = pcVar18;
      local_628[0] = QObject::childEvent;
      local_5b3 = local_5b4;
      *(undefined4 *)((int)local_65c + *(int *)(pcVar18 + -0xc)) = uVar3;
      local_65c[1] = (code *)0x0;
      std::ios::init((streambuf *)((int)local_65c + *(int *)(pcVar18 + -0xc)));
      iVar10 = *(int *)(pcVar16 + -0xc);
      local_654[0] = pcVar16;
      *(undefined4 *)((int)local_654 + iVar10) = uVar11;
      std::ios::init((streambuf *)((int)local_654 + iVar10));
      *(undefined4 *)((int)local_65c + *(int *)(iVar19 + -0xc)) = uVar12;
      local_654[1] = QObject::customEvent;
      local_628[0] = (code *)&std::streambuf::vtable;
      local_654[0] = logger::qtlogging::QLogger::getInstance;
      local_654[2] = (code *)0x0;
      local_654[3] = (code *)0x0;
      local_644 = 0;
      local_640 = 0;
      local_63c = 0;
      local_638 = 0;
      local_65c[0] = std::ios_base::~ios_base;
      std::locale::locale(alStack_634);
      local_630 = 0x18;
      local_654[1] = std::stringstream::~stringstream;
      local_62c = &std::stringstream::vtable;
      std::ios::init((streambuf *)local_628);
      std::__ostream_insert<char,std::char_traits<char>>((ostream *)local_654,"tid: ",5);
      poVar6 = std::__ostream_insert<char,std::char_traits<char>>
                         ((ostream *)local_654,local_808,*(int *)(local_808 + -0xc));
      std::__ostream_insert<char,std::char_traits<char>>(poVar6,":",1);
      local_7e8 = &std::stringstream::vtable;
      if (local_63c == 0) {
        std::string::assign(local_874);
      }
      else if (local_644 < local_63c) {
        local_7d8 = (QArrayData *)std::string::_S_construct<char*>(poVar6,local_63c,&local_7e0,0);
        std::string::swap(local_874);
        paVar5 = (allocator *)(local_7d8 + -0xc);
        if (paVar5 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
          pQVar13 = local_7d8 + -4;
          DataMemoryBarrier(0xf);
          do {
            iVar19 = *(int *)pQVar13;
            bVar1 = (bool)hasExclusiveAccess(pQVar13);
          } while (!bVar1);
          *(int *)pQVar13 = iVar19 + -1;
LAB_00016748:
          DataMemoryBarrier(0xf);
          if (iVar19 < 1) {
            std::string::_Rep::_M_destroy(paVar5);
          }
        }
      }
      else {
        local_7d8 = (QArrayData *)std::string::_S_construct<char*>(poVar6,local_644,&local_7e0,0);
        std::string::swap(local_874);
        paVar5 = (allocator *)(local_7d8 + -0xc);
        if (paVar5 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
          pQVar13 = local_7d8 + -4;
          DataMemoryBarrier(0xf);
          do {
            iVar19 = *(int *)pQVar13;
            bVar1 = (bool)hasExclusiveAccess(pQVar13);
          } while (!bVar1);
          *(int *)pQVar13 = iVar19 + -1;
          goto LAB_00016748;
        }
      }
      logger::LogBuffer::operator<<(aLStack_290,local_874);
      if ((allocator *)(local_7e8 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage)
      {
        piVar17 = (int *)(local_7e8 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar19 = *piVar17;
          bVar1 = (bool)hasExclusiveAccess(piVar17);
        } while (!bVar1);
        *piVar17 = iVar19 + -1;
        DataMemoryBarrier(0xf);
        if (iVar19 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_7e8 + -0xc));
        }
      }
      local_65c[0] = std::ios_base::~ios_base;
      local_628[0] = (code *)&std::streambuf::vtable;
      local_654[0] = logger::qtlogging::QLogger::getInstance;
      local_654[1] = std::stringstream::~stringstream;
      if ((allocator *)(local_62c + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage)
      {
        piVar17 = (int *)(local_62c + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar19 = *piVar17;
          bVar1 = (bool)hasExclusiveAccess(piVar17);
        } while (!bVar1);
        *piVar17 = iVar19 + -1;
        DataMemoryBarrier(0xf);
        if (iVar19 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_62c + -0xc));
        }
      }
      local_654[1] = QObject::customEvent;
      std::locale::~locale(alStack_634);
      pcVar18 = _swap;
      pcVar16 = _strcmp;
      iVar19 = *(int *)(_swap + -0xc);
      iVar10 = *(int *)(_strcmp + -0xc);
      *(undefined4 *)((int)local_65c + *(int *)(___gxx_personality_v0 + -0xc)) =
           __cxxabiv1::__vmi_class_type_info::vtable;
      uVar3 = _clear;
      local_654[0] = pcVar18;
      *(undefined4 *)((int)local_654 + iVar19) = __QObject;
      local_65c[0] = pcVar16;
      *(undefined4 *)((int)local_65c + iVar10) = uVar3;
      local_628[0] = QObject::childEvent;
      local_65c[1] = (code *)0x0;
      std::ios_base::~ios_base((ios_base *)local_628);
      pLVar7 = (LogBuffer *)
               logger::LogBuffer::operator<<
                         (aLStack_290,
                          "virtual QObject* CarPlayHmiServiceAdaptorPlugin::createAdaptor(QObject*)"
                         );
      pLVar7 = (LogBuffer *)logger::LogBuffer::operator<<(pLVar7,"Service ");
      pLVar7 = (LogBuffer *)
               logger::LogBuffer::operator<<(pLVar7,"com.ovip.carplay.CarPlayQtService");
      logger::LogBuffer::operator<<(pLVar7," registered over systemBus");
      if ((allocator *)(local_808 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage)
      {
        piVar17 = (int *)(local_808 + -4);
        DataMemoryBarrier(0xf);
        do {
          iVar19 = *piVar17;
          bVar1 = (bool)hasExclusiveAccess(piVar17);
        } while (!bVar1);
        *piVar17 = iVar19 + -1;
        DataMemoryBarrier(0xf);
        if (iVar19 < 1) {
          std::string::_Rep::_M_destroy((allocator *)(local_808 + -0xc));
        }
      }
      logger::LogBuffer::~LogBuffer(aLStack_290);
      if (*(int *)local_7dc == 0) {
LAB_000153f4:
        QArrayData::deallocate(local_7dc,2,4);
      }
      else if (*(int *)local_7dc != -1) {
        do {
          iVar19 = *(int *)local_7dc;
          bVar1 = (bool)hasExclusiveAccess(local_7dc);
        } while (!bVar1);
        *(int *)local_7dc = iVar19 + -1;
        if (iVar19 + -1 == 0) goto LAB_000153f4;
      }
      if (iVar2 != 0) {
        uVar3 = logger::qtlogging::QLogger::getInstance();
        local_7e4 = (QArrayData *)QString::fromAscii_helper("DBSV",4);
        logger::qtlogging::QLogger::log(local_878,uVar3,(QString *)&local_7e4,4);
        this_02 = (ios_base *)local_190;
        local_800 = &std::stringstream::vtable;
        std::ios_base::ios_base(this_02);
        pcVar18 = _strcmp;
        local_1c4[0] = _strcmp;
        local_11c = 0;
        local_120 = 0;
        local_190[0] = QObject::childEvent;
        local_11b = 0;
        local_118 = 0;
        local_114 = 0;
        local_110 = 0;
        local_10c = 0;
        *(undefined4 *)((int)local_1c4 + *(int *)(_strcmp + -0xc)) = _clear;
        local_1c4[1] = (code *)0x0;
        std::ios::init((streambuf *)((stringstream *)local_1c4 + *(int *)(pcVar18 + -0xc)));
        local_1bc[0] = _swap;
        iVar2 = *(int *)(_swap + -0xc);
        *(undefined4 *)((ostream *)local_1bc + iVar2) = __QObject;
        std::ios::init((streambuf *)((ostream *)local_1bc + iVar2));
        this_01 = alStack_19c;
        *(undefined4 *)((int)local_1c4 + *(int *)(___gxx_personality_v0 + -0xc)) =
             __cxxabiv1::__vmi_class_type_info::vtable;
        local_190[0] = (code *)&std::streambuf::vtable;
        local_1bc[1] = QObject::customEvent;
        local_1bc[2] = (code *)0x0;
        local_1b0[0] = 0;
        local_1b0[1] = 0;
        local_1b0[2] = 0;
        local_1b0[3] = 0;
        local_1b0[4] = 0;
        local_1c4[0] = std::ios_base::~ios_base;
        local_1bc[0] = logger::qtlogging::QLogger::getInstance;
        std::locale::locale(this_01);
        local_1bc[1] = std::stringstream::~stringstream;
        local_198 = 0x18;
        local_194 = &std::stringstream::vtable;
        std::ios::init((streambuf *)this_02);
        std::__ostream_insert<char,std::char_traits<char>>((ostream *)local_1bc,"0x",2);
        iVar2 = *(int *)(local_1bc[0] + -0xc);
        if (acStack_148[iVar2 + 1] == '\0') {
          piVar17 = *(int **)((int)auStack_140 + iVar2);
          if (piVar17 == (int *)0x0) {
            std::__throw_bad_cast();
            std::stringstream::~stringstream((stringstream *)local_1c4);
            std::string::_Rep::_M_dispose((allocator *)(local_800 + -0xc));
            logger::LogBuffer::~LogBuffer((LogBuffer *)local_878);
            QString::~QString((QString *)&local_7e4);
            local_890 = (string *)0x0;
            goto LAB_000170fc;
          }
          if ((char)piVar17[7] == '\0') {
            std::ctype<char>::_M_widen_init();
            (**(code **)(*piVar17 + 0x18))(piVar17,0x20);
          }
          acStack_148[iVar2] = (char)iVar2;
          acStack_148[iVar2 + 1] = '\x01';
        }
        acStack_148[iVar2] = '0';
        *(undefined4 *)((int)local_1bc + *(int *)(local_1bc[0] + -0xc) + 8) = 8;
        *(uint *)((int)local_1b0 + *(int *)(local_1bc[0] + -0xc)) =
             *(uint *)((int)local_1b0 + *(int *)(local_1bc[0] + -0xc)) & 0xffffffb5 | 8;
        std::ostream::_M_insert<unsigned_long>((ulong)local_1bc);
        local_7e0 = &std::stringstream::vtable;
        if (local_1b0[3] == 0) {
          local_890 = (string *)&local_7e0;
          std::string::assign(local_890);
        }
        else if (local_1b0[1] < local_1b0[3]) {
          local_7d8 = (QArrayData *)std::string::_S_construct<char*>(iVar2,local_1b0[3],local_86c,0)
          ;
          local_890 = (string *)&local_7e0;
          std::string::swap(local_890);
          paVar5 = (allocator *)(local_7d8 + -0xc);
          if (paVar5 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) goto LAB_00017108;
        }
        else {
          local_7d8 = (QArrayData *)std::string::_S_construct<char*>(iVar2,local_1b0[1],local_86c,0)
          ;
          local_890 = (string *)&local_7e0;
          std::string::swap(local_890);
          paVar5 = (allocator *)(local_7d8 + -0xc);
          if (paVar5 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
            pQVar13 = local_7d8 + -4;
            DataMemoryBarrier(0xf);
            do {
              iVar2 = *(int *)pQVar13;
              bVar1 = (bool)hasExclusiveAccess(pQVar13);
            } while (!bVar1);
            *(int *)pQVar13 = iVar2 + -1;
            goto LAB_00016678;
          }
        }
        goto LAB_0001573c;
      }
    }
    this_00 = (CarPlayDataServiceAdaptor *)0x0;
    goto LAB_000164e8;
  }
  uVar3 = logger::qtlogging::QLogger::getInstance();
  local_7dc = (QArrayData *)QString::fromAscii_helper("DBSV",4);
  logger::qtlogging::QLogger::log(aLStack_428,uVar3,&local_7dc,4);
  local_810 = &std::stringstream::vtable;
  std::ios_base::ios_base((ios_base *)local_c4);
  pcVar18 = _strcmp;
  local_c4[0] = QObject::childEvent;
  local_50 = 0;
  local_54 = 0;
  local_4f = 0;
  local_4c = 0;
  local_48 = 0;
  local_44 = 0;
  local_40 = 0;
  local_f8[0] = _strcmp;
  *(undefined4 *)((int)local_f8 + *(int *)(_strcmp + -0xc)) = _clear;
  local_f8[1] = (code *)0x0;
  std::ios::init((streambuf *)((stringstream *)local_f8 + *(int *)(pcVar18 + -0xc)));
  local_f0[0] = _swap;
  iVar19 = *(int *)(_swap + -0xc);
  *(undefined4 *)((ostream *)local_f0 + iVar19) = __QObject;
  std::ios::init((streambuf *)((ostream *)local_f0 + iVar19));
  *(undefined4 *)((int)local_f8 + *(int *)(___gxx_personality_v0 + -0xc)) =
       __cxxabiv1::__vmi_class_type_info::vtable;
  puVar20 = &std::stringstream::vtable;
  local_c4[0] = (code *)&std::streambuf::vtable;
  local_f0[0] = logger::qtlogging::QLogger::getInstance;
  local_f8[0] = std::ios_base::~ios_base;
  local_f0[2] = (code *)0x0;
  local_f0[1] = QObject::customEvent;
  local_e4[0] = 0;
  local_e4[1] = 0;
  local_e4[2] = 0;
  local_e4[3] = 0;
  local_e4[4] = 0;
  std::locale::locale(alStack_d0);
  local_cc = 0x18;
  local_f0[1] = std::stringstream::~stringstream;
  local_c8 = &std::stringstream::vtable;
  std::ios::init((streambuf *)local_c4);
  std::__ostream_insert<char,std::char_traits<char>>((ostream *)local_f0,"0x",2);
  iVar19 = *(int *)(local_f0[0] + -0xc);
  if (acStack_7c[iVar19 + 1] != '\0') {
LAB_0001491c:
    acStack_7c[iVar19] = '0';
    *(undefined4 *)((int)local_f0 + *(int *)(local_f0[0] + -0xc) + 8) = 8;
    uVar4 = *(uint *)((int)local_f0 + *(int *)(local_f0[0] + -0xc) + 0xc) & 0xffffffb5;
    *(uint *)((int)local_f0 + *(int *)(local_f0[0] + -0xc) + 0xc) = uVar4 | 8;
    pthread_self();
    std::ostream::_M_insert<unsigned_long>((ulong)local_f0);
    local_7fc = &std::stringstream::vtable;
    if (local_e4[3] == 0) {
      std::string::assign((string *)&local_7fc);
    }
    else if (local_e4[1] < local_e4[3]) {
      local_7d8 = (QArrayData *)std::string::_S_construct<char*>(uVar4,local_e4[3],&local_7e0,0);
      std::string::swap((string *)&local_7fc);
      paVar5 = (allocator *)(local_7d8 + -0xc);
      if (paVar5 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        pQVar13 = local_7d8 + -4;
        DataMemoryBarrier(0xf);
        do {
          iVar19 = *(int *)pQVar13;
          bVar1 = (bool)hasExclusiveAccess(pQVar13);
        } while (!bVar1);
        *(int *)pQVar13 = iVar19 + -1;
LAB_00016948:
        DataMemoryBarrier(0xf);
        if (iVar19 < 1) {
          std::string::_Rep::_M_destroy(paVar5);
        }
      }
    }
    else {
      local_7d8 = (QArrayData *)std::string::_S_construct<char*>(uVar4,local_e4[1],&local_7e0,0);
      std::string::swap((string *)&local_7fc);
      paVar5 = (allocator *)(local_7d8 + -0xc);
      if (paVar5 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        pQVar13 = local_7d8 + -4;
        DataMemoryBarrier(0xf);
        do {
          iVar19 = *(int *)pQVar13;
          bVar1 = (bool)hasExclusiveAccess(pQVar13);
        } while (!bVar1);
        *(int *)pQVar13 = iVar19 + -1;
        goto LAB_00016948;
      }
    }
    local_868 = (string *)&local_7f8;
    std::string::swap((string *)&local_810);
    if ((allocator *)(local_7fc + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar17 = (int *)(local_7fc + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar19 = *piVar17;
        bVar1 = (bool)hasExclusiveAccess(piVar17);
      } while (!bVar1);
      *piVar17 = iVar19 + -1;
      DataMemoryBarrier(0xf);
      if (iVar19 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_7fc + -0xc));
      }
    }
    local_f8[0] = std::ios_base::~ios_base;
    local_c4[0] = (code *)&std::streambuf::vtable;
    local_f0[0] = logger::qtlogging::QLogger::getInstance;
    local_f0[1] = std::stringstream::~stringstream;
    if ((allocator *)(local_c8 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar17 = (int *)(local_c8 + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar19 = *piVar17;
        bVar1 = (bool)hasExclusiveAccess(piVar17);
      } while (!bVar1);
      *piVar17 = iVar19 + -1;
      DataMemoryBarrier(0xf);
      if (iVar19 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_c8 + -0xc));
      }
    }
    local_f0[1] = QObject::customEvent;
    std::locale::~locale(alStack_d0);
    uVar12 = __cxxabiv1::__vmi_class_type_info::vtable;
    uVar11 = __QObject;
    pcVar16 = _swap;
    uVar3 = _clear;
    pcVar18 = _strcmp;
    iVar19 = ___gxx_personality_v0;
    iVar21 = *(int *)(_swap + -0xc);
    iVar10 = *(int *)(_strcmp + -0xc);
    *(undefined4 *)((int)local_f8 + *(int *)(___gxx_personality_v0 + -0xc)) =
         __cxxabiv1::__vmi_class_type_info::vtable;
    local_f0[0] = pcVar16;
    *(undefined4 *)((int)local_f0 + iVar21) = uVar11;
    local_f8[0] = pcVar18;
    *(undefined4 *)((int)local_f8 + iVar10) = uVar3;
    local_f8[1] = (code *)0x0;
    local_c4[0] = QObject::childEvent;
    std::ios_base::~ios_base((ios_base *)local_c4);
    std::ios_base::ios_base((ios_base *)local_7a0);
    local_72c = 0;
    local_730 = 0;
    local_728 = 0;
    local_724 = 0;
    local_720 = 0;
    local_71c = 0;
    local_7d4[0] = pcVar18;
    local_7a0[0] = QObject::childEvent;
    local_72b = local_72c;
    *(undefined4 *)((int)local_7d4 + *(int *)(pcVar18 + -0xc)) = uVar3;
    local_7d4[1] = (code *)0x0;
    std::ios::init((streambuf *)((int)local_7d4 + *(int *)(pcVar18 + -0xc)));
    iVar10 = *(int *)(pcVar16 + -0xc);
    local_7cc[0] = pcVar16;
    *(undefined4 *)((int)local_7cc + iVar10) = uVar11;
    std::ios::init((streambuf *)((int)local_7cc + iVar10));
    *(undefined4 *)((int)local_7d4 + *(int *)(iVar19 + -0xc)) = uVar12;
    local_7cc[1] = QObject::customEvent;
    local_7cc[2] = (code *)0x0;
    local_7cc[3] = (code *)0x0;
    local_7bc = 0;
    local_7b8 = 0;
    local_7b4 = 0;
    local_7b0 = 0;
    local_7d4[0] = std::ios_base::~ios_base;
    local_7cc[0] = logger::qtlogging::QLogger::getInstance;
    local_7a0[0] = (code *)&std::streambuf::vtable;
    std::locale::locale(alStack_7ac);
    local_7cc[1] = std::stringstream::~stringstream;
    local_7a4 = &std::stringstream::vtable;
    local_7a8 = 0x18;
    std::ios::init((streambuf *)local_7a0);
    std::__ostream_insert<char,std::char_traits<char>>((ostream *)local_7cc,"tid: ",5);
    poVar6 = std::__ostream_insert<char,std::char_traits<char>>
                       ((ostream *)local_7cc,local_810,*(int *)(local_810 + -0xc));
    std::__ostream_insert<char,std::char_traits<char>>(poVar6,":",1);
    local_7f8 = &std::stringstream::vtable;
    if (local_7b4 == 0) {
      std::string::assign(local_868);
    }
    else if (local_7bc < local_7b4) {
      local_7d8 = (QArrayData *)std::string::_S_construct<char*>(poVar6,local_7b4,&local_7e0,0);
      std::string::swap(local_868);
      paVar5 = (allocator *)(local_7d8 + -0xc);
      if (paVar5 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        pQVar13 = local_7d8 + -4;
        DataMemoryBarrier(0xf);
        do {
          iVar19 = *(int *)pQVar13;
          bVar1 = (bool)hasExclusiveAccess(pQVar13);
        } while (!bVar1);
        *(int *)pQVar13 = iVar19 + -1;
LAB_000168c4:
        DataMemoryBarrier(0xf);
        if (iVar19 < 1) {
          std::string::_Rep::_M_destroy(paVar5);
        }
      }
    }
    else {
      local_7d8 = (QArrayData *)std::string::_S_construct<char*>(poVar6,local_7bc,&local_7e0,0);
      std::string::swap(local_868);
      paVar5 = (allocator *)(local_7d8 + -0xc);
      if (paVar5 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
        pQVar13 = local_7d8 + -4;
        DataMemoryBarrier(0xf);
        do {
          iVar19 = *(int *)pQVar13;
          bVar1 = (bool)hasExclusiveAccess(pQVar13);
        } while (!bVar1);
        *(int *)pQVar13 = iVar19 + -1;
        goto LAB_000168c4;
      }
    }
    logger::LogBuffer::operator<<(aLStack_428,local_868);
    if ((allocator *)(local_7f8 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar17 = (int *)(local_7f8 + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar19 = *piVar17;
        bVar1 = (bool)hasExclusiveAccess(piVar17);
      } while (!bVar1);
      *piVar17 = iVar19 + -1;
      DataMemoryBarrier(0xf);
      if (iVar19 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_7f8 + -0xc));
      }
    }
    local_7d4[0] = std::ios_base::~ios_base;
    local_7a0[0] = (code *)&std::streambuf::vtable;
    local_7cc[0] = logger::qtlogging::QLogger::getInstance;
    local_7cc[1] = std::stringstream::~stringstream;
    if ((allocator *)(local_7a4 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar17 = (int *)(local_7a4 + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar19 = *piVar17;
        bVar1 = (bool)hasExclusiveAccess(piVar17);
      } while (!bVar1);
      *piVar17 = iVar19 + -1;
      DataMemoryBarrier(0xf);
      if (iVar19 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_7a4 + -0xc));
      }
    }
    local_7cc[1] = QObject::customEvent;
    std::locale::~locale(alStack_7ac);
    pcVar18 = _swap;
    pcVar16 = _strcmp;
    iVar10 = *(int *)(_swap + -0xc);
    iVar19 = *(int *)(_strcmp + -0xc);
    *(undefined4 *)((int)local_7d4 + *(int *)(___gxx_personality_v0 + -0xc)) =
         __cxxabiv1::__vmi_class_type_info::vtable;
    uVar3 = _clear;
    local_7cc[0] = pcVar18;
    *(undefined4 *)((int)local_7cc + iVar10) = __QObject;
    local_7d4[0] = pcVar16;
    *(undefined4 *)((int)local_7d4 + iVar19) = uVar3;
    local_7a0[0] = QObject::childEvent;
    local_7d4[1] = (code *)0x0;
    std::ios_base::~ios_base((ios_base *)local_7a0);
    pLVar7 = (LogBuffer *)
             logger::LogBuffer::operator<<
                       (aLStack_428,
                        "virtual QObject* CarPlayHmiServiceAdaptorPlugin::createAdaptor(QObject*)");
    pLVar7 = (LogBuffer *)logger::LogBuffer::operator<<(pLVar7,"Object");
    pLVar7 = (LogBuffer *)logger::LogBuffer::operator<<(pLVar7,"/com/ovip/carplay/CarPlayQtService")
    ;
    logger::LogBuffer::operator<<(pLVar7,"registered over systemBus");
    if ((allocator *)(local_810 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      piVar17 = (int *)(local_810 + -4);
      DataMemoryBarrier(0xf);
      do {
        iVar19 = *piVar17;
        bVar1 = (bool)hasExclusiveAccess(piVar17);
      } while (!bVar1);
      *piVar17 = iVar19 + -1;
      DataMemoryBarrier(0xf);
      if (iVar19 < 1) {
        std::string::_Rep::_M_destroy((allocator *)(local_810 + -0xc));
      }
    }
    pLVar7 = aLStack_428;
    goto LAB_00014d80;
  }
  piVar17 = *(int **)((int)auStack_74 + iVar19);
  if (piVar17 != (int *)0x0) {
    if ((char)piVar17[7] == '\0') {
      std::ctype<char>::_M_widen_init();
      (**(code **)(*piVar17 + 0x18))(piVar17,0x20);
    }
    acStack_7c[iVar19] = (char)iVar19;
    acStack_7c[iVar19 + 1] = '\x01';
    goto LAB_0001491c;
  }
  std::__throw_bad_cast();
  this_01 = (locale *)aoStack_838;
  std::stringstream::~stringstream((stringstream *)local_f8);
  pcVar15 = local_810;
  std::string::_Rep::_M_dispose((allocator *)(local_810 + -0xc));
  logger::LogBuffer::~LogBuffer(aLStack_428);
LAB_00017480:
  local_86c = (string *)&local_7dc;
  this_02 = (ios_base *)local_c4;
  QString::~QString((QString *)local_86c);
LAB_000170fc:
  QDBusConnection::~QDBusConnection((QDBusConnection *)aQStack_814);
  paVar5 = (allocator *)__cxa_end_cleanup();
LAB_00017108:
  paVar14 = paVar5 + 8;
  DataMemoryBarrier(0xf);
  do {
    iVar2 = *(int *)paVar14;
    bVar1 = (bool)hasExclusiveAccess(paVar14);
  } while (!bVar1);
  *(int *)paVar14 = iVar2 + -1;
LAB_00016678:
  DataMemoryBarrier(0xf);
  if (iVar2 < 1) {
    std::string::_Rep::_M_destroy(paVar5);
  }
LAB_0001573c:
  local_86c = (string *)&local_7dc;
  local_878 = (stringstream *)local_f8;
  std::string::swap((string *)&local_800);
  if ((allocator *)(local_7e0 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    piVar17 = (int *)(local_7e0 + -4);
    DataMemoryBarrier(0xf);
    do {
      iVar2 = *piVar17;
      bVar1 = (bool)hasExclusiveAccess(piVar17);
    } while (!bVar1);
    *piVar17 = iVar2 + -1;
    DataMemoryBarrier(0xf);
    if (iVar2 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_7e0 + -0xc));
    }
  }
  local_1c4[0] = (code *)(puVar20 + 0xc);
  local_190[0] = (code *)(puVar20 + 0x34);
  local_1bc[0] = (code *)(puVar20 + 0x20);
  local_1bc[1] = std::stringstream::~stringstream;
  if ((allocator *)(local_194 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    piVar17 = (int *)(local_194 + -4);
    DataMemoryBarrier(0xf);
    do {
      iVar2 = *piVar17;
      bVar1 = (bool)hasExclusiveAccess(piVar17);
    } while (!bVar1);
    *piVar17 = iVar2 + -1;
    DataMemoryBarrier(0xf);
    if (iVar2 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_194 + -0xc));
    }
  }
  local_1bc[1] = QObject::customEvent;
  std::locale::~locale(this_01);
  pcVar18 = *(code **)(pcVar15 + 8);
  uVar11 = *(undefined4 *)(pcVar15 + 0x18);
  iVar19 = *(int *)(pcVar15 + 4);
  pcVar16 = *(code **)(pcVar15 + 0x10);
  iVar2 = *(int *)(pcVar18 + -0xc);
  iVar10 = *(int *)(pcVar16 + -0xc);
  uVar12 = *(undefined4 *)(pcVar15 + 0x14);
  uVar3 = *(undefined4 *)(pcVar15 + 0xc);
  *(undefined4 *)((int)local_1c4 + *(int *)(iVar19 + -0xc)) = uVar11;
  local_1bc[0] = pcVar16;
  *(undefined4 *)((int)local_1bc + iVar10) = uVar12;
  local_1c4[0] = pcVar18;
  *(undefined4 *)((int)local_1c4 + iVar2) = uVar3;
  local_1c4[1] = (code *)0x0;
  local_190[0] = QObject::childEvent;
  std::ios_base::~ios_base(this_02);
  std::ios_base::ios_base((ios_base *)local_4b0);
  local_43c = 0;
  local_440 = 0;
  local_438 = 0;
  local_434 = 0;
  local_430 = 0;
  local_42c = 0;
  local_4e4[0] = pcVar18;
  local_4b0[0] = QObject::childEvent;
  local_43b = local_43c;
  *(undefined4 *)((int)local_4e4 + *(int *)(pcVar18 + -0xc)) = uVar3;
  local_4e4[1] = (code *)0x0;
  std::ios::init((streambuf *)((int)local_4e4 + *(int *)(pcVar18 + -0xc)));
  iVar2 = *(int *)(pcVar16 + -0xc);
  local_4dc[0] = pcVar16;
  *(undefined4 *)((int)local_4dc + iVar2) = uVar12;
  std::ios::init((streambuf *)((int)local_4dc + iVar2));
  *(undefined4 *)((int)local_4e4 + *(int *)(iVar19 + -0xc)) = uVar11;
  local_4b0[0] = (code *)(puVar20 + 0x34);
  local_4dc[0] = (code *)(puVar20 + 0x20);
  local_4dc[1] = QObject::customEvent;
  local_4dc[2] = (code *)0x0;
  local_4dc[3] = (code *)0x0;
  local_4cc = 0;
  local_4c8 = 0;
  local_4c4 = 0;
  local_4c0 = 0;
  local_4e4[0] = (code *)(puVar20 + 0xc);
  std::locale::locale(alStack_4bc);
  local_4dc[1] = std::stringstream::~stringstream;
  local_4b8 = 0x18;
  local_4b4 = &std::stringstream::vtable;
  std::ios::init((streambuf *)local_4b0);
  std::__ostream_insert<char,std::char_traits<char>>((ostream *)local_4dc,"tid: ",5);
  poVar6 = std::__ostream_insert<char,std::char_traits<char>>
                     ((ostream *)local_4dc,local_800,*(int *)(local_800 + -0xc));
  std::__ostream_insert<char,std::char_traits<char>>(poVar6,":",1);
  local_7dc = (QArrayData *)&std::stringstream::vtable;
  if (local_4c4 == 0) {
    std::string::assign(local_86c);
  }
  else if (local_4cc < local_4c4) {
    local_7d8 = (QArrayData *)std::string::_S_construct<char*>(poVar6,local_4c4,local_890,0);
    std::string::swap(local_86c);
    paVar5 = (allocator *)(local_7d8 + -0xc);
    if (paVar5 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      pQVar13 = local_7d8 + -4;
      DataMemoryBarrier(0xf);
      do {
        iVar2 = *(int *)pQVar13;
        bVar1 = (bool)hasExclusiveAccess(pQVar13);
      } while (!bVar1);
      *(int *)pQVar13 = iVar2 + -1;
LAB_000165f8:
      DataMemoryBarrier(0xf);
      if (iVar2 < 1) {
        std::string::_Rep::_M_destroy(paVar5);
      }
    }
  }
  else {
    local_7d8 = (QArrayData *)std::string::_S_construct<char*>(poVar6,local_4cc,local_890,0);
    std::string::swap(local_86c);
    paVar5 = (allocator *)(local_7d8 + -0xc);
    if (paVar5 != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
      pQVar13 = local_7d8 + -4;
      DataMemoryBarrier(0xf);
      do {
        iVar2 = *(int *)pQVar13;
        bVar1 = (bool)hasExclusiveAccess(pQVar13);
      } while (!bVar1);
      *(int *)pQVar13 = iVar2 + -1;
      goto LAB_000165f8;
    }
  }
  logger::LogBuffer::operator<<((LogBuffer *)local_878,local_86c);
  if ((allocator *)(local_7dc + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    pQVar13 = local_7dc + -4;
    DataMemoryBarrier(0xf);
    do {
      iVar2 = *(int *)pQVar13;
      bVar1 = (bool)hasExclusiveAccess(pQVar13);
    } while (!bVar1);
    *(int *)pQVar13 = iVar2 + -1;
    DataMemoryBarrier(0xf);
    if (iVar2 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_7dc + -0xc));
    }
  }
  local_4e4[0] = (code *)(puVar20 + 0xc);
  local_4b0[0] = (code *)(puVar20 + 0x34);
  local_4dc[1] = std::stringstream::~stringstream;
  local_4dc[0] = (code *)(puVar20 + 0x20);
  if ((allocator *)(local_4b4 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    piVar17 = (int *)(local_4b4 + -4);
    DataMemoryBarrier(0xf);
    do {
      iVar2 = *piVar17;
      bVar1 = (bool)hasExclusiveAccess(piVar17);
    } while (!bVar1);
    *piVar17 = iVar2 + -1;
    DataMemoryBarrier(0xf);
    if (iVar2 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_4b4 + -0xc));
    }
  }
  local_4dc[1] = QObject::customEvent;
  std::locale::~locale(alStack_4bc);
  pcVar16 = *(code **)(pcVar15 + 0x10);
  pcVar18 = *(code **)(pcVar15 + 8);
  iVar2 = *(int *)(pcVar16 + -0xc);
  iVar19 = *(int *)(pcVar18 + -0xc);
  *(undefined4 *)((int)local_4e4 + *(int *)(*(int *)(pcVar15 + 4) + -0xc)) =
       *(undefined4 *)(pcVar15 + 0x18);
  uVar3 = *(undefined4 *)(pcVar15 + 0xc);
  local_4dc[0] = pcVar16;
  *(undefined4 *)((int)local_4dc + iVar2) = *(undefined4 *)(pcVar15 + 0x14);
  local_4e4[0] = pcVar18;
  *(undefined4 *)((int)local_4e4 + iVar19) = uVar3;
  local_4e4[1] = (code *)0x0;
  local_4b0[0] = QObject::childEvent;
  std::ios_base::~ios_base((ios_base *)local_4b0);
  pLVar7 = (LogBuffer *)
           logger::LogBuffer::operator<<
                     ((LogBuffer *)local_878,
                      "virtual QObject* CarPlayHmiServiceAdaptorPlugin::createAdaptor(QObject*)");
  logger::LogBuffer::operator<<(pLVar7,"DBus service config OK, create adaptor");
  if ((allocator *)(local_800 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    piVar17 = (int *)(local_800 + -4);
    DataMemoryBarrier(0xf);
    do {
      iVar2 = *piVar17;
      bVar1 = (bool)hasExclusiveAccess(piVar17);
    } while (!bVar1);
    *piVar17 = iVar2 + -1;
    DataMemoryBarrier(0xf);
    if (iVar2 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_800 + -0xc));
    }
  }
  logger::LogBuffer::~LogBuffer((LogBuffer *)local_878);
  if (*(int *)local_7e4 == 0) {
LAB_00015ad8:
    QArrayData::deallocate(local_7e4,2,4);
  }
  else if (*(int *)local_7e4 != -1) {
    do {
      iVar2 = *(int *)local_7e4;
      bVar1 = (bool)hasExclusiveAccess(local_7e4);
    } while (!bVar1);
    *(int *)local_7e4 = iVar2 + -1;
    if (iVar2 + -1 == 0) goto LAB_00015ad8;
  }
  if (param_1 == (QObject *)0x0) {
    pIVar9 = (ICarPlayDBusServer *)0x0;
  }
  else {
    pIVar9 = (ICarPlayDBusServer *)
             __dynamic_cast(param_1,&QObject::typeinfo,&ICarPlayDBusServer::typeinfo,0);
  }
  this_00 = operator_new(8);
  CarPlayDataServiceAdaptor::CarPlayDataServiceAdaptor(this_00,pIVar9);
LAB_000164e8:
  QDBusConnection::~QDBusConnection((QDBusConnection *)aQStack_814);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this_00);
  }
  return;
}



//==== createAdaptor @ 00017d98 size=8

/* non-virtual thunk to CarPlayHmiServiceAdaptorPlugin::createAdaptor(QObject*) */

void __thiscall
CarPlayHmiServiceAdaptorPlugin::createAdaptor(CarPlayHmiServiceAdaptorPlugin *this,QObject *param_1)

{
  createAdaptor(this + -8,param_1);
  return;
}



//==== ~IServiceAdaptorPlugin @ 00017da0 size=76

/* IServiceAdaptorPlugin::~IServiceAdaptorPlugin() */

void __thiscall IServiceAdaptorPlugin::~IServiceAdaptorPlugin(IServiceAdaptorPlugin *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR__IServiceAdaptorPlugin_00024020;
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== ~IServiceAdaptorPlugin @ 00017df8 size=88

/* IServiceAdaptorPlugin::~IServiceAdaptorPlugin() */

void __thiscall IServiceAdaptorPlugin::~IServiceAdaptorPlugin(IServiceAdaptorPlugin *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR__IServiceAdaptorPlugin_00024020;
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~stringbuf @ 00017e5c size=220

/* WARNING: Removing unreachable block (ram,0x00017f24) */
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
  *(code **)this = std::stringstream::~stringstream;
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
  *(code **)this = QObject::customEvent;
  std::locale::~locale((locale *)(this + 0x1c));
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~stringbuf @ 00017f50 size=228

/* WARNING: Removing unreachable block (ram,0x00018020) */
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
  *(code **)this = std::stringstream::~stringstream;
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
  *(code **)this = QObject::customEvent;
  std::locale::~locale((locale *)(this + 0x1c));
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~QString @ 0001804c size=140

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
    if (*(int *)pQVar3 == -1) goto LAB_0001808c;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0001808c;
    pQVar3 = *(QArrayData **)this;
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0001808c:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== _S_construct<char*> @ 000180e0 size=232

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
    __dest = (uint *)&stringstream::vtable;
  }
  else {
    if (param_1 == (undefined1 *)0x0) {
      if (param_2 != (undefined1 *)0x0) {
        std::__throw_logic_error("basic_string::_S_construct null not valid");
        goto LAB_000181c4;
      }
      puVar2 = (uint *)std::string::_Rep::_S_create(0,0,param_3);
      __dest = puVar2 + 3;
      __n = 0;
LAB_00018188:
      __dest = memcpy(__dest,param_1,__n);
    }
    else {
      __n = (int)param_2 - (int)param_1;
      puVar2 = (uint *)std::string::_Rep::_S_create(__n,0,param_3);
      __dest = puVar2 + 3;
      if (__n != 1) goto LAB_00018188;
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
LAB_000181c4:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail();
}



//==== thread_id @ 000181d8 size=1352

/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x00018558 */
/* WARNING: Removing unreachable block (ram,0x00018730) */
/* WARNING: Removing unreachable block (ram,0x0001871c) */
/* WARNING: Removing unreachable block (ram,0x000187a8) */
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
  undefined *local_f0;
  char *local_ec;
  code *local_e8 [2];
  code *local_e0 [3];
  uint local_d4 [5];
  locale alStack_c0 [4];
  undefined4 local_bc;
  undefined *local_b8;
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
  *(undefined **)this = &std::stringstream::vtable;
  std::ios_base::ios_base((ios_base *)local_b4);
  pcVar6 = _strcmp;
  local_40 = 0;
  local_44 = 0;
  local_b4[0] = QObject::childEvent;
  local_3f = 0;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  local_30 = 0;
  local_e8[0] = _strcmp;
  *(undefined4 *)((int)local_e8 + *(int *)(_strcmp + -0xc)) = _clear;
  local_e8[1] = (code *)0x0;
  std::ios::init((streambuf *)((int)local_e8 + *(int *)(pcVar6 + -0xc)));
  local_e0[0] = _swap;
  iVar8 = *(int *)(_swap + -0xc);
  *(undefined4 *)((ostream *)local_e0 + iVar8) = __QObject;
  std::ios::init((streambuf *)((ostream *)local_e0 + iVar8));
  *(undefined4 *)((int)local_e8 + *(int *)(___gxx_personality_v0 + -0xc)) =
       __cxxabiv1::__vmi_class_type_info::vtable;
  local_e8[0] = std::ios_base::~ios_base;
  local_b4[0] = (code *)&std::streambuf::vtable;
  local_e0[0] = logger::qtlogging::QLogger::getInstance;
  local_e0[2] = (code *)0x0;
  local_e0[1] = QObject::customEvent;
  local_d4[0] = 0;
  local_d4[1] = 0;
  local_d4[2] = 0;
  local_d4[3] = 0;
  local_d4[4] = 0;
  std::locale::locale(alStack_c0);
  local_bc = 0x18;
  local_e0[1] = std::stringstream::~stringstream;
  local_b8 = &std::stringstream::vtable;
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
      goto LAB_000183bc;
    }
    std::__throw_bad_cast();
    std::stringstream::~stringstream((stringstream *)local_e8);
    std::string::_Rep::_M_dispose((allocator *)(*(int *)this + -0xc));
    paVar5 = (allocator *)__cxa_end_cleanup();
LAB_000186b4:
    paVar7 = paVar5 + 8;
    DataMemoryBarrier(0xf);
    do {
      iVar8 = *(int *)paVar7;
      bVar1 = (bool)hasExclusiveAccess(paVar7);
    } while (!bVar1);
    *(int *)paVar7 = iVar8 + -1;
  }
  else {
LAB_000183bc:
    acStack_6c[iVar8] = '0';
    *(undefined4 *)((int)local_e0 + *(int *)(local_e0[0] + -0xc) + 8) = 8;
    uVar4 = *(uint *)((int)local_e0 + *(int *)(local_e0[0] + -0xc) + 0xc) & 0xffffffb5;
    *(uint *)((int)local_e0 + *(int *)(local_e0[0] + -0xc) + 0xc) = uVar4 | 8;
    pthread_self();
    std::ostream::_M_insert<unsigned_long>((ulong)local_e0);
    local_f0 = &std::stringstream::vtable;
    if (local_d4[3] == 0) {
      std::string::assign((string *)&local_f0);
      goto LAB_0001845c;
    }
    if (local_d4[3] <= local_d4[1]) {
      local_ec = std::string::_S_construct<char*>(uVar4,local_d4[1],auStack_f4,0);
      std::string::swap((string *)&local_f0);
      paVar5 = (allocator *)(local_ec + -0xc);
      if (paVar5 == (allocator *)&std::string::_Rep::_S_empty_rep_storage) goto LAB_0001845c;
      goto LAB_000186b4;
    }
    local_ec = std::string::_S_construct<char*>(uVar4,local_d4[3],auStack_f4,0);
    std::string::swap((string *)&local_f0);
    paVar5 = (allocator *)(local_ec + -0xc);
    if (paVar5 == (allocator *)&std::string::_Rep::_S_empty_rep_storage) goto LAB_0001845c;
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
LAB_0001845c:
  std::string::swap((string *)this);
  if ((allocator *)(local_f0 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    piVar11 = (int *)(local_f0 + -4);
    DataMemoryBarrier(0xf);
    do {
      iVar8 = *piVar11;
      bVar1 = (bool)hasExclusiveAccess(piVar11);
    } while (!bVar1);
    *piVar11 = iVar8 + -1;
    DataMemoryBarrier(0xf);
    if (iVar8 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_f0 + -0xc));
    }
  }
  local_e8[0] = std::ios_base::~ios_base;
  local_e0[1] = std::stringstream::~stringstream;
  local_b4[0] = (code *)&std::streambuf::vtable;
  local_e0[0] = logger::qtlogging::QLogger::getInstance;
  if ((allocator *)(local_b8 + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    piVar11 = (int *)(local_b8 + -4);
    DataMemoryBarrier(0xf);
    do {
      iVar8 = *piVar11;
      bVar1 = (bool)hasExclusiveAccess(piVar11);
    } while (!bVar1);
    *piVar11 = iVar8 + -1;
    DataMemoryBarrier(0xf);
    if (iVar8 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_b8 + -0xc));
    }
  }
  local_e0[1] = QObject::customEvent;
  std::locale::~locale(alStack_c0);
  uVar3 = __QObject;
  uVar2 = _clear;
  pcVar6 = _swap;
  pcVar9 = _strcmp;
  iVar10 = *(int *)(_swap + -0xc);
  iVar8 = *(int *)(_strcmp + -0xc);
  *(undefined4 *)((int)local_e8 + *(int *)(___gxx_personality_v0 + -0xc)) =
       __cxxabiv1::__vmi_class_type_info::vtable;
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



//==== metaObject @ 000187e4 size=112

/* WARNING: Removing unreachable block (ram,0x00018850) */
/* CarPlayDataServiceAdaptor::metaObject() const */

void __thiscall CarPlayDataServiceAdaptor::metaObject(CarPlayDataServiceAdaptor *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== sgnConnectionStateChanged @ 00018860 size=104

/* CarPlayDataServiceAdaptor::sgnConnectionStateChanged(int) */

void __thiscall
CarPlayDataServiceAdaptor::sgnConnectionStateChanged(CarPlayDataServiceAdaptor *this,int param_1)

{
  int local_24 [2];
  void *local_1c;
  int *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_24;
  local_14 = __stack_chk_guard;
  local_24[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sgnPrivacyChanged @ 000188d4 size=104

/* CarPlayDataServiceAdaptor::sgnPrivacyChanged(bool) */

void __thiscall
CarPlayDataServiceAdaptor::sgnPrivacyChanged(CarPlayDataServiceAdaptor *this,bool param_1)

{
  undefined1 local_21 [5];
  void *local_1c;
  undefined1 *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_21;
  local_14 = __stack_chk_guard;
  local_21[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,1,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sgnIsDevicePluggedIn @ 00018948 size=104

/* CarPlayDataServiceAdaptor::sgnIsDevicePluggedIn(bool) */

void __thiscall
CarPlayDataServiceAdaptor::sgnIsDevicePluggedIn(CarPlayDataServiceAdaptor *this,bool param_1)

{
  undefined1 local_21 [5];
  void *local_1c;
  undefined1 *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_21;
  local_14 = __stack_chk_guard;
  local_21[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,2,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sgnRequestPhoneScreen @ 000189bc size=80

/* WARNING: Removing unreachable block (ram,0x00018a08) */
/* CarPlayDataServiceAdaptor::sgnRequestPhoneScreen() */

void __thiscall CarPlayDataServiceAdaptor::sgnRequestPhoneScreen(CarPlayDataServiceAdaptor *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,3,(void **)0x0);
  return;
}



//==== sgnCPFocusRequested @ 00018a18 size=80

/* WARNING: Removing unreachable block (ram,0x00018a64) */
/* CarPlayDataServiceAdaptor::sgnCPFocusRequested() */

void __thiscall CarPlayDataServiceAdaptor::sgnCPFocusRequested(CarPlayDataServiceAdaptor *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,4,(void **)0x0);
  return;
}



//==== qt_static_metacall @ 00018a74 size=764

/* WARNING: Removing unreachable block (ram,0x00018a08) */
/* WARNING: Removing unreachable block (ram,0x00018a64) */
/* CarPlayDataServiceAdaptor::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void CarPlayDataServiceAdaptor::qt_static_metacall
               (QObject *param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  undefined4 *puVar2;
  code *pcVar3;
  undefined4 uStack_24;
  void *pvStack_1c;
  undefined4 *puStack_18;
  int local_14;
  
  iVar1 = __stack_chk_guard;
  local_14 = __stack_chk_guard;
  if (param_2 == 0) {
    switch(param_3) {
    case 0:
      uStack_24 = *(undefined4 *)param_4[1];
      pvStack_1c = (void *)0x0;
      puStack_18 = &uStack_24;
      QMetaObject::activate(param_1,(QMetaObject *)&staticMetaObject,0,&pvStack_1c);
      if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
        __stack_chk_fail();
      }
      return;
    case 1:
      uStack_24 = CONCAT13(*(undefined1 *)param_4[1],(undefined3)uStack_24);
      pvStack_1c = (void *)0x0;
      puStack_18 = (undefined4 *)((int)&uStack_24 + 3);
      QMetaObject::activate(param_1,(QMetaObject *)&staticMetaObject,1,&pvStack_1c);
      if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
        __stack_chk_fail();
      }
      return;
    case 2:
      uStack_24 = CONCAT13(*(undefined1 *)param_4[1],(undefined3)uStack_24);
      pvStack_1c = (void *)0x0;
      puStack_18 = (undefined4 *)((int)&uStack_24 + 3);
      QMetaObject::activate(param_1,(QMetaObject *)&staticMetaObject,2,&pvStack_1c);
      if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
        __stack_chk_fail();
      }
      return;
    case 3:
      QMetaObject::activate(param_1,(QMetaObject *)&staticMetaObject,3,(void **)0x0);
      return;
    case 4:
      QMetaObject::activate(param_1,(QMetaObject *)&staticMetaObject,4,(void **)0x0);
      return;
    case 5:
      (**(code **)(**(int **)(*(int *)(param_1 + 4) + 8) + 0x38))();
      if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
        __stack_chk_fail();
      }
      return;
    case 6:
      (**(code **)(**(int **)(*(int *)(param_1 + 4) + 8) + 0x3c))();
      if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
        __stack_chk_fail();
      }
      return;
    case 7:
      (**(code **)(**(int **)(*(int *)(param_1 + 4) + 8) + 0x30))();
      if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
        __stack_chk_fail();
      }
      return;
    case 8:
      (**(code **)(**(int **)(*(int *)(param_1 + 4) + 8) + 0x34))();
      if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
        __stack_chk_fail();
      }
      return;
    case 9:
      (**(code **)(**(int **)(*(int *)(param_1 + 4) + 8) + 0x40))();
      if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
        __stack_chk_fail();
      }
      return;
    }
    goto switchD_00018aa0_default;
  }
  if (param_2 != 10) goto switchD_00018aa0_default;
  puVar2 = (undefined4 *)param_4[1];
  param_4 = (undefined4 *)*param_4;
  if (((code *)*puVar2 == sgnConnectionStateChanged) && (puVar2[1] == 0)) {
    *param_4 = 0;
  }
  pcVar3 = (code *)*puVar2;
  if (pcVar3 == sgnPrivacyChanged) {
    if (puVar2[1] == 0) {
      *param_4 = 1;
      pcVar3 = (code *)*puVar2;
      goto LAB_00018b08;
    }
  }
  else {
LAB_00018b08:
    if (pcVar3 == sgnIsDevicePluggedIn) {
      if (puVar2[1] != 0) goto switchD_00018aa0_default;
      *param_4 = 2;
      pcVar3 = (code *)*puVar2;
    }
    if (pcVar3 == sgnRequestPhoneScreen) {
      if (puVar2[1] != 0) goto switchD_00018aa0_default;
      *param_4 = 3;
      pcVar3 = (code *)*puVar2;
    }
  }
  if ((pcVar3 == sgnCPFocusRequested) && (puVar2[1] == 0)) {
    *param_4 = 4;
  }
switchD_00018aa0_default:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00018d14 size=160

/* CarPlayDataServiceAdaptor::qt_metacast(char const*) */

void __thiscall
CarPlayDataServiceAdaptor::qt_metacast(CarPlayDataServiceAdaptor *this,char *param_1)

{
  int iVar1;
  CarPlayDataServiceAdaptor *pCVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (CarPlayDataServiceAdaptor *)0x0;
  }
  else {
    pCVar2 = (CarPlayDataServiceAdaptor *)strcmp(param_1,"CarPlayDataServiceAdaptor");
    if (pCVar2 != (CarPlayDataServiceAdaptor *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QDBusAbstractAdaptor::qt_metacast((char *)this);
        return;
      }
      goto LAB_00018da4;
    }
  }
  pCVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00018da4:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pCVar2);
}



//==== qt_metacall @ 00018db4 size=160

/* CarPlayDataServiceAdaptor::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
CarPlayDataServiceAdaptor::qt_metacall
          (CarPlayDataServiceAdaptor *this,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  int iVar2;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QDBusAbstractAdaptor::qt_metacall();
  if (-1 < iVar2) {
    if (param_2 == 0) {
      if (iVar2 < 10) {
        qt_static_metacall(this,0,iVar2,param_4);
      }
    }
    else {
      if (param_2 != 0xc) goto LAB_00018e00;
      if (iVar2 < 10) {
        *(undefined4 *)*param_4 = 0xffffffff;
      }
    }
    iVar2 = iVar2 + -10;
  }
LAB_00018e00:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== qt_static_metacall @ 00018e5c size=60

/* WARNING: Removing unreachable block (ram,0x00018e94) */
/* CarPlayHmiServiceAdaptorPlugin::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void CarPlayHmiServiceAdaptorPlugin::qt_static_metacall(void)

{
  return;
}



//==== metaObject @ 00018ea0 size=124

/* WARNING: Removing unreachable block (ram,0x00018f0c) */
/* CarPlayHmiServiceAdaptorPlugin::metaObject() const */

void __thiscall CarPlayHmiServiceAdaptorPlugin::metaObject(CarPlayHmiServiceAdaptorPlugin *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_plugin_query_metadata @ 00018f1c size=68

/* WARNING: Removing unreachable block (ram,0x00018f5c) */

void qt_plugin_query_metadata(void)

{
  return;
}



//==== qt_plugin_instance @ 00018f6c size=492

void qt_plugin_instance(void)

{
  bool bVar1;
  int iVar2;
  CarPlayHmiServiceAdaptorPlugin *pCVar3;
  int *piVar4;
  int iVar5;
  int *piVar6;
  
  iVar2 = __stack_chk_guard;
  if (((DAT_000245e4 & 1) == 0) && (iVar5 = __cxa_guard_acquire(&DAT_000245e4), iVar5 != 0)) {
    DAT_000245e8 = (int *)0x0;
    DAT_000245ec = (CarPlayHmiServiceAdaptorPlugin *)0x0;
    __cxa_guard_release(&DAT_000245e4);
    __aeabi_atexit(&DAT_000245e8,QPointer<QObject>::~QPointer,&DAT_000245dc);
  }
  if (((DAT_000245e8 == (int *)0x0) || (DAT_000245e8[1] == 0)) ||
     (DAT_000245ec == (CarPlayHmiServiceAdaptorPlugin *)0x0)) {
    pCVar3 = operator_new(0xc);
    CarPlayHmiServiceAdaptorPlugin::CarPlayHmiServiceAdaptorPlugin(pCVar3);
    if (pCVar3 == (CarPlayHmiServiceAdaptorPlugin *)0x0) {
      if (DAT_000245e8 != (int *)0x0) {
        piVar4 = (int *)0x0;
        piVar6 = DAT_000245e8;
LAB_00019098:
        do {
          iVar5 = *piVar6;
          bVar1 = (bool)hasExclusiveAccess(piVar6);
        } while (!bVar1);
        *piVar6 = iVar5 + -1;
        if ((iVar5 + -1 == 0) && (DAT_000245e8 != (int *)0x0)) {
          operator_delete(DAT_000245e8);
        }
        goto LAB_000190b4;
      }
    }
    else {
      piVar4 = (int *)QtSharedPointer::ExternalRefCountData::getAndRef((QObject *)pCVar3);
      if (piVar4 != DAT_000245e8) {
        if (piVar4 != (int *)0x0) {
          do {
            bVar1 = (bool)hasExclusiveAccess(piVar4);
          } while (!bVar1);
          *piVar4 = *piVar4 + 1;
        }
        piVar6 = DAT_000245e8;
        if (DAT_000245e8 != (int *)0x0) goto LAB_00019098;
LAB_000190b4:
        DAT_000245e8 = piVar4;
        DAT_000245ec = pCVar3;
      }
      if (piVar4 != (int *)0x0) {
        do {
          iVar5 = *piVar4;
          bVar1 = (bool)hasExclusiveAccess(piVar4);
        } while (!bVar1);
        *piVar4 = iVar5 + -1;
        if (iVar5 + -1 == 0) {
          operator_delete(piVar4);
        }
      }
    }
    pCVar3 = (CarPlayHmiServiceAdaptorPlugin *)0x0;
    if (DAT_000245e8 == (int *)0x0) goto LAB_00018fd8;
    if (DAT_000245e8[1] == 0) {
      pCVar3 = (CarPlayHmiServiceAdaptorPlugin *)0x0;
      goto LAB_00018fd8;
    }
  }
  pCVar3 = DAT_000245ec;
LAB_00018fd8:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(pCVar3);
  }
  return;
}



//==== qt_metacast @ 00019198 size=216

/* CarPlayHmiServiceAdaptorPlugin::qt_metacast(char const*) */

void __thiscall
CarPlayHmiServiceAdaptorPlugin::qt_metacast(CarPlayHmiServiceAdaptorPlugin *this,char *param_1)

{
  int iVar1;
  int iVar2;
  CarPlayHmiServiceAdaptorPlugin *pCVar3;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (CarPlayHmiServiceAdaptorPlugin *)0x0;
  }
  else {
    iVar2 = strcmp(param_1,"CarPlayHmiServiceAdaptorPlugin");
    if (iVar2 != 0) {
      iVar2 = strcmp(param_1,"IServiceAdaptorPlugin");
      if ((iVar2 != 0) &&
         (pCVar3 = (CarPlayHmiServiceAdaptorPlugin *)
                   strcmp(param_1,"com.ovip.afw.IServiceAdaptorPlugin"),
         pCVar3 != (CarPlayHmiServiceAdaptorPlugin *)0x0)) {
        if (iVar1 == __stack_chk_guard) {
          QObject::qt_metacast((char *)this);
          return;
        }
        goto LAB_00019260;
      }
      this = this + 8;
    }
  }
  pCVar3 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00019260:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pCVar3);
}



//==== qt_metacall @ 00019278 size=64

/* WARNING: Removing unreachable block (ram,0x000192b4) */
/* CarPlayHmiServiceAdaptorPlugin::qt_metacall(QMetaObject::Call, int, void**) */

void CarPlayHmiServiceAdaptorPlugin::qt_metacall(void)

{
  QObject::qt_metacall();
  return;
}



//==== ~CarPlayHmiServiceAdaptorPlugin @ 000192c0 size=104

/* CarPlayHmiServiceAdaptorPlugin::~CarPlayHmiServiceAdaptorPlugin() */

void __thiscall
CarPlayHmiServiceAdaptorPlugin::~CarPlayHmiServiceAdaptorPlugin
          (CarPlayHmiServiceAdaptorPlugin *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_000240b8;
  *(undefined ***)(this + 8) = &PTR__IServiceAdaptorPlugin_00024020;
  QObject::~QObject((QObject *)this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~CarPlayHmiServiceAdaptorPlugin @ 00019338 size=8

/* non-virtual thunk to CarPlayHmiServiceAdaptorPlugin::~CarPlayHmiServiceAdaptorPlugin() */

void __thiscall
CarPlayHmiServiceAdaptorPlugin::~CarPlayHmiServiceAdaptorPlugin
          (CarPlayHmiServiceAdaptorPlugin *this)

{
  ~CarPlayHmiServiceAdaptorPlugin(this + -8);
  return;
}



//==== ~CarPlayHmiServiceAdaptorPlugin @ 00019340 size=112

/* CarPlayHmiServiceAdaptorPlugin::~CarPlayHmiServiceAdaptorPlugin() */

void __thiscall
CarPlayHmiServiceAdaptorPlugin::~CarPlayHmiServiceAdaptorPlugin
          (CarPlayHmiServiceAdaptorPlugin *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_000240b8;
  *(undefined ***)(this + 8) = &PTR__IServiceAdaptorPlugin_00024020;
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~CarPlayHmiServiceAdaptorPlugin @ 000193c0 size=8

/* non-virtual thunk to CarPlayHmiServiceAdaptorPlugin::~CarPlayHmiServiceAdaptorPlugin() */

void __thiscall
CarPlayHmiServiceAdaptorPlugin::~CarPlayHmiServiceAdaptorPlugin
          (CarPlayHmiServiceAdaptorPlugin *this)

{
  ~CarPlayHmiServiceAdaptorPlugin(this + -8);
  return;
}



//==== ~QPointer @ 000193c8 size=124

/* QPointer<QObject>::~QPointer() */

void __thiscall QPointer<QObject>::~QPointer(QPointer<QObject> *this)

{
  bool bVar1;
  int iVar2;
  int *piVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  piVar3 = *(int **)this;
  if (piVar3 != (int *)0x0) {
    do {
      iVar4 = *piVar3;
      bVar1 = (bool)hasExclusiveAccess(piVar3);
    } while (!bVar1);
    *piVar3 = iVar4 + -1;
    if ((iVar4 + -1 == 0) && (*(void **)this != (void *)0x0)) {
      operator_delete(*(void **)this);
    }
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 0001944c size=112

/* WARNING: Removing unreachable block (ram,0x000194b8) */
/* ICarPlayDBusServer::metaObject() const */

void __thiscall ICarPlayDBusServer::metaObject(ICarPlayDBusServer *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== sgnConnectionStateChanged @ 000194c8 size=104

/* ICarPlayDBusServer::sgnConnectionStateChanged(int) */

void __thiscall ICarPlayDBusServer::sgnConnectionStateChanged(ICarPlayDBusServer *this,int param_1)

{
  int local_24 [2];
  void *local_1c;
  int *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_24;
  local_14 = __stack_chk_guard;
  local_24[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sgnPrivacyChanged @ 0001953c size=104

/* ICarPlayDBusServer::sgnPrivacyChanged(bool) */

void __thiscall ICarPlayDBusServer::sgnPrivacyChanged(ICarPlayDBusServer *this,bool param_1)

{
  undefined1 local_21 [5];
  void *local_1c;
  undefined1 *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_21;
  local_14 = __stack_chk_guard;
  local_21[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,1,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sgnIsDevicePluggedIn @ 000195b0 size=104

/* ICarPlayDBusServer::sgnIsDevicePluggedIn(bool) */

void __thiscall ICarPlayDBusServer::sgnIsDevicePluggedIn(ICarPlayDBusServer *this,bool param_1)

{
  undefined1 local_21 [5];
  void *local_1c;
  undefined1 *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_21;
  local_14 = __stack_chk_guard;
  local_21[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,2,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sgnRequestPhoneScreen @ 00019624 size=80

/* WARNING: Removing unreachable block (ram,0x00019670) */
/* ICarPlayDBusServer::sgnRequestPhoneScreen() */

void __thiscall ICarPlayDBusServer::sgnRequestPhoneScreen(ICarPlayDBusServer *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,3,(void **)0x0);
  return;
}



//==== sgnCPFocusRequested @ 00019680 size=80

/* WARNING: Removing unreachable block (ram,0x000196cc) */
/* ICarPlayDBusServer::sgnCPFocusRequested() */

void __thiscall ICarPlayDBusServer::sgnCPFocusRequested(ICarPlayDBusServer *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,4,(void **)0x0);
  return;
}



//==== qt_static_metacall @ 000196dc size=644

/* WARNING: Removing unreachable block (ram,0x00019670) */
/* WARNING: Removing unreachable block (ram,0x000196cc) */
/* ICarPlayDBusServer::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void ICarPlayDBusServer::qt_static_metacall
               (QObject *param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  undefined4 *puVar1;
  code *pcVar2;
  undefined4 uStack_24;
  void *pvStack_1c;
  undefined4 *puStack_18;
  int local_14;
  
  local_14 = __stack_chk_guard;
  if (param_2 == 0) {
    switch(param_3) {
    case 0:
      uStack_24 = *(undefined4 *)param_4[1];
      pvStack_1c = (void *)0x0;
      puStack_18 = &uStack_24;
      QMetaObject::activate(param_1,(QMetaObject *)&staticMetaObject,0,&pvStack_1c);
      if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
        __stack_chk_fail();
      }
      return;
    case 1:
      uStack_24 = CONCAT13(*(undefined1 *)param_4[1],(undefined3)uStack_24);
      pvStack_1c = (void *)0x0;
      puStack_18 = (undefined4 *)((int)&uStack_24 + 3);
      QMetaObject::activate(param_1,(QMetaObject *)&staticMetaObject,1,&pvStack_1c);
      if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
        __stack_chk_fail();
      }
      return;
    case 2:
      uStack_24 = CONCAT13(*(undefined1 *)param_4[1],(undefined3)uStack_24);
      pvStack_1c = (void *)0x0;
      puStack_18 = (undefined4 *)((int)&uStack_24 + 3);
      QMetaObject::activate(param_1,(QMetaObject *)&staticMetaObject,2,&pvStack_1c);
      if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
        __stack_chk_fail();
      }
      return;
    case 3:
      QMetaObject::activate(param_1,(QMetaObject *)&staticMetaObject,3,(void **)0x0);
      return;
    case 4:
      QMetaObject::activate(param_1,(QMetaObject *)&staticMetaObject,4,(void **)0x0);
      return;
    case 5:
      (**(code **)(*(int *)param_1 + 0x30))();
      break;
    case 6:
      (**(code **)(*(int *)param_1 + 0x34))();
      break;
    case 7:
      (**(code **)(*(int *)param_1 + 0x38))();
      break;
    case 8:
      (**(code **)(*(int *)param_1 + 0x3c))();
      break;
    case 9:
      (**(code **)(*(int *)param_1 + 0x40))();
    }
    goto switchD_00019708_default;
  }
  if (param_2 != 10) goto switchD_00019708_default;
  puVar1 = (undefined4 *)param_4[1];
  param_4 = (undefined4 *)*param_4;
  if (((code *)*puVar1 == sgnConnectionStateChanged) && (puVar1[1] == 0)) {
    *param_4 = 0;
  }
  pcVar2 = (code *)*puVar1;
  if (pcVar2 == sgnPrivacyChanged) {
    if (puVar1[1] == 0) {
      *param_4 = 1;
      pcVar2 = (code *)*puVar1;
      goto LAB_00019770;
    }
  }
  else {
LAB_00019770:
    if (pcVar2 == sgnIsDevicePluggedIn) {
      if (puVar1[1] != 0) goto switchD_00019708_default;
      *param_4 = 2;
      pcVar2 = (code *)*puVar1;
    }
    if (pcVar2 == sgnRequestPhoneScreen) {
      if (puVar1[1] != 0) goto switchD_00019708_default;
      *param_4 = 3;
      pcVar2 = (code *)*puVar1;
    }
  }
  if ((pcVar2 == sgnCPFocusRequested) && (puVar1[1] == 0)) {
    *param_4 = 4;
  }
switchD_00019708_default:
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00019940 size=148

/* ICarPlayDBusServer::qt_metacast(char const*) */

void __thiscall ICarPlayDBusServer::qt_metacast(ICarPlayDBusServer *this,char *param_1)

{
  int iVar1;
  ICarPlayDBusServer *pIVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (ICarPlayDBusServer *)0x0;
  }
  else {
    pIVar2 = (ICarPlayDBusServer *)strcmp(param_1,"ICarPlayDBusServer");
    if (pIVar2 != (ICarPlayDBusServer *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_000199d0;
    }
  }
  pIVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_000199d0:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pIVar2);
}



//==== qt_metacall @ 000199e0 size=160

/* ICarPlayDBusServer::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
ICarPlayDBusServer::qt_metacall
          (ICarPlayDBusServer *this,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  int iVar2;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    if (param_2 == 0) {
      if (iVar2 < 10) {
        qt_static_metacall(this,0,iVar2,param_4);
      }
    }
    else {
      if (param_2 != 0xc) goto LAB_00019a2c;
      if (iVar2 < 10) {
        *(undefined4 *)*param_4 = 0xffffffff;
      }
    }
    iVar2 = iVar2 + -10;
  }
LAB_00019a2c:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~ICarPlayDBusServer @ 00019a88 size=88

/* ICarPlayDBusServer::~ICarPlayDBusServer() */

void __thiscall ICarPlayDBusServer::~ICarPlayDBusServer(ICarPlayDBusServer *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_00024130;
  QObject::~QObject((QObject *)this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~ICarPlayDBusServer @ 00019aec size=96

/* ICarPlayDBusServer::~ICarPlayDBusServer() */

void __thiscall ICarPlayDBusServer::~ICarPlayDBusServer(ICarPlayDBusServer *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_00024130;
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00019b58 size=112

/* WARNING: Removing unreachable block (ram,0x00019bc4) */
/* IServiceManager::metaObject() const */

void __thiscall IServiceManager::metaObject(IServiceManager *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== serviceAdded @ 00019bd4 size=104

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



//==== serviceRemoved @ 00019c48 size=104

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



//==== qt_static_metacall @ 00019cbc size=276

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
      if (puVar2[1] != 0) goto LAB_00019d20;
      *param_4 = 0;
      pcVar3 = (code *)*puVar2;
    }
    if ((pcVar3 == serviceRemoved) && (puVar2[1] == 0)) {
      *param_4 = 1;
    }
  }
LAB_00019d20:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00019dc8 size=148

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
      goto LAB_00019e58;
    }
  }
  pIVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00019e58:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pIVar2);
}



//==== qt_metacall @ 00019e68 size=160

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
      if (param_2 != 0xc) goto LAB_00019eb4;
      if (iVar2 < 2) {
        *(undefined4 *)*param_4 = 0xffffffff;
      }
    }
    iVar2 = iVar2 + -2;
  }
LAB_00019eb4:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~IServiceManager @ 00019f10 size=88

/* IServiceManager::~IServiceManager() */

void __thiscall IServiceManager::~IServiceManager(IServiceManager *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_000241a8;
  QObject::~QObject((QObject *)this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~IServiceManager @ 00019f74 size=96

/* IServiceManager::~IServiceManager() */

void __thiscall IServiceManager::~IServiceManager(IServiceManager *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_000241a8;
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00019fe0 size=112

/* WARNING: Removing unreachable block (ram,0x0001a04c) */
/* IServiceWatch::metaObject() const */

void __thiscall IServiceWatch::metaObject(IServiceWatch *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== serviceStarted @ 0001a05c size=80

/* WARNING: Removing unreachable block (ram,0x0001a0a8) */
/* IServiceWatch::serviceStarted() */

void __thiscall IServiceWatch::serviceStarted(IServiceWatch *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,(void **)0x0);
  return;
}



//==== serviceStopped @ 0001a0b8 size=80

/* WARNING: Removing unreachable block (ram,0x0001a104) */
/* IServiceWatch::serviceStopped() */

void __thiscall IServiceWatch::serviceStopped(IServiceWatch *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,1,(void **)0x0);
  return;
}



//==== qt_static_metacall @ 0001a114 size=260

/* WARNING: Removing unreachable block (ram,0x0001a104) */
/* WARNING: Removing unreachable block (ram,0x0001a0a8) */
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
      if (puVar2[1] != 0) goto LAB_0001a170;
      *param_4 = 0;
      pcVar3 = (code *)*puVar2;
    }
    if ((pcVar3 == serviceStopped) && (puVar2[1] == 0)) {
      *param_4 = 1;
    }
  }
LAB_0001a170:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 0001a210 size=148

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
      goto LAB_0001a2a0;
    }
  }
  pIVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_0001a2a0:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pIVar2);
}



//==== qt_metacall @ 0001a2b0 size=160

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
      if (param_2 != 0xc) goto LAB_0001a2fc;
      if (iVar2 < 2) {
        *(undefined4 *)*param_4 = 0xffffffff;
      }
    }
    iVar2 = iVar2 + -2;
  }
LAB_0001a2fc:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~IServiceWatch @ 0001a358 size=88

/* IServiceWatch::~IServiceWatch() */

void __thiscall IServiceWatch::~IServiceWatch(IServiceWatch *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_00024218;
  QObject::~QObject((QObject *)this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~IServiceWatch @ 0001a3bc size=96

/* IServiceWatch::~IServiceWatch() */

void __thiscall IServiceWatch::~IServiceWatch(IServiceWatch *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_00024218;
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== _fini @ 0001a428 size=8

void _fini(void)

{
  return;
}



