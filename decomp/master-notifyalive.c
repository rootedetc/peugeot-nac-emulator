//==== onRegistrationDone @ 3775e4d4 size=208

/* HMIMaster::onRegistrationDone(unsigned long long) */

void HMIMaster::onRegistrationDone(ulonglong param_1)

{
  undefined4 *puVar1;
  undefined4 in_r2;
  undefined4 in_r3;
  QDebug aQStack_3c [4];
  undefined4 local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  char *local_28;
  int local_24;
  
  local_24 = __stack_chk_guard;
  local_28 = "default";
  local_38 = 2;
  local_34 = 0;
  local_30 = 0;
  local_2c = 0;
  QMessageLogger::debug();
  puVar1 = (undefined4 *)QDebug::operator<<(aQStack_3c,"HMIMaster::onRegistrationDone");
  QTextStream::operator<<((QTextStream *)*puVar1,CONCAT44(in_r3,in_r2));
  if (((QTextStream *)*puVar1)[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<((QTextStream *)*puVar1,' ');
  }
  QDebug::~QDebug(aQStack_3c);
  sgnHMIMasterRegistred((HMIMaster *)param_1);
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== onValueChanged @ 3776273c size=1296

/* HMIMaster::onValueChanged(CPersistence::CKey&) */

void __thiscall HMIMaster::onValueChanged(HMIMaster *this,CKey *param_1)

{
  bool bVar1;
  QDebug *pQVar2;
  undefined4 *puVar3;
  int iVar4;
  char *pcVar5;
  uint uVar6;
  QArrayData *local_4c;
  int local_48;
  QArrayData *local_44;
  QArrayData *local_40;
  uint local_3c;
  uint local_38;
  uint local_34;
  char *local_30;
  int local_2c;
  
  local_30 = "default";
  local_40 = (QArrayData *)&DAT_00000002;
  local_3c = 0;
  local_2c = __stack_chk_guard;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  pQVar2 = (QDebug *)
           QDebug::operator<<((QDebug *)&local_44,
                              "virtual void HMIMaster::onValueChanged(CPersistence::CKey&)");
  QTextStream::operator<<(*(QTextStream **)pQVar2,(int)DAT_377f2a84);
  if ((*(QTextStream **)pQVar2)[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(*(QTextStream **)pQVar2,' ');
  }
  puVar3 = (undefined4 *)QDebug::operator<<(pQVar2," ");
  QTextStream::operator<<((QTextStream *)*puVar3,(int)DAT_377f2a85);
  if (((QTextStream *)*puVar3)[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<((QTextStream *)*puVar3,' ');
  }
  QDebug::~QDebug((QDebug *)&local_44);
  if (this + 0x128 == (HMIMaster *)param_1) {
    CPersistence::CKey::load(param_1);
  }
  else if (this + 0x170 == (HMIMaster *)param_1) {
    CPersistence::CKey::load(param_1);
  }
  QMap<QString,int>::key((int *)&local_4c,(QString *)&DAT_377f2a8c);
  local_48 = (int)DAT_377f2a84;
  local_44 = (QArrayData *)&QArrayData::shared_null;
  QMap<QString,int>::key((int *)&local_40,(QString *)&DAT_377f2a90);
  iVar4 = operator==((QString *)&local_4c,(QString *)&local_40);
  if ((iVar4 == 0) &&
     ((this + 0x128 == (HMIMaster *)param_1 || (param_1 == (CKey *)(this + 0x170))))) {
    uVar6 = 1;
  }
  else {
    uVar6 = (uint)(param_1 == (CKey *)(this + 0x188));
  }
  if (*(int *)local_40 == 0) {
LAB_377628ec:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar4 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_377628ec;
  }
  if (*(int *)local_44 == 0) {
LAB_37762908:
    QArrayData::deallocate(local_44,2,4);
  }
  else if (*(int *)local_44 != -1) {
    do {
      iVar4 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_37762908;
  }
  if (*(int *)local_4c == 0) {
LAB_37762924:
    QArrayData::deallocate(local_4c,2,4);
  }
  else if (*(int *)local_4c != -1) {
    do {
      iVar4 = *(int *)local_4c;
      bVar1 = (bool)hasExclusiveAccess(local_4c);
    } while (!bVar1);
    *(int *)local_4c = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_37762924;
  }
  if (QArrayData::shared_null == 0) {
LAB_37762940:
    QArrayData::deallocate((QArrayData *)&QArrayData::shared_null,2,4);
  }
  else if (QArrayData::shared_null != -1) {
    do {
      iVar4 = QArrayData::shared_null + -1;
      bVar1 = (bool)hasExclusiveAccess(&QArrayData::shared_null);
    } while (!bVar1);
    QArrayData::shared_null = iVar4;
    if (iVar4 == 0) goto LAB_37762940;
  }
  if (uVar6 == 0) {
    local_30 = "default";
    local_40 = (QArrayData *)0x2;
    local_3c = uVar6;
    local_38 = uVar6;
    local_34 = uVar6;
    QMessageLogger::debug();
    pQVar2 = (QDebug *)
             QDebug::operator<<((QDebug *)&local_44,
                                "virtual void HMIMaster::onValueChanged(CPersistence::CKey&)");
    QDebug::operator<<(pQVar2,"The telecoding key hasn\'t changed.");
  }
  else {
    local_30 = "default";
    local_40 = (QArrayData *)0x2;
    local_3c = 0;
    local_38 = 0;
    local_34 = 0;
    QMessageLogger::debug();
    pQVar2 = (QDebug *)QDebug::operator<<((QDebug *)&local_44,"HMIMaster::onValueChanged(");
    pcVar5 = (char *)CPersistence::CKey::getKeyName();
    pQVar2 = (QDebug *)QDebug::operator<<(pQVar2,pcVar5);
    pQVar2 = (QDebug *)QDebug::operator<<(pQVar2,")");
    pQVar2 = (QDebug *)QDebug::operator<<(pQVar2,"brand key: ");
    QTextStream::operator<<(*(QTextStream **)pQVar2,(int)DAT_377f2a85);
    if ((*(QTextStream **)pQVar2)[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(*(QTextStream **)pQVar2,' ');
    }
    puVar3 = (undefined4 *)QDebug::operator<<(pQVar2," theme key: ");
    QTextStream::operator<<((QTextStream *)*puVar3,(int)DAT_377f2a84);
    if (((QTextStream *)*puVar3)[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)*puVar3,' ');
    }
    QDebug::~QDebug((QDebug *)&local_44);
    iVar4 = system("systemctl start ovip-sys-hmi-uifwklinker.service");
    if (iVar4 == 0) goto LAB_37762a40;
    local_30 = "default";
    local_40 = (QArrayData *)0x2;
    local_3c = 0;
    local_38 = 0;
    local_34 = 0;
    QMessageLogger::warning();
    pQVar2 = (QDebug *)
             QDebug::operator<<((QDebug *)&local_44,
                                "HMIMaster::onValueChanged system call returned ");
    QTextStream::operator<<(*(QTextStream **)pQVar2,iVar4);
    if ((*(QTextStream **)pQVar2)[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(*(QTextStream **)pQVar2,' ');
    }
    QDebug::operator<<(pQVar2,"!");
  }
  QDebug::~QDebug((QDebug *)&local_44);
LAB_37762a40:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== onValueChanged @ 37762d00 size=8

/* non-virtual thunk to HMIMaster::onValueChanged(CPersistence::CKey&) */

void __thiscall HMIMaster::onValueChanged(HMIMaster *this,CKey *param_1)

{
  onValueChanged(this + -0xc,param_1);
  return;
}



//==== notifyAlive @ 37764304 size=928

/* HMIMaster::notifyAlive(ClientIdentification::ClientId, QString) */

void __thiscall HMIMaster::notifyAlive(HMIMaster *this,ClientId *param_2,QString *param_3)

{
  QDebug *pQVar1;
  undefined4 *puVar2;
  int iVar3;
  char *pcVar4;
  uint uVar5;
  Connection aCStack_4c [4];
  code *local_48;
  undefined4 local_44;
  code *local_40;
  uint local_3c;
  uint local_38;
  uint local_34;
  char *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  local_30 = "default";
  local_40 = (code *)&DAT_00000002;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  pQVar1 = (QDebug *)QDebug::operator<<((QDebug *)&local_48,"HMIMaster::notifyAlive(");
  QDebug::putString(pQVar1,*(int *)param_3 + *(int *)(*(int *)param_3 + 0xc));
  if ((*(QTextStream **)pQVar1)[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(*(QTextStream **)pQVar1,' ');
  }
  pQVar1 = (QDebug *)QDebug::operator<<(pQVar1,")");
  pQVar1 = (QDebug *)QDebug::operator<<(pQVar1," hmiApplicationId: ");
  pQVar1 = (QDebug *)ClientIdentification::operator<<(pQVar1,param_2);
  puVar2 = (undefined4 *)QDebug::operator<<(pQVar1,", LUCDelayed = ");
  pcVar4 = "true";
  if (this[0x4d1] == (HMIMaster)0x0) {
    pcVar4 = "false";
  }
  QTextStream::operator<<((QTextStream *)*puVar2,pcVar4);
  if (((QTextStream *)*puVar2)[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<((QTextStream *)*puVar2,' ');
  }
  QDebug::~QDebug((QDebug *)&local_48);
  if ((*(int *)(this + 0x29c) != 0) && (uVar5 = (uint)(byte)this[0x1c9], uVar5 == 0)) {
    iVar3 = QString::indexOf(this + 0x1c0,param_3,0,1);
    if (iVar3 != -1) {
      local_30 = "default";
      local_40 = (code *)0x2;
      local_3c = uVar5;
      local_38 = uVar5;
      local_34 = uVar5;
      QMessageLogger::debug();
      pQVar1 = (QDebug *)
               QDebug::operator<<((QDebug *)&local_48,
                                  "HMIMaster::notifyAlive mRequestedAppId == sswApplicationId");
      QDebug::putString(pQVar1,*(int *)(this + 0x1c0) + *(int *)(*(int *)(this + 0x1c0) + 0xc));
      if ((*(QTextStream **)pQVar1)[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(*(QTextStream **)pQVar1,' ');
      }
      QDebug::operator<<(pQVar1," LUC ");
      QDebug::~QDebug((QDebug *)&local_48);
      QString::operator=((QString *)(this + 0x1c4),param_3);
      local_3c = (uint)(byte)this[0x4d1];
      if (local_3c == 0) {
        local_30 = "default";
        local_40 = (code *)&DAT_00000002;
        local_38 = local_3c;
        local_34 = local_3c;
        QMessageLogger::debug();
        pQVar1 = (QDebug *)
                 QDebug::operator<<((QDebug *)&local_48,
                                    "void HMIMaster::notifyAlive(HMIApplicationId, QString)");
        QDebug::operator<<(pQVar1," start LUC app");
        QDebug::~QDebug((QDebug *)&local_48);
        startLUCApp(this);
      }
      else {
        local_40 = (code *)0x2;
        local_30 = "default";
        local_3c = 0;
        local_38 = 0;
        local_34 = 0;
        QMessageLogger::debug();
        pQVar1 = (QDebug *)
                 QDebug::operator<<((QDebug *)&local_48,
                                    "void HMIMaster::notifyAlive(HMIApplicationId, QString)");
        QDebug::operator<<(pQVar1," LUC delay start");
        QDebug::~QDebug((QDebug *)&local_48);
        local_48 = QTimer::timeout;
        local_44 = 0;
        local_40 = startLUCApp;
        local_3c = 0;
        puVar2 = operator_new(0x10);
        *puVar2 = 1;
        puVar2[2] = local_40;
        puVar2[3] = local_3c;
        puVar2[1] = QtPrivate::QSlotObject<void(HMIMaster::*)(),QtPrivate::List<>,void>::impl;
        QObject::connectImpl
                  (aCStack_4c,this + 0x4b8,(QDebug *)&local_48,this,&local_40,puVar2,0,0,
                   &QTimer::staticMetaObject);
        QMetaObject::Connection::~Connection(aCStack_4c);
        QTimer::setInterval((int)(this + 0x4b8));
        this[0x4cc] = (HMIMaster)((byte)this[0x4cc] | 1);
        QTimer::start();
      }
    }
    if (this[0x4d0] != (HMIMaster)0x0) {
      fallbackLUC(this);
    }
  }
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== writeLastUserContext @ 37765a50 size=612

/* HMIMaster::writeLastUserContext(QString) */

void __thiscall HMIMaster::writeLastUserContext(HMIMaster *this,QString *param_2)

{
  bool bVar1;
  QDebug *pQVar2;
  int iVar3;
  QDebug aQStack_3c [4];
  QArrayData *local_38;
  int local_34;
  int local_30;
  int local_2c;
  char *local_28;
  int local_24;
  
  local_24 = __stack_chk_guard;
  local_34 = CPersistence::CKey::save((QString *)(this + 0x110));
  if (local_34 == 0) {
    local_28 = "default";
    local_38 = (QArrayData *)0x2;
    local_30 = local_34;
    local_2c = local_34;
    QMessageLogger::critical();
    pQVar2 = (QDebug *)
             QDebug::operator<<(aQStack_3c,"HMIMaster::writeLastUserContext mLastAppIdKey.save(");
    QDebug::putString(pQVar2,*(int *)param_2 + *(int *)(*(int *)param_2 + 0xc));
    if ((*(QTextStream **)pQVar2)[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(*(QTextStream **)pQVar2,' ');
    }
    QDebug::operator<<(pQVar2,") failed!");
  }
  else {
    QString::operator=((QString *)(this + 0x1c0),param_2);
    local_34 = CPersistence::CKey::save((bool)((char)this + -8));
    if (local_34 == 0) {
      local_28 = "default";
      local_38 = (QArrayData *)0x2;
      local_30 = local_34;
      local_2c = local_34;
      QMessageLogger::warning();
      QDebug::operator<<(aQStack_3c,
                         "HMIMaster::writeLastUserContext mLastAppIdValidKey.save(true) failed!");
    }
    else {
      local_38 = (QArrayData *)0x2;
      local_28 = "default";
      local_34 = 0;
      local_30 = 0;
      local_2c = 0;
      QMessageLogger::debug();
      pQVar2 = (QDebug *)QDebug::operator<<(aQStack_3c,"HMIMaster::writeLastUserContext(");
      QDebug::putString(pQVar2,*(int *)param_2 + *(int *)(*(int *)param_2 + 0xc));
      if ((*(QTextStream **)pQVar2)[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(*(QTextStream **)pQVar2,' ');
      }
      QDebug::operator<<(pQVar2,")");
    }
  }
  QDebug::~QDebug(aQStack_3c);
  local_38 = *(QArrayData **)param_2;
  if (1 < *(int *)local_38 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = *(int *)local_38 + 1;
  }
  writeLastUnitNameContext(this,&local_38);
  if (*(int *)local_38 != 0) {
    if (*(int *)local_38 == -1) goto LAB_37765c04;
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_37765c04;
  }
  QArrayData::deallocate(local_38,2,4);
LAB_37765c04:
  createRunupCompleteFile();
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== onValueChanged @ 3777a0f4 size=92

/* WARNING: Removing unreachable block (ram,0x3777a14c) */
/* CSensorFwkProxy::onValueChanged(CPersistence::CKey&) */

void __thiscall CSensorFwkProxy::onValueChanged(CSensorFwkProxy *this,CKey *param_1)

{
  if (this + 0x38 == (CSensorFwkProxy *)param_1) {
    setUnitsLanguagePresent(this);
    return;
  }
  return;
}



//==== onValueChanged @ 3777a158 size=8

/* non-virtual thunk to CSensorFwkProxy::onValueChanged(CPersistence::CKey&) */

void __thiscall CSensorFwkProxy::onValueChanged(CSensorFwkProxy *this,CKey *param_1)

{
  onValueChanged(this + -8,param_1);
  return;
}



//==== onValueChanged @ 37785810 size=808

/* AmbianceManager::onValueChanged(CPersistence::CKey&) */

void __thiscall AmbianceManager::onValueChanged(AmbianceManager *this,CKey *param_1)

{
  bool bVar1;
  QTextStream *pQVar2;
  int iVar3;
  char *__s;
  int iVar4;
  QTextStream *local_4c;
  QArrayData *local_48;
  QArrayData *local_44;
  QArrayData *local_40;
  QArrayData *local_3c;
  undefined4 local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  char *local_28;
  int local_24;
  
  local_24 = __stack_chk_guard;
  if (this + 0x1c != (AmbianceManager *)param_1) goto LAB_37785840;
  iVar3 = readCurrentAmbianceId(this);
  local_34 = 0;
  local_38 = 2;
  local_30 = 0;
  local_2c = 0;
  local_28 = "default";
  QMessageLogger::debug();
  pQVar2 = local_4c;
  QString::fromUtf8_helper((char *)&local_48,0x377d4cfc);
  QTextStream::operator<<(pQVar2,(QString *)&local_48);
  if (*(int *)local_48 == 0) {
LAB_377858d0:
    QArrayData::deallocate(local_48,2,4);
  }
  else if (*(int *)local_48 != -1) {
    do {
      iVar4 = *(int *)local_48;
      bVar1 = (bool)hasExclusiveAccess(local_48);
    } while (!bVar1);
    *(int *)local_48 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_377858d0;
  }
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  pQVar2 = local_4c;
  QString::fromUtf8_helper((char *)&local_44,0x377d55a8);
  QTextStream::operator<<(pQVar2,(QString *)&local_44);
  if (*(int *)local_44 == 0) {
LAB_37785920:
    QArrayData::deallocate(local_44,2,4);
  }
  else if (*(int *)local_44 != -1) {
    do {
      iVar4 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_37785920;
  }
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  __s = (char *)CPersistence::CKey::getKeyName();
  pQVar2 = local_4c;
  if (__s != (char *)0x0) {
    strlen(__s);
  }
  QString::fromUtf8_helper((char *)&local_40,(int)__s);
  QTextStream::operator<<(pQVar2,(QString *)&local_40);
  if (*(int *)local_40 == 0) {
LAB_37785984:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar4 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_37785984;
  }
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  pQVar2 = local_4c;
  QString::fromUtf8_helper((char *)&local_3c,0x377d55c4);
  QTextStream::operator<<(pQVar2,(QString *)&local_3c);
  if (*(int *)local_3c == 0) {
LAB_377859d4:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar4 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_377859d4;
  }
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  QTextStream::operator<<(local_4c,iVar3);
  if (local_4c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_4c,' ');
  }
  QDebug::~QDebug((QDebug *)&local_4c);
  if ((char)this[0x19] != iVar3) {
    updateCurrentAmbiance(this,(short)iVar3);
  }
LAB_37785840:
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== onValueChanged @ 37785b84 size=8

/* non-virtual thunk to AmbianceManager::onValueChanged(CPersistence::CKey&) */

void __thiscall AmbianceManager::onValueChanged(AmbianceManager *this,CKey *param_1)

{
  onValueChanged(this + -8,param_1);
  return;
}



//==== onValueChanged @ 37786a00 size=92

/* WARNING: Removing unreachable block (ram,0x37786a58) */
/* InputEvents::SteeringWheelTypeFilter::onValueChanged(CPersistence::CKey&) */

void __thiscall
InputEvents::SteeringWheelTypeFilter::onValueChanged(SteeringWheelTypeFilter *this,CKey *param_1)

{
  if (this + 0xc == (SteeringWheelTypeFilter *)param_1) {
    readBtelCmdType(this);
    return;
  }
  return;
}



//==== onValueChanged @ 37786a64 size=8

/* non-virtual thunk to InputEvents::SteeringWheelTypeFilter::onValueChanged(CPersistence::CKey&) */

void __thiscall
InputEvents::SteeringWheelTypeFilter::onValueChanged(SteeringWheelTypeFilter *this,CKey *param_1)

{
  onValueChanged(this + -4,param_1);
  return;
}



//==== onValueChanged @ 377a0988 size=1076

/* CSettingsManager::onValueChanged(CPersistence::CKey&) */

void __thiscall CSettingsManager::onValueChanged(CSettingsManager *this,CKey *param_1)

{
  bool bVar1;
  QTextStream *pQVar2;
  QArrayData *pQVar3;
  char *pcVar4;
  int iVar5;
  CSettingsManager local_41;
  QTextStream *local_40;
  QArrayData *local_3c;
  QArrayData *local_38;
  QArrayData *local_34;
  undefined4 local_30;
  int local_2c;
  int local_28;
  int local_24;
  char *local_20;
  int local_1c;
  
  local_1c = __stack_chk_guard;
  if (this + 0x48 != (CSettingsManager *)param_1) goto LAB_377a09b8;
  local_2c = CPersistence::CKey::load((bool *)(this + 0x48));
  if (local_2c == 0) {
    local_20 = "default";
    local_30 = 2;
    local_28 = local_2c;
    local_24 = local_2c;
    QMessageLogger::warning();
    pQVar3 = local_3c;
    QString::fromUtf8_helper((char *)&local_38,0x377d72a4);
    QTextStream::operator<<((QTextStream *)pQVar3,(QString *)&local_38);
    if (*(int *)local_38 == 0) {
LAB_377a0c9c:
      QArrayData::deallocate(local_38,2,4);
    }
    else if (*(int *)local_38 != -1) {
      do {
        iVar5 = *(int *)local_38;
        bVar1 = (bool)hasExclusiveAccess(local_38);
      } while (!bVar1);
      *(int *)local_38 = iVar5 + -1;
      if (iVar5 + -1 == 0) goto LAB_377a0c9c;
    }
    if (*(QTextStream *)(local_3c + 0x14) != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)local_3c,' ');
    }
    pQVar3 = local_3c;
    QString::fromUtf8_helper((char *)&local_34,0x377d7358);
    QTextStream::operator<<((QTextStream *)pQVar3,(QString *)&local_34);
    if (*(int *)local_34 == 0) {
LAB_377a0c70:
      QArrayData::deallocate(local_34,2,4);
    }
    else if (*(int *)local_34 != -1) {
      do {
        iVar5 = *(int *)local_34;
        bVar1 = (bool)hasExclusiveAccess(local_34);
      } while (!bVar1);
      *(int *)local_34 = iVar5 + -1;
      if (iVar5 + -1 == 0) goto LAB_377a0c70;
    }
    if (*(QTextStream *)(local_3c + 0x14) != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)local_3c,' ');
    }
    QDebug::~QDebug((QDebug *)&local_3c);
    goto LAB_377a09b8;
  }
  local_20 = "default";
  local_30 = 2;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  QMessageLogger::debug();
  pQVar2 = local_40;
  QString::fromUtf8_helper((char *)&local_3c,0x377d72a4);
  QTextStream::operator<<(pQVar2,(QString *)&local_3c);
  if (*(int *)local_3c == 0) {
LAB_377a0cb0:
    QArrayData::deallocate(local_3c,2,4);
  }
  else if (*(int *)local_3c != -1) {
    do {
      iVar5 = *(int *)local_3c;
      bVar1 = (bool)hasExclusiveAccess(local_3c);
    } while (!bVar1);
    *(int *)local_3c = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_377a0cb0;
  }
  if (local_40[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_40,' ');
  }
  pQVar2 = local_40;
  QString::fromUtf8_helper((char *)&local_38,0x377d7328);
  QTextStream::operator<<(pQVar2,(QString *)&local_38);
  if (*(int *)local_38 == 0) {
LAB_377a0ab4:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar5 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_377a0ab4;
  }
  if (local_40[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_40,' ');
  }
  pcVar4 = "true";
  if (local_41 == (CSettingsManager)0x0) {
    pcVar4 = "false";
  }
  QTextStream::operator<<(local_40,pcVar4);
  if (local_40[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_40,' ');
  }
  pQVar2 = local_40;
  QString::fromUtf8_helper((char *)&local_34,0x377d7348);
  QTextStream::operator<<(pQVar2,(QString *)&local_34);
  if (*(int *)local_34 == 0) {
LAB_377a0b30:
    QArrayData::deallocate(local_34,2,4);
  }
  else if (*(int *)local_34 != -1) {
    do {
      iVar5 = *(int *)local_34;
      bVar1 = (bool)hasExclusiveAccess(local_34);
    } while (!bVar1);
    *(int *)local_34 = iVar5 + -1;
    if (iVar5 + -1 == 0) goto LAB_377a0b30;
  }
  if (local_40[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_40,' ');
  }
  pcVar4 = "true";
  if (this[0x44] == (CSettingsManager)0x0) {
    pcVar4 = "false";
  }
  QTextStream::operator<<(local_40,pcVar4);
  if (local_40[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_40,' ');
  }
  QDebug::~QDebug((QDebug *)&local_40);
  if (this[0x44] != local_41) {
    this[0x44] = local_41;
    SharedMemoryManager::setDateTimeDisp(SUB41(*(undefined4 *)(this + 0x60),0));
  }
LAB_377a09b8:
  if (local_1c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== onValueChanged @ 377a0e34 size=8

/* non-virtual thunk to CSettingsManager::onValueChanged(CPersistence::CKey&) */

void __thiscall CSettingsManager::onValueChanged(CSettingsManager *this,CKey *param_1)

{
  onValueChanged(this + -8,param_1);
  return;
}



//==== onValueChanged @ 377aabdc size=504

/* CUnitsLanguage::SM::onValueChanged(CPersistence::CKey&) */

void __thiscall CUnitsLanguage::SM::onValueChanged(SM *this,CKey *param_1)

{
  bool bVar1;
  QTextStream *pQVar2;
  int iVar3;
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
  if (param_1 == (CKey *)(this + 0x14)) {
    sgn_Ch_DAT_DG_UNITS_LANGUAGE(this);
    goto LAB_377aac24;
  }
  if (param_1 == (CKey *)(this + 0x5c)) {
    get_DAT_DG_LANGUAGE(this);
    uVar4 = LCtoELang();
    set_ORD_Settings_LANGUAGE(this,uVar4);
    goto LAB_377aac24;
  }
  if ((this + 0xbc != (SM *)param_1) ||
     (iVar3 = CPersistence::CKey::load((bool *)(this + 0xbc)), iVar3 != 0)) goto LAB_377aac24;
  local_20 = "default";
  local_30 = 2;
  local_2c = iVar3;
  local_28 = iVar3;
  local_24 = iVar3;
  QMessageLogger::critical();
  pQVar2 = local_3c;
  QString::fromUtf8_helper((char *)&local_38,0x377d78d8);
  QTextStream::operator<<(pQVar2,(QString *)&local_38);
  if (*(int *)local_38 == 0) {
LAB_377aacb8:
    QArrayData::deallocate(local_38,2,4);
  }
  else if (*(int *)local_38 != -1) {
    do {
      iVar3 = *(int *)local_38;
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *(int *)local_38 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_377aacb8;
  }
  if (local_3c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_3c,' ');
  }
  pQVar2 = local_3c;
  QString::fromUtf8_helper((char *)&local_34,0x377d84bc);
  QTextStream::operator<<(pQVar2,(QString *)&local_34);
  if (*(int *)local_34 == 0) {
LAB_377aad08:
    QArrayData::deallocate(local_34,2,4);
  }
  else if (*(int *)local_34 != -1) {
    do {
      iVar3 = *(int *)local_34;
      bVar1 = (bool)hasExclusiveAccess(local_34);
    } while (!bVar1);
    *(int *)local_34 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_377aad08;
  }
  if (local_3c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_3c,' ');
  }
  QDebug::~QDebug((QDebug *)&local_3c);
  this[0x17c] = (SM)0x0;
LAB_377aac24:
  if (local_1c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== onValueChanged @ 377aae0c size=8

/* non-virtual thunk to CUnitsLanguage::SM::onValueChanged(CPersistence::CKey&) */

void __thiscall CUnitsLanguage::SM::onValueChanged(SM *this,CKey *param_1)

{
  onValueChanged(this + -8,param_1);
  return;
}



//==== onValueChanged @ 377b0628 size=104

/* WARNING: Removing unreachable block (ram,0x377b0680) */
/* WARNING: Removing unreachable block (ram,0x377ce460) */
/* CExtTemperature::SM::onValueChanged(CPersistence::CKey&) */

void __thiscall CExtTemperature::SM::onValueChanged(SM *this,CKey *param_1)

{
  if (this + 0x18 == (SM *)param_1) {
    QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,(void **)0x0);
    return;
  }
  return;
}



//==== onValueChanged @ 377b068c size=8

/* non-virtual thunk to CExtTemperature::SM::onValueChanged(CPersistence::CKey&) */

void __thiscall CExtTemperature::SM::onValueChanged(SM *this,CKey *param_1)

{
  onValueChanged(this + -8,param_1);
  return;
}



