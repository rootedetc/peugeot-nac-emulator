//==== startLUCApp @ 3775fbec size=308

/* HMIMaster::startLUCApp() */

void __thiscall HMIMaster::startLUCApp(HMIMaster *this)

{
  bool bVar1;
  undefined4 uVar2;
  ClientBroker *pCVar3;
  int iVar4;
  QDebug aQStack_34 [4];
  QArrayData *local_30;
  undefined4 local_2c;
  undefined4 local_28;
  undefined4 local_24;
  char *local_20;
  int local_1c;
  
  local_20 = "default";
  local_1c = __stack_chk_guard;
  local_2c = 0;
  local_30 = (QArrayData *)0x2;
  local_28 = 0;
  local_24 = 0;
  QMessageLogger::debug();
  QDebug::operator<<(aQStack_34,"void HMIMaster::startLUCApp()");
  QDebug::~QDebug(aQStack_34);
  TokenGenerator::TokenGenerator((TokenGenerator *)aQStack_34);
  local_30 = *(QArrayData **)(this + 0x1c4);
  pCVar3 = *(ClientBroker **)(this + 0x29c);
  if (1 < *(int *)local_30 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(local_30);
    } while (!bVar1);
    *(int *)local_30 = *(int *)local_30 + 1;
  }
  uVar2 = TokenGenerator::generateToken();
  ClientBroker::notifyShowMainScreen(pCVar3,&local_30,uVar2);
  if (*(int *)local_30 != 0) {
    if (*(int *)local_30 == -1) goto LAB_3775fcd0;
    do {
      iVar4 = *(int *)local_30;
      bVar1 = (bool)hasExclusiveAccess(local_30);
    } while (!bVar1);
    *(int *)local_30 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_3775fcd0;
  }
  QArrayData::deallocate(local_30,2,4);
LAB_3775fcd0:
  TokenGenerator::~TokenGenerator((TokenGenerator *)aQStack_34);
  if (local_1c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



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



//==== notifyHMIMasterInitialized @ 37761a08 size=504

/* HMIMaster::notifyHMIMasterInitialized() */

void __thiscall HMIMaster::notifyHMIMasterInitialized(HMIMaster *this)

{
  QDebug *pQVar1;
  undefined4 *puVar2;
  char *pcVar3;
  uint uVar4;
  QDebug aQStack_34 [4];
  undefined4 local_30;
  uint local_2c;
  uint local_28;
  uint local_24;
  char *local_20;
  int local_1c;
  
  local_1c = __stack_chk_guard;
  local_20 = "default";
  local_30 = 2;
  local_2c = 0;
  local_28 = 0;
  local_24 = 0;
  QMessageLogger::debug();
  pQVar1 = (QDebug *)QDebug::operator<<(aQStack_34,"HMIMaster::notifyHMIMasterInitialized:");
  pQVar1 = (QDebug *)QDebug::operator<<(pQVar1,"hmiMasterInitialized =");
  pcVar3 = "true";
  if (this[0xf7] == (HMIMaster)0x0) {
    pcVar3 = "false";
  }
  QTextStream::operator<<(*(QTextStream **)pQVar1,pcVar3);
  if ((*(QTextStream **)pQVar1)[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(*(QTextStream **)pQVar1,' ');
  }
  pQVar1 = (QDebug *)QDebug::operator<<(pQVar1,"userChangeDetected =");
  pcVar3 = "false";
  if (this[0xf5] != (HMIMaster)0x0) {
    pcVar3 = "true";
  }
  QTextStream::operator<<(*(QTextStream **)pQVar1,pcVar3);
  if ((*(QTextStream **)pQVar1)[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(*(QTextStream **)pQVar1,' ');
  }
  puVar2 = (undefined4 *)QDebug::operator<<(pQVar1,"nsmSyncFinished =");
  pcVar3 = "false";
  if (this[0xf6] != (HMIMaster)0x0) {
    pcVar3 = "true";
  }
  QTextStream::operator<<((QTextStream *)*puVar2,pcVar3);
  if (((QTextStream *)*puVar2)[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<((QTextStream *)*puVar2,' ');
  }
  QDebug::~QDebug(aQStack_34);
  uVar4 = (uint)(byte)this[0xf7];
  if (((uVar4 == 0) && (this[0xf5] != (HMIMaster)0x0)) && (this[0xf6] != (HMIMaster)0x0)) {
    local_20 = "default";
    local_30 = 2;
    local_2c = uVar4;
    local_28 = uVar4;
    local_24 = uVar4;
    QMessageLogger::debug();
    QDebug::operator<<(aQStack_34,"emit sgnHMIMasterInitialized");
    QDebug::~QDebug(aQStack_34);
    sgnHMIMasterInitialized(this);
    this[0xf7] = (HMIMaster)0x1;
  }
  if (local_1c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== fallbackLUC @ 37763f74 size=804

/* HMIMaster::fallbackLUC() */

void __thiscall HMIMaster::fallbackLUC(HMIMaster *this)

{
  bool bVar1;
  int *piVar2;
  int iVar3;
  undefined4 uVar4;
  QDebug *pQVar5;
  undefined4 *puVar6;
  uint uVar7;
  int *piVar8;
  ClientBroker *pCVar9;
  uint *puVar10;
  TokenGenerator aTStack_4c [4];
  QDebug aQStack_48 [4];
  int local_44;
  int *local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  local_30 = "default";
  local_40 = (int *)0x2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  QDebug::operator<<((QDebug *)&local_44,"void HMIMaster::fallbackLUC()");
  QDebug::~QDebug((QDebug *)&local_44);
  TokenGenerator::TokenGenerator(aTStack_4c);
  QString::operator=((QString *)(this + 0x1c0),(QString *)&DAT_377f2a94);
  puVar10 = *(uint **)(this + 0xec);
  uVar7 = *puVar10;
  if (1 < uVar7) {
    if ((puVar10[2] & 0x7fffffff) == 0) {
      puVar10 = (uint *)QArrayData::allocate(4,4,0,2);
      uVar7 = *puVar10;
      *(uint **)(this + 0xec) = puVar10;
    }
    else {
      QVector<BrokerDescriptor*>::reallocData(this + 0xec,puVar10[1],puVar10[2] & 0x7fffffff,0);
      puVar10 = *(uint **)(this + 0xec);
      uVar7 = *puVar10;
    }
  }
  piVar8 = (int *)((int)puVar10 + puVar10[3]);
  while( true ) {
    if (1 < uVar7) {
      if ((puVar10[2] & 0x7fffffff) == 0) {
        puVar10 = (uint *)QArrayData::allocate(4,4,0,2);
        *(uint **)(this + 0xec) = puVar10;
      }
      else {
        QVector<BrokerDescriptor*>::reallocData(this + 0xec,puVar10[1],puVar10[2] & 0x7fffffff,0);
        puVar10 = *(uint **)(this + 0xec);
      }
    }
    if (piVar8 == (int *)((int)puVar10 + puVar10[1] * 4 + puVar10[3])) break;
    piVar2 = (int *)*piVar8;
    if ((piVar2 != (int *)0x0) && (*piVar2 != 0 || piVar2[1] != 0)) {
      iVar3 = QString::compare(piVar2 + 3,&DAT_377f2a94,1);
      if (iVar3 == 0) {
        local_40 = *(int **)(this + 0x1c0);
        pCVar9 = *(ClientBroker **)(this + 0x29c);
        if (1 < *local_40 + 1U) {
          do {
            bVar1 = (bool)hasExclusiveAccess(local_40);
          } while (!bVar1);
          *local_40 = *local_40 + 1;
        }
        uVar4 = TokenGenerator::generateToken();
        ClientBroker::notifyShowMainScreen(pCVar9,(QString *)&local_40,uVar4);
        QString::~QString((QString *)&local_40);
        local_30 = "default";
        local_40 = (int *)0x2;
        local_3c = 0;
        local_38 = 0;
        local_34 = 0;
        QMessageLogger::debug();
        pQVar5 = (QDebug *)QDebug::operator<<(aQStack_48,"void HMIMaster::fallbackLUC()");
        puVar6 = (undefined4 *)QDebug::operator<<(pQVar5," mRequestedAppId:");
        QDebug::putString((QChar *)puVar6,
                          *(int *)(this + 0x1c0) + *(int *)(*(int *)(this + 0x1c0) + 0xc));
        if (((QTextStream *)*puVar6)[0x14] != (QTextStream)0x0) {
          QTextStream::operator<<((QTextStream *)*puVar6,' ');
        }
        QDebug::~QDebug(aQStack_48);
        goto LAB_37764170;
      }
      puVar10 = *(uint **)(this + 0xec);
    }
    uVar7 = *puVar10;
    piVar8 = piVar8 + 1;
  }
  local_30 = "default";
  local_40 = (int *)0x2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::critical();
  *(undefined1 *)(local_44 + 0x14) = 0;
  pQVar5 = (QDebug *)QDebug::operator<<((QDebug *)&local_44,"void HMIMaster::fallbackLUC()");
  QDebug::operator<<(pQVar5,": FallbackLUCApplication could not be asked to show!");
  QDebug::~QDebug((QDebug *)&local_44);
  ClientBroker::showInternalPanel(*(ClientBroker **)(this + 0x29c),0);
LAB_37764170:
  TokenGenerator::~TokenGenerator(aTStack_4c);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sltLucTimedOut @ 377648c4 size=556

/* HMIMaster::sltLucTimedOut() */

void __thiscall HMIMaster::sltLucTimedOut(HMIMaster *this)

{
  QDebug *pQVar1;
  int *piVar2;
  undefined4 uVar3;
  int local_3c;
  int local_38;
  int local_34 [5];
  char *local_20;
  int local_1c;
  
  local_1c = __stack_chk_guard;
  local_20 = "default";
  local_34[1] = 2;
  local_34[2] = 0;
  local_34[3] = 0;
  local_34[4] = 0;
  QMessageLogger::debug();
  QDebug::operator<<((QDebug *)local_34,"void HMIMaster::sltLucTimedOut()");
  QDebug::~QDebug((QDebug *)local_34);
  this[0x4d0] = (HMIMaster)0x1;
  CommandManager::setHksEnabled((CommandManager *)(this + 0x2a4),true);
  uifwk::zones::ZoneMonitor::snapshot();
  local_34[2] = uifwk::zones::ZoneMonitor::isShown(this + 0x10,0);
  if ((local_34[2] == 0) && (*(int *)(this + 0x29c) != 0)) {
    local_20 = "default";
    local_34[1] = 2;
    local_34[3] = local_34[2];
    local_34[4] = local_34[2];
    QMessageLogger::debug();
    pQVar1 = (QDebug *)QDebug::operator<<((QDebug *)local_34,"void HMIMaster::sltLucTimedOut()");
    QDebug::operator<<(pQVar1,
                       "LUC timed out, enabling HKs and trying to show the FallbackLUCApplication");
    QDebug::~QDebug((QDebug *)local_34);
    fallbackLUC(this);
  }
  else {
    local_20 = "default";
    local_34[1] = 2;
    local_34[2] = 0;
    local_34[3] = 0;
    local_34[4] = 0;
    QMessageLogger::warning();
    *(undefined1 *)(local_34[0] + 0x14) = 0;
    pQVar1 = (QDebug *)QDebug::operator<<((QDebug *)local_34,"void HMIMaster::sltLucTimedOut()");
    QDebug::operator<<(pQVar1,": LUC already shown, no need to do anything");
    QDebug::~QDebug((QDebug *)local_34);
    local_20 = "default";
    local_34[1] = 2;
    local_34[2] = 0;
    local_34[3] = 0;
    local_34[4] = 0;
    QMessageLogger::warning();
    *(undefined1 *)(local_3c + 0x14) = 0;
    pQVar1 = (QDebug *)QDebug::operator<<((QDebug *)&local_3c,"void HMIMaster::sltLucTimedOut()");
    piVar2 = (int *)QDebug::operator<<(pQVar1,": mBroker = ");
    local_38 = *piVar2;
    uVar3 = *(undefined4 *)(this + 0x29c);
    *(int *)(local_38 + 0xc) = *(int *)(local_38 + 0xc) + 1;
    ::operator<<((QDebug *)local_34,(QDebug *)&local_38,uVar3);
    QDebug::~QDebug((QDebug *)local_34);
    QDebug::~QDebug((QDebug *)&local_38);
    QDebug::~QDebug((QDebug *)&local_3c);
  }
  if (local_1c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sltRegisterLUCtoNSC @ 37764b50 size=1892

/* HMIMaster::sltRegisterLUCtoNSC() */

void __thiscall HMIMaster::sltRegisterLUCtoNSC(HMIMaster *this)

{
  QTextStream QVar1;
  QTextStream QVar2;
  bool bVar3;
  int iVar4;
  int *piVar5;
  undefined4 *puVar6;
  QMapNodeBase *pQVar7;
  int iVar8;
  int iVar9;
  QMapNodeBase *pQVar10;
  QMapNodeBase *pQVar11;
  undefined2 uVar12;
  QMapNodeBase **local_7c;
  QDBusConnection aQStack_78 [4];
  undefined4 *local_74;
  QString aQStack_70 [4];
  QMapNodeBase *local_6c;
  int local_68;
  QDebug aQStack_64 [4];
  int local_60;
  QTextStream *local_5c;
  QTextStream *local_58;
  QArrayData *local_54;
  CNodeStartupControllerProxy aCStack_50 [8];
  int local_48;
  int local_44;
  int local_40;
  int local_3c;
  char *local_38;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  iVar4 = getBrokerBySSWApplicationId(CONCAT44(0x16d8,this));
  if (iVar4 == 0) {
    local_38 = "default";
    local_48 = 2;
    local_44 = iVar4;
    local_40 = iVar4;
    local_3c = iVar4;
    QMessageLogger::critical();
    puVar6 = (undefined4 *)
             QDebug::operator<<((QDebug *)aCStack_50,
                                "HMIMaster::sltRegisterLUCtoNSC() no client for ssw app id");
    QDebug::putString((QChar *)puVar6,
                      *(int *)(this + 0x1c0) + *(int *)(*(int *)(this + 0x1c0) + 0xc));
    if (((QTextStream *)*puVar6)[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<((QTextStream *)*puVar6,' ');
    }
    QDebug::~QDebug((QDebug *)aCStack_50);
    goto LAB_3776512c;
  }
  QDBusConnection::systemBus();
  local_54 = (QArrayData *)QString::fromAscii_helper("org.genivi.NodeStartupController1",0x21);
  local_48 = QString::fromAscii_helper
                       ("/org/genivi/NodeStartupController1/NodeStartupController",0x38);
  uVar12 = 0;
  CNodeStartupControllerProxy::CNodeStartupControllerProxy
            (aCStack_50,(QString *)&local_54,(QString *)&local_48,aQStack_78,(QObject *)0x0);
  QString::~QString((QString *)&local_48);
  if (*(int *)local_54 == 0) {
LAB_37764fe4:
    QArrayData::deallocate(local_54,2,4);
  }
  else if (*(int *)local_54 != -1) {
    do {
      iVar8 = *(int *)local_54;
      bVar3 = (bool)hasExclusiveAccess(local_54);
    } while (!bVar3);
    *(int *)local_54 = iVar8 + -1;
    if (iVar8 + -1 == 0) goto LAB_37764fe4;
  }
  local_74 = &QListData::shared_null;
  local_48 = QString::fromAscii_helper("luc@%1",6);
  QString::arg(aQStack_70,(QString *)&local_48,iVar4 + 0xc,0,CONCAT22(uVar12,0x20));
  QList<QString>::append((QList<QString> *)&local_74,aQStack_70);
  QString::~QString(aQStack_70);
  QString::~QString((QString *)&local_48);
  iVar4 = QMetaTypeId<QMap<int,QStringList>>::qt_metatype_id();
  QDBusMetaType::registerMarshallOperators
            (iVar4,qDBusMarshallHelper<QMap<int,QStringList>>,
             qDBusDemarshallHelper<QMap<int,QStringList>>);
  local_6c = (QMapNodeBase *)&QMapDataBase::shared_null;
  local_48 = 0;
  if (1 < QMapDataBase::shared_null) {
    QMap<int,QStringList>::detach_helper((QMap<int,QStringList> *)&local_6c);
  }
  local_7c = &local_6c;
  if (*(QMapNodeBase **)(local_6c + 0xc) == (QMapNodeBase *)0x0) {
    pQVar10 = local_6c + 8;
LAB_377651a8:
    QMapData<int,QStringList>::createNode
              ((int *)local_6c,(QStringList *)&local_48,(QMapNode *)&local_74,SUB41(pQVar10,0));
  }
  else {
    pQVar11 = (QMapNodeBase *)0x0;
    pQVar10 = *(QMapNodeBase **)(local_6c + 0xc);
    while( true ) {
      if (*(int *)(pQVar10 + 0xc) < local_48) {
        pQVar7 = *(QMapNodeBase **)(pQVar10 + 8);
      }
      else {
        pQVar7 = *(QMapNodeBase **)(pQVar10 + 4);
        pQVar11 = pQVar10;
      }
      if (pQVar7 == (QMapNodeBase *)0x0) break;
      pQVar10 = pQVar7;
    }
    if ((pQVar11 == (QMapNodeBase *)0x0) || (local_48 < *(int *)(pQVar11 + 0xc))) goto LAB_377651a8;
    if (*(undefined4 **)(pQVar11 + 0x10) != local_74) {
      QList<QString>::QList((QList<QString> *)&local_60,(QList *)&local_74);
      iVar4 = *(int *)(pQVar11 + 0x10);
      *(int *)(pQVar11 + 0x10) = local_60;
      local_60 = iVar4;
      QList<QString>::~QList((QList<QString> *)&local_60);
    }
  }
  local_5c = (QTextStream *)&QListData::shared_null;
  iVar4 = QMetaTypeId<QMap<int,QStringList>>::qt_metatype_id();
  QVariant::QVariant((QVariant *)&local_48,iVar4,local_7c,0);
  QList<QVariant>::append((QList<QVariant> *)&local_5c,(QVariant *)&local_48);
  QVariant::~QVariant((QVariant *)&local_48);
  local_48 = QString::fromLatin1_helper("RegisterWithLUC",0xf);
  QDBusAbstractInterface::asyncCallWithArgumentList((QString *)&local_54,(QList *)aCStack_50);
  QDBusPendingReplyData::QDBusPendingReplyData((QDBusPendingReplyData *)&local_68);
  QDBusPendingReplyData::assign((QDBusPendingCall *)&local_68);
  if (local_68 != 0) {
    QDBusPendingReplyData::setMetaTypes((int)&local_68,(int *)0x0);
  }
  QDBusPendingCall::~QDBusPendingCall((QDBusPendingCall *)&local_54);
  QString::~QString((QString *)&local_48);
  QList<QVariant>::~QList((QList<QVariant> *)&local_5c);
  QDBusPendingReplyData::~QDBusPendingReplyData((QDBusPendingReplyData *)&local_68);
  local_38 = "default";
  local_48 = 2;
  local_44 = 0;
  local_40 = 0;
  local_3c = 0;
  QMessageLogger::debug();
  piVar5 = (int *)QDebug::operator<<(aQStack_64,"HMIMaster::sltRegisterLUCtoNSC() msg:");
  local_5c = (QTextStream *)*piVar5;
  QVar1 = local_5c[0x14];
  local_5c[0x14] = (QTextStream)0x0;
  *(int *)(local_5c + 0xc) = *(int *)(local_5c + 0xc) + 1;
  QDebug::operator<<((QDebug *)&local_5c,"QMap(");
  if (*(int *)(local_6c + 0xc) == 0) {
    pQVar10 = local_6c + 8;
  }
  else {
    pQVar10 = *(QMapNodeBase **)(local_6c + 0x14);
  }
  if (pQVar10 != local_6c + 8) {
    do {
      QTextStream::operator<<(local_5c,'(');
      if (local_5c[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_5c,' ');
      }
      QTextStream::operator<<(local_5c,*(int *)(pQVar10 + 0xc));
      if (local_5c[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_5c,' ');
      }
      puVar6 = (undefined4 *)QDebug::operator<<((QDebug *)&local_5c,", ");
      local_58 = (QTextStream *)*puVar6;
      QVar2 = local_58[0x14];
      local_58[0x14] = (QTextStream)0x0;
      *(int *)(local_58 + 0xc) = *(int *)(local_58 + 0xc) + 1;
      QTextStream::operator<<(local_58,'(');
      if (local_58[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_58,' ');
      }
      iVar4 = *(int *)(pQVar10 + 0x10);
      iVar8 = *(int *)(iVar4 + 8);
      if (0 < *(int *)(iVar4 + 0xc) - iVar8) {
        iVar9 = 0;
        while( true ) {
          iVar4 = *(int *)(iVar4 + (iVar9 + iVar8 + 4) * 4);
          QDebug::putString((QDebug *)&local_58,iVar4 + *(int *)(iVar4 + 0xc));
          if (local_58[0x14] != (QTextStream)0x0) {
            QTextStream::operator<<(local_58,' ');
          }
          iVar4 = *(int *)(pQVar10 + 0x10);
          iVar9 = iVar9 + 1;
          iVar8 = *(int *)(iVar4 + 8);
          if (*(int *)(iVar4 + 0xc) - iVar8 <= iVar9) break;
          if (iVar9 != 0) {
            QDebug::operator<<((QDebug *)&local_58,", ");
            iVar4 = *(int *)(pQVar10 + 0x10);
            iVar8 = *(int *)(iVar4 + 8);
          }
        }
      }
      QTextStream::operator<<(local_58,')');
      if (local_58[0x14] != (QTextStream)0x0) {
        QTextStream::operator<<(local_58,' ');
      }
      local_58[0x14] = QVar2;
      if (QVar2 != (QTextStream)0x0) {
        QTextStream::operator<<(local_58,' ');
      }
      *(int *)(local_58 + 0xc) = *(int *)(local_58 + 0xc) + 1;
      local_54 = (QArrayData *)local_58;
      QTextStream::operator<<(local_58,')');
      if (*(QTextStream *)(local_54 + 0x14) != (QTextStream)0x0) {
        QTextStream::operator<<((QTextStream *)local_54,' ');
      }
      QDebug::~QDebug((QDebug *)&local_54);
      QDebug::~QDebug((QDebug *)&local_58);
      pQVar10 = (QMapNodeBase *)QMapNodeBase::nextNode();
    } while (pQVar10 != local_6c + 8);
  }
  QTextStream::operator<<(local_5c,')');
  if (local_5c[0x14] != (QTextStream)0x0) {
    QTextStream::operator<<(local_5c,' ');
  }
  local_5c[0x14] = QVar1;
  if (QVar1 != (QTextStream)0x0) {
    QTextStream::operator<<(local_5c,' ');
  }
  *(int *)(local_5c + 0xc) = *(int *)(local_5c + 0xc) + 1;
  local_54 = (QArrayData *)local_5c;
  QDebug::~QDebug((QDebug *)&local_54);
  QDebug::~QDebug((QDebug *)&local_5c);
  QDebug::~QDebug(aQStack_64);
  pQVar10 = local_6c;
  if (*(int *)local_6c == 0) {
LAB_377650ec:
    if (*(QMapNode<int,QStringList> **)(local_6c + 0xc) != (QMapNode<int,QStringList> *)0x0) {
      QMapNode<int,QStringList>::destroySubTree(*(QMapNode<int,QStringList> **)(local_6c + 0xc));
      QMapDataBase::freeTree(pQVar10,*(int *)(pQVar10 + 0xc));
    }
    QMapDataBase::freeData((QMapDataBase *)pQVar10);
  }
  else if (*(int *)local_6c != -1) {
    do {
      iVar4 = *(int *)local_6c;
      bVar3 = (bool)hasExclusiveAccess(local_6c);
    } while (!bVar3);
    *(int *)local_6c = iVar4 + -1;
    if (iVar4 + -1 == 0) goto LAB_377650ec;
  }
  QList<QString>::~QList((QList<QString> *)&local_74);
  CNodeStartupControllerProxy::~CNodeStartupControllerProxy(aCStack_50);
  QDBusConnection::~QDBusConnection(aQStack_78);
LAB_3776512c:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== HMIMaster @ 37766158 size=4600

/* HMIMaster::HMIMaster() */

void __thiscall HMIMaster::HMIMaster(HMIMaster *this)

{
  CSensorFwkProxy *this_00;
  Launcher *this_01;
  undefined4 *puVar1;
  int iVar2;
  int iVar3;
  QDebug *pQVar4;
  CUnitsLanguage *this_02;
  CLanguageMaster *this_03;
  CommandManager *this_04;
  SharedMemoryManager *this_05;
  CDataResetMaster *this_06;
  IDataResetMaster *pIVar5;
  CExtTemperature *this_07;
  undefined4 uVar6;
  CBlackPanel *this_08;
  QDebug aQStack_1d0 [4];
  Connection aCStack_1cc [4];
  Connection aCStack_1c8 [4];
  Connection aCStack_1c4 [4];
  Connection aCStack_1c0 [4];
  Connection aCStack_1bc [4];
  Connection aCStack_1b8 [4];
  Connection aCStack_1b4 [4];
  Connection aCStack_1b0 [4];
  Connection aCStack_1ac [4];
  Connection aCStack_1a8 [4];
  Connection aCStack_1a4 [4];
  Connection aCStack_1a0 [4];
  Connection aCStack_19c [4];
  Connection aCStack_198 [4];
  Connection aCStack_194 [4];
  Connection aCStack_190 [4];
  Connection aCStack_18c [4];
  Connection aCStack_188 [4];
  Connection aCStack_184 [4];
  QDebug aQStack_180 [4];
  QDebug aQStack_17c [4];
  code *local_178;
  undefined4 local_174;
  code *local_170;
  undefined4 local_16c;
  code *local_168;
  undefined4 local_164;
  code *local_160;
  undefined4 local_15c;
  code *local_158;
  undefined4 local_154;
  code *local_150;
  undefined4 local_14c;
  code *local_148;
  undefined4 local_144;
  code *local_140;
  undefined4 local_13c;
  code *local_138;
  undefined4 local_134;
  code *local_130;
  undefined4 local_12c;
  code *local_128;
  undefined4 local_124;
  code *local_120;
  undefined4 local_11c;
  code *local_118;
  undefined4 local_114;
  code *local_110;
  undefined4 local_10c;
  code *local_108;
  undefined4 local_104;
  code *local_100;
  undefined4 local_fc;
  code *local_f8;
  undefined4 local_f4;
  code *local_f0;
  undefined4 local_ec;
  code *local_e8;
  undefined4 local_e4;
  code *local_e0;
  undefined4 local_dc;
  code *local_d8;
  undefined4 local_d4;
  code *local_d0;
  undefined4 local_cc;
  code *local_c8;
  undefined4 local_c4;
  code *local_c0;
  undefined4 local_bc;
  code *local_b8;
  undefined4 local_b4;
  code *local_b0;
  undefined4 local_ac;
  code *local_a8;
  undefined4 local_a4;
  code *local_a0;
  undefined4 local_9c;
  code *local_98;
  undefined4 local_94;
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
  code *local_50;
  undefined4 local_4c;
  code *local_48;
  undefined4 local_44;
  undefined4 local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  ApplicationLifecycle::ApplicationLifecycle((ApplicationLifecycle *)this);
  *(undefined ***)(this + 0xc) = &PTR___cxa_pure_virtual_377f0230;
  uifwk::zones::ZoneMonitor::ZoneMonitor((ZoneMonitor *)(this + 0x10));
  this_06 = (CDataResetMaster *)(this + 0x18);
  *(undefined ***)this = &PTR_metaObject_377f0438;
  *(undefined **)(this + 0xc) = &DAT_377f04ac;
  *(undefined ***)(this + 0x10) = &PTR__HMIMaster_377f04b8;
  CDataResetMaster::CDataResetMaster(this_06,(QObject *)0x0);
  this_00 = (CSensorFwkProxy *)(this + 0x44);
  CSensorFwkProxy::CSensorFwkProxy(this_00,(QObject *)0x0);
  this_02 = (CUnitsLanguage *)(this + 0x98);
  pIVar5 = (IDataResetMaster *)(this + 0x20);
  CUnitsLanguage::CUnitsLanguage(this_02,pIVar5,this_00);
  this_03 = (CLanguageMaster *)(this + 0xb0);
  Internationalization::CLanguageMaster::CLanguageMaster(this_03,this_02);
  *(undefined4 *)(this + 0xe4) = 0xffffffff;
  *(undefined4 *)(this + 0xe8) = 0;
  this[0xf5] = (HMIMaster)0x0;
  this[0xf6] = (HMIMaster)0x0;
  *(undefined4 **)(this + 0xec) = &QArrayData::shared_null;
  *(undefined4 **)(this + 0xf0) = &QArrayData::shared_null;
  this[0xf7] = (HMIMaster)0x0;
  CPersistence::CKey::CKey((CKey *)(this + 0xf8),"ERG_OVIP_HMI_LAST_APP_ID_VALID",0);
  CPersistence::CKey::CKey((CKey *)(this + 0x110),"ERG_OVIP_HMI_LAST_APP_ID",0);
  CPersistence::CKey::CKey((CKey *)(this + 0x128),"ERG_OVIP_DRE_BTEL_THEME_DEFAULT_000",0);
  CPersistence::CKey::CKey((CKey *)(this + 0x140),"ERG_OVIP_E3W_BTEL_DAT_DG_CARLINE_002",0);
  CPersistence::CKey::CKey((CKey *)(this + 0x158),"hmi-ovip-luc-application.txt",0);
  CPersistence::CKey::CKey((CKey *)(this + 0x170),"ERG_OVIP_DME_BTEL_DAT_DG_BRAND_CFG_000",0);
  CPersistence::CKey::CKey((CKey *)(this + 0x188),"ERG_OVIP_E8Q_BTEL_OPT_REMOTE_MNGT_VHL_000",0);
  CPersistence::CKey::CKey((CKey *)(this + 0x1a0),"ERG_OVIP_SSW_Y2038_DATE_OFFSET",0);
  this_05 = (SharedMemoryManager *)(this + 0x1d0);
  *(undefined4 **)(this + 0x1c0) = &QArrayData::shared_null;
  *(undefined4 **)(this + 0x1c4) = &QArrayData::shared_null;
  this[0x1bc] = (HMIMaster)0x0;
  *(undefined4 *)(this + 0x1b8) = 0xffffffff;
  this[0x1c8] = (HMIMaster)0x0;
  this[0x1c9] = (HMIMaster)0x0;
  this[0x1ca] = (HMIMaster)0x0;
  SharedMemoryManager::SharedMemoryManager(this_05);
  AmbianceManager::AmbianceManager((AmbianceManager *)(this + 0x200),pIVar5,this_05);
  this_07 = (CExtTemperature *)(this + 0x23c);
  CExtTemperature::CExtTemperature(this_07,this_00,this_02);
  this_08 = (CBlackPanel *)(this + 0x248);
  CBlackPanel::CBlackPanel(this_08);
  ClientIdentification::ClientId::ClientId(this + 0x298);
  *(undefined4 *)(this + 0x29c) = 0;
  this_01 = operator_new(0x1c);
  Launcher::Launcher(this_01);
  this_04 = (CommandManager *)(this + 0x2a4);
  *(Launcher **)(this + 0x2a0) = this_01;
  CommandManager::CommandManager(this_04,this_01,this_08);
  CSettingsManager::CSettingsManager((CSettingsManager *)(this + 0x338),pIVar5,this_05);
  CWidgetSettingsManager::CWidgetSettingsManager
            ((CWidgetSettingsManager *)(this + 0x39c),pIVar5,this_05,(QObject *)0x0);
  PrivacyModeHandler::PrivacyModeHandler
            ((PrivacyModeHandler *)(this + 0x41c),pIVar5,this_00,this_05,(QObject *)0x0);
  *(undefined4 *)(this + 0x494) = 2;
  *(undefined4 *)(this + 0x49c) = 2;
  *(undefined4 *)(this + 0x498) = 3;
  QTimer::QTimer((QTimer *)(this + 0x4a0),(QObject *)0x0);
  QTimer::QTimer((QTimer *)(this + 0x4b8),(QObject *)0x0);
  this[0x4d1] = (HMIMaster)0x1;
  this[0x4d0] = (HMIMaster)0x0;
  this[0x4d2] = (HMIMaster)0x1;
  HMIFileCheck::HMIFileCheck((HMIFileCheck *)(this + 0x4d4));
  QThread::QThread((QThread *)(this + 0x4dc),(QObject *)0x0);
  local_40 = 2;
  local_30 = "default";
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  QDebug::operator<<(aQStack_1d0,"HMIMaster::ctor");
  QDebug::~QDebug(aQStack_1d0);
  CPersistence::CKey::setListener((CListener *)(this + 0x128));
  CPersistence::CKey::setListener((CListener *)(this + 0x170));
  CPersistence::CKey::setListener((CListener *)(this + 0x188));
  CPersistence::CKey::setListener((CListener *)(this + 0x1a0));
  CDataResetMaster::registerClient(this_06,(IDataResetMasterClient *)(this + 0x338));
  CDataResetMaster::registerClient(this_06,(IDataResetMasterClient *)(this + 0x20c));
  CDataResetMaster::registerClient(this_06,(IDataResetMasterClient *)(this + 0xa0));
  CDataResetMaster::registerClient(this_06,(IDataResetMasterClient *)(this + 0x3a4));
  CDataResetMaster::registerClient(this_06,(IDataResetMasterClient *)(this + 0x424));
  local_178 = sgnHMIMasterRegistred;
  local_174 = 0;
  local_170 = CDataResetMaster::sltHMIMasterRegistred;
  local_16c = 0;
  puVar1 = operator_new(0x10);
  *puVar1 = 1;
  puVar1[3] = local_16c;
  puVar1[1] = QtPrivate::QSlotObject<void(CDataResetMaster::*)(),QtPrivate::List<>,void>::impl;
  puVar1[2] = local_170;
  QObject::connectImpl(aCStack_1cc,this,&local_178,this_06,&local_170,puVar1,0,0,&staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_1cc);
  local_164 = 0;
  local_160 = sltInputCmdReceived;
  local_15c = 0;
  local_168 = CommandManager::sgnInputCmdReceived;
  puVar1 = operator_new(0x10);
  *puVar1 = 1;
  puVar1[2] = local_160;
  puVar1[1] = QtPrivate::
              QSlotObject<void(HMIMaster::*)(ClientIdentification::ClientId,InputEvents::SOutputLine_const&,InputEvents::SExtraParam_const&,InputEvents::SInputLine_const&),QtPrivate::List<ClientIdentification::ClientId,InputEvents::SOutputLine_const&,InputEvents::SExtraParam_const&,InputEvents::SInputLine_const&>,void>
              ::impl;
  puVar1[3] = local_15c;
  QObject::connectImpl
            (aCStack_1c8,this_04,&local_168,this,&local_160,puVar1,0,0,
             &CommandManager::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_1c8);
  local_158 = Launcher::sgnShowLoadingPanel;
  local_154 = 0;
  uVar6 = *(undefined4 *)(this + 0x2a0);
  local_150 = sltTriggerLoadingPanel;
  local_14c = 0;
  puVar1 = operator_new(0x10);
  *puVar1 = 1;
  puVar1[2] = local_150;
  puVar1[1] = QtPrivate::
              QSlotObject<void(HMIMaster::*)(uifwk::internalapp::Panel),QtPrivate::List<uifwk::internalapp::Panel>,void>
              ::impl;
  puVar1[3] = local_14c;
  QObject::connectImpl
            (aCStack_1c4,uVar6,&local_158,this,&local_150,puVar1,0,0,&Launcher::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_1c4);
  local_148 = Launcher::sgnCloseLoadingPanel;
  local_144 = 0;
  local_140 = sltCloseLoadingPanel;
  local_13c = 0;
  uVar6 = *(undefined4 *)(this + 0x2a0);
  puVar1 = operator_new(0x10);
  puVar1[1] = QtPrivate::
              QSlotObject<void(HMIMaster::*)(uifwk::internalapp::Panel),QtPrivate::List<uifwk::internalapp::Panel>,void>
              ::impl;
  puVar1[2] = local_140;
  puVar1[3] = local_13c;
  *puVar1 = 1;
  QObject::connectImpl
            (aCStack_1c0,uVar6,&local_148,this,&local_140,puVar1,0,0,&Launcher::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_1c0);
  ApplicationLifecycle::start((uint)this);
  readLastUserContext(this);
  initSharedMemory(this);
  readPersistenceKeys(this);
  local_138 = QTimer::timeout;
  local_134 = 0;
  local_130 = sltLucTimedOut;
  local_12c = 0;
  puVar1 = operator_new(0x10);
  *puVar1 = 1;
  puVar1[1] = QtPrivate::QSlotObject<void(HMIMaster::*)(),QtPrivate::List<>,void>::impl;
  puVar1[2] = local_130;
  puVar1[3] = local_12c;
  QObject::connectImpl
            (aCStack_1bc,(QTimer *)(this + 0x4a0),&local_138,this,&local_130,puVar1,0,0,
             &QTimer::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_1bc);
  this[0x4b4] = (HMIMaster)((byte)this[0x4b4] | 1);
  local_128 = CUnitsLanguage::sgn_CONSUM_UNITS_Changed;
  local_124 = 0;
  local_120 = sltConsumptionUnitsChanged;
  local_11c = 0;
  puVar1 = operator_new(0x10);
  *puVar1 = 1;
  puVar1[2] = local_120;
  puVar1[1] = QtPrivate::
              QSlotObject<void(HMIMaster::*)(MyEnum::EDistanceUnit,MyEnum::EVolumeUnit,MyEnum::EConsumptionUnit),QtPrivate::List<MyEnum::EDistanceUnit,MyEnum::EVolumeUnit,MyEnum::EConsumptionUnit>,void>
              ::impl;
  puVar1[3] = local_11c;
  QObject::connectImpl
            (aCStack_1b8,this_02,&local_128,this,&local_120,puVar1,0,0,
             &CUnitsLanguage::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_1b8);
  local_118 = CUnitsLanguage::sgn_TEMP_UNIT_Changed;
  local_114 = 0;
  local_110 = sltTemperatureUnitChanged;
  local_10c = 0;
  puVar1 = operator_new(0x10);
  *puVar1 = 1;
  puVar1[2] = local_110;
  puVar1[3] = local_10c;
  puVar1[1] = QtPrivate::
              QSlotObject<void(HMIMaster::*)(MyEnum::ETemperatureUnit),QtPrivate::List<MyEnum::ETemperatureUnit>,void>
              ::impl;
  QObject::connectImpl
            (aCStack_1b4,this_02,&local_118,this,&local_110,puVar1,0,0,
             &CUnitsLanguage::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_1b4);
  local_108 = CUnitsLanguage::sgn_UNITS_LANGUAGE_Changed;
  local_104 = 0;
  local_100 = sltUnitsLanguageChanged;
  local_fc = 0;
  puVar1 = operator_new(0x10);
  *puVar1 = 1;
  puVar1[2] = local_100;
  puVar1[3] = local_fc;
  puVar1[1] = QtPrivate::
              QSlotObject<void(HMIMaster::*)(MyEnum::EUnitsLanguageAvail),QtPrivate::List<MyEnum::EUnitsLanguageAvail>,void>
              ::impl;
  QObject::connectImpl
            (aCStack_1b0,this_02,&local_108,this,&local_100,puVar1,0,0,
             &CUnitsLanguage::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_1b0);
  local_f8 = CExtTemperature::sgn_INFO_SET_EXT_TEMP_CFG_Changed;
  local_f4 = 0;
  local_f0 = sltExtTemperatureConfigChanged;
  local_ec = 0;
  puVar1 = operator_new(0x10);
  *puVar1 = 1;
  puVar1[2] = local_f0;
  puVar1[1] = QtPrivate::
              QSlotObject<void(HMIMaster::*)(MyEnum::ExtTempAvailability),QtPrivate::List<MyEnum::ExtTempAvailability>,void>
              ::impl;
  puVar1[3] = local_ec;
  QObject::connectImpl
            (aCStack_1ac,this_07,&local_f8,this,&local_f0,puVar1,0,0,
             &CExtTemperature::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_1ac);
  local_e8 = CExtTemperature::sgn_INFO_SET_EXT_TEMP_Changed;
  local_e4 = 0;
  local_e0 = sltExtTemperatureChanged;
  local_dc = 0;
  puVar1 = operator_new(0x10);
  *puVar1 = 1;
  puVar1[3] = local_dc;
  puVar1[2] = local_e0;
  puVar1[1] = QtPrivate::
              QSlotObject<void(HMIMaster::*)(int,MyEnum::ETemperatureUnit),QtPrivate::List<int,MyEnum::ETemperatureUnit>,void>
              ::impl;
  QObject::connectImpl
            (aCStack_1a8,this_07,&local_e8,this,&local_e0,puVar1,0,0,
             &CExtTemperature::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_1a8);
  local_d8 = CExtTemperature::sgn_INFO_SET_ICE_WARNING_Changed;
  local_d4 = 0;
  local_d0 = sltIceWarningChanged;
  local_cc = 0;
  puVar1 = operator_new(0x10);
  *puVar1 = 1;
  puVar1[2] = local_d0;
  puVar1[3] = local_cc;
  puVar1[1] = QtPrivate::QSlotObject<void(HMIMaster::*)(bool),QtPrivate::List<bool>,void>::impl;
  QObject::connectImpl
            (aCStack_1a4,this_07,&local_d8,this,&local_d0,puVar1,0,0,
             &CExtTemperature::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_1a4);
  local_c8 = Internationalization::CLanguageMaster::sgnLanguageListChanged;
  local_c4 = 0;
  local_c0 = sltLanguageListChanged;
  local_bc = 0;
  puVar1 = operator_new(0x10);
  *puVar1 = 1;
  puVar1[2] = local_c0;
  puVar1[1] = QtPrivate::
              QSlotObject<void(HMIMaster::*)(MyEnum::ELanguageListResult),QtPrivate::List<MyEnum::ELanguageListResult>,void>
              ::impl;
  puVar1[3] = local_bc;
  QObject::connectImpl
            (aCStack_1a0,this_03,&local_c8,this,&local_c0,puVar1,0,0,
             &Internationalization::CLanguageMaster::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_1a0);
  local_b8 = Internationalization::CLanguageMaster::sgnLanguageChangeResult;
  local_b4 = 0;
  local_b0 = sltLanguageChangeResult;
  local_ac = 0;
  puVar1 = operator_new(0x10);
  *puVar1 = 1;
  puVar1[2] = local_b0;
  puVar1[3] = local_ac;
  puVar1[1] = QtPrivate::
              QSlotObject<void(HMIMaster::*)(QString,MyEnum::ELanguageResult),QtPrivate::List<QString_const&,MyEnum::ELanguageResult>,void>
              ::impl;
  QObject::connectImpl
            (aCStack_19c,this_03,&local_b8,this,&local_b0,puVar1,0,0,
             &Internationalization::CLanguageMaster::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_19c);
  local_a8 = Internationalization::CLanguageMaster::sgnLanguageChanged;
  local_a4 = 0;
  local_a0 = sltLanguageChanged;
  local_9c = 0;
  puVar1 = operator_new(0x10);
  *puVar1 = 1;
  puVar1[2] = local_a0;
  puVar1[3] = local_9c;
  puVar1[1] = QtPrivate::
              QSlotObject<void(HMIMaster::*)(MyEnum::ELanguage),QtPrivate::List<MyEnum::ELanguage>,void>
              ::impl;
  QObject::connectImpl
            (aCStack_198,this_03,&local_a8,this,&local_a0,puVar1,0,0,
             &Internationalization::CLanguageMaster::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_198);
  local_98 = PrivacyModeHandler::sgnUpdateInternalAppDisclaimer;
  local_94 = 0;
  local_90 = sltUpdateInternalPrivacyDisclaimer;
  local_8c = 0;
  puVar1 = operator_new(0x10);
  puVar1[1] = QtPrivate::QSlotObject<void(HMIMaster::*)(bool),QtPrivate::List<bool>,void>::impl;
  puVar1[2] = local_90;
  puVar1[3] = local_8c;
  *puVar1 = 1;
  QObject::connectImpl
            (aCStack_194,(PrivacyModeHandler *)(this + 0x41c),&local_98,this,&local_90,puVar1,0,0,
             &PrivacyModeHandler::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_194);
  local_88 = CBlackPanel::sgnBlackPanelRequest;
  local_84 = 0;
  local_80 = sltBlackPanelInformRequest;
  local_7c = 0;
  puVar1 = operator_new(0x10);
  *puVar1 = 1;
  puVar1[2] = local_80;
  puVar1[1] = QtPrivate::QSlotObject<void(HMIMaster::*)(bool,bool),QtPrivate::List<bool,bool>,void>
              ::impl;
  puVar1[3] = local_7c;
  QObject::connectImpl
            (aCStack_190,this_08,&local_88,this,&local_80,puVar1,0,0,&CBlackPanel::staticMetaObject)
  ;
  QMetaObject::Connection::~Connection(aCStack_190);
  local_78 = CBlackPanel::sgnBacklightRequest;
  local_74 = 0;
  local_70 = sltBacklightInformRequest;
  local_6c = 0;
  puVar1 = operator_new(0x10);
  *puVar1 = 1;
  puVar1[2] = local_70;
  puVar1[3] = local_6c;
  puVar1[1] = QtPrivate::
              QSlotObject<void(HMIMaster::*)(NSMWrapper::BacklightState),QtPrivate::List<NSMWrapper::BacklightState>,void>
              ::impl;
  QObject::connectImpl
            (aCStack_18c,this_08,&local_78,this,&local_70,puVar1,0,0,&CBlackPanel::staticMetaObject)
  ;
  QMetaObject::Connection::~Connection(aCStack_18c);
  local_68 = CSensorFwkProxy::sgnBckPnl;
  local_64 = 0;
  local_60 = sltSetBSIRequest;
  local_5c = 0;
  puVar1 = operator_new(0x10);
  puVar1[3] = local_5c;
  puVar1[1] = QtPrivate::QSlotObject<void(HMIMaster::*)(),QtPrivate::List<>,void>::impl;
  puVar1[2] = local_60;
  *puVar1 = 1;
  QObject::connectImpl
            (aCStack_188,this_00,&local_68,this,&local_60,puVar1,0,0,
             &CSensorFwkProxy::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_188);
  local_54 = 0;
  local_50 = sltHideWelcomeScreen;
  local_4c = 0;
  local_58 = CommandManager::sgnInputCmdReceived;
  puVar1 = operator_new(0x10);
  puVar1[1] = QtPrivate::QSlotObject<void(HMIMaster::*)(),QtPrivate::List<>,void>::impl;
  puVar1[2] = local_50;
  puVar1[3] = local_4c;
  *puVar1 = 1;
  QObject::connectImpl
            (aCStack_184,this_04,&local_58,this,&local_50,puVar1,0,0,
             &CommandManager::staticMetaObject);
  QMetaObject::Connection::~Connection(aCStack_184);
  local_44 = 0;
  local_48 = CommandManager::sgnInputCmdReceived;
  puVar1 = operator_new(0xc);
  puVar1[2] = this;
  *puVar1 = 1;
  puVar1[1] = &LAB_37760710;
  QObject::connectImpl
            (&local_40,this_04,&local_48,this,0,puVar1,0,0,&CommandManager::staticMetaObject);
  QMetaObject::Connection::~Connection((Connection *)&local_40);
  CUnitsLanguage::startStateMachine(this_02);
  CExtTemperature::startStateMachine(this_07);
  COffboardStateAvailability::COffboardStateAvailability((COffboardStateAvailability *)aCStack_190);
  CClimateStateAvailability::CClimateStateAvailability((CClimateStateAvailability *)aCStack_18c);
  CScreenResolution::CScreenResolution((CScreenResolution *)aCStack_184);
  COffboardStateAvailability::offBoardAvailability((COffboardStateAvailability *)aCStack_190);
  SharedMemoryManager::offBoardStateChanged(SUB41(this_05,0));
  CClimateStateAvailability::climateAvailability((CClimateStateAvailability *)aCStack_18c);
  SharedMemoryManager::climateStateChanged(SUB41(this_05,0));
  uVar6 = CScreenResolution::getResolutionType((CScreenResolution *)aCStack_184);
  SharedMemoryManager::setResolutionScreen(this_05,uVar6);
  DNHPersistencyReader::DNHPersistencyReader((DNHPersistencyReader *)aCStack_188);
  iVar2 = DNHPersistencyReader::isSuccsefull((DNHPersistencyReader *)aCStack_188);
  if (iVar2 != 0) {
    iVar2 = DNHPersistencyReader::getFieldP1((DNHPersistencyReader *)aCStack_188);
    iVar3 = DNHPersistencyReader::getFieldP2((DNHPersistencyReader *)aCStack_188);
    CSensorFwkProxy::setDNHFieldP1P2(this_00,(uchar)iVar2,(uchar)iVar3);
    local_40 = 2;
    local_30 = "default";
    local_3c = 0;
    local_38 = 0;
    local_34 = 0;
    QMessageLogger::debug();
    pQVar4 = (QDebug *)QDebug::operator<<(aQStack_180,"HMIMaster::HMIMaster()");
    pQVar4 = (QDebug *)QDebug::operator<<(pQVar4,"setDNHFieldP1P2(");
    QTextStream::operator<<(*(QTextStream **)pQVar4,iVar2);
    if ((*(QTextStream **)pQVar4)[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(*(QTextStream **)pQVar4,' ');
    }
    pQVar4 = (QDebug *)QDebug::operator<<(pQVar4,",");
    QTextStream::operator<<(*(QTextStream **)pQVar4,iVar3);
    if ((*(QTextStream **)pQVar4)[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(*(QTextStream **)pQVar4,' ');
    }
    QDebug::operator<<(pQVar4,")");
    QDebug::~QDebug(aQStack_180);
    CSensorFwkProxy::setDNHPhaseVieBtel((uchar)this_00);
    local_40 = 2;
    local_30 = "default";
    local_3c = 0;
    local_38 = 0;
    local_34 = 0;
    QMessageLogger::debug();
    pQVar4 = (QDebug *)QDebug::operator<<(aQStack_17c,"HMIMaster::HMIMaster()");
    pQVar4 = (QDebug *)QDebug::operator<<(pQVar4,"setDNHPhaseVieBtel(");
    QTextStream::operator<<(*(QTextStream **)pQVar4,2);
    if ((*(QTextStream **)pQVar4)[0x14] != (QTextStream)0x0) {
      QTextStream::operator<<(*(QTextStream **)pQVar4,' ');
    }
    QDebug::operator<<(pQVar4,")");
    QDebug::~QDebug(aQStack_17c);
  }
  QObject::moveToThread((QThread *)(this + 0x4d4));
  uifwk::zones::ZoneMonitor::watch(SUB41((ZoneMonitor *)(this + 0x10),0));
  zonesChanged(this);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~HMIMaster @ 37767644 size=1164

/* HMIMaster::~HMIMaster() */

void __thiscall HMIMaster::~HMIMaster(HMIMaster *this)

{
  bool bVar1;
  _func_void_Node_ptr *p_Var2;
  int *piVar3;
  QArrayData *pQVar4;
  CDataResetMaster *this_00;
  int iVar5;
  code *pcVar6;
  QDebug aQStack_44 [4];
  undefined4 local_40;
  undefined4 local_3c;
  undefined4 local_38;
  undefined4 local_34;
  char *local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  local_30 = "default";
  *(undefined ***)this = &PTR_metaObject_377f0438;
  *(undefined **)(this + 0xc) = &DAT_377f04ac;
  *(undefined ***)(this + 0x10) = &PTR__HMIMaster_377f04b8;
  local_40 = 2;
  local_3c = 0;
  local_38 = 0;
  local_34 = 0;
  QMessageLogger::debug();
  QDebug::operator<<(aQStack_44,"HMIMaster::dtor");
  QDebug::~QDebug(aQStack_44);
  if (*(int **)(this + 0x2a0) != (int *)0x0) {
    (**(code **)(**(int **)(this + 0x2a0) + 0x10))();
  }
  this_00 = (CDataResetMaster *)(this + 0x18);
  CDataResetMaster::unregisterClient(this_00,(IDataResetMasterClient *)(this + 0x338));
  CDataResetMaster::unregisterClient(this_00,(IDataResetMasterClient *)(this + 0x20c));
  CDataResetMaster::unregisterClient(this_00,(IDataResetMasterClient *)(this + 0xa0));
  CDataResetMaster::unregisterClient(this_00,(IDataResetMasterClient *)(this + 0x424));
  QThread::quit();
  QThread::~QThread((QThread *)(this + 0x4dc));
  *(undefined ***)(this + 0x4d4) = &PTR_metaObject_377f0d08;
  QObject::~QObject((QObject *)(this + 0x4d4));
  QTimer::~QTimer((QTimer *)(this + 0x4b8));
  QTimer::~QTimer((QTimer *)(this + 0x4a0));
  *(undefined ***)(this + 0x41c) = &PTR_metaObject_377f0c88;
  *(undefined ***)(this + 0x424) = &PTR__PrivacyModeHandler_377f0cc8;
  CPersistence::CKey::~CKey((CKey *)(this + 0x470));
  CPersistence::CKey::~CKey((CKey *)(this + 0x458));
  CPersistence::CKey::~CKey((CKey *)(this + 0x440));
  GenericServiceClient::~GenericServiceClient((GenericServiceClient *)(this + 0x42c));
  *(undefined ***)(this + 0x424) = &PTR__IDataResetMasterClient_377f0258;
  QObject::~QObject((QObject *)(this + 0x41c));
  *(undefined ***)(this + 0x39c) = &PTR_metaObject_377f0bf8;
  *(undefined ***)(this + 0x3a4) = &PTR__CWidgetSettingsManager_377f0c38;
  CPersistence::CKey::~CKey((CKey *)(this + 0x400));
  CPersistence::CKey::~CKey((CKey *)(this + 1000));
  CPersistence::CKey::~CKey((CKey *)(this + 0x3d0));
  CPersistence::CKey::~CKey((CKey *)(this + 0x3b8));
  *(undefined ***)(this + 0x3a4) = &PTR__IDataResetMasterClient_377f0258;
  QObject::~QObject((QObject *)(this + 0x39c));
  *(undefined ***)(this + 0x338) = &PTR__CSettingsManager_377f03e8;
  *(undefined **)(this + 0x340) = &DAT_377f0404;
  CPersistence::CKey::~CKey((CKey *)(this + 0x380));
  CPersistence::CKey::~CKey((CKey *)(this + 0x364));
  CPersistence::CKey::~CKey((CKey *)(this + 0x348));
  *(undefined ***)(this + 0x338) = &PTR__IDataResetMasterClient_377f0258;
  CommandManager::~CommandManager((CommandManager *)(this + 0x2a4));
  QString::~QString((QString *)(this + 0x298));
  *(code **)(this + 0x248) = QVariant::QVariant;
  *(undefined **)(this + 0x250) = &QDBusAbstractAdaptor::typeinfo;
  QTimer::~QTimer((QTimer *)(this + 0x280));
  CDisplayManagerWrapper::~CDisplayManagerWrapper((CDisplayManagerWrapper *)(this + 0x268));
  uifwk::zones::ZoneMonitor::~ZoneMonitor((ZoneMonitor *)(this + 0x250));
  QObject::~QObject((QObject *)(this + 0x248));
  CExtTemperature::~CExtTemperature((CExtTemperature *)(this + 0x23c));
  AmbianceManager::~AmbianceManager((AmbianceManager *)(this + 0x200));
  p_Var2 = *(_func_void_Node_ptr **)(this + 0x1fc);
  iVar5 = *(int *)(p_Var2 + 8);
  *(undefined ***)(this + 0x1d0) = &PTR_metaObject_377f0b08;
  *(code **)(this + 0x1f0) = QDirIterator::fileInfo;
  if (iVar5 == 0) {
LAB_377678d4:
    QHashData::free_helper(p_Var2);
  }
  else if (iVar5 != -1) {
    pcVar6 = p_Var2 + 8;
    do {
      iVar5 = *(int *)pcVar6;
      bVar1 = (bool)hasExclusiveAccess(pcVar6);
    } while (!bVar1);
    *(int *)pcVar6 = iVar5 + -1;
    if (iVar5 + -1 == 0) {
      p_Var2 = *(_func_void_Node_ptr **)(this + 0x1fc);
      goto LAB_377678d4;
    }
  }
  QObject::~QObject((QObject *)(this + 0x1f0));
  SettingsSharedMemory::~SettingsSharedMemory((SettingsSharedMemory *)(this + 0x1e0));
  QObject::~QObject((QObject *)(this + 0x1d0));
  QString::~QString((QString *)(this + 0x1c4));
  QString::~QString((QString *)(this + 0x1c0));
  CPersistence::CKey::~CKey((CKey *)(this + 0x1a0));
  CPersistence::CKey::~CKey((CKey *)(this + 0x188));
  CPersistence::CKey::~CKey((CKey *)(this + 0x170));
  CPersistence::CKey::~CKey((CKey *)(this + 0x158));
  CPersistence::CKey::~CKey((CKey *)(this + 0x140));
  CPersistence::CKey::~CKey((CKey *)(this + 0x128));
  CPersistence::CKey::~CKey((CKey *)(this + 0x110));
  CPersistence::CKey::~CKey((CKey *)(this + 0xf8));
  piVar3 = *(int **)(this + 0xf0);
  if (*piVar3 == 0) {
LAB_3776795c:
    FUN_3775e194(piVar3);
  }
  else if (*piVar3 != -1) {
    do {
      iVar5 = *piVar3;
      bVar1 = (bool)hasExclusiveAccess(piVar3);
    } while (!bVar1);
    *piVar3 = iVar5 + -1;
    if (iVar5 + -1 == 0) {
      piVar3 = *(int **)(this + 0xf0);
      goto LAB_3776795c;
    }
  }
  pQVar4 = *(QArrayData **)(this + 0xec);
  if (*(int *)pQVar4 == 0) {
LAB_37767970:
    QArrayData::deallocate(pQVar4,4,4);
  }
  else if (*(int *)pQVar4 != -1) {
    do {
      iVar5 = *(int *)pQVar4;
      bVar1 = (bool)hasExclusiveAccess(pQVar4);
    } while (!bVar1);
    *(int *)pQVar4 = iVar5 + -1;
    if (iVar5 + -1 == 0) {
      pQVar4 = *(QArrayData **)(this + 0xec);
      goto LAB_37767970;
    }
  }
  Internationalization::CLanguageMaster::~CLanguageMaster((CLanguageMaster *)(this + 0xb0));
  CUnitsLanguage::~CUnitsLanguage((CUnitsLanguage *)(this + 0x98));
  CSensorFwkProxy::~CSensorFwkProxy((CSensorFwkProxy *)(this + 0x44));
  pQVar4 = *(QArrayData **)(this + 0x38);
  iVar5 = *(int *)pQVar4;
  *(undefined ***)(this + 0x18) = &PTR_metaObject_377f0920;
  *(undefined ***)(this + 0x20) = &PTR__CDataResetMaster_377f095c;
  if (iVar5 != 0) {
    if (iVar5 == -1) goto LAB_377679c8;
    do {
      iVar5 = *(int *)pQVar4;
      bVar1 = (bool)hasExclusiveAccess(pQVar4);
    } while (!bVar1);
    *(int *)pQVar4 = iVar5 + -1;
    if (iVar5 + -1 != 0) goto LAB_377679c8;
    pQVar4 = *(QArrayData **)(this + 0x38);
  }
  QArrayData::deallocate(pQVar4,4,4);
LAB_377679c8:
  GenericServiceClient::~GenericServiceClient((GenericServiceClient *)(this + 0x2c));
  *(undefined ***)(this + 0x20) = &PTR__IDataResetMaster_377f0240;
  QObject::~QObject((QObject *)this_00);
  uifwk::zones::ZoneMonitor::~ZoneMonitor((ZoneMonitor *)(this + 0x10));
  ApplicationLifecycle::~ApplicationLifecycle((ApplicationLifecycle *)this);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~HMIMaster @ 37767b10 size=8

/* non-virtual thunk to HMIMaster::~HMIMaster() */

void __thiscall HMIMaster::~HMIMaster(HMIMaster *this)

{
  ~HMIMaster(this + -0x10);
  return;
}



//==== ~HMIMaster @ 37767b18 size=80

/* HMIMaster::~HMIMaster() */

void __thiscall HMIMaster::~HMIMaster(HMIMaster *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  ~HMIMaster(this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~HMIMaster @ 37767b70 size=8

/* non-virtual thunk to HMIMaster::~HMIMaster() */

void __thiscall HMIMaster::~HMIMaster(HMIMaster *this)

{
  ~HMIMaster(this + -0x10);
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



//==== sltLUCEnable @ 37794da0 size=72

/* WARNING: Removing unreachable block (ram,0x37794de4) */
/* ClientBrokerAdapter::sltLUCEnable() */

void __thiscall ClientBrokerAdapter::sltLUCEnable(ClientBrokerAdapter *this)

{
  ClientBroker::sltLUCEnable(*(ClientBroker **)(*(int *)(this + 4) + 8));
  return;
}



//==== sltHMIMasterRegistred @ 3779d548 size=668

/* CDataResetMaster::sltHMIMasterRegistred() */

void __thiscall CDataResetMaster::sltHMIMasterRegistred(CDataResetMaster *this)

{
  bool bVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  int local_48;
  QArrayData *local_44;
  QArrayData *local_40;
  code *local_3c;
  undefined4 local_38;
  QArrayData *local_34;
  undefined4 local_30;
  int local_2c;
  
  local_2c = __stack_chk_guard;
  local_34 = (QArrayData *)QString::fromAscii_helper("1.1",3);
  QString::split((QList<QString> *)&local_48,&local_34,0x2e,0,1);
  if (*(int *)local_34 == 0) {
LAB_3779d5b8:
    QArrayData::deallocate(local_34,2,4);
  }
  else if (*(int *)local_34 != -1) {
    do {
      iVar3 = *(int *)local_34;
      bVar1 = (bool)hasExclusiveAccess(local_34);
    } while (!bVar1);
    *(int *)local_34 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_3779d5b8;
  }
  if (*(int *)(local_48 + 0xc) - *(int *)(local_48 + 8) == 2) {
    iVar3 = QString::toInt((bool *)(local_48 + (*(int *)(local_48 + 8) + 4) * 4),0);
    iVar4 = QString::toInt((bool *)(local_48 + (*(int *)(local_48 + 8) + 5) * 4),0);
  }
  else {
    iVar4 = 1;
    iVar3 = iVar4;
  }
  local_3c = GenericServiceClient::sgnInterfaceChanged;
  local_38 = 0;
  local_34 = (QArrayData *)onReconnectToService;
  local_30 = 0;
  puVar2 = operator_new(0x10);
  *puVar2 = 1;
  puVar2[3] = local_30;
  puVar2[1] = QtPrivate::QSlotObject<void(CDataResetMaster::*)(),QtPrivate::List<>,void>::impl;
  puVar2[2] = local_34;
  QObject::connectImpl
            ((Connection *)&local_40,(QString *)(this + 0x14),&local_3c,this,&local_34,puVar2,0,0,
             &GenericServiceClient::staticMetaObject);
  QMetaObject::Connection::~Connection((Connection *)&local_40);
  local_44 = (QArrayData *)QString::fromAscii_helper("ResetManagerClientService",0x19);
  local_40 = (QArrayData *)
             QString::fromAscii_helper
                       ("com.ovip.afwk.ResourcesResetManager.IResourcesResetClientService",0x40);
  GenericServiceClient::connectToService
            ((QString *)(this + 0x14),(QString *)&local_44,(int)&local_40,iVar3,SUB41(iVar4,0));
  if (*(int *)local_40 == 0) {
LAB_3779d6d4:
    QArrayData::deallocate(local_40,2,4);
  }
  else if (*(int *)local_40 != -1) {
    do {
      iVar3 = *(int *)local_40;
      bVar1 = (bool)hasExclusiveAccess(local_40);
    } while (!bVar1);
    *(int *)local_40 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_3779d6d4;
  }
  if (*(int *)local_44 != 0) {
    if (*(int *)local_44 == -1) goto LAB_3779d6fc;
    do {
      iVar3 = *(int *)local_44;
      bVar1 = (bool)hasExclusiveAccess(local_44);
    } while (!bVar1);
    *(int *)local_44 = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_3779d6fc;
  }
  QArrayData::deallocate(local_44,2,4);
LAB_3779d6fc:
  QList<QString>::~QList((QList<QString> *)&local_48);
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sgnHMIMasterInitialized @ 377c1a4c size=80

/* WARNING: Removing unreachable block (ram,0x377c1a98) */
/* HMIMaster::sgnHMIMasterInitialized() */

void __thiscall HMIMaster::sgnHMIMasterInitialized(HMIMaster *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,(void **)0x0);
  return;
}



//==== sgnHMIMasterState @ 377c1aa8 size=104

/* HMIMaster::sgnHMIMasterState(int) */

void __thiscall HMIMaster::sgnHMIMasterState(HMIMaster *this,int param_1)

{
  int local_24 [2];
  void *local_1c;
  int *local_18;
  int local_14;
  
  local_1c = (void *)0x0;
  local_18 = local_24;
  local_14 = __stack_chk_guard;
  local_24[0] = param_1;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,1,&local_1c);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sgnHMIMasterRegistred @ 377c1c04 size=80

/* WARNING: Removing unreachable block (ram,0x377c1c50) */
/* HMIMaster::sgnHMIMasterRegistred() */

void __thiscall HMIMaster::sgnHMIMasterRegistred(HMIMaster *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,4,(void **)0x0);
  return;
}



