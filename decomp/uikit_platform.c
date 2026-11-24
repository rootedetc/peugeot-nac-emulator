// decompiled from: libuikit_platform_plugin.so.1.0.0 arch=ARM/little/32/v8
//==== _init @ 0001d700 size=12

int _init(EVP_PKEY_CTX *ctx)

{
  int iVar1;
  
  iVar1 = FUN_0001f2e8();
  return iVar1;
}



//==== entry @ 0001e9c0 size=264

void processEntry entry(void)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  DAT_0004ae94 = &DAT_0003b3c0;
  __aeabi_atexit(&DAT_0004ae94,QString::~QString,&DAT_0004ae84);
  QString::QString((QString *)&DAT_0004ae8c,"AudioServicesPlugin");
  __aeabi_atexit(&DAT_0004ae8c,QString::~QString,&DAT_0004ae84);
  QString::QString((QString *)&DAT_0004ae90,"com.ovip.afw.AudioService.SoundGeneratorInterface");
  __aeabi_atexit(&DAT_0004ae90,QString::~QString,&DAT_0004ae84);
  QString::QString((QString *)&DAT_0004ae98,"AudioServicesPlugin");
  __aeabi_atexit(&DAT_0004ae98,QString::~QString,&DAT_0004ae84);
  QString::QString((QString *)&DAT_0004ae9c,"com.ovip.afw.AudioService.AudioConnectInterface");
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  __aeabi_atexit(&DAT_0004ae9c,QString::~QString,&DAT_0004ae84);
  return;
}



//==== _INIT_2 @ 0001eaec size=304

void _INIT_2(void)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  QString::QString((QString *)&DAT_0004aec0,
                   "com.contiautomotive.SPC.IQtSpcHapticInteractionMessaging");
  __aeabi_atexit(&DAT_0004aec0,QString::~QString,&DAT_0004ae84);
  QString::QString((QString *)&DAT_0004aec4,
                   "com.contiautomotive.SPC.IQtSpcHapticInteractionNavigation");
  __aeabi_atexit(&DAT_0004aec4,QString::~QString,&DAT_0004ae84);
  QString::QString((QString *)&DAT_0004aec8,"com.contiautomotive.SPC.IQtSpcHapticInteractionPhone");
  __aeabi_atexit(&DAT_0004aec8,QString::~QString,&DAT_0004ae84);
  QString::QString((QString *)&DAT_0004aecc,"1");
  __aeabi_atexit(&DAT_0004aecc,QString::~QString,&DAT_0004ae84);
  QString::QString((QString *)&DAT_0004aed0,"0");
  __aeabi_atexit(&DAT_0004aed0,QString::~QString,&DAT_0004ae84);
  QString::QString((QString *)&DAT_0004aed4,"SpeechServiceHapticInteraction");
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  __aeabi_atexit(&DAT_0004aed4,QString::~QString,&DAT_0004ae84);
  return;
}



//==== _INIT_3 @ 0001ec48 size=256

void _INIT_3(void)

{
  int iVar1;
  char *__s;
  size_t sVar3;
  size_t sVar2;
  undefined4 local_24;
  int local_20;
  int local_1c;
  
  local_1c = __stack_chk_guard;
  qgetenv((char *)&local_20);
  __s = (char *)(local_20 + *(int *)(local_20 + 0xc));
  if (__s == (char *)0x0) {
    sVar2 = 0;
  }
  else {
    sVar2 = 0;
    if ((*(size_t *)(local_20 + 4) != 0) &&
       (sVar2 = 0, *(char *)(local_20 + *(int *)(local_20 + 0xc)) != '\0')) {
      sVar2 = 0;
      do {
        sVar3 = sVar2;
        sVar2 = sVar3 + 1;
        if (*(size_t *)(local_20 + 4) == sVar2) break;
      } while (__s[sVar2] != '\0');
      if (sVar3 == 0xfffffffe) {
        sVar2 = strlen(__s);
      }
    }
  }
  local_24 = QString::fromLatin1_helper(__s,sVar2);
  iVar1 = QString::toInt((bool *)&local_24,0);
  ImageProvider::m_debugBrokenImage = iVar1 != 0;
  QString::~QString((QString *)&local_24);
  QByteArray::~QByteArray((QByteArray *)&local_20);
  if (local_1c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== _INIT_4 @ 0001ed70 size=104

/* WARNING: Removing unreachable block (ram,0x0001edd4) */

void _INIT_4(void)

{
  DAT_0004aee0 = &DAT_0003bff8;
  __aeabi_atexit(&DAT_0004aee0,QString::~QString,&DAT_0004ae84);
  return;
}



//==== _INIT_5 @ 0001edf0 size=260

void _INIT_5(void)

{
  QByteArray aQStack_24 [4];
  QByteArray aQStack_20 [4];
  int local_1c;
  
  local_1c = __stack_chk_guard;
  QByteArray::QByteArray(aQStack_20,"CA==",-1);
  QByteArray::fromBase64(aQStack_24);
  QString::fromUtf8((QString *)&DAT_0004af10,aQStack_24);
  QByteArray::~QByteArray(aQStack_24);
  QByteArray::~QByteArray(aQStack_20);
  __aeabi_atexit(&DAT_0004af10,QString::~QString,&DAT_0004ae84);
  QByteArray::QByteArray(aQStack_20,"CEw=",-1);
  QByteArray::fromBase64(aQStack_24);
  QString::fromUtf8((QString *)&DAT_0004af14,aQStack_24);
  QByteArray::~QByteArray(aQStack_24);
  QByteArray::~QByteArray(aQStack_20);
  __aeabi_atexit(&DAT_0004af14,QString::~QString,&DAT_0004ae84);
  if (local_1c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== _INIT_6 @ 0001ef40 size=304

void _INIT_6(void)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  QString::QString((QString *)&DAT_0004af30,
                   "com.contiautomotive.SPC.IQtSpcHapticInteractionMessaging");
  __aeabi_atexit(&DAT_0004af30,QString::~QString,&DAT_0004ae84);
  QString::QString((QString *)&DAT_0004af34,
                   "com.contiautomotive.SPC.IQtSpcHapticInteractionNavigation");
  __aeabi_atexit(&DAT_0004af34,QString::~QString,&DAT_0004ae84);
  QString::QString((QString *)&DAT_0004af2c,"com.contiautomotive.SPC.IQtSpcHapticInteractionPhone");
  __aeabi_atexit(&DAT_0004af2c,QString::~QString,&DAT_0004ae84);
  QString::QString((QString *)&DAT_0004af38,"1");
  __aeabi_atexit(&DAT_0004af38,QString::~QString,&DAT_0004ae84);
  QString::QString((QString *)&DAT_0004af3c,"0");
  __aeabi_atexit(&DAT_0004af3c,QString::~QString,&DAT_0004ae84);
  QString::QString((QString *)&DAT_0004af40,"SpeechServiceHapticInteraction");
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  __aeabi_atexit(&DAT_0004af40,QString::~QString,&DAT_0004ae84);
  return;
}



//==== _INIT_7 @ 0001f09c size=92

void _INIT_7(void)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  qInitResources_psaplugin();
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  __aeabi_atexit(&DAT_0004af48,&DAT_00035558,&DAT_0004ae84);
  return;
}



//==== _INIT_8 @ 0001f10c size=104

/* WARNING: Removing unreachable block (ram,0x0001f170) */

void _INIT_8(void)

{
  DAT_0004af58 = &DAT_0003d3d8;
  __aeabi_atexit(&DAT_0004af58,QString::~QString,&DAT_0004ae84);
  return;
}



//==== _INIT_9 @ 0001f18c size=304

void _INIT_9(void)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  QString::QString((QString *)&DAT_0004af5c,
                   "com.contiautomotive.SPC.IQtSpcHapticInteractionMessaging");
  __aeabi_atexit(&DAT_0004af5c,QString::~QString,&DAT_0004ae84);
  QString::QString((QString *)&DAT_0004af60,
                   "com.contiautomotive.SPC.IQtSpcHapticInteractionNavigation");
  __aeabi_atexit(&DAT_0004af60,QString::~QString,&DAT_0004ae84);
  QString::QString((QString *)&DAT_0004af64,"com.contiautomotive.SPC.IQtSpcHapticInteractionPhone");
  __aeabi_atexit(&DAT_0004af64,QString::~QString,&DAT_0004ae84);
  QString::QString((QString *)&DAT_0004af68,"1");
  __aeabi_atexit(&DAT_0004af68,QString::~QString,&DAT_0004ae84);
  QString::QString((QString *)&DAT_0004af6c,"0");
  __aeabi_atexit(&DAT_0004af6c,QString::~QString,&DAT_0004ae84);
  QString::QString((QString *)&DAT_0004af70,"SpeechServiceHapticInteraction");
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  __aeabi_atexit(&DAT_0004af70,QString::~QString,&DAT_0004ae84);
  return;
}



//==== FUN_0001f2e8 @ 0001f2e8 size=40

/* WARNING: Removing unreachable block (ram,0x0001f2fc) */

void FUN_0001f2e8(void)

{
  __gmon_start__();
  return;
}



//==== FUN_0001f30c @ 0001f30c size=68

/* WARNING: Removing unreachable block (ram,0x0001f338) */
/* WARNING: Removing unreachable block (ram,0x0001f344) */
/* WARNING: Removing unreachable block (ram,0x0001f348) */

void FUN_0001f30c(void)

{
  return;
}



//==== _FINI_0 @ 0001f3bc size=84

void _FINI_0(void)

{
  if (__bss_start == '\0') {
    __cxa_finalize(DAT_0004ae84);
    FUN_0001f30c();
    __bss_start = 1;
    return;
  }
  return;
}



//==== _INIT_0 @ 0001f424 size=136

/* WARNING: Removing unreachable block (ram,0x0001f390) */
/* WARNING: Removing unreachable block (ram,0x0001f39c) */
/* WARNING: Removing unreachable block (ram,0x0001f3a0) */

void _INIT_0(void)

{
  if (DAT_0004a02c != 0) {
    _Jv_RegisterClasses();
  }
  return;
}



//==== onServiceInterfaceChanged @ 0001f46c size=320

/* PsaProjectConfiguration::onServiceInterfaceChanged() */

void __thiscall PsaProjectConfiguration::onServiceInterfaceChanged(PsaProjectConfiguration *this)

{
  bool bVar1;
  int iVar2;
  QObject *pQVar3;
  int *piVar4;
  int *piVar5;
  int iVar6;
  
  iVar2 = __stack_chk_guard;
  GenericServiceClient::getInterface();
  pQVar3 = (QObject *)
           QMetaObject::cast((QObject *)&audio::service::ISoundGenerator::staticMetaObject);
  if (pQVar3 == (QObject *)0x0) {
    piVar5 = *(int **)(this + 8);
    if (piVar5 != (int *)0x0) {
      piVar4 = (int *)0x0;
LAB_0001f4f8:
      do {
        iVar6 = *piVar5;
        bVar1 = (bool)hasExclusiveAccess(piVar5);
      } while (!bVar1);
      *piVar5 = iVar6 + -1;
      if ((iVar6 + -1 == 0) && (*(void **)(this + 8) != (void *)0x0)) {
        operator_delete(*(void **)(this + 8));
      }
      goto LAB_0001f514;
    }
  }
  else {
    piVar4 = (int *)QtSharedPointer::ExternalRefCountData::getAndRef(pQVar3);
    piVar5 = *(int **)(this + 8);
    if (piVar4 != piVar5) {
      if (piVar4 != (int *)0x0) {
        do {
          bVar1 = (bool)hasExclusiveAccess(piVar4);
        } while (!bVar1);
        *piVar4 = *piVar4 + 1;
        piVar5 = *(int **)(this + 8);
      }
      if (piVar5 != (int *)0x0) goto LAB_0001f4f8;
LAB_0001f514:
      *(int **)(this + 8) = piVar4;
      *(QObject **)(this + 0xc) = pQVar3;
    }
    if (piVar4 != (int *)0x0) {
      do {
        iVar6 = *piVar4;
        bVar1 = (bool)hasExclusiveAccess(piVar4);
      } while (!bVar1);
      *piVar4 = iVar6 + -1;
      if (iVar6 + -1 == 0) {
        if (iVar2 == __stack_chk_guard) {
          operator_delete(piVar4);
          return;
        }
        goto LAB_0001f594;
      }
    }
  }
  if (iVar2 == __stack_chk_guard) {
    return;
  }
LAB_0001f594:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail();
}



//==== settingsFilePath @ 0001f5bc size=568

/* PsaProjectConfiguration::settingsFilePath() const */

void PsaProjectConfiguration::settingsFilePath(void)

{
  bool bVar1;
  undefined2 uVar2;
  QString *in_r0;
  int in_r1;
  uint uVar3;
  int iVar4;
  uint uVar5;
  uint uVar6;
  QArrayData *local_28;
  QArrayData *local_24;
  QArrayData *local_20;
  int local_1c;
  
  local_28 = *(QArrayData **)(in_r1 + 0x2c);
  local_1c = __stack_chk_guard;
  if (1 < *(uint *)local_28 + 1) {
    do {
      bVar1 = (bool)hasExclusiveAccess(local_28);
    } while (!bVar1);
    *(uint *)local_28 = *(uint *)local_28 + 1;
  }
  QString::append((QString *)&local_28);
  uVar2 = QDir::separator();
  local_24 = local_28;
  if (*(uint *)local_28 == 0) {
LAB_0001f7d8:
    uVar3 = *(uint *)(local_28 + 4) + 2;
    if ((*(uint *)(local_28 + 8) & 0x7fffffff) < uVar3) goto LAB_0001f668;
  }
  else {
    if (*(uint *)local_28 != 0xffffffff) {
      do {
        bVar1 = (bool)hasExclusiveAccess(local_28);
      } while (!bVar1);
      *(uint *)local_28 = *(uint *)local_28 + 1;
      if (*(uint *)local_28 < 2) goto LAB_0001f7d8;
    }
    uVar3 = *(uint *)(local_28 + 4) + 2;
LAB_0001f668:
    QString::reallocData((uint)&local_24,SUB41(uVar3,0));
  }
  uVar3 = *(uint *)(local_24 + 4);
  uVar6 = *(uint *)local_24;
  uVar5 = *(uint *)(local_24 + 0xc);
  *(uint *)(local_24 + 4) = uVar3 + 1;
  *(undefined2 *)(local_24 + uVar3 * 2 + uVar5) = uVar2;
  *(undefined2 *)(local_24 + uVar3 * 2 + uVar5 + 2) = 0;
  *(QArrayData **)in_r0 = local_24;
  local_20 = (QArrayData *)&DAT_0003a050;
  if (1 < uVar6 + 1) {
    do {
      bVar1 = (bool)hasExclusiveAccess(local_24);
    } while (!bVar1);
    *(uint *)local_24 = *(uint *)local_24 + 1;
  }
  QString::append(in_r0);
  if (*(int *)local_20 == 0) {
LAB_0001f6f4:
    QArrayData::deallocate(local_20,2,4);
  }
  else if (*(int *)local_20 != -1) {
    do {
      iVar4 = *(int *)local_20;
      bVar1 = (bool)hasExclusiveAccess(local_20);
    } while (!bVar1);
    *(int *)local_20 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_0001f6f4;
  }
  if (*(int *)local_24 == 0) {
LAB_0001f710:
    QArrayData::deallocate(local_24,2,4);
  }
  else if (*(int *)local_24 != -1) {
    do {
      iVar4 = *(int *)local_24;
      bVar1 = (bool)hasExclusiveAccess(local_24);
    } while (!bVar1);
    *(int *)local_24 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_0001f710;
  }
  if (*(int *)local_28 != 0) {
    if (*(int *)local_28 == -1) goto LAB_0001f738;
    do {
      iVar4 = *(int *)local_28;
      bVar1 = (bool)hasExclusiveAccess(local_28);
    } while (!bVar1);
    *(int *)local_28 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0001f738;
  }
  QArrayData::deallocate(local_28,2,4);
LAB_0001f738:
  if (local_1c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== instance @ 0001f838 size=72

/* WARNING: Removing unreachable block (ram,0x0001f87c) */
/* PsaProjectConfiguration::instance() */

void PsaProjectConfiguration::instance(void)

{
  return;
}



//==== ambianceFolderForDisplayCategory @ 0001f88c size=828

/* PsaProjectConfiguration::ambianceFolderForDisplayCategory(ScreenInfo::DisplayCategory) */

void PsaProjectConfiguration::ambianceFolderForDisplayCategory
               (undefined4 *param_1,undefined4 param_2,int param_3)

{
  QTextStream QVar1;
  bool bVar2;
  QTextStream *pQVar3;
  int iVar4;
  QTextStream *local_38;
  QArrayData *local_34;
  undefined4 local_30;
  int local_2c;
  int local_28;
  int local_24;
  char *local_20;
  int local_1c;
  
  local_1c = __stack_chk_guard;
  if (param_3 != 0) {
    if ((param_3 < 0) || (2 < param_3)) {
      *param_1 = &DAT_0003a1f4;
      goto LAB_0001f9dc;
    }
    local_20 = s_default_0003b624;
    local_30 = 2;
    local_2c = 0;
    local_28 = 0;
    local_24 = 0;
    QMessageLogger::debug();
    pQVar3 = local_38;
    QString::fromUtf8_helper((char *)&local_34,0x3a084);
    QTextStream::operator<<(pQVar3,(QString *)&local_34);
    if (*(int *)local_34 == 0) {
LAB_0001fb2c:
      QArrayData::deallocate(local_34,2,4);
      QVar1 = local_38[0x14];
    }
    else {
      if (*(int *)local_34 != -1) {
        do {
          iVar4 = *(int *)local_34;
          bVar2 = (bool)hasExclusiveAccess(local_34);
        } while (!bVar2);
        *(int *)local_34 = iVar4 + -1;
        if (iVar4 + -1 == 0) goto LAB_0001fb2c;
      }
      QVar1 = local_38[0x14];
    }
    if (QVar1 != (QTextStream)0x0) {
      QTextStream::operator<<(local_38,' ');
    }
    local_34 = (QArrayData *)&DAT_0003a16c;
    QDebug::putString((QChar *)&local_38,0x3a17c);
    if (local_38[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_38,' ');
    }
    if (*(int *)local_34 == 0) {
LAB_0001f9a4:
      QArrayData::deallocate(local_34,2,4);
    }
    else if (*(int *)local_34 != -1) {
      do {
        iVar4 = *(int *)local_34;
        bVar2 = (bool)hasExclusiveAccess(local_34);
      } while (!bVar2);
      *(int *)local_34 = iVar4 + -1;
      if (iVar4 + -1 == 0) goto LAB_0001f9a4;
    }
    QDebug::~QDebug((QDebug *)&local_38);
    *param_1 = &DAT_0003a1cc;
    goto LAB_0001f9dc;
  }
  local_20 = s_default_0003b624;
  local_30 = 2;
  local_2c = param_3;
  local_28 = param_3;
  local_24 = param_3;
  QMessageLogger::debug();
  pQVar3 = local_38;
  QString::fromUtf8_helper((char *)&local_34,0x3a084);
  QTextStream::operator<<(pQVar3,(QString *)&local_34);
  if (*(int *)local_34 == 0) {
LAB_0001fb00:
    QArrayData::deallocate(local_34,2,4);
    QVar1 = local_38[0x14];
  }
  else {
    if (*(int *)local_34 != -1) {
      do {
        iVar4 = *(int *)local_34;
        bVar2 = (bool)hasExclusiveAccess(local_34);
      } while (!bVar2);
      *(int *)local_34 = iVar4 + -1;
      if (iVar4 + -1 == 0) goto LAB_0001fb00;
    }
    QVar1 = local_38[0x14];
  }
  if (QVar1 != (QTextStream)0x0) {
    QTextStream::operator<<(local_38,' ');
  }
  local_34 = (QArrayData *)&DAT_0003a0e4;
  QDebug::putString((QChar *)&local_38,0x3a0f4);
  if (local_38[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_38,' ');
  }
  if (*(int *)local_34 == 0) {
LAB_0001fad4:
    QArrayData::deallocate(local_34,2,4);
  }
  else if (*(int *)local_34 != -1) {
    do {
      iVar4 = *(int *)local_34;
      bVar2 = (bool)hasExclusiveAccess(local_34);
    } while (!bVar2);
    *(int *)local_34 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_0001fad4;
  }
  QDebug::~QDebug((QDebug *)&local_38);
  *param_1 = &DAT_0003a144;
LAB_0001f9dc:
  if (local_1c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== getCodedUniverse @ 0001fc1c size=1364

/* PsaProjectConfiguration::getCodedUniverse() */

void PsaProjectConfiguration::getCodedUniverse(void)

{
  bool bVar1;
  QTextStream *pQVar2;
  undefined4 *in_r0;
  undefined4 uVar3;
  int in_r1;
  char *pcVar4;
  size_t sVar5;
  uint uVar6;
  int iVar7;
  QArrayData *pQVar8;
  byte local_51;
  undefined4 local_50;
  QTextStream *local_4c;
  QArrayData *local_48;
  QArrayData *local_44;
  QArrayData *local_40;
  int local_3c;
  int local_38;
  int local_34;
  char *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  local_51 = 0;
  local_50 = 0;
  local_3c = ssw_ergUserReadData(0,0x10088a0,&local_51,1,&local_50);
  if (local_3c == 0) {
    local_30 = s_default_0003b624;
    local_40 = (QArrayData *)0x2;
    local_38 = local_3c;
    local_34 = local_3c;
    QMessageLogger::debug();
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_48,0x3a21c);
    QTextStream::operator<<(pQVar2,(QString *)&local_48);
    if (*(int *)local_48 == 0) {
LAB_0001fce8:
      QArrayData::deallocate(local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar7 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar7 + -1;
      if (iVar7 + -1 == 0) goto LAB_0001fce8;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_44,0x3b634);
    QTextStream::operator<<(pQVar2,(QString *)&local_44);
    if (*(int *)local_44 == 0) {
LAB_0001fd38:
      QArrayData::deallocate(local_44,2,4);
    }
    else if (*(int *)local_44 != -1) {
      do {
        iVar7 = *(int *)local_44;
        bVar1 = (bool)hasExclusiveAccess(local_44);
      } while (!bVar1);
      *(int *)local_44 = iVar7 + -1;
      if (iVar7 + -1 == 0) goto LAB_0001fd38;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
    QTextStream::operator<<(local_4c,(uint)local_51);
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
    QDebug::~QDebug((QDebug *)&local_4c);
    uVar6 = (uint)local_51;
    if (uVar6 < 8) goto LAB_0001ffd8;
    pcVar4 = "Pixel";
  }
  else {
    local_3c = 0;
    local_38 = 0;
    local_34 = 0;
    local_30 = s_default_0003b624;
    local_40 = (QArrayData *)0x2;
    QMessageLogger::critical();
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_48,0x3a21c);
    QTextStream::operator<<(pQVar2,(QString *)&local_48);
    if (*(int *)local_48 == 0) {
LAB_0001ff58:
      QArrayData::deallocate(local_48,2,4);
    }
    else if (*(int *)local_48 != -1) {
      do {
        iVar7 = *(int *)local_48;
        bVar1 = (bool)hasExclusiveAccess(local_48);
      } while (!bVar1);
      *(int *)local_48 = iVar7 + -1;
      if (iVar7 + -1 == 0) goto LAB_0001ff58;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
    pQVar2 = local_4c;
    QString::fromUtf8_helper((char *)&local_44,0x3b668);
    QTextStream::operator<<(pQVar2,(QString *)&local_44);
    if (*(int *)local_44 == 0) {
LAB_0001ffa8:
      QArrayData::deallocate(local_44,2,4);
    }
    else if (*(int *)local_44 != -1) {
      do {
        iVar7 = *(int *)local_44;
        bVar1 = (bool)hasExclusiveAccess(local_44);
      } while (!bVar1);
      *(int *)local_44 = iVar7 + -1;
      if (iVar7 + -1 == 0) goto LAB_0001ffa8;
    }
    if (local_4c[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_4c,' ');
    }
    QDebug::~QDebug((QDebug *)&local_4c);
    uVar6 = 0;
    local_51 = 0;
LAB_0001ffd8:
    pcVar4 = (&PTR_s_Pixel_0004a030)[uVar6];
    if (pcVar4 != (char *)0x0) {
      strlen(pcVar4);
    }
  }
  QString::fromUtf8_helper((char *)&local_40,(int)pcVar4);
  pQVar8 = *(QArrayData **)(in_r1 + 0x20);
  iVar7 = *(int *)pQVar8;
  *(QArrayData **)(in_r1 + 0x20) = local_40;
  if (iVar7 == 0) {
LAB_0002008c:
    local_40 = pQVar8;
    QArrayData::deallocate(pQVar8,2,4);
  }
  else if (iVar7 != -1) {
    do {
      iVar7 = *(int *)pQVar8;
      bVar1 = (bool)hasExclusiveAccess(pQVar8);
    } while (!bVar1);
    *(int *)pQVar8 = iVar7 + -1;
    if (iVar7 + -1 == 0) goto LAB_0002008c;
  }
  local_30 = s_default_0003b624;
  local_40 = (QArrayData *)0x2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  pQVar8 = local_48;
  QString::fromUtf8_helper((char *)&local_44,0x3b6d8);
  QTextStream::operator<<((QTextStream *)pQVar8,(QString *)&local_44);
  if (*(int *)local_44 != 0) {
    if (*(int *)local_44 == -1) goto LAB_0001fe4c;
    do {
      iVar7 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar7 + -1;
    if (iVar7 + -1 != 0) goto LAB_0001fe4c;
  }
  QArrayData::deallocate(local_44,2,4);
LAB_0001fe4c:
  if (*(QTextStream *)(local_48 + 0x14) != (QTextStream)0x0) {
    QTextStream::operator<<((QTextStream *)local_48,' ');
  }
  QDebug::putString((QChar *)&local_48,
                    *(int *)(in_r1 + 0x20) + *(int *)(*(int *)(in_r1 + 0x20) + 0xc));
  if (*(QTextStream *)(local_48 + 0x14) != (QTextStream)0x0) {
    QTextStream::operator<<((QTextStream *)local_48,' ');
  }
  QDebug::~QDebug((QDebug *)&local_48);
  if (local_51 < 8) {
    pcVar4 = (&PTR_s_Pixel_0004a050)[local_51];
    if (pcVar4 == (char *)0x0) {
      sVar5 = 0xffffffff;
    }
    else {
      sVar5 = strlen(pcVar4);
    }
  }
  else {
    sVar5 = 5;
    pcVar4 = "Pixel";
  }
  uVar3 = QString::fromAscii_helper(pcVar4,sVar5);
  *in_r0 = uVar3;
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== imageProviderList @ 000201f0 size=76

/* PsaProjectConfiguration::imageProviderList() const */

void PsaProjectConfiguration::imageProviderList(void)

{
  int iVar1;
  QList<ImageProviderData> *in_r0;
  int in_r1;
  
  iVar1 = __stack_chk_guard;
  QList<ImageProviderData>::QList(in_r0,(QList *)(in_r1 + 0x38));
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== updateImageProviders @ 00020244 size=2188

/* PsaProjectConfiguration::updateImageProviders() */

void __thiscall PsaProjectConfiguration::updateImageProviders(PsaProjectConfiguration *this)

{
  bool bVar1;
  QArrayData *pQVar2;
  QTextStream *this_00;
  QArrayData *pQVar3;
  int iVar4;
  int iVar5;
  QString *pQVar6;
  ImageProvider *this_01;
  undefined4 *puVar7;
  QArrayData *local_64;
  QArrayData *local_60;
  QArrayData *local_5c;
  QArrayData *local_58;
  QArrayData *local_54;
  QArrayData *local_50;
  QTextStream *local_4c;
  QArrayData *local_48;
  QArrayData *local_44;
  QArrayData *local_40;
  QArrayData *local_3c;
  QArrayData *local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_30 = s_default_0003b624;
  local_40 = (QArrayData *)&DAT_00000002;
  local_2c = __stack_chk_guard;
  local_3c = (QArrayData *)0x0;
  local_38 = (QArrayData *)0x0;
  local_34 = 0;
  QMessageLogger::debug();
  this_00 = local_4c;
  QString::fromUtf8_helper((char *)&local_48,0x3a250);
  QTextStream::operator<<(this_00,(QString *)&local_48);
  if (*(int *)local_48 == 0) {
LAB_000202e8:
    QArrayData::deallocate(local_48,2,4);
  }
  else if (*(int *)local_48 != -1) {
    do {
      iVar5 = *(int *)local_48;
      bVar1 = (bool)hasExclusiveAccess(local_48);
    } while (!bVar1);
    *(int *)local_48 = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_000202e8;
  }
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  QDebug::putString((QChar *)&local_4c,*(int *)(this + 0x28) + *(int *)(*(int *)(this + 0x28) + 0xc)
                   );
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  QDebug::putString((QChar *)&local_4c,*(int *)(this + 0x24) + *(int *)(*(int *)(this + 0x24) + 0xc)
                   );
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  QDebug::~QDebug((QDebug *)&local_4c);
  QList<ImageProviderData>::QList((QList<ImageProviderData> *)&local_48,(QList *)(this + 0x38));
  local_44 = local_48 + (*(int *)(local_48 + 8) + 4) * 4;
  iVar4 = ScreenInfo::instance();
  iVar5 = 0;
  if (iVar4 != 0) {
    iVar5 = ScreenInfo::displayCategory();
  }
  local_64 = (QArrayData *)QString::fromAscii_helper("",0);
  if (iVar5 != 0) {
    QString::fromUtf8_helper((char *)&local_40,0x3b714);
    pQVar3 = local_40;
    pQVar2 = local_64;
    iVar5 = *(int *)local_64;
    local_40 = local_64;
    local_64 = pQVar3;
    if (iVar5 == 0) {
LAB_00020abc:
      QArrayData::deallocate(pQVar2,2,4);
    }
    else if (iVar5 != -1) {
      do {
        iVar5 = *(int *)pQVar2;
        bVar1 = (bool)hasExclusiveAccess(pQVar2);
      } while (!bVar1);
      *(int *)pQVar2 = iVar5 + -1;
      if (iVar5 + -1 == 0) goto LAB_00020abc;
    }
  }
  if ((((local_44 != local_48 + (*(int *)(local_48 + 0xc) + 4) * 4) && (*(int *)(this + 0x10) != 0))
      && (*(int *)(*(int *)(this + 0x10) + 4) != 0)) && (*(int *)(this + 0x14) != 0)) {
    do {
      puVar7 = *(undefined4 **)local_44;
      local_40 = (QArrayData *)*puVar7;
      if (1 < *(int *)local_40 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(local_40);
        } while (!bVar1);
        *(int *)local_40 = *(int *)local_40 + 1;
      }
      local_3c = (QArrayData *)puVar7[1];
      if (1 < *(int *)local_3c + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(local_3c);
        } while (!bVar1);
        *(int *)local_3c = *(int *)local_3c + 1;
      }
      local_38 = (QArrayData *)puVar7[2];
      if (1 < *(int *)local_38 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(local_38);
        } while (!bVar1);
        *(int *)local_38 = *(int *)local_38 + 1;
      }
      local_34 = CONCAT31(local_34._1_3_,*(undefined1 *)(puVar7 + 3));
      local_44 = local_44 + 4;
      QString::operator=((QString *)&local_38,(QString *)&local_3c);
      local_4c = (QTextStream *)
                 ImageProviderData::
                 updatePath(QString_const&,QString_const&,QString_const&,QString_const&,QString_const&,QString_const&)
                 ::{lambda()#1}::operator()()::qstring_literal;
      QString::replace((QString *)&local_38,(QChar *)&local_4c,this + 0x2c,1);
      if (*(int *)local_4c == 0) {
LAB_00020434:
        QArrayData::deallocate((QArrayData *)local_4c,2,4);
      }
      else if (*(int *)local_4c != -1) {
        do {
          iVar5 = *(int *)local_4c;
          bVar1 = (bool)hasExclusiveAccess(local_4c);
        } while (!bVar1);
        *(int *)local_4c = iVar5 + -1;
        if (iVar5 + -1 == 0) goto LAB_00020434;
      }
      local_50 = (QArrayData *)
                 ImageProviderData::
                 updatePath(QString_const&,QString_const&,QString_const&,QString_const&,QString_const&,QString_const&)
                 ::{lambda()#2}::operator()()::qstring_literal;
      QString::replace((QString *)&local_38,&local_50,this + 0x24,1);
      if (*(int *)local_50 == 0) {
LAB_00020470:
        QArrayData::deallocate(local_50,2,4);
      }
      else if (*(int *)local_50 != -1) {
        do {
          iVar5 = *(int *)local_50;
          bVar1 = (bool)hasExclusiveAccess(local_50);
        } while (!bVar1);
        *(int *)local_50 = iVar5 + -1;
        if (iVar5 + -1 == 0) goto LAB_00020470;
      }
      local_54 = (QArrayData *)
                 ImageProviderData::
                 updatePath(QString_const&,QString_const&,QString_const&,QString_const&,QString_const&,QString_const&)
                 ::{lambda()#3}::operator()()::qstring_literal;
      QString::replace((QString *)&local_38,&local_54,this + 0x1c,1);
      if (*(int *)local_54 == 0) {
LAB_000204ac:
        QArrayData::deallocate(local_54,2,4);
      }
      else if (*(int *)local_54 != -1) {
        do {
          iVar5 = *(int *)local_54;
          bVar1 = (bool)hasExclusiveAccess(local_54);
        } while (!bVar1);
        *(int *)local_54 = iVar5 + -1;
        if (iVar5 + -1 == 0) goto LAB_000204ac;
      }
      local_58 = (QArrayData *)
                 ImageProviderData::
                 updatePath(QString_const&,QString_const&,QString_const&,QString_const&,QString_const&,QString_const&)
                 ::{lambda()#4}::operator()()::qstring_literal;
      QString::replace((QString *)&local_38,&local_58,&local_64,1);
      if (*(int *)local_58 == 0) {
LAB_000204ec:
        QArrayData::deallocate(local_58,2,4);
      }
      else if (*(int *)local_58 != -1) {
        do {
          iVar5 = *(int *)local_58;
          bVar1 = (bool)hasExclusiveAccess(local_58);
        } while (!bVar1);
        *(int *)local_58 = iVar5 + -1;
        if (iVar5 + -1 == 0) goto LAB_000204ec;
      }
      local_5c = (QArrayData *)
                 ImageProviderData::
                 updatePath(QString_const&,QString_const&,QString_const&,QString_const&,QString_const&,QString_const&)
                 ::{lambda()#5}::operator()()::qstring_literal;
      QString::replace((QString *)&local_38,&local_5c,this + 0x30,1);
      if (*(int *)local_5c == 0) {
LAB_0002052c:
        QArrayData::deallocate(local_5c,2,4);
      }
      else if (*(int *)local_5c != -1) {
        do {
          iVar5 = *(int *)local_5c;
          bVar1 = (bool)hasExclusiveAccess(local_5c);
        } while (!bVar1);
        *(int *)local_5c = iVar5 + -1;
        if (iVar5 + -1 == 0) goto LAB_0002052c;
      }
      local_60 = (QArrayData *)
                 ImageProviderData::
                 updatePath(QString_const&,QString_const&,QString_const&,QString_const&,QString_const&,QString_const&)
                 ::{lambda()#6}::operator()()::qstring_literal;
      QString::replace((QString *)&local_38,&local_60,this + 0x28,1);
      if (*(int *)local_60 == 0) {
LAB_0002056c:
        QArrayData::deallocate(local_60,2,4);
      }
      else if (*(int *)local_60 != -1) {
        do {
          iVar5 = *(int *)local_60;
          bVar1 = (bool)hasExclusiveAccess(local_60);
        } while (!bVar1);
        *(int *)local_60 = iVar5 + -1;
        if (iVar5 + -1 == 0) goto LAB_0002056c;
      }
      pQVar6 = (QString *)0x0;
      if ((*(int *)(this + 0x10) != 0) &&
         (pQVar6 = (QString *)0x0, *(int *)(*(int *)(this + 0x10) + 4) != 0)) {
        pQVar6 = *(QString **)(this + 0x14);
      }
      local_4c = (QTextStream *)local_40;
      if (1 < *(int *)local_40 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(local_40);
        } while (!bVar1);
        *(int *)local_40 = *(int *)local_40 + 1;
      }
      iVar5 = QQmlEngine::imageProvider(pQVar6);
      this_01 = (ImageProvider *)0x0;
      if (iVar5 != 0) {
        this_01 = (ImageProvider *)
                  __dynamic_cast(iVar5,&QQmlImageProviderBase::typeinfo,&ImageProvider::typeinfo,0);
      }
      if (*(int *)local_4c == 0) {
LAB_000205f8:
        QArrayData::deallocate((QArrayData *)local_4c,2,4);
      }
      else if (*(int *)local_4c != -1) {
        do {
          iVar5 = *(int *)local_4c;
          bVar1 = (bool)hasExclusiveAccess(local_4c);
        } while (!bVar1);
        *(int *)local_4c = iVar5 + -1;
        if (iVar5 + -1 == 0) goto LAB_000205f8;
      }
      if (this_01 != (ImageProvider *)0x0) {
        local_4c = (QTextStream *)local_38;
        if (1 < *(int *)local_38 + 1U) {
          do {
            bVar1 = (bool)hasExclusiveAccess(local_38);
          } while (!bVar1);
          *(int *)local_38 = *(int *)local_38 + 1;
        }
        ImageProvider::updatePath(this_01,(QString *)&local_4c);
        if (*(int *)local_4c == 0) {
LAB_00020654:
          QArrayData::deallocate((QArrayData *)local_4c,2,4);
        }
        else if (*(int *)local_4c != -1) {
          do {
            iVar5 = *(int *)local_4c;
            bVar1 = (bool)hasExclusiveAccess(local_4c);
          } while (!bVar1);
          *(int *)local_4c = iVar5 + -1;
          if (iVar5 + -1 == 0) goto LAB_00020654;
        }
      }
      if (*(int *)local_38 == 0) {
LAB_00020670:
        QArrayData::deallocate(local_38,2,4);
      }
      else if (*(int *)local_38 != -1) {
        do {
          iVar5 = *(int *)local_38;
          bVar1 = (bool)hasExclusiveAccess(local_38);
        } while (!bVar1);
        *(int *)local_38 = iVar5 + -1;
        if (iVar5 + -1 == 0) goto LAB_00020670;
      }
      if (*(int *)local_3c == 0) {
LAB_0002068c:
        QArrayData::deallocate(local_3c,2,4);
      }
      else if (*(int *)local_3c != -1) {
        do {
          iVar5 = *(int *)local_3c;
          bVar1 = (bool)hasExclusiveAccess(local_3c);
        } while (!bVar1);
        *(int *)local_3c = iVar5 + -1;
        if (iVar5 + -1 == 0) goto LAB_0002068c;
      }
      if (*(int *)local_40 == 0) {
LAB_000206a8:
        QArrayData::deallocate(local_40,2,4);
      }
      else if (*(int *)local_40 != -1) {
        do {
          iVar5 = *(int *)local_40;
          bVar1 = (bool)hasExclusiveAccess(local_40);
        } while (!bVar1);
        *(int *)local_40 = iVar5 + -1;
        if (iVar5 + -1 == 0) goto LAB_000206a8;
      }
    } while (((local_44 != local_48 + (*(int *)(local_48 + 0xc) + 4) * 4) &&
             (*(int *)(this + 0x10) != 0)) &&
            ((*(int *)(*(int *)(this + 0x10) + 4) != 0 && (*(int *)(this + 0x14) != 0))));
  }
  if (*(int *)local_64 != 0) {
    if (*(int *)local_64 == -1) goto LAB_0002080c;
    do {
      iVar5 = *(int *)local_64;
      bVar1 = (bool)hasExclusiveAccess(local_64);
    } while (!bVar1);
    *(int *)local_64 = iVar5 + -1;
    if (iVar5 + -1 != 0) goto LAB_0002080c;
  }
  QArrayData::deallocate(local_64,2,4);
LAB_0002080c:
  QList<ImageProviderData>::~QList((QList<ImageProviderData> *)&local_48);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== onDisplayCategoryChanged @ 00020b84 size=64

/* WARNING: Removing unreachable block (ram,0x00020bc0) */
/* PsaProjectConfiguration::onDisplayCategoryChanged(ScreenInfo::DisplayCategory) */

void PsaProjectConfiguration::onDisplayCategoryChanged(PsaProjectConfiguration *param_1)

{
  updateImageProviders(param_1);
  return;
}



//==== onCarlineChanged @ 00020bcc size=868

/* PsaProjectConfiguration::onCarlineChanged() */

void __thiscall PsaProjectConfiguration::onCarlineChanged(PsaProjectConfiguration *this)

{
  bool bVar1;
  int iVar2;
  uint uVar3;
  QArrayData *pQVar4;
  DynamicImageSwitcher *this_00;
  int iVar5;
  QArrayData *local_40;
  QArrayData *local_3c;
  undefined4 local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  char *local_28;
  int local_24;
  
  local_24 = __stack_chk_guard;
  if (((*(int *)(this + 0x10) == 0) || (*(int *)(*(int *)(this + 0x10) + 4) == 0)) ||
     (*(int *)(this + 0x14) == 0)) goto LAB_00020e00;
  QQmlEngine::rootContext();
  local_40 = (QArrayData *)&DAT_0003a288;
  QQmlContext::contextProperty((QString *)&local_38);
  iVar2 = QVariant::userType();
  uVar3 = QMetaType::typeFlags(iVar2);
  if ((uVar3 & 8) == 0) {
    iVar2 = QVariant::userType();
    if (iVar2 == 0x27) {
      QVariant::constData();
    }
    else {
      QVariant::convert((int)&local_38,(void *)0x27);
    }
  }
  iVar2 = QMetaObject::cast((QObject *)&QObject::staticMetaObject);
  QVariant::~QVariant((QVariant *)&local_38);
  if (*(int *)local_40 == 0) {
LAB_00020c80:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar5 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_00020c80;
  }
  if (iVar2 != 0) {
    QObject::property((char *)&local_38);
    iVar2 = QVariant::userType();
    uVar3 = QMetaType::typeFlags(iVar2);
    if ((uVar3 & 8) == 0) {
      iVar2 = QVariant::userType();
      if (iVar2 == 0x27) {
        QVariant::constData();
      }
      else {
        QVariant::convert((int)&local_38,(void *)0x27);
      }
    }
    iVar2 = QMetaObject::cast((QObject *)&QObject::staticMetaObject);
    QVariant::~QVariant((QVariant *)&local_38);
    if (iVar2 != 0) {
      QObject::property((char *)&local_38);
      QVariant::toString();
      pQVar4 = *(QArrayData **)(this + 0x28);
      iVar2 = *(int *)pQVar4;
      *(QArrayData **)(this + 0x28) = local_3c;
      local_3c = pQVar4;
      if (iVar2 == 0) {
LAB_00020d20:
        QArrayData::deallocate(pQVar4,2,4);
      }
      else if (iVar2 != -1) {
        do {
          iVar2 = *(int *)pQVar4;
          bVar1 = (bool)hasExclusiveAccess(pQVar4);
        } while (!bVar1);
        *(int *)pQVar4 = iVar2 + -1;
        if (iVar2 + -1 == 0) goto LAB_00020d20;
      }
      QVariant::~QVariant((QVariant *)&local_38);
    }
  }
  this_00 = (DynamicImageSwitcher *)DynamicImageSwitcher::instance();
  if (this_00 != (DynamicImageSwitcher *)0x0) {
    DynamicImageSwitcher::setCarline(this_00,(QString *)(this + 0x28));
  }
  updateImageProviders(this);
  local_28 = s_default_0003b624;
  local_34 = 0;
  local_30 = 0;
  local_2c = 0;
  local_38 = 2;
  QMessageLogger::debug();
  pQVar4 = local_40;
  QString::fromUtf8_helper((char *)&local_3c,0x3b740);
  QTextStream::operator<<((QTextStream *)pQVar4,(QString *)&local_3c);
  if (*(int *)local_3c == 0) {
LAB_00020db4:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar2 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar2 + -1;
    if (iVar2 + -1 == 0) goto LAB_00020db4;
  }
  if (*(QTextStream *)(local_40 + 0x14) != (QTextStream)0x0) {
    QTextStream::operator<<((QTextStream *)local_40,' ');
  }
  QDebug::putString((QChar *)&local_40,*(int *)(this + 0x28) + *(int *)(*(int *)(this + 0x28) + 0xc)
                   );
  if (*(QTextStream *)(local_40 + 0x14) != (QTextStream)0x0) {
    QTextStream::operator<<((QTextStream *)local_40,' ');
  }
  QDebug::~QDebug((QDebug *)&local_40);
LAB_00020e00:
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== onAmbianceChanged @ 00020f90 size=724

/* PsaProjectConfiguration::onAmbianceChanged() */

void __thiscall PsaProjectConfiguration::onAmbianceChanged(PsaProjectConfiguration *this)

{
  bool bVar1;
  QArrayData *pQVar2;
  QArrayData *pQVar3;
  int iVar4;
  uint uVar5;
  DynamicImageSwitcher *this_00;
  int iVar6;
  QArrayData *local_68;
  QArrayData *local_64;
  QString local_58 [16];
  QVariant local_48 [16];
  QArrayData *local_38 [5];
  int local_24;
  
  local_24 = __stack_chk_guard;
  if (((*(int *)(this + 0x10) == 0) || (*(int *)(*(int *)(this + 0x10) + 4) == 0)) ||
     (*(int *)(this + 0x14) == 0)) goto LAB_0002114c;
  local_68 = (QArrayData *)&DAT_0003a2b4;
  QQmlEngine::rootContext();
  local_38[0] = (QArrayData *)&DAT_0003a2dc;
  QQmlContext::contextProperty(local_58);
  iVar4 = QVariant::userType();
  uVar5 = QMetaType::typeFlags(iVar4);
  if ((uVar5 & 8) == 0) {
    iVar4 = QVariant::userType();
    if (iVar4 == 0x27) {
      QVariant::constData();
    }
    else {
      QVariant::convert((int)local_58,(void *)0x27);
    }
  }
  iVar4 = QMetaObject::cast((QObject *)&QObject::staticMetaObject);
  QVariant::~QVariant((QVariant *)local_58);
  if (*(int *)local_38[0] == 0) {
LAB_0002105c:
    QArrayData::deallocate(local_38[0],2,4);
  }
  else if (*(int *)local_38[0] != -1) {
    do {
      iVar6 = *(int *)local_38[0];
      bVar1 = (bool)hasExclusiveAccess(local_38[0]);
    } while (!bVar1);
    *(int *)local_38[0] = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_0002105c;
  }
  if (iVar4 != 0) {
    QObject::property((char *)local_48);
    iVar4 = QVariant::userType();
    uVar5 = QMetaType::typeFlags(iVar4);
    if ((uVar5 & 8) == 0) {
      iVar4 = QVariant::userType();
      if (iVar4 == 0x27) {
        QVariant::constData();
      }
      else {
        QVariant::convert((int)local_48,(void *)0x27);
      }
    }
    iVar4 = QMetaObject::cast((QObject *)&QObject::staticMetaObject);
    QVariant::~QVariant(local_48);
    if (iVar4 != 0) {
      QObject::property((char *)local_38);
      QVariant::toString();
      pQVar3 = local_64;
      pQVar2 = local_68;
      iVar4 = *(int *)local_68;
      local_64 = local_68;
      local_68 = pQVar3;
      if (iVar4 == 0) {
LAB_000210f4:
        QArrayData::deallocate(pQVar2,2,4);
      }
      else if (iVar4 != -1) {
        do {
          iVar4 = *(int *)pQVar2;
          bVar1 = (bool)hasExclusiveAccess(pQVar2);
        } while (!bVar1);
        *(int *)pQVar2 = iVar4 + -1;
        if (iVar4 + -1 == 0) goto LAB_000210f4;
      }
      QVariant::~QVariant((QVariant *)local_38);
    }
  }
  QString::operator=((QString *)(this + 0x30),(QString *)&local_68);
  this_00 = (DynamicImageSwitcher *)DynamicImageSwitcher::instance();
  if (this_00 != (DynamicImageSwitcher *)0x0) {
    DynamicImageSwitcher::setAmbiance(this_00,(QString *)&local_68);
  }
  updateImageProviders(this);
  if (*(int *)local_68 != 0) {
    if (*(int *)local_68 == -1) goto LAB_0002114c;
    do {
      iVar4 = *(int *)local_68;
      bVar1 = (bool)hasExclusiveAccess(local_68);
    } while (!bVar1);
    *(int *)local_68 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0002114c;
  }
  QArrayData::deallocate(local_68,2,4);
LAB_0002114c:
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== engineReady @ 000212bc size=3968

/* PsaProjectConfiguration::engineReady(QQmlEngine*, UiKitPlugin*) */

void __thiscall
PsaProjectConfiguration::engineReady
          (PsaProjectConfiguration *this,QQmlEngine *param_1,UiKitPlugin *param_2)

{
  bool bVar1;
  QArrayData *pQVar2;
  int *piVar3;
  SystemInfo *this_00;
  uint uVar4;
  QArrayData *pQVar5;
  DynamicImageSwitcher *this_01;
  ImageProvider *this_02;
  LanguageConstants *this_03;
  undefined4 uVar6;
  int iVar7;
  int iVar8;
  int *piVar9;
  QString *this_04;
  undefined4 *puVar10;
  QArrayData *local_ec;
  Connection aCStack_e8 [4];
  Connection aCStack_e4 [4];
  QArrayData *local_e0;
  QArrayData *local_dc;
  QArrayData *local_d8;
  Connection aCStack_d4 [4];
  Connection aCStack_d0 [16];
  QArrayData *local_c0;
  QArrayData *local_bc;
  QArrayData *local_b8;
  QArrayData *local_b4;
  QArrayData *local_b0;
  QArrayData *local_ac;
  QArrayData *local_a8 [2];
  int local_a0;
  undefined4 *local_9c;
  QArrayData *local_98;
  QArrayData *local_94;
  QString local_90 [16];
  QVariant local_80 [16];
  QVariant local_70 [16];
  QVariant aQStack_60 [16];
  QArrayData *local_50 [4];
  QArrayData *local_40;
  QArrayData *local_3c;
  QArrayData *local_38;
  bool local_34;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  if (param_1 == (QQmlEngine *)0x0) {
    piVar9 = *(int **)(this + 0x10);
    if (piVar9 != (int *)0x0) {
      piVar3 = (int *)0x0;
LAB_00021338:
      do {
        iVar7 = *piVar9;
        bVar1 = (bool)hasExclusiveAccess(piVar9);
      } while (!bVar1);
      *piVar9 = iVar7 + -1;
      if ((iVar7 + -1 == 0) && (*(void **)(this + 0x10) != (void *)0x0)) {
        operator_delete(*(void **)(this + 0x10));
      }
      goto LAB_00021354;
    }
  }
  else {
    piVar3 = (int *)QtSharedPointer::ExternalRefCountData::getAndRef((QObject *)param_1);
    piVar9 = *(int **)(this + 0x10);
    if (piVar3 != piVar9) {
      if (piVar3 != (int *)0x0) {
        do {
          bVar1 = (bool)hasExclusiveAccess(piVar3);
        } while (!bVar1);
        *piVar3 = *piVar3 + 1;
        piVar9 = *(int **)(this + 0x10);
      }
      if (piVar9 != (int *)0x0) goto LAB_00021338;
LAB_00021354:
      *(int **)(this + 0x10) = piVar3;
      *(QQmlEngine **)(this + 0x14) = param_1;
    }
    if (piVar3 != (int *)0x0) {
      do {
        iVar7 = *piVar3;
        bVar1 = (bool)hasExclusiveAccess(piVar3);
      } while (!bVar1);
      *piVar3 = iVar7 + -1;
      if (iVar7 + -1 == 0) {
        operator_delete(piVar3);
      }
    }
  }
  *(UiKitPlugin **)(this + 0x18) = param_2;
  this_00 = (SystemInfo *)SystemInfo::instance();
  if (this_00 != (SystemInfo *)0x0) {
    SystemInfo::setUniverseName(this_00,(QString *)(this + 0x1c));
    SystemInfo::setBrandName(this_00,(QString *)(this + 0x20));
  }
  local_ec = (QArrayData *)&QArrayData::shared_null;
  QQmlEngine::rootContext();
  local_40 = (QArrayData *)QString::fromAscii_helper("configuration",0xd);
  QQmlContext::contextProperty(local_90);
  iVar7 = QVariant::userType();
  uVar4 = QMetaType::typeFlags(iVar7);
  if ((uVar4 & 8) == 0) {
    iVar7 = QVariant::userType();
    if (iVar7 == 0x27) {
      QVariant::constData();
    }
    else {
      QVariant::convert((int)local_90,(void *)0x27);
    }
  }
  iVar7 = QMetaObject::cast((QObject *)&QObject::staticMetaObject);
  QVariant::~QVariant((QVariant *)local_90);
  if (*(int *)local_40 == 0) {
LAB_00021458:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar8 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar8 + -1;
    if (iVar8 + -1 == 0) goto LAB_00021458;
  }
  pQVar5 = local_ec;
  iVar8 = *(int *)local_ec;
  local_ec = (QArrayData *)&DAT_0003a308;
  if (iVar8 == 0) {
LAB_00021484:
    QArrayData::deallocate(pQVar5,2,4);
  }
  else if (iVar8 != -1) {
    do {
      iVar8 = *(int *)pQVar5;
      bVar1 = (bool)hasExclusiveAccess(pQVar5);
    } while (!bVar1);
    *(int *)pQVar5 = iVar8 + -1;
    if (iVar8 + -1 == 0) goto LAB_00021484;
  }
  if (iVar7 != 0) {
    QObject::connect(aCStack_e8,iVar7,"2sgnCarlineChanged()",this,"1onCarlineChanged()",0);
    QMetaObject::Connection::~Connection(aCStack_e8);
    QObject::connect(aCStack_e4,iVar7,"2sgnAmbianceChanged()",this,"1onAmbianceChanged()",0);
    QMetaObject::Connection::~Connection(aCStack_e4);
    QObject::property((char *)local_80);
    iVar7 = QVariant::userType();
    uVar4 = QMetaType::typeFlags(iVar7);
    if ((uVar4 & 8) == 0) {
      iVar7 = QVariant::userType();
      if (iVar7 == 0x27) {
        QVariant::constData();
      }
      else {
        QVariant::convert((int)local_80,(void *)0x27);
      }
    }
    iVar7 = QMetaObject::cast((QObject *)&QObject::staticMetaObject);
    QVariant::~QVariant(local_80);
    QObject::property((char *)local_70);
    iVar8 = QVariant::userType();
    uVar4 = QMetaType::typeFlags(iVar8);
    if ((uVar4 & 8) == 0) {
      iVar8 = QVariant::userType();
      if (iVar8 == 0x27) {
        QVariant::constData();
      }
      else {
        QVariant::convert((int)local_70,(void *)0x27);
      }
    }
    iVar8 = QMetaObject::cast((QObject *)&QObject::staticMetaObject);
    QVariant::~QVariant(local_70);
    if (iVar7 != 0) {
      QObject::property((char *)aQStack_60);
      QVariant::toString();
      pQVar2 = local_e0;
      pQVar5 = local_ec;
      iVar7 = *(int *)local_ec;
      local_e0 = local_ec;
      local_ec = pQVar2;
      if (iVar7 == 0) {
LAB_00021600:
        QArrayData::deallocate(pQVar5,2,4);
      }
      else if (iVar7 != -1) {
        do {
          iVar7 = *(int *)pQVar5;
          bVar1 = (bool)hasExclusiveAccess(pQVar5);
        } while (!bVar1);
        *(int *)pQVar5 = iVar7 + -1;
        if (iVar7 + -1 == 0) goto LAB_00021600;
      }
      QVariant::~QVariant(aQStack_60);
    }
    if (iVar8 != 0) {
      QObject::property((char *)local_50);
      QVariant::toString();
      pQVar5 = *(QArrayData **)(this + 0x28);
      iVar7 = *(int *)pQVar5;
      *(QArrayData **)(this + 0x28) = local_dc;
      local_dc = pQVar5;
      if (iVar7 == 0) {
LAB_00021668:
        QArrayData::deallocate(pQVar5,2,4);
      }
      else if (iVar7 != -1) {
        do {
          iVar7 = *(int *)pQVar5;
          bVar1 = (bool)hasExclusiveAccess(pQVar5);
        } while (!bVar1);
        *(int *)pQVar5 = iVar7 + -1;
        if (iVar7 + -1 == 0) goto LAB_00021668;
      }
      QVariant::~QVariant((QVariant *)local_50);
      local_40 = *(QArrayData **)(this + 0x28);
      if (1 < *(int *)local_40 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(local_40);
        } while (!bVar1);
        *(int *)local_40 = *(int *)local_40 + 1;
      }
      QString::chop((int)&local_40);
      if (this_00 != (SystemInfo *)0x0) {
        SystemInfo::setCarlineNumber(this_00,(QString *)&local_40);
      }
      if (*(int *)local_40 == 0) {
LAB_000216dc:
        QArrayData::deallocate(local_40,2,4);
      }
      else if (*(int *)local_40 != -1) {
        do {
          iVar7 = *(int *)local_40;
          bVar1 = (bool)hasExclusiveAccess(local_40);
        } while (!bVar1);
        *(int *)local_40 = iVar7 + -1;
        if (iVar7 + -1 == 0) goto LAB_000216dc;
      }
    }
  }
  this_04 = (QString *)(this + 0x30);
  QString::operator=(this_04,(QString *)&local_ec);
  this_01 = (DynamicImageSwitcher *)DynamicImageSwitcher::instance();
  if (this_01 != (DynamicImageSwitcher *)0x0) {
    DynamicImageSwitcher::initialize
              (this_01,(QString *)(this + 0x24),this_04,(QString *)(this + 0x28));
  }
  iVar8 = ScreenInfo::instance();
  iVar7 = 0;
  if (iVar8 != 0) {
    iVar7 = ScreenInfo::displayCategory();
  }
  local_d8 = (QArrayData *)QString::fromAscii_helper("",0);
  if (iVar7 != 0) {
    QString::fromUtf8_helper((char *)&local_c0,0x3b714);
    pQVar2 = local_c0;
    pQVar5 = local_d8;
    iVar7 = *(int *)local_d8;
    local_c0 = local_d8;
    local_d8 = pQVar2;
    if (iVar7 == 0) {
LAB_00021788:
      QArrayData::deallocate(pQVar5,2,4);
    }
    else if (iVar7 != -1) {
      do {
        iVar7 = *(int *)pQVar5;
        bVar1 = (bool)hasExclusiveAccess(pQVar5);
      } while (!bVar1);
      *(int *)pQVar5 = iVar7 + -1;
      if (iVar7 + -1 == 0) goto LAB_00021788;
    }
  }
  QList<ImageProviderData>::QList((QList<ImageProviderData> *)&local_a0,(QList *)(this + 0x38));
  local_9c = (undefined4 *)(local_a0 + (*(int *)(local_a0 + 8) + 4) * 4);
  if (local_9c != (undefined4 *)(local_a0 + (*(int *)(local_a0 + 0xc) + 4) * 4)) {
    do {
      puVar10 = (undefined4 *)*local_9c;
      local_9c = local_9c + 1;
      local_40 = (QArrayData *)*puVar10;
      if (1 < *(int *)local_40 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(local_40);
        } while (!bVar1);
        *(int *)local_40 = *(int *)local_40 + 1;
      }
      local_3c = (QArrayData *)puVar10[1];
      if (1 < *(int *)local_3c + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(local_3c);
        } while (!bVar1);
        *(int *)local_3c = *(int *)local_3c + 1;
      }
      local_38 = (QArrayData *)puVar10[2];
      if (1 < *(int *)local_38 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(local_38);
        } while (!bVar1);
        *(int *)local_38 = *(int *)local_38 + 1;
      }
      local_34 = *(bool *)(puVar10 + 3);
      QString::operator=((QString *)&local_38,(QString *)&local_3c);
      local_a8[0] = (QArrayData *)
                    ImageProviderData::
                    updatePath(QString_const&,QString_const&,QString_const&,QString_const&,QString_const&,QString_const&)
                    ::{lambda()#1}::operator()()::qstring_literal;
      QString::replace((QString *)&local_38,local_a8,this + 0x2c,1);
      if (*(int *)local_a8[0] == 0) {
LAB_00021840:
        QArrayData::deallocate(local_a8[0],2,4);
      }
      else if (*(int *)local_a8[0] != -1) {
        do {
          iVar7 = *(int *)local_a8[0];
          bVar1 = (bool)hasExclusiveAccess(local_a8[0]);
        } while (!bVar1);
        *(int *)local_a8[0] = iVar7 + -1;
        if (iVar7 + -1 == 0) goto LAB_00021840;
      }
      local_ac = (QArrayData *)
                 ImageProviderData::
                 updatePath(QString_const&,QString_const&,QString_const&,QString_const&,QString_const&,QString_const&)
                 ::{lambda()#2}::operator()()::qstring_literal;
      QString::replace((QString *)&local_38,&local_ac,this + 0x24,1);
      if (*(int *)local_ac == 0) {
LAB_0002187c:
        QArrayData::deallocate(local_ac,2,4);
      }
      else if (*(int *)local_ac != -1) {
        do {
          iVar7 = *(int *)local_ac;
          bVar1 = (bool)hasExclusiveAccess(local_ac);
        } while (!bVar1);
        *(int *)local_ac = iVar7 + -1;
        if (iVar7 + -1 == 0) goto LAB_0002187c;
      }
      local_b0 = (QArrayData *)
                 ImageProviderData::
                 updatePath(QString_const&,QString_const&,QString_const&,QString_const&,QString_const&,QString_const&)
                 ::{lambda()#3}::operator()()::qstring_literal;
      QString::replace((QString *)&local_38,&local_b0,this + 0x1c,1);
      if (*(int *)local_b0 == 0) {
LAB_000218b8:
        QArrayData::deallocate(local_b0,2,4);
      }
      else if (*(int *)local_b0 != -1) {
        do {
          iVar7 = *(int *)local_b0;
          bVar1 = (bool)hasExclusiveAccess(local_b0);
        } while (!bVar1);
        *(int *)local_b0 = iVar7 + -1;
        if (iVar7 + -1 == 0) goto LAB_000218b8;
      }
      local_b4 = (QArrayData *)
                 ImageProviderData::
                 updatePath(QString_const&,QString_const&,QString_const&,QString_const&,QString_const&,QString_const&)
                 ::{lambda()#4}::operator()()::qstring_literal;
      QString::replace((QString *)&local_38,&local_b4,&local_d8,1);
      if (*(int *)local_b4 == 0) {
LAB_000218f4:
        QArrayData::deallocate(local_b4,2,4);
      }
      else if (*(int *)local_b4 != -1) {
        do {
          iVar7 = *(int *)local_b4;
          bVar1 = (bool)hasExclusiveAccess(local_b4);
        } while (!bVar1);
        *(int *)local_b4 = iVar7 + -1;
        if (iVar7 + -1 == 0) goto LAB_000218f4;
      }
      local_b8 = (QArrayData *)
                 ImageProviderData::
                 updatePath(QString_const&,QString_const&,QString_const&,QString_const&,QString_const&,QString_const&)
                 ::{lambda()#5}::operator()()::qstring_literal;
      QString::replace((QString *)&local_38,&local_b8,this_04,1);
      if (*(int *)local_b8 == 0) {
LAB_00021934:
        QArrayData::deallocate(local_b8,2,4);
      }
      else if (*(int *)local_b8 != -1) {
        do {
          iVar7 = *(int *)local_b8;
          bVar1 = (bool)hasExclusiveAccess(local_b8);
        } while (!bVar1);
        *(int *)local_b8 = iVar7 + -1;
        if (iVar7 + -1 == 0) goto LAB_00021934;
      }
      local_bc = (QArrayData *)
                 ImageProviderData::
                 updatePath(QString_const&,QString_const&,QString_const&,QString_const&,QString_const&,QString_const&)
                 ::{lambda()#6}::operator()()::qstring_literal;
      QString::replace((QString *)&local_38,&local_bc,this + 0x28,1);
      if (*(int *)local_bc == 0) {
LAB_00021974:
        QArrayData::deallocate(local_bc,2,4);
      }
      else if (*(int *)local_bc != -1) {
        do {
          iVar7 = *(int *)local_bc;
          bVar1 = (bool)hasExclusiveAccess(local_bc);
        } while (!bVar1);
        *(int *)local_bc = iVar7 + -1;
        if (iVar7 + -1 == 0) goto LAB_00021974;
      }
      this_02 = operator_new(0x10);
      ImageProvider::ImageProvider(this_02);
      local_50[0] = local_38;
      if (1 < *(int *)local_38 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(local_38);
        } while (!bVar1);
        *(int *)local_38 = *(int *)local_38 + 1;
      }
      ImageProvider::updatePath(this_02,(QString *)local_50);
      if (*(int *)local_50[0] == 0) {
LAB_000219dc:
        QArrayData::deallocate(local_50[0],2,4);
      }
      else if (*(int *)local_50[0] != -1) {
        do {
          iVar7 = *(int *)local_50[0];
          bVar1 = (bool)hasExclusiveAccess(local_50[0]);
        } while (!bVar1);
        *(int *)local_50[0] = iVar7 + -1;
        if (iVar7 + -1 == 0) goto LAB_000219dc;
      }
      ImageProvider::setUseAmbiance(this_02,local_34);
      local_50[0] = local_40;
      if (1 < *(int *)local_40 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(local_40);
        } while (!bVar1);
        *(int *)local_40 = *(int *)local_40 + 1;
      }
      QQmlEngine::addImageProvider((QString *)param_1,(QQmlImageProviderBase *)local_50);
      if (*(int *)local_50[0] == 0) {
LAB_00021a40:
        QArrayData::deallocate(local_50[0],2,4);
      }
      else if (*(int *)local_50[0] != -1) {
        do {
          iVar7 = *(int *)local_50[0];
          bVar1 = (bool)hasExclusiveAccess(local_50[0]);
        } while (!bVar1);
        *(int *)local_50[0] = iVar7 + -1;
        if (iVar7 + -1 == 0) goto LAB_00021a40;
      }
      if (*(int *)local_38 == 0) {
LAB_00021a5c:
        QArrayData::deallocate(local_38,2,4);
      }
      else if (*(int *)local_38 != -1) {
        do {
          iVar7 = *(int *)local_38;
          bVar1 = (bool)hasExclusiveAccess(local_38);
        } while (!bVar1);
        *(int *)local_38 = iVar7 + -1;
        if (iVar7 + -1 == 0) goto LAB_00021a5c;
      }
      if (*(int *)local_3c == 0) {
LAB_00021a78:
        QArrayData::deallocate(local_3c,2,4);
      }
      else if (*(int *)local_3c != -1) {
        do {
          iVar7 = *(int *)local_3c;
          bVar1 = (bool)hasExclusiveAccess(local_3c);
        } while (!bVar1);
        *(int *)local_3c = iVar7 + -1;
        if (iVar7 + -1 == 0) goto LAB_00021a78;
      }
      if (*(int *)local_40 == 0) {
LAB_00021a94:
        QArrayData::deallocate(local_40,2,4);
      }
      else if (*(int *)local_40 != -1) {
        do {
          iVar7 = *(int *)local_40;
          bVar1 = (bool)hasExclusiveAccess(local_40);
        } while (!bVar1);
        *(int *)local_40 = iVar7 + -1;
        if (iVar7 + -1 == 0) goto LAB_00021a94;
      }
    } while (local_9c != (undefined4 *)(local_a0 + (*(int *)(local_a0 + 0xc) + 4) * 4));
  }
  QQmlEngine::rootContext();
  local_50[0] = (QArrayData *)&DAT_0003a330;
  QQmlContext::contextProperty((QString *)&local_40);
  iVar7 = QVariant::userType();
  uVar4 = QMetaType::typeFlags(iVar7);
  if ((uVar4 & 8) == 0) {
    iVar7 = QVariant::userType();
    if (iVar7 == 0x27) {
      QVariant::constData();
    }
    else {
      QVariant::convert((int)&local_40,(void *)0x27);
    }
  }
  iVar7 = QMetaObject::cast((QObject *)&QObject::staticMetaObject);
  QVariant::~QVariant((QVariant *)&local_40);
  if (*(int *)local_50[0] == 0) {
LAB_00021dd8:
    QArrayData::deallocate(local_50[0],2,4);
  }
  else if (*(int *)local_50[0] != -1) {
    do {
      iVar8 = *(int *)local_50[0];
      bVar1 = (bool)hasExclusiveAccess(local_50[0]);
    } while (!bVar1);
    *(int *)local_50[0] = iVar8 + -1;
    if (iVar8 + -1 == 0) goto LAB_00021dd8;
  }
  if (iVar7 != 0) {
    QObject::connect(aCStack_d4,iVar7,
                     "2sgnLanguageChanged(const Internationalization::LanguageDescriptor& )",this,
                     "2translate()",0);
    QMetaObject::Connection::~Connection(aCStack_d4);
    iVar8 = LanguageConstants::instance();
    if (iVar8 != 0) {
      this_03 = (LanguageConstants *)LanguageConstants::instance();
      CLanguageClient::getCurrentLanguage();
      LanguageConstants::languageChanged(this_03,(LanguageDescriptor *)&local_98);
      if (*(int *)local_94 == 0) {
LAB_00021e64:
        QArrayData::deallocate(local_94,2,4);
      }
      else if (*(int *)local_94 != -1) {
        do {
          iVar8 = *(int *)local_94;
          bVar1 = (bool)hasExclusiveAccess(local_94);
        } while (!bVar1);
        *(int *)local_94 = iVar8 + -1;
        if (iVar8 + -1 == 0) goto LAB_00021e64;
      }
      if (*(int *)local_98 == 0) {
LAB_00021e80:
        QArrayData::deallocate(local_98,2,4);
      }
      else if (*(int *)local_98 != -1) {
        do {
          iVar8 = *(int *)local_98;
          bVar1 = (bool)hasExclusiveAccess(local_98);
        } while (!bVar1);
        *(int *)local_98 = iVar8 + -1;
        if (iVar8 + -1 == 0) goto LAB_00021e80;
      }
      uVar6 = LanguageConstants::instance();
      QObject::connect(aCStack_d0,iVar7,
                       "2sgnLanguageChanged(const Internationalization::LanguageDescriptor& )",uVar6
                       ,"1languageChanged(const Internationalization::LanguageDescriptor& )",0);
      QMetaObject::Connection::~Connection(aCStack_d0);
    }
  }
  QList<ImageProviderData>::~QList((QList<ImageProviderData> *)&local_a0);
  if (*(int *)local_d8 == 0) {
LAB_00021ee0:
    QArrayData::deallocate(local_d8,2,4);
  }
  else if (*(int *)local_d8 != -1) {
    do {
      iVar7 = *(int *)local_d8;
      bVar1 = (bool)hasExclusiveAccess(local_d8);
    } while (!bVar1);
    *(int *)local_d8 = iVar7 + -1;
    if (iVar7 + -1 == 0) goto LAB_00021ee0;
  }
  if (*(int *)local_ec != 0) {
    if (*(int *)local_ec == -1) goto LAB_00021f08;
    do {
      iVar7 = *(int *)local_ec;
      bVar1 = (bool)hasExclusiveAccess(local_ec);
    } while (!bVar1);
    *(int *)local_ec = iVar7 + -1;
    if (iVar7 + -1 != 0) goto LAB_00021f08;
  }
  QArrayData::deallocate(local_ec,2,4);
LAB_00021f08:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== playSound @ 000223f4 size=2208

/* PsaProjectConfiguration::playSound(QString const&) */

void __thiscall PsaProjectConfiguration::playSound(PsaProjectConfiguration *this,QString *param_1)

{
  bool bVar1;
  QTextStream *pQVar2;
  QArrayData *pQVar3;
  int iVar4;
  int *piVar5;
  GenericServiceClient *this_00;
  undefined4 *puVar6;
  undefined4 uVar7;
  int iVar8;
  uint uVar9;
  QTextStream *local_60;
  QTextStream *local_5c;
  QArrayData *local_58;
  QArrayData *local_54;
  QArrayData *local_50;
  undefined4 local_4c;
  QArrayData *local_48;
  undefined4 local_44;
  undefined4 local_40;
  int local_3c;
  int local_38;
  int local_34;
  char *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  iVar4 = QMapData<QString,int>::findNode(*(QMapData<QString,int> **)(this + 0x34),param_1);
  if ((iVar4 != 0) && (uVar9 = *(uint *)(iVar4 + 0x10), -1 < (int)uVar9)) {
    if (s_pSoundGenGenericServiceClient == (GenericServiceClient *)0x0) {
      this_00 = operator_new(0xc);
      GenericServiceClient::GenericServiceClient(this_00);
      local_50 = (QArrayData *)GenericServiceClient::sgnInterfaceChanged;
      local_4c = 0;
      local_48 = (QArrayData *)onServiceInterfaceChanged;
      local_44 = 0;
      s_pSoundGenGenericServiceClient = this_00;
      puVar6 = operator_new(0x10);
      *puVar6 = 1;
      puVar6[3] = local_44;
      puVar6[2] = local_48;
      puVar6[1] = QtPrivate::QSlotObject<void(PsaProjectConfiguration::*)(),QtPrivate::List<>,void>
                  ::impl;
      QObject::connectImpl
                ((Connection *)&local_40,this_00,&local_50,this,&local_48,puVar6,0x81,0,
                 &GenericServiceClient::staticMetaObject);
      QMetaObject::Connection::~Connection((Connection *)&local_40);
    }
    if (((*(int *)(this + 8) == 0) || (*(int *)(*(int *)(this + 8) + 4) == 0)) ||
       (piVar5 = *(int **)(this + 0xc), piVar5 == (int *)0x0)) {
      GenericServiceClient::connectToService
                ((QString *)s_pSoundGenGenericServiceClient,(QString *)&DAT_0004ae8c,0x4ae90,1,false
                );
      if (((*(int *)(this + 8) == 0) || (*(int *)(*(int *)(this + 8) + 4) == 0)) ||
         (piVar5 = *(int **)(this + 0xc), piVar5 == (int *)0x0)) {
        local_30 = s_default_0003b624;
        local_40 = 2;
        local_3c = 0;
        local_38 = 0;
        local_34 = 0;
        QMessageLogger::debug();
        pQVar2 = local_60;
        QString::fromUtf8_helper((char *)&local_58,0x3a358);
        QTextStream::operator<<(pQVar2,(QString *)&local_58);
        if (*(int *)local_58 == 0) {
LAB_00022c30:
          QArrayData::deallocate(local_58,2,4);
        }
        else if (*(int *)local_58 != -1) {
          do {
            iVar4 = *(int *)local_58;
            bVar1 = (bool)hasExclusiveAccess(local_58);
          } while (!bVar1);
          *(int *)local_58 = iVar4 + -1;
          if (iVar4 + -1 == 0) goto LAB_00022c30;
        }
        if (local_60[0x14] != (QTextStream)0x0) {
          QTextStream::operator<<(local_60,' ');
        }
        pQVar2 = local_60;
        QString::fromUtf8_helper((char *)&local_54,0x3b8c4);
        QTextStream::operator<<(pQVar2,(QString *)&local_54);
        if (*(int *)local_54 == 0) {
LAB_00022880:
          QArrayData::deallocate(local_54,2,4);
        }
        else if (*(int *)local_54 != -1) {
          do {
            iVar4 = *(int *)local_54;
            bVar1 = (bool)hasExclusiveAccess(local_54);
          } while (!bVar1);
          *(int *)local_54 = iVar4 + -1;
          if (iVar4 + -1 == 0) goto LAB_00022880;
        }
        if (local_60[0x14] != (QTextStream)0x0) {
          QTextStream::operator<<(local_60,' ');
        }
        iVar4 = *(int *)(this + 8);
        *(int *)(local_60 + 0xc) = *(int *)(local_60 + 0xc) + 1;
        uVar7 = 0;
        if ((iVar4 != 0) && (uVar7 = 0, *(int *)(iVar4 + 4) != 0)) {
          uVar7 = *(undefined4 *)(this + 0xc);
        }
        operator<<((QDebug *)&local_5c,(QString *)&local_54,uVar7);
        QDebug::~QDebug((QDebug *)&local_5c);
        QDebug::~QDebug((QDebug *)&local_54);
        QDebug::~QDebug((QDebug *)&local_60);
        goto LAB_00022588;
      }
    }
    iVar4 = (**(code **)(*piVar5 + 0x34))(piVar5,uVar9 & 0xffff);
    if (iVar4 == 0) {
      local_40 = 2;
      local_30 = s_default_0003b624;
      local_3c = iVar4;
      local_38 = iVar4;
      local_34 = iVar4;
      QMessageLogger::debug();
      pQVar2 = local_5c;
      QString::fromUtf8_helper((char *)&local_58,0x3a358);
      QTextStream::operator<<(pQVar2,(QString *)&local_58);
      if (*(int *)local_58 == 0) {
LAB_0002260c:
        QArrayData::deallocate(local_58,2,4);
      }
      else if (*(int *)local_58 != -1) {
        do {
          iVar4 = *(int *)local_58;
          bVar1 = (bool)hasExclusiveAccess(local_58);
        } while (!bVar1);
        *(int *)local_58 = iVar4 + -1;
        if (iVar4 + -1 == 0) goto LAB_0002260c;
      }
      if (local_5c[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_5c,' ');
      }
      pQVar2 = local_5c;
      QString::fromUtf8_helper((char *)&local_54,0x3b8b0);
      QTextStream::operator<<(pQVar2,(QString *)&local_54);
      if (*(int *)local_54 == 0) {
LAB_0002265c:
        QArrayData::deallocate(local_54,2,4);
      }
      else if (*(int *)local_54 != -1) {
        do {
          iVar4 = *(int *)local_54;
          bVar1 = (bool)hasExclusiveAccess(local_54);
        } while (!bVar1);
        *(int *)local_54 = iVar4 + -1;
        if (iVar4 + -1 == 0) goto LAB_0002265c;
      }
      if (local_5c[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_5c,' ');
      }
      QDebug::putString((QChar *)&local_5c,*(int *)param_1 + *(int *)(*(int *)param_1 + 0xc));
      if (local_5c[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_5c,' ');
      }
    }
    else {
      local_40 = 2;
      local_30 = s_default_0003b624;
      local_3c = 0;
      local_38 = 0;
      local_34 = 0;
      QMessageLogger::debug();
      pQVar2 = local_5c;
      QString::fromUtf8_helper((char *)&local_58,0x3a358);
      QTextStream::operator<<(pQVar2,(QString *)&local_58);
      if (*(int *)local_58 == 0) {
LAB_000224fc:
        QArrayData::deallocate(local_58,2,4);
      }
      else if (*(int *)local_58 != -1) {
        do {
          iVar8 = *(int *)local_58;
          bVar1 = (bool)hasExclusiveAccess(local_58);
        } while (!bVar1);
        *(int *)local_58 = iVar8 + -1;
        if (iVar8 + -1 == 0) goto LAB_000224fc;
      }
      if (local_5c[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_5c,' ');
      }
      pQVar2 = local_5c;
      QString::fromUtf8_helper((char *)&local_54,0x3b888);
      QTextStream::operator<<(pQVar2,(QString *)&local_54);
      if (*(int *)local_54 == 0) {
LAB_0002254c:
        QArrayData::deallocate(local_54,2,4);
      }
      else if (*(int *)local_54 != -1) {
        do {
          iVar8 = *(int *)local_54;
          bVar1 = (bool)hasExclusiveAccess(local_54);
        } while (!bVar1);
        *(int *)local_54 = iVar8 + -1;
        if (iVar8 + -1 == 0) goto LAB_0002254c;
      }
      if (local_5c[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_5c,' ');
      }
      QTextStream::operator<<(local_5c,iVar4);
      if (local_5c[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_5c,' ');
      }
    }
    QDebug::~QDebug((QDebug *)&local_5c);
    goto LAB_00022588;
  }
  local_30 = s_default_0003b624;
  local_40 = 2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  pQVar3 = local_58;
  QString::fromUtf8_helper((char *)&local_54,0x3a358);
  QTextStream::operator<<((QTextStream *)pQVar3,(QString *)&local_54);
  if (*(int *)local_54 == 0) {
LAB_000229b0:
    QArrayData::deallocate(local_54,2,4);
  }
  else if (*(int *)local_54 != -1) {
    do {
      iVar4 = *(int *)local_54;
      bVar1 = (bool)hasExclusiveAccess(local_54);
    } while (!bVar1);
    *(int *)local_54 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_000229b0;
  }
  if (*(QTextStream *)(local_58 + 0x14) != (QTextStream)0x0) {
    QTextStream::operator<<((QTextStream *)local_58,' ');
  }
  pQVar3 = local_58;
  QString::fromUtf8_helper((char *)&local_50,0x3b8f8);
  QTextStream::operator<<((QTextStream *)pQVar3,(QString *)&local_50);
  if (*(int *)local_50 == 0) {
LAB_00022a00:
    QArrayData::deallocate(local_50,2,4);
  }
  else if (*(int *)local_50 != -1) {
    do {
      iVar4 = *(int *)local_50;
      bVar1 = (bool)hasExclusiveAccess(local_50);
    } while (!bVar1);
    *(int *)local_50 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_00022a00;
  }
  if (*(QTextStream *)(local_58 + 0x14) != (QTextStream)0x0) {
    QTextStream::operator<<((QTextStream *)local_58,' ');
  }
  QDebug::putString((QChar *)&local_58,*(int *)param_1 + *(int *)(*(int *)param_1 + 0xc));
  if (*(QTextStream *)(local_58 + 0x14) != (QTextStream)0x0) {
    QTextStream::operator<<((QTextStream *)local_58,' ');
  }
  pQVar3 = local_58;
  QString::fromUtf8_helper((char *)&local_48,0x3b904);
  QTextStream::operator<<((QTextStream *)pQVar3,(QString *)&local_48);
  if (*(int *)local_48 == 0) {
LAB_00022a78:
    QArrayData::deallocate(local_48,2,4);
  }
  else if (*(int *)local_48 != -1) {
    do {
      iVar4 = *(int *)local_48;
      bVar1 = (bool)hasExclusiveAccess(local_48);
    } while (!bVar1);
    *(int *)local_48 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_00022a78;
  }
  if (*(QTextStream *)(local_58 + 0x14) != (QTextStream)0x0) {
    QTextStream::operator<<((QTextStream *)local_58,' ');
  }
  QDebug::~QDebug((QDebug *)&local_58);
LAB_00022588:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== loadDefaultImageProviders @ 00022d74 size=6540

/* PsaProjectConfiguration::loadDefaultImageProviders() */

void __thiscall PsaProjectConfiguration::loadDefaultImageProviders(PsaProjectConfiguration *this)

{
  bool bVar1;
  undefined4 uVar2;
  int iVar3;
  undefined4 *local_40;
  QArrayData *local_3c;
  QArrayData *local_38;
  QArrayData *local_34;
  QArrayData *local_30;
  QArrayData *local_2c;
  undefined1 local_28;
  int local_24;
  
  local_24 = __stack_chk_guard;
  local_40 = &QListData::shared_null;
  local_3c = (QArrayData *)&DAT_0003a398;
  local_34 = (QArrayData *)&DAT_0003a398;
  local_38 = (QArrayData *)&DAT_0003a3bc;
  local_30 = (QArrayData *)&DAT_0003a3bc;
  local_2c = (QArrayData *)&DAT_0003a3bc;
  local_28 = 1;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  QString::~QString((QString *)&local_2c);
  QString::~QString((QString *)&local_30);
  QString::~QString((QString *)&local_34);
  if (*(int *)local_38 == 0) {
LAB_00022e10:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022e10;
  }
  if (*(int *)local_3c == 0) {
LAB_00022e2c:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022e2c;
  }
  local_28 = 1;
  local_38 = (QArrayData *)&DAT_0003a460;
  local_3c = (QArrayData *)&DAT_0003a438;
  local_34 = (QArrayData *)&DAT_0003a438;
  local_30 = (QArrayData *)&DAT_0003a460;
  local_2c = (QArrayData *)&DAT_0003a460;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  QString::~QString((QString *)&local_2c);
  QString::~QString((QString *)&local_30);
  QString::~QString((QString *)&local_34);
  if (*(int *)local_38 == 0) {
LAB_00022e98:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022e98;
  }
  if (*(int *)local_3c == 0) {
LAB_00022eb4:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022eb4;
  }
  local_28 = 1;
  local_38 = (QArrayData *)&DAT_0003a520;
  local_3c = (QArrayData *)&DAT_0003a4f4;
  local_34 = (QArrayData *)&DAT_0003a4f4;
  local_30 = (QArrayData *)&DAT_0003a520;
  local_2c = (QArrayData *)&DAT_0003a520;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  QString::~QString((QString *)&local_2c);
  QString::~QString((QString *)&local_30);
  QString::~QString((QString *)&local_34);
  if (*(int *)local_38 == 0) {
LAB_00022f24:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022f24;
  }
  if (*(int *)local_3c == 0) {
LAB_00022f40:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022f40;
  }
  local_28 = 1;
  local_38 = (QArrayData *)&DAT_0003a5dc;
  local_3c = (QArrayData *)&DAT_0003a5b8;
  local_34 = (QArrayData *)&DAT_0003a5b8;
  local_30 = (QArrayData *)&DAT_0003a5dc;
  local_2c = (QArrayData *)&DAT_0003a5dc;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  QString::~QString((QString *)&local_2c);
  QString::~QString((QString *)&local_30);
  QString::~QString((QString *)&local_34);
  if (*(int *)local_38 == 0) {
LAB_00022fb4:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022fb4;
  }
  if (*(int *)local_3c == 0) {
LAB_00022fd0:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00022fd0;
  }
  local_28 = 1;
  local_34 = (QArrayData *)&DAT_0003a670;
  local_3c = (QArrayData *)&DAT_0003a670;
  local_38 = (QArrayData *)&DAT_0003a698;
  local_30 = (QArrayData *)&DAT_0003a698;
  local_2c = (QArrayData *)&DAT_0003a698;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  QString::~QString((QString *)&local_2c);
  QString::~QString((QString *)&local_30);
  QString::~QString((QString *)&local_34);
  if (*(int *)local_38 == 0) {
LAB_0002303c:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0002303c;
  }
  if (*(int *)local_3c == 0) {
LAB_00023058:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023058;
  }
  local_28 = 1;
  local_34 = (QArrayData *)&DAT_0003a730;
  local_3c = (QArrayData *)&DAT_0003a730;
  local_38 = (QArrayData *)&DAT_0003a758;
  local_30 = (QArrayData *)&DAT_0003a758;
  local_2c = (QArrayData *)&DAT_0003a758;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  QString::~QString((QString *)&local_2c);
  QString::~QString((QString *)&local_30);
  QString::~QString((QString *)&local_34);
  if (*(int *)local_38 == 0) {
LAB_000230c4:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000230c4;
  }
  if (*(int *)local_3c == 0) {
LAB_000230e0:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000230e0;
  }
  local_28 = 1;
  local_38 = (QArrayData *)&DAT_0003a810;
  local_3c = (QArrayData *)&DAT_0003a7e8;
  local_34 = (QArrayData *)&DAT_0003a7e8;
  local_30 = (QArrayData *)&DAT_0003a810;
  local_2c = (QArrayData *)&DAT_0003a810;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  QString::~QString((QString *)&local_2c);
  QString::~QString((QString *)&local_30);
  QString::~QString((QString *)&local_34);
  if (*(int *)local_38 == 0) {
LAB_00023150:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023150;
  }
  if (*(int *)local_3c == 0) {
LAB_0002316c:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0002316c;
  }
  local_28 = 1;
  local_38 = (QArrayData *)&DAT_0003a8c4;
  local_3c = (QArrayData *)&DAT_0003a8a4;
  local_34 = (QArrayData *)&DAT_0003a8a4;
  local_30 = (QArrayData *)&DAT_0003a8c4;
  local_2c = (QArrayData *)&DAT_0003a8c4;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  QString::~QString((QString *)&local_2c);
  QString::~QString((QString *)&local_30);
  QString::~QString((QString *)&local_34);
  if (*(int *)local_38 == 0) {
LAB_000231e0:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000231e0;
  }
  if (*(int *)local_3c == 0) {
LAB_000231fc:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000231fc;
  }
  local_28 = 1;
  local_34 = (QArrayData *)&DAT_0003a950;
  local_3c = (QArrayData *)&DAT_0003a950;
  local_38 = (QArrayData *)&DAT_0003a978;
  local_30 = (QArrayData *)&DAT_0003a978;
  local_2c = (QArrayData *)&DAT_0003a978;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  QString::~QString((QString *)&local_2c);
  if (*(int *)local_30 == 0) {
LAB_00023258:
    QArrayData::deallocate(local_30,2,4);
  }
  else if (*(int *)local_30 != -1) {
    do {
      iVar3 = *(int *)local_30;
      bVar1 = (bool)hasExclusiveAccess(local_30);
    } while (!bVar1);
    *(int *)local_30 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023258;
  }
  if (*(int *)local_34 == 0) {
LAB_00023274:
    QArrayData::deallocate(local_34,2,4);
  }
  else if (*(int *)local_34 != -1) {
    do {
      iVar3 = *(int *)local_34;
      bVar1 = (bool)hasExclusiveAccess(local_34);
    } while (!bVar1);
    *(int *)local_34 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023274;
  }
  if (*(int *)local_38 == 0) {
LAB_00023290:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023290;
  }
  if (*(int *)local_3c == 0) {
LAB_000232ac:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000232ac;
  }
  local_28 = 1;
  local_38 = (QArrayData *)&DAT_0003aa30;
  local_3c = (QArrayData *)&DAT_0003aa0c;
  local_34 = (QArrayData *)&DAT_0003aa0c;
  local_30 = (QArrayData *)&DAT_0003aa30;
  local_2c = (QArrayData *)&DAT_0003aa30;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  if (*(int *)local_2c == 0) {
LAB_00023304:
    QArrayData::deallocate(local_2c,2,4);
  }
  else if (*(int *)local_2c != -1) {
    do {
      iVar3 = *(int *)local_2c;
      bVar1 = (bool)hasExclusiveAccess(local_2c);
    } while (!bVar1);
    *(int *)local_2c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023304;
  }
  QString::~QString((QString *)&local_30);
  QString::~QString((QString *)&local_34);
  if (*(int *)local_38 == 0) {
LAB_00023330:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023330;
  }
  if (*(int *)local_3c == 0) {
LAB_0002334c:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0002334c;
  }
  local_28 = 1;
  local_38 = (QArrayData *)&DAT_0003aaec;
  local_3c = (QArrayData *)&DAT_0003aac4;
  local_34 = (QArrayData *)&DAT_0003aac4;
  local_30 = (QArrayData *)&DAT_0003aaec;
  local_2c = (QArrayData *)&DAT_0003aaec;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  QString::~QString((QString *)&local_2c);
  QString::~QString((QString *)&local_30);
  QString::~QString((QString *)&local_34);
  if (*(int *)local_38 == 0) {
LAB_000233c0:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000233c0;
  }
  if (*(int *)local_3c == 0) {
LAB_000233dc:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000233dc;
  }
  local_28 = 0;
  local_34 = (QArrayData *)&DAT_0003ab80;
  local_3c = (QArrayData *)&DAT_0003ab80;
  local_38 = (QArrayData *)&DAT_0003aba8;
  local_30 = (QArrayData *)&DAT_0003aba8;
  local_2c = (QArrayData *)&DAT_0003aba8;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  QString::~QString((QString *)&local_2c);
  QString::~QString((QString *)&local_30);
  QString::~QString((QString *)&local_34);
  if (*(int *)local_38 == 0) {
LAB_00023448:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023448;
  }
  if (*(int *)local_3c == 0) {
LAB_00023464:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023464;
  }
  local_28 = 0;
  local_38 = (QArrayData *)&DAT_0003ac48;
  local_3c = (QArrayData *)&DAT_0003ac24;
  local_34 = (QArrayData *)&DAT_0003ac24;
  local_30 = (QArrayData *)&DAT_0003ac48;
  local_2c = (QArrayData *)&DAT_0003ac48;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  QString::~QString((QString *)&local_2c);
  QString::~QString((QString *)&local_30);
  QString::~QString((QString *)&local_34);
  if (*(int *)local_38 == 0) {
LAB_000234d8:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000234d8;
  }
  if (*(int *)local_3c == 0) {
LAB_000234f4:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000234f4;
  }
  local_28 = 0;
  local_34 = (QArrayData *)&DAT_0003acc0;
  local_3c = (QArrayData *)&DAT_0003acc0;
  local_38 = (QArrayData *)&DAT_0003acec;
  local_30 = (QArrayData *)&DAT_0003acec;
  local_2c = (QArrayData *)&DAT_0003acec;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  if (*(int *)local_2c == 0) {
LAB_00023548:
    QArrayData::deallocate(local_2c,2,4);
  }
  else if (*(int *)local_2c != -1) {
    do {
      iVar3 = *(int *)local_2c;
      bVar1 = (bool)hasExclusiveAccess(local_2c);
    } while (!bVar1);
    *(int *)local_2c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023548;
  }
  QString::~QString((QString *)&local_30);
  QString::~QString((QString *)&local_34);
  if (*(int *)local_38 == 0) {
LAB_00023574:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023574;
  }
  if (*(int *)local_3c == 0) {
LAB_00023590:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023590;
  }
  local_28 = 0;
  local_38 = (QArrayData *)&DAT_0003ad94;
  local_3c = (QArrayData *)&DAT_0003ad6c;
  local_34 = (QArrayData *)&DAT_0003ad6c;
  local_30 = (QArrayData *)&DAT_0003ad94;
  local_2c = (QArrayData *)&DAT_0003ad94;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  QString::~QString((QString *)&local_2c);
  QString::~QString((QString *)&local_30);
  QString::~QString((QString *)&local_34);
  if (*(int *)local_38 == 0) {
LAB_00023604:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023604;
  }
  if (*(int *)local_3c == 0) {
LAB_00023620:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023620;
  }
  local_28 = 0;
  local_38 = (QArrayData *)&DAT_0003ae28;
  local_3c = (QArrayData *)&DAT_0003ae0c;
  local_34 = (QArrayData *)&DAT_0003ae0c;
  local_30 = (QArrayData *)&DAT_0003ae28;
  local_2c = (QArrayData *)&DAT_0003ae28;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  QString::~QString((QString *)&local_2c);
  QString::~QString((QString *)&local_30);
  QString::~QString((QString *)&local_34);
  if (*(int *)local_38 == 0) {
LAB_00023694:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023694;
  }
  if (*(int *)local_3c == 0) {
LAB_000236b0:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000236b0;
  }
  local_28 = 0;
  local_38 = (QArrayData *)&DAT_0003aec0;
  local_3c = (QArrayData *)&DAT_0003ae98;
  local_34 = (QArrayData *)&DAT_0003ae98;
  local_30 = (QArrayData *)&DAT_0003aec0;
  local_2c = (QArrayData *)&DAT_0003aec0;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  if (*(int *)local_2c == 0) {
LAB_00023708:
    QArrayData::deallocate(local_2c,2,4);
  }
  else if (*(int *)local_2c != -1) {
    do {
      iVar3 = *(int *)local_2c;
      bVar1 = (bool)hasExclusiveAccess(local_2c);
    } while (!bVar1);
    *(int *)local_2c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023708;
  }
  if (*(int *)local_30 == 0) {
LAB_00023724:
    QArrayData::deallocate(local_30,2,4);
  }
  else if (*(int *)local_30 != -1) {
    do {
      iVar3 = *(int *)local_30;
      bVar1 = (bool)hasExclusiveAccess(local_30);
    } while (!bVar1);
    *(int *)local_30 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023724;
  }
  if (*(int *)local_34 == 0) {
LAB_00023740:
    QArrayData::deallocate(local_34,2,4);
  }
  else if (*(int *)local_34 != -1) {
    do {
      iVar3 = *(int *)local_34;
      bVar1 = (bool)hasExclusiveAccess(local_34);
    } while (!bVar1);
    *(int *)local_34 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023740;
  }
  if (*(int *)local_38 == 0) {
LAB_0002375c:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0002375c;
  }
  if (*(int *)local_3c == 0) {
LAB_00023778:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023778;
  }
  local_28 = 0;
  local_38 = (QArrayData *)&DAT_0003af60;
  local_3c = (QArrayData *)&DAT_0003af38;
  local_34 = (QArrayData *)&DAT_0003af38;
  local_30 = (QArrayData *)&DAT_0003af60;
  local_2c = (QArrayData *)&DAT_0003af60;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  QString::~QString((QString *)&local_2c);
  if (*(int *)local_30 == 0) {
LAB_000237d8:
    QArrayData::deallocate(local_30,2,4);
  }
  else if (*(int *)local_30 != -1) {
    do {
      iVar3 = *(int *)local_30;
      bVar1 = (bool)hasExclusiveAccess(local_30);
    } while (!bVar1);
    *(int *)local_30 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000237d8;
  }
  QString::~QString((QString *)&local_34);
  if (*(int *)local_38 == 0) {
LAB_000237fc:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000237fc;
  }
  if (*(int *)local_3c == 0) {
LAB_00023818:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023818;
  }
  local_28 = 0;
  local_38 = (QArrayData *)&DAT_0003b004;
  local_3c = (QArrayData *)&DAT_0003afd8;
  local_34 = (QArrayData *)&DAT_0003afd8;
  local_30 = (QArrayData *)&DAT_0003b004;
  local_2c = (QArrayData *)&DAT_0003b004;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  QString::~QString((QString *)&local_2c);
  QString::~QString((QString *)&local_30);
  if (*(int *)local_34 == 0) {
LAB_00023884:
    QArrayData::deallocate(local_34,2,4);
  }
  else if (*(int *)local_34 != -1) {
    do {
      iVar3 = *(int *)local_34;
      bVar1 = (bool)hasExclusiveAccess(local_34);
    } while (!bVar1);
    *(int *)local_34 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023884;
  }
  if (*(int *)local_38 == 0) {
LAB_000238a0:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000238a0;
  }
  if (*(int *)local_3c == 0) {
LAB_000238bc:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000238bc;
  }
  local_28 = 0;
  local_30 = (QArrayData *)&DAT_0003b0a8;
  local_3c = (QArrayData *)&DAT_0003b080;
  local_38 = (QArrayData *)&DAT_0003b0a8;
  local_34 = (QArrayData *)&DAT_0003b080;
  local_2c = (QArrayData *)&DAT_0003b0a8;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  if (*(int *)local_2c == 0) {
LAB_00023910:
    QArrayData::deallocate(local_2c,2,4);
  }
  else if (*(int *)local_2c != -1) {
    do {
      iVar3 = *(int *)local_2c;
      bVar1 = (bool)hasExclusiveAccess(local_2c);
    } while (!bVar1);
    *(int *)local_2c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023910;
  }
  QString::~QString((QString *)&local_30);
  QString::~QString((QString *)&local_34);
  if (*(int *)local_38 == 0) {
LAB_0002393c:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0002393c;
  }
  if (*(int *)local_3c == 0) {
LAB_00023958:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023958;
  }
  local_28 = 0;
  local_38 = (QArrayData *)&DAT_0003b154;
  local_3c = (QArrayData *)&DAT_0003b120;
  local_34 = (QArrayData *)&DAT_0003b120;
  local_30 = (QArrayData *)&DAT_0003b154;
  local_2c = (QArrayData *)&DAT_0003b154;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  QString::~QString((QString *)&local_2c);
  if (*(int *)local_30 == 0) {
LAB_000239bc:
    QArrayData::deallocate(local_30,2,4);
  }
  else if (*(int *)local_30 != -1) {
    do {
      iVar3 = *(int *)local_30;
      bVar1 = (bool)hasExclusiveAccess(local_30);
    } while (!bVar1);
    *(int *)local_30 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000239bc;
  }
  if (*(int *)local_34 == 0) {
LAB_000239d8:
    QArrayData::deallocate(local_34,2,4);
  }
  else if (*(int *)local_34 != -1) {
    do {
      iVar3 = *(int *)local_34;
      bVar1 = (bool)hasExclusiveAccess(local_34);
    } while (!bVar1);
    *(int *)local_34 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000239d8;
  }
  if (*(int *)local_38 == 0) {
LAB_000239f4:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000239f4;
  }
  if (*(int *)local_3c == 0) {
LAB_00023a10:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023a10;
  }
  local_28 = 0;
  local_34 = (QArrayData *)&DAT_0003b1d8;
  local_3c = (QArrayData *)&DAT_0003b1d8;
  local_38 = (QArrayData *)&DAT_0003b200;
  local_30 = (QArrayData *)&DAT_0003b200;
  local_2c = (QArrayData *)&DAT_0003b200;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  if (*(int *)local_2c == 0) {
LAB_00023a64:
    QArrayData::deallocate(local_2c,2,4);
  }
  else if (*(int *)local_2c != -1) {
    do {
      iVar3 = *(int *)local_2c;
      bVar1 = (bool)hasExclusiveAccess(local_2c);
    } while (!bVar1);
    *(int *)local_2c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023a64;
  }
  QString::~QString((QString *)&local_30);
  QString::~QString((QString *)&local_34);
  if (*(int *)local_38 == 0) {
LAB_00023a90:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023a90;
  }
  if (*(int *)local_3c == 0) {
LAB_00023aac:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023aac;
  }
  local_28 = 0;
  local_38 = (QArrayData *)&DAT_0003b294;
  local_3c = (QArrayData *)&DAT_0003b26c;
  local_34 = (QArrayData *)&DAT_0003b26c;
  local_30 = (QArrayData *)&DAT_0003b294;
  local_2c = (QArrayData *)&DAT_0003b294;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  if (*(int *)local_2c == 0) {
LAB_00023b08:
    QArrayData::deallocate(local_2c,2,4);
  }
  else if (*(int *)local_2c != -1) {
    do {
      iVar3 = *(int *)local_2c;
      bVar1 = (bool)hasExclusiveAccess(local_2c);
    } while (!bVar1);
    *(int *)local_2c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023b08;
  }
  QString::~QString((QString *)&local_30);
  QString::~QString((QString *)&local_34);
  if (*(int *)local_38 == 0) {
LAB_00023b34:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023b34;
  }
  if (*(int *)local_3c == 0) {
LAB_00023b50:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023b50;
  }
  local_28 = 1;
  local_38 = (QArrayData *)&DAT_0003b32c;
  local_3c = (QArrayData *)&DAT_0003b30c;
  local_34 = (QArrayData *)&DAT_0003b30c;
  local_30 = (QArrayData *)&DAT_0003b32c;
  local_2c = (QArrayData *)&DAT_0003b32c;
  QList<ImageProviderData>::append
            ((QList<ImageProviderData> *)&local_40,(ImageProviderData *)&local_34);
  QString::~QString((QString *)&local_2c);
  QString::~QString((QString *)&local_30);
  QString::~QString((QString *)&local_34);
  if (*(int *)local_38 == 0) {
LAB_00023bc4:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00023bc4;
  }
  if (*(int *)local_3c != 0) {
    if (*(int *)local_3c == -1) goto LAB_00023bec;
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_00023bec;
  }
  QArrayData::deallocate(local_3c,2,4);
LAB_00023bec:
  local_34 = *(QArrayData **)(this + 0x38);
  *(undefined4 **)(this + 0x38) = &QListData::shared_null;
  QList<ImageProviderData>::~QList((QList<ImageProviderData> *)&local_34);
  if (*(undefined4 **)(this + 0x38) != local_40) {
    QList<ImageProviderData>::QList((QList<ImageProviderData> *)&local_34,(QList *)&local_40);
    uVar2 = *(undefined4 *)(this + 0x38);
    *(QArrayData **)(this + 0x38) = local_34;
    local_34 = (QArrayData *)uVar2;
    QList<ImageProviderData>::~QList((QList<ImageProviderData> *)&local_34);
  }
  QList<ImageProviderData>::~QList((QList<ImageProviderData> *)&local_40);
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== ~PsaProjectConfiguration @ 000247f0 size=740

/* PsaProjectConfiguration::~PsaProjectConfiguration() */

void __thiscall PsaProjectConfiguration::~PsaProjectConfiguration(PsaProjectConfiguration *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int *piVar4;
  QMapNodeBase *pQVar5;
  int iVar6;
  
  iVar2 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_0004a0f8;
  QList<ImageProviderData>::~QList((QList<ImageProviderData> *)(this + 0x38));
  pQVar5 = *(QMapNodeBase **)(this + 0x34);
  if (*(int *)pQVar5 == 0) {
LAB_00024838:
    if (*(QMapNode<QString,int> **)(pQVar5 + 0xc) != (QMapNode<QString,int> *)0x0) {
      QMapNode<QString,int>::destroySubTree(*(QMapNode<QString,int> **)(pQVar5 + 0xc));
      QMapDataBase::freeTree(pQVar5,*(int *)(pQVar5 + 0xc));
    }
    QMapDataBase::freeData((QMapDataBase *)pQVar5);
  }
  else if (*(int *)pQVar5 != -1) {
    do {
      iVar6 = *(int *)pQVar5;
      bVar1 = (bool)hasExclusiveAccess(pQVar5);
    } while (!bVar1);
    *(int *)pQVar5 = iVar6 + -1;
    if (iVar6 + -1 == 0) {
      pQVar5 = *(QMapNodeBase **)(this + 0x34);
      goto LAB_00024838;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x30);
  if (*(int *)pQVar3 == 0) {
LAB_00024870:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar6 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar6 + -1;
    if (iVar6 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x30);
      goto LAB_00024870;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x2c);
  if (*(int *)pQVar3 == 0) {
LAB_0002488c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar6 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar6 + -1;
    if (iVar6 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x2c);
      goto LAB_0002488c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x28);
  if (*(int *)pQVar3 == 0) {
LAB_000248a8:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar6 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar6 + -1;
    if (iVar6 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x28);
      goto LAB_000248a8;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x24);
  if (*(int *)pQVar3 == 0) {
LAB_000248c4:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar6 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar6 + -1;
    if (iVar6 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x24);
      goto LAB_000248c4;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x20);
  if (*(int *)pQVar3 == 0) {
LAB_000248e0:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar6 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar6 + -1;
    if (iVar6 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x20);
      goto LAB_000248e0;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x1c);
  if (*(int *)pQVar3 != 0) {
    if (*(int *)pQVar3 == -1) goto LAB_00024908;
    do {
      iVar6 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar6 + -1;
    if (iVar6 + -1 != 0) goto LAB_00024908;
    pQVar3 = *(QArrayData **)(this + 0x1c);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00024908:
  piVar4 = *(int **)(this + 0x10);
  if (piVar4 != (int *)0x0) {
    do {
      iVar6 = *piVar4;
      bVar1 = (bool)hasExclusiveAccess(piVar4);
    } while (!bVar1);
    *piVar4 = iVar6 + -1;
    if ((iVar6 + -1 == 0) && (*(void **)(this + 0x10) != (void *)0x0)) {
      operator_delete(*(void **)(this + 0x10));
    }
  }
  piVar4 = *(int **)(this + 8);
  if (piVar4 != (int *)0x0) {
    do {
      iVar6 = *piVar4;
      bVar1 = (bool)hasExclusiveAccess(piVar4);
    } while (!bVar1);
    *piVar4 = iVar6 + -1;
    if ((iVar6 + -1 == 0) && (*(void **)(this + 8) != (void *)0x0)) {
      operator_delete(*(void **)(this + 8));
    }
  }
  ProjectConfigurationInterface::~ProjectConfigurationInterface
            ((ProjectConfigurationInterface *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~PsaProjectConfiguration @ 00024ae0 size=80

/* PsaProjectConfiguration::~PsaProjectConfiguration() */

void __thiscall PsaProjectConfiguration::~PsaProjectConfiguration(PsaProjectConfiguration *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  ~PsaProjectConfiguration(this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== registerTypes @ 00024b38 size=4164

/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x00024db0 */
/* WARNING: Restarted to delay deadcode elimination for space: register */
/* PsaProjectConfiguration::registerTypes(char const*) */

void __thiscall PsaProjectConfiguration::registerTypes(PsaProjectConfiguration *this,char *param_1)

{
  QTextStream QVar1;
  bool bVar2;
  QTextStream *pQVar3;
  char *pcVar4;
  size_t sVar5;
  undefined1 *puVar6;
  undefined4 *puVar7;
  int iVar8;
  size_t sVar9;
  QList aQStack_110 [4];
  QArrayData *local_10c;
  QArrayData *local_108;
  QTextStream *local_104;
  QArrayData *local_100;
  QArrayData *local_fc;
  QArrayData *local_f8 [4];
  QArrayData *local_e8;
  char *local_e4;
  undefined4 *local_e0;
  undefined4 *local_dc;
  char *local_d8;
  undefined4 local_d4;
  code *local_d0;
  undefined **local_cc;
  int local_c8;
  undefined4 local_c4;
  size_t local_c0;
  size_t local_bc;
  char *local_b8;
  char acStack_b0 [48];
  size_t local_80;
  size_t local_7c;
  undefined1 *local_78;
  undefined1 auStack_70 [68];
  int local_2c;
  
  local_e8 = (QArrayData *)&DAT_0003b3e0;
  local_2c = __stack_chk_guard;
  qmlRegisterUncreatableType<UiKitSpeechTypes>(param_1,1,0,"UiKitSpeechTypes",(QString *)&local_e8);
  if (*(int *)local_e8 == 0) {
LAB_00024bb8:
    QArrayData::deallocate(local_e8,2,4);
  }
  else if (*(int *)local_e8 != -1) {
    do {
      iVar8 = *(int *)local_e8;
      bVar2 = (bool)hasExclusiveAccess(local_e8);
    } while (!bVar2);
    *(int *)local_e8 = iVar8 + -1;
    if (iVar8 + -1 == 0) goto LAB_00024bb8;
  }
  QMetaObject::normalizedType((char *)&local_e8);
  QMetaType::registerNormalizedType
            ((QString *)&local_e8,
             QtMetaTypePrivate::QMetaTypeFunctionHelper<UiKitSpeechTypes::HMIDomain,true>::Destruct,
             QtMetaTypePrivate::QMetaTypeFunctionHelper<UiKitSpeechTypes::HMIDomain,true>::Construct
             ,4);
  if (*(int *)local_e8 == 0) {
LAB_00024c10:
    QArrayData::deallocate(local_e8,1,4);
  }
  else if (*(int *)local_e8 != -1) {
    do {
      iVar8 = *(int *)local_e8;
      bVar2 = (bool)hasExclusiveAccess(local_e8);
    } while (!bVar2);
    *(int *)local_e8 = iVar8 + -1;
    if (iVar8 + -1 == 0) goto LAB_00024c10;
  }
  QMetaObject::normalizedType((char *)&local_e8);
  QMetaType::registerNormalizedType
            ((QString *)&local_e8,
             QtMetaTypePrivate::QMetaTypeFunctionHelper<UiKitSpeechTypes::ScreenTypes,true>::
             Destruct,QtMetaTypePrivate::QMetaTypeFunctionHelper<UiKitSpeechTypes::ScreenTypes,true>
                      ::Construct,4);
  if (*(int *)local_e8 == 0) {
LAB_00024c68:
    QArrayData::deallocate(local_e8,1,4);
  }
  else if (*(int *)local_e8 != -1) {
    do {
      iVar8 = *(int *)local_e8;
      bVar2 = (bool)hasExclusiveAccess(local_e8);
    } while (!bVar2);
    *(int *)local_e8 = iVar8 + -1;
    if (iVar8 + -1 == 0) goto LAB_00024c68;
  }
  pcVar4 = (char *)QMetaObject::className();
  sVar5 = strlen(pcVar4);
  local_c0 = sVar5 + 2;
  local_bc = local_c0;
  if ((int)local_c0 < 0x31) {
    local_b8 = acStack_b0;
    local_c0 = 0x30;
  }
  else {
    local_b8 = malloc(local_c0);
    if (local_b8 == (char *)0x0) {
      qBadAlloc();
      local_c0 = local_bc;
    }
  }
  memcpy(local_b8,pcVar4,sVar5);
  sVar9 = sVar5 + 0x13;
  local_b8[sVar5] = '*';
  local_b8[sVar5 + 1] = '\0';
  local_7c = sVar9;
  if ((int)sVar9 < 0x41) {
    puVar6 = auStack_70;
    local_80 = 0x40;
    local_78 = puVar6;
  }
  else {
    puVar6 = malloc(sVar9);
    local_78 = puVar6;
    if (puVar6 == (undefined1 *)0x0) {
      qBadAlloc();
    }
    local_80 = sVar9;
  }
  memcpy(puVar6,"QQmlListProperty<",0x11);
  memcpy(local_78 + 0x11,pcVar4,sVar5);
  puVar6 = local_78 + sVar5;
  puVar6[0x11] = 0x3e;
  local_78[sVar5 + 0x12] = 0;
  local_dc = (undefined4 *)0x0;
  local_d4 = 0;
  local_c8 = 0;
  local_c4 = 0;
  local_e0 = (undefined4 *)0x1;
  local_d8 = "DynamicImageSwitcher";
  local_e8 = (QArrayData *)0x2;
  local_d0 = DynamicImageSwitcher::dynamicimageswitcher_singletontype_provider;
  local_e4 = param_1;
  local_cc = &DynamicImageSwitcher::staticMetaObject;
  QByteArray::QByteArray((QByteArray *)local_f8,local_b8,-1);
  local_c8 = qRegisterNormalizedMetaType<DynamicImageSwitcher*>(puVar6,0,1);
  if (*(int *)local_f8[0] == 0) {
LAB_00024dc8:
    QArrayData::deallocate(local_f8[0],1,4);
  }
  else if (*(int *)local_f8[0] != -1) {
    do {
      iVar8 = *(int *)local_f8[0];
      bVar2 = (bool)hasExclusiveAccess(local_f8[0]);
    } while (!bVar2);
    *(int *)local_f8[0] = iVar8 + -1;
    if (iVar8 + -1 == 0) goto LAB_00024dc8;
  }
  QQmlPrivate::qmlregister(3,(QString *)&local_e8);
  if (local_78 != auStack_70) {
    free(local_78);
  }
  if (local_b8 != acStack_b0) {
    free(local_b8);
  }
  pcVar4 = (char *)QMetaObject::className();
  sVar9 = strlen(pcVar4);
  sVar5 = sVar9 + 2;
  local_bc = sVar5;
  if ((int)sVar5 < 0x31) {
    local_c0 = 0x30;
    local_b8 = acStack_b0;
  }
  else {
    local_b8 = malloc(sVar5);
    if (local_b8 == (char *)0x0) {
      qBadAlloc();
      sVar5 = local_bc;
    }
    local_c0 = sVar5;
  }
  memcpy(local_b8,pcVar4,sVar9);
  sVar5 = sVar9 + 0x13;
  local_b8[sVar9] = '*';
  local_b8[sVar9 + 1] = '\0';
  local_7c = sVar5;
  if ((int)sVar5 < 0x41) {
    puVar6 = auStack_70;
    local_80 = 0x40;
    local_78 = auStack_70;
  }
  else {
    puVar6 = malloc(sVar5);
    local_78 = puVar6;
    if (puVar6 == (undefined1 *)0x0) {
      qBadAlloc();
    }
    local_80 = sVar5;
  }
  memcpy(puVar6,"QQmlListProperty<",0x11);
  puVar6 = local_78 + 0x11;
  memcpy(puVar6,pcVar4,sVar9);
  local_78[sVar9 + 0x11] = 0x3e;
  local_78[sVar9 + 0x12] = 0;
  local_dc = (undefined4 *)0x0;
  local_d4 = 0;
  local_c8 = 0;
  local_c4 = 0;
  local_d8 = "SystemInfo";
  local_e8 = (QArrayData *)0x2;
  local_e0 = (undefined4 *)0x1;
  local_d0 = SystemInfo::systemInfo_singletontype_provider;
  local_e4 = param_1;
  local_cc = &SystemInfo::staticMetaObject;
  QByteArray::QByteArray((QByteArray *)local_f8,local_b8,-1);
  local_c8 = qRegisterNormalizedMetaType<SystemInfo*>(puVar6,0,1);
  if (*(int *)local_f8[0] == 0) {
LAB_00024f54:
    QArrayData::deallocate(local_f8[0],1,4);
  }
  else if (*(int *)local_f8[0] != -1) {
    do {
      iVar8 = *(int *)local_f8[0];
      bVar2 = (bool)hasExclusiveAccess(local_f8[0]);
    } while (!bVar2);
    *(int *)local_f8[0] = iVar8 + -1;
    if (iVar8 + -1 == 0) goto LAB_00024f54;
  }
  QQmlPrivate::qmlregister(3,(QString *)&local_e8);
  if (local_78 != auStack_70) {
    free(local_78);
  }
  if (local_b8 != acStack_b0) {
    free(local_b8);
  }
  pcVar4 = (char *)QMetaObject::className();
  sVar9 = strlen(pcVar4);
  sVar5 = sVar9 + 2;
  local_bc = sVar5;
  if ((int)sVar5 < 0x31) {
    local_c0 = 0x30;
    local_b8 = acStack_b0;
  }
  else {
    local_b8 = malloc(sVar5);
    if (local_b8 == (char *)0x0) {
      qBadAlloc();
      sVar5 = local_bc;
    }
    local_c0 = sVar5;
  }
  memcpy(local_b8,pcVar4,sVar9);
  sVar5 = sVar9 + 0x13;
  local_b8[sVar9] = '*';
  local_b8[sVar9 + 1] = '\0';
  local_7c = sVar5;
  if ((int)sVar5 < 0x41) {
    puVar6 = auStack_70;
    local_80 = 0x40;
    local_78 = auStack_70;
  }
  else {
    puVar6 = malloc(sVar5);
    local_78 = puVar6;
    if (puVar6 == (undefined1 *)0x0) {
      qBadAlloc();
    }
    local_80 = sVar5;
  }
  memcpy(puVar6,"QQmlListProperty<",0x11);
  puVar6 = local_78 + 0x11;
  memcpy(puVar6,pcVar4,sVar9);
  local_78[sVar9 + 0x11] = 0x3e;
  local_78[sVar9 + 0x12] = 0;
  local_dc = (undefined4 *)0x0;
  local_d4 = 0;
  local_c8 = 0;
  local_c4 = 0;
  local_e0 = (undefined4 *)0x1;
  local_d8 = "VirtualKeyboardAdapter";
  local_e8 = (QArrayData *)0x2;
  local_d0 = VirtualKeyboardAdapter::instance;
  local_e4 = param_1;
  local_cc = &VirtualKeyboardAdapter::staticMetaObject;
  QByteArray::QByteArray((QByteArray *)local_f8,local_b8,-1);
  local_c8 = qRegisterNormalizedMetaType<VirtualKeyboardAdapter*>(puVar6,0,1);
  if (*(int *)local_f8[0] == 0) {
LAB_000250e0:
    QArrayData::deallocate(local_f8[0],1,4);
  }
  else if (*(int *)local_f8[0] != -1) {
    do {
      iVar8 = *(int *)local_f8[0];
      bVar2 = (bool)hasExclusiveAccess(local_f8[0]);
    } while (!bVar2);
    *(int *)local_f8[0] = iVar8 + -1;
    if (iVar8 + -1 == 0) goto LAB_000250e0;
  }
  QQmlPrivate::qmlregister(3,(QString *)&local_e8);
  if (local_78 != auStack_70) {
    free(local_78);
  }
  if (local_b8 != acStack_b0) {
    free(local_b8);
  }
  pcVar4 = (char *)QMetaObject::className();
  sVar9 = strlen(pcVar4);
  sVar5 = sVar9 + 2;
  local_bc = sVar5;
  if ((int)sVar5 < 0x31) {
    local_c0 = 0x30;
    local_b8 = acStack_b0;
  }
  else {
    local_b8 = malloc(sVar5);
    if (local_b8 == (char *)0x0) {
      qBadAlloc();
      sVar5 = local_bc;
    }
    local_c0 = sVar5;
  }
  memcpy(local_b8,pcVar4,sVar9);
  sVar5 = sVar9 + 0x13;
  local_b8[sVar9] = '*';
  local_b8[sVar9 + 1] = '\0';
  local_7c = sVar5;
  if ((int)sVar5 < 0x41) {
    puVar6 = auStack_70;
    local_80 = 0x40;
    local_78 = auStack_70;
  }
  else {
    puVar6 = malloc(sVar5);
    local_78 = puVar6;
    if (puVar6 == (undefined1 *)0x0) {
      qBadAlloc();
    }
    local_80 = sVar5;
  }
  memcpy(puVar6,"QQmlListProperty<",0x11);
  puVar6 = local_78 + 0x11;
  memcpy(puVar6,pcVar4,sVar9);
  local_78[sVar9 + 0x11] = 0x3e;
  local_78[sVar9 + 0x12] = 0;
  local_dc = (undefined4 *)0x0;
  local_d4 = 0;
  local_c8 = 0;
  local_c4 = 0;
  local_e0 = (undefined4 *)0x1;
  local_d8 = "SpeechHapticInteraction";
  local_e8 = (QArrayData *)0x2;
  local_d0 = SpeechHapticInteraction::instance;
  local_e4 = param_1;
  local_cc = &SpeechHapticInteraction::staticMetaObject;
  QByteArray::QByteArray((QByteArray *)local_f8,local_b8,-1);
  local_c8 = qRegisterNormalizedMetaType<SpeechHapticInteraction*>(puVar6,0,1);
  if (*(int *)local_f8[0] == 0) {
LAB_0002526c:
    QArrayData::deallocate(local_f8[0],1,4);
  }
  else if (*(int *)local_f8[0] != -1) {
    do {
      iVar8 = *(int *)local_f8[0];
      bVar2 = (bool)hasExclusiveAccess(local_f8[0]);
    } while (!bVar2);
    *(int *)local_f8[0] = iVar8 + -1;
    if (iVar8 + -1 == 0) goto LAB_0002526c;
  }
  QQmlPrivate::qmlregister(3,(QString *)&local_e8);
  if (local_78 != auStack_70) {
    free(local_78);
  }
  if (local_b8 != acStack_b0) {
    free(local_b8);
  }
  pcVar4 = (char *)QMetaObject::className();
  sVar9 = strlen(pcVar4);
  sVar5 = sVar9 + 2;
  local_bc = sVar5;
  if ((int)sVar5 < 0x31) {
    local_c0 = 0x30;
    local_b8 = acStack_b0;
  }
  else {
    local_b8 = malloc(sVar5);
    if (local_b8 == (char *)0x0) {
      qBadAlloc();
      sVar5 = local_bc;
    }
    local_c0 = sVar5;
  }
  memcpy(local_b8,pcVar4,sVar9);
  sVar5 = sVar9 + 0x13;
  local_b8[sVar9] = '*';
  local_b8[sVar9 + 1] = '\0';
  local_7c = sVar5;
  if ((int)sVar5 < 0x41) {
    puVar6 = auStack_70;
    local_80 = 0x40;
    local_78 = auStack_70;
  }
  else {
    puVar6 = malloc(sVar5);
    local_78 = puVar6;
    if (puVar6 == (undefined1 *)0x0) {
      qBadAlloc();
    }
    local_80 = sVar5;
  }
  memcpy(puVar6,"QQmlListProperty<",0x11);
  puVar6 = local_78 + 0x11;
  memcpy(puVar6,pcVar4,sVar9);
  local_78[sVar9 + 0x11] = 0x3e;
  local_78[sVar9 + 0x12] = 0;
  local_dc = (undefined4 *)0x0;
  local_d4 = 0;
  local_c8 = 0;
  local_c4 = 0;
  local_d8 = "LanguageConstants";
  local_e8 = (QArrayData *)0x2;
  local_e0 = (undefined4 *)0x1;
  local_d0 = LanguageConstants::instance;
  local_e4 = param_1;
  local_cc = &LanguageConstants::staticMetaObject;
  QByteArray::QByteArray((QByteArray *)local_f8,local_b8,-1);
  local_c8 = qRegisterNormalizedMetaType<LanguageConstants*>(puVar6,0,1);
  if (*(int *)local_f8[0] == 0) {
LAB_000253f8:
    QArrayData::deallocate(local_f8[0],1,4);
  }
  else if (*(int *)local_f8[0] != -1) {
    do {
      iVar8 = *(int *)local_f8[0];
      bVar2 = (bool)hasExclusiveAccess(local_f8[0]);
    } while (!bVar2);
    *(int *)local_f8[0] = iVar8 + -1;
    if (iVar8 + -1 == 0) goto LAB_000253f8;
  }
  QQmlPrivate::qmlregister(3,(QString *)&local_e8);
  if (local_78 != auStack_70) {
    free(local_78);
  }
  if (local_b8 != acStack_b0) {
    free(local_b8);
  }
  QLibrary::QLibrary((QLibrary *)local_f8,(QObject *)0x0);
  QCoreApplication::libraryPaths();
  QList<QString>::QList((QList<QString> *)&local_e8,aQStack_110);
  local_dc = (undefined4 *)&DAT_00000001;
  local_e4 = (char *)((int)local_e8 + (*(int *)((int)local_e8 + 8) + 4) * 4);
  local_e0 = (undefined4 *)((int)local_e8 + (*(int *)((int)local_e8 + 0xc) + 4) * 4);
  QList<QString>::~QList((QList<QString> *)aQStack_110);
  if ((local_dc != (undefined4 *)0x0) && (local_e4 != (char *)local_e0)) {
    do {
      local_100 = *(QArrayData **)local_e4;
      if (1 < *(int *)local_100 + 1U) {
        do {
          bVar2 = (bool)hasExclusiveAccess(local_100);
        } while (!bVar2);
        *(int *)local_100 = *(int *)local_100 + 1;
      }
      if (local_dc != (undefined4 *)0x0) {
        local_fc = (QArrayData *)&DAT_0003b438;
        QString::arg(&local_10c,&local_fc,&local_100,0);
        QString::arg(&local_108,&local_10c,this + 0x1c,0);
        QLibrary::setFileName((QString *)local_f8);
        if (*(int *)local_108 == 0) {
LAB_000254c8:
          QArrayData::deallocate(local_108,2,4);
        }
        else if (*(int *)local_108 != -1) {
          do {
            iVar8 = *(int *)local_108;
            bVar2 = (bool)hasExclusiveAccess(local_108);
          } while (!bVar2);
          *(int *)local_108 = iVar8 + -1;
          if (iVar8 + -1 == 0) goto LAB_000254c8;
        }
        if (*(int *)local_10c == 0) {
LAB_000254e4:
          QArrayData::deallocate(local_10c,2,4);
        }
        else if (*(int *)local_10c != -1) {
          do {
            iVar8 = *(int *)local_10c;
            bVar2 = (bool)hasExclusiveAccess(local_10c);
          } while (!bVar2);
          *(int *)local_10c = iVar8 + -1;
          if (iVar8 + -1 == 0) goto LAB_000254e4;
        }
        if (*(int *)local_fc == 0) {
LAB_00025500:
          QArrayData::deallocate(local_fc,2,4);
        }
        else if (*(int *)local_fc != -1) {
          do {
            iVar8 = *(int *)local_fc;
            bVar2 = (bool)hasExclusiveAccess(local_fc);
          } while (!bVar2);
          *(int *)local_fc = iVar8 + -1;
          if (iVar8 + -1 == 0) goto LAB_00025500;
        }
        QLibrary::load();
        iVar8 = QLibrary::isLoaded();
        if (iVar8 == 0) {
          local_dc = (undefined4 *)0x0;
        }
      }
      if (*(int *)local_100 == 0) {
LAB_00025534:
        QArrayData::deallocate(local_100,2,4);
      }
      else if (*(int *)local_100 != -1) {
        do {
          iVar8 = *(int *)local_100;
          bVar2 = (bool)hasExclusiveAccess(local_100);
        } while (!bVar2);
        *(int *)local_100 = iVar8 + -1;
        if (iVar8 + -1 == 0) goto LAB_00025534;
      }
      local_dc = (undefined4 *)((uint)local_dc ^ 1);
      local_e4 = (char *)((int)local_e4 + 4);
    } while ((local_dc != (undefined4 *)0x0) && (local_e4 != (char *)local_e0));
  }
  QList<QString>::~QList((QList<QString> *)&local_e8);
  puVar7 = (undefined4 *)QLibrary::isLoaded();
  if (puVar7 != (undefined4 *)0x0) goto LAB_00025750;
  local_d8 = s_default_0003b624;
  local_e8 = (QArrayData *)0x2;
  local_e4 = (char *)puVar7;
  local_e0 = puVar7;
  local_dc = puVar7;
  QMessageLogger::critical();
  pQVar3 = local_104;
  QString::fromUtf8_helper((char *)&local_100,0x3b474);
  QTextStream::operator<<(pQVar3,(QString *)&local_100);
  if (*(int *)local_100 == 0) {
LAB_000258d8:
    QArrayData::deallocate(local_100,2,4);
    QVar1 = local_104[0x14];
  }
  else {
    if (*(int *)local_100 != -1) {
      do {
        iVar8 = *(int *)local_100;
        bVar2 = (bool)hasExclusiveAccess(local_100);
      } while (!bVar2);
      *(int *)local_100 = iVar8 + -1;
      if (iVar8 + -1 == 0) goto LAB_000258d8;
    }
    QVar1 = local_104[0x14];
  }
  if (QVar1 != (QTextStream)0x0) {
    QTextStream::operator<<(local_104,' ');
  }
  pQVar3 = local_104;
  QString::fromUtf8_helper((char *)&local_fc,0x3ba54);
  QTextStream::operator<<(pQVar3,(QString *)&local_fc);
  if (*(int *)local_fc == 0) {
LAB_00025990:
    QArrayData::deallocate(local_fc,2,4);
    QVar1 = local_104[0x14];
  }
  else {
    if (*(int *)local_fc != -1) {
      do {
        iVar8 = *(int *)local_fc;
        bVar2 = (bool)hasExclusiveAccess(local_fc);
      } while (!bVar2);
      *(int *)local_fc = iVar8 + -1;
      if (iVar8 + -1 == 0) goto LAB_00025990;
    }
    QVar1 = local_104[0x14];
  }
  if (QVar1 != (QTextStream)0x0) {
    QTextStream::operator<<(local_104,' ');
  }
  QDebug::~QDebug((QDebug *)&local_104);
LAB_00025750:
  QLibrary::~QLibrary((QLibrary *)local_f8);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== loadImageProvidersFromIniFile @ 00025cf8 size=1540

/* PsaProjectConfiguration::loadImageProvidersFromIniFile() */

void __thiscall
PsaProjectConfiguration::loadImageProvidersFromIniFile(PsaProjectConfiguration *this)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  int iVar4;
  QArrayData *local_c0;
  QArrayData *local_bc;
  QArrayData *local_b8;
  QArrayData *local_b4;
  QArrayData *local_b0;
  QArrayData *local_ac;
  QString aQStack_a8 [8];
  undefined4 local_a0 [2];
  undefined4 local_98;
  QVariant aQStack_90 [16];
  undefined4 local_80 [2];
  undefined4 local_78;
  QVariant aQStack_70 [16];
  undefined4 local_60 [2];
  undefined4 local_58;
  QVariant aQStack_50 [20];
  QArrayData *local_3c;
  QArrayData *local_38;
  QArrayData *local_34;
  undefined1 local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  (**(code **)(*(int *)this + 0x30))(&local_c0,this);
  iVar2 = QFileInfo::exists((QString *)&local_c0);
  if (iVar2 == 0) {
    loadDefaultImageProviders(this);
  }
  else {
    QSettings::QSettings((QSettings *)aQStack_a8,&local_c0,1,0);
    *(undefined4 **)(this + 0x38) = &QListData::shared_null;
    QList<ImageProviderData>::~QList((QList<ImageProviderData> *)&local_3c);
    local_3c = (QArrayData *)&DAT_0003b4b8;
    iVar2 = QSettings::beginReadArray(aQStack_a8);
    if (*(int *)local_3c == 0) {
LAB_00025dc4:
      QArrayData::deallocate(local_3c,2,4);
    }
    else if (*(int *)local_3c != -1) {
      do {
        iVar3 = *(int *)local_3c;
        bVar1 = (bool)hasExclusiveAccess(local_3c);
      } while (!bVar1);
      *(int *)local_3c = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_00025dc4;
    }
    if (0 < iVar2) {
      iVar3 = 0;
      do {
        QSettings::setArrayIndex((int)aQStack_a8);
        local_98 = 0x80000000;
        local_bc = (QArrayData *)&DAT_0003b4e8;
        local_a0[0] = 0;
        QSettings::value((QString *)aQStack_90,(QVariant *)aQStack_a8);
        QVariant::toString();
        local_b4 = (QArrayData *)&DAT_0003b504;
        local_78 = 0x80000000;
        local_80[0] = 0;
        QSettings::value((QString *)aQStack_70,(QVariant *)aQStack_a8);
        QVariant::toString();
        local_ac = (QArrayData *)&DAT_0003b520;
        local_58 = 0x80000000;
        local_60[0] = 0;
        QSettings::value((QString *)aQStack_50,(QVariant *)aQStack_a8);
        local_30 = QVariant::toBool();
        local_3c = local_b8;
        if (1 < *(int *)local_b8 + 1U) {
          do {
            bVar1 = (bool)hasExclusiveAccess(local_b8);
          } while (!bVar1);
          *(int *)local_b8 = *(int *)local_b8 + 1;
        }
        local_38 = local_b0;
        if (1 < *(int *)local_b0 + 1U) {
          do {
            bVar1 = (bool)hasExclusiveAccess(local_b0);
          } while (!bVar1);
          *(int *)local_b0 = *(int *)local_b0 + 1;
          if (1 < *(int *)local_b0 + 1U) {
            do {
              bVar1 = (bool)hasExclusiveAccess(local_b0);
            } while (!bVar1);
            *(int *)local_b0 = *(int *)local_b0 + 1;
          }
        }
        local_34 = local_b0;
        QList<ImageProviderData>::append
                  ((QList<ImageProviderData> *)(this + 0x38),(ImageProviderData *)&local_3c);
        if (*(int *)local_34 == 0) {
LAB_00025e0c:
          QArrayData::deallocate(local_34,2,4);
        }
        else if (*(int *)local_34 != -1) {
          do {
            iVar4 = *(int *)local_34;
            bVar1 = (bool)hasExclusiveAccess(local_34);
          } while (!bVar1);
          *(int *)local_34 = iVar4 + -1;
          if (iVar4 + -1 == 0) goto LAB_00025e0c;
        }
        if (*(int *)local_38 == 0) {
LAB_00025e28:
          QArrayData::deallocate(local_38,2,4);
        }
        else if (*(int *)local_38 != -1) {
          do {
            iVar4 = *(int *)local_38;
            bVar1 = (bool)hasExclusiveAccess(local_38);
          } while (!bVar1);
          *(int *)local_38 = iVar4 + -1;
          if (iVar4 + -1 == 0) goto LAB_00025e28;
        }
        if (*(int *)local_3c == 0) {
LAB_00025e44:
          QArrayData::deallocate(local_3c,2,4);
        }
        else if (*(int *)local_3c != -1) {
          do {
            iVar4 = *(int *)local_3c;
            bVar1 = (bool)hasExclusiveAccess(local_3c);
          } while (!bVar1);
          *(int *)local_3c = iVar4 + -1;
          if (iVar4 + -1 == 0) goto LAB_00025e44;
        }
        QVariant::~QVariant(aQStack_50);
        QVariant::~QVariant((QVariant *)local_60);
        if (*(int *)local_ac == 0) {
LAB_00025e70:
          QArrayData::deallocate(local_ac,2,4);
        }
        else if (*(int *)local_ac != -1) {
          do {
            iVar4 = *(int *)local_ac;
            bVar1 = (bool)hasExclusiveAccess(local_ac);
          } while (!bVar1);
          *(int *)local_ac = iVar4 + -1;
          if (iVar4 + -1 == 0) goto LAB_00025e70;
        }
        if (*(int *)local_b0 == 0) {
LAB_00025e8c:
          QArrayData::deallocate(local_b0,2,4);
        }
        else if (*(int *)local_b0 != -1) {
          do {
            iVar4 = *(int *)local_b0;
            bVar1 = (bool)hasExclusiveAccess(local_b0);
          } while (!bVar1);
          *(int *)local_b0 = iVar4 + -1;
          if (iVar4 + -1 == 0) goto LAB_00025e8c;
        }
        QVariant::~QVariant(aQStack_70);
        QVariant::~QVariant((QVariant *)local_80);
        if (*(int *)local_b4 == 0) {
LAB_00025eb8:
          QArrayData::deallocate(local_b4,2,4);
        }
        else if (*(int *)local_b4 != -1) {
          do {
            iVar4 = *(int *)local_b4;
            bVar1 = (bool)hasExclusiveAccess(local_b4);
          } while (!bVar1);
          *(int *)local_b4 = iVar4 + -1;
          if (iVar4 + -1 == 0) goto LAB_00025eb8;
        }
        if (*(int *)local_b8 == 0) {
LAB_00025ed4:
          QArrayData::deallocate(local_b8,2,4);
        }
        else if (*(int *)local_b8 != -1) {
          do {
            iVar4 = *(int *)local_b8;
            bVar1 = (bool)hasExclusiveAccess(local_b8);
          } while (!bVar1);
          *(int *)local_b8 = iVar4 + -1;
          if (iVar4 + -1 == 0) goto LAB_00025ed4;
        }
        QVariant::~QVariant(aQStack_90);
        QVariant::~QVariant((QVariant *)local_a0);
        if (*(int *)local_bc == 0) {
LAB_00025f00:
          QArrayData::deallocate(local_bc,2,4);
        }
        else if (*(int *)local_bc != -1) {
          do {
            iVar4 = *(int *)local_bc;
            bVar1 = (bool)hasExclusiveAccess(local_bc);
          } while (!bVar1);
          *(int *)local_bc = iVar4 + -1;
          if (iVar4 + -1 == 0) goto LAB_00025f00;
        }
        iVar3 = iVar3 + 1;
      } while (iVar3 != iVar2);
    }
    QSettings::endArray();
    QSettings::~QSettings((QSettings *)aQStack_a8);
  }
  if (*(int *)local_c0 != 0) {
    if (*(int *)local_c0 == -1) goto LAB_0002613c;
    do {
      iVar2 = *(int *)local_c0;
      bVar1 = (bool)hasExclusiveAccess(local_c0);
    } while (!bVar1);
    *(int *)local_c0 = iVar2 + -1;
    if (iVar2 + -1 != 0) goto LAB_0002613c;
  }
  QArrayData::deallocate(local_c0,2,4);
LAB_0002613c:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== PsaProjectConfiguration @ 000263b8 size=6888

/* PsaProjectConfiguration::PsaProjectConfiguration() */

void __thiscall PsaProjectConfiguration::PsaProjectConfiguration(PsaProjectConfiguration *this)

{
  bool bVar1;
  QTextStream *this_00;
  QArrayData *pQVar2;
  int *piVar3;
  uint *puVar4;
  QMapData<QString,int> *pQVar5;
  int iVar6;
  uint *puVar7;
  uint uVar8;
  QMap<QString,int> *this_01;
  uint *puVar9;
  int iVar10;
  QArrayData *local_60;
  QArrayData *local_5c;
  QArrayData *local_58;
  QArrayData *local_54;
  QTextStream *local_50;
  uint *local_4c;
  uint *local_48;
  QArrayData *local_44;
  QArrayData *local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  ProjectConfigurationInterface::ProjectConfigurationInterface
            ((ProjectConfigurationInterface *)this);
  *(undefined4 *)(this + 8) = 0;
  *(undefined4 *)(this + 0xc) = 0;
  *(undefined4 *)(this + 0x10) = 0;
  *(undefined ***)this = &PTR_metaObject_0004a0f8;
  *(undefined4 *)(this + 0x14) = 0;
  *(undefined4 *)(this + 0x18) = 0;
  local_60 = (QArrayData *)&QArrayData::shared_null;
  *(int **)(this + 0x1c) = &QArrayData::shared_null;
  *(int **)(this + 0x20) = &QArrayData::shared_null;
  *(int **)(this + 0x24) = &QArrayData::shared_null;
  *(int **)(this + 0x28) = &QArrayData::shared_null;
  *(int **)(this + 0x2c) = &QArrayData::shared_null;
  iVar6 = QArrayData::shared_null;
  *(undefined4 **)(this + 0x34) = &QMapDataBase::shared_null;
  *(undefined4 **)(this + 0x38) = &QListData::shared_null;
  *(undefined **)(this + 0x30) = &DAT_0003b558;
  m_instance = this;
  if (iVar6 == 0) {
LAB_00026468:
    QArrayData::deallocate((QArrayData *)&QArrayData::shared_null,2,4);
  }
  else if (iVar6 != -1) {
    do {
      iVar6 = QArrayData::shared_null + -1;
      bVar1 = (bool)hasExclusiveAccess(&QArrayData::shared_null);
    } while (!bVar1);
    QArrayData::shared_null = iVar6;
    if (iVar6 == 0) goto LAB_00026468;
  }
  getCodedUniverse();
  QString::fromUtf8_helper((char *)&local_58,0x3ba7c);
  QString::append((QString *)&local_58);
  local_5c = local_58;
  if (1 < *(int *)local_58 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(local_58);
    } while (!bVar1);
    *(int *)local_58 = *(int *)local_58 + 1;
  }
  QString::fromUtf8_helper((char *)&local_40,0x3baa8);
  QString::append((QString *)&local_5c);
  if (*(int *)local_40 == 0) {
LAB_00026518:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar6 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_00026518;
  }
  QString::operator=((QString *)&local_60,(QString *)&local_5c);
  if (*(int *)local_5c == 0) {
LAB_00026544:
    QArrayData::deallocate(local_5c,2,4);
  }
  else if (*(int *)local_5c != -1) {
    do {
      iVar6 = *(int *)local_5c;
      bVar1 = (bool)hasExclusiveAccess(local_5c);
    } while (!bVar1);
    *(int *)local_5c = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_00026544;
  }
  if (*(int *)local_58 == 0) {
LAB_00026560:
    QArrayData::deallocate(local_58,2,4);
  }
  else if (*(int *)local_58 != -1) {
    do {
      iVar6 = *(int *)local_58;
      bVar1 = (bool)hasExclusiveAccess(local_58);
    } while (!bVar1);
    *(int *)local_58 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_00026560;
  }
  if (*(int *)local_54 == 0) {
LAB_0002657c:
    QArrayData::deallocate(local_54,2,4);
  }
  else if (*(int *)local_54 != -1) {
    do {
      iVar6 = *(int *)local_54;
      bVar1 = (bool)hasExclusiveAccess(local_54);
    } while (!bVar1);
    *(int *)local_54 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_0002657c;
  }
  local_30 = s_default_0003b624;
  local_40 = (QArrayData *)&DAT_00000002;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  this_00 = local_50;
  QString::fromUtf8_helper((char *)&local_44,0x3baac);
  QTextStream::operator<<(this_00,(QString *)&local_44);
  if (*(int *)local_44 == 0) {
LAB_000265f4:
    QArrayData::deallocate(local_44,2,4);
  }
  else if (*(int *)local_44 != -1) {
    do {
      iVar6 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_000265f4;
  }
  if (local_50[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_50,' ');
  }
  QDebug::putString((QChar *)&local_50,(uint)(local_60 + *(int *)(local_60 + 0xc)));
  if (local_50[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_50,' ');
  }
  QDebug::~QDebug((QDebug *)&local_50);
  if (*(int *)(local_60 + 4) != 0) {
    local_44 = (QArrayData *)QString::fromAscii_helper("_",1);
    QString::split((QList<QString> *)&local_48,(QString *)&local_60,(QString *)&local_44,0,1);
    if (1 < *local_48) {
      QList<QString>::detach_helper((int)&local_48);
    }
    uVar8 = local_48[3];
    local_40 = (QArrayData *)QString::fromAscii_helper(".",1);
    QString::split((QList<QString> *)&local_4c,local_48 + uVar8 + 3,(QString *)&local_40,0,1);
    if (1 < *local_4c) {
      QList<QString>::detach_helper((int)&local_4c);
    }
    QString::operator=((QString *)(this + 0x1c),(QString *)(local_4c + local_4c[2] + 4));
    QList<QString>::~QList((QList<QString> *)&local_4c);
    if (*(int *)local_40 == 0) {
LAB_00026734:
      QArrayData::deallocate(local_40,2,4);
    }
    else if (*(int *)local_40 != -1) {
      do {
        iVar6 = *(int *)local_40;
        bVar1 = (bool)hasExclusiveAccess(local_40);
      } while (!bVar1);
      *(int *)local_40 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_00026734;
    }
    QList<QString>::~QList((QList<QString> *)&local_48);
    if (*(int *)local_44 == 0) {
LAB_00026758:
      QArrayData::deallocate(local_44,2,4);
    }
    else if (*(int *)local_44 != -1) {
      do {
        iVar6 = *(int *)local_44;
        bVar1 = (bool)hasExclusiveAccess(local_44);
      } while (!bVar1);
      *(int *)local_44 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_00026758;
    }
  }
  pQVar2 = *(QArrayData **)(this + 0x28);
  iVar6 = *(int *)pQVar2;
  *(undefined **)(this + 0x28) = &DAT_0003b580;
  if (iVar6 == 0) {
LAB_00026788:
    QArrayData::deallocate(pQVar2,2,4);
  }
  else if (iVar6 != -1) {
    do {
      iVar6 = *(int *)pQVar2;
      bVar1 = (bool)hasExclusiveAccess(pQVar2);
    } while (!bVar1);
    *(int *)pQVar2 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_00026788;
  }
  pQVar2 = *(QArrayData **)(this + 0x24);
  iVar6 = *(int *)pQVar2;
  *(undefined **)(this + 0x24) = &DAT_0003b5a8;
  if (iVar6 == 0) {
LAB_000267b4:
    QArrayData::deallocate(pQVar2,2,4);
  }
  else if (iVar6 != -1) {
    do {
      iVar6 = *(int *)pQVar2;
      bVar1 = (bool)hasExclusiveAccess(pQVar2);
    } while (!bVar1);
    *(int *)pQVar2 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_000267b4;
  }
  pQVar2 = *(QArrayData **)(this + 0x2c);
  iVar6 = *(int *)pQVar2;
  *(undefined **)(this + 0x2c) = &DAT_0003b5bc;
  if (iVar6 == 0) {
LAB_000267e4:
    QArrayData::deallocate(pQVar2,2,4);
  }
  else if (iVar6 != -1) {
    do {
      iVar6 = *(int *)pQVar2;
      bVar1 = (bool)hasExclusiveAccess(pQVar2);
    } while (!bVar1);
    *(int *)pQVar2 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_000267e4;
  }
  piVar3 = *(int **)(this + 8);
  if (piVar3 != (int *)0x0) {
    do {
      iVar6 = *piVar3;
      bVar1 = (bool)hasExclusiveAccess(piVar3);
    } while (!bVar1);
    *piVar3 = iVar6 + -1;
    if ((iVar6 + -1 == 0) && (*(void **)(this + 8) != (void *)0x0)) {
      operator_delete(*(void **)(this + 8));
    }
    *(undefined4 *)(this + 8) = 0;
    *(undefined4 *)(this + 0xc) = 0;
  }
  this_01 = (QMap<QString,int> *)(this + 0x34);
  local_40 = (QArrayData *)QString::fromAscii_helper("Abort_sound",0xb);
  pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  if (1 < *(uint *)pQVar5) {
    QMap<QString,int>::detach_helper(this_01);
    pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  }
  iVar6 = QMapData<QString,int>::findNode(pQVar5,(QString *)&local_40);
  if (iVar6 == 0) {
    puVar4 = *(uint **)(this + 0x34);
    if (1 < *puVar4) {
      QMap<QString,int>::detach_helper(this_01);
      puVar4 = *(uint **)(this + 0x34);
    }
    if ((uint *)puVar4[3] == (uint *)0x0) {
      puVar7 = puVar4 + 2;
    }
    else {
      puVar9 = (uint *)0x0;
      puVar7 = (uint *)puVar4[3];
      while( true ) {
        iVar6 = operator<((QString *)(puVar7 + 3),(QString *)&local_40);
        if (iVar6 == 0) {
          puVar4 = (uint *)puVar7[1];
          puVar9 = puVar7;
        }
        else {
          puVar4 = (uint *)puVar7[2];
        }
        if (puVar4 == (uint *)0x0) break;
        puVar7 = puVar4;
      }
      if ((puVar9 != (uint *)0x0) &&
         (iVar6 = operator<((QString *)&local_40,(QString *)(puVar9 + 3)), iVar6 == 0)) {
        puVar9 = puVar9 + 4;
        *puVar9 = 0;
        goto LAB_00026870;
      }
      puVar4 = *(uint **)(this + 0x34);
    }
    iVar6 = QMapDataBase::createNode((int)puVar4,0x14,(QMapNodeBase *)0x4,SUB41(puVar7,0));
    if (iVar6 != -0xc) {
      *(QArrayData **)(iVar6 + 0xc) = local_40;
      QtPrivate::RefCount::ref((RefCount *)local_40);
    }
    puVar9 = (uint *)(iVar6 + 0x10);
    if (puVar9 != (uint *)0x0) {
      *(undefined4 *)(iVar6 + 0x10) = 0;
    }
  }
  else {
    puVar9 = (uint *)(iVar6 + 0x10);
  }
LAB_00026870:
  *puVar9 = 0x100;
  if (*(int *)local_40 == 0) {
LAB_00026888:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar6 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_00026888;
  }
  local_40 = (QArrayData *)QString::fromAscii_helper("error",5);
  pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  if (1 < *(uint *)pQVar5) {
    QMap<QString,int>::detach_helper(this_01);
    pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  }
  iVar6 = QMapData<QString,int>::findNode(pQVar5,(QString *)&local_40);
  if (iVar6 == 0) {
    puVar4 = *(uint **)(this + 0x34);
    if (1 < *puVar4) {
      QMap<QString,int>::detach_helper(this_01);
      puVar4 = *(uint **)(this + 0x34);
    }
    if ((uint *)puVar4[3] == (uint *)0x0) {
      puVar7 = puVar4 + 2;
    }
    else {
      puVar9 = (uint *)0x0;
      puVar7 = (uint *)puVar4[3];
      while( true ) {
        iVar6 = operator<((QString *)(puVar7 + 3),(QString *)&local_40);
        if (iVar6 == 0) {
          puVar4 = (uint *)puVar7[1];
          puVar9 = puVar7;
        }
        else {
          puVar4 = (uint *)puVar7[2];
        }
        if (puVar4 == (uint *)0x0) break;
        puVar7 = puVar4;
      }
      if ((puVar9 != (uint *)0x0) &&
         (iVar6 = operator<((QString *)&local_40,(QString *)(puVar9 + 3)), iVar6 == 0)) {
        puVar9 = puVar9 + 4;
        *puVar9 = 0;
        goto LAB_000268dc;
      }
      puVar4 = *(uint **)(this + 0x34);
    }
    iVar6 = QMapDataBase::createNode((int)puVar4,0x14,(QMapNodeBase *)0x4,SUB41(puVar7,0));
    if (iVar6 != -0xc) {
      *(QArrayData **)(iVar6 + 0xc) = local_40;
      QtPrivate::RefCount::ref((RefCount *)local_40);
    }
    puVar9 = (uint *)(iVar6 + 0x10);
    if (puVar9 != (uint *)0x0) {
      *(undefined4 *)(iVar6 + 0x10) = 0;
    }
  }
  else {
    puVar9 = (uint *)(iVar6 + 0x10);
  }
LAB_000268dc:
  *puVar9 = 0x101;
  if (*(int *)local_40 == 0) {
LAB_000268f4:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar6 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_000268f4;
  }
  local_40 = (QArrayData *)QString::fromAscii_helper("key",3);
  pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  if (1 < *(uint *)pQVar5) {
    QMap<QString,int>::detach_helper(this_01);
    pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  }
  iVar6 = QMapData<QString,int>::findNode(pQVar5,(QString *)&local_40);
  if (iVar6 == 0) {
    puVar4 = *(uint **)(this + 0x34);
    if (1 < *puVar4) {
      QMap<QString,int>::detach_helper(this_01);
      puVar4 = *(uint **)(this + 0x34);
    }
    if ((uint *)puVar4[3] == (uint *)0x0) {
      puVar7 = puVar4 + 2;
    }
    else {
      puVar9 = (uint *)0x0;
      puVar7 = (uint *)puVar4[3];
      while( true ) {
        iVar6 = operator<((QString *)(puVar7 + 3),(QString *)&local_40);
        if (iVar6 == 0) {
          puVar4 = (uint *)puVar7[1];
          puVar9 = puVar7;
        }
        else {
          puVar4 = (uint *)puVar7[2];
        }
        if (puVar4 == (uint *)0x0) break;
        puVar7 = puVar4;
      }
      if ((puVar9 != (uint *)0x0) &&
         (iVar6 = operator<((QString *)&local_40,(QString *)(puVar9 + 3)), iVar6 == 0)) {
        puVar9 = puVar9 + 4;
        *puVar9 = 0;
        goto LAB_00026948;
      }
      puVar4 = *(uint **)(this + 0x34);
    }
    iVar6 = QMapDataBase::createNode((int)puVar4,0x14,(QMapNodeBase *)0x4,SUB41(puVar7,0));
    if (iVar6 != -0xc) {
      *(QArrayData **)(iVar6 + 0xc) = local_40;
      QtPrivate::RefCount::ref((RefCount *)local_40);
    }
    puVar9 = (uint *)(iVar6 + 0x10);
    if (puVar9 != (uint *)0x0) {
      *(undefined4 *)(iVar6 + 0x10) = 0;
    }
  }
  else {
    puVar9 = (uint *)(iVar6 + 0x10);
  }
LAB_00026948:
  *puVar9 = 0x104;
  if (*(int *)local_40 == 0) {
LAB_00026960:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar6 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_00026960;
  }
  local_40 = (QArrayData *)QString::fromAscii_helper("complete",8);
  pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  if (1 < *(uint *)pQVar5) {
    QMap<QString,int>::detach_helper(this_01);
    pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  }
  iVar6 = QMapData<QString,int>::findNode(pQVar5,(QString *)&local_40);
  if (iVar6 == 0) {
    puVar4 = *(uint **)(this + 0x34);
    if (1 < *puVar4) {
      QMap<QString,int>::detach_helper(this_01);
      puVar4 = *(uint **)(this + 0x34);
    }
    if ((uint *)puVar4[3] == (uint *)0x0) {
      puVar7 = puVar4 + 2;
    }
    else {
      puVar9 = (uint *)0x0;
      puVar7 = (uint *)puVar4[3];
      while( true ) {
        iVar6 = operator<((QString *)(puVar7 + 3),(QString *)&local_40);
        if (iVar6 == 0) {
          puVar4 = (uint *)puVar7[1];
          puVar9 = puVar7;
        }
        else {
          puVar4 = (uint *)puVar7[2];
        }
        if (puVar4 == (uint *)0x0) break;
        puVar7 = puVar4;
      }
      if ((puVar9 != (uint *)0x0) &&
         (iVar6 = operator<((QString *)&local_40,(QString *)(puVar9 + 3)), iVar6 == 0)) {
        puVar9 = puVar9 + 4;
        *puVar9 = 0;
        goto LAB_000269b4;
      }
      puVar4 = *(uint **)(this + 0x34);
    }
    iVar6 = QMapDataBase::createNode((int)puVar4,0x14,(QMapNodeBase *)0x4,SUB41(puVar7,0));
    if ((iVar6 != -0xc) &&
       (iVar10 = *(int *)local_40, *(QArrayData **)(iVar6 + 0xc) = local_40, 1 < iVar10 + 1U)) {
      do {
        bVar1 = (bool)hasExclusiveAccess(local_40);
      } while (!bVar1);
      *(int *)local_40 = *(int *)local_40 + 1;
    }
    puVar9 = (uint *)(iVar6 + 0x10);
    if (puVar9 != (uint *)0x0) {
      *(undefined4 *)(iVar6 + 0x10) = 0;
    }
  }
  else {
    puVar9 = (uint *)(iVar6 + 0x10);
  }
LAB_000269b4:
  *puVar9 = 0x105;
  if (*(int *)local_40 == 0) {
LAB_000269cc:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar6 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_000269cc;
  }
  local_40 = (QArrayData *)QString::fromAscii_helper("alerte",6);
  pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  if (1 < *(uint *)pQVar5) {
    QMap<QString,int>::detach_helper(this_01);
    pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  }
  iVar6 = QMapData<QString,int>::findNode(pQVar5,(QString *)&local_40);
  if (iVar6 == 0) {
    puVar4 = *(uint **)(this + 0x34);
    if (1 < *puVar4) {
      QMap<QString,int>::detach_helper(this_01);
      puVar4 = *(uint **)(this + 0x34);
    }
    if ((uint *)puVar4[3] == (uint *)0x0) {
      puVar7 = puVar4 + 2;
    }
    else {
      puVar9 = (uint *)0x0;
      puVar7 = (uint *)puVar4[3];
      while( true ) {
        iVar6 = operator<((QString *)(puVar7 + 3),(QString *)&local_40);
        if (iVar6 == 0) {
          puVar4 = (uint *)puVar7[1];
          puVar9 = puVar7;
        }
        else {
          puVar4 = (uint *)puVar7[2];
        }
        if (puVar4 == (uint *)0x0) break;
        puVar7 = puVar4;
      }
      if ((puVar9 != (uint *)0x0) &&
         (iVar6 = operator<((QString *)&local_40,(QString *)(puVar9 + 3)), iVar6 == 0)) {
        puVar9 = puVar9 + 4;
        *puVar9 = 0;
        goto LAB_00026a20;
      }
      puVar4 = *(uint **)(this + 0x34);
    }
    iVar6 = QMapDataBase::createNode((int)puVar4,0x14,(QMapNodeBase *)0x4,SUB41(puVar7,0));
    if (iVar6 != -0xc) {
      *(QArrayData **)(iVar6 + 0xc) = local_40;
      QtPrivate::RefCount::ref((RefCount *)local_40);
    }
    puVar9 = (uint *)(iVar6 + 0x10);
    if (puVar9 != (uint *)0x0) {
      *(undefined4 *)(iVar6 + 0x10) = 0;
    }
  }
  else {
    puVar9 = (uint *)(iVar6 + 0x10);
  }
LAB_00026a20:
  *puVar9 = 0x106;
  if (*(int *)local_40 == 0) {
LAB_00026a38:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar6 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_00026a38;
  }
  local_40 = (QArrayData *)QString::fromAscii_helper("flicking",8);
  pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  if (1 < *(uint *)pQVar5) {
    QMap<QString,int>::detach_helper(this_01);
    pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  }
  iVar6 = QMapData<QString,int>::findNode(pQVar5,(QString *)&local_40);
  if (iVar6 == 0) {
    puVar4 = *(uint **)(this + 0x34);
    if (1 < *puVar4) {
      QMap<QString,int>::detach_helper(this_01);
      puVar4 = *(uint **)(this + 0x34);
    }
    if ((uint *)puVar4[3] == (uint *)0x0) {
      puVar7 = puVar4 + 2;
    }
    else {
      puVar9 = (uint *)0x0;
      puVar7 = (uint *)puVar4[3];
      while( true ) {
        iVar6 = operator<((QString *)(puVar7 + 3),(QString *)&local_40);
        if (iVar6 == 0) {
          puVar4 = (uint *)puVar7[1];
          puVar9 = puVar7;
        }
        else {
          puVar4 = (uint *)puVar7[2];
        }
        if (puVar4 == (uint *)0x0) break;
        puVar7 = puVar4;
      }
      if ((puVar9 != (uint *)0x0) &&
         (iVar6 = operator<((QString *)&local_40,(QString *)(puVar9 + 3)), iVar6 == 0)) {
        puVar9 = puVar9 + 4;
        *puVar9 = 0;
        goto LAB_00026a8c;
      }
      puVar4 = *(uint **)(this + 0x34);
    }
    iVar6 = QMapDataBase::createNode((int)puVar4,0x14,(QMapNodeBase *)0x4,SUB41(puVar7,0));
    if (iVar6 != -0xc) {
      *(QArrayData **)(iVar6 + 0xc) = local_40;
      QtPrivate::RefCount::ref((RefCount *)local_40);
    }
    puVar9 = (uint *)(iVar6 + 0x10);
    if (puVar9 != (uint *)0x0) {
      *(undefined4 *)(iVar6 + 0x10) = 0;
    }
  }
  else {
    puVar9 = (uint *)(iVar6 + 0x10);
  }
LAB_00026a8c:
  *puVar9 = 0x108;
  if (*(int *)local_40 == 0) {
LAB_00026aa4:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar6 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_00026aa4;
  }
  local_40 = (QArrayData *)QString::fromAscii_helper("RadioBtn",8);
  pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  if (1 < *(uint *)pQVar5) {
    QMap<QString,int>::detach_helper(this_01);
    pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  }
  iVar6 = QMapData<QString,int>::findNode(pQVar5,(QString *)&local_40);
  if (iVar6 == 0) {
    puVar4 = *(uint **)(this + 0x34);
    if (1 < *puVar4) {
      QMap<QString,int>::detach_helper(this_01);
      puVar4 = *(uint **)(this + 0x34);
    }
    if ((uint *)puVar4[3] == (uint *)0x0) {
      puVar7 = puVar4 + 2;
    }
    else {
      puVar9 = (uint *)0x0;
      puVar7 = (uint *)puVar4[3];
      while( true ) {
        iVar6 = operator<((QString *)(puVar7 + 3),(QString *)&local_40);
        if (iVar6 == 0) {
          puVar4 = (uint *)puVar7[1];
          puVar9 = puVar7;
        }
        else {
          puVar4 = (uint *)puVar7[2];
        }
        if (puVar4 == (uint *)0x0) break;
        puVar7 = puVar4;
      }
      if ((puVar9 != (uint *)0x0) &&
         (iVar6 = operator<((QString *)&local_40,(QString *)(puVar9 + 3)), iVar6 == 0)) {
        puVar9 = puVar9 + 4;
        *puVar9 = 0;
        goto LAB_00026af8;
      }
      puVar4 = *(uint **)(this + 0x34);
    }
    iVar6 = QMapDataBase::createNode((int)puVar4,0x14,(QMapNodeBase *)0x4,SUB41(puVar7,0));
    if (iVar6 != -0xc) {
      *(QArrayData **)(iVar6 + 0xc) = local_40;
      QtPrivate::RefCount::ref((RefCount *)local_40);
    }
    puVar9 = (uint *)(iVar6 + 0x10);
    if (puVar9 != (uint *)0x0) {
      *(undefined4 *)(iVar6 + 0x10) = 0;
    }
  }
  else {
    puVar9 = (uint *)(iVar6 + 0x10);
  }
LAB_00026af8:
  *puVar9 = 0x10a;
  if (*(int *)local_40 == 0) {
LAB_00026b10:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar6 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_00026b10;
  }
  local_40 = (QArrayData *)QString::fromAscii_helper("escapeSound",0xb);
  pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  if (1 < *(uint *)pQVar5) {
    QMap<QString,int>::detach_helper(this_01);
    pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  }
  iVar6 = QMapData<QString,int>::findNode(pQVar5,(QString *)&local_40);
  if (iVar6 == 0) {
    puVar4 = *(uint **)(this + 0x34);
    if (1 < *puVar4) {
      QMap<QString,int>::detach_helper(this_01);
      puVar4 = *(uint **)(this + 0x34);
    }
    if ((uint *)puVar4[3] == (uint *)0x0) {
      puVar7 = puVar4 + 2;
    }
    else {
      puVar9 = (uint *)0x0;
      puVar7 = (uint *)puVar4[3];
      while( true ) {
        iVar6 = operator<((QString *)(puVar7 + 3),(QString *)&local_40);
        if (iVar6 == 0) {
          puVar4 = (uint *)puVar7[1];
          puVar9 = puVar7;
        }
        else {
          puVar4 = (uint *)puVar7[2];
        }
        if (puVar4 == (uint *)0x0) break;
        puVar7 = puVar4;
      }
      if ((puVar9 != (uint *)0x0) &&
         (iVar6 = operator<((QString *)&local_40,(QString *)(puVar9 + 3)), iVar6 == 0)) {
        puVar9 = puVar9 + 4;
        *puVar9 = 0;
        goto LAB_00026b64;
      }
      puVar4 = *(uint **)(this + 0x34);
    }
    iVar6 = QMapDataBase::createNode((int)puVar4,0x14,(QMapNodeBase *)0x4,SUB41(puVar7,0));
    if (iVar6 != -0xc) {
      *(QArrayData **)(iVar6 + 0xc) = local_40;
      QtPrivate::RefCount::ref((RefCount *)local_40);
    }
    puVar9 = (uint *)(iVar6 + 0x10);
    if (puVar9 != (uint *)0x0) {
      *(undefined4 *)(iVar6 + 0x10) = 0;
    }
  }
  else {
    puVar9 = (uint *)(iVar6 + 0x10);
  }
LAB_00026b64:
  *puVar9 = 0x10b;
  if (*(int *)local_40 == 0) {
LAB_00026b7c:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar6 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_00026b7c;
  }
  local_40 = (QArrayData *)QString::fromAscii_helper("checkbox_tilt_active",0x14);
  pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  if (1 < *(uint *)pQVar5) {
    QMap<QString,int>::detach_helper(this_01);
    pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  }
  iVar6 = QMapData<QString,int>::findNode(pQVar5,(QString *)&local_40);
  if (iVar6 == 0) {
    puVar4 = *(uint **)(this + 0x34);
    if (1 < *puVar4) {
      QMap<QString,int>::detach_helper(this_01);
      puVar4 = *(uint **)(this + 0x34);
    }
    if ((uint *)puVar4[3] == (uint *)0x0) {
      puVar7 = puVar4 + 2;
    }
    else {
      puVar9 = (uint *)0x0;
      puVar7 = (uint *)puVar4[3];
      while( true ) {
        iVar6 = operator<((QString *)(puVar7 + 3),(QString *)&local_40);
        if (iVar6 == 0) {
          puVar4 = (uint *)puVar7[1];
          puVar9 = puVar7;
        }
        else {
          puVar4 = (uint *)puVar7[2];
        }
        if (puVar4 == (uint *)0x0) break;
        puVar7 = puVar4;
      }
      if ((puVar9 != (uint *)0x0) &&
         (iVar6 = operator<((QString *)&local_40,(QString *)(puVar9 + 3)), iVar6 == 0)) {
        puVar9 = puVar9 + 4;
        *puVar9 = 0;
        goto LAB_00026bd0;
      }
      puVar4 = *(uint **)(this + 0x34);
    }
    iVar6 = QMapDataBase::createNode((int)puVar4,0x14,(QMapNodeBase *)0x4,SUB41(puVar7,0));
    if (iVar6 != -0xc) {
      *(QArrayData **)(iVar6 + 0xc) = local_40;
      QtPrivate::RefCount::ref((RefCount *)local_40);
    }
    puVar9 = (uint *)(iVar6 + 0x10);
    if (puVar9 != (uint *)0x0) {
      *(undefined4 *)(iVar6 + 0x10) = 0;
    }
  }
  else {
    puVar9 = (uint *)(iVar6 + 0x10);
  }
LAB_00026bd0:
  *puVar9 = 0x10c;
  if (*(int *)local_40 == 0) {
LAB_00026be8:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar6 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_00026be8;
  }
  local_40 = (QArrayData *)QString::fromAscii_helper("checkbox_tilt_desactive",0x17);
  pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  if (1 < *(uint *)pQVar5) {
    QMap<QString,int>::detach_helper(this_01);
    pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  }
  iVar6 = QMapData<QString,int>::findNode(pQVar5,(QString *)&local_40);
  if (iVar6 == 0) {
    puVar4 = *(uint **)(this + 0x34);
    if (1 < *puVar4) {
      QMap<QString,int>::detach_helper(this_01);
      puVar4 = *(uint **)(this + 0x34);
    }
    if ((uint *)puVar4[3] == (uint *)0x0) {
      puVar7 = puVar4 + 2;
    }
    else {
      puVar9 = (uint *)0x0;
      puVar7 = (uint *)puVar4[3];
      while( true ) {
        iVar6 = operator<((QString *)(puVar7 + 3),(QString *)&local_40);
        if (iVar6 == 0) {
          puVar4 = (uint *)puVar7[1];
          puVar9 = puVar7;
        }
        else {
          puVar4 = (uint *)puVar7[2];
        }
        if (puVar4 == (uint *)0x0) break;
        puVar7 = puVar4;
      }
      if ((puVar9 != (uint *)0x0) &&
         (iVar6 = operator<((QString *)&local_40,(QString *)(puVar9 + 3)), iVar6 == 0)) {
        puVar9 = puVar9 + 4;
        *puVar9 = 0;
        goto LAB_00026c3c;
      }
      puVar4 = *(uint **)(this + 0x34);
    }
    iVar6 = QMapDataBase::createNode((int)puVar4,0x14,(QMapNodeBase *)0x4,SUB41(puVar7,0));
    if (iVar6 != -0xc) {
      *(QArrayData **)(iVar6 + 0xc) = local_40;
      QtPrivate::RefCount::ref((RefCount *)local_40);
    }
    puVar9 = (uint *)(iVar6 + 0x10);
    if (puVar9 != (uint *)0x0) {
      *(undefined4 *)(iVar6 + 0x10) = 0;
    }
  }
  else {
    puVar9 = (uint *)(iVar6 + 0x10);
  }
LAB_00026c3c:
  *puVar9 = 0x10d;
  if (*(int *)local_40 == 0) {
LAB_00026c54:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar6 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_00026c54;
  }
  local_40 = (QArrayData *)QString::fromAscii_helper("Success_sound",0xd);
  pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  if (1 < *(uint *)pQVar5) {
    QMap<QString,int>::detach_helper(this_01);
    pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  }
  iVar6 = QMapData<QString,int>::findNode(pQVar5,(QString *)&local_40);
  if (iVar6 == 0) {
    puVar4 = *(uint **)(this + 0x34);
    if (1 < *puVar4) {
      QMap<QString,int>::detach_helper(this_01);
      puVar4 = *(uint **)(this + 0x34);
    }
    if ((uint *)puVar4[3] == (uint *)0x0) {
      puVar7 = puVar4 + 2;
    }
    else {
      puVar9 = (uint *)0x0;
      puVar7 = (uint *)puVar4[3];
      while( true ) {
        iVar6 = operator<((QString *)(puVar7 + 3),(QString *)&local_40);
        if (iVar6 == 0) {
          puVar4 = (uint *)puVar7[1];
          puVar9 = puVar7;
        }
        else {
          puVar4 = (uint *)puVar7[2];
        }
        if (puVar4 == (uint *)0x0) break;
        puVar7 = puVar4;
      }
      if ((puVar9 != (uint *)0x0) &&
         (iVar6 = operator<((QString *)&local_40,(QString *)(puVar9 + 3)), iVar6 == 0)) {
        puVar9 = puVar9 + 4;
        *puVar9 = 0;
        goto LAB_00026ca8;
      }
      puVar4 = *(uint **)(this + 0x34);
    }
    iVar6 = QMapDataBase::createNode((int)puVar4,0x14,(QMapNodeBase *)0x4,SUB41(puVar7,0));
    if (iVar6 != -0xc) {
      *(QArrayData **)(iVar6 + 0xc) = local_40;
      QtPrivate::RefCount::ref((RefCount *)local_40);
    }
    puVar9 = (uint *)(iVar6 + 0x10);
    if (puVar9 != (uint *)0x0) {
      *(undefined4 *)(iVar6 + 0x10) = 0;
    }
  }
  else {
    puVar9 = (uint *)(iVar6 + 0x10);
  }
LAB_00026ca8:
  *puVar9 = 0x10f;
  if (*(int *)local_40 == 0) {
LAB_00026cc0:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar6 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_00026cc0;
  }
  local_40 = (QArrayData *)QString::fromAscii_helper("tactile",7);
  pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  if (1 < *(uint *)pQVar5) {
    QMap<QString,int>::detach_helper(this_01);
    pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  }
  iVar6 = QMapData<QString,int>::findNode(pQVar5,(QString *)&local_40);
  if (iVar6 == 0) {
    puVar4 = *(uint **)(this + 0x34);
    if (1 < *puVar4) {
      QMap<QString,int>::detach_helper(this_01);
      puVar4 = *(uint **)(this + 0x34);
    }
    if ((uint *)puVar4[3] == (uint *)0x0) {
      puVar7 = puVar4 + 2;
    }
    else {
      puVar9 = (uint *)0x0;
      puVar7 = (uint *)puVar4[3];
      while( true ) {
        iVar6 = operator<((QString *)(puVar7 + 3),(QString *)&local_40);
        if (iVar6 == 0) {
          puVar4 = (uint *)puVar7[1];
          puVar9 = puVar7;
        }
        else {
          puVar4 = (uint *)puVar7[2];
        }
        if (puVar4 == (uint *)0x0) break;
        puVar7 = puVar4;
      }
      if ((puVar9 != (uint *)0x0) &&
         (iVar6 = operator<((QString *)&local_40,(QString *)(puVar9 + 3)), iVar6 == 0)) {
        puVar9 = puVar9 + 4;
        *puVar9 = 0;
        goto LAB_00026d14;
      }
      puVar4 = *(uint **)(this + 0x34);
    }
    iVar6 = QMapDataBase::createNode((int)puVar4,0x14,(QMapNodeBase *)0x4,SUB41(puVar7,0));
    if (iVar6 != -0xc) {
      *(QArrayData **)(iVar6 + 0xc) = local_40;
      QtPrivate::RefCount::ref((RefCount *)local_40);
    }
    puVar9 = (uint *)(iVar6 + 0x10);
    if (puVar9 != (uint *)0x0) {
      *(undefined4 *)(iVar6 + 0x10) = 0;
    }
  }
  else {
    puVar9 = (uint *)(iVar6 + 0x10);
  }
LAB_00026d14:
  *puVar9 = 0x110;
  if (*(int *)local_40 == 0) {
LAB_00026d2c:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar6 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_00026d2c;
  }
  local_40 = (QArrayData *)QString::fromAscii_helper("validation",10);
  pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  if (1 < *(uint *)pQVar5) {
    QMap<QString,int>::detach_helper(this_01);
    pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  }
  iVar6 = QMapData<QString,int>::findNode(pQVar5,(QString *)&local_40);
  if (iVar6 == 0) {
    puVar4 = *(uint **)(this + 0x34);
    if (1 < *puVar4) {
      QMap<QString,int>::detach_helper(this_01);
      puVar4 = *(uint **)(this + 0x34);
    }
    if ((uint *)puVar4[3] == (uint *)0x0) {
      puVar7 = puVar4 + 2;
    }
    else {
      puVar9 = (uint *)0x0;
      puVar7 = (uint *)puVar4[3];
      while( true ) {
        iVar6 = operator<((QString *)(puVar7 + 3),(QString *)&local_40);
        if (iVar6 == 0) {
          puVar4 = (uint *)puVar7[1];
          puVar9 = puVar7;
        }
        else {
          puVar4 = (uint *)puVar7[2];
        }
        if (puVar4 == (uint *)0x0) break;
        puVar7 = puVar4;
      }
      if ((puVar9 != (uint *)0x0) &&
         (iVar6 = operator<((QString *)&local_40,(QString *)(puVar9 + 3)), iVar6 == 0)) {
        puVar9 = puVar9 + 4;
        *puVar9 = 0;
        goto LAB_00026d80;
      }
      puVar4 = *(uint **)(this + 0x34);
    }
    iVar6 = QMapDataBase::createNode((int)puVar4,0x14,(QMapNodeBase *)0x4,SUB41(puVar7,0));
    if (iVar6 != -0xc) {
      *(QArrayData **)(iVar6 + 0xc) = local_40;
      QtPrivate::RefCount::ref((RefCount *)local_40);
    }
    puVar9 = (uint *)(iVar6 + 0x10);
    if (puVar9 != (uint *)0x0) {
      *(undefined4 *)(iVar6 + 0x10) = 0;
    }
  }
  else {
    puVar9 = (uint *)(iVar6 + 0x10);
  }
LAB_00026d80:
  *puVar9 = 0x111;
  if (*(int *)local_40 == 0) {
LAB_00026d98:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar6 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_00026d98;
  }
  local_40 = (QArrayData *)QString::fromAscii_helper("dtmf",4);
  pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  if (1 < *(uint *)pQVar5) {
    QMap<QString,int>::detach_helper(this_01);
    pQVar5 = *(QMapData<QString,int> **)(this + 0x34);
  }
  iVar6 = QMapData<QString,int>::findNode(pQVar5,(QString *)&local_40);
  if (iVar6 == 0) {
    puVar4 = *(uint **)(this + 0x34);
    if (1 < *puVar4) {
      QMap<QString,int>::detach_helper(this_01);
      puVar4 = *(uint **)(this + 0x34);
    }
    if ((uint *)puVar4[3] == (uint *)0x0) {
      puVar7 = puVar4 + 2;
    }
    else {
      puVar9 = (uint *)0x0;
      puVar7 = (uint *)puVar4[3];
      while( true ) {
        iVar6 = operator<((QString *)(puVar7 + 3),(QString *)&local_40);
        if (iVar6 == 0) {
          puVar4 = (uint *)puVar7[1];
          puVar9 = puVar7;
        }
        else {
          puVar4 = (uint *)puVar7[2];
        }
        if (puVar4 == (uint *)0x0) break;
        puVar7 = puVar4;
      }
      if ((puVar9 != (uint *)0x0) &&
         (iVar6 = operator<((QString *)&local_40,(QString *)(puVar9 + 3)), iVar6 == 0)) {
        puVar9 = puVar9 + 4;
        *puVar9 = 0;
        goto LAB_00026dec;
      }
      puVar4 = *(uint **)(this + 0x34);
    }
    iVar6 = QMapDataBase::createNode((int)puVar4,0x14,(QMapNodeBase *)0x4,SUB41(puVar7,0));
    if (iVar6 != -0xc) {
      *(QArrayData **)(iVar6 + 0xc) = local_40;
      QtPrivate::RefCount::ref((RefCount *)local_40);
    }
    puVar9 = (uint *)(iVar6 + 0x10);
    if (puVar9 != (uint *)0x0) {
      *(undefined4 *)(iVar6 + 0x10) = 0;
    }
  }
  else {
    puVar9 = (uint *)(iVar6 + 0x10);
  }
LAB_00026dec:
  *puVar9 = 0x112;
  if (*(int *)local_40 == 0) {
LAB_00026e04:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar6 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_00026e04;
  }
  loadImageProvidersFromIniFile(this);
  if (*(int *)local_60 != 0) {
    if (*(int *)local_60 == -1) goto LAB_00026e34;
    do {
      iVar6 = *(int *)local_60;
      bVar1 = (bool)hasExclusiveAccess(local_60);
    } while (!bVar1);
    *(int *)local_60 = iVar6 + -1;
    if (iVar6 + -1 != 0) goto LAB_00026e34;
  }
  QArrayData::deallocate(local_60,2,4);
LAB_00026e34:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== Destruct @ 0002809c size=60

/* WARNING: Removing unreachable block (ram,0x000280d4) */
/* QtMetaTypePrivate::QMetaTypeFunctionHelper<UiKitSpeechTypes*, true>::Destruct(void*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<UiKitSpeechTypes*,true>::Destruct(void *param_1)

{
  return;
}



//==== Construct @ 000280e0 size=80

/* QtMetaTypePrivate::QMetaTypeFunctionHelper<UiKitSpeechTypes*, true>::Construct(void*, void
   const*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<UiKitSpeechTypes*,true>::Construct
               (void *param_1,void *param_2)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  if ((param_2 != (void *)0x0) && (param_1 != (void *)0x0)) {
    *(undefined4 *)param_1 = *(undefined4 *)param_2;
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== Destruct @ 00028138 size=60

/* WARNING: Removing unreachable block (ram,0x00028170) */
/* QtMetaTypePrivate::QMetaTypeFunctionHelper<QQmlListProperty<UiKitSpeechTypes>,
   true>::Destruct(void*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<QQmlListProperty<UiKitSpeechTypes>,true>::Destruct
               (void *param_1)

{
  return;
}



//==== Destruct @ 0002817c size=60

/* WARNING: Removing unreachable block (ram,0x000281b4) */
/* QtMetaTypePrivate::QMetaTypeFunctionHelper<UiKitSpeechTypes::HMIDomain, true>::Destruct(void*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<UiKitSpeechTypes::HMIDomain,true>::Destruct
               (void *param_1)

{
  return;
}



//==== Construct @ 000281c0 size=80

/* QtMetaTypePrivate::QMetaTypeFunctionHelper<UiKitSpeechTypes::HMIDomain, true>::Construct(void*,
   void const*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<UiKitSpeechTypes::HMIDomain,true>::Construct
               (void *param_1,void *param_2)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  if ((param_2 != (void *)0x0) && (param_1 != (void *)0x0)) {
    *(undefined4 *)param_1 = *(undefined4 *)param_2;
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== Destruct @ 00028218 size=60

/* WARNING: Removing unreachable block (ram,0x00028250) */
/* QtMetaTypePrivate::QMetaTypeFunctionHelper<UiKitSpeechTypes::ScreenTypes, true>::Destruct(void*)
    */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<UiKitSpeechTypes::ScreenTypes,true>::Destruct
               (void *param_1)

{
  return;
}



//==== Construct @ 0002825c size=80

/* QtMetaTypePrivate::QMetaTypeFunctionHelper<UiKitSpeechTypes::ScreenTypes, true>::Construct(void*,
   void const*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<UiKitSpeechTypes::ScreenTypes,true>::Construct
               (void *param_1,void *param_2)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  if ((param_2 != (void *)0x0) && (param_1 != (void *)0x0)) {
    *(undefined4 *)param_1 = *(undefined4 *)param_2;
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== Destruct @ 000282b4 size=60

/* WARNING: Removing unreachable block (ram,0x000282ec) */
/* QtMetaTypePrivate::QMetaTypeFunctionHelper<DynamicImageSwitcher*, true>::Destruct(void*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<DynamicImageSwitcher*,true>::Destruct(void *param_1)

{
  return;
}



//==== Construct @ 000282f8 size=80

/* QtMetaTypePrivate::QMetaTypeFunctionHelper<DynamicImageSwitcher*, true>::Construct(void*, void
   const*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<DynamicImageSwitcher*,true>::Construct
               (void *param_1,void *param_2)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  if ((param_2 != (void *)0x0) && (param_1 != (void *)0x0)) {
    *(undefined4 *)param_1 = *(undefined4 *)param_2;
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== Destruct @ 00028350 size=60

/* WARNING: Removing unreachable block (ram,0x00028388) */
/* QtMetaTypePrivate::QMetaTypeFunctionHelper<SystemInfo*, true>::Destruct(void*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<SystemInfo*,true>::Destruct(void *param_1)

{
  return;
}



//==== Construct @ 00028394 size=80

/* QtMetaTypePrivate::QMetaTypeFunctionHelper<SystemInfo*, true>::Construct(void*, void const*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<SystemInfo*,true>::Construct
               (void *param_1,void *param_2)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  if ((param_2 != (void *)0x0) && (param_1 != (void *)0x0)) {
    *(undefined4 *)param_1 = *(undefined4 *)param_2;
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== Destruct @ 000283ec size=60

/* WARNING: Removing unreachable block (ram,0x00028424) */
/* QtMetaTypePrivate::QMetaTypeFunctionHelper<VirtualKeyboardAdapter*, true>::Destruct(void*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<VirtualKeyboardAdapter*,true>::Destruct
               (void *param_1)

{
  return;
}



//==== Construct @ 00028430 size=80

/* QtMetaTypePrivate::QMetaTypeFunctionHelper<VirtualKeyboardAdapter*, true>::Construct(void*, void
   const*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<VirtualKeyboardAdapter*,true>::Construct
               (void *param_1,void *param_2)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  if ((param_2 != (void *)0x0) && (param_1 != (void *)0x0)) {
    *(undefined4 *)param_1 = *(undefined4 *)param_2;
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== Destruct @ 00028488 size=60

/* WARNING: Removing unreachable block (ram,0x000284c0) */
/* QtMetaTypePrivate::QMetaTypeFunctionHelper<SpeechHapticInteraction*, true>::Destruct(void*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<SpeechHapticInteraction*,true>::Destruct
               (void *param_1)

{
  return;
}



//==== Construct @ 000284cc size=80

/* QtMetaTypePrivate::QMetaTypeFunctionHelper<SpeechHapticInteraction*, true>::Construct(void*, void
   const*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<SpeechHapticInteraction*,true>::Construct
               (void *param_1,void *param_2)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  if ((param_2 != (void *)0x0) && (param_1 != (void *)0x0)) {
    *(undefined4 *)param_1 = *(undefined4 *)param_2;
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== Destruct @ 00028524 size=60

/* WARNING: Removing unreachable block (ram,0x0002855c) */
/* QtMetaTypePrivate::QMetaTypeFunctionHelper<LanguageConstants*, true>::Destruct(void*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<LanguageConstants*,true>::Destruct(void *param_1)

{
  return;
}



//==== Construct @ 00028568 size=80

/* QtMetaTypePrivate::QMetaTypeFunctionHelper<LanguageConstants*, true>::Construct(void*, void
   const*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<LanguageConstants*,true>::Construct
               (void *param_1,void *param_2)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  if ((param_2 != (void *)0x0) && (param_1 != (void *)0x0)) {
    *(undefined4 *)param_1 = *(undefined4 *)param_2;
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== Construct @ 000285c0 size=152

/* QtMetaTypePrivate::QMetaTypeFunctionHelper<QQmlListProperty<UiKitSpeechTypes>,
   true>::Construct(void*, void const*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<QQmlListProperty<UiKitSpeechTypes>,true>::Construct
               (void *param_1,void *param_2)

{
  int iVar1;
  undefined4 uVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == (void *)0x0) {
    if (param_1 != (void *)0x0) {
      *(undefined4 *)param_1 = 0;
      *(undefined4 *)((int)param_1 + 4) = 0;
      *(undefined4 *)((int)param_1 + 8) = 0;
      *(undefined4 *)((int)param_1 + 0xc) = 0;
      *(undefined4 *)((int)param_1 + 0x10) = 0;
      *(undefined4 *)((int)param_1 + 0x14) = 0;
      *(undefined4 *)((int)param_1 + 0x18) = 0;
      *(undefined4 *)((int)param_1 + 0x1c) = 0;
    }
  }
  else if (param_1 != (void *)0x0) {
    uVar2 = *(undefined4 *)((int)param_2 + 4);
    uVar3 = *(undefined4 *)((int)param_2 + 8);
    uVar4 = *(undefined4 *)((int)param_2 + 0xc);
    *(undefined4 *)param_1 = *(undefined4 *)param_2;
    *(undefined4 *)((int)param_1 + 4) = uVar2;
    *(undefined4 *)((int)param_1 + 8) = uVar3;
    *(undefined4 *)((int)param_1 + 0xc) = uVar4;
    uVar2 = *(undefined4 *)((int)param_2 + 0x14);
    uVar3 = *(undefined4 *)((int)param_2 + 0x18);
    uVar4 = *(undefined4 *)((int)param_2 + 0x1c);
    *(undefined4 *)((int)param_1 + 0x10) = *(undefined4 *)((int)param_2 + 0x10);
    *(undefined4 *)((int)param_1 + 0x14) = uVar2;
    *(undefined4 *)((int)param_1 + 0x18) = uVar3;
    *(undefined4 *)((int)param_1 + 0x1c) = uVar4;
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== impl @ 00028660 size=236

/* QtPrivate::QSlotObject<void (PsaProjectConfiguration::*)(), QtPrivate::List<>, void>::impl(int,
   QtPrivate::QSlotObjectBase*, QObject*, void**, bool*) */

void QtPrivate::QSlotObject<void(PsaProjectConfiguration::*)(),QtPrivate::List<>,void>::impl
               (int param_1,QSlotObjectBase *param_2,QObject *param_3,void **param_4,bool *param_5)

{
  int iVar1;
  int iVar2;
  QObject *pQVar3;
  bool bVar4;
  code *pcVar5;
  
  iVar2 = __stack_chk_guard;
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
    goto LAB_0002869c;
  }
  if (param_1 != 2) {
    if ((param_1 == 0) && (param_2 != (QSlotObjectBase *)0x0)) {
      operator_delete(param_2);
      return;
    }
    goto LAB_0002869c;
  }
  if (*param_4 == *(void **)(param_2 + 8)) {
    if (param_4[1] == *(void **)(param_2 + 0xc)) {
      bVar4 = true;
    }
    else {
      if (*param_4 != (void *)0x0) goto LAB_000286ec;
      bVar4 = false;
      if (((uint)*(void **)(param_2 + 0xc) & 1) == 0) {
        bVar4 = (bool)((byte)param_4[1] & 1 ^ 1);
      }
    }
  }
  else {
LAB_000286ec:
    bVar4 = false;
  }
  *param_5 = bVar4;
LAB_0002869c:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== ~QString @ 00028754 size=140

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
    if (*(int *)pQVar3 == -1) goto LAB_00028794;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00028794;
    pQVar3 = *(QArrayData **)this;
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00028794:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ref @ 000287e8 size=112

/* QtPrivate::RefCount::ref() */

void __thiscall QtPrivate::RefCount::ref(RefCount *this)

{
  bool bVar1;
  int iVar2;
  undefined4 uVar3;
  
  iVar2 = __stack_chk_guard;
  if (*(int *)this == 0) {
    uVar3 = 0;
  }
  else if (*(int *)this == -1) {
    uVar3 = 1;
  }
  else {
    do {
      bVar1 = (bool)hasExclusiveAccess(this);
    } while (!bVar1);
    *(int *)this = *(int *)this + 1;
    uVar3 = 1;
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar3);
  }
  return;
}



//==== ~QByteArray @ 00028860 size=140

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
    if (*(int *)pQVar3 == -1) goto LAB_000288a0;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_000288a0;
    pQVar3 = *(QArrayData **)this;
  }
  QArrayData::deallocate(pQVar3,1,4);
LAB_000288a0:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== QString @ 000288f4 size=108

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



//==== ~ImageProviderData @ 00028968 size=284

/* ImageProviderData::~ImageProviderData() */

void __thiscall ImageProviderData::~ImageProviderData(ImageProviderData *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  if (*(int *)pQVar3 == 0) {
LAB_0002899c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 8);
      goto LAB_0002899c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 4);
  if (*(int *)pQVar3 == 0) {
LAB_000289b8:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 4);
      goto LAB_000289b8;
    }
  }
  pQVar3 = *(QArrayData **)this;
  if (*(int *)pQVar3 != 0) {
    if (*(int *)pQVar3 == -1) goto LAB_000289e0;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_000289e0;
    pQVar3 = *(QArrayData **)this;
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_000289e0:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~QList @ 00028a8c size=248

/* QList<QString>::~QList() */

void __thiscall QList<QString>::~QList(QList<QString> *this)

{
  bool bVar1;
  int iVar2;
  int *piVar3;
  Data *pDVar4;
  Data *pDVar5;
  int iVar6;
  int iVar7;
  
  iVar2 = __stack_chk_guard;
  pDVar5 = *(Data **)this;
  if (*(int *)pDVar5 != 0) {
    if (*(int *)pDVar5 == -1) goto LAB_00028b10;
    do {
      iVar6 = *(int *)pDVar5;
      bVar1 = (bool)hasExclusiveAccess(pDVar5);
    } while (!bVar1);
    *(int *)pDVar5 = iVar6 + -1;
    if (iVar6 + -1 != 0) goto LAB_00028b10;
    pDVar5 = *(Data **)this;
  }
  iVar6 = *(int *)(pDVar5 + 8);
  pDVar4 = pDVar5 + (*(int *)(pDVar5 + 0xc) + 4) * 4;
LAB_00028ad8:
  if (pDVar5 + (iVar6 + 4) * 4 != pDVar4) {
    do {
      pDVar4 = pDVar4 + -4;
      piVar3 = *(int **)pDVar4;
      if (*piVar3 != 0) {
        if (*piVar3 == -1) goto LAB_00028ad8;
        do {
          iVar7 = *piVar3;
          bVar1 = (bool)hasExclusiveAccess(piVar3);
        } while (!bVar1);
        *piVar3 = iVar7 + -1;
        if (iVar7 + -1 != 0) goto LAB_00028ad8;
      }
      QArrayData::deallocate(*(QArrayData **)pDVar4,2,4);
      if (pDVar5 + (iVar6 + 4) * 4 == pDVar4) break;
    } while( true );
  }
  QListData::dispose(pDVar5);
LAB_00028b10:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== QList @ 00028b8c size=256

/* QList<QString>::QList(QList<QString> const&) */

void __thiscall QList<QString>::QList(QList<QString> *this,QList *param_1)

{
  bool bVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  undefined4 *puVar5;
  int *piVar6;
  int iVar7;
  int iVar8;
  
  iVar3 = __stack_chk_guard;
  piVar6 = *(int **)param_1;
  *(int **)this = piVar6;
  if (*piVar6 == 0) {
    QListData::detach((int)this);
    iVar7 = *(int *)this;
    iVar8 = *(int *)(iVar7 + 0xc);
    puVar2 = (undefined4 *)(*(int *)param_1 + (*(int *)(*(int *)param_1 + 8) + 4) * 4);
    for (puVar5 = (undefined4 *)(iVar7 + (*(int *)(iVar7 + 8) + 4) * 4);
        puVar5 != (undefined4 *)(iVar7 + (iVar8 + 4) * 4); puVar5 = puVar5 + 1) {
      if (puVar5 != (undefined4 *)0x0) {
        piVar6 = (int *)*puVar2;
        iVar4 = *piVar6;
        *puVar5 = piVar6;
        if (1 < iVar4 + 1U) {
          do {
            bVar1 = (bool)hasExclusiveAccess(piVar6);
          } while (!bVar1);
          *piVar6 = *piVar6 + 1;
        }
      }
      puVar2 = puVar2 + 1;
    }
  }
  else if (*piVar6 != -1) {
    do {
      bVar1 = (bool)hasExclusiveAccess(piVar6);
    } while (!bVar1);
    *piVar6 = *piVar6 + 1;
  }
  if (iVar3 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~QList @ 00028c94 size=428

/* QList<ImageProviderData>::~QList() */

void __thiscall QList<ImageProviderData>::~QList(QList<ImageProviderData> *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  undefined4 *puVar5;
  Data *pDVar6;
  Data *pDVar7;
  int iVar8;
  
  iVar2 = __stack_chk_guard;
  pDVar6 = *(Data **)this;
  if (*(int *)pDVar6 != 0) {
    if (*(int *)pDVar6 == -1) goto LAB_00028cf8;
    do {
      iVar8 = *(int *)pDVar6;
      bVar1 = (bool)hasExclusiveAccess(pDVar6);
    } while (!bVar1);
    *(int *)pDVar6 = iVar8 + -1;
    if (iVar8 + -1 != 0) goto LAB_00028cf8;
    pDVar6 = *(Data **)this;
  }
  iVar8 = *(int *)(pDVar6 + 8);
  for (pDVar7 = pDVar6 + (*(int *)(pDVar6 + 0xc) + 4) * 4; pDVar6 + (iVar8 + 4) * 4 != pDVar7;
      pDVar7 = pDVar7 + -4) {
    puVar5 = *(undefined4 **)(pDVar7 + -4);
    if (puVar5 != (undefined4 *)0x0) {
      pQVar3 = (QArrayData *)puVar5[2];
      if (*(int *)pQVar3 == 0) {
LAB_00028d3c:
        QArrayData::deallocate(pQVar3,2,4);
      }
      else if (*(int *)pQVar3 != -1) {
        do {
          iVar4 = *(int *)pQVar3;
          bVar1 = (bool)hasExclusiveAccess(pQVar3);
        } while (!bVar1);
        *(int *)pQVar3 = iVar4 + -1;
        if (iVar4 + -1 == 0) {
          pQVar3 = (QArrayData *)puVar5[2];
          goto LAB_00028d3c;
        }
      }
      pQVar3 = (QArrayData *)puVar5[1];
      if (*(int *)pQVar3 == 0) {
LAB_00028d58:
        QArrayData::deallocate(pQVar3,2,4);
      }
      else if (*(int *)pQVar3 != -1) {
        do {
          iVar4 = *(int *)pQVar3;
          bVar1 = (bool)hasExclusiveAccess(pQVar3);
        } while (!bVar1);
        *(int *)pQVar3 = iVar4 + -1;
        if (iVar4 + -1 == 0) {
          pQVar3 = (QArrayData *)puVar5[1];
          goto LAB_00028d58;
        }
      }
      pQVar3 = (QArrayData *)*puVar5;
      if (*(int *)pQVar3 == 0) {
LAB_00028d74:
        QArrayData::deallocate(pQVar3,2,4);
      }
      else if (*(int *)pQVar3 != -1) {
        do {
          iVar4 = *(int *)pQVar3;
          bVar1 = (bool)hasExclusiveAccess(pQVar3);
        } while (!bVar1);
        *(int *)pQVar3 = iVar4 + -1;
        if (iVar4 + -1 == 0) {
          pQVar3 = (QArrayData *)*puVar5;
          goto LAB_00028d74;
        }
      }
      operator_delete(puVar5);
    }
  }
  QListData::dispose(pDVar6);
LAB_00028cf8:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== QList @ 00028e48 size=356

/* QList<ImageProviderData>::QList(QList<ImageProviderData> const&) */

void __thiscall QList<ImageProviderData>::QList(QList<ImageProviderData> *this,QList *param_1)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  undefined4 *puVar4;
  int *piVar5;
  undefined4 *puVar6;
  undefined4 *puVar7;
  undefined4 *puVar8;
  undefined4 *puVar9;
  
  iVar2 = __stack_chk_guard;
  piVar5 = *(int **)param_1;
  *(int **)this = piVar5;
  if (*piVar5 == 0) {
    QListData::detach((int)this);
    iVar3 = *(int *)this;
    puVar8 = (undefined4 *)(iVar3 + (*(int *)(iVar3 + 8) + 4) * 4);
    puVar7 = (undefined4 *)(iVar3 + (*(int *)(iVar3 + 0xc) + 4) * 4);
    if (puVar8 != puVar7) {
      puVar6 = (undefined4 *)(*(int *)param_1 + (*(int *)(*(int *)param_1 + 8) + 4) * 4 + -4);
      do {
        puVar4 = operator_new(0x10);
        puVar6 = puVar6 + 1;
        puVar9 = (undefined4 *)*puVar6;
        piVar5 = (int *)*puVar9;
        iVar3 = *piVar5;
        *puVar4 = piVar5;
        if (1 < iVar3 + 1U) {
          do {
            bVar1 = (bool)hasExclusiveAccess(piVar5);
          } while (!bVar1);
          *piVar5 = *piVar5 + 1;
        }
        piVar5 = (int *)puVar9[1];
        iVar3 = *piVar5;
        puVar4[1] = piVar5;
        if (1 < iVar3 + 1U) {
          do {
            bVar1 = (bool)hasExclusiveAccess(piVar5);
          } while (!bVar1);
          *piVar5 = *piVar5 + 1;
        }
        piVar5 = (int *)puVar9[2];
        iVar3 = *piVar5;
        puVar4[2] = piVar5;
        if (1 < iVar3 + 1U) {
          do {
            bVar1 = (bool)hasExclusiveAccess(piVar5);
          } while (!bVar1);
          *piVar5 = *piVar5 + 1;
        }
        *(undefined1 *)(puVar4 + 3) = *(undefined1 *)(puVar9 + 3);
        puVar9 = puVar8 + 1;
        *puVar8 = puVar4;
        puVar8 = puVar9;
      } while (puVar7 != puVar9);
    }
  }
  else if (*piVar5 != -1) {
    do {
      bVar1 = (bool)hasExclusiveAccess(piVar5);
    } while (!bVar1);
    *piVar5 = *piVar5 + 1;
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~QWeakPointer @ 0002900c size=124

/* QWeakPointer<QObject>::~QWeakPointer() */

void __thiscall QWeakPointer<QObject>::~QWeakPointer(QWeakPointer<QObject> *this)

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



//==== findNode @ 00029090 size=164

/* QMapData<QString, int>::findNode(QString const&) const */

void __thiscall QMapData<QString,int>::findNode(QMapData<QString,int> *this,QString *param_1)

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



//==== qRegisterNormalizedMetaType<UiKitSpeechTypes*> @ 0002913c size=432

/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x00029258 */
/* WARNING: Restarted to delay deadcode elimination for space: register */
/* int qRegisterNormalizedMetaType<UiKitSpeechTypes*>(QByteArray const&, UiKitSpeechTypes**,
   QtPrivate::MetaTypeDefinedHelper<UiKitSpeechTypes*,
   QMetaTypeId2<UiKitSpeechTypes*>::Defined&&(!QMetaTypeId2<UiKitSpeechTypes*>::IsBuiltIn)>::DefinedType)
    */

int qRegisterNormalizedMetaType<UiKitSpeechTypes*>(QByteArray *param_1,int param_2)

{
  bool bVar1;
  int iVar2;
  char *__s;
  size_t sVar3;
  uint uVar4;
  int iVar5;
  uint uVar6;
  QArrayData *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  if (param_2 == 0) {
    DataMemoryBarrier(0xf);
    iVar2 = QMetaTypeIdQObject<UiKitSpeechTypes*,8>::qt_metatype_id()::metatype_id;
    if (QMetaTypeIdQObject<UiKitSpeechTypes*,8>::qt_metatype_id()::metatype_id == 0) {
      __s = (char *)QMetaObject::className();
      local_30 = (QArrayData *)&QArrayData::shared_null;
      sVar3 = strlen(__s);
      uVar6 = sVar3 + 1;
      if ((QArrayData::shared_null < 2) &&
         (sVar3 = sVar3 + 2, sVar3 <= (QQuickImageProvider::requestPixmap & 0x7fffffff))) {
        QQuickImageProvider::requestPixmap = QQuickImageProvider::requestPixmap | 0x80000000;
      }
      else {
        uVar4 = QObject::typeinfo;
        if (QObject::typeinfo <= uVar6) {
          uVar4 = uVar6;
        }
        QByteArray::reallocData(&local_30,uVar4 + 1);
      }
      QByteArray::append((char *)&local_30);
      QByteArray::append((char)sVar3);
      iVar2 = qRegisterNormalizedMetaType<UiKitSpeechTypes*>(sVar3,0xffffffff,1);
      DataMemoryBarrier(0xf);
      QMetaTypeIdQObject<UiKitSpeechTypes*,8>::qt_metatype_id()::metatype_id = iVar2;
      if (*(int *)local_30 == 0) {
LAB_00029278:
        QArrayData::deallocate(local_30,1,4);
      }
      else if (*(int *)local_30 != -1) {
        do {
          iVar5 = *(int *)local_30;
          bVar1 = (bool)hasExclusiveAccess(local_30);
        } while (!bVar1);
        *(int *)local_30 = iVar5 + -1;
        if (iVar5 + -1 == 0) goto LAB_00029278;
      }
    }
    if (iVar2 != -1) {
      iVar2 = QMetaType::registerNormalizedTypedef(param_1,iVar2);
      goto LAB_000291a4;
    }
  }
  iVar2 = QMetaType::registerNormalizedType
                    (param_1,QtMetaTypePrivate::QMetaTypeFunctionHelper<UiKitSpeechTypes*,true>::
                             Destruct,
                     QtMetaTypePrivate::QMetaTypeFunctionHelper<UiKitSpeechTypes*,true>::Construct,4
                    );
LAB_000291a4:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return iVar2;
}



//==== qmlRegisterUncreatableType<UiKitSpeechTypes> @ 00029314 size=896

/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x00029458 */
/* WARNING: Restarted to delay deadcode elimination for space: register */
/* int qmlRegisterUncreatableType<UiKitSpeechTypes>(char const*, int, int, char const*, QString
   const&) */

int qmlRegisterUncreatableType<UiKitSpeechTypes>
              (char *param_1,int param_2,int param_3,char *param_4,QString *param_5)

{
  bool bVar1;
  char *pcVar2;
  size_t __n;
  int iVar3;
  size_t __size;
  int iVar4;
  QArrayData *local_118;
  QArrayData *local_114;
  undefined1 auStack_110 [4];
  int local_10c;
  undefined4 local_108;
  QArrayData *local_fc;
  char *local_f8;
  int local_f4;
  int local_f0;
  char *local_ec;
  undefined **local_e8;
  undefined4 local_e4;
  undefined4 local_e0;
  undefined4 local_dc;
  undefined4 local_d8;
  undefined4 local_d4;
  size_t local_c0;
  size_t local_bc;
  char *local_b8;
  char acStack_b0 [48];
  size_t local_80;
  size_t local_7c;
  char *local_78;
  char acStack_70 [68];
  int local_2c;
  
  local_2c = __stack_chk_guard;
  pcVar2 = (char *)QMetaObject::className();
  __n = strlen(pcVar2);
  local_c0 = __n + 2;
  local_bc = local_c0;
  if ((int)local_c0 < 0x31) {
    local_b8 = acStack_b0;
    local_c0 = 0x30;
  }
  else {
    local_b8 = malloc(local_c0);
    if (local_b8 == (char *)0x0) {
      qBadAlloc();
      local_c0 = local_bc;
    }
  }
  memcpy(local_b8,pcVar2,__n);
  __size = __n + 0x13;
  local_b8[__n] = '*';
  local_b8[__n + 1] = '\0';
  local_7c = __size;
  if ((int)__size < 0x41) {
    local_78 = acStack_70;
    local_80 = 0x40;
  }
  else {
    local_78 = malloc(__size);
    local_80 = __size;
    if (local_78 == (char *)0x0) {
      qBadAlloc();
      local_80 = local_7c;
    }
  }
  memcpy(local_78,"QQmlListProperty<",0x11);
  memcpy(local_78 + 0x11,pcVar2,__n);
  pcVar2 = local_78 + __n;
  pcVar2[0x11] = '>';
  local_78[__n + 0x12] = '\0';
  memset(auStack_110,0,0x50);
  local_e8 = &UiKitSpeechTypes::staticMetaObject;
  QByteArray::QByteArray((QByteArray *)&local_118,local_b8,-1);
  local_10c = qRegisterNormalizedMetaType<UiKitSpeechTypes*>(pcVar2,0,1);
  if (*(int *)local_118 == 0) {
LAB_00029470:
    QArrayData::deallocate(local_118,1,4);
  }
  else if (*(int *)local_118 != -1) {
    do {
      iVar3 = *(int *)local_118;
      bVar1 = (bool)hasExclusiveAccess(local_118);
    } while (!bVar1);
    *(int *)local_118 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00029470;
  }
  QByteArray::QByteArray((QByteArray *)&local_114,local_78,-1);
  local_108 = QMetaType::registerNormalizedType
                        ((QByteArray *)&local_114,
                         QtMetaTypePrivate::
                         QMetaTypeFunctionHelper<QQmlListProperty<UiKitSpeechTypes>,true>::Destruct,
                         QtMetaTypePrivate::
                         QMetaTypeFunctionHelper<QQmlListProperty<UiKitSpeechTypes>,true>::Construct
                         ,0x20);
  if (*(int *)local_114 == 0) {
LAB_000294d4:
    QArrayData::deallocate(local_114,1,4);
  }
  else if (*(int *)local_114 != -1) {
    do {
      iVar3 = *(int *)local_114;
      bVar1 = (bool)hasExclusiveAccess(local_114);
    } while (!bVar1);
    *(int *)local_114 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000294d4;
  }
  local_fc = *(QArrayData **)param_5;
  if (1 < *(int *)local_fc + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(local_fc);
    } while (!bVar1);
    *(int *)local_fc = *(int *)local_fc + 1;
  }
  local_e4 = 0;
  local_e0 = 0;
  local_dc = 0xffffffff;
  local_d8 = 0xffffffff;
  local_d4 = 0xffffffff;
  local_f8 = param_1;
  local_f4 = param_2;
  local_f0 = param_3;
  local_ec = param_4;
  iVar3 = QQmlPrivate::qmlregister(0,auStack_110);
  if (*(int *)local_fc != 0) {
    if (*(int *)local_fc == -1) goto LAB_0002956c;
    do {
      iVar4 = *(int *)local_fc;
      bVar1 = (bool)hasExclusiveAccess(local_fc);
    } while (!bVar1);
    *(int *)local_fc = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0002956c;
  }
  QArrayData::deallocate(local_fc,2,4);
LAB_0002956c:
  if (local_78 != acStack_70) {
    free(local_78);
  }
  if (local_b8 != acStack_b0) {
    free(local_b8);
  }
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return iVar3;
}



//==== qRegisterNormalizedMetaType<DynamicImageSwitcher*> @ 00029700 size=432

/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x0002981c */
/* WARNING: Restarted to delay deadcode elimination for space: register */
/* int qRegisterNormalizedMetaType<DynamicImageSwitcher*>(QByteArray const&, DynamicImageSwitcher**,
   QtPrivate::MetaTypeDefinedHelper<DynamicImageSwitcher*,
   QMetaTypeId2<DynamicImageSwitcher*>::Defined&&(!QMetaTypeId2<DynamicImageSwitcher*>::IsBuiltIn)>::DefinedType)
    */

int qRegisterNormalizedMetaType<DynamicImageSwitcher*>(QByteArray *param_1,int param_2)

{
  bool bVar1;
  int iVar2;
  char *__s;
  size_t sVar3;
  uint uVar4;
  int iVar5;
  uint uVar6;
  QArrayData *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  if (param_2 == 0) {
    DataMemoryBarrier(0xf);
    iVar2 = QMetaTypeIdQObject<DynamicImageSwitcher*,8>::qt_metatype_id()::metatype_id;
    if (QMetaTypeIdQObject<DynamicImageSwitcher*,8>::qt_metatype_id()::metatype_id == 0) {
      __s = (char *)QMetaObject::className();
      local_30 = (QArrayData *)&QArrayData::shared_null;
      sVar3 = strlen(__s);
      uVar6 = sVar3 + 1;
      if ((QArrayData::shared_null < 2) &&
         (sVar3 = sVar3 + 2, sVar3 <= (QQuickImageProvider::requestPixmap & 0x7fffffff))) {
        QQuickImageProvider::requestPixmap = QQuickImageProvider::requestPixmap | 0x80000000;
      }
      else {
        uVar4 = QObject::typeinfo;
        if (QObject::typeinfo <= uVar6) {
          uVar4 = uVar6;
        }
        QByteArray::reallocData(&local_30,uVar4 + 1);
      }
      QByteArray::append((char *)&local_30);
      QByteArray::append((char)sVar3);
      iVar2 = qRegisterNormalizedMetaType<DynamicImageSwitcher*>(sVar3,0xffffffff,1);
      DataMemoryBarrier(0xf);
      QMetaTypeIdQObject<DynamicImageSwitcher*,8>::qt_metatype_id()::metatype_id = iVar2;
      if (*(int *)local_30 == 0) {
LAB_0002983c:
        QArrayData::deallocate(local_30,1,4);
      }
      else if (*(int *)local_30 != -1) {
        do {
          iVar5 = *(int *)local_30;
          bVar1 = (bool)hasExclusiveAccess(local_30);
        } while (!bVar1);
        *(int *)local_30 = iVar5 + -1;
        if (iVar5 + -1 == 0) goto LAB_0002983c;
      }
    }
    if (iVar2 != -1) {
      iVar2 = QMetaType::registerNormalizedTypedef(param_1,iVar2);
      goto LAB_00029768;
    }
  }
  iVar2 = QMetaType::registerNormalizedType
                    (param_1,QtMetaTypePrivate::QMetaTypeFunctionHelper<DynamicImageSwitcher*,true>
                             ::Destruct,
                     QtMetaTypePrivate::QMetaTypeFunctionHelper<DynamicImageSwitcher*,true>::
                     Construct,4);
LAB_00029768:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return iVar2;
}



//==== qRegisterNormalizedMetaType<SystemInfo*> @ 000298d8 size=432

/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x000299f4 */
/* WARNING: Restarted to delay deadcode elimination for space: register */
/* int qRegisterNormalizedMetaType<SystemInfo*>(QByteArray const&, SystemInfo**,
   QtPrivate::MetaTypeDefinedHelper<SystemInfo*,
   QMetaTypeId2<SystemInfo*>::Defined&&(!QMetaTypeId2<SystemInfo*>::IsBuiltIn)>::DefinedType) */

int qRegisterNormalizedMetaType<SystemInfo*>(QByteArray *param_1,int param_2)

{
  bool bVar1;
  int iVar2;
  char *__s;
  size_t sVar3;
  uint uVar4;
  int iVar5;
  uint uVar6;
  QArrayData *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  if (param_2 == 0) {
    DataMemoryBarrier(0xf);
    iVar2 = QMetaTypeIdQObject<SystemInfo*,8>::qt_metatype_id()::metatype_id;
    if (QMetaTypeIdQObject<SystemInfo*,8>::qt_metatype_id()::metatype_id == 0) {
      __s = (char *)QMetaObject::className();
      local_30 = (QArrayData *)&QArrayData::shared_null;
      sVar3 = strlen(__s);
      uVar6 = sVar3 + 1;
      if ((QArrayData::shared_null < 2) &&
         (sVar3 = sVar3 + 2, sVar3 <= (QQuickImageProvider::requestPixmap & 0x7fffffff))) {
        QQuickImageProvider::requestPixmap = QQuickImageProvider::requestPixmap | 0x80000000;
      }
      else {
        uVar4 = QObject::typeinfo;
        if (QObject::typeinfo <= uVar6) {
          uVar4 = uVar6;
        }
        QByteArray::reallocData(&local_30,uVar4 + 1);
      }
      QByteArray::append((char *)&local_30);
      QByteArray::append((char)sVar3);
      iVar2 = qRegisterNormalizedMetaType<SystemInfo*>(sVar3,0xffffffff,1);
      DataMemoryBarrier(0xf);
      QMetaTypeIdQObject<SystemInfo*,8>::qt_metatype_id()::metatype_id = iVar2;
      if (*(int *)local_30 == 0) {
LAB_00029a14:
        QArrayData::deallocate(local_30,1,4);
      }
      else if (*(int *)local_30 != -1) {
        do {
          iVar5 = *(int *)local_30;
          bVar1 = (bool)hasExclusiveAccess(local_30);
        } while (!bVar1);
        *(int *)local_30 = iVar5 + -1;
        if (iVar5 + -1 == 0) goto LAB_00029a14;
      }
    }
    if (iVar2 != -1) {
      iVar2 = QMetaType::registerNormalizedTypedef(param_1,iVar2);
      goto LAB_00029940;
    }
  }
  iVar2 = QMetaType::registerNormalizedType
                    (param_1,QtMetaTypePrivate::QMetaTypeFunctionHelper<SystemInfo*,true>::Destruct,
                     QtMetaTypePrivate::QMetaTypeFunctionHelper<SystemInfo*,true>::Construct,4);
LAB_00029940:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return iVar2;
}



//==== qRegisterNormalizedMetaType<VirtualKeyboardAdapter*> @ 00029ab0 size=432

/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x00029bcc */
/* WARNING: Restarted to delay deadcode elimination for space: register */
/* int qRegisterNormalizedMetaType<VirtualKeyboardAdapter*>(QByteArray const&,
   VirtualKeyboardAdapter**, QtPrivate::MetaTypeDefinedHelper<VirtualKeyboardAdapter*,
   QMetaTypeId2<VirtualKeyboardAdapter*>::Defined&&(!QMetaTypeId2<VirtualKeyboardAdapter*>::IsBuiltIn)>::DefinedType)
    */

int qRegisterNormalizedMetaType<VirtualKeyboardAdapter*>(QByteArray *param_1,int param_2)

{
  bool bVar1;
  int iVar2;
  char *__s;
  size_t sVar3;
  uint uVar4;
  int iVar5;
  uint uVar6;
  QArrayData *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  if (param_2 == 0) {
    DataMemoryBarrier(0xf);
    iVar2 = QMetaTypeIdQObject<VirtualKeyboardAdapter*,8>::qt_metatype_id()::metatype_id;
    if (QMetaTypeIdQObject<VirtualKeyboardAdapter*,8>::qt_metatype_id()::metatype_id == 0) {
      __s = (char *)QMetaObject::className();
      local_30 = (QArrayData *)&QArrayData::shared_null;
      sVar3 = strlen(__s);
      uVar6 = sVar3 + 1;
      if ((QArrayData::shared_null < 2) &&
         (sVar3 = sVar3 + 2, sVar3 <= (QQuickImageProvider::requestPixmap & 0x7fffffff))) {
        QQuickImageProvider::requestPixmap = QQuickImageProvider::requestPixmap | 0x80000000;
      }
      else {
        uVar4 = QObject::typeinfo;
        if (QObject::typeinfo <= uVar6) {
          uVar4 = uVar6;
        }
        QByteArray::reallocData(&local_30,uVar4 + 1);
      }
      QByteArray::append((char *)&local_30);
      QByteArray::append((char)sVar3);
      iVar2 = qRegisterNormalizedMetaType<VirtualKeyboardAdapter*>(sVar3,0xffffffff,1);
      DataMemoryBarrier(0xf);
      QMetaTypeIdQObject<VirtualKeyboardAdapter*,8>::qt_metatype_id()::metatype_id = iVar2;
      if (*(int *)local_30 == 0) {
LAB_00029bec:
        QArrayData::deallocate(local_30,1,4);
      }
      else if (*(int *)local_30 != -1) {
        do {
          iVar5 = *(int *)local_30;
          bVar1 = (bool)hasExclusiveAccess(local_30);
        } while (!bVar1);
        *(int *)local_30 = iVar5 + -1;
        if (iVar5 + -1 == 0) goto LAB_00029bec;
      }
    }
    if (iVar2 != -1) {
      iVar2 = QMetaType::registerNormalizedTypedef(param_1,iVar2);
      goto LAB_00029b18;
    }
  }
  iVar2 = QMetaType::registerNormalizedType
                    (param_1,QtMetaTypePrivate::
                             QMetaTypeFunctionHelper<VirtualKeyboardAdapter*,true>::Destruct,
                     QtMetaTypePrivate::QMetaTypeFunctionHelper<VirtualKeyboardAdapter*,true>::
                     Construct,4);
LAB_00029b18:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return iVar2;
}



//==== qRegisterNormalizedMetaType<SpeechHapticInteraction*> @ 00029c88 size=432

/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x00029da4 */
/* WARNING: Restarted to delay deadcode elimination for space: register */
/* int qRegisterNormalizedMetaType<SpeechHapticInteraction*>(QByteArray const&,
   SpeechHapticInteraction**, QtPrivate::MetaTypeDefinedHelper<SpeechHapticInteraction*,
   QMetaTypeId2<SpeechHapticInteraction*>::Defined&&(!QMetaTypeId2<SpeechHapticInteraction*>::IsBuiltIn)>::DefinedType)
    */

int qRegisterNormalizedMetaType<SpeechHapticInteraction*>(QByteArray *param_1,int param_2)

{
  bool bVar1;
  int iVar2;
  char *__s;
  size_t sVar3;
  uint uVar4;
  int iVar5;
  uint uVar6;
  QArrayData *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  if (param_2 == 0) {
    DataMemoryBarrier(0xf);
    iVar2 = QMetaTypeIdQObject<SpeechHapticInteraction*,8>::qt_metatype_id()::metatype_id;
    if (QMetaTypeIdQObject<SpeechHapticInteraction*,8>::qt_metatype_id()::metatype_id == 0) {
      __s = (char *)QMetaObject::className();
      local_30 = (QArrayData *)&QArrayData::shared_null;
      sVar3 = strlen(__s);
      uVar6 = sVar3 + 1;
      if ((QArrayData::shared_null < 2) &&
         (sVar3 = sVar3 + 2, sVar3 <= (QQuickImageProvider::requestPixmap & 0x7fffffff))) {
        QQuickImageProvider::requestPixmap = QQuickImageProvider::requestPixmap | 0x80000000;
      }
      else {
        uVar4 = QObject::typeinfo;
        if (QObject::typeinfo <= uVar6) {
          uVar4 = uVar6;
        }
        QByteArray::reallocData(&local_30,uVar4 + 1);
      }
      QByteArray::append((char *)&local_30);
      QByteArray::append((char)sVar3);
      iVar2 = qRegisterNormalizedMetaType<SpeechHapticInteraction*>(sVar3,0xffffffff,1);
      DataMemoryBarrier(0xf);
      QMetaTypeIdQObject<SpeechHapticInteraction*,8>::qt_metatype_id()::metatype_id = iVar2;
      if (*(int *)local_30 == 0) {
LAB_00029dc4:
        QArrayData::deallocate(local_30,1,4);
      }
      else if (*(int *)local_30 != -1) {
        do {
          iVar5 = *(int *)local_30;
          bVar1 = (bool)hasExclusiveAccess(local_30);
        } while (!bVar1);
        *(int *)local_30 = iVar5 + -1;
        if (iVar5 + -1 == 0) goto LAB_00029dc4;
      }
    }
    if (iVar2 != -1) {
      iVar2 = QMetaType::registerNormalizedTypedef(param_1,iVar2);
      goto LAB_00029cf0;
    }
  }
  iVar2 = QMetaType::registerNormalizedType
                    (param_1,QtMetaTypePrivate::
                             QMetaTypeFunctionHelper<SpeechHapticInteraction*,true>::Destruct,
                     QtMetaTypePrivate::QMetaTypeFunctionHelper<SpeechHapticInteraction*,true>::
                     Construct,4);
LAB_00029cf0:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return iVar2;
}



//==== qRegisterNormalizedMetaType<LanguageConstants*> @ 00029e60 size=432

/* WARNING: Heritage AFTER dead removal. Example location: r0 : 0x00029f7c */
/* WARNING: Restarted to delay deadcode elimination for space: register */
/* int qRegisterNormalizedMetaType<LanguageConstants*>(QByteArray const&, LanguageConstants**,
   QtPrivate::MetaTypeDefinedHelper<LanguageConstants*,
   QMetaTypeId2<LanguageConstants*>::Defined&&(!QMetaTypeId2<LanguageConstants*>::IsBuiltIn)>::DefinedType)
    */

int qRegisterNormalizedMetaType<LanguageConstants*>(QByteArray *param_1,int param_2)

{
  bool bVar1;
  int iVar2;
  char *__s;
  size_t sVar3;
  uint uVar4;
  int iVar5;
  uint uVar6;
  QArrayData *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  if (param_2 == 0) {
    DataMemoryBarrier(0xf);
    iVar2 = QMetaTypeIdQObject<LanguageConstants*,8>::qt_metatype_id()::metatype_id;
    if (QMetaTypeIdQObject<LanguageConstants*,8>::qt_metatype_id()::metatype_id == 0) {
      __s = (char *)QMetaObject::className();
      local_30 = (QArrayData *)&QArrayData::shared_null;
      sVar3 = strlen(__s);
      uVar6 = sVar3 + 1;
      if ((QArrayData::shared_null < 2) &&
         (sVar3 = sVar3 + 2, sVar3 <= (QQuickImageProvider::requestPixmap & 0x7fffffff))) {
        QQuickImageProvider::requestPixmap = QQuickImageProvider::requestPixmap | 0x80000000;
      }
      else {
        uVar4 = QObject::typeinfo;
        if (QObject::typeinfo <= uVar6) {
          uVar4 = uVar6;
        }
        QByteArray::reallocData(&local_30,uVar4 + 1);
      }
      QByteArray::append((char *)&local_30);
      QByteArray::append((char)sVar3);
      iVar2 = qRegisterNormalizedMetaType<LanguageConstants*>(sVar3,0xffffffff,1);
      DataMemoryBarrier(0xf);
      QMetaTypeIdQObject<LanguageConstants*,8>::qt_metatype_id()::metatype_id = iVar2;
      if (*(int *)local_30 == 0) {
LAB_00029f9c:
        QArrayData::deallocate(local_30,1,4);
      }
      else if (*(int *)local_30 != -1) {
        do {
          iVar5 = *(int *)local_30;
          bVar1 = (bool)hasExclusiveAccess(local_30);
        } while (!bVar1);
        *(int *)local_30 = iVar5 + -1;
        if (iVar5 + -1 == 0) goto LAB_00029f9c;
      }
    }
    if (iVar2 != -1) {
      iVar2 = QMetaType::registerNormalizedTypedef(param_1,iVar2);
      goto LAB_00029ec8;
    }
  }
  iVar2 = QMetaType::registerNormalizedType
                    (param_1,QtMetaTypePrivate::QMetaTypeFunctionHelper<LanguageConstants*,true>::
                             Destruct,
                     QtMetaTypePrivate::QMetaTypeFunctionHelper<LanguageConstants*,true>::Construct,
                     4);
LAB_00029ec8:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return iVar2;
}



//==== detach_helper_grow @ 0002a038 size=920

/* QList<ImageProviderData>::detach_helper_grow(int, int) */

void __thiscall
QList<ImageProviderData>::detach_helper_grow(QList<ImageProviderData> *this,int param_1,int param_2)

{
  bool bVar1;
  Data *pDVar2;
  undefined4 *puVar3;
  QArrayData *pQVar4;
  int iVar5;
  undefined4 *puVar6;
  int iVar7;
  undefined4 *puVar8;
  undefined4 *puVar9;
  undefined4 *puVar10;
  int iVar11;
  Data *pDVar12;
  int *piVar13;
  int local_34 [2];
  int local_2c;
  
  local_2c = __stack_chk_guard;
  iVar11 = *(int *)this + (*(int *)(*(int *)this + 8) + 4) * 4;
  local_34[0] = param_1;
  pDVar2 = (Data *)QListData::detach_grow((int *)this,(int)local_34);
  iVar7 = *(int *)this;
  iVar5 = local_34[0] * 4;
  puVar10 = (undefined4 *)(iVar7 + (*(int *)(iVar7 + 8) + 4) * 4);
  puVar9 = puVar10 + local_34[0];
  if (puVar10 != puVar9) {
    puVar8 = (undefined4 *)(iVar11 + -4);
    do {
      puVar3 = operator_new(0x10);
      puVar8 = puVar8 + 1;
      puVar6 = (undefined4 *)*puVar8;
      piVar13 = (int *)*puVar6;
      iVar5 = *piVar13;
      *puVar3 = piVar13;
      if (1 < iVar5 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(piVar13);
        } while (!bVar1);
        *piVar13 = *piVar13 + 1;
      }
      piVar13 = (int *)puVar6[1];
      iVar5 = *piVar13;
      puVar3[1] = piVar13;
      if (1 < iVar5 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(piVar13);
        } while (!bVar1);
        *piVar13 = *piVar13 + 1;
      }
      piVar13 = (int *)puVar6[2];
      iVar5 = *piVar13;
      puVar3[2] = piVar13;
      if (1 < iVar5 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(piVar13);
        } while (!bVar1);
        *piVar13 = *piVar13 + 1;
      }
      *(undefined1 *)(puVar3 + 3) = *(undefined1 *)(puVar6 + 3);
      puVar6 = puVar10 + 1;
      *puVar10 = puVar3;
      puVar10 = puVar6;
    } while (puVar9 != puVar6);
    iVar7 = *(int *)this;
    iVar5 = local_34[0] << 2;
    puVar10 = (undefined4 *)(iVar7 + (*(int *)(iVar7 + 8) + 4) * 4);
  }
  puVar9 = (undefined4 *)(iVar7 + (*(int *)(iVar7 + 0xc) + 4) * 4);
  if (puVar10 + local_34[0] + param_2 != puVar9) {
    puVar8 = (undefined4 *)(iVar11 + iVar5 + -4);
    puVar10 = puVar10 + local_34[0] + param_2;
    do {
      puVar3 = operator_new(0x10);
      puVar8 = puVar8 + 1;
      puVar6 = (undefined4 *)*puVar8;
      piVar13 = (int *)*puVar6;
      iVar5 = *piVar13;
      *puVar3 = piVar13;
      if (1 < iVar5 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(piVar13);
        } while (!bVar1);
        *piVar13 = *piVar13 + 1;
      }
      piVar13 = (int *)puVar6[1];
      iVar5 = *piVar13;
      puVar3[1] = piVar13;
      if (1 < iVar5 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(piVar13);
        } while (!bVar1);
        *piVar13 = *piVar13 + 1;
      }
      piVar13 = (int *)puVar6[2];
      iVar5 = *piVar13;
      puVar3[2] = piVar13;
      if (1 < iVar5 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(piVar13);
        } while (!bVar1);
        *piVar13 = *piVar13 + 1;
      }
      *(undefined1 *)(puVar3 + 3) = *(undefined1 *)(puVar6 + 3);
      puVar6 = puVar10 + 1;
      *puVar10 = puVar3;
      puVar10 = puVar6;
    } while (puVar9 != puVar6);
  }
  if (*(int *)pDVar2 != 0) {
    if (*(int *)pDVar2 == -1) goto LAB_0002a274;
    do {
      iVar5 = *(int *)pDVar2;
      bVar1 = (bool)hasExclusiveAccess(pDVar2);
    } while (!bVar1);
    *(int *)pDVar2 = iVar5 + -1;
    if (iVar5 + -1 != 0) goto LAB_0002a274;
  }
  iVar5 = *(int *)(pDVar2 + 8);
  for (pDVar12 = pDVar2 + (*(int *)(pDVar2 + 0xc) + 4) * 4; pDVar2 + (iVar5 + 4) * 4 != pDVar12;
      pDVar12 = pDVar12 + -4) {
    puVar10 = *(undefined4 **)(pDVar12 + -4);
    if (puVar10 != (undefined4 *)0x0) {
      pQVar4 = (QArrayData *)puVar10[2];
      if (*(int *)pQVar4 == 0) {
LAB_0002a2d0:
        QArrayData::deallocate(pQVar4,2,4);
      }
      else if (*(int *)pQVar4 != -1) {
        do {
          iVar7 = *(int *)pQVar4;
          bVar1 = (bool)hasExclusiveAccess(pQVar4);
        } while (!bVar1);
        *(int *)pQVar4 = iVar7 + -1;
        if (iVar7 + -1 == 0) {
          pQVar4 = (QArrayData *)puVar10[2];
          goto LAB_0002a2d0;
        }
      }
      pQVar4 = (QArrayData *)puVar10[1];
      if (*(int *)pQVar4 == 0) {
LAB_0002a2ec:
        QArrayData::deallocate(pQVar4,2,4);
      }
      else if (*(int *)pQVar4 != -1) {
        do {
          iVar7 = *(int *)pQVar4;
          bVar1 = (bool)hasExclusiveAccess(pQVar4);
        } while (!bVar1);
        *(int *)pQVar4 = iVar7 + -1;
        if (iVar7 + -1 == 0) {
          pQVar4 = (QArrayData *)puVar10[1];
          goto LAB_0002a2ec;
        }
      }
      pQVar4 = (QArrayData *)*puVar10;
      if (*(int *)pQVar4 == 0) {
LAB_0002a308:
        QArrayData::deallocate(pQVar4,2,4);
      }
      else if (*(int *)pQVar4 != -1) {
        do {
          iVar7 = *(int *)pQVar4;
          bVar1 = (bool)hasExclusiveAccess(pQVar4);
        } while (!bVar1);
        *(int *)pQVar4 = iVar7 + -1;
        if (iVar7 + -1 == 0) {
          pQVar4 = (QArrayData *)*puVar10;
          goto LAB_0002a308;
        }
      }
      operator_delete(puVar10);
    }
  }
  QListData::dispose(pDVar2);
LAB_0002a274:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(*(int *)this + (*(int *)(*(int *)this + 8) + 4) * 4 + local_34[0] * 4);
  }
  return;
}



//==== append @ 0002a5b4 size=276

/* QList<ImageProviderData>::append(ImageProviderData const&) */

void __thiscall
QList<ImageProviderData>::append(QList<ImageProviderData> *this,ImageProviderData *param_1)

{
  bool bVar1;
  int iVar2;
  undefined4 *puVar3;
  undefined4 *puVar4;
  int iVar5;
  int *piVar6;
  
  iVar2 = __stack_chk_guard;
  if (**(uint **)this < 2) {
    puVar3 = (undefined4 *)QListData::append();
    puVar4 = operator_new(0x10);
  }
  else {
    puVar3 = (undefined4 *)detach_helper_grow(this,0x7fffffff,1);
    puVar4 = operator_new(0x10);
  }
  piVar6 = *(int **)param_1;
  iVar5 = *piVar6;
  *puVar4 = piVar6;
  if (1 < iVar5 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(piVar6);
    } while (!bVar1);
    *piVar6 = *piVar6 + 1;
  }
  piVar6 = *(int **)(param_1 + 4);
  iVar5 = *piVar6;
  puVar4[1] = piVar6;
  if (1 < iVar5 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(piVar6);
    } while (!bVar1);
    *piVar6 = *piVar6 + 1;
  }
  piVar6 = *(int **)(param_1 + 8);
  iVar5 = *piVar6;
  puVar4[2] = piVar6;
  if (1 < iVar5 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(piVar6);
    } while (!bVar1);
    *piVar6 = *piVar6 + 1;
  }
  *(ImageProviderData *)(puVar4 + 3) = param_1[0xc];
  *puVar3 = puVar4;
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== detach_helper @ 0002a710 size=388

/* QList<QString>::detach_helper(int) */

void QList<QString>::detach_helper(int param_1)

{
  bool bVar1;
  undefined4 *puVar2;
  int iVar3;
  Data *pDVar4;
  int iVar5;
  undefined4 *puVar6;
  int iVar7;
  int *piVar8;
  int iVar9;
  Data *pDVar10;
  int iVar11;
  
  iVar3 = __stack_chk_guard;
  iVar7 = *(int *)param_1;
  iVar11 = *(int *)(iVar7 + 8);
  pDVar4 = (Data *)QListData::detach(param_1);
  iVar5 = *(int *)param_1;
  iVar9 = *(int *)(iVar5 + 0xc);
  puVar2 = (undefined4 *)(iVar7 + (iVar11 + 4) * 4);
  for (puVar6 = (undefined4 *)(iVar5 + (*(int *)(iVar5 + 8) + 4) * 4);
      puVar6 != (undefined4 *)(iVar5 + (iVar9 + 4) * 4); puVar6 = puVar6 + 1) {
    if (puVar6 != (undefined4 *)0x0) {
      piVar8 = (int *)*puVar2;
      iVar7 = *piVar8;
      *puVar6 = piVar8;
      if (1 < iVar7 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(piVar8);
        } while (!bVar1);
        *piVar8 = *piVar8 + 1;
      }
    }
    puVar2 = puVar2 + 1;
  }
  if (*(int *)pDVar4 == 0) {
LAB_0002a7c4:
    iVar5 = *(int *)(pDVar4 + 8);
    pDVar10 = pDVar4 + (*(int *)(pDVar4 + 0xc) + 4) * 4;
joined_r0x0002a7e0:
    if (pDVar4 + (iVar5 + 4) * 4 != pDVar10) {
      pDVar10 = pDVar10 + -4;
      piVar8 = *(int **)pDVar10;
      if (*piVar8 != 0) goto LAB_0002a804;
      goto LAB_0002a828;
    }
    if (iVar3 == __stack_chk_guard) {
      QListData::dispose(pDVar4);
      return;
    }
  }
  else {
    if (*(int *)pDVar4 != -1) {
      do {
        iVar5 = *(int *)pDVar4;
        bVar1 = (bool)hasExclusiveAccess(pDVar4);
      } while (!bVar1);
      *(int *)pDVar4 = iVar5 + -1;
      if (iVar5 + -1 == 0) goto LAB_0002a7c4;
    }
    if (iVar3 == __stack_chk_guard) {
      return;
    }
  }
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail();
LAB_0002a804:
  if (*piVar8 != -1) {
    do {
      iVar7 = *piVar8;
      bVar1 = (bool)hasExclusiveAccess(piVar8);
    } while (!bVar1);
    *piVar8 = iVar7 + -1;
    if (iVar7 + -1 == 0) {
LAB_0002a828:
      QArrayData::deallocate(*(QArrayData **)pDVar10,2,4);
    }
  }
  goto joined_r0x0002a7e0;
}



//==== destroySubTree @ 0002a89c size=168

/* QMapNode<QString, int>::destroySubTree() */

void __thiscall QMapNode<QString,int>::destroySubTree(QMapNode<QString,int> *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  do {
    pQVar3 = *(QArrayData **)(this + 0xc);
    if (*(int *)pQVar3 == 0) {
LAB_0002a8c4:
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
        goto LAB_0002a8c4;
      }
    }
    if (*(QMapNode<QString,int> **)(this + 4) != (QMapNode<QString,int> *)0x0) {
      destroySubTree(*(QMapNode<QString,int> **)(this + 4));
    }
    this = *(QMapNode<QString,int> **)(this + 8);
    if (this == (QMapNode<QString,int> *)0x0) {
      if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
        __stack_chk_fail();
      }
      return;
    }
  } while( true );
}



//==== copy @ 0002a94c size=280

/* QMapNode<QString, int>::copy(QMapData<QString, int>*) const */

void __thiscall QMapNode<QString,int>::copy(QMapNode<QString,int> *this,QMapData *param_1)

{
  bool bVar1;
  int iVar2;
  uint *puVar3;
  int iVar4;
  QMapNode<QString,int> *this_00;
  uint *puVar5;
  int *piVar6;
  uint uVar7;
  
  iVar2 = __stack_chk_guard;
  puVar3 = (uint *)QMapDataBase::createNode((int)param_1,0x14,(QMapNodeBase *)0x4,false);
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
  this_00 = *(QMapNode<QString,int> **)(this + 4);
  if (puVar3 != (uint *)0xfffffff0) {
    puVar3[4] = *(uint *)(this + 0x10);
  }
  if ((*(uint *)this & 1) == 0) {
    uVar7 = *puVar3 & 0xfffffffe;
  }
  else {
    uVar7 = *puVar3 | 1;
  }
  *puVar3 = uVar7;
  if (this_00 == (QMapNode<QString,int> *)0x0) {
    puVar3[1] = 0;
  }
  else {
    puVar5 = (uint *)copy(this_00,param_1);
    uVar7 = *puVar5;
    puVar3[1] = (uint)puVar5;
    *puVar5 = (uint)puVar3 | uVar7 & 3;
  }
  if (*(QMapNode<QString,int> **)(this + 8) == (QMapNode<QString,int> *)0x0) {
    puVar3[2] = 0;
  }
  else {
    puVar5 = (uint *)copy(*(QMapNode<QString,int> **)(this + 8),param_1);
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



//==== detach_helper @ 0002aa6c size=244

/* QMap<QString, int>::detach_helper() */

void __thiscall QMap<QString,int>::detach_helper(QMap<QString,int> *this)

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
  if (*(QMapNode<QString,int> **)(pQVar7 + 0xc) != (QMapNode<QString,int> *)0x0) {
    puVar4 = (uint *)QMapNode<QString,int>::copy(*(QMapNode<QString,int> **)(pQVar7 + 0xc),pQVar3);
    pQVar7 = *(QMapNodeBase **)this;
    uVar6 = *puVar4;
    *(uint **)(pQVar3 + 0xc) = puVar4;
    *puVar4 = uVar6 & 3 | (uint)(pQVar3 + 8);
  }
  if (*(int *)pQVar7 != 0) {
    if (*(int *)pQVar7 == -1) goto LAB_0002ab00;
    do {
      iVar5 = *(int *)pQVar7;
      bVar1 = (bool)hasExclusiveAccess(pQVar7);
    } while (!bVar1);
    *(int *)pQVar7 = iVar5 + -1;
    if (iVar5 + -1 != 0) goto LAB_0002ab00;
    pQVar7 = *(QMapNodeBase **)this;
  }
  if (*(QMapNode<QString,int> **)(pQVar7 + 0xc) != (QMapNode<QString,int> *)0x0) {
    QMapNode<QString,int>::destroySubTree(*(QMapNode<QString,int> **)(pQVar7 + 0xc));
    QMapDataBase::freeTree(pQVar7,*(int *)(pQVar7 + 0xc));
  }
  QMapDataBase::freeData((QMapDataBase *)pQVar7);
LAB_0002ab00:
  *(QMapData **)this = pQVar3;
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  QMapDataBase::recalcMostLeftNode();
  return;
}



//==== ~SpeechHapticInteraction @ 0002ab5c size=144

/* SpeechHapticInteraction::~SpeechHapticInteraction() */

void __thiscall SpeechHapticInteraction::~SpeechHapticInteraction(SpeechHapticInteraction *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_0004a1c8;
  QObject::disconnect(*(QObject **)(this + 8),(char *)0x0,(QObject *)0x0,(char *)0x0);
  if (*(int **)(this + 8) != (int *)0x0) {
    (**(code **)(**(int **)(this + 8) + 0x10))();
  }
  *(undefined4 *)(this + 8) = 0;
  QObject::~QObject((QObject *)this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~SpeechHapticInteraction @ 0002abf8 size=80

/* SpeechHapticInteraction::~SpeechHapticInteraction() */

void __thiscall SpeechHapticInteraction::~SpeechHapticInteraction(SpeechHapticInteraction *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  ~SpeechHapticInteraction(this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== SpeechHapticInteraction @ 0002ac50 size=460

/* SpeechHapticInteraction::SpeechHapticInteraction(QObject*) */

void __thiscall
SpeechHapticInteraction::SpeechHapticInteraction(SpeechHapticInteraction *this,QObject *param_1)

{
  bool bVar1;
  QTextStream *this_00;
  SpeechHapticInteractionPriv *this_01;
  undefined4 *puVar2;
  int iVar3;
  undefined4 uVar4;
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
  
  local_2c = __stack_chk_guard;
  QObject::QObject((QObject *)this,param_1);
  *(undefined ***)this = &PTR_metaObject_0004a1c8;
  this_01 = operator_new(0x20);
  SpeechHapticInteractionPriv::SpeechHapticInteractionPriv(this_01,(QObject *)this);
  *(SpeechHapticInteractionPriv **)(this + 8) = this_01;
  local_30 = s_default_0003b624;
  local_40 = (code *)0x2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  this_00 = local_54;
  QString::fromUtf8_helper((char *)&local_4c,0x3bbc0);
  QTextStream::operator<<(this_00,(QString *)&local_4c);
  if (*(int *)local_4c != 0) {
    if (*(int *)local_4c == -1) goto LAB_0002ad1c;
    do {
      iVar3 = *(int *)local_4c;
      bVar1 = (bool)hasExclusiveAccess(local_4c);
    } while (!bVar1);
    *(int *)local_4c = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_0002ad1c;
  }
  QArrayData::deallocate(local_4c,2,4);
LAB_0002ad1c:
  if (local_54[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_54,' ');
  }
  QDebug::~QDebug((QDebug *)&local_54);
  uVar4 = *(undefined4 *)(this + 8);
  local_48 = SpeechHapticInteractionPriv::sgnCloseScreen;
  local_44 = 0;
  local_40 = sgnCloseScreen;
  local_3c = 0;
  puVar2 = operator_new(0x10);
  *puVar2 = 1;
  puVar2[2] = local_40;
  puVar2[1] = QtPrivate::
              QSlotObject<void(SpeechHapticInteraction::*)(UiKitSpeechTypes::HMIDomain,UiKitSpeechTypes::ScreenTypes),QtPrivate::List<UiKitSpeechTypes::HMIDomain,UiKitSpeechTypes::ScreenTypes>,void>
              ::impl;
  puVar2[3] = local_3c;
  QObject::connectImpl
            (aCStack_50,uVar4,&local_48,this,&local_40,puVar2,0,0,
             &SpeechHapticInteractionPriv::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_50);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== instance @ 0002ae70 size=116

/* SpeechHapticInteraction::instance(QQmlEngine*, QJSEngine*) */

void SpeechHapticInteraction::instance(QQmlEngine *param_1,QJSEngine *param_2)

{
  int iVar1;
  SpeechHapticInteraction *this;
  
  iVar1 = __stack_chk_guard;
  if (m_instance == (SpeechHapticInteraction *)0x0) {
    this = operator_new(0xc);
    SpeechHapticInteraction(this,(QObject *)0x0);
    m_instance = this;
  }
  else {
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(m_instance);
  }
  return;
}



//==== instance @ 0002aefc size=72

/* WARNING: Removing unreachable block (ram,0x0002af40) */
/* SpeechHapticInteraction::instance() */

void SpeechHapticInteraction::instance(void)

{
  return;
}



//==== sltListLineSelected @ 0002af50 size=112

/* WARNING: Removing unreachable block (ram,0x0002afb0) */
/* SpeechHapticInteraction::sltListLineSelected(UiKitSpeechTypes::ScreenTypes, int) */

void __thiscall
SpeechHapticInteraction::sltListLineSelected
          (SpeechHapticInteraction *this,undefined4 param_2,int param_3)

{
  QTextStream QVar1;
  bool bVar2;
  QTextStream *this_00;
  int iVar3;
  int iVar4;
  QTextStream *pQStack_48;
  QArrayData *pQStack_44;
  undefined4 uStack_40;
  undefined4 uStack_3c;
  undefined4 uStack_38;
  undefined4 uStack_34;
  char *pcStack_30;
  int iStack_2c;
  
  iVar3 = *(int *)(this + 8);
  if (iVar3 == 0) {
    return;
  }
  iStack_2c = __stack_chk_guard;
  if (*(int *)(iVar3 + 0x14) == 0) goto LAB_00033e84;
  pcStack_30 = s_default_0003b624;
  uStack_40 = 2;
  uStack_3c = 0;
  uStack_38 = 0;
  uStack_34 = 0;
  QMessageLogger::debug();
  this_00 = pQStack_48;
  QString::fromUtf8_helper((char *)&pQStack_44,0x3cb14);
  QTextStream::operator<<(this_00,(QString *)&pQStack_44);
  if (*(int *)pQStack_44 == 0) {
LAB_00033ea0:
    QArrayData::deallocate(pQStack_44,2,4);
    QVar1 = pQStack_48[0x14];
  }
  else {
    if (*(int *)pQStack_44 != -1) {
      do {
        iVar4 = *(int *)pQStack_44;
        bVar2 = (bool)hasExclusiveAccess(pQStack_44);
      } while (!bVar2);
      *(int *)pQStack_44 = iVar4 + -1;
      if (iVar4 + -1 == 0) goto LAB_00033ea0;
    }
    QVar1 = pQStack_48[0x14];
  }
  if (QVar1 != (QTextStream)0x0) {
    QTextStream::operator<<(pQStack_48,' ');
  }
  QTextStream::operator<<(pQStack_48,param_3);
  if (pQStack_48[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(pQStack_48,' ');
  }
  QDebug::~QDebug((QDebug *)&pQStack_48);
  uStack_40 = param_2;
  (**(code **)(**(int **)(iVar3 + 0x14) + 0x30))
            (*(int **)(iVar3 + 0x14),iVar3 + 0x18,&uStack_40,param_3);
LAB_00033e84:
  if (iStack_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sltListScrolled @ 0002afbc size=112

/* WARNING: Removing unreachable block (ram,0x0002b01c) */
/* SpeechHapticInteraction::sltListScrolled(UiKitSpeechTypes::ScreenTypes, int) */

void __thiscall
SpeechHapticInteraction::sltListScrolled
          (SpeechHapticInteraction *this,undefined4 param_2,int param_3)

{
  QTextStream QVar1;
  bool bVar2;
  QTextStream *this_00;
  int iVar3;
  int iVar4;
  QTextStream *pQStack_48;
  QArrayData *pQStack_44;
  undefined4 uStack_40;
  undefined4 uStack_3c;
  undefined4 uStack_38;
  undefined4 uStack_34;
  char *pcStack_30;
  int iStack_2c;
  
  iVar3 = *(int *)(this + 8);
  if (iVar3 == 0) {
    return;
  }
  iStack_2c = __stack_chk_guard;
  if (*(int *)(iVar3 + 0x14) == 0) goto LAB_00034024;
  pcStack_30 = s_default_0003b624;
  uStack_40 = 2;
  uStack_3c = 0;
  uStack_38 = 0;
  uStack_34 = 0;
  QMessageLogger::debug();
  this_00 = pQStack_48;
  QString::fromUtf8_helper((char *)&pQStack_44,0x3cb70);
  QTextStream::operator<<(this_00,(QString *)&pQStack_44);
  if (*(int *)pQStack_44 == 0) {
LAB_00034040:
    QArrayData::deallocate(pQStack_44,2,4);
    QVar1 = pQStack_48[0x14];
  }
  else {
    if (*(int *)pQStack_44 != -1) {
      do {
        iVar4 = *(int *)pQStack_44;
        bVar2 = (bool)hasExclusiveAccess(pQStack_44);
      } while (!bVar2);
      *(int *)pQStack_44 = iVar4 + -1;
      if (iVar4 + -1 == 0) goto LAB_00034040;
    }
    QVar1 = pQStack_48[0x14];
  }
  if (QVar1 != (QTextStream)0x0) {
    QTextStream::operator<<(pQStack_48,' ');
  }
  QTextStream::operator<<(pQStack_48,param_3);
  if (pQStack_48[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(pQStack_48,' ');
  }
  QDebug::~QDebug((QDebug *)&pQStack_48);
  uStack_40 = param_2;
  (**(code **)(**(int **)(iVar3 + 0x14) + 0x34))
            (*(int **)(iVar3 + 0x14),iVar3 + 0x18,&uStack_40,param_3);
LAB_00034024:
  if (iStack_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== connectToService @ 0002b028 size=104

/* WARNING: Removing unreachable block (ram,0x0002b080) */
/* SpeechHapticInteraction::connectToService(UiKitSpeechTypes::HMIDomain) */

void __thiscall SpeechHapticInteraction::connectToService(SpeechHapticInteraction *this,int param_2)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  undefined4 *puVar4;
  int iVar5;
  QTextStream *pQVar6;
  QArrayData *pQStack_54;
  Connection aCStack_50 [4];
  QTextStream *pQStack_4c;
  QArrayData *pQStack_48;
  undefined4 uStack_44;
  code *pcStack_40;
  undefined4 uStack_3c;
  undefined4 uStack_38;
  undefined4 uStack_34;
  char *pcStack_30;
  int iStack_2c;
  
  iVar2 = *(int *)(this + 8);
  if (iVar2 == 0) {
    return;
  }
  iStack_2c = __stack_chk_guard;
  pcStack_30 = s_default_0003b624;
  pcStack_40 = (code *)&DAT_00000002;
  uStack_3c = 0;
  uStack_38 = 0;
  uStack_34 = 0;
  QMessageLogger::debug();
  pQVar6 = pQStack_4c;
  QString::fromUtf8_helper((char *)&pQStack_48,0x3cac4);
  QTextStream::operator<<(pQVar6,(QString *)&pQStack_48);
  if (*(int *)pQStack_48 == 0) {
LAB_000339e0:
    QArrayData::deallocate(pQStack_48,2,4);
  }
  else if (*(int *)pQStack_48 != -1) {
    do {
      iVar5 = *(int *)pQStack_48;
      bVar1 = (bool)hasExclusiveAccess(pQStack_48);
    } while (!bVar1);
    *(int *)pQStack_48 = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_000339e0;
  }
  if (pQStack_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(pQStack_4c,' ');
  }
  QTextStream::operator<<(pQStack_4c,param_2);
  if (pQStack_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(pQStack_4c,' ');
  }
  QDebug::~QDebug((QDebug *)&pQStack_4c);
  pQStack_54 = *(QArrayData **)(iVar2 + 0x1c);
  if (1 < *(int *)pQStack_54 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(pQStack_54);
    } while (!bVar1);
    *(int *)pQStack_54 = *(int *)pQStack_54 + 1;
  }
  if (param_2 == 1) {
    QString::operator=((QString *)(iVar2 + 0x1c),(QString *)&DAT_0004af30);
    *(undefined4 *)(iVar2 + 0x18) = 1;
    pQVar6 = *(QTextStream **)(iVar2 + 0x1c);
LAB_00033c50:
    if (*(int *)(pQVar6 + 4) == 0) goto LAB_00033c5c;
LAB_00033ac8:
    iVar5 = QString::compare(&pQStack_54,iVar2 + 0x1c,1);
    if (iVar5 == 0) goto LAB_00033c5c;
    pQStack_48 = (QArrayData *)GenericServiceClient::sgnInterfaceChanged;
    uStack_44 = 0;
    pcStack_40 = SpeechHapticInteractionPriv::sltInterfaceChanged;
    uStack_3c = 0;
    puVar4 = operator_new(0x10);
    *puVar4 = 1;
    puVar4[1] = QtPrivate::
                QSlotObject<void(SpeechHapticInteractionPriv::*)(),QtPrivate::List<>,void>::impl;
    puVar4[2] = pcStack_40;
    puVar4[3] = uStack_3c;
    QObject::connectImpl
              (aCStack_50,(QString *)(iVar2 + 8),(QString *)&pQStack_48,iVar2,&pcStack_40,puVar4,0,0
               ,&GenericServiceClient::staticMetaObject);
    QMetaObject::Connection::~Connection(aCStack_50);
    iVar5 = QString::toInt((bool *)&DAT_0004af38,0);
    QString::toInt((bool *)&DAT_0004af3c,0);
    GenericServiceClient::connectToService
              ((QString *)(iVar2 + 8),(QString *)&DAT_0004af40,iVar2 + 0x1c,iVar5);
    iVar2 = *(int *)pQStack_54;
  }
  else {
    if (param_2 == 2) {
      QString::operator=((QString *)(iVar2 + 0x1c),(QString *)&DAT_0004af34);
      *(undefined4 *)(iVar2 + 0x18) = 2;
      pQVar6 = *(QTextStream **)(iVar2 + 0x1c);
      goto LAB_00033c50;
    }
    if (param_2 == 0) {
      QString::operator=((QString *)(iVar2 + 0x1c),(QString *)&DAT_0004af2c);
      pQVar6 = *(QTextStream **)(iVar2 + 0x1c);
      *(undefined4 *)(iVar2 + 0x18) = 0;
      goto LAB_00033c50;
    }
    QString::fromUtf8_helper((char *)&pQStack_4c,0x3b7e8);
    pQVar3 = *(QArrayData **)(iVar2 + 0x1c);
    iVar5 = *(int *)pQVar3;
    *(QTextStream **)(iVar2 + 0x1c) = pQStack_4c;
    if (iVar5 == 0) {
LAB_00033cf0:
      pQStack_4c = (QTextStream *)pQVar3;
      QArrayData::deallocate(pQVar3,2,4);
    }
    else {
      pQVar6 = pQStack_4c;
      pQStack_4c = (QTextStream *)pQVar3;
      if (iVar5 == -1) goto LAB_00033c50;
      do {
        iVar5 = *(int *)pQVar3;
        bVar1 = (bool)hasExclusiveAccess(pQVar3);
      } while (!bVar1);
      *(int *)pQVar3 = iVar5 + -1;
      if (iVar5 + -1 == 0) goto LAB_00033cf0;
    }
    if (*(int *)(*(int *)(iVar2 + 0x1c) + 4) != 0) goto LAB_00033ac8;
LAB_00033c5c:
    iVar2 = *(int *)pQStack_54;
  }
  if (iVar2 != 0) {
    if (iVar2 == -1) goto LAB_00033c78;
    do {
      iVar2 = *(int *)pQStack_54;
      bVar1 = (bool)hasExclusiveAccess(pQStack_54);
    } while (!bVar1);
    *(int *)pQStack_54 = iVar2 + -1;
    if (iVar2 + -1 != 0) goto LAB_00033c78;
  }
  QArrayData::deallocate(pQStack_54,2,4);
LAB_00033c78:
  if (iStack_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== impl @ 0002b08c size=248

/* QtPrivate::QSlotObject<void (SpeechHapticInteraction::*)(UiKitSpeechTypes::HMIDomain,
   UiKitSpeechTypes::ScreenTypes), QtPrivate::List<UiKitSpeechTypes::HMIDomain,
   UiKitSpeechTypes::ScreenTypes>, void>::impl(int, QtPrivate::QSlotObjectBase*, QObject*, void**,
   bool*) */

void QtPrivate::
     QSlotObject<void(SpeechHapticInteraction::*)(UiKitSpeechTypes::HMIDomain,UiKitSpeechTypes::ScreenTypes),QtPrivate::List<UiKitSpeechTypes::HMIDomain,UiKitSpeechTypes::ScreenTypes>,void>
     ::impl(int param_1,QSlotObjectBase *param_2,QObject *param_3,void **param_4,bool *param_5)

{
  int iVar1;
  int iVar2;
  QObject *pQVar3;
  bool bVar4;
  code *pcVar5;
  
  iVar2 = __stack_chk_guard;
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
    (*pcVar5)(pQVar3,*(undefined4 *)param_4[1],*(undefined4 *)param_4[2]);
    goto LAB_0002b0c8;
  }
  if (param_1 != 2) {
    if ((param_1 == 0) && (param_2 != (QSlotObjectBase *)0x0)) {
      operator_delete(param_2);
      return;
    }
    goto LAB_0002b0c8;
  }
  if (*param_4 == *(void **)(param_2 + 8)) {
    if (param_4[1] == *(void **)(param_2 + 0xc)) {
      bVar4 = true;
    }
    else {
      if (*param_4 != (void *)0x0) goto LAB_0002b118;
      bVar4 = false;
      if (((uint)*(void **)(param_2 + 0xc) & 1) == 0) {
        bVar4 = (bool)((byte)param_4[1] & 1 ^ 1);
      }
    }
  }
  else {
LAB_0002b118:
    bVar4 = false;
  }
  *param_5 = bVar4;
LAB_0002b0c8:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== ImageProvider @ 0002b190 size=116

/* ImageProvider::ImageProvider() */

void __thiscall ImageProvider::ImageProvider(ImageProvider *this)

{
  int iVar1;
  int iVar2;
  
  iVar1 = __stack_chk_guard;
  QQuickImageProvider::QQuickImageProvider((QQuickImageProvider *)this,0,0);
  iVar2 = __stack_chk_guard;
  *(undefined ***)this = &PTR__ImageProvider_0004a0a0;
  this[0xc] = (ImageProvider)0x0;
  *(undefined4 **)(this + 8) = &QArrayData::shared_null;
  if (iVar1 != iVar2) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== updatePath @ 0002b214 size=68

/* WARNING: Removing unreachable block (ram,0x0002b254) */
/* ImageProvider::updatePath(QString const&) */

void __thiscall ImageProvider::updatePath(ImageProvider *this,QString *param_1)

{
  QString::operator=((QString *)(this + 8),param_1);
  return;
}



//==== setUseAmbiance @ 0002b260 size=64

/* WARNING: Removing unreachable block (ram,0x0002b29c) */
/* ImageProvider::setUseAmbiance(bool) */

void __thiscall ImageProvider::setUseAmbiance(ImageProvider *this,bool param_1)

{
  this[0xc] = (ImageProvider)param_1;
  return;
}



//==== requestImage @ 0002b2a8 size=2504

/* ImageProvider::requestImage(QString const&, QSize*, QSize const&) */

void ImageProvider::requestImage(QString *param_1,QSize *param_2,QSize *param_3)

{
  bool bVar1;
  QTextStream *this;
  QString *pQVar2;
  undefined4 uVar3;
  undefined4 uVar4;
  QFont *pQVar5;
  int iVar6;
  undefined4 *in_r3;
  int iVar7;
  uint in_fpscr;
  undefined8 uVar8;
  int *in_stack_00000000;
  undefined4 in_stack_ffffff38;
  undefined2 uVar9;
  QArrayData *local_b0;
  QArrayData *local_ac;
  uint *local_a8;
  uint *local_a4;
  uint *local_a0;
  QArrayData *local_9c;
  QArrayData *local_98;
  QTextStream *local_94;
  QArrayData *local_90;
  QArrayData *local_8c;
  QArrayData *local_88 [3];
  undefined4 local_7c;
  QArrayData *local_78 [3];
  undefined4 local_6c;
  undefined8 local_68;
  undefined8 local_60;
  undefined8 local_58;
  undefined8 local_50;
  QString aQStack_44 [16];
  int local_34;
  
  uVar9 = (undefined2)((uint)in_stack_ffffff38 >> 0x10);
  local_b0 = *(QArrayData **)param_3;
  local_34 = __stack_chk_guard;
  if (1 < *(int *)local_b0 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(local_b0);
    } while (!bVar1);
    *(int *)local_b0 = *(int *)local_b0 + 1;
  }
  local_ac = (QArrayData *)&DAT_0003bcd4;
  if (param_2[0xc] != (QSize)0x0) {
    local_68 = CONCAT44(local_68._4_4_,&DAT_0003bce8);
    QString::split((QList<QString> *)&local_a8,param_3,&local_68,0,1);
    if (1 < *local_a8) {
      QList<QString>::detach_helper((int)&local_a8);
    }
    local_88[0] = (QArrayData *)local_a8[local_a8[3] + 3];
    if (1 < *(int *)local_88[0] + 1U) {
      do {
        bVar1 = (bool)hasExclusiveAccess(local_88[0]);
      } while (!bVar1);
      *(int *)local_88[0] = *(int *)local_88[0] + 1;
    }
    QList<QString>::~QList((QList<QString> *)&local_a8);
    if (*(int *)(QArrayData *)local_68 == 0) {
LAB_0002b3cc:
      QArrayData::deallocate((QArrayData *)local_68,2,4);
    }
    else if (*(int *)(QArrayData *)local_68 != -1) {
      do {
        iVar7 = *(int *)(QArrayData *)local_68;
        bVar1 = (bool)hasExclusiveAccess((QArrayData *)local_68);
      } while (!bVar1);
      *(int *)(QArrayData *)local_68 = iVar7 + -1;
      if (iVar7 + -1 == 0) goto LAB_0002b3cc;
    }
    QString::remove((int)&local_b0,(*(int *)(local_b0 + 4) - *(int *)(local_88[0] + 4)) + -1);
    local_68 = CONCAT44(local_68._4_4_,&DAT_0003bcfc);
    QString::split((QList<QString> *)&local_a4,&local_b0,&local_68,0,1);
    if (1 < *local_a4) {
      QList<QString>::detach_helper((int)&local_a4);
    }
    local_78[0] = (QArrayData *)local_a4[local_a4[3] + 3];
    if (1 < *(int *)local_78[0] + 1U) {
      do {
        bVar1 = (bool)hasExclusiveAccess(local_78[0]);
      } while (!bVar1);
      *(int *)local_78[0] = *(int *)local_78[0] + 1;
    }
    QList<QString>::~QList((QList<QString> *)&local_a4);
    if (*(int *)(QArrayData *)local_68 == 0) {
LAB_0002b49c:
      QArrayData::deallocate((QArrayData *)local_68,2,4);
    }
    else if (*(int *)(QArrayData *)local_68 != -1) {
      do {
        iVar7 = *(int *)(QArrayData *)local_68;
        bVar1 = (bool)hasExclusiveAccess((QArrayData *)local_68);
      } while (!bVar1);
      *(int *)(QArrayData *)local_68 = iVar7 + -1;
      if (iVar7 + -1 == 0) goto LAB_0002b49c;
    }
    QString::remove((int)&local_b0,(*(int *)(local_b0 + 4) - *(int *)(local_78[0] + 4)) + -1);
    uVar9 = 0;
    local_68 = CONCAT44(local_68._4_4_,&DAT_0003bd10);
    QString::split((QList<QString> *)&local_a0,&local_b0,&local_68,0,1);
    if (1 < *local_a0) {
      QList<QString>::detach_helper((int)&local_a0);
    }
    QString::operator=((QString *)&local_ac,(QString *)(local_a0 + local_a0[3] + 3));
    QList<QString>::~QList((QList<QString> *)&local_a0);
    if (*(int *)(QArrayData *)local_68 == 0) {
LAB_0002b550:
      QArrayData::deallocate((QArrayData *)local_68,2,4);
    }
    else if (*(int *)(QArrayData *)local_68 != -1) {
      do {
        iVar7 = *(int *)(QArrayData *)local_68;
        bVar1 = (bool)hasExclusiveAccess((QArrayData *)local_68);
      } while (!bVar1);
      *(int *)(QArrayData *)local_68 = iVar7 + -1;
      if (iVar7 + -1 == 0) goto LAB_0002b550;
    }
    QString::remove((int)&local_b0,(*(int *)(local_b0 + 4) - *(int *)(local_ac + 4)) + -1);
    if (*(int *)local_78[0] == 0) {
LAB_0002b590:
      QArrayData::deallocate(local_78[0],2,4);
    }
    else if (*(int *)local_78[0] != -1) {
      do {
        iVar7 = *(int *)local_78[0];
        bVar1 = (bool)hasExclusiveAccess(local_78[0]);
      } while (!bVar1);
      *(int *)local_78[0] = iVar7 + -1;
      if (iVar7 + -1 == 0) goto LAB_0002b590;
    }
    if (*(int *)local_88[0] == 0) {
LAB_0002b5ac:
      QArrayData::deallocate(local_88[0],2,4);
    }
    else if (*(int *)local_88[0] != -1) {
      do {
        iVar7 = *(int *)local_88[0];
        bVar1 = (bool)hasExclusiveAccess(local_88[0]);
      } while (!bVar1);
      *(int *)local_88[0] = iVar7 + -1;
      if (iVar7 + -1 == 0) goto LAB_0002b5ac;
    }
  }
  pQVar2 = (QString *)ImageCache::instance();
  local_9c = *(QArrayData **)(param_2 + 8);
  if (1 < *(int *)local_9c + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(local_9c);
    } while (!bVar1);
    *(int *)local_9c = *(int *)local_9c + 1;
  }
  QString::append((QString *)&local_9c);
  local_98 = local_9c;
  local_68 = CONCAT44(local_68._4_4_,&DAT_0003bd24);
  if (1 < *(int *)local_9c + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(local_9c);
    } while (!bVar1);
    *(int *)local_9c = *(int *)local_9c + 1;
  }
  QString::append((QString *)&local_98);
  ImageCache::retrieve(param_1,pQVar2);
  if (*(int *)local_98 == 0) {
LAB_0002b670:
    QArrayData::deallocate(local_98,2,4);
  }
  else if (*(int *)local_98 != -1) {
    do {
      iVar7 = *(int *)local_98;
      bVar1 = (bool)hasExclusiveAccess(local_98);
    } while (!bVar1);
    *(int *)local_98 = iVar7 + -1;
    if (iVar7 + -1 == 0) goto LAB_0002b670;
  }
  if (*(int *)(QArrayData *)local_68 == 0) {
LAB_0002b68c:
    QArrayData::deallocate((QArrayData *)local_68,2,4);
  }
  else if (*(int *)(QArrayData *)local_68 != -1) {
    do {
      iVar7 = *(int *)(QArrayData *)local_68;
      bVar1 = (bool)hasExclusiveAccess((QArrayData *)local_68);
    } while (!bVar1);
    *(int *)(QArrayData *)local_68 = iVar7 + -1;
    if (iVar7 + -1 == 0) goto LAB_0002b68c;
  }
  if (*(int *)local_9c == 0) {
LAB_0002b6a8:
    QArrayData::deallocate(local_9c,2,4);
  }
  else if (*(int *)local_9c != -1) {
    do {
      iVar7 = *(int *)local_9c;
      bVar1 = (bool)hasExclusiveAccess(local_9c);
    } while (!bVar1);
    *(int *)local_9c = iVar7 + -1;
    if (iVar7 + -1 == 0) goto LAB_0002b6a8;
  }
  uVar3 = QImage::width();
  uVar4 = QImage::height();
  in_r3[1] = uVar4;
  *in_r3 = uVar3;
  if ((m_debugBrokenImage != '\0') && (iVar7 = QImage::isNull(), iVar7 != 0)) {
    if ((*in_stack_00000000 < 0) || (in_stack_00000000[1] < 0)) {
      QImage::QImage((QImage *)local_78,100,100,5);
      uVar3 = *(undefined4 *)(param_1 + 0xc);
      *(undefined4 *)(param_1 + 0xc) = local_6c;
      local_6c = uVar3;
      QImage::~QImage((QImage *)local_78);
    }
    else {
      QImage::QImage((QImage *)local_88,in_stack_00000000,5);
      uVar3 = *(undefined4 *)(param_1 + 0xc);
      *(undefined4 *)(param_1 + 0xc) = local_7c;
      local_7c = uVar3;
      QImage::~QImage((QImage *)local_88);
    }
    local_90 = (QArrayData *)QString::fromLatin1_helper("red",3);
    QColor::setNamedColor(aQStack_44);
    if (*(int *)local_90 == 0) {
LAB_0002b98c:
      QArrayData::deallocate(local_90,2,4);
    }
    else if (*(int *)local_90 != -1) {
      do {
        iVar7 = *(int *)local_90;
        bVar1 = (bool)hasExclusiveAccess(local_90);
      } while (!bVar1);
      *(int *)local_90 = iVar7 + -1;
      if (iVar7 + -1 == 0) goto LAB_0002b98c;
    }
    QColor::rgba();
    QImage::fill((uint)param_1);
    QPainter::QPainter((QPainter *)&local_90,(QPaintDevice *)param_1);
    pQVar5 = (QFont *)QPainter::font();
    QFont::QFont((QFont *)local_78,pQVar5);
    QFont::setPixelSize((int)local_78);
    QPainter::setFont((QFont *)&local_90);
    QColor::QColor((QColor *)aQStack_44,2);
    QPainter::setPen((QColor *)&local_90);
    iVar7 = QImage::width();
    iVar6 = QImage::height();
    local_60 = CONCAT44(iVar6 + -2,iVar7 + -2);
    local_68 = 0;
    QPainter::drawRects((QRect *)&local_90,(int)&local_68);
    uVar3 = QString::fromAscii_helper("Image %1 not found",0x12);
    local_68 = CONCAT44(local_68._4_4_,uVar3);
    QString::arg((QRectF *)local_88,(QString *)&local_68,param_3,0,CONCAT22(uVar9,0x20));
    QString::~QString((QString *)&local_68);
    local_58 = CONCAT44(local_58._4_4_,s_default_0003b624);
    local_68 = 2;
    local_60 = 0;
    QMessageLogger::debug();
    this = local_94;
    QString::fromUtf8_helper((char *)&local_8c,0x3bd40);
    QTextStream::operator<<(this,(QString *)&local_8c);
    if (*(int *)local_8c == 0) {
LAB_0002bafc:
      QArrayData::deallocate(local_8c,2,4);
    }
    else if (*(int *)local_8c != -1) {
      do {
        iVar7 = *(int *)local_8c;
        bVar1 = (bool)hasExclusiveAccess(local_8c);
      } while (!bVar1);
      *(int *)local_8c = iVar7 + -1;
      if (iVar7 + -1 == 0) goto LAB_0002bafc;
    }
    if (local_94[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_94,' ');
    }
    QDebug::putString((QChar *)&local_94,(uint)(local_88[0] + *(int *)(local_88[0] + 0xc)));
    if (local_94[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_94,' ');
    }
    QDebug::~QDebug((QDebug *)&local_94);
    uVar3 = QImage::width();
    uVar8 = VectorSignedToFloat(uVar3,(byte)(in_fpscr >> 0x16) & 3);
    uVar3 = QImage::height();
    local_68 = 0;
    local_50 = VectorSignedToFloat(uVar3,(byte)(in_fpscr >> 0x16) & 3);
    local_60 = 0;
    local_58 = uVar8;
    QPainter::drawText((QRectF *)&local_90,(int)&local_68,(QString *)0x2084,(QRectF *)local_88);
    uVar3 = QImage::width();
    uVar4 = QImage::height();
    in_r3[1] = uVar4;
    *in_r3 = uVar3;
    QString::~QString((QString *)local_88);
    QFont::~QFont((QFont *)local_78);
    QPainter::~QPainter((QPainter *)&local_90);
  }
  if (*(int *)local_ac == 0) {
LAB_0002b6f4:
    QArrayData::deallocate(local_ac,2,4);
  }
  else if (*(int *)local_ac != -1) {
    do {
      iVar7 = *(int *)local_ac;
      bVar1 = (bool)hasExclusiveAccess(local_ac);
    } while (!bVar1);
    *(int *)local_ac = iVar7 + -1;
    if (iVar7 + -1 == 0) goto LAB_0002b6f4;
  }
  if (*(int *)local_b0 != 0) {
    if (*(int *)local_b0 == -1) goto LAB_0002b71c;
    do {
      iVar7 = *(int *)local_b0;
      bVar1 = (bool)hasExclusiveAccess(local_b0);
    } while (!bVar1);
    *(int *)local_b0 = iVar7 + -1;
    if (iVar7 + -1 != 0) goto LAB_0002b71c;
  }
  QArrayData::deallocate(local_b0,2,4);
LAB_0002b71c:
  if (local_34 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== ~ImageProvider @ 0002bdb8 size=164

/* ImageProvider::~ImageProvider() */

void __thiscall ImageProvider::~ImageProvider(ImageProvider *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR__ImageProvider_0004a0a0;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0002be08;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0002be08;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0002be08:
  QQuickImageProvider::~QQuickImageProvider((QQuickImageProvider *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~ImageProvider @ 0002be68 size=172

/* ImageProvider::~ImageProvider() */

void __thiscall ImageProvider::~ImageProvider(ImageProvider *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 8);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR__ImageProvider_0004a0a0;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_0002beb8;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0002beb8;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0002beb8:
  QQuickImageProvider::~QQuickImageProvider((QQuickImageProvider *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~DynamicImageSwitcher @ 0002bf20 size=384

/* DynamicImageSwitcher::~DynamicImageSwitcher() */

void __thiscall DynamicImageSwitcher::~DynamicImageSwitcher(DynamicImageSwitcher *this)

{
  bool bVar1;
  int iVar2;
  _func_void_Node_ptr *p_Var3;
  QArrayData *pQVar4;
  int iVar5;
  code *pcVar6;
  
  iVar2 = __stack_chk_guard;
  p_Var3 = *(_func_void_Node_ptr **)(this + 0x18);
  iVar5 = *(int *)(p_Var3 + 8);
  *(undefined ***)this = &PTR_metaObject_0004a228;
  if (iVar5 == 0) {
LAB_0002bf64:
    QHashData::free_helper(p_Var3);
  }
  else if (iVar5 != -1) {
    pcVar6 = p_Var3 + 8;
    do {
      iVar5 = *(int *)pcVar6;
      bVar1 = (bool)hasExclusiveAccess(pcVar6);
    } while (!bVar1);
    *(int *)pcVar6 = iVar5 + -1;
    if (iVar5 + -1 == 0) {
      p_Var3 = *(_func_void_Node_ptr **)(this + 0x18);
      goto LAB_0002bf64;
    }
  }
  pQVar4 = *(QArrayData **)(this + 0x10);
  if (*(int *)pQVar4 == 0) {
LAB_0002bf80:
    QArrayData::deallocate(pQVar4,2,4);
  }
  else if (*(int *)pQVar4 != -1) {
    do {
      iVar5 = *(int *)pQVar4;
      bVar1 = (bool)hasExclusiveAccess(pQVar4);
    } while (!bVar1);
    *(int *)pQVar4 = iVar5 + -1;
    if (iVar5 + -1 == 0) {
      pQVar4 = *(QArrayData **)(this + 0x10);
      goto LAB_0002bf80;
    }
  }
  pQVar4 = *(QArrayData **)(this + 0xc);
  if (*(int *)pQVar4 == 0) {
LAB_0002bf9c:
    QArrayData::deallocate(pQVar4,2,4);
  }
  else if (*(int *)pQVar4 != -1) {
    do {
      iVar5 = *(int *)pQVar4;
      bVar1 = (bool)hasExclusiveAccess(pQVar4);
    } while (!bVar1);
    *(int *)pQVar4 = iVar5 + -1;
    if (iVar5 + -1 == 0) {
      pQVar4 = *(QArrayData **)(this + 0xc);
      goto LAB_0002bf9c;
    }
  }
  pQVar4 = *(QArrayData **)(this + 8);
  if (*(int *)pQVar4 != 0) {
    if (*(int *)pQVar4 == -1) goto LAB_0002bfc4;
    do {
      iVar5 = *(int *)pQVar4;
      bVar1 = (bool)hasExclusiveAccess(pQVar4);
    } while (!bVar1);
    *(int *)pQVar4 = iVar5 + -1;
    if (iVar5 + -1 != 0) goto LAB_0002bfc4;
    pQVar4 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar4,2,4);
LAB_0002bfc4:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~DynamicImageSwitcher @ 0002c0b0 size=80

/* DynamicImageSwitcher::~DynamicImageSwitcher() */

void __thiscall DynamicImageSwitcher::~DynamicImageSwitcher(DynamicImageSwitcher *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  ~DynamicImageSwitcher(this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ambiance @ 0002c108 size=104

/* DynamicImageSwitcher::ambiance() const */

void DynamicImageSwitcher::ambiance(void)

{
  bool bVar1;
  int iVar2;
  undefined4 *in_r0;
  int in_r1;
  int *piVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  piVar3 = *(int **)(in_r1 + 8);
  iVar4 = *piVar3;
  *in_r0 = piVar3;
  if (1 < iVar4 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(piVar3);
    } while (!bVar1);
    *piVar3 = *piVar3 + 1;
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== setAmbiance @ 0002c178 size=848

/* DynamicImageSwitcher::setAmbiance(QString const&) */

void __thiscall DynamicImageSwitcher::setAmbiance(DynamicImageSwitcher *this,QString *param_1)

{
  bool bVar1;
  int iVar2;
  QString *this_00;
  QTextStream *local_50;
  QArrayData *local_4c;
  QDebug local_48 [4];
  QTextStream *local_44;
  QArrayData *local_40;
  QArrayData *local_3c;
  QArrayData *local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  char *local_28;
  int local_24;
  
  this_00 = (QString *)(this + 8);
  local_24 = __stack_chk_guard;
  iVar2 = operator==(this_00,param_1);
  if (iVar2 != 0) goto LAB_0002c1b4;
  QString::operator=(this_00,param_1);
  local_38 = (QArrayData *)&DAT_0003bdd0;
  QString::remove(this_00,&local_38,1);
  if (*(int *)local_38 == 0) {
LAB_0002c3f0:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar2 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar2 + -1;
    if (iVar2 + -1 == 0) goto LAB_0002c3f0;
  }
  local_34 = 0;
  local_30 = 0;
  local_2c = 0;
  local_38 = (QArrayData *)0x2;
  local_28 = s_default_0003b624;
  QMessageLogger::debug();
  QDebug::putString((QChar *)&local_50,DAT_0004aee0 + *(int *)(DAT_0004aee0 + 0xc));
  if (local_50[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_50,' ');
  }
  local_4c = (QArrayData *)&DAT_0003bde4;
  QDebug::putString((QChar *)&local_50,0x3bdf4);
  if (local_50[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_50,' ');
  }
  *(int *)(local_50 + 0xc) = *(int *)(local_50 + 0xc) + 1;
  operator<<((QChar *)&local_44,local_48,this);
  local_40 = (QArrayData *)&DAT_0003be00;
  QDebug::putString((QChar *)&local_44,0x3be10);
  if (local_44[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_44,' ');
  }
  QDebug::putString((QChar *)&local_44,*(int *)param_1 + *(int *)(*(int *)param_1 + 0xc));
  if (local_44[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_44,' ');
  }
  local_3c = (QArrayData *)&DAT_0003be58;
  QDebug::putString((QChar *)&local_44,0x3be68);
  if (local_44[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_44,' ');
  }
  if (*(int *)local_3c == 0) {
LAB_0002c380:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar2 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar2 + -1;
    if (iVar2 + -1 == 0) goto LAB_0002c380;
  }
  if (*(int *)local_40 == 0) {
LAB_0002c39c:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar2 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar2 + -1;
    if (iVar2 + -1 == 0) goto LAB_0002c39c;
  }
  QDebug::~QDebug((QDebug *)&local_44);
  QDebug::~QDebug(local_48);
  if (*(int *)local_4c == 0) {
LAB_0002c3c8:
    QArrayData::deallocate(local_4c,2,4);
  }
  else if (*(int *)local_4c != -1) {
    do {
      iVar2 = *(int *)local_4c;
      bVar1 = (bool)hasExclusiveAccess(local_4c);
    } while (!bVar1);
    *(int *)local_4c = iVar2 + -1;
    if (iVar2 + -1 == 0) goto LAB_0002c3c8;
  }
  QDebug::~QDebug((QDebug *)&local_50);
  ambianceChanged(this,param_1);
LAB_0002c1b4:
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== carline @ 0002c538 size=104

/* DynamicImageSwitcher::carline() const */

void DynamicImageSwitcher::carline(void)

{
  bool bVar1;
  int iVar2;
  undefined4 *in_r0;
  int in_r1;
  int *piVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  piVar3 = *(int **)(in_r1 + 0xc);
  iVar4 = *piVar3;
  *in_r0 = piVar3;
  if (1 < iVar4 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(piVar3);
    } while (!bVar1);
    *piVar3 = *piVar3 + 1;
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== setCarline @ 0002c5a8 size=852

/* DynamicImageSwitcher::setCarline(QString const&) */

void __thiscall DynamicImageSwitcher::setCarline(DynamicImageSwitcher *this,QString *param_1)

{
  bool bVar1;
  int iVar2;
  QString *this_00;
  QTextStream *local_50;
  QArrayData *local_4c;
  QDebug local_48 [4];
  QTextStream *local_44;
  QArrayData *local_40;
  QArrayData *local_3c;
  QArrayData *local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  char *local_28;
  int local_24;
  
  this_00 = (QString *)(this + 0xc);
  local_24 = __stack_chk_guard;
  iVar2 = operator==(this_00,param_1);
  if (iVar2 != 0) goto LAB_0002c5e4;
  QString::operator=(this_00,param_1);
  local_38 = (QArrayData *)&DAT_0003be6c;
  QString::remove(this_00,&local_38,1);
  if (*(int *)local_38 == 0) {
LAB_0002c824:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar2 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar2 + -1;
    if (iVar2 + -1 == 0) goto LAB_0002c824;
  }
  local_28 = s_default_0003b624;
  local_38 = (QArrayData *)0x2;
  local_34 = 0;
  local_30 = 0;
  local_2c = 0;
  QMessageLogger::debug();
  QDebug::putString((QChar *)&local_50,DAT_0004aee0 + *(int *)(DAT_0004aee0 + 0xc));
  if (local_50[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_50,' ');
  }
  local_4c = (QArrayData *)&DAT_0003be80;
  QDebug::putString((QChar *)&local_50,0x3be90);
  if (local_50[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_50,' ');
  }
  *(int *)(local_50 + 0xc) = *(int *)(local_50 + 0xc) + 1;
  operator<<((QChar *)&local_44,local_48,this);
  local_40 = (QArrayData *)&DAT_0003be9c;
  QDebug::putString((QChar *)&local_44,0x3beac);
  if (local_44[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_44,' ');
  }
  QDebug::putString((QChar *)&local_44,*(int *)param_1 + *(int *)(*(int *)param_1 + 0xc));
  if (local_44[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_44,' ');
  }
  local_3c = (QArrayData *)&DAT_0003bef0;
  QDebug::putString((QChar *)&local_44,0x3bf00);
  if (local_44[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_44,' ');
  }
  if (*(int *)local_3c == 0) {
LAB_0002c7b4:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar2 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar2 + -1;
    if (iVar2 + -1 == 0) goto LAB_0002c7b4;
  }
  if (*(int *)local_40 == 0) {
LAB_0002c7d0:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar2 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar2 + -1;
    if (iVar2 + -1 == 0) goto LAB_0002c7d0;
  }
  QDebug::~QDebug((QDebug *)&local_44);
  QDebug::~QDebug(local_48);
  if (*(int *)local_4c == 0) {
LAB_0002c7fc:
    QArrayData::deallocate(local_4c,2,4);
  }
  else if (*(int *)local_4c != -1) {
    do {
      iVar2 = *(int *)local_4c;
      bVar1 = (bool)hasExclusiveAccess(local_4c);
    } while (!bVar1);
    *(int *)local_4c = iVar2 + -1;
    if (iVar2 + -1 == 0) goto LAB_0002c7fc;
  }
  QDebug::~QDebug((QDebug *)&local_50);
  carlineChanged(this,param_1);
LAB_0002c5e4:
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== variant @ 0002c96c size=104

/* DynamicImageSwitcher::variant() const */

void DynamicImageSwitcher::variant(void)

{
  bool bVar1;
  int iVar2;
  undefined4 *in_r0;
  int in_r1;
  int *piVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  piVar3 = *(int **)(in_r1 + 0x10);
  iVar4 = *piVar3;
  *in_r0 = piVar3;
  if (1 < iVar4 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(piVar3);
    } while (!bVar1);
    *piVar3 = *piVar3 + 1;
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== setVariant @ 0002c9dc size=752

/* DynamicImageSwitcher::setVariant(QString const&) */

void __thiscall DynamicImageSwitcher::setVariant(DynamicImageSwitcher *this,QString *param_1)

{
  bool bVar1;
  int iVar2;
  QTextStream *local_50;
  QArrayData *local_4c;
  QDebug local_48 [4];
  QTextStream *local_44;
  QArrayData *local_40;
  QArrayData *local_3c;
  undefined4 local_38;
  int local_34;
  int local_30;
  int local_2c;
  char *local_28;
  int local_24;
  
  local_24 = __stack_chk_guard;
  iVar2 = operator==((QString *)(this + 0x10),param_1);
  if (iVar2 != 0) goto LAB_0002ca18;
  QString::operator=((QString *)(this + 0x10),param_1);
  local_28 = s_default_0003b624;
  local_38 = 2;
  local_34 = iVar2;
  local_30 = iVar2;
  local_2c = iVar2;
  QMessageLogger::debug();
  QDebug::putString((QChar *)&local_50,DAT_0004aee0 + *(int *)(DAT_0004aee0 + 0xc));
  if (local_50[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_50,' ');
  }
  local_4c = (QArrayData *)&DAT_0003bf04;
  QDebug::putString((QChar *)&local_50,0x3bf14);
  if (local_50[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_50,' ');
  }
  *(int *)(local_50 + 0xc) = *(int *)(local_50 + 0xc) + 1;
  operator<<((QChar *)&local_44,local_48,this);
  local_40 = (QArrayData *)&DAT_0003bf20;
  QDebug::putString((QChar *)&local_44,0x3bf30);
  if (local_44[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_44,' ');
  }
  QDebug::putString((QChar *)&local_44,*(int *)param_1 + *(int *)(*(int *)param_1 + 0xc));
  if (local_44[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_44,' ');
  }
  local_3c = (QArrayData *)&DAT_0003bf74;
  QDebug::putString((QChar *)&local_44,0x3bf84);
  if (local_44[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_44,' ');
  }
  if (*(int *)local_3c == 0) {
LAB_0002cc14:
    QArrayData::deallocate(local_3c,2,4);
    iVar2 = *(int *)local_40;
    if (iVar2 != 0) goto LAB_0002cc30;
LAB_0002cbc0:
    QArrayData::deallocate(local_40,2,4);
  }
  else {
    if (*(int *)local_3c != -1) {
      do {
        iVar2 = *(int *)local_3c;
        bVar1 = (bool)hasExclusiveAccess(local_3c);
      } while (!bVar1);
      *(int *)local_3c = iVar2 + -1;
      if (iVar2 + -1 == 0) goto LAB_0002cc14;
    }
    iVar2 = *(int *)local_40;
    if (iVar2 == 0) goto LAB_0002cbc0;
LAB_0002cc30:
    if (iVar2 != -1) {
      do {
        iVar2 = *(int *)local_40;
        bVar1 = (bool)hasExclusiveAccess(local_40);
      } while (!bVar1);
      *(int *)local_40 = iVar2 + -1;
      if (iVar2 + -1 == 0) goto LAB_0002cbc0;
    }
  }
  QDebug::~QDebug((QDebug *)&local_44);
  QDebug::~QDebug(local_48);
  if (*(int *)local_4c == 0) {
LAB_0002cbec:
    QArrayData::deallocate(local_4c,2,4);
  }
  else if (*(int *)local_4c != -1) {
    do {
      iVar2 = *(int *)local_4c;
      bVar1 = (bool)hasExclusiveAccess(local_4c);
    } while (!bVar1);
    *(int *)local_4c = iVar2 + -1;
    if (iVar2 + -1 == 0) goto LAB_0002cbec;
  }
  QDebug::~QDebug((QDebug *)&local_50);
  variantChanged(this,param_1);
LAB_0002ca18:
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== initialize @ 0002cd2c size=332

/* DynamicImageSwitcher::initialize(QString const&, QString const&, QString const&) */

void __thiscall
DynamicImageSwitcher::initialize
          (DynamicImageSwitcher *this,QString *param_1,QString *param_2,QString *param_3)

{
  bool bVar1;
  int iVar2;
  QArrayData *local_28;
  int local_24;
  
  local_24 = __stack_chk_guard;
  QString::operator=((QString *)(this + 0x10),param_1);
  QString::operator=((QString *)(this + 8),param_2);
  local_28 = (QArrayData *)&DAT_0003bf88;
  QString::remove((QString *)(this + 8),&local_28,1);
  if (*(int *)local_28 == 0) {
LAB_0002cda4:
    QArrayData::deallocate(local_28,2,4);
  }
  else if (*(int *)local_28 != -1) {
    do {
      iVar2 = *(int *)local_28;
      bVar1 = (bool)hasExclusiveAccess(local_28);
    } while (!bVar1);
    *(int *)local_28 = iVar2 + -1;
    if (iVar2 + -1 == 0) goto LAB_0002cda4;
  }
  QString::operator=((QString *)(this + 0xc),param_3);
  local_28 = (QArrayData *)&DAT_0003bf9c;
  QString::remove((QString *)(this + 0xc),&local_28,1);
  if (*(int *)local_28 != 0) {
    if (*(int *)local_28 == -1) goto LAB_0002cdfc;
    do {
      iVar2 = *(int *)local_28;
      bVar1 = (bool)hasExclusiveAccess(local_28);
    } while (!bVar1);
    *(int *)local_28 = iVar2 + -1;
    if (iVar2 + -1 != 0) goto LAB_0002cdfc;
  }
  QArrayData::deallocate(local_28,2,4);
LAB_0002cdfc:
  initialized(this);
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== setSource @ 0002ce98 size=812

/* DynamicImageSwitcher::setSource(QObject*) */

void __thiscall DynamicImageSwitcher::setSource(DynamicImageSwitcher *this,QObject *param_1)

{
  bool bVar1;
  int *piVar2;
  int iVar3;
  QString *pQVar4;
  int iVar5;
  code *pcVar6;
  QArrayData *local_58;
  QArrayData *local_54;
  QArrayData *local_50;
  QArrayData *local_4c;
  QArrayData *local_48;
  QArrayData *local_44;
  QVariant aQStack_40 [20];
  int local_2c;
  
  pQVar4 = (QString *)&local_58;
  local_2c = __stack_chk_guard;
  QObject::property((char *)aQStack_40);
  QVariant::toString();
  QVariant::~QVariant(aQStack_40);
  pcVar6 = *(code **)(*(int *)param_1 + 0xbc);
  QString::left((int)&local_54);
  piVar2 = (int *)QHash<QString,QHashDummyValue>::findNode
                            ((QHash<QString,QHashDummyValue> *)(this + 0x18),(QString *)&local_54,
                             (uint *)0x0);
  iVar3 = *piVar2;
  iVar5 = *(int *)(this + 0x18);
  if (iVar3 != iVar5) {
    local_50 = (QArrayData *)&DAT_0003bfb0;
    QString::arg(&local_4c,&local_50,this + 8,0,0x20);
    QString::arg(&local_48,&local_4c,this + 0xc,0,0x20);
    QString::arg(&local_44,&local_48,this + 0x10,0,0x20);
    pQVar4 = (QString *)QString::append(pQVar4);
  }
  QUrl::QUrl((QUrl *)aQStack_40,pQVar4,0);
  (*pcVar6)(param_1,aQStack_40);
  QUrl::~QUrl((QUrl *)aQStack_40);
  if (iVar3 != iVar5) {
    if (*(int *)local_44 == 0) {
LAB_0002d114:
      QArrayData::deallocate(local_44,2,4);
      iVar3 = *(int *)local_48;
      if (iVar3 != 0) goto LAB_0002d130;
LAB_0002d0c8:
      QArrayData::deallocate(local_48,2,4);
    }
    else {
      if (*(int *)local_44 != -1) {
        do {
          iVar3 = *(int *)local_44;
          bVar1 = (bool)hasExclusiveAccess(local_44);
        } while (!bVar1);
        *(int *)local_44 = iVar3 + -1;
        if (iVar3 + -1 == 0) goto LAB_0002d114;
      }
      iVar3 = *(int *)local_48;
      if (iVar3 == 0) goto LAB_0002d0c8;
LAB_0002d130:
      if (iVar3 != -1) {
        do {
          iVar3 = *(int *)local_48;
          bVar1 = (bool)hasExclusiveAccess(local_48);
        } while (!bVar1);
        *(int *)local_48 = iVar3 + -1;
        if (iVar3 + -1 == 0) goto LAB_0002d0c8;
      }
    }
    if (*(int *)local_4c == 0) {
LAB_0002d0e4:
      QArrayData::deallocate(local_4c,2,4);
    }
    else if (*(int *)local_4c != -1) {
      do {
        iVar3 = *(int *)local_4c;
        bVar1 = (bool)hasExclusiveAccess(local_4c);
      } while (!bVar1);
      *(int *)local_4c = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d0e4;
    }
    if (*(int *)local_50 == 0) {
LAB_0002d100:
      QArrayData::deallocate(local_50,2,4);
    }
    else if (*(int *)local_50 != -1) {
      do {
        iVar3 = *(int *)local_50;
        bVar1 = (bool)hasExclusiveAccess(local_50);
      } while (!bVar1);
      *(int *)local_50 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002d100;
    }
  }
  if (*(int *)local_54 == 0) {
LAB_0002cfe8:
    QArrayData::deallocate(local_54,2,4);
  }
  else if (*(int *)local_54 != -1) {
    do {
      iVar3 = *(int *)local_54;
      bVar1 = (bool)hasExclusiveAccess(local_54);
    } while (!bVar1);
    *(int *)local_54 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0002cfe8;
  }
  if (*(int *)local_58 != 0) {
    if (*(int *)local_58 == -1) goto LAB_0002d010;
    do {
      iVar3 = *(int *)local_58;
      bVar1 = (bool)hasExclusiveAccess(local_58);
    } while (!bVar1);
    *(int *)local_58 = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_0002d010;
  }
  QArrayData::deallocate(local_58,2,4);
LAB_0002d010:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== registerImage @ 0002d278 size=300

/* DynamicImageSwitcher::registerImage(QObject*) */

void __thiscall DynamicImageSwitcher::registerImage(DynamicImageSwitcher *this,QObject *param_1)

{
  Connection aCStack_28 [4];
  int local_24;
  
  local_24 = __stack_chk_guard;
  QObject::connect(aCStack_28,param_1,"2sourceChanged()",this,"1handleSourceChanged()",0);
  QMetaObject::Connection::~Connection(aCStack_28);
  QObject::connect(aCStack_28,this,"2ambianceChanged(QString)",param_1,"1handleUpdate()",0);
  QMetaObject::Connection::~Connection(aCStack_28);
  QObject::connect(aCStack_28,this,"2carlineChanged(QString)",param_1,"1handleUpdate()",0);
  QMetaObject::Connection::~Connection(aCStack_28);
  QObject::connect(aCStack_28,this,"2variantChanged(QString)",param_1,"1handleUpdate()",0);
  QMetaObject::Connection::~Connection(aCStack_28);
  QObject::connect(aCStack_28,this,"2initialized()",param_1,"1handleUpdate()",0);
  QMetaObject::Connection::~Connection(aCStack_28);
  setSource(this,param_1);
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== handleSourceChanged @ 0002d3c8 size=80

/* DynamicImageSwitcher::handleSourceChanged() */

void __thiscall DynamicImageSwitcher::handleSourceChanged(DynamicImageSwitcher *this)

{
  int iVar1;
  QObject *pQVar2;
  
  iVar1 = __stack_chk_guard;
  pQVar2 = (QObject *)QObject::sender();
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  setSource(this,pQVar2);
  return;
}



//==== DynamicImageSwitcher @ 0002d420 size=2104

/* DynamicImageSwitcher::DynamicImageSwitcher(QObject*) */

void __thiscall
DynamicImageSwitcher::DynamicImageSwitcher(DynamicImageSwitcher *this,QObject *param_1)

{
  bool bVar1;
  uint uVar2;
  QString *pQVar3;
  undefined4 uVar4;
  _func_void_Node_ptr *p_Var5;
  int *piVar6;
  int iVar7;
  int *piVar8;
  QArrayData *pQVar9;
  int *piVar10;
  QArrayData *pQVar11;
  QArrayData *pQVar12;
  code *pcVar13;
  undefined4 *puVar14;
  QList aQStack_64 [4];
  QArrayData *local_60;
  QArrayData *local_5c;
  QArrayData *local_58;
  QArrayData *local_54;
  uint local_50;
  int local_4c;
  undefined4 *local_48;
  undefined4 *local_44;
  uint local_40;
  QArrayData *local_3c;
  QArrayData *local_38;
  QArrayData *local_34;
  uint local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  QObject::QObject((QObject *)this,param_1);
  *(undefined ***)this = &PTR_metaObject_0004a228;
  *(undefined4 **)(this + 8) = &QArrayData::shared_null;
  *(undefined4 **)(this + 0xc) = &QArrayData::shared_null;
  *(undefined4 **)(this + 0x10) = &QArrayData::shared_null;
  *(undefined4 *)(this + 0x14) = 0x7fffffff;
  *(undefined4 **)(this + 0x18) = &QHashData::shared_null;
  PsaProjectConfiguration::instance();
  PsaProjectConfiguration::imageProviderList();
  QList<ImageProviderData>::QList((QList<ImageProviderData> *)&local_3c,aQStack_64);
  local_30 = 1;
  local_34 = local_3c + (*(int *)(local_3c + 0xc) + 4) * 4;
  local_38 = local_3c + (*(int *)(local_3c + 8) + 4) * 4;
  if (local_38 != local_34) {
    do {
      puVar14 = *(undefined4 **)local_38;
      pQVar9 = (QArrayData *)*puVar14;
      if (1 < *(int *)pQVar9 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(pQVar9);
        } while (!bVar1);
        *(int *)pQVar9 = *(int *)pQVar9 + 1;
      }
      pQVar11 = (QArrayData *)puVar14[1];
      if (1 < *(int *)pQVar11 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(pQVar11);
        } while (!bVar1);
        *(int *)pQVar11 = *(int *)pQVar11 + 1;
      }
      pQVar12 = (QArrayData *)puVar14[2];
      if (1 < *(int *)pQVar12 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(pQVar12);
        } while (!bVar1);
        *(int *)pQVar12 = *(int *)pQVar12 + 1;
      }
      if (local_30 == 0) {
LAB_0002d4f0:
        iVar7 = *(int *)pQVar12;
        if (iVar7 == 0) goto LAB_0002d4fc;
LAB_0002d66c:
        if (iVar7 == -1) goto LAB_0002d50c;
        do {
          iVar7 = *(int *)pQVar12;
          bVar1 = (bool)hasExclusiveAccess(pQVar12);
        } while (!bVar1);
        *(int *)pQVar12 = iVar7 + -1;
        if (iVar7 + -1 == 0) goto LAB_0002d4fc;
        iVar7 = *(int *)pQVar11;
        if (iVar7 != 0) goto LAB_0002d69c;
LAB_0002d518:
        QArrayData::deallocate(pQVar11,2,4);
LAB_0002d528:
        iVar7 = *(int *)pQVar9;
        if (iVar7 == 0) goto LAB_0002d534;
LAB_0002d6cc:
        if (iVar7 != -1) {
          do {
            iVar7 = *(int *)pQVar9;
            bVar1 = (bool)hasExclusiveAccess(pQVar9);
          } while (!bVar1);
          *(int *)pQVar9 = iVar7 + -1;
          if (iVar7 + -1 == 0) goto LAB_0002d534;
        }
      }
      else {
        if (*(char *)(puVar14 + 3) == '\0') {
          local_30 = 0;
          goto LAB_0002d4f0;
        }
        if (1 < *(int *)pQVar9 + 1U) {
          do {
            bVar1 = (bool)hasExclusiveAccess(pQVar9);
          } while (!bVar1);
          *(int *)pQVar9 = *(int *)pQVar9 + 1;
        }
        if (*(int *)(pQVar9 + 4) < *(int *)(this + 0x14)) {
          *(int *)(this + 0x14) = *(int *)(pQVar9 + 4);
        }
        else {
          *(int *)(this + 0x14) = *(int *)(this + 0x14);
        }
        if (*(int *)pQVar9 == 0) {
LAB_0002d64c:
          QArrayData::deallocate(pQVar9,2,4);
        }
        else if (*(int *)pQVar9 != -1) {
          do {
            iVar7 = *(int *)pQVar9;
            bVar1 = (bool)hasExclusiveAccess(pQVar9);
          } while (!bVar1);
          *(int *)pQVar9 = iVar7 + -1;
          if (iVar7 + -1 == 0) goto LAB_0002d64c;
        }
        iVar7 = *(int *)pQVar12;
        local_30 = 0;
        if (iVar7 != 0) goto LAB_0002d66c;
LAB_0002d4fc:
        QArrayData::deallocate(pQVar12,2,4);
LAB_0002d50c:
        iVar7 = *(int *)pQVar11;
        if (iVar7 == 0) goto LAB_0002d518;
LAB_0002d69c:
        if (iVar7 == -1) goto LAB_0002d528;
        do {
          iVar7 = *(int *)pQVar11;
          bVar1 = (bool)hasExclusiveAccess(pQVar11);
        } while (!bVar1);
        *(int *)pQVar11 = iVar7 + -1;
        if (iVar7 + -1 == 0) goto LAB_0002d518;
        iVar7 = *(int *)pQVar9;
        if (iVar7 != 0) goto LAB_0002d6cc;
LAB_0002d534:
        QArrayData::deallocate(pQVar9,2,4);
      }
      local_30 = local_30 ^ 1;
      local_38 = local_38 + 4;
    } while ((local_30 != 0) && (local_38 != local_34));
  }
  QList<ImageProviderData>::~QList((QList<ImageProviderData> *)&local_3c);
  QList<ImageProviderData>::QList((QList<ImageProviderData> *)&local_4c,aQStack_64);
  local_40 = 1;
  local_48 = (undefined4 *)(local_4c + (*(int *)(local_4c + 8) + 4) * 4);
  local_44 = (undefined4 *)(local_4c + (*(int *)(local_4c + 0xc) + 4) * 4);
  if (local_48 != local_44) {
    do {
      puVar14 = (undefined4 *)*local_48;
      local_3c = (QArrayData *)*puVar14;
      if (1 < *(int *)local_3c + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(local_3c);
        } while (!bVar1);
        *(int *)local_3c = *(int *)local_3c + 1;
      }
      local_38 = (QArrayData *)puVar14[1];
      if (1 < *(int *)local_38 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(local_38);
        } while (!bVar1);
        *(int *)local_38 = *(int *)local_38 + 1;
      }
      local_34 = (QArrayData *)puVar14[2];
      if (1 < *(int *)local_34 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(local_34);
        } while (!bVar1);
        *(int *)local_34 = *(int *)local_34 + 1;
      }
      local_30 = CONCAT31(local_30._1_3_,*(char *)(puVar14 + 3));
      if (local_40 != 0) {
        if (*(char *)(puVar14 + 3) != '\0') {
          local_60 = (QArrayData *)&DAT_0003bfd4;
          if (1 < *(int *)local_3c + 1U) {
            do {
              bVar1 = (bool)hasExclusiveAccess(local_3c);
            } while (!bVar1);
            *(int *)local_3c = *(int *)local_3c + 1;
          }
          local_54 = local_3c;
          QString::left((int)&local_58);
          QString::toLower_helper((QString *)&local_5c);
          pQVar3 = (QString *)QString::append((QString *)&local_60);
          if (1 < *(uint *)(*(_func_void_Node_ptr_void_ptr **)(this + 0x18) + 8)) {
            uVar4 = QHashData::detach_helper
                              (*(_func_void_Node_ptr_void_ptr **)(this + 0x18),
                               QHash<QString,QHashDummyValue>::duplicateNode,
                               (int)QHash<QString,QHashDummyValue>::deleteNode2,0xc);
            p_Var5 = *(_func_void_Node_ptr **)(this + 0x18);
            if (*(int *)(p_Var5 + 8) == 0) {
LAB_0002d970:
              QHashData::free_helper(p_Var5);
            }
            else if (*(int *)(p_Var5 + 8) != -1) {
              pcVar13 = p_Var5 + 8;
              do {
                iVar7 = *(int *)pcVar13;
                bVar1 = (bool)hasExclusiveAccess(pcVar13);
              } while (!bVar1);
              *(int *)pcVar13 = iVar7 + -1;
              if (iVar7 + -1 == 0) {
                p_Var5 = *(_func_void_Node_ptr **)(this + 0x18);
                goto LAB_0002d970;
              }
            }
            *(undefined4 *)(this + 0x18) = uVar4;
          }
          piVar6 = (int *)QHash<QString,QHashDummyValue>::findNode
                                    ((QHash<QString,QHashDummyValue> *)(this + 0x18),pQVar3,
                                     &local_50);
          iVar7 = *piVar6;
          if (iVar7 == *(int *)(this + 0x18)) {
            if (*(int *)(iVar7 + 0x18) <= *(int *)(iVar7 + 0xc)) {
              QHashData::rehash(iVar7);
              piVar6 = (int *)QHash<QString,QHashDummyValue>::findNode
                                        ((QHash<QString,QHashDummyValue> *)(this + 0x18),pQVar3,
                                         &local_50);
              iVar7 = *(int *)(this + 0x18);
            }
            uVar2 = local_50;
            piVar8 = (int *)QHashData::allocateNode(iVar7);
            if (piVar8 != (int *)0x0) {
              *piVar8 = *piVar6;
              piVar8[1] = uVar2;
              piVar10 = *(int **)pQVar3;
              iVar7 = *piVar10;
              piVar8[2] = (int)piVar10;
              if (1 < iVar7 + 1U) {
                do {
                  bVar1 = (bool)hasExclusiveAccess(piVar10);
                } while (!bVar1);
                *piVar10 = *piVar10 + 1;
              }
            }
            *piVar6 = (int)piVar8;
            *(int *)(*(int *)(this + 0x18) + 0xc) = *(int *)(*(int *)(this + 0x18) + 0xc) + 1;
          }
          if (*(int *)local_5c == 0) {
LAB_0002d9b4:
            QArrayData::deallocate(local_5c,2,4);
          }
          else if (*(int *)local_5c != -1) {
            do {
              iVar7 = *(int *)local_5c;
              bVar1 = (bool)hasExclusiveAccess(local_5c);
            } while (!bVar1);
            *(int *)local_5c = iVar7 + -1;
            if (iVar7 + -1 == 0) goto LAB_0002d9b4;
          }
          if (*(int *)local_58 == 0) {
LAB_0002d9d0:
            QArrayData::deallocate(local_58,2,4);
          }
          else if (*(int *)local_58 != -1) {
            do {
              iVar7 = *(int *)local_58;
              bVar1 = (bool)hasExclusiveAccess(local_58);
            } while (!bVar1);
            *(int *)local_58 = iVar7 + -1;
            if (iVar7 + -1 == 0) goto LAB_0002d9d0;
          }
          if (*(int *)local_54 == 0) {
LAB_0002d9ec:
            QArrayData::deallocate(local_54,2,4);
          }
          else if (*(int *)local_54 != -1) {
            do {
              iVar7 = *(int *)local_54;
              bVar1 = (bool)hasExclusiveAccess(local_54);
            } while (!bVar1);
            *(int *)local_54 = iVar7 + -1;
            if (iVar7 + -1 == 0) goto LAB_0002d9ec;
          }
          if (*(int *)local_60 == 0) {
LAB_0002da08:
            QArrayData::deallocate(local_60,2,4);
          }
          else if (*(int *)local_60 != -1) {
            do {
              iVar7 = *(int *)local_60;
              bVar1 = (bool)hasExclusiveAccess(local_60);
            } while (!bVar1);
            *(int *)local_60 = iVar7 + -1;
            if (iVar7 + -1 == 0) goto LAB_0002da08;
          }
        }
        local_40 = 0;
      }
      if (*(int *)local_34 == 0) {
LAB_0002d7ac:
        QArrayData::deallocate(local_34,2,4);
      }
      else if (*(int *)local_34 != -1) {
        do {
          iVar7 = *(int *)local_34;
          bVar1 = (bool)hasExclusiveAccess(local_34);
        } while (!bVar1);
        *(int *)local_34 = iVar7 + -1;
        if (iVar7 + -1 == 0) goto LAB_0002d7ac;
      }
      if (*(int *)local_38 == 0) {
LAB_0002d7c8:
        QArrayData::deallocate(local_38,2,4);
      }
      else if (*(int *)local_38 != -1) {
        do {
          iVar7 = *(int *)local_38;
          bVar1 = (bool)hasExclusiveAccess(local_38);
        } while (!bVar1);
        *(int *)local_38 = iVar7 + -1;
        if (iVar7 + -1 == 0) goto LAB_0002d7c8;
      }
      if (*(int *)local_3c == 0) {
LAB_0002d7e4:
        QArrayData::deallocate(local_3c,2,4);
      }
      else if (*(int *)local_3c != -1) {
        do {
          iVar7 = *(int *)local_3c;
          bVar1 = (bool)hasExclusiveAccess(local_3c);
        } while (!bVar1);
        *(int *)local_3c = iVar7 + -1;
        if (iVar7 + -1 == 0) goto LAB_0002d7e4;
      }
      local_40 = local_40 ^ 1;
      local_48 = local_48 + 1;
    } while ((local_40 != 0) && (local_48 != local_44));
  }
  QList<ImageProviderData>::~QList((QList<ImageProviderData> *)&local_4c);
  *(int *)(this + 0x14) = *(int *)(this + 0x14) + 8;
  QList<ImageProviderData>::~QList((QList<ImageProviderData> *)aQStack_64);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== instance @ 0002dd40 size=228

/* DynamicImageSwitcher::instance() */

void DynamicImageSwitcher::instance(void)

{
  int iVar1;
  int iVar2;
  DynamicImageSwitcher *pDVar3;
  
  iVar1 = __stack_chk_guard;
  if (((DAT_0004aee4 & 1) == 0) && (iVar2 = __cxa_guard_acquire(&DAT_0004aee4), iVar2 != 0)) {
    pDVar3 = operator_new(0x1c);
    DynamicImageSwitcher(pDVar3,(QObject *)0x0);
    if (pDVar3 == (DynamicImageSwitcher *)0x0) {
      DAT_0004aee8 = 0;
    }
    else {
      DAT_0004aee8 = QtSharedPointer::ExternalRefCountData::getAndRef((QObject *)pDVar3);
    }
    DAT_0004aeec = pDVar3;
    __cxa_guard_release(&DAT_0004aee4);
    __aeabi_atexit(&DAT_0004aee8,QPointer<DynamicImageSwitcher>::~QPointer,&DAT_0004ae84);
  }
  pDVar3 = (DynamicImageSwitcher *)0x0;
  if ((DAT_0004aee8 != 0) && (pDVar3 = (DynamicImageSwitcher *)0x0, *(int *)(DAT_0004aee8 + 4) != 0)
     ) {
    pDVar3 = DAT_0004aeec;
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(pDVar3);
  }
  return;
}



//==== dynamicimageswitcher_singletontype_provider @ 0002de64 size=64

/* WARNING: Removing unreachable block (ram,0x0002dea0) */
/* DynamicImageSwitcher::dynamicimageswitcher_singletontype_provider(QQmlEngine*, QJSEngine*) */

void DynamicImageSwitcher::dynamicimageswitcher_singletontype_provider
               (QQmlEngine *param_1,QJSEngine *param_2)

{
  instance();
  return;
}



//==== exists @ 0002deac size=328

/* DynamicImageSwitcher::exists(QString const&) */

void __thiscall DynamicImageSwitcher::exists(DynamicImageSwitcher *this,QString *param_1)

{
  bool bVar1;
  QString *pQVar2;
  undefined4 uVar3;
  int iVar4;
  QArrayData *local_2c;
  QArrayData *local_28;
  QFile aQStack_24 [8];
  int local_1c;
  
  local_2c = *(QArrayData **)param_1;
  local_1c = __stack_chk_guard;
  if (1 < *(int *)local_2c + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(local_2c);
    } while (!bVar1);
    *(int *)local_2c = *(int *)local_2c + 1;
  }
  local_28 = (QArrayData *)&DAT_0003c018;
  pQVar2 = (QString *)QString::remove(&local_2c,&local_28,1);
  QFile::QFile(aQStack_24,pQVar2);
  uVar3 = QFile::exists();
  QFile::~QFile(aQStack_24);
  if (*(int *)local_28 == 0) {
LAB_0002df54:
    QArrayData::deallocate(local_28,2,4);
  }
  else if (*(int *)local_28 != -1) {
    do {
      iVar4 = *(int *)local_28;
      bVar1 = (bool)hasExclusiveAccess(local_28);
    } while (!bVar1);
    *(int *)local_28 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_0002df54;
  }
  if (*(int *)local_2c != 0) {
    if (*(int *)local_2c == -1) goto LAB_0002df7c;
    do {
      iVar4 = *(int *)local_2c;
      bVar1 = (bool)hasExclusiveAccess(local_2c);
    } while (!bVar1);
    *(int *)local_2c = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0002df7c;
  }
  QArrayData::deallocate(local_2c,2,4);
LAB_0002df7c:
  if (local_1c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar3);
  }
  return;
}



//==== ~QPointer @ 0002e020 size=124

/* QPointer<DynamicImageSwitcher>::~QPointer() */

void __thiscall QPointer<DynamicImageSwitcher>::~QPointer(QPointer<DynamicImageSwitcher> *this)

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



//==== duplicateNode @ 0002e0a4 size=128

/* QHash<QString, QHashDummyValue>::duplicateNode(QHashData::Node*, void*) */

void QHash<QString,QHashDummyValue>::duplicateNode(Node *param_1,void *param_2)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  int *piVar4;
  undefined4 uVar5;
  
  iVar2 = __stack_chk_guard;
  if (param_2 != (void *)0x0) {
    uVar5 = *(undefined4 *)(param_1 + 4);
    *(undefined4 *)param_2 = 0;
    piVar4 = *(int **)(param_1 + 8);
    *(undefined4 *)((int)param_2 + 4) = uVar5;
    iVar3 = *piVar4;
    *(int **)((int)param_2 + 8) = piVar4;
    if (1 < iVar3 + 1U) {
      do {
        bVar1 = (bool)hasExclusiveAccess(piVar4);
      } while (!bVar1);
      *piVar4 = *piVar4 + 1;
    }
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== deleteNode2 @ 0002e12c size=160

/* QHash<QString, QHashDummyValue>::deleteNode2(QHashData::Node*) */

void QHash<QString,QHashDummyValue>::deleteNode2(Node *param_1)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  QArrayData *pQVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar4 = *(QArrayData **)(param_1 + 8);
  if (*(int *)pQVar4 == 0) {
LAB_0002e15c:
    if (iVar2 == __stack_chk_guard) {
      QArrayData::deallocate(pQVar4,2,4);
      return;
    }
  }
  else {
    if (*(int *)pQVar4 != -1) {
      do {
        iVar3 = *(int *)pQVar4;
        bVar1 = (bool)hasExclusiveAccess(pQVar4);
      } while (!bVar1);
      *(int *)pQVar4 = iVar3 + -1;
      if (iVar3 + -1 == 0) {
        pQVar4 = *(QArrayData **)(param_1 + 8);
        goto LAB_0002e15c;
      }
    }
    if (iVar2 == __stack_chk_guard) {
      return;
    }
  }
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail();
}



//==== findNode @ 0002e1d4 size=260

/* QHash<QString, QHashDummyValue>::findNode(QString const&, unsigned int*) const */

void __thiscall
QHash<QString,QHashDummyValue>::findNode
          (QHash<QString,QHashDummyValue> *this,QString *param_1,uint *param_2)

{
  int iVar1;
  uint uVar2;
  int extraout_r1;
  int iVar3;
  int iVar4;
  QHash<QString,QHashDummyValue> *pQVar5;
  uint uVar6;
  
  iVar1 = __stack_chk_guard;
  iVar4 = *(int *)this;
  iVar3 = *(int *)(iVar4 + 0x18);
  if (iVar3 == 0) {
    if (param_2 != (uint *)0x0) {
      uVar2 = qHash(param_1,*(uint *)(iVar4 + 0x1c));
LAB_0002e228:
      *param_2 = uVar2;
      iVar3 = *(int *)(iVar4 + 0x18);
      if (iVar3 != 0) goto LAB_0002e270;
    }
    pQVar5 = this;
  }
  else {
    uVar2 = qHash(param_1,*(uint *)(iVar4 + 0x1c));
    if (param_2 != (uint *)0x0) goto LAB_0002e228;
LAB_0002e270:
    __aeabi_uidivmod(uVar2,iVar3);
    iVar3 = *(int *)(*(int *)(iVar4 + 4) + extraout_r1 * 4);
    pQVar5 = (QHash<QString,QHashDummyValue> *)(*(int *)(iVar4 + 4) + extraout_r1 * 4);
    if (iVar4 != iVar3) {
      uVar6 = *(uint *)(iVar3 + 4);
      while ((uVar2 != uVar6 || (iVar3 = operator==(param_1,(QString *)(iVar3 + 8)), iVar3 == 0))) {
        pQVar5 = *(QHash<QString,QHashDummyValue> **)pQVar5;
        iVar3 = *(int *)pQVar5;
        if (iVar3 == *(int *)this) break;
        uVar6 = *(uint *)(iVar3 + 4);
      }
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(pQVar5);
  }
  return;
}



//==== ~SystemInfo @ 0002e2e0 size=308

/* SystemInfo::~SystemInfo() */

void __thiscall SystemInfo::~SystemInfo(SystemInfo *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 0x10);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_0004a288;
  if (iVar4 == 0) {
LAB_0002e324:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (iVar4 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x10);
      goto LAB_0002e324;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0xc);
  if (*(int *)pQVar3 == 0) {
LAB_0002e340:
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
      goto LAB_0002e340;
    }
  }
  pQVar3 = *(QArrayData **)(this + 8);
  if (*(int *)pQVar3 != 0) {
    if (*(int *)pQVar3 == -1) goto LAB_0002e368;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0002e368;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0002e368:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~SystemInfo @ 0002e420 size=80

/* SystemInfo::~SystemInfo() */

void __thiscall SystemInfo::~SystemInfo(SystemInfo *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  ~SystemInfo(this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== SystemInfo @ 0002e478 size=108

/* SystemInfo::SystemInfo(QObject*) */

void __thiscall SystemInfo::SystemInfo(SystemInfo *this,QObject *param_1)

{
  int iVar1;
  int iVar2;
  
  iVar1 = __stack_chk_guard;
  QObject::QObject((QObject *)this,param_1);
  iVar2 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_0004a288;
  *(undefined4 **)(this + 8) = &QArrayData::shared_null;
  *(undefined4 **)(this + 0xc) = &QArrayData::shared_null;
  *(undefined4 **)(this + 0x10) = &QArrayData::shared_null;
  if (iVar1 != iVar2) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== instance @ 0002e4f4 size=220

/* SystemInfo::instance() */

void SystemInfo::instance(void)

{
  int iVar1;
  int iVar2;
  SystemInfo *pSVar3;
  
  iVar1 = __stack_chk_guard;
  if (((DAT_0004aef0 & 1) == 0) && (iVar2 = __cxa_guard_acquire(), iVar2 != 0)) {
    pSVar3 = operator_new(0x14);
    SystemInfo(pSVar3,(QObject *)0x0);
    if (pSVar3 == (SystemInfo *)0x0) {
      DAT_0004aef4 = 0;
    }
    else {
      DAT_0004aef4 = QtSharedPointer::ExternalRefCountData::getAndRef((QObject *)pSVar3);
    }
    DAT_0004aef8 = pSVar3;
    __cxa_guard_release(&DAT_0004aef0);
    __aeabi_atexit(&DAT_0004aef4,QPointer<SystemInfo>::~QPointer,&DAT_0004ae84);
  }
  pSVar3 = (SystemInfo *)0x0;
  if ((DAT_0004aef4 != 0) && (pSVar3 = (SystemInfo *)0x0, *(int *)(DAT_0004aef4 + 4) != 0)) {
    pSVar3 = DAT_0004aef8;
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(pSVar3);
  }
  return;
}



//==== systemInfo_singletontype_provider @ 0002e60c size=64

/* WARNING: Removing unreachable block (ram,0x0002e648) */
/* SystemInfo::systemInfo_singletontype_provider(QQmlEngine*, QJSEngine*) */

void SystemInfo::systemInfo_singletontype_provider(QQmlEngine *param_1,QJSEngine *param_2)

{
  instance();
  return;
}



//==== universeName @ 0002e654 size=104

/* SystemInfo::universeName() const */

void SystemInfo::universeName(void)

{
  bool bVar1;
  int iVar2;
  undefined4 *in_r0;
  int in_r1;
  int *piVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  piVar3 = *(int **)(in_r1 + 8);
  iVar4 = *piVar3;
  *in_r0 = piVar3;
  if (1 < iVar4 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(piVar3);
    } while (!bVar1);
    *piVar3 = *piVar3 + 1;
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== setUniverseName @ 0002e6c4 size=136

/* SystemInfo::setUniverseName(QString const&) */

void __thiscall SystemInfo::setUniverseName(SystemInfo *this,QString *param_1)

{
  int iVar1;
  int iVar2;
  QString *this_00;
  
  iVar1 = __stack_chk_guard;
  this_00 = (QString *)(this + 8);
  iVar2 = operator==(this_00,param_1);
  if (iVar2 == 0) {
    QString::operator=(this_00,param_1);
    if (iVar1 == __stack_chk_guard) {
      universeNameChanged(this,this_00);
      return;
    }
  }
  else if (iVar1 == __stack_chk_guard) {
    return;
  }
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail();
}



//==== carlineNumber @ 0002e754 size=104

/* SystemInfo::carlineNumber() const */

void SystemInfo::carlineNumber(void)

{
  bool bVar1;
  int iVar2;
  undefined4 *in_r0;
  int in_r1;
  int *piVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  piVar3 = *(int **)(in_r1 + 0xc);
  iVar4 = *piVar3;
  *in_r0 = piVar3;
  if (1 < iVar4 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(piVar3);
    } while (!bVar1);
    *piVar3 = *piVar3 + 1;
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== setCarlineNumber @ 0002e7c4 size=136

/* SystemInfo::setCarlineNumber(QString const&) */

void __thiscall SystemInfo::setCarlineNumber(SystemInfo *this,QString *param_1)

{
  int iVar1;
  int iVar2;
  QString *this_00;
  
  iVar1 = __stack_chk_guard;
  this_00 = (QString *)(this + 0xc);
  iVar2 = operator==(this_00,param_1);
  if (iVar2 == 0) {
    QString::operator=(this_00,param_1);
    if (iVar1 == __stack_chk_guard) {
      carlineNumberChanged(this,this_00);
      return;
    }
  }
  else if (iVar1 == __stack_chk_guard) {
    return;
  }
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail();
}



//==== brandName @ 0002e854 size=104

/* SystemInfo::brandName() const */

void SystemInfo::brandName(void)

{
  bool bVar1;
  int iVar2;
  undefined4 *in_r0;
  int in_r1;
  int *piVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  piVar3 = *(int **)(in_r1 + 0x10);
  iVar4 = *piVar3;
  *in_r0 = piVar3;
  if (1 < iVar4 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(piVar3);
    } while (!bVar1);
    *piVar3 = *piVar3 + 1;
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== setBrandName @ 0002e8c4 size=136

/* SystemInfo::setBrandName(QString const&) */

void __thiscall SystemInfo::setBrandName(SystemInfo *this,QString *param_1)

{
  int iVar1;
  int iVar2;
  QString *this_00;
  
  iVar1 = __stack_chk_guard;
  this_00 = (QString *)(this + 0x10);
  iVar2 = operator==(this_00,param_1);
  if (iVar2 == 0) {
    QString::operator=(this_00,param_1);
    if (iVar1 == __stack_chk_guard) {
      brandNameChanged(this,this_00);
      return;
    }
  }
  else if (iVar1 == __stack_chk_guard) {
    return;
  }
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail();
}



//==== ~QPointer @ 0002e954 size=124

/* QPointer<SystemInfo>::~QPointer() */

void __thiscall QPointer<SystemInfo>::~QPointer(QPointer<SystemInfo> *this)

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



//==== createOrAttach @ 0002e9d8 size=736

/* ImageCache::createOrAttach() */

void __thiscall ImageCache::createOrAttach(ImageCache *this)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  void *__s;
  undefined4 uVar4;
  QTextStream *local_3c;
  QArrayData *local_38;
  QArrayData *local_34;
  undefined4 local_30;
  int local_2c;
  int local_28;
  int local_24;
  char *local_20;
  int local_1c;
  
  local_1c = __stack_chk_guard;
  iVar2 = QSharedMemory::isAttached();
  if ((iVar2 != 0) || (iVar2 = QSharedMemory::attach(this,1), iVar2 != 0)) {
    uVar4 = 1;
    goto LAB_0002ea0c;
  }
  iVar3 = QSharedMemory::error();
  local_2c = iVar2;
  local_28 = iVar2;
  local_24 = iVar2;
  if (iVar3 == 5) {
    local_20 = s_default_0003b624;
    local_30 = 2;
    QMessageLogger::info();
    local_34 = (QArrayData *)&DAT_0003c0d8;
    QDebug::putString((QChar *)&local_38,0x3c0e8);
    if (*(QTextStream *)(local_38 + 0x14) != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)local_38,' ');
    }
    if (*(int *)local_34 == 0) {
LAB_0002ec04:
      QArrayData::deallocate(local_34,2,4);
    }
    else if (*(int *)local_34 != -1) {
      do {
        iVar2 = *(int *)local_34;
        bVar1 = (bool)hasExclusiveAccess(local_34);
      } while (!bVar1);
      *(int *)local_34 = iVar2 + -1;
      if (iVar2 + -1 == 0) goto LAB_0002ec04;
    }
    QDebug::~QDebug((QDebug *)&local_38);
    uVar4 = QSharedMemory::create
                      (this,*(int *)(CACHED_IMAGES_PROPERTIES + *(int *)(this + 0xc) * 0xc) * 6 +
                            100);
    __s = (void *)QSharedMemory::data();
    *(undefined1 *)((int)__s + 0x15) = 0;
    *(undefined1 *)((int)__s + 0x16) = 0;
    *(undefined1 *)((int)__s + 0x17) = 0;
    *(undefined1 *)((int)__s + 0x18) = 0;
    *(undefined1 *)((int)__s + 0x19) = 0;
    *(undefined1 *)((int)__s + 0x1a) = 0;
    memset(__s,0,0x15);
    goto LAB_0002ea0c;
  }
  local_20 = s_default_0003b624;
  local_30 = 2;
  QMessageLogger::warning();
  local_38 = (QArrayData *)&DAT_0003c148;
  QDebug::putString((QChar *)&local_3c,0x3c158);
  if (local_3c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_3c,' ');
  }
  QSharedMemory::errorString();
  QDebug::putString((QChar *)&local_3c,(uint)(local_34 + *(int *)(local_34 + 0xc)));
  if (local_3c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_3c,' ');
  }
  if (*(int *)local_34 == 0) {
LAB_0002eaf4:
    QArrayData::deallocate(local_34,2,4);
  }
  else if (*(int *)local_34 != -1) {
    do {
      iVar2 = *(int *)local_34;
      bVar1 = (bool)hasExclusiveAccess(local_34);
    } while (!bVar1);
    *(int *)local_34 = iVar2 + -1;
    if (iVar2 + -1 == 0) goto LAB_0002eaf4;
  }
  if (*(int *)local_38 == 0) {
LAB_0002eb10:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar2 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar2 + -1;
    if (iVar2 + -1 == 0) goto LAB_0002eb10;
  }
  QDebug::~QDebug((QDebug *)&local_3c);
  uVar4 = 0;
LAB_0002ea0c:
  if (local_1c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar4);
  }
  return;
}



//==== load @ 0002ed08 size=436

/* ImageCache::load(unsigned int) */

void ImageCache::load(uint param_1)

{
  QTextStream QVar1;
  bool bVar2;
  QTextStream *this;
  int iVar3;
  ImageCache *in_r1;
  uint in_r2;
  undefined4 uVar4;
  undefined4 uVar5;
  QTextStream *local_48;
  QArrayData *local_44;
  undefined4 local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  *(undefined4 *)param_1 = 0;
  *(undefined4 *)(param_1 + 4) = 0;
  local_2c = __stack_chk_guard;
  *(undefined4 *)(param_1 + 8) = 0;
  *(undefined4 *)(param_1 + 0xc) = 0;
  iVar3 = createOrAttach(in_r1);
  if (iVar3 == 0) goto LAB_0002ed58;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  local_30 = s_default_0003b624;
  local_40 = 2;
  QMessageLogger::info();
  this = local_48;
  QString::fromUtf8_helper((char *)&local_44,0x3c814);
  QTextStream::operator<<(this,(QString *)&local_44);
  if (*(int *)local_44 == 0) {
LAB_0002ee80:
    QArrayData::deallocate(local_44,2,4);
    QVar1 = local_48[0x14];
  }
  else {
    if (*(int *)local_44 != -1) {
      do {
        iVar3 = *(int *)local_44;
        bVar2 = (bool)hasExclusiveAccess(local_44);
      } while (!bVar2);
      *(int *)local_44 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002ee80;
    }
    QVar1 = local_48[0x14];
  }
  if (QVar1 != (QTextStream)0x0) {
    QTextStream::operator<<(local_48,' ');
  }
  QTextStream::operator<<(local_48,in_r2);
  if (local_48[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_48,' ');
  }
  QDebug::~QDebug((QDebug *)&local_48);
  iVar3 = QSharedMemory::data();
  iVar3 = iVar3 + in_r2 * 0xc;
  uVar5 = *(undefined4 *)(iVar3 + 0x20);
  uVar4 = *(undefined4 *)(iVar3 + 0x1c);
  *(undefined4 *)(param_1 + 8) = *(undefined4 *)(iVar3 + 0x24);
  *(undefined4 *)param_1 = uVar4;
  *(undefined4 *)(param_1 + 4) = uVar5;
  iVar3 = QSharedMemory::data();
  *(uint *)(param_1 + 0xc) =
       *(int *)(CACHED_IMAGES_PROPERTIES + *(int *)(in_r1 + 0xc) * 0xc) * in_r2 + iVar3 + 100;
LAB_0002ed58:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== setAmbiance @ 0002eee8 size=488

/* ImageCache::setAmbiance(QString const&) */

void __thiscall ImageCache::setAmbiance(ImageCache *this,QString *param_1)

{
  bool bVar1;
  int iVar2;
  char *__dest;
  QTextStream *local_38;
  QArrayData *local_34;
  QArrayData *local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  char *local_20;
  int local_1c;
  
  local_1c = __stack_chk_guard;
  iVar2 = createOrAttach(this);
  if (iVar2 == 0) goto LAB_0002ef1c;
  local_30 = (QArrayData *)&DAT_00000002;
  local_20 = s_default_0003b624;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  QMessageLogger::info();
  local_34 = (QArrayData *)&DAT_0003c1e0;
  QDebug::putString((QChar *)&local_38,0x3c1f0);
  if (local_38[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_38,' ');
  }
  QDebug::putString((QChar *)&local_38,*(int *)param_1 + *(int *)(*(int *)param_1 + 0xc));
  if (local_38[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_38,' ');
  }
  if (*(int *)local_34 == 0) {
LAB_0002f078:
    QArrayData::deallocate(local_34,2,4);
  }
  else if (*(int *)local_34 != -1) {
    do {
      iVar2 = *(int *)local_34;
      bVar1 = (bool)hasExclusiveAccess(local_34);
    } while (!bVar1);
    *(int *)local_34 = iVar2 + -1;
    if (iVar2 + -1 == 0) goto LAB_0002f078;
  }
  QDebug::~QDebug((QDebug *)&local_38);
  __dest = (char *)QSharedMemory::data();
  QString::toLocal8Bit_helper((QChar *)&local_30,*(int *)param_1 + *(int *)(*(int *)param_1 + 0xc));
  strncpy(__dest,(char *)(local_30 + *(int *)(local_30 + 0xc)),0x14);
  if (*(int *)local_30 == 0) {
LAB_0002f048:
    QArrayData::deallocate(local_30,1,4);
  }
  else if (*(int *)local_30 != -1) {
    do {
      iVar2 = *(int *)local_30;
      bVar1 = (bool)hasExclusiveAccess(local_30);
    } while (!bVar1);
    *(int *)local_30 = iVar2 + -1;
    if (iVar2 + -1 == 0) goto LAB_0002f048;
  }
  __dest[0x15] = '\0';
  __dest[0x16] = '\0';
  __dest[0x17] = '\0';
  __dest[0x18] = '\0';
  __dest[0x19] = '\0';
  __dest[0x1a] = '\0';
LAB_0002ef1c:
  if (local_1c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== ambiance @ 0002f0f4 size=228

/* ImageCache::ambiance() */

void ImageCache::ambiance(void)

{
  bool bVar1;
  undefined4 *in_r0;
  int iVar2;
  char *__s;
  QArrayData *pQVar3;
  ImageCache *in_r1;
  QArrayData *local_18;
  int local_14;
  
  local_14 = __stack_chk_guard;
  *in_r0 = &DAT_0003c228;
  iVar2 = createOrAttach(in_r1);
  if (iVar2 == 0) goto LAB_0002f13c;
  __s = (char *)QSharedMemory::data();
  if (__s != (char *)0x0) {
    strlen(__s);
  }
  QString::fromUtf8_helper((char *)&local_18,(int)__s);
  pQVar3 = (QArrayData *)*in_r0;
  iVar2 = *(int *)pQVar3;
  *in_r0 = local_18;
  local_18 = pQVar3;
  if (iVar2 != 0) {
    if (iVar2 == -1) goto LAB_0002f13c;
    do {
      iVar2 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar2 + -1;
    if (iVar2 + -1 != 0) goto LAB_0002f13c;
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0002f13c:
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== isCached @ 0002f1f0 size=96

/* ImageCache::isCached(unsigned int) */

void __thiscall ImageCache::isCached(ImageCache *this,uint param_1)

{
  int iVar1;
  undefined1 uVar2;
  int iVar3;
  
  iVar1 = __stack_chk_guard;
  iVar3 = createOrAttach(this);
  uVar2 = 0;
  if (iVar3 != 0) {
    iVar3 = QSharedMemory::data();
    uVar2 = *(undefined1 *)(iVar3 + param_1 + 0x15);
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(uVar2);
  }
  return;
}



//==== ImageCache @ 0002f258 size=1188

/* ImageCache::ImageCache() */

void __thiscall ImageCache::ImageCache(ImageCache *this)

{
  bool bVar1;
  QDebug *pQVar2;
  undefined4 uVar3;
  int iVar4;
  QDebug *this_00;
  int local_5c;
  QTextStream *local_58;
  QArrayData *local_54;
  QArrayData *local_50;
  QArrayData *local_4c;
  undefined *local_48 [2];
  QArrayData *local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_40 = (QArrayData *)&DAT_0003c23c;
  local_2c = __stack_chk_guard;
  QSharedMemory::QSharedMemory((QSharedMemory *)this,(QString *)&local_40,(QObject *)0x0);
  if (*(int *)local_40 == 0) {
LAB_0002f2ac:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar4 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_0002f2ac;
  }
  local_40 = (QArrayData *)&DAT_0003c29c;
  QSystemSemaphore::QSystemSemaphore((QSystemSemaphore *)(this + 8),(QString *)&local_40,1,0);
  if (*(int *)local_40 == 0) {
LAB_0002f2f0:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar4 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_0002f2f0;
  }
  *(undefined4 *)(this + 0xc) = 2;
  QGuiApplication::screens();
  if ((*(int *)(local_5c + 0xc) + 4) * 4 + (*(int *)(local_5c + 8) + 4) * -4 == 0) {
    this_00 = (QDebug *)&local_54;
    local_30 = s_default_0003b624;
    local_40 = (QArrayData *)0x2;
    local_3c = 0;
    local_38 = 0;
    local_34 = 0;
    QMessageLogger::warning();
    local_50 = (QArrayData *)&DAT_0003c3a0;
    pQVar2 = (QDebug *)QDebug::operator<<(this_00,(QString *)&local_50);
    pQVar2 = (QDebug *)
             QDebug::operator<<(pQVar2,*(int *)(CACHED_IMAGES_PROPERTIES +
                                               *(int *)(this + 0xc) * 0xc + 8));
    local_4c = (QArrayData *)&DAT_0003c438;
    pQVar2 = (QDebug *)QDebug::operator<<(pQVar2,(QString *)&local_4c);
    pQVar2 = (QDebug *)
             QDebug::operator<<(pQVar2,*(int *)(CACHED_IMAGES_PROPERTIES +
                                               *(int *)(this + 0xc) * 0xc + 4));
    local_48[0] = &DAT_0003c450;
    QDebug::operator<<(pQVar2,(QString *)local_48);
    QString::~QString((QString *)local_48);
    QString::~QString((QString *)&local_4c);
    QString::~QString((QString *)&local_50);
    goto LAB_0002f4e0;
  }
  QScreen::availableSize();
  if (local_48[0] == (undefined *)0x320) {
    uVar3 = 0;
  }
  else if (local_48[0] == (undefined *)0x500) {
    uVar3 = 1;
  }
  else {
    uVar3 = 2;
  }
  this_00 = (QDebug *)&local_58;
  *(undefined4 *)(this + 0xc) = uVar3;
  local_30 = s_default_0003b624;
  local_40 = (QArrayData *)0x2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::info();
  local_54 = (QArrayData *)&DAT_0003c304;
  QDebug::putString((QChar *)this_00,0x3c314);
  if (local_58[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_58,' ');
  }
  QTextStream::operator<<
            (local_58,*(int *)(CACHED_IMAGES_PROPERTIES + *(int *)(this + 0xc) * 0xc + 8));
  if (local_58[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_58,' ');
  }
  local_50 = (QArrayData *)&DAT_0003c368;
  QDebug::putString((QChar *)this_00,0x3c378);
  if (local_58[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_58,' ');
  }
  QTextStream::operator<<
            (local_58,*(int *)(CACHED_IMAGES_PROPERTIES + *(int *)(this + 0xc) * 0xc + 4));
  if (local_58[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_58,' ');
  }
  local_4c = (QArrayData *)&DAT_0003c380;
  QDebug::putString((QChar *)this_00,0x3c390);
  if (local_58[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_58,' ');
  }
  if (*(int *)local_4c == 0) {
LAB_0002f568:
    QArrayData::deallocate(local_4c,2,4);
    iVar4 = *(int *)local_50;
    if (iVar4 != 0) goto LAB_0002f584;
LAB_0002f4b8:
    QArrayData::deallocate(local_50,2,4);
  }
  else {
    if (*(int *)local_4c != -1) {
      do {
        iVar4 = *(int *)local_4c;
        bVar1 = (bool)hasExclusiveAccess(local_4c);
      } while (!bVar1);
      *(int *)local_4c = iVar4 + -1;
      if (iVar4 + -1 == 0) goto LAB_0002f568;
    }
    iVar4 = *(int *)local_50;
    if (iVar4 == 0) goto LAB_0002f4b8;
LAB_0002f584:
    if (iVar4 != -1) {
      do {
        iVar4 = *(int *)local_50;
        bVar1 = (bool)hasExclusiveAccess(local_50);
      } while (!bVar1);
      *(int *)local_50 = iVar4 + -1;
      if (iVar4 + -1 == 0) goto LAB_0002f4b8;
    }
  }
  if (*(int *)local_54 != 0) {
    if (*(int *)local_54 == -1) goto LAB_0002f4e0;
    do {
      iVar4 = *(int *)local_54;
      bVar1 = (bool)hasExclusiveAccess(local_54);
    } while (!bVar1);
    *(int *)local_54 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_0002f4e0;
  }
  QArrayData::deallocate(local_54,2,4);
LAB_0002f4e0:
  QDebug::~QDebug(this_00);
  QList<QScreen*>::~QList((QList<QScreen*> *)&local_5c);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== instance @ 0002f7c0 size=160

/* ImageCache::instance() */

void ImageCache::instance(void)

{
  int iVar1;
  int iVar2;
  
  iVar1 = __stack_chk_guard;
  if (((DAT_0004aefc & 1) == 0) && (iVar2 = __cxa_guard_acquire(&DAT_0004aefc), iVar2 != 0)) {
    ImageCache((ImageCache *)&DAT_0004af00);
    __cxa_guard_release(&DAT_0004aefc);
    __aeabi_atexit(&DAT_0004af00,~ImageCache,&DAT_0004ae84);
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(&DAT_0004af00);
  }
  return;
}



//==== save @ 0002f890 size=1096

/* ImageCache::save(QImage const&, unsigned int) */

void __thiscall ImageCache::save(ImageCache *this,QImage *param_1,uint param_2)

{
  QTextStream QVar1;
  bool bVar2;
  QTextStream *this_00;
  int iVar3;
  int iVar4;
  int iVar5;
  undefined4 uVar6;
  void *pvVar7;
  size_t sVar8;
  QDebug *pQVar9;
  QDebug aQStack_60 [4];
  QTextStream *local_5c;
  QArrayData *local_58;
  undefined4 local_54;
  QArrayData *local_50 [3];
  undefined4 local_44;
  undefined4 local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  iVar3 = createOrAttach(this);
  if (iVar3 == 0) goto LAB_0002f8c8;
  local_40 = 2;
  local_30 = s_default_0003b624;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::info();
  local_58 = (QArrayData *)&DAT_0003c470;
  QDebug::putString((QChar *)&local_5c,0x3c480);
  if (local_5c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_5c,' ');
  }
  QTextStream::operator<<(local_5c,param_2);
  if (local_5c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_5c,' ');
  }
  this_00 = local_5c;
  QString::fromUtf8_helper((char *)local_50,0x3c83c);
  QTextStream::operator<<(this_00,(QString *)local_50);
  if (*(int *)local_50[0] == 0) {
LAB_0002facc:
    QArrayData::deallocate(local_50[0],2,4);
    QVar1 = local_5c[0x14];
  }
  else {
    if (*(int *)local_50[0] != -1) {
      do {
        iVar3 = *(int *)local_50[0];
        bVar2 = (bool)hasExclusiveAccess(local_50[0]);
      } while (!bVar2);
      *(int *)local_50[0] = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_0002facc;
    }
    QVar1 = local_5c[0x14];
  }
  if (QVar1 != (QTextStream)0x0) {
    QTextStream::operator<<(local_5c,' ');
  }
  iVar3 = QImage::byteCount();
  QTextStream::operator<<(local_5c,iVar3);
  if (local_5c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_5c,' ');
  }
  if (*(int *)local_58 == 0) {
LAB_0002fa00:
    QArrayData::deallocate(local_58,2,4);
  }
  else if (*(int *)local_58 != -1) {
    do {
      iVar3 = *(int *)local_58;
      bVar2 = (bool)hasExclusiveAccess(local_58);
    } while (!bVar2);
    *(int *)local_58 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0002fa00;
  }
  QDebug::~QDebug((QDebug *)&local_5c);
  iVar3 = QSharedMemory::data();
  iVar4 = QSharedMemory::data();
  iVar5 = QImage::byteCount();
  if (*(int *)(CACHED_IMAGES_PROPERTIES + *(int *)(this + 0xc) * 0xc) < iVar5) {
    QImage::QImage((QImage *)local_50);
    local_30 = s_default_0003b624;
    local_40 = 2;
    local_3c = 0;
    local_38 = 0;
    local_34 = 0;
    QMessageLogger::warning();
    local_5c = (QTextStream *)&DAT_0003c4c0;
    pQVar9 = (QDebug *)QDebug::operator<<(aQStack_60,(QString *)&local_5c);
    iVar5 = QImage::byteCount();
    pQVar9 = (QDebug *)QDebug::operator<<(pQVar9,iVar5);
    local_58 = (QArrayData *)&DAT_0003c530;
    QDebug::operator<<(pQVar9,(QString *)&local_58);
    QString::~QString((QString *)&local_58);
    QString::~QString((QString *)&local_5c);
    QDebug::~QDebug(aQStack_60);
    local_54 = *(undefined4 *)(CACHED_IMAGES_PROPERTIES + *(int *)(this + 0xc) * 0xc + 4);
    local_58 = *(QArrayData **)(CACHED_IMAGES_PROPERTIES + *(int *)(this + 0xc) * 0xc + 8);
    QImage::scaled(&local_40,param_1,(QString *)&local_58,0,0);
    uVar6 = local_34;
    local_34 = local_44;
    local_44 = uVar6;
    QImage::~QImage((QImage *)&local_40);
    *(undefined1 *)(iVar3 + param_2 + 0x15) = 1;
    uVar6 = QImage::width();
    *(undefined4 *)(param_2 * 0xc + iVar3 + 0x1c) = uVar6;
    uVar6 = QImage::height();
    *(undefined4 *)(param_2 * 0xc + iVar3 + 0x20) = uVar6;
    uVar6 = QImage::byteCount();
    iVar5 = *(int *)(this + 0xc);
    *(undefined4 *)(param_2 * 0xc + iVar3 + 0x24) = uVar6;
    iVar3 = *(int *)(CACHED_IMAGES_PROPERTIES + iVar5 * 0xc);
    pvVar7 = (void *)QImage::constBits();
    sVar8 = QImage::byteCount();
    memcpy((void *)(iVar3 * param_2 + iVar4 + 100),pvVar7,sVar8);
    QImage::~QImage((QImage *)local_50);
  }
  else {
    *(undefined1 *)(iVar3 + param_2 + 0x15) = 1;
    uVar6 = QImage::width();
    iVar3 = iVar3 + param_2 * 0xc;
    *(undefined4 *)(iVar3 + 0x1c) = uVar6;
    uVar6 = QImage::height();
    *(undefined4 *)(iVar3 + 0x20) = uVar6;
    uVar6 = QImage::byteCount();
    iVar5 = *(int *)(this + 0xc);
    *(undefined4 *)(iVar3 + 0x24) = uVar6;
    iVar3 = *(int *)(CACHED_IMAGES_PROPERTIES + iVar5 * 0xc);
    pvVar7 = (void *)QImage::constBits();
    sVar8 = QImage::byteCount();
    memcpy((void *)(iVar3 * param_2 + iVar4 + 100),pvVar7,sVar8);
  }
LAB_0002f8c8:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== retrieve @ 0002fd48 size=1996

/* ImageCache::retrieve(QString const&, QString const&) */

void ImageCache::retrieve(QString *param_1,QString *param_2)

{
  bool bVar1;
  size_t sVar2;
  int iVar3;
  QString *in_r2;
  QString *in_r3;
  undefined4 uVar4;
  uint uVar5;
  undefined **ppuVar6;
  char *__s;
  int iVar7;
  QTextStream *local_7c;
  QDebug aQStack_78 [4];
  QTextStream *local_74;
  QArrayData *local_70;
  undefined4 local_6c;
  undefined4 local_64;
  QArrayData *local_60 [4];
  QArrayData *local_50 [3];
  undefined4 local_44;
  QArrayData *local_40;
  int local_3c;
  int local_38;
  int local_34;
  char *local_30;
  int local_2c;
  
  uVar5 = 0;
  local_2c = __stack_chk_guard;
  QImage::QImage((QImage *)param_1);
  ppuVar6 = &PTR_DAT_0004a06c;
LAB_0002fdb8:
  ppuVar6 = ppuVar6 + 1;
  __s = *ppuVar6;
  if (__s == (char *)0x0) {
    sVar2 = 0xffffffff;
  }
  else {
    sVar2 = strlen(__s);
  }
  local_40 = (QArrayData *)QString::fromAscii_helper(__s,sVar2);
  iVar3 = QString::indexOf();
  if (*(int *)local_40 == 0) {
LAB_0002fd98:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar7 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar7 + -1;
    if (iVar7 + -1 == 0) goto LAB_0002fd98;
  }
  if (iVar3 == -1) {
    uVar5 = uVar5 + 1;
    if (uVar5 == 6) goto LAB_0002fe30;
    goto LAB_0002fdb8;
  }
  QSystemSemaphore::acquire();
  iVar3 = *(int *)(*(int *)in_r3 + 4);
  if (iVar3 == 0) {
    local_30 = s_default_0003b624;
    local_40 = (QArrayData *)&DAT_00000002;
    local_3c = iVar3;
    local_38 = iVar3;
    local_34 = iVar3;
    QMessageLogger::warning();
    local_50[0] = (QArrayData *)&DAT_0003c5dc;
    QDebug::operator<<(aQStack_78,(QString *)local_50);
    QString::~QString((QString *)local_50);
    QDebug::~QDebug(aQStack_78);
    goto LAB_00030014;
  }
  ambiance();
  iVar3 = operator==(in_r3,(QString *)&local_70);
  if (iVar3 != 0) goto LAB_0002fff8;
  local_30 = s_default_0003b624;
  local_40 = (QArrayData *)&DAT_00000002;
  local_3c = iVar3;
  local_38 = iVar3;
  local_34 = iVar3;
  QMessageLogger::info();
  local_60[0] = (QArrayData *)&DAT_0003c570;
  QDebug::putString((QChar *)&local_7c,0x3c580);
  if (local_7c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_7c,' ');
  }
  QDebug::putString((QChar *)&local_7c,(uint)(local_70 + *(int *)(local_70 + 0xc)));
  if (local_7c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_7c,' ');
  }
  local_50[0] = (QArrayData *)&DAT_0003c5c4;
  QDebug::putString((QChar *)&local_7c,0x3c5d4);
  if (local_7c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_7c,' ');
  }
  QDebug::putString((QChar *)&local_7c,*(int *)in_r3 + *(int *)(*(int *)in_r3 + 0xc));
  if (local_7c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_7c,' ');
  }
  if (*(int *)local_50[0] == 0) goto LAB_0002ffbc;
  if (*(int *)local_50[0] != -1) {
    do {
      iVar3 = *(int *)local_50[0];
      bVar1 = (bool)hasExclusiveAccess(local_50[0]);
    } while (!bVar1);
    *(int *)local_50[0] = iVar3 + -1;
    if (iVar3 + -1 == 0) {
LAB_0002ffbc:
      QArrayData::deallocate(local_50[0],2,4);
    }
  }
  if (*(int *)local_60[0] == 0) {
LAB_0002ffd8:
    QArrayData::deallocate(local_60[0],2,4);
  }
  else if (*(int *)local_60[0] != -1) {
    do {
      iVar3 = *(int *)local_60[0];
      bVar1 = (bool)hasExclusiveAccess(local_60[0]);
    } while (!bVar1);
    *(int *)local_60[0] = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0002ffd8;
  }
  QDebug::~QDebug((QDebug *)&local_7c);
  setAmbiance((ImageCache *)param_2,in_r3);
LAB_0002fff8:
  if (*(int *)local_70 == 0) {
LAB_00030008:
    QArrayData::deallocate(local_70,2,4);
  }
  else if (*(int *)local_70 != -1) {
    do {
      iVar3 = *(int *)local_70;
      bVar1 = (bool)hasExclusiveAccess(local_70);
    } while (!bVar1);
    *(int *)local_70 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00030008;
  }
LAB_00030014:
  local_3c = isCached((ImageCache *)param_2,uVar5);
  if (local_3c == 0) {
    local_30 = s_default_0003b624;
    local_40 = (QArrayData *)&DAT_00000002;
    local_38 = local_3c;
    local_34 = local_3c;
    QMessageLogger::info();
    local_60[0] = (QArrayData *)&DAT_0003c730;
    QDebug::putString((QChar *)&local_70,0x3c740);
    if (*(QTextStream *)(local_70 + 0x14) != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)local_70,' ');
    }
    QDebug::putString((QChar *)&local_70,*(int *)in_r2 + *(int *)(*(int *)in_r2 + 0xc));
    if (*(QTextStream *)(local_70 + 0x14) != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)local_70,' ');
    }
    local_50[0] = (QArrayData *)&DAT_0003c75c;
    QDebug::putString((QChar *)&local_70,0x3c76c);
    if (*(QTextStream *)(local_70 + 0x14) != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)local_70,' ');
    }
    if (*(int *)local_50[0] == 0) {
LAB_000302c0:
      QArrayData::deallocate(local_50[0],2,4);
    }
    else if (*(int *)local_50[0] != -1) {
      do {
        iVar3 = *(int *)local_50[0];
        bVar1 = (bool)hasExclusiveAccess(local_50[0]);
      } while (!bVar1);
      *(int *)local_50[0] = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_000302c0;
    }
    if (*(int *)local_60[0] == 0) {
LAB_000302dc:
      QArrayData::deallocate(local_60[0],2,4);
    }
    else if (*(int *)local_60[0] != -1) {
      do {
        iVar3 = *(int *)local_60[0];
        bVar1 = (bool)hasExclusiveAccess(local_60[0]);
      } while (!bVar1);
      *(int *)local_60[0] = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_000302dc;
    }
    QDebug::~QDebug((QDebug *)&local_70);
    QImage::QImage((QImage *)&local_40,in_r2,(char *)0x0);
    save((ImageCache *)param_2,(QImage *)&local_40,uVar5);
    QImage::operator=((QImage *)param_1,(QImage *)&local_40);
    QImage::~QImage((QImage *)&local_40);
  }
  else {
    local_40 = (QArrayData *)0x2;
    local_30 = s_default_0003b624;
    local_3c = 0;
    local_38 = 0;
    local_34 = 0;
    QMessageLogger::info();
    local_60[0] = (QArrayData *)&DAT_0003c6a0;
    QDebug::putString((QChar *)&local_74,0x3c6b0);
    if (local_74[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_74,' ');
    }
    QDebug::putString((QChar *)&local_74,*(int *)in_r2 + *(int *)(*(int *)in_r2 + 0xc));
    if (local_74[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_74,' ');
    }
    local_50[0] = (QArrayData *)&DAT_0003c6cc;
    QDebug::putString((QChar *)&local_74,0x3c6dc);
    if (local_74[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(local_74,' ');
    }
    if (*(int *)local_50[0] == 0) {
LAB_000300fc:
      QArrayData::deallocate(local_50[0],2,4);
    }
    else if (*(int *)local_50[0] != -1) {
      do {
        iVar3 = *(int *)local_50[0];
        bVar1 = (bool)hasExclusiveAccess(local_50[0]);
      } while (!bVar1);
      *(int *)local_50[0] = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_000300fc;
    }
    if (*(int *)local_60[0] == 0) {
LAB_00030118:
      QArrayData::deallocate(local_60[0],2,4);
    }
    else if (*(int *)local_60[0] != -1) {
      do {
        iVar3 = *(int *)local_60[0];
        bVar1 = (bool)hasExclusiveAccess(local_60[0]);
      } while (!bVar1);
      *(int *)local_60[0] = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_00030118;
    }
    QDebug::~QDebug((QDebug *)&local_74);
    load((uint)&local_70);
    QImage::QImage((QImage *)local_60,local_64,local_70,local_6c,5,0,0);
    local_40 = (QArrayData *)0x0;
    local_3c = 0;
    local_38 = -1;
    local_34 = -1;
    QImage::copy((QRect *)local_50);
    uVar4 = *(undefined4 *)(param_1 + 0xc);
    *(undefined4 *)(param_1 + 0xc) = local_44;
    local_44 = uVar4;
    QImage::~QImage((QImage *)local_50);
    QImage::~QImage((QImage *)local_60);
  }
  QSystemSemaphore::release((int)(param_2 + 8));
LAB_0002fe58:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
LAB_0002fe30:
  QImage::QImage((QImage *)&local_40,in_r2,(char *)0x0);
  iVar3 = *(int *)(param_1 + 0xc);
  *(int *)(param_1 + 0xc) = local_34;
  local_34 = iVar3;
  QImage::~QImage((QImage *)&local_40);
  goto LAB_0002fe58;
}



//==== operator<< @ 000305f4 size=100

/* QDebug::TEMPNAMEPLACEHOLDERVALUE(int) */

void __thiscall QDebug::operator<<(QDebug *this,int param_1)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  QTextStream::operator<<(*(QTextStream **)this,param_1);
  if ((*(QTextStream **)this)[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(*(QTextStream **)this,' ');
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== operator<< @ 00030660 size=112

/* QDebug::TEMPNAMEPLACEHOLDERVALUE(QString const&) */

void __thiscall QDebug::operator<<(QDebug *this,QString *param_1)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  QDebug::putString((QChar *)this,*(int *)param_1 + *(int *)(*(int *)param_1 + 0xc));
  if ((*(QTextStream **)this)[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(*(QTextStream **)this,' ');
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~QList @ 000306d8 size=132

/* QList<QScreen*>::~QList() */

void __thiscall QList<QScreen*>::~QList(QList<QScreen*> *this)

{
  bool bVar1;
  int iVar2;
  Data *pDVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pDVar3 = *(Data **)this;
  if (*(int *)pDVar3 != 0) {
    if (*(int *)pDVar3 == -1) goto LAB_00030710;
    do {
      iVar4 = *(int *)pDVar3;
      bVar1 = (bool)hasExclusiveAccess(pDVar3);
    } while (!bVar1);
    *(int *)pDVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00030710;
    pDVar3 = *(Data **)this;
  }
  QListData::dispose(pDVar3);
LAB_00030710:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~ImageCache @ 00030764 size=84

/* ImageCache::~ImageCache() */

void __thiscall ImageCache::~ImageCache(ImageCache *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  QSystemSemaphore::~QSystemSemaphore((QSystemSemaphore *)(this + 8));
  QSharedMemory::~QSharedMemory((QSharedMemory *)this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== onKeyboardAttached @ 000307c0 size=112

/* VirtualKeyboardAdapter::onKeyboardAttached(QString const&) */

void __thiscall
VirtualKeyboardAdapter::onKeyboardAttached(VirtualKeyboardAdapter *this,QString *param_1)

{
  int iVar1;
  int iVar2;
  
  iVar1 = __stack_chk_guard;
  iVar2 = operator==((QString *)(this + 0x24),param_1);
  if (iVar2 == 0) {
    if (iVar1 == __stack_chk_guard) {
      QString::operator=((QString *)(this + 0x24),param_1);
      return;
    }
  }
  else if (iVar1 == __stack_chk_guard) {
    return;
  }
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail();
}



//==== FUN_00030838 @ 00030838 size=156

void FUN_00030838(Data *param_1)

{
  int iVar1;
  void *pvVar2;
  Data *pDVar3;
  int iVar4;
  
  iVar1 = __stack_chk_guard;
  iVar4 = *(int *)(param_1 + 8);
  for (pDVar3 = param_1 + (*(int *)(param_1 + 0xc) + 4) * 4; param_1 + (iVar4 + 4) * 4 != pDVar3;
      pDVar3 = pDVar3 + -4) {
    pvVar2 = *(void **)(pDVar3 + -4);
    if (pvVar2 != (void *)0x0) {
      QVariant::~QVariant((QVariant *)((int)pvVar2 + 0x10));
      operator_delete(pvVar2);
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  QListData::dispose(param_1);
  return;
}



//==== onKeyboardConfigChanged @ 000308dc size=256

/* VirtualKeyboardAdapter::onKeyboardConfigChanged(QDBusVariant const&) */

void VirtualKeyboardAdapter::onKeyboardConfigChanged(QDBusVariant *param_1)

{
  bool bVar1;
  QTextStream *this;
  int iVar2;
  QTextStream *local_38;
  QArrayData *local_34;
  undefined4 local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  char *local_20;
  int local_1c;
  
  local_30 = 2;
  local_20 = s_default_0003b624;
  local_1c = __stack_chk_guard;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  QMessageLogger::debug();
  this = local_38;
  QString::fromUtf8_helper((char *)&local_34,0x3c908);
  QTextStream::operator<<(this,(QString *)&local_34);
  if (*(int *)local_34 != 0) {
    if (*(int *)local_34 == -1) goto LAB_00030970;
    do {
      iVar2 = *(int *)local_34;
      bVar1 = (bool)hasExclusiveAccess(local_34);
    } while (!bVar1);
    *(int *)local_34 = iVar2 + -1;
    if (iVar2 + -1 != 0) goto LAB_00030970;
  }
  QArrayData::deallocate(local_34,2,4);
LAB_00030970:
  if (local_38[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_38,' ');
  }
  QDebug::~QDebug((QDebug *)&local_38);
  if (local_1c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== keyEventValid @ 00030a04 size=76

/* WARNING: Removing unreachable block (ram,0x00030a4c) */
/* VirtualKeyboardAdapter::keyEventValid() */

void __thiscall VirtualKeyboardAdapter::keyEventValid(VirtualKeyboardAdapter *this)

{
  operator==((QString *)(this + 0x20),(QString *)(this + 0x24));
  return;
}



//==== onKeyboardAddAccent @ 00030a58 size=692

/* VirtualKeyboardAdapter::onKeyboardAddAccent(QString const&, bool) */

void __thiscall
VirtualKeyboardAdapter::onKeyboardAddAccent
          (VirtualKeyboardAdapter *this,QString *param_1,bool param_2)

{
  bool bVar1;
  QTextStream *this_00;
  int iVar2;
  QObject *pQVar3;
  QTextStream *local_54;
  QArrayData *local_50;
  undefined **local_4c;
  undefined4 local_48;
  uint local_44;
  QArrayData *local_40;
  int *local_3c;
  QArrayData *local_38;
  int local_2c;
  
  local_3c = (int *)s_default_0003b624;
  local_48 = 0;
  local_4c = (undefined **)0x2;
  local_2c = __stack_chk_guard;
  local_44 = 0;
  local_40 = (QArrayData *)0x0;
  QMessageLogger::debug();
  this_00 = local_54;
  QString::fromUtf8_helper((char *)&local_50,0x3c954);
  QTextStream::operator<<(this_00,(QString *)&local_50);
  if (*(int *)local_50 == 0) {
LAB_00030b00:
    QArrayData::deallocate(local_50,2,4);
  }
  else if (*(int *)local_50 != -1) {
    do {
      iVar2 = *(int *)local_50;
      bVar1 = (bool)hasExclusiveAccess(local_50);
    } while (!bVar1);
    *(int *)local_50 = iVar2 + -1;
    if (iVar2 + -1 == 0) goto LAB_00030b00;
  }
  if (local_54[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_54,' ');
  }
  QDebug::~QDebug((QDebug *)&local_54);
  if ((((*(int *)(this + 0x14) == 0) || (*(int *)(*(int *)(this + 0x14) + 4) == 0)) ||
      (*(int *)(this + 0x18) == 0)) ||
     ((iVar2 = keyEventValid(this), iVar2 == 0 || (this[0x1c] == (VirtualKeyboardAdapter)0x0))))
  goto LAB_00030c18;
  QInputMethodEvent::QInputMethodEvent((QInputMethodEvent *)&local_4c);
  if (param_2) {
    QInputMethodEvent::setCommitString((QString *)&local_4c,(int)param_1,-1);
  }
  else {
    QInputMethodEvent::setCommitString((QString *)&local_4c,(int)param_1,0);
  }
  pQVar3 = (QObject *)0x0;
  if ((*(int *)(this + 0x14) != 0) &&
     (pQVar3 = (QObject *)0x0, *(int *)(*(int *)(this + 0x14) + 4) != 0)) {
    pQVar3 = *(QObject **)(this + 0x18);
  }
  local_44 = local_44 & 0xfffdffff;
  QCoreApplication::notifyInternal2(pQVar3,(QEvent *)&local_4c);
  local_4c = &PTR__QInputMethodEvent_0004a0d8;
  if (*(int *)local_38 == 0) {
LAB_00030bd4:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar2 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar2 + -1;
    if (iVar2 + -1 == 0) goto LAB_00030bd4;
  }
  if (*local_3c == 0) {
LAB_00030bf0:
    FUN_00030838(local_3c);
  }
  else if (*local_3c != -1) {
    do {
      iVar2 = *local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *local_3c = iVar2 + -1;
    if (iVar2 + -1 == 0) goto LAB_00030bf0;
  }
  if (*(int *)local_40 == 0) {
LAB_00030c04:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar2 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar2 + -1;
    if (iVar2 + -1 == 0) goto LAB_00030c04;
  }
  QEvent::~QEvent((QEvent *)&local_4c);
LAB_00030c18:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== instance @ 00030d44 size=72

/* WARNING: Removing unreachable block (ram,0x00030d88) */
/* VirtualKeyboardAdapter::instance() */

void VirtualKeyboardAdapter::instance(void)

{
  return;
}



//==== requestAttach @ 00030d98 size=60

/* WARNING: Removing unreachable block (ram,0x00030dd0) */
/* VirtualKeyboardAdapter::requestAttach() */

void VirtualKeyboardAdapter::requestAttach(void)

{
  return;
}



//==== onKeyboardServiceRegistered @ 00030ddc size=92

/* WARNING: Removing unreachable block (ram,0x00030e34) */
/* VirtualKeyboardAdapter::onKeyboardServiceRegistered(QString const&) */

void VirtualKeyboardAdapter::onKeyboardServiceRegistered(QString *param_1)

{
  if (param_1[0x1c] == (QString)0x0) {
    return;
  }
  requestAttach();
  return;
}



//==== requestDetach @ 00030e40 size=136

/* VirtualKeyboardAdapter::requestDetach() */

void __thiscall VirtualKeyboardAdapter::requestDetach(VirtualKeyboardAdapter *this)

{
  bool bVar1;
  int iVar2;
  int *piVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  piVar3 = *(int **)(this + 0x14);
  if (piVar3 != (int *)0x0) {
    do {
      iVar4 = *piVar3;
      bVar1 = (bool)hasExclusiveAccess(piVar3);
    } while (!bVar1);
    *piVar3 = iVar4 + -1;
    if ((iVar4 + -1 == 0) && (*(void **)(this + 0x14) != (void *)0x0)) {
      operator_delete(*(void **)(this + 0x14));
    }
    *(undefined4 *)(this + 0x14) = 0;
    *(undefined4 *)(this + 0x18) = 0;
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== focusObject @ 00030ed0 size=96

/* WARNING: Removing unreachable block (ram,0x00030f2c) */
/* VirtualKeyboardAdapter::focusObject() const */

void __thiscall VirtualKeyboardAdapter::focusObject(VirtualKeyboardAdapter *this)

{
  return;
}



//==== getScreenName @ 00030f38 size=104

/* VirtualKeyboardAdapter::getScreenName() const */

void VirtualKeyboardAdapter::getScreenName(void)

{
  bool bVar1;
  int iVar2;
  undefined4 *in_r0;
  int in_r1;
  int *piVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  piVar3 = *(int **)(in_r1 + 0x20);
  iVar4 = *piVar3;
  *in_r0 = piVar3;
  if (1 < iVar4 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(piVar3);
    } while (!bVar1);
    *piVar3 = *piVar3 + 1;
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== visible @ 00030fa8 size=64

/* WARNING: Removing unreachable block (ram,0x00030fe4) */
/* VirtualKeyboardAdapter::visible() const */

void __thiscall VirtualKeyboardAdapter::visible(VirtualKeyboardAdapter *this)

{
  return;
}



//==== type @ 00030ff0 size=64

/* WARNING: Removing unreachable block (ram,0x0003102c) */
/* VirtualKeyboardAdapter::type() const */

void __thiscall VirtualKeyboardAdapter::type(VirtualKeyboardAdapter *this)

{
  return;
}



//==== state @ 00031038 size=64

/* WARNING: Removing unreachable block (ram,0x00031074) */
/* VirtualKeyboardAdapter::state() const */

void __thiscall VirtualKeyboardAdapter::state(VirtualKeyboardAdapter *this)

{
  return;
}



//==== status @ 00031080 size=64

/* WARNING: Removing unreachable block (ram,0x000310bc) */
/* VirtualKeyboardAdapter::status() const */

void __thiscall VirtualKeyboardAdapter::status(VirtualKeyboardAdapter *this)

{
  return;
}



//==== specialCharacterOption @ 000310c8 size=64

/* WARNING: Removing unreachable block (ram,0x00031104) */
/* VirtualKeyboardAdapter::specialCharacterOption() const */

void __thiscall VirtualKeyboardAdapter::specialCharacterOption(VirtualKeyboardAdapter *this)

{
  return;
}



//==== characterOrderAvailable @ 00031110 size=64

/* WARNING: Removing unreachable block (ram,0x0003114c) */
/* VirtualKeyboardAdapter::characterOrderAvailable() const */

void __thiscall VirtualKeyboardAdapter::characterOrderAvailable(VirtualKeyboardAdapter *this)

{
  return;
}



//==== specialCharactersAvailable @ 00031158 size=64

/* WARNING: Removing unreachable block (ram,0x00031194) */
/* VirtualKeyboardAdapter::specialCharactersAvailable() const */

void __thiscall VirtualKeyboardAdapter::specialCharactersAvailable(VirtualKeyboardAdapter *this)

{
  return;
}



//==== switchLanguageAvailable @ 000311a0 size=64

/* WARNING: Removing unreachable block (ram,0x000311dc) */
/* VirtualKeyboardAdapter::switchLanguageAvailable() const */

void __thiscall VirtualKeyboardAdapter::switchLanguageAvailable(VirtualKeyboardAdapter *this)

{
  return;
}



//==== carriageReturnAvailable @ 000311e8 size=64

/* WARNING: Removing unreachable block (ram,0x00031224) */
/* VirtualKeyboardAdapter::carriageReturnAvailable() const */

void __thiscall VirtualKeyboardAdapter::carriageReturnAvailable(VirtualKeyboardAdapter *this)

{
  return;
}



//==== accentuatedToolTipVisible @ 00031230 size=64

/* WARNING: Removing unreachable block (ram,0x0003126c) */
/* VirtualKeyboardAdapter::accentuatedToolTipVisible() const */

void __thiscall VirtualKeyboardAdapter::accentuatedToolTipVisible(VirtualKeyboardAdapter *this)

{
  return;
}



//==== keyAtCursorPosition @ 00031278 size=104

/* VirtualKeyboardAdapter::keyAtCursorPosition() const */

void VirtualKeyboardAdapter::keyAtCursorPosition(void)

{
  bool bVar1;
  int iVar2;
  undefined4 *in_r0;
  int in_r1;
  int *piVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  piVar3 = *(int **)(in_r1 + 0x44);
  iVar4 = *piVar3;
  *in_r0 = piVar3;
  if (1 < iVar4 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(piVar3);
    } while (!bVar1);
    *piVar3 = *piVar3 + 1;
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== keyAfterCursorPosition @ 000312e8 size=104

/* VirtualKeyboardAdapter::keyAfterCursorPosition() const */

void VirtualKeyboardAdapter::keyAfterCursorPosition(void)

{
  bool bVar1;
  int iVar2;
  undefined4 *in_r0;
  int in_r1;
  int *piVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  piVar3 = *(int **)(in_r1 + 0x48);
  iVar4 = *piVar3;
  *in_r0 = piVar3;
  if (1 < iVar4 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(piVar3);
    } while (!bVar1);
    *piVar3 = *piVar3 + 1;
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== textOrientation @ 00031358 size=64

/* WARNING: Removing unreachable block (ram,0x00031394) */
/* VirtualKeyboardAdapter::textOrientation() const */

void __thiscall VirtualKeyboardAdapter::textOrientation(VirtualKeyboardAdapter *this)

{
  return;
}



//==== setFocusObject @ 000313a0 size=344

/* VirtualKeyboardAdapter::setFocusObject(QObject*) */

void __thiscall
VirtualKeyboardAdapter::setFocusObject(VirtualKeyboardAdapter *this,QObject *param_1)

{
  bool bVar1;
  int iVar2;
  int *piVar3;
  QObject *pQVar4;
  int *piVar5;
  int iVar6;
  
  iVar2 = __stack_chk_guard;
  piVar5 = *(int **)(this + 0x14);
  if (piVar5 == (int *)0x0) {
    pQVar4 = (QObject *)0x0;
  }
  else {
    pQVar4 = (QObject *)0x0;
    if (piVar5[1] != 0) {
      pQVar4 = *(QObject **)(this + 0x18);
    }
  }
  if (param_1 == pQVar4) {
    return;
  }
  if (param_1 == (QObject *)0x0) {
    if (piVar5 == (int *)0x0) goto LAB_00031480;
    piVar3 = (int *)0x0;
LAB_00031438:
    do {
      iVar6 = *piVar5;
      bVar1 = (bool)hasExclusiveAccess(piVar5);
    } while (!bVar1);
    *piVar5 = iVar6 + -1;
    if ((iVar6 + -1 == 0) && (*(void **)(this + 0x14) != (void *)0x0)) {
      operator_delete(*(void **)(this + 0x14));
    }
LAB_00031454:
    *(int **)(this + 0x14) = piVar3;
    *(QObject **)(this + 0x18) = param_1;
    piVar5 = piVar3;
  }
  else {
    piVar3 = (int *)QtSharedPointer::ExternalRefCountData::getAndRef(param_1);
    piVar5 = *(int **)(this + 0x14);
    if (piVar3 != piVar5) {
      if (piVar3 != (int *)0x0) {
        do {
          bVar1 = (bool)hasExclusiveAccess(piVar3);
        } while (!bVar1);
        *piVar3 = *piVar3 + 1;
        piVar5 = *(int **)(this + 0x14);
      }
      if (piVar5 != (int *)0x0) goto LAB_00031438;
      goto LAB_00031454;
    }
  }
  if (piVar5 != (int *)0x0) {
    do {
      iVar6 = *piVar5;
      bVar1 = (bool)hasExclusiveAccess(piVar5);
    } while (!bVar1);
    *piVar5 = iVar6 + -1;
    if (iVar6 + -1 == 0) {
      operator_delete(piVar5);
    }
  }
LAB_00031480:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  focusObjectChanged(this,param_1);
  return;
}



//==== setScreenName @ 00031500 size=136

/* VirtualKeyboardAdapter::setScreenName(QString const&) */

void __thiscall VirtualKeyboardAdapter::setScreenName(VirtualKeyboardAdapter *this,QString *param_1)

{
  int iVar1;
  int iVar2;
  
  iVar1 = __stack_chk_guard;
  iVar2 = operator==((QString *)(this + 0x20),param_1);
  if (iVar2 == 0) {
    QString::operator=((QString *)(this + 0x20),param_1);
    if (iVar1 == __stack_chk_guard) {
      screenNameChanged(this,param_1);
      return;
    }
  }
  else if (iVar1 == __stack_chk_guard) {
    return;
  }
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail();
}



//==== setVisible @ 00031590 size=108

/* WARNING: Removing unreachable block (ram,0x000315f8) */
/* VirtualKeyboardAdapter::setVisible(bool) */

void __thiscall VirtualKeyboardAdapter::setVisible(VirtualKeyboardAdapter *this,bool param_1)

{
  if (this[0x28] == (VirtualKeyboardAdapter)param_1) {
    return;
  }
  this[0x28] = (VirtualKeyboardAdapter)param_1;
  visibleChanged(this,param_1);
  return;
}



//==== setType @ 00031604 size=108

/* WARNING: Removing unreachable block (ram,0x0003166c) */
/* VirtualKeyboardAdapter::setType(int) */

void __thiscall VirtualKeyboardAdapter::setType(VirtualKeyboardAdapter *this,int param_1)

{
  if (*(int *)(this + 0x2c) == param_1) {
    return;
  }
  *(int *)(this + 0x2c) = param_1;
  typeChanged(this,param_1);
  return;
}



//==== setState @ 00031678 size=108

/* WARNING: Removing unreachable block (ram,0x000316e0) */
/* VirtualKeyboardAdapter::setState(int) */

void __thiscall VirtualKeyboardAdapter::setState(VirtualKeyboardAdapter *this,int param_1)

{
  if (*(int *)(this + 0x30) == param_1) {
    return;
  }
  *(int *)(this + 0x30) = param_1;
  stateChanged(this,param_1);
  return;
}



//==== setStatus @ 000316ec size=108

/* WARNING: Removing unreachable block (ram,0x00031754) */
/* VirtualKeyboardAdapter::setStatus(int) */

void __thiscall VirtualKeyboardAdapter::setStatus(VirtualKeyboardAdapter *this,int param_1)

{
  if (*(int *)(this + 0x34) == param_1) {
    return;
  }
  *(int *)(this + 0x34) = param_1;
  statusChanged(this,param_1);
  return;
}



//==== setSpecialCharacterOption @ 00031760 size=108

/* WARNING: Removing unreachable block (ram,0x000317c8) */
/* VirtualKeyboardAdapter::setSpecialCharacterOption(int) */

void __thiscall
VirtualKeyboardAdapter::setSpecialCharacterOption(VirtualKeyboardAdapter *this,int param_1)

{
  if (*(int *)(this + 0x38) == param_1) {
    return;
  }
  *(int *)(this + 0x38) = param_1;
  specialCharacterOptionChanged(this,param_1);
  return;
}



//==== setCharacterOrderAvailable @ 000317d4 size=108

/* WARNING: Removing unreachable block (ram,0x0003183c) */
/* VirtualKeyboardAdapter::setCharacterOrderAvailable(bool) */

void __thiscall
VirtualKeyboardAdapter::setCharacterOrderAvailable(VirtualKeyboardAdapter *this,bool param_1)

{
  if (this[0x3c] == (VirtualKeyboardAdapter)param_1) {
    return;
  }
  this[0x3c] = (VirtualKeyboardAdapter)param_1;
  characterOrderAvailableChanged(this,param_1);
  return;
}



//==== setSpecialCharactersAvailable @ 00031848 size=108

/* WARNING: Removing unreachable block (ram,0x000318b0) */
/* VirtualKeyboardAdapter::setSpecialCharactersAvailable(bool) */

void __thiscall
VirtualKeyboardAdapter::setSpecialCharactersAvailable(VirtualKeyboardAdapter *this,bool param_1)

{
  if (this[0x3d] == (VirtualKeyboardAdapter)param_1) {
    return;
  }
  this[0x3d] = (VirtualKeyboardAdapter)param_1;
  specialCharactersAvailableChanged(this,param_1);
  return;
}



//==== setSwitchLanguageAvailable @ 000318bc size=108

/* WARNING: Removing unreachable block (ram,0x00031924) */
/* VirtualKeyboardAdapter::setSwitchLanguageAvailable(bool) */

void __thiscall
VirtualKeyboardAdapter::setSwitchLanguageAvailable(VirtualKeyboardAdapter *this,bool param_1)

{
  if (this[0x3e] == (VirtualKeyboardAdapter)param_1) {
    return;
  }
  this[0x3e] = (VirtualKeyboardAdapter)param_1;
  switchLanguageAvailableChanged(this,param_1);
  return;
}



//==== setCarriageReturnAvailable @ 00031930 size=108

/* WARNING: Removing unreachable block (ram,0x00031998) */
/* VirtualKeyboardAdapter::setCarriageReturnAvailable(bool) */

void __thiscall
VirtualKeyboardAdapter::setCarriageReturnAvailable(VirtualKeyboardAdapter *this,bool param_1)

{
  if (this[0x3f] == (VirtualKeyboardAdapter)param_1) {
    return;
  }
  this[0x3f] = (VirtualKeyboardAdapter)param_1;
  carriageReturnAvailableChanged(this,param_1);
  return;
}



//==== setAccentuatedToolTipVisible @ 000319a4 size=108

/* WARNING: Removing unreachable block (ram,0x00031a0c) */
/* VirtualKeyboardAdapter::setAccentuatedToolTipVisible(bool) */

void __thiscall
VirtualKeyboardAdapter::setAccentuatedToolTipVisible(VirtualKeyboardAdapter *this,bool param_1)

{
  if (this[0x40] == (VirtualKeyboardAdapter)param_1) {
    return;
  }
  this[0x40] = (VirtualKeyboardAdapter)param_1;
  accentuatedToolTipVisibleChanged(this,param_1);
  return;
}



//==== setKeyAtCursorPosition @ 00031a18 size=136

/* VirtualKeyboardAdapter::setKeyAtCursorPosition(QString const&) */

void __thiscall
VirtualKeyboardAdapter::setKeyAtCursorPosition(VirtualKeyboardAdapter *this,QString *param_1)

{
  int iVar1;
  int iVar2;
  
  iVar1 = __stack_chk_guard;
  iVar2 = operator==((QString *)(this + 0x44),param_1);
  if (iVar2 == 0) {
    QString::operator=((QString *)(this + 0x44),param_1);
    if (iVar1 == __stack_chk_guard) {
      keyAtCursorPositionChanged(this,param_1);
      return;
    }
  }
  else if (iVar1 == __stack_chk_guard) {
    return;
  }
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail();
}



//==== setKeyAfterCursorPosition @ 00031aa8 size=136

/* VirtualKeyboardAdapter::setKeyAfterCursorPosition(QString const&) */

void __thiscall
VirtualKeyboardAdapter::setKeyAfterCursorPosition(VirtualKeyboardAdapter *this,QString *param_1)

{
  int iVar1;
  int iVar2;
  
  iVar1 = __stack_chk_guard;
  iVar2 = operator==((QString *)(this + 0x48),param_1);
  if (iVar2 == 0) {
    QString::operator=((QString *)(this + 0x48),param_1);
    if (iVar1 == __stack_chk_guard) {
      keyAfterCursorPositionChanged(this,param_1);
      return;
    }
  }
  else if (iVar1 == __stack_chk_guard) {
    return;
  }
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail();
}



//==== setTextOrientation @ 00031b38 size=108

/* WARNING: Removing unreachable block (ram,0x00031ba0) */
/* VirtualKeyboardAdapter::setTextOrientation(int) */

void __thiscall VirtualKeyboardAdapter::setTextOrientation(VirtualKeyboardAdapter *this,int param_1)

{
  if (*(int *)(this + 0x4c) == param_1) {
    return;
  }
  *(int *)(this + 0x4c) = param_1;
  textOrientationChanged(this,param_1);
  return;
}



//==== onFocusObjectChanged @ 00031bac size=540

/* VirtualKeyboardAdapter::onFocusObjectChanged(QObject*) */

void __thiscall
VirtualKeyboardAdapter::onFocusObjectChanged(VirtualKeyboardAdapter *this,QObject *param_1)

{
  bool bVar1;
  QTextStream *this_00;
  int *piVar2;
  int *piVar3;
  int iVar4;
  QTextStream *local_44;
  QDebug aQStack_40 [4];
  QArrayData *local_3c;
  undefined4 local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  char *local_28;
  int local_24;
  
  local_24 = __stack_chk_guard;
  local_28 = s_default_0003b624;
  local_38 = 2;
  local_34 = 0;
  local_30 = 0;
  local_2c = 0;
  QMessageLogger::debug();
  this_00 = local_44;
  QString::fromUtf8_helper((char *)&local_3c,0x3c99c);
  QTextStream::operator<<(this_00,(QString *)&local_3c);
  if (*(int *)local_3c == 0) {
LAB_00031c44:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar4 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_00031c44;
  }
  if (local_44[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_44,' ');
  }
  *(int *)(local_44 + 0xc) = *(int *)(local_44 + 0xc) + 1;
  operator<<(aQStack_40,(QString *)&local_3c,param_1);
  QDebug::~QDebug(aQStack_40);
  QDebug::~QDebug((QDebug *)&local_3c);
  QDebug::~QDebug((QDebug *)&local_44);
  if (param_1 == (QObject *)0x0) {
    piVar3 = *(int **)(this + 0x14);
    if (piVar3 == (int *)0x0) goto LAB_00031d34;
    piVar2 = (int *)0x0;
LAB_00031cec:
    do {
      iVar4 = *piVar3;
      bVar1 = (bool)hasExclusiveAccess(piVar3);
    } while (!bVar1);
    *piVar3 = iVar4 + -1;
    if ((iVar4 + -1 == 0) && (*(void **)(this + 0x14) != (void *)0x0)) {
      operator_delete(*(void **)(this + 0x14));
    }
LAB_00031d08:
    *(int **)(this + 0x14) = piVar2;
    *(QObject **)(this + 0x18) = param_1;
  }
  else {
    piVar2 = (int *)QtSharedPointer::ExternalRefCountData::getAndRef(param_1);
    piVar3 = *(int **)(this + 0x14);
    if (piVar2 != piVar3) {
      if (piVar2 != (int *)0x0) {
        do {
          bVar1 = (bool)hasExclusiveAccess(piVar2);
        } while (!bVar1);
        *piVar2 = *piVar2 + 1;
        piVar3 = *(int **)(this + 0x14);
      }
      if (piVar3 != (int *)0x0) goto LAB_00031cec;
      goto LAB_00031d08;
    }
  }
  if (piVar2 != (int *)0x0) {
    do {
      iVar4 = *piVar2;
      bVar1 = (bool)hasExclusiveAccess(piVar2);
    } while (!bVar1);
    *piVar2 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      operator_delete(piVar2);
    }
  }
LAB_00031d34:
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== VirtualKeyboardAdapter @ 00031dfc size=1284

/* VirtualKeyboardAdapter::VirtualKeyboardAdapter(QObject*) */

void __thiscall
VirtualKeyboardAdapter::VirtualKeyboardAdapter(VirtualKeyboardAdapter *this,QObject *param_1)

{
  bool bVar1;
  KeyboardIPCProxy *this_00;
  undefined4 *puVar2;
  undefined4 uVar3;
  int iVar4;
  QDBusConnection aQStack_98 [4];
  QDBusConnection aQStack_94 [4];
  Connection aCStack_90 [4];
  Connection aCStack_8c [4];
  Connection aCStack_88 [4];
  Connection aCStack_84 [4];
  Connection aCStack_80 [4];
  code *local_7c;
  undefined4 local_78;
  code *local_74;
  undefined4 local_70;
  code *local_6c;
  undefined4 local_68;
  code *local_64;
  undefined4 local_60;
  code *local_5c;
  undefined4 local_58;
  code *local_54;
  undefined4 local_50;
  code *local_4c;
  undefined4 local_48;
  code *local_44;
  undefined4 local_40;
  QArrayData *local_3c;
  undefined4 local_38;
  QArrayData *local_34;
  undefined4 local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  QObject::QObject((QObject *)this,param_1);
  *(undefined ***)this = &PTR_metaObject_0004a2e8;
  local_3c = (QArrayData *)QString::fromAscii_helper("com.continental.vkeyboard",0x19);
  local_34 = (QArrayData *)QString::fromAscii_helper("/VirtualKeyboard",0x10);
  QDBusConnection::systemBus();
  this_00 = operator_new(8);
  KeyboardIPCProxy::KeyboardIPCProxy
            (this_00,(QString *)&local_3c,(QString *)&local_34,aQStack_98,(QObject *)this);
  *(KeyboardIPCProxy **)(this + 8) = this_00;
  QDBusConnection::~QDBusConnection(aQStack_98);
  if (*(int *)local_34 == 0) {
LAB_00031eb8:
    QArrayData::deallocate(local_34,2,4);
  }
  else if (*(int *)local_34 != -1) {
    do {
      iVar4 = *(int *)local_34;
      bVar1 = (bool)hasExclusiveAccess(local_34);
    } while (!bVar1);
    *(int *)local_34 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_00031eb8;
  }
  if (*(int *)local_3c == 0) {
LAB_00031ed4:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar4 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_00031ed4;
  }
  local_34 = (QArrayData *)QString::fromAscii_helper("com.continental.vkeyboard",0x19);
  QDBusConnection::systemBus();
  QDBusServiceWatcher::QDBusServiceWatcher
            ((QDBusServiceWatcher *)(this + 0xc),(QString *)&local_34,aQStack_94,1,0);
  QDBusConnection::~QDBusConnection(aQStack_94);
  if (*(int *)local_34 != 0) {
    if (*(int *)local_34 == -1) goto LAB_00031f48;
    do {
      iVar4 = *(int *)local_34;
      bVar1 = (bool)hasExclusiveAccess(local_34);
    } while (!bVar1);
    *(int *)local_34 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00031f48;
  }
  QArrayData::deallocate(local_34,2,4);
LAB_00031f48:
  *(undefined4 *)(this + 0x14) = 0;
  *(undefined4 *)(this + 0x18) = 0;
  this[0x1d] = (VirtualKeyboardAdapter)0x0;
  this[0x1c] = (VirtualKeyboardAdapter)0x1;
  uVar3 = *(undefined4 *)(this + 8);
  *(undefined4 **)(this + 0x20) = &QArrayData::shared_null;
  *(undefined4 **)(this + 0x24) = &QArrayData::shared_null;
  *(undefined4 **)(this + 0x44) = &QArrayData::shared_null;
  *(undefined4 **)(this + 0x48) = &QArrayData::shared_null;
  local_7c = KeyboardIPCProxy::attachedTo;
  local_78 = 0;
  local_74 = onKeyboardAttached;
  local_70 = 0;
  puVar2 = operator_new(0x10);
  *puVar2 = 1;
  puVar2[2] = local_74;
  puVar2[3] = local_70;
  puVar2[1] = QtPrivate::
              QSlotObject<void(VirtualKeyboardAdapter::*)(QString_const&),QtPrivate::List<QString_const&>,void>
              ::impl;
  QObject::connectImpl
            (aCStack_90,uVar3,&local_7c,this,&local_74,puVar2,0,0,
             &KeyboardIPCProxy::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_90);
  uVar3 = *(undefined4 *)(this + 8);
  local_6c = KeyboardIPCProxy::keyClicked;
  local_68 = 0;
  local_64 = onKeyboardKeyClicked;
  local_60 = 0;
  puVar2 = operator_new(0x10);
  puVar2[3] = local_60;
  puVar2[2] = local_64;
  puVar2[1] = QtPrivate::
              QSlotObject<void(VirtualKeyboardAdapter::*)(QString_const&),QtPrivate::List<QString_const&>,void>
              ::impl;
  *puVar2 = 1;
  QObject::connectImpl
            (aCStack_8c,uVar3,&local_6c,this,&local_64,puVar2,0,0,
             &KeyboardIPCProxy::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_8c);
  uVar3 = *(undefined4 *)(this + 8);
  local_5c = KeyboardIPCProxy::addAccent;
  local_58 = 0;
  local_54 = onKeyboardAddAccent;
  local_50 = 0;
  puVar2 = operator_new(0x10);
  *puVar2 = 1;
  puVar2[2] = local_54;
  puVar2[3] = local_50;
  puVar2[1] = QtPrivate::
              QSlotObject<void(VirtualKeyboardAdapter::*)(QString_const&,bool),QtPrivate::List<QString_const&,bool>,void>
              ::impl;
  QObject::connectImpl
            (aCStack_88,uVar3,&local_5c,this,&local_54,puVar2,0,0,
             &KeyboardIPCProxy::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_88);
  uVar3 = *(undefined4 *)(this + 8);
  local_4c = KeyboardIPCProxy::configChanged;
  local_48 = 0;
  local_44 = onKeyboardConfigChanged;
  local_40 = 0;
  puVar2 = operator_new(0x10);
  *puVar2 = 1;
  puVar2[2] = local_44;
  puVar2[3] = local_40;
  puVar2[1] = QtPrivate::
              QSlotObject<void(VirtualKeyboardAdapter::*)(QDBusVariant_const&),QtPrivate::List<QDBusVariant_const&>,void>
              ::impl;
  QObject::connectImpl
            (aCStack_84,uVar3,&local_4c,this,&local_44,puVar2,0,0,
             &KeyboardIPCProxy::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_84);
  local_3c = (QArrayData *)QDBusServiceWatcher::serviceRegistered;
  local_38 = 0;
  local_34 = (QArrayData *)onKeyboardServiceRegistered;
  local_30 = 0;
  puVar2 = operator_new(0x10);
  puVar2[2] = local_34;
  puVar2[3] = local_30;
  *puVar2 = 1;
  puVar2[1] = QtPrivate::
              QSlotObject<void(VirtualKeyboardAdapter::*)(QString_const&),QtPrivate::List<QString_const&>,void>
              ::impl;
  QObject::connectImpl
            (aCStack_80,(QDBusServiceWatcher *)(this + 0xc),(QString *)&local_3c,this,
             (QString *)&local_34,puVar2,0,0,&QDBusServiceWatcher::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_80);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== instance @ 00032424 size=116

/* VirtualKeyboardAdapter::instance(QQmlEngine*, QJSEngine*) */

void VirtualKeyboardAdapter::instance(QQmlEngine *param_1,QJSEngine *param_2)

{
  int iVar1;
  VirtualKeyboardAdapter *this;
  
  iVar1 = __stack_chk_guard;
  if (m_instance == (VirtualKeyboardAdapter *)0x0) {
    this = operator_new(0x50);
    VirtualKeyboardAdapter(this,(QObject *)0x0);
    m_instance = this;
  }
  else {
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(m_instance);
  }
  return;
}



//==== ~VirtualKeyboardAdapter @ 000324b0 size=468

/* VirtualKeyboardAdapter::~VirtualKeyboardAdapter() */

void __thiscall VirtualKeyboardAdapter::~VirtualKeyboardAdapter(VirtualKeyboardAdapter *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int *piVar4;
  int iVar5;
  
  iVar2 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_0004a2e8;
  if (*(int *)(this + 8) != 0) {
    QObject::deleteLater();
    *(undefined4 *)(this + 8) = 0;
  }
  pQVar3 = *(QArrayData **)(this + 0x48);
  if (*(int *)pQVar3 == 0) {
LAB_0003250c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar5 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar5 + -1;
    if (iVar5 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x48);
      goto LAB_0003250c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x44);
  if (*(int *)pQVar3 == 0) {
LAB_00032528:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar5 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar5 + -1;
    if (iVar5 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x44);
      goto LAB_00032528;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x24);
  if (*(int *)pQVar3 == 0) {
LAB_00032544:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar5 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar5 + -1;
    if (iVar5 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x24);
      goto LAB_00032544;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x20);
  if (*(int *)pQVar3 != 0) {
    if (*(int *)pQVar3 == -1) goto LAB_0003256c;
    do {
      iVar5 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar5 + -1;
    if (iVar5 + -1 != 0) goto LAB_0003256c;
    pQVar3 = *(QArrayData **)(this + 0x20);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003256c:
  piVar4 = *(int **)(this + 0x14);
  if (piVar4 != (int *)0x0) {
    do {
      iVar5 = *piVar4;
      bVar1 = (bool)hasExclusiveAccess(piVar4);
    } while (!bVar1);
    *piVar4 = iVar5 + -1;
    if ((iVar5 + -1 == 0) && (*(void **)(this + 0x14) != (void *)0x0)) {
      operator_delete(*(void **)(this + 0x14));
    }
  }
  QDBusServiceWatcher::~QDBusServiceWatcher((QDBusServiceWatcher *)(this + 0xc));
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~VirtualKeyboardAdapter @ 00032690 size=80

/* VirtualKeyboardAdapter::~VirtualKeyboardAdapter() */

void __thiscall VirtualKeyboardAdapter::~VirtualKeyboardAdapter(VirtualKeyboardAdapter *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  ~VirtualKeyboardAdapter(this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== generateInputMethodEvent @ 000326e8 size=1552

/* VirtualKeyboardAdapter::generateInputMethodEvent(QString const&, bool) */

void __thiscall
VirtualKeyboardAdapter::generateInputMethodEvent
          (VirtualKeyboardAdapter *this,QString *param_1,bool param_2)

{
  bool bVar1;
  QTextStream *this_00;
  QObject *pQVar2;
  char *pcVar3;
  undefined4 uVar4;
  int iVar5;
  QArrayData *local_84;
  QTextStream *local_80 [4];
  QTextStream *local_70 [4];
  QArrayData *local_60 [2];
  byte local_56;
  undefined **local_4c;
  undefined4 local_48;
  uint local_44;
  QArrayData *local_40;
  int *local_3c;
  QArrayData *local_38;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  if (((((param_2) && (iVar5 = keyEventValid(this), iVar5 == 0)) || (*(int *)(this + 0x14) == 0)) ||
      ((*(int *)(*(int *)(this + 0x14) + 4) == 0 || (*(int *)(this + 0x18) == 0)))) ||
     (this[0x1c] == (VirtualKeyboardAdapter)0x0)) goto LAB_00032aa4;
  local_3c = (int *)s_default_0003b624;
  local_4c = (undefined **)0x2;
  local_48 = 0;
  local_44 = 0;
  local_40 = (QArrayData *)0x0;
  QMessageLogger::debug();
  this_00 = local_80[0];
  QString::fromUtf8_helper((char *)local_60,0x3ca30);
  QTextStream::operator<<(this_00,(QString *)local_60);
  if (*(int *)local_60[0] == 0) {
LAB_00032ad0:
    QArrayData::deallocate(local_60[0],2,4);
  }
  else if (*(int *)local_60[0] != -1) {
    do {
      iVar5 = *(int *)local_60[0];
      bVar1 = (bool)hasExclusiveAccess(local_60[0]);
    } while (!bVar1);
    *(int *)local_60[0] = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_00032ad0;
  }
  if (local_80[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_80[0],' ');
  }
  iVar5 = *(int *)(this + 0x14);
  *(int *)(local_80[0] + 0xc) = *(int *)(local_80[0] + 0xc) + 1;
  uVar4 = 0;
  if ((iVar5 != 0) && (uVar4 = 0, *(int *)(iVar5 + 4) != 0)) {
    uVar4 = *(undefined4 *)(this + 0x18);
  }
  operator<<((QChar *)local_70,(QString *)local_60,uVar4);
  iVar5 = keyEventValid(this);
  if (iVar5 == 0) {
    pcVar3 = "false";
  }
  else {
    pcVar3 = "true";
  }
  QTextStream::operator<<(local_70[0],pcVar3);
  if (local_70[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_70[0],' ');
  }
  pcVar3 = "true";
  if (this[0x1c] == (VirtualKeyboardAdapter)0x0) {
    pcVar3 = "false";
  }
  QTextStream::operator<<(local_70[0],pcVar3);
  if (local_70[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_70[0],' ');
  }
  QDebug::putString((QChar *)local_70,*(int *)param_1 + *(int *)(*(int *)param_1 + 0xc));
  if (local_70[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_70[0],' ');
  }
  QDebug::putString((QChar *)local_70,*(int *)(this + 0x20) + *(int *)(*(int *)(this + 0x20) + 0xc))
  ;
  if (local_70[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_70[0],' ');
  }
  QDebug::putString((QChar *)local_70,*(int *)(this + 0x24) + *(int *)(*(int *)(this + 0x24) + 0xc))
  ;
  if (local_70[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_70[0],' ');
  }
  QDebug::~QDebug((QDebug *)local_70);
  QDebug::~QDebug((QDebug *)local_60);
  QDebug::~QDebug((QDebug *)local_80);
  QInputMethodEvent::QInputMethodEvent((QInputMethodEvent *)&local_4c);
  iVar5 = operator==(param_1,(QString *)&DAT_0004af14);
  if (iVar5 == 0) {
    iVar5 = operator==(param_1,(QString *)&DAT_0004af10);
    if (iVar5 == 0) {
      QInputMethodEvent::setCommitString((QString *)&local_4c,(int)param_1,0);
    }
    else {
      QInputMethodQueryEvent::QInputMethodQueryEvent((QInputMethodQueryEvent *)local_60,8);
      pQVar2 = (QObject *)0x0;
      if ((*(int *)(this + 0x14) != 0) &&
         (pQVar2 = (QObject *)0x0, *(int *)(*(int *)(this + 0x14) + 4) != 0)) {
        pQVar2 = *(QObject **)(this + 0x18);
      }
      local_56 = local_56 & 0xfd;
      QCoreApplication::notifyInternal2(pQVar2,(QEvent *)local_60);
      QInputMethodQueryEvent::value((QChar *)local_70,(QString *)local_60,8);
      iVar5 = QVariant::toInt((bool *)local_70);
      if (0 < iVar5) {
        local_80[0] = (QTextStream *)&DAT_0003ca1c;
        QInputMethodEvent::setCommitString((QString *)&local_4c,(int)local_80,-1);
        if (*(int *)local_80[0] == 0) {
LAB_00032b88:
          QArrayData::deallocate((QArrayData *)local_80[0],2,4);
        }
        else if (*(int *)local_80[0] != -1) {
          do {
            iVar5 = *(int *)local_80[0];
            bVar1 = (bool)hasExclusiveAccess(local_80[0]);
          } while (!bVar1);
          *(int *)local_80[0] = iVar5 + -1;
          if (iVar5 + -1 == 0) goto LAB_00032b88;
        }
      }
      QVariant::~QVariant((QVariant *)local_70);
      QInputMethodQueryEvent::~QInputMethodQueryEvent((QInputMethodQueryEvent *)local_60);
    }
  }
  else {
    QInputMethodQueryEvent::QInputMethodQueryEvent((QInputMethodQueryEvent *)local_60,0x48);
    pQVar2 = (QObject *)0x0;
    if ((*(int *)(this + 0x14) != 0) &&
       (pQVar2 = (QObject *)0x0, *(int *)(*(int *)(this + 0x14) + 4) != 0)) {
      pQVar2 = *(QObject **)(this + 0x18);
    }
    local_56 = local_56 & 0xfd;
    QCoreApplication::notifyInternal2(pQVar2,(QEvent *)local_60);
    QInputMethodQueryEvent::value((QDebug *)local_80,(QString *)local_60,8);
    QInputMethodQueryEvent::value((QChar *)local_70,(QString *)local_60,0x40);
    local_84 = (QArrayData *)&DAT_0003ca08;
    iVar5 = QVariant::toInt((bool *)local_80);
    QVariant::toInt((bool *)local_70);
    QInputMethodEvent::setCommitString((QString *)&local_4c,(int)&local_84,-iVar5);
    if (*(int *)local_84 == 0) {
LAB_000329f0:
      QArrayData::deallocate(local_84,2,4);
    }
    else if (*(int *)local_84 != -1) {
      do {
        iVar5 = *(int *)local_84;
        bVar1 = (bool)hasExclusiveAccess(local_84);
      } while (!bVar1);
      *(int *)local_84 = iVar5 + -1;
      if (iVar5 + -1 == 0) goto LAB_000329f0;
    }
    QVariant::~QVariant((QVariant *)local_70);
    QVariant::~QVariant((QVariant *)local_80);
    QInputMethodQueryEvent::~QInputMethodQueryEvent((QInputMethodQueryEvent *)local_60);
  }
  pQVar2 = (QObject *)0x0;
  if ((*(int *)(this + 0x14) != 0) &&
     (pQVar2 = (QObject *)0x0, *(int *)(*(int *)(this + 0x14) + 4) != 0)) {
    pQVar2 = *(QObject **)(this + 0x18);
  }
  local_44 = local_44 & 0xfffdffff;
  QCoreApplication::notifyInternal2(pQVar2,(QEvent *)&local_4c);
  local_4c = &PTR__QInputMethodEvent_0004a0d8;
  if (*(int *)local_38 == 0) {
LAB_00032a60:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar5 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_00032a60;
  }
  if (*local_3c == 0) {
LAB_00032a7c:
    FUN_00030838(local_3c);
  }
  else if (*local_3c != -1) {
    do {
      iVar5 = *local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *local_3c = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_00032a7c;
  }
  if (*(int *)local_40 == 0) {
LAB_00032a90:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar5 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_00032a90;
  }
  QEvent::~QEvent((QEvent *)&local_4c);
LAB_00032aa4:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sendInputMethodEvent @ 00032db0 size=68

/* WARNING: Removing unreachable block (ram,0x00032abc) */
/* WARNING: Removing unreachable block (ram,0x00032ac8) */
/* WARNING: Removing unreachable block (ram,0x00032df0) */
/* VirtualKeyboardAdapter::sendInputMethodEvent(QString const&) */

void __thiscall
VirtualKeyboardAdapter::sendInputMethodEvent(VirtualKeyboardAdapter *this,QString *param_1)

{
  bool bVar1;
  QTextStream *this_00;
  QObject *pQVar2;
  char *pcVar3;
  undefined4 uVar4;
  int iVar5;
  QArrayData *pQStack_84;
  QTextStream *apQStack_80 [4];
  QTextStream *apQStack_70 [4];
  QArrayData *apQStack_60 [2];
  byte bStack_56;
  undefined **ppuStack_4c;
  undefined4 uStack_48;
  uint uStack_44;
  QArrayData *pQStack_40;
  int *piStack_3c;
  QArrayData *pQStack_38;
  int iStack_2c;
  
  iStack_2c = __stack_chk_guard;
  if ((((*(int *)(this + 0x14) == 0) || (*(int *)(*(int *)(this + 0x14) + 4) == 0)) ||
      (*(int *)(this + 0x18) == 0)) || (this[0x1c] == (VirtualKeyboardAdapter)0x0))
  goto LAB_00032aa4;
  piStack_3c = (int *)s_default_0003b624;
  ppuStack_4c = (undefined **)0x2;
  uStack_48 = 0;
  uStack_44 = 0;
  pQStack_40 = (QArrayData *)0x0;
  QMessageLogger::debug();
  this_00 = apQStack_80[0];
  QString::fromUtf8_helper((char *)apQStack_60,0x3ca30);
  QTextStream::operator<<(this_00,(QString *)apQStack_60);
  if (*(int *)apQStack_60[0] == 0) {
LAB_00032ad0:
    QArrayData::deallocate(apQStack_60[0],2,4);
  }
  else if (*(int *)apQStack_60[0] != -1) {
    do {
      iVar5 = *(int *)apQStack_60[0];
      bVar1 = (bool)hasExclusiveAccess(apQStack_60[0]);
    } while (!bVar1);
    *(int *)apQStack_60[0] = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_00032ad0;
  }
  if (apQStack_80[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(apQStack_80[0],' ');
  }
  iVar5 = *(int *)(this + 0x14);
  *(int *)(apQStack_80[0] + 0xc) = *(int *)(apQStack_80[0] + 0xc) + 1;
  uVar4 = 0;
  if ((iVar5 != 0) && (uVar4 = 0, *(int *)(iVar5 + 4) != 0)) {
    uVar4 = *(undefined4 *)(this + 0x18);
  }
  operator<<((QChar *)apQStack_70,(QString *)apQStack_60,uVar4);
  iVar5 = keyEventValid(this);
  if (iVar5 == 0) {
    pcVar3 = "false";
  }
  else {
    pcVar3 = "true";
  }
  QTextStream::operator<<(apQStack_70[0],pcVar3);
  if (apQStack_70[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(apQStack_70[0],' ');
  }
  pcVar3 = "true";
  if (this[0x1c] == (VirtualKeyboardAdapter)0x0) {
    pcVar3 = "false";
  }
  QTextStream::operator<<(apQStack_70[0],pcVar3);
  if (apQStack_70[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(apQStack_70[0],' ');
  }
  QDebug::putString((QChar *)apQStack_70,*(int *)param_1 + *(int *)(*(int *)param_1 + 0xc));
  if (apQStack_70[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(apQStack_70[0],' ');
  }
  QDebug::putString((QChar *)apQStack_70,
                    *(int *)(this + 0x20) + *(int *)(*(int *)(this + 0x20) + 0xc));
  if (apQStack_70[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(apQStack_70[0],' ');
  }
  QDebug::putString((QChar *)apQStack_70,
                    *(int *)(this + 0x24) + *(int *)(*(int *)(this + 0x24) + 0xc));
  if (apQStack_70[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(apQStack_70[0],' ');
  }
  QDebug::~QDebug((QDebug *)apQStack_70);
  QDebug::~QDebug((QDebug *)apQStack_60);
  QDebug::~QDebug((QDebug *)apQStack_80);
  QInputMethodEvent::QInputMethodEvent((QInputMethodEvent *)&ppuStack_4c);
  iVar5 = operator==(param_1,(QString *)&DAT_0004af14);
  if (iVar5 == 0) {
    iVar5 = operator==(param_1,(QString *)&DAT_0004af10);
    if (iVar5 == 0) {
      QInputMethodEvent::setCommitString((QString *)&ppuStack_4c,(int)param_1,0);
    }
    else {
      QInputMethodQueryEvent::QInputMethodQueryEvent((QInputMethodQueryEvent *)apQStack_60,8);
      pQVar2 = (QObject *)0x0;
      if ((*(int *)(this + 0x14) != 0) &&
         (pQVar2 = (QObject *)0x0, *(int *)(*(int *)(this + 0x14) + 4) != 0)) {
        pQVar2 = *(QObject **)(this + 0x18);
      }
      bStack_56 = bStack_56 & 0xfd;
      QCoreApplication::notifyInternal2(pQVar2,(QEvent *)apQStack_60);
      QInputMethodQueryEvent::value((QChar *)apQStack_70,(QString *)apQStack_60,8);
      iVar5 = QVariant::toInt((bool *)apQStack_70);
      if (0 < iVar5) {
        apQStack_80[0] = (QTextStream *)&DAT_0003ca1c;
        QInputMethodEvent::setCommitString((QString *)&ppuStack_4c,(int)apQStack_80,-1);
        if (*(int *)apQStack_80[0] == 0) {
LAB_00032b88:
          QArrayData::deallocate((QArrayData *)apQStack_80[0],2,4);
        }
        else if (*(int *)apQStack_80[0] != -1) {
          do {
            iVar5 = *(int *)apQStack_80[0];
            bVar1 = (bool)hasExclusiveAccess(apQStack_80[0]);
          } while (!bVar1);
          *(int *)apQStack_80[0] = iVar5 + -1;
          if (iVar5 + -1 == 0) goto LAB_00032b88;
        }
      }
      QVariant::~QVariant((QVariant *)apQStack_70);
      QInputMethodQueryEvent::~QInputMethodQueryEvent((QInputMethodQueryEvent *)apQStack_60);
    }
  }
  else {
    QInputMethodQueryEvent::QInputMethodQueryEvent((QInputMethodQueryEvent *)apQStack_60,0x48);
    pQVar2 = (QObject *)0x0;
    if ((*(int *)(this + 0x14) != 0) &&
       (pQVar2 = (QObject *)0x0, *(int *)(*(int *)(this + 0x14) + 4) != 0)) {
      pQVar2 = *(QObject **)(this + 0x18);
    }
    bStack_56 = bStack_56 & 0xfd;
    QCoreApplication::notifyInternal2(pQVar2,(QEvent *)apQStack_60);
    QInputMethodQueryEvent::value((QDebug *)apQStack_80,(QString *)apQStack_60,8);
    QInputMethodQueryEvent::value((QChar *)apQStack_70,(QString *)apQStack_60,0x40);
    pQStack_84 = (QArrayData *)&DAT_0003ca08;
    iVar5 = QVariant::toInt((bool *)apQStack_80);
    QVariant::toInt((bool *)apQStack_70);
    QInputMethodEvent::setCommitString((QString *)&ppuStack_4c,(int)&pQStack_84,-iVar5);
    if (*(int *)pQStack_84 == 0) {
LAB_000329f0:
      QArrayData::deallocate(pQStack_84,2,4);
    }
    else if (*(int *)pQStack_84 != -1) {
      do {
        iVar5 = *(int *)pQStack_84;
        bVar1 = (bool)hasExclusiveAccess(pQStack_84);
      } while (!bVar1);
      *(int *)pQStack_84 = iVar5 + -1;
      if (iVar5 + -1 == 0) goto LAB_000329f0;
    }
    QVariant::~QVariant((QVariant *)apQStack_70);
    QVariant::~QVariant((QVariant *)apQStack_80);
    QInputMethodQueryEvent::~QInputMethodQueryEvent((QInputMethodQueryEvent *)apQStack_60);
  }
  pQVar2 = (QObject *)0x0;
  if ((*(int *)(this + 0x14) != 0) &&
     (pQVar2 = (QObject *)0x0, *(int *)(*(int *)(this + 0x14) + 4) != 0)) {
    pQVar2 = *(QObject **)(this + 0x18);
  }
  uStack_44 = uStack_44 & 0xfffdffff;
  QCoreApplication::notifyInternal2(pQVar2,(QEvent *)&ppuStack_4c);
  ppuStack_4c = &PTR__QInputMethodEvent_0004a0d8;
  if (*(int *)pQStack_38 == 0) {
LAB_00032a60:
    QArrayData::deallocate(pQStack_38,2,4);
  }
  else if (*(int *)pQStack_38 != -1) {
    do {
      iVar5 = *(int *)pQStack_38;
      bVar1 = (bool)hasExclusiveAccess(pQStack_38);
    } while (!bVar1);
    *(int *)pQStack_38 = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_00032a60;
  }
  if (*piStack_3c == 0) {
LAB_00032a7c:
    FUN_00030838(piStack_3c);
  }
  else if (*piStack_3c != -1) {
    do {
      iVar5 = *piStack_3c;
      bVar1 = (bool)hasExclusiveAccess(piStack_3c);
    } while (!bVar1);
    *piStack_3c = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_00032a7c;
  }
  if (*(int *)pQStack_40 == 0) {
LAB_00032a90:
    QArrayData::deallocate(pQStack_40,2,4);
  }
  else if (*(int *)pQStack_40 != -1) {
    do {
      iVar5 = *(int *)pQStack_40;
      bVar1 = (bool)hasExclusiveAccess(pQStack_40);
    } while (!bVar1);
    *(int *)pQStack_40 = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_00032a90;
  }
  QEvent::~QEvent((QEvent *)&ppuStack_4c);
LAB_00032aa4:
  if (iStack_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== deleteCharacter @ 00032dfc size=76

/* WARNING: Removing unreachable block (ram,0x00032abc) */
/* WARNING: Removing unreachable block (ram,0x00032ac8) */
/* WARNING: Removing unreachable block (ram,0x00032e44) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* VirtualKeyboardAdapter::deleteCharacter() */

void __thiscall VirtualKeyboardAdapter::deleteCharacter(VirtualKeyboardAdapter *this)

{
  bool bVar1;
  QTextStream *this_00;
  QObject *pQVar2;
  char *pcVar3;
  undefined4 uVar4;
  int iVar5;
  QArrayData *pQStack_84;
  QTextStream *apQStack_80 [4];
  QTextStream *apQStack_70 [4];
  QArrayData *apQStack_60 [2];
  byte bStack_56;
  undefined **ppuStack_4c;
  undefined4 uStack_48;
  uint uStack_44;
  QArrayData *pQStack_40;
  int *piStack_3c;
  QArrayData *pQStack_38;
  int iStack_2c;
  
  iStack_2c = __stack_chk_guard;
  if ((((*(int *)(this + 0x14) == 0) || (*(int *)(*(int *)(this + 0x14) + 4) == 0)) ||
      (*(int *)(this + 0x18) == 0)) || (this[0x1c] == (VirtualKeyboardAdapter)0x0))
  goto LAB_00032aa4;
  piStack_3c = (int *)s_default_0003b624;
  ppuStack_4c = (undefined **)0x2;
  uStack_48 = 0;
  uStack_44 = 0;
  pQStack_40 = (QArrayData *)0x0;
  QMessageLogger::debug();
  this_00 = apQStack_80[0];
  QString::fromUtf8_helper((char *)apQStack_60,0x3ca30);
  QTextStream::operator<<(this_00,(QString *)apQStack_60);
  if (*(int *)apQStack_60[0] == 0) {
LAB_00032ad0:
    QArrayData::deallocate(apQStack_60[0],2,4);
  }
  else if (*(int *)apQStack_60[0] != -1) {
    do {
      iVar5 = *(int *)apQStack_60[0];
      bVar1 = (bool)hasExclusiveAccess(apQStack_60[0]);
    } while (!bVar1);
    *(int *)apQStack_60[0] = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_00032ad0;
  }
  if (apQStack_80[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(apQStack_80[0],' ');
  }
  iVar5 = *(int *)(this + 0x14);
  *(int *)(apQStack_80[0] + 0xc) = *(int *)(apQStack_80[0] + 0xc) + 1;
  uVar4 = 0;
  if ((iVar5 != 0) && (uVar4 = 0, *(int *)(iVar5 + 4) != 0)) {
    uVar4 = *(undefined4 *)(this + 0x18);
  }
  operator<<((QChar *)apQStack_70,(QString *)apQStack_60,uVar4);
  iVar5 = keyEventValid(this);
  if (iVar5 == 0) {
    pcVar3 = "false";
  }
  else {
    pcVar3 = "true";
  }
  QTextStream::operator<<(apQStack_70[0],pcVar3);
  if (apQStack_70[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(apQStack_70[0],' ');
  }
  pcVar3 = "true";
  if (this[0x1c] == (VirtualKeyboardAdapter)0x0) {
    pcVar3 = "false";
  }
  QTextStream::operator<<(apQStack_70[0],pcVar3);
  if (apQStack_70[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(apQStack_70[0],' ');
  }
  QDebug::putString((QChar *)apQStack_70,_DAT_0004af10 + *(int *)(_DAT_0004af10 + 0xc));
  if (apQStack_70[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(apQStack_70[0],' ');
  }
  QDebug::putString((QChar *)apQStack_70,
                    *(int *)(this + 0x20) + *(int *)(*(int *)(this + 0x20) + 0xc));
  if (apQStack_70[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(apQStack_70[0],' ');
  }
  QDebug::putString((QChar *)apQStack_70,
                    *(int *)(this + 0x24) + *(int *)(*(int *)(this + 0x24) + 0xc));
  if (apQStack_70[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(apQStack_70[0],' ');
  }
  QDebug::~QDebug((QDebug *)apQStack_70);
  QDebug::~QDebug((QDebug *)apQStack_60);
  QDebug::~QDebug((QDebug *)apQStack_80);
  QInputMethodEvent::QInputMethodEvent((QInputMethodEvent *)&ppuStack_4c);
  iVar5 = operator==((QString *)&DAT_0004af10,(QString *)&DAT_0004af14);
  if (iVar5 == 0) {
    iVar5 = operator==((QString *)&DAT_0004af10,(QString *)&DAT_0004af10);
    if (iVar5 == 0) {
      QInputMethodEvent::setCommitString((QString *)&ppuStack_4c,0x4af10,0);
    }
    else {
      QInputMethodQueryEvent::QInputMethodQueryEvent((QInputMethodQueryEvent *)apQStack_60,8);
      pQVar2 = (QObject *)0x0;
      if ((*(int *)(this + 0x14) != 0) &&
         (pQVar2 = (QObject *)0x0, *(int *)(*(int *)(this + 0x14) + 4) != 0)) {
        pQVar2 = *(QObject **)(this + 0x18);
      }
      bStack_56 = bStack_56 & 0xfd;
      QCoreApplication::notifyInternal2(pQVar2,(QEvent *)apQStack_60);
      QInputMethodQueryEvent::value((QChar *)apQStack_70,(QString *)apQStack_60,8);
      iVar5 = QVariant::toInt((bool *)apQStack_70);
      if (0 < iVar5) {
        apQStack_80[0] = (QTextStream *)&DAT_0003ca1c;
        QInputMethodEvent::setCommitString((QString *)&ppuStack_4c,(int)apQStack_80,-1);
        if (*(int *)apQStack_80[0] == 0) {
LAB_00032b88:
          QArrayData::deallocate((QArrayData *)apQStack_80[0],2,4);
        }
        else if (*(int *)apQStack_80[0] != -1) {
          do {
            iVar5 = *(int *)apQStack_80[0];
            bVar1 = (bool)hasExclusiveAccess(apQStack_80[0]);
          } while (!bVar1);
          *(int *)apQStack_80[0] = iVar5 + -1;
          if (iVar5 + -1 == 0) goto LAB_00032b88;
        }
      }
      QVariant::~QVariant((QVariant *)apQStack_70);
      QInputMethodQueryEvent::~QInputMethodQueryEvent((QInputMethodQueryEvent *)apQStack_60);
    }
  }
  else {
    QInputMethodQueryEvent::QInputMethodQueryEvent((QInputMethodQueryEvent *)apQStack_60,0x48);
    pQVar2 = (QObject *)0x0;
    if ((*(int *)(this + 0x14) != 0) &&
       (pQVar2 = (QObject *)0x0, *(int *)(*(int *)(this + 0x14) + 4) != 0)) {
      pQVar2 = *(QObject **)(this + 0x18);
    }
    bStack_56 = bStack_56 & 0xfd;
    QCoreApplication::notifyInternal2(pQVar2,(QEvent *)apQStack_60);
    QInputMethodQueryEvent::value((QDebug *)apQStack_80,(QString *)apQStack_60,8);
    QInputMethodQueryEvent::value((QChar *)apQStack_70,(QString *)apQStack_60,0x40);
    pQStack_84 = (QArrayData *)&DAT_0003ca08;
    iVar5 = QVariant::toInt((bool *)apQStack_80);
    QVariant::toInt((bool *)apQStack_70);
    QInputMethodEvent::setCommitString((QString *)&ppuStack_4c,(int)&pQStack_84,-iVar5);
    if (*(int *)pQStack_84 == 0) {
LAB_000329f0:
      QArrayData::deallocate(pQStack_84,2,4);
    }
    else if (*(int *)pQStack_84 != -1) {
      do {
        iVar5 = *(int *)pQStack_84;
        bVar1 = (bool)hasExclusiveAccess(pQStack_84);
      } while (!bVar1);
      *(int *)pQStack_84 = iVar5 + -1;
      if (iVar5 + -1 == 0) goto LAB_000329f0;
    }
    QVariant::~QVariant((QVariant *)apQStack_70);
    QVariant::~QVariant((QVariant *)apQStack_80);
    QInputMethodQueryEvent::~QInputMethodQueryEvent((QInputMethodQueryEvent *)apQStack_60);
  }
  pQVar2 = (QObject *)0x0;
  if ((*(int *)(this + 0x14) != 0) &&
     (pQVar2 = (QObject *)0x0, *(int *)(*(int *)(this + 0x14) + 4) != 0)) {
    pQVar2 = *(QObject **)(this + 0x18);
  }
  uStack_44 = uStack_44 & 0xfffdffff;
  QCoreApplication::notifyInternal2(pQVar2,(QEvent *)&ppuStack_4c);
  ppuStack_4c = &PTR__QInputMethodEvent_0004a0d8;
  if (*(int *)pQStack_38 == 0) {
LAB_00032a60:
    QArrayData::deallocate(pQStack_38,2,4);
  }
  else if (*(int *)pQStack_38 != -1) {
    do {
      iVar5 = *(int *)pQStack_38;
      bVar1 = (bool)hasExclusiveAccess(pQStack_38);
    } while (!bVar1);
    *(int *)pQStack_38 = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_00032a60;
  }
  if (*piStack_3c == 0) {
LAB_00032a7c:
    FUN_00030838(piStack_3c);
  }
  else if (*piStack_3c != -1) {
    do {
      iVar5 = *piStack_3c;
      bVar1 = (bool)hasExclusiveAccess(piStack_3c);
    } while (!bVar1);
    *piStack_3c = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_00032a7c;
  }
  if (*(int *)pQStack_40 == 0) {
LAB_00032a90:
    QArrayData::deallocate(pQStack_40,2,4);
  }
  else if (*(int *)pQStack_40 != -1) {
    do {
      iVar5 = *(int *)pQStack_40;
      bVar1 = (bool)hasExclusiveAccess(pQStack_40);
    } while (!bVar1);
    *(int *)pQStack_40 = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_00032a90;
  }
  QEvent::~QEvent((QEvent *)&ppuStack_4c);
LAB_00032aa4:
  if (iStack_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== onKeyboardKeyClicked @ 00032e54 size=80

/* WARNING: Removing unreachable block (ram,0x00032e94) */
/* VirtualKeyboardAdapter::onKeyboardKeyClicked(QString const&) */

void __thiscall
VirtualKeyboardAdapter::onKeyboardKeyClicked(VirtualKeyboardAdapter *this,QString *param_1)

{
  bool bVar1;
  QTextStream *this_00;
  QObject *pQVar2;
  char *pcVar3;
  undefined4 uVar4;
  int iVar5;
  QArrayData *pQStack_84;
  QTextStream *apQStack_80 [4];
  QTextStream *apQStack_70 [4];
  QArrayData *apQStack_60 [2];
  byte bStack_56;
  undefined **ppuStack_4c;
  undefined4 uStack_48;
  uint uStack_44;
  QArrayData *pQStack_40;
  int *piStack_3c;
  QArrayData *pQStack_38;
  int iStack_2c;
  
  iStack_2c = __stack_chk_guard;
  iVar5 = keyEventValid(this);
  if ((((iVar5 == 0) || (*(int *)(this + 0x14) == 0)) || (*(int *)(*(int *)(this + 0x14) + 4) == 0))
     || ((*(int *)(this + 0x18) == 0 || (this[0x1c] == (VirtualKeyboardAdapter)0x0))))
  goto LAB_00032aa4;
  piStack_3c = (int *)s_default_0003b624;
  ppuStack_4c = (undefined **)0x2;
  uStack_48 = 0;
  uStack_44 = 0;
  pQStack_40 = (QArrayData *)0x0;
  QMessageLogger::debug();
  this_00 = apQStack_80[0];
  QString::fromUtf8_helper((char *)apQStack_60,0x3ca30);
  QTextStream::operator<<(this_00,(QString *)apQStack_60);
  if (*(int *)apQStack_60[0] == 0) {
LAB_00032ad0:
    QArrayData::deallocate(apQStack_60[0],2,4);
  }
  else if (*(int *)apQStack_60[0] != -1) {
    do {
      iVar5 = *(int *)apQStack_60[0];
      bVar1 = (bool)hasExclusiveAccess(apQStack_60[0]);
    } while (!bVar1);
    *(int *)apQStack_60[0] = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_00032ad0;
  }
  if (apQStack_80[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(apQStack_80[0],' ');
  }
  iVar5 = *(int *)(this + 0x14);
  *(int *)(apQStack_80[0] + 0xc) = *(int *)(apQStack_80[0] + 0xc) + 1;
  uVar4 = 0;
  if ((iVar5 != 0) && (uVar4 = 0, *(int *)(iVar5 + 4) != 0)) {
    uVar4 = *(undefined4 *)(this + 0x18);
  }
  operator<<((QChar *)apQStack_70,(QString *)apQStack_60,uVar4);
  iVar5 = keyEventValid(this);
  if (iVar5 == 0) {
    pcVar3 = "false";
  }
  else {
    pcVar3 = "true";
  }
  QTextStream::operator<<(apQStack_70[0],pcVar3);
  if (apQStack_70[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(apQStack_70[0],' ');
  }
  pcVar3 = "true";
  if (this[0x1c] == (VirtualKeyboardAdapter)0x0) {
    pcVar3 = "false";
  }
  QTextStream::operator<<(apQStack_70[0],pcVar3);
  if (apQStack_70[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(apQStack_70[0],' ');
  }
  QDebug::putString((QChar *)apQStack_70,*(int *)param_1 + *(int *)(*(int *)param_1 + 0xc));
  if (apQStack_70[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(apQStack_70[0],' ');
  }
  QDebug::putString((QChar *)apQStack_70,
                    *(int *)(this + 0x20) + *(int *)(*(int *)(this + 0x20) + 0xc));
  if (apQStack_70[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(apQStack_70[0],' ');
  }
  QDebug::putString((QChar *)apQStack_70,
                    *(int *)(this + 0x24) + *(int *)(*(int *)(this + 0x24) + 0xc));
  if (apQStack_70[0][0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(apQStack_70[0],' ');
  }
  QDebug::~QDebug((QDebug *)apQStack_70);
  QDebug::~QDebug((QDebug *)apQStack_60);
  QDebug::~QDebug((QDebug *)apQStack_80);
  QInputMethodEvent::QInputMethodEvent((QInputMethodEvent *)&ppuStack_4c);
  iVar5 = operator==(param_1,(QString *)&DAT_0004af14);
  if (iVar5 == 0) {
    iVar5 = operator==(param_1,(QString *)&DAT_0004af10);
    if (iVar5 == 0) {
      QInputMethodEvent::setCommitString((QString *)&ppuStack_4c,(int)param_1,0);
    }
    else {
      QInputMethodQueryEvent::QInputMethodQueryEvent((QInputMethodQueryEvent *)apQStack_60,8);
      pQVar2 = (QObject *)0x0;
      if ((*(int *)(this + 0x14) != 0) &&
         (pQVar2 = (QObject *)0x0, *(int *)(*(int *)(this + 0x14) + 4) != 0)) {
        pQVar2 = *(QObject **)(this + 0x18);
      }
      bStack_56 = bStack_56 & 0xfd;
      QCoreApplication::notifyInternal2(pQVar2,(QEvent *)apQStack_60);
      QInputMethodQueryEvent::value((QChar *)apQStack_70,(QString *)apQStack_60,8);
      iVar5 = QVariant::toInt((bool *)apQStack_70);
      if (0 < iVar5) {
        apQStack_80[0] = (QTextStream *)&DAT_0003ca1c;
        QInputMethodEvent::setCommitString((QString *)&ppuStack_4c,(int)apQStack_80,-1);
        if (*(int *)apQStack_80[0] == 0) {
LAB_00032b88:
          QArrayData::deallocate((QArrayData *)apQStack_80[0],2,4);
        }
        else if (*(int *)apQStack_80[0] != -1) {
          do {
            iVar5 = *(int *)apQStack_80[0];
            bVar1 = (bool)hasExclusiveAccess(apQStack_80[0]);
          } while (!bVar1);
          *(int *)apQStack_80[0] = iVar5 + -1;
          if (iVar5 + -1 == 0) goto LAB_00032b88;
        }
      }
      QVariant::~QVariant((QVariant *)apQStack_70);
      QInputMethodQueryEvent::~QInputMethodQueryEvent((QInputMethodQueryEvent *)apQStack_60);
    }
  }
  else {
    QInputMethodQueryEvent::QInputMethodQueryEvent((QInputMethodQueryEvent *)apQStack_60,0x48);
    pQVar2 = (QObject *)0x0;
    if ((*(int *)(this + 0x14) != 0) &&
       (pQVar2 = (QObject *)0x0, *(int *)(*(int *)(this + 0x14) + 4) != 0)) {
      pQVar2 = *(QObject **)(this + 0x18);
    }
    bStack_56 = bStack_56 & 0xfd;
    QCoreApplication::notifyInternal2(pQVar2,(QEvent *)apQStack_60);
    QInputMethodQueryEvent::value((QDebug *)apQStack_80,(QString *)apQStack_60,8);
    QInputMethodQueryEvent::value((QChar *)apQStack_70,(QString *)apQStack_60,0x40);
    pQStack_84 = (QArrayData *)&DAT_0003ca08;
    iVar5 = QVariant::toInt((bool *)apQStack_80);
    QVariant::toInt((bool *)apQStack_70);
    QInputMethodEvent::setCommitString((QString *)&ppuStack_4c,(int)&pQStack_84,-iVar5);
    if (*(int *)pQStack_84 == 0) {
LAB_000329f0:
      QArrayData::deallocate(pQStack_84,2,4);
    }
    else if (*(int *)pQStack_84 != -1) {
      do {
        iVar5 = *(int *)pQStack_84;
        bVar1 = (bool)hasExclusiveAccess(pQStack_84);
      } while (!bVar1);
      *(int *)pQStack_84 = iVar5 + -1;
      if (iVar5 + -1 == 0) goto LAB_000329f0;
    }
    QVariant::~QVariant((QVariant *)apQStack_70);
    QVariant::~QVariant((QVariant *)apQStack_80);
    QInputMethodQueryEvent::~QInputMethodQueryEvent((QInputMethodQueryEvent *)apQStack_60);
  }
  pQVar2 = (QObject *)0x0;
  if ((*(int *)(this + 0x14) != 0) &&
     (pQVar2 = (QObject *)0x0, *(int *)(*(int *)(this + 0x14) + 4) != 0)) {
    pQVar2 = *(QObject **)(this + 0x18);
  }
  uStack_44 = uStack_44 & 0xfffdffff;
  QCoreApplication::notifyInternal2(pQVar2,(QEvent *)&ppuStack_4c);
  ppuStack_4c = &PTR__QInputMethodEvent_0004a0d8;
  if (*(int *)pQStack_38 == 0) {
LAB_00032a60:
    QArrayData::deallocate(pQStack_38,2,4);
  }
  else if (*(int *)pQStack_38 != -1) {
    do {
      iVar5 = *(int *)pQStack_38;
      bVar1 = (bool)hasExclusiveAccess(pQStack_38);
    } while (!bVar1);
    *(int *)pQStack_38 = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_00032a60;
  }
  if (*piStack_3c == 0) {
LAB_00032a7c:
    FUN_00030838(piStack_3c);
  }
  else if (*piStack_3c != -1) {
    do {
      iVar5 = *piStack_3c;
      bVar1 = (bool)hasExclusiveAccess(piStack_3c);
    } while (!bVar1);
    *piStack_3c = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_00032a7c;
  }
  if (*(int *)pQStack_40 == 0) {
LAB_00032a90:
    QArrayData::deallocate(pQStack_40,2,4);
  }
  else if (*(int *)pQStack_40 != -1) {
    do {
      iVar5 = *(int *)pQStack_40;
      bVar1 = (bool)hasExclusiveAccess(pQStack_40);
    } while (!bVar1);
    *(int *)pQStack_40 = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_00032a90;
  }
  QEvent::~QEvent((QEvent *)&ppuStack_4c);
LAB_00032aa4:
  if (iStack_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== Destruct @ 00032ea0 size=64

/* WARNING: Removing unreachable block (ram,0x00032edc) */
/* QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusVariant, true>::Destruct(void*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusVariant,true>::Destruct(void *param_1)

{
  QVariant::~QVariant(param_1);
  return;
}



//==== Construct @ 00032ee8 size=136

/* QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusVariant, true>::Construct(void*, void const*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusVariant,true>::Construct
               (void *param_1,void *param_2)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  if (param_2 == (void *)0x0) {
    if (param_1 != (void *)0x0) {
      *(undefined4 *)param_1 = 0;
      *(uint *)((int)param_1 + 8) = *(uint *)((int)param_1 + 8) & 0xc0000000;
      *(undefined1 *)((int)param_1 + 0xb) = 0x80;
    }
  }
  else if (param_1 != (void *)0x0) {
    QVariant::QVariant(param_1,param_2);
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== impl @ 00032f78 size=240

/* QtPrivate::QSlotObject<void (VirtualKeyboardAdapter::*)(QString const&), QtPrivate::List<QString
   const&>, void>::impl(int, QtPrivate::QSlotObjectBase*, QObject*, void**, bool*) */

void QtPrivate::
     QSlotObject<void(VirtualKeyboardAdapter::*)(QString_const&),QtPrivate::List<QString_const&>,void>
     ::impl(int param_1,QSlotObjectBase *param_2,QObject *param_3,void **param_4,bool *param_5)

{
  int iVar1;
  int iVar2;
  QObject *pQVar3;
  bool bVar4;
  code *pcVar5;
  
  iVar2 = __stack_chk_guard;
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
    (*pcVar5)(pQVar3,param_4[1]);
    goto LAB_00032fb4;
  }
  if (param_1 != 2) {
    if ((param_1 == 0) && (param_2 != (QSlotObjectBase *)0x0)) {
      operator_delete(param_2);
      return;
    }
    goto LAB_00032fb4;
  }
  if (*param_4 == *(void **)(param_2 + 8)) {
    if (param_4[1] == *(void **)(param_2 + 0xc)) {
      bVar4 = true;
    }
    else {
      if (*param_4 != (void *)0x0) goto LAB_00033004;
      bVar4 = false;
      if (((uint)*(void **)(param_2 + 0xc) & 1) == 0) {
        bVar4 = (bool)((byte)param_4[1] & 1 ^ 1);
      }
    }
  }
  else {
LAB_00033004:
    bVar4 = false;
  }
  *param_5 = bVar4;
LAB_00032fb4:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== impl @ 00033070 size=240

/* QtPrivate::QSlotObject<void (VirtualKeyboardAdapter::*)(QDBusVariant const&),
   QtPrivate::List<QDBusVariant const&>, void>::impl(int, QtPrivate::QSlotObjectBase*, QObject*,
   void**, bool*) */

void QtPrivate::
     QSlotObject<void(VirtualKeyboardAdapter::*)(QDBusVariant_const&),QtPrivate::List<QDBusVariant_const&>,void>
     ::impl(int param_1,QSlotObjectBase *param_2,QObject *param_3,void **param_4,bool *param_5)

{
  int iVar1;
  int iVar2;
  QObject *pQVar3;
  bool bVar4;
  code *pcVar5;
  
  iVar2 = __stack_chk_guard;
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
    (*pcVar5)(pQVar3,param_4[1]);
    goto LAB_000330ac;
  }
  if (param_1 != 2) {
    if ((param_1 == 0) && (param_2 != (QSlotObjectBase *)0x0)) {
      operator_delete(param_2);
      return;
    }
    goto LAB_000330ac;
  }
  if (*param_4 == *(void **)(param_2 + 8)) {
    if (param_4[1] == *(void **)(param_2 + 0xc)) {
      bVar4 = true;
    }
    else {
      if (*param_4 != (void *)0x0) goto LAB_000330fc;
      bVar4 = false;
      if (((uint)*(void **)(param_2 + 0xc) & 1) == 0) {
        bVar4 = (bool)((byte)param_4[1] & 1 ^ 1);
      }
    }
  }
  else {
LAB_000330fc:
    bVar4 = false;
  }
  *param_5 = bVar4;
LAB_000330ac:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== impl @ 00033168 size=244

/* QtPrivate::QSlotObject<void (VirtualKeyboardAdapter::*)(QString const&, bool),
   QtPrivate::List<QString const&, bool>, void>::impl(int, QtPrivate::QSlotObjectBase*, QObject*,
   void**, bool*) */

void QtPrivate::
     QSlotObject<void(VirtualKeyboardAdapter::*)(QString_const&,bool),QtPrivate::List<QString_const&,bool>,void>
     ::impl(int param_1,QSlotObjectBase *param_2,QObject *param_3,void **param_4,bool *param_5)

{
  int iVar1;
  int iVar2;
  QObject *pQVar3;
  bool bVar4;
  code *pcVar5;
  
  iVar2 = __stack_chk_guard;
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
    (*pcVar5)(pQVar3,param_4[1],*(undefined1 *)param_4[2]);
    goto LAB_000331a4;
  }
  if (param_1 != 2) {
    if ((param_1 == 0) && (param_2 != (QSlotObjectBase *)0x0)) {
      operator_delete(param_2);
      return;
    }
    goto LAB_000331a4;
  }
  if (*param_4 == *(void **)(param_2 + 8)) {
    if (param_4[1] == *(void **)(param_2 + 0xc)) {
      bVar4 = true;
    }
    else {
      if (*param_4 != (void *)0x0) goto LAB_000331f4;
      bVar4 = false;
      if (((uint)*(void **)(param_2 + 0xc) & 1) == 0) {
        bVar4 = (bool)((byte)param_4[1] & 1 ^ 1);
      }
    }
  }
  else {
LAB_000331f4:
    bVar4 = false;
  }
  *param_5 = bVar4;
LAB_000331a4:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== ~QInputMethodEvent @ 00033264 size=300

/* QInputMethodEvent::~QInputMethodEvent() */

void __thiscall QInputMethodEvent::~QInputMethodEvent(QInputMethodEvent *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int *piVar4;
  int iVar5;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 0x14);
  iVar5 = *(int *)pQVar3;
  *(undefined ***)this = &PTR__QInputMethodEvent_0004a0d8;
  if (iVar5 == 0) {
LAB_000332a8:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (iVar5 != -1) {
    do {
      iVar5 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar5 + -1;
    if (iVar5 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x14);
      goto LAB_000332a8;
    }
  }
  piVar4 = *(int **)(this + 0x10);
  if (*piVar4 == 0) {
LAB_000332c4:
    FUN_00030838(piVar4);
  }
  else if (*piVar4 != -1) {
    do {
      iVar5 = *piVar4;
      bVar1 = (bool)hasExclusiveAccess(piVar4);
    } while (!bVar1);
    *piVar4 = iVar5 + -1;
    if (iVar5 + -1 == 0) {
      piVar4 = *(int **)(this + 0x10);
      goto LAB_000332c4;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0xc);
  if (*(int *)pQVar3 != 0) {
    if (*(int *)pQVar3 == -1) goto LAB_000332e4;
    do {
      iVar5 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar5 + -1;
    if (iVar5 + -1 != 0) goto LAB_000332e4;
    pQVar3 = *(QArrayData **)(this + 0xc);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_000332e4:
  QEvent::~QEvent((QEvent *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~QInputMethodEvent @ 0003339c size=308

/* QInputMethodEvent::~QInputMethodEvent() */

void __thiscall QInputMethodEvent::~QInputMethodEvent(QInputMethodEvent *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int *piVar4;
  int iVar5;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 0x14);
  iVar5 = *(int *)pQVar3;
  *(undefined ***)this = &PTR__QInputMethodEvent_0004a0d8;
  if (iVar5 == 0) {
LAB_000333e0:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (iVar5 != -1) {
    do {
      iVar5 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar5 + -1;
    if (iVar5 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x14);
      goto LAB_000333e0;
    }
  }
  piVar4 = *(int **)(this + 0x10);
  if (*piVar4 == 0) {
LAB_000333fc:
    FUN_00030838(piVar4);
  }
  else if (*piVar4 != -1) {
    do {
      iVar5 = *piVar4;
      bVar1 = (bool)hasExclusiveAccess(piVar4);
    } while (!bVar1);
    *piVar4 = iVar5 + -1;
    if (iVar5 + -1 == 0) {
      piVar4 = *(int **)(this + 0x10);
      goto LAB_000333fc;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0xc);
  if (*(int *)pQVar3 != 0) {
    if (*(int *)pQVar3 == -1) goto LAB_0003341c;
    do {
      iVar5 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar5 + -1;
    if (iVar5 + -1 != 0) goto LAB_0003341c;
    pQVar3 = *(QArrayData **)(this + 0xc);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_0003341c:
  QEvent::~QEvent((QEvent *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== fromUtf8 @ 000334dc size=188

/* QString::fromUtf8(QByteArray const&) */

void __thiscall QString::fromUtf8(QString *this,QByteArray *param_1)

{
  int iVar1;
  int iVar2;
  char *__s;
  int iVar4;
  int iVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = *(int *)param_1;
  __s = (char *)(iVar2 + *(int *)(iVar2 + 0xc));
  if (((__s != (char *)0x0) && (*(int *)(iVar2 + 4) != 0)) &&
     (*(char *)(iVar2 + *(int *)(iVar2 + 0xc)) != '\0')) {
    iVar3 = 0;
    do {
      iVar4 = iVar3;
      iVar3 = iVar4 + 1;
      if (*(int *)(iVar2 + 4) == iVar3) break;
    } while (__s[iVar3] != '\0');
    if (iVar4 == -2) {
      strlen(__s);
    }
  }
  ::QString::fromUtf8_helper((char *)this,(int)__s);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== qt_metatype_id @ 000335a0 size=240

/* QMetaTypeId<QDBusVariant>::qt_metatype_id() */

void QMetaTypeId<QDBusVariant>::qt_metatype_id(void)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  QArrayData *local_20;
  int local_1c;
  
  local_1c = __stack_chk_guard;
  DataMemoryBarrier(0xf);
  if (qt_metatype_id()::metatype_id != 0) goto LAB_000335dc;
  QMetaObject::normalizedType((char *)&local_20);
  iVar2 = QMetaType::registerNormalizedType
                    (&local_20,
                     QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusVariant,true>::Destruct,
                     QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusVariant,true>::Construct,0x10,
                     0x103,0);
  if (*(int *)local_20 == 0) {
LAB_0003367c:
    QArrayData::deallocate(local_20,1,4);
  }
  else if (*(int *)local_20 != -1) {
    do {
      iVar3 = *(int *)local_20;
      bVar1 = (bool)hasExclusiveAccess(local_20);
    } while (!bVar1);
    *(int *)local_20 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_0003367c;
  }
  DataMemoryBarrier(0xf);
  qt_metatype_id()::metatype_id = iVar2;
LAB_000335dc:
  if (local_1c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== ~KeyboardIPCProxy @ 000336b4 size=88

/* KeyboardIPCProxy::~KeyboardIPCProxy() */

void __thiscall KeyboardIPCProxy::~KeyboardIPCProxy(KeyboardIPCProxy *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_0004a348;
  QDBusAbstractInterface::~QDBusAbstractInterface((QDBusAbstractInterface *)this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~KeyboardIPCProxy @ 00033718 size=80

/* KeyboardIPCProxy::~KeyboardIPCProxy() */

void __thiscall KeyboardIPCProxy::~KeyboardIPCProxy(KeyboardIPCProxy *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  ~KeyboardIPCProxy(this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== KeyboardIPCProxy @ 00033770 size=104

/* KeyboardIPCProxy::KeyboardIPCProxy(QString const&, QString const&, QDBusConnection const&,
   QObject*) */

void __thiscall
KeyboardIPCProxy::KeyboardIPCProxy
          (KeyboardIPCProxy *this,QString *param_1,QString *param_2,QDBusConnection *param_3,
          QObject *param_4)

{
  int iVar1;
  bool bVar2;
  
  iVar1 = __stack_chk_guard;
  QDBusAbstractInterface::QDBusAbstractInterface
            ((QDBusAbstractInterface *)this,param_1,param_2,"org.ovip.uifwk.keyboard",param_3,
             param_4);
  bVar2 = iVar1 != __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_0004a348;
  if (bVar2) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== sltInterfaceChanged @ 000337e8 size=248

/* SpeechHapticInteractionPriv::sltInterfaceChanged() */

void __thiscall SpeechHapticInteractionPriv::sltInterfaceChanged(SpeechHapticInteractionPriv *this)

{
  int iVar1;
  undefined4 *puVar2;
  Connection aCStack_40 [4];
  code *local_3c;
  undefined4 local_38;
  code *local_34;
  undefined4 local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  GenericServiceClient::getInterface();
  iVar1 = QMetaObject::cast((QObject *)&hmi::speech::IQtSpcListHapticInteraction::staticMetaObject);
  *(int *)(this + 0x14) = iVar1;
  if (iVar1 != 0) {
    local_3c = hmi::speech::IQtSpcListHapticInteraction::sgnCloseScreen;
    local_38 = 0;
    local_34 = sltCloseScreen;
    local_30 = 0;
    puVar2 = operator_new(0x10);
    *puVar2 = 1;
    puVar2[1] = QtPrivate::
                QSlotObject<void(SpeechHapticInteractionPriv::*)(hmi::speech::HMIDomain_const&,hmi::speech::screenTypes_const&),QtPrivate::List<hmi::speech::HMIDomain_const&,hmi::speech::screenTypes_const&>,void>
                ::impl;
    puVar2[2] = local_34;
    puVar2[3] = local_30;
    QObject::connectImpl
              (aCStack_40,iVar1,&local_3c,this,&local_34,puVar2,0,0,
               &hmi::speech::IQtSpcListHapticInteraction::staticMetaObject);
    QMetaObject::Connection::~Connection(aCStack_40);
  }
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sltCloseScreen @ 000338f8 size=72

/* WARNING: Removing unreachable block (ram,0x0003393c) */
/* SpeechHapticInteractionPriv::sltCloseScreen(hmi::speech::HMIDomain const&,
   hmi::speech::screenTypes const&) */

void __thiscall
SpeechHapticInteractionPriv::sltCloseScreen
          (SpeechHapticInteractionPriv *this,HMIDomain *param_1,screenTypes *param_2)

{
  undefined4 uStack_28;
  undefined4 uStack_24;
  void *pvStack_20;
  undefined4 *puStack_1c;
  undefined1 *puStack_18;
  int iStack_14;
  
  uStack_24 = *(undefined4 *)param_1;
  uStack_28 = *(undefined4 *)param_2;
  puStack_18 = (undefined1 *)&uStack_28;
  pvStack_20 = (void *)0x0;
  puStack_1c = &uStack_24;
  iStack_14 = __stack_chk_guard;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,&pvStack_20);
  if (iStack_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== connectToService @ 00033948 size=956

/* SpeechHapticInteractionPriv::connectToService(UiKitSpeechTypes::HMIDomain) */

void __thiscall
SpeechHapticInteractionPriv::connectToService(SpeechHapticInteractionPriv *this,int param_2)

{
  bool bVar1;
  QArrayData *pQVar2;
  undefined4 *puVar3;
  int iVar4;
  QTextStream *pQVar5;
  QArrayData *local_54;
  Connection aCStack_50 [4];
  QTextStream *local_4c;
  QArrayData *local_48;
  undefined4 local_44;
  code *local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  local_30 = s_default_0003b624;
  local_40 = (code *)&DAT_00000002;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  pQVar5 = local_4c;
  QString::fromUtf8_helper((char *)&local_48,0x3cac4);
  QTextStream::operator<<(pQVar5,(QString *)&local_48);
  if (*(int *)local_48 == 0) {
LAB_000339e0:
    QArrayData::deallocate(local_48,2,4);
  }
  else if (*(int *)local_48 != -1) {
    do {
      iVar4 = *(int *)local_48;
      bVar1 = (bool)hasExclusiveAccess(local_48);
    } while (!bVar1);
    *(int *)local_48 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_000339e0;
  }
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  QTextStream::operator<<(local_4c,param_2);
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  QDebug::~QDebug((QDebug *)&local_4c);
  local_54 = *(QArrayData **)(this + 0x1c);
  if (1 < *(int *)local_54 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(local_54);
    } while (!bVar1);
    *(int *)local_54 = *(int *)local_54 + 1;
  }
  if (param_2 == 1) {
    QString::operator=((QString *)(this + 0x1c),(QString *)&DAT_0004af30);
    *(undefined4 *)(this + 0x18) = 1;
    pQVar5 = *(QTextStream **)(this + 0x1c);
LAB_00033c50:
    if (*(int *)(pQVar5 + 4) == 0) goto LAB_00033c5c;
LAB_00033ac8:
    iVar4 = QString::compare(&local_54,this + 0x1c,1);
    if (iVar4 == 0) goto LAB_00033c5c;
    local_48 = (QArrayData *)GenericServiceClient::sgnInterfaceChanged;
    local_44 = 0;
    local_40 = sltInterfaceChanged;
    local_3c = 0;
    puVar3 = operator_new(0x10);
    *puVar3 = 1;
    puVar3[1] = QtPrivate::
                QSlotObject<void(SpeechHapticInteractionPriv::*)(),QtPrivate::List<>,void>::impl;
    puVar3[2] = local_40;
    puVar3[3] = local_3c;
    QObject::connectImpl
              (aCStack_50,(QString *)(this + 8),(QString *)&local_48,this,&local_40,puVar3,0,0,
               &GenericServiceClient::staticMetaObject);
    QMetaObject::Connection::~Connection(aCStack_50);
    iVar4 = QString::toInt((bool *)&DAT_0004af38,0);
    QString::toInt((bool *)&DAT_0004af3c,0);
    GenericServiceClient::connectToService
              ((QString *)(this + 8),(QString *)&DAT_0004af40,(int)(this + 0x1c),iVar4);
    iVar4 = *(int *)local_54;
  }
  else {
    if (param_2 == 2) {
      QString::operator=((QString *)(this + 0x1c),(QString *)&DAT_0004af34);
      *(undefined4 *)(this + 0x18) = 2;
      pQVar5 = *(QTextStream **)(this + 0x1c);
      goto LAB_00033c50;
    }
    if (param_2 == 0) {
      QString::operator=((QString *)(this + 0x1c),(QString *)&DAT_0004af2c);
      pQVar5 = *(QTextStream **)(this + 0x1c);
      *(undefined4 *)(this + 0x18) = 0;
      goto LAB_00033c50;
    }
    QString::fromUtf8_helper((char *)&local_4c,0x3b7e8);
    pQVar2 = *(QArrayData **)(this + 0x1c);
    iVar4 = *(int *)pQVar2;
    *(QTextStream **)(this + 0x1c) = local_4c;
    if (iVar4 == 0) {
LAB_00033cf0:
      local_4c = (QTextStream *)pQVar2;
      QArrayData::deallocate(pQVar2,2,4);
    }
    else {
      pQVar5 = local_4c;
      local_4c = (QTextStream *)pQVar2;
      if (iVar4 == -1) goto LAB_00033c50;
      do {
        iVar4 = *(int *)pQVar2;
        bVar1 = (bool)hasExclusiveAccess(pQVar2);
      } while (!bVar1);
      *(int *)pQVar2 = iVar4 + -1;
      if (iVar4 + -1 == 0) goto LAB_00033cf0;
    }
    if (*(int *)(*(int *)(this + 0x1c) + 4) != 0) goto LAB_00033ac8;
LAB_00033c5c:
    iVar4 = *(int *)local_54;
  }
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_00033c78;
    do {
      iVar4 = *(int *)local_54;
      bVar1 = (bool)hasExclusiveAccess(local_54);
    } while (!bVar1);
    *(int *)local_54 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00033c78;
  }
  QArrayData::deallocate(local_54,2,4);
LAB_00033c78:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sltListLineSelected @ 00033d64 size=376

/* SpeechHapticInteractionPriv::sltListLineSelected(UiKitSpeechTypes::ScreenTypes, int) */

void __thiscall
SpeechHapticInteractionPriv::sltListLineSelected
          (SpeechHapticInteractionPriv *this,undefined4 param_2,int param_3)

{
  QTextStream QVar1;
  bool bVar2;
  QTextStream *this_00;
  int iVar3;
  QTextStream *local_48;
  QArrayData *local_44;
  undefined4 local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  if (*(int *)(this + 0x14) == 0) goto LAB_00033e84;
  local_30 = s_default_0003b624;
  local_40 = 2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  this_00 = local_48;
  QString::fromUtf8_helper((char *)&local_44,0x3cb14);
  QTextStream::operator<<(this_00,(QString *)&local_44);
  if (*(int *)local_44 == 0) {
LAB_00033ea0:
    QArrayData::deallocate(local_44,2,4);
    QVar1 = local_48[0x14];
  }
  else {
    if (*(int *)local_44 != -1) {
      do {
        iVar3 = *(int *)local_44;
        bVar2 = (bool)hasExclusiveAccess(local_44);
      } while (!bVar2);
      *(int *)local_44 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_00033ea0;
    }
    QVar1 = local_48[0x14];
  }
  if (QVar1 != (QTextStream)0x0) {
    QTextStream::operator<<(local_48,' ');
  }
  QTextStream::operator<<(local_48,param_3);
  if (local_48[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_48,' ');
  }
  QDebug::~QDebug((QDebug *)&local_48);
  local_40 = param_2;
  (**(code **)(**(int **)(this + 0x14) + 0x30))
            (*(int **)(this + 0x14),this + 0x18,&local_40,param_3);
LAB_00033e84:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sltListScrolled @ 00033f04 size=376

/* SpeechHapticInteractionPriv::sltListScrolled(UiKitSpeechTypes::ScreenTypes, int) */

void __thiscall
SpeechHapticInteractionPriv::sltListScrolled
          (SpeechHapticInteractionPriv *this,undefined4 param_2,int param_3)

{
  QTextStream QVar1;
  bool bVar2;
  QTextStream *this_00;
  int iVar3;
  QTextStream *local_48;
  QArrayData *local_44;
  undefined4 local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  if (*(int *)(this + 0x14) == 0) goto LAB_00034024;
  local_30 = s_default_0003b624;
  local_40 = 2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  this_00 = local_48;
  QString::fromUtf8_helper((char *)&local_44,0x3cb70);
  QTextStream::operator<<(this_00,(QString *)&local_44);
  if (*(int *)local_44 == 0) {
LAB_00034040:
    QArrayData::deallocate(local_44,2,4);
    QVar1 = local_48[0x14];
  }
  else {
    if (*(int *)local_44 != -1) {
      do {
        iVar3 = *(int *)local_44;
        bVar2 = (bool)hasExclusiveAccess(local_44);
      } while (!bVar2);
      *(int *)local_44 = iVar3 + -1;
      if (iVar3 + -1 == 0) goto LAB_00034040;
    }
    QVar1 = local_48[0x14];
  }
  if (QVar1 != (QTextStream)0x0) {
    QTextStream::operator<<(local_48,' ');
  }
  QTextStream::operator<<(local_48,param_3);
  if (local_48[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_48,' ');
  }
  QDebug::~QDebug((QDebug *)&local_48);
  local_40 = param_2;
  (**(code **)(**(int **)(this + 0x14) + 0x34))
            (*(int **)(this + 0x14),this + 0x18,&local_40,param_3);
LAB_00034024:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== SpeechHapticInteractionPriv @ 000340a4 size=132

/* SpeechHapticInteractionPriv::SpeechHapticInteractionPriv(QObject*) */

void __thiscall
SpeechHapticInteractionPriv::SpeechHapticInteractionPriv
          (SpeechHapticInteractionPriv *this,QObject *param_1)

{
  int iVar1;
  int iVar2;
  undefined4 uVar3;
  
  iVar1 = __stack_chk_guard;
  QObject::QObject((QObject *)this,param_1);
  *(undefined ***)this = &PTR_metaObject_0004a3a8;
  GenericServiceClient::GenericServiceClient((GenericServiceClient *)(this + 8));
  *(undefined4 *)(this + 0x14) = 0;
  *(undefined4 *)(this + 0x18) = 0;
  uVar3 = QString::fromAscii_helper("",0);
  iVar2 = __stack_chk_guard;
  *(undefined4 *)(this + 0x1c) = uVar3;
  if (iVar1 != iVar2) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~SpeechHapticInteractionPriv @ 00034150 size=172

/* SpeechHapticInteractionPriv::~SpeechHapticInteractionPriv() */

void __thiscall
SpeechHapticInteractionPriv::~SpeechHapticInteractionPriv(SpeechHapticInteractionPriv *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 0x1c);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_0004a3a8;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_000341a0;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_000341a0;
    pQVar3 = *(QArrayData **)(this + 0x1c);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_000341a0:
  GenericServiceClient::~GenericServiceClient((GenericServiceClient *)(this + 8));
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~SpeechHapticInteractionPriv @ 00034208 size=80

/* SpeechHapticInteractionPriv::~SpeechHapticInteractionPriv() */

void __thiscall
SpeechHapticInteractionPriv::~SpeechHapticInteractionPriv(SpeechHapticInteractionPriv *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  ~SpeechHapticInteractionPriv(this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== impl @ 00034260 size=236

/* QtPrivate::QSlotObject<void (SpeechHapticInteractionPriv::*)(), QtPrivate::List<>,
   void>::impl(int, QtPrivate::QSlotObjectBase*, QObject*, void**, bool*) */

void QtPrivate::QSlotObject<void(SpeechHapticInteractionPriv::*)(),QtPrivate::List<>,void>::impl
               (int param_1,QSlotObjectBase *param_2,QObject *param_3,void **param_4,bool *param_5)

{
  int iVar1;
  int iVar2;
  QObject *pQVar3;
  bool bVar4;
  code *pcVar5;
  
  iVar2 = __stack_chk_guard;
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
    goto LAB_0003429c;
  }
  if (param_1 != 2) {
    if ((param_1 == 0) && (param_2 != (QSlotObjectBase *)0x0)) {
      operator_delete(param_2);
      return;
    }
    goto LAB_0003429c;
  }
  if (*param_4 == *(void **)(param_2 + 8)) {
    if (param_4[1] == *(void **)(param_2 + 0xc)) {
      bVar4 = true;
    }
    else {
      if (*param_4 != (void *)0x0) goto LAB_000342ec;
      bVar4 = false;
      if (((uint)*(void **)(param_2 + 0xc) & 1) == 0) {
        bVar4 = (bool)((byte)param_4[1] & 1 ^ 1);
      }
    }
  }
  else {
LAB_000342ec:
    bVar4 = false;
  }
  *param_5 = bVar4;
LAB_0003429c:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== impl @ 00034354 size=240

/* QtPrivate::QSlotObject<void (SpeechHapticInteractionPriv::*)(hmi::speech::HMIDomain const&,
   hmi::speech::screenTypes const&), QtPrivate::List<hmi::speech::HMIDomain const&,
   hmi::speech::screenTypes const&>, void>::impl(int, QtPrivate::QSlotObjectBase*, QObject*, void**,
   bool*) */

void QtPrivate::
     QSlotObject<void(SpeechHapticInteractionPriv::*)(hmi::speech::HMIDomain_const&,hmi::speech::screenTypes_const&),QtPrivate::List<hmi::speech::HMIDomain_const&,hmi::speech::screenTypes_const&>,void>
     ::impl(int param_1,QSlotObjectBase *param_2,QObject *param_3,void **param_4,bool *param_5)

{
  int iVar1;
  int iVar2;
  QObject *pQVar3;
  bool bVar4;
  code *pcVar5;
  
  iVar2 = __stack_chk_guard;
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
    (*pcVar5)(pQVar3,param_4[1],param_4[2]);
    goto LAB_00034390;
  }
  if (param_1 != 2) {
    if ((param_1 == 0) && (param_2 != (QSlotObjectBase *)0x0)) {
      operator_delete(param_2);
      return;
    }
    goto LAB_00034390;
  }
  if (*param_4 == *(void **)(param_2 + 8)) {
    if (param_4[1] == *(void **)(param_2 + 0xc)) {
      bVar4 = true;
    }
    else {
      if (*param_4 != (void *)0x0) goto LAB_000343e0;
      bVar4 = false;
      if (((uint)*(void **)(param_2 + 0xc) & 1) == 0) {
        bVar4 = (bool)((byte)param_4[1] & 1 ^ 1);
      }
    }
  }
  else {
LAB_000343e0:
    bVar4 = false;
  }
  *param_5 = bVar4;
LAB_00034390:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== LanguageConstants @ 0003444c size=308

/* LanguageConstants::LanguageConstants(QObject*) */

void __thiscall LanguageConstants::LanguageConstants(LanguageConstants *this,QObject *param_1)

{
  bool bVar1;
  QTextStream *this_00;
  int iVar2;
  QTextStream *local_38;
  QArrayData *local_34;
  undefined4 local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  char *local_20;
  int local_1c;
  
  local_1c = __stack_chk_guard;
  QObject::QObject((QObject *)this,param_1);
  *(undefined ***)this = &PTR_metaObject_0004a408;
  local_20 = s_default_0003b624;
  local_30 = 2;
  *(undefined4 **)(this + 8) = &QArrayData::shared_null;
  *(undefined4 **)(this + 0xc) = &QArrayData::shared_null;
  *(undefined4 **)(this + 0x10) = &QArrayData::shared_null;
  *(undefined4 **)(this + 0x14) = &QArrayData::shared_null;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  QMessageLogger::debug();
  this_00 = local_38;
  QString::fromUtf8_helper((char *)&local_34,0x3cbc8);
  QTextStream::operator<<(this_00,(QString *)&local_34);
  if (*(int *)local_34 != 0) {
    if (*(int *)local_34 == -1) goto LAB_00034510;
    do {
      iVar2 = *(int *)local_34;
      bVar1 = (bool)hasExclusiveAccess(local_34);
    } while (!bVar1);
    *(int *)local_34 = iVar2 + -1;
    if (iVar2 + -1 != 0) goto LAB_00034510;
  }
  QArrayData::deallocate(local_34,2,4);
LAB_00034510:
  if (local_38[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_38,' ');
  }
  QDebug::~QDebug((QDebug *)&local_38);
  if (local_1c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== instance @ 000345dc size=116

/* LanguageConstants::instance(QQmlEngine*, QJSEngine*) */

void LanguageConstants::instance(QQmlEngine *param_1,QJSEngine *param_2)

{
  int iVar1;
  LanguageConstants *this;
  
  iVar1 = __stack_chk_guard;
  if (m_instance == (LanguageConstants *)0x0) {
    this = operator_new(0x18);
    LanguageConstants(this,(QObject *)0x0);
    m_instance = this;
  }
  else {
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(m_instance);
  }
  return;
}



//==== instance @ 00034668 size=116

/* LanguageConstants::instance() */

void LanguageConstants::instance(void)

{
  int iVar1;
  LanguageConstants *this;
  
  iVar1 = __stack_chk_guard;
  if (m_instance == (LanguageConstants *)0x0) {
    this = operator_new(0x18);
    LanguageConstants(this,(QObject *)0x0);
    m_instance = this;
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== north @ 000346f4 size=104

/* LanguageConstants::north() const */

void LanguageConstants::north(void)

{
  bool bVar1;
  int iVar2;
  undefined4 *in_r0;
  int in_r1;
  int *piVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  piVar3 = *(int **)(in_r1 + 8);
  iVar4 = *piVar3;
  *in_r0 = piVar3;
  if (1 < iVar4 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(piVar3);
    } while (!bVar1);
    *piVar3 = *piVar3 + 1;
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== south @ 00034764 size=104

/* LanguageConstants::south() const */

void LanguageConstants::south(void)

{
  bool bVar1;
  int iVar2;
  undefined4 *in_r0;
  int in_r1;
  int *piVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  piVar3 = *(int **)(in_r1 + 0xc);
  iVar4 = *piVar3;
  *in_r0 = piVar3;
  if (1 < iVar4 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(piVar3);
    } while (!bVar1);
    *piVar3 = *piVar3 + 1;
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== east @ 000347d4 size=104

/* LanguageConstants::east() const */

void LanguageConstants::east(void)

{
  bool bVar1;
  int iVar2;
  undefined4 *in_r0;
  int in_r1;
  int *piVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  piVar3 = *(int **)(in_r1 + 0x10);
  iVar4 = *piVar3;
  *in_r0 = piVar3;
  if (1 < iVar4 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(piVar3);
    } while (!bVar1);
    *piVar3 = *piVar3 + 1;
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== west @ 00034844 size=104

/* LanguageConstants::west() const */

void LanguageConstants::west(void)

{
  bool bVar1;
  int iVar2;
  undefined4 *in_r0;
  int in_r1;
  int *piVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  piVar3 = *(int **)(in_r1 + 0x14);
  iVar4 = *piVar3;
  *in_r0 = piVar3;
  if (1 < iVar4 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(piVar3);
    } while (!bVar1);
    *piVar3 = *piVar3 + 1;
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== setNSEW @ 000348b4 size=2300

/* LanguageConstants::setNSEW(MyEnum::ELanguage) */

void __thiscall LanguageConstants::setNSEW(LanguageConstants *this,undefined4 param_2)

{
  bool bVar1;
  QArrayData *pQVar2;
  QArrayData *pQVar3;
  int iVar4;
  int *piVar5;
  Data *pDVar6;
  int iVar7;
  QArrayData *local_5c;
  Data *local_58;
  QArrayData *local_54;
  QArrayData *local_50;
  QArrayData *local_4c;
  QArrayData *local_48;
  QArrayData *local_44;
  QArrayData *local_40;
  QArrayData *local_3c;
  QArrayData *local_38;
  QArrayData *local_34;
  QArrayData *local_30;
  QArrayData *local_2c;
  QArrayData *local_28;
  QArrayData *local_24;
  QArrayData *local_20;
  int local_1c;
  
  local_1c = __stack_chk_guard;
  local_5c = (QArrayData *)&QArrayData::shared_null;
  switch(param_2) {
  case 1:
    goto LAB_00034b78;
  case 2:
    break;
  case 3:
    goto LAB_00034b78;
  case 4:
LAB_00034b78:
    QString::fromUtf8_helper((char *)&local_38,0x3cccc);
    pQVar2 = local_38;
    pQVar3 = local_5c;
    iVar7 = *(int *)local_5c;
    local_38 = local_5c;
    local_5c = pQVar2;
    if (iVar7 != 0) {
      if (iVar7 != -1) {
        do {
          iVar7 = *(int *)pQVar3 + -1;
          bVar1 = (bool)hasExclusiveAccess(pQVar3);
        } while (!bVar1);
        *(int *)pQVar3 = iVar7;
        local_38 = pQVar3;
joined_r0x000351a0:
        if (iVar7 == 0) goto LAB_000349a0;
      }
      goto LAB_000349ac;
    }
    goto LAB_000349a0;
  case 5:
    break;
  case 6:
    break;
  case 7:
    break;
  case 8:
    break;
  case 9:
    break;
  case 10:
    break;
  case 0xb:
    break;
  case 0xc:
    break;
  case 0xd:
    break;
  case 0xe:
    break;
  case 0xf:
    break;
  case 0x10:
    break;
  case 0x11:
    QString::fromUtf8_helper((char *)&local_40,0x3ccbc);
    pQVar2 = local_40;
    pQVar3 = local_5c;
    iVar7 = *(int *)local_5c;
    local_40 = local_5c;
    local_5c = pQVar2;
    if (iVar7 != 0) {
      if (iVar7 == -1) goto LAB_000349ac;
      do {
        iVar7 = *(int *)pQVar3 + -1;
        bVar1 = (bool)hasExclusiveAccess(pQVar3);
      } while (!bVar1);
      *(int *)pQVar3 = iVar7;
      local_40 = pQVar3;
      goto joined_r0x000351a0;
    }
    goto LAB_000349a0;
  case 0x12:
    QString::fromUtf8_helper((char *)&local_50,0x3cc78);
    pQVar2 = local_50;
    pQVar3 = local_5c;
    iVar7 = *(int *)local_5c;
    local_50 = local_5c;
    local_5c = pQVar2;
    if (iVar7 == 0) goto LAB_000349a0;
    if (iVar7 != -1) {
      do {
        iVar7 = *(int *)pQVar3 + -1;
        bVar1 = (bool)hasExclusiveAccess(pQVar3);
      } while (!bVar1);
      *(int *)pQVar3 = iVar7;
      local_50 = pQVar3;
      goto joined_r0x000351a0;
    }
    goto LAB_000349ac;
  case 0x13:
    QString::fromUtf8_helper((char *)&local_24,0x3cd14);
    pQVar2 = local_24;
    pQVar3 = local_5c;
    iVar7 = *(int *)local_5c;
    local_24 = local_5c;
    local_5c = pQVar2;
    if (iVar7 == 0) goto LAB_000349a0;
    if (iVar7 != -1) {
      do {
        iVar7 = *(int *)pQVar3 + -1;
        bVar1 = (bool)hasExclusiveAccess(pQVar3);
      } while (!bVar1);
      *(int *)pQVar3 = iVar7;
      local_24 = pQVar3;
      goto joined_r0x000351a0;
    }
    goto LAB_000349ac;
  case 0x14:
    QString::fromUtf8_helper((char *)&local_48,0x3cc8c);
    pQVar2 = local_48;
    pQVar3 = local_5c;
    iVar7 = *(int *)local_5c;
    local_48 = local_5c;
    local_5c = pQVar2;
    if (iVar7 == 0) goto LAB_000349a0;
    if (iVar7 != -1) {
      do {
        iVar7 = *(int *)pQVar3 + -1;
        bVar1 = (bool)hasExclusiveAccess(pQVar3);
      } while (!bVar1);
      *(int *)pQVar3 = iVar7;
      local_48 = pQVar3;
      goto joined_r0x000351a0;
    }
    goto LAB_000349ac;
  case 0x15:
    QString::fromUtf8_helper((char *)&local_44,0x3ccb0);
    pQVar2 = local_44;
    pQVar3 = local_5c;
    iVar7 = *(int *)local_5c;
    local_44 = local_5c;
    local_5c = pQVar2;
    if (iVar7 == 0) goto LAB_000349a0;
    if (iVar7 != -1) {
      do {
        iVar7 = *(int *)pQVar3 + -1;
        bVar1 = (bool)hasExclusiveAccess(pQVar3);
      } while (!bVar1);
      *(int *)pQVar3 = iVar7;
      local_44 = pQVar3;
      goto joined_r0x000351a0;
    }
    goto LAB_000349ac;
  case 0x16:
    QString::fromUtf8_helper((char *)&local_54,0x3cc54);
    pQVar2 = local_54;
    pQVar3 = local_5c;
    iVar7 = *(int *)local_5c;
    local_54 = local_5c;
    local_5c = pQVar2;
    if (iVar7 == 0) goto LAB_000349a0;
    if (iVar7 != -1) {
      do {
        iVar7 = *(int *)pQVar3 + -1;
        bVar1 = (bool)hasExclusiveAccess(pQVar3);
      } while (!bVar1);
      *(int *)pQVar3 = iVar7;
      local_54 = pQVar3;
      goto joined_r0x000351a0;
    }
    goto LAB_000349ac;
  case 0x17:
    goto LAB_00034dfc;
  case 0x18:
    QString::fromUtf8_helper((char *)&local_30,0x3ccf4);
    pQVar2 = local_30;
    pQVar3 = local_5c;
    iVar7 = *(int *)local_5c;
    local_30 = local_5c;
    local_5c = pQVar2;
    if (iVar7 == 0) goto LAB_000349a0;
    if (iVar7 != -1) {
      do {
        iVar7 = *(int *)pQVar3 + -1;
        bVar1 = (bool)hasExclusiveAccess(pQVar3);
      } while (!bVar1);
      *(int *)pQVar3 = iVar7;
      local_30 = pQVar3;
      goto joined_r0x000351a0;
    }
    goto LAB_000349ac;
  case 0x19:
    QString::fromUtf8_helper((char *)&local_34,0x3ccd4);
    pQVar2 = local_34;
    pQVar3 = local_5c;
    iVar7 = *(int *)local_5c;
    local_34 = local_5c;
    local_5c = pQVar2;
    if (iVar7 == 0) goto LAB_000349a0;
    if (iVar7 != -1) {
      do {
        iVar7 = *(int *)pQVar3 + -1;
        bVar1 = (bool)hasExclusiveAccess(pQVar3);
      } while (!bVar1);
      *(int *)pQVar3 = iVar7;
      local_34 = pQVar3;
      goto joined_r0x000351a0;
    }
    goto LAB_000349ac;
  case 0x1a:
    QString::fromUtf8_helper((char *)&local_2c,0x3cd00);
    pQVar2 = local_2c;
    pQVar3 = local_5c;
    iVar7 = *(int *)local_5c;
    local_2c = local_5c;
    local_5c = pQVar2;
    if (iVar7 == 0) goto LAB_000349a0;
    if (iVar7 != -1) {
      do {
        iVar7 = *(int *)pQVar3 + -1;
        bVar1 = (bool)hasExclusiveAccess(pQVar3);
      } while (!bVar1);
      *(int *)pQVar3 = iVar7;
      local_2c = pQVar3;
      goto joined_r0x000351a0;
    }
    goto LAB_000349ac;
  case 0x1b:
    break;
  case 0x1c:
LAB_00034dfc:
    QString::fromUtf8_helper((char *)&local_28,0x3cd08);
    pQVar2 = local_28;
    pQVar3 = local_5c;
    iVar7 = *(int *)local_5c;
    local_28 = local_5c;
    local_5c = pQVar2;
    if (iVar7 != 0) {
      if (iVar7 == -1) goto LAB_000349ac;
      do {
        iVar7 = *(int *)pQVar3 + -1;
        bVar1 = (bool)hasExclusiveAccess(pQVar3);
      } while (!bVar1);
      *(int *)pQVar3 = iVar7;
      local_28 = pQVar3;
      goto joined_r0x000351a0;
    }
    goto LAB_000349a0;
  case 0x1d:
    QString::fromUtf8_helper((char *)&local_3c,0x3ccc4);
    pQVar2 = local_3c;
    pQVar3 = local_5c;
    iVar7 = *(int *)local_5c;
    local_3c = local_5c;
    local_5c = pQVar2;
    if (iVar7 == 0) goto LAB_000349a0;
    if (iVar7 != -1) {
      do {
        iVar7 = *(int *)pQVar3 + -1;
        bVar1 = (bool)hasExclusiveAccess(pQVar3);
      } while (!bVar1);
      *(int *)pQVar3 = iVar7;
      local_3c = pQVar3;
      goto joined_r0x000351a0;
    }
    goto LAB_000349ac;
  case 0x1e:
    break;
  case 0x1f:
    QString::fromUtf8_helper((char *)&local_4c,0x3cc80);
    pQVar2 = local_4c;
    pQVar3 = local_5c;
    iVar7 = *(int *)local_5c;
    local_4c = local_5c;
    local_5c = pQVar2;
    if (iVar7 == 0) goto LAB_000349a0;
    if (iVar7 != -1) {
      do {
        iVar7 = *(int *)pQVar3 + -1;
        bVar1 = (bool)hasExclusiveAccess(pQVar3);
      } while (!bVar1);
      *(int *)pQVar3 = iVar7;
      local_4c = pQVar3;
      goto joined_r0x000351a0;
    }
    goto LAB_000349ac;
  }
  QString::fromUtf8_helper((char *)&local_20,0x3cd1c);
  pQVar2 = local_20;
  pQVar3 = local_5c;
  iVar7 = *(int *)local_5c;
  local_20 = local_5c;
  local_5c = pQVar2;
  if (iVar7 == 0) {
LAB_000349a0:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (iVar7 != -1) {
    do {
      iVar7 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar7 + -1;
    if (iVar7 + -1 == 0) goto LAB_000349a0;
  }
LAB_000349ac:
  local_20 = (QArrayData *)QString::fromAscii_helper("\x1e",1);
  QString::split(&local_58,&local_5c,&local_20,0,1);
  if (*(int *)local_20 == 0) {
LAB_000349f8:
    QArrayData::deallocate(local_20,2,4);
  }
  else if (*(int *)local_20 != -1) {
    do {
      iVar7 = *(int *)local_20;
      bVar1 = (bool)hasExclusiveAccess(local_20);
    } while (!bVar1);
    *(int *)local_20 = iVar7 + -1;
    if (iVar7 + -1 == 0) goto LAB_000349f8;
  }
  QList<QString>::value((int)&local_20);
  pQVar3 = *(QArrayData **)(this + 8);
  iVar7 = *(int *)pQVar3;
  *(QArrayData **)(this + 8) = local_20;
  local_20 = pQVar3;
  if (iVar7 == 0) {
LAB_00034a30:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (iVar7 != -1) {
    do {
      iVar7 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar7 + -1;
    if (iVar7 + -1 == 0) goto LAB_00034a30;
  }
  QList<QString>::value((int)&local_20);
  pQVar3 = *(QArrayData **)(this + 0xc);
  iVar7 = *(int *)pQVar3;
  *(QArrayData **)(this + 0xc) = local_20;
  local_20 = pQVar3;
  if (iVar7 == 0) {
LAB_00034a68:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (iVar7 != -1) {
    do {
      iVar7 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar7 + -1;
    if (iVar7 + -1 == 0) goto LAB_00034a68;
  }
  QList<QString>::value((int)&local_20);
  pQVar3 = *(QArrayData **)(this + 0x10);
  iVar7 = *(int *)pQVar3;
  *(QArrayData **)(this + 0x10) = local_20;
  local_20 = pQVar3;
  if (iVar7 == 0) {
LAB_00034aa0:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (iVar7 != -1) {
    do {
      iVar7 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar7 + -1;
    if (iVar7 + -1 == 0) goto LAB_00034aa0;
  }
  QList<QString>::value((int)&local_20);
  pQVar3 = *(QArrayData **)(this + 0x14);
  iVar7 = *(int *)pQVar3;
  *(QArrayData **)(this + 0x14) = local_20;
  local_20 = pQVar3;
  if (iVar7 == 0) {
LAB_00034ad8:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (iVar7 != -1) {
    do {
      iVar7 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar7 + -1;
    if (iVar7 + -1 == 0) goto LAB_00034ad8;
  }
  if (*(int *)local_58 == 0) {
LAB_00034af4:
    iVar7 = *(int *)(local_58 + 8);
    pDVar6 = local_58 + (*(int *)(local_58 + 0xc) + 4) * 4;
LAB_00034b0c:
    if (local_58 + (iVar7 + 4) * 4 != pDVar6) {
      do {
        pDVar6 = pDVar6 + -4;
        piVar5 = *(int **)pDVar6;
        if (*piVar5 != 0) {
          if (*piVar5 == -1) goto LAB_00034b0c;
          do {
            iVar4 = *piVar5;
            bVar1 = (bool)hasExclusiveAccess(piVar5);
          } while (!bVar1);
          *piVar5 = iVar4 + -1;
          if (iVar4 + -1 != 0) goto LAB_00034b0c;
        }
        QArrayData::deallocate(*(QArrayData **)pDVar6,2,4);
        if (local_58 + (iVar7 + 4) * 4 == pDVar6) break;
      } while( true );
    }
    QListData::dispose(local_58);
  }
  else if (*(int *)local_58 != -1) {
    do {
      iVar7 = *(int *)local_58;
      bVar1 = (bool)hasExclusiveAccess(local_58);
    } while (!bVar1);
    *(int *)local_58 = iVar7 + -1;
    if (iVar7 + -1 == 0) goto LAB_00034af4;
  }
  if (*(int *)local_5c != 0) {
    if (*(int *)local_5c == -1) goto LAB_00034b60;
    do {
      iVar7 = *(int *)local_5c;
      bVar1 = (bool)hasExclusiveAccess(local_5c);
    } while (!bVar1);
    *(int *)local_5c = iVar7 + -1;
    if (iVar7 + -1 != 0) goto LAB_00034b60;
  }
  QArrayData::deallocate(local_5c,2,4);
LAB_00034b60:
  if (local_1c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== languageChanged @ 00035214 size=412

/* LanguageConstants::languageChanged(Internationalization::LanguageDescriptor const&) */

void __thiscall
LanguageConstants::languageChanged(LanguageConstants *this,LanguageDescriptor *param_1)

{
  bool bVar1;
  QTextStream *this_00;
  undefined4 uVar2;
  int iVar3;
  QTextStream *local_40;
  QArrayData *local_3c;
  QArrayData *local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  char *local_28;
  int local_24;
  
  local_24 = __stack_chk_guard;
  local_28 = s_default_0003b624;
  local_34 = 0;
  local_38 = (QArrayData *)0x2;
  local_30 = 0;
  local_2c = 0;
  QMessageLogger::debug();
  this_00 = local_40;
  QString::fromUtf8_helper((char *)&local_3c,0x3cbf8);
  QTextStream::operator<<(this_00,(QString *)&local_3c);
  if (*(int *)local_3c == 0) {
LAB_000352ac:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar3 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_000352ac;
  }
  if (local_40[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_40,' ');
  }
  QDebug::~QDebug((QDebug *)&local_40);
  local_38 = *(QArrayData **)param_1;
  if (1 < *(int *)local_38 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = *(int *)local_38 + 1;
  }
  uVar2 = Internationalization::LanguageDescriptor::fromLangCodeToELang(&local_38);
  if (*(int *)local_38 != 0) {
    if (*(int *)local_38 == -1) goto LAB_00035324;
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_00035324;
  }
  QArrayData::deallocate(local_38,2,4);
LAB_00035324:
  setNSEW(this,uVar2);
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== value @ 000353e4 size=160

/* QList<QString>::value(int) const */

void QList<QString>::value(int param_1)

{
  bool bVar1;
  int iVar2;
  int *in_r1;
  int iVar3;
  int in_r2;
  int *piVar4;
  
  iVar2 = __stack_chk_guard;
  if (-1 < in_r2) {
    iVar3 = *in_r1;
    if (in_r2 < *(int *)(iVar3 + 0xc) - *(int *)(iVar3 + 8)) {
      piVar4 = *(int **)(iVar3 + (in_r2 + *(int *)(iVar3 + 8) + 4) * 4);
      iVar3 = *piVar4;
      *(int **)param_1 = piVar4;
      if (1 < iVar3 + 1U) {
        do {
          bVar1 = (bool)hasExclusiveAccess(piVar4);
        } while (!bVar1);
        *piVar4 = *piVar4 + 1;
      }
      goto LAB_00035430;
    }
  }
  *(undefined4 **)param_1 = &QArrayData::shared_null;
LAB_00035430:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qInitResources_psaplugin @ 00035490 size=88

/* WARNING: Unknown calling convention -- yet parameter storage is locked */
/* qInitResources_psaplugin() */

void qInitResources_psaplugin(void)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  qRegisterResourceData(1,"","","");
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(1);
  }
  return;
}



//==== qCleanupResources_psaplugin @ 000354f4 size=88

/* WARNING: Unknown calling convention -- yet parameter storage is locked */
/* qCleanupResources_psaplugin() */

void qCleanupResources_psaplugin(void)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  qUnregisterResourceData(1,"","","");
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(1);
  }
  return;
}



//==== metaObject @ 000355a8 size=112

/* WARNING: Removing unreachable block (ram,0x00035614) */
/* PsaProjectConfiguration::metaObject() const */

void __thiscall PsaProjectConfiguration::metaObject(PsaProjectConfiguration *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 00035624 size=268

/* WARNING: Removing unreachable block (ram,0x000356fc) */
/* WARNING: Removing unreachable block (ram,0x00020bc0) */
/* PsaProjectConfiguration::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void PsaProjectConfiguration::qt_static_metacall
               (PsaProjectConfiguration *param_1,int param_2,undefined4 param_3)

{
  bool bVar1;
  QArrayData *pQVar2;
  QObject *pQVar3;
  int *piVar4;
  int iVar5;
  uint uVar6;
  QArrayData *pQVar7;
  DynamicImageSwitcher *pDVar8;
  int *piVar9;
  int iVar10;
  QArrayData *pQStack_68;
  QArrayData *pQStack_64;
  QString aQStack_58 [16];
  QVariant aQStack_48 [8];
  QArrayData *pQStack_40;
  QArrayData *pQStack_3c;
  QArrayData *pQStack_38;
  undefined4 uStack_34;
  undefined4 uStack_30;
  undefined4 uStack_2c;
  char *pcStack_28;
  int iStack_24;
  
  iVar5 = __stack_chk_guard;
  if (param_2 != 0) {
code_r0x0003567c:
    return;
  }
  switch(param_3) {
  case 0:
    iStack_24 = __stack_chk_guard;
    if (((*(int *)(param_1 + 0x10) == 0) || (*(int *)(*(int *)(param_1 + 0x10) + 4) == 0)) ||
       (*(int *)(param_1 + 0x14) == 0)) goto LAB_0002114c;
    pQStack_68 = (QArrayData *)&DAT_0003a2b4;
    QQmlEngine::rootContext();
    pQStack_38 = (QArrayData *)&DAT_0003a2dc;
    QQmlContext::contextProperty(aQStack_58);
    iVar5 = QVariant::userType();
    uVar6 = QMetaType::typeFlags(iVar5);
    if ((uVar6 & 8) == 0) {
      iVar5 = QVariant::userType();
      if (iVar5 == 0x27) {
        QVariant::constData();
      }
      else {
        QVariant::convert((int)aQStack_58,(void *)0x27);
      }
    }
    iVar5 = QMetaObject::cast((QObject *)&QObject::staticMetaObject);
    QVariant::~QVariant((QVariant *)aQStack_58);
    if (*(int *)pQStack_38 == 0) {
LAB_0002105c:
      QArrayData::deallocate(pQStack_38,2,4);
    }
    else if (*(int *)pQStack_38 != -1) {
      do {
        iVar10 = *(int *)pQStack_38;
        bVar1 = (bool)hasExclusiveAccess(pQStack_38);
      } while (!bVar1);
      *(int *)pQStack_38 = iVar10 + -1;
      if (iVar10 + -1 == 0) goto LAB_0002105c;
    }
    if (iVar5 != 0) {
      QObject::property((char *)aQStack_48);
      iVar5 = QVariant::userType();
      uVar6 = QMetaType::typeFlags(iVar5);
      if ((uVar6 & 8) == 0) {
        iVar5 = QVariant::userType();
        if (iVar5 == 0x27) {
          QVariant::constData();
        }
        else {
          QVariant::convert((int)aQStack_48,(void *)0x27);
        }
      }
      iVar5 = QMetaObject::cast((QObject *)&QObject::staticMetaObject);
      QVariant::~QVariant(aQStack_48);
      if (iVar5 != 0) {
        QObject::property((char *)&pQStack_38);
        QVariant::toString();
        pQVar2 = pQStack_64;
        pQVar7 = pQStack_68;
        iVar5 = *(int *)pQStack_68;
        pQStack_64 = pQStack_68;
        pQStack_68 = pQVar2;
        if (iVar5 == 0) {
LAB_000210f4:
          QArrayData::deallocate(pQVar7,2,4);
        }
        else if (iVar5 != -1) {
          do {
            iVar5 = *(int *)pQVar7;
            bVar1 = (bool)hasExclusiveAccess(pQVar7);
          } while (!bVar1);
          *(int *)pQVar7 = iVar5 + -1;
          if (iVar5 + -1 == 0) goto LAB_000210f4;
        }
        QVariant::~QVariant((QVariant *)&pQStack_38);
      }
    }
    QString::operator=((QString *)(param_1 + 0x30),(QString *)&pQStack_68);
    pDVar8 = (DynamicImageSwitcher *)DynamicImageSwitcher::instance();
    if (pDVar8 != (DynamicImageSwitcher *)0x0) {
      DynamicImageSwitcher::setAmbiance(pDVar8,(QString *)&pQStack_68);
    }
    updateImageProviders(param_1);
    if (*(int *)pQStack_68 != 0) {
      if (*(int *)pQStack_68 == -1) goto LAB_0002114c;
      do {
        iVar5 = *(int *)pQStack_68;
        bVar1 = (bool)hasExclusiveAccess(pQStack_68);
      } while (!bVar1);
      *(int *)pQStack_68 = iVar5 + -1;
      if (iVar5 + -1 != 0) goto LAB_0002114c;
    }
    QArrayData::deallocate(pQStack_68,2,4);
LAB_0002114c:
    if (iStack_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
      __stack_chk_fail();
    }
    return;
  case 1:
    iStack_24 = __stack_chk_guard;
    if (((*(int *)(param_1 + 0x10) == 0) || (*(int *)(*(int *)(param_1 + 0x10) + 4) == 0)) ||
       (*(int *)(param_1 + 0x14) == 0)) goto LAB_00020e00;
    QQmlEngine::rootContext();
    pQStack_40 = (QArrayData *)&DAT_0003a288;
    QQmlContext::contextProperty((QString *)&pQStack_38);
    iVar5 = QVariant::userType();
    uVar6 = QMetaType::typeFlags(iVar5);
    if ((uVar6 & 8) == 0) {
      iVar5 = QVariant::userType();
      if (iVar5 == 0x27) {
        QVariant::constData();
      }
      else {
        QVariant::convert((int)&pQStack_38,(void *)0x27);
      }
    }
    iVar5 = QMetaObject::cast((QObject *)&QObject::staticMetaObject);
    QVariant::~QVariant((QVariant *)&pQStack_38);
    if (*(int *)pQStack_40 == 0) {
LAB_00020c80:
      QArrayData::deallocate(pQStack_40,2,4);
    }
    else if (*(int *)pQStack_40 != -1) {
      do {
        iVar10 = *(int *)pQStack_40;
        bVar1 = (bool)hasExclusiveAccess(pQStack_40);
      } while (!bVar1);
      *(int *)pQStack_40 = iVar10 + -1;
      if (iVar10 + -1 == 0) goto LAB_00020c80;
    }
    if (iVar5 != 0) {
      QObject::property((char *)&pQStack_38);
      iVar5 = QVariant::userType();
      uVar6 = QMetaType::typeFlags(iVar5);
      if ((uVar6 & 8) == 0) {
        iVar5 = QVariant::userType();
        if (iVar5 == 0x27) {
          QVariant::constData();
        }
        else {
          QVariant::convert((int)&pQStack_38,(void *)0x27);
        }
      }
      iVar5 = QMetaObject::cast((QObject *)&QObject::staticMetaObject);
      QVariant::~QVariant((QVariant *)&pQStack_38);
      if (iVar5 != 0) {
        QObject::property((char *)&pQStack_38);
        QVariant::toString();
        pQVar7 = *(QArrayData **)(param_1 + 0x28);
        iVar5 = *(int *)pQVar7;
        *(QArrayData **)(param_1 + 0x28) = pQStack_3c;
        pQStack_3c = pQVar7;
        if (iVar5 == 0) {
LAB_00020d20:
          QArrayData::deallocate(pQVar7,2,4);
        }
        else if (iVar5 != -1) {
          do {
            iVar5 = *(int *)pQVar7;
            bVar1 = (bool)hasExclusiveAccess(pQVar7);
          } while (!bVar1);
          *(int *)pQVar7 = iVar5 + -1;
          if (iVar5 + -1 == 0) goto LAB_00020d20;
        }
        QVariant::~QVariant((QVariant *)&pQStack_38);
      }
    }
    pDVar8 = (DynamicImageSwitcher *)DynamicImageSwitcher::instance();
    if (pDVar8 != (DynamicImageSwitcher *)0x0) {
      DynamicImageSwitcher::setCarline(pDVar8,(QString *)(param_1 + 0x28));
    }
    updateImageProviders(param_1);
    pcStack_28 = s_default_0003b624;
    uStack_34 = 0;
    uStack_30 = 0;
    uStack_2c = 0;
    pQStack_38 = (QArrayData *)&DAT_00000002;
    QMessageLogger::debug();
    pQVar7 = pQStack_40;
    QString::fromUtf8_helper((char *)&pQStack_3c,0x3b740);
    QTextStream::operator<<((QTextStream *)pQVar7,(QString *)&pQStack_3c);
    if (*(int *)pQStack_3c == 0) {
LAB_00020db4:
      QArrayData::deallocate(pQStack_3c,2,4);
    }
    else if (*(int *)pQStack_3c != -1) {
      do {
        iVar5 = *(int *)pQStack_3c;
        bVar1 = (bool)hasExclusiveAccess(pQStack_3c);
      } while (!bVar1);
      *(int *)pQStack_3c = iVar5 + -1;
      if (iVar5 + -1 == 0) goto LAB_00020db4;
    }
    if (*(QTextStream *)(pQStack_40 + 0x14) != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)pQStack_40,' ');
    }
    QDebug::putString((QChar *)&pQStack_40,
                      *(int *)(param_1 + 0x28) + *(int *)(*(int *)(param_1 + 0x28) + 0xc));
    if (*(QTextStream *)(pQStack_40 + 0x14) != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)pQStack_40,' ');
    }
    QDebug::~QDebug((QDebug *)&pQStack_40);
LAB_00020e00:
    if (iStack_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
      __stack_chk_fail();
    }
    return;
  case 2:
    updateImageProviders(param_1);
    return;
  case 3:
    break;
  default:
    goto code_r0x0003567c;
  }
  GenericServiceClient::getInterface();
  pQVar3 = (QObject *)
           QMetaObject::cast((QObject *)&audio::service::ISoundGenerator::staticMetaObject);
  if (pQVar3 == (QObject *)0x0) {
    piVar9 = *(int **)(param_1 + 8);
    if (piVar9 != (int *)0x0) {
      piVar4 = (int *)0x0;
LAB_0001f4f8:
      do {
        iVar10 = *piVar9;
        bVar1 = (bool)hasExclusiveAccess(piVar9);
      } while (!bVar1);
      *piVar9 = iVar10 + -1;
      if ((iVar10 + -1 == 0) && (*(void **)(param_1 + 8) != (void *)0x0)) {
        operator_delete(*(void **)(param_1 + 8));
      }
      goto LAB_0001f514;
    }
  }
  else {
    piVar4 = (int *)QtSharedPointer::ExternalRefCountData::getAndRef(pQVar3);
    piVar9 = *(int **)(param_1 + 8);
    if (piVar4 != piVar9) {
      if (piVar4 != (int *)0x0) {
        do {
          bVar1 = (bool)hasExclusiveAccess(piVar4);
        } while (!bVar1);
        *piVar4 = *piVar4 + 1;
        piVar9 = *(int **)(param_1 + 8);
      }
      if (piVar9 != (int *)0x0) goto LAB_0001f4f8;
LAB_0001f514:
      *(int **)(param_1 + 8) = piVar4;
      *(QObject **)(param_1 + 0xc) = pQVar3;
    }
    if (piVar4 != (int *)0x0) {
      do {
        iVar10 = *piVar4;
        bVar1 = (bool)hasExclusiveAccess(piVar4);
      } while (!bVar1);
      *piVar4 = iVar10 + -1;
      if (iVar10 + -1 == 0) {
        if (iVar5 == __stack_chk_guard) {
          operator_delete(piVar4);
          return;
        }
        goto LAB_0001f594;
      }
    }
  }
  if (iVar5 == __stack_chk_guard) {
    return;
  }
LAB_0001f594:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail();
}



//==== qt_plugin_query_metadata @ 00035708 size=68

/* WARNING: Removing unreachable block (ram,0x00035748) */

void qt_plugin_query_metadata(void)

{
  return;
}



//==== qt_plugin_instance @ 00035758 size=492

void qt_plugin_instance(void)

{
  bool bVar1;
  int iVar2;
  PsaProjectConfiguration *pPVar3;
  int *piVar4;
  int iVar5;
  int *piVar6;
  
  iVar2 = __stack_chk_guard;
  if (((DAT_0004af4c & 1) == 0) && (iVar5 = __cxa_guard_acquire(&DAT_0004af4c), iVar5 != 0)) {
    DAT_0004af50 = (int *)0x0;
    DAT_0004af54 = (PsaProjectConfiguration *)0x0;
    __cxa_guard_release(&DAT_0004af4c);
    __aeabi_atexit(&DAT_0004af50,QPointer<QObject>::~QPointer,&DAT_0004ae84);
  }
  if (((DAT_0004af50 == (int *)0x0) || (DAT_0004af50[1] == 0)) ||
     (DAT_0004af54 == (PsaProjectConfiguration *)0x0)) {
    pPVar3 = operator_new(0x3c);
    PsaProjectConfiguration::PsaProjectConfiguration(pPVar3);
    if (pPVar3 == (PsaProjectConfiguration *)0x0) {
      if (DAT_0004af50 != (int *)0x0) {
        piVar4 = (int *)0x0;
        piVar6 = DAT_0004af50;
LAB_00035884:
        do {
          iVar5 = *piVar6;
          bVar1 = (bool)hasExclusiveAccess(piVar6);
        } while (!bVar1);
        *piVar6 = iVar5 + -1;
        if ((iVar5 + -1 == 0) && (DAT_0004af50 != (int *)0x0)) {
          operator_delete(DAT_0004af50);
        }
        goto LAB_000358a0;
      }
    }
    else {
      piVar4 = (int *)QtSharedPointer::ExternalRefCountData::getAndRef((QObject *)pPVar3);
      if (piVar4 != DAT_0004af50) {
        if (piVar4 != (int *)0x0) {
          do {
            bVar1 = (bool)hasExclusiveAccess(piVar4);
          } while (!bVar1);
          *piVar4 = *piVar4 + 1;
        }
        piVar6 = DAT_0004af50;
        if (DAT_0004af50 != (int *)0x0) goto LAB_00035884;
LAB_000358a0:
        DAT_0004af50 = piVar4;
        DAT_0004af54 = pPVar3;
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
    pPVar3 = (PsaProjectConfiguration *)0x0;
    if (DAT_0004af50 == (int *)0x0) goto LAB_000357c4;
    if (DAT_0004af50[1] == 0) {
      pPVar3 = (PsaProjectConfiguration *)0x0;
      goto LAB_000357c4;
    }
  }
  pPVar3 = DAT_0004af54;
LAB_000357c4:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(pPVar3);
  }
  return;
}



//==== qt_metacast @ 00035984 size=184

/* PsaProjectConfiguration::qt_metacast(char const*) */

void __thiscall PsaProjectConfiguration::qt_metacast(PsaProjectConfiguration *this,char *param_1)

{
  int iVar1;
  int iVar2;
  PsaProjectConfiguration *pPVar3;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (PsaProjectConfiguration *)0x0;
  }
  else {
    iVar2 = strcmp(param_1,"PsaProjectConfiguration");
    if ((iVar2 != 0) &&
       (pPVar3 = (PsaProjectConfiguration *)
                 strcmp(param_1,"com.basyskom.ProjectConfigurationInterface"),
       pPVar3 != (PsaProjectConfiguration *)0x0)) {
      if (iVar1 == __stack_chk_guard) {
        ProjectConfigurationInterface::qt_metacast((char *)this);
        return;
      }
      goto LAB_00035a2c;
    }
  }
  pPVar3 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00035a2c:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pPVar3);
}



//==== qt_metacall @ 00035a40 size=160

/* PsaProjectConfiguration::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
PsaProjectConfiguration::qt_metacall
          (PsaProjectConfiguration *this,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  int iVar2;
  
  iVar1 = __stack_chk_guard;
  iVar2 = ProjectConfigurationInterface::qt_metacall();
  if (-1 < iVar2) {
    if (param_2 == 0) {
      if (iVar2 < 4) {
        qt_static_metacall(this,0,iVar2,param_4);
      }
    }
    else {
      if (param_2 != 0xc) goto LAB_00035a8c;
      if (iVar2 < 4) {
        *(undefined4 *)*param_4 = 0xffffffff;
      }
    }
    iVar2 = iVar2 + -4;
  }
LAB_00035a8c:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~QPointer @ 00035ae8 size=124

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



//==== qt_static_metacall @ 00035b6c size=60

/* WARNING: Removing unreachable block (ram,0x00035ba4) */
/* UiKitSpeechTypes::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void UiKitSpeechTypes::qt_static_metacall(void)

{
  return;
}



//==== metaObject @ 00035bb0 size=112

/* WARNING: Removing unreachable block (ram,0x00035c1c) */
/* UiKitSpeechTypes::metaObject() const */

void __thiscall UiKitSpeechTypes::metaObject(UiKitSpeechTypes *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_metacast @ 00035c2c size=148

/* UiKitSpeechTypes::qt_metacast(char const*) */

void __thiscall UiKitSpeechTypes::qt_metacast(UiKitSpeechTypes *this,char *param_1)

{
  int iVar1;
  UiKitSpeechTypes *pUVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (UiKitSpeechTypes *)0x0;
  }
  else {
    pUVar2 = (UiKitSpeechTypes *)strcmp(param_1,"UiKitSpeechTypes");
    if (pUVar2 != (UiKitSpeechTypes *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00035cbc;
    }
  }
  pUVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00035cbc:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pUVar2);
}



//==== qt_metacall @ 00035ccc size=64

/* WARNING: Removing unreachable block (ram,0x00035d08) */
/* UiKitSpeechTypes::qt_metacall(QMetaObject::Call, int, void**) */

void UiKitSpeechTypes::qt_metacall(void)

{
  QObject::qt_metacall();
  return;
}



//==== ~UiKitSpeechTypes @ 00035d14 size=88

/* UiKitSpeechTypes::~UiKitSpeechTypes() */

void __thiscall UiKitSpeechTypes::~UiKitSpeechTypes(UiKitSpeechTypes *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_0004a168;
  QObject::~QObject((QObject *)this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~UiKitSpeechTypes @ 00035d78 size=96

/* UiKitSpeechTypes::~UiKitSpeechTypes() */

void __thiscall UiKitSpeechTypes::~UiKitSpeechTypes(UiKitSpeechTypes *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_0004a168;
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 00035de4 size=112

/* WARNING: Removing unreachable block (ram,0x00035e50) */
/* SpeechHapticInteraction::metaObject() const */

void __thiscall SpeechHapticInteraction::metaObject(SpeechHapticInteraction *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== sgnCloseScreen @ 00035e60 size=112

/* SpeechHapticInteraction::sgnCloseScreen(UiKitSpeechTypes::HMIDomain,
   UiKitSpeechTypes::ScreenTypes) */

void __thiscall
SpeechHapticInteraction::sgnCloseScreen
          (SpeechHapticInteraction *this,undefined4 param_2,undefined4 param_3)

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
  local_14 = __stack_chk_guard;
  local_28 = param_3;
  local_24 = param_2;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,&local_20);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_static_metacall @ 00035edc size=348

/* WARNING: Removing unreachable block (ram,0x0002b080) */
/* WARNING: Removing unreachable block (ram,0x0002afb0) */
/* WARNING: Removing unreachable block (ram,0x0002b01c) */
/* SpeechHapticInteraction::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void SpeechHapticInteraction::qt_static_metacall
               (QObject *param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  QTextStream QVar1;
  bool bVar2;
  int iVar3;
  QArrayData *pQVar4;
  undefined4 *puVar5;
  int iVar6;
  code *pcVar7;
  int iVar8;
  QTextStream *pQVar9;
  QArrayData *pQStack_54;
  Connection aCStack_50 [4];
  QTextStream *pQStack_4c;
  QArrayData *pQStack_48;
  QArrayData *pQStack_44;
  code *pcStack_40;
  undefined4 uStack_3c;
  undefined4 uStack_38;
  undefined4 uStack_34;
  char *pcStack_30;
  int iStack_2c;
  undefined4 uStack_28;
  undefined4 uStack_24;
  void *pvStack_20;
  
  iVar3 = __stack_chk_guard;
  if (param_2 != 0) {
    if (param_2 == 10) {
      if ((*(code **)param_4[1] == sgnCloseScreen) && (((undefined4 *)param_4[1])[1] == 0)) {
        *(undefined4 *)*param_4 = 0;
      }
    }
switchD_00035f08_default:
    if (iVar3 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
      __stack_chk_fail();
    }
    return;
  }
  switch(param_3) {
  case 0:
    uStack_24 = *(undefined4 *)param_4[1];
    uStack_28 = *(undefined4 *)param_4[2];
    pvStack_20 = (void *)0x0;
    QMetaObject::activate(param_1,(QMetaObject *)&staticMetaObject,0,&pvStack_20);
    if (iVar3 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
      __stack_chk_fail();
    }
    return;
  case 1:
    break;
  case 2:
    pcVar7 = *(code **)param_4[1];
    iVar8 = *(int *)param_4[2];
    iVar3 = *(int *)(param_1 + 8);
    if (iVar3 == 0) {
      return;
    }
    iStack_2c = __stack_chk_guard;
    if (*(int *)(iVar3 + 0x14) == 0) goto LAB_00033e84;
    pcStack_30 = s_default_0003b624;
    pcStack_40 = (code *)0x2;
    uStack_3c = 0;
    uStack_38 = 0;
    uStack_34 = 0;
    QMessageLogger::debug();
    pQVar4 = pQStack_48;
    QString::fromUtf8_helper((char *)&pQStack_44,0x3cb14);
    QTextStream::operator<<((QTextStream *)pQVar4,(QString *)&pQStack_44);
    if (*(int *)pQStack_44 == 0) {
LAB_00033ea0:
      QArrayData::deallocate(pQStack_44,2,4);
      QVar1 = *(QTextStream *)(pQStack_48 + 0x14);
    }
    else {
      if (*(int *)pQStack_44 != -1) {
        do {
          iVar6 = *(int *)pQStack_44;
          bVar2 = (bool)hasExclusiveAccess(pQStack_44);
        } while (!bVar2);
        *(int *)pQStack_44 = iVar6 + -1;
        if (iVar6 + -1 == 0) goto LAB_00033ea0;
      }
      QVar1 = *(QTextStream *)(pQStack_48 + 0x14);
    }
    if (QVar1 != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)pQStack_48,' ');
    }
    QTextStream::operator<<((QTextStream *)pQStack_48,iVar8);
    if (*(QTextStream *)(pQStack_48 + 0x14) != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)pQStack_48,' ');
    }
    QDebug::~QDebug((QDebug *)&pQStack_48);
    pcStack_40 = pcVar7;
    (**(code **)(**(int **)(iVar3 + 0x14) + 0x30))
              (*(int **)(iVar3 + 0x14),iVar3 + 0x18,&pcStack_40,iVar8);
LAB_00033e84:
    if (iStack_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
      __stack_chk_fail();
    }
    return;
  case 3:
    pcVar7 = *(code **)param_4[1];
    iVar8 = *(int *)param_4[2];
    iVar3 = *(int *)(param_1 + 8);
    if (iVar3 == 0) {
      return;
    }
    iStack_2c = __stack_chk_guard;
    if (*(int *)(iVar3 + 0x14) == 0) goto LAB_00034024;
    pcStack_30 = s_default_0003b624;
    pcStack_40 = (code *)0x2;
    uStack_3c = 0;
    uStack_38 = 0;
    uStack_34 = 0;
    QMessageLogger::debug();
    pQVar4 = pQStack_48;
    QString::fromUtf8_helper((char *)&pQStack_44,0x3cb70);
    QTextStream::operator<<((QTextStream *)pQVar4,(QString *)&pQStack_44);
    if (*(int *)pQStack_44 == 0) {
LAB_00034040:
      QArrayData::deallocate(pQStack_44,2,4);
      QVar1 = *(QTextStream *)(pQStack_48 + 0x14);
    }
    else {
      if (*(int *)pQStack_44 != -1) {
        do {
          iVar6 = *(int *)pQStack_44;
          bVar2 = (bool)hasExclusiveAccess(pQStack_44);
        } while (!bVar2);
        *(int *)pQStack_44 = iVar6 + -1;
        if (iVar6 + -1 == 0) goto LAB_00034040;
      }
      QVar1 = *(QTextStream *)(pQStack_48 + 0x14);
    }
    if (QVar1 != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)pQStack_48,' ');
    }
    QTextStream::operator<<((QTextStream *)pQStack_48,iVar8);
    if (*(QTextStream *)(pQStack_48 + 0x14) != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)pQStack_48,' ');
    }
    QDebug::~QDebug((QDebug *)&pQStack_48);
    pcStack_40 = pcVar7;
    (**(code **)(**(int **)(iVar3 + 0x14) + 0x34))
              (*(int **)(iVar3 + 0x14),iVar3 + 0x18,&pcStack_40,iVar8);
LAB_00034024:
    if (iStack_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
      __stack_chk_fail();
    }
    return;
  default:
    goto switchD_00035f08_default;
  }
  iVar8 = *(int *)param_4[1];
  iVar3 = *(int *)(param_1 + 8);
  if (iVar3 == 0) {
    return;
  }
  iStack_2c = __stack_chk_guard;
  pcStack_30 = s_default_0003b624;
  pcStack_40 = (code *)&DAT_00000002;
  uStack_3c = 0;
  uStack_38 = 0;
  uStack_34 = 0;
  QMessageLogger::debug();
  pQVar9 = pQStack_4c;
  QString::fromUtf8_helper((char *)&pQStack_48,0x3cac4);
  QTextStream::operator<<(pQVar9,(QString *)&pQStack_48);
  if (*(int *)pQStack_48 == 0) {
LAB_000339e0:
    QArrayData::deallocate(pQStack_48,2,4);
  }
  else if (*(int *)pQStack_48 != -1) {
    do {
      iVar6 = *(int *)pQStack_48;
      bVar2 = (bool)hasExclusiveAccess(pQStack_48);
    } while (!bVar2);
    *(int *)pQStack_48 = iVar6 + -1;
    if (iVar6 + -1 == 0) goto LAB_000339e0;
  }
  if (pQStack_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(pQStack_4c,' ');
  }
  QTextStream::operator<<(pQStack_4c,iVar8);
  if (pQStack_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(pQStack_4c,' ');
  }
  QDebug::~QDebug((QDebug *)&pQStack_4c);
  pQStack_54 = *(QArrayData **)(iVar3 + 0x1c);
  if (1 < *(int *)pQStack_54 + 1U) {
    do {
      bVar2 = (bool)hasExclusiveAccess(pQStack_54);
    } while (!bVar2);
    *(int *)pQStack_54 = *(int *)pQStack_54 + 1;
  }
  if (iVar8 == 1) {
    QString::operator=((QString *)(iVar3 + 0x1c),(QString *)&DAT_0004af30);
    *(undefined4 *)(iVar3 + 0x18) = 1;
    pQVar9 = *(QTextStream **)(iVar3 + 0x1c);
LAB_00033c50:
    if (*(int *)(pQVar9 + 4) == 0) goto LAB_00033c5c;
LAB_00033ac8:
    iVar8 = QString::compare(&pQStack_54,iVar3 + 0x1c,1);
    if (iVar8 == 0) goto LAB_00033c5c;
    pQStack_48 = (QArrayData *)GenericServiceClient::sgnInterfaceChanged;
    pQStack_44 = (QArrayData *)0x0;
    pcStack_40 = SpeechHapticInteractionPriv::sltInterfaceChanged;
    uStack_3c = 0;
    puVar5 = operator_new(0x10);
    *puVar5 = 1;
    puVar5[1] = QtPrivate::
                QSlotObject<void(SpeechHapticInteractionPriv::*)(),QtPrivate::List<>,void>::impl;
    puVar5[2] = pcStack_40;
    puVar5[3] = uStack_3c;
    QObject::connectImpl
              (aCStack_50,(QString *)(iVar3 + 8),(QString *)&pQStack_48,iVar3,&pcStack_40,puVar5,0,0
               ,&GenericServiceClient::staticMetaObject);
    QMetaObject::Connection::~Connection(aCStack_50);
    iVar8 = QString::toInt((bool *)&DAT_0004af38,0);
    QString::toInt((bool *)&DAT_0004af3c,0);
    GenericServiceClient::connectToService
              ((QString *)(iVar3 + 8),(QString *)&DAT_0004af40,iVar3 + 0x1c,iVar8);
    iVar3 = *(int *)pQStack_54;
  }
  else {
    if (iVar8 == 2) {
      QString::operator=((QString *)(iVar3 + 0x1c),(QString *)&DAT_0004af34);
      *(undefined4 *)(iVar3 + 0x18) = 2;
      pQVar9 = *(QTextStream **)(iVar3 + 0x1c);
      goto LAB_00033c50;
    }
    if (iVar8 == 0) {
      QString::operator=((QString *)(iVar3 + 0x1c),(QString *)&DAT_0004af2c);
      pQVar9 = *(QTextStream **)(iVar3 + 0x1c);
      *(undefined4 *)(iVar3 + 0x18) = 0;
      goto LAB_00033c50;
    }
    QString::fromUtf8_helper((char *)&pQStack_4c,0x3b7e8);
    pQVar4 = *(QArrayData **)(iVar3 + 0x1c);
    iVar8 = *(int *)pQVar4;
    *(QTextStream **)(iVar3 + 0x1c) = pQStack_4c;
    if (iVar8 == 0) {
LAB_00033cf0:
      pQStack_4c = (QTextStream *)pQVar4;
      QArrayData::deallocate(pQVar4,2,4);
    }
    else {
      pQVar9 = pQStack_4c;
      pQStack_4c = (QTextStream *)pQVar4;
      if (iVar8 == -1) goto LAB_00033c50;
      do {
        iVar8 = *(int *)pQVar4;
        bVar2 = (bool)hasExclusiveAccess(pQVar4);
      } while (!bVar2);
      *(int *)pQVar4 = iVar8 + -1;
      if (iVar8 + -1 == 0) goto LAB_00033cf0;
    }
    if (*(int *)(*(int *)(iVar3 + 0x1c) + 4) != 0) goto LAB_00033ac8;
LAB_00033c5c:
    iVar3 = *(int *)pQStack_54;
  }
  if (iVar3 != 0) {
    if (iVar3 == -1) goto LAB_00033c78;
    do {
      iVar3 = *(int *)pQStack_54;
      bVar2 = (bool)hasExclusiveAccess(pQStack_54);
    } while (!bVar2);
    *(int *)pQStack_54 = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_00033c78;
  }
  QArrayData::deallocate(pQStack_54,2,4);
LAB_00033c78:
  if (iStack_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00036014 size=160

/* SpeechHapticInteraction::qt_metacast(char const*) */

void __thiscall SpeechHapticInteraction::qt_metacast(SpeechHapticInteraction *this,char *param_1)

{
  int iVar1;
  SpeechHapticInteraction *pSVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (SpeechHapticInteraction *)0x0;
  }
  else {
    pSVar2 = (SpeechHapticInteraction *)strcmp(param_1,"SpeechHapticInteraction");
    if (pSVar2 != (SpeechHapticInteraction *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_000360a4;
    }
  }
  pSVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_000360a4:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pSVar2);
}



//==== qt_metacall @ 000360b4 size=160

/* SpeechHapticInteraction::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
SpeechHapticInteraction::qt_metacall
          (SpeechHapticInteraction *this,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  int iVar2;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    if (param_2 == 0) {
      if (iVar2 < 4) {
        qt_static_metacall(this,0,iVar2,param_4);
      }
    }
    else {
      if (param_2 != 0xc) goto LAB_00036100;
      if (iVar2 < 4) {
        *(undefined4 *)*param_4 = 0xffffffff;
      }
    }
    iVar2 = iVar2 + -4;
  }
LAB_00036100:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== metaObject @ 0003615c size=112

/* WARNING: Removing unreachable block (ram,0x000361c8) */
/* DynamicImageSwitcher::metaObject() const */

void __thiscall DynamicImageSwitcher::metaObject(DynamicImageSwitcher *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== ambianceChanged @ 000361d8 size=92

/* DynamicImageSwitcher::ambianceChanged(QString const&) */

void __thiscall DynamicImageSwitcher::ambianceChanged(DynamicImageSwitcher *this,QString *param_1)

{
  void *local_1c;
  QString *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_14 = __stack_chk_guard;
  local_18 = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== carlineChanged @ 00036240 size=92

/* DynamicImageSwitcher::carlineChanged(QString const&) */

void __thiscall DynamicImageSwitcher::carlineChanged(DynamicImageSwitcher *this,QString *param_1)

{
  void *local_1c;
  QString *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_14 = __stack_chk_guard;
  local_18 = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,1,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== variantChanged @ 000362a8 size=92

/* DynamicImageSwitcher::variantChanged(QString const&) */

void __thiscall DynamicImageSwitcher::variantChanged(DynamicImageSwitcher *this,QString *param_1)

{
  void *local_1c;
  QString *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_14 = __stack_chk_guard;
  local_18 = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,2,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== initialized @ 00036310 size=80

/* WARNING: Removing unreachable block (ram,0x0003635c) */
/* DynamicImageSwitcher::initialized() */

void __thiscall DynamicImageSwitcher::initialized(DynamicImageSwitcher *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,3,(void **)0x0);
  return;
}



//==== qt_static_metacall @ 0003636c size=624

/* DynamicImageSwitcher::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void DynamicImageSwitcher::qt_static_metacall
               (DynamicImageSwitcher *param_1,int param_2,int param_3,undefined4 *param_4)

{
  bool bVar1;
  int iVar2;
  DynamicImageSwitcher DVar3;
  QArrayData *pQVar4;
  DynamicImageSwitcher *extraout_r1;
  DynamicImageSwitcher *extraout_r1_00;
  QString *pQVar5;
  DynamicImageSwitcher *extraout_r1_01;
  DynamicImageSwitcher *extraout_r1_02;
  DynamicImageSwitcher *extraout_r1_03;
  DynamicImageSwitcher *extraout_r1_04;
  DynamicImageSwitcher *extraout_r1_05;
  DynamicImageSwitcher *extraout_r1_06;
  DynamicImageSwitcher *extraout_r1_07;
  DynamicImageSwitcher *extraout_r1_08;
  DynamicImageSwitcher *extraout_r1_09;
  DynamicImageSwitcher *extraout_r1_10;
  DynamicImageSwitcher *extraout_r1_11;
  DynamicImageSwitcher *extraout_r1_12;
  int iVar6;
  code *pcVar7;
  undefined4 *puVar8;
  undefined4 local_18;
  
  iVar2 = __stack_chk_guard;
  pQVar5 = (QString *)param_1;
  if (param_2 == 0) {
    switch(param_3) {
    case 0:
      ambianceChanged(param_1,(QString *)param_4[1]);
      pQVar5 = (QString *)extraout_r1_02;
      break;
    case 1:
      carlineChanged(param_1,(QString *)param_4[1]);
      pQVar5 = (QString *)extraout_r1_03;
      break;
    case 2:
      variantChanged(param_1,(QString *)param_4[1]);
      pQVar5 = (QString *)extraout_r1_04;
      break;
    case 3:
      initialized(param_1);
      pQVar5 = (QString *)extraout_r1_05;
      break;
    case 4:
      handleSourceChanged(param_1);
      pQVar5 = (QString *)extraout_r1_06;
      break;
    case 5:
      registerImage(param_1,*(QObject **)param_4[1]);
      pQVar5 = (QString *)extraout_r1_07;
      break;
    case 6:
      setSource(param_1,*(QObject **)param_4[1]);
      pQVar5 = (QString *)extraout_r1_08;
      break;
    case 7:
      DVar3 = (DynamicImageSwitcher)exists(param_1,(QString *)param_4[1]);
      pQVar5 = (QString *)*param_4;
      if (pQVar5 != (QString *)0x0) {
        *pQVar5 = (QString)DVar3;
      }
    }
  }
  else if (param_2 == 10) {
    puVar8 = (undefined4 *)param_4[1];
    param_4 = (undefined4 *)*param_4;
    if (((code *)*puVar8 == ambianceChanged) && (puVar8[1] == 0)) {
      *param_4 = 0;
    }
    pcVar7 = (code *)*puVar8;
    if (pcVar7 == carlineChanged) {
      pQVar5 = (QString *)carlineChanged;
      if (puVar8[1] != 0) goto switchD_0003639c_default;
      *param_4 = 1;
      pcVar7 = (code *)*puVar8;
    }
    pQVar5 = (QString *)variantChanged;
    if (pcVar7 == variantChanged) {
      if (puVar8[1] != 0) goto switchD_0003639c_default;
      *param_4 = 2;
      pcVar7 = (code *)*puVar8;
    }
    if ((pcVar7 == initialized) && (puVar8[1] == 0)) {
      *param_4 = 3;
    }
  }
  else if (param_2 == 1) {
    param_4 = (undefined4 *)*param_4;
    if (param_3 == 1) {
      carline();
      pQVar5 = (QString *)extraout_r1_11;
    }
    else if (param_3 == 2) {
      variant();
      pQVar5 = (QString *)extraout_r1_10;
    }
    else {
      if (param_3 != 0) goto switchD_0003639c_default;
      ambiance();
      pQVar5 = (QString *)extraout_r1;
    }
    pQVar4 = (QArrayData *)*param_4;
    iVar6 = *(int *)pQVar4;
    *param_4 = local_18;
    if (iVar6 != 0) {
      if (iVar6 == -1) goto switchD_0003639c_default;
      do {
        pQVar5 = (QString *)(*(int *)pQVar4 + -1);
        bVar1 = (bool)hasExclusiveAccess(pQVar4);
      } while (!bVar1);
      *(QString **)pQVar4 = pQVar5;
      if (pQVar5 != (QString *)0x0) goto switchD_0003639c_default;
    }
    QArrayData::deallocate(pQVar4,2,4);
    pQVar5 = (QString *)extraout_r1_00;
  }
  else if (param_2 == 2) {
    pQVar5 = (QString *)*param_4;
    if (param_3 == 1) {
      setCarline(param_1,pQVar5);
      pQVar5 = (QString *)extraout_r1_12;
    }
    else if (param_3 == 2) {
      setVariant(param_1,pQVar5);
      pQVar5 = (QString *)extraout_r1_09;
    }
    else if (param_3 == 0) {
      setAmbiance(param_1,pQVar5);
      pQVar5 = (QString *)extraout_r1_01;
    }
  }
switchD_0003639c_default:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2,pQVar5);
  }
  return;
}



//==== qt_metacast @ 000365f4 size=148

/* DynamicImageSwitcher::qt_metacast(char const*) */

void __thiscall DynamicImageSwitcher::qt_metacast(DynamicImageSwitcher *this,char *param_1)

{
  int iVar1;
  DynamicImageSwitcher *pDVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (DynamicImageSwitcher *)0x0;
  }
  else {
    pDVar2 = (DynamicImageSwitcher *)strcmp(param_1,"DynamicImageSwitcher");
    if (pDVar2 != (DynamicImageSwitcher *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00036684;
    }
  }
  pDVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00036684:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pDVar2);
}



//==== qt_metacall @ 00036694 size=256

/* DynamicImageSwitcher::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
DynamicImageSwitcher::qt_metacall
          (DynamicImageSwitcher *this,uint param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    if (param_2 == 0) {
      if (iVar2 < 8) {
        qt_static_metacall(this,0,iVar2,param_4);
      }
    }
    else {
      if (param_2 != 0xc) {
        bVar3 = 10 < param_2;
        if (param_2 != 0xb) {
          bVar3 = 1 < param_2 - 1;
        }
        if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
          qt_static_metacall(this,param_2,iVar2,param_4);
          iVar2 = iVar2 + -3;
        }
        else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
                ((param_2 == 7 || (param_2 == 8)))) {
          iVar2 = iVar2 + -3;
        }
        goto LAB_00036714;
      }
      if (iVar2 < 8) {
        *(undefined4 *)*param_4 = 0xffffffff;
      }
    }
    iVar2 = iVar2 + -8;
  }
LAB_00036714:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== metaObject @ 0003679c size=112

/* WARNING: Removing unreachable block (ram,0x00036808) */
/* SystemInfo::metaObject() const */

void __thiscall SystemInfo::metaObject(SystemInfo *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== universeNameChanged @ 00036818 size=92

/* SystemInfo::universeNameChanged(QString const&) */

void __thiscall SystemInfo::universeNameChanged(SystemInfo *this,QString *param_1)

{
  void *local_1c;
  QString *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_14 = __stack_chk_guard;
  local_18 = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== carlineNumberChanged @ 00036880 size=92

/* SystemInfo::carlineNumberChanged(QString const&) */

void __thiscall SystemInfo::carlineNumberChanged(SystemInfo *this,QString *param_1)

{
  void *local_1c;
  QString *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_14 = __stack_chk_guard;
  local_18 = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,1,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== brandNameChanged @ 000368e8 size=92

/* SystemInfo::brandNameChanged(QString const&) */

void __thiscall SystemInfo::brandNameChanged(SystemInfo *this,QString *param_1)

{
  void *local_1c;
  QString *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_14 = __stack_chk_guard;
  local_18 = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,2,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_static_metacall @ 00036950 size=480

/* SystemInfo::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void SystemInfo::qt_static_metacall(SystemInfo *param_1,int param_2,int param_3,undefined4 *param_4)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  code *pcVar5;
  undefined4 *puVar6;
  undefined4 local_18;
  
  iVar2 = __stack_chk_guard;
  if (param_2 == 0) {
    switch(param_3) {
    case 0:
      universeNameChanged(param_1,(QString *)param_4[1]);
      break;
    case 1:
      carlineNumberChanged(param_1,(QString *)param_4[1]);
      break;
    case 2:
      brandNameChanged(param_1,(QString *)param_4[1]);
      break;
    case 3:
      setUniverseName(param_1,(QString *)param_4[1]);
      break;
    case 4:
      setCarlineNumber(param_1,(QString *)param_4[1]);
      break;
    case 5:
      setBrandName(param_1,(QString *)param_4[1]);
    }
  }
  else if (param_2 == 10) {
    puVar6 = (undefined4 *)param_4[1];
    param_4 = (undefined4 *)*param_4;
    pcVar5 = (code *)*puVar6;
    if (pcVar5 == universeNameChanged) {
      if (puVar6[1] != 0) goto switchD_0003697c_default;
      *param_4 = 0;
      pcVar5 = (code *)*puVar6;
    }
    if (pcVar5 == carlineNumberChanged) {
      if (puVar6[1] != 0) goto switchD_0003697c_default;
      *param_4 = 1;
      pcVar5 = (code *)*puVar6;
    }
    if ((pcVar5 == brandNameChanged) && (puVar6[1] == 0)) {
      *param_4 = 2;
    }
  }
  else if (param_2 == 1) {
    param_4 = (undefined4 *)*param_4;
    if (param_3 == 1) {
      carlineNumber();
    }
    else if (param_3 == 2) {
      brandName();
    }
    else {
      if (param_3 != 0) goto switchD_0003697c_default;
      universeName();
    }
    pQVar3 = (QArrayData *)*param_4;
    iVar4 = *(int *)pQVar3;
    *param_4 = local_18;
    if (iVar4 != 0) {
      if (iVar4 == -1) goto switchD_0003697c_default;
      do {
        iVar4 = *(int *)pQVar3;
        bVar1 = (bool)hasExclusiveAccess(pQVar3);
      } while (!bVar1);
      *(int *)pQVar3 = iVar4 + -1;
      if (iVar4 + -1 != 0) goto switchD_0003697c_default;
    }
    QArrayData::deallocate(pQVar3,2,4);
  }
switchD_0003697c_default:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00036b44 size=148

/* SystemInfo::qt_metacast(char const*) */

void __thiscall SystemInfo::qt_metacast(SystemInfo *this,char *param_1)

{
  int iVar1;
  SystemInfo *pSVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (SystemInfo *)0x0;
  }
  else {
    pSVar2 = (SystemInfo *)strcmp(param_1,"SystemInfo");
    if (pSVar2 != (SystemInfo *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00036bd4;
    }
  }
  pSVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00036bd4:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pSVar2);
}



//==== qt_metacall @ 00036be4 size=256

/* SystemInfo::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
SystemInfo::qt_metacall(SystemInfo *this,uint param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    if (param_2 == 0) {
      if (iVar2 < 6) {
        qt_static_metacall(this,0,iVar2,param_4);
      }
    }
    else {
      if (param_2 != 0xc) {
        bVar3 = 10 < param_2;
        if (param_2 != 0xb) {
          bVar3 = 1 < param_2 - 1;
        }
        if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
          qt_static_metacall(this,param_2,iVar2,param_4);
          iVar2 = iVar2 + -3;
        }
        else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
                ((param_2 == 7 || (param_2 == 8)))) {
          iVar2 = iVar2 + -3;
        }
        goto LAB_00036c64;
      }
      if (iVar2 < 6) {
        *(undefined4 *)*param_4 = 0xffffffff;
      }
    }
    iVar2 = iVar2 + -6;
  }
LAB_00036c64:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== metaObject @ 00036cec size=112

/* WARNING: Removing unreachable block (ram,0x00036d58) */
/* VirtualKeyboardAdapter::metaObject() const */

void __thiscall VirtualKeyboardAdapter::metaObject(VirtualKeyboardAdapter *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== focusObjectChanged @ 00036d68 size=104

/* VirtualKeyboardAdapter::focusObjectChanged(QObject*) */

void __thiscall
VirtualKeyboardAdapter::focusObjectChanged(VirtualKeyboardAdapter *this,QObject *param_1)

{
  QObject *local_24 [2];
  void *local_1c;
  QObject **local_18;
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



//==== screenNameChanged @ 00036ddc size=92

/* VirtualKeyboardAdapter::screenNameChanged(QString const&) */

void __thiscall
VirtualKeyboardAdapter::screenNameChanged(VirtualKeyboardAdapter *this,QString *param_1)

{
  void *local_1c;
  QString *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_14 = __stack_chk_guard;
  local_18 = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,1,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== visibleChanged @ 00036e44 size=104

/* VirtualKeyboardAdapter::visibleChanged(bool) */

void __thiscall VirtualKeyboardAdapter::visibleChanged(VirtualKeyboardAdapter *this,bool param_1)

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



//==== typeChanged @ 00036eb8 size=104

/* VirtualKeyboardAdapter::typeChanged(int) */

void __thiscall VirtualKeyboardAdapter::typeChanged(VirtualKeyboardAdapter *this,int param_1)

{
  int local_24 [2];
  void *local_1c;
  int *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_24;
  local_14 = __stack_chk_guard;
  local_24[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,3,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== stateChanged @ 00036f2c size=104

/* VirtualKeyboardAdapter::stateChanged(int) */

void __thiscall VirtualKeyboardAdapter::stateChanged(VirtualKeyboardAdapter *this,int param_1)

{
  int local_24 [2];
  void *local_1c;
  int *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_24;
  local_14 = __stack_chk_guard;
  local_24[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,4,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== statusChanged @ 00036fa0 size=104

/* VirtualKeyboardAdapter::statusChanged(int) */

void __thiscall VirtualKeyboardAdapter::statusChanged(VirtualKeyboardAdapter *this,int param_1)

{
  int local_24 [2];
  void *local_1c;
  int *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_24;
  local_14 = __stack_chk_guard;
  local_24[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,5,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== specialCharacterOptionChanged @ 00037014 size=104

/* VirtualKeyboardAdapter::specialCharacterOptionChanged(int) */

void __thiscall
VirtualKeyboardAdapter::specialCharacterOptionChanged(VirtualKeyboardAdapter *this,int param_1)

{
  int local_24 [2];
  void *local_1c;
  int *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_24;
  local_14 = __stack_chk_guard;
  local_24[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,6,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== characterOrderAvailableChanged @ 00037088 size=104

/* VirtualKeyboardAdapter::characterOrderAvailableChanged(bool) */

void __thiscall
VirtualKeyboardAdapter::characterOrderAvailableChanged(VirtualKeyboardAdapter *this,bool param_1)

{
  undefined1 local_21 [5];
  void *local_1c;
  undefined1 *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_21;
  local_14 = __stack_chk_guard;
  local_21[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,7,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== specialCharactersAvailableChanged @ 000370fc size=104

/* VirtualKeyboardAdapter::specialCharactersAvailableChanged(bool) */

void __thiscall
VirtualKeyboardAdapter::specialCharactersAvailableChanged(VirtualKeyboardAdapter *this,bool param_1)

{
  undefined1 local_21 [5];
  void *local_1c;
  undefined1 *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_21;
  local_14 = __stack_chk_guard;
  local_21[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,8,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== switchLanguageAvailableChanged @ 00037170 size=104

/* VirtualKeyboardAdapter::switchLanguageAvailableChanged(bool) */

void __thiscall
VirtualKeyboardAdapter::switchLanguageAvailableChanged(VirtualKeyboardAdapter *this,bool param_1)

{
  undefined1 local_21 [5];
  void *local_1c;
  undefined1 *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_21;
  local_14 = __stack_chk_guard;
  local_21[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,9,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== carriageReturnAvailableChanged @ 000371e4 size=104

/* VirtualKeyboardAdapter::carriageReturnAvailableChanged(bool) */

void __thiscall
VirtualKeyboardAdapter::carriageReturnAvailableChanged(VirtualKeyboardAdapter *this,bool param_1)

{
  undefined1 local_21 [5];
  void *local_1c;
  undefined1 *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_21;
  local_14 = __stack_chk_guard;
  local_21[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,10,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== accentuatedToolTipVisibleChanged @ 00037258 size=104

/* VirtualKeyboardAdapter::accentuatedToolTipVisibleChanged(bool) */

void __thiscall
VirtualKeyboardAdapter::accentuatedToolTipVisibleChanged(VirtualKeyboardAdapter *this,bool param_1)

{
  undefined1 local_21 [5];
  void *local_1c;
  undefined1 *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_21;
  local_14 = __stack_chk_guard;
  local_21[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0xb,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== keyAtCursorPositionChanged @ 000372cc size=92

/* VirtualKeyboardAdapter::keyAtCursorPositionChanged(QString const&) */

void __thiscall
VirtualKeyboardAdapter::keyAtCursorPositionChanged(VirtualKeyboardAdapter *this,QString *param_1)

{
  void *local_1c;
  QString *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_14 = __stack_chk_guard;
  local_18 = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0xc,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== keyAfterCursorPositionChanged @ 00037334 size=92

/* VirtualKeyboardAdapter::keyAfterCursorPositionChanged(QString const&) */

void __thiscall
VirtualKeyboardAdapter::keyAfterCursorPositionChanged(VirtualKeyboardAdapter *this,QString *param_1)

{
  void *local_1c;
  QString *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_14 = __stack_chk_guard;
  local_18 = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0xd,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== textOrientationChanged @ 0003739c size=104

/* VirtualKeyboardAdapter::textOrientationChanged(int) */

void __thiscall
VirtualKeyboardAdapter::textOrientationChanged(VirtualKeyboardAdapter *this,int param_1)

{
  int local_24 [2];
  void *local_1c;
  int *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_24;
  local_14 = __stack_chk_guard;
  local_24[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0xe,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_static_metacall @ 00037410 size=2320

/* VirtualKeyboardAdapter::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void VirtualKeyboardAdapter::qt_static_metacall
               (VirtualKeyboardAdapter *param_1,int param_2,int param_3,undefined4 *param_4)

{
  bool bVar1;
  undefined1 uVar2;
  undefined4 uVar3;
  int iVar4;
  QString *pQVar5;
  QArrayData *pQVar6;
  code *pcVar7;
  int iVar8;
  int *piVar9;
  undefined4 *puVar10;
  QArrayData *local_28;
  int local_24;
  
  local_24 = __stack_chk_guard;
  if (param_2 == 0) {
    switch(param_3) {
    case 0:
      focusObjectChanged(param_1,*(QObject **)param_4[1]);
      break;
    case 1:
      screenNameChanged(param_1,(QString *)param_4[1]);
      break;
    case 2:
      visibleChanged(param_1,*(bool *)param_4[1]);
      break;
    case 3:
      typeChanged(param_1,*(int *)param_4[1]);
      break;
    case 4:
      stateChanged(param_1,*(int *)param_4[1]);
      break;
    case 5:
      statusChanged(param_1,*(int *)param_4[1]);
      break;
    case 6:
      specialCharacterOptionChanged(param_1,*(int *)param_4[1]);
      break;
    case 7:
      characterOrderAvailableChanged(param_1,*(bool *)param_4[1]);
      break;
    case 8:
      specialCharactersAvailableChanged(param_1,*(bool *)param_4[1]);
      break;
    case 9:
      switchLanguageAvailableChanged(param_1,*(bool *)param_4[1]);
      break;
    case 10:
      carriageReturnAvailableChanged(param_1,*(bool *)param_4[1]);
      break;
    case 0xb:
      accentuatedToolTipVisibleChanged(param_1,*(bool *)param_4[1]);
      break;
    case 0xc:
      keyAtCursorPositionChanged(param_1,(QString *)param_4[1]);
      break;
    case 0xd:
      keyAfterCursorPositionChanged(param_1,(QString *)param_4[1]);
      break;
    case 0xe:
      textOrientationChanged(param_1,*(int *)param_4[1]);
      break;
    case 0xf:
      setFocusObject(param_1,*(QObject **)param_4[1]);
      break;
    case 0x10:
      setScreenName(param_1,(QString *)param_4[1]);
      break;
    case 0x11:
      setVisible(param_1,*(bool *)param_4[1]);
      break;
    case 0x12:
      setType(param_1,*(int *)param_4[1]);
      break;
    case 0x13:
      setState(param_1,*(int *)param_4[1]);
      break;
    case 0x14:
      setStatus(param_1,*(int *)param_4[1]);
      break;
    case 0x15:
      setSpecialCharacterOption(param_1,*(int *)param_4[1]);
      break;
    case 0x16:
      setCharacterOrderAvailable(param_1,*(bool *)param_4[1]);
      break;
    case 0x17:
      setSpecialCharactersAvailable(param_1,*(bool *)param_4[1]);
      break;
    case 0x18:
      setSwitchLanguageAvailable(param_1,*(bool *)param_4[1]);
      break;
    case 0x19:
      setCarriageReturnAvailable(param_1,*(bool *)param_4[1]);
      break;
    case 0x1a:
      setAccentuatedToolTipVisible(param_1,*(bool *)param_4[1]);
      break;
    case 0x1b:
      setKeyAtCursorPosition(param_1,(QString *)param_4[1]);
      break;
    case 0x1c:
      setKeyAfterCursorPosition(param_1,(QString *)param_4[1]);
      break;
    case 0x1d:
      setTextOrientation(param_1,*(int *)param_4[1]);
      break;
    case 0x1e:
      onKeyboardKeyClicked(param_1,(QString *)param_4[1]);
      break;
    case 0x1f:
      onKeyboardAttached(param_1,(QString *)param_4[1]);
      break;
    case 0x20:
      onKeyboardAddAccent(param_1,(QString *)param_4[1],*(bool *)param_4[2]);
      break;
    case 0x21:
      onKeyboardConfigChanged((QDBusVariant *)param_1);
      break;
    case 0x22:
      onKeyboardServiceRegistered((QString *)param_1);
      break;
    case 0x23:
      onFocusObjectChanged(param_1,*(QObject **)param_4[1]);
      break;
    case 0x24:
      sendInputMethodEvent(param_1,(QString *)param_4[1]);
      break;
    case 0x25:
      deleteCharacter(param_1);
      break;
    case 0x26:
      requestAttach();
      break;
    case 0x27:
      requestDetach(param_1);
    }
    goto switchD_0003743c_default;
  }
  if (param_2 == 0xc) {
    if ((param_3 != 0x21) || (*(int *)param_4[1] != 0)) {
      *(undefined4 *)*param_4 = 0xffffffff;
      goto switchD_0003743c_default;
    }
    piVar9 = (int *)*param_4;
    DataMemoryBarrier(0xf);
    if (QMetaTypeId<QDBusVariant>::qt_metatype_id()::metatype_id == 0) {
      QMetaObject::normalizedType((char *)&local_28);
      iVar4 = QMetaType::registerNormalizedType
                        (&local_28,
                         QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusVariant,true>::Destruct,
                         QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusVariant,true>::Construct,
                         0x10,0x103,0);
      if (*(int *)local_28 == 0) {
LAB_00037cd0:
        QArrayData::deallocate(local_28,1,4);
      }
      else if (*(int *)local_28 != -1) {
        do {
          iVar8 = *(int *)local_28;
          bVar1 = (bool)hasExclusiveAccess(local_28);
        } while (!bVar1);
        *(int *)local_28 = iVar8 + -1;
        if (iVar8 + -1 == 0) goto LAB_00037cd0;
      }
      DataMemoryBarrier(0xf);
      QMetaTypeId<QDBusVariant>::qt_metatype_id()::metatype_id = iVar4;
    }
    *piVar9 = QMetaTypeId<QDBusVariant>::qt_metatype_id()::metatype_id;
    goto switchD_0003743c_default;
  }
  if (param_2 == 10) {
    puVar10 = (undefined4 *)param_4[1];
    param_4 = (undefined4 *)*param_4;
    if (((code *)*puVar10 == focusObjectChanged) && (puVar10[1] == 0)) {
      *param_4 = 0;
    }
    pcVar7 = (code *)*puVar10;
    if (pcVar7 == screenNameChanged) {
      if (puVar10[1] == 0) {
        *param_4 = 1;
        pcVar7 = (code *)*puVar10;
        goto LAB_00037668;
      }
      goto LAB_00037688;
    }
LAB_00037668:
    if (pcVar7 == visibleChanged) {
      if (puVar10[1] == 0) {
        *param_4 = 2;
        pcVar7 = (code *)*puVar10;
        goto LAB_00037678;
      }
      goto LAB_00037698;
    }
LAB_00037678:
    if (pcVar7 == typeChanged) {
      if (puVar10[1] == 0) {
        *param_4 = 3;
        pcVar7 = (code *)*puVar10;
        goto LAB_00037688;
      }
      goto LAB_000376a8;
    }
LAB_00037688:
    if (pcVar7 == stateChanged) {
      if (puVar10[1] == 0) {
        *param_4 = 4;
        pcVar7 = (code *)*puVar10;
        goto LAB_00037698;
      }
      goto LAB_000376b8;
    }
LAB_00037698:
    if (pcVar7 == statusChanged) {
      if (puVar10[1] == 0) {
        *param_4 = 5;
        pcVar7 = (code *)*puVar10;
        goto LAB_000376a8;
      }
      goto LAB_000376c8;
    }
LAB_000376a8:
    if (pcVar7 == specialCharacterOptionChanged) {
      if (puVar10[1] == 0) {
        *param_4 = 6;
        pcVar7 = (code *)*puVar10;
        goto LAB_000376b8;
      }
      goto LAB_000376d8;
    }
LAB_000376b8:
    if (pcVar7 == characterOrderAvailableChanged) {
      if (puVar10[1] == 0) {
        *param_4 = 7;
        pcVar7 = (code *)*puVar10;
        goto LAB_000376c8;
      }
      goto LAB_000376e8;
    }
LAB_000376c8:
    if (pcVar7 == specialCharactersAvailableChanged) {
      if (puVar10[1] == 0) {
        *param_4 = 8;
        pcVar7 = (code *)*puVar10;
        goto LAB_000376d8;
      }
      goto LAB_000376f8;
    }
LAB_000376d8:
    if (pcVar7 == switchLanguageAvailableChanged) {
      if (puVar10[1] == 0) {
        *param_4 = 9;
        pcVar7 = (code *)*puVar10;
        goto LAB_000376e8;
      }
      goto LAB_00037708;
    }
LAB_000376e8:
    if (pcVar7 == carriageReturnAvailableChanged) {
      if (puVar10[1] == 0) {
        *param_4 = 10;
        pcVar7 = (code *)*puVar10;
        goto LAB_000376f8;
      }
LAB_00037718:
      if (pcVar7 == keyAfterCursorPositionChanged) {
        if (puVar10[1] != 0) goto switchD_0003743c_default;
        *param_4 = 0xd;
        pcVar7 = (code *)*puVar10;
      }
    }
    else {
LAB_000376f8:
      if (pcVar7 != accentuatedToolTipVisibleChanged) {
LAB_00037708:
        if (pcVar7 == keyAtCursorPositionChanged) {
          if (puVar10[1] != 0) goto switchD_0003743c_default;
          *param_4 = 0xc;
          pcVar7 = (code *)*puVar10;
        }
        goto LAB_00037718;
      }
      if (puVar10[1] == 0) {
        *param_4 = 0xb;
        pcVar7 = (code *)*puVar10;
        goto LAB_00037708;
      }
    }
    if ((pcVar7 == textOrientationChanged) && (puVar10[1] == 0)) {
      *param_4 = 0xe;
    }
    goto switchD_0003743c_default;
  }
  if (param_2 != 1) {
    if (param_2 == 2) {
      pQVar5 = (QString *)*param_4;
      switch(param_3) {
      case 0:
        setFocusObject(param_1,*(QObject **)pQVar5);
        break;
      case 1:
        setScreenName(param_1,pQVar5);
        break;
      case 2:
        setVisible(param_1,(bool)*pQVar5);
        break;
      case 3:
        setType(param_1,*(int *)pQVar5);
        break;
      case 4:
        setState(param_1,*(int *)pQVar5);
        break;
      case 5:
        setStatus(param_1,*(int *)pQVar5);
        break;
      case 6:
        setSpecialCharacterOption(param_1,*(int *)pQVar5);
        break;
      case 7:
        setCharacterOrderAvailable(param_1,(bool)*pQVar5);
        break;
      case 8:
        setSpecialCharactersAvailable(param_1,(bool)*pQVar5);
        break;
      case 9:
        setSwitchLanguageAvailable(param_1,(bool)*pQVar5);
        break;
      case 10:
        setCarriageReturnAvailable(param_1,(bool)*pQVar5);
        break;
      case 0xb:
        setAccentuatedToolTipVisible(param_1,(bool)*pQVar5);
        break;
      case 0xc:
        setKeyAtCursorPosition(param_1,pQVar5);
        break;
      case 0xd:
        setKeyAfterCursorPosition(param_1,pQVar5);
        break;
      case 0xe:
        setTextOrientation(param_1,*(int *)pQVar5);
      }
    }
    goto switchD_0003743c_default;
  }
  param_4 = (undefined4 *)*param_4;
  switch(param_3) {
  case 0:
    uVar3 = focusObject(param_1);
    *param_4 = uVar3;
    break;
  case 1:
    getScreenName();
    goto LAB_000374f0;
  case 2:
    uVar2 = visible(param_1);
    *(undefined1 *)param_4 = uVar2;
    break;
  case 3:
    uVar3 = type(param_1);
    *param_4 = uVar3;
    break;
  case 4:
    uVar3 = state(param_1);
    *param_4 = uVar3;
    break;
  case 5:
    uVar3 = status(param_1);
    *param_4 = uVar3;
    break;
  case 6:
    uVar3 = specialCharacterOption(param_1);
    *param_4 = uVar3;
    break;
  case 7:
    uVar2 = characterOrderAvailable(param_1);
    *(undefined1 *)param_4 = uVar2;
    break;
  case 8:
    uVar2 = specialCharactersAvailable(param_1);
    *(undefined1 *)param_4 = uVar2;
    break;
  case 9:
    uVar2 = switchLanguageAvailable(param_1);
    *(undefined1 *)param_4 = uVar2;
    break;
  case 10:
    uVar2 = carriageReturnAvailable(param_1);
    *(undefined1 *)param_4 = uVar2;
    break;
  case 0xb:
    uVar2 = accentuatedToolTipVisible(param_1);
    *(undefined1 *)param_4 = uVar2;
    break;
  case 0xc:
    keyAtCursorPosition();
    goto LAB_000374f0;
  case 0xd:
    keyAfterCursorPosition();
LAB_000374f0:
    pQVar6 = (QArrayData *)*param_4;
    iVar4 = *(int *)pQVar6;
    *param_4 = local_28;
    local_28 = pQVar6;
    if (iVar4 != 0) {
      if (iVar4 == -1) break;
      do {
        iVar4 = *(int *)pQVar6;
        bVar1 = (bool)hasExclusiveAccess(pQVar6);
      } while (!bVar1);
      *(int *)pQVar6 = iVar4 + -1;
      if (iVar4 + -1 != 0) break;
    }
    QArrayData::deallocate(pQVar6,2,4);
    break;
  case 0xe:
    uVar3 = textOrientation(param_1);
    *param_4 = uVar3;
  }
switchD_0003743c_default:
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00037dc0 size=148

/* VirtualKeyboardAdapter::qt_metacast(char const*) */

void __thiscall VirtualKeyboardAdapter::qt_metacast(VirtualKeyboardAdapter *this,char *param_1)

{
  int iVar1;
  VirtualKeyboardAdapter *pVVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (VirtualKeyboardAdapter *)0x0;
  }
  else {
    pVVar2 = (VirtualKeyboardAdapter *)strcmp(param_1,"VirtualKeyboardAdapter");
    if (pVVar2 != (VirtualKeyboardAdapter *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00037e50;
    }
  }
  pVVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00037e50:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pVVar2);
}



//==== qt_metacall @ 00037e60 size=232

/* VirtualKeyboardAdapter::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
VirtualKeyboardAdapter::qt_metacall
          (VirtualKeyboardAdapter *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    if ((param_2 == 0) || (param_2 == 0xc)) {
      if (iVar2 < 0x28) {
        qt_static_metacall(this,param_2,iVar2,param_4);
      }
      iVar2 = iVar2 + -0x28;
    }
    else {
      bVar3 = 10 < param_2;
      if (param_2 != 0xb) {
        bVar3 = 1 < param_2 - 1;
      }
      if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
        qt_static_metacall(this,param_2,iVar2,param_4);
        iVar2 = iVar2 + -0xf;
      }
      else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
              ((param_2 == 7 || (param_2 == 8)))) {
        iVar2 = iVar2 + -0xf;
      }
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== metaObject @ 00037f50 size=112

/* WARNING: Removing unreachable block (ram,0x00037fbc) */
/* KeyboardIPCProxy::metaObject() const */

void __thiscall KeyboardIPCProxy::metaObject(KeyboardIPCProxy *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== addAccent @ 00037fcc size=104

/* KeyboardIPCProxy::addAccent(QString const&, bool) */

void __thiscall KeyboardIPCProxy::addAccent(KeyboardIPCProxy *this,QString *param_1,bool param_2)

{
  undefined1 local_21;
  void *local_20;
  QString *local_1c;
  undefined1 *local_18;
  int local_14;
  
  local_20 = (void *)0x0;
  local_18 = &local_21;
  local_14 = __stack_chk_guard;
  local_21 = param_2;
  local_1c = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,&local_20);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== attachedTo @ 00038040 size=92

/* KeyboardIPCProxy::attachedTo(QString const&) */

void __thiscall KeyboardIPCProxy::attachedTo(KeyboardIPCProxy *this,QString *param_1)

{
  void *local_1c;
  QString *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_14 = __stack_chk_guard;
  local_18 = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,1,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== configChanged @ 000380a8 size=92

/* KeyboardIPCProxy::configChanged(QDBusVariant const&) */

void __thiscall KeyboardIPCProxy::configChanged(KeyboardIPCProxy *this,QDBusVariant *param_1)

{
  void *local_1c;
  QDBusVariant *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_14 = __stack_chk_guard;
  local_18 = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,2,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== keyClicked @ 00038110 size=92

/* KeyboardIPCProxy::keyClicked(QString const&) */

void __thiscall KeyboardIPCProxy::keyClicked(KeyboardIPCProxy *this,QString *param_1)

{
  void *local_1c;
  QString *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_14 = __stack_chk_guard;
  local_18 = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,3,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_static_metacall @ 00038178 size=1592

/* KeyboardIPCProxy::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void KeyboardIPCProxy::qt_static_metacall
               (KeyboardIPCProxy *param_1,int param_2,int param_3,undefined4 *param_4)

{
  bool bVar1;
  int iVar2;
  void *pvVar3;
  undefined4 *puVar4;
  int iVar5;
  code *pcVar6;
  int *piVar7;
  void *pvVar8;
  undefined4 *local_6c;
  QDBusMessage aQStack_68 [4];
  QArrayData *local_64;
  QVariant aQStack_60 [16];
  QVariant aQStack_50 [16];
  QArrayData *local_40 [5];
  int local_2c;
  
  local_2c = __stack_chk_guard;
  if (param_2 != 0) {
    if (param_2 != 0xc) {
      if (param_2 == 10) {
        puVar4 = (undefined4 *)param_4[1];
        param_4 = (undefined4 *)*param_4;
        if (((code *)*puVar4 == addAccent) && (puVar4[1] == 0)) {
          *param_4 = 0;
        }
        pcVar6 = (code *)*puVar4;
        if (pcVar6 == attachedTo) {
          if (puVar4[1] != 0) goto switchD_000381ac_default;
          *param_4 = 1;
          pcVar6 = (code *)*puVar4;
        }
        if (pcVar6 == configChanged) {
          if (puVar4[1] != 0) goto switchD_000381ac_default;
          *param_4 = 2;
          pcVar6 = (code *)*puVar4;
        }
        if ((pcVar6 == keyClicked) && (puVar4[1] == 0)) {
          *param_4 = 3;
        }
      }
      goto switchD_000381ac_default;
    }
    if (param_3 == 2) {
      if (*(int *)param_4[1] != 0) goto LAB_00038578;
      piVar7 = (int *)*param_4;
      DataMemoryBarrier(0xf);
      if (QMetaTypeId<QDBusVariant>::qt_metatype_id()::metatype_id == 0) {
        QMetaObject::normalizedType((char *)local_40);
        iVar2 = QMetaType::registerNormalizedType
                          (local_40,QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusVariant,true>::
                                    Destruct,
                           QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusVariant,true>::Construct,
                           0x10,0x103,0);
        goto LAB_000386a0;
      }
    }
    else {
      if ((param_3 != 4) || (*(int *)param_4[1] != 2)) {
LAB_00038578:
        *(undefined4 *)*param_4 = 0xffffffff;
        goto switchD_000381ac_default;
      }
      piVar7 = (int *)*param_4;
      DataMemoryBarrier(0xf);
      if (QMetaTypeId<QDBusVariant>::qt_metatype_id()::metatype_id != 0) goto LAB_00038364;
      QMetaObject::normalizedType((char *)local_40);
      iVar2 = QMetaType::registerNormalizedType
                        (local_40,QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusVariant,true>::
                                  Destruct,
                         QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusVariant,true>::Construct,
                         0x10,0x103,0);
LAB_000386a0:
      if (*(int *)local_40[0] == 0) {
LAB_000386b4:
        QArrayData::deallocate(local_40[0],1,4);
      }
      else if (*(int *)local_40[0] != -1) {
        do {
          iVar5 = *(int *)local_40[0];
          bVar1 = (bool)hasExclusiveAccess(local_40[0]);
        } while (!bVar1);
        *(int *)local_40[0] = iVar5 + -1;
        if (iVar5 + -1 == 0) goto LAB_000386b4;
      }
      DataMemoryBarrier(0xf);
      QMetaTypeId<QDBusVariant>::qt_metatype_id()::metatype_id = iVar2;
    }
LAB_00038364:
    *piVar7 = QMetaTypeId<QDBusVariant>::qt_metatype_id()::metatype_id;
    goto switchD_000381ac_default;
  }
  switch(param_3) {
  case 0:
    addAccent(param_1,(QString *)param_4[1],*(bool *)param_4[2]);
    break;
  case 1:
    attachedTo(param_1,(QString *)param_4[1]);
    break;
  case 2:
    configChanged(param_1,(QDBusVariant *)param_4[1]);
    break;
  case 3:
    keyClicked(param_1,(QString *)param_4[1]);
    break;
  case 4:
    pvVar8 = (void *)param_4[3];
    local_6c = &QListData::shared_null;
    pvVar3 = (void *)param_4[2];
    QVariant::QVariant((QVariant *)local_40,10,(void *)param_4[1],0);
    QList<QVariant>::append((QList<QVariant> *)&local_6c,(QVariant *)local_40);
    QVariant::QVariant(aQStack_50,10,pvVar3,0);
    QList<QVariant>::append((QList<QVariant> *)&local_6c,aQStack_50);
    DataMemoryBarrier(0xf);
    if (QMetaTypeId<QDBusVariant>::qt_metatype_id()::metatype_id == 0) {
      QMetaObject::normalizedType((char *)&local_64);
      iVar2 = QMetaType::registerNormalizedType
                        (&local_64,
                         QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusVariant,true>::Destruct,
                         QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusVariant,true>::Construct,
                         0x10,0x103,0);
      if (*(int *)local_64 == 0) {
LAB_0003861c:
        QArrayData::deallocate(local_64,1,4);
      }
      else if (*(int *)local_64 != -1) {
        do {
          iVar5 = *(int *)local_64;
          bVar1 = (bool)hasExclusiveAccess(local_64);
        } while (!bVar1);
        *(int *)local_64 = iVar5 + -1;
        if (iVar5 + -1 == 0) goto LAB_0003861c;
      }
      DataMemoryBarrier(0xf);
      QMetaTypeId<QDBusVariant>::qt_metatype_id()::metatype_id = iVar2;
    }
    QVariant::QVariant(aQStack_60,QMetaTypeId<QDBusVariant>::qt_metatype_id()::metatype_id,pvVar8,0)
    ;
    QList<QVariant>::append((QList<QVariant> *)&local_6c,aQStack_60);
    QVariant::~QVariant(aQStack_60);
    QVariant::~QVariant(aQStack_50);
    QVariant::~QVariant((QVariant *)local_40);
    local_40[0] = (QArrayData *)QString::fromLatin1_helper("attach",6);
    QDBusAbstractInterface::callWithArgumentList
              (aQStack_68,param_1,0,(QVariant *)local_40,(QList<QVariant> *)&local_6c);
    QDBusMessage::~QDBusMessage(aQStack_68);
    if (*(int *)local_40[0] == 0) {
LAB_000385b8:
      QArrayData::deallocate(local_40[0],2,4);
    }
    else if (*(int *)local_40[0] != -1) {
      do {
        iVar2 = *(int *)local_40[0];
        bVar1 = (bool)hasExclusiveAccess(local_40[0]);
      } while (!bVar1);
      *(int *)local_40[0] = iVar2 + -1;
      if (iVar2 + -1 == 0) goto LAB_000385b8;
    }
    QList<QVariant>::~QList((QList<QVariant> *)&local_6c);
    break;
  case 5:
    local_64 = (QArrayData *)&QListData::shared_null;
    pvVar3 = (void *)param_4[2];
    QVariant::QVariant((QVariant *)local_40,10,(void *)param_4[1],0);
    QList<QVariant>::append((QList<QVariant> *)&local_64,(QVariant *)local_40);
    QVariant::QVariant(aQStack_50,10,pvVar3,0);
    QList<QVariant>::append((QList<QVariant> *)&local_64,aQStack_50);
    QVariant::~QVariant(aQStack_50);
    QVariant::~QVariant((QVariant *)local_40);
    local_40[0] = (QArrayData *)QString::fromLatin1_helper("detach",6);
    QDBusAbstractInterface::callWithArgumentList
              (aQStack_60,param_1,0,(QVariant *)local_40,(QList<QVariant> *)&local_64);
    goto LAB_00038270;
  case 6:
    local_64 = (QArrayData *)&QListData::shared_null;
    pvVar3 = (void *)param_4[2];
    QVariant::QVariant((QVariant *)local_40,10,(void *)param_4[1],0);
    QList<QVariant>::append((QList<QVariant> *)&local_64,(QVariant *)local_40);
    QVariant::QVariant(aQStack_50,0xb,pvVar3,0);
    QList<QVariant>::append((QList<QVariant> *)&local_64,aQStack_50);
    QVariant::~QVariant(aQStack_50);
    QVariant::~QVariant((QVariant *)local_40);
    local_40[0] = (QArrayData *)QString::fromLatin1_helper("updateCustomPredictionList",0x1a);
    QDBusAbstractInterface::callWithArgumentList
              (aQStack_60,param_1,0,(QVariant *)local_40,(QList<QVariant> *)&local_64);
LAB_00038270:
    QDBusMessage::~QDBusMessage((QDBusMessage *)aQStack_60);
    if (*(int *)local_40[0] == 0) {
LAB_00038288:
      QArrayData::deallocate(local_40[0],2,4);
    }
    else if (*(int *)local_40[0] != -1) {
      do {
        iVar2 = *(int *)local_40[0];
        bVar1 = (bool)hasExclusiveAccess(local_40[0]);
      } while (!bVar1);
      *(int *)local_40[0] = iVar2 + -1;
      if (iVar2 + -1 == 0) goto LAB_00038288;
    }
    QList<QVariant>::~QList((QList<QVariant> *)&local_64);
  }
switchD_000381ac_default:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 00038908 size=160

/* KeyboardIPCProxy::qt_metacast(char const*) */

void __thiscall KeyboardIPCProxy::qt_metacast(KeyboardIPCProxy *this,char *param_1)

{
  int iVar1;
  KeyboardIPCProxy *pKVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (KeyboardIPCProxy *)0x0;
  }
  else {
    pKVar2 = (KeyboardIPCProxy *)strcmp(param_1,"KeyboardIPCProxy");
    if (pKVar2 != (KeyboardIPCProxy *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QDBusAbstractInterface::qt_metacast((char *)this);
        return;
      }
      goto LAB_00038998;
    }
  }
  pKVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00038998:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pKVar2);
}



//==== qt_metacall @ 000389a8 size=148

/* KeyboardIPCProxy::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
KeyboardIPCProxy::qt_metacall
          (KeyboardIPCProxy *this,int param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QDBusAbstractInterface::qt_metacall();
  if ((-1 < iVar2) && ((param_2 == 0 || (param_2 == 0xc)))) {
    if (iVar2 < 7) {
      qt_static_metacall(this,param_2,iVar2,param_4);
    }
    iVar2 = iVar2 + -7;
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~QList @ 00038a44 size=220

/* QList<QVariant>::~QList() */

void __thiscall QList<QVariant>::~QList(QList<QVariant> *this)

{
  bool bVar1;
  int iVar2;
  QVariant *this_00;
  Data *pDVar3;
  Data *pDVar4;
  int iVar5;
  
  iVar2 = __stack_chk_guard;
  pDVar3 = *(Data **)this;
  if (*(int *)pDVar3 != 0) {
    if (*(int *)pDVar3 == -1) goto LAB_00038ad4;
    do {
      iVar5 = *(int *)pDVar3;
      bVar1 = (bool)hasExclusiveAccess(pDVar3);
    } while (!bVar1);
    *(int *)pDVar3 = iVar5 + -1;
    if (iVar5 + -1 != 0) goto LAB_00038ad4;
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
LAB_00038ad4:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== detach_helper_grow @ 00038b28 size=452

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
  
  local_2c = __stack_chk_guard;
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
    if (*(int *)pDVar2 == -1) goto LAB_00038c8c;
    do {
      iVar11 = *(int *)pDVar2;
      bVar1 = (bool)hasExclusiveAccess(pDVar2);
    } while (!bVar1);
    *(int *)pDVar2 = iVar11 + -1;
    if (iVar11 + -1 != 0) goto LAB_00038c8c;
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
LAB_00038c8c:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(*(int *)this + (*(int *)(*(int *)this + 8) + 4) * 4 + local_34[0] * 4);
  }
  return;
}



//==== append @ 00038e28 size=156

/* QList<QVariant>::append(QVariant const&) */

void __thiscall QList<QVariant>::append(QList<QVariant> *this,QVariant *param_1)

{
  int iVar1;
  undefined4 *puVar2;
  QVariant *this_00;
  
  iVar1 = __stack_chk_guard;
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
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== metaObject @ 00038f34 size=112

/* WARNING: Removing unreachable block (ram,0x00038fa0) */
/* SpeechHapticInteractionPriv::metaObject() const */

void __thiscall SpeechHapticInteractionPriv::metaObject(SpeechHapticInteractionPriv *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== sgnCloseScreen @ 00038fb0 size=112

/* SpeechHapticInteractionPriv::sgnCloseScreen(UiKitSpeechTypes::HMIDomain,
   UiKitSpeechTypes::ScreenTypes) */

void __thiscall
SpeechHapticInteractionPriv::sgnCloseScreen
          (SpeechHapticInteractionPriv *this,undefined4 param_2,undefined4 param_3)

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
  local_14 = __stack_chk_guard;
  local_28 = param_3;
  local_24 = param_2;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,&local_20);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_static_metacall @ 0003902c size=280

/* WARNING: Removing unreachable block (ram,0x0003393c) */
/* SpeechHapticInteractionPriv::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void SpeechHapticInteractionPriv::qt_static_metacall
               (QObject *param_1,int param_2,int param_3,undefined4 *param_4)

{
  int iVar1;
  undefined4 *puVar2;
  Connection aCStack_40 [4];
  code *pcStack_3c;
  undefined4 uStack_38;
  code *pcStack_34;
  undefined4 uStack_30;
  int iStack_2c;
  undefined4 uStack_28;
  undefined4 uStack_24;
  void *pvStack_20;
  
  iVar1 = __stack_chk_guard;
  if (param_2 != 0) {
    if (param_2 == 10) {
      if ((*(code **)param_4[1] == sgnCloseScreen) && (((undefined4 *)param_4[1])[1] == 0)) {
        *(undefined4 *)*param_4 = 0;
      }
    }
LAB_0003906c:
    if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
      __stack_chk_fail();
    }
    return;
  }
  if (param_3 == 1) {
    iStack_2c = __stack_chk_guard;
    GenericServiceClient::getInterface();
    iVar1 = QMetaObject::cast((QObject *)&hmi::speech::IQtSpcListHapticInteraction::staticMetaObject
                             );
    *(int *)(param_1 + 0x14) = iVar1;
    if (iVar1 != 0) {
      pcStack_3c = hmi::speech::IQtSpcListHapticInteraction::sgnCloseScreen;
      uStack_38 = 0;
      pcStack_34 = sltCloseScreen;
      uStack_30 = 0;
      puVar2 = operator_new(0x10);
      *puVar2 = 1;
      puVar2[1] = QtPrivate::
                  QSlotObject<void(SpeechHapticInteractionPriv::*)(hmi::speech::HMIDomain_const&,hmi::speech::screenTypes_const&),QtPrivate::List<hmi::speech::HMIDomain_const&,hmi::speech::screenTypes_const&>,void>
                  ::impl;
      puVar2[2] = pcStack_34;
      puVar2[3] = uStack_30;
      QObject::connectImpl
                (aCStack_40,iVar1,&pcStack_3c,param_1,&pcStack_34,puVar2,0,0,
                 &hmi::speech::IQtSpcListHapticInteraction::staticMetaObject);
      QMetaObject::Connection::~Connection(aCStack_40);
    }
    if (iStack_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
      __stack_chk_fail();
    }
    return;
  }
  if (param_3 == 2) {
    uStack_24 = *(undefined4 *)param_4[1];
    uStack_28 = *(undefined4 *)param_4[2];
  }
  else {
    if (param_3 != 0) goto LAB_0003906c;
    uStack_24 = *(undefined4 *)param_4[1];
    uStack_28 = *(undefined4 *)param_4[2];
  }
  pvStack_20 = (void *)0x0;
  QMetaObject::activate(param_1,(QMetaObject *)&staticMetaObject,0,&pvStack_20);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 0003912c size=148

/* SpeechHapticInteractionPriv::qt_metacast(char const*) */

void __thiscall
SpeechHapticInteractionPriv::qt_metacast(SpeechHapticInteractionPriv *this,char *param_1)

{
  int iVar1;
  SpeechHapticInteractionPriv *pSVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (SpeechHapticInteractionPriv *)0x0;
  }
  else {
    pSVar2 = (SpeechHapticInteractionPriv *)strcmp(param_1,"SpeechHapticInteractionPriv");
    if (pSVar2 != (SpeechHapticInteractionPriv *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_000391bc;
    }
  }
  pSVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_000391bc:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pSVar2);
}



//==== qt_metacall @ 000391cc size=160

/* SpeechHapticInteractionPriv::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
SpeechHapticInteractionPriv::qt_metacall
          (SpeechHapticInteractionPriv *this,int param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  int iVar2;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    if (param_2 == 0) {
      if (iVar2 < 3) {
        qt_static_metacall(this,0,iVar2,param_4);
      }
    }
    else {
      if (param_2 != 0xc) goto LAB_00039218;
      if (iVar2 < 3) {
        *(undefined4 *)*param_4 = 0xffffffff;
      }
    }
    iVar2 = iVar2 + -3;
  }
LAB_00039218:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== metaObject @ 00039274 size=124

/* WARNING: Removing unreachable block (ram,0x000392e0) */
/* LanguageConstants::metaObject() const */

void __thiscall LanguageConstants::metaObject(LanguageConstants *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== northChanged @ 000392f0 size=80

/* WARNING: Removing unreachable block (ram,0x0003933c) */
/* LanguageConstants::northChanged() */

void __thiscall LanguageConstants::northChanged(LanguageConstants *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,(void **)0x0);
  return;
}



//==== southChanged @ 0003934c size=80

/* WARNING: Removing unreachable block (ram,0x00039398) */
/* LanguageConstants::southChanged() */

void __thiscall LanguageConstants::southChanged(LanguageConstants *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,1,(void **)0x0);
  return;
}



//==== eastChanged @ 000393a8 size=80

/* WARNING: Removing unreachable block (ram,0x000393f4) */
/* LanguageConstants::eastChanged() */

void __thiscall LanguageConstants::eastChanged(LanguageConstants *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,2,(void **)0x0);
  return;
}



//==== westChanged @ 00039404 size=80

/* WARNING: Removing unreachable block (ram,0x00039450) */
/* LanguageConstants::westChanged() */

void __thiscall LanguageConstants::westChanged(LanguageConstants *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,3,(void **)0x0);
  return;
}



//==== qt_static_metacall @ 00039460 size=740

/* LanguageConstants::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void LanguageConstants::qt_static_metacall
               (LanguageConstants *param_1,int param_2,int param_3,undefined4 *param_4)

{
  bool bVar1;
  QArrayData *pQVar2;
  int iVar3;
  code *pcVar4;
  int iVar5;
  undefined4 *puVar6;
  int *piVar7;
  QArrayData *local_28;
  int local_24;
  
  local_24 = __stack_chk_guard;
  if (param_2 == 0) {
    switch(param_3) {
    case 0:
      northChanged(param_1);
      break;
    case 1:
      southChanged(param_1);
      break;
    case 2:
      eastChanged(param_1);
      break;
    case 3:
      westChanged(param_1);
      break;
    case 4:
      languageChanged(param_1,(LanguageDescriptor *)param_4[1]);
    }
    goto switchD_0003948c_default;
  }
  if (param_2 != 0xc) {
    if (param_2 == 10) {
      puVar6 = (undefined4 *)param_4[1];
      param_4 = (undefined4 *)*param_4;
      if (((code *)*puVar6 == northChanged) && (puVar6[1] == 0)) {
        *param_4 = 0;
      }
      pcVar4 = (code *)*puVar6;
      if (pcVar4 == southChanged) {
        if (puVar6[1] != 0) goto switchD_0003948c_default;
        *param_4 = 1;
        pcVar4 = (code *)*puVar6;
      }
      if (pcVar4 == eastChanged) {
        if (puVar6[1] != 0) goto switchD_0003948c_default;
        *param_4 = 2;
        pcVar4 = (code *)*puVar6;
      }
      if ((pcVar4 == westChanged) && (puVar6[1] == 0)) {
        *param_4 = 3;
      }
    }
    else if (param_2 == 1) {
      param_4 = (undefined4 *)*param_4;
      switch(param_3) {
      case 0:
        north();
        break;
      case 1:
        south();
        break;
      case 2:
        east();
        break;
      case 3:
        west();
        break;
      default:
        goto switchD_0003948c_default;
      }
      pQVar2 = (QArrayData *)*param_4;
      iVar3 = *(int *)pQVar2;
      *param_4 = local_28;
      local_28 = pQVar2;
      if (iVar3 != 0) {
        if (iVar3 == -1) goto switchD_0003948c_default;
        do {
          iVar3 = *(int *)pQVar2;
          bVar1 = (bool)hasExclusiveAccess(pQVar2);
        } while (!bVar1);
        *(int *)pQVar2 = iVar3 + -1;
        if (iVar3 + -1 != 0) goto switchD_0003948c_default;
      }
      QArrayData::deallocate(pQVar2,2,4);
    }
    goto switchD_0003948c_default;
  }
  if ((param_3 != 4) || (*(int *)param_4[1] != 0)) {
    *(undefined4 *)*param_4 = 0xffffffff;
    goto switchD_0003948c_default;
  }
  piVar7 = (int *)*param_4;
  DataMemoryBarrier(0xf);
  if (QMetaTypeId<Internationalization::LanguageDescriptor>::qt_metatype_id()::metatype_id == 0) {
    QMetaObject::normalizedType((char *)&local_28);
    iVar3 = QMetaType::registerNormalizedType
                      (&local_28,
                       QtMetaTypePrivate::
                       QMetaTypeFunctionHelper<Internationalization::LanguageDescriptor,true>::
                       Destruct,QtMetaTypePrivate::
                                QMetaTypeFunctionHelper<Internationalization::LanguageDescriptor,true>
                                ::Construct,8,0x103,0);
    if (*(int *)local_28 == 0) {
LAB_000396fc:
      QArrayData::deallocate(local_28,1,4);
    }
    else if (*(int *)local_28 != -1) {
      do {
        iVar5 = *(int *)local_28;
        bVar1 = (bool)hasExclusiveAccess(local_28);
      } while (!bVar1);
      *(int *)local_28 = iVar5 + -1;
      if (iVar5 + -1 == 0) goto LAB_000396fc;
    }
    DataMemoryBarrier(0xf);
    QMetaTypeId<Internationalization::LanguageDescriptor>::qt_metatype_id()::metatype_id = iVar3;
  }
  *piVar7 = QMetaTypeId<Internationalization::LanguageDescriptor>::qt_metatype_id()::metatype_id;
switchD_0003948c_default:
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 000397b8 size=148

/* LanguageConstants::qt_metacast(char const*) */

void __thiscall LanguageConstants::qt_metacast(LanguageConstants *this,char *param_1)

{
  int iVar1;
  LanguageConstants *pLVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (LanguageConstants *)0x0;
  }
  else {
    pLVar2 = (LanguageConstants *)strcmp(param_1,"LanguageConstants");
    if (pLVar2 != (LanguageConstants *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_00039848;
    }
  }
  pLVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_00039848:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pLVar2);
}



//==== qt_metacall @ 00039858 size=232

/* LanguageConstants::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
LanguageConstants::qt_metacall
          (LanguageConstants *this,uint param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    if ((param_2 == 0) || (param_2 == 0xc)) {
      if (iVar2 < 5) {
        qt_static_metacall(this,param_2,iVar2,param_4);
      }
      iVar2 = iVar2 + -5;
    }
    else {
      bVar3 = 10 < param_2;
      if (param_2 != 0xb) {
        bVar3 = 1 < param_2 - 1;
      }
      if (!bVar3 || (param_2 == 0xb || param_2 - 1 == 2)) {
        qt_static_metacall(this,param_2,iVar2,param_4);
        iVar2 = iVar2 + -4;
      }
      else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
              ((param_2 == 7 || (param_2 == 8)))) {
        iVar2 = iVar2 + -4;
      }
    }
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== Construct @ 00039948 size=188

/* QtMetaTypePrivate::QMetaTypeFunctionHelper<Internationalization::LanguageDescriptor,
   true>::Construct(void*, void const*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<Internationalization::LanguageDescriptor,true>::
     Construct(void *param_1,void *param_2)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  int *piVar4;
  
  iVar2 = __stack_chk_guard;
  if (param_2 == (void *)0x0) {
    if (param_1 != (void *)0x0) {
      Internationalization::LanguageDescriptor::LanguageDescriptor(param_1);
    }
  }
  else if (param_1 != (void *)0x0) {
    piVar4 = *(int **)param_2;
    iVar3 = *piVar4;
    *(int **)param_1 = piVar4;
    if (1 < iVar3 + 1U) {
      do {
        bVar1 = (bool)hasExclusiveAccess(piVar4);
      } while (!bVar1);
      *piVar4 = *piVar4 + 1;
    }
    piVar4 = *(int **)((int)param_2 + 4);
    iVar3 = *piVar4;
    *(int **)((int)param_1 + 4) = piVar4;
    if (1 < iVar3 + 1U) {
      do {
        bVar1 = (bool)hasExclusiveAccess(piVar4);
      } while (!bVar1);
      *piVar4 = *piVar4 + 1;
    }
  }
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== Destruct @ 00039a0c size=232

/* QtMetaTypePrivate::QMetaTypeFunctionHelper<Internationalization::LanguageDescriptor,
   true>::Destruct(void*) */

void QtMetaTypePrivate::QMetaTypeFunctionHelper<Internationalization::LanguageDescriptor,true>::
     Destruct(void *param_1)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)((int)param_1 + 4);
  if (*(int *)pQVar3 == 0) {
LAB_00039a40:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)((int)param_1 + 4);
      goto LAB_00039a40;
    }
  }
  pQVar3 = *(QArrayData **)param_1;
  if (*(int *)pQVar3 == 0) {
LAB_00039a5c:
    if (iVar2 == __stack_chk_guard) {
      QArrayData::deallocate(pQVar3,2,4);
      return;
    }
  }
  else {
    if (*(int *)pQVar3 != -1) {
      do {
        iVar4 = *(int *)pQVar3;
        bVar1 = (bool)hasExclusiveAccess(pQVar3);
      } while (!bVar1);
      *(int *)pQVar3 = iVar4 + -1;
      if (iVar4 + -1 == 0) {
        pQVar3 = *(QArrayData **)param_1;
        goto LAB_00039a5c;
      }
    }
    if (iVar2 == __stack_chk_guard) {
      return;
    }
  }
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail();
}



//==== ~LanguageConstants @ 00039afc size=380

/* LanguageConstants::~LanguageConstants() */

void __thiscall LanguageConstants::~LanguageConstants(LanguageConstants *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 0x14);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_0004a408;
  if (iVar4 == 0) {
LAB_00039b40:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (iVar4 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x14);
      goto LAB_00039b40;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x10);
  if (*(int *)pQVar3 == 0) {
LAB_00039b5c:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x10);
      goto LAB_00039b5c;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0xc);
  if (*(int *)pQVar3 == 0) {
LAB_00039b78:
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
      goto LAB_00039b78;
    }
  }
  pQVar3 = *(QArrayData **)(this + 8);
  if (*(int *)pQVar3 != 0) {
    if (*(int *)pQVar3 == -1) goto LAB_00039ba0;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00039ba0;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00039ba0:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~LanguageConstants @ 00039c84 size=388

/* LanguageConstants::~LanguageConstants() */

void __thiscall LanguageConstants::~LanguageConstants(LanguageConstants *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 0x14);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_0004a408;
  if (iVar4 == 0) {
LAB_00039cc8:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (iVar4 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x14);
      goto LAB_00039cc8;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0x10);
  if (*(int *)pQVar3 == 0) {
LAB_00039ce4:
    QArrayData::deallocate(pQVar3,2,4);
  }
  else if (*(int *)pQVar3 != -1) {
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 == 0) {
      pQVar3 = *(QArrayData **)(this + 0x10);
      goto LAB_00039ce4;
    }
  }
  pQVar3 = *(QArrayData **)(this + 0xc);
  if (*(int *)pQVar3 == 0) {
LAB_00039d00:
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
      goto LAB_00039d00;
    }
  }
  pQVar3 = *(QArrayData **)(this + 8);
  if (*(int *)pQVar3 != 0) {
    if (*(int *)pQVar3 == -1) goto LAB_00039d28;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_00039d28;
    pQVar3 = *(QArrayData **)(this + 8);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_00039d28:
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== qt_metatype_id @ 00039e14 size=240

/* QMetaTypeId<Internationalization::LanguageDescriptor>::qt_metatype_id() */

void QMetaTypeId<Internationalization::LanguageDescriptor>::qt_metatype_id(void)

{
  bool bVar1;
  int iVar2;
  int iVar3;
  QArrayData *local_20;
  int local_1c;
  
  local_1c = __stack_chk_guard;
  DataMemoryBarrier(0xf);
  if (qt_metatype_id()::metatype_id != 0) goto LAB_00039e50;
  QMetaObject::normalizedType((char *)&local_20);
  iVar2 = QMetaType::registerNormalizedType
                    (&local_20,
                     QtMetaTypePrivate::
                     QMetaTypeFunctionHelper<Internationalization::LanguageDescriptor,true>::
                     Destruct,QtMetaTypePrivate::
                              QMetaTypeFunctionHelper<Internationalization::LanguageDescriptor,true>
                              ::Construct,8,0x103,0);
  if (*(int *)local_20 == 0) {
LAB_00039ef0:
    QArrayData::deallocate(local_20,1,4);
  }
  else if (*(int *)local_20 != -1) {
    do {
      iVar3 = *(int *)local_20;
      bVar1 = (bool)hasExclusiveAccess(local_20);
    } while (!bVar1);
    *(int *)local_20 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_00039ef0;
  }
  DataMemoryBarrier(0xf);
  qt_metatype_id()::metatype_id = iVar2;
LAB_00039e50:
  if (local_1c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== _fini @ 00039f68 size=8

void _fini(void)

{
  return;
}



