//==== ~LastUserContextImpl @ 376ed1ec size=88

/* uifwk::LastUserContextImpl::~LastUserContextImpl() */

void __thiscall uifwk::LastUserContextImpl::~LastUserContextImpl(LastUserContextImpl *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_3770e480;
  QObject::~QObject((QObject *)this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~LastUserContextImpl @ 376ed250 size=80

/* uifwk::LastUserContextImpl::~LastUserContextImpl() */

void __thiscall uifwk::LastUserContextImpl::~LastUserContextImpl(LastUserContextImpl *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  ~LastUserContextImpl(this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== LastUserContextImpl @ 376ed3b0 size=440

/* uifwk::LastUserContextImpl::LastUserContextImpl(ClientBrokerProxy*,
   ClientIdentification::ClientId const&) */

void __thiscall
uifwk::LastUserContextImpl::LastUserContextImpl
          (LastUserContextImpl *this,ClientBrokerProxy *param_1,ClientId *param_2)

{
  undefined4 *puVar1;
  undefined4 uVar2;
  Connection aCStack_4c [4];
  Connection aCStack_48 [4];
  code *local_44;
  undefined4 local_40;
  code *local_3c;
  undefined4 local_38;
  code *local_34;
  undefined4 local_30;
  code *local_2c;
  undefined4 local_28;
  int local_24;
  
  *(undefined4 *)(this + 4) = 0;
  local_24 = __stack_chk_guard;
  *(undefined4 *)this = 0;
  QObject::QObject((QObject *)this,(QObject *)0x0);
  *(ClientId **)(this + 0xc) = param_2;
  *(undefined ***)this = &PTR_metaObject_3770e070;
  *(ClientBrokerProxy **)(this + 8) = param_1;
  if (param_1 != (ClientBrokerProxy *)0x0) {
    local_44 = ClientBrokerProxy::sgnShowMainScreen;
    local_40 = 0;
    local_3c = ILastUserContext::sgnShowMainScreen;
    local_38 = 0;
    puVar1 = operator_new(0x10);
    *puVar1 = 1;
    puVar1[2] = local_3c;
    puVar1[1] = QtPrivate::
                QSlotObject<void(uifwk::ILastUserContext::*)(QString,unsigned_int),QtPrivate::List<QString_const&,unsigned_int>,void>
                ::impl;
    puVar1[3] = local_38;
    QObject::connectImpl
              (aCStack_4c,param_1,&local_44,this,&local_3c,puVar1,0,0,
               &ClientBrokerProxy::staticMetaObject);
    QMetaObject::Connection::~Connection(aCStack_4c);
    uVar2 = *(undefined4 *)(this + 8);
    local_34 = QObject::destroyed;
    local_30 = 0;
    local_2c = sltProxyDestroyed;
    local_28 = 0;
    puVar1 = operator_new(0x10);
    *puVar1 = 1;
    puVar1[2] = local_2c;
    puVar1[1] = QtPrivate::QSlotObject<void(uifwk::LastUserContextImpl::*)(),QtPrivate::List<>,void>
                ::impl;
    puVar1[3] = local_28;
    QObject::connectImpl
              (aCStack_48,uVar2,&local_34,this,&local_2c,puVar1,1,0,&QObject::staticMetaObject);
    QMetaObject::Connection::~Connection(aCStack_48);
  }
  if (local_24 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~InternalAppImpl @ 376f09f0 size=276

/* uifwk::InternalAppImpl::~InternalAppImpl() */

void __thiscall uifwk::InternalAppImpl::~InternalAppImpl(InternalAppImpl *this)

{
  bool bVar1;
  undefined4 uVar2;
  LogBuffer *this_00;
  int iVar3;
  QArrayData *local_ec;
  LogBuffer aLStack_e8 [204];
  int local_1c;
  
  local_1c = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_3770e688;
  uVar2 = logger::qtlogging::QLogger::getInstance();
  local_ec = (QArrayData *)QString::fromAscii_helper("IApS",4);
  logger::qtlogging::QLogger::log(aLStack_e8,uVar2,&local_ec,4);
  this_00 = (LogBuffer *)
            logger::LogBuffer::operator<<
                      (aLStack_e8,"virtual uifwk::InternalAppImpl::~InternalAppImpl()");
  logger::LogBuffer::operator<<(this_00,"dtor");
  logger::LogBuffer::~LogBuffer(aLStack_e8);
  if (*(int *)local_ec != 0) {
    if (*(int *)local_ec == -1) goto LAB_376f0a98;
    do {
      iVar3 = *(int *)local_ec;
      bVar1 = (bool)hasExclusiveAccess(local_ec);
    } while (!bVar1);
    *(int *)local_ec = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_376f0a98;
  }
  QArrayData::deallocate(local_ec,2,4);
LAB_376f0a98:
  SettingsSharedMemory::~SettingsSharedMemory((SettingsSharedMemory *)(this + 0x10));
  *(undefined ***)this = &PTR_metaObject_3770e5e8;
  QObject::~QObject((QObject *)this);
  if (local_1c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~InternalAppImpl @ 376f0b20 size=80

/* uifwk::InternalAppImpl::~InternalAppImpl() */

void __thiscall uifwk::InternalAppImpl::~InternalAppImpl(InternalAppImpl *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  ~InternalAppImpl(this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== InternalAppImpl @ 376f1f9c size=1672

/* uifwk::InternalAppImpl::InternalAppImpl(ClientBrokerProxy&, ClientIdentification::ClientId&) */

void __thiscall
uifwk::InternalAppImpl::InternalAppImpl
          (InternalAppImpl *this,ClientBrokerProxy *param_1,ClientId *param_2)

{
  bool bVar1;
  undefined4 uVar2;
  undefined4 *puVar3;
  int iVar4;
  Connection aCStack_1ac [4];
  Connection aCStack_1a8 [4];
  Connection aCStack_1a4 [4];
  Connection aCStack_1a0 [4];
  Connection aCStack_19c [4];
  Connection aCStack_198 [4];
  Connection aCStack_194 [4];
  Connection aCStack_190 [4];
  Connection aCStack_18c [4];
  code *local_188;
  undefined4 local_184;
  code *local_180;
  undefined4 local_17c;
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
  QArrayData *local_100;
  undefined4 local_fc;
  LogBuffer aLStack_f8 [204];
  int local_2c;
  
  *(undefined4 *)(this + 4) = 0;
  local_2c = __stack_chk_guard;
  *(undefined4 *)this = 0;
  QObject::QObject((QObject *)this,(QObject *)0x0);
  *(ClientBrokerProxy **)(this + 8) = param_1;
  *(ClientId **)(this + 0xc) = param_2;
  *(undefined ***)this = &PTR_metaObject_3770e688;
  SettingsSharedMemory::SettingsSharedMemory((SettingsSharedMemory *)(this + 0x10));
  uVar2 = logger::qtlogging::QLogger::getInstance();
  local_100 = (QArrayData *)QString::fromAscii_helper("IApS",4);
  logger::qtlogging::QLogger::log(aLStack_f8,uVar2,&local_100,4);
  logger::LogBuffer::operator<<(aLStack_f8,"InternalAppImpl ctor");
  logger::LogBuffer::~LogBuffer(aLStack_f8);
  if (*(int *)local_100 != 0) {
    if (*(int *)local_100 == -1) goto LAB_376f2078;
    do {
      iVar4 = *(int *)local_100;
      bVar1 = (bool)hasExclusiveAccess(local_100);
    } while (!bVar1);
    *(int *)local_100 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_376f2078;
  }
  QArrayData::deallocate(local_100,2,4);
LAB_376f2078:
  iVar4 = *(int *)(this + 8);
  if (iVar4 != 0) {
    local_188 = ClientBrokerProxy::sgnShowInternalPanel;
    local_184 = 0;
    local_180 = sltEmitShowPanel;
    local_17c = 0;
    puVar3 = operator_new(0x10);
    *puVar3 = 1;
    puVar3[2] = local_180;
    puVar3[3] = local_17c;
    puVar3[1] = QtPrivate::
                QSlotObject<void(uifwk::InternalAppImpl::*)(int),QtPrivate::List<int>,void>::impl;
    QObject::connectImpl
              (aCStack_1ac,iVar4,&local_188,this,&local_180,puVar3,0,0,
               &ClientBrokerProxy::staticMetaObject);
    QMetaObject::Connection::~Connection(aCStack_1ac);
    uVar2 = *(undefined4 *)(this + 8);
    local_178 = ClientBrokerProxy::sgnHideInternalPanel;
    local_174 = 0;
    local_170 = sltEmitHidePanel;
    local_16c = 0;
    puVar3 = operator_new(0x10);
    puVar3[3] = local_16c;
    puVar3[2] = local_170;
    puVar3[1] = QtPrivate::
                QSlotObject<void(uifwk::InternalAppImpl::*)(int),QtPrivate::List<int>,void>::impl;
    *puVar3 = 1;
    QObject::connectImpl
              (aCStack_1a8,uVar2,&local_178,this,&local_170,puVar3,0,0,
               &ClientBrokerProxy::staticMetaObject);
    QMetaObject::Connection::~Connection(aCStack_1a8);
    uVar2 = *(undefined4 *)(this + 8);
    local_168 = ClientBrokerProxy::sgnShowStatusLineGroup;
    local_164 = 0;
    local_160 = sltEmitShowStatusLineGroup;
    local_15c = 0;
    puVar3 = operator_new(0x10);
    *puVar3 = 1;
    puVar3[2] = local_160;
    puVar3[3] = local_15c;
    puVar3[1] = QtPrivate::
                QSlotObject<void(uifwk::InternalAppImpl::*)(QDBusVariant,int,QString),QtPrivate::List<QDBusVariant_const&,int,QString_const&>,void>
                ::impl;
    QObject::connectImpl
              (aCStack_1a4,uVar2,&local_168,this,&local_160,puVar3,0,0,
               &ClientBrokerProxy::staticMetaObject);
    QMetaObject::Connection::~Connection(aCStack_1a4);
    uVar2 = *(undefined4 *)(this + 8);
    local_158 = ClientBrokerProxy::sgnRemoveStatusLineGroups;
    local_154 = 0;
    local_150 = sltEmitRemoveStatusLineGroups;
    local_14c = 0;
    puVar3 = operator_new(0x10);
    *puVar3 = 1;
    puVar3[2] = local_150;
    puVar3[3] = local_14c;
    puVar3[1] = QtPrivate::
                QSlotObject<void(uifwk::InternalAppImpl::*)(QDBusVariant),QtPrivate::List<QDBusVariant_const&>,void>
                ::impl;
    QObject::connectImpl
              (aCStack_1a0,uVar2,&local_158,this,&local_150,puVar3,0,0,
               &ClientBrokerProxy::staticMetaObject);
    QMetaObject::Connection::~Connection(aCStack_1a0);
    uVar2 = *(undefined4 *)(this + 8);
    local_148 = ClientBrokerProxy::sgnRemoveStatusLineGroup;
    local_144 = 0;
    local_140 = sltEmitRemoveStatusLineGroup;
    local_13c = 0;
    puVar3 = operator_new(0x10);
    puVar3[3] = local_13c;
    puVar3[2] = local_140;
    puVar3[1] = QtPrivate::
                QSlotObject<void(uifwk::InternalAppImpl::*)(QDBusVariant,int,QString),QtPrivate::List<QDBusVariant_const&,int,QString_const&>,void>
                ::impl;
    *puVar3 = 1;
    QObject::connectImpl
              (aCStack_19c,uVar2,&local_148,this,&local_140,puVar3,0,0,
               &ClientBrokerProxy::staticMetaObject);
    QMetaObject::Connection::~Connection(aCStack_19c);
    uVar2 = *(undefined4 *)(this + 8);
    local_138 = ClientBrokerProxy::sgnSetSettingsValues;
    local_134 = 0;
    local_130 = sltSettingsValueChanged;
    local_12c = 0;
    puVar3 = operator_new(0x10);
    *puVar3 = 1;
    puVar3[2] = local_130;
    puVar3[3] = local_12c;
    puVar3[1] = QtPrivate::
                QSlotObject<void(uifwk::InternalAppImpl::*)(QDBusVariant,QDBusVariant),QtPrivate::List<QDBusVariant_const&,QDBusVariant_const&>,void>
                ::impl;
    QObject::connectImpl
              (aCStack_198,uVar2,&local_138,this,&local_130,puVar3,0,0,
               &ClientBrokerProxy::staticMetaObject);
    QMetaObject::Connection::~Connection(aCStack_198);
    uVar2 = *(undefined4 *)(this + 8);
    local_128 = QObject::destroyed;
    local_124 = 0;
    local_120 = sltProxyDestroyed;
    local_11c = 0;
    puVar3 = operator_new(0x10);
    *puVar3 = 1;
    puVar3[2] = local_120;
    puVar3[3] = local_11c;
    puVar3[1] = QtPrivate::QSlotObject<void(uifwk::InternalAppImpl::*)(),QtPrivate::List<>,void>::
                impl;
    QObject::connectImpl
              (aCStack_194,uVar2,&local_128,this,&local_120,puVar3,1,0,&QObject::staticMetaObject);
    QMetaObject::Connection::~Connection(aCStack_194);
    uVar2 = *(undefined4 *)(this + 8);
    local_118 = ClientBrokerProxy::sgnUpdatePrivacyDisclaimer;
    local_114 = 0;
    local_110 = IInternalApp::sgnUpdatePrivacyDisclaimer;
    local_10c = 0;
    puVar3 = operator_new(0x10);
    *puVar3 = 1;
    puVar3[2] = local_110;
    puVar3[3] = local_10c;
    puVar3[1] = QtPrivate::
                QSlotObject<void(uifwk::IInternalApp::*)(bool),QtPrivate::List<bool>,void>::impl;
    QObject::connectImpl
              (aCStack_190,uVar2,&local_118,this,&local_110,puVar3,0,0,
               &ClientBrokerProxy::staticMetaObject);
    QMetaObject::Connection::~Connection(aCStack_190);
    uVar2 = *(undefined4 *)(this + 8);
    local_108 = ClientBrokerProxy::sgnNotifyHKAction;
    local_104 = 0;
    local_100 = (QArrayData *)sltNotifyHKAction;
    local_fc = 0;
    puVar3 = operator_new(0x10);
    *puVar3 = 1;
    puVar3[2] = local_100;
    puVar3[3] = local_fc;
    puVar3[1] = QtPrivate::
                QSlotObject<void(uifwk::InternalAppImpl::*)(bool,bool),QtPrivate::List<bool,bool>,void>
                ::impl;
    QObject::connectImpl
              (aCStack_18c,uVar2,&local_108,this,&local_100,puVar3,0,0,
               &ClientBrokerProxy::staticMetaObject);
    QMetaObject::Connection::~Connection(aCStack_18c);
  }
  QTimer::singleShot(0,(QObject *)this,"1sltSendInitialNotifications()");
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~ILastUserContext @ 376fbef8 size=88

/* uifwk::ILastUserContext::~ILastUserContext() */

void __thiscall uifwk::ILastUserContext::~ILastUserContext(ILastUserContext *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_3770e480;
  QObject::~QObject((QObject *)this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~ILastUserContext @ 376fbf5c size=96

/* uifwk::ILastUserContext::~ILastUserContext() */

void __thiscall uifwk::ILastUserContext::~ILastUserContext(ILastUserContext *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_3770e480;
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



