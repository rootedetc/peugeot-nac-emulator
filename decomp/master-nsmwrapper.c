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



//==== sgnBeginLUCRegistration @ 00018c84 size=80

/* WARNING: Removing unreachable block (ram,0x00018cd0) */
/* WARNING: Globals starting with '_' overlap smaller symbols at the same address */
/* HMILc::sgnBeginLUCRegistration() */

void __thiscall HMILc::sgnBeginLUCRegistration(HMILc *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,2,(void **)0x0);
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



