//==== sltAlive @ 376ed5b0 size=1388

/* WARNING: Removing unreachable block (ram,0x376edb1c) */
/* uifwk::LastUserContextImpl::sltAlive(QString) */

void __thiscall uifwk::LastUserContextImpl::sltAlive(LastUserContextImpl *this,void *param_2)

{
  uint uVar1;
  bool bVar2;
  byte bVar3;
  byte bVar4;
  undefined4 uVar5;
  LogBuffer *pLVar6;
  int *piVar7;
  int iVar8;
  int iVar9;
  void *pvVar10;
  undefined4 *local_144;
  QDBusMessage aQStack_140 [4];
  QArrayData *local_13c;
  undefined4 local_138 [2];
  undefined4 local_130;
  QArrayData *local_128 [2];
  undefined3 local_120;
  byte bStack_11d;
  int local_118 [4];
  QArrayData *local_108 [4];
  LogBuffer aLStack_f8 [204];
  int local_2c;
  
  local_2c = __stack_chk_guard;
  if (*(int *)(this + 8) == 0) {
    uVar5 = logger::qtlogging::QLogger::getInstance();
    local_108[0] = (QArrayData *)QString::fromAscii_helper("LUCS",4);
    logger::qtlogging::QLogger::log(aLStack_f8,uVar5,local_108,3);
    pLVar6 = (LogBuffer *)
             logger::LogBuffer::operator<<
                       (aLStack_f8,"virtual void uifwk::LastUserContextImpl::sltAlive(QString)");
    logger::LogBuffer::operator<<(pLVar6,"mProxy is NULL");
    logger::LogBuffer::~LogBuffer(aLStack_f8);
    if (*(int *)local_108[0] != 0) {
      if (*(int *)local_108[0] == -1) goto LAB_376ed854;
      do {
        iVar8 = *(int *)local_108[0];
        bVar2 = (bool)hasExclusiveAccess(local_108[0]);
      } while (!bVar2);
      *(int *)local_108[0] = iVar8 + -1;
      if (iVar8 + -1 != 0) goto LAB_376ed854;
    }
    QArrayData::deallocate(local_108[0],2,4);
    goto LAB_376ed854;
  }
  uVar5 = logger::qtlogging::QLogger::getInstance();
  local_128[0] = (QArrayData *)QString::fromAscii_helper("LUCS",4);
  logger::qtlogging::QLogger::log(aLStack_f8,uVar5,(QVariant *)local_128,4);
  pLVar6 = (LogBuffer *)logger::LogBuffer::operator<<(aLStack_f8,"LastUserContextImpl::sltAlive(");
  QString::toUtf8_helper((QString *)local_108);
  std::string::string((string *)local_118,(char *)(local_108[0] + *(int *)(local_108[0] + 0xc)),
                      *(uint *)(local_108[0] + 4),(allocator *)local_138);
  if (*(int *)local_108[0] == 0) {
LAB_376ed874:
    QArrayData::deallocate(local_108[0],1,4);
  }
  else if (*(int *)local_108[0] != -1) {
    do {
      iVar8 = *(int *)local_108[0];
      bVar2 = (bool)hasExclusiveAccess(local_108[0]);
    } while (!bVar2);
    *(int *)local_108[0] = iVar8 + -1;
    if (iVar8 + -1 == 0) goto LAB_376ed874;
  }
  logger::LogBuffer::operator<<(pLVar6,(string *)local_118);
  if ((allocator *)(local_118[0] + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    piVar7 = (int *)(local_118[0] + -4);
    DataMemoryBarrier(0xf);
    do {
      iVar8 = *piVar7;
      bVar2 = (bool)hasExclusiveAccess(piVar7);
    } while (!bVar2);
    *piVar7 = iVar8 + -1;
    DataMemoryBarrier(0xf);
    if (iVar8 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_118[0] + -0xc));
    }
  }
  logger::LogBuffer::operator<<(pLVar6,")");
  logger::LogBuffer::~LogBuffer(aLStack_f8);
  if (*(int *)local_128[0] == 0) {
LAB_376ed6e8:
    QArrayData::deallocate(local_128[0],2,4);
  }
  else if (*(int *)local_128[0] != -1) {
    do {
      iVar8 = *(int *)local_128[0];
      bVar2 = (bool)hasExclusiveAccess(local_128[0]);
    } while (!bVar2);
    *(int *)local_128[0] = iVar8 + -1;
    if (iVar8 + -1 == 0) goto LAB_376ed6e8;
  }
  uVar5 = *(undefined4 *)(this + 8);
  pvVar10 = *(void **)(this + 0xc);
  DataMemoryBarrier(0xf);
  if (QMetaTypeId<ClientIdentification::ClientId>::qt_metatype_id()::metatype_id == 0) {
    QMetaObject::normalizedType((char *)local_108);
    iVar8 = QMetaType::registerNormalizedType
                      ((QString *)local_108,
                       QtMetaTypePrivate::
                       QMetaTypeFunctionHelper<ClientIdentification::ClientId,true>::Destruct,
                       QtMetaTypePrivate::
                       QMetaTypeFunctionHelper<ClientIdentification::ClientId,true>::Construct,4,
                       0x103,0);
    if (*(int *)local_108[0] == 0) {
LAB_376ed9ec:
      QArrayData::deallocate(local_108[0],1,4);
    }
    else if (*(int *)local_108[0] != -1) {
      do {
        iVar9 = *(int *)local_108[0];
        bVar2 = (bool)hasExclusiveAccess(local_108[0]);
      } while (!bVar2);
      *(int *)local_108[0] = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_376ed9ec;
    }
    DataMemoryBarrier(0xf);
    QMetaTypeId<ClientIdentification::ClientId>::qt_metatype_id()::metatype_id = iVar8;
  }
  else {
  }
  QVariant::QVariant((QVariant *)local_138,
                     QMetaTypeId<ClientIdentification::ClientId>::qt_metatype_id()::metatype_id,
                     pvVar10,0);
  bVar4 = local_130._3_1_;
  uVar1 = local_130 & 0x3fffffff;
  bVar3 = local_130._3_1_ & 0x40;
  local_138[0] = 0;
  local_130 = 0x80000000;
  _local_120 = CONCAT13((byte)(uVar1 >> 0x18) | bVar3 | bVar4 & 0x80,(int3)uVar1);
  local_144 = &QListData::shared_null;
  DataMemoryBarrier(0xf);
  if (QMetaTypeId<QDBusVariant>::qt_metatype_id()::metatype_id == 0) {
    QMetaObject::normalizedType((char *)&local_13c);
    iVar8 = QMetaType::registerNormalizedType
                      (&local_13c,
                       QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusVariant,true>::Destruct,
                       QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusVariant,true>::Construct,0x10
                       ,0x103,0);
    if (*(int *)local_13c == 0) {
LAB_376eda04:
      QArrayData::deallocate(local_13c,1,4);
    }
    else if (*(int *)local_13c != -1) {
      do {
        iVar9 = *(int *)local_13c;
        bVar2 = (bool)hasExclusiveAccess(local_13c);
      } while (!bVar2);
      *(int *)local_13c = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_376eda04;
    }
    DataMemoryBarrier(0xf);
    QMetaTypeId<QDBusVariant>::qt_metatype_id()::metatype_id = iVar8;
  }
  QVariant::QVariant((QVariant *)local_108,QMetaTypeId<QDBusVariant>::qt_metatype_id()::metatype_id,
                     (QVariant *)local_128,0);
  QList<QVariant>::append((QList<QVariant> *)&local_144,(QVariant *)local_108);
  QVariant::QVariant((QVariant *)local_118,10,param_2,0);
  QList<QVariant>::append((QList<QVariant> *)&local_144,(QVariant *)local_118);
  QVariant::~QVariant((QVariant *)local_118);
  QVariant::~QVariant((QVariant *)local_108);
  local_108[0] = (QArrayData *)
                 ClientBrokerProxy::sltAlive(QDBusVariant_const&,QString_const&)::{lambda()#1}::
                 operator()()::qstring_literal;
  QDBusAbstractInterface::callWithArgumentList
            (aQStack_140,uVar5,0,(QString *)local_108,(QList<QVariant> *)&local_144);
  QDBusMessage::~QDBusMessage(aQStack_140);
  if (*(int *)local_108[0] == 0) {
LAB_376ed830:
    QArrayData::deallocate(local_108[0],2,4);
  }
  else if (*(int *)local_108[0] != -1) {
    do {
      iVar8 = *(int *)local_108[0];
      bVar2 = (bool)hasExclusiveAccess(local_108[0]);
    } while (!bVar2);
    *(int *)local_108[0] = iVar8 + -1;
    if (iVar8 + -1 == 0) goto LAB_376ed830;
  }
  QList<QVariant>::~QList((QList<QVariant> *)&local_144);
  QVariant::~QVariant((QVariant *)local_128);
  QVariant::~QVariant((QVariant *)local_138);
LAB_376ed854:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sltMainScreenActive @ 376edc1c size=1388

/* WARNING: Removing unreachable block (ram,0x376ee188) */
/* uifwk::LastUserContextImpl::sltMainScreenActive(QString) */

void __thiscall
uifwk::LastUserContextImpl::sltMainScreenActive(LastUserContextImpl *this,void *param_2)

{
  uint uVar1;
  bool bVar2;
  byte bVar3;
  byte bVar4;
  undefined4 uVar5;
  LogBuffer *pLVar6;
  int *piVar7;
  int iVar8;
  int iVar9;
  void *pvVar10;
  undefined4 *local_144;
  QDBusMessage aQStack_140 [4];
  QArrayData *local_13c;
  undefined4 local_138 [2];
  undefined4 local_130;
  QArrayData *local_128 [2];
  undefined3 local_120;
  byte bStack_11d;
  int local_118 [4];
  QArrayData *local_108 [4];
  LogBuffer aLStack_f8 [204];
  int local_2c;
  
  local_2c = __stack_chk_guard;
  if (*(int *)(this + 8) == 0) {
    uVar5 = logger::qtlogging::QLogger::getInstance();
    local_108[0] = (QArrayData *)QString::fromAscii_helper("LUCS",4);
    logger::qtlogging::QLogger::log(aLStack_f8,uVar5,local_108,3);
    pLVar6 = (LogBuffer *)
             logger::LogBuffer::operator<<
                       (aLStack_f8,
                        "virtual void uifwk::LastUserContextImpl::sltMainScreenActive(QString)");
    logger::LogBuffer::operator<<(pLVar6,"mProxy is NULL");
    logger::LogBuffer::~LogBuffer(aLStack_f8);
    if (*(int *)local_108[0] != 0) {
      if (*(int *)local_108[0] == -1) goto LAB_376edec0;
      do {
        iVar8 = *(int *)local_108[0];
        bVar2 = (bool)hasExclusiveAccess(local_108[0]);
      } while (!bVar2);
      *(int *)local_108[0] = iVar8 + -1;
      if (iVar8 + -1 != 0) goto LAB_376edec0;
    }
    QArrayData::deallocate(local_108[0],2,4);
    goto LAB_376edec0;
  }
  uVar5 = logger::qtlogging::QLogger::getInstance();
  local_128[0] = (QArrayData *)QString::fromAscii_helper("LUCS",4);
  logger::qtlogging::QLogger::log(aLStack_f8,uVar5,(QVariant *)local_128,4);
  pLVar6 = (LogBuffer *)
           logger::LogBuffer::operator<<(aLStack_f8,"LastUserContextImpl::sltMainScreenActive(");
  QString::toUtf8_helper((QString *)local_108);
  std::string::string((string *)local_118,(char *)(local_108[0] + *(int *)(local_108[0] + 0xc)),
                      *(uint *)(local_108[0] + 4),(allocator *)local_138);
  if (*(int *)local_108[0] == 0) {
LAB_376edee0:
    QArrayData::deallocate(local_108[0],1,4);
  }
  else if (*(int *)local_108[0] != -1) {
    do {
      iVar8 = *(int *)local_108[0];
      bVar2 = (bool)hasExclusiveAccess(local_108[0]);
    } while (!bVar2);
    *(int *)local_108[0] = iVar8 + -1;
    if (iVar8 + -1 == 0) goto LAB_376edee0;
  }
  logger::LogBuffer::operator<<(pLVar6,(string *)local_118);
  if ((allocator *)(local_118[0] + -0xc) != (allocator *)&std::string::_Rep::_S_empty_rep_storage) {
    piVar7 = (int *)(local_118[0] + -4);
    DataMemoryBarrier(0xf);
    do {
      iVar8 = *piVar7;
      bVar2 = (bool)hasExclusiveAccess(piVar7);
    } while (!bVar2);
    *piVar7 = iVar8 + -1;
    DataMemoryBarrier(0xf);
    if (iVar8 < 1) {
      std::string::_Rep::_M_destroy((allocator *)(local_118[0] + -0xc));
    }
  }
  logger::LogBuffer::operator<<(pLVar6,")");
  logger::LogBuffer::~LogBuffer(aLStack_f8);
  if (*(int *)local_128[0] == 0) {
LAB_376edd54:
    QArrayData::deallocate(local_128[0],2,4);
  }
  else if (*(int *)local_128[0] != -1) {
    do {
      iVar8 = *(int *)local_128[0];
      bVar2 = (bool)hasExclusiveAccess(local_128[0]);
    } while (!bVar2);
    *(int *)local_128[0] = iVar8 + -1;
    if (iVar8 + -1 == 0) goto LAB_376edd54;
  }
  uVar5 = *(undefined4 *)(this + 8);
  pvVar10 = *(void **)(this + 0xc);
  DataMemoryBarrier(0xf);
  if (QMetaTypeId<ClientIdentification::ClientId>::qt_metatype_id()::metatype_id == 0) {
    QMetaObject::normalizedType((char *)local_108);
    iVar8 = QMetaType::registerNormalizedType
                      ((QString *)local_108,
                       QtMetaTypePrivate::
                       QMetaTypeFunctionHelper<ClientIdentification::ClientId,true>::Destruct,
                       QtMetaTypePrivate::
                       QMetaTypeFunctionHelper<ClientIdentification::ClientId,true>::Construct,4,
                       0x103,0);
    if (*(int *)local_108[0] == 0) {
LAB_376ee058:
      QArrayData::deallocate(local_108[0],1,4);
    }
    else if (*(int *)local_108[0] != -1) {
      do {
        iVar9 = *(int *)local_108[0];
        bVar2 = (bool)hasExclusiveAccess(local_108[0]);
      } while (!bVar2);
      *(int *)local_108[0] = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_376ee058;
    }
    DataMemoryBarrier(0xf);
    QMetaTypeId<ClientIdentification::ClientId>::qt_metatype_id()::metatype_id = iVar8;
  }
  else {
  }
  QVariant::QVariant((QVariant *)local_138,
                     QMetaTypeId<ClientIdentification::ClientId>::qt_metatype_id()::metatype_id,
                     pvVar10,0);
  bVar4 = local_130._3_1_;
  uVar1 = local_130 & 0x3fffffff;
  bVar3 = local_130._3_1_ & 0x40;
  local_138[0] = 0;
  local_130 = 0x80000000;
  _local_120 = CONCAT13((byte)(uVar1 >> 0x18) | bVar3 | bVar4 & 0x80,(int3)uVar1);
  local_144 = &QListData::shared_null;
  DataMemoryBarrier(0xf);
  if (QMetaTypeId<QDBusVariant>::qt_metatype_id()::metatype_id == 0) {
    QMetaObject::normalizedType((char *)&local_13c);
    iVar8 = QMetaType::registerNormalizedType
                      (&local_13c,
                       QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusVariant,true>::Destruct,
                       QtMetaTypePrivate::QMetaTypeFunctionHelper<QDBusVariant,true>::Construct,0x10
                       ,0x103,0);
    if (*(int *)local_13c == 0) {
LAB_376ee070:
      QArrayData::deallocate(local_13c,1,4);
    }
    else if (*(int *)local_13c != -1) {
      do {
        iVar9 = *(int *)local_13c;
        bVar2 = (bool)hasExclusiveAccess(local_13c);
      } while (!bVar2);
      *(int *)local_13c = iVar9 + -1;
      if (iVar9 + -1 == 0) goto LAB_376ee070;
    }
    DataMemoryBarrier(0xf);
    QMetaTypeId<QDBusVariant>::qt_metatype_id()::metatype_id = iVar8;
  }
  QVariant::QVariant((QVariant *)local_108,QMetaTypeId<QDBusVariant>::qt_metatype_id()::metatype_id,
                     (QVariant *)local_128,0);
  QList<QVariant>::append((QList<QVariant> *)&local_144,(QVariant *)local_108);
  QVariant::QVariant((QVariant *)local_118,10,param_2,0);
  QList<QVariant>::append((QList<QVariant> *)&local_144,(QVariant *)local_118);
  QVariant::~QVariant((QVariant *)local_118);
  QVariant::~QVariant((QVariant *)local_108);
  local_108[0] = (QArrayData *)
                 ClientBrokerProxy::sltMainScreenActive(QDBusVariant_const&,QString_const&)::
                 {lambda()#1}::operator()()::qstring_literal;
  QDBusAbstractInterface::callWithArgumentList
            (aQStack_140,uVar5,0,(QString *)local_108,(QList<QVariant> *)&local_144);
  QDBusMessage::~QDBusMessage(aQStack_140);
  if (*(int *)local_108[0] == 0) {
LAB_376ede9c:
    QArrayData::deallocate(local_108[0],2,4);
  }
  else if (*(int *)local_108[0] != -1) {
    do {
      iVar8 = *(int *)local_108[0];
      bVar2 = (bool)hasExclusiveAccess(local_108[0]);
    } while (!bVar2);
    *(int *)local_108[0] = iVar8 + -1;
    if (iVar8 + -1 == 0) goto LAB_376ede9c;
  }
  QList<QVariant>::~QList((QList<QVariant> *)&local_144);
  QVariant::~QVariant((QVariant *)local_128);
  QVariant::~QVariant((QVariant *)local_138);
LAB_376edec0:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sltLUCEnable @ 376f3008 size=388

/* uifwk::InternalAppImpl::sltLUCEnable() */

void __thiscall uifwk::InternalAppImpl::sltLUCEnable(InternalAppImpl *this)

{
  bool bVar1;
  undefined4 uVar2;
  LogBuffer *this_00;
  int iVar3;
  undefined4 *local_f4;
  QArrayData *local_f0;
  QArrayData *local_ec;
  LogBuffer aLStack_e8 [204];
  int local_1c;
  
  local_1c = __stack_chk_guard;
  if (*(int *)(this + 8) == 0) {
    uVar2 = logger::qtlogging::QLogger::getInstance();
    local_ec = (QArrayData *)QString::fromAscii_helper("IApS",4);
    logger::qtlogging::QLogger::log(aLStack_e8,uVar2,&local_ec,3);
    this_00 = (LogBuffer *)
              logger::LogBuffer::operator<<
                        (aLStack_e8,"virtual void uifwk::InternalAppImpl::sltLUCEnable()");
    logger::LogBuffer::operator<<(this_00,"mDBusProxy is NULL");
    logger::LogBuffer::~LogBuffer(aLStack_e8);
    if (*(int *)local_ec != 0) {
      if (*(int *)local_ec == -1) goto LAB_376f30b0;
      do {
        iVar3 = *(int *)local_ec;
        bVar1 = (bool)hasExclusiveAccess(local_ec);
      } while (!bVar1);
      *(int *)local_ec = iVar3 + -1;
      if (iVar3 + -1 != 0) goto LAB_376f30b0;
    }
    QArrayData::deallocate(local_ec,2,4);
    goto LAB_376f30b0;
  }
  local_f4 = &QListData::shared_null;
  local_f0 = (QArrayData *)
             ClientBrokerProxy::sltLUCEnable()::{lambda()#1}::operator()()::qstring_literal;
  QDBusAbstractInterface::callWithArgumentList
            ((QDBusMessage *)&local_ec,*(int *)(this + 8),0,&local_f0,(QList<QVariant> *)&local_f4);
  QDBusMessage::~QDBusMessage((QDBusMessage *)&local_ec);
  if (*(int *)local_f0 == 0) {
LAB_376f30cc:
    QArrayData::deallocate(local_f0,2,4);
  }
  else if (*(int *)local_f0 != -1) {
    do {
      iVar3 = *(int *)local_f0;
      bVar1 = (bool)hasExclusiveAccess(local_f0);
    } while (!bVar1);
    *(int *)local_f0 = iVar3 + -1;
    if (iVar3 + -1 == 0) goto LAB_376f30cc;
  }
  QList<QVariant>::~QList((QList<QVariant> *)&local_f4);
LAB_376f30b0:
  if (local_1c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== sgnShowMainScreen @ 376fbbdc size=104

/* uifwk::ILastUserContext::sgnShowMainScreen(QString, unsigned int) */

void __thiscall
uifwk::ILastUserContext::sgnShowMainScreen
          (ILastUserContext *this,undefined4 param_2,undefined4 param_3)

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
  local_1c = param_2;
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,&local_20);
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



