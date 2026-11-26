//==== sltLUCEnable @ 37761890 size=196

/* HMIMaster::sltLUCEnable() */

void __thiscall HMIMaster::sltLUCEnable(HMIMaster *this)

{
  QDebug aQStack_2c [4];
  undefined4 local_28;
  undefined4 local_24;
  undefined4 local_20;
  undefined4 local_1c;
  char *local_18;
  int local_14;
  
  local_28 = 2;
  local_14 = __stack_chk_guard;
  local_18 = "default";
  local_24 = 0;
  local_20 = 0;
  local_1c = 0;
  QMessageLogger::debug();
  QDebug::operator<<(aQStack_2c,"void HMIMaster::sltLUCEnable()");
  QDebug::~QDebug(aQStack_2c);
  if ((this[0x4d1] != (HMIMaster)0x0) && (this[0x4d1] = (HMIMaster)0x0, -1 < *(int *)(this + 0x4c0))
     ) {
    QTimer::stop();
    startLUCApp(this);
  }
  if (local_14 != __stack_chk_guard) {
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



//==== notifyShowMainScreen @ 37787fe0 size=348

/* ClientBroker::notifyShowMainScreen(QString, unsigned int) */

void __thiscall ClientBroker::notifyShowMainScreen(ClientBroker *this,int *param_2,uint param_3)

{
  bool bVar1;
  QDebug *pQVar2;
  QDebug aQStack_3c [4];
  int *local_38;
  undefined4 local_34;
  undefined4 local_30;
  undefined4 local_2c;
  char *local_28;
  int local_24;
  
  local_24 = __stack_chk_guard;
  local_28 = "default";
  local_38 = (int *)0x2;
  local_34 = 0;
  local_30 = 0;
  local_2c = 0;
  QMessageLogger::debug();
  pQVar2 = (QDebug *)
           QDebug::operator<<(aQStack_3c,"[ClientBroker::notifyShowMainScreenApplication(");
  QDebug::putString(pQVar2,*param_2 + *(int *)(*param_2 + 0xc));
  if ((*(QTextStream **)pQVar2)[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(*(QTextStream **)pQVar2,' ');
  }
  pQVar2 = (QDebug *)QDebug::operator<<(pQVar2,", ");
  QTextStream::operator<<(*(QTextStream **)pQVar2,param_3);
  if ((*(QTextStream **)pQVar2)[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(*(QTextStream **)pQVar2,' ');
  }
  QDebug::operator<<(pQVar2,")]");
  QDebug::~QDebug(aQStack_3c);
  local_38 = (int *)*param_2;
  if (1 < *local_38 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(local_38);
    } while (!bVar1);
    *local_38 = *local_38 + 1;
  }
  sgnShowMainScreen(this,(QString *)&local_38,param_3);
  QString::~QString((QString *)&local_38);
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sltLUCEnable @ 377886a8 size=80

/* WARNING: Removing unreachable block (ram,0x377886e8) */
/* ClientBroker::sltLUCEnable() */

void __thiscall ClientBroker::sltLUCEnable(ClientBroker *this)

{
  HMIMaster *this_00;
  QDebug aQStack_2c [4];
  undefined4 uStack_28;
  undefined4 uStack_24;
  undefined4 uStack_20;
  undefined4 uStack_1c;
  char *pcStack_18;
  int iStack_14;
  
  this_00 = *(HMIMaster **)(this + 0xc);
  uStack_28 = 2;
  iStack_14 = __stack_chk_guard;
  pcStack_18 = "default";
  uStack_24 = 0;
  uStack_20 = 0;
  uStack_1c = 0;
  QMessageLogger::debug();
  QDebug::operator<<(aQStack_2c,"void HMIMaster::sltLUCEnable()");
  QDebug::~QDebug(aQStack_2c);
  if ((this_00[0x4d1] != (HMIMaster)0x0) &&
     (this_00[0x4d1] = (HMIMaster)0x0, -1 < *(int *)(this_00 + 0x4c0))) {
    QTimer::stop();
    HMIMaster::startLUCApp(this_00);
  }
  if (iStack_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sltAlive @ 3778be9c size=852

/* ClientBroker::sltAlive(QDBusVariant, QString) */

void __thiscall ClientBroker::sltAlive(ClientBroker *this,QVariant *param_2,int *param_3)

{
  bool bVar1;
  int iVar2;
  QDebug *pQVar3;
  int iVar4;
  HMIMaster *pHVar5;
  QString aQStack_54 [4];
  int *local_50;
  QDebug aQStack_4c [4];
  QString aQStack_48 [4];
  QDebug aQStack_44 [4];
  int *local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  QVariant::QVariant((QVariant *)&local_40,param_2);
  ClientIdentification::ClientId::ClientId(aQStack_54,(QVariant *)&local_40);
  QVariant::~QVariant((QVariant *)&local_40);
  iVar2 = QMap<ClientIdentification::ClientId,BrokerDescriptor>::operator[]
                    ((QMap<ClientIdentification::ClientId,BrokerDescriptor> *)(this + 8),aQStack_54)
  ;
  iVar4 = *(int *)(iVar2 + 0x20);
  iVar2 = QMap<ClientIdentification::ClientId,BrokerDescriptor>::operator[]
                    ((QMap<ClientIdentification::ClientId,BrokerDescriptor> *)(this + 8),aQStack_54)
  ;
  local_50 = *(int **)(iVar2 + 0x14);
  if (1 < *local_50 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(local_50);
    } while (!bVar1);
    *local_50 = *local_50 + 1;
  }
  if (iVar4 - 1U < 2) {
    local_40 = (int *)0x2;
    local_30 = "default";
    local_3c = 0;
    local_38 = 0;
    local_34 = 0;
    QMessageLogger::debug();
    pQVar3 = (QDebug *)QDebug::operator<<(aQStack_4c,"[ClientBroker[");
    QDebug::putString(pQVar3,(int)local_50 + local_50[3]);
    if ((*(QTextStream **)pQVar3)[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(*(QTextStream **)pQVar3,' ');
    }
    pQVar3 = (QDebug *)QDebug::operator<<(pQVar3,"][");
    QTextStream::operator<<(*(QTextStream **)pQVar3,iVar4);
    if ((*(QTextStream **)pQVar3)[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(*(QTextStream **)pQVar3,' ');
    }
    pQVar3 = (QDebug *)QDebug::operator<<(pQVar3,"]::sltAlive(");
    QDebug::putString(pQVar3,*param_3 + *(int *)(*param_3 + 0xc));
    if ((*(QTextStream **)pQVar3)[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(*(QTextStream **)pQVar3,' ');
    }
    QDebug::operator<<(pQVar3,")]");
    QDebug::~QDebug(aQStack_4c);
    pHVar5 = *(HMIMaster **)(this + 0xc);
    ClientIdentification::ClientId::ClientId(aQStack_48,aQStack_54);
    local_40 = (int *)*param_3;
    if (1 < *local_40 + 1U) {
      do {
        bVar1 = (bool)hasExclusiveAccess(local_40);
      } while (!bVar1);
      *local_40 = *local_40 + 1;
    }
    HMIMaster::notifyAlive(pHVar5,aQStack_48,(QVariant *)&local_40);
    QString::~QString((QString *)&local_40);
    QString::~QString(aQStack_48);
  }
  else {
    local_30 = "default";
    local_40 = (int *)&DAT_00000002;
    local_3c = 0;
    local_38 = 0;
    local_34 = 0;
    QMessageLogger::critical();
    pQVar3 = (QDebug *)QDebug::operator<<(aQStack_44,"[ClientBroker[");
    QDebug::putString(pQVar3,(int)local_50 + local_50[3]);
    if ((*(QTextStream **)pQVar3)[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(*(QTextStream **)pQVar3,' ');
    }
    pQVar3 = (QDebug *)QDebug::operator<<(pQVar3,"][");
    QTextStream::operator<<(*(QTextStream **)pQVar3,iVar4);
    if ((*(QTextStream **)pQVar3)[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(*(QTextStream **)pQVar3,' ');
    }
    pQVar3 = (QDebug *)QDebug::operator<<(pQVar3,"]::sltAlive(");
    QDebug::putString(pQVar3,*param_3 + *(int *)(*param_3 + 0xc));
    if ((*(QTextStream **)pQVar3)[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(*(QTextStream **)pQVar3,' ');
    }
    QDebug::operator<<(pQVar3,")]");
    QDebug::~QDebug(aQStack_44);
  }
  QString::~QString((QString *)&local_50);
  QString::~QString(aQStack_54);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== ClientBroker @ 37791714 size=708

/* ClientBroker::ClientBroker(HMIMaster&) */

void __thiscall ClientBroker::ClientBroker(ClientBroker *this,HMIMaster *param_1)

{
  GenericServiceClient *this_00;
  ClientBrokerAdapter *this_01;
  int iVar1;
  undefined4 *puVar2;
  QString *pQVar3;
  QDebug aQStack_5c [4];
  Connection aCStack_58 [4];
  Connection aCStack_54 [4];
  QDebug aQStack_50 [4];
  Connection aCStack_4c [4];
  code *local_48;
  undefined4 local_44;
  code *local_40;
  int local_3c;
  int local_38;
  int local_34;
  char *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  QObject::QObject((QObject *)this,(QObject *)0x0);
  *(undefined ***)this = &PTR_metaObject_377f0768;
  *(HMIMaster **)(this + 0xc) = param_1;
  *(undefined4 **)(this + 8) = &QMapDataBase::shared_null;
  this_00 = operator_new(0xc);
  GenericServiceClient::GenericServiceClient(this_00);
  *(GenericServiceClient **)(this + 0x10) = this_00;
  *(undefined4 *)(this + 0x14) = 0;
  QDBusServiceWatcher::QDBusServiceWatcher((QDBusServiceWatcher *)(this + 0x18),(QObject *)0x0);
  local_30 = "default";
  local_40 = (code *)0x2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  QDebug::operator<<(aQStack_5c,"[ClientBroker] ctor");
  QDebug::~QDebug(aQStack_5c);
  this_01 = operator_new(8);
  ClientBrokerAdapter::ClientBrokerAdapter(this_01,this);
  pQVar3 = *(QString **)(this + 0x10);
  local_48 = (code *)QString::fromAscii_helper("ManagementService",0x11);
  local_40 = (code *)QString::fromAscii_helper
                               ("com.ovip.afw.ManagementService.ManagementServiceInterface",0x39);
  GenericServiceClient::connectToService(pQVar3,(QString *)&local_48,(int)&local_40,1);
  QString::~QString((QString *)&local_40);
  QString::~QString((QString *)&local_48);
  iVar1 = GenericServiceClient::getInterface();
  *(int *)(this + 0x14) = iVar1;
  if (iVar1 == 0) {
    local_30 = "default";
    local_40 = (code *)0x2;
    local_3c = iVar1;
    local_38 = iVar1;
    local_34 = iVar1;
    QMessageLogger::critical();
    QDebug::operator<<(aQStack_50,"[ClientBroker::ctor() mAECManagementInterface is null!]");
    QDebug::~QDebug(aQStack_50);
  }
  else {
    QObject::connect(aCStack_58,iVar1,
                     "2applicationStopped(NApplicationControlService::ApplicationId,NApplicationManagementService::EApplicationManagementServiceErrors)"
                     ,this,
                     "1sltApplicationStopped(NApplicationControlService::ApplicationId, NApplicationManagementService::EApplicationManagementServiceErrors)"
                     ,0);
    QMetaObject::Connection::~Connection(aCStack_58);
    QObject::connect(aCStack_54,*(undefined4 *)(this + 0x14),
                     "2applicationDetailsAvailable(QJsonDocument)",this,
                     "1sltApplicationDetailsAvailable(QJsonDocument)",0);
    QMetaObject::Connection::~Connection(aCStack_54);
  }
  initAppWatcher(this);
  local_48 = QDBusServiceWatcher::serviceUnregistered;
  local_44 = 0;
  local_40 = sltStopWatchedSession;
  local_3c = 0;
  puVar2 = operator_new(0x10);
  *puVar2 = 1;
  puVar2[2] = local_40;
  puVar2[1] = QtPrivate::
              QSlotObject<void(ClientBroker::*)(QString_const&),QtPrivate::List<QString_const&>,void>
              ::impl;
  puVar2[3] = local_3c;
  QObject::connectImpl
            (aCStack_4c,(QDBusServiceWatcher *)(this + 0x18),(QString *)&local_48,this,
             (QString *)&local_40,puVar2,0,0,&QDBusServiceWatcher::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_4c);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~ClientBroker @ 37791a8c size=656

/* ClientBroker::~ClientBroker() */

void __thiscall ClientBroker::~ClientBroker(ClientBroker *this)

{
  bool bVar1;
  undefined4 *puVar2;
  uint uVar3;
  uint *puVar4;
  uint *puVar5;
  QMapNodeBase *pQVar6;
  int iVar7;
  QDebug aQStack_44 [4];
  QArrayData *local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  local_40 = (QArrayData *)&DAT_00000002;
  *(undefined ***)this = &PTR_metaObject_377f0768;
  local_30 = "default";
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  QDebug::operator<<(aQStack_44,"[ClientBroker]::destructor");
  QDebug::~QDebug(aQStack_44);
  puVar4 = *(uint **)(this + 8);
  uVar3 = *puVar4;
  if (1 < uVar3) {
    QMap<ClientIdentification::ClientId,BrokerDescriptor>::detach_helper
              ((QMap<ClientIdentification::ClientId,BrokerDescriptor> *)(this + 8));
    puVar4 = *(uint **)(this + 8);
    uVar3 = *puVar4;
  }
  if (puVar4[3] == 0) {
    puVar5 = puVar4 + 2;
  }
  else {
    puVar5 = (uint *)puVar4[5];
  }
  while( true ) {
    if (1 < uVar3) {
      QMap<ClientIdentification::ClientId,BrokerDescriptor>::detach_helper
                ((QMap<ClientIdentification::ClientId,BrokerDescriptor> *)(this + 8));
      puVar4 = *(uint **)(this + 8);
    }
    if (puVar5 == puVar4 + 2) break;
    local_40 = (QArrayData *)&DAT_00000002;
    local_3c = 0;
    local_38 = 0;
    local_34 = 0;
    local_30 = "default";
    QMessageLogger::debug();
    puVar2 = (undefined4 *)
             QDebug::operator<<(aQStack_44,
                                "[ClientBroker::~ClientBroker] Destroying BrokerDescriptor for client: "
                               );
    QDebug::putString((QChar *)puVar2,puVar5[9] + *(int *)(puVar5[9] + 0xc));
    if (((QTextStream *)*puVar2)[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)*puVar2,' ');
    }
    QDebug::~QDebug(aQStack_44);
    ClientIdentification::ClientId::ClientId(&local_40,(ClientId *)(puVar5 + 3));
    sltStopSession(this,&local_40);
    if (*(int *)local_40 == 0) {
LAB_37791b74:
      QArrayData::deallocate(local_40,2,4);
    }
    else if (*(int *)local_40 != -1) {
      do {
        iVar7 = *(int *)local_40;
        bVar1 = (bool)hasExclusiveAccess(local_40);
      } while (!bVar1);
      *(int *)local_40 = iVar7 + -1;
      if (iVar7 + -1 == 0) goto LAB_37791b74;
    }
    puVar5 = (uint *)QMapNodeBase::nextNode();
    puVar4 = *(uint **)(this + 8);
    uVar3 = *puVar4;
  }
  if (*(int **)(this + 0x10) != (int *)0x0) {
    (**(code **)(**(int **)(this + 0x10) + 0x10))();
  }
  QDBusServiceWatcher::~QDBusServiceWatcher((QDBusServiceWatcher *)(this + 0x18));
  pQVar6 = *(QMapNodeBase **)(this + 8);
  if (*(int *)pQVar6 != 0) {
    if (*(int *)pQVar6 == -1) goto LAB_37791cc4;
    do {
      iVar7 = *(int *)pQVar6;
      bVar1 = (bool)hasExclusiveAccess(pQVar6);
    } while (!bVar1);
    *(int *)pQVar6 = iVar7 + -1;
    if (iVar7 + -1 != 0) goto LAB_37791cc4;
    pQVar6 = *(QMapNodeBase **)(this + 8);
  }
  if (*(QMapNode<ClientIdentification::ClientId,BrokerDescriptor> **)(pQVar6 + 0xc) !=
      (QMapNode<ClientIdentification::ClientId,BrokerDescriptor> *)0x0) {
    QMapNode<ClientIdentification::ClientId,BrokerDescriptor>::destroySubTree
              (*(QMapNode<ClientIdentification::ClientId,BrokerDescriptor> **)(pQVar6 + 0xc));
    QMapDataBase::freeTree(pQVar6,*(int *)(pQVar6 + 0xc));
  }
  QMapDataBase::freeData((QMapDataBase *)pQVar6);
LAB_37791cc4:
  QObject::~QObject((QObject *)this);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~ClientBroker @ 37791d38 size=80

/* ClientBroker::~ClientBroker() */

void __thiscall ClientBroker::~ClientBroker(ClientBroker *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  ~ClientBroker(this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~ClientBrokerAdapter @ 37794718 size=88

/* ClientBrokerAdapter::~ClientBrokerAdapter() */

void __thiscall ClientBrokerAdapter::~ClientBrokerAdapter(ClientBrokerAdapter *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_377f0828;
  QDBusAbstractAdaptor::~QDBusAbstractAdaptor((QDBusAbstractAdaptor *)this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~ClientBrokerAdapter @ 3779477c size=80

/* ClientBrokerAdapter::~ClientBrokerAdapter() */

void __thiscall ClientBrokerAdapter::~ClientBrokerAdapter(ClientBrokerAdapter *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  ~ClientBrokerAdapter(this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ClientBrokerAdapter @ 377947d4 size=100

/* ClientBrokerAdapter::ClientBrokerAdapter(ClientBroker*) */

void __thiscall
ClientBrokerAdapter::ClientBrokerAdapter(ClientBrokerAdapter *this,ClientBroker *param_1)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  QDBusAbstractAdaptor::QDBusAbstractAdaptor((QDBusAbstractAdaptor *)this,(QObject *)param_1);
  *(undefined ***)this = &PTR_metaObject_377f0828;
  QDBusAbstractAdaptor::setAutoRelaySignals(SUB41(this,0));
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== sltAlive @ 37794ab4 size=228

/* ClientBrokerAdapter::sltAlive(QDBusVariant const&, QString const&) */

void __thiscall
ClientBrokerAdapter::sltAlive(ClientBrokerAdapter *this,QDBusVariant *param_1,QString *param_2)

{
  bool bVar1;
  int iVar2;
  ClientBroker *pCVar3;
  QArrayData *local_34;
  QVariant aQStack_30 [20];
  int local_1c;
  
  local_1c = __stack_chk_guard;
  pCVar3 = *(ClientBroker **)(*(int *)(this + 4) + 8);
  QVariant::QVariant(aQStack_30,(QVariant *)param_1);
  local_34 = *(QArrayData **)param_2;
  if (1 < *(int *)local_34 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(local_34);
    } while (!bVar1);
    *(int *)local_34 = *(int *)local_34 + 1;
  }
  ClientBroker::sltAlive(pCVar3,aQStack_30,&local_34);
  if (*(int *)local_34 != 0) {
    if (*(int *)local_34 == -1) goto LAB_37794b48;
    do {
      iVar2 = *(int *)local_34;
      bVar1 = (bool)hasExclusiveAccess(local_34);
    } while (!bVar1);
    *(int *)local_34 = iVar2 + -1;
    if (iVar2 + -1 != 0) goto LAB_37794b48;
  }
  QArrayData::deallocate(local_34,2,4);
LAB_37794b48:
  QVariant::~QVariant(aQStack_30);
  if (local_1c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sltLUCEnable @ 37794da0 size=72

/* WARNING: Removing unreachable block (ram,0x37794de4) */
/* ClientBrokerAdapter::sltLUCEnable() */

void __thiscall ClientBrokerAdapter::sltLUCEnable(ClientBrokerAdapter *this)

{
  ClientBroker::sltLUCEnable(*(ClientBroker **)(*(int *)(this + 4) + 8));
  return;
}



