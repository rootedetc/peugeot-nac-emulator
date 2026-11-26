// decompiled from: UIFwkMasterProcess arch=ARM/little/32/v8
//==== _init @ 0000e89c size=12

int _init(EVP_PKEY_CTX *ctx)

{
  int iVar1;
  
  iVar1 = FUN_0000f21c();
  return iVar1;
}



//==== FUN_0000efa0 @ 0000efa0 size=312

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0000efa0(undefined4 param_1,undefined4 param_2)

{
  char *pcVar1;
  undefined4 uVar2;
  QDebug aQStack_3c [4];
  undefined **local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  char *local_28;
  int local_24;
  
  local_24 = _DAT_34fbd0e8;
  pcVar1 = (char *)logger::Logger::getInstance();
  logger::Logger::registerApplication(pcVar1,"UIMP");
  qInstallMessageHandler(FUN_0000f314);
  local_28 = "default";
  local_38 = (undefined **)0x2;
  local_34 = 0;
  local_30 = 0;
  local_2c = 0;
  QMessageLogger::debug();
  QDebug::operator<<(aQStack_3c,"UIFwkMasterProcess::main Starting");
  QDebug::~QDebug(aQStack_3c);
  local_28 = "default";
  local_38 = (undefined **)0x2;
  local_34 = 0;
  local_30 = 0;
  local_2c = 0;
  QMessageLogger::debug();
  QDebug::operator<<(aQStack_3c,"OVIP_W2_NAC_EU");
  QDebug::~QDebug(aQStack_3c);
  FUN_0000fcb4((QObject *)&local_38);
  uVar2 = FUN_00010270((QObject *)&local_38,param_1,param_2);
  local_38 = &PTR_DAT_00032350;
  QObject::~QObject((QObject *)&local_38);
  if (local_24 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar2);
  }
  return;
}



//==== _INIT_1 @ 0000f12c size=152

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void _INIT_1(void)

{
  int iVar1;
  
  iVar1 = _DAT_34fbd0e8;
  QString::QString((QString *)&DAT_00032f04,"/shutdownclient");
  __aeabi_atexit(&DAT_00032f04,QString::~QString,&DAT_00032df4);
  QString::QString((QString *)&DAT_00032f00,"org.ovip.uifwk.hmilc");
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  __aeabi_atexit(&DAT_00032f00,QString::~QString,&DAT_00032df4);
  return;
}



//==== entry @ 0000f1e0 size=48

void processEntry entry(undefined4 param_1,undefined4 param_2,undefined1 param_3)

{
  __libc_start_main(FUN_0000efa0,param_2,&param_3,FUN_000233a4,&DAT_00023408,param_1);
                    /* WARNING: Subroutine does not return */
  abort();
}



//==== FUN_0000f21c @ 0000f21c size=40

/* WARNING: Removing unreachable block (ram,0x0000f230) */

void FUN_0000f21c(void)

{
  __gmon_start__();
  return;
}



//==== FUN_0000f240 @ 0000f240 size=52

/* WARNING: Removing unreachable block (ram,0x0000f26c) */
/* WARNING: Removing unreachable block (ram,0x0000f25c) */

void FUN_0000f240(void)

{
  return;
}



//==== _FINI_0 @ 0000f2b8 size=40

void _FINI_0(void)

{
  if (DAT_00032ef4 == '\0') {
    FUN_0000f240();
    DAT_00032ef4 = 1;
    return;
  }
  return;
}



//==== _INIT_0 @ 0000f2e0 size=116

/* WARNING: Removing unreachable block (ram,0x0000f2a0) */
/* WARNING: Removing unreachable block (ram,0x0000f2ac) */
/* WARNING: Removing unreachable block (ram,0x0000f308) */
/* WARNING: Removing unreachable block (ram,0x0000f2b0) */

void _INIT_0(void)

{
  return;
}



//==== FUN_0000f314 @ 0000f314 size=368

/* WARNING: Removing unreachable block (ram,0x0000f4a0) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0000f314(uint param_1)

{
  bool bVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  int iVar4;
  int *piVar5;
  allocator aaStack_fc [4];
  int local_f8;
  QArrayData *local_f4;
  LogBuffer aLStack_f0 [204];
  int local_24;
  
  if (param_1 < 4) {
    uVar3 = *(undefined4 *)(&DAT_00023418 + param_1 * 4);
  }
  else {
    uVar3 = 6;
  }
  local_24 = _DAT_34fbd0e8;
  uVar2 = logger::Logger::getInstance();
  logger::Logger::log(aLStack_f0,uVar2,&DAT_00023428,uVar3);
  QString::toUtf8_helper((QString *)&local_f4);
  std::string::string((string *)&local_f8,(char *)(local_f4 + *(int *)(local_f4 + 0xc)),
                      *(uint *)(local_f4 + 4),aaStack_fc);
  if (*(int *)local_f4 != 0) {
    if (*(int *)local_f4 == -1) goto LAB_0000f3b8;
    do {
      iVar4 = *(int *)local_f4;
      bVar1 = (bool)hasExclusiveAccess(local_f4);
    } while (!bVar1);
    *(int *)local_f4 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0000f3b8;
  }
  QArrayData::deallocate(local_f4,1,4);
LAB_0000f3b8:
  logger::LogBuffer::operator<<(aLStack_f0,(string *)&local_f8);
  if ((allocator *)(local_f8 + -0xc) != (allocator *)(undefined *)0x354a46bc) {
    piVar5 = (int *)(local_f8 + -4);
    DataMemoryBarrier(0xf);
    do {
      iVar4 = *piVar5;
      bVar1 = (bool)hasExclusiveAccess(piVar5);
    } while (!bVar1);
    *piVar5 = iVar4 + -1;
    DataMemoryBarrier(0xf);
    if (iVar4 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_f8 + -0xc));
    }
  }
  logger::LogBuffer::~LogBuffer(aLStack_f0);
  if (local_24 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== operator<< @ 0000f508 size=216

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QDebug::TEMPNAMEPLACEHOLDERVALUE(char const*) */

void __thiscall QDebug::operator<<(QDebug *this,char *param_1)

{
  bool bVar1;
  QTextStream *this_00;
  int iVar2;
  QArrayData *local_20;
  int local_1c;
  
  this_00 = *(QTextStream **)this;
  local_1c = _DAT_34fbd0e8;
  if (param_1 != (char *)0x0) {
    strlen(param_1);
  }
  QString::fromUtf8_helper((char *)&local_20,(int)param_1);
  QTextStream::operator<<(this_00,(QString *)&local_20);
  if (*(int *)local_20 != 0) {
    if (*(int *)local_20 == -1) goto LAB_0000f57c;
    do {
      iVar2 = *(int *)local_20;
      bVar1 = (bool)hasExclusiveAccess(local_20);
    } while (!bVar1);
    *(int *)local_20 = iVar2 + -1;
    if (iVar2 + -1 != 0) goto LAB_0000f57c;
  }
  QArrayData::deallocate(local_20,2,4);
LAB_0000f57c:
  if ((*(QTextStream **)this)[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(*(QTextStream **)this,' ');
  }
  if (local_1c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== FUN_0000f634 @ 0000f634 size=96

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0000f634(QGuiApplication *param_1,int *param_2,char **param_3)

{
  int iVar1;
  bool bVar2;
  
  iVar1 = _DAT_34fbd0e8;
  QGuiApplication::QGuiApplication(param_1,param_2,param_3,0x50500);
  bVar2 = iVar1 != _DAT_34fbd0e8;
  *(undefined ***)param_1 = &PTR_DAT_000322e8;
  if (bVar2) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== sltHMIMasterInitialized @ 0000f6a0 size=1368

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* CUIFwkMasterProcess::sltHMIMasterInitialized() */

void __thiscall CUIFwkMasterProcess::sltHMIMasterInitialized(CUIFwkMasterProcess *this)

{
  bool bVar1;
  QTextStream *pQVar2;
  ClientBroker *this_00;
  int iVar3;
  QDebug *this_01;
  QString aQStack_64 [4];
  QTextStream *local_60;
  QTextStream *local_5c;
  QTextStream *local_58;
  QTextStream *local_54;
  QArrayData *local_50;
  QArrayData *local_4c;
  QTextStream *local_48;
  QArrayData *local_44;
  undefined4 local_40;
  int local_3c;
  int local_38;
  int local_34;
  char *local_30;
  int local_2c;
  
  local_30 = "default";
  local_40 = 2;
  local_3c = 0;
  local_2c = _DAT_34fbd0e8;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  pQVar2 = local_48;
  QString::fromUtf8_helper((char *)&local_44,0x234a0);
  QTextStream::operator<<(pQVar2,(QString *)&local_44);
  if (*(int *)local_44 == 0) {
LAB_0000f73c:
    QArrayData::deallocate(local_44,2,4);
  }
  else if (*(int *)local_44 != -1) {
    do {
      iVar3 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0000f73c;
  }
  if (local_48[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_48,' ');
  }
  QDebug::~QDebug((QDebug *)&local_48);
  QDBusConnection::systemBus();
  if (*(int *)(this + 8) != 0) {
    this_00 = operator_new(0x20);
    ClientBroker::ClientBroker(this_00,*(HMIMaster **)(this + 8));
    *(ClientBroker **)(this + 0xc) = this_00;
    iVar3 = QDBusConnection::registerObject(aQStack_64,&DAT_3762ac2c,this_00,1);
    if (iVar3 == 0) {
      local_30 = "default";
      local_40 = 2;
      local_3c = iVar3;
      local_38 = iVar3;
      local_34 = iVar3;
      QMessageLogger::critical();
      pQVar2 = local_60;
      QString::fromUtf8_helper((char *)&local_50,0x234d0);
      QTextStream::operator<<(pQVar2,(QString *)&local_50);
      if (*(int *)local_50 == 0) {
LAB_0000f820:
        QArrayData::deallocate(local_50,2,4);
      }
      else if (*(int *)local_50 != -1) {
        do {
          iVar3 = *(int *)local_50;
          bVar1 = (bool)hasExclusiveAccess(local_50);
        } while (!bVar1);
        *(int *)local_50 = iVar3 + -1;
        if (iVar3 + -1 == 0) goto LAB_0000f820;
      }
      if (local_60[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_60,' ');
      }
      QDebug::putString((QChar *)&local_60,_DAT_3762ac2c + *(int *)(_DAT_3762ac2c + 0xc));
      if (local_60[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_60,' ');
      }
      QDebug::~QDebug((QDebug *)&local_60);
    }
    HMIMaster::setBroker(*(ClientBroker **)(this + 8));
  }
  local_3c = QDBusConnection::registerService(aQStack_64);
  if (local_3c == 0) {
    this_01 = (QDebug *)&local_58;
    local_30 = "default";
    local_40 = 2;
    local_38 = local_3c;
    local_34 = local_3c;
    QMessageLogger::critical();
    pQVar2 = local_58;
    QString::fromUtf8_helper((char *)&local_48,0x23554);
    QTextStream::operator<<(pQVar2,(QString *)&local_48);
    if (*(int *)local_48 == 0) {
LAB_0000f9e4:
      QArrayData::deallocate((QArrayData *)local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar3 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0000f9e4;
    }
    if (local_58[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_58,' ');
    }
    QDebug::putString((QChar *)this_01,_DAT_3762a9e4 + *(int *)(_DAT_3762a9e4 + 0xc));
    if (local_58[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_58,' ');
    }
  }
  else {
    this_01 = (QDebug *)&local_5c;
    local_30 = "default";
    local_40 = 2;
    local_3c = 0;
    local_38 = 0;
    local_34 = 0;
    QMessageLogger::debug();
    pQVar2 = local_5c;
    QString::fromUtf8_helper((char *)&local_4c,0x23510);
    QTextStream::operator<<(pQVar2,(QString *)&local_4c);
    if (*(int *)local_4c == 0) {
LAB_0000f904:
      QArrayData::deallocate(local_4c,2,4);
    }
    else if (*(int *)local_4c != -1) {
      do {
        iVar3 = *(int *)local_4c;
        bVar1 = (bool)hasExclusiveAccess(local_4c);
      } while (!bVar1);
      *(int *)local_4c = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0000f904;
    }
    if (local_5c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_5c,' ');
    }
    QDebug::putString((QChar *)this_01,_DAT_3762a9e4 + *(int *)(_DAT_3762a9e4 + 0xc));
    if (local_5c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_5c,' ');
    }
  }
  QDebug::~QDebug(this_01);
  local_30 = "default";
  local_40 = 2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  pQVar2 = local_54;
  QString::fromUtf8_helper((char *)&local_44,0x23598);
  QTextStream::operator<<(pQVar2,(QString *)&local_44);
  if (*(int *)local_44 != 0) {
    if (*(int *)local_44 == -1) goto LAB_0000faa4;
    do {
      iVar3 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_0000faa4;
  }
  QArrayData::deallocate(local_44,2,4);
LAB_0000faa4:
  if (local_54[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_54,' ');
  }
  QDebug::~QDebug((QDebug *)&local_54);
  sd_notify(0,"READY=1");
  QDBusConnection::~QDBusConnection((QDBusConnection *)aQStack_64);
  if (local_2c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_0000fcb4 @ 0000fcb4 size=108

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0000fcb4(QObject *param_1)

{
  int iVar1;
  bool bVar2;
  
  iVar1 = _DAT_34fbd0e8;
  QObject::QObject(param_1,(QObject *)0x0);
  bVar2 = iVar1 != _DAT_34fbd0e8;
  *(undefined4 *)(param_1 + 8) = 0;
  *(undefined4 *)(param_1 + 0xc) = 0;
  *(undefined ***)param_1 = &PTR_DAT_00032350;
  *(undefined4 *)(param_1 + 0x10) = 0;
  if (bVar2) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== FUN_0000fd2c @ 0000fd2c size=1016

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0000fd2c(int param_1)

{
  bool bVar1;
  QTextStream *pQVar2;
  int iVar3;
  QString aQStack_5c [4];
  QTextStream *local_58;
  QTextStream *local_54;
  QTextStream *local_50;
  QArrayData *local_4c;
  QTextStream *local_48;
  QArrayData *local_44;
  undefined4 local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_30 = "default";
  local_40 = 2;
  local_3c = 0;
  local_2c = _DAT_34fbd0e8;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  pQVar2 = local_48;
  QString::fromUtf8_helper((char *)&local_44,0x235cc);
  QTextStream::operator<<(pQVar2,(QString *)&local_44);
  if (*(int *)local_44 == 0) {
LAB_0000fdc8:
    QArrayData::deallocate(local_44,2,4);
  }
  else if (*(int *)local_44 != -1) {
    do {
      iVar3 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0000fdc8;
  }
  if (local_48[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_48,' ');
  }
  QDebug::~QDebug((QDebug *)&local_48);
  QDBusConnection::systemBus();
  QDBusConnection::unregisterService(aQStack_5c);
  QDBusConnection::unregisterObject(aQStack_5c,&DAT_3762ac2c,0);
  local_40 = 2;
  local_30 = "default";
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  pQVar2 = local_58;
  QString::fromUtf8_helper((char *)&local_4c,0x23604);
  QTextStream::operator<<(pQVar2,(QString *)&local_4c);
  if (*(int *)local_4c == 0) {
LAB_0000fe88:
    QArrayData::deallocate(local_4c,2,4);
  }
  else if (*(int *)local_4c != -1) {
    do {
      iVar3 = *(int *)local_4c;
      bVar1 = (bool)hasExclusiveAccess(local_4c);
    } while (!bVar1);
    *(int *)local_4c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0000fe88;
  }
  if (local_58[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_58,' ');
  }
  QDebug::~QDebug((QDebug *)&local_58);
  if (*(int **)(param_1 + 0x10) != (int *)0x0) {
    (**(code **)(**(int **)(param_1 + 0x10) + 0x10))();
  }
  local_30 = "default";
  local_40 = 2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  pQVar2 = local_54;
  QString::fromUtf8_helper((char *)&local_48,0x23628);
  QTextStream::operator<<(pQVar2,(QString *)&local_48);
  if (*(int *)local_48 == 0) {
LAB_0000ff2c:
    QArrayData::deallocate((QArrayData *)local_48,2,4);
  }
  else if (*(int *)local_48 != -1) {
    do {
      iVar3 = *(int *)local_48;
      bVar1 = (bool)hasExclusiveAccess(local_48);
    } while (!bVar1);
    *(int *)local_48 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0000ff2c;
  }
  if (local_54[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_54,' ');
  }
  QDebug::~QDebug((QDebug *)&local_54);
  HMIMaster::setBroker(*(ClientBroker **)(param_1 + 8));
  if (*(int **)(param_1 + 0xc) != (int *)0x0) {
    (**(code **)(**(int **)(param_1 + 0xc) + 0x10))();
  }
  *(undefined4 *)(param_1 + 0xc) = 0;
  local_30 = "default";
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  local_40 = 2;
  QMessageLogger::debug();
  pQVar2 = local_50;
  QString::fromUtf8_helper((char *)&local_44,0x23654);
  QTextStream::operator<<(pQVar2,(QString *)&local_44);
  if (*(int *)local_44 != 0) {
    if (*(int *)local_44 == -1) goto LAB_0000ffec;
    do {
      iVar3 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_0000ffec;
  }
  QArrayData::deallocate(local_44,2,4);
LAB_0000ffec:
  if (local_50[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_50,' ');
  }
  QDebug::~QDebug((QDebug *)&local_50);
  if (*(int **)(param_1 + 8) != (int *)0x0) {
    (**(code **)(**(int **)(param_1 + 8) + 0x10))();
  }
  QDBusConnection::~QDBusConnection((QDBusConnection *)aQStack_5c);
  if (local_2c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_000101f8 @ 000101f8 size=108

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_000101f8(undefined4 param_1,undefined4 *param_2)

{
  int iVar1;
  int iVar2;
  uint *puVar3;
  
  iVar1 = _DAT_34fbd0e8;
  iVar2 = 0;
  do {
    puVar3 = (uint *)((int)&DAT_00032010 + iVar2);
    iVar2 = iVar2 + 8;
    CPersistence::registerKey((char *)*param_2,*puVar3);
  } while (iVar2 != 0x2c0);
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_00010270 @ 00010270 size=2920

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_00010270(int param_1,undefined4 param_2,undefined4 param_3)

{
  bool bVar1;
  QTextStream *pQVar2;
  int *piVar3;
  CPersistence *this;
  HMIMaster *this_00;
  void *pvVar4;
  undefined4 *puVar5;
  int iVar6;
  int iVar7;
  undefined4 uVar8;
  undefined4 uVar9;
  int *piVar10;
  undefined4 local_13c;
  Connection aCStack_138 [4];
  Connection aCStack_134 [4];
  QTextStream *local_130;
  QTextStream *local_12c;
  Connection aCStack_128 [4];
  Connection aCStack_124 [4];
  Connection aCStack_120 [4];
  Connection aCStack_11c [4];
  Connection aCStack_118 [4];
  Connection aCStack_114 [4];
  Connection aCStack_110 [4];
  Connection aCStack_10c [4];
  QTextStream *local_108;
  QTextStream *local_104;
  QTextStream *local_100;
  QArrayData *local_fc;
  QArrayData *local_f8;
  QArrayData *local_f4;
  QArrayData *local_f0;
  QArrayData *local_ec;
  undefined **local_e8 [2];
  CPersistence *local_e0;
  int *local_dc;
  undefined *local_d8;
  undefined4 local_d4;
  code *local_d0;
  undefined4 local_cc;
  code *local_c8;
  undefined4 local_c4;
  undefined *local_c0;
  undefined4 local_bc;
  code *local_b8;
  undefined4 local_b4;
  undefined *local_b0;
  undefined4 local_ac;
  code *local_a8;
  undefined4 local_a4;
  undefined *local_a0;
  undefined4 local_9c;
  undefined *local_98;
  undefined4 local_94;
  code *local_90;
  undefined4 local_8c;
  code *local_88;
  undefined4 local_84;
  undefined *local_80;
  undefined4 local_7c;
  undefined *local_78;
  undefined4 local_74;
  code *local_70;
  undefined4 local_6c;
  code *local_68;
  undefined4 local_64;
  undefined *local_60;
  undefined4 local_5c;
  UnixSignalCatcher aUStack_58 [12];
  UnixSignalCatcher aUStack_4c [12];
  undefined4 local_40;
  int local_3c;
  int local_38;
  int local_34;
  char *local_30;
  int local_2c;
  
  local_2c = _DAT_34fbd0e8;
  local_13c = param_2;
  uifwk::registerUIFwkTypes();
  FUN_0000f634(local_e8,&local_13c,param_3);
  UnixSignalCatcher::UnixSignalCatcher(aUStack_58,0xf);
  UnixSignalCatcher::UnixSignalCatcher(aUStack_4c,10);
  QObject::connect(aCStack_138,aUStack_58,"2sgnUnixSignalTriggered(qint32)",local_e8,"1quit()",0);
  QMetaObject::Connection::~Connection(aCStack_138);
  QObject::connect(aCStack_134,aUStack_4c,"2sgnUnixSignalTriggered(qint32)",param_1,
                   "1sltDiagGetDebugInfo()",0);
  QMetaObject::Connection::~Connection(aCStack_134);
  uifwk::utils::installBacktracer();
  local_30 = "default";
  local_40 = 2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  pQVar2 = local_130;
  QString::fromUtf8_helper((char *)&local_fc,0x236bc);
  QTextStream::operator<<(pQVar2,(QString *)&local_fc);
  if (*(int *)local_fc == 0) {
LAB_000103c0:
    QArrayData::deallocate(local_fc,2,4);
  }
  else if (*(int *)local_fc != -1) {
    do {
      iVar6 = *(int *)local_fc;
      bVar1 = (bool)hasExclusiveAccess(local_fc);
    } while (!bVar1);
    *(int *)local_fc = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_000103c0;
  }
  if (local_130[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_130,' ');
  }
  QDebug::~QDebug((QDebug *)&local_130);
  this = operator_new(4);
  CPersistence::CPersistence(this,"ovip-sys-hmi-uifwkmasterprocess");
  local_e0 = this;
  if (this == (CPersistence *)0x0) {
    local_dc = (int *)0x0;
  }
  else {
    local_dc = operator_new(0x10);
    if (local_dc != (int *)0xfffffff4) {
      local_dc[3] = (int)this;
    }
    local_dc[1] = 1;
    *local_dc = 1;
    local_dc[2] = (int)QtSharedPointer::
                       ExternalRefCountWithCustomDeleter<CPersistence,QtSharedPointer::NormalDeleter>
                       ::deleter;
  }
  FUN_000101f8(param_1,(QSharedPointer *)&local_e0);
  CPersistence::setInstance((QSharedPointer *)&local_e0);
  local_30 = "default";
  local_40 = 2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  pQVar2 = local_12c;
  QString::fromUtf8_helper((char *)&local_f8,0x2370c);
  QTextStream::operator<<(pQVar2,(QString *)&local_f8);
  if (*(int *)local_f8 == 0) {
LAB_000104c0:
    QArrayData::deallocate(local_f8,2,4);
  }
  else if (*(int *)local_f8 != -1) {
    do {
      iVar6 = *(int *)local_f8;
      bVar1 = (bool)hasExclusiveAccess(local_f8);
    } while (!bVar1);
    *(int *)local_f8 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_000104c0;
  }
  if (local_12c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_12c,' ');
  }
  QDebug::~QDebug((QDebug *)&local_12c);
  this_00 = operator_new(0x4e4);
  HMIMaster::HMIMaster(this_00);
  *(HMIMaster **)(param_1 + 8) = this_00;
  pvVar4 = operator_new(0xc);
  FUN_0001359c();
  *(void **)(param_1 + 0x10) = pvVar4;
  local_d8 = (undefined *)0x37816a9c;
  local_d4 = 0;
  uVar8 = *(undefined4 *)(param_1 + 8);
  local_d0 = CUIFwkMasterProcess::sltHMIMasterInitialized;
  local_cc = 0;
  puVar5 = operator_new(0x10);
  *puVar5 = 1;
  puVar5[3] = local_cc;
  puVar5[1] = QtPrivate::QSlotObject<void(CUIFwkMasterProcess::*)(),QtPrivate::List<>,void>::impl;
  puVar5[2] = local_d0;
  QObject::connectImpl
            (aCStack_128,uVar8,&local_d8,param_1,&local_d0,puVar5,2,0,(undefined *)0x3784563c);
  QMetaObject::Connection::~Connection(aCStack_128);
  uVar9 = *(undefined4 *)(param_1 + 0x10);
  local_c8 = HMILc::sgnNSMSyncFinished;
  local_c4 = 0;
  uVar8 = *(undefined4 *)(param_1 + 8);
  local_c0 = (undefined *)0x377b6d48;
  local_bc = 0;
  puVar5 = operator_new(0x10);
  *puVar5 = 1;
  puVar5[2] = local_c0;
  puVar5[3] = local_bc;
  puVar5[1] = QtPrivate::QSlotObject<void(HMIMaster::*)(bool),QtPrivate::List<bool>,void>::impl;
  QObject::connectImpl
            (aCStack_124,uVar9,&local_c8,uVar8,&local_c0,puVar5,0,0,&HMILc::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_124);
  uVar9 = *(undefined4 *)(param_1 + 0x10);
  local_b8 = HMILc::sgnShutdownRequest;
  local_b4 = 0;
  local_b0 = (undefined *)0x377b6a80;
  local_ac = 0;
  uVar8 = *(undefined4 *)(param_1 + 8);
  puVar5 = operator_new(0x10);
  *puVar5 = 1;
  puVar5[2] = local_b0;
  puVar5[3] = local_ac;
  puVar5[1] = QtPrivate::
              QSlotObject<void(HMIMaster::*)(unsigned_int),QtPrivate::List<unsigned_int>,void>::impl
  ;
  QObject::connectImpl
            (aCStack_120,uVar9,&local_b8,uVar8,&local_b0,puVar5,0,0,&HMILc::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_120);
  uVar8 = *(undefined4 *)(param_1 + 8);
  local_a8 = HMILc::sgnBeginLUCRegistration;
  local_a4 = 0;
  local_a0 = (undefined *)0x377b9dbc;
  uVar9 = *(undefined4 *)(param_1 + 0x10);
  local_9c = 0;
  puVar5 = operator_new(0x10);
  *puVar5 = 1;
  puVar5[2] = local_a0;
  puVar5[3] = local_9c;
  puVar5[1] = QtPrivate::QSlotObject<void(HMIMaster::*)(),QtPrivate::List<>,void>::impl;
  QObject::connectImpl
            (aCStack_11c,uVar9,&local_a8,uVar8,&local_a0,puVar5,0,0,&HMILc::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_11c);
  local_98 = (undefined *)0x37816b54;
  local_94 = 0;
  local_90 = HMILc::sltConfirmShutdownRequest;
  uVar8 = *(undefined4 *)(param_1 + 0x10);
  local_8c = 0;
  uVar9 = *(undefined4 *)(param_1 + 8);
  puVar5 = operator_new(0x10);
  *puVar5 = 1;
  puVar5[2] = local_90;
  puVar5[3] = local_8c;
  puVar5[1] = QtPrivate::
              QSlotObject<void(HMILc::*)(unsigned_int),QtPrivate::List<unsigned_int>,void>::impl;
  QObject::connectImpl
            (aCStack_118,uVar9,&local_98,uVar8,&local_90,puVar5,0,0,(undefined *)0x3784563c);
  QMetaObject::Connection::~Connection(aCStack_118);
  local_88 = HMILc::sgnBlackPanelRequest;
  local_84 = 0;
  local_80 = (undefined *)0x377b50d8;
  uVar9 = *(undefined4 *)(param_1 + 0x10);
  local_7c = 0;
  uVar8 = *(undefined4 *)(param_1 + 8);
  puVar5 = operator_new(0x10);
  puVar5[2] = local_80;
  puVar5[3] = local_7c;
  puVar5[1] = QtPrivate::QSlotObject<void(HMIMaster::*)(bool),QtPrivate::List<bool>,void>::impl;
  *puVar5 = 1;
  QObject::connectImpl
            (aCStack_114,uVar9,&local_88,uVar8,&local_80,puVar5,0,0,&HMILc::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_114);
  uVar9 = *(undefined4 *)(param_1 + 8);
  local_78 = (undefined *)0x37816d34;
  local_74 = 0;
  local_70 = HMILc::sltBacklightInformRequest;
  local_6c = 0;
  uVar8 = *(undefined4 *)(param_1 + 0x10);
  puVar5 = operator_new(0x10);
  *puVar5 = 1;
  puVar5[2] = local_70;
  puVar5[3] = local_6c;
  puVar5[1] = QtPrivate::
              QSlotObject<void(HMILc::*)(NSMWrapper::BacklightState),QtPrivate::List<NSMWrapper::BacklightState>,void>
              ::impl;
  QObject::connectImpl
            (aCStack_110,uVar9,&local_78,uVar8,&local_70,puVar5,0,0,(undefined *)0x3784563c);
  QMetaObject::Connection::~Connection(aCStack_110);
  uVar9 = *(undefined4 *)(param_1 + 0x10);
  local_68 = HMILc::sgnMode3Active;
  local_64 = 0;
  local_60 = (undefined *)0x377b735c;
  uVar8 = *(undefined4 *)(param_1 + 8);
  local_5c = 0;
  puVar5 = operator_new(0x10);
  puVar5[2] = local_60;
  puVar5[3] = local_5c;
  puVar5[1] = QtPrivate::QSlotObject<void(HMIMaster::*)(),QtPrivate::List<>,void>::impl;
  *puVar5 = 1;
  QObject::connectImpl
            (aCStack_10c,uVar9,&local_68,uVar8,&local_60,puVar5,0,0,&HMILc::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_10c);
  uVar8 = *(undefined4 *)(param_1 + 0x10);
  QDBusConnection::systemBus();
  iVar6 = FUN_0001360c(uVar8,(QDBusConnection *)&local_40);
  QDBusConnection::~QDBusConnection((QDBusConnection *)&local_40);
  if (iVar6 == 0) {
    local_30 = "default";
    local_40 = 2;
    local_3c = iVar6;
    local_38 = iVar6;
    local_34 = iVar6;
    QMessageLogger::critical();
    pQVar2 = local_100;
    QString::fromUtf8_helper((char *)&local_ec,0x23790);
    QTextStream::operator<<(pQVar2,(QString *)&local_ec);
    if (*(int *)local_ec == 0) {
LAB_00010c90:
      QArrayData::deallocate(local_ec,2,4);
    }
    else if (*(int *)local_ec != -1) {
      do {
        iVar6 = *(int *)local_ec;
        bVar1 = (bool)hasExclusiveAccess(local_ec);
      } while (!bVar1);
      *(int *)local_ec = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_00010c90;
    }
    if (local_100[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_100,' ');
    }
    iVar6 = 0;
    QDebug::~QDebug((QDebug *)&local_100);
    goto LAB_00010b5c;
  }
  local_30 = "default";
  local_40 = 2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  pQVar2 = local_108;
  QString::fromUtf8_helper((char *)&local_f4,0x23738);
  QTextStream::operator<<(pQVar2,(QString *)&local_f4);
  if (*(int *)local_f4 == 0) {
LAB_00010a88:
    QArrayData::deallocate(local_f4,2,4);
  }
  else if (*(int *)local_f4 != -1) {
    do {
      iVar6 = *(int *)local_f4;
      bVar1 = (bool)hasExclusiveAccess(local_f4);
    } while (!bVar1);
    *(int *)local_f4 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_00010a88;
  }
  if (local_108[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_108,' ');
  }
  QDebug::~QDebug((QDebug *)&local_108);
  iVar6 = QGuiApplication::exec();
  local_40 = 2;
  local_30 = "default";
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  pQVar2 = local_104;
  QString::fromUtf8_helper((char *)&local_f0,0x23760);
  QTextStream::operator<<(pQVar2,(QString *)&local_f0);
  if (*(int *)local_f0 == 0) {
LAB_00010b20:
    QArrayData::deallocate(local_f0,2,4);
  }
  else if (*(int *)local_f0 != -1) {
    do {
      iVar7 = *(int *)local_f0;
      bVar1 = (bool)hasExclusiveAccess(local_f0);
    } while (!bVar1);
    *(int *)local_f0 = iVar7 + -1;
    if (iVar7 + -1 == 0) goto LAB_00010b20;
  }
  if (local_104[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_104,' ');
  }
  QTextStream::operator<<(local_104,iVar6);
  if (local_104[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_104,' ');
  }
  QDebug::~QDebug((QDebug *)&local_104);
LAB_00010b5c:
  FUN_0000fd2c(param_1);
  piVar3 = local_dc;
  if (local_dc != (int *)0x0) {
    piVar10 = local_dc + 1;
    do {
      iVar7 = *piVar10;
      bVar1 = (bool)hasExclusiveAccess(piVar10);
    } while (!bVar1);
    *piVar10 = iVar7 + -1;
    if (iVar7 + -1 == 0) {
      (*(code *)local_dc[2])(local_dc);
    }
    do {
      iVar7 = *piVar3;
      bVar1 = (bool)hasExclusiveAccess(piVar3);
    } while (!bVar1);
    *piVar3 = iVar7 + -1;
    if (iVar7 + -1 == 0) {
      operator_delete(piVar3);
    }
  }
  UnixSignalCatcher::~UnixSignalCatcher(aUStack_4c);
  UnixSignalCatcher::~UnixSignalCatcher(aUStack_58);
  local_e8[0] = &PTR_DAT_000322e8;
  QGuiApplication::~QGuiApplication((QGuiApplication *)local_e8);
  if (local_2c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar6);
  }
  return;
}



//==== deleter @ 00010f4c size=112

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QtSharedPointer::ExternalRefCountWithCustomDeleter<CPersistence,
   QtSharedPointer::NormalDeleter>::deleter(QtSharedPointer::ExternalRefCountData*) */

void QtSharedPointer::ExternalRefCountWithCustomDeleter<CPersistence,QtSharedPointer::NormalDeleter>
     ::deleter(ExternalRefCountData *param_1)

{
  int iVar1;
  CPersistence *this;
  
  iVar1 = _DAT_34fbd0e8;
  this = *(CPersistence **)(param_1 + 0xc);
  if (this == (CPersistence *)0x0) {
    return;
  }
  CPersistence::~CPersistence(this);
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  operator_delete(this);
  return;
}



//==== impl @ 00010fc4 size=236

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QtPrivate::QSlotObject<void (CUIFwkMasterProcess::*)(), QtPrivate::List<>, void>::impl(int,
   QtPrivate::QSlotObjectBase*, QObject*, void**, bool*) */

void QtPrivate::QSlotObject<void(CUIFwkMasterProcess::*)(),QtPrivate::List<>,void>::impl
               (int param_1,QSlotObjectBase *param_2,QObject *param_3,void **param_4,bool *param_5)

{
  int iVar1;
  int iVar2;
  QObject *pQVar3;
  bool bVar4;
  code *pcVar5;
  
  iVar2 = _DAT_34fbd0e8;
  if (param_1 == 1) {
    pQVar3 = *(QObject **)(param_2 + 0xc);
    pcVar5 = *(code **)(param_2 + 8);
    bVar4 = ((uint)pQVar3 & 1) == 0;
    if (bVar4) {
      pQVar3 = param_3 + ((int)pQVar3 >> 1);
    }
    iVar1 = (int)pQVar3 >> 1;
    if (!bVar4) {
      pQVar3 = param_3 + iVar1;
      pcVar5 = *(code **)(pcVar5 + *(int *)(param_3 + iVar1));
    }
    (*pcVar5)(pQVar3);
    goto LAB_00011000;
  }
  if (param_1 != 2) {
    if ((param_1 == 0) && (param_2 != (QSlotObjectBase *)0x0)) {
      operator_delete(param_2);
      return;
    }
    goto LAB_00011000;
  }
  if (*param_4 == *(void **)(param_2 + 8)) {
    if (param_4[1] == *(void **)(param_2 + 0xc)) {
      bVar4 = true;
    }
    else {
      if (*param_4 != (void *)0x0) goto LAB_00011050;
      bVar4 = false;
      if (((uint)*(void **)(param_2 + 0xc) & 1) == 0) {
        bVar4 = (bool)((byte)param_4[1] & 1 ^ 1);
      }
    }
  }
  else {
LAB_00011050:
    bVar4 = false;
  }
  *param_5 = bVar4;
LAB_00011000:
  if (iVar2 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== impl @ 000110b8 size=236

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QtPrivate::QSlotObject<void (HMIMaster::*)(), QtPrivate::List<>, void>::impl(int,
   QtPrivate::QSlotObjectBase*, QObject*, void**, bool*) */

void QtPrivate::QSlotObject<void(HMIMaster::*)(),QtPrivate::List<>,void>::impl
               (int param_1,QSlotObjectBase *param_2,QObject *param_3,void **param_4,bool *param_5)

{
  int iVar1;
  int iVar2;
  QObject *pQVar3;
  bool bVar4;
  code *pcVar5;
  
  iVar2 = _DAT_34fbd0e8;
  if (param_1 == 1) {
    pQVar3 = *(QObject **)(param_2 + 0xc);
    pcVar5 = *(code **)(param_2 + 8);
    bVar4 = ((uint)pQVar3 & 1) == 0;
    if (bVar4) {
      pQVar3 = param_3 + ((int)pQVar3 >> 1);
    }
    iVar1 = (int)pQVar3 >> 1;
    if (!bVar4) {
      pQVar3 = param_3 + iVar1;
      pcVar5 = *(code **)(pcVar5 + *(int *)(param_3 + iVar1));
    }
    (*pcVar5)(pQVar3);
    goto LAB_000110f4;
  }
  if (param_1 != 2) {
    if ((param_1 == 0) && (param_2 != (QSlotObjectBase *)0x0)) {
      operator_delete(param_2);
      return;
    }
    goto LAB_000110f4;
  }
  if (*param_4 == *(void **)(param_2 + 8)) {
    if (param_4[1] == *(void **)(param_2 + 0xc)) {
      bVar4 = true;
    }
    else {
      if (*param_4 != (void *)0x0) goto LAB_00011144;
      bVar4 = false;
      if (((uint)*(void **)(param_2 + 0xc) & 1) == 0) {
        bVar4 = (bool)((byte)param_4[1] & 1 ^ 1);
      }
    }
  }
  else {
LAB_00011144:
    bVar4 = false;
  }
  *param_5 = bVar4;
LAB_000110f4:
  if (iVar2 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== impl @ 000111ac size=244

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QtPrivate::QSlotObject<void (HMILc::*)(NSMWrapper::BacklightState),
   QtPrivate::List<NSMWrapper::BacklightState>, void>::impl(int, QtPrivate::QSlotObjectBase*,
   QObject*, void**, bool*) */

void QtPrivate::
     QSlotObject<void(HMILc::*)(NSMWrapper::BacklightState),QtPrivate::List<NSMWrapper::BacklightState>,void>
     ::impl(int param_1,QSlotObjectBase *param_2,QObject *param_3,void **param_4,bool *param_5)

{
  int iVar1;
  int iVar2;
  QObject *pQVar3;
  bool bVar4;
  code *pcVar5;
  
  iVar2 = _DAT_34fbd0e8;
  if (param_1 == 1) {
    pQVar3 = *(QObject **)(param_2 + 0xc);
    pcVar5 = *(code **)(param_2 + 8);
    bVar4 = ((uint)pQVar3 & 1) == 0;
    if (bVar4) {
      pQVar3 = param_3 + ((int)pQVar3 >> 1);
    }
    iVar1 = (int)pQVar3 >> 1;
    if (!bVar4) {
      pQVar3 = param_3 + iVar1;
      pcVar5 = *(code **)(pcVar5 + *(int *)(param_3 + iVar1));
    }
    (*pcVar5)(pQVar3,*(undefined4 *)param_4[1]);
    goto LAB_000111e8;
  }
  if (param_1 != 2) {
    if ((param_1 == 0) && (param_2 != (QSlotObjectBase *)0x0)) {
      operator_delete(param_2);
      return;
    }
    goto LAB_000111e8;
  }
  if (*param_4 == *(void **)(param_2 + 8)) {
    if (param_4[1] == *(void **)(param_2 + 0xc)) {
      bVar4 = true;
    }
    else {
      if (*param_4 != (void *)0x0) goto LAB_00011238;
      bVar4 = false;
      if (((uint)*(void **)(param_2 + 0xc) & 1) == 0) {
        bVar4 = (bool)((byte)param_4[1] & 1 ^ 1);
      }
    }
  }
  else {
LAB_00011238:
    bVar4 = false;
  }
  *param_5 = bVar4;
LAB_000111e8:
  if (iVar2 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== impl @ 000112a8 size=244

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QtPrivate::QSlotObject<void (HMIMaster::*)(unsigned int), QtPrivate::List<unsigned int>,
   void>::impl(int, QtPrivate::QSlotObjectBase*, QObject*, void**, bool*) */

void QtPrivate::QSlotObject<void(HMIMaster::*)(unsigned_int),QtPrivate::List<unsigned_int>,void>::
     impl(int param_1,QSlotObjectBase *param_2,QObject *param_3,void **param_4,bool *param_5)

{
  int iVar1;
  int iVar2;
  QObject *pQVar3;
  bool bVar4;
  code *pcVar5;
  
  iVar2 = _DAT_34fbd0e8;
  if (param_1 == 1) {
    pQVar3 = *(QObject **)(param_2 + 0xc);
    pcVar5 = *(code **)(param_2 + 8);
    bVar4 = ((uint)pQVar3 & 1) == 0;
    if (bVar4) {
      pQVar3 = param_3 + ((int)pQVar3 >> 1);
    }
    iVar1 = (int)pQVar3 >> 1;
    if (!bVar4) {
      pQVar3 = param_3 + iVar1;
      pcVar5 = *(code **)(pcVar5 + *(int *)(param_3 + iVar1));
    }
    (*pcVar5)(pQVar3,*(undefined4 *)param_4[1]);
    goto LAB_000112e4;
  }
  if (param_1 != 2) {
    if ((param_1 == 0) && (param_2 != (QSlotObjectBase *)0x0)) {
      operator_delete(param_2);
      return;
    }
    goto LAB_000112e4;
  }
  if (*param_4 == *(void **)(param_2 + 8)) {
    if (param_4[1] == *(void **)(param_2 + 0xc)) {
      bVar4 = true;
    }
    else {
      if (*param_4 != (void *)0x0) goto LAB_00011334;
      bVar4 = false;
      if (((uint)*(void **)(param_2 + 0xc) & 1) == 0) {
        bVar4 = (bool)((byte)param_4[1] & 1 ^ 1);
      }
    }
  }
  else {
LAB_00011334:
    bVar4 = false;
  }
  *param_5 = bVar4;
LAB_000112e4:
  if (iVar2 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== impl @ 000113a4 size=244

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QtPrivate::QSlotObject<void (HMILc::*)(unsigned int), QtPrivate::List<unsigned int>,
   void>::impl(int, QtPrivate::QSlotObjectBase*, QObject*, void**, bool*) */

void QtPrivate::QSlotObject<void(HMILc::*)(unsigned_int),QtPrivate::List<unsigned_int>,void>::impl
               (int param_1,QSlotObjectBase *param_2,QObject *param_3,void **param_4,bool *param_5)

{
  int iVar1;
  int iVar2;
  QObject *pQVar3;
  bool bVar4;
  code *pcVar5;
  
  iVar2 = _DAT_34fbd0e8;
  if (param_1 == 1) {
    pQVar3 = *(QObject **)(param_2 + 0xc);
    pcVar5 = *(code **)(param_2 + 8);
    bVar4 = ((uint)pQVar3 & 1) == 0;
    if (bVar4) {
      pQVar3 = param_3 + ((int)pQVar3 >> 1);
    }
    iVar1 = (int)pQVar3 >> 1;
    if (!bVar4) {
      pQVar3 = param_3 + iVar1;
      pcVar5 = *(code **)(pcVar5 + *(int *)(param_3 + iVar1));
    }
    (*pcVar5)(pQVar3,*(undefined4 *)param_4[1]);
    goto LAB_000113e0;
  }
  if (param_1 != 2) {
    if ((param_1 == 0) && (param_2 != (QSlotObjectBase *)0x0)) {
      operator_delete(param_2);
      return;
    }
    goto LAB_000113e0;
  }
  if (*param_4 == *(void **)(param_2 + 8)) {
    if (param_4[1] == *(void **)(param_2 + 0xc)) {
      bVar4 = true;
    }
    else {
      if (*param_4 != (void *)0x0) goto LAB_00011430;
      bVar4 = false;
      if (((uint)*(void **)(param_2 + 0xc) & 1) == 0) {
        bVar4 = (bool)((byte)param_4[1] & 1 ^ 1);
      }
    }
  }
  else {
LAB_00011430:
    bVar4 = false;
  }
  *param_5 = bVar4;
LAB_000113e0:
  if (iVar2 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== impl @ 000114a0 size=244

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QtPrivate::QSlotObject<void (HMIMaster::*)(bool), QtPrivate::List<bool>, void>::impl(int,
   QtPrivate::QSlotObjectBase*, QObject*, void**, bool*) */

void QtPrivate::QSlotObject<void(HMIMaster::*)(bool),QtPrivate::List<bool>,void>::impl
               (int param_1,QSlotObjectBase *param_2,QObject *param_3,void **param_4,bool *param_5)

{
  int iVar1;
  int iVar2;
  QObject *pQVar3;
  bool bVar4;
  code *pcVar5;
  
  iVar2 = _DAT_34fbd0e8;
  if (param_1 == 1) {
    pQVar3 = *(QObject **)(param_2 + 0xc);
    pcVar5 = *(code **)(param_2 + 8);
    bVar4 = ((uint)pQVar3 & 1) == 0;
    if (bVar4) {
      pQVar3 = param_3 + ((int)pQVar3 >> 1);
    }
    iVar1 = (int)pQVar3 >> 1;
    if (!bVar4) {
      pQVar3 = param_3 + iVar1;
      pcVar5 = *(code **)(pcVar5 + *(int *)(param_3 + iVar1));
    }
    (*pcVar5)(pQVar3,*(undefined1 *)param_4[1]);
    goto LAB_000114dc;
  }
  if (param_1 != 2) {
    if ((param_1 == 0) && (param_2 != (QSlotObjectBase *)0x0)) {
      operator_delete(param_2);
      return;
    }
    goto LAB_000114dc;
  }
  if (*param_4 == *(void **)(param_2 + 8)) {
    if (param_4[1] == *(void **)(param_2 + 0xc)) {
      bVar4 = true;
    }
    else {
      if (*param_4 != (void *)0x0) goto LAB_0001152c;
      bVar4 = false;
      if (((uint)*(void **)(param_2 + 0xc) & 1) == 0) {
        bVar4 = (bool)((byte)param_4[1] & 1 ^ 1);
      }
    }
  }
  else {
LAB_0001152c:
    bVar4 = false;
  }
  *param_5 = bVar4;
LAB_000114dc:
  if (iVar2 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== ~QString @ 0001159c size=140

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QString::~QString() */

void __thiscall QString::~QString(QString *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = _DAT_34fbd0e8;
  pQVar3 = *(QArrayData **)this;
  if (*(int *)pQVar3 != 0) {
    if (*(int *)pQVar3 == -1) goto LAB_000115dc;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_000115dc;
    pQVar3 = *(QArrayData **)this;
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_000115dc:
  if (iVar2 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== deref @ 00011630 size=176

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QSharedPointer<CPersistence>::deref(QtSharedPointer::ExternalRefCountData*) */

void QSharedPointer<CPersistence>::deref(ExternalRefCountData *param_1)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  ExternalRefCountData *pEVar4;
  
  iVar2 = _DAT_34fbd0e8;
  if (param_1 != (ExternalRefCountData *)0x0) {
    pEVar4 = param_1 + 4;
    do {
      iVar3 = *(int *)pEVar4;
      bVar1 = (bool)hasExclusiveAccess(pEVar4);
    } while (!bVar1);
    *(int *)pEVar4 = iVar3 + -1;
    if (iVar3 + -1 == 0) {
      (**(code **)(param_1 + 8))(param_1);
    }
    do {
      iVar3 = *(int *)param_1;
      bVar1 = (bool)hasExclusiveAccess(param_1);
    } while (!bVar1);
    *(int *)param_1 = iVar3 + -1;
    if (iVar3 + -1 == 0) {
      if (iVar2 == _DAT_34fbd0e8) {
        operator_delete(param_1);
        return;
      }
      goto LAB_000116dc;
    }
  }
  if (iVar2 == _DAT_34fbd0e8) {
    return;
  }
LAB_000116dc:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail();
}



//==== FUN_000119dc @ 000119dc size=104

/* WARNING: Removing unreachable block (ram,0x00011a40) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_000119dc(CUIFwkMasterProcess *param_1,int param_2,int param_3)

{
  if ((param_2 == 0) && (param_3 == 0)) {
    CUIFwkMasterProcess::sltHMIMasterInitialized(param_1);
    return;
  }
  return;
}



//==== metaObject @ 00011c64 size=112

/* WARNING: Removing unreachable block (ram,0x00011cd0) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IServiceManager::metaObject() const */

void __thiscall IServiceManager::metaObject(IServiceManager *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== serviceAdded @ 00011ce0 size=104

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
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
  local_14 = _DAT_34fbd0e8;
  local_24 = param_3;
  local_1c = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,&local_20);
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== serviceRemoved @ 00011d54 size=104

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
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
  local_14 = _DAT_34fbd0e8;
  local_24 = param_3;
  local_1c = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,1,&local_20);
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_static_metacall @ 00011dc8 size=252

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IServiceManager::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void IServiceManager::qt_static_metacall
               (IServiceManager *param_1,int param_2,int param_3,undefined4 *param_4)

{
  int iVar1;
  undefined4 *puVar2;
  code *pcVar3;
  
  iVar1 = _DAT_34fbd0e8;
  if (param_2 == 0) {
    if (param_3 == 0) {
      serviceAdded(param_1,param_4[1],*(undefined4 *)param_4[2]);
      return;
    }
    if (param_3 == 1) {
      serviceRemoved(param_1,param_4[1],*(undefined4 *)param_4[2]);
      return;
    }
  }
  else if (param_2 == 10) {
    puVar2 = (undefined4 *)param_4[1];
    param_4 = (undefined4 *)*param_4;
    pcVar3 = (code *)*puVar2;
    if (pcVar3 == serviceAdded) {
      if (puVar2[1] != 0) goto LAB_00011e2c;
      *param_4 = 0;
      pcVar3 = (code *)*puVar2;
    }
    if ((pcVar3 == serviceRemoved) && (puVar2[1] == 0)) {
      *param_4 = 1;
    }
  }
LAB_00011e2c:
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00011ed4 size=148

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IServiceManager::qt_metacast(char const*) */

void __thiscall IServiceManager::qt_metacast(IServiceManager *this,char *param_1)

{
  int iVar1;
  IServiceManager *pIVar2;
  
  iVar1 = _DAT_34fbd0e8;
  if (param_1 == (char *)0x0) {
    this = (IServiceManager *)0x0;
  }
  else {
    pIVar2 = (IServiceManager *)strcmp(param_1,"IServiceManager");
    if (pIVar2 != (IServiceManager *)0x0) {
      if (iVar1 == _DAT_34fbd0e8) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00011f64;
    }
  }
  pIVar2 = this;
  if (iVar1 == _DAT_34fbd0e8) {
    return;
  }
LAB_00011f64:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pIVar2);
}



//==== qt_metacall @ 00011f74 size=160

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IServiceManager::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
IServiceManager::qt_metacall
          (IServiceManager *this,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  int iVar2;
  
  iVar1 = _DAT_34fbd0e8;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    if (param_2 == 0) {
      if (iVar2 < 2) {
        qt_static_metacall(this,0,iVar2,param_4);
      }
    }
    else {
      if (param_2 != 0xc) goto LAB_00011fc0;
      if (iVar2 < 2) {
        *(undefined4 *)*param_4 = 0xffffffff;
      }
    }
    iVar2 = iVar2 + -2;
  }
LAB_00011fc0:
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~IServiceManager @ 0001201c size=88

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IServiceManager::~IServiceManager() */

void __thiscall IServiceManager::~IServiceManager(IServiceManager *this)

{
  int iVar1;
  
  iVar1 = _DAT_34fbd0e8;
  *(undefined ***)this = &PTR_metaObject_000323b0;
  QObject::~QObject((QObject *)this);
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~IServiceManager @ 00012080 size=96

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IServiceManager::~IServiceManager() */

void __thiscall IServiceManager::~IServiceManager(IServiceManager *this)

{
  int iVar1;
  
  iVar1 = _DAT_34fbd0e8;
  *(undefined ***)this = &PTR_metaObject_000323b0;
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 000120ec size=112

/* WARNING: Removing unreachable block (ram,0x00012158) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IServiceWatch::metaObject() const */

void __thiscall IServiceWatch::metaObject(IServiceWatch *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== serviceStarted @ 00012168 size=80

/* WARNING: Removing unreachable block (ram,0x000121b4) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IServiceWatch::serviceStarted() */

void __thiscall IServiceWatch::serviceStarted(IServiceWatch *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,(void **)0x0);
  return;
}



//==== serviceStopped @ 000121c4 size=80

/* WARNING: Removing unreachable block (ram,0x00012210) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IServiceWatch::serviceStopped() */

void __thiscall IServiceWatch::serviceStopped(IServiceWatch *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,1,(void **)0x0);
  return;
}



//==== qt_static_metacall @ 00012220 size=236

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IServiceWatch::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void IServiceWatch::qt_static_metacall
               (IServiceWatch *param_1,int param_2,int param_3,undefined4 *param_4)

{
  int iVar1;
  undefined4 *puVar2;
  code *pcVar3;
  
  iVar1 = _DAT_34fbd0e8;
  if (param_2 == 0) {
    if (param_3 == 0) {
      serviceStarted(param_1);
      return;
    }
    if (param_3 == 1) {
      serviceStopped(param_1);
      return;
    }
  }
  else if (param_2 == 10) {
    puVar2 = (undefined4 *)param_4[1];
    param_4 = (undefined4 *)*param_4;
    pcVar3 = (code *)*puVar2;
    if (pcVar3 == serviceStarted) {
      if (puVar2[1] != 0) goto LAB_0001227c;
      *param_4 = 0;
      pcVar3 = (code *)*puVar2;
    }
    if ((pcVar3 == serviceStopped) && (puVar2[1] == 0)) {
      *param_4 = 1;
    }
  }
LAB_0001227c:
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 0001231c size=160

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IServiceWatch::qt_metacast(char const*) */

void __thiscall IServiceWatch::qt_metacast(IServiceWatch *this,char *param_1)

{
  int iVar1;
  IServiceWatch *pIVar2;
  
  iVar1 = _DAT_34fbd0e8;
  if (param_1 == (char *)0x0) {
    this = (IServiceWatch *)0x0;
  }
  else {
    pIVar2 = (IServiceWatch *)strcmp(param_1,"IServiceWatch");
    if (pIVar2 != (IServiceWatch *)0x0) {
      if (iVar1 == _DAT_34fbd0e8) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_000123ac;
    }
  }
  pIVar2 = this;
  if (iVar1 == _DAT_34fbd0e8) {
    return;
  }
LAB_000123ac:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pIVar2);
}



//==== qt_metacall @ 000123bc size=160

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IServiceWatch::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
IServiceWatch::qt_metacall(IServiceWatch *this,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  int iVar2;
  
  iVar1 = _DAT_34fbd0e8;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    if (param_2 == 0) {
      if (iVar2 < 2) {
        qt_static_metacall(this,0,iVar2,param_4);
      }
    }
    else {
      if (param_2 != 0xc) goto LAB_00012408;
      if (iVar2 < 2) {
        *(undefined4 *)*param_4 = 0xffffffff;
      }
    }
    iVar2 = iVar2 + -2;
  }
LAB_00012408:
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~IServiceWatch @ 00012464 size=88

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IServiceWatch::~IServiceWatch() */

void __thiscall IServiceWatch::~IServiceWatch(IServiceWatch *this)

{
  int iVar1;
  
  iVar1 = _DAT_34fbd0e8;
  *(undefined ***)this = &PTR_metaObject_00032420;
  QObject::~QObject((QObject *)this);
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~IServiceWatch @ 000124c8 size=96

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IServiceWatch::~IServiceWatch() */

void __thiscall IServiceWatch::~IServiceWatch(IServiceWatch *this)

{
  int iVar1;
  
  iVar1 = _DAT_34fbd0e8;
  *(undefined ***)this = &PTR_metaObject_00032420;
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00012534 size=124

/* WARNING: Removing unreachable block (ram,0x000125a0) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IResourcesResetClient::metaObject() const */

void __thiscall IResourcesResetClient::metaObject(IResourcesResetClient *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== resetRequested @ 000125b0 size=108

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IResourcesResetClient::resetRequested(NResourcesResetManager::EResetTypes, QString) */

void __thiscall
IResourcesResetClient::resetRequested
          (IResourcesResetClient *this,undefined4 param_2,undefined4 param_3)

{
  undefined4 local_24;
  void *local_20;
  undefined4 *local_1c;
  undefined4 local_18;
  int local_14;
  
  local_20 = (void *)0x0;
  local_1c = &local_24;
  local_14 = _DAT_34fbd0e8;
  local_24 = param_2;
  local_18 = param_3;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,&local_20);
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== errorDetected @ 00012628 size=104

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IResourcesResetClient::errorDetected(NResourcesResetManager::EResetManagerErrors) */

void __thiscall IResourcesResetClient::errorDetected(IResourcesResetClient *this,undefined4 param_2)

{
  undefined4 local_24 [2];
  void *local_1c;
  undefined4 *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_24;
  local_14 = _DAT_34fbd0e8;
  local_24[0] = param_2;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,1,&local_1c);
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_static_metacall @ 0001269c size=372

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IResourcesResetClient::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void IResourcesResetClient::qt_static_metacall
               (IResourcesResetClient *param_1,int param_2,int param_3,undefined4 *param_4)

{
  bool bVar1;
  undefined4 uVar2;
  int iVar3;
  undefined4 *puVar4;
  QArrayData *local_18;
  int local_14;
  
  local_14 = _DAT_34fbd0e8;
  if (param_2 == 0) {
    if (param_3 == 1) {
      errorDetected(param_1,*(undefined4 *)param_4[1]);
    }
    else if (param_3 == 2) {
      (**(code **)(*(int *)param_1 + 0x30))(param_1,*(undefined4 *)param_4[1]);
    }
    else if (param_3 == 0) {
      local_18 = *(QArrayData **)param_4[2];
      uVar2 = *(undefined4 *)param_4[1];
      if (1 < *(int *)local_18 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(local_18);
        } while (!bVar1);
        *(int *)local_18 = *(int *)local_18 + 1;
      }
      resetRequested(param_1,uVar2,&local_18);
      if (*(int *)local_18 != 0) {
        if (*(int *)local_18 == -1) goto LAB_000126e0;
        do {
          iVar3 = *(int *)local_18;
          bVar1 = (bool)hasExclusiveAccess(local_18);
        } while (!bVar1);
        *(int *)local_18 = iVar3 + -1;
        if (iVar3 + -1 != 0) goto LAB_000126e0;
      }
      QArrayData::deallocate(local_18,2,4);
    }
  }
  else if (param_2 == 10) {
    puVar4 = (undefined4 *)param_4[1];
    param_4 = (undefined4 *)*param_4;
    if (((code *)*puVar4 == resetRequested) && (puVar4[1] == 0)) {
      *param_4 = 0;
    }
    if (((code *)*puVar4 == errorDetected) && (puVar4[1] == 0)) {
      *param_4 = 1;
    }
  }
LAB_000126e0:
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 0001286c size=148

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IResourcesResetClient::qt_metacast(char const*) */

void __thiscall IResourcesResetClient::qt_metacast(IResourcesResetClient *this,char *param_1)

{
  int iVar1;
  IResourcesResetClient *pIVar2;
  
  iVar1 = _DAT_34fbd0e8;
  if (param_1 == (char *)0x0) {
    this = (IResourcesResetClient *)0x0;
  }
  else {
    pIVar2 = (IResourcesResetClient *)strcmp(param_1,"IResourcesResetClient");
    if (pIVar2 != (IResourcesResetClient *)0x0) {
      if (iVar1 == _DAT_34fbd0e8) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_000128fc;
    }
  }
  pIVar2 = this;
  if (iVar1 == _DAT_34fbd0e8) {
    return;
  }
LAB_000128fc:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pIVar2);
}



//==== qt_metacall @ 0001290c size=160

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IResourcesResetClient::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
IResourcesResetClient::qt_metacall
          (IResourcesResetClient *this,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  int iVar2;
  
  iVar1 = _DAT_34fbd0e8;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    if (param_2 == 0) {
      if (iVar2 < 3) {
        qt_static_metacall(this,0,iVar2,param_4);
      }
    }
    else {
      if (param_2 != 0xc) goto LAB_00012958;
      if (iVar2 < 3) {
        *(undefined4 *)*param_4 = 0xffffffff;
      }
    }
    iVar2 = iVar2 + -3;
  }
LAB_00012958:
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~IResourcesResetClient @ 000129b4 size=88

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IResourcesResetClient::~IResourcesResetClient() */

void __thiscall IResourcesResetClient::~IResourcesResetClient(IResourcesResetClient *this)

{
  int iVar1;
  
  iVar1 = _DAT_34fbd0e8;
  *(undefined ***)this = &PTR_metaObject_00032488;
  QObject::~QObject((QObject *)this);
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~IResourcesResetClient @ 00012a18 size=96

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IResourcesResetClient::~IResourcesResetClient() */

void __thiscall IResourcesResetClient::~IResourcesResetClient(IResourcesResetClient *this)

{
  int iVar1;
  
  iVar1 = _DAT_34fbd0e8;
  *(undefined ***)this = &PTR_metaObject_00032488;
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00012a84 size=112

/* WARNING: Removing unreachable block (ram,0x00012af0) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IResourcesResetController::metaObject() const */

void __thiscall IResourcesResetController::metaObject(IResourcesResetController *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== resetStatus @ 00012b00 size=112

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IResourcesResetController::resetStatus(NResourcesResetManager::EResetTypes,
   NResourcesResetManager::EResetStatus) */

void __thiscall
IResourcesResetController::resetStatus
          (IResourcesResetController *this,undefined4 param_2,undefined4 param_3)

{
  undefined4 local_28;
  undefined4 local_24;
  void *local_20;
  undefined4 *local_1c;
  undefined1 *local_18;
  int local_14;
  
  local_18 = (undefined1 *)&local_28;
  local_20 = (void *)0x0;
  local_1c = &local_24;
  local_14 = _DAT_34fbd0e8;
  local_28 = param_3;
  local_24 = param_2;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,&local_20);
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== errorDetected @ 00012b7c size=104

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IResourcesResetController::errorDetected(NResourcesResetManager::EResetManagerErrors) */

void __thiscall
IResourcesResetController::errorDetected(IResourcesResetController *this,undefined4 param_2)

{
  undefined4 local_24 [2];
  void *local_1c;
  undefined4 *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_24;
  local_14 = _DAT_34fbd0e8;
  local_24[0] = param_2;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,1,&local_1c);
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== applicationReset @ 00012bf0 size=116

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IResourcesResetController::applicationReset(NResourcesResetManager::EResetTypes,
   NResourcesResetManager::EResetStatus, QString) */

void __thiscall
IResourcesResetController::applicationReset
          (IResourcesResetController *this,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  undefined4 local_30;
  undefined4 local_2c [2];
  void *local_24;
  undefined4 *local_20;
  undefined1 *local_1c;
  undefined4 local_18;
  int local_14;
  
  local_1c = (undefined1 *)&local_30;
  local_14 = _DAT_34fbd0e8;
  local_24 = (void *)0x0;
  local_20 = local_2c;
  local_30 = param_3;
  local_2c[0] = param_2;
  local_18 = param_4;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,2,&local_24);
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_static_metacall @ 00012c70 size=488

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IResourcesResetController::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void IResourcesResetController::qt_static_metacall
               (IResourcesResetController *param_1,int param_2,undefined4 param_3,
               undefined4 *param_4)

{
  bool bVar1;
  undefined4 uVar2;
  int iVar3;
  undefined4 *puVar4;
  undefined4 uVar5;
  code *pcVar6;
  QArrayData *local_18;
  int local_14;
  
  local_14 = _DAT_34fbd0e8;
  if (param_2 != 0) {
    if (param_2 == 10) {
      puVar4 = (undefined4 *)param_4[1];
      param_4 = (undefined4 *)*param_4;
      if (((code *)*puVar4 == resetStatus) && (puVar4[1] == 0)) {
        *param_4 = 0;
      }
      pcVar6 = (code *)*puVar4;
      if (pcVar6 == errorDetected) {
        if (puVar4[1] != 0) goto switchD_00012c9c_default;
        *param_4 = 1;
        pcVar6 = (code *)*puVar4;
      }
      if ((pcVar6 == applicationReset) && (puVar4[1] == 0)) {
        *param_4 = 2;
      }
    }
    goto switchD_00012c9c_default;
  }
  switch(param_3) {
  case 0:
    resetStatus(param_1,*(undefined4 *)param_4[1],*(undefined4 *)param_4[2]);
    break;
  case 1:
    errorDetected(param_1,*(undefined4 *)param_4[1]);
    break;
  case 2:
    local_18 = *(QArrayData **)param_4[3];
    uVar2 = *(undefined4 *)param_4[1];
    uVar5 = *(undefined4 *)param_4[2];
    if (1 < *(int *)local_18 + 1U) {
      do {
        bVar1 = (bool)hasExclusiveAccess(local_18);
      } while (!bVar1);
      *(int *)local_18 = *(int *)local_18 + 1;
    }
    applicationReset(param_1,uVar2,uVar5,&local_18);
    iVar3 = *(int *)local_18;
    goto joined_r0x00012d04;
  case 3:
    local_18 = *(QArrayData **)param_4[2];
    uVar2 = *(undefined4 *)param_4[1];
    pcVar6 = *(code **)(*(int *)param_1 + 0x30);
    if (1 < *(int *)local_18 + 1U) {
      do {
        bVar1 = (bool)hasExclusiveAccess(local_18);
      } while (!bVar1);
      *(int *)local_18 = *(int *)local_18 + 1;
    }
    (*pcVar6)(param_1,uVar2,&local_18);
    iVar3 = *(int *)local_18;
joined_r0x00012d04:
    if (iVar3 != 0) {
      if (iVar3 == -1) break;
      do {
        iVar3 = *(int *)local_18;
        bVar1 = (bool)hasExclusiveAccess(local_18);
      } while (!bVar1);
      *(int *)local_18 = iVar3 + -1;
      if (iVar3 + -1 != 0) break;
    }
    QArrayData::deallocate(local_18,2,4);
  }
switchD_00012c9c_default:
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00012e7c size=148

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IResourcesResetController::qt_metacast(char const*) */

void __thiscall
IResourcesResetController::qt_metacast(IResourcesResetController *this,char *param_1)

{
  int iVar1;
  IResourcesResetController *pIVar2;
  
  iVar1 = _DAT_34fbd0e8;
  if (param_1 == (char *)0x0) {
    this = (IResourcesResetController *)0x0;
  }
  else {
    pIVar2 = (IResourcesResetController *)strcmp(param_1,"IResourcesResetController");
    if (pIVar2 != (IResourcesResetController *)0x0) {
      if (iVar1 == _DAT_34fbd0e8) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00012f0c;
    }
  }
  pIVar2 = this;
  if (iVar1 == _DAT_34fbd0e8) {
    return;
  }
LAB_00012f0c:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pIVar2);
}



//==== qt_metacall @ 00012f1c size=160

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IResourcesResetController::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
IResourcesResetController::qt_metacall
          (IResourcesResetController *this,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  int iVar2;
  
  iVar1 = _DAT_34fbd0e8;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    if (param_2 == 0) {
      if (iVar2 < 4) {
        qt_static_metacall(this,0,iVar2,param_4);
      }
    }
    else {
      if (param_2 != 0xc) goto LAB_00012f68;
      if (iVar2 < 4) {
        *(undefined4 *)*param_4 = 0xffffffff;
      }
    }
    iVar2 = iVar2 + -4;
  }
LAB_00012f68:
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~IResourcesResetController @ 00012fc4 size=88

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IResourcesResetController::~IResourcesResetController() */

void __thiscall
IResourcesResetController::~IResourcesResetController(IResourcesResetController *this)

{
  int iVar1;
  
  iVar1 = _DAT_34fbd0e8;
  *(undefined ***)this = &PTR_metaObject_000324f0;
  QObject::~QObject((QObject *)this);
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~IResourcesResetController @ 00013028 size=96

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* IResourcesResetController::~IResourcesResetController() */

void __thiscall
IResourcesResetController::~IResourcesResetController(IResourcesResetController *this)

{
  int iVar1;
  
  iVar1 = _DAT_34fbd0e8;
  *(undefined ***)this = &PTR_metaObject_000324f0;
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== FUN_00013094 @ 00013094 size=116

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_00013094(QObject *param_1)

{
  int iVar1;
  
  iVar1 = _DAT_34fbd0e8;
  *(undefined ***)param_1 = &PTR_DAT_00032618;
  if (*(int **)(param_1 + 8) != (int *)0x0) {
    (**(code **)(**(int **)(param_1 + 8) + 0x10))();
  }
  QObject::~QObject(param_1);
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== sltShutdownRequest @ 0001316c size=64

/* WARNING: Removing unreachable block (ram,0x000131a8) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* HMILc::sltShutdownRequest(unsigned int) */

void __thiscall HMILc::sltShutdownRequest(HMILc *this,uint param_1)

{
  sgnShutdownRequest(this,param_1);
  return;
}



//==== sltMode3Active @ 000131b4 size=416

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* HMILc::sltMode3Active() */

void __thiscall HMILc::sltMode3Active(HMILc *this)

{
  bool bVar1;
  QTextStream *pQVar2;
  int iVar3;
  QTextStream *local_3c;
  QArrayData *local_38;
  QArrayData *local_34;
  undefined4 local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  char *local_20;
  int local_1c;
  
  local_1c = _DAT_34fbd0e8;
  local_20 = "default";
  local_30 = 2;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  QMessageLogger::debug();
  pQVar2 = local_3c;
  QString::fromUtf8_helper((char *)&local_38,0x24ed4);
  QTextStream::operator<<(pQVar2,(QString *)&local_38);
  if (*(int *)local_38 == 0) {
LAB_00013244:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00013244;
  }
  if (local_3c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_3c,' ');
  }
  pQVar2 = local_3c;
  QString::fromUtf8_helper((char *)&local_34,0x24f30);
  QTextStream::operator<<(pQVar2,(QString *)&local_34);
  if (*(int *)local_34 != 0) {
    if (*(int *)local_34 == -1) goto LAB_000132a0;
    do {
      iVar3 = *(int *)local_34;
      bVar1 = (bool)hasExclusiveAccess(local_34);
    } while (!bVar1);
    *(int *)local_34 = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_000132a0;
  }
  QArrayData::deallocate(local_34,2,4);
LAB_000132a0:
  if (local_3c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_3c,' ');
  }
  QDebug::~QDebug((QDebug *)&local_3c);
  sgnMode3Active(this);
  if (local_1c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sltBacklightRequest @ 0001338c size=472

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* HMILc::sltBacklightRequest(NSMWrapper::BacklightState) */

void __thiscall HMILc::sltBacklightRequest(HMILc *this,uint param_2)

{
  bool bVar1;
  QTextStream *pQVar2;
  char cVar3;
  int iVar4;
  QTextStream *local_44;
  QArrayData *local_40;
  QArrayData *local_3c;
  undefined4 local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  char *local_28;
  int local_24;
  
  local_24 = _DAT_34fbd0e8;
  local_28 = "default";
  local_38 = 2;
  local_34 = 0;
  local_30 = 0;
  local_2c = 0;
  QMessageLogger::debug();
  pQVar2 = local_44;
  QString::fromUtf8_helper((char *)&local_40,0x24ef4);
  QTextStream::operator<<(pQVar2,(QString *)&local_40);
  if (*(int *)local_40 == 0) {
LAB_00013424:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar4 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_00013424;
  }
  if (local_44[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_44,' ');
  }
  pQVar2 = local_44;
  QString::fromUtf8_helper((char *)&local_3c,0x24f44);
  QTextStream::operator<<(pQVar2,(QString *)&local_3c);
  if (*(int *)local_3c != 0) {
    if (*(int *)local_3c == -1) goto LAB_00013480;
    do {
      iVar4 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00013480;
  }
  QArrayData::deallocate(local_3c,2,4);
LAB_00013480:
  if (local_44[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_44,' ');
  }
  QTextStream::operator<<(local_44,param_2);
  if (local_44[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_44,' ');
  }
  QDebug::~QDebug((QDebug *)&local_44);
  cVar3 = '\x01' - (char)param_2;
  if (1 < param_2) {
    cVar3 = false;
  }
  sgnBlackPanelRequest(this,(bool)cVar3);
  if (local_24 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_0001359c @ 0001359c size=100

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0001359c(QObject *param_1)

{
  int iVar1;
  bool bVar2;
  
  iVar1 = _DAT_34fbd0e8;
  QObject::QObject(param_1,(QObject *)0x0);
  bVar2 = iVar1 != _DAT_34fbd0e8;
  *(undefined4 *)(param_1 + 8) = 0;
  *(undefined ***)param_1 = &PTR_DAT_00032618;
  if (bVar2) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== FUN_0001360c @ 0001360c size=1264

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0001360c(int param_1,undefined4 param_2)

{
  bool bVar1;
  QTextStream *pQVar2;
  void *pvVar3;
  undefined4 *puVar4;
  int iVar5;
  undefined4 uVar6;
  char *pcVar7;
  int iVar8;
  QTextStream *local_98;
  QArrayData *local_94;
  code *local_90;
  undefined4 local_8c;
  code *local_88;
  undefined4 local_84;
  code *local_80;
  undefined4 local_7c;
  code *local_78;
  undefined4 local_74;
  code *local_70;
  undefined4 local_6c;
  code *local_68;
  undefined4 local_64;
  code *local_60;
  undefined4 local_5c;
  code *local_58;
  undefined4 local_54;
  QTextStream *local_50;
  undefined4 local_4c;
  QArrayData *local_48;
  undefined4 local_44;
  undefined4 local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_2c = _DAT_34fbd0e8;
  local_30 = "default";
  local_40 = 2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  pQVar2 = local_50;
  QString::fromUtf8_helper((char *)&local_48,0x24f78);
  QTextStream::operator<<(pQVar2,(QString *)&local_48);
  if (*(int *)local_48 == 0) {
LAB_000136ac:
    QArrayData::deallocate(local_48,2,4);
  }
  else if (*(int *)local_48 != -1) {
    do {
      iVar5 = *(int *)local_48;
      bVar1 = (bool)hasExclusiveAccess(local_48);
    } while (!bVar1);
    *(int *)local_48 = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_000136ac;
  }
  if (local_50[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_50,' ');
  }
  QDebug::~QDebug((QDebug *)&local_50);
  pvVar3 = operator_new(0x18);
  FUN_0001be8c(pvVar3,param_2);
  *(void **)(param_1 + 8) = pvVar3;
  local_90 = NSMWrapper::sgnBacklightRequest;
  local_8c = 0;
  local_88 = HMILc::sltBacklightRequest;
  local_84 = 0;
  puVar4 = operator_new(0x10);
  *puVar4 = 1;
  puVar4[3] = local_84;
  puVar4[2] = local_88;
  puVar4[1] = QtPrivate::
              QSlotObject<void(HMILc::*)(NSMWrapper::BacklightState),QtPrivate::List<NSMWrapper::BacklightState>,void>
              ::impl;
  QObject::connectImpl
            ((Connection *)&local_40,pvVar3,&local_90,param_1,&local_88,puVar4,0,0,
             &NSMWrapper::staticMetaObject);
  QMetaObject::Connection::~Connection((Connection *)&local_40);
  uVar6 = *(undefined4 *)(param_1 + 8);
  local_80 = NSMWrapper::sgnShutdownRequest;
  local_7c = 0;
  local_78 = HMILc::sltShutdownRequest;
  local_74 = 0;
  puVar4 = operator_new(0x10);
  *puVar4 = 1;
  puVar4[2] = local_78;
  puVar4[3] = local_74;
  puVar4[1] = QtPrivate::
              QSlotObject<void(HMILc::*)(unsigned_int),QtPrivate::List<unsigned_int>,void>::impl;
  QObject::connectImpl
            ((Connection *)&local_40,uVar6,&local_80,param_1,&local_78,puVar4,0,0,
             &NSMWrapper::staticMetaObject);
  QMetaObject::Connection::~Connection((Connection *)&local_40);
  uVar6 = *(undefined4 *)(param_1 + 8);
  local_70 = NSMWrapper::sgnNSMSyncFinished;
  local_6c = 0;
  local_68 = HMILc::sgnNSMSyncFinished;
  local_64 = 0;
  puVar4 = operator_new(0x10);
  *puVar4 = 1;
  puVar4[2] = local_68;
  puVar4[3] = local_64;
  puVar4[1] = QtPrivate::QSlotObject<void(HMILc::*)(bool),QtPrivate::List<bool>,void>::impl;
  QObject::connectImpl
            ((Connection *)&local_40,uVar6,&local_70,param_1,&local_68,puVar4,0,0,
             &NSMWrapper::staticMetaObject);
  QMetaObject::Connection::~Connection((Connection *)&local_40);
  uVar6 = *(undefined4 *)(param_1 + 8);
  local_60 = NSMWrapper::sgnBeginLUCRegistration;
  local_5c = 0;
  local_58 = HMILc::sgnBeginLUCRegistration;
  local_54 = 0;
  puVar4 = operator_new(0x10);
  *puVar4 = 1;
  puVar4[2] = local_58;
  puVar4[3] = local_54;
  puVar4[1] = QtPrivate::QSlotObject<void(HMILc::*)(),QtPrivate::List<>,void>::impl;
  QObject::connectImpl
            ((Connection *)&local_40,uVar6,&local_60,param_1,&local_58,puVar4,0,0,
             &NSMWrapper::staticMetaObject);
  QMetaObject::Connection::~Connection((Connection *)&local_40);
  local_50 = (QTextStream *)NSMWrapper::sgnMode3Active;
  local_4c = 0;
  local_48 = (QArrayData *)HMILc::sltMode3Active;
  uVar6 = *(undefined4 *)(param_1 + 8);
  local_44 = 0;
  puVar4 = operator_new(0x10);
  puVar4[3] = local_44;
  puVar4[2] = local_48;
  *puVar4 = 1;
  puVar4[1] = QtPrivate::QSlotObject<void(HMILc::*)(),QtPrivate::List<>,void>::impl;
  QObject::connectImpl
            ((Connection *)&local_40,uVar6,(QDebug *)&local_50,param_1,&local_48,puVar4,0,0,
             &NSMWrapper::staticMetaObject);
  QMetaObject::Connection::~Connection((Connection *)&local_40);
  iVar5 = FUN_0001ed34(*(undefined4 *)(param_1 + 8));
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  local_30 = "default";
  local_40 = 2;
  QMessageLogger::debug();
  pQVar2 = local_98;
  QString::fromUtf8_helper((char *)&local_94,0x24fac);
  QTextStream::operator<<(pQVar2,(QString *)&local_94);
  if (*(int *)local_94 != 0) {
    if (*(int *)local_94 == -1) goto LAB_00013a18;
    do {
      iVar8 = *(int *)local_94;
      bVar1 = (bool)hasExclusiveAccess(local_94);
    } while (!bVar1);
    *(int *)local_94 = iVar8 + -1;
    if (iVar8 + -1 != 0) goto LAB_00013a18;
  }
  QArrayData::deallocate(local_94,2,4);
LAB_00013a18:
  if (local_98[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_98,' ');
  }
  pcVar7 = "true";
  if (iVar5 == 0) {
    pcVar7 = "false";
  }
  QTextStream::operator<<(local_98,pcVar7);
  if (local_98[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_98,' ');
  }
  QDebug::~QDebug((QDebug *)&local_98);
  if (local_2c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar5);
  }
  return;
}



//==== sltBacklightInformRequest @ 00013bd4 size=1248

/* WARNING: Removing unreachable block (ram,0x00013c14) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* HMILc::sltBacklightInformRequest(NSMWrapper::BacklightState) */

void __thiscall HMILc::sltBacklightInformRequest(HMILc *this,uint param_2)

{
  QTextStream QVar1;
  bool bVar2;
  QTextStream *pQVar3;
  int iVar4;
  QList *pQVar5;
  int iVar6;
  QArrayData *local_94;
  QArrayData *local_90;
  int local_8c;
  undefined4 local_88;
  undefined4 local_84;
  undefined *local_80;
  QString aQStack_7c [4];
  QVariant aQStack_78 [16];
  QTextStream *local_68 [4];
  QArrayData *local_58 [4];
  QArrayData *local_48;
  undefined4 local_44;
  undefined4 local_40;
  undefined4 local_3c;
  char *local_38;
  undefined4 local_30;
  int local_2c;
  
  iVar4 = *(int *)(this + 8);
  local_2c = _DAT_34fbd0e8;
  if (((*(uint *)(iVar4 + 8) != param_2) && (param_2 < 2)) && (*(int *)(iVar4 + 0xc) != 0)) {
    local_38 = "default";
    local_48 = (QArrayData *)0x2;
    local_44 = 0;
    local_40 = 0;
    local_3c = 0;
    QMessageLogger::debug();
    pQVar3 = local_68[0];
    QString::fromUtf8_helper((char *)local_58,0x26be0);
    QTextStream::operator<<(pQVar3,(QString *)local_58);
    if (*(int *)local_58[0] == 0) {
LAB_0001d538:
      QArrayData::deallocate(local_58[0],2,4);
    }
    else if (*(int *)local_58[0] != -1) {
      do {
        iVar6 = *(int *)local_58[0];
        bVar2 = (bool)hasExclusiveAccess(local_58[0]);
      } while (!bVar2);
      *(int *)local_58[0] = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0001d538;
    }
    if (local_68[0][0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_68[0],' ');
    }
    QTextStream::operator<<(local_68[0],param_2);
    if (local_68[0][0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_68[0],' ');
    }
    QDebug::~QDebug((QDebug *)local_68);
    *(uint *)(iVar4 + 8) = param_2;
    pQVar5 = *(QList **)(iVar4 + 0xc);
    local_94 = (QArrayData *)QString::fromAscii_helper("HmiSessionState",0xf);
    local_90 = (QArrayData *)QString::fromAscii_helper("HmiLc",5);
    if (param_2 == 0) {
      local_84 = 3;
    }
    else {
      local_84 = 2;
    }
    local_88 = 1;
    local_80 = (undefined *)0x35fccf80;
    QVariant::QVariant((QVariant *)&local_48,10,&local_94,0);
    QList<QVariant>::append((QList<QVariant> *)&local_80,(QVariant *)&local_48);
    QVariant::QVariant((QVariant *)local_58,10,&local_90,0);
    QList<QVariant>::append((QList<QVariant> *)&local_80,(QVariant *)local_58);
    QVariant::QVariant((QVariant *)local_68,2,&local_88,0);
    QList<QVariant>::append((QList<QVariant> *)&local_80,(QVariant *)local_68);
    QVariant::QVariant(aQStack_78,2,&local_84,0);
    QList<QVariant>::append((QList<QVariant> *)&local_80,aQStack_78);
    QVariant::~QVariant(aQStack_78);
    QVariant::~QVariant((QVariant *)local_68);
    QVariant::~QVariant((QVariant *)local_58);
    QVariant::~QVariant((QVariant *)&local_48);
    local_48 = (QArrayData *)QString::fromLatin1_helper("SetSessionState",0xf);
    QDBusAbstractInterface::asyncCallWithArgumentList(aQStack_7c,pQVar5);
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_8c);
    QDBusPendingReplyData::assign((QDBusPendingCall *)&local_8c);
    if (local_8c != 0) {
      local_30 = 2;
      QDBusPendingReplyData::setMetaTypes((int)&local_8c,(int *)0x1);
    }
    QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)aQStack_7c);
    if (*(int *)local_48 == 0) {
LAB_0001d708:
      QArrayData::deallocate(local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar4 = *(int *)local_48;
        bVar2 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar2);
      *(int *)local_48 = iVar4 + -1;
      if (iVar4 + -1 == 0) goto LAB_0001d708;
    }
    QList<QVariant>::~QList((QList<QVariant> *)&local_80);
    QDBusPendingReplyData::~QDBusPendingReplyData((QDBusPendingReplyData *)&local_8c);
    if (*(int *)local_90 == 0) {
LAB_0001d734:
      QArrayData::deallocate(local_90,2,4);
    }
    else if (*(int *)local_90 != -1) {
      do {
        iVar4 = *(int *)local_90;
        bVar2 = (bool)hasExclusiveAccess(local_90);
      } while (!bVar2);
      *(int *)local_90 = iVar4 + -1;
      if (iVar4 + -1 == 0) goto LAB_0001d734;
    }
    if (*(int *)local_94 != 0) {
      if (*(int *)local_94 == -1) goto LAB_0001d478;
      do {
        iVar4 = *(int *)local_94;
        bVar2 = (bool)hasExclusiveAccess(local_94);
      } while (!bVar2);
      *(int *)local_94 = iVar4 + -1;
      if (iVar4 + -1 != 0) goto LAB_0001d478;
    }
    QArrayData::deallocate(local_94,2,4);
    goto LAB_0001d478;
  }
  local_38 = "default";
  local_48 = (QArrayData *)0x2;
  local_44 = 0;
  local_40 = 0;
  local_3c = 0;
  QMessageLogger::warning();
  pQVar3 = local_68[0];
  QString::fromUtf8_helper((char *)local_58,0x26c34);
  QTextStream::operator<<(pQVar3,(QString *)local_58);
  if (*(int *)local_58[0] == 0) {
LAB_0001d494:
    QArrayData::deallocate(local_58[0],2,4);
    QVar1 = local_68[0][0x14];
  }
  else {
    if (*(int *)local_58[0] != -1) {
      do {
        iVar4 = *(int *)local_58[0];
        bVar2 = (bool)hasExclusiveAccess(local_58[0]);
      } while (!bVar2);
      *(int *)local_58[0] = iVar4 + -1;
      if (iVar4 + -1 == 0) goto LAB_0001d494;
    }
    QVar1 = local_68[0][0x14];
  }
  if (QVar1 != (QTextStream)0x0) {
    QTextStream::operator<<(local_68[0],' ');
  }
  QDebug::~QDebug((QDebug *)local_68);
LAB_0001d478:
  if (local_2c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sltConfirmShutdownRequest @ 00013c20 size=916

/* WARNING: Removing unreachable block (ram,0x00013c60) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* HMILc::sltConfirmShutdownRequest(unsigned int) */

void __thiscall HMILc::sltConfirmShutdownRequest(HMILc *this,uint param_1)

{
  QTextStream QVar1;
  bool bVar2;
  QTextStream *pQVar3;
  int iVar4;
  QList *pQVar5;
  int iVar6;
  int local_6c;
  uint local_68 [2];
  undefined *local_60;
  QTextStream *local_5c;
  QArrayData *local_58 [4];
  QArrayData *local_48;
  int local_44;
  int local_40;
  int local_3c;
  char *local_38;
  undefined4 local_30;
  int local_2c;
  
  iVar4 = *(int *)(this + 8);
  local_44 = *(int *)(iVar4 + 0xc);
  local_2c = _DAT_34fbd0e8;
  if (local_44 == 0) {
    local_38 = "default";
    local_48 = (QArrayData *)0x2;
    local_40 = local_44;
    local_3c = local_44;
    QMessageLogger::warning();
    pQVar3 = local_5c;
    QString::fromUtf8_helper((char *)local_58,0x26acc);
    QTextStream::operator<<(pQVar3,(QString *)local_58);
    if (*(int *)local_58[0] == 0) {
LAB_0001ccd8:
      QArrayData::deallocate(local_58[0],2,4);
    }
    else if (*(int *)local_58[0] != -1) {
      do {
        iVar4 = *(int *)local_58[0];
        bVar2 = (bool)hasExclusiveAccess(local_58[0]);
      } while (!bVar2);
      *(int *)local_58[0] = iVar4 + -1;
      if (iVar4 + -1 == 0) goto LAB_0001ccd8;
    }
    if (local_5c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_5c,' ');
    }
    QDebug::~QDebug((QDebug *)&local_5c);
    goto LAB_0001cbf0;
  }
  local_44 = 0;
  local_40 = 0;
  local_3c = 0;
  local_38 = "default";
  local_48 = (QArrayData *)0x2;
  QMessageLogger::debug();
  pQVar3 = local_5c;
  QString::fromUtf8_helper((char *)local_58,0x26a60);
  QTextStream::operator<<(pQVar3,(QString *)local_58);
  if (*(int *)local_58[0] == 0) {
LAB_0001cc0c:
    QArrayData::deallocate(local_58[0],2,4);
    QVar1 = local_5c[0x14];
  }
  else {
    if (*(int *)local_58[0] != -1) {
      do {
        iVar6 = *(int *)local_58[0];
        bVar2 = (bool)hasExclusiveAccess(local_58[0]);
      } while (!bVar2);
      *(int *)local_58[0] = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0001cc0c;
    }
    QVar1 = local_5c[0x14];
  }
  if (QVar1 != (QTextStream)0x0) {
    QTextStream::operator<<(local_5c,' ');
  }
  QTextStream::operator<<(local_5c,param_1);
  if (local_5c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_5c,' ');
  }
  QDebug::~QDebug((QDebug *)&local_5c);
  local_68[1] = 1;
  local_60 = (undefined *)0x35fccf80;
  pQVar5 = *(QList **)(iVar4 + 0xc);
  local_68[0] = param_1;
  QVariant::QVariant((QVariant *)&local_48,3,local_68,0);
  QList<QVariant>::append((QList<QVariant> *)&local_60,(QVariant *)&local_48);
  QVariant::QVariant((QVariant *)local_58,2,local_68 + 1,0);
  QList<QVariant>::append((QList<QVariant> *)&local_60,(QVariant *)local_58);
  QVariant::~QVariant((QVariant *)local_58);
  QVariant::~QVariant((QVariant *)&local_48);
  local_48 = (QArrayData *)QString::fromLatin1_helper("LifecycleRequestComplete",0x18);
  QDBusAbstractInterface::asyncCallWithArgumentList((QString *)&local_5c,pQVar5);
  QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_6c);
  QDBusPendingReplyData::assign((QDBusPendingCall *)&local_6c);
  if (local_6c != 0) {
    local_30 = 2;
    QDBusPendingReplyData::setMetaTypes((int)&local_6c,(int *)0x1);
  }
  QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)&local_5c);
  if (*(int *)local_48 == 0) {
LAB_0001cbd4:
    QArrayData::deallocate(local_48,2,4);
  }
  else if (*(int *)local_48 != -1) {
    do {
      iVar4 = *(int *)local_48;
      bVar2 = (bool)hasExclusiveAccess(local_48);
    } while (!bVar2);
    *(int *)local_48 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_0001cbd4;
  }
  QList<QVariant>::~QList((QList<QVariant> *)&local_60);
  QDBusPendingReplyData::~QDBusPendingReplyData((QDBusPendingReplyData *)&local_6c);
LAB_0001cbf0:
  if (local_2c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== impl @ 00013c6c size=236

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QtPrivate::QSlotObject<void (HMILc::*)(), QtPrivate::List<>, void>::impl(int,
   QtPrivate::QSlotObjectBase*, QObject*, void**, bool*) */

void QtPrivate::QSlotObject<void(HMILc::*)(),QtPrivate::List<>,void>::impl
               (int param_1,QSlotObjectBase *param_2,QObject *param_3,void **param_4,bool *param_5)

{
  int iVar1;
  int iVar2;
  QObject *pQVar3;
  bool bVar4;
  code *pcVar5;
  
  iVar2 = _DAT_34fbd0e8;
  if (param_1 == 1) {
    pQVar3 = *(QObject **)(param_2 + 0xc);
    pcVar5 = *(code **)(param_2 + 8);
    bVar4 = ((uint)pQVar3 & 1) == 0;
    if (bVar4) {
      pQVar3 = param_3 + ((int)pQVar3 >> 1);
    }
    iVar1 = (int)pQVar3 >> 1;
    if (!bVar4) {
      pQVar3 = param_3 + iVar1;
      pcVar5 = *(code **)(pcVar5 + *(int *)(param_3 + iVar1));
    }
    (*pcVar5)(pQVar3);
    goto LAB_00013ca8;
  }
  if (param_1 != 2) {
    if ((param_1 == 0) && (param_2 != (QSlotObjectBase *)0x0)) {
      operator_delete(param_2);
      return;
    }
    goto LAB_00013ca8;
  }
  if (*param_4 == *(void **)(param_2 + 8)) {
    if (param_4[1] == *(void **)(param_2 + 0xc)) {
      bVar4 = true;
    }
    else {
      if (*param_4 != (void *)0x0) goto LAB_00013cf8;
      bVar4 = false;
      if (((uint)*(void **)(param_2 + 0xc) & 1) == 0) {
        bVar4 = (bool)((byte)param_4[1] & 1 ^ 1);
      }
    }
  }
  else {
LAB_00013cf8:
    bVar4 = false;
  }
  *param_5 = bVar4;
LAB_00013ca8:
  if (iVar2 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== impl @ 00013d60 size=244

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QtPrivate::QSlotObject<void (HMILc::*)(bool), QtPrivate::List<bool>, void>::impl(int,
   QtPrivate::QSlotObjectBase*, QObject*, void**, bool*) */

void QtPrivate::QSlotObject<void(HMILc::*)(bool),QtPrivate::List<bool>,void>::impl
               (int param_1,QSlotObjectBase *param_2,QObject *param_3,void **param_4,bool *param_5)

{
  int iVar1;
  int iVar2;
  QObject *pQVar3;
  bool bVar4;
  code *pcVar5;
  
  iVar2 = _DAT_34fbd0e8;
  if (param_1 == 1) {
    pQVar3 = *(QObject **)(param_2 + 0xc);
    pcVar5 = *(code **)(param_2 + 8);
    bVar4 = ((uint)pQVar3 & 1) == 0;
    if (bVar4) {
      pQVar3 = param_3 + ((int)pQVar3 >> 1);
    }
    iVar1 = (int)pQVar3 >> 1;
    if (!bVar4) {
      pQVar3 = param_3 + iVar1;
      pcVar5 = *(code **)(pcVar5 + *(int *)(param_3 + iVar1));
    }
    (*pcVar5)(pQVar3,*(undefined1 *)param_4[1]);
    goto LAB_00013d9c;
  }
  if (param_1 != 2) {
    if ((param_1 == 0) && (param_2 != (QSlotObjectBase *)0x0)) {
      operator_delete(param_2);
      return;
    }
    goto LAB_00013d9c;
  }
  if (*param_4 == *(void **)(param_2 + 8)) {
    if (param_4[1] == *(void **)(param_2 + 0xc)) {
      bVar4 = true;
    }
    else {
      if (*param_4 != (void *)0x0) goto LAB_00013dec;
      bVar4 = false;
      if (((uint)*(void **)(param_2 + 0xc) & 1) == 0) {
        bVar4 = (bool)((byte)param_4[1] & 1 ^ 1);
      }
    }
  }
  else {
LAB_00013dec:
    bVar4 = false;
  }
  *param_5 = bVar4;
LAB_00013d9c:
  if (iVar2 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sltNotifyDisplayDefect @ 00013e5c size=320

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* CDisplayManagerWrapper::sltNotifyDisplayDefect(int) */

void __thiscall
CDisplayManagerWrapper::sltNotifyDisplayDefect(CDisplayManagerWrapper *this,int param_1)

{
  bool bVar1;
  QTextStream *this_00;
  int iVar2;
  QTextStream *local_40;
  QArrayData *local_3c;
  undefined4 local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  char *local_28;
  int local_24;
  
  local_24 = _DAT_34fbd0e8;
  local_28 = "default";
  local_38 = 2;
  local_34 = 0;
  local_30 = 0;
  local_2c = 0;
  QMessageLogger::debug();
  this_00 = local_40;
  QString::fromUtf8_helper((char *)&local_3c,0x24ffc);
  QTextStream::operator<<(this_00,(QString *)&local_3c);
  if (*(int *)local_3c != 0) {
    if (*(int *)local_3c == -1) goto LAB_00013ef8;
    do {
      iVar2 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar2 + -1;
    if (iVar2 + -1 != 0) goto LAB_00013ef8;
  }
  QArrayData::deallocate(local_3c,2,4);
LAB_00013ef8:
  if (local_40[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_40,' ');
  }
  QTextStream::operator<<(local_40,param_1);
  if (local_40[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_40,' ');
  }
  QDebug::~QDebug((QDebug *)&local_40);
  sgnNotifyDisplayDefect(this,param_1 != 0);
  if (local_24 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== ~CDisplayManagerWrapper @ 00013fc4 size=536

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* CDisplayManagerWrapper::~CDisplayManagerWrapper() */

void __thiscall CDisplayManagerWrapper::~CDisplayManagerWrapper(CDisplayManagerWrapper *this)

{
  bool bVar1;
  QTextStream *this_00;
  QArrayData *pQVar2;
  int iVar3;
  QTextStream *local_48;
  QArrayData *local_44;
  code *local_40;
  undefined4 local_3c;
  code *local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  char *local_20;
  int local_1c;
  
  local_1c = _DAT_34fbd0e8;
  *(undefined ***)this = &PTR_DAT_00032678;
  if (*(QObject **)(this + 0x10) != (QObject *)0x0) {
    local_40 = DisplayMgrProxy::NotifyDisplayDefect;
    local_3c = 0;
    local_38 = sltNotifyDisplayDefect;
    local_34 = 0;
    QObject::disconnectImpl
              (*(QObject **)(this + 0x10),&local_40,(QObject *)this,&local_38,
               (QMetaObject *)&DisplayMgrProxy::staticMetaObject);
    if (*(int **)(this + 0x10) != (int *)0x0) {
      (**(code **)(**(int **)(this + 0x10) + 0x10))();
    }
    *(undefined4 *)(this + 0x10) = 0;
    local_20 = "default";
    local_2c = 0;
    local_28 = 0;
    local_24 = 0;
    local_30 = 2;
    QMessageLogger::debug();
    this_00 = local_48;
    QString::fromUtf8_helper((char *)&local_44,0x25044);
    QTextStream::operator<<(this_00,(QString *)&local_44);
    if (*(int *)local_44 == 0) {
LAB_000141c8:
      QArrayData::deallocate(local_44,2,4);
    }
    else if (*(int *)local_44 != -1) {
      do {
        iVar3 = *(int *)local_44;
        bVar1 = (bool)hasExclusiveAccess(local_44);
      } while (!bVar1);
      *(int *)local_44 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_000141c8;
    }
    if (local_48[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_48,' ');
    }
    QDebug::~QDebug((QDebug *)&local_48);
  }
  pQVar2 = *(QArrayData **)(this + 0xc);
  if (*(int *)pQVar2 == 0) {
LAB_00014120:
    QArrayData::deallocate(pQVar2,2,4);
  }
  else if (*(int *)pQVar2 != -1) {
    do {
      iVar3 = *(int *)pQVar2;
      bVar1 = (bool)hasExclusiveAccess(pQVar2);
    } while (!bVar1);
    *(int *)pQVar2 = iVar3 + -1;
    if (iVar3 + -1 == 0) {
      pQVar2 = *(QArrayData **)(this + 0xc);
      goto LAB_00014120;
    }
  }
  pQVar2 = *(QArrayData **)(this + 8);
  if (*(int *)pQVar2 != 0) {
    if (*(int *)pQVar2 == -1) goto LAB_00014148;
    do {
      iVar3 = *(int *)pQVar2;
      bVar1 = (bool)hasExclusiveAccess(pQVar2);
    } while (!bVar1);
    *(int *)pQVar2 = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_00014148;
    pQVar2 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar2,2,4);
LAB_00014148:
  QObject::~QObject((QObject *)this);
  if (local_1c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== FUN_00014260 @ 00014260 size=588

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_00014260(QObject *param_1)

{
  QTextStream QVar1;
  bool bVar2;
  QTextStream *this;
  undefined4 uVar3;
  void *pvVar4;
  undefined4 *puVar5;
  int iVar6;
  QDBusConnection aQStack_58 [4];
  QTextStream *local_54;
  Connection aCStack_50 [4];
  QArrayData *local_4c;
  code *local_48;
  undefined4 local_44;
  code *local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_2c = _DAT_34fbd0e8;
  QObject::QObject(param_1,(QObject *)0x0);
  *(undefined ***)param_1 = &PTR_DAT_00032678;
  uVar3 = QString::fromAscii_helper("com.contiautomotive.BacklightControl",0x24);
  *(undefined4 *)(param_1 + 8) = uVar3;
  uVar3 = QString::fromAscii_helper("/com/contiautomotive/DisplayManager",0x23);
  *(undefined4 *)(param_1 + 0xc) = uVar3;
  QDBusConnection::systemBus();
  pvVar4 = operator_new(8);
  FUN_00019ae0(pvVar4,param_1 + 8,param_1 + 0xc,aQStack_58,0);
  *(void **)(param_1 + 0x10) = pvVar4;
  if (pvVar4 == (void *)0x0) goto LAB_00014454;
  local_30 = "default";
  local_40 = (code *)0x2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  this = local_54;
  QString::fromUtf8_helper((char *)&local_4c,0x250e0);
  QTextStream::operator<<(this,(QString *)&local_4c);
  if (*(int *)local_4c == 0) {
LAB_00014480:
    QArrayData::deallocate(local_4c,2,4);
    QVar1 = local_54[0x14];
  }
  else {
    if (*(int *)local_4c != -1) {
      do {
        iVar6 = *(int *)local_4c;
        bVar2 = (bool)hasExclusiveAccess(local_4c);
      } while (!bVar2);
      *(int *)local_4c = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_00014480;
    }
    QVar1 = local_54[0x14];
  }
  if (QVar1 != (QTextStream)0x0) {
    QTextStream::operator<<(local_54,' ');
  }
  QDebug::~QDebug((QDebug *)&local_54);
  uVar3 = *(undefined4 *)(param_1 + 0x10);
  local_48 = DisplayMgrProxy::NotifyDisplayDefect;
  local_44 = 0;
  local_40 = CDisplayManagerWrapper::sltNotifyDisplayDefect;
  local_3c = 0;
  puVar5 = operator_new(0x10);
  *puVar5 = 1;
  puVar5[2] = local_40;
  puVar5[3] = local_3c;
  puVar5[1] = QtPrivate::QSlotObject<void(CDisplayManagerWrapper::*)(int),QtPrivate::List<int>,void>
              ::impl;
  QObject::connectImpl
            (aCStack_50,uVar3,&local_48,param_1,&local_40,puVar5,0,0,
             &DisplayMgrProxy::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_50);
LAB_00014454:
  QDBusConnection::~QDBusConnection(aQStack_58);
  if (local_2c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== impl @ 0001452c size=244

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QtPrivate::QSlotObject<void (CDisplayManagerWrapper::*)(int), QtPrivate::List<int>,
   void>::impl(int, QtPrivate::QSlotObjectBase*, QObject*, void**, bool*) */

void QtPrivate::QSlotObject<void(CDisplayManagerWrapper::*)(int),QtPrivate::List<int>,void>::impl
               (int param_1,QSlotObjectBase *param_2,QObject *param_3,void **param_4,bool *param_5)

{
  int iVar1;
  int iVar2;
  QObject *pQVar3;
  bool bVar4;
  code *pcVar5;
  
  iVar2 = _DAT_34fbd0e8;
  if (param_1 == 1) {
    pQVar3 = *(QObject **)(param_2 + 0xc);
    pcVar5 = *(code **)(param_2 + 8);
    bVar4 = ((uint)pQVar3 & 1) == 0;
    if (bVar4) {
      pQVar3 = param_3 + ((int)pQVar3 >> 1);
    }
    iVar1 = (int)pQVar3 >> 1;
    if (!bVar4) {
      pQVar3 = param_3 + iVar1;
      pcVar5 = *(code **)(pcVar5 + *(int *)(param_3 + iVar1));
    }
    (*pcVar5)(pQVar3,*(undefined4 *)param_4[1]);
    goto LAB_00014568;
  }
  if (param_1 != 2) {
    if ((param_1 == 0) && (param_2 != (QSlotObjectBase *)0x0)) {
      operator_delete(param_2);
      return;
    }
    goto LAB_00014568;
  }
  if (*param_4 == *(void **)(param_2 + 8)) {
    if (param_4[1] == *(void **)(param_2 + 0xc)) {
      bVar4 = true;
    }
    else {
      if (*param_4 != (void *)0x0) goto LAB_000145b8;
      bVar4 = false;
      if (((uint)*(void **)(param_2 + 0xc) & 1) == 0) {
        bVar4 = (bool)((byte)param_4[1] & 1 ^ 1);
      }
    }
  }
  else {
LAB_000145b8:
    bVar4 = false;
  }
  *param_5 = bVar4;
LAB_00014568:
  if (iVar2 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_00014628 @ 00014628 size=612

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_00014628(int param_1,int param_2)

{
  bool bVar1;
  QTextStream *pQVar2;
  char *pcVar3;
  int iVar4;
  QTextStream *local_48;
  QArrayData *local_44;
  QArrayData *local_40;
  QArrayData *local_3c;
  undefined4 local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  char *local_28;
  int local_24;
  
  local_24 = _DAT_34fbd0e8;
  local_28 = "default";
  local_38 = 2;
  local_34 = 0;
  local_30 = 0;
  local_2c = 0;
  QMessageLogger::debug();
  pQVar2 = local_48;
  QString::fromUtf8_helper((char *)&local_44,0x2512c);
  QTextStream::operator<<(pQVar2,(QString *)&local_44);
  if (*(int *)local_44 == 0) {
LAB_000146b8:
    QArrayData::deallocate(local_44,2,4);
  }
  else if (*(int *)local_44 != -1) {
    do {
      iVar4 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_000146b8;
  }
  if (local_48[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_48,' ');
  }
  pQVar2 = local_48;
  QString::fromUtf8_helper((char *)&local_40,0x2515c);
  QTextStream::operator<<(pQVar2,(QString *)&local_40);
  if (*(int *)local_40 == 0) {
LAB_00014708:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar4 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_00014708;
  }
  if (local_48[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_48,' ');
  }
  pcVar3 = "true";
  if (param_2 == 0) {
    pcVar3 = "false";
  }
  QTextStream::operator<<(local_48,pcVar3);
  if (local_48[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_48,' ');
  }
  pQVar2 = local_48;
  QString::fromUtf8_helper((char *)&local_3c,0x25160);
  QTextStream::operator<<(pQVar2,(QString *)&local_3c);
  if (*(int *)local_3c != 0) {
    if (*(int *)local_3c == -1) goto LAB_0001478c;
    do {
      iVar4 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0001478c;
  }
  QArrayData::deallocate(local_3c,2,4);
LAB_0001478c:
  if (local_48[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_48,' ');
  }
  QDebug::~QDebug((QDebug *)&local_48);
  iVar4 = _DAT_34fbd0e8;
  *(char *)(param_1 + 0x35) = (char)param_2;
  if (local_24 != iVar4) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== isHKsProcessingDisabled @ 0001491c size=64

/* WARNING: Removing unreachable block (ram,0x00014958) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* CBlackPanel::isHKsProcessingDisabled() */

void __thiscall CBlackPanel::isHKsProcessingDisabled(CBlackPanel *this)

{
  return;
}



//==== FUN_00014964 @ 00014964 size=1372

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_00014964(CBlackPanel *param_1)

{
  bool bVar1;
  QTextStream *pQVar2;
  int iVar3;
  char *pcVar4;
  QTextStream *local_4c;
  QArrayData *local_48;
  QArrayData *local_44;
  QArrayData *local_40;
  QArrayData *local_3c;
  QArrayData *local_38;
  QArrayData *local_34;
  undefined4 local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  char *local_20;
  int local_1c;
  
  local_1c = _DAT_34fbd0e8;
  local_20 = "default";
  local_30 = 2;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  QMessageLogger::debug();
  pQVar2 = local_4c;
  QString::fromUtf8_helper((char *)&local_48,0x25164);
  QTextStream::operator<<(pQVar2,(QString *)&local_48);
  if (*(int *)local_48 == 0) {
LAB_000149f4:
    QArrayData::deallocate(local_48,2,4);
  }
  else if (*(int *)local_48 != -1) {
    do {
      iVar3 = *(int *)local_48;
      bVar1 = (bool)hasExclusiveAccess(local_48);
    } while (!bVar1);
    *(int *)local_48 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000149f4;
  }
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  pQVar2 = local_4c;
  QString::fromUtf8_helper((char *)&local_44,0x251e4);
  QTextStream::operator<<(pQVar2,(QString *)&local_44);
  if (*(int *)local_44 == 0) {
LAB_00014a44:
    QArrayData::deallocate(local_44,2,4);
  }
  else if (*(int *)local_44 != -1) {
    do {
      iVar3 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00014a44;
  }
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  pcVar4 = "true";
  if (param_1[0x37] == (CBlackPanel)0x0) {
    pcVar4 = "false";
  }
  QTextStream::operator<<(local_4c,pcVar4);
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  pQVar2 = local_4c;
  QString::fromUtf8_helper((char *)&local_40,0x251e8);
  QTextStream::operator<<(pQVar2,(QString *)&local_40);
  if (*(int *)local_40 == 0) {
LAB_00014ac0:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar3 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00014ac0;
  }
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  QTextStream::operator<<(local_4c,*(int *)(param_1 + 0x10));
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  pQVar2 = local_4c;
  QString::fromUtf8_helper((char *)&local_3c,0x251e8);
  QTextStream::operator<<(pQVar2,(QString *)&local_3c);
  if (*(int *)local_3c == 0) {
LAB_00014b28:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00014b28;
  }
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  QTextStream::operator<<(local_4c,*(int *)(param_1 + 0x14));
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  pQVar2 = local_4c;
  QString::fromUtf8_helper((char *)&local_38,0x251e8);
  QTextStream::operator<<(pQVar2,(QString *)&local_38);
  if (*(int *)local_38 == 0) {
LAB_00014b90:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00014b90;
  }
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  QTextStream::operator<<(local_4c,*(int *)(param_1 + 0x18));
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  pQVar2 = local_4c;
  QString::fromUtf8_helper((char *)&local_34,0x251ec);
  QTextStream::operator<<(pQVar2,(QString *)&local_34);
  if (*(int *)local_34 != 0) {
    if (*(int *)local_34 == -1) goto LAB_00014c04;
    do {
      iVar3 = *(int *)local_34;
      bVar1 = (bool)hasExclusiveAccess(local_34);
    } while (!bVar1);
    *(int *)local_34 = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_00014c04;
  }
  QArrayData::deallocate(local_34,2,4);
LAB_00014c04:
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  QDebug::~QDebug((QDebug *)&local_4c);
  if (param_1[0x37] != (CBlackPanel)0x0) {
    iVar3 = *(int *)(param_1 + 0x10);
    if (((iVar3 == 1) || (*(int *)(param_1 + 0x14) == 1)) || (*(int *)(param_1 + 0x18) == 1)) {
      if (*(int *)(param_1 + 0x1c) == 0) {
        FUN_00014628(param_1,1);
        param_1[0x36] = (CBlackPanel)(*(int *)(param_1 + 0x10) == 1);
        CBlackPanel::sgnBlackPanelRequest(param_1,true,*(int *)(param_1 + 0x10) == 1);
        CBlackPanel::sgnBacklightRequest(param_1,1);
      }
      else if (*(int *)(param_1 + 0x1c) == 1) {
        param_1[0x36] = (CBlackPanel)(iVar3 == 1);
        CBlackPanel::sgnBlackPanelRequest(param_1,true,iVar3 == 1);
        CBlackPanel::sgnBacklightRequest(param_1,0);
      }
    }
    else {
      CBlackPanel::sgnBacklightRequest(param_1,0);
      FUN_00014628(param_1,0);
      CBlackPanel::sgnBlackPanelRequest(param_1,false,(bool)param_1[0x36]);
    }
  }
  if (local_1c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== setNSMRequest @ 000150ac size=356

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* CBlackPanel::setNSMRequest(bool) */

void __thiscall CBlackPanel::setNSMRequest(CBlackPanel *this,bool param_1)

{
  bool bVar1;
  QTextStream *this_00;
  char *pcVar2;
  int iVar3;
  uint uVar4;
  QTextStream *local_40;
  QArrayData *local_3c;
  undefined4 local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  char *local_28;
  int local_24;
  
  local_24 = _DAT_34fbd0e8;
  local_28 = "default";
  local_38 = 2;
  local_34 = 0;
  local_30 = 0;
  local_2c = 0;
  QMessageLogger::debug();
  this_00 = local_40;
  QString::fromUtf8_helper((char *)&local_3c,0x25234);
  QTextStream::operator<<(this_00,(QString *)&local_3c);
  if (*(int *)local_3c != 0) {
    if (*(int *)local_3c == -1) goto LAB_00015148;
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_00015148;
  }
  QArrayData::deallocate(local_3c,2,4);
LAB_00015148:
  if (local_40[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_40,' ');
  }
  pcVar2 = "true";
  if (param_1 == 0) {
    pcVar2 = "false";
  }
  QTextStream::operator<<(local_40,pcVar2);
  if (local_40[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_40,' ');
  }
  uVar4 = param_1 ^ 1;
  QDebug::~QDebug((QDebug *)&local_40);
  if (*(uint *)(this + 0x10) != uVar4) {
    *(uint *)(this + 0x10) = uVar4;
    this[0x37] = (CBlackPanel)0x1;
    FUN_00014964(this);
  }
  if (local_24 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sltSetDisplayManagerRequest @ 00015240 size=344

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* CBlackPanel::sltSetDisplayManagerRequest(bool) */

void __thiscall CBlackPanel::sltSetDisplayManagerRequest(CBlackPanel *this,bool param_1)

{
  bool bVar1;
  QTextStream *this_00;
  uint uVar2;
  char *pcVar3;
  int iVar4;
  QTextStream *local_40;
  QArrayData *local_3c;
  undefined4 local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  char *local_28;
  int local_24;
  
  uVar2 = (uint)param_1;
  local_24 = _DAT_34fbd0e8;
  local_28 = "default";
  local_38 = 2;
  local_34 = 0;
  local_30 = 0;
  local_2c = 0;
  QMessageLogger::debug();
  this_00 = local_40;
  QString::fromUtf8_helper((char *)&local_3c,0x2525c);
  QTextStream::operator<<(this_00,(QString *)&local_3c);
  if (*(int *)local_3c != 0) {
    if (*(int *)local_3c == -1) goto LAB_000152dc;
    do {
      iVar4 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_000152dc;
  }
  QArrayData::deallocate(local_3c,2,4);
LAB_000152dc:
  if (local_40[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_40,' ');
  }
  pcVar3 = "true";
  if (uVar2 == 0) {
    pcVar3 = "false";
  }
  QTextStream::operator<<(local_40,pcVar3);
  if (local_40[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_40,' ');
  }
  QDebug::~QDebug((QDebug *)&local_40);
  if (*(uint *)(this + 0x14) != uVar2) {
    *(uint *)(this + 0x14) = uVar2;
    FUN_00014964(this);
  }
  if (local_24 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== setBSIRequest @ 000153c8 size=344

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* CBlackPanel::setBSIRequest(bool) */

void __thiscall CBlackPanel::setBSIRequest(CBlackPanel *this,bool param_1)

{
  bool bVar1;
  QTextStream *this_00;
  uint uVar2;
  char *pcVar3;
  int iVar4;
  QTextStream *local_40;
  QArrayData *local_3c;
  undefined4 local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  char *local_28;
  int local_24;
  
  uVar2 = (uint)param_1;
  local_24 = _DAT_34fbd0e8;
  local_28 = "default";
  local_38 = 2;
  local_34 = 0;
  local_30 = 0;
  local_2c = 0;
  QMessageLogger::debug();
  this_00 = local_40;
  QString::fromUtf8_helper((char *)&local_3c,0x25290);
  QTextStream::operator<<(this_00,(QString *)&local_3c);
  if (*(int *)local_3c != 0) {
    if (*(int *)local_3c == -1) goto LAB_00015464;
    do {
      iVar4 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00015464;
  }
  QArrayData::deallocate(local_3c,2,4);
LAB_00015464:
  if (local_40[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_40,' ');
  }
  pcVar3 = "true";
  if (uVar2 == 0) {
    pcVar3 = "false";
  }
  QTextStream::operator<<(local_40,pcVar3);
  if (local_40[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_40,' ');
  }
  QDebug::~QDebug((QDebug *)&local_40);
  if (*(uint *)(this + 0x18) != uVar2) {
    *(uint *)(this + 0x18) = uVar2;
    FUN_00014964(this);
  }
  if (local_24 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== setUserRequest @ 00015550 size=348

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* CBlackPanel::setUserRequest(bool) */

void __thiscall CBlackPanel::setUserRequest(CBlackPanel *this,bool param_1)

{
  bool bVar1;
  QTextStream *this_00;
  char *pcVar2;
  int iVar3;
  uint uVar4;
  QTextStream *local_40;
  QArrayData *local_3c;
  undefined4 local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  char *local_28;
  int local_24;
  
  local_24 = _DAT_34fbd0e8;
  local_28 = "default";
  local_38 = 2;
  local_34 = 0;
  local_30 = 0;
  local_2c = 0;
  QMessageLogger::debug();
  this_00 = local_40;
  QString::fromUtf8_helper((char *)&local_3c,0x252b8);
  QTextStream::operator<<(this_00,(QString *)&local_3c);
  if (*(int *)local_3c != 0) {
    if (*(int *)local_3c == -1) goto LAB_000155ec;
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_000155ec;
  }
  QArrayData::deallocate(local_3c,2,4);
LAB_000155ec:
  if (local_40[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_40,' ');
  }
  pcVar2 = "true";
  if (param_1 == 0) {
    pcVar2 = "false";
  }
  QTextStream::operator<<(local_40,pcVar2);
  if (local_40[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_40,' ');
  }
  uVar4 = param_1 ^ 1;
  QDebug::~QDebug((QDebug *)&local_40);
  if (*(uint *)(this + 0x18) != uVar4) {
    *(uint *)(this + 0x18) = uVar4;
    FUN_00014964(this);
  }
  if (local_24 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_000156dc @ 000156dc size=328

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_000156dc(int param_1,int param_2)

{
  bool bVar1;
  QTextStream *this;
  int iVar2;
  QTextStream *local_40;
  QArrayData *local_3c;
  undefined4 local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  char *local_28;
  int local_24;
  
  local_24 = _DAT_34fbd0e8;
  local_28 = "default";
  local_38 = 2;
  local_34 = 0;
  local_30 = 0;
  local_2c = 0;
  QMessageLogger::debug();
  this = local_40;
  QString::fromUtf8_helper((char *)&local_3c,0x252e0);
  QTextStream::operator<<(this,(QString *)&local_3c);
  if (*(int *)local_3c != 0) {
    if (*(int *)local_3c == -1) goto LAB_00015778;
    do {
      iVar2 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar2 + -1;
    if (iVar2 + -1 != 0) goto LAB_00015778;
  }
  QArrayData::deallocate(local_3c,2,4);
LAB_00015778:
  if (local_40[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_40,' ');
  }
  QTextStream::operator<<(local_40,param_2);
  if (local_40[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_40,' ');
  }
  QDebug::~QDebug((QDebug *)&local_40);
  if (*(int *)(param_1 + 0x1c) != param_2) {
    *(int *)(param_1 + 0x1c) = param_2;
    FUN_00014964(param_1);
  }
  if (local_24 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_0001584c @ 0001584c size=296

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0001584c(int param_1)

{
  bool bVar1;
  QTextStream *this;
  undefined4 uVar2;
  int iVar3;
  QTextStream *local_38;
  QArrayData *local_34;
  undefined4 local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  char *local_20;
  int local_1c;
  
  local_1c = _DAT_34fbd0e8;
  local_20 = "default";
  local_2c = 0;
  local_30 = 2;
  local_28 = 0;
  local_24 = 0;
  QMessageLogger::debug();
  this = local_38;
  QString::fromUtf8_helper((char *)&local_34,0x2530c);
  QTextStream::operator<<(this,(QString *)&local_34);
  if (*(int *)local_34 != 0) {
    if (*(int *)local_34 == -1) goto LAB_000158e4;
    do {
      iVar3 = *(int *)local_34;
      bVar1 = (bool)hasExclusiveAccess(local_34);
    } while (!bVar1);
    *(int *)local_34 = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_000158e4;
  }
  QArrayData::deallocate(local_34,2,4);
LAB_000158e4:
  if (local_38[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_38,' ');
  }
  QDebug::~QDebug((QDebug *)&local_38);
  uifwk::zones::ZoneMonitor::snapshot();
  uVar2 = uifwk::zones::ZoneMonitor::isShown(param_1 + 8,3);
  FUN_000156dc(param_1,uVar2);
  if (local_1c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== CBlackPanel @ 000159a4 size=656

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* CBlackPanel::CBlackPanel() */

void __thiscall CBlackPanel::CBlackPanel(CBlackPanel *this)

{
  bool bVar1;
  QTextStream *this_00;
  undefined4 *puVar2;
  QTimer *this_01;
  int iVar3;
  QTextStream *local_58;
  Connection aCStack_54 [4];
  Connection aCStack_50 [4];
  QArrayData *local_4c;
  code *local_48;
  undefined4 local_44;
  code *local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_2c = _DAT_34fbd0e8;
  QObject::QObject((QObject *)this,(QObject *)0x0);
  uifwk::zones::ZoneMonitor::ZoneMonitor((ZoneMonitor *)(this + 8));
  *(undefined4 *)(this + 0x10) = 2;
  *(undefined ***)this = &PTR_DAT_000326e8;
  *(undefined ***)(this + 8) = &PTR__CBlackPanel_00032724;
  *(undefined4 *)(this + 0x14) = 2;
  *(undefined4 *)(this + 0x18) = 2;
  *(undefined4 *)(this + 0x1c) = 0;
  FUN_00014260(this + 0x20);
  this_01 = (QTimer *)(this + 0x38);
  this[0x34] = (CBlackPanel)0x0;
  this[0x35] = (CBlackPanel)0x0;
  this[0x36] = (CBlackPanel)0x0;
  this[0x37] = (CBlackPanel)0x0;
  QTimer::QTimer(this_01,(QObject *)0x0);
  local_30 = "default";
  local_40 = (code *)0x2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  this_00 = local_58;
  QString::fromUtf8_helper((char *)&local_4c,0x2532c);
  QTextStream::operator<<(this_00,(QString *)&local_4c);
  if (*(int *)local_4c != 0) {
    if (*(int *)local_4c == -1) goto LAB_00015ac0;
    do {
      iVar3 = *(int *)local_4c;
      bVar1 = (bool)hasExclusiveAccess(local_4c);
    } while (!bVar1);
    *(int *)local_4c = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_00015ac0;
  }
  QArrayData::deallocate(local_4c,2,4);
LAB_00015ac0:
  if (local_58[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_58,' ');
  }
  QDebug::~QDebug((QDebug *)&local_58);
  local_48 = CDisplayManagerWrapper::sgnNotifyDisplayDefect;
  local_44 = 0;
  local_40 = sltSetDisplayManagerRequest;
  local_3c = 0;
  puVar2 = operator_new(0x10);
  *puVar2 = 1;
  puVar2[2] = local_40;
  puVar2[3] = local_3c;
  puVar2[1] = QtPrivate::QSlotObject<void(CBlackPanel::*)(bool),QtPrivate::List<bool>,void>::impl;
  QObject::connectImpl
            (aCStack_54,this + 0x20,&local_48,this,&local_40,puVar2,0,0,
             &CDisplayManagerWrapper::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_54);
  uifwk::zones::ZoneMonitor::watch(SUB41((ZoneMonitor *)(this + 8),0));
  FUN_0001584c(this);
  QTimer::setInterval((int)this_01);
  this[0x4c] = (CBlackPanel)((byte)this[0x4c] | 1);
  QObject::connect(aCStack_50,this_01,"2timeout()",this,"1sltInitializeBlackPanel()",2);
  QMetaObject::Connection::~Connection(aCStack_50);
  QTimer::start();
  if (local_2c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== impl @ 00015ce8 size=244

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QtPrivate::QSlotObject<void (CBlackPanel::*)(bool), QtPrivate::List<bool>, void>::impl(int,
   QtPrivate::QSlotObjectBase*, QObject*, void**, bool*) */

void QtPrivate::QSlotObject<void(CBlackPanel::*)(bool),QtPrivate::List<bool>,void>::impl
               (int param_1,QSlotObjectBase *param_2,QObject *param_3,void **param_4,bool *param_5)

{
  int iVar1;
  int iVar2;
  QObject *pQVar3;
  bool bVar4;
  code *pcVar5;
  
  iVar2 = _DAT_34fbd0e8;
  if (param_1 == 1) {
    pQVar3 = *(QObject **)(param_2 + 0xc);
    pcVar5 = *(code **)(param_2 + 8);
    bVar4 = ((uint)pQVar3 & 1) == 0;
    if (bVar4) {
      pQVar3 = param_3 + ((int)pQVar3 >> 1);
    }
    iVar1 = (int)pQVar3 >> 1;
    if (!bVar4) {
      pQVar3 = param_3 + iVar1;
      pcVar5 = *(code **)(pcVar5 + *(int *)(param_3 + iVar1));
    }
    (*pcVar5)(pQVar3,*(undefined1 *)param_4[1]);
    goto LAB_00015d24;
  }
  if (param_1 != 2) {
    if ((param_1 == 0) && (param_2 != (QSlotObjectBase *)0x0)) {
      operator_delete(param_2);
      return;
    }
    goto LAB_00015d24;
  }
  if (*param_4 == *(void **)(param_2 + 8)) {
    if (param_4[1] == *(void **)(param_2 + 0xc)) {
      bVar4 = true;
    }
    else {
      if (*param_4 != (void *)0x0) goto LAB_00015d74;
      bVar4 = false;
      if (((uint)*(void **)(param_2 + 0xc) & 1) == 0) {
        bVar4 = (bool)((byte)param_4[1] & 1 ^ 1);
      }
    }
  }
  else {
LAB_00015d74:
    bVar4 = false;
  }
  *param_5 = bVar4;
LAB_00015d24:
  if (iVar2 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== BacklightChanged @ 00015e60 size=112

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* DisplayMgrProxy::BacklightChanged(int, int) */

void __thiscall DisplayMgrProxy::BacklightChanged(DisplayMgrProxy *this,int param_1,int param_2)

{
  int local_28;
  int local_24;
  void *local_20;
  int *local_1c;
  undefined1 *local_18;
  int local_14;
  
  local_18 = (undefined1 *)&local_28;
  local_20 = (void *)0x0;
  local_1c = &local_24;
  local_14 = _DAT_34fbd0e8;
  local_28 = param_2;
  local_24 = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,&local_20);
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== NotifyDisplayDefect @ 00015edc size=104

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* DisplayMgrProxy::NotifyDisplayDefect(int) */

void __thiscall DisplayMgrProxy::NotifyDisplayDefect(DisplayMgrProxy *this,int param_1)

{
  int local_24 [2];
  void *local_1c;
  int *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_24;
  local_14 = _DAT_34fbd0e8;
  local_24[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,1,&local_1c);
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_00015f50 @ 00015f50 size=5180

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_00015f50(DisplayMgrProxy *param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  bool bVar1;
  undefined4 uVar2;
  void *pvVar3;
  void *pvVar4;
  int *piVar5;
  int *piVar6;
  QDBusArgument *pQVar7;
  int *piVar8;
  int iVar9;
  QDBusPendingCall *pQVar10;
  undefined4 *puVar11;
  QDBusError *this;
  int iVar12;
  undefined *local_a8;
  QDBusMessage aQStack_a4 [4];
  int local_a0;
  int local_9c;
  int local_98;
  int local_94;
  undefined4 local_90;
  QArrayData *local_8c;
  undefined4 local_88;
  QArrayData *local_84;
  int local_80;
  int local_7c;
  undefined4 local_78;
  QArrayData *local_74;
  undefined4 local_70;
  QArrayData *local_6c;
  int local_68;
  undefined *local_64;
  QArrayData *local_60 [4];
  QArrayData *local_50;
  QArrayData *local_4c;
  QArrayData *local_48;
  undefined *local_40;
  undefined4 local_38;
  undefined4 local_34;
  undefined4 local_30;
  int local_2c;
  
  local_2c = _DAT_34fbd0e8;
  if (param_2 != 0) {
    if (param_2 == 10) {
      puVar11 = (undefined4 *)param_4[1];
      param_4 = (undefined4 *)*param_4;
      if (((code *)*puVar11 == DisplayMgrProxy::BacklightChanged) && (puVar11[1] == 0)) {
        *param_4 = 0;
      }
      if (((code *)*puVar11 == DisplayMgrProxy::NotifyDisplayDefect) && (puVar11[1] == 0)) {
        *param_4 = 1;
      }
    }
    goto switchD_00015f84_default;
  }
  switch(param_3) {
  case 0:
    DisplayMgrProxy::BacklightChanged(param_1,*(int *)param_4[1],*(int *)param_4[2]);
    goto switchD_00015f84_default;
  case 1:
    DisplayMgrProxy::NotifyDisplayDefect(param_1,*(int *)param_4[1]);
    goto switchD_00015f84_default;
  case 2:
    local_64 = (undefined *)0x35fccf80;
    local_60[0] = (QArrayData *)QString::fromLatin1_helper("GetBacklightParams",0x12);
    QDBusAbstractInterface::asyncCallWithArgumentList((QString *)&local_50,(QList *)param_1);
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_68);
    QDBusPendingReplyData::assign((QDBusPendingCall *)&local_68);
    if (local_68 != 0) {
      local_38 = 2;
      local_34 = 2;
      local_30 = 2;
      QDBusPendingReplyData::setMetaTypes((int)&local_68,(int *)0x3);
    }
    QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)&local_50);
    if (*(int *)local_60[0] == 0) {
LAB_00016914:
      QArrayData::deallocate(local_60[0],2,4);
    }
    else if (*(int *)local_60[0] != -1) {
      do {
        iVar9 = *(int *)local_60[0];
        bVar1 = (bool)hasExclusiveAccess(local_60[0]);
      } while (!bVar1);
      *(int *)local_60[0] = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_00016914;
    }
    QList<QVariant>::~QList((QList<QVariant> *)&local_64);
    pQVar10 = (QDBusPendingCall *)*param_4;
    if ((pQVar10 != (QDBusPendingCall *)0x0) &&
       (QDBusPendingReplyData::assign(pQVar10), *(int *)pQVar10 != 0)) {
      local_38 = 2;
      local_34 = 2;
      local_30 = 2;
      QDBusPendingReplyData::setMetaTypes((int)pQVar10,(int *)0x3);
    }
    break;
  case 3:
    piVar8 = (int *)param_4[1];
    piVar6 = (int *)param_4[2];
    local_a8 = (undefined *)0x35fccf80;
    local_50 = (QArrayData *)QString::fromLatin1_helper("GetBacklightParams",0x12);
    QDBusAbstractInterface::callWithArgumentList
              (aQStack_a4,param_1,1,(QDBusError *)&local_50,(QList<QVariant> *)&local_a8);
    if (*(int *)local_50 == 0) {
LAB_00016024:
      QArrayData::deallocate(local_50,2,4);
    }
    else if (*(int *)local_50 != -1) {
      do {
        iVar9 = *(int *)local_50;
        bVar1 = (bool)hasExclusiveAccess(local_50);
      } while (!bVar1);
      *(int *)local_50 = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_00016024;
    }
    iVar9 = QDBusMessage::type();
    if (iVar9 == 2) {
      QDBusMessage::arguments();
      iVar12 = *(int *)(local_98 + 0xc);
      iVar9 = *(int *)(local_98 + 8);
      QList<QVariant>::~QList((QList<QVariant> *)&local_98);
      if (iVar12 - iVar9 == 3) {
        QDBusMessage::arguments();
        iVar9 = *(int *)(local_9c + (*(int *)(local_9c + 8) + 5) * 4);
        pvVar3 = (void *)QVariant::userType();
        DataMemoryBarrier(0xf);
        if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
          QMetaObject::normalizedType((char *)&local_8c);
          pvVar4 = (void *)QMetaType::registerNormalizedType
                                     (&local_8c,
                                      QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>
                                      ::Destruct,
                                      QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>
                                      ::Construct,4,0x103,0);
          if (*(int *)local_8c == 0) {
LAB_00016f40:
            QArrayData::deallocate(local_8c,1,4);
          }
          else if (*(int *)local_8c != -1) {
            do {
              iVar12 = *(int *)local_8c;
              bVar1 = (bool)hasExclusiveAccess(local_8c);
            } while (!bVar1);
            *(int *)local_8c = iVar12 + -1;
            if (iVar12 + -1 == 0) goto LAB_00016f40;
          }
          DataMemoryBarrier(0xf);
          QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar4;
        }
        if (pvVar3 == QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id) {
          DataMemoryBarrier(0xf);
          if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
            QMetaObject::normalizedType((char *)&local_84);
            pvVar3 = (void *)QMetaType::registerNormalizedType
                                       (&local_84,
                                        QtMetaTypePrivate::
                                        QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                                        QtMetaTypePrivate::
                                        QMetaTypeFunctionHelper<QDBusArgument,true>::Construct,4,
                                        0x103,0);
            if (*(int *)local_84 == 0) {
LAB_000171e0:
              QArrayData::deallocate(local_84,1,4);
            }
            else if (*(int *)local_84 != -1) {
              do {
                iVar12 = *(int *)local_84;
                bVar1 = (bool)hasExclusiveAccess(local_84);
              } while (!bVar1);
              *(int *)local_84 = iVar12 + -1;
              if (iVar12 + -1 == 0) goto LAB_000171e0;
            }
            DataMemoryBarrier(0xf);
            QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar3;
          }
          else {
          }
          pvVar3 = QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id;
          pvVar4 = (void *)QVariant::userType();
          if (pvVar4 == pvVar3) {
            pQVar7 = (QDBusArgument *)QVariant::constData();
            QDBusArgument::QDBusArgument((QDBusArgument *)&local_90,pQVar7);
          }
          else {
            QDBusArgument::QDBusArgument((QDBusArgument *)&local_88);
            iVar9 = QVariant::convert(iVar9,pvVar3);
            uVar2 = local_88;
            if (iVar9 == 0) {
              QDBusArgument::QDBusArgument((QDBusArgument *)&local_90);
            }
            else {
              local_88 = 0;
              local_90 = uVar2;
            }
            QDBusArgument::~QDBusArgument((QDBusArgument *)&local_88);
          }
          QDBusArgument::operator>>((QDBusArgument *)&local_90,&local_94);
          QDBusArgument::~QDBusArgument((QDBusArgument *)&local_90);
          local_80 = local_94;
        }
        else {
          iVar12 = QVariant::userType();
          if (iVar12 == 2) {
            piVar5 = (int *)QVariant::constData();
            local_80 = *piVar5;
          }
          else {
            iVar9 = QVariant::convert(iVar9,(void *)0x2);
            if (iVar9 == 0) {
              local_80 = 0;
            }
          }
        }
        *piVar8 = local_80;
        QList<QVariant>::~QList((QList<QVariant> *)&local_9c);
        QDBusMessage::arguments();
        iVar9 = *(int *)(local_a0 + (*(int *)(local_a0 + 8) + 6) * 4);
        pvVar3 = (void *)QVariant::userType();
        DataMemoryBarrier(0xf);
        if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
          QMetaObject::normalizedType((char *)&local_74);
          pvVar4 = (void *)QMetaType::registerNormalizedType
                                     (&local_74,
                                      QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>
                                      ::Destruct,
                                      QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>
                                      ::Construct,4,0x103,0);
          if (*(int *)local_74 == 0) {
LAB_00016fb4:
            QArrayData::deallocate(local_74,1,4);
          }
          else if (*(int *)local_74 != -1) {
            do {
              iVar12 = *(int *)local_74;
              bVar1 = (bool)hasExclusiveAccess(local_74);
            } while (!bVar1);
            *(int *)local_74 = iVar12 + -1;
            if (iVar12 + -1 == 0) goto LAB_00016fb4;
          }
          DataMemoryBarrier(0xf);
          QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar4;
        }
        if (pvVar3 == QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id) {
          DataMemoryBarrier(0xf);
          if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
            QMetaObject::normalizedType((char *)&local_6c);
            pvVar3 = (void *)QMetaType::registerNormalizedType
                                       (&local_6c,
                                        QtMetaTypePrivate::
                                        QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                                        QtMetaTypePrivate::
                                        QMetaTypeFunctionHelper<QDBusArgument,true>::Construct,4,
                                        0x103,0);
            if (*(int *)local_6c == 0) {
LAB_00017250:
              QArrayData::deallocate(local_6c,1,4);
            }
            else if (*(int *)local_6c != -1) {
              do {
                iVar12 = *(int *)local_6c;
                bVar1 = (bool)hasExclusiveAccess(local_6c);
              } while (!bVar1);
              *(int *)local_6c = iVar12 + -1;
              if (iVar12 + -1 == 0) goto LAB_00017250;
            }
            DataMemoryBarrier(0xf);
            QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar3;
          }
          pvVar3 = QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id;
          pvVar4 = (void *)QVariant::userType();
          if (pvVar4 == pvVar3) {
            pQVar7 = (QDBusArgument *)QVariant::constData();
            QDBusArgument::QDBusArgument((QDBusArgument *)&local_78,pQVar7);
          }
          else {
            QDBusArgument::QDBusArgument((QDBusArgument *)&local_70);
            iVar9 = QVariant::convert(iVar9,pvVar3);
            uVar2 = local_70;
            if (iVar9 == 0) {
              QDBusArgument::QDBusArgument((QDBusArgument *)&local_78);
            }
            else {
              local_70 = 0;
              local_78 = uVar2;
            }
            QDBusArgument::~QDBusArgument((QDBusArgument *)&local_70);
          }
          QDBusArgument::operator>>((QDBusArgument *)&local_78,&local_7c);
          QDBusArgument::~QDBusArgument((QDBusArgument *)&local_78);
        }
        else {
          iVar12 = QVariant::userType();
          if (iVar12 == 2) {
            piVar8 = (int *)QVariant::constData();
            local_7c = *piVar8;
          }
          else {
            iVar9 = QVariant::convert(iVar9,(void *)0x2);
            if (iVar9 == 0) {
              local_7c = 0;
            }
            else {
              local_7c = local_68;
            }
          }
        }
        *piVar6 = local_7c;
        QList<QVariant>::~QList((QList<QVariant> *)&local_a0);
      }
    }
    QDBusError::QDBusError((QDBusError *)&local_50);
    QVariant::QVariant((QVariant *)local_60,2,(void *)0x0);
    qDBusReplyFill(aQStack_a4,(QDBusError *)&local_50,(QVariant *)local_60);
    iVar9 = QVariant::userType();
    if (iVar9 == 2) {
      puVar11 = (undefined4 *)QVariant::constData();
      local_40 = (undefined *)*puVar11;
    }
    else {
      iVar9 = QVariant::convert((int)local_60,(void *)0x2);
      if (iVar9 == 0) {
        local_40 = (undefined *)0x0;
      }
      else {
        local_40 = local_64;
      }
    }
    QVariant::~QVariant((QVariant *)local_60);
    QDBusMessage::~QDBusMessage(aQStack_a4);
    QList<QVariant>::~QList((QList<QVariant> *)&local_a8);
    this = (QDBusError *)*param_4;
    if (this != (QDBusError *)0x0) {
      QDBusError::operator=(this,(QDBusError *)&local_50);
LAB_000160cc:
      *(undefined **)(this + 0x10) = local_40;
    }
    goto LAB_000160d4;
  case 4:
    local_64 = (undefined *)0x35fccf80;
    local_60[0] = (QArrayData *)QString::fromLatin1_helper("GetDisplayDefect",0x10);
    QDBusAbstractInterface::asyncCallWithArgumentList((QString *)&local_50,(QList *)param_1);
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_68);
    QDBusPendingReplyData::assign((QDBusPendingCall *)&local_68);
    if (local_68 != 0) {
      local_38 = 2;
      QDBusPendingReplyData::setMetaTypes((int)&local_68,(int *)0x1);
    }
    QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)&local_50);
    if (*(int *)local_60[0] == 0) {
LAB_0001662c:
      QArrayData::deallocate(local_60[0],2,4);
    }
    else if (*(int *)local_60[0] != -1) {
      do {
        iVar9 = *(int *)local_60[0];
        bVar1 = (bool)hasExclusiveAccess(local_60[0]);
      } while (!bVar1);
      *(int *)local_60[0] = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_0001662c;
    }
    QList<QVariant>::~QList((QList<QVariant> *)&local_64);
    pQVar10 = (QDBusPendingCall *)*param_4;
    if ((pQVar10 != (QDBusPendingCall *)0x0) &&
       (QDBusPendingReplyData::assign(pQVar10), *(int *)pQVar10 != 0)) {
      local_38 = 2;
      QDBusPendingReplyData::setMetaTypes((int)pQVar10,(int *)0x1);
    }
    break;
  case 5:
    local_64 = (undefined *)0x35fccf80;
    local_60[0] = (QArrayData *)QString::fromLatin1_helper("GetHMIDarkMode",0xe);
    QDBusAbstractInterface::asyncCallWithArgumentList((QString *)&local_50,(QList *)param_1);
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_68);
    QDBusPendingReplyData::assign((QDBusPendingCall *)&local_68);
    if (local_68 != 0) {
      local_38 = 2;
      local_34 = 2;
      QDBusPendingReplyData::setMetaTypes((int)&local_68,(int *)0x2);
    }
    QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)&local_50);
    if (*(int *)local_60[0] == 0) {
LAB_00016820:
      QArrayData::deallocate(local_60[0],2,4);
    }
    else if (*(int *)local_60[0] != -1) {
      do {
        iVar9 = *(int *)local_60[0];
        bVar1 = (bool)hasExclusiveAccess(local_60[0]);
      } while (!bVar1);
      *(int *)local_60[0] = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_00016820;
    }
    QList<QVariant>::~QList((QList<QVariant> *)&local_64);
    pQVar10 = (QDBusPendingCall *)*param_4;
    if ((pQVar10 != (QDBusPendingCall *)0x0) &&
       (QDBusPendingReplyData::assign(pQVar10), *(int *)pQVar10 != 0)) {
      local_38 = 2;
      local_34 = 2;
      QDBusPendingReplyData::setMetaTypes((int)pQVar10,(int *)0x2);
    }
    break;
  case 6:
    piVar8 = (int *)param_4[1];
    local_8c = (QArrayData *)(undefined *)0x35fccf80;
    local_50 = (QArrayData *)QString::fromLatin1_helper("GetHMIDarkMode",0xe);
    QDBusAbstractInterface::callWithArgumentList
              ((QDBusMessage *)&local_88,param_1,1,(QDBusError *)&local_50,
               (QList<QVariant> *)&local_8c);
    if (*(int *)local_50 == 0) {
LAB_000166dc:
      QArrayData::deallocate(local_50,2,4);
    }
    else if (*(int *)local_50 != -1) {
      do {
        iVar9 = *(int *)local_50;
        bVar1 = (bool)hasExclusiveAccess(local_50);
      } while (!bVar1);
      *(int *)local_50 = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_000166dc;
    }
    iVar9 = QDBusMessage::type();
    if (iVar9 == 2) {
      QDBusMessage::arguments();
      iVar12 = *(int *)(local_80 + 0xc);
      iVar9 = *(int *)(local_80 + 8);
      QList<QVariant>::~QList((QList<QVariant> *)&local_80);
      if (iVar12 - iVar9 == 2) {
        QDBusMessage::arguments();
        iVar9 = *(int *)(local_84 + (*(int *)(local_84 + 8) + 5) * 4);
        pvVar3 = (void *)QVariant::userType();
        DataMemoryBarrier(0xf);
        if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
          QMetaObject::normalizedType((char *)&local_74);
          pvVar4 = (void *)QMetaType::registerNormalizedType
                                     (&local_74,
                                      QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>
                                      ::Destruct,
                                      QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>
                                      ::Construct,4,0x103,0);
          if (*(int *)local_74 == 0) {
LAB_00016ca4:
            QArrayData::deallocate(local_74,1,4);
          }
          else if (*(int *)local_74 != -1) {
            do {
              iVar12 = *(int *)local_74;
              bVar1 = (bool)hasExclusiveAccess(local_74);
            } while (!bVar1);
            *(int *)local_74 = iVar12 + -1;
            if (iVar12 + -1 == 0) goto LAB_00016ca4;
          }
          DataMemoryBarrier(0xf);
          QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar4;
        }
        if (pvVar3 == QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id) {
          DataMemoryBarrier(0xf);
          if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
            QMetaObject::normalizedType((char *)&local_6c);
            pvVar3 = (void *)QMetaType::registerNormalizedType
                                       (&local_6c,
                                        QtMetaTypePrivate::
                                        QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                                        QtMetaTypePrivate::
                                        QMetaTypeFunctionHelper<QDBusArgument,true>::Construct,4,
                                        0x103,0);
            if (*(int *)local_6c == 0) {
LAB_000172c0:
              QArrayData::deallocate(local_6c,1,4);
            }
            else if (*(int *)local_6c != -1) {
              do {
                iVar12 = *(int *)local_6c;
                bVar1 = (bool)hasExclusiveAccess(local_6c);
              } while (!bVar1);
              *(int *)local_6c = iVar12 + -1;
              if (iVar12 + -1 == 0) goto LAB_000172c0;
            }
            DataMemoryBarrier(0xf);
            QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar3;
          }
          pvVar3 = QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id;
          pvVar4 = (void *)QVariant::userType();
          if (pvVar4 == pvVar3) {
            pQVar7 = (QDBusArgument *)QVariant::constData();
            QDBusArgument::QDBusArgument((QDBusArgument *)&local_78,pQVar7);
          }
          else {
            QDBusArgument::QDBusArgument((QDBusArgument *)&local_70);
            iVar9 = QVariant::convert(iVar9,pvVar3);
            uVar2 = local_70;
            if (iVar9 == 0) {
              QDBusArgument::QDBusArgument((QDBusArgument *)&local_78);
            }
            else {
              local_70 = 0;
              local_78 = uVar2;
            }
            QDBusArgument::~QDBusArgument((QDBusArgument *)&local_70);
          }
          QDBusArgument::operator>>((QDBusArgument *)&local_78,&local_7c);
          QDBusArgument::~QDBusArgument((QDBusArgument *)&local_78);
        }
        else {
          iVar12 = QVariant::userType();
          if (iVar12 == 2) {
            piVar6 = (int *)QVariant::constData();
            local_7c = *piVar6;
          }
          else {
            iVar9 = QVariant::convert(iVar9,(void *)0x2);
            if (iVar9 == 0) {
              local_7c = 0;
            }
            else {
              local_7c = local_68;
            }
          }
        }
        *piVar8 = local_7c;
        QList<QVariant>::~QList((QList<QVariant> *)&local_84);
      }
    }
    QDBusError::QDBusError((QDBusError *)&local_50);
    QVariant::QVariant((QVariant *)local_60,2,(void *)0x0);
    qDBusReplyFill((QDBusMessage *)&local_88,(QDBusError *)&local_50,(QVariant *)local_60);
    iVar9 = QVariant::userType();
    if (iVar9 == 2) {
      puVar11 = (undefined4 *)QVariant::constData();
      local_40 = (undefined *)*puVar11;
    }
    else {
      iVar9 = QVariant::convert((int)local_60,(void *)0x2);
      if (iVar9 == 0) {
        local_40 = (undefined *)0x0;
      }
      else {
        local_40 = local_64;
      }
    }
    QVariant::~QVariant((QVariant *)local_60);
    QDBusMessage::~QDBusMessage((QDBusMessage *)&local_88);
    QList<QVariant>::~QList((QList<QVariant> *)&local_8c);
    this = (QDBusError *)*param_4;
    if (this != (QDBusError *)0x0) {
      QDBusError::operator=(this,(QDBusError *)&local_50);
      goto LAB_000160cc;
    }
LAB_000160d4:
    if (*(int *)local_48 == 0) {
LAB_000160e4:
      QArrayData::deallocate(local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar9 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_000160e4;
    }
    if (*(int *)local_4c != 0) {
      if (*(int *)local_4c == -1) goto switchD_00015f84_default;
      do {
        iVar9 = *(int *)local_4c;
        bVar1 = (bool)hasExclusiveAccess(local_4c);
      } while (!bVar1);
      *(int *)local_4c = iVar9 + -1;
      if (iVar9 + -1 != 0) goto switchD_00015f84_default;
    }
    QArrayData::deallocate(local_4c,2,4);
    goto switchD_00015f84_default;
  case 7:
    local_64 = (undefined *)0x35fccf80;
    local_60[0] = (QArrayData *)QString::fromLatin1_helper("GetManageTouchScreenCommands",0x1c);
    QDBusAbstractInterface::asyncCallWithArgumentList((QString *)&local_50,(QList *)param_1);
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_68);
    QDBusPendingReplyData::assign((QDBusPendingCall *)&local_68);
    if (local_68 != 0) {
      local_38 = 1;
      QDBusPendingReplyData::setMetaTypes((int)&local_68,(int *)0x1);
    }
    QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)&local_50);
    if (*(int *)local_60[0] == 0) {
LAB_00016548:
      QArrayData::deallocate(local_60[0],2,4);
    }
    else if (*(int *)local_60[0] != -1) {
      do {
        iVar9 = *(int *)local_60[0];
        bVar1 = (bool)hasExclusiveAccess(local_60[0]);
      } while (!bVar1);
      *(int *)local_60[0] = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_00016548;
    }
    QList<QVariant>::~QList((QList<QVariant> *)&local_64);
    pQVar10 = (QDBusPendingCall *)*param_4;
    if ((pQVar10 != (QDBusPendingCall *)0x0) &&
       (QDBusPendingReplyData::assign(pQVar10), *(int *)pQVar10 != 0)) {
      local_38 = 1;
      QDBusPendingReplyData::setMetaTypes((int)pQVar10,(int *)0x1);
    }
    break;
  case 8:
    local_64 = (undefined *)0x35fccf80;
    local_60[0] = (QArrayData *)QString::fromLatin1_helper("GetVideoTimingDefect",0x14);
    QDBusAbstractInterface::asyncCallWithArgumentList((QString *)&local_50,(QList *)param_1);
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_68);
    QDBusPendingReplyData::assign((QDBusPendingCall *)&local_68);
    if (local_68 != 0) {
      local_38 = 1;
      QDBusPendingReplyData::setMetaTypes((int)&local_68,(int *)0x1);
    }
    QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)&local_50);
    if (*(int *)local_60[0] == 0) {
LAB_00016468:
      QArrayData::deallocate(local_60[0],2,4);
    }
    else if (*(int *)local_60[0] != -1) {
      do {
        iVar9 = *(int *)local_60[0];
        bVar1 = (bool)hasExclusiveAccess(local_60[0]);
      } while (!bVar1);
      *(int *)local_60[0] = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_00016468;
    }
    QList<QVariant>::~QList((QList<QVariant> *)&local_64);
    pQVar10 = (QDBusPendingCall *)*param_4;
    if ((pQVar10 != (QDBusPendingCall *)0x0) &&
       (QDBusPendingReplyData::assign(pQVar10), *(int *)pQVar10 != 0)) {
      local_38 = 1;
      QDBusPendingReplyData::setMetaTypes((int)pQVar10,(int *)0x1);
    }
    break;
  case 9:
    local_6c = *(QArrayData **)param_4[1];
    local_64 = (undefined *)0x35fccf80;
    QVariant::QVariant((QVariant *)&local_50,2,&local_6c,0);
    QList<QVariant>::append((QList<QVariant> *)&local_64,(QVariant *)&local_50);
    QVariant::~QVariant((QVariant *)&local_50);
    local_50 = (QArrayData *)QString::fromLatin1_helper("SetHMIBacklight",0xf);
    QDBusAbstractInterface::asyncCallWithArgumentList((QString *)local_60,(QList *)param_1);
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_68);
    QDBusPendingReplyData::assign((QDBusPendingCall *)&local_68);
    if (local_68 != 0) {
      local_38 = 2;
      QDBusPendingReplyData::setMetaTypes((int)&local_68,(int *)0x1);
    }
    QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)local_60);
    if (*(int *)local_50 == 0) {
LAB_0001637c:
      QArrayData::deallocate(local_50,2,4);
    }
    else if (*(int *)local_50 != -1) {
      do {
        iVar9 = *(int *)local_50;
        bVar1 = (bool)hasExclusiveAccess(local_50);
      } while (!bVar1);
      *(int *)local_50 = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_0001637c;
    }
    QList<QVariant>::~QList((QList<QVariant> *)&local_64);
    pQVar10 = (QDBusPendingCall *)*param_4;
    if ((pQVar10 != (QDBusPendingCall *)0x0) &&
       (QDBusPendingReplyData::assign(pQVar10), *(int *)pQVar10 != 0)) {
      local_38 = 2;
      QDBusPendingReplyData::setMetaTypes((int)pQVar10,(int *)0x1);
    }
    break;
  case 10:
    local_68 = *(int *)param_4[1];
    local_64 = (undefined *)0x35fccf80;
    QVariant::QVariant((QVariant *)&local_50,2,&local_68,0);
    QList<QVariant>::append((QList<QVariant> *)&local_64,(QVariant *)&local_50);
    QVariant::~QVariant((QVariant *)&local_50);
    local_50 = (QArrayData *)QString::fromLatin1_helper("SetHMIDarkMode",0xe);
    QDBusAbstractInterface::asyncCallWithArgumentList((QString *)local_60,(QList *)param_1);
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_6c);
    QDBusPendingReplyData::assign((QDBusPendingCall *)&local_6c);
    if (local_6c != (QArrayData *)0x0) {
      local_38 = 2;
      QDBusPendingReplyData::setMetaTypes((int)&local_6c,(int *)0x1);
    }
    QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)local_60);
    if (*(int *)local_50 == 0) {
LAB_00016254:
      QArrayData::deallocate(local_50,2,4);
    }
    else if (*(int *)local_50 != -1) {
      do {
        iVar9 = *(int *)local_50;
        bVar1 = (bool)hasExclusiveAccess(local_50);
      } while (!bVar1);
      *(int *)local_50 = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_00016254;
    }
    QList<QVariant>::~QList((QList<QVariant> *)&local_64);
    pQVar10 = (QDBusPendingCall *)*param_4;
    if ((pQVar10 != (QDBusPendingCall *)0x0) &&
       (QDBusPendingReplyData::assign(pQVar10), *(int *)pQVar10 != 0)) {
      local_38 = 2;
      QDBusPendingReplyData::setMetaTypes((int)pQVar10,(int *)0x1);
    }
    QDBusPendingReplyData::~QDBusPendingReplyData((QDBusPendingReplyData *)&local_6c);
  default:
    goto switchD_00015f84_default;
  }
  QDBusPendingReplyData::~QDBusPendingReplyData((QDBusPendingReplyData *)&local_68);
switchD_00015f84_default:
  if (local_2c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== Destruct @ 00017780 size=64

/* WARNING: Removing unreachable block (ram,0x000177bc) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument, true>::Destruct(void*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct(void *param_1)

{
  QDBusArgument::~QDBusArgument(param_1);
  return;
}



//==== Construct @ 000177c8 size=104

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument, true>::Construct(void*, void const*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>::Construct
               (void *param_1,void *param_2)

{
  int iVar1;
  
  iVar1 = _DAT_34fbd0e8;
  if (param_2 == (void *)0x0) {
    if (param_1 != (void *)0x0) {
      QDBusArgument::QDBusArgument(param_1);
    }
  }
  else if (param_1 != (void *)0x0) {
    QDBusArgument::QDBusArgument(param_1,param_2);
  }
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== ~QByteArray @ 00017838 size=140

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QByteArray::~QByteArray() */

void __thiscall QByteArray::~QByteArray(QByteArray *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = _DAT_34fbd0e8;
  pQVar3 = *(QArrayData **)this;
  if (*(int *)pQVar3 != 0) {
    if (*(int *)pQVar3 == -1) goto LAB_00017878;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00017878;
    pQVar3 = *(QArrayData **)this;
  }
  QArrayData::deallocate(pQVar3,1,4);
LAB_00017878:
  if (iVar2 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== qt_metatype_id @ 000178cc size=240

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QMetaTypeId<QDBusArgument>::qt_metatype_id() */

void QMetaTypeId<QDBusArgument>::qt_metatype_id(void)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  QArrayData *local_20;
  int local_1c;
  
  local_1c = _DAT_34fbd0e8;
  DataMemoryBarrier(0xf);
  if (qt_metatype_id()::metatype_id != 0) goto LAB_00017908;
  QMetaObject::normalizedType((char *)&local_20);
  iVar2 = QMetaType::registerNormalizedType
                    (&local_20,
                     QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                     QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>::Construct,4,
                     0x103,0);
  if (*(int *)local_20 == 0) {
LAB_000179a8:
    QArrayData::deallocate(local_20,1,4);
  }
  else if (*(int *)local_20 != -1) {
    do {
      iVar3 = *(int *)local_20;
      bVar1 = (bool)hasExclusiveAccess(local_20);
    } while (!bVar1);
    *(int *)local_20 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000179a8;
  }
  DataMemoryBarrier(0xf);
  qt_metatype_id()::metatype_id = iVar2;
LAB_00017908:
  if (local_1c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== ~QList @ 00017a20 size=220

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QList<QVariant>::~QList() */

void __thiscall QList<QVariant>::~QList(QList<QVariant> *this)

{
  bool bVar1;
  int iVar2;
  QVariant *this_00;
  Data *pDVar3;
  Data *pDVar4;
  int iVar5;
  
  iVar2 = _DAT_34fbd0e8;
  pDVar3 = *(Data **)this;
  if (*(int *)pDVar3 != 0) {
    if (*(int *)pDVar3 == -1) goto LAB_00017ab0;
    do {
      iVar5 = *(int *)pDVar3;
      bVar1 = (bool)hasExclusiveAccess(pDVar3);
    } while (!bVar1);
    *(int *)pDVar3 = iVar5 + -1;
    if (iVar5 + -1 != 0) goto LAB_00017ab0;
    pDVar3 = *(Data **)this;
  }
  iVar5 = *(int *)(pDVar3 + 8);
  for (pDVar4 = pDVar3 + (*(int *)(pDVar3 + 0xc) + 4) * 4; pDVar3 + (iVar5 + 4) * 4 != pDVar4;
      pDVar4 = pDVar4 + -4) {
    this_00 = *(QVariant **)(pDVar4 + -4);
    if (this_00 != (QVariant *)0x0) {
      QVariant::~QVariant(this_00);
      operator_delete(this_00);
    }
  }
  QListData::dispose(pDVar3);
LAB_00017ab0:
  if (iVar2 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== detach_helper_grow @ 00017b04 size=452

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QList<QVariant>::detach_helper_grow(int, int) */

void __thiscall QList<QVariant>::detach_helper_grow(QList<QVariant> *this,int param_1,int param_2)

{
  bool bVar1;
  Data *pDVar2;
  QVariant *pQVar3;
  undefined4 *puVar4;
  undefined4 *puVar5;
  undefined4 *puVar6;
  undefined4 *puVar7;
  int iVar8;
  Data *pDVar9;
  int iVar10;
  int iVar11;
  int local_34 [2];
  int local_2c;
  
  local_2c = _DAT_34fbd0e8;
  iVar8 = *(int *)this + (*(int *)(*(int *)this + 8) + 4) * 4;
  local_34[0] = param_1;
  pDVar2 = (Data *)QListData::detach_grow((int *)this,(int)local_34);
  iVar10 = *(int *)this;
  iVar11 = local_34[0] * 4;
  puVar7 = (undefined4 *)(iVar10 + (*(int *)(iVar10 + 8) + 4) * 4);
  puVar6 = puVar7 + local_34[0];
  if (puVar7 != puVar6) {
    puVar5 = (undefined4 *)(iVar8 + -4);
    do {
      pQVar3 = operator_new(0x10);
      puVar5 = puVar5 + 1;
      QVariant::QVariant(pQVar3,(QVariant *)*puVar5);
      puVar4 = puVar7 + 1;
      *puVar7 = pQVar3;
      puVar7 = puVar4;
    } while (puVar6 != puVar4);
    iVar10 = *(int *)this;
    iVar11 = local_34[0] << 2;
    puVar7 = (undefined4 *)(iVar10 + (*(int *)(iVar10 + 8) + 4) * 4);
  }
  puVar6 = (undefined4 *)(iVar10 + (*(int *)(iVar10 + 0xc) + 4) * 4);
  if (puVar7 + local_34[0] + param_2 != puVar6) {
    puVar5 = (undefined4 *)(iVar8 + iVar11 + -4);
    puVar7 = puVar7 + local_34[0] + param_2;
    do {
      pQVar3 = operator_new(0x10);
      puVar5 = puVar5 + 1;
      QVariant::QVariant(pQVar3,(QVariant *)*puVar5);
      puVar4 = puVar7 + 1;
      *puVar7 = pQVar3;
      puVar7 = puVar4;
    } while (puVar6 != puVar4);
  }
  if (*(int *)pDVar2 != 0) {
    if (*(int *)pDVar2 == -1) goto LAB_00017c68;
    do {
      iVar11 = *(int *)pDVar2;
      bVar1 = (bool)hasExclusiveAccess(pDVar2);
    } while (!bVar1);
    *(int *)pDVar2 = iVar11 + -1;
    if (iVar11 + -1 != 0) goto LAB_00017c68;
  }
  iVar11 = *(int *)(pDVar2 + 8);
  for (pDVar9 = pDVar2 + (*(int *)(pDVar2 + 0xc) + 4) * 4; pDVar2 + (iVar11 + 4) * 4 != pDVar9;
      pDVar9 = pDVar9 + -4) {
    pQVar3 = *(QVariant **)(pDVar9 + -4);
    if (pQVar3 != (QVariant *)0x0) {
      QVariant::~QVariant(pQVar3);
      operator_delete(pQVar3);
    }
  }
  QListData::dispose(pDVar2);
LAB_00017c68:
  if (local_2c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(*(int *)this + (*(int *)(*(int *)this + 8) + 4) * 4 + local_34[0] * 4);
  }
  return;
}



//==== append @ 00017e04 size=156

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QList<QVariant>::append(QVariant const&) */

void __thiscall QList<QVariant>::append(QList<QVariant> *this,QVariant *param_1)

{
  int iVar1;
  undefined4 *puVar2;
  QVariant *this_00;
  
  iVar1 = _DAT_34fbd0e8;
  if (**(uint **)this < 2) {
    puVar2 = (undefined4 *)QListData::append();
    this_00 = operator_new(0x10);
    QVariant::QVariant(this_00,param_1);
  }
  else {
    puVar2 = (undefined4 *)detach_helper_grow(this,0x7fffffff,1);
    this_00 = operator_new(0x10);
    QVariant::QVariant(this_00,param_1);
  }
  *puVar2 = this_00;
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sgnBacklightRequest @ 00017f8c size=104

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* NSMWrapper::sgnBacklightRequest(NSMWrapper::BacklightState) */

void __thiscall NSMWrapper::sgnBacklightRequest(NSMWrapper *this,undefined4 param_2)

{
  undefined4 local_24 [2];
  void *local_1c;
  undefined4 *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_24;
  local_14 = _DAT_34fbd0e8;
  local_24[0] = param_2;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,&local_1c);
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sgnShutdownRequest @ 00018000 size=104

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* NSMWrapper::sgnShutdownRequest(unsigned int) */

void __thiscall NSMWrapper::sgnShutdownRequest(NSMWrapper *this,uint param_1)

{
  uint local_24 [2];
  void *local_1c;
  uint *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_24;
  local_14 = _DAT_34fbd0e8;
  local_24[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,1,&local_1c);
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sgnNSMSyncFinished @ 00018074 size=104

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* NSMWrapper::sgnNSMSyncFinished(bool) */

void __thiscall NSMWrapper::sgnNSMSyncFinished(NSMWrapper *this,bool param_1)

{
  undefined1 local_21 [5];
  void *local_1c;
  undefined1 *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_21;
  local_14 = _DAT_34fbd0e8;
  local_21[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,2,&local_1c);
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sgnBeginLUCRegistration @ 000180e8 size=80

/* WARNING: Removing unreachable block (ram,0x00018134) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* NSMWrapper::sgnBeginLUCRegistration() */

void __thiscall NSMWrapper::sgnBeginLUCRegistration(NSMWrapper *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,3,(void **)0x0);
  return;
}



//==== sgnMode3Active @ 00018144 size=80

/* WARNING: Removing unreachable block (ram,0x00018190) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* NSMWrapper::sgnMode3Active() */

void __thiscall NSMWrapper::sgnMode3Active(NSMWrapper *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,4,(void **)0x0);
  return;
}



//==== FUN_000181a0 @ 000181a0 size=1360

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_000181a0(NSMWrapper *param_1,int param_2,int param_3,undefined4 *param_4)

{
  bool bVar1;
  char cVar2;
  undefined4 uVar3;
  char *pcVar4;
  size_t sVar5;
  int iVar6;
  undefined4 *puVar7;
  code *pcVar8;
  uint uVar9;
  int iVar10;
  int *piVar11;
  QArrayData *local_30;
  int local_2c;
  
  local_2c = _DAT_34fbd0e8;
  if (param_2 == 0) {
    switch(param_3) {
    case 0:
      NSMWrapper::sgnBacklightRequest(param_1,*(undefined4 *)param_4[1]);
      break;
    case 1:
      NSMWrapper::sgnShutdownRequest(param_1,*(uint *)param_4[1]);
      break;
    case 2:
      NSMWrapper::sgnNSMSyncFinished(param_1,*(bool *)param_4[1]);
      break;
    case 3:
      NSMWrapper::sgnBeginLUCRegistration(param_1);
      break;
    case 4:
      NSMWrapper::sgnMode3Active(param_1);
      break;
    case 5:
      NSMWrapper::sltSessionStateChanged
                (param_1,(QString *)param_4[1],*(int *)param_4[2],*(int *)param_4[3]);
      break;
    case 6:
      uVar3 = FUN_0001bf28(param_1,*(undefined4 *)param_4[1],*(undefined4 *)param_4[2]);
      if ((undefined4 *)*param_4 != (undefined4 *)0x0) {
        *(undefined4 *)*param_4 = uVar3;
      }
      break;
    case 7:
      NSMWrapper::sltShutdownObjectRegistered(param_1,*(QDBusPendingCallWatcher **)param_4[1]);
      break;
    case 8:
      NSMWrapper::sltSessionRegistered(param_1,*(QDBusPendingCallWatcher **)param_4[1]);
      break;
    case 9:
      NSMWrapper::sltGetSessionState(param_1,*(QDBusPendingCallWatcher **)param_4[1]);
    }
    goto switchD_000181cc_default;
  }
  if (param_2 == 0xc) {
    iVar6 = QMetaTypeIdQObject<QDBusPendingCallWatcher*,8>::qt_metatype_id()::metatype_id;
    if (param_3 == 8) {
      if (*(int *)param_4[1] == 0) {
        piVar11 = (int *)*param_4;
        DataMemoryBarrier(0xf);
        if (QMetaTypeIdQObject<QDBusPendingCallWatcher*,8>::qt_metatype_id()::metatype_id == 0) {
          pcVar4 = (char *)QMetaObject::className();
          local_30 = (QArrayData *)&DAT_35fcb608;
          sVar5 = strlen(pcVar4);
          if ((_DAT_35fcb608 < 2) && (sVar5 + 2 <= (_DAT_35fcb610 & 0x7fffffff))) {
            _DAT_35fcb610 = _DAT_35fcb610 | 0x80000000;
          }
          else {
            uVar9 = _DAT_35fcb60c;
            if (_DAT_35fcb60c <= sVar5 + 1) {
              uVar9 = sVar5 + 1;
            }
            QByteArray::reallocData(&local_30,uVar9 + 1);
          }
          cVar2 = QByteArray::append((char *)&local_30);
          QByteArray::append(cVar2);
          iVar6 = QMetaType::registerNormalizedType
                            (&local_30,
                             QtMetaTypePrivate::
                             QMetaTypeFunctionHelper<QDBusPendingCallWatcher*,true>::Destruct,
                             QtMetaTypePrivate::
                             QMetaTypeFunctionHelper<QDBusPendingCallWatcher*,true>::Construct,4,
                             0x10c,(undefined *)0x3642012c);
          goto LAB_00018458;
        }
LAB_00018248:
        *piVar11 = iVar6;
        goto switchD_000181cc_default;
      }
    }
    else if (param_3 == 9) {
      if (*(int *)param_4[1] == 0) {
        piVar11 = (int *)*param_4;
        DataMemoryBarrier(0xf);
        if (QMetaTypeIdQObject<QDBusPendingCallWatcher*,8>::qt_metatype_id()::metatype_id == 0) {
          pcVar4 = (char *)QMetaObject::className();
          local_30 = (QArrayData *)&DAT_35fcb608;
          sVar5 = strlen(pcVar4);
          if ((_DAT_35fcb608 < 2) && (sVar5 + 2 <= (_DAT_35fcb610 & 0x7fffffff))) {
            _DAT_35fcb610 = _DAT_35fcb610 | 0x80000000;
          }
          else {
            uVar9 = _DAT_35fcb60c;
            if (_DAT_35fcb60c <= sVar5 + 1) {
              uVar9 = sVar5 + 1;
            }
            QByteArray::reallocData(&local_30,uVar9 + 1);
          }
          cVar2 = QByteArray::append((char *)&local_30);
          QByteArray::append(cVar2);
          iVar6 = QMetaType::registerNormalizedType
                            (&local_30,
                             QtMetaTypePrivate::
                             QMetaTypeFunctionHelper<QDBusPendingCallWatcher*,true>::Destruct,
                             QtMetaTypePrivate::
                             QMetaTypeFunctionHelper<QDBusPendingCallWatcher*,true>::Construct,4,
                             0x10c,(undefined *)0x3642012c);
          goto LAB_00018458;
        }
        goto LAB_00018248;
      }
    }
    else if ((param_3 == 7) && (*(int *)param_4[1] == 0)) {
      piVar11 = (int *)*param_4;
      DataMemoryBarrier(0xf);
      if (QMetaTypeIdQObject<QDBusPendingCallWatcher*,8>::qt_metatype_id()::metatype_id != 0)
      goto LAB_00018248;
      pcVar4 = (char *)QMetaObject::className();
      local_30 = (QArrayData *)&DAT_35fcb608;
      sVar5 = strlen(pcVar4);
      if ((_DAT_35fcb608 < 2) && (sVar5 + 2 <= (_DAT_35fcb610 & 0x7fffffff))) {
        _DAT_35fcb610 = _DAT_35fcb610 | 0x80000000;
      }
      else {
        uVar9 = _DAT_35fcb60c;
        if (_DAT_35fcb60c <= sVar5 + 1) {
          uVar9 = sVar5 + 1;
        }
        QByteArray::reallocData(&local_30,uVar9 + 1);
      }
      cVar2 = QByteArray::append((char *)&local_30);
      QByteArray::append(cVar2);
      iVar6 = QMetaType::registerNormalizedType
                        (&local_30,
                         QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusPendingCallWatcher*,true>::
                         Destruct,QtMetaTypePrivate::
                                  QMetaTypeFunctionHelper<QDBusPendingCallWatcher*,true>::Construct,
                         4,0x10c,(undefined *)0x3642012c);
LAB_00018458:
      DataMemoryBarrier(0xf);
      QMetaTypeIdQObject<QDBusPendingCallWatcher*,8>::qt_metatype_id()::metatype_id = iVar6;
      if (*(int *)local_30 == 0) {
LAB_00018474:
        QArrayData::deallocate(local_30,1,4);
      }
      else {
        if (*(int *)local_30 != -1) {
          do {
            iVar10 = *(int *)local_30;
            bVar1 = (bool)hasExclusiveAccess(local_30);
          } while (!bVar1);
          *(int *)local_30 = iVar10 + -1;
          if (iVar10 + -1 == 0) goto LAB_00018474;
        }
      }
      goto LAB_00018248;
    }
    *(undefined4 *)*param_4 = 0xffffffff;
    goto switchD_000181cc_default;
  }
  if (param_2 != 10) goto switchD_000181cc_default;
  puVar7 = (undefined4 *)param_4[1];
  param_4 = (undefined4 *)*param_4;
  if (((code *)*puVar7 == NSMWrapper::sgnBacklightRequest) && (puVar7[1] == 0)) {
    *param_4 = 0;
  }
  pcVar8 = (code *)*puVar7;
  if (pcVar8 == NSMWrapper::sgnShutdownRequest) {
    if (puVar7[1] == 0) {
      *param_4 = 1;
      pcVar8 = (code *)*puVar7;
      goto LAB_0001829c;
    }
  }
  else {
LAB_0001829c:
    if (pcVar8 == NSMWrapper::sgnNSMSyncFinished) {
      if (puVar7[1] != 0) goto switchD_000181cc_default;
      *param_4 = 2;
      pcVar8 = (code *)*puVar7;
    }
    if (pcVar8 == NSMWrapper::sgnBeginLUCRegistration) {
      if (puVar7[1] != 0) goto switchD_000181cc_default;
      *param_4 = 3;
      pcVar8 = (code *)*puVar7;
    }
  }
  if ((pcVar8 == NSMWrapper::sgnMode3Active) && (puVar7[1] == 0)) {
    *param_4 = 4;
  }
switchD_000181cc_default:
  if (local_2c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== Destruct @ 000188b0 size=60

/* WARNING: Removing unreachable block (ram,0x000188e8) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusPendingCallWatcher*, true>::Destruct(void*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusPendingCallWatcher*,true>::Destruct
               (void *param_1)

{
  return;
}



//==== Construct @ 000188f4 size=80

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusPendingCallWatcher*, true>::Construct(void*, void
   const*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusPendingCallWatcher*,true>::Construct
               (void *param_1,void *param_2)

{
  int iVar1;
  
  iVar1 = _DAT_34fbd0e8;
  if ((param_2 != (void *)0x0) && (param_1 != (void *)0x0)) {
    *(undefined4 *)param_1 = *(undefined4 *)param_2;
  }
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metatype_id @ 0001894c size=364

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QMetaTypeIdQObject<QDBusPendingCallWatcher*, 8>::qt_metatype_id() */

void QMetaTypeIdQObject<QDBusPendingCallWatcher*,8>::qt_metatype_id(void)

{
  bool bVar1;
  char cVar2;
  char *__s;
  size_t sVar3;
  int iVar4;
  uint uVar5;
  int iVar6;
  QArrayData *local_28;
  int local_24;
  
  local_24 = _DAT_34fbd0e8;
  DataMemoryBarrier(0xf);
  iVar4 = qt_metatype_id()::metatype_id;
  if (qt_metatype_id()::metatype_id != 0) goto LAB_00018984;
  __s = (char *)QMetaObject::className();
  local_28 = (QArrayData *)&DAT_35fcb608;
  sVar3 = strlen(__s);
  if ((_DAT_35fcb608 < 2) && (sVar3 + 2 <= (_DAT_35fcb610 & 0x7fffffff))) {
    _DAT_35fcb610 = _DAT_35fcb610 | 0x80000000;
  }
  else {
    uVar5 = _DAT_35fcb60c;
    if (_DAT_35fcb60c <= sVar3 + 1) {
      uVar5 = sVar3 + 1;
    }
    QByteArray::reallocData(&local_28,uVar5 + 1);
  }
  cVar2 = QByteArray::append((char *)&local_28);
  QByteArray::append(cVar2);
  iVar4 = QMetaType::registerNormalizedType
                    (&local_28,
                     QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusPendingCallWatcher*,true>::
                     Destruct,QtMetaTypePrivate::
                              QMetaTypeFunctionHelper<QDBusPendingCallWatcher*,true>::Construct,4,
                     0x10c,(undefined *)0x3642012c);
  DataMemoryBarrier(0xf);
  qt_metatype_id()::metatype_id = iVar4;
  if (*(int *)local_28 != 0) {
    if (*(int *)local_28 == -1) goto LAB_00018984;
    do {
      iVar6 = *(int *)local_28;
      bVar1 = (bool)hasExclusiveAccess(local_28);
    } while (!bVar1);
    *(int *)local_28 = iVar6 + -1;
    if (iVar6 + -1 != 0) goto LAB_00018984;
  }
  QArrayData::deallocate(local_28,1,4);
LAB_00018984:
  if (local_24 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar4);
  }
  return;
}



//==== sgnShutdownRequest @ 00018b9c size=104

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* HMILc::sgnShutdownRequest(unsigned int) */

void __thiscall HMILc::sgnShutdownRequest(HMILc *this,uint param_1)

{
  uint local_24 [2];
  void *local_1c;
  uint *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_24;
  local_14 = _DAT_34fbd0e8;
  local_24[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,&local_1c);
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sgnNSMSyncFinished @ 00018c10 size=104

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* HMILc::sgnNSMSyncFinished(bool) */

void __thiscall HMILc::sgnNSMSyncFinished(HMILc *this,bool param_1)

{
  undefined1 local_21 [5];
  void *local_1c;
  undefined1 *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_21;
  local_14 = _DAT_34fbd0e8;
  local_21[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,1,&local_1c);
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sgnBeginLUCRegistration @ 00018c84 size=80

/* WARNING: Removing unreachable block (ram,0x00018cd0) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* HMILc::sgnBeginLUCRegistration() */

void __thiscall HMILc::sgnBeginLUCRegistration(HMILc *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,2,(void **)0x0);
  return;
}



//==== sgnBlackPanelRequest @ 00018ce0 size=104

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* HMILc::sgnBlackPanelRequest(bool) */

void __thiscall HMILc::sgnBlackPanelRequest(HMILc *this,bool param_1)

{
  undefined1 local_21 [5];
  void *local_1c;
  undefined1 *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_21;
  local_14 = _DAT_34fbd0e8;
  local_21[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,3,&local_1c);
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sgnMode3Active @ 00018d54 size=80

/* WARNING: Removing unreachable block (ram,0x00018da0) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* HMILc::sgnMode3Active() */

void __thiscall HMILc::sgnMode3Active(HMILc *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,4,(void **)0x0);
  return;
}



//==== FUN_00018db0 @ 00018db0 size=676

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_00018db0(HMILc *param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  undefined4 *puVar2;
  code *pcVar3;
  
  iVar1 = _DAT_34fbd0e8;
  if (param_2 == 0) {
    switch(param_3) {
    case 0:
      HMILc::sgnShutdownRequest(param_1,*(uint *)param_4[1]);
      return;
    case 1:
      HMILc::sgnNSMSyncFinished(param_1,*(bool *)param_4[1]);
      return;
    case 2:
      HMILc::sgnBeginLUCRegistration(param_1);
      return;
    case 3:
      HMILc::sgnBlackPanelRequest(param_1,*(bool *)param_4[1]);
      return;
    case 4:
      HMILc::sgnMode3Active(param_1);
      return;
    case 5:
      HMILc::sltBacklightRequest(param_1,*(undefined4 *)param_4[1]);
      return;
    case 6:
      HMILc::sltBacklightInformRequest(param_1,*(undefined4 *)param_4[1]);
      return;
    case 7:
      HMILc::sltConfirmShutdownRequest(param_1,*(uint *)param_4[1]);
      return;
    case 8:
      HMILc::sltShutdownRequest(param_1,*(uint *)param_4[1]);
      return;
    case 9:
      HMILc::sltMode3Active(param_1);
      return;
    }
    goto switchD_00018ddc_default;
  }
  if (param_2 != 10) goto switchD_00018ddc_default;
  puVar2 = (undefined4 *)param_4[1];
  param_4 = (undefined4 *)*param_4;
  if (((code *)*puVar2 == HMILc::sgnShutdownRequest) && (puVar2[1] == 0)) {
    *param_4 = 0;
  }
  pcVar3 = (code *)*puVar2;
  if (pcVar3 == HMILc::sgnNSMSyncFinished) {
    if (puVar2[1] == 0) {
      *param_4 = 1;
      pcVar3 = (code *)*puVar2;
      goto LAB_00018e44;
    }
  }
  else {
LAB_00018e44:
    if (pcVar3 == HMILc::sgnBeginLUCRegistration) {
      if (puVar2[1] != 0) goto switchD_00018ddc_default;
      *param_4 = 2;
      pcVar3 = (code *)*puVar2;
    }
    if (pcVar3 == HMILc::sgnBlackPanelRequest) {
      if (puVar2[1] != 0) goto switchD_00018ddc_default;
      *param_4 = 3;
      pcVar3 = (code *)*puVar2;
    }
  }
  if ((pcVar3 == HMILc::sgnMode3Active) && (puVar2[1] == 0)) {
    *param_4 = 4;
  }
switchD_00018ddc_default:
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sgnNotifyDisplayDefect @ 00019234 size=104

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* CDisplayManagerWrapper::sgnNotifyDisplayDefect(bool) */

void __thiscall
CDisplayManagerWrapper::sgnNotifyDisplayDefect(CDisplayManagerWrapper *this,bool param_1)

{
  undefined1 local_21 [5];
  void *local_1c;
  undefined1 *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_21;
  local_14 = _DAT_34fbd0e8;
  local_21[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,&local_1c);
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_000192a8 @ 000192a8 size=208

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_000192a8(CDisplayManagerWrapper *param_1,int param_2,int param_3,undefined4 *param_4)

{
  int iVar1;
  
  iVar1 = _DAT_34fbd0e8;
  if (param_2 == 0) {
    if (param_3 == 0) {
      CDisplayManagerWrapper::sgnNotifyDisplayDefect(param_1,*(bool *)param_4[1]);
      return;
    }
    if (param_3 == 1) {
      CDisplayManagerWrapper::sltNotifyDisplayDefect(param_1,*(int *)param_4[1]);
      return;
    }
  }
  else if (param_2 == 10) {
    if ((*(code **)param_4[1] == CDisplayManagerWrapper::sgnNotifyDisplayDefect) &&
       (((undefined4 *)param_4[1])[1] == 0)) {
      *(undefined4 *)*param_4 = 0;
    }
  }
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sgnBlackPanelRequest @ 00019548 size=116

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* CBlackPanel::sgnBlackPanelRequest(bool, bool) */

void __thiscall CBlackPanel::sgnBlackPanelRequest(CBlackPanel *this,bool param_1,bool param_2)

{
  undefined1 local_22;
  undefined1 local_21;
  void *local_20;
  undefined1 *local_1c;
  undefined1 *local_18;
  int local_14;
  
  local_20 = (void *)0x0;
  local_1c = &local_21;
  local_14 = _DAT_34fbd0e8;
  local_18 = &local_22;
  local_22 = param_2;
  local_21 = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,&local_20);
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sgnBacklightRequest @ 000195c8 size=104

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* CBlackPanel::sgnBacklightRequest(NSMWrapper::BacklightState) */

void __thiscall CBlackPanel::sgnBacklightRequest(CBlackPanel *this,undefined4 param_2)

{
  undefined4 local_24 [2];
  void *local_1c;
  undefined4 *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_24;
  local_14 = _DAT_34fbd0e8;
  local_24[0] = param_2;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,1,&local_1c);
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_0001963c @ 0001963c size=672

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0001963c(CBlackPanel *param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  bool bVar1;
  QTextStream *this;
  char *pcVar2;
  undefined4 *puVar3;
  int iVar4;
  QTextStream *local_38;
  QArrayData *local_34;
  undefined4 local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  char *local_20;
  int local_1c;
  int local_14;
  
  iVar4 = _DAT_34fbd0e8;
  local_14 = _DAT_34fbd0e8;
  if (param_2 == 0) {
    switch(param_3) {
    case 0:
      CBlackPanel::sgnBlackPanelRequest(param_1,*(bool *)param_4[1],*(bool *)param_4[2]);
      return;
    case 1:
      CBlackPanel::sgnBacklightRequest(param_1,*(undefined4 *)param_4[1]);
      return;
    case 2:
      CBlackPanel::sltSetDisplayManagerRequest(param_1,*(bool *)param_4[1]);
      return;
    case 3:
      goto LAB_00014f20;
    default:
      goto switchD_00019668_default;
    }
  }
  if (param_2 == 10) {
    puVar3 = (undefined4 *)param_4[1];
    param_4 = (undefined4 *)*param_4;
    if (((code *)*puVar3 == CBlackPanel::sgnBlackPanelRequest) && (puVar3[1] == 0)) {
      *param_4 = 0;
    }
    if (((code *)*puVar3 == CBlackPanel::sgnBacklightRequest) && (puVar3[1] == 0)) {
      *param_4 = 1;
    }
  }
switchD_00019668_default:
  if (iVar4 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
LAB_00014f20:
  local_1c = _DAT_34fbd0e8;
  local_20 = "default";
  local_2c = 0;
  local_30 = 2;
  local_28 = 0;
  local_24 = 0;
  QMessageLogger::debug();
  this = local_38;
  QString::fromUtf8_helper((char *)&local_34,0x251f0);
  QTextStream::operator<<(this,(QString *)&local_34);
  if (*(int *)local_34 != 0) {
    if (*(int *)local_34 == -1) goto LAB_00014fb8;
    do {
      iVar4 = *(int *)local_34;
      bVar1 = (bool)hasExclusiveAccess(local_34);
    } while (!bVar1);
    *(int *)local_34 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00014fb8;
  }
  QArrayData::deallocate(local_34,2,4);
LAB_00014fb8:
  if (local_38[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_38,' ');
  }
  pcVar2 = "true";
  if (param_1[0x37] == (CBlackPanel)0x0) {
    pcVar2 = "false";
  }
  QTextStream::operator<<(local_38,pcVar2);
  if (local_38[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_38,' ');
  }
  QDebug::~QDebug((QDebug *)&local_38);
  if (param_1[0x37] == (CBlackPanel)0x0) {
    param_1[0x37] = (CBlackPanel)0x1;
    FUN_00014964(param_1);
  }
  if (local_1c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== ~CBlackPanel @ 000198fc size=124

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* CBlackPanel::~CBlackPanel() */

void __thiscall CBlackPanel::~CBlackPanel(CBlackPanel *this)

{
  int iVar1;
  
  iVar1 = _DAT_34fbd0e8;
  *(undefined ***)this = &PTR_DAT_000326e8;
  *(undefined ***)(this + 8) = &PTR__CBlackPanel_00032724;
  QTimer::~QTimer((QTimer *)(this + 0x38));
  CDisplayManagerWrapper::~CDisplayManagerWrapper((CDisplayManagerWrapper *)(this + 0x20));
  uifwk::zones::ZoneMonitor::~ZoneMonitor((ZoneMonitor *)(this + 8));
  QObject::~QObject((QObject *)this);
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~CBlackPanel @ 00019984 size=8

/* non-virtual thunk to CBlackPanel::~CBlackPanel() */

void __thiscall CBlackPanel::~CBlackPanel(CBlackPanel *this)

{
  ~CBlackPanel(this + -8);
  return;
}



//==== ~CBlackPanel @ 0001998c size=132

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* CBlackPanel::~CBlackPanel() */

void __thiscall CBlackPanel::~CBlackPanel(CBlackPanel *this)

{
  int iVar1;
  
  iVar1 = _DAT_34fbd0e8;
  *(undefined ***)this = &PTR_DAT_000326e8;
  *(undefined ***)(this + 8) = &PTR__CBlackPanel_00032724;
  QTimer::~QTimer((QTimer *)(this + 0x38));
  CDisplayManagerWrapper::~CDisplayManagerWrapper((CDisplayManagerWrapper *)(this + 0x20));
  uifwk::zones::ZoneMonitor::~ZoneMonitor((ZoneMonitor *)(this + 8));
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~CBlackPanel @ 00019a1c size=8

/* non-virtual thunk to CBlackPanel::~CBlackPanel() */

void __thiscall CBlackPanel::~CBlackPanel(CBlackPanel *this)

{
  ~CBlackPanel(this + -8);
  return;
}



//==== FUN_00019a24 @ 00019a24 size=88

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_00019a24(QDBusAbstractInterface *param_1)

{
  int iVar1;
  
  iVar1 = _DAT_34fbd0e8;
  *(undefined ***)param_1 = &PTR_DAT_00032558;
  QDBusAbstractInterface::~QDBusAbstractInterface(param_1);
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== FUN_00019ae0 @ 00019ae0 size=104

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_00019ae0(QDBusAbstractInterface *param_1,QString *param_2,QString *param_3,
                 QDBusConnection *param_4,QObject *param_5)

{
  int iVar1;
  bool bVar2;
  
  iVar1 = _DAT_34fbd0e8;
  QDBusAbstractInterface::QDBusAbstractInterface
            (param_1,param_2,param_3,"com.contiautomotive.BacklightControl",param_4,param_5);
  bVar2 = iVar1 != _DAT_34fbd0e8;
  *(undefined ***)param_1 = &PTR_DAT_00032558;
  if (bVar2) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== sltShutdownObjectRegistered @ 00019b58 size=1868

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* NSMWrapper::sltShutdownObjectRegistered(QDBusPendingCallWatcher*) */

void __thiscall
NSMWrapper::sltShutdownObjectRegistered(NSMWrapper *this,QDBusPendingCallWatcher *param_1)

{
  bool bVar1;
  QTextStream *pQVar2;
  undefined4 uVar3;
  int iVar4;
  void *pvVar5;
  void *pvVar6;
  QDBusArgument *pQVar7;
  int *piVar8;
  int local_a0;
  QTextStream *local_9c;
  QDebug aQStack_98 [4];
  QTextStream *local_94;
  QTextStream *local_90;
  QArrayData *local_8c;
  QArrayData *local_88;
  int local_84;
  undefined4 local_80;
  QArrayData *local_7c;
  undefined4 local_78;
  QArrayData *local_74;
  int local_70;
  QArrayData *local_6c;
  QTextStream *local_68 [5];
  QArrayData *local_54;
  QArrayData *local_50;
  QArrayData *local_4c;
  undefined4 local_44;
  QDBusPendingCallWatcher *local_40;
  QDBusPendingCallWatcher *local_3c;
  QDBusPendingCallWatcher *local_38;
  char *local_34;
  undefined4 local_30;
  int local_2c;
  
  local_2c = _DAT_34fbd0e8;
  if (param_1 != (QDBusPendingCallWatcher *)0x0) {
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_a0);
    QDBusPendingReplyData::assign((QDBusPendingCall *)&local_a0);
    if (local_a0 != 0) {
      local_30 = 2;
      QDBusPendingReplyData::setMetaTypes((int)&local_a0,(int *)0x1);
    }
    iVar4 = QDBusPendingCall::isError();
    if (iVar4 == 0) {
      local_40 = (QDBusPendingCallWatcher *)QDBusPendingCall::isValid();
      if (local_40 == (QDBusPendingCallWatcher *)0x0) {
        local_34 = "default";
        local_44 = 2;
        local_3c = local_40;
        local_38 = local_40;
        QMessageLogger::critical();
        pQVar2 = local_90;
        QString::fromUtf8_helper((char *)&local_6c,0x26514);
        QTextStream::operator<<(pQVar2,(QString *)&local_6c);
        if (*(int *)local_6c == 0) {
LAB_00019f88:
          QArrayData::deallocate(local_6c,2,4);
        }
        else if (*(int *)local_6c != -1) {
          do {
            iVar4 = *(int *)local_6c;
            bVar1 = (bool)hasExclusiveAccess(local_6c);
          } while (!bVar1);
          *(int *)local_6c = iVar4 + -1;
          if (iVar4 + -1 == 0) goto LAB_00019f88;
        }
        if (local_90[0x14] != (QTextStream)0x0) {
          QTextStream::operator<<(local_90,' ');
        }
        QDebug::~QDebug((QDebug *)&local_90);
      }
      else {
        local_34 = "default";
        local_44 = 2;
        local_40 = (QDBusPendingCallWatcher *)0x0;
        local_3c = (QDBusPendingCallWatcher *)0x0;
        local_38 = (QDBusPendingCallWatcher *)0x0;
        QMessageLogger::debug();
        pQVar2 = local_94;
        QString::fromUtf8_helper((char *)&local_88,0x264a0);
        QTextStream::operator<<(pQVar2,(QString *)&local_88);
        if (*(int *)local_88 == 0) {
LAB_00019f9c:
          QArrayData::deallocate(local_88,2,4);
        }
        else if (*(int *)local_88 != -1) {
          do {
            iVar4 = *(int *)local_88;
            bVar1 = (bool)hasExclusiveAccess(local_88);
          } while (!bVar1);
          *(int *)local_88 = iVar4 + -1;
          if (iVar4 + -1 == 0) goto LAB_00019f9c;
        }
        if (local_94[0x14] != (QTextStream)0x0) {
          QTextStream::operator<<(local_94,' ');
        }
        QDBusPendingReplyData::argumentAt((int)local_68);
        pvVar5 = (void *)QVariant::userType();
        DataMemoryBarrier(0xf);
        if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
          QMetaObject::normalizedType((char *)&local_7c);
          pvVar6 = (void *)QMetaType::registerNormalizedType
                                     (&local_7c,
                                      QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>
                                      ::Destruct,
                                      QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>
                                      ::Construct,4,0x103,0);
          if (*(int *)local_7c == 0) {
LAB_0001a1bc:
            QArrayData::deallocate(local_7c,1,4);
          }
          else if (*(int *)local_7c != -1) {
            do {
              iVar4 = *(int *)local_7c;
              bVar1 = (bool)hasExclusiveAccess(local_7c);
            } while (!bVar1);
            *(int *)local_7c = iVar4 + -1;
            if (iVar4 + -1 == 0) goto LAB_0001a1bc;
          }
          DataMemoryBarrier(0xf);
          QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar6;
        }
        if (pvVar5 == QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id) {
          DataMemoryBarrier(0xf);
          if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
            QMetaObject::normalizedType((char *)&local_74);
            pvVar5 = (void *)QMetaType::registerNormalizedType
                                       (&local_74,
                                        QtMetaTypePrivate::
                                        QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                                        QtMetaTypePrivate::
                                        QMetaTypeFunctionHelper<QDBusArgument,true>::Construct,4,
                                        0x103,0);
            if (*(int *)local_74 == 0) {
LAB_0001a220:
              QArrayData::deallocate(local_74,1,4);
            }
            else if (*(int *)local_74 != -1) {
              do {
                iVar4 = *(int *)local_74;
                bVar1 = (bool)hasExclusiveAccess(local_74);
              } while (!bVar1);
              *(int *)local_74 = iVar4 + -1;
              if (iVar4 + -1 == 0) goto LAB_0001a220;
            }
            DataMemoryBarrier(0xf);
            QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar5;
          }
          else {
          }
          pvVar5 = QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id;
          pvVar6 = (void *)QVariant::userType();
          if (pvVar6 == pvVar5) {
            pQVar7 = (QDBusArgument *)QVariant::constData();
            QDBusArgument::QDBusArgument((QDBusArgument *)&local_80,pQVar7);
          }
          else {
            QDBusArgument::QDBusArgument((QDBusArgument *)&local_78);
            iVar4 = QVariant::convert((int)local_68,pvVar5);
            uVar3 = local_78;
            if (iVar4 == 0) {
              QDBusArgument::QDBusArgument((QDBusArgument *)&local_80);
            }
            else {
              local_78 = 0;
              local_80 = uVar3;
            }
            QDBusArgument::~QDBusArgument((QDBusArgument *)&local_78);
          }
          QDBusArgument::operator>>((QDBusArgument *)&local_80,&local_84);
          QDBusArgument::~QDBusArgument((QDBusArgument *)&local_80);
          iVar4 = local_84;
        }
        else {
          iVar4 = QVariant::userType();
          if (iVar4 == 2) {
            piVar8 = (int *)QVariant::constData();
            iVar4 = *piVar8;
          }
          else {
            iVar4 = QVariant::convert((int)local_68,(void *)0x2);
            if (iVar4 == 0) {
              iVar4 = 0;
            }
            else {
              iVar4 = local_70;
            }
          }
        }
        QVariant::~QVariant((QVariant *)local_68);
        QTextStream::operator<<(local_94,iVar4);
        if (local_94[0x14] != (QTextStream)0x0) {
          QTextStream::operator<<(local_94,' ');
        }
        QDebug::~QDebug((QDebug *)&local_94);
      }
    }
    else {
      local_34 = "default";
      local_44 = 2;
      local_40 = (QDBusPendingCallWatcher *)0x0;
      local_3c = (QDBusPendingCallWatcher *)0x0;
      local_38 = (QDBusPendingCallWatcher *)0x0;
      QMessageLogger::critical();
      pQVar2 = local_9c;
      QString::fromUtf8_helper((char *)&local_8c,0x26444);
      QTextStream::operator<<(pQVar2,(QString *)&local_8c);
      if (*(int *)local_8c == 0) {
LAB_00019c38:
        QArrayData::deallocate(local_8c,2,4);
      }
      else if (*(int *)local_8c != -1) {
        do {
          iVar4 = *(int *)local_8c;
          bVar1 = (bool)hasExclusiveAccess(local_8c);
        } while (!bVar1);
        *(int *)local_8c = iVar4 + -1;
        if (iVar4 + -1 == 0) goto LAB_00019c38;
      }
      if (local_9c[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_9c,' ');
      }
      *(int *)(local_9c + 0xc) = *(int *)(local_9c + 0xc) + 1;
      QDBusPendingCall::error();
      operator<<(aQStack_98,(QDebug *)local_68,&local_54);
      QDebug::~QDebug(aQStack_98);
      if (*(int *)local_4c == 0) {
LAB_00019ca8:
        QArrayData::deallocate(local_4c,2,4);
      }
      else if (*(int *)local_4c != -1) {
        do {
          iVar4 = *(int *)local_4c;
          bVar1 = (bool)hasExclusiveAccess(local_4c);
        } while (!bVar1);
        *(int *)local_4c = iVar4 + -1;
        if (iVar4 + -1 == 0) goto LAB_00019ca8;
      }
      if (*(int *)local_50 == 0) {
LAB_00019cc4:
        QArrayData::deallocate(local_50,2,4);
      }
      else if (*(int *)local_50 != -1) {
        do {
          iVar4 = *(int *)local_50;
          bVar1 = (bool)hasExclusiveAccess(local_50);
        } while (!bVar1);
        *(int *)local_50 = iVar4 + -1;
        if (iVar4 + -1 == 0) goto LAB_00019cc4;
      }
      QDebug::~QDebug((QDebug *)local_68);
      QDebug::~QDebug((QDebug *)&local_9c);
    }
    QObject::deleteLater();
    QDBusPendingReplyData::~QDBusPendingReplyData((QDBusPendingReplyData *)&local_a0);
    goto LAB_00019cf0;
  }
  local_34 = "default";
  local_44 = 2;
  local_40 = param_1;
  local_3c = param_1;
  local_38 = param_1;
  QMessageLogger::critical();
  pQVar2 = local_68[0];
  QString::fromUtf8_helper((char *)&local_54,0x26568);
  QTextStream::operator<<(pQVar2,(QString *)&local_54);
  if (*(int *)local_54 == 0) {
LAB_0001a024:
    QArrayData::deallocate(local_54,2,4);
  }
  else if (*(int *)local_54 != -1) {
    do {
      iVar4 = *(int *)local_54;
      bVar1 = (bool)hasExclusiveAccess(local_54);
    } while (!bVar1);
    *(int *)local_54 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_0001a024;
  }
  if (local_68[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_68[0],' ');
  }
  QDebug::~QDebug((QDebug *)local_68);
LAB_00019cf0:
  if (local_2c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sltGetSessionState @ 0001a3a0 size=6236

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* NSMWrapper::sltGetSessionState(QDBusPendingCallWatcher*) */

void __thiscall NSMWrapper::sltGetSessionState(NSMWrapper *this,QDBusPendingCallWatcher *param_1)

{
  bool bVar1;
  QTextStream *pQVar2;
  undefined4 uVar3;
  int iVar4;
  void *pvVar5;
  void *pvVar6;
  int *piVar7;
  QDBusArgument *pQVar8;
  QVariant *local_190;
  int local_184;
  QTextStream *local_180;
  QDebug aQStack_17c [4];
  QTextStream *local_178;
  QTextStream *local_174;
  QTextStream *local_170;
  QTextStream *local_16c;
  QTextStream *local_168;
  QTextStream *local_164;
  QTextStream *local_160;
  QArrayData *local_15c;
  int local_158;
  undefined4 local_154;
  QArrayData *local_150;
  undefined4 local_14c;
  QArrayData *local_148;
  int local_144;
  QArrayData *local_140;
  int local_13c;
  undefined4 local_138;
  QArrayData *local_134;
  undefined4 local_130;
  QArrayData *local_12c;
  int local_128;
  int local_124;
  undefined4 local_120;
  QArrayData *local_11c;
  undefined4 local_118;
  QArrayData *local_114;
  int local_110;
  QArrayData *local_10c;
  int local_108;
  undefined4 local_104;
  QArrayData *local_100;
  undefined4 local_fc;
  QArrayData *local_f8;
  int local_f4;
  QArrayData *local_f0;
  QArrayData *local_ec;
  QArrayData *local_e8;
  int local_e4;
  undefined4 local_e0;
  QArrayData *local_dc;
  undefined4 local_d8;
  QArrayData *local_d4;
  int local_d0;
  QArrayData *local_cc;
  QArrayData *local_c8;
  int local_c4;
  undefined4 local_c0;
  QArrayData *local_bc;
  undefined4 local_b8;
  QArrayData *local_b4;
  int local_b0;
  QArrayData *local_ac;
  QVariant aQStack_a8 [16];
  QVariant aQStack_98 [16];
  QVariant aQStack_88 [16];
  QVariant aQStack_78 [16];
  QTextStream *local_68 [4];
  QArrayData *local_58;
  QArrayData *local_54;
  QArrayData *local_50;
  undefined4 local_48;
  QDBusPendingCallWatcher *local_44;
  QDBusPendingCallWatcher *local_40;
  QDBusPendingCallWatcher *local_3c;
  char *local_38;
  undefined4 local_34;
  undefined4 local_30;
  int local_2c;
  
  local_2c = _DAT_34fbd0e8;
  if (param_1 != (QDBusPendingCallWatcher *)0x0) {
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_184);
    QDBusPendingReplyData::assign((QDBusPendingCall *)&local_184);
    if (local_184 != 0) {
      local_34 = 2;
      local_30 = 2;
      QDBusPendingReplyData::setMetaTypes((int)&local_184,(int *)0x2);
    }
    iVar4 = QDBusPendingCall::isError();
    if (iVar4 == 0) {
      local_44 = (QDBusPendingCallWatcher *)QDBusPendingCall::isValid();
      if (local_44 == (QDBusPendingCallWatcher *)0x0) {
        local_38 = "default";
        local_48 = 2;
        local_40 = local_44;
        local_3c = local_44;
        QMessageLogger::critical();
        pQVar2 = local_160;
        QString::fromUtf8_helper((char *)&local_ac,0x26848);
        QTextStream::operator<<(pQVar2,(QString *)&local_ac);
        if (*(int *)local_ac == 0) {
LAB_0001a9ec:
          QArrayData::deallocate(local_ac,2,4);
        }
        else if (*(int *)local_ac != -1) {
          do {
            iVar4 = *(int *)local_ac;
            bVar1 = (bool)hasExclusiveAccess(local_ac);
          } while (!bVar1);
          *(int *)local_ac = iVar4 + -1;
          if (iVar4 + -1 == 0) goto LAB_0001a9ec;
        }
        if (local_160[0x14] != (QTextStream)0x0) {
          QTextStream::operator<<(local_160,' ');
        }
        QDebug::~QDebug((QDebug *)&local_160);
      }
      else {
        QDBusPendingReplyData::argumentAt((int)aQStack_a8);
        pvVar5 = (void *)QVariant::userType();
        DataMemoryBarrier(0xf);
        if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
          QMetaObject::normalizedType((char *)&local_150);
          pvVar6 = (void *)QMetaType::registerNormalizedType
                                     (&local_150,
                                      QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>
                                      ::Destruct,
                                      QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>
                                      ::Construct,4,0x103,0);
          if (*(int *)local_150 == 0) {
LAB_0001aec0:
            QArrayData::deallocate(local_150,1,4);
          }
          else if (*(int *)local_150 != -1) {
            do {
              iVar4 = *(int *)local_150;
              bVar1 = (bool)hasExclusiveAccess(local_150);
            } while (!bVar1);
            *(int *)local_150 = iVar4 + -1;
            if (iVar4 + -1 == 0) goto LAB_0001aec0;
          }
          DataMemoryBarrier(0xf);
          QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar6;
        }
        if (pvVar5 == QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id) {
          DataMemoryBarrier(0xf);
          if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
            QMetaObject::normalizedType((char *)&local_148);
            pvVar5 = (void *)QMetaType::registerNormalizedType
                                       (&local_148,
                                        QtMetaTypePrivate::
                                        QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                                        QtMetaTypePrivate::
                                        QMetaTypeFunctionHelper<QDBusArgument,true>::Construct,4,
                                        0x103,0);
            if (*(int *)local_148 == 0) {
LAB_0001af4c:
              QArrayData::deallocate(local_148,1,4);
            }
            else if (*(int *)local_148 != -1) {
              do {
                iVar4 = *(int *)local_148;
                bVar1 = (bool)hasExclusiveAccess(local_148);
              } while (!bVar1);
              *(int *)local_148 = iVar4 + -1;
              if (iVar4 + -1 == 0) goto LAB_0001af4c;
            }
            DataMemoryBarrier(0xf);
            QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar5;
          }
          pvVar5 = QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id;
          pvVar6 = (void *)QVariant::userType();
          if (pvVar6 == pvVar5) {
            pQVar8 = (QDBusArgument *)QVariant::constData();
            QDBusArgument::QDBusArgument((QDBusArgument *)&local_154,pQVar8);
          }
          else {
            QDBusArgument::QDBusArgument((QDBusArgument *)&local_14c);
            iVar4 = QVariant::convert((int)aQStack_a8,pvVar5);
            uVar3 = local_14c;
            if (iVar4 == 0) {
              QDBusArgument::QDBusArgument((QDBusArgument *)&local_154);
            }
            else {
              local_14c = 0;
              local_154 = uVar3;
            }
            QDBusArgument::~QDBusArgument((QDBusArgument *)&local_14c);
          }
          QDBusArgument::operator>>((QDBusArgument *)&local_154,&local_158);
          QDBusArgument::~QDBusArgument((QDBusArgument *)&local_154);
          iVar4 = local_158;
        }
        else {
          iVar4 = QVariant::userType();
          if (iVar4 == 2) {
            piVar7 = (int *)QVariant::constData();
            iVar4 = *piVar7;
          }
          else {
            iVar4 = QVariant::convert((int)aQStack_a8,(void *)0x2);
            if (iVar4 == 0) {
              iVar4 = 0;
            }
            else {
              iVar4 = local_144;
            }
          }
        }
        QVariant::~QVariant(aQStack_a8);
        if (iVar4 == 1) {
          local_44 = (QDBusPendingCallWatcher *)(uint)(byte)this[0x14];
          if (local_44 == (QDBusPendingCallWatcher *)0x0) {
            local_38 = "default";
            local_48 = 2;
            local_40 = local_44;
            local_3c = local_44;
            QMessageLogger::debug();
            pQVar2 = local_178;
            QString::fromUtf8_helper((char *)&local_140,0x265f0);
            QTextStream::operator<<(pQVar2,(QString *)&local_140);
            if (*(int *)local_140 == 0) {
LAB_0001aee8:
              QArrayData::deallocate(local_140,2,4);
            }
            else if (*(int *)local_140 != -1) {
              do {
                iVar4 = *(int *)local_140;
                bVar1 = (bool)hasExclusiveAccess(local_140);
              } while (!bVar1);
              *(int *)local_140 = iVar4 + -1;
              if (iVar4 + -1 == 0) goto LAB_0001aee8;
            }
            if (local_178[0x14] != (QTextStream)0x0) {
              QTextStream::operator<<(local_178,' ');
            }
            QDBusPendingReplyData::argumentAt((int)aQStack_98);
            pvVar5 = (void *)QVariant::userType();
            DataMemoryBarrier(0xf);
            if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
              QMetaObject::normalizedType((char *)&local_134);
              pvVar6 = (void *)QMetaType::registerNormalizedType
                                         (&local_134,
                                          QtMetaTypePrivate::
                                          QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                                          QtMetaTypePrivate::
                                          QMetaTypeFunctionHelper<QDBusArgument,true>::Construct,4,
                                          0x103,0);
              if (*(int *)local_134 == 0) {
LAB_0001b43c:
                QArrayData::deallocate(local_134,1,4);
              }
              else if (*(int *)local_134 != -1) {
                do {
                  iVar4 = *(int *)local_134;
                  bVar1 = (bool)hasExclusiveAccess(local_134);
                } while (!bVar1);
                *(int *)local_134 = iVar4 + -1;
                if (iVar4 + -1 == 0) goto LAB_0001b43c;
              }
              DataMemoryBarrier(0xf);
              QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar6;
            }
            if (pvVar5 == QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id) {
              DataMemoryBarrier(0xf);
              if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
                QMetaObject::normalizedType((char *)&local_12c);
                pvVar5 = (void *)QMetaType::registerNormalizedType
                                           (&local_12c,
                                            QtMetaTypePrivate::
                                            QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                                            QtMetaTypePrivate::
                                            QMetaTypeFunctionHelper<QDBusArgument,true>::Construct,4
                                            ,0x103,0);
                if (*(int *)local_12c == 0) {
LAB_0001ba08:
                  QArrayData::deallocate(local_12c,1,4);
                }
                else if (*(int *)local_12c != -1) {
                  do {
                    iVar4 = *(int *)local_12c;
                    bVar1 = (bool)hasExclusiveAccess(local_12c);
                  } while (!bVar1);
                  *(int *)local_12c = iVar4 + -1;
                  if (iVar4 + -1 == 0) goto LAB_0001ba08;
                }
                DataMemoryBarrier(0xf);
                QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar5;
              }
              pvVar5 = QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id;
              pvVar6 = (void *)QVariant::userType();
              if (pvVar6 == pvVar5) {
                pQVar8 = (QDBusArgument *)QVariant::constData();
                QDBusArgument::QDBusArgument((QDBusArgument *)&local_138,pQVar8);
              }
              else {
                QDBusArgument::QDBusArgument((QDBusArgument *)&local_130);
                iVar4 = QVariant::convert((int)aQStack_98,pvVar5);
                uVar3 = local_130;
                if (iVar4 == 0) {
                  QDBusArgument::QDBusArgument((QDBusArgument *)&local_138);
                }
                else {
                  local_130 = 0;
                  local_138 = uVar3;
                }
                QDBusArgument::~QDBusArgument((QDBusArgument *)&local_130);
              }
              QDBusArgument::operator>>((QDBusArgument *)&local_138,&local_13c);
              QDBusArgument::~QDBusArgument((QDBusArgument *)&local_138);
              iVar4 = local_13c;
            }
            else {
              iVar4 = QVariant::userType();
              if (iVar4 == 2) {
                piVar7 = (int *)QVariant::constData();
                iVar4 = *piVar7;
              }
              else {
                iVar4 = QVariant::convert((int)aQStack_98,(void *)0x2);
                if (iVar4 == 0) {
                  iVar4 = 0;
                }
                else {
                  iVar4 = local_128;
                }
              }
            }
            QVariant::~QVariant(aQStack_98);
            QTextStream::operator<<(local_178,iVar4);
            if (local_178[0x14] != (QTextStream)0x0) {
              QTextStream::operator<<(local_178,' ');
            }
            QDebug::~QDebug((QDebug *)&local_178);
            QDBusPendingReplyData::argumentAt((int)aQStack_88);
            pvVar5 = (void *)QVariant::userType();
            DataMemoryBarrier(0xf);
            if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
              QMetaObject::normalizedType((char *)&local_11c);
              pvVar6 = (void *)QMetaType::registerNormalizedType
                                         (&local_11c,
                                          QtMetaTypePrivate::
                                          QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                                          QtMetaTypePrivate::
                                          QMetaTypeFunctionHelper<QDBusArgument,true>::Construct,4,
                                          0x103,0);
              if (*(int *)local_11c == 0) {
LAB_0001b3bc:
                QArrayData::deallocate(local_11c,1,4);
              }
              else if (*(int *)local_11c != -1) {
                do {
                  iVar4 = *(int *)local_11c;
                  bVar1 = (bool)hasExclusiveAccess(local_11c);
                } while (!bVar1);
                *(int *)local_11c = iVar4 + -1;
                if (iVar4 + -1 == 0) goto LAB_0001b3bc;
              }
              DataMemoryBarrier(0xf);
              QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar6;
            }
            if (pvVar5 == QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id) {
              DataMemoryBarrier(0xf);
              if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
                QMetaObject::normalizedType((char *)&local_114);
                pvVar5 = (void *)QMetaType::registerNormalizedType
                                           (&local_114,
                                            QtMetaTypePrivate::
                                            QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                                            QtMetaTypePrivate::
                                            QMetaTypeFunctionHelper<QDBusArgument,true>::Construct,4
                                            ,0x103,0);
                if (*(int *)local_114 == 0) {
LAB_0001ba84:
                  QArrayData::deallocate(local_114,1,4);
                }
                else if (*(int *)local_114 != -1) {
                  do {
                    iVar4 = *(int *)local_114;
                    bVar1 = (bool)hasExclusiveAccess(local_114);
                  } while (!bVar1);
                  *(int *)local_114 = iVar4 + -1;
                  if (iVar4 + -1 == 0) goto LAB_0001ba84;
                }
                DataMemoryBarrier(0xf);
                QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar5;
              }
              pvVar5 = QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id;
              pvVar6 = (void *)QVariant::userType();
              if (pvVar6 == pvVar5) {
                pQVar8 = (QDBusArgument *)QVariant::constData();
                QDBusArgument::QDBusArgument((QDBusArgument *)&local_120,pQVar8);
              }
              else {
                QDBusArgument::QDBusArgument((QDBusArgument *)&local_118);
                iVar4 = QVariant::convert((int)aQStack_88,pvVar5);
                uVar3 = local_118;
                if (iVar4 == 0) {
                  QDBusArgument::QDBusArgument((QDBusArgument *)&local_120);
                }
                else {
                  local_118 = 0;
                  local_120 = uVar3;
                }
                QDBusArgument::~QDBusArgument((QDBusArgument *)&local_118);
              }
              QDBusArgument::operator>>((QDBusArgument *)&local_120,&local_124);
              QDBusArgument::~QDBusArgument((QDBusArgument *)&local_120);
              iVar4 = local_124;
            }
            else {
              iVar4 = QVariant::userType();
              if (iVar4 == 2) {
                piVar7 = (int *)QVariant::constData();
                iVar4 = *piVar7;
              }
              else {
                iVar4 = QVariant::convert((int)aQStack_88,(void *)0x2);
                if (iVar4 == 0) {
                  iVar4 = 0;
                }
                else {
                  iVar4 = local_110;
                }
              }
            }
            QVariant::~QVariant(aQStack_88);
            if (iVar4 == 0x20) {
              local_38 = "default";
              local_48 = 2;
              local_44 = (QDBusPendingCallWatcher *)0x0;
              local_40 = (QDBusPendingCallWatcher *)0x0;
              local_3c = (QDBusPendingCallWatcher *)0x0;
              QMessageLogger::debug();
              pQVar2 = local_174;
              QString::fromUtf8_helper((char *)&local_10c,0x26648);
              QTextStream::operator<<(pQVar2,(QString *)&local_10c);
              if (*(int *)local_10c == 0) {
LAB_0001b58c:
                QArrayData::deallocate(local_10c,2,4);
              }
              else if (*(int *)local_10c != -1) {
                do {
                  iVar4 = *(int *)local_10c;
                  bVar1 = (bool)hasExclusiveAccess(local_10c);
                } while (!bVar1);
                *(int *)local_10c = iVar4 + -1;
                if (iVar4 + -1 == 0) goto LAB_0001b58c;
              }
              if (local_174[0x14] != (QTextStream)0x0) {
                QTextStream::operator<<(local_174,' ');
              }
              QDebug::~QDebug((QDebug *)&local_174);
              sgnBacklightRequest(this,0);
            }
            else {
              QDBusPendingReplyData::argumentAt((int)aQStack_78);
              pvVar5 = (void *)QVariant::userType();
              DataMemoryBarrier(0xf);
              if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
                QMetaObject::normalizedType((char *)&local_100);
                pvVar6 = (void *)QMetaType::registerNormalizedType
                                           (&local_100,
                                            QtMetaTypePrivate::
                                            QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                                            QtMetaTypePrivate::
                                            QMetaTypeFunctionHelper<QDBusArgument,true>::Construct,4
                                            ,0x103,0);
                if (*(int *)local_100 == 0) {
LAB_0001b500:
                  QArrayData::deallocate(local_100,1,4);
                }
                else if (*(int *)local_100 != -1) {
                  do {
                    iVar4 = *(int *)local_100;
                    bVar1 = (bool)hasExclusiveAccess(local_100);
                  } while (!bVar1);
                  *(int *)local_100 = iVar4 + -1;
                  if (iVar4 + -1 == 0) goto LAB_0001b500;
                }
                DataMemoryBarrier(0xf);
                QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar6;
              }
              if (pvVar5 == QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id) {
                DataMemoryBarrier(0xf);
                if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
                  QMetaObject::normalizedType((char *)&local_f8);
                  pvVar5 = (void *)QMetaType::registerNormalizedType
                                             (&local_f8,
                                              QtMetaTypePrivate::
                                              QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                                              QtMetaTypePrivate::
                                              QMetaTypeFunctionHelper<QDBusArgument,true>::Construct
                                              ,4,0x103,0);
                  if (*(int *)local_f8 == 0) {
LAB_0001bb2c:
                    QArrayData::deallocate(local_f8,1,4);
                  }
                  else if (*(int *)local_f8 != -1) {
                    do {
                      iVar4 = *(int *)local_f8;
                      bVar1 = (bool)hasExclusiveAccess(local_f8);
                    } while (!bVar1);
                    *(int *)local_f8 = iVar4 + -1;
                    if (iVar4 + -1 == 0) goto LAB_0001bb2c;
                  }
                  DataMemoryBarrier(0xf);
                  QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar5;
                }
                pvVar5 = QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id;
                pvVar6 = (void *)QVariant::userType();
                if (pvVar6 == pvVar5) {
                  pQVar8 = (QDBusArgument *)QVariant::constData();
                  QDBusArgument::QDBusArgument((QDBusArgument *)&local_104,pQVar8);
                }
                else {
                  QDBusArgument::QDBusArgument((QDBusArgument *)&local_fc);
                  iVar4 = QVariant::convert((int)aQStack_78,pvVar5);
                  uVar3 = local_fc;
                  if (iVar4 == 0) {
                    QDBusArgument::QDBusArgument((QDBusArgument *)&local_104);
                  }
                  else {
                    local_fc = 0;
                    local_104 = uVar3;
                  }
                  QDBusArgument::~QDBusArgument((QDBusArgument *)&local_fc);
                }
                QDBusArgument::operator>>((QDBusArgument *)&local_104,&local_108);
                QDBusArgument::~QDBusArgument((QDBusArgument *)&local_104);
                iVar4 = local_108;
              }
              else {
                iVar4 = QVariant::userType();
                if (iVar4 == 2) {
                  piVar7 = (int *)QVariant::constData();
                  iVar4 = *piVar7;
                }
                else {
                  iVar4 = QVariant::convert((int)aQStack_78,(void *)0x2);
                  if (iVar4 == 0) {
                    iVar4 = 0;
                  }
                  else {
                    iVar4 = local_f4;
                  }
                }
              }
              QVariant::~QVariant(aQStack_78);
              if (iVar4 == 0x30) {
                local_48 = 2;
                local_38 = "default";
                local_44 = (QDBusPendingCallWatcher *)0x0;
                local_40 = (QDBusPendingCallWatcher *)0x0;
                local_3c = (QDBusPendingCallWatcher *)0x0;
                QMessageLogger::debug();
                pQVar2 = local_170;
                QString::fromUtf8_helper((char *)&local_f0,0x266c0);
                QTextStream::operator<<(pQVar2,(QString *)&local_f0);
                if (*(int *)local_f0 == 0) {
LAB_0001a888:
                  QArrayData::deallocate(local_f0,2,4);
                }
                else if (*(int *)local_f0 != -1) {
                  do {
                    iVar4 = *(int *)local_f0;
                    bVar1 = (bool)hasExclusiveAccess(local_f0);
                  } while (!bVar1);
                  *(int *)local_f0 = iVar4 + -1;
                  if (iVar4 + -1 == 0) goto LAB_0001a888;
                }
                if (local_170[0x14] != (QTextStream)0x0) {
                  QTextStream::operator<<(local_170,' ');
                }
                QDebug::~QDebug((QDebug *)&local_170);
                sgnBacklightRequest(this,1);
              }
            }
          }
          else {
            local_38 = "default";
            local_48 = 2;
            local_44 = (QDBusPendingCallWatcher *)0x0;
            local_40 = (QDBusPendingCallWatcher *)0x0;
            local_3c = (QDBusPendingCallWatcher *)0x0;
            QMessageLogger::debug();
            pQVar2 = local_16c;
            QString::fromUtf8_helper((char *)&local_ec,0x2673c);
            QTextStream::operator<<(pQVar2,(QString *)&local_ec);
            if (*(int *)local_ec == 0) {
LAB_0001aed4:
              QArrayData::deallocate(local_ec,2,4);
            }
            else if (*(int *)local_ec != -1) {
              do {
                iVar4 = *(int *)local_ec;
                bVar1 = (bool)hasExclusiveAccess(local_ec);
              } while (!bVar1);
              *(int *)local_ec = iVar4 + -1;
              if (iVar4 + -1 == 0) goto LAB_0001aed4;
            }
            if (local_16c[0x14] != (QTextStream)0x0) {
              QTextStream::operator<<(local_16c,' ');
            }
            pQVar2 = local_16c;
            QString::fromUtf8_helper((char *)&local_e8,0x26760);
            QTextStream::operator<<(pQVar2,(QString *)&local_e8);
            if (*(int *)local_e8 == 0) {
LAB_0001ae14:
              QArrayData::deallocate(local_e8,2,4);
            }
            else if (*(int *)local_e8 != -1) {
              do {
                iVar4 = *(int *)local_e8;
                bVar1 = (bool)hasExclusiveAccess(local_e8);
              } while (!bVar1);
              *(int *)local_e8 = iVar4 + -1;
              if (iVar4 + -1 == 0) goto LAB_0001ae14;
            }
            if (local_16c[0x14] != (QTextStream)0x0) {
              QTextStream::operator<<(local_16c,' ');
            }
            QDebug::~QDebug((QDebug *)&local_16c);
          }
          local_190 = (QVariant *)&local_48;
          QDBusPendingReplyData::argumentAt((int)local_190);
          pvVar5 = (void *)QVariant::userType();
          DataMemoryBarrier(0xf);
          if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
            QMetaObject::normalizedType((char *)&local_dc);
            pvVar6 = (void *)QMetaType::registerNormalizedType
                                       (&local_dc,
                                        QtMetaTypePrivate::
                                        QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                                        QtMetaTypePrivate::
                                        QMetaTypeFunctionHelper<QDBusArgument,true>::Construct,4,
                                        0x103,0);
            if (*(int *)local_dc == 0) {
LAB_0001b064:
              QArrayData::deallocate(local_dc,1,4);
            }
            else if (*(int *)local_dc != -1) {
              do {
                iVar4 = *(int *)local_dc;
                bVar1 = (bool)hasExclusiveAccess(local_dc);
              } while (!bVar1);
              *(int *)local_dc = iVar4 + -1;
              if (iVar4 + -1 == 0) goto LAB_0001b064;
            }
            DataMemoryBarrier(0xf);
            QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar6;
          }
          if (pvVar5 == QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id) {
            DataMemoryBarrier(0xf);
            if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
              QMetaObject::normalizedType((char *)&local_d4);
              pvVar5 = (void *)QMetaType::registerNormalizedType
                                         (&local_d4,
                                          QtMetaTypePrivate::
                                          QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                                          QtMetaTypePrivate::
                                          QMetaTypeFunctionHelper<QDBusArgument,true>::Construct,4,
                                          0x103,0);
              if (*(int *)local_d4 == 0) {
LAB_0001b7c0:
                QArrayData::deallocate(local_d4,1,4);
              }
              else if (*(int *)local_d4 != -1) {
                do {
                  iVar4 = *(int *)local_d4;
                  bVar1 = (bool)hasExclusiveAccess(local_d4);
                } while (!bVar1);
                *(int *)local_d4 = iVar4 + -1;
                if (iVar4 + -1 == 0) goto LAB_0001b7c0;
              }
              DataMemoryBarrier(0xf);
              QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar5;
            }
            else {
            }
            pvVar5 = QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id;
            pvVar6 = (void *)QVariant::userType();
            if (pvVar6 == pvVar5) {
              pQVar8 = (QDBusArgument *)QVariant::constData();
              QDBusArgument::QDBusArgument((QDBusArgument *)&local_e0,pQVar8);
            }
            else {
              QDBusArgument::QDBusArgument((QDBusArgument *)&local_d8);
              iVar4 = QVariant::convert((int)local_190,pvVar5);
              uVar3 = local_d8;
              if (iVar4 == 0) {
                QDBusArgument::QDBusArgument((QDBusArgument *)&local_e0);
              }
              else {
                local_d8 = 0;
                local_e0 = uVar3;
              }
              QDBusArgument::~QDBusArgument((QDBusArgument *)&local_d8);
            }
            QDBusArgument::operator>>((QDBusArgument *)&local_e0,&local_e4);
            QDBusArgument::~QDBusArgument((QDBusArgument *)&local_e0);
            iVar4 = local_e4;
          }
          else {
            iVar4 = QVariant::userType();
            if (iVar4 == 2) {
              piVar7 = (int *)QVariant::constData();
              iVar4 = *piVar7;
            }
            else {
              iVar4 = QVariant::convert((int)local_190,(void *)0x2);
              if (iVar4 == 0) {
                iVar4 = 0;
              }
              else {
                iVar4 = local_d0;
              }
            }
          }
          QVariant::~QVariant(local_190);
          if (iVar4 == 0x40) {
            local_48 = 2;
            local_38 = "default";
            local_44 = (QDBusPendingCallWatcher *)0x0;
            local_40 = (QDBusPendingCallWatcher *)0x0;
            local_3c = (QDBusPendingCallWatcher *)0x0;
            QMessageLogger::debug();
            pQVar2 = local_168;
            QString::fromUtf8_helper((char *)&local_cc,0x2679c);
            QTextStream::operator<<(pQVar2,(QString *)&local_cc);
            if (*(int *)local_cc == 0) {
LAB_0001b204:
              QArrayData::deallocate(local_cc,2,4);
            }
            else if (*(int *)local_cc != -1) {
              do {
                iVar4 = *(int *)local_cc;
                bVar1 = (bool)hasExclusiveAccess(local_cc);
              } while (!bVar1);
              *(int *)local_cc = iVar4 + -1;
              if (iVar4 + -1 == 0) goto LAB_0001b204;
            }
            if (local_168[0x14] != (QTextStream)0x0) {
              QTextStream::operator<<(local_168,' ');
            }
            QDebug::~QDebug((QDebug *)&local_168);
            sgnMode3Active(this);
          }
          sgnNSMSyncFinished(this,true);
        }
        else {
          local_38 = "default";
          local_48 = 2;
          local_44 = (QDBusPendingCallWatcher *)0x0;
          local_40 = (QDBusPendingCallWatcher *)0x0;
          local_3c = (QDBusPendingCallWatcher *)0x0;
          QMessageLogger::debug();
          pQVar2 = local_164;
          QString::fromUtf8_helper((char *)&local_c8,0x267e0);
          QTextStream::operator<<(pQVar2,(QString *)&local_c8);
          if (*(int *)local_c8 == 0) {
LAB_0001ac14:
            QArrayData::deallocate(local_c8,2,4);
          }
          else if (*(int *)local_c8 != -1) {
            do {
              iVar4 = *(int *)local_c8;
              bVar1 = (bool)hasExclusiveAccess(local_c8);
            } while (!bVar1);
            *(int *)local_c8 = iVar4 + -1;
            if (iVar4 + -1 == 0) goto LAB_0001ac14;
          }
          if (local_164[0x14] != (QTextStream)0x0) {
            QTextStream::operator<<(local_164,' ');
          }
          QDBusPendingReplyData::argumentAt((int)local_68);
          pvVar5 = (void *)QVariant::userType();
          DataMemoryBarrier(0xf);
          if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
            QMetaObject::normalizedType((char *)&local_bc);
            pvVar6 = (void *)QMetaType::registerNormalizedType
                                       (&local_bc,
                                        QtMetaTypePrivate::
                                        QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                                        QtMetaTypePrivate::
                                        QMetaTypeFunctionHelper<QDBusArgument,true>::Construct,4,
                                        0x103,0);
            if (*(int *)local_bc == 0) {
LAB_0001afe4:
              QArrayData::deallocate(local_bc,1,4);
            }
            else if (*(int *)local_bc != -1) {
              do {
                iVar4 = *(int *)local_bc;
                bVar1 = (bool)hasExclusiveAccess(local_bc);
              } while (!bVar1);
              *(int *)local_bc = iVar4 + -1;
              if (iVar4 + -1 == 0) goto LAB_0001afe4;
            }
            DataMemoryBarrier(0xf);
            QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar6;
          }
          if (pvVar5 == QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id) {
            DataMemoryBarrier(0xf);
            if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
              QMetaObject::normalizedType((char *)&local_b4);
              pvVar5 = (void *)QMetaType::registerNormalizedType
                                         (&local_b4,
                                          QtMetaTypePrivate::
                                          QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                                          QtMetaTypePrivate::
                                          QMetaTypeFunctionHelper<QDBusArgument,true>::Construct,4,
                                          0x103,0);
              if (*(int *)local_b4 == 0) {
LAB_0001b724:
                QArrayData::deallocate(local_b4,1,4);
              }
              else if (*(int *)local_b4 != -1) {
                do {
                  iVar4 = *(int *)local_b4;
                  bVar1 = (bool)hasExclusiveAccess(local_b4);
                } while (!bVar1);
                *(int *)local_b4 = iVar4 + -1;
                if (iVar4 + -1 == 0) goto LAB_0001b724;
              }
              DataMemoryBarrier(0xf);
              QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar5;
            }
            else {
            }
            pvVar5 = QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id;
            pvVar6 = (void *)QVariant::userType();
            if (pvVar6 == pvVar5) {
              pQVar8 = (QDBusArgument *)QVariant::constData();
              QDBusArgument::QDBusArgument((QDBusArgument *)&local_c0,pQVar8);
            }
            else {
              QDBusArgument::QDBusArgument((QDBusArgument *)&local_b8);
              iVar4 = QVariant::convert((int)local_68,pvVar5);
              uVar3 = local_b8;
              if (iVar4 == 0) {
                QDBusArgument::QDBusArgument((QDBusArgument *)&local_c0);
              }
              else {
                local_b8 = 0;
                local_c0 = uVar3;
              }
              QDBusArgument::~QDBusArgument((QDBusArgument *)&local_b8);
            }
            QDBusArgument::operator>>((QDBusArgument *)&local_c0,&local_c4);
            QDBusArgument::~QDBusArgument((QDBusArgument *)&local_c0);
            iVar4 = local_c4;
          }
          else {
            iVar4 = QVariant::userType();
            if (iVar4 == 2) {
              piVar7 = (int *)QVariant::constData();
              iVar4 = *piVar7;
            }
            else {
              iVar4 = QVariant::convert((int)local_68,(void *)0x2);
              if (iVar4 == 0) {
                iVar4 = 0;
              }
              else {
                iVar4 = local_b0;
              }
            }
          }
          QVariant::~QVariant((QVariant *)local_68);
          QTextStream::operator<<(local_164,iVar4);
          if (local_164[0x14] != (QTextStream)0x0) {
            QTextStream::operator<<(local_164,' ');
          }
          QDebug::~QDebug((QDebug *)&local_164);
        }
      }
    }
    else {
      local_38 = "default";
      local_48 = 2;
      local_44 = (QDBusPendingCallWatcher *)0x0;
      local_40 = (QDBusPendingCallWatcher *)0x0;
      local_3c = (QDBusPendingCallWatcher *)0x0;
      QMessageLogger::critical();
      pQVar2 = local_180;
      QString::fromUtf8_helper((char *)&local_15c,0x265a8);
      QTextStream::operator<<(pQVar2,(QString *)&local_15c);
      if (*(int *)local_15c == 0) {
LAB_0001a488:
        QArrayData::deallocate(local_15c,2,4);
      }
      else if (*(int *)local_15c != -1) {
        do {
          iVar4 = *(int *)local_15c;
          bVar1 = (bool)hasExclusiveAccess(local_15c);
        } while (!bVar1);
        *(int *)local_15c = iVar4 + -1;
        if (iVar4 + -1 == 0) goto LAB_0001a488;
      }
      if (local_180[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_180,' ');
      }
      *(int *)(local_180 + 0xc) = *(int *)(local_180 + 0xc) + 1;
      QDBusPendingCall::error();
      operator<<(aQStack_17c,(QDebug *)local_68,&local_58);
      QDebug::~QDebug(aQStack_17c);
      if (*(int *)local_50 == 0) {
LAB_0001a4f8:
        QArrayData::deallocate(local_50,2,4);
      }
      else if (*(int *)local_50 != -1) {
        do {
          iVar4 = *(int *)local_50;
          bVar1 = (bool)hasExclusiveAccess(local_50);
        } while (!bVar1);
        *(int *)local_50 = iVar4 + -1;
        if (iVar4 + -1 == 0) goto LAB_0001a4f8;
      }
      if (*(int *)local_54 == 0) {
LAB_0001a514:
        QArrayData::deallocate(local_54,2,4);
      }
      else if (*(int *)local_54 != -1) {
        do {
          iVar4 = *(int *)local_54;
          bVar1 = (bool)hasExclusiveAccess(local_54);
        } while (!bVar1);
        *(int *)local_54 = iVar4 + -1;
        if (iVar4 + -1 == 0) goto LAB_0001a514;
      }
      QDebug::~QDebug((QDebug *)local_68);
      QDebug::~QDebug((QDebug *)&local_180);
    }
    QObject::deleteLater();
    QDBusPendingReplyData::~QDBusPendingReplyData((QDBusPendingReplyData *)&local_184);
    goto LAB_0001a540;
  }
  local_38 = "default";
  local_48 = 2;
  local_44 = param_1;
  local_40 = param_1;
  local_3c = param_1;
  QMessageLogger::critical();
  pQVar2 = local_68[0];
  QString::fromUtf8_helper((char *)&local_58,0x26894);
  QTextStream::operator<<(pQVar2,(QString *)&local_58);
  if (*(int *)local_58 == 0) {
LAB_0001ab80:
    QArrayData::deallocate(local_58,2,4);
  }
  else if (*(int *)local_58 != -1) {
    do {
      iVar4 = *(int *)local_58;
      bVar1 = (bool)hasExclusiveAccess(local_58);
    } while (!bVar1);
    *(int *)local_58 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_0001ab80;
  }
  if (local_68[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_68[0],' ');
  }
  QDebug::~QDebug((QDebug *)local_68);
LAB_0001a540:
  if (local_2c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_0001be8c @ 0001be8c size=132

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0001be8c(QObject *param_1,QDBusConnection *param_2)

{
  int iVar1;
  int iVar2;
  
  iVar1 = _DAT_34fbd0e8;
  QObject::QObject(param_1,(QObject *)0x0);
  *(undefined4 *)(param_1 + 8) = 2;
  *(undefined4 *)(param_1 + 0xc) = 0;
  *(undefined ***)param_1 = &PTR_DAT_000325b8;
  QDBusConnection::QDBusConnection((QDBusConnection *)(param_1 + 0x10),param_2);
  iVar2 = _DAT_34fbd0e8;
  param_1[0x14] = (QObject)0x0;
  if (iVar1 != iVar2) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== FUN_0001bf28 @ 0001bf28 size=512

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0001bf28(NSMWrapper *param_1,uint param_2,uint param_3)

{
  bool bVar1;
  QTextStream *pQVar2;
  int iVar3;
  QTextStream *local_44;
  QArrayData *local_40;
  QArrayData *local_3c;
  undefined4 local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  char *local_28;
  int local_24;
  
  local_24 = _DAT_34fbd0e8;
  local_28 = "default";
  local_38 = 2;
  local_34 = 0;
  local_30 = 0;
  local_2c = 0;
  QMessageLogger::debug();
  pQVar2 = local_44;
  QString::fromUtf8_helper((char *)&local_40,0x268cc);
  QTextStream::operator<<(pQVar2,(QString *)&local_40);
  if (*(int *)local_40 == 0) {
LAB_0001bfc0:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar3 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0001bfc0;
  }
  if (local_44[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_44,' ');
  }
  QTextStream::operator<<(local_44,param_2);
  if (local_44[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_44,' ');
  }
  pQVar2 = local_44;
  QString::fromUtf8_helper((char *)&local_3c,0x26904);
  QTextStream::operator<<(pQVar2,(QString *)&local_3c);
  if (*(int *)local_3c != 0) {
    if (*(int *)local_3c == -1) goto LAB_0001c034;
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_0001c034;
  }
  QArrayData::deallocate(local_3c,2,4);
LAB_0001c034:
  if (local_44[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_44,' ');
  }
  QTextStream::operator<<(local_44,param_3);
  if (local_44[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_44,' ');
  }
  QDebug::~QDebug((QDebug *)&local_44);
  NSMWrapper::sgnShutdownRequest(param_1,param_3);
  if (local_24 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(7);
  }
  return;
}



//==== sltSessionStateChanged @ 0001c158 size=1924

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* NSMWrapper::sltSessionStateChanged(QString const&, int, int) */

void __thiscall
NSMWrapper::sltSessionStateChanged(NSMWrapper *this,QString *param_1,int param_2,int param_3)

{
  bool bVar1;
  QTextStream *pQVar2;
  QArrayData *pQVar3;
  int iVar4;
  QList *pQVar5;
  QArrayData *local_94;
  QArrayData *local_90;
  int local_8c [3];
  undefined *local_80;
  QTextStream *local_7c;
  QArrayData *local_78 [4];
  QArrayData *local_68 [4];
  QArrayData *local_58 [4];
  QArrayData *local_48;
  int local_44;
  int local_40;
  int local_3c;
  char *local_38;
  undefined4 local_30;
  int local_2c;
  
  local_2c = _DAT_34fbd0e8;
  local_38 = "default";
  local_48 = (QArrayData *)0x2;
  local_44 = 0;
  local_40 = 0;
  local_3c = 0;
  QMessageLogger::debug();
  pQVar2 = local_7c;
  QString::fromUtf8_helper((char *)local_78,0x26914);
  QTextStream::operator<<(pQVar2,(QString *)local_78);
  if (*(int *)local_78[0] == 0) {
LAB_0001c200:
    QArrayData::deallocate(local_78[0],2,4);
  }
  else if (*(int *)local_78[0] != -1) {
    do {
      iVar4 = *(int *)local_78[0];
      bVar1 = (bool)hasExclusiveAccess(local_78[0]);
    } while (!bVar1);
    *(int *)local_78[0] = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_0001c200;
  }
  if (local_7c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_7c,' ');
  }
  QDebug::putString((QChar *)&local_7c,*(int *)param_1 + *(int *)(*(int *)param_1 + 0xc));
  if (local_7c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_7c,' ');
  }
  pQVar2 = local_7c;
  QString::fromUtf8_helper((char *)local_68,0x26944);
  QTextStream::operator<<(pQVar2,(QString *)local_68);
  if (*(int *)local_68[0] == 0) {
LAB_0001c278:
    QArrayData::deallocate(local_68[0],2,4);
  }
  else if (*(int *)local_68[0] != -1) {
    do {
      iVar4 = *(int *)local_68[0];
      bVar1 = (bool)hasExclusiveAccess(local_68[0]);
    } while (!bVar1);
    *(int *)local_68[0] = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_0001c278;
  }
  if (local_7c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_7c,' ');
  }
  QTextStream::operator<<(local_7c,param_3);
  if (local_7c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_7c,' ');
  }
  pQVar2 = local_7c;
  QString::fromUtf8_helper((char *)local_58,0x26950);
  QTextStream::operator<<(pQVar2,(QString *)local_58);
  if (*(int *)local_58[0] == 0) {
LAB_0001c2e0:
    QArrayData::deallocate(local_58[0],2,4);
  }
  else if (*(int *)local_58[0] != -1) {
    do {
      iVar4 = *(int *)local_58[0];
      bVar1 = (bool)hasExclusiveAccess(local_58[0]);
    } while (!bVar1);
    *(int *)local_58[0] = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_0001c2e0;
  }
  if (local_7c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_7c,' ');
  }
  QTextStream::operator<<(local_7c,param_2);
  if (local_7c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_7c,' ');
  }
  QDebug::~QDebug((QDebug *)&local_7c);
  iVar4 = *(int *)param_1;
  iVar4 = QString::compare_helper
                    (iVar4 + *(int *)(iVar4 + 0xc),*(undefined4 *)(iVar4 + 4),"ProductLcSession",
                     0xffffffff,1);
  if (iVar4 == 0) {
    this[0x14] = (NSMWrapper)0x1;
    if (param_3 != 0x20) {
      if (param_3 != 0x30) goto LAB_0001c364;
      local_38 = "default";
      local_48 = (QArrayData *)0x2;
      local_44 = iVar4;
      local_40 = iVar4;
      local_3c = iVar4;
      QMessageLogger::debug();
      pQVar3 = local_68[0];
      QString::fromUtf8_helper((char *)local_58,0x269b4);
      QTextStream::operator<<((QTextStream *)pQVar3,(QString *)local_58);
      if (*(int *)local_58[0] == 0) {
LAB_0001c6dc:
        QArrayData::deallocate(local_58[0],2,4);
      }
      else if (*(int *)local_58[0] != -1) {
        do {
          iVar4 = *(int *)local_58[0];
          bVar1 = (bool)hasExclusiveAccess(local_58[0]);
        } while (!bVar1);
        *(int *)local_58[0] = iVar4 + -1;
        if (iVar4 + -1 == 0) goto LAB_0001c6dc;
      }
      if (*(QTextStream *)(local_68[0] + 0x14) != (QTextStream)0x0) {
        QTextStream::operator<<((QTextStream *)local_68[0],' ');
      }
      QDebug::~QDebug((QDebug *)local_68);
      sgnBacklightRequest(this,1);
      goto LAB_0001c364;
    }
    local_38 = "default";
    local_48 = (QArrayData *)0x2;
    local_44 = iVar4;
    local_40 = iVar4;
    local_3c = iVar4;
    QMessageLogger::debug();
    pQVar3 = local_68[0];
    QString::fromUtf8_helper((char *)local_58,0x26970);
    QTextStream::operator<<((QTextStream *)pQVar3,(QString *)local_58);
    if (*(int *)local_58[0] == 0) {
LAB_0001c82c:
      QArrayData::deallocate(local_58[0],2,4);
    }
    else if (*(int *)local_58[0] != -1) {
      do {
        iVar4 = *(int *)local_58[0];
        bVar1 = (bool)hasExclusiveAccess(local_58[0]);
      } while (!bVar1);
      *(int *)local_58[0] = iVar4 + -1;
      if (iVar4 + -1 == 0) goto LAB_0001c82c;
    }
    if (*(QTextStream *)(local_68[0] + 0x14) != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)local_68[0],' ');
    }
    QDebug::~QDebug((QDebug *)local_68);
    sgnBacklightRequest(this,0);
    goto LAB_0001c364;
  }
  iVar4 = *(int *)param_1;
  iVar4 = QString::compare_helper
                    (iVar4 + *(int *)(iVar4 + 0xc),*(undefined4 *)(iVar4 + 4),"LUCRegisterSession",
                     0xffffffff,1);
  if (iVar4 != 0) {
    iVar4 = *(int *)param_1;
    iVar4 = QString::compare_helper
                      (iVar4 + *(int *)(iVar4 + 0xc),*(undefined4 *)(iVar4 + 4),
                       "DiagnosisSessionType",0xffffffff,1);
    if ((iVar4 == 0) && (param_3 == 0x40)) {
      sgnMode3Active(this);
    }
    goto LAB_0001c364;
  }
  if (param_3 != 2) goto LAB_0001c364;
  sgnBeginLUCRegistration(this);
  pQVar5 = *(QList **)(this + 0xc);
  local_94 = (QArrayData *)QString::fromAscii_helper("ForegroundLUCRegisterSession",0x1c);
  local_90 = (QArrayData *)QString::fromAscii_helper("HmiLc",5);
  local_8c[2] = 2;
  local_8c[1] = 1;
  local_80 = (undefined *)0x35fccf80;
  QVariant::QVariant((QVariant *)&local_48,10,&local_94,0);
  QList<QVariant>::append((QList<QVariant> *)&local_80,(QVariant *)&local_48);
  QVariant::QVariant((QVariant *)local_58,10,&local_90,0);
  QList<QVariant>::append((QList<QVariant> *)&local_80,(QVariant *)local_58);
  QVariant::QVariant((QVariant *)local_68,2,local_8c + 1,0);
  QList<QVariant>::append((QList<QVariant> *)&local_80,(QVariant *)local_68);
  QVariant::QVariant((QVariant *)local_78,2,local_8c + 2,0);
  QList<QVariant>::append((QList<QVariant> *)&local_80,(QVariant *)local_78);
  QVariant::~QVariant((QVariant *)local_78);
  QVariant::~QVariant((QVariant *)local_68);
  QVariant::~QVariant((QVariant *)local_58);
  QVariant::~QVariant((QVariant *)&local_48);
  local_48 = (QArrayData *)QString::fromLatin1_helper("SetSessionState",0xf);
  QDBusAbstractInterface::asyncCallWithArgumentList((QString *)&local_7c,pQVar5);
  QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)local_8c);
  QDBusPendingReplyData::assign((QDBusPendingCall *)local_8c);
  if (local_8c[0] != 0) {
    local_30 = 2;
    QDBusPendingReplyData::setMetaTypes((int)local_8c,(int *)0x1);
  }
  QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)&local_7c);
  if (*(int *)local_48 == 0) {
LAB_0001c624:
    QArrayData::deallocate(local_48,2,4);
  }
  else if (*(int *)local_48 != -1) {
    do {
      iVar4 = *(int *)local_48;
      bVar1 = (bool)hasExclusiveAccess(local_48);
    } while (!bVar1);
    *(int *)local_48 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_0001c624;
  }
  QList<QVariant>::~QList((QList<QVariant> *)&local_80);
  QDBusPendingReplyData::~QDBusPendingReplyData((QDBusPendingReplyData *)local_8c);
  if (*(int *)local_90 == 0) {
LAB_0001c650:
    QArrayData::deallocate(local_90,2,4);
  }
  else if (*(int *)local_90 != -1) {
    do {
      iVar4 = *(int *)local_90;
      bVar1 = (bool)hasExclusiveAccess(local_90);
    } while (!bVar1);
    *(int *)local_90 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_0001c650;
  }
  if (*(int *)local_94 != 0) {
    if (*(int *)local_94 == -1) goto LAB_0001c364;
    do {
      iVar4 = *(int *)local_94;
      bVar1 = (bool)hasExclusiveAccess(local_94);
    } while (!bVar1);
    *(int *)local_94 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0001c364;
  }
  QArrayData::deallocate(local_94,2,4);
LAB_0001c364:
  if (local_2c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_0001cdc4 @ 0001cdc4 size=848

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0001cdc4(int param_1)

{
  QTextStream QVar1;
  bool bVar2;
  QTextStream *pQVar3;
  int iVar4;
  QList *pQVar5;
  int local_70 [2];
  undefined *local_68;
  QString aQStack_64 [4];
  QTextStream *local_60 [4];
  QArrayData *local_50 [4];
  QArrayData *local_40;
  int local_3c;
  int local_38;
  int local_34;
  char *local_30;
  undefined4 local_28;
  int local_24;
  
  local_3c = *(int *)(param_1 + 0xc);
  local_24 = _DAT_34fbd0e8;
  if (local_3c == 0) {
    local_30 = "default";
    local_40 = (QArrayData *)0x2;
    local_38 = local_3c;
    local_34 = local_3c;
    QMessageLogger::warning();
    pQVar3 = local_60[0];
    QString::fromUtf8_helper((char *)local_50,0x26b64);
    QTextStream::operator<<(pQVar3,(QString *)local_50);
    if (*(int *)local_50[0] == 0) {
LAB_0001d0b0:
      QArrayData::deallocate(local_50[0],2,4);
    }
    else if (*(int *)local_50[0] != -1) {
      do {
        iVar4 = *(int *)local_50[0];
        bVar2 = (bool)hasExclusiveAccess(local_50[0]);
      } while (!bVar2);
      *(int *)local_50[0] = iVar4 + -1;
      if (iVar4 + -1 == 0) goto LAB_0001d0b0;
    }
    if (local_60[0][0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_60[0],' ');
    }
    QDebug::~QDebug((QDebug *)local_60);
    goto LAB_0001cfdc;
  }
  local_40 = (QArrayData *)0x2;
  local_30 = "default";
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  pQVar3 = local_60[0];
  QString::fromUtf8_helper((char *)local_50,0x26b0c);
  QTextStream::operator<<(pQVar3,(QString *)local_50);
  if (*(int *)local_50[0] == 0) {
LAB_0001cff8:
    QArrayData::deallocate(local_50[0],2,4);
    QVar1 = local_60[0][0x14];
  }
  else {
    if (*(int *)local_50[0] != -1) {
      do {
        iVar4 = *(int *)local_50[0];
        bVar2 = (bool)hasExclusiveAccess(local_50[0]);
      } while (!bVar2);
      *(int *)local_50[0] = iVar4 + -1;
      if (iVar4 + -1 == 0) goto LAB_0001cff8;
    }
    QVar1 = local_60[0][0x14];
  }
  if (QVar1 != (QTextStream)0x0) {
    QTextStream::operator<<(local_60[0],' ');
  }
  QDebug::~QDebug((QDebug *)local_60);
  local_70[1] = 1;
  local_68 = (undefined *)0x35fccf80;
  pQVar5 = *(QList **)(param_1 + 0xc);
  QVariant::QVariant((QVariant *)&local_40,10,&DAT_00032f00,0);
  QList<QVariant>::append((QList<QVariant> *)&local_68,(QVariant *)&local_40);
  QVariant::QVariant((QVariant *)local_50,10,&DAT_00032f04,0);
  QList<QVariant>::append((QList<QVariant> *)&local_68,(QVariant *)local_50);
  QVariant::QVariant((QVariant *)local_60,3,local_70 + 1,0);
  QList<QVariant>::append((QList<QVariant> *)&local_68,(QVariant *)local_60);
  QVariant::~QVariant((QVariant *)local_60);
  QVariant::~QVariant((QVariant *)local_50);
  QVariant::~QVariant((QVariant *)&local_40);
  local_40 = (QArrayData *)QString::fromLatin1_helper("UnRegisterShutdownClient",0x18);
  QDBusAbstractInterface::asyncCallWithArgumentList(aQStack_64,pQVar5);
  QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)local_70);
  QDBusPendingReplyData::assign((QDBusPendingCall *)local_70);
  if (local_70[0] != 0) {
    local_28 = 2;
    QDBusPendingReplyData::setMetaTypes((int)local_70,(int *)0x1);
  }
  QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)aQStack_64);
  if (*(int *)local_40 == 0) {
LAB_0001cfc0:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar4 = *(int *)local_40;
      bVar2 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar2);
    *(int *)local_40 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_0001cfc0;
  }
  QList<QVariant>::~QList((QList<QVariant> *)&local_68);
  QDBusPendingReplyData::~QDBusPendingReplyData((QDBusPendingReplyData *)local_70);
LAB_0001cfdc:
  if (local_24 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_0001d1b0 @ 0001d1b0 size=360

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0001d1b0(QObject *param_1)

{
  bool bVar1;
  QTextStream *this;
  QString *this_00;
  int iVar2;
  QTextStream *local_38;
  QArrayData *local_34;
  undefined4 local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  char *local_20;
  int local_1c;
  
  local_1c = _DAT_34fbd0e8;
  *(undefined ***)param_1 = &PTR_DAT_000325b8;
  FUN_0001cdc4();
  local_2c = 0;
  local_30 = 2;
  local_28 = 0;
  local_24 = 0;
  local_20 = "default";
  QMessageLogger::debug();
  this = local_38;
  QString::fromUtf8_helper((char *)&local_34,0x26bb0);
  QTextStream::operator<<(this,(QString *)&local_34);
  if (*(int *)local_34 != 0) {
    if (*(int *)local_34 == -1) goto LAB_0001d25c;
    do {
      iVar2 = *(int *)local_34;
      bVar1 = (bool)hasExclusiveAccess(local_34);
    } while (!bVar1);
    *(int *)local_34 = iVar2 + -1;
    if (iVar2 + -1 != 0) goto LAB_0001d25c;
  }
  QArrayData::deallocate(local_34,2,4);
LAB_0001d25c:
  if (local_38[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_38,' ');
  }
  QDebug::~QDebug((QDebug *)&local_38);
  if (*(int **)(param_1 + 0xc) != (int *)0x0) {
    (**(code **)(**(int **)(param_1 + 0xc) + 0x10))();
  }
  this_00 = (QString *)(param_1 + 0x10);
  QDBusConnection::unregisterService(this_00);
  QDBusConnection::unregisterObject(this_00,&DAT_00032f04,0);
  QDBusConnection::~QDBusConnection((QDBusConnection *)this_00);
  QObject::~QObject(param_1);
  if (local_1c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== sltSessionRegistered @ 0001d8f0 size=4508

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* NSMWrapper::sltSessionRegistered(QDBusPendingCallWatcher*) */

void __thiscall NSMWrapper::sltSessionRegistered(NSMWrapper *this,QDBusPendingCallWatcher *param_1)

{
  bool bVar1;
  QTextStream *pQVar2;
  undefined4 uVar3;
  int iVar4;
  void *pvVar5;
  QDBusPendingCallWatcher *this_00;
  QDBusPendingCallWatcher *this_01;
  undefined4 *puVar6;
  void *pvVar7;
  int *piVar8;
  QDBusArgument *pQVar9;
  QList *pQVar10;
  int local_178;
  QTextStream *local_174;
  QDebug aQStack_170 [4];
  QTextStream *local_16c;
  int local_168;
  int local_164;
  Connection aCStack_160 [4];
  Connection aCStack_15c [4];
  QTextStream *local_158;
  QTextStream *local_154;
  QArrayData *local_150;
  int local_14c;
  undefined4 local_148;
  QArrayData *local_144;
  undefined4 local_140;
  QArrayData *local_13c;
  int local_138;
  int local_134;
  undefined4 local_130;
  QArrayData *local_12c;
  undefined4 local_128;
  QArrayData *local_124;
  int local_120;
  QArrayData *local_11c;
  undefined4 local_118;
  undefined *local_114;
  QString aQStack_110 [4];
  undefined4 local_10c;
  undefined *local_108;
  QString aQStack_104 [4];
  QArrayData *local_100;
  int local_fc;
  undefined4 local_f8;
  QArrayData *local_f4;
  undefined4 local_f0;
  QArrayData *local_ec;
  int local_e8;
  QArrayData *local_e4;
  undefined *local_e0;
  undefined4 local_dc;
  code *local_d8;
  undefined4 local_d4;
  undefined *local_d0;
  undefined4 local_cc;
  code *local_c8;
  undefined4 local_c4;
  QVariant aQStack_c0 [16];
  QVariant aQStack_b0 [16];
  QVariant aQStack_a0 [16];
  QVariant aQStack_90 [16];
  QVariant aQStack_80 [16];
  QTextStream *local_70 [4];
  QArrayData *local_60;
  QArrayData *local_5c;
  QArrayData *local_58;
  QArrayData *local_50;
  QDBusPendingCallWatcher *local_4c;
  QDBusPendingCallWatcher *local_48;
  QDBusPendingCallWatcher *local_44;
  char *local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  undefined4 local_30;
  int local_2c;
  
  local_2c = _DAT_34fbd0e8;
  if (param_1 != (QDBusPendingCallWatcher *)0x0) {
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_178);
    QDBusPendingReplyData::assign((QDBusPendingCall *)&local_178);
    if (local_178 != 0) {
      local_34 = 2;
      QDBusPendingReplyData::setMetaTypes((int)&local_178,(int *)0x1);
    }
    iVar4 = QDBusPendingCall::isError();
    if (iVar4 == 0) {
      local_4c = (QDBusPendingCallWatcher *)QDBusPendingCall::isValid();
      if (local_4c == (QDBusPendingCallWatcher *)0x0) {
        local_40 = "default";
        local_50 = (QArrayData *)0x2;
        local_48 = local_4c;
        local_44 = local_4c;
        QMessageLogger::critical();
        pQVar2 = local_154;
        QString::fromUtf8_helper((char *)&local_e4,0x26d94);
        QTextStream::operator<<(pQVar2,(QString *)&local_e4);
        if (*(int *)local_e4 == 0) {
LAB_0001ddf8:
          QArrayData::deallocate(local_e4,2,4);
        }
        else if (*(int *)local_e4 != -1) {
          do {
            iVar4 = *(int *)local_e4;
            bVar1 = (bool)hasExclusiveAccess(local_e4);
          } while (!bVar1);
          *(int *)local_e4 = iVar4 + -1;
          if (iVar4 + -1 == 0) goto LAB_0001ddf8;
        }
        if (local_154[0x14] != (QTextStream)0x0) {
          QTextStream::operator<<(local_154,' ');
        }
        QDebug::~QDebug((QDebug *)&local_154);
      }
      else {
        QDBusPendingReplyData::argumentAt((int)aQStack_c0);
        pvVar5 = (void *)QVariant::userType();
        DataMemoryBarrier(0xf);
        if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
          QMetaObject::normalizedType((char *)&local_144);
          pvVar7 = (void *)QMetaType::registerNormalizedType
                                     (&local_144,
                                      QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>
                                      ::Destruct,
                                      QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>
                                      ::Construct,4,0x103,0);
          if (*(int *)local_144 == 0) {
LAB_0001e5b0:
            QArrayData::deallocate(local_144,1,4);
          }
          else if (*(int *)local_144 != -1) {
            do {
              iVar4 = *(int *)local_144;
              bVar1 = (bool)hasExclusiveAccess(local_144);
            } while (!bVar1);
            *(int *)local_144 = iVar4 + -1;
            if (iVar4 + -1 == 0) goto LAB_0001e5b0;
          }
          DataMemoryBarrier(0xf);
          QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar7;
        }
        if (pvVar5 == QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id) {
          DataMemoryBarrier(0xf);
          if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
            QMetaObject::normalizedType((char *)&local_13c);
            pvVar5 = (void *)QMetaType::registerNormalizedType
                                       (&local_13c,
                                        QtMetaTypePrivate::
                                        QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                                        QtMetaTypePrivate::
                                        QMetaTypeFunctionHelper<QDBusArgument,true>::Construct,4,
                                        0x103,0);
            if (*(int *)local_13c == 0) {
LAB_0001e614:
              QArrayData::deallocate(local_13c,1,4);
            }
            else if (*(int *)local_13c != -1) {
              do {
                iVar4 = *(int *)local_13c;
                bVar1 = (bool)hasExclusiveAccess(local_13c);
              } while (!bVar1);
              *(int *)local_13c = iVar4 + -1;
              if (iVar4 + -1 == 0) goto LAB_0001e614;
            }
            DataMemoryBarrier(0xf);
            QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar5;
          }
          pvVar5 = QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id;
          pvVar7 = (void *)QVariant::userType();
          if (pvVar7 == pvVar5) {
            pQVar9 = (QDBusArgument *)QVariant::constData();
            QDBusArgument::QDBusArgument((QDBusArgument *)&local_148,pQVar9);
          }
          else {
            QDBusArgument::QDBusArgument((QDBusArgument *)&local_140);
            iVar4 = QVariant::convert((int)aQStack_c0,pvVar5);
            uVar3 = local_140;
            if (iVar4 == 0) {
              QDBusArgument::QDBusArgument((QDBusArgument *)&local_148);
            }
            else {
              local_140 = 0;
              local_148 = uVar3;
            }
            QDBusArgument::~QDBusArgument((QDBusArgument *)&local_140);
          }
          QDBusArgument::operator>>((QDBusArgument *)&local_148,&local_14c);
          QDBusArgument::~QDBusArgument((QDBusArgument *)&local_148);
          iVar4 = local_14c;
        }
        else {
          iVar4 = QVariant::userType();
          if (iVar4 == 2) {
            piVar8 = (int *)QVariant::constData();
            iVar4 = *piVar8;
          }
          else {
            iVar4 = QVariant::convert((int)aQStack_c0,(void *)0x2);
            if (iVar4 == 0) {
              iVar4 = 0;
            }
            else {
              iVar4 = local_138;
            }
          }
        }
        QVariant::~QVariant(aQStack_c0);
        if (iVar4 != 1) {
          QDBusPendingReplyData::argumentAt((int)aQStack_b0);
          pvVar5 = (void *)QVariant::userType();
          DataMemoryBarrier(0xf);
          if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
            QMetaObject::normalizedType((char *)&local_12c);
            pvVar7 = (void *)QMetaType::registerNormalizedType
                                       (&local_12c,
                                        QtMetaTypePrivate::
                                        QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                                        QtMetaTypePrivate::
                                        QMetaTypeFunctionHelper<QDBusArgument,true>::Construct,4,
                                        0x103,0);
            if (*(int *)local_12c == 0) {
LAB_0001e69c:
              QArrayData::deallocate(local_12c,1,4);
            }
            else if (*(int *)local_12c != -1) {
              do {
                iVar4 = *(int *)local_12c;
                bVar1 = (bool)hasExclusiveAccess(local_12c);
              } while (!bVar1);
              *(int *)local_12c = iVar4 + -1;
              if (iVar4 + -1 == 0) goto LAB_0001e69c;
            }
            DataMemoryBarrier(0xf);
            QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar7;
          }
          if (pvVar5 == QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id) {
            DataMemoryBarrier(0xf);
            if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
              QMetaObject::normalizedType((char *)&local_124);
              pvVar5 = (void *)QMetaType::registerNormalizedType
                                         (&local_124,
                                          QtMetaTypePrivate::
                                          QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                                          QtMetaTypePrivate::
                                          QMetaTypeFunctionHelper<QDBusArgument,true>::Construct,4,
                                          0x103,0);
              if (*(int *)local_124 == 0) {
LAB_0001e9a0:
                QArrayData::deallocate(local_124,1,4);
              }
              else if (*(int *)local_124 != -1) {
                do {
                  iVar4 = *(int *)local_124;
                  bVar1 = (bool)hasExclusiveAccess(local_124);
                } while (!bVar1);
                *(int *)local_124 = iVar4 + -1;
                if (iVar4 + -1 == 0) goto LAB_0001e9a0;
              }
              DataMemoryBarrier(0xf);
              QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar5;
            }
            pvVar5 = QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id;
            pvVar7 = (void *)QVariant::userType();
            if (pvVar7 == pvVar5) {
              pQVar9 = (QDBusArgument *)QVariant::constData();
              QDBusArgument::QDBusArgument((QDBusArgument *)&local_130,pQVar9);
            }
            else {
              QDBusArgument::QDBusArgument((QDBusArgument *)&local_128);
              iVar4 = QVariant::convert((int)aQStack_b0,pvVar5);
              uVar3 = local_128;
              if (iVar4 == 0) {
                QDBusArgument::QDBusArgument((QDBusArgument *)&local_130);
              }
              else {
                local_128 = 0;
                local_130 = uVar3;
              }
              QDBusArgument::~QDBusArgument((QDBusArgument *)&local_128);
            }
            QDBusArgument::operator>>((QDBusArgument *)&local_130,&local_134);
            QDBusArgument::~QDBusArgument((QDBusArgument *)&local_130);
            iVar4 = local_134;
          }
          else {
            iVar4 = QVariant::userType();
            if (iVar4 == 2) {
              piVar8 = (int *)QVariant::constData();
              iVar4 = *piVar8;
            }
            else {
              iVar4 = QVariant::convert((int)aQStack_b0,(void *)0x2);
              if (iVar4 == 0) {
                iVar4 = 0;
              }
              else {
                iVar4 = local_120;
              }
            }
          }
          QVariant::~QVariant(aQStack_b0);
          if (iVar4 != 6) {
            local_40 = "default";
            local_50 = (QArrayData *)0x2;
            local_4c = (QDBusPendingCallWatcher *)0x0;
            local_48 = (QDBusPendingCallWatcher *)0x0;
            local_44 = (QDBusPendingCallWatcher *)0x0;
            QMessageLogger::critical();
            pQVar2 = local_158;
            QString::fromUtf8_helper((char *)&local_100,0x26d20);
            QTextStream::operator<<(pQVar2,(QString *)&local_100);
            if (*(int *)local_100 == 0) {
LAB_0001dc18:
              QArrayData::deallocate(local_100,2,4);
            }
            else if (*(int *)local_100 != -1) {
              do {
                iVar4 = *(int *)local_100;
                bVar1 = (bool)hasExclusiveAccess(local_100);
              } while (!bVar1);
              *(int *)local_100 = iVar4 + -1;
              if (iVar4 + -1 == 0) goto LAB_0001dc18;
            }
            if (local_158[0x14] != (QTextStream)0x0) {
              QTextStream::operator<<(local_158,' ');
            }
            QDBusPendingReplyData::argumentAt((int)local_70);
            pvVar5 = (void *)QVariant::userType();
            DataMemoryBarrier(0xf);
            if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
              QMetaObject::normalizedType((char *)&local_f4);
              pvVar7 = (void *)QMetaType::registerNormalizedType
                                         (&local_f4,
                                          QtMetaTypePrivate::
                                          QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                                          QtMetaTypePrivate::
                                          QMetaTypeFunctionHelper<QDBusArgument,true>::Construct,4,
                                          0x103,0);
              if (*(int *)local_f4 == 0) {
LAB_0001e730:
                QArrayData::deallocate(local_f4,1,4);
              }
              else if (*(int *)local_f4 != -1) {
                do {
                  iVar4 = *(int *)local_f4;
                  bVar1 = (bool)hasExclusiveAccess(local_f4);
                } while (!bVar1);
                *(int *)local_f4 = iVar4 + -1;
                if (iVar4 + -1 == 0) goto LAB_0001e730;
              }
              DataMemoryBarrier(0xf);
              QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar7;
            }
            if (pvVar5 == QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id) {
              DataMemoryBarrier(0xf);
              if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
                QMetaObject::normalizedType((char *)&local_ec);
                pvVar5 = (void *)QMetaType::registerNormalizedType
                                           (&local_ec,
                                            QtMetaTypePrivate::
                                            QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                                            QtMetaTypePrivate::
                                            QMetaTypeFunctionHelper<QDBusArgument,true>::Construct,4
                                            ,0x103,0);
                if (*(int *)local_ec == 0) {
LAB_0001ea0c:
                  QArrayData::deallocate(local_ec,1,4);
                }
                else if (*(int *)local_ec != -1) {
                  do {
                    iVar4 = *(int *)local_ec;
                    bVar1 = (bool)hasExclusiveAccess(local_ec);
                  } while (!bVar1);
                  *(int *)local_ec = iVar4 + -1;
                  if (iVar4 + -1 == 0) goto LAB_0001ea0c;
                }
                DataMemoryBarrier(0xf);
                QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar5;
              }
              else {
              }
              pvVar5 = QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id;
              pvVar7 = (void *)QVariant::userType();
              if (pvVar7 == pvVar5) {
                pQVar9 = (QDBusArgument *)QVariant::constData();
                QDBusArgument::QDBusArgument((QDBusArgument *)&local_f8,pQVar9);
              }
              else {
                QDBusArgument::QDBusArgument((QDBusArgument *)&local_f0);
                iVar4 = QVariant::convert((int)local_70,pvVar5);
                uVar3 = local_f0;
                if (iVar4 == 0) {
                  QDBusArgument::QDBusArgument((QDBusArgument *)&local_f8);
                }
                else {
                  local_f0 = 0;
                  local_f8 = uVar3;
                }
                QDBusArgument::~QDBusArgument((QDBusArgument *)&local_f0);
              }
              QDBusArgument::operator>>((QDBusArgument *)&local_f8,&local_fc);
              QDBusArgument::~QDBusArgument((QDBusArgument *)&local_f8);
              iVar4 = local_fc;
            }
            else {
              iVar4 = QVariant::userType();
              if (iVar4 == 2) {
                piVar8 = (int *)QVariant::constData();
                iVar4 = *piVar8;
              }
              else {
                iVar4 = QVariant::convert((int)local_70,(void *)0x2);
                if (iVar4 == 0) {
                  iVar4 = 0;
                }
                else {
                  iVar4 = local_e8;
                }
              }
            }
            QVariant::~QVariant((QVariant *)local_70);
            QTextStream::operator<<(local_158,iVar4);
            if (local_158[0x14] != (QTextStream)0x0) {
              QTextStream::operator<<(local_158,' ');
            }
            QDebug::~QDebug((QDebug *)&local_158);
            goto LAB_0001da80;
          }
        }
        local_40 = "default";
        local_50 = (QArrayData *)0x2;
        local_4c = (QDBusPendingCallWatcher *)0x0;
        local_48 = (QDBusPendingCallWatcher *)0x0;
        local_44 = (QDBusPendingCallWatcher *)0x0;
        QMessageLogger::debug();
        pQVar2 = local_16c;
        QString::fromUtf8_helper((char *)&local_11c,0x26cc8);
        QTextStream::operator<<(pQVar2,(QString *)&local_11c);
        if (*(int *)local_11c == 0) {
LAB_0001e01c:
          QArrayData::deallocate(local_11c,2,4);
        }
        else if (*(int *)local_11c != -1) {
          do {
            iVar4 = *(int *)local_11c;
            bVar1 = (bool)hasExclusiveAccess(local_11c);
          } while (!bVar1);
          *(int *)local_11c = iVar4 + -1;
          if (iVar4 + -1 == 0) goto LAB_0001e01c;
        }
        if (local_16c[0x14] != (QTextStream)0x0) {
          QTextStream::operator<<(local_16c,' ');
        }
        QDebug::~QDebug((QDebug *)&local_16c);
        pQVar10 = *(QList **)(this + 0xc);
        local_60 = (QArrayData *)QString::fromAscii_helper("ProductLcSession",0x10);
        local_118 = 1;
        local_114 = (undefined *)0x35fccf80;
        QVariant::QVariant(aQStack_90,10,&local_60,0);
        QList<QVariant>::append((QList<QVariant> *)&local_114,aQStack_90);
        QVariant::QVariant(aQStack_a0,2,&local_118,0);
        QList<QVariant>::append((QList<QVariant> *)&local_114,aQStack_a0);
        QVariant::~QVariant(aQStack_a0);
        QVariant::~QVariant(aQStack_90);
        local_50 = (QArrayData *)QString::fromLatin1_helper("GetSessionState",0xf);
        QDBusAbstractInterface::asyncCallWithArgumentList(aQStack_110,pQVar10);
        QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_168);
        QDBusPendingReplyData::assign((QDBusPendingCall *)&local_168);
        if (local_168 != 0) {
          local_3c = 2;
          local_38 = 2;
          QDBusPendingReplyData::setMetaTypes((int)&local_168,(int *)0x2);
        }
        QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)aQStack_110);
        if (*(int *)local_50 == 0) {
LAB_0001e164:
          QArrayData::deallocate(local_50,2,4);
        }
        else if (*(int *)local_50 != -1) {
          do {
            iVar4 = *(int *)local_50;
            bVar1 = (bool)hasExclusiveAccess(local_50);
          } while (!bVar1);
          *(int *)local_50 = iVar4 + -1;
          if (iVar4 + -1 == 0) goto LAB_0001e164;
        }
        QList<QVariant>::~QList((QList<QVariant> *)&local_114);
        QDBusPendingCall::QDBusPendingCall
                  ((QDBusPendingCall *)aQStack_b0,(QDBusPendingCall *)&local_168);
        QDBusPendingReplyData::~QDBusPendingReplyData((QDBusPendingReplyData *)&local_168);
        if (*(int *)local_60 == 0) {
LAB_0001e1a0:
          QArrayData::deallocate(local_60,2,4);
        }
        else if (*(int *)local_60 != -1) {
          do {
            iVar4 = *(int *)local_60;
            bVar1 = (bool)hasExclusiveAccess(local_60);
          } while (!bVar1);
          *(int *)local_60 = iVar4 + -1;
          if (iVar4 + -1 == 0) goto LAB_0001e1a0;
        }
        pQVar10 = *(QList **)(this + 0xc);
        local_60 = (QArrayData *)QString::fromAscii_helper("DiagnosisSessionType",0x14);
        local_10c = 1;
        local_108 = (undefined *)0x35fccf80;
        QVariant::QVariant((QVariant *)&local_50,10,&local_60,0);
        QList<QVariant>::append((QList<QVariant> *)&local_108,(QVariant *)&local_50);
        QVariant::QVariant(aQStack_80,2,&local_10c,0);
        QList<QVariant>::append((QList<QVariant> *)&local_108,aQStack_80);
        QVariant::~QVariant(aQStack_80);
        QVariant::~QVariant((QVariant *)&local_50);
        local_50 = (QArrayData *)QString::fromLatin1_helper("GetSessionState",0xf);
        QDBusAbstractInterface::asyncCallWithArgumentList(aQStack_104,pQVar10);
        QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_164);
        QDBusPendingReplyData::assign((QDBusPendingCall *)&local_164);
        if (local_164 != 0) {
          local_34 = 2;
          local_30 = 2;
          QDBusPendingReplyData::setMetaTypes((int)&local_164,(int *)0x2);
        }
        QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)aQStack_104);
        if (*(int *)local_50 == 0) {
LAB_0001e2c0:
          QArrayData::deallocate(local_50,2,4);
        }
        else if (*(int *)local_50 != -1) {
          do {
            iVar4 = *(int *)local_50;
            bVar1 = (bool)hasExclusiveAccess(local_50);
          } while (!bVar1);
          *(int *)local_50 = iVar4 + -1;
          if (iVar4 + -1 == 0) goto LAB_0001e2c0;
        }
        QList<QVariant>::~QList((QList<QVariant> *)&local_108);
        QDBusPendingCall::QDBusPendingCall
                  ((QDBusPendingCall *)local_70,(QDBusPendingCall *)&local_164);
        QDBusPendingReplyData::~QDBusPendingReplyData((QDBusPendingReplyData *)&local_164);
        if (*(int *)local_60 == 0) {
LAB_0001e2fc:
          QArrayData::deallocate(local_60,2,4);
        }
        else if (*(int *)local_60 != -1) {
          do {
            iVar4 = *(int *)local_60;
            bVar1 = (bool)hasExclusiveAccess(local_60);
          } while (!bVar1);
          *(int *)local_60 = iVar4 + -1;
          if (iVar4 + -1 == 0) goto LAB_0001e2fc;
        }
        this_00 = operator_new(0xc);
        QDBusPendingCallWatcher::QDBusPendingCallWatcher
                  (this_00,(QDBusPendingCall *)aQStack_b0,(QObject *)this);
        this_01 = operator_new(0xc);
        QDBusPendingCallWatcher::QDBusPendingCallWatcher
                  (this_01,(QDBusPendingCall *)local_70,(QObject *)this);
        local_dc = 0;
        local_d4 = 0;
        local_e0 = (undefined *)0x3640a6f4;
        local_d8 = sltGetSessionState;
        puVar6 = operator_new(0x10);
        *puVar6 = 1;
        puVar6[3] = local_d4;
        puVar6[1] = QtPrivate::
                    QSlotObject<void(NSMWrapper::*)(QDBusPendingCallWatcher*),QtPrivate::List<QDBusPendingCallWatcher*>,void>
                    ::impl;
        puVar6[2] = local_d8;
        QObject::connectImpl
                  (aCStack_160,this_00,&local_e0,this,&local_d8,puVar6,0,0,(undefined *)0x3642012c);
        QMetaObject::Connection::~Connection(aCStack_160);
        local_cc = 0;
        local_c4 = 0;
        local_d0 = (undefined *)0x3640a6f4;
        local_c8 = sltGetSessionState;
        puVar6 = operator_new(0x10);
        puVar6[1] = QtPrivate::
                    QSlotObject<void(NSMWrapper::*)(QDBusPendingCallWatcher*),QtPrivate::List<QDBusPendingCallWatcher*>,void>
                    ::impl;
        puVar6[2] = local_c8;
        puVar6[3] = local_c4;
        *puVar6 = 1;
        QObject::connectImpl
                  (aCStack_15c,this_01,&local_d0,this,&local_c8,puVar6,0,0,(undefined *)0x3642012c);
        QMetaObject::Connection::~Connection(aCStack_15c);
        QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)local_70);
        QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)aQStack_b0);
      }
    }
    else {
      local_40 = "default";
      local_50 = (QArrayData *)0x2;
      local_4c = (QDBusPendingCallWatcher *)0x0;
      local_48 = (QDBusPendingCallWatcher *)0x0;
      local_44 = (QDBusPendingCallWatcher *)0x0;
      QMessageLogger::critical();
      pQVar2 = local_174;
      QString::fromUtf8_helper((char *)&local_150,0x26c78);
      QTextStream::operator<<(pQVar2,(QString *)&local_150);
      if (*(int *)local_150 == 0) {
LAB_0001d9d8:
        QArrayData::deallocate(local_150,2,4);
      }
      else if (*(int *)local_150 != -1) {
        do {
          iVar4 = *(int *)local_150;
          bVar1 = (bool)hasExclusiveAccess(local_150);
        } while (!bVar1);
        *(int *)local_150 = iVar4 + -1;
        if (iVar4 + -1 == 0) goto LAB_0001d9d8;
      }
      if (local_174[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_174,' ');
      }
      *(int *)(local_174 + 0xc) = *(int *)(local_174 + 0xc) + 1;
      QDBusPendingCall::error();
      operator<<(aQStack_170,(QDebug *)local_70,&local_60);
      QDebug::~QDebug(aQStack_170);
      if (*(int *)local_58 == 0) {
LAB_0001da48:
        QArrayData::deallocate(local_58,2,4);
      }
      else if (*(int *)local_58 != -1) {
        do {
          iVar4 = *(int *)local_58;
          bVar1 = (bool)hasExclusiveAccess(local_58);
        } while (!bVar1);
        *(int *)local_58 = iVar4 + -1;
        if (iVar4 + -1 == 0) goto LAB_0001da48;
      }
      if (*(int *)local_5c == 0) {
LAB_0001da64:
        QArrayData::deallocate(local_5c,2,4);
      }
      else if (*(int *)local_5c != -1) {
        do {
          iVar4 = *(int *)local_5c;
          bVar1 = (bool)hasExclusiveAccess(local_5c);
        } while (!bVar1);
        *(int *)local_5c = iVar4 + -1;
        if (iVar4 + -1 == 0) goto LAB_0001da64;
      }
      QDebug::~QDebug((QDebug *)local_70);
      QDebug::~QDebug((QDebug *)&local_174);
    }
LAB_0001da80:
    QObject::deleteLater();
    QDBusPendingReplyData::~QDBusPendingReplyData((QDBusPendingReplyData *)&local_178);
    goto LAB_0001da90;
  }
  local_40 = "default";
  local_50 = (QArrayData *)0x2;
  local_4c = param_1;
  local_48 = param_1;
  local_44 = param_1;
  QMessageLogger::critical();
  pQVar2 = local_70[0];
  QString::fromUtf8_helper((char *)&local_60,0x26de0);
  QTextStream::operator<<(pQVar2,(QString *)&local_60);
  if (*(int *)local_60 == 0) {
LAB_0001df84:
    QArrayData::deallocate(local_60,2,4);
  }
  else if (*(int *)local_60 != -1) {
    do {
      iVar4 = *(int *)local_60;
      bVar1 = (bool)hasExclusiveAccess(local_60);
    } while (!bVar1);
    *(int *)local_60 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_0001df84;
  }
  if (local_70[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_70[0],' ');
  }
  QDebug::~QDebug((QDebug *)local_70);
LAB_0001da90:
  if (local_2c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_0001ed34 @ 0001ed34 size=5272

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_0001ed34(QObject *param_1)

{
  QTextStream *pQVar1;
  QArrayData *pQVar2;
  QTextStream *pQVar3;
  void *pvVar4;
  undefined4 *puVar5;
  int iVar6;
  QDBusPendingCallWatcher *pQVar7;
  void *pvVar8;
  QDBusArgument *pQVar9;
  undefined *puVar10;
  QString *pQVar11;
  undefined4 uVar12;
  QList *pQVar13;
  int iVar14;
  bool bVar15;
  undefined4 local_1cc;
  QTextStream *local_1c0;
  QTextStream *local_1bc;
  QTextStream *local_1b8;
  int local_1b4;
  Connection aCStack_1b0 [4];
  QTextStream *local_1ac;
  QTextStream *local_1a8;
  QTextStream *local_1a4;
  QDBusPendingCall aQStack_1a0 [4];
  int local_19c;
  Connection aCStack_198 [4];
  int local_194;
  QArrayData *local_190;
  QArrayData *local_18c;
  QArrayData *local_188;
  undefined4 local_184;
  undefined4 local_180;
  undefined *local_17c;
  QString aQStack_178 [4];
  QArrayData *local_174;
  QArrayData *local_170;
  QArrayData *local_16c;
  undefined4 local_168;
  undefined4 local_164;
  undefined *local_160;
  QString aQStack_15c [4];
  undefined4 local_158;
  undefined4 local_154;
  undefined *local_150;
  QString aQStack_14c [4];
  code *local_148;
  undefined4 local_144;
  code *local_140;
  undefined4 local_13c;
  undefined *local_138;
  undefined4 local_134;
  code *local_130;
  undefined4 local_12c;
  undefined *local_128;
  undefined4 local_124;
  code *local_120;
  undefined4 local_11c;
  undefined *local_118 [4];
  QDBusMessage aQStack_108 [16];
  int local_f8 [4];
  int local_e8 [4];
  QVariant aQStack_d8 [16];
  QArrayData *local_c8 [4];
  QArrayData *local_b8 [4];
  QArrayData *local_a8 [4];
  QArrayData *local_98 [4];
  QArrayData *local_88 [4];
  QTextStream *local_78 [5];
  QArrayData *local_64;
  QArrayData *local_60;
  QArrayData *local_5c;
  QTextStream *local_54;
  QArrayData *local_50;
  int local_4c;
  int local_48;
  int local_44;
  char *local_40;
  undefined4 local_38;
  undefined4 local_34;
  undefined4 local_30;
  int local_2c;
  
  local_40 = "default";
  local_4c = 0;
  local_50 = (QArrayData *)0x2;
  local_2c = _DAT_34fbd0e8;
  local_48 = 0;
  local_44 = 0;
  QMessageLogger::debug();
  pQVar1 = local_78[0];
  QString::fromUtf8_helper((char *)&local_64,0x26e1c);
  QTextStream::operator<<(pQVar1,(QString *)&local_64);
  if (*(int *)local_64 == 0) {
LAB_0001edd4:
    QArrayData::deallocate(local_64,2,4);
  }
  else if (*(int *)local_64 != -1) {
    do {
      iVar6 = *(int *)local_64;
      bVar15 = (bool)hasExclusiveAccess(local_64);
    } while (!bVar15);
    *(int *)local_64 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_0001edd4;
  }
  if (local_78[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_78[0],' ');
  }
  QDebug::~QDebug((QDebug *)local_78);
  local_64 = (QArrayData *)QString::fromAscii_helper("org.genivi.NodeStateManager",0x1b);
  local_50 = (QArrayData *)QString::fromAscii_helper("/org/genivi/NodeStateManager/Consumer",0x25);
  pvVar4 = operator_new(8);
  pQVar11 = (QString *)(param_1 + 0x10);
  FUN_000230ec(pvVar4,(QString *)&local_64,(Connection *)&local_50,pQVar11,0);
  *(void **)(param_1 + 0xc) = pvVar4;
  if (*(int *)local_50 == 0) {
LAB_0001ee60:
    QArrayData::deallocate(local_50,2,4);
  }
  else if (*(int *)local_50 != -1) {
    do {
      iVar6 = *(int *)local_50;
      bVar15 = (bool)hasExclusiveAccess(local_50);
    } while (!bVar15);
    *(int *)local_50 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_0001ee60;
  }
  if (*(int *)local_64 == 0) {
LAB_0001ee7c:
    QArrayData::deallocate(local_64,2,4);
  }
  else if (*(int *)local_64 != -1) {
    do {
      iVar6 = *(int *)local_64;
      bVar15 = (bool)hasExclusiveAccess(local_64);
    } while (!bVar15);
    *(int *)local_64 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_0001ee7c;
  }
  uVar12 = *(undefined4 *)(param_1 + 0xc);
  local_148 = OrgGeniviNodeStateManagerConsumerInterface::SessionStateChanged;
  local_144 = 0;
  local_140 = NSMWrapper::sltSessionStateChanged;
  local_13c = 0;
  puVar5 = operator_new(0x10);
  *puVar5 = 1;
  puVar5[3] = local_13c;
  puVar5[1] = QtPrivate::
              QSlotObject<void(NSMWrapper::*)(QString_const&,int,int),QtPrivate::List<QString_const&,int,int>,void>
              ::impl;
  puVar5[2] = local_140;
  QObject::connectImpl
            ((Connection *)&local_50,uVar12,&local_148,param_1,&local_140,puVar5,0,0,
             &OrgGeniviNodeStateManagerConsumerInterface::staticMetaObject);
  QMetaObject::Connection::~Connection((Connection *)&local_50);
  pvVar4 = operator_new(8);
  FUN_00022f64(pvVar4,param_1);
  uVar12 = *(undefined4 *)(param_1 + 0xc);
  puVar10 = (undefined *)0x35fccf80;
  local_118[0] = puVar10;
  local_50 = (QArrayData *)QString::fromLatin1_helper("GetNodeState",0xc);
  QDBusAbstractInterface::callWithArgumentList
            (aQStack_108,uVar12,1,(Connection *)&local_50,(QList<QVariant> *)local_118);
  if (*(int *)local_50 == 0) {
LAB_0001ef88:
    QArrayData::deallocate(local_50,2,4);
  }
  else if (*(int *)local_50 != -1) {
    do {
      iVar6 = *(int *)local_50;
      bVar15 = (bool)hasExclusiveAccess(local_50);
    } while (!bVar15);
    *(int *)local_50 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_0001ef88;
  }
  iVar6 = QDBusMessage::type();
  if (iVar6 == 2) {
    QDBusMessage::arguments();
    iVar14 = *(int *)(local_e8[0] + 0xc);
    iVar6 = *(int *)(local_e8[0] + 8);
    QList<QVariant>::~QList((QList<QVariant> *)local_e8);
    if (iVar14 - iVar6 == 2) {
      QDBusMessage::arguments();
      iVar6 = *(int *)(local_f8[0] + (*(int *)(local_f8[0] + 8) + 5) * 4);
      pvVar4 = (void *)QVariant::userType();
      DataMemoryBarrier(0xf);
      if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
        QMetaObject::normalizedType((char *)local_b8);
        pvVar8 = (void *)QMetaType::registerNormalizedType
                                   (local_b8,QtMetaTypePrivate::
                                             QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                                    QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>::
                                    Construct,4,0x103,0);
        if (*(int *)local_b8[0] == 0) {
LAB_00020024:
          QArrayData::deallocate(local_b8[0],1,4);
        }
        else if (*(int *)local_b8[0] != -1) {
          do {
            iVar14 = *(int *)local_b8[0];
            bVar15 = (bool)hasExclusiveAccess(local_b8[0]);
          } while (!bVar15);
          *(int *)local_b8[0] = iVar14 + -1;
          if (iVar14 + -1 == 0) goto LAB_00020024;
        }
        DataMemoryBarrier(0xf);
        QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar8;
        if (pvVar4 == pvVar8) goto LAB_00020048;
LAB_0001ffa4:
        iVar14 = QVariant::userType();
        if (iVar14 == 2) {
          QVariant::constData();
        }
        else {
          QVariant::convert(iVar6,(void *)0x2);
        }
      }
      else {
        if (pvVar4 != QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id) goto LAB_0001ffa4;
LAB_00020048:
        DataMemoryBarrier(0xf);
        if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
          QMetaObject::normalizedType((char *)local_98);
          pvVar4 = (void *)QMetaType::registerNormalizedType
                                     (local_98,QtMetaTypePrivate::
                                               QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct
                                      ,QtMetaTypePrivate::
                                       QMetaTypeFunctionHelper<QDBusArgument,true>::Construct,4,
                                      0x103,0);
          if (*(int *)local_98[0] == 0) {
LAB_00020224:
            QArrayData::deallocate(local_98[0],1,4);
          }
          else if (*(int *)local_98[0] != -1) {
            do {
              iVar14 = *(int *)local_98[0];
              bVar15 = (bool)hasExclusiveAccess(local_98[0]);
            } while (!bVar15);
            *(int *)local_98[0] = iVar14 + -1;
            if (iVar14 + -1 == 0) goto LAB_00020224;
          }
          DataMemoryBarrier(0xf);
          QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar4;
        }
        pvVar4 = QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id;
        pvVar8 = (void *)QVariant::userType();
        if (pvVar8 == pvVar4) {
          pQVar9 = (QDBusArgument *)QVariant::constData();
          QDBusArgument::QDBusArgument((QDBusArgument *)local_c8,pQVar9);
        }
        else {
          QDBusArgument::QDBusArgument((QDBusArgument *)local_a8);
          iVar6 = QVariant::convert(iVar6,pvVar4);
          pQVar2 = local_a8[0];
          if (iVar6 == 0) {
            QDBusArgument::QDBusArgument((QDBusArgument *)local_c8);
          }
          else {
            local_a8[0] = (QArrayData *)0x0;
            local_c8[0] = pQVar2;
          }
          QDBusArgument::~QDBusArgument((QDBusArgument *)local_a8);
        }
        QDBusArgument::operator>>((QDBusArgument *)local_c8,(int *)aQStack_d8);
        QDBusArgument::~QDBusArgument((QDBusArgument *)local_c8);
      }
      QList<QVariant>::~QList((QList<QVariant> *)local_f8);
    }
  }
  QDBusError::QDBusError((QDBusError *)&local_64);
  QVariant::QVariant((QVariant *)&local_50,2,(void *)0x0);
  qDBusReplyFill(aQStack_108,(QDBusError *)&local_64,(QVariant *)&local_50);
  iVar6 = QVariant::userType();
  if (iVar6 == 2) {
    puVar5 = (undefined4 *)QVariant::constData();
    local_54 = (QTextStream *)*puVar5;
  }
  else {
    iVar6 = QVariant::convert((int)&local_50,(void *)0x2);
    if (iVar6 == 0) {
      local_54 = (QTextStream *)0x0;
    }
    else {
      local_54 = local_78[0];
    }
  }
  QVariant::~QVariant((QVariant *)&local_50);
  QDBusMessage::~QDBusMessage(aQStack_108);
  QList<QVariant>::~QList((QList<QVariant> *)local_118);
  pQVar3 = local_54;
  local_40 = "default";
  local_50 = (QArrayData *)0x2;
  local_4c = 0;
  local_48 = 0;
  local_44 = 0;
  QMessageLogger::debug();
  pQVar1 = local_1c0;
  QString::fromUtf8_helper((char *)&local_190,0x26ea8);
  QTextStream::operator<<(pQVar1,(QString *)&local_190);
  if (*(int *)local_190 == 0) {
LAB_0001f088:
    QArrayData::deallocate(local_190,2,4);
  }
  else if (*(int *)local_190 != -1) {
    do {
      iVar6 = *(int *)local_190;
      bVar15 = (bool)hasExclusiveAccess(local_190);
    } while (!bVar15);
    *(int *)local_190 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_0001f088;
  }
  if (local_1c0[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_1c0,' ');
  }
  QTextStream::operator<<(local_1c0,(int)pQVar3);
  if (local_1c0[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_1c0,' ');
  }
  QDebug::~QDebug((QDebug *)&local_1c0);
  bVar15 = (QTextStream *)0x9 < pQVar3;
  if (pQVar3 != (QTextStream *)0xa) {
    bVar15 = (QTextStream *)0x1 < pQVar3 + -6;
  }
  if (bVar15 && (pQVar3 != (QTextStream *)0xa && pQVar3 + -6 != (QTextStream *)0x2)) {
    iVar6 = QDBusConnection::registerObject(pQVar11,&DAT_00032f04,param_1,1);
    if (iVar6 == 0) {
      local_40 = "default";
      local_50 = (QArrayData *)0x2;
      local_4c = iVar6;
      local_48 = iVar6;
      local_44 = iVar6;
      QMessageLogger::critical();
      pQVar1 = local_1a8;
      QString::fromUtf8_helper((char *)&local_170,0x26fa0);
      QTextStream::operator<<(pQVar1,(QString *)&local_170);
      if (*(int *)local_170 == 0) {
LAB_0001fdbc:
        QArrayData::deallocate(local_170,2,4);
      }
      else if (*(int *)local_170 != -1) {
        do {
          iVar6 = *(int *)local_170;
          bVar15 = (bool)hasExclusiveAccess(local_170);
        } while (!bVar15);
        *(int *)local_170 = iVar6 + -1;
        if (iVar6 + -1 == 0) goto LAB_0001fdbc;
      }
      if (local_1a8[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_1a8,' ');
      }
      QDebug::putString((QChar *)&local_1a8,DAT_00032f04 + *(int *)(DAT_00032f04 + 0xc));
      if (local_1a8[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_1a8,' ');
      }
      local_1cc = 0;
      QDebug::~QDebug((QDebug *)&local_1a8);
    }
    else {
      local_4c = QDBusConnection::registerService(pQVar11);
      if (local_4c == 0) {
        local_40 = "default";
        local_50 = (QArrayData *)0x2;
        local_48 = local_4c;
        local_44 = local_4c;
        QMessageLogger::critical();
        pQVar1 = local_1ac;
        QString::fromUtf8_helper((char *)&local_174,0x26f5c);
        QTextStream::operator<<(pQVar1,(QString *)&local_174);
        if (*(int *)local_174 == 0) {
LAB_0001f44c:
          QArrayData::deallocate(local_174,2,4);
        }
        else if (*(int *)local_174 != -1) {
          do {
            iVar6 = *(int *)local_174;
            bVar15 = (bool)hasExclusiveAccess(local_174);
          } while (!bVar15);
          *(int *)local_174 = iVar6 + -1;
          if (iVar6 + -1 == 0) goto LAB_0001f44c;
        }
        if (local_1ac[0x14] != (QTextStream)0x0) {
          QTextStream::operator<<(local_1ac,' ');
        }
        QDebug::putString((QChar *)&local_1ac,DAT_00032f00 + *(int *)(DAT_00032f00 + 0xc));
        if (local_1ac[0x14] != (QTextStream)0x0) {
          QTextStream::operator<<(local_1ac,' ');
        }
        local_1cc = 0;
        QDebug::~QDebug((QDebug *)&local_1ac);
      }
      else {
        local_40 = "default";
        local_50 = (QArrayData *)0x2;
        local_4c = 0;
        local_48 = 0;
        local_44 = 0;
        QMessageLogger::debug();
        pQVar1 = local_1b8;
        QString::fromUtf8_helper((char *)&local_188,0x26f08);
        QTextStream::operator<<(pQVar1,(QString *)&local_188);
        if (*(int *)local_188 == 0) {
LAB_0001fb50:
          QArrayData::deallocate(local_188,2,4);
        }
        else if (*(int *)local_188 != -1) {
          do {
            iVar6 = *(int *)local_188;
            bVar15 = (bool)hasExclusiveAccess(local_188);
          } while (!bVar15);
          *(int *)local_188 = iVar6 + -1;
          if (iVar6 + -1 == 0) goto LAB_0001fb50;
        }
        if (local_1b8[0x14] != (QTextStream)0x0) {
          QTextStream::operator<<(local_1b8,' ');
        }
        QDebug::~QDebug((QDebug *)&local_1b8);
        local_184 = 1;
        local_180 = 5000;
        pQVar13 = *(QList **)(param_1 + 0xc);
        local_17c = puVar10;
        QVariant::QVariant((QVariant *)local_e8,10,&DAT_00032f00,0);
        QList<QVariant>::append((QList<QVariant> *)&local_17c,(QVariant *)local_e8);
        QVariant::QVariant((QVariant *)local_f8,10,&DAT_00032f04,0);
        QList<QVariant>::append((QList<QVariant> *)&local_17c,(QVariant *)local_f8);
        QVariant::QVariant((QVariant *)aQStack_108,3,&local_184,0);
        QList<QVariant>::append((QList<QVariant> *)&local_17c,(QVariant *)aQStack_108);
        QVariant::QVariant((QVariant *)local_118,3,&local_180,0);
        QList<QVariant>::append((QList<QVariant> *)&local_17c,(QVariant *)local_118);
        QVariant::~QVariant((QVariant *)local_118);
        QVariant::~QVariant((QVariant *)aQStack_108);
        QVariant::~QVariant((QVariant *)local_f8);
        QVariant::~QVariant((QVariant *)local_e8);
        local_50 = (QArrayData *)QString::fromLatin1_helper("RegisterShutdownClient",0x16);
        QDBusAbstractInterface::asyncCallWithArgumentList(aQStack_178,pQVar13);
        QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_1b4);
        QDBusPendingReplyData::assign((QDBusPendingCall *)&local_1b4);
        if (local_1b4 != 0) {
          local_38 = 2;
          QDBusPendingReplyData::setMetaTypes((int)&local_1b4,(int *)0x1);
        }
        QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)aQStack_178);
        if (*(int *)local_50 == 0) {
LAB_0001fcd0:
          QArrayData::deallocate(local_50,2,4);
        }
        else if (*(int *)local_50 != -1) {
          do {
            iVar6 = *(int *)local_50;
            bVar15 = (bool)hasExclusiveAccess(local_50);
          } while (!bVar15);
          *(int *)local_50 = iVar6 + -1;
          if (iVar6 + -1 == 0) goto LAB_0001fcd0;
        }
        QList<QVariant>::~QList((QList<QVariant> *)&local_17c);
        QDBusPendingCall::QDBusPendingCall
                  ((QDBusPendingCall *)&local_50,(QDBusPendingCall *)&local_1b4);
        QDBusPendingReplyData::~QDBusPendingReplyData((QDBusPendingReplyData *)&local_1b4);
        pQVar7 = operator_new(0xc);
        QDBusPendingCallWatcher::QDBusPendingCallWatcher
                  (pQVar7,(QDBusPendingCall *)&local_50,param_1);
        local_138 = (undefined *)0x3640a6f4;
        local_134 = 0;
        local_130 = NSMWrapper::sltShutdownObjectRegistered;
        local_12c = 0;
        puVar5 = operator_new(0x10);
        *puVar5 = 1;
        puVar5[2] = local_130;
        puVar5[1] = QtPrivate::
                    QSlotObject<void(NSMWrapper::*)(QDBusPendingCallWatcher*),QtPrivate::List<QDBusPendingCallWatcher*>,void>
                    ::impl;
        puVar5[3] = local_12c;
        QObject::connectImpl
                  (aCStack_1b0,pQVar7,&local_138,param_1,&local_130,puVar5,0,0,
                   (undefined *)0x3642012c);
        QMetaObject::Connection::~Connection(aCStack_1b0);
        QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)&local_50);
        local_1cc = 1;
      }
    }
    local_40 = "default";
    local_50 = (QArrayData *)0x2;
    local_4c = 0;
    local_48 = 0;
    local_44 = 0;
    QMessageLogger::debug();
    pQVar1 = local_1a4;
    QString::fromUtf8_helper((char *)&local_16c,0x26fe0);
    QTextStream::operator<<(pQVar1,(QString *)&local_16c);
    if (*(int *)local_16c == 0) {
LAB_0001f514:
      QArrayData::deallocate(local_16c,2,4);
    }
    else if (*(int *)local_16c != -1) {
      do {
        iVar6 = *(int *)local_16c;
        bVar15 = (bool)hasExclusiveAccess(local_16c);
      } while (!bVar15);
      *(int *)local_16c = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0001f514;
    }
    if (local_1a4[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_1a4,' ');
    }
    QDebug::~QDebug((QDebug *)&local_1a4);
    pQVar13 = *(QList **)(param_1 + 0xc);
    local_88[0] = (QArrayData *)QString::fromAscii_helper("HmiSessionState",0xf);
    local_78[0] = (QTextStream *)QString::fromAscii_helper("HmiLc",5);
    local_168 = 1;
    local_164 = 1;
    local_160 = puVar10;
    QVariant::QVariant((QVariant *)local_a8,10,(QVariant *)local_88,0);
    QList<QVariant>::append((QList<QVariant> *)&local_160,(QVariant *)local_a8);
    QVariant::QVariant((QVariant *)local_b8,10,local_78,0);
    QList<QVariant>::append((QList<QVariant> *)&local_160,(QVariant *)local_b8);
    QVariant::QVariant((QVariant *)local_c8,2,&local_168,0);
    QList<QVariant>::append((QList<QVariant> *)&local_160,(QVariant *)local_c8);
    QVariant::QVariant(aQStack_d8,2,&local_164,0);
    QList<QVariant>::append((QList<QVariant> *)&local_160,aQStack_d8);
    QVariant::~QVariant(aQStack_d8);
    QVariant::~QVariant((QVariant *)local_c8);
    QVariant::~QVariant((QVariant *)local_b8);
    QVariant::~QVariant((QVariant *)local_a8);
    local_50 = (QArrayData *)QString::fromLatin1_helper("RegisterSession",0xf);
    QDBusAbstractInterface::asyncCallWithArgumentList(aQStack_15c,pQVar13);
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_19c);
    QDBusPendingReplyData::assign((QDBusPendingCall *)&local_19c);
    if (local_19c != 0) {
      local_34 = 2;
      QDBusPendingReplyData::setMetaTypes((int)&local_19c,(int *)0x1);
    }
    QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)aQStack_15c);
    if (*(int *)local_50 == 0) {
LAB_0001f6c0:
      QArrayData::deallocate(local_50,2,4);
    }
    else if (*(int *)local_50 != -1) {
      do {
        iVar6 = *(int *)local_50;
        bVar15 = (bool)hasExclusiveAccess(local_50);
      } while (!bVar15);
      *(int *)local_50 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0001f6c0;
    }
    QList<QVariant>::~QList((QList<QVariant> *)&local_160);
    QDBusPendingCall::QDBusPendingCall(aQStack_1a0,(QDBusPendingCall *)&local_19c);
    QDBusPendingReplyData::~QDBusPendingReplyData((QDBusPendingReplyData *)&local_19c);
    if (*(int *)local_78[0] == 0) {
LAB_0001f6fc:
      QArrayData::deallocate((QArrayData *)local_78[0],2,4);
    }
    else if (*(int *)local_78[0] != -1) {
      do {
        iVar6 = *(int *)local_78[0];
        bVar15 = (bool)hasExclusiveAccess(local_78[0]);
      } while (!bVar15);
      *(int *)local_78[0] = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0001f6fc;
    }
    if (*(int *)local_88[0] == 0) {
LAB_0001f718:
      QArrayData::deallocate(local_88[0],2,4);
    }
    else if (*(int *)local_88[0] != -1) {
      do {
        iVar6 = *(int *)local_88[0];
        bVar15 = (bool)hasExclusiveAccess(local_88[0]);
      } while (!bVar15);
      *(int *)local_88[0] = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0001f718;
    }
    pQVar7 = operator_new(0xc);
    QDBusPendingCallWatcher::QDBusPendingCallWatcher(pQVar7,aQStack_1a0,param_1);
    local_128 = (undefined *)0x3640a6f4;
    local_124 = 0;
    local_120 = NSMWrapper::sltSessionRegistered;
    local_11c = 0;
    puVar5 = operator_new(0x10);
    *puVar5 = 1;
    puVar5[3] = local_11c;
    puVar5[1] = QtPrivate::
                QSlotObject<void(NSMWrapper::*)(QDBusPendingCallWatcher*),QtPrivate::List<QDBusPendingCallWatcher*>,void>
                ::impl;
    puVar5[2] = local_120;
    QObject::connectImpl
              (aCStack_198,pQVar7,&local_128,param_1,&local_120,puVar5,0,0,(undefined *)0x3642012c);
    QMetaObject::Connection::~Connection(aCStack_198);
    pQVar13 = *(QList **)(param_1 + 0xc);
    local_b8[0] = (QArrayData *)QString::fromAscii_helper("ForegroundLUCRegisterSession",0x1c);
    local_a8[0] = (QArrayData *)QString::fromAscii_helper("HmiLc",5);
    local_158 = 1;
    local_154 = 1;
    local_150 = puVar10;
    QVariant::QVariant((QVariant *)&local_50,10,(QVariant *)local_b8,0);
    QList<QVariant>::append((QList<QVariant> *)&local_150,(QVariant *)&local_50);
    QVariant::QVariant((QVariant *)local_78,10,(QVariant *)local_a8,0);
    QList<QVariant>::append((QList<QVariant> *)&local_150,(QVariant *)local_78);
    QVariant::QVariant((QVariant *)local_88,2,&local_158,0);
    QList<QVariant>::append((QList<QVariant> *)&local_150,(QVariant *)local_88);
    QVariant::QVariant((QVariant *)local_98,2,&local_154,0);
    QList<QVariant>::append((QList<QVariant> *)&local_150,(QVariant *)local_98);
    QVariant::~QVariant((QVariant *)local_98);
    QVariant::~QVariant((QVariant *)local_88);
    QVariant::~QVariant((QVariant *)local_78);
    QVariant::~QVariant((QVariant *)&local_50);
    local_50 = (QArrayData *)QString::fromLatin1_helper("RegisterSession",0xf);
    QDBusAbstractInterface::asyncCallWithArgumentList(aQStack_14c,pQVar13);
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_194);
    QDBusPendingReplyData::assign((QDBusPendingCall *)&local_194);
    if (local_194 != 0) {
      local_30 = 2;
      QDBusPendingReplyData::setMetaTypes((int)&local_194,(int *)0x1);
    }
    QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)aQStack_14c);
    if (*(int *)local_50 == 0) {
LAB_0001f938:
      QArrayData::deallocate(local_50,2,4);
    }
    else if (*(int *)local_50 != -1) {
      do {
        iVar6 = *(int *)local_50;
        bVar15 = (bool)hasExclusiveAccess(local_50);
      } while (!bVar15);
      *(int *)local_50 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0001f938;
    }
    QList<QVariant>::~QList((QList<QVariant> *)&local_150);
    QDBusPendingReplyData::~QDBusPendingReplyData((QDBusPendingReplyData *)&local_194);
    if (*(int *)local_a8[0] == 0) {
LAB_0001f964:
      QArrayData::deallocate(local_a8[0],2,4);
    }
    else if (*(int *)local_a8[0] != -1) {
      do {
        iVar6 = *(int *)local_a8[0];
        bVar15 = (bool)hasExclusiveAccess(local_a8[0]);
      } while (!bVar15);
      *(int *)local_a8[0] = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0001f964;
    }
    if (*(int *)local_b8[0] == 0) {
LAB_0001f980:
      QArrayData::deallocate(local_b8[0],2,4);
    }
    else if (*(int *)local_b8[0] != -1) {
      do {
        iVar6 = *(int *)local_b8[0];
        bVar15 = (bool)hasExclusiveAccess(local_b8[0]);
      } while (!bVar15);
      *(int *)local_b8[0] = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0001f980;
    }
    QDBusPendingCall::~QDBusPendingCall(aQStack_1a0);
    iVar6 = *(int *)local_5c;
    if (iVar6 != 0) goto LAB_0001f9a8;
LAB_0001f178:
    QArrayData::deallocate(local_5c,2,4);
  }
  else {
    local_40 = "default";
    local_50 = (QArrayData *)0x2;
    local_4c = 0;
    local_48 = 0;
    local_44 = 0;
    QMessageLogger::debug();
    pQVar1 = local_1bc;
    QString::fromUtf8_helper((char *)&local_18c,0x26ed4);
    QTextStream::operator<<(pQVar1,(QString *)&local_18c);
    if (*(int *)local_18c == 0) {
LAB_0001f140:
      QArrayData::deallocate(local_18c,2,4);
    }
    else if (*(int *)local_18c != -1) {
      do {
        iVar6 = *(int *)local_18c;
        bVar15 = (bool)hasExclusiveAccess(local_18c);
      } while (!bVar15);
      *(int *)local_18c = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0001f140;
    }
    if (local_1bc[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_1bc,' ');
    }
    local_1cc = 0;
    QDebug::~QDebug((QDebug *)&local_1bc);
    iVar6 = *(int *)local_5c;
    if (iVar6 == 0) goto LAB_0001f178;
LAB_0001f9a8:
    if (iVar6 != -1) {
      do {
        iVar6 = *(int *)local_5c;
        bVar15 = (bool)hasExclusiveAccess(local_5c);
      } while (!bVar15);
      *(int *)local_5c = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_0001f178;
    }
  }
  if (*(int *)local_60 != 0) {
    if (*(int *)local_60 == -1) goto LAB_0001f1a0;
    do {
      iVar6 = *(int *)local_60;
      bVar15 = (bool)hasExclusiveAccess(local_60);
    } while (!bVar15);
    *(int *)local_60 = iVar6 + -1;
    if (iVar6 + -1 != 0) goto LAB_0001f1a0;
  }
  QArrayData::deallocate(local_60,2,4);
LAB_0001f1a0:
  if (local_2c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(local_1cc);
  }
  return;
}



//==== impl @ 00020570 size=244

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QtPrivate::QSlotObject<void (NSMWrapper::*)(QDBusPendingCallWatcher*),
   QtPrivate::List<QDBusPendingCallWatcher*>, void>::impl(int, QtPrivate::QSlotObjectBase*,
   QObject*, void**, bool*) */

void QtPrivate::
     QSlotObject<void(NSMWrapper::*)(QDBusPendingCallWatcher*),QtPrivate::List<QDBusPendingCallWatcher*>,void>
     ::impl(int param_1,QSlotObjectBase *param_2,QObject *param_3,void **param_4,bool *param_5)

{
  int iVar1;
  int iVar2;
  QObject *pQVar3;
  bool bVar4;
  code *pcVar5;
  
  iVar2 = _DAT_34fbd0e8;
  if (param_1 == 1) {
    pQVar3 = *(QObject **)(param_2 + 0xc);
    pcVar5 = *(code **)(param_2 + 8);
    bVar4 = ((uint)pQVar3 & 1) == 0;
    if (bVar4) {
      pQVar3 = param_3 + ((int)pQVar3 >> 1);
    }
    iVar1 = (int)pQVar3 >> 1;
    if (!bVar4) {
      pQVar3 = param_3 + iVar1;
      pcVar5 = *(code **)(pcVar5 + *(int *)(param_3 + iVar1));
    }
    (*pcVar5)(pQVar3,*(undefined4 *)param_4[1]);
    goto LAB_000205ac;
  }
  if (param_1 != 2) {
    if ((param_1 == 0) && (param_2 != (QSlotObjectBase *)0x0)) {
      operator_delete(param_2);
      return;
    }
    goto LAB_000205ac;
  }
  if (*param_4 == *(void **)(param_2 + 8)) {
    if (param_4[1] == *(void **)(param_2 + 0xc)) {
      bVar4 = true;
    }
    else {
      if (*param_4 != (void *)0x0) goto LAB_000205fc;
      bVar4 = false;
      if (((uint)*(void **)(param_2 + 0xc) & 1) == 0) {
        bVar4 = (bool)((byte)param_4[1] & 1 ^ 1);
      }
    }
  }
  else {
LAB_000205fc:
    bVar4 = false;
  }
  *param_5 = bVar4;
LAB_000205ac:
  if (iVar2 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== impl @ 0002066c size=256

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QtPrivate::QSlotObject<void (NSMWrapper::*)(QString const&, int, int), QtPrivate::List<QString
   const&, int, int>, void>::impl(int, QtPrivate::QSlotObjectBase*, QObject*, void**, bool*) */

void QtPrivate::
     QSlotObject<void(NSMWrapper::*)(QString_const&,int,int),QtPrivate::List<QString_const&,int,int>,void>
     ::impl(int param_1,QSlotObjectBase *param_2,QObject *param_3,void **param_4,bool *param_5)

{
  int iVar1;
  QObject *pQVar2;
  bool bVar3;
  code *pcVar4;
  
  iVar1 = _DAT_34fbd0e8;
  if (param_1 == 1) {
    pQVar2 = *(QObject **)(param_2 + 0xc);
    pcVar4 = *(code **)(param_2 + 8);
    bVar3 = ((uint)pQVar2 & 1) == 0;
    if (bVar3) {
      pQVar2 = param_3 + ((int)pQVar2 >> 1);
    }
    if (!bVar3) {
      param_2 = *(QSlotObjectBase **)(param_3 + ((int)pQVar2 >> 1));
      pQVar2 = param_3 + ((int)pQVar2 >> 1);
    }
    if (!bVar3) {
      pcVar4 = *(code **)(param_2 + (int)pcVar4);
    }
    (*pcVar4)(pQVar2,param_4[1],*(undefined4 *)param_4[2],*(undefined4 *)param_4[3]);
    goto LAB_000206a8;
  }
  if (param_1 != 2) {
    if ((param_1 == 0) && (param_2 != (QSlotObjectBase *)0x0)) {
      operator_delete(param_2);
      return;
    }
    goto LAB_000206a8;
  }
  if (*param_4 == *(void **)(param_2 + 8)) {
    if (param_4[1] == *(void **)(param_2 + 0xc)) {
      bVar3 = true;
    }
    else {
      if (*param_4 != (void *)0x0) goto LAB_000206f8;
      bVar3 = false;
      if (((uint)*(void **)(param_2 + 0xc) & 1) == 0) {
        bVar3 = (bool)((byte)param_4[1] & 1 ^ 1);
      }
    }
  }
  else {
LAB_000206f8:
    bVar3 = false;
  }
  *param_5 = bVar3;
LAB_000206a8:
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== QString @ 00020774 size=108

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* QString::QString(char const*) */

void __thiscall QString::QString(QString *this,char *param_1)

{
  int iVar1;
  size_t sVar2;
  undefined4 uVar3;
  
  iVar1 = _DAT_34fbd0e8;
  if (param_1 == (char *)0x0) {
    sVar2 = 0xffffffff;
  }
  else {
    sVar2 = strlen(param_1);
  }
  uVar3 = ::QString::fromAscii_helper(param_1,sVar2);
  *(undefined4 *)this = uVar3;
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== NodeApplicationMode @ 00020864 size=104

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* OrgGeniviNodeStateManagerConsumerInterface::NodeApplicationMode(int) */

void __thiscall
OrgGeniviNodeStateManagerConsumerInterface::NodeApplicationMode
          (OrgGeniviNodeStateManagerConsumerInterface *this,int param_1)

{
  int local_24 [2];
  void *local_1c;
  int *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_24;
  local_14 = _DAT_34fbd0e8;
  local_24[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,&local_1c);
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== NodeState @ 000208d8 size=104

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* OrgGeniviNodeStateManagerConsumerInterface::NodeState(int) */

void __thiscall
OrgGeniviNodeStateManagerConsumerInterface::NodeState
          (OrgGeniviNodeStateManagerConsumerInterface *this,int param_1)

{
  int local_24 [2];
  void *local_1c;
  int *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_24;
  local_14 = _DAT_34fbd0e8;
  local_24[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,1,&local_1c);
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== SessionStateChanged @ 0002094c size=112

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* OrgGeniviNodeStateManagerConsumerInterface::SessionStateChanged(QString const&, int, int) */

void __thiscall
OrgGeniviNodeStateManagerConsumerInterface::SessionStateChanged
          (OrgGeniviNodeStateManagerConsumerInterface *this,QString *param_1,int param_2,int param_3
          )

{
  int local_30;
  int local_2c [2];
  void *local_24;
  QString *local_20;
  int *local_1c;
  undefined1 *local_18;
  int local_14;
  
  local_18 = (undefined1 *)&local_30;
  local_14 = _DAT_34fbd0e8;
  local_24 = (void *)0x0;
  local_1c = local_2c;
  local_30 = param_3;
  local_2c[0] = param_2;
  local_20 = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,2,&local_24);
  if (local_14 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_000209c8 @ 000209c8 size=7932

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_000209c8(OrgGeniviNodeStateManagerConsumerInterface *param_1,int param_2,undefined4 param_3
                 ,undefined4 *param_4)

{
  bool bVar1;
  void *pvVar2;
  undefined4 *puVar3;
  QDBusArgument *pQVar4;
  QArrayData *pQVar5;
  undefined *puVar6;
  QDBusPendingCall *pQVar7;
  undefined4 *puVar8;
  int iVar9;
  void *pvVar10;
  QDBusError *this;
  code *pcVar11;
  int iVar12;
  QDBusArgument *local_b0;
  undefined4 local_a8;
  undefined *local_a4;
  undefined4 local_a0;
  int local_9c;
  undefined *local_98;
  QArrayData *local_94;
  undefined *local_90;
  QArrayData *local_8c;
  undefined *local_88;
  QArrayData *local_84;
  QArrayData *local_80;
  QArrayData *local_7c;
  undefined *local_78 [4];
  QArrayData *local_68 [4];
  QArrayData *local_58 [4];
  QArrayData *local_48;
  QArrayData *local_44;
  QArrayData *local_40;
  QArrayData *local_38;
  undefined4 local_34;
  undefined4 local_30;
  int local_2c;
  
  local_2c = _DAT_34fbd0e8;
  if (param_2 != 0) {
    if (param_2 == 10) {
      puVar8 = (undefined4 *)param_4[1];
      param_4 = (undefined4 *)*param_4;
      if (((code *)*puVar8 == OrgGeniviNodeStateManagerConsumerInterface::NodeApplicationMode) &&
         (puVar8[1] == 0)) {
        *param_4 = 0;
      }
      pcVar11 = (code *)*puVar8;
      if (pcVar11 == OrgGeniviNodeStateManagerConsumerInterface::NodeState) {
        if (puVar8[1] != 0) goto switchD_000209fc_default;
        *param_4 = 1;
        pcVar11 = (code *)*puVar8;
      }
      if ((pcVar11 == OrgGeniviNodeStateManagerConsumerInterface::SessionStateChanged) &&
         (puVar8[1] == 0)) {
        *param_4 = 2;
      }
      goto switchD_000209fc_default;
    }
    if (param_2 != 1) goto switchD_000209fc_default;
    param_4 = (undefined4 *)*param_4;
    switch(param_3) {
    case 0:
      QObject::property((char *)&local_48);
      iVar9 = QVariant::userType();
      if (iVar9 != 2) {
        iVar9 = QVariant::convert((int)&local_48,(void *)0x2);
        break;
      }
      puVar8 = (undefined4 *)QVariant::constData();
LAB_00022224:
      pQVar5 = (QArrayData *)*puVar8;
      goto LAB_00020cd4;
    case 1:
      QObject::property((char *)&local_48);
      iVar9 = QVariant::userType();
      if (iVar9 == 2) {
        puVar8 = (undefined4 *)QVariant::constData();
        goto LAB_00022224;
      }
      iVar9 = QVariant::convert((int)&local_48,(void *)0x2);
      break;
    case 2:
      QObject::property((char *)&local_48);
      iVar9 = QVariant::userType();
      if (iVar9 == 2) {
        puVar8 = (undefined4 *)QVariant::constData();
        goto LAB_00022224;
      }
      iVar9 = QVariant::convert((int)&local_48,(void *)0x2);
      break;
    case 3:
      QObject::property((char *)&local_48);
      iVar9 = QVariant::userType();
      if (iVar9 == 2) {
        puVar8 = (undefined4 *)QVariant::constData();
        goto LAB_00022224;
      }
      iVar9 = QVariant::convert((int)&local_48,(void *)0x2);
      break;
    default:
      goto switchD_000209fc_default;
    }
    if (iVar9 == 0) {
      pQVar5 = (QArrayData *)0x0;
    }
    else {
      pQVar5 = local_58[0];
    }
LAB_00020cd4:
    QVariant::~QVariant((QVariant *)&local_48);
    *param_4 = pQVar5;
    goto switchD_000209fc_default;
  }
  switch(param_3) {
  case 0:
    OrgGeniviNodeStateManagerConsumerInterface::NodeApplicationMode(param_1,*(int *)param_4[1]);
    break;
  case 1:
    OrgGeniviNodeStateManagerConsumerInterface::NodeState(param_1,*(int *)param_4[1]);
    break;
  case 2:
    OrgGeniviNodeStateManagerConsumerInterface::SessionStateChanged
              (param_1,(QString *)param_4[1],*(int *)param_4[2],*(int *)param_4[3]);
    break;
  case 3:
    local_68[0] = (QArrayData *)(undefined *)0x35fccf80;
    local_58[0] = (QArrayData *)QString::fromLatin1_helper("GetAppHealthCount",0x11);
    QDBusAbstractInterface::asyncCallWithArgumentList((QString *)&local_48,(QList *)param_1);
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)local_78);
    QDBusPendingReplyData::assign((QDBusPendingCall *)local_78);
    if (local_78[0] != (undefined *)0x0) {
      local_34 = 3;
      QDBusPendingReplyData::setMetaTypes((int)local_78,(int *)0x1);
    }
    QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)&local_48);
    if (*(int *)local_58[0] == 0) {
LAB_00021c88:
      QArrayData::deallocate(local_58[0],2,4);
    }
    else if (*(int *)local_58[0] != -1) {
      do {
        iVar9 = *(int *)local_58[0];
        bVar1 = (bool)hasExclusiveAccess(local_58[0]);
      } while (!bVar1);
      *(int *)local_58[0] = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_00021c88;
    }
    QList<QVariant>::~QList((QList<QVariant> *)local_68);
    pQVar7 = (QDBusPendingCall *)*param_4;
    if ((pQVar7 != (QDBusPendingCall *)0x0) &&
       (QDBusPendingReplyData::assign(pQVar7), *(int *)pQVar7 != 0)) {
      local_34 = 3;
      QDBusPendingReplyData::setMetaTypes((int)pQVar7,(int *)0x1);
    }
    goto LAB_0002181c;
  case 4:
    local_68[0] = (QArrayData *)(undefined *)0x35fccf80;
    local_58[0] = (QArrayData *)QString::fromLatin1_helper("GetApplicationMode",0x12);
    QDBusAbstractInterface::asyncCallWithArgumentList((QString *)&local_48,(QList *)param_1);
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)local_78);
    QDBusPendingReplyData::assign((QDBusPendingCall *)local_78);
    if (local_78[0] != (undefined *)0x0) {
      local_34 = 2;
      local_30 = 2;
      QDBusPendingReplyData::setMetaTypes((int)local_78,(int *)0x2);
    }
    QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)&local_48);
    if (*(int *)local_58[0] == 0) {
LAB_00021e7c:
      QArrayData::deallocate(local_58[0],2,4);
    }
    else if (*(int *)local_58[0] != -1) {
      do {
        iVar9 = *(int *)local_58[0];
        bVar1 = (bool)hasExclusiveAccess(local_58[0]);
      } while (!bVar1);
      *(int *)local_58[0] = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_00021e7c;
    }
    QList<QVariant>::~QList((QList<QVariant> *)local_68);
    pQVar7 = (QDBusPendingCall *)*param_4;
    if ((pQVar7 != (QDBusPendingCall *)0x0) &&
       (QDBusPendingReplyData::assign(pQVar7), *(int *)pQVar7 != 0)) {
      local_34 = 2;
      local_30 = 2;
      QDBusPendingReplyData::setMetaTypes((int)pQVar7,(int *)0x2);
    }
    goto LAB_0002181c;
  case 5:
    puVar8 = (undefined4 *)param_4[1];
    local_98 = (undefined *)0x35fccf80;
    local_48 = (QArrayData *)QString::fromLatin1_helper("GetApplicationMode",0x12);
    QDBusAbstractInterface::callWithArgumentList
              ((QDBusMessage *)&local_94,param_1,1,(QDBusError *)&local_48,
               (QList<QVariant> *)&local_98);
    if (*(int *)local_48 == 0) {
LAB_00021d38:
      QArrayData::deallocate(local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar9 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_00021d38;
    }
    iVar9 = QDBusMessage::type();
    if (iVar9 == 2) {
      QDBusMessage::arguments();
      iVar12 = *(int *)(local_8c + 0xc);
      iVar9 = *(int *)(local_8c + 8);
      QList<QVariant>::~QList((QList<QVariant> *)&local_8c);
      if (iVar12 - iVar9 == 2) {
        QDBusMessage::arguments();
        iVar9 = *(int *)(local_90 + (*(int *)(local_90 + 8) + 5) * 4);
        pvVar10 = (void *)QVariant::userType();
        DataMemoryBarrier(0xf);
        if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
          QMetaObject::normalizedType((char *)&local_80);
          pvVar2 = (void *)QMetaType::registerNormalizedType
                                     (&local_80,
                                      QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>
                                      ::Destruct,
                                      QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>
                                      ::Construct,4,0x103,0);
          if (*(int *)local_80 == 0) {
LAB_00022514:
            QArrayData::deallocate(local_80,1,4);
          }
          else if (*(int *)local_80 != -1) {
            do {
              iVar12 = *(int *)local_80;
              bVar1 = (bool)hasExclusiveAccess(local_80);
            } while (!bVar1);
            *(int *)local_80 = iVar12 + -1;
            if (iVar12 + -1 == 0) goto LAB_00022514;
          }
          DataMemoryBarrier(0xf);
          QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar2;
        }
        if (pvVar10 == QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id) {
          pvVar10 = (void *)QMetaTypeId<QDBusArgument>::qt_metatype_id();
          pvVar2 = (void *)QVariant::userType();
          if (pvVar10 == pvVar2) {
            pQVar4 = (QDBusArgument *)QVariant::constData();
            QDBusArgument::QDBusArgument((QDBusArgument *)&local_84,pQVar4);
          }
          else {
            QDBusArgument::QDBusArgument((QDBusArgument *)&local_7c);
            iVar9 = QVariant::convert(iVar9,pvVar10);
            pQVar5 = local_7c;
            if (iVar9 == 0) {
              QDBusArgument::QDBusArgument((QDBusArgument *)&local_84);
            }
            else {
              local_7c = (QArrayData *)0x0;
              local_84 = pQVar5;
            }
            QDBusArgument::~QDBusArgument((QDBusArgument *)&local_7c);
          }
          QDBusArgument::operator>>((QDBusArgument *)&local_84,(int *)&local_88);
          puVar6 = local_88;
          QDBusArgument::~QDBusArgument((QDBusArgument *)&local_84);
        }
        else {
          iVar12 = QVariant::userType();
          if (iVar12 == 2) {
            puVar3 = (undefined4 *)QVariant::constData();
            puVar6 = (undefined *)*puVar3;
          }
          else {
            iVar9 = QVariant::convert(iVar9,(void *)0x2);
            if (iVar9 == 0) {
              puVar6 = (undefined *)0x0;
            }
            else {
              puVar6 = local_78[0];
            }
          }
        }
        *puVar8 = puVar6;
        QList<QVariant>::~QList((QList<QVariant> *)&local_90);
      }
    }
    QDBusError::QDBusError((QDBusError *)&local_48);
    QVariant::QVariant((QVariant *)local_58,2,(void *)0x0);
    qDBusReplyFill((QDBusMessage *)&local_94,(QDBusError *)&local_48,(QVariant *)local_58);
    iVar9 = QVariant::userType();
    if (iVar9 == 2) {
      puVar8 = (undefined4 *)QVariant::constData();
      local_38 = (QArrayData *)*puVar8;
    }
    else {
      iVar9 = QVariant::convert((int)local_58,(void *)0x2);
      if (iVar9 == 0) {
        local_38 = (QArrayData *)0x0;
      }
      else {
        local_38 = local_68[0];
      }
    }
    QVariant::~QVariant((QVariant *)local_58);
    QDBusMessage::~QDBusMessage((QDBusMessage *)&local_94);
    QList<QVariant>::~QList((QList<QVariant> *)&local_98);
    this = (QDBusError *)*param_4;
    if (this != (QDBusError *)0x0) {
      QDBusError::operator=(this,(QDBusError *)&local_48);
LAB_00020bb4:
      *(QArrayData **)(this + 0x10) = local_38;
    }
    goto LAB_00020bbc;
  case 6:
    local_68[0] = (QArrayData *)(undefined *)0x35fccf80;
    local_58[0] = (QArrayData *)QString::fromLatin1_helper("GetInterfaceVersion",0x13);
    QDBusAbstractInterface::asyncCallWithArgumentList((QString *)&local_48,(QList *)param_1);
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)local_78);
    QDBusPendingReplyData::assign((QDBusPendingCall *)local_78);
    if (local_78[0] != (undefined *)0x0) {
      local_34 = 3;
      QDBusPendingReplyData::setMetaTypes((int)local_78,(int *)0x1);
    }
    QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)&local_48);
    if (*(int *)local_58[0] == 0) {
LAB_000218bc:
      QArrayData::deallocate(local_58[0],2,4);
    }
    else if (*(int *)local_58[0] != -1) {
      do {
        iVar9 = *(int *)local_58[0];
        bVar1 = (bool)hasExclusiveAccess(local_58[0]);
      } while (!bVar1);
      *(int *)local_58[0] = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_000218bc;
    }
    QList<QVariant>::~QList((QList<QVariant> *)local_68);
    pQVar7 = (QDBusPendingCall *)*param_4;
    if ((pQVar7 != (QDBusPendingCall *)0x0) &&
       (QDBusPendingReplyData::assign(pQVar7), *(int *)pQVar7 != 0)) {
      local_34 = 3;
      QDBusPendingReplyData::setMetaTypes((int)pQVar7,(int *)0x1);
    }
    goto LAB_0002181c;
  case 7:
    local_68[0] = (QArrayData *)(undefined *)0x35fccf80;
    local_58[0] = (QArrayData *)QString::fromLatin1_helper("GetNodeState",0xc);
    QDBusAbstractInterface::asyncCallWithArgumentList((QString *)&local_48,(QList *)param_1);
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)local_78);
    QDBusPendingReplyData::assign((QDBusPendingCall *)local_78);
    if (local_78[0] != (undefined *)0x0) {
      local_34 = 2;
      local_30 = 2;
      QDBusPendingReplyData::setMetaTypes((int)local_78,(int *)0x2);
    }
    QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)&local_48);
    if (*(int *)local_58[0] == 0) {
LAB_000217c8:
      QArrayData::deallocate(local_58[0],2,4);
    }
    else if (*(int *)local_58[0] != -1) {
      do {
        iVar9 = *(int *)local_58[0];
        bVar1 = (bool)hasExclusiveAccess(local_58[0]);
      } while (!bVar1);
      *(int *)local_58[0] = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_000217c8;
    }
    QList<QVariant>::~QList((QList<QVariant> *)local_68);
    pQVar7 = (QDBusPendingCall *)*param_4;
    if ((pQVar7 != (QDBusPendingCall *)0x0) &&
       (QDBusPendingReplyData::assign(pQVar7), *(int *)pQVar7 != 0)) {
      local_34 = 2;
      local_30 = 2;
      QDBusPendingReplyData::setMetaTypes((int)pQVar7,(int *)0x2);
    }
LAB_0002181c:
    QDBusPendingReplyData::~QDBusPendingReplyData((QDBusPendingReplyData *)local_78);
    break;
  case 8:
    puVar8 = (undefined4 *)param_4[1];
    local_98 = (undefined *)0x35fccf80;
    local_48 = (QArrayData *)QString::fromLatin1_helper("GetNodeState",0xc);
    QDBusAbstractInterface::callWithArgumentList
              ((QDBusMessage *)&local_94,param_1,1,(QDBusError *)&local_48,
               (QList<QVariant> *)&local_98);
    if (*(int *)local_48 == 0) {
LAB_00021b48:
      QArrayData::deallocate(local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar9 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_00021b48;
    }
    iVar9 = QDBusMessage::type();
    if (iVar9 == 2) {
      QDBusMessage::arguments();
      iVar9 = *(int *)(local_8c + 0xc);
      iVar12 = *(int *)(local_8c + 8);
      QList<QVariant>::~QList((QList<QVariant> *)&local_8c);
      if (iVar9 - iVar12 == 2) {
        QDBusMessage::arguments();
        iVar9 = *(int *)(local_90 + (*(int *)(local_90 + 8) + 5) * 4);
        pvVar10 = (void *)QVariant::userType();
        DataMemoryBarrier(0xf);
        if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
          QMetaObject::normalizedType((char *)&local_80);
          pvVar2 = (void *)QMetaType::registerNormalizedType
                                     (&local_80,
                                      QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>
                                      ::Destruct,
                                      QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>
                                      ::Construct,4,0x103,0);
          if (*(int *)local_80 == 0) {
LAB_00022360:
            QArrayData::deallocate(local_80,1,4);
          }
          else if (*(int *)local_80 != -1) {
            do {
              iVar12 = *(int *)local_80;
              bVar1 = (bool)hasExclusiveAccess(local_80);
            } while (!bVar1);
            *(int *)local_80 = iVar12 + -1;
            if (iVar12 + -1 == 0) goto LAB_00022360;
          }
          DataMemoryBarrier(0xf);
          QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar2;
        }
        if (pvVar10 == QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id) {
          pvVar10 = (void *)QMetaTypeId<QDBusArgument>::qt_metatype_id();
          pvVar2 = (void *)QVariant::userType();
          if (pvVar10 == pvVar2) {
            pQVar4 = (QDBusArgument *)QVariant::constData();
            QDBusArgument::QDBusArgument((QDBusArgument *)&local_84,pQVar4);
          }
          else {
            QDBusArgument::QDBusArgument((QDBusArgument *)&local_7c);
            iVar9 = QVariant::convert(iVar9,pvVar10);
            pQVar5 = local_7c;
            if (iVar9 == 0) {
              QDBusArgument::QDBusArgument((QDBusArgument *)&local_84);
            }
            else {
              local_7c = (QArrayData *)0x0;
              local_84 = pQVar5;
            }
            QDBusArgument::~QDBusArgument((QDBusArgument *)&local_7c);
          }
          QDBusArgument::operator>>((QDBusArgument *)&local_84,(int *)&local_88);
          puVar6 = local_88;
          QDBusArgument::~QDBusArgument((QDBusArgument *)&local_84);
        }
        else {
          iVar12 = QVariant::userType();
          if (iVar12 == 2) {
            puVar3 = (undefined4 *)QVariant::constData();
            puVar6 = (undefined *)*puVar3;
          }
          else {
            iVar9 = QVariant::convert(iVar9,(void *)0x2);
            if (iVar9 == 0) {
              puVar6 = (undefined *)0x0;
            }
            else {
              puVar6 = local_78[0];
            }
          }
        }
        *puVar8 = puVar6;
        QList<QVariant>::~QList((QList<QVariant> *)&local_90);
      }
    }
    QDBusError::QDBusError((QDBusError *)&local_48);
    QVariant::QVariant((QVariant *)local_58,2,(void *)0x0);
    qDBusReplyFill((QDBusMessage *)&local_94,(QDBusError *)&local_48,(QVariant *)local_58);
    iVar9 = QVariant::userType();
    if (iVar9 == 2) {
      puVar8 = (undefined4 *)QVariant::constData();
      local_38 = (QArrayData *)*puVar8;
    }
    else {
      iVar9 = QVariant::convert((int)local_58,(void *)0x2);
      if (iVar9 == 0) {
        local_38 = (QArrayData *)0x0;
      }
      else {
        local_38 = local_68[0];
      }
    }
    QVariant::~QVariant((QVariant *)local_58);
    QDBusMessage::~QDBusMessage((QDBusMessage *)&local_94);
    QList<QVariant>::~QList((QList<QVariant> *)&local_98);
    this = (QDBusError *)*param_4;
    if (this != (QDBusError *)0x0) {
      QDBusError::operator=(this,(QDBusError *)&local_48);
      goto LAB_00020bb4;
    }
    goto LAB_00020bbc;
  case 9:
    local_a4 = *(undefined **)param_4[2];
    local_78[0] = (undefined *)0x35fccf80;
    QVariant::QVariant((QVariant *)&local_48,10,(void *)param_4[1],0);
    QList<QVariant>::append((QList<QVariant> *)local_78,(QVariant *)&local_48);
    QVariant::QVariant((QVariant *)local_58,2,&local_a4,0);
    QList<QVariant>::append((QList<QVariant> *)local_78,(QVariant *)local_58);
    QVariant::~QVariant((QVariant *)local_58);
    QVariant::~QVariant((QVariant *)&local_48);
    local_48 = (QArrayData *)QString::fromLatin1_helper("GetSessionState",0xf);
    QDBusAbstractInterface::asyncCallWithArgumentList((QString *)local_68,(QList *)param_1);
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_7c);
    QDBusPendingReplyData::assign((QDBusPendingCall *)&local_7c);
    if (local_7c != (QArrayData *)0x0) {
      local_34 = 2;
      local_30 = 2;
      QDBusPendingReplyData::setMetaTypes((int)&local_7c,(int *)0x2);
    }
    QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)local_68);
    if (*(int *)local_48 == 0) {
LAB_00021a8c:
      QArrayData::deallocate(local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar9 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_00021a8c;
    }
    QList<QVariant>::~QList((QList<QVariant> *)local_78);
    pQVar7 = (QDBusPendingCall *)*param_4;
    if ((pQVar7 != (QDBusPendingCall *)0x0) &&
       (QDBusPendingReplyData::assign(pQVar7), *(int *)pQVar7 != 0)) {
      local_34 = 2;
      local_30 = 2;
      QDBusPendingReplyData::setMetaTypes((int)pQVar7,(int *)0x2);
    }
    QDBusPendingReplyData::~QDBusPendingReplyData((QDBusPendingReplyData *)&local_7c);
    break;
  case 10:
    puVar8 = (undefined4 *)param_4[3];
    local_a8 = *(undefined4 *)param_4[2];
    local_a4 = (undefined *)0x35fccf80;
    QVariant::QVariant((QVariant *)local_68,10,(void *)param_4[1],0);
    QList<QVariant>::append((QList<QVariant> *)&local_a4,(QVariant *)local_68);
    QVariant::QVariant((QVariant *)local_78,2,&local_a8,0);
    QList<QVariant>::append((QList<QVariant> *)&local_a4,(QVariant *)local_78);
    QVariant::~QVariant((QVariant *)local_78);
    QVariant::~QVariant((QVariant *)local_68);
    local_48 = (QArrayData *)QString::fromLatin1_helper("GetSessionState",0xf);
    QDBusAbstractInterface::callWithArgumentList
              ((QDBusMessage *)&local_a0,param_1,1,(QDBusError *)&local_48,
               (QList<QVariant> *)&local_a4);
    if (*(int *)local_48 == 0) {
LAB_00020b0c:
      QArrayData::deallocate(local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar9 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_00020b0c;
    }
    iVar9 = QDBusMessage::type();
    if (iVar9 == 2) {
      QDBusMessage::arguments();
      iVar12 = *(int *)(local_98 + 0xc);
      iVar9 = *(int *)(local_98 + 8);
      QList<QVariant>::~QList((QList<QVariant> *)&local_98);
      if (iVar12 - iVar9 == 2) {
        QDBusMessage::arguments();
        iVar9 = *(int *)(local_9c + (*(int *)(local_9c + 8) + 5) * 4);
        pvVar10 = (void *)QVariant::userType();
        DataMemoryBarrier(0xf);
        if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
          QMetaObject::normalizedType((char *)&local_8c);
          pvVar2 = (void *)QMetaType::registerNormalizedType
                                     (&local_8c,
                                      QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>
                                      ::Destruct,
                                      QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusArgument,true>
                                      ::Construct,4,0x103,0);
          if (*(int *)local_8c == 0) {
LAB_000226c8:
            QArrayData::deallocate(local_8c,1,4);
          }
          else if (*(int *)local_8c != -1) {
            do {
              iVar12 = *(int *)local_8c;
              bVar1 = (bool)hasExclusiveAccess(local_8c);
            } while (!bVar1);
            *(int *)local_8c = iVar12 + -1;
            if (iVar12 + -1 == 0) goto LAB_000226c8;
          }
          DataMemoryBarrier(0xf);
          QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar2;
        }
        if (pvVar10 == QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id) {
          DataMemoryBarrier(0xf);
          if (QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id == (void *)0x0) {
            QMetaObject::normalizedType((char *)&local_84);
            pvVar10 = (void *)QMetaType::registerNormalizedType
                                        (&local_84,
                                         QtMetaTypePrivate::
                                         QMetaTypeFunctionHelper<QDBusArgument,true>::Destruct,
                                         QtMetaTypePrivate::
                                         QMetaTypeFunctionHelper<QDBusArgument,true>::Construct,4,
                                         0x103,0);
            if (*(int *)local_84 == 0) {
LAB_00022868:
              QArrayData::deallocate(local_84,1,4);
            }
            else if (*(int *)local_84 != -1) {
              do {
                iVar12 = *(int *)local_84;
                bVar1 = (bool)hasExclusiveAccess(local_84);
              } while (!bVar1);
              *(int *)local_84 = iVar12 + -1;
              if (iVar12 + -1 == 0) goto LAB_00022868;
            }
            DataMemoryBarrier(0xf);
            QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id = pvVar10;
          }
          pvVar10 = QMetaTypeId<QDBusArgument>::qt_metatype_id()::metatype_id;
          pvVar2 = (void *)QVariant::userType();
          if (pvVar2 == pvVar10) {
            pQVar4 = (QDBusArgument *)QVariant::constData();
            QDBusArgument::QDBusArgument((QDBusArgument *)&local_90,pQVar4);
          }
          else {
            QDBusArgument::QDBusArgument((QDBusArgument *)&local_88);
            iVar9 = QVariant::convert(iVar9,pvVar10);
            puVar6 = local_88;
            if (iVar9 == 0) {
              QDBusArgument::QDBusArgument((QDBusArgument *)&local_90);
            }
            else {
              local_88 = (undefined *)0x0;
              local_90 = puVar6;
            }
            QDBusArgument::~QDBusArgument((QDBusArgument *)&local_88);
          }
          local_b0 = (QDBusArgument *)&local_90;
          QDBusArgument::operator>>(local_b0,(int *)&local_94);
          pQVar5 = local_94;
          QDBusArgument::~QDBusArgument(local_b0);
        }
        else {
          iVar12 = QVariant::userType();
          if (iVar12 == 2) {
            puVar3 = (undefined4 *)QVariant::constData();
            pQVar5 = (QArrayData *)*puVar3;
          }
          else {
            iVar9 = QVariant::convert(iVar9,(void *)0x2);
            if (iVar9 == 0) {
              pQVar5 = (QArrayData *)0x0;
            }
            else {
              pQVar5 = local_80;
            }
          }
        }
        *puVar8 = pQVar5;
        QList<QVariant>::~QList((QList<QVariant> *)&local_9c);
      }
    }
    QDBusError::QDBusError((QDBusError *)&local_48);
    QVariant::QVariant((QVariant *)local_58,2,(void *)0x0);
    qDBusReplyFill((QDBusMessage *)&local_a0,(QDBusError *)&local_48,(QVariant *)local_58);
    iVar9 = QVariant::userType();
    if (iVar9 == 2) {
      puVar8 = (undefined4 *)QVariant::constData();
      local_38 = (QArrayData *)*puVar8;
    }
    else {
      iVar9 = QVariant::convert((int)local_58,(void *)0x2);
      if (iVar9 == 0) {
        local_38 = (QArrayData *)0x0;
      }
      else {
        local_38 = local_7c;
      }
    }
    QVariant::~QVariant((QVariant *)local_58);
    QDBusMessage::~QDBusMessage((QDBusMessage *)&local_a0);
    QList<QVariant>::~QList((QList<QVariant> *)&local_a4);
    this = (QDBusError *)*param_4;
    if (this != (QDBusError *)0x0) {
      QDBusError::operator=(this,(QDBusError *)&local_48);
      goto LAB_00020bb4;
    }
LAB_00020bbc:
    if (*(int *)local_40 == 0) {
LAB_00020bcc:
      QArrayData::deallocate(local_40,2,4);
    }
    else if (*(int *)local_40 != -1) {
      do {
        iVar9 = *(int *)local_40;
        bVar1 = (bool)hasExclusiveAccess(local_40);
      } while (!bVar1);
      *(int *)local_40 = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_00020bcc;
    }
    if (*(int *)local_44 != 0) {
      if (*(int *)local_44 == -1) break;
      do {
        iVar9 = *(int *)local_44;
        bVar1 = (bool)hasExclusiveAccess(local_44);
      } while (!bVar1);
      *(int *)local_44 = iVar9 + -1;
      if (iVar9 + -1 != 0) break;
    }
    QArrayData::deallocate(local_44,2,4);
    break;
  case 0xb:
    local_7c = *(QArrayData **)param_4[2];
    local_a0 = *(undefined4 *)param_4[1];
    local_78[0] = (undefined *)0x35fccf80;
    QVariant::QVariant((QVariant *)&local_48,3,&local_a0,0);
    QList<QVariant>::append((QList<QVariant> *)local_78,(QVariant *)&local_48);
    QVariant::QVariant((QVariant *)local_58,2,&local_7c,0);
    QList<QVariant>::append((QList<QVariant> *)local_78,(QVariant *)local_58);
    QVariant::~QVariant((QVariant *)local_58);
    QVariant::~QVariant((QVariant *)&local_48);
    local_48 = (QArrayData *)QString::fromLatin1_helper("LifecycleRequestComplete",0x18);
    QDBusAbstractInterface::asyncCallWithArgumentList((QString *)local_68,(QList *)param_1);
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_80);
    QDBusPendingReplyData::assign((QDBusPendingCall *)&local_80);
    if (local_80 != (QArrayData *)0x0) {
      local_34 = 2;
      QDBusPendingReplyData::setMetaTypes((int)&local_80,(int *)0x1);
    }
    QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)local_68);
    if (*(int *)local_48 == 0) {
LAB_000216dc:
      QArrayData::deallocate(local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar9 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_000216dc;
    }
    QList<QVariant>::~QList((QList<QVariant> *)local_78);
    pQVar7 = (QDBusPendingCall *)*param_4;
    if ((pQVar7 != (QDBusPendingCall *)0x0) &&
       (QDBusPendingReplyData::assign(pQVar7), *(int *)pQVar7 != 0)) {
      local_34 = 2;
      QDBusPendingReplyData::setMetaTypes((int)pQVar7,(int *)0x1);
    }
    goto LAB_000210a4;
  case 0xc:
    local_9c = *(int *)param_4[3];
    local_98 = *(undefined **)param_4[4];
    local_80 = (QArrayData *)(undefined *)0x35fccf80;
    pvVar10 = (void *)param_4[2];
    QVariant::QVariant((QVariant *)&local_48,10,(void *)param_4[1],0);
    QList<QVariant>::append((QList<QVariant> *)&local_80,(QVariant *)&local_48);
    QVariant::QVariant((QVariant *)local_58,10,pvVar10,0);
    QList<QVariant>::append((QList<QVariant> *)&local_80,(QVariant *)local_58);
    QVariant::QVariant((QVariant *)local_68,2,&local_9c,0);
    QList<QVariant>::append((QList<QVariant> *)&local_80,(QVariant *)local_68);
    QVariant::QVariant((QVariant *)local_78,2,&local_98,0);
    QList<QVariant>::append((QList<QVariant> *)&local_80,(QVariant *)local_78);
    QVariant::~QVariant((QVariant *)local_78);
    QVariant::~QVariant((QVariant *)local_68);
    QVariant::~QVariant((QVariant *)local_58);
    QVariant::~QVariant((QVariant *)&local_48);
    local_48 = (QArrayData *)QString::fromLatin1_helper("RegisterSession",0xf);
    QDBusAbstractInterface::asyncCallWithArgumentList((QString *)&local_7c,(QList *)param_1);
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_84);
    QDBusPendingReplyData::assign((QDBusPendingCall *)&local_84);
    if (local_84 != (QArrayData *)0x0) {
      local_34 = 2;
      QDBusPendingReplyData::setMetaTypes((int)&local_84,(int *)0x1);
    }
    QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)&local_7c);
    if (*(int *)local_48 == 0) {
LAB_00021584:
      QArrayData::deallocate(local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar9 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_00021584;
    }
    QList<QVariant>::~QList((QList<QVariant> *)&local_80);
    pQVar7 = (QDBusPendingCall *)*param_4;
    if ((pQVar7 != (QDBusPendingCall *)0x0) &&
       (QDBusPendingReplyData::assign(pQVar7), *(int *)pQVar7 != 0)) {
      local_34 = 2;
      QDBusPendingReplyData::setMetaTypes((int)pQVar7,(int *)0x1);
    }
    goto LAB_00020f18;
  case 0xd:
    local_94 = *(QArrayData **)param_4[3];
    local_90 = *(undefined **)param_4[4];
    local_80 = (QArrayData *)(undefined *)0x35fccf80;
    pvVar10 = (void *)param_4[2];
    QVariant::QVariant((QVariant *)&local_48,10,(void *)param_4[1],0);
    QList<QVariant>::append((QList<QVariant> *)&local_80,(QVariant *)&local_48);
    QVariant::QVariant((QVariant *)local_58,10,pvVar10,0);
    QList<QVariant>::append((QList<QVariant> *)&local_80,(QVariant *)local_58);
    QVariant::QVariant((QVariant *)local_68,3,&local_94,0);
    QList<QVariant>::append((QList<QVariant> *)&local_80,(QVariant *)local_68);
    QVariant::QVariant((QVariant *)local_78,3,&local_90,0);
    QList<QVariant>::append((QList<QVariant> *)&local_80,(QVariant *)local_78);
    QVariant::~QVariant((QVariant *)local_78);
    QVariant::~QVariant((QVariant *)local_68);
    QVariant::~QVariant((QVariant *)local_58);
    QVariant::~QVariant((QVariant *)&local_48);
    local_48 = (QArrayData *)QString::fromLatin1_helper("RegisterShutdownClient",0x16);
    QDBusAbstractInterface::asyncCallWithArgumentList((QString *)&local_7c,(QList *)param_1);
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_84);
    QDBusPendingReplyData::assign((QDBusPendingCall *)&local_84);
    if (local_84 != (QArrayData *)0x0) {
      local_34 = 2;
      QDBusPendingReplyData::setMetaTypes((int)&local_84,(int *)0x1);
    }
    QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)&local_7c);
    if (*(int *)local_48 == 0) {
LAB_000213cc:
      QArrayData::deallocate(local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar9 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_000213cc;
    }
    QList<QVariant>::~QList((QList<QVariant> *)&local_80);
    pQVar7 = (QDBusPendingCall *)*param_4;
    if ((pQVar7 != (QDBusPendingCall *)0x0) &&
       (QDBusPendingReplyData::assign(pQVar7), *(int *)pQVar7 != 0)) {
      local_34 = 2;
      QDBusPendingReplyData::setMetaTypes((int)pQVar7,(int *)0x1);
    }
    goto LAB_00020f18;
  case 0xe:
    local_8c = *(QArrayData **)param_4[3];
    local_88 = *(undefined **)param_4[4];
    local_80 = (QArrayData *)(undefined *)0x35fccf80;
    pvVar10 = (void *)param_4[2];
    QVariant::QVariant((QVariant *)&local_48,10,(void *)param_4[1],0);
    QList<QVariant>::append((QList<QVariant> *)&local_80,(QVariant *)&local_48);
    QVariant::QVariant((QVariant *)local_58,10,pvVar10,0);
    QList<QVariant>::append((QList<QVariant> *)&local_80,(QVariant *)local_58);
    QVariant::QVariant((QVariant *)local_68,2,&local_8c,0);
    QList<QVariant>::append((QList<QVariant> *)&local_80,(QVariant *)local_68);
    QVariant::QVariant((QVariant *)local_78,2,&local_88,0);
    QList<QVariant>::append((QList<QVariant> *)&local_80,(QVariant *)local_78);
    QVariant::~QVariant((QVariant *)local_78);
    QVariant::~QVariant((QVariant *)local_68);
    QVariant::~QVariant((QVariant *)local_58);
    QVariant::~QVariant((QVariant *)&local_48);
    local_48 = (QArrayData *)QString::fromLatin1_helper("SetSessionState",0xf);
    QDBusAbstractInterface::asyncCallWithArgumentList((QString *)&local_7c,(QList *)param_1);
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_84);
    QDBusPendingReplyData::assign((QDBusPendingCall *)&local_84);
    if (local_84 != (QArrayData *)0x0) {
      local_34 = 2;
      QDBusPendingReplyData::setMetaTypes((int)&local_84,(int *)0x1);
    }
    QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)&local_7c);
    if (*(int *)local_48 == 0) {
LAB_00021214:
      QArrayData::deallocate(local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar9 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_00021214;
    }
    QList<QVariant>::~QList((QList<QVariant> *)&local_80);
    pQVar7 = (QDBusPendingCall *)*param_4;
    if ((pQVar7 != (QDBusPendingCall *)0x0) &&
       (QDBusPendingReplyData::assign(pQVar7), *(int *)pQVar7 != 0)) {
      local_34 = 2;
      QDBusPendingReplyData::setMetaTypes((int)pQVar7,(int *)0x1);
    }
    goto LAB_00020f18;
  case 0xf:
    local_84 = *(QArrayData **)param_4[3];
    pvVar10 = (void *)param_4[2];
    local_7c = (QArrayData *)(undefined *)0x35fccf80;
    QVariant::QVariant((QVariant *)&local_48,10,(void *)param_4[1],0);
    QList<QVariant>::append((QList<QVariant> *)&local_7c,(QVariant *)&local_48);
    QVariant::QVariant((QVariant *)local_58,10,pvVar10,0);
    QList<QVariant>::append((QList<QVariant> *)&local_7c,(QVariant *)local_58);
    QVariant::QVariant((QVariant *)local_68,2,&local_84,0);
    QList<QVariant>::append((QList<QVariant> *)&local_7c,(QVariant *)local_68);
    QVariant::~QVariant((QVariant *)local_68);
    QVariant::~QVariant((QVariant *)local_58);
    QVariant::~QVariant((QVariant *)&local_48);
    local_48 = (QArrayData *)QString::fromLatin1_helper("UnRegisterSession",0x11);
    QDBusAbstractInterface::asyncCallWithArgumentList((QString *)local_78,(QList *)param_1);
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_80);
    QDBusPendingReplyData::assign((QDBusPendingCall *)&local_80);
    if (local_80 != (QArrayData *)0x0) {
      local_34 = 2;
      QDBusPendingReplyData::setMetaTypes((int)&local_80,(int *)0x1);
    }
    QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)local_78);
    if (*(int *)local_48 == 0) {
LAB_00021054:
      QArrayData::deallocate(local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar9 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_00021054;
    }
    QList<QVariant>::~QList((QList<QVariant> *)&local_7c);
    pQVar7 = (QDBusPendingCall *)*param_4;
    if ((pQVar7 != (QDBusPendingCall *)0x0) &&
       (QDBusPendingReplyData::assign(pQVar7), *(int *)pQVar7 != 0)) {
      local_34 = 2;
      QDBusPendingReplyData::setMetaTypes((int)pQVar7,(int *)0x1);
    }
LAB_000210a4:
    QDBusPendingReplyData::~QDBusPendingReplyData((QDBusPendingReplyData *)&local_80);
    break;
  case 0x10:
    local_80 = *(QArrayData **)param_4[3];
    pvVar10 = (void *)param_4[2];
    local_7c = (QArrayData *)(undefined *)0x35fccf80;
    QVariant::QVariant((QVariant *)&local_48,10,(void *)param_4[1],0);
    QList<QVariant>::append((QList<QVariant> *)&local_7c,(QVariant *)&local_48);
    QVariant::QVariant((QVariant *)local_58,10,pvVar10,0);
    QList<QVariant>::append((QList<QVariant> *)&local_7c,(QVariant *)local_58);
    QVariant::QVariant((QVariant *)local_68,3,&local_80,0);
    QList<QVariant>::append((QList<QVariant> *)&local_7c,(QVariant *)local_68);
    QVariant::~QVariant((QVariant *)local_68);
    QVariant::~QVariant((QVariant *)local_58);
    QVariant::~QVariant((QVariant *)&local_48);
    local_48 = (QArrayData *)QString::fromLatin1_helper("UnRegisterShutdownClient",0x18);
    QDBusAbstractInterface::asyncCallWithArgumentList((QString *)local_78,(QList *)param_1);
    QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_84);
    QDBusPendingReplyData::assign((QDBusPendingCall *)&local_84);
    if (local_84 != (QArrayData *)0x0) {
      local_34 = 2;
      QDBusPendingReplyData::setMetaTypes((int)&local_84,(int *)0x1);
    }
    QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)local_78);
    if (*(int *)local_48 == 0) {
LAB_00020ec8:
      QArrayData::deallocate(local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar9 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_00020ec8;
    }
    QList<QVariant>::~QList((QList<QVariant> *)&local_7c);
    pQVar7 = (QDBusPendingCall *)*param_4;
    if ((pQVar7 != (QDBusPendingCall *)0x0) &&
       (QDBusPendingReplyData::assign(pQVar7), *(int *)pQVar7 != 0)) {
      local_34 = 2;
      QDBusPendingReplyData::setMetaTypes((int)pQVar7,(int *)0x1);
    }
LAB_00020f18:
    QDBusPendingReplyData::~QDBusPendingReplyData((QDBusPendingReplyData *)&local_84);
  }
switchD_000209fc_default:
  if (local_2c != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_00022ea8 @ 00022ea8 size=88

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_00022ea8(QDBusAbstractAdaptor *param_1)

{
  int iVar1;
  
  iVar1 = _DAT_34fbd0e8;
  *(undefined ***)param_1 = &PTR_DAT_000327c0;
  QDBusAbstractAdaptor::~QDBusAbstractAdaptor(param_1);
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== FUN_00022f64 @ 00022f64 size=100

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_00022f64(QDBusAbstractAdaptor *param_1,QObject *param_2)

{
  int iVar1;
  
  iVar1 = _DAT_34fbd0e8;
  QDBusAbstractAdaptor::QDBusAbstractAdaptor(param_1,param_2);
  *(undefined ***)param_1 = &PTR_DAT_000327c0;
  QDBusAbstractAdaptor::setAutoRelaySignals(SUB41(param_1,0));
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== FUN_00022fe0 @ 00022fe0 size=72

/* WARNING: Removing unreachable block (ram,0x00023024) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_00022fe0(int param_1)

{
  FUN_0001bf28(*(undefined4 *)(*(int *)(param_1 + 4) + 8));
  return;
}



//==== FUN_00023030 @ 00023030 size=88

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_00023030(QDBusAbstractInterface *param_1)

{
  int iVar1;
  
  iVar1 = _DAT_34fbd0e8;
  *(undefined ***)param_1 = &PTR_DAT_00032760;
  QDBusAbstractInterface::~QDBusAbstractInterface(param_1);
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== FUN_000230ec @ 000230ec size=104

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_000230ec(QDBusAbstractInterface *param_1,QString *param_2,QString *param_3,
                 QDBusConnection *param_4,QObject *param_5)

{
  int iVar1;
  bool bVar2;
  
  iVar1 = _DAT_34fbd0e8;
  QDBusAbstractInterface::QDBusAbstractInterface
            (param_1,param_2,param_3,"org.genivi.NodeStateManager.Consumer",param_4,param_5);
  bVar2 = iVar1 != _DAT_34fbd0e8;
  *(undefined ***)param_1 = &PTR_DAT_00032760;
  if (bVar2) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== FUN_000231e0 @ 000231e0 size=116

/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */

void FUN_000231e0(undefined4 param_1,int param_2,int param_3,undefined4 *param_4)

{
  int iVar1;
  undefined4 uVar2;
  
  iVar1 = _DAT_34fbd0e8;
  if ((param_2 == 0) && (param_3 == 0)) {
    uVar2 = FUN_00022fe0(param_1,*(undefined4 *)param_4[1],*(undefined4 *)param_4[2]);
    if ((undefined4 *)*param_4 != (undefined4 *)0x0) {
      *(undefined4 *)*param_4 = uVar2;
    }
  }
  if (iVar1 != _DAT_34fbd0e8) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== FUN_000233a4 @ 000233a4 size=92

/* WARNING: Removing unreachable block (ram,0x000233d0) */

void FUN_000233a4(EVP_PKEY_CTX *param_1,undefined4 param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 *puVar2;
  
  _init(param_1);
  puVar2 = (undefined4 *)0x31ffc;
  iVar1 = 0;
  do {
    iVar1 = iVar1 + 1;
    puVar2 = puVar2 + 1;
    (*(code *)*puVar2)(param_1,param_2,param_3,(code *)*puVar2,param_4);
  } while (iVar1 != 2);
  return;
}



//==== _fini @ 0002340c size=8

void _fini(void)

{
  return;
}



