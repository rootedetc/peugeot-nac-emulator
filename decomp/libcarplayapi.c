// decompiled from: libcarplayapi.so.1.0.0 arch=ARM/little/32/v8
//==== _init @ 379f28f8 size=12

int _init(EVP_PKEY_CTX *ctx)

{
  int iVar1;
  
  iVar1 = entry();
  return iVar1;
}



//==== entry @ 379f2c30 size=40

/* WARNING: Removing unreachable block (ram,0x379f2c44) */

void processEntry entry(void)

{
  __gmon_start__();
  return;
}



//==== FUN_379f2c54 @ 379f2c54 size=68

/* WARNING: Removing unreachable block (ram,0x379f2c80) */
/* WARNING: Removing unreachable block (ram,0x379f2c8c) */
/* WARNING: Removing unreachable block (ram,0x379f2c90) */

void FUN_379f2c54(void)

{
  return;
}



//==== _FINI_0 @ 379f2d04 size=84

void _FINI_0(void)

{
  if (__bss_start == '\0') {
    __cxa_finalize(DAT_379feab8);
    FUN_379f2c54();
    __bss_start = 1;
    return;
  }
  return;
}



//==== _INIT_0 @ 379f2d6c size=136

/* WARNING: Removing unreachable block (ram,0x379f2cd8) */
/* WARNING: Removing unreachable block (ram,0x379f2ce4) */
/* WARNING: Removing unreachable block (ram,0x379f2ce8) */

void _INIT_0(void)

{
  if (DAT_379fe6c4 != 0) {
    _Jv_RegisterClasses();
  }
  return;
}



//==== ~CarPlayApi @ 379f2db4 size=168

/* CarPlayApi::~CarPlayApi() */

void __thiscall CarPlayApi::~CarPlayApi(CarPlayApi *this)

{
  bool bVar1;
  int iVar2;
  QArrayData *pQVar3;
  int iVar4;
  
  iVar2 = __stack_chk_guard;
  pQVar3 = *(QArrayData **)(this + 0xc);
  iVar4 = *(int *)pQVar3;
  *(undefined ***)this = &PTR_metaObject_379fe6e0;
  if (iVar4 != 0) {
    if (iVar4 == -1) goto LAB_379f2e08;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_379f2e08;
    pQVar3 = *(QArrayData **)(this + 0xc);
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_379f2e08:
  QObject::~QObject((QObject *)this);
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~CarPlayApi @ 379f2e74 size=80

/* CarPlayApi::~CarPlayApi() */

void __thiscall CarPlayApi::~CarPlayApi(CarPlayApi *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  ~CarPlayApi(this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== CarPlayApi @ 379f2ecc size=136

/* CarPlayApi::CarPlayApi(QObject*) */

void __thiscall CarPlayApi::CarPlayApi(CarPlayApi *this,QObject *param_1)

{
  int iVar1;
  int iVar2;
  
  iVar1 = __stack_chk_guard;
  QObject::QObject((QObject *)this,param_1);
  iVar2 = __stack_chk_guard;
  *(undefined4 *)(this + 8) = 0;
  *(undefined ***)this = &PTR_metaObject_379fe6e0;
  this[0x10] = (CarPlayApi)0x0;
  this[0x11] = (CarPlayApi)0x0;
  *(undefined4 **)(this + 0xc) = &QArrayData::shared_null;
  this[0x12] = (CarPlayApi)0x0;
  *(undefined4 *)(this + 0x14) = 0;
  *(undefined4 *)(this + 0x18) = 0;
  *(undefined4 *)(this + 0x1c) = 0;
  *(undefined4 *)(this + 0x20) = 0;
  if (iVar1 != iVar2) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== instance @ 379f2f64 size=124

/* CarPlayApi::instance() */

void CarPlayApi::instance(void)

{
  int iVar1;
  CarPlayApi *this;
  
  iVar1 = __stack_chk_guard;
  if (DAT_379feac0 == (CarPlayApi *)0x0) {
    this = operator_new(0x24);
    CarPlayApi(this,(QObject *)0x0);
    DAT_379feac0 = this;
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== isHDScreen @ 379f2ffc size=64

/* WARNING: Removing unreachable block (ram,0x379f3038) */
/* CarPlayApi::isHDScreen() const */

void __thiscall CarPlayApi::isHDScreen(CarPlayApi *this)

{
  return;
}



//==== setIsHDScreen @ 379f3044 size=64

/* WARNING: Removing unreachable block (ram,0x379f3080) */
/* CarPlayApi::setIsHDScreen(bool) */

void __thiscall CarPlayApi::setIsHDScreen(CarPlayApi *this,bool param_1)

{
  this[0x11] = (CarPlayApi)param_1;
  return;
}



//==== setLowerLayer @ 379f308c size=64

/* WARNING: Removing unreachable block (ram,0x379f30c8) */
/* CarPlayApi::setLowerLayer(CarPlayApiLowerLayer*) */

void __thiscall CarPlayApi::setLowerLayer(CarPlayApi *this,CarPlayApiLowerLayer *param_1)

{
  *(CarPlayApiLowerLayer **)(this + 8) = param_1;
  return;
}



//==== connectedDeviceFriendlyName @ 379f30d4 size=104

/* CarPlayApi::connectedDeviceFriendlyName() const */

void CarPlayApi::connectedDeviceFriendlyName(void)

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



//==== setConnectedDeviceFriendlyName @ 379f3144 size=132

/* CarPlayApi::setConnectedDeviceFriendlyName(QString) */

void __thiscall CarPlayApi::setConnectedDeviceFriendlyName(CarPlayApi *this,QString *param_2)

{
  int iVar1;
  int iVar2;
  
  iVar1 = __stack_chk_guard;
  iVar2 = operator==((QString *)(this + 0xc),param_2);
  if (iVar2 == 0) {
    QString::operator=((QString *)(this + 0xc),param_2);
    if (iVar1 == __stack_chk_guard) {
      connectedDeviceFriendlyNameChanged(this);
      return;
    }
  }
  else if (iVar1 == __stack_chk_guard) {
    return;
  }
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail();
}



//==== climateAvailability @ 379f31d0 size=64

/* WARNING: Removing unreachable block (ram,0x379f320c) */
/* CarPlayApi::climateAvailability() const */

void __thiscall CarPlayApi::climateAvailability(CarPlayApi *this)

{
  return;
}



//==== setClimateAvailability @ 379f3218 size=64

/* WARNING: Removing unreachable block (ram,0x379f3254) */
/* CarPlayApi::setClimateAvailability(bool) */

void __thiscall CarPlayApi::setClimateAvailability(CarPlayApi *this,bool param_1)

{
  this[0x10] = (CarPlayApi)param_1;
  return;
}



//==== mirroringPrivacyRestriction @ 379f3260 size=64

/* WARNING: Removing unreachable block (ram,0x379f329c) */
/* CarPlayApi::mirroringPrivacyRestriction() const */

void __thiscall CarPlayApi::mirroringPrivacyRestriction(CarPlayApi *this)

{
  return;
}



//==== setMirroringPrivacyRestriction @ 379f32a8 size=104

/* WARNING: Removing unreachable block (ram,0x379f330c) */
/* CarPlayApi::setMirroringPrivacyRestriction(bool) */

void __thiscall CarPlayApi::setMirroringPrivacyRestriction(CarPlayApi *this,bool param_1)

{
  if (this[0x12] == (CarPlayApi)param_1) {
    return;
  }
  this[0x12] = (CarPlayApi)param_1;
  mirroringPrivacyRestrictionChanged(this);
  return;
}



//==== approveGPSDataAccess @ 379f3318 size=84

/* CarPlayApi::approveGPSDataAccess(bool) */

void CarPlayApi::approveGPSDataAccess(bool param_1)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  if (*(int **)(param_1 + 8) != (int *)0x0) {
    (**(code **)(**(int **)(param_1 + 8) + 0x30))();
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== mirroringStartX @ 379f3374 size=64

/* WARNING: Removing unreachable block (ram,0x379f33b0) */
/* CarPlayApi::mirroringStartX() const */

void __thiscall CarPlayApi::mirroringStartX(CarPlayApi *this)

{
  return;
}



//==== setMirroringStartX @ 379f33bc size=104

/* WARNING: Removing unreachable block (ram,0x379f3420) */
/* CarPlayApi::setMirroringStartX(int) */

void __thiscall CarPlayApi::setMirroringStartX(CarPlayApi *this,int param_1)

{
  if (*(int *)(this + 0x14) == param_1) {
    return;
  }
  *(int *)(this + 0x14) = param_1;
  mirroringStartX(this);
  return;
}



//==== mirroringStartY @ 379f342c size=64

/* WARNING: Removing unreachable block (ram,0x379f3468) */
/* CarPlayApi::mirroringStartY() const */

void __thiscall CarPlayApi::mirroringStartY(CarPlayApi *this)

{
  return;
}



//==== setMirroringStartY @ 379f3474 size=104

/* WARNING: Removing unreachable block (ram,0x379f34d8) */
/* CarPlayApi::setMirroringStartY(int) */

void __thiscall CarPlayApi::setMirroringStartY(CarPlayApi *this,int param_1)

{
  if (*(int *)(this + 0x18) == param_1) {
    return;
  }
  *(int *)(this + 0x18) = param_1;
  mirroringStartY(this);
  return;
}



//==== mirroringWidth @ 379f34e4 size=64

/* WARNING: Removing unreachable block (ram,0x379f3520) */
/* CarPlayApi::mirroringWidth() const */

void __thiscall CarPlayApi::mirroringWidth(CarPlayApi *this)

{
  return;
}



//==== setMirroringWidth @ 379f352c size=104

/* WARNING: Removing unreachable block (ram,0x379f3590) */
/* CarPlayApi::setMirroringWidth(int) */

void __thiscall CarPlayApi::setMirroringWidth(CarPlayApi *this,int param_1)

{
  if (*(int *)(this + 0x1c) == param_1) {
    return;
  }
  *(int *)(this + 0x1c) = param_1;
  mirroringWidth(this);
  return;
}



//==== mirroringHeight @ 379f359c size=64

/* WARNING: Removing unreachable block (ram,0x379f35d8) */
/* CarPlayApi::mirroringHeight() const */

void __thiscall CarPlayApi::mirroringHeight(CarPlayApi *this)

{
  return;
}



//==== setMirroringHeight @ 379f35e4 size=104

/* WARNING: Removing unreachable block (ram,0x379f3648) */
/* CarPlayApi::setMirroringHeight(int) */

void __thiscall CarPlayApi::setMirroringHeight(CarPlayApi *this,int param_1)

{
  if (*(int *)(this + 0x20) == param_1) {
    return;
  }
  *(int *)(this + 0x20) = param_1;
  mirroringHeight(this);
  return;
}



//==== setPrivacyOff @ 379f3654 size=84

/* CarPlayApi::setPrivacyOff() */

void __thiscall CarPlayApi::setPrivacyOff(CarPlayApi *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  if (*(int **)(this + 8) != (int *)0x0) {
    (**(code **)(**(int **)(this + 8) + 0x34))();
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== setPrivacyOn @ 379f36b0 size=84

/* CarPlayApi::setPrivacyOn() */

void __thiscall CarPlayApi::setPrivacyOn(CarPlayApi *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  if (*(int **)(this + 8) != (int *)0x0) {
    (**(code **)(**(int **)(this + 8) + 0x38))();
  }
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== introspection @ 379f370c size=4488

/* CarPlayApiTest::introspection(QObject*) */

void CarPlayApiTest::introspection(QObject *param_1)

{
  bool bVar1;
  int iVar2;
  char *pcVar3;
  undefined4 uVar4;
  undefined4 *in_r2;
  int iVar5;
  int iVar6;
  QArrayData *pQVar7;
  int local_d8;
  QArrayData *local_c4;
  QArrayData *local_c0;
  QArrayData *local_bc;
  QArrayData *local_b8;
  QArrayData *local_b4;
  QArrayData *local_b0;
  QArrayData *local_ac;
  QArrayData *local_a8;
  QArrayData *local_a4;
  QArrayData *local_a0;
  QArrayData *local_9c;
  QArrayData *local_98;
  QArrayData *local_94;
  QArrayData *local_90;
  QArrayData *local_8c;
  QArrayData *local_88;
  QArrayData *local_84;
  QArrayData *local_80;
  QArrayData *local_7c;
  QArrayData *local_78;
  QArrayData *local_74;
  QArrayData *local_70;
  QArrayData *local_6c;
  QArrayData *local_68;
  QArrayData *local_64;
  QArrayData *local_60;
  QArrayData *local_5c;
  QArrayData *local_58;
  QArrayData *local_54;
  QArrayData *local_50;
  QArrayData *local_4c;
  QArrayData *local_48;
  QArrayData *local_44;
  QArrayData *local_40 [5];
  int local_2c;
  
  local_2c = __stack_chk_guard;
  local_c4 = (QArrayData *)&QArrayData::shared_null;
  if (in_r2 == (undefined4 *)0x0) {
    QString::fromUtf8_helper((char *)param_1,0x379f5b38);
LAB_379f47f0:
    iVar6 = *(int *)local_c4;
  }
  else {
    (**(code **)*in_r2)();
    QString::fromUtf8_helper((char *)&local_c0,0x379f5b60);
    QString::append((QString *)&local_c4);
    if (*(int *)local_c0 == 0) {
LAB_379f48c0:
      QArrayData::deallocate(local_c0,2,4);
    }
    else if (*(int *)local_c0 != -1) {
      do {
        iVar6 = *(int *)local_c0;
        bVar1 = (bool)hasExclusiveAccess(local_c0);
      } while (!bVar1);
      *(int *)local_c0 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_379f48c0;
    }
    for (iVar6 = QMetaObject::propertyOffset(); iVar2 = QMetaObject::propertyCount(), iVar6 < iVar2;
        iVar6 = iVar6 + 1) {
      QString::fromUtf8_helper((char *)&local_bc,0x379f5b74);
      QString::append((QString *)&local_c4);
      if (*(int *)local_bc == 0) {
LAB_379f3844:
        QArrayData::deallocate(local_bc,2,4);
      }
      else if (*(int *)local_bc != -1) {
        do {
          iVar2 = *(int *)local_bc;
          bVar1 = (bool)hasExclusiveAccess(local_bc);
        } while (!bVar1);
        *(int *)local_bc = iVar2 + -1;
        if (iVar2 + -1 == 0) goto LAB_379f3844;
      }
      QMetaObject::property((int)local_40);
      QString::fromUtf8_helper((char *)&local_b8,0x379f5b78);
      QString::append((QString *)&local_c4);
      if (*(int *)local_b8 == 0) {
LAB_379f3894:
        QArrayData::deallocate(local_b8,2,4);
      }
      else if (*(int *)local_b8 != -1) {
        do {
          iVar2 = *(int *)local_b8;
          bVar1 = (bool)hasExclusiveAccess(local_b8);
        } while (!bVar1);
        *(int *)local_b8 = iVar2 + -1;
        if (iVar2 + -1 == 0) goto LAB_379f3894;
      }
      pcVar3 = (char *)QMetaProperty::name();
      if (pcVar3 != (char *)0x0) {
        strlen(pcVar3);
      }
      QString::fromUtf8_helper((char *)&local_b4,(int)pcVar3);
      QString::append((QString *)&local_c4);
      if (*(int *)local_b4 == 0) {
LAB_379f38e8:
        QArrayData::deallocate(local_b4,2,4);
      }
      else if (*(int *)local_b4 != -1) {
        do {
          iVar2 = *(int *)local_b4;
          bVar1 = (bool)hasExclusiveAccess(local_b4);
        } while (!bVar1);
        *(int *)local_b4 = iVar2 + -1;
        if (iVar2 + -1 == 0) goto LAB_379f38e8;
      }
      QString::fromUtf8_helper((char *)&local_b0,0x379f5b84);
      QString::append((QString *)&local_c4);
      if (*(int *)local_b0 == 0) {
LAB_379f3924:
        QArrayData::deallocate(local_b0,2,4);
      }
      else if (*(int *)local_b0 != -1) {
        do {
          iVar2 = *(int *)local_b0;
          bVar1 = (bool)hasExclusiveAccess(local_b0);
        } while (!bVar1);
        *(int *)local_b0 = iVar2 + -1;
        if (iVar2 + -1 == 0) goto LAB_379f3924;
      }
      QString::fromUtf8_helper((char *)&local_ac,0x379f5b88);
      QString::append((QString *)&local_c4);
      if (*(int *)local_ac == 0) {
LAB_379f3960:
        QArrayData::deallocate(local_ac,2,4);
      }
      else if (*(int *)local_ac != -1) {
        do {
          iVar2 = *(int *)local_ac;
          bVar1 = (bool)hasExclusiveAccess(local_ac);
        } while (!bVar1);
        *(int *)local_ac = iVar2 + -1;
        if (iVar2 + -1 == 0) goto LAB_379f3960;
      }
      uVar4 = QMetaProperty::type();
      switch(uVar4) {
      case 1:
        QString::fromUtf8_helper((char *)&local_a8,0x379f5b94);
        QString::append((QString *)&local_c4);
        pQVar7 = local_a8;
        if (*(int *)local_a8 != 0) {
          if (*(int *)local_a8 != -1) {
            do {
              iVar2 = *(int *)local_a8;
              bVar1 = (bool)hasExclusiveAccess(local_a8);
            } while (!bVar1);
            *(int *)local_a8 = iVar2 + -1;
            if (iVar2 + -1 == 0) {
              QArrayData::deallocate(local_a8,2,4);
            }
          }
          break;
        }
        goto LAB_379f3b50;
      case 2:
        goto LAB_379f3bcc;
      case 3:
        goto LAB_379f3bcc;
      case 4:
        goto LAB_379f3bcc;
      case 5:
        goto LAB_379f3bcc;
      case 6:
LAB_379f3bcc:
        iVar2 = QMetaProperty::isEnumType();
        if (iVar2 == 0) {
          QString::fromUtf8_helper((char *)&local_a0,0x379f5ba8);
          QString::append((QString *)&local_c4);
          pQVar7 = local_a0;
          if (*(int *)local_a0 == 0) goto LAB_379f3b50;
          if (*(int *)local_a0 != -1) {
            do {
              iVar2 = *(int *)local_a0;
              bVar1 = (bool)hasExclusiveAccess(local_a0);
            } while (!bVar1);
            *(int *)local_a0 = iVar2 + -1;
            if (iVar2 + -1 == 0) {
              QArrayData::deallocate(local_a0,2,4);
            }
          }
        }
        else {
          QString::fromUtf8_helper((char *)&local_a4,0x379f5b9c);
          QString::append((QString *)&local_c4);
          pQVar7 = local_a4;
          if (*(int *)local_a4 == 0) {
LAB_379f3b50:
            QArrayData::deallocate(pQVar7,2,4);
          }
          else if (*(int *)local_a4 != -1) {
            do {
              iVar2 = *(int *)local_a4;
              bVar1 = (bool)hasExclusiveAccess(local_a4);
            } while (!bVar1);
            *(int *)local_a4 = iVar2 + -1;
            if (iVar2 + -1 == 0) {
              QArrayData::deallocate(local_a4,2,4);
            }
          }
        }
        break;
      case 7:
        QString::fromUtf8_helper((char *)&local_9c,0x379f5bb0);
        QString::append((QString *)&local_c4);
        pQVar7 = local_9c;
        if (*(int *)local_9c == 0) goto LAB_379f3b50;
        if (*(int *)local_9c != -1) {
          do {
            iVar2 = *(int *)local_9c;
            bVar1 = (bool)hasExclusiveAccess(local_9c);
          } while (!bVar1);
          *(int *)local_9c = iVar2 + -1;
          if (iVar2 + -1 == 0) {
            QArrayData::deallocate(local_9c,2,4);
          }
        }
        break;
      case 8:
        QString::fromUtf8_helper((char *)&local_98,0x379f5bb8);
        QString::append((QString *)&local_c4);
        pQVar7 = local_98;
        if (*(int *)local_98 == 0) goto LAB_379f3b50;
        if (*(int *)local_98 != -1) {
          do {
            iVar2 = *(int *)local_98;
            bVar1 = (bool)hasExclusiveAccess(local_98);
          } while (!bVar1);
          *(int *)local_98 = iVar2 + -1;
          if (iVar2 + -1 == 0) {
            QArrayData::deallocate(local_98,2,4);
          }
        }
        break;
      case 9:
        QString::fromUtf8_helper((char *)&local_94,0x379f5bbc);
        QString::append((QString *)&local_c4);
        pQVar7 = local_94;
        if (*(int *)local_94 == 0) goto LAB_379f3b50;
        if (*(int *)local_94 != -1) {
          do {
            iVar2 = *(int *)local_94;
            bVar1 = (bool)hasExclusiveAccess(local_94);
          } while (!bVar1);
          *(int *)local_94 = iVar2 + -1;
          if (iVar2 + -1 == 0) {
            QArrayData::deallocate(local_94,2,4);
          }
        }
        break;
      case 10:
        QString::fromUtf8_helper((char *)&local_90,0x379f5bc4);
        QString::append((QString *)&local_c4);
        pQVar7 = local_90;
        if (*(int *)local_90 == 0) goto LAB_379f3b50;
        if (*(int *)local_90 != -1) {
          do {
            iVar2 = *(int *)local_90;
            bVar1 = (bool)hasExclusiveAccess(local_90);
          } while (!bVar1);
          *(int *)local_90 = iVar2 + -1;
          if (iVar2 + -1 == 0) goto LAB_379f3b50;
        }
        break;
      case 0xb:
        QString::fromUtf8_helper((char *)&local_8c,0x379f5bcc);
        QString::append((QString *)&local_c4);
        pQVar7 = local_8c;
        if (*(int *)local_8c == 0) goto LAB_379f3b50;
        if (*(int *)local_8c != -1) {
          do {
            iVar2 = *(int *)local_8c;
            bVar1 = (bool)hasExclusiveAccess(local_8c);
          } while (!bVar1);
          *(int *)local_8c = iVar2 + -1;
          if (iVar2 + -1 == 0) {
            QArrayData::deallocate(local_8c,2,4);
          }
        }
        break;
      default:
        QString::fromUtf8_helper((char *)&local_88,0x379f5bd8);
        QString::append((QString *)&local_c4);
        pQVar7 = local_88;
        if (*(int *)local_88 == 0) goto LAB_379f3b50;
        if (*(int *)local_88 != -1) {
          do {
            iVar2 = *(int *)local_88;
            bVar1 = (bool)hasExclusiveAccess(local_88);
          } while (!bVar1);
          *(int *)local_88 = iVar2 + -1;
          if (iVar2 + -1 == 0) {
            QArrayData::deallocate(local_88,2,4);
          }
        }
      }
      QString::fromUtf8_helper((char *)&local_84,0x379f5b84);
      QString::append((QString *)&local_c4);
      if (*(int *)local_84 == 0) {
LAB_379f3a38:
        QArrayData::deallocate(local_84,2,4);
      }
      else if (*(int *)local_84 != -1) {
        do {
          iVar2 = *(int *)local_84;
          bVar1 = (bool)hasExclusiveAccess(local_84);
        } while (!bVar1);
        *(int *)local_84 = iVar2 + -1;
        if (iVar2 + -1 == 0) goto LAB_379f3a38;
      }
      iVar2 = QMetaProperty::isWritable();
      if (iVar2 == 0) {
        QString::fromUtf8_helper((char *)&local_7c,0x379f5bf8);
        QString::append((QString *)&local_c4);
        pQVar7 = local_7c;
        if (*(int *)local_7c == 0) goto LAB_379f3e14;
        if (*(int *)local_7c != -1) {
          do {
            iVar2 = *(int *)local_7c;
            bVar1 = (bool)hasExclusiveAccess(local_7c);
          } while (!bVar1);
          *(int *)local_7c = iVar2 + -1;
          if (iVar2 + -1 == 0) goto LAB_379f3e14;
        }
      }
      else {
        QString::fromUtf8_helper((char *)&local_80,0x379f5be0);
        QString::append((QString *)&local_c4);
        pQVar7 = local_80;
        if (*(int *)local_80 != 0) {
          if (*(int *)local_80 != -1) {
            do {
              iVar2 = *(int *)local_80;
              bVar1 = (bool)hasExclusiveAccess(local_80);
            } while (!bVar1);
            *(int *)local_80 = iVar2 + -1;
            if (iVar2 + -1 == 0) {
              QArrayData::deallocate(local_80,2,4);
            }
          }
          goto LAB_379f3aac;
        }
LAB_379f3e14:
        QArrayData::deallocate(pQVar7,2,4);
      }
LAB_379f3aac:
      QString::fromUtf8_helper((char *)&local_78,0x379f5c10);
      QString::append((QString *)&local_c4);
      if (*(int *)local_78 == 0) {
LAB_379f3ae0:
        QArrayData::deallocate(local_78,2,4);
      }
      else if (*(int *)local_78 != -1) {
        do {
          iVar2 = *(int *)local_78;
          bVar1 = (bool)hasExclusiveAccess(local_78);
        } while (!bVar1);
        *(int *)local_78 = iVar2 + -1;
        if (iVar2 + -1 == 0) goto LAB_379f3ae0;
      }
    }
    iVar6 = QMetaObject::propertyCount();
    iVar2 = QMetaObject::propertyOffset();
    if (0 < iVar6 - iVar2) {
      QString::chop((int)&local_c4);
    }
    QString::fromUtf8_helper((char *)&local_74,0x379f5c14);
    QString::append((QString *)&local_c4);
    if (*(int *)local_74 == 0) {
LAB_379f48ac:
      QArrayData::deallocate(local_74,2,4);
    }
    else if (*(int *)local_74 != -1) {
      do {
        iVar6 = *(int *)local_74;
        bVar1 = (bool)hasExclusiveAccess(local_74);
      } while (!bVar1);
      *(int *)local_74 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_379f48ac;
    }
    QString::fromUtf8_helper((char *)&local_70,0x379f5c1c);
    QString::append((QString *)&local_c4);
    if (*(int *)local_70 == 0) {
LAB_379f4898:
      QArrayData::deallocate(local_70,2,4);
    }
    else if (*(int *)local_70 != -1) {
      do {
        iVar6 = *(int *)local_70;
        bVar1 = (bool)hasExclusiveAccess(local_70);
      } while (!bVar1);
      *(int *)local_70 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_379f4898;
    }
    iVar6 = QMetaObject::methodOffset();
    for (; iVar2 = QMetaObject::methodCount(), iVar6 < iVar2; iVar6 = iVar6 + 1) {
      QMetaObject::method((int)local_40);
      QString::fromUtf8_helper((char *)&local_6c,0x379f5b80);
      QString::append((QString *)&local_c4);
      if (*(int *)local_6c == 0) {
LAB_379f41ec:
        QArrayData::deallocate(local_6c,2,4);
      }
      else if (*(int *)local_6c != -1) {
        do {
          iVar2 = *(int *)local_6c;
          bVar1 = (bool)hasExclusiveAccess(local_6c);
        } while (!bVar1);
        *(int *)local_6c = iVar2 + -1;
        if (iVar2 + -1 == 0) goto LAB_379f41ec;
      }
      QMetaMethod::methodSignature();
      pQVar7 = local_68 + *(int *)(local_68 + 0xc);
      if (((pQVar7 != (QArrayData *)0x0) && (*(int *)(local_68 + 4) != 0)) &&
         (local_68[*(int *)(local_68 + 0xc)] != (QArrayData)0x0)) {
        iVar2 = 0;
        do {
          iVar5 = iVar2;
          iVar2 = iVar5 + 1;
          if (*(int *)(local_68 + 4) == iVar2) break;
        } while (pQVar7[iVar2] != (QArrayData)0x0);
        if (iVar5 == -2) {
          strlen((char *)pQVar7);
        }
      }
      QString::fromUtf8_helper((char *)&local_64,(int)pQVar7);
      QString::append((QString *)&local_c4);
      if (*(int *)local_64 == 0) {
LAB_379f4138:
        QArrayData::deallocate(local_64,2,4);
      }
      else if (*(int *)local_64 != -1) {
        do {
          iVar2 = *(int *)local_64;
          bVar1 = (bool)hasExclusiveAccess(local_64);
        } while (!bVar1);
        *(int *)local_64 = iVar2 + -1;
        if (iVar2 + -1 == 0) goto LAB_379f4138;
      }
      if (*(int *)local_68 == 0) {
LAB_379f4154:
        QArrayData::deallocate(local_68,1,4);
      }
      else if (*(int *)local_68 != -1) {
        do {
          iVar2 = *(int *)local_68;
          bVar1 = (bool)hasExclusiveAccess(local_68);
        } while (!bVar1);
        *(int *)local_68 = iVar2 + -1;
        if (iVar2 + -1 == 0) goto LAB_379f4154;
      }
      QString::fromUtf8_helper((char *)&local_60,0x379f5b84);
      QString::append((QString *)&local_c4);
      if (*(int *)local_60 == 0) {
LAB_379f4190:
        QArrayData::deallocate(local_60,2,4);
      }
      else if (*(int *)local_60 != -1) {
        do {
          iVar2 = *(int *)local_60;
          bVar1 = (bool)hasExclusiveAccess(local_60);
        } while (!bVar1);
        *(int *)local_60 = iVar2 + -1;
        if (iVar2 + -1 == 0) goto LAB_379f4190;
      }
    }
    iVar6 = QMetaObject::methodCount();
    iVar2 = QMetaObject::methodOffset();
    if (0 < iVar6 - iVar2) {
      QString::chop((int)&local_c4);
    }
    QString::fromUtf8_helper((char *)&local_5c,0x379f5c14);
    QString::append((QString *)&local_c4);
    if (*(int *)local_5c == 0) {
LAB_379f4884:
      QArrayData::deallocate(local_5c,2,4);
    }
    else if (*(int *)local_5c != -1) {
      do {
        iVar6 = *(int *)local_5c;
        bVar1 = (bool)hasExclusiveAccess(local_5c);
      } while (!bVar1);
      *(int *)local_5c = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_379f4884;
    }
    QString::fromUtf8_helper((char *)&local_58,0x379f5c2c);
    QString::append((QString *)&local_c4);
    if (*(int *)local_58 == 0) {
LAB_379f4870:
      QArrayData::deallocate(local_58,2,4);
    }
    else if (*(int *)local_58 != -1) {
      do {
        iVar6 = *(int *)local_58;
        bVar1 = (bool)hasExclusiveAccess(local_58);
      } while (!bVar1);
      *(int *)local_58 = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_379f4870;
    }
    local_d8 = QMetaObject::enumeratorOffset();
    for (; iVar6 = QMetaObject::enumeratorCount(), local_d8 < iVar6; local_d8 = local_d8 + 1) {
      QMetaObject::enumerator((int)local_40);
      for (iVar6 = 0; iVar2 = QMetaEnum::keyCount(), iVar6 < iVar2; iVar6 = iVar6 + 1) {
        QString::fromUtf8_helper((char *)&local_54,0x379f5b80);
        QString::append((QString *)&local_c4);
        if (*(int *)local_54 == 0) {
LAB_379f4450:
          QArrayData::deallocate(local_54,2,4);
        }
        else if (*(int *)local_54 != -1) {
          do {
            iVar2 = *(int *)local_54;
            bVar1 = (bool)hasExclusiveAccess(local_54);
          } while (!bVar1);
          *(int *)local_54 = iVar2 + -1;
          if (iVar2 + -1 == 0) goto LAB_379f4450;
        }
        pcVar3 = (char *)QMetaEnum::name();
        if (pcVar3 != (char *)0x0) {
          strlen(pcVar3);
        }
        QString::fromUtf8_helper((char *)&local_50,(int)pcVar3);
        QString::append((QString *)&local_c4);
        if (*(int *)local_50 == 0) {
LAB_379f44a4:
          QArrayData::deallocate(local_50,2,4);
        }
        else if (*(int *)local_50 != -1) {
          do {
            iVar2 = *(int *)local_50;
            bVar1 = (bool)hasExclusiveAccess(local_50);
          } while (!bVar1);
          *(int *)local_50 = iVar2 + -1;
          if (iVar2 + -1 == 0) goto LAB_379f44a4;
        }
        QString::fromUtf8_helper((char *)&local_4c,0x379f5c40);
        QString::append((QString *)&local_c4);
        if (*(int *)local_4c == 0) {
LAB_379f44e0:
          QArrayData::deallocate(local_4c,2,4);
        }
        else if (*(int *)local_4c != -1) {
          do {
            iVar2 = *(int *)local_4c;
            bVar1 = (bool)hasExclusiveAccess(local_4c);
          } while (!bVar1);
          *(int *)local_4c = iVar2 + -1;
          if (iVar2 + -1 == 0) goto LAB_379f44e0;
        }
        pcVar3 = (char *)QMetaEnum::key((int)local_40);
        if (pcVar3 != (char *)0x0) {
          strlen(pcVar3);
        }
        QString::fromUtf8_helper((char *)&local_48,(int)pcVar3);
        QString::append((QString *)&local_c4);
        if (*(int *)local_48 == 0) {
LAB_379f4538:
          QArrayData::deallocate(local_48,2,4);
        }
        else if (*(int *)local_48 != -1) {
          do {
            iVar2 = *(int *)local_48;
            bVar1 = (bool)hasExclusiveAccess(local_48);
          } while (!bVar1);
          *(int *)local_48 = iVar2 + -1;
          if (iVar2 + -1 == 0) goto LAB_379f4538;
        }
        QString::fromUtf8_helper((char *)&local_44,0x379f5b84);
        QString::append((QString *)&local_c4);
        if (*(int *)local_44 == 0) {
LAB_379f4574:
          QArrayData::deallocate(local_44,2,4);
        }
        else if (*(int *)local_44 != -1) {
          do {
            iVar2 = *(int *)local_44;
            bVar1 = (bool)hasExclusiveAccess(local_44);
          } while (!bVar1);
          *(int *)local_44 = iVar2 + -1;
          if (iVar2 + -1 == 0) goto LAB_379f4574;
        }
      }
    }
    iVar6 = QMetaObject::enumeratorCount();
    iVar2 = QMetaObject::enumeratorOffset();
    if (0 < iVar6 - iVar2) {
      QString::chop((int)&local_c4);
    }
    QString::fromUtf8_helper((char *)local_40,0x379f5c44);
    QString::append((QString *)&local_c4);
    if (*(int *)local_40[0] == 0) {
LAB_379f485c:
      QArrayData::deallocate(local_40[0],2,4);
    }
    else if (*(int *)local_40[0] != -1) {
      do {
        iVar6 = *(int *)local_40[0];
        bVar1 = (bool)hasExclusiveAccess(local_40[0]);
      } while (!bVar1);
      *(int *)local_40[0] = iVar6 + -1;
      if (iVar6 + -1 == 0) goto LAB_379f485c;
    }
    iVar6 = *(int *)local_c4;
    *(QArrayData **)param_1 = local_c4;
    if (1 < iVar6 + 1U) {
      do {
        bVar1 = (bool)hasExclusiveAccess(local_c4);
      } while (!bVar1);
      *(int *)local_c4 = *(int *)local_c4 + 1;
      goto LAB_379f47f0;
    }
  }
  if (iVar6 != 0) {
    if (iVar6 == -1) goto LAB_379f4824;
    do {
      iVar6 = *(int *)local_c4;
      bVar1 = (bool)hasExclusiveAccess(local_c4);
    } while (!bVar1);
    *(int *)local_c4 = iVar6 + -1;
    if (iVar6 + -1 != 0) goto LAB_379f4824;
  }
  QArrayData::deallocate(local_c4,2,4);
LAB_379f4824:
  if (local_2c != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(param_1);
  }
  return;
}



//==== setConnectedDeviceFriendlyName @ 379f4ae8 size=192

/* CarPlayApiTest::setConnectedDeviceFriendlyName(CarPlayApi*, QString) */

void __thiscall
CarPlayApiTest::setConnectedDeviceFriendlyName
          (undefined4 param_1_00,CarPlayApi *param_1,undefined4 *param_3)

{
  bool bVar1;
  int iVar2;
  QArrayData *local_18;
  int local_14;
  
  local_14 = __stack_chk_guard;
  if (param_1 == (CarPlayApi *)0x0) goto LAB_379f4b78;
  local_18 = (QArrayData *)*param_3;
  if (1 < *(int *)local_18 + 1U) {
    do {
      bVar1 = (bool)hasExclusiveAccess(local_18);
    } while (!bVar1);
    *(int *)local_18 = *(int *)local_18 + 1;
  }
  CarPlayApi::setConnectedDeviceFriendlyName(param_1,&local_18);
  if (*(int *)local_18 != 0) {
    if (*(int *)local_18 == -1) goto LAB_379f4b78;
    do {
      iVar2 = *(int *)local_18;
      bVar1 = (bool)hasExclusiveAccess(local_18);
    } while (!bVar1);
    *(int *)local_18 = iVar2 + -1;
    if (iVar2 + -1 != 0) goto LAB_379f4b78;
  }
  QArrayData::deallocate(local_18,2,4);
LAB_379f4b78:
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== setClimateAvailability @ 379f4bbc size=112

/* WARNING: Removing unreachable block (ram,0x379f3254) */
/* WARNING: Removing unreachable block (ram,0x379f4c1c) */
/* CarPlayApiTest::setClimateAvailability(CarPlayApi*, bool) */

void __thiscall
CarPlayApiTest::setClimateAvailability(CarPlayApiTest *this,CarPlayApi *param_1,bool param_2)

{
  if (param_1 == (CarPlayApi *)0x0) {
    return;
  }
  param_1[0x10] = (CarPlayApi)param_2;
  return;
}



//==== ~QString @ 379f4c28 size=140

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
    if (*(int *)pQVar3 == -1) goto LAB_379f4c68;
    do {
      iVar4 = *(int *)pQVar3;
      bVar1 = (bool)hasExclusiveAccess(pQVar3);
    } while (!bVar1);
    *(int *)pQVar3 = iVar4 + -1;
    if (iVar4 + -1 != 0) goto LAB_379f4c68;
    pQVar3 = *(QArrayData **)this;
  }
  QArrayData::deallocate(pQVar3,2,4);
LAB_379f4c68:
  if (iVar2 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== CarPlayApiLowerLayer @ 379f4cbc size=108

/* CarPlayApiLowerLayer::CarPlayApiLowerLayer(CarPlayApi*) */

void __thiscall
CarPlayApiLowerLayer::CarPlayApiLowerLayer(CarPlayApiLowerLayer *this,CarPlayApi *param_1)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  QObject::QObject((QObject *)this,(QObject *)param_1);
  *(CarPlayApi **)(this + 8) = param_1;
  *(undefined ***)this = &PTR_metaObject_379fe7a0;
  CarPlayApi::setLowerLayer(param_1,this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== metaObject @ 379f4d40 size=112

/* WARNING: Removing unreachable block (ram,0x379f4dac) */
/* CarPlayApi::metaObject() const */

void __thiscall CarPlayApi::metaObject(CarPlayApi *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== connectedDeviceFriendlyNameChanged @ 379f4dbc size=80

/* WARNING: Removing unreachable block (ram,0x379f4e08) */
/* CarPlayApi::connectedDeviceFriendlyNameChanged() */

void __thiscall CarPlayApi::connectedDeviceFriendlyNameChanged(CarPlayApi *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,0,(void **)0x0);
  return;
}



//==== mirroringStartXChanged @ 379f4e18 size=80

/* WARNING: Removing unreachable block (ram,0x379f4e64) */
/* CarPlayApi::mirroringStartXChanged() */

void __thiscall CarPlayApi::mirroringStartXChanged(CarPlayApi *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,1,(void **)0x0);
  return;
}



//==== mirroringStartYChanged @ 379f4e74 size=80

/* WARNING: Removing unreachable block (ram,0x379f4ec0) */
/* CarPlayApi::mirroringStartYChanged() */

void __thiscall CarPlayApi::mirroringStartYChanged(CarPlayApi *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,2,(void **)0x0);
  return;
}



//==== mirroringWidthChanged @ 379f4ed0 size=80

/* WARNING: Removing unreachable block (ram,0x379f4f1c) */
/* CarPlayApi::mirroringWidthChanged() */

void __thiscall CarPlayApi::mirroringWidthChanged(CarPlayApi *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,3,(void **)0x0);
  return;
}



//==== mirroringHeightChanged @ 379f4f2c size=80

/* WARNING: Removing unreachable block (ram,0x379f4f78) */
/* CarPlayApi::mirroringHeightChanged() */

void __thiscall CarPlayApi::mirroringHeightChanged(CarPlayApi *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,4,(void **)0x0);
  return;
}



//==== mirroringPrivacyRestrictionChanged @ 379f4f88 size=92

/* WARNING: Removing unreachable block (ram,0x379f4fd4) */
/* CarPlayApi::mirroringPrivacyRestrictionChanged() */

void __thiscall CarPlayApi::mirroringPrivacyRestrictionChanged(CarPlayApi *this)

{
  QMetaObject::activate((QObject *)this,(QMetaObject *)&staticMetaObject,5,(void **)0x0);
  return;
}



//==== qt_static_metacall @ 379f4fe4 size=704

/* CarPlayApi::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void CarPlayApi::qt_static_metacall
               (CarPlayApi *param_1,int param_2,undefined4 param_3,undefined4 *param_4)

{
  bool bVar1;
  QString QVar2;
  undefined4 uVar3;
  int iVar4;
  code *pcVar5;
  QString *this;
  undefined4 *puVar6;
  QArrayData *local_18;
  int local_14;
  
  local_14 = __stack_chk_guard;
  if (param_2 == 0) {
    switch(param_3) {
    case 0:
      connectedDeviceFriendlyNameChanged(param_1);
      break;
    case 1:
      mirroringStartXChanged(param_1);
      break;
    case 2:
      mirroringStartYChanged(param_1);
      break;
    case 3:
      mirroringWidthChanged(param_1);
      break;
    case 4:
      mirroringHeightChanged(param_1);
      break;
    case 5:
      mirroringPrivacyRestrictionChanged(param_1);
      break;
    case 6:
      setPrivacyOff(param_1);
      break;
    case 7:
      setPrivacyOn(param_1);
      break;
    case 8:
      approveGPSDataAccess(SUB41(param_1,0));
    }
    goto switchD_379f5010_default;
  }
  if (param_2 != 10) {
    if (param_2 == 1) {
      this = (QString *)*param_4;
      switch(param_3) {
      case 0:
        connectedDeviceFriendlyName();
        QString::operator=(this,(QString *)&local_18);
        if (*(int *)local_18 != 0) {
          if (*(int *)local_18 == -1) break;
          do {
            iVar4 = *(int *)local_18;
            bVar1 = (bool)hasExclusiveAccess(local_18);
          } while (!bVar1);
          *(int *)local_18 = iVar4 + -1;
          if (iVar4 + -1 != 0) break;
        }
        QArrayData::deallocate(local_18,2,4);
        break;
      case 1:
        QVar2 = (QString)climateAvailability(param_1);
        *this = QVar2;
        break;
      case 2:
        uVar3 = mirroringStartX(param_1);
        *(undefined4 *)this = uVar3;
        break;
      case 3:
        uVar3 = mirroringStartY(param_1);
        *(undefined4 *)this = uVar3;
        break;
      case 4:
        uVar3 = mirroringWidth(param_1);
        *(undefined4 *)this = uVar3;
        break;
      case 5:
        uVar3 = mirroringHeight(param_1);
        *(undefined4 *)this = uVar3;
        break;
      case 6:
        QVar2 = (QString)isHDScreen(param_1);
        *this = QVar2;
        break;
      case 7:
        QVar2 = (QString)mirroringPrivacyRestriction(param_1);
        *this = QVar2;
      }
    }
    goto switchD_379f5010_default;
  }
  puVar6 = (undefined4 *)param_4[1];
  param_4 = (undefined4 *)*param_4;
  pcVar5 = (code *)*puVar6;
  if (pcVar5 == connectedDeviceFriendlyNameChanged) {
    if (puVar6[1] == 0) {
      *param_4 = 0;
      pcVar5 = (code *)*puVar6;
      goto LAB_379f50e4;
    }
    goto LAB_379f5104;
  }
LAB_379f50e4:
  if (pcVar5 == mirroringStartXChanged) {
    if (puVar6[1] == 0) {
      *param_4 = 1;
      pcVar5 = (code *)*puVar6;
      goto LAB_379f50f4;
    }
LAB_379f5114:
    if (pcVar5 == mirroringHeightChanged) {
      if (puVar6[1] != 0) goto switchD_379f5010_default;
      *param_4 = 4;
      pcVar5 = (code *)*puVar6;
    }
  }
  else {
LAB_379f50f4:
    if (pcVar5 != mirroringStartYChanged) {
LAB_379f5104:
      if (pcVar5 == mirroringWidthChanged) {
        if (puVar6[1] != 0) goto switchD_379f5010_default;
        *param_4 = 3;
        pcVar5 = (code *)*puVar6;
      }
      goto LAB_379f5114;
    }
    if (puVar6[1] == 0) {
      *param_4 = 2;
      pcVar5 = (code *)*puVar6;
      goto LAB_379f5104;
    }
  }
  if ((pcVar5 == mirroringPrivacyRestrictionChanged) && (puVar6[1] == 0)) {
    *param_4 = 5;
  }
switchD_379f5010_default:
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 379f5310 size=160

/* CarPlayApi::qt_metacast(char const*) */

void __thiscall CarPlayApi::qt_metacast(CarPlayApi *this,char *param_1)

{
  int iVar1;
  CarPlayApi *pCVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (CarPlayApi *)0x0;
  }
  else {
    pCVar2 = (CarPlayApi *)strcmp(param_1,"CarPlayApi");
    if (pCVar2 != (CarPlayApi *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_379f53a0;
    }
  }
  pCVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_379f53a0:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pCVar2);
}



//==== qt_metacall @ 379f53b0 size=256

/* CarPlayApi::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
CarPlayApi::qt_metacall(CarPlayApi *this,uint param_2,undefined4 param_3,undefined4 *param_4)

{
  int iVar1;
  int iVar2;
  bool bVar3;
  
  iVar1 = __stack_chk_guard;
  iVar2 = QObject::qt_metacall();
  if (-1 < iVar2) {
    if (param_2 == 0) {
      if (iVar2 < 9) {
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
          iVar2 = iVar2 + -8;
        }
        else if ((((param_2 == 4) || (param_2 == 5)) || (param_2 == 6)) ||
                ((param_2 == 7 || (param_2 == 8)))) {
          iVar2 = iVar2 + -8;
        }
        goto LAB_379f5430;
      }
      if (iVar2 < 9) {
        *(undefined4 *)*param_4 = 0xffffffff;
      }
    }
    iVar2 = iVar2 + -9;
  }
LAB_379f5430:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== metaObject @ 379f54b8 size=124

/* WARNING: Removing unreachable block (ram,0x379f5524) */
/* CarPlayApiTest::metaObject() const */

void __thiscall CarPlayApiTest::metaObject(CarPlayApiTest *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_static_metacall @ 379f5534 size=332

/* CarPlayApiTest::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void CarPlayApiTest::qt_static_metacall
               (CarPlayApiTest *param_1,int param_2,int param_3,undefined4 *param_4)

{
  bool bVar1;
  undefined4 uVar2;
  int iVar3;
  QArrayData *local_18;
  int local_14;
  
  local_14 = __stack_chk_guard;
  if (param_2 != 0) goto LAB_379f5578;
  if (param_3 == 1) {
    local_18 = *(QArrayData **)param_4[2];
    uVar2 = *(undefined4 *)param_4[1];
    if (1 < *(int *)local_18 + 1U) {
      do {
        bVar1 = (bool)hasExclusiveAccess(local_18);
      } while (!bVar1);
      *(int *)local_18 = *(int *)local_18 + 1;
    }
    setConnectedDeviceFriendlyName(param_1,uVar2,&local_18);
LAB_379f55d8:
    iVar3 = *(int *)local_18;
  }
  else {
    if (param_3 == 2) {
      setClimateAvailability(param_1,*(CarPlayApi **)param_4[1],*(bool *)param_4[2]);
      goto LAB_379f5578;
    }
    if (param_3 != 0) goto LAB_379f5578;
    introspection((QObject *)&local_18);
    if ((QString *)*param_4 == (QString *)0x0) goto LAB_379f55d8;
    QString::operator=((QString *)*param_4,(QObject *)&local_18);
    iVar3 = *(int *)local_18;
  }
  if (iVar3 != 0) {
    if (iVar3 == -1) goto LAB_379f5578;
    do {
      iVar3 = *(int *)local_18;
      bVar1 = (bool)hasExclusiveAccess(local_18);
    } while (!bVar1);
    *(int *)local_18 = iVar3 + -1;
    if (iVar3 + -1 != 0) goto LAB_379f5578;
  }
  QArrayData::deallocate(local_18,2,4);
LAB_379f5578:
  if (local_14 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail();
  }
  return;
}



//==== qt_metacast @ 379f56a0 size=148

/* CarPlayApiTest::qt_metacast(char const*) */

void __thiscall CarPlayApiTest::qt_metacast(CarPlayApiTest *this,char *param_1)

{
  int iVar1;
  CarPlayApiTest *pCVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (CarPlayApiTest *)0x0;
  }
  else {
    pCVar2 = (CarPlayApiTest *)strcmp(param_1,"CarPlayApiTest");
    if (pCVar2 != (CarPlayApiTest *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_379f5730;
    }
  }
  pCVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_379f5730:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pCVar2);
}



//==== qt_metacall @ 379f5740 size=160

/* CarPlayApiTest::qt_metacall(QMetaObject::Call, int, void**) */

void __thiscall
CarPlayApiTest::qt_metacall(CarPlayApiTest *this,int param_2,undefined4 param_3,undefined4 *param_4)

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
      if (param_2 != 0xc) goto LAB_379f578c;
      if (iVar2 < 3) {
        *(undefined4 *)*param_4 = 0xffffffff;
      }
    }
    iVar2 = iVar2 + -3;
  }
LAB_379f578c:
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(iVar2);
  }
  return;
}



//==== ~CarPlayApiTest @ 379f57e8 size=88

/* CarPlayApiTest::~CarPlayApiTest() */

void __thiscall CarPlayApiTest::~CarPlayApiTest(CarPlayApiTest *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_379fe740;
  QObject::~QObject((QObject *)this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~CarPlayApiTest @ 379f584c size=96

/* CarPlayApiTest::~CarPlayApiTest() */

void __thiscall CarPlayApiTest::~CarPlayApiTest(CarPlayApiTest *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_379fe740;
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== qt_static_metacall @ 379f58b8 size=60

/* WARNING: Removing unreachable block (ram,0x379f58f0) */
/* CarPlayApiLowerLayer::qt_static_metacall(QObject*, QMetaObject::Call, int, void**) */

void CarPlayApiLowerLayer::qt_static_metacall(void)

{
  return;
}



//==== metaObject @ 379f58fc size=112

/* WARNING: Removing unreachable block (ram,0x379f5968) */
/* CarPlayApiLowerLayer::metaObject() const */

void __thiscall CarPlayApiLowerLayer::metaObject(CarPlayApiLowerLayer *this)

{
  if (*(int *)(*(int *)(this + 4) + 0x18) == 0) {
    return;
  }
  QObjectData::dynamicMetaObject();
  return;
}



//==== qt_metacast @ 379f5978 size=148

/* CarPlayApiLowerLayer::qt_metacast(char const*) */

void __thiscall CarPlayApiLowerLayer::qt_metacast(CarPlayApiLowerLayer *this,char *param_1)

{
  int iVar1;
  CarPlayApiLowerLayer *pCVar2;
  
  iVar1 = __stack_chk_guard;
  if (param_1 == (char *)0x0) {
    this = (CarPlayApiLowerLayer *)0x0;
  }
  else {
    pCVar2 = (CarPlayApiLowerLayer *)strcmp(param_1,"CarPlayApiLowerLayer");
    if (pCVar2 != (CarPlayApiLowerLayer *)0x0) {
      if (iVar1 == __stack_chk_guard) {
        QObject::qt_metacast((char *)this);
        return;
      }
      goto LAB_379f5a08;
    }
  }
  pCVar2 = this;
  if (iVar1 == __stack_chk_guard) {
    return;
  }
LAB_379f5a08:
                    /* WARNING: Subroutine does not return */
  __stack_chk_fail(pCVar2);
}



//==== qt_metacall @ 379f5a18 size=64

/* WARNING: Removing unreachable block (ram,0x379f5a54) */
/* CarPlayApiLowerLayer::qt_metacall(QMetaObject::Call, int, void**) */

void CarPlayApiLowerLayer::qt_metacall(void)

{
  QObject::qt_metacall();
  return;
}



//==== ~CarPlayApiLowerLayer @ 379f5a60 size=88

/* CarPlayApiLowerLayer::~CarPlayApiLowerLayer() */

void __thiscall CarPlayApiLowerLayer::~CarPlayApiLowerLayer(CarPlayApiLowerLayer *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_379fe7a0;
  QObject::~QObject((QObject *)this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== ~CarPlayApiLowerLayer @ 379f5ac4 size=96

/* CarPlayApiLowerLayer::~CarPlayApiLowerLayer() */

void __thiscall CarPlayApiLowerLayer::~CarPlayApiLowerLayer(CarPlayApiLowerLayer *this)

{
  int iVar1;
  
  iVar1 = __stack_chk_guard;
  *(undefined ***)this = &PTR_metaObject_379fe7a0;
  QObject::~QObject((QObject *)this);
  operator_delete(this);
  if (iVar1 != __stack_chk_guard) {
                    /* WARNING: Subroutine does not return */
    __stack_chk_fail(this);
  }
  return;
}



//==== _fini @ 379f5b30 size=8

void _fini(void)

{
  return;
}



